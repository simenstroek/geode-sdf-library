"""Batch 21, scifi_kitbash hatches. Usage: python tools/designs/sk_21.py [type ...]  (writes the next candidate of each).

DOCKING RING STANDARD (collar_docking_deep and ring_docking_slim; same face on BOTH ends of both):
  outer diameter 1.50, flange 0.08 thick, bore 1.00 clear
  gasket counterbore diameter 1.10 x 0.03 deep, rubber ring in it sunk 0.006 below the face
  12 sunk bolt holes (diameter 0.044, 0.02 deep) on a 1.36 circle, first where rad(12, ..) starts; bolt heads on the inner side only
  outer face completely FLAT: nothing stands past it inside diameter 1.50. Clamps and lugs sit outside 1.50 and between the end faces.
  collar is 0.70 long (clamps at 0, 60..), ring 0.28 long (lugs at 30, 90..); back face on z = 0."""
import json, math, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp, lin, rad, L
from scifi_kit import *
from sk_02 import zc, zring, torus, zl
from sk_16 import clean, gauge

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/hatches"


def rrect(n, w, h, r, z0, z1, c, **k):
    """Plate with rounded corners in plan, flat faces."""
    z, d = (z0+z1)/2, z1-z0
    return grp(n, [box("wide", [0, 0, z], [w, h-2*r, d], c), box("tall", [0, 0, z], [w-2*r, h, d], c),
                   cyl("corner", [w/2-r, h/2-r, z], r, d, c, axis="z", mirror="xy")], **k)


def wheel(n, at, r, c=ACCENT, **k):
    """Hand wheel facing +z on a stem; `at` is the face the stem stands on."""
    return grp(n, [zc("boss", -.005, .03, .34*r, HULL_D, round=.15), zc("stem", .02, .085, .15*r, STEEL),
                   torus("rim", r, .13*r, "z", c, at=(0, 0, .08)), box("spoke", [0, 0, .08], [2*r, .16*r, .13*r], c),
                   box("spoke2", [0, 0, .08], [.16*r, 2*r, .13*r], c), zc("nut", .06, .105, .24*r, STEEL, round=.2)], at=at, **k)


def hinge(n, at, leaf=.14, frame=.08, h=.16, **k):
    """Vertical hinge at `at` (pin axis), the leaf to +x, the frame to -x: two frame knuckles, one leaf knuckle."""
    return grp(n, [box("frame_strap", [-frame/2, 0, -.015], [frame, h, .03], HULL_D, round=.15),
                   box("leaf_strap", [leaf/2, 0, -.008], [leaf, h*.44, .028], HULL_L, round=.15),
                   cyl("knuckle", [0, 0, 0], .034, h, STEEL, round=.1),
                   cyl("gap", [0, h*.26, 0], .05, .012, DARK, mode="seam", blend=.008),
                   cyl("gap2", [0, -h*.26, 0], .05, .012, DARK, mode="seam", blend=.008),
                   cyl("pin", [0, 0, 0], .016, h+.03, DARK, round=.2),
                   cyl("screw", [leaf-.03, 0, .01], .015, .016, STEEL, axis="z")], at=at, **k)


def hazard(n, at, w, h, **k):
    """Raised yellow band with tilted dark bars, back at `at`."""
    return grp(n, [box("band", [0, 0, .004], [w, h, .008], YELLOW),
                   grp("bars", [grp("row", [box("bar", [0, 0, .005], [.032, 3*h, .012], DARK, rotate=[0, 0, -40])], repeat=lin(nx=int(w/.09), sx=.09)),
                                box("clip", [0, 0, .005], [w, h, .012], DARK, mode="intersect")])], at=at, **k)


