"""Figure 1 (workflow) of bài 15, drawn by code from LIDC-IDRI development slices and protocol facts; no model output is shown.
usage: ~/paper13/venv/bin/python src/fig_workflow.py -> manuscript/figs/Figure_1.{pdf,png}"""
import os, sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from frontend import BANK
H = os.path.expanduser("~/paper15"); ST = "/media/smart/Data745/paper15/stacks"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.6, "pdf.fonttype": 42})
W, Ht = 185, 152; INK, MUT = "#1f2933", "#52606d"
COL = dict(a="#2a78d6", b="#b8610a", c="#1a8a5f", d="#6b4fc4", e="#c23b6a", f="#33617d")
WIN = [plt.cm.viridis(v) for v in np.linspace(0.05, 0.9, 8)]
import glob
def stack(k): return np.load(glob.glob(f"{ST}/*/LIDC-IDRI-{k}.npy")[0])
NS, PS, SO = ("0636_04987559_0272", 299, 164, 17), ("0016_34773630_0322", 276, 341, 19), ("0187_40925249_0304", 279, 354, 27)

fig = plt.figure(figsize=(W / 25.4, Ht / 25.4)); bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, Ht); bg.axis("off")


def T(x, y, s, **k): k.setdefault("color", INK); k.setdefault("va", "center"); k.setdefault("ha", "center"); return bg.text(x, y, s, zorder=6, **k)
def panel(k, n, x, y, w, h, title):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2", fc=COL[k] + "0d", ec=COL[k], lw=0.9))
    bg.add_patch(Circle((x + 5, y + h - 4.6), 2.7, fc=COL[k], ec="none", zorder=5)); T(x + 5, y + h - 4.7, n, color="w", weight="bold", fontsize=8)
    T(x + 9.3, y + h - 4.6, title, ha="left", weight="bold", fontsize=7.6)
def im(x, y, w, h, a, lo=-1000, hi=400, ec=INK, lw=0.8, z=3):
    ax = fig.add_axes([x / W, y / Ht, w / W, h / Ht], zorder=z); ax.imshow(a, cmap="gray", vmin=lo, vmax=hi, aspect="auto", interpolation="lanczos")
    ax.set_xticks([]); ax.set_yticks([]); [s.set(color=ec, lw=lw) for s in ax.spines.values()]; return ax
def box(x, y, w, h, s, c, fill="#ffffff", **k):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=c, lw=0.8, zorder=4)); T(x + w / 2, y + h / 2, s, **k)
def arr(p, q, c=INK, lw=1.1, st="-|>", rad=0): bg.add_patch(FancyArrowPatch(p, q, arrowstyle=st, mutation_scale=8, color=c, lw=lw, shrinkA=0, shrinkB=0, zorder=7, connectionstyle=f"arc3,rad={rad}"))
def crop(a, r, c, m=26): return a[r - m:r + m, c - m:c + m]


# 1 input ------------------------------------------------------------------------------------------------------------------
panel("a", "1", 1, 102, 55, 49, "Three CT slices")
s = stack(NS[0]); r, c = NS[1:3]
for i, (j, off) in enumerate(((2, 8), (1, 4), (0, 0))):
    ax = im(6 + off, 112.5 + off * 0.75, 27, 24, s[j][40:470, 10:500], ec="w", lw=1.1, z=3 + i)
ax.add_patch(Rectangle((c - 10 - 22, r - 40 - 22), 44, 44, fill=False, ec="#ffb000", lw=1.2))
T(19.5, 109.6, "z − 2,  z,  z + 2 mm", fontsize=6.6)
ax = im(43, 121.5, 11, 11, crop(s[1], r, c), ec="#ffb000", lw=1.3, z=8); T(48.5, 118, "Ground-\nglass\nnodule", fontsize=6.2, va="top")
T(28.5, 104.8, "1-mm volumes in HU, 512 × 512 pixels", color=MUT, fontsize=6.2)

# 2 bank -------------------------------------------------------------------------------------------------------------------
panel("b", "2", 60, 102, 124, 49, "Bank of eight contiguous HU windows (175 HU each)")
x0, tw, gp = 65.5, 12.9, 1.5
for i, (lo, hi) in enumerate(BANK):
    x = x0 + i * (tw + gp); im(x, 127.2, tw, tw - 0.6, crop(s[1], r, c), lo, hi, ec=WIN[i], lw=1.8)
