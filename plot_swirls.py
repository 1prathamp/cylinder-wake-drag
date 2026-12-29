"""Draws the spinning air behind the cylinder saved as images/swirls.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False, "axes.spines.right": False,
})


def read_cells(path):
    """Reads an OpenFOAM file with one (x y z) line per cell."""
    cells = []
    reading = False
    with open(path) as file:
        for line in file:
            line = line.strip()
            if line == "(":    # the list starts here
                reading = True
            elif line == ")":  # and ends here, the rest is walls and edges
                break
            elif reading:
                x, y, z = line.strip("()").split()
                cells.append([float(x), float(y), float(z)])
    return cells


figure, axes = plt.subplots(figsize=(9, 4.4), layout="constrained")
folder = "runs/flat-mesh1/120"                 # 120 is when the run ends
centres = read_cells(folder + "/C")            # where each cell is
vorticity = read_cells(folder + "/vorticity")  # how fast the air spins there

x = []
y = []
spin = []
for cell in range(len(centres)):
    cell_x, cell_y, cell_z = centres[cell]
    if cell_x > -3 and cell_x < 18 and cell_y > -5 and cell_y < 5:
        x.append(cell_x)
        y.append(cell_y)
        spin.append(vorticity[cell][2])  # 2D flow only spins about z

# colour = spin. Red is anticlockwise, blue is clockwise
picture = axes.tripcolor(x, y, spin, cmap="RdBu_r", vmin=-3, vmax=3, shading="gouraud")
axes.add_patch(plt.Circle((0, 0), 0.5, color=DARK))  # the cylinder
# where we moved the probe up and down
for station in [8, 12, 16]:
    axes.axvline(station, color=GREY, linestyle=":", linewidth=1.5)
axes.set_aspect("equal")
axes.set_xlim(-2, 17)
axes.set_ylim(-4, 4)
axes.set_xlabel("x / D (the dotted lines are where we measured)")
axes.set_ylabel("y / D")
figure.colorbar(picture, ax=axes, label="Vorticity × D / U\n(red turns anticlockwise)", shrink=0.7, extend="both")
figure.savefig("images/swirls.png", dpi=160)
