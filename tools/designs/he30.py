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
from he03 import resample, weave
from he02 import spiral, smooth
OAK, OAK_L, OAK_D, DK = "#8a5836", "#a8713f", "#6e4429", "#40281a"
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
def ribbons(n, paths, put, c, clip, gap=.34, sink=0, soft=.004, step=None):
    """paths: [[(x, y, r), ...]] (first == last: closed). put(x, y, h) -> 3D, h above the ground. clip: intersect shapes that plane the strands flat on top."""
    P = []
    for p in paths:
        q, s = resample([tuple(x) for x in p], step or 1.5*min(x[2] for x in p)); P.append((q, s))
    X, along = crossings(P); at = lambda i, s: np.array([np.interp(s, P[i][1], P[i][0][:, k]) for k in range(3)])
    def seg(i, a, b, g, nm):
        closed = np.linalg.norm(P[i][0][0, :2]-P[i][0][-1, :2]) < 1e-6; ln = P[i][1][-1]; f = lambda s: s % ln if closed else min(max(s, 0), ln)
        q = [at(i, f(s)) for s in np.linspace(a, b, 4)]; return spl(nm, [(*put(x, y, -sink*r), r+g) for x, y, r in q], c if g == 0 else DK)
    main = [spl(f"{n}{i}", [(*put(x, y, -sink*r), r) for x, y, r in q], c) for i, (q, _) in enumerate(P)]; cuts, tops = [], []
    for m, (i, s, j, t, sin, up) in enumerate(X):
        o, so, u, su = (i, s, j, t) if up else (j, t, i, s); ro, ru = at(o, so)[2], at(u, su)[2]; g = gap*ro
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
    mid = gabled("mid", 2.50, 2.00, 1.32, yk(X1)+2.55, .24, .235, xw=X1, k=.86); sd = gabled("side", 4.92-XS, 1.78, 1.10, yk(X2)+2.20, .24, .235, x0=.0, xw=X2-XS, k=.78)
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
        [L("Stone", stone, .9), L("Wood", wood, .7), L("Tile", [*tiles(mid), s_(tiles(sd))], .7), L("Plaster", [*mid["plaster"], s_(sd["plaster"])], .9)]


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
    zt = h-.006; knot = ribbons("knot", chain(4, warp, .034, a=.80, ring=.68), lambda x, y, q: (x, y, zt-.024+q), OAK_L, [box("plane", [0, 1, zt-.5], [4, 4, 1], OAK_L)])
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


K, N = "korean/architecture/", "norse/architecture/"
TYPES = {"bridge_covered": K+"bridges", "beam_head_dragon": N+"carvings", "cresting_dragons": N+"roofs", "door_arched_carved": N+"doors", "portal_carved": N+"doors", "statue_whale_rider": "maori/props/statues"}
NUM = {"beam_head_dragon": "c02", "statue_whale_rider": "c02"}
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes")
