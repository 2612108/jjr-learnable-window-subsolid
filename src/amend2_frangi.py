"""Bài 15 Amendment 2 (protocol/Protocol_v1.md, 13 Dec 2026): descriptive vessel and pleural context analysis. CPU only, no training.
- Frangi vesselness (skimage.filters.frangi, black_ridges=False, sigmas 1.0/1.5/2.0/2.5 voxels, alpha = beta = 0.5, gamma default) on HU clipped
  to -1000..300, in a 48-mm cube around every NLST501 reference nodule and every NLST501 false-positive candidate at the 1 FP/scan point.
- Reference nodule: vessel contact = max vesselness in the shell r..r+3 mm (r = half mean diameter); pleural contact = lung-mask boundary
  within r+2 mm (lung mask: HU < -400, largest two connected components, holes filled).
- FP candidate: tubular = vesselness at the candidate centre >= median vesselness at the reference-nodule centres.
- Outputs: A1-A0 subsolid sensitivity (YOLO11n, seeds averaged per nodule, NLST501) by vessel-contact tertile and by pleural contact, with the
  participant-level paired bootstrap of src/analysis.py (10,000 resamples, seed 15, same resample matrix); tubular FP share per arm.
Scoring, thresholds and the bootstrap are imported from src/analysis.py unchanged; the primary result is reproduced first as a check.
Per-scan results are cached in results/amend2_cache/<series>.json (rerun is cheap).
usage: CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 ~/paper_fm/venv/bin/python src/amend2_frangi.py [n_workers<=4]"""
import os, sys, json, time, datetime, numpy as np, pandas as pd
os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A

H = A.H; OUT = A.OUT; FIG = A.FIG; CACHE = f"{OUT}/amend2_cache"
VOL = "/media/smart/Data745/paper15/vol_nlst501"
SIGMAS = (1.0, 1.5, 2.0, 2.5); HU_CLIP = (-1000, 300); CUBE_MM = 48.0; SHELL_MM = 3.0; PLEURA_MM = 2.0; LUNG_HU = -400
SETTINGS = dict(sigmas=list(SIGMAS), alpha=0.5, beta=0.5, gamma=None, black_ridges=False, hu_clip=list(HU_CLIP), cube_mm=CUBE_MM, shell_mm=SHELL_MM,
                pleura_mm=PLEURA_MM, lung_hu=LUNG_HU, version=1)
NOTES = [
    "Voxel grid: the stored NLST '1-mm volumes' (src/prep_hu.py) are 1 mm along z and keep the native in-plane pixel spacing (about 0.6-0.8 mm). "
    "Literal reading: Frangi runs on this stored grid, sigmas in voxels as written (no extra resampling); the 48-mm cube, the r..r+3 mm shell "
    "and the r+2 mm pleural distance are physical (mm) using the stored spacing. Index mapping as in src/detect.py: voxel = (row, col, z_mm - z0).",
    "Frangi: skimage 0.23 frangi(image, sigmas, alpha=0.5, beta=0.5, gamma=None, black_ridges=False, mode='reflect') on the float HU cube; "
    "gamma=None is skimage's default (set per cube from the Hessian norm), so vesselness is cube-relative, as the default implies.",
    "Cube: centred on the nearest voxel to the nodule/candidate centre; where the cube runs past the volume edge it is truncated (no padding).",
    "Vesselness at a centre = value at the nearest voxel. Shell = voxels with r <= distance <= r + 3 mm from the (sub-voxel) centre.",
    "Lung mask: built on the whole volume (not the cube), because the protocol defines it as a lung mask. HU < -400; components (3D, "
    "6-connectivity) touching the in-plane volume border are outside air and are excluded before the largest two components are kept "
    "(needed for 'largest two' to be lungs; z faces are not excluded because the lungs may touch the first/last slice). Holes filled slice by "
    "slice (axial 2D): a 3D fill cannot fill vessels, which connect through the hilum to the mediastinum, so every vessel-attached nodule "
    "would touch the 'boundary'. Pleural contact = distance from the centre to the mask boundary <= r + 2 mm (0 if the centre is outside the mask).",
    "Median for the 'tubular' rule: NLST501 reference nodules (all reference nodules, every type), as the FP candidates are NLST501; LIDC "
    "volumes were not used.",
    "FPs: NLST501 candidates that hit no reference nodule (irrelevant ones dropped, as in the primary scoring) with score > the per-run lidc_val "
    "1 FP/scan threshold. Tubular share per arm pools the FPs of all available seeds; per-seed shares are also given. The 95% CI uses the same "
    "participant resample matrix (threshold fixed, ratio of resampled counts).",
    "Vessel-contact tertiles: cut-points at the 1/3 and 2/3 quantiles (numpy linear) of vessel contact over the NLST501 subsolid reference "
    "nodules; T1 <= q1 < T2 <= q2 < T3.",
]


