"""Japanese furniture: chabudai, writing desk, kyosoku.  python tools/designs/table_chabudai.py [id ...]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from hand_batch4 import cube, rod, ball, layer
from render import ROOT

W1, W2, W3 = "#6e4528", "#8a5a34", "#4b2d18"      # wood, light, dark
INK, LAC, RED, CRM, GLD = "#2a2a2c", "#a31c1c", "#8c1f26", "#d9c9a3", "#c9a24a"


def grp(n, kids, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}


def sharp(o):
    o = dict(o)
    o.setdefault("blend", 0)
    if "children" in o:
        o["children"] = [sharp(c) for c in o["children"]]
    return o


def box(n, x0, x1, y0, y1, z0, z1, c=W1, **k):
    return cube(n, [round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), round((z0 + z1) / 2, 4)],
                [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)], c, round=k.pop("round", 0.004), **k)


def chabudai():
    w = [rod("top", [0, 0.305, 0], [0, 0.345, 0], 0.45, W2, round=0.006),
         rod("lip", [0, 0.34, 0], [0, 0.362, 0], 0.45, W1, round=0.004),
         rod("lipcut", [0, 0.345, 0], [0, 0.4, 0], 0.425, W1, mode="sub", round=0),
         rod("groove", [0, 0.352, 0], [0, 0.4, 0], 0.405, W3, mode="sub", round=0),
         rod("inlay", [0, 0.3, 0], [0, 0.4, 0], 0.39, W2, mode="sub", round=0),
         rod("inlay_f", [0, 0.3, 0], [0, 0.346, 0], 0.385, W2, round=0.002),
         rod("under", [0, 0.28, 0], [0, 0.306, 0], 0.4, W3, round=0.004),
         rod("apron", [0, 0.255, 0], [0, 0.285, 0], 0.37, W1, round=0.004),
         rod("apron_cut", [0, 0.2, 0], [0, 0.3, 0], 0.352, W1, mode="sub", round=0)]
    for i in range(8):  # carved notches round the rim
        a = math.radians(i * 45 + 22.5)
        w.append(cube(f"nick{i}", [round(0.452 * math.cos(a), 4), 0.352, round(0.452 * math.sin(a), 4)], [0.05, 0.016, 0.014], W3,
                      rotate=[0, round(-math.degrees(a), 2), 0], mode="sub", round=0))
    pts = []
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        P = lambda r, y: [round(r * c, 4), y, round(r * s, 4)]
        k = f"leg{i}"
        # curved leg: upper bulge, ankle, outward-turned foot
        w += [rod(k + "a", P(0.30, 0.27), P(0.335, 0.17), 0.026, W1, round=0.01),
              rod(k + "b", P(0.335, 0.17), P(0.355, 0.075), 0.02, W1, round=0.01),
              rod(k + "c", P(0.355, 0.075), P(0.385, 0.028), 0.024, W1, round=0.01),
              ball(k + "knee", P(0.31, 0.255), [0.07, 0.06, 0.07], W2),
              rod(k + "foot", P(0.36, 0.014), P(0.41, 0.014), 0.026, W3, round=0.01),
              rod(k + "ring", P(0.352, 0.1), P(0.358, 0.085), 0.027, W3, round=0.01)]
        pts.append((0.347, c, s))
    # cross braces between adjacent legs
    for i in range(4):
        a0, a1 = math.radians(45 + 90 * i), math.radians(135 + 90 * i)
        p = lambda a: [round(0.348 * math.cos(a), 4), 0.12, round(0.348 * math.sin(a), 4)]
        w.append(rod(f"brace{i}", p(a0), p(a1), 0.011, W2, round=0.005))
        mid = [round(0.5 * (p(a0)[0] + p(a1)[0]), 4), 0.12, round(0.5 * (p(a0)[2] + p(a1)[2]), 4)]
        w.append(ball(f"boss{i}", mid, [0.034, 0.034, 0.034], W3))
    return [layer("Wood", [sharp(o) for o in w], 0.7)]


def desk_writing():
    X = 0.5
    w = [box("top", -X, X, 0.31, 0.345, -0.25, 0.25, W2, round=0.004),
         box("endL", -X, -X + 0.04, 0.34, 0.385, -0.25, 0.25, W1, round=0.008),
         box("endR", X - 0.04, X, 0.34, 0.385, -0.25, 0.25, W1, round=0.008),
         box("edge", -X + 0.04, X - 0.04, 0.345, 0.352, 0.236, 0.25, W1),
         box("inlay", -0.4, 0.4, 0.344, 0.348, -0.19, 0.19, W3, mode="sub", round=0),
         box("under", -0.46, 0.46, 0.29, 0.312, -0.23, 0.23, W3, round=0.004)]
    for sx in (-1, 1):
        k = "R" if sx > 0 else "L"
        x0, x1 = (0.34, 0.385) if sx > 0 else (-0.385, -0.34)
        leg = [box("slab", x0, x1, 0.0, 0.31, -0.22, 0.22, W1, round=0.004),
               box("win", x0 - 0.02, x1 + 0.02, 0.07, 0.24, -0.13, 0.13, W1, mode="sub", round=0.02),
               box("win2", x0 - 0.02, x1 + 0.02, 0.05, 0.075, -0.17, 0.17, W1, mode="sub", round=0),
               box("hr_lo", x0 - 0.008, x1 + 0.008, 0.0, 0.024, -0.24, 0.24, W3, round=0.006),
               box("rail", x0 - 0.01, x1 + 0.01, 0.255, 0.29, -0.2, 0.2, W3, round=0.005)]
        for z in (-0.13, 0.13):
            leg.append(rod(f"corner{z}", [x0 - 0.002, 0.155, z], [x1 + 0.002, 0.155, z], 0.0145, W3, round=0, mode="sub"))
        for z in (-0.2, 0.2):
            leg.append(box(f"cleat{z}", x0 - 0.006, x1 + 0.006, 0.026, 0.25, z - 0.012, z + 0.012, W2, round=0.005))
        w.append(grp("leg" + k, leg))
    # drawer
    w += [box("drawer", -0.3, 0.3, 0.225, 0.29, -0.2, 0.235, W2, round=0.004),
          box("panel", -0.285, 0.285, 0.234, 0.282, 0.228, 0.24, W1, round=0.004),
          box("grain", -0.26, 0.26, 0.256, 0.26, 0.236, 0.243, W3, mode="sub", round=0),
          rod("pull", [0, 0.258, 0.236], [0, 0.258, 0.262], 0.016, GLD, round=0.003),
          rod("pull_c", [0, 0.258, 0.255], [0, 0.258, 0.268], 0.022, GLD, round=0.003),
          rod("pull_h", [0, 0.258, 0.236], [0, 0.258, 0.27], 0.007, W3, mode="sub", round=0),
          box("rail_f", -0.34, 0.34, 0.205, 0.225, 0.19, 0.23, W3, round=0.004),
          box("rail_b", -0.34, 0.34, 0.2, 0.29, -0.21, -0.19, W3, round=0.004),
          box("rail_m", -0.34, 0.34, 0.06, 0.085, -0.04, 0.04, W3, round=0.004)]
    w += [box("brush_box", 0.22, 0.46, 0.352, 0.395, -0.16, -0.095, W3, round=0.006),
          box("lid_line", 0.21, 0.47, 0.37, 0.373, -0.18, -0.07, W1, mode="sub", round=0),
          box("lid_knob", 0.325, 0.355, 0.393, 0.405, -0.14, -0.115, W2, round=0.006)]
    stone = [box("ink", -0.4, -0.2, 0.352, 0.378, -0.17, -0.06, INK, round=0.006),
             box("well", -0.375, -0.28, 0.372, 0.4, -0.145, -0.085, INK, mode="sub", round=0.02),
             box("slope", -0.36, -0.28, 0.368, 0.38, -0.12, -0.11, INK, mode="sub", rotate=[0, 0, 20], round=0),
             box("bevel", -0.41, -0.19, 0.376, 0.38, -0.18, -0.05, INK, mode="sub", round=0),
             rod("rim", [-0.31, 0.37, -0.115], [-0.31, 0.378, -0.115], 0.056, INK, mode="sub", round=0),
             rod("water", [-0.25, 0.372, -0.115], [-0.25, 0.382, -0.115], 0.009, INK, mode="sub", round=0)]
    return [layer("Wood", [sharp(o) for o in w], 0.7), layer("Stone", [sharp(o) for o in stone], 0.4)]


def armrest_kyosoku():
    top, R = 0.30, 0.8
    cyl = lambda n, r: rod(n, [0, top - R, -0.2], [0, top - R, 0.2], r, W1, mode="intersect", round=0)
    arm = [box("board", -0.25, 0.25, top - 0.065, top + 0.01, -0.075, 0.075, W1, round=0.004), cyl("arc", R),
           box("rabbet", -0.2, 0.2, top - 0.075, top - 0.05, -0.05, 0.05, W3, mode="sub", round=0),
           box("edge_f", -0.3, 0.3, top - 0.03, top - 0.026, 0.072, 0.08, W3, mode="sub", round=0),
           box("edge_b", -0.3, 0.3, top - 0.03, top - 0.026, -0.08, -0.072, W3, mode="sub", round=0)]
    w = [grp("board", arm), box("stretcher", -0.23, 0.23, 0.085, 0.125, -0.012, 0.012, W2, round=0.004)]
    for sx in (-1, 1):
        k = "R" if sx > 0 else "L"
        rot = [0, 0, sx * 12]
        leg = [{"name": "slab", "brush": "cube", "at": [sx * 0.215, 0.13, 0], "size": [0.03, 0.25, 0.12], "color": W1, "round": 0.004, "rotate": rot},
               {"name": "window", "brush": "cube", "at": [sx * 0.222, 0.15, 0], "size": [0.1, 0.07, 0.05], "color": W1, "mode": "sub", "round": 0.02, "rotate": rot},
               {"name": "notch", "brush": "cube", "at": [sx * 0.195, 0.235, 0], "size": [0.1, 0.02, 0.05], "color": W1, "mode": "sub", "round": 0.008, "rotate": rot},
               box("foot", sx * 0.24 - 0.05, sx * 0.24 + 0.05, 0.0, 0.026, -0.085, 0.085, W3, round=0.008),
               box("foot_cap", sx * 0.24 - 0.035, sx * 0.24 + 0.035, 0.024, 0.036, -0.06, 0.06, W2, round=0.004),
               box("cleat", sx * 0.2 - 0.03, sx * 0.2 + 0.03, top - 0.095, top - 0.065, -0.05, 0.05, W3, round=0.005)]
        w.append(grp("leg" + k, leg))
    pad = [box("pad", -0.2, 0.2, top - 0.03, top + 0.02, -0.032, 0.032, LAC, round=0.004), cyl("padarc", R + 0.014)]
    pad[1]["color"] = LAC
    band = [grp("padband", pad)]
    for x in (-0.15, 0, 0.15):
        band.append(box(f"cord{x}", x - 0.005, x + 0.005, top + 0.0, top + 0.022, -0.036, 0.036, GLD, round=0.002))
    return [layer("Wood", [sharp(o) for o in w], 0.7), layer("Accent", [sharp(o) for o in band], 0.9)]


DIRS = {"table_chabudai": chabudai, "desk_writing": desk_writing, "armrest_kyosoku": armrest_kyosoku}
if __name__ == "__main__":
    for n in (sys.argv[1:] or DIRS):
        d = ROOT / "japanese/props/furniture" / n / "candidates"
        json.dump({"layers": DIRS[n]()}, open(d / "c01.json", "w"), indent=1)