def scaled(sh, f):
    """Grow a part in plan (x, y) by f."""
    sh = dict(sh, at=[sh["at"][0]*f, sh["at"][1]*f, sh["at"][2]])
    if "size" in sh:
        sz, ax = list(sh["size"]), sh.get("axis")
        sh["size"] = [sz[0]*f, sz[1]*(1 if ax == "z" else f), sz[2]*(f if ax == "z" else 1)]
    if "children" in sh: sh["children"] = [scaled(c, f) for c in sh["children"]]
    return sh


def hatch_round():
    frame = grp("frame", [zring("base", 0, .07, .62, .47, HULL), zring("rim", .06, .13, .575, .485, HULL_L),
                          box("joint", [0, .6, .07], [.015, .16, .2], DARK, mode="seam", blend=.008, repeat=None),
 ])
    dome = [[.47, .10], [.45, .145], [.39, .19], [.29, .235], [.16, .262], [0, .272]]
    leaf = grp("leaf", [zc("skirt", .02, .115, .47, HULL, round=.05), zl("dome", dome, HULL),
                        grp("ribs", [zl("shell", [[r, z+.016] for r, z in dome], HULL_L),
                                     grp("strips", [box("strip", [0, 0, .2], [.85, .055, .3], HULL_L, rotate=[0, 0, a]) for a in (30, 90, 150)], mode="intersect")]),
                        zc("boss", .24, .295, .12, HULL_L, round=.15)])
    keeper = grp("dogs", [grp("dog", [box("tongue", [.455, 0, .195], [.20, .075, .035], STEEL, round=.15),
                                      box("guide", [.385, 0, .195], [.06, .12, .06], HULL_D, round=.15),
                                      box("keeper", [.545, 0, .165], [.075, .14, .09], FRAME, round=.1),
                                      box("slot", [.53, 0, .195], [.09, .085, .04], DARK, mode="sub"),
                                      box("tip", [.52, 0, .192], [.06, .072, .03], STEEL)], rotate=[0, 0, a]) for a in (0, 62, -62)])
    hinges = grp("hinges", [grp("arms", [box("arm", [-.40, .17, .20], [.28, .08, .04], HULL_D, round=.15),
                                         box("pad", [-.29, .17, .215], [.07, .11, .06], HULL_D, round=.15),
                                         box("knuckle", [-.535, .17, .19], [.075, .10, .07], HULL_D, round=.2)], mirror="y"),
                            box("bracket", [-.535, .25, .15], [.075, .05, .11], FRAME, round=.1, mirror="y"),
                            cyl("barrel", [-.535, 0, .19], .032, .46, STEEL, round=.05),
                            cyl("pin", [-.535, 0, .19], .018, .56, DARK, round=.2)])
    gask = [zring("gasket", .05, .08, .488, .465, RUBBER)]
    bolts = [grp("bolts", [zc("nut", .07, .09, .018, STEEL, round=.2)], repeat=rad(16, .598, "z"))]
    return ("Round pressure hatch, mounts flat on a hull (back z=0). Stepped bolted ring with a rubber gasket, a domed stepped door with six ribs, "
            "hung on two strap hinges on the left, locked by a centre hand wheel that drives three dogs into keepers on the ring.",
            [L("Hull", [frame, leaf, hinges, zring("yellow_band", .125, .134, .558, .515, YELLOW)], .45, .7), L("Frame", [keeper], .55, .7), L("Metal", [*bolts], .35, 1), L("Rubber", gask, .9, 0),
             L("Accent", [wheel("lock", [0, 0, .29], .14)], .55, .2)])