# ----------------------------------------------------------------------------------------------------------------------- image work
def lung_mask(vol):
    from scipy import ndimage as ndi
    m = vol < LUNG_HU; lab, n = ndi.label(m); del m
    border = np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel()]))
    sz = np.bincount(lab.ravel(), minlength=n + 1); sz[0] = 0; sz[border] = 0
    keep = [k for k in np.argsort(sz)[::-1][:2] if sz[k] > 0]
    mask = np.isin(lab, keep); del lab
    for k in range(mask.shape[2]): mask[:, :, k] = ndi.binary_fill_holes(mask[:, :, k])
    return mask


def cube_bounds(c, shape, half):
    lo = [max(0, int(round(c[i])) - half[i]) for i in range(3)]; hi = [min(shape[i], int(round(c[i])) + half[i] + 1) for i in range(3)]
    return lo, hi


def process_scan(job):
    """job = (series, refs [(aid, row, col, z_mm, diameter)], fps [(key, row, col, z_mm)]); returns and caches the per-scan results."""
    series, refs, fps = job; f = f"{CACHE}/{series}.json"
    have = json.load(open(f)) if os.path.exists(f) else None
    if have and have.get("settings") == SETTINGS and all(a in have["refs"] for a, *_ in refs) and all(k in have["fp"] for k, *_ in fps):
        return series, have, 0.0
    t0 = time.time()
    from skimage.filters import frangi
    from scipy import ndimage as ndi
    z = np.load(f"{VOL}/{series}.npz"); vol = z["vol"]; z0 = float(z["z0"]); sp = float(z["spacing"])
    mask = lung_mask(vol) if refs else None
    half = [int(round(CUBE_MM / 2 / sp)), int(round(CUBE_MM / 2 / sp)), int(round(CUBE_MM / 2))]
    samp = (sp, sp, 1.0)

    def cube(c):
        lo, hi = cube_bounds(c, vol.shape, half)
        cu = np.clip(vol[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].astype(np.float64), *HU_CLIP)
        v = frangi(cu, sigmas=SIGMAS, alpha=0.5, beta=0.5, gamma=None, black_ridges=False)
        cc = [c[i] - lo[i] for i in range(3)]
        ci = tuple(int(np.clip(round(cc[i]), 0, v.shape[i] - 1)) for i in range(3))
        return v, lo, hi, cc, ci

    out = dict(settings=SETTINGS, spacing=sp, refs={}, fp={})
    for aid, row, col, zmm, dia in refs:
        c = (row, col, zmm - z0); v, lo, hi, cc, ci = cube(c); r = dia / 2
        g = np.meshgrid(*[(np.arange(v.shape[i]) - cc[i]) * samp[i] for i in range(3)], indexing="ij")
        d = np.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2); sh = (d >= r) & (d <= r + SHELL_MM)
        # shell truncated by the cube (or volume edge)?
        trunc = bool(r + SHELL_MM > min(min(cc[i], v.shape[i] - 1 - cc[i]) * samp[i] for i in range(3)))
        # pleural distance: local crop of the lung mask large enough for r + 2 mm
        hm = [int(np.ceil((r + PLEURA_MM + 3) / samp[i])) for i in range(3)]
        lo2, hi2 = cube_bounds(c, vol.shape, hm); mk = mask[lo2[0]:hi2[0], lo2[1]:hi2[1], lo2[2]:hi2[2]]
        ci2 = tuple(int(np.clip(round(c[i] - lo2[i]), 0, mk.shape[i] - 1)) for i in range(3))
        if mk[ci2]:
            pd_ = float(ndi.distance_transform_edt(mk, sampling=samp)[ci2]) if not mk.all() else float("inf")
        else:
            pd_ = 0.0
        out["refs"][aid] = dict(v_centre=float(v[ci]), vessel_contact=float(v[sh].max()) if sh.any() else None, n_shell=int(sh.sum()),
                                shell_truncated=trunc, pleural_dist_mm=pd_, in_lung_mask=bool(mk[ci2]),
                                pleural_contact=bool(pd_ <= r + PLEURA_MM))
    for key, row, col, zmm in fps:
        v, lo, hi, cc, ci = cube((row, col, zmm - z0)); out["fp"][key] = float(v[ci])
    del vol, mask
    tmp = f + ".tmp"; json.dump(out, open(tmp, "w")); os.replace(tmp, f)
    return series, out, time.time() - t0


