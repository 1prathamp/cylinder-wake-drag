"""Plots the wind behind the cylinder, measured and simulated, saved as images/wake.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from wake import read_columns

BLUE = "#2a55d6"
LIGHT_BLUE = "#8fa8ee"
ORANGE = "#e0620d"
DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": "#dfe2ea", "axes.axisbelow": True,
})

figure, all_axes = plt.subplots(1, 3, figsize=(11, 4.5), sharey=True, layout="constrained")
lab = read_columns("reference/lab-pitot.csv")

for i in range(3):
    station = [8, 12, 16][i]
    axes = all_axes[i]

    # the simulation. Column 1 is the plain average speed, 2 is a Pitot tube and 3 is a hot film
    simulated = read_columns(f"results/profile-flat-mesh1-x{station}.csv")
    axes.plot(simulated[0], simulated[1], color=BLUE, linewidth=2, label="OpenFOAM, real average")
    axes.plot(simulated[0], simulated[2], "--", color=LIGHT_BLUE, linewidth=2, label="OpenFOAM, what a Pitot tube reads")

    # our Pitot probe, divided by the wind in front
    speeds = []
    for u in lab[i + 1]:
        speeds.append(u / 19.127)
    axes.plot(lab[0], speeds, "s", color=ORANGE, markersize=4, label="Our lab")

    axes.axhline(1, color=GREY, linewidth=1)
    axes.set_xlim(-6.9, 6.9)
    axes.set_title(f"{station} widths behind")
    axes.set_xlabel("Position, in inches")

all_axes[0].set_ylabel("Air speed compared to the wind in front")
all_axes[0].legend(frameon=False, loc="lower left", fontsize=9)
figure.savefig("images/wake.png", dpi=160)
