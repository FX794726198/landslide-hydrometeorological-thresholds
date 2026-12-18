"""Detect short deformation episodes in one daily GNSS record (Section 2.2)."""

import numpy as np
import pwlf


def detect(displacement_mm, max_breaks=12, seed=0):
    """Return (onset_day, duration_days, displacement_mm) for each episode.

    Supply consecutive daily cumulative displacements, increasing downslope.
    Fractional days are measured from the first observation (day zero).
    The segment after an internal breakpoint ends at the next knot or record end.
    """
    y = np.asarray(displacement_mm, dtype=float)
    if y.ndim != 1 or y.size < 11 or not np.isfinite(y).all():
        raise ValueError("Supply at least 11 finite daily measurements for one station.")
    if max_breaks < 1:
        raise ValueError("max_breaks must be positive.")

    # Hampel filter. Keep elapsed time intact when dropping isolated spikes.
    windows = np.lib.stride_tricks.sliding_window_view(y, 11)
    med = np.median(windows, axis=1)
    mad = np.median(np.abs(windows - med[:, None]), axis=1)
    keep = np.ones(y.size, dtype=bool)
    keep[5:-5] = np.abs(y[5:-5] - med) <= 3 * 1.4826 * mad
    keep[0] = False  # The initial reference point is excluded from fitting.
    x = np.arange(y.size, dtype=float)[keep]
    y = y[keep]
    if np.allclose(y, np.interp(x, x[[0, -1]], y[[0, -1]]), rtol=0, atol=1e-12):
        return []

    best = None
    best_aic = np.inf
    n = len(y)
    for m in range(1, min(max_breaks, (n - 3) // 2) + 1):
        fit = pwlf.PiecewiseLinFit(x, y)
        knots = fit.fit(m + 1, seed=seed, popsize=8, maxiter=100)
        residual = y - fit.predict(x)
        rss = residual @ residual
        k = 2 * m + 2  # Intercept, initial slope, m slope changes and m knot times.
        aic = n * np.log(max(rss / n, np.finfo(float).tiny)) + 2 * k
        if aic >= best_aic:
            continue

        # Joint Jacobian for the continuous hinge model, including knot times.
        h = np.maximum(0, x[:, None] - knots[1:-1])
        jac = np.column_stack((np.ones(n), x, h, (h > 0) * (-fit.beta[2:])))
        if np.linalg.matrix_rank(jac) < k:
            continue
        scaled = np.linalg.pinv(jac) * np.sqrt(rss / (n - k))
        time_se = np.linalg.norm(scaled[-m:], axis=1)
        # Each segment slope is the cumulative sum of fitted slope changes.
        slope_se = np.linalg.norm(np.cumsum(scaled[1:m+2], axis=0), axis=1)
        best = knots, np.cumsum(fit.beta[1:]), time_se, slope_se
        best_aic = aic

    if best is None:
        raise ValueError("No identifiable segmentation. Check the input record.")
    knots, slopes, time_se, slope_se = best
    events = []
    for i, onset in enumerate(knots[1:-1], start=1):
        duration = knots[i + 1] - onset
        gap = abs(slopes[i] - slopes[i - 1]) - 1.96 * (slope_se[i] + slope_se[i - 1])
        if time_se[i - 1] < 3 and gap > 0 and duration < 14 and slopes[i] > 0:
            events.append((float(onset), float(duration), float(slopes[i] * duration)))
    return events
