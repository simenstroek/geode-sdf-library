"""Space opera tech: star map plinth, data terminal, shield generator.  python tools/designs/tech_star_map_plinth.py [id ...]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT

BASE = ROOT / "space_opera/props/tech"
PEARL, CHROME, BRASS, BLUE, RED, GLOW, GLASS = "#f8f6ef", "#c8d1d9", "#c9a24a", "#2f6fd0", "#b3202e", "#aeeeff", "#bfe8f0"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "round": k.pop("round", 0.02), "blend": 0, **k}


def cyl(n, x, z, y0, y1, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [x, y0, z], "to": [x, y1, z], "radius": R(r), "color": col, "round": k.pop("round", 0.01), "blend": 0, **k}


def zcyl(n, x, y, z0, z1, r, col, **k):
    return {"name": n, "brush": "cylinder", "at": [x, y, R((z0 + z1) / 2)], "size": [2 * r, R(z1 - z0), 2 * r], "axis": "z", "color": col, "round": k.pop("round", 0.01), "blend": 0, **k}


def xcyl(n, x0, x1, y, z, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [x0, y, z], "to": [x1, y, z], "radius": R(r), "color": col, "round": k.pop("round", 0.01), "blend": 0, **k}


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, "round": 0, "blend": 0, **k}


def spec(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def ring(r, n, off=0):
    return [(r * math.cos(math.radians(off + 360 * i / n)), r * math.sin(math.radians(off + 360 * i / n)), -(off + 360 * i / n)) for i in range(n)]


def layers(P, C, B, A, GL, GS=None):
    L = [("Pearl", 0.5, 0, P), ("Chrome", 0.15, 1, C), ("Brass", 0.3, 1, B), ("Accent", 0.4, 0, A), ("Glow", 0.2, 0, GL)]
    if GS:
        L.append(("Glass", 0.1, 0, GS))
    return spec(L)


# ---------------------------------------------------------------- star map plinth
def plinth():
    P, C, B, A, GL, GS = [], [], [], [], [], []
    P += [cyl("foot", 0, 0, 0, 0.12, 0.78, PEARL, round=0.03), cyl("drum", 0, 0, 0.1, 0.9, 0.66, PEARL, round=0.01)]
    C += [cyl("footring", 0, 0, 0.12, 0.17, 0.71, CHROME, round=0.01)]
    for k, (x, z, a) in enumerate(ring(0.66, 12)):          # panel pockets with light strips, all round
        P.append(c(f"pk{k}", [x, 0.45, z], [0.06, 0.4, 0.3], PEARL, mode="sub", rotate=[0, a, 0], round=0))
        GL.append(c(f"ls{k}", [x * 0.96, 0.45, z * 0.96], [0.03, 0.3, 0.2], GLOW, rotate=[0, a, 0], round=0))
    for k, (x, z, a) in enumerate(ring(0.66, 12, 15)):      # pilasters between pockets
        C.append(c(f"pil{k}", [x * 1.0, 0.45, z * 1.0], [0.05, 0.44, 0.07], CHROME, rotate=[0, a, 0], round=0.01))
    A += [cyl("band", 0, 0, 0.7, 0.74, 0.675, BLUE, round=0)]
    B += [cyl("brass1", 0, 0, 0.78, 0.84, 0.685, BRASS, round=0.01), cyl("brass2", 0, 0, 0.18, 0.22, 0.675, BRASS, round=0.01)]
    C += [cyl("rim", 0, 0, 0.88, 1.04, 0.76, CHROME, round=0.04), cyl("recess", 0, 0, 0.95, 1.2, 0.56, CHROME, mode="sub", round=0)]
    for k, (x, z, a) in enumerate(ring(0.75, 8)):           # rim notches + brass studs
        C.append(c(f"nt{k}", [x, 1.03, z], [0.06, 0.06, 0.12], CHROME, mode="sub", rotate=[0, a, 0], round=0))
        B.append(cyl(f"stud{k}", x * 0.93, z * 0.93, 1.03, 1.07, 0.035, BRASS, round=0.01))
    B += [cyl("lip", 0, 0, 0.95, 1.05, 0.61, BRASS, round=0), cyl("lipin", 0, 0, 0.9, 1.2, 0.545, BRASS, mode="sub", round=0)]
    GL += [cyl("halo", 0, 0, 0.94, 0.97, 0.53, GLOW, round=0), cyl("haloin", 0, 0, 0.9, 1.0, 0.42, GLOW, mode="sub", round=0)]
    C += [cyl("seat", 0, 0, 0.93, 1.0, 0.4, CHROME, round=0.03)]
    GS += [lathe("lens", [0, 1.07, 0], [[0, -0.1], [0.38, -0.099], [0.38, -0.07], [0.33, 0.0], [0.2, 0.06], [0, 0.09]], GLASS)]
    GL += [{"name": "orb", "brush": "sphere", "at": [0, 1.04, 0], "size": [0.26, 0.26, 0.26], "color": GLOW, "round": 0, "blend": 0}]
    return layers(P, C, B, A, GL, GS)


# ---------------------------------------------------------------- data terminal
def terminal():
    P, C, B, A, GL, GS = [], [], [], [], [], []
    P += [c("foot", [0, 0.06, 0], [0.96, 0.12, 0.7], PEARL, round=0.03), c("foot2", [0, 0.16, 0], [0.76, 0.1, 0.54], PEARL, round=0.03),
          c("col", [0, 0.68, -0.02], [0.56, 0.95, 0.4], PEARL, round=0.03)]
    C += [c("plate", [0, 0.215, 0], [0.8, 0.03, 0.58], CHROME, round=0.01)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            B.append(cyl(f"bolt{sx}{sz}", 0.4 * sx, 0.28 * sz, 0.12, 0.15, 0.03, BRASS))
        C.append(c(f"edge{sx}", [0.285 * sx, 0.68, -0.02], [0.03, 0.95, 0.3], CHROME, round=0.01))
        P.append(c(f"sslot{sx}", [0.285 * sx, 0.6, -0.02], [0.08, 0.5, 0.16], PEARL, mode="sub", round=0))
        A.append(c(f"sstrip{sx}", [0.262 * sx, 0.6, -0.02], [0.03, 0.4, 0.07], BLUE if sx > 0 else RED, round=0))
    # back hatch
    P += [c("hatch", [0, 0.62, -0.225], [0.36, 0.5, 0.06], PEARL, mode="sub", round=0)]
    C += [c("hatchp", [0, 0.62, -0.215], [0.3, 0.44, 0.03], CHROME, round=0.01)]
    B += [xcyl("handle", -0.08, 0.08, 0.72, -0.25, 0.015, BRASS)]
    for k in range(4):
        P.append(c(f"bvent{k}", [0, 0.9 + 0.045 * k, -0.225], [0.3, 0.02, 0.06], PEARL, mode="sub", round=0))
    # front: sloped button console
    a = math.radians(-20)
    P += [c("cons", [0, 0.93, 0.19], [0.84, 0.2, 0.36], PEARL, round=0.03),
          c("cbay", [0, 1.04, 0.22], [0.66, 0.06, 0.22], PEARL, mode="sub", round=0)]
    for i in range(6):
        for j in range(2):
            A.append(c(f"btn{i}{j}", [-0.25 + 0.1 * i, 1.03, 0.16 + 0.09 * j], [0.07, 0.045, 0.07], RED if (i == 5 and j == 0) else BLUE, round=0.2))
    B += [c("consrim", [0, 0.88, 0.375], [0.86, 0.04, 0.03], BRASS, round=0.01)]
    C += [c("consfoot", [0, 0.78, 0.19], [0.7, 0.04, 0.32], CHROME, round=0.01)]
    # head with sloped screen
    HY, D = 1.3, 0.46
    def loc(x, y, z):
        return [x, HY + y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)]
    P += [c("head", [0, HY, 0], [0.94, 0.52, D], PEARL, rotate=[-18, 0, 0], round=0.05),
          c("scr_cut", loc(0, 0.01, D / 2 - 0.02), [0.7, 0.34, 0.08], PEARL, mode="sub", rotate=[-18, 0, 0], round=0)]
    a = math.radians(-18)
    P[-1] = c("scr_cut", loc(0, 0.01, D / 2 - 0.02), [0.7, 0.34, 0.08], PEARL, mode="sub", rotate=[-18, 0, 0], round=0)
    C += [c("bezel", loc(0, 0.01, D / 2 + 0.005), [0.8, 0.43, 0.05], CHROME, rotate=[-18, 0, 0], round=0.02),
          c("bezelhole", loc(0, 0.01, D / 2), [0.68, 0.32, 0.2], CHROME, mode="sub", rotate=[-18, 0, 0], round=0)]
    GS += [c("screen", loc(0, 0.01, D / 2 - 0.035), [0.67, 0.31, 0.03], GLASS, rotate=[-18, 0, 0], round=0)]
    GL += [c("scrglow", loc(0, 0.01, D / 2 - 0.05), [0.5, 0.2, 0.02], GLOW, rotate=[-18, 0, 0], round=0)]
    B += [c("hbrass", loc(0, -0.23, D / 2 + 0.005), [0.86, 0.04, 0.05], BRASS, rotate=[-18, 0, 0], round=0.01)]
    A += [c("hstrip", loc(0, 0.225, D / 2 + 0.002), [0.8, 0.025, 0.04], BLUE, rotate=[-18, 0, 0], round=0)]
    C += [c("hood", loc(0, 0.27, 0.0), [0.98, 0.05, D + 0.04], CHROME, rotate=[-18, 0, 0], round=0.02)]
    for sx in (-1, 1):
        B.append(xcyl(f"pivot{sx}", 0.46 * sx, 0.52 * sx, HY, 0, 0.1, BRASS))
        C.append(xcyl(f"pivc{sx}", 0.5 * sx, 0.545 * sx, HY, 0, 0.055, CHROME))
        for k in range(3):
            P.append(c(f"hv{sx}{k}", [0.47 * sx, HY + 0.11 + 0.0, -0.1 + 0.0], [0.04, 0.03, 0.2], PEARL, mode="sub", round=0) if False else c(f"hvent{sx}{k}", [0.47 * sx, HY + 0.12 + 0.06 * k - 0.0, -0.05], [0.04, 0.025, 0.22], PEARL, mode="sub", round=0))
    for k in range(5):                                    # back grille
        P.append(c(f"gr{k}", loc(-0.28 + 0.14 * k, 0, -D / 2), [0.06, 0.34, 0.06], PEARL, mode="sub", rotate=[-18, 0, 0], round=0))
        GL.append(c(f"grg{k}", loc(-0.28 + 0.14 * k, 0, -D / 2 + 0.035), [0.04, 0.3, 0.02], GLOW, rotate=[-18, 0, 0], round=0))
    return layers(P, C, B, A, GL, GS)


# ---------------------------------------------------------------- shield generator
def shield():
    P, C, B, A, GL = [], [], [], [], []
    for sx in (-1, 1):
        for sz in (-1, 1):                                  # stout bolted legs
            x, z = 0.78 * sx, 0.5 * sz
            C += [c(f"leg{sx}{sz}", [x, 0.27, z], [0.34, 0.48, 0.34], CHROME, round=0.05),
                  c(f"fp{sx}{sz}", [x, 0.04, z], [0.46, 0.08, 0.46], CHROME, round=0.02)]
            for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
                B.append(cyl(f"bt{sx}{sz}{i}", x + 0.185 * dx, z + 0.185 * dz, 0.08, 0.115, 0.03, BRASS))
            B.append(c(f"lb{sx}{sz}", [x, 0.2, z], [0.37, 0.04, 0.37], BRASS, round=0.01))
    P += [c("plinth", [0, 0.53, 0], [1.76, 0.3, 1.3], PEARL, round=0.04), c("body", [0, 1.37, 0], [1.8, 1.4, 1.1], PEARL, round=0.06)]
    A += [c("pband", [0, 0.53, 0.656], [1.5, 0.07, 0.02], BLUE, round=0), c("pbandb", [0, 0.53, -0.656], [1.5, 0.07, 0.02], BLUE, round=0)]
    for k, s in enumerate((-1, 1)):
        A.append(c(f"pbs{k}", [0.886 * s, 0.53, 0], [0.02, 0.07, 1.0], BLUE, round=0))
    B += [c("tbrass", [0, 0.72, 0.0], [1.84, 0.05, 1.14], BRASS, round=0.01)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            C.append(c(f"pillar{sx}{sz}", [0.88 * sx, 1.37, 0.54 * sz], [0.14, 1.4, 0.14], CHROME, round=0.03))
    # front emitter recess
    P += [zcyl("rec", 0, 1.37, 0.17, 0.7, 0.62, PEARL, mode="sub", round=0)]
    C += [zcyl("emr", 0, 1.37, 0.15, 0.4, 0.5, CHROME, round=0.02), zcyl("emrh", 0, 1.37, 0.1, 0.5, 0.39, CHROME, mode="sub", round=0)]
    B += [zcyl("lip", 0, 1.37, 0.4, 0.5, 0.62, BRASS, round=0), zcyl("lipin", 0, 1.37, 0.3, 0.7, 0.57, BRASS, mode="sub", round=0)]
    GL += [zcyl("gring", 0, 1.37, 0.18, 0.35, 0.41, GLOW, round=0), zcyl("gringh", 0, 1.37, 0.1, 0.5, 0.34, GLOW, mode="sub", round=0)]
    C += [zcyl("hubp", 0, 1.37, 0.15, 0.3, 0.3, CHROME, round=0.02)]
    for k, (x, y) in enumerate(((0.34, 0), (-0.34, 0), (0, 0.34), (0, -0.34))):
        C.append(c(f"strut{k}", [x, 1.37 + y, 0.28], [0.16 if y == 0 else 0.1, 0.16 if x == 0 else 0.1, 0.16], CHROME, round=0.01))
    GL += [lathe("dome", [0, 1.37, 0.3], [[0, -0.02], [0.27, -0.019], [0.27, 0.0], [0.22, 0.09], [0.12, 0.16], [0, 0.19]], GLOW, rotate=[90, 0, 0])]
    # top: cap plate + fins
    C += [c("cap", [0, 2.1, 0], [1.9, 0.1, 1.2], CHROME, round=0.03)]
    B += [c("capb", [0, 2.17, 0], [1.9, 0.03, 1.2], BRASS, round=0.01)]
    for k in range(7):
        P.append(c(f"fin{k}", [-0.78 + 0.26 * k, 2.3, 0], [0.1, 0.38, 0.9], PEARL, round=0.02))
    C += [c("fbar", [0, 2.5, 0], [1.9, 0.06, 0.18], CHROME, round=0.02), c("fbar2", [0, 2.28, 0.46], [1.8, 0.1, 0.06], CHROME, round=0.01),
          c("fbar3", [0, 2.28, -0.46], [1.8, 0.1, 0.06], CHROME, round=0.01)]
    A += [c("fa", [0, 2.22, 0.5], [1.5, 0.03, 0.02], RED, round=0)]
    # sides: vent slots with glow
    for sx in (-1, 1):
        for k in range(5):
            z = -0.36 + 0.18 * k
            P.append(c(f"sv{sx}{k}", [0.9 * sx, 1.4, z], [0.12, 0.9, 0.07], PEARL, mode="sub", round=0))
            GL.append(c(f"sg{sx}{k}", [0.86 * sx, 1.1, z], [0.03, 0.04, 0.05], GLOW, round=0))
        A.append(c(f"sacc{sx}", [0.906 * sx, 0.95, 0.0], [0.02, 0.12, 1.0], RED if sx < 0 else BLUE, round=0))
    # back: access panel
    P += [c("bpanel", [0, 1.4, -0.54], [1.1, 0.9, 0.06], PEARL, mode="sub", round=0)]
    C += [c("bpl", [0, 1.4, -0.53], [1.0, 0.8, 0.04], CHROME, round=0.02)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.append(cyl(f"bb{sx}{sy}", 0.44 * sx, -0.57, 1.4 + 0.34 * sy - 0.0, 1.4 + 0.34 * sy, 0.001, BRASS) if False else {"name": f"bb{sx}{sy}", "brush": "cylinder", "at": [0.44 * sx, 1.4 + 0.34 * sy, -0.57], "size": [0.06, 0.03, 0.06], "axis": "z", "color": BRASS, "round": 0.005, "blend": 0})
    A += [c("bacc", [0, 1.4, -0.555], [0.5, 0.14, 0.02], BLUE, round=0)]
    return layers(P, C, B, A, GL)


TYPES = {"tech_star_map_plinth": plinth, "tech_data_terminal": terminal, "tech_shield_generator": shield}
if __name__ == "__main__":
    for t, f in TYPES.items():
        if len(sys.argv) > 1 and t not in sys.argv[1:]:
            continue
        p = BASE / t / "candidates/c01.json"
        p.parent.mkdir(exist_ok=True)
        json.dump(f(), open(p, "w"), indent=1)
        print(t, "written")
