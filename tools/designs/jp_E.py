"""Japanese set, batch E: minka, water mill house, kura storehouse.  python tools/designs/jp_E.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from sdfkit import *
from sdfkit import _arc
from jp_A import Arc

DKW, AGW, PALE, PLAS, PLAS2 = "#5b3b28", "#8a6242", "#b58a5c", "#e6dfcd", "#d6cdb8"
TILE, TILE2, ST, ST2, DKST = "#6d7787", "#59626f", "#9a9c94", "#7d8079", "#5f635f"
THATCH, THATCH2, BAM, STRAW, IRON, GOLD, DARK = "#b09a5e", "#8d7a48", "#a8a35a", "#d9bf7a", "#3b3f45", "#c39a3c", "#2f2a26"
SHIN, SHIN2 = "#8b7a64", "#776855"


def seam(n, at, size, c, d=.02, **k): return box(n, at, size, c, mode="seam", **{**k, "blend": d})


def kura():
    BX, BZ_, Y0, TOP = 2.2, 1.6, .5, 3.9
    D, H, W = 2.08, 1.3, 4.95
    a = Arc(D, H, .07); eave = TOP - a.under(BZ_)
    under = lambda c: cyl("under_roof", [0, eave+a.yc, a.zc], a.R+a.t-.01, 7, c, axis="x", mode="sub", mirror="z")
    WY = TOP-.22  # gable window centre, clear of the eaves
    CLAY = "#8d6b4a"

    # the doorway: three stepped rebates, cut from every layer it crosses
    def door_cut(c, c2):
        return grp("Doorway", [box("step1", [0, 1.52, BZ_+.2], [1.62, 2.04, .24], c), box("step2", [0, 1.46, BZ_+.08], [1.42, 1.92, .24], c2),
                               box("opening", [0, 1.40, BZ_-.1], [1.20, 1.80, .5], c)], mode="sub")

    plaster = [box("Body", [0, (Y0+eave+H)/2, 0], [2*BX, eave+H-Y0, 2*BZ_], PLAS, round=.015),
               # namako joints: raised diagonals, clipped to the dado on long walls and on the ends
               grp("Namako_long", [grp("a", [box("bar", [0, 0, 0], [.08, 1.5, 2*BZ_+.18], PLAS, round=.95, rotate=[0, 0, 45])], at=[0, .98, 0], repeat=lin(12, 1, 1, .42)),
                                   grp("b", [box("bar", [0, 0, 0], [.08, 1.5, 2*BZ_+.18], PLAS, round=.95, rotate=[0, 0, -45])], at=[0, .98, 0], repeat=lin(12, 1, 1, .42)),
                                   box("clip", [0, .98, 0], [2*BX-.06, .86, 6], PLAS, mode="intersect")]),
               grp("Namako_ends", [grp("a", [box("bar", [0, 0, 0], [2*BX+.18, 1.5, .08], PLAS, round=.95, rotate=[45, 0, 0])], at=[0, .98, 0], repeat=lin(1, 1, 9, 0, 0, .42)),
                                   grp("b", [box("bar", [0, 0, 0], [2*BX+.18, 1.5, .08], PLAS, round=.95, rotate=[-45, 0, 0])], at=[0, .98, 0], repeat=lin(1, 1, 9, 0, 0, .42)),
                                   box("clip", [0, .98, 0], [6, .86, 2*BZ_-.06], PLAS, mode="intersect")]),
               box("Corner_ridge", [BX+.04, .97, BZ_+.04], [.14, .94, .14], PLAS, round=.9, mirror="xz"),
               box("Drip_band", [0, 2.82, 0], [2*BX+.2, .12, 2*BZ_+.2], PLAS2, round=.5),
               box("Dado_cap", [0, 1.46, 0], [2*BX+.2, .14, 2*BZ_+.2], PLAS2, round=.25),
               box("Door_frame", [0, 1.55, BZ_+.04], [1.94, 2.24, .16], PLAS2, round=.03),
               door_cut(PLAS2, PLAS),
               # stepped cornice under the long eaves, and following the roof up the gables
               grp("Cornice", [box("low", [0, TOP-.34, BZ_], [2*BX+.10, .13, .12], PLAS, round=.15), box("mid", [0, TOP-.21, BZ_], [2*BX+.22, .13, .28], PLAS2, round=.15),
                               box("high", [0, TOP-.06, BZ_], [2*BX+.36, .17, .46], PLAS, round=.15)], mirror="z"),
               under(PLAS),
               grp("Rake", [grp("step_hi", a.band("hi", BX+.07, .18, .01, .15, a.D-.16, PLAS)), grp("step_lo", a.band("lo", BX+.01, .14, .01, .28, a.D-.3, PLAS2))], at=[0, eave, 0], mirror="xz"),
               # gable window: proud stepped surround with two thick stepped shutters swung open
               grp("Gable_window", [box("surround", [BX+.04, WY, 0], [.18, .82, .84], PLAS2, round=.04),
                                    box("rebate", [BX+.15, WY, 0], [.1, .64, .66], PLAS, mode="sub"), box("hole", [BX, WY, 0], [.5, .50, .52], DARK, mode="sub"),
                                    grp("shutter", [box("leaf", [BX+.07, WY, .66], [.13, .78, .44], PLAS2, round=.06), box("step", [BX+.16, WY, .66], [.09, .64, .34], PLAS, round=.06),
                                                    box("step2", [BX+.23, WY, .66], [.08, .50, .24], PLAS2, round=.06)], mirror="z"),
                                    box("sill", [BX+.12, WY-.49, 0], [.3, .14, 1.1], PLAS, round=.15)], mirror="x"),
               # small barred window in the back wall
               grp("Back_window", [box("surround", [-.7, 2.18, -BZ_-.03], [.86, .76, .16], PLAS2, round=.06), box("rebate", [-.7, 2.18, -BZ_-.11], [.66, .56, .1], PLAS, mode="sub"),
                                   box("hole", [-.7, 2.18, -BZ_], [.50, .40, .46], DARK, mode="sub"), box("sill", [-.7, 1.75, -BZ_-.08], [1.0, .1, .2], PLAS, round=.2)]),
               # fallen plaster at the front right corner, brown clay under it
               grp("Worn_patch", [box("side_a", [BX, 2.16, BZ_-.2], [.12, .44, .42], CLAY, rotate=[24, 0, 0]), box("side_b", [BX, 1.93, BZ_-.3], [.12, .26, .46], CLAY, rotate=[-12, 0, 0]),
                                  box("side_c", [BX, 2.4, BZ_-.06], [.12, .3, .16], CLAY, rotate=[52, 0, 0]), box("front_a", [BX-.1, 2.12, BZ_], [.3, .42, .12], CLAY, rotate=[0, 0, -21]),
                                  box("front_b", [BX-.2, 1.96, BZ_], [.34, .2, .12], CLAY, rotate=[0, 0, 14])], mode="sub"),
               # the two door leaves, folded back against the wall, stepped faces out
               grp("Door_leaf", [box("slab", [1.34, 1.53, BZ_+.14], [.62, 2.0, .13], PLAS2, round=.04), box("rebate2", [1.33, 1.53, BZ_+.23], [.50, 1.86, .09], PLAS, round=.04),
                                 box("rebate3", [1.32, 1.53, BZ_+.30], [.38, 1.72, .08], PLAS2, round=.04)], mirror="x")]

    tile = [box("Dado", [0, .98, 0], [2*BX+.1, .9, 2*BZ_+.1], TILE2, round=.01), door_cut(TILE2, TILE2),
            gable_roof("Roof", W, D, H, TILE, TILE2, at=(0, eave, 0), pitch=.3, ridge=.22)]

    stone = [box("Base", [0, .25, 0], [2*BX+.42, .5, 2*BZ_+.42], ST, round=.04, cone=.04),
             seam("Base_joints_x", [0, .25, 0], [.62, .8, 5], DKST, d=.035, repeat=lin(4, 1, 1, 1.24)),
             seam("Base_joints_z", [0, .25, 0], [6, .8, .6], DKST, d=.035, repeat=lin(1, 1, 3, 0, 0, 1.2)),
             box("Step_low", [0, .12, BZ_+.55], [1.7, .24, .55], ST2, round=.08), box("Step_high", [0, .29, BZ_+.33], [1.4, .42, .34], ST, round=.06)]

    wood = [grp("Inner_door", [box("panel", [0, 1.40, BZ_-.30], [1.24, 1.84, .1], AGW), seam("boards", [0, 1.40, BZ_-.25], [.155, 2.2, .1], DKW, repeat=lin(4, 1, 1, .31)),
                               box("rails", [0, 1.45, BZ_-.24], [1.2, .09, .06], DKW, repeat=lin(1, 3, 1, 0, .6))]),
            box("Sill", [0, .53, BZ_-.06], [1.22, .08, .3], DKW)]

    metal = [grp("Door_studs", [ball("stud", [0, 1.45, BZ_-.205], [.075, .075, .06], IRON, repeat=lin(6, 3, 1, .2, .6))]),
             grp("Lock", [box("plate", [0, 1.22, BZ_-.19], [.32, .36, .06], IRON, round=.2), box("key_slot", [0, 1.19, BZ_-.15], [.035, .13, .06], DARK, mode="sub"),
                          ball("boss", [0, 1.31, BZ_-.155], [.09, .09, .06], GOLD)]),
             cyl("Back_bars", [-.7, 2.18, -BZ_-.02], .028, .44, IRON, repeat=lin(3, 1, 1, .14)),
             grp("Shutter_straps", [box("strap", [BX+.275, WY, .66], [.04, .06, .26], IRON, round=.2, repeat=lin(1, 2, 1, 0, .34), mirror="z")], mirror="x"),
             grp("Door_iron", [box("strap", [1.34, 1.53, BZ_+.33], [.44, .085, .05], IRON, round=.2, repeat=lin(1, 2, 1, 0, 1.2)),
                               cyl("pin", [1.02, 1.53, BZ_+.18], .055, .26, IRON, repeat=lin(1, 3, 1, 0, .68)),
                               {"name": "handle", "preset": "torus", "at": [1.50, 1.5, BZ_+.35], "major": .09, "minor": .025, "axis": "z", "color": IRON}], mirror="x"),
             grp("Window_bars", [cyl("bar", [BX+.04, WY, 0], .03, .54, IRON, axis="y", repeat=lin(1, 1, 3, 0, 0, .15))], mirror="x"),
             grp("Wall_hooks", [box("peg", [0, 3.14, BZ_+.07], [.07, .07, .2], IRON, round=.2), box("tip", [0, 3.2, BZ_+.16], [.07, .16, .06], IRON, round=.2)], repeat=lin(4, 1, 1, 1.1), mirror="z"),
             grp("Crest", [cyl("disc", [BX+.14, WY+.72, 0], .17, .08, IRON, axis="x", round=.2), cyl("ring", [BX+.18, WY+.72, 0], .12, .06, GOLD, axis="x", round=.2),
                           box("lozenge", [BX+.21, WY+.72, 0], [.04, .09, .09], IRON, rotate=[45, 0, 0])], mirror="x")]
    about = ("Mass: one solid plaster block up to the ridge on a cut stone base, gables trimmed by the roof arc, tiled gable roof. "
             "Cut: three stepped rebates for the doorway (repeated through the tile dado), stepped gable window, base joints as seams, inner door boards as seams. "
             "Repeats: diagonal namako joints (one bar per direction), hooks, straps. Symmetry: front door leaves mirrored x, window and cornice mirrored. "
             "Added: cornice steps, open door leaves, shutters, iron, crest.")
    return about, [L("Stone", stone, .9), L("Plaster", plaster, .9), L("Tile", tile, .6), L("Wood", wood, .75), L("Metal", metal, .4, 1)]


def watermill():
    HX, HZ, HC, Y0, TOP = 1.45, 1.3, -.8, .8, 2.85     # hut half sizes, x centre, floor, wall head
    D, H, W = 1.95, 1.05, 3.6
    a = Arc(D, H, .1); eave = TOP - a.under(HZ)
    WX, WY, R = 1.75, 1.52, 1.38                        # wheel
    WHEEL, WHEEL2, WEATH, IRONW, H2O = "#c29c6e", "#a9835a", "#b3a38a", IRON, "#4f8590"
    under = lambda c: cyl("under_roof", [HC, eave+a.yc, a.zc], a.R+a.t-.01, 6, c, axis="x", mode="sub", mirror="z")

    stone = [box("Plinth", [HC, .4, 0], [2*HX+.4, .8, 2*HZ+.4], ST, round=.05, cone=.09),
             seam("Bed", [HC, .2, 0], [6, .4, 6], DKST, d=.045),
             seam("Heads_low", [HC-.1, .2, 0], [.55, .4, 5], DKST, d=.045, repeat=lin(3, 1, 1, 1.1)),
             seam("Heads_high", [HC+.2, .6, 0], [.62, .4, 5], DKST, d=.045, repeat=lin(3, 1, 1, 1.24)),
             seam("Heads_side", [HC, .2, .1], [5, .4, .6], DKST, d=.045, repeat=lin(1, 1, 2, 0, 0, 1.2)),
             seam("Heads_side2", [HC, .6, -.15], [5, .4, .55], DKST, d=.045, repeat=lin(1, 1, 2, 0, 0, 1.1)),
             box("Door_step", [HC-.45, .2, HZ+.38], [1.1, .4, .45], ST2, round=.12),
             grp("Pier", [box("block", [2.42, .3, 0], [.46, .6, .7], ST2, round=.08, cone=.12), seam("joint", [2.42, .3, 0], [1, .02, 1], DKST, d=.04)])]
    # roof stones resting on the battens
    top = lambda z: eave + a.yc - math.sqrt(a.R**2-(z-a.zc)**2)
    slant = lambda z: -math.degrees(math.atan2(top(z+.05)-top(z-.05), .1))
    def rock(n, kind, x, z, yaw):
        at = [HC+x, top(z)+[.05, .05, .07][kind], z]; rot = [slant(z), yaw, 0]
        if kind == 1: return box(n, at, [.46, .13, .3], ST, round=.3, rotate=rot, mirror="z")
        if kind == 2: return ball(n, at, [.30, .22, .34], DKST, rotate=rot, mirror="z")
        return grp(n, [box("core", [0, 0, 0], [.33, .2, .27], ST2, round=.25), box("facet", [.06, .07, 0], [.36, .2, .4], ST, mode="intersect", rotate=[0, 25, 20])], at=at, rotate=rot, mirror="z")
    for i, (kind, x, z, yaw) in enumerate([(0, -1.45, .62, 15), (1, -.72, .64, -8), (2, .28, .60, 30), (0, 1.22, .63, -25),
                                            (1, -1.28, 1.40, 12), (2, -.42, 1.42, 0), (0, .25, 1.39, 40), (1, 1.02, 1.41, -14), (2, 1.55, 1.38, 20)]):
        stone.append(rock(f"Roof_stone{i}", kind, x, z, yaw))
    stone += [grp("Millstone", [cyl("disc", [0, 0, 0], .43, .2, ST, axis="z", round=.12), cyl("eye", [0, 0, 0], .08, .5, DKST, axis="z", mode="sub"),
                               box("furrows", [0, 0, .1], [.035, .26, .06], DKST, mode="sub", repeat=rad(8, .24, "z"))], at=[HC+.82, .43, HZ+.39], rotate=[-14, 0, 0])]
    tile = [slope("Shingles", W, D, H, SHIN, SHIN2, t=.1, tiles=False, at=[HC, eave, 0],
                  clip=[box("courses", [0, a.yc, a.zc], [W+1, .035, .07], SHIN2, mode="sub", repeat=rad(round(2*math.pi*a.R/.3), a.R, "x")),
                        seam("joints", [0, H/2, D/2], [.19, 5, 6], SHIN2, d=.016, repeat=lin(9, 1, 1, .38))]),
            box("Ridge_board", [HC, eave+H+.03, 0], [W+.1, .14, .42], SHIN2, round=.2),
            box("Ridge_cap", [HC, eave+H+.13, 0], [W+.2, .12, .2], SHIN, round=.3)]
    at_ = lambda g, **k: {**g, "at": [HC, eave, 0], **k}

    wood = [box("Body", [HC, (Y0+eave+H)/2-.03, 0], [2*HX, eave+H-Y0-.06, 2*HZ], AGW),
            box("Weathered_boards", [HC+HX+.01, (Y0+eave+H)/2-.05, 0], [.06, eave+H-Y0-.12, 2*HZ-.1], WEATH), under(AGW),
            seam("Boards_long", [HC, 2.2, 0], [.24, 4, 2*HZ+.6], DKW, d=.025, repeat=lin(6, 1, 1, .48)),
            seam("Boards_ends", [HC, 2.2, 0], [2*HX+.6, 4, .24], AGW, d=.025, repeat=lin(1, 1, 5, 0, 0, .48)),
            grp("Door_hole", [box("hole", [HC-.45, 1.65, HZ], [1.0, 1.7, .36], DARK)], mode="sub"),
            box("Door", [HC-.62, 1.65, HZ-.1], [.74, 1.7, .09], PALE),
            seam("Door_boards", [HC-.62, 1.65, HZ-.05], [.18, 2, .1], DKW, repeat=lin(2, 1, 1, .36)),
            box("Door_bars", [HC-.62, 1.65, HZ-.04], [.72, .09, .06], DKW, repeat=lin(1, 3, 1, 0, .62)),
            box("Lintel", [HC-.45, 2.56, HZ+.03], [1.3, .14, .16], DKW, round=.1),
            grp("Window", [box("hole", [HC+.8, 2.0, HZ], [.66, .5, .3], DARK)], mode="sub"),
            box("Window_bars", [HC+.8, 2.0, HZ-.03], [.06, .54, .06], DKW, repeat=lin(4, 1, 1, .16)),
            box("Window_frame", [HC+.8, 2.0, HZ+.02], [.8, .09, .12], DKW, repeat=lin(1, 2, 1, 0, .56)),
            grp("Posts", [box("post", [HX, (Y0+TOP)/2, HZ], [.17, TOP-Y0, .17], DKW, round=.1)], at=[HC, 0, 0], mirror="xz"),
            grp("Sills", [box("long", [0, Y0+.06, HZ], [2*HX+.3, .15, .19], DKW, round=.1, mirror="z"), box("end", [HX, Y0+.06, 0], [.19, .15, 2*HZ+.3], DKW, round=.1, mirror="x"),
                          box("plate", [0, TOP-.07, HZ], [2*HX+.34, .15, .19], DKW, round=.1, mirror="z"), box("tie", [HX, TOP-.07, 0], [.19, .15, 2*HZ+.34], DKW, round=.1, mirror="x")], at=[HC, 0, 0]),
            grp("Back_window", [box("hole", [HC-.5, 1.95, -HZ], [.6, .46, .3], DARK)], mode="sub"),
            box("Back_bars", [HC-.5, 1.95, -HZ+.03], [.06, .5, .06], DKW, repeat=lin(3, 1, 1, .17)),
            box("Back_frame", [HC-.5, 1.95, -HZ-.02], [.76, .09, .12], DKW, round=.15, repeat=lin(1, 2, 1, 0, .52)),
            grp("Outlet", [box("spout", [HC+.6, 1.1, -HZ-.14], [.3, .24, .36], PALE, round=.08), box("mouth", [HC+.6, 1.14, -HZ-.3], [.18, .13, .3], DARK, mode="sub")]),
            box("Plinth_beam", [HC+HX+.03, Y0+.1, 0], [.24, .24, 2*HZ+.36], DKW, round=.12),
            at_(grp("Under_roof", a.timber(W, 9, PALE, DKW, sz=.09), mirror="z")),
            grp("Poles", [cyl("low", [HC, top(1.55)+.04, 1.55], .06, W+.16, DKW, axis="x", round=.3), cyl("high", [HC, top(.77)+.04, .77], .06, W+.16, DKW, axis="x", round=.3),
                          grp("lash_low", [cyl("l", [HC, top(1.55)+.04, 1.55], .08, .07, STRAW, axis="x", round=.3)], repeat=lin(4, 1, 1, .98)),
                          grp("lash_high", [cyl("h", [HC, top(.77)+.04, .77], .08, .07, STRAW, axis="x", round=.3)], repeat=lin(4, 1, 1, 1.02))], mirror="z"),
            # the wheel: two felloe rims, one boxed bucket and one spoke repeated round the axle
            grp("Wheel_rims", [grp("rim", [cyl("outer", [0, 0, 0], R-.08, .1, WHEEL, axis="x", round=.08), cyl("bore", [0, 0, 0], R-.3, .4, WHEEL, axis="x", mode="sub")], repeat=lin(2, 1, 1, .46)),
                               box("joint", [0, 0, 0], [1, .03, .28], DKW, mode="sub", repeat=rad(8, R-.19, "x"))], at=[WX, WY, 0]),
            box("Bucket_floats", [WX, WY, 0], [.62, .05, .32], WHEEL, round=.12, repeat=rad(18, R-.15, "x")),
            box("Bucket_soles", [WX, WY, 0], [.42, .4, .05], WHEEL2, repeat=rad(18, R-.28, "x")),
            grp("Spokes", [box("spoke", [0, 0, 0], [.09, .14, .92], WHEEL2, round=.1, repeat=rad(8, .66, "x"))], at=[WX, WY, 0], repeat=lin(2, 1, 1, .46)),
            cyl("Axle", [1.45, WY, 0], .14, 2.2, DKW, axis="x", round=.08),
            box("Wall_bearing", [HC+HX+.1, WY, 0], [.22, .5, .5], PALE, round=.15),
            S("polygon", "Hub", [WX, WY, 0], [.68, .72, .68], WHEEL2, axis="x", points=8, round=.08),
            grp("Hub_bands", [cyl("band", [WX, WY, 0], .35, .08, IRONW, axis="x", round=.2)], repeat=lin(2, 1, 1, .52)),
            grp("Bearing", [box("post", [2.42, .8, 0], [.26, .5, .4], DKW, round=.06), box("cradle", [2.42, 1.24, 0], [.28, .42, .5], AGW, round=.08), box("cap", [2.42, 1.7, 0], [.3, .14, .54], DKW, round=.2)]),
            # the trough under the wheel and the low flume that feeds it from behind
            grp("Trough", [box("block", [WX, .26, 0], [.98, .52, 2.9], AGW, round=.04), box("channel", [WX, .5, 0], [.74, .82, 3.2], DKW, mode="sub"),
                           box("frames", [WX, .24, 0], [1.1, .48, .14], DKW, round=.08, mode="add", repeat=lin(1, 1, 3, 0, 0, 1.36)),
                           box("frame_gap", [WX, .5, 0], [.74, .82, 3.2], DKW, mode="sub")]),
            grp("Flume", [grp("chute", [box("block", [0, 0, 0], [.8, .36, 1.7], PALE, round=.04), box("channel", [0, .13, 0], [.58, .32, 2], DKW, mode="sub"),
                                        box("yoke", [0, .2, 0], [.94, .09, .12], DKW, round=.15, repeat=lin(1, 1, 3, 0, 0, .66))], at=[WX, 1.18, -2.18], rotate=[12, 0, 0]),
                          grp("trestle", [box("leg", [.34, .55, 0], [.13, 1.1, .15], DKW, round=.1, mirror="x"), box("cross", [0, .9, 0], [.94, .12, .17], DKW, round=.1)], at=[WX, 0, -2.66])])]
    water = [box("Trough_water", [WX, .16, 0], [.75, .12, 2.9], H2O),
             grp("Flume_water", [box("sheet", [0, .02, 0], [.59, .07, 1.72], H2O)], at=[WX, 1.18, -2.18], rotate=[12, 0, 0]),
             box("Spill", [WX, .62, -1.2], [.5, .86, .08], H2O, round=.6, rotate=[-18, 0, 0]),
             box("Splash", [WX, .24, -1.05], [.62, .14, .34], "#8fb8bd", round=.9)]
    about = ("Mass: battered dry-stone plinth (joints as seams), one board-walled block trimmed to the roof arc, shingle shells weighted with stones on battens. "
             "Cut: door and window holes, board joints as seams, shingle courses round the arc, trough and flume channels. "
             "Repeats: paddles, spokes, rafters, roof stones. The wheel is undershot: its foot sits in the wooden trough, fed by a low sloping flume; axle runs from the gable to a bearing on a stone pier.")
    return about, [L("Stone", stone, .95), L("Wood", wood, .8), L("Tile", tile, .8), L("Accent", water, .25)]


def minka():
    A, B, H = 4.05, 2.72, 2.3
    BX, BZ_, FL = 3.3, 1.95, .55
    HEAD = FL+2.35                    # wall head = flat underside of the thatch
    Y0 = HEAD+.5                      # eave datum: the thatch is .5 thick at its edge
    e = A-B; sag = .07*math.hypot(B, H); zc, yc, R = _arc(B, H, sag)
    TONES = ["#8b7745", "#9a854f", "#a99459", "#b8a466"]
    BANDS = [(-.5, .45, 0), (.45, 1.03, .11), (1.03, 1.62, .22), (1.62, 2.75, .33)]
    edge = lambda y, o: zc - math.sqrt(max(0, (R-o)**2-(yc-y)**2))

    def course(i, y0, y1, o):
        c = TONES[i]; z = B if i == 0 else min(B, edge(y0, o)); x = e+z
        kids = [box("mass", [0, Y0+(y0+y1)/2, 0], [2*(e+B), y1-y0, 2*B], c),
                cyl("front_back", [0, Y0+yc, zc], R-o, 12, c, axis="x", mode="sub", blend=.14, mirror="z"),
                cyl("ends", [e+zc, Y0+yc, 0], R-o, 12, c, axis="z", mode="sub", blend=.14, mirror="x")]
        if i == 0:
            kids += [box("undercut_fb", [0, Y0-.5, B], [12, .2, .2], TONES[0], mode="sub", rotate=[45, 0, 0], mirror="z"),
                     box("undercut_ends", [e+B, Y0-.5, 0], [.2, .2, 9], TONES[0], mode="sub", rotate=[0, 0, 45], mirror="x")]
        for nm, rr, step, hh in (("fine", .095, .25, .34), ("broad", .18, .63, .24)):
            yn = Y0+y0
            kids += [cyl(f"ragged_{nm}", [0, yn, z+.02], rr, hh, c, mode="sub", mirror="z", repeat=lin(int((2*x-.5)/step), 1, 1, step)),
                     cyl(f"ragged_{nm}_end", [x+.02, yn, 0], rr, hh, c, mode="sub", mirror="x", repeat=lin(1, 1, int((2*z-.5)/step), 0, 0, step))]
        return grp(f"Course{i}", kids)

    ridge = Y0 + yc - math.sqrt((R-.33)**2 - zc**2)   # where the top course closes
    ry = ridge-.2
    thatch = [course(i, *bd) for i, bd in enumerate(BANDS)]
    thatch += [seam("Eave_layers", [0, Y0-.27, 0], [20, .17, 20], "#6f5f36", d=.045),
               grp("Ridge_cap", [cyl("roll", [0, ry, 0], .38, 2*e+.55, "#8d7a48", axis="x", round=.2),
                                 seam("combs", [0, ry, 0], [.16, 2, 2], "#6f5f36", d=.04, repeat=lin(9, 1, 1, .32))])]

    front_open = lambda c: grp("Front_openings", [box("entrance", [-1.0, 1.16, BZ_-.1], [1.3, 2.12, .9], c),
                                                  box("shoji_bay", [1.65, FL+.93, BZ_], [2.5, 1.8, .5], c)], mode="sub")
    plaster = [box("Walls", [0, (FL+HEAD)/2+.02, 0], [2*BX, HEAD-FL+.04, 2*BZ_], PLAS),
               front_open(DARK),
               grp("Windows", [box("front", [-2.5, FL+1.3, BZ_], [.8, .7, .3], DARK), box("back", [1.25, FL+1.35, -BZ_], [.75, .55, .3], DARK),
                               box("side", [BX, FL+1.3, 0], [.3, .7, 1.0], DARK)], mode="sub"),
               grp("Shoji_paper", [box("paper", [0, FL+.93, BZ_-.08], [.92, 1.74, .06], "#f4efdf")], at=[1.65, 0, 0], repeat=lin(2, 1, 1, 1.52))]
    wood = [grp("Posts_long", [box("post", [0, (FL+HEAD)/2, BZ_], [.16, HEAD-FL, .16], DKW, round=.1, repeat=lin(2, 1, 1, 6.6)),
                               box("jamb", [-1.72, FL+1.05, BZ_+.01], [.16, 2.3, .18], DKW, round=.1), box("jamb2", [-.28, FL+1.05, BZ_+.01], [.16, 2.3, .18], DKW, round=.1),
                               box("jamb3", [.34, (FL+HEAD)/2, BZ_+.01], [.14, HEAD-FL, .16], DKW, round=.1), box("jamb4", [2.96, (FL+HEAD)/2, BZ_+.01], [.14, HEAD-FL, .16], DKW, round=.1)]),
            box("Posts_back", [0, (FL+HEAD)/2, -BZ_], [.16, HEAD-FL, .16], DKW, round=.1, repeat=lin(5, 1, 1, 1.65)),
            box("Posts_side", [BX, (FL+HEAD)/2, 0], [.16, HEAD-FL, .16], DKW, round=.1, mirror="x", repeat=lin(1, 1, 4, 0, 0, 1.3)),
            grp("Beams", [box("sill_l", [0, FL+.07, BZ_], [2*BX+.3, .16, .2], DKW, mirror="z"), box("sill_s", [BX, FL+.07, 0], [.2, .16, 2*BZ_+.3], DKW, mirror="x"),
                          box("head_l", [0, FL+1.95, BZ_], [2*BX+.3, .15, .2], DKW, mirror="z"), box("head_s", [BX, FL+1.95, 0], [.2, .15, 2*BZ_+.3], DKW, mirror="x"),
                          box("mid_back", [0, FL+.95, -BZ_], [2*BX+.2, .11, .15], DKW), box("mid_side", [BX, FL+.95, 0], [.15, .11, 2*BZ_+.2], DKW, mirror="x")]),
            grp("Entrance_cut", [box("sill_gap", [-1.0, .6, BZ_], [1.28, .5, .5], DKW)], mode="sub"),
            box("Lintel", [-1.0, 2.3, BZ_+.06], [1.8, .26, .3], DKW, round=.12),
            grp("Board_door", [box("leaf", [-1.34, 1.14, BZ_-.14], [.68, 2.08, .07], AGW), seam("boards", [-1.34, 1.14, BZ_-.105], [.17, 2.4, .06], DKW, repeat=lin(2, 1, 1, .34)),
                               box("rails", [-1.34, 1.14, BZ_-.095], [.66, .09, .05], DKW, repeat=lin(1, 3, 1, 0, .85))]),
            grp("Shoji_frames", [box("stile", [0, FL+.93, BZ_-.035], [.07, 1.76, .06], AGW, repeat=lin(2, 1, 1, .86)), box("kumiko_v", [0, FL+1.1, BZ_-.045], [.028, 1.4, .04], AGW, repeat=lin(2, 1, 1, .29)),
                                 box("kumiko_h", [0, FL+1.1, BZ_-.045], [.9, .028, .04], AGW, repeat=lin(1, 5, 1, 0, .3)), box("rail", [0, FL+.93, BZ_-.035], [.92, .09, .06], AGW, repeat=lin(1, 2, 1, 0, 1.68)),
                                 box("skirt", [0, FL+.22, BZ_-.04], [.9, .34, .05], PALE)], at=[1.65, 0, 0], repeat=lin(2, 1, 1, 1.52)),
            grp("Lattice", [box("bar", [-2.5, FL+1.3, BZ_-.02], [.06, .74, .07], AGW, repeat=lin(4, 1, 1, .18)), box("cross", [-2.5, FL+1.3, BZ_-.02], [.82, .05, .05], AGW),
                            box("frame", [-2.5, FL+1.3, BZ_+.04], [.98, .11, .14], DKW, repeat=lin(1, 2, 1, 0, .76)), box("back_bar", [1.25, FL+1.35, -BZ_+.02], [.06, .59, .07], AGW, repeat=lin(4, 1, 1, .17)),
                            box("back_frame", [1.25, FL+1.35, -BZ_-.04], [.93, .1, .14], DKW, repeat=lin(1, 2, 1, 0, .61)), box("side_bar", [BX-.02, FL+1.3, 0], [.07, .74, .06], AGW, repeat=lin(1, 1, 4, 0, 0, .23)),
                            box("side_frame", [BX+.04, FL+1.3, 0], [.14, .11, 1.2], DKW, repeat=lin(1, 2, 1, 0, .76))]),
            box("Rafters_long", [0, HEAD-.05, BZ_+.28], [.11, .13, .6], PALE, round=.1, mirror="z", repeat=lin(12, 1, 1, .56)),
            box("Rafters_end", [BX+.28, HEAD-.05, 0], [.6, .13, .11], PALE, round=.1, mirror="x", repeat=lin(1, 1, 7, 0, 0, .56)),
            grp("Engawa", [box("front", [1.9, FL-.06, BZ_+.42], [3.4, .12, .84], PALE, round=.1),
                           box("left", [-2.55, FL-.06, BZ_+.34], [1.6, .12, .68], PALE, round=.1),
                           box("side", [BX+.36, FL-.06, -.05], [.72, .12, 2*BZ_+.1], PALE, round=.1),
                           seam("boards", [1.9, FL, BZ_+.4], [.35, .3, 1.2], DKW, d=.035, repeat=lin(5, 1, 1, .7)),
                           seam("side_boards", [BX+.4, FL, -.05], [1.2, .3, .35], DKW, d=.035, repeat=lin(1, 1, 6, 0, 0, .7))]),
            box("Stumps_front", [1.95, .3, BZ_+.7], [.15, .28, .15], AGW, round=.15, repeat=lin(3, 1, 1, 1.45)),
            box("Stumps_side", [BX+.6, .3, -.55], [.15, .28, .15], AGW, round=.15, repeat=lin(1, 1, 3, 0, 0, 1.15)),
            # firewood under the back eave: two staggered rows of split logs between stakes
            grp("Firewood", [cyl("log", [0, .5, 0], .11, .5, AGW, axis="z", round=.1, repeat=lin(8, 3, 1, .23, .38)),
                             cyl("log_b", [0, .69, -.02], .11, .48, PALE, axis="z", round=.1, repeat=lin(7, 3, 1, .23, .38)),
                             box("stake", [.96, .7, 0], [.11, 1.4, .13], DKW, round=.2, mirror="x")], at=[-1.55, 0, -BZ_-.34]),
            cyl("Ridge_bamboo", [0, ry+.4, 0], .085, 2*e+.85, BAM, axis="x", round=.1),
            cyl("Ridge_bamboo_side", [0, ry+.23, .34], .075, 2*e+.7, BAM, axis="x", round=.1, mirror="z"),
            grp("Ridge_ties", [{"name": "tie", "preset": "torus", "at": [0, ry, 0], "major": .4, "minor": .035, "axis": "x", "color": DKW}], repeat=lin(5, 1, 1, .66)),
            grp("Ridge_billets", [box("billet", [0, ry+.22, 0], [.21, .21, 1.6], DKW, round=.2, rotate=[42, 0, 0]), box("billet2", [0, ry+.22, 0], [.21, .21, 1.6], DKW, round=.2, rotate=[-42, 0, 0])], repeat=lin(4, 1, 1, .8))]
    stone = [box("Footing", [0, .24, 0], [2*BX-.1, .48, 2*BZ_-.1], DKST, round=.03),
             front_open(DKST),
             box("Earth_floor", [-1.0, .06, BZ_-.02], [1.3, .12, 1.3], "#6b5338", round=.1),
             ball("Stones_front", [1.95, .1, BZ_+.7], [.42, .3, .42], ST, repeat=lin(3, 1, 1, 1.45)),
             ball("Stones_side", [BX+.6, .1, -.55], [.42, .3, .42], ST, repeat=lin(1, 1, 3, 0, 0, 1.15)),
             box("Base_back", [0, .18, -BZ_], [.62, .36, .46], ST2, round=.35, repeat=lin(5, 1, 1, 1.64)),
             box("Base_ends", [BX, .18, 0], [.46, .36, .6], ST2, round=.35, mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.3)),
             box("Step_stone", [1.95, .15, BZ_+1.1], [1.1, .3, .46], ST, round=.3),
             box("ground_cut", [0, -.5, 0], [20, 1, 20], ST, mode="sub")]
    about = ("Mass: plaster box on a footing under a deep hipped thatch built as four overlapping courses (a block trimmed by two curved cuts each, the smooth cuts rounding the hips). "
             "Cut: ragged scalloped course edges, undercut .5 m eave with layered seams, entrance, shoji bay, windows. "
             "Repeats: notches, posts, rafters, logs, billets, ties. Front: earthen-floor entrance under a heavy lintel, half-open shoji onto the engawa, lattice window. Back: mid rail, window, firewood.")
    return about, [L("Stone", stone, .95), L("Plaster", plaster, .9), L("Wood", wood, .8), L("Thatch", thatch, 1)]


TABLE = {"house_minka": minka, "house_watermill": watermill, "house_kura": kura}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/buildings"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
