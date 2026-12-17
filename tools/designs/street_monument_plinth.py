"""Space opera street: monument plinth, plaza gateway arch, transit stop. python tools/designs/street_monument_plinth.py [plinth arch stop]"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/street"
PEARL, CHROME, BRASS, BLUE, GLOW, REC = "#f8f6ef", "#c8ccd2", "#c9a24a", "#1f3f8f", "#9fecff", "#d6ccb0"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, [round(v, 4) for v in at], [round(v, 4) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [round(v, 4) for v in a], [round(v, 4) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    return o


def module(layers, box):
    (x0, x1), (y0, y1), (z0, z1) = box
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def spin(side, x, z):
    """local (x across, z outward) -> world for the four faces"""
    return [(x, z), (z, -x), (-x, -z), (-z, x)][side % 4]


def four(L, name, at, size, col, **k):
    """add a local-frame cube to layer L on all four faces (at = x across, y, z outward from the centre)"""
    for s in range(4):
        px, pz = spin(s, at[0], at[2])
        sx, sz = (size[0], size[2]) if s % 2 == 0 else (size[2], size[0])
        L.append(c(f"{name}{s}", [px, at[1], pz], [sx, size[1], sz], col, **k))


def corners_cut(P, name, half, y0, y1, leg):
    """chamfer the four vertical corners of a square column of half-width `half`"""
    s = leg / 0.7071
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        P.append(c(f"{name}{i}", [sx * half, (y0 + y1) / 2, sz * half], [s, y1 - y0, s], REC, mode="sub", rotate=[0, 45, 0], round=0))


# ============================================================ monument plinth
def plinth():
    P, C, B, A, G = [], [], [], [], []
    # stepped base
    P += [c("b0", [0, 0.11, 0], [2.3, 0.22, 2.3], PEARL, round=0.01), c("b1", [0, 0.33, 0], [2.0, 0.22, 2.0], PEARL, round=0.01)]
    C += [c("bc0", [0, 0.24, 0], [2.0 + 0.04, 0.05, 2.04], CHROME), c("bbrass", [0, 0.025, 0], [2.34, 0.05, 2.34], CHROME)]
    four(A, "ab", [0, 0.15, 1.152], [1.6, 0.06, 0.012], BLUE, round=0)
    four(P, "bp", [0, 0.15, 1.15], [1.7, 0.1, 0.04], REC, mode="sub", round=0)
    # shaft, chamfered corners
    P.append(c("shaft", [0, 1.25, 0], [1.6, 1.6, 1.6], PEARL, round=0.01))
    corners_cut(P, "ch", 0.8, 0.44, 2.06, 0.26)
    # chrome chamfer facets inlay strips
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        C.append(c(f"cf{i}", [sx * 0.665, 1.25, sz * 0.665], [0.08, 1.2, 0.08], CHROME, rotate=[0, 45, 0]))
        G.append(c(f"cfg{i}", [sx * 0.63, 1.25, sz * 0.63], [0.03, 1.0, 0.03], GLOW, rotate=[0, 45, 0], round=0))
        P.append(c(f"cfs{i}", [sx * 0.64, 1.25, sz * 0.64], [0.09, 1.1, 0.09], REC, mode="sub", rotate=[0, 45, 0], round=0))
    # each face: big recessed panel, abstract relief (nested diamond), blue frame, glow slots
    four(P, "pn", [0, 1.25, 0.8], [0.84, 1.3, 0.12], REC, mode="sub", round=0)
    four(P, "pw", [0, 1.25, 0.8], [0.18, 1.34, 0.22], REC, mode="sub", round=0) if False else None
    for s in range(4):
        px, pz = spin(s, 0, 0.74)
        C.append(c(f"rd{s}", [px, 1.25, pz], [0.42, 0.42, 0.06], CHROME, rotate=[0, 0, 45] if s % 2 == 0 else [0, 0, 45]) if s % 2 == 0 else
                 c(f"rd{s}", [px, 1.25, pz], [0.06, 0.42, 0.42], CHROME, rotate=[45, 0, 0]))
        px, pz = spin(s, 0, 0.745)
        B.append(c(f"rb{s}", [px, 1.25, pz], [0.26, 0.26, 0.08], BRASS, rotate=[0, 0, 45]) if s % 2 == 0 else
                 c(f"rb{s}", [px, 1.25, pz], [0.08, 0.26, 0.26], BRASS, rotate=[45, 0, 0]))
        px, pz = spin(s, 0, 0.745)
        G.append(c(f"rg{s}", [px, 1.25, pz], [0.12, 0.12, 0.1], GLOW, rotate=[0, 0, 45], round=0) if s % 2 == 0 else
                 c(f"rg{s}", [px, 1.25, pz], [0.1, 0.12, 0.12], GLOW, rotate=[45, 0, 0], round=0))
    four(A, "af", [-0.34, 1.25, 0.745], [0.05, 1.18, 0.05], BLUE, round=0)
    four(A, "ag", [0.34, 1.25, 0.745], [0.05, 1.18, 0.05], BLUE, round=0)
    four(A, "ah", [0, 1.8, 0.745], [0.7, 0.05, 0.05], BLUE, round=0)
    four(A, "ai", [0, 0.7, 0.745], [0.7, 0.05, 0.05], BLUE, round=0)
    # glow slots in the recess floor, both sides of the relief
    four(P, "gs", [0, 0.58, 0.8], [0.5, 0.05, 0.14], REC, mode="sub", round=0)
    four(G, "gl", [0, 0.58, 0.745], [0.44, 0.03, 0.05], GLOW, round=0)
    # shaft collars (brass) and cornice
    four(B, "bl", [0, 0.5, 0.0], [1.66, 0.07, 0.06], BRASS, round=0.004) if False else None
    B.append(c("bcol0", [0, 0.49, 0], [1.66, 0.06, 1.66], BRASS, round=0.004))
    B.append(c("bcol1", [0, 2.0, 0], [1.66, 0.05, 1.66], BRASS, round=0.004))
    P.append(c("corn0", [0, 2.12, 0], [1.9, 0.14, 1.9], PEARL, round=0.01))
    C.append(c("corn1", [0, 2.24, 0], [2.0, 0.1, 2.0], CHROME, round=0.01))
    P.append(c("corn2", [0, 2.34, 0], [1.7, 0.12, 1.7], PEARL, round=0.01))
    four(P, "cg", [0, 2.12, 0.96], [1.6, 0.05, 0.06], REC, mode="sub", round=0)
    four(G, "cgl", [0, 2.12, 0.935], [1.5, 0.025, 0.03], GLOW, round=0)
    four(A, "cab", [0, 2.24, 1.005], [1.3, 0.06, 0.02], BLUE, round=0)
    # crown: octagonal block, ring collar, obelisk finial
    P.append(c("crown", [0, 2.64, 0], [1.1, 0.48, 1.1], PEARL, round=0.01))
    P.append(c("crown2", [0, 2.64, 0], [1.1, 0.48, 1.1], PEARL, rotate=[0, 45, 0], round=0.01))
    four(P, "cr", [0, 2.64, 0.5], [0.5, 0.26, 0.1], REC, mode="sub", rotate=[0, 0, 0], round=0)
    four(A, "cra", [0, 2.64, 0.47], [0.4, 0.16, 0.03], BLUE, round=0)
    four(G, "crg", [0, 2.64, 0.52], [0.2, 0.06, 0.03], GLOW, round=0) if False else None
    C.append(c("ring", [0, 2.92, 0], [0.9, 0.08, 0.9], CHROME, rotate=[0, 22.5, 0], round=0.01))
    B.append(c("ring2", [0, 2.98, 0], [0.74, 0.05, 0.74], BRASS, rotate=[0, 45, 0], round=0.004))
    P.append(c("obl", [0, 3.18, 0], [0.5, 0.4, 0.5], PEARL, round=0.01))
    P.append(c("obl2", [0, 3.18, 0], [0.5, 0.4, 0.5], PEARL, rotate=[0, 45, 0], round=0.01))
    four(P, "oglow", [0, 3.18, 0.23], [0.1, 0.28, 0.06], REC, mode="sub", round=0)
    four(G, "oglw", [0, 3.18, 0.23], [0.06, 0.24, 0.03], GLOW, round=0)
    C.append(c("cap0", [0, 3.43, 0], [0.34, 0.1, 0.34], CHROME, rotate=[0, 45, 0], round=0.01))
    G.append(c("gem", [0, 3.52, 0], [0.16, 0.1, 0.16], GLOW, rotate=[0, 45, 0], round=0))
    # underside coffer
    P.append(c("uc", [0, 0.0, 0], [1.6, 0.1, 1.6], REC, mode="sub", round=0))
    P.append(c("uc2", [0, 0.0, 0], [1.9, 0.04, 0.18], REC, mode="sub", round=0))
    for L_ in (P, C, B, A, G):
        for o in L_:
            o["at"][1] = round(o["at"][1] * 0.9, 4)
            if not any(o.get("rotate", [0, 0, 0])[0::2]):
                o["size"][1] = round(o["size"][1] * 0.9, 4)
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((-1.2, 1.2), (0, 3.4), (-1.2, 1.2)))


# ============================================================ arch gateway
def arch():
    P, C, B, A, G = [], [], [], [], []
    ZD = 0.6
    SP, R = 2.9, 1.3
    # plinth + body
    P.append(c("plin", [0, 0.2, 0], [5.3, 0.4, 1.4], PEARL, round=0.01))
    P.append(c("body", [0, 2.55, 0], [5.0, 4.3, 1.2], PEARL, round=0.01))
    # opening cut clean through
    P.append(c("openb", [0, 0.95, 0], [2 * R, 1.1 + 0.2 + 0.0, 1.6], REC, mode="sub", round=0)) if False else None
    P.append(c("openb", [0, (0.4 + SP) / 2 - 0.0, 0], [2 * R, SP - 0.0 - 0.0, 1.6], REC, mode="sub", round=0))
    P.append(rod("openc", [0, SP, -0.8], [0, SP, 0.8], R, REC, mode="sub"))
    # step the floor strip through the opening so the base is not cut
    P.append(c("floor", [0, 0.2, 0], [2 * R + 0.02, 0.4, 1.4], PEARL, round=0.005))
    # chrome archivolt, jambs
    ring = rod("ring", [0, SP, -ZD - 0.04], [0, SP, ZD + 0.04], R + 0.2, CHROME)
    C.append(ring)
    C.append(rod("ringc", [0, SP, -1], [0, SP, 1], R + 0.0, CHROME, mode="sub"))
    C.append(c("ringk", [0, SP + 1.6, 0], [4, 3.2, 2], CHROME, mode="intersect", round=0))
    for s in (-1, 1):
        C.append(c(f"jamb{s}", [s * (R + 0.1), (0.4 + SP) / 2, 0], [0.2, SP - 0.4, 1.28], CHROME))
    # brass rings on piers (collars) front, back
    for s in (-1, 1):
        for yy in (0.9, 2.5):
            B.append(c(f"col{s}{yy}", [s * 1.9, yy, 0], [1.3, 0.07, 1.26], BRASS, round=0.004))
    B.append(c("keyb", [0, SP + R + 0.1, 0], [0.64, 0.06, 1.3], BRASS, round=0.004))
    # fluting on both faces of the piers, glow in middle flute
    for s in (-1, 1):
        for z in (-1, 1):
            for k, dx in enumerate((-0.32, 0.0, 0.32)):
                x = s * 1.9 + dx
                P.append(c(f"fl{s}{z}{k}", [x, 1.7, z * ZD], [0.14, 2.9, 0.12], REC, mode="sub", round=0))
                if k == 1:
                    G.append(c(f"fg{s}{z}{k}", [x, 1.7, z * (ZD - 0.045)], [0.06, 2.7, 0.04], GLOW, round=0))
                else:
                    A.append(c(f"fa{s}{z}{k}", [x, 1.7, z * (ZD - 0.045)], [0.05, 2.7, 0.04], BLUE, round=0))
    # jamb glow slots on the pier inner faces
    for s in (-1, 1):
        P.append(c(f"jg{s}", [s * R, 1.7, 0], [0.12, 2.6, 0.2], REC, mode="sub", round=0))
        G.append(c(f"jgl{s}", [s * (R + 0.04), 1.7, 0], [0.06, 2.5, 0.12], GLOW, round=0))
        # pier outer end faces: panel recess, blue frame, glow
        P.append(c(f"ep{s}", [s * 2.5, 1.7, 0], [0.12, 2.4, 0.7], REC, mode="sub", round=0))
        A.append(c(f"epa{s}", [s * 2.465, 1.7, 0], [0.04, 2.2, 0.5], BLUE, round=0))
        G.append(c(f"epg{s}", [s * 2.465, 1.7, 0], [0.05, 1.6, 0.1], GLOW, round=0))
    # frieze: blue recess bands left and right of keystone, front and back; glow line under
    for z in (-1, 1):
        for s in (-1, 1):
            x = s * 1.6
            P.append(c(f"fr{s}{z}", [x, 4.38, z * ZD], [1.9, 0.3, 0.1], REC, mode="sub", round=0))
            A.append(c(f"fra{s}{z}", [x, 4.38, z * (ZD - 0.04)], [1.8, 0.2, 0.04], BLUE, round=0))
            P.append(c(f"frg{s}{z}", [x, 4.15, z * ZD], [1.9, 0.05, 0.1], REC, mode="sub", round=0))
            G.append(c(f"frgl{s}{z}", [x, 4.15, z * (ZD - 0.04)], [1.8, 0.025, 0.04], GLOW, round=0))
    # soffit: cross grooves around the intrados and coffer on the plinth underside
    P.append(c("uc", [0, 0.0, 0], [4.8, 0.1, 1.0], REC, mode="sub", round=0))
    # cornice, stepped
    P.append(c("cor0", [0, 4.78, 0], [5.3, 0.16, 1.5], PEARL, round=0.01))
    C.append(c("cor1", [0, 4.92, 0], [5.4, 0.12, 1.6], CHROME, round=0.01))
    P.append(c("cor2", [0, 5.08, 0], [5.0, 0.2, 1.3], PEARL, round=0.01))
    for z in (-1, 1):
        P.append(c(f"cg{z}", [0, 4.78, z * 0.755], [4.9, 0.05, 0.04], REC, mode="sub", round=0))
        G.append(c(f"cgl{z}", [0, 4.78, z * 0.745], [4.8, 0.025, 0.03], GLOW, round=0))
    # parapet crown: central pedestal with relief + two stout end finials
    P.append(c("ped", [0, 5.43, 0], [2.4, 0.5, 1.0], PEARL, round=0.01))
    C.append(c("ped2", [0, 5.72, 0], [2.6, 0.08, 1.1], CHROME, round=0.01))
    for z in (-1, 1):
        P.append(c(f"pr{z}", [0, 5.43, z * 0.5], [1.5, 0.3, 0.1], REC, mode="sub", round=0))
        A.append(c(f"pra{z}", [0, 5.43, z * 0.46], [1.4, 0.2, 0.04], BLUE, round=0))
        G.append(c(f"prg{z}", [0, 5.43, z * 0.48], [0.5, 0.06, 0.04], GLOW, round=0))
        B.append(c(f"prb{z}", [0, 5.43, z * 0.495], [0.24, 0.24, 0.03], BRASS, rotate=[0, 0, 45]))
    for s in (-1, 1):
        P.append(c(f"fin{s}", [s * 2.3, 5.45, 0], [0.5, 0.55, 0.9], PEARL, round=0.01))
        P.append(c(f"fin2{s}", [s * 2.3, 5.45, 0], [0.5, 0.55, 0.9], PEARL, rotate=[0, 45, 0], round=0.01)) if False else None
        C.append(c(f"fcap{s}", [s * 2.3, 5.77, 0], [0.62, 0.08, 1.0], CHROME, round=0.01))
        G.append(c(f"fgm{s}", [s * 2.3, 5.88, 0], [0.2, 0.14, 0.2], GLOW, rotate=[0, 45, 0], round=0))
        for z in (-1, 1):
            P.append(c(f"fgs{s}{z}", [s * 2.3, 5.45, z * 0.45], [0.2, 0.3, 0.1], REC, mode="sub", round=0))
            G.append(c(f"fgl{s}{z}", [s * 2.3, 5.45, z * 0.43], [0.1, 0.22, 0.04], GLOW, round=0))
    # keystone: chunky, proud on both faces, brass
    B.append(c("key", [0, SP + R - 0.05, 0], [0.56, 0.9, 1.34], BRASS, round=0.01))
    C.append(c("keyc", [0, SP + R + 0.46, 0], [0.7, 0.1, 1.4], CHROME, round=0.01))
    for z in (-1, 1):
        G.append(c(f"keyg{z}", [0, SP + R - 0.05, z * 0.68], [0.14, 0.5, 0.04], GLOW, round=0))
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((-2.8, 2.8), (0, 6.1), (-0.85, 0.85)))


# ============================================================ transit stop
def stop():
    P, C, B, A, G = [], [], [], [], []
    X = 1.9
    # platform slab, chrome edge, glow edge slots
    P.append(c("plat", [0, 0.1, 0], [3.5, 0.2, 1.4], PEARL, round=0.01))
    C.append(c("edge", [0, 0.2, 0.0], [3.54, 0.04, 1.44], CHROME, round=0.005))
    for z in (-1, 1):
        P.append(c(f"ps{z}", [-0.6, 0.1, z * 0.7], [1.4, 0.05, 0.05], REC, mode="sub", round=0))
        G.append(c(f"pg{z}", [-0.6, 0.1, z * 0.685], [1.3, 0.025, 0.03], GLOW, round=0))
    P.append(c("uc", [0, 0, 0], [3.1, 0.1, 1.0], REC, mode="sub", round=0))
    # two chunky piers, ringed collars
    for s in (-1, 1):
        x = s * 1.1
        P.append(c(f"pier{s}", [x, 1.4, -0.4], [0.5, 2.4, 0.5], PEARL, round=0.01))
        P.append(c(f"pierc{s}", [x, 1.4, -0.4], [0.5, 2.4, 0.5], PEARL, rotate=[0, 45, 0], round=0.01)) if False else None
        B.append(c(f"pb0{s}", [x, 0.4, -0.4], [0.58, 0.07, 0.58], BRASS, round=0.004))
        B.append(c(f"pb1{s}", [x, 2.45, -0.4], [0.58, 0.07, 0.58], BRASS, round=0.004))
        C.append(c(f"pf{s}", [x, 0.25, -0.4], [0.62, 0.1, 0.62], CHROME, round=0.008))
        # front panel recess + glow, outer side recess
        P.append(c(f"pr{s}", [x, 1.45, -0.4 + 0.25], [0.28, 1.5, 0.1], REC, mode="sub", round=0))
        G.append(c(f"pg2{s}", [x, 1.45, -0.4 + 0.22], [0.08, 1.4, 0.04], GLOW, round=0))
        A.append(c(f"pa{s}", [x - 0.1, 1.45, -0.4 + 0.22], [0.05, 1.4, 0.04], BLUE, round=0))
        A.append(c(f"pa2{s}", [x + 0.1, 1.45, -0.4 + 0.22], [0.05, 1.4, 0.04], BLUE, round=0))
        P.append(c(f"prs{s}", [x + s * 0.25, 1.45, -0.4], [0.1, 1.5, 0.28], REC, mode="sub", round=0))
        G.append(c(f"prg{s}", [x + s * 0.22, 1.45, -0.4], [0.04, 1.4, 0.08], GLOW, round=0))
    # back wall: info panel recess, shelf break, brass trim
    P.append(c("back", [0, 1.4, -0.55], [2.0, 2.4, 0.2], PEARL, round=0.01))
    P.append(c("info", [0, 1.65, -0.45], [1.3, 0.9, 0.08], REC, mode="sub", round=0))
    G.append(c("infog", [0, 1.65, -0.46], [1.2, 0.8, 0.03], GLOW, round=0))
    # map-like chrome grid on the glowing info panel
    for k in (-1, 0, 1):
        C.append(c(f"mv{k}", [k * 0.35, 1.65, -0.43], [0.04, 0.8, 0.03], CHROME, round=0))
    C.append(c("mh", [0, 1.65, -0.43], [1.2, 0.04, 0.03], CHROME, round=0))
    A.append(c("ia", [0, 1.07, -0.44], [1.3, 0.1, 0.04], BLUE, round=0))
    P.append(c("ibs", [0, 1.07, -0.45], [1.34, 0.12, 0.08], REC, mode="sub", round=0))
    for k in (-1, 1):
        P.append(c(f"rr{k}", [k * 0.5, 1.4, -0.66], [0.7, 1.6, 0.1], REC, mode="sub", round=0))
        A.append(c(f"rra{k}", [k * 0.5, 1.4, -0.63], [0.6, 0.1, 0.04], BLUE, round=0))
        G.append(c(f"rrg{k}", [k * 0.5, 1.6, -0.63], [0.1, 1.0, 0.04], GLOW, round=0))
    for s_ in (-1, 1):
        P.append(c(f"rp{s_}", [s_ * 1.1, 1.4, -0.66], [0.3, 1.6, 0.1], REC, mode="sub", round=0))
        G.append(c(f"rpg{s_}", [s_ * 1.1, 1.4, -0.63], [0.06, 1.4, 0.04], GLOW, round=0))
    # bench ledge on the back wall
    P.append(c("bench", [0, 0.5, -0.3], [1.8, 0.5, 0.4], PEARL, round=0.01))
    C.append(c("benchc", [0, 0.77, -0.3], [1.9, 0.07, 0.46], CHROME, round=0.01))
    P.append(c("bg", [0, 0.5, -0.095], [1.5, 0.12, 0.05], REC, mode="sub", round=0))
    G.append(c("bgl", [0, 0.5, -0.11], [1.4, 0.05, 0.03], GLOW, round=0))
    # roof slab, stepped cornice, glow under-edge, blue band
    P.append(c("roof", [0, 2.8, -0.05], [3.4, 0.3, 1.5], PEARL, round=0.01))
    C.append(c("roofc", [0, 2.98, -0.05], [3.5, 0.1, 1.6], CHROME, round=0.01))
    P.append(c("roofu", [0, 2.58, -0.05], [3.0, 0.14, 1.2], PEARL, round=0.01))
    for z in (-1, 1):
        P.append(c(f"rg{z}", [0, 2.8, -0.05 + z * 0.75], [3.0, 0.07, 0.06], REC, mode="sub", round=0))
        A.append(c(f"ra{z}", [0, 2.8, -0.05 + z * 0.735], [2.9, 0.05, 0.04], BLUE, round=0))
    P.append(c("rgu", [0, 2.5, 0.35], [2.6, 0.04, 0.12], REC, mode="sub", round=0))
    G.append(c("rgul", [0, 2.505, 0.35], [2.5, 0.03, 0.08], GLOW, round=0))
    for s in (-1, 1):
        P.append(c(f"res{s}", [s * 1.7, 2.8, -0.05], [0.06, 0.1, 0.9], REC, mode="sub", round=0))
        G.append(c(f"resg{s}", [s * 1.695, 2.8, -0.05], [0.04, 0.06, 0.8], GLOW, round=0))
    B.append(c("roofb", [0, 2.665, 0.55], [3.0, 0.04, 0.02], BRASS, round=0)) if False else None
    # sign pylon at the right end, stout, glow lit
    px = 1.55
    P.append(c("pyl", [px, 1.7, 0.2], [0.5, 3.0, 0.5], PEARL, round=0.01)) if False else None
    P.append(c("pyl", [px, 1.95, 0.35], [0.46, 3.5, 0.46], PEARL, round=0.01)) if False else None
    P.append(c("pyl", [1.45, 1.6, 0.35], [0.46, 2.8, 0.46], PEARL, round=0.01))
    C.append(c("pyf", [1.45, 0.25, 0.35], [0.58, 0.1, 0.58], CHROME, round=0.008))
    B.append(c("pyb", [1.45, 0.4, 0.35], [0.54, 0.06, 0.54], BRASS, round=0.004))
    P.append(c("pyw", [1.45, 2.0, 0.59], [0.3, 0.9, 0.08], REC, mode="sub", round=0))
    P.append(c("pyw2", [1.45, 2.0, 0.11], [0.3, 0.9, 0.08], REC, mode="sub", round=0))
    G.append(c("pywg", [1.45, 2.0, 0.57], [0.22, 0.8, 0.04], GLOW, round=0))
    G.append(c("pywg2", [1.45, 2.0, 0.13], [0.22, 0.8, 0.04], GLOW, round=0))
    P.append(c("pyws", [1.68, 2.0, 0.35], [0.08, 0.9, 0.2], REC, mode="sub", round=0))
    G.append(c("pywgs", [1.665, 2.0, 0.35], [0.04, 0.8, 0.12], GLOW, round=0))
    A.append(c("pya", [1.45, 1.35, 0.6], [0.4, 0.1, 0.02], BLUE, round=0))
    A.append(c("pya2", [1.45, 1.35, 0.1], [0.4, 0.1, 0.02], BLUE, round=0))
    B.append(c("pyb2", [1.45, 2.75, 0.35], [0.54, 0.06, 0.54], BRASS, round=0.004))
    C.append(c("pyc", [1.45, 3.05, 0.35], [0.62, 0.12, 0.62], CHROME, round=0.01))
    G.append(c("pyg", [1.45, 3.19, 0.35], [0.24, 0.16, 0.24], GLOW, rotate=[0, 45, 0], round=0))
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((-2.0, 2.0), (0, 3.4), (-0.9, 0.95)))


T = {"plinth": ("street_monument_plinth", plinth), "arch": ("street_arch_gateway", arch), "stop": ("street_transit_stop", stop)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
