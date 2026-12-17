"""Space opera batch 62: roof_vent_stack, street_landing_pad, street_plaza_dais. python tools/designs/roof_vent_stack.py [vent pad dais]"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
PEARL, CHROME, BRASS, BLUE, GLOW, REC = "#f8f6ef", "#c8ccd2", "#c9a24a", "#1f3f8f", "#9fecff", "#cfd5df"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, [round(v, 4) for v in at], [round(v, 4) for v in size], col, **k)


def rod(n, y0, y1, r, col, x=0, z=0, **k):
    k.setdefault("round", 0)
    return _rod(n, [x, round(y0, 4), z], [x, round(y1, 4), z], round(r, 4), col, **k)


def lathe(n, y0, pts, col, x=0, z=0, **k):
    h0, h1 = pts[0][1], pts[-1][1]
    mid = (h0 + h1) / 2
    return {"name": n, "brush": "lathe", "at": [x, round(y0 + mid, 4), z], "color": col,
            "profile": [[round(r, 4), round(h - mid, 4)] for r, h in pts], **k}


def rad(n, r, ang, y, size, col, x=0, z=0, **k):
    t = math.radians(ang)
    return c(n, [x + r * math.cos(t), y, z + r * math.sin(t)], size, col, rotate=[0, round(-ang, 3), 0], **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(P, C, B, A, G, box):
    (x0, x1), (y0, y1), (z0, z1) = box
    out = []
    for name, rough, met, shapes in (("Pearl", 0.5, 0.05, P), ("Chrome", 0.2, 0.95, C), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)):
        shapes = shapes + [c("clip", [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def groove(P, G, n, y0, y1, ro, ri, glow=True, x=0, z=0):
    """annular recess in the pearl surface (top at y1) with glow inlay; call before other cuts"""
    P.append(rod(n + "s", y0, y1 + 0.01, ro, REC, x=x, z=z, mode="sub"))
    P.append(rod(n + "r", y0, y1, ri, PEARL, x=x, z=z))
    if glow:
        G.append(rod(n + "g", y0 + 0.012, y1 - 0.012, ro - 0.012, GLOW, x=x, z=z))
        G.append(rod(n + "gi", y0, y1, ri + 0.012, GLOW, x=x, z=z, mode="sub"))


def loc(cx, cz, ang, lx, lz):
    t = math.radians(ang)
    return [cx + lx * math.cos(t) - lz * math.sin(t), cz + lx * math.sin(t) + lz * math.cos(t)]


# ============================================================ vent stack cluster
def vent():
    P, C, B, A, G = [], [], [], [], []
    PS = []
    # shared base
    P.append(c("base", [0, 0.17, 0], [2.0, 0.34, 1.1], PEARL, round=0.01))
    B.append(c("bb", [0, 0.28, 0], [2.02, 0.04, 1.12], BRASS, round=0.004))
    C.append(c("sill", [0, 0.365, 0], [2.1, 0.05, 1.2], CHROME, round=0.01))
    for s in (-1, 1):
        for i, x in enumerate((-0.58, 0, 0.58)):
            z = s * 0.55
            PS.append(c(f"bp{s}{i}", [x, 0.14, z], [0.4, 0.14, 0.1], REC, mode="sub", round=0))
            A.append(c(f"bpa{s}{i}", [x, 0.14, z - s * 0.0375], [0.36, 0.1, 0.025], BLUE, round=0))
            G.append(c(f"bpg{s}{i}", [x, 0.14, z - s * 0.0375 + s * 0.02], [0.24, 0.025, 0.02], GLOW, round=0))
        PS.append(c(f"bend{s}", [s * 1.0, 0.14, 0], [0.1, 0.14, 0.7], REC, mode="sub", round=0))
        A.append(c(f"benda{s}", [s * 0.9625, 0.14, 0], [0.025, 0.1, 0.66], BLUE, round=0))
        G.append(c(f"bendg{s}", [s * 0.98, 0.14, 0], [0.02, 0.025, 0.4], GLOW, round=0))
    # underside channel
    PS.append(c("under", [0, 0.02, 0], [1.6, 0.06, 0.7], REC, mode="sub", round=0))
    # web between the stacks
    P.append(c("web", [0, 0.8, 0], [1.3, 0.84, 0.34], PEARL, round=0.01))
    C.append(c("webcap", [0, 1.25, 0], [1.34, 0.06, 0.4], CHROME, round=0.01))
    for s in (-1, 1):
        PS.append(c(f"wp{s}", [0, 0.8, s * 0.17], [0.7, 0.36, 0.06], REC, mode="sub", round=0))
        A.append(c(f"wpa{s}", [0, 0.8, s * 0.17 - s * 0.0225], [0.66, 0.32, 0.02], BLUE, round=0))
    stacks = ((-0.58, 0.25, 2.3), (0, 0.33, 2.75), (0.58, 0.25, 2.3))
    for i, (x, r, yh) in enumerate(stacks):
        n = f"s{i}"
        C.append(rod(n + "ca", 0.39, 0.55, r + 0.06, CHROME, x=x, round=0.01))
        B.append(rod(n + "cb", 0.55, 0.59, r + 0.07, BRASS, x=x))
        P.append(rod(n + "sh", 0.59, yh, r, PEARL, x=x, round=0.01))
        # louvred band
        ys = []
        y = 0.95
        while y < yh - 0.55:
            ys.append(y)
            y += 0.17
        for j, yy in enumerate(ys):
            for k in range(10):
                ang = 36 * k + (18 if j % 2 else 0)
                PS.append(rad(f"{n}l{j}_{k}", r, ang, yy, [0.14, 0.06, 0.17], REC, x=x, mode="sub", round=0))
                A.append(rad(f"{n}la{j}_{k}", r - 0.065, ang, yy, [0.025, 0.05, 0.15], BLUE, x=x, round=0))
        # mid collar
        yc = yh - 0.5
        C.append(rod(n + "ma", yc, yc + 0.1, r + 0.05, CHROME, x=x, round=0.01))
        B.append(rod(n + "mb", yc + 0.1, yc + 0.14, r + 0.06, BRASS, x=x))
        # glow groove below the hood
        groove(PS, G, n + "gr", yh - 0.3, yh - 0.22, r + 0.01, r - 0.05, x=x)
        # hood
        yo = yh - 0.2
        C.append(lathe(n + "hd", yo, [(r + 0.04, 0), (r + 0.17, 0.02), (r + 0.17, 0.1), (r + 0.03, 0.2), (r * 0.5, 0.24), (0.0, 0.25)], CHROME, x=x))
        for k in range(8):
            ang = 45 * k + 22.5
            C.append(rad(f"{n}hs{k}", r + 0.17, ang, yo + 0.06, [0.1, 0.05, 0.13], CHROME, x=x, mode="sub", round=0))
            G.append(rad(f"{n}hg{k}", r + 0.135, ang, yo + 0.06, [0.025, 0.03, 0.09], GLOW, x=x, round=0))
        B.append(rod(n + "fin", yo + 0.24, yo + 0.3, 0.07, BRASS, x=x, round=0.005))
        A.append({"name": n + "bead", "brush": "sphere", "at": [x, round(yo + 0.33, 4), 0], "size": [0.1, 0.1, 0.1], "color": BLUE})
    return module(P + PS, C, B, A, G, ((-1.1, 1.1), (0, 3.2), (-0.62, 0.62)))


# ============================================================ landing pad (round, 6 m)
def pad():
    P, C, B, A, G = [], [], [], [], []
    PS = []
    TOP = 0.5
    P.append(rod("s1", 0, 0.22, 3.0, PEARL, round=0.01))
    B.append(rod("sb", 0.22, 0.27, 3.03, BRASS))
    P.append(rod("s2", 0.27, TOP, 2.85, PEARL, round=0.01))
    C.append(rod("rim", 0.27, 0.34, 2.9, CHROME, round=0.01))
    # riser slots in the lower step
    for i in range(24):
        a = 15 * i
        PS.append(rad(f"rz{i}", 3.0, a, 0.11, [0.1, 0.1, 0.2], REC, mode="sub", round=0))
        A.append(rad(f"rza{i}", 2.945, a, 0.11, [0.03, 0.08, 0.17], BLUE, round=0))
        G.append(rad(f"rzg{i}", 2.96, a, 0.11, [0.02, 0.03, 0.1], GLOW, round=0))
    # ring grooves in the deck first (they refill pearl inside)
    groove(PS, G, "g1", TOP - 0.06, TOP, 2.3, 2.17)
    groove(PS, G, "g2", TOP - 0.06, TOP, 1.1, 0.98)
    # blue accent ring between: inlay
    PS.append(rod("bs", TOP - 0.05, TOP + 0.01, 2.55, REC, mode="sub"))
    PS.append(rod("br", TOP - 0.05, TOP, 2.42, PEARL))
    A.append(rod("ba", TOP - 0.035, TOP - 0.012, 2.53, BLUE))
    A.append(rod("bai", TOP - 0.04, TOP, 2.44, BLUE, mode="sub"))
    # chevrons (cut) pointing to the centre
    for q in range(4):
        phi = 90 * q  # radial angle
        for s in (-1, 1):
            for nm, depth, hh, w, col in (("c", 0.06, 0.0, 0.15, REC), ):
                pass
            L = 0.5
            t = math.radians(phi)
            tip = 1.62
            # direction of the arm from the tip, going outwards and sideways
            arm = math.radians(phi + s * 38)
            ctr = [tip * math.cos(t) + 0.5 * L * math.cos(arm), tip * math.sin(t) + 0.5 * L * math.sin(arm)]
            yaw = round(-math.degrees(arm), 3)
            PS.append(c(f"cv{q}{s}", [ctr[0], TOP - 0.02, ctr[1]], [L, 0.06, 0.15], REC, mode="sub", round=0, rotate=[0, yaw, 0]))
            G.append(c(f"cvg{q}{s}", [ctr[0], TOP - 0.035, ctr[1]], [L - 0.05, 0.025, 0.1], GLOW, round=0, rotate=[0, yaw, 0]))
    # central medallion
    C.append(rod("mc", TOP, TOP + 0.03, 0.9, CHROME, round=0.005))
    C.append(rod("mcs", TOP - 0.01, TOP + 0.05, 0.8, CHROME, mode="sub"))
    B.append(rod("mb", TOP, TOP + 0.05, 0.7, BRASS, round=0.005))
    B.append(rod("mbs", TOP - 0.01, TOP + 0.08, 0.6, BRASS, mode="sub"))
    A.append(rod("ma", TOP, TOP + 0.07, 0.5, BLUE, round=0.005))
    A.append(rod("mas", TOP - 0.01, TOP + 0.1, 0.38, BLUE, mode="sub"))
    G.append(rod("mg", TOP, TOP + 0.04, 0.3, GLOW))
    # edge lights: chunky sockets round the deck rim
    for i in range(16):
        a = 22.5 * i + 11.25
        PS.append(rad(f"el{i}", 2.7, a, TOP - 0.02, [0.22, 0.08, 0.16], REC, mode="sub", round=0))
        G.append(rad(f"elg{i}", 2.7, a, TOP - 0.035, [0.17, 0.04, 0.11], GLOW, round=0))
    # beacon posts on the diagonals
    for q in range(4):
        th = 45 + 90 * q
        cx, cz = 2.5 * math.cos(math.radians(th)), 2.5 * math.sin(math.radians(th))
        yaw = round(-th, 3)
        def at(lx, lz, y):
            p = loc(cx, cz, th, lx, lz)
            return [p[0], y, p[1]]
        P.append(c(f"pp{q}", at(0, 0, TOP + 0.06), [0.46, 0.12, 0.46], PEARL, rotate=[0, yaw, 0], round=0.01))
        P.append(c(f"ps{q}", at(0, 0, TOP + 0.39), [0.32, 0.54, 0.32], PEARL, rotate=[0, yaw, 0], round=0.008))
        for s in (-1, 1):
            for j, (lx, lz, sz, sg) in enumerate(((s * 0.16, 0, [0.04, 0.34, 0.2], [0.02, 0.28, 0.12]), (0, s * 0.16, [0.2, 0.34, 0.04], [0.12, 0.28, 0.02]))):
                PS.append(c(f"pc{q}{s}{j}", at(lx, lz, TOP + 0.4), sz, REC, mode="sub", round=0, rotate=[0, yaw, 0]))
                G.append(c(f"pg{q}{s}{j}", at(lx * 0.97, lz * 0.97, TOP + 0.4), sg, GLOW, round=0, rotate=[0, yaw, 0]))
        C.append(c(f"pk{q}", at(0, 0, TOP + 0.7), [0.42, 0.1, 0.42], CHROME, rotate=[0, yaw, 0], round=0.01))
        B.append(c(f"pb{q}", at(0, 0, TOP + 0.77), [0.44, 0.04, 0.44], BRASS, rotate=[0, yaw, 0], round=0.004))
        C.append(rod(f"pl{q}", TOP + 0.79, TOP + 1.0, 0.2, CHROME, x=cx, z=cz, round=0.005))
        G.append(rod(f"plg{q}", TOP + 0.83, TOP + 0.97, 0.205, GLOW, x=cx, z=cz))
        C.append(rod(f"pcp{q}", TOP + 1.0, TOP + 1.08, 0.25, CHROME, x=cx, z=cz, round=0.01))
        B.append(rod(f"pf{q}", TOP + 1.08, TOP + 1.16, 0.07, BRASS, x=cx, z=cz, round=0.005))
    # underside: foot ring recess
    PS.append(rod("under", -0.01, 0.1, 2.6, REC, mode="sub"))
    PS.append(rod("underf", 0, 0.1, 2.2, PEARL))
    PS.append(rod("underc", -0.01, 0.14, 1.5, REC, mode="sub"))
    return module(P + PS, C, B, A, G, ((-3.1, 3.1), (0, 1.8), (-3.1, 3.1)))


# ============================================================ plaza dais (round, 4.5 m)
def dais():
    P, C, B, A, G = [], [], [], [], []
    PS = []
    P.append(rod("s1", 0, 0.25, 2.25, PEARL, round=0.01))
    B.append(rod("b1", 0.25, 0.29, 2.27, BRASS)); B.append(rod("b1s", 0.2, 0.3, 2.2, BRASS, mode="sub"))
    P.append(rod("s2", 0.25, 0.5, 1.9, PEARL, round=0.01))
    C.append(rod("c2", 0.5, 0.56, 1.95, CHROME, round=0.01)); C.append(rod("c2s", 0.45, 0.6, 1.62, CHROME, mode="sub"))
    P.append(rod("s3", 0.5, 0.79, 1.55, PEARL, round=0.01))
    B.append(rod("b3", 0.68, 0.72, 1.57, BRASS))
    TOP = 0.79
    # riser slots on the three steps
    for i in range(24):
        a = 15 * i
        PS.append(rad(f"r1{i}", 2.25, a, 0.13, [0.1, 0.1, 0.22], REC, mode="sub", round=0))
        A.append(rad(f"r1a{i}", 2.195, a, 0.13, [0.03, 0.08, 0.19], BLUE, round=0))
        G.append(rad(f"r1g{i}", 2.21, a, 0.13, [0.02, 0.03, 0.1], GLOW, round=0))
    for i in range(18):
        a = 20 * i
        PS.append(rad(f"r2{i}", 1.9, a, 0.38, [0.1, 0.1, 0.24], REC, mode="sub", round=0))
        A.append(rad(f"r2a{i}", 1.845, a, 0.38, [0.03, 0.08, 0.21], BLUE, round=0))
        G.append(rad(f"r2g{i}", 1.86, a, 0.38, [0.02, 0.03, 0.12], GLOW, round=0))
    for i in range(16):
        a = 22.5 * i
        PS.append(rad(f"r3{i}", 1.55, a, 0.63, [0.1, 0.1, 0.24], REC, mode="sub", round=0))
        A.append(rad(f"r3a{i}", 1.495, a, 0.63, [0.03, 0.08, 0.21], BLUE, round=0))
        G.append(rad(f"r3g{i}", 1.51, a, 0.63, [0.02, 0.03, 0.12], GLOW, round=0))
    # inlay grooves in the top deck
    groove(PS, G, "g1", TOP - 0.06, TOP, 1.2, 1.08)
    groove(PS, G, "g2", TOP - 0.06, TOP, 0.9, 0.82, glow=False)
    # eight star rays between the rostrum and the ring, cut with glow inlay
    for i in range(8):
        a = 45 * i + 22.5
        PS.append(rad(f"ry{i}", 0.97, a, TOP - 0.02, [0.3, 0.06, 0.1], REC, mode="sub", round=0))
        G.append(rad(f"ryg{i}", 0.97, a, TOP - 0.035, [0.24, 0.025, 0.06], GLOW, round=0))
    # brass medallion ring around the rostrum
    B.append(rod("mb", TOP, TOP + 0.03, 0.78, BRASS, round=0.004))
    B.append(rod("mbs", TOP - 0.01, TOP + 0.06, 0.7, BRASS, mode="sub"))
    # rostrum block, stepped with a sloped chrome cap
    P.append(c("ro1", [0, TOP + 0.2, 0], [0.9, 0.4, 0.9], PEARL, round=0.01))
    C.append(c("ro1c", [0, TOP + 0.44, 0], [0.98, 0.07, 0.98], CHROME, round=0.01))
    P.append(c("ro2", [0, TOP + 0.74, 0], [0.7, 0.5, 0.7], PEARL, round=0.01))
    B.append(c("ro2b", [0, TOP + 0.5, 0], [0.74, 0.04, 0.74], BRASS, round=0.004))
    for q in range(4):
        a = 90 * q
        PS.append(rad(f"rp{q}", 0.45, a, TOP + 0.22, [0.1, 0.24, 0.5], REC, mode="sub", round=0))
        A.append(rad(f"rpa{q}", 0.4125, a, TOP + 0.22, [0.025, 0.2, 0.46], BLUE, round=0))
        G.append(rad(f"rpg{q}", 0.425, a, TOP + 0.22, [0.02, 0.03, 0.36], GLOW, round=0))
        PS.append(rad(f"rq{q}", 0.35, a, TOP + 0.76, [0.1, 0.28, 0.4], REC, mode="sub", round=0))
        A.append(rad(f"rqa{q}", 0.3125, a, TOP + 0.76, [0.025, 0.24, 0.36], BLUE, round=0))
        G.append(rad(f"rqg{q}", 0.325, a, TOP + 0.76, [0.02, 0.03, 0.26], GLOW, round=0))
    C.append(c("ro3", [0, TOP + 1.04, 0], [0.82, 0.08, 0.82], CHROME, round=0.015))
    C.append(c("ro3s", [0, TOP + 1.07, 0], [0.5, 0.06, 0.5], CHROME, mode="sub", round=0))
    G.append(c("ro3g", [0, TOP + 1.055, 0], [0.46, 0.025, 0.46], GLOW, round=0))
    A.append(c("ro3b", [0, TOP + 1.1, 0], [0.4, 0.06, 0.4], BLUE, round=0.004))
    # balustrade stub piers round the rim, open at the front (+Z)
    for i in range(14):
        a = 360 / 14 * i
        if 55 < a < 125:
            continue
        r = 1.37
        cx, cz = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        yaw = round(-a, 3)
        P.append(c(f"pi{i}", [cx, TOP + 0.24, cz], [0.28, 0.48, 0.28], PEARL, rotate=[0, yaw, 0], round=0.008))
        C.append(c(f"pic{i}", [cx, TOP + 0.5, cz], [0.36, 0.06, 0.36], CHROME, rotate=[0, yaw, 0], round=0.01))
        B.append(c(f"pib{i}", [cx, TOP + 0.07, cz], [0.32, 0.04, 0.32], BRASS, rotate=[0, yaw, 0], round=0.004))
        p = loc(cx, cz, a, 0.1, 0)
        PS.append(c(f"pis{i}", [p[0], TOP + 0.28, p[1]], [0.1, 0.22, 0.14], REC, mode="sub", round=0, rotate=[0, yaw, 0]))
        p2 = loc(cx, cz, a, 0.0725, 0)
        G.append(c(f"pig{i}", [p2[0], TOP + 0.28, p2[1]], [0.02, 0.18, 0.1], GLOW, round=0, rotate=[0, yaw, 0]))
    # underside recess
    PS.append(rod("under", -0.01, 0.1, 2.0, REC, mode="sub"))
    PS.append(rod("underf", 0, 0.1, 1.5, PEARL))
    return module(P + PS, C, B, A, G, ((-2.35, 2.35), (0, 2.0), (-2.35, 2.35)))


T = {"vent": ("architecture/roofs/roof_vent_stack", vent), "pad": ("architecture/street/street_landing_pad", pad), "dais": ("architecture/street/street_plaza_dais", dais)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = ROOT / "space_opera" / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name, "c01.json")
