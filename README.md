# Landslide hydrometeorological thresholds

Plotting data and Python code for *Overcoming data limitations of landslide hydrometeorological thresholds: A deformation inventory-enhanced framework*.

## Reproduce the figures

Run these commands from the repository directory with Python 3.10 or later.

```sh
python -m pip install -r requirements.txt
python reproduce.py
```

The scripts write ten PNG files to `output/`. Each plotting script also runs independently. The bundled CSV and JSON files contain the summaries used for the plots. No network access or external data are required after installation.

| Figure | What the scripts draw | Inputs |
| --- | --- | --- |
| 1–2 | Workflow and schematic of event detection | Diagram geometry in `fig01_02.py` |
| 4b–c | Landslides by lithology and elevation | Category totals |
| 5 | Time distribution, density and counts | Year-by-month counts |
| 6b–d | Monthly view of deformation with annual rainfall | Monthly averages of the smoothed group mean and standard deviation, annual rainfall totals |
| 7b–c | Rainfall and soil moisture distributions | Monthly means, density curves, box summaries and pooled percentiles |
| 8 | Deformation magnitude distribution | Density curves, percentiles and box summaries |
| 9 | Deformation magnitude and event duration | Joint and marginal densities and percentiles |
| 15a–b, 16a–b | Density contours and overlap coefficients | Scaled density grids and aggregate coefficients in `fig15_16.json` |

The figures reproduce selected statistical layers. Maps, individual observations, event locations, raw monitoring series and event inventories are excluded. Figure 6 uses a coarser time resolution than the manuscript. The plotting scripts document units, filtering and the meaning of the data fields.

## Code requiring separate inputs

- `detect.py` implements the daily GNSS event detector described in Section 2.2. Install its optional dependency with `python -m pip install pwlf`. Pass a daily displacement series in millimetres to `detect()`.
- `thresholds.py` provides fixed-slope intercept selection, slope and bilinear warning rules, and a plotting function for Figs. 11–13. Supply the training data, slopes or bilinear corners separately. No fitted equations or calibration data are distributed.
- `fig10.py` and `fig14.py` accept independently supplied bootstrap scores and performance summaries. The required columns are listed at the top of each file. For Figs. 15c and 16c, `plot_c()` in `fig15.py` accepts a threshold vector and two overlap curves. These inputs are excluded from the automated run.

These compact implementations support figure reproduction and method inspection. Repeating the full calibration and evaluation requires the underlying inventories.
