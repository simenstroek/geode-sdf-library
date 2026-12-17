"""Art deco: sofa, ticket booth, newsstand kiosk. python tools/designs/furn_deco_sofa.py [sofa booth kiosk]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME, GLASS = "#ece0bf", "#d6c391", "#4e5568", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc", "#a9d2e2"
WAL, WAL2 = "#9a6636", "#7d4f28"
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


def fan(n, cx, cy, z, k, span, d, ln, wd, th, col=BRASS):
    out = []
    for i in range(k):
        a = -span + 2 * span * i / (k - 1)
        r = math.radians(a)
        out.append(c(f"{n}{i}", [cx - math.sin(r) * d, cy + math.cos(r) * d, z], [wd, ln, th], col, rot=[0, 0, a], round=0.004))
    out.append(cyl(n + "hub", [cx, cy, z - th / 2], [cx, cy, z + th / 2 + 0.01], 0.07, col, round=0.004))
    return out


def sofa():
    AC, MT = [], []
    # chrome stepped plinth with underside relief
    MT.append(c("p1", [0, 0.04, 0], [2.14, 0.08, 0.82], CHROME, round=0.004))
    MT.append(c("p2", [0, 0.11, 0], [2.04, 0.06, 0.76], BRASS, round=0.004))
    for x in (-0.7, 0, 0.7):
        MT.append(c(f"pu{x}", [x, 0.0, 0], [0.4, 0.03, 0.5], BRASS, mode="sub", round=0))
    for s in (-1, 1):
        MT.append(c(f"pf{s}", [s * 0.8, 0.045, 0.41], [0.3, 0.03, 0.02], BRASS, round=0))
    # body: seat, back, arms
    AC.append(c("seat", [0, 0.27, 0.05], [1.62, 0.26, 0.74], RED, round=0.06))
    AC.append(c("back", [0, 0.5, -0.31], [2.18, 0.66, 0.24], RED, round=0.06))
    AC.append(c("crest", [0, 0.82, -0.32], [1.3, 0.1, 0.2], RED, round=0.08))
    for s in (-1, 1):
        AC.append(c(f"arm{s}", [s * 0.95, 0.38, 0.0], [0.3, 0.52, 0.84], RED, round=0.08))
        AC.append(c(f"armtop{s}", [s * 0.95, 0.66, 0.0], [0.34, 0.06, 0.8], RED, round=0.1))
    # channel grooves, cream-filled: back front/rear vertical, seat front, arm sides and fronts
    for i in range(9):
        x = (i - 4) * 0.2
        AC.append(c(f"bg{i}", [x, 0.5, -0.19], [0.035, 0.52, 0.03], CREAM, mode="sub", round=0))
        AC.append(c(f"br{i}", [x, 0.5, -0.435], [0.035, 0.52, 0.03], CREAM, mode="sub", round=0))
    for i in range(7):
        AC.append(c(f"sg{i}", [(i - 3) * 0.24, 0.27, 0.43], [0.035, 0.2, 0.03], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        for j in range(4):
            y = 0.2 + j * 0.13
            AC.append(c(f"ag{s}{j}", [s * 1.1, y, 0.0], [0.03, 0.04, 0.7], CREAM, mode="sub", round=0))
            AC.append(c(f"af{s}{j}", [s * 0.95, y, 0.42], [0.2, 0.04, 0.03], CREAM, mode="sub", round=0))
            AC.append(c(f"ai{s}{j}", [s * 0.8, y + 0.04, 0.0], [0.03, 0.04, 0.6], CREAM, mode="sub", round=0)) if False else None
    AC = [a for a in AC if a]
    # brass: arm end bands, back top band, sunburst on the back rear and a small one on front crest
    for s in (-1, 1):
        MT.append(c(f"ab{s}", [s * 0.95, 0.31, 0.0], [0.33, 0.035, 0.86], BRASS, round=0.004))
        MT.append(c(f"abt{s}", [s * 0.95, 0.695, 0.0], [0.36, 0.03, 0.82], BRASS, round=0.004))
    MT.append(c("bb", [0, 0.865, -0.32], [1.34, 0.03, 0.22], BRASS, round=0.004))
    MT += fan("rear", 0, 0.45, -0.445, 7, 60, 0.12, 0.24, 0.07, 0.03)
    MT += fan("cr", 0, 0.82, -0.22, 5, 50, 0.04, 0.08, 0.04, 0.02)
    return {"layers": [L("Accent", AC, 0.6), L("Metal", MT, 0.2, 1)]}


def booth():
    ST, MB, MT, GL = [], [], [], []
    # black marble (slate) stepped base with cream fillets
    MB.append(c("b1", [0, 0.06, 0], [1.6, 0.12, 1.2], MARB, round=0.004))
    MB.append(c("b2", [0, 0.36, 0], [1.44, 0.48, 1.04], MARB, round=0.004))
    ST.append(c("b3", [0, 0.64, 0], [1.5, 0.08, 1.1], CREAM2, round=0.004))
    for s in (-1, 1):  # base panels: cream inlaid chevron-ish diamonds on sides, front
        MB.append(c(f"bd{s}", [s * 0.73, 0.36, 0], [0.04, 0.2, 0.2], CREAM, rot=[45, 0, 0], mode="sub", round=0))
    for x in (-0.45, 0.45):
        MB.append(c(f"bf{x}", [x, 0.36, 0.52], [0.2, 0.2, 0.04], CREAM, rot=[0, 0, 45], mode="sub", round=0))
        MB.append(c(f"bk{x}", [x, 0.36, -0.52], [0.2, 0.2, 0.04], CREAM, rot=[0, 0, 45], mode="sub", round=0))
    # stone body with four stout corner piers and wall panels
    ST.append(c("body", [0, 1.4, 0], [1.4, 1.5, 0.98], CREAM, round=0.01))
    for sx in (-1, 1):
        for sz in (-1, 1):
            ST.append(c(f"pier{sx}{sz}", [sx * 0.67, 1.4, sz * 0.5], [0.2, 1.5, 0.2], CREAM2, round=0.01))
            MT.append(c(f"pc{sx}{sz}", [sx * 0.67, 0.69, sz * 0.5], [0.24, 0.05, 0.24], BRASS, round=0.004))
    # service opening on the front: recessed with glass at the back, brass frame, counter ledge
    ST.append(c("win", [0, 1.55, 0.35], [0.82, 0.6, 0.4], CREAM, mode="sub", round=0))
    GL.append(c("pane", [0, 1.55, 0.18], [0.8, 0.58, 0.04], GLASS, round=0.004))
    GL.append(c("slot", [0, 1.33, 0.2], [0.34, 0.07, 0.1], CREAM, mode="sub", round=0))
    MT.append(c("fT", [0, 1.9, 0.5], [1.04, 0.1, 0.1], BRASS, round=0.004))
    MT.append(c("fB", [0, 1.25, 0.5], [1.04, 0.1, 0.1], BRASS, round=0.004))
    for s in (-1, 1):
        MT.append(c(f"fS{s}", [s * 0.47, 1.575, 0.5], [0.1, 0.65, 0.1], BRASS, round=0.004))
    MT.append(c("ledge", [0, 1.17, 0.57], [1.2, 0.07, 0.2], BRASS, round=0.004))
    for s in (-1, 1):
        MT.append(c(f"ledges{s}", [s * 0.5, 1.0, 0.54], [0.16, 0.3, 0.1], BRASS, round=0.004))
    # fluted wall faces beside window, below ledge: cream-filled flutes in stone are same colour so use brass-filled vertical grooves
    for x in (-0.6, 0.6):
        for k in (-1, 0, 1):
            ST.append(c(f"fl{x}{k}", [x + k * 0.07, 1.55, 0.495], [0.035, 1.0, 0.03], BRASS, mode="sub", round=0))
    for i in range(4):
        ST.append(c(f"flw{i}", [(i - 1.5) * 0.28, 0.93, 0.495], [0.05, 0.3, 0.03], BRASS, mode="sub", round=0))
    # sides: a small window each with glass and brass frame; back: door with panels
    for s in (-1, 1):
        ST.append(c(f"sw{s}", [s * 0.62, 1.55, 0.0], [0.3, 0.5, 0.5], CREAM, mode="sub", round=0))
        GL.append(c(f"sp{s}", [s * 0.57, 1.55, 0.0], [0.06, 0.48, 0.48], GLASS, round=0.004))
        for dz in (-0.29, 0.29):
            MT.append(c(f"sfv{s}{dz}", [s * 0.715, 1.55, dz], [0.04, 0.68, 0.1], BRASS, round=0.004))
            MT.append(c(f"sfh{s}{dz}", [s * 0.715, 1.55 + dz, 0], [0.04, 0.1, 0.68], BRASS, round=0.004))
        for k in (-1, 1):
            ST.append(c(f"sg{s}{k}", [s * 0.71, 0.98, k * 0.22], [0.03, 0.3, 0.05], BRASS, mode="sub", round=0))
    MT.append(c("door", [0, 1.35, -0.51], [0.7, 1.4, 0.04], BRASS, round=0.004))
    ST.append(c("dp1", [0, 1.65, -0.535], [0.44, 0.36, 0.03], CREAM, mode="sub", round=0))
    ST.append(c("dp2", [0, 1.1, -0.535], [0.44, 0.36, 0.03], CREAM, mode="sub", round=0))
    MT.append(c("hdl", [0.25, 1.35, -0.56], [0.05, 0.22, 0.06], BRASS, round=0.2))
    MT.append(c("hdlb", [-0.25, 1.35, -0.56], [0.05, 0.22, 0.06], BRASS, round=0.2))
    # stepped roof on stout slabs, chevron bands, sunburst fan front, finial
    ST.append(c("r1", [0, 2.2, 0], [1.6, 0.14, 1.2], CREAM, round=0.006))
    MT.append(c("rb", [0, 2.115, 0], [1.64, 0.04, 1.24], BRASS, round=0.004))
    ST.append(c("r2", [0, 2.34, 0], [1.28, 0.14, 0.92], CREAM2, round=0.006))
    ST.append(c("r3", [0, 2.47, 0], [0.9, 0.12, 0.62], CREAM, round=0.006))
    ST.append(c("r4", [0, 2.57, 0], [0.5, 0.1, 0.34], CREAM2, round=0.006))
    for z in (0.61, -0.61):
        for i in range(5):
            ST.append(c(f"rg{z}{i}", [(i - 2) * 0.3, 2.2, z], [0.06, 0.08, 0.03], BRASS, mode="sub", round=0))
    for s in (-1, 1):
        for k in (-1, 0, 1):
            ST.append(c(f"rs{s}{k}", [s * 0.81, 2.2, k * 0.3], [0.03, 0.08, 0.06], BRASS, mode="sub", round=0))
    MT += fan("fan", 0, 1.98, 0.5, 7, 62, 0.07, 0.2, 0.06, 0.04)
    MT.append(c("fin", [0, 2.595, 0], [0.4, 0.04, 0.24], BRASS, round=0.004))
    for s in (-1, 1):
        MT.append(c(f"fu{s}", [s * 0.5, 1.92, 0.5], [0.1, 0.06, 0.1], JADE, round=0.004))
        MT.append(c(f"jd{s}", [s * 0.67, 2.15, 0.62], [0.12, 0.12, 0.04], JADE, rot=[0, 0, 45], round=0.004))
    return {"layers": [L("Stone", ST, 0.7), L("Marble", MB, 0.2), L("Metal", MT, 0.2, 1), L("Glass", GL, 0.05)]}


def kiosk():
    WD, AC, MT = [], [], []
    W, D = 2.14, 1.16
    # stepped walnut plinth
    WD.append(c("p1", [0, 0.06, 0], [W, 0.12, D], WAL2, round=0.004))
    WD.append(c("p2", [0, 0.15, 0], [W - 0.1, 0.06, D - 0.1], WAL, round=0.004))
    # lacquer red body with fluted side/front panels (cream fill)
    AC.append(c("body", [0, 0.6, -0.04], [W - 0.14, 0.84, D - 0.2], RED, round=0.01))
    for i in range(7):
        x = (i - 3) * 0.28
        AC.append(c(f"ff{i}", [x, 0.6, 0.44], [0.1, 0.62, 0.05], CREAM, mode="sub", round=0)) if abs(x) > 0.1 or True else None
    for s in (-1, 1):
        for j in range(5):
            AC.append(c(f"sf{s}{j}", [s * 0.97, 0.6, (j - 2) * 0.17], [0.05, 0.62, 0.07], CREAM, mode="sub", round=0))
    for i in range(7):
        AC.append(c(f"bf{i}", [(i - 3) * 0.28, 0.6, -0.62], [0.1, 0.62, 0.05], CREAM, mode="sub", round=0))
    # walnut counter ledge proud of the front, brass nosing
    WD.append(c("ledge", [0, 1.08, 0.12], [W, 0.1, D - 0.2 + 0.28], WAL, round=0.008))
    MT.append(c("nose", [0, 1.04, 0.69], [W - 0.04, 0.05, 0.03], BRASS, round=0.004))
    for i in range(5):
        WD.append(c(f"lg{i}", [(i - 2) * 0.4, 1.13, 0.5], [0.12, 0.03, 0.12], CREAM, rot=[0, 45, 0], mode="sub", round=0))
    # four stout walnut piers, brass caps and feet
    for sx in (-1, 1):
        for sz in (-1, 1):
            WD.append(c(f"pier{sx}{sz}", [sx * 0.97, 1.55, sz * 0.46], [0.2, 0.9, 0.2], WAL, round=0.008))
            MT.append(c(f"pf{sx}{sz}", [sx * 0.97, 1.115, sz * 0.46], [0.24, 0.04, 0.24], BRASS, round=0.004))
            MT.append(c(f"pc{sx}{sz}", [sx * 0.97, 2.0, sz * 0.46], [0.24, 0.05, 0.24], BRASS, round=0.004))
    # back wall of the open bay: jade panel, shelves with chunky stock blocks
    WD.append(c("back", [0, 1.55, -0.5], [1.74, 0.9, 0.12], WAL2, round=0.006))
    AC.append(c("jade", [0, 1.55, -0.435], [1.5, 0.7, 0.03], RED, round=0.004)) if False else None
    MT.append(c("jade", [0, 1.55, -0.435], [1.5, 0.7, 0.03], JADE, round=0.004))
    for x in (-0.5, 0.5):
        MT.append(c(f"jv{x}", [x, 1.55, -0.42], [0.05, 0.7, 0.03], BRASS, round=0))
    WD.append(c("shelf", [0, 1.42, -0.3], [1.7, 0.08, 0.34], WAL, round=0.006))
    WD.append(c("shelf2", [0, 1.72, -0.34], [1.7, 0.08, 0.26], WAL, round=0.006))
    for i in range(6):
        x = (i - 2.5) * 0.28
        AC.append(c(f"mag{i}", [x, 1.52, -0.3], [0.2, 0.12, 0.2], RED if i % 2 else CREAM, round=0.005))
        AC.append(c(f"mg{i}", [x, 1.82, -0.34], [0.2, 0.12, 0.16], CREAM if i % 2 else RED, round=0.005))
    # side red panels with fluting, open above
    for s in (-1, 1):
        AC.append(c(f"sp{s}", [s * 0.99, 1.3, 0.0], [0.04, 0.35, 0.72], RED, round=0.005)) if False else None
        WD.append(c(f"sidew{s}", [s * 0.97, 1.3, 0.0], [0.1, 0.34, 0.72], WAL2, round=0.006))
        for k in (-1, 0, 1):
            WD.append(c(f"sidg{s}{k}", [s * 1.02, 1.3, k * 0.2], [0.04, 0.2, 0.06], CREAM, mode="sub", round=0))
    for i in range(5):
        WD.append(c(f"bw{i}", [(i - 2) * 0.34, 1.55, -0.56], [0.12, 0.7, 0.05], WAL, mode="sub", round=0))
    # roof: thick stepped sunburst crown
    WD.append(c("beam", [0, 2.0, 0.46], [W - 0.2, 0.1, 0.22], WAL, round=0.006))
    AC.append(c("r1", [0, 2.12, 0], [W, 0.16, D], RED, round=0.006))
    MT.append(c("rb", [0, 2.025, 0], [W + 0.02, 0.04, D + 0.02], BRASS, round=0.004))
    AC.append(c("r2", [0, 2.27, 0], [1.6, 0.14, 0.9], WAL if False else RED, round=0.006))
    WD.append(c("r3", [0, 2.39, 0], [1.1, 0.1, 0.6], WAL, round=0.006))
    for i in range(7):
        AC.append(c(f"rg{i}", [(i - 3) * 0.3, 2.12, D / 2], [0.1, 0.1, 0.03], CREAM, mode="sub", round=0))
    for s in (-1, 1):
        for k in (-2, -1, 0, 1, 2):
            AC.append(c(f"rs{s}{k}", [s * W / 2, 2.12, k * 0.2], [0.03, 0.1, 0.1], CREAM, mode="sub", round=0))
    for i in range(5):
        AC.append(c(f"rk{i}", [(i - 2) * 0.35, 2.12, -D / 2], [0.1, 0.1, 0.03], CREAM, mode="sub", round=0))
    MT += fan("fan", 0, 2.0, 0.0, 9, 70, 0.0, 0.0, 0.0, 0.0) if False else []
    # sunburst on the front of the crown tier r2
    out = []
    for i in range(9):
        a = -64 + 16 * i
        r = math.radians(a)
        out.append(c(f"ray{i}", [-math.sin(r) * 0.12, 2.27 - 0.07 + math.cos(r) * 0.12 + 0.0, 0.46], [0.06, 0.24, 0.04], BRASS, rot=[0, 0, a], round=0.004))
    MT += out
    MT.append(cyl("hub", [0, 2.2, 0.44], [0, 2.2, 0.49], 0.09, BRASS, round=0.004))
    MT.append(cyl("hubj", [0, 2.2, 0.49], [0, 2.2, 0.51], 0.05, JADE, round=0))
    MT.append(c("cap", [0, 2.45, 0], [0.7, 0.04, 0.4], BRASS, round=0.004))
    return {"layers": [L("Wood", WD, 0.4), L("Accent", AC, 0.5), L("Metal", MT, 0.2, 1)]}


BASE = ROOT / "art_deco" / "props"
T = {"sofa": ("furniture/furn_deco_sofa", sofa), "booth": ("street/street_ticket_booth", booth), "kiosk": ("street/street_newsstand_kiosk", kiosk)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
