"""Medieval batch 13: lord's chair, iron fire basket, standing candle stand.
    python tools/designs/throne_chair.py   -> writes candidates/c01.json for all three
"""
import json, math, pathlib, random, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import ROOT_M, group, ring, around, around_point, pointed_ring
from hand_batch4 import cube, rod, ball, layer
from well_roofed import sharp, IRON, IRON2, OAK, OAK2
from cauldron import metal

OAK3 = "#c29a68"
RED, RED2, GOLD = "#8e3b34", "#a5493f", "#b9954f"
COAL, COAL2, EMBER, EMBER2 = "#3a3532", "#554c46", "#d9662a", "#f0a23c"
WAX, WAX2 = "#e8dcb8", "#d9cb9f"


def turned(n, x, z, y0, pts, c):
    """Lathe at (x, z); pts = [(radius, height above y0)]."""
    mid = pts[-1][1] / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": c, "profile": [[r, round(h - mid, 4)] for r, h in pts]}


def throne():
    X, ZF, ZB, P = 0.34, 0.26, -0.26, 0.1  # post centres and post section
    w = []
    for sx in (-1, 1):
        for n, z, h in (("f", ZF, 0.74), ("b", ZB, 1.38)):
            k = f"{n}{sx + 1}"
            w.append(cube("post" + k, [sx * X, h / 2, z], [P, h, P], OAK, round=0.02))
            for j, y in enumerate((0.13,) if n == "f" else (0.13, 1.27)):  # stop chamfer grooves
                w.append(group(f"groove{k}{j}", [cube("o", [0, 0, 0], [0.2, 0.014, 0.2], OAK, round=0),
                                                 cube("i", [0, 0, 0], [P - 0.014, 0.1, P - 0.014], OAK, mode="sub", round=0)], at=[sx * X, y, z], mode="sub"))
        # back finials: collar, neck and knob
        w.append(cube(f"cap{sx + 1}", [sx * X, 1.39, ZB], [0.13, 0.035, 0.13], OAK3, round=0.02))
        w.append(turned(f"fin{sx + 1}", sx * X, ZB, 1.4, [(0.045, 0), (0.025, 0.025), (0.055, 0.065), (0.04, 0.095), (0.015, 0.11), (0.0, 0.14)], OAK))
        w.append(turned(f"knob{sx + 1}", sx * X, ZF + 0.02, 0.765, [(0.03, 0), (0.055, 0.025), (0.05, 0.05), (0.0, 0.07)], OAK))
        # arm: board with a moulded underside, sitting on the front post
        w.append(cube(f"arm{sx + 1}", [sx * X, 0.755, 0.025], [0.12, 0.055, 0.59], OAK2, round=0.03))
        w.append(cube(f"armmould{sx + 1}", [sx * X, 0.718, 0.0], [0.07, 0.03, 0.46], OAK, round=0.02))

    def face(n, u0, u1, y0, y1, out, axis, sign, folds):
        """Framed panel: rails, a set-back board and linenfold ribs. u runs along the face, out = face plane."""
        def box(name, u, y, v, du, dy, dv, c, **kw):
            at, size = ([u, y, sign * v], [du, dy, dv]) if axis == "z" else ([sign * v, y, u], [dv, dy, du])
            return cube(name, [round(a, 4) for a in at], [round(a, 4) for a in size], c, **kw)
        um, uw, ym, h = (u0 + u1) / 2, u1 - u0, (y0 + y1) / 2, y1 - y0
        o = [box(n + "board", um, ym, out - 0.035, uw + 0.04, h + 0.04, 0.035, OAK2, round=0),
             box(n + "top", um, y1, out, uw + 0.02, 0.07, 0.055, OAK, round=0.02),
             box(n + "bot", um, y0, out, uw + 0.02, 0.07, 0.055, OAK, round=0.02)]
        for i in range(folds):
            u = um + (i - (folds - 1) / 2) * (uw - 0.07) / folds
            fh = h - 0.14 - (0.035 if i % 2 else 0)
            o.append(box(f"{n}fold{i}", u, ym, out - 0.016, (uw - 0.07) / folds * 0.6, fh, 0.026, OAK3, round=0.05))
        return o

    # box seat: all four sides
    w += face("front", -X + 0.05, X - 0.05, 0.11, 0.41, ZF + 0.01, "z", 1, 7)
    w += face("back", -X + 0.05, X - 0.05, 0.11, 0.41, -ZB + 0.01, "z", -1, 5)
    for sx, k in ((1, "r"), (-1, "l")):
        w += face("side" + k, ZB + 0.05, ZF - 0.05, 0.11, 0.41, X + 0.01, "x", sx, 5)
        w.append(cube("mull" + k, [sx * (X + 0.005), 0.58, 0.0], [0.05, 0.32, 0.07], OAK, round=0.02))  # open arm support
    w.append(cube("seat", [0, 0.455, 0.015], [0.8, 0.055, 0.63], OAK3, round=0.02))
    w.append(cube("seatlip", [0, 0.42, 0.0], [0.76, 0.03, 0.59], OAK, round=0.02))
    # tall back: rails, two arched panels, crest
    w.append(cube("backboard", [0, 0.9, ZB - 0.01], [0.62, 0.9, 0.04], OAK2, round=0))
    for n, y, h in (("low", 0.56, 0.07), ("high", 1.27, 0.08)):
        w.append(cube(n + "rail", [0, y, ZB], [0.6, h, 0.075], OAK, round=0.02))
    w.append(cube("stile", [0, 0.91, ZB], [0.055, 0.66, 0.07], OAK, round=0.02))
    for sx in (-1, 1):
        k, x = f"{sx + 1}", sx * 0.1575
        arch = pointed_ring("arch" + k, x, 0.99, 0.095, 0.035, ZB + 0.018, 0.04, OAK3, joints=1)
        arch["children"] = [c for c in arch["children"] if not c["name"].startswith("arch" + k + "j")]  # no joint cuts: carved wood
        w.append(arch)
        for j, dx in enumerate((-0.11, 0.11)):
            w.append(cube(f"jamb{k}{j}", [x + dx, 0.79, ZB + 0.018], [0.034, 0.41, 0.04], OAK3, round=0.02))
        for j, dx in enumerate((-0.04, 0.04)):
            w.append(cube(f"lancet{k}{j}", [x + dx, 0.81, ZB + 0.012], [0.038, 0.36, 0.03], OAK, round=0.05))
        # back face: sunk panels
        w.append(cube("rear" + k, [x, 0.91, ZB - 0.04], [0.2, 0.56, 0.03], OAK2, mode="sub", round=0))
        w.append(cube("rearrib" + k, [x, 0.91, ZB - 0.027], [0.05, 0.6, 0.02], OAK3, round=0.02))
    w.append(cube("cresttop", [0, 1.325, ZB], [0.6, 0.045, 0.095], OAK3, round=0.02))
    for i, (x, h) in enumerate(((-0.2, 0.075), (-0.1, 0.05), (0.0, 0.13), (0.1, 0.05), (0.2, 0.075))):
        w.append(cube(f"crest{i}", [x, 1.345 + h / 2, ZB], [0.065, h, 0.045], OAK, round=0.02))
        w.append(ball(f"crestknob{i}", [x, 1.355 + h, ZB], 0.055, OAK3))
    cush = [cube("cushion", [0, 0.52, 0.04], [0.55, 0.095, 0.46], RED, round=0.45),
            cube("piping", [0, 0.52, 0.04], [0.57, 0.022, 0.48], GOLD, round=0.3)]
    for x in (-0.14, 0.14):
        for z in (-0.07, 0.15):
            cush.append(ball(f"dimple{x}{z}", [x, 0.578, z], 0.045, RED2, mode="sub"))
            cush.append(ball(f"button{x}{z}", [x, 0.556, z], 0.028, GOLD))
    cush = [dict(o, blend=0) for o in cush]
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.7), layer("Accent", cush, 0.9)]}


