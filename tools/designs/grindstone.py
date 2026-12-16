"""Treadle grindstone, hand quern, gargoyle waterspout.
    python tools/designs/grindstone.py grindstone|quern|gargoyle   -> writes the next free candidates/cNN.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ST, ST2, ST3, DK, ROOT_M, group
from hand_batch4 import cube, rod, ball, layer

OAK, OAK2, IRON, GRIT = "#8a6640", "#9c7750", "#8e8e92", "#b3a68a"


def cut(n, at, size, c, **k):
    return cube(n, at, size, c, mode="sub", round=0, **k)


def lathe(n, at, prof, c, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": c, **k}


def grindstone():
    w, s, m = [], [], []
    # frame: two rails on splayed legs, axle along x
    for sx in (1, -1):
        x = 0.23 * sx
        w.append(cube(f"rail{sx}", [x, 0.56, 0], [0.11, 0.12, 1.1], OAK))
        for sz in (1, -1):
            w.append(rod(f"leg{sx}{sz}", [x + 0.09 * sx, 0.04, 0.56 * sz], [x, 0.56, 0.4 * sz], 0.055, OAK2, round=0.05))
            w.append(cube(f"foot{sx}{sz}", [x + 0.09 * sx, 0.035, 0.56 * sz], [0.15, 0.07, 0.15], OAK))
            w.append(cube(f"peg{sx}{sz}", [x + 0.06 * sx, 0.56, 0.4 * sz], [0.04, 0.05, 0.05], OAK2))
        # bearing block with an open notch, iron strap over the axle
        w.append(group(f"bearing{sx}", [cube(f"bb{sx}", [x, 0.67, 0], [0.13, 0.12, 0.24], OAK2),
                                         rod(f"bn{sx}", [x - 0.2, 0.72, 0], [x + 0.2, 0.72, 0], 0.045, OAK2, mode="sub")]))
        m.append(cube(f"strap{sx}", [x, 0.75, 0], [0.06, 0.06, 0.2], IRON))
    for sz in (1, -1):
        w.append(cube(f"cross{sz}", [0, 0.25, 0.47 * sz], [0.62, 0.09, 0.08], OAK))
        w.append(cube(f"tie{sz}", [0, 0.54, 0.47 * sz], [0.44, 0.07, 0.09], OAK))
    # trough hung between the rails; the wheel dips into it
    w.append(group("trough", [cube("tb", [0, 0.39, 0], [0.37, 0.24, 0.66], OAK2),
                              cut("tv", [0, 0.45, 0], [0.27, 0.24, 0.56], OAK2),
                              cut("tg1", [0, 0.39, 0], [0.5, 0.018, 0.7], OAK)]))
    for sz in (1, -1):
        w.append(cube(f"hang{sz}", [0, 0.49, 0.29 * sz], [0.46, 0.05, 0.06], OAK))
    # wheel
    s.append(group("wheel", [rod("disc", [-0.075, 0.72, 0], [0.075, 0.72, 0], 0.37, GRIT, round=0.12),
                             group("face", [rod("fo", [0.055, 0.72, 0], [0.2, 0.72, 0], 0.29, GRIT),
                                            rod("fi", [0, 0.72, 0], [0.3, 0.72, 0], 0.13, GRIT, mode="sub")], mode="sub"),
                             group("face2", [rod("go", [-0.2, 0.72, 0], [-0.055, 0.72, 0], 0.29, GRIT),
                                             rod("gi", [-0.3, 0.72, 0], [0, 0.72, 0], 0.13, GRIT, mode="sub")], mode="sub")]))
    for sx in (1, -1):
        w.append(cube(f"wedge{sx}", [0.085 * sx, 0.72, 0], [0.04, 0.13, 0.13], OAK2, rotate=[45, 0, 0]))
    # axle, collars, crank
    m.append(rod("axle", [-0.34, 0.72, 0], [0.38, 0.72, 0], 0.042, IRON))
    for x in (-0.33, -0.135, 0.135, 0.31):
        m.append(rod(f"collar{int(x * 1000)}", [x - 0.018, 0.72, 0], [x + 0.018, 0.72, 0], 0.062, IRON))
    m.append(cube("arm", [0.39, 0.635, 0], [0.05, 0.24, 0.07], IRON))
    m.append(rod("pin", [0.38, 0.54, 0], [0.45, 0.54, 0], 0.025, IRON))
    w.append(rod("handle", [0.42, 0.54, 0], [0.6, 0.54, 0], 0.042, OAK2, round=0.2))
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", w, 0.8), layer("Metal", m, 0.5)]}


def quern():
    s, w = [], []
    w.append(group("tray", [cube("tr", [0, 0.045, 0], [0.62, 0.09, 0.62], OAK2),
                            rod("trv", [0, 0.035, 0], [0, 0.3, 0], 0.285, OAK, mode="sub"),
                            cut("spoutcut", [0, 0.07, 0.31], [0.11, 0.07, 0.12], OAK)]))
    w.append(group("spout", [cube("sp", [0, 0.028, 0.35], [0.15, 0.056, 0.1], OAK2), cut("spv", [0, 0.055, 0.35], [0.09, 0.05, 0.14], OAK)]))
    for sx in (1, -1):
        for sz in (1, -1):
            w.append(cube(f"nail{sx}{sz}", [0.265 * sx, 0.092, 0.265 * sz], [0.03, 0.016, 0.03], OAK))
    # bedstone, then the runner with a seam between
    s.append(lathe("bed", [0, 0.09, 0], [[0.24, -0.065], [0.255, -0.03], [0.255, 0.055], [0.235, 0.07]], ST))
    top = [lathe("run", [0, 0.22, 0], [[0.215, -0.065], [0.238, -0.045], [0.232, 0.04], [0.21, 0.065]], ST2),
           lathe("dish", [0, 0.285, 0], [[0.04, -0.06], [0.07, -0.035], [0.125, 0.0], [0.135, 0.03]], ST2, mode="sub"),
           rod("eye", [0, 0.1, 0], [0, 0.4, 0], 0.055, ST, mode="sub")]
    for i in range(10):
        a = 36 * i + 18
        top.append(cut(f"dress{i}", [round(0.238 * math.sin(math.radians(a)), 4), 0.205, round(0.238 * math.cos(math.radians(a)), 4)],
                       [0.018, 0.08, 0.035], ST, rotate=[0, a, 18]))
    s.append(group("runner", top))
    s.append(rod("core", [0, 0.1, 0], [0, 0.17, 0], 0.07, DK))
    w.append(rod("spindle", [0, 0.15, 0], [0, 0.295, 0], 0.022, OAK2, round=0.1))
    w.append(cube("rynd", [0, 0.228, 0], [0.15, 0.03, 0.04], OAK, rotate=[0, -30, 0]))
    # handle socket and peg
    hx, hz = -0.16, 0.07
    s.append(rod("boss", [hx, 0.27, hz], [hx, 0.3, hz], 0.047, ST3, round=0.2))
    w.append(rod("collar", [hx, 0.295, hz], [hx, 0.318, hz], 0.035, OAK, round=0.1))
    w.append(lathe("handle", [hx, 0.355, hz], [[0.024, -0.11], [0.022, 0.02], [0.031, 0.075], [0.028, 0.1], [0.0, 0.108]], OAK2))
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", w, 0.8)]}


def gargoyle():
    s = []
    # wall slab behind (darker, so the beast stands out), joints front and back
    s.append(cube("slab", [0, 0.53, -0.5], [0.66, 1.06, 0.22], ST, round=0.005))
    for k, y in enumerate((0.27, 0.55, 0.83)):
        for f, z in (("f", -0.39), ("b", -0.61)):
            s.append(cut(f"bed{f}{k}", [0, y, z], [0.7, 0.026, 0.05], DK))
        for sx in (1, -1):
            s.append(cut(f"bedx{k}{sx}", [0.33 * sx, y, -0.5], [0.05, 0.026, 0.23], DK))
    s.append(cube("cope", [0, 1.09, -0.49], [0.76, 0.1, 0.3], ST2))
    s.append(cube("ledge", [0, 0.32, -0.17], [0.56, 0.14, 0.54], ST))
    s.append(cube("corbel", [0, 0.17, -0.27], [0.38, 0.2, 0.3], ST))
    s.append(rod("corbcut", [-0.4, 0.07, -0.12], [0.4, 0.07, -0.12], 0.13, ST, mode="sub"))
    b, hi = "#d3ccb8", "#c6bfab"
    # hunched body, haunches folded like a cat's
    s.append(cube("body", [0, 0.62, -0.18], [0.34, 0.36, 0.52], b, rotate=[-18, 0, 0], round=0.55))
    s.append(ball("haunch", [0.18, 0.53, -0.22], [0.22, 0.36, 0.36], b, mirror="x"))
    s.append(cube("hindpaw", [0.2, 0.43, -0.02], [0.14, 0.09, 0.2], b, mirror="x", round=0.3))
    # big shoulders, thick forelegs, paws clamped over the ledge
    s.append(ball("shoulder", [0.19, 0.69, 0.02], [0.26, 0.34, 0.28], b, mirror="x"))
    s.append(rod("foreleg", [0.21, 0.66, 0.03], [0.2, 0.44, 0.11], 0.075, b, mirror="x", round=0.3))
    s.append(cube("paw", [0.2, 0.425, 0.11], [0.18, 0.1, 0.18], b, mirror="x", round=0.35))
    for i, x in enumerate((0.142, 0.2, 0.258)):
        s.append(cube(f"toe{i}", [x, 0.355, 0.19], [0.05, 0.17, 0.07], b, mirror="x", round=0.45))
    # folded wings: thick slabs rising behind the shoulders, scalloped trailing edge
    wx = 0.245
    wing = [cube("wp", [wx, 0.86, -0.2], [0.085, 0.46, 0.36], hi, rotate=[-22, 0, 0], round=0.1),
            cube("wknuckle", [wx, 1.07, -0.14], [0.11, 0.12, 0.18], b, rotate=[-35, 0, 0], round=0.35)]
    for i, (y, z) in enumerate(((0.99, -0.41), (0.82, -0.43), (0.66, -0.34))):
        wing.append(rod(f"scallop{i}", [wx - 0.1, y, z], [wx + 0.1, y, z], 0.08, DK, mode="sub"))
    for i, (y, z) in enumerate(((0.99, -0.33), (0.85, -0.34), (0.73, -0.24))):
        wing.append(rod(f"rib{i}", [wx + 0.045, 1.05, -0.12], [wx + 0.045, y, z], 0.016, DK, mode="sub"))
    s.append(group("wing", wing, mirror="x"))
    # neck and big head
    s.append(rod("neck", [0, 0.66, -0.02], [0, 0.76, 0.24], 0.14, b, round=0.3))
    s += [cube("skull", [0, 0.82, 0.3], [0.38, 0.3, 0.3], b, round=0.55),
          cube("muzzle", [0, 0.8, 0.47], [0.27, 0.15, 0.22], b, round=0.3),
          cube("brow", [0.095, 0.915, 0.43], [0.2, 0.075, 0.12], b, rotate=[0, 0, 20], mirror="x", round=0.3),
          cube("jaw", [0, 0.625, 0.41], [0.27, 0.09, 0.31], b, rotate=[14, 0, 0], round=0.35),
          cube("hinge", [0, 0.69, 0.27], [0.31, 0.19, 0.17], b, round=0.4),
          cut("mouth", [0, 0.69, 0.53], [0.19, 0.11, 0.3], DK),
          rod("throat", [0, 0.71, 0.1], [0, 0.71, 0.5], 0.055, DK, mode="sub"),
          ball("socket", [0.105, 0.845, 0.45], 0.1, DK, mode="sub", mirror="x"),
          ball("eye", [0.098, 0.843, 0.415], 0.066, b, mirror="x"),
          ball("nostril", [0.06, 0.825, 0.58], 0.05, DK, mode="sub", mirror="x"),
          cut("bridge", [0, 0.88, 0.55], [0.03, 0.05, 0.1], DK),
          rod("fang", [0.085, 0.75, 0.545], [0.085, 0.645, 0.545], 0.026, b, mirror="x", round=0.5),
          lathe("horn", [0.155, 1.02, 0.2], [[0.065, -0.12], [0.048, 0.0], [0.0, 0.15]], hi, rotate=[-35, 0, -22], mirror="x")]
    s.append(cut("gutter", [0, 0.82, -0.15], [0.1, 0.1, 0.5], DK, rotate=[-18, 0, 0]))
    return {"layers": [layer("Stone", s, 0.9)]}


def sharp(shapes):
    for o in shapes:
        if "children" in o:
            o.setdefault("blend", 0)
            sharp(o["children"])
        else:
            o.setdefault("blend", 0)
            o.setdefault("round", 0.02)


if __name__ == "__main__":
    name = sys.argv[1]
    d = ROOT_M / {"grindstone": "props/workshop/grindstone", "quern": "props/workshop/quern", "gargoyle": "props/religious/gargoyle"}[name]
    spec = globals()[name]()
    for l in spec["layers"]:
        sharp(l["shapes"])
    (d / "candidates").mkdir(exist_ok=True)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0) + 1
    json.dump(spec, open(d / "candidates" / f"c{n:02d}.json", "w"), indent=1)
    print(d / "candidates" / f"c{n:02d}.json")
