"""Bài 15 figure style for the Japanese Journal of Radiology: Arial lettering (Liberation Sans, metric-compatible, when Arial is not
installed), 8-10 pt at the final width of 174 mm (6.85 in), lines >= 0.3 pt, fonts embedded as TrueType (pdf/ps fonttype 42)."""
import glob, subprocess
import matplotlib
from matplotlib import font_manager as fm

W_IN = 174 / 25.4  # JJR double-column width
_LIB = "/home/smart/.local/lo/root/usr/share/fonts/truetype/liberation/LiberationSans-*.ttf"


def family():
    have = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    if "Arial" in have: return "Arial"
    for f in glob.glob(_LIB): fm.fontManager.addfont(f)
    assert any(f.name == "Liberation Sans" for f in fm.fontManager.ttflist), "no Arial or Liberation Sans available"
    return "Liberation Sans"


def apply(base=8):
    matplotlib.rcParams.update({"font.family": family(), "font.size": base, "axes.labelsize": base, "axes.titlesize": base,
                                "xtick.labelsize": base, "ytick.labelsize": base, "legend.fontsize": base, "legend.title_fontsize": base,
                                "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "grid.linewidth": 0.5,
                                "hatch.linewidth": 0.6, "lines.linewidth": 1.2, "pdf.fonttype": 42, "ps.fonttype": 42,
                                "svg.fonttype": "none", "mathtext.fontset": "custom", "mathtext.rm": family()})


def panel_label(ax, s, x=-0.02, y=1.02):  # lowercase bold panel letter, 10 pt, top left outside the axes
    ax.text(x, y, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")
