"""Bài 15 (JJR): redraw Figs 2-5 from the saved results JSON (no analysis rerun) with the unchanged plotting functions of
src/analysis.py (figures) and src/amend2_frangi.py (figure), whose in-figure titles were replaced by panel letters for JJR.
Fig 5 (example detections) is drawn by src/fig_examples.py from the saved candidate files; Fig 1 by src/fig_workflow.py.
All figures are 174 mm wide with Arial/Liberation Sans 8-10 pt (src/figstyle.py).
Also exports the submission files out/Fig1..Fig5 (.tif RGB 600 dpi, LZW; vector .pdf and .eps) and grayscale previews (scratch).
usage: PYTHONPATH=<folder with pymupdf> ~/paper_fm/venv/bin/python manuscript/make_figs.py [gray_preview_dir]"""
import os, sys, json, shutil
import matplotlib; matplotlib.use("Agg")
import matplotlib.figure as mfig
H = os.path.expanduser("~/paper15"); sys.path.insert(0, f"{H}/src"); OUT = f"{H}/manuscript/out"; os.makedirs(OUT, exist_ok=True)
import analysis as A
import amend2_frangi as B

_save = mfig.Figure.savefig
CUR = {}
def savefig(self, fname, *a, **k):  # also write the 600-dpi TIFF and the EPS next to the PDF, for the current submission figure
    _save(self, fname, *a, **k)
    if str(fname).endswith(".pdf") and CUR.get("n"):
        n = CUR["n"]; _save(self, f"{OUT}/Fig{n}.pdf"); _save(self, f"{OUT}/Fig{n}.eps")
        _save(self, f"{OUT}/Fig{n}.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"}, facecolor="white")
mfig.Figure.savefig = savefig

res = json.load(open(f"{H}/results/analysis.json")); am = json.load(open(f"{H}/results/amend2.json"))
froc = {s: {k: [v["froc"][str(f)] for f in A.FPS] for k, v in res["cpm"][s]["per_arm"].items()} for s in ("nlst501", "lidc_test")}
tf = res["transfer_functions_A1"]
# A.figures draws Fig 2 (FROC) first, then Fig 3 (transfer functions); track which one is being saved
order = iter([2, 3]); _f = A.figures
orig_tight = mfig.Figure.tight_layout
def tight(self, *a, **k):
    CUR["n"] = next(order, CUR.get("n")); return orig_tight(self, *a, **k)
mfig.Figure.tight_layout = tight
A.figures(froc, tf, res)
mfig.Figure.tight_layout = orig_tight
CUR["n"] = 4; B.figure(am["strata"], am["tubular_fp"])
# Fig. S1 (Online Resource 1, post hoc): redrawn from the saved weights with the unchanged curve code of src/posthoc.py (section 4); no analysis rerun
import numpy as np, posthoc as PHm
_lo, _hi = -1000.0, 400.0; _bank = [(_lo + i * 175.0, _lo + (i + 1) * 175.0) for i in range(8)]; _hu = np.linspace(_lo, _hi, 1401)
_ramps = np.stack([np.clip((_hu - a) / (b - a), 0, 1) for a, b in _bank], 0); _y0 = _ramps.mean(0); _curves = {}
for _r in sorted(tf):
    _y = (np.array(tf[_r]["w"])[:, None] * _ramps).sum(0) + tf[_r]["b"]; _curves[_r] = (_y - _y.min()) / (_y.max() - _y.min())
_ph = json.load(open(f"{H}/results/posthoc.json"))["transfer_functions_normalised"]["per_run"]
_i8, _i3 = np.argmin(abs(_hu + 800)), np.argmin(abs(_hu + 300))
for _r, _c in _curves.items(): assert abs(round(float(_c[_i3] - _c[_i8]), 4) - _ph[_r]["band_share_of_normalised_range"]) < 1e-4, _r  # same as posthoc.json
CUR["n"] = None; PHm.tf_figure(_hu, _y0, _curves, [r for r in sorted(tf) if "_11n_" in r])
import fig_examples as X
CUR["n"] = 5; _thr = X.thresholds(); _pick, _C, _ = X.select(_thr); X.draw(_pick, _C, _thr, A.FIG)

# Fig 1 (workflow, drawn by src/fig_workflow.py): vector PDF copied; TIFF/EPS rendered from the PDF at 600 dpi
import fitz
from PIL import Image
shutil.copy(f"{H}/manuscript/figs/Figure_1.pdf", f"{OUT}/Fig1.pdf")
pg = fitz.open(f"{OUT}/Fig1.pdf")[0]; pix = pg.get_pixmap(dpi=600, alpha=False)
im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples); im.save(f"{OUT}/Fig1.tif", compression="tiff_lzw", dpi=(600, 600))
print("Fig1", im.size, f"{pg.rect.width / 72 * 25.4:.0f} x {pg.rect.height / 72 * 25.4:.0f} mm")

for n in range(1, 6):
    im = Image.open(f"{OUT}/Fig{n}.tif")
    if im.mode != "RGB": im = im.convert("RGB"); im.save(f"{OUT}/Fig{n}.tif", compression="tiff_lzw", dpi=(600, 600))  # JJR: RGB
    im = Image.open(f"{OUT}/Fig{n}.tif"); print(f"Fig{n}.tif", im.mode, im.size, im.info.get("dpi"))
    if len(sys.argv) > 1:
        g = im.convert("L"); g.thumbnail((1800, 1800)); g.save(f"{sys.argv[1]}/Fig{n}_gray.png")
