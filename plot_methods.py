"""Plots the drag each method finds, next to the real one, saved as images/methods.png."""
import csv

import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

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


def read(path):
    with open(path) as file:
        return list(csv.DictReader(file))


STATIONS = [8, 12, 16]
figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.8), sharey=True, layout="constrained")

# left: our own measurements
lab = read("results/lab.csv")
normal = []
edge = []
for i in range(3):
    normal.append(float(lab[i]["lab_way"]))
    edge.append(float(lab[i]["edge_way"]))
left.plot(STATIONS, normal, "s-", color=ORANGE, markersize=8, linewidth=2, label="Compared with the wind in front")
left.plot(STATIONS, edge, "s--", color=ORANGE, markerfacecolor="white", markeredgewidth=2, markersize=8,
          linewidth=2, label="Compared with the air beside the wake")
left.set_title("Our lab")

# right: the same two sums on the simulated Pitot readings, where I know the real answer
normal = []
edge = []
balance = []
for row in read("results/simulations.csv"):
    if row["run"] == "flat-mesh1":
        normal.append(float(row["lab_way_pitot"]))
        edge.append(float(row["edge_way_pitot"]))
        balance.append(float(row["momentum_balance"]))
        real = float(row["real_drag"])
right.axhline(real, color=DARK, linewidth=2, label="Real drag, from the force on the cylinder")
right.plot(STATIONS, balance, "D", color=LIGHT_BLUE, markersize=8, label="Full momentum balance")
right.plot(STATIONS, normal, "o-", color=BLUE, markersize=8, linewidth=2, label="Compared with the wind in front")
right.plot(STATIONS, edge, "o--", color=BLUE, markerfacecolor="white", markeredgewidth=2, markersize=8,
           linewidth=2, label="Compared with the air beside the wake")
right.set_title("The simulation")

for axes in (left, right):
    axes.set_xticks(STATIONS)
    axes.set_xlabel("Cylinder widths behind the cylinder")
    axes.legend(frameon=False, loc="upper left", fontsize=9)
left.set_ylim(0, 2.6)
left.set_ylabel("Drag coefficient")
figure.savefig("images/methods.png", dpi=160)
