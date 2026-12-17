"""Art deco containers: trunk, jewel casket, tall cabinet. python tools/designs/cont_deco_trunk.py [trunk casket cabinet]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, BRASS, JADE, RED, SLATE = "#ece0bf", "#d6c391", "#d4a43a", "#2f9a73", "#b8281e", "#3f5566"
WAL, WAL2, TEAL, GLASS = "#9a6636", "#7d4f28", "#2f6a5a", "#d4eef2"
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


def chev(n, x0, y, z, col, mode="sub", s=1, arm=0.12, w=0.035, dx=0.05, ang=32):
    """Chevron (apex up) on a face at depth z; s=+1 front, -1 back."""
    return [c(f"{n}{i}", [x0 + i * dx, y, z], [arm, w, 0.04], col, rot=[0, 0, -i * ang], mode=mode, round=0) for i in (-1, 1)]


def star(n, cx, y, cz, ln, w, h, col, n4=4):
    return [c(f"{n}{i}", [cx, y, cz], [ln, h, w], col, rot=[0, i * 180 / n4, 0], round=0.004) for i in range(n4)]


def trunk():
    WD, MT, AC = [], [], []
    WD.append(c("body", [0, 0.22, 0], [0.96, 0.34, 0.56], WAL))
    WD.append(c("lid", [0, 0.44, 0], [0.98, 0.1, 0.58], TEAL))
    WD.append(c("lid2", [0, 0.515, 0], [0.8, 0.06, 0.44], TEAL, round=0.01))
    WD.append(c("lid3", [0, 0.57, 0], [0.54, 0.05, 0.28], TEAL, round=0.01))
    for z in (0.28, -0.28):
        for x0 in (-0.22, 0.22):
            for y in (0.14, 0.22, 0.30):
                WD += chev(f"ch{z}{x0}{y}", x0, y, z, CREAM)
        WD.append(c(f"vg{z}", [0, 0.22, z], [0.03, 0.3, 0.04], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        for y in (0.14, 0.22, 0.30):
            WD.append(c(f"sl{s}{y}", [s * 0.48, y, 0], [0.04, 0.03, 0.36], CREAM, mode="sub", round=0))
        for z in (0.12, -0.12):
            WD.append(c(f"lsl{s}{z}", [s * 0.49, 0.44, z], [0.03, 0.04, 0.16], CREAM, mode="sub", round=0))
    for z in (0.29, -0.29):
        for x in (-0.3, -0.1, 0.1, 0.3):
            WD.append(c(f"lg{z}{x}", [x, 0.44, z], [0.06, 0.07, 0.03], CREAM, mode="sub", round=0))
    WD.append(c("ug1", [0, 0.05, 0], [0.7, 0.03, 0.04], CREAM, mode="sub", round=0))
    WD.append(c("ug2", [0, 0.05, 0], [0.04, 0.03, 0.4], CREAM, mode="sub", round=0))
    WD.append(c("tg", [0, 0.6, 0], [0.4, 0.03, 0.03], CREAM, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append(c(f"cap{sx}{sz}", [sx * 0.46, 0.22, sz * 0.26], [0.12, 0.4, 0.12], BRASS, round=0.006))
            MT.append(c(f"lcap{sx}{sz}", [sx * 0.47, 0.44, sz * 0.27], [0.1, 0.12, 0.1], BRASS, round=0.006))
            MT.append(c(f"ft{sx}{sz}", [sx * 0.42, 0.025, sz * 0.22], [0.14, 0.05, 0.14], BRASS, round=0.006))
    for z in (0.3, -0.3):
        MT.append(c(f"band{z}", [0, 0.385, z], [0.84, 0.03, 0.02], BRASS, round=0.004))
    for x in (-0.25, 0.25):
        MT.append(c(f"lt{x}", [x, 0.39, 0.3], [0.1, 0.15, 0.04], BRASS, round=0.006))
        AC.append(c(f"gem{x}", [x, 0.39, 0.325], [0.045, 0.045, 0.02], JADE, rot=[0, 0, 45], round=0))
        MT.append(c(f"hg{x}", [x, 0.40, -0.31], [0.12, 0.13, 0.04], BRASS, round=0.006))
    for s in (-1, 1):
        MT.append(c(f"hb{s}", [s * 0.555, 0.3, 0], [0.07, 0.07, 0.26], BRASS, round=0.006))
        for z in (-0.13, 0.13):
            MT.append(c(f"hp{s}{z}", [s * 0.505, 0.3, z], [0.08, 0.07, 0.07], BRASS, round=0.006))
    MT += star("ray", 0, 0.6, 0, 0.26, 0.03, 0.02, BRASS)
    MT.append(cyl("hub", [0, 0.59, 0], [0, 0.62, 0], 0.045, BRASS, round=0.004))
    AC.append(cyl("hubj", [0, 0.62, 0], [0, 0.632, 0], 0.025, JADE, round=0))
    for z in (0.295, -0.295):
        AC.append(c(f"rs{z}", [0, 0.465, z], [0.8, 0.03, 0.02], RED, round=0.004))
    for s in (-1, 1):
        AC.append(c(f"rss{s}", [s * 0.495, 0.465, 0], [0.02, 0.03, 0.5], RED, round=0.004))
    return {"layers": [L("Wood", WD, 0.4), L("Metal", MT, 0.2, 1), L("Accent", AC, 0.3)]}


def casket():
    JD, MT = [], []
    JD.append(c("base", [0, 0.02, 0], [0.54, 0.04, 0.32], TEAL, round=0.01))
    JD.append(c("body", [0, 0.10, 0], [0.5, 0.12, 0.3], JADE, round=0.01))
    JD.append(c("lid", [0, 0.19, 0], [0.54, 0.06, 0.34], JADE, round=0.01))
    JD.append(c("lid2", [0, 0.24, 0], [0.42, 0.04, 0.24], JADE, round=0.008))
    JD.append(c("lid3", [0, 0.28, 0], [0.3, 0.04, 0.16], JADE, round=0.008))
    for z, sx in ((0.15, 1), (-0.15, 1)):
        for i in range(5):
            JD.append(c(f"fl{z}{i}", [(i - 2) * 0.07, 0.10, z], [0.025, 0.09, 0.03], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        for y in (0.08, 0.12):
            JD.append(c(f"sl{s}{y}", [s * 0.25, y, 0], [0.03, 0.025, 0.2], CREAM, mode="sub", round=0))
        JD.append(c(f"ls{s}", [s * 0.27, 0.19, 0], [0.03, 0.03, 0.2], CREAM, mode="sub", round=0))
    JD.append(c("ug1", [0, 0.0, 0], [0.4, 0.025, 0.03], CREAM, mode="sub", round=0))
    JD.append(c("ug2", [0, 0.0, 0], [0.03, 0.025, 0.24], CREAM, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append(c(f"cg{sx}{sz}", [sx * 0.24, 0.10, sz * 0.14], [0.08, 0.16, 0.08], BRASS, round=0.006))
            MT.append(c(f"lc{sx}{sz}", [sx * 0.26, 0.19, sz * 0.16], [0.07, 0.08, 0.07], BRASS, round=0.006))
    for z in (0.16, -0.16):
        MT.append(c(f"bd{z}", [0, 0.155, z], [0.38, 0.025, 0.02], BRASS, round=0.004))
    MT.append(c("clp", [0, 0.16, 0.17], [0.11, 0.13, 0.04], BRASS, round=0.006))
    MT.append(c("clg", [0, 0.16, 0.19], [0.05, 0.05, 0.02], RED, rot=[0, 0, 45], round=0))
    for x in (-0.12, 0.12):
        MT.append(c(f"hg{x}", [x, 0.16, -0.17], [0.09, 0.1, 0.04], BRASS, round=0.006))
    MT.append(c("tp", [0, 0.302, 0], [0.31, 0.012, 0.17], BRASS, round=0.004))
    MT += star("ray", 0, 0.312, 0, 0.14, 0.02, 0.012, CREAM)
    MT.append(cyl("hub", [0, 0.31, 0], [0, 0.322, 0], 0.025, RED, round=0))
    return {"layers": [L("Accent", JD, 0.3), L("Metal", MT, 0.2, 1)]}


def cabinet():
    WD, GL, MT = [], [], []
    WD.append(c("plinth", [0, 0.05, 0], [1.04, 0.1, 0.54], WAL2, round=0.008))
    WD.append(c("body", [0, 0.95, 0], [0.96, 1.7, 0.46], SLATE, round=0.008))
    WD.append(c("cav", [0, 1.28, 0.06], [0.8, 0.95, 0.34], CREAM, mode="sub", round=0))
    for z in (0.27, -0.27):
        WD.append(c(f"pg{z}", [0, 0.05, z], [0.9, 0.025, 0.03], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        WD.append(c(f"pgs{s}", [s * 0.52, 0.05, 0], [0.03, 0.025, 0.4], CREAM, mode="sub", round=0))
        for b in (0.35, 0.95, 1.55):
            for k in range(3):
                WD.append(c(f"sl{s}{b}{k}", [s * 0.48, b + k * 0.07, 0], [0.04, 0.03, 0.34], CREAM, mode="sub", round=0))
    for i, y in enumerate((0.45, 1.05, 1.55)):
        WD.append(c(f"bk{i}", [0, y, -0.23], [0.64, 0.4 if i < 2 else 0.3, 0.04], CREAM, mode="sub", round=0))
        WD.append(c(f"bkv{i}", [0, y, -0.23], [0.03, 0.6, 0.04], CREAM, mode="sub", round=0)) if i == 0 else None
    for s in (-1, 1):
        WD.append(c(f"bks{s}", [s * 0.4, 0.95, -0.23], [0.03, 1.6, 0.04], CREAM, mode="sub", round=0))
    WD = [w for w in WD if w]
    for s in (-1, 1):
        WD.append(c(f"pil{s}", [s * 0.455, 0.95, 0.24], [0.09, 1.6, 0.04], CREAM2, round=0.004))
        WD.append(c(f"pf{s}", [s * 0.455, 0.95, 0.255], [0.025, 1.5, 0.03], JADE, mode="sub", round=0))
    for s in (-1, 1):
        WD.append(c(f"dr{s}", [s * 0.2, 0.44, 0.235], [0.4, 0.58, 0.02], RED, round=0.004))
        MT += [c(f"fan{s}{i}", [s * 0.2 - math.sin(math.radians(a)) * 0.1, 0.34 + math.cos(math.radians(a)) * 0.1, 0.255], [0.035, 0.2, 0.02], BRASS, rot=[0, 0, a], round=0.004) for i, a in enumerate((-60, -30, 0, 30, 60))]
        MT.append(cyl(f"fh{s}", [s * 0.2, 0.34, 0.24], [s * 0.2, 0.34, 0.27], 0.05, BRASS, round=0.004))
        MT.append(cyl(f"kn{s}", [s * 0.07, 0.5, 0.24], [s * 0.07, 0.5, 0.29], 0.03, BRASS, round=0.004))
    MT.append(c("stile", [0, 0.44, 0.25], [0.05, 0.62, 0.04], BRASS, round=0.004))
    for k, (w, y, d) in enumerate(((1.08, 1.86, 0.56), (0.84, 1.98, 0.44), (0.58, 2.08, 0.34), (0.32, 2.17, 0.24))):
        WD.append(c(f"cr{k}", [0, y, 0], [w, 0.12 if k < 2 else 0.1, d], SLATE if k % 2 else WAL2, round=0.008))
        MT.append(c(f"crb{k}", [0, y - (0.06 if k < 2 else 0.05) + 0.012, 0], [w + 0.015, 0.024, d + 0.015], BRASS, round=0.004))
    for x in (-0.3, 0, 0.3):
        WD += chev(f"cc{x}", x, 1.86, 0.28, CREAM, arm=0.14, w=0.03, dx=0.06)
    WD += chev("cc2", 0, 1.98, 0.22, CREAM, arm=0.14, w=0.03, dx=0.06)
    # frame in front of the glass
    for y in (0.79, 1.77):
        MT.append(c(f"fr{y}", [0, y, 0.245], [0.9, 0.06, 0.04], BRASS, round=0.004))
    for s in (-1, 1):
        MT.append(c(f"fs{s}", [s * 0.4, 1.28, 0.245], [0.07, 1.0, 0.04], BRASS, round=0.004))
    MT.append(c("fm", [0, 1.28, 0.245], [0.05, 0.96, 0.04], BRASS, round=0.004))
    for y in (1.12, 1.44):
        MT.append(c(f"fh{y}", [0, y, 0.245], [0.76, 0.04, 0.04], BRASS, round=0.004))
    GL.append(c("pane", [0, 1.28, 0.2], [0.82, 0.97, 0.03], GLASS, round=0.004))
    for y in (1.0, 1.3, 1.6):
        GL.append(c(f"sh{y}", [0, y, 0.0], [0.78, 0.04, 0.28], GLASS, round=0.004))
    return {"layers": [L("Wood", WD, 0.35), L("Glass", GL, 0.05), L("Metal", MT, 0.2, 1)]}


BASE = ROOT / "art_deco" / "props" / "containers"
T = {"trunk": ("cont_deco_trunk", trunk), "casket": ("cont_jewel_casket", casket), "cabinet": ("cont_cabinet_tall", cabinet)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
