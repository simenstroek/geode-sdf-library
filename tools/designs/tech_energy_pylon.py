"""Space opera tech: energy pylon, comms array, nav beacon.  python tools/designs/tech_energy_pylon.py [id ...]"""
import json, pathlib, sys, math, subprocess
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT

BASE = ROOT / "space_opera/props/tech"
PEARL, CHROME, BRASS, BLUE, RED, GLOW, GLASS = "#f6f4ec", "#c8d1d9", "#c9a24a", "#2f6fd0", "#b3202e", "#aeeeff", "#bfe8f0"
DARK = "#7e8a96"


def c(n, at, size, col, **k):
    return {"name": n, "brush": "cube", "at": at, "size": size, "color": col, "round": k.pop("round", 0.06), "blend": 0, **k}


def cyl(n, x, z, y0, y1, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [x, y0, z], "to": [x, y1, z], "radius": r, "color": col, "round": k.pop("round", 0.04), "blend": 0, **k}


def ball(n, at, d, col, **k):
    return {"name": n, "brush": "sphere", "at": at, "size": [d, d, d] if not isinstance(d, list) else d, "color": col, "round": 0, "blend": 0, **k}


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, "round": 0, "blend": 0, **k}


def poly(n, at, size, pts, col, **k):
    return {"name": n, "brush": "polygon", "at": at, "size": size, "points": pts, "color": col, "round": k.pop("round", 0.03), "blend": 0, **k}


