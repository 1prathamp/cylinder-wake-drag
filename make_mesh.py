"""Writes the drawing of the cylinder in the von Karman tunnel, for the mesh program gmsh.

How to use it:  python3 make_mesh.py 1 cylinder.geo
The number is the mesh size: 1 is normal, and 0.7 makes every cell 0.7 times as big.
The cylinder is 1 wide, and the air comes from the left.
"""
import math
import sys

# our tunnel is 14 inches wide and the cylinder 0.75, so the walls are 9.33 cylinder widths from the middle
HALF = 14 / 0.75 / 2


def main():
    scale = float(sys.argv[1])

    text = "// made by make_mesh.py\n"

    # the cylinder, as many short straight lines
    count = 2 * round(70 / scale)  # an even number, or the mesh gets odd leftover triangles
    for i in range(count):
        angle = 2 * math.pi * i / count
        x = 0.5 * math.cos(angle)
        y = 0.5 * math.sin(angle)
        text += f"Point({i + 1}) = {{{x:.8f}, {y:.8f}, 0, 0.02}};\n"
    for i in range(count):
        text += f"Line({i + 1}) = {{{i + 1}, {(i + 1) % count + 1}}};\n"
        text += f"Transfinite Curve({i + 1}) = 2;\n"
    text += f"Curve Loop(1) = {{1:{count}}};\n"

    # the tunnel, 10 in front and 25 behind
    text += f"Point(901) = {{-10, {-HALF}, 0, 1}};\nPoint(902) = {{25, {-HALF}, 0, 1}};\n"
    text += f"Point(903) = {{25, {HALF}, 0, 1}};\nPoint(904) = {{-10, {HALF}, 0, 1}};\n"
    text += "Line(901) = {901, 902};\nLine(902) = {902, 903};\n"
    text += "Line(903) = {903, 904};\nLine(904) = {904, 901};\n"
    text += "Curve Loop(2) = {901:904};\nPlane Surface(1) = {2, 1};\n"

    # smaller cells in the wake. Each row: cell size, left, right, half the height
    boxes = [(0.05, -0.7, 3, 1.0), (0.1, 0, 9, 2.0), (0.14, 0, 18, 3.0), (0.56, -3, 25, 4.5)]
    numbers = []
    for i in range(len(boxes)):
        size, left, right, height = boxes[i]
        n = i + 1
        numbers.append(str(n))
        text += f"Field[{n}] = Box;\n"
        text += f"Field[{n}].VIn = {size * scale};\nField[{n}].VOut = {1.1 * scale};\n"
        text += f"Field[{n}].XMin = {left};\nField[{n}].XMax = {right};\n"
        text += f"Field[{n}].YMin = {-height};\nField[{n}].YMax = {height};\n"
        text += f"Field[{n}].Thickness = 3;\n"
    text += "Field[8] = Min;\nField[8].FieldsList = {" + ", ".join(numbers) + "};\n"
    text += "Background Field = 8;\nMesh.MeshSizeExtendFromBoundary = 1;\n"

    # thin layers of cells on the cylinder, each 1.15 times as thick as the one before
    text += "Field[9] = BoundaryLayer;\n"
    text += f"Field[9].CurvesList = {{1:{count}}};\n"
    text += "Field[9].Size = 0.0008;\nField[9].Ratio = 1.15;\n"
    text += "Field[9].Thickness = 0.08;\nField[9].Quads = 1;\nBoundaryLayer Field = 9;\n"

    # four-sided cells, and make it one cell thick
    text += "Mesh.Algorithm = 6;\nMesh.RecombinationAlgorithm = 1;\nRecombine Surface {1};\n"
    text += "out[] = Extrude {0, 0, 1} { Surface{1}; Layers{1}; Recombine; };\n"
    text += 'Physical Volume("air") = {out[1]};\n'
    text += 'Physical Surface("back0") = {1};\n'
    text += 'Physical Surface("front0") = {out[0]};\n'
    text += 'Physical Surface("sides") = {out[2], out[4]};\n'
    text += 'Physical Surface("outlet") = {out[3]};\n'
    text += 'Physical Surface("inlet") = {out[5]};\n'
    text += f'Physical Surface("body") = {{out[{{6:{5 + count}}}]}};\n'

    with open(sys.argv[2], "w") as file:
        file.write(text)


if __name__ == "__main__":
    main()
