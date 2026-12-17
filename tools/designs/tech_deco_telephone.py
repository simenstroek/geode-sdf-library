"""Art deco tech: telephone booth, streamline radio, tabulator cabinet. python tools/designs/tech_deco_telephone.py [tel radio main]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
WAL, WAL2, SLATE, GLASS, SLATE2 = "#9a6636", "#7d4f28", "#4d6078", "#a9d2e2", "#6a7f98"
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


def fan_add(n, cx, cy, z, n_rays, span, r0, ln, w, d, col, plane="z", sgn=1):
    """Brass rays radiating from a point on a face (z-facing, or x-facing for plane x)."""
    out = []
    for i in range(n_rays):
        a = -span + 2 * span * i / (n_rays - 1)
        r = math.radians(a)
        px, py = -math.sin(r) * (r0 + ln / 2), math.cos(r) * (r0 + ln / 2)
        if plane == "z":
            out.append(c(f"{n}{i}", [cx + px, cy + py, z], [w, ln, d], col, rot=[0, 0, a], round=0.004))
        else:
            out.append(c(f"{n}{i}", [z, cy + py, cx + sgn * px], [d, ln, w], col, rot=[a * sgn, 0, 0], round=0.004))
    return out


def tel():
    WD, MT, GL = [], [], []
    # stepped plinth and floor
    WD += [c("pl1", [0, 0.03, 0], [1.14, 0.06, 1.14], SLATE), c("pl2", [0, 0.09, 0], [1.06, 0.06, 1.06], CREAM2)]
    # corner pilasters: cream, fluted, brass capital + base
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = [sx * 0.43, sz * 0.43]
            WD.append(c(f"pi{sx}{sz}", [p[0], 1.15, p[1]], [0.14, 2.06, 0.14], CREAM))
            for k in (-0.035, 0.0, 0.035):
                WD.append(c(f"pfz{sx}{sz}{k}", [p[0] + k, 1.15, sz * 0.5], [0.022, 1.8, 0.03], SLATE2, mode="sub", round=0))
                WD.append(c(f"pfx{sx}{sz}{k}", [sx * 0.5, 1.15, p[1] + k], [0.03, 1.8, 0.022], SLATE2, mode="sub", round=0))
            MT.append(c(f"cap{sx}{sz}", [p[0], 2.14, p[1]], [0.18, 0.06, 0.18], BRASS))
            MT.append(c(f"bs{sx}{sz}", [p[0], 0.17, p[1]], [0.18, 0.06, 0.18], BRASS))
    # side walls (x faces): walnut dado panels, glass windows in brass frames
    for sx in (-1, 1):
        WD.append(c(f"dado{sx}", [sx * 0.47, 0.54, 0], [0.06, 0.74, 0.72], WAL))
        WD.append(c(f"dadop{sx}", [sx * 0.5, 0.54, 0], [0.03, 0.5, 0.5], CREAM, mode="sub", round=0))
        for z in (-0.17, 0.17):
            MT.append(c(f"dd{sx}{z}", [sx * 0.51, 0.54, z], [0.03, 0.4, 0.2], BRASS))
        WD.append(c(f"rail{sx}", [sx * 0.47, 0.95, 0], [0.08, 0.08, 0.72], CREAM2))
        GL.append(c(f"win{sx}", [sx * 0.47, 1.55, 0], [0.03, 1.0, 0.7], GLASS, round=0.004))
        for z in (-0.35, 0.35):
            MT.append(c(f"wj{sx}{z}", [sx * 0.47, 1.55, z], [0.08, 1.08, 0.06], BRASS))
        for y in (1.04, 2.04):
            MT.append(c(f"wh{sx}{y}", [sx * 0.47, y, 0], [0.08, 0.06, 0.72], BRASS))
        MT.append(c(f"wmv{sx}", [sx * 0.47, 1.55, 0], [0.08, 1.0, 0.06], BRASS))
        MT.append(c(f"wmh{sx}", [sx * 0.47, 1.55, 0], [0.08, 0.06, 0.7], BRASS))
        MT.append(c(f"wms{sx}", [sx * 0.51, 1.55, 0], [0.03, 0.2, 0.2], JADE, rot=[45, 0, 0]))
    # back wall: walnut with relief panels, jade fan
    WD.append(c("back", [0, 1.1, -0.47], [0.72, 2.0, 0.06], WAL2))
    for y in (0.5, 1.5):
        WD.append(c(f"bp{y}", [0, y, -0.5], [0.5, 0.7 if y < 1 else 0.8, 0.03], CREAM, mode="sub", round=0))
    MT += fan_add("bf", 0, 0.28, -0.52, 7, 60, 0.0, 0.2, 0.05, 0.03, BRASS)
    MT[-7:] = [dict(m, rotate=[m["rotate"][0], 180, m["rotate"][2]]) if False else m for m in MT[-7:]]
    # interior dial box on back wall (inside), shelf
    WD.append(c("box", [0, 1.35, -0.4], [0.4, 0.5, 0.1], CREAM2))
    MT.append(cyl("dialr", [0, 1.45, -0.34], [0, 1.45, -0.3], 0.1, BRASS, axis="z") if False else cyl("dialr", [0, 1.45, -0.34], [0, 1.45, -0.29], 0.1, BRASS))
    MT[-1].pop("from"); MT[-1].pop("to"); MT[-1].update({"at": [0, 1.45, -0.315], "axis": "z", "size": None}) if False else None
    MT[-1] = {"name": "dialr", "brush": "cylinder", "at": [0, 1.45, -0.32], "axis": "z", "size": [0.2, 0.05, 0.2], "color": BRASS, "blend": 0, "round": 0.004}
    WD.append({"name": "dialf", "brush": "cylinder", "at": [0, 1.45, -0.32], "axis": "z", "size": [0.15, 0.06, 0.15], "color": CREAM, "blend": 0, "round": 0})
    for i in range(8):
        a = math.radians(-105 + 30 * i)
        WD.append(c(f"dtk{i}", [math.sin(a) * 0.055, 1.45 + math.cos(a) * 0.055, -0.29], [0.025, 0.035, 0.02], SLATE, rot=[0, 0, -math.degrees(a)], mode="sub", round=0))
    for i in range(3):
        MT.append(c(f"btn{i}", [(i - 1) * 0.11, 1.22, -0.33], [0.07, 0.07, 0.06], [JADE, RED, JADE][i]))
    WD.append(c("shelf", [0, 0.95, -0.3], [0.7, 0.05, 0.2], WAL))
    # front: lintel with sunburst, brass jambs and threshold, real open doorway
    WD.append(c("lint", [0, 2.08, 0.47], [0.72, 0.2, 0.06], CREAM2))
    WD.append(c("lintp", [0, 2.08, 0.5], [0.6, 0.12, 0.03], SLATE, mode="sub", round=0))
    MT += fan_add("lf", 0, 2.0, 0.51, 9, 70, 0.0, 0.12, 0.04, 0.03, BRASS)
    for s in (-1, 1):
        MT.append(c(f"jamb{s}", [s * 0.345, 1.05, 0.47], [0.05, 1.94, 0.08], BRASS))
    MT.append(c("thr", [0, 0.135, 0.46], [0.74, 0.03, 0.12], BRASS))
    MT.append(c("fl", [0, 0.13, 0.0], [0.86, 0.025, 0.86], BRASS))
    # stepped crown with fans on all four faces
    WD.append(c("r1", [0, 2.23, 0], [1.14, 0.1, 1.14], CREAM))
    MT.append(c("r1b", [0, 2.29, 0], [1.18, 0.03, 1.18], BRASS))
    WD += [c("r2", [0, 2.37, 0], [0.88, 0.12, 0.88], CREAM2), c("r3", [0, 2.5, 0], [0.62, 0.14, 0.62], CREAM), c("r4", [0, 2.62, 0], [0.34, 0.1, 0.34], CREAM2)]
    MT.append(c("r4b", [0, 2.685, 0], [0.38, 0.03, 0.38], BRASS))
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for nm, y, w in (("a", 2.23, 0.7), ("b", 2.37, 0.5), ("c", 2.5, 0.3)):
            off = {"a": 0.58, "b": 0.45, "c": 0.32}[nm]
            WD.append(c(f"cg{nm}{sx}{sz}", [sx * off, y, sz * off], [0.03 if sx else w, 0.04, 0.03 if sz else w], SLATE2, mode="sub", round=0))
    for sx in (-1, 1):
        MT += fan_add(f"cfx{sx}", 0, 2.17, sx * 0.575, 7, 66, 0.0, 0.07, 0.04, 0.03, BRASS, plane="x", sgn=sx)
    MT += fan_add("cfb", 0, 2.17, -0.575, 7, 66, 0.0, 0.07, 0.04, 0.03, BRASS)
    return {"layers": [L("Wood", WD, 0.45), L("Metal", MT, 0.25, 1), L("Glass", GL, 0.05)]}


def radio():
    PL, MT = [], []
    W, D = 0.6, 0.3
    PL.append(c("body", [0, 0.215, 0], [W, 0.37, D], RED, round=0.3))
    PL.append(c("cr1", [0, 0.40, 0], [0.5, 0.06, 0.25], "#9e2018", round=0.3))
    PL.append(c("cr2", [0, 0.44, 0], [0.34, 0.06, 0.2], RED, round=0.3))
    # speed-line grooves on sides (cream), top, back
    for s in (-1, 1):
        for y in (0.12, 0.2, 0.28):
            PL.append(c(f"sg{s}{y}", [s * 0.3, y + 0.02, 0], [0.04, 0.025, 0.2], CREAM, mode="sub", round=0))
        PL.append(c(f"tg{s}", [s * 0.12, 0.465, 0], [0.025, 0.04, 0.14], CREAM, mode="sub", round=0))
    for i in range(3):
        PL.append(c(f"bg{i}", [0, 0.12 + i * 0.1, -0.15], [0.42, 0.04, 0.04], CREAM, mode="sub", round=0))
    for x in (-0.15, 0, 0.15):
        PL.append(c(f"bv{x}", [x, 0.24, -0.15], [0.04, 0.3, 0.04], CREAM, mode="sub", round=0))
    # sunburst grille: cream plate, slate slots in a fan, brass frame, brass hub
    PL.append(c("gp", [-0.1, 0.215, 0.145], [0.3, 0.27, 0.03], CREAM, round=0.1))
    for i in range(7):
        a = -60 + 20 * i
        r = math.radians(a)
        PL.append(c(f"gs{i}", [-0.1 - math.sin(r) * 0.07, 0.115 + math.cos(r) * 0.07, 0.16], [0.032, 0.14, 0.04], SLATE, rot=[0, 0, a], mode="sub", round=0))
    MT.append(c("gfT", [-0.1, 0.355, 0.155], [0.34, 0.03, 0.03], BRASS))
    MT.append(c("gfB", [-0.1, 0.075, 0.155], [0.34, 0.03, 0.03], BRASS))
    for s in (-1, 1):
        MT.append(c(f"gfS{s}", [-0.1 + s * 0.165, 0.215, 0.155], [0.03, 0.31, 0.03], BRASS))
    MT.append({"name": "hub", "brush": "cylinder", "at": [-0.1, 0.115, 0.17], "axis": "z", "size": [0.07, 0.04, 0.07], "color": BRASS, "blend": 0, "round": 0.004})
    # big dial: chrome ring, cream face, thick tick blocks, red pointer
    cx, cy = 0.17, 0.25
    MT.append({"name": "ring", "brush": "cylinder", "at": [cx, cy, 0.165], "axis": "z", "size": [0.215, 0.05, 0.215], "color": CHROME, "blend": 0, "round": 0.004})
    PL.append({"name": "face", "brush": "cylinder", "at": [cx, cy, 0.18], "axis": "z", "size": [0.17, 0.04, 0.17], "color": CREAM, "blend": 0, "round": 0})
    for i in range(7):
        a = math.radians(-90 + 30 * i)
        PL.append(c(f"tk{i}", [cx + math.sin(a) * 0.068, cy + math.cos(a) * 0.068, 0.2], [0.022, 0.034, 0.03], SLATE, rot=[0, 0, -math.degrees(a)], mode="sub", round=0))
    PL.append(c("ptr", [cx + 0.02, cy + 0.02, 0.2], [0.03, 0.09, 0.02], JADE, rot=[0, 0, -35], round=0.004))
    MT.append({"name": "hubd", "brush": "cylinder", "at": [cx, cy, 0.2], "axis": "z", "size": [0.05, 0.03, 0.05], "color": BRASS, "blend": 0, "round": 0.004})
    for x in (0.1, 0.24):
        PL.append({"name": f"kn{x}", "brush": "cylinder", "at": [x, 0.085, 0.17], "axis": "z", "size": [0.06, 0.05, 0.06], "color": JADE, "blend": 0, "round": 0.01})
        MT.append({"name": f"kr{x}", "brush": "cylinder", "at": [x, 0.085, 0.152], "axis": "z", "size": [0.075, 0.02, 0.075], "color": BRASS, "blend": 0, "round": 0.004})
    # chrome feet and base band
    MT.append(c("band", [0, 0.045, 0], [0.62, 0.025, 0.32], BRASS, round=0.004))
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append({"name": f"ft{sx}{sz}", "brush": "cylinder", "at": [sx * 0.25, 0.017, sz * 0.11], "size": [0.06, 0.035, 0.06], "color": CHROME, "blend": 0, "round": 0.004})
    return {"layers": [L("Plastic", PL, 0.3), L("Metal", MT, 0.2, 1)]}


def mainframe():
    PL, MT = [], []
    # chrome capped plinth
    MT += [c("plA", [0, 0.05, 0], [1.26, 0.1, 0.86], CHROME, round=0.004), c("plB", [0, 0.115, 0], [1.2, 0.03, 0.8], BRASS, round=0.004)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append(c(f"fo{sx}{sz}", [sx * 0.58, 0.05, sz * 0.38], [0.1, 0.1, 0.1], BRASS, round=0.004))
    # body tiers
    PL.append(c("body", [0, 0.86, 0], [1.14, 1.4, 0.76], CREAM, round=0.004))
    PL.append(c("sh1", [0, 1.62, 0], [1.0, 0.14, 0.66], CREAM2, round=0.004))
    PL.append(c("sh2", [0, 1.73, 0], [0.76, 0.1, 0.54], CREAM, round=0.004))
    MT += [c("capA", [0, 1.545, 0], [1.2, 0.03, 0.8], CHROME, round=0.004), c("capB", [0, 1.8, 0], [0.82, 0.03, 0.6], BRASS, round=0.004)]
    # front: dials row
    for i, x in enumerate((-0.33, 0.0, 0.33)):
        MT.append({"name": f"dr{i}", "brush": "cylinder", "at": [x, 1.36, 0.4], "axis": "z", "size": [0.3, 0.06, 0.3], "color": BRASS, "blend": 0, "round": 0.004})
        PL.append({"name": f"df{i}", "brush": "cylinder", "at": [x, 1.36, 0.42], "axis": "z", "size": [0.24, 0.05, 0.24], "color": CREAM2, "blend": 0, "round": 0})
        for j in range(7):
            a = math.radians(-90 + 30 * j)
            PL.append(c(f"dt{i}{j}", [x + math.sin(a) * 0.1, 1.36 + math.cos(a) * 0.1, 0.44], [0.03, 0.045, 0.03], SLATE, rot=[0, 0, -math.degrees(a)], mode="sub", round=0))
        PL.append(c(f"pt{i}", [x + 0.02, 1.38, 0.44], [0.035, 0.12, 0.025], RED, rot=[0, 0, -30 + 25 * i], round=0.004))
        MT.append({"name": f"dh{i}", "brush": "cylinder", "at": [x, 1.36, 0.45], "axis": "z", "size": [0.06, 0.03, 0.06], "color": BRASS, "blend": 0, "round": 0.004})
    # reels bay: recessed slate bay with two thick reels
    PL.append(c("bay", [0, 0.97, 0.38], [1.0, 0.5, 0.1], SLATE, mode="sub", round=0))
    for i, x in enumerate((-0.26, 0.26)):
        MT.append({"name": f"rf{i}", "brush": "cylinder", "at": [x, 0.97, 0.36], "axis": "z", "size": [0.42, 0.08, 0.42], "color": CHROME, "blend": 0, "round": 0.004})
        for j in range(6):
            a = math.radians(30 + 60 * j)
            MT.append({"name": f"rh{i}{j}", "brush": "cylinder", "at": [x + math.cos(a) * 0.12, 0.97 + math.sin(a) * 0.12, 0.36], "axis": "z", "size": [0.09, 0.12, 0.09], "color": SLATE, "blend": 0, "mode": "sub", "round": 0})
        MT.append({"name": f"rc{i}", "brush": "cylinder", "at": [x, 0.97, 0.37], "axis": "z", "size": [0.1, 0.1, 0.1], "color": JADE, "blend": 0, "round": 0.004})
    MT.append(c("tape", [0, 0.87, 0.35], [0.5, 0.05, 0.05], BRASS, round=0.004))
    # button block + lower doors
    PL.append(c("bp", [0, 0.58, 0.385], [1.0, 0.18, 0.02], SLATE, round=0.004))
    for i in range(8):
        PL.append(c(f"bt{i}", [(i - 3.5) * 0.115, 0.58, 0.4], [0.08, 0.12, 0.04], [RED, JADE, CREAM, JADE][i % 4], round=0.004))
    for i, x in enumerate((-0.27, 0.27)):
        PL.append(c(f"door{i}", [x, 0.31, 0.385], [0.5, 0.38, 0.02], CREAM2, round=0.004))
        for k in range(5):
            PL.append(c(f"flu{i}{k}", [x + (k - 2) * 0.08, 0.31, 0.4], [0.025, 0.3, 0.03], SLATE2, mode="sub", round=0))
        MT.append(c(f"hd{i}", [x + (-0.2 if i else 0.2), 0.31, 0.42], [0.04, 0.16, 0.04], BRASS))
    MT.append(c("belt", [0, 0.7, 0.39], [1.04, 0.025, 0.03], BRASS, round=0.004))
    # sides and back: flutes, band, panels, sunburst
    for s in (-1, 1):
        for k in range(5):
            PL.append(c(f"sf{s}{k}", [s * 0.57, 0.8, (k - 2) * 0.13], [0.03, 1.0, 0.05], SLATE2, mode="sub", round=0))
        MT.append(c(f"sb{s}", [s * 0.58, 1.38, 0], [0.025, 0.06, 0.72], BRASS, round=0))
        MT.append(c(f"sb2{s}", [s * 0.58, 0.22, 0], [0.025, 0.06, 0.72], BRASS, round=0))
        PL.append(c(f"sx{s}", [s * 0.51, 1.62, 0], [0.03, 0.05, 0.4], SLATE2, mode="sub", round=0))
    for i, x in enumerate((-0.28, 0.28)):
        PL.append(c(f"bk{i}", [x, 0.55, -0.385], [0.46, 0.7, 0.03], SLATE2, mode="sub", round=0))
        MT.append(c(f"bkh{i}", [x, 0.55, -0.39], [0.2, 0.2, 0.025], BRASS, rot=[0, 0, 45], round=0.004))
    MT += fan_add("bf", 0, 1.1, -0.395, 9, 70, 0.0, 0.3, 0.06, 0.03, BRASS)
    PL.append(c("bt1", [0, 1.45, -0.385], [1.0, 0.04, 0.03], SLATE2, mode="sub", round=0))
    PL.append(c("bt2", [0, 0.2, -0.385], [1.0, 0.04, 0.03], SLATE2, mode="sub", round=0))
    # shoulder-top relief: brass chevrons
    for i in range(4):
        MT.append(c(f"ch{i}", [(i - 1.5) * 0.17, 1.83, 0.0], [0.08, 0.03, 0.4], BRASS, rot=[0, 45, 0] if False else None, round=0.004))
    return {"layers": [L("Plastic", PL, 0.35), L("Metal", MT, 0.2, 1)]}


T = {"tel": ("tech_deco_telephone", tel), "radio": ("tech_streamline_radio", radio), "main": ("tech_mainframe_cabinet", mainframe)}
BASE = ROOT / "art_deco" / "props" / "tech"
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
