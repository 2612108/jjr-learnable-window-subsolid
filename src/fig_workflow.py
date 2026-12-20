"""Figure 1 (workflow) of bài 15, drawn by code from LIDC-IDRI development slices and protocol facts; no model output is shown.
JJR layout: 174 mm wide (1 drawing unit = 1 mm), Arial/Liberation Sans, body text 8 pt, panel titles 9 pt, panel letters a-f 10 pt.
usage: ~/paper13/venv/bin/python src/fig_workflow.py -> manuscript/figs/Figure_1.{pdf,png}"""
import os, sys, glob, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from frontend import BANK
import figstyle as FS
H = os.path.expanduser("~/paper15"); ST = "/media/smart/Data745/paper15/stacks"
FS.apply(8)
W, Ht = 174, 196; INK, MUT = "#1f2933", "#52606d"; B, TT = 8, 9
COL = dict(a="#2a78d6", b="#b8610a", c="#1a8a5f", d="#6b4fc4", e="#c23b6a", f="#33617d")
WIN = [plt.cm.viridis(v) for v in np.linspace(0.05, 0.9, 8)]
def stack(k): return np.load(glob.glob(f"{ST}/*/LIDC-IDRI-{k}.npy")[0])
NS, PS, SO = ("0636_04987559_0272", 299, 164, 17), ("0016_34773630_0322", 276, 341, 19), ("0187_40925249_0304", 279, 354, 27)

fig = plt.figure(figsize=(W / 25.4, Ht / 25.4)); bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, Ht); bg.axis("off")


def T(x, y, s, **k):
    k.setdefault("color", INK); k.setdefault("va", "center"); k.setdefault("ha", "center"); k.setdefault("fontsize", B); return bg.text(x, y, s, zorder=6, **k)
def panel(k, x, y, w, h, title):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2", fc=COL[k] + "0d", ec=COL[k], lw=0.9))
    bg.add_patch(Circle((x + 4.6, y + h - 4.6), 2.8, fc=COL[k], ec="none", zorder=5)); T(x + 4.6, y + h - 4.8, k, color="w", weight="bold", fontsize=10)
    T(x + 9, y + h - 4.6, title, ha="left", weight="bold", fontsize=TT)
def im(x, y, w, h, a, lo=-1000, hi=400, ec=INK, lw=0.8, z=3):
    ax = fig.add_axes([x / W, y / Ht, w / W, h / Ht], zorder=z); ax.imshow(a, cmap="gray", vmin=lo, vmax=hi, aspect="auto", interpolation="lanczos")
    ax.set_xticks([]); ax.set_yticks([]); [s.set(color=ec, lw=lw) for s in ax.spines.values()]; return ax
def box(x, y, w, h, s, c, fill="#ffffff", **k):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=c, lw=0.8, zorder=4)); T(x + w / 2, y + h / 2, s, **k)
def arr(p, q, c=INK, lw=1.1, st="-|>", rad=0): bg.add_patch(FancyArrowPatch(p, q, arrowstyle=st, mutation_scale=8, color=c, lw=lw, shrinkA=0, shrinkB=0, zorder=7, connectionstyle=f"arc3,rad={rad}"))
def crop(a, r, c, m=26): return a[r - m:r + m, c - m:c + m]


# a input ------------------------------------------------------------------------------------------------------------------
panel("a", 1, 137, 52, 58, "Three CT slices")
s = stack(NS[0]); r, c = NS[1:3]
for i, (j, off) in enumerate(((2, 8), (1, 4), (0, 0))):
    ax = im(3 + off, 152 + off * 0.75, 25, 23, s[j][40:470, 10:500], ec="w", lw=1.1, z=3 + i)
ax.add_patch(Rectangle((c - 10 - 22, r - 40 - 22), 44, 44, fill=False, ec="#ffb000", lw=1.2))
T(15.5, 148.6, "z − 2, z, z + 2 mm")
ax = im(39.5, 166, 11.5, 11.5, crop(s[1], r, c), ec="#ffb000", lw=1.3, z=8); T(45.2, 164, "Ground-\nglass\nnodule", va="top")
T(27, 141.8, "1-mm volumes in HU,\n512 × 512 pixels", color=MUT)

# b bank -------------------------------------------------------------------------------------------------------------------
panel("b", 56, 137, 117, 58, "Bank of eight contiguous HU windows (175 HU each)")
x0, tw, gp = 60, 12.6, 1.4
for i, (lo, hi) in enumerate(BANK):
    x = x0 + i * (tw + gp); im(x, 173, tw, tw - 0.6, crop(s[1], r, c), lo, hi, ec=WIN[i], lw=1.8)