def fpkey(r): return f"{r.row:.3f}_{r.col:.3f}_{r.z_mm:.3f}"


# --------------------------------------------------------------------------------------------------------------------------- main
def main():
    t_start = time.time(); nw = min(4, int(sys.argv[1]) if len(sys.argv) > 1 else 4)
    os.makedirs(CACHE, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    avail = [r for r in A.EXPECTED if all(os.path.exists(f"{H}/data/cand/{r}_{s}.csv") for s in A.SETS)]
    # context and bootstrap matrices built exactly as in analysis.main (same rng order -> same NLST resample matrix)
    ctx = {}; rng = np.random.default_rng(A.SEED)
    for set_ in A.SETS:
        R = A.refs_for(set_); S = A.scans_for(set_); S["scan"] = S.scan.astype(str); R["scan"] = R.scan.astype(str)
        pats = pd.Index(sorted(S.patient.astype(str).unique())); s_p = pats.get_indexer(S.patient.astype(str))
        Rr = R[R.ref].reset_index(drop=True); n_p = pats.get_indexer(Rr.patient.astype(str)); assert (n_p >= 0).all()
        c = dict(R=R, Rr=Rr, S=S, scan_idx={s: i for i, s in enumerate(S.scan)}, n_scans=len(S), n_pat=len(pats))
        if set_ in A.TESTS:
            Wp = rng.multinomial(len(pats), np.full(len(pats), 1.0 / len(pats)), size=A.NB).astype(np.float32)
            c.update(W_nod=Wp[:, n_p], W_scan=Wp[:, s_p]); del Wp
        ctx[set_] = c
    E = {}; THR = {}
    for run in avail:
        E[run] = A.evaluate_run(run, ctx); THR[run] = A.thr_at(E[run]["lidc_val"]["fp_scores"], ctx["lidc_val"]["n_scans"])
        E[run]["nlst501"]["det"] = (E[run]["nlst501"]["best"] > THR[run]).astype(float)
    nl = ctx["nlst501"]; Rr = nl["Rr"]; W = nl["W_nod"]
    sub = np.isin(Rr.type.values, A.SUB)

    def frac(det, arm):
        rs = [f"{arm}_{det}_s{s}" for s in (A.SEEDS11 if det == "11n" else [0])]; rs = [r for r in rs if r in E]
        return np.mean([E[r]["nlst501"]["det"] for r in rs], 0), rs

    def contrast(xa, xb, m):  # = analysis.main.contrast (boot_mean on the shared nodule weights)
        if m.sum() == 0: return dict(n=0)
        d = xa - xb; Wm = W[:, m]
        with np.errstate(invalid="ignore", divide="ignore"): b = (Wm @ d[m].astype(np.float32)) / Wm.sum(1)
        return dict(n=int(m.sum()), est=A.r4(d[m].mean()), ci=[A.r4(v) for v in A.ci(b)], sens_A1=A.r4(xa[m].mean()), sens_A0=A.r4(xb[m].mean()))

    x0, r0 = frac("11n", "A0"); x1, r1 = frac("11n", "A1")
    P = contrast(x1, x0, sub)
    prim = json.load(open(f"{OUT}/analysis.json"))["primary"]
    reproduced = P["n"] == prim["n"] and P["est"] == prim["est"] and P["ci"] == prim["ci"]
    print("primary check:", P, "analysis.json:", prim["n"], prim["est"], prim["ci"], "reproduced" if reproduced else "NOT REPRODUCED", flush=True)
    assert reproduced, "primary A1-A0 subsolid result not reproduced; stop before stratifying"

    # FP candidates at the 1 FP/scan point on NLST501, every available run
    FP = {}
    for run in avail:
        C = A.match(pd.read_csv(f"{H}/data/cand/{run}_nlst501.csv", dtype={"scan": str}), nl["R"])
        F = C[(C.hit < 0) & (C.score > THR[run])].copy(); F["key"] = [fpkey(r) for r in F.itertuples()]
        assert len(F) == len(E[run]["nlst501"]["fp_scores"][E[run]["nlst501"]["fp_scores"] > THR[run]]); FP[run] = F
    jobs = {}
    for r in Rr.itertuples(): jobs.setdefault(r.scan, [[], {}])[0].append((r.aid, r.row, r.col, r.z_mm, r.diameter))
    for F in FP.values():
        for r in F.itertuples(): jobs.setdefault(r.scan, [[], {}])[1][r.key] = (r.key, r.row, r.col, r.z_mm)
    jl = [(s, a, list(b.values())) for s, (a, b) in jobs.items()]
    print(f"{len(jl)} scans, {len(Rr)} reference cubes, {sum(len(j[2]) for j in jl)} FP cubes; {nw} workers", flush=True)
    res = {}; t_comp = 0.0
    import multiprocessing as mp
    with mp.get_context("fork").Pool(nw, maxtasksperchild=10) as pool:
        for i, (s, o, dt) in enumerate(pool.imap_unordered(process_scan, jl)):
            res[s] = o; t_comp += dt
            if i % 25 == 0: print(f"{i + 1}/{len(jl)} scans, {time.time() - t_start:.0f} s", flush=True)
    t_img = time.time() - t_start

    RM = pd.DataFrame([dict(aid=a, **res[s]["refs"][a]) for s, (al, _) in jobs.items() for a, *_ in al]).set_index("aid").loc[Rr.aid]
    med = float(RM.v_centre.median())
    vc = RM.vessel_contact.values.astype(float); pl = RM.pleural_contact.values.astype(bool)
    assert np.isfinite(vc[sub]).all()
    q1, q2 = [float(v) for v in np.quantile(vc[sub], [1 / 3, 2 / 3])]
    tert = np.where(vc <= q1, "T1", np.where(vc <= q2, "T2", "T3"))
    strata = {"all subsolid": sub, f"vessel contact T1 (<= {q1:.4f})": sub & (tert == "T1"),
              f"vessel contact T2 ({q1:.4f}-{q2:.4f}]": sub & (tert == "T2"), f"vessel contact T3 (> {q2:.4f})": sub & (tert == "T3"),
              "pleural contact yes": sub & pl, "pleural contact no": sub & ~pl}
    ST = {k: contrast(x1, x0, m) for k, m in strata.items()}

    # tubular FP share per arm
    Ws = nl["W_scan"]; TUB = {}
    for det, arms in (("11n", A.ARMS11), ("retina", ["A0", "A1"]), ("26n", ["A0", "A1"])):
        for a in arms:
            rs = [r for r in FP if r.startswith(f"{a}_{det}_")]
            if not rs: continue
            v = np.concatenate([[res[s]["fp"][k] for s, k in zip(FP[r].scan, FP[r].key)] for r in rs]).astype(float)
            sc = np.concatenate([FP[r].scan.map(nl["scan_idx"]).values for r in rs]).astype(int); t = (v >= med).astype(np.float32)
            num = np.zeros(A.NB, np.float32); den = np.zeros(A.NB, np.float32)
            for c0 in range(0, A.NB, 1000):
                w = Ws[c0:c0 + 1000][:, sc]; num[c0:c0 + 1000] = w @ t; den[c0:c0 + 1000] = w.sum(1)
            with np.errstate(invalid="ignore", divide="ignore"): b = num / den
            per_seed = {r: dict(n_fp=int(len(FP[r])), n_tubular=int(sum(res[s]["fp"][k] >= med for s, k in zip(FP[r].scan, FP[r].key))))
                        for r in rs}
            TUB[f"{a}_{det}"] = dict(runs=rs, n_fp=int(len(t)), n_tubular=int(t.sum()), share=A.r4(t.mean()), ci=[A.r4(x) for x in A.ci(b)],
                                     fp_per_scan=A.r4(len(t) / len(rs) / nl["n_scans"]),
                                     per_seed={r: dict(**d, share=A.r4(d["n_tubular"] / d["n_fp"])) for r, d in per_seed.items()})
    top5 = {k: A.r4(pd.concat([FP[r].scan for r in v["runs"]]).value_counts().head(5).sum() / v["n_fp"]) for k, v in TUB.items()}
    NOTES.append("FPs cluster in a few scans (pooled over seeds, the 5 scans with most FPs hold " +
                 ", ".join(f"{k} {x * 100:.0f}%" for k, x in top5.items()) + " of the FPs), so the participant-level CIs of the tubular share are wide.")
    n_trunc = int(RM.shell_truncated[sub].sum()); n_out = int((~RM.in_lung_mask.values.astype(bool))[sub].sum())
    NOTES.append(f"{n_trunc} of {int(sub.sum())} subsolid reference shells reach past the cube or volume edge (r + 3 mm > distance to edge); "
                 "their shell is truncated, as the 48-mm cube is fixed.")
    NOTES.append(f"{n_out} of {int(sub.sum())} subsolid reference centres lie outside the lung mask (pleural distance 0, counted as contact).")
    if any(d.get("n", 0) and d["n"] < 30 for d in ST.values()): NOTES.append("Some strata have fewer than 30 nodules; CIs are wide.")
    out = dict(protocol="protocol/Protocol_v1.md Amendment 2", generated=datetime.datetime.now().isoformat(timespec="seconds"),
               settings=SETTINGS, n_boot=A.NB, bootstrap_seed=A.SEED, runs=avail,
               primary_check=dict(**P, analysis_json=dict(n=prim["n"], est=prim["est"], ci=prim["ci"]), reproduced=bool(reproduced)),
               median_vesselness_ref_centres=dict(value=med, n=int(len(RM)), set="nlst501 reference nodules (all types)"),
               vessel_contact_tertile_cuts=dict(q1=q1, q2=q2, n_subsolid=int(sub.sum())),
               vessel_contact_by_type={t: dict(n=int((Rr.type == t).sum()), median=A.r4(np.median(vc[Rr.type.values == t])))
                                       for t in sorted(Rr.type.unique())},
               pleural_contact_share={t: A.r4(pl[Rr.type.values == t].mean()) for t in sorted(Rr.type.unique())},
               strata=ST, tubular_fp=TUB, runtime_s=dict(total=round(time.time() - t_start, 1), image_stage=round(t_img, 1),
                                                         worker_compute_sum=round(t_comp, 1)), notes=NOTES)
    json.dump(out, open(f"{OUT}/amend2.json", "w"), indent=1)
    RM.assign(type=Rr.type.values, diameter=Rr.diameter.values, tertile=np.where(sub, tert, "")).to_csv(f"{CACHE}/refs_table.csv")
    figure(ST, TUB); summary(out); print(json.dumps(dict(strata=ST, tub={k: (v["share"], v["ci"]) for k, v in TUB.items()}), indent=1))
    print(f"done in {time.time() - t_start:.0f} s")


def figure(ST, TUB):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    import figstyle as FS  # JJR: Arial/Liberation Sans 8-10 pt at 174 mm, panel letters a, b, no in-figure titles
    import matplotlib.patheffects as pe
    FS.apply(8); O = A.OKABE
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(FS.W_IN, 5.6), gridspec_kw=dict(height_ratios=[1, 1.1]))
    keys = list(ST); sty = [(O["black"], "o"), (O["blue"], "s"), (O["sky"], "^"), (O["green"], "D"), (O["verm"], "v"), (O["orange"], "P")]
    for i, k in enumerate(keys):
        d = ST[k]; y = len(keys) - 1 - i; col, mk = sty[i]
        a1.errorbar(d["est"] * 100, y, xerr=[[(d["est"] - d["ci"][0]) * 100], [(d["ci"][1] - d["est"]) * 100]], fmt=mk, color=col, ms=6,
                    mec="black", mew=0.6, capsize=3, lw=1.2)
    a1.set_yticks(range(len(keys))[::-1])
    def _lab(k):  # plot labels only: "vessel contact T1 (<= ...)" -> "Vessel contact, tertile 1"
        b = k.split(" (")[0]; b = b[0].upper() + b[1:]
        for t in "123": b = b.replace(f" T{t}", f", tertile {t}")
        return b.replace("contact yes", "contact, yes").replace("contact no", "contact, no")
    a1.set_yticklabels([f"{_lab(k)} (n = {ST[k]['n']:,})" for k in keys])
    a1.axvline(0, color="0.4", lw=0.8, ls="--"); a1.set_xlabel("A1 \u2212 A0 subsolid sensitivity, percentage points (95% CI)")
    a1.set_ylim(-0.6, len(keys) - 0.4); a1.grid(axis="x", color="0.82")
    names = list(TUB); hat = ["", "//", "\\\\", "xx", "..", "oo", "--", "++"]
    cols = [A.STYLE.get(n, (O["black"], "o", "-"))[0] for n in names]
    sh = [TUB[n]["share"] * 100 for n in names]
    err = [[(TUB[n]["share"] - TUB[n]["ci"][0]) * 100 for n in names], [(TUB[n]["ci"][1] - TUB[n]["share"]) * 100 for n in names]]
    bars = a2.bar(range(len(names)), sh, width=0.6, color=cols, edgecolor="black", linewidth=0.6, yerr=err, capsize=3,
                  error_kw=dict(lw=0.9, path_effects=[pe.Stroke(linewidth=2.4, foreground="white"), pe.Normal()]))
    for b, h_ in zip(bars, hat): b.set_hatch(h_)
    for i, n in enumerate(names):
        a2.text(i, err[1][i] + sh[i] + 1.5, f"{TUB[n]['n_tubular']:,}/{TUB[n]['n_fp']:,}", ha="center", fontsize=8)
    a2.set_xticks(range(len(names))); a2.set_xticklabels([n.replace("_11n", "\nYOLO11n").replace("_retina", "\n3D RetinaNet") for n in names])
    a2.set_xlabel("Arm (YOLO11n: seeds 0\u20132 pooled; 3D RetinaNet: seed 0)")
    a2.set_ylabel("Tubular false positives,\n% (95% CI)"); a2.set_ylim(0, 100)
    a2.grid(axis="y", color="0.82")
    fig.tight_layout(h_pad=1.8, rect=(0.02, 0, 1, 0.975))
    for ax, t in ((a1, "a"), (a2, "b")): fig.text(0.005, ax.get_position().y1 + 0.01, t, fontsize=10, fontweight="bold", va="bottom")
    for ext in ("png", "pdf"): fig.savefig(f"{FIG}/amend2.{ext}", dpi=300)
    plt.close(fig)


