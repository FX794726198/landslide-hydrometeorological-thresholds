"""Replot Figs. 15–16 (a, b) from summarized density grids and overlap coefficients."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parent


def plot_c(ax, threshold_mm, oc_re, oc_s0):
    """Plot independently supplied overlap coefficients without moving peaks or filling gaps."""
    t = np.asarray(threshold_mm)
    for oc, name, style, color in [(oc_re, "$R_0$–$R_e$", "o-", "#4C72B0"),
                                   (oc_s0, "$R_0$–$S_0$", "s--", "#DD8452")]:
        ax.plot(t, oc, style, ms=3, color=color, label=name)
        ax.plot(t[t == 25], np.asarray(oc)[t == 25], style[0], color="red")
    ax.set(xlabel="Deformation threshold (mm)", ylabel="Overlap coefficient")
    ax.grid(ls="--", alpha=0.35)
    ax.legend()


def draw(number, panels):
    fig, axes = plt.subplots(1, 2, figsize=(10, 5), layout="constrained")
    labels = ("> 25 mm", "Landslides") if number == "15" else ("< 25 mm", "Non-landslides")
    groups = [("deformation", "royalblue", f"Deformation {labels[0]}"),
              ("reference", "crimson", labels[1])]
    for i, (ax, panel) in enumerate(zip(axes, panels)):
        handles = []
        for key, color, label in groups:
            # Rows increase with R0. Each KDE is scaled to a peak of 10,000.
            z = np.asarray(panel[key]["z"])
            x = np.linspace(0, panel["xmax"], z.shape[1])
            y = np.linspace(0, panel["ymax"], z.shape[0])
            levels = panel[key]["levels"]
            ax.contourf(x, y, z, levels + [10001], colors=color, alpha=0.055)
            ax.contour(x, y, z, levels, colors=color, alpha=0.7, linewidths=1.3)
            handles.append(Line2D([], [], color=color, label=label))
        ax.legend(handles=handles, title=f"OC = {panel['oc']:.4f}",
                  loc="upper right" if i == 0 else "upper left", framealpha=0.95)
        ax.set(xlabel=("Antecedent effective rainfall $R_e$ (mm)", "Soil moisture $S_0$ (%)")[i],
               ylabel="Daily rainfall $R_0$ (mm)")
        ax.grid(ls="--", alpha=0.35)
        ax.text(0.98, 0.065, ("(a)", "(b)")[i], transform=ax.transAxes,
                ha="right", fontsize=14, fontweight="bold", bbox=dict(fc="white", ec="none", pad=1))
    fig.savefig(ROOT / "output" / f"Fig{number}.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    (ROOT / "output").mkdir(exist_ok=True)
    for number, panels in json.loads((ROOT / "fig15_16.json").read_text()).items():
        draw(number, panels)
