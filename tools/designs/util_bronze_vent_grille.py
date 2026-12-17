"""Art deco utilities: sunburst vent grille, chevron radiator cover, mail pillar. python tools/designs/util_bronze_vent_grille.py [grille radiator pillar]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/architecture/utilities"
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#efe3c2", "#d9c795", "#454859", "#d4a43a", "#2f9a73", "#b8281e", "#d8dfe4"


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def cyl(n, a, b, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": col, "blend": 0, "round": k.pop("round", 0.006), **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def grille():
    ST, MT, AC = [], [], []
    ST.append(c("frame", [0, 0.6, 0], [1.2, 1.2, 0.3], CREAM, round=0.01))
    ST.append(c("open", [0, 0.6, 0], [0.9, 0.9, 0.4], JADE, mode="sub", round=0))
    ST.append(c("step", [0, 0.6, 0.13], [1.0, 1.0, 0.1], CREAM2, mode="sub", round=0))
    # corner diamonds, brass bezel bars, plinth band
    for sx in (-1, 1):
        for sy in (-1, 1):
            AC.append(c(f"dm{sx}{sy}", [sx * 0.54, 0.6 + sy * 0.54, 0.15], [0.08, 0.08, 0.03], JADE, rot=[0, 0, 45], round=0))
            MT.append(c(f"dmb{sx}{sy}", [sx * 0.54, 0.6 + sy * 0.54, 0.16], [0.035, 0.035, 0.03], BRASS, rot=[0, 0, 45], round=0))
    for sy in (-1, 1):
        MT.append(c(f"bz{sy}", [0, 0.6 + sy * 0.53, 0.155], [0.78, 0.06, 0.02], BRASS, round=0.004))
        MT.append(c(f"bx{sy}", [sy * 0.53, 0.6, 0.155], [0.06, 0.78, 0.02], BRASS, round=0.004))
    # backing plate (jade), rays, hub
    AC.append(c("back", [0, 0.6, -0.125], [0.92, 0.92, 0.07], JADE, round=0))
    n = 16
    for i in range(n):
        a = i * 360 / n + 360 / n / 2
        r = math.radians(a)
        dx, dy = math.sin(r), math.cos(r)
        end = 0.45 / max(abs(dx), abs(dy)) + 0.06
        s, e = 0.08, end
        ln = e - s
        mid = (s + e) / 2
        MT.append(c(f"ray{i}", [dx * mid, 0.6 + dy * mid, 0.0], [0.065, ln, 0.18], BRASS, rot=[0, 0, -a], round=0.006))
    MT.append(cyl("hub", [0, 0.6, -0.05], [0, 0.6, 0.12], 0.15, BRASS, round=0.01))
    AC.append(cyl("hubj", [0, 0.6, 0.12], [0, 0.6, 0.15], 0.08, RED, round=0))
    # sides and top: vertical flutes, back: diamond on jade
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            ST.append(c(f"fl{sx}{k}", [sx * 0.6, 0.6, k * 0.08], [0.06, 1.0, 0.04], BRASS, mode="sub", round=0))
    for k in (-1, 0, 1):
        ST.append(c(f"ft{k}", [0, 1.2, k * 0.08], [1.0, 0.06, 0.04], BRASS, mode="sub", round=0))
        ST.append(c(f"fb{k}", [0, 0.0, k * 0.08], [1.0, 0.06, 0.04], BRASS, mode="sub", round=0))
    MT.append(c("bdia", [0, 0.6, -0.165], [0.5, 0.5, 0.03], BRASS, rot=[0, 0, 45], round=0.004))
    AC.append(c("bdia2", [0, 0.6, -0.18], [0.24, 0.24, 0.03], RED, rot=[0, 0, 45], round=0))
    return {"layers": [L("Stone", ST, 0.7), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


def radiator():
    ST, MB, MT, AC = [], [], [], []
    MB.append(c("plinth", [0, 0.05, 0], [2.04, 0.1, 0.44], MARB, round=0.008))
    ST.append(c("body", [0, 0.43, 0], [2.0, 0.66, 0.4], CREAM, round=0.01))
    ST.append(c("open", [0, 0.42, 0.1], [1.7, 0.5, 0.36], RED, mode="sub", round=0))
    # chevron bars: 4 units x 3 stacked
    ang, half = 30, 0.21
    for u in range(4):
        cx = -0.63 + u * 0.42
        for j in range(3):
            y = 0.205 + j * 0.13 + 0.06
            for s in (-1, 1):
                MT.append(c(f"ch{u}{j}{s}", [cx + s * half / 2, y + 0.06, 0.04], [half / math.cos(math.radians(ang)) + 0.01, 0.06, 0.2], BRASS, rot=[0, 0, -ang * s], round=0.006))
    for s in (-1, 1):
        AC.append(c(f"dm{s}", [s * 0.925, 0.42, 0.205], [0.11, 0.11, 0.03], JADE, rot=[0, 0, 45], round=0))
        MT.append(c(f"dmb{s}", [s * 0.925, 0.42, 0.22], [0.05, 0.05, 0.03], BRASS, rot=[0, 0, 45], round=0))
    # chrome edge bands, stepped top
    MT.append(c("band", [0, 0.79, 0], [2.04, 0.06, 0.44], CHROME, round=0.006))
    MT.append(c("band0", [0, 0.1, 0], [2.02, 0.03, 0.42], CHROME, round=0.004))
    ST.append(c("t1", [0, 0.86, 0], [1.9, 0.08, 0.38], CREAM, round=0.008))
    ST.append(c("t2", [0, 0.94, 0], [1.5, 0.08, 0.32], CREAM2, round=0.008))
    AC.append(c("t3", [0, 0.985, 0], [0.9, 0.03, 0.24], JADE, round=0.004))
    MT.append(c("t4", [0, 0.99, 0.0], [0.3, 0.02, 0.3], BRASS, round=0.004))
    for k in (-1, 0, 1):
        MT.append(c(f"tb{k}", [k * 0.55, 0.9, 0.2], [0.3, 0.04, 0.02], BRASS, round=0.003))
    # sides: flutes; back: recess with brass diamond
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            ST.append(c(f"fl{sx}{k}", [sx * 1.0, 0.43, k * 0.1], [0.06, 0.45, 0.05], BRASS, mode="sub", round=0))
    ST.append(c("bk", [0, 0.43, -0.2], [1.5, 0.4, 0.06], JADE, mode="sub", round=0))
    MT.append(c("bd1", [-0.45, 0.43, -0.2], [0.28, 0.28, 0.05], BRASS, rot=[0, 0, 45], round=0.004))
    MT.append(c("bd2", [0.45, 0.43, -0.2], [0.28, 0.28, 0.05], BRASS, rot=[0, 0, 45], round=0.004))
    MT.append(c("bd3", [0, 0.43, -0.2], [0.34, 0.34, 0.05], BRASS, rot=[0, 0, 45], round=0.004))
    AC.append(c("bd4", [0, 0.43, -0.215], [0.14, 0.14, 0.03], RED, rot=[0, 0, 45], round=0))
    return {"layers": [L("Marble", MB, 0.2), L("Stone", ST, 0.7), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


def pillar():
    MB, MT, AC = [], [], []
    MB.append(c("b1", [0, 0.09, 0], [0.76, 0.18, 0.52], MARB, round=0.008))
    MB.append(c("b2", [0, 0.3, 0], [0.66, 0.24, 0.46], MARB, round=0.008))
    MT.append(c("bb", [0, 0.44, 0], [0.62, 0.05, 0.42], BRASS, round=0.004))
    MT.append(c("body", [0, 1.22, 0], [0.56, 1.5, 0.38], BRASS, round=0.008))
    z = 0.19
    # fluted panel: jade plate, brass ribs
    AC.append(c("pl", [0, 0.95, z + 0.01], [0.46, 0.84, 0.03], JADE, round=0.004))
    for i in range(5):
        MT.append(c(f"rib{i}", [(i - 2) * 0.085, 0.95, z + 0.035], [0.05, 0.8, 0.03], CREAM, round=0.008))
    # deep slot hood
    MT.append(c("hood", [0, 1.62, z + 0.08], [0.46, 0.3, 0.2], BRASS, round=0.01))
    MT.append(c("hoodt", [0, 1.79, z + 0.06], [0.5, 0.05, 0.22], CHROME, round=0.006))
    MT.append(c("slot", [0, 1.58, z + 0.12], [0.34, 0.07, 0.28], RED, mode="sub", round=0))
    MT.append(c("hoodb", [0, 1.45, z + 0.06], [0.5, 0.05, 0.22], CHROME, round=0.006))
    AC.append(c("sgn", [0, 1.28, z + 0.015], [0.34, 0.1, 0.03], RED, round=0.004))
    AC.append(c("dm", [0, 1.28, z + 0.04], [0.07, 0.07, 0.03], JADE, rot=[0, 0, 45], round=0))
    # stepped cap and finial
    MB.append(c("c1", [0, 2.025, 0], [0.64, 0.07, 0.44], MARB, round=0.006))
    MT.append(c("c2", [0, 2.095, 0], [0.5, 0.07, 0.34], BRASS, round=0.006))
    MB.append(c("c3", [0, 2.165, 0], [0.38, 0.07, 0.26], MARB, round=0.006))
    MT.append(c("fin", [0, 2.28, 0], [0.2, 0.2, 0.1], BRASS, rot=[0, 0, 45], round=0.006))
    AC.append(c("fin2", [0, 2.28, 0.055], [0.1, 0.1, 0.03], RED, rot=[0, 0, 45], round=0))
    # sides: flutes cut in the brass; back: jade plate with diamonds
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            MT.append(c(f"sf{sx}{k}", [sx * 0.28, 1.2, k * 0.1], [0.06, 1.2, 0.05], JADE, mode="sub", round=0))
    AC.append(c("bp", [0, 1.1, -z - 0.01], [0.42, 1.0, 0.03], JADE, round=0.004))
    MT.append(c("bd", [0, 1.1, -z - 0.03], [0.3, 0.3, 0.03], BRASS, rot=[0, 0, 45], round=0.004))
    MT.append(c("bd2", [0, 1.5, -z - 0.03], [0.22, 0.22, 0.03], BRASS, rot=[0, 0, 45], round=0.004))
    MT.append(c("bd3", [0, 0.75, -z - 0.03], [0.22, 0.22, 0.03], BRASS, rot=[0, 0, 45], round=0.004))
    AC.append(c("bd4", [0, 1.1, -z - 0.05], [0.12, 0.12, 0.03], RED, rot=[0, 0, 45], round=0))
    return {"layers": [L("Marble", MB, 0.2), L("Metal", MT, 0.3, 0.9), L("Accent", AC, 0.4)]}


T = {"grille": ("util_bronze_vent_grille", grille), "radiator": ("util_ornate_radiator", radiator), "pillar": ("util_letterbox_pillar", pillar)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
