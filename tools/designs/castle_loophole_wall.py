"""Japanese castle: loophole dobei, stone-drop bay, barred window.
    python tools/designs/castle_loophole_wall.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1]), str(here.parent)]
from hand_batch4 import cube, rod
from render import ROOT
from wall_shinkabe import module, group

WHITE, TRIM, CUT = "#e4dfd2", "#f1ede2", "#c3beb2"
TILE, TILE2, ST, JOINT = "#727a84", "#878f99", "#99968d", "#77746c"
WOOD, WOOD2 = "#8c6a48", "#a07c56"


def box(n, x, y0, y1, z0, z1, c, **k):
    return cube(n, [x[0], (y0 + y1) / 2, (z0 + z1) / 2], [x[1], y1 - y0, z1 - z0], c, round=k.pop("round", 0), **k)


def triangle(n, x, y, z, w, h, d, c):
    """Apex-up triangular cutter: a box with both upper corners sliced off."""
    ln, kids = math.hypot(w / 2, h), [cube(n + "b", [0, 0, 0], [w, h, d], c, round=0)]
    for s in (1, -1):
        nx, ny = s * h / ln, w / 2 / ln
        kids.append(cube(f"{n}s{s + 1}", [s * w / 4 + nx / 2, ny / 2, 0], [1, 1, d + 0.2], c, mode="sub", round=0,
                         rotate=[0, 0, round(math.degrees(math.atan2(ny, nx)), 3)]))
    return group(n, kids, at=[x, y, z], mode="sub")


def loophole():
    R = 1.86
    pitch, L = math.atan2(0.2, 0.56), 0.42
    deg = [round(math.degrees(pitch), 3), 0, 0]

    def at(x, d, up):
        return [x, round(R - d * math.sin(pitch) + up * math.cos(pitch), 4), round(d * math.cos(pitch) + up * math.sin(pitch), 4)]

    p = [box("body", (0, 3.1), 0.34, 1.62, -0.2, 0.2, WHITE),
         box("band", (0, 3.1), 1.50, 1.60, -0.235, 0.235, TRIM, round=0.05),
         group("gable", [box("g", (0, 3.1), R - 0.29, R - 0.03, -0.24, 0.24, WHITE),
                         cube("cut", [0, R - 0.035, 0.3], [3.2, 0.2, 0.75], CUT, rotate=deg, mode="sub", mirror="z", round=0)])]
    # sama: deep-set, square-cut through, with a shallow surround outside and a wider splay step inside
    y = 1.0
    for i, (x, kind) in enumerate(((-1.125, "tri"), (-0.375, "square"), (0.375, "round"), (1.125, "slit"))):
        for tag, grow, z0, z1 in (("thru", 0.0, -0.4, 0.4), ("front", 0.11, 0.155, 0.3), ("back", 0.17, -0.3, -0.12)):
            n, c = f"{tag}{i}", CUT
            z, d = (z0 + z1) / 2, z1 - z0
            if tag == "back" or kind in ("square", "slit"):
                w, h = (0.14, 0.40) if kind == "slit" else (0.22, 0.22)
                p.append(cube(n, [x, y, z], [w + grow, h + grow, d], c, mode="sub", round=0))
            elif kind == "round":
                p.append(rod(n, [x, y, z0], [x, y, z1], 0.125 + grow / 2, c, mode="sub", round=0))
            else:
                p.append(triangle(n, x, y, z, 0.30 + grow * 1.6, 0.26 + grow * 1.4, d, c))
    s = [box("foot", (0, 3.1), 0, 0.36, -0.26, 0.26, ST, round=0.04),
         box("bed", (0, 3.1), 0.17, 0.19, 0.235, 0.285, JOINT, mode="sub", mirror="z")]
    for row, (yy, xs) in enumerate(((0.09, (-1.1, -0.35, 0.45, 1.15)), (0.27, (-0.75, 0.05, 0.8)))):
        for i, x in enumerate(xs):
            s.append(cube(f"j{row}_{i}", [x, yy, 0.26], [0.022, 0.18, 0.05], JOINT, mode="sub", mirror="z", round=0))
    t = [cube("deck", at(0, L / 2, -0.02), [3.1, 0.05, L], TILE, rotate=deg, mirror="z", round=0),
         cube("lap", at(0, L * 0.55, 0.008), [3.1, 0.016, 0.022], TILE, rotate=deg, mode="sub", mirror="z", round=0),
         box("noshi1", (0, 3.1), R - 0.02, R + 0.04, -0.095, 0.095, TILE2),
         box("noshi2", (0, 3.1), R + 0.04, R + 0.085, -0.075, 0.075, TILE),
         rod("cap", [-1.55, R + 0.09, 0], [1.55, R + 0.09, 0], 0.052, TILE2)]
    for i in range(12):
        x = -1.375 + 0.25 * i
        t += [rod(f"roll{i}", at(x, 0.05, 0.022), at(x, L, 0.022), 0.042, TILE2, mirror="z", round=0),
              rod(f"disc{i}", at(x, L - 0.015, 0.022), at(x, L + 0.022, 0.022), 0.056, TILE, mirror="z", round=0),
              rod(f"eye{i}", at(x, L + 0.01, 0.022), at(x, L + 0.05, 0.022), 0.028, TILE2, mode="sub", mirror="z", round=0),
              cube(f"capj{i}", [-1.5 + 0.25 * i + 0.125, R + 0.11, 0], [0.014, 0.08, 0.13], TILE, mode="sub", round=0)]
    return module(3.0, [("Plaster", 0.9, WHITE, p), ("Stone", 0.9, ST, s), ("Tile", 0.6, TILE, t)])


def bars(n, xs, y0, y1, z, c, w=0.07):
    return [box(f"{n}{i}", (x, w), y0, y1, z - w / 2, z + w / 2, c) for i, x in enumerate(xs)]


def ishiotoshi():
    zf = -0.275  # panel face; skirt lip stands 0.7 out from it
    win = lambda n: box(n, (0, 0.96), 1.48, 1.96, -0.42, 0.2, CUT, mode="sub")
    skirt = group("skirt", [
        box("s", (0, 1.56), 0.38, 1.32, zf - 0.02, zf + 0.7, WHITE),
        cube("slope", [0, 1.05, 0.598], [2.0, 2.2, 1.0], WHITE, rotate=[-30, 0, 0], mode="sub", round=0),
        box("chute", (0, 1.32), 0.1, 0.58, zf + 0.06, zf + 0.48, CUT, mode="sub")])
    p = [box("panel", (0, 2.1), 0, 2.5, zf - 0.25, zf, WHITE),
         box("head", (0, 2.1), 2.40, 2.50, zf - 0.02, zf + 0.045, TRIM, round=0.05),
         box("waist", (0, 2.1), 1.18, 1.30, zf - 0.02, zf + 0.04, TRIM, round=0.05),
         box("foot", (0, 2.1), 0.0, 0.12, zf - 0.02, zf + 0.035, TRIM),
         box("bay", (0, 1.56), 1.30, 2.14, zf - 0.02, zf + 0.18, WHITE),
         box("lip", (0, 1.62), 1.24, 1.33, zf - 0.02, zf + 0.215, TRIM, round=0.05),
         skirt, win("window")]
    w = [box("sill", (0, 1.14), 1.41, 1.49, zf, zf + 0.23, WOOD),
         box("lintel", (0, 1.14), 1.95, 2.03, zf, zf + 0.22, WOOD),
         box("jamb", (0.51, 0.08), 1.47, 1.97, zf, zf + 0.21, WOOD, mirror="x"),
         *bars("bar", (-0.33, -0.11, 0.11, 0.33), 1.47, 1.97, zf + 0.12, WOOD2),
         # shitaji of the chute: lip frame, slats across the mouth, corner posts
         box("beam", (0, 1.66), 0.33, 0.45, zf + 0.60, zf + 0.73, WOOD),
         box("side", (0.77, 0.12), 0.33, 0.45, zf, zf + 0.70, WOOD, mirror="x"),
         *[box(f"slat{i}", (x, 0.08), 0.37, 0.43, zf, zf + 0.64, WOOD2) for i, x in enumerate((-0.5, -0.3, -0.1, 0.1, 0.3, 0.5))],
         box("arm", (0.6, 0.13), 0.22, 0.36, zf - 0.02, zf + 0.68, WOOD, mirror="x"),
         rod("brace", [0.6, 0.03, zf], [0.6, 0.27, zf + 0.36], 0.05, WOOD, mirror="x", round=0),
         box("shoe", (0.6, 0.15), 0.0, 0.16, zf - 0.02, zf + 0.05, WOOD, mirror="x")]
    pitch, L, R = math.radians(26), 0.47, 2.37
    deg = [26, 0, 0]

    def at(x, d, up):
        return [x, round(R - d * math.sin(pitch) + up * math.cos(pitch), 4), round(zf + d * math.cos(pitch) + up * math.sin(pitch), 4)]

    t = [cube("deck", at(0, L / 2, -0.02), [1.76, 0.055, L], TILE, rotate=deg, round=0),
         cube("lap", at(0, L * 0.55, 0.01), [1.8, 0.016, 0.022], TILE, rotate=deg, mode="sub", round=0),
         box("flash", (0, 1.8), R - 0.01, R + 0.07, zf - 0.02, zf + 0.07, TILE2)]
    for i in range(7):
        x = -0.75 + 0.25 * i
        t += [rod(f"roll{i}", at(x, 0.04, 0.022), at(x, L, 0.022), 0.042, TILE2, round=0),
              rod(f"disc{i}", at(x, L - 0.015, 0.022), at(x, L + 0.022, 0.022), 0.056, TILE, round=0),
              rod(f"eye{i}", at(x, L + 0.01, 0.022), at(x, L + 0.05, 0.022), 0.028, TILE2, mode="sub", round=0)]
    w += [box("strut", (0.72, 0.09), 2.02, 2.20, zf, zf + 0.24, WOOD, mirror="x")]
    return module(2.0, [("Plaster", 0.9, WHITE, p), ("Wood", 0.75, WOOD, w), ("Tile", 0.6, TILE, t)])


def window():
    def cuts():
        return [box("open", (0, 1.16), 0.75, 1.66, -0.4, 0.4, CUT, mode="sub"),
                box("reveal", (0, 1.34), 0.66, 1.76, 0.12, 0.4, CUT, mode="sub"),
                box("inner", (0, 1.34), 0.66, 1.76, -0.4, -0.12, CUT, mode="sub")]
    p = [box("body", (0, 2.1), 0, 2.5, -0.2, 0.2, WHITE),
         box("skirt", (0, 2.1), 0, 0.22, -0.23, 0.23, TRIM, round=0.04),
         box("waist", (0, 2.1), 0.46, 0.56, -0.225, 0.225, TRIM, round=0.05),
         # hachimaki: stepped moulded head band
         box("band1", (0, 2.1), 1.90, 1.98, -0.23, 0.23, TRIM, round=0.04),
         box("band2", (0, 2.1), 1.97, 2.10, -0.265, 0.265, TRIM, round=0.08),
         box("top", (0, 2.1), 2.40, 2.50, -0.24, 0.24, TRIM, round=0.05),
         *cuts(), *bars("bar", (-0.3866, -0.1933, 0, 0.1933, 0.3866), 0.73, 1.68, 0.02, TRIM, 0.08)]
    w = [box("sill", (0, 1.4), 0.66, 0.755, 0.10, 0.25, WOOD),
         box("lintel", (0, 1.4), 1.66, 1.78, 0.10, 0.23, WOOD),
         box("insill", (0, 1.34), 0.66, 0.755, -0.23, -0.11, WOOD),
         box("inlintel", (0, 1.34), 1.66, 1.76, -0.215, -0.11, WOOD),
         box("injamb", (0.625, 0.09), 0.73, 1.68, -0.215, -0.11, WOOD, mirror="x"),
         rod("hinge", [-0.72, 1.76, 0.235], [0.72, 1.76, 0.235], 0.035, WOOD, round=0),
         box("strap", (0.45, 0.09), 1.72, 1.85, 0.17, 0.27, WOOD2, mirror="x"),
         # tsukiage-do: top hinged, propped out at 58 degrees
         group("shutter", [box("leaf", (0, 1.32), -0.98, 0.0, -0.035, 0.035, WOOD),
                           *[box(f"seam{i}", (x, 0.016), -1.1, 0.1, 0.022, 0.06, WOOD, mode="sub") for i, x in enumerate((-0.44, -0.22, 0, 0.22, 0.44))],
                           *[box(f"batten{i}", (0, 1.36), y, y + 0.09, 0.015, 0.065, WOOD2) for i, y in enumerate((-0.98, -0.55, -0.16))]],
               at=[0, 1.76, 0.25], rotate=[-58, 0, 0]),
         rod("prop", [0.54, 0.72, 0.22], [0.54, 1.29, 0.99], 0.032, WOOD2, mirror="x", round=0)]
    return module(2.0, [("Plaster", 0.9, WHITE, p), ("Wood", 0.75, WOOD, w)])


if __name__ == "__main__":
    for name, make in (("castle_loophole_wall", loophole), ("castle_ishiotoshi", ishiotoshi), ("castle_window_barred", window)):
        d = ROOT / "japanese/architecture/castle" / name / "candidates"
        (d / "c01.json").write_text(json.dumps(make(), indent=1))
