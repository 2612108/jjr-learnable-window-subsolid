"""Bài 15 POST HOC: subsolid-only FROC / CPM (requested by a second mock reviewer, 19 Dec 2026). NOT PRESPECIFIED: the protocol CPM
(secondary 4) is over all reference nodules; this script restricts the sensitivity axis to subsolid (nonsolid + part-solid, locked reader
type) nodules. False positives per scan are unchanged (all false positives of all NLST501 scans), so each FROC point uses the same
thresholds as the all-nodule FROC. CPU only, existing candidate files only (data/cand/*.csv); no training, no inference.
Machinery imported unchanged from src/analysis.py (refs_for, scans_for, evaluate_run, froc_point, froc_boot, ci, r4). Bootstrap matrices are
rebuilt exactly as in analysis.main (rng seed 15, 10,000 participant resamples, draw order lidc_test then nlst501), so the all-nodule CPM is
reproduced first as a check. Arm CPM = mean of the per-seed CPMs (YOLO11n seeds 0-2), as in analysis.py; RetinaNet = seed 0.
usage: CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 ~/paper_fm/venv/bin/python src/posthoc_cpm_subsolid.py"""
import os, sys, json, datetime, numpy as np, pandas as pd
os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A

LABEL = "POST HOC (not prespecified; second mock review 19/12/2026; descriptive, does not change the protocol H1 decision)"


def main():
    started = datetime.datetime.now().isoformat(timespec="seconds")
    avail = [r for r in A.EXPECTED if all(os.path.exists(f"{A.H}/data/cand/{r}_{s}.csv") for s in A.SETS)]
    ctx = {}; rng = np.random.default_rng(A.SEED)
    for set_ in A.SETS:  # identical to analysis.main
        R = A.refs_for(set_); S = A.scans_for(set_); S["scan"] = S.scan.astype(str); R["scan"] = R.scan.astype(str)
        pats = pd.Index(sorted(S.patient.astype(str).unique())); s_p = pats.get_indexer(S.patient.astype(str))
        Rr = R[R.ref].reset_index(drop=True); n_p = pats.get_indexer(Rr.patient.astype(str)); assert (n_p >= 0).all()
        c = dict(R=R, Rr=Rr, S=S, scan_idx={s: i for i, s in enumerate(S.scan)}, n_scans=len(S), n_pat=len(pats))
        if set_ in A.TESTS:
            Wp = rng.multinomial(len(pats), np.full(len(pats), 1.0 / len(pats)), size=A.NB).astype(np.float32)
            c.update(W_nod=Wp[:, n_p], W_scan=Wp[:, s_p])
        ctx[set_] = c
    out = dict(label=LABEL, generated=started, n_boot=A.NB, bootstrap_seed=A.SEED, runs=avail, sets={})
    for s in A.TESTS:
        c = ctx[s]; t = c["Rr"].type.values; msub = np.isin(t, A.SUB)
        res = dict(n_subsolid=int(msub.sum()), n_scans=c["n_scans"], per_run={}, per_arm={}, arm_differences={}, check_all_nodule_cpm={})
        boots = {}; ball = {}
        for run in avail:
            if run not in EV: EV[run] = A.evaluate_run(run, ctx)
            e = EV[run][s]
            pt = A.froc_point(e["best"][msub], e["fp_scores"], c["n_scans"])
            bt = A.froc_boot(e["best"][msub], e["fp_scores"], e["fp_scan"], c["W_scan"], c["W_nod"][:, msub]); boots[run] = bt
            pa = A.froc_point(e["best"], e["fp_scores"], c["n_scans"]); res["check_all_nodule_cpm"][run] = A.r4(np.mean(pa))
            res["per_run"][run] = dict(froc=dict(zip(map(str, A.FPS), map(A.r4, pt))), cpm=A.r4(np.mean(pt)), cpm_ci=[A.r4(v) for v in A.ci(bt.mean(1))])
            print(s, run, "subsolid CPM %.4f  all CPM %.4f" % (np.mean(pt), np.mean(pa)), flush=True)
        armb = {}
        for det, arms in (("11n", A.ARMS11), ("retina", ["A0", "A1"]), ("26n", ["A0", "A1"])):
            for a in arms:
                rs = [f"{a}_{det}_s{x}" for x in (A.SEEDS11 if det == "11n" else [0])]
                if not all(r in boots for r in rs): continue
                pts = np.mean([[res["per_run"][r]["froc"][str(f)] for f in A.FPS] for r in rs], 0)
                bt = np.mean([boots[r] for r in rs], 0); armb[f"{a}_{det}"] = bt
                res["per_arm"][f"{a}_{det}"] = dict(runs=rs, froc=dict(zip(map(str, A.FPS), map(A.r4, pts))), cpm=A.r4(pts.mean()),
                                                    cpm_ci=[A.r4(v) for v in A.ci(bt.mean(1))])
        for det, prs in (("11n", [("A1", "A0"), ("A2", "A0"), ("A2", "A1"), ("A3", "A0")]), ("retina", [("A1", "A0")]), ("26n", [("A1", "A0")])):
            for a, b in prs:
                ka, kb = f"{a}_{det}", f"{b}_{det}"
                if ka in armb and kb in armb:
                    d = armb[ka].mean(1) - armb[kb].mean(1)
                    res["arm_differences"][f"{a}-{b}_{det}"] = dict(est=A.r4(res["per_arm"][ka]["cpm"] - res["per_arm"][kb]["cpm"]), ci=[A.r4(v) for v in A.ci(d)])
        out["sets"][s] = res
    # check against analysis.json (all-nodule per-run CPM must match)
    aj = json.load(open(f"{A.OUT}/analysis.json"))
    out["check_matches_analysis_json"] = {s: all(abs(out["sets"][s]["check_all_nodule_cpm"][r] - aj["cpm"][s]["per_run"][r]["cpm"]) < 1e-4 for r in avail) for s in A.TESTS}
    json.dump(out, open(f"{A.OUT}/posthoc_cpm_subsolid.json", "w"), indent=1)
    print(json.dumps({s: dict(per_arm={k: v["cpm"] for k, v in out["sets"][s]["per_arm"].items()}, diff=out["sets"][s]["arm_differences"]) for s in A.TESTS}, indent=1))
    print("check", out["check_matches_analysis_json"])


EV = {}
if __name__ == "__main__":
    main()
