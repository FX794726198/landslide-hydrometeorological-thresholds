"""Draw the workflow and the event-detection schematic. All coordinates are layout units."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def canvas(w, h):
    fig = plt.figure(figsize=(9, 9 * h / w))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, w), ylim=(h, 0))
    ax.axis("off")
    return ax


def text(x, y, label, size=12, color="black", **style):
    ax.text(x, y, label, ha="center", va="center", fontsize=size, color=color, **style)


def arrow(*points, color="black", both=False, dotted=False):
    x, y = zip(*points)
    ax.plot(x, y, ":" if dotted else "-", color=color, lw=1.4, solid_capstyle="butt")
    for start, end in [(points[-2], points[-1])] + ([(points[1], points[0])] if both else []):
        ax.annotate("", end, start, arrowprops=dict(arrowstyle="-|>", color=color,
                    shrinkA=0, shrinkB=0, lw=0, mutation_scale=16))


def box(x, y, w, h, label, fill="white"):
    ax.add_patch(Rectangle((x-w/2, y-h/2), w, h, fc=fill, ec="#626765", lw=.65))
    text(x, y, label, weight="bold")


# Figure 1. Inventory preparation, deformation detection and model selection.
ax = canvas(100, 119)
red, blue, pink = "#b22235", "#193fa2", "#ffcbcb"
for i, (top, bottom, shade) in enumerate([(0, 25, "#e5e5e5"), (25, 82, "#98c4ad"),
                                         (82, 119, "#85d9c3")], 1):
    ax.add_patch(Rectangle((0, top), 95.5, bottom-top, fc=shade, ec="white"))
    text(97.6, (top+bottom)/2, f"Step {i}", 15, weight="bold", rotation=-90)

box(19, 5, 33, 7.5, "Hydrometeorological\ndata")
arrow((19, 8.75), (19, 14))
box(19, 18, 24, 8, "Calculate\n$R_0$, $R_e$, $S_0$")
arrow((7, 18), (1.4, 18), (1.4, 77), (46, 77), dotted=True)
box(67.5, 4.5, 37, 5.5, "Landslide inventory (LI)")
for x, color, label, years, height in [(54, red, "Training", "2013–2018", 27),
                                        (81, blue, "Testing", "2019–2021", 13)]:
    arrow((67.5, 7.25), (67.5, 9), (x, 9), (x, 11))
    ax.add_patch(Rectangle((x-12, 11), 24, height, fill=False, ec=color, ls=":", lw=1.4))
    text(x, 13.6, label, color=color, weight="bold", style="italic")
    box(x, 19.5, 22.5, 6, f"LI ({years})")

for y, label in [(30, "GNSS time series"), (39, "Hampel filtering"),
                 (48, "Piecewise fitting"), (57, "Deformation events")]:
    box(19, y, 29, 5.5, label)
    if y < 57:
        arrow((19, y+2.75), (19, y+6.25))
text(21.3, 63, "Significance test", 11, style="italic")
arrow((12.5, 59.75), (12.5, 66))
box(19, 69.5, 29, 7, "Deformation\ninventory (DI)")
arrow((33.5, 69.5), (38, 69.5), (38, 33.5), (42.75, 33.5))
text(54, 27.5, "Training", color=red, weight="bold", style="italic")
box(54, 33.5, 22.5, 6, "DI (2016–2018)")
arrow((57, 36.5), (57, 42))
box(63, 46, 26, 8, "Deformation\nthreshold (DT)", pink)
ax.plot([63, 63], [50, 54.5], color="black", lw=1.4)
text(73, 52.3, "Displacement > DT?", 11, style="italic")
for x, label, cls in [(52, "Yes", "Landslide\nproxy (L)"), (76, "No", "Non-landslide\n(NL)")]:
    arrow((63, 54.5), (x, 54.5), (x, 59.5))
    text(x+3, 57, label, 11, style="italic")
    box(x, 63.5, 21, 8, cls)
    arrow((x, 67.5), (x, 71), (63.5, 71), (63.5, 74.25))
box(63.5, 77, 35, 5.5, "Mixed inventory (MI)")

arrow((48, 79.75), (48, 84.25))
box(34, 87, 30, 5.5, "Regional thresholds")
arrow((49, 87), (56.5, 87))
box(64, 87, 15, 5.5, "TSS")
arrow((66, 33.5), (89, 33.5), (89, 87), (71.5, 87))
ax.plot([64, 64], [89.75, 94.5], color="black", lw=1.4)
text(58, 92.1, "Best TSS?", 11, style="italic")
text(28.5, 94.2, "Optimization of regional\nthreshold parameters", 11, style="italic")
arrow((64, 94.5), (53, 94.5), (53, 98.5), (11, 98.5), (11, 74.5), (40, 74.5),
      (40, 46), (50, 46))
text(50, 96.6, "No", 11, style="italic")
arrow((64, 94.5), (75, 94.5), (75, 101.75))
text(78.5, 97.4, "Yes", 11, style="italic")
box(75, 104.5, 14, 5.5, "Best DT", pink)
arrow((68, 104.5), (58, 104.5))
box(39, 104.5, 38, 5.5, "Best regional thresholds")
arrow((39, 107.25), (39, 109.75))
box(40, 113.5, 54, 7.5, "Deformation-inventory-enhanced\nregional thresholds", "#ffff88")
arrow((92, 24), (92, 113.5), (67, 113.5))
text(80, 111.2, "Evaluation", 11, style="italic")
ax.figure.savefig(OUT / "Fig01.png", dpi=300)
plt.close(ax.figure)

# Figure 2. Diagram geometry only. The symbols illustrate the method.
ax = canvas(1400, 925)
cyan = "#00a5b3"
arrow((72, 866), (72, 102))
arrow((72, 866), (1340, 866))
arrow((1340, 866), (1340, 102), color=cyan)
text(27, 475, "Deformation (mm)", 15, rotation=90)
text(706, 898, "Time (d)", 15)
text(1370, 475, "Rainfall", 15, cyan, rotation=-90)
for x, color, fill, label in [(64, "red", "white", "Measurement"),
                               (377, "black", "white", "Outlier"),
                               (601, "black", "yellow", "Breakpoint"),
                               (865, "black", "lime", "Initial point")]:
    ax.scatter(x, 35, s=285, facecolors=fill, edgecolors=color, lw=1.2)
    ax.text(x+37, 35, label, fontsize=14, va="center")
ax.plot([1128, 1183], [35, 35], "k-", lw=2.6)
text(1270, 35, "Segment", 14)

for left, heights in [(148, [105, 78, 201, 158, 266]), (760, [127, 249, 201, 289, 208])]:
    right = left + 212
    for j, height in enumerate(heights):
        ax.add_patch(Rectangle((left+4+45*j, 862-height), 25, height, fc="#05ebef"))
    ax.vlines([left, right], 537, 864, color=cyan, ls=":", lw=.9)
    arrow((left, 544), (right, 544), color=blue, both=True)
    text((left+right)/2, 492, "Rainfall\nevent", 15, blue)

x = [108, 406, 596, 1019, 1285]
y = [860, 855, 638, 609, 296]
ax.vlines(x, 216, 865, color="black", ls=":", lw=.9)
for i, (l, r) in enumerate(zip(x, x[1:]), 1):
    text((l+r)/2, 163, f"Potential\ndeformation\nevent {i}", 12.5, "#bb4300")
    arrow((l+2, 263), (r-2, 263), both=True)
    label, color = ("Significant", red) if i % 2 == 0 else ("Not significant", "#22723d")
    text((l+r)/2, 304, label, 12, color, weight="bold", style="italic")

ax.scatter([138,158,200,222,242,262,282,301,321,341,361,382,422,426,436,438,460,
            474,491,509,521,540,563,573,620,639,661,682,704,729,747,770,792,811,
            830,846,868,887,908,927,946,966,984,993,1020,1036,1066,1071,1102,
            1131,1144,1170,1179,1183,1198,1209,1231,1250,1276],
           [861,862,861,860,861,861,859,859,858,861,857,857,855,815,792,839,789,
            759,719,695,676,658,679,660,637,649,644,641,627,650,630,636,638,636,
            645,632,640,628,625,643,625,626,612,581,569,548,541,513,457,
            450,426,483,403,379,362,334,332,316,313], s=79, fc="none", ec="red", lw=.65)
ax.scatter([179, 588, 1067, 1124], [824, 732, 397, 520], s=79, fc="none", ec="black", lw=.8)
ax.plot(x, y, "k-", lw=2.5)
ax.scatter([72] + x, [862] + y, s=331, fc=["lime"] + ["yellow"]*5, ec="black", zorder=3)
ax.figure.savefig(OUT / "Fig02.png", dpi=300)
plt.close(ax.figure)