def hatch_octagon():
    frame = grp("frame", [clip_plate("outer", 1.30, 1.30, .11, .30, HULL, bevel=.025),
                          clip_plate("opening", 1.04, 1.04, .2, .20, HULL_D, at=(0, 0, .035), mode="sub"),
                          box("split", [0, .65, .11], [.2, .3, .03], DARK, mode="seam", blend=.008),
                          box("split_side", [.65, 0, .11], [.3, .46, .03], DARK, mode="seam", blend=.008, mirror="x")])
    pockets = grp("pockets", [box("inset", [.255, 0, .115], [.36, .86, .11], HULL_D),
                              *[box("diag", [.255, 0, .12], [.075, 1.3, .3], HULL_D, mode="sub", rotate=[0, 0, a]) for a in (23, -23)]], mode="sub")
    leaf = grp("leaves", [grp("leaf", [clip_plate("plate", 1.02, 1.02, .075, .19, HULL_L, at=(0, 0, .025)),
                                       box("half", [.3, 0, .06], [.588, 1.2, .2], HULL_L, mode="intersect"), pockets])], mirror="x")
    grabs = grp("grabs", [grp("bar", [cyl("rod", [0, 0, .15], .022, .36, STEEL, round=.3),
                                      box("foot", [0, .15, .11], [.05, .05, .08], HULL_D, round=.15),
                                      box("foot2", [0, -.15, .11], [.05, .05, .08], HULL_D, round=.15)], at=[.29, 0, 0])], mirror="x")
    hinges = grp("hinges", [grp("h", [box("frame_strap", [.055, 0, .115], [.10, .15, .025], HULL_D, round=.15),
                                      box("leaf_strap", [-.07, 0, .105], [.14, .07, .05], HULL_D, round=.12),
                                      cyl("barrel", [0, 0, .125], .034, .17, STEEL, round=.1),
                                      cyl("pin", [0, 0, .125], .016, .20, DARK, round=.2),
                                      cyl("gap", [0, .045, .125], .05, .012, DARK, mode="seam", blend=.008),
                                      cyl("gap2", [0, -.045, .125], .05, .012, DARK, mode="seam", blend=.008)], at=[.525, y, 0]) for y in (.24, -.24)], mirror="x")
    keep = [box("keeper", [-.11, 0, .112], [.07, .13, .05], FRAME, round=.1), box("bolt", [-.02, 0, .122], [.20, .045, .03], STEEL, round=.15)]
    lever = [zc("hub", .095, .17, .048, ACCENT, round=.2) | {"at": [.07, 0, .1325]},
             {"name": "lever", "brush": "cylinder", "from": [.07, 0, .162], "to": [.07, -.21, .162], "radius": .022, "round": 1, "color": ACCENT, "blend": 0}]
    bolts = [bolt("corner", [.42, .575, .11], mirror="xy"), bolt("corner2", [.575, .42, .11], mirror="xy")]
    return ("Octagonal cargo hatch, mounts flat on a hull (back z=0). Clipped bevelled frame with two sunk leaves carrying X ribs and a grab bar each, "
            "two pin hinges per leaf on the frame, a lever on the right leaf that throws a flat bolt across the split into a keeper on the left leaf.",
            [L("Hull", [frame, leaf, hinges, hazard("stripe", [0, -.585, .11], .56, .08)], .45, .7), L("Frame", keep, .55, .7), L("Metal", [grabs, *bolts], .35, 1), L("Accent", lever, .55, .2)])


