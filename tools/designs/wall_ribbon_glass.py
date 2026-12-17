"""Classic futurism walls: ribbon glass wall, curved sweep wall, saucer pier wall.
    python tools/designs/wall_ribbon_glass.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / "classic_futurism/architecture/walls"
WHITE, CHROME, TURQ, CORAL, SUN, GLASS = "#f3f1ea", "#d4dbe3", "#52d6cb", "#ff8f78", "#ffd84a", "#bfeaf2"


def c(n, at, size, col=WHITE, **k):
    k.setdefault("round", 0.01)
    col = k.pop("paint", col)
    return {"name": n, "brush": "cube", "at": at, "size": size, "color": col, "blend": 0, **k}


def sub(n, at, size, paint=WHITE, **k):
    return c(n, at, size, paint, mode="sub", round=0, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": col, "blend": 0, **k}


def cyl(n, at, r, h, col, **k):  # upright disc, flat on y
    k.setdefault("round", 0)
    return {"name": n, "brush": "cylinder", "at": at, "size": [2 * r, h, 2 * r], "color": col, "blend": 0, **k}


def lay(name, rough, met, shapes, clip=None):
    if clip:
        shapes = shapes + [c("clip", *clip, "#888888", mode="intersect", round=0)]
    return {"name": name, "roughness": rough, "metallic": met, "shapes": shapes}


# ---------------------------------------------------------------- ribbon window wall
def ribbon():
    W, H = 4.0, 3.5
    P, G, M = [], [], []
    P += [c("pl1", [0, 0.09, 0], [W, 0.18, 0.5]), c("pl2", [0, 0.28, 0], [W, 0.2, 0.4]),
          c("base", [0, 0.75, 0], [W, 0.9, 0.32], round=0), c("e1", [0, 2.625, 0], [W, 0.25, 0.4]),
          c("e2", [0, 2.925, 0], [W, 0.35, 0.5]), c("par", [0, 3.275, 0], [W, 0.35, 0.38], round=0),
          c("lip", [0, 3.46, 0], [W, 0.06, 0.44])]
    G.append(c("glass", [0, 1.85, 0], [W, 1.4, 0.06], GLASS, round=0))
    bays = [-1.6, -0.8, 0, 0.8, 1.6]
    for s in (1, -1):
        for i in range(-9, 10):  # dentils on the parapet
            P.append(sub(f"den{s}{i}", [i * 0.2 + 0.1 if False else i * 0.2, 3.3, s * 0.19], [0.08, 0.18, 0.08]))
        P.append(sub(f"eg{s}", [0, 2.925, s * 0.25], [W + 1, 0.1, 0.06]))
        P.append(c(f"ecor{s}", [0, 2.925, s * 0.205], [W, 0.08, 0.05], CORAL, round=0.004))
        P.append(sub(f"lg{s}", [0, 0.33, s * 0.2], [W + 1, 0.035, 0.06]))
        for k, x in enumerate(bays):  # recessed pastel spandrel panels with a chrome boss
            P.append(sub(f"sp{s}{k}", [x, 0.72, s * 0.16], [0.62, 0.5, 0.1]))
            P.append(c(f"in{s}{k}", [x, 0.72, s * 0.14], [0.56, 0.44, 0.05], TURQ if k % 2 == 0 else CORAL, round=0.004))
            M.append(cyl(f"bo{s}{k}", [x, 0.72, s * 0.17], 0.09, 0.05, CHROME, rotate=[90, 0, 0]))
            M.append(cyl(f"bd{s}{k}", [x, 0.72, s * 0.2], 0.045, 0.03, SUN, rotate=[90, 0, 0]))
    for k in range(6):  # chrome mullions, solid
        x = -2 + 0.8 * k
        M.append(c(f"mu{k}", [x, 1.85, 0], [0.12, 1.4, 0.22], CHROME, round=0.008))
        for s in (1, -1):
            M.append(c(f"mc{k}{s}", [x, 1.85, s * 0.125], [0.17, 0.3, 0.03], CHROME, round=0.004))
    M += [c("sill", [0, 1.17, 0], [W, 0.07, 0.3], CHROME), c("head", [0, 2.5, 0], [W, 0.06, 0.24], CHROME),
          c("tr", [0, 1.85, 0], [W, 0.05, 0.16], CHROME), c("cap", [0, 3.505, 0], [W, 0.03, 0.46], CHROME, round=0.004)]
    return {"layers": [lay("Concrete", 0.45, 0, P, ([0, 1.75, 0], [W, H, 4])), lay("Glass", 0.03, 0, G, ([0, 1.75, 0], [W, H, 4])),
                       lay("Metal", 0.2, 1, M, ([0, 1.75, 0], [W, H, 4]))]}


# ---------------------------------------------------------------- curved sweep wall (quarter rotunda)
def sweep():
    H, R, T = 3.5, 3.0, 0.4
    C = [-1.5, -1.5]
    P, M, A = [], [], []

    def ring(L, n, ro, ri, y0, y1, col, **k):
        at = [C[0], (y0 + y1) / 2, C[1]]
        L.append(cyl(n, at, ro, y1 - y0, col, **k))
        L.append({**cyl(n + "i", at, ri, y1 - y0 + 0.04, col, mode="sub"), "round": 0})

    ri = R - T
    ring(P, "foot", R + 0.1, ri - 0.1, 0, 0.2, WHITE)
    ring(P, "foot2", R + 0.04, ri - 0.04, 0.2, 0.4, WHITE)
    ring(P, "b0", R, ri, 0.4, 0.9, WHITE)
    ring(P, "g1", R - 0.1, ri + 0.07, 0.9, 1.15, WHITE)  # speed groove core
    ring(P, "b1", R, ri, 1.15, 1.95, WHITE)
    ring(P, "g2", R - 0.1, ri + 0.07, 1.95, 2.2, WHITE)
    ring(P, "b2", R, ri, 2.2, 3.2, WHITE)
    ring(P, "top", R + 0.04, ri - 0.04, 3.2, 3.3, WHITE)
    for n, y0, y1 in (("a1", 0.93, 1.12), ("a2", 1.98, 2.17)):  # coral / turquoise grooves, recessed
        ring(A, n, R - 0.05, ri + 0.05 - 0.0, y0, y1, CORAL if n == "a1" else TURQ)
    ring(M, "cap", R + 0.07, ri - 0.07, 3.3, 3.5, CHROME)
    ring(A, "lipA", R + 0.06, ri - 0.06, 3.26, 3.3, SUN)
    ring(M, "toe", R + 0.12, ri - 0.12, 0, 0.06, CHROME)
    for th in (30, 60):  # chrome ribs outside and in
        t = math.radians(th)
        for r in (R, ri):
            M.append(c(f"rib{th}{r}", [C[0] + r * math.cos(t), 1.8, C[1] + r * math.sin(t)], [0.14, 2.9, 0.26], CHROME, rotate=[0, -th, 0], round=0.006))
            for y in (0.55, 3.0):
                M.append(c(f"rc{th}{r}{y}", [C[0] + r * math.cos(t), y, C[1] + r * math.sin(t)], [0.2, 0.1, 0.34], CHROME, rotate=[0, -th, 0], round=0.006))
            A.append(c(f"rs{th}{r}", [C[0] + (r + (0.08 if r == R else -0.08)) * math.cos(t), 1.8, C[1] + (r + (0.08 if r == R else -0.08)) * math.sin(t)],
                       [0.03, 2.5, 0.12], SUN, rotate=[0, -th, 0], round=0.003))
    clip = ([0, 1.75, 0], [3, 3.5, 3])
    return {"layers": [lay("Concrete", 0.45, 0, P, clip), lay("Metal", 0.2, 1, M, clip), lay("Accent", 0.4, 0, A, clip)]}


# ---------------------------------------------------------------- saucer-building pier wall
def saucer():
    P, M, A = [], [], []
    bw, tw, ph = 2.6, 4.0, 3.2  # bottom width, top width, pier height
    phi = math.degrees(math.atan((tw - bw) / 2 / ph))
    L = math.hypot((tw - bw) / 2, ph)
    P.append(c("pier", [0, ph / 2, 0], [tw, ph, 1.0], round=0))
    for s in (1, -1):  # splay: cut the sides along the flare line
        nx, ny = ph / L, -((tw - bw) / 2) / L
        mx, my = s * (bw / 2 + (tw - bw) / 4), ph / 2
        P.append(c(f"splay{s}", [mx + s * nx * 0.5, my + ny * 0.5, 0], [1.0, L + 1.4, 1.6], mode="sub", round=0, rotate=[0, 0, -s * phi], paint=WHITE))
    P.append(c("foot", [0, 0.1, 0], [bw + 0.4, 0.2, 1.2], round=0.01))
    P.append(c("foot2", [0, 0.28, 0], [bw + 0.2, 0.16, 1.1]))
    # wide chamfered top slab
    P.append(c("slab", [0, 3.65, 0], [4.0, 0.8, 1.0], round=0))
    for s in (1, -1):
        P.append(c(f"ch{s}", [0, 3.9 + 0.2, s * 0.62], [4.4, 0.35, 0.5], mode="sub", round=0, rotate=[s * 45, 0, 0], paint=WHITE))
        P.append(sub(f"yg{s}", [0, 3.62, s * 0.5], [4.4, 0.16, 0.16], paint=SUN))
        A.append(c(f"y{s}", [0, 3.62, s * 0.455], [4.0, 0.12, 0.08], SUN, round=0.003))
        for sx in (1, -1):
            P.append(c(f"sch{s}{sx}", [sx * 2.2, 3.4, s * 0.0], [0.4, 0.5, 1.4], mode="sub", round=0, rotate=[0, 0, sx * 45 if False else 0], paint=WHITE)) if False else None
        for x in (-1.5, -0.5, 0.5, 1.5):  # fluting down the pier faces
            P.append(sub(f"fl{s}{x}", [x * 0.62, 1.55, s * 0.5], [0.12, 2.9, 0.1]))
        for x in (-0.6, 0.6):  # chrome-framed turquoise bosses
            A.append(cyl(f"bs{s}{x}", [x, 1.0, s * 0.5], 0.2, 0.08, TURQ, rotate=[90, 0, 0]))
            M.append(cyl(f"br{s}{x}", [x, 1.0, s * 0.5], 0.27, 0.05, CHROME, rotate=[90, 0, 0]))
        M.append(c(f"band{s}", [0, 3.18, s * 0.0], [4.1, 0.1, 1.06], CHROME, round=0.004)) if s == 1 else None
    for x in (-0.6, 0.6):  # through-slots, chrome framed
        P.append(sub(f"slot{x}", [x, 2.1, 0], [0.26, 1.2, 2.0]))
        A.append(c(f"win{x}", [x, 2.1, 0], [0.28, 1.1, 0.6], TURQ, round=0.003))
        for s in (1, -1):
            M.append(c(f"fh{s}{x}t", [x, 2.74, s * 0.5], [0.46, 0.08, 0.06], CHROME, round=0.004))
            M.append(c(f"fh{s}{x}b", [x, 1.46, s * 0.5], [0.46, 0.08, 0.06], CHROME, round=0.004))
            for sx in (-1, 1):
                M.append(c(f"fv{s}{x}{sx}", [x + sx * 0.19, 2.1, s * 0.5], [0.07, 1.2, 0.06], CHROME, round=0.004))
    for sx in (1, -1):  # side faces: chrome ribs on the splay and a coral stripe
        for y in (0.9, 1.7, 2.5):
            xx = sx * (bw / 2 + (tw - bw) / 2 * y / ph)
            M.append(c(f"sr{sx}{y}", [xx, y, 0], [0.18, 0.07, 1.04], CHROME, round=0.004, rotate=[0, 0, -sx * phi]))
    P = [s for s in P if s]
    M = [s for s in M if s]
    return {"layers": [lay("Concrete", 0.45, 0, P), lay("Metal", 0.2, 1, M), lay("Accent", 0.4, 0, A)]}


if __name__ == "__main__":
    for name, fn in (("wall_ribbon_glass", ribbon), ("wall_curved_sweep", sweep), ("wall_saucer_base", saucer)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
