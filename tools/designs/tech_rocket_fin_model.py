"""Classic futurism: display rocket, starburst lamp, globe post. python tools/designs/tech_rocket_fin_model.py [rocket lamp post]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "classic_futurism/props"
WH, WH2, WH3 = "#f6f4ee", "#ebe8df", "#fffdf8"
CH, CH2 = "#d5dbe2", "#e6ebf0"
TQ, CO, YL = "#27c4b8", "#ff7a5c", "#ffd23a"
GL, GL2 = "#fff3c4", "#bfeee8"


def r4(v): return [round(x, 4) for x in v]
def cube(n, at, size, c, **k): return _cube(n, r4(at), r4(size), c, **{"round": 0.02, "blend": 0, **k})
def rod(n, a, b, r, c, **k): return _rod(n, r4(a), r4(b), round(r, 4), c, **{"round": 0.02, "blend": 0, **k})
def cyl(n, y0, y1, r, c, x=0, z=0, **k): return rod(n, [x, y0, z], [x, y1, z], r, c, **k)
def group(n, kids, **k): return {"name": n, "at": k.pop("at", [0, 0, 0]), "blend": 0, **k, "children": kids}
def ball(n, at, d, c, **k): return {"name": n, "brush": "sphere", "at": r4(at), "size": d, "color": c, "blend": 0, **k}
def lathe(n, y0, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col, "blend": 0,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}
def pol(a, r): a = math.radians(a); return r * math.cos(a), -r * math.sin(a)  # matches rotate [0,a,0]


def rocket():
    Y0 = 0.7
    prof = [(0.3, 0), (0.45, 0.3), (0.5, 0.9), (0.45, 1.6), (0.3, 2.2), (0.0, 2.25)]
    def rb(h):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            if h0 <= h <= h1: return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    M = [lathe("body", Y0, prof, WH, round=0), cyl("nozzle", 0.5, 0.78, 0.26, CH, round=0.3),
         cyl("noz2", 0.5, 0.55, 0.32, CH2, round=0.3), cyl("collar", 0.85, 1.08, 0.46, CH2, round=0.3),
         cyl("plinth", 0, 0.12, 0.75, WH2, round=0.2), cyl("plinth2", 0.1, 0.26, 0.6, WH3, round=0.25)]
    A = [lathe("nose", Y0 + 2.15, [(0.31, 0), (0.2, 0.3), (0.08, 0.55), (0, 0.65)], CO, round=0),
         cyl("band1", 0.95 + Y0 + 0.0, 1.05 + Y0, rb(0.3) + 0.012, YL, round=0.3),
         cyl("band2", 1.62 + Y0, 1.76 + Y0, rb(1.69) + 0.012, CO, round=0.3),
         cyl("band3", 1.82 + Y0, 1.88 + Y0, rb(1.85) + 0.012, TQ, round=0.3),
         cyl("noz3", 0.7, 0.8, 0.255, YL, round=0.3)]
    G = []
    for i in range(6):
        a = 60 * i + 30
        r = rb(1.15)
        for s, (x0, x1, rad, lst, col) in enumerate(((r - 0.1, r + 0.05, 0.09, G, GL2), (r - 0.1, r + 0.03, 0.135, M, CH))):
            p0, p1 = pol(a, x0), pol(a, x1)
            lst.append(rod(f"ph{s}{i}", [p0[0], 1.35 + Y0 - 0.2 + 0.2 + 0.05, p0[1]], [p1[0], 1.4 + Y0 - 0.2 + 0.2 + 0.0, p1[1]], rad, col, round=0.2))
    for i in range(3):
        az = 90 + 120 * i
        fin = group(f"fin{i}", [cube("f", [0.4, 1.3, 0], [0.44, 1.1, 0.2], WH, rotate=[0, 0, 20], round=0.1),
                                cube("fe", [0.6, 1.3, 0], [0.08, 1.12, 0.26], CH, rotate=[0, 0, 20], round=0.1)], rotate=[0, az, 0])
        M.append(fin)
        A.append(group(f"fa{i}", [cube("p", [0.42, 1.2, 0], [0.24, 0.6, 0.22], CO, rotate=[0, 0, 20], round=0.05),
                                  cube("p2", [0.38, 1.7, 0], [0.2, 0.14, 0.23], TQ, rotate=[0, 0, 20], round=0.05)], rotate=[0, az, 0]))
        a = az + 60  # tripod leg
        x0, z0 = pol(a, 0.68); x1, z1 = pol(a, 0.38)
        M.append(rod(f"leg{i}", [x0, 0.2, z0], [x1, 1.0, z1], 0.07, WH, round=0.3))
        A.append(cyl(f"foot{i}", 0.12, 0.2, 0.11, TQ, x=x0, z=z0, round=0.3))
    return {"layers": [layer("Metal", M, 0.15), layer("Accent", A, 0.35), layer("Glass", G, 0.05)]}


def lamp():
    C = [cyl("base", 0, 0.12, 0.3, WH, round=0.25), cyl("base2", 0.1, 0.2, 0.24, WH3, round=0.25),
         cyl("groove", 0.06, 0.09, 0.31, TQ, mode="sub", round=0)]
    for i in range(6):
        x, z = pol(60 * i + 30, 0.3)
        C.append(cube(f"n{i}", [x, 0.12, z], [0.1, 0.07, 0.1], CO, mode="sub", rotate=[0, 60 * i + 30, 0], round=0))
    M = [lathe("stem", 0.2, [(0.1, 0), (0.095, 0.5), (0.07, 0.95)], CH, round=0),
         cyl("c1", 0.2, 0.3, 0.14, CH2, round=0.4), cyl("c2", 0.62, 0.68, 0.11, CH2, round=0.4),
         lathe("cup", 1.15, [(0.07, 0), (0.15, 0.1), (0.2, 0.17)], CH2, round=0)]
    A = [cyl("ya", 0.32, 0.4, 0.125, YL, round=0.3), cyl("yb", 0.7, 0.75, 0.1, CO, round=0.3)]
    G = [ball("globe", [0, 1.5, 0], 0.4, GL)]
    def spike(n, az, el, col):
        return group(n, [group(n + "t", [lathe(n + "c", 0.15, [(0.075, 0), (0.0, 0.2)], col, round=0)], rotate=[0, 0, -(90 - el)])],
                     at=[0, 1.5, 0], rotate=[0, az, 0])
    cols = (CO, YL, TQ)
    for i in range(6):
        A.append(spike(f"sh{i}", 60 * i, 0, cols[i % 3]))
        A.append(spike(f"se{i}", 60 * i + 30, 45, cols[(i + 1) % 3]))
    A.append(spike("top", 0, 90, YL))
    return {"layers": [layer("Concrete", C, 0.5), layer("Metal", M, 0.15), layer("Accent", A, 0.35), layer("Glass", G, 0.05)]}


def post():
    C = [lathe("base", 0, [(0.5, 0), (0.5, 0.15), (0.34, 0.3), (0.22, 0.9), (0.2, 1.1)], WH2, round=0),
         cyl("foot", 0, 0.1, 0.56, WH, round=0.2), cyl("gr", 0.05, 0.09, 0.57, TQ, mode="sub", round=0)]
    for i in range(8):
        x, z = pol(45 * i + 22.5, 0.5)
        C.append(cube(f"p{i}", [x, 0.2, z], [0.14, 0.16, 0.1], TQ, mode="sub", rotate=[0, 45 * i + 22.5, 0], round=0))
    M = [lathe("pole", 1.05, [(0.2, 0), (0.17, 0.8), (0.13, 1.45)], WH, round=0),
         cyl("c1", 1.05, 1.18, 0.24, CH, round=0.4), cyl("c2", 1.9, 1.98, 0.19, CH, round=0.4), cyl("c3", 2.42, 2.52, 0.17, CH2, round=0.4),
         lathe("cup", 2.5, [(0.13, 0), (0.18, 0.1), (0.24, 0.25)], CH2, round=0),
         cyl("ringO", 2.93, 3.01, 0.4, CH, round=0.3),
         cyl("ringI", 2.9, 3.04, 0.31, CH, mode="sub", round=0),
         lathe("cap", 3.3, [(0.2, 0), (0.15, 0.07), (0.07, 0.17), (0.0, 0.2)], CH2, round=0)]
    A = [cyl("ya", 1.2, 1.3, 0.205, YL, round=0.3), cyl("yb", 1.98, 2.06, 0.18, CO, round=0.3),
         cyl("yc", 2.2, 2.3, 0.15, TQ, round=0.3), ball("fin", [0, 3.55, 0], 0.01, YL, round=0) if False else cyl("tip", 3.47, 3.5, 0.06, YL, round=0.3)]
    G = [ball("globe", [0, 2.95, 0], 0.72, GL)]
    for i in range(4):  # spokes tying ring to the globe cap lugs
        x, z = pol(90 * i + 45, 0.4)
        M.append(cube(f"lug{i}", [x, 2.97, z], [0.08, 0.18, 0.08], CH, rotate=[0, 90 * i + 45, 0], round=0.2))
    return {"layers": [layer("Concrete", C, 0.5), layer("Metal", M, 0.15), layer("Accent", A, 0.35), layer("Glass", G, 0.05)]}


T = {"rocket": ("tech/tech_rocket_fin_model", rocket), "lamp": ("lighting/light_starburst_lamp", lamp), "post": ("lighting/light_globe_post", post)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name)
