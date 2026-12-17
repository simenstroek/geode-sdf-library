"""Classic futurism: cantilevered stair flight, spiral atrium stair, sweeping ramp. python tools/designs/stairs_floating_flight.py [flight spiral ramp]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, ball as _ball, layer
from render import ROOT
BASE = ROOT / "classic_futurism/architecture/stairs_balconies"
WHITE, CHROME, TURQ, CORAL, SUN = "#f4f1ea", "#d3d9de", "#2fc7c0", "#ff7b66", "#ffd23f"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, [round(v, 4) for v in at], [round(v, 4) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [round(v, 4) for v in a], [round(v, 4) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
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
        return c(n, [x, y, (z0 + z1) / 2], [s1 - s0, hi - lo, z1 - z0], col, rotate=[0, 0, self.ang], **k)


# ============================================================ cantilevered flight
def flight():
    N, R, U = 16, 0.1875, 0.25
    X0 = -N * U / 2
    ln = Slope((X0, R), (-X0, R + N * R))
    L = ln.L
    xs = lambda i: X0 + i * U
    P, C, A = [], [], []
    BZ0, BZ1 = 1.0, 1.24
    # heavy central spine, stepping up with the flight
    P.append(ln.band("spine", -0.2, L + 0.2, -4, 0.38, -0.3, 0.3, WHITE, round=0.02))
    C.append(ln.band("spcap", -0.1, L + 0.1, 0.37, 0.45, -0.37, 0.37, CHROME, round=0.03))
    for s in (-1, 1):
        zz = (0.3, 0.37) if s > 0 else (-0.37, -0.3)
        z0, z1 = (0.25, 0.5) if s > 0 else (-0.5, -0.25)
        P.append(ln.band(f"spp{s}", 0.7, L - 0.7, 0.12, 0.30, z0, z1, TURQ, mode="sub", round=0))
        A.append(ln.band(f"spy{s}", 0.35, L - 0.35, 0.18, 0.24, *((0.3, 0.315) if s > 0 else (-0.315, -0.3)), SUN, round=0) if False else
                 ln.band(f"spc{s}", 0.35, L - 0.35, -0.10, -0.04, *((0.3, 0.32) if s > 0 else (-0.32, -0.3)), CORAL, round=0))
        # solid balustrade over the tread ends, chrome capped
        zb = (BZ0, BZ1) if s > 0 else (-BZ1, -BZ0)
        P.append(ln.band(f"bal{s}", -0.05, L + 0.05, -0.18, 0.5, *zb, WHITE, round=0.02))
        C.append(ln.band(f"bcap{s}", -0.05, L + 0.05, 0.47, 0.57, zb[0] - 0.03, zb[1] + 0.03, CHROME, round=0.03))
        zo = (1.2, 1.4) if s > 0 else (-1.4, -1.2)
        P.append(ln.band(f"bpn{s}", 0.7, L - 0.7, 0.05, 0.36, *((1.2, 1.5) if s > 0 else (-1.5, -1.2)), TURQ, mode="sub", round=0))
        A.append(ln.band(f"bst{s}", 0.35, L - 0.35, -0.14, -0.06, *((1.24, 1.26) if s > 0 else (-1.26, -1.24)), CORAL, round=0))
        A.append(ln.band(f"byl{s}", 0.35, L - 0.35, 0.38, 0.43, *((1.0 + 0.0, 1.245) if s > 0 else (-1.245, -1.0)), SUN, round=0) if False else
                 ln.band(f"byl{s}", 0.6, L - 0.6, 0.40, 0.44, *((1.23, 1.255) if s > 0 else (-1.255, -1.23)), SUN, round=0))
        # newel posts with chrome balls at foot and head
        for nm, x in (("f", X0 + 0.08), ("h", -X0 - 0.08)):
            top = ln.y(x) + 0.5
            zc = s * 1.12
            P.append(c(f"nw{s}{nm}", [x, top / 2, zc], [0.36, top, 0.36], WHITE, round=0.04))
            C.append(c(f"nwc{s}{nm}", [x, top + 0.03, zc], [0.44, 0.07, 0.44], CHROME, round=0.03))
            C.append(_ball(f"nwb{s}{nm}", [round(x, 4), round(top + 0.2, 4), zc], 0.3, CHROME))
            A.append(c(f"nwy{s}{nm}", [x, top - 0.2, zc], [0.38, 0.06, 0.38], SUN, round=0.01))
    # slab treads with rounded nosings, cantilevered off the spine
    for i in range(N):
        yt = (i + 1) * R
        P.append(c(f"t{i}", [xs(i) + (U - 0.03) / 2, yt - 0.1, 0], [U + 0.03, 0.2, 2.48], WHITE, round=0.12))
        C.append(c(f"nose{i}", [xs(i) - 0.0, yt + 0.004, 0], [0.07, 0.03, 2.4], CHROME, round=0.12))
        A.append(c(f"ry{i}", [xs(i) - 0.032, yt - 0.1, 0], [0.012, 0.09, 2.2], CORAL if i % 2 else TURQ, round=0))
        for s in (-1, 1):
            P.append(c(f"gv{i}{s}", [xs(i) + 0.16, yt - 0.005, s * 0.68], [0.035, 0.03, 0.62], TURQ, mode="sub", round=0))
    P.append(c("hl", [-X0 + 0.1, 3.2 / 2, 0], [0.2, 3.2, 0.8], WHITE, round=0.02))
    for L_ in (P, C, A):
        for o in L_:
            mirror_x(o)
    return module([("Concrete", 0.45, 0.0, P), ("Metal", 0.15, 0.95, C), ("Accent", 0.4, 0.05, A)], ((X0 - 0.2, -X0 + 0.2), (0, 4.5), (-1.45, 1.45)))


# ============================================================ spiral atrium
def spiral():
    N, DT, H = 18, 20.0, 3.5
    R = H / N
    HW = 11.5
    RO = 1.4
    P, C, A = [], [], []

    def sector(name, yaw, y, half, kids):
        Lq = 4.0
        h = math.radians(half)
        kids = kids + [
            c("ia", [Lq / 2 * math.sin(h), 0, Lq / 2 * math.cos(h)], [2 * Lq, 8, Lq], "#888888", mode="intersect", round=0, rotate=[0, half, 0]),
            c("ib", [Lq / 2 * math.sin(h), 0, -Lq / 2 * math.cos(h)], [2 * Lq, 8, Lq], "#888888", mode="intersect", round=0, rotate=[0, 180 - half, 0])]
        return {"name": name, "at": [0, round(y, 4), 0], "rotate": [0, round(yaw, 3), 0], "children": kids}

    th = lambda i: -90 + DT * i
    # tapered column: lathe, rings, plinth, cap
    prof = [[0.66, -2.0], [0.60, -1.2], [0.52, -0.2], [0.46, 0.8], [0.41, 1.6], [0.39, 2.0]]
    ymid = 2.0
    P.append({"name": "col", "brush": "lathe", "at": [0, ymid, 0], "profile": prof, "color": WHITE, "round": 0})
    rc = lambda y: 0.52 - (y - ymid + 0.2) * 0.1 if False else 0.66 - 0.27 * (y / 4.0) ** 0.9
    for k, y in enumerate((0.35, 1.5, 2.65)):
        C.append(rod(f"cr{k}", [0, y, 0], [0, y + 0.1, 0], rc(y) + 0.04, CHROME, round=0.2))
    for k, y in enumerate((0.95, 2.1, 3.25)):
        A.append(rod(f"ar{k}", [0, y, 0], [0, y + 0.12, 0], rc(y) + 0.035, SUN if k % 2 == 0 else CORAL, round=0.1))
    C.append(rod("plinth", [0, 0, 0], [0, 0.12, 0], 1.5, CHROME, round=0.15))
    A.append(rod("plin2", [0, 0.11, 0], [0, 0.15, 0], 0.72, TURQ, round=0.1))
    C.append(rod("cap", [0, 3.9, 0], [0, 4.02, 0], 0.5, CHROME, round=0.2))
    A.append(rod("capy", [0, 3.85, 0], [0, 3.92, 0], 0.44, SUN, round=0.1))
    C.append(_ball("fin", [0, 4.1, 0], 0.3, CHROME))
    for i in range(N):
        y = (i + 1) * R
        yaw = th(i)
        # wedge tread, thick slab, a radial groove, riser panel
        kids = [rod("d", [0, -0.25, 0], [0, 0, 0], RO, WHITE, round=0.05),
                c("gv", [0.88, -0.014, 0], [0.55, 0.03, 0.04], TURQ, mode="sub", round=0)]
        P.append(sector(f"t{i}", yaw, y, HW, kids))
        # solid curved balustrade with a recessed turquoise panel
        wk = [rod("w", [0, -0.1, 0], [0, 0.45, 0], RO, WHITE, round=0.03),
              rod("wi", [0, -0.2, 0], [0, 0.55, 0], 1.12, WHITE, mode="sub", round=0),
              c("wp", [1.4, 0.2, 0], [0.12, 0.2, 0.34], TURQ, mode="sub", round=0)]
        P.append(sector(f"w{i}", yaw, y, HW, wk))
        ck = [rod("cw", [0, 0.44, 0], [0, 0.52, 0], 1.44, CHROME, round=0.3),
              rod("cwi", [0, 0.4, 0], [0, 0.6, 0], 1.08, CHROME, mode="sub", round=0)]
        C.append(sector(f"cw{i}", yaw, y, HW, ck))
        # coral riser plate proud of the slab front, yellow stripe on the wall
        edge = yaw - HW
        A.append({"name": f"rp{i}", "at": [0, round(y, 4), 0], "rotate": [0, round(edge, 3), 0],
                  "children": [c("rpb", [1.0, -0.115, 0], [0.7, 0.17, 0.05], CORAL, round=0.1)]})
        sk = [rod("sy", [0, 0.2, 0], [0, 0.26, 0], 1.412, SUN, round=0), rod("syi", [0, 0.1, 0], [0, 0.4, 0], 1.3, SUN, mode="sub", round=0)]
        A.append(sector(f"sy{i}", yaw, y, HW - 3.5, sk))
    return module([("Concrete", 0.45, 0.0, P), ("Metal", 0.15, 0.95, C), ("Accent", 0.4, 0.05, A)], ((-1.55, 1.55), (0, 4.4), (-1.55, 1.55)))


# ============================================================ sweeping ramp
def ramp():
    ARC, PHI, W = 5.1, 45.0, 1.5
    RC = ARC / math.radians(PHI)
    NS = 28
    Y0, Y1 = 0.08, 1.25
    ds = ARC / NS
    sl = (Y1 - Y0) / ARC
    pitch = math.degrees(math.atan(sl))
    ln = ds / math.cos(math.radians(pitch))
    pts = []
    for i in range(NS):
        t = (i + 0.5) / NS
        phi = math.radians(PHI * (0.5 - t))
        pts.append((RC * math.sin(phi), -RC * (1 - math.cos(phi)), Y0 + sl * ARC * t, 180 + math.degrees(phi)))
    zc = sum(p[1] for p in pts) / NS  # centre in z roughly
    xc = 0.0
    P, C, A = [], [], []

    def grp(name, p, kids):
        x, z, y, yaw = p
        return {"name": name, "at": [round(x - xc, 4), round(y, 4), round(z - zc, 4)], "rotate": [0, round(yaw, 3), 0],
                "children": [{"name": name + "p", "at": [0, 0, 0], "rotate": [0, 0, round(pitch, 3)], "children": kids}]}

    for i, p in enumerate(pts):
        th = p[2] + 0.3
        body = [c("b", [0, -th / 2, 0], [ln * 1.12, th, 3.0], WHITE, round=0.02),
                c("lw", [0, 0.17, 1.32], [ln * 1.12, 0.5, 0.36], WHITE, round=0.06),
                c("rw", [0, 0.17, -1.32], [ln * 1.12, 0.5, 0.36], WHITE, round=0.06)]
        if i % 3 == 1:
            body.append(c("gv", [0, -0.015, 0], [0.05, 0.04, 2.3], TURQ, mode="sub", round=0))
        if i % 6 in (1, 2, 3, 4) and th > 1.0:
            for s in (-1, 1):
                body.append(c(f"pn{s}", [0, -0.62, s * 1.5], [ln * 1.12, 0.4, 0.1], TURQ, mode="sub", round=0))
        P.append(grp(f"c{i}", p, body))
        C.append(grp(f"m{i}", p, [c("cl", [0, 0.45, 1.32], [ln * 1.12, 0.09, 0.44], CHROME, round=0.3), c("cr", [0, 0.45, -1.32], [ln * 1.12, 0.09, 0.44], CHROME, round=0.3)]))
        ak = [c("sl", [0, -0.2, 1.51], [ln * 1.1, 0.12, 0.03], CORAL, round=0), c("sr", [0, -0.2, -1.51], [ln * 1.1, 0.12, 0.03], CORAL, round=0),
              c("il", [0, 0.2, 1.14], [ln * 1.1, 0.1, 0.03], SUN, round=0), c("ir", [0, 0.2, -1.14], [ln * 1.1, 0.1, 0.03], SUN, round=0)]
        A.append(grp(f"a{i}", p, ak))
    xs = [p[0] for p in pts]
    return module([("Concrete", 0.45, 0.0, P), ("Metal", 0.15, 0.95, C), ("Accent", 0.4, 0.05, A)], ((-3.5, 3.5), (0, 2.2), (-2.5, 2.5)))


T = {"flight": ("stairs_floating_flight", flight), "spiral": ("stairs_spiral_atrium", spiral), "ramp": ("ramp_sweeping_curve", ramp)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
