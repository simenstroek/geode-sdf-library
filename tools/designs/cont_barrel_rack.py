"""Cyberpunk barrel rack, cold locker, server rack.
python tools/designs/cont_barrel_rack.py cont_barrel_rack cont_cold_locker tech_server_rack"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, YEL, RB, CONC, RUB, BLUE = "#d9bd8a", "#9bb08a", "#e6b828", "#a4523c", "#d6cfbd", "#2c2e31", "#7d9bc0"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def cut(n, at, size, **k):
    return c(n, at, size, DK, mode="sub", round=0, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def hole(n, p, r, d, ax, sg=1, depth=0.04):
    """round blind hole in a face at p (ax 'x'|'y'|'z'), cut into the body opposite sign sg"""
    a = list(p); b = list(p); i = "xyz".index(ax)
    a[i] -= sg * depth; b[i] += sg * 0.02
    return rod(n, a, b, r, DK, mode="sub")


def grp(n, kids):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": kids}


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def hazard(M, A, n, ctr, w, h, ax, sg, col=ORG, depth=0.024, pitch=0.12):
    x, y, z = ctr
    if ax == "z":
        M.append(c(n + "r", [x, y, z], [w, h, 2 * depth], DK, mode="sub", round=0))
        A.append(c(n + "p", [x, y, z - sg * depth * 0.55], [w, h, depth * 1.1], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x + u, y, z], [pitch * 0.45, h * 1.5, 0.2], col, mode="sub", rotate=[0, 0, 45], round=0))
    else:
        M.append(c(n + "r", [x, y, z], [2 * depth, h, w], DK, mode="sub", round=0))
        A.append(c(n + "p", [x - sg * depth * 0.55, y, z], [depth * 1.1, h, w], col, round=0))
        for k in range(int((w + h) / pitch) + 2):
            u = -w / 2 - h / 2 + pitch * k
            A.append(c(f"{n}s{k}", [x, y, z + u], [0.2, h * 1.5, pitch * 0.45], col, mode="sub", rotate=[45, 0, 0], round=0))


def bolt(n, p, d, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


# =========================================================== barrel rack
def barrel_rack():
    M, P, W, A = [], [], [], []
    # spill tray base with fork pockets and hazard bands
    M += [c("base", [0, 0.09, 0], [2.0, 0.18, 1.0], DSTEEL, round=0.01),
          cut("tray", [0, 0.18, 0], [1.86, 0.08, 0.86]),
          cut("fp1", [-0.55, 0.04, 0], [0.5, 0.08, 1.2]), cut("fp2", [0.55, 0.04, 0], [0.5, 0.08, 1.2]),
          cut("drain", [0.0, 0.16, 0.44], [0.2, 0.04, 0.1])]
    hazard(M, A, "hzf", [0, 0.115, 0.5], 1.5, 0.08, "z", 1)
    hazard(M, A, "hzb", [0, 0.115, -0.5], 1.5, 0.08, "z", -1, col=YEL)
    hazard(M, A, "hzl", [-1.0, 0.115, 0], 0.7, 0.08, "x", -1, col=YEL)
    # corner and mid posts, steel and teal
    for sx in (-1, 0.325, -0.325, 1):
        for sz in (-1, 1):
            M.append(c(f"post{sx}{sz}", [0.96 * sx if abs(sx) == 1 else sx, 0.88, 0.465 * sz], [0.08, 1.44, 0.07], TEAL, round=0.006))
    # shelves with cut windows under drums, cradle chocks (plywood)
    for tag, y0 in (("s1", 0.18), ("s2", 0.74)):
        if tag == "s2":
            M.append(c(tag, [0, 0.77, 0], [1.96, 0.06, 0.96], STEEL, round=0.006))
            for cx in (-0.65, 0, 0.65):
                M.append(cut(f"{tag}w{cx}", [cx, 0.77, 0], [0.3, 0.1, 0.44]))
    top = {"s1": 0.18, "s2": 0.80}
    cols1 = [TEAL, YEL, CREAM]
    cols2 = [RB, SAGE, BLUE]
    for ti, (cy, cols) in enumerate(((0.46, cols1), (1.08, cols2))):
        for i, cx in enumerate((-0.65, 0, 0.65)):
            col = cols[i]
            P.append(rod(f"d{ti}{i}", [cx, cy, -0.45], [cx, cy, 0.45], 0.28, col, round=0))
            for k, z in enumerate((-0.27, 0, 0.27)):
                P.append(rod(f"rib{ti}{i}{k}", [cx, cy, z - 0.028], [cx, cy, z + 0.028], 0.294, col))
            for sz in (-1, 1):
                P.append(rod(f"hd{ti}{i}{sz}", [cx, cy, sz * 0.40], [cx, cy, sz * 0.47], 0.21, DK, mode="sub"))
                P.append(rod(f"lid{ti}{i}{sz}", [cx, cy, sz * 0.425], [cx, cy, sz * 0.41], 0.205, col))
                P.append(rod(f"lr{ti}{i}{sz}", [cx, cy, sz * 0.40], [cx, cy, sz * 0.47], 0.17, DK, mode="sub")) if False else None
                M.append(rod(f"bg1{ti}{i}{sz}", [cx + 0.09, cy + 0.08, sz * 0.40], [cx + 0.09, cy + 0.08, sz * 0.445], 0.05, STEEL))
                M.append(rod(f"bg1h{ti}{i}{sz}", [cx + 0.09, cy + 0.08, sz * 0.43], [cx + 0.09, cy + 0.08, sz * 0.47], 0.02, DK, mode="sub"))
                M.append(rod(f"bg2{ti}{i}{sz}", [cx - 0.11, cy - 0.09, sz * 0.40], [cx - 0.11, cy - 0.09, sz * 0.44], 0.032, DSTEEL))
                M.append(c(f"bgs{ti}{i}{sz}", [cx - 0.11, cy - 0.09, sz * 0.445], [0.02, 0.05, 0.02], DK, mode="sub", round=0))
            for sx in (-1, 1):
                W.append(c(f"ch{ti}{i}{sx}", [cx + 0.22 * sx, top["s1" if ti == 0 else "s2"] + 0.07, 0.28 * 1], [0.1, 0.1, 0.16], PLY, rotate=[0, 0, 45], round=0.004))
                W.append(c(f"chb{ti}{i}{sx}", [cx + 0.22 * sx, top["s1" if ti == 0 else "s2"] + 0.07, -0.28], [0.1, 0.1, 0.16], PLY, rotate=[0, 0, 45], round=0.004))
    # roof: cream plastic canopy slab with vent slots and groove, steel top plate
    P.append(c("roof", [0, 1.55, 0], [2.0, 0.1, 1.0], CREAM, round=0.012))
    for k in range(7):
        P.append(cut(f"rv{k}", [-0.72 + 0.24 * k, 1.55, 0.2], [0.05, 0.14, 0.2]))
    for k in range(7):
        P.append(cut(f"rw{k}", [-0.72 + 0.24 * k, 1.55, -0.2], [0.05, 0.14, 0.2]))
    P.append(cut("rg", [0, 1.585, 0.49], [1.8, 0.03, 0.04]))
    P.append(cut("rg2", [0, 1.585, -0.49], [1.8, 0.03, 0.04]))
    for sx in (-1, 1):
        M.append(c(f"lug{sx}", [0.55 * sx, 1.64, 0.0], [0.14, 0.08, 0.2], DSTEEL))
        M.append(cut(f"lugh{sx}", [0.55 * sx, 1.64, 0.0], [0.05, 0.1, 0.07]))
    # end panels: steel plate in frame with window cuts, orange accent plate boss
    for sx in (-1, 1):
        M.append(c(f"ep{sx}", [1.0 * sx, 0.86, 0], [0.04, 1.3, 0.8], STEEL, round=0.006))
        for k in range(3):
            M.append(cut(f"epw{sx}{k}", [1.0 * sx, 0.52 + 0.34 * k, 0.0], [0.1, 0.18, 0.5]))
        for k in range(4):
            for sz in (-1, 1):
                M.append(bolt(f"epb{sx}{k}{sz}", [1.02 * sx, 0.3 + 0.35 * k, 0.36 * sz], [sx, 0, 0], 0.022, 0.02))
    return module([("Metal", 0.55, 0.85, M), ("Plastic", 0.5, 0.0, P), ("Wood", 0.8, 0.0, W), ("Accent", 0.6, 0.0, A)])


# =========================================================== cold locker
def locker():
    M, P, W, A = [], [], [], []
    M += [c("kick", [0, 0.06, 0], [1.2, 0.12, 0.8], DSTEEL, round=0.006)]
    M.append(cut("kfp", [0, 0.04, 0], [0.3, 0.08, 1.0]))
    hazard(M, A, "hzf", [0, 0.07, 0.4], 1.0, 0.07, "z", 1)
    hazard(M, A, "hzb", [0, 0.07, -0.4], 1.0, 0.07, "z", -1, col=YEL)
    M.append(c("body", [0, 0.92, 0], [1.2, 1.6, 0.8], TEAL, round=0.01))
    # door recess + frame
    P.append(c("gask", [-0.08, 0.92, 0.41], [0.96, 1.46, 0.07], CREAM, round=0.012))
    M.append(c("door", [-0.08, 0.92, 0.42], [0.86, 1.36, 0.1], STEEL, round=0.008))
    M.append(cut("dpt", [-0.08, 1.3, 0.47], [0.68, 0.46, 0.04]))
    M.append(cut("dpb", [-0.08, 0.55, 0.47], [0.68, 0.46, 0.04]))
    M.append(c("dpt2", [-0.08, 1.3, 0.462], [0.6, 0.38, 0.02], STEEL, round=0.004))
    M.append(c("dpb2", [-0.08, 0.55, 0.462], [0.6, 0.38, 0.02], STEEL, round=0.004))
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.append(bolt(f"db{sx}{sy}", [-0.08 + 0.37 * sx, 0.92 + 0.62 * sy, 0.47], [0, 0, 1], 0.025, 0.02))
    for k in range(3):
        y = 1.5 - 0.0 * k
    # hinge barrels with leaves
    for k, y in enumerate((0.3, 0.92, 1.54)):
        M.append(rod(f"hb{k}", [-0.54, y - 0.1, 0.45], [-0.54, y + 0.1, 0.45], 0.045, DSTEEL))
        M.append(c(f"hl{k}", [-0.5, y, 0.455], [0.1, 0.2, 0.025], DSTEEL))
        M.append(bolt(f"hlb{k}", [-0.47, y, 0.47], [0, 0, 1], 0.015, 0.012))
    # latch levers (orange) on pivot bosses
    for k, y in enumerate((1.18, 0.66)):
        M.append(c(f"lp{k}", [0.31, y, 0.475], [0.13, 0.26, 0.03], DSTEEL, round=0.006))
        M.append(rod(f"lpv{k}", [0.31, y, 0.47], [0.31, y, 0.53], 0.04, DSTEEL))
        A.append(c(f"lv{k}", [0.31, y - 0.04, 0.54], [0.07, 0.2, 0.05], ORG, round=0.012))
        A.append(c(f"lvn{k}", [0.31, y - 0.15, 0.56], [0.1, 0.06, 0.07], ORG, round=0.012))
    # right strip: control plate and frost-vent panel
    P.append(c("ctl", [0.5, 1.3, 0.405], [0.18, 0.6, 0.04], CREAM, round=0.008))
    P.append(cut("disp", [0.5, 1.46, 0.425], [0.12, 0.12, 0.03]))
    for k in range(3):
        P.append(cut(f"btn{k}", [0.5, 1.3 - 0.07 * k, 0.425], [0.09, 0.04, 0.03]))
    P.append(rod("knob", [0.5, 1.07, 0.4], [0.5, 1.07, 0.46], 0.04, ORG))
    P.append(c("frost", [0.5, 0.65, 0.405], [0.18, 0.7, 0.04], SAGE, round=0.008))
    for k in range(9):
        P.append(cut(f"fs{k}", [0.5, 0.4 + 0.065 * k, 0.425], [0.12, 0.025, 0.03]))
    # compressor box on top
    P.append(c("lip", [0, 1.74, 0], [1.26, 0.04, 0.86], CREAM, round=0.008))
    M.append(c("comp", [0, 1.88, 0], [1.0, 0.24, 0.64], STEEL, round=0.01))
    M.append(c("compb", [0, 1.8, 0], [1.1, 0.08, 0.72], DSTEEL, round=0.006))
    for k in range(5):
        for sz in (-1, 1):
            M.append(cut(f"cl{k}{sz}", [-0.36 + 0.18 * k, 1.88, 0.32 * sz], [0.08, 0.06, 0.08]))
    for k in range(4):
        for sx in (-1, 1):
            M.append(cut(f"cs{k}{sx}", [0.5 * sx, 1.88, -0.2 + 0.13 * k * 1.0 + 0.05], [0.08, 0.06, 0.08]))
    M.append(rod("fan", [0.0, 1.98, 0], [0.0, 2.02, 0], 0.2, DK, mode="sub"))
    M.append(c("fx", [0, 2.0, 0], [0.4, 0.03, 0.04], DSTEEL, round=0.003))
    M.append(c("fz", [0, 2.0, 0], [0.04, 0.03, 0.4], DSTEEL, round=0.003))
    M.append(rod("fh", [0, 1.97, 0], [0, 2.02, 0], 0.05, ORG if False else DSTEEL))
    M.append(cut("fan2", [0.0, 2.0, 0.0], [0.0001, 0.0001, 0.0001])) if False else None
    # refrigerant pipe down the right side
    M.append(rod("pp1", [0.45, 1.88, 0.0], [0.67, 1.88, 0.0], 0.045, "#b0653a"))
    M.append(rod("pp2", [0.66, 1.88, 0.0], [0.66, 0.5, 0.0], 0.05, "#b0653a"))
    for k, y in enumerate((1.5, 1.0, 0.6)):
        M.append(c(f"pc{k}", [0.62, y, 0.0], [0.1, 0.07, 0.14], DSTEEL, round=0.004))
    # left side: sage inset panel with slots; hazard
    M.append(cut("lpr", [-0.6, 1.0, 0.0], [0.05, 1.0, 0.56]))
    P.append(c("lpp", [-0.585, 1.0, 0.0], [0.03, 0.96, 0.52], SAGE, round=0.005))
    for k in range(6):
        P.append(cut(f"lpl{k}", [-0.6, 0.72 + 0.1 * k, 0.0], [0.06, 0.04, 0.34]))
    hazard(M, A, "hzl", [-0.6, 1.64, 0.0], 0.6, 0.12, "x", -1)
    for k in range(3):
        for sz in (-1, 1):
            M.append(bolt(f"lb{k}{sz}", [-0.62, 0.55 + 0.45 * k, 0.33 * sz], [-1, 0, 0], 0.022, 0.02))
    # rear: service panel, latches, vent, cable gland
    M.append(cut("rr", [0, 0.95, -0.4], [0.9, 1.2, 0.05]))
    M.append(c("rp", [0, 0.95, -0.385], [0.86, 1.16, 0.03], DSTEEL, round=0.005))
    for k in range(7):
        M.append(cut(f"rv{k}", [-0.0, 1.2 + 0.07 * k - 0.1, -0.41], [0.5, 0.025, 0.06]))
    for sx in (-1, 1):
        M.append(c(f"rl{sx}", [0.33 * sx, 0.55, -0.42], [0.14, 0.1, 0.04], STEEL))
        M.append(cut(f"rls{sx}", [0.33 * sx, 0.55, -0.44], [0.04, 0.05, 0.03]))
    M.append(rod("gl", [-0.3, 0.8, -0.4], [-0.3, 0.8, -0.46], 0.05, DSTEEL))
    M.append(rod("gl2", [-0.3, 0.8, -0.44], [-0.3, 0.8, -0.48], 0.02, DK, mode="sub"))
    hazard(M, A, "hzr", [0, 1.64, -0.4], 0.9, 0.1, "z", -1, col=YEL)
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.5, 0.0, P), ("Accent", 0.6, 0.0, A)])


# =========================================================== server rack
def rack():
    M, P, A, K = [], [], [], []
    # caster base
    M.append(c("plinth", [0, 0.2, 0], [0.8, 0.12, 1.0], DSTEEL, round=0.008))
    for k in range(5):
        M.append(cut(f"pv{k}", [-0.24 + 0.12 * k, 0.2, 0.5], [0.06, 0.06, 0.08]))
    hazard(M, A, "hzp", [0, 0.2, -0.5], 0.6, 0.08, "z", -1, col=YEL)
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"cb{sx}{sz}", [0.3 * sx, 0.12, 0.4 * sz], [0.12, 0.06, 0.14], STEEL, round=0.006))
            K.append(rod(f"wh{sx}{sz}", [0.3 * sx - 0.03, 0.07, 0.4 * sz], [0.3 * sx + 0.03, 0.07, 0.4 * sz], 0.07, "#2c2e31"))
    # cabinet shell
    M.append(c("shell", [0, 1.11, 0], [0.8, 1.7, 1.0], TEAL, round=0.01))
    M.append(cut("cav", [0, 1.12, 0.5], [0.7, 1.58, 0.16]))
    M.append(cut("rcav", [0, 1.12, -0.5], [0.7, 1.58, 0.12]))
    # drawers
    cols = [CREAM, SAGE, BLUE, YEL, CREAM, RB]
    for i in range(6):
        y = 0.33 + 0.1315 + 0.263 * i
        col = cols[i]
        P.append(c(f"dr{i}", [0, y, 0.465], [0.66, 0.235, 0.11], col, round=0.006))
        if i in (0, 2, 4):
            for k in range(4):
                P.append(cut(f"bay{i}{k}", [-0.2 + 0.1 * k, y + 0.05, 0.5], [0.07, 0.04, 0.08]))
            for k in range(2):
                P.append(hole(f"led{i}{k}", [0.24 + 0.06 * k, y + 0.07, 0.52], 0.012, 0, "z", 1, 0.05))
        elif i in (1, 5):
            for k in range(8):
                P.append(cut(f"gr{i}{k}", [-0.2 + 0.055 * k * 1.0, y + 0.03, 0.5], [0.03, 0.12, 0.08]))
            P.append(hole(f"pw{i}", [0.26, y + 0.07, 0.52], 0.02, 0, "z", 1, 0.05))
        else:
            for k in range(3):
                P.append(cut(f"vs{i}{k}", [-0.12, y + 0.07 - 0.04 * k, 0.5], [0.3, 0.02, 0.08]))
            P.append(hole(f"pw{i}", [0.26, y + 0.07, 0.52], 0.02, 0, "z", 1, 0.05))
            P.append(hole(f"pw{i}b", [0.18, y + 0.07, 0.52], 0.012, 0, "z", 1, 0.05))
        M.append(c(f"hdl{i}", [0, y - 0.06, 0.545], [0.3, 0.035, 0.035], DSTEEL, round=0.006))
        for sx in (-1, 1):
            M.append(c(f"hs{i}{sx}", [0.13 * sx, y - 0.06, 0.52], [0.035, 0.035, 0.04], DSTEEL, round=0.004))
    for sx in (-1, 1):
        for k in range(7):
            M.append(bolt(f"fb{sx}{k}", [0.375 * sx, 0.4 + 0.25 * k, 0.5], [0, 0, 1], 0.014, 0.012))
    # rear door with grilles, cut openings, hazard, hinge barrels
    M.append(c("rd", [0, 1.12, -0.47], [0.68, 1.5, 0.08], STEEL, round=0.006))
    for r_, y0 in enumerate((0.55, 1.05, 1.55)):
        for k in range(6):
            M.append(cut(f"rg{r_}{k}", [0.0, y0 + 0.055 * k - 0.1, -0.52], [0.46, 0.022, 0.06]))
    M.append(cut("cpo", [0, 0.85, -0.52], [0.36, 0.12, 0.06]))
    M.append(c("brush", [0, 0.85, -0.5], [0.34, 0.04, 0.03], DK, round=0.004))
    M.append(rod("psu1", [-0.18, 0.5, -0.48], [-0.18, 0.5, -0.55], 0.07, DK, mode="sub"))
    M.append(rod("psu2", [0.18, 0.5, -0.48], [0.18, 0.5, -0.55], 0.07, DK, mode="sub"))
    M.append(rod("psuf1", [-0.18, 0.5, -0.5], [-0.18, 0.5, -0.46], 0.04, DSTEEL))
    M.append(rod("psuf2", [0.18, 0.5, -0.5], [0.18, 0.5, -0.46], 0.04, DSTEEL))
    hazard(M, A, "hzr", [0, 1.95, -0.5], 0.6, 0.08, "z", -1)
    for k, y in enumerate((0.5, 1.12, 1.74)):
        M.append(rod(f"hb{k}", [-0.36, y - 0.1, -0.52], [-0.36, y + 0.1, -0.52], 0.035, DSTEEL))
    M.append(c("lat", [0.28, 1.12, -0.53], [0.06, 0.2, 0.06], DSTEEL))
    M.append(cut("lats", [0.28, 1.12, -0.555], [0.02, 0.1, 0.03]))
    # sides: recessed vent panels and bolts
    for sx in (-1, 1):
        M.append(cut(f"sr{sx}", [0.4 * sx, 1.15, 0.05], [0.05, 1.3, 0.6]))
        P.append(c(f"sp{sx}", [0.385 * sx, 1.15, 0.05], [0.03, 1.26, 0.56], SAGE if sx > 0 else BLUE, round=0.005))
        for r_ in range(4):
            for k in range(5):
                P.append(cut(f"sv{sx}{r_}{k}", [0.4 * sx, 0.7 + 0.28 * r_ + 0.0, -0.1 + 0.0 + 0.1 * k], [0.06, 0.1, 0.04]))
    hazard(M, A, "hzs", [-0.4, 0.2, 0.0], 0.7, 0.07, "x", -1)
    # top manifold
    M.append(c("man", [0, 2.08, 0], [0.64, 0.24, 0.66], STEEL, round=0.01))
    M.append(c("mand", [0, 1.99, 0], [0.74, 0.06, 0.8], DSTEEL, round=0.006))
    for k in range(5):
        M.append(hole(f"mp{k}", [-0.24 + 0.12 * k, 2.08, 0.33], 0.03, 0, "z", 1, 0.06))
    for k in range(4):
        M.append(cut(f"mg{k}", [-0.18 + 0.12 * k, 2.1, -0.33], [0.06, 0.14, 0.06]))
    for sx in (-1, 1):
        M.append(cut(f"msl{sx}", [0.32 * sx, 2.08, 0], [0.06, 0.1, 0.34]))
    # cable tray on top: U channel with three thick cables
    M.append(c("tr", [0, 2.26, -0.05], [0.7, 0.06, 0.4], DSTEEL, round=0.006))
    M.append(c("trl", [0, 2.31, 0.13], [0.7, 0.06, 0.04], DSTEEL, round=0.004))
    M.append(c("trr", [0, 2.31, -0.23], [0.7, 0.06, 0.04], DSTEEL, round=0.004))
    for k in range(5):
        M.append(cut(f"trs{k}", [-0.24 + 0.12 * k, 2.26, -0.05], [0.06, 0.1, 0.2]))
    for k, z in enumerate((-0.16, -0.05, 0.06)):
        K.append(rod(f"cab{k}", [-0.32, 2.31, z], [0.32, 2.31, z], 0.04, [CREAM, RB, YEL][k]))
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.5, 0.0, P), ("Rubber", 0.9, 0.0, K), ("Accent", 0.6, 0.0, A)])


T = {"cont_barrel_rack": ("containers", barrel_rack), "cont_cold_locker": ("containers", locker), "tech_server_rack": ("tech", rack)}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        cat, fn = T[name]
        d = ROOT / "cyberpunk" / "props" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        out = d / "c01.json"
        json.dump(fn(), open(out, "w"))
        print(name, out.name)
