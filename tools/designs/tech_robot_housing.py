"""Classic futurism batch 91: robot statue, radar dish, atom sculpture.
    python tools/designs/tech_robot_housing.py [robot|radar|atom] [cNN]   -> writes candidates/cNN.json
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2] / "classic_futurism" / "props" / "tech"
WH, TQ, CO, YE, CH, CH2, GL = "#f7f6f0", "#2fc4c0", "#ff6f5e", "#ffd23f", "#eef2f4", "#d6dde1", "#8fe3f0"


def cube(n, at, size, c, **k):
    return {"name": n, "brush": "cube", "at": at, "size": size, "color": c, "round": k.pop("round", 0.02), "blend": 0, **k}


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "round": k.pop("round", 0.02), "blend": 0, **k}


def ball(n, at, d, c, **k):
    return {"name": n, "brush": "sphere", "at": at, "size": d, "color": c, "blend": 0, **k}


def lathe(n, at, prof, c, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": c, "blend": 0, **k}


def group(n, kids, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}


def layer(n, s, rough=0.4, metal=0.0):
    return {"name": n, "roughness": rough, "metallic": metal, "shapes": s}


def around(n, r, y, a0=0):
    for i in range(n):
        a = a0 + 360 * i / n
        yield i, a, [round(r * math.sin(math.radians(a)), 4), y, round(r * math.cos(math.radians(a)), 4)]


def robot():
    P, M, G = [], [], []
    for s in (-1, 1):
        x = 0.31 * s
        M.append(cube(f"tread{s}", [x, 0.16, 0], [0.26, 0.32, 0.86], CH2, round=0.3))
        for j in range(6):  # tread lugs
            M.append(cube(f"lug{s}{j}", [x + 0.12 * s, 0.16, -0.34 + 0.136 * j], [0.07, 0.26, 0.05], CH2, mode="sub", round=0))
        for z in (-0.28, 0.28):  # hubcaps
            P.append(rod(f"hub{s}{z}", [x + 0.12 * s, 0.16, z], [x + 0.17 * s, 0.16, z], 0.075, CO))
        P.append(cube(f"fend{s}", [x, 0.335, 0], [0.26, 0.03, 0.86], TQ, round=0.01))
        # arm
        P.append(rod(f"arm{s}", [0.38 * s, 1.1, 0], [0.38 * s, 0.74, 0], 0.088, WH, round=0.1))
        P.append(ball(f"shoulder{s}", [0.38 * s, 1.1, 0], 0.27, WH))
        P.append(cube(f"hand{s}", [0.38 * s, 0.64, 0.02], [0.2, 0.2, 0.22], CO, round=0.3))
        P.append(cube(f"handslot{s}", [0.38 * s, 0.6, 0.13], [0.04, 0.14, 0.05], CO, mode="sub", round=0))
        for nm, y in (("elbow", 0.9), ("wrist", 0.76)):
            M.append(rod(f"{nm}{s}", [0.38 * s, y - 0.035, 0], [0.38 * s, y + 0.035, 0], 0.115, CH))
        P.append(rod(f"ear{s}", [0.3 * s, 1.5, 0], [0.37 * s, 1.5, 0], 0.1, CO))
        P.append(rod(f"earc{s}", [0.36 * s, 1.5, 0], [0.4 * s, 1.5, 0], 0.05, TQ))
    P += [cube("hip", [0, 0.37, 0], [0.76, 0.12, 0.64], WH, round=0.15),
          cube("hipstripe", [0, 0.37, 0], [0.78, 0.04, 0.66], TQ, round=0.01),
          cube("torso", [0, 0.8, 0], [0.58, 0.76, 0.5], WH, round=0.1),
          cube("shbar", [0, 1.12, 0], [0.74, 0.14, 0.34], WH, round=0.15),
          cube("chest_recess", [0, 0.84, 0.25], [0.4, 0.34, 0.06], WH, mode="sub", round=0),
          cube("chest_plate", [0, 0.84, 0.235], [0.36, 0.3, 0.04], CO, round=0.05),
          cube("bar", [0, 0.58, 0.25], [0.4, 0.07, 0.03], YE, round=0.2),
          cube("bar2", [0, 1.0, 0.255], [0.4, 0.05, 0.03], TQ, round=0.2)]
    for i, x in enumerate((-0.11, 0, 0.11)):
        P.append(rod(f"btn{i}", [x, 0.84, 0.24], [x, 0.84, 0.285], 0.04, (YE, TQ, WH)[i], axis=None) if False else
                 {"name": f"btn{i}", "brush": "cylinder", "axis": "z", "at": [x, 0.84, 0.27], "size": [0.08, 0.05, 0.08], "color": (YE, TQ, WH)[i], "round": 0.1, "blend": 0})
    # back pack with grille
    P.append(cube("pack", [0, 0.85, -0.33], [0.44, 0.52, 0.16], WH, round=0.12))
    for k in range(5):
        P.append(cube(f"grille{k}", [0, 0.7 + 0.09 * k, -0.41], [0.32, 0.04, 0.05], WH, mode="sub", round=0))
    P.append(cube("packband", [0, 0.64, -0.33], [0.46, 0.05, 0.18], TQ, round=0.1))
    # side vents of torso above hip, between arms
    for k in range(3):
        P.append(cube(f"vent{k}", [0, 0.6 + 0.12 * k, 0], [0.62, 0.035, 0.1], WH, mode="sub", round=0, mirror="z") if False else
                 cube(f"vent{k}", [0, 0.58 + 0.13 * k, 0.0], [0.62, 0.04, 0.12], WH, mode="sub", round=0))
    # neck and head
    M.append(rod("neck", [0, 1.17, 0], [0, 1.3, 0], 0.15, CH))
    M.append(rod("headring", [0, 1.27, 0], [0, 1.33, 0], 0.33, CH))
    P.append(lathe("head", [0, 1.49, 0], [[0.3, -0.18], [0.31, -0.1], [0.305, 0.0], [0.26, 0.1], [0.16, 0.17], [0.0, 0.21]], WH))
    P.append(cube("slot", [0, 1.46, 0.27], [0.44, 0.13, 0.15], WH, mode="sub", round=0.15))
    G.append(cube("visor", [0, 1.46, 0.27], [0.42, 0.11, 0.13], GL, round=0.15))
    P.append(rod("stripe", [0, 1.33, 0], [0, 1.38, 0], 0.325, YE))
    P.append(rod("post", [0, 1.65, 0], [0, 1.8, 0], 0.05, CH2))
    P.append(ball("tip", [0, 1.84, 0], 0.14, CO))
    return {"layers": [layer("Plastic", P, 0.35), layer("Metal", M, 0.2, 0.7), layer("Glass", G, 0.1)]}


def dish_frame(shapes, name):
    return group(name, shapes, at=[0, 1.5, 0.22], rotate=[40, 0, 0])


def radar():
    z0 = -0.16
    P = [rod("base", [0, 0, z0], [0, 0.22, z0], 0.62, WH, round=0.12),
         rod("step", [0, 0.22, z0], [0, 0.34, z0], 0.5, TQ, round=0.1),
         rod("mast", [0, 0.4, z0], [0, 1.15, z0], 0.17, WH, round=0.05),
         rod("band1", [0, 0.62, z0], [0, 0.72, z0], 0.215, CO, round=0.1),
         rod("band2", [0, 0.92, z0], [0, 0.98, z0], 0.2, YE, round=0.1),
         lathe("flare", [0, 0.54, z0], [[0.34, -0.14], [0.27, -0.06], [0.2, 0.04], [0.17, 0.14]], WH)]
    for i, a, p in around(12, 0.62, 0.11):
        P.append(cube(f"notch{i}", [p[0], p[1], p[2] + z0], [0.07, 0.14, 0.09], WH, rotate=[0, a, 0], mode="sub", round=0))
    M = [rod("topring", [0, 0.34, z0], [0, 0.43, z0], 0.4, CH, round=0.1),
         rod("pivot", [0, 1.15, z0], [0, 1.2, z0], 0.2, CH)]
    # dish
    dp = [lathe("dishbody", [0, 0, 0], [[0.0, -0.4], [0.22, -0.36], [0.45, -0.22], [0.64, -0.06], [0.7, 0.1]], WH),
          ball("bowl", [0, 1.07, 0], 2.4, TQ, mode="sub"),
          rod("feedbase", [0, -0.13, 0], [0, 0.0, 0], 0.13, YE),
          rod("horn", [0, 0.0, 0], [0, 0.5, 0], 0.06, WH, round=0.1),
          ball("hornball", [0, 0.56, 0], 0.2, CO)]
    for i, a, p in around(8, 0.4, -0.3):  # back ribs
        pass
    dm = [group("ring", [rod("ro", [0, -0.04, 0], [0, 0.16, 0], 0.76, CH, round=0.2),
                         rod("ri", [0, -0.1, 0], [0, 0.3, 0], 0.64, CH, mode="sub", round=0)]),
          rod("hub", [0, -0.62, 0], [0, -0.3, 0], 0.17, CH),
          ball("knuckle", [0, -0.62, 0], 0.46, CH),
          rod("backring", [0, -0.3, 0], [0, -0.24, 0], 0.4, CH)]
    # bolts around the rim lip
    for i, a, p in around(10, 0.7, 0.16):
        dm.append(ball(f"bolt{i}", [p[0], 0.165, p[2]], 0.09, YE))
    for i, a, p in around(6, 0.5, -0.2):
        dp.append(cube(f"rib{i}", [p[0], -0.26, p[2]], [0.06, 0.1, 0.22], TQ, rotate=[0, a, 0], mode="sub", round=0))
    return {"layers": [layer("Plastic", P + [dish_frame(dp, "dishp")], 0.3),
                       layer("Metal", M + [dish_frame(dm, "dishm")], 0.2, 0.7)]}


def atom(tilt=55):
    cy, R, tube = 1.95, 0.85, 0.09
    M = [ball("nucleus", [0, cy, 0], 1.0, CH),
         rod("column", [0, 0.1, 0], [0, cy - 0.1, 0], 0.17, CH),
         ball("hubball", [0, 1.1, 0], 0.62, CH),
         rod("collar", [0, 1.45, 0], [0, 1.57, 0], 0.26, CH),
         lathe("cone", [0, 0.2, 0], [[0.3, -0.1], [0.24, 0.0], [0.17, 0.1]], CH)]
    A = [rod("collar2", [0, 1.3, 0], [0, 1.4, 0], 0.22, TQ)]
    for i, a, p in around(3, 0.78, 0.0):
        q = [round(p[0] * 0.12 / 0.78, 4), 1.15, round(p[2] * 0.12 / 0.78, 4)]
        M.append(rod(f"leg{i}", [p[0], 0.1, p[2]], q, 0.12, CH, round=0.1))
        M.append(rod(f"foot{i}", [p[0], 0, p[2]], [p[0], 0.1, p[2]], 0.17, CH2, round=0.1))
        A.append(rod(f"footcap{i}", [p[0], 0.1, p[2]], [p[0], 0.15, p[2]], 0.12, CO))
    cols, ecols = (TQ, CO, YE), (YE, TQ, CO)
    for k in range(3):
        phi = 120 * k
        M.append(group(f"spoke{k}", [rod("sp", [0.0, 0, 0], [R, 0, 0], 0.08, CH, round=0.1)], at=[0, cy, 0], rotate=[0, phi, 0]))
        A.append(group(f"orbit{k}", [group("t", [
            {"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": R, "minor": tube, "color": cols[k], "blend": 0.03},
            ball("e1", [0, 0, R], 0.28, ecols[k]), ball("e2", [-R, 0, 0], 0.22, ecols[k])], rotate=[tilt, 0, 0])],
            at=[0, cy, 0], rotate=[0, phi, 0]))
    return {"layers": [layer("Metal", M, 0.2, 0.7), layer("Accent", A, 0.3)]}


T = {"robot": ("tech_robot_housing", robot), "radar": ("tech_radar_dish", radar), "atom": ("tech_atom_sculpture", atom)}
if __name__ == "__main__":
    which = sys.argv[1:2] or list(T)
    name = sys.argv[2] if len(sys.argv) > 2 else "c01"
    for w in which:
        tid, f = T[w]
        p = ROOT / tid / "candidates"
        p.mkdir(exist_ok=True)
        json.dump(f(), open(p / f"{name}.json", "w"), indent=1)
        print("wrote", p / f"{name}.json")
