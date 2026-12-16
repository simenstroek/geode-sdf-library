"""Japanese gates: stone shinmei torii, yakuimon, tea garden wicket.
    python tools/designs/gate_torii_stone.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube, rod, ball, layer
from render import ROOT


def group(n, children, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": children}


def sharp(o):
    """Geode defaults to blend 0.02 and round 0.1."""
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.12)
    for k in o.get("children", []):
        sharp(k)
    return o


def spec(*layers):
    return {"layers": [layer(n, [sharp(s) for s in shapes], r) for n, r, shapes in layers]}


def tube(n, a, b, r_out, r_in, c, **k):
    d = [(q - p) for p, q in zip(a, b)]
    a2, b2 = [p - v for p, v in zip(a, d)], [q + v for q, v in zip(b, d)]
    return group(n, [rod(n + "o", a, b, r_out, c), rod(n + "i", a2, b2, r_in, c, mode="sub")], **k)


def torii():
    S, S2, S3, J = "#a5a299", "#b5b2a8", "#969389", "#7f7c74"
    X = 1.15
    w = []
    for s in (-1, 1):
        k = int(s > 0)
        x = s * X
        w += [{"name": f"drum{k}", "brush": "lathe", "at": [x, 0.14, 0], "color": S3,
               "profile": [[0.0, -0.14], [0.29, -0.139], [0.33, -0.09], [0.335, 0.08], [0.29, 0.139], [0.0, 0.14]]},
              group(f"shaft{k}", [rod(f"pillar{k}", [x, 0.25, 0], [x, 3.0, 0], 0.17, S)] +
                    [group(f"joint{k}{i}", [rod("o", [x, y - 0.012, 0], [x, y + 0.012, 0], 0.3, J),
                                            rod("i", [x, y - 0.1, 0], [x, y + 0.1, 0], 0.152, J, mode="sub")], mode="sub")
                     for i, y in enumerate((1.02, 1.82, 2.72) if s < 0 else (0.9, 1.7, 2.66))]),
              # daiwa-less shinmei: only a low collar where the shaft meets the footing
              rod(f"collar{k}", [x, 0.26, 0], [x, 0.35, 0], 0.205, S2)]
    w.append(cube("nuki", [0, 2.34, 0], [2 * X, 0.22, 0.11], S2))
    # kasagi: one straight faceted stone, ridge-backed, ends cut square
    w.append(group("kasagi", [
        cube("block", [0, 3.07, 0], [3.4, 0.32, 0.4], S2),
        cube("top", [0, 3.29, 0.17], [3.6, 0.16, 0.34], S2, rotate=[28, 0, 0], mode="sub", mirror="z"),
        cube("under", [0, 2.89, 0.215], [3.6, 0.14, 0.14], S2, rotate=[45, 0, 0], mode="sub", mirror="z")]))
    return spec(("Stone", 0.9, w))


def yakuimon():
    W, W2, W3, TILE, TILE2, MET, ST, ST2 = "#8c6a48", "#a07c56", "#86694b", "#6f7782", "#8a929b", "#6d6a5e", "#99968d", "#aaa79d"
    X, ZF, ZR, ZC = 1.45, 0.35, -0.75, -0.2
    wood, stone, metal, tile = [], [], [], []
    for s in (-1, 1):
        k, x = int(s > 0), s * X
        wood += [cube(f"main{k}", [x, 1.68, ZF], [0.34, 3.0, 0.34], W, round=0.03),
                 cube(f"rear{k}", [x, 1.68, ZR], [0.24, 3.0, 0.24], W, round=0.03),
                 cube(f"tie_lo{k}", [x, 0.78, ZC], [0.1, 0.18, 1.1], W2),
                 cube(f"tie_hi{k}", [x, 2.42, ZC], [0.1, 0.2, 1.1], W2),
                 cube(f"tie_end{k}", [x, 2.42, ZR - 0.19], [0.1, 0.13, 0.16], W2),
                 cube(f"beam{k}", [x, 3.27, ZC], [0.22, 0.22, 1.86], W2, round=0.03),
                 cube(f"strut{k}", [x, 3.6, ZC], [0.18, 0.5, 0.2], W3),
                 cube(f"cap{k}", [x, 3.73, ZC], [0.2, 0.1, 0.44], W2)]
        stone += [cube(f"foot_f{k}", [x, 0.11, ZF], [0.56, 0.22, 0.56], ST, round=0.1),
                  cube(f"foot_r{k}", [x, 0.11, ZR], [0.44, 0.22, 0.44], ST, round=0.1)]
    wood += [group("kabuki", [cube("b", [0, 2.86, ZF], [3.9, 0.36, 0.42], W2, round=0.03),
                              cube("groove", [0, 2.75, ZF + 0.21], [3.9, 0.025, 0.03], W3, mode="sub")]),
             cube("purlin_f", [0, 3.45, ZC + 0.8], [4.1, 0.15, 0.15], W2),
             cube("purlin_r", [0, 3.45, ZC - 0.8], [4.1, 0.15, 0.15], W2),
             cube("ridge_beam", [0, 3.85, ZC], [4.1, 0.16, 0.18], W2)]
    stone += [group("sill", [cube("b", [0, 0.09, ZF - 0.03], [2.7, 0.18, 0.4], ST2, round=0.05),
                             cube("j", [0.4, 0.09, ZF - 0.03], [0.015, 0.3, 0.5], ST, mode="sub")])]
    # leaves: planks on a pivot post that turns in the lintel above and the sill below
    zd = 0.27
    for s in (-1, 1):
        k = int(s > 0)
        leaf = [cube("boards", [s * 0.635, 1.44, zd], [1.245, 2.42, 0.1], W3)]
        for i in range(1, 5):
            for z in (-1, 1):
                leaf.append(cube(f"v{i}{z + 1}", [s * (0.012 + 0.245 * i), 1.44, zd + z * 0.05], [0.016, 2.5, 0.024], "#6a5139", mode="sub"))
        wood.append(group(f"leaf{k}", leaf))
        wood.append(rod(f"pivot{k}", [s * 1.215, 0.14, zd], [s * 1.215, 2.74, zd], 0.06, W2))
        for i, y in enumerate((0.55, 1.44, 2.33)):
            metal.append(cube(f"strap{k}{i}", [s * 0.66, y, zd], [1.14, 0.11, 0.124], MET))
            metal.append(tube(f"knuckle{k}{i}", [s * 1.215, y - 0.09, zd], [s * 1.215, y + 0.09, zd], 0.082, 0.05, MET))
            for j in range(4):
                metal.append(ball(f"boss{k}{i}{j}", [s * (0.16 + 0.27 * j), y, zd + 0.062], [0.1, 0.1, 0.07], "#8a836c"))
        metal.append(rod(f"pull_plate{k}", [s * 0.16, 1.22, zd + 0.03], [s * 0.16, 1.22, zd + 0.072], 0.085, MET))
        metal.append(tube(f"pull{k}", [s * 0.16, 1.15, zd + 0.06], [s * 0.16, 1.15, zd + 0.095], 0.085, 0.058, "#8a836c"))
        metal.append(tube(f"shoe{k}", [s * 1.215, 0.17, zd], [s * 1.215, 0.25, zd], 0.085, 0.05, MET))
        # nail head covers on the lintel over each main post
        metal.append(ball(f"kugi{k}", [s * X, 2.86, ZF + 0.21], [0.16, 0.16, 0.1], "#8a836c"))
        metal.append(cube(f"endcap{k}", [s * 1.93, 2.86, ZF], [0.07, 0.38, 0.44], MET))
    # tiled gable roof, ridge along X
    pitch = math.radians(28)
    half, Yr = 1.14, 3.98
    L = half / math.cos(pitch)
    deg = math.degrees(pitch)

    def at(x, d, up, side):
        return [x, round(Yr - d * math.sin(pitch) + up * math.cos(pitch), 4), round(ZC + side * (d * math.cos(pitch) + up * math.sin(pitch)), 4)]
    for side in (-1, 1):
        k = int(side > 0)
        r = [side * deg, 0, 0]
        tile.append(cube(f"deck{k}", at(0, L / 2, 0, side), [4.24, 0.09, L], TILE, rotate=r))
        tile.append(cube(f"lap{k}", at(0, L * 0.52, 0.045, side), [4.3, 0.025, 0.03], "#59616b", rotate=r, mode="sub"))
        for i in range(14):
            x = -1.95 + 0.3 * i
            tile.append(rod(f"roll{k}{i}", at(x, 0.05, 0.055, side), at(x, L, 0.055, side), 0.055, TILE2))
            tile.append(rod(f"disc{k}{i}", at(x, L - 0.03, 0.05, side), at(x, L + 0.035, 0.05, side), 0.075, TILE))
        for i in range(14):  # taruki: carry the deck on the purlins and ridge beam
            x = -1.95 + 0.3 * i
            wood.append(cube(f"taruki{k}{i}", at(x, L / 2 - 0.01, -0.085, side), [0.1, 0.1, L - 0.02], W2, rotate=r))
        for s in (-1, 1):
            j = f"{k}{int(s > 0)}"
            wood.append(cube(f"hafu{j}", at(s * 2.07, L / 2 - 0.02, -0.12, side), [0.09, 0.18, L - 0.06], W3, rotate=r))
            tile.append(rod(f"verge{j}", at(s * 2.1, 0.02, 0.075, side), at(s * 2.1, L, 0.075, side), 0.08, TILE))
    tile += [cube("noshi1", [0, Yr + 0.04, ZC], [4.3, 0.12, 0.3], TILE),
             cube("noshi2", [0, Yr + 0.12, ZC], [4.32, 0.07, 0.22], TILE2),
             rod("cap", [-2.18, Yr + 0.16, ZC], [2.18, Yr + 0.16, ZC], 0.075, TILE)]
    for s in (-1, 1):
        tile.append(cube(f"onigawara{int(s > 0)}", [s * 2.17, Yr + 0.1, ZC], [0.12, 0.3, 0.34], TILE2, round=0.12))
    return spec(("Wood", 0.75, wood), ("Tile", 0.6, tile), ("Metal", 0.45, metal), ("Stone", 0.9, stone))


def wicket():
    LOG, LOG2, BARK, BARK2, BAM, TIE, ST = "#98754f", "#a98760", "#86604a", "#91694a", "#b3a166", "#7a6840", "#99968d"
    X = 0.74
    wood, acc, stone = [], [], []
    for s in (-1, 1):
        k = int(s > 0)
        prof = [[0.0, -1.03], [0.11, -1.02], [0.095, -0.6], [0.1, -0.15], [0.088, 0.3], [0.092, 0.65], [0.082, 1.0], [0.0, 1.03]]
        wood += [{"name": f"post{k}", "brush": "lathe", "at": [s * X, 1.06, 0], "color": LOG, "profile": prof},
                 ball(f"knot{k}", [s * (X + 0.075), 0.75 + 0.5 * k, 0.03], [0.07, 0.1, 0.08], LOG),
                 rod(f"arm{k}", [s * X, 2.065, -0.4], [s * X, 2.065, 0.4], 0.05, LOG2),
                 rod(f"strut{k}", [s * X, 2.05, 0], [s * X, 2.27, 0], 0.045, LOG2)]
        stone.append({"name": f"base{k}", "brush": "lathe", "at": [s * X, 0.06, 0], "color": ST,
                      "profile": [[0.0, -0.06], [0.17, -0.059], [0.19, 0.0], [0.14, 0.059], [0.0, 0.06]]})
    wood += [rod("kabuki", [-0.98, 1.86, 0], [0.98, 1.86, 0], 0.065, LOG2),
             rod("purlin_f", [-0.99, 2.14, 0.3], [0.99, 2.14, 0.3], 0.042, LOG),
             rod("purlin_b", [-0.99, 2.14, -0.3], [0.99, 2.14, -0.3], 0.042, LOG),
             rod("ridge_log", [-0.99, 2.25, 0], [0.99, 2.25, 0], 0.048, LOG)]
    stone.append(group("step", [cube("slab", [0.02, 0.05, 0.02], [1.34, 0.1, 0.46], "#a8a59b", round=0.12),
                                cube("chip", [0.72, 0.1, 0.27], [0.2, 0.2, 0.2], ST, rotate=[0, 35, 0], mode="sub")]))
    pitch = math.radians(22)
    Yr, L = 2.31, 0.58

    def at(x, d, up, side):
        return [x, round(Yr - d * math.sin(pitch) + up * math.cos(pitch), 4), round(side * (d * math.cos(pitch) + up * math.sin(pitch)), 4)]
    for side in (-1, 1):
        k = int(side > 0)
        r = [side * 22, 0, 0]
        for c in range(3):  # bark courses, each shorter than the one below
            l = L - 0.18 * c
            wood.append(cube(f"bark{k}{c}", at(0, l / 2 - 0.01, 0.052 * c, side), [2.04 - 0.02 * c, 0.058, l + 0.02], BARK2 if c % 2 else BARK, rotate=r))
        for i in range(9):  # torn strips at the eave and along each course
            x = -0.88 + 0.22 * i
            for c in range(3):
                wood.append(cube(f"split{k}{c}_{i}", at(x + 0.07 * c, L - 0.18 * c - 0.06, 0.052 * c + 0.03, side), [0.014, 0.03, 0.13], "#6a4a34", rotate=r, mode="sub"))
        for i, x in enumerate((-0.66, 0, 0.66)):
            acc.append(rod(f"batten{k}{i}", at(x, 0.02, 0.15, side), at(x, 0.25, 0.14, side), 0.026, BAM))
        acc.append(rod(f"press{k}", at(-1.0, 0.16, 0.15, side), at(1.0, 0.16, 0.15, side), 0.03, BAM))
    acc.append(rod("ridge_bam", [-1.04, Yr + 0.17, 0], [1.04, Yr + 0.17, 0], 0.045, BAM))
    wood.append(cube("ridge_bed", [0, Yr + 0.09, 0], [2.0, 0.12, 0.13], BARK2))
    for i, x in enumerate((-0.66, 0, 0.66)):
        acc.append(tube(f"lash{i}", [x - 0.022, Yr + 0.17, 0], [x + 0.022, Yr + 0.17, 0], 0.07, 0.035, TIE))
    # half-height door hung on the left post by two cord loops
    x0, x1, y0, y1 = -0.6, 0.6, 0.27, 1.27
    wood += [rod("pivot", [x0, 0.22, 0], [x0, 1.42, 0], 0.045, LOG2),
             cube("latch_stile", [x1 - 0.035, (y0 + y1) / 2, 0], [0.07, y1 - y0, 0.075], LOG2),
             cube("rail_lo", [0, y0 + 0.035, 0], [1.2, 0.07, 0.07], LOG2),
             cube("rail_hi", [0, y1 - 0.035, 0], [1.2, 0.08, 0.075], LOG2),
             cube("latch", [x1 - 0.02, 1.02, 0.055], [0.14, 0.05, 0.045], LOG)]
    lat = []
    for i in range(9):
        c = -0.9 + 0.23 * i
        for s in (1, -1):
            lat.append(rod(f"b{i}{s + 1}", [c - 0.55, 0.77 - s * 0.55, s * 0.012], [c + 0.55, 0.77 + s * 0.55, s * 0.012], 0.03, BAM))
    lat.append(cube("clip", [0, 0.77, 0], [1.14, 0.9, 0.2], BAM, mode="intersect"))
    acc.append(group("lattice", lat))
    for i, y in enumerate((0.44, 1.12)):
        wood.append(cube(f"block{i}", [-X + 0.11, y - 0.06, 0], [0.09, 0.05, 0.08], LOG))
        acc.append(group(f"loop{i}", [rod("o", [-0.66, y - 0.028, 0], [-0.66, y + 0.028, 0], 0.11, TIE),
                                      rod("i", [-0.66, y - 0.2, 0], [-0.66, y + 0.2, 0], 0.07, TIE, mode="sub")]))
    return spec(("Wood", 0.8, wood), ("Accent", 0.7, acc), ("Stone", 0.9, stone))


if __name__ == "__main__":
    for name, make in (("gate_torii_stone", torii), ("gate_yakuimon", yakuimon), ("gate_garden_wicket", wicket)):
        (ROOT / "japanese/architecture/gates" / name / "candidates/c01.json").write_text(json.dumps(make(), indent=1))
