"""Plot user-supplied bootstrap TSS scores. No scores are bundled.
fig10.csv: one header row, then one row per deformation threshold (mm).
Column 1 is DT. The next four blocks each contain 100 bootstrap scores,
in the method order below. Use the same replicate order at every DT.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
methods = ["R0–Re (Slope)", "R0–Re (Bilinear)", "R0–S0 (Slope)", "R0–S0 (Bilinear)"]
colors = ["#0288d1", "#d32f2f", "#388e3c", "#f57c00"]
source = root / "fig10.csv"
if not source.exists():
    raise SystemExit(__doc__)
data = np.loadtxt(source, delimiter=",", skiprows=1, ndmin=2)
dt, scores = data[:, 0], data[:, 1:]
if scores.shape[1] != 400 or not np.isfinite(data).all() or (abs(scores) > 1).any():
    raise ValueError("Expected finite DT and 4 x 100 TSS scores in [-1, 1] per row.")
if len(dt) < 2 or (np.diff(dt) <= 0).any():
    raise ValueError("Provide at least two strictly increasing DT values.")

fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
inset = ax.inset_axes([0.60, 0.13, 0.36, 0.31])
for i, (name, c, runs) in enumerate(zip(methods, colors, np.hsplit(scores, 4)), 1):
    mean = runs.mean(axis=1)
    best = mean.argmax()  # smallest DT in case of an exact tie
    lo, hi = np.percentile(runs, [2.5, 97.5], axis=1)
    ax.plot(dt, runs, ":", lw=0.8, alpha=0.15, color=c, zorder=1)
    ax.fill_between(dt, lo, hi, color=c, alpha=0.15)
    ax.plot(dt, mean, "o-", ms=3, lw=2, color=c, label=f"{name} (Best DT = {dt[best]:g} mm)")
    selected = runs[best]
    violin = inset.violinplot(selected, [i], widths=0.8, showextrema=False)
    violin["bodies"][0].set_facecolor(c)
    inset.boxplot(selected, positions=[i], widths=0.25, showfliers=False,
                  patch_artist=True, boxprops={"facecolor": c, "alpha": 0.4})

ax.set(xlabel="Deformation threshold (mm)", ylabel="TSS")
ax.set_ylim(scores.min() - 0.95 * np.ptp(scores), None)
ax.grid(ls="--", alpha=0.4)
ax.legend(loc="lower left", bbox_to_anchor=(0, 0.12))
inset.set_xticks(range(1, 5), methods, rotation=20, ha="right", fontsize=8)
inset.set_ylabel("TSS at best DT")
(root / "output").mkdir(exist_ok=True)
fig.savefig(root / "output" / "Fig10.png", dpi=300)