def hatch_square_latched():
    plate = grp("plate", [clip_plate("base", .92, .92, .055, .05, HULL, bevel=.014),
                          rrect("recess", .69, .73, .12, .035, .1, HULL_D, mode="sub")])
    door = grp("door", [rrect("leaf", .63, .67, .095, .02, .085, HULL_L), rrect("panel", .49, .53, .06, .072, .12, HULL, mode="sub"),
                        box("pocket", [.20, 0, .085], [.085, .20, .06], HULL_D, mode="sub", round=.08)])
    handle = [box("grip", [.20, 0, .079], [.028, .19, .022], ACCENT, round=.3)]
    # one clamp pointing +x onto the door edge; turned to its side
    def clamp(n, at, a):
        return scaled(grp(n, [box("foot", [-.075, 0, .068], [.065, .10, .03], HULL_D, round=.12),
                       box("cheek", [-.06, .04, .092], [.05, .022, .06], FRAME, round=.1),
                       box("cheek2", [-.06, -.04, .092], [.05, .022, .06], FRAME, round=.1),
                       cyl("pin", [-.06, 0, .10], .015, .125, STEEL, round=.2),
                       box("claw", [-.015, 0, .105], [.12, .055, .028], STEEL, round=.15),
                       box("nose", [.035, 0, .092], [.028, .055, .028], STEEL, round=.15),
                       ], rotate=[0, 0, a]), 4/3) | {"at": at}
    clamps = grp("clamps", [grp("sides", [clamp("right", [.318, .19, 0], 180)], mirror="y"),
                            grp("ends", [clamp("top", [0, .323, 0], -90)], mirror="y")])
    hinges = grp("hinges", [hinge("h", [-.34, .19, .085], leaf=.11, frame=.07, h=.14)], mirror="y")
    gask = [grp("gasket", [rrect("o", .67, .71, .11, .03, .047, RUBBER), rrect("i", .60, .64, .08, .02, .1, RUBBER, mode="sub")])]
    bolts = [bolt("corner", [.385, .385, .055], r=.027, mirror="xy")]
    return ("Latched access hatch, mounts flat on a hull (back z=0). Square chamfered plate with four bolts, a gasketed rounded door in a shallow "
            "recess, hinged on the left, held by four pivoting claw clamps (two right, top, bottom), slot handle with a grip bar, a pressure gauge in the leaf.",
            [L("Hull", [plate, door, hinges], .45, .7), L("Frame", [clamps], .55, .7), L("Metal", [*bolts, gauge("gauge", [-.05, .05, .08], .095)], .35, 1), L("Rubber", gask, .9, 0), L("Accent", handle, .55, .2)])


