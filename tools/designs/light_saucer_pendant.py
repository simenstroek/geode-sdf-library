"""Classic futurism lighting: saucer pendant, pylon light cluster, boomerang wall sconce.
python tools/designs/light_saucer_pendant.py light_saucer_pendant light_pylon_cluster light_wall_boomerang"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
WH, CR, TQ, CO, YL, GL, DTQ = "#f6f5ef", "#dfe4e7", "#38c4bc", "#ff7a60", "#ffd23a", "#fff1c0", "#1f9e98"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.02)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def cyl(n, at, r, h, col, **k):
    k.setdefault("round", 0.0)
    return {"name": n, "brush": "cylinder", "at": [R(v) for v in at], "size": [R(2 * r), R(h), R(2 * r)], "color": col, "blend": 0, **k}


def ball(n, at, d, col, **k):
    return {"name": n, "brush": "sphere", "at": [R(v) for v in at], "size": [R(d)] * 3, "color": col, "blend": 0, **k}


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": list(at), "profile": prof, "color": col, "blend": 0, **k}


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def ring_pts(n, r, y, k, off=0):
    return [(i, r * math.cos(math.radians(off + 360 * i / k)), y, r * math.sin(math.radians(off + 360 * i / k)), off + 360 * i / k) for i in range(k)]


def pendant():
    M, G, P, A = [], [], [], []
    # white shell
    P += [lathe("shell", [0, 0.3, 0], [[0, -0.16], [0.5, -0.155], [0.56, -0.12], [0.575, -0.05], [0.5, 0.04], [0.32, 0.11], [0.24, 0.15], [0.24, 0.2]], WH),
          cyl("hub", [0, 0.51, 0], 0.2, 0.06, WH, round=0.15)]
    # glass lens bowl under it
    G += [lathe("lens", [0, 0.1, 0], [[0, -0.09], [0.25, -0.075], [0.4, -0.03], [0.46, 0.0], [0.46, 0.06]], GL)]
    # chrome rim ring, stout, with step
    M += [cyl("rim", [0, 0.155, 0], 0.575, 0.1, CR, round=0.12), cyl("rimlip", [0, 0.1, 0], 0.5, 0.04, CR, round=0.1),
          cyl("boss", [0, 0.015, 0], 0.11, 0.05, CR, round=0.2), cyl("bosscap", [0, 0.0, 0], 0.06, 0.03, CR, round=0.1)]
    # underside notches in rim (sub) and coral studs
    for i, x, y, z, a in ring_pts("n", 0.54, 0.105, 12):
        M.append(c(f"nt{i}", [x, 0.1, z], [0.07, 0.06, 0.07], CR, mode="sub", rotate=[0, -a, 0], round=0))
    for i, x, y, z, a in ring_pts("s", 0.54, 0.1, 12):
        A.append(ball(f"stud{i}", [x, 0.105, z], 0.06, CO))
    # turquoise flange band + yellow top studs
    A += [cyl("band", [0, 0.31, 0], 0.585, 0.045, TQ, round=0.15), cyl("band2", [0, 0.26, 0], 0.575, 0.022, YL, round=0.2)]
    for i, x, y, z, a in ring_pts("t", 0.34, 0.395, 8):
        A.append(ball(f"top{i}", [x, 0.4, z], 0.07, YL))
    # stem: collar, neck, ceiling plate with bolts and cross grooves
    M += [cyl("collar", [0, 0.545, 0], 0.26, 0.05, CR, round=0.15), cyl("neck", [0, 0.57, 0], 0.17, 0.06, CR, round=0.1),
          c("plate", [0, 0.585, 0], [0.5, 0.03, 0.5], CR, round=0.1)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(cyl(f"bolt{sx}{sz}", [sx * 0.2, 0.6, sz * 0.2], 0.03, 0.02, CR, round=0.2))
    for sx in (-1, 1):
        M.append(c(f"gro{sx}", [sx * 0.1, 0.595, 0], [0.04, 0.02, 0.44], CR, mode="sub", round=0))
    return module([("Metal", 0.2, 0.9, M), ("Plastic", 0.35, 0, P), ("Glass", 0.1, 0, G), ("Accent", 0.4, 0, A)])


def pylon():
    M, G, P, A = [], [], [], []
    # stepped white base with turquoise plinth corners
    P += [c("b1", [0, 0.1, 0], [0.96, 0.2, 0.96], WH, round=0.03), c("b2", [0, 0.26, 0], [0.8, 0.12, 0.8], WH, round=0.03),
          c("b3", [0, 0.38, 0], [0.62, 0.12, 0.62], WH, round=0.04)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            A.append(c(f"foot{sx}{sz}", [sx * 0.34, 0.235, sz * 0.34], [0.24, 0.07, 0.24], TQ, round=0.1))
            M.append(cyl(f"anch{sx}{sz}", [sx * 0.4, 0.205, sz * 0.4], 0.035, 0.02, CR, round=0.2))
    # panel grooves on base faces (all four sides)
    for s in (-1, 1):
        P.append(c(f"g1x{s}", [0, 0.1, s * 0.48], [0.6, 0.06, 0.04], WH, mode="sub", round=0))
        P.append(c(f"g1z{s}", [s * 0.48, 0.1, 0], [0.04, 0.06, 0.6], WH, mode="sub", round=0))
    # shaft: white tapering waist pieces between lamps, chrome core
    M += [cyl("core", [0, 2.1, 0], 0.11, 3.4, CR, round=0.05)]
    P += [lathe("shaft0", [0, 0.8, 0], [[0.0, -0.3], [0.24, -0.29], [0.22, 0.0], [0.19, 0.3]], WH)]
    ys = (1.5, 2.4, 3.3)
    for i, y in enumerate(ys):
        d = 0.66 - 0.05 * i
        G += [ball(f"lamp{i}", [0, y, 0], d, GL)]
        for sgn, nm in ((-1, "lo"), (1, "hi")):
            cy = y + sgn * (d / 2 + 0.01)
            M += [cyl(f"col{nm}{i}", [0, cy, 0], 0.27, 0.1, CR, round=0.2), cyl(f"cl{nm}{i}", [0, cy + sgn * 0.065, 0], 0.2, 0.04, CR, round=0.2)]
        # equator belt through the glass ball: accent ring in cycle colours
        A.append(cyl(f"belt{i}", [0, y, 0], d / 2 + 0.015, 0.045, (CO, YL, TQ)[i], round=0.2))
    P += [lathe("waist1", [0, 1.95, 0], [[0.0, -0.2], [0.2, -0.19], [0.16, 0.0], [0.2, 0.19], [0.0, 0.2]], WH),
          lathe("waist2", [0, 2.85, 0], [[0.0, -0.2], [0.2, -0.19], [0.16, 0.0], [0.2, 0.19], [0.0, 0.2]], WH)]
    # top: white cap dome, chrome finial
    P += [lathe("cap", [0, 3.82, 0], [[0.0, -0.1], [0.26, -0.09], [0.26, -0.05], [0.16, 0.05], [0.0, 0.12]], WH)]
    M += [ball("fin", [0, 4.0, 0], 0.18, CR), cyl("fincol", [0, 3.92, 0], 0.08, 0.06, CR, round=0.2)]
    # turquoise fins at the shaft base, four sides, chunky
    for i, (dx, dz, rot) in enumerate(((0.3, 0, 0), (-0.3, 0, 0), (0, 0.3, 90), (0, -0.3, 90))):
        A.append(c(f"fin{i}", [dx, 0.76, dz], [0.2, 0.6, 0.1] if rot == 0 else [0.1, 0.6, 0.2], TQ, round=0.2))
        A.append(c(f"finc{i}", [dx, 1.08, dz], [0.14, 0.06, 0.1] if rot == 0 else [0.1, 0.06, 0.14], YL, round=0.2))
    return module([("Metal", 0.2, 0.9, M), ("Glass", 0.1, 0, G), ("Plastic", 0.35, 0, P), ("Accent", 0.4, 0, A)])


def boomerang():
    M, G, P, A = [], [], [], []
    ay, L, ang = 0.15, 0.44, 40
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for s, k in ((1, "r"), (-1, "l")):
        rot = [0, 0, s * ang]
        mid = (s * ca * L / 2, ay + sa * L / 2)
        tip = (s * ca * L, ay + sa * L)
        P += [c("pl" + k, [mid[0], mid[1], -0.115], [L + 0.1, 0.26, 0.07], WH, rotate=rot, round=0.15),
              c("pr" + k, [mid[0], mid[1], -0.17], [L - 0.08, 0.1, 0.03], WH, rotate=rot, round=0.1)]
        # wall-side detail: two recessed grooves along the arm and a keyhole pad
        P += [c("gr" + k, [mid[0], mid[1], -0.17], [L - 0.2, 0.035, 0.04], WH, rotate=rot, mode="sub", round=0)]
        for j, f in enumerate((0.3, 0.8)):
            q = (s * ca * L * f, ay + sa * L * f)
            P.append(cyl(f"key{k}{j}", [q[0], q[1], -0.17], 0.04, 0.1, WH, rotate=[90, 0, 0], mode="sub", round=0))
            M.append(cyl(f"kb{k}{j}", [q[0], q[1], -0.2], 0.03, 0.04, CR, round=0.2, rotate=[90, 0, 0]))
        M += [c("fr" + k, [mid[0], mid[1], 0.02], [L + 0.08, 0.2, 0.2], CR, rotate=rot, round=0.15),
              c("sl" + k, [mid[0], mid[1], 0.09], [L - 0.08, 0.1, 0.1], CR, rotate=rot, mode="sub", round=0)]
        G += [c("gl" + k, [mid[0], mid[1], 0.07], [L - 0.1, 0.1, 0.14], GL, rotate=rot, round=0.15)]
        A += [cyl("cap" + k, [tip[0], tip[1], 0.0], 0.12, 0.3, CO, rotate=[90, 0, 0], round=0.1, **{}) if False else
              {"name": "cap" + k, "brush": "cylinder", "at": [R(tip[0]), R(tip[1]), 0.0], "size": [0.26, 0.2, 0.26], "rotate": [90, 0, 0], "color": CO, "round": 0.2, "blend": 0},
              c("capi" + k, [tip[0], tip[1], 0.1], [0.12, 0.12, 0.06], YL, round=0.4)]
    P += [{"name": "apexp", "brush": "cylinder", "at": [0, ay, -0.115], "size": [0.34, 0.07, 0.34], "rotate": [90, 0, 0], "color": WH, "round": 0.1, "blend": 0}]
    M += [{"name": "apexf", "brush": "cylinder", "at": [0, ay, 0.02], "size": [0.32, 0.2, 0.32], "rotate": [90, 0, 0], "color": CR, "round": 0.1, "blend": 0}]
    A += [{"name": "apexa", "brush": "cylinder", "at": [0, ay, 0.12], "size": [0.2, 0.06, 0.2], "rotate": [90, 0, 0], "color": TQ, "round": 0.2, "blend": 0},
          {"name": "apexb", "brush": "cylinder", "at": [0, ay, 0.15], "size": [0.1, 0.04, 0.1], "rotate": [90, 0, 0], "color": YL, "round": 0.2, "blend": 0}]
    return module([("Metal", 0.2, 0.9, M), ("Plastic", 0.35, 0, P), ("Glass", 0.1, 0, G), ("Accent", 0.4, 0, A)])


T = {"light_saucer_pendant": pendant, "light_pylon_cluster": pylon, "light_wall_boomerang": boomerang}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = next(ROOT.glob(f"classic_futurism/props/lighting/{name}/candidates"))
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
