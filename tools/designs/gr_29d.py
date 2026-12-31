"""Grow sheet 29, rows 7-8: space things, weapons, two planets, motor home and steam car. python tools/designs/gr_29d.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_23a import side, slab, wheel, wheels, hexa, xz
OUT.clear()
import numpy as np
from scipy.spatial import ConvexHull
def euler(M):
    if abs(M[2, 0]) > .99999: return [round(math.degrees(math.atan2(-M[1, 2], M[1, 1])), 4), round(math.degrees(-math.asin(max(-1, min(1, M[2, 0])))), 4), 0]
    return [round(math.degrees(math.atan2(M[2, 1], M[2, 2])), 4), round(math.degrees(-math.asin(M[2, 0])), 4), round(math.degrees(math.atan2(M[1, 0], M[0, 0])), 4)]

# ------------------------------------------------------------------ helpers
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def hull(n, pts, c, soft=0, grow=0, **k):
    """Convex solid through the points, as half spaces."""
    q = np.array(pts, float); h = ConvexHull(q); lo, hi = q.min(0)-grow, q.max(0)+grow
    B = float(max(hi-lo))*6; mid = q.mean(0); seen = []
    kids = [box("stock", P(*((lo+hi)/2)), P(*(hi-lo)), c)]
    for i, e in enumerate(h.equations):
        nr, off = e[:3], e[3]
        if any(np.dot(nr, s) > .99999 for s in seen) or max(abs(nr)) > .99999: continue
        seen.append(nr)
        foot = mid - nr*(np.dot(nr, mid)+off)
        u = unit(np.cross([0, 1, 0] if abs(nr[1]) < .9 else [1, 0, 0], nr)); v = np.cross(nr, u)
        kids.append(box(f"f{i}", P(*(foot+nr*(grow-B/2))), P(B, B, B), c, rotate=euler(np.column_stack([u, v, nr])), mode="intersect", blend=soft))
    return grp(n, kids, **k)
def obox(n, at, nr, w, h, d, c, **k):
    """Box whose z looks along nr, its y as upright as it can be."""
    nr = unit(nr); u = unit(np.cross([0, 1, 0] if abs(nr[1]) < .97 else [0, 0, -1], nr)); v = np.cross(nr, u)
    return box(n, P(*at), P(w, h, d), c, rotate=euler(np.column_stack([u, v, nr])), **k)
def disc(n, at, nr, r, a, b, c, **k):
    """Round plate on a face: from a behind to b before the point, along nr."""
    nr = unit(nr); at = np.array(at, float)
    return rod(n, at-nr*a, at+nr*b, r, c, **k)
def mx(pts): return [(-p[0], p[1], p[2]) for p in pts]
def flame(at, size): return {"for": "fire", "at": P(*at), "size": round(size, 3)}
def bell(n, at, r0, r1, h, c, wall, **k):
    """Open engine bell, mouth down at at."""
    return grp(n, [lathe("out", [0, 0, 0], [[r0, 0], [r1, h]], c), lathe("in", [0, 0, 0], [[r0-wall, -h*.1], [max(r1-wall*1.6, r1*.3), h*.7]], "#3a3232", mode="sub")], at=P(*at), **k)


# ------------------------------------------------------------------ space capsule
@piece("space_capsule")
def space_capsule():
    # 3.9 m across, 3.3 m high: brown heat shield, white cone, portholes, hinged hatch, docking ring
    W, G, D, BR = "#e4e2dc", "#9a9da2", "#41444b", "#7d5a48"
    def r(y): return 1.93-(y-.36)*(1.93-.66)/(2.88-.36)
    t = math.atan((1.93-.66)/2.52)
    def on(a, y, out=0):
        a = math.radians(a); nr = np.array([math.cos(t)*math.sin(a), math.sin(t), math.cos(t)*math.cos(a)])
        return np.array([r(y)*math.sin(a), y, r(y)*math.cos(a)])+nr*out, nr
    shield = [lathe("shield", [0, 0, 0], [[1.55, 0], [1.9, .1], [1.98, .24], [1.95, .36]], BR)]
    cone = [lathe("cone", [0, 0, 0], [[1.93, .36], [.66, 2.88]], W),
            grp("meridians", [box(f"m{i}", [0, 1.8, 0], [.03, 4, 5], W, rotate=[0, 30*i+4, 0]) for i in range(6)], mode="seam", blend=.022),
            grp("rows", [box("a", [0, .66, 0], [5, .03, 5], W), box("b", [0, 2.35, 0], [5, .03, 5], W)], mode="seam", blend=.028)]
    top = [lathe("collar", [0, 0, 0], [[.68, 2.86], [.62, 3.02]], BR), torus("dock", [0, 3.07, 0], .5, .08, G), cyl("lid", [0, 3.06, 0], .4, .12, D, round=.2),
           cyl("knob", [0, 3.16, 0], .14, .12, G, round=.3)]
    glass, frames = [], []
    for i, (a, y, rr) in enumerate([(28, 2.2, .19), (-22, 1.45, .19), (80, 1.45, .2), (-80, 1.6, .17), (130, 1.7, .17), (-140, 1.7, .17), (180, 1.3, .17)]):
        p, nr = on(a, y)
        frames.append(disc(f"frame{i}", p, nr, rr, .1, .05, G)); frames.append(disc(f"bore{i}", p, nr, rr*.68, -.0, .2, D, mode="sub"))
        glass.append(disc(f"pane{i}", p, nr, rr*.66, .04, .035, "#3f5a72"))
    for i, a in enumerate(range(-165, 180, 30)):
        p, nr = on(a, .5); frames.append(disc(f"port{i}", p, nr, .06, .05, .04, D))
    for i, (a, y) in enumerate([(52, 1.75), (-52, 1.95)]):
        p, nr = on(a, y, -.01)
        frames.append(obox(f"rim{i}", p, nr, .34, .44, .1, G, round=.4)); glass.append(obox(f"sq{i}", p+nr*.04, nr, .24, .33, .06, "#3f5a72", round=.3))
    p, nr = on(20, 1.1, -.02)
    hatch = [obox("plate", p+nr*.03, nr, .92, .95, .1, "#d3d1ca", round=.5), obox("seam", p+nr*.08, nr, .72, .75, .03, "#b9b8b2", round=.5),
             disc("eye", p+nr*.08, nr, .17, 0, .04, G), disc("bore", p+nr*.08, nr, .115, 0, .2, D, mode="sub")]
    pane = [disc("pane", p+nr*.08, nr, .11, .02, .025, "#3f5a72")]
    u = unit(np.cross([0, 1, 0], nr)); v = np.cross(nr, u); hinge = p-u*.48
    layers = [layer("Steel_shield", "steel", shield, rough=.6, hollow=True), layer("Aluminium", "aluminium", cone, rough=.45, hollow=True, finish="painted"),
              layer("Steel", "steel", top+frames, hollow=True), layer("Clear_glass", "clear_glass", glass),
              layer("Aluminium_hatch", "aluminium", hatch, rough=.45, hollow=True, finish="painted"), layer("Clear_glass_hatch", "clear_glass", pane)]
    return ("Space capsule 3.9 m across: brown heat shield, white panelled cone, round and square windows, hinged hatch, docking ring on top", layers,
            {"parts": {"hatch": part(["Aluminium_hatch", "Clear_glass_hatch"], "hinge", hinge, [round(float(q), 4) for q in v])}})


# ------------------------------------------------------------------ lunar lander
@piece("lunar_lander")
def lunar_lander():
    # 9.3 m across the foot pads, 7 m high: gold foil octagon on four legs, faceted crew cabin above
    GOLD, GOLD2, GR, GR2, DK, BLK = "#d9a62e", "#b8871f", "#c3c5c6", "#6d7178", "#3c3f46", "#22242a"
    def oct_(n, hw, y0, y1, c, **k):
        return grp(n, [bx("a", -hw, hw, y0, y1, -hw, hw, c), box("b", [0, (y0+y1)/2, 0], [2*hw, y1-y0, 2*hw], c, rotate=[0, 45, 0], mode="intersect")], **k)
    base = [oct_("descent", 2.05, 1.55, 3.3, GOLD),
            grp("panels", [bx("v", -.025, .025, 1.0, 4, -3, 3, GOLD), bx("v2", -3, 3, 1.0, 4, -.025, .025, GOLD), bx("h", -3, 3, 2.32, 2.37, -3, 3, GOLD),
                           box("d1", [0, 2.3, 0], [.05, 3, 7], GOLD, rotate=[0, 45, 0]), box("d2", [0, 2.3, 0], [.05, 3, 7], GOLD, rotate=[0, -45, 0])], mode="seam", blend=.05)]
    for i in range(4):
        base.append(grp(f"foil{i}", [bx("p1", -.82, -.06, 2.42, 3.2, 2.0, 2.085, GOLD2), bx("p2", .06, .8, 1.62, 2.26, 2.0, 2.085, "#efc052")], rotate=[0, 90*i, 0]))
        base.append(grp(f"foild{i}", [bx("p3", -.6, .05, 1.7, 2.7, 2.0, 2.08, "#efc052")], rotate=[0, 90*i+45, 0]))
    deck = [oct_("deck", 2.1, 3.27, 3.42, GR2), bell("engine", [0, .7, 0], .85, .35, .95, DK, .09)]
    legs, gold_legs = [], []
    for i in range(4):
        g = [rod("strut", (0, 3.0, 1.98), (0, .2, 4.2), .12, GOLD), rod("side", (.95, 1.72, 1.95), (0, 1.05, 3.5), .065, GOLD, mirror="x"),
             rod("low", (0, 1.65, 2.0), (0, .8, 3.7), .065, GOLD), lathe("pad", [0, 0, 4.25], [[.42, 0], [.47, .1], [.3, .17], [.1, .26]], GOLD)]
        gold_legs.append(grp(f"leg{i}", g, rotate=[0, 90*i, 0]))
    porch = [bx("porch", -.55, .55, 3.26, 3.4, 1.9, 2.55, GR2), rod("rail", (.34, 3.34, 2.5), (.34, .75, 4.05), .05, GR, mirror="x")]
    porch += [rod(f"rung{j}", (-.34, 3.34-.43*j, 2.5+.256*j), (.34, 3.34-.43*j, 2.5+.256*j), .048, GR) for j in range(1, 7)]
    V = [(x, 3.4, z) for x in (-1.45, 1.45) for z in (-1.5, 1.5)] + [(x, 4.25, 1.75) for x in (-1.25, 1.25)] + [(x, 5.45, 1.75) for x in (-.95, .95)] + \
        [(x, 4.4, z) for x in (-2.0, 2.0) for z in (-.9, .8)] + [(x, 6.0, z) for x in (-1.05, 1.05) for z in (-1.15, 1.0)] + [(x, 5.0, -1.75) for x in (-1.3, 1.3)]
    cab = [hull("cabin", V, GR)]
    def skin(n, c, pts): return grp(n, [hull("s", V, c, grow=.035), hull("r", pts, c, mode="intersect")])
    def blk(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    dark = [skin("p1", GR2, [(x, y, z) for x, y in [(1.0, 3.3), (2.3, 3.3), (2.3, 4.7)] for z in (-1, 2.3)]),
            skin("p2", GR2, [(x, y, z) for x, y in [(-1.0, 3.3), (-2.3, 4.4), (-2.3, 3.3)] for z in (-2.3, 2.3)]),
            skin("p3", DK, [(x, y, z) for x, y in [(1.1, 5.9), (2.3, 4.45), (2.3, 6.2), (1.4, 6.2)] for z in (-1.0, .2)]),
            skin("p4", GR2, blk(-2.4, -1.3, 4.6, 6.2, -.4, .9)), skin("p5", DK, blk(-.8, .5, 5.85, 6.2, -1.4, .0)), skin("p6", GR2, blk(-1.6, .2, 3.6, 5.2, -2.1, -1.2))]
    glass = []
    front = []
    for s in (1, -1):
        tri = [(s*.14, 4.62), (s*.86, 5.28), (s*.14, 5.28)]
        front.append(hull("wframe", [(x*1.14-s*.05, (y-5.06)*1.22+5.06, z) for x, y in tri for z in (1.66, 1.8)], DK))
        glass.append(hull("win", [(x, y, z) for x, y in tri for z in (1.76, 1.84)], "#35506a"))
    front += [bx("hatchframe", -.48, .48, 3.45, 4.4, 1.62, 1.82, GR2, round=.15), bx("hatch", -.37, .37, 3.52, 4.3, 1.75, 1.87, DK, round=.15)]
    top = [cyl("dock", [0, 6.1, -.1], .55, .28, GR2, round=.1), cyl("cap", [0, 6.26, -.1], .36, .1, DK),
           rod("mast", (.8, 5.9, .2), (1.15, 6.55, .5), .06, GR2), shell("dish", [[.08, 0], [.3, .07], [.42, .19]], .08, GR, at=(1.15, 6.48, .5), floor=.07),
           rod("ant", (-.8, 5.9, -.6), (-1.0, 6.95, -.6), .05, GR2), rod("ant2", (.1, 6.2, -.7), (.1, 6.75, -.7), .05, GR2)]
    for i, (x, z) in enumerate([(1.75, 1.0), (-1.75, 1.0), (1.75, -1.15), (-1.75, -1.15)]):
        top += [rod(f"arm{i}", (x*.7, 5.0, z*.7), (x*1.05, 5.05, z*1.05), .09, GR2), cyl(f"quad{i}", [x*1.08, 5.05, z*1.08], .1, .42, DK),
                rod(f"nz{i}", (x*1.0, 5.05, z*1.08), (x*1.27, 5.05, z*1.08), .08, DK)]
    layers = [layer("Aluminium_foil", "aluminium", base+gold_legs, rough=.3, metal=.8, hollow=True), layer("Steel", "steel", deck+porch, hollow=True),
              layer("Aluminium", "aluminium", cab+dark+front+top, rough=.45, hollow=True), layer("Clear_glass", "clear_glass", glass)]
    return "Lunar lander 7 m: gold foil descent stage on four legs with foot pads, ladder, faceted crew cabin with two triangular windows, dish and thrusters", layers, {"sockets": {"flame": flame((0, .75, 0), 1.5)}}


# ------------------------------------------------------------------ mars rover
@piece("mars_rover")
def mars_rover():
    # 3 m long, 2.7 m wide, 2.2 m high: six wheels on a rocker bogie, camera mast, arm, tilted power unit
    W, W2, DK, ALU, WH = "#e6e4de", "#c9c6bd", "#383a40", "#9b9ea4", "#45464c"
    R, hw = .29, .19
    body = [bx("body", -.68, .68, .86, 1.28, -.95, .9, W, round=.12), bx("deck", -.76, .76, 1.24, 1.34, -1.0, .95, W2, round=.3),
            bx("side", .68, .72, .96, 1.16, -.7, .6, W2, mirror="x"), bx("belly", -.5, .5, .74, .9, -.7, .65, DK, round=.2),
            bx("boxa", .05, .5, 1.3, 1.46, .15, .65, W, round=.15), bx("boxb", -.55, -.15, 1.3, 1.42, -.55, -.1, W2, round=.15),
            cyl("drum", [.3, 1.4, -.3], .16, .2, ALU, round=.2), cyl("drum2", [-.15, 1.38, .55], .1, .14, DK, round=.2),
            box("eyes", [.0, 1.02, .93], [.6, .14, .12], DK, round=.3)]
    ws, parts, frame = [], {}, []
    n = 0
    for z in (1.15, .0, -1.12):
        for s in (1, -1):
            n += 1; x = s*1.12
            sh = [grp("rim", [cyl("o", [x, R, z], R, 2*hw, WH, axis="x", round=.12), cyl("i", [x, R, z], R*.76, 1, DK, axis="x", mode="sub")]),
                  grp("treads", [grp("band", [cyl("o", [x, R, z], R+.012, 2*hw-.05, DK, axis="x"), cyl("i", [x, R, z], R-.03, 1, DK, axis="x", mode="sub")]),
                                 grp("teeth", [box(f"t{j}", [x, R, z], [2*hw, .045, 2*R+.05], DK, rotate=[j*22.5, 0, 0]) for j in range(8)], mode="intersect")])]
            sh += [box(f"spoke{j}", [x+s*.03, R, z], [.06, .045, 2*R*.82], ALU, rotate=[j*60+10, 0, 0]) for j in range(3)]
            sh += [cyl("hub", [x+s*.02, R, z], .085, .3, ALU, axis="x", round=.3)]
            nm = f"Aluminium_wheel_{n}"
            ws.append(layer(nm, "aluminium", sh, rough=.5, metal=.4)); parts[f"wheel_{n}"] = part([nm], "spin", [x, R, z], [1, 0, 0])
    for s in (1, -1):
        X = .87*s
        leg = lambda nm, z: [rod(nm+"v", (X, .66, z), (X, R+.02, z), .065, ALU), rod(nm+"a", (X-s*.02, R, z), (s*1.06, R, z), .075, ALU), cyl(nm+"k", [X, .68, z], .09, .2, DK, round=.3)]
        frame += leg("f", 1.15)+leg("m", .0)+leg("b", -1.12)
        frame += [rod("r1", (X, .72, 1.15), (X, 1.02, .28), .06, ALU), rod("r2", (X, 1.02, .28), (X, .84, -.55), .06, ALU),
                  rod("b1", (X, .72, .0), (X, .84, -.55), .055, ALU), rod("b2", (X, .84, -.55), (X, .72, -1.12), .055, ALU),
                  rod("axle", (s*.6, 1.02, .28), (X+s*.04, 1.02, .28), .08, DK), cyl("pivot", [X, .84, -.55], .085, .17, DK, axis="x", round=.3)]
    mast = [cyl("foot", [-.45, 1.38, .68], .13, .14, DK, round=.2), rod("pole", (-.45, 1.34, .68), (-.45, 2.0, .68), .065, ALU), cyl("joint", [-.45, 1.72, .68], .095, .12, DK, round=.3),
            rod("neck", (-.45, 1.96, .68), (-.45, 2.08, .68), .1, DK), bx("head", -.74, -.16, 2.04, 2.3, .55, .84, W, round=.2), bx("brow", -.74, -.16, 2.28, 2.33, .55, .88, W2)]
    lens = [disc("big", (-.58, 2.17, .84), (0, 0, 1), .085, .02, .05, "#1d2733"), disc("sm", (-.33, 2.2, .84), (0, 0, 1), .05, .02, .04, "#1d2733")]
    arm = [rod("a1", (.45, 1.05, .85), (.55, 1.08, 1.2), .07, ALU), ball("j1", [.55, 1.08, 1.2], .19, DK), rod("a2", (.55, 1.08, 1.2), (.15, .8, 1.45), .065, W2),
           ball("j2", [.15, .8, 1.45], .17, DK), bx("turret", -.05, .3, .55, .8, 1.38, 1.62, DK, round=.3), cyl("drill", [.12, .5, 1.52], .06, .2, ALU)]
    rtg = [grp("rtg", [cyl("core", [0, 0, 0], .2, .72, DK, axis="z", round=.1)]+[box(f"fin{j}", [0, 0, -.02], [.56, .035, .6], ALU, rotate=[0, 0, j*45]) for j in range(4)]+[cyl("end", [0, 0, -.38], .15, .1, W, axis="z", round=.2)],
               at=[0, 1.5, -1.12], rotate=[32, 0, 0]),
           rod("brace", (.3, 1.25, -.8), (.14, 1.45, -1.1), .05, ALU, mirror="x"),
           bx("shield", -.42, .42, 1.3, 1.62, -.85, -.74, W, round=.3),
           rod("uhf", (.55, 1.3, -.7), (.55, 1.82, -.7), .06, DK), cyl("uhfcap", [.55, 1.86, -.7], .09, .14, ALU, round=.3),
           rod("hg", (-.5, 1.3, -.35), (-.5, 1.52, -.35), .05, ALU), grp("hgdish", [cyl("d", [0, 0, 0], .24, .06, W, round=.2)], at=[-.5, 1.56, -.35], rotate=[25, 0, 20])]
    layers = [layer("Aluminium", "aluminium", body+mast+rtg+arm, rough=.45, metal=.2, hollow=True, finish="painted"), layer("Aluminium_frame", "aluminium", frame, rough=.4, metal=.6, hollow=True),
              layer("Clear_glass", "clear_glass", lens)]+ws
    return "Mars rover 3 m: white instrument deck, six treaded wheels on rocker bogies, camera mast, folded arm, tilted finned power unit", layers, {"parts": parts}


# ------------------------------------------------------------------ first satellite
@piece("first_satellite_ball")
def first_satellite_ball():
    # 58 cm polished ball, four 2.4 m whip antennae swept back and down; rests on the lower two tips
    S_, S2 = "#cfd3d8", "#8d939b"
    el, half, L, R = math.radians(25), math.radians(30), 2.4, .29
    d = np.array([0, -math.sin(el), math.cos(el)]); e1 = np.array([1.0, 0, 0]); e2 = np.cross(d, e1); e2 = e2 if e2[1] > 0 else -e2
    dirs = [unit(d*math.cos(half)+(e1*s+e2*t)*math.sin(half)*.7071) for s in (1, -1) for t in (1, -1)]
    Hb = L*max(-v[1] for v in dirs)+.016
    C = np.array([0, Hb, -1.0])
    u = e1; v = np.cross(d, u)
    ball_ = [ball("shell", P(*C), 2*R, S_), obox("equator", C, d, 1, 1, .014, S_, mode="seam", blend=.008),
             disc("nose", C-d*R, -d, .09, .04, .025, S_)]
    rods = [torus("flange", [0, 0, 0], R+.004, .014, S2)]
    rods[0] = grp("flange", [torus("t", [0, 0, 0], R+.002, .013, S2)], at=P(*C), rotate=euler(np.column_stack([u, d, np.cross(u, d)])))
    for i, q in enumerate(dirs):
        rods += [rod(f"boss{i}", C+q*.2, C+q*.37, .045, S2, round_=.6), rod(f"whip{i}", C+q*.3, C+q*L, .016, S_, round_=1)]
    return ("First satellite: 58 cm polished metal ball with a seam flange and four long whip antennae swept back, resting on two of the tips",
            [layer("Aluminium", "aluminium", ball_, rough=.18, metal=.85, hollow=True, finish="polished"), layer("Steel", "steel", rods, rough=.3, metal=.6)], {"is": "satellite"})


# ------------------------------------------------------------------ space probe
@piece("space_probe")
def space_probe():
    # 9 m across the solar wings, dish 2.6 m: gold foil box, two wings of three panels, booms
    W, GR, DK, GOLD, BLUE = "#e4e4df", "#a7abb1", "#40434a", "#c9962f", "#2c3f78"
    Y = 1.9
    bus = [bx("bus", -.75, .75, Y-.55, Y+.55, -.65, .65, GR, round=.08), bx("foil", .72, .8, Y-.4, Y+.4, -.5, .5, GOLD, mirror="x"),
           bx("deck", -.85, .85, Y+.5, Y+.64, -.75, .75, W, round=.2), bx("skirt", -.8, .8, Y-.64, Y-.52, -.7, .7, DK, round=.2),
           disc("drum", (0, Y, .65), (0, 0, 1), .42, .05, .28, W), disc("ring", (0, Y, .93), (0, 0, 1), .32, .02, .1, GR), disc("eye", (0, Y, 1.03), (0, 0, 1), .2, 0, .06, DK)]
    bus += [bx("box1", -.68, -.3, Y+.1, Y+.42, .6, .78, DK, round=.15), bx("box2", .36, .68, Y-.42, Y-.08, .6, .76, GOLD, round=.15),
            cyl("tank", [.45, Y+.8, .35], .16, .34, GOLD, round=.6), rod("cam", (-.5, Y+.6, .5), (-.55, Y+.95, .65), .06, GR), bx("camh", -.72, -.4, Y+.88, Y+1.14, .55, .85, W, round=.2)]
    cells, wing = [], []
    for s in (1, -1):
        wing.append(rod("spar", (s*.7, Y, 0), (s*1.6, Y, 0), .075, GR))
        g = [rod("beam", (s*1.5, 0, 0), (s*4.55, 0, 0), .06, GR)]
        c = []
        for j in range(3):
            x = s*(1.98+.99*j)
            g.append(bx("frame", x-.47, x+.47, -.05, .04, -.62, .62, GR))
            c.append(bx("cell", x-.42, x+.42, .0, .065, -.57, .57, BLUE))
            c.append(grp("lines", [bx("a", x-.012, x+.012, -.1, .2, -.7, .7, BLUE), bx("b", x-.5, x+.5, -.1, .2, -.012, .012, BLUE)], mode="seam", blend=.012))
        wing.append(grp("wing", g, at=[0, Y, 0], rotate=[28, 0, 0]))
        cells.append(grp("cells", c, at=[0, Y, 0], rotate=[28, 0, 0]))
    tip = [rod("bl", (-.5, Y-.55, .5), (-1.9, .06, 1.7), .05, GR, round_=1), rod("bf", (.2, Y-.55, .55), (.75, .06, 2.1), .05, GR, round_=1),
           rod("bb", (0, Y-.55, -.5), (-.1, .06, -1.6), .05, GR, round_=1), ball("s1", [.2, Y-.66, .5], .2, DK)]
    tilt = [30, 0, -18]
    M = None
    from he01 import rot
    n = rot(tilt) @ np.array([0, 1.0, 0]); hub = np.array([.2, Y+1.05, -.3])
    dish = [grp("dish", [shell("bowl", [[.25, 0], [.8, .14], [1.3, .46]], .16, W, floor=.16),
                         grp("feed", [rod(f"s{j}", (1.22*cs(a), .44, 1.22*sn(a)), (0, .92, 0), .045, GR) for j, a in enumerate((90, 210, 330))]),
                         cyl("horn", [0, .93, 0], .13, .2, DK, round=.2), cyl("sub", [0, 1.05, 0], .09, .08, W)], at=P(*hub), rotate=tilt)]
    mount = [rod("neck", (0, Y+.55, -.3), tuple(hub+n*.04), .13, GR)]
    layers = [layer("Aluminium", "aluminium", bus+wing+tip+mount, rough=.4, metal=.3, hollow=True), layer("Aluminium_dish", "aluminium", dish, rough=.4, metal=.1, hollow=True, finish="painted"),
              layer("Clear_glass_panels", "clear_glass", cells, rough=.25, metal=.3)]
    return ("Space probe: boxy body with gold foil, big white dish on top, two wings of blue solar panels, long thin booms", layers,
            {"parts": {"dish": part(["Aluminium_dish"], "ball", hub)}})


# ------------------------------------------------------------------ moon rocket
@piece("saturn_rocket")
def saturn_rocket():
    # 110 m: three stages (10 m and 7 m wide), four strap-on boosters with cone tops, five engines
    W, W2, GR, DK, RED = "#eceae4", "#d8d6cf", "#8c8f95", "#35373d", "#a14a38"
    def band(n, r, y0, y1, c): return cyl(n, [0, (y0+y1)/2, 0], r, y1-y0, c)
    core = [lathe("s1", [0, 0, 0], [[5, 6], [5, 46]], W), band("i1", 5.12, 46, 50, GR), lathe("s2", [0, 0, 0], [[5, 50], [5, 66]], W), band("i2", 5.1, 66, 67.5, DK),
            lathe("taper", [0, 0, 0], [[5, 67.5], [3.6, 74]], W2), lathe("s3", [0, 0, 0], [[3.6, 74], [3.6, 88]], W), band("i3", 3.72, 88, 90, GR),
            lathe("ship", [0, 0, 0], [[3.55, 90], [3.55, 97]], W), lathe("nose", [0, 0, 0], [[3.55, 97], [2.9, 102], [1.7, 107], [.5, 110]], W),
            band("red", 3.66, 93, 94.2, RED), band("b1", 5.1, 30, 33, GR), band("b2", 5.1, 36, 38, DK), band("b3", 5.1, 58, 59, GR), band("foot", 5.1, 6, 9, GR),
            bx("hatch", -.8, .8, 83, 85.5, 3.3, 3.75, DK, round=.3),
            grp("joints", [bx(f"j{i}", -6, 6, y-.12, y+.12, -6, 6, W) for i, y in enumerate((20, 55, 62, 81, 97))], mode="seam", blend=.18)]
    eng = [bell("e0", [0, .6, 0], 2.9, 1.5, 5.6, DK, .35)]
    boost, socks = [], {"flame_1": flame((0, .8, 0), 4.6)}
    for k, a in enumerate((45, 135, 225, 315)):
        x, z = 7.5*sn(a), 7.5*cs(a)
        boost.append(grp(f"boost{k}", [lathe("body", [0, 0, 0], [[2.75, 9], [2.75, 39]], W), lathe("cone", [0, 0, 0], [[2.75, 39], [2.1, 44], [.6, 48.5]], W),
                                       lathe("skirt", [0, 0, 0], [[3.55, 3.6], [2.75, 10]], W2), cyl("r", [0, 34, 0], 2.87, 1.2, GR), cyl("r2", [0, 12, 0], 2.87, 2.0, DK)], at=[x, 0, z]))
        boost.append(rod("strut", (x*.55, 37, z*.55), (x*.8, 37, z*.8), .8, GR))
        boost.append(rod("strut2", (x*.55, 13, z*.55), (x*.8, 13, z*.8), .8, GR))
        eng.append(bell(f"e{k+1}", [x, 0, z], 2.5, 1.3, 4.2, RED, .35))
        socks[f"flame_{k+2}"] = flame((x, .2, z), 4.2)
    layers = [layer("Aluminium", "aluminium", core+boost, rough=.45, metal=.1, hollow=True, finish="painted"), layer("Steel", "steel", eng, hollow=True)]
    return "Moon rocket 110 m: white stepped stages with grey and dark bands, pointed crew ship on top, four boosters with cone tops, five engine bells", layers, {"sockets": socks, "is": "rocket"}


# ------------------------------------------------------------------ launch pad
@piece("rocket_launch_pad")
def rocket_launch_pad():
    # 46 x 36 m pad, lattice tower 66 m with lightning mast to 76 m, a 46 m rocket standing on the launch table
    CON, CON2, ST, ST2, RUST, W, OR, DK = "#b9b8b2", "#96958f", "#8f969e", "#6c737c", "#a0503a", "#ecebe6", "#d8742c", "#3a3c42"
    deck = [bx("slab", -23, 23, 2, 7, -18, 18, CON), bx("lip", -23.6, 23.6, 6.4, 7.5, -18.6, 18.6, CON2),
            grp("bays_f", [bx("bay", -1.5, 1.5, 3, 5.6, 17, 19.5, CON2)], mode="sub", repeat=lin(9, 1, 1, 4.98, 0, 0)),
            grp("bays_b", [bx("bay", -1.5, 1.5, 3, 5.6, -19.5, -17, CON2)], mode="sub", repeat=lin(9, 1, 1, 4.98, 0, 0)),
            grp("bays_s", [bx("bay", 22, 25, 3, 5.6, -1.5, 1.5, CON2)], mode="sub", repeat=lin(1, 1, 7, 0, 0, 4.9), mirror="x"),
            bx("legs", 16, 21, 0, 2.3, 11, 16, CON2, mirror="xz"),
            bx("table", 3.5, 18.5, 7, 7.8, -4.5, 10.5, DK), bx("block", 4.5, 7, 7.7, 10.4, -3.5, -1, ST2), bx("block2", 15, 17.5, 7.7, 10.4, -3.5, -1, ST2),
            bx("block3", 4.5, 7, 7.7, 10.4, 7, 9.5, ST2), bx("block4", 15, 17.5, 7.7, 10.4, 7, 9.5, ST2)]
    rail = [rod("rf", (-22.8, 9.6, 17.6), (22.8, 9.6, 17.6), .4, ST), rod("rb", (-22.8, 9.6, -17.6), (22.8, 9.6, -17.6), .4, ST),
            rod("rs", (22.8, 9.6, -17.6), (22.8, 9.6, 17.6), .4, ST, mirror="x"),
            grp("posts", [rod("p", (0, 7.3, 17.6), (0, 9.6, 17.6), .4, ST)], repeat=lin(9, 1, 1, 5.7, 0, 0), mirror="z")]
    tx, tz = -11.0, -1.0
    def half(y): return 5.6-(y-7)*(5.6-3.8)/55
    tower = []
    ys = [7, 16, 25, 33.5, 41.5, 49, 56, 62]
    for sx in (-1, 1):
        for sz in (-1, 1):
            tower.append(rod("leg", (tx+sx*half(7), 7, tz+sz*half(7)), (tx+sx*half(62), 62, tz+sz*half(62)), .65, ST))
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        p, q = half(a), half(b)
        for s in (-1, 1):
            tower += [rod("hz", (tx-q, b, tz+s*q), (tx+q, b, tz+s*q), .4, ST), rod("hx", (tx+s*q, b, tz-q), (tx+s*q, b, tz+q), .4, ST)]
            d = 1 if i % 2 else -1
            tower += [rod("dz1", (tx-p*d, a, tz+s*p), (tx+q*d, b, tz+s*q), .38, ST2), rod("dz2", (tx+p*d, a, tz+s*p), (tx-q*d, b, tz+s*q), .38, ST2),
                      rod("dx1", (tx+s*p, a, tz-p*d), (tx+s*q, b, tz+q*d), .38, ST2), rod("dx2", (tx+s*p, a, tz+p*d), (tx+s*q, b, tz-q*d), .38, ST2)]
    tower += [bx("top", tx-5, tx+5, 62, 64, tz-5, tz+5, ST2), bx("house", tx-2.5, tx+2.5, 63.5, 67, tz-2.5, tz+2.5, ST), rod("mast", (tx, 66, tz), (tx, 76, tz), .42, ST)]
    rx, rz = 11.0, 3.0
    arms = []
    for y in (25, 33.5, 41.5, 49):
        x0 = tx+half(y)-.3; x1 = rx-2.4
        for s in (-1, 1):
            arms.append(rod("rail", (x0, y, tz+s*1.8), (x1, y, rz+s*1.2), .4, RUST))
            arms.append(rod("up", (x0, y+2.6, tz+s*1.8), (x1, y+.2, rz+s*1.2), .38, RUST))
        for j in range(5):
            f, g = j/5, (j+1)/5; s = 1 if j % 2 else -1
            at = lambda t, s: (x0+(x1-x0)*t, y, tz+(rz-tz)*t+s*(1.8-.6*t))
            arms.append(rod("zig", at(f, s), at(g, -s), .38, RUST))
    body = [lathe("core", [0, 0, 0], [[2.7, 11.5], [2.7, 43]], W), lathe("nose", [0, 0, 0], [[2.7, 43], [2.2, 49], [.5, 55]], W),
            cyl("o1", [0, 37, 0], 2.82, 2.6, OR), cyl("o2", [0, 31, 0], 2.82, 1.2, OR), cyl("g1", [0, 43, 0], 2.82, .9, ST2), bx("win", -.5, .5, 46, 48, 2.0, 2.65, DK, round=.3)]
    for a in (45, 135, 225, 315):
        x, z = 3.9*sn(a), 3.9*cs(a)
        body.append(grp("boost", [lathe("b", [0, 0, 0], [[1.55, 10], [1.55, 24]], W), lathe("c", [0, 0, 0], [[1.55, 24], [1.0, 27], [.4, 29]], W),
                                  cyl("o", [0, 13, 0], 1.67, 2.4, OR), cyl("o2", [0, 22.5, 0], 1.67, .9, OR)], at=[x, 0, z]))
    body = [grp("rocket", body, at=[rx, 0, rz])]
    nz = [bell("e0", [rx, 8.6, rz], 1.7, .9, 3.2, DK, .4)]
    socks = {"flame_1": flame((rx, 8.7, rz), 2.6)}
    for k, a in enumerate((45, 135, 225, 315)):
        x, z = rx+3.9*sn(a), rz+3.9*cs(a)
        nz.append(bell(f"e{k+1}", [x, 7.6, z], 1.3, .8, 2.6, DK, .4)); socks[f"flame_{k+2}"] = flame((x, 7.9, z), 1.8)
    layers = [layer("Concrete", "concrete", deck), layer("Steel", "steel", tower+rail+arms, rough=.55, hollow=True, finish="painted"),
              layer("Aluminium", "aluminium", body, rough=.45, metal=.1, hollow=True, finish="painted"), layer("Steel_nozzles", "steel", nz, hollow=True)]
    return "Rocket launch pad: concrete platform with railing, tall lattice tower with service arms, a white and orange rocket with four boosters standing on it", layers, {"sockets": socks}


# ------------------------------------------------------------------ missile
@piece("missile")
def missile():
    # 6 m missile, 64 cm thick, nose raised 12 degrees on an olive four-wheel launch carriage
    W, RED, OL, OL2, GR, DK = "#e3e3de", "#bd4a34", "#6b7048", "#565b3b", "#9a9ea4", "#3b3e40"
    def tube(n, r, z0, z1, c): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z")
    body = [tube("body", .32, -2.85, 1.75, W), tube("red", .332, .55, .72, RED), tube("c1", .33, -.75, -.68, GR), tube("c2", .33, -2.0, -1.93, GR),
            tube("tail", .29, -3.0, -2.84, GR), cyl("bore", [0, 0, -3.0], .2, .24, DK, axis="z", mode="sub")]
    nose = [grp("nose", [lathe("n", [0, 0, 0], [[.322, 0], [.29, .35], [.2, .75], [.1, 1.05], [.035, 1.2]], OL)], at=[0, 0, 1.75], rotate=[90, 0, 0])]
    def fin(n, z0, z1, z2, z3, r, c):
        return hull(n, [(x, y, z) for x, y, z in [(-.03, .25, z0), (.03, .25, z0), (-.03, .25, z1), (.03, .25, z1), (-.03, r, z2), (.03, r, z2), (-.03, r, z3), (.03, r, z3)]], c)
    for k in range(4):
        body.append(grp(f"tf{k}", [fin("f", -2.95, -1.9, -2.95, -2.6, .86, GR)], rotate=[0, 0, 45+90*k]))
        body.append(grp(f"mf{k}", [fin("f", -.7, .25, -.7, -.45, .55, GR)], rotate=[0, 0, 45+90*k]))
    at = [0, 1.5, .1]
    mis = [grp("airframe", body, at=at, rotate=[-12, 0, 0])]
    cap = [grp("warhead", nose, at=at, rotate=[-12, 0, 0])]
    cradle = [grp("cradle", [bx("beam", -.17, .17, -.56, -.4, -2.3, .9, OL), bx("saddle", -.27, .27, -.44, -.24, -1.75, -1.5, OL2), bx("saddle2", -.27, .27, -.44, -.24, .35, .6, OL2),
                             bx("rails", .17, .25, -.5, -.36, -2.3, .9, OL2, mirror="x")], at=at, rotate=[-12, 0, 0])]
    def und(z): return at[1]+(z-at[2])*math.tan(math.radians(12))-.51
    frame = [bx("sill", .42, .58, .34, .52, -1.75, 1.35, OL, mirror="x")]
    frame += [bx(f"cross{i}", -.55, .55, .36, .5, z-.08, z+.08, OL2) for i, z in enumerate((-1.6, -.5, .45, 1.2))]
    frame += [rod("s1", (.3, .45, -1.55), (.19, und(.45), .45), .065, OL, mirror="x"), rod("s2", (.3, .45, .45), (.19, und(-1.1), -1.1), .065, OL, mirror="x"),
              rod("post", (.2, .45, 1.2), (.14, und(.85), .85), .075, OL2, mirror="x"), cyl("pin", [0, .93, -.5], .08, .66, DK, axis="x")]
    R = .3
    frame += [cyl(f"axle{i}", [0, R+.04, z], .06, 1.5, DK, axis="x") for i, z in enumerate((-1.35, 1.0))]
    frame += [bx("hang", .44, .56, R, .4, z-.09, z+.09, OL2, mirror="x") for z in (-1.35, 1.0)]
    wl, wp = [], {}; n = 0
    for z in (1.0, -1.35):
        for x in (.76, -.76):
            n += 1; at_ = [x, R+.04, z]
            sh = [grp("tyre", [cyl("o", at_, R, .17, OL2, axis="x", round=.3), cyl("i", at_, R*.6, .4, DK, axis="x", mode="sub")]),
                  cyl("disc", at_, R*.62, .1, OL, axis="x"), cyl("hub", at_, R*.2, .22, DK, axis="x", round=.3)]
            wl.append(layer(f"Steel_wheel_{n}", "steel", sh, finish="painted", hollow=True)); wp[f"wheel_{n}"] = part([f"Steel_wheel_{n}"], "spin", at_, [1, 0, 0])
    # the wheels stand on the ground
    for w in wl:
        for s in w["shapes"]:
            for q in [s, *s.get("children", [])]:
                if "at" in q and q["at"][1] > .3: q["at"] = [q["at"][0], R, q["at"][2]]
    for p in wp.values(): p["pivot"][1] = R
    layers = [layer("Aluminium", "aluminium", mis, rough=.4, metal=.2, hollow=True, finish="painted"), layer("Steel_nose", "steel", cap, rough=.45, hollow=True, finish="painted"),
              layer("Steel", "steel", cradle+frame, rough=.55, hollow=True, finish="painted")]+wl
    return ("Missile 6 m on its launch carriage: olive nose cone, white body with a red band, mid and tail fins, raised on a braced olive frame with four wheels", layers,
            {"parts": wp, "sockets": {"flame": flame((0, 1.5-3.0*sn(12)+0.0, .1-3.0*cs(12)), .4)}})


# ------------------------------------------------------------------ torpedo
@piece("torpedo")
def torpedo():
    # 4.4 m long, 56 cm thick: dark blunt nose, olive body with brass bands, grey tail, four fins, two counter-turning screws
    OL, OL2, NAVY, BRASS, GR, DK = "#5d6b55", "#4c5847", "#2f3848", "#c59a45", "#7e858c", "#3c4046"
    Y, R = .42, .28
    def tube(n, r, z0, z1, c): return cyl(n, [0, Y, (z0+z1)/2], r, z1-z0, c, axis="z")
    def lz(n, prof, z, c): return grp(n, [lathe("l", [0, 0, 0], prof, c)], at=[0, Y, z], rotate=[90, 0, 0])
    nose = [lz("nose", [[R-.004, 0], [R-.01, .15], [R*.83, .34], [R*.55, .46], [R*.22, .52]], 1.68, NAVY)]
    body = [tube("body", R, -1.0, 1.7, OL), tube("j1", R+.006, .9, 1.0, OL2), tube("j2", R+.006, -.35, -.29, OL2), tube("lug", .09, 0, 0, OL2) if False else torus("plug", [0, Y+R, .3], .07, .022, DK),
            bx("panel", R-.03, R+.008, Y-.09, Y+.09, -.1, .5, OL2, round=.3, mirror="x")]
    brass = [tube("b1", R+.014, 1.62, 1.72, BRASS), tube("b2", R+.014, -1.06, -.96, BRASS), tube("b3", R+.012, .55, .6, BRASS), disc("tip", (0, Y, 2.18), (0, 0, 1), .055, .03, .05, BRASS)]
    tail = [lz("tail", [[.075, 0], [.11, .25], [R-.01, .98]], -2.0, GR)]
    for k in range(4):
        fin = hull("f", [(x, y, z) for x in (-.024, .024) for y, z in [(.08, -1.95), (.08, -1.2), (.415, -1.95), (.415, -1.66)]], GR)
        tail.append(grp(f"fin{k}", [fin], at=[0, Y, 0], rotate=[0, 0, 90*k]))
    tail.append(tube("shaft", .045, -2.3, -1.95, DK))
    props, parts = [], {}
    for i, (z, turn, rr) in enumerate([(-2.07, 0, .25), (-2.22, 45, .23)]):
        sh = [cyl("hub", [0, Y, z], .08, .11, BRASS, axis="z", round=.3)]
        for k in range(4):
            sh.append(grp(f"blade{k}", [box("bl", [0, rr*.55, 0], [.12, rr*.9, .035], BRASS, rotate=[0, 32 if i == 0 else -32, 0], round=1.0)], at=[0, Y, z], rotate=[0, 0, turn+90*k]))
        nm = f"Brass_propeller_{i+1}"
        props.append(layer(nm, "brass", sh)); parts[f"propeller_{i+1}"] = part([nm], "spin", [0, Y, z], [0, 0, 1])
    layers = [layer("Steel", "steel", body+tail, rough=.45, hollow=True, finish="painted"), layer("Steel_nose", "steel", nose, rough=.25, hollow=True, finish="painted"), layer("Brass", "brass", brass, hollow=True)]+props
    return "Torpedo 4.4 m: dark blunt nose, olive body with brass bands, tapered grey tail with four fins and two brass screws", layers, {"parts": parts}


# ------------------------------------------------------------------ star fighter
@piece("star_fighter")
def star_fighter():
    # our own design, 12 m long, 10.6 m span: long flat nose, bubble canopy, two side engines, swept wings with one gun each, two canted fins, on three skids
    H, H2, DK, OR, GR = "#c9ccd0", "#8e949d", "#3b3f47", "#d07a2e", "#a9aeb5"
    def sect(z, w, y0, y1, k=.55): return [(x, y, z) for x, y in [(w*k, y0), (-w*k, y0), (w, (y0+y1)/2), (-w, (y0+y1)/2), (w*k, y1), (-w*k, y1)]]
    nose = sect(6.0, .2, 1.72, 1.92)+sect(2.2, .85, 1.45, 2.4)
    mid = sect(2.2, .85, 1.45, 2.4)+sect(-1.0, 1.05, 1.4, 2.65)
    aft = sect(-1.0, 1.05, 1.4, 2.65)+sect(-4.6, .75, 1.6, 2.5)
    body = [hull("nose", nose, H), hull("mid", mid, H), hull("aft", aft, H),
            grp("lines", [bx("a", -2, 2, 1.0, 3, 3.9, 3.96, H), bx("b", -2, 2, 1.0, 3, 2.15, 2.21, H), bx("c", -2, 2, 1.0, 3, -2.2, -2.14, H), bx("d", -2, 2, 1.93, 1.99, -5, 6.5, H)], mode="seam", blend=.05)]
    trim = [hull("stripe", [(x, y, z) for x in (-.14, .14) for y, z in [(1.9, 4.6), (2.4, 2.6), (2.0, 4.6), (2.52, 2.6)]], OR),
            bx("chin", -.5, .5, 1.32, 1.6, -.5, 2.0, DK, round=.3), bx("spine", -.35, .35, 2.5, 2.85, -3.8, -1.0, H2, round=.4)]
    can = [(x, y, z) for x, y, z in [(.3, 2.2, 3.2), (.6, 2.3, 1.4), (.58, 2.4, -.7), (.22, 3.02, 1.3), (.24, 3.05, .1)] for x in (x, -x)]
    canopy = [hull("glass", can, "#33506b", soft=.12)]
    frame = [rod("f1", (.0, 3.04, 1.3), (.0, 3.07, .1), .07, H2), rod("f2", (.24, 3.01, 1.3), (.6, 2.3, 1.45), .065, H2, mirror="x"), rod("f3", (-.24, 3.02, 1.3), (.24, 3.02, 1.3), .065, H2),
             rod("f4", (.24, 3.03, .1), (.6, 2.42, -.7), .065, H2, mirror="x"), rod("f5", (.24, 3.02, 1.3), (.24, 3.05, .1), .06, H2, mirror="x"), rod("f6", (.24, 3.0, 1.3), (.3, 2.22, 3.15), .06, H2, mirror="x")]
    eng, wing, gun, fins, socks = [], [], [], [], {}
    for s, nm in ((1, "l"), (-1, "r")):
        x = s*1.55
        eng += [grp("pod", [cyl("tube", [x, 2.0, -2.2], .66, 4.2, H, axis="z", round=.12), cyl("intake", [x, 2.0, .0], .46, 1.0, DK, axis="z", mode="sub")]),
                cyl("lip", [x, 2.0, -.28], .7, .32, H2, axis="z") if False else grp("lip", [cyl("o", [x, 2.0, -.2], .72, .3, H2, axis="z", round=.3), cyl("i", [x, 2.0, -.2], .5, 1, DK, axis="z", mode="sub")]),
                cyl("spin", [x, 2.0, -.45], .16, .4, H2, axis="z", round=.6),
                grp("nozzle", [cyl("o", [x, 2.0, -4.55], .56, .7, DK, axis="z", round=.1), cyl("i", [x, 2.0, -4.95], .38, .8, "#22242a", axis="z", mode="sub")]),
                cyl("band", [x, 2.0, -3.5], .7, .25, DK, axis="z"), cyl("band2", [x, 2.0, -1.2], .69, .1, OR, axis="z")]
        socks[f"flame_{nm}"] = flame((x, 2.0, -4.75), .7)
        V = [(s*a, y, z) for a, y, z in [(2.0, 1.84, -.2), (2.0, 2.06, -.2), (2.0, 1.84, -3.9), (2.0, 2.06, -3.9), (5.1, 1.89, -2.7), (5.1, 2.01, -2.7), (5.1, 1.89, -3.9), (5.1, 2.01, -3.9)]]
        wing.append(hull("wing", V, H))
        wing.append(hull("patch", [(s*a, y, z) for a in (3.0, 3.7) for y, z in [(1.83, -1.9), (2.085, -1.9), (1.83, -3.2), (2.085, -3.2)]], H2))
        wing.append(rod("flap", (s*2.2, 2.0, -3.35), (s*4.9, 1.97, -3.4), .065, DK))
        gx = s*5.18
        gun += [cyl("pod", [gx, 1.95, -3.0], .2, 1.9, H2, axis="z", round=.3), cyl("barrel", [gx, 1.95, -.9], .09, 2.4, DK, axis="z"), cyl("muzzle", [gx, 1.95, .35], .14, .3, H2, axis="z", round=.2), cyl("ring", [gx, 1.95, -1.9], .13, .25, H2, axis="z")]
        fins.append(hull("fin", [(s*a+t, y, z) for t in (-.07, .07) for a, y, z in [(1.7, 2.45, -2.0), (1.7, 2.45, -4.4), (2.45, 4.0, -3.7), (2.45, 4.0, -4.55)]], H))
        fins.append(hull("fintip", [(s*a+t, y, z) for t in (-.085, .085) for a, y, z in [(2.21, 3.5, -3.3), (2.21, 3.5, -4.5), (2.36, 3.82, -3.6), (2.36, 3.82, -4.52)]], OR))
    gear = [rod("fs", (0, 1.6, 3.0), (0, .2, 3.2), .11, H2), bx("fk", -.2, .2, 0, .2, 2.8, 3.6, DK, round=.4),
            rod("ms", (1.5, 1.6, -2.6), (1.9, .2, -2.7), .12, H2, mirror="x"), bx("mk", 1.68, 2.12, 0, .2, -3.2, -2.2, DK, round=.4, mirror="x")]
    hinge = [0, 2.42, -.7]
    layers = [layer("Aluminium", "aluminium", body+wing+fins+eng+trim+gear, rough=.45, metal=.2, hollow=True, finish="painted"), layer("Steel", "steel", gun, rough=.45, hollow=True),
              layer("Clear_glass_canopy", "clear_glass", canopy), layer("Aluminium_canopy", "aluminium", frame, rough=.45, finish="painted")]
    return ("Star fighter of our own design, 12 m: long flat nose, bubble canopy, two side engines, swept wings with one long gun on each tip, two canted tail fins, landing skids", layers,
            {"parts": {"canopy": part(["Clear_glass_canopy", "Aluminium_canopy"], "hinge", hinge, [1, 0, 0])}, "sockets": socks})


# ------------------------------------------------------------------ triangular alien ship
@piece("alien_ship_triangular")
def alien_ship_triangular():
    # 13 m long, 11 m wide: flat grey arrowhead with a forked nose, long canopy, two canted fins, three skids
    H, H2, H3, DK, RED, VI = "#8d909d", "#666978", "#adb0bb", "#30323b", "#c04a40", "#5f86a8"
    def half(s): return [(s*x, y, z) for x, y, z in [(0, .9, 1.6), (0, 2.3, .8), (0, .9, -5.4), (0, 2.25, -5.0), (.75, 1.15, 7.0), (.95, 1.3, 7.0), (.5, 1.3, 6.2),
                                                     (5.6, 1.1, -4.3), (5.6, 1.4, -4.3), (4.7, 1.2, -5.7), (1.8, .9, -5.2), (1.7, 2.15, -4.6), (1.5, 2.05, .2), (2.6, .95, -2.0)]]
    body = [hull("r", half(1), H), hull("l", half(-1), H)]
    def skin(n, c, s, pts, g=.04): return grp(n, [hull("s", half(s), c, grow=g), hull("r", [(s*x, y, z) for x, z in pts for y in (.5, 3.5)], c, mode="intersect")])
    marks = []
    for s in (1, -1):
        body += [skin("wingpanel", H2, s, [(2.1, -.4), (4.5, -3.6), (3.6, -4.6), (2.1, -3.8)]), skin("prong", H3, s, [(.62, 6.2), (.9, 6.4), (1.9, 2.0), (1.1, 1.8)]),
                 skin("rear", H3, s, [(.3, -3.9), (1.5, -3.9), (1.5, -5.6), (.3, -5.6)])]
        marks += [skin("chev", RED, s, [(3.6, -2.7), (4.0, -3.1), (3.4, -3.6), (3.2, -3.3)], .06), skin("tipmark", RED, s, [(.6, 4.6), (1.2, 4.2), (1.35, 3.5), (.6, 4.1)], .06)]
        body.append(hull("intake", [(s*x, y, z) for x, y, z in [(1.4, 1.7, .2), (2.3, 1.6, -.3), (1.4, 2.35, -.4), (2.2, 2.05, -.8), (1.4, 1.7, -3.4), (2.3, 1.6, -3.2), (1.5, 2.3, -3.0), (2.2, 2.0, -3.0)]], H3))
        body.append(hull("fin", [(s*a+t, y, z) for t in (-.08, .08) for a, y, z in [(2.3, 1.6, -2.6), (2.3, 1.5, -5.0), (3.2, 3.2, -4.6), (3.2, 3.2, -5.3)]], H2))
        body.append(obox("mouth", (s*1.82, 1.9, .0), (s*.5, .25, .83), .55, .3, .35, DK, mode="sub"))
    can = [(x, y, z) for x, y, z in [(.22, 1.85, 3.9), (1.0, 2.2, 1.2), (.95, 2.3, -1.9), (.36, 3.3, 1.0), (.4, 3.3, -.8), (.4, 1.3, 1.5), (.5, 1.6, -1.8)] for x in (x, -x)]
    glass = [hull("glass", can, VI, soft=.1)]
    frame = [rod("top", (0, 3.32, 1.0), (0, 3.32, -.8), .08, H3), rod("a", (.37, 3.28, 1.0), (.24, 1.88, 3.85), .085, H3, mirror="x"), rod("b", (.37, 3.28, 1.0), (1.01, 2.22, 1.2), .085, H3, mirror="x"),
             rod("c", (.41, 3.28, -.8), (.96, 2.32, -1.9), .085, H3, mirror="x"), rod("d", (-.36, 3.29, 1.0), (.36, 3.29, 1.0), .085, H3), rod("e", (-.4, 3.29, -.8), (.4, 3.29, -.8), .085, H3),
             rod("g", (1.01, 2.22, 1.2), (.96, 2.32, -1.9), .1, H3, mirror="x"), rod("h", (.24, 1.88, 3.85), (1.01, 2.22, 1.2), .085, H3, mirror="x")]
    nose = [hull("chin", [(x, y, z) for x, y, z in [(.6, .95, 1.4), (.6, 1.8, 1.4), (.14, 1.25, 4.0), (.14, 1.7, 3.7)] for x in (x, -x)], DK)]
    strip = [bx("lamp", 3.0, 4.3, 1.1, 1.3, -5.45, -4.9, "#bfe0ee", mirror="x")] if False else []
    eng, socks = [], {}
    for i, x in enumerate((-1.0, 1.0)):
        eng.append(grp("noz", [bx("o", x-.6, x+.6, 1.15, 1.9, -5.75, -4.9, DK, round=.3), bx("i", x-.45, x+.45, 1.3, 1.75, -6.2, -5.35, "#1c1e26", mode="sub", round=.3)]))
        socks[f"flame_{i+1}"] = flame((x, 1.52, -5.6), .7)
    gear = [rod("fs", (.0, 1.3, 2.2) , (.0, .15, 2.4), .14, H2), bx("fk", -.25, .25, 0, .18, 1.9, 2.9, DK, round=.4),
            rod("ms", (2.3, 1.1, -3.2), (2.7, .15, -3.3), .15, H2, mirror="x"), bx("mk", 2.45, 2.95, 0, .18, -3.9, -2.7, DK, round=.4, mirror="x")]
    layers = [layer("Aluminium", "aluminium", body+gear, rough=.45, metal=.35, hollow=True, finish="painted"), layer("Aluminium_marks", "aluminium", marks, rough=.5, finish="painted", hollow=True),
              layer("Steel", "steel", eng+nose, rough=.45, hollow=True), layer("Clear_glass", "clear_glass", glass), layer("Aluminium_frame", "aluminium", frame, rough=.4, metal=.4)]
    return "Triangular alien ship 13 m, own design: flat grey arrowhead with a forked nose, long dark canopy, raised side ducts, two canted fins, red patches, three skids", layers, {"sockets": socks}


# ------------------------------------------------------------------ escape pod
@piece("escape_pod")
def escape_pod():
    # 3.6 m long, 3 m across: white egg with a round dome window, side ports, top fin, side thruster, three rear nozzles, three feet
    W, W2, GR, DK, OR = "#e3e2dd", "#c6c5be", "#8b9097", "#3a3d44", "#c46a3a"
    Y, Z = 1.75, 0
    prof = [[.8, -1.4], [1.2, -1.05], [1.4, -.3], [1.38, .3], [1.18, .95], [.82, 1.4]]
    def rz(z): return float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof]))
    body = [grp("egg", [lathe("l", [0, 0, 0], prof, W)], at=[0, Y, 0], rotate=[90, 0, 0])]
    body += [grp("seams", [bx("a", -2, 2, 0, 4, -.72, -.68, W), bx("b", -2, 2, 0, 4, .68, .72, W), bx("c", -2, 2, Y-.02, Y+.02, -2, .68, W), bx("d", -.02, .02, 0, 4, -2, -.7, W)], mode="seam", blend=.04)]
    def on(a, z, out=0):
        """a: degrees round the axis from the top toward +x."""
        r = rz(z); slope = (rz(z+.08)-rz(z-.08))/.16
        nr = unit([sn(a), cs(a), -slope]); return np.array([r*sn(a), Y+r*cs(a), z])+nr*out, nr
    frames, glass = [], []
    frames += [grp("collar", [cyl("o", [0, Y, 1.42], .9, .22, GR, axis="z", round=.3), cyl("i", [0, Y, 1.5], .7, .4, DK, axis="z", mode="sub")])]
    glass += [grp("dome", [ball("b", [0, Y, 1.3], [1.46, 1.46, 1.05], "#2e4355"), bx("front", -1, 1, Y-1, Y+1, 1.42, 2.2, "#2e4355", mode="intersect")])]
    for i, (a, z, w, h) in enumerate([(52, .55, .55, .38), (-52, .55, .55, .38), (138, .6, .34, .28), (-105, -.25, .34, .34)]):
        p, nr = on(a, z)
        frames.append(obox(f"wf{i}", p, nr, w+.14, h+.14, .1, GR, round=.4)); glass.append(obox(f"w{i}", p+nr*.045, nr, w, h, .06, "#2e4355", round=.35))
    for i, (a, z, c) in enumerate([(100, .25, OR), (20, -.1, GR), (-30, .3, W2), (70, -.9, W2), (-75, .95, GR), (25, .98, OR), (160, -.3, W2), (-140, .1, GR)]):
        p, nr = on(a, z, -.01)
        frames.append(obox(f"pl{i}", p, nr, .34 if c != OR else .24, .24, .08, c, round=.3))
    fin = [hull("fin", [(x, y, z) for x in (-.14, .14) for y, z in [(Y+1.2, .2), (Y+1.2, -1.15), (Y+1.95, -.55), (Y+1.95, -1.15)]], W),
           bx("finbox", -.19, .19, Y+1.7, Y+2.1, -1.32, -1.0, DK, round=.2), bx("stripe", -.155, .155, Y+1.5, Y+1.66, -1.17, -.45, OR)]
    pod = [cyl("tube", [1.5, Y-.3, -.4], .36, 1.35, W, axis="z", round=.35),
           cyl("eye", [1.5, Y-.3, .34], .22, .16, DK, axis="z", round=.3), cyl("ring", [1.5, Y-.3, -.5], .39, .14, GR, axis="z"),
           grp("pn", [cyl("o", [1.5, Y-.3, -1.22], .27, .4, DK, axis="z"), cyl("i", [1.5, Y-.3, -1.45], .18, .4, "#202228", axis="z", mode="sub")])]
    eng = [cyl("plate", [0, Y, -1.42], .86, .18, GR, axis="z", round=.2)]
    socks = {"flame_1": flame((1.5, Y-.3, -1.4), .35)}
    for i, a in enumerate((0, 120, 240)):
        x, y = .45*sn(a), Y+.45*cs(a)
        eng.append(grp(f"n{i}", [lathe("o", [0, 0, 0], [[.2, 0], [.34, .45]], DK), lathe("i", [0, 0, 0], [[.11, .1], [.27, .55]], "#202228", mode="sub")], at=[x, y, -1.4], rotate=[-90, 0, 0]))
        socks[f"flame_{i+2}"] = flame((x, y, -1.82), .45)
    feet = [rod("l1", (0, Y-1.0, .7), (0, .1, .95), .1, GR), cyl("f1", [0, .06, .95], .24, .12, DK, round=.3),
            rod("l2", (.75, Y-.95, -.65), (1.05, .1, -.85), .1, GR, mirror="x"), cyl("f2", [1.05, .06, -.85], .24, .12, DK, round=.3, mirror="x")]
    layers = [layer("Aluminium", "aluminium", body+fin+pod, rough=.45, metal=.1, hollow=True, finish="painted"), layer("Steel", "steel", frames+eng+feet, rough=.45, hollow=True),
              layer("Clear_glass", "clear_glass", glass)]
    return "Escape pod 3.6 m, own design: white egg hull with a round dome window in front, side ports, top fin, side thruster, three rear nozzles, three feet", layers, {"sockets": socks}


# ------------------------------------------------------------------ planets
def surf(R, lat, lon): return np.array([R*cs(lat)*sn(lon), R+R*sn(lat), R*cs(lat)*cs(lon)])
def patch(n, R, g, c, spots):
    """A patch of the globe's own surface: where the balls at (lat, lon, width) reach."""
    reg = grp("region", [ball(f"s{i}", P(*surf(R, a, o)), round(w, 4), c, blend=.008) for i, (a, o, w) in enumerate(spots)], mode="intersect")
    return grp(n, [ball("skin", [0, R, 0], 2*(R+g), c), reg])

