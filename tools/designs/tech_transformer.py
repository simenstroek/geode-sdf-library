"""Cyberpunk tech props: pole transformer, antenna mast, data terminal.
python tools/designs/tech_transformer.py tech_transformer tech_antenna_mast tech_data_terminal"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT

BASE = ROOT / "cyberpunk/props/tech"
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK, CON = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214", "#c4bfb0"
PLY, YEL, RB, SAGE, DSAGE, BLUE, DBLUE, RED = "#d9bd8a", "#e2b53a", "#9a5440", "#93a88c", "#6f8569", "#86a0b6", "#566f86", "#c0392b"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [round(v, 4) for v in a], [round(v, 4) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.3)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolt(n, p, d, col=STEEL, r=0.02, h=0.025):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def stripes(tag, at, n, dx, col, h=0.9, w=0.05, deep=0.6, ang=40):
    """thin diagonal cut recesses, centred on at"""
    return [c(f"{tag}{k}", [at[0] + dx * (k - (n - 1) / 2), at[1], at[2]], [w, h, deep], col, mode="sub", round=0, rotate=[0, 0, ang]) for k in range(n)]


# ------------------------------------------------------------------ transformer
def transformer():
    C, M, P, W, A = [], [], [], [], []
    CZ = 0.58                                            # can axis z
    # concrete: plinth, pole, belts, flutes
    C += [c("plinth", [0, 0.15, 0], [0.8, 0.3, 0.8], CON, round=0.01),
          rod("pole", [0, 0.28, 0], [0, 4.9, 0], 0.2, CON),
          rod("cap", [0, 4.9, 0], [0, 4.98, 0], 0.17, CON),
          rod("belt1", [0, 0.3, 0], [0, 0.42, 0], 0.235, CON), rod("belt2", [0, 2.2, 0], [0, 2.3, 0], 0.22, CON),
          rod("belt3", [0, 4.0, 0], [0, 4.1, 0], 0.22, CON)]
    for s in (-1, 1):
        C += [c(f"fl{s}", [0.2 * s, 2.7, 0], [0.05, 3.4, 0.06], DSTEEL, mode="sub", round=0),
              c(f"dr{s}", [0.28 * s, 0.14, 0.2], [0.05, 0.1, 0.4], DSTEEL, mode="sub", round=0),
              c(f"lh{s}", [0, 0.13, 0.3 * s], [0.3, 0.07, 0.45], DK, mode="sub", round=0) if False else
              rod(f"lh{s}", [-0.42, 0.18, 0.3 * s], [0.42, 0.18, 0.3 * s], 0.035, DK, mode="sub")]
    C += [c(f"jt{k}", [0, 1.4 + 0.9 * k, -0.2], [0.34, 0.025, 0.05], DSTEEL, mode="sub", round=0) for k in range(4)]
    # steel: anchor nuts, hatch, saddle, can, ribs, radiators, lid, bushing bases, straps, conduit, steps, braces
    for sx in (-1, 1):
        for sz in (-1, 1):
            M += [rod(f"an{sx}{sz}", [0.33 * sx, 0.3, 0.33 * sz], [0.33 * sx, 0.37, 0.33 * sz], 0.045, STEEL),
                  rod(f"aw{sx}{sz}", [0.33 * sx, 0.3, 0.33 * sz], [0.33 * sx, 0.315, 0.33 * sz], 0.06, DSTEEL)]
    M += [c("sad", [0, 3.35, 0.22], [0.5, 1.0, 0.16], DSTEEL, round=0.008),
          c("sad2", [0, 3.35, -0.24], [0.5, 0.8, 0.08], DSTEEL, round=0.008)]
    M += [bolt(f"sb{k}", [x, y, 0.3], [0, 0, 1], STEEL, 0.025, 0.02) for k, (x, y) in enumerate(((-0.17, 2.95), (0.17, 2.95), (-0.17, 3.75), (0.17, 3.75)))]
    M += [rod("can", [0, 2.85, CZ], [0, 4.0, CZ], 0.38, SAGE, round=0),
          rod("lid", [0, 4.0, CZ], [0, 4.1, CZ], 0.41, DSAGE),
          rod("lidc", [0, 4.1, CZ], [0, 4.13, CZ], 0.3, STEEL)]
    M += [rod(f"rib{k}", [0, 2.97 + 0.15 * k, CZ], [0, 3.02 + 0.15 * k, CZ], 0.405, DSAGE) for k in range(7)]
    M += [rod("bandl", [0, 2.85, CZ], [0, 2.92, CZ], 0.42, DSTEEL)]
    for k in range(10):
        a = k * 36
        M.append(bolt(f"lb{k}", [0.36 * math.cos(math.radians(a)), 4.1, CZ + 0.36 * math.sin(math.radians(a))], [0, 1, 0], STEEL, 0.022, 0.03) if k else bolt("lb0", [0.36, 4.1, CZ], [0, 1, 0], STEEL, 0.022, 0.03))
    for s in (-1, 1):
        M += [c(f"rad{s}", [0.53 * s, 3.4, CZ], [0.14, 0.8, 0.46], BLUE, round=0.008),
              c(f"radt{s}", [0.53 * s, 3.83, CZ], [0.17, 0.05, 0.5], DBLUE, round=0.004),
              c(f"radb{s}", [0.53 * s, 2.97, CZ], [0.17, 0.05, 0.5], DBLUE, round=0.004),
              rod(f"pu{s}", [0.3 * s, 3.65, CZ], [0.52 * s, 3.65, CZ], 0.06, DSTEEL),
              rod(f"pl{s}", [0.3 * s, 3.1, CZ], [0.52 * s, 3.1, CZ], 0.06, DSTEEL)]
        M += [c(f"rs{s}{k}", [0.56 * s, 3.4, CZ - 0.165 + 0.11 * k], [0.14, 0.62, 0.035], DK, mode="sub", round=0) for k in range(4)]
    # bushings
    for k, x in enumerate((-0.2, 0.0, 0.2)):
        z = CZ + (0.12 if k == 1 else -0.02)
        M.append(rod(f"bf{k}", [x, 4.1, z], [x, 4.16, z], 0.09, DSTEEL))
        M.append(rod(f"bc{k}", [x, 4.16, z], [x, 4.62, z], 0.05, STEEL))
        M.append(rod(f"bt{k}", [x, 4.62, z], [x, 4.7, z], 0.065, STEEL))
        P += [rod(f"bd{k}{j}", [x, 4.2 + 0.1 * j, z], [x, 4.24 + 0.1 * j, z], 0.105, CREAM) for j in range(4)]
        P.append(rod(f"bs{k}", [x, 4.16, z], [x, 4.6, z], 0.065, CREAM))
        # cable to the cross-arm insulator
        M.append(rod(f"cb{k}", [x, 4.68, z], [(-0.95, 0.0, 0.95)[k], 4.88, 0.0], 0.05, DK))
    # cross-arm hardware and braces
    M += [c("ac1", [0, 4.62, 0.12], [0.5, 0.2, 0.05], DSTEEL, round=0.006), c("ac2", [0, 4.62, -0.12], [0.5, 0.2, 0.05], DSTEEL, round=0.006)]
    for s in (-1, 1):
        for z in (-0.1, 0.1):
            M.append(rod(f"br{s}{z}", [0.18 * s, 4.1, z], [0.95 * s, 4.56, z], 0.045, DSTEEL))
        M += [c(f"ae{s}", [1.28 * s, 4.62, 0], [0.04, 0.2, 0.2], STEEL, round=0.004),
              bolt(f"aeb{s}", [1.3 * s, 4.62, 0.06], [s, 0, 0], STEEL, 0.02, 0.02)]
    for k, x in enumerate((-0.95, 0.0, 0.95)):
        M.append(rod(f"pin{k}", [x, 4.7, 0], [x, 4.8, 0], 0.045, STEEL))
        P += [rod(f"id{k}{j}", [x, 4.78 + 0.055 * j, 0], [x, 4.8 + 0.055 * j, 0], 0.095, CREAM) for j in range(3)]
        P.append(rod(f"ic{k}", [x, 4.78, 0], [x, 4.93, 0], 0.055, CREAM))
        M.append(rod(f"it{k}", [x, 4.93, 0], [x, 4.97, 0], 0.065, STEEL))
    # rear conduit with wrap bands, steps
    M += [rod("cd", [0, 0.3, -0.27], [0, 4.5, -0.27], 0.075, DSTEEL),
          rod("cde", [0, 4.45, -0.27], [0, 4.62, -0.08], 0.075, DSTEEL)]
    M += [rod(f"cw{k}", [0, 0.6 + 0.7 * k, -0.27], [0, 0.66 + 0.7 * k, -0.27], 0.1, STEEL) for k in range(6)]
    M += [rod(f"cwb{k}", [-0.12, 0.63 + 0.7 * k, -0.2], [0.12, 0.63 + 0.7 * k, -0.2], 0.03, STEEL) if False else
          c(f"cs{k}", [0, 0.63 + 0.7 * k, -0.2], [0.3, 0.05, 0.12], STEEL, round=0.004) for k in range(6)]
    for k in range(5):
        s = 1 if k % 2 == 0 else -1
        M.append(rod(f"st{k}", [0.15 * s, 1.2 + 0.5 * k, -0.15], [0.36 * s, 1.2 + 0.5 * k, -0.15], 0.045, STEEL))
        M.append(rod(f"sb{k}x", [0.36 * s, 1.2 + 0.5 * k, -0.15], [0.4 * s, 1.2 + 0.5 * k, -0.15], 0.06, DSTEEL))
    M.append(c("tag", [0, 1.6, 0.205], [0.22, 0.3, 0.02], DSTEEL, round=0.004))
    M += [bolt(f"tgb{k}", [x, y, 0.215], [0, 0, 1], STEEL, 0.02, 0.018) for k, (x, y) in enumerate(((-0.08, 1.5), (0.08, 1.5), (-0.08, 1.7), (0.08, 1.7)))]
    # plywood cross-arm
    W += [c("arm", [0, 4.62, 0], [2.6, 0.16, 0.18], PLY, round=0.01),
          c("armc", [0, 4.545, 0], [0.5, 0.05, 0.2], RB, round=0.006)]
    W += [c(f"ag{s}{k}", [(0.6 + 0.35 * k) * s, 4.62, 0.092], [0.03, 0.14, 0.02], RB, mode="sub", round=0) for s in (-1, 1) for k in range(3)]
    # accent: hazard band on the pole, can plate, step tags
    A += [rod("hz", [0, 0.55, 0], [0, 1.05, 0], 0.213, YEL)]
    A += stripes("hs", [0, 0.8, 0], 8, 0.095, "#2a2a28", h=0.7, w=0.05, deep=0.5)
    A += [c("cp", [0, 3.45, CZ + 0.372], [0.24, 0.16, 0.03], ORG, round=0.004),
          c("cps", [0, 3.45, CZ + 0.39], [0.2, 0.028, 0.02], DK, round=0),
          rod("ci", [-0.28, 2.85, CZ + 0.22], [-0.28, 2.9, CZ + 0.22], 0.0, ORG) if False else
          c("ci", [0, 2.7, 0.0], [0.5, 0.05, 0.5], ORG, round=0.004) if False else
          c("rb", [0, 1.15, 0.209], [0.26, 0.04, 0.018], ORG, round=0)]
    A += [c(f"bk{k}", [(-0.95, 0, 0.95)[k], 4.545, 0.1], [0.12, 0.03, 0.02], ORG, round=0) for k in range(3)]
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.85, M), ("Plastic", 0.4, 0, P), ("Wood", 0.9, 0, W), ("Accent", 0.6, 0.1, A)])


# ------------------------------------------------------------------ antenna mast
def mast():
    C, M, P, A = [], [], [], []
    C += [c("foot", [0, 0.15, 0], [0.6, 0.3, 0.6], CON, round=0.01)]
    for sx in (-1, 1):
        C.append(c(f"fgr{sx}", [0.3 * sx, 0.1, 0], [0.03, 0.14, 0.3], DSTEEL, mode="sub", round=0))
    C.append(rod("fdr", [0, 0.1, -0.31], [0, 0.1, 0.31], 0.03, DK, mode="sub"))
    M += [c("plate", [0, 0.325, 0], [0.5, 0.05, 0.5], DSTEEL, round=0.006)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            M += [rod(f"an{sx}{sz}", [0.2 * sx, 0.35, 0.2 * sz], [0.2 * sx, 0.43, 0.2 * sz], 0.035, STEEL),
                  rod(f"aw{sx}{sz}", [0.2 * sx, 0.35, 0.2 * sz], [0.2 * sx, 0.37, 0.2 * sz], 0.05, DSTEEL)]
    # tube sections and collars
    secs = [(0.35, 2.1, 0.16), (2.18, 3.9, 0.13), (3.98, 5.6, 0.10)]
    for k, (y0, y1, r) in enumerate(secs):
        M.append(rod(f"sec{k}", [0, y0, 0], [0, y1, 0], r, BLUE))
    for k, (y0, y1, r) in enumerate(((2.1, 2.18, 0.195), (3.9, 3.98, 0.165), (5.6, 5.66, 0.135))):
        M += [rod(f"col{k}", [0, y0, 0], [0, y1, 0], r, STEEL)]
        M += [bolt(f"cb{k}{j}", [(r - 0.01) * math.cos(math.radians(j * 60)), y1, (r - 0.01) * math.sin(math.radians(j * 60))], [0, 1, 0], DSTEEL, 0.015, 0.012) for j in range(6)]
    M += [rod("tcap", [0, 5.66, 0], [0, 5.88, 0], 0.075, DBLUE), rod("fin", [0, 5.9, 0], [0, 6.3, 0], 0.05, STEEL),
          rod("tbs", [0, 5.88, 0], [0, 5.9, 0], 0.1, DSTEEL)]
    # base gussets
    for sx in (-1, 1):
        M.append(c(f"gx{sx}", [0.2 * sx, 0.6, 0], [0.06, 0.5, 0.22], DSTEEL, rotate=[0, 0, 12.4 * sx], round=0.004))
        M.append(c(f"gz{sx}", [0, 0.6, 0.2 * sx], [0.22, 0.5, 0.06], DSTEEL, rotate=[-12.4 * sx, 0, 0], round=0.004))
    # handhole cover on the front, strap bands
    M += [c("hh", [0, 0.72, 0.165], [0.17, 0.26, 0.022], STEEL, round=0.004)]
    M += [bolt(f"hb{k}", [x, y, 0.178], [0, 0, 1], DSTEEL, 0.017, 0.018) for k, (x, y) in enumerate(((-0.06, 0.62), (0.06, 0.62), (-0.06, 0.82), (0.06, 0.82)))]
    M += [rod("hl", [-0.07, 0.72, 0.176], [-0.07, 0.72, 0.176], 0.0, DK) if False else
          c("hlk", [0.0, 0.72, 0.18], [0.04, 0.1, 0.02], DK, round=0)]
    M += [rod(f"bd{y}", [0, y, 0], [0, y + 0.045, 0], r, STEEL) for y, r in ((1.55, 0.185), (2.0, 0.185), (2.6, 0.155), (3.3, 0.155), (4.5, 0.12), (5.2, 0.12))]
    # equipment box (rear), conduit, junction box
    M += [c("box", [0, 1.5, -0.28], [0.42, 0.56, 0.26], TEAL, round=0.01),
          c("bdr", [0, 1.5, -0.4], [0.34, 0.46, 0.02], DTEAL, round=0.004),
          c("bhd", [0.12, 1.5, -0.42], [0.04, 0.16, 0.025], STEEL, round=0.004),
          c("rf", [0, 1.8, -0.28], [0.46, 0.04, 0.3], DTEAL, round=0.006)]
    M += [c(f"bv{k}", [-0.1 + 0.1 * k, 1.34, -0.405], [0.065, 0.025, 0.03], DK, mode="sub", round=0) for k in range(3)]
    M += [c(f"bsd{s}", [0.21 * s, 1.5, -0.28], [0.03, 0.4, 0.14], DK, mode="sub", round=0) for s in (-1, 1)]
    M += [c("bs1", [0, 1.5, -0.405], [0.36, 0.008, 0.03], DK, mode="sub", round=0), c("bs2", [0, 1.5, -0.405], [0.008, 0.5, 0.03], DK, mode="sub", round=0)] if False else []
    M += [rod("cond", [0, 1.82, -0.165], [0, 3.6, -0.165], 0.05, DSTEEL),
          c("jb", [0, 3.72, -0.15], [0.22, 0.26, 0.2], DSTEEL, round=0.008),
          c("jbd", [0, 3.72, -0.255], [0.16, 0.2, 0.012], STEEL, round=0.004)]
    M += [rod(f"cs{y}", [0, y, -0.165], [0, y + 0.05, -0.165], 0.075, STEEL) for y in (2.0, 2.6, 3.2)]
    M += [bolt(f"jbb{k}", [x, y, -0.262], [0, 0, -1], STEEL, 0.016, 0.014) for k, (x, y) in enumerate(((-0.06, 3.65), (0.06, 3.65), (-0.06, 3.79), (0.06, 3.79)))]
    # dish on +z, with boom, rear ribs and mount
    M += [rod("dcl", [0, 4.82, 0], [0, 4.98, 0], 0.125, STEEL),
          c("darm", [0, 4.9, 0.28], [0.14, 0.14, 0.46], DSTEEL, round=0.006),
          c("dbp", [0, 4.9, 0.49], [0.3, 0.3, 0.05], DSTEEL, round=0.006),
          c("drh", [0, 4.9, 0.45], [0.8, 0.07, 0.07], DBLUE, round=0.004),
          c("drv", [0, 4.9, 0.45], [0.07, 0.8, 0.07], DBLUE, round=0.004),
          rod("boom", [0, 4.9, 0.6], [0, 4.9, 0.95], 0.05, STEEL),
          c("feed", [0, 4.9, 0.99], [0.15, 0.15, 0.1], DSTEEL, round=0.01)]
    M += [bolt(f"dcb{k}", [0.11 * math.cos(math.radians(k * 90 + 45)), 4.9 + 0.11 * math.sin(math.radians(k * 90 + 45)), 0.515], [0, 0, 1], STEEL, 0.016, 0.014) for k in range(4)]
    P += [rod("dish", [0, 4.9, 0.5], [0, 4.9, 0.73], 0.5, CREAM, round=0.01),
          c("dsph", [0, 4.9, 1.9], [2.6, 2.6, 2.6], DK, mode="sub", round=0) if False else
          {"name": "dsph", "brush": "sphere", "at": [0, 4.9, 1.9], "size": [2.6, 2.6, 2.6], "color": "#c9c2a8", "mode": "sub", "round": 0},
          c("dfd", [0, 4.9, 0.6], [0.2, 0.2, 0.03], DSTEEL, round=0.004) if False else
          c("dsl", [0, 4.9, 0.73], [0.04, 1.02, 0.03], DK, mode="sub", round=0) if False else
          c("dsx", [0.43, 4.9, 0.72], [0.06, 0.12, 0.04], DK, mode="sub", round=0)]
    # panel antennas: -x, +x, -z
    for k, (a, nm) in enumerate(((180, "pl"), (0, "pr"), (90, "pb"))):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def pt(r, y, t=0.0):
            return [r * ca - t * sa, y, -(r * sa + t * ca)] if False else [r * ca, y, r * sa * -1 if False else (r * sa)]
        dirx, dirz = ca, (-sa if a != 90 else -1)
        if a == 90:
            dirx, dirz = 0, -1
        px, pz = 0.4 * dirx, 0.4 * dirz
        sizes = [0.1, 1.0, 0.26] if dirx else [0.26, 1.0, 0.1]
        P.append(c(nm, [px, 5.05, pz], sizes, CREAM, round=0.012))
        P.append(c(nm + "r", [px + 0.052 * dirx, 5.05, pz + 0.052 * dirz], [0.012, 0.8, 0.14] if dirx else [0.14, 0.8, 0.012], DK, mode="sub", round=0))
        M.append(c(nm + "t", [px, 5.56, pz], [0.12, 0.06, 0.28] if dirx else [0.28, 0.06, 0.12], DSTEEL, round=0.004))
        M.append(c(nm + "b", [px, 4.54, pz], [0.12, 0.06, 0.28] if dirx else [0.28, 0.06, 0.12], DSTEEL, round=0.004))
        for y in (4.68, 5.42):
            M.append(c(f"{nm}a{y}", [0.2 * dirx, y, 0.2 * dirz], [0.32, 0.09, 0.09] if dirx else [0.09, 0.09, 0.32], DSTEEL, round=0.004))
        M.append(c(nm + "ra", [0.395 * dirx, 5.05, 0.395 * dirz], [0.02, 0.7, 0.2] if dirx else [0.2, 0.7, 0.02], DSTEEL, round=0.004) if False else
                 c(nm + "rl", [px - 0.056 * dirx, 5.05, pz - 0.056 * dirz], [0.03, 0.6, 0.12] if dirx else [0.12, 0.6, 0.03], DSTEEL, round=0.004))
    # accent: hazard band, guy-lug ears, beacon, box lock, dish tag
    A += [rod("hz", [0, 0.95, 0], [0, 1.4, 0], 0.168, YEL)]
    A += stripes("hs", [0, 1.18, 0], 7, 0.08, "#2a2a28", h=0.65, w=0.04, deep=0.5)
    for y, r in ((3.0, 0.13), (4.45, 0.10)):
        for j, phi in enumerate((90, 210, 330)):
            ph = math.radians(phi)
            e = r + 0.1
            A.append(c(f"ear{int(y*10)}{j}", [e * math.cos(ph), y, e * math.sin(ph)], [0.24, 0.05, 0.14], ORG, rotate=[0, -phi, 0], round=0.006))
            hp = r + 0.17
            A.append(rod(f"hole{int(y*10)}{j}", [hp * math.cos(ph), y - 0.04, hp * math.sin(ph)], [hp * math.cos(ph), y + 0.04, hp * math.sin(ph)], 0.03, DK, mode="sub"))
    A += [rod("bcn", [0, 5.9, 0], [0, 6.0, 0], 0.075, RED, round=0.01) if False else rod("bcn", [0, 5.9, 0], [0, 6.02, 0], 0.075, RED),
          c("lck", [-0.12, 1.5, -0.425], [0.05, 0.05, 0.02], ORG, round=0)]
    A += [c("dtg", [0.0, 4.9, 0.455], [0.2, 0.05, 0.02], ORG, round=0)]
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.85, M), ("Plastic", 0.4, 0, P), ("Accent", 0.6, 0.1, A)])


# ------------------------------------------------------------------ data terminal
TILT = -14.0


def tp(local, ctr=(0, 1.15, -0.05), a=TILT):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    x, y, z = local
    return [round(ctr[0] + x, 4), round(ctr[1] + y * ca - z * sa, 4), round(ctr[2] + y * sa + z * ca, 4)]


def tc(n, local, size, col, **k):
    return c(n, tp(local), size, col, rotate=[-TILT, 0, 0], **k)


def terminal():
    M, P, G, A = [], [], [], []
    # base plate, pedestal, bolts
    M += [c("plate", [0, 0.025, 0], [0.7, 0.05, 0.6], DSTEEL, round=0.006),
          c("ped", [0, 0.1, -0.02], [0.56, 0.1, 0.5], STEEL, round=0.006)]
    M += [bolt(f"bb{k}", [0.3 * sx, 0.05, 0.25 * sz], [0, 1, 0], STEEL, 0.028, 0.03) for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    M += [c(f"bs{k}", [0, 0.1, 0.0 + 0.0], [0.2, 0.03, 0.02], DK, mode="sub", round=0) if False else
          c(f"pg{s}", [0.28 * s, 0.1, 0.25], [0.03, 0.05, 0.3], DK, mode="sub", round=0) for k, s in enumerate((-1, 1))]
    # teal cabinet
    M += [c("cab", [0, 0.51, -0.02], [0.62, 0.72, 0.5], TEAL, round=0.012),
          c("cabt", [0, 0.885, -0.02], [0.66, 0.04, 0.52], DTEAL, round=0.008)]
    for s in (-1, 1):
        M += [c(f"vs{s}{k}", [0.31 * s, 0.5, -0.12 + 0.06 * k * 1.0], [0.05, 0.34, 0.025], DK, mode="sub", round=0) for k in range(5)]
        M += [c(f"sp{s}", [0.325 * s, 0.3, 0.1], [0.012, 0.1, 0.14], DTEAL, round=0.002)]
    # front: tray recess with flap, speaker grille, label plate
    M += [c("trs", [0, 0.47, 0.215], [0.3, 0.16, 0.05], DK, mode="sub", round=0),
          c("flap", [0, 0.47, 0.2], [0.26, 0.12, 0.015], STEEL, round=0.003),
          c("flp", [0, 0.47, 0.215], [0.18, 0.012, 0.02], DK, mode="sub", round=0)] if False else \
        [c("trs", [0, 0.47, 0.215], [0.3, 0.16, 0.05], DK, mode="sub", round=0),
         c("flap", [0, 0.47, 0.2], [0.26, 0.12, 0.015], STEEL, round=0.003),
         c("flp", [0, 0.47, 0.213], [0.18, 0.014, 0.02], DK, mode="sub", round=0)]
    M += [c(f"gr{k}", [0.0, 0.7 + 0.04 * k, 0.215], [0.26, 0.016, 0.05], DK, mode="sub", round=0) for k in range(3)]
    M += [c("lab", [0.2, 0.28, 0.236], [0.16, 0.1, 0.012], DSTEEL, round=0.003)]
    M += [bolt(f"lb{k}", [0.2 + dx, 0.28 + dy, 0.242], [0, 0, 1], STEEL, 0.014, 0.012) for k, (dx, dy) in enumerate(((-0.06, -0.035), (0.06, -0.035), (-0.06, 0.035), (0.06, 0.035)))]
    # rear: service door seams, lock, vent, handle, conduit
    for k, (x, y, sx, sy) in enumerate(((-0.2, 0.5, 0.012, 0.6), (0.2, 0.5, 0.012, 0.6), (0, 0.8, 0.4, 0.012), (0, 0.2, 0.4, 0.012))):
        M.append(c(f"seam{k}", [x, y, -0.27], [sx, sy, 0.03], DK, mode="sub", round=0))
    M += [c(f"rv{k}", [-0.08, 0.62 + 0.05 * k, -0.27], [0.2, 0.02, 0.03], DK, mode="sub", round=0) for k in range(3)]
    M += [rod("lock", [0.12, 0.5, -0.27], [0.12, 0.5, -0.3], 0.03, STEEL), c("hnd", [0.12, 0.43, -0.29], [0.03, 0.12, 0.03], DSTEEL, round=0.004),
          c("lks", [0.12, 0.5, -0.3], [0.005, 0.04, 0.02], DK, mode="sub", round=0)]
    M += [rod("cond", [0.22, 0.12, -0.29], [0.22, 1.0, -0.29], 0.05, DSTEEL),
          rod("conde", [0.22, 1.0, -0.29], [0.22, 1.0, -0.15], 0.05, DSTEEL),
          rod("condb", [0.22, 0.1, -0.29], [0.22, 0.16, -0.29], 0.07, STEEL)]
    M += [rod(f"cc{y}", [0.22, y, -0.29], [0.22, y + 0.04, -0.29], 0.072, STEEL) for y in (0.35, 0.65, 0.88)]
    # screen housing (cream), hood and cheeks in painted metal
    P += [tc("hous", [0, 0, 0], [0.64, 0.58, 0.30], CREAM, round=0.012),
          tc("hrim", [0, 0, -0.2], [0.58, 0.5, 0.04], DSTEEL if False else CREAM, round=0.006)]
    P += [tc("scr", [0, 0.02, 0.15], [0.46, 0.36, 0.1], DK, mode="sub", round=0)]
    P += [tc(f"sl{s}{k}", [0.32 * s, -0.15 + 0.075 * k, -0.02], [0.05, 0.03, 0.17], DK, mode="sub", round=0) for s in (-1, 1) for k in range(5)]
    P += [tc(f"gl{k}", [0, 0.1 - 0.08 * k, -0.2], [0.34, 0.025, 0.05], DK, mode="sub", round=0) for k in range(4)]
    P += [tc("hseam", [0, -0.1, 0.0], [0.7, 0.012, 0.012], DK, mode="sub", round=0) if False else
          tc("hs2", [0, 0.28, 0.0], [0.5, 0.012, 0.012], DK, mode="sub", round=0) if False else
          tc("cam", [0, 0.265, 0.15], [0.07, 0.05, 0.05], DK, mode="sub", round=0)]
    G += [tc("glass", [0, 0.02, 0.115], [0.44, 0.34, 0.016], "#223a46", round=0.002)]
    M += [tc("hood", [0, 0.3, 0.155], [0.7, 0.05, 0.22], DTEAL, round=0.006)]
    M += [tc(f"chk{s}", [0.335 * s, 0.03, 0.12], [0.04, 0.5, 0.2], DTEAL, round=0.006) for s in (-1, 1)]
    M += [tc("bez", [0, -0.225, 0.15], [0.5, 0.045, 0.03], DSTEEL, round=0.004)]
    M += [tc(f"hbt{k}", [-0.2 + 0.4 * k, 0.325, 0.2], [0.0, 0.0, 0.0], DSTEEL) if False else
          bolt(f"hbt{k}", tp([-0.28 + 0.56 * k, 0.325, 0.2]), [0, 1, 0], STEEL, 0.02, 0.02) for k in range(2)]
    # keyboard ledge with keypad well, card slot, nfc pad
    P += [c("ledge", [0, 0.91, 0.09], [0.66, 0.08, 0.38], CREAM, round=0.008),
          c("well", [0.14, 0.95, 0.11], [0.26, 0.04, 0.22], DSTEEL, mode="sub", round=0),
          rod("nfc", [-0.2, 0.935, 0.1], [-0.2, 0.96, 0.1], 0.055, ORG, mode="sub"),
          c("cslot", [-0.2, 0.91, 0.25], [0.1, 0.014, 0.1], DK, mode="sub", round=0)]
    P += [c(f"ld{s}", [0.33 * s, 0.91, 0.1], [0.02, 0.04, 0.2], DK, mode="sub", round=0) for s in (-1, 1)] if False else []
    keys = [c(f"k{r}{q}", [0.14 - 0.07 + 0.07 * q, 0.945, 0.11 - 0.075 + 0.05 * r], [0.05, 0.04, 0.036], "#d8d4c4", round=0.004) for r in range(4) for q in range(3) if (r, q) != (3, 2)]
    M += keys
    A += [c("cbz", [-0.2, 0.91, 0.283], [0.18, 0.07, 0.012], ORG, round=0.002),
          c("cbs", [-0.2, 0.91, 0.285], [0.1, 0.014, 0.05], DK, mode="sub", round=0),
          c("ent", [0.21, 0.945, 0.185], [0.05, 0.04, 0.036], ORG, round=0.004)]
    A += [c("kick", [0, 0.2, 0.238], [0.6, 0.12, 0.012], YEL, round=0)] + \
        stripes("ks", [0, 0.2, 0.238], 9, 0.07, "#2a2a28", h=0.2, w=0.035, deep=0.06, ang=40)
    A += [c("ledgm", [0.0, 0.95, -0.095], [0.5, 0.006, 0.01], ORG, round=0) if False else c("hmk", [0.2, 1.0, 0.0], [0.0, 0.0, 0.0], ORG) if False else
          c("rbd", [0, 0.2, -0.272], [0.5, 0.1, 0.012], YEL, round=0)]
    A += stripes("rs", [0, 0.2, -0.272], 8, 0.07, "#2a2a28", h=0.2, w=0.035, deep=0.06, ang=40)
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.4, 0, P), ("Glass", 0.1, 0, G), ("Accent", 0.6, 0.1, A)])


T = {"tech_transformer": transformer, "tech_antenna_mast": mast, "tech_data_terminal": terminal}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
