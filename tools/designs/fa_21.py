"""Batch FA21: wayside shrine, altar, rune obelisk, rune circle, ringed cross, two gravestones, broken tomb.
python tools/designs/fa_21.py [type ...]  writes candidates/cNN.json (same number again if this script wrote it)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fantasy_kit import *
from sdfkit import almond_ring

ROOT = pathlib.Path(__file__).resolve().parents[2]
DARK, GLOW = "#22201d", "#7fe0ff"

def bar(n, p, q, z, w, t, c, **k):
    """Stroke from p to q in the x-y plane at depth z: width w, thickness t."""
    dx, dy = q[0]-p[0], q[1]-p[1]
    return box(n, [(p[0]+q[0])/2, (p[1]+q[1])/2, z], [math.hypot(dx, dy)+w*.7, w, t], c, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)], **k)


# invented glyphs in a cell 1 high: ("bar", x0, y0, x1, y1), ("dot", x, y), ("arc", x, y, radius, half kept u|d|l|r, or "" = ring)
GLYPHS = [[("arc", 0, .08, .3, "u"), ("bar", -.3, -.28, .3, -.28)],
          [("arc", -.06, .2, .2, ""), ("bar", .06, .03, .24, -.46)],
          [("bar", -.28, .02, .28, .12), ("bar", -.28, -.28, .28, -.18), ("dot", .04, .38)],
          [("bar", -.3, .34, .08, .34), ("arc", .08, .12, .22, "r"), ("dot", -.2, -.12), ("dot", -.02, -.38)],
          [("moon", 0, .08, .34), ("bar", -.2, -.1, .14, -.44)],
          [("arc", 0, 0, .2, "u"), ("arc", -.1, 0, .3, "d")]]


def glyph(i, s, w=.022):
    """Cutters for a face at z = 0, .015 deep, painted in the glow colour."""
    out = []
    for j, (kind, *a) in enumerate(GLYPHS[i % 6]):
        n = f"g{i}_{j}"
        if kind == "bar":
            out.append(bar(n, (a[0]*s, a[1]*s), (a[2]*s, a[3]*s), 0, w, .03, GLOW))
        elif kind == "dot":
            out.append(cyl(n, [a[0]*s, a[1]*s, 0], w*.8, .03, GLOW, axis="z"))
        elif kind == "moon":      # crescent, horns up
            x, y, R = a[0]*s, a[1]*s, a[2]*s
            out.append(grp(n, [cyl("o", [0, 0, 0], R+w/2, .03, GLOW, axis="z"), cyl("i", [0, R*.3, 0], R, .1, GLOW, axis="z", mode="sub")], at=[x, y-w, 0]))
        else:
            x, y, R, side = a[0]*s, a[1]*s, a[2]*s, a[3]
            k = [cyl("o", [0, 0, 0], R+w/2, .03, GLOW, axis="z"), cyl("i", [0, 0, 0], R-w/2, .1, GLOW, axis="z", mode="sub")]
            if side:
                dx, dy = {"u": (0, 1), "d": (0, -1), "l": (-1, 0), "r": (1, 0)}[side]; h = R+w
                k.append(box("half", [dx*h/2, dy*h/2, 0], [h if dx else 2*h, h if dy else 2*h, .1], GLOW, mode="intersect"))
            out.append(grp(n, k, at=[x, y, 0]))
    return out


def chip(n, at, normal, c=STONE_D, depth=.04, s=.22):
    """Faceted bite out of a corner: everything within a small box beyond a tilted plane, `depth` in from `at`."""
    l = math.sqrt(sum(v*v for v in normal)); x, y, z = (v/l for v in normal)
    return box(n, [at[i]+(x, y, z)[i]*(s/2-depth) for i in range(3)], [s, s, s], c, mode="sub",
               rotate=[0, round(-math.degrees(math.asin(z)), 2), round(math.degrees(math.atan2(y, x)), 2)])


def plane(n, at, normal, c, s=2.0, **k):
    """Cuts away everything beyond the plane through `at` with this normal (normal x-y or y-z)."""
    k.setdefault("mode", "sub")
    l = math.sqrt(sum(v*v for v in normal)); x, y, z = (v/l for v in normal)
    return box(n, [at[i]+(x, y, z)[i]*s/2 for i in range(3)], [s, s, s], c,
               rotate=[0, round(-math.degrees(math.asin(z)), 2), round(math.degrees(math.atan2(y, x)), 2)], **k)


def crack(n, pts, z, w=.009, d=.014, **k):
    """Thin zigzag cut in a face at depth z (x-y points)."""
    return grp(n, [bar(f"c{i}", p, q, z, w, 2*d, JOINT) for i, (p, q) in enumerate(zip(pts, pts[1:]))], mode="sub", **k)


def topcrack(n, pts, y, w=.01, d=.014):
    """Thin zigzag cut in a top face at height y (x-z points)."""
    return grp(n, [box(f"c{i}", [(p[0]+q[0])/2, y, (p[1]+q[1])/2], [math.dist(p, q)+w*.7, 2*d, w], JOINT,
                       rotate=[0, round(-math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 2), 0]) for i, (p, q) in enumerate(zip(pts, pts[1:]))], mode="sub")


def pointed(n, spring, a, e, y0, z, depth, c, **k):
    """Pointed-arch prism along z: half width a, springing at `spring`, foot at y0; e = offset of the two arc centres."""
    R = a+e; top = math.sqrt(R*R-e*e)
    arch = grp("arch", [cyl("right", [e, 0, 0], R, depth, c, axis="z"), cyl("left", [-e, 0, 0], R, depth, c, axis="z", mode="intersect"),
                        box("upper", [0, top/2+.005, 0], [2*a+.02, top+.03, depth+.1], c, mode="intersect")], at=[0, spring, z])
    return grp(n, [box("jamb", [0, (y0+spring)/2, z], [2*a, spring-y0, depth], c), arch], **k)


def shrine_wayside():
    cand = [(-.13, .89, .06, .032, .21), (.02, .89, .12, .027, .13), (.13, .89, .05, .03, .17), (-.03, .89, -.05, .038, .29)]
    stone = [box("step_low", [0, .09, 0], [.98, .18, .78], STONE_D, round=.06),
             box("step_high", [0, .24, 0], [.84, .14, .66], STONE, round=.08),
             box("pedestal", [0, .55, 0], [.68, .50, .52], STONE),
             grp("panel", [cyl("o", [0, .55, .27], .18, .05, JOINT, axis="z"), cyl("i", [0, .55, .27], .14, .08, JOINT, axis="z", mode="sub")], mode="sub"),
             box("side_panels", [.34, .55, 0], [.04, .32, .32], JOINT, mode="sub", mirror="x"),
             box("sill_neck", [0, .815, 0], [.74, .05, .58], STONE_L),
             box("sill", [0, .865, 0], [.82, .06, .66], STONE_L, round=.15),
             box("body", [0, 1.25, 0], [.66, .72, .50], STONE),
             grp("gable", [box("block", [0, 1.79, 0], [.74, .40, .50], STONE),
                           plane("slope", [0, 2.02, 0], (.40, .37, 0), STONE, s=1.4, mirror="x")]),
             grp("imposts", [box("low", [.27, 1.36, .02], [.19, .05, .54], STONE_L), box("high", [.275, 1.41, .02], [.22, .06, .57], STONE_L, round=.15),
                             box("base", [.275, .93, .25], [.17, .07, .07], STONE_L, round=.15), box("shaft", [.275, 1.15, .25], [.09, .40, .05], STONE_L, round=.2)], mirror="x"),
             pointed("moulding", 1.42, .265, .09, 1.40, .255, .06, STONE_L),
             pointed("niche", 1.42, .20, .07, .895, .10, .46, "#5a4a3a", mode="sub"),
             grp("courses", [box("bed", [0, 1.14, 0], [.8, .012, .6], JOINT)], mode="seam", blend=.008),
             grp("head", [box("j", [0, .34, .0], [.012, .2, .9], JOINT)], mode="seam", blend=.008),
             grp("roof", [box("slab", [.235, 1.835, 0], [.70, .07, .66], STONE_D, rotate=[0, 0, -47], round=.1)], mirror="x"),
             grp("tile_joints", [box("along", [.235, 1.835, 0], [.012, .11, .8], JOINT, rotate=[0, 0, -47]),
                                 box("across", [.235, 1.835, .11], [.66, .11, .012], JOINT, rotate=[0, 0, -47]),
                                 box("across2", [.36, 1.70, -.12], [.30, .11, .012], JOINT, rotate=[0, 0, -47])], mirror="x", mode="seam", blend=.012),
             box("ridge", [0, 2.085, 0], [.09, .07, .70], STONE_L, round=.3),
             chip("chip1", [.49, .18, .39], (1, 1, 1), depth=.07), chip("chip2", [-.42, .31, .33], (-1, 1, 1)),
             chip("chip3", [-.46, 1.59, .33], (-1, -.2, 1), depth=.05), chip("chip4", [.41, .895, .33], (1, 1, 1)),
             crack("crack", [(.12, .80), (.17, .72), (.14, .66), (.22, .56), (.24, .47)], .26)]
    wax, fire = [], []
    for i, (x, y, z, r, h) in enumerate(cand):
        wax.append(candle(f"candle{i}", [x, y-.005, z], r, h, drip=i != 1))
        fire.append(flame(f"flame{i}", [x, y+h+r*.3, z], .08))
    return ("Wayside shrine. Mass: stepped plinth, pedestal, niche block with gable. Cut: pointed niche, round and side panels, joints as seams, chips, a crack. Mirror x: slopes, imposts, shafts, roof slabs.",
            [L("Stone", stone, .9),
             L("Accent", wax, .5), L("Flame", fire, .4)])


def altar_candles():
    shaft = [box("foot", [0, .30, 0], [.14, .08, .14], STONE_L, round=.15), lathe("col", [0, .52, 0], [[.062, -.19], [.043, -.14], [.043, .14], [.064, .19]], STONE_L),
             box("cap", [0, .735, 0], [.15, .07, .15], STONE_L, round=.15)]
    stone = [box("step_low", [0, .08, 0], [1.80, .16, .86], STONE_D, round=.06), box("step_high", [0, .21, 0], [1.66, .10, .76], STONE, round=.1),
             box("block", [0, .52, 0], [1.42, .52, .54], STONE),
             grp("medallion", [cyl("o", [0, .52, .27], .21, .05, JOINT, axis="z"), cyl("i", [0, .52, .27], .175, .08, JOINT, axis="z", mode="sub")], mode="sub", mirror="z"),
             grp("flank", [box("p", [.47, .52, .27], [.24, .34, .045], JOINT)], mode="sub", mirror="xz"),
             box("end_panel", [.71, .52, 0], [.045, .34, .28], JOINT, mode="sub", mirror="x"),
             grp("corner_shafts", [grp("shaft", shaft, at=[.71, 0, .27])], mirror="xz"),
             grp("mid_shafts", [grp("shaft", shaft, at=[.29, 0, .28])], mirror="xz"),
             box("neck", [0, .795, 0], [1.62, .05, .70], STONE_L), box("slab", [0, .875, 0], [1.82, .12, .84], STONE_L, round=.12),
             grp("slab_joint", [box("j", [.52, .875, 0], [.012, .3, 1], JOINT)], mode="seam", blend=.008),
             topcrack("crack_top", [(-.22, .42), (-.14, .22), (-.2, .08), (-.05, -.1), (-.09, -.24), (.02, -.42)], .935),
             crack("crack_front", [(-.14, .93), (-.17, .88), (-.12, .83)], .42),
             crack("crack_block", [(-.62, .77), (-.55, .66), (-.6, .57), (-.5, .47)], .27),
             chip("chip1", [.91, .935, .42], (1, 1, 1), depth=.08), chip("chip2", [-.91, .935, .1], (-1, 1, 0), depth=.035),
             chip("chip3", [-.90, .16, .43], (-1, 1, 1), depth=.08), chip("chip4", [.83, .26, .38], (1, 1, 1))]
    cand = [(-.68, -.04, .045, .30), (-.55, .12, .038, .20), (-.45, .28, .032, .11), (.60, -.08, .046, .34), (.73, .08, .036, .24), (.47, -.04, .028, .13)]
    wax, fire = [], []
    for i, (x, z, r, h) in enumerate(cand):
        wax += [candle(f"candle{i}", [x, .933, z], r, h), ball(f"puddle{i}", [x, .937, z], [r*4.2, .02, r*3.6], WAX, blend=.008)]
        fire.append(flame(f"flame{i}", [x, .933+h+r*.3, z], .10))
    for i, (x, l) in enumerate(((-.50, .15), (-.43, .09), (.56, .11))):
        wax += [cyl(f"drip{i}", [x, .93-l/2, .422], .016, l, WAX, round=1, blend=.008), box(f"spill{i}", [x, .938, .35], [.07, .014, .15], WAX, round=1, blend=.008)]
    return ("Stone altar. Mass: two steps, block, moulded slab. Cut: round and flank panels, cracks, chipped corners, slab joint seam. Mirror: four corner and four middle shafts from one. Candles and wax on top.",
            [L("Stone", stone, .9),
             L("Accent", wax, .5), L("Flame", fire, .4)])


def obelisk_rune():
    y0, y1, a0, a1 = .42, 2.24, .265, .175
    lean = math.degrees(math.atan((a0-a1)/(y1-y0))); hw = lambda y: a0-(y-y0)*(a0-a1)/(y1-y0)
    shaft = grp("shaft", [box("mass", [0, (y0+y1+.34)/2, 0], [.58, y1-y0+.38, .58], STONE),
                          plane("taper_z", [0, (y0+y1)/2, (a0+a1)/2], (0, a0-a1, y1-y0), STONE, s=3.0, mirror="z"), plane("taper_x", [(a0+a1)/2, (y0+y1)/2, 0], (y1-y0, a0-a1, 0), STONE, s=3.0, mirror="x"),
                          plane("tip_z", [0, y1, a1], (0, a1, .27), STONE_L, mirror="z"), plane("tip_x", [a1, y1, 0], (.27, a1, 0), STONE_L, mirror="x")])
    cuts = []
    for f, ids in enumerate(((0, 1, 2, 3), (4, 5, 0, 2), (1, 3, 5, 4), (2, 0, 4, 1))):
        fc = [grp(f"r{j}", glyph(i, .25), at=[0, y, hw(y)], rotate=[-lean, 0, 0]) for j, (i, y) in enumerate(zip(ids, (1.86, 1.50, 1.14, .74)))]
        cuts.append(grp(f"face{f}", fc, rotate=[0, f*90, 0]))
    stone = [box("step_low", [0, .11, 0], [.92, .22, .92], STONE_D, round=.06), box("step_high", [0, .31, 0], [.72, .20, .72], STONE, round=.08),
             grp("base_joint", [box("j", [.12, .11, 0], [.012, .2, 1], JOINT), box("k", [0, .31, -.1], [1, .18, .012], JOINT)], mode="seam", blend=.009),
             shaft, grp("runes", cuts, mode="sub"),
             chip("chip1", [.46, .22, .46], (1, 1, 1), depth=.09), chip("chip2", [-.36, .41, .36], (-1, 1, 1)), chip("chip3", [-.46, .22, -.2], (-1, 1, 0)),
             chip("chip4", [.215, 1.33, .215], (1, 0, 1), depth=.03, s=.14), chip("chip5", [-.19, 2.02, .19], (-1, 0, 1), depth=.025, s=.12),
             crack("crack", [(-.22, .5), (-.14, .58), (-.17, .66), (-.08, .9)], hw(.7), d=.022)]
    return ("Rune obelisk. Mass: two steps and a square shaft tapered by four planes, pyramid tip. Cut: a glyph column on each face (painted glow colour), seams, chips, a crack.",
            [L("Stone", stone, .9)])


def circle_rune():
    top = .10
    def flat(a, r, kids, n, y=top): return grp(n, [grp("lay", kids, at=[0, y, r], rotate=[-90, 0, 0])], rotate=[0, a, 0])
    half = {"radial": 2, "radius": 0, "axis": "y"}
    cuts = [flat(i*22.5+11.25, .87, glyph(g, .227), f"rune{i}") for i, g in enumerate((0, 1, 2, 3, 4, 5, 2, 0))]
    def groove(n, r, w, c, y, h): return grp(n, [cyl("o", [0, y, 0], r+w/2, h, c), cyl("i", [0, y, 0], r-w/2, h+.1, c, mode="sub")])
    rings_c = [groove(f"ring{i}", r, .022, GLOW, top, .03) for i, r in enumerate((1.00, .74, .15))]
    # eight-point figure: two squares, turned 45 degrees
    q = .66/math.sqrt(2); side = [(-q, q, q, q), (-q, -q, q, -q), (-q, -q, -q, q), (q, -q, q, q)]
    sq_c = [bar(f"s{j}", (a, b), (c, d), 0, .022, .03, GLOW) for j, (a, b, c, d) in enumerate(side)]
    cuts += [flat(a, 0, sq_c, f"square{i}") for i, a in enumerate((0, 45))]
    stone = [cyl("disc", [0, top/2, 0], 1.07, top, STONE),
             grp("rim", [cyl("o", [0, .065, 0], 1.32, .13, STONE_L, round=.12), cyl("i", [0, .065, 0], 1.065, .4, STONE_L, mode="sub")]),
             grp("rim_gaps", [box("gap", [0, .09, 0], [.022, .12, .34], JOINT)], repeat=rad(20, 1.2), mode="sub"),
             grp("rune_cuts", cuts[:8], repeat=half, mode="sub"), grp("rings", rings_c+cuts[8:], mode="sub"),
             grp("blocks", [box("block", [0, .095, 1.24], [.42, .19, .34], STONE, round=.1)], repeat={"radial": 4, "radius": 0, "axis": "y"}, rotate=[0, 45, 0])]
    for i in range(4):
        stone.append(flat(45+90*i, 1.25, glyph((3, 5, 1, 4)[i], .267), f"plate{i}", .19) | {"mode": "sub"})
    stone += [chip("chip1", [0, .13, 1.32], (0, 1, 1), depth=.05), chip("chip2", [-1.31, .13, -.1], (-1, 1, 0), depth=.06),
              chip("chip3", [1.1, .19, 1.05], (1, 1, 1), depth=.08),
              topcrack("crack", [(.2, .12), (.34, .25), (.31, .38), (.47, .46), (.55, .66), (.62, .7)], top),
              topcrack("crack2", [(-1.3, .42), (-1.18, .4), (-1.14, .33), (-1.05, .32)], .13)]
    return ("Rune circle. Mass: disc dais inside a rim of cut segments (one radial repeat), four glyph blocks. Cut: two rings of glyphs, three circle grooves and two turned squares, painted glow colour; chips, cracks.",
            [L("Stone", stone, .9)])


def stone_cross():
    cy = 1.25
    def relief(n, x, y, count, turn):
        link = almond_ring("link", [0, 0, 0], .05, .088, .017, .03, STONE_L)
        return grp(n, [grp("band", [link], repeat=lin(ny=count, sy=.142))], at=[x, y, .078], rotate=[0, 0, turn])
    arms = [box("upright", [0, 1.20, 0], [.22, .92, .15], STONE, round=.04), box("across", [0, cy, 0], [.82, .22, .15], STONE, round=.04),
            grp("wheel", [cyl("o", [0, cy, 0], .33, .11, STONE_D, axis="z"), cyl("i", [0, cy, 0], .235, .3, STONE_D, axis="z", mode="sub")]),
            grp("hollows", [cyl("h", [.14, .14, 0], .048, .4, JOINT, axis="z")], at=[0, cy, 0], repeat={"radial": 4, "radius": 0, "axis": "z"}, mode="sub"),
            grp("caps", [box("top", [0, 1.645, 0], [.27, .07, .17], STONE_L, round=.2), box("end", [.405, cy, 0], [.07, .27, .17], STONE_L, round=.2, mirror="x")])]
    carve = [relief("up_band", 0, cy+.27, 2, 0), relief("low_band", 0, cy-.30, 2, 0), relief("right_band", .26, cy, 2, 90), relief("left_band", -.26, cy, 2, 90),
             cyl("boss_ring", [0, cy, .08], .085, .03, STONE_L, axis="z"), ball("boss", [0, cy, .095], [.08, .08, .05], STONE_L)]
    slab = [grp("slab", [box("mass", [0, .46, 0], [.60, .94, .21], STONE, round=.04),
                         plane("lean", [.25, .9, 0], (1, .14, 0), STONE_D), plane("lean2", [-.27, .7, 0], (-1, .1, 0), STONE_D),
                         chip("sh1", [.23, .93, .10], (1, 1, .4), depth=.09), chip("sh2", [-.23, .93, .10], (-1, 1, 1), depth=.07), chip("sh3", [-.29, .4, .105], (-1, 0, 1), depth=.06)])]
    head = grp("Stone_cross", slab+arms+carve+[grp("back", carve, rotate=[0, 180, 0]),
                crack("crack1", [(-.3, .52), (-.14, .47), (-.1, .38), (.04, .35), (.08, .22), (.28, .17)], .105),
                crack("crack2", [(-.1, .38), (-.16, .25), (-.12, .1)], .105), crack("crack3", [(.04, .35), (.14, .47), (.29, .53)], .105),
                crack("crack_back", [(.3, .6), (.1, .52), (.06, .4), (-.29, .3)], -.105),
                chip("end_chip", [.44, cy+.135, .085], (1, 1, 1), depth=.06), chip("top_chip", [-.135, 1.68, .085], (-1, 1, 1), depth=.05)],
               rotate=[0, 0, -2.5])
    stone = [head, box("ground_cut", [0, -.3, 0], [2, .6, 2], STONE_D, mode="sub"),
             grp("rubble", [box("a", [.30, .03, .11], [.11, .07, .09], STONE_D, rotate=[8, 30, 12], round=.2), box("b", [-.31, .025, .06], [.09, .06, .11], STONE_D, rotate=[-10, -20, -8], round=.2),
                            box("c", [-.12, .015, .13], [.08, .045, .06], STONE, rotate=[0, 40, 6], round=.2)])]
    return ("Ringed cross stone. Mass: rough tapered slab carrying a cross and ring. Cut: four openings between arms (ring minus four hollows), zigzag cracks, chips. Raised interlace (linked almonds) on both faces. Slight tilt.",
            [L("Stone", stone, .9)])


def strokes(rows, z, c=JOINT):
    """Inscription as rows of short shallow strokes: rows = (y, half width)."""
    out, k = [], 0
    for r, (y, hw) in enumerate(rows):
        x = -hw
        while x < hw-.02:
            w = (.022, .045, .03, .06, .018)[(k*3+r) % 5]; w = min(w, hw-x); k += 1
            out.append(box(f"s{k}", [x+w/2, y+(.003 if k % 3 else -.003), z], [w, .014 if k % 2 else .022, .016], c))
            x += w+.014
    return grp("inscription", out, mode="sub")


def gravestone_round():
    def outline(n, grow, z, depth, c, **k):
        return grp(n, [box("body", [0, .59, z], [.48+2*grow, .68+grow, depth], c), box("shoulders", [0, .86, z], [.56+2*grow, .12+grow, depth], c),
                       cyl("crown", [0, .91, z], .22+grow, depth, c, axis="z")], **k)
    stone = [outline("slab", .02, 0, .16, STONE),
             box("rim_hood", [.262, .925, 0], [.10, .055, .19], STONE_L, mirror="x", round=.2),
             grp("hood", [cyl("o", [0, .91, 0], .262, .19, STONE_L, axis="z"), cyl("i", [0, .91, 0], .205, .4, STONE_L, axis="z", mode="sub"),
                          box("up", [0, 1.15, 0], [.7, .46, .4], STONE_L, mode="intersect")]),
             outline("panel", -.055, .085, .045, "#8b8473", mode="sub"),
             strokes([(.98, .10), (.89, .16), (.81, .17), (.73, .15), (.65, .17), (.55, .09)], .0625),
             chip("chip1", [-.20, 1.09, .09], (-1, 1, .6), depth=.07), chip("chip2", [.262, .53, .08], (1, 0, 1), depth=.05), chip("chip3", [-.262, .42, .08], (-1, .4, 1), depth=.045),
             crack("crack1", [(.05, 1.18), (.09, 1.10), (.06, 1.05), (.14, .99), (.17, .93)], .085),
             crack("crack2", [(-.27, .5), (-.17, .45), (-.14, .38), (-.03, .33)], .08),
             crack("crack_back", [(.26, .72), (.14, .66), (.12, .56), (.0, .49)], -.08)]
    base = [box("step_low", [0, .08, 0], [.82, .16, .46], STONE_D, round=.08), box("step_high", [0, .22, 0], [.68, .13, .32], STONE, round=.1),
            chip("chip4", [.41, .16, .23], (1, 1, 1), depth=.07), chip("chip5", [-.34, .285, .16], (-1, 1, 1), depth=.045),
            crack("crack_base", [(.1, .17), (.14, .1), (.11, .06), (.16, -.01)], .23),
            grp("tilted", stone, rotate=[0, 0, 2])]
    return ("Gravestone. Mass: shouldered round-headed slab on two steps. Cut: sunk panel, rows of short strokes, cracks, chipped corners. Hood mould over the crown. Slight tilt.",
            [L("Stone", base, .9)])


def gravestone_gothic():
    pinnacle = [box("shaft", [0, .74, 0], [.085, .78, .10], STONE_L, round=.25), box("foot", [0, .36, 0], [.14, .12, .20], STONE_L, round=.15),
                box("ring", [0, .66, 0], [.11, .03, .13], STONE_L), box("cap", [0, 1.12, 0], [.15, .05, .22], STONE_L, round=.15),
                box("turret", [0, 1.21, 0], [.11, .14, .15], STONE),
                grp("spire", [box("block", [0, 1.335, 0], [.11, .11, .15], STONE_L), plane("x", [.055, 1.28, 0], (.11, .055, 0), STONE_L, s=.4, mirror="x"),
                              plane("z", [0, 1.28, .075], (0, .075, .11), STONE_L, s=.4, mirror="z")]),
                ball("knob", [0, 1.405, 0], .06, STONE_L)]
    body = [pointed("body", 1.12, .28, .13, .29, 0, .16, STONE),
            pointed("archivolt", 1.12, .305, .14, 1.12, 0, .21, STONE_L),
            pointed("niche", 1.12, .225, .11, .46, .09, .08, "#8b8473", mode="sub"),
            pointed("niche_back", 1.12, .225, .11, .46, -.09, .05, "#8b8473", mode="sub"),
            grp("pinnacles", [grp("p", pinnacle, at=[.33, 0, 0])], mirror="x"),
            box("cross_v", [0, .97, .055], [.06, .36, .045], STONE_L, round=.15), box("cross_h", [0, 1.04, .055], [.22, .06, .045], STONE_L, round=.15),
            grp("cross_ends", [ball("t", [0, 1.15, .055], [.085, .085, .045], STONE_L), ball("b", [0, .79, .055], [.085, .085, .045], STONE_L),
                               ball("e", [.11, 1.04, .055], [.085, .085, .045], STONE_L, mirror="x")]),
            strokes([(.68, .15), (.61, .12), (.54, .14)], .05),
            box("finial_foot", [0, 1.50, 0], [.14, .09, .15], STONE_L, round=.2), box("finial_v", [0, 1.66, 0], [.055, .26, .055], STONE_L, round=.2),
            box("finial_h", [0, 1.70, 0], [.19, .055, .055], STONE_L, round=.2),
            grp("finial_ends", [ball("t", [0, 1.79, 0], .075, STONE_L), ball("e", [.095, 1.70, 0], .075, STONE_L, mirror="x")]),
            crack("crack1", [(-.28, .83), (-.2, .76), (-.22, .7), (-.12, .6)], .08, d=.04), crack("crack2", [(.27, .5), (.17, .46), (.15, .4), (.08, .34)], .08),
            chip("chip1", [.37, 1.14, .11], (1, 1, 1), depth=.05, s=.12), chip("chip2", [-.28, .52, .08], (-1, .3, 1), depth=.05)]
    base = [box("step_low", [0, .085, 0], [1.02, .17, .56], STONE_D, round=.07), box("step_high", [0, .25, 0], [.86, .16, .42], STONE, round=.1),
            chip("chip3", [-.51, .17, .28], (-1, 1, 1), depth=.08), chip("chip4", [.43, .33, .21], (1, 1, 1), depth=.05),
            grp("joint", [box("j", [-.16, .085, 0], [.012, .15, .7], JOINT)], mode="seam", blend=.008),
            grp("tilted", body, rotate=[0, 0, -1.8])]
    return ("Gothic grave marker. Mass: pointed-arch slab on two steps. Cut: niche front and back, stroke rows, cracks, chips. Mirror x: pinnacle shafts. Archivolt, relief cross, cross finial. Slight tilt.",
            [L("Stone", base, .9)])


def tomb_broken():
    coffer = [box("step_low", [0, .065, 0], [2.04, .13, 1.02], STONE_D, round=.08), box("step_high", [0, .175, 0], [1.90, .09, .90], STONE, round=.12),
              box("chest", [0, .46, 0], [1.72, .50, .74], STONE),
              grp("flank", [box("p", [.55, .46, .37], [.44, .32, .05], JOINT)], mode="sub", mirror="xz"),
              grp("medallion", [cyl("m", [0, .46, .37], .17, .05, JOINT, axis="z")], mode="sub", mirror="z"),
              box("end_panel", [.86, .46, 0], [.05, .32, .46], JOINT, mode="sub", mirror="x"),
              grp("pilasters", [box("shaft", [.85, .46, .36], [.11, .50, .11], STONE_L, round=.1), box("base", [.85, .25, .36], [.16, .07, .16], STONE_L, round=.15),
                                box("cap", [.85, .68, .36], [.16, .06, .16], STONE_L, round=.15)], mirror="xz"),
              box("rim", [0, .75, 0], [1.90, .09, .90], STONE_L, round=.1),
              box("cavity", [0, .62, 0], [1.62, .74, .64], DARK, mode="sub"),
              chip("corner", [.95, .795, .45], (1, 1, 1), depth=.17, s=.5), chip("chip2", [-1.02, .13, .51], (-1, 1, 1), depth=.09),
              chip("chip3", [-.95, .795, .45], (-1, 1, 1), depth=.05),
              crack("crack1", [(.38, .80), (.46, .70), (.43, .62), (.56, .53), (.55, .43), (.68, .34), (.66, .24)], .37, w=.012, d=.03),
              crack("crack2", [(.38, .8), (.42, .74), (.40, .70)], .45), crack("crack3", [(.56, .53), (.70, .55), (.76, .50)], .37)]
    # jagged break: the same three tilted faces cut both halves, 3 cm apart
    def half(n, side, at, yaw):
        xs = [(-.04, .43), (.07, .17), (-.05, -.09), (.05, -.43)]
        kids = [box("slab", [side*.47, 0, 0], [1.03, .12, .86], STONE_L, round=.08)]
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(xs, xs[1:])):
            a = math.degrees(math.atan2(x1-x0, z0-z1))
            # the cutter sits beyond the break line, on the other half's side, inside its own band of z
            tri = grp(f"bite{i}", [box("half", [-side*.5, 0, 0], [1.0, .3, 1.2], STONE, rotate=[0, round(a, 2), 0]),
                                   box("band", [0, 0, 0], [1.2, .4, z0-z1+(.3 if i in (0, 2) else 0)], STONE, mode="intersect")], at=[(x0+x1)/2+side*.012, 0, (z0+z1)/2], mode="sub")
            kids.append(tri)
        return kids
    a = half("a", -1, None, 0) + [topcrack("crack", [(-.95, .12), (-.66, .05), (-.56, -.12), (-.34, -.14), (-.26, -.32)], .06),
                                  chip("c1", [-.985, .06, .43], (-1, 1, 1), depth=.09), chip("c2", [-.985, .06, -.43], (-1, 1, -1), depth=.05)]
    b = half("b", 1, None, 0) + [topcrack("crack", [(.02, .14), (.24, .2), (.33, .08), (.52, .1)], .06), chip("c3", [.985, .06, .43], (1, 1, 1), depth=.13)]
    lid = [grp("lid_left", a, at=[-.13, .853, -.19], rotate=[0, -5, 0]), grp("lid_right", b, at=[.07, .853, -.26], rotate=[0, 6, 0])]
    bits = [("f0", [.62, .095, .57], [.24, .16, .18], [14, 25, 12]), ("f1", [.93, .048, .53], [.13, .08, .11], [0, -35, 8]),
            ("f2", [.30, .043, .55], [.12, .08, .10], [6, 50, -5]), ("f3", [1.06, .038, .28], [.09, .07, .13], [0, 15, 10])]
    frag = [grp("fragments", [grp(n, [box("m", [0, 0, 0], s, STONE, round=.1), chip("c", [s[0]/2, s[1]/2, s[2]/2], (1, 1, 1), depth=min(s)*.6)], at=at, rotate=r) for n, at, s, r in bits])]
    return ("Broken tomb. Mass: two steps, coffer, rim. Cut: dark cavity, sunk panels, a broken corner, zigzag cracks. Lid in two halves with a jagged break, slid back and askew. Fallen fragments.",
            [L("Stone", [grp("tomb", coffer)]+lid+frag, .9)])


TYPES = {"shrine_wayside": "religious", "altar_candles": "religious", "obelisk_rune": "magic", "circle_rune": "magic",
         "stone_cross": "graveyard", "gravestone_round": "graveyard", "gravestone_gothic": "graveyard", "tomb_broken": "graveyard"}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, layers = globals()[t]()
        d = ROOT/"fantasy/props"/TYPES[t]/t/"candidates"
        mine = [p for p in d.glob("c*.json") if "[fa21 r2]" in p.read_text()]
        out = mine[0] if mine else next(d/f"c{i:02d}.json" for i in range(1, 99) if not (d/f"c{i:02d}.json").exists())
        out.write_text(json.dumps({"about": about+" [fa21 r2]", "layers": layers}, indent=1))
        print(t, out.name)
