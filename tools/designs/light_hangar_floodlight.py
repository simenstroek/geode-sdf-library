"""Space opera lights: hangar floodlight, landing strip light, ceiling light cluster. python tools/designs/light_hangar_floodlight.py"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from hand_batch4 import cube, rod, ball, layer

PEARL, CHROME, BRASS, BLUE, GLOW = "#f8f6ef", "#c9ced6", "#b8893a", "#2a5fbf", "#bff4ff"
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent / "space_opera/props/lighting"


def c(n, at, size, col, **k):
    k.setdefault("blend", 0); k.setdefault("round", 0.02)
    return cube(n, at, size, col, **k)


def r_(n, a, b, rad, col, **k):
    k.setdefault("blend", 0); k.setdefault("round", 0.02)
    return rod(n, a, b, rad, col, **k)


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": col, "blend": 0, **k}


def grp(n, ch, **k):
    return {"name": n, "children": ch, "blend": 0, **k}


def ring(n, a, b, ro, ri, col, **k):
    return grp(n, [r_(n + "o", a, b, ro, col), r_(n + "i", [a[0], a[1] - 0.05 * (b[1] > a[1]), a[2] - 0.05 * (b[2] > a[2])] if False else a, b, ri, col, mode="sub", round=0)], **k)


def hangar():
    P, C, B, A, G = [], [], [], [], []
    # base: stepped plinth, gussets, bolts
    P += [c("plinth", [0, 0.09, 0], [1.0, 0.18, 1.0], PEARL, round=0.03),
          c("step", [0, 0.23, 0], [0.7, 0.1, 0.7], PEARL, round=0.02),
          lathe("flare", [0, 0.4, 0], [[0.3, -0.12], [0.3, -0.08], [0.2, 0.08], [0.15, 0.2]], PEARL)]
    for i, (x, z) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        B.append(r_(f"bolt{i}", [0.4 * x, 0.18, 0.4 * z], [0.4 * x, 0.23, 0.4 * z], 0.04, BRASS, round=0.3))
        P.append(c(f"slotb{i}", [0.4 * x, 0.19, 0.4 * z], [0.1, 0.02, 0.012], PEARL, mode="sub", round=0))
    P.append(c("skirtgroove", [0, 0.12, 0], [1.02, 0.025, 1.02], PEARL, mode="sub", round=0))
    for i, (x, z) in enumerate([(0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)]):
        P.append(c(f"gus{i}", [x * 1.0, 0.3, z * 1.0], [0.08 if x == 0 else 0.1, 0.2, 0.1 if x == 0 else 0.08], PEARL, round=0.01))
    # mast
    P.append(r_("mast", [0, 0.2, 0], [0, 2.28, 0], 0.13, PEARL, round=0.06))
    for i, y in enumerate((0.55, 1.4, 2.12)):
        B.append(r_(f"collar{i}", [0, y, 0], [0, y + 0.07, 0], 0.17, BRASS, round=0.2))
    for i, y in enumerate((0.8, 1.15, 1.8)):
        A.append(r_(f"band{i}", [0, y, 0], [0, y + 0.04, 0], 0.138, BLUE, round=0.2))
    P.append(c("conduit", [0, 1.2, -0.15], [0.09, 2.0, 0.08], PEARL, round=0.3))
    for i, y in enumerate((0.7, 1.1, 1.5, 1.9)):
        C.append(c(f"clip{i}", [0, y, -0.14], [0.13, 0.05, 0.12], CHROME, round=0.1))
    # head: yoke block + backing plate with stepped frame
    P += [c("yoke", [0, 2.3, -0.05], [0.4, 0.22, 0.36], PEARL, round=0.04),
          c("plate", [0, 2.56, -0.2], [1.2, 0.8, 0.1], PEARL, round=0.03),
          c("platestep", [0, 2.56, -0.12], [1.04, 0.64, 0.06], PEARL, round=0.02)]
    for sx in (1, -1):
        P.append(c(f"edgecut{sx}", [0.5 * sx, 2.56, -0.2], [0.04, 0.6, 0.14], PEARL, mode="sub", round=0))
    for i, y in enumerate((2.32, 2.8)):
        A.append(c(f"stripe{i}", [0, y, -0.145], [0.9, 0.05, 0.02], BLUE, round=0))
        P.append(c(f"stripecut{i}", [0, y, -0.15], [0.92, 0.07, 0.04], PEARL, mode="sub", round=0))
    # four lamp housings
    for i, (x, y) in enumerate([(-0.3, 2.35), (0.3, 2.35), (-0.3, 2.77), (0.3, 2.77)]):
        z0, z1 = -0.14, 0.2
        P.append(r_(f"drum{i}", [x, y, z0], [x, y, z1], 0.19, PEARL, axis="z", round=0.06) if False else
                 {"name": f"drum{i}", "brush": "cylinder", "from": [x, y, z0], "to": [x, y, z1], "radius": 0.19, "color": PEARL, "round": 0.08, "blend": 0})
        P.append({"name": f"recess{i}", "brush": "cylinder", "from": [x, y, 0.1], "to": [x, y, 0.25], "radius": 0.15, "color": PEARL, "mode": "sub", "round": 0, "blend": 0})
        P.append(ball(f"cap{i}", [x, y, -0.15], [0.34, 0.34, 0.2], PEARL, blend=0))
        for j in (-1, 0, 1):   # vent slots across the top
            P.append(c(f"vent{i}{j}", [x + 0.06 * j * 1.0, y + 0.19, 0.0], [0.03, 0.06, 0.18], PEARL, mode="sub", round=0))
        C.append(grp(f"bezel{i}", [{"name": "bo", "brush": "cylinder", "from": [x, y, 0.17], "to": [x, y, 0.235], "radius": 0.215, "color": CHROME, "round": 0.1, "blend": 0},
                                   {"name": "bi", "brush": "cylinder", "from": [x, y, 0.1], "to": [x, y, 0.3], "radius": 0.15, "color": CHROME, "mode": "sub", "round": 0, "blend": 0}]))
        G.append({"name": f"lens{i}", "brush": "cylinder", "from": [x, y, 0.11], "to": [x, y, 0.215], "radius": 0.145, "color": GLOW, "round": 0.1, "blend": 0})
        B.append({"name": f"hub{i}", "brush": "cylinder", "from": [x, y, 0.13], "to": [x, y, 0.23], "radius": 0.035, "color": BRASS, "round": 0.2, "blend": 0})
        B.append({"name": f"ring{i}", "brush": "cylinder", "from": [x, y, 0.0], "to": [x, y, 0.045], "radius": 0.2, "color": BRASS, "round": 0.2, "blend": 0})
    return {"layers": [layer("Pearl", P, 0.4), layer("Chrome", C, 0.15), layer("Brass", B, 0.3), layer("Accent", A, 0.4), layer("Glow", G, 0.1)]}


def strip():
    P, C, B, A, G = [], [], [], [], []
    P += [c("flange", [0, 0.04, 0], [1.0, 0.08, 0.6], PEARL, round=0.02),
          c("body", [0, 0.15, 0], [0.88, 0.14, 0.48], PEARL, round=0.02),
          c("hood", [0, 0.28, 0], [0.7, 0.12, 0.38], PEARL, round=0.02),
          c("ridge", [0, 0.35, 0], [0.56, 0.1, 0.3], PEARL, round=0.02)]
    # lens slot across the ridge, with a chevron cut each end of the top and on both long faces
    P.append(c("slot", [0, 0.37, 0], [0.44, 0.08, 0.14], PEARL, mode="sub", round=0))
    G.append(c("lens", [0, 0.37, 0], [0.42, 0.07, 0.12], GLOW, round=0.1))
    C.append(c("hoodtop", [0, 0.355, 0.0], [0.04, 0.095, 0.3], CHROME, round=0, mirror="x", at=[0.24, 0.355, 0]) if False else
             c("hoodtop", [0.26, 0.37, 0], [0.05, 0.1, 0.3], CHROME, round=0.01, mirror="x"))
    C.append(c("hoodcut", [0.0, 0.0, 0.0], [0.01, 0.01, 0.01], CHROME, round=0) if False else c("endcap", [0.46, 0.15, 0], [0.06, 0.16, 0.5], CHROME, round=0.02, mirror="x"))
    for j, ax in enumerate((-0.22, 0.0, 0.22)):   # three chevrons, apex toward +x
        for k, a in enumerate((-37, 37)):
            at = [ax - 0.065, 0.15 + (0.045 if k == 0 else -0.045)]
            P.append(c(f"chev{j}{k}", [at[0], at[1], 0.24], [0.17, 0.04, 0.06], PEARL, mode="sub", rotate=[0, 0, a], round=0, mirror="z"))
            A.append(c(f"chevin{j}{k}", [at[0], at[1], 0.222], [0.17, 0.04, 0.03], BLUE, rotate=[0, 0, a], round=0, mirror="z"))
    for i, (x, z) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        B.append(r_(f"bolt{i}", [0.41 * x, 0.08, 0.26 * z], [0.41 * x, 0.1, 0.26 * z], 0.035, BRASS, round=0.3))
    for i, x in enumerate((-0.2, 0.2)):
        B.append(c(f"stud{i}", [x, 0.08, 0.265], [0.12, 0.012, 0.02], BRASS, round=0, mirror="z"))
    A.append(c("accent", [0, 0.065, 0.0], [0.7, 0.02, 0.5], BLUE, round=0) if False else c("hoodline", [0, 0.225, 0.19], [0.5, 0.02, 0.02], BLUE, round=0, mirror="z"))
    return {"layers": [layer("Pearl", P, 0.4), layer("Chrome", C, 0.15), layer("Brass", B, 0.3), layer("Accent", A, 0.4), layer("Glow", G, 0.1)]}


def cluster():
    P, C, B, A, G = [], [], [], [], []
    P += [c("plate", [0, 0.84, 0], [1.5, 0.08, 0.72], PEARL, round=0.02),
          c("plate2", [0, 0.785, 0], [1.34, 0.05, 0.56], PEARL, round=0.02)]
    for i in range(7):      # ribs across the underside edge: cut grooves on both long faces
        x = -0.66 + 0.22 * i
        C.append(c(f"topr{i}", [x, 0.885, 0], [0.07, 0.03, 0.6], CHROME, round=0.01))
        P.append(c(f"rib{i}", [x, 0.84, 0.36], [0.05, 0.06, 0.06], PEARL, mode="sub", round=0, mirror="z"))
    for i, x in enumerate((-0.5, 0.5)):
        A.append(c(f"strip{i}", [x * 0 + (0.25 if x > 0 else -0.25), 0.86, 0.365], [0.3, 0.05, 0.02], BLUE, round=0, mirror="z"))
    for i, (x, z) in enumerate([(0.7, 0.32), (-0.7, 0.32), (0.7, -0.32), (-0.7, -0.32)]):
        B.append(r_(f"bolt{i}", [x, 0.88, z], [x, 0.9, z], 0.035, BRASS, round=0.3))
    for i, x in enumerate((-0.5, 0, 0.5)):
        yb = 0.3 if i == 1 else 0.38   # centre drum hangs lower
        P.append({"name": f"drum{i}", "brush": "cylinder", "from": [x, yb, 0], "to": [x, 0.8, 0], "radius": 0.18, "color": PEARL, "round": 0.05, "blend": 0})
        P.append({"name": f"band{i}", "brush": "cylinder", "from": [x, yb + 0.12, 0], "to": [x, yb + 0.16, 0], "radius": 0.2, "color": PEARL, "round": 0.2, "blend": 0})
        P.append({"name": f"recess{i}", "brush": "cylinder", "from": [x, yb - 0.1, 0], "to": [x, yb + 0.05, 0], "radius": 0.15, "color": PEARL, "mode": "sub", "round": 0, "blend": 0})
        B.append({"name": f"collar{i}", "brush": "cylinder", "from": [x, 0.72, 0], "to": [x, 0.78, 0], "radius": 0.22, "color": BRASS, "round": 0.15, "blend": 0})
        C.append(grp(f"bezel{i}", [{"name": "o", "brush": "cylinder", "from": [x, yb - 0.04, 0], "to": [x, yb + 0.06, 0], "radius": 0.21, "color": CHROME, "round": 0.1, "blend": 0},
                                   {"name": "i", "brush": "cylinder", "from": [x, yb - 0.1, 0], "to": [x, yb + 0.1, 0], "radius": 0.145, "color": CHROME, "mode": "sub", "round": 0, "blend": 0}]))
        G.append({"name": f"lens{i}", "brush": "cylinder", "from": [x, yb - 0.035, 0], "to": [x, yb + 0.1, 0], "radius": 0.14, "color": GLOW, "round": 0.15, "blend": 0})
        for j in range(4):   # vent slots round the upper drum
            a = math.radians(45 + 90 * j)
            P.append(c(f"vent{i}{j}", [round(x + 0.18 * math.cos(a), 4), yb + 0.28, round(0.18 * math.sin(a), 4)], [0.04, 0.12, 0.04], PEARL, mode="sub", round=0, rotate=[0, -math.degrees(a), 0]))
        A.append({"name": f"acc{i}", "brush": "cylinder", "from": [x, 0.64, 0], "to": [x, 0.67, 0], "radius": 0.185, "color": BLUE, "round": 0.2, "blend": 0})
    return {"layers": [layer("Pearl", P, 0.4), layer("Chrome", C, 0.15), layer("Brass", B, 0.3), layer("Accent", A, 0.4), layer("Glow", G, 0.1)]}


if __name__ == "__main__":
    for tid, f in (("light_hangar_floodlight", hangar), ("light_landing_strip", strip), ("light_ceiling_cluster", cluster)):
        d = ROOT / tid / "candidates"; d.mkdir(exist_ok=True)
        (d / "c01.json").write_text(json.dumps(f(), indent=1))