def door_airlock():
    frame = grp("frame", [clip_plate("back", 1.30, 2.06, .08, .30, FRAME),
                          clip_plate("back_recess", 1.00, 1.76, .065, .19, HULL_D, at=(0, 0, -.01), mode="sub"),
                          clip_plate("rim", 1.30, 2.06, .12, .30, HULL, at=(0, 0, .065), bevel=.035),
                          clip_plate("opening", 1.00, 1.76, .3, .19, HULL_D, at=(0, 0, .07), mode="sub"),
                          box("split", [0, 1.03, .18], [.3, .4, .06], DARK, mode="seam", blend=.01)])
    pockets = grp("pockets", [box("inset", [0, 0, .15], [.76, 1.48, .09], HULL_D),
                              *[box("diag", [0, 0, .15], [.11, 2.2, .3], HULL_D, mode="sub", rotate=[0, 0, a]) for a in (28, -28)],
                              zc("hub_land", 0, .3, .25, HULL_D, mode="sub") | {"at": [0, -.10, .15]},
                              box("cross", [0, -.10, .15], [1, .10, .3], HULL_D, mode="sub")], mode="sub")
    leaf = grp("leaf", [clip_plate("slab", .96, 1.72, .08, .18, HULL_L, at=(0, 0, .06), bevel=.02), pockets])
    back_leaf = grp("back_leaf", [clip_plate("plain", .94, 1.70, .045, .18, HULL, at=(0, 0, .025)),
                                  box("panel", [0, .15, .02], [.62, 1.0, .03], DARK, mode="seam", blend=.012),
                                  box("strap", [-.44, .47, .02], [.14, .09, .03], HULL_D, round=.15, mirror="y")])
    window = grp("window", [clip_plate("bezel", .40, .36, .09, .09, HULL, at=(0, 0, .10)),
                            clip_plate("hole", .26, .22, .2, .05, DARK, at=(0, 0, .14), mode="sub")], at=[0, .45, 0])
    glass = [box("glass", [0, .45, .145], [.28, .24, .02], GLASS)]
    lock = [zc("housing", .11, .17, .16, HULL, round=.1) | {"at": [0, -.10, .14]},
            box("rod_h", [.27, -.10, .165], [.44, .05, .04], STEEL, round=.2),
            box("rod_v", [0, -.52, .165], [.05, .70, .04], STEEL, round=.2)]
    guides = [box("guide_h", [.36, -.10, .15], [.075, .11, .10], FRAME, round=.12),
              box("guide_v", [0, -.57, .15], [.11, .075, .10], FRAME, round=.12),
              grp("keep_side", [box("block", [.545, 0, .19], [.09, .17, .06], FRAME, round=.1), box("slot", [.50, 0, .175], [.07, .07, .045], DARK, mode="sub")], at=[0, -.10, 0]),
              grp("keep_sill", [box("block", [0, -.89, .19], [.17, .08, .06], FRAME, round=.1), box("slot", [0, -.85, .175], [.07, .07, .045], DARK, mode="sub")])]
    hinges = grp("hinges", [hinge("h", [-.53, .47, .215], leaf=.19, frame=.09, h=.27)], mirror="y")
    keypad = grp("keypad", [box("case", [0, 0, .19], [.11, .20, .03], FRAME, round=.12), box("screen", [0, .062, .206], [.08, .04, .008], DARK),
                            grp("keys", [box("key", [0, 0, .207], [.022, .022, .012], STEEL, round=.2)], at=[0, -.03, 0], repeat=lin(nx=3, ny=3, sx=.03, sy=.032))], at=[.575, .14, 0])
    lamp = [zc("lamp_ring", .18, .205, .048, "#fff0c0", round=.2) | {"at": [.575, .37, .1925]},
            zc("lamp", .2, .22, .03, "#fffbe6", round=.4) | {"at": [.575, .37, .21]}]
    acc = [wheel("handwheel", [0, -.10, .17], .17),
           zc("back_boss", .004, .03, .06, ACCENT, round=.2) | {"at": [.30, -.10, .017]},
           {"name": "back_lever", "brush": "cylinder", "from": [.30, -.10, .018], "to": [.08, -.10, .018], "radius": .018, "round": 1, "color": ACCENT, "blend": 0}]
    return ("Airlock door, mounts through a wall or hull (frame back on z=0), seen from both sides. Thick clipped rim, sunk pressure leaf with X ribs, "
            "thick-bezel window, two pin hinges, a centre hand wheel throwing rods into keepers (right and sill), status lamp and keypad on the frame, "
            "hazard stripe at the sill; a plain recessed leaf with a lever on the back.",
            [L("Hull", [frame, leaf, back_leaf, window, hinges, hazard("sill", [0, -.965, .183], .56, .055)], .45, .7), L("Frame", [*guides, keypad], .55, .7),
             L("Metal", lock, .35, 1), L("Glass", glass, .1, 0), L("Light", lamp, .4, 0), L("Accent", acc, .55, .2)])


