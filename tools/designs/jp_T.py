"""Japanese set, batch T (yakuimon gate, hongawara eave, karahafu gable, gassho thatch slope).  python tools/designs/jp_T.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from sdfkit import _arc

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, IRON, GOLD = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45", "#c39a3c"
TILE, TILE2, ST, ST2 = "#6d7787", "#59626f", "#9a9c94", "#7d8079"


def gate_yakuimon():
    PX, FZ, RZ, Z0, D, H, EAVE, W = 1.65, .30, -.95, -.20, 1.30, .68, 3.24, 4.8
    zc, yc, R = _arc(D, H, .06*math.hypot(D, H))
    top = lambda dist: EAVE + yc - math.sqrt(R*R-(dist-zc)**2)
    def arc(n, d0, d1, w, c):
        return grp(n, [cyl("o", [0, yc, zc], R+d1, w, c, axis="x"), cyl("i", [0, yc, zc], R+d0, w+1, c, axis="x", mode="sub"),
                       box("clip", [0, H/2, D/2], [w+1, H+.8, D], c, mode="intersect")])
    stone = [box("main_base", [PX, .12, FZ], [.62, .24, .58], ST, cone=.16, round=.06, mirror="x"),
             box("rear_base", [PX, .10, RZ], [.44, .20, .44], ST2, cone=.16, round=.06, mirror="x"),
             grp("Threshold", [box("sill", [0, .07, FZ], [2.9, .14, .52], ST2, round=.06), box("joints", [0, .07, FZ], [.97, .5, .9], DKW, mode="seam", blend=.025)])]
    posts = grp("Posts", [box("main", [PX, 1.45, FZ], [.36, 2.46, .32], DKW, round=.04),
                          box("rear", [PX, 1.59, RZ], [.22, 2.84, .22], AGW, round=.05),
                          box("tie_low", [PX, 1.02, -.31], [.09, .16, 1.62], PALE, round=.05),
                          box("tie_high", [PX, 2.36, -.31], [.09, .16, 1.62], PALE, round=.05),
                          box("arm", [PX, 3.075, Z0], [.20, .15, 2.02], PALE, round=.04),
                          box("king", [PX, (3.15+top(0)-.3)/2, Z0], [.18, top(0)-.3-3.15+.06, .18], AGW)], mirror="x")
    lintel = grp("Lintel", [box("beam", [0, 2.83, FZ], [4.36, .36, .38], AGW, round=.04),
                            box("end_cut", [2.2, 2.62, FZ], [.34, .28, .8], AGW, mode="sub", rotate=[0, 0, 38], mirror="x"),
                            box("groove", [0, 2.76, FZ], [3.9, .03, .46], DKW, mode="seam", blend=.022)])
    purlins = [cyl(f"purlin{i}", [0, top(abs(z-Z0))-.24, z], .09, W-.16, DKW, axis="x", round=.1) for i, z in enumerate((.72, -1.12, Z0, FZ))]
    y3 = top(FZ-Z0)-.24
    frog = grp("Frog_strut", [cyl("leg", [.14, 3.0, FZ], .27, .12, DKW, axis="z"), cyl("under", [.20, 2.96, FZ], .19, .4, DKW, axis="z", mode="sub"),
                              box("half", [.3, 3.24, FZ], [.6, .48, .4], DKW, mode="intersect")], mirror="x")
    block = box("block", [0, (3.0+y3)/2+.03, FZ], [.20, y3-3.0, .18], AGW, round=.05)
    under = grp("Roof_frame", [grp("Rafters", [grp("rafter", [arc("a", .05, .17, .09, PALE)], repeat=lin(13, 1, 1, .37))], mirror="z"),
                               grp("Barge", [grp("board", [arc("a", -.01, .21, .10, PALE), arc("g", .08, .11, .2, DKW) | {"mode": "seam", "blend": .02}], at=[W/2-.05, 0, 0])], mirror="x"),
                               grp("Eave_board", [box("board", [0, -.07, D-.05], [W-.02, .09, .09], DKW)], mirror="z")], at=[0, EAVE, Z0])
    gegyo = grp("Gegyo", [cyl("drop", [0, -.43, 0], .19, .08, PALE, axis="x"), cyl("wing", [0, -.31, .16], .12, .075, PALE, axis="x", mirror="z"), box("neck", [0, -.24, 0], [.08, .3, .2], PALE),
                          cyl("eye", [0, -.31, .16], .045, .3, DKW, axis="x", mode="sub", mirror="z"), cyl("heart", [0, -.45, 0], .055, .3, DKW, axis="x", mode="sub"),
                          box("notch", [0, -.64, 0], [.3, .11, .11], DKW, mode="sub", rotate=[45, 0, 0])],
                at=[W/2+.02, EAVE+H-.04, Z0], mirror="x")
    struts = grp("Gable_struts", [grp("pair", [box("sasu", [PX, 3.34, .34], [.13, .10, .66], PALE, rotate=[31, 0, 0], round=.05)], mirror="z")], at=[0, 0, Z0])
    def leaf(s, ang):  # hinge at x = s*1.47; the slab reaches back to the middle
        x = -s*.73
        return grp("Leaf_r" if s > 0 else "Leaf_l", [box("slab", [x, 1.40, 0], [1.45, 2.52, .12], "#7a5238", round=.02),
                   box("planks", [x, 1.40, 0], [.02, 3, .5], DKW, mode="seam", blend=.022, repeat=lin(5, 1, 1, .29)),
                   grp("ledges", [box("ledge", [x, 0, -.09], [1.36, .13, .08], AGW, round=.08)], at=[0, 1.40, 0], repeat=lin(1, 3, 1, 0, .90, 0))],
                   at=[s*1.47, 0, FZ], rotate=[0, ang, 0])
    wood = [posts, lintel, *purlins, frog, block, under, gegyo, struts, leaf(1, -30), leaf(-1, 0)]
    def straps(s, ang):
        x = lambda d: -s*d
        head = [cyl("head", [x(1.22), 0, .005], .085, .165, IRON, axis="z"), cyl("lobe", [x(1.16), 0, .005], .06, .165, IRON, axis="z", repeat=lin(1, 2, 1, 0, .13))]
        return grp("Straps_r" if s > 0 else "Straps_l", [
            grp("row", [box("band", [x(.61), 0, 0], [1.18, .12, .16], IRON, round=.1), *head, ball("stud", [x(.57), 0, .085], .10, GOLD, repeat=lin(4, 1, 1, .26))], at=[0, 1.40, 0], repeat=lin(1, 3, 1, 0, .90, 0)),
            grp("ring", [cyl("o", [0, 0, 0], .085, .035, GOLD, axis="z", round=.3), cyl("i", [0, 0, 0], .055, .2, GOLD, axis="z", mode="sub")], at=[x(1.30), 1.12, .09])],
            at=[s*1.47, 0, FZ], rotate=[0, ang, 0])
    bands = grp("Bands", [straps(1, -30), straps(-1, 0)])
    shoes = grp("Shoes", [box("shoe", [PX, .34, FZ], [.39, .22, .35], IRON, round=.04),
                          cyl("cloud_front", [PX, .45, FZ], .065, .35, IRON, axis="z", repeat=lin(3, 1, 1, .13)),
                          cyl("boss", [PX, 2.83, FZ+.19], .085, .06, GOLD, axis="z", round=.4),
                          box("end_cap", [2.165, 2.89, FZ], [.05, .27, .41], IRON, round=.05)], mirror="x")
    roof = gable_roof("Roof", W, D, H, TILE, TILE2, at=(0, EAVE, Z0), pitch=.27, ridge=.18)
    roof["children"] = roof["children"][:1]  # keep the slopes, build the ridge here
    roof["children"] += [box("course_a", [0, H+.04, 0], [W, .14, .32], TILE2, round=.05), box("course_b", [0, H+.155, 0], [W+.02, .10, .26], TILE, round=.1),
                         cyl("ridge_roll", [0, H+.25, 0], .07, W+.04, TILE, axis="x", round=.1),
                         grp("Onigawara", [box("plate", [W/2+.05, H+.17, 0], [.12, .34, .36], TILE2, round=.05), cyl("crown", [W/2+.05, H+.33, 0], .15, .12, TILE2, axis="x"),
                             grp("half", [box("horn", [W/2+.07, H+.50, .12], [.07, .19, .065], "#8791a2", rotate=[32, 0, 0], cone=.6),
                                          box("fin", [W/2+.05, H+.05, .21], [.10, .12, .14], TILE, rotate=[-25, 0, 0], round=.2),
                                          ball("eye", [W/2+.12, H+.23, .07], .08, "#8791a2")], mirror="z"),
                             box("mouth", [W/2+.11, H+.09, 0], [.08, .06, .2], "#23272e", mode="sub", round=.2)], mirror="x")]
    about = ("Yakuimon: two heavy main posts carry the lintel, two thinner rear posts tie to them with two nuki and top arms; the ridge sits behind the main posts, over the whole depth. "
             "Mass: posts, lintel, tiled gable. Cut: plank seams, strut hollows, pendant piercings, cloud-cut strap ends, lintel end slants. Repeats: rafters, studs, straps. "
             "Symmetry: x, except the right leaf, which stands a third open.")
    return about, [L("Wood", wood, .8), L("Tile", [roof], .7), L("Metal", [bands, shoes], .5, .6), L("Stone", stone, .95)]


def roof_hongawara():
    RUN, ANG, P = 3.0, 30, .375
    T = math.tan(math.radians(ANG)); LN = RUN/math.cos(math.radians(ANG)); Y0 = .42
    def sl(n, kids, **k):  # local z: 0 at the ridge end, LN at the eave; y normal to the slope; the tile bed top is y=0
        return grp(n, [grp("tilted", kids, rotate=[ANG, 0, 0])], at=[0, Y0+RUN*T, -RUN/2], **k)
    def xclip(c): return box("width", [0, 0, LN/2], [3.0, 3, LN+1.4], c, mode="intersect")
    pans = grp("Pans", [box("bed", [0, -.05, LN/2], [3.0, .10, LN], TILE2),
                        grp("troughs", [cyl("t", [0, .19, LN/2], .235, LN+1, TILE2, axis="z")], mode="sub", repeat=lin(9, 1, 1, P)),
                        box("courses", [0, 0, LN/2], [4, .4, .17], "#3f4650", mode="seam", blend=.024, repeat=lin(1, 1, 10, 0, 0, .34))])
    covers = grp("Covers", [grp("row", [cyl("roll", [0, .035, LN/2], .082, LN, TILE, axis="z"),
                                        grp("laps", [cyl("lap", [0, 0, 0], .095, .055, "#7a8494", axis="z", round=.15)], at=[0, .035, LN/2-.02], repeat=lin(1, 1, 9, 0, 0, .38))],
                             repeat=lin(8, 1, 1, P)),
                            box("over_bed", [0, .2, LN/2], [3.2, .46, LN], TILE, mode="intersect")])
    covers["children"] += [
        box("gap", [-P*1.5, .12, LN-1.17], [.2, .14, .09], "#23272e", mode="sub"),
        cyl("slipped", [-P*1.5+.012, .06, LN-1.02], .088, .34, "#8791a2", axis="z"),
        cyl("light_a", [P*.5, .037, LN-1.71], .0855, .33, "#8791a2", axis="z"), cyl("dark_a", [P*2.5, .037, LN-.95], .0855, .33, "#4b5362", axis="z"),
        cyl("light_b", [-P*2.5, .037, LN-2.47], .0855, .33, "#7f8898", axis="z"), cyl("dark_b", [-P*.5, .037, LN-2.09], .0855, .33, "#4b5362", axis="z")]
    PALE_T, DARK_T = "#9aa3b3", "#3f4650"
    caps = grp("End_caps", [grp("cap", [cyl("disc", [0, .035, 0], .13, .08, TILE, axis="z", round=.1),
                                        cyl("face", [0, .035, .05], .108, .04, DARK_T, axis="z", mode="sub"),
                                        cyl("dots", [0, .035, .028], .013, .03, PALE_T, axis="z", repeat=rad(10, .087, "z")),
                                        grp("commas", [cyl("head", [0, 0, 0], .027, .03, PALE_T, axis="z"), box("tail", [-.022, .018, 0], [.045, .015, .03], PALE_T, rotate=[0, 0, -20])],
                                            at=[0, .035, .028], repeat=rad(3, .033, "z"))], at=[0, 0, LN+.02], repeat=lin(8, 1, 1, P))])
    def cres(n, z, depth, ro, yo, ri, yi, col):
        return grp(n, [cyl("o", [0, yo, z], ro, depth, col, axis="z"), cyl("i", [0, yi, z], ri, depth+.3, col, axis="z", mode="sub"),
                       box("w", [0, -.07, z], [.30, .34, depth+.2], col, mode="intersect")])
    drips = grp("Eave_tiles", [grp("drip", [cres("plate", 0, .07, .20, .03, .215, .165, TILE), cres("lip", .045, .035, .20, .03, .19, .055, PALE_T)],
                                  at=[0, 0, LN+.02], repeat=lin(9, 1, 1, P)), xclip(TILE2)])
    soffit = grp("Boarding", [box("boards", [0, -.125, (LN-.07)/2], [3.0, .06, LN-.07], AGW),
                              box("seams", [0, -.125, LN/2], [.012, .2, LN+1], DKW, mode="seam", blend=.018, repeat=lin(8, 1, 1, P))])
    rafters = grp("Rafters", [grp("flying", [box("r", [0, -.205, LN-.62], [.10, .11, 1.12], PALE, round=.03), box("tip", [0, -.21, LN-.045], [.105, .12, .03], "#e6dfcd")], repeat=lin(8, 1, 1, P)),
                              box("base", [0, -.325, (LN-.5)/2], [.115, .13, LN-.5], DKW, round=.03, repeat=lin(8, 1, 1, P)),
                              box("base_tip", [0, -.325, LN-.495], [.12, .135, .03], "#e6dfcd", repeat=lin(8, 1, 1, P)),
                              box("kioi", [0, -.235, LN-.55], [3.0, .10, .12], AGW, round=.04),
                              box("kayaoi", [0, -.11, LN-.11], [3.0, .10, .13], DKW, round=.03),
                              grp("purlins", [box("purlin", [0, 0, 0], [3.0, .17, .17], AGW, round=.05)], at=[0, -.47, 1.25], repeat=lin(1, 1, 2, 0, 0, 1.45))])
    about = ("Hongawara eave module, 3 m wide, 3 m run at 30 degrees, cut through the middle of a pan so copies tile in x. Mass: tile bed on boarding. Cut: concave pan troughs (one repeat), pan course seams. "
             "Repeats: cover rolls with laps, end caps with dot ring and three commas, curved drip tiles, two tiers of pale-capped square rafters. A few odd-toned tiles and one slipped.")
    return about, [L("Tile", [sl("Tiles", [pans, covers, caps, drips])], .7), L("Wood", [sl("Timber", [soffit, rafters])], .8)]


def roof_karahafu():
    # top line of the bargeboard: convex arc r1 about c1, tangent to a concave arc r2 about c2 near each end
    r1, c1y, sx = 1.10, .05, 1.2
    low = .60
    k = low-c1y; r2 = (r1*r1-sx*sx-k*k)/(2*(k-r1))
    c2 = (sx, low+r2); dx, dy = sx, c2[1]-c1y; m = math.hypot(dx, dy); nx, ny = dy/m, -dx/m; a = -math.degrees(math.atan2(dx, dy)); B = 3.0
    def band(n, d0, d1, z, depth, c, groove=None, **kw):
        line = lambda cx, cy, r: [cyl("groove", [cx, cy, z], r, depth+.1, DKW, axis="z", mode="seam", blend=.022)] if groove else []
        half = lambda s: box("half", [s*nx*B, c1y+s*ny*B, z], [2*B, 2*B, depth+1], c, rotate=[0, 0, a], mode="intersect")
        return grp(n, [grp("hump", [cyl("o", [0, c1y, z], r1-d0, depth, c, axis="z"), cyl("i", [0, c1y, z], r1-d1, depth+1, c, axis="z", mode="sub"), half(-1),
                                    box("up", [1, c1y+1.5, z], [2.0, 2.4, depth+1], c, mode="intersect"), *line(0, c1y, r1-(groove or 0))]),
                       grp("sweep", [cyl("o", [c2[0], c2[1], z], r2+d1, depth, c, axis="z"), cyl("i", [c2[0], c2[1], z], r2+d0, depth+1, c, axis="z", mode="sub"), half(1),
                                     box("end", [.75, c2[1]-.5, z], [1.5, 1.3, depth+1], c, mode="intersect"), *line(c2[0], c2[1], r2+(groove or 0))])], mirror="x", **kw)
    barge = [band("Bargeboard", .04, .29, .34, .09, AGW), band("Bevel_face", .085, .245, .39, .04, PALE, groove=.165),
             band("Deck", .02, .20, -.03, .68, DKW)]
    TY = "#6e4a31"
    tymp = grp("Tympanum", [grp("mid", [cyl("d", [0, c1y, .10], r1-.2, .08, TY, axis="z"), box("c", [0, .65, .10], [1.8, .86, .5], TY, mode="intersect")]),
                            grp("side", [box("b", [1.08, .50, .10], [.60, .56, .08], TY), cyl("cut", [c2[0], c2[1], .10], r2+.2, .5, TY, axis="z", mode="sub")], mirror="x"),
                            box("boards", [0, .6, .10], [.012, 2, .3], DKW, mode="seam", blend=.018, repeat=lin(9, 1, 1, .27))])
    lintel = grp("Lintel", [box("beam", [0, .12, .08], [2.96, .24, .42], AGW, round=.04),
                            cyl("belly", [0, -2.85, .08], 2.92, .8, AGW, axis="z", mode="sub"),
                            box("line", [0, .17, .08], [2.5, .022, .5], DKW, mode="seam", blend=.022),
                            box("cap_block", [1.32, .285, .12], [.22, .11, .48], DKW, round=.05, mirror="x"),
                            box("cap_top", [1.32, .37, .12], [.28, .08, .52], AGW, round=.05, mirror="x")])
    LT, LT2 = "#d0a873", "#b58a5c"
    frog = grp("Frog_strut", [cyl("leg", [.13, .15, .20], .34, .12, LT, axis="z"), cyl("under", [.21, .12, .20], .23, .5, DKW, axis="z", mode="sub"),
                              cyl("curl", [.33, .34, .20], .035, .5, DKW, axis="z", mode="sub"),
                              box("half", [.4, .42, .20], [.8, .36, .4], LT, mode="intersect"), box("top", [.07, .50, .20], [.22, .07, .17], LT2)], mirror="x")
    top = c1y+r1
    gegyo = grp("Gegyo", [cyl("bulb", [0, .73, 0], .135, .09, LT, axis="z"), cyl("wing", [.155, .81, 0], .11, .08, LT, axis="z", mirror="x"), box("neck", [0, .90, 0], [.17, .22, .09], LT),
                          box("tip", [0, .62, 0], [.11, .11, .088], LT, rotate=[0, 0, 45]),
                          cyl("eye", [.165, .815, 0], .048, .4, DKW, axis="z", mode="sub", mirror="x"),
                          box("slit", [.065, .715, 0], [.022, .11, .4], DKW, mode="sub", rotate=[0, 0, 35], mirror="x"),
                          box("vein", [0, .70, .045], [.018, .2, .03], DKW, mode="sub")], at=[0, 0, .455])
    zb = .05  # back face of the tympanum is at .06
    back = [box("frame_post", [.66, .50, zb], [.09, .52, .05], LT2, mirror="x"), box("batten", [0, .55, zb-.01], [2.0, .09, .06], LT2)]
    wood = barge+[tymp, lintel, frog, gegyo, *back]
    rolls = grp("Rolls", [band("roll", -.085, -.02, 0, .08, TILE)], repeat=lin(1, 1, 5, 0, 0, .17))
    def joints(n, cx, cy, r, count): return box(n, [cx, cy, 0], [.016, .13, 1.2], "#3f4650", mode="sub", repeat=rad(count, r, "z"))
    tiles = grp("Tiles", [band("bed", -.035, .025, 0, .84, TILE2), rolls,
                          joints("joints", 0, c1y, r1+.085, 30)])
    ridge = grp("Ridge", [box("base", [0, top+.07, 0], [.17, .11, .86], TILE2, round=.1), cyl("cap", [0, top+.14, 0], .07, .88, TILE, axis="z", round=.1),
                          cyl("face", [0, top+.09, .44], .14, .05, TILE, axis="z", round=.1), cyl("sink", [0, top+.09, .475], .11, .04, "#3f4650", axis="z", mode="sub"),
             grp("commas", [cyl("head", [0, 0, 0], .028, .04, "#aab2c0", axis="z"), box("tail", [-.025, .02, 0], [.05, .017, .04], "#aab2c0", rotate=[0, 0, -20])], at=[0, top+.09, .46], repeat=rad(3, .042, "z"))])
    ex = 1.41; er = r2+.165; ey = c2[1]-math.sqrt(er*er-(ex-c2[0])**2); slant = math.degrees(math.asin((ex-c2[0])/er))
    metal = [grp("End_plate", [box("plate", [0, 0, 0], [.17, .27, .03], GOLD, round=.04), cyl("cloud_cut", [-.095, 0, 0], .055, .2, "#8a6d26", axis="z", mode="sub"),
                               cyl("nail", [.015, 0, .02], .035, .03, "#e0bc62", axis="z", round=.4)], at=[ex, ey, .418], rotate=[0, 0, slant]),
             grp("Rokuyo", [S("polygon", "hex", [0, 0, 0], [.16, .06, .16], GOLD, points=6, axis="z"), cyl("pin", [0, 0, .04], .034, .05, GOLD, axis="z", round=.4)], at=[0, top-.14, .50]),
             box("shoe", [1.46, .12, .08], [.08, .26, .45], IRON, round=.05, mirror="x")]
    metal[0] = grp("End_plates", [metal[0]], mirror="x")
    about = ("Karahafu gable over a doorway, 3 m wide. Mass: two tangent arcs (convex hump, concave sweep with upturned ends) give bargeboard, deck and tiles from one band construction. "
             "Cut: stepped and grooved bargeboard, rainbow-beam belly, pierced pendant and strut, crest sunk in the ridge tile. Repeats: tile rolls in depth. Symmetry: x.")
    return about, [L("Wood", wood, .8), L("Tile", [tiles, ridge], .7), L("Metal", metal, .4, .7)]


def roof_kayabuki():
    ANG, LN, W = 55, 4.0, 3.0
    APEX = .55*math.tan(math.radians(55))  # local z where the two cover planes meet
    c, s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG)); Y0 = .40; TOP = Y0+LN*s
    CUT = "#6b5a30"; THATCH = ["#a89156", "#b09a5e", "#a38d52", "#b7a267"]
    def sl(n, kids): return grp(n, [grp("tilted", kids, rotate=[ANG, 0, 0])], at=[0, TOP, -LN*c/2])
    courses = []
    # ridge to eave; each course lifts at its lower end over the next one, with a slightly ragged undercut edge and straw seams down the slope
    for i, (z0, z1, sh) in enumerate([(-.7, 1.05, .0), (.8, 1.80, .13), (1.55, 2.55, .05), (2.3, 3.30, .19)]):
        ln = z1-z0; col = ["#ad9458", "#a08850"][i % 2]
        courses.append(grp(f"course{i}", [
            grp("slab", [box("mass", [0, .20, 0], [W, .38, ln], col, round=.05)], at=[0, .06, (z0+z1)/2], rotate=[-5.5, 0, 0]),
            box("undercut", [0, .02, z1+.06], [W+1, .38, .30], CUT, mode="sub", rotate=[38, 0, 0]),
            grp("notch_a", [cyl("n", [0, .3, 0], .085, .9, CUT)], at=[sh-.1, 0, z1+.035], mode="sub", repeat=lin(7, 1, 1, .50)),
            grp("notch_b", [cyl("n", [0, .3, 0], .045, .9, CUT)], at=[.17-sh, 0, z1+.005], mode="sub", repeat=lin(9, 1, 1, .375)),
            box("lines", [sh, .3, (z0+z1)/2+.1], [.008, .7, ln], CUT, mode="seam", blend=.013, repeat=lin(17, 1, 1, .1875))]))
    bed = box("bed", [0, .10, 1.6], [W, .26, 4.0], CUT)
    eave = grp("Eave", [box("layer_low", [0, .09, 3.60], [W+.4, .25, 1.10], "#b7a267", round=.45), box("layer_mid", [0, .32, 3.48], [W+.4, .25, 1.02], "#8d7a48", round=.45),
                        box("layer_top", [0, .55, 3.31], [W+.4, .26, 1.00], "#ad9458", round=.45),
                        box("ends", [0, .09, 4.15], [.016, .3, .14], CUT, mode="sub", repeat=lin(24, 1, 1, .125)),
                        box("lines", [.06, .5, 3.5], [.008, .9, 1.4], CUT, mode="seam", blend=.013, repeat=lin(17, 1, 1, .1875))])
    thatch = grp("Thatch", [bed, eave, *courses, box("flat_sides", [0, 0, 2], [W, 3, 6], CUT, mode="intersect")])
    poles = sl("Frame", [cyl("rafter", [0, -.20, 2.12], .085, 4.3, AGW, axis="z", repeat=None) if False else
                         grp("rafters", [cyl("r", [0, 0, 0], .085, 4.36, AGW, axis="z", round=.05)], at=[0, -.20, 2.14], repeat=lin(4, 1, 1, .75)),
                         grp("battens", [cyl("b", [0, 0, 0], .06, W, PALE, axis="x", round=.1)], at=[0, -.075, 2.0], repeat=lin(1, 1, 5, 0, 0, .78)),
                         grp("lashing", [cyl("o", [0, 0, 0], .105, .09, "#d9bf7a", axis="z", round=.2)], at=[0, -.17, 2.0], repeat=lin(4, 1, 5, .75, 0, .78))])
    foot = [box("wall_beam", [0, .11, LN*c/2+.10], [W, .22, .30], DKW, round=.05)]
    ap = (0, TOP, -LN*c/2)
    zr, yr = ap[2], TOP+APEX*0+.60/c
    def half(front): return box("apex_half", [0, TOP, zr+(3 if front else -3)], [W+1, 12, 6], DKW, mode="intersect")
    def cap(n, sign, ln):  # sign 1: front slope, -1: the back one
        z = sign*(ln-APEX)/2; L_ = ln+APEX
        bundles = box("underlay", [0, .50, z], [W, .09, L_], "#7d6440")
        ties = [cyl("rope", [0, .655, sign*q], .033, W, "#d9bf7a", axis="x") for q in ([ln-.12] if ln < .3 else [ln-.12, ln-.62])]
        return grp(n, [grp("at_apex", [grp("t", [bundles, grp("bark", [cyl("bundle", [0, .56, z], .09, L_, "#a98f66", axis="z", round=.12)], repeat=lin(16, 1, 1, W/16)), *ties],
                                           rotate=[sign*ANG, 0, 0])], at=list(ap)), half(sign > 0)])
    ridge = [cap("Cap_front", 1, .37), cap("Cap_back", -1, .20),
             cyl("ridge_log", [0, yr+.08, zr], .17, W, AGW, axis="x", round=.15),
             grp("Billets", [cyl("a", [0, 0, 0], .08, .95, PALE, rotate=[42, 0, 0], round=.08), cyl("b", [.11, 0, 0], .08, .95, AGW, rotate=[-42, 0, 0], round=.08),
                             cyl("tie", [.055, 0, 0], .13, .24, "#d9bf7a", axis="x", round=.2)], at=[-.055, yr+.27, zr], repeat=lin(4, 1, 1, .75))]
    stub = grp("Back_thatch", [grp("at_apex", [grp("t", [box("mass", [0, .27, .13], [W, .5, 1.6], THATCH[2], round=.04),
                                                          grp("notch", [cyl("n", [0, .3, 0], .1, .9, CUT)], at=[0, 0, -.67], mode="sub", repeat=lin(7, 1, 1, .45))], rotate=[-ANG, 0, 0])], at=list(ap)), half(False)])
    about = ("Gassho thatch slope module, 3 m wide, 4 m long at 55 degrees, sides cut flat to tile. Mass: reed bed, three overlapping courses and a squared eave of three reed layers. "
             "Cut: ragged undercut course edges, straw grooves, reed ends. Added: boarded ridge cover, ridge log, crossed billets; pole rafters, battens, lashings and wall beam below. Symmetry: x.")
    return about, [L("Accent", [grp("Front_thatch", [sl("Slope", [thatch]), half(True)]), stub], 1.0), L("Wood", [poles, *foot, *ridge], .85)]


BUILD = {"gate_yakuimon": ("architecture/gates", gate_yakuimon), "roof_hongawara": ("architecture/roofs", roof_hongawara),
         "roof_karahafu": ("architecture/roofs", roof_karahafu), "roof_kayabuki": ("architecture/roofs", roof_kayabuki)}

if __name__ == "__main__":
    for i in sys.argv[1:] or BUILD:
        cat, fn = BUILD[i]; d = ROOT / "japanese" / cat / i / "candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = fn()
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02}.json", "w"), indent=1)
        print(i, f"c{n:02}")
