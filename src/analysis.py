"""Bài 15 prespecified analysis (protocol/Protocol_v1.md sections 6-8, Amendment 1, RetinaNet settings). CPU only.
Inputs : data/cand/<run>_<set>.csv (run = <arm>_<det>_s<seed>; det 11n | retina | 26n; set lidc_val | lidc_test | nlst501)
         reference nodules ~/paper13/data/meta/nodules.csv (LIDC; type = median LIDC texture 1-2 nonsolid, 3-4 part-solid, 5 solid)
         and ~/paper13/data/meta/nlst501_refs.csv (NLST501, >= 2 readers, >= 3 mm) with the LOCKED reader type of the data gate
         (results/nlst501_reader_type.csv, median of 3-level tl_texture, 2.5 = solid).
Scoring: unchanged from the earlier study (~/paper13/src/evaluate.py): hit = candidate centre within the nodule radius; candidates inside an
         irrelevant finding only are dropped; per-nodule score = max hit score; operating threshold = score giving 1 FP/scan on lidc_val,
         per run, applied unchanged to lidc_test and nlst501 (detected = max score > threshold).
Endpoints (section 7): primary = A1 - A0 subsolid sensitivity (YOLO11n, NLST, per-nodule detection averaged over seeds 0-2); H2 = same for
         solid nodules, non-inferior if lower 95% CI > -0.03; H1 supported iff primary lower CI > 0 AND H2 holds. 95% CIs from 10,000
         participant-level paired bootstrap resamples (one resample matrix per test set, shared by every arm and contrast).
Secondary 1-8, the descriptive table and the figures are documented in results/analysis_summary.md (written by this script).
Missing runs (e.g. YOLO26n while it trains) are skipped and listed; rerun the script to include them.
usage: CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 PYTHONPATH=~/paper12/pylib nice -n 19 ~/paper_fm/venv/bin/python src/analysis.py"""
import os, sys, json, glob, subprocess, datetime, numpy as np, pandas as pd
os.environ["CUDA_VISIBLE_DEVICES"] = ""
H = os.path.expanduser("~/paper15"); M13 = os.path.expanduser("~/paper13/data/meta"); NL = os.path.expanduser("~/nlst")
T15 = f"{H}/data/nlst501_tables"; OUT = f"{H}/results"; FIG = f"{H}/results/figures"
FPS = [0.125, 0.25, 0.5, 1, 2, 4, 8]; NB = 10000; SEED = 15; SETS = ("lidc_val", "lidc_test", "nlst501"); TESTS = ("lidc_test", "nlst501")
ARMS11 = ["A0", "A1", "A2", "A3"]; SEEDS11 = [0, 1, 2]
EXPECTED = [f"{a}_11n_s{s}" for s in SEEDS11 for a in ARMS11] + ["A0_retina_s0", "A1_retina_s0", "A0_26n_s0", "A1_26n_s0"]
SIZE_BINS = [3, 6, 10, 20, 1e9]; SIZE_LAB = ["3-<6", "6-<10", "10-<20", ">=20"]
SUB = ("nonsolid", "partsolid")
NOTES = []  # ambiguities resolved / deviations, copied to the JSON and the summary


# ----------------------------------------------------------------------------------------------------------------------- references
def refs_for(set_):
    if set_.startswith("lidc"):
        N = pd.read_csv(f"{M13}/nodules.csv"); N = N[N.split == set_.split("_")[1]]
        R = N[["scan", "patient", "row", "col", "z_mm", "diameter", "type", "ref"]].copy(); R["aid"] = ""
    else:
        N = pd.read_csv(f"{M13}/nlst501_refs.csv", dtype={"PatientID": str})
        R = N.rename(columns={"series": "scan", "PatientID": "patient"})[["aid", "scan", "patient", "row", "col", "z_mm", "diameter", "ref"]].copy()
        X = pd.read_csv(f"{OUT}/nlst501_reader_type.csv").set_index("aid")
        assert set(X.index) == set(R.aid) and (X.loc[R.aid, "ref"].values == R.ref.values).all()
        R["type"] = X.loc[R.aid, "type_reader"].values  # protocol section 3: reader-median type (locked data gate)
    return R.reset_index(drop=True)


def scans_for(set_):
    if set_.startswith("lidc"):
        S = pd.read_csv(f"{M13}/scans.csv"); S = S[S.split == set_.split("_")[1]]; return S[["scan", "patient"]].reset_index(drop=True)
    S = pd.read_csv(f"{M13}/nlst501_scans.csv"); S = S[S.ok]
    m = pd.read_csv(f"{M13}/nlst501_refs.csv", dtype={"PatientID": str}).groupby("series").PatientID.first()
    return pd.DataFrame(dict(scan=S.series.values, patient=m.reindex(S.series).fillna(pd.Series(S.series.values, index=S.series.values)).values))