def door_sliding_rail():
    W = 1.84
    def rail(n, y, sy):
        return grp(n, [box("beam", [0, 0, .08], [W, .17, .16], HULL), box("track", [0, -.085*sy, .095], [W+.1, .07, .07], DARK, mode="sub"),
                       box("back_groove", [0, 0, 0], [W+.1, .04, .03], DARK, mode="seam", blend=.012),
                       box("splice", [.30, 0, .16], [.014, .3, .05], DARK, mode="seam", blend=.008, mirror="x")], at=[0, y, 0])
    rails = [rail("rail_top", .84, 1), rail("rail_low", -.84, -1)]
    jamb = grp("jambs", [box("post", [-.86, 0, .08], [.16, 1.56, .16], HULL_D, round=.05),
                         box("post_r", [.86, 0, .08], [.14, 1.56, .16], HULL_D, round=.05)])
    cx = .34
    leaf = grp("leaf", [clip_plate("slab", .88, 1.50, .07, .06, HULL_L, at=(0, 0, .065), bevel=.015),
                        grp("panel_l", [clip_plate("p", .30, 1.24, .1, .10, HULL_D)], at=[-.20, 0, .095], mode="sub"),
                        grp("panel_r", [clip_plate("p", .30, 1.24, .1, .10, HULL_D)], at=[.20, 0, .095], mode="sub"),
                        clip_plate("back_panel", .66, 1.22, .04, .09, HULL_D, at=(0, 0, .045), mode="sub"),
                        box("stile", [0, 0, .12], [.075, 1.46, .035], HULL, round=.12),
                        box("chevron", [.20, -.20, .11], [.30, .16, .04], HULL, round=.08),
                        grp("window", [clip_plate("bezel", .27, .36, .06, .07, HULL, at=(0, 0, .085)),
                                       clip_plate("hole", .17, .26, .2, .045, DARK, at=(0, 0, .11), mode="sub")], at=[.20, .30, 0])], at=[cx, 0, 0])
    glass = [box("glass", [cx+.20, .30, .115], [.19, .28, .02], GLASS)]
    track = cyl("roller_track", [0, .775, .175], .019, 1.66, STEEL, axis="x")
    carriage = grp("carriages", [grp("c", [zc("wheel", .158, .195, .07, STEEL, round=.12) | {"at": [0, .862, .1765]},
                                           zc("groove", .16, .215, .032, HULL_D, round=.15) | {"at": [0, .862, .207]},
                                           box("strap", [0, .765, .212], [.065, .23, .022], FRAME, round=.1),
                                           box("foot", [0, .66, .17], [.12, .09, .10], FRAME, round=.1)], at=[x, 0, 0]) for x in (cx-.30, cx+.30)])
    shoes = grp("shoes", [box("shoe", [x, -.765, .095], [.12, .07, .05], FRAME, round=.1) for x in (cx-.30, cx+.30)])
    lock = [box("case", [cx-.37, 0, .145], [.09, .30, .05], FRAME, round=.1),
            box("bolt", [cx-.46, -.07, .14], [.12, .055, .03], STEEL, round=.2),
            zc("hub", .16, .19, .035, STEEL, round=.2) | {"at": [cx-.37, .05, .175]},
            box("keeper", [-.80, -.07, .14], [.08, .12, .08], FRAME, round=.1), box("slot", [-.75, -.07, .14], [.07, .065, .036], DARK, mode="sub")]
    stops = [cyl("stop", [-.755, .52, .12], .045, .07, RUBBER, axis="x", round=.25), cyl("stop_r", [.77, .52, .12], .03, .05, RUBBER, axis="x", round=.25)]
    pull = [cyl("rod", [cx-.23, 0, .185], .019, .34, STEEL, round=.3), zc("post", .11, .185, .016, STEEL) | {"at": [cx-.23, .14, .148]},
            zc("post2", .11, .185, .016, STEEL) | {"at": [cx-.23, -.14, .148]}]
    bolts = [bolt("ends", [.86, .875, .16], mirror="xy")]
    acc = [{"name": "lever", "brush": "cylinder", "from": [cx-.37, .05, .20], "to": [cx-.37, -.14, .20], "radius": .022, "round": 1, "color": ACCENT, "blend": 0},
           zc("cap", .18, .215, .03, ACCENT, round=.25) | {"at": [cx-.37, .05, .198]}]
    return ("Sliding door on rails, mounts flat on a wall or hull (back z=0), shown slid half open to the right. Two channel rails tied by thick end posts "
            "with rubber stops, a panelled leaf with one window hung on two grooved rollers running on a rod track, two guide shoes, a lever lock into a "
            "keeper on the left post, grab bar; plain relief on the back.",
            [L("Hull", [*rails, jamb, leaf], .45, .7), L("Frame", [carriage, shoes, *lock], .55, .7), L("Metal", [track, *pull, *bolts], .35, 1),
             L("Glass", glass, .1, 0), L("Rubber", stops, .9, 0), L("Accent", acc, .55, .2)])


