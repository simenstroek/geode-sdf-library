"""Cyberpunk terminal booth, cargo container, crate stack.
python tools/designs/street_phone_booth.py street_phone_booth cont_cargo_container cont_crate_stack"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, YEL, RB, CONC, RUB = "#d9bd8a", "#9bb08a", "#e6b828", "#a4523c", "#d6cfbd", "#2c2e31"
RUST, DRUST, BLUE = "#9c4a36", "#7a3a2c", "#6d8ea0"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def grp(n, kids, **k):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": kids, **k}


def bolt(n, p, d, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def module(layers):
    return {"layers": [{"name": n, "roughness": ro, "metallic": me, "shapes": s} for n, ro, me, s in layers if s]}


def hazard(M, A, n, ctr, w, h, ax, sg, col=ORG, depth=0.024, pitch=0.12):
    x, y, z = ctr
    if ax == "z":
        M.append(c(n + "r", [x, y, z], [w, h, 2 * depth], DK, mode="sub", round=0))
        A.append(c(n + "p", [x, y, z - sg * depth + sg * depth * 0.45], [w, h, depth * 1.1], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x + u, y, z], [pitch * 0.45, h * 1.5, 0.2], col, mode="sub", rotate=[0, 0, 45], round=0))
    else:
        M.append(c(n + "r", [x, y, z], [2 * depth, h, w], DK, mode="sub", round=0))
        A.append(c(n + "p", [x - sg * depth + sg * depth * 0.45, y, z], [depth * 1.1, h, w], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x, y, z + u], [0.2, h * 1.5, pitch * 0.45], col, mode="sub", rotate=[45, 0, 0], round=0))


# ============================================================ terminal booth
def booth():
    M, P, G, W, A = [], [], [], [], []
    M.append(c("plinth", [0, 0.05, 0], [1.1, 0.1, 1.1], DSTEEL, round=0.006))
    hazard(M, A, "hzf", [0, 0.05, 0.55], 0.9, 0.06, "z", 1, depth=0.018, pitch=0.09)
    M.append(c("body", [0, 1.15, 0], [1.0, 2.1, 1.0], TEAL, round=0.01))
    M.append(c("cav", [0, 1.15, 0.14], [0.8, 1.9, 0.92], DK, mode="sub", round=0))
    M.append(c("sidecut", [0, 1.5, 0.1], [1.2, 0.9, 0.5], DK, mode="sub", round=0))
    for k in range(6):                                           # floor drain slots
        M.append(c(f"fl{k}", [-0.25 + 0.1 * k, 0.2, 0.15], [0.05, 0.1, 0.5], DK, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):                                         # corner posts
            M.append(c(f"post{sx}{sz}", [0.47 * sx, 1.15, 0.47 * sz], [0.14, 2.1, 0.14], DTEAL, round=0.006))
        G.append(c(f"gl{sx}", [0.47 * sx, 1.5, 0.1], [0.06, 0.86, 0.46], "#8fd0d6", round=0.002))
        P.append(grp(f"wf{sx}", [c(f"wfo{sx}", [0.515 * sx, 1.5, 0.1], [0.05, 1.0, 0.66], CREAM, round=0.008),
                                c(f"wfi{sx}", [0.515 * sx, 1.5, 0.1], [0.2, 0.78, 0.44], CREAM, mode="sub", round=0)]))
        for sy in (-1, 1):
            for sz in (-1, 1):
                M.append(bolt(f"wb{sx}{sy}{sz}", [0.54 * sx, 1.5 + 0.44 * sy, 0.1 + 0.3 * sz], [sx, 0, 0], 0.018, 0.018))
    # lower side panels: left sage door, right red-brown cabinet with vents
    M.append(c("pl", [-0.5, 0.7, 0.05], [0.04, 0.7, 0.5], DK, mode="sub", round=0))
    M.append(c("plp", [-0.485, 0.7, 0.05], [0.03, 0.66, 0.46], SAGE, round=0.004))
    M.append(c("plh", [-0.52, 0.7, 0.2], [0.04, 0.2, 0.05], DK, mode="sub", round=0))
    M.append(c("pr", [0.5, 0.7, 0.05], [0.04, 0.7, 0.5], DK, mode="sub", round=0))
    M.append(c("prp", [0.485, 0.7, 0.05], [0.03, 0.66, 0.46], RB, round=0.004))
    for k in range(5):
        M.append(c(f"prl{k}", [0.5, 0.52 + 0.08 * k, 0.05], [0.06, 0.03, 0.34], DK, mode="sub", round=0))
    hazard(M, A, "hzl", [-0.5, 1.95, 0.0], 0.6, 0.12, "x", -1, col=YEL, depth=0.02)
    hazard(M, A, "hzr", [0.5, 1.95, 0.0], 0.6, 0.12, "x", 1, depth=0.02)
    # interior back: screen housing in a recess, keypad, card slot, shelf
    M.append(c("rec", [0, 1.55, -0.34], [0.64, 0.72, 0.16], DK, mode="sub", round=0))
    P.append(c("hous", [0, 1.6, -0.315], [0.54, 0.64, 0.23], CREAM, round=0.01))
    P.append(c("scrc", [0, 1.7, -0.2], [0.4, 0.3, 0.06], DK, mode="sub", round=0))
    G.append(c("scr", [0, 1.7, -0.235], [0.38, 0.28, 0.04], "#6fc3cb", round=0.002))
    for i in range(3):
        for j in range(4):
            P.append(c(f"key{i}{j}", [-0.1 + 0.1 * i, 1.5 - 0.06 * j, -0.2], [0.065, 0.04, 0.05], DK, mode="sub", round=0))
    P.append(c("card", [0.17, 1.45, -0.2], [0.04, 0.2, 0.05], DK, mode="sub", round=0))
    P.append(c("coin", [0.17, 1.3, -0.2], [0.07, 0.025, 0.05], DK, mode="sub", round=0))
    W.append(c("shelf", [0, 1.1, -0.12], [0.82, 0.05, 0.3], PLY, round=0.008))
    W.append(c("shg", [0, 1.125, -0.02], [0.7, 0.015, 0.02], "#8a6a3c", mode="sub", round=0))
    W.append(c("shpen", [0.2, 1.125, -0.15], [0.16, 0.015, 0.1], "#8a6a3c", mode="sub", round=0))
    for sx in (-1, 1):
        M.append(c(f"br{sx}", [0.3 * sx, 1.0, -0.2], [0.06, 0.12, 0.26], DSTEEL, round=0.004))
        M.append(c(f"brd{sx}", [0.3 * sx, 0.96, -0.2], [0.06, 0.1, 0.26], DSTEEL, round=0.004))
    M.append(c("handle", [0, 0.9, -0.28], [0.5, 0.05, 0.05], DSTEEL))
    # rain roof (cream) with drip groove, gutter, vent box
    P.append(c("roof", [0, 2.28, 0.04], [1.3, 0.16, 1.34], CREAM, round=0.012))
    P.append(c("drip", [0, 2.22, 0.04], [1.18, 0.03, 1.22], DK, mode="sub", round=0) if False else c("dripf", [0, 2.215, 0.7], [1.1, 0.03, 0.03], DK, mode="sub", round=0))
    P.append(c("gut", [0, 2.37, 0.04], [1.0, 0.04, 1.04], DK, mode="sub", round=0))
    for k in range(4):
        P.append(c(f"rb{k}", [-0.45 + 0.3 * k, 2.38, 0.04], [0.06, 0.03, 1.1], CREAM, round=0.004))
    M.append(c("vb", [-0.25, 2.46, -0.15], [0.46, 0.12, 0.42], DSTEEL, round=0.008))
    for k in range(4):
        for sz in (-1, 1):
            M.append(c(f"vl{k}{sz}", [-0.25, 2.43 + 0.03 * k, -0.15 + 0.21 * sz], [0.34, 0.015, 0.05], DK, mode="sub", round=0))
    P.append(c("vcap", [-0.25, 2.525, -0.15], [0.54, 0.04, 0.5], SAGE, round=0.006))
    # header sign plate and handset icon cut
    M.append(c("hdr", [0, 2.14, 0.505], [0.82, 0.18, 0.04], DSTEEL, round=0.006))
    P.append(c("sp", [0, 2.14, 0.515], [0.7, 0.12, 0.04], YEL, round=0.004))
    P.append(c("ic1", [-0.18, 2.14, 0.535], [0.16, 0.03, 0.04], DK, mode="sub", round=0))
    P.append(c("ic2", [-0.26, 2.12, 0.535], [0.03, 0.07, 0.04], DK, mode="sub", round=0))
    P.append(c("ic3", [-0.1, 2.12, 0.535], [0.03, 0.07, 0.04], DK, mode="sub", round=0))
    for k in range(3):
        P.append(c(f"ln{k}", [0.14 + 0.1 * k, 2.14, 0.535], [0.05, 0.08, 0.04], DK, mode="sub", round=0))
    # rear: conduit, junction box, access panel with hinges and hazard
    M.append(rod("cond", [0.3, 0.1, -0.56], [0.3, 2.2, -0.56], 0.04, STEEL, round=0.2))
    for k, y in enumerate((0.4, 0.95, 1.5, 2.05)):
        M.append(c(f"cc{k}", [0.3, y, -0.54], [0.12, 0.07, 0.08], DSTEEL, round=0.004))
    M.append(c("jb", [0.3, 0.7, -0.57], [0.22, 0.28, 0.1], STEEL, round=0.008))
    M.append(c("jbs", [0.3, 0.7, -0.635], [0.14, 0.18, 0.03], DK, mode="sub", round=0))
    M.append(c("ap", [-0.15, 1.1, -0.5], [0.5, 0.9, 0.04], DK, mode="sub", round=0))
    M.append(c("app", [-0.15, 1.1, -0.485], [0.46, 0.86, 0.03], SAGE, round=0.004))
    for k in range(5):
        M.append(c(f"apv{k}", [-0.15, 1.35 + 0.07 * k, -0.52], [0.3, 0.03, 0.04], DK, mode="sub", round=0))
    M.append(c("apl", [0.02, 0.9, -0.52], [0.08, 0.14, 0.03], DSTEEL))
    for sy in (0.7, 1.5):
        M.append(c(f"ah{sy}", [-0.4, sy, -0.52], [0.07, 0.2, 0.06], DSTEEL))
    hazard(M, A, "hzb", [0, 0.4, -0.5], 0.8, 0.14, "z", -1, col=YEL, depth=0.02, pitch=0.1)
    hazard(M, A, "hzb2", [0, 1.9, -0.5], 0.8, 0.12, "z", -1, depth=0.02, pitch=0.1)
    return module([("Metal", 0.55, 0.3, M), ("Glass", 0.1, 0, G), ("Plastic", 0.45, 0, P), ("Wood", 0.8, 0, W), ("Accent", 0.6, 0.1, A)])


# ============================================================ cargo container
def container():
    M, A = [], []
    L, H, W = 6.06, 2.59, 2.44
    hl, hw = L / 2, W / 2
    M.append(c("body", [0, H / 2, 0], [L, H, W], RUST, round=0.012))
    # corrugated long sides, real grooves between rib flats
    for sz in (-1, 1):
        for k in range(30):
            M.append(c(f"cg{sz}_{k}", [-2.61 + 0.18 * k, 1.3, sz * hw], [0.07, 2.1, 0.05], DK, mode="sub", round=0))
        for k in range(2):                                         # lower rail / mid rail seam
            M.append(c(f"rs{sz}{k}", [0, 0.23 + 2.15 * k, sz * hw], [5.6, 0.02, 0.04], DK, mode="sub", round=0))
    for k in range(13):                                            # roof corrugation
        M.append(c(f"rc{k}", [-2.4 + 0.4 * k, H, 0], [0.12, 0.06, 2.1], DK, mode="sub", round=0))
    # forklift pockets through the bottom rail
    for x in (-1.05, 1.05):
        M.append(c(f"fk{x}", [x, 0.13, 0], [0.36, 0.14, 2.6], DK, mode="sub", round=0))
        for sz in (-1, 1):
            M.append(c(f"fkf{x}{sz}", [x, 0.13, sz * hw], [0.46, 0.2, 0.03], DSTEEL, mode="sub", round=0))
    # corner castings (proud, with oval slots)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for yy, name in ((0.1, "b"), (H - 0.1, "t")):
                M.append(c(f"cc{name}{sx}{sz}", [sx * 2.895, yy, sz * 1.085], [0.3, 0.2, 0.3], DSTEEL, round=0.01))
    for sx in (-1, 1):
        for sz in (-1, 1):
            for yy, name in ((0.1, "b"), (H - 0.1, "t")):
                M.append(c(f"ce{name}{sx}{sz}", [sx * 3.05, yy, sz * 1.085], [0.06, 0.07, 0.14], DK, mode="sub", round=0))
                M.append(c(f"cs{name}{sx}{sz}", [sx * 2.895, yy, sz * 1.235], [0.14, 0.07, 0.06], DK, mode="sub", round=0))
            M.append(c(f"ct{sx}{sz}", [sx * 2.895, H, sz * 1.085], [0.14, 0.06, 0.07], DK, mode="sub", round=0))
    # rear end (-X): vertical corrugation, hazard on top rail, data plate
    for k in range(14):
        M.append(c(f"rg{k}", [-hl, 1.3, -1.04 + 0.16 * k], [0.05, 2.0, 0.065], DK, mode="sub", round=0))
    hazard(M, A, "hzr", [-hl, 2.46, 0], 1.7, 0.1, "x", -1, col=YEL, depth=0.02, pitch=0.1)
    M.append(c("dpl", [-hl, 0.7, 0.5], [0.05, 0.3, 0.5], DSTEEL, round=0.004))
    for k in range(4):
        M.append(c(f"dpt{k}", [-hl - 0.012, 0.7, 0.32 + 0.12 * k], [0.03, 0.2, 0.04], DK, mode="sub", round=0))
    # door end (+X): recess, two leaves, locking bars, handles, hinge barrels
    M.append(c("drec", [hl, 1.3, 0], [0.1, 2.28, 2.22], DK, mode="sub", round=0))
    for sz in (-1, 1):
        zc = sz * 0.56
        M.append(c(f"leaf{sz}", [hl - 0.01, 1.3, zc], [0.06, 2.22, 1.08], DRUST, round=0.008))
        for k in range(8):
            M.append(c(f"lg{sz}{k}", [hl, 1.3, zc - 0.42 + 0.12 * k], [0.04, 2.0, 0.045], DK, mode="sub", round=0))
        for dz in (0.27, 0.75):
            zb = sz * dz
            M.append(rod(f"bar{sz}{dz}", [hl + 0.045, 0.3, zb], [hl + 0.045, 2.3, zb], 0.028, STEEL))
            for y in (0.35, 1.3, 2.25):
                M.append(c(f"bk{sz}{dz}{y}", [hl + 0.02, y, zb], [0.08, 0.1, 0.08], DSTEEL, round=0.004))
            M.append(c(f"cam{sz}{dz}a", [hl + 0.06, 0.28, zb], [0.06, 0.07, 0.14], DSTEEL, round=0.004))
            M.append(c(f"cam{sz}{dz}b", [hl + 0.06, 2.32, zb], [0.06, 0.07, 0.14], DSTEEL, round=0.004))
        M.append(c(f"hd{sz}", [hl + 0.075, 1.15, sz * 0.27 + sz * 0.24], [0.04, 0.5, 0.05], STEEL, round=0.004))
        M.append(c(f"hdb{sz}", [hl + 0.075, 1.15, sz * 0.27 + sz * 0.24], [0.03, 0.12, 0.12], DSTEEL, round=0.004))
        M.append(c(f"hdp{sz}", [hl + 0.03, 1.15, sz * 0.51], [0.05, 0.06, 0.52], DSTEEL, round=0.004))
        for k, y in enumerate((0.5, 1.3, 2.1)):
            M.append(rod(f"hb{sz}{k}", [hl + 0.03, y - 0.14, sz * 1.1], [hl + 0.03, y + 0.14, sz * 1.1], 0.04, DSTEEL))
            M.append(c(f"hp{sz}{k}", [hl + 0.02, y, sz * 1.04], [0.03, 0.12, 0.1], DSTEEL, round=0.004))
    M.append(c("seam", [hl + 0.02, 1.3, 0], [0.03, 2.2, 0.025], DK, mode="sub", round=0))
    hazard(M, A, "hzd", [hl, 2.46, 0], 1.7, 0.1, "x", 1, depth=0.02, pitch=0.1)
    hazard(M, A, "hzdb", [hl, 0.1, 0], 1.0, 0.1, "x", 1, depth=0.02, pitch=0.1)
    # dent patch plates (own layer, bolted) on both long sides
    for sz, x, y, w, h, col in ((1, -0.7, 1.3, 1.5, 0.95, BLUE), (1, 1.5, 1.7, 0.9, 0.7, SAGE), (-1, 0.4, 1.2, 1.3, 1.0, SAGE), (-1, -1.8, 1.5, 0.8, 0.6, BLUE)):
        A.append(c(f"pt{sz}{x}", [x, y, sz * (hw + 0.01)], [w, h, 0.04], col, round=0.006))
        A.append(c(f"ptg{sz}{x}", [x, y, sz * (hw + 0.03)], [w * 0.6, 0.03, 0.02], DK, mode="sub", round=0))
        for dx in (-1, 1):
            for dy in (-1, 1):
                M.append(bolt(f"pb{sz}{x}{dx}{dy}", [x + dx * (w / 2 - 0.07), y + dy * (h / 2 - 0.07), sz * (hw + 0.035)], [0, 0, sz], 0.03, 0.025))
    # side stencil panel recess on the +Z side
    return module([("Metal", 0.6, 0.3, M), ("Accent", 0.6, 0.1, A)])


# ============================================================ crate stack
def crate(P, M, n, x, y0, w, h, d, col, dk, handle=True):
    yc = y0 + h / 2
    P.append(c(n + "b", [x, yc, 0], [w, h, d], col, round=0.012))
    P.append(c(n + "o", [x, y0 + h - 0.04 + 0.03, 0], [w - 0.12, h - 0.06, d - 0.12], DK, mode="sub", round=0))   # open top
    for sz in (-1, 1):
        for k in range(5):                                                       # vent slots
            P.append(c(f"{n}v{sz}{k}", [x - w * 0.3 + 0.15 * k, y0 + h * 0.35, sz * d / 2], [0.07, h * 0.3, 0.06], DK, mode="sub", round=0))
        if handle:
            P.append(c(f"{n}h{sz}", [x, y0 + h * 0.8, sz * d / 2], [0.3, 0.07, 0.07], DK, mode="sub", round=0))
        P.append(c(f"{n}l{sz}", [x, y0 + h * 0.58, sz * (d / 2 + 0.005)], [0.22, 0.1, 0.02], CREAM, round=0.004))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.append(c(f"{n}p{sx}{sz}", [x + sx * (w / 2 - 0.035), yc, sz * (d / 2 - 0.035)], [0.09, h - 0.02, 0.09], dk, round=0.006))
    P.append(c(n + "k", [x, y0 + 0.03, 0], [w + 0.02, 0.06, d + 0.02], dk, round=0.006))


def stack():
    P, M, W, A = [], [], [], []
    # pallet: bottom boards, blocks, slotted top deck
    for z in (-0.5, 0, 0.5):
        W.append(c(f"bb{z}", [0, 0.0125, z], [1.9, 0.025, 0.14], PLY, round=0.004))
        for x in (-0.85, 0, 0.85):
            W.append(c(f"blk{x}{z}", [x, 0.075, z], [0.16, 0.1, 0.16], "#c2a572", round=0.004))
    W.append(c("deck", [0, 0.14, 0], [1.9, 0.03, 1.2], PLY, round=0.004))
    for k in range(9):
        W.append(c(f"gap{k}", [-0.8 + 0.2 * k, 0.14, 0], [0.025, 0.05, 1.3], "#8a6a3c", mode="sub", round=0))
    for k in range(6):
        for sx in (-1, 1):
            W.append(bolt(f"nl{k}{sx}", [0.9 * sx - 0.0, 0.155, -0.5 + 0.2 * k], [0, 1, 0], 0.012, 0.008, "#8a8f94"))
    y1 = 0.155
    crate(P, M, "ca", -0.47, y1, 0.92, 0.52, 1.1, TEAL, DTEAL)
    crate(P, M, "cb", 0.47, y1, 0.92, 0.52, 1.1, YEL, "#a9801a")
    y2 = y1 + 0.52
    # metal case
    cy, ch = y2 + 0.25, 0.5
    M.append(c("cs", [0, cy, 0], [1.8, ch, 1.04], DSTEEL, round=0.015))
    for sz in (-1, 1):
        for dy in (-0.12, 0.0, 0.12):
            pass
        M.append(c(f"seam{sz}", [0, cy + 0.07, sz * 0.52], [1.6, 0.015, 0.04], DK, mode="sub", round=0))
        M.append(c(f"flute{sz}", [0, cy - 0.12, sz * 0.52], [1.5, 0.05, 0.04], DK, mode="sub", round=0))
        for k in range(3):
            M.append(c(f"lat{sz}{k}", [-0.55 + 0.55 * k, cy + 0.07, sz * 0.55], [0.18, 0.13, 0.07], STEEL, round=0.006))
            M.append(c(f"latc{sz}{k}", [-0.55 + 0.55 * k, cy + 0.07, sz * 0.585], [0.1, 0.05, 0.03], DK, mode="sub", round=0))
        for sx in (-1, 1):
            M.append(c(f"cp{sx}{sz}", [0.87 * sx, cy, 0.5 * sz], [0.14, ch + 0.02, 0.14], "#4f5a60", round=0.008))
            M.append(c(f"ch{sx}{sz}", [0.9 * sx, cy, 0.12 * sz], [0.1, 0.12, 0.26], DK, mode="sub", round=0))
            M.append(rod(f"cr{sx}{sz}", [0.87 * sx, cy, 0.12 * sz - 0.1], [0.87 * sx, cy, 0.12 * sz + 0.1], 0.02, STEEL))
    M.append(c("ht", [0.0, cy + 0.0, -0.52], [0.9, 0.06, 0.05], STEEL))
    hazard(M, A, "hzc", [-0.45, cy - 0.02, 0.52], 0.5, 0.14, "z", 1, depth=0.018, pitch=0.09) if False else None
    M.append(c("hzp", [-0.55, cy - 0.02, 0.52], [0.4, 0.14, 0.04], DK, mode="sub", round=0))
    A.append(c("hzpp", [-0.55, cy - 0.02, 0.5], [0.4, 0.14, 0.03], ORG, round=0))
    for k in range(6):
        A.append(c(f"hzs{k}", [-0.75 + 0.08 * k, cy - 0.02, 0.52], [0.035, 0.3, 0.2], ORG, mode="sub", rotate=[0, 0, 45], round=0))
    y3 = cy + ch / 2
    crate(P, M, "cc", 0.47, y3, 0.92, 0.5, 1.0, CREAM, "#b8b19a")
    top = y3 + 0.5
    # strapping: two wide bands with buckles
    for x, ymax, nm in ((-0.62, y3 + 0.01, "s1"), (0.74, top + 0.01, "s2")):
        P.append(c(nm + "f", [x, (y1 + ymax) / 2 + 0.02, 0.585 if nm == "s1" else 0.565], [0.08, ymax - y1 - 0.04, 0.025], RUB, round=0.004))
        P.append(c(nm + "r", [x, (y1 + ymax) / 2 + 0.02, -0.585 if nm == "s1" else -0.565], [0.08, ymax - y1 - 0.04, 0.025], RUB, round=0.004))
        P.append(c(nm + "t", [x, ymax + 0.005, 0], [0.08, 0.025, 1.17 if nm == "s1" else 1.13], RUB, round=0.004))
        M.append(c(nm + "bk", [x, y2 + 0.2, 0.6], [0.14, 0.08, 0.04], DSTEEL, round=0.004))
        M.append(c(nm + "bs", [x, y2 + 0.2, 0.625], [0.06, 0.03, 0.03], DK, mode="sub", round=0))
    return module([("Plastic", 0.45, 0, P), ("Metal", 0.55, 0.4, M), ("Wood", 0.8, 0, W), ("Accent", 0.6, 0.1, A)])


T = {"street_phone_booth": ("props/street", booth), "cont_cargo_container": ("props/containers", container), "cont_crate_stack": ("props/containers", stack)}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        cat, fn = T[name]
        d = ROOT / "cyberpunk" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
