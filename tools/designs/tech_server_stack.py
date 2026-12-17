"""Cyberpunk tech_server_stack, tech_generator, tech_power_box.
python tools/designs/tech_server_stack.py tech_server_stack tech_generator tech_power_box [--over]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, YEL, RB, CONC, RUB = "#d9bd8a", "#9bb08a", "#e6b828", "#a4523c", "#d6cfbd", "#2c2e31"
FBLUE, RED, WYEL = "#8da3b5", "#c23a2a", "#e0b43c"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def ball(n, at, r, col, **k):
    return {"name": n, "brush": "sphere", "at": [R(v) for v in at], "size": [R(2 * r)] * 3, "color": col, "blend": 0, "round": 0, **k}


def grp(n, kids):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": kids}


def bolt(n, p, d, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def cable(n, pts, r, col):
    out = []
    for i in range(len(pts) - 1):
        out.append(rod(f"{n}{i}", pts[i], pts[i + 1], r, col))
    for i in range(1, len(pts) - 1):
        out.append(ball(f"{n}b{i}", pts[i], r, col))
    return out


def module(layers):
    return {"layers": [{"name": n, "roughness": ro, "metallic": me, "shapes": s} for n, ro, me, s in layers]}


def hazard(M, A, n, ctr, w, h, ax, sg, col=ORG, depth=0.024, pitch=0.12):
    x, y, z = ctr
    if ax == "z":
        M.append(c(n + "r", [x, y, z], [w, h, 2 * depth], DK, mode="sub", round=0))
        fz = z - sg * depth
        A.append(c(n + "p", [x, y, fz + sg * depth * 0.45], [w, h, depth * 1.1], col, round=0))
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


# ================================================================ server stack
def stack():
    M, P, W, A, K = [], [], [], [], []
    # pallet and trunking
    W.append(c("pal", [0, 0.07, 0], [2.5, 0.14, 1.2], PLY, round=0.006))
    for sx in (-1, 1):
        W.append(c(f"fk{sx}", [0.62 * sx, 0.045, 0], [0.5, 0.09, 1.3], DK, mode="sub", round=0))
    for k in range(6):
        W.append(c(f"pj{k}", [-1.0 + 0.4 * k, 0.1, 0.6], [0.02, 0.05, 0.03], DK, mode="sub", round=0))
    M.append(c("trk", [0, 0.146, 0.54], [1.6, 0.014, 0.1], DSTEEL, round=0.002))
    for k in range(9):
        M.append(c(f"trs{k}", [-0.7 + 0.175 * k, 0.15, 0.54], [0.08, 0.02, 0.03], DK, mode="sub", round=0))
    H, Y0, ZF = 0.26, 0.14, 0.48
    cols = [(-0.8, 5, [CREAM, SAGE, CREAM, FBLUE, CREAM]), (0.0, 7, [SAGE, CREAM, CREAM, FBLUE, CREAM, SAGE, CREAM]), (0.8, 4, [CREAM, FBLUE, CREAM, SAGE])]
    for ci, (xc, n, cl) in enumerate(cols):
        for i in range(n):
            yc = Y0 + (i + 0.5) * H
            t = (i + ci) % 3
            P.append(c(f"u{ci}{i}", [xc, yc, 0], [0.8, H, 0.96], cl[i], round=0.008))
            if i:
                for s in (1, -1):
                    P.append(c(f"sm{ci}{i}{s}", [xc, Y0 + i * H, ZF * s], [0.82, 0.012, 0.04], DK, mode="sub", round=0))
            for s, nm in ((1, "f"), (-1, "r")):
                if s * 1 < 0:
                    continue
            # front face
            if t == 0:
                for k in range(3):
                    P.append(c(f"bay{ci}{i}{k}", [xc - 0.2 + 0.2 * k, yc, ZF], [0.13, 0.15, 0.05], DK, mode="sub", round=0))
                    P.append(c(f"bayh{ci}{i}{k}", [xc - 0.2 + 0.2 * k, yc - 0.1, ZF], [0.13, 0.015, 0.03], DK, mode="sub", round=0))
            elif t == 1:
                for k in range(7):
                    P.append(c(f"gr{ci}{i}{k}", [xc - 0.18 + 0.06 * k, yc, ZF], [0.025, 0.16, 0.05], DK, mode="sub", round=0))
            else:
                M.append(c(f"hb{ci}{i}", [xc, yc, ZF + 0.045], [0.34, 0.03, 0.03], STEEL, round=0.004))
                for sx in (-1, 1):
                    M.append(c(f"hp{ci}{i}{sx}", [xc + 0.14 * sx, yc, ZF + 0.02], [0.03, 0.03, 0.06], STEEL, round=0.004))
                P.append(c(f"vt{ci}{i}", [xc - 0.18, yc, ZF], [0.1, 0.12, 0.04], DK, mode="sub", round=0))
            for sx in (-1, 1):
                M.append(c(f"ear{ci}{i}{sx}", [xc + 0.365 * sx, yc, ZF + 0.002], [0.07, H * 0.84, 0.03], DSTEEL, round=0.004))
            P.append(c(f"ledr{ci}{i}", [xc + 0.28, yc + 0.06, ZF], [0.07, 0.035, 0.04], DK, mode="sub", round=0))
            A.append(c(f"led{ci}{i}", [xc + 0.28, yc + 0.06, ZF - 0.012], [0.05, 0.02, 0.03], ORG if (i + ci) % 2 else YEL, round=0.003))
            # rear face
            if t != 1:
                for k, fx in enumerate((-0.2, 0.2)):
                    P.append(rod(f"fd{ci}{i}{k}", [xc + fx, yc, -ZF - 0.03], [xc + fx, yc, -ZF + 0.025], 0.095, DK, mode="sub"))
                    M.append(rod(f"fan{ci}{i}{k}", [xc + fx, yc, -ZF + 0.016], [xc + fx, yc, -ZF + 0.03], 0.092, DSTEEL))
                    for a in range(4):
                        ang = math.radians(45 + 90 * a)
                        M.append(rod(f"fh{ci}{i}{k}{a}", [xc + fx + 0.052 * math.cos(ang), yc + 0.052 * math.sin(ang), -ZF + 0.0], [xc + fx + 0.052 * math.cos(ang), yc + 0.052 * math.sin(ang), -ZF + 0.04], 0.026, DK, mode="sub"))
            else:
                for k in range(4):
                    P.append(rod(f"pt{ci}{i}{k}", [xc - 0.22 + 0.15 * k, yc, -ZF - 0.03], [xc - 0.22 + 0.15 * k, yc, -ZF + 0.03], 0.035, DK, mode="sub"))
                P.append(c(f"psu{ci}{i}", [xc + 0.28, yc, -ZF], [0.12, 0.16, 0.05], DK, mode="sub", round=0))
        # side plate
    # side plates, teal painted steel, with slots and bolts
    for sx, top in ((-1, 1.44), (1, 1.18)):
        hh = top - Y0
        M.append(c(f"pl{sx}", [1.215 * sx, Y0 + hh / 2, 0], [0.05, hh, 1.0], TEAL, round=0.006))
        for k in range(2):
            M.append(c(f"pls{sx}{k}", [1.235 * sx, Y0 + hh * (0.3 + 0.4 * k), 0.0], [0.04, 0.06, 0.45], DK, mode="sub", round=0))
        for yy in (0.2, top - 0.06):
            for zz in (-0.42, 0.42):
                M.append(bolt(f"plb{sx}{yy}{zz}", [1.238 * sx, yy, zz], [sx, 0, 0], 0.025, 0.02, DSTEEL))
    hazard(M, A, "hzl", [-1.24, 0.28, 0], 0.6, 0.1, "x", -1)
    # top gear: left plywood crate, centre steel duct, right PSU box
    W.append(c("crate", [-0.8, 1.62, 0], [0.7, 0.36, 0.8], PLY, round=0.006))
    W.append(c("crl", [-0.8, 1.7, 0.4], [0.72, 0.012, 0.04], DK, mode="sub", round=0))
    W.append(c("crl2", [-0.8, 1.7, -0.4], [0.72, 0.012, 0.04], DK, mode="sub", round=0))
    W.append(c("crl3", [-0.8, 1.7, 0], [0.012, 0.012, 0.9], DK, mode="sub", round=0)) if False else None
    hazard(W, A, "hzc", [-0.8, 1.55, 0.4], 0.5, 0.14, "z", 1, col=YEL)
    M.append(c("duct", [0, 2.11, -0.08], [0.72, 0.3, 0.6], DSTEEL, round=0.01))
    for k in range(4):
        M.append(c(f"dl{k}", [0, 2.2 - 0.07 * k, 0.22], [0.5, 0.03, 0.05], DK, mode="sub", round=0))
    M.append(rod("dp", [0, 2.26, -0.08], [0, 2.42, -0.08], 0.14, STEEL))
    M.append(rod("dpc", [0, 2.42, -0.08], [0, 2.46, -0.08], 0.18, DSTEEL))
    M.append(rod("dpi", [0, 2.4, -0.08], [0, 2.5, -0.08], 0.09, DK, mode="sub"))
    hazard(M, A, "hzd", [0, 2.02, 0.22], 0.5, 0.06, "z", 1) if False else None
    M.append(c("psb", [0.8, 1.4, 0], [0.7, 0.44, 0.8], STEEL, round=0.01))
    M.append(rod("psf", [0.8, 1.4, 0.36], [0.8, 1.4, 0.43], 0.12, DK, mode="sub"))
    for k in range(5):
        M.append(c(f"psg{k}", [0.8, 1.4 - 0.05 + 0.025 * k - 0.0, 0.4], [0.16, 0.012, 0.03], STEEL, mode="sub", round=0)) if False else None
    M.append(rod("psfan", [0.8, 1.4, 0.36], [0.8, 1.4, 0.375], 0.1, DSTEEL))
    for a in range(4):
        M.append(rod(f"psh{a}", [0.8 + 0.055 * math.cos(math.radians(45 + 90 * a)), 1.4 + 0.055 * math.sin(math.radians(45 + 90 * a)), 0.35], [0.8 + 0.055 * math.cos(math.radians(45 + 90 * a)), 1.4 + 0.055 * math.sin(math.radians(45 + 90 * a)), 0.4], 0.03, DK, mode="sub"))
    for sx in (-1, 1):
        M.append(c(f"psp{sx}", [0.8 + 0.25 * sx, 1.55, 0.4], [0.1, 0.12, 0.03], DSTEEL, round=0.004))
    for k in range(4):
        M.append(c(f"psr{k}", [0.5 + 0.2 * k, 1.5, -0.4], [0.1, 0.2, 0.03], DK, mode="sub", round=0))
    M.append(c("psl", [1.15, 1.42, 0], [0.04, 0.28, 0.5], DK, mode="sub", round=0))
    M.append(c("psl2", [0.45, 1.42, 0], [0.04, 0.28, 0.5], DK, mode="sub", round=0))
    # cables: front run on the column joint, over the top; rear drops; side hose
    sp = [(-0.4, 0.28, 0.505), (-0.4, 1.47, 0.505), (-0.4, 1.47, 0.1), (-0.5, 1.47, 0.1)]
    K += cable("cf", [(-0.4, 0.28, 0.505), (-0.4, 1.47, 0.505)], 0.035, RUB)
    K += cable("cf2", [(-0.4, 1.47, 0.505), (-0.4, 1.47, -0.1)], 0.035, RUB)
    K += cable("cg", [(0.4, 0.28, 0.505), (0.4, 1.21, 0.505), (0.58, 1.21, 0.505), (0.58, 1.21, 0.38)], 0.035, RUB)
    for k, yy in enumerate((0.45, 0.9, 1.35)):
        M.append(c(f"clf{k}", [-0.4, yy, 0.5], [0.12, 0.05, 0.07], STEEL, round=0.004))
    for k, yy in enumerate((0.45, 0.9)):
        M.append(c(f"clg{k}", [0.4, yy, 0.5], [0.12, 0.05, 0.07], STEEL, round=0.004))
    for k, (x, y0) in enumerate(((-1.0, 0.3), (-0.6, 0.56), (0.2, 0.82), (0.6, 0.56), (1.0, 0.3))):
        K += cable(f"cr{k}", [(x, y0, -0.46), (x, y0, -0.6), (x, 0.2, -0.6)], 0.03, RUB if k % 2 else "#4a3a2a")
        M.append(c(f"clr{k}", [x, (y0 + 0.2) / 2, -0.55], [0.1, 0.05, 0.1], STEEL, round=0.004)) if False else None
    K += cable("ct", [(0.0, 2.1, 0.38), (0.0, 2.1, 0.5)], 0.03, RUB) if False else []
    return module([("Metal", 0.55, 0.3, M), ("Plastic", 0.45, 0, P), ("Wood", 0.8, 0, W), ("Accent", 0.6, 0.1, A), ("Cable", 0.7, 0, K)])


# ================================================================ generator
def generator():
    M, P, A, K = [], [], [], []
    # skid rails and cross members
    for sz in (-1, 1):
        M.append(c(f"rail{sz}", [0, 0.06, 0.4 * sz], [2.0, 0.12, 0.12], DSTEEL, round=0.006))
        M.append(c(f"railc{sz}", [0, 0.06, 0.4 * sz], [1.9, 0.06, 0.14], DK, mode="sub", round=0))
        for k in range(5):
            M.append(c(f"rb{sz}{k}", [-0.9 + 0.45 * k, 0.12, 0.46 * sz], [0.08, 0.04, 0.02], STEEL, round=0.002)) if False else None
    for x in (-0.9, 0.0, 0.9):
        M.append(c(f"xm{x}", [x, 0.06, 0], [0.12, 0.12, 0.7], DSTEEL, round=0.006))
    # fuel tank (red-brown)
    P.append(c("tank", [0, 0.245, 0], [1.7, 0.27, 0.86], RB, round=0.01))
    P.append(c("tgw", [0.45, 0.27, 0.43], [0.06, 0.16, 0.03], DK, mode="sub", round=0))
    M.append(rod("tcap", [-0.62, 0.27, 0.4], [-0.62, 0.27, 0.5], 0.055, STEEL))
    M.append(c("tcs", [-0.62, 0.27, 0.5], [0.07, 0.015, 0.02], DK, mode="sub", round=0))
    M.append(rod("tdr", [0.75, 0.15, 0.4], [0.75, 0.15, 0.47], 0.03, DSTEEL))
    hazard(P, A, "hzt", [-0.15, 0.245, 0.43], 0.5, 0.12, "z", 1)
    P.append(c("tgr", [0.0, 0.245, -0.43], [0.4, 0.1, 0.03], DK, mode="sub", round=0))
    P.append(c("tgr2", [0.65, 0.245, -0.43], [0.3, 0.1, 0.03], DK, mode="sub", round=0))
    for sx in (-1, 1):
        P.append(c(f"tgx{sx}", [0.85 * sx, 0.245, 0], [0.04, 0.12, 0.5], DK, mode="sub", round=0))
    # canopy (warm yellow)
    P.append(c("can", [0, 0.69, 0], [1.9, 0.64, 0.8], WYEL, round=0.012))
    P.append(c("cseam", [0, 0.382, 0.4], [1.92, 0.012, 0.03], DK, mode="sub", round=0))
    # front doors: recess + steel door with louvres, hinge, latch
    for i, (xc, w) in enumerate(((-0.52, 0.8), (0.12, 0.4))):
        P.append(c(f"fr{i}", [xc, 0.69, 0.4], [w, 0.5, 0.05], DK, mode="sub", round=0))
        M.append(c(f"fd{i}", [xc, 0.69, 0.392], [w - 0.03, 0.47, 0.03], STEEL, round=0.004))
        for k in range(4):
            M.append(c(f"fl{i}{k}", [xc - 0.04, 0.8 - 0.07 * k, 0.4], [w * 0.5, 0.025, 0.05], DK, mode="sub", round=0))
        M.append(c(f"lt{i}", [xc + w / 2 - 0.08, 0.62, 0.42], [0.06, 0.12, 0.04], DSTEEL, round=0.004))
        M.append(c(f"lk{i}", [xc + w / 2 - 0.08, 0.62, 0.435], [0.015, 0.03, 0.03], DK, mode="sub", round=0))
        for yy in (0.5, 0.88):
            M.append(c(f"hn{i}{yy}", [xc - w / 2 + 0.02, yy, 0.41], [0.05, 0.1, 0.04], DSTEEL, round=0.004))
    # control panel
    P.append(c("cpr", [0.725, 0.69, 0.4], [0.3, 0.5, 0.05], DK, mode="sub", round=0))
    P.append(c("cpp", [0.725, 0.69, 0.392], [0.27, 0.47, 0.03], CREAM, round=0.004))
    for k, gx in enumerate((0.665, 0.785)):
        P.append(rod(f"gd{k}", [gx, 0.82, 0.39], [gx, 0.82, 0.42], 0.045, DK, mode="sub"))
        A.append(rod(f"gn{k}", [gx, 0.82, 0.385], [gx, 0.82, 0.396], 0.03, ORG)) if False else None
    for k in range(3):
        P.append(c(f"sw{k}", [0.65 + 0.075 * k, 0.69, 0.4], [0.035, 0.07, 0.03], DK, mode="sub", round=0))
        M.append(c(f"swk{k}", [0.65 + 0.075 * k, 0.69, 0.41], [0.03, 0.04, 0.03], DSTEEL, round=0.004))
    for k in range(3):
        A.append(c(f"cled{k}", [0.65 + 0.075 * k, 0.76, 0.41], [0.04, 0.025, 0.025], [YEL, ORG, "#59a65c"][k], round=0.003))
    M.append(rod("esc", [0.725, 0.56, 0.4], [0.725, 0.56, 0.425], 0.05, YEL))
    A.append(rod("esb", [0.725, 0.56, 0.42], [0.725, 0.56, 0.45], 0.035, RED))
    P.append(c("kp", [0.725, 0.64, 0.4], [0.2, 0.035, 0.03], DK, mode="sub", round=0))
    # left end: radiator grille
    P.append(c("rad", [-0.95, 0.69, 0], [0.05, 0.46, 0.6], DK, mode="sub", round=0))
    M.append(c("radp", [-0.94, 0.69, 0], [0.03, 0.44, 0.58], DSTEEL, round=0.003))
    for k in range(7):
        M.append(c(f"rf{k}", [-0.94, 0.5 + 0.06 * k, 0], [0.06, 0.028, 0.5], DK, mode="sub", round=0))
    # right end: intake louvres + junction box with glands
    for k in range(5):
        P.append(c(f"il{k}", [0.95, 0.5 + 0.09 * k, -0.15], [0.06, 0.035, 0.34], DK, mode="sub", round=0))
    M.append(c("jb", [1.0, 0.56, 0.2], [0.1, 0.22, 0.26], STEEL, round=0.006))
    for k in range(2):
        M.append(rod(f"gl{k}", [1.03, 0.56 + 0.06 * (k * 2 - 1), 0.2 + 0.07 * (k * 2 - 1)], [1.16, 0.56 + 0.06 * (k * 2 - 1), 0.2 + 0.07 * (k * 2 - 1)], 0.035, DSTEEL))
    K += cable("jc", [(1.16, 0.5, 0.13), (1.22, 0.5, 0.13), (1.22, 0.3, 0.13)], 0.03, RUB)
    M.append(c("jbs", [1.055, 0.56, 0.2], [0.02, 0.12, 0.16], DK, mode="sub", round=0))
    # rear: three access doors, vent, hazard, data plate
    for i, xc in enumerate((-0.62, 0.0, 0.62)):
        P.append(c(f"br{i}", [xc, 0.69, -0.4], [0.5, 0.5, 0.05], DK, mode="sub", round=0))
        M.append(c(f"bd{i}", [xc, 0.69, -0.392], [0.47, 0.47, 0.03], STEEL, round=0.004))
        M.append(c(f"bh{i}", [xc + 0.14, 0.69, -0.42], [0.05, 0.14, 0.03], DSTEEL, round=0.004))
        for k in range(3):
            M.append(c(f"bl{i}{k}", [xc - 0.05, 0.8 - 0.06 * k, -0.4], [0.24, 0.025, 0.05], DK, mode="sub", round=0))
    P.append(c("bdp", [0.0, 0.43, -0.4], [0.2, 0.06, 0.03], DK, mode="sub", round=0))
    hazard(P, A, "hzb", [-0.62, 0.43, -0.4], 0.4, 0.06, "z", -1, col=ORG, pitch=0.08)
    # top: lifting lugs, vents, silencer, stack
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"lug{sx}{sz}", [0.78 * sx, 1.06, 0.28 * sz], [0.16, 0.12, 0.07], ORG if False else DSTEEL, round=0.006))
            M.append(rod(f"lh{sx}{sz}", [0.78 * sx, 1.07, 0.28 * sz - 0.06], [0.78 * sx, 1.07, 0.28 * sz + 0.06], 0.032, DK, mode="sub"))
    for k in range(4):
        P.append(c(f"tv{k}", [0.35 + 0.1 * k, 1.01, 0.1], [0.04, 0.05, 0.4], DK, mode="sub", round=0))
    M.append(rod("sil", [-0.6, 1.13, -0.12], [0.1, 1.13, -0.12], 0.12, DSTEEL))
    for k, x in enumerate((-0.5, -0.25, 0.0)):
        M.append(rod(f"sb{k}", [x - 0.02, 1.13, -0.12], [x + 0.02, 1.13, -0.12], 0.133, STEEL))
    M.append(rod("sev", [0.1, 1.13, -0.12], [0.16, 1.13, -0.12], 0.07, DK, mode="sub"))
    for x in (-0.45, -0.05):
        M.append(c(f"sad{x}", [x, 1.04, -0.12], [0.12, 0.08, 0.2], DSTEEL, round=0.004))
    M.append(rod("stk", [-0.45, 1.2, -0.12], [-0.45, 1.46, -0.12], 0.05, DSTEEL))
    M.append(rod("stc", [-0.45, 1.46, -0.12], [-0.45, 1.5, -0.12], 0.08, STEEL))
    M.append(c("stcl", [-0.45, 1.3, -0.12], [0.12, 0.05, 0.12], STEEL, round=0.004)) if False else None
    return module([("Metal", 0.55, 0.4, M), ("Plastic", 0.5, 0, P), ("Accent", 0.6, 0.1, A), ("Cable", 0.7, 0, K)])


# ================================================================ power box
def power_box():
    M, P, A, C, K = [], [], [], [], []
    C.append(c("plinth", [0, 0.1, 0], [0.98, 0.2, 0.68], CONC, round=0.012))
    for sx in (-1, 1):
        C.append(rod(f"pe{sx}", [0.25 * sx, 0.1, 0.2], [0.25 * sx, 0.1, 0.4], 0.055, DK, mode="sub"))
    for sx in (-1, 1):
        C.append(c(f"pj{sx}", [0.35 * sx, 0.06, -0.34], [0.14, 0.05, 0.03], DK, mode="sub", round=0))
        C.append(c(f"pg{sx}", [0.49 * sx, 0.1, 0.12], [0.03, 0.09, 0.2], DK, mode="sub", round=0))
    # cabinet, roof
    M.append(c("cab", [0, 0.75, 0], [0.8, 1.12, 0.5], FBLUE, round=0.008))
    M.append(c("roof", [0, 1.335, 0], [0.9, 0.06, 0.6], DSTEEL, round=0.01))
    M.append(c("roofg", [0, 1.31, 0.3], [0.92, 0.014, 0.03], DK, mode="sub", round=0))
    for k in range(4):
        M.append(c(f"rv{k}", [-0.3 + 0.2 * k, 1.365, 0], [0.04, 0.03, 0.3], DK, mode="sub", round=0))
    # door: perimeter seams
    for nm, at, sz in (("dt", [0, 1.27, 0.25], [0.7, 0.012, 0.03]), ("db", [0, 0.27, 0.25], [0.7, 0.012, 0.03]), ("dl", [-0.35, 0.77, 0.25], [0.012, 1.0, 0.03]), ("dr", [0.35, 0.77, 0.25], [0.012, 1.0, 0.03])):
        M.append(c(nm, at, sz, DK, mode="sub", round=0))
    M.append(c("dpan", [0.0, 0.77, 0.262], [0.66, 0.96, 0.012], "#a2b5c4", round=0.003))
    # meter window with dials
    M.append(c("mw", [0, 1.08, 0.25], [0.5, 0.24, 0.06], DK, mode="sub", round=0))
    P.append(c("mp", [0, 1.08, 0.232], [0.46, 0.2, 0.02], CREAM, round=0.003))
    for sx in (-1, 1):
        P.append(rod(f"md{sx}", [0.12 * sx, 1.08, 0.234], [0.12 * sx, 1.08, 0.26], 0.065, DK, mode="sub"))
        A.append(rod(f"mn{sx}", [0.12 * sx, 1.08, 0.222], [0.12 * sx, 1.08, 0.238], 0.05, ORG if sx > 0 else YEL))
    P.append(c("ms", [0.0, 1.08, 0.234], [0.1, 0.07, 0.04], DK, mode="sub", round=0))
    A.append(c("msl", [0.0, 1.08, 0.222], [0.07, 0.04, 0.02], "#59a65c", round=0.002))
    # hinges, hasp, padlock
    for yy in (0.4, 0.77, 1.15):
        M.append(rod(f"hn{yy}", [-0.372, yy - 0.07, 0.262], [-0.372, yy + 0.07, 0.262], 0.03, DSTEEL))
        M.append(c(f"hl{yy}", [-0.34, yy, 0.266], [0.08, 0.12, 0.014], DSTEEL, round=0.003))
    M.append(c("hasp", [0.3, 0.77, 0.272], [0.06, 0.24, 0.03], DSTEEL, round=0.004))
    M.append(c("hasp2", [0.3, 0.77, 0.272], [0.03, 0.14, 0.04], DK, mode="sub", round=0))
    A.append(c("padl", [0.3, 0.64, 0.29], [0.08, 0.09, 0.05], YEL, round=0.006))
    A.append(c("padk", [0.3, 0.63, 0.318], [0.015, 0.03, 0.02], DK, mode="sub", round=0))
    # louvres and warning plate
    for k in range(5):
        M.append(c(f"lv{k}", [-0.05, 0.37 + 0.055 * k, 0.26], [0.4, 0.025, 0.05], DK, mode="sub", round=0))
    hazard(M, A, "hzw", [-0.05, 0.62, 0.262], 0.4, 0.13, "z", 1, depth=0.018, pitch=0.1)
    M.append(c("wpl", [0.0, 0.91, 0.262], [0.3, 0.07, 0.03], DK, mode="sub", round=0))
    # right side: junction box and conduits to ground
    M.append(c("jbx", [0.43, 0.8, 0.0], [0.08, 0.3, 0.3], STEEL, round=0.006))
    M.append(c("jbs", [0.475, 0.8, 0.0], [0.02, 0.2, 0.2], DK, mode="sub", round=0))
    for k in range(3):
        M.append(bolt(f"jbb{k}", [0.475, 0.7 + 0.1 * k, 0.12], [1, 0, 0], 0.02, 0.012, DSTEEL)) if False else None
    for k, zz in enumerate((-0.07, 0.07)):
        K += []
        M += cable(f"ce{k}", [(0.47, 0.8 + 0.0, zz), (0.55, 0.8, zz), (0.55, 0.03, zz)], 0.045, STEEL)
    M.append(c("cc1", [0.55, 0.5, 0], [0.14, 0.06, 0.22], DSTEEL, round=0.004)) if False else None
    for yy in (0.25, 0.55):
        M.append(c(f"ccl{yy}", [0.55, yy, 0], [0.12, 0.05, 0.22], DSTEEL, round=0.004))
    # left side: hazard recess, vent slots
    hazard(M, A, "hzl", [-0.4, 0.6, 0.0], 0.34, 0.14, "x", -1, col=YEL, depth=0.02, pitch=0.1)
    for k in range(6):
        M.append(c(f"lvl{k}", [-0.4, 0.9 + 0.045 * k, 0.0], [0.04, 0.025, 0.3], DK, mode="sub", round=0))
    # rear: access panel, bolts, two riser conduits
    M.append(c("rp", [0, 0.75, -0.25], [0.5, 0.6, 0.05], DK, mode="sub", round=0))
    M.append(c("rpp", [0, 0.75, -0.245], [0.46, 0.56, 0.03], "#a2b5c4", round=0.003))
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.append(bolt(f"rb{sx}{sy}", [0.19 * sx, 0.75 + 0.24 * sy, -0.26], [0, 0, -1], 0.022, 0.016, DSTEEL))
    for k in range(4):
        M.append(c(f"rv2{k}", [0, 0.66 + 0.06 * k, -0.26], [0.2, 0.025, 0.05], DK, mode="sub", round=0))
    for sx in (-1, 1):
        M += cable(f"ri{sx}", [(0.25 * sx, 0.0, -0.32), (0.25 * sx, 1.2, -0.32), (0.25 * sx, 1.2, -0.22)], 0.05, STEEL)
        for yy in (0.35, 0.7, 1.05):
            M.append(c(f"rc{sx}{yy}", [0.25 * sx, yy, -0.29], [0.13, 0.05, 0.1], DSTEEL, round=0.004))
    return module([("Metal", 0.55, 0.4, M), ("Concrete", 0.9, 0, C), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


T = {"tech_server_stack": stack, "tech_generator": generator, "tech_power_box": power_box}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = ROOT / "cyberpunk" / "props" / "tech" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