ax = fig.add_axes([x0 / W, 110.5 / Ht, (8 * tw + 7 * gp) / W, 14.6 / Ht], zorder=3); ax.set_facecolor("none")
ax.axvspan(-800, -300, color="#ffb000", alpha=0.20, lw=0); ax.text(-550, 1.06, "ground-glass range", ha="center", va="bottom", fontsize=6.2, color=INK)
for i, (lo, hi) in enumerate(BANK): ax.plot([-1000, lo, hi, 400], [0, 0, 1, 1], color=WIN[i], lw=1.5)
ax.set_xlim(-1000, 400); ax.set_ylim(-0.04, 1.32); ax.set_yticks([0, 1]); ax.set_xticks([b[0] for b in BANK] + [400]); ax.tick_params(length=2, pad=1.5, labelsize=6)
[ax.spines[k].set_visible(False) for k in ("top", "right")]; [ax.spines[k].set(color=MUT, lw=0.6) for k in ("left", "bottom")]
T(122, 104.8, "CT number (HU).  3 slices × 8 windows = 24 channels;  the mean of the 8 windows is the usual lung window", color=MUT, fontsize=6.2)

# 3 adapters ---------------------------------------------------------------------------------------------------------------
panel("c", "3", 1, 51, 116, 47, "Intensity front-end: four arms, same detector")
cw = 26.6; names = (("A0", "Fixed lung window", "0 trainable\n(baseline)"), ("A1", "Learned window", "8 weights + 1 bias\n(proposed)"),
                    ("A2", "Free 24 → 3 mixing", "72 weights\n+ 3 biases"), ("A3", "Three fixed windows", "9 → 3 mixing,\n27 weights + 3 biases"))
for k, (a, t, p) in enumerate(names):
    x = 4 + k * (cw + 1.2); main = a == "A1"
    bg.add_patch(FancyBboxPatch((x, 54), cw, 35, boxstyle="round,pad=0,rounding_size=1.4", fc="#e3f4ec" if main else "#ffffff", ec=COL["c"], lw=1.8 if main else 0.7, zorder=2))
    T(x + cw / 2, 86, a, weight="bold", fontsize=8); T(x + cw / 2, 82.4, t, fontsize=6.4); T(x + cw / 2, 57.6, p, fontsize=6, color=MUT)
    ax = fig.add_axes([(x + 4.2) / W, 63.5 / Ht, (cw - 7) / W, 15.6 / Ht], zorder=4); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    if a in ("A0", "A1", "A3"):
        ax.set_xlim(-1100, 500); ax.set_ylim(-0.08, 1.12); [ax.spines[q].set_visible(False) for q in ("top", "right")]
        [ax.spines[q].set(color=MUT, lw=0.6) for q in ("left", "bottom")]; ax.set_xlabel("HU", fontsize=5.8, labelpad=1); ax.set_ylabel("gray level", fontsize=5.8, labelpad=1)
    if a == "A0": ax.plot([-1100, -1000, 400, 500], [0, 0, 1, 1], color=INK, lw=1.6)
    if a == "A1":
        b = np.linspace(-1000, 400, 9); y = np.linspace(0, 1, 9); ax.plot(b, y, color=COL["c"], lw=1.6)
        ax.scatter(b, y, s=11, color="w", edgecolor=COL["c"], lw=1.1, zorder=5)
        for q in (2, 4, 6): ax.annotate("", (b[q], y[q] + .27), (b[q], y[q] - .27), arrowprops=dict(arrowstyle="<->", color="#b8610a", lw=0.9, shrinkA=0, shrinkB=0))
    if a == "A3":
        for (lo, hi), q, ls in zip(((-850, -350), (-1000, 400), (-160, 240)), (WIN[2], INK, WIN[6]), ("--", "-", "-.")): ax.plot([-1100, lo, hi, 500], [0, 0, 1, 1], color=q, lw=1.3, ls=ls)
    if a == "A2":
        ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-.5, 24)
        ys = [y0 + i * 0.92 for y0 in (0, 8.2, 16.4) for i in range(8)]
        for yo in (3.2, 11.4, 19.6):
            for yi in ys: ax.plot([1.2, 8.6], [yi, yo], color=COL["c"], lw=0.25, alpha=0.75)
        ax.scatter([1.2] * 24, ys, s=4, c=WIN * 3, zorder=4); ax.scatter([8.6] * 3, [3.2, 11.4, 19.6], s=26, color="w", edgecolor=INK, lw=1, zorder=5)

