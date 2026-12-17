"""Space opera: command balcony, gantry walkway, lift platform. python tools/designs/balcony_command.py [balcony walkway lift]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "space_opera/architecture/stairs_balconies"
PEARL, CHROME, BRASS, BLUE, GLOW, REC = "#f8f6ef", "#c8ccd2", "#c9a24a", "#1f3f8f", "#9fecff", "#cfd5df"
R2 = math.sqrt(2)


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


def module(layers, box, k=1.0):
    (x0, x1), (y0, y1), (z0, z1) = box
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], "#888888", mode="intersect", round=0)]
        shapes = [sharp(s) for s in shapes]
        if k != 1.0:
            for s in shapes:
                for key in ("at", "size", "from", "to"):
                    if key in s:
                        s[key] = [round(v * k, 4) for v in s[key]]
                if "radius" in s:
                    s["radius"] = round(s["radius"] * k, 4)
        d = layer(name, shapes, rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def LAYERS(P, C, B, A, G):
    return [("Pearl", 0.5, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)]


class Seg:
    """a box along the plan segment p->q (x,z), shifted off along its outward normal"""
    def __init__(self, p, q):
        self.p, self.q = p, q
        dx, dz = q[0] - p[0], q[1] - p[1]
        self.L = math.hypot(dx, dz)
        self.n = (dz / self.L, -dx / self.L)
        self.ang = math.degrees(math.atan2(-dz, dx))

    def box(self, nm, off, y0, y1, thick, col, along=0.0, ext=0.0, **k):
        mx = (self.p[0] + self.q[0]) / 2 + self.n[0] * off
        mz = (self.p[1] + self.q[1]) / 2 + self.n[1] * off
        return c(nm, [mx, (y0 + y1) / 2, mz], [self.L + ext if not along else along, y1 - y0, thick], col, rotate=[0, round(self.ang, 3), 0], **k)


# ============================================================ command balcony
def balcony():
    D, W = 0.58, 1.05
    P, C, B, A, G = [], [], [], [], []

    def slab(nm, inset, y0, y1, col, L):
        k = 2.7 - inset * R2
        L.append(c(nm, [0, (y0 + y1) / 2, (1.5 - inset) / 2], [4.4 - 2 * inset, y1 - y0, 1.5 - inset], col, round=0.01))
        for s in (1, -1):
            L.append(c(f"{nm}cut{s}", [s * (k / 2 + 1.414), (y0 + y1) / 2, k / 2 + 1.414], [5, 3, 4], "#888888", mode="sub", rotate=[0, s * 45, 0], round=0))
    # stepped underside, smallest first (each cutter only trims what is already there)
    slab("s3", 0.3, 0.2, 0.28, PEARL, P)
    slab("s2", 0.14, 0.28, 0.38, PEARL, P)
    slab("s1", 0.0, 0.38, D, PEARL, P)
    slab("keel", 0.55, 0.14, 0.2, CHROME, C)
    # corbels
    for x, zm in ((0, 1.1), (-0.9, 1.1), (0.9, 1.1), (-1.8, 0.42), (1.8, 0.42)):
        P.append(c(f"cb1{x}", [x, 0.15, zm / 2], [0.36, 0.1, zm], PEARL))
        P.append(c(f"cb2{x}", [x, 0.05, zm * 0.275], [0.36, 0.1, zm * 0.55], PEARL))
        B.append(c(f"cbb{x}", [x, 0.15, zm + 0.01], [0.38, 0.04, 0.02], BRASS))
        C.append(c(f"cbc{x}", [x, 0.095, zm * 0.275], [0.4, 0.02, zm * 0.55 + 0.04], CHROME))
    for x in (-1.35, -0.45, 0.45, 1.35):
        zl = 0.55 if abs(x) < 1 else 0.5
        P.append(c(f"cof{x}", [x, 0.2, 0.2 + zl / 2], [0.4, 0.1, zl], REC, mode="sub", round=0))
        G.append(c(f"cofg{x}", [x, 0.2425, 0.2 + zl / 2], [0.28, 0.015, zl - 0.14], GLOW, round=0))
    # parapet path, right-back round to left-back
    pts = [(2.07, 0.0), (2.07, 0.446), (1.146, 1.37), (-1.146, 1.37), (-2.07, 0.446), (-2.07, 0.0)]
    for i in range(5):
        sg = Seg(pts[i], pts[i + 1])
        P.append(sg.box(f"wall{i}", 0, D, W, 0.24, PEARL, round=0.008))
        C.append(sg.box(f"cap{i}", 0, W, W + 0.12, 0.34, CHROME, round=0.02))
        # fascia: glow groove and brass band on the slab edge
        P.append(sg.box(f"fg{i}", 0.13, 0.43, 0.49, 0.08, REC, mode="sub", ext=-0.1, round=0))
        G.append(sg.box(f"fgl{i}", 0.11, 0.435, 0.485, 0.03, GLOW, ext=-0.15, round=0))
        B.append(sg.box(f"fb{i}", 0.14, 0.53, 0.57, 0.03, BRASS, ext=-0.05, round=0))
        if sg.L > 1.0:
            cnt = 2 if sg.L > 2 else 1
            pl = sg.L / cnt - 0.45 if cnt == 2 else sg.L - 0.6
            for j in range(cnt):
                a = (j - (cnt - 1) / 2) * sg.L / cnt
                for s in (1, -1):
                    def at(nm, off, y0, y1, th, col, ln, **k):
                        o = sg.box(nm, s * off, y0, y1, th, col, along=ln, **k)
                        dx = (sg.q[0] - sg.p[0]) / sg.L * a
                        dz = (sg.q[1] - sg.p[1]) / sg.L * a
                        o["at"][0] += dx
                        o["at"][2] += dz
                        return o
                    P.append(at(f"pn{i}{j}{s}", 0.12, 0.65, 0.98, 0.08, REC, pl, mode="sub", round=0))
                    A.append(at(f"pa{i}{j}{s}", 0.0875, 0.66, 0.97, 0.025, BLUE, pl - 0.04, round=0))
                    G.append(at(f"pg{i}{j}{s}", 0.1, 0.79, 0.84, 0.03, GLOW, pl - 0.3, round=0))
    # piers at the vertices
    for s in (1, -1):
        for k, (x, z) in enumerate(((1.146, 1.37), (2.07, 0.446))):
            x *= s
            P.append(c(f"pier{s}{k}", [x, (0.3 + 1.27) / 2, z], [0.34, 0.97, 0.34], PEARL, round=0.01))
            C.append(c(f"pcap{s}{k}", [x, 1.305, z], [0.44, 0.07, 0.44], CHROME, round=0.012))
            B.append(c(f"pbr{s}{k}", [x, 0.64, z], [0.36, 0.04, 0.36], BRASS, round=0.004))
            B.append(c(f"pbt{s}{k}", [x, 1.255, z], [0.38, 0.03, 0.38], BRASS, round=0.004))
            if k == 0:
                P.append(c(f"psl{s}{k}", [x, 0.9, z + 0.17], [0.1, 0.5, 0.05], REC, mode="sub", round=0))
                G.append(c(f"psg{s}{k}", [x, 0.9, z + 0.15], [0.05, 0.42, 0.03], GLOW, round=0))
            else:
                P.append(c(f"psl{s}{k}", [x + s * 0.17, 0.9, z], [0.05, 0.5, 0.1], REC, mode="sub", round=0))
                G.append(c(f"psg{s}{k}", [x + s * 0.15, 0.9, z], [0.03, 0.42, 0.05], GLOW, round=0))
    # console ledge on the front
    C.append(c("console", [0, W + 0.05, 1.2], [2.0, 0.1, 0.6], CHROME, round=0.015))
    C.append(c("cons_rec", [0, W + 0.1, 1.2], [1.5, 0.04, 0.34], REC, mode="sub", round=0))
    A.append(c("cons_blue", [0, W + 0.0875, 1.2], [1.5, 0.025, 0.34], BLUE, round=0))
    G += [c(f"cons_g{s}", [s * 0.62, W + 0.098, 1.2], [0.05, 0.02, 0.3], GLOW, round=0) for s in (-1, 1)]
    B.append(c("cons_lip", [0, W + 0.05, 1.51], [1.9, 0.07, 0.02], BRASS, round=0))
    for s in (-1, 1):
        P.append(c(f"cbk{s}", [s * 0.62, 0.94, 1.1], [0.3, 0.22, 0.38], PEARL, round=0.01))
        C.append(c(f"cbkc{s}", [s * 0.62, 0.825, 1.1], [0.34, 0.03, 0.42], CHROME, round=0.005))
    # back plate with recessed panels, front and rear
    P.append(c("back", [0, 0.95, -0.1], [4.4, 1.9, 0.2], PEARL, round=0.01))
    C.append(c("bcap", [0, 1.94, -0.1], [4.52, 0.1, 0.34], CHROME, round=0.015))
    B.append(c("bbrass", [0, 1.84, 0.005], [4.3, 0.05, 0.03], BRASS, round=0))
    for s in (-1, 1):
        C.append(c(f"pil{s}", [s * 2.14, 0.95, -0.02], [0.16, 1.9, 0.32], CHROME, round=0.01))
    for x in (-1.4, 0, 1.4):
        P.append(c(f"bp{x}", [x, 1.5, 0], [1.1, 0.5, 0.12], REC, mode="sub", round=0))
        A.append(c(f"bpa{x}", [x, 1.5, -0.045], [1.04, 0.44, 0.03], BLUE, round=0))
        G.append(c(f"bpg{x}", [x, 1.5, -0.025], [0.8, 0.05, 0.02], GLOW, round=0))
        P.append(c(f"rp{x}", [x, 1.0, -0.2], [1.1, 0.9, 0.1], REC, mode="sub", round=0))
        A.append(c(f"rpa{x}", [x, 1.0, -0.165], [1.04, 0.84, 0.03], BLUE, round=0))
        G.append(c(f"rpg{x}", [x, 1.0, -0.185], [0.8, 0.06, 0.03], GLOW, round=0))
    return module(LAYERS(P, C, B, A, G), ((-2.25, 2.25), (0, 2.0), (-0.3, 1.6)))


# ============================================================ gantry walkway (3.2 m, tiles on x)
def walkway():
    HL = 1.6
    P, C, B, A, G = [], [], [], [], []
    xs_post = [(-1.55, 0.1), (-0.8, 0.2), (0, 0.2), (0.8, 0.2), (1.55, 0.1)]
    for s in (1, -1):
        z = s * 0.8
        P.append(c(f"gird{s}", [0, 0.625, z], [3.2, 0.45, 0.2], PEARL, round=0.008))
        C.append(c(f"flange{s}", [0, 0.875, z], [3.2, 0.05, 0.3], CHROME, round=0.008))
        C.append(c(f"gplate{s}", [0, 0.385, z], [3.2, 0.03, 0.28], CHROME, round=0.005))
        # kick panel, rails
        P.append(c(f"kick{s}", [0, 0.99, z], [3.2, 0.18, 0.16], PEARL, round=0.008))
        B.append(c(f"kb{s}", [0, 1.095, z], [3.2, 0.03, 0.2], BRASS, round=0.004))
        C.append(c(f"trail{s}", [0, 1.52, z], [3.2, 0.12, 0.14], CHROME, round=0.02))
        C.append(c(f"mrail{s}", [0, 1.23, z], [3.2, 0.1, 0.12], CHROME, round=0.02))
        for x, w in xs_post:
            P.append(c(f"post{s}{x}", [x, 1.2, z], [w, 0.6, 0.22], PEARL, round=0.008))
            C.append(c(f"pcap{s}{x}", [x, 1.585, z], [w + 0.04, 0.07, 0.3], CHROME, round=0.01))
            B.append(c(f"pbr{s}{x}", [x, 0.97, z], [w + 0.02, 0.04, 0.24], BRASS, round=0.004))
        for x in (-1.2, -0.4, 0.4, 1.2):
            # deep fascia panel on the outer face
            P.append(c(f"fp{s}{x}", [x, 0.65, s * 0.9], [0.56, 0.3, 0.08], REC, mode="sub", round=0))
            A.append(c(f"fa{s}{x}", [x, 0.65, s * 0.8725], [0.52, 0.26, 0.025], BLUE, round=0))
            G.append(c(f"fg{s}{x}", [x, 0.65, s * 0.8875], [0.4, 0.05, 0.015], GLOW, round=0))
            # kick-panel slot
            P.append(c(f"ks{s}{x}", [x, 0.99, s * 0.88], [0.5, 0.1, 0.05], REC, mode="sub", round=0))
            G.append(c(f"kg{s}{x}", [x, 0.99, s * 0.872], [0.42, 0.04, 0.015], GLOW, round=0))
        # legs: foot, post, bearing plate, diamond gussets
        for lx in (-0.8, 0.8):
            P.append(c(f"foot{s}{lx}", [lx, 0.05, z], [0.58, 0.1, 0.58], PEARL, round=0.01))
            P.append(c(f"leg{s}{lx}", [lx, 0.22, z], [0.44, 0.26, 0.44], PEARL, round=0.01))
            C.append(c(f"bear{s}{lx}", [lx, 0.35, z], [0.6, 0.05, 0.5], CHROME, round=0.005))
            B.append(c(f"lb{s}{lx}", [lx, 0.12, z], [0.46, 0.03, 0.46], BRASS, round=0.004))
            P.append(c(f"cap{s}{lx}", [lx, 0.315, z], [0.84, 0.08, 0.5], PEARL, round=0.008))
    for lx in (-0.8, 0.8):
        P.append(c(f"xm{lx}", [lx, 0.28, 0], [0.4, 0.24, 1.2], PEARL, round=0.01))
        C.append(c(f"xmc{lx}", [lx, 0.405, 0], [0.5, 0.03, 1.3], CHROME, round=0.005))
        P.append(c(f"xms{lx}", [lx + 0.2, 0.28, 0], [0.04, 0.12, 0.7], REC, mode="sub", round=0))
        G.append(c(f"xmg{lx}", [lx + 0.188, 0.28, 0], [0.03, 0.06, 0.6], GLOW, round=0))
    # deck, ribs underneath, slots
    P.append(c("deck", [0, 0.74, 0], [3.2, 0.16, 1.4], PEARL, round=0.008))
    for x in (-1.2, -0.4, 0.4, 1.2):
        P.append(c(f"rib{x}", [x, 0.53, 0], [0.16, 0.26, 1.4], PEARL, round=0.008))
        C.append(c(f"ribc{x}", [x, 0.395, 0], [0.22, 0.03, 1.4], CHROME, round=0.005))
        P.append(c(f"ribn{x}", [x, 0.48, 0], [0.2, 0.1, 0.7], REC, mode="sub", round=0))
        G.append(c(f"ribg{x}", [x, 0.48, 0], [0.12, 0.05, 0.6], GLOW, round=0))
    for i in range(16):
        x = -1.5 + 0.2 * i
        P.append(c(f"slot{i}", [x, 0.82, 0], [0.08, 0.08, 1.0], REC, mode="sub", round=0))
        if i % 2 == 0:
            G.append(c(f"slg{i}", [x, 0.7875, 0], [0.05, 0.015, 0.9], GLOW, round=0))
    for s in (-1, 1):
        P.append(c(f"edg{s}", [0, 0.82, s * 0.62], [3.2, 0.08, 0.05], REC, mode="sub", round=0))
        G.append(c(f"edgg{s}", [0, 0.7875, s * 0.62], [3.2, 0.015, 0.03], GLOW, round=0))
    return module(LAYERS(P, C, B, A, G), ((-HL, HL), (0, 1.7), (-1.0, 1.0)))


# ============================================================ lift platform
def lift():
    P, C, B, A, G = [], [], [], [], []
    P.append(c("base", [0, 0.06, 0], [2.96, 0.12, 2.96], PEARL, round=0.008))
    P.append(c("base2", [0, 0.15, 0], [2.5, 0.1, 2.5], PEARL, round=0.008))
    P.append(rod("well", [0, 0.14, 0], [0, 0.26, 0], 0.9, REC, mode="sub"))
    C.append(rod("wellc", [0, 0.14, 0], [0, 0.19, 0], 0.7, CHROME))
    G.append(rod("wellg", [0, 0.141, 0], [0, 0.156, 0], 0.86, GLOW))
    G.append(rod("wellgs", [0, 0.14, 0], [0, 0.17, 0], 0.76, GLOW, mode="sub"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 1.3, sz * 1.3
            P.append(c(f"col{sx}{sz}", [cx, 1.3, cz], [0.3, 2.4, 0.3], PEARL, round=0.01))
            C.append(c(f"cap{sx}{sz}", [cx, 2.55, cz], [0.44, 0.1, 0.44], CHROME, round=0.012))
            B.append(c(f"capb{sx}{sz}", [cx, 2.48, cz], [0.4, 0.04, 0.4], BRASS, round=0.004))
            C.append(c(f"collar{sx}{sz}", [cx, 0.57, cz], [0.44, 0.62, 0.44], CHROME, round=0.012))
            B.append(c(f"colb{sx}{sz}", [cx, 0.57, cz], [0.46, 0.04, 0.46], BRASS, round=0.004))
            A.append(c(f"colA{sx}{sz}", [cx, 2.1, cz], [0.32, 0.14, 0.32], BLUE, round=0.004))
            # guide rails on the two inner faces
            C.append(c(f"railz{sx}{sz}", [cx, 1.4, cz - sz * 0.18], [0.1, 2.1, 0.08], CHROME, round=0.008))
            C.append(c(f"railx{sx}{sz}", [cx - sx * 0.18, 1.4, cz], [0.08, 2.1, 0.1], CHROME, round=0.008))
            # glow slots on the two outer faces
            P.append(c(f"slx{sx}{sz}", [cx + sx * 0.15, 1.5, cz], [0.08, 0.9, 0.1], REC, mode="sub", round=0))
            G.append(c(f"slgx{sx}{sz}", [cx + sx * 0.14, 1.5, cz], [0.03, 0.8, 0.06], GLOW, round=0))
            P.append(c(f"slz{sx}{sz}", [cx, 1.5, cz + sz * 0.15], [0.1, 0.9, 0.08], REC, mode="sub", round=0))
            G.append(c(f"slgz{sx}{sz}", [cx, 1.5, cz + sz * 0.14], [0.06, 0.8, 0.03], GLOW, round=0))
    # headers: back and both sides, open at the front
    P.append(c("hb", [0, 2.34, -1.3], [2.6, 0.28, 0.3], PEARL, round=0.008))
    for s in (-1, 1):
        P.append(c(f"hs{s}", [s * 1.3, 2.34, 0], [0.3, 0.28, 2.6], PEARL, round=0.008))
        C.append(c(f"hsc{s}", [s * 1.3, 2.185, 0], [0.34, 0.03, 2.6], CHROME, round=0.005))
        P.append(c(f"hsg{s}", [s * 1.45, 2.42, 0], [0.08, 0.06, 2.0], REC, mode="sub", round=0))
        G.append(c(f"hsgl{s}", [s * 1.43, 2.42, 0], [0.03, 0.04, 1.9], GLOW, round=0))
        A.append(c(f"hsa{s}", [s * 1.46, 2.29, 0], [0.03, 0.12, 1.7], BLUE, round=0))
        B.append(c(f"hsb{s}", [s * 1.3, 2.495, 0], [0.34, 0.03, 2.5], BRASS, round=0.004))
    C.append(c("hbc", [0, 2.185, -1.3], [2.6, 0.03, 0.34], CHROME, round=0.005))
    P.append(c("hbg", [0, 2.42, -1.15], [2.0, 0.06, 0.08], REC, mode="sub", round=0))
    G.append(c("hbgl", [0, 2.42, -1.17], [1.9, 0.04, 0.03], GLOW, round=0))
    A.append(c("hba", [0, 2.29, -1.14], [1.7, 0.12, 0.03], BLUE, round=0))
    P.append(c("hbr", [0, 2.42, -1.45], [2.0, 0.06, 0.08], REC, mode="sub", round=0))
    G.append(c("hbrl", [0, 2.42, -1.43], [1.9, 0.04, 0.03], GLOW, round=0))
    B.append(c("hbb", [0, 2.495, -1.3], [2.5, 0.03, 0.34], BRASS, round=0.004))
    # the pad
    C.append(c("keel", [0, 0.33, 0], [1.9, 0.04, 1.9], CHROME, round=0.005))
    P.append(c("pad1", [0, 0.43, 0], [2.2, 0.16, 2.2], PEARL, round=0.008))
    P.append(c("pad2", [0, 0.68, 0], [2.34, 0.34, 2.34], PEARL, round=0.01))
    for s in (-1, 1):
        C.append(c(f"pbz{s}", [0, 0.59, s * 1.18], [2.3, 0.06, 0.03], CHROME, round=0.004))
        C.append(c(f"pbx{s}", [s * 1.18, 0.59, 0], [0.03, 0.06, 2.3], CHROME, round=0.004))
        P.append(c(f"psz{s}", [0, 0.72, s * 1.17], [1.8, 0.06, 0.08], REC, mode="sub", round=0))
        G.append(c(f"psgz{s}", [0, 0.72, s * 1.155], [1.8, 0.04, 0.03], GLOW, round=0))
        P.append(c(f"psx{s}", [s * 1.17, 0.72, 0], [0.08, 0.06, 1.8], REC, mode="sub", round=0))
        G.append(c(f"psgx{s}", [s * 1.155, 0.72, 0], [0.03, 0.04, 1.8], GLOW, round=0))
        P.append(c(f"tgz{s}", [0, 0.85, s * 1.0], [2.06, 0.08, 0.06], REC, mode="sub", round=0))
        G.append(c(f"tgzg{s}", [0, 0.8275, s * 1.0], [2.0, 0.015, 0.03], GLOW, round=0))
        P.append(c(f"tgx{s}", [s * 1.0, 0.85, 0], [0.06, 0.08, 2.06], REC, mode="sub", round=0))
        G.append(c(f"tgxg{s}", [s * 1.0, 0.8275, 0], [0.03, 0.015, 2.0], GLOW, round=0))
    # central ring with a chrome and brass boss
    P.append(rod("ring", [0, 0.81, 0], [0, 0.86, 0], 0.85, REC, mode="sub"))
    P.append(rod("island", [0, 0.8, 0], [0, 0.85, 0], 0.75, PEARL))
    G.append(rod("ringg", [0, 0.815, 0], [0, 0.83, 0], 0.82, GLOW))
    G.append(rod("ringgs", [0, 0.8, 0], [0, 0.85, 0], 0.77, GLOW, mode="sub"))
    B.append(rod("brr", [0, 0.84, 0], [0, 0.86, 0], 0.72, BRASS))
    B.append(rod("brrs", [0, 0.8, 0], [0, 0.9, 0], 0.66, BRASS, mode="sub"))
    C.append(rod("boss", [0, 0.84, 0], [0, 0.865, 0], 0.5, CHROME))
    A.append(rod("bossa", [0, 0.86, 0], [0, 0.875, 0], 0.34, BLUE))
    return module(LAYERS(P, C, B, A, G), ((-1.5, 1.5), (0, 2.65), (-1.5, 1.5)), 0.9)


T = {"balcony": ("balcony_command", balcony), "walkway": ("walkway_gantry", walkway), "lift": ("lift_platform", lift)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
