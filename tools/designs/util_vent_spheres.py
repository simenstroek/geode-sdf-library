"""Classic futurism: vent sphere cluster, bubble chair, tulip table.
python tools/designs/util_vent_spheres.py util_vent_spheres furn_bubble_chair furn_tulip_table"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
ROOT = here.parents[2]
WH, WH2, CH, CH2 = "#f6f4ee", "#ebe8de", "#d9e2e8", "#aebcc6"
TQ, TQ2, CO, YL = "#27c4c0", "#1b9a98", "#ff6f5e", "#ffd23a"
R = lambda v: round(v, 4)


def cube(n, at, size, col, **k):
    k.setdefault("round", 0.01); k.setdefault("blend", 0)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, **k}


def cyl(n, at, r, h, col, axis="y", **k):
    k.setdefault("round", 0.01); k.setdefault("blend", 0)
    s = [2 * r, h, 2 * r] if axis == "y" else ([h, 2 * r, 2 * r] if axis == "x" else [2 * r, 2 * r, h])
    return {"name": n, "brush": "cylinder", "at": [R(v) for v in at], "axis": axis, "radius": R(r), "size": s and None, **k, "color": col} if False else \
        {"name": n, "brush": "cylinder", "from": ax(at, axis, -h / 2), "to": ax(at, axis, h / 2), "radius": R(r), "color": col, **k}


def ax(at, axis, d):
    p = list(at); p["xyz".index(axis)] += d
    return [R(v) for v in p]


def ball(n, at, d, col, **k):
    k.setdefault("round", 1); k.setdefault("blend", 0)
    return {"name": n, "brush": "sphere", "at": [R(v) for v in at], "size": [d, d, d], "color": col, **k}


def lathe(n, y0, pts, col, **k):
    return {"name": n, "brush": "lathe", "at": [0, y0, 0], "profile": [[r, R(y - y0)] for r, y in pts], "color": col, "blend": 0, **k}


def ring(n, at, ro, ri, h, col, **k):
    return {"name": n, "at": [R(v) for v in at], "blend": 0, "children": [
        cyl(n + "o", [0, 0, 0], ro, h, col, **k), cyl(n + "i", [0, 0, 0], ri, h + 0.02, col, mode="sub", round=0)]}


def mod(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def vents():
    M, P, A = [], [], []
    # stepped ribbed base
    M.append(cyl("plinth", [0, 0.05, 0], 1.0, 0.1, CH))
    M.append(cyl("base", [0, 0.2, 0], 0.9, 0.2, CH2, round=0.02))
    M.append(cyl("cap", [0, 0.31, 0], 0.95, 0.04, CH))
    for i in range(16):
        a = 2 * math.pi * i / 16
        M.append(cube(f"rib{i}", [0.9 * math.cos(a), 0.2, 0.9 * math.sin(a)], [0.1, 0.14, 0.07], TQ2, mode="sub", rotate=[0, R(-math.degrees(a)), 0], round=0))
    A.append(ring("band", [0, 0.2, 0], 0.915, 0.86, 0.03, YL, round=0.005))
    S = [("a", -0.42, 0.0, 1.0, 1.1, WH, TQ, CO), ("b", 0.5, 0.12, 1.45, 0.9, WH, CO, TQ), ("c", 0.02, -0.38, 1.95, 0.78, WH, YL, CO)]
    for nm, x, z, y, d, col, acc, cut in S:
        r = d / 2
        M.append(cyl("stem" + nm, [x, (0.33 + y) / 2, z], 0.1 + 0.02 * d, y - 0.33, CH2, round=0.01))
        M.append(cyl("col" + nm, [x, y - r + 0.03, z], 0.17, 0.08, CH, round=0.01))
        M.append(cyl("flg" + nm, [x, 0.37, z], 0.2, 0.08, CH))
        P.append(ball("sph" + nm, [x, y, z], d, col))
        A.append(ring("eq" + nm, [x, y, z], r + 0.02, r - 0.12, 0.07, acc, round=0.005))
        A.append(cyl("top" + nm, [x, y + r - 0.02, z], 0.15, 0.06, acc, round=0.008))
        # louvre slots, four sides, flat-bottomed cuts of unequal count
        for k in range(5):
            dy = (k - 2) * 0.09 * d / 0.9 + 0.17 * d / 0.9 * 0
            w = 2 * math.sqrt(max(r * r - dy * dy, 0.0)) * 0.5
            if k in (0, 4) and nm == "c": continue
            for ang, (sx, sz) in ((0, (0, 1)), (180, (0, -1)), (90, (1, 0)), (270, (-1, 0))):
                if ang in (90, 270) and k in (1, 3): continue
                cz = r * math.sqrt(max(1 - (dy / r) ** 2, 0)) - 0.04
                P.append(cube(f"sl{nm}{k}{ang}", [x + sx * cz, y + dy + 0.14 * d, z + sz * cz][:1] + [y + dy - 0.1 * d + 0.02, z + sz * cz], [w, 0.035, 0.12], cut, mode="sub", round=0, rotate=[0, ang - 0 if ang in (90, 270) else 0, 0]))
    return mod([("Metal", 0.2, 0.9, M), ("Plastic", 0.25, 0, P), ("Accent", 0.4, 0, A)])


def chair():
    P, M, A = [], [], []
    cy = 0.66
    P.append(ball("shell", [0, cy, 0], 1.15, WH))
    P.append(ball("cav", [0, cy + 0.1, 0.12], 0.85, WH2, mode="sub", round=1))
    P.append(cube("open", [0, 1.12, 0.3], [1.4, 0.68, 1.0], WH2, mode="sub", round=0))
    P.append(cube("lip", [0, 0.8, 0.0], [0.01, 0.01, 0.01], WH, mode="sub", round=0))
    for sx in (-1, 1):                          # side hubs
        M.append(cyl(f"hub{sx}", [0.585 * sx, cy - 0.02, 0.0], 0.14, 0.05, CH, axis="x"))
        A.append(cyl(f"hubc{sx}", [0.6 * sx, cy - 0.02, 0.0], 0.08, 0.05, YL, axis="x", round=0.005))
    A.append(ring("belt", [0, cy - 0.02, 0], 0.6, 0.54, 0.06, TQ, round=0.005))
    # chrome ring base, stepped
    M.append(ring("base1", [0, 0.06, 0], 0.5, 0.3, 0.12, CH, round=0.015))
    M.append(ring("base2", [0, 0.14, 0], 0.4, 0.32, 0.04, CH2, round=0.01))
    M.append(cyl("core", [0, 0.1, 0], 0.34, 0.2, CH2))
    A.append(cube("seat", [0, 0.47, 0.1], [0.62, 0.2, 0.5], CO, round=0.07))
    A.append(cube("back", [0, 0.72, -0.17], [0.6, 0.42, 0.16], CO, round=0.07, rotate=[-12, 0, 0]))
    A.append(ring("rimb", [0, 0.775, 0.12], 0.5, 0.455, 0.03, YL, round=0.005))
    return mod([("Plastic", 0.2, 0, P), ("Metal", 0.2, 0.9, M), ("Accent", 0.5, 0, A)])


def tulip():
    P, M = [], []
    M.append(cyl("foot", [0, 0.02, 0], 0.47, 0.04, CH))
    M.append(cyl("foot2", [0, 0.055, 0], 0.4, 0.03, CH2))
    P.append(lathe("ped", 0.34, [(0.0, 0.0), (0.36, 0.0), (0.34, 0.05), (0.2, 0.13), (0.12, 0.28), (0.1, 0.4), (0.15, 0.55), (0.3, 0.66), (0.0, 0.66)][:-1] if False else
                   [(0.36, 0.07), (0.34, 0.12), (0.2, 0.2), (0.12, 0.35), (0.1, 0.46), (0.15, 0.6), (0.3, 0.69)], WH, round=0))
    M.append(cyl("collar", [0, 0.665, 0], 0.33, 0.05, CH))
    P.append(cyl("top", [0, 0.715, 0], 0.6, 0.07, WH, round=0.02))
    M.append(ring("edge", [0, 0.715, 0], 0.612, 0.55, 0.065, CH, round=0.01))
    P.append(cyl("inlay", [0, 0.752, 0], 0.38, 0.02, TQ, round=0.004))
    P.append(cyl("inlay2", [0, 0.762, 0], 0.18, 0.02, YL, round=0.004))
    return mod([("Plastic", 0.15, 0, P), ("Metal", 0.2, 0.9, M)])


T = {"util_vent_spheres": ("architecture/utilities", vents), "furn_bubble_chair": ("props/furniture", chair), "furn_tulip_table": ("props/furniture", tulip)}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        cat, f = T[name]
        d = ROOT / "classic_futurism" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(f(), open(d / nxt, "w"))
        print(name, nxt)
