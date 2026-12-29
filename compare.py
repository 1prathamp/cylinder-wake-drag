"""Uses the wake method on the simulated wake, where I know the real drag, and compares it with our lab."""
import math
import os

from wake import lab_way, edge_way, add_up, read_columns

STEP = 0.1 / 0.75  # the points are 0.1 inch apart, and the cylinder is 0.75 inch wide
STATIONS = [-9, 8, 12, 16]
POINTS = 139  # from wall to wall
SKIP = 40  # leave out the start, before the wake has settled


def read_probes(folder, name):
    """Reads one probes file. Gives back rows of numbers, the first one is the time."""
    rows = []
    base = folder + "/postProcessing/wake"
    for start in sorted(os.listdir(base), key=float):
        # a run that was stopped and carried on has a folder for each start
        while rows and rows[-1][0] >= float(start):
            rows.pop()
        with open(f"{base}/{start}/{name}") as file:
            for line in file:
                if line.startswith("#"):
                    continue
                row = []
                for word in line.replace("(", " ").replace(")", " ").split():
                    row.append(float(word))
                if row[0] >= SKIP:
                    rows.append(row)
    return rows


def profiles(folder):
    """The average wind at each station, seen by four different instruments."""
    speeds = read_probes(folder, "U")
    pressures = read_probes(folder, "p")
    result = {}
    for s in range(len(STATIONS)):
        forward = [0] * POINTS   # the plain average of the speed downstream
        squared = [0] * POINTS   # the average of that speed squared, for the momentum
        pitot = [0] * POINTS     # what a Pitot tube reads: the average of the total speed squared
        hot = [0] * POINTS       # what one hot film reads: it can't tell forward from sideways
        pressure = [0] * POINTS
        for t in range(len(speeds)):
            for i in range(POINTS):
                # every point has 3 numbers in the speed file, after the time
                n = s * POINTS + i
                u = speeds[t][1 + 3 * n]
                v = speeds[t][2 + 3 * n]
                forward[i] += u
                squared[i] += u * u
                pitot[i] += u * u + v * v
                hot[i] += math.sqrt(u * u + v * v)
                pressure[i] += pressures[t][1 + n]
        count = len(speeds)
        for i in range(POINTS):
            forward[i] /= count
            squared[i] /= count
            pitot[i] = math.sqrt(pitot[i] / count)
            hot[i] /= count
            pressure[i] /= count
        result[STATIONS[s]] = (forward, squared, pitot, hot, pressure)
    return result


def momentum_drag(front, behind):
    """The full momentum balance from wall to wall. Whatever push the air lost between the two
    stations went into the cylinder. Split in three: the average speed, the pressure, and the swirls
    (the swirls still carry some push when you average their speed away)."""
    speed = []
    pressure = []
    swirls = []
    for i in range(POINTS):
        speed.append(front[0][i] ** 2 - behind[0][i] ** 2)
        pressure.append(front[4][i] - behind[4][i])
        swirls.append((front[1][i] - front[0][i] ** 2) - (behind[1][i] - behind[0][i] ** 2))
    parts = []
    for lost in (speed, pressure, swirls):
        # the points stop 0.1 inch from the walls, so add the two thin strips that are left
        parts.append(2 * (add_up(lost, STEP) + (lost[0] + lost[-1]) * STEP))
    return parts


def real_drag(folder):
    """The drag from the force on the cylinder itself, and how often the wake swings (Strouhal)."""
    rows = []
    base = folder + "/postProcessing/forces"
    for start in sorted(os.listdir(base), key=float):
        while rows and rows[-1][0] >= float(start):
            rows.pop()
        with open(f"{base}/{start}/forces.dat") as file:
            for line in file:
                if line.startswith("#"):
                    continue
                n = []
                for word in line.replace("(", " ").replace(")", " ").split():
                    n.append(float(word))
                if n[0] >= SKIP:
                    rows.append((n[0], n[1] + n[4], n[2] + n[5]))
    total = 0
    for i in range(1, len(rows)):
        total += (rows[i][1] + rows[i - 1][1]) / 2 * (rows[i][0] - rows[i - 1][0])
    drag = total / (rows[-1][0] - rows[0][0])

    # a new swing starts when the lift goes from minus to plus. Less than 2 apart is just a wiggle
    starts = []
    for i in range(1, len(rows)):
        if rows[i - 1][2] < 0 <= rows[i][2]:
            if len(starts) == 0 or rows[i][0] - starts[-1] > 2:
                starts.append(rows[i][0])
    strouhal = (len(starts) - 1) / (starts[-1] - starts[0])
    return drag, strouhal


def main():
    lines = ["run,station,real_drag,strouhal,momentum_balance,from_speed,from_pressure,from_swirls,lab_way,lab_way_pitot,lab_way_hot_film,edge_way,edge_way_pitot"]
    for name in sorted(os.listdir("runs")):
        folder = "runs/" + name
        if not os.path.exists(folder + "/log.foamPostProcess"):
            print(name, "is not finished, skipping it")
            continue
        drag, strouhal = real_drag(folder)
        drag = drag / 0.5
        found = profiles(folder)
        for station in STATIONS[1:]:
            forward, squared, pitot, hot, pressure = found[station]
            # our Pitot probe only went 4 inches to each side, so cut the simulation to that
            low = 29
            high = 110
            speed, pressure_part, swirls = momentum_drag(found[-9], found[station])
            line = f"{name},{station},{drag:.3f},{strouhal:.3f},{speed + pressure_part + swirls:.3f}"
            line += f",{speed:.3f},{pressure_part:.3f},{swirls:.3f}"
            line += f",{lab_way(forward[low:high], STEP):.3f},{lab_way(pitot[low:high], STEP):.3f}"
            line += f",{lab_way(hot[low:high], STEP):.3f},{edge_way(forward[low:high], STEP):.3f}"
            line += f",{edge_way(pitot[low:high], STEP):.3f}"
            lines.append(line)
            with open(f"results/profile-{name}-x{station}.csv", "w") as file:
                file.write("position_in,speed,pitot,hot_film,pressure\n")
                for i in range(POINTS):
                    file.write(f"{-6.9 + 0.1 * i:.1f},{forward[i]:.4f},{pitot[i]:.4f},{hot[i]:.4f},{pressure[i]:.4f}\n")

    with open("results/simulations.csv", "w") as file:
        for line in lines:
            print(line)
            file.write(line + "\n")


if __name__ == "__main__":
    main()
