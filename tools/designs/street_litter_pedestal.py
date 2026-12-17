"""Art deco street: litter pedestal, clock column, statue plinth. python tools/designs/street_litter_pedestal.py [litter clock plinth]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
BASE = ROOT / "art_deco/props/street"
CREAM, CREAM2, MARB, BRASS, JADE, RED, CHROME = "#ece0bf", "#d6c391", "#4a4d5e", "#d4a43a", "#2f9a73", "#b8281e", "#cfd6dc"


def c(n, at, size, col, rot=None, **k):
    o = {"name": n, "brush": "cube", "at": [round(v, 4) for v in at], "size": [round(v, 4) for v in size], "color": col, "blend": 0, "round": k.pop("round", 0.008), **k}
    if rot:
        o["rotate"] = rot
    return o


def rod(n, a, b, r, col, **k):
    return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": round(r, 4), "color": col, "blend": 0, "round": k.pop("round", 0.006), **k}


def lathe(n, y0, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col, "blend": 0, "round": 0,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def L(name, shapes, rough, met=0):
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


def faces(pre, kids, sides=4):
    return [{"name": f"{pre}{k}", "at": [0, 0, 0], "rotate": [0, 90 * k, 0], "blend": 0, "children": kids} for k in range(sides)]


def chevrons(zf, cx, y0, w, n, gap, bar, th, col, pre):
    out = []
    t = math.tan(math.radians(35))
    for i in range(n):
        for s in (-1, 1):
            ln = w / 2 / math.cos(math.radians(35)) + 0.01
            out.append(c(f"{pre}{i}{s}", [cx + s * w / 4, y0 + i * gap + w / 4 * t, zf], [ln, bar, th], col, rot=[0, 0, -35 * s], round=0.004))
    return out


def litter():
    ST, MB, MT, = [], [], []
    MB += [c("base", [0, 0.07, 0], [0.7, 0.14, 0.7], MARB, round=0.015), c("base2", [0, 0.17, 0], [0.6, 0.08, 0.6], MARB, round=0.012)]
    MT.append(c("baseband", [0, 0.225, 0], [0.62, 0.035, 0.62], BRASS, round=0.006))
    ST.append(c("body", [0, 0.58, 0], [0.5, 0.65, 0.5], CREAM, round=0.012))
    # fluting: raised ribs on all four faces, marble corner piers
    ribs = [c(f"rb{r}", [(r - 1.5) * 0.095, 0.57, 0.265], [0.06, 0.5, 0.035], CREAM2, round=0.012) for r in range(4)]
    ST += faces("fl", ribs)
    for sx in (-1, 1):
        for sz in (-1, 1):
            MB.append(c(f"pi{sx}{sz}", [sx * 0.235, 0.58, sz * 0.235], [0.09, 0.62, 0.09], MARB, round=0.012))
    # recessed jade panel above ribs on each face with chevron
    pan = [c("pan", [0, 0.86, 0.252], [0.3, 0.06, 0.012], JADE, round=0.004)]
    ST += faces("pn", pan)
    MT += [c("shoulder", [0, 0.925, 0], [0.58, 0.05, 0.58], BRASS, round=0.01),
           c("lid1", [0, 0.97, 0], [0.5, 0.05, 0.5], BRASS, round=0.012),
           c("lid2", [0, 1.015, 0], [0.38, 0.045, 0.38], BRASS, round=0.012),
           c("lid3", [0, 1.055, 0], [0.26, 0.04, 0.26], BRASS, round=0.012)]
    MB.append(rod("knob", [0, 1.07, 0], [0, 1.1, 0], 0.07, MARB, round=0.012))
    return {"layers": [L("Stone", ST, 0.7), L("Metal", MT, 0.25, 1), L("Marble", MB, 0.3)]}


def clock():
    ST, MB, MT, GL = [], [], [], []
    # stepped base
    MB += [c("b0", [0, 0.12, 0], [1.3, 0.24, 1.3], MARB, round=0.02), c("b1", [0, 0.31, 0], [1.1, 0.14, 1.1], MARB, round=0.02)]
    MT.append(c("bband", [0, 0.40, 0], [1.14, 0.05, 1.14], BRASS, round=0.01))
    ST += [c("s1", [0, 0.65, 0], [0.95, 0.45, 0.95], CREAM, round=0.02), c("s2", [0, 1.0, 0], [0.82, 0.3, 0.82], CREAM2, round=0.02)]
    # shaft: 0.8 wide, ribs on four faces, marble corner posts
    H0, H1 = 1.15, 2.45
    ST.append(c("shaft", [0, (H0 + H1) / 2, 0], [0.7, H1 - H0, 0.7], CREAM, round=0.02))
    ribs = [c(f"rb{r}", [(r - 1.5) * 0.15, (H0 + H1) / 2, 0.37], [0.1, H1 - H0 - 0.15, 0.06], CREAM2, round=0.015) for r in range(4)]
    ST += faces("fl", ribs)
    for sx in (-1, 1):
        for sz in (-1, 1):
            MB.append(c(f"pi{sx}{sz}", [sx * 0.34, (H0 + H1) / 2, sz * 0.34], [0.14, H1 - H0 - 0.05, 0.14], MARB, round=0.02))
    for i, y in enumerate((1.3, 1.8, 2.3)):
        MT.append(c(f"sb{i}", [0, y, 0], [0.84, 0.07, 0.84], BRASS, round=0.012))
    ST += [c("cap1", [0, 2.52, 0], [0.96, 0.16, 0.96], CREAM, round=0.02), c("cap2", [0, 2.65, 0], [0.84, 0.12, 0.84], CREAM2, round=0.02)]
    # clock head: axis along z, centre y=3.75
    cy, R = 3.12, 0.62
    ST.append(c("neck", [0, 2.85, 0], [0.7, 0.3, 0.7], CREAM, round=0.02))
    MB.append(rod("drum", [0, cy, -0.22], [0, cy, 0.22], R + 0.12, MARB, round=0.02))
    MT.append(rod("rimF", [0, cy, 0.2], [0, cy, 0.3], R + 0.1, BRASS, round=0.02))
    MT.append(rod("rimB", [0, cy, -0.3], [0, cy, -0.2], R + 0.1, BRASS, round=0.02))
    for s in (1, -1):
        GL.append(rod(f"dial{s}", [0, cy, s * 0.26], [0, cy, s * 0.31], R - 0.06, "#f4f1e4", round=0.005))
        GL.append(rod(f"inset{s}", [0, cy, s * 0.31], [0, cy, s * 0.33], R - 0.3, "#c9d8d2", round=0.005))
        for k in range(12):
            a = math.radians(30 * k)
            ln = 0.15 if k % 3 == 0 else 0.1
            rr = R - 0.06 - ln / 2 - 0.03
            MT.append(c(f"h{s}{k}", [rr * math.sin(a), cy + rr * math.cos(a), s * 0.35], [0.075 if k % 3 == 0 else 0.06, ln, 0.05], BRASS, rot=[0, 0, -30 * k], round=0.006))
        MT.append(c(f"hh{s}", [0.0, cy + 0.14, s * 0.37], [0.075, 0.3, 0.04], MARB, round=0.008))
        MT.append(c(f"mh{s}", [0.17 * s * 0 + 0.17, cy + 0.0, s * 0.39], [0.34, 0.06, 0.035], MARB, round=0.008, rot=[0, 0, 0]))
        MT.append(rod(f"hub{s}", [0, cy, s * 0.35], [0, cy, s * 0.42], 0.07, BRASS, round=0.01))
    # sunburst surround: thick brass rays round the housing, both sides, in the drum's plane
    for k in range(16):
        a = 22.5 * k
        r = math.radians(a)
        d = R + 0.12 + 0.11
        MT.append(c(f"ray{k}", [d * math.sin(r), cy + d * math.cos(r), 0], [0.12, 0.2, 0.4], BRASS if k % 2 == 0 else JADE, rot=[0, 0, -a], round=0.012))
    # finial: stepped crown above the clock
    ST += [c("cr1", [0, cy + R + 0.3, 0], [0.5, 0.14, 0.5], CREAM, round=0.015), c("cr2", [0, cy + R + 0.42, 0], [0.34, 0.12, 0.34], CREAM2, round=0.015)]
    MT.append(lathe("fin", cy + R + 0.48, [(0.14, 0), (0.12, 0.08), (0.07, 0.2), (0.0, 0.3)], BRASS))
    return {"layers": [L("Stone", ST, 0.7), L("Metal", MT, 0.25, 1), L("Glass", GL, 0.1), L("Marble", MB, 0.3)]}


def plinth():
    ST, MB, MT, AC = [], [], [], []
    tiers = [(1.2, 0.42), (1.0, 0.34), (0.8, 0.3)]
    y = 0.0
    for i, (w, h) in enumerate(tiers):
        MB.append(c(f"t{i}", [0, y + h / 2, 0], [w, h, w], MARB, round=0.015))
        MT.append(c(f"band{i}", [0, y + h - 0.035, 0], [w + 0.04, 0.05, w + 0.04], BRASS, round=0.008))
        MT.append(c(f"fb{i}", [0, y + 0.03, 0], [w + 0.03, 0.05, w + 0.03], BRASS, round=0.008))
        # chevron relief on all four faces (solid brass, attached)
        w2 = w * 0.7
        ch = chevrons(w / 2 + 0.005, 0, y + 0.08 if i else y + 0.1, w2, 3 if i < 2 else 2, 0.085 if i < 2 else 0.08, 0.05, 0.03, BRASS if i % 2 == 0 else JADE, f"c{i}")
        MT += faces(f"cv{i}_", ch)
        y += h
    # stone cap slab with steps
    ST += [c("slab", [0, y + 0.04, 0], [0.9, 0.08, 0.9], CREAM, round=0.012), c("slab2", [0, y + 0.11, 0], [0.7, 0.07, 0.7], CREAM2, round=0.012)]
    # corner piers in stone
    for sx in (-1, 1):
        for sz in (-1, 1):
            ST.append(c(f"cp{sx}{sz}", [sx * 0.57, 0.22, sz * 0.57], [0.1, 0.4, 0.1], CREAM, round=0.012))
    y += 0.14
    # sunburst finial: thick brass fan of rays on a stone block, symmetric (turned 90 for the second set)
    AC.append(c("fblock", [0, y + 0.06, 0], [0.5, 0.12, 0.5], JADE, round=0.01))
    for k in range(5):
        a = (k - 2) * 28
        r = math.radians(a)
        L_ = 0.34 if k % 2 == 0 else 0.26
        for j, rot in enumerate((0, 90)):
            ray = c(f"ray{j}{k}", [-math.sin(r) * (L_ / 2 + 0.02), y + 0.12 + math.cos(r) * (L_ / 2 + 0.02), 0], [0.12, L_, 0.12], BRASS if k % 2 == 0 else RED, rot=[0, 0, a], round=0.012)
            MT.append({"name": f"rg{j}{k}", "at": [0, 0, 0], "rotate": [0, rot, 0], "blend": 0, "children": [ray]})
    MT.append({"name": "orb", "brush": "sphere", "at": [0, y + 0.2, 0], "size": 0.2, "color": CHROME, "blend": 0})
    return {"layers": [L("Marble", MB, 0.3), L("Metal", MT, 0.25, 1), L("Stone", ST + AC, 0.7)]}


T = {"litter": ("street_litter_pedestal", litter), "clock": ("street_clock_column", clock), "plinth": ("street_statue_plinth", plinth)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name)
