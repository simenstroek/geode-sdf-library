"""Sheet 3 rows 1-2: sixteen houses. Front +z, metres, true size. Shared walls, windows, doors, roofs below."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

WHITE, GLASS, DARK, BRASS = "#ece8dd", "#4c6272", "#4a3f36", "#c9a451"


class H:
    """A house being built: shapes collected per layer, moving parts."""
    def __init__(s): s.L, s.parts, s.n = {}, {}, 0
    def put(s, layer, mat, *shapes, **kw):
        s.L.setdefault(layer, (mat, kw, []))[2].extend(shapes)
    def done(s, about, **tags):
        out = [layer(n, m, sh, hollow=not n.startswith(("Glass", "Brass", "Steel")), **kw) for n, (m, kw, sh) in s.L.items()]
        if s.parts: tags["parts"] = s.parts
        return about, out, tags


def turned(n, kids, x=0, y=0, z=0, ry=0, **k):
    if ry: k["rotate"] = [0, ry, 0]
    return grp(n, kids, at=P(x, y, z), **k)


def walls(h, layer, mat, x0, x1, z0, z1, y0, y1, c, t=.25, hollow=True, **kw):
    """Hollow box of walls; windows and doors cut into it later."""
    g = grp(layer, [bx("outer", x0, x1, y0, y1, z0, z1, c)])
    if hollow: g["children"].append(bx("inner", x0+t, x1-t, y0+.15, y1-.12, z0+t, z1-t, c, mode="sub"))
    h.put(layer, mat, g, **kw)
    return dict(g=g, x0=x0, x1=x1, z0=z0, z1=z1, c=c)


def face(W, f, u):
    """Point on a wall's outer face and the turn that makes local +z point out."""
    return {"f": (u, W["z1"], 0), "b": (u, W["z0"], 180), "r": (W["x1"], u, 90), "l": (W["x0"], u, -90)}[f]


def cut(W, f, u, y, w, hh, deep=.6, also=()):
    x, z, ry = face(W, f, u)
    for V in (W, *also):
        V["g"]["children"].append(turned("cut", [bx("hole", -w/2, w/2, 0, hh, -deep, .3, V["c"])], x, y, z, ry, mode="sub"))


def window(h, W, f, u, y, w, hh, bars=(2, 2), tc=WHITE, sill=True, lintel=None, glass=True, also=(), r=.16, deep=.6, t=.09, trim="Wood_trim"):
    """Recessed window: hole, frame, pane, glazing bars, sill and maybe a lintel."""
    cut(W, f, u, y, w, hh, deep, also)
    x, z, ry = face(W, f, u)
    fr = [grp("frame", [bx("rim", -w/2-.02, w/2+.02, -.02, hh+.02, -r-.07, -r+.07, tc), bx("open", -w/2+t, w/2-t, t, hh-t, -r-.3, -r+.3, tc, mode="sub")])]
    fr += [bx("mullion", -w/2+w*i/bars[0]-t*.4, -w/2+w*i/bars[0]+t*.4, t*.5, hh-t*.5, -r-.04, -r+.04, tc) for i in range(1, bars[0])]
    fr += [bx("transom", -w/2+t*.5, w/2-t*.5, hh*j/bars[1]-t*.4, hh*j/bars[1]+t*.4, -r-.045, -r+.045, tc) for j in range(1, bars[1])]
    if sill: fr.append(bx("sill", -w/2-.12, w/2+.12, -.11, .02, -r, .1, tc, round=.1))
    h.put(trim, "lumber", turned("window", fr, x, y, z, ry))
    if lintel: h.put("Stone_trim", "stone", turned("lintel", [bx("lintel", -w/2-.14, w/2+.14, hh, hh+.22, -.1, .06, lintel)], x, y, z, ry))
    if glass: h.put("Glass", "glass", turned("pane", [bx("pane", -w/2+t*.5, w/2-t*.5, t*.5, hh-t*.5, -r-.05, -r-.01, GLASS)], x, y, z, ry))


def door(h, W, f, u, y, w, hh, c, tc=WHITE, name="door", r=.12, also=(), light=False):
    """Door in its own layers, hinged at its left edge: frame, leaf with two sunk panels, knob."""
    cut(W, f, u, y, w, hh, .6, also)
    x, z, ry = face(W, f, u); t = .1
    h.put("Wood_trim", "lumber", turned("case", [grp("case", [bx("rim", -w/2-.06, w/2+.06, 0, hh+.08, -r-.08, .04, tc), bx("open", -w/2+t, w/2-t, -.2, hh-t, -r-.4, .4, tc, mode="sub")])], x, y, z, ry))
    a = w/2-t+.015; top = hh-t+.015
    leaf = [bx("leaf", -a, a, .02, top, -r-.05, -r+.05, c)]
    leaf += [bx("panel", -a+.14, a-.14, p, q, -r+.02, -r+.2, c, mode="sub") for p, q in ((.18, top*.42), (top*.50, top-.16))]
    if light: leaf.append(bx("light", -a*.55, a*.55, top*.66, top-.14, -r-.3, -r+.3, c, mode="sub"))
    h.put(f"Wood_{name}", "lumber", turned("leaf", [grp("leaf", leaf)], x, y, z, ry))
    if light: h.put(f"Glass_{name}", "glass", turned("light", [bx("light", -a*.56, a*.56, top*.65, top-.13, -r-.02, -r+.01, GLASS)], x, y, z, ry))
    h.put(f"Brass_{name}", "brass", turned("knob", [ball("knob", [a-.13, top*.46, -r+.09], .11, BRASS)], x, y, z, ry))
    lx, lz = -a, -r
    piv = [x+lx*cs(ry)+lz*sn(ry), y, z-lx*sn(ry)+lz*cs(ry)]
    h.parts[name] = part([n for n in (f"Wood_{name}", f"Glass_{name}", f"Brass_{name}") if n in h.L], "hinge", piv, [0, 1, 0])


def attic(h, x, y, z, ry, w, hh, tc, glass=True):
    """Small window lying on a gable wall (its face at x, z), sill height y."""
    h.put("Wood_frame", "lumber", turned("attic", [grp("rim", [bx("o", -w/2-.08, w/2+.08, -.08, hh+.08, -.05, .09, tc), bx("i", -w/2, w/2, 0, hh, -.3, .3, tc, mode="sub")]),
                                                  bx("bar", -.045, .045, -.02, hh+.02, -.03, .06, tc), bx("sill", -w/2-.14, w/2+.14, -.14, -.05, -.05, .14, tc)], x, y, z, ry))
    h.put("Glass", "glass", turned("pane", [bx("pane", -w/2-.02, w/2+.02, -.02, hh+.02, -.04, .025, GLASS if glass else "#2c2925")], x, y, z, ry))


