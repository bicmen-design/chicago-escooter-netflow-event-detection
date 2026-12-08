"""Graphical abstract. Run from the project root: python scripts/graphical_abstract.py
 Uses Calibri if installed, else Carlito (metric-compatible)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib import font_manager
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True); TABLES.mkdir(parents=True, exist_ok=True)

names = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Calibri" if "Calibri" in names else "Carlito"
plt.rcParams.update({"font.family": FONT, "font.size": 8})

GRAY, ORANGE, BLUE, DARK = "#8a939c", "#d9822b", "#1f5f8b", "#1f2a33"
DEF, SUR = "#c44e52", "#4c9a6a"
HEAD_BG = "#eef2f5"

W, H = 7.2, 4.0  # inches (~18.3 x 10.2 cm)
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

# headline
ax.text(W / 2, H - 0.28, "Lower forecasting error does not mean better critical-event detection",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=DARK)

# panel geometry
n, gap, x0, top, bot = 4, 0.28, 0.15, H - 0.6, 0.72
pw = (W - 2 * x0 - (n - 1) * gap) / n
titles = ["1  Data", "2  Hourly NetFlow", "3  NetFlow forecasting", "4  Event detection (Q90)"]
xs = [x0 + i * (pw + gap) for i in range(n)]
for i, x in enumerate(xs):
    ax.add_patch(FancyBboxPatch((x, bot), pw, top - bot, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="white", ec="#c5ccd3", lw=0.9))
    ax.add_patch(FancyBboxPatch((x, top - 0.36), pw, 0.36, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=HEAD_BG, ec="none"))
    ax.add_patch(Rectangle((x, top - 0.36), pw, 0.1, fc=HEAD_BG, ec="none"))
    ax.text(x + 0.1, top - 0.18, titles[i], ha="left", va="center", fontsize=9, fontweight="bold", color=DARK)
    if i < n - 1:
        ax.add_patch(FancyArrowPatch((x + pw + 0.03, (top + bot) / 2), (x + pw + gap - 0.03, (top + bot) / 2),
                                     arrowstyle="-|>", mutation_scale=12, color="#9aa4ad", lw=1.4))

cx = lambda i: xs[i] + pw / 2

# ---- panel 1: data (abstract grid of areas x hours) ----
ax.text(cx(0), top - 0.62, "Chicago e-scooter trips", ha="center", fontsize=8.5, color=DARK)
ax.text(cx(0), top - 0.9, "19.9 million", ha="center", fontsize=15, fontweight="bold", color=BLUE)
ax.text(cx(0), top - 1.12, "May 2022 – Dec 2025", ha="center", fontsize=8.5, color=DARK)
gx, gy, cs = xs[0] + 0.22, bot + 0.55, 0.115
import random; random.seed(3)
for r in range(6):
    for c in range(10):
        v = random.random()
        ax.add_patch(Rectangle((gx + c * cs, gy + r * cs), cs * 0.9, cs * 0.9,
                               fc=DEF if v < 0.15 else (SUR if v > 0.85 else "#dfe4e8"), ec="none"))
ax.text(cx(0), gy - 0.13, "77 areas × hourly panel", ha="center", va="top", fontsize=8.5, color=DARK)

# ---- panel 2: NetFlow definition ----
ax.text(cx(1), top - 0.66, "NetFlow = Arrivals − Departures", ha="center", fontsize=8, fontweight="bold", color=DARK)
bw = (pw - 0.3) / 2
for j, (lab, sub, col) in enumerate([("NetFlow < 0", "deficit", DEF), ("NetFlow > 0", "surplus", SUR)]):
    bx = xs[1] + 0.1 + j * (bw + 0.1)
    ax.add_patch(FancyBboxPatch((bx, top - 1.38), bw, 0.5, boxstyle="round,pad=0,rounding_size=0.05",
                                fc=col, ec="none", alpha=0.15))
    ax.text(bx + bw / 2, top - 1.03, lab, ha="center", fontsize=8, fontweight="bold", color=col)
    ax.text(bx + bw / 2, top - 1.24, sub, ha="center", fontsize=8, color=col)
ax.text(cx(1), top - 1.62, "Critical event", ha="center", fontsize=8.5, fontweight="bold", color=DARK)
ax.text(cx(1), top - 1.84, "|NetFlow| > area Q90 threshold", ha="center", fontsize=8, color=DARK)
ax.text(cx(1), top - 2.03, "estimated from earlier years only", ha="center", fontsize=8, color=DARK)
ax.text(cx(1), bot + 0.18, "Train 2022–23 · Validation 2024\nTest 2025", ha="center", fontsize=7.5, color="#5b6670")

# ---- small bar chart helper ----
def bars(i, labels, vals, cols, fmt, title, note, vmax):
    left, right = xs[i] + 0.12, xs[i] + pw - 0.12
    base, hmax = bot + 0.62, top - bot - 1.45
    ax.text(cx(i), top - 0.62, title, ha="center", fontsize=8.5, color=DARK)
    m = len(vals); slot = (right - left) / m; w = slot * 0.62
    for k, (l, v, c) in enumerate(zip(labels, vals, cols)):
        bx = left + k * slot + (slot - w) / 2; h = v / vmax * hmax
        ax.add_patch(Rectangle((bx, base), w, h, fc=c, ec="none"))
        ax.text(bx + w / 2, base + h + 0.05, fmt.format(v), ha="center", va="bottom", fontsize=9, fontweight="bold", color=c)
        ax.text(bx + w / 2, base - 0.06, l, ha="center", va="top", fontsize=7.5, color=DARK, linespacing=1.0)
    ax.plot([left, right], [base, base], color="#9aa4ad", lw=0.8)
    ax.text(cx(i), bot + 0.12, note, ha="center", va="bottom", fontsize=7.5, color="#5b6670", style="italic")

bars(2, ["XGBoost\n(best ML)", "Seasonal\nt−168"], [5.656, 7.432], [GRAY, ORANGE], "{:.3f}",
     "Test RMSE (lower = better)", "ML regressors: lowest error", 8.0)
bars(3, ["XGBoost\nregression", "Seasonal\nt−168", "Direct\nclassifier"], [0.145, 0.389, 0.492], [GRAY, ORANGE, BLUE],
     "{:.3f}", "Test F1-score (higher = better)", "Direct LightGBM: recall 0.70", 0.55)

# bottom takeaway
ax.text(W / 2, 0.36, "Regression models shrink extreme NetFlow values and miss critical events.\nTraining directly for the event task raises the Q90 F1-score to 0.492, about three times the regression-based score.", ha="center", va="center", fontsize=8.5, color=DARK, linespacing=1.4)

out = str(FIGURES / "graphical_abstract")
fig.savefig(out + ".png", dpi=600); fig.savefig(out + ".pdf"); fig.savefig(out + ".tiff", dpi=600)
print("font:", FONT)
