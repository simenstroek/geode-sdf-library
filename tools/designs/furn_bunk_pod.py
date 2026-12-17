"""Cyberpunk: bunk pod, ramen cart stall, vending machine.
python tools/designs/furn_bunk_pod.py [furn_bunk_pod street_noodle_stall street_vending_machine]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, MINT, SAND, BROTH, MILK, CORAL, BLUE = "#d9bd8a", "#9fd1c9", "#e9d9a6", "#d89a3c", "#efe3bd", "#d9694f", "#6aa3d0"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


REC = "#cdc6ae"


def sharp(o):
    o["blend"] = 0
    if o.get("mode") == "sub" and o.get("brush") == "cube" and sorted(o["size"])[1] >= 0.25:
        o["color"] = REC          # big cuts show a light recess floor, only slots are black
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


def hazard(cut, A, nm, axis, s, face, u0, u1, v, h, pitch=0.1, depth=0.04):
    """slanted dashes cut into a face (axis z or x, outward normal s = +1/-1), orange fill just below the surface"""
    for k in range(int(round((u1 - u0) / pitch))):
        u = u0 + pitch / 2 + pitch * k
        if axis == "z":
            cut.append(c(f"{nm}c{k}", [u, v, face], [0.05, h * 0.85, depth], DK, mode="sub", rotate=[0, 0, 45], round=0))
            A.append(c(f"{nm}a{k}", [u, v, face - s * 0.011], [0.04, h * 0.7, 0.02], ORG, rotate=[0, 0, 45], round=0))
        else:
            cut.append(c(f"{nm}c{k}", [face, v, u], [depth, h * 0.85, 0.05], DK, mode="sub", rotate=[45, 0, 0], round=0))
            A.append(c(f"{nm}a{k}", [face - s * 0.011, v, u], [0.02, h * 0.7, 0.04], ORG, rotate=[45, 0, 0], round=0))


def bz(n, x, y, z0, s, r=0.022, h=0.02, col=STEEL):
    return rod(n, [x, y, z0 - s * 0.005], [x, y, z0 + s * h], r, col)


def bx(n, x0, y, z, s, r=0.022, h=0.02, col=STEEL):
    return rod(n, [x0 - s * 0.005, y, z], [x0 + s * h, y, z], r, col)


# ============================================================ bunk pod (long side faces +Z)
def bunk():
    P, T, M, W, A = [], [], [], [], []
    P.append(c("shell", [0, 1.05, 0], [2.2, 1.9, 1.0], CREAM, round=0.012))
    for nm, cy in (("lo", 0.625), ("up", 1.525)):
        P.append(c(nm + "cav", [0, cy, 0.075], [1.9, 0.65, 0.95], DK, mode="sub", round=0))
    for k in range(9):                                            # vent slots in the band between the two frames
        P.append(c(f"vs{k}", [-0.8 + 0.2 * k, 1.075, 0.5], [0.13, 0.05, 0.12], DK, mode="sub", round=0))
    for nm, fl in (("lo", 0.3), ("up", 1.2)):
        P.append(c(nm + "nich", [-0.35, fl + 0.4, -0.4], [0.5, 0.18, 0.1], DK, mode="sub", round=0))
        A.append(c(nm + "lamp", [-0.35, fl + 0.4, -0.43], [0.44, 0.05, 0.03], ORG, round=0))
    # right end: ladder pocket with chunky steel rungs in a teal frame
    P.append(c("lpk", [1.1, 1.0, 0.1], [0.2, 1.55, 0.5], DK, mode="sub", round=0))
    T.append(grp("lfr", [0, 0, 0], [c("lfo", [1.11, 1.0, 0.1], [0.06, 1.75, 0.7], TEAL, round=0.01),
                                    c("lfi", [1.11, 1.0, 0.1], [0.2, 1.55, 0.5], DK, mode="sub", round=0)]))
    for k in range(7):
        M.append(rod(f"rung{k}", [1.02, 0.33 + 0.22 * k, -0.16], [1.02, 0.33 + 0.22 * k, 0.36], 0.035, STEEL))
    hazard(P, A, "hxr", "x", 1, 1.1, -0.44, -0.26, 0.55, 0.12)
    # left end: recessed vent panel above the bin
    P.append(c("lpan", [-1.1, 1.3, 0.0], [0.04, 0.9, 0.7], DK, mode="sub", round=0))
    for k in range(6):
        P.append(c(f"lvs{k}", [-1.1, 1.0 + 0.1 * k, 0.0], [0.1, 0.04, 0.5], DK, mode="sub", round=0))
    hazard(P, A, "hxl", "x", -1, -1.1, -0.4, 0.4, 1.8, 0.1)
    # rear: recessed panels, vent slots, hazard band
    P.append(c("rp1", [-0.15, 1.55, -0.5], [0.5, 0.5, 0.04], DK, mode="sub", round=0))
    for k in range(4):
        P.append(c(f"rvs{k}", [-0.3 + 0.13 * k, 1.55, -0.5], [0.07, 0.36, 0.1], DK, mode="sub", round=0))
    P.append(c("rp2", [-0.15, 0.7, -0.5], [0.5, 0.4, 0.04], DK, mode="sub", round=0))
    hazard(P, A, "hzr", "z", -1, -0.5, -0.4, 0.4, 0.3, 0.1)
    # interior fit-out of both cells
    for nm, fl in (("lo", 0.3), ("up", 1.2)):
        W.append(c(nm + "brd", [0, fl + 0.01, 0.045], [1.92, 0.06, 0.89], PLY, round=0.004))
        for k in (-1, 0, 1):
            W.append(c(f"{nm}bs{k}", [0.5 * k, fl + 0.025, 0.49], [0.16, 0.02, 0.04], DK, mode="sub", round=0))
        P.append(c(nm + "mat", [0, fl + 0.095, 0.03], [1.82, 0.12, 0.82], SAND, round=0.025))
        P.append(c(nm + "pil", [-0.62, fl + 0.19, 0.03], [0.42, 0.1, 0.55], MINT, round=0.04))
        P.append(c(nm + "bla", [0.38, fl + 0.17, 0.03], [1.0, 0.04, 0.84], CORAL, round=0.01))
        for k in range(2):
            P.append(c(f"{nm}fold{k}", [0.1 + 0.4 * k, fl + 0.19, 0.03], [0.02, 0.02, 0.8], DK, mode="sub", round=0))
        M.append(c(nm + "cp", [0.94, fl + 0.42, 0.2], [0.04, 0.3, 0.34], STEEL, round=0.006))
        for k in range(3):
            M.append(c(f"{nm}cps{k}", [0.95, fl + 0.34 + 0.07 * k, 0.15], [0.1, 0.03, 0.2], DK, mode="sub", round=0))
        A.append(rod(nm + "btn", [0.925, fl + 0.5, 0.33], [0.895, fl + 0.5, 0.33], 0.025, ORG))
    # teal moulded frames
    for nm, cy in (("lo", 0.625), ("up", 1.525)):
        T.append(grp(nm + "fr", [0, 0, 0], [c(nm + "fo", [0, cy, 0.52], [2.12, 0.79, 0.08], TEAL, round=0.01),
                                           c(nm + "fi", [0, cy, 0.52], [1.9, 0.65, 0.2], DK, mode="sub", round=0)]))
        for sx in (-1, 1):
            for dy in (-0.3, 0.3):
                M.append(bz(f"{nm}fb{sx}{dy}", 1.005 * sx, cy + dy, 0.55, 1))
    # plinth with fork slots, hazard band
    M.append(c("plinth", [-0.155, 0.06, 0], [2.59, 0.12, 1.04], DSTEEL, round=0.008))
    for x in (-0.7, 0.55):
        M.append(c(f"fk{x}", [x, 0.04, 0], [0.4, 0.08, 1.2], DK, mode="sub", round=0))
    hazard(M, A, "hp", "z", 1, 0.52, -0.3, 0.2, 0.07, 0.08)
    hazard(M, A, "hq", "z", 1, 0.52, 0.8, 1.1, 0.07, 0.08)
    # roof cap, vents, ribs, cable duct
    M.append(c("cap", [0, 2.02, 0], [2.24, 0.04, 1.04], STEEL, round=0.006))
    for k in range(6):
        M.append(c(f"rvt{k}", [-0.4 + 0.16 * k, 2.02, 0.15], [0.08, 0.06, 0.5], DK, mode="sub", round=0))
    for sx in (-1, 1):
        T.append(grp(f"rib{sx}", [0, 0, 0], [c(f"ribb{sx}", [0.75 * sx, 2.07, 0], [0.3, 0.08, 0.9], TEAL, round=0.008)] +
                     [c(f"ribs{sx}{k}", [0.75 * sx, 2.09, 0.25 * k], [0.2, 0.04, 0.12], DK, mode="sub", round=0) for k in (-1, 0, 1)]))
    M.append(c("duct", [0, 2.07, -0.35], [1.6, 0.1, 0.14], STEEL, round=0.008))
    # rear: teal cable trunk with windows, steel service hatch
    T.append(grp("trunk", [0, 0, 0], [c("trk", [-0.75, 1.05, -0.54], [0.16, 1.86, 0.12], TEAL, round=0.008)] +
                 [c(f"trw{k}", [-0.75, 0.5 + 0.4 * k, -0.6], [0.1, 0.2, 0.1], DK, mode="sub", round=0) for k in range(4)]))
    M.append(c("hatch", [0.55, 1.1, -0.52], [0.7, 0.6, 0.05], STEEL, round=0.006))
    for k in range(6):
        M.append(c(f"hs{k}", [0.35 + 0.08 * k, 1.1, -0.55], [0.04, 0.3, 0.08], DK, mode="sub", round=0))
    for sx in (-1, 1):
        for dy in (-0.25, 0.25):
            M.append(bz(f"hb{sx}{dy}", 0.55 + 0.3 * sx, 1.1 + dy, -0.545, -1))
    # storage bin on the left end, banded in steel
    P.append(c("bin", [-1.25, 0.365, 0], [0.3, 0.51, 0.9], MINT, round=0.012))
    P.append(c("binl", [-1.25, 0.55, 0], [0.28, 0.02, 0.88], DK, mode="sub", round=0))
    P.append(c("binh", [-1.25, 0.46, 0.45], [0.2, 0.07, 0.1], DK, mode="sub", round=0))
    for k in range(4):
        P.append(c(f"bv{k}", [-1.4, 0.22 + 0.08 * k, 0], [0.08, 0.04, 0.4], DK, mode="sub", round=0))
    for sz in (-1, 1):
        M.append(c(f"bb{sz}", [-1.25, 0.365, 0.3 * sz], [0.33, 0.54, 0.12], STEEL, round=0.006))
        M.append(c(f"bbs{sz}", [-1.41, 0.4, 0.3 * sz], [0.06, 0.2, 0.06], DK, mode="sub", round=0))
        M.append(bx(f"bbb{sz}", -1.415, 0.55, 0.3 * sz, -1))
    return module([("Plastic", 0.5, 0, P), ("Paint", 0.5, 0.2, T), ("Metal", 0.5, 0.85, M), ("Wood", 0.75, 0, W), ("Accent", 0.6, 0.1, A)])


# ============================================================ ramen cart (customer side +Z, long axis x)
def noodle():
    M, T, W, P, A = [], [], [], [], []
    # chassis, axle, wheels, front legs
    M.append(c("chas", [0, 0.4, 0], [2.5, 0.12, 0.96], DSTEEL))
    for k in range(5):
        M.append(c(f"cs{k}", [-0.8 + 0.4 * k, 0.4, -0.48], [0.14, 0.05, 0.06], DK, mode="sub", round=0))
    hazard(M, A, "hc", "z", 1, 0.48, 0.0, 0.8, 0.4, 0.1)
    M.append(rod("axle", [-0.85, 0.3, -0.63], [-0.85, 0.3, 0.63], 0.045, STEEL))
    for sz in (-1, 1):
        z0 = 0.58 * sz
        M.append(rod(f"wh{sz}", [-0.85, 0.3, z0 - 0.06], [-0.85, 0.3, z0 + 0.06], 0.3, DSTEEL, round=0.04))
        M.append(rod(f"hub{sz}", [-0.85, 0.3, z0 + sz * 0.03], [-0.85, 0.3, z0 + sz * 0.07], 0.14, DK, mode="sub"))
        M.append(rod(f"boss{sz}", [-0.85, 0.3, z0 + sz * 0.025], [-0.85, 0.3, z0 + sz * 0.055], 0.09, STEEL))
        for k in range(14):
            a = 2 * math.pi * k / 14
            M.append(c(f"tr{sz}{k}", [-0.85 + 0.3 * math.cos(a), 0.3 + 0.3 * math.sin(a), z0], [0.07, 0.05, 0.14], DK,
                       mode="sub", rotate=[0, 0, math.degrees(a)], round=0))
        for k in range(5):
            a = 2 * math.pi * k / 5
            M.append(bz(f"wb{sz}{k}", -0.85 + 0.115 * math.cos(a), 0.3 + 0.115 * math.sin(a), z0 + sz * 0.06, sz, 0.016, 0.015))
    for sz in (-1, 1):
        M.append(c(f"leg{sz}", [0.95, 0.19, 0.43 * sz], [0.14, 0.38, 0.12], STEEL, round=0.008))
        M.append(c(f"lg{sz}", [0.95, 0.2, 0.43 * sz], [0.2, 0.12, 0.06], DK, mode="sub", round=0))
        M.append(c(f"foot{sz}", [0.95, 0.02, 0.43 * sz], [0.3, 0.04, 0.22], DSTEEL, round=0.006))
    # push handle at the left end
    for sz in (-1, 1):
        M.append(c(f"ha{sz}", [-1.38, 0.7, 0.38 * sz], [0.34, 0.1, 0.1], STEEL, round=0.008))
    M.append(rod("hbar", [-1.5, 0.7, -0.43], [-1.5, 0.7, 0.43], 0.05, STEEL))
    # teal cabinet: door panels, open bay with shelf
    T.append(c("cab", [0, 0.695, 0], [2.5, 0.5, 1.0], TEAL, round=0.01))
    for x in (-0.9, -0.3):
        T.append(c(f"dp{x}", [x, 0.69, 0.5], [0.5, 0.34, 0.04], DTEAL, mode="sub", round=0))
    T.append(c("pull1", [-0.68, 0.69, 0.5], [0.04, 0.14, 0.08], DK, mode="sub", round=0))
    T.append(c("pull2", [-0.52, 0.69, 0.5], [0.04, 0.14, 0.08], DK, mode="sub", round=0))
    T.append(c("cav", [0.63, 0.69, 0.33], [1.12, 0.38, 0.48], DK, mode="sub", round=0))
    # rear recesses, vents, hazard
    T.append(c("rp1", [-0.7, 0.7, -0.5], [0.9, 0.34, 0.04], DTEAL, mode="sub", round=0))
    for k in range(5):
        T.append(c(f"rv{k}", [-1.0 + 0.15 * k, 0.7, -0.5], [0.06, 0.22, 0.1], DK, mode="sub", round=0))
    T.append(c("rp2", [0.8, 0.7, -0.5], [0.8, 0.34, 0.04], DTEAL, mode="sub", round=0))
    hazard(T, A, "hr", "z", -1, -0.5, -0.2, 0.35, 0.7, 0.2)
    # counter, pot wells (cut in both layers)
    M.append(c("ctr", [0, 0.97, 0.05], [2.6, 0.08, 1.2], STEEL, round=0.008))
    M.append(c("drip", [0, 1.0, 0.52], [2.3, 0.03, 0.04], DK, mode="sub", round=0))
    for x in (0.1, 0.55, 1.0):
        M.append(rod(f"wl{x}", [x, 0.84, -0.1], [x, 1.05, -0.1], 0.165, DK, mode="sub"))
        T.append(rod(f"wlt{x}", [x, 0.84, -0.1], [x, 1.05, -0.1], 0.165, DK, mode="sub"))
    for x in (0.1, 0.55, 1.0):
        M.append(rod(f"pot{x}", [x, 0.83, -0.1], [x, 1.2, -0.1], 0.15, STEEL))
        M.append(rod(f"fl{x}", [x, 1.0, -0.1], [x, 1.04, -0.1], 0.2, DSTEEL))
        for sx in (-1, 1):
            M.append(c(f"ph{x}{sx}", [x + 0.185 * sx, 1.12, -0.1], [0.08, 0.04, 0.1], DSTEEL, round=0.004))
    for x in (0.1, 0.55):
        M.append(rod(f"hol{x}", [x, 1.08, -0.1], [x, 1.3, -0.1], 0.125, DK, mode="sub"))
    A.append(rod("br1", [0.1, 1.07, -0.1], [0.1, 1.16, -0.1], 0.124, BROTH))
    A.append(rod("br2", [0.55, 1.07, -0.1], [0.55, 1.16, -0.1], 0.124, MILK))
    M.append(rod("lid", [1.0, 1.2, -0.1], [1.0, 1.24, -0.1], 0.17, STEEL))
    M.append(rod("knob", [1.0, 1.23, -0.1], [1.0, 1.3, -0.1], 0.035, DSTEEL))
    # bay interior: plywood shelf, bowl stacks, crates
    W.append(c("shf", [0.63, 0.69, 0.33], [1.14, 0.03, 0.46], PLY, round=0.004))
    for x, col in ((0.3, CREAM), (0.62, MINT), (0.94, SAND)):
        for i in range(4):
            P.append(rod(f"bw{x}{i}", [x, 0.7 + 0.045 * i, 0.33], [x, 0.75 + 0.045 * i, 0.33], 0.09 + 0.012 * (i % 2), col if i % 2 else CREAM))
    P.append(c("cr1", [0.4, 0.59, 0.33], [0.5, 0.14, 0.36], SAND, round=0.012))
    P.append(c("cr1i", [0.4, 0.635, 0.33], [0.42, 0.1, 0.28], DK, mode="sub", round=0))
    P.append(c("cr2", [0.97, 0.59, 0.33], [0.36, 0.14, 0.36], CORAL, round=0.012))
    P.append(c("cr2i", [0.97, 0.635, 0.33], [0.28, 0.1, 0.28], DK, mode="sub", round=0))
    P.append(c("cr2h", [0.97, 0.6, 0.51], [0.14, 0.04, 0.06], DK, mode="sub", round=0))
    # left work area: board, ingredient bin, spice tray
    W.append(c("brd", [-0.8, 1.025, 0.15], [0.7, 0.05, 0.4], PLY, round=0.006))
    for dx in (-0.2, 0.2):
        W.append(c(f"bh{dx}", [-0.8 + dx, 1.03, 0.15], [0.07, 0.08, 0.04], DK, mode="sub", round=0))
    P.append(c("bin", [-0.35, 1.105, -0.22], [0.3, 0.2, 0.3], MINT, round=0.01))
    P.append(c("bini", [-0.35, 1.14, -0.22], [0.26, 0.2, 0.26], DK, mode="sub", round=0))
    P.append(c("tray", [-1.05, 1.05, -0.22], [0.24, 0.1, 0.3], CREAM, round=0.008))
    for k in range(3):
        P.append(rod(f"sh{k}", [-1.05, 1.06, -0.32 + 0.1 * k], [-1.05, 1.12, -0.32 + 0.1 * k], 0.04, DK, mode="sub"))
    # posts, back panel, hood
    M.append(c("pl", [-1.2, 1.775, -0.45], [0.12, 1.55, 0.12], STEEL, round=0.008))
    M.append(c("pr", [-0.12, 2.195, -0.45], [0.12, 0.62, 0.12], STEEL, round=0.008))
    M.append(c("plr", [-1.2, 1.3, -0.39], [0.06, 0.3, 0.04], DK, mode="sub", round=0))
    A.append(c("plra", [-1.2, 1.3, -0.401], [0.05, 0.28, 0.02], ORG, round=0))
    M.append(c("bpn", [0.55, 1.35, -0.46], [1.5, 0.7, 0.08], STEEL, round=0.008))
    for x in (0.2, 0.9):
        M.append(c(f"bpr{x}", [x, 1.35, -0.42], [0.5, 0.4, 0.03], DK, mode="sub", round=0))
        for dx in (-0.2, 0.2):
            M.append(bz(f"bpb{x}{dx}", x + dx, 1.35 + 0.16, -0.42, 1, 0.02, 0.02))
            M.append(bz(f"bpc{x}{dx}", x + dx, 1.35 - 0.16, -0.42, 1, 0.02, 0.02))
    for sx in (-1, 1):
        M.append(c(f"hp{sx}", [0.55 + 0.67 * sx, 1.355, 0.22], [0.1, 0.7, 0.1], STEEL, round=0.008))
    T.append(c("hood", [0.55, 1.8, -0.1], [1.5, 0.22, 0.8], TEAL, round=0.01))
    T.append(c("hoodc", [0.55, 1.7, -0.1], [1.38, 0.12, 0.68], DK, mode="sub", round=0))
    hazard(T, A, "hh", "z", 1, 0.3, 0.0, 1.1, 1.84, 0.1)
    M.append(c("tier", [0.55, 1.995, -0.2], [1.0, 0.2, 0.6], STEEL, round=0.008))
    M.append(c("duct", [0.55, 2.32, -0.25], [0.4, 0.5, 0.4], STEEL, round=0.008))
    M.append(c("dcap", [0.55, 2.58, -0.25], [0.5, 0.06, 0.5], DSTEEL, round=0.006))
    for k in range(4):
        M.append(c(f"lv{k}", [0.55, 2.2 + 0.08 * k, -0.05], [0.28, 0.04, 0.06], DK, mode="sub", round=0))
        M.append(c(f"lw{k}", [0.35, 2.2 + 0.08 * k, -0.25], [0.06, 0.04, 0.28], DK, mode="sub", round=0))
        M.append(c(f"lx{k}", [0.75, 2.2 + 0.08 * k, -0.25], [0.06, 0.04, 0.28], DK, mode="sub", round=0))
    for k in range(5):
        M.append(c(f"tv{k}", [0.2 + 0.18 * k, 1.995, -0.2 + 0.0], [0.07, 0.12, 0.62], DK, mode="sub", round=0)) if False else None
    # sign frame and plate, cantilever arm with lantern
    M.append(c("beam", [-0.66, 2.5, -0.45], [1.2, 0.1, 0.12], STEEL, round=0.008))
    P.append(c("plate", [-0.66, 2.22, -0.45], [0.94, 0.5, 0.08], CREAM, round=0.006))
    A.append(rod("bowl", [-0.9, 2.22, -0.45], [-0.9, 2.22, -0.40], 0.15, ORG))
    for k in range(3):
        P.append(c(f"gl{k}", [-0.62 + 0.11 * k, 2.22, -0.41], [0.06, 0.3, 0.04], DK, mode="sub", round=0))
        A.append(c(f"gla{k}", [-0.62 + 0.11 * k, 2.22, -0.421], [0.045, 0.28, 0.02], ORG, round=0))
    P.append(c("gls", [-0.62 + 0.11, 2.4, -0.41], [0.3, 0.05, 0.04], DK, mode="sub", round=0))
    for sx in (-1, 1):
        M.append(bz(f"pb{sx}", -0.66 + 0.58 * sx if False else (-1.2 if sx < 0 else -0.12), 2.35, -0.39, 1, 0.02, 0.02))
    M.append(c("arm", [-1.2, 2.5, 0.05], [0.12, 0.1, 1.0], STEEL, round=0.008))
    M.append(c("armw", [-1.2, 2.5, 0.2], [0.16, 0.04, 0.3], DK, mode="sub", round=0))
    M.append(rod("hang", [-1.2, 2.4, 0.5], [-1.2, 2.47, 0.5], 0.05, STEEL))
    P.append(rod("lant", [-1.2, 2.0, 0.5], [-1.2, 2.4, 0.5], 0.14, ORG, round=0.05))
    for k in range(3):
        P.append(rod(f"lr{k}", [-1.2, 2.1 + 0.1 * k, 0.5], [-1.2, 2.13 + 0.1 * k, 0.5], 0.16, DK, mode="sub")) if False else None
        P.append(rod(f"lg{k}", [-1.2, 2.13 + 0.09 * k, 0.5], [-1.2, 2.16 + 0.09 * k, 0.5], 0.15, DK, mode="sub"))
    M.append(rod("lcap", [-1.2, 1.98, 0.5], [-1.2, 2.0, 0.5], 0.15, DSTEEL))
    M.append(rod("lcap2", [-1.2, 2.4, 0.5], [-1.2, 2.44, 0.5], 0.15, DSTEEL))
    # fold canopy: solid sloped sheet with grooves and a recessed hem
    T.append(grp("cano", [-0.675, 1.85, -0.05], [c("cs", [0, 0, 0], [1.05, 0.05, 1.0], TEAL, round=0.006)] +
                 [c(f"cg{k}", [-0.35 + 0.35 * k, 0.02, 0], [0.03, 0.02, 0.9], DK, mode="sub", round=0) for k in range(3)] +
                 [c("chm", [0, 0.02, 0.42], [0.94, 0.02, 0.1], DK, mode="sub", round=0)], rotate=[8, 0, 0]))
    A.append(grp("canoa", [-0.675, 1.85, -0.05], [c("hem", [0, 0.016, 0.42], [0.92, 0.012, 0.09], ORG, round=0)], rotate=[8, 0, 0]))
    return module([("Metal", 0.5, 0.85, M), ("Paint", 0.5, 0.2, T), ("Wood", 0.75, 0, W), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# ============================================================ vending machine (front +Z)
def vend():
    T, M, G, P, A = [], [], [], [], []
    T.append(c("body", [0, 1.01, 0], [1.0, 1.78, 0.8], TEAL, round=0.01))
    # window cavity, pocket, header recess, side panels, rear
    T.append(c("wcav", [-0.15, 1.2, 0.3], [0.58, 0.84, 0.4], DK, mode="sub", round=0))
    T.append(c("pcav", [-0.15, 0.5, 0.3], [0.5, 0.24, 0.4], DK, mode="sub", round=0))
    T.append(c("hdr", [0, 1.76, 0.4], [0.92, 0.15, 0.06], DK, mode="sub", round=0))
    for sx in (-1, 1):
        T.append(c(f"sp{sx}", [0.5 * sx, 1.0, 0.0], [0.04, 0.8, 0.55], DTEAL, mode="sub", round=0))
        for k in range(8):
            T.append(c(f"sv{sx}{k}", [0.5 * sx, 0.7 + 0.08 * k, 0.0], [0.1, 0.04, 0.4], DK, mode="sub", round=0))
    T.append(c("rrec", [0, 1.0, -0.4], [0.76, 1.2, 0.04], DTEAL, mode="sub", round=0))
    for k in range(8):
        T.append(c(f"rv{k}", [-0.35 + 0.1 * k, 1.78, -0.4], [0.05, 0.1, 0.1], DK, mode="sub", round=0))
    hazard(T, A, "hr", "z", -1, -0.4, -0.4, 0.4, 0.3, 0.1)
    # base, cap, corner guards
    M.append(c("base", [0, 0.07, 0], [1.04, 0.14, 0.84], DSTEEL, round=0.008))
    hazard(M, A, "hb", "z", 1, 0.42, -0.45, 0.45, 0.07, 0.1)
    M.append(c("cap", [0, 1.9, 0], [1.04, 0.05, 0.84], STEEL, round=0.006))
    for k in range(6):
        M.append(c(f"cv{k}", [-0.3 + 0.12 * k, 1.9, 0.1], [0.06, 0.07, 0.4], DK, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(c(f"cg{sx}{sz}", [0.49 * sx, 1.0, 0.39 * sz], [0.06, 1.74, 0.06], STEEL, round=0.006))
    # window: bezel, glass, shelves, products
    M.append(grp("bez", [0, 0, 0], [c("bzo", [-0.15, 1.2, 0.405], [0.66, 0.92, 0.04], STEEL, round=0.006),
                                   c("bzi", [-0.15, 1.2, 0.405], [0.58, 0.84, 0.2], DK, mode="sub", round=0)]))
    G.append(c("glass", [-0.15, 1.2, 0.36], [0.6, 0.86, 0.02], "#8fc4d4", round=0.003))
    for ys in (0.92, 1.12, 1.32, 1.52):                       # clear openings in the glass at each product row
        G.append(c(f"gw{ys}", [-0.15, ys + 0.1, 0.36], [0.48, 0.17, 0.08], DK, mode="sub", round=0))
    cols = [ORG, MINT, CREAM, CORAL, BLUE, SAND]
    for r, ys in enumerate((0.92, 1.12, 1.32, 1.52)):
        M.append(c(f"sh{r}", [-0.15, ys, 0.23], [0.58, 0.02, 0.22], DSTEEL, round=0.004))
        for k in range(5):
            x = -0.38 + 0.115 * k
            h = 0.15 if (r + k) % 2 else 0.17
            if (r + 2 * k) % 3 == 0:
                P.append(rod(f"pr{r}{k}", [x, ys + 0.005, 0.23], [x, ys + 0.005 + h, 0.23], 0.045, cols[(r + k) % 6], round=0.1))
            else:
                P.append(c(f"pr{r}{k}", [x, ys + 0.005 + h / 2, 0.23], [0.1, h, 0.16], cols[(r + k) % 6], round=0.02))
    # dispense pocket: bezel and flap
    M.append(grp("pbz", [0, 0, 0], [c("pbo", [-0.15, 0.5, 0.405], [0.58, 0.32, 0.04], STEEL, round=0.006),
                                   c("pbi", [-0.15, 0.5, 0.405], [0.5, 0.24, 0.2], DK, mode="sub", round=0)]))
    M.append(c("flap", [-0.15, 0.49, 0.33], [0.46, 0.2, 0.03], DSTEEL, rotate=[-18, 0, 0], round=0.004))
    M.append(rod("hing", [-0.38, 0.61, 0.3], [0.08, 0.61, 0.3], 0.02, STEEL))
    # right column: keypad, coin plate, card reader
    P.append(c("kp", [0.325, 1.3, 0.425], [0.25, 0.5, 0.08], CREAM, round=0.01))
    for i in range(3):
        for j in range(4):
            x, y = 0.325 + 0.07 * (i - 1), 1.17 + 0.07 * j
            P.append(c(f"kc{i}{j}", [x, y, 0.465], [0.055, 0.055, 0.04], DK, mode="sub", round=0))
            P.append(c(f"kk{i}{j}", [x, y, 0.452], [0.04, 0.04, 0.016], MINT if j else SAND, round=0.004))
    P.append(c("dsp", [0.325, 1.5, 0.465], [0.19, 0.07, 0.04], DK, mode="sub", round=0))
    A.append(c("dspa", [0.325, 1.5, 0.453], [0.18, 0.06, 0.016], ORG, round=0))
    M.append(c("coin", [0.325, 0.93, 0.415], [0.25, 0.2, 0.05], STEEL, round=0.006))
    M.append(c("cslot", [0.325, 0.98, 0.44], [0.08, 0.03, 0.06], DK, mode="sub", round=0))
    A.append(rod("ret", [0.4, 0.88, 0.43], [0.4, 0.88, 0.455], 0.025, ORG))
    M.append(c("card", [0.325, 0.7, 0.415], [0.25, 0.18, 0.05], STEEL, round=0.006))
    M.append(c("cardslot", [0.325, 0.72, 0.44], [0.14, 0.03, 0.05], DK, mode="sub", round=0))
    # header plate with glyph bars
    P.append(c("hp", [0, 1.76, 0.3875], [0.9, 0.13, 0.045], CREAM, round=0.004))
    for k in range(5):
        P.append(c(f"hg{k}", [-0.3 + 0.12 * k, 1.76, 0.41], [0.04, 0.09, 0.04], DK, mode="sub", round=0))
        A.append(c(f"hga{k}", [-0.3 + 0.12 * k, 1.76, 0.4], [0.03, 0.08, 0.012], ORG, round=0))
    # rear service door, latches, cable gland
    M.append(c("door", [0, 1.0, -0.41], [0.7, 1.1, 0.04], STEEL, round=0.006))
    for k in range(6):
        M.append(c(f"dv{k}", [-0.2 + 0.08 * k, 1.25, -0.44], [0.04, 0.4, 0.06], DK, mode="sub", round=0))
    for dy in (-0.3, 0.3):
        M.append(rod(f"lat{dy}", [0.25, 1.0 + dy * 0.8, -0.43], [0.25, 1.0 + dy * 0.8, -0.47], 0.035, DSTEEL))
        M.append(bz(f"db{dy}", -0.3, 1.0 + dy * 1.4, -0.43, -1)) if False else None
    for sx in (-1, 1):
        for dy in (-0.5, 0.5):
            M.append(bz(f"db{sx}{dy}", 0.3 * sx, 1.0 + dy, -0.43, -1))
    M.append(rod("gland", [0.3, 1.78, -0.4], [0.3, 1.78, -0.5], 0.05, STEEL))
    M.append(rod("glandh", [0.3, 1.78, -0.5], [0.3, 1.78, -0.45], 0.025, DK, mode="sub"))
    return module([("Paint", 0.5, 0.2, T), ("Metal", 0.5, 0.85, M), ("Glass", 0.1, 0, G), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


T_ = {"furn_bunk_pod": ("furniture", bunk), "street_noodle_stall": ("street", noodle), "street_vending_machine": ("street", vend)}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        cat, fn = T_[name]
        d = ROOT / "cyberpunk" / "props" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
