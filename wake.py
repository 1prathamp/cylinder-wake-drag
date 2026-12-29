"""The wake method from our lab: works out the drag of the cylinder from how much it slowed the air down.

Speeds are divided by the wind speed in front, and lengths by the width of the cylinder.
"""


def add_up(values, step):
    """The area under a curve, by adding up slices (the trapezoid rule)."""
    total = 0
    for i in range(len(values) - 1):
        total += (values[i] + values[i + 1]) / 2 * step
    return total


def lab_way(speeds, step):
    """What the lab manual says to do. Compare with the wind in front, and ignore any air faster than that."""
    pieces = []
    for u in speeds:
        if u < 1:
            pieces.append(u * (1 - u))
        else:
            pieces.append(0)
    return 2 * add_up(pieces, step)


def edge_way(speeds, step):
    """Same idea, but compare with the air right beside the wake, on each side.
    The walls make that air go faster than the wind in front."""
    n = 10  # how many points at each end to average
    left = sum(speeds[:n]) / n
    right = sum(speeds[-n:]) / n
    pieces = []
    for i in range(len(speeds)):
        # the two sides aren't quite the same, so draw a straight line from one to the other
        edge = left + (right - left) * i / (len(speeds) - 1)
        pieces.append(speeds[i] * (edge - speeds[i]))
    # still divide by the wind in front, because that's what a drag coefficient uses
    return 2 * add_up(pieces, step)


def test_wake():
    """A made-up wake with a known answer: 1 wide, and the air in it goes at 0.5."""
    speeds = [1.0] * 40 + [0.5] * 11 + [1.0] * 40
    # 2 * 0.5 * (1 - 0.5) * 1, plus half a slice on each side
    assert abs(lab_way(speeds, 0.1) - 0.55) < 0.0001
    assert abs(edge_way(speeds, 0.1) - 0.55) < 0.0001


def read_columns(path):
    """Reads a table with one heading line. Gives back a list of columns."""
    columns = []
    with open(path) as file:
        for name in next(file).split(","):
            columns.append([])
        for line in file:
            words = line.split(",")
            for i in range(len(words)):
                columns[i].append(float(words[i]))
    return columns


def main():
    test_wake()
    step = 0.1 / 0.75  # we moved the probe 0.1 inch at a time, and the cylinder is 0.75 inch wide

    lines = ["survey,lab_way,edge_way,in_report"]
    position, x8, x12, x16 = read_columns("reference/lab-pitot.csv")
    for name, speeds, report in [("pitot x/D = 8", x8, 0.75), ("pitot x/D = 12", x12, 0.84), ("pitot x/D = 16", x16, 0.90)]:
        scaled = []
        for u in speeds:
            scaled.append(u / 19.127)  # the wind speed in front
        lines.append(f"{name},{lab_way(scaled, step):.3f},{edge_way(scaled, step):.3f},{report}")

    position, smooth, rough = read_columns("reference/lab-hot-film.csv")
    for name, speeds, report in [("hot film smooth", smooth, 0.092), ("hot film rough", rough, 0.084)]:
        scaled = []
        for i in range(len(position)):
            if -3 < position[i] < 3:  # only the wake. Further out the speed drifts from wall to wall
                scaled.append(speeds[i] / 18.999)
        lines.append(f"{name},{lab_way(scaled, step):.3f},{edge_way(scaled, step):.3f},{report}")

    with open("results/lab.csv", "w") as file:
        for line in lines:
            print(line)
            file.write(line + "\n")


if __name__ == "__main__":
    main()
