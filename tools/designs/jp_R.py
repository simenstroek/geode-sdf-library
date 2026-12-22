"""Japanese set, batch R (tsukubai, drum bridge, Kasuga and yukimi lanterns).  python tools/designs/jp_R.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
ST, ST2, ST3, DKST = "#9a9c94", "#8b8e86", "#7d8079", "#5f635f"
BAM, BAM_D, ROPE, PALE = "#a8a35a", "#6e6a36", "#3b3f45", "#b58a5c"
DKW, AGW, BZ, MOSS, WATER = "#5b3b28", "#8a6242", "#6f7f5f", "#6f8a45", "#34525a"


def rock(n, at, w, h, d, c, yaw=0, tilt=9, k=.3):
    """One boulder: a block with a tilted top plane, two bevelled corners and a sliced side."""
    def bevel(nm, p, diag, rot, depth, s=1.2):
        u = [x/math.hypot(*diag) for x in diag]
        return box(nm, [p[i]+u[i]*(s/2-depth) for i in range(3)], [s, s, s], c, mode="sub", rotate=rot)
    m = min(w, h, d)
    return grp(n, [box("mass", [0, h/2, 0], [w, h, d], c, round=.06),
                   box("top", [0, h+.5-m*.08, 0], [2, 1, 2], c, mode="sub", rotate=[tilt*.6, 0, tilt]),
                   bevel("shoulder", [w/2, h, 0], [1, 1, 0], [0, 0, 45], m*k),
                   bevel("brow", [0, h, d/2], [0, 1, 1], [45, 0, 0], m*k*.8),
                   bevel("flank", [-w/2, h/2, d/2], [-1, 0, 1], [0, 45, 0], m*k*1.1)], at=at, rotate=[0, yaw, 0])


# ---- tsukubai ----
def basin_tsukubai():
    BZc, H, R = -.06, .42, .27
    top, wy = H, H-.06
    drum = lathe("drum", [0, H/2, 0], [[.20, -H/2], [.255, -.14], [R+.015, .02], [R, .14], [R-.012, H/2]], ST)
    q = .177
    def stroke(n, x, z, w, l, a): return box(n, [x, top-.022, z], [w, .028, l], "#3a3d3a", rotate=[0, a, 0], mode="sub", round=.45)
    glyphs = [  # three brush strokes per character: a long sweep, an upright and a short flick
        stroke("n1", -.004, -q-.034, .125, .022, 7), stroke("n2", -.018, -q+.008, .022, .06, -6), stroke("n3", .034, -q+.012, .05, .02, -38),
        stroke("e1", q+.032, -.004, .022, .125, -5), stroke("e2", q-.008, -.036, .06, .02, 8), stroke("e3", q-.006, .028, .022, .058, 40),
        stroke("s1", .004, q-.016, .12, .022, -8), stroke("s2", -.034, q+.028, .022, .056, 34), stroke("s3", .022, q+.03, .058, .02, 10),
        stroke("w1", -q-.032, 0, .022, .13, 6), stroke("w2", -q+.012, -.03, .064, .02, -10), stroke("w3", -q+.01, .032, .048, .02, 42)]
    basin = grp("Basin", [drum, ring("lip", top-.022, top+.05, R-.022, .115, ST3, mode="sub"),
                          box("mouth", [0, top, 0], [.16, .24, .16], DKST, mode="sub", round=.04), *glyphs], at=[0, 0, BZc])
    # one uneven patch of three pebble sizes, turned five times round the drum
    patch = [(-33, .34, 0), (-24, .48, 2), (-13, .41, 1), (-4, .31, 2), (3, .50, 0), (12, .37, 0), (19, .46, 2), (27, .32, 1), (31, .52, 1)]
    sizes = [([.115, .07, .085], "#b4b4aa"), ([.08, .056, .095], ST2), ([.052, .04, .046], "#c3c0b2")]
    pebbles = grp("pebbles", [ball(f"p{i}", [r*math.sin(math.radians(a)), 0, r*math.cos(math.radians(a))], sizes[s][0], sizes[s][1], rotate=[0, a*3+i*40, 0]) for i, (a, r, s) in enumerate(patch)],
                  at=[0, .052, -.02], repeat=rad(5, .001))
    bed = grp("Sea", [S("polygon", "bed", [0, .025, 0], [1.16, .05, 1.16], DKST, points=9), pebbles])
    def slant(g, at, rot, c):
        g["children"].append(box("slant", at, [1, 1, 1], c, mode="sub", rotate=rot)); return g
    front = grp("maeishi", [S("polygon", "slab", [0, .065, 0], [.50, .13, .34], ST, points=7, round=.05),
                            box("facet", [.34, .24, 0], [.3, .3, .6], ST, mode="sub", rotate=[0, 0, 38]),
                            box("facet2", [-.20, .23, .22], [.4, .3, .3], ST, mode="sub", rotate=[30, -30, -20])], at=[.02, 0, .46], rotate=[0, 6, 0])
    stones = grp("Stones", [front,
        slant(rock("candle_stone", [.45, 0, .11], .30, .21, .29, ST2, yaw=28, tilt=10), [.34, .55, .25], [35, 25, -40], ST2),
        slant(rock("pail_stone", [-.45, 0, .13], .32, .16, .31, ST3, yaw=-22, tilt=-9), [-.36, .5, .25], [32, -30, 42], ST3),
        slant(rock("back_right", [.33, 0, -.37], .29, .43, .25, ST3, yaw=40, tilt=24, k=.55), [.36, .72, .25], [28, 30, -46], ST3),
        slant(rock("back_right_low", [.50, 0, -.15], .19, .17, .22, DKST, yaw=12, tilt=-18, k=.5), [.26, .50, .2], [40, 20, -38], DKST),
        slant(rock("back_left", [-.38, 0, -.31], .29, .29, .27, ST, yaw=-38, tilt=-22, k=.55), [-.30, .60, .28], [30, -35, 45], ST),
    ])
    moss = grp("Moss", [ball("clump", [.20, .05, -.39], [.17, .10, .13], MOSS), ball("clump2", [.27, .05, -.27], [.11, .07, .10], MOSS), ball("clump3", [-.36, .05, -.12], [.13, .08, .15], MOSS)])
    PZ, PY, END = -.45, .66, BZc-.012
    def node(n, at, r, ax): return cyl(n, at, r, .022, BAM_D, axis=ax, round=.3)
    spout = grp("Kakei", [cyl("post", [0, .36, PZ], .062, .72, BAM), node("post_node", [0, .30, PZ], .07, "y"), node("post_cap", [0, .715, PZ], .07, "y"),
                          cyl("post_bore", [0, .73, PZ], .04, .08, BAM_D, mode="sub"),
                          grp("pipe", [cyl("tube", [0, PY, (PZ+END+.02)/2], .042, END+.02-PZ, "#bdb96c", axis="z"), node("n1", [0, PY, -.30], .05, "z"),
                                       box("slant", [0, PY+.05, END+.02], [.2, .1, .1], BAM_D, mode="sub", rotate=[45, 0, 0]),
                                       cyl("bore", [0, PY, END], .026, .14, BAM_D, axis="z", mode="sub")]),
                          cyl("lashing", [0, PY, PZ], .071, .075, ROPE, round=.2), box("lash_groove", [0, PY, PZ], [.2, .01, .2], DKW, mode="seam", blend=.009)])
    ly = top+.058
    ladle = grp("Ladle", [grp("rest", [cyl("rod", [0, top+.014, 0], .014, .52, BAM_D, axis="x", round=.3)], at=[0, 0, .15]),
                          grp("cup", [cyl("can", [0, 0, 0], .058, .075, PALE, round=.08), cyl("inside", [0, .02, 0], .045, .07, DKW, mode="sub"),
                                      ring("hoop", -.022, -.008, .062, .05, DKW)], at=[-.14, ly, .11]),
                          S("cylinder", "handle", [.055, ly+.008, .132], [.026, .37, .026], PALE, rotate=[0, 11, 90])], at=[0, 0, BZc])
    low = PY-.03
    water = [box("water", [0, wy-.01, BZc], [.158, .02, .158], WATER), cyl("thread", [0, (low+wy)/2, END], .009, low-wy, "#b9d6da"),
             ring("ripple", wy-.002, wy+.004, .034, .022, "#8fb4ba", at=[0, 0, END])]
    about = ("Tsukubai, 1.2 m. Mass: a bellied stone drum (lathe) in a pebble 'sea'. Cut: dished rim, square mouth, four three-stroke brush characters. "
             "Bamboo kakei on a lashed post reaches over the mouth, a thin thread of water falling in; ladle on a rod. One uneven pebble patch of three sizes turned five times; "
             "flat kneeling stone in front, wide low candle and pail stones, two tall back stones, all sliced on slants.")
    return about, [L("Stone", [bed, basin, stones, moss], .9), L("Wood", [spout, ladle], .7), L("Glass", water, .05)]


# ---- drum bridge ----
def bridge_taiko():
    VM, DECK, IRONB, FIN = "#b8432f", "#4a3022", "#3b3f45", "#a8904a"
    c, y0, y1 = 1.9, .26, 1.08
    R = (c*c+(y1-y0)**2)/(2*(y1-y0)); Y = y1-R
    arc = lambda x, r=R: Y+math.sqrt(r*r-x*x)
    def band(n, ro, ri, depth, col, z=0, xh=2.0, **k):
        return grp(n, [cyl("o", [0, Y, z], ro, depth, col, axis="z"), cyl("i", [0, Y, z], ri, depth+.5, col, axis="z", mode="sub"),
                       box("clip", [0, 1.5, z], [2*xh, 3, depth+.2], col, mode="intersect")], **k)
    m = round(2*math.pi*R/.34)
    deck = grp("Deck", [band("planks", R, R-.09, 1.44, DECK, xh=2.02),
                        box("joints", [0, Y, 0], [.018, .05, 1.7], "#24150e", mode="seam", blend=.012, repeat=rad(m, R, "z")),
                        grp("battens", [box("batten", [0, 0, 0], [.075, .045, 1.22], AGW, round=.15)], at=[0, Y, 0], repeat=rad(m, R+.01, "z")),
                        box("on_span", [0, 1.5, 0], [3.7, 3, 2], AGW, mode="intersect"),
                        band("edge_batten", R+.04, R-.01, .085, AGW, z=.62, xh=1.95, mirror="z")])
    sill = grp("Sill", [box("board", [1.99, y0-.075, 0], [.26, .1, 1.46], DKW, round=.06)], mirror="x")
    girder = grp("Girders", [band("beam", R+.035, R-.25, .14, DKW, z=.73, xh=2.02), band("lip", R+.04, R-.02, .17, AGW, z=.73, xh=2.02),
                             band("groove", R-.14, R-.165, .03, "#24150e", z=.805, xh=2.02, mode="sub")], mirror="z")
    X, Z = .66, .55
    hx = arc(X, R-.09)-.03
    span, lo, hi = 2*Z, .14, hx-.18
    ang = math.degrees(math.atan2(hi-lo, span))
    trestle = grp("Trestles", [grp("legs", [box("leg", [X, hx/2, Z], [.14, hx, .14], DKW, round=.05)], mirror="z"),
                               box("cap_beam", [X, hx-.07, 0], [.17, .13, 1.62], DKW, round=.06), box("foot_tie", [X, .12, 0], [.09, .09, 1.36], AGW, round=.06),
                               box("brace_a", [X+.02, (lo+hi)/2, 0], [.05, .07, math.hypot(span, hi-lo)], AGW, rotate=[ang, 0, 0]),
                               box("brace_b", [X-.02, (lo+hi)/2, 0], [.05, .07, math.hypot(span, hi-lo)], AGW, rotate=[-ang, 0, 0]),
                               grp("pads", [box("pad", [X, .035, Z], [.26, .07, .26], ST3, round=.08)], mirror="z")], mirror="x")
    ties = box("tie_mid", [0, arc(0, R-.2), 0], [.13, .12, 1.5], DKW, round=.08)
    ZP = .73
    ENDS = [(1.83, .76, .17), (0, .76, .15), (.92, .66, .12)]
    def mir(x): return "xz" if x else "z"
    def post(n, x, h, w):
        b = arc(x, R-.1)
        return box(n, [x, (b+arc(x)+h)/2, ZP], [w, arc(x)+h-b, w], VM, round=.06, mirror=mir(x))
    posts = grp("Posts", [post(n, *p) for n, p in zip(("end_post", "centre_post", "mid_post"), ENDS)])
    rails = grp("Rails", [band("hand", R+.66, R+.565, .12, VM, z=ZP, xh=1.83, mirror="z"), band("middle", R+.35, R+.28, .07, VM, z=ZP, xh=1.83, mirror="z")])
    metal = [grp("Caps", [box(f"cap{i}", [x, arc(x)+h+.03, ZP], [w+.035, .085, w+.035], IRONB, round=.15, mirror=mir(x)) for i, (x, h, w) in enumerate(ENDS)])]
    for n, x, s in (("giboshi_end", 1.83, 1.15), ("giboshi_centre", 0, 1.0)):
        prof = [[.07, 0], [.075, .03], [.045, .05], [.05, .07], [.095, .125], [.082, .175], [.04, .21], [0, .25]]
        metal.append(lathe(n, [x, arc(x)+.83+.125*s, ZP], [[r*s, (h-.125)*s] for r, h in prof], FIN, mirror=mir(x)))
    # iron straps round each post where the middle rail passes, with a domed nail cover on the outer face
    metal += [grp("Straps", [box(f"strap{i}", [x, arc(x, R+.315), ZP], [w+.03, .11, w+.03], IRONB, round=.1, mirror=mir(x)) for i, (x, h, w) in enumerate(ENDS)]),
              grp("Nail_covers", [cyl(f"cover{i}", [x, arc(x, R+.315), ZP+w/2+.02], .038, .035, FIN, axis="z", round=.6, mirror=mir(x)) for i, (x, h, w) in enumerate(ENDS)]),
              grp("Girder_nails", [cyl("nail", [.33, arc(.33, R-.08), ZP+.07], .034, .035, IRONB, axis="z", round=.5), cyl("nail_b", [1.38, arc(1.38, R-.08), ZP+.07], .034, .035, IRONB, axis="z", round=.5)], mirror="xz"),
              grp("shoes", [box("strap", [1.93, .14, ZP], [.09, .25, .17], IRONB, round=.08)], mirror="xz")]
    stone = [grp("Abutment", [box("block", [1.95, .085, 0], [.56, .17, 1.86], ST, round=.04), box("step", [2.33, .045, 0], [.22, .09, 1.98], ST3, round=.06),
                              box("cope_joint", [1.95, .17, .32], [.62, .06, .018], DKST, mode="seam", blend=.016, mirror="z"),
                              box("long_joint", [2.02, .09, 0], [.018, .3, 2.1], DKST, mode="seam", blend=.016),
                              box("face_joint", [1.82, .09, .86], [.018, .3, .3], DKST, mode="seam", blend=.016, mirror="z"),
                              box("step_joint", [2.33, .05, .50], [.3, .2, .018], DKST, mode="seam", blend=.016, mirror="z")], mirror="x")]
    about = ("Drum bridge span, 4.9 m over abutments and steps, one arc. Mass: a deck shell and two curved girders cut from rings about one centre. Cut: plank joints, girder groove, stone joints. "
             "Repeat: cross battens round the arc, edge battens. Two braced trestle bents under the deck. Vermilion posts and rails on a dark deck, black iron post caps and straps, bronze giboshi and nail covers. Mirrored in x and z.")
    return about, [L("Wood", [deck, sill, girder, ties, trestle, posts, rails], .75), L("Metal", metal, .4, 1), L("Stone", stone, .9)]


# ---- stone lanterns ----
def hexa(n, at, r, h, c, **k): return S("polygon", n, at, [2*r, h, 2*r], c, points=6, **k)


def hexroof(n, y, r, prof, c, ridge=.018, rw=.05):
    """Hexagonal stone roof: a concave turned solid trimmed to six sides, with hip ridges following the same curve. prof heights from the eave (y)."""
    top = prof[-1][1]
    body = grp("body", [lathe("curve", [0, y+top/2, 0], [[a, h-top/2] for a, h in prof], c), hexa("sides", [0, y+top/2, 0], r, top+.1, c, mode="intersect")])
    hips = grp("hips", [lathe("curve", [0, y+top/2+ridge, 0], [[a+ridge*.5, h-top/2] for a, h in prof], c),
                        grp("spokes", [box("spoke", [0, 0, 0], [rw, top+.1, r], c)], at=[0, y+top/2+ridge, 0], repeat=rad(6, r/2), mode="intersect"),
                        hexa("trim", [0, y+top/2, 0], r+.012, top+.2, c, mode="intersect")])
    return grp(n, [body, hips])


def faces(n, cy, ap, yaw, kids, mode="add"):
    """The same carving on two opposite faces of a hexagon (faces lie at yaw+30 from its corners)."""
    return grp(n, kids, at=[0, cy, 0], rotate=[0, yaw+30, 0], repeat=rad(2, ap), mode=mode)


def lantern_kasuga():
    def petals(n, y, r, a, b, rx, turn, c): return grp(n, [almond("leaf", [0, 0, 0], a, b, .04, c, rotate=[rx, 0, 0])], at=[0, y, 0], rotate=[0, turn, 0], repeat=rad(12, r))
    base_ap = .39*.866
    base = grp("Base", [hexa("step", [0, .09, 0], .48, .18, ST2, round=.02), hexa("plinth", [0, .27, 0], .39, .18, ST, round=.02),
                        grp("panels", [box("panel", [0, 0, 0], [.27, .12, .044], ST3)], at=[0, .27, 0], repeat=rad(6, base_ap), rotate=[0, 30, 0], mode="sub"),
                        grp("carving", [box("slot", [0, 0, 0], [.17, .05, .09], DKST, round=.6)], at=[0, .27, 0], repeat=rad(6, base_ap), rotate=[0, 30, 0], mode="sub"),
                        cyl("seat", [0, .39, 0], .27, .06, ST),
                        petals("lotus_down_low", .395, .27, .062, .10, 108, 15, ST2), petals("lotus_down", .43, .21, .058, .09, 122, 0, ST),
                        cyl("collar", [0, .455, 0], .18, .08, ST2, round=.15)])
    shaft = grp("Shaft", [lathe("column", [0, .76, 0], [[.165, -.30], [.145, -.14], [.132, 0], [.14, .14], [.155, .30]], ST),
                          cyl("band_low", [0, .50, 0], .185, .045, ST2, round=.3), cyl("band_mid", [0, .76, 0], .17, .085, ST2, round=.2),
                          ring("band_groove", .752, .768, .3, .158, DKST, mode="sub"), cyl("band_top", [0, 1.035, 0], .175, .045, ST2, round=.3)])
    mid = grp("Chudai", [lathe("cushion", [0, 1.11, 0], [[.16, -.055], [.21, -.02], [.27, .055]], ST2),
                         petals("lotus_up_low", 1.095, .235, .058, .085, 32, 15, ST2), petals("lotus_up", 1.12, .285, .062, .08, 44, 0, ST),
                         hexa("slab", [0, 1.23, 0], .41, .13, ST, round=.02),
                         grp("slab_panels", [box("panel", [-.075, 0, 0], [.12, .065, .04], ST3, mirror="x")], at=[0, 1.23, 0], repeat=rad(6, .41*.866-.012), rotate=[0, 30, 0], mode="sub")])
    H0, FH, r = 1.295, .425, .25
    cy = H0+FH/2; ap = r*.866; d = ap-.028
    cut = lambda n, yaw, kids: faces(n, cy, ap, yaw, kids, mode="sub")
    deer = [box("body", [-.008, -.045, 0], [.092, .052, .035], ST, round=.6), box("neck", [.035, -.008, 0], [.028, .08, .035], ST, rotate=[0, 0, -28]),
            box("head", [.062, .032, 0], [.05, .028, .035], ST, round=.5, rotate=[0, 0, -20]),
            box("antler", [.036, .072, 0], [.014, .07, .03], ST, rotate=[0, 0, 24]), 
            box("legs", [-.008, -.125, 0], [.014, .125, .03], ST, repeat=lin(4, 1, 1, .025, 0, 0))]
    fire = grp("Hibukuro", [hexa("box", [0, cy, 0], r, FH, ST, round=.015),
                            grp("panels", [box("panel", [0, 0, 0], [.19, FH-.07, .03], ST2)], at=[0, cy, 0], repeat=rad(6, ap), rotate=[0, 30, 0], mode="sub"),
                            hexa("hollow", [0, cy, 0], r-.065, FH-.07, "#c98a3c", mode="sub"),
                            cut("deer_window", 120, [box("open", [0, 0, 0], [.16, .31, .12], DKST, round=.03)]),
                            cut("moon_window", 0, [cyl("disc", [0, .02, 0], .078, .12, DKST, axis="z")]),
                            cut("lattice_window", 60, [box("open", [0, 0, 0], [.15, .29, .12], DKST, round=.03)]),
                            faces("deer", cy, d, 120, deer),
                            faces("moon", cy, d, 0, [cyl("shade", [.035, .042, 0], .066, .035, ST, axis="z")]),
                            faces("lattice", cy, d, 60, [box("upright", [0, 0, 0], [.018, .3, .028], ST, repeat=lin(2, 1, 1, .05, 0, 0)), box("rail", [0, 0, 0], [.16, .018, .028], ST, repeat=lin(1, 4, 1, 0, .07, 0))])])
    up = FH-.34
    R = .60
    prof = [[.57, 0], [.62, .065], [.46, .10], [.29, .17], [.19, .26], [.15, .31]]
    roof = grp("Kasa", [hexa("soffit", [0, 1.655+up, 0], .34, .04, ST2), hexroof("roof", 1.67+up, R, prof, ST),
                        grp("warabite", [cyl("roll", [0, 0, 0], .058, .085, ST, axis="x", round=.12), cyl("eye", [0, .006, 0], .022, .2, DKST, axis="x", mode="sub")], at=[0, 1.775+up, 0], repeat=rad(6, R-.045))])
    finial = grp("Hoju", [cyl("neck", [0, 1.995+up, 0], .135, .05, ST2, round=.25), lathe("lotus_cup", [0, 2.05+up, 0], [[.09, -.035], [.13, 0], [.155, .04]], ST),
                          cyl("waist", [0, 2.10+up, 0], .085, .035, ST2),
                          lathe("bud", [0, 2.20+up, 0], [[.07, -.09], [.125, -.045], [.135, 0], [.10, .05], [.035, .09], [0, .125]], ST)])
    wear = grp("Wear", [box("worn_edge", [.10, .215, .47], [.34, .08, .08], ST3, rotate=[45, 8, 0], round=.3),
                        box("chip_slab", [.205, 1.30, .36], [.13, .12, .13], ST3, rotate=[35, 30, 40]),
                        box("chip_eave", [.30, 1.70+up, .44], [.14, .14, .14], ST3, rotate=[40, 20, 35])], mode="sub")
    light = hexa("glow", [0, cy, 0], r-.085, FH-.09, "#ffc766")
    about = ("Kasuga lantern, 2.4 m: hexagonal stepped base with carved recesses, two rows of pointed lotus petals down on the base and up under the platform, banded entasis shaft, "
             "tall hollow fire box with deer, crescent moon and lattice windows on opposite faces and a warm light inside, concave hex roof with curled hip ridges, jewel bud. One worn edge and two chips.")
    return about, [L("Stone", [grp("Lantern", [base, shaft, mid, fire, roof, finial, wear], rotate=[0, 30, 0])], .9),
                   L("Glass", [grp("Light", [light], rotate=[0, 30, 0])], .3)]


def lantern_yukimi():
    Q = [0, -45, 0]
    leg = grp("leg", [cyl("outer", [.07, 0, 0], .34, .15, ST, axis="z"), cyl("inner", [.05, -.02, 0], .225, .4, ST, axis="z", mode="sub"),
                      box("quadrant", [.30, .25, 0], [.46, .50, .2], ST, mode="intersect"),
                      grp("flute", [cyl("o", [.07, 0, 0], .305, .04, ST3, axis="z"), cyl("i", [.07, 0, 0], .288, .2, ST3, axis="z", mode="sub")], at=[0, 0, .075], mirror="z", mode="sub")], rotate=Q)
    rib = grp("rib", [cyl("outer", [.07, 0, 0], .362, .055, ST2, axis="z"), cyl("inner", [.07, 0, 0], .325, .4, ST2, axis="z", mode="sub"),
                      box("quadrant", [.30, .27, 0], [.46, .42, .2], ST2, mode="intersect")], rotate=Q)
    scroll = grp("scroll", [cyl("roll", [.405, .068, 0], .068, .19, ST2, axis="z", round=.1),
                            cyl("groove", [.405, .068, .095], .046, .03, DKST, axis="z", mode="sub"), cyl("groove_back", [.405, .068, -.095], .046, .03, DKST, axis="z", mode="sub"),
                            cyl("eye", [.412, .072, 0], .022, .185, ST, axis="z", round=.2)], rotate=Q)
    legs = grp("Legs", [leg, rib, scroll], mirror="xz")
    cy, FH, r = .55, .24, .20
    ap = r*.866
    def cut(n, yaw, kids): return faces(n, cy, ap, yaw, kids, mode="sub")
    deck = grp("Table", [hexa("hub", [0, .325, 0], .22, .075, ST2, round=.02), hexa("slab", [0, .39, 0], .31, .07, ST, round=.02),
                         hexa("seat", [0, .43, 0], .245, .025, ST2)], rotate=[0, 30, 0])
    sq = lambda: [box("open", [0, 0, 0], [.13, .15, .1], DKST, round=.03)]
    fire = grp("Hibukuro", [hexa("box", [0, cy+.005, 0], r, FH, ST, round=.015),
                            grp("panels", [box("panel", [0, 0, 0], [.16, FH-.05, .026], ST2)], at=[0, cy, 0], repeat=rad(6, ap), rotate=[0, 30, 0], mode="sub"),
                            hexa("hollow", [0, cy, 0], r-.055, FH-.05, "#c98a3c", mode="sub"),
                            cut("front", 0, sq()), cut("side_a", 60, sq()), cut("side_b", 120, [cyl("moon", [0, 0, 0], .055, .1, DKST, axis="z")]),
                            *[faces(f"lattice_{yaw}", cy, ap-.022, yaw, [box("upright", [0, 0, 0], [.014, .16, .02], ST, repeat=lin(2, 1, 1, .043, 0, 0)), box("rail", [0, 0, 0], [.14, .014, .02], ST, repeat=lin(1, 2, 1, 0, .05, 0))]) for yaw in (0, 60)]])
    R = .48
    prof = [[.455, 0], [.48, .07], [.36, .125], [.23, .19], [.12, .24], [.08, .255]]
    roof = grp("Kasa", [hexa("soffit", [0, .685, 0], .25, .035, ST2),
                        hexroof("roof", .70, R, prof, ST, ridge=.018, rw=.045),
                        grp("upturn", [box("tip", [0, 0, 0], [.055, .04, .11], ST, rotate=[-35, 0, 0], round=.3)], at=[0, .792, 0], repeat=rad(6, R-.028)),
                        hexa("cap", [0, .952, 0], .125, .04, ST2, round=.05)])
    finial = grp("Hoju", [cyl("neck", [0, .985, 0], .06, .045, ST), lathe("knob", [0, 1.065, 0], [[.058, -.065], [.10, -.025], [.105, .01], [.072, .05], [.025, .075], [0, .1]], ST2)])
    chip = box("snow_chip", [.228, .758, .39], [.10, .08, .10], "#b4b6ae", rotate=[35, 25, 40], mode="sub")
    lantern = grp("Lantern", [legs, deck, grp("Upper", [fire, roof, chip, finial], rotate=[0, 30, 0])], at=[0, .062, 0])
    ground = grp("Flat_stone", [S("polygon", "slab", [0, .04, 0], [1.16, .08, 1.02], ST3, points=7, round=.12),
                                box("facet", [.60, .13, .2], [.35, .2, .6], ST3, mode="sub", rotate=[0, 24, 34]),
                                box("facet_b", [-.60, .12, -.3], [.35, .2, .6], ST3, mode="sub", rotate=[0, 35, -32])])
    light = hexa("paper_glow", [0, cy+.062, 0], r-.07, FH-.07, "#ffd184")
    about = ("Yukimi lantern, 1.15 m: four curved legs with a raised back rib, sunk flutes and scrolled feet, on one flat natural stone; hex table; fire box with lattice windows, warm paper light; "
             "a broad six-sided roof with thick eave, upturned corners and a snow-worn chip; jewel knob.")
    return about, [L("Stone", [ground, lantern], .9), L("Glass", [grp("Light", [light], rotate=[0, 30, 0])], .3)]


ALL = {"basin_tsukubai": basin_tsukubai, "bridge_taiko": bridge_taiko, "lantern_kasuga": lantern_kasuga, "lantern_yukimi": lantern_yukimi}
if __name__ == "__main__":
    for i in sys.argv[1:] or ALL:
        d = ROOT/"japanese/architecture/garden"/i
        about, layers = ALL[i]()
        n = max(int(p.stem[1:]) for p in (d/"candidates").glob("c*.json"))+1
        (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02d}")
