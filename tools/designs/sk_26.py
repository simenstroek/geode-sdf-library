"""Batch 26, scifi_kitbash structure and floors. Usage: python tools/designs/sk_26.py [type ...]  (writes the next candidate of each).

SQUARE TRUSS STANDARD (frame_node_square and truss_box): chords .10 square, centres .64 apart, section .80 x .80, bottom on y=0;
  corner nodes .16 x .16 with a .07 square socket .025 deep on the end faces. Frame plane faces +z, truss runs along z (2.00 long).
FLOOR STANDARD: 1.00 x 1.00, top at y=.08, .008 chamfer on all four edges, foot notches at +-.25 on every side."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import *

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"


def add(n, at, size, b, c=HULL, **k):
    """Member of a one-piece body: joins what is before it with a fillet of radius b."""
    return box(n, at, size, c, blend=b, **k)


def cut(n, at, size, b, c=HULL_D, **k):
    """Cut in a one-piece body, its rim rounded by b."""
    return box(n, at, size, c, mode="sub", blend=b, **k)


def flat_ends(length, w=3):
    """Trim after the blends, so mating end faces stay flat."""
    return box("flat_ends", [0, 0, 0], [w, w, length], HULL, mode="intersect")


def up(n, y, s):
    return grp(n, s, at=[0, y, 0])


def stadium(n, at, length, h, d, c, **k):
    """Round-ended bar (or slot) along x, facing +z."""
    return grp(n, [box("mid", [0, 0, 0], [length-h, h, d], c), cyl("end", [(length-h)/2, 0, 0], h/2, d, c, axis="z", mirror="x")], at=at, **k)


def upright(n, at, g, **k):
    """A group laid along x turned to run along y."""
    return grp(n, [g], at=at, rotate=[0, 0, 90], **k)


def frame_node_square():
    body = grp("casting", [
        box("rail", [0, .32, 0], [.52, .10, .10], HULL, mirror="y", round=.1),
        add("post", [.32, 0, 0], [.10, .52, .10], .012, mirror="x", round=.1),
        add("node", [.32, .32, 0], [.16, .16, .16], .008, mirror="xy", round=.05),
        # inner corner haunch: a diamond clipped to the quadrant inside the frame
        grp("haunches", [grp("h", [box("web", [.22, .22, 0], [.11, .11, .07], HULL),
                                   box("slope", [.165, .165, 0], [.156, .156, .2], HULL, mode="sub", rotate=[0, 0, 45], blend=.005)])], mirror="xy", blend=.015),
        grp("rail_pocket", [stadium("p", [0, .32, .05], .27, .068, .044, HULL_D)], mode="sub", blend=.003, mirror="yz"),
        grp("post_pocket", [upright("p", [.32, 0, .05], stadium("s", [0, 0, 0], .27, .068, .044, HULL_D))], mode="sub", blend=.003, mirror="xz"),
        cut("socket", [.32, .32, .08], [.07, .07, .05], .002, DARK, mirror="xyz", round=.15),
        cut("side_pocket", [.40, .32, 0], [.04, .08, .08], .002, mirror="xy", round=.2),
        cut("top_pocket", [.32, .40, 0], [.08, .04, .08], .002, mirror="xy", round=.2)])
    covers = grp("covers", [grp("rail_cover", [stadium("plate", [0, .32, .037], .25, .052, .016, HULL),
                                                bolt("bolt", [.095, .32, .045], r=.013, mirror="x")], mirror="yz"),
                            grp("post_cover", [upright("plate", [.32, 0, .037], stadium("s", [0, 0, 0], .25, .052, .016, HULL)),
                                               bolt("bolt", [.32, .095, .045], r=.013, mirror="y")], mirror="xz")])
    pins = grp("pins", [cyl("head", [.386, .32, 0], .03, .024, STEEL, axis="x", mirror="xy", round=.25),
                        cyl("socket", [.40, .32, 0], .012, .014, DARK, axis="x", mode="sub", mirror="xy")])
    line = grp("line", [cyl("top", [0, .39, 0], .014, .49, STEEL, axis="x"), cyl("side", [.39, 0, 0], .014, .49, STEEL),
                        cyl("top_gland", [.228, .39, 0], .023, .034, STEEL, axis="x", mirror="x", round=.2),
                        cyl("side_gland", [.39, .228, 0], .023, .034, STEEL, mirror="y", round=.2)])
    clips = grp("clips", [box("top_clip", [.11, .382, 0], [.03, .038, .048], FRAME, mirror="x", round=.3),
                          box("side_clip", [.382, .11, 0], [.038, .03, .048], FRAME, mirror="y", round=.3)])
    return ("Square node frame: a one-piece cast connector ring for the box truss (same .64 chord spacing, .10 tube, .16 corner nodes), standing on y=0, "
            "facing +z. Four soft socketed cube nodes, bolted round-ended covers in the beam pockets on both faces, a pin through every node, a clipped hydraulic line with glands along the top and right side, filleted inner haunches.",
            [L("Hull", [up("frame", .40, [body, covers])], .45, .7), L("Frame", [up("clips", .40, [clips])], .55, .7), L("Metal", [up("fit", .40, [pins, line])], .35, 1)])


def frame_octagon_truss():
    body = grp("weldment", [
        box("rail", [0, .42, 0], [.82, .12, .09], HULL, mirror="y", round=.1),
        add("post", [.42, 0, 0], [.12, .82, .09], .01, mirror="x", round=.2),
        add("block", [.41, .41, 0], [.14, .14, .13], .01, mirror="xy", round=.15),
        add("brace", [.233, .233, 0], [.42, .055, .055], .009, rotate=[0, 0, -45], mirror="xy", round=.6),
        add("lug_post", [.372, .092, 0], [.07, .125, .112], .012, mirror="xy", round=.3),
        add("lug_rail", [.092, .372, 0], [.125, .07, .112], .012, mirror="xy", round=.3),
        grp("saddles", [box("pad", [.226, .226, 0], [.15, .05, .105], HULL, rotate=[0, 0, -45], round=.2),
                        cyl("seat", [0, 0, 0], .306, .3, HULL_D, axis="z", mode="sub", blend=.002)], mirror="xy", blend=.01),
        grp("rail_pockets", [box("p", [0, .42, .048], [.20, .056, .05], HULL_D, mirror="yz", round=.5)], mode="sub", blend=.004, repeat=lin(nx=3, sx=.233)),
        grp("post_pockets", [box("p", [.42, 0, .048], [.056, .20, .05], HULL_D, mirror="xz", round=.5)], mode="sub", blend=.004, repeat=lin(ny=3, sy=.233)),
        cyl("bore", [.41, .41, 0], .035, .3, DARK, axis="z", mode="sub", blend=.003, mirror="xy")])
    liners = grp("liners", [grp("l", [cyl("o", [0, 0, 0], .314, .085, RUBBER, axis="z"), cyl("i", [0, 0, 0], .298, .3, RUBBER, axis="z", mode="sub"),
                                      box("arc", [.215, .215, 0], [.12, .09, .2], RUBBER, mode="intersect", rotate=[0, 0, -45])])], mirror="xy")
    bushes = grp("bushes", [grp("b", [cyl("barrel", [.41, .41, 0], .037, .142, STEEL, axis="z", round=.15),
                                      cyl("flange", [.41, .41, .068], .05, .012, STEEL, axis="z", mirror="z", round=.3),
                                      cyl("bore", [.41, .41, 0], .022, .3, DARK, axis="z", mode="sub")], mirror="xy")])
    pins = grp("pins", [cyl("post_pin", [.375, .09, 0], .019, .128, STEEL, axis="z", mirror="xy", round=.2),
                        cyl("rail_pin", [.09, .375, 0], .019, .128, STEEL, axis="z", mirror="xy", round=.2)])
    return ("Braced square frame 0.96 x 0.96, stands on y=0, facing +z, one welded piece: pocketed rails and posts, bored soft corner blocks, four "
            "diagonal braces in cast pinned lugs, rubber-lined saddles on the braces that seat a round tank (dia .60), bushed corner holes.",
            [L("Hull", [up("frame", .48, [body])], .45, .7), L("Metal", [up("fit", .48, [bushes, pins])], .35, 1), L("Rubber", [up("liners", .48, [liners])], .9, 0)])


def gantry_portal():
    half = grp("half", [
        box("slab", [.725, .875, 0], [.35, 1.75, .36], HULL, round=.05),
        grp("waist", [box("limit", [.09, 1.0, 0], [1.18, 2, 2], HULL_D),
                      box("lower", [-.353, .852, 0], [2, 2, 2], HULL_D, rotate=[0, 0, -14.6], mode="intersect"),
                      box("upper", [-.092, .428, 0], [2, 2, 2], HULL_D, rotate=[0, 0, 45], mode="intersect")], mode="sub", blend=.012),
        grp("header", [box("beam", [.30, 1.595, 0], [.62, .25, .28], HULL)], blend=.025),
        grp("knee", [box("k", [.475, 1.395, 0], [.25, .25, .22], HULL),
                     box("slope", [.35, 1.27, 0], [.283, .283, .5], HULL, mode="sub", rotate=[0, 0, 45], blend=.006)], blend=.02),
        grp("toe", [box("t", [.74, .21, 0], [.28, .34, .56], HULL, round=.04),
                    box("slope", [.74, .287, .316], [.4, .8, .2], HULL_D, rotate=[-15.9, 0, 0], mirror="z", mode="sub", blend=.004)], blend=.015),
        add("sole", [.73, .035, 0], [.50, .07, .56], .012, round=.08),
        cut("fork", [.74, 1.75, 0], [.07, .20, .5], .004, round=.3),
        cut("web", [.79, .93, .18], [.12, .86, .09], .006, mirror="z", round=.35),
        cut("head_web", [.67, 1.50, .18], [.09, .24, .09], .006, mirror="z", round=.35),
        add("rib", [.79, .93, .13], [.14, .05, .055], .01, mirror="z", repeat=lin(ny=2, sy=.28)),
        cut("beam_web", [.20, 1.595, .14], [.30, .13, .08], .008, mirror="z", round=.4)], mirror="x")
    bolts = grp("bolts", [cyl("foot", [x, .08, .21], .028, .03, STEEL, mirror="xz", round=.3) for x in (.56, .92)]
                + [bolt("head", [.725, 1.60, .18], r=.028, mirror="x")])
    rail = grp("trolley_rail", [box("web", [0, 1.45, 0], [.86, .05, .03], FRAME), box("flange", [0, 1.42, 0], [.86, .022, .11], FRAME, round=.3)])
    x = -.12
    hoist = grp("hoist", [box("cheek", [x, 1.405, .066], [.15, .10, .022], HULL, round=.35, mirror="z"),
                          box("body", [x, 1.335, 0], [.14, .085, .155], HULL, round=.3),
                          cyl("axle", [x+.04, 1.448, 0], .012, .17, STEEL, axis="z", mirror="z"),
                          cyl("wheel", [x+.04, 1.448, .034], .022, .024, STEEL, axis="z", mirror="z", round=.2),
                          cyl("wheel2", [x-.04, 1.448, .034], .022, .024, STEEL, axis="z", mirror="z", round=.2)])
    hook = grp("hook", [cyl("wire", [x, 1.23, 0], .008, .14, STEEL), cyl("block", [x, 1.165, 0], .03, .05, STEEL, round=.3),
                        grp("j", [cyl("o", [x, 1.105, 0], .042, .024, STEEL, axis="z", round=.3), cyl("i", [x, 1.105, 0], .022, .1, STEEL, axis="z", mode="sub"),
                                  box("mouth", [x+.035, 1.13, 0], [.05, .05, .1], STEEL, mode="sub")])])
    cable = grp("cable", [cyl("run", [.918, .99, 0], .017, 1.04, RUBBER), cyl("gland", [.91, 1.51, 0], .032, .04, STEEL, axis="x", round=.2),
                          cyl("elbow", [.918, 1.51, 0], .017, .035, RUBBER, round=.9),
                          box("junction", [.925, .44, 0], [.06, .13, .11], FRAME, round=.2),
                          box("clip", [.912, .99, 0], [.04, .03, .06], STEEL, repeat=lin(ny=3, sy=.34), round=.3)])
    return ("Portal frame, 1.96 wide x 1.75 high, stands on y=0, passage along z. One cast and welded piece: posts that widen steadily into the feet, soft sunk "
            "webs, forked heads, sloped feet on base plates, filleted knees and a pocketed header; bolted down through the soles; a trolley rail with a small hoist and hook under the header, a clipped cable down the right leg to a junction box.",
            [L("Hull", [half, hoist], .45, .7), L("Frame", [rail], .55, .7), L("Metal", [bolts, hook], .35, 1), L("Rubber", [cable], .9, 0)])


def rail_pair():
    X = .30
    ties = grp("ties", [grp("tie", [box("plate", [0, .025, 0], [.90, .05, .14], FRAME, round=.2),
                                    box("end_bevel", [.45, .05, 0], [.04, .04, .2], FRAME, mode="sub", rotate=[0, 0, 45], mirror="x", blend=.002),
                                    cut("relief", [0, .05, 0], [.26, .024, .07], .003, DARK, round=.5)])], repeat=lin(nz=4, sz=.5))
    rails = grp("rail", [box("foot", [X, .066, 0], [.17, .036, 1.02], HULL, round=.3),
                         add("web", [X, .13, 0], [.042, .11, 1.02], .006),
                         add("head", [X, .198, 0], [.11, .056, 1.02], .006, round=.35),
                         flat_ends(1.0)], mirror="x", repeat=lin(nz=2, sz=1.0))
    def clips(n, dx):
        return grp(n, [box("clip", [X+dx, .083, 0], [.06, .03, .09], HULL_D, round=.35),
                       cyl("nut", [X+dx*1.08, .108, 0], .017, .026, STEEL, round=.3)], repeat=lin(nz=4, sz=.5))
    clamps = grp("clamps", [clips("out", .10), clips("in", -.10)], mirror="x")
    joints = grp("joints", [box("plate_out", [X+.028, .128, .90], [.018, .074, .20], HULL_D, mirror="z", round=.3),
                            box("plate_in", [X-.028, .128, .90], [.018, .074, .20], HULL_D, mirror="z", round=.3),
                            grp("bolts", [cyl("b", [X, .128, .90], .017, .10, STEEL, axis="x", round=.15, repeat=lin(nz=2, sz=.10))], mirror="z")], mirror="x")
    plates = grp("base_plates", [box("bp", [X, .052, 0], [.30, .014, .11], HULL_D, repeat=lin(nz=4, sz=.5), round=.3)], mirror="x")
    trough = grp("trough", [box("tray", [0, .074, 0], [.17, .056, 1.0], FRAME), box("channel", [0, .10, 0], [.13, .07, 1.04], DARK, mode="sub")], repeat=lin(nz=2, sz=1.0))
    cables = grp("cables", [grp("runs", [cyl("cable", [.028, .082, 0], .018, 1.0, RUBBER, axis="z", mirror="x")], repeat=lin(nz=2, sz=1.0)),
                            box("strap", [0, .10, 0], [.18, .014, .045], STEEL, repeat=lin(nz=2, sz=1.0))])
    return ("Rail pair, 2.00 m along z, tiles end to end. Two rolled I rails (filleted section, flat mating ends) on .60 centres over four cross ties "
            "(.50 pitch, half a pitch at each end), each rail foot held by bolted clips on base plates, half fish plates with two bolts at every end (four across a joint), an open cable trough between the rails. Base on y=0.",
            [L("Hull", [rails], .4, .8), L("Frame", [ties, plates, trough], .55, .7), L("Metal", [clamps, joints], .35, 1), L("Rubber", [cables], .9, 0)])


def truss_box():
    a = math.degrees(math.atan2(.54, .87))
    body = grp("weldment", [
        box("chord", [.32, .32, 0], [.10, .10, 1.90], HULL, mirror="xy", round=.15),
        add("end_node", [.32, .32, .93], [.16, .16, .14], .01, mirror="xyz", round=.08),
        add("mid_node", [.32, .32, 0], [.13, .13, .14], .01, mirror="xy", round=.3),
        add("end_rail", [0, .32, .93], [.54, .09, .09], .01, mirror="yz", round=.3),
        add("end_post", [.32, 0, .93], [.09, .54, .09], .01, mirror="xz", round=.3),
        add("mid_rail", [0, .32, 0], [.54, .08, .08], .01, mirror="y", round=.4),
        add("mid_post", [.32, 0, 0], [.08, .54, .08], .01, mirror="x", round=.4),
        grp("side_x", [box("d0", [.32, 0, .47], [.045, .05, 1.02], HULL, rotate=[a, 0, 0], round=.5),
                       add("d1", [.32, 0, .47], [.045, .05, 1.02], .008, rotate=[-a, 0, 0], round=.5)], mirror="xz", blend=.008),
        grp("deck_x", [box("d0", [0, .32, .47], [.05, .045, 1.02], HULL, rotate=[0, a, 0], round=.5),
                       add("d1", [0, .32, .47], [.05, .045, 1.02], .008, rotate=[0, -a, 0], round=.5)], mirror="yz", blend=.008),
        box("side_gusset", [.32, .262, 0], [.036, .155, .155], HULL, rotate=[45, 0, 0], mirror="xy", blend=.012),
        box("deck_gusset", [.262, .32, 0], [.155, .036, .155], HULL, rotate=[0, 45, 0], mirror="xy", blend=.012),
        cut("socket", [.32, .32, 1.0], [.07, .07, .05], .002, DARK, mirror="xyz", round=.15),
        cut("end_pocket", [.40, .32, .93], [.04, .08, .07], .002, mirror="xyz", round=.2),
        flat_ends(2.0)])
    t = .24
    buckle = grp("turnbuckles", [grp("b", [S("polygon", "barrel", [0, 0, 0], [.07, .13, .07], STEEL, points=6, round=.15),
                                           cyl("nut_a", [0, .08, 0], .031, .022, STEEL, round=.2), cyl("nut_b", [0, -.08, 0], .031, .022, STEEL, round=.2)],
                                     at=[.32, -t*math.sin(math.radians(a)), .47+t*math.cos(math.radians(a))], rotate=[90+a, 0, 0])], mirror="xz")
    pipe = grp("pipe", [grp("runs", [cyl("run", [.445, .32, 0], .027, 1.0, STEEL, axis="z")], repeat=lin(nz=2, sz=1.0)), cyl("collar", [.445, .32, .985], .038, .03, STEEL, axis="z", mirror="z")])
    clamps = grp("clamps", [grp("c", [box("strap", [.40, .32, 0], [.075, .045, .05], FRAME, round=.2), cyl("ring", [.445, .32, 0], .04, .05, FRAME, axis="z", round=.2),
                                      cyl("nut", [.445, .365, 0], .013, .018, STEEL)], repeat=lin(nz=2, sz=1.0))])
    return ("Box truss, 2.00 m along z, tiles end to end (identical flat ends). Section .80 x .80 matching frame_node_square: .10 chords on .64 centres, "
            "one welded piece with soft socketed cast nodes, end and mid frames, filleted X bracing, welded gussets at the middle nodes, a turnbuckle on each side diagonal and a clamped pipe run along one top chord (collars at both ends, meets the next section).",
            [L("Hull", [up("truss", .40, [body])], .45, .7), L("Frame", [up("clamps", .40, [clamps])], .55, .7), L("Metal", [up("fit", .40, [buckle, pipe])], .35, 1)])


def edges(y, c=HULL):
    return [box("chamfer_x", [.5, y, 0], [.0113, .0113, 1.2], c, mode="sub", rotate=[0, 0, 45], mirror="x"),
            box("chamfer_z", [0, y, .5], [1.2, .0113, .0113], c, mode="sub", rotate=[45, 0, 0], mirror="z")]


def notches():
    return [cut("notch_x", [.5, 0, .25], [.05, .056, .16], .002, mirror="xz", round=.2),
            cut("notch_z", [.25, 0, .5], [.16, .056, .05], .002, mirror="xz", round=.2)]


def floor_grate():
    slab = grp("casting", [box("body", [0, .04, 0], [1, .08, 1], HULL),
                           box("slots", [.245, .06, 0], [.40, .2, .058], HULL_D, mode="sub", blend=.004, mirror="x", repeat=lin(nz=8, sz=.102), round=.9),
                           box("split", [0, .08, 0], [.012, .024, 1.2], DARK, mode="seam", blend=.006),
                           cut("lift", [0, .08, .455], [.07, .06, .032], .003, DARK, mirror="z", round=.6),
                           cyl("lock_seat", [.45, .08, .45], .04, .032, HULL_D, mode="sub", blend=.002, mirror="xz"),
                           *notches(), *edges(.08)])
    bars = grp("bearing_bars", [box("bar", [.245, .024, 0], [.034, .034, .86], STEEL, round=.9, repeat=lin(nx=3, sx=.115))], mirror="x")
    locks = grp("locks", [cyl("disc", [.45, .068, .45], .032, .016, STEEL, round=.25),
                          box("slot", [.45, .08, .45], [.052, .016, .011], DARK, mode="sub", rotate=[0, 45, 0])], mirror="xz")
    return ("Floor grate 1.00 x 1.00 x .08, lies flat, tiles in both directions with floor_tread_plate. Two halves of eight deep rounded slots with "
            "three round bearing bars seen below in each, sunk quarter-turn locks at the corners, lift slots, foot notches on every side.",
            [L("Hull", [slab], .5, .7), L("Metal", [bars, locks], .35, 1)])


def floor_tread_plate():
    def bars(n, a, m, p):
        return grp(n, [box("b", [0, 0, 0], [.056, .016, .018], HULL, rotate=[0, a, 0], round=.6)], at=[0, .072, 0], repeat=lin(nx=m, nz=m, sx=p, sz=p))
    hx, hz = .13, .11
    slab = grp("plate", [box("body", [0, .036, 0], [1, .072, 1], HULL),
                         grp("tread", [bars("a", 45, 11, .083), bars("b", -45, 10, .083),
                                       box("clear_hatch", [hx, .072, hz], [.45, .1, .45], HULL, mode="sub"),
                                       box("clear_joint", [0, .072, 0], [1.2, .1, .06], HULL, mode="sub")], blend=.004),
                         grp("joint", [box("south", [0, .072, -.26], [1.01, .04, .52], DARK), box("round_hatch", [hx, .072, hz], [.40, .04, .40], DARK, round=.2)], mode="seam", blend=.008),
                         box("hatch", [hx, .072, hz], [.40, .04, .40], DARK, mode="seam", blend=.008, round=.2),
                         cyl("ring_seat", [hx, .072, hz+.07], .07, .036, HULL_D, mode="sub", blend=.002),
                         *notches(), *edges(.072)])
    ring = grp("pull_ring", [cyl("o", [hx, .061, hz+.07], .055, .014, STEEL, round=.4), cyl("i", [hx, .061, hz+.07], .037, .06, STEEL, mode="sub"),
                             box("hinge", [hx, .062, hz+.012], [.045, .016, .026], FRAME, round=.3)])
    bolts = grp("bolts", [cyl("corner", [.465, .074, .465], .018, .012, STEEL, mirror="xz", round=.3),
                          cyl("latch", [hx-.14, .073, hz-.14], .018, .01, STEEL, round=.3), cyl("latch2", [hx+.14, .073, hz-.14], .018, .01, STEEL, round=.3)])
    return ("Tread plate floor 1.00 x 1.00 x .08, lies flat, tiles in both directions with floor_grate. One rolled plate with a tight basket pattern "
            "of filleted lugs, one joint that steps round a lift-out hatch with a flush pull ring, corner bolts, foot notches on every side.",
            [L("Hull", [slab], .5, .7), L("Metal", [ring, bolts], .35, 1)])


if __name__ == "__main__":
    types = {f.__name__: (cat, f) for cat, fs in (("structure", (frame_node_square, frame_octagon_truss, gantry_portal, rail_pair, truss_box)),
                                                   ("floors", (floor_grate, floor_tread_plate))) for f in fs}
    for t in sys.argv[1:] or types:
        cat, f = types[t]
        d = ROOT / cat / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = f()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
