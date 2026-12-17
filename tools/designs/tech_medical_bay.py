"""Space opera: medical scanner bed, chrome wall sconce, light column.
python tools/designs/tech_medical_bay.py tech_medical_bay light_wall_sconce light_floor_column"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
PEARL, CHROME, BRASS, BLUE, CRIM = "#f8f6ef", "#c9d3dc", "#c9a24a", "#2a63c9", "#b8243a"
GLOW, GLASS, CUT = "#9ff0ff", "#bfe6f0", "#8794a1"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.08)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def grp(n, kids, at=(0, 0, 0), **k):
    return {"name": n, "at": list(at), "blend": 0, "children": kids, **k}


def cut(n, at, size, nx=1, ny=1, nz=1, dx=0, dy=0, dz=0):
    return c(n, at, size, CUT, mode="sub", round=0, repeat={"linear": [nx, ny, nz], "steps": [dx, dy, dz]})


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


# ------------------------------------------------------------ medical bed
def bed():
    P, C, B, A, G, GL = [], [], [], [], [], []
    xs, xc = -0.225, -0.25          # slab centre, hood centre
    YC, RO, RI = 0.74, 0.46, 0.36   # hood axis height, outer and inner radius
    # base: plinth, brass band, step, pedestal
    P += [c("plinth", [0, 0.05, 0], [2.2, 0.1, 1.0], PEARL), cut("pv0", [0, 0.05, 0.5], [0.2, 0.05, 0.06], nx=6, dx=0.33),
          cut("pv1", [0, 0.05, -0.5], [0.2, 0.05, 0.06], nx=6, dx=0.33),
          c("step", [0, 0.19, 0], [2.1, 0.12, 0.9], PEARL),
          c("ped", [xs, 0.375, 0], [1.4, 0.25, 0.6], PEARL, round=0.05)]
    for s in (1, -1):
        P += [cut(f"pvz{s}", [xs, 0.4, 0.3 * s], [0.05, 0.14, 0.06], nx=9, dx=0.13),
              cut(f"pve{s}", [xs + 0.7 * s, 0.4, 0], [0.06, 0.14, 0.05], nz=3, dz=0.12)]
    B += [c("band", [0, 0.115, 0], [2.23, 0.03, 1.03], BRASS, round=0.05)]
    C += [c("pband", [xs, 0.31, 0], [1.44, 0.03, 0.64], CHROME, round=0.05)]
    G += [c(f"sg{s}", [0, 0.19, 0.456 * s], [1.8, 0.025, 0.012], GLOW, round=0) for s in (1, -1)]
    G += [c(f"se{s}", [1.056 * s, 0.19, 0], [0.012, 0.025, 0.7], GLOW, round=0) for s in (1, -1)]
    # slab, pad, pillow, end caps, glow lines
    P += [c("slab", [xs, 0.57, 0], [1.65, 0.14, 0.66], PEARL, round=0.25)]
    C += [c(f"cap{s}", [xs + s * 0.825 - (0.025 if s < 0 else 0), 0.57, 0], [0.05, 0.17, 0.69], CHROME, round=0.2) for s in (1, -1)]
    G += [c(f"sl{s}", [xs, 0.57, 0.33 * s], [1.5, 0.022, 0.024], GLOW, round=0) for s in (1, -1)]
    A += [c("pad", [xs, 0.665, 0], [1.45, 0.05, 0.5], BLUE, round=0.4), c("pillow", [-0.85, 0.7, 0], [0.3, 0.08, 0.44], BLUE, round=0.5)]
    # hood: arch ring with crown vents, legs, feet, collars, glow rings
    P += [grp("hood", [rod("ho", [xc - 0.38, YC, 0], [xc + 0.38, YC, 0], RO, PEARL),
                       rod("hi", [xc - 0.5, YC, 0], [xc + 0.5, YC, 0], RI, PEARL, mode="sub"),
                       c("hk", [xc, YC + 0.3, 0], [1.2, 0.6, 1.2], PEARL, mode="intersect", round=0),
                       cut("hv", [xc, YC + RO - 0.05, 0], [0.05, 0.14, 0.2], nx=3, dx=0.1),
                       cut("hs", [xc, YC + 0.1, 0.33], [0.5, 0.05, 0.1], nx=1)])]
    for s in (1, -1):
        P += [c(f"leg{s}", [xc, 0.495, 0.41 * s], [0.76, 0.49, 0.10], PEARL, round=0.1),
              cut(f"lr{s}", [xc, 0.5, 0.46 * s], [0.5, 0.26, 0.03])]
        C += [c(f"ft{s}", [xc, 0.29, 0.41 * s], [0.84, 0.08, 0.16], CHROME, round=0.2)]
        A += [c(f"lp{s}", [xc, 0.5, 0.452 * s], [0.46, 0.22, 0.014], BLUE, round=0)]
        B += [rod(f"lb{s}{i}", [xc + dx, 0.62 + dy, 0.455 * s], [xc + dx, 0.62 + dy, 0.48 * s], 0.018, BRASS) for i, (dx, dy) in enumerate(((-0.18, 0), (0.18, 0)))]
    for i, s in enumerate((1, -1)):
        C += [grp(f"col{i}", [rod("co", [xc + s * 0.35, YC, 0], [xc + s * 0.35 + 0.0, YC, 0], 0.001, CHROME)])] if False else []
        C += [grp(f"col{i}", [rod("co", [xc + s * 0.35 - 0.03, YC, 0], [xc + s * 0.35 + 0.03, YC, 0], RO + 0.015, CHROME),
                              rod("ci", [xc + s * 0.35 - 0.1, YC, 0], [xc + s * 0.35 + 0.1, YC, 0], RI - 0.01, CHROME, mode="sub"),
                              c("ck", [xc + s * 0.35, YC + 0.3, 0], [0.2, 0.6, 1.2], CHROME, mode="intersect", round=0)])]
        G += [grp(f"gr{i}", [rod("go", [xc + s * 0.22 - 0.02, YC, 0], [xc + s * 0.22 + 0.02, YC, 0], RO + 0.012, GLOW),
                             rod("gi", [xc + s * 0.22 - 0.1, YC, 0], [xc + s * 0.22 + 0.1, YC, 0], RO - 0.03, GLOW, mode="sub"),
                             c("gk", [xc + s * 0.22, YC + 0.3, 0], [0.2, 0.6, 1.2], GLOW, mode="intersect", round=0)])]
    G += [grp("bore", [rod("bo", [xc - 0.03, YC, 0], [xc + 0.03, YC, 0], RI + 0.012, GLOW),
                       rod("bi", [xc - 0.1, YC, 0], [xc + 0.1, YC, 0], RI - 0.012, GLOW, mode="sub"),
                       c("bk", [xc, YC + 0.3, 0], [0.2, 0.6, 1.2], GLOW, mode="intersect", round=0)])]
    A += [grp("stripe", [rod("so", [xc - 0.03, YC, 0], [xc + 0.03, YC, 0], RO + 0.012, BLUE),
                         rod("si", [xc - 0.1, YC, 0], [xc + 0.1, YC, 0], RO - 0.04, BLUE, mode="sub"),
                         c("sk", [xc, YC + 0.3, 0], [0.2, 0.6, 1.2], BLUE, mode="intersect", round=0)])]
    # console tower with tilted panel
    xt = 0.84
    P += [c("tower", [xt, 0.48, 0], [0.42, 0.7, 0.56], PEARL, round=0.15),
          cut("tv0", [xt + 0.21, 0.5, 0], [0.08, 0.04, 0.34], ny=4, dy=0.08),
          cut("tv1", [xt, 0.5, 0.28], [0.2, 0.04, 0.08], ny=4, dy=0.08), cut("tv2", [xt, 0.5, -0.28], [0.2, 0.04, 0.08], ny=4, dy=0.08)]
    C += [c("tcol", [xt, 0.27, 0], [0.46, 0.04, 0.6], CHROME, round=0.1)]
    P += [grp("panel", [c("pn", [0, 0, 0], [0.5, 0.1, 0.66], PEARL, round=0.2)], at=[xt, 0.88, 0], rotate=[0, 0, -20])]
    A += [grp("pfr", [c("fr", [-0.03, 0.05, 0], [0.34, 0.012, 0.5], BLUE, round=0)], at=[xt, 0.88, 0], rotate=[0, 0, -20])]
    GL += [grp("scr", [c("sc", [-0.03, 0.055, 0], [0.28, 0.02, 0.42], GLASS, round=0.1)], at=[xt, 0.88, 0], rotate=[0, 0, -20])]
    B += [grp("btn", [rod(f"b{i}", [0.2, 0.045, z], [0.2, 0.075, z], 0.022, BRASS) for i, z in enumerate((-0.225, -0.075, 0.075, 0.225))],
              at=[xt, 0.88, 0], rotate=[0, 0, -20])]
    return module([("Pearl", 0.35, 0.0, P), ("Chrome", 0.2, 0.9, C), ("Brass", 0.35, 0.9, B), ("Accent", 0.5, 0.0, A), ("Glow", 0.3, 0.0, G), ("Glass", 0.1, 0.0, GL)])


# ------------------------------------------------------------ wall sconce
def sconce():
    P, C, B, A, G, GL = [], [], [], [], [], []
    P += [c("p1", [0, 0.6, 0.035], [0.5, 1.2, 0.07], PEARL, round=0.15), c("p2", [0, 0.6, 0.095], [0.4, 1.08, 0.05], PEARL, round=0.1),
          cut("pg", [0, 0.1, 0.12], [0.3, 0.025, 0.06], ny=2, dy=0.06)]
    B += [rod(f"bt{i}", [x, y, 0.065], [x, y, 0.1], 0.022, BRASS) for i, (x, y) in enumerate(((-0.225, 0.08), (0.225, 0.08), (-0.225, 1.12), (0.225, 1.12)))]
    # fluted corbel
    C += [c("cb", [0, 0.35, 0.18], [0.34, 0.3, 0.22], CHROME, round=0.12)]
    C += [cut(f"fl{i}", [0, 0.35, 0.29], [0.03, 0.24, 0.04], nx=5, dx=0.06) for i in range(1)]
    B += [c("bb", [0, 0.51, 0.18], [0.38, 0.03, 0.26], BRASS, round=0.15)]
    A += [{"name": "pend", "brush": "lathe", "at": [0, 0.14, 0.18], "blend": 0, "color": BLUE,
           "profile": [[0.0, -0.1], [0.06, -0.07], [0.115, -0.01], [0.15, 0.06]]}]
    # lens block in chrome frame
    C += [c("fr", [0, 0.82, 0.21], [0.42, 0.6, 0.28], CHROME, round=0.08),
          c("pk", [0, 0.82, 0.30], [0.34, 0.5, 0.14], CUT, mode="sub", round=0),
          cut("sg", [0.21, 0.82, 0.21], [0.03, 0.4, 0.03], nz=3, dz=0.08), cut("sg2", [-0.21, 0.82, 0.21], [0.03, 0.4, 0.03], nz=3, dz=0.08)]
    B += [c("ft", [0, 1.125, 0.21], [0.45, 0.03, 0.31], BRASS, round=0.15), c("fb", [0, 0.515, 0.21], [0.45, 0.03, 0.31], BRASS, round=0.15)]
    G += [c("gl", [0, 0.82, 0.245], [0.345, 0.505, 0.03], GLOW, round=0)]
    GL += [c("lens", [0, 0.82, 0.305], [0.29, 0.44, 0.11], GLASS, round=0.12)]
    C += [{"name": "dome", "brush": "lathe", "at": [0, 1.17, 0.21], "blend": 0, "color": CHROME,
           "profile": [[0.16, -0.03], [0.15, -0.015], [0.14, 0.0], [0.08, 0.022], [0.0, 0.03]]}]
    return module([("Pearl", 0.35, 0.0, P), ("Chrome", 0.2, 0.9, C), ("Brass", 0.35, 0.9, B), ("Accent", 0.5, 0.0, A), ("Glow", 0.3, 0.0, G), ("Glass", 0.1, 0.0, GL)])


# ------------------------------------------------------------ light column
def column():
    P, C, B, A, G, GL = [], [], [], [], [], []
    ring = lambda n, y0, y1, r, col, **k: rod(n, [0, y0, 0], [0, y1, 0], r, col, **k)
    P += [ring("b0", 0, 0.10, 0.30, PEARL, round=0.15), ring("b1", 0.10, 0.30, 0.25, PEARL, round=0.1),
          ring("body", 0.30, 2.23, 0.20, PEARL), ring("top", 2.23, 2.33, 0.23, PEARL, round=0.15)]
    for i in range(4):
        a = 90 * i
        import math
        sn, cs = round(math.sin(math.radians(a))), round(math.cos(math.radians(a)))
        P += [{**cut(f"sl{i}", [0.2 * sn, 1.28, 0.2 * cs], [0.1, 1.5, 0.14]), "rotate": [0, a, 0]}]
        P += [{**cut(f"pv{i}", [0.3 * sn, 0.05, 0.3 * cs], [0.07, 0.04, 0.2], nx=3, dx=0.1), "rotate": [0, a, 0]}]
        GL += [c(f"gl{i}", [0.1675 * sn, 1.28, 0.1675 * cs], [0.085, 1.5, 0.075], "#d8fbff", round=0.1, rotate=[0, a, 0])]
        for sx in (1, -1):
            P += [cut(f"fx{i}{sx}", [sx * 0.1414, 1.28, 0.1414], [0.04, 1.4, 0.04])] if False else []
        P += [rod(f"fx{i}", [0.1414, 0.6, 0.1414], [0.1414, 2.0, 0.1414], 0.025, CUT, mode="sub")] if False else []
    for sx in (1, -1):
        for sz in (1, -1):
            P += [c(f"fin{sx}{sz}", [sx * 0.17, 0.31, sz * 0.17], [0.1, 0.42, 0.1], PEARL, round=0.15)]
            C += [c(f"fc{sx}{sz}", [sx * 0.17, 0.53, sz * 0.17], [0.115, 0.03, 0.115], CHROME, round=0.15)]
    B += [ring("bb", 0.10, 0.14, 0.28, BRASS), ring("tb", 2.33, 2.37, 0.215, BRASS), ring("mb", 1.31, 1.34, 0.245, BRASS)]
    C += [ring("c0", 0.30, 0.36, 0.245, CHROME), ring("c1", 1.22, 1.31, 0.235, CHROME, round=0.1), ring("c2", 2.12, 2.22, 0.235, CHROME, round=0.1),
          ring("c3", 0.60 - 0.04, 0.62 + 0.0, 0.0001, CHROME) if False else ring("c4", 0.36, 0.38, 0.215, CHROME)]
    A += [ring("a0", 0.04, 0.07, 0.31, BLUE), ring("a1", 0.36, 0.40, 0.225, BLUE), ring("a2", 2.22, 2.26, 0.24, BLUE)]
    G += [ring("g0", 0.46, 0.49, 0.21, GLOW), ring("g1", 2.07, 2.10, 0.21, GLOW)]
    G += [{"name": "lamp", "brush": "lathe", "at": [0, 2.435, 0], "blend": 0, "color": GLOW,
           "profile": [[0.17, -0.065], [0.168, -0.05], [0.165, -0.03], [0.12, 0.02], [0.06, 0.05], [0.0, 0.065]]}]
    return module([("Pearl", 0.35, 0.0, P), ("Chrome", 0.2, 0.9, C), ("Brass", 0.35, 0.9, B), ("Accent", 0.5, 0.0, A), ("Glow", 0.3, 0.0, G), ("Glass", 0.1, 0.0, GL)])


T = {"tech_medical_bay": ("props/tech", bed), "light_wall_sconce": ("props/lighting", sconce), "light_floor_column": ("props/lighting", column)}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        cat, fn = T[name]
        d = ROOT / "space_opera" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
