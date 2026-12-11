"""Draw the chart key (same every day)."""
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from charts import MM, W_MM, STYLE, INK, DARK, MID, LIGHT, PALE, AFTER

items = [
    ("daily", "daily level from tonight's letter"),
    ("weekly", "weekly level (from the weekly letter)"),
    ("singles", "single prints (one 30-min period only)"),
    ("minor", "minor supply / demand"),
    ("line", "key price: spike base, OR low, LAAF level"),
    ("ref", "reference: RTH high/low, prior low/high"),
    ("setup", "graded setup — badge = his grade"),
    ("after", "grey bars = after the letter came out"),
    ("vp", "volume profile: dark = 70% value area, line = POC"),
]
H = 37
fig = plt.figure(figsize=(W_MM * MM, H * MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W_MM); ax.set_ylim(0, H); ax.axis("off")
ax.text(1, H - 3, "HOW TO READ THE CHARTS", fontsize=8, fontweight="bold", va="center")
ax.text(W_MM - 1, H - 3, "Times are Pacific. Prices = the contract he uses.", fontsize=6.6, va="center", ha="right", color=DARK)
for i, (k, txt) in enumerate(items):
    col, row = i % 2, i // 2
    x0, y = 1 + col * 71, H - 9 - row * 6.2
    sw = 13
    if k == "vp":
        import numpy as np
        ys = np.linspace(y - 2.4, y + 2.4, 9); ws = [2, 4, 7, 11, 13, 9, 6, 3, 1.5]
        for j, (yy, ww) in enumerate(zip(ys, ws)):
            ax.add_patch(Rectangle((x0, yy - 0.3), ww, 0.6, fc=LIGHT if 2 <= j <= 6 else PALE, ec="none"))
        ax.plot([x0, x0 + 13.5], [ys[4], ys[4]], color=INK, lw=1.0)
    elif k == "after":
        for j, c in enumerate([INK, INK, AFTER, AFTER, AFTER]):
            xx = x0 + 1.5 + j * 2.4
            ax.plot([xx, xx], [y - 2, y + 2], color=c, lw=0.6)
            ax.add_patch(Rectangle((xx - 0.6, y - 1 + (j % 2) * 0.6), 1.2, 1.4, fc=c if j % 2 else "white", ec=c, lw=0.6))
    else:
        fill, ec, ls, lw, hatch = STYLE[k]
        if k in ("line", "ref"):
            ax.plot([x0, x0 + sw], [y, y], color=ec, lw=lw, ls=ls)
        else:
            if fill:
                ax.add_patch(Rectangle((x0, y - 1.5), sw, 3, fc=fill, ec="none", hatch=hatch))
            for yy in (y - 1.5, y + 1.5):
                ax.plot([x0, x0 + sw], [yy, yy], color=ec, lw=lw, ls=ls)
            if k == "setup":
                ax.text(x0 + sw + 1.2, y, "A-", fontsize=6.4, fontweight="bold", color="white", va="center",
                        bbox=dict(boxstyle="round,pad=0.2", fc=INK, ec=INK))
    ax.text(x0 + sw + (6.5 if k == "setup" else 2), y, txt, fontsize=6.9, va="center")
fig.savefig(sys.argv[1], dpi=400, facecolor="white")
from PIL import Image
Image.open(sys.argv[1]).convert("L").save(sys.argv[1])
