"""Replot Figure 8 from aggregate deformation densities and box summaries.

The main curves use Gaussian KDE with Scott's bandwidth multiplied by 1.10
(line) and 1.08 (fill). Each violin uses bandwidth factor 0.16 and is scaled
to its own peak. Box entries are low whisker, Q1, median, Q3 and high whisker
using the 1.5 IQR rule. Event-level jitter and outlier dots are omitted.
"""
import json
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent


def main():
    data = json.loads((ROOT / "fig08.json").read_text())
    fig = Figure(figsize=(13, 8))
    ax = fig.add_axes([.074, .081, .916, .905])
    line = "#38475c"
    x = np.linspace(0, 360, len(data["pdf"]))
    ax.fill_between(x, data["fill"], color="#d3dee9", alpha=.26)
    ax.plot(x, data["pdf"], color=line, lw=2.4, label="PDF")
    levels = [25, 50, 75, 95]
    colors = ["#6786b6", "#e59a48", "#6aa382", "#8164a7"]
    for pct, q, color in zip(levels, data["percentiles_mm"], colors):
        ax.axvline(q, ls="--", lw=2.2, color=color, label=f"{pct}th percentile: {q:.2f} mm")
        ax.scatter(q, 0, color=color, s=70, edgecolor="white", zorder=4)
    ax.set(xlim=(0, 360), ylim=(0, .0131))
    ax.tick_params(labelsize=12)
    ax.set_xlabel("Deformation (mm)", fontsize=14)
    ax.set_ylabel("Probability Density", fontsize=14)
    ax.grid(axis="y", color="#e5e7ea", ls="--", alpha=.5)
    ax.legend(loc="lower right", fontsize=13)
    tag = dict(fontfamily="serif", fontsize=15, fontweight="bold", ha="right")
    ax.text(.971, .222, "(a)", transform=ax.transAxes, **tag)

    fills = ["#c5ccd3", "#ced7e4", "#fae5d0", "#d9efe1", "#e9e4f5"]
    boxes = ["#596872", "#345686", "#ce8012", "#3b8560", "#5a4084"]
    for i, group in enumerate(data["groups"]):
        inset = ax.inset_axes([.4 + .3 * (i % 2), .77 - .25 * (i // 2), .26, .2])
        xx = np.linspace(0, group["xmax_mm"], len(group["violin"]))
        v = .4 * np.asarray(group["violin"])
        inset.fill_between(xx, -v, v, color=fills[i], alpha=.8, lw=0)
        low, q1, median, q3, high = group["box_mm"]
        inset.hlines(0, low, high, color=line, lw=1.1)
        inset.vlines([low, high], -.035, .035, color=line, lw=1.1)
        inset.fill_between([q1, q3], -.07, .07, color=boxes[i], edgecolor=line, alpha=.9)
        inset.vlines(median, -.07, .07, color=line, lw=2)
        inset.set(xlim=(0, xx[-1]), ylim=(-.44, .44), yticks=[])
        if i == 2:
            inset.set_xticks(np.arange(0, 16, 2.5))
        inset.tick_params(labelsize=9, colors=line)
        inset.grid(axis="x", color="#e5e7ea", ls="--", lw=.8)
        inset.set_axisbelow(True)
        for spine in inset.spines.values():
            spine.set_color("#78838b")
        label = "All Data;\n" if i == 0 else f"≤{levels[i - 1]}%; "
        inset.text(.98, .98, label + f"N={group['n']}", transform=inset.transAxes,
                   ha="right", va="top", fontsize=9, color=boxes[i])
        inset.text(.98, .055, f"({'bcdef'[i]})", transform=inset.transAxes, **tag)
        if i >= 3:
            inset.set_xlabel("Deformation (mm)", fontsize=10, color=line)

    (ROOT / "output").mkdir(exist_ok=True)
    fig.savefig(ROOT / "output" / "Fig08.png", dpi=300)


if __name__ == "__main__":
    main()
