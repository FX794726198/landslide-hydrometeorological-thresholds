"""Plot Figure 14 from an aggregate score table (no model fitting).

Use a CSV with columns space,form,set,inventory,TPR,TNR,FPR,FNR,AUC,TSS,Precision.
Provide one row per combination of R0-Re/R0-S0, slope/bilinear, Train/Test,
and LI/LI+DI. All scores must be fractions between 0 and 1.
"""

import argparse

import csv
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patheffects import withStroke

HERE = Path(__file__).resolve().parent
SCORES = ("TPR", "TNR", "FPR", "FNR", "AUC", "TSS", "Precision")
COLORS = ("#1e70e8", "#cf0a50")
ANGLES = np.linspace(0, 2 * np.pi, len(SCORES), endpoint=False)


def radar(ax, rows):
    ax.set_theta_zero_location("N")
    ax.set_ylim(0, 1)
    ax.set_xticks(ANGLES, SCORES, fontsize=11)
    ax.tick_params(axis="x", pad=9)
    ax.set_yticks([.2, .4, .6, .8], labels=[])
    ax.grid(color="#ccd4d7", linewidth=.65, linestyle="--", alpha=.8)
    ax.spines["polar"].set_color("#2c4347")
    ax.spines["polar"].set_linewidth(1.1)

    # Offset the two sets of labels on opposite sides of each vertex.
    offsets = [(0, -10), (12, 9), (17, 7), (-17, -8),
               (-17, -8), (-17, 0), (16, 5)]
    for i, (row, color) in enumerate(zip(rows, COLORS)):
        values = np.array([float(row[m]) for m in SCORES])
        ax.fill(ANGLES, values, color=color, alpha=.10)
        ax.plot(np.r_[ANGLES, 2 * np.pi], np.r_[values, values[0]],
                color=color, marker="o", markersize=3.5, linewidth=1.8)
        for j, metric in enumerate(SCORES):
            dx, dy = offsets[j]
            if metric == "Precision" and float(rows[0][metric]) <= float(rows[1][metric]):
                dx, dy = -dx, -dy
            if metric == "TSS" and values[j] < .3:
                dx, dy = 17, -7
            if metric == "TPR" and values[j] < .4:
                dx, dy = -9, 8
            if i:
                dx, dy = -dx, -dy
            if metric == "FPR" and not i:
                dx, dy = 1, 13
            if metric == "TSS" and i:
                dx, dy = 18, 0
            ax.annotate(row[metric], (ANGLES[j], values[j]), xytext=(dx, dy),
                        textcoords="offset points", ha="center", va="center",
                        color=color, fontsize=8, fontweight="bold", fontstyle="italic",
                        path_effects=[withStroke(linewidth=1.6, foreground="white")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=HERE / "fig14.csv")
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8-sig", newline="") as stream:
        scores = {(r["form"], r["space"], r["set"], r["inventory"]): r
                  for r in csv.DictReader(stream)}
    for key, row in scores.items():
        if not all(0 <= float(row[m]) <= 1 for m in SCORES):
            raise ValueError(f"Score outside [0, 1] for {key}")
        delta = float(row["TPR"]) - float(row["FPR"]) - float(row["TSS"])
        if abs(delta) > .005:
            raise ValueError(f"Check TSS = TPR - FPR for {key}")
    fig = Figure(figsize=(16, 10.1))

    def line(x1, y1, x2, y2):
        fig.add_artist(Line2D([x1, x2], [y1, y2], transform=fig.transFigure,
                              color="#444", linewidth=.65))

    for i, form in enumerate(("slope", "bilinear")):
        top = .997 - .479 * i
        for y in (top, top - .032, top - .063):
            line(.003, y, .997, y)
        for k, space in enumerate(("R0-Re", "R0-S0")):
            fig.text(.25 + .5*k, top - .016, f'“{space}” {form}-form',
                     fontsize=14, fontweight="bold", ha="center", va="center")
            x = .25 + .5*k
            line(x, top - .032, x, top - .479)
            for j, split in enumerate(("Train", "Test")):
                center = x + (j - .5) * .25
                fig.text(center, top - .0475, f"{split} set", fontsize=12,
                         fontstyle="italic", ha="center", va="center")
                ax = fig.add_axes([center - .094, top - .418, .188, .298],
                                  projection="polar")
                radar(ax, [scores[form, space, split, source] for source in ("LI", "LI+DI")])
    line(.003, .039, .997, .039)
    for x in (.003, .5, .997):
        line(x, .039, x, .997)
    fig.legend([Line2D([], [], lw=2, color=c) for c in COLORS],
               ["Landslide inventory (LI)", "Deformation inventory enhanced (LI+DI)"],
               loc="center", bbox_to_anchor=(.5, .019), ncol=2, frameon=False,
               fontsize=13, handlelength=3.5)
    path = HERE / "output" / "Fig14.png"
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=300)


if __name__ == "__main__":
    main()
