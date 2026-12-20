"""Bài 15 Fig. 5 (JJR): example detections on NLST501 subsolid reference nodules, A0 versus A1, YOLO11n seed 0. Descriptive only.
Drawn from the saved candidate files (data/cand/A{0,1}_11n_s0_nlst501.csv) and the locked references (analysis.refs_for); no inference.
Operating thresholds (1 FP/scan on LIDC validation) are read from results/analysis.json and re-derived here with analysis.thr_at as a check.
Case choice (fixed rule, before viewing any image): subsolid (nonsolid or part-solid, reader-median type) reference nodules are put in four
cells by detection at the threshold (both arms, neither, A0 only, A1 only); within a cell the nodule whose diameter is closest to the median
subsolid diameter is taken, one nodule per participant, 2 + 2 + 1 + 1 cases, alternating nonsolid / part-solid within the two-case cells.
Images: axial slice through the reference centre, 60-mm crop, lung window (-1000 to 400 HU, = the A0 window), from
/media/smart/Data745/paper15/vol_nlst501/<series>.npz with the index mapping of src/detect.py (vol[row, col, k], z_mm = z0 + k).
No participant ID or series UID is printed. usage: nice -n 19 ~/paper_fm/venv/bin/python src/fig_examples.py [out_dir]"""
import os, sys, json, numpy as np, pandas as pd
os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A
import figstyle as FS
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, RegularPolygon

H = A.H; VOL = "/media/smart/Data745/paper15/vol_nlst501"; RUNS = ("A0_11n_s0", "A1_11n_s0"); HALF = 30.0; ZTOL = 2.0
COLR = dict(ref="#56B4E9", A0="#F0E442", A1="#D55E00")  # Okabe-Ito: sky (reference), yellow (A0 box), vermilion (A1 diamond)


def thresholds():
    res = json.load(open(f"{H}/results/analysis.json")); thr = {r: res["operating_points"][r]["threshold"] for r in RUNS}
    R = A.refs_for("lidc_val"); S = A.scans_for("lidc_val"); R["scan"] = R.scan.astype(str)
    for r in RUNS:  # check: recompute from the LIDC validation candidates
        C = A.match(pd.read_csv(f"{H}/data/cand/{r}_lidc_val.csv", dtype={"scan": str}), R)
        t = A.thr_at(C[C.hit < 0].score.values, len(S)); assert abs(t - thr[r]) < 1e-9, (r, t, thr[r])
    return thr


def select(thr):
    R = A.refs_for("nlst501"); R["scan"] = R.scan.astype(str); Rr = R[R.ref & R.type.isin(A.SUB)].copy()
    C = {}
    for r in RUNS:
        c = A.match(pd.read_csv(f"{H}/data/cand/{r}_nlst501.csv", dtype={"scan": str}), R); C[r] = c
        best = c[c.hit >= 0].groupby("hit").score.max(); Rr[r] = best.reindex(Rr.index).fillna(0.0).values > thr[r]
    med = Rr.diameter.median(); Rr["dd"] = (Rr.diameter - med).abs()
    cells = [("both", True, True, 2), ("neither", False, False, 2), ("A0 only", True, False, 1), ("A1 only", False, True, 1)]
    pick, used = [], set()
    for name, a0, a1, k in cells:
        cand = Rr[(Rr[RUNS[0]] == a0) & (Rr[RUNS[1]] == a1)].sort_values(["dd", "aid"])
        types = ["nonsolid", "partsolid"] if k == 2 else [None]
        for t in types:
            q = cand[~cand.patient.astype(str).isin(used)]; q = q[q.type == t] if t else q
            row = q.iloc[0]; used.add(str(row.patient)); pick.append((name, row))
        print(f"{name}: n = {len(cand)}")
    return pick, C, med


def label(name, t):
    t = {"nonsolid": "Nonsolid", "partsolid": "Part-solid"}[t]
    return {"both": f"{t}: detected by A0 and A1", "neither": f"{t}: missed by A0 and A1",
            "A0 only": f"{t}: detected by A0 only", "A1 only": f"{t}: detected by A1 only"}[name]