def spec(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def ring_pts(r, n, off=0):
    return [(r * math.cos(math.radians(off + 360 * i / n)), r * math.sin(math.radians(off + 360 * i / n)), -(off + 360 * i / n)) for i in range(n)]


# ---------------------------------------------------------------- pylon
def pylon():
    P, C, B, A, G, GL = [], [], [], [], [], []
    P += [c("plinth1", [0, 0.14, 0], [1.0, 0.28, 1.0], PEARL), c("plinth2", [0, 0.36, 0], [0.8, 0.16, 0.8], PEARL),
          cyl("base", 0, 0, 0.44, 0.62, 0.36, PEARL, round=0.08)]
    for sx in (-1, 1):
        for sz in (-1, 1):                               # corner buttresses
            P.append(c(f"but{sx}{sz}", [0.36 * sx, 0.5, 0.36 * sz], [0.22, 0.44, 0.22], PEARL, round=0.1))
    # plinth panel recesses on all four faces
    for i, (x, z, sx, sz) in enumerate([(0, 0.5, 0.5, 0.1), (0, -0.5, 0.5, 0.1), (0.5, 0, 0.1, 0.5), (-0.5, 0, 0.1, 0.5)]):
        P.append(c(f"pan{i}", [x, 0.14, z], [sx, 0.12, sz], PEARL, mode="sub", round=0.02))
        A.append(c(f"strip{i}", [x * 0.965, 0.14, z * 0.965], [sx * 0.8 if sx > 0.2 else 0.04, 0.05, sz * 0.8 if sz > 0.2 else 0.04], BLUE, round=0.02))
    # fluted shaft, hollow core with slots
    P += [cyl("shaft", 0, 0, 0.62, 3.4, 0.27, PEARL, round=0.02),
          cyl("hole", 0, 0, 0.9, 3.15, 0.15, PEARL, mode="sub", round=0)]
    for k, (x, z, a) in enumerate(ring_pts(0.27, 12)):
        P.append(c(f"fl{k}", [x, 2.0, z], [0.07, 2.4, 0.06], PEARL, mode="sub", rotate=[0, a, 0], round=0))
    for k, (x, z, a) in enumerate(ring_pts(0.27, 4, 0)):
        P.append(c(f"slot{k}", [x * 0.85, 2.0, z * 0.85], [0.12, 1.9, 0.14], PEARL, mode="sub", rotate=[0, a, 0], round=0))
    GL += [cyl("core", 0, 0, 0.95, 3.1, 0.12, GLOW, round=0)]
    # collars
    for i, y in enumerate((0.7, 1.6, 2.5, 3.35)):
        C.append(cyl(f"col{i}", 0, 0, y - 0.07, y + 0.07, 0.36, CHROME, round=0.15))
        B.append(cyl(f"brs{i}", 0, 0, y + 0.07, y + 0.1, 0.33, BRASS, round=0))
    # crown ring + dome
    C += [cyl("crown", 0, 0, 3.42, 3.6, 0.44, CHROME, round=0.1), cyl("crownhole", 0, 0, 3.5, 3.7, 0.32, CHROME, mode="sub", round=0)]
    for sx in (-1, 1):
        C.append(c(f"lug{sx}", [0.46 * sx, 3.52, 0], [0.12, 0.2, 0.2], CHROME))
    P += [cyl("neck", 0, 0, 3.3, 3.55, 0.2, PEARL, round=0)]
    GL += [ball("orb", [0, 3.72, 0], 0.46, GLOW)]
    P += [lathe("spire", [0, 4.0, 0], [[0.0, -0.3], [0.1, -0.28], [0.16, -0.1], [0.12, 0.1], [0.06, 0.28], [0.0, 0.5]], PEARL)]
    B += [cyl("finring", 0, 0, 3.9, 3.95, 0.17, BRASS, round=0)]
    return spec([("Pearl", 0.5, 0, P), ("Chrome", 0.15, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.4, 0, A), ("Glow", 0.2, 0, GL)])


# ---------------------------------------------------------------- comms array
def comms():
    P, C, B, A, G, GL = [], [], [], [], [], []
    P += [c("plinth1", [0, 0.17, 0], [1.4, 0.34, 1.1], PEARL), c("plinth2", [0, 0.44, 0], [1.1, 0.2, 0.8], PEARL),
          c("plsl1", [0, 0.17, 0.56], [0.7, 0.14, 0.04], PEARL, mode="sub", round=0), c("plsl2", [0, 0.17, -0.56], [0.7, 0.14, 0.04], PEARL, mode="sub", round=0),
          c("plsl3", [0.71, 0.17, 0], [0.04, 0.14, 0.5], PEARL, mode="sub", round=0), c("plsl4", [-0.71, 0.17, 0], [0.04, 0.14, 0.5], PEARL, mode="sub", round=0)]
    A += [c("pls1", [0, 0.17, 0.547], [0.62, 0.08, 0.02], BLUE, round=0), c("pls2", [0, 0.17, -0.547], [0.62, 0.08, 0.02], BLUE, round=0),
          c("pls3", [0.697, 0.17, 0], [0.02, 0.08, 0.42], BLUE, round=0), c("pls4", [-0.697, 0.17, 0], [0.02, 0.08, 0.42], BLUE, round=0)]
    C += [cyl("mast", 0, 0, 0.5, 2.9, 0.13, CHROME, round=0.02)]
    for i, y in enumerate((0.65, 1.55, 2.45)):
        C.append(cyl(f"mcol{i}", 0, 0, y, y + 0.1, 0.19, CHROME, round=0.2))
    # relay housings left/right/back
    for s in (-1, 1):
        P += [c(f"rel{s}", [0.46 * s, 0.82, 0.05], [0.44, 0.52, 0.5], PEARL, round=0.1),
              c(f"relv{s}", [0.46 * s, 0.82, 0.31], [0.3, 0.3, 0.06], PEARL, mode="sub", round=0),
              c(f"relb{s}", [0.46 * s, 0.82, -0.2], [0.3, 0.3, 0.06], PEARL, mode="sub", round=0)]
        for j in range(3):
            P.append(c(f"relg{s}{j}", [0.46 * s, 0.82 + 0.06 * (j - 1) * 1.6, 0.31], [0.32, 0.03, 0.08], PEARL, mode="sub", round=0, blend=0) if False else c(f"rg{s}{j}", [0.46 * s + 0.23 * s, 0.82 + 0.13 * (j - 1), 0.05], [0.06, 0.05, 0.3], PEARL, mode="sub", round=0))
        GL += [c(f"vent{s}", [0.46 * s, 0.82, 0.285], [0.24, 0.22, 0.03], GLOW, round=0)]
        B += [c(f"rtrim{s}", [0.46 * s, 1.1, 0.05], [0.46, 0.04, 0.52], BRASS, round=0.3)]
        C += [c(f"cap{s}", [0.46 * s, 1.14 + 0.03, 0.05], [0.3, 0.06, 0.34], CHROME, round=0.2)]
    P += [c("relback", [0, 0.9, -0.3], [0.5, 0.5, 0.36], PEARL, round=0.1), c("relbs", [0, 0.9, -0.485], [0.34, 0.3, 0.06], PEARL, mode="sub", round=0)]
    GL += [c("relbv", [0, 0.9, -0.468], [0.28, 0.24, 0.03], GLOW, round=0)]
    A += [c("relbtop", [0, 1.17, -0.3], [0.52, 0.04, 0.38], RED, round=0.3)]
    # dish
    DZ, DY = 0.2, 2.0
    P += [{"name": "dish", "brush": "cylinder", "at": [0, DY, DZ], "size": [1.3, 0.26, 1.3], "axis": "z", "color": PEARL, "round": 0.12, "blend": 0},
          ball("bowl", [0, DY, DZ + 1.45], 3.0, PEARL, mode="sub"),
          {"name": "rim", "brush": "cylinder", "at": [0, DY, DZ + 0.03], "size": [1.4, 0.2, 1.4], "axis": "z", "color": PEARL, "round": 0.2, "blend": 0}]
    P += [ball("bowl2", [0, DY, DZ + 1.62], 3.0, PEARL, mode="sub")]
    C += [{"name": "hub", "brush": "cylinder", "at": [0, DY, DZ - 0.12], "size": [0.4, 0.14, 0.4], "axis": "z", "color": CHROME, "round": 0.2, "blend": 0},
          {"name": "feed", "brush": "cylinder", "from": [0, DY, DZ], "to": [0, DY, DZ + 0.55], "radius": 0.05, "color": CHROME, "round": 0, "blend": 0},
          {"name": "feedcol", "brush": "cylinder", "from": [0, DY, DZ + 0.28], "to": [0, DY, DZ + 0.36], "radius": 0.08, "color": CHROME, "round": 0.1, "blend": 0}]
    GL += [ball("tip", [0, DY, DZ + 0.58], 0.14, GLOW)]
    # back ribs
    for k in range(4):
        a = k * 90 + 45
        P.append(c(f"drib{k}", [0.3 * math.cos(math.radians(a)), DY + 0.3 * math.sin(math.radians(a)), DZ - 0.17], [0.07, 0.4, 0.08], PEARL, rotate=[0, 0, a - 90], round=0.2))
    B += [{"name": "dishtrim", "brush": "cylinder", "at": [0, DY, DZ - 0.02], "size": [1.46, 0.05, 1.46], "axis": "z", "color": BRASS, "round": 0.2, "blend": 0}]
    # yoke & top
    C += [cyl("neck", 0, 0, 2.85, 3.0, 0.1, CHROME, round=0)]
    P += [lathe("finial", [0, 3.15, 0], [[0, -0.15], [0.12, -0.12], [0.07, 0.0], [0.04, 0.12], [0, 0.22]], PEARL)]
    GL += [ball("beacon", [0, 3.1, 0.0], 0.18, GLOW)]
    return spec([("Pearl", 0.5, 0, P), ("Chrome", 0.15, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.4, 0, A), ("Glow", 0.2, 0, GL)])


# ---------------------------------------------------------------- nav beacon
def beacon():
    P, C, B, A, GL, GS = [], [], [], [], [], []
    P += [poly("base1", [0, 0.12, 0], [1.0, 0.24, 1.0], 8, PEARL), poly("base2", [0, 0.31, 0], [0.8, 0.16, 0.8], 8, PEARL),
          cyl("pedestal", 0, 0, 0.39, 0.55, 0.3, PEARL, round=0.1)]
    for k, (x, z, a) in enumerate(ring_pts(0.5, 8, 22.5)):
        P.append(c(f"bsl{k}", [x * 0.95, 0.12, z * 0.95], [0.2, 0.1, 0.05], PEARL, mode="sub", rotate=[0, a, 0], round=0))
        A.append(c(f"bst{k}", [x * 0.93, 0.12, z * 0.93], [0.16, 0.06, 0.03], BLUE if k % 2 == 0 else RED, rotate=[0, a, 0], round=0))
    # ribbed shaft
    P += [cyl("shaft", 0, 0, 0.5, 1.6, 0.2, PEARL, round=0.02)]
    for k, (x, z, a) in enumerate(ring_pts(0.2, 8)):
        P.append(c(f"gr{k}", [x, 1.05, z], [0.06, 0.95, 0.05], PEARL, mode="sub", rotate=[0, a, 0], round=0))
    for i, y in enumerate((0.62, 1.0, 1.38)):
        C.append(cyl(f"rib{i}", 0, 0, y - 0.04, y + 0.04, 0.26, CHROME, round=0.4))
    B += [cyl("band", 0, 0, 0.8, 0.85, 0.215, BRASS, round=0), cyl("band2", 0, 0, 1.2, 1.25, 0.215, BRASS, round=0)]
    A += [cyl("acc", 0, 0, 1.5, 1.58, 0.225, BLUE, round=0)]
    C += [cyl("seat", 0, 0, 1.55, 1.72, 0.38, CHROME, round=0.1)]
    # lamp
    GS += [poly("lamp", [0, 2.02, 0], [0.62, 0.62, 0.62], 8, GLASS, round=0.02)]
    GL += [{"name": "bulb", "brush": "sphere", "at": [0, 2.02, 0], "size": [0.3, 0.3, 0.3], "color": GLOW, "round": 0, "blend": 0}]
    for k, (x, z, a) in enumerate(ring_pts(0.34, 8, 22.5)):
        C.append(c(f"bar{k}", [x, 2.02, z], [0.07, 0.62, 0.07], CHROME, rotate=[0, a, 0], round=0.2))
    C += [cyl("top", 0, 0, 2.31, 2.4, 0.38, CHROME, round=0.1)]
    P += [lathe("cap", [0, 2.48, 0], [[0, -0.15], [0.3, -0.13], [0.22, 0.0], [0.1, 0.1], [0.05, 0.2], [0, 0.32]], PEARL)]
    B += [cyl("capring", 0, 0, 2.4, 2.44, 0.31, BRASS, round=0)]
    return spec([("Pearl", 0.5, 0, P), ("Chrome", 0.15, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.4, 0, A), ("Glow", 0.2, 0, GL), ("Glass", 0.1, 0, GS)])


TYPES = {"tech_energy_pylon": pylon, "tech_comms_array": comms, "tech_nav_beacon": beacon}
if __name__ == "__main__":
    for t, f in TYPES.items():
        if len(sys.argv) > 1 and t not in sys.argv[1:]:
            continue
        p = BASE / t / "candidates/c01.json"
        p.parent.mkdir(exist_ok=True)
        json.dump(f(), open(p, "w"), indent=1)
        print(t, "written")
