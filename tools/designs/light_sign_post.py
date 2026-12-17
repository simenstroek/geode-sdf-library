"""Cyberpunk lighting: stacked sign post, floodlight bank.
python tools/designs/light_sign_post.py light_sign_post light_floodlight_tower"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from render import ROOT
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214"
PLY, SAGE, DSAGE, YEL, RB, BLUE, CONC = "#d9bd8a", "#9bb08a", "#6f8460", "#e6b828", "#a4523c", "#7d95a8", "#d6cfbd"
DRB = "#7a3a2a"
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


def corners(prefix, cx, cy, hw, hh, z, d, r=0.02, h=0.025, col=STEEL):
    return [bolt(f"{prefix}{i}", [cx + sx * hw, cy + sy * hh, z], d, r, h, col) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]


# ================================================================ sign post
def glyph(kind, w, h, col, z=0.27):
    """cut-outs through the plate, local x/y, no islands"""
    out = []
    def bar(n, x, y, L, t, ang):
        out.append(c(n, [x, y, z], [L, t, 0.3], col, mode="sub", rotate=[0, 0, ang], round=0))
    if kind in ("right", "up"):
        th = 0 if kind == "right" else 90
        ct, st = math.cos(math.radians(th)), math.sin(math.radians(th))
        rp = lambda x, y: (x * ct - y * st, x * st + y * ct)
        m = min(w, h)
        sx, sy = rp(-0.12 * m * 1.2, 0)
        # shaft
        L = 0.62 * m
        out.append(c("shaft", [sx, sy, z], [L if th == 0 else 0.2 * m, 0.2 * m if th == 0 else L, 0.3], col, mode="sub", round=0))
        for s in (1, -1):
            px, py = rp(0.16 * m, s * 0.17 * m)
            bar(f"hd{s}", px, py, 0.5 * m, 0.16 * m, th - s * 45)
    elif kind == "cross":
        m = min(w, h)
        for s in (1, -1):
            bar(f"x{s}", 0, 0, 0.82 * m, 0.17 * m, s * 45)
    elif kind == "bars":
        m = min(w, h)
        for i, yy in enumerate((-0.25, 0, 0.25)):
            out.append(c(f"b{i}", [0, yy * h, z], [0.62 * w, 0.13 * h, 0.3], col, mode="sub", round=0))
    return out


def board(tag, a, y, w, h, pcol, fcol, kind, gcol, rear=None):
    zc = 0.27
    P = [c("pl", [0, 0, zc], [w - 0.02, h - 0.02, 0.1], pcol, round=0.006)] + glyph(kind, w, h, gcol)
    W = [c("ply", [0, 0, 0.195], [w - 0.18, h - 0.18, 0.05], PLY, round=0.004)]
    M = [c("ft", [0, h / 2 - 0.045, zc], [w, 0.09, 0.15], fcol, round=0.006), c("fb", [0, -h / 2 + 0.045, zc], [w, 0.09, 0.15], fcol, round=0.006),
         c("fl", [-w / 2 + 0.045, 0, zc], [0.09, h - 0.18, 0.15], fcol, round=0.006), c("fr", [w / 2 - 0.045, 0, zc], [0.09, h - 0.18, 0.15], fcol, round=0.006)]
    M += corners("cb", 0, 0, w / 2 - 0.045, h / 2 - 0.045, zc + 0.075, [0, 0, 1])
    for i, s in enumerate((1, -1)):
        yy = s * (h / 2 - 0.22)
        M += [c(f"rib{i}", [0, yy, 0.135], [w - 0.22, 0.09, 0.07], DSTEEL, round=0.004),
              rod(f"col{i}", [0, yy - 0.06, 0], [0, yy + 0.06, 0], 0.215, DSTEEL, round=0.01),
              c(f"clb{i}", [0, yy, 0.205], [0.14, 0.16, 0.08], DSTEEL, round=0.004)]
        M += [bolt(f"rb{i}{j}", [x, yy, 0.1], [0, 0, -1], 0.022, 0.02) for j, x in enumerate((-w / 2 + 0.2, w / 2 - 0.2))]
    for i, x in enumerate((-w / 4, w / 4)):
        M.append(c(f"rv{i}", [x, 0, 0.135], [0.08, h - 0.5, 0.07], DSTEEL, round=0.004))
    mk = lambda n, ch: grp(tag + n, ch, at=[0, y, 0], rotate=[0, a, 0])
    return mk("P", P), mk("M", M), mk("W", W)


def sign_post():
    M, C, P, W, A = [], [], [], [], []
    C += [c("base", [0, 0.25, 0], [0.9, 0.5, 0.9], CONC, round=0.01), c("tagrec", [0, 0.36, 0.45], [0.26, 0.12, 0.06], DK, mode="sub", round=0)]
    for k, (ax, sg, x, z) in enumerate((("z", 1, 0, 0.45), ("z", -1, 0, -0.45), ("x", 1, 0.45, 0), ("x", -1, -0.45, 0))):
        hazard(C, A, f"hz{k}", [x, 0.14, z], 0.6, 0.14, ax, sg, col=ORG if k % 2 == 0 else YEL, depth=0.02)
    C += [slots("bv", [0, 0.38, -0.45], [0.36, 0.03, 0.1], DK, ny=3, dy=-0.07)]
    M += [c("tagpl", [0, 0.36, 0.43], [0.2, 0.08, 0.02], STEEL, round=0.002)]
    M += [c("fl", [0, 0.52, 0], [0.5, 0.05, 0.5], DSAGE, round=0.004), rod("post", [0, 0.5, 0], [0, 4.5, 0], 0.16, SAGE),
          rod("col0", [0, 0.5, 0], [0, 0.72, 0], 0.23, DSAGE), rod("cap", [0, 4.5, 0], [0, 4.62, 0], 0.2, DSAGE),
          rod("cap2", [0, 4.62, 0], [0, 4.68, 0], 0.12, STEEL)]
    M += [bolt(f"an{i}", [dx * 0.2, 0.545, dz * 0.2], [0, 1, 0], 0.035, 0.05) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    M += [c(f"gu{i}", [0.21 * dx, 0.68, 0.21 * dz], [0.07 if dx else 0.1, 0.22, 0.07 if dz else 0.1], DSAGE, round=0.004) for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]
    # hand-hole plate
    M += [c("hh", [0, 1.1, 0.16], [0.18, 0.3, 0.03], DSTEEL, round=0.003)]
    M += corners("hb", 0, 1.1, 0.065, 0.11, 0.18, [0, 0, 1], 0.015, 0.015)
    # rear conduit and junction box
    P += [c("jb", [0, 1.55, -0.26], [0.36, 0.46, 0.18], CREAM, round=0.012), slots("jbv", [0, 1.68, -0.35], [0.26, 0.03, 0.1], DK, ny=3, dy=-0.06)]
    hazard(P, A, "hzj", [0, 1.38, -0.35], 0.28, 0.07, "z", -1, col=ORG, depth=0.012, pitch=0.06)
    M += corners("jbb", 0, 1.55, 0.14, 0.19, -0.35, [0, 0, -1], 0.018, 0.015)
    M += [rod("cond", [0.0, 1.7, -0.19], [0, 4.2, -0.19], 0.035, DSTEEL)]
    M += [c(f"cc{i}", [0, y, -0.17], [0.12, 0.05, 0.1], STEEL, round=0.003) for i, y in enumerate((2.0, 2.6, 3.2, 3.9))]
    # boards: (tag, angle, y, w, h, plate, frame, glyph, cut colour)
    specs = [("A", 0, 3.85, 1.9, 1.1, CREAM, DSTEEL, "right", ORG), ("B", 90, 2.85, 1.3, 0.8, YEL, RB, "cross", DK),
             ("C", 180, 1.95, 1.0, 0.6, BLUE, DSTEEL, "bars", DK), ("D", -90, 2.75, 0.9, 0.55, SAGE, DSAGE, "up", DK)]
    bp, bm, bw = [], [], []
    for s in specs:
        p, m, w_ = board(*s); bp.append(p); bm.append(m); bw.append(w_)
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.7, M + bm), ("Plastic", 0.45, 0, P + bp), ("Wood", 0.8, 0, W + bw), ("Accent", 0.6, 0.1, A)])


# ================================================================ floodlight tower
def taper(n, y0, y1, hx0, hx1, hz0, hz1, col):
    kids = [c(n + "b", [0, (y0 + y1) / 2, 0], [2 * hx0, y1 - y0, 2 * hz0], col, round=0.01)]
    dy = y1 - y0
    for ax, h0, h1 in (("x", hx0, hx1), ("z", hz0, hz1)):
        phi = math.degrees(math.atan2(h0 - h1, dy)); nn = math.hypot(dy, h0 - h1)
        for s in (-1, 1):
            nr = (s * dy / nn, (h0 - h1) / nn)
            mid = (s * (h0 + h1) / 2, (y0 + y1) / 2)
            ctr = (mid[0] + nr[0] * 1.0, mid[1] + nr[1] * 1.0)
            at = [ctr[0], ctr[1], 0] if ax == "x" else [0, ctr[1], ctr[0]]
            rot = [0, 0, s * phi] if ax == "x" else [-s * phi, 0, 0]
            size = [2.0, 3.0, 3.0] if ax == "x" else [3.0, 3.0, 2.0]
            kids.append(c(f"{n}w{ax}{s}", at, size, col, mode="sub", rotate=rot, round=0))
    return grp(n, kids)


def lamp(tag, x, y, z, tilt=10):
    P = [c(tag + "h", [0, 0, -0.05], [0.32, 0.3, 0.4], CREAM, round=0.02),
         slots(tag + "hv", [0, 0.15, -0.12], [0.2, 0.05, 0.03], DK, nz=4, dz=0.07),
         slots(tag + "rv", [0, 0, -0.25], [0.2, 0.03, 0.04], DK, ny=3, dy=0.07)]
    Mt = [grp(tag + "hood", [c(tag + "hd", [0, 0, 0.26], [0.42, 0.38, 0.22], DTEAL if int(x * 10) % 2 else DSTEEL, round=0.01),
                              c(tag + "bore", [0, 0, 0.29], [0.33, 0.29, 0.2], DK, mode="sub", round=0)]),
          c(tag + "chl", [-0.17, -0.03, 0], [0.04, 0.34, 0.3], STEEL, round=0.004), c(tag + "chr", [0.17, -0.03, 0], [0.04, 0.34, 0.3], STEEL, round=0.004),
          c(tag + "fin", [0, 0.18, -0.05], [0.28, 0.03, 0.3], DSTEEL, round=0.004),
          c(tag + "ribs", [0, 0.2, -0.05], [0.24, 0.025, 0.04], STEEL, round=0.002, repeat={"linear": [1, 1, 4], "steps": [0, 0, 0.07]})]
    Gl = [c(tag + "lens", [0, 0, 0.18], [0.33, 0.29, 0.05], "#aef4ff", round=0.004)]
    mk = lambda ch: grp(tag, ch, at=[x, y, z], rotate=[tilt, 0, 0])
    return mk(P), mk(Mt), mk(Gl)


def tower():
    C, M, P, GL, A, W = [], [], [], [], [], []
    HX0, HX1, HZ, Y0, Y1 = 0.48, 0.27, 0.36, 0.4, 3.0
    hx = lambda y: HX0 - (y - Y0) * (HX0 - HX1) / (Y1 - Y0)
    C += [c("plinth", [0, 0.2, 0], [1.2, 0.4, 1.2], CONC, round=0.008)]
    for k, (ax, sg, x, z) in enumerate((("z", 1, 0, 0.6), ("z", -1, 0, -0.6), ("x", 1, 0.6, 0), ("x", -1, -0.6, 0))):
        hazard(C, A, f"hz{k}", [x, 0.14, z], 0.8, 0.14, ax, sg, col=YEL if k % 2 == 0 else ORG, depth=0.02)
    C += [slots("pv", [0.0, 0.3, -0.6], [0.5, 0.03, 0.1], DK, ny=2, dy=-0.07)]
    M += [taper("tap", Y0, Y1, HX0, HX1, HZ, HZ, RB)]
    M += corners("an", 0, 0, 0.5, 0.5, 0.4, [0, 1, 0], 0.04, 0.05, STEEL)[:0]
    M += [bolt(f"an{i}", [sx * 0.53, 0.4, sz * 0.53], [0, 1, 0], 0.04, 0.05) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # sloped side bands
    M += [c(f"bd{i}", [0, y, 0], [2 * hx(y) + 0.05, 0.1, 2 * HZ + 0.04], DRB, round=0.004) for i, y in enumerate((0.95, 1.7, 2.45))]
    # front recess panel with plate, vents
    M += [c("fpan", [0, 1.95, HZ], [0.42, 1.0, 0.08], DK, mode="sub", round=0), c("fpl", [0, 1.95, HZ - 0.04], [0.36, 0.94, 0.03], DSTEEL, round=0.003),
          slots("fvt", [0, 2.28, HZ], [0.28, 0.06, 0.12], DK, ny=4, dy=-0.12)]
    M += corners("fpb", 0, 1.95, 0.15, 0.4, HZ + 0.0, [0, 0, 1], 0.016, 0.0)[:0]
    M += [bolt(f"fb{i}", [dx * 0.15, 1.95 + dy * 0.43, HZ - 0.02], [0, 0, 1], 0.016, 0.02) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # rear cage ladder in a recess
    M += [c("lch", [0, 1.75, -HZ], [0.4, 2.4, 0.26], DK, mode="sub", round=0)]
    M += [c(f"st{i}", [s * 0.16, 1.75, -HZ + 0.06], [0.06, 2.4, 0.1], DSTEEL, round=0.004) for i, s in enumerate((-1, 1))]
    M += [c("rung", [0, 1.75, -HZ + 0.05], [0.3, 0.05, 0.09], STEEL, round=0.004, repeat={"linear": [1, 12, 1], "steps": [0, 0.2, 0]})]
    M += [c("lcap", [0, 3.0, -HZ - 0.02], [0.5, 0.06, 0.1], DSTEEL, round=0.004), c("lbase", [0, 0.58, -HZ - 0.02], [0.5, 0.06, 0.1], DSTEEL, round=0.004)]
    # control box on the plinth, front
    P += [c("cbox", [0, 0.65, 0.5], [0.56, 0.5, 0.24], CREAM, round=0.012), slots("cbv", [0, 0.8, 0.62], [0.4, 0.03, 0.1], DK, ny=3, dy=-0.06),
          c("cbd", [0, 0.58, 0.62], [0.26, 0.2, 0.04], DK, mode="sub", round=0)]
    M += [c("cbp", [0, 0.58, 0.6], [0.22, 0.16, 0.02], STEEL, round=0.002)]
    hazard(P, A, "hzc", [0, 0.44, 0.62], 0.4, 0.06, "z", 1, depth=0.012, pitch=0.06)
    M += [bolt(f"cbb{i}", [dx * 0.22, 0.65 + dy * 0.2, 0.62], [0, 0, 1], 0.016, 0.015) for i, (dx, dy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    M += [rod("cond", [0.2, 0.9, 0.5], [0.2, 0.9, 0.4], 0.03, DSTEEL)][:0]
    # side conduit + junction box (right side, on the slope: stands off the face)
    M += [rod("cd", [0.5, 0.45, 0.0], [0.5, 3.1, 0.0], 0.035, DSTEEL)][:0]
    P += [c("sj", [0.5, 1.2, 0.0], [0.2, 0.36, 0.3], CREAM, round=0.012), slots("sjv", [0.6, 1.3, 0.0], [0.03, 0.03, 0.2], DK, ny=3, dy=-0.07)]
    hazard(P, A, "hzs", [0.595, 1.07, 0.0], 0.24, 0.06, "x", 1, depth=0.012, pitch=0.06)
    # steps, deck, parapet
    M += [c("s1", [0, 2.9, 0], [0.7, 0.2, 0.84], DSTEEL, round=0.006), c("s2", [0, 3.02, 0], [0.9, 0.08, 0.9], DSTEEL, round=0.006),
          c("deck", [0, 3.1, 0], [1.2, 0.1, 1.1], DSTEEL, round=0.006),
          c("hatch", [0, 3.1, -0.42], [0.36, 0.3, 0.22], DK, mode="sub", round=0)]
    M += [bolt(f"dk{i}", [dx * 0.5, 3.15, dz * 0.45], [0, 1, 0], 0.03, 0.02) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # parapet walls (YEL), real openings
    Pw = [c("pf", [0, 3.27, 0.5], [1.2, 0.24, 0.1], YEL, round=0.006), c("pr", [0, 3.27, -0.5], [1.2, 0.24, 0.1], YEL, round=0.006),
          c("pl", [-0.55, 3.27, 0], [0.1, 0.24, 0.9], YEL, round=0.006), c("pg", [0.55, 3.27, 0], [0.1, 0.24, 0.9], YEL, round=0.006),
          slots("pfs", [0, 3.27, 0.5], [0.14, 0.12, 0.3], DK, nx=5, dx=0.22),
          slots("pls", [-0.55, 3.27, 0], [0.3, 0.12, 0.14], DK, nz=3, dz=0.27), slots("pgs", [0.55, 3.27, 0], [0.3, 0.12, 0.14], DK, nz=3, dz=0.27),
          c("pnot", [0, 3.27, -0.5], [0.46, 0.3, 0.2], DK, mode="sub", round=0)]
    A += [c("ptrim", [0, 3.39, 0.5], [1.22, 0.02, 0.12], ORG, round=0), c("ptrimr", [0, 3.39, -0.5], [1.22, 0.02, 0.12], ORG, round=0)]
    # yoke
    Mm = [rod("mast", [0, 3.15, -0.28], [0, 4.35, -0.28], 0.12, DSTEEL),
          c("mcap", [0, 4.4, -0.28], [0.34, 0.1, 0.34], STEEL, round=0.006),
          c("mbase", [0, 3.2, -0.28], [0.4, 0.08, 0.4], STEEL, round=0.006)]
    Mm += [bolt(f"mb{i}", [dx * 0.15, 3.24, -0.28 + dz * 0.15], [0, 1, 0], 0.025, 0.02) for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    Mm += [c(f"xb{j}", [0, yy, -0.28], [1.34, 0.14, 0.14], DSTEEL, round=0.006) for j, yy in enumerate((3.65, 4.15))]
    Mm += [c(f"gus{j}", [s * 0.2, 3.9, -0.28], [0.08, 0.5, 0.1], STEEL, round=0.004) for j, s in enumerate((-1, 1))]
    heads = []
    for j, yy in enumerate((3.65, 4.15)):
        for i, xx in enumerate((-0.45, 0.0, 0.45)):
            a, b, g = lamp(f"l{j}{i}", xx, yy, 0.12 if True else 0)
            heads.append((a, b, g))
            Mm.append(c(f"str{j}{i}", [xx, yy, -0.2], [0.16, 0.1, 0.18], STEEL, round=0.004))
    P += [h[0] for h in heads]; Mm += [h[1] for h in heads]; GL += [h[2] for h in heads]
    return module([("Concrete", 0.95, 0, C), ("Metal", 0.5, 0.8, M + Mm + Pw[:]), ("Plastic", 0.45, 0, P), ("Glass", 0.1, 0, GL), ("Accent", 0.6, 0.1, A)])


T = {"light_sign_post": sign_post, "light_floodlight_tower": tower}
if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a[0] != "-"]:
        d = ROOT / "cyberpunk" / "props" / "lighting" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1 - (1 if "--over" in sys.argv else 0))
        json.dump(T[name](), open(d / nxt, "w"))
        print(name, nxt)
