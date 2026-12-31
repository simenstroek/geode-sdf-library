"""Grow sheet 27, rows 7-8: small creatures, a pangolin and three primates. python tools/designs/gr_27d.py [id ...]
Small things are designed in millimetres, the four big ones in decimetres; a group scales them to life size."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from animal_kit import patches, inflate
from beasts import Hide, A, curve, unit, look, front, side
from he01 import R, rot, euler
from ev2_b36 import B, T, M, eye
from gr_16a import done
OUT.clear()


# ---------------------------------------------------------------- staging
def extent(shapes, Mx=np.eye(3), o=np.zeros(3), f=1.):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for x in shapes:
        if x.get("mode", "add") != "add": continue
        if "points" in x:
            c = curve(x["points"], 6); q = (c[:, :3]*f) @ Mx.T+o; r = c[:, 3:]*f; a, b = (q-r).min(0), (q+r).max(0)
        elif "from" in x:
            q = (A([x["from"], x["to"]])*f) @ Mx.T+o; r = x["radius"]*f; a, b = q.min(0)-r, q.max(0)+r
        else:
            at = Mx @ (A(x.get("at", (0, 0, 0)))*f)+o; Tm = Mx @ rot(x["rotate"]) if "rotate" in x else Mx
            if "children" in x: a, b = extent(x["children"], Tm, at, f*x.get("size", 1))
            elif x["brush"] == "lathe":
                pr = A(x["profile"]); r = pr[:, 0].max()*f; a, b = at+[-r, pr[0, 1]*f, -r], at+[r, pr[-1, 1]*f, r]
            else: e = np.linalg.norm(Tm*(A(x["size"])/2*f), axis=1); a, b = at-e, at+e
        if x.get("mirror") == "x": a, b = np.minimum(a, b*[-1, 1, 1]), np.maximum(b, a*[-1, 1, 1])
        lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi

def stage(layers, K=.001, wall=False):
    """layers: [(name, material, shapes, extra kwargs)] in design units -> layers standing on y 0, centred (wall: back on z 0)."""
    lo, hi = zip(*[extent(l[2]) for l in layers]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -lo[2] if wall else -(lo[2]+hi[2])/2])
    return [layer(n, m, [grp(n, [grp("m", s, at=R(off))], size=K)], **k) for n, m, s, k in layers]

def turned(n, shapes, yaw): return grp(n, shapes, rotate=[0, yaw, 0])
def E(n, at, size, c, **k): return ball(n, R(at), R(size), c, **k)
def leg(n, pts, r, c, **k):
    """jointed leg: straight stretches, one radius per point"""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        out.append(rod(f"{n}{i}", a, b, r[i] if isinstance(r, (list, tuple)) else r, c, round_=1, **k))
    return out


# ---------------------------------------------------------------- daddy long legs
@piece("daddy_long_legs")
def daddy():
    # leg span 13 cm, body 15 mm, legs 2.6 mm thick
    br, lg, dk = "#b8946c", "#a37f5c", "#4a3526"
    body = [E("abdomen", (0, 27.5, -6), (13, 12, 16), br), E("front", (0, 26.5, 3.5), (9, 8.5, 10), br, blend=1.5),
            E("saddle", (0, 32.5, -5), (6.5, 3.5, 12), "#d2b48a", blend=.8), E("eyeknob", (0, 30, 3.5), (3, 3, 3), br, blend=1)]
    for i, z in enumerate((-7.5, -4.5, -1.5)): body.append(rod(f"groove{i}", (-7, 33.8, z-2), (7, 33.8, z-2), .6, br, mode="sub"))
    legs = []
    spec = (((3, 26, 5), (22, 44, 26), (40, 16, 44), (48, 1.6, 58)), ((3.5, 26, 2), (28, 46, 8), (52, 18, 14), (68, 1.6, 24)),
            ((3.5, 26, 0), (28, 45, -10), (52, 17, -14), (66, 1.6, -28)), ((3, 26, -2), (20, 43, -26), (36, 15, -44), (42, 1.6, -62)))
    for i, p in enumerate(spec):
        for sx in (1, -1):
            q = [(sx*x, y, z+(sx*2.5 if j else 0)) for j, (x, y, z) in enumerate(p)]
            legs += leg(f"l{i}{sx}", q, (1.5, 1.3, 1.2), lg) + [ball(f"k{i}{sx}", R(q[1]), 3.4, br)]
    palps = [*leg("palp", [(1.6, 25, 6), (3, 24, 11), (2.2, 19, 13)], 1.1, br, mirror="x")]
    eyes = [E("eye", (1.4, 31, 6.4), (2.2, 2.2, 2.2), "#141010", mirror="x")]
    return "Daddy long legs: small one-piece brown body carried high on eight very long jointed legs.", stage([("Horn", "horn", body+palps+legs, {}), ("Obsidian_eyes", "obsidian", eyes, {})])


# ---------------------------------------------------------------- butterfly and moth
def wing(n, pts, t, c, soft=1.2, **k):
    """flat wing from points (x out, forward), lying level"""
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
    return grp(n, [poly("p", pts if a > 0 else pts[::-1], -t/2, t/2, c, soft=soft)], rotate=[90, 0, 0], **k)
def inset(pts, d):
    c = A(pts).mean(0); return [tuple(A(p)+unit(c-A(p))*d) for p in pts]

@piece("blue_morpho_butterfly")
def morpho():
    # wingspan 14 cm, wings held in a shallow V, head to +z
    dk, blue, light, body_, wht = "#2b1c18", "#2286f0", "#62c2ff", "#3a2a24", "#e8eef4"
    fore = [(3, -1), (38, -2), (55, 8), (66, 27), (71, 40), (64, 46), (47, 43), (24, 30), (3, 11)]
    hind = [(3, 2), (3, -13), (12, -36), (26, -47), (40, -44), (50, -27), (47, -7), (32, 1)]
    fi = [(4, 1), (37, 1), (50, 9), (60, 26), (64, 39), (48, 38), (26, 26), (4, 9)]
    hi = [(4, -1), (5, -13), (14, -32), (26, -41), (37, -39), (44, -26), (42, -9), (30, -2)]
    rim = [wing("fore", fore, 1.6, dk, 2.5), wing("hind", hind, 1.6, dk, 3)]
    for i, p in enumerate(((17, -41), (27, -46.5), (37, -45), (45, -36), (49, -25), (48, -15))): rim.append(E(f"scallop{i}", (p[0], 0, p[1]), (7, 1.6, 7), dk))
    fill = [wing("fore_b", fi, 2.4, blue, 2.5), wing("hind_b", hi, 2.4, blue, 3)]
    glow = [wing("fore_l", [(5, 3), (27, 4), (44, 15), (48, 27), (30, 23), (5, 9)], 2.9, light, 4), wing("hind_l", [(5, -3), (7, -13), (20, -27), (32, -26), (34, -12), (26, -4)], 2.9, light, 4)]
    veins = [rod(f"v{i}", (a[0], 0, a[1]), (b[0], 0, b[1]), .8, "#143a70") for i, (a, b) in enumerate((((5, 7), (60, 37)), ((5, 6), (57, 22)), ((6, 4), (44, 7)), ((20, 14), (50, 36)), ((5, -3), (42, -15)), ((5, -5), (34, -36)), ((5, -6), (17, -33)), ((16, -9), (44, -25))))]
    veins = [grp("veins", [{**v, "from": [v["from"][0], s*1.2, v["from"][2]], "to": [v["to"][0], s*1.2, v["to"][2]], "name": v["name"]+str(s)} for v in veins for s in (1, -1)])]
    dots = [E(f"dot{i}", (x, 0, z), (d, 3.2, d), wht) for i, (x, z, d) in enumerate(((66, 41.5, 3.2), (62, 43.5, 2.4), (68, 35, 2.4), (57, 43, 1.8), (64, 27, 1.8)))]
    def half(n, sh): return grp(n, [grp("tilt", sh, rotate=[0, 0, 14])], at=[0, 12, 0], mirror="x")
    body = [E("thorax", (0, 11.5, 3), (7, 7, 13), body_), E("head", (0, 12, 12), (6, 5.5, 6), body_, blend=1), E("abdomen", (0, 10.5, -11), (5.5, 5.5, 22), body_, blend=2)]
    feel = leg("ant", [(1.5, 13, 14), (8, 19, 27), (13, 22, 36)], .75, dk, mirror="x") + [E("club", (13.4, 22.2, 36.8), (2.6, 2.6, 4), dk, rotate=[-20, 25, 0], mirror="x")]
    legs = []
    for i, (a, b, c) in enumerate(((6, 11, 15), (3, 1, 2), (0, -9, -13))):
        legs += leg(f"leg{i}", [(2, 9, a), (8, 9.5, b), (12, .9, c)], .9, body_, mirror="x")
    eyes = [E("eye", (2.4, 13.2, 13.4), (3, 3, 3), "#0e0a08", mirror="x")]
    return "Blue morpho butterfly: broad iridescent blue wings with dark scalloped edges and white tip spots, held in a shallow V over six legs.", stage([
        ("Silk_edges", "silk", [half("edges", rim+dots[:0]), *legs], {}), ("Silk_blue", "silk", [half("blue", fill)], dict(rough=.35, metal=.2)), ("Silk_shine", "silk", [half("shine", glow)], dict(rough=.3, metal=.25)),
        ("Silk_veins", "silk", [half("veins", veins)], {}), ("Silk_spots", "silk", [half("spots", dots)], {}), ("Felt_body", "felt", body+feel, {}), ("Obsidian_eyes", "obsidian", eyes, {})])

@piece("luna_moth")
def luna():
    # wingspan 11 cm, long hindwing tails
    green, edge, pale, rim_, wht = "#a9d49a", "#cfe6b4", "#e4dcc0", "#7a3f42", "#f2eee0"
    fore = [(3, 0), (24, -3), (42, 5), (55, 26), (52, 30), (36, 29), (18, 21), (3, 10)]
    hind = [(3, 2), (3, -14), (12, -28), (24, -28), (35, -17), (36, -4), (26, 1)]
    tail = [wing("t1", [(10, -24), (25, -25), (24, -40), (16, -41)], 1.3, green, 1), wing("t2", [(16, -38), (24, -38), (26, -53), (19, -54)], 1.3, green, 1), E("t_end", (23, 0, -55), (10, 1.3, 13), green, rotate=[0, -22, 0])]
    main = [wing("fore", fore, 1.5, green, 3), wing("hind", hind, 1.3, green, 5), *tail]
    lead = [spl("lead", [(3, 0, 10, 1.5), (18, 0, 21.3, 1.4), (36, 0, 29, 1.2), (52.5, 0, 29.6, .9), (55.3, 0, 26, .7)], rim_, curvature=1) if False else T("lead", [(3, 0, 10, 1.6), (18, 0, 21.5, 1.5), (36, 0, 29.2, 1.3), (52, 0, 29.8, 1.0)], rim_)]
    margin = [T("margin", [(55, 0, 25, .9), (42, 0, 5, .9), (24, 0, -3, .9)], edge), T("margin2", [(36, 0, -5, .9), (33, 0, -19, .9), (24, 0, -29, .9), (23.5, 0, -41, .9), (27, 0, -53, .9), (27, 0, -61, .9), (19, 0, -58, .9), (16, 0, -40, .9), (10, 0, -25, .9)], edge)]
    spots = []
    for n, x, z in (("a", 30, 19), ("b", 19, -13)):
        spots += [E(n+"_ring", (x, 0, z), (7.5, 2.2, 8.5), rim_), E(n+"_eye", (x, 0, z), (5.4, 2.7, 6.4), "#e3b23c"), E(n+"_core", (x+.3, 0, z-.4), (2.6, 3.2, 3.6), "#4a3a30")]
    def half(n, sh): return grp(n, [grp("tilt", sh, rotate=[0, 0, 12])], at=[0, 11, 0], mirror="x")
    body = [E("thorax", (0, 11, 4), (10, 9, 13), wht), E("head", (0, 11.5, 12), (6.5, 6, 6), wht, blend=1.5)]
    for i, (z, w) in enumerate(((-4, 8.8), (-9, 8.6), (-14, 7.6), (-18.5, 6), (-22, 4))): body.append(E(f"seg{i}", (0, 10.5, z), (w, w*.9, 8), wht, blend=2))
    ant = []
    for sx in (1, -1):
        ant.append(grp(f"feather{sx}", [E("leaf", (0, 0, 7.5), (7, 1.4, 15), "#a89a4c"), rod("stem", (0, .4, -1), (0, .4, 14), .8, "#7d6c34")] +
                       [rod(f"cut{i}", (0, 0, z), (sx*s*5, 0, z+3), .35, "#7d6c34", mode="sub") for i, z in enumerate((3, 6, 9)) for s in ()], at=[sx*2, 13.5, 14], rotate=[-24, sx*27, 0]))
    legs = []
    for i, (a, b, c) in enumerate(((7, 12, 16), (4, 3, 4), (1, -6, -9))):
        legs += leg(f"leg{i}", [(2.5, 8, a), (8, 8.5, b), (11, .9, c)], .9, rim_, mirror="x")
    eyes = [E("eye", (2.8, 12, 13.4), (2.6, 2.6, 2.6), "#151010", mirror="x")]
    return "Luna moth: pale green wings with a wine-red leading edge, four ringed eyespots and two long curling tails, a furry white body and feathery antennae.", stage([
        ("Silk_green", "silk", [half("wings", main)], {}), ("Silk_edges", "silk", [half("edges", lead+margin)], {}), ("Silk_spots", "silk", [half("spots", spots)], {}),
        ("Felt_white", "felt", body, {}), ("Felt_feathers", "felt", ant, {}), ("Horn", "horn", legs, {}), ("Obsidian_eyes", "obsidian", eyes, {})])


# ---------------------------------------------------------------- cocoon and chrysalis
@piece("cocoon")
def cocoon():
    # silk cocoon 4.6 cm long, lying
    c, th, loose = "#e8ddc6", "#f1e9d8", "#ddd3bd"
    mid = lambda g: E("egg", (0, 0, 0), (27+g, 25+g, 44+g), c)
    core = [mid(0)]
    bands = []
    for i, (rx, ry, rz, off) in enumerate(((62, 20, 0, -8), (118, -25, 0, 6), (90, 0, 0, 13), (40, 55, 0, -2), (135, -60, 0, -12), (75, -40, 30, 3), (100, 35, -20, -16), (55, -10, 60, 9), (90, 70, 10, 0))):
        m = rot((rx, ry, rz)); at = m @ A([0, 0, off])
        bands.append(grp(f"thread{i}", [mid(.5), box("slab", R(at), [80, 80, .55], th, rotate=[rx, ry, rz], mode="intersect")]))
    F = Hide(core); rng = np.random.default_rng(4); hairs_ = []
    for i in range(20):
        d = unit(rng.normal(size=3)); d[1] *= .5
        P_, N = F.hits([(d*60, -unit(d))]); p, n = P_[0], N[0]; t = unit(np.cross(n, rng.normal(size=3)))
        a = p; b = p+t*3+n*1.1; e = p+t*6+n*rng.uniform(.8, 2.2)
        hairs_.append(T(f"fibre{i}", [(*(a-n*.3), .3), (*b, .27), (*e, .25)], loose))
    up_ = lambda s: [grp("lie", s, rotate=[0, 128, 0], at=[0, 12.5, 0])]
    return "Silk cocoon: a cream oval wound in crossing threads with loose fibres standing off it.", stage([("Silk", "silk", up_(core), dict(hollow=True, rough=.85)), ("Silk_threads", "silk", up_(bands+hairs_), dict(rough=.6))]), {"mount": "surface"}

@piece("chrysalis")
def chrysalis():
    # monarch chrysalis 3 cm, hanging from its black stalk
    g, g2, gold, blk, wht = "#a3cc70", "#7ca64e", "#e2c344", "#2c261c", "#e9e5d6"
    prof = [[1.0, 0], [4.2, .9], [5.8, 3.5], [6.4, 7.5], [7.3, 12], [7.9, 17], [7.9, 20], [7.0, 22], [6.2, 24.5], [4.4, 27], [2.2, 28.6], [1.0, 29.2]]
    rad_ = lambda y: float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))
    body = [lathe("pod", [0, 0, 0], prof, g)]
    for i, y in enumerate((23.2, 25.0, 26.7)): body.append(torus(f"ring{i}", [0, y, 0], rad_(y)+.12, .34, g, mode="sub", blend=.3))
    on = lambda y, a, lift=0: ((rad_(y)+lift)*math.sin(math.radians(a)), y, (rad_(y)+lift)*math.cos(math.radians(a)))
    for n, pts in (("wingl", [(20.5, -75), (15, -48), (10, -15), (7.5, 12), (5, 24)]), ("wingr", [(20.5, 92), (14, 72), (10, 40), (7.5, 14)])):
        body.append(T(n, [(*on(y, a, .05), .45) for y, a in pts], g, mode="sub", blend=.3))
    band = [T("band_dark", [(*on(20.6, a, -.15), .65) for a in range(-105, 106, 30)], blk)]
    golds = [E(f"bead{i}", on(19.6, a, .1), (1.3, 1.3, 1.3), gold) for i, a in enumerate(range(-96, 97, 16))]
    for i, (y, a) in enumerate(((15.5, -55), (7.5, -32), (5, 5), (8.6, 52), (6, 58), (13, 80), (23.5, 30), (24.5, -35))):
        golds.append(E(f"dot{i}", on(y, a), (1.5, 1.6, 1.5), gold))
    stalk = [rod("cremaster", (0, 28.6, 0), (0, 33, 0), .8, blk, round_=1), E("tip", (0, 29.4, 0), (3, 2.2, 3), blk)]
    pad = [E("pad", (0, 33.6, 0), (4.6, 2.2, 4), wht), E("tuft", (1.6, 34.2, .4), (2.6, 1.6, 2.4), wht, blend=.6)]
    return "Chrysalis: a smooth green monarch pupa with a band of gold beads, gold dots and wing-case seams, hanging from a black stalk in a tuft of silk.", stage([
        ("Skin_green", "skin", body, dict(rough=.3, hollow=True)), ("Horn", "horn", band+stalk, {}), ("Horn_gold", "horn", golds, dict(rough=.25, metal=.6)), ("Silk", "silk", pad, {})]), {"mount": "ceiling"}


# ---------------------------------------------------------------- bees
YEL, BLK_, FUZ, WNG = "#d8a12c", "#35261a", "#96702f", "#cfd4d6"
def bee(n, at, rotate, legs=True, lite=False):
    """honey bee 16 mm, head to +z; returns (yellow, black, wings, eyes) groups"""
    g = lambda m, s: grp(m, s, at=R(at), rotate=list(rotate))
    y = [E("thorax", (0, .2, 1.2), (5.2, 5, 4.8), FUZ), E("s1", (0, 0, -2.2), (5, 4.7, 2.6), YEL), E("s3", (0, -.2, -5.6), (5.7, 5.3, 2.4), YEL), E("s5", (0, -.6, -8.6), (4.2, 3.9, 2.2), YEL)]
    k = [E("s2", (0, -.1, -3.9), (5.6, 5.2, 2.3), BLK_), E("s4", (0, -.4, -7.2), (5.1, 4.8, 2.1), BLK_), E("sting", (0, -.9, -9.7), (2.6, 2.4, 2.6), BLK_), E("waist", (0, 0, -.9), (2.6, 2.6, 2.4), BLK_), E("head", (0, 0, 4.6), (4.2, 3.8, 3.2), BLK_)]
    k += leg("feel", [(.8, 1.4, 5.4), (2.4, 3.2, 7.2), (3.6, 2.2, 9)], .55, BLK_, mirror="x")
    if legs:
        for i, (z0, z1) in enumerate(((2.8, 4.8), (1.4, 1.0), (.2, -3.2))): k += leg(f"leg{i}", [(1.1, -1.0, z0), (3.9, -1.3, z1), (4.6, -4.3, z1+.4)], .55, BLK_, mirror="x")
    w = [grp("wing", [E("oval", (0, 0, 0), (3.4, 6, 10), WNG), box("slab", [0, 0, 0], [6, 1.3 if lite else 1.0, 14], WNG, mode="intersect")], at=[2.6, 2.7, -3.8], rotate=[-6, -24, 12], mirror="x")]
    e = [E("eye", (1.55, .5, 5.2), (1.7, 2.6, 2), "#140e0a", mirror="x")]
    if lite:
        w = [grp("wing", [E("oval", (0, 0, 0), (2.4, 5, 8), "#a39c8c"), box("slab", [0, 0, 0], [5, 1.2, 12], "#a39c8c", mode="intersect")], at=[2.3, 2.6, -3.2], rotate=[-6, -30, 14], mirror="x")]
        y = [y[0], y[1], y[2]]; y[2] = E("s3", (0, -.2, -5.8), (5.7, 5.3, 2.8), YEL)
        k = [E("s2", (0, -.1, -3.9), (5.6, 5.2, 2.3), BLK_), E("s4", (0, -.5, -8), (4.6, 4.4, 3), BLK_), E("head", (0, 0, 4.4), (4.4, 4, 3.6), BLK_)]
    return g(n+"y", y), g(n+"k", k), g(n+"w", w), g(n+"e", e)

def bee_layers(bees, extra=()):
    y, k, w, e = (list(q) for q in zip(*bees))
    return [("Felt_yellow", "felt", y, {}), ("Felt_black", "felt", k, {}), ("Silk_wings", "silk", w, dict(rough=.3)), ("Obsidian_eyes", "obsidian", e, {})]

@piece("beehive")
def beehive():
    # young wild comb 7 x 8.5 cm with 6 mm cells, two bees on its right side
    wax, deep, lite = "#f2cd74", "#b87420", "#e2ae50"
    W, H = 60, 74
    slab = [E("outline", (0, 40, 0), (W, H, 34), wax), box("faces", [0, 40, 0], [70, 90, 13], wax, mode="intersect", round=.1)]
    p, rowh = 7.4, 7.4*math.sqrt(3)/2; rc = 6.3/math.sqrt(3)
    cells = []
    k = 0
    for j in range(-6, 7):
        y = 40+j*rowh
        for i in range(-5, 6):
            x = i*p+(p/2 if j % 2 else 0)
            if (x/(W/2-5.6))**2+((y-40)/(H/2-5.6))**2 > 1: continue
            cells.append(grp(f"c{k}", [S("polygon", "hex", [0, 0, 0], [2*rc, 5, 2*rc], deep, points=6, rotate=[90, 0, 0])], at=[x, y, 6], mode="sub")); k += 1
    back = [{**c, "name": c["name"]+"b", "at": [c["at"][0], c["at"][1], -6]} for c in cells]
    nib = [T("nib", [(0, 75, 0, 4.2), (1, 80, 0, 2.6), (0, 84, 0, 1.6)], lite)]
    bs = [bee("b0", (31, 55, 9), (-62, -18, 0)), bee("b1", (26, 24, 9), (-55, 22, 0))]
    return "Wild bee comb: an oval of hexagonal wax cells with a hanging nub at the top and two honey bees crawling on its side.", stage([("Wax", "wax", slab+cells+back+nib, {}), *bee_layers(bs)]), {"mount": "ceiling"}

@piece("swarm_of_bees")
def swarm():
    # clustered swarm 8 cm across, 5 cm high: every bee sits on the hidden mass of the cluster
    core = [E("heap", (0, 9, 0), (40, 30, 34), "#4a3218"), box("ground", [0, -20, 0], [90, 40, 90], "#5a4020", mode="sub")]
    F = Hide(core[:1]); bs = []; rng = np.random.default_rng(11)
    ring_ = [(a, el) for el, n, a0 in ((4, 11, 0), (30, 9, 17), (56, 6, 4), (82, 2, 40)) for a in (a0+360*i/n for i in range(n))]
    for i, (az, el) in enumerate(ring_):
        a, e = math.radians(az), math.radians(el); d = A([math.cos(e)*math.sin(a), math.sin(e), math.cos(e)*math.cos(a)])
        P_, N = F.hits([(A([0, 9, 0])+d*80, -d)]); p, nn = P_[0], N[0]
        down = unit(A([0, -1, 0])+nn*nn[1]) if abs(nn[1]) < .93 else unit(A([math.sin(a), 0, math.cos(a)]))
        yaw = math.radians(rng.uniform(-45, 45)); h = down*math.cos(yaw)+np.cross(nn, down)*math.sin(yaw); h = unit(h-nn*(h@nn))
        Mx = np.column_stack([np.cross(nn, h), nn, h]); at = p+nn*3.2
        if at[1] < 4.6: at[1] = 4.6
        bs.append(bee(f"b{i}", at, euler(Mx), lite=True))
    return "Swarm of honey bees clustered in a heap, striped bodies and clear wings crowding over one another.", stage([("Felt_heap", "felt", core, {}), *bee_layers(bs)[:3]])


# ---------------------------------------------------------------- slug
@piece("slug")
def slug():
    # garden slug 11 cm
    c, mant, sole, dk = "#a98260", "#b8936c", "#d6bc94", "#6e5238"
    body = [T("trunk", [(0, 7, 36, 7), (0, 9, 20, 10), (0, 8.5, 0, 9.5), (1, 7, -22, 8), (3, 4.5, -42, 5), (6, 2.6, -57, 2.4)], c, 4),
            E("mantle", (0, 13.5, 15), (17, 13, 38), mant, blend=2.5), E("head", (0, 8, 38), (13, 12, 17), c, blend=4),
            box("flat", [0, -20, 0], [80, 40, 160], c, mode="sub")]
    body.append(T("mantle_edge", [(-9.4, 8, 24, .7), (-9, 13, 6, .7), (0, 16, -5.5, .7), (9, 13, 6, .7), (9.4, 8, 24, .7)], dk, mode="sub", blend=.8))
    for i, x in enumerate((-4.5, 0, 4.5)):
        body.append(T(f"wrinkle{i}", [(x, 17.5-abs(x)*.45, -10, .6), (x*.85+1.5, 13.5-abs(x)*.3, -28, .6), (x*.5+3, 8.6-abs(x)*.2, -45, .5)], dk, mode="sub", blend=.8))
    foot_ = [T("sole", [(0, 1.8, 40, 4), (0, 1.8, 20, 9.6), (0, 1.8, -5, 9.4), (1.5, 1.6, -30, 7.4), (5, 1.3, -55, 2.6)], sole, 2), box("flat", [0, -20, 0], [80, 40, 160], sole, mode="sub")]
    horns = [T("stalk", [(3, 11, 42, 2.4), (6.5, 20, 49, 1.5), (9, 27, 53, 1.3)], c, 1.5, mirror="x"), ball("knob", [9.1, 27.6, 53.3], 3.8, dk, mirror="x"),
             T("feeler", [(3.5, 5, 44, 1.9), (6, 3.5, 51, 1.3), (7.5, 2.4, 55, 1.2)], c, 1, mirror="x")]
    return "Slug: a long brown body with a saddle-like mantle, wrinkled tapering tail, flat pale foot and two pairs of feelers, the upper ones tipped with eyes.", stage([
        ("Flesh", "flesh", body+horns, dict(rough=.28)), ("Flesh_foot", "flesh", foot_, dict(rough=.35))])


# ---------------------------------------------------------------- spider on web
@piece("spider_on_web")
def spiderweb():
    # orb web 17 cm, garden spider 7 cm over its legs
    silk, br, br2, cream, dk = "#d3d9de", "#a06a36", "#82532a", "#ead7a8", "#4c3220"
    C = A([0, 80, 0]); n = 14
    angs = [math.radians(90+360*i/n+(4 if i % 3 == 1 else -3 if i % 3 == 2 else 0)) for i in range(n)]
    lens = [80, 85, 90, 82, 92, 86, 90, 80, 92, 84, 90, 82, 92, 85]
    lens[n//2] = 80
    at = lambda i, r: (C[0]+r*math.cos(angs[i]), C[1]+r*math.sin(angs[i]), 0)
    web = [rod(f"ray{i}", tuple(C), at(i, lens[i]), 1.0, silk, round_=1) for i in range(n)]
    for j, r in enumerate((11, 21, 31, 41, 51, 61, 71)):
        web += [rod(f"thr{j}_{i}", at(i, r), at((i+1) % n, r), .9, silk, round_=1) for i in range(n)]
    abd = [E("abdomen", (0, 70, 8), (19, 25, 13), br)]
    ceph = [E("thorax", (0, 87, 7), (11, 12, 9), br2), E("face", (0, 94, 7), (8, 7, 7), br2, blend=1.5), E("waist", (0, 81, 7), (6, 6, 5), br2, blend=1)]
    marks = patches("cross", abd, [E("a", (0, 73, 14), (3.6, 15, 5), cream), E("b", (0, 74, 14), (11, 3.4, 5), cream), E("c", (4.6, 66, 14), (3, 3, 5), cream), E("d", (-4.6, 66, 14), (3, 3, 5), cream), E("e", (0, 62, 14), (4, 3, 5), cream)], cream, .25, blend=0)
    legs, joints = [], []
    spec = (((4, 91, 7), (15, 101, 12), (19, 116, 8), (17, 128, 1.5)), ((5, 89, 7), (20, 93, 13), (32, 102, 8), (40, 111, 1.5)),
            ((5, 85, 7), (20, 76, 12), (30, 66, 7), (37, 57, 1.5)), ((4, 82, 7), (15, 68, 14), (19, 50, 8), (25, 38, 1.5)))
    for i, p in enumerate(spec):
        for sx in (1, -1):
            q = [(sx*x, y, z) for x, y, z in p]
            legs += leg(f"l{i}{sx}", q, (2.2, 1.7, 1.2), br)
            joints += [ball(f"k{i}{sx}", R(q[1]), 5, br2), ball(f"j{i}{sx}", R(q[2]), 3.8, cream)]
    palps = leg("palp", [(2, 95, 8), (4, 101, 9), (2.5, 104, 8)], 1.4, br2, mirror="x")
    eyes = [E("eye", (1.7, 94.5, 10.6), (2.2, 2.2, 2), "#100b08", mirror="x"), E("eye2", (3.4, 92.5, 9.6), (1.4, 1.4, 1.4), "#100b08", mirror="x")]
    grow = lambda sh: [grp(sh[0]["name"]+"g", sh, at=[0, -80*.18, -7*.18], size=1.18)]
    abd, ceph, legs, palps, joints, eyes, marks = grow(abd), grow(ceph), grow(legs), grow(palps), [grow(joints[::2])[0], grow(joints[1::2])[0]], grow(eyes), grow([marks])[0]
    return "Garden spider on its orb web: round web of chunky spokes and rings, the spider at the middle with a pale cross on its back and eight banded legs spread on the threads.", stage([
        ("Silk", "silk", web, dict(rough=.4)), ("Horn", "horn", abd+ceph+legs+palps+joints[:1], {}), ("Horn_pale", "horn", [marks]+joints[1:], {}), ("Obsidian_eyes", "obsidian", eyes, {})], wall=True), {"mount": "wall"}


# ---------------------------------------------------------------- worm in soil
@piece("worm_in_soil")
def worm():
    # earthworm 22 cm long, 10 mm thick, on a 13 cm patch of soil
    pink, sad, soil, soil2 = "#c57c70", "#d59a84", "#4a3022", "#5c3d2a"
    pts = [(-52, 9.5, 14, 4.2), (-40, 10.5, 24, 5.4), (-20, 11, 22, 5.6), (-6, 11, 4, 5.6), (-2, 11, -17, 5.6), (13, 11, -28, 5.6), (30, 11, -22, 5.5), (32, 10.5, -6, 5.2), (22, 10, 7, 4.8), (24, 9.5, 21, 4.0), (37, 8.6, 29, 2.8)]
    pts = [(x*1.05, y, z*1.1, r) for x, y, z, r in pts]
    Q = curve(pts, 40); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]
    w = [T("body", pts, pink)]
    for i, d in enumerate(np.arange(8, s[-1]-4, 5.0)):
        if 44 < d < 68: continue
        p = np.array([np.interp(d, s, Q[:, k]) for k in range(4)]); q = np.array([np.interp(d+1, s, Q[:, k]) for k in range(4)]); t = unit(q[:3]-p[:3])
        m = np.column_stack([unit(np.cross([0, 1, 0], t)), t, np.cross(unit(np.cross([0, 1, 0], t)), t)])
        if np.linalg.det(m) < 0: m[:, 2] = -m[:, 2]
        w.append(torus(f"r{i}", list(R(p[:3])), float(p[3])+.35, .8, "#9d5a52", mode="sub", rotate=euler(m), blend=.3))
    sel = [(*[float(np.interp(d, s, Q[:, k])) for k in range(3)], float(np.interp(d, s, Q[:, 3]))+.55) for d in (46, 56, 66)]
    saddle = [T("saddle", sel, sad)]
    ground = [lathe("mound", [0, 0, 0], [[66, 0], [62, 2.5], [45, 5], [20, 6], [1, 6.3]], soil)]
    rng = np.random.default_rng(7)
    for i in range(44):
        a = rng.uniform(0, 2*math.pi); r = rng.uniform(40, 68) if i < 32 else rng.uniform(8, 42); d = rng.uniform(5, 11)
        ground.append(E(f"crumb{i}", (r*math.cos(a), max(d*.3, 6-.12*max(0, r-30)), r*math.sin(a)*.9), (d, d*.75, d*.9), soil2 if i % 3 == 0 else soil, rotate=[0, float(rng.uniform(0, 90)), float(rng.uniform(-20, 20))]))
    for i in range(11):
        a = i*2*math.pi/11+.3; d = float(rng.uniform(22, 34))
        ground.append(E(f"lump{i}", (60*math.cos(a), 1.5, 54*math.sin(a)), (d, 7, d*.8), soil, blend=3, rotate=[0, float(-math.degrees(a)), 0]))
    ground.append(box("flat", [0, -20, 0], [200, 40, 200], soil, mode="sub"))
    head = [E("tip", (pts[0][0]-2.2, 9.2, pts[0][2]-1.8), (5.5, 5.5, 5.5), pink)]
    wrap_ = [grp("worm", w+head)]
    return "Earthworm: a ringed pink body with a paler saddle lying in an S on a low patch of crumbly soil.", stage([("Skin", "skin", wrap_, dict(rough=.3)), ("Skin_saddle", "skin", saddle, dict(rough=.3)), ("Soil", "soil", ground, dict(rough=.95))])


# ---------------------------------------------------------------- caterpillar on leaf
@piece("caterpillar_on_leaf")
def caterpillar():
    # leaf 11 cm, monarch caterpillar 6.5 cm
    g, vein, ylw, blk, wht = "#5c9438", "#8dbb55", "#d9da62", "#23211a", "#eef0d8"
    leaf = [poly("blade", [(0, 56), (-13, 42), (-23, 18), (-24, -6), (-16, -28), (0, -42), (16, -28), (24, -6), (23, 18), (13, 42)], -1.1, 1.1, g, soft=5)]
    leaf = [grp("blade", leaf, rotate=[90, 0, 0])]
    veins = [rod("midrib", (0, 1.1, -52), (0, 1.1, 50), 1.3, vein, round_=1), rod("stalk", (0, 1.1, -40), (-2, 1.1, -64), 1.8, vein, round_=1)]
    for i, z in enumerate((-30, -17, -4, 9, 22, 34)):
        x = (14, 18, 19, 18, 14, 8)[i]
        veins.append(rod(f"v{i}", (0, 1.0, z), (x, 1.0, z+11), .7, vein, round_=1, mirror="x"))
    body = {ylw: [], blk: [], wht: []}
    n = 26; pat = (blk, ylw, wht, ylw)
    for i in range(n):
        t = i/(n-1); z = -30+62*t; x = -6+2.5*math.sin(t*3); d = 12.5*(1-.45*abs(2*t-1)**4); y = 2+d*.52+1.5
        c = pat[i % 4]
        body[c].append(E(f"s{i}", (x, y, z), (d, d*.96, 4.2 if c != wht else 3.4), c))
        if i % 3 == 1 and i < n-2: body[ylw].append(E(f"foot{i}", (x+d*.3, 3.0, z), (3.2, 4, 3.2), ylw, mirror=None)); body[ylw].append(E(f"footb{i}", (x-d*.3, 3.0, z), (3.2, 4, 3.2), ylw))
    hz = 34.5; hx = -6+2.5*math.sin(3)
    body[blk].append(E("head", (hx, 7.2, hz), (8, 8, 6), blk))
    body[blk].append(E("face", (hx, 6.8, hz+2.4), (4.6, 5, 2.6), ylw))
    for s in (1, -1):
        body[blk].append(T(f"fil{s}", [(hx+s*2, 10.5, hz-3, .9), (hx+s*5, 19, hz+2, .7), (hx+s*9, 21, hz+9, .65)], blk))
        body[blk].append(T(f"tail{s}", [(-5.7+s*2, 9, -28, .9), (-6+s*5, 14, -34, .65), (-6+s*7, 14.5, -39, .6)], blk))
    yaw = lambda n_, s: [turned(n_, s, 157)]
    return "Caterpillar on a leaf: a plump monarch caterpillar banded in black, yellow and white, with black feelers, crawling along a veined green leaf.", stage([
        ("Leaf", "leaf", yaw("leaf", leaf), {}), ("Leaf_veins", "leaf", yaw("veins", veins), {}),
        ("Skin_yellow", "skin", yaw("y", body[ylw]), {}), ("Skin_black", "skin", yaw("k", body[blk]), {}), ("Skin_white", "skin", yaw("w", body[wht]), {})])


# ---------------------------------------------------------------- ant with leaf
@piece("ant_with_leaf")
def ant():
    # leafcutter ant 16 mm with a cut leaf 14 mm held over its head
    red, dk, lg, green, vein = "#b0502c", "#4a3026", "#8c4028", "#6fb23e", "#b4d878"
    head = [E("head", (0, 6.6, 5.2), (4.4, 4.0, 4.0), red), E("lobe", (1.1, 7.6, 4.6), (2.6, 2.4, 2.6), red, blend=.6, mirror="x"), E("snout", (0, 5.8, 6.7), (3.0, 2.4, 2.4), red, blend=.8)]
    thorax = [T("thorax", [(0, 6.0, 3.4, .9), (0, 6.6, 1.6, 1.45), (0, 6.3, 0, 1.0), (0, 5.8, -1.4, 1.05)], red, .3), E("knot1", (0, 5.9, -2.6), (1.5, 2.1, 1.4), red, blend=.3), E("knot2", (0, 5.6, -3.9), (1.7, 2.0, 1.4), red, blend=.3),
              E("spine", (.8, 8.0, 1.6), (.7, 1.6, .7), red, blend=.4, mirror="x")]
    gaster = [E("gaster", (0, 5.3, -7.0), (4.4, 4.2, 5.8), dk, rotate=[-10, 0, 0])]
    for i, z in enumerate((-6.4, -8.1)): gaster.append(torus(f"g{i}", [0, 5.35, z], 2.15 if i == 0 else 1.9, .16, "#1f1410", axis="z", mode="sub", blend=.15))
    legs = []
    for i, p in enumerate((((.9, 5.8, 2.4), (3.6, 7.0, 4.6), (4.4, 3.0, 6.2), (5.6, .35, 8.0)), ((1.0, 5.8, 1.0), (4.6, 8.0, .6), (5.8, 3.2, .6), (7.4, .35, 1.2)), ((.9, 5.6, -.4), (4.0, 8.4, -3.8), (5.2, 3.4, -6.4), (6.6, .35, -10)))):
        for sx in (1, -1):
            q = [(sx*x, y, z+(sx*.7 if j > 1 else 0)) for j, (x, y, z) in enumerate(p)]
            legs += leg(f"l{i}{sx}", q, (.5, .4, .32), lg) + [ball(f"k{i}{sx}", R(q[1]), 1.05, red)]
    feel = leg("ant", [(1.0, 7.4, 6.8), (3.0, 10.0, 9.0), (3.8, 7.6, 11.6), (3.6, 6.2, 13)], .32, lg, mirror="x")
    jaw = [T("mandible", [(1.2, 5.2, 7.2, .6), (1.3, 4.9, 8.7, .45), (.15, 5.2, 9.1, .3)], dk, mirror="x")]
    # leaf: in the side plane, its stalk between the jaws; points (forward, up) from the stalk
    ol = [(0, 0), (3.4, 1.2), (5.6, 4.0), (5.8, 7.4), (4.0, 10.6), (.6, 13.4), (-3.0, 11.0), (-5.0, 7.8), (-5.0, 4.2), (-3.0, 1.4)]
    lf = [poly("blade", ol, -.3, .3, green, soft=.5)]
    cen = A([.3, 6.4])
    for i, (a, b) in enumerate(zip(ol[1:], ol[2:]+ol[:1])):
        a, b = A(a), A(b); d = b-a; nn = unit(A([d[1], -d[0]]))
        for j, t in enumerate((.3, .75)):
            q = a+d*t; tip = q+nn*.75+unit(d)*.6
            tri = [tuple(q-unit(d)*.8-nn*.3), tuple(q+unit(d)*.8-nn*.3), tuple(tip)]
            ar = sum(p[0]*r_[1]-r_[0]*p[1] for p, r_ in zip(tri, tri[1:]+tri[:1]))
            lf.append(poly(f"tooth{i}_{j}", tri if ar > 0 else tri[::-1], -.28, .28, green))
    vs = [rod("mid", (-.6, -1.2, 0), (.6, 12, 0), .34, vein, round_=1)]+[rod(f"v{i}{s}", (.1+.09*y, y, 0), (s*3.8+.1*y, y+2.6, 0), .2, vein, round_=1) for i, y in enumerate((2.2, 4.6, 7.0)) for s in (1, -1)]
    place = lambda n_, s: [grp(n_, [grp("plane", s, rotate=[0, -65, 0])], at=[0, 9.6, 8.6], rotate=[-6, 0, 0])]
    eyes = [E("eye", (2.0, 7.0, 6.2), (1.3, 1.5, 1.5), "#110c0a", mirror="x")]
    return "Leafcutter ant: red-brown ant with a large head and dark tail end, six jointed legs, elbowed feelers, carrying a toothed green leaf piece high in its jaws.", stage([
        ("Horn_red", "horn", head+thorax+legs+feel, {}), ("Horn_dark", "horn", gaster+jaw, dict(rough=.3)), ("Leaf", "leaf", place("leaf", lf)+[T("petiole", [(0, 5.1, 8.8, .32), (0, 7.4, 9.2, .3), (0, 9.6, 8.6, .3)], green)], {}), ("Leaf_veins", "leaf", place("veins", vs), {}), ("Obsidian_eyes", "obsidian", eyes, {})])


# ---------------------------------------------------------------- pangolin
@piece("pangolin")
def pangolin():
    # 1 m long, 36 cm high; design in decimetres
    skin_, under, s1, s2, claw = "#a8866f", "#c4a18a", "#c09a6e", "#a8825a", "#e2d2b0"
    spine = [(0, 1.45, 3.3, .52), (0, 1.9, 2.4, .78), (0, 2.25, 1.2, 1.1), (0, 2.45, -.2, 1.25), (0, 2.15, -1.5, 1.12), (.15, 1.45, -2.7, .78), (.55, .78, -3.7, .58), (1.25, .45, -4.5, .42), (2.0, .3, -4.6, .24)]
    body = [T("trunk", spine, skin_, .2)]
    head = [T("snout", [(0, 1.5, 3.1, .52), (0, 1.15, 3.9, .32), (0, .95, 4.55, .17)], under, .25), E("skull", (0, 1.55, 3.3), (1.05, .95, 1.15), skin_, blend=.3)]
    legs = []
    for sx, z in ((1, .1), (-1, -.1)):
        legs += [T(f"fleg{sx}", [(sx*.7, 1.9, 1.3+z, .55), (sx*1.02, 1.0, 1.55+z, .37), (sx*.98, .35, 1.85+z*2, .30)], skin_, .25),
                 T(f"hleg{sx}", [(sx*.75, 1.9, -1.3-z, .66), (sx*1.1, 1.0, -1.05-z, .46), (sx*1.05, .34, -1.3-z*2, .36)], skin_, .25),
                 E(f"fpaw{sx}", (sx*.98, .28, 2.0+z*2), (.66, .48, .8), under, blend=.15), E(f"hpaw{sx}", (sx*1.05, .28, -1.1-z*2), (.75, .5, .9), under, blend=.15)]
    claws_ = []
    for sx, z in ((1, .1), (-1, -.1)):
        for i, dx in enumerate((-.2, 0, .2)):
            claws_ += [T(f"fc{sx}{i}", [(sx*.98+dx, .34, 2.3+z*2, .11), (sx*.98+dx*1.15, .24, 2.68+z*2, .09), (sx*.98+dx*1.15, .07, 2.78+z*2, .06)], claw),
                       rod(f"hc{sx}{i}", (sx*1.05+dx, .24, -.75-z*2), (sx*1.05+dx*1.1, .08, -.48-z*2), .085, claw, round_=1)]
    F = Hide(body+head+[x for x in legs]); Q = curve(spine, 40); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]
    scales = {s1: [], s2: []}; count = [0]
    def scale(p, nn, back_, w, L, c):
        t = back_-nn*(back_@nn); t = unit(t); x = np.cross(nn, t); Mx = np.column_stack([x, nn, t]) @ rot([-9, 0, 0]); k = count[0]; count[0] += 1
        d = w*.78
        scales[c].append(grp(f"sc{k}", [E("leaf", (0, 0, 0), (w, .27, L*1.25), c), box("point", [0, 0, -L*.02], [d, 1, d], c, rotate=[0, 45, 0], mode="intersect", blend=.08)], at=R(p+nn*.05), rotate=euler(Mx)))
    def at_(d): return np.array([np.interp(d, s, Q[:, k]) for k in range(4)])
    d, row = .15, 0
    while d < s[-1]-.15:
        p = at_(d); tan = unit(at_(d+.1)[:3]-at_(d-.1)[:3]); r = p[3]
        u = unit(A([0, 1, 0])-tan*tan[1]); sd = unit(np.cross(u, tan))
        w = max(.55, min(1.08, r*1.0)); step = w*.66/max(r, .3)
        span = math.radians(112 if d < s[-1]*.72 else 100)
        ths = [i*step+(step/2 if row % 2 else 0) for i in range(-8, 8)]
        rays = [(p[:3]+(u*math.cos(a)+sd*math.sin(a))*5, -(u*math.cos(a)+sd*math.sin(a))) for a in ths if abs(a) <= span]
        P_, N = F.hits(rays)
        for q, nn in zip(P_, N):
            if np.linalg.norm(q-p[:3]) < r*1.5: scale(q, nn, tan, w, w*1.0, (s1, s2)[row % 2])
        d += w*.62; row += 1
    for q in ((0, 2.35, 3.25), (.35, 2.15, 3.5), (-.35, 2.15, 3.5), (0, 1.95, 3.85)):
        P_, N = Hide(head).hits([(A(q)+A([q[0], 3, 1]), -unit([q[0], 3, 1]))]); scale(P_[0], N[0], A([0, 0, -1.]), .5, .55, s1)
    for sx in (1, -1):
        for j, (y, z) in enumerate(((1.45, 1.6), (.95, 1.75), (1.45, -1.1), (.95, -1.15))):
            P_, N = F.hits([(A([sx*5, y, z]), A([-sx, 0, 0]))]); scale(P_[0], N[0], unit([0, 1, -.2]), .62, .62, s2 if j % 2 else s1)
    print("pangolin scales", count[0])
    eyes = eye(head, A([0, 1.55, 3.3]), 48, 4, .11, "#241610", rim=None, sink=.45)
    nose = [E("nose", (0, .95, 4.68), (.3, .25, .22), "#4a332c")]
    ears = [E("ear", (.55, 1.55, 3.0), (.2, .42, .34), under, mirror="x")]
    K = .1
    return "Pangolin: low arched body covered in rows of overlapping brown scales, small pointed head with a bare snout, curled digging claws and a heavy scaled tail swinging to one side.", stage([
        ("Meat", "meat", inflate(body, -.22, "#a8443c"), {}), ("Skin", "skin", body+head+legs+ears, dict(hollow=True)), ("Horn", "horn", scales[s1], {}), ("Horn_dark", "horn", scales[s2], {}),
        ("Horn_claws", "horn", claws_, {}), ("Skin_nose", "skin", nose, {}), ("Obsidian_eyes", "obsidian", eyes, {})], K)


# ---------------------------------------------------------------- primates
def ahand(n, wrist, fwd, up, w, L, c, curl=.25, thumb=1):
    """primate hand or foot: a palm, four long fingers, one thumb. fwd along the fingers, up away from the palm; thumb: which side."""
    wr, f, u = A(wrist), unit(fwd), A(up); u = unit(u-f*(u@f)); s = np.cross(f, u)*thumb
    pl = L*.42
    out = [M(n+"_palm", wr, wr+f*pl, w*.55, w, c, w*.25, long=1.35, nrm=u)]
    fr = w*.145
    for i, dx in enumerate((-.36, -.12, .12, .36)):
        a = wr+f*pl*.85+s*dx*w; ln = L*.58*(1-.22*abs(dx)-(.06 if i == 0 else 0))
        m_ = a+f*ln*.55+s*dx*w*.25+u*fr*.6; e = a+f*ln+s*dx*w*.45-u*ln*curl
        out.append(T(f"{n}_f{i}", [(*a, fr*1.1), (*m_, fr), (*e, fr*.85)], c, fr*.3))
    a = wr+f*pl*.25+s*w*.38; out.append(T(n+"_th", [(*a, fr*1.3), (*(a+f*L*.2+s*w*.42), fr*1.05), (*(a+f*L*.38+s*w*.55-u*L*curl*.3), fr*.85)], c, fr*.3))
    return out

def ring_on(head, c_, rx, ry, r, col, n="ruff", a0=0, a1=360, k=16):
    pts = []
    for a in np.linspace(a0, a1, k):
        x, y = c_[0]+rx*math.sin(math.radians(a)), c_[1]+ry*math.cos(math.radians(a))
        P_, N = Hide(head).hits([front(x, y)]); pts.append((*P_[0], r))
    return T(n, pts, col, .04)

@piece("gibbon")
def gibbon():
    # lar gibbon sitting, 56 cm; design in decimetres
    fur, pale, ruff, face, hand_, iris = "#a57b50", "#bd9a6c", "#eee3cc", "#2c2422", "#5d544e", "#5a3216"
    core = [B("body_hip", (0, 1.15, -.35), (1.9, 1.75, 1.95), fur), T("body_torso", [(0, 1.3, -.4, .86), (0, 2.45, -.28, .76), (0, 3.45, -.02, .84)], fur, .45), B("body_chest", (0, 3.2, .1), (2.05, 1.8, 1.5), fur, .4),
            T("body_shoulder", [(-1.0, 3.65, -.02, .46), (0, 3.95, -.05, .6), (1.0, 3.65, -.02, .46)], fur, .35), T("body_neck", [(0, 3.7, .1, .6), (0, 4.5, .35, .52)], fur, .3)]
    hc = A([0, 4.85, .45])
    skull = [B("head_skull", hc, (1.52, 1.5, 1.38), fur, .15), B("head_cheek", (.34, 4.55, .72), (.8, .8, .72), fur, .2, mirror="x")]
    limbs = []; hands = []
    for sx, dz in ((1, .12), (-1, -.12)):
        sh, el, wr = (sx*1.02, 3.65, -.05), (sx*1.78, 2.15, -.05+dz), (sx*1.55, .55+max(0, -dz)*.5, 1.45+dz)
        limbs += [T(f"leg_arm{sx}", [(*sh, .46), (sx*1.5, 2.95, -.1, .36), (*el, .31)], fur, .2), T(f"leg_fore{sx}", [(*el, .33), (sx*1.72, 1.3, .7+dz, .29), (*wr, .2)], fur, .12)]
        hands += ahand(f"hand{sx}", wr, (-sx*.12, -.36, .9), (0, 1, .35), .48, 1.35, hand_, curl=.2, thumb=-sx)
        hip, kn, an = (sx*.6, 1.2, -.2), (sx*.98, 2.55, 1.05+dz), (sx*.62, .48, .45+dz)
        limbs += [T(f"leg_thigh{sx}", [(*hip, .62), (sx*.86, 1.95, .55+dz*.5, .48), (*kn, .34)], fur, .18), T(f"leg_shin{sx}", [(*kn, .36), (sx*.85, 1.45, .82+dz, .3), (*an, .22)], fur, .12)]
        hands += ahand(f"foot{sx}", (sx*.64, .3, .55+dz), (sx*.2, -.1, 1), (0, 1, 0), .5, 1.25, hand_, curl=.06, thumb=-sx)
    chest = patches("chest", core, [E("a", (0, 2.6, .95), (1.25, 2.3, 1.2), pale)], pale, .012, blend=0, only=["body_chest", "body_torso"])
    mask = [B("mask", (0, 4.82, .93), (.98, 1.06, .52), face), B("muzzle", (0, 4.48, 1.1), (.62, .46, .42), face, .12), T("brow", [(-.38, 5.02, 1.07, .09), (-.17, 5.09, 1.18, .11), (0, 5.04, 1.17, .09), (.17, 5.09, 1.18, .11), (.38, 5.02, 1.07, .09)], face, .07),
            B("socket", (.2, 4.87, 1.24), (.3, .23, .22), face, .05, mode="sub", mirror="x")]
    eyes = [B("eye", (.2, 4.87, 1.1), (.2, .18, .14), iris, mirror="x"), B("pupil", (.2, 4.87, 1.165), (.11, .11, .05), "#0c0806", mirror="x"), B("glint", (.23, 4.9, 1.19), (.045, .045, .03), "#ffffff", mirror="x")]
    nose = [B("nostril", (.075, 4.6, 1.31), (.1, .07, .1), "#0e0a08", mirror="x"), T("mouth", [(-.22, 4.38, 1.24, .032), (0, 4.4, 1.325, .032), (.22, 4.38, 1.24, .032)], "#5b463c")]
    frill = ring_on(skull, (0, 4.82), .53, .59, .095, ruff)
    ears = [grp("ear", [B("shell", (0, 0, 0), (.22, .42, .34), face), B("cup", (.09, 0, .04), (.16, .28, .22), "#4a3c36", mode="sub")], at=[.77, 4.9, .3], rotate=[0, -20, 0], mirror="x")]
    coat = [*core, *limbs, *skull, chest]
    return done("Gibbon sitting with knees drawn up and very long arms reaching past them to the ground, tan fur, black face in a white ruff.", .1, core+skull[:1], coat, (0, 5.2, .45), 1.5,
                skin=[*mask, *nose, *ears, *hands], eyes=eyes, extra=[("Fur_ruff", "fur", [frill], .85)], setting=("forest",), thick=.2)

@piece("capuchin_monkey")
def capuchin():
    # white-faced capuchin sitting, 37 cm to the crown, long curled tail; design in decimetres
    blk, cream, pink, hand_, iris = "#4a3d36", "#ecdfbd", "#d89c82", "#5a463e", "#8a4a1c"
    core = [B("body_hip", (0, .95, -.95), (1.5, 1.45, 1.7), blk), T("body_torso", [(0, 1.05, -.85, .74), (0, 1.65, -.35, .66), (0, 2.3, .1, .66)], blk, .45), B("body_chest", (0, 2.15, .18), (1.5, 1.55, 1.25), blk, .35),
            T("body_neck", [(0, 2.4, .2, .52), (0, 2.95, .5, .46)], blk, .25)]
    hc = A([0, 3.28, .62])
    skull = [B("head_skull", hc, (1.4, 1.34, 1.3), cream, .15), B("head_cheek", (.32, 3.02, .85), (.75, .7, .7), cream, .2, mirror="x")]
    limbs, hands = [], []
    for sx, dz in ((1, .12), (-1, -.12)):
        wr = (sx*.6, .36, 1.05+dz)
        limbs += [T(f"leg_arm{sx}", [(sx*.62, 2.3, .15, .36), (sx*.88, 1.38, .42+dz*.5, .23), (*wr, .15)], blk, .15)]
        hands += ahand(f"hand{sx}", wr, (sx*.12, -.28, .96), (0, 1, .3), .36, .9, hand_, curl=.05, thumb=-sx)
        an = (sx*.88, .32, -.5+dz)
        limbs += [T(f"leg_thigh{sx}", [(sx*.55, 1.05, -.95, .52), (sx*.95, 1.3, -.3+dz*.3, .42), (sx*1.04, 1.5, .25+dz, .24)], blk, .15), T(f"leg_shin{sx}", [(sx*1.04, 1.5, .25+dz, .26), (sx*1.0, .9, -.15+dz, .22), (*an, .15)], blk, .1)]
        hands += ahand(f"foot{sx}", (sx*.9, .2, -.4+dz), (sx*.25, -.08, 1), (0, 1, 0), .38, .95, hand_, curl=.03, thumb=-sx)
    tail = [T("tail", [(0, .8, -1.6, .27), (.55, .35, -2.15, .24), (1.55, .24, -1.95, .22), (2.25, .22, -1.05, .2), (2.3, .22, -.05, .19), (1.85, .22, .42, .18), (1.45, .24, .2, .17), (1.55, .28, -.15, .16)], blk, .15)]
    bib = patches("bib", core+[x for x in limbs if x["name"].startswith("leg_arm")], [E("a", (0, 2.45, .85), (1.5, 1.55, 1.1), cream), E("b", (.6, 2.3, .2), (1.0, 1.0, 1.2), cream, mirror="x"), E("n", (0, 2.85, .65), (1.4, 1.1, 1.4), cream)], cream, .065, blend=.35, only=["body_chest", "body_neck", "body_torso", "leg_arm"])
    cap = patches("cap", skull, [E("top", (0, 3.98, .42), (1.45, .9, 1.7), blk), E("peak", (0, 3.75, 1.08), (.45, .55, .7), blk)], blk, .012, blend=.04, only=["head_skull"])
    mask = [B("mask", (0, 3.2, 1.06), (.86, .9, .48), pink), B("muzzle", (0, 2.92, 1.22), (.6, .48, .42), pink, .15), B("socket", (.19, 3.33, 1.33), (.28, .22, .2), pink, .05, mode="sub", mirror="x"),
            T("brow", [(-.34, 3.47, 1.22, .07), (-.16, 3.52, 1.3, .08), (0, 3.45, 1.29, .065), (.16, 3.52, 1.3, .08), (.34, 3.47, 1.22, .07)], pink, .06)]
    eyes = [B("eye", (.19, 3.33, 1.21), (.21, .19, .14), iris, mirror="x"), B("pupil", (.19, 3.33, 1.275), (.115, .115, .05), "#0c0806", mirror="x"), B("glint", (.22, 3.36, 1.3), (.045, .045, .03), "#ffffff", mirror="x")]
    nose = [B("nostril", (.085, 3.03, 1.41), (.085, .07, .1), "#3a2420", mirror="x"), T("mouth", [(-.2, 2.83, 1.34, .028), (0, 2.85, 1.43, .028), (.2, 2.83, 1.34, .028)], "#7a4038")]
    ears = [grp("ear", [B("shell", (0, 0, 0), (.24, .46, .36), pink), B("cup", (.1, 0, .05), (.17, .3, .24), "#b87868", mode="sub")], at=[.7, 3.32, .48], rotate=[0, -22, 0], mirror="x")]
    coat = [*core, *limbs, *tail, *skull, bib, cap]
    return done("Capuchin monkey sitting on its haunches with its arms straight down between its knees, black body, cream face ruff, chest and shoulders, black cap, pink face, long tail curled on the ground.", .1, core+skull[:1], coat, (0, 3.6, .62), 1.4,
                skin=[*mask, *nose, *ears, *hands], eyes=eyes, setting=("forest",), thick=.18)

@piece("mandrill")
def mandrill():
    # male mandrill on all fours, 60 cm at the shoulder; design in decimetres
    fur, dk, pale, yel, grey = "#8f764c", "#564432", "#b39358", "#d9a53e", "#8a8074"
    face, red, blue, hand_, nail = "#4a3c40", "#d2303c", "#5b93d6", "#4e4046", "#2a2224"
    core = [B("body_chest", (0, 4.35, 1.0), (2.7, 3.0, 2.8), fur), T("body_barrel", [(0, 4.45, 1.0, 1.22), (0, 4.35, -.4, 1.0), (0, 4.2, -1.7, .98)], fur, .5), B("body_hip", (0, 4.15, -1.9), (2.1, 2.2, 2.2), fur, .4),
            T("body_neck", [(0, 4.8, 1.6, 1.15), (0, 5.6, 2.45, .9)], fur, .5)]
    hc = A([0, 5.85, 2.75])
    skull = [B("head_skull", hc, (1.85, 1.8, 1.75), fur, .3), T("head_crest", [(0, 6.3, 2.95, .55), (0, 7.0, 2.6, .36), (0, 7.3, 2.0, .12)], dk, .3), B("head_cheek", (.6, 5.55, 2.95), (1.0, 1.15, 1.1), fur, .25, mirror="x")]
    mane = [T("mane", [(0, 6.6, 1.95, .4), (0, 5.9, 1.5, 1.0), (0, 5.3, .7, 1.05)], dk, .5)]
    limbs, hands = [], []
    for sx, dz in ((1, .3), (-1, -.3)):
        wr = (sx*1.2, .62, 1.75+dz)
        limbs += [T(f"leg_fore{sx}", [(sx*.95, 4.5, 1.3, .78), (sx*1.28, 2.75, 1.15+dz*.3, .46), (sx*1.2, 1.5, 1.45+dz*.7, .34), (*wr, .25)], fur, .25)]
        hands += ahand(f"hand{sx}", wr, (sx*.12, -.55, .83), (0, .9, .5), .66, 1.25, hand_, curl=.04, thumb=-sx)
        hip, kn, an = (sx*.75, 4.1, -1.9), (sx*1.08, 2.65, -1.05-dz*.3), (sx*1.02, .8, -2.3-dz)
        limbs += [T(f"leg_thigh{sx}", [(*hip, .9), (sx*1.02, 3.3, -1.35-dz*.2, .66), (*kn, .4)], fur, .25), T(f"leg_shin{sx}", [(*kn, .42), (sx*1.06, 1.65, -1.75-dz*.6, .32), (*an, .24)], fur, .15)]
        hands += ahand(f"foot{sx}", (sx*1.04, .5, -2.3-dz), (sx*.1, -.24, 1), (0, 1, 0), .68, 1.45, hand_, curl=.02, thumb=-sx)
    tail = [T("tail", [(0, 4.7, -2.75, .4), (0, 5.55, -3.15, .3), (0, 6.15, -3.0, .17)], fur, .2)]
    # long muzzle: bare skin, forward and down from between the eyes; two ridged swellings each side of the red nose
    muzzle = [T("muzzle", [(0, 5.75, 3.35, .55), (0, 5.3, 4.05, .5), (0, 4.82, 4.55, .43)], face, .2), B("jaw", (0, 4.6, 3.95), (.85, .6, 1.3), face, .2, rotate=[28, 0, 0])]
    ridges = [T("ridge_a", [(.31, 6.02, 3.55, .17), (.37, 5.6, 4.15, .24), (.34, 5.08, 4.66, .17)], blue, .06, mirror="x"), T("ridge_b", [(.54, 5.78, 3.45, .13), (.63, 5.38, 3.98, .18), (.55, 4.9, 4.46, .13)], blue, .06, mirror="x")]
    for i, t in enumerate((0, 1)):
        ridges.append(T(f"furrow{i}", [(.5, 5.93-i*.3, 3.66+i*.0, .045), (.56, 5.5-i*.22, 4.2+i*.04, .05), (.49, 5.0-i*.12, 4.68-i*.1, .045)], "#2f4f86", mirror="x") if i == 0 else T("furrow1", [(.2, 6.05, 3.7, .04), (.21, 5.62, 4.35, .045), (.2, 5.15, 4.88, .04)], "#2f4f86", mirror="x"))
    nose = [T("nose_ridge", [(0, 6.22, 3.55, .13), (0, 5.72, 4.3, .17), (0, 5.12, 4.82, .24)], red, .06), B("nose_tip", (0, 4.98, 4.86), (.72, .55, .42), red, .15),
            B("nostril", (.15, 4.98, 5.07), (.14, .17, .1), "#57141c", mirror="x"), T("lips", [(-.36, 4.55, 4.4, .08), (0, 4.52, 4.76, .09), (.36, 4.55, 4.4, .08)], red)]
    brow = [T("brow", [(-.7, 6.45, 3.25, .12), (-.38, 6.6, 3.45, .15), (0, 6.45, 3.5, .11), (.38, 6.6, 3.45, .15), (.7, 6.45, 3.25, .12)], face, .1)]
    eyes = [B("eye", (.37, 6.36, 3.56), (.29, .25, .2), "#c07818", mirror="x"), B("pupil", (.375, 6.36, 3.65), (.14, .14, .07), "#0c0806", mirror="x"), B("glint", (.41, 6.4, 3.68), (.055, .055, .04), "#ffffff", mirror="x")]
    ears = [grp("ear", [B("shell", (0, 0, 0), (.24, .5, .42), face), B("cup", (.1, 0, .06), (.18, .32, .28), "#8a6468", mode="sub")], at=[.98, 6.25, 2.6], rotate=[0, -18, -18], mirror="x")]
    beard = [T("beard", [(0, 4.5, 3.55, .34), (0, 4.0, 3.3, .42), (0, 3.5, 3.0, .15)], yel, .1), T("whisk", [(.4, 5.4, 3.5, .2), (.82, 5.0, 3.35, .34), (.55, 4.35, 3.45, .22), (.15, 4.05, 3.6, .16)], pale, .1, mirror="x")]
    bib = patches("bib", core, [E("a", (0, 3.9, 2.5), (1.7, 2.4, 1.6), pale)], pale, .018, blend=0, only=["body_chest", "body_neck"])
    belly = patches("belly", core, [E("b", (0, 3.0, -.2), (2.4, 1.6, 4.0), grey)], grey, .015, blend=0, only=["body_b", "body_ch", "body_h"])
    back_ = patches("back", core, [E("s", (0, 5.7, -.4), (1.9, 1.5, 4.6), dk)], dk, .022, blend=0, only=["body"])
    piv = A([0, 6.1, 3.4]); at_ = R(piv-rot([20, 0, 0]) @ piv)
    tip = lambda n_, sh: [grp(n_, sh, at=at_, rotate=[20, 0, 0])]
    muzzle, ridges, nose = tip("snout", muzzle), tip("ridged", ridges), tip("nosing", nose)
    coat = [*core, *limbs, *tail, *skull, *mane, back_, bib, belly]
    return done("Mandrill standing on all fours: olive-brown coat, dark mane and crest, long muzzle with a red nose between ridged blue cheeks, yellow beard, flat hands and short upright tail.", .1, core+skull[:1], coat, (0, 6.55, 2.9), 1.85,
                skin=[*muzzle, *ridges, *nose, *brow, *ears, *hands], eyes=eyes, extra=[("Fur_beard", "fur", beard, .85)], setting=("forest",), thick=.22)


run(__file__)
