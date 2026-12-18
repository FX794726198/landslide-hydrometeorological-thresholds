"""Plot the counts printed in Fig. 4b and 4c. Elevation bins include the upper
limit and exclude the lower limit, except for the first bin, which includes 0.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = np.genfromtxt(HERE / "fig04_counts.csv", delimiter=",", names=True,
                         dtype=None, encoding="utf-8")
    b = data[data["panel"] == "b"]
    c = data[data["panel"] == "c"]
    assert b["landslides"].sum() == c["landslides"].sum() == 200

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    brown = ["#493126", "#6f4b33", "#9b6840", "#c38a51", "#d6a76a"]
    blue = ["#c7d6eb", "#b9d9f6", "#9fd0f1", "#82b8de", "#699ac9",
            "#527dab", "#426791", "#355274", "#293f5a"]
    bars = left.barh(b["category"], b["landslides"], height=0.62,
                     color=brown, edgecolor="#5a4536")
    left.invert_yaxis()
    left.bar_label(bars, padding=4)
    left.set(xlabel="Number of landslides", xlim=(0, 105))
    bars = right.bar(c["category"], c["landslides"], width=0.78,
                     color=blue, edgecolor="#51606e")
    right.bar_label(bars, padding=3)
    right.set(xlabel="Elevation (m)", ylabel="Number of landslides", ylim=(0, 45))
    plt.setp(right.get_xticklabels(), rotation=28, ha="right")
    for ax, label, axis in [(left, "(b)", "x"), (right, "(c)", "y")]:
        ax.set_title(label, loc="left", fontweight="bold")
        ax.grid(axis=axis, linestyle="--", linewidth=0.6, alpha=0.28)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    (HERE / "output").mkdir(exist_ok=True)
    fig.savefig(HERE / "output" / "Fig04bc.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