def groups(P, thr):  # single-linkage grouping, identical to ~/nlst/fetch_ct.py (used to rebuild the NLST501 lesions)
    g = list(range(len(P)))
    def f(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if np.linalg.norm(P[i] - P[j]) < thr: g[f(i)] = f(j)
    return np.array([f(i) for i in range(len(P))])


def nlst_reader_agreement():
    """Per-reader tl_texture for every NLST501 lesion (for secondary 8). Reader annotation rows (TCIA table) are linked to the segmentation
    objects (~/nlst/ann_raw.csv) by series, finding_id and voxel volume (mask volume / extracted_volume = the series voxel volume, within 1%);
    objects are grouped into lesions with the same 10-mm single-linkage rule that built ~/nlst/lesions.csv, so every rating maps to one aid."""
    A = pd.read_csv(f"{T15}/LIDC-annot-NLST501-annotations.csv"); A = A[A.tl_texture.notna()].reset_index(drop=True)
    C = pd.read_csv(f"{T15}/LIDC-annot-NLST501-correction.csv"); mp = dict(zip(C.series_uid_original, C.series_uid_after_correction))
    A["series"] = [mp.get(s, s) for s in A.series_uid]
    R = pd.read_csv(f"{NL}/ann_raw.csv", dtype={"PatientID": str}, low_memory=False)
    R = R[(R.source == "lidc_annot_nlst501") & R.obj.astype(str).str.contains("finding_id")].reset_index(drop=True)
    R["fid"] = R.obj.str.extract(r"finding_id (\d+)")[0].astype(float)
    M = A.reset_index().merge(R.reset_index(), left_on=["series", "finding_id"], right_on=["ref_series", "fid"], suffixes=("_a", "_r"))
    M["q"] = M.vol_mm3 / M.extracted_volume
    vox = M.assign(qr=M.q.round(3)).groupby("series").qr.agg(lambda v: v.value_counts().index[0])
    M = M[(M.q / M.series.map(vox) - 1).abs() < 0.01]
    rmap = M.groupby(["series", "reader_id"]).reader.agg(lambda v: v.value_counts().index[0])
    M = M[[rmap.get((s, a)) == b for s, a, b in zip(M.series, M.reader_id, M.reader)]].drop_duplicates("index_r")
    obj = {r.index_r: (r.reader_id, r.tl_texture) for r in M.itertuples()}
    L = pd.read_csv(f"{NL}/lesions.csv", dtype={"PatientID": str}); L = L[L.source == "lidc_annot_nlst501"]
    rows = []
    for s, gr in R.groupby("ref_series", sort=False):
        P = gr[["x", "y", "z"]].values; g = groups(P, 10); l = L[L.series == s]
        if not len(l): continue
        for gi in np.unique(g):
            d = np.linalg.norm(l[["x", "y", "z"]].values - P[g == gi].mean(0), axis=1)
            if d.min() > 0.01: continue
            for ir in gr.index[g == gi]:
                if ir in obj: rows.append(dict(aid=l.aid.values[d.argmin()], reader=obj[ir][0], t=obj[ir][1]))
    O = pd.DataFrame(rows); O["t"] = O.t.map({"GGO / Non-Solid": 1, "Part Solid/Mixed": 2, "Solid": 3})
    O = O.groupby(["aid", "reader"]).t.median().reset_index()  # a reader with two objects in one lesion counts once (median)
    G = O.groupby("aid").agg(n_readers=("t", "size"), tx_recon=("t", "median"), n_sub=("t", lambda v: int((v < 2.5).sum()))).reset_index()
    G["frac_sub"] = G.n_sub / G.n_readers
    return G


# ------------------------------------------------------------------------------------------------------------------------- scoring
def match(C, R):
    """paper13 evaluate.match, unchanged: returns candidates (irrelevant ones dropped) with hit = reference index or -1."""
    C = C.copy(); C["hit"] = -1; C["irrelevant"] = False
    for scan, idx in C.groupby("scan").groups.items():
        r = R[R.scan == scan]
        if not len(r): continue
        c = C.loc[idx]; s = float(c.spacing.iloc[0])
        d = np.sqrt(((c.row.values[:, None] - r.row.values[None]) * s) ** 2 + ((c.col.values[:, None] - r.col.values[None]) * s) ** 2
                    + (c.z_mm.values[:, None] - r.z_mm.values[None]) ** 2)
        inside = d <= (r.diameter.values[None] / 2)
        refm = inside & r.ref.values[None]; irr = inside & ~r.ref.values[None]
        hit_idx = np.where(refm.any(1), r.index.values[np.argmax(np.where(refm, -d, -np.inf), 1)], -1)
        C.loc[idx, "hit"] = hit_idx; C.loc[idx, "irrelevant"] = irr.any(1) & ~refm.any(1)
    return C[~C.irrelevant]


def thr_at(fp_scores, n_scans, fpr=1.0):
    fp = np.sort(fp_scores)[::-1]; k = int(np.floor(fpr * n_scans)); return float(fp[k]) if k < len(fp) else 0.0


def evaluate_run(run, ctx):
    out = {}
    for set_ in SETS:
        R = ctx[set_]["R"]; C = match(pd.read_csv(f"{H}/data/cand/{run}_{set_}.csv", dtype={"scan": str}), R)
        best = C[C.hit >= 0].groupby("hit").score.max()
        refi = np.where(R.ref.values)[0]
        fp = C[C.hit < 0]
        out[set_] = dict(best=best.reindex(refi).fillna(0.0).values, fp_scores=fp.score.values,
                         fp_scan=fp.scan.map(ctx[set_]["scan_idx"]).values)
        assert not np.isnan(out[set_]["fp_scan"].astype(float)).any(), f"{run} {set_}: candidate scan not in scan list"
    return out


def froc_point(best, fp_scores, n_scans):
    fp = np.sort(fp_scores)[::-1]; res = []
    for f in FPS:
        k = int(np.floor(f * n_scans)); thr = fp[k] if k < len(fp) else 0.0; res.append(float((best > thr).mean()))
    return res


def froc_boot(best, fp_scores, fp_scan, W_scan, W_nod, chunk=500):
    """Bootstrap FROC/CPM: W_scan (NB, n_scans) and W_nod (NB, n_ref) are multiplicities of the resampled participants."""
    o = np.argsort(-fp_scores); fs = fp_scores[o]; fsc = fp_scan[o].astype(int); out = np.zeros((W_scan.shape[0], len(FPS)), np.float32)
    for a in range(0, W_scan.shape[0], chunk):
        ws = W_scan[a:a + chunk]; wn = W_nod[a:a + chunk]; n_b = ws.sum(1); cum = np.cumsum(ws[:, fsc], 1)
        den = wn.sum(1)
        for j, f in enumerate(FPS):
            k = np.floor(f * n_b); over = cum > k[:, None]; has = over.any(1)
            thr = np.where(has, fs[np.argmax(over, 1)] if len(fs) else 0.0, 0.0)
            out[a:a + chunk, j] = ((wn * (best[None] > thr[:, None])).sum(1) / den)
    return out


def ci(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def r4(x): return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)


# --------------------------------------------------------------------------------------------------------------------------- main
def main():
    t0 = datetime.datetime.now()
    avail = [r for r in EXPECTED if all(os.path.exists(f"{H}/data/cand/{r}_{s}.csv") for s in SETS)]
    missing = [r for r in EXPECTED if r not in avail]
    print("available runs:", avail, "\nmissing (skipped):", missing, flush=True)
    for r in EXPECTED:
        if r in missing and any(os.path.exists(f"{H}/data/cand/{r}_{s}.csv") for s in SETS):
            NOTES.append(f"{r}: only some candidate files exist; run skipped until all three sets are present.")

    # references, scans, participants, bootstrap weights (one matrix per set; paired across arms and contrasts)
    ctx = {}; rng = np.random.default_rng(SEED)
    for set_ in SETS:
        R = refs_for(set_); S = scans_for(set_); S["scan"] = S.scan.astype(str); R["scan"] = R.scan.astype(str)
        pats = pd.Index(sorted(S.patient.astype(str).unique())); s_p = pats.get_indexer(S.patient.astype(str))
        Rr = R[R.ref].reset_index(drop=True); n_p = pats.get_indexer(Rr.patient.astype(str)); assert (n_p >= 0).all()
        c = dict(R=R, Rr=Rr, S=S, scan_idx={s: i for i, s in enumerate(S.scan)}, n_scans=len(S), n_pat=len(pats))
        if set_ in TESTS:
            Wp = rng.multinomial(len(pats), np.full(len(pats), 1.0 / len(pats)), size=NB).astype(np.float32)
            c.update(W_nod=Wp[:, n_p], W_scan=Wp[:, s_p], pat_of_ref=n_p)
        ctx[set_] = c
        print(set_, "scans", len(S), "participants", len(pats), "reference nodules", len(Rr), Rr.type.value_counts().to_dict(), flush=True)

    # evaluate every available run
    E = {}; OP = {}
    for run in avail:
        E[run] = evaluate_run(run, ctx); v = E[run]["lidc_val"]; thr = thr_at(v["fp_scores"], ctx["lidc_val"]["n_scans"])
        OP[run] = dict(threshold=thr, **{f"fp_per_scan_{s}": float((E[run][s]["fp_scores"] > thr).sum() / ctx[s]["n_scans"]) for s in SETS})
        for s in TESTS: E[run][s]["det"] = (E[run][s]["best"] > thr).astype(float)
        print(run, "thr %.4f" % thr, {s: round(float(E[run][s]["det"].mean()), 3) for s in TESTS}, flush=True)

    def group_runs(det, arm):
        seeds = SEEDS11 if det == "11n" else [0]; rs = [f"{arm}_{det}_s{s}" for s in seeds]; have = [r for r in rs if r in E]
        return have, len(have) == len(rs)

    def frac(set_, det, arm):  # per-nodule detection fraction over the available seeds
        rs, full = group_runs(det, arm)
        return (np.mean([E[r][set_]["det"] for r in rs], 0), rs, full) if rs else (None, rs, False)

    def masks(set_):
        Rr = ctx[set_]["Rr"]; t = Rr.type.values; d = Rr.diameter.values
        bins = pd.cut(d, SIZE_BINS, right=False, labels=SIZE_LAB).astype(str)
        m = {"subsolid": np.isin(t, SUB), "solid": t == "solid", "nonsolid": t == "nonsolid", "partsolid": t == "partsolid", "all": np.ones(len(t), bool)}
        for b in SIZE_LAB:
            m[f"subsolid|{b}"] = m["subsolid"] & (bins == b); m[f"solid|{b}"] = m["solid"] & (bins == b)
        return m

    def boot_mean(set_, x, m):
        W = ctx[set_]["W_nod"][:, m]
        with np.errstate(invalid="ignore", divide="ignore"): return (W @ x[m].astype(np.float32)) / W.sum(1)  # resamples without such nodules -> NaN, dropped in ci()

    def est(set_, x, m):
        if m.sum() == 0: return dict(n=0, est=None, ci=None)
        b = boot_mean(set_, x, m); return dict(n=int(m.sum()), est=r4(x[m].mean()), ci=[r4(v) for v in ci(b)])

    def contrast(set_, xa, xb, m):
        if xa is None or xb is None or m.sum() == 0: return None
        d = xa - xb; b = boot_mean(set_, d, m)
        return dict(n=int(m.sum()), est=r4(d[m].mean()), ci=[r4(v) for v in ci(b)], sens_a=r4(xa[m].mean()), sens_b=r4(xb[m].mean()))

    res = dict(protocol="protocol/Protocol_v1.md (v1 + Amendments 1-2 + operational note + RetinaNet settings)",
               generated=t0.isoformat(timespec="seconds"), n_boot=NB, bootstrap_seed=SEED, runs_available=avail, runs_missing=missing,
               data={s: dict(n_scans=ctx[s]["n_scans"], n_participants=ctx[s]["n_pat"], n_reference=int(len(ctx[s]["Rr"])),
                             by_type=ctx[s]["Rr"].type.value_counts().to_dict()) for s in SETS},
               operating_points=OP)

    # ---------------- per-arm sensitivities at the operating point
    dets = [("11n", ARMS11), ("retina", ["A0", "A1"]), ("26n", ["A0", "A1"])]
    res["sensitivity_at_op"] = {}
    for s in TESTS:
        m = masks(s); res["sensitivity_at_op"][s] = {}
        for det, arms in dets:
            for a in arms:
                x, rs, full = frac(s, det, a)
                if x is None: continue
                res["sensitivity_at_op"][s][f"{a}_{det}"] = dict(runs=rs, complete=full, **{g: est(s, x, m[g]) for g in ("subsolid", "solid", "nonsolid", "partsolid", "all")})

    # ---------------- primary and H2
    m = masks("nlst501"); x0, r0, f0 = frac("nlst501", "11n", "A0"); x1, r1, f1 = frac("nlst501", "11n", "A1")
    if x0 is not None and x1 is not None:
        P = contrast("nlst501", x1, x0, m["subsolid"]); H2 = contrast("nlst501", x1, x0, m["solid"])
        complete = f0 and f1
        h2_ok = H2["ci"][0] > -0.03; h1 = bool(P["ci"][0] > 0 and h2_ok)
        res["primary"] = dict(contrast="A1 - A0 subsolid sensitivity, YOLO11n, NLST501, seeds averaged per nodule", runs=r0 + r1, complete=complete, **P,
                              criterion="lower 95% CI > 0", met=bool(P["ci"][0] > 0))
        res["H2"] = dict(contrast="A1 - A0 solid sensitivity, YOLO11n, NLST501", margin=-0.03, **H2, criterion="lower 95% CI > -0.03", non_inferior=bool(h2_ok))
        res["H1_supported"] = h1 if complete else None
        if not complete: NOTES.append("Primary computed on an incomplete set of YOLO11n seeds: H1 decision withheld (descriptive only).")

    # ---------------- secondary 1, 2, 5 and Amendment-1 contrasts (subsolid and solid), both test sets
    pairs11 = [("A1", "A0"), ("A2", "A0"), ("A2", "A1"), ("A3", "A0"), ("A3", "A2")]
    res["contrasts"] = {}
    for s in TESTS:
        m = masks(s); res["contrasts"][s] = {}
        for det, prs in (("11n", pairs11), ("retina", [("A1", "A0")]), ("26n", [("A1", "A0")])):
            for a, b in prs:
                xa = frac(s, det, a)[0]; xb = frac(s, det, b)[0]
                if xa is None or xb is None: continue
                res["contrasts"][s][f"{a}-{b}_{det}"] = {g: contrast(s, xa, xb, m[g]) for g in ("subsolid", "solid", "all")}

    # ---------------- secondary 3: type and size subgroups of every YOLO11n contrast
    res["subgroups"] = {}
    for s in TESTS:
        m = masks(s); res["subgroups"][s] = {}
        for a, b in pairs11:
            xa = frac(s, "11n", a)[0]; xb = frac(s, "11n", b)[0]
            if xa is None or xb is None: continue
            keys = ["nonsolid", "partsolid"] + [f"subsolid|{x}" for x in SIZE_LAB] + [f"solid|{x}" for x in SIZE_LAB]
            res["subgroups"][s][f"{a}-{b}_11n"] = {g: contrast(s, xa, xb, m[g]) for g in keys}
        for det in ("retina", "26n"):
            xa = frac(s, det, "A1")[0]; xb = frac(s, det, "A0")[0]
            if xa is not None and xb is not None:
                res["subgroups"][s][f"A1-A0_{det}"] = {g: contrast(s, xa, xb, m[g]) for g in ["nonsolid", "partsolid"]}

    # ---------------- secondary 4: FROC / CPM with participant bootstrap; realised FP/scan at the operating point
    res["cpm"] = {}; froc_curves = {}
    for s in TESTS:
        c = ctx[s]; res["cpm"][s] = {"per_run": {}, "per_arm": {}, "arm_differences": {}}; boots = {}
        for run in avail:
            e = E[run][s]; pt = froc_point(e["best"], e["fp_scores"], c["n_scans"])
            bt = froc_boot(e["best"], e["fp_scores"], e["fp_scan"], c["W_scan"], c["W_nod"]); boots[run] = bt
            res["cpm"][s]["per_run"][run] = dict(froc=dict(zip(map(str, FPS), map(r4, pt))), cpm=r4(np.mean(pt)), cpm_ci=[r4(v) for v in ci(bt.mean(1))],
                                                 fp_per_scan_at_op=r4(OP[run][f"fp_per_scan_{s}"]), sens_at_op=r4(e["det"].mean()))
            print("cpm", s, run, round(float(np.mean(pt)), 4), flush=True)
        armb = {}
        for det, arms in dets:
            for a in arms:
                rs, full = group_runs(det, a)
                if not rs: continue
                pts = np.mean([[res["cpm"][s]["per_run"][r]["froc"][str(f)] for f in FPS] for r in rs], 0)
                bt = np.mean([boots[r] for r in rs], 0); armb[f"{a}_{det}"] = bt; froc_curves.setdefault(s, {})[f"{a}_{det}"] = pts.tolist()
                res["cpm"][s]["per_arm"][f"{a}_{det}"] = dict(runs=rs, complete=full, froc=dict(zip(map(str, FPS), map(r4, pts))), cpm=r4(pts.mean()),
                                                           cpm_ci=[r4(v) for v in ci(bt.mean(1))],
                                                           fp_per_scan_at_op=r4(np.mean([OP[r][f"fp_per_scan_{s}"] for r in rs])))
        for det, prs in (("11n", pairs11), ("retina", [("A1", "A0")]), ("26n", [("A1", "A0")])):
            for a, b in prs:
                ka, kb = f"{a}_{det}", f"{b}_{det}"
                if ka in armb and kb in armb:
                    d = armb[ka].mean(1) - armb[kb].mean(1)
                    res["cpm"][s]["arm_differences"][f"{a}-{b}_{det}"] = dict(est=r4(res["cpm"][s]["per_arm"][ka]["cpm"] - res["cpm"][s]["per_arm"][kb]["cpm"]), ci=[r4(v) for v in ci(d)])

    # ---------------- secondary 8: high reader agreement on type (NLST)
    try:
        G = nlst_reader_agreement(); Rr = ctx["nlst501"]["Rr"].merge(G, on="aid", how="left")
        locked_sub = np.isin(Rr.type.values, SUB); recon_sub = Rr.tx_recon.values < 2.5
        agree = np.where(locked_sub, Rr.frac_sub.values, 1 - Rr.frac_sub.values)  # share of readers agreeing with the locked class
        hi = (agree >= 0.75) & Rr.type.isin(["solid", *SUB]).values & np.isfinite(Rr.frac_sub.values)
        G.merge(Rr[["aid", "type"]], on="aid", how="left").to_csv(f"{OUT}/nlst501_reader_agreement.csv", index=False)
        known = Rr.type.isin(["solid", *SUB]).values & np.isfinite(Rr.tx_recon.values)
        m = masks("nlst501"); mh = {"subsolid": m["subsolid"] & hi, "solid": m["solid"] & hi}
        res["high_agreement"] = dict(
            rule=">= 75% of a nodule's readers rate it on the same side (subsolid = GGO or part-solid; solid) as its locked type",
            n_rated=int(np.isfinite(Rr.frac_sub.values).sum()), n_high=dict(subsolid=int(mh["subsolid"].sum()), solid=int(mh["solid"].sum())),
            link_check=dict(n_reference=int(len(Rr)), reconstructed_median_equals_locked=int((Rr.tx_recon.values == pd.read_csv(f"{OUT}/nlst501_reader_type.csv").set_index("aid").loc[Rr.aid, "tx_med"].values).sum()),
                            binary_class_disagrees_with_locked=int((known & (locked_sub != recon_sub)).sum())),
            primary=contrast("nlst501", x1, x0, mh["subsolid"]) if x1 is not None else None,
            H2=contrast("nlst501", x1, x0, mh["solid"]) if x1 is not None else None)
        NOTES.append(f"High-agreement analysis: per-reader texture rebuilt from the TCIA table (link by finding_id + exact voxel volume, lesions by the "
                     f"10-mm rule of ~/nlst/fetch_ct.py). The rebuilt median equals the locked tx_med for "
                     f"{res['high_agreement']['link_check']['reconstructed_median_equals_locked']} of {len(Rr)} reference nodules; "
                     f"{res['high_agreement']['link_check']['binary_class_disagrees_with_locked']} change subsolid/solid side. The locked type is kept for "
                     "every endpoint; a nodule counts as high-agreement only if >= 75% of its rebuilt readers agree with its LOCKED class.")
    except Exception as e:
        res["high_agreement"] = dict(error=repr(e)[:300]); print("high agreement failed", e, flush=True)

    # ---------------- secondary 6: GEE (statsmodels from ~/paper12/pylib on ~/paper_fm/venv; nothing installed)
    try:
        import statsmodels, statsmodels.api as sm, statsmodels.formula.api as smf
        res["gee"] = {"statsmodels": statsmodels.__version__, "model": "logit P(detected) ~ C(arm, ref A0) * subsolid + log(diameter); GEE, "
                      "exchangeable working correlation within participant; one row per nodule x arm x seed (binary detection at the operating point)"}
        for s in TESTS:
            Rr = ctx[s]["Rr"]; known = Rr.type.isin(["solid", *SUB]).values
            for label, arms in (("A0_A1", ["A0", "A1"]), ("A0_A1_A2_A3", ARMS11)):
                rows = []
                for a in arms:
                    for r in group_runs("11n", a)[0]:
                        rows.append(pd.DataFrame(dict(det=E[r][s]["det"][known], arm=a, seed=r[-1], subsolid=np.isin(Rr.type.values[known], SUB).astype(int),
                                                      logd=np.log(Rr.diameter.values[known]), pid=ctx[s]["pat_of_ref"][known])))
                D = pd.concat(rows, ignore_index=True)
                if D.arm.nunique() < len(arms): continue
                for cs in ("exchangeable", "independence"):  # independence only if the exchangeable fit does not converge to finite values
                    with np.errstate(all="ignore"):
                        f = smf.gee("det ~ C(arm, Treatment('A0')) * subsolid + logd", groups="pid", data=D, family=sm.families.Binomial(),
                                    cov_struct=sm.cov_struct.Exchangeable() if cs == "exchangeable" else sm.cov_struct.Independence()).fit(maxiter=200)
                    if np.isfinite(f.params.values).all() and np.isfinite(f.bse.values).all(): break
                    NOTES.append(f"GEE {s} {label}: exchangeable working correlation gave non-finite estimates; refitted with independence working "
                                 "correlation (robust participant-clustered SEs kept).")
                cf = f.conf_int()
                res["gee"].setdefault(s, {})[label] = dict(n_rows=int(len(D)), n_clusters=int(D.pid.nunique()), working_correlation=cs, terms={
                    k: dict(coef=r4(f.params[k]), OR=r4(np.exp(f.params[k])), OR_ci=[r4(np.exp(cf.loc[k, 0])), r4(np.exp(cf.loc[k, 1]))], p=r4(f.pvalues[k]))
                    for k in f.params.index})
                print("gee", s, label, "done", flush=True)
    except ImportError as e:
        res["gee"] = dict(skipped=f"statsmodels not importable: {e!r}")

    # ---------------- descriptive table + learned transfer functions
    TIMING = json.load(open(f"{OUT}/timing.json"))["models"] if os.path.exists(f"{OUT}/timing.json") else {}
    venvs = dict(yolo=os.path.expanduser("~/paper13/venv/bin/python"), retina=os.path.expanduser("~/paper_fm/venv/bin/python"))
    desc = {}
    for mode, py in venvs.items():
        runs = [r for r in avail if ("retina" in r) == (mode == "retina")]
        if not runs: continue
        env = dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="4")
        p = subprocess.run(["nice", "-n", "19", py, f"{H}/src/model_desc.py", mode, *runs], env=env, capture_output=True, text=True)
        if p.returncode == 0: desc.update(json.load(open(f"{OUT}/model_desc_{mode}.json")))
        else: NOTES.append(f"model_desc {mode} failed: {p.stderr[-300:]}")
    table = {}
    for run in avail:
        d = desc.get(run, {}); ri = json.load(open(f"{H}/runs/{run}/run_info.json")) if os.path.exists(f"{H}/runs/{run}/run_info.json") else {}
        row = dict(params_total=d.get("params_total"), params_adapter_trainable=d.get("params_adapter_trainable"),
                   gflops=r4(d.get("gflops_512", d.get("gflops_patch_128x128x64"))),
                   gflops_input="1 x C x 512 x 512 slice stack" if "gflops_512" in d else ("1 x C x 128 x 128 x 64 training patch (network only)" if d else None),
                   train_s_run_info=ri.get("train_s"))
        rc = f"{H}/runs/{run}/results.csv"
        if os.path.exists(rc):
            t = pd.read_csv(rc).time.values; dt = np.diff(np.r_[0.0, t]); dt = np.where(dt > 0, dt, t)  # cumulative time resets after a resume
            row.update(epochs_run=int(len(t)), s_per_epoch_median=r4(np.median(dt)), train_s_total_from_log=r4(dt.sum()), resumed=bool((np.diff(t) < 0).any()))
        if "iters" in ri: row.update(iterations=ri["iters"], s_per_1000_iterations=r4(ri["train_s"] / ri["iters"] * 1000))
        tm = TIMING.get(run)  # results/timing.json from src/timing.py (one controlled GPU run, 20 NLST501 scans)
        row["inference_s_per_scan"] = dict(median=tm["median_s"], iqr=[tm["q1_s"], tm["q3_s"]], n_scans=len(tm["per_scan_s"])) if tm else "not measured"
        table[run] = row
    res["descriptive"] = table
    tf = {r: dict(w=desc[r]["a1_w"], b=desc[r]["a1_b"]) for r in avail if r in desc and "a1_w" in desc[r]}
    res["transfer_functions_A1"] = tf

    res["notes"] = NOTES + [
        "Arm-level sensitivity for YOLO11n = mean over nodules of the per-nodule detection fraction over seeds 0-2 (protocol section 7); single-seed arms "
        "(RetinaNet, YOLO26n) use the binary detection.",
        "Arm-level CPM = mean of the per-seed CPMs (each seed with its own FROC); bootstrap CIs resample participants and recompute every seed's FROC "
        "thresholds within the resample.",
        "Unknown-type NLST nodules (2) enter overall sensitivity and CPM but no type contrast.",
        "Bootstrap CIs are percentile intervals; the same 10,000 participant resamples are used for every arm and contrast within a test set (paired). "
        "For small subgroups, resamples that contain no nodule of the subgroup are dropped from that CI.",
        "Amendment 1 contrasts A3 - A2 and A3 - A0, and RetinaNet A1 - A0, are reported with the section 7 secondary contrasts.",
        "Amendment 2 (Frangi vessel / pleural context) is NOT computed by this script.",
        "statsmodels is not installed in ~/paper13/venv or ~/paper_fm/venv; the GEE uses the statsmodels 0.15.0 copy already in ~/paper12/pylib "
        "(PYTHONPATH, as in ~/paper13/src/analyze.py). Nothing was installed.",
        "GEE arms: the protocol says 'arm x subsolid' without listing arms; fitted for A0+A1 (primary contrast) and for all four YOLO11n arms.",
        "Transfer-function figure: ground-glass band -800 to -300 HU from protocol section 1; the protocol gives no solid-tissue band, so -100 to +100 HU "
        "(soft tissue) was used. YOLO11n A1 uses the best.pt EMA weights.",
        "Training time per epoch = median epoch duration from runs/<run>/results.csv (cumulative 'time' column, reset handled for resumed runs); "
        "run_info.json train_s covers only the post-resume part for A0_11n_s0 and A1_11n_s0. Inference time per scan (seed 0 runs only) from "
        "results/timing.json (src/timing.py: one controlled run on the RTX 3060, same 20 NLST501 scans after 2 warm-up scans, median and IQR)."]
    json.dump(res, open(f"{OUT}/analysis.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    figures(froc_curves, tf, res); summary(res)
    print("done in", datetime.datetime.now() - t0, flush=True)


# -------------------------------------------------------------------------------------------------------------------------- figures
OKABE = dict(black="#000000", orange="#E69F00", sky="#56B4E9", green="#009E73", yellow="#F0E442", blue="#0072B2", verm="#D55E00", purple="#CC79A7")
STYLE = {"A0_11n": (OKABE["black"], "o", "-"), "A1_11n": (OKABE["verm"], "s", "-"), "A2_11n": (OKABE["blue"], "^", "-"),
         "A3_11n": (OKABE["green"], "D", "-"), "A0_retina": (OKABE["orange"], "v", "--"), "A1_retina": (OKABE["purple"], "P", "--"),
         "A0_26n": (OKABE["sky"], "X", ":"), "A1_26n": (OKABE["yellow"], "*", ":")}
NAME = {"11n": "YOLO11n", "retina": "3D RetinaNet", "26n": "YOLO26n"}


def _tint(c, a=0.25):  # opaque blend with white (identical in PDF, EPS and TIFF; EPS has no transparency)
    import matplotlib.colors as mc; return tuple(1 - a + a * v for v in mc.to_rgb(c))


def figures(froc_curves, tf, res):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    import figstyle as FS  # JJR: Arial/Liberation Sans 8-10 pt at 174 mm, no in-figure titles, panel letters a, b
    os.makedirs(FIG, exist_ok=True); FS.apply(8)
    fig, axs = plt.subplots(2, 1, figsize=(FS.W_IN, 5.3), sharex=True)
    for ax, s, title in zip(axs, ("nlst501", "lidc_test"), ("a", "b")):  # datasets named in the caption
        for k, pts in froc_curves.get(s, {}).items():
            col, mk, ls = STYLE[k]; a, d = k.split("_")
            lab = f"{a} {NAME[d]}" + (" (3 seeds)" if d == "11n" else " (seed 0)") + f", CPM {res['cpm'][s]['per_arm'][k]['cpm']:.3f}"
            yl = col == OKABE["yellow"]  # plot style only: a yellow line is too faint in print, so dark gray line + yellow star (as in Fig. 3)
            ax.plot(FPS, pts, ls=ls, marker=mk, color="0.35" if yl else col, mfc=col, lw=1.2, ms=6.5 if yl else 4.5, mec="black" if yl else col, mew=0.5 if yl else None, label=lab)
        ax.set_xscale("log", base=2); ax.set_xticks(FPS); ax.set_xticklabels(["1/8", "1/4", "1/2", "1", "2", "4", "8"]); ax.minorticks_off()
        ax.axvline(1, color="0.45", lw=0.8, ls="-."); ax.grid(color="0.82"); FS.panel_label(ax, title)
        ax.set_ylabel("Sensitivity\n(all reference nodules)")
        ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False, handlelength=2.6, borderaxespad=0)
    axs[1].set_xlabel("False positives per scan")
    fig.tight_layout(h_pad=1.6)
    for ext in ("png", "pdf"): fig.savefig(f"{FIG}/froc_per_arm.{ext}", dpi=300)
    plt.close(fig)
    if not tf: return
    lo, hi, K = -1000.0, 400.0, 8; step = (hi - lo) / K; bank = [(lo + i * step, lo + (i + 1) * step) for i in range(K)]
    hu = np.linspace(-1100, 500, 641); ramps = np.stack([np.clip((hu - a) / (b - a), 0, 1) for a, b in bank], 0)
    fig, ax = plt.subplots(figsize=(FS.W_IN, 4.1))
    ax.axvspan(-800, -300, fc=_tint(OKABE["sky"]), hatch="//", ec=OKABE["blue"], lw=0, label="Ground glass, \u2212800 to \u2212300 HU")
    ax.axvspan(-100, 100, fc=_tint(OKABE["orange"]), hatch="\\\\", ec=OKABE["verm"], lw=0, label="Solid soft tissue, \u2212100 to 100 HU")
    ax.plot(hu, np.clip((hu + 1000) / 1400, 0, 1), color=OKABE["black"], lw=1.8, ls="-", label="A0 fixed lung window (= A1 at start)")
    sty = [(OKABE["verm"], "--", "o"), (OKABE["blue"], "-.", "s"), (OKABE["green"], ":", "^")]
    yolo = [r for r in sorted(tf) if "_11n_" in r]
    for (col, ls, mk), r in zip(sty, yolo):
        y = (np.array(tf[r]["w"])[:, None] * ramps).sum(0) + tf[r]["b"]
        ax.plot(hu, y, color=col, ls=ls, lw=1.5, marker=mk, markevery=40, ms=4.5, label=f"A1 YOLO11n seed {r[-1]}")
    for r in sorted(tf):
        if "retina" in r:
            y = (np.array(tf[r]["w"])[:, None] * ramps).sum(0) + tf[r]["b"]
            ax.plot(hu, y, color=OKABE["purple"], ls=(0, (5, 1, 1, 1, 1, 1)), lw=1.4, marker="P", markevery=40, ms=4.5, label="A1 3D RetinaNet seed 0")
    for r in sorted(tf):  # YOLO26n replication (seed 0); added 19/12 after the YOLO26n runs (plot only)
        if "_26n_" in r:
            y = (np.array(tf[r]["w"])[:, None] * ramps).sum(0) + tf[r]["b"]
            ax.plot(hu, y, color="0.35", ls=(0, (6, 2)), lw=1.4, marker="*", markevery=(20, 40), ms=6.5, mfc=OKABE["yellow"], mec="black", mew=0.5, label="A1 YOLO26n seed 0")
    ax.set_xlabel("CT number (HU)"); ax.set_ylabel("Adapter output\n(input of the pretrained first layer)")
    ax.set_xlim(-1000, 400); tk = list(range(-1000, 401, 200)); ax.set_xticks(tk); ax.set_xticklabels([f"{t}".replace("-", "\u2212") for t in tk])  # JJR: -1000..400 HU, true minus
    from matplotlib.ticker import FuncFormatter; ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "\u2212")))
    ax.grid(color="0.82"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False, handlelength=3.2)  # JJR: no in-figure title
    fig.tight_layout()
    for ext in ("png", "pdf"): fig.savefig(f"{FIG}/a1_transfer_functions.{ext}", dpi=300)
    plt.close(fig)


