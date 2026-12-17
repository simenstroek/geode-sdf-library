"""Japanese fuigo bellows, bonsho bell, komainu.
    python tools/designs/fuigo_bellows.py fuigo|bonsho|komainu   -> writes the next free candidates/cNN.json
"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from med_lib import group
from hand_batch4 import cube, rod, ball, layer
from render import ROOT

ROOT_J = ROOT / "japanese"
OAK, OAK2, OAK3 = "#8a6640", "#9c7750", "#6b4a2b"
CLAY, STN, STN2, COAL, IRON = "#b49a78", "#7a7870", "#8d8a80", "#2e2b29", "#4a4a4e"
BRZ, BRZ2 = "#6a5a3a", "#7d6c47"
LION, LION2 = "#a8a399", "#bab5a9"


def cut(n, at, size, **k):
    return cube(n, at, size, "#222222", mode="sub", round=0, **k)


def lathe(n, at, prof, c, **k):
    return {"name": n, "brush": "lathe", "at": at, "profile": prof, "color": c, **k}


def fuigo():
    w, p, s, m = [], [], [], []
    PL = 0.15
    # plank base on two sleepers
    w += [cube("plank", [0, 0.11, 0], [1.5, 0.08, 0.8], OAK2, round=0.01), cut("j1", [0, 0.15, 0.13], [1.54, 0.03, 0.012]), cut("j2", [0, 0.15, -0.13], [1.54, 0.03, 0.012])]
    for x in (-0.6, 0.6):
        w.append(cube(f"sleeper{x}", [x, 0.035, 0], [0.12, 0.07, 0.84], OAK3, round=0.01))
    # two trestles with an arched cut-out
    for x in (-0.55, 0.05):
        w += [cube(f"tr{x}", [x, 0.24, 0], [0.12, 0.18, 0.4], OAK3, round=0.01), cut(f"arch{x}", [x, 0.19, 0], [0.2, 0.1, 0.2]), cut(f"nick{x}", [x, 0.335, 0], [0.2, 0.03, 0.24])]
    # bellows box, cleats, end plates
    w += [cube("box", [-0.25, 0.46, 0], [0.9, 0.26, 0.28], OAK, round=0.012),
          cut("lidgap", [-0.25, 0.592, 0], [0.92, 0.012, 0.012]), cut("slot", [-0.25, 0.59, 0], [0.5, 0.03, 0.09]),
          cut("seam1", [-0.25, 0.46, 0.141], [0.92, 0.012, 0.012]), cut("seam2", [-0.25, 0.46, -0.141], [0.92, 0.012, 0.012]),
          cube("endL", [-0.72, 0.46, 0], [0.06, 0.30, 0.32], OAK3, round=0.01), cube("endR", [0.22, 0.46, 0], [0.06, 0.30, 0.32], OAK3, round=0.01)]
    for x in (-0.5, -0.25, 0.0):
        w.append(cube(f"cleat{x}", [x, 0.46, 0], [0.05, 0.3, 0.31], OAK3, round=0.01))
    # piston rod, guide boss, T handle
    w += [rod("guide", [-0.75, 0.46, 0], [-0.69, 0.46, 0], 0.075, OAK3, round=0.01), rod("pistonrod", [-0.69, 0.46, 0], [-0.87, 0.46, 0], 0.036, OAK2, round=0.01),
          cube("thandle", [-0.9, 0.46, 0], [0.07, 0.07, 0.36], OAK3, round=0.015), cube("hdlblock", [-0.87, 0.46, 0], [0.06, 0.1, 0.09], OAK3, round=0.01)]
    # iron straps and spout pipe
    m += [cube("strapA", [-0.6, 0.46, 0], [0.025, 0.325, 0.33], IRON, round=0.005), cube("strapB", [0.12, 0.46, 0], [0.025, 0.325, 0.33], IRON, round=0.005),
          rod("spout", [0.2, 0.46, 0], [0.47, 0.37, 0], 0.04, IRON, round=0.01), rod("spoutring", [0.25, 0.445, 0], [0.285, 0.433, 0], 0.052, IRON, round=0.01)]
    # clay forge trough with basin and charcoal
    p += [cube("trough", [0.55, 0.255, 0], [0.42, 0.21, 0.42], CLAY, round=0.02), cut("basin", [0.57, 0.33, 0], [0.3, 0.14, 0.3]),
          cut("lip", [0.55, 0.36, 0], [0.44, 0.03, 0.04]), cut("tuyere", [0.345, 0.37, 0], [0.06, 0.06, 0.06]),
          cube("rimF", [0.55, 0.37, 0.19], [0.42, 0.04, 0.05], CLAY, round=0.01), cube("rimB", [0.55, 0.37, -0.19], [0.42, 0.04, 0.05], CLAY, round=0.01)]
    for i, (x, z, r) in enumerate(((0.5, 0.05, 20), (0.6, -0.06, 50), (0.55, 0.1, 80), (0.64, 0.08, 10), (0.48, -0.08, 35), (0.6, 0.0, 65))):
        s.append(cube(f"coal{i}", [x, 0.3, z], [0.07, 0.05, 0.06], COAL, rotate=[r, r * 2, 0], round=0.01))
    # stone anvil block
    s += [cube("anvil", [0.55, 0.255, 0.32], [0.24, 0.21, 0.2], STN, round=0.025), cut("wear", [0.55, 0.37, 0.32], [0.12, 0.03, 0.1], rotate=[0, 12, 0]),
          cube("anvilfoot", [0.55, 0.17, 0.32], [0.3, 0.04, 0.26], STN2, round=0.01)]
    return {"layers": [layer("Wood", w, 0.8), layer("Plaster", p, 0.95), layer("Stone", s, 0.9), layer("Metal", m, 0.5)]}


PROF = [[0.55, -0.725], [0.535, -0.68], [0.49, -0.45], [0.46, -0.1], [0.43, 0.25], [0.39, 0.5], [0.3, 0.65], [0.2, 0.71], [0.0, 0.725]]
BY, BH = 0.85, 1.45   # mouth height, bell height


def r_at(h):  # outer radius at height h above the mouth (piecewise, plus a hair under the true curve)
    ys = [BH / 2 * 0 + q[1] + 0.725 for q in PROF]
    for (y0, y1), (a, b) in zip(zip(ys, ys[1:]), zip(PROF, PROF[1:])):
        if y0 <= h <= y1:
            return a[0] + (b[0] - a[0]) * (h - y0) / (y1 - y0) - 0.005
    return PROF[-1][0]


def bonsho():
    mt, w, st = [], [], []
    c = [0, BY + 0.725, 0]
    mt.append(lathe("bell", c, PROF, BRZ))
    # horizontal bands: lip, lower, middle, upper, shoulder
    for n, h0, h1, d in (("lip", 0.0, 0.1, 0.03), ("low", 0.52, 0.58, 0.022), ("mid", 0.88, 0.94, 0.022), ("up", 1.26, 1.32, 0.022), ("sh", 1.36, 1.4, 0.02)):
        r = max(r_at(h0), r_at(h1)) + d
        mt.append({"name": n, "at": [0, 0, 0], "children": [rod(n + "o", [0, BY + h0, 0], [0, BY + h1, 0], r, BRZ2, round=0.008), rod(n + "i", [0, BY + h0 - 1, 0], [0, BY + h1 + 1, 0], r - 0.07, BRZ2, mode="sub")]})
    # four vertical ribs between lower-mid band and up band, and nipple panels
    for k in range(4):
        a = 90 * k
        h0, h1 = 0.58, 1.26
        hm = (h0 + h1) / 2
        r = r_at(hm) + 0.0
        mt.append(cube(f"rib{k}", [round(r * math.sin(math.radians(a)), 4), BY + hm, round(r * math.cos(math.radians(a)), 4)], [0.08, h1 - h0, 0.05], BRZ2, rotate=[0, a, 0], round=0.006))
        pa = a + 45
        for j, (da, dy) in enumerate((i, jj) for i in (-22, 0, 22) for jj in (0.72, 0.92, 1.12)):
            ang = pa + da
            rr = r_at(dy) + 0.003
            mt.append(ball(f"nyu{k}_{j}", [round(rr * math.sin(math.radians(ang)), 4), BY + dy, round(rr * math.cos(math.radians(ang)), 4)], [0.075, 0.075, 0.075], BRZ2))
    # striking seats: lotus discs on +-z (the ribs sit on x/z... the seats go on the rib-free lower body)
    for sz in (1, -1):
        r = r_at(0.32)
        mt += [group(f"lotus{sz}", [rod(f"ld{sz}", [0, BY + 0.32, sz * (r - 0.02)], [0, BY + 0.32, sz * (r + 0.03)], 0.13, BRZ2, round=0.006),
                                    rod(f"lc{sz}", [0, BY + 0.32, sz * (r + 0.02)], [0, BY + 0.32, sz * (r + 0.05)], 0.045, BRZ, round=0.006)]),
               *[ball(f"pet{sz}_{i}", [round(0.09 * math.cos(math.radians(45 * i)), 4), round(BY + 0.32 + 0.09 * math.sin(math.radians(45 * i)), 4), sz * (r + 0.03)], [0.06, 0.06, 0.03], BRZ2) for i in range(8)]]
    # crown and loop (simple heavy loop)
    mt += [rod("crown", [0, BY + BH - 0.04, 0], [0, BY + BH + 0.12, 0], 0.21, BRZ2, round=0.01),
           group("loop", [rod("lo", [0, BY + BH + 0.2, -0.1], [0, BY + BH + 0.2, 0.1], 0.23, BRZ2, round=0.01),
                          rod("li", [0, BY + BH + 0.2, -0.3], [0, BY + BH + 0.2, 0.3], 0.1, BRZ2, mode="sub")]),
           cube("neck", [0, BY + BH + 0.46, 0], [0.18, 0.12, 0.22], BRZ2, round=0.01)]
    mt.append(lathe("hollow", [0, BY + 0.725 + 0.05, 0], [[0.47, -0.8], [0.45, -0.45], [0.4, 0.0], [0.34, 0.45], [0.22, 0.58], [0.0, 0.62]], BRZ, mode="sub"))
    # timber frame
    X, Z = 1.0, 0.45
    for sx in (-1, 1):
        for sz in (-1, 1):
            w += [cube(f"post{sx}{sz}", [sx * X, 1.73, sz * Z], [0.2, 2.94, 0.2], OAK, round=0.012), cube(f"foot{sx}{sz}", [sx * X, 0.3, sz * Z], [0.26, 0.08, 0.26], OAK3, round=0.01)]
        w.append(cube(f"tieZ{sx}", [sx * X, 0.6, 0], [0.14, 0.14, 2 * Z], OAK3, round=0.01))
        for sz in (-1, 1):
            w.append(cube(f"brace{sx}{sz}", [sx * 0.75, 2.62, sz * Z], [0.1, 0.62, 0.14], OAK2, rotate=[0, 0, sx * 45], round=0.01))
    for sz in (-1, 1):
        w += [cube(f"tieX{sz}", [0, 0.6, sz * Z], [2 * X, 0.14, 0.14], OAK3, round=0.01), cube(f"plate{sz}", [0, 3.1, sz * Z], [2.34, 0.2, 0.22], OAK, round=0.012)]
    w += [cube("cross", [0, 2.95, 0], [0.3, 0.3, 1.2], OAK2, round=0.012), cut("hang", [0, 2.8, 0], [0.12, 0.04, 0.5])]
    for sz in (-1, 1):
        w.append(cube(f"cap{sz}", [0, 2.95, sz * 0.62], [0.2, 0.2, 0.08], OAK3, round=0.01))
    # stone base
    st += [cube("base1", [0, 0.07, 0], [2.8, 0.14, 1.5], STN, round=0.01), cube("base2", [0, 0.2, 0], [2.4, 0.12, 1.1], STN2, round=0.01),
           cut("pan1", [0, 0.07, 0.752], [1.8, 0.07, 0.03]), cut("pan2", [0, 0.07, -0.752], [1.8, 0.07, 0.03]),
           cut("pan3", [1.402, 0.07, 0], [0.03, 0.07, 1.0]), cut("pan4", [-1.402, 0.07, 0], [0.03, 0.07, 1.0])]
    return {"layers": [layer("Metal", mt, 0.45), layer("Wood", w, 0.8), layer("Stone", st, 0.9)]}


def komainu():
    P = 0.5
    s = [cube("base", [0, 0.1, 0], [1.0, 0.2, 1.6], LION2, round=0.01), cube("pedestal", [0, 0.35, 0], [0.82, 0.3, 1.42], LION, round=0.01),
         cube("cap", [0, 0.475, 0], [0.88, 0.05, 1.48], LION2, round=0.008)]
    for n, at, sz in (("pf", [0, 0.33, 0.71], [0.5, 0.16, 0.05]), ("pb", [0, 0.33, -0.71], [0.5, 0.16, 0.05]), ("pl", [0.41, 0.33, 0], [0.05, 0.16, 0.9]), ("pr", [-0.41, 0.33, 0], [0.05, 0.16, 0.9])):
        s.append(cut(n, at, sz))
    y = lambda v: round(P + v, 4)
    # body masses
    for sx in (-1, 1):
        s += [ball(f"haunch{sx}", [sx * 0.3, y(0.28), -0.2], [0.34, 0.56, 0.7], LION),
              cube(f"rfoot{sx}", [sx * 0.3, y(0.04), 0.0], [0.26, 0.08, 0.4], LION2, round=0.015),
              cube(f"leg{sx}", [sx * 0.19, y(0.3), 0.38], [0.2, 0.6, 0.22], LION, round=0.03),
              cube(f"ffoot{sx}", [sx * 0.19, y(0.04), 0.46], [0.25, 0.08, 0.34], LION2, round=0.015)]
        for t in (-1, 0, 1):
            s.append(cut(f"toe{sx}{t}", [round(sx * 0.19 + t * 0.07, 3), y(0.04), 0.625], [0.012, 0.1, 0.1]))
        s.append(cut(f"thigh{sx}", [sx * 0.455, y(0.38), -0.22], [0.02, 0.3, 0.36], rotate=[0, 0, 0]))
    s += [cube("back", [0, y(0.55), -0.15], [0.62, 0.55, 0.7], LION, round=0.1), cube("chest", [0, y(0.78), 0.25], [0.6, 0.85, 0.45], LION, round=0.08),
          cube("ruff", [0, y(0.62), 0.48], [0.4, 0.2, 0.12], LION2, round=0.04), cut("chestline", [0, y(0.64), 0.545], [0.34, 0.02, 0.03])]
    # mane: disc behind the head with a ring of cut-in curl discs
    cy = y(1.2)
    s.append(rod("mane", [0, cy, 0.18], [0, cy, 0.36], 0.34, LION, round=0.01))
    # rotate the rods to face +z by building them as z-axis cylinders
    for i in range(10):
        a = math.radians(36 * i + 18)
        x, yy = round(0.28 * math.sin(a), 4), round(cy + 0.28 * math.cos(a), 4)
        s.append(group(f"curl{i}", [rod(f"cb{i}", [x, yy, 0.22], [x, yy, 0.44], 0.095, LION2, round=0.01), rod(f"cg{i}", [x, yy, 0.40], [x, yy, 0.5], 0.062, LION, mode="sub"),
                                    rod(f"cc{i}", [x, yy, 0.38], [x, yy, 0.45], 0.032, LION2, round=0.005)]))
    for i, (x, v) in enumerate(((0.3, 0.9), (-0.3, 0.9))):
        s.append(group(f"sh{i}", [rod(f"sb{i}", [x, y(v), 0.3], [x, y(v), 0.55], 0.1, LION2, round=0.01), rod(f"sg{i}", [x, y(v), 0.5], [x, y(v), 0.6], 0.065, LION, mode="sub"),
                                  rod(f"sc{i}", [x, y(v), 0.46], [x, y(v), 0.54], 0.034, LION2, round=0.005)]))
    # head
    s += [ball("skull", [0, cy + 0.02, 0.45], [0.4, 0.36, 0.42], LION), cube("snout", [0, y(1.17), 0.64], [0.3, 0.18, 0.22], LION, round=0.03),
          cube("jaw", [0, y(1.04), 0.6], [0.3, 0.1, 0.26], LION2, round=0.02)]
    s += [cut("mouth", [0, y(1.1), 0.72], [0.22, 0.07, 0.26]), cut("nostrilL", [0.05, y(1.23), 0.76], [0.03, 0.03, 0.04]), cut("nostrilR", [-0.05, y(1.23), 0.76], [0.03, 0.03, 0.04])]
    for sx in (-1, 1):
        s += [cut(f"eye{sx}", [sx * 0.1, y(1.31), 0.66], [0.06, 0.05, 0.06]),
              cube(f"brow{sx}", [sx * 0.1, y(1.37), 0.63], [0.15, 0.045, 0.1], LION2, rotate=[0, 0, -sx * 14], round=0.01),
              cube(f"ear{sx}", [sx * 0.17, y(1.5), 0.4], [0.08, 0.12, 0.06], LION2, round=0.015),
              cube(f"fang{sx}", [sx * 0.07, y(1.075), 0.66], [0.035, 0.07, 0.035], LION2, round=0.004),
              cube(f"jfang{sx}", [sx * 0.07, y(1.075), 0.7], [0.03, 0.045, 0.03], LION2, round=0.004)]
    s.append(cube("nosebridge", [0, y(1.3), 0.7], [0.09, 0.05, 0.14], LION2, rotate=[-12, 0, 0], round=0.01))
    # curled tail: disc along x with dished faces and flame notches
    tz, ty = -0.52, y(0.82)
    tail = [rod("td", [-0.1, ty, tz], [0.1, ty, tz], 0.3, LION, round=0.012)]
    for sx in (-1, 1):
        tail += [rod(f"tg{sx}", [sx * 0.06, ty, tz], [sx * 0.2, ty, tz], 0.21, LION, mode="sub"), rod(f"tc{sx}", [sx * 0.03, ty, tz], [sx * 0.085, ty, tz], 0.12, LION2, round=0.01)]
    for i in range(6):
        a = math.radians(60 * i + 30)
        tail.append(cut(f"tn{i}", [0, round(ty + 0.3 * math.cos(a), 4), round(tz + 0.3 * math.sin(a), 4)], [0.3, 0.07, 0.07], rotate=[round(math.degrees(a), 2), 0, 0]))
    s.append(group("tail", tail))
    return {"layers": [layer("Stone", s, 0.9)]}


def sharp(shapes):
    for o in shapes:
        o.setdefault("blend", 0)
        if "children" in o:
            sharp(o["children"])
        else:
            o.setdefault("round", 0.02)


if __name__ == "__main__":
    name = sys.argv[1]
    d = ROOT_J / {"fuigo": "props/workshop/fuigo_bellows", "bonsho": "props/religious/bell_bonsho", "komainu": "props/religious/komainu"}[name]
    spec = globals()[name]()
    for l in spec["layers"]:
        sharp(l["shapes"])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0) + 1
    json.dump(spec, open(d / "candidates" / f"c{n:02d}.json", "w"), indent=1)
    print(d / "candidates" / f"c{n:02d}.json")
