"""Art deco: stepped sunburst column, streamline bench, club armchair.
python tools/designs/util_stepped_column_base.py [column bench chair]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#4a4e5e", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
SHADE, JD2, RD2 = "#a89868", "#1f6e52", "#c0392b"
R = lambda v: round(v, 4)


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.01), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, a, b, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": r, "color": col, "blend": 0, "round": k.pop("round", 0.004), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def column():
    ST, MB, MT = [], [], []
    w = 0.7
    # plinth steps
    MB.append(c("p1", [0, 0.07, 0], [1.1, 0.14, 1.1], MARB))
    MB.append(c("p2", [0, 0.21, 0], [1.0, 0.14, 1.0], MARB))
    ST.append(c("p3", [0, 0.35, 0], [0.9, 0.14, 0.9], CREAM2))
    MT.append(c("col1", [0, 0.46, 0], [0.84, 0.08, 0.84], BRASS))
    ST.append(c("shaft", [0, 1.7, 0], [w, 2.4, w], CREAM, round=0.012))
    MT.append(c("col2", [0, 2.94, 0], [0.84, 0.08, 0.84], BRASS))
    # capital
    MB.append(c("c1", [0, 3.03, 0], [0.8, 0.1, 0.8], MARB))
    ST.append(c("c2", [0, 3.23, 0], [0.98, 0.3, 0.98], CREAM))
    MB.append(c("c3", [0, 3.43, 0], [1.1, 0.14, 1.1], MARB))
    ST.append(c("c4", [0, 3.53, 0], [0.9, 0.06, 0.9], CREAM2, round=0.008))
    for f, ang in enumerate((0, 90, 180, 270)):
        a = math.radians(ang)
        s, co = math.sin(a), math.cos(a)  # face normal (s, co) in (x, z)
        def P(u, n):  # local u along face, n outward
            return u * co + n * s, -u * s + n * co  # (x, z)
        # fluted shaft: 6 half-round flutes per face
        for i in range(6):
            u = (i - 2.5) * 0.105
            x, z = P(u, w / 2)
            ST.append(cyl(f"fl{f}{i}", [x, 0.62, z], [x, 2.78, z], 0.036, SHADE, mode="sub", round=0))
        # sunburst fan on capital face
        for i in range(9):
            ar = (i - 4) * 18
            r = math.radians(ar)
            u, y = -math.sin(r) * 0.04, 3.1 + math.cos(r) * 0.04 + 0.0
            ln = 0.22 if i % 2 == 0 else 0.16
            u, y = -math.sin(r) * (0.04 + ln / 2), 3.1 + math.cos(r) * (0.04 + ln / 2)
            x, z = P(u, 0.49 + 0.015)
            ob = c(f"ray{f}{i}", [x, y, z], [0.06, ln, 0.03], BRASS, rot=[0, 0, ar], round=0.008)
            if ang:
                ob = {"name": f"rg{f}{i}", "at": [0, 0, 0], "blend": 0, "rotate": [0, ang, 0], "children": [c(f"ray{f}{i}", [P(u, 0.505)[0] if False else u, y, 0.505], [0.06, ln, 0.03], BRASS, rot=[0, 0, ar], round=0.008)]}
            else:
                ob = c(f"ray{f}{i}", [u, y, 0.505], [0.06, ln, 0.03], BRASS, rot=[0, 0, ar], round=0.008)
            MT.append(ob)
        x, z = P(0, 0.5)
        MT.append(cyl(f"hub{f}", [x, 3.1, z], [x + s * 0.03, 3.1, z + co * 0.03], 0.07, BRASS, round=0.004))
        x, z = P(0, 0.535)
        MT.append(c(f"jd{f}", [x, 3.1, z], [0.07, 0.07, 0.03], JADE, rot=[0, ang, 45]) if False else cyl(f"jd{f}", [x, 3.1, z], [x + s * 0.01, 3.1, z + co * 0.01], 0.03, JADE, round=0))
        # chevron band on marble top slab edge: brass inlay strips
        for u in (-0.3, 0.0, 0.3):
            x, z = P(u, 0.56)
            MT.append(c(f"st{f}{u}", [x, 3.43, z], [0.07 if s == 0 else 0.02, 0.09, 0.07 if co == 0 else 0.02], BRASS, round=0.004))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST, 0.7), L("Metal", MT, 0.3, 1)]}


def bench():
    MT, AC, WD = [], [], []
    for sx in (-1, 1):
        x = sx * 0.76
        WD.append(c(f"eb{sx}", [x, 0.33, 0], [0.28, 0.66, 0.6], JADE, round=0.02))
        WD.append(cyl(f"et{sx}", [x, 0.66, -0.3], [x, 0.66, 0.3], 0.14, JADE, round=0))
        for i, y in enumerate((0.16, 0.26, 0.36, 0.46)):  # speed grooves: outer face and front, painted chrome
            WD.append(c(f"sg{sx}{i}", [x + sx * 0.12, y, 0], [0.06, 0.035, 0.5], CHROME, mode="sub", round=0))
            WD.append(c(f"sf{sx}{i}", [x, y, 0.29], [0.2, 0.035, 0.06], CHROME, mode="sub", round=0))
            WD.append(c(f"sb{sx}{i}", [x, y, -0.29], [0.2, 0.035, 0.06], CHROME, mode="sub", round=0))
        WD.append(cyl(f"dm{sx}", [x + sx * 0.14, 0.7, 0], [x + sx * 0.152, 0.7, 0], 0.07, BRASS, round=0))
        MT.append(cyl(f"fo{sx}", [x, 0.0, -0.31], [x, 0.0, 0.31], 0.0, CHROME) if False else c(f"ft{sx}", [x, 0.015, 0], [0.32, 0.03, 0.64], CHROME, round=0.005))
    # chrome frame: central pedestal, runners, rails
    MT.append(c("ped", [0, 0.17, 0], [0.5, 0.26, 0.4], CHROME, round=0.01))
    for z in (-0.2, 0.2):
        for sx in (-1, 1):
            MT.append(c(f"run{z}{sx}", [sx * 0.3, 0.09, z], [0.5, 0.1, 0.08], CHROME, round=0.01))
    for z in (-0.27, 0.27):
        MT.append(cyl(f"rail{z}", [-0.62, 0.3, z], [0.62, 0.3, z], 0.045, CHROME, round=0.01))
        MT.append(c(f"ap{z}", [0, 0.2, z * 0.88], [1.24, 0.14, 0.04], CHROME, round=0.005))
        for i, x in enumerate((-0.4, -0.2, 0, 0.2, 0.4)):
            MT.append(c(f"apg{z}{i}", [x, 0.2, z * 0.88 + (0.02 if z > 0 else -0.02)], [0.03, 0.1, 0.02], "#6d747a", mode="sub", round=0))
    MT.append(cyl("brail", [-0.62, 0.72, -0.27], [0.62, 0.72, -0.27], 0.04, CHROME, round=0.01))
    for sx in (-1, 1):
        MT.append(c(f"bp{sx}", [sx * 0.5, 0.58, -0.27], [0.1, 0.3, 0.07], CHROME, round=0.01))
    # seat cushion with channels and rolled front
    AC.append(c("seat", [0, 0.38, -0.02], [1.24, 0.16, 0.5], RED, round=0.012))
    AC.append(cyl("roll", [-0.62, 0.38, 0.27], [0.62, 0.38, 0.27], 0.08, RED, round=0))
    for i in range(7):
        x = (i - 3) * 0.17
        AC.append(c(f"ch{i}", [x, 0.465, -0.02], [0.03, 0.03, 0.46], RD2, mode="sub", round=0))
    # back cushion with vertical channels
    AC.append(c("back", [0, 0.6, -0.26], [1.24, 0.3, 0.12], RED, round=0.015))
    for i in range(7):
        x = (i - 3) * 0.17
        AC.append(c(f"bc{i}", [x, 0.6, -0.2], [0.03, 0.24, 0.02], RD2, mode="sub", round=0))
        AC.append(c(f"bk{i}", [x, 0.6, -0.32], [0.03, 0.24, 0.02], RD2, mode="sub", round=0))
    return {"layers": [L("Metal", MT, 0.15, 1), L("Accent", AC, 0.5), L("Wood", WD, 0.4)]}


def chair():
    MT, AC, WD = [], [], []
    WD.append(c("base", [0, 0.14, 0], [0.86, 0.12, 0.74], JADE, round=0.015))
    for i, y in enumerate((0.11, 0.17)):
        for sz in (-1, 1):
            WD.append(c(f"bg{sz}{i}", [0, y, sz * 0.37], [0.6, 0.02, 0.04], CHROME, mode="sub", round=0))
        for sx in (-1, 1):
            WD.append(c(f"bs{sx}{i}", [sx * 0.43, y, 0], [0.04, 0.02, 0.5], CHROME, mode="sub", round=0))
    MT.append(c("band", [0, 0.215, 0], [0.88, 0.035, 0.76], BRASS, round=0.004))
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append(cyl(f"ft{sx}{sz}", [sx * 0.37, 0.0, sz * 0.31], [sx * 0.37, 0.08, sz * 0.31], 0.06, BRASS, round=0.006))
    for sx in (-1, 1):  # rolled arms
        x = sx * 0.34
        AC.append(c(f"arm{sx}", [x, 0.37, 0], [0.2, 0.3, 0.74], RED, round=0.02))
        AC.append(cyl(f"rl{sx}", [x, 0.51, -0.37], [x, 0.51, 0.37], 0.11, RED, round=0))
        MT.append(cyl(f"cap{sx}", [x, 0.51, 0.37], [x, 0.51, 0.395], 0.085, BRASS, round=0.003))
        AC.append(cyl(f"cj{sx}", [x, 0.51, 0.395], [x, 0.51, 0.405], 0.045, JD2 if False else JADE, round=0))
        for i in range(3):
            AC.append(c(f"ag{sx}{i}", [sx * 0.43, 0.33, (i - 1) * 0.2], [0.03, 0.2, 0.05], RD2, mode="sub", round=0))
        AC.append(c(f"ar{sx}", [x, 0.51, -0.37], [0.1, 0.02, 0.02], RD2, mode="sub", round=0) if False else cyl(f"ag2{sx}", [x, 0.51, 0.3], [x, 0.51, 0.4], 0.0, RD2, mode="sub", round=0) if False else c(f"agt{sx}", [x + sx * 0.04, 0.62, 0.0], [0.03, 0.03, 0.5], RD2, mode="sub", round=0))
    # seat and rolled front
    AC.append(c("seat", [0, 0.31, -0.04], [0.5, 0.18, 0.56], RED, round=0.012))
    AC.append(cyl("sroll", [-0.25, 0.3, 0.24], [0.25, 0.3, 0.24], 0.1, RED, round=0))
    for i in range(4):
        x = (i - 1.5) * 0.11
        AC.append(c(f"sc{i}", [x, 0.4, -0.04], [0.03, 0.03, 0.5], RD2, mode="sub", round=0))
    # stepped back
    AC.append(c("bk1", [0, 0.42, -0.3], [0.5, 0.44, 0.2], RED, round=0.015))
    AC.append(c("bk2", [0, 0.68, -0.3], [0.38, 0.12, 0.2], RED, round=0.012))
    AC.append(c("bk3", [0, 0.76, -0.3], [0.24, 0.08, 0.2], RED, round=0.012))
    MT.append(c("bt", [0, 0.805, -0.3], [0.26, 0.01, 0.22], BRASS, round=0))
    for i in range(5):
        x = (i - 2) * 0.095
        h = 0.34 if abs(x) > 0.1 else 0.5
        for z in (-0.2, -0.4):
            AC.append(c(f"bc{i}{z}", [x, 0.44 + (0.06 if h == 0.5 else 0), z], [0.03, h, 0.02], RD2, mode="sub", round=0))
    return {"layers": [L("Accent", AC, 0.5), L("Wood", WD, 0.4), L("Metal", MT, 0.2, 1)]}


BASE = ROOT / "art_deco"
T = {"column": ("architecture/utilities/util_stepped_column_base", column), "bench": ("props/furniture/furn_streamline_bench", bench), "chair": ("props/furniture/furn_club_armchair", chair)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