@piece("mars_planet")
def mars_planet():
    # a model globe 50 cm across (a large teaching globe): rust red with few dark regions and a white north cap
    R = .25; RUST, D1, D2, L, ICE = "#c4683a", "#96482e", "#7a3b2a", "#d5804b", "#f1ece6"
    g = [ball("globe", [0, R, 0], 2*R, RUST)]
    g += [patch("light", R, .0008, L, [(8, -15, .2), (-5, 0, .17), (22, -35, .13), (-35, 130, .2), (30, 170, .18)]),
          patch("dark1", R, .0016, D1, [(42, 58, .17), (32, 72, .14), (48, 40, .09), (18, 82, .1), (-18, 45, .11), (-24, 62, .13), (-20, 80, .09), (10, -110, .2), (-30, -90, .14)]),
          patch("dark2", R, .0024, D2, [(-23, 12, .075), (-27, 28, .085), (-24, 43, .07), (-32, 52, .06), (40, 62, .085), (35, 71, .07), (-50, -20, .12), (5, 140, .13)])]
    ice = [patch("cap", R, .0035, ICE, [(90, 0, .17), (77, 30, .075), (79, -60, .06)])]
    return ("Model of the planet Mars, 50 cm globe: rust red with darker highlands, pale plains and a white polar cap",
            [layer("Plastic", "plastic", g, rough=.75, hollow=True, finish="painted"), layer("Plastic_ice", "plastic", ice, rough=.6, hollow=True, finish="painted")],
            {"depicts": "mars", "mount": "surface", "is": "globe"})

