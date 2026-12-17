"""Art Deco lighting: ceiling dome, lamp post, ziggurat table lamp.
python tools/designs/light_ceiling_dome.py light_ceiling_dome light_lamp_post light_table_ziggurat"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
IV, IV2, BR, JD, RD, CH, SL, GL, GW = "#f1e8d2", "#dccfae", "#d9aa3c", "#4fb08f", "#c8352c", "#dfe4e7", "#9aa3a8", "#f4f1e6", "#ffe3a0"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def cyl(n, at, r, h, col, **k):
    k.setdefault("round", 0.0)
    return {"name": n, "brush": "cylinder", "at": [R(v) for v in at], "size": [R(2 * r), R(h), R(2 * r)], "color": col, "blend": 0, **k}


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": list(at), "profile": prof, "color": col, "blend": 0, **k}


def grp(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], **k, "children": kids}


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def around(k, off=0):
    return [(i, off + 360 * i / k) for i in range(k)]


def pol(r, a, y):
    return [r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a))]


def dome():
    S, M, G, W = [], [], [], []
    a_, b_, cy = 0.7, 0.42, 0.45
    prof = [[R(a_ * math.cos(math.radians(t))), R(-b_ * math.sin(math.radians(t)))] for t in (90, 80, 65, 50, 35, 20, 8, 0)] + [[0.7, 0.1]]
    G.append(lathe("bowl", [0, cy, 0], prof, GL))
    # glow ring band where dome meets mount, bulbs bulging out of it
    W += [cyl("glowband", [0, cy + 0.08, 0], 0.735, 0.08, GW, round=0.1)]
    for i, a in around(12, 15):
        W.append(c(f"bulb{i}", pol(0.74, a, cy + 0.08), [0.14, 0.14, 0.14], GW, rotate=[0, -a, 0], round=0.4))
    # thick brass meridian ribs: 3 segments per rib, 8 ribs
    for i, a in around(8):
        kids = []
        for j, t in enumerate((70, 42, 16)):
            r, h = a_ * math.cos(math.radians(t)) * 1.02, cy - b_ * math.sin(math.radians(t)) * 1.02
            th = math.degrees(math.atan2(b_ * math.cos(math.radians(t)), a_ * math.sin(math.radians(t))))
            kids.append(c(f"rib{i}{j}", [r, h, 0], [0.3, 0.07, 0.1], BR, rotate=[0, 0, R(th)], round=0.3))
        M.append(grp(f"ribg{i}", kids, rotate=[0, -a, 0]))
    M += [cyl("tip", [0, 0.01, 0], 0.15, 0.1, BR, round=0.2), cyl("tipcap", [0, -0.04, 0], 0.09, 0.05, CH, round=0.3),
          cyl("lowrim", [0, cy + 0.0, 0], 0.76, 0.04, BR, round=0.3)]
    # stepped ivory mount ring above
    S += [cyl("mount1", [0, cy + 0.19, 0], 0.8, 0.14, IV, round=0.05), cyl("mount2", [0, cy + 0.31, 0], 0.66, 0.12, IV2, round=0.05),
          cyl("mount3", [0, cy + 0.42, 0], 0.5, 0.1, IV, round=0.05), cyl("stemboss", [0, cy + 0.54, 0], 0.22, 0.14, IV2, round=0.1)]
    M += [cyl("topband", [0, cy + 0.255, 0], 0.69, 0.04, BR, round=0.3), cyl("stemcap", [0, cy + 0.63, 0], 0.15, 0.06, CH, round=0.2),
          cyl("rimband", [0, cy + 0.12, 0], 0.815, 0.05, BR, round=0.3)]
    # sunburst: radial brass rays on step 2 top, chevron teeth on the outer rim, jade studs
    for i, a in around(16, 11.25):
        M.append(c(f"ray{i}", pol(0.58, a, cy + 0.38), [0.16, 0.05, 0.07], BR, rotate=[0, -a, 0], round=0.3))
        M.append(c(f"ray2{i}", pol(0.43, a, cy + 0.48), [0.12, 0.04, 0.06], BR, rotate=[0, -a, 0], round=0.3))
    for i, a in around(24):
        S.append(c(f"tooth{i}", pol(0.81, a, cy + 0.19), [0.08, 0.12, 0.12], IV2, rotate=[0, -a, 0], round=0.2))
    for i, a in around(8, 22.5):
        W.append(c(f"jstud{i}", pol(0.8, a, cy + 0.255), [0.1, 0.1, 0.1], JD, rotate=[0, -a, 0], round=0.4)) if False else \
            S.append(c(f"jstud{i}", pol(0.805, a, cy + 0.19), [0.08, 0.1, 0.14], JD, rotate=[0, -a, 0], round=0.3))
    return module([("Stone", 0.5, 0, S), ("Metal", 0.2, 0.9, M), ("Glass", 0.3, 0, G), ("Glow", 0.4, 0, W)])


def post():
    S, M, G, W = [], [], [], []
    # stepped base, fluted foot with brass corner pilasters
    S += [c("b1", [0, 0.12, 0], [1.1, 0.24, 1.1], IV, round=0.02), c("b2", [0, 0.36, 0], [0.88, 0.24, 0.88], IV2, round=0.02),
          c("b3", [0, 0.64, 0], [0.68, 0.32, 0.68], IV, round=0.02), c("b4", [0, 0.88, 0], [0.5, 0.16, 0.5], IV2, round=0.02)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            S.append(c(f"pil{sx}{sz}", [sx * 0.55, 0.12, sz * 0.55], [0.2, 0.3, 0.2], SL, round=0.1))
            M.append(c(f"pcap{sx}{sz}", [sx * 0.55, 0.3, sz * 0.55], [0.16, 0.06, 0.16], BR, round=0.3))
    for s in (-1, 1):  # brass inlay bars and jade panels on all four faces of b3
        for d in (-1, 1):
            M += [c(f"barx{s}{d}", [s * 0.345, 0.64, d * 0.2], [0.03, 0.24, 0.06], BR, round=0.3), c(f"barz{s}{d}", [d * 0.2, 0.64, s * 0.345], [0.06, 0.24, 0.03], BR, round=0.3)]
        S.append(c(f"panelx{s}", [s * 0.345, 0.64, 0], [0.03, 0.12, 0.1], JD, round=0.3))
        S.append(c(f"panelz{s}", [0, 0.64, s * 0.345], [0.1, 0.12, 0.03], JD, round=0.3))
    M += [cyl("bandA", [0, 1.0, 0], 0.32, 0.08, BR, round=0.2), cyl("bandA2", [0, 1.08, 0], 0.27, 0.06, CH, round=0.3)]
    # fluted tapering shaft in two lengths, reeds as additive rods
    S += [cyl("shaftlo", [0, 1.9, 0], 0.25, 1.7, IV, round=0.02), cyl("shafthi", [0, 3.0, 0], 0.21, 0.55, IV, round=0.02),
          cyl("taper", [0, 2.76, 0], 0.23, 0.2, IV2, round=0.1)]
    for i, a in around(10):
        S.append(cyl(f"reedlo{i}", pol(0.25, a, 1.9), 0.045, 1.7, IV2, round=0.5))
        S.append(cyl(f"reedhi{i}", pol(0.21, a, 3.0), 0.04, 0.55, IV2, round=0.5))
    M += [cyl("bandB", [0, 2.8, 0], 0.285, 0.1, BR, round=0.2), cyl("bandC", [0, 1.45, 0], 0.3, 0.07, BR, round=0.2),
          cyl("bandD", [0, 2.3, 0], 0.29, 0.07, BR, round=0.2), cyl("bandE", [0, 3.3, 0], 0.3, 0.08, BR, round=0.2)]
    # stepped crown
    S += [c("cr1", [0, 3.4, 0], [0.72, 0.12, 0.72], IV, round=0.02), c("cr2", [0, 3.5, 0], [0.56, 0.1, 0.56], IV2, round=0.02)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            W.append(c(f"gb{sx}{sz}", [sx * 0.29, 3.5, sz * 0.29], [0.16, 0.2, 0.16], GW, round=0.2))
            S.append(c(f"cor{sx}{sz}", [sx * 0.33, 3.43, sz * 0.33], [0.1, 0.1, 0.1], JD, round=0.3))
    # lantern: glass body, glow face panels, four thick brass posts, fin buttresses
    G.append(c("lant", [0, 3.88, 0], [0.4, 0.66, 0.4], GL, round=0.05))
    for s in (-1, 1):
        W += [c(f"lpx{s}", [s * 0.215, 3.88, 0], [0.05, 0.5, 0.26], GW, round=0.2), c(f"lpz{s}", [0, 3.88, s * 0.215], [0.26, 0.5, 0.05], GW, round=0.2)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"post{sx}{sz}", [sx * 0.21, 3.88, sz * 0.21], [0.1, 0.7, 0.1], BR, round=0.2))
    M += [c("lring", [0, 3.57, 0], [0.5, 0.06, 0.5], BR, round=0.15), c("lring2", [0, 4.2, 0], [0.5, 0.06, 0.5], BR, round=0.15)]
    S += [c("cap1", [0, 4.27, 0], [0.6, 0.1, 0.6], IV, round=0.02), c("cap2", [0, 4.36, 0], [0.44, 0.1, 0.44], IV2, round=0.02),
          c("cap3", [0, 4.44, 0], [0.28, 0.08, 0.28], IV, round=0.02)]
    M.append(lathe("finial", [0, 4.62, 0], [[0, -0.14], [0.08, -0.1], [0.11, -0.04], [0.09, 0.05], [0.04, 0.12], [0, 0.16]], BR))
    for s in (-1, 1):  # chevron ribs on the cap faces
        S += [c(f"fx{s}", [s * 0.31, 4.3, 0], [0.06, 0.12, 0.3], JD, round=0.3), c(f"fz{s}", [0, 4.3, s * 0.31], [0.3, 0.12, 0.06], JD, round=0.3)]
    return module([("Stone", 0.5, 0, S), ("Metal", 0.2, 0.9, M), ("Glass", 0.3, 0, G), ("Glow", 0.4, 0, W)])


def table():
    Mb, G, M, W = [], [], [], []
    # stepped marble base
    Mb += [c("t1", [0, 0.05, 0], [0.3, 0.1, 0.3], IV, round=0.01), c("t2", [0, 0.13, 0], [0.25, 0.06, 0.25], IV2, round=0.01),
           c("t3", [0, 0.2, 0], [0.2, 0.08, 0.2], IV, round=0.01), cyl("stem", [0, 0.29, 0], 0.07, 0.1, IV2, round=0.1)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            Mb.append(c(f"foot{sx}{sz}", [sx * 0.14, 0.05, sz * 0.14], [0.06, 0.1, 0.06], JD, round=0.2))
    for s in (-1, 1):
        Mb += [c(f"jx{s}", [s * 0.126, 0.05, 0], [0.01, 0.05, 0.12], JD, round=0.3), c(f"jz{s}", [0, 0.05, s * 0.126], [0.12, 0.05, 0.01], JD, round=0.3),
               c(f"rx{s}", [s * 0.101, 0.13, 0], [0.01, 0.03, 0.1], RD, round=0.3), c(f"rz{s}", [0, 0.13, s * 0.101], [0.1, 0.03, 0.01], RD, round=0.3)]
    M += [c("band0", [0, 0.1, 0], [0.27, 0.025, 0.27], BR, round=0.2), c("band1", [0, 0.165, 0], [0.22, 0.02, 0.22], BR, round=0.2),
          cyl("collar", [0, 0.345, 0], 0.1, 0.03, BR, round=0.3)]
    # ziggurat shade: glass tiers separated by thick brass bands, glow panels on every face
    y, tiers = 0.36, [(0.3, 0.09), (0.25, 0.08), (0.2, 0.07), (0.15, 0.06)]
    for i, (w, h) in enumerate(tiers):
        G.append(c(f"tier{i}", [0, y + h / 2, 0], [w, h, w], GL, round=0.01))
        M.append(c(f"band{i + 2}", [0, y + 0.015, 0], [w + 0.015, 0.03, w + 0.015], BR, round=0.2))
        for s in (-1, 1):
            W += [c(f"gx{i}{s}", [s * w / 2, y + h / 2, 0], [0.015, h * 0.55, w * 0.5], GW, round=0.3),
                  c(f"gz{i}{s}", [0, y + h / 2, s * w / 2], [w * 0.5, h * 0.55, 0.015], GW, round=0.3)]
        for sx in (-1, 1):
            for sz in (-1, 1):
                M.append(c(f"cp{i}{sx}{sz}", [sx * w / 2, y + h / 2, sz * w / 2], [0.025, h, 0.025], BR, round=0.3))
        y += h
    M += [c("topband", [0, y + 0.01, 0], [0.16, 0.025, 0.16], BR, round=0.2)]
    W += [c("topglow", [0, y + 0.04, 0], [0.1, 0.04, 0.1], GW, round=0.3)]
    M += [cyl("finial", [0, y + 0.08, 0], 0.025, 0.04, BR, round=0.4)]
    return module([("Marble", 0.3, 0, Mb), ("Glass", 0.3, 0, G), ("Metal", 0.2, 0.9, M), ("Glow", 0.4, 0, W)])


T = {"light_ceiling_dome": dome, "light_lamp_post": post, "light_table_ziggurat": table}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = next(ROOT.glob(f"art_deco/props/lighting/{name}/candidates"))
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
