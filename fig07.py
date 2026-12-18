"""Reproduce the statistical panels of Figure 7 from aggregated plot summaries.

Run python fig07.py to write output/Fig07.png. Requires NumPy and Matplotlib.
The map and individual jittered observations are omitted.

In fig07.json, each box holds the lower whisker, Q1, median, Q3 and upper
whisker (1.5 IQR rule). Density samples are evenly spaced over each range.
Curves summarize Gaussian kernel estimates with Scott bandwidths.
Monthly violin widths are scaled to the peak of the respective density.
The pooled curves use probability density in the original measurement units.
"""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

ROOT = Path(__file__).resolve().parent
GOLD = "#ffbe00"
PERCENTILE_COLORS = ["#278ee6", "#8746aa", "#1aa557", "#e27c20"]
PALETTE = [
    ("#1c775c", "#0c513f", "#70ab91", "#dde9e2"),
    ("#328d9d", "#125867", "#75adb6", "#e0ebed"),
]


def curve(record):
    values = np.asarray(record["density"])
    return np.linspace(*record["range"], len(values)), values


def inset(ax, pooled, soil, color):
    """Show the pooled density and its four percentile markers."""
    sub = ax.inset_axes([0.664, 0.600, 0.325, 0.305])
    x, y = curve(pooled)
    sub.fill_between(x, y, color=color, alpha=0.55)
    sub.plot(x, y, color=color, lw=0.75)
    for pct, shade in zip([25, 50, 75, 95], PERCENTILE_COLORS):
        q = pooled["percentiles"][str(pct)]
        label = f"{pct}%: {q:.2f}" if soil else f"{pct}%: {q:.0f}"
        sub.axvline(q, ls="--", color=shade, lw=0.78, label=label)
    # Reserve the right part of the frame for the legend.
    span = x[-1] - x[0]
    sub.set_xlim(x[0] - 0.05 * span, x[0] + 2.07 * span)
    sub.set_ylim(0, 1.05 * y.max())
    sub.set_yticks([0, 1, 2] if soil else [0, 0.003, 0.006])
    sub.set_xticks([0, 0.5, 1] if soil else [0, 300, 600],
                   labels=["0", "0.5", "1"] if soil else ["0", "300", "600"])
    sub.tick_params(pad=1.1, length=1.6)
    sub.set_title("PDF of soil moisture" if soil else "PDF of monthly rainfall (mm)", pad=1.7)
    sub.legend(loc="center right", frameon=False, handlelength=1, handletextpad=0.35,
               borderaxespad=0.4, borderpad=0, labelspacing=0.32)


def violin(ax, record, palette):
    _, edge, fill, shade = palette
    y, width = curve(record)
    ax.fill_betweenx(y, -0.46 * width, 0.46 * width, color=shade, lw=0)
    low, q1, median, q3, high = record["box"]
    ax.vlines(0, low, high, color=edge, lw=0.7)
    ax.hlines([low, high], -0.11, 0.11, color=edge, lw=0.7)
    ax.add_patch(Rectangle((-0.21, q1), 0.42, q3 - q1, facecolor=fill,
                           edgecolor=edge, lw=0.7, zorder=3))
    ax.hlines(median, -0.21, 0.21, color="#101419", lw=0.75, zorder=4)
    ax.set_xticks([])
    ticks = record["yticks"]
    ax.set_yticks(ticks, labels=[f"{t:g}" for t in ticks])
    ax.set(xlim=(-0.5, 0.5), ylim=record["ylim"])
    ax.tick_params(pad=0.85, length=1.5)
    ax.grid(axis="y")


def panel(fig, data, soil):
    palette = PALETTE[int(soil)]
    bar, edge = palette[:2]
    base = 0.516 if not soil else 0.024
    left, width = 0.085, 0.896
    ax = fig.add_axes([left, base + 0.175, width, 0.295])
    records = data["monthly"]
    means = np.array([r["mean"] for r in records])
    months = np.arange(12)
    limit = 1 if soil else 280
    ax.bar(months, means, width=0.70, color=bar, edgecolor=edge, lw=0.65)
    ax.plot(months, means, "o-", color=GOLD, lw=1.4, ms=4.2, zorder=3)
    ax.set_xticks(months, labels=[r["month"] for r in records])
    ax.set_yticks(np.arange(0, 1, 0.1) if soil else np.arange(0, 251, 50))
    ax.set(xlim=(-0.5, 11.5), ylim=(0, limit))
    ax.set_ylabel("Normalized soil moisture" if soil else "Rainfall (mm)")
    ax.grid()
    for j, value in enumerate(means):
        rise = max(means[max(j - 1, 0):j + 2]) - value
        shift = 0
        if soil and j == 7:
            shift = -0.18
        elif soil and j == 8:
            # Shift the September label off the falling segment below the inset.
            shift, rise = 0.20, rise * 0.42
        label = f"{value:.2f}" if soil else f"{value:.1f}"
        ax.text(j + shift, value + 0.033 * limit + 0.32 * rise, label,
                ha="center", va="bottom", bbox=dict(fc="white", ec="none", pad=0.2))
    handles = [
        Line2D([], [], color=GOLD, marker="o", lw=1.4, ms=4.2, label="Trend"),
        Patch(facecolor=bar, edgecolor=edge,
              label="Mean monthly soil moisture" if soil else "Mean monthly total rainfall"),
    ]
    ax.legend(handles=handles, loc="upper left", framealpha=1, edgecolor="none")
    ax.text(0.019, 0.70, "(c)" if soil else "(b)", transform=ax.transAxes,
            fontsize=10, fontweight="bold")
    inset(ax, data["pooled"], soil, bar)
    for j, x in enumerate(np.linspace(left, left + width - 0.034, 12)):
        small = fig.add_axes([x, base, 0.034, 0.133])
        violin(small, records[j], palette)
        if j == 0:
            small.set_ylabel("Soil moisture" if soil else "Rainfall (mm)")


def main():
    data = json.loads((ROOT / "fig07.json").read_text(encoding="utf-8"))
    plt.style.use("default")
    plt.rcParams.update({
        "font.family": "DejaVu Serif", "font.size": 8, "axes.titlesize": 8,
        "axes.linewidth": 0.55, "axes.axisbelow": True, "grid.linestyle": "--",
        "grid.linewidth": 0.45, "grid.color": "#cbd4d8", "xtick.major.size": 2.5,
        "ytick.major.size": 2.5, "xtick.major.width": 0.55, "ytick.major.width": 0.55,
    })
    fig = plt.figure(figsize=(6.3, 6.35))
    panel(fig, data["rainfall"], False)
    panel(fig, data["soil_moisture"], True)
    target = ROOT / "output" / "Fig07.png"
    target.parent.mkdir(exist_ok=True)
    fig.savefig(target, dpi=450)
    plt.close(fig)


if __name__ == "__main__":
    main()
