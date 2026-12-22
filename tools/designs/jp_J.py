"""Japanese set, batch J (fire-water butt, food stall, signpost).  python tools/designs/jp_J.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST, VOID = "#9a9c94", "#7d8079", "#5f635f", "#2e312f"
TILE, TILE2, IRON, BAMBOO, STRAW = "#6d7787", "#59626f", "#3b3f45", "#a8a35a", "#d9bf7a"
SHINGLE, SHINGLE2 = "#7d6248", "#66503c"
VERM, WHITE, INDIGO, WATER, CLAY, GLAZE, EMBER = "#b8432f", "#e6dfcd", "#34486b", "#4f7f93", "#b06a48", "#5d7f8c", "#e07a30"


def rock(n, at, size, c, rot=(0, 0, 0)):
    w, h, d = size
    return grp(n, [box("block", [0, 0, 0], size, c, round=.12),
                   box("bite_top", [w*.5, h*.5, 0], [h*.6, h*.6, 3], c, mode="sub", rotate=[0, 0, 38]),
                   box("bite_side", [-w*.5, 0, d*.5], [w*.35, 3, w*.35], c, mode="sub", rotate=[0, 52, 0])], at=at, rotate=list(rot))


def shingles(w, d, y, ang, rows, per, t=.04, at=(0, 0, 0)):
    """Curved-looking shingle gable, ridge along x: courses of split shingles, the lower ones flatter; mirrored in z."""
    side, z, yy = [], d, y
    path = []
    for i in range(rows):                       # walk up from the eave, steepening
        a = math.radians(ang*(.6+.8*i/max(1, rows-1)))
        L_ = d/math.cos(math.radians(ang))/rows
        path.append((z, yy, a, L_)); z -= L_*math.cos(a); yy += L_*math.sin(a)
    shift = z
    for i, (z0, y0, a, L_) in enumerate(path):
        p = w/per; m = per-(i % 2)
        cz = z0-shift-math.cos(a)*L_/2; cy = y0+math.sin(a)*L_/2
        side.append(grp(f"course{i}", [box("deck", [0, -t*.6, 0], [w-.05, t, L_*1.12], SHINGLE2),
                                      box("shingle", [0, t*.25, L_*.04], [p-.014, t, L_*1.18], SHINGLE if i % 2 else AGW, repeat=lin(m, 1, 1, p, 0, 0))],
                        at=[0, cy, cz], rotate=[math.degrees(a), 0, 0]))
    top = yy
    kids = [grp("Courses", side, mirror="z"),
            box("ridge_board", [0, top+.03, 0], [w+.06, .09, .2], DKW, round=.1),
            cyl("ridge_pole", [0, top+.1, 0], .055, w+.16, AGW, axis="x", round=.1),
            box("ridge_ties", [0, top+.07, 0], [.06, .13, .24], DKW, round=.1, repeat=lin(3, 1, 1, w*.36))]
    return grp("Shingle_roof", kids, at=at), path, shift, top


def bargeboards(n, x, path, shift, at=(0, 0, 0)):
    kids = []
    for i, (z0, y0, a, L_) in enumerate(path):
        kids.append(box(f"barge{i}", [x, y0+math.sin(a)*L_/2-.07, z0-shift-math.cos(a)*L_/2], [.07, .11, L_*1.12], DKW, rotate=[math.degrees(a), 0, 0]))
    return grp(n, [grp("side", kids, mirror="z")], mirror="x", at=at)


def tank_tensuioke():
    Y0, H = .26, .8; R0, R1 = .70, .78; TOP = Y0+H
    rr = lambda y: R0+(R1-R0)*(y-Y0)/H
    body = grp("Butt", [lathe("body", [0, Y0+H/2, 0], [[R0, -H/2], [(R0+R1)/2+.015, 0], [R1, H/2]], AGW),
                        cyl("bore", [0, TOP, 0], R1-.09, .3, DKW, mode="sub"),
                        box("staves", [0, Y0+H/2, 0], [.012, H+.02, 2.2], DKW, mode="seam", blend=.022, repeat=rad(10, .001)),
                        grp("rim_low", [box("nick", [0, 0, 0], [.27, .09, .16], DKW)], at=[0, TOP, 0], mode="sub", repeat=rad(5, R1-.02))])
    lid = [box("lid", [0, TOP-.015, -.08], [1.55, .09, .62], PALE),
           box("lid_joints", [0, TOP, -.08], [.31, .3, 1], DKW, mode="seam", blend=.018, repeat=lin(5, 1, 1, .31))]
    lid = [grp("Lid", [*lid, cyl("clip", [0, TOP, 0], R1-.02, .5, PALE, mode="intersect")]),
           box("lid_batten", [0, TOP+.035, .15], [1.38, .05, .08], DKW),
           cyl("ladle_cup", [.22, TOP-.01, .48], .11, .12, PALE, round=.15),
           cyl("ladle_bore", [.22, TOP+.06, .48], .085, .1, DKW, mode="sub"),
           {"name": "ladle_stem", "brush": "cylinder", "from": [.14, TOP+.04, .48], "to": [-.5, TOP+.11, .4], "radius": .028, "color": PALE, "round": .4, "blend": 0}]

    def row(n, m, y):                   # one bucket, repeated along the lid
        kids = [lathe("tub", [0, .14, 0], [[.165, -.14], [.19, .14]], PALE),
                cyl("mouth", [0, .28, 0], .155, .14, AGW, mode="sub"),
                box("staves", [0, .14, 0], [.008, .3, .6], AGW, mode="seam", blend=.013, repeat=rad(4, .001)),
                grp("hoops", [ring("hoop", -.018, .018, .198, .16, BAMBOO)], at=[0, .14, 0], repeat=lin(1, 2, 1, 0, .16)),
                box("handle", [0, .29, 0], [.37, .045, .065], AGW, round=.2)]
        return grp(n, [grp("bucket", kids)], at=[0, y, -.08], **({"repeat": lin(m, 1, 1, .41)} if m > 1 else {}))
    B = TOP+.03
    buckets = [row("row3", 3, B), row("row2", 2, B+.3), row("row1", 1, B+.6)]

    roof, path, shift, top = shingles(2.15, .3, 0, 30, 3, 9)
    EY = 2.42
    roof["at"] = [0, EY, -.08]
    barge = bargeboards("Barge", 1.05, path, shift, at=(0, EY, -.08))
    frame = [box("post", [.91, (EY+.2)/2+.05, -.08], [.13, EY+.1, .13], DKW, mirror="x", round=.08),
             box("tie", [0, EY-.06, -.08], [2.08, .1, .1], AGW),
             box("plate", [0, EY+.03, .08], [2.08, .08, .09], DKW),
             box("cross_arm", [.91, EY+.02, -.08], [.1, .09, .4], DKW, mirror="x"),
             box("king_post", [.91, EY+.17, -.08], [.09, .26, .09], DKW, mirror="x"),
             box("ridge_beam", [0, EY+.2, -.08], [2.0, .08, .09], AGW),
             grp("brace", [box("strut", [.75, EY-.225, -.08], [.4, .075, .085], AGW, rotate=[0, 0, 135])], mirror="x")]
    wood = [body, *lid, *buckets, *frame, barge]

    def hoop(n, y):                     # braided bamboo: two grooves and slanted crossings
        h = ring(n, y-.065, y+.065, rr(y)+.045, rr(y)-.03, BAMBOO, round=.3)
        h["children"] += [box("grooves", [0, y, 0], [2.4, .002, 2.4], "#6f6c34", mode="seam", blend=.014, repeat=lin(1, 2, 1, 0, .046)),
                          grp("braid", [box("slant", [0, 0, 0], [.004, .34, 2.4], "#6f6c34", rotate=[0, 0, 35])], at=[0, y, 0], mode="seam", blend=.012, repeat=rad(9, .001))]
        return h
    hoops = [hoop("hoop_low", Y0+.13), hoop("hoop_high", Y0+.71)]
    ry = Y0+.55; R = rr(ry)+.04
    a = math.radians(48); K = [(R+.03)*math.sin(a), ry, (R+.03)*math.cos(a)]
    def tassel(n, x):
        return grp(n, [lathe("straw", [x, -.2, .03], [[.075, -.14], [.06, -.02], [.028, .07], [.035, .11]], STRAW),
                       box("cuts", [x, -.34, .03], [.012, .14, .2], STRAW, mode="sub", repeat=lin(3, 1, 1, .04)),
                       cyl("tie", [x, -.1, .03], .048, .035, "#8d7a48")])
    cord = [grp("Rope", [ball("lobe", [0, 0, 0], [.21, .1, .12], STRAW, rotate=[0, 0, 36])], at=[0, ry, 0], repeat=rad(56, R)),
            grp("Knot", [ball("knot", [0, 0, .02], [.22, .17, .14], STRAW),
                         tassel("tassel_a", -.07), tassel("tassel_b", .08)], at=K, rotate=[0, 48, 0])]
    mr = rr(Y0+.3); my = Y0+.31
    mark = grp("Name_mark", [lathe("skin", [0, Y0+H/2, 0], [[R0+.014, -H/2], [(R0+R1)/2+.029, 0], [R1+.014, H/2]], WHITE),
                             lathe("inner", [0, Y0+H/2, 0], [[R0-.03, -H/2], [R1-.03, H/2]], WHITE, mode="sub"),
                             grp("glyph", [cyl("o", [0, my, mr], .16, .4, WHITE, axis="z"), cyl("i", [0, my, mr], .122, .6, WHITE, axis="z", mode="sub"),
                                           box("stroke", [0, my, mr], [.075, .19, .4], WHITE, cone=.45, rotate=[0, 0, 24])], mode="intersect")])
    water = [cyl("water", [0, TOP-.1, 0], R1-.085, .05, WATER)]
    stone = [grp("Frame", [box("slab", [0, Y0/2, 0], [1.94, Y0, 1.78], ST2, round=.05),
                           box("recess", [0, Y0, 0], [1.6, .1, 1.46], DKST, mode="sub"),
                           box("corner_joints", [0, Y0/2, 0], [1.44, 1, 2.2], DKST, mode="seam", blend=.03),
                           box("side_joints", [0, Y0/2, 0], [2.4, 1, 1.3], DKST, mode="seam", blend=.03)]),
             grp("Spout", [box("lip", [-.45, .16, .99], [.24, .11, .26], ST, round=.1), box("channel", [-.45, .22, 1.01], [.1, .08, .3], VOID, mode="sub")])]
    stone.append(box("floor", [0, Y0-.07, 0], [1.66, .06, 1.52], DKST))
    about = ("Tensuioke. Mass: a tapered stave butt on a square dressed stone frame with a drain spout. Cut: the open mouth, stave joints as seams, bucket mouths, lid boards as seams. "
             "Repeats: stave joints, rope lobes, one bucket design stacked 3-2-1, shingles per course. Lid board across the middle leaves flat water and a ladle in front. "
             "Added: bamboo hoops, straw rope with knot, two posts carrying a little shingled roof.")
    return about, [L("Wood", wood, .8), L("Tile", [roof], .8), L("Stone", stone, .92), L("Accent", cord+hoops+water+[mark], .6)]


def stall_yatai():
    W, D = 2.2, .9                      # counter box
    CY = 1.0                            # counter top
    EY = 2.28
    PX, PZ = 1.08, .43
    body = [box("chassis", [0, .2, 0], [W+.1, .14, D], DKW),
            box("leg", [PX-.02, .09, PZ-.04], [.16, .18, .14], DKW, mirror="xz"),
            box("back_case", [0, .6, -.2], [W-.12, .7, .42], AGW),
            box("drawer_joints", [0, .6, -.36], [.52, .3, .3], DKW, mode="seam", blend=.022, repeat=lin(4, 2, 1, .52, .33)),
            box("end_panel", [PX-.04, .58, .1], [.06, .66, .62], PALE, mirror="x"),
            ]
    lattice = [box("backing", [0, .59, .3], [W-.16, .64, .04], VOID),
               box("slat", [0, .59, .38], [.05, .66, .05], PALE, repeat=lin(17, 1, 1, .122)),
               box("rail", [0, .59, .4], [W-.08, .06, .045], DKW, repeat=lin(1, 3, 1, 0, .29))]
    counter = [box("counter", [0, CY-.04, .07], [W+.26, .09, D+.14], PALE, round=.08),
               box("counter_boards", [0, CY, .2], [W+.5, .2, .3], AGW, mode="seam", blend=.016),
               box("apron", [0, CY-.12, .46], [W+.06, .07, .05], DKW)]
    frame = [box("post", [PX, (EY+.22)/2+.1, PZ], [.1, EY-.12, .1], DKW, mirror="xz", round=.1),
             box("plate", [0, EY+.02, PZ], [2*PX+.36, .09, .1], AGW, mirror="z"),
             box("tie", [PX, EY-.06, 0], [.09, .09, 2*PZ+.3], AGW, mirror="x"),
             box("king", [PX, EY+.19, 0], [.08, .42, .08], DKW, mirror="x"),
             box("ridge_beam", [0, EY+.34, 0], [2*PX+.2, .08, .08], AGW),
             box("noren_rod", [0, EY-.1, PZ+.09], [2*PX+.2, .045, .045], BAMBOO),
             box("rafter", [0, EY+.08, PZ+.05], [.06, .06, .32], PALE, mirror="z", repeat=lin(9, 1, 1, .27)),
             {"name": "lantern_arm", "brush": "cylinder", "from": [-PX, 2.02, PZ], "to": [-PX-.36, 2.02, PZ+.42], "radius": .035, "color": DKW, "round": .2, "blend": 0}]
    stool = grp("Stool", [box("seat", [0, .46, 0], [.62, .09, .3], AGW, round=.1),
                          grp("leg", [box("post", [.23, .22, 0], [.08, .44, .24], DKW)], mirror="x"),
                          box("stretcher", [0, .2, 0], [.46, .06, .06], DKW)], at=[.45, 0, .58])
    stove_box = [box("stove_stand", [.68, CY+.03, .02], [.56, .05, .5], DKW)]
    wheels = grp("Wheels", [grp("rim", [cyl("o", [0, 0, 0], .43, .09, AGW, axis="x", round=.15), cyl("i", [0, 0, 0], .34, .3, AGW, axis="x", mode="sub")]),
                            grp("spokes", [box("spoke", [0, 0, 0], [.05, .72, .055], PALE)], repeat=rad(8, .001, "x")),
                            cyl("hub", [.02, 0, 0], .1, .17, DKW, axis="x", round=.2), cyl("axle_pin", [.13, 0, 0], .04, .08, IRON, axis="x")], at=[PX+.17, .43, -.02], mirror="x")
    drawers = []
    for i, (x, y) in enumerate(((.26, .6),)):
        drawers.append(grp(f"open{i}", [box("tray", [x, y, -.49], [.48, .27, .24], AGW), box("hollow", [x, y+.08, -.46], [.41, .24, .2], DKW, mode="sub"),
                                        box("pull", [x, y, -.625], [.14, .035, .05], IRON)]))
    drawers.append(box("pulls", [0, .6, -.425], [.14, .035, .04], IRON, repeat=lin(2, 1, 1, 1.04)))
    shelf = [box("shelf", [0, 1.52, -.43], [2*PX+.04, .05, .24], AGW)]
    skew = grp("Skewers", [box("stick", [0, 0, 0], [.014, .014, .34], PALE), ball("bite", [0, .008, 0], [.06, .05, .055], "#8c4a28", repeat=lin(1, 1, 3, 0, 0, .065))],
               at=[.13, CY+.135, .24], repeat=lin(4, 1, 1, .085))
    wood = [*body, *lattice, *counter, *frame, stool, *stove_box, wheels, *drawers, *shelf, skew]

    roof, path, shift, top = shingles(2.6, .68, 0, 27, 4, 11)
    roof["at"] = [0, EY+.1, 0]
    barge = bargeboards("Barge", 1.27, path, shift, at=(0, EY+.1, 0))
    wood.append(barge)

    # cloth valance in panels, and the paper lantern
    cloth = [grp("Curtain", [box("panel", [0, EY-.27, PZ+.09], [.5, .34, .05], INDIGO, repeat=lin(4, 1, 1, .54)),
                             cyl("folds", [0, EY-.32, PZ+.125], .026, .3, "#263759", mode="sub", repeat=lin(15, 1, 1, .14)),
                             cyl("hem", [.05, EY-.47, PZ+.09], .1, .2, INDIGO, axis="z", mode="sub", repeat=lin(7, 1, 1, .31))]),
             box("loop", [0, EY-.09, PZ+.09], [.09, .09, .07], INDIGO, repeat=lin(8, 1, 1, .265)),
             grp("Crest", [cyl("o", [0, 0, 0], .075, .03, WHITE, axis="z"), cyl("i", [0, 0, 0], .045, .1, WHITE, axis="z", mode="sub")], at=[0, EY-.24, PZ+.112], repeat=lin(4, 1, 1, .54))]
    LX, LY, LZ = -PX-.36, 1.58, PZ+.42
    prof = [[.13, -.3], [.21, -.18], [.235, 0], [.21, .18], [.13, .3]]
    lantern = [grp("Paper", [lathe("shade", [LX, LY, LZ], prof, "#efe6cf"),
                             box("ribs", [LX, LY, LZ], [.7, .012, .7], "#b3a078", mode="seam", blend=.016, repeat=lin(1, 6, 1, 0, .085))]),
               grp("Mark", [lathe("skin", [LX, LY, LZ], [[q+.007, h] for q, h in prof], VERM), lathe("inner", [LX, LY, LZ], [[q-.03, h] for q, h in prof], VERM, mode="sub"),
                            grp("glyph", [cyl("o", [LX, LY, LZ+.22], .155, .2, VERM, axis="z"), cyl("i", [LX, LY, LZ+.22], .118, .4, VERM, axis="z", mode="sub"),
                                          box("stroke", [LX, LY, LZ+.22], [.07, .19, .2], VERM, cone=.5, rotate=[0, 0, -22])], mode="intersect")])]
    metal = [cyl("cap_top", [LX, LY+.32, LZ], .15, .08, IRON, round=.15), cyl("cap_bot", [LX, LY-.32, LZ], .15, .08, IRON, round=.15),
             cyl("hang", [LX, LY+.39, LZ], .015, .14, IRON),
             grp("Stove", [cyl("drum", [0, .17, 0], .2, .26, IRON, round=.1), cyl("bore", [0, .3, 0], .15, .1, IRON, mode="sub"),
                           box("mouth", [0, .13, .2], [.14, .1, .16], VOID, mode="sub"), box("ember", [0, .11, .13], [.12, .04, .05], EMBER)], at=[.68, CY, .02]),
             grp("Kettle", [lathe("pot", [0, .12, 0], [[.1, -.12], [.19, -.04], [.18, .05], [.09, .11]], "#55595f"),
                            cyl("lid", [0, .24, 0], .1, .04, IRON, round=.2), ball("knob", [0, .28, 0], .07, IRON),
                            {"name": "spout", "brush": "cylinder", "from": [.1, .1, .08], "to": [.2, .21, .2], "radius": .028, "color": IRON, "round": .3, "blend": 0}], at=[.68, CY+.3, .02]),
             ]

    def bowl(n, x, z, c):
        return grp(n, [lathe("cup", [0, .055, 0], [[.055, -.055], [.065, -.03], [.12, .055]], c), cyl("in", [0, .11, 0], .095, .07, WHITE, mode="sub")], at=[x, CY, z])
    ceramic = [grp("Bowls", [bowl("bowl", 0, 0, GLAZE)], at=[-.42, 0, .28], repeat=lin(3, 1, 1, .32)),
               grp("Bowl_stack", [lathe("cup", [0, .035, 0], [[.06, -.035], [.12, .035]], CLAY)], at=[-.68, CY, -.18], repeat=lin(1, 3, 1, 0, .075)),
               lathe("jar", [-.36, CY+.16, -.16], [[.1, -.16], [.17, -.02], [.14, .08], [.07, .12], [.09, .16]], CLAY),
               lathe("bottle", [.06, CY+.15, -.2], [[.07, -.15], [.09, 0], [.035, .08], [.04, .15]], WHITE),
               grp("Shelf_jars", [lathe("jar", [0, .11, 0], [[.08, -.11], [.12, -.01], [.09, .07], [.05, .09], [.065, .11]], GLAZE)], at=[0, 1.54, -.43], repeat=lin(4, 1, 1, .46)),
               lathe("chopstick_cup", [.4, CY+.08, -.2], [[.055, -.08], [.07, .08]], GLAZE)]
    wood += [box("chopsticks", [.4, CY+.2, -.2], [.012, .2, .012], PALE, repeat=lin(3, 1, 2, .028, 0, .035)),
             grp("Steamer", [cyl("baskets", [0, .14, 0], .17, .28, "#c8a86a"), box("tiers", [0, .14, 0], [.5, .002, .5], DKW, mode="seam", blend=.022, repeat=lin(1, 2, 1, 0, .094)),
                             cyl("lid", [0, .3, 0], .185, .05, PALE, round=.3), box("knob", [0, .34, 0], [.11, .04, .035], DKW)], at=[-.95, CY, .08])]
    metal.append(grp("Grill", [box("tray", [.13, CY+.06, .24], [.4, .13, .24], IRON), box("bed", [.13, CY+.13, .24], [.35, .08, .19], VOID, mode="sub"),
                               box("coals", [.13, CY+.09, .24], [.34, .02, .1], EMBER)]))
    about = ("Edo yatai. Mass: a low counter case on a chassis, four posts, a shingled curved gable roof. Cut: drawer joints and counter board as seams, bowl mouths, stove mouth, crest rings. "
             "Repeats: front lattice slats and rails, rafters, shingles, valance panels, lantern ribs. "
             "Two spoked wheels, half-open back drawers, jar shelf, grill with skewers, steaming baskets. Added: stool in front, charcoal stove with kettle, bowls and jars, a large paper lantern on an arm at the -x end.")
    return about, [L("Wood", wood, .8), L("Tile", [roof], .8), L("Accent", cloth+lantern, .9), L("Metal", metal, .4, 1), L("Ceramic", ceramic, .25)]


def signpost_wood():
    PT = 2.66
    INK = "#1e1a18"
    def glyph(n, s, z, kind):
        """An abstract brush character: tapered horizontal strokes, one vertical, two diagonal ticks."""
        flat = lambda nm, x, y, l, w: box(nm, [x*s, y*s, z], [w*s, l*s, .045], INK, cone=.55, rotate=[0, 0, -86], mode="add")
        kids = ([flat("top", -.04, .3, .46, .12), flat("mid", .02, .04, .98, .15)] if kind else
                [flat("top", .02, .36, .72, .13), flat("low", -.02, -.36, .95, .15), flat("mid", .06, -.08, .62, .11)])
        kids += [box("down", [(.04 if kind else -.08)*s, 0, z], [.13*s, .8*s, .045], INK, cone=.5, rotate=[0, 0, 180], mode="add"),
                 box("tick_l", [-.27*s, -.3*s if kind else -.14*s, z], [.12*s, .3*s, .045], INK, cone=.7, rotate=[0, 0, 140], mode="add"),
                 box("tick_r", [.27*s, -.3*s if kind else .17*s, z], [.12*s, .3*s, .045], INK, cone=.7, rotate=[0, 0, -140], mode="add")]
        return grp(n, kids)

    def board(n, y, yaw, x0, x1, c):
        g = glyph("char", .2, .05, n % 2); g["at"] = [(x1+.1)/2+.03, 0, 0]; g["repeat"] = lin(3, 1, 1, (x1-.3)/2.6)
        return grp(f"board{n}", [box("plank", [(x0+x1)/2, 0, 0], [x1-x0, .27, .09], c),
                                 box("point", [x1, .135, 0], [.19, .19, .3], c, mode="sub", rotate=[0, 0, 45]),
                                 box("point_lo", [x1, -.135, 0], [.19, .19, .3], c, mode="sub", rotate=[0, 0, 45]),
                                 grp("writing", [g], mode="sub", mirror="z"),
                                 box("peg", [x0+.08, 0, 0], [.055, .055, .2], DKW, round=.15),
                                 box("split", [x0, .03, 0], [.16, .012, .2], DKW, mode="sub")], at=[0, y, 0], rotate=[0, yaw, 0])
    col = [grp(f"column{k}", [glyph("char", .25, .17, k)], at=[0, 1.33-.27*k, 0], repeat=lin(1, 2, 1, 0, .54)) for k in (0, 1)]
    post = grp("Post", [box("shaft", [0, PT/2, 0], [.34, PT, .34], AGW, round=.04),
                        box("chamfer", [.215, PT/2+.3, .215], [.1, PT-.7, .1], AGW, mode="sub", rotate=[0, 45, 0], mirror="xz"),
                        box("end_split", [.02, PT, 0], [.022, .24, .4], VOID, mode="sub", rotate=[0, 12, 6]),
                        box("side_split", [-.17, 1.0, .03], [.05, .62, .012], DKW, mode="sub", rotate=[4, 0, 0]),
                        grp("writing", col, mode="sub")])
    wood = [post,
            board(0, 2.17, 0, -.3, 1.12, PALE), board(1, 1.86, 180, -.3, 1.0, "#a67c52"), board(2, 1.55, -30, -.24, .98, PALE)]
    # two thick shingle courses; the post stands through them and shows its end grain
    cap = []
    for i, (w, y) in enumerate(((.98, PT-.25), (.68, PT-.14))):
        cap.append(grp(f"course{i}", [box("slab", [0, 0, 0], [w, .14, w], SHINGLE if i % 2 == 0 else AGW, cone=.3),
                                     box("split_x", [0, 0, 0], [w/5, .3, w+.2], SHINGLE2, mode="seam", blend=.022, repeat=lin(3+i, 1, 1, w/(4.4+i))),
                                     box("split_z", [0, 0, 0], [w+.2, .3, w/5], SHINGLE2, mode="seam", blend=.022, repeat=lin(1, 1, 3+i, 0, 0, w/(4.4+i)))], at=[0, y, 0]))
    wood.append(grp("Cap", cap))
    stone = [rock("big", [-.27, .2, .06], [.42, .42, .46], ST, rot=(0, 18, 14)),
             grp("tall", [box("block", [0, 0, 0], [.26, .5, .24], ST2, cone=.35, round=.2), box("top_cut", [0, .3, 0], [.5, .2, .5], ST2, mode="sub", rotate=[0, 0, 24])], at=[.26, .23, -.1], rotate=[0, -28, -9]),
             S("sphere", "cobble", [.03, .09, -.27], [.46, .24, .3], DKST),
             box("flat_step", [.06, .055, .46], [.66, .11, .4], ST, round=.2),
             cyl("earth", [0, .03, 0], .34, .06, DKST, round=.3),
             grp("Offering_jar", [lathe("jar", [0, .11, 0], [[.055, -.11], [.1, -.02], [.08, .05], [.04, .08], [.055, .11]], "#b06a48"), cyl("mouth", [0, .22, 0], .035, .08, VOID, mode="sub")], at=[.19, .11, .47])]
    grass = [grp("Grass", [{"name": "blade", "brush": "cylinder", "from": [0, 0, 0], "to": [.11, .3, 0], "radius": .016, "color": "#6f8a45", "round": .5, "blend": 0},
                           {"name": "blade2", "brush": "cylinder", "from": [0, 0, 0], "to": [-.07, .36, .03], "radius": .016, "color": "#8aa055", "round": .5, "blend": 0},
                           {"name": "blade3", "brush": "cylinder", "from": [0, 0, 0], "to": [-.13, .24, -.02], "radius": .015, "color": "#6f8a45", "round": .5, "blend": 0},
                           cyl("tie", [0, .07, 0], .045, .045, STRAW)], at=[-.3, .02, .42])]
    metal = [box("band", [0, .5, 0], [.38, .08, .38], IRON, round=.08),
             cyl("band_nail", [0, .5, .195], .028, .03, IRON, axis="z", repeat=lin(2, 1, 1, .18)),
             grp("Cramp", [box("bar", [0, 0, 0], [.07, .3, .03], IRON, round=.2), box("claw", [0, 0, -.01], [.14, .05, .04], IRON, repeat=lin(1, 2, 1, 0, .26))], at=[.175, .98, .0], rotate=[0, 90, 0])]
    about = ("Roadside guide post. Mass: a squared post carrying the writing, three pointing boards (left, right, one swung 30 degrees to the front). "
             "Cut: abstract brush characters as ink-filled shallow cuts, pointed ends, stopped chamfers, end-grain and side splits. "
             "Cap: two thick shingle courses, the post head standing through. Foot: three different stones, a flat step, offering jar, tied grass. Iron band and mending cramp.")
    return about, [L("Wood", wood, .8), L("Stone", stone, .93), L("Accent", grass, .9), L("Metal", metal, .4, 1)]


TABLE = {f.__name__: f for f in (tank_tensuioke, stall_yatai, signpost_wood)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/village"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