def draw(pick, C, thr, out):
    FS.apply(8); n = len(pick); nc = 3; nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(FS.W_IN, nr * 2.42 + 0.3), squeeze=False)
    for i, (ax, (name, r)) in enumerate(zip(axs.flat, pick)):
        z = np.load(f"{VOL}/{r.scan}.npz"); vol = z["vol"]; z0 = float(z["z0"]); sp = float(z["spacing"])
        k = int(np.clip(round(r.z_mm - z0), 0, vol.shape[2] - 1)); h = int(np.ceil(HALF / sp)); rc, cc = int(round(r.row)), int(round(r.col))
        pad = np.pad(vol[:, :, k].astype(np.float32), h, constant_values=-1024)
        im = pad[rc: rc + 2 * h + 1, cc: cc + 2 * h + 1]
        ext = [(-h - 0.5) * sp, (h + 0.5) * sp, (h + 0.5) * sp, (-h - 0.5) * sp]  # mm from the reference centre (x right, y down)
        ax.imshow(im, cmap="gray", vmin=-1000, vmax=400, extent=ext, interpolation="lanczos")
        ax.add_patch(Circle(((r.col - cc) * sp, (r.row - rc) * sp), radius=r.diameter / 2 + 3.0, fill=False, ec=COLR["ref"], lw=1.2, ls=(0, (3, 2))))
        for run, arm in zip(RUNS, ("A0", "A1")):
            c = C[run]; c = c[(c.scan == r.scan) & (c.score > thr[run]) & ((c.z_mm - r.z_mm).abs() <= max(ZTOL, r.diameter / 2))]
            for q in c.itertuples():
                x, y = (q.col - cc) * sp, (q.row - rc) * sp; s = max(q.r_px * sp, 3.0) + 2.0
                if abs(x) > HALF - 2 or abs(y) > HALF - 2: continue
                if arm == "A0": ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fill=False, ec=COLR["A0"], lw=1.1))
                else: ax.add_patch(RegularPolygon((x, y), 4, radius=s * 1.45, orientation=0, fill=False, ec=COLR["A1"], lw=1.1))
        ax.plot([HALF - 4 - 10, HALF - 4], [HALF - 4, HALF - 4], color="white", lw=1.6, solid_capstyle="butt")
        ax.text(HALF - 9, HALF - 5.5, "10 mm", color="white", ha="center", va="bottom", fontsize=8)
        ax.text(-HALF + 2.2, -HALF + 2.2, "abcdefgh"[i], color="white", fontsize=10, fontweight="bold", ha="left", va="top",
                bbox=dict(fc="black", ec="none", pad=1.6))  # dark patch: the letter stays readable on bright tissue
        ax.set_xlim(-HALF, HALF); ax.set_ylim(HALF, -HALF); ax.set_xticks([]); ax.set_yticks([])
    for ax in list(axs.flat)[n:]: ax.axis("off")
    from matplotlib.legend_handler import HandlerPatch
    class _HC(HandlerPatch):  # legend key drawn as the same dashed circle as in the panels
        def create_artists(self, legend, orig, xd, yd, w, h, fs, trans):
            c = Circle((xd + w / 2, yd + h / 2), radius=h * 0.75); self.update_prop(c, orig, legend); c.set_transform(trans); return [c]
    hs = [Circle((0, 0), 1, fill=False, ec=COLR["ref"], lw=1.2, ls=(0, (3, 2))),
          plt.Line2D([], [], color=COLR["A0"], marker="s", ms=8, mfc="none", mew=1.1, linestyle="none"),
          plt.Line2D([], [], color=COLR["A1"], marker="D", ms=8, mfc="none", mew=1.1, linestyle="none")]
    fig.legend(hs, ["Reference nodule (dashed circle)", "A0 candidate above threshold (square)", "A1 candidate above threshold (diamond)"], handler_map={Circle: _HC()},
               loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0), handletextpad=0.4, columnspacing=1.6)
    fig.tight_layout(rect=(0, 0.045, 1, 1), w_pad=0.6, h_pad=0.8)
    os.makedirs(out, exist_ok=True)
    for e in ("pdf", "png"): fig.savefig(f"{out}/Fig5_examples.{e}", dpi=300)
    return fig


if __name__ == "__main__":
    thr = thresholds(); print("thresholds (json = recomputed):", thr)
    pick, C, med = select(thr); print("median subsolid diameter %.2f mm" % med)
    for name, r in pick: print(f"  {name:8s} {r.type:9s} d={r.diameter:.1f} mm  A0={r[RUNS[0]]} A1={r[RUNS[1]]}  aid={r.aid}")
    draw(pick, C, thr, sys.argv[1] if len(sys.argv) > 1 else f"{H}/results/figures")
