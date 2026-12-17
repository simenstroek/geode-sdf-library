"""Cyberpunk roofs: AC cluster, shack, landing pad edge. python tools/designs/roof_ac_cluster.py roof_ac_cluster roof_shack roof_landing_pad"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1]), str(here.parent)]
from stairs_fire_escape import c, rod, sharp, module, bolt, CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK, CON
from render import ROOT
RF = ROOT / "cyberpunk/architecture/roofs"
WOOD, WOOD2, PLY, GREY = "#b98a52", "#9c7240", "#d9bd8a", "#8f8a7c"
SHEET = "#cfd6d8"


def rep(n, at, size, col, nx, dx, **k):
    return c(n, [at[0] - dx * (nx - 1) / 2, at[1], at[2]], size, col, repeat={"linear": [nx, 1, 1], "steps": [dx, 0, 0]}, **k)


def ac():
    M, P, C, A = [], [], [], []
    C += [c("slab", [0, 0.06, 0], [3.95, 0.12, 1.95], CON, round=0.006),
          rep("dr", [0, 0.12, 0], [0.5, 0.05, 0.1], GREY, 2, 3.0, mode="sub", round=0),
          c("dg", [0, 0.12, 0], [3.5, 0.04, 0.06], GREY, mode="sub", round=0)]
    for i, x in enumerate((-1.85, -0.62, 0.62, 1.85)):
        for j, z in enumerate((-0.9, 0.9)):
            C.append(c(f"fp{i}{j}", [x, 0.15, z], [0.4, 0.08, 0.4], CON, round=0.006))
            M.append(c(f"ft{i}{j}", [x, 0.2, z], [0.3, 0.03, 0.3], DSTEEL, round=0.004))
            M += [bolt(f"fb{i}{j}{k}", [x + dx, 0.215, z + dz], [0, 1, 0], STEEL, 0.02, 0.025) for k, (dx, dz) in enumerate(((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1), (0.1, 0.1)))]
            M.append(c(f"lg{i}{j}", [x, 0.36, z], [0.12, 0.3, 0.12], TEAL, round=0.004))
    for s in (-1, 1):                                   # long beams and cross rails
        M += [c(f"bm{s}", [0, 0.5, 0.9 * s], [3.9, 0.12, 0.12], DTEAL, round=0.004),
              c(f"bm2{s}", [0, 0.5, 0.15 * s], [3.9, 0.1, 0.1], TEAL, round=0.004)]
    for x in (-1.85, -0.62, 0.62, 1.85):
        M.append(c(f"cr{x}", [x, 0.5, 0], [0.1, 0.1, 1.9], TEAL, round=0.004))
    for i, (x, col) in enumerate(((-1.0, CREAM), (1.0, "#e9d9a6"))):
        for j, z in enumerate((-0.5, 0.5)):
            n = f"u{i}{j}"
            sg = 1 if z > 0 else -1
            P += [c(n, [x, 1.05, z], [1.6, 1.1, 0.8], col if (i + j) % 2 == 0 else "#9fd1c9", round=0.01),
                  rep(n + "lv", [x, 1.05, z + 0.4 * sg], [1.2, 0.045, 0.14], DK, 7, 0.14, mode="sub", round=0, ) if False else
                  c(n + "lv", [x, 0.74, z + 0.4 * sg], [1.2, 0.05, 0.14], DK, mode="sub", round=0, repeat={"linear": [1, 6, 1], "steps": [0, 0.12, 0]}),
                  c(n + "dr", [x + 0.8, 1.05, z], [0.1, 0.7, 0.5], DK, mode="sub", round=0),
                  c(n + "rc", [x, 1.58, z], [1.5, 0.04, 0.7], DK, mode="sub", round=0),
                  rod(n + "fr", [x, 1.5, z], [x, 1.61, z], 0.33, DK, mode="sub"),
                  c(n + "ps", [x - 0.45, 1.15, z - 0.4 * sg], [0.22, 0.3, 0.1], DK, mode="sub", round=0)]
            M += [rod(n + "rg", [x, 1.6, z], [x, 1.68, z], 0.38, DSTEEL, round=0.008),
                  rod(n + "rs", [x, 1.59, z], [x, 1.69, z], 0.33, DK, mode="sub"),
                  rod(n + "hb", [x, 1.52, z], [x, 1.66, z], 0.07, STEEL),
                  c(n + "ba", [x, 1.64, z], [0.7, 0.03, 0.04], STEEL, round=0.002),
                  c(n + "bb", [x, 1.64, z], [0.04, 0.03, 0.7], STEEL, round=0.002),
                  c(n + "bc", [x, 1.64, z], [0.5, 0.03, 0.04], STEEL, rotate=[0, 45, 0], round=0.002),
                  c(n + "bd", [x, 1.64, z], [0.5, 0.03, 0.04], STEEL, rotate=[0, -30, 0], round=0.002)]
            M += [c(n + "bl%d" % k, [x + 0.19 * math.cos(math.radians(k * 90 + 30)), 1.56, z + 0.19 * math.sin(math.radians(k * 90 + 30))], [0.2, 0.025, 0.09], STEEL, rotate=[0, -(k * 90 + 30), 0], round=0.002) for k in range(4)]
            M += [bolt(n + "rb%d" % k, [x + 0.43 * math.cos(math.radians(k * 45)), 1.67, z + 0.43 * math.sin(math.radians(k * 45))], [0, 1, 0], STEEL, 0.022, 0.025) for k in range(8)]
            # corner posts, front handle plate and stripe
            for sx in (-1, 1):
                M.append(c(n + "cp%d" % sx, [x + 0.8 * sx, 1.05, z + 0.4 * sg], [0.08, 1.12, 0.08], DTEAL, round=0.004))
            M.append(c(n + "hp", [x, 0.92, z + 0.42 * sg], [0.34, 0.2, 0.05], DSTEEL, round=0.004))
            M += [bolt(n + "hq%d" % k, [x + dx, 0.92 + dy, z + 0.445 * sg], [0, 0, sg], STEEL, 0.02, 0.025) for k, (dx, dy) in enumerate(((-0.13, -0.07), (0.13, -0.07), (-0.13, 0.07), (0.13, 0.07)))]
            A.append(c(n + "mk", [x - 0.55, 1.4, z + 0.402 * sg], [0.3, 0.08, 0.012], ORG, round=0))
            # suction stub on inner face to manifold
            M.append(rod(n + "st", [x - 0.6, 0.9, z - 0.4 * sg], [x - 0.6, 0.9, 0.0], 0.055, STEEL))
            M.append(rod(n + "stf", [x - 0.6, 0.9, z - 0.43 * sg], [x - 0.6, 0.9, z - 0.38 * sg], 0.09, DSTEEL))
            A.append(rod(n + "sta", [x - 0.6, 0.9, z - 0.2 * sg], [x - 0.6, 0.9, z - 0.17 * sg], 0.075, ORG))
    # manifold along x in the gap, end elbows down, vertical risers
    M += [rod("mf", [-1.92, 0.9, 0], [1.92, 0.9, 0], 0.08, STEEL),
          rod("mfl", [-1.92, 0.9, 0], [-1.92, 0.25, 0], 0.08, STEEL), rod("mfr", [1.92, 0.9, 0], [1.92, 0.25, 0], 0.08, STEEL)]
    A += [rod(f"mb{k}", [x - 0.03, 0.9, 0], [x + 0.03, 0.9, 0], 0.105, ORG) for k, x in enumerate((-1.5, -0.2, 0.2, 1.5))]
    M += [rod(f"mc{k}", [x - 0.035, 0.9, 0], [x + 0.035, 0.9, 0], 0.11, DSTEEL) for k, x in enumerate((-1.2, 0.0, 1.2))]
    # collector duct on top, with flanges, stack
    M += [c("duct", [0, 1.78, 0], [3.9, 0.3, 0.3], TEAL, round=0.01),
          c("dsl", [0, 1.9, 0], [0.4, 0.04, 0.12], DK, mode="sub", round=0, repeat={"linear": [6, 1, 1], "steps": [0.6, 0, 0]}) if False else
          rep("dsl", [0, 1.9, 0], [0.3, 0.1, 0.1], DK, 6, 0.6, mode="sub", round=0)]
    for k, x in enumerate((-1.2, 0.0, 1.2)):
        M.append(c(f"df{k}", [x, 1.78, 0], [0.08, 0.38, 0.38], DSTEEL, round=0.004))
    for sx in (-1, 1):
        M += [c(f"dd{sx}", [1.8 * sx, 1.7, 0], [0.04, 0.5, 0.5], DSTEEL, round=0.004) if False else c(f"dd{sx}", [1.93 * sx, 1.78, 0], [0.06, 0.4, 0.4], DSTEEL, round=0.004)]
        M += [bolt(f"dbl{sx}{k}", [1.96 * sx, 1.78 + dy, dz], [sx, 0, 0], STEEL, 0.022, 0.03) for k, (dy, dz) in enumerate(((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)))]
    M += [c(f"dsp{k}", [x, 1.62, 0], [0.12, 0.12, 0.36], DSTEEL, round=0.004) for k, x in enumerate((-1.6, -0.6, 0.6, 1.6))]
    M += [rod("stk", [0, 1.93, 0], [0, 2.0, 0], 0.001, STEEL)] if False else []
    return module([("Metal", 0.5, 0.85, M), ("Concrete", 0.95, 0, C), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


def hfn(z):                                             # shack roof underside height at z
    return 2.75 - (z + 1.5) * 0.1167


def shack():
    M, W, P, A = [], [], [], []
    # pallet base: two stacked layers of runners and boards
    for k in range(2):
        y0 = 0.15 * k
        for i in range(4):
            W.append(c(f"run{k}{i}", [-1.35 + 0.9 * i, y0 + 0.05, 0], [0.18, 0.1, 3.0 - 0.1 * k], WOOD2, round=0.006))
        for i in range(11):
            W.append(c(f"bd{k}{i}", [0, y0 + 0.12, -1.4 + 0.28 * i], [3.0 - 0.06 * k, 0.04, 0.2], WOOD if (i + k) % 2 else WOOD2, round=0.006))
    # front wall z=+1.45: plywood left (door cut), sheet right (window cut)
    W += [c("fw", [-0.65, 1.4, 1.45], [1.7, 2.15, 0.08], PLY, round=0.006),
          c("fwd", [-0.65, 1.19, 1.45], [0.9, 1.85, 0.3], DK, mode="sub", round=0),
          c("fwg", [-0.65, 1.4, 1.49], [1.5, 0.04, 0.04], WOOD2, mode="sub", round=0),
          c("fwg2", [-1.35, 1.4, 1.49], [0.04, 1.9, 0.04], WOOD2, mode="sub", round=0)]
    W += [bolt(f"fwn{i}{j}", [-1.4 + 0.3 * i, 2.3 - 0.1 * (j % 2), 1.5], [0, 0, 1], STEEL, 0.02, 0.02) for i in range(2) for j in range(1)]
    M += [c("fs", [0.9, 1.4, 1.45], [1.3, 2.15, 0.06], "#7fb7b0", round=0.004),
          c("fsw", [0.85, 1.55, 1.45], [0.75, 0.55, 0.3], DK, mode="sub", round=0)]
    M += [rod(f"fsr{i}", [0.3 + 0.12 * i, 0.38, 1.5], [0.3 + 0.12 * i, 2.45, 1.5], 0.03, "#7fb7b0") for i in range(10)]
    M += [c("fsill", [0.85, 1.25, 1.52], [0.85, 0.05, 0.12], DSTEEL, round=0.004),
          c("fhd", [0.85, 1.85, 1.5], [0.85, 0.05, 0.08], DSTEEL, round=0.004),
          c("fjl", [0.4, 1.55, 1.5], [0.06, 0.65, 0.08], DSTEEL, round=0.004), c("fjr", [1.3, 1.55, 1.5], [0.06, 0.65, 0.08], DSTEEL, round=0.004)]
    M += [c(f"bar{i}", [0.65 + 0.2 * i, 1.55, 1.46], [0.03, 0.55, 0.03], STEEL, round=0.002) for i in range(3)]
    # door leaf ajar, with frame and panels
    M += [c("dfr", [-1.13, 1.2, 1.5], [0.08, 1.85, 0.12], DSTEEL, round=0.004), c("dfr2", [-0.17, 1.2, 1.5], [0.08, 1.85, 0.12], DSTEEL, round=0.004),
          c("dfh", [-0.65, 2.17, 1.5], [1.1, 0.08, 0.12], DSTEEL, round=0.004)]
    hx, hz, a = -1.1, 1.52, math.radians(30)
    M += [c("door", [hx + 0.4 * math.cos(a), 1.2, hz + 0.4 * math.sin(a)], [0.8, 1.8, 0.05], "#d9a23a" if False else "#c9712a", rotate=[0, -30, 0], round=0.004),
          c("dpan", [hx + 0.4 * math.cos(a) + 0.03 * math.sin(a), 1.55, hz + 0.4 * math.sin(a) - 0.03 * math.cos(a)], [0.5, 0.5, 0.05], DK, mode="sub", rotate=[0, -30, 0], round=0),
          c("dhg1", [hx + 0.03, 0.6, hz + 0.03], [0.1, 0.12, 0.1], DSTEEL, round=0.004), c("dhg2", [hx + 0.03, 1.8, hz + 0.03], [0.1, 0.12, 0.1], DSTEEL, round=0.004)]
    M.append(c("dhd", [hx + 0.72 * math.cos(a) + 0.06 * math.sin(a), 1.15, hz + 0.72 * math.sin(a) - 0.06 * math.cos(a)], [0.07, 0.07, 0.14], STEEL, rotate=[0, -30, 0], round=0.004))
    A += [c("dst", [hx + 0.4 * math.cos(a) + 0.03 * math.sin(a) * 1, 0.45, hz + 0.4 * math.sin(a) - 0.0], [0.7, 0.14, 0.01], ORG, rotate=[0, -30, 0], round=0)]
    # step to door
    W.append(c("step", [-0.65, 0.34, 1.7], [1.0, 0.1, 0.4], WOOD2, round=0.006))
    # side walls from vertical boards following the roof line
    for i in range(14):
        z = -1.4 + 0.21 * i
        h = hfn(z) - 0.3
        yc = 0.3 + h / 2
        W.append(c(f"lw{i}", [-1.45, yc, z], [0.08, h, 0.2], PLY if i % 3 else WOOD, round=0.006))
        if i % 2 == 0:
            M.append(c(f"rw{i}", [1.45, yc, z], [0.08, h, 0.4], SHEET if i % 4 else "#8fc7c1", round=0.004))
            M += [rod(f"rr{i}{k}", [1.5, 0.3, z - 0.15 + 0.1 * k], [1.5, 0.3 + h, z - 0.15 + 0.1 * k], 0.03, SHEET if i % 4 else "#8fc7c1") for k in range(4)]
    W += [c("lws", [-1.5, 1.2, 0.3], [0.04, 0.5, 0.9], DK, mode="sub", round=0), c("lwx", [-1.5, 1.2, 0.3], [0.04, 0.5, 0.9], PLY, round=0) if False else c("lwx", [-1.5, 1.2, 0.3], [0.03, 0.04, 0.9], WOOD2, round=0)]
    # back wall: dark teal sheet with vents
    M += [c("bw", [0, 1.55, -1.45], [2.9, 2.5, 0.08], TEAL, round=0.004),
          rep("bv", [0, 1.1, -1.5], [0.2, 0.6, 0.1], DK, 6, 0.4, mode="sub", round=0),
          rep("bsm", [0, 2.35, -1.5], [2.7, 0.04, 0.1], DTEAL, 1, 0, mode="sub", round=0)]
    M += [c(f"bpt{i}", [-0.8 + 1.6 * i, 1.9, -1.5], [0.7, 0.5, 0.04], "#9ccfc9" if i else DTEAL, round=0.004) for i in range(2)]
    M += [bolt(f"bpb{i}{k}", [-0.8 + 1.6 * i + dx, 1.9 + dy, -1.52], [0, 0, -1], STEEL, 0.02, 0.025) for i in range(2) for k, (dx, dy) in enumerate(((-0.28, -0.18), (0.28, -0.18), (-0.28, 0.18), (0.28, 0.18)))]
    # corner posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"cp{sx}{sz}", [1.5 * sx, 0.3 + (hfn(1.5 * sz) - 0.3) / 2, 1.5 * sz], [0.12, hfn(1.5 * sz) - 0.3, 0.12], DSTEEL, round=0.004))
    # roof: corrugated ridges following the slope, plus ply patch and ribs
    def yr(z):
        return hfn(z) + 0.06
    M += [rod(f"rf{i}", [-1.72 + 0.115 * i, yr(-1.7), -1.7], [-1.72 + 0.115 * i, yr(1.75), 1.75], 0.06, SHEET if (i // 5) % 2 == 0 else "#c9a37c") for i in range(31)]
    for k, z in enumerate((-1.5, 0.0, 1.5)):
        M.append(c(f"pu{k}", [0, hfn(z) - 0.03, z], [3.5, 0.08, 0.12], DSTEEL, round=0.004))
    for sx in (-1, 1):
        M.append(c(f"rim{sx}", [1.72 * sx, yr(0) - 0.0, 0], [0.06, 0.1, 3.5], DSTEEL, rotate=[math.degrees(math.atan(0.1167)), 0, 0], round=0.004))
    W.append(c("rpatch", [-0.6, yr(0.5) + 0.1, 0.5], [0.9, 0.04, 0.7], PLY, rotate=[math.degrees(math.atan(0.1167)), 0, 0], round=0.004))
    M += [bolt(f"rpb{k}", [-0.6 + dx, yr(0.5 + dz) + 0.125, 0.5 + dz], [0, 1, 0], STEEL, 0.025, 0.03) for k, (dx, dz) in enumerate(((-0.35, -0.28), (0.35, -0.28), (-0.35, 0.28), (0.35, 0.28)))]
    # stovepipe: collar, chunky pipe, bands, rain cap
    sx0, sz0 = 0.9, -0.5
    M += [rod("sp", [sx0, yr(sz0) - 0.1, sz0], [sx0, 3.5, sz0], 0.11, STEEL),
          rod("spc", [sx0, yr(sz0), sz0], [sx0, yr(sz0) + 0.12, sz0], 0.2, DSTEEL),
          rod("spb1", [sx0, 3.0, sz0], [sx0, 3.1, sz0], 0.14, DSTEEL), rod("spb2", [sx0, 3.2, sz0], [sx0, 3.3, sz0], 0.14, DSTEEL),
          rod("spk", [sx0, 3.45, sz0], [sx0, 3.55, sz0], 0.2, DSTEEL, round=0.01)]
    M += [c(f"sps{k}", [sx0 + 0.3 * math.cos(math.radians(k * 90 + 45)) * 0, 3.0 + 0.25 * k, sz0], [0.2, 0.2, 0.05], DK, mode="sub", round=0) for k in range(0)]
    M += [c("spg", [sx0, 3.25, sz0 + 0.1], [0.12, 0.3, 0.1], DK, mode="sub", round=0)]
    for k in range(3):
        M.append(rod(f"spw{k}", [sx0, 3.0 + 0.0, sz0], [sx0 + [0.5, -0.5, 0][k], yr(sz0 + [0.4, 0.4, -0.5][k]) + 0.0, sz0 + [0.4, 0.4, -0.5][k]], 0.02, STEEL)) if False else None
    A.append(rod("spa", [sx0, 3.1, sz0], [sx0, 3.14, sz0], 0.15, ORG))
    # satellite dish, chunky, with mast
    dx0, dz0 = -0.7, -0.6
    M += [rod("mast", [dx0, yr(dz0) - 0.05, dz0], [dx0, 2.95, dz0], 0.07, DSTEEL), c("mbase", [dx0, yr(dz0) + 0.04, dz0], [0.4, 0.06, 0.4], DSTEEL, round=0.004),
          c("arm", [dx0, 2.98, dz0 + 0.1], [0.14, 0.14, 0.34], STEEL, round=0.006)]
    M += [bolt(f"mbb{k}", [dx0 + dx, yr(dz0) + 0.07, dz0 + dz], [0, 1, 0], STEEL, 0.022, 0.025) for k, (dx, dz) in enumerate(((-0.15, -0.15), (0.15, -0.15), (-0.15, 0.15), (0.15, 0.15)))]
    P += [{"name": "dish", "brush": "lathe", "at": [dx0, 3.15, dz0 + 0.3], "color": CREAM, "rotate": [-55, 0, 0], "profile": [[0.0, -0.1], [0.22, -0.07], [0.42, 0.0], [0.5, 0.06]]}]
    M += [rod("feed", [dx0, 3.55 - 0.0, dz0 + 0.3], [dx0, 3.55, dz0 + 0.3], 0.001, STEEL)] if False else []
    A.append(rod("dishrim", [dx0, 3.5, dz0 + 0.3], [dx0, 3.5, dz0 + 0.3], 0.001, ORG)) if False else None
    # window unit AC box on left wall, hanging
    P += [c("acb", [-1.7, 1.7, -0.7], [0.35, 0.4, 0.6], CREAM, round=0.01),
          c("acg", [-1.89, 1.7, -0.7], [0.04, 0.3, 0.4], DK, mode="sub", round=0, ),
          c("acv", [-1.89, 1.7, -0.7], [0.05, 0.03, 0.4], DK, mode="sub", round=0, repeat={"linear": [1, 1, 1], "steps": [0, 0, 0]})]
    P.pop(); P.pop()
    P += [c("acg", [-1.89, 1.6, -0.7], [0.04, 0.04, 0.44], DK, mode="sub", round=0, repeat={"linear": [1, 5, 1], "steps": [0, 0.06, 0]})]
    M += [c(f"acs{k}", [-1.58, 1.4, -0.7 + 0.2 * (k * 2 - 1) * 1.0], [0.1, 0.06, 0.1], DSTEEL, round=0.004) for k in range(2)]
    M += [c("acbr", [-1.58, 1.46, -0.7], [0.12, 0.1, 0.6], DSTEEL, round=0.004)]
    # orange house number marker and hazard bar on front sheet
    A += [c("mk1", [0.25, 2.4, 1.488], [0.1, 0.3, 0.012], ORG, rotate=[0, 0, 0], round=0), c("mk2", [0.25, 2.4, 1.488], [0.3, 0.1, 0.012], ORG, round=0),
          c("mk3", [-0.65, 2.35, 1.495], [0.3, 0.1, 0.012], ORG, round=0)]
    return module([("Metal", 0.5, 0.85, M), ("Wood", 0.9, 0, W), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


def pad():
    C, M, A = [], [], []
    C += [c("slab", [0, 0.3, 0], [4.3, 0.6, 1.5], CON, round=0.006)]
    C += [c("gut", [0, 0.6, -0.42], [4.4, 0.08, 0.1], GREY, mode="sub", round=0),
          rep("gsl", [0, 0.4, -0.42], [0.34, 0.5, 0.06], DK, 7, 0.6, mode="sub", round=0),
          rep("scp", [0, 0.22, 0.75], [0.42, 0.18, 0.3], DK, 4, 1.0, mode="sub", round=0),
          c("jt", [0, 0.6, 0.55], [4.4, 0.03, 0.04], GREY, mode="sub", round=0)]
    for k in range(22):
        x = -2.1 + 0.2 * k
        C.append(c(f"hz{k}", [x, 0.585, 0.12], [0.1, 0.06, 0.52], DK, mode="sub", rotate=[0, 45, 0], round=0))
        A.append(c(f"ha{k}", [x, 0.57, 0.12], [0.08, 0.03, 0.5], ORG, rotate=[0, 45, 0], round=0))
    C.append(c("mkg", [0, 0.585, -0.2], [4.4, 0.06, 0.05], DK, mode="sub", round=0))
    A.append(c("mka", [0, 0.57, -0.2], [4.4, 0.03, 0.035], ORG, round=0))
    for k, x in enumerate((-1.0, 1.0)):
        C += [c(f"mp{k}", [x, 0.52, 0.35], [0.45, 0.18, 0.45], DK, mode="sub", round=0)]
        M += [rod(f"mr{k}", [x, 0.43, 0.35], [x, 0.5, 0.35], 0.16, DSTEEL, round=0.008), rod(f"mrs{k}", [x, 0.42, 0.35], [x, 0.51, 0.35], 0.095, DK, mode="sub"),
              c(f"mbr{k}", [x, 0.5, 0.35], [0.42, 0.04, 0.05], STEEL, round=0.003) if False else c(f"mbr{k}", [x, 0.47, 0.35], [0.3, 0.03, 0.045], STEEL, round=0.003)]
        M += [c(f"mpl{k}", [x, 0.45, 0.35], [0.4, 0.02, 0.4], DSTEEL, round=0.003)] if False else []
    # steel kerb along the back edge, bolted, with slots
    M += [c("kerb", [0, 0.69, -0.64], [4.3, 0.22, 0.2], DSTEEL, round=0.006),
          rep("kslot", [0, 0.71, -0.64], [0.3, 0.06, 0.3], DK, 4, 1.0, mode="sub", round=0),
          c("kcap", [0, 0.8, -0.64], [4.3, 0.04, 0.24], STEEL, round=0.004),
          c("kfl", [0, 0.62, -0.75], [4.3, 0.1, 0.06], TEAL, round=0.004)]
    for k in range(8):
        x = -1.75 + 0.5 * k
        M += [bolt(f"kb{k}", [x, 0.82, -0.64], [0, 1, 0], STEEL, 0.03, 0.02) if False else bolt(f"kb{k}", [x, 0.8, -0.64], [0, 1, 0], STEEL, 0.03, 0.02)]
    M += [c(f"kcl{k}", [x, 0.69, -0.54], [0.2, 0.14, 0.06], DSTEEL, round=0.004) for k, x in enumerate((-1.5, -0.5, 0.5, 1.5))]
    # front face steel edge angle and tie plates
    M += [c("fa", [0, 0.56, 0.74], [4.3, 0.07, 0.08], TEAL, round=0.004)]
    M += [c(f"tp{k}", [x, 0.3, 0.77], [0.16, 0.46, 0.04], DSTEEL, round=0.004) for k, x in enumerate((-1.5, -0.5, 0.5, 1.5))]
    M += [bolt(f"tb{k}{j}", [x, 0.14 + 0.32 * j, 0.79], [0, 0, 1], STEEL, 0.024, 0.02) for k, x in enumerate((-1.5, -0.5, 0.5, 1.5)) for j in range(2)]
    A += [rep("kst", [0, 0.72, -0.745], [0.3, 0.08, 0.012], ORG, 8, 0.5, round=0)]
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)], clip=([0, 0, 0], [4, 20, 20]))


T = {"roof_ac_cluster": ac, "roof_shack": shack, "roof_landing_pad": pad}
for name in sys.argv[1:]:
    d = RF / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(T[name](), open(d / nxt, "w"))
    print(name, nxt)