# -------------------------------------------------------------------------------------------------------------------------- summary
def fmt(c, pct=True):
    if not c: return "n/a"
    f = (lambda v: f"{100 * v:+.1f}") if pct else (lambda v: f"{v:+.3f}")
    return f"{f(c['est'])} pp (95% CI {f(c['ci'][0])} to {f(c['ci'][1])}; n = {c['n']})" if pct else f"{f(c['est'])} ({f(c['ci'][0])} to {f(c['ci'][1])})"


def sens(c): return f"{100 * c['est']:.1f}% ({100 * c['ci'][0]:.1f}-{100 * c['ci'][1]:.1f})" if c and c.get("est") is not None else "n/a"


def _inf(v): return f"{v['median']:.2f} (IQR {v['iqr'][0]:.2f}-{v['iqr'][1]:.2f})" if isinstance(v, dict) else "not measured"


def summary(res):
    L = ["# Bài 15 prespecified analysis: summary", "",
         f"Generated {res['generated']} by `src/analysis.py` from the locked protocol ({res['protocol']}). {res['n_boot']:,} participant-level paired bootstrap resamples (seed {res['bootstrap_seed']}). "
         "Differences are in percentage points (pp).", "",
         f"Runs analysed: {', '.join(res['runs_available'])}.", f"Runs missing (skipped; rerun the script when they exist): {', '.join(res['runs_missing']) or 'none'}.", ""]
    P, H2 = res.get("primary"), res.get("H2")
    if P:
        h1 = res["H1_supported"]
        verdict = ("**H1 is SUPPORTED**" if h1 else "**H1 is NOT supported**") if h1 is not None else "**H1 not evaluated (incomplete seeds)**"
        L += ["## Primary endpoint and H2 (YOLO11n, NLST501, seeds 0-2 averaged per nodule)", "",
              f"- Primary, subsolid sensitivity A1 - A0: {fmt(P)}. A1 {100 * P['sens_a']:.1f}% vs A0 {100 * P['sens_b']:.1f}%. Criterion lower CI > 0: {'met' if P['met'] else 'not met'}.",
              f"- H2, solid sensitivity A1 - A0: {fmt(H2)}. A1 {100 * H2['sens_a']:.1f}% vs A0 {100 * H2['sens_b']:.1f}%. Non-inferior (lower CI > -3 pp): {'yes' if H2['non_inferior'] else 'no'}.",
              f"- {verdict}: the protocol requires the primary lower CI > 0 and H2 non-inferiority.", ""]
    L += ["## Operating points (1 FP/scan on LIDC validation, per run)", "", "| Run | Threshold | FP/scan val | FP/scan LIDC test | FP/scan NLST |", "|---|---|---|---|---|"]
    for r, o in res["operating_points"].items():
        L.append(f"| {r} | {o['threshold']:.4f} | {o['fp_per_scan_lidc_val']:.2f} | {o['fp_per_scan_lidc_test']:.2f} | {o['fp_per_scan_nlst501']:.2f} |")
    for s in TESTS:
        L += ["", f"## Sensitivity at the operating point, {s} (95% CI)", "", "| Arm | Subsolid | Solid | Nonsolid | Part-solid | All |", "|---|---|---|---|---|---|"]
        for k, v in res["sensitivity_at_op"][s].items():
            L.append(f"| {k}{'' if v['complete'] else ' (incomplete)'} | {sens(v['subsolid'])} | {sens(v['solid'])} | {sens(v['nonsolid'])} | {sens(v['partsolid'])} | {sens(v['all'])} |")
        L += ["", f"### Contrasts, {s} (secondary 1, 2, 5; Amendment 1)", "", "| Contrast | Subsolid | Solid | All |", "|---|---|---|---|"]
        for k, v in res["contrasts"][s].items(): L.append(f"| {k} | {fmt(v['subsolid'])} | {fmt(v['solid'])} | {fmt(v['all'])} |")
        L += ["", f"### Subgroups, {s} (secondary 3)", "", "| Contrast | Subgroup | Difference |", "|---|---|---|"]
        for k, v in res["subgroups"][s].items():
            if k.startswith(("A1-A0", "A2-A0")):
                for g, c in v.items(): L.append(f"| {k} | {g} | {fmt(c) if c else 'no nodules'} |")
        L += ["", f"### CPM, {s} (secondary 4)", "", "| Arm | CPM (95% CI) | FP/scan at operating point |", "|---|---|---|"]
        for k, v in res["cpm"][s]["per_arm"].items(): L.append(f"| {k} | {v['cpm']:.3f} ({v['cpm_ci'][0]:.3f}-{v['cpm_ci'][1]:.3f}) | {v['fp_per_scan_at_op']:.2f} |")
        for k, v in res["cpm"][s]["arm_differences"].items(): L.append(f"| diff {k} | {fmt(v, pct=False)} | |")
    ha = res.get("high_agreement", {})
    if "primary" in ha and ha["primary"]:
        L += ["", "## High reader agreement on type, NLST501 (secondary 8)", "", f"Rule: {ha['rule']}.",
              f"- Subsolid A1 - A0: {fmt(ha['primary'])}", f"- Solid A1 - A0: {fmt(ha['H2'])}",
              f"- Link check: rebuilt reader median equals the locked median for {ha['link_check']['reconstructed_median_equals_locked']} of {ha['link_check']['n_reference']} reference nodules; "
              f"{ha['link_check']['binary_class_disagrees_with_locked']} would change subsolid/solid side (locked type kept)."]
    elif ha: L += ["", f"## High reader agreement: failed ({ha.get('error')})"]
    g = res.get("gee", {})
    L += ["", "## Size-adjusted GEE (secondary 6)", ""]
    if "skipped" in g: L.append(g["skipped"])
    else:
        L.append(f"statsmodels {g.get('statsmodels')}; {g.get('model')}.")
        for s in TESTS:
            for lab, v in g.get(s, {}).items():
                L += ["", f"{s}, arms {lab} ({v['n_rows']} rows, {v['n_clusters']} participants, {v.get('working_correlation')} working correlation):", "", "| Term | OR (95% CI) | p |", "|---|---|---|"]
                for t, c in v["terms"].items(): L.append(f"| {t} | {c['OR']:.3f} ({c['OR_ci'][0]:.3f}-{c['OR_ci'][1]:.3f}) | {c['p']:.4f} |")
    L += ["", "## Descriptive (protocol section 7)", "", "| Run | Params | Adapter params | GFLOPs | Epochs / iterations | s per epoch (median) or per 1,000 it | Resumed | Inference s/scan |", "|---|---|---|---|---|---|---|---|"]
    for r, d in res["descriptive"].items():
        L.append(f"| {r} | {d.get('params_total')} | {d.get('params_adapter_trainable')} | {d.get('gflops')} | {d.get('epochs_run', d.get('iterations'))} | "
                 f"{d.get('s_per_epoch_median', d.get('s_per_1000_iterations'))} | {d.get('resumed', '')} | {_inf(d.get('inference_s_per_scan'))} |")
    L += ["", "GFLOPs: YOLO = one 512 x 512 forward pass (2 x multiply-accumulates, torch FlopCounterMode, CPU); RetinaNet = network forward on one "
          "128 x 128 x 64 training patch. Training times share the machine with other jobs and are indicative only.", "",
          "## Figures", "", "- results/figures/froc_per_arm.png / .pdf", "- results/figures/a1_transfer_functions.png / .pdf", "",
          "## Notes, ambiguities resolved, and items not done", ""] + [f"- {n}" for n in res["notes"]]
    open(f"{OUT}/analysis_summary.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
