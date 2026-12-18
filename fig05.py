"""Reproduce Fig. 5 from counts by calendar year (rows) and month (columns)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patheffects import withStroke
import numpy as np

HERE = Path(__file__).resolve().parent
EDGE = "#254a5d"


def density(month, year, count):
    """Gaussian KDE on occupied cells using their counts as frequencies."""
    n = count.sum()
    # Scott's bandwidth in two dimensions, multiplied by 0.5.
    cov = np.cov(month, year, fweights=count) * (0.5 * n**(-1 / 6))**2
    hx, hy = 3 * np.sqrt(np.diag(cov))
    x = np.linspace(month.min() - hx, month.max() + hx, 200)
    y = np.linspace(year.min() - hy, year.max() + hy, 200)
    a, b = np.linalg.inv(cov)
    z = np.zeros((len(y), len(x)))
    for m, yr, weight in zip(month, year, count):
        dx, dy = x - m, y[:, None] - yr
        d2 = a[0] * dx**2 + 2 * a[1] * dx * dy + b[1] * dy**2
        z += weight * np.exp(-0.5 * d2)
    z /= n * 2 * np.pi * np.sqrt(np.linalg.det(cov))

    # Seven contours at equally spaced probability masses, from 95% to 0%.
    ranked = np.sort(z.ravel())[::-1]
    mass = ranked.cumsum() / ranked.sum()
    levels = ranked[np.searchsorted(mass, np.linspace(0.95, 0, 7))]
    return x, y, z, levels


def main():
    table = np.loadtxt(HERE / "fig05_counts.csv", delimiter=",", skiprows=1, dtype=int)
    years, counts = table[:, 0], table[:, 1:]
    months = np.arange(1, 13)
    assert counts.shape == (9, 12) and counts.sum() == 200
    i, j = np.nonzero(counts)
    m, yr, w = months[j], years[i], counts[i, j]
    x, y, z, levels = density(m, yr, w)

    fig = plt.figure(figsize=(10.5, 6.8))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.2, 1.5), wspace=0.14,
                            hspace=0.29, left=0.075, right=0.98, bottom=0.09, top=0.97)
    top = fig.add_subplot(grid[0, :])
    fill = top.contourf(x, y, z, levels=levels, cmap="Blues", alpha=0.9)
    top.contour(x, y, z, levels=levels, colors=EDGE, linewidths=1.1)
    dots = top.scatter(m, yr, c=w, cmap="YlOrBr", s=28, edgecolors="lightgray",
                       linewidths=0.7, zorder=3)
    top.set(xlabel="Month", ylabel="Year", xticks=months, xlim=(0.5, 12.5))
    top.grid(linestyle="--", alpha=0.35, color="#d3d7dc")
    top.text(0.01, 0.91, "(a)", transform=top.transAxes, weight="bold", fontsize=12)
    fig.colorbar(fill, ax=top, pad=0.01, shrink=0.88, label="Density", format="%.4f")
    inset = top.inset_axes([0.08, 0.26, 0.14, 0.045])
    fig.colorbar(dots, cax=inset, orientation="horizontal", ticks=[10, 20, 30],
                 label="Number of landslides")

    for k, (label, ticks, values) in enumerate([
        ("Year", years, counts.sum(axis=1)), ("Month", months, counts.sum(axis=0))
    ]):
        ax = fig.add_subplot(grid[1, k])
        ax.bar(ticks, values, width=0.68, color="#406e8e", edgecolor=EDGE, label="Landslides")
        ax.plot(ticks, values, "o-", color="#ffa62b", lw=2.2, label="Trend")
        for t, v in zip(ticks, values):
            ax.annotate(str(v), (t, v), xytext=(0, 6), textcoords="offset points",
                        ha="center", path_effects=[withStroke(linewidth=2, foreground="white")])
        ax.set(xlabel=label, ylim=(0, 1.12 * values.max()), xticks=months if k else years[1::2])
        if k == 0:
            ax.set_ylabel("Number")
        ax.set_axisbelow(True)
        ax.grid(linestyle="--", color="#d3d7dc")
        ax.legend(loc="upper left", frameon=False)
        ax.text(0.98, 0.92, ("(b)", "(c)")[k], ha="right", transform=ax.transAxes,
                weight="bold", fontsize=12)
    (HERE / "output").mkdir(exist_ok=True)
    fig.savefig(HERE / "output" / "Fig05.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
