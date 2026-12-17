"""Cyberpunk: capsule hatch, barred window with AC, neon shopfront bay. python tools/designs/door_capsule_hatch.py"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/doors_windows"
CREAM, TEAL, ORG, STEEL, DK = "#ece6d0", "#2f9a9c", "#e8801e", "#b4bcc2", "#101214"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, a, b, r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.3)
    return o


def module(W, H, D, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolts(tag, pts, z, s, r=0.012, h=0.017, col=STEEL):
    return [rod(f"{tag}{i}", [x, y, s * z], [x, y, s * (z + h)], r, col) for i, (x, y) in enumerate(pts)]


def ring(n, x, y, z0, z1, ro, ri, col, sub_col=DK):
    return [rod(n, [x, y, z0], [x, y, z1], ro, col), rod(n + "h", [x, y, z0 - 0.01], [x, y, z1 + 0.01], ri, sub_col, mode="sub")]


# ------------------------------------------------------------------ capsule hatch
def hatch():
    W, H, D = 1.2, 1.0, 0.5  # clip box; body is 0.3 deep, bezel to 0.18
    pla, met, acc = [], [], []
    pla.append(c("body", [0, 0.5, 0], [W, H, 0.3], CREAM, round=0.02))
    for s in (1, -1):
        pla += [c(f"bezel{s}", [0, 0.5, s * 0.15], [1.04, 0.84, 0.06], "#f6f1e0", round=0.25),
                c(f"rec{s}", [0, 0.5, s * 0.17], [0.86, 0.66, 0.12], "#b8b2a0", mode="sub", round=0.25),
                c(f"seam{s}", [0, 0.5, s * 0.15], [W, 0.012, 0.04], "#8a8576", mode="sub", round=0, repeat={"linear": [1, 1, 1], "steps": [0, 0, 0]})]
        pts = [(sx * 0.475, y) for sx in (-1, 1) for y in (0.2, 0.5, 0.8)] + [(sx * 0.25, y) for sx in (-1, 1) for y in (0.125, 0.875)]
        met += bolts(f"bt{s}", pts, 0.178, s)
    # front: teal hatch door with raised inset panel, grooves, vents, handle pocket, number plate
    acc += [c("door", [0, 0.5, 0.14], [0.82, 0.62, 0.07], TEAL, round=0.25),
            c("grv", [0, 0.5, 0.175], [0.72, 0.52, 0.04], "#1b5a5c", mode="sub", round=0.2),
            c("pnl", [0, 0.5, 0.1625], [0.66, 0.46, 0.035], "#46b8b4", round=0.2),
            c("vent", [-0.1, 0.64, 0.17], [0.3, 0.02, 0.04], DK, mode="sub", round=0, repeat={"linear": [1, 4, 1], "steps": [0, 0.045, 0]}),
            c("pock", [0.2, 0.5, 0.17], [0.1, 0.28, 0.04], DK, mode="sub", round=0.1),
            c("npk", [-0.17, 0.34, 0.17], [0.2, 0.1, 0.04], DK, mode="sub", round=0.1),
            c("npl", [-0.17, 0.34, 0.157], [0.18, 0.08, 0.018], ORG, round=0.1),
            c("dig", [-0.17, 0.34, 0.166], [0.012, 0.04, 0.01], DK, mode="sub", round=0, repeat={"linear": [3, 1, 1], "steps": [0.045, 0, 0]}),
            rod("lamp", [0.2, 0.69, 0.165], [0.2, 0.69, 0.19], 0.014, ORG)]
    met += [rod("hp1", [0.2, 0.41, 0.145], [0.2, 0.41, 0.175], 0.014, STEEL), rod("hp2", [0.2, 0.59, 0.145], [0.2, 0.59, 0.175], 0.014, STEEL),
            rod("hbar", [0.2, 0.40, 0.172], [0.2, 0.60, 0.172], 0.02, STEEL)]
    for y in (0.3, 0.7):
        met += [c(f"hpl{y}", [-0.42, y, 0.1825], [0.09, 0.12, 0.03], "#8a949c", round=0.1),
                rod(f"hbr{y}", [-0.42, y - 0.07, 0.19], [-0.42, y + 0.07, 0.19], 0.018, STEEL)]
    # rear: service plate in the recess, vents, cable port
    met += [c("rpl", [0, 0.5, -0.125], [0.82, 0.62, 0.04], "#8a949c", round=0.25),
            c("rvent", [-0.12, 0.64, -0.125], [0.4, 0.02, 0.05], DK, mode="sub", round=0, repeat={"linear": [1, 5, 1], "steps": [0, 0.05, 0]}),
            c("rgv", [0.0, 0.5, -0.15], [0.7, 0.5, 0.01], "#5d6670", mode="sub", round=0.2),
            rod("rport", [0.22, 0.34, -0.12], [0.22, 0.34, -0.16], 0.045, DK, mode="sub")]
    acc += [rod("rring", [0.22, 0.34, -0.14], [0.22, 0.34, -0.165], 0.065, ORG), rod("rringh", [0.22, 0.34, -0.12], [0.22, 0.34, -0.17], 0.045, DK, mode="sub")]
    return module(W, H, D, [("Plastic", 0.8, 0, pla), ("Metal", 0.45, 0.85, met), ("Accent", 0.6, 0.1, acc)])


# ------------------------------------------------------------------ barred window with AC
def barred():
    W, H, D = 1.2, 1.5, 0.5
    con, gl, met, pla, acc = [], [], [], [], []
    CON, BAR = "#c4bfb0", "#2f8f8f"
    zw, tw = -0.09, 0.32   # wall centre z, thickness (z -0.25..0.07)
    wy, wh, ww = 1.12, 0.6, 0.74
    con += [c("wall", [0, 0.75, zw], [W, H, tw], CON, round=0.01),
            c("thru", [0, wy, zw], [ww, wh, 1.0], "#444444", mode="sub", round=0),
            c("revF", [0, wy, 0.07], [0.86, 0.72, 0.16], "#8f8a7c", mode="sub", round=0),
            c("revR", [0, wy, -0.25], [0.86, 0.72, 0.16], "#8f8a7c", mode="sub", round=0),
            c("sill", [0, 0.76, 0.12], [1.04, 0.06, 0.1], "#d8d3c4", round=0.05),
            c("drip", [0, 0.735, 0.16], [1.0, 0.02, 0.02], "#6f6a5e", mode="sub", round=0),
            c("pad", [0, 0.82, -0.25], [1.04, 0.05, 0.1], "#d8d3c4", round=0.05) if False else c("sillR", [0, 0.755, -0.2], [0.9, 0.04, 0.1], "#d8d3c4", round=0.05)]
    con += [c(f"jnt{i}", [0, y, 0.0], [W, 0.012, 0.3], "#8f8a7c", mode="sub", round=0) for i, y in enumerate((0.45, 1.6)) if y < 1.5]
    # window frame in the through opening, glass, mullion
    met += [c("fr", [0, wy, zw], [ww + 0.02, wh + 0.02, 0.1], STEEL, round=0.02),
            c("frh", [0, wy, zw], [ww - 0.12, wh - 0.12, 0.3], DK, mode="sub", round=0),
            c("mul", [0, wy, zw], [0.05, wh - 0.1, 0.07], STEEL, round=0.05),
            c("mulh", [0, wy + 0.13, zw], [ww - 0.1, 0.04, 0.07], STEEL, round=0.05),
            c("hdl", [0.04, wy - 0.04, zw + 0.06], [0.03, 0.1, 0.04], "#6c747a", round=0.2),
            c("hdlr", [0.04, wy - 0.04, zw - 0.06], [0.03, 0.1, 0.04], "#6c747a", round=0.2)]
    for i, (a, b, y0, y1) in enumerate(((-0.31, 0.0, wy - 0.25, wy + 0.13), (0.0, 0.31, wy - 0.25, wy + 0.13), (-0.31, 0.31, wy + 0.13, wy + 0.25))):
        gl.append(c(f"gl{i}", [(a + b) / 2, (y0 + y1) / 2, zw], [b - a + 0.04, y1 - y0 + 0.02, 0.012], "#9fd0dc", round=0.05))
    # front bars: flat flange ring, welded grid whose ends bury in the reveal
    met += [c("flg", [0, wy, 0.0705], [0.9, 0.76, 0.012], BAR, round=0.1),
            c("flgh", [0, wy, 0.07], [0.78, 0.64, 0.1], DK, mode="sub", round=0)]
    for i in range(5):
        x = -0.32 + 0.16 * i
        met.append(rod(f"vb{i}", [x, wy - 0.37, 0.03], [x, wy + 0.37, 0.03], 0.012, BAR))
    for i, y in enumerate((wy - 0.2, wy, wy + 0.2)):
        met.append(rod(f"hb{i}", [-0.43, y, 0.03], [0.43, y, 0.03], 0.012, BAR))
        met += [c(f"wd{i}{j}", [-0.32 + 0.16 * j, y, 0.03], [0.034, 0.034, 0.034], "#1f6666", round=0.1) for j in range(5)]
    # rear trim ring and interior sill
    met += [c("rtr", [0, wy, -0.235], [0.9, 0.76, 0.03], STEEL, round=0.05), c("rtrh", [0, wy, -0.235], [0.78, 0.64, 0.2], DK, mode="sub", round=0)]
    met += bolts("rb", [(x, wy + dy) for x in (-0.4, 0.4) for dy in (-0.34, 0.34)], 0.0, -1, h=0.0) if False else []
    met += [rod(f"rbolt{i}", [x, wy + dy, -0.25], [x, wy + dy, -0.268], 0.012, "#6c747a") for i, (x, dy) in enumerate([(a, b) for a in (-0.4, 0.4) for b in (-0.34, 0.34)])]
    # AC unit under the sill (cream), brackets, fan, vents, control, drain
    pla += [c("ac", [0, 0.40, 0.16], [0.72, 0.46, 0.18], "#efe9d6", round=0.08),
            c("acf", [-0.16, 0.40, 0.25], [0.3, 0.3, 0.02], "#c9c3ae", mode="sub", round=0.5),
            c("acs", [0.2, 0.40, 0.25], [0.26, 0.012, 0.03], "#8a8576", mode="sub", round=0, repeat={"linear": [1, 8, 1], "steps": [0, 0.04, 0]}),
            c("topv", [0, 0.625, 0.16], [0.5, 0.01, 0.1], "#8a8576", mode="sub", round=0, repeat={"linear": [1, 1, 1], "steps": [0, 0, 0]}),
            c("drn", [0.3, 0.17, 0.16], [0.07, 0.03, 0.07], "#c9c3ae", round=0.2)]
    met += [rod("fhub", [-0.16, 0.40, 0.15], [-0.16, 0.40, 0.24], 0.03, "#8a949c"),
            rod("fring", [-0.16, 0.40, 0.235], [-0.16, 0.40, 0.255], 0.15, STEEL),
            rod("fringh", [-0.16, 0.40, 0.23], [-0.16, 0.40, 0.26], 0.13, DK, mode="sub")]
    for i, a in enumerate((0, 45, 90, 135)):
        met.append(c(f"fsp{i}", [-0.16, 0.40, 0.243], [0.26, 0.012, 0.014], STEEL, rotate=[0, 0, a], round=0))
    met += [rod("fhub2", [-0.16, 0.40, 0.2], [-0.16, 0.40, 0.25], 0.03, "#8a949c")]
    for x in (-0.28, 0.28):
        met += [c(f"brk{x}", [x, 0.145, 0.16], [0.05, 0.04, 0.18], "#6c747a", round=0.1),
                rod(f"brc{x}", [x, 0.03, 0.075], [x, 0.16, 0.24], 0.016, "#6c747a")]
    acc += [c("ctl", [0.22, 0.52, 0.25], [0.2, 0.05, 0.012], ORG, round=0.1), rod("led", [0.3, 0.46, 0.248], [0.3, 0.46, 0.262], 0.012, "#d03020")]
    met += [rod("dpipe", [0.3, 0.17, 0.2], [0.3, 0.04, 0.2], 0.016, "#6c747a"), rod("delb", [0.3, 0.04, 0.2], [0.3, 0.04, 0.24], 0.016, "#6c747a"),
            rod("dcond", [-0.5, 0.0, 0.1], [-0.5, 1.46, 0.1], 0.02, "#6c747a"),
            c("dclp", [-0.5, 0.6, 0.085], [0.06, 0.04, 0.03], "#8a949c", round=0.1)]
    return module(W, H, D, [("Concrete", 0.95, 0, con), ("Glass", 0.1, 0, gl), ("Metal", 0.5, 0.85, met), ("Plastic", 0.8, 0, pla), ("Accent", 0.6, 0, acc)])


# ------------------------------------------------------------------ neon shopfront bay
def shopfront():
    W, H, D = 2.5, 2.8, 0.6
    con, gl, met, pla = [], [], [], []
    CON, SIGN = "#c0bcae", "#23363c"
    zw, tw = -0.1, 0.4   # wall z -0.3..0.1
    con += [c("wall", [0, 1.4, zw], [W, H, tw], CON, round=0.01),
            c("thru", [0, 1.3, zw], [2.0, 1.6, 1.0], "#444444", mode="sub", round=0),
            c("revF", [0, 1.3, 0.1], [2.1, 1.7, 0.2], "#8f8a7c", mode="sub", round=0),
            c("revR", [0, 1.3, -0.3], [2.1, 1.7, 0.2], "#8f8a7c", mode="sub", round=0),
            c("sgnF", [0, 2.52, 0.1], [2.1, 0.46, 0.08], "#8f8a7c", mode="sub", round=0),
            c("sgnR", [0, 2.52, -0.3], [2.1, 0.46, 0.08], "#8f8a7c", mode="sub", round=0),
            c("pj", [0, 0.25, 0.1], [W, 0.014, 0.04], "#8f8a7c", mode="sub", round=0, repeat={"linear": [1, 2, 1], "steps": [0, 0.12, 0]}),
            c("pg", [0, 1.4, 0.1], [0.025, 2.7, 0.04], "#8f8a7c", mode="sub", round=0, mirror="x") if False else
            c("pgv", [-1.12, 1.4, 0.1], [0.02, 2.0, 0.04], "#8f8a7c", mode="sub", round=0),
            c("pgv2", [1.12, 1.4, 0.1], [0.02, 2.0, 0.04], "#8f8a7c", mode="sub", round=0)]
    met += [c("fr", [0, 1.3, zw], [2.04, 1.64, 0.14], "#9aa4ab", round=0.01),
            c("frh", [0, 1.3, zw], [1.88, 1.48, 0.4], DK, mode="sub", round=0),
            c("flg", [0, 1.3, 0.005], [2.06, 1.66, 0.03], "#566069", round=0.01),
            c("flgh", [0, 1.3, 0.0], [1.92, 1.52, 0.2], DK, mode="sub", round=0),
            c("flr", [0, 1.3, -0.205], [2.06, 1.66, 0.03], "#566069", round=0.01),
            c("flrh", [0, 1.3, -0.205], [1.92, 1.52, 0.2], DK, mode="sub", round=0)]
    for x in (-0.32, 0.32):
        met.append(c(f"mul{x}", [x, 1.3, zw], [0.06, 1.5, 0.1], "#9aa4ab", round=0.05))
    met.append(c("trn", [0, 1.75, zw], [1.9, 0.06, 0.1], "#9aa4ab", round=0.05))
    ex = [-0.94, -0.32, 0.32, 0.94]
    for i in range(3):
        a, b = ex[i], ex[i + 1]
        gl += [c(f"gl{i}", [(a + b) / 2, 1.145, zw], [b - a + 0.02, 1.2, 0.015], "#9fd0dc", round=0.05),
               c(f"gu{i}", [(a + b) / 2, 1.9, zw], [b - a + 0.02, 0.3, 0.015], "#c0e0d8", round=0.05)]
    # flange bolts front and rear
    for s, zz in ((1, 0.02), (-1, -0.22)):
        for i, x in enumerate((-0.96, -0.48, 0, 0.48, 0.96)):
            for j, y in enumerate((0.5, 2.1)):
                met.append(rod(f"fb{s}{i}{j}", [x, y, zz], [x, y, zz + s * 0.02], 0.013, STEEL))
        for j, y in enumerate((0.9, 1.3, 1.7)):
            for x in (-1.02, 1.02):
                met.append(rod(f"fs{s}{j}{x}", [x, y, zz], [x, y, zz + s * 0.02], 0.013, STEEL))
    # stall counter with brackets, front apron and cutout
    pla += [c("cnt", [0, 0.95, 0.19], [2.04, 0.05, 0.2], "#f0ead6", round=0.1),
            c("cslot", [0.55, 0.95, 0.2], [0.4, 0.04, 0.1], DK, mode="sub", round=0.1),
            c("cgv", [0, 0.97, 0.25], [1.9, 0.01, 0.01], "#8a8576", mode="sub", round=0),
            c("apr", [0, 0.8, 0.285], [2.0, 0.26, 0.03], "#2f9a9c", round=0.05),
            c("aprg", [0, 0.8, 0.3], [0.5, 0.012, 0.02], "#15484a", mode="sub", round=0, repeat={"linear": [3, 1, 1], "steps": [0.6, 0, 0]})]
    for i, x in enumerate((-0.9, 0, 0.9)):
        met += [c(f"cb{i}", [x, 0.83, 0.14], [0.05, 0.25, 0.08], "#566069", round=0.1),
                rod(f"cbr{i}", [x, 0.6, 0.1], [x, 0.9, 0.22], 0.02, "#566069")]
    # canopy: orange slab on steel brackets
    pla += [c("can", [0, 2.12, 0.19], [2.2, 0.04, 0.2], "#e8801e", round=0.1),
            c("cang", [-1.0, 2.12, 0.2], [0.02, 0.025, 0.2], "#8a4a10", mode="sub", round=0, repeat={"linear": [11, 1, 1], "steps": [0.2, 0, 0]})]
    for x in (-0.8, 0.8):
        met += [c(f"ba{x}", [x, 2.13, 0.19], [0.05, 0.04, 0.2], "#566069", round=0.1),
                rod(f"bs{x}", [x, 1.92, 0.08], [x, 2.12, 0.26], 0.02, "#566069"),
                c(f"bp{x}", [x, 2.0, 0.095], [0.12, 0.3, 0.02], "#566069", round=0.1)]
        met += [rod(f"bb{x}{j}", [x + dx, 2.0 + dy, 0.105], [x + dx, 2.0 + dy, 0.12], 0.011, STEEL) for j, (dx, dy) in enumerate([(-0.04, -0.1), (0.04, -0.1), (-0.04, 0.1), (0.04, 0.1)])]
    # sign-board backing and neon tubes
    pla += [c("sgn", [0, 2.52, 0.0875], [1.96, 0.38, 0.065], SIGN, round=0.05),
            c("sgnb", [0, 2.52, 0.12], [1.84, 0.26, 0.01], "#0f1c20", mode="sub", round=0.05)]
    NEO = ["#ff3fa0", "#27e0e0", "#ffb020"]
    tube = lambda n, a, b, col: rod(n, a, b, 0.012, col)
    zt = 0.135
    ptl = [(-0.85, 2.44), (0.85, 2.44), (0.85, 2.6), (-0.85, 2.6)]
    for i in range(4):
        a, b = ptl[i], ptl[(i + 1) % 4]
        pla.append(tube(f"nt{i}", [a[0], a[1], zt], [b[0], b[1], zt], NEO[i % 3]))
    for i in range(7):
        x = -0.7 + 0.233 * i
        pla.append(tube(f"ng{i}", [x, 2.46, zt], [x, 2.58, zt], NEO[(i + 1) % 3]))
    for i, (x, y) in enumerate([(-0.85, 2.44), (0.85, 2.44), (0.0, 2.6), (-0.85, 2.6)]):
        pla.append(rod(f"nst{i}", [x, y, 0.1], [x, y, zt], 0.008, "#8a949c"))
    # rear: shelf, junction box, conduit
    pla += [c("shf", [0, 0.95, -0.26], [2.14, 0.04, 0.1], "#f0ead6", round=0.1),
            c("jb", [0.8, 2.5, -0.285], [0.3, 0.36, 0.05], "#2f9a9c", round=0.1),
            c("jbv", [0.8, 2.58, -0.31], [0.2, 0.012, 0.03], DK, mode="sub", round=0, repeat={"linear": [1, 3, 1], "steps": [0, 0.03, 0]})]
    met += [rod("cd", [0.8, 2.3, -0.285], [0.8, 0.3, -0.285], 0.022, "#566069"), rod("cd2", [0.8, 2.68, -0.285], [0.3, 2.68, -0.285], 0.022, "#566069")]
    met += [rod(f"rs{i}", [x, 0.93, -0.28], [x, 0.7, -0.28], 0.015, "#566069") for i, x in enumerate((-0.9, 0.9))]
    return module(W, H, D, [("Concrete", 0.95, 0, con), ("Metal", 0.5, 0.85, met), ("Glass", 0.1, 0, gl), ("Plastic", 0.7, 0, pla)])


for name, fn in [t for t in (("door_capsule_hatch", hatch), ("window_barred_stack", barred), ("window_shopfront_bay", shopfront)) if t[0] in sys.argv[1:]]:
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(fn(), open(d / nxt, "w"))
    print(name, nxt)