def brazier():
    R, m = 0.29, []
    for i, a, p in around(4, 1, 0):
        a += 45
        yaw = [0, a, 0]

        def at(r, y):
            return around_point(r, a, y)
        m.append(cube(f"leg{i}", at(R + 0.02, 0.485), [0.055, 0.93, 0.055], IRON, rotate=yaw, round=0.02))
        m.append(cube(f"foot{i}", at(R + 0.055, 0.022), [0.085, 0.044, 0.14], IRON2, rotate=yaw, round=0.02))
        m.append(cube(f"heel{i}", at(R + 0.03, 0.065), [0.072, 0.05, 0.08], IRON, rotate=yaw, round=0.02))
        for j, y in enumerate((0.27, 0.54, 0.86)):
            m.append(cube(f"collar{i}{j}", at(R + 0.02, y), [0.078, 0.06 if j else 0.045, 0.078], IRON2, rotate=yaw, round=0.02))
        m.append(cube(f"spike{i}", at(R + 0.02, 0.985), [0.052, 0.085, 0.052], IRON2, rotate=yaw, cone=0.65, round=0))
        # stretcher from each leg to the ash ring
        m.append(rod(f"stay{i}", at(0.13, 0.27), at(R + 0.02, 0.27), 0.018, IRON))
    for n, y0, y1, r in (("bot", 0.515, 0.565, R + 0.012), ("mid", 0.68, 0.71, R + 0.008), ("top", 0.835, 0.885, R + 0.018)):
        m.append(ring(n, y0, y1, r, r - 0.035, IRON2 if n != "mid" else IRON))
    for i, a, p in around(16, R - 0.008, 0.7):
        if i % 4 != 2:  # the legs stand at 45 degrees
            m.append(cube(f"bar{i}", p, [0.034, 0.33, 0.022], IRON, rotate=[0, a, 0], round=0.02))
            for j, y in enumerate((0.54, 0.86)):
                m.append(ball(f"rivet{i}{j}", around_point(R + 0.02, a, y), 0.028, IRON))
    for i in range(-3, 4):  # grate
        x = i * 0.075
        L = 2 * math.sqrt((R - 0.01) ** 2 - x * x)
        m.append(cube(f"grate{i}", [round(x, 3), 0.545, 0], [0.028, 0.025, round(L, 3)], IRON, round=0))
    m.append(cube("gratecross", [0, 0.535, 0], [0.56, 0.025, 0.035], IRON, round=0))
    m += [ring("ashring", 0.255, 0.285, 0.15, 0.11, IRON2), rod("ashpan", [0, 0.245, 0], [0, 0.265, 0], 0.135, IRON)]

    rng, coals = random.Random(4), [rod("bed", [0, 0.552, 0], [0, 0.72, 0], 0.21, COAL, round=0.15)]
    k = 0
    for y, rad, n in ((0.59, 0.225, 15), (0.66, 0.22, 15), (0.73, 0.21, 14), (0.775, 0.15, 10), (0.82, 0.075, 5), (0.84, 0.0, 1)):
        for i in range(n):
            a = 2 * math.pi * i / n + y * 9
            s = rng.uniform(0.075, 0.11)
            c = rng.choice((COAL, COAL, COAL2, COAL2, EMBER, EMBER2))
            coals.append(cube(f"coal{k}", [round(rad * math.sin(a), 3), round(y + rng.uniform(-0.01, 0.015), 3), round(rad * math.cos(a), 3)],
                              [round(s, 3), round(s * 0.75, 3), round(s * 0.9, 3)], c,
                              rotate=[rng.randint(-30, 30), rng.randint(0, 90), rng.randint(-30, 30)], round=0.12))
            k += 1
    coals = [dict(o, blend=0) for o in coals]
    return {"layers": [metal(m), layer("Accent", coals, 0.9)]}


