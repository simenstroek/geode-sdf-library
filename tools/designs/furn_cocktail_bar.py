"""Art deco furniture: cocktail bar, radio cabinet, vanity dresser. python tools/designs/furn_cocktail_bar.py [bar radio vanity]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#4e5568", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"
WAL, WAL2, SLATE, GLASS = "#9a6636", "#7d4f28", "#34435a", "#a9d2e2"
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


def cap(n, y0, y1, hl, r, col, **k):
    """Stadium slab: box between two half-round ends, long axis x."""
    return [c(n + "m", [0, (y0 + y1) / 2, 0], [2 * hl, y1 - y0, 2 * r], col, **k)] + [cyl(f"{n}e{s}", [s * hl, y0, 0], [s * hl, y1, 0], r, col, round=0) for s in (-1, 1)]


def fan(n, cx, cy, z, n_rays, span, ln, w, col, r0=0.0, rot_y=0):
    out = []
    for i in range(n_rays):
        a = -span + 2 * span * i / (n_rays - 1)
        r = math.radians(a)
        out.append(c(f"{n}{i}", [cx - math.sin(r) * (r0 + ln / 2), cy + math.cos(r) * (r0 + ln / 2), z], [w, ln, 0.02], col, rot=[0, 0, a], round=0.004))
    return out


def bar():
    MB, MT, WD = [], [], []
    # stepped marble plinth, slab top
    MB += cap("p1", 0.0, 0.06, 1.1, 0.46, MARB, round=0.004) + cap("p2", 0.06, 0.12, 1.1, 0.42, CREAM2, round=0.004)
    MB += cap("slab", 0.80, 0.88, 1.1, 0.4, MARB, round=0.004) + cap("lip", 0.78, 0.80, 1.1, 0.41, CREAM, round=0.004)
    for i in range(11):  # chevron/diamond inlays on the counter top, cream fill
        x = (i - 5) * 0.17
        MB.append(c(f"dia{i}", [x, 0.88, 0.27], [0.09, 0.03, 0.09], CREAM, rot=[0, 45, 0], mode="sub", round=0))
    MB.append(c("line", [0, 0.88, 0.16], [2.2, 0.03, 0.03], CREAM, mode="sub", round=0))
    MB.append(c("line2", [0, 0.88, -0.02], [2.2, 0.03, 0.03], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        MB.append(cyl(f"ring{s}", [s * 1.1, 0.88, 0], [s * 1.1, 0.88, 0], 0.22, CREAM, mode="sub", round=0) if False else cyl(f"ring{s}", [s * 1.1, 0.86, 0], [s * 1.1, 0.9, 0], 0.2, JADE, round=0))
    # walnut body with fluted front, ends round
    WD += cap("body", 0.12, 0.78, 1.1, 0.36, WAL, round=0.004)
    for z in (0.36, -0.36):
        for i in range(21):
            x = (i - 10) * 0.1
            if abs(x) < 0.4 or abs(abs(x) - 0.7) < 0.06:
                continue
            WD.append(c(f"fl{z}{i}", [x, 0.45, z], [0.04, 0.58, 0.04], CREAM, mode="sub", round=0))
    # red lacquer front panel + sunburst
    WD.append(c("rp", [0, 0.45, 0.37], [0.8, 0.6, 0.02], RED, round=0.004))
    MT += fan("ray", 0, 0.2, 0.388, 9, 72, 0.3, 0.05, BRASS, r0=0.0)
    MT.append(cyl("hub", [0, 0.2, 0.37], [0, 0.2, 0.405], 0.07, BRASS, round=0.004))
    MT.append(cyl("jd", [0, 0.2, 0.405], [0, 0.2, 0.415], 0.04, JADE, round=0))
    # pilasters + speed-line bands
    for s in (-1, 1):
        for x in (s * 0.7,):
            MT.append(c(f"pil{s}", [x, 0.45, 0.375], [0.08, 0.64, 0.03], BRASS, round=0.004))
        MT.append(cyl(f"bandA{s}", [s * 1.1, 0.30, 0], [s * 1.1, 0.34, 0], 0.375, BRASS, round=0))
        MT.append(cyl(f"bandB{s}", [s * 1.1, 0.62, 0], [s * 1.1, 0.66, 0], 0.375, BRASS, round=0))
    for y in (0.30, 0.62):
        for z in (0.37, -0.37):
            MT.append(c(f"band{y}{z}", [0, y + 0.02, z], [2.2, 0.04, 0.02], BRASS, round=0))
    # foot rail block + brackets
    MT.append(cyl("rail", [-1.1, 0.24, 0.45], [1.1, 0.24, 0.45], 0.05, BRASS, round=0.01))
    for x in (-1.1, -0.55, 0, 0.55, 1.1):
        MT.append(c(f"br{x}", [x, 0.17, 0.43], [0.12, 0.22, 0.12], BRASS, round=0.01))
    # back: doors with grooves, brass pulls
    for i, x in enumerate((-0.8, 0.0, 0.8)):
        WD.append(c(f"bk{i}", [x, 0.45, -0.375], [0.7, 0.56, 0.03], WAL2, round=0.004))
        WD.append(c(f"bkg{i}", [x, 0.45, -0.39], [0.4, 0.3, 0.03], CREAM, mode="sub", round=0))
        MT.append(c(f"pl{i}", [x, 0.45, -0.4], [0.07, 0.2, 0.05], BRASS, round=0.2))
    # stepped back shelf unit with chunky jade decanters
    WD.append(c("ta", [0, 0.94, -0.225], [2.0, 0.12, 0.35], WAL, round=0.01))
    WD.append(c("tb", [0, 1.04, -0.30], [1.4, 0.12, 0.20], CREAM2, round=0.01))
    WD.append(c("tc", [0, 1.1 - 0.02, -0.30], [0.6, 0.04, 0.2], WAL2, round=0.005))
    for i in range(9):
        WD.append(c(f"tag{i}", [(i - 4) * 0.2, 0.94, -0.05], [0.07, 0.07, 0.04], CREAM, mode="sub", round=0))
        MB.append(cyl(f"dec{i}", [(i - 4) * 0.2, 0.88, -0.13], [(i - 4) * 0.2, 1.0, -0.13], 0.055, JADE if i % 2 else RED, round=0.004)) if abs((i - 4) * 0.2) > 0.7 else None
    MB = [m for m in MB if m]
    for i in range(5):
        x = (i - 2) * 0.28
        MB.append(cyl(f"decb{i}", [x, 1.0, -0.12], [x, 1.1, -0.12], 0.06, JADE if i % 2 == 0 else RED, round=0.004))
        MT.append(cyl(f"stop{i}", [x, 1.1, -0.12], [x, 1.13, -0.12], 0.035, BRASS, round=0))
    for s in (-1, 1):
        MT.append(c(f"tcap{s}", [s * 0.95, 1.005, -0.225], [0.2, 0.02, 0.37], BRASS, round=0.004))
    MT.append(c("tbcap", [0, 1.105, -0.30], [1.42, 0.03, 0.22], BRASS, round=0.004)) if False else None
    MT = [m for m in MT if m]
    return {"layers": [L("Marble", MB, 0.2), L("Metal", MT, 0.25, 1), L("Wood", WD, 0.45)]}


def radio():
    WD, MT, PL = [], [], []
    WD.append(c("base", [0, 0.03, 0], [0.7, 0.06, 0.4], WAL2, round=0.03))
    WD.append(c("body", [0, 0.37, 0], [0.64, 0.62, 0.36], WAL, round=0.1))
    WD.append(c("sh1", [0, 0.75, 0], [0.5, 0.14, 0.32], CREAM2, round=0.1))
    WD.append(c("sh2", [0, 0.86, 0], [0.34, 0.08, 0.28], WAL, round=0.15))
    # speed-line grooves on sides, cream filled; chevron on back
    for s in (-1, 1):
        for y in (0.2, 0.3, 0.4, 0.5, 0.6):
            WD.append(c(f"sg{s}{y}", [s * 0.32, y, 0], [0.04, 0.035, 0.26], CREAM, mode="sub", round=0))
        for y in (0.74, 0.78):
            WD.append(c(f"ug{s}{y}", [s * 0.25, y, 0], [0.04, 0.03, 0.2], WAL2, mode="sub", round=0))
    for i in range(3):
        WD.append(c(f"bg{i}", [0, 0.2 + i * 0.17, -0.18], [0.46, 0.05, 0.04], CREAM, mode="sub", round=0))
    WD.append(c("bgv", [0, 0.37, -0.18], [0.05, 0.5, 0.04], CREAM, mode="sub", round=0))
    WD.append(c("tg", [0, 0.9, 0.0], [0.2, 0.03, 0.2], CREAM, mode="sub", round=0))
    for x in (-0.12, 0.12):
        WD.append(c(f"ut{x}", [x, 0.0, 0], [0.06, 0.03, 0.3], WAL, mode="sub", round=0))
    # front: pilasters, band
    for s in (-1, 1):
        MT.append(c(f"pil{s}", [s * 0.3, 0.37, 0.185], [0.05, 0.6, 0.03], BRASS, round=0.004))
    MT.append(c("band", [0, 0.685, 0.185], [0.64, 0.04, 0.03], BRASS, round=0.004))
    MT.append(c("band2", [0, 0.065, 0.185], [0.64, 0.03, 0.03], BRASS, round=0.004))
    # big round dial
    MT.append(cyl("ring", [0, 0.52, 0.17], [0, 0.52, 0.22], 0.15, BRASS, round=0.004))
    PL.append(cyl("face", [0, 0.52, 0.2], [0, 0.52, 0.235], 0.115, CREAM, round=0))
    for i in range(9):
        a = math.radians(-72 + 18 * i)
        PL.append(c(f"tk{i}", [math.sin(a) * 0.088, 0.52 + math.cos(a) * 0.088, 0.235], [0.018, 0.035, 0.02], WAL2, rot=[0, 0, -math.degrees(a)], mode="sub", round=0))
    PL.append(c("ptr", [0.025, 0.55, 0.24], [0.03, 0.09, 0.02], RED, rot=[0, 0, -20], round=0.004))
    PL.append(cyl("hubd", [0, 0.52, 0.235], [0, 0.52, 0.255], 0.03, JADE, round=0))
    for s in (-1, 1):
        PL.append(cyl(f"kn{s}", [s * 0.225, 0.52, 0.17], [s * 0.225, 0.52, 0.235], 0.04, JADE, round=0.006))
        MT.append(cyl(f"knr{s}", [s * 0.225, 0.52, 0.17], [s * 0.225, 0.52, 0.2], 0.052, BRASS, round=0.004))
    # sunburst speaker grille
    PL.append(c("gp", [0, 0.2, 0.185], [0.5, 0.24, 0.03], CREAM, round=0.04))
    for i in range(9):
        a = -64 + 16 * i
        r = math.radians(a)
        PL.append(c(f"gr{i}", [-math.sin(r) * 0.1, 0.09 + math.cos(r) * 0.1, 0.2], [0.03, 0.2, 0.03], BRASS, rot=[0, 0, a], mode="sub", round=0))
    return {"layers": [L("Wood", WD, 0.4), L("Metal", MT, 0.2, 1), L("Plastic", PL, 0.3)]}


def vanity():
    WD, MT, GL = [], [], []
    WD.append(c("plinth", [0, 0.05, 0], [1.12, 0.1, 0.44], WAL2, round=0.02))
    for i in range(4):
        x = (i - 1.5) * 0.28
        WD.append(c(f"pg{i}", [x, 0.05, 0.22], [0.1, 0.05, 0.04], CREAM, mode="sub", round=0))
    WD.append(c("body", [0, 0.46, 0], [1.2, 0.72, 0.5], SLATE, round=0.015))
    WD.append(c("top", [0, 0.86, 0], [1.26, 0.08, 0.56], CREAM, round=0.015))
    WD.append(c("top2", [0, 0.9, -0.0], [1.0, 0.04, 0.4], CREAM2, round=0.01))
    for i in range(5):  # diamond inlays on the stepped top
        WD.append(c(f"dia{i}", [(i - 2) * 0.17, 0.92, 0.12], [0.09, 0.03, 0.09], WAL, rot=[0, 45, 0], mode="sub", round=0))
    WD.append(c("tline", [0, 0.92, 0.0], [0.9, 0.03, 0.03], WAL2, mode="sub", round=0))
    for s in (-1, 1):  # side flutes (cream) and back grooves
        for j in range(3):
            WD.append(c(f"sf{s}{j}", [s * 0.6, 0.46, (j - 1) * 0.14], [0.04, 0.5, 0.05], CREAM, mode="sub", round=0))
    for j in range(4):
        WD.append(c(f"bgv{j}", [(j - 1.5) * 0.28, 0.46, -0.25], [0.06, 0.5, 0.04], CREAM, mode="sub", round=0))
    WD.append(c("bgh", [0, 0.46, -0.25], [1.1, 0.06, 0.04], CREAM, mode="sub", round=0))
    # drawers: top 3, mid 2, bottom 2
    rows = [(0.70, 0.16, [(-0.38, 0.34), (0, 0.34), (0.38, 0.34)], WAL), (0.48, 0.2, [(-0.285, 0.53), (0.285, 0.53)], CREAM2), (0.24, 0.2, [(-0.285, 0.53), (0.285, 0.53)], WAL)]
    for r, (y, h, cols, col) in enumerate(rows):
        for k, (x, w) in enumerate(cols):
            n = f"d{r}{k}"
            WD.append(c(n, [x, y, 0.262], [w, h, 0.03], col, round=0.02))
            g = CREAM if col == WAL else WAL2
            WD.append(c(n + "g", [x, y + h / 2 - 0.035, 0.28], [w - 0.1, 0.025, 0.03], g, mode="sub", round=0))
            if r == 1:
                WD.append(c(n + "v1", [x - 0.18, y - 0.03, 0.28], [0.14, 0.03, 0.03], WAL2, rot=[0, 0, 28], mode="sub", round=0))
                WD.append(c(n + "v2", [x + 0.18, y - 0.03, 0.28], [0.14, 0.03, 0.03], WAL2, rot=[0, 0, -28], mode="sub", round=0))
            MT.append(c(n + "p", [x, y - 0.015 if r != 0 else y - 0.01, 0.285], [0.16 if r else 0.12, 0.045, 0.05], BRASS, round=0.25))
    for sx in (-1, 1):
        for sz in (-1, 1):
            MT.append(c(f"cp{sx}{sz}", [sx * 0.6, 0.46, sz * 0.25], [0.06, 0.72, 0.06], BRASS, round=0.004))
    MT.append(c("tband", [0, 0.82, 0.275], [1.2, 0.03, 0.03], BRASS, round=0.004))
    # stepped mirror frame
    WD.append(c("f1", [0, 1.2, -0.15], [0.96, 0.6, 0.1], CREAM, round=0.012))
    WD.append(c("f2", [0, 1.2, -0.10], [0.8, 0.48, 0.06], WAL, round=0.012))
    for s in (-1, 1):
        WD.append(c(f"fg{s}", [s * 0.45, 1.2, -0.1], [0.04, 0.5, 0.03], WAL2, mode="sub", round=0))
        WD.append(c(f"fb{s}", [s * 0.4, 1.2, -0.2], [0.06, 0.5, 0.03], WAL2, mode="sub", round=0))
    WD.append(c("cr1", [0, 1.57, -0.15], [0.7, 0.14, 0.1], CREAM2, round=0.012))
    WD.append(c("cr2", [0, 1.68, -0.15], [0.36, 0.08, 0.1], CREAM, round=0.012))
    MT += fan("ray", 0, 1.5, -0.095, 7, 56, 0.12, 0.04, BRASS)
    MT.append(c("cpb", [0, 1.71, -0.095], [0.3, 0.025, 0.02], BRASS, round=0.004))
    GL.append(c("mirror", [0, 1.2, -0.07], [0.6, 0.36, 0.03], GLASS, round=0.005))
    for s in (-1, 1):  # chunky stepped wings with brass caps
        WD.append(c(f"w{s}", [s * 0.6, 1.06, -0.15], [0.12, 0.3, 0.1], WAL, round=0.01))
        MT.append(c(f"wc{s}", [s * 0.6, 1.22, -0.15], [0.14, 0.03, 0.12], BRASS, round=0.004))
    return {"layers": [L("Wood", WD, 0.35), L("Metal", MT, 0.2, 1), L("Glass", GL, 0.05)]}


BASE = ROOT / "art_deco" / "props" / "furniture"
T = {"bar": ("furn_cocktail_bar", bar), "radio": ("furn_radio_cabinet", radio), "vanity": ("furn_vanity_dresser", vanity)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