@piece("saturn_planet")
def saturn_planet():
    # a model 1.15 m across the rings, globe 50 cm: cream bands, two-part ring with a gap, tilted 20 degrees, ring held by thin struts
    R = .25; CREAM, B1, B2, B3, RG1, RG2, RG3 = "#e8d3a0", "#d3b078", "#f1e3bd", "#b99667", "#cdb58a", "#e3d0a6", "#8f7a5c"
    tilt = [6, 0, 18]
    from he01 import rot
    g = [ball("globe", [0, 0, 0], 2*R, CREAM)]
    def band(n, y0, y1, c, grow): return grp(n, [ball("s", [0, 0, 0], 2*(R+grow), c), bx("slab", -R-.02, R+.02, y0, y1, -R-.02, R+.02, c, mode="intersect")])
    g += [band("a", .19, .26, B3, .0012), band("b", .13, .165, B2, .0016), band("c", .065, .11, B1, .0012), band("d", .015, .045, B2, .0016), band("e", -.075, -.035, B1, .0012),
          band("f", -.135, -.11, B3, .0016), band("h", -.26, -.19, B1, .0012)]
    def flat(n, r0, r1, c, t=.012): return grp(n, [cyl("o", [0, 0, 0], r1, t, c), cyl("i", [0, 0, 0], r0, .1, c, mode="sub")])
    ring_ = [flat("inner", .325, .375, RG3), flat("main", .372, .47, RG2, .014), flat("outer", .495, .575, RG1), flat("edge", .535, .548, RG3, .013)]
    ring_ += [rod(f"hold{i}", (.455*cs(a), 0, .455*sn(a)), (.52*cs(a), 0, .52*sn(a)), .0062, RG3) for i, a in enumerate((60, 150, 240, 330))]
    struts = [rod(f"strut{i}", (.235*cs(a), 0, .235*sn(a)), (.335*cs(a), 0, .335*sn(a)), .0062, RG3) for i, a in enumerate((200, 260, 320, 80))]
    n = rot(tilt) @ np.array([0, 1.0, 0])
    ext = .575*math.sqrt(max(0, 1-n[1]**2))
    H = max(R+.0016, ext+.01)
    wrap = lambda nm, kids: grp(nm, kids, at=[0, round(H, 4), 0], rotate=tilt)
    return ("Model of the planet Saturn: banded cream globe 50 cm with its flat ring in two parts and a dark gap, tilted",
            [layer("Plastic", "plastic", [wrap("globe", g)], rough=.6, hollow=True, finish="painted"), layer("Plastic_ring", "plastic", [wrap("rings", ring_+struts)], rough=.55, finish="painted")],
            {"depicts": "saturn", "mount": "surface", "is": "globe"})