def candelabrum():
    m = []
    for i, a in enumerate((-90, 30, 150)):
        # forged quarter-circle leg (flat bar) with a pad foot and a rivet
        leg = group(f"arc{i}", [rod("o", [0.03, 0.02, -0.022], [0.03, 0.02, 0.022], 0.345, IRON),
                                rod("i", [0.03, 0.02, -0.1], [0.03, 0.02, 0.1], 0.295, IRON, mode="sub"),
                                cube("k", [0.23, 0.22, 0], [0.4, 0.4, 0.2], IRON, mode="intersect", round=0)], rotate=[0, a, 0])
        m.append(leg)

        def at(r, y):
            t = math.radians(a)
            return [round(r * math.cos(t), 4), y, round(-r * math.sin(t), 4)]
        m.append(rod(f"pad{i}", at(0.355, 0.0), at(0.355, 0.04), 0.055, IRON2, round=0.1))
        m.append(ball(f"footriv{i}", at(0.355, 0.042), 0.04, IRON))
    m += [cube("stem", [0, 0.66, 0], [0.055, 0.78, 0.055], IRON, rotate=[0, 0, 0], round=0.02),
          rod("hub", [0, 0.25, 0], [0, 0.37, 0], 0.05, IRON2, round=0.08),
          turned("drop", 0, 0, 0.15, [(0.0, 0), (0.038, 0.04), (0.02, 0.07), (0.03, 0.11)], IRON),
          turned("knop", 0, 0, 0.66, [(0.033, 0), (0.07, 0.045), (0.07, 0.065), (0.033, 0.11)], IRON2)]
    for j, y in enumerate((0.385, 0.645, 0.785, 1.0)):
        m.append(rod(f"collar{j}", [0, y - 0.016, 0], [0, y + 0.016, 0], 0.048, IRON2, round=0.1))
    m.append(cube("crossbar", [0, 1.02, 0], [0.62, 0.045, 0.05], IRON, round=0.02))
    for sx in (-1, 1):  # scroll brace: quarter ring under each arm
        k = f"{sx + 1}"
        cx, cy = sx * 0.25, 0.79
        m.append(group("brace" + k, [rod("o" + k, [cx, cy, -0.018], [cx, cy, 0.018], 0.235, IRON2),
                                     rod("i" + k, [cx, cy, -0.1], [cx, cy, 0.1], 0.2, IRON2, mode="sub"),
                                     cube("k" + k, [sx * 0.125, 0.915, 0], [0.25, 0.25, 0.2], IRON2, mode="intersect", round=0)]))
        m.append(cube("clip" + k, [sx * 0.25, 1.02, 0], [0.04, 0.066, 0.07], IRON2, round=0.02))
        m.append(ball("end" + k, [sx * 0.315, 1.02, 0], 0.062, IRON2))
    wax = []
    for i, (x, base, h) in enumerate(((-0.27, 1.04, 0.17), (0.0, 1.11, 0.2), (0.27, 1.04, 0.14))):
        if x == 0:
            m.append(cube("riser", [0, 1.065, 0], [0.045, 0.09, 0.045], IRON, round=0.02))
        m.append(turned(f"neck{i}", x, 0, base - 0.005, [(0.025, 0), (0.035, 0.015), (0.075, 0.035)], IRON))
        m.append(group(f"pan{i}", [rod("o", [x, base + 0.025, 0], [x, base + 0.06, 0], 0.09, IRON2, round=0.05),
                                   rod("i", [x, base + 0.042, 0], [x, base + 0.1, 0], 0.072, IRON2, mode="sub", round=0)]))
        m.append(group(f"socket{i}", [rod("o", [x, base + 0.035, 0], [x, base + 0.085, 0], 0.052, IRON, round=0.05),
                                      rod("i", [x, base + 0.05, 0], [x, base + 0.12, 0], 0.036, IRON, mode="sub", round=0)]))
        y0, top = base + 0.045, base + 0.06 + h
        wax += [rod(f"candle{i}", [x, y0, 0], [x, top, 0], 0.04, WAX, round=0.1),
                ball(f"melt{i}", [x, top + 0.012, 0], [0.058, 0.03, 0.058], WAX, mode="sub")]
        for j, (a, d) in enumerate(((20, 0.07), (150, 0.045), (265, 0.095))):
            t = math.radians(a + 70 * i)
            px, pz = round(x + 0.038 * math.sin(t), 4), round(0.038 * math.cos(t), 4)
            wax.append(rod(f"drip{i}{j}", [px, round(top - d, 4), pz], [px, round(top - 0.004, 4), pz], 0.014, WAX2, round=1))
    wax = [dict(o, blend=0) for o in wax]
    return {"layers": [metal(m), layer("Accent", wax, 0.6)]}


if __name__ == "__main__":
    for d, f in (("furniture/throne_chair", throne), ("lighting/brazier_fire", brazier), ("lighting/candelabrum", candelabrum)):
        json.dump(f(), open(ROOT_M / "props" / d / "candidates" / "c01.json", "w"), indent=1)
