"""Cyberpunk furniture: clinic chair, workshop bench, slab street bench.
python tools/designs/furn_clinic_chair.py furn_clinic_chair furn_chop_bench furn_bench_street"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, PLY2, MINT, SAND, CONC, CONC2 = "#d9bd8a", "#c4a572", "#9fd1c9", "#e9d9a6", "#cfcabc", "#bdb8a9"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def grp(n, at, children, **k):
    return {"name": n, "at": [R(v) for v in at], "blend": 0, "children": children, **k}


def hollow(n, at, so, si, col, dy=0.0, **k):
    """open-top box: outer minus inner (inner raised by dy so the floor stays)"""
    return grp(n, [0, 0, 0], [c(n + "o", at, so, col, blend=0, **k),
                              c(n + "i", [at[0], at[1] + dy, at[2]], si, col, mode="sub", round=0, blend=0)])


def stripes(M, A, nm, x0, x1, y, face, nrm, h, pitch=0.1, depth=0.04):
    """slanted hazard dashes cut into a face whose normal is nrm = +1/-1 along z, orange fill inside"""
    n = int(round((x1 - x0) / pitch))
    for k in range(n):
        x = x0 + pitch / 2 + pitch * k
        M.append(c(f"{nm}c{k}", [x, y, face], [0.05, h * 0.85, depth], DK, mode="sub", rotate=[0, 0, 45], round=0))
        A.append(c(f"{nm}a{k}", [x, y, face - nrm * 0.011], [0.04, h * 0.7, 0.02], ORG, rotate=[0, 0, 45], round=0))


def boltx(n, p, s, r=0.02, h=0.02, col=STEEL):
    """bolt head on a face with outward direction s along x"""
    return rod(n, p, [p[0] + s * h, p[1], p[2]], r, col)


def boltz(n, p, s, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[0], p[1], p[2] + s * h], r, col)


# ================================================================ clinic chair
def chair():
    M, P, A = [], [], []
    # base plate, collar, teal column, ram
    M.append(c("base", [0, 0.035, 0.05], [0.76, 0.07, 0.9], DSTEEL, round=0.012))
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(rod(f"bh{sx}{sz}", [0.3 * sx, 0.075, 0.05 + 0.36 * sz], [0.3 * sx, 0.04, 0.05 + 0.36 * sz], 0.03, DK, mode="sub"))
            M.append(rod(f"bb{sx}{sz}", [0.3 * sx, 0.04, 0.05 + 0.36 * sz], [0.3 * sx, 0.075, 0.05 + 0.36 * sz], 0.02, STEEL))
    stripes(M, A, "hf", -0.3, 0.3, 0.07, 0.5, 1, 0.0, 0.1) if False else None
    for k in range(6):                                                   # hazard recess along the front lip of the plate top
        x = -0.25 + 0.1 * k
        M.append(c(f"hp{k}", [x, 0.07, 0.43], [0.05, 0.03, 0.1], DK, mode="sub", rotate=[0, 45, 0], round=0))
        A.append(c(f"hpa{k}", [x, 0.0625, 0.43], [0.04, 0.02, 0.08], ORG, rotate=[0, 45, 0], round=0))
    M += [rod("collar", [0, 0.07, 0.05], [0, 0.13, 0.05], 0.2, STEEL, round=0),
          rod("col", [0, 0.13, 0.05], [0, 0.27, 0.05], 0.15, TEAL),
          rod("ram", [0, 0.27, 0.05], [0, 0.35, 0.05], 0.1, STEEL)]
    M.append({"name": "ring", "at": [0, 0, 0], "mode": "sub", "blend": 0, "children": [
        rod("ringo", [0, 0.17, 0.05], [0, 0.2, 0.05], 0.2, DK), rod("ringi", [0, 0.1, 0.05], [0, 0.3, 0.05], 0.14, DK, mode="sub")]})
    M.append(rod("ringp", [0, 0.17, 0.05], [0, 0.2, 0.05], 0.14, DSTEEL))   # recessed band
    # cradle, side walls with windows, arms
    M.append(c("cradle", [0, 0.38, 0.03], [0.74, 0.08, 0.76], DSTEEL, round=0.01))
    for k in range(3):
        M.append(c(f"cs{k}", [0, 0.38, -0.2 + 0.2 * k], [0.3, 0.1, 0.07], DK, mode="sub", round=0))   # slots through the cradle
    for sx in (-1, 1):
        x = 0.34 * sx
        M.append(c(f"wall{sx}", [x, 0.48, -0.05], [0.08, 0.28, 0.74], TEAL, round=0.01))
        M.append(c(f"win{sx}", [x, 0.5, 0.0], [0.2, 0.12, 0.34], DK, mode="sub", round=0))
        M.append(c(f"win2{sx}", [x, 0.5, -0.24], [0.2, 0.1, 0.1], DK, mode="sub", round=0))
        M.append(c(f"armc{sx}", [x, 0.635, 0.02], [0.14, 0.05, 0.6], STEEL, round=0.01))
        P.append(c(f"armp{sx}", [x, 0.675, 0.04], [0.12, 0.04, 0.46], MINT, round=0.014))
        for z in (-0.2, 0.28):
            M.append(boltx(f"wb{sx}{z}", [x + 0.04 * sx, 0.56, z], sx, 0.022, 0.02))
            M.append(boltx(f"wc{sx}{z}", [x + 0.04 * sx, 0.42, z], sx, 0.022, 0.02))
        for k in range(4):                                               # vent slots on the wall's outside, plus hazard dashes
            M.append(c(f"wv{sx}{k}", [x + 0.036 * sx, 0.42, 0.2 - 0.0 * k - 0.07 * k], [0.03, 0.04, 0.04], DK, mode="sub", round=0)) if False else None
    for sx in (-1, 1):
        x = 0.34 * sx
        for k in range(5):
            z = -0.28 + 0.1 * k
            M.append(c(f"wd{sx}{k}", [x + 0.035 * sx, 0.395, z], [0.03, 0.05, 0.05], DK, mode="sub", rotate=[45, 0, 0], round=0))
            A.append(c(f"wda{sx}{k}", [x + 0.027 * sx, 0.395, z], [0.02, 0.04, 0.04], ORG, rotate=[45, 0, 0], round=0))
    # seat pad
    P.append(c("seat", [0, 0.47, 0.03], [0.56, 0.1, 0.64], CREAM, round=0.02))
    for sx in (-1, 1):
        P.append(c(f"bol{sx}", [0.255 * sx, 0.535, 0.03], [0.06, 0.04, 0.6], MINT, round=0.012))
    for k in (-1, 1):
        P.append(c(f"sg{k}", [0.09 * k, 0.52, 0.03], [0.02, 0.02, 0.5], DK, mode="sub", round=0))
    P.append(c("sgf", [0, 0.52, 0.34], [0.5, 0.025, 0.02], DK, mode="sub", round=0))
    # backrest group, tipped 30 degrees about the pivot
    B, BP, BA = [], [], []
    B += [rod("hinge", [-0.32, 0, 0], [0.32, 0, 0], 0.065, STEEL),
          c("bp", [0, -0.005, -0.36], [0.62, 0.05, 0.66], TEAL, round=0.01)]
    for sx in (-1, 1):
        B.append(c(f"rib{sx}", [0.2 * sx, -0.08, -0.36], [0.1, 0.1, 0.62], DSTEEL, round=0.008))
        B.append(c(f"ribw{sx}", [0.2 * sx, -0.08, -0.4], [0.14, 0.05, 0.3], DK, mode="sub", round=0))
        B.append(c(f"ribw2{sx}", [0.2 * sx, -0.08, -0.62], [0.14, 0.05, 0.1], DK, mode="sub", round=0))
    for k in range(5):
        B.append(c(f"vent{k}", [0, -0.03, -0.16 - 0.09 * k], [0.18, 0.07, 0.04], DK, mode="sub", round=0))
    B.append(c("plate", [0, -0.03, -0.62], [0.18, 0.07, 0.06], DK, mode="sub", round=0))
    for k in range(6):
        x = -0.25 + 0.1 * k
        B.append(c(f"bhz{k}", [x, -0.03, -0.72], [0.05, 0.06, 0.07], DK, mode="sub", rotate=[0, 0, 0], round=0))
    BP.append(c("bpad", [0, 0.065, -0.34], [0.54, 0.1, 0.62], CREAM, round=0.02))
    for k in range(3):
        BP.append(c(f"bg{k}", [0, 0.115, -0.16 - 0.15 * k], [0.5, 0.025, 0.02], DK, mode="sub", round=0))
    for sx in (-1, 1):
        BP.append(c(f"bw{sx}", [0.255 * sx, 0.115, -0.34], [0.06, 0.04, 0.58], MINT, round=0.012))
    B.append(c("hb", [0, 0.06, -0.72], [0.3, 0.1, 0.14], STEEL, round=0.01))
    B.append(c("hbs", [0, 0.06, -0.72], [0.1, 0.12, 0.05], DK, mode="sub", round=0))
    BP.append(c("head", [0, 0.14, -0.74], [0.38, 0.12, 0.24], CREAM, round=0.025))
    BP.append(c("headg", [0, 0.2, -0.74], [0.34, 0.025, 0.02], DK, mode="sub", round=0))
    BA.append(c("bstripe", [0.0, -0.032, -0.69], [0.5, 0.01, 0.04], ORG, round=0))
    M.append(grp("back", [0, 0.5, -0.3], B, rotate=[30, 0, 0]))
    P.append(grp("backp", [0, 0.5, -0.3], BP, rotate=[30, 0, 0]))
    A.append(grp("backa", [0, 0.5, -0.3], BA, rotate=[30, 0, 0]))
    # leg rest group
    L, LP, LA = [], [], []
    for sx in (-1, 1):
        L.append(c(f"la{sx}", [0.2 * sx, 0, 0.19], [0.1, 0.09, 0.38], TEAL, round=0.01))
        L.append(c(f"law{sx}", [0.2 * sx, 0, 0.2], [0.14, 0.04, 0.16], DK, mode="sub", round=0))
        L.append(boltx(f"lab{sx}", [0.25 * sx, 0, 0.1], sx, 0.022, 0.02))
    L.append(rod("lh", [-0.3, 0, 0], [0.3, 0, 0], 0.055, STEEL))
    L.append(c("fp", [0, -0.01, 0.44], [0.5, 0.05, 0.28], DSTEEL, round=0.01))
    for k in range(4):
        L.append(c(f"fv{k}", [-0.15 + 0.1 * k, -0.01, 0.44], [0.05, 0.07, 0.1], DK, mode="sub", round=0))
    LP.append(c("fpad", [0, 0.04, 0.44], [0.44, 0.06, 0.26], CREAM, round=0.02))
    LP.append(c("fpg", [0, 0.075, 0.44], [0.4, 0.02, 0.025], DK, mode="sub", round=0))
    for k in range(5):
        x = -0.2 + 0.1 * k
        L.append(c(f"hz{k}", [x, 0.005, 0.585], [0.05, 0.08, 0.04], DK, mode="sub", rotate=[0, 0, 45], round=0))
        LA.append(c(f"hza{k}", [x, 0.005, 0.577], [0.04, 0.07, 0.02], ORG, rotate=[0, 0, 45], round=0))
    M.append(grp("leg", [0, 0.4, 0.34], L, rotate=[15, 0, 0]))
    P.append(grp("legp", [0, 0.4, 0.34], LP, rotate=[15, 0, 0]))
    A.append(grp("lega", [0, 0.4, 0.34], LA, rotate=[15, 0, 0]))
    M.append(rod("act", [0, 0.33, 0.28], [0, 0.24, 0.55], 0.04, STEEL))
    # instrument arm stub: pillar on the right wall, joint disc, hollow tube
    M += [c("ip", [0.415, 0.6, -0.12], [0.08, 0.6, 0.14], TEAL, round=0.01),
          c("ipw", [0.415, 0.62, -0.12], [0.1, 0.3, 0.06], DK, mode="sub", round=0),
          rod("ijd", [0.375, 0.93, -0.12], [0.455, 0.93, -0.12], 0.075, STEEL),
          rod("ijd2", [0.455, 0.93, -0.12], [0.485, 0.93, -0.12], 0.04, DSTEEL),
          c("itube", [0.415, 0.93, 0.08], [0.1, 0.1, 0.34], STEEL, round=0.01),
          c("itubeh", [0.415, 0.93, 0.28], [0.06, 0.06, 0.1], DK, mode="sub", round=0)]
    A.append(c("ia", [0.415, 0.93, 0.2], [0.104, 0.104, 0.03], ORG, round=0))
    for dz in (-0.04, 0.04):
        M.append(boltz(f"ib{dz}", [0.415, 0.45 + 0.0, -0.12 + dz * 0], 1, 0.0, 0.0)) if False else None
    M += [boltx("ibx1", [0.455, 0.5, -0.12], 1, 0.025, 0.02), boltx("ibx2", [0.455, 0.7, -0.12], 1, 0.025, 0.02)]
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# ================================================================ workshop bench
def bench():
    M, W, P, A = [], [], [], []
    # top slab with drain groove, hold-fast holes, drain hole
    M.append(c("top", [0, 0.76, 0], [2.0, 0.08, 0.8], STEEL, round=0.006))
    M.append(c("groove", [0, 0.8, 0.28], [1.84, 0.04, 0.06], DK, mode="sub", round=0))
    M.append(rod("drain", [0.88, 0.7, 0.28], [0.88, 0.82, 0.28], 0.032, DK, mode="sub"))
    for i in range(5):
        M.append(rod(f"hf{i}", [-0.6 + 0.3 * i, 0.74, 0.04], [-0.6 + 0.3 * i, 0.82, 0.04], 0.02, DK, mode="sub"))
    for sx in (-1, 1):
        M.append(c(f"ts{sx}", [0.93 * sx, 0.8, -0.1], [0.12, 0.05, 0.3], DK, mode="sub", round=0))  # inset slots at the ends
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(rod(f"tb{sx}{sz}", [0.9 * sx, 0.8, 0.34 * sz], [0.9 * sx, 0.815, 0.34 * sz], 0.028, STEEL))
    # aprons (teal) with hazard dashes cut as recesses
    M.append(c("apf", [0, 0.665, 0.345], [1.9, 0.11, 0.09], TEAL, round=0.008))
    M.append(c("apr", [0, 0.665, -0.345], [1.9, 0.11, 0.09], TEAL, round=0.008))
    stripes(M, A, "hzf", -0.1, 0.8, 0.665, 0.39, 1, 0.11)
    stripes(M, A, "hzr", -0.8, 0.8, 0.665, -0.39, -1, 0.11)
    # legs (teal) with foot plates, recessed panels, end stretchers
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 0.9 * sx, 0.315 * sz
            M.append(c(f"leg{sx}{sz}", [x, 0.31, z], [0.14, 0.62, 0.15], TEAL, round=0.008))
            M.append(c(f"lp{sx}{sz}", [x, 0.31, z + 0.0], [0.06, 0.4, 0.17], DTEAL, mode="sub", round=0, ) ) if False else None
            M.append(c(f"lpk{sx}{sz}", [x, 0.33, z + 0.075 * sz], [0.08, 0.34, 0.02], DK, mode="sub", round=0))
            M.append(c(f"foot{sx}{sz}", [x, 0.015, z], [0.22, 0.03, 0.23], DSTEEL, round=0.006))
            for bx in (-1, 1):
                M.append(rod(f"fb{sx}{sz}{bx}", [x + 0.07 * bx, 0.03, z + 0.07], [x + 0.07 * bx, 0.045, z + 0.07], 0.018, STEEL))
            M.append(c(f"gus{sx}{sz}", [x, 0.57, z - 0.0], [0.15, 0.1, 0.1], STEEL, round=0.004, rotate=[0, 0, 0]) ) if False else None
    for sx in (-1, 1):
        M.append(c(f"es{sx}", [0.9 * sx, 0.17, 0], [0.12, 0.1, 0.5], STEEL, round=0.006))
        M.append(c(f"esw{sx}", [0.9 * sx, 0.17, 0], [0.16, 0.05, 0.3], DK, mode="sub", round=0))
        M.append(c(f"ea{sx}", [0.9 * sx, 0.575, 0], [0.12, 0.09, 0.54], STEEL, round=0.006))
        M.append(c(f"eaw{sx}", [0.9 * sx, 0.575, 0], [0.16, 0.04, 0.3], DK, mode="sub", round=0))
        for sz in (-1, 1):
            M.append(boltx(f"eb{sx}{sz}", [0.96 * sx, 0.575, 0.2 * sz], sx, 0.02, 0.018))
    M.append(c("rear_st", [0, 0.17, -0.315], [1.7, 0.1, 0.08], STEEL, round=0.006))
    M.append(c("rear_sw", [0.5, 0.17, -0.315], [0.5, 0.05, 0.12], DK, mode="sub", round=0))
    M.append(c("rear_sw2", [-0.1, 0.17, -0.315], [0.5, 0.05, 0.12], DK, mode="sub", round=0))
    # lower shelf plywood with slots, mint crate on it
    W.append(c("shelf", [0.0, 0.22, 0.0], [1.76, 0.04, 0.68], PLY, round=0.006))
    for k in range(4):
        W.append(c(f"ss{k}", [0.1 + 0.35 * k, 0.22, 0.2], [0.18, 0.06, 0.04], DK, mode="sub", round=0))
    # drawer carcass, left
    W.append(c("carc", [-0.5, 0.43, 0.0], [0.64, 0.38, 0.66], PLY2, round=0.006))
    W.append(c("cav1", [-0.5, 0.34, 0.1], [0.54, 0.14, 0.62], DK, mode="sub", round=0))
    W.append(c("cav2", [-0.5, 0.52, 0.1], [0.54, 0.14, 0.62], DK, mode="sub", round=0))
    W.append(c("dr2", [-0.5, 0.52, 0.1], [0.5, 0.12, 0.5], PLY, round=0.006))        # closed drawer, front 3 cm proud
    W.append(c("dr2h", [-0.5, 0.52, 0.355], [0.22, 0.03, 0.05], DK, mode="sub", round=0))
    W.append(c("dr2t", [-0.7, 0.52, 0.35], [0.1, 0.07, 0.05], DK, mode="sub", round=0))
    for sx in (-1, 1):
        W.append(boltz(f"dr2b{sx}", [-0.5 + 0.21 * sx, 0.54, 0.36], 1, 0.015, 0.012))
    for k in range(5):                                                               # plank grooves on the carcass end and back
        W.append(c(f"cg{k}", [-0.82, 0.3 + 0.07 * k, 0.0], [0.03, 0.02, 0.62], DK, mode="sub", round=0))
        W.append(c(f"cgb{k}", [-0.5, 0.3 + 0.07 * k, -0.325], [0.6, 0.02, 0.03], DK, mode="sub", round=0))
    W.append(c("cvent", [-0.5, 0.43, -0.33], [0.3, 0.16, 0.05], DK, mode="sub", round=0))
    W.append(c("cvent2", [-0.82, 0.43, 0.0], [0.05, 0.16, 0.3], DK, mode="sub", round=0))
    # pulled-out crate (mint plastic) in the lower drawer
    P.append(hollow("crate", [-0.5, 0.34, 0.26], [0.5, 0.12, 0.46], [0.44, 0.12, 0.4], MINT, dy=0.02, round=0.012))
    P.append(c("crh", [-0.5, 0.365, 0.495], [0.2, 0.04, 0.06], DK, mode="sub", round=0))
    P.append(c("crl", [-0.5, 0.32, 0.5], [0.24, 0.06, 0.03], CREAM, round=0.004))
    A.append(c("crt", [-0.5, 0.32, 0.5195], [0.14, 0.02, 0.01], ORG, round=0))
    P.append(hollow("crate2", [0.35, 0.29, 0.0], [0.5, 0.14, 0.4], [0.44, 0.14, 0.34], SAND, dy=0.03, round=0.012))
    P.append(c("cr2h", [0.35, 0.33, 0.2], [0.2, 0.04, 0.05], DK, mode="sub", round=0))
    P.append(c("cr2h2", [0.35, 0.33, -0.2], [0.2, 0.04, 0.05], DK, mode="sub", round=0))
    # vise block on the right front corner
    M += [c("vise", [0.7, 0.88, 0.2], [0.2, 0.16, 0.26], DSTEEL, round=0.008),
          c("visej", [0.7, 0.9, 0.2], [0.08, 0.04, 0.3], DK, mode="sub", round=0),
          rod("viseb", [0.7, 0.88, 0.2], [0.9, 0.88, 0.2], 0.03, STEEL), c("vises", [0.76, 0.88, 0.3], [0.03, 0.12, 0.08], DK, mode="sub", round=0)]
    # back: posts, pegboard with holes, rail, rear battens, tool blocks
    for sx in (-1, 1):
        M.append(c(f"post{sx}", [0.93 * sx, 1.04, -0.34], [0.1, 0.5, 0.12], TEAL, round=0.008))
        M.append(c(f"postw{sx}", [0.93 * sx, 1.04, -0.34], [0.14, 0.2, 0.05], DK, mode="sub", round=0))
        M.append(c(f"posttop{sx}", [0.93 * sx, 1.3, -0.34], [0.12, 0.04, 0.14], STEEL, round=0.006))
    W.append(c("peg", [0, 1.03, -0.37], [1.78, 0.43, 0.03], PLY, round=0.004))
    for i in range(16):
        for j in range(4):
            W.append(rod(f"ph{i}_{j}", [-0.75 + 0.1 * i, 0.87 + 0.09 * j, -0.395], [-0.75 + 0.1 * i, 0.87 + 0.09 * j, -0.345], 0.016, DK, mode="sub"))
    M.append(c("rail", [0, 1.29, -0.34], [1.8, 0.1, 0.12], STEEL, round=0.008))
    stripes(M, A, "hzt", -0.8, 0.8, 1.29, -0.4, -1, 0.1)
    for k, x in enumerate((-0.55, 0.0, 0.55)):
        M.append(c(f"bat{k}", [x, 1.03, -0.395], [0.16, 0.38, 0.02], DSTEEL, round=0.004))
        M.append(c(f"batw{k}", [x, 1.03, -0.395], [0.06, 0.2, 0.04], DK, mode="sub", round=0))
        for dy in (-0.15, 0.15):
            M.append(boltz(f"batb{k}{dy}", [x, 1.03 + dy, -0.405], -1, 0.02, 0.015))
    # tool holders on the pegboard front
    P.append(c("scr", [-0.55, 0.91, -0.31], [0.4, 0.1, 0.08], CREAM, round=0.008))
    for k in range(5):
        P.append(rod(f"scrh{k}", [-0.7 + 0.075 * k, 0.88, -0.31], [-0.7 + 0.075 * k, 0.97, -0.31], 0.016 + 0.002 * k, DK, mode="sub"))
    M.append(c("wr", [0.0, 1.0, -0.31], [0.6, 0.12, 0.08], DSTEEL, round=0.006))
    for k in range(6):
        M.append(c(f"wrn{k}", [-0.24 + 0.095 * k, 1.03, -0.29], [0.02 + 0.006 * k, 0.1, 0.1], DK, mode="sub", round=0))
    A.append(c("wrl", [0.0, 0.96, -0.2695], [0.5, 0.025, 0.01], ORG, round=0))
    P.append(hollow("bin", [0.58, 1.05, -0.3], [0.3, 0.2, 0.12], [0.26, 0.2, 0.08], MINT, dy=0.03, round=0.01))
    P.append(c("pstrip", [0.45, 0.855, -0.325], [0.5, 0.07, 0.06], CREAM, round=0.006))
    for k in range(4):
        P.append(c(f"sock{k}", [0.3 + 0.13 * k, 0.855, -0.29], [0.06, 0.035, 0.03], DK, mode="sub", round=0))
    A.append(c("pssw", [0.72, 0.855, -0.2955], [0.03, 0.03, 0.01], ORG, round=0))
    return module([("Metal", 0.5, 0.85, M), ("Wood", 0.75, 0, W), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# ================================================================ slab street bench
def street():
    C, M, A = [], [], []
    C.append(c("slab", [0, 0.38, 0.03], [2.0, 0.14, 0.52], CONC, round=0.02))
    for sx in (-1, 1):                                             # anchor pockets at the ends of the top, bolt heads in them
        for sz in (-1, 1):
            C.append(rod(f"pk{sx}{sz}", [0.78 * sx, 0.46, 0.03 + 0.17 * sz], [0.78 * sx, 0.41, 0.03 + 0.17 * sz], 0.04, DK, mode="sub"))
            M.append(rod(f"bh{sx}{sz}", [0.78 * sx, 0.415, 0.03 + 0.17 * sz], [0.78 * sx, 0.445, 0.03 + 0.17 * sz], 0.026, STEEL))
    C.append(c("drain", [0, 0.45, -0.17], [1.5, 0.03, 0.04], DK, mode="sub", round=0))
    for k in range(3):                                             # shuttering joints on the front and ends
        C.append(c(f"fj{k}", [0.4 * (k - 1), 0.38, 0.29], [0.025, 0.14, 0.03], DK, mode="sub", round=0))
    for sx in (-1, 1):
        C.append(c(f"pad{sx}", [0.99 * sx, 0.38, 0.03], [0.03, 0.08, 0.3], DK, mode="sub", round=0))
    for sy in (-1, 1):                                             # chamfers on the long edges
        C.append(c(f"ch{sy}", [0, 0.38 + 0.07 * sy, 0.29], [2.04, 0.04, 0.04], DK, mode="sub", rotate=[45, 0, 0], round=0))
        C.append(c(f"chb{sy}", [0, 0.38 + 0.07 * sy, -0.23], [2.04, 0.04, 0.04], DK, mode="sub", rotate=[45, 0, 0], round=0))
    # underside lightening pockets leave ribs
    for sx in (-1, 0, 1):
        C.append(c(f"up{sx}", [0.5 * sx, 0.31, 0.03], [0.34, 0.05, 0.36], DK, mode="sub", round=0))
    # end frames: leg with window and foot flange, back post, bolts
    for sx in (-1, 1):
        x = 0.78 * sx
        M.append(c(f"leg{sx}", [x, 0.17, 0.0], [0.14, 0.34, 0.46], STEEL, round=0.008))
        M.append(c(f"lw{sx}", [x, 0.15, 0.0], [0.2, 0.18, 0.24], DK, mode="sub", round=0))
        M.append(c(f"foot{sx}", [x, 0.02, 0.0], [0.34, 0.04, 0.6], STEEL, round=0.008))
        for bx in (-1, 1):
            for bz in (-1, 1):
                M.append(rod(f"fh{sx}{bx}{bz}", [x + 0.12 * bx, 0.045, 0.24 * bz], [x + 0.12 * bx, 0.038, 0.24 * bz], 0.0, DK)) if False else None
                M.append(rod(f"fbh{sx}{bx}{bz}", [x + 0.12 * bx, 0.04, 0.23 * bz], [x + 0.12 * bx, 0.06, 0.23 * bz], 0.024, STEEL))
        M.append(c(f"post{sx}", [x, 0.47, -0.2], [0.14, 0.9, 0.1], TEAL, round=0.008))
        M.append(c(f"postw{sx}", [x, 0.2, -0.2], [0.2, 0.14, 0.05], DK, mode="sub", round=0))
        M.append(c(f"gus{sx}", [x, 0.3, -0.2], [0.14, 0.14, 0.14], DSTEEL, rotate=[45, 0, 0], round=0.004))
        for k in range(3):
            M.append(c(f"pv{sx}{k}", [x, 0.6 + 0.0, -0.2], [0.04, 0.04, 0.04], DK, mode="sub", round=0)) if False else None
        M.append(boltx(f"pb{sx}", [x + 0.07 * sx, 0.78, -0.2], sx, 0.026, 0.02))
        M.append(boltx(f"pb2{sx}", [x + 0.07 * sx, 0.62, -0.2], sx, 0.026, 0.02))
        # divider: plate with window and bolts, steel flange on the slab
        # (dividers below)
    # tie beam under the slab with lightening holes
    M.append(c("tie", [0, 0.235, 0.03], [1.5, 0.11, 0.15], STEEL, round=0.008))
    for k in range(5):
        M.append(c(f"tieh{k}", [-0.56 + 0.28 * k, 0.235, 0.03], [0.16, 0.05, 0.2], DK, mode="sub", round=0))
    for k in range(4):
        M.append(boltz(f"tieb{k}", [-0.42 + 0.28 * k, 0.28, 0.105], 1, 0.0, 0.0)) if False else None
    # backrest bar with hazard dashes
    M.append(c("bar", [0, 0.79, -0.2], [1.8, 0.16, 0.12], STEEL, round=0.01))
    stripes(M, A, "hz", -0.8, 0.8, 0.79, -0.14, 1, 0.16)
    M.append(c("barsp", [0.0, 0.79, -0.26], [0.5, 0.08, 0.03], DK, mode="sub", round=0))
    A.append(c("bara", [0.0, 0.79, -0.2555], [0.4, 0.04, 0.01], ORG, round=0))
    for sx in (-1, 1):
        for k in range(2):
            M.append(boltz(f"bb{sx}{k}", [0.62 * sx + 0.18 * (k - 0.5) * sx, 0.79, -0.26], -1, 0.026, 0.018))
    # anti-sleep dividers, teal plates
    for sx in (-1, 1):
        x = 0.35 * sx
        M.append(c(f"dv{sx}", [x, 0.585, 0.03], [0.07, 0.27, 0.48], TEAL, round=0.01))
        M.append(c(f"dvw{sx}", [x, 0.6, 0.03], [0.1, 0.1, 0.26], DK, mode="sub", round=0))
        for sz in (-1, 1):
            M.append(c(f"dvc{sx}{sz}", [x, 0.72, 0.03 + 0.24 * sz], [0.1, 0.06, 0.06], DK, mode="sub", rotate=[45, 0, 0], round=0))
            M.append(boltx(f"dvb{sx}{sz}", [x + 0.035 * sx, 0.52, 0.03 + 0.16 * sz], sx, 0.022, 0.016))
            M.append(boltx(f"dvt{sx}{sz}", [x - 0.035 * sx, 0.52, 0.03 + 0.16 * sz], -sx, 0.022, 0.016))
    return module([("Concrete", 0.9, 0, C), ("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)])


T = {"furn_clinic_chair": chair, "furn_chop_bench": bench, "furn_bench_street": street}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = ROOT / "cyberpunk" / "props" / "furniture" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