def summary(o):
    pc = o["primary_check"]; f = lambda d: f"{d['est'] * 100:+.1f} pp ({d['ci'][0] * 100:+.1f} to {d['ci'][1] * 100:+.1f})"
    L = ["# Bài 15 - Amendment 2: vessel and pleural context (descriptive)", "",
         f"Generated {o['generated']} by src/amend2_frangi.py. Protocol: protocol/Protocol_v1.md, Amendment 2 (13 Dec 2026). "
         f"Paired participant-level bootstrap, {o['n_boot']} resamples, seed {o['bootstrap_seed']} (same matrix as src/analysis.py).", "",
         "## Check", "", f"Primary A1 - A0 subsolid sensitivity, YOLO11n, NLST501 (n={pc['n']}): {f(pc)}; analysis.json: "
         f"{pc['analysis_json']['est'] * 100:+.1f} pp, CI {pc['analysis_json']['ci']}. Reproduced: **{pc['reproduced']}**.", "",
         "## Settings", "", "Frangi sigmas 1.0, 1.5, 2.0, 2.5 voxels, alpha = beta = 0.5, black_ridges=False; HU clip -1000..300; 48-mm cube; "
         "shell r..r+3 mm; pleural contact = lung-mask boundary within r + 2 mm; lung mask HU < -400, largest two components, holes filled.", "",
         f"Median vesselness at NLST501 reference-nodule centres (n={o['median_vesselness_ref_centres']['n']}): "
         f"{o['median_vesselness_ref_centres']['value']:.5f} (tubular threshold).", "",
         f"Vessel-contact tertile cut-points on NLST501 subsolid nodules (n={o['vessel_contact_tertile_cuts']['n_subsolid']}): "
         f"q1 = {o['vessel_contact_tertile_cuts']['q1']:.5f}, q2 = {o['vessel_contact_tertile_cuts']['q2']:.5f}.", "",
         "## A1 - A0 subsolid sensitivity by stratum (NLST501, YOLO11n, seeds 0-2 averaged per nodule)", "",
         "| Stratum | n | A0 sens | A1 sens | A1 - A0, pp (95% CI) |", "|---|---|---|---|---|"]
    for k, d in o["strata"].items():
        L.append(f"| {k} | {d['n']} | {d['sens_A0'] * 100:.1f}% | {d['sens_A1'] * 100:.1f}% | {f(d)} |")
    L += ["", "Pleural-contact share by type: " + ", ".join(f"{t} {v * 100:.1f}%" for t, v in o["pleural_contact_share"].items()) + ".",
          "Median vessel contact by type: " + ", ".join(f"{t} {v['median']} (n={v['n']})" for t, v in o["vessel_contact_by_type"].items()) + ".", "",
          "## Tubular share of false positives at the 1 FP/scan point (NLST501)", "",
          "| Arm | runs | FPs (pooled) | FP/scan per run | tubular | share (95% CI) | per seed |", "|---|---|---|---|---|---|---|"]
    for k, d in o["tubular_fp"].items():
        ps = "; ".join(f"s{r[-1]} {v['n_tubular']}/{v['n_fp']}" for r, v in d["per_seed"].items())
        L.append(f"| {k} | {len(d['runs'])} | {d['n_fp']} | {d['fp_per_scan']} | {d['n_tubular']} | {d['share'] * 100:.1f}% "
                 f"({d['ci'][0] * 100:.1f} to {d['ci'][1] * 100:.1f}) | {ps} |")
    L += ["", "Descriptive only: no hypothesis tests beyond the paired bootstrap CIs (protocol Amendment 2).", "",
          f"Runtime: {o['runtime_s']['total']} s total ({o['runtime_s']['image_stage']} s image stage).", "",
          "Figure: results/figures/amend2.png / .pdf", "", "## NOTES", ""] + [f"- {n}" for n in o["notes"]]
    open(f"{OUT}/amend2_summary.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
