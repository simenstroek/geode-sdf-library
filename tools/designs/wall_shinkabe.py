"""Japanese walls: shinkabe bay, namako kura module, roofed tsuiji.
    python tools/designs/wall_shinkabe.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube, rod, layer
from render import ROOT


def group(n, children, **k):
    return {"name": n, "at": [0, 0, 0], **k, "children": children}


def sharp(o):
    """Geode defaults to blend 0.02 and round 0.1."""
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.1)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(width, layers):
    """Clip every layer flush to the module width so copies tile."""
    out = []
    for name, rough, color, shapes in layers:
        shapes = shapes + [cube("clip", [0, 2, 0], [width, 8, 4], color, mode="intersect", round=0)]
        out.append(layer(name, [sharp(s) for s in shapes], rough))
    return {"layers": out}


def shinkabe():
    W, P, WOOD, WOOD2, EARTH, ST = 1.82, "#8c6a48", "#8c6a48", "#a07c56", "#d9c8a0", "#99968d"
    x = W / 2
    w = [cube("post", [x, 1.62, 0], [0.14, 2.5, 0.16], WOOD, mirror="x", round=0.06),
         cube("dodai", [0, 0.31, 0], [1.9, 0.15, 0.18], WOOD2, round=0.05),
         cube("keta", [0, 2.91, 0], [1.9, 0.18, 0.19], WOOD2, round=0.05),
         cube("ketagroove", [0, 2.89, 0.097], [1.9, 0.016, 0.02], WOOD, mode="sub", mirror="z")]
    for i, y in enumerate((0.95, 1.75, 2.45)):
        w.append(cube(f"nuki{i}", [0, y, 0], [1.9, 0.1, 0.125], WOOD2, round=0.04))
        # wedge: a tapered key driven in beside the post, over the rail
        for z in (1, -1):
            w.append(group(f"wedge{i}{z + 1}", [
                cube("body", [x - 0.13, y + 0.07, z * 0.052], [0.13, 0.055, 0.04], "#6f5136"),
                cube("taper", [x - 0.14, y + 0.117, z * 0.052], [0.2, 0.05, 0.1], "#6f5136", rotate=[0, 0, 10], mode="sub")], mirror="x"))
    for y in (0.31, 2.91):
        w.append(rod(f"peg{int(y)}", [x - 0.11, y, -0.1], [x - 0.11, y, 0.1], 0.022, "#6f5136"))
    p = [cube("panel", [0, 1.62, 0], [1.9, 2.52, 0.08], EARTH)]
    for z in (0.04, -0.04):  # shadow gap where the plaster meets the timber
        k = int(z > 0)
        p.append(cube(f"reveal{k}", [x - 0.082, 1.62, z], [0.022, 2.52, 0.024], "#bda980", mode="sub", mirror="x"))
        for i, y in enumerate((0.397, 0.888, 1.012, 1.688, 1.812, 2.388, 2.512, 2.808)):
            p.append(cube(f"gap{k}{i}", [0, y, z], [1.9, 0.022, 0.024], "#bda980", mode="sub"))
    s = [cube("sill", [0, 0.12, 0], [1.9, 0.245, 0.22], ST, round=0.08),
         cube("top_cham", [0, 0.235, 0], [1.9, 0.02, 0.19], ST)]
    for i, jx in enumerate((-0.47, 0.33)):
        s.append(cube(f"joint{i}", [jx, 0.12, 0], [0.018, 0.3, 0.3], "#77746c", mode="sub"))
    return module(W, [("Wood", 0.75, WOOD, w), ("Plaster", 0.9, EARTH, p), ("Stone", 0.9, ST, s)])


def namako():
    W, WHITE, JOINT, TILE, TILE2 = 2.0, "#e4dfd2", "#f1ede2", "#4e5763", "#7b8490"
    p = [cube("body", [0, 1.5, 0], [2.1, 3.0, 0.3], WHITE),
         cube("skirt", [0, 0.07, 0.02], [2.1, 0.14, 0.39], "#c9c4b8", round=0.03),
         cube("back_skirt", [0, 0.3, -0.16], [2.1, 0.6, 0.05], "#c9c4b8"),
         # hachimaki: the stepped plaster cornice under a kura's eaves
         cube("band", [0, 2.82, 0], [2.1, 0.1, 0.35], JOINT, round=0.1),
         cube("cornice", [0, 2.935, 0], [2.1, 0.13, 0.41], JOINT, round=0.1)]
    beads = []
    for i in range(12):
        c = -1.08 + 0.4 * i  # pitch 0.4 divides the width, so the lattice tiles
        for s in (1, -1):
            beads.append(rod(f"b{i}{s + 1}", [-1.15, c - s * 1.15, 0.175], [1.15, c + s * 1.15, 0.175], 0.036, JOINT))
    beads.append(cube("zone", [0, 1.06, 0.2], [2.1, 1.9, 0.2], JOINT, mode="intersect"))
    p.append(group("lattice", beads))
    # flat border; the side strips are half width, so two modules make one strip
    p += [cube("frame_side", [0.97, 1.06, 0.186], [0.06, 1.9, 0.072], JOINT, mirror="x"),
          cube("frame_foot", [0, 0.17, 0.187], [2.1, 0.1, 0.074], JOINT),
          cube("frame_head", [0, 1.975, 0.187], [2.1, 0.09, 0.074], JOINT)]
    t = [cube("facing", [0, 1.06, 0.155], [2.1, 1.9, 0.04], TILE),
         cube("ledge", [0, 2.055, 0.185], [2.1, 0.045, 0.13], TILE2, rotate=[24, 0, 0]),
         cube("ledge_back", [0, 2.085, 0.155], [2.1, 0.07, 0.04], TILE)]
    for i in range(10):
        x = -0.9 + 0.2 * i
        t.append(rod(f"roll{i}", [x, 2.108, 0.145], [x, 2.055, 0.262], 0.032, TILE))
        t.append(rod(f"disc{i}", [x, 2.058, 0.255], [x, 2.047, 0.28], 0.043, TILE2))
    return module(W, [("Plaster", 0.85, WHITE, p), ("Tile", 0.6, TILE, t)])


def tsuijibei():
    W, EARTH, LINE, ST, WOOD, TILE, TILE2 = 3.0, "#cfae7c", "#a98a5e", "#99968d", "#8c6a48", "#727a84", "#878f99"
    face = lambda y: 0.36 - (y - 0.33) * 0.06
    a = -math.degrees(math.atan(0.06))
    body = [cube("core", [0, 1.13, 0], [3.1, 1.64, 0.74], EARTH),
            cube("batter", [0, 1.13, face(1.13) + 0.2], [3.2, 2.0, 0.4], EARTH, rotate=[a, 0, 0], mode="sub", mirror="z")]
    for i, y in enumerate((0.62, 0.88, 1.14, 1.40, 1.66)):
        body.append(cube(f"suji{i}", [0, y, face(y)], [3.2, 0.028, 0.05], LINE, mode="sub", mirror="z"))
    s = [cube("foot", [0, 0.18, 0], [3.1, 0.36, 0.8], ST, round=0.05),
         cube("bed", [0, 0.18, 0.4], [3.1, 0.02, 0.05], "#77746c", mode="sub", mirror="z")]
    for row, (y, xs) in enumerate(((0.09, (-1.1, -0.35, 0.45, 1.15)), (0.27, (-0.75, 0.05, 0.8)))):
        for i, x in enumerate(xs):
            s.append(cube(f"j{row}_{i}", [x, y, 0.4], [0.022, 0.18, 0.05], "#77746c", mode="sub", mirror="z"))
    w = [cube("plate", [0, 1.975, 0], [3.1, 0.09, 0.62], WOOD, round=0.03),
         cube("purlin", [0, 2.075, 0.44], [3.1, 0.06, 0.07], WOOD, mirror="z"),
         group("gable", [cube("g", [0, 2.14, 0], [3.1, 0.26, 0.5], "#7d5e40"),
                         cube("cut", [0, 2.40, 0.3], [3.2, 0.2, 0.75], "#7d5e40", rotate=[19.65, 0, 0], mode="sub", mirror="z")])]
    for i in range(6):
        x = -1.25 + 0.5 * i
        w.append(cube(f"arm{i}", [x, 2.025, 0], [0.09, 0.07, 1.0], "#a07c56", round=0.03))
    pitch = math.atan2(0.2, 0.56)
    L = 0.6

    def at(x, d, up):  # d down the slope from the ridge, up along the roof normal
        return [x, round(2.30 - d * math.sin(pitch) + up * math.cos(pitch), 4), round(d * math.cos(pitch) + up * math.sin(pitch), 4)]
    deg = [round(math.degrees(pitch), 3), 0, 0]
    t = [cube("deck", at(0, L / 2, -0.02), [3.1, 0.05, L], TILE, rotate=deg, mirror="z"),
         cube("lap", at(0, L * 0.5, 0.008), [3.1, 0.016, 0.022], "#5f666f", rotate=deg, mode="sub", mirror="z"),
         cube("noshi1", [0, 2.305, 0], [3.1, 0.05, 0.19], TILE2),
         cube("noshi2", [0, 2.35, 0], [3.1, 0.044, 0.15], TILE),
         rod("cap", [-1.55, 2.385, 0], [1.55, 2.385, 0], 0.048, TILE2)]
    for i in range(12):
        x = -1.375 + 0.25 * i
        t.append(rod(f"roll{i}", at(x, 0.05, 0.022), at(x, L, 0.022), 0.042, TILE2, mirror="z"))
        t.append(rod(f"disc{i}", at(x, L - 0.015, 0.022), at(x, L + 0.022, 0.022), 0.056, TILE, mirror="z"))
        t.append(rod(f"eye{i}", at(x, L + 0.01, 0.022), at(x, L + 0.05, 0.022), 0.028, TILE2, mode="sub", mirror="z"))
    for i in range(6):  # ridge cap joints
        t.append(cube(f"capj{i}", [-1.25 + 0.5 * i, 2.40, 0], [0.016, 0.07, 0.12], TILE, mode="sub"))
    return module(W, [("Plaster", 0.95, EARTH, body), ("Stone", 0.9, ST, s), ("Wood", 0.75, WOOD, w), ("Tile", 0.6, TILE, t)])


if __name__ == "__main__":
    for name, make in (("wall_shinkabe", shinkabe), ("wall_namako", namako), ("wall_tsuijibei", tsuijibei)):
        (ROOT / "japanese/architecture/walls" / name / "candidates/c01.json").write_text(json.dumps(make(), indent=1))
