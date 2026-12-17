"""Space opera: grand stair flight, spiral stair core, hangar ramp. python tools/designs/stairs_grand_flight.py [flight spiral ramp]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/stairs_balconies"
PEARL, CHROME, BRASS, BLUE, GLOW, REC, DK = "#f1ead8", "#c8ccd2", "#c9a24a", "#1f3f8f", "#9fecff", "#d6ccb0", "#1c2230"
DEG = 1.0  # rotate sign for +z rotation, checked by render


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


def mirror_x(o):
    if "at" in o:
        o["at"][0] = -o["at"][0]
    for k in ("from", "to"):
        if k in o:
            o[k][0] = -o[k][0]
    if "rotate" in o:
        o["rotate"][2] = -o["rotate"][2]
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


class Slope:
    """a sloped line (x,y) -> (x,y); band() is a box aligned to it: s along, lo..hi off it (up is +), z0..z1"""
    def __init__(self, p0, p1):
        self.p0, self.p1 = p0, p1
        self.L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        self.ca, self.sa = (p1[0] - p0[0]) / self.L, (p1[1] - p0[1]) / self.L
        self.ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))

    def pt(self, s, off=0):
        return [self.p0[0] + self.ca * s - self.sa * off, self.p0[1] + self.sa * s + self.ca * off]

    def y(self, x):
        return self.p0[1] + (x - self.p0[0]) * self.sa / self.ca

    def band(self, n, s0, s1, lo, hi, z0, z1, col, **k):
        x, y = self.pt((s0 + s1) / 2, (lo + hi) / 2)
        return c(n, [x, y, (z0 + z1) / 2], [s1 - s0, hi - lo, z1 - z0], col, rotate=[0, 0, DEG * self.ang], **k)

    def rod(self, n, s0, s1, off, z, r, col):
        a, b = self.pt(s0, off), self.pt(s1, off)
        return rod(n, [a[0], a[1], z], [b[0], b[1], z], r, col)


# ============================================================ grand flight
def flight():
    N, R, U, W = 16, 0.1875, 0.32, 1.5
    X0 = -N * U / 2
    P, C, B, A, G = [], [], [], [], []
    ln = Slope((X0, R), (-X0, R + N * U * R / U))
    L = ln.L
    xs = lambda i: X0 + i * U
    # solid step blocks, full width
    for i in range(N):
        P.append(c(f"blk{i}", [xs(i) + U / 2, (i + 1) * R / 2, 0], [U, (i + 1) * R, 2 * W], PEARL, round=0))
    for s in (-1, 1):
        # side wall slab to the line + 0.9, with the stepped notches filled
        P.append(ln.band(f"wall{s}", -0.1, L + 0.1, -0.5, 0.7, s * 1.08, s * 1.5, PEARL) if s > 0 else ln.band(f"wall{s}", -0.1, L + 0.1, -0.5, 0.7, -1.5, -1.08, PEARL))
    zs = lambda s, a, b: (a, b) if s > 0 else (-b, -a)
    for s in (-1, 1):
        # outer bay panels: sloped recessed band with glow slot and blue strips
        z0, z1 = zs(s, 1.44, 1.56)
        P.append(ln.band(f"bay{s}", 0.35, L - 0.35, 0.2, 0.55, z0, z1, REC, mode="sub", round=0))
        z0, z1 = zs(s, 1.36, 1.56)
        P.append(ln.band(f"bgs{s}", 0.35, L - 0.35, 0.35, 0.39, z0, z1, REC, mode="sub", round=0))
        z0, z1 = zs(s, 1.38, 1.41)
        G.append(ln.band(f"bgl{s}", 0.4, L - 0.4, 0.355, 0.385, z0, z1, GLOW, round=0))
        z0, z1 = zs(s, 1.435, 1.465)
        A += [ln.band(f"bb1{s}", 0.4, L - 0.4, 0.2, 0.33, z0, z1, BLUE, round=0), ln.band(f"bb2{s}", 0.4, L - 0.4, 0.42, 0.54, z0, z1, BLUE, round=0)]
        # inner face: panel recess + glow rail light
        z0, z1 = zs(s, 1.02, 1.12)
        P.append(ln.band(f"ip{s}", 0.5, L - 0.5, 0.15, 0.55, z0, z1, REC, mode="sub", round=0))
        z0, z1 = zs(s, 1.02, 1.145)
        P.append(ln.band(f"ig{s}", 0.5, L - 0.5, 0.3, 0.38, z0, z1, REC, mode="sub", round=0))
        z0, z1 = zs(s, 1.10, 1.13)
        G.append(ln.band(f"il{s}", 0.55, L - 0.55, 0.31, 0.37, z0, z1, GLOW, round=0))
        # piers on the outer face, tops cut to the line later
        for k, x in enumerate((-1.4, -0.47, 0.47, 1.4)):
            P.append(c(f"pier{s}{k}", [x, 1.6, s * 1.53], [0.34, 3.2, 0.18], PEARL, round=0.01))
    # cut everything above the wall top, then newels on top
    P.append(ln.band("above", -1, L + 1, 0.7, 6, -2, 2, REC, mode="sub", round=0))
    for s in (-1, 1):
        zc = s * 1.29
        for k, x in enumerate((-2.31, 0.0, 2.31)):
            yl = ln.y(x) + 0.7
            top = yl + 0.55
            P.append(c(f"nw{s}{k}", [x, top / 2, zc], [0.5, top, 0.5], PEARL, round=0.012))
            P += [c(f"nwr{s}{k}{d}", [x + d * 0.255, top - 0.22, zc], [0.06, 0.34, 0.2], REC, mode="sub", round=0) for d in (-1, 1)]
            G += [c(f"nwg{s}{k}{d}", [x + d * 0.235, top - 0.22, zc], [0.03, 0.3, 0.14], GLOW, round=0) for d in (-1, 1)]
            C += [c(f"nwc{s}{k}", [x, top + 0.04, zc], [0.6, 0.08, 0.6], CHROME, round=0.012),
                  c(f"nwcb{s}{k}", [x, top + 0.14, zc], [0.4, 0.14, 0.4], CHROME, round=0.012),
                  c(f"nwct{s}{k}", [x, top + 0.24, zc], [0.5, 0.05, 0.5], CHROME, round=0.01)]
            B += [c(f"nwb{s}{k}", [x, top - 0.52, zc], [0.54, 0.06, 0.54], BRASS, round=0.006)]
            G.append(c(f"nwl{s}{k}", [x, top + 0.14, zc], [0.3, 0.1, 0.3], GLOW, round=0))
        # coping, handrail, brass inlay
        z0, z1 = zs(s, 1.04, 1.54)
        C.append(ln.band(f"cop{s}", 0.25, L - 0.25, 0.69, 0.79, z0, z1, CHROME, round=0.008))
        C.append(ln.rod(f"rail{s}", 0.35, L - 0.35, 0.86, zc, 0.075, CHROME))
        z0, z1 = zs(s, 1.535, 1.555)
        B.append(ln.band(f"cin{s}", 0.3, L - 0.3, 0.72, 0.77, z0, z1, BRASS, round=0))
        # brass plinth along the foot of the outer face
        B.append(c(f"plin{s}", [0, 0.07, s * 1.565], [L, 0.14, 0.03], BRASS, round=0.004))
    # tread detail
    for i in range(N):
        x0, yt = xs(i), (i + 1) * R
        C.append(c(f"nose{i}", [x0 + 0.04, yt - 0.006, 0], [0.08, 0.036, 2.16], CHROME, round=0.006))
        P.append(c(f"rec{i}", [x0, yt - 0.075, 0], [0.06, 0.04, 1.96], REC, mode="sub", round=0))
        G.append(c(f"nl{i}", [x0, yt - 0.075, 0], [0.03, 0.02, 1.9], GLOW, round=0))
        for gx in (0.18, 0.25):
            P.append(c(f"gr{i}{gx}", [x0 + gx, yt - 0.01, 0], [0.035, 0.03, 1.9], REC, mode="sub", round=0))
        A.append(c(f"ac{i}", [x0 + 0.16, yt - 0.006, 0], [0.012, 0.014, 2.0], BLUE, round=0) if False else c(f"ac{i}", [x0 + 0.215, yt - 0.026, 0], [0.04, 0.006, 1.9], BLUE, round=0))
    # rear (top end) face panels, underside coffers
    xe = -X0
    for k, zc in enumerate((-0.0,)):
        P.append(c("rp", [xe, 1.5, 0], [0.16, 2.2, 1.5], REC, mode="sub", round=0))
        for s in (-1, 1):
            A += [c(f"rpa{s}{j}", [xe - 0.045, 1.5, s * (0.2 + 0.2 * j) + s * 0.25], [0.03, 2.1, 0.08], BLUE, round=0) for j in range(2)]
        G.append(c("rpg", [xe - 0.045, 1.5, 0], [0.03, 2.0, 0.08], GLOW, round=0))
    for s in (-1, 1):
        B.append(c(f"rbr{s}", [xe - 0.005, 0.12, s * 0.9], [0.03, 0.1, 0.9], BRASS, round=0.004))
    P += [c(f"cof{i}{j}", [-1.8 + i * 1.2, 0, -1.0 + j * 1.0], [0.95, 0.1, 0.8], REC, mode="sub", round=0) for i in range(4) for j in range(3)]
    for L_ in (P, C, B, A, G):
        for o in L_:
            mirror_x(o)
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((X0, -X0), (0, 5.2), (-1.6, 1.6)))


# ============================================================ spiral core
def spiral():
    N, R, DT, TH = 20, 0.175, 22.5, 0.32
    RC, RO = 0.42, 1.2
    P, C, B, A, G = [], [], [], [], []
    HT = 3.8
    # column: shaft, flutes, collars
    P.append(rod("col", [0, 0, 0], [0, HT, 0], RC, PEARL, round=0))
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        P.append(c(f"fl{k}", [RC * math.cos(a), 2.0, -RC * math.sin(a)], [0.1, 3.6, 0.08], REC, mode="sub", rotate=[0, k * 45 + 22.5, 0], round=0))
        if k % 2 == 0:
            G.append(c(f"flg{k}", [(RC - 0.025) * math.cos(a), 2.0, -(RC - 0.025) * math.sin(a)], [0.03, 3.3, 0.04], GLOW, rotate=[0, k * 45 + 22.5, 0], round=0))
        else:
            A.append(c(f"fla{k}", [(RC - 0.03) * math.cos(a), 2.0, -(RC - 0.03) * math.sin(a)], [0.03, 3.3, 0.05], BLUE, rotate=[0, k * 45 + 22.5, 0], round=0))
    C += [rod("cc0", [0, 0.0, 0], [0, 0.4, 0], 0.5, CHROME, round=0), rod("cc1", [0, 0.4, 0], [0, 0.5, 0], 0.46, BRASS if False else CHROME, round=0),
          rod("cap0", [0, HT - 0.02, 0], [0, HT + 0.12, 0], 0.52, CHROME, round=0), rod("cap1", [0, HT + 0.1, 0], [0, HT + 0.22, 0], 0.36, CHROME, round=0)]
    B += [rod("bb0", [0, 3.62, 0], [0, 3.74, 0], 0.445, BRASS), rod("bb1", [0, 0.52, 0], [0, 0.6, 0], 0.44, BRASS)]
    G.append(rod("capg", [0, HT + 0.2, 0], [0, HT + 0.3, 0], 0.18, GLOW))
    C.append(rod("capt", [0, HT + 0.29, 0], [0, HT + 0.35, 0], 0.26, CHROME))
    # base disc
    C.append(rod("base", [0, 0, 0], [0, 0.07, 0], 1.32, CHROME, round=0))
    th0 = -90
    T = lambda i, rad, tz=0: None

    def pos(th, rad, tz=0.0):
        a = math.radians(th)
        return [rad * math.cos(a) + tz * math.sin(a), -rad * math.sin(a) + tz * math.cos(a)]

    def at(i, rad, y, tz=0.0):
        th = th0 + i * DT
        x, z = pos(th, rad, tz)
        return [x, y, z], [0, th, 0]

    NT = N + 2
    tops = [min((i + 1) * R, N * R) for i in range(NT)]
    for i in range(NT):
        yt = tops[i]
        p, rot = at(i, 0.75, yt - TH / 2)
        for j, (rm, w) in enumerate(((0.45, 0.24), (0.75, 0.36), (1.05, 0.48))):
            q, _ = at(i, rm, yt - TH / 2)
            P.append(c(f"t{i}{j}", q, [0.3, TH, w], PEARL, rotate=rot, round=0.008))
    for i in range(NT):
        yt = tops[i]
        # outer parapet block, cap, brass band, light panel
        p, rot = at(i, 1.13, yt + 0.04)
        P.append(c(f"pa{i}", p, [0.14, 0.72, 0.47], PEARL, rotate=rot, round=0.008))
    for i in range(NT):
        yt = tops[i]
        p, rot = at(i, 0.75, yt)
        # leading-edge riser recess (glow), outer-edge glow slot in the tread top
        q, _ = at(i, 1.05, yt - 0.06, 0.235)
        P.append(c(f"rr{i}", q, [0.28, 0.04, 0.06], REC, mode="sub", rotate=rot, round=0))
        q, _ = at(i, 0.97, yt - 0.015, -0.02)
        P.append(c(f"og{i}", q, [0.05, 0.04, 0.26], REC, mode="sub", rotate=rot, round=0))
        q, _ = at(i, 1.2, yt + 0.1)
        P.append(c(f"pp{i}", q, [0.08, 0.14, 0.3], REC, mode="sub", rotate=rot, round=0))
        # a groove across the tread
        q, _ = at(i, 0.62, yt - 0.01, -0.05)
        P.append(c(f"gv{i}", q, [0.5, 0.03, 0.035], REC, mode="sub", rotate=rot, round=0))
    for i in range(NT):
        yt = tops[i]
        p, rot = at(i, 0.75, yt)
        q, _ = at(i, 1.05, yt - 0.005, 0.205)
        C.append(c(f"nz{i}", q, [0.3, 0.035, 0.05], CHROME, rotate=rot, round=0.005))
        q, _ = at(i, 1.05, yt - 0.06, 0.215)
        G.append(c(f"rg{i}", q, [0.28, 0.025, 0.03], GLOW, rotate=rot, round=0))
        q, _ = at(i, 0.97, yt - 0.0175, -0.02)
        G.append(c(f"og2{i}", q, [0.035, 0.025, 0.22], GLOW, rotate=rot, round=0))
        q, _ = at(i, 1.13, yt + 0.435)
        C.append(c(f"cp{i}", q, [0.26, 0.07, 0.49], CHROME, rotate=rot, round=0.008))
        q, _ = at(i, 1.13, yt + 0.25)
        B.append(c(f"bn{i}", q, [0.16, 0.05, 0.47], BRASS, rotate=rot, round=0.004))
        q, _ = at(i, 1.2, yt + 0.1)
        G.append(c(f"pg{i}", q, [0.04, 0.1, 0.24], GLOW, rotate=rot, round=0))
        if i % 4 == 0 and i > 0 and i < N:
            q, _ = at(i, 1.1, yt + 0.27)
            PP = c(f"nw{i}", q, [0.3, 1.18, 0.3], PEARL, rotate=rot, round=0.01)
            # newel post added to pearl after the cuts
            P.append(PP)
            q, _ = at(i, 1.1, yt + 0.88)
            C.append(c(f"nc{i}", q, [0.4, 0.07, 0.4], CHROME, rotate=rot, round=0.01))
            q, _ = at(i, 1.1, yt + 1.0)
            G.append(c(f"nl{i}", q, [0.2, 0.2, 0.2], GLOW, rotate=rot, round=0))
            q, _ = at(i, 1.1, yt + 1.13)
            C.append(c(f"nt{i}", q, [0.3, 0.06, 0.3], CHROME, rotate=rot, round=0.01))
            q, _ = at(i, 1.1, yt + 0.25)
            B.append(c(f"nb{i}", q, [0.34, 0.06, 0.34], BRASS, rotate=rot, round=0.004))
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((-1.6, 1.6), (0, 4.45), (-1.6, 1.6)))


# ============================================================ hangar ramp
def ramp():
    LX, H, W = 2.5, 1.2, 1.5
    P, C, B, A, G = [], [], [], [], []
    ln = Slope((-LX, 0.03), (LX, H))
    L = ln.L
    P.append(ln.band("body", -0.2, L + 0.2, -3, 0, -W, W, PEARL, round=0.01))
    zs = lambda s, a, b: (a, b) if s > 0 else (-b, -a)
    ns = int((L - 0.6) / 0.28)
    # deck: grooves, centre channel with blue inlay, glow guide lights, drain slots
    for k in range(ns):
        s = 0.5 + k * 0.28
        P.append(ln.band(f"gv{k}", s, s + 0.05, -0.04, 0.02, -1.08, 1.08, REC, mode="sub", round=0))
    P.append(ln.band("ch", 0.3, L - 0.3, -0.045, 0.02, -0.13, 0.13, REC, mode="sub", round=0))
    A.append(ln.band("chb", 0.3, L - 0.3, -0.04, -0.01, -0.11, 0.11, BLUE, round=0))
    for s in (-1, 1):
        for k in range(8):
            sc = 0.55 + k * 0.58
            z0, z1 = zs(s, 0.52, 0.64)
            P.append(ln.band(f"gl{s}{k}", sc, sc + 0.22, -0.05, 0.02, z0, z1, REC, mode="sub", round=0))
            z0, z1 = zs(s, 0.53, 0.63)
            G.append(ln.band(f"glg{s}{k}", sc + 0.01, sc + 0.21, -0.04, -0.015, z0, z1, GLOW, round=0))
            sd = sc + 0.29
            z0, z1 = zs(s, 0.84, 0.92)
            P.append(ln.band(f"dr{s}{k}", sd, sd + 0.34, -0.14, 0.02, z0, z1, DK, mode="sub", round=0))
    # curbs (chunky), chrome cap, glow guide-light recesses in the inner face, blue strip
    for s in (-1, 1):
        z0, z1 = zs(s, 1.14, 1.5)
        P.append(ln.band(f"cb{s}", -0.05, L + 0.05, -0.2, 0.42, z0, z1, PEARL, round=0.008))
        z0, z1 = zs(s, 1.1, 1.54)
        C.append(ln.band(f"cc{s}", 0.0, L, 0.41, 0.5, z0, z1, CHROME, round=0.01))
        z0, z1 = zs(s, 1.05, 1.2)
        for k in range(9):
            sc = 0.3 + k * 0.55
            P.append(ln.band(f"cl{s}{k}", sc, sc + 0.25, 0.15, 0.3, z0, z1, REC, mode="sub", round=0))
        z0, z1 = zs(s, 1.095, 1.125)
        for k in range(9):
            sc = 0.3 + k * 0.55
            G.append(ln.band(f"clg{s}{k}", sc + 0.015, sc + 0.235, 0.165, 0.285, z0, z1, GLOW, round=0))
        z0, z1 = zs(s, 1.125, 1.15)
        A.append(ln.band(f"cs{s}", 0.1, L - 0.1, 0.33, 0.39, z0, z1, BLUE, round=0))
        z0, z1 = zs(s, 1.5, 1.52)
        B.append(ln.band(f"cbr{s}", 0.1, L - 0.1, 0.34, 0.39, z0, z1, BRASS, round=0))
        # outer side: stepped vertical panels under the curb line
        for k in range(6):
            x = -1.55 + k * 0.62
            top = ln.y(x) + 0.2
            if top < 0.4:
                continue
            P.append(c(f"sp{s}{k}", [x + 0.25, (0.12 + top) / 2, s * 1.5], [0.5, top - 0.12, 0.1], REC, mode="sub", round=0))
            A.append(c(f"spa{s}{k}", [x + 0.25, (0.17 + top - 0.05) / 2, s * 1.5 - s * 0.012], [0.44, top - 0.22, 0.035], BLUE, round=0) if False else
                     c(f"spa{s}{k}", [x + 0.25, top - 0.09, s * 1.465], [0.42, 0.06, 0.03], BLUE, round=0))
            G.append(c(f"spg{s}{k}", [x + 0.25, 0.145, s * 1.475], [0.42, 0.03, 0.03], GLOW, round=0))
        B.append(c(f"plin{s}", [0, 0.045, s * 1.515], [2 * LX, 0.09, 0.03], BRASS, round=0.004))
    # head wall (top end) panel, foot lip, underside coffers
    P.append(c("hp", [LX, 0.6, 0], [0.16, 0.8, 2.0], REC, mode="sub", round=0))
    A += [c(f"hpa{s}", [LX - 0.045, 0.6, s * 0.8], [0.03, 0.7, 0.1], BLUE, round=0) for s in (-1, 1)] + [c(f"hpb{s}", [LX - 0.045, 0.6, s * 0.4], [0.03, 0.7, 0.1], BLUE, round=0) for s in (-1, 1)]
    G.append(c("hpg", [LX - 0.045, 0.6, 0], [0.03, 0.7, 0.1], GLOW, round=0))
    C.append(c("lip", [-LX + 0.07, 0.02, 0], [0.14, 0.04, 2.2], CHROME, round=0.004))
    P += [c(f"cof{i}{j}", [-1.8 + i * 1.2, 0, -1.0 + j * 1.0], [0.95, 0.1, 0.8], REC, mode="sub", round=0) for i in range(4) for j in range(3)]
    return module([("Pearl", 0.55, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)],
                  ((-LX, LX), (0, 2.0), (-1.6, 1.6)))


T = {"flight": ("stairs_grand_flight", flight), "spiral": ("stairs_spiral_core", spiral), "ramp": ("ramp_hangar", ramp)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
