"""Writes the list of points where the simulation saves the wind. Same spacing as our Pitot probe,
but all the way from wall to wall, plus one row in front of the cylinder.

How to use it:  python3 make_points.py system/points
"""
import sys


def main():
    with open(sys.argv[1], "w") as file:
        file.write("probeLocations\n(\n")
        for x in [-9, 8, 12, 16]:  # cylinder widths behind the cylinder
            for i in range(139):
                inches = -6.9 + 0.1 * i
                # a hair off, so no point sits exactly on the line between two cells
                file.write(f"    ({x + 0.001} {inches / 0.75 + 0.0013:.5f} 0.5017)\n")
        file.write(");\n")


if __name__ == "__main__":
    main()
