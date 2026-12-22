"""Japanese set, batch F (water), round 2.  python tools/designs/jp_F.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST = "#9a9c94", "#7d8079", "#5f635f"
STRAW, BAM, BAM2, IRON, WATER = "#d9bf7a", "#a8a35a", "#8f8c48", "#3b3f45", "#4f8590"


MOSS, HOLLOW = "#6f8a45", "#6e6636"

def rock(n, at, size, c, k=1, **kw):
    """A cut boulder: one block with three big tilted planes taken off it."""
    w, h, d = size
    cut = lambda i, p, r: box(f"plane{i}", p, [w*2, h, d*2], c, mode="sub", rotate=r)
    return grp(n, [box("block", [0, 0, 0], size, c, round=.18), cut(1, [k*w*.35, h*.93, 0], [6, 0, -k*24]),
                   cut(2, [-k*w*.45, h*.88, d*.2], [20, 25, k*22]), cut(3, [0, h*.9, -d*.5], [-28, -15, 0])], at=at, **kw)

def sluice_gate_suimon():
    seam = lambda n, at, size: box(n, at, size, DKST, mode="seam", blend=.035)
    cutters = lambda o: [box("batter_fb", [1.72, .87, 1.375+o], [3, 4, 1], ST, mode="sub", rotate=[-8, 0, 0], mirror="z"),
                         box("batter_side", [2.76+o, .87, 0], [1, 4, 3], ST, mode="sub", rotate=[0, 0, 8])]
    mass = [box("mass", [1.72, .8, 0], [1.24, 1.6, 1.9], ST), *cutters(0),
            seam("course_2", [1.7, .6, 0], [2, .4, 3]), seam("course_4", [1.7, 1.39, 0], [2, .38, 3]),
            seam("head_1", [1.75, .2, 0], [.5, .4, 3]), seam("head_2", [1.55, .6, 0], [.5, .4, 3]),
            seam("head_3", [1.8, 1.0, 0], [.46, .4, 3]), seam("head_4", [1.55, 1.39, 0], [.46, .38, 3]),
            seam("side_1", [2.2, .2, .05], [.6, .4, .66]), seam("side_2", [2.2, .6, -.22], [.6, .4, .6]),
            seam("side_3", [2.2, 1.0, .16], [.6, .4, .58]), seam("side_4", [2.2, 1.39, -.1], [.6, .38, .62])]
    q = [box(f"q{i}", [2.45-lx/2, y, 1.1-lz/2], [lx, .37, lz], ST2 if i % 2 else "#a6a89f", round=.1, mirror="z")
         for i, (y, lx, lz) in enumerate([(.2, .78, .52), (.6, .58, .72), (1.0, .76, .52), (1.39, .56, .68)])]
    quoins = grp("Quoins", q + cutters(.035))
    nose = grp("Cutwater", [lathe("prow", [1.55, .66, .88], [[.45, -.66], [.42, .42], [.36, .5], [0, .55]], ST),
                            seam("j1", [1.55, .6, 1.2], [1.2, .4, 1]), seam("j2", [1.55, .2, 1.2], [.02, .4, 1])])
    plaque = grp("Plaque", [box("slab", [0, 0, 0], [.5, .54, .16], "#b2b3a9", round=.05), box("field", [0, 0, .1], [.4, .44, .1], ST2, mode="sub"),
                            grp("waves", [grp("wave", [cyl("o", [0, 0, 0], .1, .05, "#c2c2b8", axis="z"), cyl("i", [0, 0, 0], .06, .2, "#c2c2b8", axis="z", mode="sub"),
                                                       box("low", [0, -.15, 0], [.3, .3, .3], "#c2c2b8", mode="sub")], at=[0, 0, 0], repeat=lin(2, 3, 1, .19, .13, 0))], at=[0, -.02, .045])], at=[1.55, .72, 1.27])
    cope = [box("cope", [1.69, 1.66, 0], [1.22, .15, 1.68], ST2, round=.08),
            box("worn_fb", [1.69, 1.76, .86], [2, .11, .11], ST2, mode="sub", rotate=[45, 0, 0], mirror="z"),
            box("worn_out", [2.3, 1.76, 0], [.11, .11, 3], ST2, mode="sub", rotate=[0, 0, 45]), box("worn_in", [1.08, 1.76, 0], [.11, .11, 3], ST2, mode="sub", rotate=[0, 0, 45]),
            seam("cope_joint", [1.69, 1.66, .27], [2, 1, .54])]
    stone = [grp("Abutments", [grp("mass_cut", mass), quoins, nose, grp("coping", cope)], mirror="x"), plaque,
             grp("Sill", [box("sill", [0, .09, 0], [2.3, .18, 1.7], ST2, round=.04),
                          box("slab_joint", [0, .09, 0], [.76, .5, 3], DKST, mode="seam", blend=.03), box("step_joint", [0, .09, .5], [4, .5, .5], DKST, mode="seam", blend=.03)])]
    posts = grp("Posts", [box("post", [1.0, 1.66, 0], [.26, 3.0, .38], DKW, round=.04),
                          box("groove", [.9, 1.45, 0], [.16, 2.7, .16], "#2e1f16", mode="sub"),
                          box("guide", [.855, 1.24, .12], [.07, 2.16, .07], AGW, round=.1, mirror="z"),
                          box("foot_block", [1.02, .3, 0], [.3, .24, .5], AGW, round=.05)], mirror="x")
    gate = grp("Gate", [grp("leaf", [box("planks", [0, 1.25, 0], [1.84, 1.1, .15], AGW), box("plank_joints", [0, 1.25, 0], [3, .26, 1], DKW, mode="seam", blend=.03),
                                     box("plank_joints_2", [0, 1.77, 0], [3, .26, 1], DKW, mode="seam", blend=.03)]),
                        box("batten", [.5, 1.3, .09], [.13, 1.14, .07], DKW, round=.08, mirror="x"),
                        box("ledger", [0, 1.3, .11], [1.62, .17, .1], "#4a2f1f", round=.12, repeat=lin(1, 2, 1, 0, .6, 0))])
    # roof over the head beam: one board slope with bargeboard, mirrored in z
    ang = 28; H = .44*math.tan(math.radians(ang)); LEN = .46/math.cos(math.radians(ang))
    slope_ = grp("slope", [box("deck", [0, 0, 0], [3.04, .07, LEN+.04], AGW), box("board_joint", [0, .035, 0], [.02, .05, 1], DKW, mode="sub", repeat=lin(10, 1, 1, .3, 0, 0)),
                           box("batten_low", [0, .05, LEN*.3], [3.04, .04, .09], DKW, round=.1),
                           box("barge", [1.54, -.02, 0], [.08, .15, LEN+.12], DKW, round=.08, mirror="x")], at=[0, 3.35+H/2, .23], rotate=[ang, 0, 0])
    roof = [grp("Roof", [slope_], mirror="z"), box("ridge", [0, 3.38+H, 0], [3.22, .1, .14], DKW, round=.15),
            grp("roof_ties", [box("tie", [0, 3.29, 0], [.11, .13, .88], DKW, round=.08, repeat=lin(3, 1, 1, 1.22, 0, 0)),
                              box("king", [0, 3.47, 0], [.1, .26, .1], DKW, repeat=lin(3, 1, 1, 1.22, 0, 0))])]
    hand = grp("hub", [cyl("boss", [0, 0, 0], .17, .15, AGW, axis="x", round=.08),
                       grp("spokes", [box("spoke", [0, 0, 0], [.06, .06, .38], PALE, round=.2), cyl("grip", [0, 0, .2], .048, .14, DKW, axis="z", round=.6)], repeat=rad(6, .27, "x"))], at=[1.45, 2.5, 0])
    ratchet = grp("Ratchet", [cyl("wheel", [0, 0, 0], .24, .08, DKW, axis="x"),
                              grp("teeth", [box("notch", [0, 0, 0], [.2, .08, .08], DKW, rotate=[28, 0, 0], mode="add")], repeat=rad(12, .23, "x"))], at=[1.23, 2.5, 0])
    pawl = [box("pawl", [1.23, 2.8, -.03], [.06, .07, .3], "#4a2f1f", rotate=[30, 0, 0], round=.15), cyl("pivot", [1.18, 2.87, -.14], .045, .18, DKW, axis="x")]
    frame = [box("head_beam", [0, 3.12, 0], [2.72, .22, .34], DKW, round=.05),
             grp("pegs", [box("wedge", [1.22, 3.12, 0], [.07, .34, .09], PALE, round=.1)], mirror="x"),
             cyl("drum", [0, 2.5, 0], .13, 2.92, PALE, axis="x", round=.04), grp("Handspikes", [hand], mirror="x"), ratchet, *pawl]
    walk = grp("Walkway", [box("bearer", [0, 1.78, -.34], [3.9, .13, .12], DKW, round=.06), box("bearer_2", [0, 1.78, -.74], [3.9, .13, .12], DKW, round=.06),
                           box("boards", [0, 1.87, -.54], [.245, .07, .6], AGW, round=.08, repeat=lin(15, 1, 1, .26, 0, 0))])
    coil = grp("coil", [grp("tilt", [cyl("turn", [0, 0, 0], .162, .038, STRAW, axis="x", round=.6)], rotate=[0, 9, 0])], at=[.5, 2.5, 0], repeat=lin(7, 1, 1, .046, 0, 0))
    metal = [grp("Rope_and_rod", [coil, cyl("fall", [.5, 2.14, .13], .03, .72, STRAW), cyl("eye", [.5, 1.82, .11], .08, .06, IRON, axis="z"), cyl("eye_hole", [.5, 1.82, .11], .04, .3, IRON, axis="z", mode="sub")], mirror="x"),
             box("shoe", [0, .71, 0], [1.62, .12, .2], IRON, round=.08),
             grp("Nails", [cyl("nail", [0, 1.3, .165], .035, .05, IRON, axis="z", round=.4, repeat=lin(7, 2, 1, .23, .6, 0))]),
             grp("Cramp", [box("bar", [1.69, 1.745, .54], [.1, .035, .32], IRON), box("ends", [1.69, 1.745, .54], [.18, .04, .07], IRON, repeat=lin(1, 1, 2, 0, 0, .28))], mirror="x"),
             grp("Drum_bands", [cyl("band", [1.34, 2.5, 0], .15, .06, IRON, axis="x")], mirror="x"),
             grp("Post_straps", [box("s", [1.0, 1.98, 0], [.28, .07, .4], IRON)], mirror="x")]
    about = ("Mass: two battered stone abutments with long-and-short quoins, a rounded cutwater nose and worn copings, on a sill; grooved guide posts carry a head beam under a two-slope board roof. "
             "Joints: courses as seams on all faces. Sunken wave plaque on one nose. Windlass with ratchet and pawl, spoked ends, rope coils; ledgered, iron-shod gate.")
    return about, [L("Stone", stone, .95), L("Wood", [posts, gate, *frame, *roof, walk], .8), L("Metal", metal, .45, 1)]


def waterwheel_yosui():
    Y = 1.75
    rim_in = [cyl("o", [0, Y, .27], 1.3, .2, AGW, axis="z"), cyl("i", [0, Y, .27], 1.12, .6, AGW, axis="z", mode="sub")]
    rim_in += [box(f"felloe_{i}", [0, Y, .27], [.04, 3, .4], DKW, mode="seam", blend=.025, rotate=[0, 0, a]) for i, a in enumerate((11, 56, 101, 146))]
    rim_in += [cyl("lamination", [0, Y, .27], 1.21, .4, DKW, axis="z", mode="seam", blend=.02)]
    paddle = [box("board", [0, 0, 0], [.08, .3, .62], PALE, round=.05), cyl("dish", [.365, 0, 0], .35, .42, AGW, axis="z", mode="sub"),
              box("brace", [-.07, -.09, 0], [.12, .06, .34], DKW, rotate=[0, 0, 30]), cyl("peg", [0, -.08, .39], .028, .05, DKW, axis="z", mirror="z", round=.3)]
    wood = [grp("Rims", rim_in, mirror="z"),
            grp("Spokes", [box("spoke", [0, 0, 0], [.11, 1.26, .1], DKW, round=.08)], at=[0, Y, .27], repeat=rad(8, .7, "z")),
            grp("Spokes_back", [box("spoke", [0, 0, 0], [.11, 1.26, .1], DKW, round=.08)], at=[0, Y, -.27], repeat=rad(8, .7, "z")),
            grp("Paddles", paddle, at=[0, Y, 0], repeat=rad(16, 1.31, "z")),
            cyl("Axle", [0, Y, 0], .14, 1.86, DKW, axis="z", round=.04), S("polygon", "Hub", [0, Y, 0], [.72, .76, .72], AGW, axis="z", points=8, round=.04),
            grp("Trestles", [box("leg", [.47, 1.0, .76], [.16, 1.85, .15], DKW, round=.06, rotate=[0, 0, 25.4]),
                             box("tie", [0, .72, .76], [1.34, .11, .09], AGW, round=.08), box("bearing", [0, Y-.06, .76], [.46, .34, .22], AGW, round=.1),
                             box("sill", [.86, .17, 0], [.18, .15, 1.96], AGW, round=.06), box("cross_sill", [0, .19, .76], [2.06, .11, .13], DKW, round=.08),
                             box("wedge", [1.06, .19, .76], [.07, .2, .07], PALE, round=.1)], mirror="xz"),
            grp("Trough", [box("body", [.92, 2.76, -.83], [2.5, .26, .4], PALE, round=.04), box("channel", [.92, 2.83, -.83], [2.7, .22, .28], AGW, mode="sub")]),
            grp("Trough_cleats", [box("cleat", [.92, 2.73, -.83], [.08, .26, .46], DKW, round=.1, repeat=lin(3, 1, 1, .78, 0, 0))]),
            grp("Trough_posts", [box("king", [0, 2.14, -.78], [.13, 1.05, .12], DKW, round=.06), box("outer", [1.82, 1.38, -.83], [.15, 2.55, .15], DKW, round=.06),
                                 box("outer_brace", [1.6, 2.37, -.83], [.09, .66, .09], AGW, rotate=[0, 0, 40]), box("outer_sill", [1.82, .17, -.83], [.45, .13, .2], AGW, round=.06)])]
    # buckets on both faces: slanted bamboo tubes, mouth leading, lashed with straw rope
    a = math.radians(62); ax = (math.sin(a), math.cos(a)); tilt = [0, 0, -62]
    along = lambda d, z: [ax[0]*d, ax[1]*d, z]
    buckets = []
    for s, nm in ((1, "Buckets_front"), (-1, "Buckets_back")):
        z = s*.485
        tube = [cyl("tube", [0, 0, z], .13, .56, BAM, rotate=tilt, round=.05), cyl("bore", along(.1, z), .092, .56, "#4f4a26", rotate=tilt, mode="sub")]
        buckets.append(grp(nm, tube, at=[0, Y, 0], repeat=rad(8, 1.29, "z")))
        buckets.append(grp(nm+"_nodes", [ring("node", -.022, .022, .145, .11, BAM2, at=along(d, z), rotate=tilt) for d in (-.22, .25)], at=[0, Y, 0], repeat=rad(8, 1.29, "z")))
        buckets.append(grp(nm+"_rope", [ring("turns", -.045, .045, .15, .115, STRAW, at=along(.02, z), rotate=tilt),
                                        box("tail", [.02, -.1, z-s*.07], [.07, .22, .09], STRAW, round=.3)], at=[0, Y, 0], repeat=rad(8, 1.29, "z")))
    stone = [grp("Feet", [rock("foot", [.86, .08, .76], [.46, .18, .46], ST)], mirror="xz"),
             rock("post_foot", [1.82, .08, -.83], [.6, .18, .48], ST2, k=-1)]
    metal = [grp("Axle_hoops", [cyl("pin", [0, Y, .93], .09, .08, IRON, axis="z", mirror="z", round=.2)]),
             grp("Hub_bands", [S("polygon", "band", [0, Y, .34], [.77, .09, .77], IRON, axis="z", points=8, mirror="z"), cyl("collar", [0, Y, .41], .19, .07, IRON, axis="z", mirror="z")]),
             grp("Rim_bolts", [cyl("bolt", [0, 0, 0], .042, .78, IRON, axis="z", round=.3)], at=[0, Y, 0], rotate=[0, 0, 22.5], repeat=rad(8, 1.17, "z")),
             grp("Bearing_straps", [box("strap", [.15, Y-.06, .76], [.05, .37, .25], IRON)], mirror="xz")]
    about = ("Mass: two thick felloe rims on an octagonal hub, carried by one A-frame each side on a notched sill frame. Cut: felloe joints and lamination as seams, dished paddles, hollow buckets, trough. "
             "Repeats: 8 spokes per rim, 16 braced and pegged paddles, 8 lashed bamboo buckets per face. Delivery trough at the back so the wheel face stays clear. Cut boulders underfoot.")
    return about, [L("Wood", wood, .8), L("Accent", buckets, .6), L("Stone", stone, .95), L("Metal", metal, .45, 1)]


def water_pipe_kakehi():
    Rc, rp, A = .22, .085, 6.0
    xs, hs = (-1.2, .05, 1.1), (1.95, 1.6, 1.275)
    t = math.tan(math.radians(A))
    bamboo, wood, stone = [], [], []
    for i, (x, h, lo, hi) in enumerate(zip(xs, hs, (-1.67, -.65, .5), (-.42, .72, 1.75)), 1):
        yc = h-.5
        for _ in range(60): yc = .5*yc + .5*(h - (Rc+rp)/math.sin(math.atan(.55/yc)) + .03)
        th = math.atan(.55/yc); top = h+.16
        poles = []
        for s in (1, -1):
            z0, z1 = s*.55, -s*(.55/yc)*(top-yc)
            ln = math.hypot(z0-z1, top-.05)
            ang = math.degrees(math.atan2(z1-z0, top-.05))
            poles.append(grp(f"pole_{'ab'[s > 0]}", [cyl("culm", [0, 0, 0], rp, ln, BAM if s > 0 else BAM2, round=.04),
                                                     cyl("node", [0, 0, 0], rp+.016, .045, "#77733c", round=.3, repeat=lin(1, 4, 1, 0, ln/4, 0))], at=[x+s*.055, (top+.05)/2, (z0+z1)/2], rotate=[ang, 0, 0]))
        bamboo.append(grp(f"Trestle_{i}", poles + [cyl("brace", [x, yc*.36, 0], .045, 2*.55*.64+.2, BAM2, axis="z")]))
        bamboo.append(grp(f"Lashing_{i}", [cyl("turn", [0, 0, 0], .15, .042, STRAW, axis="x", round=.6, repeat=lin(5, 1, 1, .048, 0, 0))], at=[x, yc, 0]))
        ln, mid = hi-lo, (lo+hi)/2
        bamboo.append(grp(f"Channel_{i}", [cyl("culm", [0, 0, 0], Rc, ln, BAM, axis="x"),
                                           cyl("node", [0, 0, 0], Rc+.028, .065, BAM2, axis="x", round=.25, repeat=lin(3, 1, 1, (ln-.16)/2, 0, 0)),
                                           cyl("core", [0, 0, 0], Rc-.012, ln-.14, BAM, axis="x"),
                                           cyl("bore", [0, 0, 0], Rc-.06, ln+.2, HOLLOW, axis="x", mode="sub"),
                                           box("split", [0, .5, 0], [ln+.4, 1, 1], STRAW, mode="sub")], at=[mid, h-(mid-x)*t, 0], rotate=[0, 0, -A]))
        for s in (1, -1):
            stone.append(S("polygon", f"foot_{i}{'ab'[s > 0]}", [x+s*.055, .07, s*.57], [.4, .15, .36], ST if s > 0 else ST2, points=7, round=.18, rotate=[0, 17*i*s, 0]))
    # catch box on a coursed stone pier at the high end
    pier = grp("Pier", [box("shaft", [0, .82, 0], [.5, 1.64, .6], ST, round=.04), box("batter", [.62, .8, 0], [.6, 2.4, 1], ST, mode="sub", rotate=[0, 0, 4], mirror="x"),
                        box("courses", [0, .62, 0], [2, .41, 2], DKST, mode="seam", blend=.025), box("courses_2", [0, 1.44, 0], [2, .41, 2], DKST, mode="seam", blend=.025),
                        box("heads", [.1, .62, 0], [.3, .41, 2], DKST, mode="seam", blend=.025),
                        box("cap", [0, 1.69, 0], [.62, .12, .78], ST2, round=.12)], at=[-1.77, 0, 0])
    stone.append(pier)
    wood.append(grp("Catch_box", [box("tank", [0, 1.96, 0], [.46, .44, .62], AGW, round=.04), box("boards", [0, 1.95, 0], [2, .14, 2], DKW, mode="seam", blend=.022),
                                  box("hollow", [0, 2.1, 0], [.32, .4, .48], "#3f2a1c", mode="sub"), box("notch", [.23, 2.12, 0], [.24, .2, .32], "#3f2a1c", mode="sub"),
                                  box("corner", [.23, 1.97, .31], [.09, .5, .09], DKW, round=.1, mirror="xz")], at=[-1.77, 0, 0]))
    B = 1.95
    boulder = grp("Boulder", [box("mass", [0, .34, 0], [1.14, .72, 1.12], ST, round=.3),
                              box("p1", [.82, .7, 0], [.6, 1.2, 2], ST, mode="sub", rotate=[0, 8, 28]), box("p2", [-.82, .66, .1], [.6, 1.2, 2], ST, mode="sub", rotate=[0, -14, -26]),
                              box("p3", [0, .7, .82], [2, 1.2, .6], ST, mode="sub", rotate=[-30, 12, 0]), box("p4", [0, .62, -.82], [2, 1.2, .6], ST, mode="sub", rotate=[26, -18, 0]),
                              box("top", [0, 1.14, 0], [2, 1, 2], ST2, mode="sub")], at=[B, 0, 0])
    basin = grp("Bowl", [ring("lip", .6, .74, .47, .36, "#b2b3a9", round=.12), cyl("hollow", [0, .68, 0], .365, .42, ST2, mode="sub"),
                         box("overflow", [0, .74, .42], [.16, .1, .2], ST2, mode="sub"), box("spout", [0, .655, .47], [.19, .06, .17], "#b2b3a9", round=.15)], at=[B, 0, 0])
    moss = [ball(f"moss{i}", p, d, MOSS) for i, (p, d) in enumerate([([B-.34, .66, .33], [.34, .15, .3]), ([B+.36, .62, -.3], [.3, .18, .34]), ([B-.5, .3, .42], [.24, .34, .24])])]
    stone += [grp("Basin", [boulder, basin, *moss])]
    flag = lambda n, x, z, w, d, c, r: S("polygon", n, [x, .035, z], [w, .085, d], c, points=7, round=.2, rotate=[0, r, 0])
    stone += [grp("Bed", [flag("s1", 1.88, 0, 1.3, 1.25, DKST, 0), flag("s2", 1.22, .28, .7, .6, ST2, 20), flag("s3", 1.2, -.3, .66, .62, "#6d716b", 50),
                          flag("s4", 1.55, .7, .6, .46, ST2, 33), flag("s5", 2.24, .5, .56, .5, "#6d716b", 12), flag("s6", 2.22, -.52, .62, .5, ST2, 41), flag("s7", .82, 0, .46, .54, DKST, 8),
                          *[ball(f"pebble{i}", [x, .075, z], [d, d*.6, d*.8], c, rotate=[0, 37*i, 0]) for i, (x, z, d, c) in enumerate(
                              [(1.35, .62, .16, ST), (1.95, .7, .13, DKST)])]]),
              rock("set_rock", [2.32, .17, -.34], [.42, .46, .46], ST2, k=1), rock("set_rock_2", [1.5, .14, -.68], [.5, .36, .4], ST, k=-1)]
    water = [cyl("water", [B, .665, 0], .375, .04, WATER)]
    ladle = grp("Ladle", [cyl("handle", [-.2, .815, 0], .028, .8, PALE, axis="x", round=.2),
                          grp("cup", [cyl("pail", [.2, .875, 0], .115, .16, AGW, round=.05), cyl("band", [.2, .9, 0], .123, .03, DKW), cyl("hollow", [.2, .92, 0], .088, .14, DKW, mode="sub")])], at=[B, 0, .02], rotate=[0, -12, 0])
    bamboo.append(grp("Ladle_rest", [cyl("rod", [.13, .765, 0], .03, 1.02, BAM, axis="z", round=.2, repeat=lin(2, 1, 1, .16, 0, 0))], at=[B, 0, 0]))
    about = ("Mass: a catch box on a stone pier feeds three thick split-bamboo lengths that step down, each ending inside the next, on lashed bamboo trestles, into a dressed bowl in a mossy boulder. "
             "Cut: bored culms with node grooves, hollow ends, boulder planes, overflow lip. Base: flag bed with pebbles and set rocks. Ladle on a bamboo rest.")
    return about, [L("Accent", bamboo, .6), L("Stone", stone, .95), L("Wood", wood+[ladle], .8), L("Glass", water, .05)]


TABLE = {f.__name__: f for f in (sluice_gate_suimon, waterwheel_yosui, water_pipe_kakehi)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/water"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
