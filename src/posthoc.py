"""Bài 15 POST HOC sensitivity analyses (requested by a mock reviewer, 18 Dec 2026). NOT PRESPECIFIED: none of these analyses is in
protocol/Protocol_v1.md or its amendments; every output is labelled post hoc and none changes the H1 decision. CPU only, existing detector
outputs only (data/cand/*.csv, results/*.csv, results/analysis.json); no training, no inference.
Scoring, thresholds and helpers are imported from src/analysis.py unchanged (refs_for, scans_for, evaluate_run, match, thr_at, ci, r4,
nlst_reader_agreement is NOT rerun: its saved output results/nlst501_reader_agreement.csv is read). The bootstrap resample matrices are rebuilt
exactly as in analysis.main (same rng, same draw order lidc_test then nlst501 -> identical NLST501 matrix); the primary result is reproduced first.
 1. Matched false-positive rate: per-run threshold giving exactly 1.0 and 0.5 FP/scan ON NLST501 (analysis.thr_at on the NLST501 FPs);
    threshold FIXED inside the bootstrap. Realised FP/scan at the protocol (lidc_val) threshold on NLST501 and lidc_test for every run.
 2. Per-seed primary and H2 differences (YOLO11n seeds 0, 1, 2) and their between-seed SD.
 3. Alternative type labels: (a) written protocol rule (median <= 1.5 nonsolid); (b) rebuilt per-reader medians (tx_recon).
 4. Range-normalised A1 transfer functions: share of the output range in the -800..-300 HU ground-glass band; global gain; figure.
 5. Vessel contact adjusted for size: logistic GEE (participant clusters) on NLST501 subsolid nodules, A0 and A1 (seeds averaged).
usage: CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 ~/paper_fm/venv/bin/python src/posthoc.py"""
import os, sys, json, time, datetime, numpy as np, pandas as pd
os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.expanduser("~/paper12/pylib"))  # statsmodels 0.15.0 (as analysis.py; nothing installed)
import analysis as A

H = A.H; OUT = A.OUT; FIG = A.FIG
LABEL = "POST HOC (not prespecified; requested by a mock reviewer; descriptive, does not change the protocol H1 decision)"
GG_BAND = (-800.0, -300.0)  # manuscript/draft_v1.md Introduction and Fig. 3 caption; analysis.py figure band
NOTES = []