ax = fig.add_axes([(x0 + 5) / W, 154 / Ht, (8 * tw + 7 * gp - 9) / W, 14.6 / Ht], zorder=3); ax.set_facecolor("none")
ax.axvspan(-800, -300, color="#fde9c0", lw=0); ax.text(-550, 1.07, "ground-glass range", ha="center", va="bottom", fontsize=B, color=INK)
for i, (lo, hi) in enumerate(BANK): ax.plot([-1000, lo, hi, 400], [0, 0, 1, 1], color=WIN[i], lw=1.5)
ax.set_xlim(-1000, 400); ax.set_ylim(-0.04, 1.4); ax.set_yticks([0, 1]); ax.set_xticks([b[0] for b in BANK] + [400]); ax.tick_params(length=2, pad=1.5, labelsize=B)
[ax.spines[k].set_visible(False) for k in ("top", "right")]; [ax.spines[k].set(color=MUT, lw=0.6) for k in ("left", "bottom")]
T(114.5, 143, "CT number (HU). 3 slices × 8 windows = 24 channels;\nthe mean of the 8 windows is the usual lung window", color=MUT)

# c adapters ---------------------------------------------------------------------------------------------------------------
panel("c", 1, 71, 117, 62, "Intensity front-end: four arms, same detector")
cw = 26.4; names = (("A0", "Fixed lung\nwindow", "0 trainable\n(baseline)"), ("A1", "Learnable transfer\nfunction", "8 weights +\n1 bias"),
                    ("A2", "Free 24-to-3\nmixing", "72 weights +\n3 biases"), ("A3", "Three fixed\nwindows", "9-to-3 mixing:\n27 weights +\n3 biases"))
for k, (a, t, p) in enumerate(names):
    x = 4.3 + k * (cw + 1.6); main = a == "A1"
    bg.add_patch(FancyBboxPatch((x, 74), cw, 47, boxstyle="round,pad=0,rounding_size=1.4", fc="#e3f4ec" if main else "#ffffff", ec=COL["c"], lw=1.8 if main else 0.7, zorder=2))
    T(x + cw / 2, 117.8, a, weight="bold", fontsize=TT); T(x + cw / 2, 111.4, t); T(x + cw / 2, 80.6, p, color=MUT)
    ax = fig.add_axes([(x + 6) / W, 91.5 / Ht, (cw - 9) / W, 13.5 / Ht], zorder=4); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    if a in ("A0", "A1", "A3"):
        ax.set_xlim(-1100, 500); ax.set_ylim(-0.08, 1.12); [ax.spines[q].set_visible(False) for q in ("top", "right")]
        [ax.spines[q].set(color=MUT, lw=0.6) for q in ("left", "bottom")]; ax.set_xlabel("HU", fontsize=B, labelpad=1); ax.set_ylabel("gray level", fontsize=B, labelpad=1)
    if a == "A0": ax.plot([-1100, -1000, 400, 500], [0, 0, 1, 1], color=INK, lw=1.6)
    if a == "A1":
        b = np.linspace(-1000, 400, 9); y = np.linspace(0, 1, 9); ax.plot(b, y, color=COL["c"], lw=1.6)
        ax.scatter(b, y, s=10, color="w", edgecolor=COL["c"], lw=1.0, zorder=5)
        for q in (2, 4, 6): ax.annotate("", (b[q], y[q] + .27), (b[q], y[q] - .27), arrowprops=dict(arrowstyle="<->", color="#b8610a", lw=0.9, shrinkA=0, shrinkB=0))
    if a == "A3":
        for (lo, hi), q, ls in zip(((-850, -350), (-1000, 400), (-160, 240)), (WIN[2], INK, WIN[6]), ("--", "-", "-.")): ax.plot([-1100, lo, hi, 500], [0, 0, 1, 1], color=q, lw=1.3, ls=ls)
    if a == "A2":
        ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-.5, 24)
        ys = [y0 + i * 0.92 for y0 in (0, 8.2, 16.4) for i in range(8)]
        for yo in (3.2, 11.4, 19.6):
            for yi in ys: ax.plot([1.2, 8.6], [yi, yo], color=COL["c"], lw=0.35, alpha=1)
        ax.scatter([1.2] * 24, ys, s=4, c=WIN * 3, zorder=4); ax.scatter([8.6] * 3, [3.2, 11.4, 19.6], s=24, color="w", edgecolor=INK, lw=1, zorder=5)

