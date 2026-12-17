"""Classic futurism: atomic finial, rocket pad, monorail pier. python tools/designs/roof_atomic_finial.py [finial pad pier]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "classic_futurism/architecture"
WH, WH2, WH3 = "#f6f4ee", "#ebe8df", "#fffdf8"
CH, CH2 = "#d5dbe2", "#e6ebf0"
TQ, CO, YL = "#27c4b8", "#ff7a5c", "#ffd23a"


def r4(v): return [round(x, 4) for x in v]
def cube(n, at, size, c, **k): return _cube(n, r4(at), r4(size), c, **{"round": 0.02, "blend": 0, **k})
def rod(n, a, b, r, c, **k): return _rod(n, r4(a), r4(b), round(r, 4), c, **{"round": 0.02, "blend": 0, **k})
def cyl(n, y0, y1, r, c, x=0, z=0, **k): return rod(n, [x, y0, z], [x, y1, z], r, c, **k)
def group(n, kids, **k): return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}
def lathe(n, y0, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col, "blend": 0,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def ring(n, R, w, h, col, tilt, az, mode="add"):
    """Solid orbit ring: rounded cylinder minus a smaller one, tilted then turned about Y."""
    inner = group(n + "t", [cyl(n + "o", -h / 2, h / 2, R, col, round=0.9),
                            cyl(n + "i", -h, h, R - w, col, mode="sub", round=0)], rotate=[tilt, 0, 0])
    return inner, az


def finial():
    C = [cyl("foot", 0, 0.25, 0.9, WH2, round=0.2), cyl("step2", 0.22, 0.46, 0.74, WH, round=0.25),
         cyl("step3", 0.43, 0.68, 0.58, WH3, round=0.25),
         cyl("groove", 0.18, 0.22, 0.9, TQ, mode="sub", round=0), cyl("groovefix", 0.1, 0.2, 0.85, WH2, round=0),
         cyl("rimcut", 0.455, 0.48, 0.76, CO, mode="sub", round=0), cyl("rimfix", 0.4, 0.46, 0.7, WH, round=0)]
    for i in range(8):  # sunk panels round the foot
        a = math.radians(45 * i + 22.5)
        C.append(cube(f"pan{i}", [0.9 * math.cos(a), 0.12, 0.9 * math.sin(a)], [0.3, 0.12, 0.22], TQ, mode="sub", rotate=[0, round(-45 * i - 22.5, 2), 0], round=0))
    M = [lathe("mast", 0.6, [(0.5, 0.0), (0.4, 0.15), (0.3, 0.7), (0.2, 1.3), (0.17, 1.75)], CH, round=0),
         cyl("collar", 0.62, 0.84, 0.52, CH2, round=0.5), cyl("collar2", 1.2, 1.32, 0.34, CH2, round=0.5),
         cyl("collar3", 2.1, 2.3, 0.3, CH2, round=0.5),
         {"name": "ball", "brush": "sphere", "at": [0, 2.95, 0], "size": 0.9, "color": CH, "blend": 0}]
    A = [cyl("band", 1.55, 1.7, 0.26, YL, round=0.5), cyl("neck", 2.3, 2.5, 0.3, CO, round=0.4),
         lathe("spire", 3.3, [(0.2, 0.0), (0.16, 0.2), (0.09, 0.6), (0.0, 0.95)], YL)]
    rings = [("r1", 0, CH), ("r2", 60, TQ), ("r3", 120, CO)]
    for n, az, col in rings:
        inner, _ = ring(n, 0.88, 0.17, 0.22, col, 62, az)
        inner["children"].append({**cube(n + "e", [0.79, 0, 0], [0.3, 0.3, 0.3], YL, round=0), "brush": "sphere", "size": 0.3}) if col != CH else None
        g = group(n, [inner], at=[0, 2.95, 0], rotate=[0, az, 0])
        (M if col == CH else A).append(g)
    return {"layers": [layer("Concrete", C, 0.5), layer("Metal", M, 0.15), layer("Accent", A, 0.35)]}


def pad():
    H = 3.0
    C = [cube("foot", [0, 0.07, 0], [5.3, 0.14, 5.3], WH2, round=0.03),
         cube("slab", [0, 0.32, 0], [5.6, 0.36, 5.6], WH, round=0.1),
         cube("lip", [0, 0.455, 0], [5.4, 0.08, 5.4], WH3, round=0.03),
         cube("sidex", [0, 0.3, 0], [5.7, 0.06, 5.4], CO, mode="sub", round=0),
         cube("sidez", [0, 0.3, 0], [5.4, 0.06, 5.7], CO, mode="sub", round=0),
         cube("footx", [0, 0.07, 0], [5.4, 0.05, 4.8], TQ, mode="sub", round=0),
         cube("footz", [0, 0.07, 0], [4.8, 0.05, 5.4], TQ, mode="sub", round=0),
         cyl("ringA", 0.42, 0.6, 2.5, TQ, mode="sub", round=0), cyl("isleA", 0.3, 0.5, 2.2, WH, round=0.02),
         cyl("ringB", 0.43, 0.6, 1.75, CO, mode="sub", round=0), cyl("isleB", 0.3, 0.5, 1.5, WH3, round=0.02),
         {"name": "star", "brush": "polygon", "points": 5, "star": 0.55, "at": [0, 0.5, 0], "size": [2.7, 0.2, 2.7],
          "color": YL, "mode": "sub", "blend": 0, "round": 0, "rotate": [0, 18, 0]}]
    for i in range(5):  # sunk yellow stripes, dashed on all four edges
        x = -2.4 + 1.2 * i
        for n, at, s in (("sa", [x, 0.5, 2.5], [0.8, 0.2, 0.22]), ("sb", [x, 0.5, -2.5], [0.8, 0.2, 0.22]),
                         ("sc", [2.5, 0.5, x], [0.22, 0.2, 0.8]), ("sd", [-2.5, 0.5, x], [0.22, 0.2, 0.8])):
            C.append(cube(f"{n}{i}", at, s, YL, mode="sub", round=0.02))
    M, A = [], []
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        M.append(cyl(f"bolt{i}", 0.46, 0.58, 0.24, CH, x=sx * 2.5, z=sz * 2.5, round=0.5))
        A.append(cyl(f"cap{i}", 0.56, 0.62, 0.12, CO, x=sx * 2.5, z=sz * 2.5, round=0.5))
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        M.append(cyl(f"lamp{i}", 0.4, 0.55, 0.16, CH2, x=1.95 * math.cos(a), z=1.95 * math.sin(a), round=0.5))
        A.append(cyl(f"lens{i}", 0.5, 0.57, 0.09, YL, x=1.95 * math.cos(a), z=1.95 * math.sin(a), round=0.5))
    A.append(cyl("hub", 0.45, 0.56, 0.2, TQ, round=0.5))
    return {"layers": [layer("Concrete", C, 0.55), layer("Metal", M, 0.15), layer("Accent", A, 0.35)]}


def pier():
    C = [cube("foot", [0, 0.2, 0], [2.0, 0.4, 1.0], WH2, round=0.05),
         cube("step", [0, 0.5, 0], [1.7, 0.3, 0.88], WH, round=0.05),
         cube("col", [0, 2.4, 0], [1.4, 3.8, 0.84], WH, round=0.06, cone=0.35),
         cube("shoulder", [0, 4.1, 0], [1.1, 0.5, 0.8], WH3, round=0.08)]
    for s in (1, -1):
        C.append(cube(f"arm{s}", [s * 0.52, 4.75, 0], [0.62, 1.9, 0.8], WH3, rotate=[0, 0, -s * 28], round=0.08))
        C.append(cube(f"sidep{s}", [s * 0.62, 2.0, 0], [0.16, 1.6, 0.4], YL, mode="sub", round=0))
    C += [cube("beam", [0, 5.65, 0], [2.0, 0.7, 0.8], WH, round=0.07),
          cube("stripe", [0, 5.65, 0], [2.1, 0.12, 0.7], TQ, mode="sub", round=0),
          cube("stripez", [0, 5.65, 0], [1.9, 0.12, 0.9], TQ, mode="sub", round=0),
          cube("under", [0, 5.28, 0], [1.2, 0.1, 0.5], CO, mode="sub", round=0)]
    for z in (0.5, -0.5):
        C.append(cube(f"fpan{z}", [0, 1.9, z * 0.72], [0.7, 1.6, 0.16], CO, mode="sub", round=0))
    for i, x in enumerate((-0.75, 0.75)):
        C.append(cube(f"fslot{i}", [x, 0.2, 0.5], [0.4, 0.14, 0.1], TQ, mode="sub", round=0))
        C.append(cube(f"fslotb{i}", [x, 0.2, -0.5], [0.4, 0.14, 0.1], TQ, mode="sub", round=0))
    M = [cube("collar1", [0, 1.1, 0], [1.2, 0.22, 0.98 - 0.1], CH, round=0.5), cube("collar2", [0, 3.5, 0], [1.0, 0.22, 0.9], CH, round=0.5),
         cube("collar3", [0, 3.9, 0], [1.2, 0.2, 0.92], CH2, round=0.5)]
    A = [cube("bandy", [0, 3.7, 0], [1.14, 0.1, 0.86], YL, round=0.3)]
    for s in (1, -1):
        A.append(cube(f"bump{s}", [s * 1.0, 5.65, 0], [0.12, 0.6, 0.7], CO, round=0.4))
        M.append(cube(f"cap{s}", [s * 1.0, 5.65, 0], [0.04, 0.4, 0.5], CH, round=0.2))
    return {"layers": [layer("Concrete", C, 0.55), layer("Metal", M, 0.15), layer("Accent", A, 0.35)]}


T = {"finial": ("roofs/roof_atomic_finial", finial), "pad": ("street/street_rocket_pad", pad), "pier": ("street/street_monorail_pier", pier)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name)