# 4 detectors --------------------------------------------------------------------------------------------------------------
panel("d", "4", 121, 51, 63, 47, "Detector")
for i, hh in enumerate((20, 15, 10)): bg.add_patch(Rectangle((126 + i * 5.2, 77.3 - hh / 2 + 1), 3.8, hh, fc="#d9d1f5", ec=COL["d"], lw=0.8, zorder=4))
for i, hh in enumerate((10, 15, 20)): bg.add_patch(Rectangle((145 + i * 5.2, 77.3 - hh / 2 + 1), 3.8, hh, fc="#f1edfc", ec=COL["d"], lw=0.8, zorder=4))
arr((141, 78.3), (144.4, 78.3), COL["d"]); arr((160, 78.3), (164.5, 78.3), COL["d"])
ax = im(165.5, 70.8, 15, 15, crop(s[1], r, c, 30), ec=COL["d"]); ax.add_patch(Rectangle((19, 19), 22, 22, fill=False, ec="#ffb000", lw=1.3))
T(133, 66, "Backbone", fontsize=6.2); T(152, 66, "Neck and head", fontsize=6.2); T(173, 67.6, "Nodule box", fontsize=6.2)
T(152.5, 61, "YOLO11n, three seeds (main)", weight="bold", fontsize=6.6); T(152.5, 55.6, "Replication, A0 and A1 only:\nYOLO26n and a 3D RetinaNet", fontsize=6.2, color=MUT)

# 5 scan level -------------------------------------------------------------------------------------------------------------
panel("e", "5", 1, 1, 76, 46, "Whole-scan detection")
for i in range(3):
    ax = im(5 + i * 6.2, 19.5 + i * 2.6, 13.5, 13.5, crop(s[i], r, c, 30), ec="w", lw=1, z=3 + i); ax.add_patch(Rectangle((19, 19), 22, 22, fill=False, ec="#ffb000", lw=1.1))
T(18, 14.6, "Link boxes across\nslices into 3D candidates", fontsize=6.2); arr((32, 27), (37, 27), COL["e"])
box(38, 28, 36, 9.5, "LIDC validation, 89 scans:\nset 1 false positive per scan", COL["e"], fontsize=5.9)
arr((56, 28), (56, 23.6), COL["e"]); T(57.2, 25.8, "threshold frozen", ha="left", fontsize=6, color=MUT)
box(38, 13.8, 36, 9.5, "Main test: NLST, 492 scans\n1,612 reference nodules", COL["e"], fill="#fbe4ec", fontsize=6.1, weight="bold")
box(38, 4, 36, 7.4, "Second test: LIDC, 179 scans", COL["e"], fontsize=6.1)
arr((56, 13.8), (56, 11.8), COL["e"], st="-", lw=0.8); T(18, 6.8, "Trained on LIDC,\n629 scans", fontsize=6.2, color=MUT)

# 6 evaluation -------------------------------------------------------------------------------------------------------------
panel("f", "6", 81, 1, 103, 46, "Sensitivity by nodule type on NLST, A1 versus A0")
for i, (k, t, n) in enumerate(((NS, "Nonsolid", 91), (PS, "Part-solid", 365), (SO, "Solid", 1154))):
    x = 86 + i * 20 + (5 if i == 2 else 0); im(x, 20.2, 17, 17, crop(stack(k[0])[1], k[1], k[2]), ec=COL["f"], lw=1); T(x + 8.5, 17.6, t, weight="bold", fontsize=6.6); T(x + 8.5, 14.5, f"n = {n:,}", fontsize=6.2, color=MUT)
bg.plot([86, 86, 123, 123], [12.6, 11.6, 11.6, 12.6], color=COL["f"], lw=0.9); bg.plot([131, 131, 148, 148], [12.6, 11.6, 11.6, 12.6], color=COL["f"], lw=0.9)
T(104.5, 7.2, "Primary: subsolid\nhigher than A0?", fontsize=6.6, weight="bold"); T(139.5, 7.2, "Safety: solid\nloss below 3 points?", fontsize=6.6, weight="bold")
box(153.5, 14.5, 28, 22.5, "Paired difference\nin sensitivity\n\n95% CI from 10,000\npatient-level\nbootstraps", COL["f"], fontsize=6)

# links between panels
arr((56.2, 127), (59.8, 127), lw=1.8); arr((117.2, 74), (120.8, 74), lw=1.8); arr((77.2, 24), (80.8, 24), lw=1.8)
arr((90, 101.8), (90, 98.2), lw=1.8); arr((152, 50.8), (152, 49), lw=1.8, st="-"); bg.plot([152, 39], [49, 49], color=INK, lw=1.8, solid_capstyle="butt"); arr((39, 49), (39, 47.1), lw=1.8)
for e in ("pdf", "png"): fig.savefig(f"{H}/manuscript/figs/Figure_1.{e}", dpi=400 if e == "png" else 600)
