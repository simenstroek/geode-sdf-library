"""Cyberpunk lighting: neon tube frame, holo-ad pylon, heavy street lamp.
python tools/designs/light_neon_arm.py light_neon_arm light_holo_pylon light_street_lamp"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, DSAGE, YEL, RB, BLUE, CONC = "#d9bd8a", "#9bb08a", "#6f8460", "#e6b828", "#a4523c", "#7d95a8", "#d6cfbd"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return {"name": n, "brush": "cube", "at": [R(v) for v in at], "size": [R(v) for v in size], "color": col, "blend": 0, **k}


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": [R(v) for v in a], "to": [R(v) for v in b], "radius": R(r), "color": col, "blend": 0, **k}


def grp(n, kids, at=(0, 0, 0), **k):
    return {"name": n, "at": list(at), "blend": 0, "children": kids, **k}


def bolt(n, p, d, r=0.02, h=0.02, col=STEEL):
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


def module(layers):
    return {"layers": [{"name": n, "roughness": r, "metallic": m, "shapes": s} for n, r, m, s in layers]}


def hazard(M, A, n, ctr, w, h, ax, sg, col=ORG, depth=0.024, pitch=0.12):
    """recess in M on the face at ctr (ax 'z' or 'x', sign sg), diagonal stripes in A"""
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


def slots(n, at, size, col, nx=1, ny=1, nz=1, dx=0, dy=0, dz=0):
    return c(n, at, size, col, mode="sub", round=0, repeat={"linear": [nx, ny, nz], "steps": [dx, dy, dz]})


# ---------------------------------------------------------------- neon frame
def neon():
    M, P, W, G, A = [], [], [], [], []
    ZT, D, TW = 0.08, 0.1, 0.1                       # tube centre z, depth, width
    # backplate: red-brown steel, lip, windows
    M += [c("plate", [0, 0.9, -0.1], [2.0, 1.2, 0.1], RB, round=0.006),
          c("lipt", [0, 1.47, -0.03], [2.0, 0.06, 0.05], DSTEEL), c("lipb", [0, 0.33, -0.03], [2.0, 0.06, 0.05], DSTEEL),
          c("lipl", [-0.97, 0.9, -0.03], [0.06, 1.2, 0.05], DSTEEL), c("lipr", [0.97, 0.9, -0.03], [0.06, 1.2, 0.05], DSTEEL),
          rod("eye", [-0.38, 0.9, -0.2], [-0.38, 0.9, 0.0], 0.12, DK, mode="sub"),
          slots("sl", [0.0, 1.15, -0.1], [0.08, 0.28, 0.3], DK, ny=2, dy=-0.5),
          slots("sv", [0.6, 1.4, -0.1], [0.28, 0.05, 0.3], DK, nx=2, dx=0.0)]
    M += [bolt(f"pb{i}{j}", [x, y, -0.05], [0, 0, 1], 0.03, 0.025) for i, x in enumerate((-0.93, 0.93)) for j, y in enumerate((0.36, 1.44))]
    # glass tubes (square chunky sections): border with four corner arcs, ring, bolt
    def seg(n, p, q, col):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        return c(n, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, ZT], [L, TW, D], col, rotate=[0, 0, a], round=0.25)

    def arc(n, cx, cy, Rr, sx, sy, col):
        return grp(n, [rod(n + "o", [0, 0, ZT - D / 2], [0, 0, ZT + D / 2], Rr + TW / 2, col),
                       rod(n + "i", [0, 0, ZT - D], [0, 0, ZT + D], Rr - TW / 2, col, mode="sub"),
                       c(n + "q", [sx * 0.5, sy * 0.5, ZT], [1, 1, 1], col, mode="intersect", round=0)], at=[cx, cy, 0])
    PINK, CY, YL = "#ff3b8d", "#3fe8ff", "#ffe14a"
    cx, cy, rc = 0.65, 0.9, 0.2
    hy = 0.5
    G += [seg("bt", [-cx, cy + hy], [cx, cy + hy], PINK), seg("bb", [-cx, cy - hy], [cx, cy - hy], PINK),
          seg("bl", [-cx - rc, cy - hy + rc], [-cx - rc, cy + hy - rc], PINK), seg("br", [cx + rc, cy - hy + rc], [cx + rc, cy + hy - rc], PINK)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.append(arc(f"ar{sx}{sy}", sx * cx, cy + sy * (hy - rc), rc, sx, sy, PINK))
    G += [grp("ring", [rod("ro", [0, 0, ZT - D / 2], [0, 0, ZT + D / 2], 0.31, CY), rod("ri", [0, 0, ZT - D], [0, 0, ZT + D], 0.21, CY, mode="sub")], at=[-0.38, 0.9, 0])]
    bp = [(0.38, 1.22), (0.2, 0.92), (0.6, 0.92), (0.42, 0.58)]
    G += [seg(f"bo{i}", bp[i], bp[i + 1], YL) for i in range(3)]
    G += [c(f"bj{i}", [p[0], p[1], ZT], [TW, TW, D], YL, round=0.25) for i, p in enumerate(bp)]
    # standoffs, clamp straps and bolts
    pts = [(0, cy + hy, "h"), (-0.4, cy + hy, "h"), (0.4, cy + hy, "h"), (0, cy - hy, "h"), (-0.4, cy - hy, "h"), (0.4, cy - hy, "h"),
           (-cx - rc, cy, "v"), (cx + rc, cy, "v"), (-cx - rc, cy + 0.2, "v"), (cx + rc, cy - 0.2, "v"),
           (-0.38, 0.9 + 0.26, "h"), (-0.38, 0.9 - 0.26, "h"), (-0.38 - 0.26, 0.9, "v"), (-0.38 + 0.26, 0.9, "v")]
    for i, (x, y, o) in enumerate(pts):
        M += [rod(f"so{i}", [x, y, -0.05], [x, y, 0.05], 0.04, DSTEEL),
              c(f"st{i}", [x, y, ZT], [0.06, 0.15, 0.14] if o == "h" else [0.15, 0.06, 0.14], STEEL, round=0.004),
              bolt(f"sb{i}", [x, y, 0.15], [0, 0, 1], 0.02, 0.02)]
    for i, p in enumerate(bp):
        M += [rod(f"bso{i}", [p[0], p[1], -0.05], [p[0], p[1], 0.05], 0.04, DSTEEL), bolt(f"bsb{i}", [p[0], p[1], 0.13], [0, 0, 1], 0.025, 0.03, DSTEEL)]
    # power-lead boot on the bottom run
    P += [c("boot", [0.8, cy - hy, ZT], [0.2, 0.2, 0.2], CREAM, round=0.02), c("bseam", [0.8, cy - hy, ZT + 0.1], [0.2, 0.012, 0.02], DK, mode="sub", round=0)]
    P += [slots("bvent", [0.8, cy - hy + 0.1, ZT], [0.1, 0.025, 0.12], DK, ny=2, dy=-0.0)] if False else []
    A += [c("bdot", [0.8, cy - hy, ZT + 0.101], [0.07, 0.04, 0.01], ORG, round=0)]
    # legs, feet, braces
    for s in (-1, 1):
        k = "r" if s > 0 else "l"
        x = 0.7 * s
        M += [c("foot" + k, [x, 0.06, -0.05], [0.46, 0.12, 0.5], BLUE, round=0.01),
              c("leg" + k, [x, 0.22, -0.1], [0.16, 0.2, 0.16], DSTEEL), c("lcap" + k, [x, 0.14, -0.1], [0.24, 0.04, 0.24], STEEL, round=0.004),
              rod("brc" + k, [x, 0.12, -0.28], [x, 0.62, -0.17], 0.035, STEEL)]
        M += [bolt(f"fb{k}{i}", [x + dx, 0.12, -0.05 + dz], [0, 1, 0], 0.025, 0.02) for i, (dx, dz) in enumerate(((-0.17, -0.2), (0.17, -0.2), (-0.17, 0.15), (0.17, 0.15)))]
        hazard(M, A, "hzf" + k, [x, 0.06, 0.2], 0.34, 0.07, "z", 1, pitch=0.06, depth=0.015)
        hazard(M, A, "hzb" + k, [x, 0.06, -0.3], 0.34, 0.07, "z", -1, col=YEL, pitch=0.06, depth=0.015)
    # rear: ribs, plywood board, junction box, conduit
    M += [c("rb1", [0, 0.45, -0.175], [1.9, 0.07, 0.05], DSTEEL), c("rb2", [0, 1.35, -0.175], [1.9, 0.07, 0.05], DSTEEL)]
    M += [c(f"rv{i}", [x, 0.9, -0.175], [0.07, 0.95, 0.05], DSTEEL) for i, x in enumerate((-0.8, -0.3, 0.9))]
    W += [c("board", [0.55, 0.62, -0.17], [0.62, 0.5, 0.06], PLY, round=0.01)]
    P += [c("jbox", [0.55, 0.62, -0.25], [0.5, 0.4, 0.14], CREAM, round=0.01),
          slots("jv", [0.55, 0.77, -0.32], [0.34, 0.025, 0.1], DK, ny=3, dy=-0.05)]
    hazard(P, A, "hzj", [0.55, 0.5, -0.32], 0.4, 0.1, "z", -1, pitch=0.07, depth=0.015)
    M += [bolt(f"jb{i}", [0.55 + dx, 0.62 + dy, -0.32], [0, 0, -1], 0.02, 0.02) for i, (dx, dy) in enumerate(((-0.2, 0.17), (0.2, 0.17), (-0.2, -0.17), (0.2, -0.17)))]
    M += [rod("cond", [0.55, 0.82, -0.25], [0.55, 1.35, -0.25], 0.035, STEEL), c("cl1", [0.55, 1.1, -0.22], [0.1, 0.05, 0.1], DSTEEL), c("cl2", [0.55, 1.3, -0.22], [0.1, 0.05, 0.1], DSTEEL)]
    return module([("Metal", 0.5, 0.7, M), ("Plastic", 0.45, 0, P), ("Wood", 0.8, 0, W), ("Glow", 0.1, 0, G), ("Accent", 0.6, 0.1, A)])


# ---------------------------------------------------------------- holo pylon
def taper(n, y0, y1, hx0, hx1, hz0, hz1, col):
    kids = [c(n + "b", [0, (y0 + y1) / 2, 0], [2 * hx0, y1 - y0, 2 * hz0], col, round=0.01)]
    dy = y1 - y0
    for ax, h0, h1 in (("x", hx0, hx1), ("z", hz0, hz1)):
        phi = math.degrees(math.atan2(h0 - h1, dy)); nn = math.hypot(dy, h0 - h1)
        for s in (-1, 1):
            nr = (s * dy / nn, (h0 - h1) / nn)                   # outward normal (along ax, y)
            mid = (s * (h0 + h1) / 2, (y0 + y1) / 2)
            ctr = (mid[0] + nr[0] * 1.0, mid[1] + nr[1] * 1.0)
            at = [ctr[0], ctr[1], 0] if ax == "x" else [0, ctr[1], ctr[0]]
            rot = [0, 0, s * phi] if ax == "x" else [-s * phi, 0, 0]
            size = [2.0, 3.0, 3.0] if ax == "x" else [3.0, 3.0, 2.0]
            kids.append(c(f"{n}w{ax}{s}", at, size, col, mode="sub", rotate=rot, round=0))
    return grp(n, kids)


def head(tag, x, sg, tilt=15):
    z = lambda v: v * sg
    P = [c(tag + "h", [0, 0, z(-0.05)], [0.3, 0.28, 0.4], CREAM, round=0.02),
         slots(tag + "hv", [0, 0.14, z(-0.12)], [0.2, 0.05, 0.03], DK, nz=4, dz=z(0.07))]
    Mt = [grp(tag + "hood", [c(tag + "hd", [0, 0, z(0.26)], [0.4, 0.36, 0.22], DSTEEL, round=0.01),
                              c(tag + "bore", [0, 0, z(0.29)], [0.31, 0.27, 0.2], DK, mode="sub", round=0)]),
          c(tag + "chl", [-0.16, -0.03, 0], [0.04, 0.32, 0.28], STEEL, round=0.004), c(tag + "chr", [0.16, -0.03, 0], [0.04, 0.32, 0.28], STEEL, round=0.004),
          c(tag + "fin", [0, 0.17, z(-0.05)], [0.28, 0.03, 0.3], DSTEEL, round=0.004)]
    Mt += [bolt(tag + "pv%d" % s, [0.18 * s, -0.03, 0], [s, 0, 0], 0.03, 0.02) for s in (-1, 1)]
    Mt += [c(tag + "ribs", [0, 0.19, z(-0.05)], [0.24, 0.025, 0.04], STEEL, round=0.002, repeat={"linear": [1, 1, 4], "steps": [0, 0, z(0.07)]})]
    Gl = [c(tag + "lens", [0, 0, z(0.18)], [0.31, 0.27, 0.05], "#aef4ff", round=0.004)]
    Gw = [c(tag + "led", [0.155, 0.06, z(0.0)], [0.012, 0.05, 0.1], "#ff3b8d", round=0)]
    rot = [sg * tilt, 0, 0]
    mk = lambda ch: grp(tag, ch, at=[x, 3.36, 0], rotate=rot)
    return mk(P), mk(Mt), mk(Gl), mk(Gw)


def pylon():
    C, M, P, GL, GW, A = [], [], [], [], [], []
    C += [c("plinth", [0, 0.175, 0], [1.0, 0.35, 0.8], CONC, round=0.006), taper("tap", 0.35, 0.95, 0.46, 0.26, 0.36, 0.24, CONC)]
    hazard(C, A, "hzf", [0, 0.14, 0.4], 0.7, 0.14, "z", 1, depth=0.02)
    hazard(C, A, "hzb", [0, 0.14, -0.4], 0.7, 0.14, "z", -1, col=YEL, depth=0.02)
    hazard(C, A, "hzl", [-0.5, 0.14, 0], 0.5, 0.14, "x", -1, col=YEL, depth=0.02)
    hazard(C, A, "hzr", [0.5, 0.14, 0], 0.5, 0.14, "x", 1, depth=0.02)
    C += [c("tagrec", [0, 0.28, 0.4], [0.22, 0.09, 0.05], DK, mode="sub", round=0)]
    M += [c("tagpl", [0, 0.28, 0.385], [0.2, 0.07, 0.02], STEEL, round=0.002)]
    # slots in taper faces: surface z(y) = 0.36 - (y-0.35)*0.2
    sz = lambda y: 0.36 - (y - 0.35) * 0.2
    for s in (-1, 1):
        for i, y in enumerate((0.5, 0.62, 0.74)):
            C.append(c(f"ts{s}{i}", [0, y, s * sz(y)], [0.3, 0.04, 0.16], DK, mode="sub", round=0))
        C.append(c(f"tss{s}", [s * (0.46 - (0.62 - 0.35) * 0.3333), 0.62, 0], [0.16, 0.3, 0.3], DK, mode="sub", round=0)) if False else None
    C = [x for x in C if x]
    # flange, mast, collars, gussets
    M += [c("flange", [0, 0.975, 0], [0.56, 0.05, 0.5], DSTEEL, round=0.004), rod("mast", [0, 0.97, 0], [0, 3.05, 0], 0.14, TEAL),
          rod("col1", [0, 1.3, 0], [0, 1.38, 0], 0.17, DTEAL), rod("col2", [0, 2.45, 0], [0, 2.53, 0], 0.17, DTEAL), rod("col0", [0, 1.0, 0], [0, 1.12, 0], 0.2, DTEAL)]
    M += [c(f"gu{i}", [0.19 * dx, 1.08, 0.19 * dz], [0.07 if dx else 0.1, 0.16, 0.07 if dz else 0.1], DSTEEL, round=0.004) for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]
    M += [bolt(f"fb{i}", [dx * 0.23, 1.0, dz * 0.2], [0, 1, 0], 0.03, 0.03, STEEL) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # hand-hole plate with bolts, front junction box, rear junction box
    M += [c("hh", [0, 1.12, 0.145], [0.17, 0.24, 0.025], DSTEEL, round=0.003)]
    M += [bolt(f"hb{i}", [dx * 0.065, 1.12 + dy * 0.1, 0.157], [0, 0, 1], 0.015, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    P += [c("jf", [0, 1.75, 0.2], [0.34, 0.44, 0.2], CREAM, round=0.012), slots("jfv", [0, 1.9, 0.3], [0.24, 0.025, 0.1], DK, ny=3, dy=-0.05),
          c("jr", [0, 2.2, -0.2], [0.3, 0.36, 0.16], CREAM, round=0.012), slots("jrv", [0, 2.32, -0.28], [0.2, 0.025, 0.1], DK, ny=3, dy=-0.05)]
    hazard(P, A, "hzj", [0, 1.6, 0.3], 0.26, 0.07, "z", 1, depth=0.012, pitch=0.06)
    hazard(P, A, "hzk", [0, 2.08, -0.28], 0.22, 0.07, "z", -1, col=YEL, depth=0.012, pitch=0.06)
    M += [bolt(f"jfb{i}", [dx * 0.14, 1.75 + dy * 0.19, 0.3], [0, 0, 1], 0.018, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    M += [bolt(f"jrb{i}", [dx * 0.12, 2.2 + dy * 0.16, -0.28], [0, 0, -1], 0.018, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # conduits and clamps
    M += [rod("cd1", [0.165, 1.0, 0], [0.165, 3.05, 0], 0.035, DSTEEL), rod("cd2", [-0.15, 2.4, -0.2], [-0.15, 3.05, -0.05], 0.03, DSTEEL),
          rod("cd3", [0, 1.97, 0.2], [0.165, 1.97, 0.05], 0.03, DSTEEL)]
    M += [c(f"cl{i}", [0.165, y, 0], [0.12, 0.05, 0.1], STEEL, round=0.003) for i, y in enumerate((1.5, 2.1, 2.7))]
    # yoke and heads
    M += [c("xbar", [0, 3.1, 0], [0.96, 0.16, 0.24], DSTEEL, round=0.006), c("xcap", [0, 3.0, 0], [0.5, 0.06, 0.4], DTEAL, round=0.004)]
    M += [bolt(f"xb{i}", [0.43 * s, 3.18, 0.0], [0, 1, 0], 0.03, 0.02) for i, s in enumerate((-1, 1))]
    for tag, x, sg in (("hf", -0.27, 1), ("hr", 0.27, -1)):
        a, b, g, w = head(tag, x, sg)
        P.append(a); M.append(b); GL.append(g); GW.append(w)
    M += [c(f"hbase{i}", [x, 3.2, 0], [0.4, 0.06, 0.3], STEEL, round=0.004) for i, x in enumerate((-0.27, 0.27))]
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.8, M), ("Plastic", 0.45, 0, P), ("Glass", 0.1, 0, GL), ("Glow", 0.1, 0, GW), ("Accent", 0.6, 0.1, A)])


# ---------------------------------------------------------------- street lamp
def lamp():
    C, M, P, GL, A = [], [], [], [], []
    C += [c("base", [0, 0.225, 0], [0.6, 0.45, 0.6], CONC, round=0.01),
          c("tagrec", [0, 0.33, 0.3], [0.26, 0.12, 0.06], DK, mode="sub", round=0)]
    M += [c("tagpl", [0, 0.33, 0.28], [0.22, 0.08, 0.03], STEEL, round=0.002)]
    M += [bolt(f"tgb{i}", [0.09 * s, 0.33, 0.295], [0, 0, 1], 0.012, 0.01) for i, s in enumerate((-1, 1))]
    hazard(C, A, "hzf", [0, 0.13, 0.3], 0.46, 0.12, "z", 1, col=YEL, depth=0.02, pitch=0.09)
    hazard(C, A, "hzb", [0, 0.13, -0.3], 0.46, 0.12, "z", -1, depth=0.02, pitch=0.09)
    hazard(C, A, "hzl", [-0.3, 0.13, 0], 0.46, 0.12, "x", -1, depth=0.02, pitch=0.09)
    hazard(C, A, "hzr", [0.3, 0.13, 0], 0.46, 0.12, "x", 1, col=YEL, depth=0.02, pitch=0.09)
    C += [slots("bv", [0, 0.33, -0.3], [0.3, 0.025, 0.1], DK, ny=2, dy=-0.06)]
    M += [c("fl", [0, 0.47, 0], [0.38, 0.04, 0.38], DSAGE, round=0.004), rod("post", [0, 0.49, 0], [0, 4.9, 0], 0.14, SAGE),
          rod("col0", [0, 0.49, 0], [0, 0.66, 0], 0.2, DSAGE), rod("col1", [0, 2.0, 0], [0, 2.08, 0], 0.17, DSAGE), rod("col2", [0, 3.6, 0], [0, 3.68, 0], 0.17, DSAGE)]
    M += [bolt(f"an{i}", [dx * 0.15, 0.51, dz * 0.15], [0, 1, 0], 0.035, 0.05) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    M += [c(f"gu{i}", [0.17 * dx, 0.62, 0.17 * dz], [0.06 if dx else 0.08, 0.2, 0.06 if dz else 0.08], DSAGE, round=0.004) for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]
    # hand-hole door
    M += [c("door", [0, 1.1, 0.138], [0.17, 0.36, 0.03], DSTEEL, round=0.003), c("dlatch", [0, 1.1, 0.16], [0.05, 0.1, 0.025], STEEL, round=0.003)]
    M += [bolt(f"db{i}", [dx * 0.06, 1.1 + dy * 0.14, 0.153], [0, 0, 1], 0.015, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # plug box with cable loop (solid half-ring, legs up into the box)
    P += [c("plug", [0, 2.62, 0.14], [0.34, 0.16, 0.14], YEL, round=0.01), slots("plv", [0, 2.62, 0.22], [0.22, 0.03, 0.04], DK, ny=2, dy=0.06)]
    M += [grp("loop", [rod("lo", [0, 0, 0.0], [0, 0, 0.07], 0.14, "#e8801e"), rod("li", [0, 0, -0.1], [0, 0, 0.2], 0.08, DK, mode="sub"),
                       c("lq", [0, -0.5, 0.0], [1, 1, 1], "#e8801e", mode="intersect", round=0)], at=[0, 2.4, 0.17]),
          c("lg1", [-0.11, 2.52, 0.17], [0.06, 0.2, 0.07], "#e8801e", round=0.004), c("lg2", [0.11, 2.52, 0.17], [0.06, 0.2, 0.07], "#e8801e", round=0.004)]
    # rear: conduit, clamps, junction box
    M += [rod("cond", [0, 0.6, -0.155], [0, 4.5, -0.155], 0.03, DSTEEL)]
    M += [c(f"cc{i}", [0, y, -0.14], [0.12, 0.05, 0.1], STEEL, round=0.003) for i, y in enumerate((1.0, 1.9, 2.8, 3.8))]
    P += [c("jb", [0, 1.6, -0.23], [0.3, 0.4, 0.14], CREAM, round=0.01), slots("jbv", [0, 1.74, -0.3], [0.2, 0.025, 0.1], DK, ny=3, dy=-0.05)]
    hazard(P, A, "hzj", [0, 1.5, -0.3], 0.24, 0.07, "z", -1, depth=0.012, pitch=0.06)
    M += [bolt(f"jbb{i}", [dx * 0.12, 1.6 + dy * 0.17, -0.3], [0, 0, -1], 0.016, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # top: cap, arm, brace, fixture
    M += [rod("cap", [0, 4.9, 0], [0, 4.97, 0], 0.17, DSAGE, round=0.01), rod("arc", [0, 4.55, 0], [0, 4.78, 0], 0.18, DSAGE),
          rod("arm", [0, 4.7, 0], [0.82, 4.8, 0], 0.07, SAGE), rod("brace", [0, 4.15, 0], [0.55, 4.76, 0], 0.05, DSAGE)]
    M += [c("bpl", [0.0, 4.15, 0.0], [0.14, 0.1, 0.12], STEEL, round=0.004)]
    M += [grp("rim", [c("rimb", [1.05, 4.775, 0], [0.74, 0.11, 0.38], DSTEEL, round=0.008),
                      c("rimc", [1.05, 4.7, 0], [0.62, 0.12, 0.26], DK, mode="sub", round=0)])]
    M += [bolt(f"rbt{i}", [1.05 + dx * 0.31, 4.83, dz * 0.16], [0, 1, 0], 0.02, 0.015) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    P += [c("hous", [1.05, 4.9, 0], [0.7, 0.16, 0.34], YEL, round=0.012), slots("hv", [1.05, 4.98, 0], [0.04, 0.03, 0.22], DK, nx=5, dx=0.1),
          slots("hvs", [1.05, 4.9, 0.17], [0.4, 0.04, 0.04], DK, ny=1)]
    GL += [c("lens", [1.05, 4.775, 0], [0.58, 0.05, 0.24], "#fff0b0", round=0.004)]
    return module([("Metal", 0.5, 0.7, M), ("Concrete", 0.95, 0, C), ("Plastic", 0.45, 0, P), ("Glass", 0.1, 0, GL), ("Accent", 0.6, 0.1, A)])


T = {"light_neon_arm": neon, "light_holo_pylon": pylon, "light_street_lamp": lamp}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = ROOT / "cyberpunk" / "props" / "lighting" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