# ------------------------------------------------------------------ motor home
@piece("motor_home")
def motor_home():
    # coachbuilt motor home 7.2 m long, 2.35 m wide, 3.15 m high: van cab, bunk over the cab, cream box with tan skirt and brown swoosh
    CR, CR2, TAN, BRN, DK, GLS, CHR = "#f0e9d6", "#e2d9c0", "#b49b78", "#7d5b40", "#2e3035", "#34424f", "#c9ced3"
    R = .37; zf, zr = 2.55, -1.75
    def arches(c=DK): return [cyl(f"arch{i}", [0, R, z], R+.09, 4, c, axis="x", mode="sub") for i, z in enumerate((zf, zr))]
    cabp = [(3.6, .48), (3.6, 1.12), (3.42, 1.32), (2.75, 1.52), (2.05, 2.2), (1.1, 2.22), (1.1, .48)]
    overp = [(1.1, 2.12), (2.85, 2.12), (3.12, 2.42), (2.98, 2.98), (2.7, 3.08), (1.1, 3.08)]
    cab = grp("cab", [side("o", cabp, CR, 0, .07), bx("w", -1.07, 1.07, .3, 2.4, 1.0, 3.7, CR, mode="intersect", round=.2)]+arches())
    winz = [(-.55, .5, 1.75, 2.35), (-1.45, -1.0, 1.75, 2.45), (-3.1, -2.2, 1.8, 2.45)]
    coach = [bx("box", -1.17, 1.17, .62, 3.08, -3.6, 1.2, CR, round=.08),
             grp("over", [side("o", overp, CR, 0, .08), bx("w", -1.17, 1.17, 2.0, 3.2, 1.0, 3.2, CR, mode="intersect", round=.15)])]
    holes = [bx("hr", 1.12, 1.4, y0, y1, z0, z1, DK, mode="sub") for z0, z1, y0, y1 in (winz[0], winz[2])]
    holes += [bx("hl", -1.4, -1.12, y0, y1, z0, z1, DK, mode="sub") for z0, z1, y0, y1 in winz]
    holes += [bx("doorway", 1.11, 1.4, .68, 2.62, -1.55, -.85, DK, mode="sub"), bx("hb", -.55, .55, 1.85, 2.45, -3.7, -3.55, DK, mode="sub"),
              bx("cs", 1.02, 1.3, 2.42, 2.75, 1.45, 2.3, DK, mode="sub", mirror="x")]
    coach = grp("coach", coach+holes+arches())
    cabm = grp("cabin", [cab, side("g", [(2.62, 1.58), (2.03, 2.12), (1.2, 2.12), (1.2, 1.55)], "#555a60", 0, .02, mode="sub")])
    shellp = [cabm, coach, bx("seam", -1.2, 1.2, .5, 3.2, 1.18, 1.21, "#c9c0a8", mode="seam", blend=.012)]
    def stripe(n, z0, z1, y0, y1, c, t=.012): return bx(n, -1.17-t, 1.17+t, y0, y1, z0, z1, c, mirror=None)
    def flank(n, z0, z1, y0, y1, c, x=1.17, **k): return bx(n, x-.02, x+.014, y0, y1, z0, z1, c, mirror="x", **k)
    deco = [flank("s1", -3.5, -1.57, 1.38, 1.46, BRN), flank("s2", -.83, 1.0, 1.38, 1.46, BRN), flank("s3", -3.5, -1.57, 1.22, 1.29, TAN), flank("s4", -.83, .4, 1.22, 1.29, TAN),
            grp("swoosh", [box("sw", [1.172, 1.63, .45], [.04, .07, 1.3], BRN, rotate=[-22, 0, 0]), box("sw2", [1.172, 1.5, .1], [.04, .05, 1.0], TAN, rotate=[-18, 0, 0])], mirror="x"),
            grp("skirt", [bx("sk", -1.19, 1.19, .56, .98, -3.62, 1.15, TAN, round=.1), bx("dw", 1.0, 1.4, .3, 1.2, -1.56, -.84, TAN, mode="sub")]+arches()),
            grp("cabskirt", [side("o", cabp, TAN, .014, .07), bx("w", -1.09, 1.09, .48, .9, 1.1, 3.62, TAN, mode="intersect")]+arches()),
            bx("awning", 1.16, 1.27, 2.68, 2.82, -2.5, .9, "#d5cdb8", round=.5)]
    door = [grp("door", [bx("leaf", 1.12, 1.175, .69, 2.61, -1.54, -.86, CR2), bx("dw", 1.0, 1.3, 1.78, 2.35, -1.4, -1.0, DK, mode="sub"),
                         bx("low", 1.16, 1.19, .69, .98, -1.54, -.86, TAN), rod("h", (1.19, 1.42, -.95), (1.19, 1.42, -1.1), .025, CHR, round_=1)])]
    dglass = [bx("dpane", 1.135, 1.155, 1.77, 2.36, -1.41, -.99, GLS)]
    glass = [bx("wr0", 1.12, 1.14, winz[0][2], winz[0][3], winz[0][0], winz[0][1], GLS), bx("wr2", 1.12, 1.14, winz[2][2], winz[2][3], winz[2][0], winz[2][1], GLS)]
    glass += [bx("wl", -1.14, -1.12, y0, y1, z0, z1, GLS) for z0, z1, y0, y1 in winz]
    glass += [bx("wb", -.55, .55, 1.85, 2.45, -3.58, -3.56, GLS), slab("screen", (2.68, 1.6), (2.1, 2.15), 1.92, GLS, t=.06),
              bx("cabside", 1.05, 1.082, 1.55, 2.08, 1.3, 1.95, GLS, mirror="x"),
              hull("cabfront", [(x, y, z) for x in (1.072, 1.082) for y, z in [(1.55, 2.0), (2.08, 2.0), (1.55, 2.5)]], GLS),
              hull("cabfront2", [(-x, y, z) for x in (1.072, 1.082) for y, z in [(1.55, 2.0), (2.08, 2.0), (1.55, 2.5)]], GLS),
              bx("over_side", 1.12, 1.14, 2.42, 2.75, 1.45, 2.3, GLS, mirror="x"),
              grp("bunk", [box("b", [0, 2.7, 3.04], [1.7, .34, .07], GLS, rotate=[-14, 0, 0], round=.6)])]
    fr = []
    for x, z0, z1, y0, y1 in [(1.17, *winz[0]), (1.17, *winz[2]), *[(-1.17, *w) for w in winz]]:
        fr.append(grp("frame", [bx("o", x-.02, x+.022, y0-.06, y1+.06, z0-.06, z1+.06, DK, round=.6), bx("i", x-.3, x+.3, y0, y1, z0, z1, DK, mode="sub"),
                                bx("m", x-.01, x+.012, y0-.02, y1+.02, (z0+z1)/2-.018, (z0+z1)/2+.018, DK)]))
    fr.append(grp("bunkframe", [box("o", [0, 2.7, 3.015], [1.82, .46, .07], DK, rotate=[-14, 0, 0], round=.6), box("i", [0, 2.7, 3.05], [1.68, .32, .3], DK, rotate=[-14, 0, 0], mode="sub")]))
    trim = [bx("bumperf", -1.09, 1.09, .42, .66, 3.5, 3.72, DK, round=.5), bx("bumperr", -1.15, 1.15, .5, .7, -3.74, -3.55, DK, round=.4),
            bx("grille", -.6, .6, .74, 1.02, 3.58, 3.625, DK, round=.3), grp("bars", [bx("b", -.56, .56, .86, .9, 3.6, 3.645, CHR)], repeat=lin(1, 3, 1, 0, .08, 0)),
            bx("chassis", -.8, .8, .4, .7, -3.3, 3.2, DK)]
    trim += [rod("mstalk", (1.05, 1.7, 2.45), (1.33, 1.75, 2.5), .03, DK, mirror="x"), bx("mirror", 1.27, 1.39, 1.55, 1.95, 2.45, 2.55, DK, round=.6, mirror="x")]
    lamps = [bx("head", .66, .98, .82, 1.04, 3.55, 3.63, "#eef2f4", round=.4, mirror="x"), bx("blink", .99, 1.07, .82, 1.04, 3.5, 3.615, "#e8952f", mirror="x"),
             bx("tail", .9, 1.06, .85, 1.3, -3.645, -3.55, "#c0322c", round=.3, mirror="x"), grp("markers", [bx("mk", -.05, .05, 2.97, 3.03, 2.9, 3.02, "#e8952f")], repeat=lin(3, 1, 1, .22, 0, 0))]
    roof = [bx("ac", -.5, .5, 3.05, 3.3, -.55, .45, "#d9d9d3", round=.4), bx("vent", -.3, .3, 3.05, 3.17, -2.4, -1.8, "#c4c6c4", round=.4), bx("vent2", -.25, .25, 3.05, 3.15, 1.4, 1.9, "#c4c6c4", round=.4)]
    rail = [rod("rl", (1.02, 3.22, -3.4), (1.02, 3.22, .9), .037, CHR, mirror="x"), grp("posts", [rod("p", (1.02, 3.04, -1.25), (1.02, 3.22, -1.25), .037, CHR)], repeat=lin(1, 1, 4, 0, 0, 1.43), mirror="x"),
            rod("lad", (.72, .8, -3.68), (.72, 3.2, -3.68), .037, CHR), rod("lad2", (.99, .8, -3.68), (.99, 3.2, -3.68), .037, CHR)]
    rail += [rod(f"rung{j}", (.72, 1.0+.4*j, -3.68), (.99, 1.0+.4*j, -3.68), .037, CHR) for j in range(6)]
    rail += [rod("ladfix", (.72, y, -3.68), (.72, y, -3.55), .037, CHR) for y in (1.6, 2.9)]+[rod("ladfix2", (.99, y, -3.68), (.99, y, -3.55), .037, CHR) for y in (1.6, 2.9)]
    wl, wp = wheels([(.95, zf, R, .25), (.99, zr, R, .3)], rim=CHR, kind="cap", metal="steel")
    layers = [layer("Steel", "steel", shellp+deco, rough=.35, metal=.15, hollow=True, finish="painted"), layer("Aluminium_door", "aluminium", door, rough=.4, finish="painted", hollow=True),
              layer("Aluminium_roof", "aluminium", roof+rail, rough=.4, metal=.4, hollow=True), layer("Clear_glass", "clear_glass", glass), layer("Clear_glass_door", "clear_glass", dglass),
              layer("Plastic_trim", "plastic", trim+fr, rough=.55, hollow=True), layer("Plastic_lamps", "plastic", lamps, rough=.15)]+wl
    return ("Motor home 7.2 m: van cab, bunk with a wide window over it, cream living box with tan skirt and brown swoosh stripes, side door, roof unit and rails, rear ladder", layers,
            {"parts": {**wp, "door": part(["Aluminium_door", "Clear_glass_door"], "hinge", [1.16, 1.65, -.86], [0, 1, 0])}, "setting": ["road"]})


