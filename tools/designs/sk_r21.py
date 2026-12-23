"""Form-rule rework of batch 21 (copy of sk_21.py): cast frames and leaves, no decals. Batch 21, scifi_kitbash hatches. Usage: python tools/designs/sk_r21.py [type ...]  (writes the next candidate of each).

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
from sk_r14 import seams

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



def soft(sh, r):
    """Round the corners of a clip_plate (the clip cut gets a radius)."""
    sh["children"][1]["blend"] = r
    return sh


def cast(n, kids, b=.012, **k):
    """One piece of material: every added child after the first grows out of what is before it with a fillet `b`."""
    for s in kids[1:]:
        if s.get("mode") is None and not s.get("blend"): s["blend"] = b
    return grp(n, kids, **k)


def knuckles(x, y, z, h, **k):
    """One hinge knuckle (axis y), part of a casting."""
    return cyl("knuckle", [x, y, z], .034, h, HULL_L, round=.1, **k)


def pin(n, at, length, r=.016, **k):
    """Separate hinge pin along y with a head on each end."""
    return grp(n, [cyl("shank", [0, 0, 0], r, length, STEEL, round=.1),
                   cyl("head", [0, length/2, 0], r*1.5, .016, STEEL, round=.2, mirror="y")], at=at, **k)


def hatch_round():
    ang = (0, 62, -62)
    frame = cast("frame", [zring("base", 0, .07, .62, .47, HULL), zring("rim", .06, .13, .575, .485, HULL_L),
                           grp("lugs", [box("web", [-.535, .25, .12], [.085, .055, .09], HULL_L, round=.2),
                                        knuckles(-.535, .25, .19, .055)], mirror="y", blend=.012),
                           *[grp(f"keeper{i}", [box("block", [.548, 0, .165], [.075, .14, .09], HULL_L, round=.15)], rotate=[0, 0, a], blend=.012) for i, a in enumerate(ang)],
                           *[grp(f"slot{i}", [box("slot", [.525, 0, .195], [.09, .085, .04], DARK)], rotate=[0, 0, a], mode="sub") for i, a in enumerate(ang)],
                           zring("seal_groove", .116, .16, .548, .515, DARK, mode="sub")], 0)
    dome = [[.47, .10], [.45, .145], [.39, .19], [.29, .235], [.16, .262], [0, .272]]
    leaf = cast("leaf", [zc("skirt", .02, .115, .47, HULL, round=.05), zl("dome", dome, HULL) | {"blend": .006},
                         grp("ribs", [zl("shell", [[r, z+.018] for r, z in dome], HULL),
                                      grp("strips", [box("strip", [0, 0, .2], [.82, .05, .3], HULL, rotate=[0, 0, a]) for a in (30, 90, 150)], mode="intersect")], blend=.012),
                         zc("boss", .23, .295, .12, HULL, round=.1),
                         grp("arms", [box("arm", [-.435, .17, .188], [.20, .075, .045], HULL, round=.25), knuckles(-.535, .17, .19, .10)], mirror="y", blend=.014),
                         *[grp(f"guide{i}", [box("guide", [.385, 0, .19], [.06, .12, .065], HULL, round=.2)], rotate=[0, 0, a], blend=.012) for i, a in enumerate(ang)]])
    dogs = grp("dogs", [grp(f"dog{i}", [box("tongue", [.45, 0, .197], [.21, .072, .032], STEEL, round=.12)], rotate=[0, 0, a]) for i, a in enumerate(ang)])
    gask = [zring("gasket", .05, .08, .488, .465, RUBBER), zring("seal", .11, .124, .545, .518, RUBBER)]
    bolts = [grp("bolts", [zc("nut", .065, .09, .018, STEEL, round=.2)], repeat=rad(16, .598, "z"))]
    return ("Round pressure hatch, mounts flat on a hull (back z=0). One cast ring with a stepped rim, a seal in its groove, three keepers and two hinge "
            "lugs grown from it; one pressed domed door with six ribs, a hub and two hinge arms; hinge pin, three dogs and the centre hand wheel are separate.",
            [L("Hull", [frame, leaf], .45, .7), L("Metal", [dogs, pin("pin", [-.535, 0, .19], .60, .018), *bolts], .35, 1), L("Rubber", gask, .9, 0),
             L("Accent", [wheel("lock", [0, 0, .29], .14)], .55, .2)])


def hatch_octagon():
    ys = (.24, -.24)
    frame = cast("frame", [soft(clip_plate("outer", 1.30, 1.30, .09, .30, HULL, bevel=.02), .03),
                           grp("lip", [soft(clip_plate("o", 1.15, 1.15, .11, .245, HULL), .025),
                                       soft(clip_plate("i", 1.04, 1.04, .2, .20, HULL, at=(0, 0, -.01), mode="sub"), .045)], blend=.008),
                           soft(clip_plate("opening", 1.04, 1.04, .2, .20, HULL_D, at=(0, 0, .035), mode="sub"), .045),
                           grp("groove", [soft(clip_plate("o", 1.11, 1.11, .08, .23, DARK, at=(0, 0, .098)), .025),
                                          soft(clip_plate("i", 1.08, 1.08, .2, .217, DARK, at=(0, 0, .05), mode="sub"), .025)], mode="sub"),
                           *[grp(f"ear{i}", [box("strap", [.585, 0, .108], [.10, .16, .034], HULL_L, round=.2),
                                             grp("k", [knuckles(.525, .061, .135, .045)], mirror="y")], at=[0, y, 0], mirror="x", blend=.012) for i, y in enumerate(ys)]], 0)
    pockets = grp("pockets", [box("inset", [.255, 0, .115], [.37, .86, .11], HULL_D, round=.2),
                              *[box("diag", [.255, 0, .12], [.085, 1.3, .3], HULL_D, mode="sub", rotate=[0, 0, a], blend=.03) for a in (23, -23)]], mode="sub", blend=.008)
    leaf = grp("leaves", [cast("leaf", [soft(clip_plate("plate", 1.02, 1.02, .075, .19, HULL_L, at=(0, 0, .025)), .03),
                                        box("half", [.3, 0, .06], [.588, 1.2, .2], HULL_L, mode="intersect"), pockets,
                                        *[grp(f"ear{i}", [box("strap", [.45, 0, .105], [.14, .085, .05], HULL_L, round=.25),
                                                          knuckles(.525, 0, .135, .07)], at=[0, y, 0], blend=.014) for i, y in enumerate(ys)],
                                        box("grab_boss", [.29, .165, .105], [.07, .07, .05], HULL_L, round=.3),
                                        box("grab_boss2", [.29, -.165, .105], [.07, .07, .05], HULL_L, round=.3)])], mirror="x")
    keeper = cast("keeper", [box("block", [-.11, 0, .11], [.075, .14, .06], HULL_L, round=.2), box("slot", [-.085, 0, .122], [.06, .05, .032], DARK, mode="sub")])
    leaf["children"][0]["children"] += []
    grabs = grp("grabs", [grp("bar", [cyl("rod", [0, 0, .165], .022, .40, STEEL, round=.3),
                                      cyl("post", [0, .165, .145], .017, .045, STEEL, axis="z"), cyl("post2", [0, -.165, .145], .017, .045, STEEL, axis="z")], at=[.29, 0, 0])], mirror="x")
    pins = grp("pins", [pin(f"pin{i}", [.525, y, .135], .19) for i, y in enumerate(ys)], mirror="x")
    bar = box("bolt", [-.02, 0, .122], [.20, .045, .03], STEEL, round=.15)
    lever = [zc("hub", .095, .17, .048, ACCENT, round=.2) | {"at": [.07, 0, .1325]},
             {"name": "lever", "brush": "cylinder", "from": [.07, 0, .162], "to": [.07, -.21, .162], "radius": .022, "round": 1, "color": ACCENT, "blend": 0}]
    bolts = [bolt("corner", [.42, .575, .09], mirror="xy"), bolt("corner2", [.575, .42, .09], mirror="xy")]
    return ("Octagonal cargo hatch, mounts flat on a hull (back z=0). One cast frame with rounded corners, a stepped lip with a seal groove and hinge "
            "knuckles; two pressed leaves, each in one piece with X ribs, hinge bosses and grab-bar bosses; pins, grab bars, the flat bolt and lever are separate.",
            [L("Hull", [frame, leaf, keeper], .45, .7), L("Metal", [grabs, pins, bar, *bolts], .35, 1),
             L("Rubber", [grp("seal", [soft(clip_plate("o", 1.106, 1.106, .01, .228, RUBBER, at=(0, 0, .096)), .025),
                                       soft(clip_plate("i", 1.084, 1.084, .1, .219, RUBBER, at=(0, 0, .05), mode="sub"), .025)])], .9, 0),
             L("Accent", lever, .55, .2)])


def scaled(sh, f):
    """Grow a part in plan (x, y) by f."""
    sh = dict(sh, at=[sh["at"][0]*f, sh["at"][1]*f, sh["at"][2]])
    if "size" in sh:
        sz, ax = list(sh["size"]), sh.get("axis")
        sh["size"] = [sz[0]*f, sz[1]*(1 if ax == "z" else f), sz[2]*(f if ax == "z" else 1)]
    if "children" in sh: sh["children"] = [scaled(c, f) for c in sh["children"]]
    return sh


def hatch_square_latched():
    def turned(n, at, a, kids, **k):
        return scaled(grp(n, kids, rotate=[0, 0, a]), 4/3) | {"at": at} | k
    spots = (("right", [.318, .19, 0], 180, "y"), ("top", [0, .323, 0], -90, "y"))
    def lug(): return [box("foot", [-.075, 0, .06], [.07, .11, .04], HULL_L, round=.2),
                       box("cheek", [-.06, .04, .085], [.055, .024, .06], HULL_L, round=.25),
                       box("cheek2", [-.06, -.04, .085], [.055, .024, .06], HULL_L, round=.25)]
    def claw(): return [cyl("pin", [-.06, 0, .10], .015, .125, STEEL, round=.2),
                        box("claw", [-.015, 0, .105], [.12, .055, .028], STEEL, round=.15),
                        box("nose", [.035, 0, .092], [.028, .055, .028], STEEL, round=.15)]
    plate = cast("plate", [soft(clip_plate("base", .92, .92, .055, .05, HULL, bevel=.012), .015),
                           rrect("lip", .75, .77, .14, .045, .072, HULL) | {"blend": .006},
                           rrect("recess", .69, .73, .12, .035, .2, HULL_D, mode="sub"),
                           *[grp(n + "_lugs", [turned("lug", at, a, lug())], mirror=m, blend=.01) for n, at, a, m in spots],
                           grp("hinge_lugs", [box("web", [-.385, y, .072], [.07, .042, .045], HULL_L, round=.25) for y in (.043, -.043)]
                                             + [knuckles(-.34, y, .10, .042) for y in (.047, -.047)], at=[0, .19, 0], mirror="y", blend=.01)], 0)
    door = cast("door", [rrect("leaf", .63, .67, .095, .02, .085, HULL_L), rrect("panel", .49, .53, .07, .068, .12, HULL_L, mode="sub", blend=.008),
                         zc("gauge_boss", .06, .092, .125, HULL_L, round=.1) | {"at": [-.05, .05, .076]},
                         box("rib_up", [-.05, .22, .075], [.042, .22, .03], HULL_L, round=.3),
                         box("rib_down", [-.05, -.16, .075], [.042, .30, .03], HULL_L, round=.3),
                         box("rib_left", [-.19, .05, .075], [.16, .042, .03], HULL_L, round=.3),
                         box("pocket", [.20, 0, .085], [.085, .20, .06], HULL_D, mode="sub", round=.08, blend=.006),
                         grp("ears", [box("boss", [-.27, 0, .09], [.09, .07, .03], HULL_L, round=.3), box("strap", [-.31, 0, .095], [.07, .048, .028], HULL_L, round=.25),
                                      knuckles(-.34, 0, .10, .048)], at=[0, .19, 0], mirror="y", blend=.01)], .012)
    handle = [box("grip", [.20, 0, .079], [.028, .19, .022], ACCENT, round=.3)]
    clamps = [grp(n + "_claws", [turned("claw", at, a, claw())], mirror=m) for n, at, a, m in spots]
    pins = grp("pins", [pin("pin", [-.34, .19, .10], .16, .014)], mirror="y")
    gask = [grp("gasket", [rrect("o", .67, .71, .11, .03, .047, RUBBER), rrect("i", .60, .64, .08, .02, .1, RUBBER, mode="sub")])]
    bolts = [bolt("corner", [.385, .385, .055], r=.027, mirror="xy")]
    dial = gauge("gauge", [-.05, .05, .09], .095)
    dial["children"][2]["color"] = DARK
    return ("Latched access hatch, mounts flat on a hull (back z=0). One cast plate with a stepped rim round the sealed recess, clamp lugs and hinge "
            "knuckles grown from it; a pressed rounded door in one piece with a gauge boss, three ribs and hinge ears; claws, pins, gauge and grip are separate.",
            [L("Hull", [plate, door], .45, .7), L("Metal", [*clamps, pins, *bolts, dial], .35, 1), L("Rubber", gask, .9, 0), L("Accent", handle, .55, .2)])


def door_airlock():
    def oct8(n, w, h, d, ch, c, r, **k): return soft(clip_plate(n, w, h, d, ch, c, **k), r)
    def seal(n, z0, d, c, grow=0, **k):
        return grp(n, [oct8("o", 1.14+grow, 1.90+grow, d, .247, c, .03, at=(0, 0, z0)),
                       oct8("i", 1.09-grow, 1.85-grow, .3, .232, c, .03, at=(0, 0, z0-.1), mode="sub")], **k)
    frame = cast("frame", [oct8("back", 1.30, 2.06, .08, .30, HULL, .03),
                           oct8("rim", 1.30, 2.06, .10, .30, HULL, .03, at=(0, 0, .065), bevel=.02),
                           oct8("lip", 1.19, 1.95, .12, .265, HULL, .025, at=(0, 0, .065)) | {"blend": .006},
                           oct8("opening", 1.00, 1.76, .3, .19, HULL_D, .045, at=(0, 0, .07), mode="sub"),
                           oct8("back_recess", 1.00, 1.76, .085, .19, HULL_D, .045, at=(0, 0, -.01), mode="sub"),
                           seal("groove", .173, .05, DARK, .004, mode="sub"),
                           box("keep_side", [.548, -.10, .19], [.095, .17, .06], HULL_L, round=.2),
                           box("keep_sill", [0, -.89, .19], [.17, .085, .06], HULL_L, round=.2),
                           box("slot_side", [.50, -.10, .175], [.07, .07, .045], DARK, mode="sub"),
                           box("slot_sill", [0, -.85, .175], [.07, .07, .045], DARK, mode="sub"),
                           cyl("lamp_seat", [.575, .37, .185], .05, .034, HULL_L, axis="z", round=.2),
                           grp("ears", [box("strap", [-.585, 0, .19], [.09, .25, .03], HULL_L, round=.25),
                                        grp("k", [knuckles(-.53, .097, .215, .072)], mirror="y")], at=[0, .47, 0], mirror="y", blend=.012)], 0)
    pockets = grp("pockets", [box("inset", [0, 0, .15], [.76, 1.48, .09], HULL_D, round=.2),
                              *[box("diag", [0, 0, .15], [.12, 2.2, .3], HULL_D, mode="sub", rotate=[0, 0, a], blend=.035) for a in (28, -28)],
                              box("cross", [0, -.10, .15], [1, .11, .3], HULL_D, mode="sub", blend=.035)], mode="sub", blend=.008)
    leaf = cast("leaf", [oct8("slab", .96, 1.72, .08, .18, HULL_L, .03, at=(0, 0, .06), bevel=.015), pockets,
                         zc("hub", .11, .16, .22, HULL_L, round=.1) | {"at": [0, -.10, .135]},
                         oct8("bezel", .42, .38, .09, .09, HULL_L, .025, at=(0, .45, .10)),
                         oct8("hole", .26, .22, .2, .05, DARK, .015, at=(0, .45, .14), mode="sub"),
                         box("guide_h", [.36, -.10, .145], [.08, .12, .09], HULL_L, round=.2),
                         box("guide_v", [0, -.57, .145], [.12, .08, .09], HULL_L, round=.2),
                         grp("ears", [box("boss", [-.40, 0, .165], [.11, .15, .09], HULL_L, round=.25),
                                      box("strap", [-.46, 0, .208], [.15, .12, .03], HULL_L, round=.25),
                                      knuckles(-.53, 0, .215, .118)], at=[0, .47, 0], mirror="y", blend=.012)])
    back_leaf = cast("back_leaf", [oct8("plain", .94, 1.70, .045, .18, HULL, .03, at=(0, 0, .025)),
                                   seams("cover", [box("main", [0, .2, .02], [.60, .86, .03], DARK, round=.3),
                                                   box("notch", [.28, .42, .02], [.24, .24, .03], DARK, mode="sub", round=.3),
                                                   box("tab", [-.06, -.26, .02], [.34, .20, .03], DARK, round=.3, blend=.02)])])
    glass = [box("glass", [0, .45, .145], [.28, .24, .02], GLASS), box("screen", [.575, .202, .204], [.078, .038, .006], GLASS)]
    lock = [zc("cap", .15, .175, .15, STEEL, round=.15) | {"at": [0, -.10, .162]},
            box("rod_h", [.27, -.10, .175], [.44, .05, .04], STEEL, round=.3),
            box("rod_v", [0, -.52, .175], [.05, .70, .04], STEEL, round=.3),
            grp("pins", [pin("pin", [-.53, .47, .215], .31)], mirror="y")]
    keypad = grp("keypad", [box("case", [0, 0, .195], [.11, .21, .03], FRAME, round=.15), box("well", [0, .062, .213], [.085, .045, .016], DARK, mode="sub"),
                            grp("keys", [box("key", [0, 0, .212], [.022, .022, .012], STEEL, round=.2)], at=[0, -.03, 0], repeat=lin(nx=3, ny=3, sx=.03, sy=.032))], at=[.575, .14, 0])
    lamp = [zc("lamp_ring", .2, .215, .04, "#fff0c0", round=.2) | {"at": [.575, .37, .2075]},
            zc("lamp", .21, .228, .026, "#fffbe6", round=.4) | {"at": [.575, .37, .219]}]
    acc = [wheel("handwheel", [0, -.10, .175], .17),
           zc("back_boss", .004, .03, .06, ACCENT, round=.2) | {"at": [.30, -.10, .017]},
           {"name": "back_lever", "brush": "cylinder", "from": [.30, -.10, .018], "to": [.08, -.10, .018], "radius": .018, "round": 1, "color": ACCENT, "blend": 0}]
    return ("Airlock door, mounts through a wall or hull (frame back on z=0), seen from both sides. One cast frame with rounded corners, a stepped rim "
            "with a seal groove, keepers, lamp seat and hinge knuckles; one pressed leaf with X ribs, hub, window bezel, rod guides and hinge bosses; "
            "pins, hand wheel, rods and keypad are separate; a plain leaf with a service cover and lever on the back.",
            [L("Hull", [frame, leaf, back_leaf], .45, .7), L("Frame", [keypad], .55, .7), L("Metal", lock, .35, 1), L("Glass", glass, .1, 0),
             L("Rubber", [seal("seal", .171, .009, RUBBER)], .9, 0), L("Light", lamp, .4, 0), L("Accent", acc, .55, .2)])


def door_sliding_rail():
    W = 1.84
    def rail(n, y, sy):
        return grp(n, [box("beam", [0, 0, .08], [W, .17, .16], HULL, round=.1), box("track", [0, -.085*sy, .095], [W+.1, .07, .07], DARK, mode="sub", blend=.008)], at=[0, y, 0])
    frame = cast("frame", [rail("rail_top", .84, 1), rail("rail_low", -.84, -1),
                           box("post", [-.86, 0, .08], [.16, 1.58, .16], HULL, round=.1),
                           box("post_r", [.86, 0, .08], [.14, 1.58, .16], HULL, round=.1),
                           box("keeper", [-.80, -.07, .14], [.08, .13, .08], HULL_L, round=.2),
                           box("slot", [-.75, -.07, .14], [.07, .065, .036], DARK, mode="sub"),
                           box("seal_groove", [-.885, 0, .16], [.028, 1.40, .03], DARK, mode="sub", round=.3)], .018)
    cx = .34
    def oct8(n, w, h, d, ch, c, r, **k): return soft(clip_plate(n, w, h, d, ch, c, **k), r)
    leaf = cast("leaf", [oct8("slab", .88, 1.50, .07, .06, HULL_L, .02, at=(0, 0, .065), bevel=.012),
                         grp("panel_l", [oct8("p", .30, 1.24, .1, .10, HULL_D, .03)], at=[-.20, 0, .095], mode="sub", blend=.008),
                         grp("panel_r", [oct8("p", .30, 1.24, .1, .10, HULL_D, .03)], at=[.20, 0, .095], mode="sub", blend=.008),
                         oct8("back_panel", .66, 1.22, .04, .09, HULL_D, .03, at=(0, 0, .045), mode="sub"),
                         box("stile", [0, 0, .12], [.075, 1.46, .035], HULL_L, round=.2),
                         box("rib_l", [-.20, -.20, .11], [.33, .10, .04], HULL_L, round=.2),
                         box("rib_r", [.20, -.20, .11], [.33, .16, .04], HULL_L, round=.2),
                         oct8("bezel", .27, .36, .06, .07, HULL_L, .02, at=(.20, .30, .085)),
                         oct8("hole", .17, .26, .2, .045, DARK, .012, at=(.20, .30, .11), mode="sub"),
                         box("lock_boss", [-.37, 0, .135], [.095, .31, .06], HULL_L, round=.25),
                         *[box(f"foot{i}", [x, .665, .155], [.13, .11, .12], HULL_L, round=.25) for i, x in enumerate((-.30, .30))],
                         *[box(f"shoe{i}", [x, -.765, .095], [.12, .075, .055], HULL_L, round=.25) for i, x in enumerate((-.30, .30))]], at=[cx, 0, 0])
    glass = [box("glass", [cx+.20, .30, .115], [.19, .28, .02], GLASS)]
    track = cyl("roller_track", [0, .775, .175], .019, 1.66, STEEL, axis="x")
    carriage = grp("carriages", [grp(f"c{i}", [zc("wheel", .158, .195, .07, STEEL, round=.12) | {"at": [0, .862, .1765]},
                                               zc("groove", .16, .215, .032, HULL_D, round=.15) | {"at": [0, .862, .207]},
                                               box("strap", [0, .765, .222], [.065, .23, .022], FRAME, round=.15),
                                               *[zc(f"nut{j}", .22, .242, .016, STEEL, round=.2) | {"at": [0, y, .236]} for j, y in enumerate((.70, .64))]],
                                     at=[x, 0, 0]) for i, x in enumerate((cx-.30, cx+.30))])
    lock = [box("bolt", [cx-.46, -.07, .15], [.12, .055, .03], STEEL, round=.2),
            zc("hub", .16, .19, .035, STEEL, round=.2) | {"at": [cx-.37, .05, .175]}]
    stops = [cyl("stop", [-.755, .52, .12], .045, .07, RUBBER, axis="x", round=.25), cyl("stop_r", [.77, .52, .12], .03, .05, RUBBER, axis="x", round=.25),
             box("seal", [-.885, 0, .148], [.02, 1.38, .014], RUBBER, round=.3)]
    pull = [cyl("rod", [cx-.23, 0, .19], .019, .34, STEEL, round=.3), zc("post", .11, .19, .016, STEEL) | {"at": [cx-.23, .14, .15]},
            zc("post2", .11, .19, .016, STEEL) | {"at": [cx-.23, -.14, .15]}]
    bolts = [bolt("ends", [.86, .875, .16], mirror="xy")]
    acc = [{"name": "lever", "brush": "cylinder", "from": [cx-.37, .05, .20], "to": [cx-.37, -.14, .20], "radius": .022, "round": 1, "color": ACCENT, "blend": 0},
           zc("cap", .18, .215, .03, ACCENT, round=.25) | {"at": [cx-.37, .05, .198]}]
    return ("Sliding door on rails, mounts flat on a wall or hull (back z=0), shown slid half open to the right. One welded and cast frame of two channel "
            "rails and end posts with keeper and seal groove; one pressed leaf with ribs, window bezel, lock boss, hanger feet and guide shoes; rollers, "
            "track, straps, lever and grab bar are separate.",
            [L("Hull", [frame, leaf], .45, .7), L("Frame", [carriage], .55, .7), L("Metal", [track, *pull, *bolts, *lock], .35, 1),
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
    body = cast("casting", [dock_face("face_back", 0, -1), dock_face("face_front", D, 1),
                            zring("tube", .06, D-.06, .65, .54, HULL), zring("waist", .24, .46, .70, .60, HULL) | {"blend": .008},
                            zring("step_a", .17, .23, .56, .515, HULL_D) | {"blend": .006}, zring("step_b", .47, .53, .56, .515, HULL_D) | {"blend": .006},
                            # two stiffening ribs between each pair of claws
                            grp("ribs", [grp("pair", [box("rib", [.085, .675, D/2], [.045, .09, D-.12], HULL, round=.2, mirror="x")], repeat=rad(6, 0, "z"))],
                                rotate=[0, 0, 30], blend=.012),
                            # cheeks, saddle and ram gland of each claw
                            grp("seats", [grp("seat", [box("saddle", [0, -.07, .40], [.23, .09, .32], HULL_L, round=.12),
                                                       box("cheek", [.12, .005, .59], [.045, .12, .12], HULL_L, round=.2, mirror="x"),
                                                       box("gland", [0, -.02, .245], [.10, .085, .055], HULL_L, round=.2, blend=.008)],
                                               repeat=rad(6, .76, "z"))], blend=.012)], .012)
    # claw: local +y is outward
    clamp = grp("clamps", [grp("clamp", [cyl("pin", [0, .032, .60], .022, .32, STEEL, axis="x", round=.2),
                                         grp("claw", [box("arm", [0, .006, .075], [.195, .05, .27], HULL_L, round=.2),
                                                      box("tooth", [0, -.035, .20], [.195, .065, .045], HULL_L, round=.12, blend=.012)], at=[0, .035, .60], rotate=[-opened, 0, 0]),
                                         zc("ram", .24, .42, .036, HULL_D, round=.2) | {"at": [0, .025, .33]},
                                         zc("rod", .40, .56, .022, STEEL) | {"at": [0, .028, .48]}],
                             repeat=rad(6, .76, "z"))])
    gask = [dock_gasket("gasket_back", 0, -1), dock_gasket("gasket_front", D, 1)]
    return ("Deep docking collar, back face on z=0, reaching out along +z. Both ends are the docking standard flange (OD 1.50, bore 1.00, 12 holes on "
            "1.36, flat face, sunk gasket). One casting: flanges, stepped tube with a raised waist, two stop rings, paired stiffening ribs and six claw "
            "seats; six pivot claws with pins and rams are separate, shown 8 degrees open; closed they hook behind the mating flange.",
            [L("Hull", [body, clamp], .45, .7), L("Rubber", gask, .9, 0)])


def ring_docking_slim():
    D = .28
    lugs = grp("lugs", [grp("turn", [grp("lug", [box("block", [0, 0, .14], [.24, .15, .24], HULL, round=.1),
                                                 box("chamfer", [.14, .075, .14], [.09, .09, .5], HULL, mode="sub", rotate=[0, 0, 45]),
                                                 box("chamfer2", [-.14, .075, .14], [.09, .09, .5], HULL, mode="sub", rotate=[0, 0, 45]),
                                                 box("window", [0, .075, .14], [.11, .06, .13], HULL_D, mode="sub", round=.2),
                                                 ], repeat=rad(6, .745, "z"))], rotate=[0, 0, 30])], blend=.014)
    vents = grp("vents", [grp("vent", [box("block", [0, -.005, .14], [.24, .06, .13], HULL, round=.2),
                                       grp("slots", [box("slot", [0, .03, .14], [.022, .045, .08], DARK, round=.3)], mode="sub", repeat=lin(nx=4, sx=.048))],
                             repeat=rad(6, .685, "z"))], blend=.012)
    body = cast("casting", [dock_face("face_back", 0, -1), dock_face("face_front", D, 1),
                            zring("tube", .06, D-.06, .66, .53, HULL), zring("step", .11, .17, .55, .515, HULL_D) | {"blend": .006},
                            grp("slots", [box("slot", [0, 0, .14], [.16, .06, .09], DARK, round=.3)], mode="sub", repeat=rad(18, .53, "z"), blend=.008),
                            lugs, vents], .012)
    strikers = grp("strikers", [grp("turn", [grp("six", [cyl("striker", [0, .05, .14], .022, .10, STEEL, axis="x", round=.2)], repeat=rad(6, .745, "z"))], rotate=[0, 0, 30])])
    gask = [dock_gasket("gasket_back", 0, -1), dock_gasket("gasket_front", D, 1)]
    return ("Slim docking ring, back face on z=0. The docking standard flange on both ends (OD 1.50, bore 1.00, 12 holes on 1.36, flat face, sunk "
            "gasket). One casting: flanges, short slotted core with an inner step, six chamfered latch lugs and a louvred vent boss between each pair; "
            "the striker pins that sit between the collar's claws are separate.",
            [L("Hull", [body], .45, .7), L("Metal", [strikers], .35, 1), L("Rubber", gask, .9, 0)])


def mated():
    """Collar, claws closed, with the slim ring on its front face: _scratch/jp/dockr21.png."""
    _, a = collar_docking_deep(0); _, b = ring_docking_slim()
    layers = {l["name"]: l for l in a}
    for l in b:
        layers.setdefault(l["name"], dict(l, shapes=[]))["shapes"].append(grp("ring_" + l["name"], l["shapes"], at=[0, 0, .70]))
    out = DIR.parents[2] / "_scratch/jp"; out.mkdir(exist_ok=True)
    json.dump(clean({"about": "mate check", "layers": list(layers.values())}), open(out / "dockr21.json", "w"))
    geode = os.environ["GEODE_EXE"]
    subprocess.run([geode, "--build", str(out / "dockr21.json"), str(out / "dockr21.sdf")], check=True)
    subprocess.run([geode, "--preview", str(out / "dockr21.sdf"), str(out / "dockr21.png"), "--color", "--view", "iso,side", "--size", "900", "--zoom", "0.85"], check=True)


if __name__ == "__main__":
    types = {f.__name__: f for f in (hatch_round, hatch_octagon, hatch_square_latched, door_airlock, door_sliding_rail, collar_docking_deep, ring_docking_slim)}
    if sys.argv[1:] == ["mated"]: sys.exit(mated())
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