# ---- docking standard ----
DR, DB, DT = .75, .50, .08


def dock_face(n, z, out):
    """One end flange of the docking standard, its flat face at z, looking along out (+1 / -1)."""
    zz = lambda a, b: sorted([z-out*a, z-out*b])
    return grp(n, [zring("flange", *zz(0, DT), DR, DB, HULL_L),
                   zc("gasket_seat", *zz(-.02, .03), .55, DARK, mode="sub"),
                   grp("holes", [zc("hole", *zz(-.02, .02), .022, DARK)], mode="sub", repeat=rad(12, .68, "z")),
                   grp("heads", [zc("head", *zz(DT-.005, DT+.022), .022, STEEL, round=.2)], repeat=rad(12, .68, "z"))])


def dock_gasket(n, z, out):
    return zring(n, *sorted([z-out*.006, z-out*.032]), .55, .515, RUBBER)


def collar_docking_deep(opened=8):
    D = .70
    barrel = grp("barrel", [zring("tube", .06, D-.06, .65, .54, HULL), zring("waist", .24, .46, .70, .60, HULL_L),
                            box("pocket", [0, .72, .35], [.30, .12, .15], HULL_D, mode="sub", repeat=None),
                            zc("seam_a", .15, .165, .9, DARK, mode="seam", blend=.01), zc("seam_b", .535, .55, .9, DARK, mode="seam", blend=.01),
                            zring("step_a", .17, .23, .56, .515, HULL_D), zring("step_b", .47, .53, .56, .515, HULL_D)])
    barrel["children"][2] = grp("pockets", [box("pocket", [0, 0, .35], [.24, .08, .15], HULL_D)], mode="sub", repeat=rad(6, .71, "z"))
    ports = grp("ports", [grp("plate", [box("p", [0, 0, .35], [.18, .03, .11], HULL_D, round=.1),
                                        box("slot", [0, .015, .35], [.10, .03, .035], DARK, mode="sub")], repeat=rad(6, .66, "z"))])
    # clamp: local +y is outward
    clamp = grp("clamps", [grp("clamp", [box("saddle", [0, -.06, .40], [.24, .09, .34], FRAME, round=.08),
                                         box("cheek", [.12, .015, .59], [.04, .10, .13], FRAME, round=.12, mirror="x"),
                                         cyl("pin", [0, .032, .60], .022, .31, STEEL, axis="x", round=.2),
                                         grp("claw", [box("arm", [0, .006, .075], [.20, .05, .27], HULL_L, round=.12),
                                                      box("tooth", [0, -.035, .20], [.20, .065, .04], HULL_L, round=.12)], at=[0, .035, .60], rotate=[-opened, 0, 0]),
                                         zc("ram", .24, .42, .036, HULL_D, round=.2) | {"at": [0, .025, .33]},
                                         zc("rod", .40, .56, .022, STEEL) | {"at": [0, .028, .48]},
                                         box("gland", [0, -.005, .245], [.09, .08, .05], FRAME, round=.15)],
                             repeat=rad(6, .76, "z"))])
    gask = [dock_gasket("gasket_back", 0, -1), dock_gasket("gasket_front", D, 1)]
    marks = grp("marks", [grp("m", [box("mark", [0, 0, .35], [.14, .02, .045], ACCENT)], repeat=rad(6, .703, "z"))], rotate=[0, 0, 30])
    return ("Deep docking collar, back face on z=0, reaching out along +z. Both ends are the docking standard flange (OD 1.50, bore 1.00, 12 holes on "
            "1.36, flat face, sunk gasket). Stepped tube with a raised waist and two inner stop rings; six short wide pivot claws, each with its own ram, shown 8 degrees open; closed they hook behind the mating flange.",
            [L("Hull", [dock_face("face_back", 0, -1), dock_face("face_front", D, 1), barrel], .45, .7), L("Frame", [clamp, ports], .55, .7),
             L("Rubber", gask, .9, 0), L("Accent", [marks], .55, .2)])


