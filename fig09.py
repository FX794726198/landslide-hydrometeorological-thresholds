"""Replot Figure 9 from aggregate density grids for durations below 340 h.

The joint Gaussian KDE uses bandwidth factor 0.21, scaled to [0, 1] over
the plotted grid. Rows index duration, columns index deformation. The
duration marginal uses Scott's bandwidth and is in inverse hours.
"""
import json
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent


def main():
    data = json.loads((ROOT / "fig09.json").read_text())
    z = np.asarray(data["joint_scaled"])
    x = np.linspace(0, 100, z.shape[1])
    y = np.linspace(0, 350, z.shape[0])
    fig = Figure(figsize=(7.1, 7.36))
    ax = fig.add_axes([.101, .07, .76, .905])
    side = fig.add_axes([.875, .07, .113, .905], sharey=ax)
    contours = ax.contourf(x, y, z, levels=15, cmap="Blues", alpha=.97)
    density = np.asarray(data["marginal_per_h"])
    side.fill_betweenx(y, 0, density, color="#38475c", alpha=.26)
    side.plot(density, y, color="#38475c", lw=2.4)
    colors = ["#6786b6", "#e59a48", "#6aa382", "#8164a7"]
    for pct, q, color in zip([25, 50, 75, 95], data["percentiles_h"], colors):
        ax.axhline(q, ls="--", lw=2.2, color=color, label=f"{pct}th percentile: {q:.2f} h")
        side.axhline(q, ls="--", lw=2, color=color)
    ax.set(xlim=(0, 100), ylim=(0, 350), xticks=[10, 30, 50, 70, 90])
    ax.set_xlabel("Deformation (mm)", fontsize=13)
    ax.set_ylabel("Duration (h)", fontsize=13)
    ax.tick_params(labelsize=12)
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_position(("outward", 6))
    ax.tick_params(axis="x", top=True, direction="inout")
    side.set(xlim=(0, density.max() * 1.05), xticks=[.001])
    side.set_xlabel("Density", labelpad=1)
    side.tick_params(axis="y", labelleft=False)
    side.spines["top"].set_visible(False)
    side.spines["right"].set_visible(False)
    ax.legend(loc="upper right", bbox_to_anchor=(.98, .9), fontsize=10)
    bar = fig.colorbar(contours, cax=fig.add_axes([.507, .702, .316, .022]),
                       orientation="horizontal", ticks=[0, 1])
    bar.set_label("Density", fontsize=11, labelpad=1)
    for panel, label, pos in [(ax, "(a)", .014), (side, "(b)", .56)]:
        panel.text(pos, .022, label, transform=panel.transAxes, fontsize=11,
                   fontfamily="serif", fontweight="bold")

    (ROOT / "output").mkdir(exist_ok=True)
    fig.savefig(ROOT / "output" / "Fig09.png", dpi=300)


if __name__ == "__main__":
    main()
