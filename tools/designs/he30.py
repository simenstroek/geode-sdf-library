"""HE30 showpieces: Korean covered bridge; Norse dragon beam end, dragon cresting, arched carved door, carved portal; Maori whale rider.
Usage: python tools/designs/he30.py [type ...]   (writes candidates/cNN.json; NUM holds the numbers)
`ribbons` is flat carved interlace: any set of strands on a face, unbroken, over and under in turn, a clear gap on both sides of every upper strand.
`chain` lays a ring chain (two waving strands, a round ring about each crossing) into any field given by a function (s, t) -> (x, y)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from he29 import *
from he29 import clean
from he03 import resample
from he02 import spiral, smooth
from beasts import side, front, over, look, lay, groove, wrap
from he27 import Skin2, on, around, M
from he28 import volute
from he05 import face as whakairo_face, Skin, W as MW, WD as MWD, WM as MWM, WL as MWL
from he15 import double
from he01 import view, round_y
from he03 import Path
from sdfkit import almond
PALE = "#d9c69a"
OAK, OAK_L, OAK_D, DK = "#8a5836", "#a8713f", "#6e4429", "#472d1d"
IRON, IRON_D = "#565a5f", "#383b3f"
NS = ["home", "town"]


# ================================================================ interlace
def crossings(P):
    """P: [(points (n, 2+), arc lengths)]. Returns (strand, s, strand, s, sine of the angle, True if the first is on top)."""
    X = []
    for i, (a, sa) in enumerate(P):
        for j, (b, sb) in enumerate(P[i:], i):
            for e in range(len(a)-1):
                p, d = a[e, :2], a[e+1, :2]-a[e, :2]; q, f = b[:-1, :2], b[1:, :2]-b[:-1, :2]
                det = d[0]*f[:, 1]-d[1]*f[:, 0]; det = np.where(abs(det) < 1e-12, 1e-12, det); w = q-p
                t = (w[:, 0]*f[:, 1]-w[:, 1]*f[:, 0])/det; u = (w[:, 0]*d[1]-w[:, 1]*d[0])/det
                for g in np.nonzero((t >= 0) & (t < 1) & (u >= 0) & (u < 1))[0]:
                    if i == j and (g <= e+1 or (e == 0 and g >= len(b)-2)): continue
                    X.append((i, sa[e]+t[g]*(sa[e+1]-sa[e]), j, sb[g]+u[g]*(sb[g+1]-sb[g]), abs(det[g])/np.linalg.norm(d)/np.linalg.norm(f[g])))
    par, sgn = list(range(len(X))), [1]*len(X)
    def find(a):
        s = 1
        while par[a] != a: s *= sgn[a]; a = par[a]
        return a, s
    along = [[] for _ in P]
    for m, (i, s, j, t, _) in enumerate(X): along[i].append((s, m, 1)); along[j].append((t, m, -1))
    for l in along:
        l.sort()
        for (_, a, x), (_, b, y) in zip(l, l[1:]):
            (ra, sa), (rb, sb) = find(a), find(b)
            if ra != rb: par[ra] = rb; sgn[ra] = -x*y*sa*sb
    return [(*x, find(m)[1] > 0) for m, x in enumerate(X)], along
def ribbons(n, paths, put, c, clip, gap=.34, sink=0, soft=.004, step=None, flip=False):
    """paths: [[(x, y, r), ...]] (first == last: closed). put(x, y, h) -> 3D, h above the ground. clip: intersect shapes that plane the strands flat on top."""
    P = []
    for p in paths:
        q, s = resample([tuple(x) for x in p], step or 1.5*min(x[2] for x in p)); P.append((q, s))
    X, along = crossings(P); at = lambda i, s: np.array([np.interp(s, P[i][1], P[i][0][:, k]) for k in range(3)])
    def seg(i, a, b, g, nm):
        closed = np.linalg.norm(P[i][0][0, :2]-P[i][0][-1, :2]) < 1e-6; ln = P[i][1][-1]; f = lambda s: s % ln if closed else min(max(s, 0), ln)
        q = [at(i, f(s)) for s in np.linspace(a, b, 4)]; return spl(nm, [(*put(x, y, -sink*r), (r+g if g else r*1.012)) for x, y, r in q], c if g == 0 else DK)
    main = [spl(f"{n}{i}", [(*put(x, y, -sink*r), r) for x, y, r in q], c) for i, (q, _) in enumerate(P)]; cuts, tops = [], []
    for m, (i, s, j, t, sin, up) in enumerate(X):
        o, so, u, su = (i, s, j, t) if up != flip else (j, t, i, s); ro, ru = at(o, so)[2], at(u, su)[2]; g = gap*ro
        near = min([abs(q-so) for q, k, _ in along[o] if k != m] or [9]); l = min((ru+g*.4)/max(sin, .45), near*.62)
        cuts.append(seg(o, so-l, so+l, g, f"gap{m}")); tops.append(seg(o, so-l-.8*ro, so+l+.8*ro, 0, f"over{m}"))
    return grp(n, [*main, grp("gaps", cuts, mode="sub"), *tops, *[{**x, "mode": "intersect", "blend": soft} for x in clip]])
def chain(m, warp, r, a=.72, rings=None, ring=.62, lead=0, rr=None, per=7):
    """Ring chain up a field: warp(s, t) -> (x, y), s -1..1 across, t 0..1 along; m bays, both ends pointed. ring: ring radius as a share of the half width; rings: at which crossings."""
    ts = np.linspace(0, 1, m*per+1); up = [(*warp(a*math.sin(math.pi*m*t), t), r) for t in ts]; dn = [(*warp(-a*math.sin(math.pi*m*t), t), r) for t in ts]
    out = [[*up, *dn[::-1][1:]]]; w = lambda s, t: np.array(warp(s, t))
    for i in (range(1, m) if rings is None else rings):
        o = w(0, i/m); R0 = np.linalg.norm(w(1, i/m)-w(-1, i/m))/2*(ring[i] if isinstance(ring, dict) else ring)
        out.append([(o[0]+R0*math.cos(x), o[1]+R0*math.sin(x), (rr or r*.86)) for x in np.linspace(.4, 2*math.pi+.4, 17)])
        out[-1][-1] = out[-1][0]
    return out
def archshape(n, r, y0, sp, t, c, z=0, **k): return grp(n, [box("b", [0, (y0+sp)/2, z], [2*r, sp-y0, t], c), cyl("a", [0, sp, z], r, t, c, axis="z")], **k)


# ================================================================ Korean covered bridge
def bridge_covered():
    X1, X2, Z, r, XE, Y0, drop = 1.72, 4.25, .98, .145, 5.0, 1.62, .62; Rk = (XE*XE+drop*drop)/(2*drop); yk = lambda x: Y0-Rk+math.sqrt(Rk*Rk-x*x); XS = 1.30
    arc = lambda n, a, b, x, z0, z1, c, **k: grp(n, [cyl("o", [0, Y0-Rk, (z0+z1)/2], Rk+b, z1-z0, c, axis="z"), cyl("i", [0, Y0-Rk, 0], Rk+a, 9, c, axis="z", mode="sub"), box("near", [0, Y0, 0], [2*x, 4, 9], c, mode="intersect")], **k)
    mid = gabled("mid", 2.50, 2.00, 1.32, yk(X1)+2.80, .24, .235, xw=X1, k=.86); sd = gabled("side", 4.92-XS, 1.78, 1.10, yk(X2)+2.46, .24, .235, x0=.0, xw=X2-XS, k=.78)
    k1, k2 = .82, .72; y1, y2 = beam_y(mid["ys"], Z, k1), beam_y(sd["ys"], Z, k2); s_ = lambda q: grp("side", [grp("bay", q, at=[XS, 0, 0])], mirror="x"); wx = X2-X1
    p1, _ = pillar("tall", X1, Z, yk(X1)-.1, y1+.05, r, mirror="xz"); p2, _ = pillar("short", X2, Z, yk(X2)-.1, y2+.05, r*.92, mirror="xz"); zr = Z
    rail = grp("Railing", [grp("balusters", [box("b", [0, Y0, zr], [.055, 4, .05], W, repeat=lin(41, 1, 1, .2075)), arc("reach", .08, .52, X2, zr-.2, zr+.2, W, mode="intersect")]),
                           grp("posts", [box("p", [0, Y0, zr], [.09, 4, .09], W, repeat=lin(9, 1, 1, .83)), arc("reach", .0, .84, X2, zr-.2, zr+.2, W, mode="intersect")]),
                           arc("foot", .08, .17, X2, zr-.05, zr+.05, W), arc("middle", .48, .56, X2, zr-.05, zr+.05, W), arc("hand", .80, .90, X2+.22, zr-.065, zr+.065, RED)], mirror="z")
    deck = [grp("deck", [arc("boards", -.09, 0, XE, -1.22, 1.22, "#9a5a3c"), box("joints", [0, Y0, 0], [.006, 4, 9], W_D, repeat=lin(37, 1, 1, .27), **J)]), arc("girder", -.40, .035, XE, 1.16, 1.36, W, mirror="z"), arc("girder_line", -.36, -.28, XE-.05, 1.30, 1.385, W_D, mirror="z"), arc("inner_girder", -.34, -.08, XE, -.12, .12, W_D)]
    joist = [grp("joist_ends", [box("e", [0, Y0, 1.37], [.12, 4, .12], GR, repeat=lin(11, 1, 1, .84)), arc("reach", -.20, -.05, 4.4, 1.2, 1.6, GR, mode="intersect")], mirror="z")]
    wood = [*mid["wood"], s_(sd["wood"]), *p1, *p2, rail, *deck, *joist, grp("beams_mid", beams(X1, Z, y1, 3, k1, mid["ys"](0, Z)-.22), mirror="z"), grp("beams_side", [grp("b", beams(wx/2, Z, y2, 2, k2, sd["ys"](0, Z)-.20), at=[(X1+X2)/2, 0, 0])], mirror="xz"),
            box("tie_mid", [X1, y1, 0], [.16, .20, 2*Z], GR, mirror="x"), box("tie_side", [X2, y2, 0], [.15, .18, 2*Z], GR, mirror="x"), box("tie_low", [X1, y2, 0], [.14, .18, 2*Z], GR, mirror="x"),
            grp("knee", [box("k", [X1-.30, y1-.24, Z], [.42, .30, .10], GR), cyl("bite", [X1-.54, y1-.43, Z], .33, 1, GR, axis="z", mode="sub")], mirror="xz"), grp("knee_side", [box("k", [X1+.28, y2-.22, Z], [.40, .28, .10], GR), cyl("bite", [X1+.51, y2-.40, Z], .31, 1, GR, axis="z", mode="sub")], mirror="xz")]
    yp = yk(X1)-.36; ya = yk(XE)-.02
    stone = [grp("piers", [box("shaft", [X1, yp/2, .98], [.86, yp, .86], ST, cone=.30, bevel=.05), box("cap", [X1, yp-.02, .98], [.74, .20, .74], ST_W, bevel=.15), box("foot", [X1, .09, .98], [1.06, .18, 1.06], ST, bevel=.2), box("bed", [X1, yp*.50, .98], [3, .010, 3], ST_D, **J)], mirror="xz"),
             grp("abutment", [box("low", [4.72, .19, 0], [2.30, .38, 3.40], ST, bevel=.08), box("block", [4.86, ya/2, 0], [1.90, ya, 3.10], ST, bevel=.03), box("coping", [5.0, ya-.06, 0], [1.74, .16, 3.22], ST_W, bevel=.12),
                              box("beds", [4.8, .62, 0], [4, .012, 5], ST_D, **J), box("heads", [5.0, .19, 0], [.012, .38, 9], ST_D, repeat=lin(2, 1, 1, .95), **J), box("heads2", [4.95, .76, 0], [.012, .28, 9], ST_D, repeat=lin(2, 1, 1, .72), **J), box("heads3", [4.8, .50, 0], [9, .24, .012], ST_D, repeat=lin(1, 1, 3, 0, 0, 1.02), **J)], mirror="x")]
    about = ("Mass: one arched timber deck, a ring sector of 20 m radius, on two pairs of tapered granite piers and two stone abutments; eight swelling pillars; a high gabled roof over the middle and two lower ones that die against it. Slopes are shells of huge ellipsoids, so eaves and ridges lift to the ends. "
             "Railing, girders and deck are rings about one centre; posts and balusters are one repeated bar each, trimmed by such a ring. Joints: deck boards, stone beds and tile courses are seams. Symmetry: x and z. Open at both ends.")
    return about, tags("bridge", ["covered bridge", "roofed bridge", "korean bridge", "pavilion bridge", "garden bridge", "palace bridge"], "ground", {"Stone": {"material": "granite"}, "Wood": PINE, "Tile": ROOFT, "Plaster": SH}, setting=["garden", "palace"]), \
        [L(n, [grp("Bridge", x, size=.84)], q) for n, x, q in (("Stone", stone, .9), ("Wood", wood, .7), ("Tile", [*tiles(mid), s_(tiles(sd))], .7), ("Plaster", [*mid["plaster"], s_(sd["plaster"])], .9))]


# ================================================================ Norse doors
def door_arched_carved():
    SP, RO, RI, D, zl, tl = 1.56, .69, .515, .46, .085, .15; h = tl/2
    frame_ = grp("frame", [archshape("outer", RO, 0, SP, D, OAK), archshape("hole", RI, .13, SP, 2, OAK_D, mode="sub"),
                           grp("bevel", [archshape("w", RI+.035, .13, SP, .10, OAK_L)], at=[0, 0, D/2+.02], mode="sub", mirror=None), box("crown_joint", [0, SP+.6, 0], [.006, .5, 2], DK, mode="seam", blend=.016),
                           box("spring_joint", [0, SP, 0], [4, .006, 2], DK, mode="seam", blend=.016), box("sill_joint", [0, .13, 0], [2*RI, .3, 2], DK, mode="seam", blend=.013), grp("fillet", [archshape("o", RO-.045, -1, SP, 2, DK)], mode="seam", blend=.008)])
    frame_["children"][2].pop("mirror")
    pegs = grp("pegs", [cyl("p", [.602, y, D/2], .022, .03, OAK_L, axis="z", round=.4, mirror="xz") for y in (.24, 1.44, 1.68)])
    PO, y0 = .415, .27; leaf = grp("leaf", [archshape("body", RI-.006, .137, SP, tl, OAK_D), grp("field", [archshape("f", PO, y0, SP, .076, DK, z=h)], mode="sub", mirror="z"),
        grp("rim", [archshape("f", PO+.030, y0-.030, SP, 2, DK)], mode="seam", blend=.007), box("stile", [0, 1.1, 0], [.058, 1.80, tl-.004], OAK_L, bevel=.1)])
    xi, xo = .040, PO-.012; ya, yb = y0+.012, SP+.372
    def warp(s, t):
        y = ya+(yb-ya)*t; e = xo if y < SP else math.sqrt(max(0, xo*xo-(y-SP)**2)); return ((xi+e)/2+s*(e-xi)/2, y)
    zt = h-.006; knot = ribbons("knot", chain(5, warp, .032, a=.80, ring=.68), lambda x, y, q: (x, y, zt-.024+q), OAK_L, [box("plane", [0, 1, zt-.5], [4, 4, 1], OAK_L)])
    carving = grp("carving", [knot], mirror="xz"); lift = lambda q: grp("set", q, at=[0, 0, zl])
    zi = zl+h; hy = (.52, 1.42); irons, pins = [], []
    for i, y in enumerate(hy):
        irons += [grp(f"strap{i}", [box("bar", [-.335, y, zi+.010], [.33, .075, .030], IRON, bevel=.2), box("taper", [-.255, y+.058, zi], [.4, .06, .2], IRON, rotate=[0, 0, -8], mode="sub"), box("taper2", [-.255, y-.058, zi], [.4, .06, .2], IRON, rotate=[0, 0, 8], mode="sub"), ball("tip", [-.165, y, zi+.010], [.075, .075, .034], IRON)]),
                  box(f"crank{i}", [-.480, y, zi+.028], [.07, .072, .05], IRON, bevel=.2), cyl(f"knuckle{i}", [-.512, y, zi+.075], .034, .115, IRON, round=.2), grp(f"nails{i}", [ball("n", [-.36, y, zi+.028], [.030, .030, .022], IRON_D, repeat=lin(2, 1, 1, .125))])]
        pins += [box(f"plate{i}", [-.598, y, D/2+.010], [.125, .17, .036], IRON, bevel=.2), box(f"arm{i}", [-.545, y-.075, D/2+.008], [.10, .035, .05], IRON), cyl(f"pin{i}", [-.512, y, zi+.075], .017, .20, IRON_D, round=.4), cyl(f"washer{i}", [-.512, y-.075, zi+.075], .034, .034, IRON, round=.2), ball(f"stud{i}", [-.618, y+.045, D/2+.030], .03, IRON_D), ball(f"stud_{i}", [-.618, y-.045, D/2+.030], .03, IRON_D)]
    ring_ = [cyl("rose", [.27, 1.03, zi+.004], .050, .05, IRON, axis="z", round=.25), cyl("staple", [.27, 1.03, zi+.045], .024, .075, IRON_D, axis="z", round=.4), {"name": "ring", "preset": "torus", "at": [.27, .938, zi+.055], "major": .092, "minor": .0175, "axis": "z", "color": IRON, "blend": 0}]
    about = ("Mass: a deep round-topped oak frame on a sill, and one arched leaf set near its front. Cut: opening, sunk field on both faces of the leaf, bevel, joints as seams at crown, spring and sill. Carved: two mirrored ring chains that fill the field up into the arch, flat strands crossing over and under. "
             "Added: middle stile, pegs, two strap hinges on pintles, ring pull. The carving is mirrored in x and z.")
    return about, tags("door", ["arched door", "carved door", "viking door", "interlace door", "knotwork door", "round top door"], "opening", {"Wood": {"material": "oak", "finish": ["carved"]}, "Metal": {"material": "iron"}, "Wood_leaf": {"material": "oak", "finish": ["carved"]}, "Metal_leaf": {"material": "iron"}}, setting=NS,
                       cut={"shape": "arch", "at": [0, 0, 0], "size": [1.21, 2.165]}, parts={"door": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.512, .97, round(zi+.075, 4)], "axis": [0, 1, 0]}}), \
        [L("Wood", [frame_, pegs], .7), L("Metal", pins, .45, .8), L("Wood_leaf", [lift([leaf, carving])], .7), L("Metal_leaf", [*irons, *ring_], .45, .8)]


def portal_carved():
    XO, XI, SP, TOP, D = .97, .56, 1.74, 2.80, .46; h = D/2; zf = h-.042; zt = h-.004; xm = (XO+XI)/2
    hole = archshape("hole", XI, -1, SP, 2, OAK_D, mode="sub"); Ri = XI+.075; ys0 = SP+.115
    field = grp("spandrel", [box("b", [.475, (ys0+TOP-.075)/2, h], [.86, TOP-.075-ys0, .084], DK), cyl("arch", [0, SP, h], Ri, 1, DK, axis="z", mode="sub")], mirror="xz", mode="sub")
    head = grp("head", [box("b", [0, (SP+TOP)/2, 0], [2*XO, TOP-SP, D], OAK), hole, field, grp("arch_edge", [cyl("c", [0, SP, 0], XI+.036, 2, DK, axis="z")], mode="seam", blend=.008), box("crown_joint", [0, TOP-.2, 0], [.006, 1, 2], DK, mode="seam", blend=.014)])
    xp = XO-.012; post = grp("post", [box("p", [(xp+XI+.008)/2, SP/2, 0], [xp-XI-.008, SP, D-.02], OAK, bevel=.03), box("field", [xm, .965, h-.01], [.272, 1.17, .084], DK, mode="sub", mirror="z"), box("rim", [xm, .965, 0], [.318, 1.216, 2], DK, mode="seam", blend=.007)], mirror="x")
    trim = [grp("impost", [box("band", [xm, SP+.005, 0], [XO-XI+.050, .085, D+.050], OAK_L, bevel=.18), box("under", [xm, SP-.070, 0], [XO-XI+.020, .075, D+.018], OAK_D, bevel=.25)], mirror="x"), grp("base", [box("b", [xm, .15, 0], [XO-XI+.028, .30, D+.030], OAK, bevel=.05), box("top", [xm, .305, 0], [XO-XI+.010, .05, D+.008], OAK_D, bevel=.3)], mirror="x"),
            box("cornice", [0, TOP-.018, 0], [2*XO+.05, .055, D+.05], OAK_L, bevel=.25)]
    r = .0275; y0, y1 = .965-.575, .965+.575; wp = lambda s, t: (xm+s*.127, y0+(y1-y0)*t)
    k1 = ribbons("postknot", chain(6, wp, r, a=.78, ring=.72, rings=(1, 3, 5)), lambda x, y, q: (x, y, zt-.031+q), OAK_L, [box("plane", [0, 1, zt-.01-.5], [4, 6, 1], OAK_L)])
    p0, p1 = math.radians(12.0), math.radians(86.5); ri = Ri+.012
    def ws(s, t):
        a = p0+(p1-p0)*t; ro = 1/((math.cos(a)/(XO-.076))**7+(math.sin(a)/(TOP-.087-SP))**7)**(1/7); q = (ri+ro)/2+s*(ro-ri)/2; return (q*math.cos(a), SP+q*math.sin(a))
    k2 = ribbons("archknot", chain(4, ws, .031, a=.80, ring={1: .74, 2: .60, 3: .74}), lambda x, y, q: (x, y, zt-.022+q), OAK_L, [box("plane", [0, 2, zt-.5], [4, 6, 1], OAK_L)])
    about = ("Mass: a square-headed oak portal cut through by one round arch, on two posts. Cut: opening, sunk fields on the posts and in both spandrels, front and back; fillet round the arch and crown joint as seams. Carved: ring chains of flat strands, crossing over and under; in the spandrels the chain follows the arch and swells into the corner. "
             "Added: imposts, bases, cornice. Mirrored in x and z; open, no leaf.")
    return about, tags("portal", ["carved portal", "archway", "viking gate", "stave church portal", "doorway", "carved arch"], "opening", {"Wood": {"material": "oak", "finish": ["carved"]}}, setting=["temple", "town"], cut={"shape": "arch", "at": [0, 0, 0], "size": [1.53, 2.505]}), \
        [L("Wood", [head, post, *trim, grp("carving", [k1, k2], mirror="xz")], .7)]


# ================================================================ Norse dragons
def cresting_dragons():
    X, T, YR, An = 1.20, .165, .505, 47; C, CL = OAK, OAK_L
    ends = lambda c: box("ends", [0, 0, 0], [2*X, 9, 9], c, mode="intersect"); T1_, T2_ = "#7d6048", "#684e3a"
    leafrow = lambda n, y, nx, col, z, x0: grp(n, [grp("tile", [almond("leaf", [0, y, z], .186, .33, .055, col), box("rib", [0, y-.02, z+.030], [.010, .44, .02], OAK_D, mode="sub", rotate=[0, 0, 0])], repeat=lin(nx, 1, 1, .30), rotate=[-3.5, 0, 0])])
    slope_ = grp("slope", [grp("lean", [box("boards", [0, -.30, -.005], [2*X, .60, .045], T2_), leafrow("back_row", -.41, 9, T2_, .035, 0), leafrow("front_row", -.24, 8, T1_, .075, 0), leafrow("top_row", -.07, 9, T2_, .115, 0), box("top", [0, -1.98, 0], [9, 4, 1], T1_, mode="intersect")], at=[0, YR, .02], rotate=[-(90-An), 0, 0]), ends(T1_), box("half", [0, 0, 5], [9, 9, 10], T1_, mode="intersect")], mirror="z")
    cap = [grp("cap", [grp("board", [box("b", [0, -.11, .020], [2*X, .24, .055], C, bevel=.15)], at=[0, YR+.115, .110], rotate=[-(90-An), 0, 0], mirror=None)], mirror="z"), box("ridge_beam", [0, YR-.03, 0], [2*X, .20, .20], OAK_D, rotate=[45, 0, 0]), box("sole", [0, YR+.125, 0], [2*X, .085, .30], CL, bevel=.12)]
    cap[0]["children"][0].pop("mirror"); yb = YR+.165
    # the bodies of the two beasts are the two strands
    a, yc, Xs = .235, yb+.285, .69; f = lambda x: yc-a*math.cos(math.pi*3*(x+Xs)/(2*Xs)); xs = np.linspace(-Xs, Xs, 25); r = .068
    A_ = [(x, f(x), r) for x in xs]; B_ = [(-x, f(x), r) for x in xs]; Rg = [(.185*math.cos(q), yc+.185*math.sin(q), .050) for q in np.linspace(.3, 2*math.pi+.3, 19)]; Rg[-1] = Rg[0]
    half = lambda n, sg: ribbons(n, [A_, B_, Rg], lambda u, v, h: (u, v, h), CL, [box("planed", [0, 1, sg*.028], [9, 9, .082], CL)], gap=.24, flip=sg < 0, soft=.012)
    knot = grp("knot", [half("front", 1), half("back", -1)])
    # one beast in profile, a plank carved on both faces
    y = lambda q: yb+q; m2 = lambda n, pts, c=C, bl=.02, **k: spl(n, [(x, y(q), 0, w) for x, q, w in pts], c, bl, **k)
    body = [m2("neck", [(.60, .055, .058), (.74, .062, .078), (.865, .125, .092), (.875, .250, .084), (.835, .365, .086), (.875, .475, .100)]), m2("nape", [(.62, .515, .056), (.72, .53, .066), (.83, .49, .086)]),
            m2("skull", [(.875, .500, .108), (.955, .530, .092)]), m2("snout", [(.96, .535, .080), (1.055, .545, .060), (1.125, .580, .050), (1.150, .635, .034), (1.115, .665, .022)]), m2("jaw", [(.925, .435, .066), (1.01, .395, .050), (1.090, .375, .042), (1.150, .400, .030), (1.150, .440, .020)], bl=.012),
            m2("foot", [(.88, .115, .085), (.985, .080, .070), (1.075, .045, .068), (1.130, .040, .060)]), m2("spur", [(.950, .12, .040), (1.01, .185, .026), (1.055, .215, .012)], bl=.012),
            m2("ear", [(.865, .570, .056), (.800, .640, .044), (.725, .670, .016)], bl=.010), m2("crest", [(.90, .600, .045), (.885, .690, .034), (.830, .745, .014)], CL, .008)]
    gape = m2("gape", [(.965, .470, .018), (1.06, .462, .040), (1.20, .500, .070)], DK, .004, mode="sub")
    F = Skin2(body); g = lambda n, pts, w=.0125: groove(n, F, front, [(px, y(q)) for px, q in pts], w, DK, .012, mirror="z")
    k = 11; bead = [ball(f"bead{i}", [x_, y(q), T/2], [.044, .044, .030], CL, mirror="z") for i, (x_, q) in enumerate(((.700, .066), (.775, .085), (.835, .135), (.862, .205), (.853, .280), (.838, .352)))]
    deep = lambda n, pts, w=.014: spl(n, [(px, y(q), T/2+.004, w) for px, q in pts], DK, .002, mode="sub", mirror="z")
    cuts = [deep("line_in", [(.70, .112), (.79, .145), (.815, .225), (.795, .325), (.790, .43)]), deep("line_out", [(.72, .010), (.85, .045), (.925, .130), (.925, .25), (.895, .345), (.905, .405)]), deep("lip", [(1.13, .625), (1.09, .568), (1.02, .510), (.945, .490), (.920, .455), (.955, .418)], .010), deep("claw1", [(1.06, .100), (1.090, .050), (1.080, -.01)], .012), deep("claw2", [(1.115, .090), (1.145, .045), (1.135, -.01)], .012), deep("ear_line", [(.855, .580), (.805, .628), (.755, .655)], .014)]
    eye_ = [cyl("socket", [.905, y(.548), T/2], .050, .05, DK, axis="z", mode="sub", mirror="z"), cyl("ring", [.905, y(.548), T/2-.004], .039, .042, CL, axis="z", round=.3, mirror="z"), cyl("ring_in", [.905, y(.548), T/2+.012], .023, .030, DK, axis="z", mode="sub", mirror="z"), ball("ball", [.905, y(.548), T/2+.004], [.030, .030, .036], CL, mirror="z")]
    beast = grp("beast", [grp("plank", [*body, gape, box("faces", [0, 1, 0], [9, 9, T], C, mode="intersect", blend=.018)]), *cuts, *eye_, *bead, grp("fangs", [spl("up", [(1.075, y(.520), 0, .024), (1.080, y(.478), 0, .017), (1.075, y(.450), 0, .010)], PALE), spl("low", [(1.050, y(.405), 0, .024), (1.058, y(.440), 0, .016), (1.060, y(.462), 0, .010)], PALE)])], mirror="x")
    about = ("Mass: a strip of roof with leaf-shaped shingles on both sides under a ridge cap, and an openwork crest standing on it. The two beasts look outward; their bodies are the two strands of the interlace, which pass over and under each other and through the ring in the middle, on the front and, the other way round, on the back. "
             "Cut: open jaws, eye rings, neck lines, claws. Repeats: shingle rows. Beasts and roof mirrored in x and z. The ends at x +-1.2 are flat: copies stand side by side at 2.4 m.")
    return about, tags("cresting", ["ridge cresting", "roof crest", "dragon roof", "viking roof", "openwork crest", "ridge ornament"], "roof", {"Wood": {"material": "oak", "finish": ["carved"]}, "Shingles": {"material": "lumber", "condition": ["weathered"]}}, depicts="dragon", style=["dragon"], setting=["town", "palace"]), \
        [L("Wood", [*cap, knot, beast], .7), L("Shingles", [slope_], .8)]


def beam_head_dragon():
    C, CL, G, E, IV = OAK, OAK_L, "#3a2316", "#b98a56", "#dcc8a0"; HW_ = .165
    NP = [(-.25, -.44, .215), (.035, -.20, .215), (.250, .05, .208), (.375, .28, .196), (.445, .49, .180), (.50, .62, .165)]
    pth = Path(NP); (ya, za), (yb, zb), (yc_, zc_) = [pth.at(d)[:2] for d in (.22, .52, pth.len-.27)]          # the square beam: a ring sector through three points of the neck line
    M2 = np.array([[yb-ya, zb-za], [yc_-ya, zc_-za]])*2; oy, oz = np.linalg.solve(M2, [yb**2+zb**2-ya**2-za**2, yc_**2+zc_**2-ya**2-za**2]); RN = math.hypot(ya-oy, za-oz)
    beam_ = grp("square_beam", [cyl("o", [0, oy, oz], RN+.200, 1, C, axis="x"), cyl("i", [0, oy, oz], RN-.200, 2, C, axis="x", mode="sub"), box("stretch", [0, oy+2, (zc_-.8)/2], [2, 4, zc_+.8], C, mode="intersect")])
    neck = grp("Neck", [spl("sweep", [(0, *q) for q in NP], C), beam_, box("sides", [0, 0, 0], [2*HW_, 9, 9], C, mode="intersect", blend=.02)])
    path = Path(NP); d0 = next(d for d in np.linspace(0, 1, 101) if path.at(d)[1] > -.105); d1 = path.len-.30; face_x = HW_-.034
    well = grp("panel", [spl("well", [(HW_, *path.at(d)[:2], .137) for d in np.linspace(d0+.11, d1-.12, 6)], G), box("depth", [2+face_x, 0, 0], [4, 9, 9], G, mode="intersect")], mirror="x", mode="sub")
    def wn(s, t):
        q = path.off(d0+(d1-d0)*t, -s*.122); return (q[1], q[0])
    kn = grp("neck_knot", [ribbons("k", chain(2, wn, .0265, a=.82, ring=.74), lambda u, v, h: (face_x-.003+h, v, u), CL, [box("plane", [HW_-.002-.5, 0, 0], [1, 9, 9], CL)])], mirror="x")
    skull = [ball("cranium", [0, .575, .57], [.39, .32, .44], C, blend=.05), spl("snout", [(0, .585, .66, .130), (0, .560, .84, .108), (0, .545, 1.02, .096)], C, .05), box("upper_jaw", [0, .510, .87], [.27, .12, .46], C, round=.6, blend=.04),
             ball("cheek", [.115, .415, .52], [.22, .37, .32], C, blend=.04, **M), spl("jawbone", [(.125, .330, .52, .085), (.115, .200, .69, .066), (.092, .105, .87, .056), (.050, .070, 1.01, .056)], C, .03, **M),
             box("jaw_floor", [0, .135, .82], [.20, .08, .40], C, round=.5, blend=.03, rotate=[20, 0, 0]), box("maw", [0, .33, .76], [.225, .34, .36], C, round=.5, blend=.03)]
    nose = [ball("nose", [0, .605, 1.045], [.225, .165, .17], C, blend=.025), ball("wing", [.082, .605, 1.045], [.130, .130, .155], C, blend=.018, **M)]
    F = Skin2(skull); Fn = Skin2(skull+nose); sd = side()
    mouth = grp("mouth", [cyl("corner", [0, .375, .645], .052, 1.4, G, axis="x"), box("roof", [0, .395, .97], [1.4, .10, .68], G, rotate=[-6, 0, 0]), box("mid", [0, .335, .98], [1.4, .13, .66], G, rotate=[9, 0, 0]), box("floor", [0, .280, .97], [1.4, .10, .70], G, rotate=[21, 0, 0])], mode="sub", blend=.012)
    up_l = [(0, .495, 1.120), (.075, .490, 1.100), (.120, .495, 1.02), (.132, .478, .92), (.140, .468, .82), (.155, .452, .72), (.178, .410, .620), (.180, .345, .595), (.160, .268, .665), (.142, .200, .775), (.120, .150, .90), (.075, .120, 1.02), (0, .118, 1.065)]
    lip = [spl("lip", [(*p, r) for p, r in zip(up_l, (.024, .024, .023, .022, .023, .025, .028, .028, .025, .022, .021, .021, .021))], CL, .008, **M)]
    fang = lambda n, p: spl(n, p, IV, 0, **M)
    teeth = [fang("fang_up", [(.090, .505, 1.060, .034), (.094, .420, 1.078, .027), (.092, .335, 1.060, .010)]), fang("fang_up2", [(.118, .495, .960, .028), (.120, .425, .968, .021), (.118, .370, .955, .010)]), fang("incisor", [(.030, .50, 1.105, .022), (.030, .44, 1.112, .017), (.030, .405, 1.105, .010)]),
             fang("fang_low", [(.080, .095, 1.005, .034), (.084, .195, 1.035, .027), (.083, .275, 1.025, .010)]), fang("fang_low2", [(.108, .140, .905, .026), (.110, .215, .925, .020), (.110, .265, .920, .010)]), fang("incisor_low", [(.028, .105, 1.040, .021), (.028, .165, 1.052, .016), (.028, .195, 1.048, .010)]),
             *[ball(f"molar_up{i}", [.132+.005*i, .448-.006*i, .880-.068*i], [.042, .080, .058], IV, **M) for i in range(3)], *[ball(f"molar_low{i}", [.118+.010*i, .185+.026*i, .845-.062*i], [.042, .080, .058], IV, **M) for i in range(3)]]
    tongue = [spl("tongue", [(0, .270, .62, .058), (0, .215, .78, .058), (0, .190, .92, .046), (0, .235, 1.02, .030), (0, .290, 1.045, .014)], "#7a3b2a"), box("tongue_line", [0, .28, .84], [.012, .12, .30], G, mode="sub", rotate=[12, 0, 0])]
    v = look((.155, .615, .700), 66, 8); ec, en = on(F, v, (0, 0)); ang = frame(en, (0, 1, 0)); at = lambda d: R(ec+en*d)
    rng = lambda n, ro, ri, d0, th, c: grp(n, [grp("t", [cyl("o", [0, 0, 0], ro, th, c, axis="z", round=.5), cyl("i", [0, 0, 0], ri, 1, c, axis="z", mode="sub")], at=at(d0), rotate=ang)], mirror="x")
    eyes = [ball("socket", at(.012), [.185, .165, .10], G, mode="sub", blend=.012, rotate=ang, **M), rng("lid_ring", .080, .052, -.006, .055, CL), ball("eyeball", at(-.026), .108, E, **M), grp("pupil", [cyl("p", [0, 0, 0], .017, .06, G, axis="z")], at=at(.035), rotate=ang, mode="sub", **M),
            lay("brow", F, v, [(-.150, .020), (-.095, .095), (-.010, .118), (.075, .095), (.140, .020), (.165, -.060)], [.014, .026, .034, .034, .028, .013], .010, CL, .008, **M)]
    ear = grp("ear", [spl("shell", [(0, -.05, 0, .050), (0, .035, 0, .062), (0, .105, -.004, .048), (0, .185, 0, .012)], C, .0), spl("cup", [(0, .01, .056, .022), (0, .055, .058, .038), (0, .118, .038, .020)], G, .006, mode="sub")], at=[.130, .705, .455], rotate=[-58, 34, -26], blend=.015, **M)
    vol = [volute("cheek_volute", F, sd, (.520, .395), .098, CL, G, .055, 1.6, .015, 200, sink=.014, **M)]
    band_ = lambda n, pts, w: lay(n, F, sd, pts, w, .003, CL, .006, **M)
    swirl = [band_("jaw_band", [(.605, .335), (.625, .255), (.700, .180), (.800, .125), (.900, .090)], [.014, .022, .022, .018, .011]), band_("cheek_band", [(.440, .330), (.460, .245), (.545, .220), (.590, .270)], [.012, .024, .026, .012]), band_("snout_band", [(.655, .500), (.760, .528), (.880, .525), (.960, .560), (.975, .610)], [.012, .021, .022, .020, .011]),
             band_("temple_band", [(.430, .440), (.420, .540), (.455, .630), (.520, .665)], [.012, .022, .022, .011])]
    cuts = [*[groove(f"snout_fold{i}", Fn, sd, [(z, .645), (z+.020, .605), (z+.005, .570)], .011, G, .011, **M) for i, z in enumerate((.850, .905))], ball("nostril", [.092, .622, 1.105], [.076, .072, .09], G, mode="sub", blend=.008, **M), spl("nostril_rim", [(.050, .640, 1.105, .012), (.085, .675, 1.090, .017), (.128, .655, 1.075, .017), (.142, .610, 1.075, .012)], CL, .006, **M),
            *[groove(f"crown{i}", F, over, [(.045*i, .74), (.055*i, .60), (.050*i, .44)], .012, G, .012, **(M if i else {})) for i in (0, 1)]]
    collar = grp("collar", [spl("roll", [(HW_+.002, *path.off(path.len-.27, q), .024) for q in (-.175, -.09, .0, .09, .18)], CL, 0, **M)])
    ridge_ = [spl("back_ridge", [(0, *path.off(d, .0)[:2], .035) for d in (0, 1)], C)][:0]
    y0 = .363; solid = [neck, well, kn, *skull, *nose, mouth, *lip, *eyes, *teeth, *tongue, *vol, *swirl, *cuts, ear, collar, box("flat_back", [0, 0, -1.26], [4, 4, 2], C, mode="sub")]
    about = ("The carved end of a roof beam, square and flat at the back, arching up and over into a beast's head. Mass: a swept neck planed flat on both sides; cranium, long snout, cheek and jawbones blended as one timber, mirrored. Cut: open mouth as one wedge with a round corner, eye sockets, nostrils, snout folds, a sunk field on the neck. "
             "Carved: a ring chain of flat strands crossing over and under on each side of the neck, a volute and bands on the cheek. Added: ringed ball eyes, brow, small ears, lip, fangs, molars, tongue.")
    return about, tags("carving", ["dragon head", "dragon beam", "beam end", "viking dragon", "carved beam", "wolf head"], "wall", {"Wood": {"material": "oak", "finish": ["carved"]}}, depicts="dragon", style=["dragon"], setting=["town", "palace"]), [L("Wood", [grp("Dragon", solid, at=[0, y0, .26])], .65)]


# ================================================================ Maori whale rider
def statue_whale_rider():
    from ex08 import statue_whale_rider as old
    W, WD, WM, WL = MW, MWD, MWM, MWL
    _, tg, layers = old(); wood = [x for x in layers[0]["shapes"] if x["name"] not in ("flukes", "Rider")]; shell = [x for x in layers[1]["shapes"] if "Face" not in x["name"]]
    vein = lambda n, pts: spl(n, [(*q, .040, .012) for q in pts], WD, .002, mode="sub", mirror="x")
    fl = grp("flukes", [grp("flat", [ball("root", [0, .035, 0], [.17, .22, .10], W, blend=.03), grp("lobes", [grp("l", [almond("blade", [0, .20, 0], .100, .270, .072, W, round=.35)], rotate=[0, 0, -58])], mirror="x", blend=.02), vein("vein", [(.035, .03), (.16, .125), (.29, .185), (.385, .215)]), vein("vein2", [(.05, -.005), (.17, .070), (.30, .140)])], rotate=[-90, -90, 0])], at=[-.665, .665, 0], rotate=[0, 0, -42])
    # rider: twice its size, facing +z, straddling a back whose top is at y .86
    y0, f = 1.47, .64
    base = [ball("skull", [0, .54, 0], [.90, 1.20, .84], W), box("jaw_block", [0, .33, .04], [.70, .62, .70], W, round=.5, blend=.12)]
    v = lambda u, y: round_y(0)(math.degrees(u/.42), y); H, eyes = whakairo_face(base, v, g=.0175, wide=1.30, pitch=.070, tongue=(.24, .22), fine=False); s = Skin(base, v)
    H += [s.cut("cheek_scroll", [(.42, .70), (.46, .58)]+spiral(.57, .40, .140, .02, 1.9, 150, -1), .020), s.cut("fore1", smooth([(0, .80), (.12, .865), (.26, .90), (.42, .875)], 3), .019), s.cut("fore2", smooth([(0, .90), (.12, .960), (.25, .985), (.40, .955)], 3), .019),
          ball("topknot", [0, 1.20, -.08], [.36, .38, .36], WL, blend=.02), cyl("tie", [0, 1.075, -.06], .175, .080, WM, round=.5), box("comb_lines", [0, 1.24, -.08], [.02, .5, .8], WD, mode="seam", blend=.018, repeat=lin(3, 1, 1, .095, 0, 0)),
          grp("comb", [box("plate", [0, 0, 0], [.26, .30, .055], WL, round=.3), box("teeth", [0, -.10, 0], [.018, .2, .2], WD, mode="sub", repeat=lin(4, 1, 1, .055))], at=[0, 1.27, -.26], rotate=[-20, 0, 0]), box("ear", [.445, .54, -.06], [.13, .34, .20], W, round=.6, blend=.02, **M), s.cut("back_scroll", [(math.pi*.42-u, y) for u, y in [(.06, .10), (.06, .40)]+spiral(.26, .56, .20, .02, 2.0, 180, -1)], .020)]
    torso = [ball("chest", [0, 1.350, .0], [.66, .44, .42], W), ball("belly", [0, 1.14, .05], [.50, .50, .46], W, blend=.07), ball("hips", [0, .945, -.02], [.60, .34, .46], W, blend=.06), spl("neck", [(0, 1.40, 0, .175), (0, 1.58, .02, .185)], W, .05), ball("buttock", [.155, .90, -.14], [.32, .32, .30], W, blend=.04, **M)]
    leg = [spl("thigh", [(.150, .960, .0, .150), (.330, .950, .16, .165), (.480, .845, .30, .128)], W, .03, **M), spl("shin", [(.490, .830, .30, .118), (.545, .640, .20, .116), (.545, .430, .10, .082)], W, .012, **M), ball("foot", [.560, .355, .175], [.17, .15, .34], W, blend=.012, rotate=[8, 0, 0], **M)]
    arm = [spl("arm", [(.25, 1.460, -.01, .120), (.395, 1.420, .0, .130), (.480, 1.290, .06, .108), (.470, 1.165, .15, .092)], W, .02, **M), spl("forearm", [(.470, 1.160, .15, .092), (.385, 1.075, .345, .080), (.250, .960, .520, .064)], W, .006, **M), ball("hand", [.225, .925, .545], [.18, .115, .18], W, blend=.012, **M)]
    fin = [spl(f"finger{i}", [(.225+dx*.4, .930, .58+dz*.3, .038), (.225+dx, .925-.05*abs(dx)*4, .665+dz, .034), (.225+dx*1.35, .885-.05*abs(dx)*5, .740+dz, .026)], WL, .004, **M) for i, (dx, dz) in enumerate(((-.075, .0), (.012, .015), (.10, -.03)))]
    B = torso+leg+arm; Ks = Skin(B, view([.42, 1.38, .02], 55, 14)); Kb = Skin(B, view([.165, .92, -.14], 180-18, 0)); Kc = Skin(torso, view([0, 0, 0])); k = Skin(B, view([0, 0, 0]))
    sp = lambda K, n, r, a, h, g=.0155, turns=1.5: K.cut(n, [p[:2] for p in double(0, 0, r, turns, a, h, g, per=10)], g, off=.001)
    Fa = Skin2(arm[:1]); fa = wrap([(.395, 1.420, 0), (.480, 1.290, .06), (.470, 1.165, .15)], up=(0, 0, 1)); Fl = Skin2(leg[1:2]); sh = wrap([(.490, .83, .30), (.545, .64, .20), (.545, .43, .10)], up=(0, 0, 1))
    marks = [lay("thigh_spiral", Skin2(leg[:1]), look((.40, .905, .17), 74, 14), [p[:2] for p in double(0, 0, .112, 1.45, 100, 1, .015, per=10)], .015, .001, WD, mode="sub", **M), sp(Ks, "shoulder_spiral", .108, 60, -1, .0135), sp(Kb, "seat_spiral", .120, 80, 1, .014), *[Kc.cut(f"rib{i}", [(.045, 1.320+.060*i), (.13, 1.330+.060*i), (.22, 1.385+.050*i)], .0145) for i in range(2)],
             *[lay(f"shin_band{i}", Fl, sh, [(t, a) for a in range(0, 400, 40)], .015, .002, WD, mode="sub", **M) for i, t in enumerate((.42, .56, .70))], *[lay(f"arm_band{i}", Fa, fa, [(t, a) for a in range(0, 400, 40)], .014, .002, WD, mode="sub", **M) for i, t in enumerate((.70, .84))],
             *[k.cut(f"toe{i}", [(.530+.050*i, .425), (.528+.053*i, .375), (.526+.055*i, .325)], .013) for i in range(2)]]
    belt = [S("cylinder", "belt", [0, .990, -.02], [.625, .066, .490], WL, round=.45), box("apron", [0, .885, .235], [.26, .22, .10], WL, round=.3, rotate=[-14, 0, 0])]
    P = dict(at=[.02, .235, 0], rotate=[0, 90, 0], size=.5); hd = dict(at=[0, y0, .055], size=f)
    rider = grp("Rider", [*B, *fin, *marks, *belt, grp("Head", H, **hd)], **P); shell.append(grp("Rider_eyes", [grp("Eyes", eyes, **hd)], **P))
    about = ("Mass: a sperm whale carved from one log, head and body blended, tail stock curled up into broad pointed flukes, on a saddle over a plinth; an ancestor figure of the same wood sits astride, big head, barrel chest, thighs gripping the back, both hands flat on it. Cut: mouth line that rolls into a spiral, double spirals on flank, thighs, shoulders and seat, "
             "scrolls on cheeks, bands on arms and shins, veins in the flukes. Added: brow, nose, lips and tongue, topknot with comb, belt, three-fingered hands, flippers, koru waves; paua shell eyes. Mirror z.")
    return about, tg, [{**layers[0], "shapes": wood+[fl, rider]}, {**layers[1], "shapes": shell}]


K, N = "korean/architecture/", "norse/architecture/"
TYPES = {"bridge_covered": K+"bridges", "beam_head_dragon": N+"carvings", "cresting_dragons": N+"roofs", "door_arched_carved": N+"doors", "portal_carved": N+"doors", "statue_whale_rider": "maori/props/statues"}
NUM = {"beam_head_dragon": "c02", "statue_whale_rider": "c02"}
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes")