def ring_docking_slim():
    D = .28
    core = grp("core", [zring("tube", .06, D-.06, .66, .53, HULL), zring("waist", .12, .16, .70, .60, FRAME),
                        zring("step", .11, .17, .55, .515, HULL_D),
                        grp("slots", [box("slot", [0, 0, .14], [.16, .06, .09], DARK)], mode="sub", repeat=rad(18, .53, "z"))])
    lugs = grp("lugs", [grp("turn", [grp("lug", [box("block", [0, 0, .14], [.24, .15, .27], HULL, round=.06),
                                                 box("chamfer", [.14, .075, .14], [.09, .09, .5], HULL, mode="sub", rotate=[0, 0, 45]),
                                                 box("chamfer2", [-.14, .075, .14], [.09, .09, .5], HULL, mode="sub", rotate=[0, 0, 45]),
                                                 box("window", [0, .075, .14], [.11, .06, .13], HULL_D, mode="sub", round=.1),
                                                 box("line", [0, .075, .045], [.4, .03, .012], DARK, mode="seam", blend=.008),
                                                 cyl("striker", [0, .05, .14], .022, .08, STEEL, axis="x", round=.2)], repeat=rad(6, .745, "z"))],
                             rotate=[0, 0, 30])])
    gask = [dock_gasket("gasket_back", 0, -1), dock_gasket("gasket_front", D, 1)]
    vents = grp("vents", [grp("vent", [box("block", [0, -.005, .14], [.24, .06, .11], HULL_L, round=.08),
                                       grp("slots", [box("slot", [0, .03, .14], [.02, .04, .075], DARK)], mode="sub", repeat=lin(nx=4, sx=.048))],
                             repeat=rad(6, .685, "z"))])
    marks = grp("marks", [box("mark", [0, 0, .095], [.20, .014, .016], ACCENT)], repeat=rad(6, .711, "z"))
    return ("Slim docking ring, back face on z=0. The docking standard flange on both ends (OD 1.50, bore 1.00, 12 holes on 1.36, flat face, sunk "
            "gasket), a short slotted core with an inner step, six chamfered latch lugs with strikers that sit between the collar's claws, a small louvred vent between each pair.",
            [L("Hull", [dock_face("face_back", 0, -1), dock_face("face_front", D, 1), core, lugs, vents], .45, .7), L("Rubber", gask, .9, 0), L("Accent", [marks], .55, .2)])


def mated():
    """Collar, claws closed, with the slim ring on its front face: _scratch/jp/dock21.png."""
    _, a = collar_docking_deep(0); _, b = ring_docking_slim()
    layers = {l["name"]: l for l in a}
    for l in b:
        layers.setdefault(l["name"], dict(l, shapes=[]))["shapes"].append(grp("ring_" + l["name"], l["shapes"], at=[0, 0, .70]))
    out = DIR.parents[2] / "_scratch/jp"; out.mkdir(exist_ok=True)
    json.dump(clean({"about": "mate check", "layers": list(layers.values())}), open(out / "dock21.json", "w"))
    geode = os.environ["GEODE_EXE"]
    subprocess.run([geode, "--build", str(out / "dock21.json"), str(out / "dock21.sdf")], check=True)
    subprocess.run([geode, "--preview", str(out / "dock21.sdf"), str(out / "dock21.png"), "--color", "--view", "iso,side", "--size", "900", "--zoom", "0.85"], check=True)


if __name__ == "__main__":
    types = {f.__name__: f for f in (hatch_round, hatch_octagon, hatch_square_latched, door_airlock, door_sliding_rail, collar_docking_deep, ring_docking_slim)}
    if sys.argv[1:] == ["mated"]: sys.exit(mated())
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