def quad(n, pts, l0, l1, c, **k):
    """Convex plate given in either winding."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    g = poly(n, pts if area > 0 else pts[::-1], l0, l1, c, **k)
    for q in g["children"][1:]: q["size"][2] = max(q["size"][2], round(l1-l0+1, 3))  # poly's edge cutters are too short for long roofs
    return g


def gable(h, x, z, L, D, e, Hh, axis, roof, wall=None, ov=.45, vo=.35, tv=.16, n=5, mat="stone", rl="Stone_roof", barge=WHITE, cuts=()):
    """Gable roof with visible courses, ridge cap and bargeboards; wall=(layer, mat, colour) closes the two gable ends.
    L along the ridge, D half depth of the walls, e eave height, Hh rise."""
    ry = 90 if axis == "x" else 0; s = Hh/D; U = D+ov; a, b = roof
    line = lambda u: Hh-u*s
    kids = []
    for side in (1, -1):
        for k in range(n):
            u0, u1 = U*k/n, U*(k+1)/n
            kids.append(quad("course", [(side*u0, line(u0)), (side*u1, line(u1)), (side*u1, line(u1)+tv+.07), (side*u0, line(u0)+tv)], -L/2-vo, L/2+vo, (a, b)[k % 2]))
    kids.append(rod("ridge", (0, Hh+tv, -L/2-vo-.03), (0, Hh+tv, L/2+vo+.03), .12, b))
    h.put(rl, mat, turned("roof", kids, x, e, z, ry))
    if barge:
        h.put("Wood_trim", "lumber", turned("barge", [quad("board", [(sd*0, Hh-.1), (sd*U, line(U)-.1), (sd*U, line(U)+tv*.7), (0, Hh+tv*.7)], w-.05, w+.05, barge)
                                                      for sd in (1, -1) for w in (-L/2-vo, L/2+vo)], x, e, z, ry))
    if wall:
        g = grp("gable", [quad("tri", [(-D, -.03), (D, -.03), (0, Hh+.02)], -L/2, L/2, wall[2])])
        h.put(wall[0], wall[1], turned("gable", [g], x, e, z, ry))
        return g


def hip(h, x, z, A, B, e, Hh, roof, n=4, mat="stone", rl="Stone_roof", ov=.45):
    """Four-slope roof in stepped courses over half sizes A (x) >= B (z)."""
    s = Hh/B; A += ov; B += ov; Hh = B*s; e -= ov*s
    for k in range(n):
        y0, y1 = Hh*k/n, Hh*(k+1)/n
        a0, b0 = A-y0/s+.08, B-y0/s+.08
        a1, b1 = max(A-y1/s, .03), max(B-y1/s, .03)
        h.put(rl, mat, grp("tier", [turned("across_z", [quad("t", [(-b0, y0), (b0, y0), (b1, y1), (-b1, y1)], -a0, a0, roof[k % 2])], ry=90),
                                    grp("across_x", [quad("t", [(-a0, y0), (a0, y0), (a1, y1), (-a1, y1)], -b0, b0, roof[k % 2])], mode="intersect")], at=P(x, e+.05, z)))


def chimney(h, x, z, y0, y1, c, w=.6, d=.6, layer="Brick_chimney", mat="brick"):
    h.put(layer, mat, bx("stack", x-w/2, x+w/2, y0, y1, z-d/2, z+d/2, c))
    h.put("Stone_trim", "stone", bx("cap", x-w/2-.08, x+w/2+.08, y1-.02, y1+.14, z-d/2-.08, z+d/2+.08, "#b9b0a2"))
    if mat == "brick": h.put("Terracotta", "terracotta", cyl("pot", [x, y1+.3, z], .13, .36, "#b4643e"))


def steps(h, layer, mat, cx, z, w, top, n, c, run=.3, sgn=1):
    """Solid flight up to height top against the plane z, coming out towards +z."""
    for k in range(n):
        h.put(layer, mat, bx("step", cx-w/2-k*.005, cx+w/2+k*.005, 0, top*(n-k)/n, z+run*k-.02, z+run*(k+1), c))


def rail(h, p0, p1, y, c, every=.4, hh=.95, r=.05, layer="Wood_rail"):
    """Posts, hand rail and balusters between two ground points (x, z)."""
    l = math.dist(p0, p1); n = max(2, round(l/every))
    at = lambda t, yy: (p0[0]+(p1[0]-p0[0])*t, yy, p0[1]+(p1[1]-p0[1])*t)
    h.put(layer, "lumber", rod("hand", at(0, y+hh), at(1, y+hh), r*1.4, c), rod("foot", at(0, y+.14), at(1, y+.14), r, c),
          *[rod("bal", at(i/n, y), at(i/n, y+hh), r*(1.7 if i in (0, n) else 1), c) for i in range(n+1)])


# ---------------- houses ----------------

@piece("brick_house")
def brick_house():
    # georgian brick house 12 x 7.5 m, ridge 9.5 m
    B, ST, SL = "#b8604a", "#bdb6aa", ("#6f757c", "#7b8188")
    h = H()
    W = walls(h, "Brick", "brick", -6, 6, -3.5, 3.5, .45, 6.1, B)
    P_ = walls(h, "Stone_base", "stone", -6.08, 6.08, -3.58, 3.58, 0, .5, ST)
    g = gable(h, 0, 0, 12, 3.5, 6.1, 2.9, "x", SL, ("Brick", "brick", B), vo=.2)
    for x in (-5.55, 5.55): chimney(h, x, 0, 8.2, 10.1, B, .7, 1.0)
    for y in (1.3, 3.95):
        for x in (-4.6, -2.45, 2.45, 4.6, *((0,) if y > 2 else ())):
            window(h, W, "f", x, y, 1.0, 1.5, (2, 3), lintel="#d5cdbd")
        for x in (-4, -1.35, 1.35, 4): window(h, W, "b", x, y, 1.0, 1.5, (2, 3), lintel="#d5cdbd")
        for z in (-1.7, 1.7):
            for f in "lr": window(h, W, f, z, y, .9, 1.5, (2, 3), lintel="#d5cdbd")
    for f, x in (("l", -6), ("r", 6)):
        h.put("Wood_trim", "lumber", bx("attic", x-.05, x+.05, 6.7, 7.7, -.45, .45, WHITE))
        h.put("Glass", "glass", bx("attic", x-.07, x+.07, 6.8, 7.6, -.35, .35, GLASS))
        h.put("Wood_trim", "lumber", bx("bar", x-.09, x+.09, 6.75, 7.65, -.04, .04, WHITE))
    door(h, W, "f", 0, .5, 1.3, 2.4, "#6d2f27", also=(P_,))
    for x in (-1.0, 1.0):
        h.put("Wood_trim", "lumber", cyl("column", [x, 1.75, 4.2], .13, 2.5, WHITE), bx("base", x-.19, x+.19, .48, .66, 4.01, 4.39, WHITE))
    h.put("Wood_trim", "lumber", bx("entablature", -1.25, 1.25, 2.98, 3.25, 3.45, 4.42, WHITE),
          quad("pediment", [(-1.35, 3.24), (1.35, 3.24), (0, 3.85)], 3.45, 4.42, WHITE))
    h.put("Stone_roof", "stone", quad("hood_l", [(-1.45, 3.22), (0, 3.87), (0, 4.0), (-1.45, 3.35)], 3.45, 4.5, SL[0]), quad("hood_r", [(1.45, 3.22), (0, 3.87), (0, 4.0), (1.45, 3.35)], 3.45, 4.5, SL[0]))
    steps(h, "Stone_base", "stone", 0, 3.55, 2.5, .5, 3, ST, run=.35)
    return h.done("Brick house 12 m: two storeys of sash windows, pedimented porch, slate gable roof, end chimneys")


@piece("log_cabin")
def log_cabin():
    # 9 x 6.5 m log cabin, ridge 6 m
    L1, L2, ST, SH = "#b3804f", "#a26f43", "#98938a", ("#8a6a4c", "#765a40")
    h = H()
    W = walls(h, "Log", "log", -4.2, 4.2, -2.95, 2.95, .65, 3.6, "#6e4a2c", t=.28)
    g = W["g"]["children"]
    logs = []
    for z in (-2.98, 2.98): logs.append(grp("course", [rod("log", (-4.6, .8, z), (4.6, .8, z), .165, L1, round_=.15)], at=[0, 1.35, 0], repeat=lin(1, 10, 1, 0, .3, 0)))
    for x in (-4.23, 4.23): logs.append(grp("course", [rod("log", (x, .95, -3.35), (x, .95, 3.35), .165, L2, round_=.15)], at=[0, 1.2, 0], repeat=lin(1, 9, 1, 0, .3, 0)))
    g.insert(1, grp("logs", logs))
    Wf = dict(W, z0=-3.13, z1=3.13, x0=-4.38, x1=4.38)
    base = walls(h, "Stone_base", "stone", -4.45, 4.45, -3.22, 3.22, 0, .7, ST)
    for k, y in enumerate((.19, .52)):
        for i in range(13):
            x = -4.15+.69*i+(.2 if k else 0); c = ("#b3ab9c", "#8d877c", "#a39a8a")[(i+2*k) % 3]
            for z in (-3.2, 3.2): h.put("Stone_base", "stone", box("stone", [min(x, 4.2), y, z], [.62, .3, .18], c, round=.6))
        for i in range(9):
            z = -2.8+.69*i+(.15 if k else 0); c = ("#b3ab9c", "#8d877c", "#a39a8a")[(i+k) % 3]
            for x in (-4.43, 4.43): h.put("Stone_base", "stone", box("stone", [x, y, min(z, 2.9)], [.18, .3, .62], c, round=.6))
    for x in (-2.5, -1.1): window(h, Wf, "f", x, 1.55, .9, 1.2, tc="#5a3d27", r=.1, trim="Wood_frame", deep=.7)
    window(h, Wf, "f", 2.9, 1.55, 1.0, 1.2, tc="#5a3d27", r=.1, trim="Wood_frame", deep=.7)
    for z in (-1.3, 1.3):
        window(h, Wf, "l", z, 1.55, .9, 1.2, tc="#5a3d27", r=.1, trim="Wood_frame", deep=.7)
    window(h, Wf, "r", 0, 1.55, 1.0, 1.2, tc="#5a3d27", r=.1, trim="Wood_frame", deep=.7)
    window(h, Wf, "b", 1.5, 1.55, 1.0, 1.2, tc="#5a3d27", r=.1, trim="Wood_frame", deep=.7)
    door(h, Wf, "f", .9, .7, 1.2, 2.25, "#7a4a28", tc="#5a3d27", r=.1, also=(base,))
    gg = gable(h, 0, 0, 8.6, 3.1, 3.55, 2.6, "x", SH, ("Wood", "lumber", "#8d613b"), ov=.55, vo=.4, rl="Wood_roof", mat="lumber", barge="#5a3d27", n=7)
    for x in (-4.31, 4.31):
        h.put("Wood_frame", "lumber", *[bx("batten", x-.04, x+.04, 3.55, 3.6+2.5*(1-abs(z)/3.1), z-.06, z+.06, "#6e4a2c") for z in (-2, -1.3, 1.3, 2)])
        h.put("Wood_frame", "lumber", bx("gwin", x-.06, x+.06, 4.05, 5.0, -.45, .45, "#5a3d27"))
        h.put("Glass", "glass", bx("gpane", x-.08, x+.08, 4.14, 4.91, -.36, .36, GLASS))
        h.put("Wood_frame", "lumber", bx("gbar", x-.1, x+.1, 4.1, 4.95, -.045, .045, "#5a3d27"))
    chimney(h, 3.4, -.6, 3.6, 6.9, ST, 1.0, 1.0, "Stone_chimney", "stone")
    for i in range(5): h.put("Stone_chimney", "stone", bx("course", 2.86, 3.94, 4.9+.4*i, 4.96+.4*i, -1.14, -.06, "#827c72"))
    steps(h, "Wood", "lumber", .9, 3.2, 1.7, .7, 3, "#a07248", run=.32)
    return h.done("Log cabin 9 m: round logs with crossing ends on a fieldstone base, shingle roof, stone chimney")


@piece("cottage")
def cottage():
    # thatched half-timbered cottage 9 x 6 m, ridge 7.2 m
    PL, BM, TH, BR = "#ecdfb9", "#5d4330", "#b79a63", "#a65a42"
    h = H()
    W = walls(h, "Plaster", "plaster", -4.4, 4.4, -2.8, 2.8, .4, 3.4, PL)
    base = walls(h, "Brick", "brick", -4.47, 4.47, -2.87, 2.87, 0, .45, "#8d6352")
    D, Hh = 2.8, 3.3
    g = gable(h, 0, 0, 8.8, D, 3.4, Hh, "x", (TH, TH), ("Plaster", "plaster", PL), barge=None, rl="Straw_unused", mat="straw")
    del h.L["Straw_unused"]
    pit = math.degrees(math.atan(Hh/D)); th = []
    for s in (1, -1):
        u = 1.6; mid = (s*u, 3.4+Hh-u*Hh/D+.3)
        th.append(box("slope", P(0, mid[1], mid[0]), P(9.6, .6, 4.75), TH, rotate=[round(s*pit, 3), 0, 0], round=.5))
        for k, uu in enumerate((1.0, 2.15, 3.15)):
            th.append(box("lip", P(0, 3.4+Hh-uu*Hh/D+.62, s*uu), P(9.62-k*.01, .13, .5), "#c5aa72", rotate=[round(s*pit, 3), 0, 0], round=.9, blend=.04))
    th.append(rod("ridge", (-4.75, 3.4+Hh+.55, 0), (4.75, 3.4+Hh+.55, 0), .34, "#a2854f", round_=1, blend=.15))
    for x in (-1.9, 1.9): th.append(ball("eyebrow", [x, 4.3, 2.4], [2.7, .8, 1.8], TH, blend=.5))
    for x in (-1.9, 1.9): th.append(bx("view", x-.75, x+.75, 1.9, 4.2, 2.05, 4.4, TH, mode="sub"))
    h.put("Straw", "straw", grp("thatch", th))
    for x in (-1.9, 1.9):
        V = walls(h, "Plaster", "plaster", x-.75, x+.75, 1.0, 2.86, 3.0, 4.2, PL, hollow=False)
        window(h, V, "f", x, 3.05, .95, 1.0, (2, 2), tc=BM, r=.1, deep=.35, trim="Wood_frame")
        for xx in (x-.72, x+.72): h.put("Wood", "lumber", bx("post", xx-.06, xx+.06, 2.9, 4.1, 2.8, 2.9, BM))
    for f, us in (("f", (-4.32, -3.2, -.85, .1, 2.7, 4.32)), ("b", (-4.32, -2.6, -.9, .9, 2.6, 4.32))):
        x, z, ry = face(W, f, 0); k = 1 if f == "f" else -1
        h.put("Wood", "lumber", *[bx("post", u-.08, u+.08, .42, 3.4, z-.05*k-.07, z-.05*k+.07, BM) for u in us],
              *[bx("beam", -4.42, 4.42, y-.08, y+.08, z-.06, z+.06, BM) for y in (.52, 1.0 if f == "b" else 2.45, 3.3)])
    for x in (-4.4, 4.4):
        h.put("Wood", "lumber", *[bx("post", x-.06, x+.06, .42, 3.4, z-.09, z+.09, BM) for z in (-2.7, -1.0, 1.0, 2.7)],
              *[bx("beam", x-.065, x+.065, y-.08, y+.08, -2.82, 2.82, BM) for y in (.52, 2.45, 3.4)],
              bx("king", x-.06, x+.06, 3.4, 6.1, -.08, .08, BM), bx("collar", x-.065, x+.065, 4.9, 5.05, -1.4, 1.4, BM),
              *[rod("brace", (x, .55, s*2.65), (x, 2.4, s*1.1), .07, BM) for s in (1, -1)], *[rod("strut", (x, 3.45, s*2.0), (x, 4.9, s*.2), .07, BM) for s in (1, -1)])
    for x in (-3.75, 3.5): h.put("Wood", "lumber", rod("brace", (x-.5, .55, 2.82), (x+.5, 2.4, 2.82), .07, BM))
    for u in (-2.05, 1.6 if False else 3.45): window(h, W, "f", u, 1.05, 1.2, 1.15, (3, 2), tc=BM, r=.12, trim="Wood_frame")
    for u in (-1.75, 1.75): window(h, W, "b", u, 1.2, 1.1, 1.1, (3, 2), tc=BM, r=.12, trim="Wood_frame")
    for f in "lr":
        for z in (0,): window(h, W, f, z, 1.1, 1.2, 1.1, (3, 2), tc=BM, r=.12, trim="Wood_frame")
    for x, ry in ((-4.45, -90), (4.45, 90)): attic(h, x, 3.85, 0, ry, .8, .8, BM)
    door(h, W, "f", 1.4, .4, 1.15, 2.05, "#77502f", tc=BM, also=(base,))
    h.put("Straw", "straw", box("hood", [1.4, 2.72, 3.1], [1.9, .34, 1.0], TH, rotate=[28, 0, 0], round=.8))
    for x in (-4.0, 4.0): chimney(h, x, 0, 5.5, 8.0, BR, .65, .65)
    h.put("Stone_base", "stone", bx("step", .65, 2.15, 0, .2, 2.82, 3.4, "#a79c8b"), bx("step2", .75, 2.05, 0, .4, 2.82, 3.1, "#a79c8b"))
    return h.done("Thatched cottage 9 m: cream plaster, dark timber frame, two eyebrow dormers, two brick chimneys")


@piece("farmhouse")
def farmhouse():
    # white farmhouse 11 x 9 m with porch, ridge 8.6 m
    WW, MT, ST = "#ebe7da", ("#9aa3a8", "#a7b0b4"), "#9b9388"
    h = H()
    base = walls(h, "Stone_base", "stone", -3.57, 4.57, -3.07, 1.57, 0, .65, ST)
    W = walls(h, "Wood_siding", "lumber", -3.5, 4.5, -3, 1.5, .6, 5.8, WW)
    F = walls(h, "Wood_siding", "lumber", -3.5, .6, -1, 2.8, .6, 5.8, WW)
    base2 = walls(h, "Stone_base", "stone", -3.57, .67, 1.45, 2.87, 0, .65, ST)
    gable(h, .5, -.75, 8, 2.25, 5.8, 2.2, "x", MT, ("Wood_siding", "lumber", WW), rl="Steel_roof", mat="steel", vo=.3, n=1)
    gable(h, -1.45, 1.175, 3.25, 2.05, 5.8, 2.05, "z", MT, ("Wood_siding", "lumber", WW), rl="Steel_roof", mat="steel", vo=.3, ov=.4, n=1)
    for x in (-3.0, -2.45, -1.9, -1.0, -.45, .1):
        u = abs(x+1.45)
        h.put("Steel_roof", "steel", rod("seam", (x, 5.8+2.05*(1-u/2.05)+.24, -.6), (x, 5.8+2.05*(1-u/2.05)+.24, 3.1), .05, "#868f94"))
    chimney(h, 2.6, -.75, 6.9, 9.0, "#9d5442")
    for x in (-2.55, -.35): window(h, F, "f", x, 3.8, .9, 1.35, lintel=None)
    for x in (1.7, 3.4): window(h, W, "f", x, 3.8, .85, 1.3)
    for x in (-2.55, -.6): window(h, F, "f", x, 1.3, .95, 1.5)
    window(h, W, "f", 3.2, 1.3, 1.3, 1.5, (2, 2))
    for y in (1.3, 3.8):
        for z in (-1.7, .2): window(h, W, "r", z, y, 1.0, 1.4)
        window(h, W, "l", -2.0, y, .9, 1.35); window(h, F, "l", 1.2, y, .9, 1.35)
        for x in (-2.2, .5, 3.0): window(h, W, "b", x, y, .9, 1.35)
    attic(h, -1.45, 6.25, 2.8, 0, .7, .75, WHITE)
    attic(h, 4.5, 6.2, -.75, 90, .7, .7, WHITE)
    door(h, W, "f", 1.6, .65, 1.15, 2.35, "#8a9a92", also=(base,), light=True)
    DK, PT = "#b7a58a", WHITE
    for a in ((-5.2, -3.5, -2.0, 4.9), (-3.5, 4.6, 2.8, 4.9), (.6, 4.6, 1.5, 2.85)):
        h.put("Wood_deck", "lumber", bx("deck", a[0], a[1], .5, .7, a[2], a[3], DK))
    for x, z in ((-5.0, -1.8), (-5.0, 1.0), (-5.0, 4.7), (-3.0, 4.7), (-.9, 4.7), (1.2, 4.7), (3.2, 4.7), (4.45, 4.7)):
        h.put("Wood_trim", "lumber", bx("post", x-.08, x+.08, .68, 3.1, z-.08, z+.08, PT))
        h.put("Stone_base", "stone", bx("pier", x-.14, x+.14, 0, .52, z-.14, z+.14, ST))
    for p, q in (((-5.0, -1.8), (-5.0, 4.7)), ((-5.0, 4.7), (-.9, 4.7)), ((1.2, 4.7), (4.45, 4.7)), ((4.45, 4.7), (4.45, 1.6))):
        rail(h, p, q, .7, PT, every=.33, hh=.85, r=.045, layer="Wood_trim")
    h.put("Steel_roof", "steel", turned("porch_f", [quad("s", [(0, .65), (2.75, 0), (2.75, .13), (0, .78)], -4.2, 4.85, MT[0])], -.0, 2.98, 2.45, -90) if False else
          quad("front", [(0, .0), (1, 0), (1, .1), (0, .1)], 0, 0.01, MT[0]) if False else
          turned("front", [quad("s", [(0, 3.75), (-2.65, 3.02), (-2.65, 3.15), (0, 3.9)], -4.85, 4.75, MT[0])], 0, 0, 2.45, 90))
    h.put("Steel_roof", "steel", quad("left", [(-3.4, 3.74), (-5.35, 3.03), (-5.35, 3.16), (-3.4, 3.89)], -2.15, 5.1, MT[1]))
    steps(h, "Wood_deck", "lumber", .15, 4.9, 1.7, .7, 4, DK, run=.3)
    for x in (-.75, 1.05): rail(h, (x, 4.95), (x, 5.95), .25, PT, every=.5, hh=.7, r=.045, layer="Wood_trim")
    return h.done("Farmhouse 10 m: white boards, front gable, wrap porch with railing, standing-seam metal roof, brick chimney")


@piece("ranch_house")
def ranch_house():
    # one-storey ranch house 18 x 9 m, ridge 4.6 m
    WW, BR, RF = "#ded3bd", "#a5715a", ("#8d7a68", "#9a8775")
    h = H()
    W = walls(h, "Plaster", "plaster", -9, 9, -3.5, 2.0, .2, 2.9, WW)
    Lw = walls(h, "Plaster", "plaster", -9, -3.4, -1, 4.0, .2, 2.9, WW)
    Rw = walls(h, "Plaster", "plaster", 3.6, 8.2, -1, 3.2, .2, 2.9, WW)
    base = walls(h, "Brick", "brick", -9.06, 9.06, -3.56, 2.06, 0, .9, BR)
    b2 = walls(h, "Brick", "brick", -9.06, -3.34, 1.9, 4.06, 0, .9, BR)
    b3 = walls(h, "Brick", "brick", 3.54, 8.26, 1.9, 3.26, 0, .9, BR)
    gable(h, 0, -.75, 18, 2.75, 2.9, 1.55, "x", RF, ("Plaster", "plaster", WW), vo=.4, n=4)
    gable(h, -6.2, 1.625, 4.75, 2.8, 2.9, 1.3, "z", RF, ("Plaster", "plaster", WW), vo=.4, n=4, ov=.4)
    gable(h, 5.9, 1.225, 3.95, 2.3, 2.9, 1.1, "z", RF, ("Plaster", "plaster", WW), vo=.4, n=4, ov=.4)
    chimney(h, 4.2, -1.2, 3.6, 5.3, BR, .9, .7)
    for x in (-7.4, -5.0): window(h, Lw, "f", x, 1.15, 1.45, 1.25, (2, 2), also=())
    window(h, Rw, "f", 5.9, 1.05, 2.0, 1.35, (3, 2), also=())
    for x in (-2.0, 2.4): window(h, W, "f", x, 1.05, 1.1, 1.35, (2, 2), also=(base,))
    for x in (-6.5, -3, .5, 4, 7): window(h, W, "b", x, 1.2, 1.4, 1.2, (2, 1))
    for z in (-1.6, 1.8): window(h, Lw if z > 0 else W, "l", z, 1.2, 1.2, 1.2)
    window(h, W, "r", -1.8, 1.2, 1.2, 1.2); window(h, W, "r", .6, 1.2, 1.2, 1.2)
    door(h, W, "f", .2, .2, 1.2, 2.3, "#6f4b34", also=(base,), light=True)
    h.put("Concrete", "concrete", bx("porch", -3.4, 3.6, 0, .22, 1.9, 3.6, "#b9b2a4"), bx("step", -.8, 1.2, 0, .1, 3.55, 4.1, "#b9b2a4"))
    h.put("Stone_roof", "stone", turned("porch_roof", [quad("s", [(0, 3.2), (-2.0, 2.68), (-2.0, 2.86), (0, 3.38)], -3.5, 3.7, RF[0])], 0, 0, 1.9, 90))
    for x in (-3.0, -1.0, 1.4, 3.3): h.put("Wood_trim", "lumber", bx("post", x-.09, x+.09, .2, 2.8, 3.36, 3.54, WHITE))
    return h.done("Ranch house 18 m: long single storey, two front gables, covered entry porch, brick base and chimney")


@piece("beach_house")
def beach_house():
    # blue house on stilts, deck 11 x 9 m, ridge 10 m
    BL, WD, MT, TR = "#a5c8d6", "#b59a76", ("#8f999e", "#9ca6ab"), WHITE
    h = H()
    for x in (-5.3, -2.65, 0, 2.65, 5.3):
        for z in (-3.5, 0, 3.8):
            h.put("Wood_stilt", "lumber", cyl("pile", [x, 1.3, z], .13, 2.6, "#8b6e4f"))
    for x in (-5.3, -2.65, 2.65):
        h.put("Wood_stilt", "lumber", rod("x1", (x, .5, 3.8), (x+2.65, 2.5, 3.8), .07, "#8b6e4f"), rod("x2", (x, .5, -3.5), (x+2.65, 2.5, -3.5), .07, "#8b6e4f"))
    h.put("Wood_deck", "lumber", bx("deck", -5.6, 5.6, 2.55, 2.85, -3.8, 4.1, WD))
    W = walls(h, "Wood_siding", "lumber", -3.4, 3.4, -3.2, 1.8, 2.83, 5.6, BL)
    U = walls(h, "Wood_siding", "lumber", -3.4, 2.4, -3.2, 1.0, 5.55, 8.2, BL)
    h.put("Wood_trim", "lumber", *[bx("corner", x-.08, x+.08, y0, y1, z-.08, z+.08, TR) for V, y0, y1 in ((W, 2.83, 5.6), (U, 5.55, 8.2)) for x in (V["x0"], V["x1"]) for z in (V["z0"], V["z1"])],
          *[bx("band", -3.46, 3.46, y-.08, y+.08, -3.26, 1.06 if y > 6 else 1.86, TR) for y in (5.58,)])
    h.put("Wood_deck", "lumber", bx("balcony", -5.0, 2.6, 5.45, 5.66, .8, 3.3, WD))
    for x in (-4.85, -2.6, -.2, 2.45): h.put("Wood_trim", "lumber", bx("post", x-.08, x+.08, 2.8, 5.5, 3.1, 3.26, TR))
    rail(h, (-5.0, 3.22), (2.6, 3.22), 5.66, WD, every=.36, r=.045); rail(h, (-5.0, 3.22), (-5.0, .9), 5.66, WD, every=.36, r=.045)
    rail(h, (2.55, 3.22), (2.55, .95), 5.66, WD, every=.36, r=.045)
    for p, q in (((-5.45, 3.95), (-4.4, 3.95)), ((-2.7, 3.95), (5.45, 3.95)), ((5.45, 3.95), (5.45, -3.65)), ((5.45, -3.65), (-5.45, -3.65)), ((-5.45, -3.65), (-5.45, 3.95))):
        rail(h, p, q, 2.85, WD, every=.38, r=.05)
    gable(h, -.5, -1.1, 4.2, 2.9, 8.2, 1.55, "z", MT, ("Wood_siding", "lumber", BL), rl="Steel_roof", mat="steel", vo=.35, ov=.4, n=2)
    h.put("Steel_roof", "steel", quad("annex", [(2.3, 6.55), (4.05, 5.95), (4.05, 6.1), (2.3, 6.7)], -3.4, 2.1, MT[0]))
    for x in (-2.0, .7): window(h, U, "f", x, 6.0, 1.5, 1.6, (2, 1))
    for x in (-1.9, .6): window(h, W, "f", x, 3.3, 1.5, 1.7, (2, 1))
    door(h, W, "f", 2.5, 2.85, 1.1, 2.3, "#e8e4d8", light=True)
    for f in "lr":
        for z in (-1.9, .2):
            window(h, U, f, z, 6.3, 1.0, 1.2); window(h, W, f, z, 3.6, 1.0, 1.3)
    for x in (-1.9, 1.0): window(h, U, "b", x, 6.3, 1.1, 1.2); window(h, W, "b", x, 3.6, 1.1, 1.3)
    # stair: down from the front left of the deck towards +z
    n = 11
    for k in range(n):
        y = 2.85*(n-k)/(n+1); z = 4.1+.27*k
        h.put("Wood_stair", "lumber", bx("tread", -4.4, -2.7, y-.09, y+.02, z, z+.34, WD))
    for x in (-4.45, -2.65):
        h.put("Wood_stair", "lumber", rod("string", (x, 2.72, 4.05), (x, .05, 7.15), .11, "#9a7f5e"), rod("hand", (x, 3.8, 4.0), (x, 1.05, 7.15), .07, WD),
              *[rod("post", (x, 2.85-2.67*t, 4.05+3.05*t), (x, 3.8-2.75*t, 4.0+3.15*t), .06, WD) for t in (0, .25, .5, .75, 1)])
    return h.done("Beach house on stilts 11 m: blue boards, deck and balcony with railings, outside stair, metal roof")


def cornice(h, x0, x1, y, z, c, n):
    h.put("Wood_cornice", "lumber", bx("fascia", x0, x1, y-.55, y, z-.1, z+.12, c), bx("crown", x0-.0, x1+.0, y, y+.2, z-.1, z+.36, c),
          grp("bracket", [bx("b", -.09, .09, -.42, .02, .08, .3, c)], at=P((x0+x1)/2, y, z), repeat=lin(n, 1, 1, (x1-x0-.4)/(n-1), 0, 0)))


def stoop(h, cx, z, w, top, n, c, run=.28):
    steps(h, "Stone_base", "stone", cx, z, w, top, n, c, run)
    for x in (cx-w/2-.06, cx+w/2+.06):
        h.put("Steel", "steel", rod("hand", (x, top+.95, z+.1), (x, top/n+.95, z+run*n-.1), .055, "#3b3c40"),
              rod("post", (x, top, z+.1), (x, top+.95, z+.1), .06, "#3b3c40"), rod("post", (x, top/n, z+run*n-.1), (x, top/n+.95, z+run*n-.1), .07, "#3b3c40"),
              rod("post", (x, top*.45, z+run*n/2), (x, top*.55+.95, z+run*n/2), .045, "#3b3c40"), finish="painted")


@piece("townhouse")
def townhouse():
    # narrow four-storey townhouse 6 x 9 m, 14 m high
    SN, ST, DK = "#c4ab8b", "#9d8f7c", "#43444b"
    h = H()
    base = walls(h, "Stone_base", "stone", -3.05, 3.05, -4.55, 4.55, 0, 1.6, ST)
    W = walls(h, "Brick", "brick", -3, 3, -4.5, 4.5, 1.55, 13.2, SN)
    h.put("Stone_trim", "stone", bx("belt", -3.1, 3.1, 1.55, 1.8, -4.6, 4.6, "#d6c8ad") if False else bx("belt", -3.1, 3.1, 1.55, 1.75, 4.4, 4.6, "#d6c8ad"))
    for y in (7.3, 10.3):
        for x in (-1.95, 0, 1.95): window(h, W, "f", x, y, 1.0, 1.9, (1, 2), tc="#5b4b3e", lintel="#d6c8ad")
    for y in (2.4, 5.0, 7.9, 10.6):
        for x in (-1.4, 1.4): window(h, W, "b", x, y, 1.0, 1.6, (1, 2), tc="#5b4b3e")
    window(h, W, "f", -1.75, 4.9, 1.2, 1.8, (1, 2), tc="#5b4b3e", lintel="#d6c8ad")
    BAY = walls(h, "Stone_bay", "stone", -.2, 2.7, 4.3, 5.5, 0, 6.9, "#d0bea0")
    for y in (2.2, 4.8):
        window(h, BAY, "f", 1.25, y, 1.3, 1.7, (2, 2), tc="#5b4b3e", deep=.35)
        for f in "lr": window(h, BAY, f, 4.98, y, .6, 1.7, (1, 2), tc="#5b4b3e", deep=.35)
    for y in (1.6, 4.3, 6.75):
        h.put("Stone_trim", "stone", bx("bay_band", -.34, 2.84, y, y+.24, 4.45, 5.66, "#d6c8ad"))
    window(h, BAY, "f", 1.25, .35, 1.2, .8, (2, 1), tc="#5b4b3e", deep=.35)
    door(h, W, "f", -1.75, 1.6, 1.35, 2.8, "#4b3326", tc="#6b5040", light=True)
    h.put("Stone_trim", "stone", bx("hood", -2.6, -.9, 4.4, 4.65, 4.45, 4.95, "#d6c8ad"), *[bx("console", x-.09, x+.09, 4.0, 4.42, 4.45, 4.75, "#d6c8ad") for x in (-2.5, -1.0)])
    stoop(h, -1.75, 4.55, 1.45, 1.6, 8, "#b3a48c")
    cornice(h, -3.1, 3.1, 13.5, 4.45, DK, 7)
    h.put("Brick", "brick", grp("parapet", [bx("p", -3, 3, 13.15, 13.55, -4.5, 4.4, SN), bx("well", -2.7, 2.7, 13.3, 14, -4.2, 4.1, SN, mode="sub")]))
    chimney(h, 2.55, 2.0, 13.2, 14.3, SN, .7, 1.2)
    return h.done("Townhouse 6 m wide, 14 m high: stoop to a tall door, two-storey bay, lintelled windows, dark cornice")


@piece("row_houses")
def row_houses():
    # three attached brick row houses, 15 x 8 m, 10 m high
    h = H()
    for k, (B, DR, SP, tc) in enumerate((("#b06c4e", "#4a3a30", "#a4503c", "#d8d0c0"), ("#9c4a3a", "#4a5960", "#cfc8ba", WHITE), ("#a9553f", "#3f4f45", "#d5cec0", WHITE))):
        x = -5+5*k
        base = walls(h, "Stone_base", "stone", x-2.5, x+2.5, -4.05+k*.002, 4.08, 0, 1.45, "#a2978a")
        W = walls(h, f"Brick_{k+1}", "brick", x-2.49, x+2.49, -4, 4, 1.4, 8.8+(.15 if k == 0 else 0), B)
        h.put("Stone_roof", "stone", bx("flat", x-2.42, x+2.42, 8.7, 8.95+(.15 if k == 0 else 0), -3.9, 3.9, ("#5d5a57", "#55524f", "#63605c")[k]))
        for y in (2.3, 5.55):
            for u in (-1.5, 0, 1.5) if y > 3 else (0, 1.5):
                window(h, W, "f", x+u, y, .9, 1.85, (1, 2), tc=tc, lintel="#d9cfba")
        for y in (2.3, 5.55):
            for u in (-1.1, 1.1): window(h, W, "b", x+u, y, .9, 1.7, (1, 2), tc=tc)
        for u in (.0, 1.5): window(h, base, "f", x+u, .4, .9, .7, (2, 1), tc=tc, sill=False)
        door(h, W, "f", x-1.45, 1.45, 1.25, 2.75, DR, tc=tc, name=f"door_{k+1}", light=True, also=(base,))
        stoop(h, x-1.45, 4.06, 1.25, 1.45, 6, SP, run=.3)
        cornice(h, x-2.48, x+2.48, 9.05+(.15 if k == 0 else 0), 3.95, "#cbbda6" if k == 0 else "#3f3d42", 7)
        h.put(f"Brick_{k+1}", "brick", bx("pier", x+2.2, x+2.5, 8.6, 9.5, 3.5, 4.1, B))
        chimney(h, x-1.9, .5, 8.7, 10.0, B, .55, 1.0)
    chimney(h, 7.0, .5, 8.7, 10.0, "#a9553f", .55, 1.0)
    for x in (-7.5, 7.5):
        V = dict(g=h.L["Brick_1" if x < 0 else "Brick_3"][2][0], x0=x, x1=x, z0=-4, z1=4, c="#a9553f")
        for y in (2.3, 5.55): window(h, V, "l" if x < 0 else "r", 0, y, .9, 1.7, (1, 2))
    return h.done("Three row houses 15 m: brick fronts in three reds, stoops with rails, bracketed cornices, chimneys")


def wheels(h, xs, z, r, w):
    for i, x in enumerate(xs):
        nm = f"wheel_{i+1}"
        for s in (1, -1):
            h.put(f"Rubber_{nm}", "rubber", grp("tyre", [cyl("tyre", [x, r, s*z], r, w, "#2b2b2d", axis="z", round=.35), cyl("bore", [x, r, s*z], r*.55, w*2, "#2b2b2d", axis="z", mode="sub")]))
            h.put(f"Steel_{nm}", "steel", cyl("rim", [x, r, s*z], r*.58, w*.7, "#c2c6ca", axis="z"), cyl("hub", [x, r, s*(z+w*.45)], r*.2, w*.4, "#8f949a", axis="z"))
        h.put(f"Steel_{nm}", "steel", rod("axle", (x, r, -z), (x, r, z), .07, "#8f949a"))
        h.parts[nm] = part([f"Rubber_{nm}", f"Steel_{nm}"], "spin", [x, r, 0], [0, 0, 1])


@piece("tiny_house")
def tiny_house():
    # timber tiny house on a trailer, 7.6 x 2.6 m, 4.2 m high
    WD, W2, MT, DK, TR = "#b27c48", "#9c6a3b", ("#555b62", "#60666d"), "#3f4246", "#5a4634"
    h = H()
    W = walls(h, "Wood", "lumber", -3.4, 3.4, -1.25, 1.25, .85, 3.25, WD, t=.14)
    for y in (1.25, 1.65, 2.05, 2.45, 2.85):
        W["g"]["children"].append(grp("seam", [bx("f", -3.5, 3.5, y-.015, y+.015, 1.225, 1.3, W2), bx("b", -3.5, 3.5, y-.015, y+.015, -1.3, -1.225, W2),
                                              bx("l", -3.45, -3.375, y-.015, y+.015, -1.2, 1.2, W2), bx("r", 3.375, 3.45, y-.015, y+.015, -1.2, 1.2, W2)], mode="sub"))
    h.put("Wood_trim", "lumber", *[bx("corner", x-.06, x+.06, .85, 3.25, z-.06, z+.06, TR) for x in (-3.4, 3.4) for z in (-1.25, 1.25)])
    gable(h, -1.25, 0, 4.3, 1.25, 3.25, .95, "x", MT, ("Wood", "lumber", WD), ov=.22, vo=.18, tv=.09, n=1, rl="Steel_roof", mat="steel", barge=DK)
    for x in (-2.9, -2.2, -1.5, -.8, -.1, .6):
        h.put("Steel_roof", "steel", *[rod("seam", (x, 4.33, 0), (x, 3.12, s*1.5), .035, "#474d53") for s in (1, -1)])
    R = walls(h, "Wood", "lumber", .9, 3.4, -1.25, 1.25, 3.2, 4.05, WD, hollow=False)
    h.put("Steel_roof", "steel", box("shed", [2.15, 4.16, 0], [2.85, .12, 2.85], MT[0], rotate=[4, 0, 0]))
    D_ = walls(h, "Wood_dormer", "lumber", -2.1, -.1, .1, 1.2, 3.35, 4.1, WD, hollow=False)
    h.put("Steel_roof", "steel", box("dormer_roof", [-1.1, 4.17, .7], [2.35, .11, 1.35], MT[0], rotate=[8, 0, 0]))
    for x in (-1.55, -.65): window(h, D_, "f", x, 3.55, .65, .45, (1, 1), tc=TR, r=.07, deep=.2, t=.08)
    window(h, R, "f", 2.15, 3.3, 1.3, .6, (2, 1), tc=TR, r=.07, deep=.25)
    for x in (-2.3, 2.3): window(h, W, "f", x, 1.7, .7, 1.1, (1, 2), tc=TR, r=.08, deep=.35)
    for x in (-2, .3, 2.2): window(h, W, "b", x, 1.8, .9, .9, (2, 1), tc=TR, r=.08, deep=.35)
    window(h, W, "r", 0, 1.8, 1.0, .9, (2, 1), tc=TR, r=.08, deep=.35)
    door(h, W, "f", .2, .9, 1.0, 2.15, W2, tc=TR, light=True, r=.06)
    h.put("Wood_bay", "lumber", grp("bay", [bx("box", -3.85, -3.3, 1.55, 2.75, -.85, .85, WD), bx("hole", -4.2, -3.45, 1.72, 2.58, -.7, .7, WD, mode="sub")]),
          bx("lid", -3.95, -3.35, 2.73, 2.85, -.95, .95, DK), bx("shelf", -3.92, -3.35, 1.48, 1.58, -.9, .9, TR))
    h.put("Wood_trim", "lumber", *[bx("m", -3.87, -3.79, 1.7, 2.6, z-.04, z+.04, TR) for z in (-.7, -.23, .23, .7)])
    h.put("Glass", "glass", bx("bay_pane", -3.82, -3.79, 1.72, 2.58, -.7, .7, GLASS))
    window(h, dict(W, x0=-3.4), "l", 0, 3.35, .7, .45, (2, 1), tc=TR, sill=False, r=.02, deep=.1) if False else h.put("Glass", "glass", bx("gw", -3.43, -3.37, 3.4, 3.8, -.3, .3, GLASS))
    h.put("Wood_trim", "lumber", grp("gw", [bx("rim", -3.46, -3.38, 3.34, 3.86, -.37, .37, TR), bx("o", -3.6, -3.3, 3.41, 3.79, -.29, .29, TR, mode="sub")]))
    h.put("Steel", "steel", bx("frame", -3.3, 3.3, .62, .87, -.95, .95, DK), rod("draw", (-3.2, .7, .7), (-4.5, .7, 0), .07, DK), rod("draw2", (-3.2, .7, -.7), (-4.5, .7, 0), .07, DK),
          rod("tongue", (-4.4, .7, 0), (-4.75, .7, 0), .09, DK), rod("jack", (-4.3, .05, 0), (-4.3, .9, 0), .06, "#9a9ea3"), cyl("pad", [-4.3, .03, 0], .14, .06, "#9a9ea3"),
          *[bx("leg", x-.08, x+.08, 0, .65, s*.8-.08, s*.8+.08, DK) for x in (-2.9, .4) for s in (1, -1)],
          *[bx("arch", 1.1, 2.9, .82, .93, s*1.3-.14, s*1.3+.14, DK) for s in (1, -1)], finish="painted")
    wheels(h, (1.55, 2.45), 1.22, .4, .24)
    return h.done("Tiny house on a two-axle trailer 8 m: timber boards, dark metal roof with dormer, bay window, hitch")


@piece("mobile_home")
def mobile_home():
    # caravan trailer home 7.2 m body, 2.4 m wide, 3 m high
    WH, TAN, BRN, DK = "#e9e5da", "#c99a55", "#7a5a40", "#55575b"
    h = H()
    W = walls(h, "Aluminium", "aluminium", -3.5, 3.5, -1.2, 1.2, .75, 2.95, WH, t=.12)
    W["g"]["children"][0]["round"] = .12
    for y in (1.05, 2.55, 2.7):
        W["g"]["children"].append(grp("rib", [bx("f", -3.6, 3.6, y-.012, y+.012, 1.18, 1.3, WH), bx("b", -3.6, 3.6, y-.012, y+.012, -1.3, -1.18, WH)], mode="sub"))
    S1 = walls(h, "Aluminium_stripe", "aluminium", -3.52, 3.52, -1.22, 1.22, 1.4, 1.66, TAN, t=.06)
    S2 = walls(h, "Aluminium_line", "aluminium", -3.53, 3.53, -1.23, 1.23, 1.26, 1.34, BRN, t=.06)
    for u, w in ((-2.7, .95), (-.95, .75), (1.95, .9)):
        window(h, W, "f", u, 1.85, w, .65, (2, 1), tc="#8b8f94", sill=False, r=.05, deep=.25, t=.07, trim="Aluminium_frame", also=(S1, S2))
    for u in (-2.2, .0, 2.2): window(h, W, "b", u, 1.85, 1.0, .65, (2, 1), tc="#8b8f94", sill=False, r=.05, deep=.25, t=.07, trim="Aluminium_frame")
    for f in "lr": window(h, W, f, 0, 1.75, 1.7, .75, (3, 1), tc="#8b8f94", sill=False, r=.05, deep=.25, t=.07, trim="Aluminium_frame")
    door(h, W, "f", .55, .85, .8, 1.95, "#f4f1e8", tc="#8b8f94", r=.04, also=(S1, S2), light=True)
    h.put("Steel", "steel", bx("frame", -3.3, 3.3, .55, .78, -.9, .9, DK), rod("d1", (3.2, .65, .7), (4.55, .65, 0), .07, DK), rod("d2", (3.2, .65, -.7), (4.55, .65, 0), .07, DK),
          rod("tongue", (4.45, .65, 0), (4.8, .65, 0), .09, DK), rod("jack", (4.3, .05, 0), (4.3, .95, 0), .055, "#9a9ea3"), cyl("pad", [4.3, .03, 0], .13, .06, "#9a9ea3"),
          *[bx("step", .2, .9, y-.04, y+.03, z, z+.3, DK) for y, z in ((.55, 1.25), (.28, 1.45))], *[rod("hanger", (x, .66, .85), (x, .25, 1.6), .035, DK) for x in (.22, .88)],
          *[rod("leg", (x, 0, s*.8), (x, .6, s*.8), .06, DK) for x in (-3.1, 2.8) for s in (1, -1)])
    h.put("Plastic", "plastic", box("aircon", [-.2, 3.08, 0], [1.3, .3, .85], "#f2efe6", round=.5), *[box("vent", [x, 2.99, z], [.3, .1, .3], "#d9d6cc", round=.4) for x, z in ((-2.4, .3), (1.7, -.3), (2.6, .2))])
    h.put("Plastic_lamp", "plastic", *[bx("tail", -3.54, -3.47, 2.55, 2.72, s*.9-.08, s*.9+.08, "#b83a2e") for s in (1, -1)])
    wheels(h, (-1.7, -.85), 1.14, .38, .24)
    return h.done("Caravan trailer home 9 m over the hitch: ribbed white sides, tan stripe, windows, door with step")


@piece("hut")
def hut():
    # round mud hut 6 m across, 5 m high
    MUD, TH, T2 = "#b98f5e", "#c6a460", "#b39252"
    h = H()
    wall = shell("wall", [[2.45, 0], [2.35, .3], [2.28, 2.3]], .25, MUD, floor=.12, inside="#7c5c3c")
    wall["children"] += [bx("door", -.55, .55, .12, 1.9, 1.5, 3.0, "#6c5036", mode="sub", round=.12),
                         grp("win", [bx("hole", -.3, .3, .9, 1.55, 1.5, 3.0, "#6c5036", round=.15)], rotate=[0, 50, 0], mode="sub")]
    h.put("Clay", "clay", wall, ring("sill", 0, .14, 2.62, 2.3, "#a57e50"))
    prof = [[3.05, 1.95], [2.98, 2.1], [2.35, 2.62], [2.52, 2.62], [1.78, 3.2], [1.95, 3.2], [1.2, 3.8], [1.34, 3.8], [.58, 4.38], [.7, 4.38], [.22, 4.78]]
    prof = [[3.05, 1.95], [3.0, 2.05], [2.38, 2.6], [2.52, 2.62], [1.78, 3.19], [1.93, 3.21], [1.2, 3.79], [1.34, 3.81], [.55, 4.39], [.68, 4.41], [.18, 4.8]]
    thatch = shell("thatch", prof, .3, TH, floor=-1, inside=T2) if False else grp("thatch", [lathe("cone", [0, 0, 0], prof, TH), lathe("under", [0, 0, 0], [[2.6, 1.8], [2.2, 2.3], [.3, 3.9]], T2, mode="sub")])
    h.put("Straw", "straw", thatch, *[ring("band", y, y+.09, r+.04, r-.3, T2) for r, y in ((2.42, 2.55), (1.82, 3.14), (1.23, 3.74), (.58, 4.34))],
          lathe("tuft", [0, 0, 0], [[.2, 4.7], [.14, 4.95], [.28, 5.35]], TH), ring("tie", 4.9, 5.0, .2, .02, "#8a6c3c"))
    return h.done("Round mud hut 6 m: clay wall with doorway and window, layered thatch cone tied at the top")


@piece("shack")
def shack():
    # weathered plank shack 6 x 4.5 m, 4.3 m high
    WD, W2, RU, GR = "#a8957d", "#857460", "#9a5b3c", "#9aa0a2"
    h = H()
    W = walls(h, "Wood", "lumber", -3, 3, -2.2, 2.2, 0, 2.7, WD, t=.15)
    g = gable(h, 0, 0, 6, 2.2, 2.7, 1.35, "x", (GR, GR), ("Wood", "lumber", WD), rl="Steel_x", mat="steel", barge=None)
    del h.L["Steel_x"]
    for V, xs in ((W, None),):
        for x in [-2.6+.4*i for i in range(14)]:
            V["g"]["children"].append(grp("seam", [bx("f", x-.02, x+.02, .1, 3.2, 2.17, 2.3, W2), bx("b", x-.02, x+.02, .1, 3.2, -2.3, -2.17, W2)], mode="sub"))
        for z in [-1.8+.4*i for i in range(10)]:
            V["g"]["children"].append(grp("seam", [bx("l", -3.1, -2.97, .1, 2.8, z-.02, z+.02, W2), bx("r", 2.97, 3.1, .1, 2.8, z-.02, z+.02, W2)], mode="sub"))
            g["children"].append(grp("seam", [bx("l", z-.02, z+.02, -.1, 1.6, -3.1, -2.97, W2), bx("r", z-.02, z+.02, -.1, 1.6, 2.97, 3.1, W2)], mode="sub"))
    s = 1.35/2.2; pit = math.degrees(math.atan(s))
    for side in (1, -1):
        for i in range(7):
            x = -2.85+.95*i; u0, u1 = 0, 2.65+(.12 if i % 3 == 1 else 0)
            c = [GR, RU, "#b4b8b8", RU, GR, "#a8704a", GR][(i+(3 if side < 0 else 0)) % 7]
            y = lambda u: 2.7+1.35-u*s + (.04 if i % 2 else 0)
            mat = "iron" if c in (RU, "#a8704a") else "steel"
            sheet = [quad("sheet", [(side*u0, y(u0)), (side*u1, y(u1)), (side*u1, y(u1)+.09), (side*u0, y(u0)+.09)], x-.49, x+.49, c)]
            sheet += [rod("rib", (side*u0, y(u0)+.09, x+dx), (side*u1, y(u1)+.09, x+dx), .045, c) for dx in (-.3, 0, .3)] if False else []
            h.put("Iron_roof" if mat == "iron" else "Steel_roof", mat, turned("panel", sheet, ry=90))
            for dx in (-.24, .24):
                h.put("Iron_roof" if mat == "iron" else "Steel_roof", mat, rod("rib", (-x-dx if False else x+dx, y(0)+.09, 0), (x+dx, y(u1)+.09, -side*u1 if False else side*u1), .045, c))
    h.put("Iron_roof", "iron", rod("ridge", (-3.35, 4.19, 0), (3.35, 4.19, 0), .1, RU))
    for x, y, w, hh in ((.2, 1.0, .75, .85), (2.0, 1.25, .7, .7)):
        window(h, W, "f", x, y, w, hh, (1, 1), tc="#6a5847", glass=False, trim="Wood_frame", r=.05, deep=.3, t=.1)
    window(h, W, "l", .4, 1.2, .7, .7, (2, 1), tc="#6a5847", glass=False, trim="Wood_frame", r=.05, deep=.3)
    window(h, W, "b", -.8, 1.2, .9, .7, (2, 1), tc="#6a5847", glass=False, trim="Wood_frame", r=.05, deep=.3)
    h.put("Wood_frame", "lumber", bx("loft", -3.04, -2.95, 2.9, 3.45, -.25, .25, "#3d342c"))
    door(h, W, "f", -1.8, .05, 1.1, 2.1, "#a29a8c", tc="#6a5847", r=.04)
    h.put("Iron_roof", "iron", quad("awning", [(0, 0), (1, 0), (1, .1), (0, .1)], 0, .01, RU) if False else turned("awning", [quad("s", [(0, 2.62), (-.95, 2.28), (-.95, 2.37), (0, 2.71)], -2.6, -1.0, RU)], 0, 0, 2.18, 90))
    h.put("Wood_frame", "lumber", *[rod("brace", (x, 1.85, 2.2), (x, 2.33, 2.95), .055, "#6a5847") for x in (-2.55, -1.05)])
    h.put("Iron_pipe", "iron", rod("pipe", (1.6, 3.2, -.5), (1.6, 4.9, -.5), .11, "#4c423b"), cyl("cap", [1.6, 4.95, -.5], .18, .1, "#4c423b"))
    for i, x in enumerate((2.25, 2.55)):
        h.put("Steel_scrap", "steel", box("sheet", [x, .65, 2.38+i*.09], [.55, 1.35, .09], GR if i else "#8a8f92", rotate=[-12, 0, 4-7*i]))
    return h.done("Plank shack 6 m: weathered boards, patched rusty corrugated roof, awning over the door, stovepipe")


@piece("stone_house")
def stone_house():
    # stone farm cottage 9 x 6.5 m with lean-to, 7.6 m high
    ST, Q, SH = "#a79c8a", "#c0b5a0", ("#857563", "#94836f")
    h = H()
    W = walls(h, "Stone", "stone", -4.3, 3.0, -3.1, 3.1, 0, 4.7, ST, t=.35)
    gable(h, -.65, 0, 7.3, 3.1, 4.7, 2.7, "x", SH, ("Stone", "stone", ST), n=7, vo=.3, barge="#6b5238")
    for x in (-4.3, 3.0):
        for z in (-3.1, 3.1):
            for i in range(9):
                w = .55 if i % 2 else .34
                h.put("Stone_quoin", "stone", box("quoin", [x-math.copysign(w/2-.04, x-(-.65)), .25+.52*i, z-math.copysign((.89-w)/2-.04, z)], [w, .4, .89-w], Q, round=.12))
    import random
    r = random.Random(3)
    for f, lo, hi in (("f", -3.6, 2.3), ("l", -2.4, 2.4), ("b", -3.6, 2.3)):
        x, z, ry = face(W, f, 0)
        for i in range(14):
            u, y = lo+(hi-lo)*((i*5) % 14+r.random())/15, .3+4.1*r.random()
            holes = {"f": ((-3, 1, 2.3), (-1.4, 1, 2.3), (-2.4, 3, 4.3), (1.4, 3, 4.3), (.6, 0, 2.7)), "l": ((0, 1, 2.3), (0, 3, 4.3)), "b": ((-2.6, 1, 2.3), (.9, 1, 2.3), (-.8, 3, 4.3))}
            if any(abs(u-hu) < .95 and y0-.3 < y < y1+.15 for hu, y0, y1 in holes[f]): continue
            h.put("Stone_quoin", "stone", turned("stone", [box("s", [0, 0, -.06], [.38+.2*r.random(), .24, .16], Q if i % 2 else "#8f8575", round=.45)], u if f != "l" else x, y, u if f == "l" else z, ry))
    for u, y in ((-3.0, 1.0), (-1.4, 1.0), (-2.4, 3.0), (1.4, 3.0)):
        window(h, W, "f", u, y, .85, 1.05, tc="#5f4a37", lintel="#8a7358", deep=.8, trim="Wood_frame")
    for u, y in ((0, 1.0), (0, 3.0)): window(h, W, "l", u, y, .85, 1.05, tc="#5f4a37", lintel="#8a7358", deep=.8, trim="Wood_frame")
    for u, y in ((-2.6, 1.0), (.9, 1.0), (-.8, 3.0)): window(h, W, "b", u, y, .9, 1.05, tc="#5f4a37", deep=.8, trim="Wood_frame")
    window(h, dict(W), "f", .0, 3.1, .7, .8, tc="#5f4a37", lintel="#8a7358", deep=.8, trim="Wood_frame") if False else None
    door(h, W, "f", .6, .12, 1.15, 2.3, "#8a5c36", tc="#5f4a37")
    h.put("Stone_quoin", "stone", bx("step", -.15, 1.35, 0, .14, 3.05, 3.75, Q), bx("lintel", -.2, 1.4, 2.45, 2.68, 3.0, 3.16, "#8a7358"))
    S_ = walls(h, "Stone", "stone", 2.95, 4.9, -1.4, 3.0, 0, 2.3, ST, t=.3)
    S2 = walls(h, "Wood", "lumber", 3.0, 4.92, 2.0, 3.04, 0, 2.3, "#8d6b48", hollow=False)
    h.put("Wood", "lumber", quad("shed_end", [(2.98, 2.28), (4.9, 2.28), (2.98, 3.2)], -1.4, 3.0, "#8d6b48"))
    for k in range(4):
        u0, u1 = 2.9+k*.6, 3.5+k*.6
        y = lambda u: 3.35-(u-2.9)*.47
        h.put("Stone_roof", "stone", quad("lean", [(u0, y(u0)), (u1, y(u1)), (u1, y(u1)+.2), (u0, y(u0)+.13)], -1.65, 3.3, SH[k % 2]))
    window(h, S_, "r", .2, .9, .9, .9, tc="#5f4a37", deep=.5, trim="Wood_frame")
    window(h, S2, "f", 3.95, 1.0, .7, .7, tc="#5f4a37", deep=.6, also=(S_,), trim="Wood_frame")
    chimney(h, 2.6, 0, 6.2, 8.3, ST, .8, 1.0, "Stone", "stone")
    return h.done("Stone house 9 m: rubble walls with quoins, stone-tiled gable roof, chimney, lean-to shed")


@piece("modern_house_glass")
def modern_house_glass():
    # two-storey glass house on a slab, 12 x 9 m, 7 m high
    FR, SL, FL = "#3f464e", "#d8d9d6", "#a98a66"
    h = H()
    h.put("Concrete", "concrete", bx("base", -6.2, 6.2, 0, .35, -4.6, 4.6, "#bcbdb9"))
    def storey(x0, x1, z0, z1, y0, y1):
        xs = [x0+(x1-x0)*i/round((x1-x0)/1.5) for i in range(round((x1-x0)/1.5)+1)]
        zs = [z0+(z1-z0)*i/round((z1-z0)/1.6) for i in range(round((z1-z0)/1.6)+1)]
        for x in xs:
            for z in (z0, z1): h.put("Steel", "steel", bx("mull", x-.06, x+.06, y0, y1, z-.07, z+.07, FR), finish="painted")
        for z in zs[1:-1]:
            for x in (x0, x1): h.put("Steel", "steel", bx("mull", x-.07, x+.07, y0, y1, z-.06, z+.06, FR))
        for y in (y0+.06, y1-.06):
            h.put("Steel", "steel", grp("rail", [bx("o", x0-.08, x1+.08, y-.07, y+.07, z0-.08, z1+.08, FR), bx("i", x0+.08, x1-.08, y-.3, y+.3, z0+.08, z1-.08, FR, mode="sub")]))
        h.put("Glass", "clear_glass", grp("glass", [bx("o", x0, x1, y0, y1, z0, z1, "#b9d6e2"), bx("i", x0+.05, x1-.05, y0-.1, y1+.1, z0+.05, z1-.05, "#b9d6e2", mode="sub")]))
        h.put("Wood", "lumber", bx("floor", x0+.04, x1-.04, y0-.05, y0+.07, z0+.04, z1-.04, FL))
    storey(-4.4, 3.4, -3.2, 2.4, .35, 3.4)
    h.put("Concrete", "concrete", bx("slab", -5.7, 4.2, 3.4, 3.75, -3.5, 3.5, SL))
    storey(-5.5, 1.6, -3.3, 3.3, 3.75, 6.4)
    storey(1.66, 4.0, -3.0, 2.2, 3.75, 6.4)
    h.put("Concrete", "concrete", bx("roof", -5.75, 4.25, 6.4, 6.72, -3.55, 3.55, SL))
    h.put("Steel", "steel", grp("skyframe", [bx("o", -2.6, 1.0, 6.7, 7.15, -1.6, 1.2, FR), bx("i", -2.45, .85, 6.8, 7.4, -1.45, 1.05, FR, mode="sub")]))
    h.put("Glass", "clear_glass", bx("sky", -2.5, .9, 7.02, 7.08, -1.5, 1.1, "#b9d6e2"))
    h.put("Concrete", "concrete", bx("core", -1.2, -.2, .35, 6.45, -2.6, -1.6, "#c9c5bb"))
    hole = lambda: bx("way", -.43, .63, .3, 2.82, 2.0, 2.8, FR, mode="sub")
    for n in ("Glass", "Steel"):
        for q in h.L[n][2]:
            if q.get("children") and q["name"] in ("glass", "rail"): q["children"].append(hole())
    h.L["Steel"][2][:] = [q for q in h.L["Steel"][2] if not (q["name"] == "mull" and -.45 < q["at"][0] < .65 and 2.2 < q["at"][2] < 2.6 and q["at"][1] < 3)]
    # front door: a glazed leaf standing just proud of the curtain wall
    h.put("Steel_door", "steel", grp("leaf", [bx("l", -.45, .65, .37, 2.8, 2.43, 2.53, FR), bx("o", -.33, .53, .5, 2.68, 2.3, 2.7, FR, mode="sub")]), bx("pull", .4, .48, 1.2, 1.9, 2.52, 2.62, "#c2c6ca"))
    h.put("Glass_door", "clear_glass", bx("pane", -.35, .55, .48, 2.7, 2.46, 2.5, "#b9d6e2"))
    h.parts["door"] = part(["Steel_door", "Glass_door"], "hinge", [-.45, .37, 2.48], [0, 1, 0])
    return h.done("Modern glass house 12 m: two glazed storeys in dark steel frames, upper one cantilevered, flat slab roofs")


@piece("abandoned_house")
def abandoned_house():
    # derelict white house 9 x 8 m, 8 m high
    WW, W2, SH, WD = "#c4bdab", "#a49c8c", ("#7f8172", "#8b8c7b"), "#7b6a58"
    h = H()
    base = walls(h, "Stone_base", "stone", -3.57, 3.57, -2.77, 2.37, 0, .5, "#8f877a")
    W = walls(h, "Wood_siding", "lumber", -3.5, 3.5, -2.7, 2.3, .45, 4.7, WW)
    for y in (1.2, 2.45, 3.75):  # few seams: the build times out with more
        W["g"]["children"].append(grp("seam", [bx("f", -3.6, 3.6, y-.02, y+.02, 2.27, 2.4, W2), bx("b", -3.6, 3.6, y-.02, y+.02, -2.8, -2.67, W2),
                                              bx("l", -3.6, -3.47, y-.02, y+.02, -2.7, 2.3, W2), bx("r", 3.47, 3.6, y-.02, y+.02, -2.7, 2.3, W2)], mode="sub"))
    g = gable(h, 0, -.2, 7, 2.5, 4.7, 2.7, "x", SH, ("Wood_siding", "lumber", WW), barge=W2, n=6, vo=.3)
    F = walls(h, "Wood_siding", "lumber", .1, 3.55, 0, 2.55, .45, 4.7, WW, hollow=False)
    F["g"]["children"].append(bx("room", .35, 3.3, .6, 4.5, .25, 2.3, WW, mode="sub"))
    gf = gable(h, 1.82, 1.325, 2.45, 1.72, 4.7, 2.0, "z", SH, ("Wood_siding", "lumber", WW), barge=W2, n=5, vo=.3, ov=.35)
    for k in [c for c in h.L["Stone_roof"][2]][:1]:
        k["children"] += [bx("hole", a, b, p, q, m, n, "#2f2a25", mode="sub") for a, b, p, q, m, n in ((-2.0, -.9, .8, 2.3, -2.7, -1.5), (-1.3, -.6, 1.4, 2.6, -1.6, -1.0), (-1.1, -.3, .5, 1.6, -.5, -.05))]
    for x, u, w in ((-2.9, 2.2, .9), (-2.45, 2.4, .5), (-.5, 1.0, .5), (-.2, 1.2, .35)):
        h.put("Moss", "moss", box("patch", [x, 4.7+2.7*(1-u/2.5)+.2, -.2+u], [w, .06, .34], "#77755c", rotate=[47.2, x*9, 0], round=1))
    attic(h, 1.82, 5.1, 2.55, 0, .6, .75, WD, glass=False)
    g["children"] += [bx("attic_dark", u0, u1, .5, 2.6, w0, w1, "#2f2a25", mode="sub") for u0, u1, w0, w1 in ((-2.1, -.8, -2.75, -1.45), (-1.35, -.55, -1.65, -.95))]
    h.put("Wood", "lumber", rod("rafter", (-2.4, 6.3, .9), (-1.85, 5.6, 1.75), .07, "#54473a"))
    chimney(h, -1.5, -.6, 6.0, 8.4, "#94685a")
    for x, y, gl in ((-2.4, 1.3, False), (-2.4, 3.1, True), (-.9, 3.1, False)):
        window(h, W, "f", x, y, .85, 1.2, tc=WD, glass=gl, trim="Wood_frame", deep=.5)
    window(h, F, "f", 1.82, 3.1, .9, 1.25, tc=WD, glass=False, trim="Wood_frame", deep=.5)
    window(h, F, "f", 2.6, 1.2, .8, 1.25, tc=WD, glass=True, trim="Wood_frame", deep=.5)
    for y in (1.3, 3.1):
        for z, gl in ((-1.4, False), (.9, y > 2)):
            window(h, W, "l", z, y, .85, 1.2, tc=WD, glass=gl, trim="Wood_frame", deep=.5)
        window(h, W, "r", -1.2, y, .85, 1.2, tc=WD, glass=False, trim="Wood_frame", deep=.5)
        for x in (-2, .3, 2.2): window(h, W, "b", x, y, .85, 1.2, tc=WD, glass=x > 0 and y < 2, trim="Wood_frame", deep=.5)
    h.put("Wood", "lumber", box("board", [-2.4, 1.9, 2.33], [1.25, .17, .09], "#6f5d4b", rotate=[0, 0, 24]), box("board2", [-2.42, 1.75, 2.34], [1.2, .17, .09], "#8a7660", rotate=[0, 0, -19]))
    door(h, F, "f", 1.0, .5, 1.05, 2.25, "#6c5a49", tc=WD, also=(base,))
    h.put("Wood", "lumber", bx("deck", .0, 4.6, .35, .5, 2.5, 4.2, WD), *[bx("pier", x-.1, x+.1, 0, .37, z-.1, z+.1, WD) for x in (.2, 2.3, 4.4) for z in (2.7, 4.0)])
    for x, lean in ((.15, 0), (2.0, .0), (3.3, .22), (4.45, -.08)):
        h.put("Wood", "lumber", rod("post", (x+lean, .48, 4.05), (x, 2.85, 4.05), .08, "#978b78"))
    for p, q in (((.15, 4.05), (.9, 4.05)), ((3.3, 4.05), (4.45, 4.05)), ((4.45, 4.0), (4.45, 2.6))):
        rail(h, p, q, .5, "#978b78", every=.35, hh=.75, r=.05, layer="Wood")
    for k in range(3):
        u0, u1 = k*.65, (k+1)*.65+.05
        y = lambda u: 3.3-u*.24
        h.put("Steel_roof", "steel", turned("porch", [quad("s", [(-u0, y(u0)), (-u1, y(u1)), (-u1, y(u1)+.13), (-u0, y(u0)+.08)], -.15, 4.75, ("#7d7a68", "#8b7a63", "#77796b")[k])], 0, 0, 2.5, 90))
    steps(h, "Wood", "lumber", 1.4, 4.2, 1.4, .5, 3, "#8a7a66", run=.3)
    return h.done("Abandoned house 9 m: peeling boards, holed roof, broken and boarded windows, sagging porch")


@piece("dream_house")
def dream_house():
    # white three-terrace villa with pool, lot 15 x 13 m, 10.5 m high
    WH, ST, WD, GL = "#eeebe2", "#cfc4b0", "#a9805a", "#9fd0df"
    h = H()
    h.put("Concrete", "concrete", bx("terrace", -7.2, 7.2, 0, .5, -6, 1.5, ST))
    pool = grp("pool", [bx("o", -1.2, 5.4, 0, .5, 1.45, 5.6, "#e3ddd0"), bx("i", -.85, 5.05, .12, 1, 1.8, 5.25, "#6cc3d6", mode="sub")])
    h.put("Ceramic_pool", "ceramic", pool, bx("bottom", -.9, 5.1, .1, .16, 1.75, 5.3, "#6cc3d6"))
    def block(x0, x1, z0, z1, y0, y1, bays):
        W = walls(h, "Plaster", "plaster", x0, x1, z0, z1, y0, y1, WH, t=.25)
        for x, w in bays:
            window(h, W, "f", x, y0+.15, w, y1-y0-.45, (max(2, round(w/.9)), 1), tc="#6d737a", sill=False, deep=.5, trim="Aluminium", t=.09)
        for f, us in (("l", (z0+1.4, z1-1.4)), ("r", (z0+1.4, z1-1.4))):
            for u in us: window(h, W, f, u, y0+.6, 1.3, y1-y0-1.1, (2, 1), tc="#6d737a", deep=.5, trim="Aluminium", sill=False)
        for x in (x0+1.5, (x0+x1)/2, x1-1.5): window(h, W, "b", x, y0+.8, 1.2, y1-y0-1.4, (2, 1), tc="#6d737a", deep=.5, trim="Aluminium")
        return W
    G = block(-5.6, 3.6, -5.2, -.6, .5, 3.4, ((-3.9, 2.4), (1.6, 2.8)))
    block(-4.8, 3.0, -5.0, -1.4, 3.6, 6.4, ((-3.0, 2.6), (.9, 2.8)))
    block(-1.6, 2.6, -4.8, -2.2, 6.6, 9.2, ((-.4, 1.6), (1.6, 1.2)))
    door(h, G, "f", -1.1, .5, 1.5, 2.5, WD, tc="#6d737a", light=True)
    for x0, x1, z0, z1, y in ((-6.6, 4.8, -5.4, 1.0, 3.4), (-5.8, 4.2, -5.2, .0, 6.4)):
        h.put("Concrete", "concrete", bx("slab", x0, x1, y, y+.3, z0, z1, WH))
        h.put("Glass", "clear_glass", grp("balustrade", [bx("o", x0+.12, x1-.12, y+.28, y+1.25, z0+.12, z1-.12, GL), bx("i", x0+.18, x1-.18, y, y+2, z0+.18, z1-.18, GL, mode="sub")]))
        h.put("Aluminium", "aluminium", grp("cap", [bx("o", x0+.1, x1-.1, y+1.22, y+1.32, z0+.1, z1-.1, "#c3c8cc"), bx("i", x0+.2, x1-.2, y, y+2, z0+.2, z1-.2, "#c3c8cc", mode="sub")]))
    for x, z, y0, y1 in ((-6.2, .7, .5, 3.4), (4.4, .7, .5, 3.4), (-1.1, .7, .5, 3.4), (3.8, -.25, 3.7, 6.4)):
        h.put("Concrete", "concrete", bx("column", x-.14, x+.14, y0, y1+.05, z-.14, z+.14, WH))
    h.put("Concrete", "concrete", box("roof", [.6, 9.75, -3.4], [6.2, .32, 3.8], WH, rotate=[0, 0, 8]), bx("fin", -1.6, -1.2, 9.15, 9.6, -4.8, -2.2, WH), bx("fin2", 2.2, 2.6, 9.15, 10.0, -4.8, -2.2, WH))
    steps(h, "Wood_deck", "lumber", 6.3, 1.45, 1.7, .5, 3, WD, run=.35)
    h.put("Wood_deck", "lumber", bx("deck", -6.8, -1.6, .45, .58, -.55, 1.35, WD))
    return h.done("Dream villa 15 m: three white terraces with glass rails, wide windows, tilted top roof, empty pool",
                  sockets={"pool": {"for": "water", "at": [2.1, .4, 3.5], "size": 3.4}})


run(__file__)