# ------------------------------------------------------------------ steam car
@piece("steam_car")
def steam_car():
    # 4.2 m open steam tourer of about 1905: black boiler bonnet, brass nose and lamps, varnished wood body, buttoned leather benches, spoked wheels
    WOOD, WOOD2, BK, BRASS, LEA, LEA2, SPOKE = "#9a5a31", "#7a4424", "#393b43", "#d0a447", "#5a3a2a", "#452c20", "#b9803f"
    R = .48; zf, zr = 1.4, -1.25; tw = .84
    frame = [bx("rail", .36, .46, .52, .66, -1.85, 1.95, BK, mirror="x"), bx("cross", -.4, .4, .54, .64, 1.7, 1.82, BK), bx("floor", -.62, .62, .62, .72, -1.7, .6, BK),
             cyl("axf", [0, R, zf], .045, 1.6, BK, axis="x"), cyl("axr", [0, R, zr], .045, 1.6, BK, axis="x"),
             bx("spring", .36, .46, R, .56, zf-.06, zf+.06, BK, mirror="x"), bx("spring2", .36, .46, R, .56, zr-.06, zr+.06, BK, mirror="x")]
    hood = [grp("bonnet", [bx("b", -.36, .36, .66, 1.12, .62, 1.72, BK, round=.1), cyl("top", [0, 1.1, 1.17], .36, 1.1, BK, axis="z")]),
            bx("dash", -.72, .72, .7, 1.36, .5, .66, WOOD2, round=.15)]
    bands = [grp("band", [cyl("o", [0, 1.1, z], .378, .045, BRASS, axis="z"), cyl("i", [0, 1.1, z], .34, .2, BRASS, axis="z", mode="sub"), bx("k", -.5, .5, 1.1, 1.6, z-.1, z+.1, BRASS, mode="intersect"),
                          ]) for z in (.95, 1.35)]
    bands += [bx("bandside", .355, .372, .68, 1.11, z-.022, z+.022, BRASS, mirror="x") for z in (.95, 1.35)]
    nose = [grp("radiator", [bx("r", -.38, .38, .66, 1.5, 1.7, 1.86, BRASS, round=.3), bx("core", -.29, .29, .74, 1.36, 1.82, 1.95, "#2b2620", mode="sub", round=.1)]),
            grp("slats", [bx("s", -.29, .29, 1.033, 1.068, 1.8, 1.835, BRASS)], repeat=lin(1, 5, 1, 0, .12, 0)), cyl("cap", [0, 1.53, 1.78], .07, .1, BRASS, round=.3), rod("knob", (-.11, 1.58, 1.78), (.11, 1.58, 1.78), .024, BRASS)]
    lamps, lens = [], []
    for s in (1, -1):
        lamps += [rod("lbr", (s*.36, .9, 1.78), (s*.55, 1.02, 1.9), .03, BRASS), cyl("lamp", [s*.57, 1.08, 1.9], .14, .22, BRASS, axis="z", round=.4), cyl("top", [s*.57, 1.23, 1.9], .05, .1, BRASS, round=.3),
                  rod("sbr", (s*.7, 1.2, .58), (s*.82, 1.22, .6), .025, BRASS), bx("side", s*.84-.07, s*.84+.07, 1.16, 1.38, .53, .67, BRASS, round=.3), cyl("sc", [s*.84, 1.42, .6], .045, .09, BRASS, round=.3)]
        lens += [cyl("lens", [s*.57, 1.08, 2.015], .11, .04, "#e8eef2", axis="z", round=.3), bx("slens", s*.84-.045, s*.84+.045, 1.2, 1.34, .66, .685, "#e8eef2")]
    tub = [grp("tub", [bx("o", -.74, .74, .68, 1.34, -1.82, .52, WOOD, round=.12), bx("front_in", -.66, .66, .76, 1.8, -.52, .44, WOOD2, mode="sub"), bx("rear_in", -.66, .66, .76, 1.8, -1.74, -.68, WOOD2, mode="sub"),
                       bx("entry", .6, .9, 1.02, 1.8, -.12, .34, WOOD2, mode="sub", round=.4, mirror="x"),
                       grp("panels", [bx("a", -1, 1, .84, 1.3, -.2, -.17, WOOD), bx("b", -1, 1, .84, 1.3, -.98, -.95, WOOD), bx("c", -1, 1, .84, .87, -2, .6, WOOD)], mode="seam", blend=.018)])]
    rim = [rod("cap", (s*.70, 1.35, -1.78), (s*.70, 1.35, -.14), .036, BRASS, round_=1) for s in (1, -1)] + [rod("capb", (-.70, 1.35, -1.78), (.70, 1.35, -1.78), .036, BRASS, round_=1)]
    seats = []
    for z, yb in ((-.52, 0), (-1.66, .04)):
        seats += [bx("cush", -.65, .65, .74, 1.02, z+.04, z+.52, LEA, round=.4), bx("back", -.68, .68, .9, 1.6+yb, z-.12, z+.06, LEA2, round=.6)]
        seats += [rod(f"roll{j}", (-.54+.18*j, 1.05, z+.08), (-.54+.18*j, 1.55+yb, z+.06), .085, LEA, round_=1) for j in range(7)]
        seats += [rod("toproll", (-.64, 1.62+yb, z-.02), (.64, 1.62+yb, z-.02), .075, LEA, round_=1)]
    fold = [rod(f"fold{j}", (-.7, y, z), (.7, y, z), .085, c, round_=1) for j, (y, z, c) in enumerate([(1.42, -1.95, "#2f2b28"), (1.56, -2.02, "#3a342f"), (1.68, -1.92, "#2f2b28")])]
    fold += [rod("bow", (.72, 1.0, -1.45), (.72, 1.62, -1.98), .035, BK, mirror="x"), bx("rack", -.68, .68, 1.25, 1.4, -1.98, -1.78, BK)]
    ws_frame = [rod("post", (.66, 1.3, .58), (.66, 2.1, .5), .036, BRASS, mirror="x"), rod("t", (-.66, 2.1, .5), (.66, 2.1, .5), .036, BRASS, round_=1), rod("m", (-.66, 1.55, .56), (.66, 1.55, .56), .03, BRASS)]
    pane = [slab("pane", (.557, 1.55), (.503, 2.08), 1.3, "#9fc0cc", t=.025)]
    steer = [rod("col", (.33, 1.0, .5), (.33, 1.52, .16), .03, BK), grp("wheel", [torus("r", [0, 0, 0], .2, .025, WOOD2), box("s1", [0, 0, 0], [.4, .025, .04], BRASS), box("s2", [0, 0, 0], [.04, .025, .4], BRASS)], at=[.33, 1.53, .155], rotate=[-57, 0, 0])]
    wings = []
    for z, back, fore in ((zf, -.62, .56), (zr, -.56, .62)):
        rr = R+.1
        arc = grp("arc", [cyl("o", [0, R, z], rr+.045, .3, BK, axis="x"), cyl("i", [0, R, z], rr, 1, BK, axis="x", mode="sub"),
                          bx("keep", -1, 1, R+.06, 2, z+back, z+fore, BK, mode="intersect")])
        wings.append(grp("wing", [arc], at=[0, 0, 0]))
    fend = []
    for s in (1, -1):
        for w in wings:
            fend.append(grp("side", [w], at=[s*.83, 0, 0]))
        fend += [bx("board", s*.83-.15, s*.83+.15, .5, .57, zr+.5, zf-.5, BK), rod("bk", (s*.4, .6, .1), (s*.75, .54, .1), .035, BK),
                 rod("wk", (s*.4, .62, zf-.52), (s*.8, .57, zf-.5), .035, BK), rod("wk2", (s*.4, .62, zr+.52), (s*.8, .57, zr+.5), .035, BK),
                 rod("fh", (s*.44, .64, zf+.42), (s*.82, 1.02, zf+.34), .03, BK), rod("rh", (s*.66, 1.0, zr-.3), (s*.82, 1.04, zr-.3), .03, BK)]
    trunk = [bx("toolbox", .76, .99, .55, .82, -.35, .05, WOOD2, round=.12)]
    straps = [bx("strap", .75, 1.0, .54, .83, -.27, -.23, BRASS), bx("strap2", .75, 1.0, .54, .83, -.07, -.03, BRASS)]
    wl, wp = [], {}; n = 0
    for z in (zf, zr):
        for s in (1, -1):
            n += 1; at = [s*tw, R, z]
            tyre = [grp("tyre", [cyl("o", at, R, .11, "#3a3a3e", axis="x", round=.5), cyl("i", at, R-.065, .4, BK, axis="x", mode="sub")])]
            wood = [grp("felloe", [cyl("o", at, R-.058, .08, SPOKE, axis="x"), cyl("i", at, R-.12, .3, SPOKE, axis="x", mode="sub")])]
            wood += [rod(f"sp{j}", (s*tw, R-(R-.1)*cs(j*30), z-(R-.1)*sn(j*30)), (s*tw, R+(R-.1)*cs(j*30), z+(R-.1)*sn(j*30)), .027, SPOKE) for j in range(6)]
            hub = [cyl("hub", at, .095, .17, BRASS, axis="x", round=.3), cyl("cap", [s*(tw+.1), R, z], .045, .08, BRASS, axis="x", round=.4)]
            names = [f"Rubber_wheel_{n}", f"Oak_wheel_{n}", f"Brass_wheel_{n}"]
            wl += [layer(names[0], "rubber", tyre), layer(names[1], "oak", wood, finish="varnished"), layer(names[2], "brass", hub)]
            wp[f"wheel_{n}"] = part(names, "spin", at, [1, 0, 0])
    layers = [layer("Steel", "steel", frame+hood+fend, rough=.3, metal=.3, finish="painted", hollow=True), layer("Lumber", "lumber", tub+trunk, rough=.4, finish="varnished", hollow=True),
              layer("Brass", "brass", bands+nose+lamps+rim+ws_frame+straps, hollow=True), layer("Leather", "leather", seats+fold, rough=.5, hollow=True),
              layer("Steel_steering", "steel", steer), layer("Clear_glass", "clear_glass", pane), layer("Clear_glass_lamps", "clear_glass", lens)]+wl
    return ("Open steam car of about 1905: black boiler bonnet with brass bands and nose, big brass lamps, varnished wooden body, two buttoned leather benches, folded hood, spoked wheels", layers,
            {"parts": wp, "setting": ["road"]})


run(__file__)