def main():
    t0 = time.time(); started = datetime.datetime.now().isoformat(timespec="seconds")
    avail = [r for r in A.EXPECTED if all(os.path.exists(f"{H}/data/cand/{r}_{s}.csv") for s in A.SETS)]
    # ---- context and bootstrap matrices exactly as analysis.main (same rng order -> same resample matrices)
    ctx = {}; rng = np.random.default_rng(A.SEED)
    for set_ in A.SETS:
        R = A.refs_for(set_); S = A.scans_for(set_); S["scan"] = S.scan.astype(str); R["scan"] = R.scan.astype(str)
        pats = pd.Index(sorted(S.patient.astype(str).unique())); s_p = pats.get_indexer(S.patient.astype(str))
        Rr = R[R.ref].reset_index(drop=True); n_p = pats.get_indexer(Rr.patient.astype(str)); assert (n_p >= 0).all()
        c = dict(R=R, Rr=Rr, S=S, scan_idx={s: i for i, s in enumerate(S.scan)}, n_scans=len(S), n_pat=len(pats), pat_of_ref=n_p)
        if set_ in A.TESTS:
            Wp = rng.multinomial(len(pats), np.full(len(pats), 1.0 / len(pats)), size=A.NB).astype(np.float32)
            if set_ == "nlst501": c.update(W_nod=Wp[:, n_p])
            del Wp
        ctx[set_] = c
    nl = ctx["nlst501"]; Rr = nl["Rr"]; W = nl["W_nod"]; NS = nl["n_scans"]
    E = {}; THR = {}
    for run in avail:
        E[run] = A.evaluate_run(run, ctx); THR[run] = A.thr_at(E[run]["lidc_val"]["fp_scores"], ctx["lidc_val"]["n_scans"])
    print("runs", avail, "loaded in %.1f s" % (time.time() - t0), flush=True)

    def det_at(run, thr, set_="nlst501"): return (E[run][set_]["best"] > thr).astype(float)
    def runs_of(det, arm): return [r for r in (f"{arm}_{det}_s{s}" for s in (A.SEEDS11 if det == "11n" else [0])) if r in E]

    def contrast(xa, xb, m):  # = analysis.main.contrast (boot_mean on the shared participant weights)
        if xa is None or xb is None or m.sum() == 0: return dict(n=int(m.sum()), est=None, ci=None)
        d = xa - xb; Wm = W[:, m]
        with np.errstate(invalid="ignore", divide="ignore"): b = (Wm @ d[m].astype(np.float32)) / Wm.sum(1)
        return dict(n=int(m.sum()), est=A.r4(d[m].mean()), ci=[A.r4(v) for v in A.ci(b)], sens_a=A.r4(xa[m].mean()), sens_b=A.r4(xb[m].mean()))

    def type_masks(t):
        return dict(subsolid=np.isin(t, A.SUB), solid=t == "solid", nonsolid=t == "nonsolid", partsolid=t == "partsolid")

    t_lock = Rr.type.values; M = type_masks(t_lock)
    detP = {r: det_at(r, THR[r]) for r in avail}  # protocol operating point
    def frac(det, arm, D=detP):
        rs = runs_of(det, arm); return (np.mean([D[r] for r in rs], 0) if rs else None), rs

    # ---- check: primary reproduced
    x0, _ = frac("11n", "A0"); x1, _ = frac("11n", "A1")
    P = contrast(x1, x0, M["subsolid"]); prim = json.load(open(f"{OUT}/analysis.json"))["primary"]
    ok = P["n"] == prim["n"] and P["est"] == prim["est"] and P["ci"] == prim["ci"]
    print("primary check", P, "analysis.json", prim["n"], prim["est"], prim["ci"], flush=True)
    assert ok, "primary not reproduced; stop"
    res = dict(label=LABEL, generated=started, script="src/posthoc.py", n_boot=A.NB, bootstrap_seed=A.SEED, runs=avail,
               check=dict(primary_reproduced=ok, primary=P, analysis_json_primary=dict(n=prim["n"], est=prim["est"], ci=prim["ci"])))

    # ================================================================ 1. matched false-positive rate
    pairs = [("A1", "A0", "11n"), ("A2", "A1", "11n"), ("A2", "A0", "11n"), ("A3", "A0", "11n"), ("A1", "A0", "retina"), ("A1", "A0", "26n")]
    realised = {}
    for r in avail:
        realised[r] = dict(protocol_threshold=A.r4(THR[r]), **{f"fp_per_scan_{s}": A.r4((E[r][s]["fp_scores"] > THR[r]).sum() / ctx[s]["n_scans"]) for s in A.TESTS})
    per_arm_fp = {}
    for det, arms in (("11n", A.ARMS11), ("retina", ["A0", "A1"]), ("26n", ["A0", "A1"])):
        for a in arms:
            rs = runs_of(det, a)
            per_arm_fp[f"{a}_{det}"] = {f"fp_per_scan_{s}_mean_over_seeds": A.r4(np.mean([realised[r][f"fp_per_scan_{s}"] for r in rs])) for s in A.TESTS}
    matched = {}
    for fpr in (1.0, 0.5):
        thr = {r: A.thr_at(E[r]["nlst501"]["fp_scores"], NS, fpr) for r in avail}
        D = {r: det_at(r, thr[r]) for r in avail}
        runinfo = {r: dict(threshold=A.r4(thr[r]), fp_per_scan_nlst501=A.r4((E[r]["nlst501"]["fp_scores"] > thr[r]).sum() / NS),
                           sens_subsolid=A.r4(D[r][M["subsolid"]].mean()), sens_solid=A.r4(D[r][M["solid"]].mean())) for r in avail}
        sensarm = {}
        for det, arms in (("11n", A.ARMS11), ("retina", ["A0", "A1"]), ("26n", ["A0", "A1"])):
            for a in arms:
                x, rs = frac(det, a, D); sensarm[f"{a}_{det}"] = dict(subsolid=A.r4(x[M["subsolid"]].mean()), solid=A.r4(x[M["solid"]].mean()))
        con = {}
        for a, b, det in pairs:
            xa, _ = frac(det, a, D); xb, _ = frac(det, b, D)
            con[f"{a}-{b}_{det}"] = {g: contrast(xa, xb, M[g]) for g in ("subsolid", "solid")}
        matched[str(fpr)] = dict(per_run=runinfo, sensitivity_per_arm=sensarm, contrasts=con)
        print("matched", fpr, {k: (v["subsolid"]["est"], v["subsolid"]["ci"]) for k, v in con.items()}, flush=True)
    cpm = json.load(open(f"{OUT}/analysis.json"))["cpm"]
    res["matched_fp"] = dict(
        label=LABEL,
        method="Per run, the threshold is the NLST501 false-positive score at rank floor(f x 492) (analysis.thr_at on the NLST501 FPs), so "
               "every run has exactly f FP/scan on NLST501 (f = 1.0, 0.5). YOLO11n arms average the per-nodule detection over seeds 0-2 as in the "
               "primary. The threshold is computed once on the full NLST501 set and kept FIXED inside the bootstrap (only participants are "
               "resampled; the threshold is not re-derived per resample). NOTE: this threshold is tuned on the test set itself.",
        realised_fp_at_protocol_threshold=dict(per_run=realised, per_arm=per_arm_fp), **{f"at_{k}_fp_per_scan": v for k, v in matched.items()},
        froc_cpm_pointer=dict(source="results/analysis.json -> cpm.<set>.arm_differences (prespecified secondary 4; FROC thresholds re-derived "
                                     "within each resample); all reference nodules, not type-specific",
                              nlst501=cpm["nlst501"]["arm_differences"], lidc_test=cpm["lidc_test"]["arm_differences"]))

    # ================================================================ 2. per-seed results
    ps = {}
    for s in A.SEEDS11:
        a, b = f"A1_11n_s{s}", f"A0_11n_s{s}"
        ps[f"seed{s}"] = dict(primary_subsolid=contrast(detP[a], detP[b], M["subsolid"]), H2_solid=contrast(detP[a], detP[b], M["solid"]))
    sd = {k: A.r4(np.std([ps[f"seed{s}"][k]["est"] for s in A.SEEDS11], ddof=1)) for k in ("primary_subsolid", "H2_solid")}
    res["per_seed"] = dict(label=LABEL, method="A1_s{k} - A0_s{k} (same seed index paired), binary detection at the protocol operating point, NLST501; "
                           "same bootstrap matrix. Between-seed SD = sample SD (ddof = 1) of the three point estimates.",
                           per_seed=ps, between_seed_sd=sd,
                           seeds_averaged=dict(primary_subsolid=P, H2_solid=contrast(x1, x0, M["solid"])))
    print("per-seed", {k: (v["primary_subsolid"]["est"], v["H2_solid"]["est"]) for k, v in ps.items()}, sd, flush=True)

    # ================================================================ 3. alternative type labels
    X = pd.read_csv(f"{OUT}/nlst501_reader_type.csv").set_index("aid").loc[Rr.aid]
    assert (X.type_reader.values == t_lock).all()
    tx = X.tx_med.values
    def cut_protocol(v): return np.where(np.isnan(v), "unknown", np.where(v <= 1.5, "nonsolid", np.where(v < 2.5, "partsolid", "solid")))
    def cut_locked(v): return np.where(np.isnan(v), "unknown", np.where(v < 1.5, "nonsolid", np.where(v < 2.5, "partsolid", "solid")))
    assert (cut_locked(tx) == t_lock).all(), "locked rule not reproduced from tx_med"
    ta = cut_protocol(tx); Ma = type_masks(ta)
    xr0, _ = frac("retina", "A0"); xr1, _ = frac("retina", "A1")
    alt_a = dict(
        rule="written protocol rule (Protocol_v1 section 3): median <= 1.5 nonsolid, 2 part-solid, >= 2.5 solid. The locked data-gate file used "
             "< 1.5 nonsolid, so only nodules with median exactly 1.5 move (part-solid -> nonsolid); subsolid/solid split and primary/H2 unchanged.",
        n_moved_partsolid_to_nonsolid=int(((t_lock == "partsolid") & (ta == "nonsolid")).sum()), n_changed_total=int((ta != t_lock).sum()),
        counts=pd.Series(ta).value_counts().to_dict(), counts_locked=pd.Series(t_lock).value_counts().to_dict(),
        A1_A0_11n={g: contrast(x1, x0, Ma[g]) for g in ("nonsolid", "partsolid")},
        A1_A0_11n_locked={g: contrast(x1, x0, M[g]) for g in ("nonsolid", "partsolid")},
        A1_A0_retina={g: contrast(xr1, xr0, Ma[g]) for g in ("nonsolid", "partsolid")},
        A1_A0_retina_locked={g: contrast(xr1, xr0, M[g]) for g in ("nonsolid", "partsolid")})
    G = pd.read_csv(f"{OUT}/nlst501_reader_agreement.csv").drop_duplicates("aid").set_index("aid")
    rec = G.tx_recon.reindex(Rr.aid).values.astype(float); has = np.isfinite(rec)
    tb_rebuilt = cut_locked(rec)  # same cut rule as the locked type (1.5/2.5); the subsolid/solid side is identical under the written rule
    tb = np.where(has, tb_rebuilt, t_lock); Mb = type_masks(tb)
    side = lambda t: np.where(np.isin(t, A.SUB), "subsolid", np.where(t == "solid", "solid", "unknown"))
    alt_b = dict(
        rule="per-reader rebuilt median tx_recon (results/nlst501_reader_agreement.csv), cut < 1.5 nonsolid, < 2.5 part-solid, else solid (as the "
             "locked type; the written <= 1.5 rule gives the same subsolid/solid split). Nodules without a rebuilt value keep their locked type.",
        n_reference=int(len(Rr)), n_with_rebuilt=int(has.sum()), n_without_rebuilt_kept_locked=int((~has).sum()),
        n_type_changed=int((tb != t_lock).sum()), n_side_changed=int((side(tb) != side(t_lock)).sum()),
        transitions=pd.crosstab(pd.Series(t_lock, name="locked"), pd.Series(tb, name="rebuilt")).to_dict(),
        counts=pd.Series(tb).value_counts().to_dict(),
        primary_subsolid=contrast(x1, x0, Mb["subsolid"]), H2_solid=contrast(x1, x0, Mb["solid"]),
        H2_noninferior_margin_minus3pp=None)
    alt_b["H2_noninferior_margin_minus3pp"] = bool(alt_b["H2_solid"]["ci"][0] > -0.03)
    res["alt_type_labels"] = dict(label=LABEL, a_protocol_rule=alt_a, b_rebuilt_reader_medians=alt_b)
    print("alt a moved", alt_a["n_moved_partsolid_to_nonsolid"], "alt b", alt_b["primary_subsolid"], alt_b["H2_solid"], flush=True)

    # ================================================================ 4. range-normalised transfer functions
    tf = json.load(open(f"{OUT}/analysis.json"))["transfer_functions_A1"]
    lo, hi, K = -1000.0, 400.0, 8; step = (hi - lo) / K; bank = [(lo + i * step, lo + (i + 1) * step) for i in range(K)]  # = analysis.figures
    hu = np.linspace(lo, hi, 1401)  # 1-HU grid on -1000..400
    ramps = np.stack([np.clip((hu - a) / (b - a), 0, 1) for a, b in bank], 0)
    y0 = ramps.mean(0)  # A0 lung window = mean of the 8 ramps = (HU + 1000) / 1400
    assert np.allclose(y0, (hu + 1000) / 1400)
    ib = (hu >= GG_BAND[0]) & (hu <= GG_BAND[1]); i8, i3 = np.argmin(abs(hu - GG_BAND[0])), np.argmin(abs(hu - GG_BAND[1]))
    lin_share = (GG_BAND[1] - GG_BAND[0]) / (hi - lo)
    TF = {}; curves = {}
    for r in sorted(tf):
        y = (np.array(tf[r]["w"])[:, None] * ramps).sum(0) + tf[r]["b"]; rng_ = float(y.max() - y.min()); yn = (y - y.min()) / rng_
        tv = np.abs(np.diff(yn)); tv_band = tv[ib[1:] & ib[:-1]].sum()
        mono = bool((np.diff(y) >= -1e-9).all())
        TF[r] = dict(weights=[A.r4(v) for v in tf[r]["w"]], bias=A.r4(tf[r]["b"]),
                     output_min=A.r4(y.min()), output_max=A.r4(y.max()), hu_at_min=float(hu[y.argmin()]), hu_at_max=float(hu[y.argmax()]),
                     global_gain_vs_A0=A.r4(rng_ / float(y0.max() - y0.min())),
                     band_share_of_normalised_range=A.r4(yn[i3] - yn[i8]), band_share_linear_window=A.r4(lin_share),
                     band_share_ratio_vs_linear=A.r4((yn[i3] - yn[i8]) / lin_share),
                     band_share_of_total_variation=A.r4(tv_band / tv.sum()), monotonic=mono,
                     unnormalised_band_rise=A.r4(y[i3] - y[i8]), unnormalised_band_rise_A0=A.r4(y0[i3] - y0[i8]))
        curves[r] = yn
    yolo = [r for r in sorted(tf) if "_11n_" in r]
    res["transfer_functions_normalised"] = dict(
        label=LABEL, band_HU=list(GG_BAND), band_source="manuscript/draft_v1.md (Introduction: 'between -800 and -300 HU'; Fig. 3 caption)",
        method="A1 output y(HU) = sum_i w_i ramp_i(HU) + b on the analysis.py 8-window bank (175 HU each, -1000..400), evaluated on a 1-HU grid over "
               "-1000..400 and min-max normalised to 0-1. Band share = y_n(-300) - y_n(-800) (share of the normalised output range spanned by the "
               "band; = 500/1400 = 0.357 for the linear lung window). Because the learned functions are not monotonic (dip above soft tissue), "
               "the band share of total variation (sum |dy_n| in the band / over -1000..400) is also given. Global gain = (max - min of A1 output) / "
               "(max - min of A0 output = 1). Weights from results/analysis.json transfer_functions_A1 (model_desc.py; YOLO best.pt EMA weights).",
        per_run=TF,
        yolo11n_mean=dict(band_share=A.r4(np.mean([TF[r]["band_share_of_normalised_range"] for r in yolo])),
                          band_share_sd=A.r4(np.std([TF[r]["band_share_of_normalised_range"] for r in yolo], ddof=1)),
                          global_gain=A.r4(np.mean([TF[r]["global_gain_vs_A0"] for r in yolo]))),
        figure="results/figures/posthoc_tf_normalised.png / .pdf")
    tf_figure(hu, y0, curves, yolo)
    print("tf", {r: (v["band_share_of_normalised_range"], v["global_gain_vs_A0"]) for r, v in TF.items()}, flush=True)

    # ================================================================ 5. vessel contact adjusted for size
    import statsmodels, statsmodels.api as sm, statsmodels.formula.api as smf
    V = pd.read_csv(f"{OUT}/amend2_cache/refs_table.csv").set_index("aid").reindex(Rr.aid)
    assert V.vessel_contact.notna().all() and (V.type.values == t_lock).all()
    sub = M["subsolid"]; vc = V.vessel_contact.values; logd = np.log(Rr.diameter.values)
    vsd = float(vc[sub].std(ddof=1))
    base = pd.DataFrame(dict(vc=vc[sub] / vsd, logd=logd[sub], partsolid=(t_lock[sub] == "partsolid").astype(int), pid=nl["pat_of_ref"][sub]))
    from scipy.stats import spearmanr
    rho = spearmanr(vc[sub], Rr.diameter.values[sub])
    def fit(D, formula):
        for cs in ("exchangeable", "independence"):
            with np.errstate(all="ignore"):
                f = smf.gee(formula, groups="pid", data=D, family=sm.families.Binomial(),
                            cov_struct=sm.cov_struct.Exchangeable() if cs == "exchangeable" else sm.cov_struct.Independence()).fit(maxiter=200)
            if np.isfinite(f.params.values).all() and np.isfinite(f.bse.values).all(): break
        cf = f.conf_int()
        return dict(working_correlation=cs, n_rows=int(len(D)), n_clusters=int(D.pid.nunique()), terms={
            k: dict(coef=A.r4(f.params[k]), OR=A.r4(np.exp(f.params[k])), OR_ci=[A.r4(np.exp(cf.loc[k, 0])), A.r4(np.exp(cf.loc[k, 1]))], p=A.r4(f.pvalues[k]))
            for k in f.params.index})
    VG = {}
    for key, x in (("A0_11n", x0), ("A1_11n", x1), ("A0_retina", xr0), ("A1_retina", xr1)):
        D = base.assign(det=x[sub])
        VG[key] = dict(adjusted=fit(D, "det ~ vc + logd + partsolid"), unadjusted=fit(D, "det ~ vc"))
    # joint model: does the vessel-contact slope differ between A1 and A0 (seeds averaged)?
    J = pd.concat([base.assign(det=x0[sub], A1=0), base.assign(det=x1[sub], A1=1)], ignore_index=True)
    VG["joint_A0_A1_11n_interaction"] = fit(J, "det ~ (vc + logd + partsolid) * A1")
    res["vessel_contact_size_adjusted"] = dict(
        label=LABEL, statsmodels=statsmodels.__version__,
        model="logit E[detected] ~ vessel_contact (per SD) + log(diameter) + part-solid (ref nonsolid); GEE, Binomial (quasi-likelihood), "
              "exchangeable working correlation within participant (independence if non-finite), robust SEs. Outcome per nodule = detection "
              "fraction over seeds 0-2 for YOLO11n (seeds averaged per nodule, as in amend2) and binary for RetinaNet seed 0. NLST501 subsolid "
              "reference nodules at the protocol operating point. Unadjusted = vessel contact only. Joint model stacks A0 and A1 rows "
              "(same participant clusters) with arm interactions; vc:A1 tests a different vessel slope in A1.",
        n_subsolid=int(sub.sum()), vessel_contact_sd=A.r4(vsd), vessel_metric="results/amend2_cache/refs_table.csv vessel_contact (max Frangi vesselness in the r..r+3 mm shell)",
        spearman_vessel_vs_diameter=dict(rho=A.r4(rho.statistic), p=float(rho.pvalue)), fits=VG)
    print("vessel", {k: v["adjusted"]["terms"]["vc"]["OR"] for k, v in VG.items() if "adjusted" in v}, flush=True)

    res["notes"] = NOTES + [
        "All analyses in this file are POST HOC and were not prespecified; they were requested by an internal mock reviewer.",
        "The bootstrap resample matrices are rebuilt in this script exactly as analysis.main builds them (rng = default_rng(15), multinomial draws "
        "for lidc_test then nlst501, 10,000 resamples); the contrast/boot_mean code mirrors the closures inside analysis.main because they are not "
        "importable. The primary result is reproduced exactly as a check before any post hoc analysis.",
        "Matched-FP thresholds are derived on NLST501 (the test set) and are therefore optimistic for absolute sensitivity; they serve only to compare "
        "arms at equal FP burden.",
        "Unknown-type NLST501 nodules (2 under the locked labels) enter no type contrast."]
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(f"{OUT}/posthoc.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    summary(res)
    print("done in %.1f s" % res["runtime_s"], flush=True)


# ---------------------------------------------------------------------------------------------------------------------------- figure
def tf_figure(hu, y0, curves, yolo):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    import figstyle as FS; FS.apply(8)  # JJR: Arial/Liberation Sans 8 pt (same style as Figs 1-5)
    O = A.OKABE
    fig, ax = plt.subplots(figsize=(150 / 25.4, 105 / 25.4))  # plot size only: 150 mm, the width used in Online Resource 1
    ax.axvspan(*GG_BAND, color=O["sky"], alpha=0.25, hatch="//", ec=O["blue"], lw=0, label="Ground-glass band")
    ax.plot(hu, y0, color=O["black"], lw=1.6, ls="-", label="A0 lung window (0.357)")
    sty = [(O["verm"], "--", "o"), (O["blue"], "-.", "s"), (O["green"], ":", "^")]
    i8, i3 = np.argmin(abs(hu - GG_BAND[0])), np.argmin(abs(hu - GG_BAND[1]))
    for (col, ls, mk), r in zip(sty, yolo):
        y = curves[r]; ax.plot(hu, y, color=col, ls=ls, lw=1.4, marker=mk, markevery=140, ms=3.5, label=f"A1 YOLO11n seed {r[-1]} ({A.r4(y[i3] - y[i8]):.3f})")
    for r in curves:
        if "retina" in r:
            y = curves[r]; ax.plot(hu, y, color=O["purple"], ls=(0, (5, 1, 1, 1, 1, 1)), lw=1.3, marker="P", markevery=140, ms=3.5,
                                   label=f"A1 3D RetinaNet seed 0 ({A.r4(y[i3] - y[i8]):.3f})")
    for r in curves:  # YOLO26n replication (seed 0); added 19/12 (plot only)
        if "_26n_" in r:
            y = curves[r]; ax.plot(hu, y, color="0.35", ls=(0, (6, 2)), lw=1.3, marker="*", markevery=(70, 140), ms=5, mfc=O["yellow"], mec="black", mew=0.5,
                                   label=f"A1 YOLO26n seed 0 ({A.r4(y[i3] - y[i8]):.3f})")
    ax.set_xlim(-1000, 400); ax.set_ylim(-0.03, 1.03); tk = list(range(-1000, 401, 200)); ax.set_xticks(tk); ax.set_xticklabels([f"{t}".replace("-", "\u2212") for t in tk])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "\u2212")))
    ax.set_xlabel("CT number (HU)"); ax.set_ylabel("Normalized adapter output (0–1)"); ax.grid(alpha=0.3, lw=0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False, fontsize=8, handlelength=2.4, columnspacing=0.8, labelspacing=0.3)  # values in parentheses are explained in the caption (no in-figure title)
    fig.tight_layout(pad=0.3)
    for ext in ("png", "pdf"): fig.savefig(f"{FIG}/posthoc_tf_normalised.{ext}", dpi=600)
    plt.close(fig)


