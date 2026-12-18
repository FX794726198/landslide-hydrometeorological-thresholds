"""Aggregate view of Fig. 6b-d. Run this script to create output/Fig06.png.

Each monthly value averages a smoothed group statistic. A centered mean
over 10 observations per sensor preceded the cross-sensor mean and sample
SD. Each statistic was then averaged over 50 successive timestamps with
centered windows shortened at the ends. Blank fields indicate missing months.
Rainfall is the sum of available observations within each monitored year.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = np.genfromtxt(HERE / "fig06_deformation.csv", delimiter=",",
                         names=True, dtype=None, encoding="utf-8")
    rain = np.genfromtxt(HERE / "fig06_rainfall.csv", delimiter=",", names=True)
    time = data["month"].astype("datetime64[M]").astype("datetime64[D]") + np.timedelta64(14, "D")
    years = rain["year"]
    edges = np.append(years, years[-1] + 1).astype(int).astype(str).astype("datetime64[D]")
    fig, axes = plt.subplots(3, 1, figsize=(7.1, 7.0), sharex=True)
    fig.subplots_adjust(left=.1, right=.9, bottom=.14, top=.92, hspace=.13)
    for panel, ax in zip("bcd", axes):
        mean = data[panel + "_mean_mm"]
        half_sd = data[panel + "_sd_mm"] / 2
        right = ax.twinx()
        bars = right.bar(edges[:-1], rain[panel + "_rain_mm"], np.diff(edges),
                         align="edge", color="#eaf3fb", edgecolor="#3270b2",
                         ls="--", lw=.85, label="Annual rainfall")
        right.set(ylim=(0, 3000), ylabel="Rainfall (mm)")
        right.tick_params(axis="y", colors="#245888")
        right.yaxis.label.set_color("#245888")
        ax.set_zorder(2)
        ax.patch.set_visible(False)
        band = ax.fill_between(time, mean - half_sd, mean + half_sd,
                               color="#777777", alpha=.28, label="Mean ± 0.5 SD")
        line, = ax.plot(time, mean, color="#171717", lw=1.6, label="Monthly mean deformation")
        ax.set(ylim=(0, 225), xlim=(edges[0], edges[-1]), ylabel="Deformation (mm)")
        ax.set_xticks(edges, edges.astype("datetime64[Y]").astype(str))
        ax.text(.018, .86, f"({panel})", transform=ax.transAxes, weight="bold", size=12)
        ax.grid(axis="y", color="#444444", alpha=.18, lw=.5)
    fig.legend(handles=[line, band, bars], loc="upper center", ncol=3, frameon=False)
    fig.text(.1, .05, "Rainfall totals start in June 2016 and exclude one missing day in 2021.\n"
             "Panel (d) has no deformation records for July or August 2017.", size=8.5, va="center")
    (HERE / "output").mkdir(exist_ok=True)
    fig.savefig(HERE / "output" / "Fig06.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
