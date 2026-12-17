"""Cyberpunk street kiosk, bollard barrier, recycling unit.
python tools/designs/street_kiosk.py street_kiosk street_bollard_barrier street_trash_unit"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, YEL, RB, CONC, RUB = "#d9bd8a", "#9bb08a", "#e6b828", "#a4523c", "#d6cfbd", "#2c2e31"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def grp(n, kids):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": kids}


def ring(n, a, b, ro, ri, col):
    return grp(n, [rod(n + "o", a, b, ro, col), rod(n + "i", [a[i] - (b[i] - a[i]) for i in range(3)], [b[i] + (b[i] - a[i]) for i in range(3)], ri, col, mode="sub")])


def bolt(n, p, d, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        out.append({"name": name, "roughness": rough, "metallic": met, "shapes": shapes})
    return {"layers": out}


def hazard(M, A, n, ctr, w, h, ax, sg, col=ORG, depth=0.024, pitch=0.12):
    """recess in M on the face at ctr (ax 'z' or 'x', sign sg), orange diagonal stripes in A"""
    x, y, z = ctr
    if ax == "z":
        M.append(c(n + "r", [x, y, z], [w, h, 2 * depth], DK, mode="sub", round=0))
        fz = z - sg * depth                                    # recess floor
        pc = [x, y, fz + sg * depth * 0.45]
        A.append(c(n + "p", pc, [w, h, depth * 1.1], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x + u, y, z], [pitch * 0.45, h * 1.5, 0.2], col, mode="sub", rotate=[0, 0, 45], round=0))
    else:
        M.append(c(n + "r", [x, y, z], [2 * depth, h, w], DK, mode="sub", round=0))
        fx = x - sg * depth
        A.append(c(n + "p", [fx + sg * depth * 0.45, y, z], [depth * 1.1, h, w], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x, y, z + u], [0.2, h * 1.5, pitch * 0.45], col, mode="sub", rotate=[45, 0, 0], round=0))


# =========================================================== kiosk
def kiosk():
    M, G, P, W, A, C = [], [], [], [], [], []
    # drain base (concrete)
    C += [c("plinth", [0, 0.06, 0], [1.6, 0.12, 1.6], CONC, round=0.01)]
    for k in range(7):
        C.append(c(f"dr{k}", [-0.54 + 0.18 * k, 0.12, 0.7], [0.1, 0.06, 0.2], DK, mode="sub", round=0))
    for sx in (-1, 1):
        C.append(c(f"drs{sx}", [0.77 * sx, 0.12, -0.2], [0.1, 0.06, 0.6], DK, mode="sub", round=0))
    C.append(c("drr", [0, 0.12, -0.74], [0.9, 0.06, 0.08], DK, mode="sub", round=0))
    # steel kick band, hazard recess front and rear, sides
    M.append(c("kick", [0, 0.21, 0], [1.56, 0.18, 1.26], DSTEEL, round=0.006))
    hazard(M, A, "hzf", [0, 0.21, 0.63], 1.3, 0.1, "z", 1)
    hazard(M, A, "hzb", [0, 0.21, -0.63], 1.3, 0.1, "z", -1, col=YEL)
    hazard(M, A, "hzl", [-0.78, 0.21, 0], 1.0, 0.1, "x", -1)
    # teal shell with the service window cut through
    M.append(c("body", [0, 1.2, 0], [1.5, 1.8, 1.2], TEAL, round=0.01))
    M.append(c("cav", [0, 1.5, 0.2], [1.1, 0.82, 0.7], DK, mode="sub", round=0))
    M.append(c("win", [0, 1.5, 0.55], [0.8, 0.62, 0.3], DK, mode="sub", round=0))
    # recessed lower panels, front sage door, right red-brown cabinet, left utility, rear service door
    M.append(c("pf", [0, 0.71, 0.6], [1.2, 0.62, 0.04], DK, mode="sub", round=0))
    P.append(c("pfp", [0, 0.71, 0.585], [1.16, 0.58, 0.03], SAGE, round=0.005))
    for k in range(5):
        P.append(c(f"pfl{k}", [-0.4 + 0.2 * k, 0.78, 0.6], [0.12, 0.34, 0.06], DK, mode="sub", round=0))
    P.append(c("pfh", [0, 0.46, 0.605], [0.3, 0.05, 0.03], DK, mode="sub", round=0))
    M.append(c("pr", [0.75, 0.9, 0.05], [0.04, 1.0, 0.8], DK, mode="sub", round=0))
    P.append(c("prp", [0.735, 0.9, 0.05], [0.03, 0.96, 0.76], RB, round=0.005))
    for k in range(6):
        P.append(c(f"prl{k}", [0.75, 0.55 + 0.1 * k, 0.05], [0.06, 0.04, 0.5], DK, mode="sub", round=0))
    P.append(c("prh", [0.75, 0.92, 0.3], [0.06, 0.2, 0.03], DK, mode="sub", round=0))
    hazard(M, A, "hzr", [0.75, 1.6, 0.05], 0.8, 0.3, "x", 1)
    M.append(c("pl", [-0.75, 1.1, 0.0], [0.04, 0.9, 1.0], DK, mode="sub", round=0))
    M.append(c("plp", [-0.735, 1.1, 0.0], [0.03, 0.86, 0.96], DSTEEL, round=0.005))
    for k in range(4):
        for sz in (-1, 1):
            M.append(bolt(f"plb{k}{sz}", [-0.77, 0.8 + 0.2 * k * 1.0, 0.44 * sz], [-1, 0, 0], 0.025, 0.02))
    M.append(rod("cond", [-0.75, 0.3, -0.3], [-0.75, 2.1, -0.3], 0.04, STEEL, round=0.2))
    for k, y in enumerate((0.5, 1.0, 1.55, 2.0)):
        M.append(c(f"cc{k}", [-0.79, y, -0.3], [0.04, 0.07, 0.12], DSTEEL))
    M.append(c("jb", [-0.78, 0.7, 0.28], [0.08, 0.3, 0.36], STEEL, round=0.01))
    M.append(c("jbs", [-0.82, 0.7, 0.28], [0.02, 0.2, 0.26], DK, mode="sub", round=0))
    # rear service door with hinges, lock, grille, hazard
    M.append(c("rd", [0, 1.1, -0.6], [0.9, 1.5, 0.04], DK, mode="sub", round=0))
    M.append(c("rdp", [0, 1.1, -0.585], [0.86, 1.46, 0.03], STEEL, round=0.006))
    for k in range(6):
        M.append(c(f"rg{k}", [0, 1.7 - 0.06 * k, -0.62], [0.5, 0.025, 0.06], DK, mode="sub", round=0))
    M.append(c("rl", [0.3, 1.0, -0.62], [0.1, 0.18, 0.03], DSTEEL))
    M.append(c("rls", [0.3, 1.0, -0.64], [0.03, 0.08, 0.03], DK, mode="sub", round=0))
    for sy in (0.55, 1.65):
        M.append(c(f"hg{sy}", [-0.44, sy, -0.62], [0.06, 0.2, 0.06], DSTEEL))
    hazard(M, A, "hzd", [0, 0.65, -0.6], 0.7, 0.14, "z", -1, col=YEL)
    # window frame (cream plastic), sill, fixed glass, sliding glass with track
    P.append(grp("wf", [c("wfo", [0, 1.5, 0.62], [1.0, 0.82, 0.06], CREAM, round=0.01), c("wfi", [0, 1.5, 0.62], [0.8, 0.62, 0.3], CREAM, mode="sub", round=0)]))
    M.append(c("track", [0, 1.89, 0.67], [0.9, 0.05, 0.05], DSTEEL))
    M.append(c("sill", [0, 1.12, 0.67], [0.9, 0.05, 0.05], DSTEEL))
    G.append(c("glf", [0, 1.5, 0.585], [0.9, 0.72, 0.03], "#8fd0d6", round=0.002))
    G.append(c("gls", [-0.14, 1.5, 0.655], [0.55, 0.7, 0.025], "#a9dde0", round=0.002))
    P.append(c("slh", [0.1, 1.5, 0.685], [0.05, 0.3, 0.03], CREAM))
    P.append(c("slr", [0.1, 1.5, 0.7], [0.02, 0.2, 0.02], DK, mode="sub", round=0))
    # payment plate right of the window, menu board left
    P.append(c("pay", [0.63, 1.5, 0.62], [0.22, 0.56, 0.04], CREAM, round=0.01))
    P += [c("scr", [0.63, 1.65, 0.645], [0.14, 0.12, 0.03], DK, mode="sub", round=0), c("slot", [0.63, 1.4, 0.645], [0.12, 0.025, 0.03], DK, mode="sub", round=0)]
    for i in range(2):
        for j in range(3):
            P.append(c(f"kp{i}{j}", [0.59 + 0.08 * i, 1.55 - 0.05 * 1.0 - 0.06 * j, 0.645], [0.045, 0.03, 0.03], DK, mode="sub", round=0))
    W.append(c("menu", [-0.63, 1.5, 0.62], [0.22, 0.56, 0.04], PLY, round=0.01))
    for k in range(5):
        W.append(c(f"mn{k}", [-0.63, 1.7 - 0.1 * k, 0.645], [0.14, 0.04, 0.03], "#8a6a3c", mode="sub", round=0))
    # thick counter ledge (plywood) on gusset brackets, coin tray cut
    W.append(c("ledge", [0, 1.1, 0.7], [1.6, 0.08, 0.22], PLY, round=0.01))
    W.append(c("tray", [0.45, 1.1, 0.72], [0.22, 0.05, 0.1], "#8a6a3c", mode="sub", round=0))
    W.append(c("lipg", [0, 1.1, 0.805], [1.4, 0.02, 0.02], "#8a6a3c", mode="sub", round=0))
    for sx in (-1, 1):
        M.append(c(f"gus{sx}", [0.62 * sx, 1.0, 0.68], [0.1, 0.2, 0.2], DSTEEL, rotate=[0, 0, 0], round=0.004))
        M.append(c(f"gud{sx}", [0.62 * sx, 0.97, 0.7], [0.1, 0.1, 0.2], DSTEEL, rotate=[45, 0, 0], round=0.004))
        M.append(bolt(f"lb{sx}", [0.62 * sx, 1.15, 0.7], [0, 1, 0], 0.025, 0.025))
    # roof / awning (cream plastic), underside slots, edge grooves
    P.append(c("roof", [0, 2.15, 0.05], [1.7, 0.1, 1.5], CREAM, round=0.012))
    for k in range(8):
        P.append(c(f"rg{k}x", [-0.7 + 0.2 * k, 2.15, 0.8], [0.06, 0.05, 0.06], DK, mode="sub", round=0))
    P.append(c("rgf", [0, 2.12, 0.8], [1.5, 0.02, 0.03], DK, mode="sub", round=0))
    for sz in (-1, 1):
        P.append(c(f"rgs{sz}", [0.85, 2.13, 0.05], [0.03, 0.02, 1.3], DK, mode="sub", round=0) if sz == 1 else c("rgs-", [-0.85, 2.13, 0.05], [0.03, 0.02, 1.3], DK, mode="sub", round=0))
    for sx in (-1, 1):
        M.append(c(f"ag{sx}", [0.7 * sx, 2.02, 0.7], [0.1, 0.16, 0.2], DTEAL, rotate=[0, 0, 0], round=0.004))
    # rear roof: vent box with louvres and fan housing
    M.append(c("vb", [-0.45, 2.3, -0.3], [0.55, 0.2, 0.45], DSTEEL, round=0.01))
    for k in range(5):
        for sz in (-1, 1):
            M.append(c(f"vl{k}{sz}", [-0.45, 2.24 + 0.04 * k, -0.3 + 0.23 * sz], [0.4, 0.02, 0.05], DK, mode="sub", round=0))
    P.append(c("vcap", [-0.45, 2.425, -0.3], [0.65, 0.05, 0.55], SAGE, round=0.008))
    M.append(rod("fan", [0.4, 2.2, -0.3], [0.4, 2.33, -0.3], 0.24, STEEL))
    M.append(rod("fani", [0.4, 2.29, -0.3], [0.4, 2.4, -0.3], 0.19, STEEL, mode="sub"))
    M.append(c("fb1", [0.4, 2.3, -0.3], [0.4, 0.04, 0.07], DSTEEL))
    M.append(c("fb2", [0.4, 2.3, -0.3], [0.07, 0.04, 0.4], DSTEEL))
    for k in range(6):
        a = math.radians(60 * k)
        M.append(bolt(f"fbt{k}", [0.4 + 0.215 * math.cos(a), 2.33, -0.3 + 0.215 * math.sin(a)], [0, 1, 0], 0.018, 0.02))
    # sign frame on top (chunky steel frame, yellow plate with cut letters), rear stiffeners
    M.append(grp("sf", [c("sfo", [0, 2.4, 0.2], [1.5, 0.42, 0.14], STEEL, round=0.008), c("sfi", [0, 2.4, 0.2], [1.3, 0.24, 0.3], STEEL, mode="sub", round=0)]))
    M.append(c("sfk", [0, 2.22, 0.2], [1.5, 0.06, 0.14], DSTEEL, round=0.004))
    for sx in (-1, 1):
        M.append(c(f"sg{sx}", [0.7 * sx, 2.4, 0.28], [0.16, 0.34, 0.03], TEAL, round=0.005))
        for sy in (-1, 1):
            M.append(bolt(f"sgb{sx}{sy}", [0.7 * sx, 2.4 + 0.1 * sy, 0.295], [0, 0, 1], 0.022, 0.018))
    P.append(c("sp", [0, 2.4, 0.2], [1.34, 0.28, 0.07], YEL, round=0.004))
    for k, (x, w) in enumerate(((-0.45, 0.3), (-0.12, 0.14), (0.1, 0.2), (0.38, 0.28))):
        P.append(c(f"lt{k}", [x, 2.4, 0.235], [w, 0.12, 0.03], DK, mode="sub", round=0))
    if False: P.append(c("lt5", [0.0, 2.4, 0.235], [0.04, 0.2, 0.03], DK, mode="sub", rotate=[0, 0, 30], round=0))
    for k in range(3):
        M.append(c(f"sr{k}", [-0.5 + 0.5 * k, 2.4, 0.1], [0.12, 0.3, 0.06], DSTEEL, round=0.004))
    M.append(c("sbox", [0.3, 2.4, 0.02], [0.4, 0.22, 0.14], STEEL, round=0.01))
    M.append(c("sboxs", [0.3, 2.4, -0.06], [0.3, 0.12, 0.03], DK, mode="sub", round=0))
    return module([("Concrete", 0.9, 0, C), ("Metal", 0.55, 0.3, M), ("Glass", 0.1, 0, G), ("Plastic", 0.45, 0, P), ("Wood", 0.8, 0, W), ("Accent", 0.6, 0.1, A)])


# =========================================================== bollard + barrier
def barrier():
    C, M, A, P = [], [], [], []
    L = 2.1
    C.append(c("blk", [0, 0.475, 0], [L, 0.95, 0.5], CONC, round=0.01))
    th = math.degrees(math.atan2(0.11, 0.47))
    for sz in (-1, 1):
        # slope cut each face: slab whose face runs from (z .25,y .28) to (z .14,y .75)
        mz, my = 0.195, 0.515
        nz, ny = math.cos(math.radians(th)), math.sin(math.radians(th))
        C.append(c(f"sl{sz}", [0, my + ny * 0.25, sz * (mz + nz * 0.25)], [L + 0.2, 0.5, 0.5], CONC, mode="sub", rotate=[-sz * th, 0, 0], round=0))
        # foot step
        C.append(c(f"ft{sz}", [0, 0.1, sz * 0.2], [L + 0.1, 0.02, 0.1], DK, mode="sub", round=0) if False else c(f"fg{sz}", [0, 0.28, sz * 0.25], [L - 0.2, 0.02, 0.03], DK, mode="sub", round=0))
        # recessed steel inset plates on the slope, bolts
        for sx in (-1, 1):
            xp = 0.45 * sx
            pz = sz * 0.2
        # joint grooves
    for sx in (-1, 1):
        for sz in (-1, 1):
            pass
    # steel insets: pockets in concrete, plates in metal
    for sz in (-1, 1):
        for xp in (-0.45, 0.45):
            C.append(c(f"pk{sz}{xp}", [xp, 0.52, sz * 0.205], [0.5, 0.3, 0.06], CONC, mode="sub", rotate=[-sz * th, 0, 0], round=0))
            M.append(c(f"pl{sz}{xp}", [xp, 0.52, sz * 0.19], [0.46, 0.27, 0.05], DSTEEL, rotate=[-sz * th, 0, 0], round=0.004))
            for dx in (-0.17, 0.17):
                for dy in (-0.07, 0.07):
                    M.append(c(f"bb{sz}{xp}{dx}{dy}", [xp + dx, 0.52 + dy, sz * 0.22], [0.04, 0.04, 0.03], STEEL, rotate=[-sz * th, 0, 0], round=0.005))
        # hazard recess on the vertical top
        hazard(C, A, f"hz{sz}", [0, 0.86, sz * 0.25], 1.3, 0.14, "z", sz, col=ORG if sz > 0 else YEL, depth=0.02)
        # centre inset
        C.append(c(f"cj{sz}", [0, 0.52, sz * 0.18], [0.03, 0.4, 0.2], CONC, mode="sub", rotate=[-sz * th, 0, 0], round=0))
    for sx in (-1, 1):
        C.append(c(f"ej{sx}", [0.8 * sx, 0.5, 0.0], [0.03, 0.8, 0.6], DK, mode="sub", round=0))
    # fork pockets through the base
    for xp in (-0.55, 0.55):
        C.append(c(f"fp{xp}", [xp, 0.09, 0], [0.32, 0.16, 0.8], DK, mode="sub", round=0))
    # top: lifting lugs, drain slots
    for xp in (-0.5, 0.5):
        M.append(c(f"lug{xp}", [xp, 0.97, 0], [0.18, 0.06, 0.14], DSTEEL, round=0.005))
        C.append(c(f"lugc{xp}", [xp, 0.945, 0], [0.12, 0.06, 0.1], DK, mode="sub", round=0))
        M.append(c(f"lugb{xp}", [xp, 1.0, 0], [0.12, 0.02, 0.06], STEEL, mode="sub", round=0) if False else bolt(f"lugt{xp}", [xp, 0.98, 0.0], [0, 1, 0], 0.03, 0.012))
    for k in range(5):
        C.append(c(f"ds{k}", [-0.4 + 0.2 * k, 0.95, 0], [0.1, 0.04, 0.1], DK, mode="sub", round=0))
    # end faces: steel plates with bolts via recess; the bollards stand on concrete footings with steel base plates
    for sx in (-1, 1):
        x = 1.12 * sx
        C.append(c(f"foot{sx}", [x, 0.08, 0], [0.26, 0.16, 0.5], CONC, round=0.01))
        C.append(c(f"foot2{sx}", [1.05 * sx, 0.08, 0], [0.4, 0.16, 0.5], CONC, round=0.01) if False else c(f"fgg{sx}", [x, 0.16, 0.0], [0.2, 0.01, 0.01], DK, mode="sub", round=0))
        M.append(c(f"bp{sx}", [x, 0.185, 0], [0.34, 0.03, 0.34], DSTEEL, round=0.004))
        for dx in (-0.12, 0.12):
            for dz in (-0.12, 0.12):
                M.append(bolt(f"bpb{sx}{dx}{dz}", [x + dx, 0.2, dz], [0, 1, 0], 0.025, 0.025))
        M.append(rod(f"bol{sx}", [x, 0.2, 0], [x, 0.95, 0], 0.145, TEAL if sx > 0 else SAGE, round=0.01))
        M.append(rod(f"bcap{sx}", [x, 0.95, 0], [x, 1.0, 0], 0.15, STEEL, round=0.01))
        # recess ring with hazard stripes cut in the accent band
        M.append(grp(f"brg{sx}", [rod(f"brgo{sx}", [x, 0.52, 0], [x, 0.78, 0], 0.16, DK, mode="sub"), rod(f"brgi{sx}", [x, 0.5, 0], [x, 0.8, 0], 0.12, DSTEEL)]) if False else rod(f"brg{sx}", [x, 0.52, 0], [x, 0.76, 0], 0.15, DK, mode="sub"))
        M.append(rod(f"brc{sx}", [x, 0.52, 0], [x, 0.76, 0], 0.12, DSTEEL))
        A.append(grp(f"band{sx}", [rod(f"bnd{sx}", [x, 0.525, 0], [x, 0.755, 0], 0.145, ORG if sx > 0 else YEL)] + [
            c(f"bs{sx}{k}", [x - 0.4 + 0.1 * k, 0.64, 0], [0.04, 0.7, 0.5], ORG, mode="sub", rotate=[0, 0, 45], round=0) for k in range(9)]))
        # reflective lens, plastic, in a pocket
        M.append(c(f"lp{sx}", [x, 0.87, 0.14], [0.1, 0.07, 0.06], DK, mode="sub", round=0))
        P.append(c(f"lens{sx}", [x, 0.87, 0.125], [0.09, 0.06, 0.03], RB, round=0.005))
        M.append(c(f"lp2{sx}", [x, 0.87, -0.14], [0.1, 0.07, 0.06], DK, mode="sub", round=0))
        P.append(c(f"lens2{sx}", [x, 0.87, -0.125], [0.09, 0.06, 0.03], CREAM, round=0.005))
        # end-face steel plate on the block
        M.append(c(f"ep{sx}", [(L / 2 - 0.0) * sx, 0.5, 0], [0.04, 0.5, 0.34], DSTEEL, round=0.004)) if False else None
    M = [m for m in M if m]
    # eye bolts + anchor stubs at the outer side of the footings (rear and front)
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"anc{sx}{sz}", [1.12 * sx, 0.12, 0.27 * sz], [0.12, 0.05, 0.05], DSTEEL))
    return module([("Concrete", 0.9, 0, C), ("Metal", 0.55, 0.3, M), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# =========================================================== recycling unit
def trash():
    M, P, A, W = [], [], [], []
    BC = [(-0.64, TEAL, CREAM, "paper"), (0.0, SAGE, YEL, "bottle"), (0.64, RB, ORG, "gen")]
    # base frame with wheel arches, casters
    M.append(c("frame", [0, 0.23, 0], [2.0, 0.1, 0.8], DSTEEL, round=0.006))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 0.82 * sx, 0.28 * sz
            M.append(c(f"arch{sx}{sz}", [x, 0.16, z], [0.3, 0.26, 0.08], DK, mode="sub", round=0) if False else rod(f"arc{sx}{sz}", [x, 0.12, z - 0.07], [x, 0.12, z + 0.07], 0.14, DK, mode="sub"))
            P.append(rod(f"wh{sx}{sz}", [x, 0.12, z - 0.045], [x, 0.12, z + 0.045], 0.12, RUB, round=0.2))
            M.append(rod(f"hub{sx}{sz}", [x, 0.12, z - 0.05], [x, 0.12, z + 0.05], 0.05, STEEL))
            for dz in (-1, 1):
                M.append(c(f"fk{sx}{sz}{dz}", [x, 0.2, z + 0.07 * dz], [0.2, 0.14, 0.03], STEEL, round=0.004))
            M.append(rod(f"ax{sx}{sz}", [x, 0.12, z - 0.09], [x, 0.12, z + 0.09], 0.025, DSTEEL))
    # side walls, dividers, back board
    for sx in (-1, 1):
        M.append(c(f"side{sx}", [0.97 * sx, 0.89, 0], [0.06, 1.22, 0.8], "#cfc8b0", round=0.006))
        hazard(M, A, f"hzs{sx}", [1.0 * sx, 0.42 + 0.0, 0.0], 0.5, 0.1, "x", sx, col=ORG if sx > 0 else YEL, depth=0.018) if False else None
        M.append(c(f"sv{sx}", [1.0 * sx, 0.85, 0.0], [0.04, 0.5, 0.4], DK, mode="sub", round=0))
        M.append(c(f"svp{sx}", [0.995 * sx, 0.85, 0.0], [0.03, 0.46, 0.36], DSTEEL, round=0.004))
        for k in range(4):
            M.append(c(f"svl{sx}{k}", [1.0 * sx, 0.7 + 0.1 * k, 0.0], [0.06, 0.03, 0.26], DK, mode="sub", round=0))
        for k in range(2):
            for sz in (-1, 1):
                M.append(bolt(f"sb{sx}{k}{sz}", [1.0 * sx, 1.3 + 0.1 * k, 0.28 * sz], [sx, 0, 0], 0.022, 0.02))
        hazard(M, A, f"hzs{sx}", [1.0 * sx, 1.25, 0.0], 0.5, 0.12, "x", sx, col=ORG if sx > 0 else YEL, depth=0.018)
        # plywood label plate
        W.append(c(f"lab{sx}", [1.0 * sx, 0.5, 0.0], [0.04, 0.22, 0.4], PLY, round=0.005))
    for sx in (-1, 1):
        M.append(c(f"dv{sx}", [0.32 * sx, 0.7, 0.05], [0.04, 0.84, 0.7], DSTEEL, round=0.004))
    M.append(c("back", [0, 0.89, -0.34], [1.94, 1.22, 0.12], "#cfc8b0", round=0.006))
    for k in range(3):
        M.append(c(f"bk{k}", [-0.64 + 0.64 * k, 0.55, -0.41], [0.5, 0.16, 0.03], DK, mode="sub", round=0))
        M.append(c(f"bkr{k}", [-0.64 + 0.64 * k, 0.85, -0.41], [0.5, 0.03, 0.03], DK, mode="sub", round=0))
    for sx in (-1, 1):
        M.append(c(f"rib{sx}", [0.32 * sx, 0.9, -0.43], [0.1, 1.1, 0.07], DSTEEL, round=0.004))
    M.append(c("rib0", [0, 0.9, -0.43], [0.1, 1.1, 0.07], DSTEEL, round=0.004))
    M.append(c("hdl", [0, 1.3, -0.5], [1.5, 0.08, 0.1], TEAL, round=0.01))      # push bar
    for sx in (-1, 1):
        M.append(c(f"hdlp{sx}", [0.7 * sx, 1.3, -0.46], [0.1, 0.1, 0.06], DSTEEL, round=0.004))
    hazard(M, A, "hzb", [0, 0.4, -0.4], 1.5, 0.12, "z", -1, depth=0.018)
    # bins
    for i, (x, col, lidc, kind) in enumerate(BC):
        M.append(c(f"bin{i}", [x, 0.69, 0.05], [0.6, 0.82, 0.7], col, round=0.01))
        # front panel recess and sorting band
        M.append(c(f"fr{i}", [x, 0.52, 0.4], [0.5, 0.4, 0.04], DK, mode="sub", round=0))
        M.append(c(f"frp{i}", [x, 0.52, 0.385], [0.46, 0.36, 0.03], DSTEEL if i != 1 else STEEL, round=0.004))
        M.append(c(f"hnd{i}", [x, 0.52, 0.4], [0.3, 0.05, 0.05], DK, mode="sub", round=0)) if False else None
        for k in range(4):
            M.append(c(f"vt{i}{k}", [x - 0.12 + 0.08 * k, 0.45, 0.4], [0.035, 0.18, 0.06], DK, mode="sub", round=0))
        M.append(c(f"gr{i}", [x, 0.64, 0.4], [0.24, 0.05, 0.05], DK, mode="sub", round=0))
        M.append(c(f"bd{i}", [x, 0.93, 0.4], [0.5, 0.1, 0.04], DK, mode="sub", round=0))
        A.append(c(f"bdp{i}", [x, 0.93, 0.385], [0.46, 0.09, 0.03], [ORG, YEL, CREAM][i], round=0.003))
        for k in range(5):
            A.append(c(f"bds{i}{k}", [x - 0.18 + 0.09 * k, 0.93, 0.4], [0.03, 0.2, 0.2], [ORG, YEL, CREAM][i], mode="sub", rotate=[0, 0, 45], round=0))
        # lid and hinge barrels
        P.append(c(f"lid{i}", [x, 1.13, 0.255], [0.6, 0.07, 0.33], lidc, round=0.01))
        P.append(c(f"lidh{i}", [x, 1.165, 0.32], [0.3, 0.03, 0.06], DK, mode="sub", round=0))
        P.append(c(f"lidl{i}", [x, 1.14, 0.4], [0.34, 0.03, 0.04], DK, mode="sub", round=0))
        M.append(rod(f"hg{i}", [x - 0.27, 1.17, 0.1], [x + 0.27, 1.17, 0.1], 0.035, DSTEEL))
        for sx in (-1, 1):
            M.append(c(f"hgp{i}{sx}", [x + 0.2 * sx, 1.13, 0.1], [0.08, 0.06, 0.04], DSTEEL, round=0.004))
        # intake hood
        M.append(c(f"hood{i}", [x, 1.31, -0.1], [0.56, 0.4, 0.36], col, round=0.01))
        M.append(c(f"hcap{i}", [x, 1.505, -0.1], [0.6, 0.03, 0.4], STEEL, round=0.004)) if False else None
        if kind == "paper":
            M.append(c(f"in{i}", [x, 1.38, 0.06], [0.44, 0.07, 0.3], DK, mode="sub", round=0))
            P.append(c(f"inl{i}", [x, 1.43, 0.085], [0.5, 0.025, 0.04], CREAM, round=0.004))
            P.append(c(f"inr{i}", [x, 1.31, 0.085], [0.5, 0.025, 0.04], CREAM, round=0.004))
        elif kind == "bottle":
            M.append(rod(f"in{i}", [x, 1.33, -0.05], [x, 1.33, 0.12], 0.07, DK, mode="sub"))
            P.append(grp(f"inc{i}", [rod(f"inco{i}", [x, 1.33, 0.095], [x, 1.33, 0.12], 0.115, YEL), rod(f"inci{i}", [x, 1.33, 0.0], [x, 1.33, 0.2], 0.07, YEL, mode="sub")]))
            for sx in (-1, 1):
                M.append(bolt(f"inb{i}{sx}", [x + 0.2 * sx, 1.33, 0.08], [0, 0, 1], 0.02, 0.02))
        else:
            M.append(c(f"in{i}", [x, 1.33, 0.08], [0.4, 0.22, 0.04], DK, mode="sub", round=0))
            P.append(c(f"flap{i}", [x, 1.33, 0.065], [0.36, 0.2, 0.03], ORG, round=0.004))
            P.append(c(f"flh{i}", [x, 1.37, 0.09], [0.16, 0.04, 0.03], DK, mode="sub", round=0))
    return module([("Metal", 0.55, 0.3, M), ("Plastic", 0.45, 0, P), ("Wood", 0.8, 0, W), ("Accent", 0.6, 0.1, A)])


T = {"street_kiosk": kiosk, "street_bollard_barrier": barrier, "street_trash_unit": trash}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = ROOT / "cyberpunk" / "props" / "street" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
