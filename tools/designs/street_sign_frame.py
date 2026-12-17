"""Cyberpunk: billboard frame, pipe run, duct with vent head.
python tools/designs/street_sign_frame.py street_sign_frame util_pipe_run util_duct_vent"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, MINT, SAND = "#d9bd8a", "#9fd1c9", "#e9d9a6"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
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


def tubex(n, x0, x1, y, z, ro, ri, col):
    """ring/sleeve along x: outer minus inner, grouped so the cut stays inside"""
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": [
        rod(n + "o", [x0, y, z], [x1, y, z], ro, col, blend=0),
        rod(n + "i", [x0 - 1, y, z], [x1 + 1, y, z], ri, col, mode="sub", blend=0)]}


def rectring(n, at, so, si, col):
    """rectangular frame around x axis: size so/si = (sx, sy, sz)"""
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": [
        c(n + "o", at, so, col, round=0.006, blend=0),
        c(n + "i", at, si, col, mode="sub", round=0, blend=0)]}


# =============================================================== billboard frame
def sign():
    M, P, A = [], [], []
    # frame: chords first so their cuts touch only them
    for nm, y in (("top", 5.525), ("bot", 2.875)):
        M.append(c(nm, [0, y, 0], [6.0, 0.35, 0.8], STEEL, round=0.01))
        for k in range(13):                                           # diamond lightening holes + bolts between
            x = -2.4 + 0.4 * k
            M.append(c(f"{nm}h{k}", [x, y, 0], [0.14, 0.14, 1.2], DK, mode="sub", rotate=[0, 0, 45], round=0))
    for s in (-1, 1):
        M.append(c(f"post{s}", [2.825 * s, 4.2, 0], [0.35, 2.3, 0.8], STEEL, round=0.01))
        for k in range(5):
            M.append(c(f"ps{s}{k}", [2.825 * s, 3.4 + 0.4 * k, 0], [0.1, 0.26, 1.2], DK, mode="sub", round=0))
    for nm, y in (("top", 5.525), ("bot", 2.875)):
        for k in range(12):
            x = -2.2 + 0.4 * k
            for sz in (-1, 1):
                M.append(bolt(f"{nm}b{k}{sz}", [x, y, 0.4 * sz], [0, 0, sz], DSTEEL, 0.03, 0.025))
    for sx in (-1, 1):                                                # corner gusset plates, front and rear
        for sy, y in ((1, 5.5), (-1, 2.9)):
            for sz in (-1, 1):
                M.append(c(f"cg{sx}{sy}{sz}", [2.75 * sx, y, 0.42 * sz], [0.5, 0.5, 0.05], TEAL, round=0.008))
                for dx, dy in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
                    M.append(bolt(f"cb{sx}{sy}{sz}{dx}{dy}", [2.75 * sx + dx, y + dy, 0.445 * sz], [0, 0, sz], STEEL, 0.025, 0.022))
    # painted trim around the recessed panel
    M += [c("tt", [0, 5.29, 0.28], [5.4, 0.18, 0.12], TEAL), c("tb", [0, 3.11, 0.28], [5.4, 0.18, 0.12], TEAL),
          c("tl", [-2.59, 4.2, 0.28], [0.18, 2.3, 0.12], TEAL), c("tr", [2.59, 4.2, 0.28], [0.18, 2.3, 0.12], TEAL)]
    # rear stiffeners behind the panel
    for k, y in enumerate((3.55, 4.2, 4.85)):
        M.append(c(f"rh{k}", [0, y, -0.22], [5.4, 0.1, 0.16], DSTEEL))
    for k, x in enumerate((-2.0, -1.0, 0, 1.0, 2.0)):
        M.append(c(f"rv{k}", [x, 4.2, -0.22], [0.1, 2.3, 0.16], DSTEEL))
        for y in (3.55, 4.85):
            M.append(bolt(f"rvb{k}{y}", [x, y, -0.3], [0, 0, -1], STEEL, 0.03, 0.022))
    M += [rod("rdg1", [-2.6, 3.05, -0.22], [2.6, 5.35, -0.22], 0.045, STEEL), rod("rdg2", [-2.6, 5.35, -0.22], [2.6, 3.05, -0.22], 0.045, STEEL)]
    # panel (plastic): blank, recessed, sheet seams
    P += [c("panel", [0, 4.2, -0.1], [5.4, 2.4, 0.08], CREAM, round=0.004)]
    P += [c(f"seam{k}", [x, 4.2, -0.06], [0.02, 2.4, 0.02], DK, mode="sub", round=0) for k, x in enumerate((-1.3, 1.3))]
    P += [c("seamh", [0, 4.2, -0.06], [5.4, 0.02, 0.02], DK, mode="sub", round=0)]
    # legs
    for s in (-1, 1):
        x = 2.2 * s
        M += [c(f"leg{s}", [x, 1.35, 0], [0.4, 2.7, 0.5], TEAL, round=0.01),
              c(f"lgf{s}", [x, 1.5, 0.25], [0.2, 1.4, 0.05], DK, mode="sub", round=0),
              c(f"lgr{s}", [x, 1.5, -0.25], [0.2, 1.4, 0.05], DK, mode="sub", round=0),
              c(f"bp{s}", [x, 0.03, 0], [0.8, 0.06, 0.8], DSTEEL, round=0.006)]
        for dx, dz in ((-0.32, -0.32), (0.32, -0.32), (-0.32, 0.32), (0.32, 0.32)):
            M.append(bolt(f"bpb{s}{dx}{dz}", [x + dx, 0.06, dz], [0, 1, 0], STEEL, 0.035, 0.03))
        for g in (-1, 1):
            M += [c(f"gx{s}{g}", [x + 0.2 * g, 0.28, 0], [0.28, 0.28, 0.08], STEEL, rotate=[0, 0, 45], round=0.004),
                  c(f"gz{s}{g}", [x, 0.28, 0.25 * g], [0.08, 0.28, 0.28], STEEL, rotate=[45, 0, 0], round=0.004)]
    M += [c("tie", [0, 1.3, 0], [4.4, 0.18, 0.2], DSTEEL, round=0.006)]
    M += [c(f"tiec{k}", [x, 1.3, 0.1], [0.12, 0.08, 0.04], DK, mode="sub", round=0) for k, x in enumerate((-1.5, -0.5, 0.5, 1.5))]
    # catwalk
    M += [c("deck", [0, 2.68, 0.775], [5.6, 0.08, 0.85], DSTEEL, round=0.004)]
    for k in range(14):
        M.append(c(f"dk{k}", [-2.6 + 0.4 * k, 2.68, 0.8], [0.18, 0.12, 0.5], DK, mode="sub", round=0))
    M += [c("toe", [0, 2.78, 1.2], [5.6, 0.14, 0.05], STEEL, round=0.004)]
    for k in range(34):
        x = -2.64 + 0.16 * k
        M.append(c(f"hzc{k}", [x, 2.78, 1.225], [0.05, 0.1, 0.04], DK, mode="sub", rotate=[0, 0, 45], round=0))
        A.append(c(f"hza{k}", [x, 2.78, 1.2125], [0.042, 0.09, 0.019], ORG, rotate=[0, 0, 45], round=0))
    for x in (-2.2, -1.1, 0, 1.1, 2.2):
        M += [rod(f"st{x}", [x, 1.4, 0.1], [x, 2.62, 1.12], 0.05, STEEL),
               c(f"stp{x}", [x, 2.58, 1.1], [0.2, 0.05, 0.2], DSTEEL, round=0.004)]
    for x in (-2.75, -1.65, -0.55, 0.55, 1.65, 2.75):
        M += [c(f"rp{x}", [x, 3.22, 1.12], [0.07, 0.99, 0.07], TEAL, round=0.004)]
    M += [c("rtop", [0, 3.72, 1.12], [5.6, 0.07, 0.07], TEAL, round=0.004), rod("rmid", [-2.8, 3.2, 1.12], [2.8, 3.2, 1.12], 0.025, STEEL)]
    for s in (-1, 1):
        M += [rod(f"rr{s}a", [2.8 * s, 3.72, 1.12], [2.8 * s, 3.72, 0.4], 0.035, TEAL), rod(f"rr{s}b", [2.8 * s, 3.2, 1.12], [2.8 * s, 3.2, 0.4], 0.025, STEEL)]
    # floodlights on top
    for k, x in enumerate((-1.8, 0, 1.8)):
        M += [rod(f"fa{k}", [x, 5.7, 0.3], [x, 5.92, 0.6], 0.035, STEEL), c(f"fbk{k}", [x, 5.72, 0.3], [0.16, 0.05, 0.16], DSTEEL, round=0.004)]
        P += [c(f"fl{k}", [x, 5.96, 0.68], [0.5, 0.14, 0.24], CREAM, round=0.01), c(f"fll{k}", [x, 5.96, 0.8], [0.4, 0.09, 0.04], DK, mode="sub", round=0)]
        A += [c(f"fla{k}", [x, 5.96, 0.785], [0.34, 0.05, 0.02], ORG, round=0)]
        for dx in (-0.2, 0.2):
            M.append(bolt(f"flb{k}{dx}", [x + dx, 5.96, 0.55], [0, 0, -1], STEEL, 0.02, 0.02))
    # junction boxes, front (on bottom chord, right post) and rear (on stiffeners), with conduit
    boxes = [("jf1", [-1.2, 2.9, 0.4], 1), ("jf2", [2.82, 4.5, 0.4], 1), ("jr1", [-1.5, 4.2, -0.42], -1), ("jr2", [1.4, 3.55, -0.42], -1), ("jr3", [1.5, 4.85, -0.42], -1)]
    for n, (x, y, z), s in boxes:
        P += [c(n, [x, y, z + 0.075 * s - 0.005 * s], [0.46, 0.32, 0.16], SAND if n != "jf1" else CREAM, round=0.012),
              c(n + "lid", [x, y, z + 0.155 * s], [0.34, 0.2, 0.02], DK, mode="sub", round=0)]
        A += [c(n + "a", [x, y, z + 0.1525 * s], [0.28, 0.1, 0.012], ORG, round=0)]
        for dx in (-0.2, 0.2):
            M.append(bolt(n + f"s{dx}", [x + dx, y + 0.12, z + 0.15 * s], [0, 0, s], STEEL, 0.018, 0.02))
    M += [rod("cd1", [-1.2, 3.06, 0.5], [-1.2, 3.4, 0.5], 0.03, STEEL), rod("cd2", [2.82, 4.34, 0.5], [2.82, 3.2, 0.5], 0.03, STEEL),
          rod("cd3", [-1.5, 4.36, -0.5], [-1.5, 4.85, -0.5], 0.03, STEEL), rod("cd4", [1.5, 4.7, -0.5], [1.5, 3.7, -0.5], 0.03, STEEL)]
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# =============================================================== pipe run
PIPES = [  # name, y, z, r, colour
    ("p1", 0.755, -0.15, 0.16, STEEL), ("p2", 0.715, 0.2, 0.11, TEAL),
    ("p3", 0.30, -0.21, 0.10, DSTEEL), ("p4", 0.30, 0.10, 0.12, DSTEEL), ("p5", 0.265, 0.315, 0.04, STEEL)]
JOINT = {"p1": -0.75, "p2": 0.05, "p4": 0.75}


def hazard_rail(M, A, x0, x1, xlen, y, z, sz, h, d, pitch=0.1):
    """steel rail along x at z with dashes cut into its outer face (sz = +1/-1) and orange fill"""
    M.append(c(f"rail{sz}", [0, y, z], [xlen, h, d], STEEL, round=0.006))
    face = z + sz * d / 2
    n = int(round((x1 - x0) / pitch))
    for k in range(n):
        x = x0 + pitch / 2 + pitch * k
        M.append(c(f"hc{sz}_{k}", [x, y, face], [0.05, h * 0.9, 0.04], DK, mode="sub", rotate=[0, 0, 45], round=0))
        A.append(c(f"ha{sz}_{k}", [x, y, face - 0.012], [0.04, h * 0.8, 0.02], ORG, rotate=[0, 0, 45], round=0))


def pipes():
    M, P, A = [], [], []
    for sz in (-1, 1):
        hazard_rail(M, A, -1.5, 1.5, 3.0, 0.08, 0.36 * sz, sz, 0.14, 0.08)
    for k, x in enumerate((-0.95, 0.0, 0.95)):
        for sz in (-1, 1):
            z = 0.36 * sz
            M += [c(f"up{k}{sz}", [x, 0.56, z], [0.08, 0.86, 0.08], TEAL, round=0.004),
                  c(f"gu{k}{sz}", [x, 0.3, z - 0.1 * sz], [0.06, 0.2, 0.2], STEEL, rotate=[45, 0, 0], round=0.004),
                  c(f"gt{k}{sz}", [x, 0.52, z - 0.08 * sz], [0.06, 0.16, 0.16], STEEL, rotate=[45, 0, 0], round=0.004)]
        M += [c(f"lo{k}", [x, 0.19, 0], [0.14, 0.05, 0.8], DSTEEL, round=0.004), c(f"hi{k}", [x, 0.58, 0], [0.14, 0.05, 0.8], DSTEEL, round=0.004),
              c(f"los{k}", [x, 0.19, 0.0], [0.06, 0.08, 0.1], DK, mode="sub", round=0)]
        for sz in (-1, 1):
            M += [bolt(f"ub{k}{sz}", [x, 0.93, 0.36 * sz], [0, 1, 0], STEEL, 0.03, 0.025)]
    for nm, y, z, r, col in PIPES:
        ins = nm == "p3"
        M.append(rod(nm, [-1.5, y, z], [1.5, y, z], r, col))
        # end flanges flush with the module ends, bolt holes cut in
        for sx in (-1, 1):
            M.append(rod(f"{nm}fe{sx}", [1.44 * sx, y, z], [1.5 * sx, y, z], r * 1.33, STEEL if col == TEAL else DSTEEL))
        if nm in JOINT:
            x0 = JOINT[nm]
            M += [rod(f"{nm}ja", [x0 - 0.06, y, z], [x0 - 0.006, y, z], r * 1.33, DSTEEL), rod(f"{nm}jb", [x0 + 0.006, y, z], [x0 + 0.06, y, z], r * 1.33, DSTEEL)]
            for k in range(6):
                a = math.radians(60 * k + 30)
                yy, zz = y + 0.82 * r * 1.33 * math.sin(a), z + 0.82 * r * 1.33 * math.cos(a)
                M += [rod(f"{nm}jn{k}", [x0 - 0.075, yy, zz], [x0 + 0.075, yy, zz], r * 0.1 + 0.006, STEEL)]
                M += [rod(f"{nm}jh{k}", [x0 - 0.075, yy, zz], [x0 - 0.06, yy, zz], r * 0.17 + 0.008, STEEL), rod(f"{nm}jt{k}", [x0 + 0.06, yy, zz], [x0 + 0.075, yy, zz], r * 0.17 + 0.008, STEEL)]
        # butt welds
        for x in (-1.15, 1.15):
            M.append(rod(f"{nm}w{x}", [x - 0.012, y, z], [x + 0.012, y, z], r + 0.01, "#4b5258"))
    # insulated p3: plastic wrap, steel bands, steel end caps
    P.append(rod("ins", [-1.3, 0.30, -0.21], [1.3, 0.30, -0.21], 0.125, CREAM))
    P.append(rod("ins2", [-1.3, 0.30, -0.21], [-0.9, 0.30, -0.21], 0.126, SAND))
    for k in range(9):
        M.append(rod(f"band{k}", [-1.2 + 0.3 * k - 0.015, 0.30, -0.21], [-1.2 + 0.3 * k + 0.015, 0.30, -0.21], 0.133, DSTEEL))
    M.append(rod("cap1", [-1.34, 0.30, -0.21], [-1.3, 0.30, -0.21], 0.14, DSTEEL)); M.append(rod("cap2", [1.3, 0.30, -0.21], [1.34, 0.30, -0.21], 0.14, DSTEEL))
    # straps (U-bolt rings) at brackets on the upper pipes
    for x in (-0.95, 0.0, 0.95):
        M += [tubex(f"s1{x}", x - 0.025, x + 0.025, 0.755, -0.15, 0.172, 0.158, TEAL), tubex(f"s2{x}", x - 0.025, x + 0.025, 0.715, 0.2, 0.122, 0.108, DTEAL)]
    # valve wheels
    for n, x, y, z, r, top in (("v1", -0.45, 0.755, -0.15, 0.16, 1.0), ("v2", 0.45, 0.715, 0.2, 0.11, 0.93)):
        M += [c(n + "b", [x, y, z], [0.24, r * 2 + 0.06, r * 2 + 0.06], DSTEEL, round=0.01),
              rod(n + "bn", [x, y + r, z], [x, top, z], 0.05, STEEL),
              rod(n + "st", [x, top - 0.03, z], [x, top + 0.06, z], 0.018, STEEL),
              c(n + "bf", [x, y, z + (r + 0.04)], [0.32, 0.04, 0.02], STEEL, round=0.002) if False else rod(n + "hb", [x, top, z], [x, top + 0.04, z], 0.04, DSTEEL)]
        wr = 0.13 if n == "v1" else 0.1
        A += [{"name": n + "w", "at": [0, 0, 0], "blend": 0, "children": [
            rod(n + "wo", [x, top + 0.01, z], [x, top + 0.05, z], wr, ORG, blend=0), rod(n + "wi", [x, top - 1, z], [x, top + 2, z], wr - 0.03, ORG, mode="sub", blend=0)]},
            c(n + "s1", [x, top + 0.03, z], [wr * 2 - 0.03, 0.03, 0.03], ORG, round=0), c(n + "s2", [x, top + 0.03, z], [0.03, 0.03, wr * 2 - 0.03], ORG, round=0)]
    for x in (-0.95, 0.0, 0.95):                      # accent bands on small pipe
        A.append(rod(f"ab{x}", [x - 0.03, 0.265, 0.315], [x + 0.03, 0.265, 0.315], 0.052, ORG))
    # end-flange bolt holes (last: they only touch the flanges)
    for nm, y, z, r, col in PIPES:
        n = 4 if nm == "p5" else 6
        for sx in (-1, 1):
            for k in range(n):
                a = math.radians(360 / n * k + 30)
                yy, zz = y + 0.8 * r * 1.33 * math.sin(a), z + 0.8 * r * 1.33 * math.cos(a)
                if nm == "p5":
                    continue
                M.append(rod(f"{nm}hl{sx}{k}", [1.5 * sx, yy, zz], [1.47 * sx, yy, zz], r * 0.1 + 0.006, DK, mode="sub"))
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


# =============================================================== duct with vent head
def duct():
    M, P, A = [], [], []
    for sz in (-1, 1):
        hazard_rail(M, A, -1.25, 1.25, 2.5, 0.07, 0.34 * sz, sz, 0.14, 0.08)
    Y0, Y1 = 0.3, 0.9                                   # duct y range (0.6 tall, 0.8 wide)
    YC = (Y0 + Y1) / 2
    secs = [("s0", -1.25, -0.72, STEEL), ("s1", -0.68, 0.68, TEAL), ("s2", 0.72, 1.25, STEEL)]
    for nm, a, b, col in secs:
        M.append(c(nm, [(a + b) / 2, YC, 0], [b - a, 0.6, 0.8], col, round=0.01))
    M.append(c("bridge", [0, YC, 0], [1.6, 0.55, 0.75], DSTEEL, round=0.004))       # keeps sections one piece behind the flanges
    # stands: posts, saddle beams
    for k, x in enumerate((-0.95, 0.95)):
        for sz in (-1, 1):
            M += [c(f"pst{k}{sz}", [x, 0.15, 0.34 * sz], [0.12, 0.2, 0.08], DSTEEL, round=0.004)]
        M += [c(f"sad{k}", [x, 0.27, 0], [0.16, 0.06, 0.84], DSTEEL, round=0.004)]
        for sz in (-1, 1):
            M.append(c(f"sd{k}{sz}", [x, 0.27, 0.3 * sz], [0.06, 0.08, 0.1], DK, mode="sub", round=0))
    # hanger straps (rings round the duct) with ears and bolts
    for k, x in enumerate((-0.95, 0.95)):
        M.append(rectring(f"str{k}", [x, YC, 0], [0.07, 0.68, 0.88], [0.09, 0.6, 0.8], DTEAL))
        for sz in (-1, 1):
            M += [c(f"ear{k}{sz}", [x, Y1 + 0.04, 0.3 * sz], [0.07, 0.08, 0.12], DTEAL, round=0.004), bolt(f"eb{k}{sz}", [x, Y1 + 0.08, 0.3 * sz], [0, 1, 0], STEEL, 0.025, 0.025)]
    # flanges: end, mid pairs
    for sx in (-1, 1):
        M.append(c(f"fe{sx}", [1.225 * sx, YC, 0], [0.05, 0.7, 0.9], DSTEEL, round=0.004))
        xm = 0.7 * sx
        M += [c(f"fa{sx}", [xm - 0.03, YC, 0], [0.05, 0.7, 0.9], DSTEEL, round=0.004), c(f"fb{sx}", [xm + 0.03, YC, 0], [0.05, 0.7, 0.9], DSTEEL, round=0.004),
              c(f"fg{sx}", [xm, YC, 0], [0.012, 0.6, 0.8], DK, mode="sub", round=0) if False else c(f"fg{sx}", [xm, YC, 0], [0.04, 0.62, 0.82], DSTEEL, round=0.002)]
        for k in range(5):
            for sz in (-1, 1):
                M.append(bolt(f"fbt{sx}{k}{sz}", [xm + 0.0, Y0 - 0.02 + 0.55 / 4 * k * 1.0 + 0.0, 0.46 * sz], [0, 0, sz], STEEL, 0.022, 0.015) if False else
                         rod(f"fbt{sx}{k}{sz}", [xm - 0.06, Y0 - 0.0 + 0.1 * k + 0.1, 0.45 * sz], [xm + 0.06, Y0 + 0.1 * k + 0.1, 0.45 * sz], 0.018, STEEL))
            for tz in (-1, 1):
                pass
        for k in range(4):
            M.append(rod(f"fbtop{sx}{k}", [xm - 0.06, Y1 + 0.035, -0.3 + 0.2 * k], [xm + 0.06, Y1 + 0.035, -0.3 + 0.2 * k], 0.018, STEEL))
            M.append(rod(f"fbbot{sx}{k}", [xm - 0.06, Y0 - 0.035, -0.3 + 0.2 * k], [xm + 0.06, Y0 - 0.035, -0.3 + 0.2 * k], 0.018, STEEL))
    # cross-break grooves and seams on the teal middle section (front and rear)
    for sz in (-1, 1):
        for k, (x, y) in enumerate(((-0.25, YC), (0.0, YC))):
            pass
        M += [c(f"cb1{sz}", [0.32, YC, 0.4 * sz], [0.5, 0.025, 0.03], DK, mode="sub", rotate=[0, 0, 28], round=0),
              c(f"cb2{sz}", [0.32, YC, 0.4 * sz], [0.5, 0.025, 0.03], DK, mode="sub", rotate=[0, 0, -28], round=0),
              c(f"sm{sz}", [0.0, Y1 - 0.12, 0.4 * sz], [1.36, 0.02, 0.03], DK, mode="sub", round=0)]
    M += [c(f"sm2{sz}", [0.0, Y0 + 0.12, 0.4 * sz], [1.36, 0.02, 0.03], DK, mode="sub", round=0) for sz in (-1, 1)]
    # branch riser on top: collar, square tube with louvre slots, open throat, stand-off posts
    BX = 0.3
    M += [c("rs", [BX, 1.0, 0], [0.34, 0.22, 0.34], STEEL, round=0.01),
          c("rcf", [BX, 0.92, 0], [0.5, 0.05, 0.5], DSTEEL, round=0.004)]
    for k in range(4):
        for sx in (-1, 1):
            M.append(c(f"rl{k}{sx}", [BX + 0.17 * sx, 1.0, -0.12 + 0.08 * k], [0.04, 0.11, 0.04], DK, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            M.append(bolt(f"rcb{sx}{sz}", [BX + 0.2 * sx, 0.945, 0.2 * sz], [0, 1, 0], STEEL, 0.025, 0.025))
    M.append(c("rtf", [BX, 1.1, 0], [0.46, 0.05, 0.46], DSTEEL, round=0.004))
    M.append(c("throat", [BX, 1.11, 0], [0.26, 0.2, 0.26], DK, mode="sub", round=0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            M += [c(f"sp{sx}{sz}", [BX + 0.19 * sx, 1.2, 0.19 * sz], [0.05, 0.16, 0.05], DTEAL, round=0.004),
                  bolt(f"spb{sx}{sz}", [BX + 0.19 * sx, 1.125, 0.19 * sz], [0, 1, 0], STEEL, 0.03, 0.02)]
    P.append({"name": "cap", "brush": "lathe", "at": [BX, 1.37, 0], "color": CREAM, "round": 0, "profile": [[0.0, -0.06], [0.33, -0.055], [0.36, -0.03], [0.3, 0.03], [0.17, 0.08], [0.0, 0.1]]})
    P.append(rod("capb", [BX, 1.3, 0], [BX, 1.305, 0], 0.355, CREAM)) if False else None
    P = [p for p in P if p]
    A.append(rod("caprim", [BX, 1.317, 0], [BX, 1.323, 0], 0.362, ORG)) if False else None
    A = [a for a in A if a]
    M.append(rod("cknob", [BX, 1.46, 0], [BX, 1.50, 0], 0.035, STEEL))
    # access panel front, small panel rear with latches
    P += [c("ap", [-0.3, YC, 0.415], [0.46, 0.34, 0.03], CREAM, round=0.006),
          c("apr", [-0.3, YC, 0.4325], [0.3, 0.2, 0.025], DK, mode="sub", round=0),
          c("ap2", [0.0, YC - 0.03, -0.415], [0.34, 0.24, 0.03], SAND, round=0.006),
          c("ap2r", [0.0, YC - 0.03, -0.4325], [0.22, 0.12, 0.025], DK, mode="sub", round=0)]
    A += [c("apa", [-0.3, YC, 0.4195], [0.25, 0.15, 0.018], ORG, round=0), c("ap2a", [0.0, YC - 0.03, -0.4195], [0.17, 0.08, 0.018], ORG, round=0)]
    for dx, dy in ((-0.2, -0.14), (0.2, -0.14), (-0.2, 0.14), (0.2, 0.14)):
        M.append(bolt(f"apb{dx}{dy}", [-0.3 + dx, YC + dy, 0.43], [0, 0, 1], STEEL, 0.018, 0.02))
    for dx in (-0.12, 0.12):
        M.append(bolt(f"apl{dx}", [dx, YC - 0.03 + 0.1, -0.43], [0, 0, -1], STEEL, 0.02, 0.025))
    M += [c("hd", [-0.3, YC - 0.1, 0.46], [0.2, 0.03, 0.03], STEEL, round=0.004),
          c("hs1", [-0.38, YC - 0.1, 0.44], [0.03, 0.03, 0.04], STEEL, round=0.004), c("hs2", [-0.22, YC - 0.1, 0.44], [0.03, 0.03, 0.04], STEEL, round=0.004)]
    # end flange bolt holes
    for sx in (-1, 1):
        for k in range(4):
            for dz in (-0.38, 0.38):
                M.append(rod(f"eh{sx}{k}{dz}", [1.25 * sx, Y0 + 0.07 + 0.15 * k, dz], [1.22 * sx, Y0 + 0.07 + 0.15 * k, dz], 0.018, DK, mode="sub"))
    return module([("Metal", 0.5, 0.85, M), ("Plastic", 0.45, 0, P), ("Accent", 0.6, 0.1, A)])


T = {"street_sign_frame": ("architecture/street", sign), "util_pipe_run": ("architecture/utilities", pipes), "util_duct_vent": ("architecture/utilities", duct)}
if __name__ == "__main__":
    for name in sys.argv[1:]:
        cat, fn = T[name]
        d = ROOT / "cyberpunk" / cat / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