# --------------------------------------------------------------------------------------------------------------------------- summary
def pp(c):
    if not c or c.get("est") is None: return "n/a"
    return f"{100 * c['est']:+.1f} ({100 * c['ci'][0]:+.1f} to {100 * c['ci'][1]:+.1f})"


def summary(res):
    L = ["# Bài 15 - POST HOC sensitivity analyses", "",
         f"**{res['label']}.** None of these analyses is in protocol/Protocol_v1.md or its amendments. Generated {res['generated']} by "
         f"`src/posthoc.py` from existing detector outputs only. Paired participant-level bootstrap, {res['n_boot']:,} resamples, seed "
         f"{res['bootstrap_seed']}, same resample matrix as src/analysis.py. Differences in percentage points (pp), 95% percentile CIs.", "",
         "## Check", "", f"Primary A1 - A0 subsolid, YOLO11n, NLST501 (n = {res['check']['primary']['n']}): {pp(res['check']['primary'])} pp; "
         f"analysis.json {res['check']['analysis_json_primary']['est']} {res['check']['analysis_json_primary']['ci']}. Reproduced: **{res['check']['primary_reproduced']}**.", ""]
    m = res["matched_fp"]
    L += ["## 1. Matched false-positive rate (POST HOC)", "", m["method"], "",
          "### Realised FP/scan at the protocol threshold (1 FP/scan on LIDC validation)", "", "| Run | Threshold | FP/scan NLST501 | FP/scan LIDC test |", "|---|---|---|---|"]
    for r, v in m["realised_fp_at_protocol_threshold"]["per_run"].items():
        L.append(f"| {r} | {v['protocol_threshold']:.4f} | {v['fp_per_scan_nlst501']:.3f} | {v['fp_per_scan_lidc_test']:.3f} |")
    L += ["", "| Arm (mean over seeds) | FP/scan NLST501 | FP/scan LIDC test |", "|---|---|---|"]
    for k, v in m["realised_fp_at_protocol_threshold"]["per_arm"].items():
        L.append(f"| {k} | {v['fp_per_scan_nlst501_mean_over_seeds']:.3f} | {v['fp_per_scan_lidc_test_mean_over_seeds']:.3f} |")
    for f in ("1.0", "0.5"):
        a = m[f"at_{f}_fp_per_scan"]
        L += ["", f"### Matched at {f} FP/scan on NLST501 (threshold fixed inside the bootstrap)", "",
              "Realised FP/scan per run: " + ", ".join(f"{r} {v['fp_per_scan_nlst501']:.3f}" for r, v in a["per_run"].items()) + ".", "",
              "| Arm | Subsolid sens | Solid sens |", "|---|---|---|"]
        for k, v in a["sensitivity_per_arm"].items(): L.append(f"| {k} | {100 * v['subsolid']:.1f}% | {100 * v['solid']:.1f}% |")
        L += ["", "| Contrast | Subsolid, pp (95% CI) | n | Solid, pp (95% CI) | n |", "|---|---|---|---|---|"]
        for k, v in a["contrasts"].items(): L.append(f"| {k} | {pp(v['subsolid'])} | {v['subsolid']['n']} | {pp(v['solid'])} | {v['solid']['n']} |")
    L += ["", "### FROC / CPM differences (prespecified secondary 4, already in results/analysis.json; pointer only)", "",
          "| Contrast | CPM diff NLST501 (95% CI) | CPM diff LIDC test (95% CI) |", "|---|---|---|"]
    for k, v in m["froc_cpm_pointer"]["nlst501"].items():
        w = m["froc_cpm_pointer"]["lidc_test"].get(k)
        L.append(f"| {k} | {v['est']:+.4f} ({v['ci'][0]:+.4f} to {v['ci'][1]:+.4f}) | " + (f"{w['est']:+.4f} ({w['ci'][0]:+.4f} to {w['ci'][1]:+.4f})" if w else "n/a") + " |")
    L += ["", f"Source: {m['froc_cpm_pointer']['source']}."]
    s = res["per_seed"]
    L += ["", "## 2. Per-seed results, YOLO11n A1 - A0, NLST501 (POST HOC)", "", s["method"], "",
          "| Seed | Primary subsolid, pp (95% CI) | n | H2 solid, pp (95% CI) | n |", "|---|---|---|---|---|"]
    for k, v in s["per_seed"].items(): L.append(f"| {k[-1]} | {pp(v['primary_subsolid'])} | {v['primary_subsolid']['n']} | {pp(v['H2_solid'])} | {v['H2_solid']['n']} |")
    L.append(f"| seeds averaged (protocol) | {pp(s['seeds_averaged']['primary_subsolid'])} | {s['seeds_averaged']['primary_subsolid']['n']} | {pp(s['seeds_averaged']['H2_solid'])} | {s['seeds_averaged']['H2_solid']['n']} |")
    L += ["", f"Between-seed SD of the difference: primary {100 * s['between_seed_sd']['primary_subsolid']:.2f} pp; H2 {100 * s['between_seed_sd']['H2_solid']:.2f} pp."]
    a, b = res["alt_type_labels"]["a_protocol_rule"], res["alt_type_labels"]["b_rebuilt_reader_medians"]
    L += ["", "## 3. Alternative type labels (POST HOC)", "", "### (a) Written protocol rule", "", a["rule"], "",
          f"Nodules moved part-solid -> nonsolid: {a['n_moved_partsolid_to_nonsolid']} (total type changes {a['n_changed_total']}). Counts: {a['counts']} (locked {a['counts_locked']}).", "",
          "| Contrast | Labels | Nonsolid, pp (95% CI) | n | Part-solid, pp (95% CI) | n |", "|---|---|---|---|---|---|"]
    for k, lab in (("A1_A0_11n", "protocol rule"), ("A1_A0_11n_locked", "locked"), ("A1_A0_retina", "protocol rule"), ("A1_A0_retina_locked", "locked")):
        v = a[k]; L.append(f"| {'A1-A0 YOLO11n' if '11n' in k else 'A1-A0 RetinaNet'} | {lab} | {pp(v['nonsolid'])} | {v['nonsolid']['n']} | {pp(v['partsolid'])} | {v['partsolid']['n']} |")
    L += ["", "### (b) Rebuilt per-reader medians (tx_recon)", "", b["rule"], "",
          f"Reference nodules {b['n_reference']}; with a rebuilt value {b['n_with_rebuilt']}; **without (locked type kept) {b['n_without_rebuilt_kept_locked']}**. "
          f"Type changed for {b['n_type_changed']}, subsolid/solid side changed for {b['n_side_changed']}. Counts: {b['counts']}.", "",
          "| Endpoint | A1 - A0, pp (95% CI) | n | A1 sens | A0 sens |", "|---|---|---|---|---|",
          f"| Primary (subsolid) | {pp(b['primary_subsolid'])} | {b['primary_subsolid']['n']} | {100 * b['primary_subsolid']['sens_a']:.1f}% | {100 * b['primary_subsolid']['sens_b']:.1f}% |",
          f"| H2 (solid) | {pp(b['H2_solid'])} | {b['H2_solid']['n']} | {100 * b['H2_solid']['sens_a']:.1f}% | {100 * b['H2_solid']['sens_b']:.1f}% |", "",
          f"H2 lower CI > -3 pp under rebuilt labels: {b['H2_noninferior_margin_minus3pp']}."]
    t = res["transfer_functions_normalised"]
    L += ["", "## 4. Range-normalised A1 transfer functions (POST HOC)", "", t["method"], f"Band {t['band_HU']} HU; source: {t['band_source']}.", "",
          "| Run | Band share of normalised range | vs linear 0.357 (ratio) | Band share of total variation | Global gain (A1 range / A0 range) | Output min (HU) - max (HU) | Monotonic |", "|---|---|---|---|---|---|---|"]
    for r, v in t["per_run"].items():
        L.append(f"| {r} | {v['band_share_of_normalised_range']:.3f} | {v['band_share_ratio_vs_linear']:.2f} | {v['band_share_of_total_variation']:.3f} | {v['global_gain_vs_A0']:.2f} | "
                 f"{v['output_min']:.3f} ({v['hu_at_min']:.0f}) - {v['output_max']:.3f} ({v['hu_at_max']:.0f}) | {v['monotonic']} |")
    y = t["yolo11n_mean"]
    L += ["", f"YOLO11n mean over seeds: band share {y['band_share']:.3f} (SD {y['band_share_sd']:.3f}) vs 0.357 linear; global gain {y['global_gain']:.2f}.",
          f"Figure: {t['figure']} (84 mm wide, Arial 8-9 pt, Okabe-Ito colours with distinct line styles and markers, no in-figure title)."]
    v = res["vessel_contact_size_adjusted"]
    L += ["", "## 5. Vessel contact adjusted for size (POST HOC)", "", v["model"], "",
          f"NLST501 subsolid nodules n = {v['n_subsolid']}; vessel contact SD = {v['vessel_contact_sd']} (OR per 1 SD). Spearman rho(vessel contact, diameter) = "
          f"{v['spearman_vessel_vs_diameter']['rho']} (p = {v['spearman_vessel_vs_diameter']['p']:.2g}).", "",
          "| Arm | Model | OR vessel contact per SD (95% CI) | p | OR log diameter (95% CI) | OR part-solid (95% CI) | clusters | working corr. |", "|---|---|---|---|---|---|---|---|"]
    def orc(c): return f"{c['OR']:.2f} ({c['OR_ci'][0]:.2f}-{c['OR_ci'][1]:.2f})"
    for k, f in v["fits"].items():
        if "adjusted" not in f: continue
        for lab in ("unadjusted", "adjusted"):
            T = f[lab]["terms"]
            L.append(f"| {k} | {lab} | {orc(T['vc'])} | {T['vc']['p']:.4f} | {orc(T['logd']) if 'logd' in T else '-'} | {orc(T['partsolid']) if 'partsolid' in T else '-'} | "
                     f"{f[lab]['n_clusters']} | {f[lab]['working_correlation']} |")
    j = v["fits"]["joint_A0_A1_11n_interaction"]["terms"]
    L += ["", f"Joint A0 + A1 model (YOLO11n): vessel-contact x A1 interaction OR {orc(j['vc:A1'])}, p = {j['vc:A1']['p']:.4f}."]
    L += ["", "## Notes", ""] + [f"- {n}" for n in res["notes"]] + ["", f"Runtime: {res['runtime_s']} s (CPU, single process)."]
    open(f"{OUT}/posthoc_summary.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
