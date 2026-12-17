"""Art deco: round vault door, stepped tower window, porthole liner window. python tools/designs/door_vault_round.py"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "art_deco/architecture/doors_windows"
CREAM, CREAM2, BLACK, BLACK2, BRASS, GOLD, JADE, RED, CHROME, GLASS = "#efe3c4", "#dccb9f", "#25252b", "#6a6a78", "#b98a2e", "#e9c04e", "#1f8a6b", "#b3171f", "#d5dade", "#9fe0d2"
CUT = "#222222"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, a, b, r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.1)
    for k in o.get("children", []):
        sharp(k)
    return o


def grp(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], "children": kids, **k}


def spec(layers):
    out = []
    for name, rough, met, shapes in layers:
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def ring(n, cx, cy, ro, ri, z0, z1, col):
    return grp(n, [rod(n + "o", [cx, cy, z0], [cx, cy, z1], ro, col),
                   rod(n + "i", [cx, cy, z0 - 1], [cx, cy, z1 + 1], ri, col, mode="sub")])


def diamond(n, x, y, z, s, d, col):
    return c(n, [x, y, z], [s, s, d], col, rotate=[0, 0, 45], round=0)


# ---------------------------------------------------------------- vault door
def vault():
    CY, R = 1.6, 1.05
    MB, MT, AC = [], [], []
    MB += [c("plinth", [0, 0.1, 0], [3.0, 0.2, 0.9], BLACK, round=0),
           c("slab", [0, CY, 0], [2.8, 2.8, 0.6], "#33333b", round=0),
           c("step", [0, CY, 0], [2.5, 2.5, 0.8], BLACK2, round=0),
           rod("bore", [0, CY, -1], [0, CY, 1], R, JADE, mode="sub")]
    MT.append(c("plcap", [0, 0.22, 0], [3.0, 0.05, 0.9], BRASS, round=0))
    for s in (1, -1):
        MT += [ring(f"br{s}", 0, CY, 1.22, R, s * 0.4, s * 0.46, GOLD),
               ring(f"cr{s}", 0, CY, 1.38, 1.3, s * 0.4, s * 0.44, CHROME)]
        for sx in (1, -1):
            for sy in (1, -1):
                MT.append(diamond(f"dm{s}{sx}{sy}", sx * 1.0, CY + sy * 1.0, s * 0.42, 0.36, 0.06, GOLD))
                AC.append(diamond(f"dr{s}{sx}{sy}", sx * 1.0, CY + sy * 1.0, s * 0.44, 0.22, 0.06, RED))
        for sx in (1, -1):  # fluted side strips, jade filled
            for i, dx in enumerate((1.12, 1.2)):
                MB.append(c(f"fl{s}{sx}{i}", [sx * dx, CY, s * 0.4], [0.05, 1.9, 0.06], CUT, mode="sub", round=0))
                AC.append(c(f"flj{s}{sx}{i}", [sx * dx, CY, s * 0.385], [0.04, 1.9, 0.03], JADE, round=0))
    # leaf, swung 40 degrees about a hinge on the right jamb
    hx = 1.12
    lx = -1.12
    chrome, brass, accent = [], [], []
    for s in (1, -1):
        chrome += [rod(f"disc{s}", [lx, 0, s * 0.2], [lx, 0, s * 0.01], 0.95, CHROME)]
        chrome.append(rod(f"disc{s}b", [lx, 0, s * 0.2], [lx, 0, -s * 0.01], 0.95, CHROME))
        brass.append(ring(f"lr{s}", lx, 0, 0.88, 0.7, s * 0.2, s * 0.27, BRASS))
        chrome.append(ring(f"lc{s}", lx, 0, 0.55, 0.38, s * 0.2, s * 0.28, CHROME))
        accent.append(ring(f"lj{s}", lx, 0, 0.67, 0.58, s * 0.2, s * 0.24, JADE))
        for i in range(12):
            a = math.radians(30 * i)
            brass.append(rod(f"bolt{s}{i}", [lx + 0.79 * math.cos(a), 0.79 * math.sin(a), s * 0.26], [lx + 0.79 * math.cos(a), 0.79 * math.sin(a), s * 0.35], 0.07, GOLD))
    # front wheel
    brass.append(rod("hub", [lx, 0, 0.2], [lx, 0, 0.46], 0.16, BRASS))
    accent.append(rod("hubred", [lx, 0, 0.45], [lx, 0, 0.5], 0.1, RED))
    brass.append(ring("rim", lx, 0, 0.5, 0.39, 0.36, 0.46, BRASS))
    for i in range(6):
        a = 60 * i + 15
        r = math.radians(a)
        brass.append(c(f"sp{i}", [lx + 0.34 * math.cos(r), 0.34 * math.sin(r), 0.41], [0.68, 0.1, 0.1], GOLD, rotate=[0, 0, a], round=0.01))
    # back dial
    brass.append(rod("dial", [lx, 0, -0.2], [lx, 0, -0.34], 0.3, BRASS))
    accent.append(rod("dialr", [lx, 0, -0.33], [lx, 0, -0.38], 0.16, RED))
    brass.append(c("hinge", [-0.3, 0, 0], [0.5, 0.5, 0.3], BRASS, round=0))
    brass.append(rod("barrel", [0, -0.8, 0], [0, 0.8, 0], 0.1, GOLD))
    pos = dict(at=[hx, CY, 0], rotate=[0, 40, 0])
    MT.append(grp("leafm", chrome + brass, **pos))
    AC.append(grp("leafa", accent, **pos))
    for dy in (-1, 1):
        MT.append(rod(f"pin{dy}", [hx, CY + dy * 0.9 - 0.12, 0], [hx, CY + dy * 0.9 + 0.12, 0], 0.1, GOLD))
    return spec([("Marble", 0.2, 0.1, MB), ("Metal", 0.3, 0.9, MT), ("Accent", 0.45, 0.1, AC)])


# ---------------------------------------------------------------- stepped tower window
def tower():
    ST, MT, GL = [], [], []
    X, WY0, WY1 = 1.2, 0.25, 3.0
    ST += [c("plinth", [0, 0.125, 0], [2.7, 0.25, 0.8], BLACK, round=0),
           c("wall", [0, (WY0 + WY1) / 2, 0], [2.4, WY1 - WY0, 0.5], CREAM, round=0),
           c("crown1", [0, 3.06, 0], [2.6, 0.12, 0.6], CREAM2, round=0),
           c("crown2", [0, 3.18, 0], [1.9, 0.12, 0.5], CREAM, round=0),
           c("crown3", [0, 3.28, 0], [1.2, 0.08, 0.4], CREAM2, round=0)]
    # three tiers cut in from each face, then the opening through
    for s in (1, -1):
        for n, w, y0, y1, z0, col in (("A", 1.7, 0.6, 2.85, 0.15, CREAM2), ("B", 1.5, 0.7, 2.75, 0.05, JADE)):
            ST.append(c(f"t{n}{s}", [0, (y0 + y1) / 2, s * (z0 + 0.5)], [w, y1 - y0, 1.0], col, mode="sub", round=0))
    ST.append(c("open", [0, 1.75, 0], [1.3, 1.9, 1.2], CUT, mode="sub", round=0))
    for s in (1, -1):
        for sx in (1, -1):  # fluted pilasters on the jambs
            ST.append(c(f"pil{s}{sx}", [sx * 1.0, 1.65, s * 0.28], [0.3, 2.5, 0.06], CREAM, round=0))
            for i, dx in enumerate((0.93, 1.07)):
                ST.append(c(f"fl{s}{sx}{i}", [sx * dx, 1.65, s * 0.29], [0.05, 2.1, 0.06], JADE, mode="sub", round=0))
            ST.append(diamond(f"rd{s}{sx}", sx * 1.0, 2.8, s * 0.31, 0.2, 0.05, RED))
    # brass: three lights, thick mullions and transoms, sill and chevron crown
    MT.append(c("frameL", [0, 1.75, 0], [1.4, 2.0, 0.1], BRASS, round=0))
    MT.append(c("holeL", [0, 1.75, 0], [1.3, 1.9, 0.3], CUT, mode="sub", round=0))
    for sx in (1, -1):
        MT.append(c(f"mul{sx}", [sx * 0.23, 1.75, 0], [0.12, 1.9, 0.16], BRASS, round=0))
    for i, y in enumerate((1.1, 2.4)):
        MT.append(c(f"tr{i}", [0, y, 0], [1.4, 0.1, 0.16], BRASS, round=0))
    for s in (1, -1):
        MT.append(c(f"sill{s}", [0, 0.7 - 0.0, s * 0.18], [1.6, 0.1, 0.22], GOLD, round=0))
        MT.append(c(f"band{s}", [0, 3.06, s * 0.31], [2.0, 0.06, 0.04], GOLD, round=0))
        MT.append(c(f"band2{s}", [0, 3.18, s * 0.26], [1.5, 0.05, 0.04], GOLD, round=0))
    GL.append(c("pane", [0, 1.75, 0], [1.34, 1.94, 0.05], GLASS, round=0))
    return spec([("Stone", 0.5, 0.0, ST), ("Metal", 0.3, 0.9, MT), ("Glass", 0.1, 0.0, GL)])


# ---------------------------------------------------------------- porthole liner window
def porthole():
    CY = 1.0
    ST, MT, GL, AC = [], [], [], []
    ST += [c("plinth", [0, 0.05, 0], [1.9, 0.1, 0.5], BLACK, round=0),
           c("block", [0, 1.0, 0], [1.8, 1.8, 0.4], CREAM, round=0),
           c("cornice", [0, 1.95, 0], [1.95, 0.1, 0.5], CREAM2, round=0),
           rod("hole", [0, CY, -1], [0, CY, 1], 0.45, CUT, mode="sub")]
    for s in (1, -1):
        for k, (y, x0) in enumerate(((CY, 0.66), (CY + 0.24, 0.74), (CY - 0.24, 0.74))):
            for sx in (1, -1):
                ln = 0.9 - x0
                ST.append(c(f"gr{s}{k}{sx}", [sx * (x0 + ln / 2 + 0.05), y, s * 0.2], [ln + 0.1, 0.1, 0.12], JADE, mode="sub", round=0))
        MT.append(rod(f"rg{s}", [0, CY, 0], [0, CY, s * 0.27], 0.6, CHROME))
        MT.append(rod(f"rgi{s}", [0, CY, -s * 0.3], [0, CY, s * 0.4], 0.46, CUT, mode="sub"))
        MT.append(ring(f"rgb{s}", 0, CY, 0.68, 0.6, s * 0.2, s * 0.3, BRASS))
        for i in range(12):
            a = math.radians(30 * i + 15)
            MT.append(rod(f"bt{s}{i}", [0.64 * math.cos(a), CY + 0.64 * math.sin(a), s * 0.3], [0.64 * math.cos(a), CY + 0.64 * math.sin(a), s * 0.35], 0.04, GOLD))
        for sx in (1, -1):
            MT.append(diamond(f"gd{s}{sx}", sx * 0.74, 1.62, s * 0.2, 0.3, 0.05, GOLD))
            AC.append(diamond(f"rd{s}{sx}", sx * 0.74, 1.62, s * 0.23, 0.18, 0.05, RED))
            MT.append(diamond(f"gd2{s}{sx}", sx * 0.74, 0.36, s * 0.2, 0.3, 0.05, GOLD))
            AC.append(diamond(f"rd2{s}{sx}", sx * 0.74, 0.36, s * 0.23, 0.18, 0.05, RED))
        AC.append(c(f"sill{s}", [0, 0.33, s * 0.0], [0.9, 0.1, 0.6], JADE, round=0))
    GL.append(rod("pane", [0, CY, -0.03], [0, CY, 0.03], 0.5, GLASS))
    return spec([("Stone", 0.5, 0.0, ST), ("Metal", 0.25, 0.95, MT), ("Glass", 0.1, 0.0, GL), ("Accent", 0.45, 0.1, AC)])


if __name__ == "__main__":
    for name, fn in (("door_vault_round", vault), ("window_stepped_tower", tower), ("window_porthole_liner", porthole)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
