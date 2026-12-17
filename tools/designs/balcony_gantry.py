"""Cyberpunk: gantry walkway, skybridge segment, rooftop water tank. python tools/designs/balcony_gantry.py balcony_gantry skybridge_segment roof_water_tank"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1]), str(here.parent)]
from stairs_fire_escape import c, rod, sharp, module, bolt, CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK, CON
from render import ROOT
GLASS = "#7fd0d8"
WOOD, WOOD2 = "#b98a52", "#9c7240"
LAMP = "#fff0a8"
SB = ROOT / "cyberpunk/architecture/stairs_balconies"
RF = ROOT / "cyberpunk/architecture/roofs"
CLIP = lambda x: ([0, 0, 0], [x, 20, 20])


def rep(n, at, size, col, nx, dx, **k):
    """cube repeated along x, centred on `at`"""
    return c(n, [at[0] - dx * (nx - 1) / 2, at[1], at[2]], size, col, repeat={"linear": [nx, 1, 1], "steps": [dx, 0, 0]}, **k)


def gantry():
    M, A = [], []
    X = (-1.5, -0.5, 0.5, 1.5)
    M += [c("plate", [0, 0.175, 0], [4, 0.05, 1.4], STEEL, round=0.004)]
    M += [rep("slot", [0, 0.175, 0], [0.06, 0.12, 0.7], DK, 28, 0.13, mode="sub", round=0)]
    for s in (-1, 1):
        z = 0.65 * s
        M += [c(f"str{s}", [0, 0.025, z], [4, 0.25, 0.1], CREAM, round=0.004),
              rep(f"lh{s}", [0, 0.03, z], [0.22, 0.1, 0.16], DK, 4, 1.0, mode="sub", round=0),
              c(f"kick{s}", [0, 0.28, 0.69 * s], [4, 0.16, 0.04], TEAL, round=0.004),
              rep(f"kv{s}", [0, 0.28, 0.69 * s], [0.3, 0.06, 0.12], DK, 3, 1.0, mode="sub", round=0),
              c(f"hr{s}", [0, 0.2, 0.55 * s], [3.6, 0.03, 0.08], DSTEEL, mode="sub", round=0)]
        A.append(rep(f"hz{s}", [0, 0.185, 0.55 * s], [0.1, 0.016, 0.074], ORG, 18, 0.2, round=0))
        M += [rod(f"top{s}", [-2, 1.1, 0.69 * s], [2, 1.1, 0.69 * s], 0.035, CREAM),
              rod(f"mid{s}", [-2, 0.68, 0.69 * s], [2, 0.68, 0.69 * s], 0.03, CREAM)]
        for i, x in enumerate(X):
            M += [c(f"po{s}{i}", [x, 0.65, 0.69 * s], [0.07, 0.9, 0.07], TEAL, round=0.004),
                  c(f"cap{s}{i}", [x, 1.12, 0.69 * s], [0.1, 0.04, 0.1], DSTEEL, round=0.008),
                  c(f"bp{s}{i}", [x, 0.375, 0.69 * s], [0.15, 0.03, 0.15], DSTEEL, round=0.004)]
            M += [bolt(f"pb{s}{i}{j}", [x + dx, 0.39, 0.69 * s + dz], [0, 1, 0], STEEL, 0.02, 0.025) for j, (dx, dz) in enumerate(((-0.055, -0.055), (0.055, -0.055), (-0.055, 0.055), (0.055, 0.055)))]
    for i in range(8):
        x = -1.75 + 0.5 * i
        M += [c(f"jo{i}", [x, 0.03, 0], [0.08, 0.17, 1.3], DSTEEL, round=0.004)]
        M += [bolt(f"jb{i}{s}", [x, 0.03, 0.7 * s], [0, 0, s], STEEL, 0.022, 0.025) for s in (-1, 1)]
    for k in range(4):                          # under-deck x braces in plan
        x0 = -2 + k
        M += [rod(f"xb{k}a", [x0 + 0.08, -0.07, -0.6], [x0 + 0.92, -0.07, 0.6], 0.03, STEEL),
              rod(f"xb{k}b", [x0 + 0.08, -0.07, 0.6], [x0 + 0.92, -0.07, -0.6], 0.03, STEEL)]
    # wall side: plates, bolts, hanger rods crossing in the wall plane
    for sx in (-1, 1):
        x = sx * 1.0
        M += [c(f"wp{sx}", [x, 1.15, -0.805], [0.34, 0.36, 0.05], DSTEEL, round=0.006),
              c(f"wl{sx}", [x, 1.15, -0.76], [0.16, 0.12, 0.06], TEAL, round=0.006)]
        M += [bolt(f"wb{sx}{i}", [x + dx, 1.15 + dy, -0.83], [0, 0, -1], STEEL, 0.025, 0.03) for i, (dx, dy) in enumerate(((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12)))]
        M += [rod(f"hg{sx}", [x, 1.15, -0.8], [0, 0.04, -0.7], 0.03, STEEL)]
    M += [c("clev", [0, 0.04, -0.745], [0.3, 0.22, 0.07], DSTEEL, round=0.006)]
    M += [bolt(f"cb{i}", [dx, 0.04 + dy, -0.78], [0, 0, -1], STEEL, 0.022, 0.025) for i, (dx, dy) in enumerate(((-0.1, -0.06), (0.1, -0.06), (-0.1, 0.06), (0.1, 0.06)))]
    return module([("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)], clip=([0, 0, 0], [4, 20, 20]))


def skybridge():
    con, met, gl, acc = [], [], [], []
    con += [c("floor", [0, 0.125, 0], [4, 0.25, 3.0], CON, round=0.006),
            c("roof", [0, 2.875, 0], [4, 0.25, 3.0], CON, round=0.006),
            rep("ub", [0, 0.0, 0], [1.4, 0.08, 2.4], "#8f8a7c", 2, 2.0, mode="sub", round=0),
            c("cab", [0, 0.25, 0], [3.7, 0.05, 0.14], "#8f8a7c", mode="sub", round=0),
            c("rg1", [0, 3.0, -0.6], [3.7, 0.08, 0.06], "#8f8a7c", mode="sub", round=0),
            c("rg2", [0, 3.0, 0.6], [3.7, 0.08, 0.06], "#8f8a7c", mode="sub", round=0)]
    for s in (-1, 1):
        con.append(c(f"fh{s}", [0, 0.25, 1.0 * s], [3.7, 0.04, 0.1], "#8f8a7c", mode="sub", round=0))
        acc.append(rep(f"fz{s}", [0, 0.235, 1.0 * s], [0.1, 0.016, 0.074], ORG, 18, 0.2, round=0))
    acc.append(c("lt", [0, 2.745, 0], [3.4, 0.03, 0.2], LAMP, round=0))
    con.append(c("ltr", [0, 2.75, 0], [3.5, 0.04, 0.26], "#8f8a7c", mode="sub", round=0))
    for s in (-1, 1):
        z = 1.4 * s
        met += [c(f"wall{s}", [0, 1.5, z], [4, 2.5, 0.2], TEAL, round=0.004),
                c(f"win{s}", [0, 1.75, z], [3.4, 1.0, 0.3], DK, mode="sub", round=0),
                rep(f"vent{s}", [0, 0.62, z], [0.4, 0.12, 0.3], DK, 6, 0.55, mode="sub", round=0),
                c(f"sill{s}", [0, 1.22, 1.52 * s], [3.5, 0.05, 0.08], CREAM, round=0.004),
                c(f"curb{s}", [0, 3.06, 1.44 * s], [4, 0.12, 0.12], CREAM, round=0.004),
                rep(f"drn{s}", [0, 3.08, 1.44 * s], [0.25, 0.1, 0.14], DK, 3, 1.0, mode="sub", round=0),
                rod(f"rail{s}", [-2, 1.0, 1.2 * s], [2, 1.0, 1.2 * s], 0.04, CREAM),
                rod(f"pipe{s}", [-2, 3.16, 0.9 * s], [2, 3.16, 0.9 * s], 0.08, STEEL if s < 0 else CREAM)]
        gl.append(c(f"gl{s}", [0, 1.75, z], [3.5, 1.1, 0.04], GLASS, round=0))
        for i, x in enumerate((-1, 0, 1)):
            met += [c(f"mu{s}{i}", [x, 1.75, z], [0.1, 1.0, 0.12], CREAM, round=0.004),
                    c(f"rb{s}{i}", [x, 1.0, 1.2 * s], [0.08, 0.07, 0.2], DSTEEL, round=0.004)]
            met.append(c(f"pc{s}{i}", [x, 3.1, 0.9 * s], [0.12, 0.2, 0.24], DSTEEL, round=0.004))
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        met += [c(f"rt{i}", [x, 3.05, 0], [0.3, 0.1, 3.2], CREAM, round=0.004),
                c(f"rbt{i}", [x, -0.05, 0], [0.3, 0.1, 3.2], CREAM, round=0.004)]
        for s in (-1, 1):
            met += [c(f"rs{i}{s}", [x, 1.5, 1.55 * s], [0.3, 3.2, 0.1], CREAM, round=0.004),
                    c(f"rk{i}{s}", [x, 1.75, 1.56 * s], [0.1, 0.8, 0.12], DK, mode="sub", round=0),
                    c(f"rkt{i}{s}", [x, 3.0, 1.5 * s], [0.3, 0.3, 0.3], DSTEEL, rotate=[45, 0, 0], round=0.006),
                    c(f"pil{i}{s}", [x, 1.5, 1.27 * s], [0.14, 2.5, 0.08], DTEAL, round=0.004)]
            met += [bolt(f"rb{i}{s}{j}", [x, 0.4 + 0.45 * j if j < 2 else 2.5 + 0.2 * (j - 2), 1.6 * s], [0, 0, s], STEEL, 0.03, 0.03) for j in range(5)]
        met += [c(f"rkf{i}", [x, 1.75, 1.56], [0.1, 0.8, 0.12], DK, mode="sub", round=0)] if False else []
    for s in (-1, 1):                            # end flanges with bolt holes
        x = 1.95 * s
        met += [c(f"ft{s}", [x, 3.075, 0], [0.1, 0.15, 3.3], DSTEEL, round=0.004),
                c(f"fb{s}", [x, -0.075, 0], [0.1, 0.15, 3.3], DSTEEL, round=0.004)]
        for t in (-1, 1):
            met.append(c(f"fs{s}{t}", [x, 1.5, 1.575 * t], [0.1, 3.0, 0.15], DSTEEL, round=0.004))
            met.append(c(f"fh{s}{t}", [x, 1.5, 1.575 * t], [0.2, 0.05, 0.05], DK, mode="sub", round=0, repeat={"linear": [1, 6, 1], "steps": [0, 0.4, 0]}) if False else
                       c(f"fh{s}{t}", [x, 0.5, 1.575 * t], [0.2, 0.05, 0.05], DK, mode="sub", round=0, repeat={"linear": [1, 6, 1], "steps": [0, 0.4, 0]}))
        met.append(c(f"fht{s}", [x, 3.075, -1.2], [0.2, 0.05, 0.05], DK, mode="sub", round=0, repeat={"linear": [1, 1, 7], "steps": [0, 0, 0.4]}))
        met.append(c(f"fhb{s}", [x, -0.075, -1.2], [0.2, 0.05, 0.05], DK, mode="sub", round=0, repeat={"linear": [1, 1, 7], "steps": [0, 0, 0.4]}))
    return module([("Metal", 0.5, 0.85, met), ("Glass", 0.1, 0.1, gl), ("Concrete", 0.95, 0, con), ("Accent", 0.6, 0.1, acc)], clip=([0, 0, 0], [4, 20, 20]))


def tank():
    M, A, W = [], [], []
    L = 1.2
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = sx * L, sz * L
        M += [c(f"lg{i}", [x, 0.73, z], [0.14, 1.46, 0.14], TEAL, round=0.004),
              c(f"ft{i}", [x, 0.02, z], [0.36, 0.04, 0.36], DSTEEL, round=0.004),
              c(f"lc{i}", [x, 1.48, z], [0.2, 0.06, 0.2], DSTEEL, round=0.004)]
        M += [bolt(f"fb{i}{j}", [x + dx, 0.04, z + dz], [0, 1, 0], STEEL, 0.022, 0.03) for j, (dx, dz) in enumerate(((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)))]
    for s in (-1, 1):
        M += [c(f"bx{s}", [0, 1.53, L * s], [2.6, 0.12, 0.12], CREAM, round=0.004),
              c(f"bz{s}", [L * s, 1.53, 0], [0.12, 0.12, 2.6], CREAM, round=0.004),
              c(f"tx{s}", [0, 0.7, L * s], [2.4, 0.08, 0.08], CREAM, round=0.004),
              c(f"tz{s}", [L * s, 0.7, 0], [0.08, 0.08, 2.4], CREAM, round=0.004)]
        M += [rod(f"xa{s}", [-1.15, 0.12, L * s], [1.15, 1.42, L * s], 0.04, STEEL), rod(f"xb{s}", [1.15, 0.12, L * s], [-1.15, 1.42, L * s], 0.04, STEEL),
              rod(f"xc{s}", [L * s, 0.12, -1.15], [L * s, 1.42, 1.15], 0.04, STEEL), rod(f"xd{s}", [L * s, 0.12, 1.15], [L * s, 1.42, -1.15], 0.04, STEEL)]
    M += [c("bm", [0, 1.53, 0], [0.12, 0.12, 2.4], CREAM, round=0.004)]
    for i in range(13):                          # wood plank deck, real gaps
        z = (i - 6) * 0.225
        W.append(c(f"pk{i}", [0, 1.63, z], [3.0, 0.06, 0.2], WOOD if i % 2 else WOOD2, round=0.008))
    W += [c("pkn", [0, 1.65, 0], [0.5, 0.03, 0.03], "#6a4a28", mode="sub", round=0, repeat={"linear": [1, 1, 1], "steps": [0, 0, 0]})]
    W[-1] = c("pkn", [-1.4, 1.65, 0], [0.04, 0.04, 3.2], "#6a4a28", mode="sub", round=0, repeat={"linear": [2, 1, 1], "steps": [2.8, 0, 0]})
    # tank body
    M.append(rod("body", [0, 1.66, 0], [0, 3.56, 0], 1.25, "#e2dcc4", round=0.04))
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        M.append(c(f"sg{k}", [1.24 * math.cos(a), 2.6, 1.24 * math.sin(a)], [0.05, 1.8, 0.07], "#9a9484", mode="sub", rotate=[0, -math.degrees(a), 0], round=0))
    for h, y in enumerate((1.82, 2.62, 3.42)):
        M.append(rod(f"hoop{h}", [0, y - 0.07, 0], [0, y + 0.07, 0], 1.29, TEAL, round=0.01))
        for k in range(32):
            a = math.radians(k * 11.25)
            M.append(rod(f"rv{h}{k}", [1.285 * math.cos(a), y, 1.285 * math.sin(a)], [1.32 * math.cos(a), y, 1.32 * math.sin(a)], 0.025, STEEL))
    # lid: cone with a flat manhole, rim ring
    M.append({"name": "rim", "brush": "cylinder", "from": [0, 3.54, 0], "to": [0, 3.62, 0], "radius": 1.31, "color": DSTEEL, "round": 0.01})
    M.append({"name": "lid", "brush": "lathe", "at": [0, 3.82, 0], "color": "#d6cfb4", "profile": [[1.28, -0.2], [0.98, -0.1], [0.68, 0.0], [0.5, 0.1], [0.4, 0.2]]})
    M += [rod("hatch", [0, 4.0, 0], [0, 4.08, 0], 0.4, DSTEEL, round=0.01),
          rod("hatchs", [0, 4.06, 0], [0, 4.09, 0], 0.24, DK, mode="sub")]
    for k in range(8):
        a = math.radians(k * 45)
        M.append(bolt(f"hb{k}", [0.33 * math.cos(a), 4.08, 0.33 * math.sin(a)], [0, 1, 0], STEEL, 0.03, 0.03))
    M += [rod("vent", [-0.85, 3.7, 0.2], [-0.85, 4.0, 0.2], 0.1, STEEL), rod("ventc", [-0.85, 4.0, 0.2], [-0.85, 4.07, 0.2], 0.16, DSTEEL)]
    A.append(rod("hlp", [0, 4.08, 0], [0, 4.1, 0], 0.07, ORG))
    # hatch recess on the side: plate with bolts and handle
    M += [c("ip", [0, 2.2, 0], [0.8, 0.6, 0.3], "#444444", mode="sub", rotate=[0, 0, 0], round=0)] if False else []
    M += [c("ipl", [-1.28, 2.2, 0.4], [0.06, 0.55, 0.55], DTEAL, rotate=[0, -18, 0], round=0.006)]
    M += [bolt(f"ib{i}", [-1.30 + 0.0, 2.2 + dy, 0.4 + dz], [-0.95, 0, -0.3], STEEL, 0.025, 0.03) for i, (dy, dz) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)))]
    # pipes: outlet low with valve, overflow down the side, fill pipe into the lid
    M += [rod("out", [1.2, 1.9, 0.3], [1.85, 1.9, 0.3], 0.08, STEEL), rod("outf", [1.78, 1.9, 0.3], [1.84, 1.9, 0.3], 0.14, DSTEEL),
          rod("outd", [1.85, 1.9, 0.3], [1.85, 0.2, 0.3], 0.08, STEEL), rod("outs", [1.85, 0.18, 0.3], [2.1, 0.18, 0.3], 0.08, STEEL),
          rod("outc", [2.04, 0.18, 0.3], [2.1, 0.18, 0.3], 0.14, DSTEEL),
          c("clmp", [1.85, 1.2, 0.3], [0.2, 0.1, 0.2], DSTEEL, round=0.004), c("clmp2", [1.85, 0.6, 0.3], [0.2, 0.1, 0.2], DSTEEL, round=0.004)]
    M += [rod("ovf", [1.28, 3.3, -0.4], [1.45, 3.3, -0.4], 0.07, STEEL), rod("ovfd", [1.45, 3.3, -0.4], [1.45, 2.2, -0.4], 0.07, STEEL),
          rod("fill", [0.5, 3.7, -0.9], [0.5, 2.9, -0.9], 0.00001, STEEL)]
    M.pop()
    A += [rod("vw", [1.85, 1.35, 0.3], [1.85, 1.43, 0.3], 0.22, ORG), rod("vwh", [1.85, 1.33, 0.3], [1.85, 1.46, 0.3], 0.09, DK, mode="sub")]
    M += [rod("vst", [1.85, 1.2, 0.3], [1.85, 1.4, 0.3], 0.04, DSTEEL)]
    M += [rod("fp", [0.3, 3.74, -0.55], [0.3, 4.12, -0.55], 0.08, STEEL), rod("fpe", [0.3, 4.12, -0.55], [0.0, 4.12, -0.2], 0.08, STEEL)]
    # ladder: stiles to the ground, standoffs to the tank and deck beams
    for s in (-1, 1):
        x = 0.22 * s
        M += [rod(f"ls{s}", [x, 0.0, 1.55], [x, 3.5, 1.55], 0.035, ORG if False else STEEL)]
        M += [c(f"st{s}a", [x, 1.53, 1.38], [0.06, 0.06, 0.34], DSTEEL, round=0.004),
              c(f"st{s}b", [x, 3.2, 1.4], [0.06, 0.06, 0.34], DSTEEL, round=0.004),
              c(f"st{s}c", [x, 2.4, 1.4], [0.06, 0.06, 0.34], DSTEEL, round=0.004)]
    for k in range(12):
        M.append(rod(f"rg{k}", [-0.22, 0.3 + 0.28 * k, 1.55], [0.22, 0.3 + 0.28 * k, 1.55], 0.028, CREAM))
    M += [c("lft", [0, 0.015, 1.55], [0.6, 0.03, 0.3], DSTEEL, round=0.004)]
    A += [c(f"lh{k}", [0, 0.9 + k * 0.6, 1.585], [0.3, 0.1, 0.012], ORG, round=0) for k in range(1)]
    return module([("Metal", 0.5, 0.85, M), ("Wood", 0.9, 0, W), ("Accent", 0.6, 0.1, A)], clip=None)


T = {"balcony_gantry": (SB, gantry), "skybridge_segment": (SB, skybridge), "roof_water_tank": (RF, tank)}
for name in sys.argv[1:]:
    base, fn = T[name]
    d = base / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(fn(), open(d / nxt, "w"))
    print(name, nxt)
