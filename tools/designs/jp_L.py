"""Japanese set, batch L (smith's forge, hand quern, sake jar rack).  python tools/designs/jp_L.py [id ...]  writes the next free candidate."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST, STL = "#9a9c94", "#7d8079", "#5f635f", "#aaaca2"
STRAW, THATCH, THATCH2, PAPER, VERM = "#d9bf7a", "#b09a5e", "#8d7a48", "#e6dfcd", "#b8432f"
IRON, IRON2, EARTH, CLAY, CLAY2, COAL, EMBER, GLOW = "#3b3f45", "#595f68", "#6b5338", "#cfae85", "#a98560", "#2b2624", "#e0621f", "#f5b23a"
WATER, FLOUR = "#4f7480", "#efe9d8"


STEEL, STEEL2, HEMP, BAMBOO, BEAN, GLAZE, GLAZE2, INK, SOOT = "#7b828a", "#959da5", "#b59b62", "#a8a35a", "#7a3f28", "#5c3a26", "#86603a", "#221c18", "#4a3c32"


def twisted(n, y, r, t, c, c2, m, **k):
    """A rope or braided hoop: a ring with slanted cuts round it."""
    return grp(n, [ring("band", y-t/2, y+t/2, r, r-.035, c),
                   grp("lay", [box("cut", [0, y, 0], [.011, t*1.7, .03], c2, rotate=[0, 0, 35])], repeat=rad(m, r), mode="sub")], **k)


def forge_kaji():
    pad = [cyl("earth_l", [-.75, .035, .02], .82, .07, EARTH, round=.3),
           cyl("earth_r", [.55, .035, -.03], .86, .07, EARTH, round=.3),
           box("earth_mid", [-.1, .035, 0], [1.3, .07, 1.62], EARTH, round=.3)]
    stones = [box(f"edge{i}", [x, .07, z], [w, .12, d], c, rotate=[0, a, 0], round=.45) for i, (x, z, w, d, a, c) in enumerate(
        [(-1.5, .38, .24, .18, 55, ST2), (-1.2, .68, .34, .2, 30, ST), (-.72, .83, .26, .18, 8, DKST), (-.2, .82, .36, .2, -4, ST2), (.3, .86, .24, .17, 10, ST),
         (.78, .8, .34, .2, -24, DKST), (1.22, .52, .28, .2, -52, ST2), (1.4, .02, .34, .19, 88, ST), (-1.57, -.08, .3, .18, 85, DKST)][1:8])]
    hz = -.1
    hearth = grp("Hearth", [box("body", [0, .28, hz], [1.14, .46, .72], CLAY, round=.22),
                            box("lip", [0, .46, hz], [1.06, .14, .64], CLAY, round=.45, blend=.05),
                            box("trough", [0, .48, hz], [.86, .34, .38], SOOT, mode="sub", round=.25),
                            box("draw_notch", [.54, .5, hz], [.3, .16, .2], SOOT, mode="sub", round=.2),
                            ball("wear_a", [.3, .55, hz+.34], [.24, .09, .14], CLAY2, mode="sub"),
                            box("crack_a", [-.24, .24, hz+.35], [.009, .3, .12], CLAY2, rotate=[0, 0, 24], mode="seam", blend=.016),
                            box("crack_c", [.34, .34, hz+.35], [.008, .22, .12], CLAY2, rotate=[0, 0, -20], mode="seam", blend=.014)])
    lump = lambda i, x, y, z, d, c, a: box(f"coal{i}", [x, y, z+hz], [d, d*.75, d*.9], c, rotate=[20, a, 18], round=.25)
    fire = [box("charcoal_bed", [0, .36, hz], [.84, .12, .36], COAL),
            box("ember_bed", [-.06, .425, hz], [.52, .03, .27], EMBER, round=.4),
            ball("core", [-.14, .43, hz], [.26, .09, .18], GLOW)]
    fire += [lump(i, *v) for i, v in enumerate(
        [(-.34, .44, .08, .11, COAL, 20), (-.3, .44, -.09, .12, COAL, 65), (-.18, .455, .09, .08, EMBER, 40), (-.05, .46, -.08, .09, COAL, 10),
         (.04, .45, .07, .1, COAL, 75), (-.14, .475, -.01, .065, GLOW, 30), (.15, .445, -.06, .11, COAL, 50), (.24, .44, .08, .09, EMBER, 15),
         (.33, .44, -.03, .12, COAL, 35), (-.02, .48, .02, .06, EMBER, 55)][::2])]
    blanks = [box("blank_a", [.4, .52, hz+.05], [.62, .026, .045], STEEL, rotate=[0, -10, 6]),
              box("blank_a_hot", [.04, .482, hz-.012], [.16, .03, .05], EMBER, rotate=[0, -10, 6]),
              box("blank_b", [.36, .515, hz-.07], [.54, .024, .036], STEEL, rotate=[0, 8, 6]),
              box("blank_b_hot", [.05, .482, hz-.026], [.13, .028, .04], GLOW, rotate=[0, 8, 6])]
    wx = -.64
    wall = grp("Fire_wall", [box("slab", [wx, .6, hz-.08], [.17, 1.06, .82], CLAY, round=.12),
                             cyl("round_top", [wx, .62, hz-.08], .52, .5, CLAY, axis="x", mode="intersect"),
                             box("panel", [wx+.1, .74, hz-.08], [.05, .36, .48], CLAY2, mode="sub"),
                             cyl("tuyere_hole", [wx, .47, hz], .065, .6, SOOT, axis="x", mode="sub")])
    clay_pipe = grp("Clay_pipe", [cyl("barrel", [-.85, .47, hz], .095, .34, CLAY2, axis="x")])
    back = grp("Back_wall", [box("plaster", [-.08, .66, -.62], [.98, 1.16, .12], "#d8c8a8", round=.06),
                             box("panel", [-.08, .62, -.54], [.8, .9, .05], "#c6b18c", mode="sub")])
    timber = [box("wall_post", [-.6, .64, -.62], [.1, 1.2, .16], DKW),
              box("wall_post_r", [.44, .64, -.62], [.1, 1.2, .16], DKW),
              box("wall_cap", [-.08, 1.27, -.62], [1.22, .09, .22], AGW, round=.1),
              box("shelf", [-.08, .97, -.49], [.86, .045, .17], PALE)]
    crocks = [lathe("crock", [-.3, 1.08, -.48], [[.055, -.085], [.085, -.02], [.075, .045], [.04, .065], [.05, .085]], GLAZE)]
    bx = -1.24
    bellows = [box("skids", [bx, .13, hz+.0], [.66, .1, .1], DKW, repeat=lin(1, 1, 2, 0, 0, .4), round=.05),
               box("case", [bx, .41, hz], [.6, .48, .48], AGW, round=.02),
               box("boards", [bx, .41, hz], [.012, .6, .7], DKW, mode="seam", blend=.012, repeat=lin(3, 1, 1, .18)),
               box("lid", [bx, .67, hz], [.66, .06, .54], PALE, round=.08),
               cyl("rod", [bx, .48, hz+.4], .024, .34, PALE, axis="z"),
               cyl("grip", [bx, .48, hz+.58], .035, .28, DKW, axis="x", round=.3),
               box("rod_boss", [bx, .48, hz+.255], [.12, .12, .04], DKW, round=.15)]
    ax, az = .74, .54
    stump = grp("Stump", [lathe("log", [ax, .25, az], [[.34, -.2], [.29, -.1], [.265, .12], [.28, .19]], AGW),
                          box("bark", [ax, .25, az], [.014, .44, .72], DKW, mode="seam", blend=.018, repeat=rad(5, .001))])
    ropes = [twisted("rope", .33, .299, .11, HEMP, DKW, 22, at=[ax, 0, az])]
    anvil = [grp("Anvil", [box("block", [ax, .555, az], [.44, .25, .33], IRON, round=.07),
                           box("face", [ax, .7, az], [.46, .055, .35], STEEL, round=.3),
                           ball("wear", [ax-.03, .765, az+.02], [.3, .09, .22], STEEL2, mode="sub"),
                           box("hardy", [ax+.14, .72, az-.07], [.05, .08, .05], COAL, mode="sub")]),
             grp("spikes", [box("spike", [.245, .02, .19], [.045, .14, .045], STEEL, round=.2, mirror="xz")], at=[ax, .45, az]),
             box("blade", [ax-.04, .736, az+.04], [.6, .022, .055], STEEL2, rotate=[0, 16, 0])]
    sledge = grp("Sledge", [cyl("haft", [0, .32, 0], .026, .64, PALE, round=.3),
                            box("head", [0, .065, 0], [.25, .13, .12], IRON, round=.12),
                            box("eye_band", [0, .065, 0], [.065, .14, .13], STEEL)], at=[ax+.42, .07, az+.03], rotate=[0, 0, 14])
    tx, tz = -.42, .52
    trough = grp("Water_trough", [box("tub", [tx, .24, tz], [.84, .28, .32], AGW, round=.03),
                                  box("end", [tx+.45, .24, tz], [.12, .36, .4], DKW, round=.08),
                                  box("end_l", [tx-.45, .24, tz], [.12, .36, .4], DKW, round=.08),
                                  grp("tenons", [box("tenon", [0, 0, 0], [1.1, .075, .055], PALE)], at=[tx, .24, tz], repeat=lin(1, 1, 2, 0, 0, .18)),
                                  box("hollow", [tx, .34, tz], [.8, .24, .24], DKW, mode="sub")])
    ladle = grp("Ladle", [ring("cup", -.05, .05, .085, .065, PALE),
                          box("handle", [.0, .04, -.2], [.035, .028, .32], AGW, round=.3)], at=[tx+.26, .43, tz+.02], rotate=[0, 55, 0])
    water = [box("water", [tx, .33, tz], [.81, .03, .25], WATER)]
    rx, rz = .93, -.52
    rack = [box("post", [rx, .77, rz], [.09, 1.4, .09], DKW, repeat=lin(2, 1, 1, .9)),
            box("foot", [rx, .12, rz], [.14, .1, .38], AGW, repeat=lin(2, 1, 1, .9), round=.1),
            box("rail_top", [rx, 1.4, rz], [1.14, .1, .08], AGW),
            box("peg", [rx, 1.4, rz+.07], [.04, .04, .1], PALE, repeat=lin(4, 1, 1, .23))]
    def tong(n, x, L_):
        return grp(n, [box("arm", [.035, -L_/2+.02, 0], [.036, L_, .03], STEEL, rotate=[0, 0, 5], mirror="x"),
                       box("jaw_out", [.05, -L_-.045, 0], [.036, .13, .042], STEEL2, rotate=[0, 0, 26], mirror="x"),
                       box("jaw_tip", [.026, -L_-.125, 0], [.036, .09, .042], STEEL2, rotate=[0, 0, -28], mirror="x"),
                       cyl("rivet", [0, -L_*.78, .016], .045, .035, STEEL2, axis="z")], at=[x, 0, 0])
    def hammer(n, x, L_, w):
        return grp(n, [box("haft", [0, -L_/2+.02, 0], [.05, L_, .042], PALE, round=.3),
                       box("head", [.02, -L_, .005], [w, .12, .11], STEEL, round=.12),
                       box("eye_band", [0, -L_, .005], [.07, .13, .12], IRON)], at=[x, 0, 0])
    tools = grp("Hanging_tools", [tong("tongs_a", -.35, .68), hammer("hammer_a", -.12, .55, .24),
                                  tong("tongs_b", .14, .58)], at=[rx, 1.38, rz+.11])
    kx, kz = -1.22, .46
    basket = grp("Charcoal_basket", [lathe("wicker", [0, .14, 0], [[.14, -.14], [.19, -.02], [.21, .14]], BAMBOO),
                                     cyl("bore", [0, .23, 0], .175, .2, DKW, mode="sub"),
                                     box("weave", [0, .1, 0], [.6, .012, .6], DKW, mode="seam", blend=.014, repeat=lin(1, 3, 1, 0, .07))], at=[kx, .05, kz])
    heap = [ball("charcoal", [kx, .28, kz], [.34, .12, .34], COAL)]
    broom = grp("Broom", [cyl("stick", [0, .5, 0], .022, .56, AGW),
                          lathe("straw", [0, .14, 0], [[.12, -.14], [.085, -.02], [.035, .12], [.03, .15]], STRAW),
                          box("straws", [0, .08, 0], [.01, .2, .3], THATCH2, mode="sub", repeat=lin(6, 1, 1, .035)),
                          cyl("tie", [0, .22, 0], .052, .04, DKW)], at=[1.24, .07, .12], rotate=[0, 0, -8])
    about = ("Kajiba workstation on an irregular packed-earth patch edged with set stones: hand-built hearth in the middle, clay fire wall and pipe to the box fuigo, "
             "low plaster back wall with shelf, roped stump and square anvil in front with sledge, quench trough, tool rack at the right. "
             "Cut: trough, draw notch, worn lip, cracks as seams, worn anvil face. Repeats: coals, rope lay, weave, rack pegs.")
    return about, [L("Ground", pad, 1), L("Stone", stones, .92), L("Plaster", [wall, clay_pipe, hearth, back], .95),
                   L("Wood", timber+bellows+[stump]+ropes+[trough, ladle]+rack+[basket, broom], .85),
                   L("Metal", blanks+anvil+[sledge, tools], .45, .8), L("Accent", fire+water+crocks+heap, .6)]


def quern_ishiusu():
    Y = .44                                       # tub floor underside
    stand = [box("leg", [.34, .2, .34], [.14, .4, .14], DKW, mirror="xz", round=.06),
             box("tenon_x", [0, .16, .34], [.9, .075, .06], AGW, mirror="z"),
             box("tenon_z", [.34, .26, 0], [.06, .075, .9], AGW, mirror="x"),
             box("wedge", [.435, .16, .34], [.028, .14, .09], PALE, mirror="xz"),
             box("bearer", [0, Y-.045, .24], [.98, .09, .13], AGW, mirror="z", round=.06)]
    stave = lambda i, a, d: grp(f"low_stave{i}", [box("c", [0, Y+.18, .485], [.2, d, .16], AGW)], rotate=[0, a, 0], mode="sub")
    tub = [grp("Tub", [cyl("wall", [0, Y+.085, 0], .5, .17, PALE, round=.02),
                       cyl("bore", [0, Y+.12, 0], .455, .18, AGW, mode="sub"),
                       box("staves_a", [0, Y+.12, 0], [.008, .3, 1.2], DKW, mode="seam", blend=.009, repeat=rad(7, .001)),
                       box("staves_b", [0, Y+.12, 0], [.008, .3, 1.2], DKW, rotate=[0, 17, 0], mode="seam", blend=.009, repeat=rad(11, .001)),
                       stave(0, 25, .05), stave(1, 110, .03), stave(2, 195, .065), stave(3, 300, .04)]),
           twisted("hoop_low", Y+.04, .512, .032, BAMBOO, DKW, 46), twisted("hoop_high", Y+.12, .512, .032, BAMBOO, DKW, 46)]
    floor = Y+.05
    R2, R = .33, .27
    def chisel(n, r, y, m, c):
        return grp(n, [box("mark", [0, y, 0], [.011, .045, .022], c, rotate=[0, 0, 20], repeat=lin(3, 1, 1, .024))], repeat=rad(m, r), mode="sub")
    lower = grp("Lower_stone", [cyl("drum", [0, floor+.09, 0], R2, .18, ST2, round=.12),
                                box("furrow", [0, floor+.18, 0], [.022, .055, 2*R2+.1], DKST, mode="sub", repeat=rad(10, .001)),
                                chisel("chisel", R2, floor+.07, 13, DKST),
                                ball("chip_a", [.24, floor+.19, .24], [.11, .08, .11], DKST, mode="sub"),
                                ball("chip_b", [-.32, floor+.17, -.05], [.08, .1, .12], DKST, mode="sub")])
    neck = [cyl("spindle", [0, floor+.19, 0], .2, .05, COAL)]
    u = floor+.212
    upper = grp("Upper_stone", [lathe("drum", [0, u+.085, 0], [[R-.02, -.085], [R, -.06], [R, .055], [R-.025, .085]], ST),
                                cyl("dish", [0, u+.18, 0], R-.06, .08, STL, mode="sub"),
                                cyl("feed_hole", [.1, u+.1, -.06], .045, .3, COAL, mode="sub"),
                                cyl("pivot_boss", [-.02, u+.14, .01], .035, .03, ST2),
                                chisel("chisel", R, u+.045, 11, DKST),
                                ball("chip", [-.14, u+.17, .22], [.09, .06, .08], ST2, mode="sub")])
    a = 30
    arm = {"name": "bent_arm", "points": [[0, u+.1, R-.06, .042], [0, u+.11, R+.08, .04], [0, u+.14, R+.14, .036], [0, u+.2, R+.155, .032]],
           "curvature": 1, "spline_behavior": "smooth", "color": AGW, "blend": 0}
    handle = grp("Handle", [box("mortise", [0, u+.1, R+.005], [.12, .1, .07], DKW, round=.1),
                            box("wedge", [0, u+.165, R+.015], [.035, .075, .045], PALE, round=.1, rotate=[8, 0, 0]),
                            arm,
                            cyl("peg", [0, u+.27, R+.155], .03, .18, PALE, round=.15),
                            cyl("peg_cap", [0, u+.37, R+.155], .038, .035, DKW, round=.3),
                            cyl("binding", [0, u+.2, R+.155], .043, .022, HEMP, round=.4, repeat=lin(1, 3, 1, 0, .024))], rotate=[0, a, 0])
    strap = twisted("strap", u+.095, R+.016, .04, HEMP, DKW, 30)
    heap = lambda n, x, z, r, h: lathe(n, [x, floor+h*.45, z], [[r, -h*.45], [r*.55, -h*.1], [r*.2, h*.25], [0, h*.45]], FLOUR)
    flour = [cyl("flour_bed", [0, floor+.008, 0], .454, .022, FLOUR)]
    flour += [heap(f"heap{i}", *v) for i, v in enumerate(
        [(.34, .14, .12, .1), (.22, .34, .09, .07), (-.02, .37, .13, .09), (-.36, .1, .1, .12), (-.3, -.24, .14, .09), (.34, -.2, .11, .08)])]
    grain = [ball("grain", [.1, u+.095, -.06], [.075, .03, .075], STRAW)]
    scoop = grp("Scoop", [box("pan", [0, 0, 0], [.13, .06, .15], PALE, round=.25),
                          box("hollow", [0, .025, .02], [.1, .06, .15], AGW, mode="sub", round=.2),
                          cyl("handle", [0, .008, -.13], .02, .14, AGW, axis="z", round=.3)], at=[.3, floor+.07, .2], rotate=[24, 40, 0])
    brush = grp("Brush", [cyl("grip", [0, 0, -.1], .022, .2, DKW, axis="z", round=.3),
                          box("binding", [0, 0, .02], [.085, .05, .05], AGW, round=.2),
                          box("bristles", [0, -.004, .1], [.11, .038, .13], STRAW, round=.1),
                          box("strands", [0, .02, .13], [.007, .03, .12], THATCH2, mode="sub", repeat=lin(5, 1, 1, .02))],
                at=[-.3, Y+.188, .36], rotate=[0, 40, 0])
    masu = grp("Masu", [box("box", [0, .085, 0], [.21, .17, .21], PALE, round=.04),
                        box("hollow", [0, .15, 0], [.17, .1, .17], AGW, mode="sub"),
                        box("finger_joint", [.105, .085, .105], [.05, .022, .05], DKW, mode="seam", blend=.01, repeat=lin(1, 4, 1, 0, .042))], at=[-.54, 0, .33], rotate=[0, 24, 0])
    beans = [grp("Beans", [ball("bean", [0, 0, 0], [.034, .028, .044], BEAN, repeat=lin(4, 1, 4, .038, 0, .038))], at=[-.54, .112, .33], rotate=[0, 24, 0]),
             box("bean_bed", [-.54, .08, .33], [.16, .05, .16], BEAN, rotate=[0, 24, 0])]
    about = ("Ishiusu. Mass: a wide lower millstone and narrower upper one with a dark grinding gap, in an uneven stave tub on a pegged-tenon stand. "
             "Cut: rim furrows, chisel rows, chipped lips, feed hole, uneven stave tops. Repeats: furrows, chisel marks, braided bamboo hoops, beans. "
             "Added: bent wedged handle with binding, flour heaps, scoop, brush, masu of beans.")
    return about, [L("Stone", [lower, upper]+neck, .92), L("Wood", stand+tub+[handle, strap, scoop, brush, masu], .85), L("Accent", flour+grain+beans, .95)]


def shelf_straw_jars():
    PX, PZ = 1.06, .34
    stones = [box("foot_stone", [PX, .06, PZ], [.3, .12, .3], ST2, round=.25, mirror="xz")]
    frame = [box("post", [PX, 1.175, PZ], [.13, 2.13, .13], DKW, mirror="xz", round=.03),
             box("sill", [0, .2, PZ], [2.34, .08, .07], AGW, mirror="z"),
             box("side_rail", [PX, .2, 0], [.07, .08, .7], AGW, mirror="x"),
             box("shelf_low", [0, .26, 0], [2.14, .06, .72], PALE),
             box("shelf_high", [0, .99, 0], [2.14, .06, .72], PALE),
             box("plank_joints", [0, .63, 0], [2.3, .9, .012], DKW, mode="seam", blend=.012, repeat=lin(1, 1, 3, 0, 0, .2)),
             box("lip", [0, .99, PZ+.02], [2.14, .09, .05], AGW, mirror="z"),
             box("wall_plate", [0, 2.2, PZ], [2.44, .1, .11], AGW, mirror="z"),
             box("tie_beam", [PX, 2.13, 0], [.1, .11, .92], AGW, mirror="x"),
             box("king_post", [PX, 2.37, 0], [.09, .42, .09], DKW, mirror="x"),
             box("ridge_beam", [0, 2.56, 0], [2.5, .09, .1], DKW),
             box("back_slat", [0, 1.02, -PZ-.035], [.13, 1.6, .03], AGW, repeat=lin(8, 1, 1, .255)),
             box("back_brace", [.53, .62, -PZ-.065], [1.26, .07, .035], DKW, rotate=[0, 0, 33], mirror="x"),
             cyl("peg", [PX, .2, PZ+.07], .026, .05, PALE, axis="z", mirror="xz")]
    ang, ey = 29, 2.61
    rafters = grp("Rafters", [box("rafter", [0, -.035, .33], [.07, .07, .68], DKW, repeat=lin(7, 1, 1, .38))], at=[0, ey, 0], rotate=[ang, 0, 0])
    rafters = grp("Rafters_both", [rafters], mirror="z")
    barge = grp("Bargeboards", [grp("b", [box("barge", [1.26, -.01, .35], [.05, .11, .72], AGW)], at=[0, ey, 0], rotate=[ang, 0, 0])], mirror="xz")
    def course(n, z0, z1, y, c, p, q, off):
        zc, ln = (z0+z1)/2, z1-z0
        return grp(n, [box("mat", [0, y, zc], [2.64, .15, ln], c, round=.6),
                       box("deep", [off, y, z1+.01], [.15, .4, .15], c, mode="sub", rotate=[0, 45, 0], repeat=lin(int(2.5/p), 1, 1, p)),
                       box("small", [-off, y, z1+.005], [.065, .4, .065], c, mode="sub", rotate=[0, 45, 0], repeat=lin(int(2.6/q), 1, 1, q))])
    thatch = grp("Thatch", [grp("side", [course("eave", .42, .75, .07, THATCH2, .47, .19, .06), course("middle", .18, .53, .14, THATCH, .39, .23, -.09),
                                         course("top", -.04, .31, .21, "#bda66a", .55, .17, .11)], at=[0, ey, 0], rotate=[ang, 0, 0])], mirror="z")
    ridge = [cyl("ridge_bundle", [0, 2.83, 0], .14, 2.7, THATCH2, axis="x", round=.3),
             grp("ridge_ties", [ring("tie", -.025, .025, .155, .12, DKW, rotate=[0, 0, 90])], at=[0, 2.83, 0], repeat=lin(5, 1, 1, .56)),
             cyl("ridge_pole", [0, 2.98, 0], .045, 2.84, DKW, axis="x", round=.2)]
    PROF = [[.2, -.25], [.255, -.14], [.265, .02], [.235, .17], [.17, .25]]
    def straw_wrap(k=1):
        prof = [[r*k, (y+.25)*k-.25*k] for r, y in PROF]
        return [lathe("straw", [0, .25*k, 0], prof, STRAW),
                box("straws", [0, .25*k, 0], [.008, .6, .7], HEMP, mode="seam", blend=.009, repeat=rad(11, .001)),
                *[grp(f"net{i}", [box("rope", [0, 0, 0], [1.1, .014, .8], THATCH2, repeat=lin(1, 3, 1, 0, .17*k))], at=[0, .25*k, 0], rotate=[0, 0, a], mode="seam", blend=.013)
                  for i, a in enumerate((34, -34))]]
    def head(k):
        return [cyl("lid", [0, .515*k, 0], .15*k, .045, PALE)]
    def seal(k):
        z = .262*k
        return [box("seal", [0, .27*k, z-.015], [.18*k, .2*k, .05], PAPER, round=.05),
                box("stroke", [-.005, .27*k+.01, z+.012], [.042*k, .15*k, .012], INK, rotate=[0, 0, -28], round=.3)]
    full = lambda n, at, k, **q: grp(n, straw_wrap(k)+head(k)+seal(k), at=at, **q)
    low, high = .29, 1.02
    casks = [full("Casks_large", [-.66, (low+high)/2, .02], 1, repeat=lin(1, 2, 1, 0, high-low, 0)),
             full("Cask_small", [.66, high, .03], .8),
             grp("Cask_opened", [grp("half_cover", straw_wrap(1)+[box("torn", [0, .5, 0], [.8, .44, .8], HEMP, mode="sub"),
                                                              grp("ragged", [box("v", [0, 0, 0], [.085, .085, .8], HEMP, rotate=[0, 0, 45])], at=[0, .29, 0], repeat=lin(4, 1, 1, .14), mode="sub")]),
                                 lathe("glazed", [0, .38, 0], [[.19, -.2], [.232, -.08], [.2, .03], [.085, .09], [.07, .15], [.095, .17], [.09, .19]], GLAZE),
                                 cyl("glaze_drip", [0, .42, 0], .15, .02, GLAZE2),
                                 cyl("stopper", [0, .59, 0], .062, .05, PALE, round=.2),
                                 box("loose_flap", [.19, .3, .12], [.035, .22, .16], STRAW, rotate=[0, -32, -34], round=.3)], at=[0, low, .02]),
             grp("Cask_tipped", straw_wrap(.9)+head(.9), at=[.66, low+.24, -.2], rotate=[90, 0, 0])]
    dipper = grp("Dipper", [cyl("peg", [.05, 1.66, 0], .022, .12, PALE, axis="x"),
                            box("handle", [.085, 1.46, 0], [.028, .42, .045], AGW, round=.3),
                            ring("cup", 1.16, 1.27, .095, .075, PALE, at=[.1, 0, 0]),
                            cyl("cup_floor", [.1, 1.17, 0], .08, .015, PALE)], at=[PX+.04, 0, PZ])
    bx, bz = -.72, .555
    bucket = grp("Bucket", [cyl("wall", [0, .16, 0], .19, .32, AGW, round=.03),
                            cyl("bore", [0, .24, 0], .16, .3, DKW, mode="sub"),
                            box("staves", [0, .16, 0], [.008, .34, .5], DKW, mode="seam", blend=.009, repeat=rad(5, .001)),
                            ring("hoop_lo", .045, .08, .2, .17, BAMBOO), ring("hoop_hi", .23, .265, .2, .17, BAMBOO),], at=[bx, 0, bz])
    about = ("Roofed sake rack. Mass: four posts on foot stones, two plank shelves, slatted back, thatched gable raised for headroom. "
             "Cut: ragged thatch eaves in two notch sizes, straw grooves and diamond rope net as seams. Varied casks: two large, one small, one empty place, "
             "one half unwrapped on a glazed jar, one tipped. Added: brush-stroke seals, hanging dipper, bucket.")
    return about, [L("Wood", frame+[rafters, barge, dipper, bucket], .85), L("Straw", casks, .9), L("Thatch", [thatch]+ridge, .95), L("Stone", stones, .92)]


DIRS = {"forge_kaji": "japanese/props/workshop/forge_kaji", "quern_ishiusu": "japanese/props/workshop/quern_ishiusu",
        "shelf_straw_jars": "japanese/props/containers/shelf_straw_jars"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
