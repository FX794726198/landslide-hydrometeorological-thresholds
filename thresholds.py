"""Empirical thresholds for event-day rainfall R0 (mm).

Pair r0 with x, either effective antecedent rainfall Re (mm) or soil
moisture S0 (%). Supply the slope and the bilinear corner externally.
"""

import numpy as np


def _pairs(x, r0):
    x, r0 = np.asarray(x, float), np.asarray(r0, float)
    if x.ndim != 1 or x.shape != r0.shape or not x.size:
        raise ValueError("Supply paired, nonempty vectors.")
    if not (np.isfinite(x).all() and np.isfinite(r0).all()):
        raise ValueError("Remove missing or infinite observations.")
    return x, r0


def fit_slope(x, r0, a, p):
    """Return (a, b) for fixed slope a and target fraction p using training events.

    Rank distinct intercepts in ascending order, counting ties once.
    Choose the rank divided by the total event count closest to p.
    """
    x, r0 = _pairs(x, r0)
    if not np.isfinite(a) or not 0 < p <= 1:
        raise ValueError("Supply a finite slope and a probability in (0, 1].")
    b = np.unique(r0 - a * x)
    fraction = np.arange(1, b.size + 1) / x.size
    return a, b[np.argmin(abs(fraction - p) / p)]


def slope_alert(x, r0, a, b):
    """Return a Boolean mask for R0 at or above the line a*x + b."""
    x, r0 = _pairs(x, r0)
    return r0 >= a * x + b


def bilinear_alert(x, r0, m, n):
    """Return a Boolean mask for x at least m and R0 at least n."""
    x, r0 = _pairs(x, r0)
    return (x >= m) & (r0 >= n)


def plot_thresholds(ax, levels, bilinear=False, variable="R_e"):
    """Set axis limits first. Supply (probability, a, b) or (probability, m, n) rows."""
    x = np.array(ax.get_xlim())
    for p, a, b in levels:
        label = f"{p:.0%}  "
        if bilinear:
            label += rf"${variable} \geq {a:g},\ R_0 \geq {b:g}$"
            ax.plot([a, a, x[1]], [ax.get_ylim()[1], b, b], label=label)
        else:
            label += rf"$R_0 = {a:g}{variable} {b:+g}$"
            ax.plot(x, a * x + b, label=label)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False)
