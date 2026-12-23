"""Fantasy batch FA22: mausoleum, stepped bridge, carved gateway, stained window, timber-framed wall.  python tools/designs/fa_22.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *

DARK = "#2e2b26"
def r4(v): return round(v, 4)


def arch(n, a, y0, ys, k, z, d, c, x=0, **kw):
    """Pointed opening: half width a, jambs y0..ys, arcs centred k past the axis (k = 0: round). The same k with a larger a is concentric."""
    R = a+k; h = math.sqrt(R*R-k*k)
    return grp(n, [cyl("l", [-k, ys, 0], R, d, c, axis="z"), cyl("r", [k, ys, 0], R, d, c, axis="z", mode="intersect"),
                   box("upper", [0, ys+h/2+.01, 0], [2*a+.1, h+.02, d+.1], c, mode="intersect"),
                   *([box("jambs", [0, (y0+ys)/2+.005, 0], [2*a, ys-y0+.01, d], c)] if ys > y0 else [])], at=[x, 0, z], **kw)


def band(n, a0, a1, y0, ys, k, z, d, c, x=0, **kw):
    """Moulding following a pointed arch: between half widths a0 and a1, same centres."""
    return grp(n, [arch("o", a1, y0, ys, k, z, d, c), arch("i", a0, y0-.1, ys, k, z, d+.2, c, mode="sub")], at=[x, 0, 0], **kw)


def gable(n, half, eave, rise, z, d, c, **kw):
    a = math.degrees(math.atan2(rise, half)); l = math.hypot(half, rise)
    nx, ny = rise/l, half/l
    cut = box("cut", [half/2+nx, eave+rise/2+ny, z], [l*3, 2, d+.2], c, rotate=[0, 0, r4(-a)], mode="sub")
    return grp(n, [box("block", [0, eave+rise/2, z], [2*half, rise, d], c), cut, {**cut, "name": "cut2", "at": [-cut["at"][0], cut["at"][1], z], "rotate": [0, 0, r4(a)]}], **kw)


# ---- mausoleum ----
def mausoleum():
    W, D, E, H = 1.2, 1.4, 2.75, 1.45          # half width, half depth, eave height, gable rise
    a = math.degrees(math.atan2(H, W)); l = math.hypot(W, H)
    door_a, ys, k = .56, 1.9, .45
    s = [box("plinth", [0, .15, 0], [2*W+.18, .3, 2*D+.18], STONE_D, round=.03),
         box("walls", [0, (.3+E)/2, 0], [2*W, E-.3, 2*D], STONE),
         grp("courses", [box("bed", [0, 0, 0], [2*W+.5, .012, 2*D+.5], JOINT)], at=[0, (.3+E)/2, 0], repeat=lin(1, 5, 1, 0, (E-.3)/6, 0), mode="seam", blend=.016),
         gable("gable_front", W, E+.155, H, D-.14, .28, STONE), gable("gable_back", W, E+.155, H, -D+.14, .28, STONE),
         box("gable_foot", [0, E+.08, D-.14], [2*W, .17, .28], STONE), box("gable_foot_b", [0, E+.08, -D+.14], [2*W, .17, .28], STONE),
         box("eaves", [W+.02, E-.04, 0], [.14, .14, 2*D-.1], STONE_L, round=.15, mirror="x")]
    # stone slates: five lapped courses a side
    slope = []
    for i in range(5):
        u = (i+.5)*l/5                                   # distance down from the ridge
        nx, ny = H/l, W/l
        slope.append(box(f"course{i}", [r4(u*W/l+nx*.05), r4(E+H-u*H/l+ny*.05), 0], [l/5+.07, .09, 2*D-.5], STONE_D if i % 2 else STONE, rotate=[0, 0, r4(-a-3.5)], round=.1))
    slates = grp("roof", slope+[grp("heads", [box("j", [0, 0, 0], [3, 2.2, .014], JOINT)], at=[1.2, E+.8, .09], repeat=lin(1, 1, 5, 0, 0, .42), mode="seam", blend=.014)], mirror="x")
    s += [slates, box("ridge", [0, E+H+.06, 0], [.17, .17, 2*D-.4], STONE_L, rotate=[0, 0, 45], round=.1)]
    s += [grp("coping", [box("rake", [r4(W/2+H/l*.17), r4(E+H/2+W/l*.17), z], [l+.16, .14, .36], STONE_L, rotate=[0, 0, r4(-a)], round=.1) for z in (D-.13, -D+.13)], mirror="x")]
    piers = [box("base", [0, .2, 0], [.46, .4, .46], STONE_D, round=.06), box("shaft", [0, 1.55, 0], [.34, 2.4, .34], STONE),
             box("string", [0, 1.75, 0], [.42, .09, .42], STONE_L, round=.2), box("cap", [0, E+.02, 0], [.46, .14, .46], STONE_L, round=.12),
             box("neck", [0, E+.32, 0], [.27, .5, .27], STONE),
             box("panel", [0, E+.3, .14], [.11, .3, .05], JOINT, mode="sub"), box("panel_x", [.14, E+.3, 0], [.05, .3, .11], JOINT, mode="sub"),
             box("collar", [0, E+.6, 0], [.37, .09, .37], STONE_L, round=.15), box("spire", [0, E+.98, 0], [.29, .68, .29], STONE_L, cone=.9),
             ball("knob", [0, E+1.34, 0], .11, STONE_L),
             box("joints", [0, 1.0, 0], [.6, .012, .6], JOINT, mode="seam", blend=.012)]
    s.append(grp("piers", [grp("pier", piers, at=[W+.02, 0, D+.0])], mirror="xz"))
    # apex cross on the front gable, a knob at the back
    top = E+H+.3
    s += [box("cross_foot", [0, top, D-.13], [.22, .18, .3], STONE_L, round=.2), box("cross_post", [0, top+.3, D-.13], [.1, .5, .1], STONE_L, round=.2),
          box("cross_arm", [0, top+.36, D-.13], [.36, .1, .1], STONE_L, round=.2), ball("back_knob", [0, top-.08, -D+.13], .2, STONE_L)]
    # doorway: recess, moulded orders, columns, hood
    s += [arch("recess", door_a, .3, ys, k, D+.1, .6, STONE_D, mode="sub"),
          band("order_in", door_a, door_a+.11, ys, ys, k, D+.01, .12, STONE_L),
          band("order_out", door_a+.11, door_a+.26, ys, ys, k, D+.03, .18, STONE),
          band("hood", door_a+.26, door_a+.33, ys, ys, k, D+.06, .22, STONE_L),
          grp("columns", [cyl("shaft", [door_a+.18, 1.07, D+.09], .075, 1.55, STONE_L), box("base", [door_a+.18, .37, D+.08], [.22, .16, .22], STONE_D, round=.2),
                          lathe("capital", [door_a+.18, ys-.06, D+.09], [[.075, -.1], [.09, -.03], [.13, .06]], STONE_L), box("abacus", [door_a+.16, ys+.02, D+.08], [.34, .07, .24], STONE_L, round=.1)], mirror="x"),
          grp("vent", [cyl("ring", [0, 0, 0], .2, .08, STONE_L, axis="z", round=.3), *[cyl(f"f{i}", [.065*math.cos(i*math.pi/2), .065*math.sin(i*math.pi/2), 0], .07, .3, DARK, axis="z", mode="sub") for i in range(4)]], at=[0, 3.4, D])]
    for i, (y, z, h) in enumerate(((.075, D+.45, .15), (.15, D+.2, .3))):
        s.append(box(f"step{i}", [0, y, z], [1.7-.2*i, h, .34], STONE_L if i else STONE, round=.06))
    # side lancets
    win = [band("frame", .25, .36, 1.15, 1.9, .25, 0, .1, STONE_L), box("sill", [0, 1.11, .03], [.82, .1, .16], STONE_L, round=.15),
           box("mullion", [0, 1.65, -.06], [.05, 1.1, .08], STONE_L), box("transom", [0, 1.6, -.06], [.5, .05, .08], STONE_L)]
    s += [grp("lancet_cut", [grp("t", [arch("hole", .26, 1.15, 1.9, .25, 0, .36, DARK)], at=[W, 0, 0], rotate=[0, 90, 0])], mirror="x", mode="sub"),
          grp("lancets", [grp("t", win, at=[W, 0, 0], rotate=[0, 90, 0])], mirror="x"),
          grp("chips", [box(f"c{i}", p, [.12, .12, .12], STONE_D, rotate=[35, 30, 45]) for i, p in enumerate(([W+.25, .42, D+.2], [-W-.2, E+.1, D+.2], [-W-.25, .4, -D-.2]))], mode="sub")]
    bronze, dz = "#6e5a3a", D-.19

    metal = [arch("leaf", door_a+.01, .29, ys, k, dz, .06, bronze),
             box("split", [0, 1.5, dz+.03], [.014, 3, .02], DARK, mode="seam", blend=.012),
             box("strap", [0, 1.35, dz+.035], [2*door_a-.04, .085, .025], IRON, round=.1, repeat=lin(1, 3, 1, 0, .65, 0)),
             grp("studs", [ball("n", [0, 0, 0], .045, IRON_L)], at=[0, 1.35, dz+.05], repeat=lin(6, 3, 1, .18, .65, 0)),
             grp("ring", [cyl("o", [0, 0, 0], .08, .03, IRON_L, axis="z", round=.5), cyl("i", [0, 0, 0], .052, .1, IRON_L, axis="z", mode="sub")], at=[.15, 1.62, dz+.07], mirror="x")]
    glass = [grp("panes", [grp("t", [arch("g", .27, 1.14, 1.9, .25, 0, .04, "#3d5570")], at=[W-.15, 0, 0], rotate=[0, 90, 0])], mirror="x")]
    s, metal, glass = squash(s, .88), squash(metal, .88), squash(glass, .88)
    return "Mass: walls with two coped gables, lapped stone-slate courses between them. Mirror: corner piers with pinnacles (xz). Cut: moulded pointed doorway with columns, side lancets. Bronze strapped door.", [L("Stone", s), L("Metal", metal, .45, .8), L("Glass", glass, .2)]


# ---- bridge ----
def bridge_steps():
    half_w, R, yc = 1.1, 3.42, -1.47           # coping: circle of radius R centred at y = yc
    X, ar, ay = 2.35, 1.2, -.2                  # half length of the parapets, arch radius and centre height
    steps = [box(f"step{i}", [0, (i+1)*.085, 0], [2*(2.5-.29*i), (i+1)*.17, 2*half_w-.5], STONE_L if i % 2 else STONE, round=0) for i in range(7)]
    wall = grp("side", [cyl("disc", [0, yc, 0], R-.08, .28, STONE, axis="z"), box("clip", [0, 1.5, 0], [2*X, 3, 1], STONE, mode="intersect"),
                        grp("beds", [box("bed", [0, 0, 0], [6, .014, .5], JOINT)], at=[0, .96, 0], repeat=lin(1, 8, 1, 0, .24, 0), mode="seam", blend=.018),
                        *[grp(f"heads{i}", [box("h", [0, 0, 0], [.014, .24, .5], JOINT)], at=[(.21 if i % 2 else 0), .24+.24*i, 0], repeat=lin(11, 1, 1, .43, 0, 0), mode="seam", blend=.018) for i in range(8)]],
               at=[0, 0, half_w-.14])
    nj = 56
    coping = grp("coping", [cyl("o", [0, yc, 0], R+.06, .38, STONE_L, axis="z", round=.02), cyl("i", [0, yc, 0], R-.1, .6, STONE_L, axis="z", mode="sub"),
                            box("clip", [0, 1.6, 0], [2*X, 3.2, 1], STONE_L, mode="intersect"),
                            grp("joints", [box("j", [0, 0, 0], [.016, .5, .6], JOINT)], at=[0, yc, 0], repeat=rad(nj, R, "z"), mode="seam", blend=.025)], at=[0, 0, half_w-.14])
    pier = [box("base", [0, .11, 0], [.5, .22, .5], STONE_D, round=.08), box("shaft", [0, .62, 0], [.4, .9, .4], STONE, round=.04),
            box("joint", [0, .48, 0], [.6, .014, .6], JOINT, mode="seam", blend=.018), box("joint2", [0, .76, 0], [.6, .014, .6], JOINT, mode="seam", blend=.018),
            box("neck", [0, 1.09, 0], [.45, .06, .45], STONE, round=.1), box("cap", [0, 1.18, 0], [.52, .13, .52], STONE_L, round=.15),
            box("top", [0, 1.27, 0], [.36, .08, .36], STONE_L, round=.3)]
    # arch ring: wedge stones proud of both faces
    ring_ = grp("voussoirs", [cyl("o", [0, ay, 0], ar+.3, 2*half_w+.08, STONE_L, axis="z", round=.01), cyl("i", [0, ay, 0], ar, 3, STONE_L, axis="z", mode="sub"),
                              box("upper", [0, 1.5, 0], [6, 3, 3], STONE_L, mode="intersect"),
                              grp("joints", [box("j", [0, 0, 0], [.02, .7, 3], JOINT)], at=[0, ay, 0], repeat=rad(26, ar+.15, "z"), mode="seam", blend=.03)])
    s = [grp("Steps", steps), grp("Walls", [wall], mirror="z"),
         cyl("opening", [0, ay, 0], ar+.02, 3, STONE_D, axis="z", mode="sub"),
         ring_,
         grp("Coping", [coping], mirror="z"),
         grp("Piers", [grp("pier", pier, at=[X+.1, 0, half_w-.14])], mirror="xz"),
         grp("chips", [box(f"c{i}", p, [.13, .13, .13], STONE_D, rotate=[35, 30, 45]) for i, p in enumerate(([2.72, 1.22, 1.22], [-2.7, .22, 1.2], [1.3, .05, 1.14], [-.3, 1.98, -1.14], [2.51, .17, -.3], [-2.51, .17, .25]))], mode="sub")]
    s.insert(1, grp("deck_joints", [box("j", [0, 0, 0], [6, 3, .014], JOINT)], at=[0, .3, .08], repeat=lin(1, 1, 3, 0, 0, .5), mode="seam", blend=.016))
    s = squash(s, .9)
    return "Mass: nested step blocks give stairs up and down; a side wall each face under an arc coping (mirror z). Cut: the arch; wedge stones ring it. Four end piers (mirror xz).", [L("Stone", s)]


# ---- gateway ----
def gateway_ornate():
    a, ys, k = .95, 1.75, .4
    body = [box("front", [0, 1.95, 0], [3.0, 3.9, .5], STONE),
            box("pier", [1.5, 1.95, 0], [.56, 3.9, .76], STONE, mirror="x")]
    s = [*body,
         grp("courses", [box("bed", [0, 0, 0], [5, .012, 2], JOINT)], at=[0, 1.6, 0], repeat=lin(1, 7, 1, 0, .39, 0), mode="seam", blend=.012),
         box("base", [1.5, .2, 0], [.74, .4, .96], STONE_D, round=.04, mirror="x"),
         box("base_mid", [1.5, .46, 0], [.66, .14, .88], STONE_L, round=.25, mirror="x"),
         arch("opening", a, -.1, ys, k, 0, 2, STONE_D, mode="sub")]
    for z, nm in ((.25, "f"), (-.25, "b")):
        s += [band(f"order_{nm}", a, a+.13, ys, ys, k, z, .16, STONE_L), band(f"hood_{nm}", a+.13, a+.22, ys, ys, k, z, .24, STONE)]
    # cusped inner order: scallops bitten out of a ring
    cusps = [band("ring", a-.17, a+.02, ys, ys, k, 0, .26, STONE_L)]
    ri = a-.17+k
    cusps.append(grp("bites", [cyl(f"b{i}", [-k+(ri-.02)*math.cos(math.radians(t)), ys+(ri-.02)*math.sin(math.radians(t)), 0], .165, 1, STONE_D, axis="z") for i, t in enumerate((10, 26, 42))]
                     , mirror="x", mode="sub"))
    s += cusps
    # jamb shafts with bases and capitals
    s.append(grp("jambs", [grp("shaft", [cyl("col", [a+.05, 1.1, .29], .085, 1.35, STONE_L), box("base", [a+.05, .3, .29], [.24, .6, .24], STONE_D, round=.08),
                                          lathe("cap", [a+.05, ys-.08, .29], [[.085, -.1], [.1, -.03], [.14, .07]], STONE_L)], mirror="z"),
                           box("impost", [a+.02, ys+.02, 0], [.36, .09, .84], STONE_L, round=.12)], mirror="x"))
    # pier niches, front and back, with a gabled head and a bracket
    s += [grp("niches", [arch("n", .13, .85, 1.55, .13, .38, .2, STONE_D), arch("n2", .13, 2.25, 2.85, .13, .38, .2, STONE_D)], at=[1.5, 0, 0], mirror="xz", mode="sub"),
          grp("niche_trim", [band("lo", .13, .19, 1.55, 1.55, .13, .39, .07, STONE_L), band("hi", .13, .19, 2.85, 2.85, .13, .39, .07, STONE_L),
                             box("sill_lo", [0, .83, .4], [.4, .07, .1], STONE_L, round=.2), box("sill_hi", [0, 2.23, .4], [.4, .07, .1], STONE_L, round=.2),
                             lathe("bracket", [0, 2.13, .38], [[0, -.1], [.05, -.04], [.11, .06]], STONE_L)], at=[1.5, 0, 0], mirror="xz"),
          box("string", [1.5, 1.92, 0], [.66, .09, .86], STONE_L, round=.25, mirror="x")]
    # spandrel quatrefoils cut right through
    q = lambda c, r, off, d: [cyl(f"f{i}", [off*math.cos(i*math.pi/2+math.pi/4), off*math.sin(i*math.pi/2+math.pi/4), 0], r, d, c, axis="z") for i in range(4)]
    s += [grp("rosette", [cyl("o", [0, 0, 0], .25, .6, STONE_L, axis="z", round=.04), cyl("i", [0, 0, 0], .2, 1, STONE_L, axis="z", mode="sub")], at=[.95, 2.9, 0], mirror="x"),
          grp("quatrefoil", q(STONE_D, .085, .09, 1.2), at=[.95, 2.9, 0], mirror="x", mode="sub"),
          grp("cusp_bar", [cyl("boss", [0, 0, 0], .04, .46, STONE_L, axis="z", round=.3)], at=[.95, 2.9, 0], mirror="x")]
    # blind arcade and cornices
    s += [box("string_top", [0, 3.3, 0], [3.0, .11, .66], STONE_L, round=.2),
          box("string_pier", [1.5, 3.3, 0], [.68, .12, .88], STONE_L, round=.2, mirror="x"),
          grp("arcade", [arch("n", .085, 3.43, 3.66, .085, 0, .16, STONE_D)], at=[0, 0, .25], repeat=lin(9, 1, 1, .262, 0, 0), mode="sub"),
          grp("arcade_back", [arch("n", .085, 3.43, 3.66, .085, 0, .16, STONE_D)], at=[0, 0, -.25], repeat=lin(9, 1, 1, .262, 0, 0), mode="sub"),
          grp("arcade_pier", [arch("n", .11, 3.43, 3.65, .11, .38, .16, STONE_D)], at=[1.5, 0, 0], mirror="xz", mode="sub"),
          box("bed_mould", [0, 3.9, 0], [3.1, .1, .66], STONE, round=.2),
          box("cornice", [0, 4.02, 0], [3.3, .16, .8], STONE_L, round=.1),
          grp("cornice_pier", [box("bed", [1.5, 3.9, 0], [.7, .11, .9], STONE, round=.2), box("top", [1.5, 4.03, 0], [.8, .2, 1.0], STONE_L, round=.08)], mirror="x"),
          grp("dentils", [box("d", [0, 0, 0], [.09, .09, .1], STONE_L)], at=[0, 3.89, .34], repeat=lin(13, 1, 1, .18, 0, 0)),
          grp("dentils_b", [box("d", [0, 0, 0], [.09, .09, .1], STONE_L)], at=[0, 3.89, -.34], repeat=lin(13, 1, 1, .18, 0, 0))]
    pin = [box("block", [0, 4.23, 0], [.4, .24, .4], STONE, round=.05), box("panel", [0, 4.23, .2], [.18, .13, .08], JOINT, mode="sub", mirror="z"),
           box("collar", [0, 4.38, 0], [.48, .08, .48], STONE_L, round=.2), box("spire", [0, 4.7, 0], [.32, .58, .32], STONE_L, cone=.88),
           ball("knob", [0, 5.0, 0], .12, STONE_L)]
    pin = [{**p, "at": [p["at"][0], p["at"][1]-.06, p["at"][2]]} for p in pin]
    s += [grp("pinnacles", [grp("p", pin, at=[1.5, 0, 0])], mirror="x"),
          grp("chips", [box(f"c{i}", p, [.14, .14, .14], STONE_D, rotate=[35, 30, 45]) for i, p in enumerate(([1.87, .4, .48], [-1.87, 1.1, .38], [-1.9, 4.1, .5], [.7, 4.1, .4], [-1.5, .0, -.48]))], mode="sub")]
    s = squash(s, .9)
    return "Mass: wall with two deeper piers. Cut: pointed opening, cusped inner order, niches, through quatrefoils, blind arcade. Repeats: arcade, dentils; mirror x for piers, orders, pinnacles.", [L("Stone", s)]


def squash(shapes, f):
    """Scale a whole list uniformly (keeps the gateway inside its size limit)."""
    def go(x):
        y = dict(x)
        for key in ("at", "size"):
            if key in y: y[key] = [r4(v*f) for v in y[key]]
        if "repeat" in y:
            rp = dict(y["repeat"])
            if "steps" in rp: rp["steps"] = [r4(v*f) for v in rp["steps"]]
            if "radius" in rp: rp["radius"] = r4(rp["radius"]*f)
            y["repeat"] = rp
        if "profile" in y: y["profile"] = [[r4(u*f), r4(v*f)] for u, v in y["profile"]]
        if "blend" in y: y["blend"] = r4(y["blend"]*f)
        if "children" in y: y["children"] = [go(c) for c in y["children"]]
        return y
    return [go(x) for x in shapes]


# ---- stained window ----
GL = ("#2f5fa8", "#3f8f6a", "#b8862f", "#9c3a34", "#5fa0b0", "#7a4f8c")


def window_stained():
    a, y0, ys, k = .6, .2, 1.8, .45
    lx, lw, lys, lk = .29, .235, 1.62, .235                  # light centre, half width, springing
    oy, orr = 2.3, .235
    O = .83
    frame = [band("surround", a, a+.23, .1, ys, k, 0, .3, STONE),
             grp("jamb_joints", [box("j", [0, 0, 0], [3, .014, 1], JOINT)], at=[0, .86, 0], repeat=lin(1, 4, 1, 0, .31, 0), mode="seam", blend=.016),
             grp("head_joints", [box("j", [0, 0, 0], [.014, .5, 1], JOINT)], at=[-k, ys, 0], repeat=rad(14, k+a+.11, "z"), mode="seam", blend=.001),
             band("inner_order", a-.02, a+.07, .1, ys, k, 0, .36, STONE_L),
             band("hood", a+.23, a+.31, ys-.05, ys, k, .03, .34, STONE_L),
             box("stop", [O+.05, ys-.07, .06], [.17, .11, .34], STONE_L, round=.15, mirror="x"),
             grp("sill", [box("stone", [0, .12, .03], [1.86, .24, .46], STONE_L, round=.05),
                          box("slope", [0, .34, .28], [2.2, .2, .4], STONE_L, rotate=[24, 0, 0], mode="sub"),
                          box("joint", [.31, .12, 0], [.012, .4, 1], JOINT, mode="seam", blend=.014, mirror="x")])]
    plate = grp("tracery", [arch("plate", a+.01, .2, ys, k, 0, .13, STONE_L),
                            arch("lights", lw, .24, lys, lk, 0, 1, STONE_D, x=lx, mode="sub", mirror="x"),
                            cyl("oculus", [0, oy, 0], orr, 1, STONE_D, axis="z", mode="sub"),
                            arch("eyelet", .05, 2.05, 2.11, .05, 0, 1, STONE_D, x=.39, mode="sub", mirror="x")])
    frame += [plate,
              band("light_roll", lw, lw+.04, .24, lys, lk, 0, .19, STONE, x=lx, mirror="x"),
              grp("oculus_roll", [cyl("o", [0, 0, 0], orr+.045, .2, STONE, axis="z", round=.2), cyl("i", [0, 0, 0], orr, 1, STONE, axis="z", mode="sub")], at=[0, oy, 0]),
              box("mullion", [0, 1.0, 0], [.07, 1.6, .22], STONE_L, round=.3),
              box("cap", [0, lys, 0], [.13, .07, .25], STONE_L, round=.3),
              grp("chips", [box(f"c{i}", p, [.09, .09, .09], STONE_D, rotate=[35, 30, 45]) for i, p in enumerate(([.93, .25, .26], [-.83, 1.1, .16], [-.93, .02, .26]))], mode="sub")]
    p = .17; s = p/math.sqrt(2); gy = 1.05
    panes = []
    for n in range(6):
        i, j = n % 2, n
        z = (-.006, .004, .008)[n % 3]
        panes.append(grp(f"colour{n}", [box("d", [0, 0, 0], [s, s, .016], GL[(0, 1, 2, 4, 3, 5)[n]], rotate=[0, 0, 45])],
                         at=[r4(i*p/2), r4(gy+(j-2.5)*p/2), z], repeat=lin(5, 5, 1, p, 3*p, 0)))
    cames = [grp(f"cames{t}", [box("c", [0, 0, 0], [3, .014, .036], IRON, repeat=lin(1, 18, 1, 0, r4(s), 0))], at=[0, gy, 0], rotate=[0, 0, t]) for t in (45, -45)]
    light = lambda c, d, g=0: arch("clip", lw+g, .22, lys, lk-g, 0, d, c, mode="intersect")
    glass = [grp("lights", [*panes, light(GL[0], .1, .005)], at=[lx, 0, 0], mirror="x")]
    off = .1
    glass += [grp("flower", [cyl("field", [0, 0, 0], orr+.01, .012, GL[0], axis="z"),
                             grp("petals", [cyl("p", [0, 0, 0], .08, .022, GL[2], axis="z")], repeat=rad(4, off+.02, "z")),
                             grp("leaves", [grp("t", [cyl("l", [.16, 0, 0], .05, .026, GL[1], axis="z")], rotate=[0, 0, 45])], repeat=rad(4, .001, "z")),
                             cyl("heart", [0, 0, 0], .06, .03, GL[3], axis="z")], at=[0, oy, 0]),
              grp("eyelets", [arch("g", .056, 2.045, 2.11, .05, 0, .016, GL[4])], at=[.39, 0, 0], mirror="x")]
    ringc = lambda n, r, t, x, y: grp(n, [cyl("o", [0, 0, 0], r+t/2, .036, IRON, axis="z"), cyl("i", [0, 0, 0], r-t/2, 1, IRON, axis="z", mode="sub")], at=[x, y, 0])
    metal = [grp("lattice", [grp("l", [*cames, light(IRON, .06)], at=[lx, 0, 0]),
                             band("border", lw-.02, lw+.004, .24, lys, lk, 0, .04, IRON, x=lx),
                             box("bar", [lx, .9, 0], [2*lw, .022, .045], IRON, repeat=lin(1, 2, 1, 0, .6, 0))], mirror="x"),
             ringc("heart_lead", .062, .014, 0, oy), ringc("rim_lead", orr-.008, .018, 0, oy),
             grp("petal_leads", [grp("r", [ringc("p", .083, .012, 0, 0)])], at=[0, oy, 0], repeat=rad(4, off+.02, "z"))]
    frame, glass, metal = squash(frame, .93), squash(glass, .93), squash(metal, .93)
    return "Mass: pointed stone frame with moulded orders, hood and sloped sill; a tracery plate cut with two lights and an oculus. Glass: diamond lattice in six colours at three depths, lead cames as ridges; an abstract flower above.", [L("Stone", frame), L("Glass", glass, .15), L("Metal", metal, .5, .7)]


# ---- timber-framed wall ----
def wall_timber_frame():
    CK = "#33231a"
    posts, rails = (-1.4, -.48, .48, 1.4), (1.05, 2.1)
    def curved(n, g, c):
        """Mirrored pair of ring-sector braces from the foot of an inner post to the rail at the outer post."""
        (px, py), (qx, qy), sag = (.53, .44), (1.33, 2.08), .1
        ch = math.hypot(qx-px, qy-py); R = (ch*ch/4+sag*sag)/(2*sag); nx, ny = (qy-py)/ch, -(qx-px)/ch
        cx, cy = (px+qx)/2-nx*(R-sag), (py+qy)/2-ny*(R-sag)
        d = .36 if not g else .6
        # the box comes first so the validator's bounds stay tight round the arc
        return grp(n, [grp("ring", [box("clip", [.94, 1.25, 0], [.9, 1.7, d], c), cyl("o", [r4(cx), r4(cy), 0], r4(R+.08+g), 1, c, axis="z", mode="intersect"),
                                    cyl("i", [r4(cx), r4(cy), 0], r4(R-.08-g), 1.4, c, axis="z", mode="sub")])], mirror="x")
    def frame(g, c):
        d = lambda v: v if not g else .6
        return [box("sill_beam", [0, .35, 0], [3.0, .2+2*g, d(.42)], c or OAK_D, round=0 if g else .08),
                box("head_beam", [0, 2.9, 0], [3.0, .2+2*g, d(.46)], c or OAK, round=0 if g else .08),
                *[box(f"post{i}", [x, 1.625, 0], [.2+2*g, 2.4, d(.38)], c or (OAK, OAK_L)[i % 2], round=0 if g else .07) for i, x in enumerate(posts)],
                *[box(f"rail{j}{i}", [(x0+x1)/2, y, 0], [x1-x0, .19+2*g, d(.37)], c or (OAK_D, OAK, OAK_L)[(i+j) % 3], round=0 if g else .07)
                  for j, y in enumerate(rails) for i, (x0, x1) in enumerate(zip(posts, posts[1:]))],
                curved("braces", g, c or OAK_L)]
    wood = frame(0, None)
    # hewn edges: long shallow scoops (x, y, along x?, outward sign)
    def scoop(n, x, y, horiz, side, ln, dp):
        dp *= 1.6; off = .03-dp
        return ball(n, [x, r4(y+side*off), 0] if horiz else [r4(x+side*off), y, 0], [ln, .06, .5] if horiz else [.06, ln, .5], OAK_D)
    sc = [(-.95, .45, True, 1, .5, .018), (.05, .45, True, 1, .4, .014), (1.0, .45, True, 1, .45, .016),
          (-.9, 2.8, True, -1, .45, .016), (.2, 2.8, True, -1, .5, .018), (1.05, 2.8, True, -1, .35, .013),
          (-1.3, .75, False, 1, .4, .016), (-1.3, 1.75, False, 1, .55, .018), (-.58, 1.55, False, -1, .5, .017), (-.38, 2.45, False, 1, .35, .014), (-.38, .72, False, 1, .3, .014),
          (.38, 1.7, False, -1, .45, .018), (.58, 2.5, False, 1, .3, .014), (1.3, 2.4, False, -1, .35, .015), (.38, .7, False, -1, .3, .013),
          (-.68, 1.145, True, 1, .25, .014), (.08, 2.005, True, -1, .45, .017), (-.1, 1.145, True, 1, .3, .012), (.95, 2.195, True, 1, .35, .014), (.1, .955, True, -1, .4, .014)]
    wood.append(grp("hewn", [scoop(f"s{i}", *v) for i, v in enumerate(sc)], mode="sub"))
    checks = [(-.7, 2.91, .55, 1.5), (.75, .345, .5, -2), (-1.42, 1.5, .5, 88), (.5, 1.55, .42, 92), (-.46, .75, .3, 87), (.15, 2.1, .4, 2), (1.41, .85, .35, 91), (.9, 2.9, .3, -3)]
    wood.append(grp("cracks", [box(f"k{i}", [x, y, .21 if y in (2.91, .345, 2.9) else .19], [ln, .009, .07], CK, rotate=[0, 0, t], mirror="z") for i, (x, y, ln, t) in enumerate(checks)], mode="sub"))
    pegs = [(x, y) for x in posts for y in (.35, *rails, 2.9)]
    wood += [cyl(f"peg{i}", [x, y, 0], .03, {.35: .46, 2.9: .5}.get(y, .42), CK, axis="z", round=.3) for i, (x, y) in enumerate(pegs)]

    stone = [box("course", [0, .125, 0], [3.0, .25, .5], STONE, round=0),
             *[box(f"joint{i}", [x, .125, 0], [.014, .4, .7], JOINT, mode="seam", blend=.018, rotate=[0, 0, t]) for i, (x, t) in enumerate(((-.93, 3), (-.31, -4), (.42, 2), (1.02, -2)))],
             box("nick", [.72, .25, .25], [.08, .05, .06], STONE_D, mode="sub", rotate=[30, 45, 20])]

    hx, hy = .03, 1.53
    pc = "#bfb193"
    plaster = [box("slab", [0, 1.625, 0], [3.0, 2.36, .3], PLASTER),
               grp("shadow_line", frame(.008, pc), mode="seam", blend=.022),
               ball("dent", [-.93, 1.62, .172], [.42, .3, .07], PLASTER, mode="sub"), ball("dent2", [.95, 2.45, .174], [.34, .22, .07], PLASTER, mode="sub"),
               grp("crack", [box(f"c{i}", [x, y, .15], [ln, .008, .04], "#8d8068", rotate=[0, 0, t]) for i, (x, y, ln, t) in enumerate(((-.86, 2.52, .19, -52), (-.77, 2.41, .14, -20), (-.68, 2.34, .16, -58)))], mode="sub")]
    # ragged spall, about .45 across: overlapping turned lumps, cut back to 8 cm deep
    lumps = [(0, 0, .34, .3, 12), (.13, .08, .2, .17, 40), (-.13, -.08, .2, .18, -25), (-.11, .11, .15, .13, 55), (.15, -.09, .14, .14, 20), (.02, .17, .12, .09, -35), (-.2, .02, .09, .09, 45), (.04, -.17, .13, .1, 65), (.21, .02, .08, .08, 30)]
    plaster.append(grp("spall", [box(f"l{i}", [hx+x, hy+y, .17], [w, h, .2], pc, rotate=[0, 0, t]) for i, (x, y, w, h, t) in enumerate(lumps)], mode="sub"))
    brick = [box("bed", [hx, hy, .045], [.56, .52, .07], JOINT)]
    for i in range(6):
        brick.append(grp(f"course{i}", [box("b", [0, 0, 0], [.155, .066, .06], BRICK if i % 2 else "#86492f", round=.1)], at=[hx+(.085 if i % 2 else 0), r4(hy-.21+.084*i), .072], repeat=lin(4, 1, 1, .172, 0, 0)))
    return ("Mass: stone sill course; sill, head, posts and rails of hewn oak .2 wide, .04 proud of flat plaster, mirrored curved braces, pegs. Cut: scooped edges, drying cracks, shadow line, two dents, one ragged spall showing recessed brick. Ends flush.",
            [L("Stone", stone), L("Wood", wood), L("Plaster", plaster, .9), L("Brick", brick, .85)])


TYPES = {mausoleum: "buildings", bridge_steps: "bridges", gateway_ornate: "gateways", window_stained: "windows", wall_timber_frame: "walls"}

if __name__ == "__main__":
    for f, cat in TYPES.items():
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = ROOT/"fantasy/architecture"/cat/f.__name__/"candidates"
        about, layers = f()
        (d/("c02.json" if f is wall_timber_frame else "c01.json")).write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