# d detector ---------------------------------------------------------------------------------------------------------------
panel("d", 122, 71, 51, 62, "Detector")
for i, hh in enumerate((20, 15, 10)): bg.add_patch(Rectangle((124.5 + i * 4.6, 110 - hh / 2), 3.4, hh, fc="#d9d1f5", ec=COL["d"], lw=0.8, zorder=4))
for i, hh in enumerate((10, 15, 20)): bg.add_patch(Rectangle((141 + i * 4.6, 110 - hh / 2), 3.4, hh, fc="#f1edfc", ec=COL["d"], lw=0.8, zorder=4))
arr((137.6, 110), (140.4, 110), COL["d"]); arr((154.4, 110), (157.2, 110), COL["d"])
ax = im(157.8, 103.5, 13, 13, crop(s[1], r, c, 30), ec=COL["d"]); ax.add_patch(Rectangle((19, 19), 22, 22, fill=False, ec="#ffb000", lw=1.3))
T(130.5, 96.2, "Backbone"); T(148, 96.2, "Neck and\nhead"); T(164.3, 99, "Nodule\nbox")
T(147.5, 86.6, "YOLO11n, three seeds\n(main)", weight="bold"); T(147.5, 77.4, "Replication, A0 and A1\nonly: YOLO26n and a\n3D RetinaNet", color=MUT)

# e scan level -------------------------------------------------------------------------------------------------------------
panel("e", 1, 1, 70, 66, "Whole-scan detection")
for i in range(3):
    ax = im(3 + i * 5.5, 34 + i * 2.4, 12.5, 12.5, crop(s[i], r, c, 30), ec="w", lw=1, z=3 + i); ax.add_patch(Rectangle((19, 19), 22, 22, fill=False, ec="#ffb000", lw=1.1))
T(15, 25.5, "Link boxes across\nslices into 3D\ncandidates"); T(15, 9.5, "Trained on\nLIDC-IDRI,\n629 scans", color=MUT)
arr((27.6, 30.2), (30.6, 30.2), COL["e"])
box(31, 46, 37.5, 12.5, "LIDC-IDRI validation,\n89 scans: set 1 false\npositive per scan", COL["e"])
arr((42, 46), (42, 36.6), COL["e"]); T(44, 41.3, "threshold\nfrozen", ha="left", color=MUT)
box(31, 24, 37.5, 12.5, "Main test: NLST501,\n492 scans, 1,612\nreference nodules", COL["e"], fill="#fbe4ec", weight="bold")
box(31, 5, 37.5, 10, "Second test:\nLIDC-IDRI, 179 scans", COL["e"])
arr((49.75, 24), (49.75, 15), COL["e"], st="-", lw=0.8)

# f evaluation -------------------------------------------------------------------------------------------------------------
panel("f", 74, 1, 99, 66, "A1 versus A0 by nodule type on NLST501")
for (k, t, n), x in zip(((NS, "Nonsolid", 91), (PS, "Part-solid", 365), (SO, "Solid", 1154)), (78, 97, 118)):
    im(x, 37.5, 16, 16, crop(stack(k[0])[1], k[1], k[2]), ec=COL["f"], lw=1); T(x + 8, 34.2, t, weight="bold"); T(x + 8, 30.6, f"n = {n:,}", color=MUT)
bg.plot([78, 78, 113, 113], [27.6, 26.6, 26.6, 27.6], color=COL["f"], lw=0.9); bg.plot([118, 118, 134, 134], [27.6, 26.6, 26.6, 27.6], color=COL["f"], lw=0.9)
T(95.5, 20.5, "Primary: subsolid\nhigher than A0?", weight="bold"); T(126, 20.5, "Safety: solid loss\nbelow 3 points?", weight="bold")
box(141.5, 13, 29.5, 41, "Paired difference\nin sensitivity\n\n95% CI from\n10,000\nparticipant-level\nbootstrap\nresamples", COL["f"], linespacing=1.3)

# links between panels
arr((53.2, 166), (55.8, 166), lw=1.8); arr((118.2, 102), (121.8, 102), lw=1.8); arr((71.2, 30.2), (73.8, 30.2), lw=1.8)
arr((90, 136.8), (90, 133.2), lw=1.8); arr((147.5, 70.8), (147.5, 69), lw=1.8, st="-"); bg.plot([147.5, 36], [69, 69], color=INK, lw=1.8, solid_capstyle="butt"); arr((36, 69), (36, 67.1), lw=1.8)
for e in ("pdf", "png"): fig.savefig(f"{H}/manuscript/figs/Figure_1.{e}", dpi=400 if e == "png" else 600)
