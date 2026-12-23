"""Fantasy batch FA14: six chests / caskets and the strongbox.  python tools/designs/fa_14.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *
from sdfkit import almond

HOLE, IRON_D = "#24211e", "#3d4146"


def prof(n, W, D, yb, ys, rise, c, g=0, **k):
    """Chest cross-section extruded along x: straight sides to the spring line ys, elliptic lid above; grown by g, flat at yb."""
    return grp(n, [box("sides", [0, (yb+ys)/2, 0], [W, ys-yb, D+2*g], c),
                   S("cylinder", "dome", [0, ys, 0], [2*(rise+g), W, D+2*g], c, axis="x"),
                   box("floor", [0, yb+1, 0], [W+.1, 2, D+2*g+.1], c, mode="intersect")], **k)


def band(n, x, w, D, yb, ys, rise, c, t=.012, bw=.06, **k):
    """Strap wrapping lid, front, back and bottom: the body profile grown by t, hollowed."""
    return grp(n, [prof("outer", w, D, yb-t, ys, rise, c, g=t), prof("inner", w+.2, D, yb+bw, ys, rise, c, g=-bw, mode="sub")], at=[x, 0, 0], **k)


def slot(n, y, h, d, W, D, c=HOLE):
    """Groove of depth d all round a box of W x D at height y."""
    return grp(n, [box("out", [0, y, 0], [W+.3, h, D+.3], c), box("core", [0, y, 0], [W-2*d, h+.04, D-2*d], c, mode="sub")], mode="sub")


def arc_pt(D, ys, rise, g, a):
    a = math.radians(a); return (ys+(rise+g)*math.sin(a), (D/2+g)*math.cos(a))


def lid_joints(n, W, D, ys, rise, angles, c=OAK_D):
    """Plank joints running along the dome: a thin cutter on the surface, square to it."""
    out = []
    for i, a in enumerate(angles):
        y, z = arc_pt(D, ys, rise, 0, a); t = math.radians(a)
        phi = math.degrees(math.atan2(math.sin(t)/rise, math.cos(t)/(D/2)))
        out.append(box(f"{n}{i}", [0, y, z], [W+.1, .011, .026], c, mode="sub", rotate=[-phi, 0, 0]))
    return out


def arc_nails(D, ys, rise, g, angles, r, c=IRON_L, x=0):
    out = []
    for i, a in enumerate(angles):
        y, z = arc_pt(D, ys, rise, g, a); out.append(ball(f"nail_a{i}", [x, y, z], 2*r, c))
    return out


def nails(n, at, r, c=IRON_L, **k): return ball(n, at, 2*r, c, **k)


def corners(n, W, D, y0, y1, c, s=.12, p=.018, rivet=IRON_L, **k):
    """Shaped corner plates on the eight corners (bottom y0, top y1), each a cube with its inner corners cut at 45 degrees."""
    def one(m, y, up):
        inner = y+up*s
        return grp(m, [box("plate", [W/2-s/2+p, y+up*s/2, D/2-s/2+p], [s, s, s], c, round=.06),
                       box("clip_f", [W/2-s+p, inner, D/2], [s*.75, s*.75, .5], c, mode="sub", rotate=[0, 0, 45]),
                       box("clip_s", [W/2, inner, D/2-s+p], [.5, s*.75, s*.75], c, mode="sub", rotate=[45, 0, 0]),
                       nails("rf", [W/2-s*.32, y+up*s*.3, D/2+p], .011, rivet),
                       nails("rs", [W/2+p, y+up*s*.3, D/2-s*.32], .011, rivet)])
    return grp(n, [one("low", y0, 1), one("high", y1, -1)], mirror="xz", **k)


def lock(zf, yg, c, c2, w=.15, h=.14, hasp_top=.085):
    """Lock plate under the lid gap, hasp hanging from the lid over it, staple, keyhole. zf = face the plate sits on."""
    py = yg-.012-h/2
    plate = grp("Lock", [box("plate", [0, py, zf+.008], [w, h, .022], c, round=.12),
                         cyl("eye", [0, py-h*.17, zf+.02], .016, .04, HOLE, axis="z", mode="sub"),
                         box("ward", [0, py-h*.17-.022, zf+.02], [.012, .04, .04], HOLE, mode="sub"),
                         grp("rivets", [nails("r", [w/2-.02, 0, 0], .01, c2, mirror="x")], at=[0, py, zf+.02], repeat=lin(ny=2, sy=h-.04))])
    hy0, hy1 = py-.005, yg+hasp_top
    hasp = grp("Hasp", [box("tongue", [0, (hy0+hy1)/2, zf+.027], [.065, hy1-hy0, .022], c2, round=.15),
                        box("point", [0, hy0, zf+.027], [.046, .046, .022], c2, rotate=[0, 0, 45]),
                        box("slot", [0, py+.02, zf+.03], [.018, .045, .06], HOLE, mode="sub"),
                        box("staple", [0, py+.02, zf+.04], [.012, .03, .03], c, round=.5),
                        box("hinge", [0, hy1, zf+.02], [.095, .032, .034], c, round=.4)])
    return [plate, hasp]


def ring_handles(x, y, c, r=.062):
    """Ring handle in a staple on each end face at x."""
    return grp("Handles", [box("plate", [x+.006, y+r*.8, 0], [.016, .07, .1], c, round=.2),
                           grp("ring", [cyl("o", [0, 0, 0], r, .022, c, axis="x", round=.4), cyl("i", [0, 0, 0], r-.018, .1, c, axis="x", mode="sub")], at=[x+.024, y, 0]),
                           box("staple", [x+.025, y+r*.86, 0], [.042, .028, .038], c, round=.35),
                           grp("rivets", [nails("r", [x+.014, y+r*.8, 0], .01)], repeat=lin(nz=2, sz=.066))], mirror="x")


# ---------------------------------------------------------------- the pieces
def chest_domed_iron():
    """Tall, deep, full half-round lid; a cage of iron bands."""
    W, D, y0, yg, ys, rise = .96, .6, .035, .47, .52, .29
    wood = [prof("Body", W, D, y0, ys, rise, OAK_L), slot("Lid_gap", yg, .016, .03, W, D),
            *[slot(f"plank{i}", y, .009, .009, W, D, OAK_D) for i, y in enumerate((.185, .33))],
            *lid_joints("lj", W, D, ys, rise, (40, 66, 90, 114, 140))]
    end = lambda m, x, w: band(m, x, w, D, y0, ys, rise, IRON)
    metal = [end("End_bands", W/2-.026, .075), end("End_bands_l", -(W/2-.026), .075), end("Mid_r", .22, .065), end("Mid_l", -.22, .065),
             *[box(n, [0, y, 0], [W+.03, h, D+.03], IRON) for n, y, h in (("base_band", y0+.028, .056), ("waist_band", .255, .048), ("body_rim", yg-.034, .05), ("lid_rim", yg+.035, .048))],
             slot("Gap_iron", yg, .016, .045, W+.03, D+.03),
             grp("Strap_nails", [*arc_nails(D, ys, rise, .012, (22, 50, 78, 102, 130, 158), .013),
                                 *[nails(f"f{i}", [0, y, D/2+.015], .013, mirror="z") for i, y in enumerate((.063, .165, .255, .345, .436, .505))]], at=[.22, 0, 0], repeat=lin(1)),
             grp("Strap_nails_l", [*arc_nails(D, ys, rise, .012, (22, 50, 78, 102, 130, 158), .013),
                                   *[nails(f"f{i}", [0, y, D/2+.015], .013, mirror="z") for i, y in enumerate((.063, .165, .255, .345, .436, .505))]], at=[-.22, 0, 0]),
             grp("End_nails", [*arc_nails(D, ys, rise, .012, (30, 62, 90, 118, 150), .014),
                               *[nails(f"f{i}", [0, y, D/2+.015], .014, mirror="z") for i, y in enumerate((.165, .345, .505))]], at=[W/2-.028, 0, 0]),
             grp("End_nails_l", [*arc_nails(D, ys, rise, .012, (30, 62, 90, 118, 150), .014),
                                 *[nails(f"f{i}", [0, y, D/2+.015], .014, mirror="z") for i, y in enumerate((.165, .345, .505))]], at=[-(W/2-.028), 0, 0]),
             corners("Corners", W+.03, D+.03, 0, yg-.012, IRON_D, s=.12, p=.012),
             *lock(D/2+.015, yg, IRON_D, IRON_L, w=.17, h=.16, hasp_top=.09), ring_handles(W/2, .33, IRON_D, r=.075)]
    return "Iron-bound chest: deep oak body and full half-round plank lid, iron bands wrapping the profile, corner plates, hasp lock, ring handles.", [L("Wood", wood), L("Metal", metal, .5, .7)]


def chest_plank():
    """Long, low, barely domed; broad boards, two iron bands at the ends only."""
    W, D, y0, yg, ys, rise = 1.08, .52, .0, .385, .42, .095
    wood = [prof("Body", W, D, y0+.02, ys, rise, PLANK), slot("Lid_gap", yg, .015, .028, W, D),
            *[slot(f"plank{i}", y, .01, .01, W, D, OAK_D) for i, y in enumerate((.14, .262))],
            *lid_joints("lj", W, D, ys, rise, (50, 90, 130), OAK_D),
            box("end_batten", [W/2+.008, .22, 0], [.03, .07, D-.12], "#7d5f3e", round=.15, mirror="x"),
            box("chip", [.2, .385, D/2+.004], [.09, .02, .02], OAK_L, mode="sub", rotate=[45, 0, 8]),
            box("split", [-.27, .2, D/2], [.19, .007, .03], OAK_D, mode="sub", rotate=[0, 0, 4])]
    x = W/2-.04
    bands = [band("Band_r", x, .085, D, y0+.02, ys, rise, IRON, t=.011), band("Band_l", -x, .085, D, y0+.02, ys, rise, IRON, t=.011)]
    nl = [*arc_nails(D, ys, rise, .011, (25, 60, 90, 120, 155), .014, x=x), *[nails(f"f{i}", [x, y, D/2+.011], .014, mirror="z") for i, y in enumerate((.055, .2, .34, .425))]]
    metal = [*bands, slot("Gap_iron", yg, .015, .04, W+.022, D+.022), grp("Nails", nl, mirror="x"),
             grp("Shoes", [box("shoe", [x, .02, D/2-.03], [.12, .04, .1], IRON_D, round=.2)], mirror="xz"),
             *lock(D/2, yg, IRON_D, IRON, w=.11, h=.105, hasp_top=.065),
             grp("Handles", [box("eye", [W/2+.026, .25, .075], [.045, .045, .03], IRON_D, round=.3, mirror="z"),
                             box("grip", [W/2+.04, .19, 0], [.024, .026, .17], IRON_D, round=.7),
                             box("leg", [W/2+.04, .22, .074], [.024, .075, .024], IRON_D, round=.6, mirror="z")], mirror="x")]
    return "Plank chest: long low box of broad boards under a shallow domed lid, iron end bands, small hasp lock, drop handles.", [L("Wood", wood), L("Metal", metal, .5, .7)]


def trunk_leather():
    """Soft rounded leather trunk: padded panels, stitching, two buckled belts."""
    W, D, H, yg = 1.04, .54, .6, .42
    y0 = .03; yc = (y0+H)/2
    thread = "#c0996c"
    body = lambda m, w, g, c, **k: box(m, [0, yc, 0], [w, H-y0+2*g, D+2*g], c, round=.34, **k)
    pad = "#7a472f"
    leather = [body("Shell", W, 0, LEATHER), slot("Lid_gap", yg, .016, .026, W, D),
               box("front_pad", [0, .225, D/2-.02], [.42, .27, .065], pad, round=.45, mirror="z"),
               box("side_pad_f", [.415, .225, D/2-.02], [.085, .27, .065], pad, round=.45, mirror="xz"),
               box("top_pad", [0, H-.02, 0], [.42, .06, .36], pad, round=.45),
               box("end_pad", [W/2-.019, .225, 0], [.065, .27, .36], pad, round=.6, blend=.035, mirror="x"),
               grp("stitch_h", [box("s", [0, 0, 0], [.022, .007, .012], thread, round=.5, mirror="z")], at=[0, yg+.056, D/2], repeat=lin(nx=24, sx=.038)),
               grp("stitch_low", [box("s", [0, 0, 0], [.022, .007, .012], thread, round=.5, mirror="z")], at=[0, .072, D/2], repeat=lin(nx=24, sx=.038)),
               grp("stitch_top", [box("s", [0, 0, 0], [.022, .012, .007], thread, round=.5, mirror="z")], at=[0, H, .205], repeat=lin(nx=24, sx=.038))]
    bx = .28
    def belt(m, x):     # the shell itself grown 1 cm and sliced, so the strap lies flat and turns the rounded edges
        return grp(m, [body("o", W, .01, LEATHER_D), box("slice", [x, yc, 0], [.07, 2, 2], LEATHER_D, mode="intersect")])
    leather += [belt("Belt_r", bx), belt("Belt_l", -bx),
                grp("Tails", [box("tail", [bx, .235, D/2+.013], [.058, .12, .016], LEATHER_D, round=.3),
                              box("keeper", [bx, .215, D/2+.016], [.085, .03, .028], "#3d2216", round=.3),
                              grp("holes", [ball("h", [bx, 0, D/2+.022], .014, HOLE)], at=[0, .205, 0], repeat=lin(ny=2, sy=.05), mode="sub")], mirror="x"),
                grp("Handles", [box("tab", [W/2+.012, .34, .11], [.03, .08, .055], LEATHER_D, round=.4, mirror="z"),
                                box("grip", [W/2+.048, .31, 0], [.034, .034, .2], LEATHER_D, round=.8),
                                box("turn", [W/2+.03, .325, .095], [.062, .034, .038], LEATHER_D, round=.6, mirror="z")], mirror="x")]
    def cap(m, y, up):  # a thin skin of the shell (6 mm proud) trimmed by a ball at the corner
        a = .083
        return grp(m, [body("skin", W, .006, IRON_D), ball("trim", [W/2, y, D/2], .27, IRON_D, mode="intersect"),
                       ball("r_front", [W/2-a, y+up*a, D/2+.006], .02, BRASS), ball("r_end", [W/2+.006, y+up*a, D/2-a], .02, BRASS),
                       ball("r_flat", [W/2-a, y-up*.006, D/2-a], .02, BRASS)])
    metal = [grp("Caps", [cap("low", y0, 1), cap("high", H, -1)], mirror="xz"),
             grp("Lip", [body("band", W, .008, BRASS), box("slice", [0, yg, 0], [2, .032, 2], BRASS, mode="intersect"), slot("gap", yg, .012, .034, W, D)]),
             grp("Buckles", [grp("frame", [box("o", [bx, .325, D/2+.018], [.105, .085, .02], BRASS, round=.3),
                                           box("i", [bx, .325, D/2+.018], [.068, .05, .1], BRASS, round=.2, mode="sub")]),
                             box("tongue", [bx, .33, D/2+.026], [.012, .075, .014], BRASS, round=.6),
                             ball("rivet", [bx, .47, D/2+.01], .026, BRASS), ball("rivet2", [bx, .14, D/2+.01], .026, BRASS)], mirror="x"),
             *lock(D/2+.002, yg, IRON_D, BRASS, w=.12, h=.1, hasp_top=.06),
             grp("Feet", [cyl("foot", [.42, .022, D/2-.09], .032, .044, IRON_D, round=.5)], mirror="xz")]
    return "Leather trunk: rounded red-brown shell with padded stitched panels, piped lid seam, two buckled belts, metal corner caps, leather handles.", [L("Leather", leather, .65), L("Metal", metal, .45, .7)]


def chest_brass():
    """Treasure chest standing high on claw-and-ball feet, pierced brass bands, rich red hide."""
    W, D, y0, yg, ys, rise = .84, .48, .13, .41, .45, .235
    hide, br_d = "#63291f", "#8a6a30"
    body = [prof("Body", W, D, y0, ys, rise, hide), slot("Lid_gap", yg, .015, .026, W, D), *lid_joints("lj", W, D, ys, rise, (55, 90, 125), "#3f1a14")]
    bx = .165; ex = W/2-.022
    lid_a = (30, 52, 74, 106, 128, 150)
    def holes(m, x):
        out = []
        for i, a in enumerate(lid_a):
            y, z = arc_pt(D, ys, rise, .013, a)
            out.append(ball(f"{m}{i}", [x, y, z], [.027, .02, .02], HOLE, mode="sub"))
        return out
    bands = [band(n, x, w, D, y0, ys, rise, BRASS, t=.013, bw=.05) for n, x, w in (("Mid_r", bx, .062), ("Mid_l", -bx, .062), ("End_r", ex, .07), ("End_l", -ex, .07))]
    rails = [box(n, [0, y, 0], [W+.032, .05, D+.032], BRASS, round=.15) for n, y in (("foot_rail", y0+.025), ("body_rim", yg-.032), ("lid_rim", yg+.033))]
    pierce = lambda m, y: grp(m, [box("d", [0, 0, D/2+.022], [.02, .02, .022], HOLE, rotate=[0, 0, 45], mirror="z")], at=[0, y, 0], repeat=lin(nx=17, sx=.047), mode="sub")
    nail_y = (.2, .29)
    brass = [*bands, *rails, slot("Gap_brass", yg, .015, .042, W+.032, D+.032), pierce("p_foot", y0+.025), pierce("p_body", yg-.032), pierce("p_lid", yg+.033),
             *holes("hr", bx), *holes("hl", -bx),
             grp("Studs", [*arc_nails(D, ys, rise, .013, (18, 41, 63, 90, 117, 139, 162), .0105, "#c9a75a"),
                           *[nails(f"f{i}", [0, y, D/2+.014], .0125, "#c9a75a", mirror="z") for i, y in enumerate(nail_y)]], at=[bx, 0, 0]),
             grp("Studs_l", [*arc_nails(D, ys, rise, .013, (18, 41, 63, 90, 117, 139, 162), .0105, "#c9a75a"),
                             *[nails(f"f{i}", [0, y, D/2+.014], .0125, "#c9a75a", mirror="z") for i, y in enumerate(nail_y)]], at=[-bx, 0, 0]),
             grp("End_studs", [grp("one", [*arc_nails(D, ys, rise, .013, (20, 55, 90, 125, 160), .0125, "#c9a75a", x=ex),
                                           *[nails(f"f{i}", [ex, y, D/2+.014], .0125, "#c9a75a", mirror="z") for i, y in enumerate(nail_y)]])], mirror="x")]
    foot = grp("Claw_feet", [ball("orb", [W/2-.02, .042, D/2-.02], .084, br_d),
                             grp("paw", [ball("knuckle", [W/2-.035, .098, D/2-.035], [.1, .07, .1], BRASS),
                                         S("cylinder", "toe_f", [W/2-.02, .064, D/2+.018], [.036, .08, .036], BRASS, round=1, rotate=[-22, 0, 0], blend=.02),
                                         S("cylinder", "toe_s", [W/2+.018, .064, D/2-.02], [.036, .08, .036], BRASS, round=1, rotate=[0, 0, 22], blend=.02),
                                         S("cylinder", "toe_d", [W/2+.006, .066, D/2+.006], [.04, .085, .04], BRASS, round=1, rotate=[-18, 0, 18], blend=.02),
                                         ball("haunch", [W/2-.05, .135, D/2-.05], [.11, .09, .11], BRASS, blend=.03)])], mirror="xz")
    apron = grp("Apron", [cyl("drop", [0, y0, D/2], .06, .03, BRASS, axis="z", round=.2),
                          cyl("boss", [0, y0-.008, D/2+.014], .022, .02, br_d, axis="z", round=.4)], mirror="z")
    brass += [foot, apron, *lock(D/2+.016, yg, br_d, "#c9a75a", w=.13, h=.13, hasp_top=.075), ring_handles(W/2+.012, .3, br_d, r=.058)]
    return "Brass treasure chest: red hide over a domed body, pierced and studded brass bands wrapping the profile, ball-and-claw feet, ring handles.", [L("Leather", body, .6), L("Metal", brass, .35, .85)]


def chest_flat_strapped():
    """Big square-shouldered travelling chest: flat overhanging plank lid, skids, iron straps and leather belts."""
    W, D, y0, yg, H = 1.0, .62, .065, .52, .68
    wood = [box("Body", [0, (y0+yg)/2, 0], [W, yg-y0, D], OAK),
            *[slot(f"plank{i}", y, .01, .01, W, D, OAK_D) for i, y in enumerate((.216, .368))],
            box("lid_shadow", [0, yg+.008, 0], [W-.06, .026, D-.06], HOLE),
            grp("Lid", [box("lid", [0, (yg+.018+H)/2, 0], [W+.03, H-yg-.018, D+.03], "#7a5636", round=.06),
                        box("joint", [0, H, .105], [W+.1, .018, .01], OAK_D, mode="sub", mirror="z"),
                        box("chip", [.02, H, D/2+.015], [.11, .025, .025], OAK_D, mode="sub", rotate=[45, 6, 0])]),
            box("skid", [.34, .033, 0], [.11, .066, D+.05], OAK_D, round=.2, mirror="x"),
            box("end_cleat", [W/2+.012, .405, 0], [.04, .07, D-.17], OAK_D, round=.12, mirror="x")]
    def wrap(m, x, w, t, c, th=.05):
        return grp(m, [box("o", [0, (y0+H)/2, 0], [w, H-y0+2*t, D+.03+2*t], c, round=.05),
                       box("i", [0, (y0+H)/2, 0], [w+.2, H-y0-2*th, D+.03-2*th], c, mode="sub")], at=[x, 0, 0])
    ix, lx = .37, .19
    metal = [wrap("Strap_r", ix, .07, .01, IRON), wrap("Strap_l", -ix, .07, .01, IRON), slot("Gap_iron", yg+.008, .02, .05, W+.05, D+.05),
             grp("Strap_nails", [*[nails(f"f{i}", [ix, y, D/2+.025], .013, mirror="z") for i, y in enumerate((.11, .29, .46, .575, .65))],
                                 *[nails(f"t{i}", [ix, H+.01, z], .013, mirror="z") for i, z in enumerate((.07, .23))]], mirror="x"),
             corners("Corners", W+.01, D+.01, y0, yg, IRON_D, s=.12, p=.012),
             corners("Lid_corners", W+.03, D+.03, yg+.022, H, IRON_D, s=.085, p=.01),
             grp("Buckles", [grp("frame", [box("o", [lx, .41, D/2+.03], [.11, .09, .022], IRON_L, round=.25),
                                           box("i", [lx, .41, D/2+.03], [.07, .052, .1], IRON_L, round=.2, mode="sub")]),
                             box("tongue", [lx, .415, D/2+.04], [.013, .08, .015], IRON_L, round=.6)], mirror="x"),
             *lock(D/2+.015, yg+.03, IRON_D, IRON, w=.13, h=.15, hasp_top=.08),
             grp("Handles", [box("eye", [W/2+.018, .33, .12], [.045, .055, .045], IRON_D, round=.25, mirror="z"),
                             box("leg", [W/2+.04, .27, .12], [.028, .13, .028], IRON_D, round=.6, mirror="z"),
                             box("grip", [W/2+.04, .215, 0], [.034, .034, .27], IRON_D, round=.8)], mirror="x")]
    leather = [wrap("Belt_r", lx, .065, .016, LEATHER), wrap("Belt_l", -lx, .065, .016, LEATHER),
               slot("Gap_belt", yg+.008, .012, .012, W+.062, D+.062),
               grp("Tails", [box("tail", [lx, .3, D/2+.027], [.055, .14, .018], LEATHER, round=.3),
                             box("keeper", [lx, .31, D/2+.03], [.082, .03, .028], LEATHER_D, round=.3),
                             grp("holes", [ball("h", [lx, 0, D/2+.037], .014, HOLE)], at=[0, .26, 0], repeat=lin(ny=2, sy=.038), mode="sub")], mirror="x")]
    return "Flat travelling chest: tall plank box on skids, flat overhanging lid, two iron straps and two buckled leather belts, corner plates, drop handles.", [L("Wood", wood), L("Metal", metal, .5, .7), L("Leather", leather, .65)]


def casket_carved():
    """Carved casket: bracket feet, moulded foot and cornice, relief scroll panels, hipped lid."""
    W, D = .7, .42; wd, hi, gr = "#6a4130", "#8d5d43", "#45291e"
    yb, yt = .11, .33            # body
    def cscroll(m, x, y, r, a):
        """C-scroll: a fine ring with a gap turned to angle a, a smaller curl and a bud inside."""
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def c(n, rr, w, turn):
            g = math.radians(a+turn)
            return grp(n, [cyl("o", [0, 0, 0], rr, .012, hi, axis="z"), cyl("i", [0, 0, 0], rr-w, .1, hi, axis="z", mode="sub"),
                           box("gap", [math.cos(g)*rr, math.sin(g)*rr, 0], [rr*.95, rr*.95, .1], hi, mode="sub", rotate=[0, 0, a+turn+45])], at=[x, y, 0])
        return grp(m, [c("outer", r, .0075, 0), c("curl", r*.56, .0065, 180), ball("bud", [x, y, 0], [r*.34, r*.34, .012], hi)])
    def ornament(m, at, **k):
        """The one ornament: four C-scrolls round a diamond boss, a leaf above and below, a long leaf to each side."""
        return grp(m, [grp("scrolls", [cscroll("s", .054, .04, .037, 215)], mirror="x"),
                       grp("scrolls_low", [cscroll("s", .054, -.04, .037, 145)], mirror="x"),
                       box("boss", [0, 0, 0], [.026, .026, .012], hi, rotate=[0, 0, 45]),
                       almond("leaf_up", [0, .048, 0], .012, .03, .012, hi), almond("leaf_dn", [0, -.048, 0], .012, .03, .012, hi),
                       grp("leaf_side", [almond("l", [0, 0, 0], .009, .026, .012, hi, rotate=[0, 0, 90])], at=[.104, 0, 0], mirror="x")], at=at, **k)
    cy = (yb+yt)/2
    body = [box("block", [0, cy, 0], [W, yt-yb, D], wd),
            box("front_field", [.17, cy, D/2], [.27, .16, .04], gr, mode="sub", mirror="xz"),
            box("end_field", [W/2, cy, 0], [.04, .16, .32], gr, mode="sub", mirror="x"),
            box("lid_gap", [0, yt-.006, D/2], [W+.1, .008, .016], HOLE, mode="sub", mirror="z")]
    orn = [grp("Front_back", [ornament("o", [.17, cy, D/2-.016])], mirror="xz"),
           grp("Ends", [grp("turn", [ornament("o", [0, 0, 0])], at=[W/2-.016, cy, 0], rotate=[0, 90, 0])], mirror="x"),
           box("stile", [0, cy, D/2-.002], [.05, .18, .016], wd, round=.2, mirror="z")]
    foot = [box("base", [0, .082, 0], [W+.07, .03, D+.07], wd, round=.25), box("base_step", [0, .103, 0], [W+.035, .022, D+.035], hi, round=.4),
            grp("bracket_feet", [box("foot", [W/2-.035, .04, D/2-.035], [.14, .072, .14], wd, round=.12),
                                 cyl("cove_f", [W/2-.11, .004, D/2], .055, .4, gr, axis="z", mode="sub"),
                                 cyl("cove_s", [W/2, .004, D/2-.11], .055, .4, gr, axis="x", mode="sub")], mirror="xz"),
            box("apron", [0, .062, D/2+.01], [.1, .03, .02], wd, round=.4, mirror="z")]
    # hipped lid
    yl, lh, inset = .375, .1, .1
    w2, d2 = W+.06, D+.06
    ang = math.degrees(math.atan2(lh, inset)); slant = math.hypot(lh, inset)
    cornice = [box("neck", [0, yt+.008, 0], [W+.025, .018, D+.025], hi, round=.4), box("cornice", [0, yt+.031, 0], [w2+.012, .03, d2+.012], wd, round=.3)]
    ct = yl-.012
    ny, nh = .15*inset/slant, .15*lh/slant      # cutter centres, pushed off the slope along its normal
    lid = grp("Lid", [box("hip", [0, ct+lh/2, 0], [w2, lh, d2], wd),
                      box("slope_f", [0, ct+lh/2+ny, d2/2-inset/2+nh], [w2+.4, .3, .6], wd, mode="sub", rotate=[ang, 0, 0], mirror="z"),
                      box("slope_e", [w2/2-inset/2+nh, ct+lh/2+ny, 0], [.6, .3, d2+.4], wd, mode="sub", rotate=[0, 0, -ang], mirror="x")])
    fz = d2/2-inset/2; ex = w2/2-inset/2; ph = .098
    def on_slopes(m, front, end, **k):
        """`front` / `end` shapes drawn flat (x along the edge, y up the slope, z out) laid on all four lid slopes."""
        tilt = [-(90-ang), 0, 0]
        return [grp(m+"_front", [grp("tilt", front, at=[0, ct+lh/2, fz], rotate=tilt)], mirror="z", **k),
                grp(m+"_ends", [grp("turn", [grp("tilt", end, rotate=tilt)], at=[ex, ct+lh/2, 0], rotate=[0, 90, 0])], mirror="x", **k)]
    pw_f, pw_e = .54, .28
    lid["children"] += on_slopes("Sunk", [box("panel", [0, 0, 0], [pw_f, ph, .018], gr)], [box("panel", [0, 0, 0], [pw_e, ph, .018], gr)], mode="sub")
    def border(pw): return grp("border", [box("o", [0, 0, -.002], [pw+.014, ph+.012, .014], hi), box("i", [0, 0, 0], [pw-.014, ph-.016, .1], hi, mode="sub")])
    def leaves(n, step):
        return grp("leaves", [almond("leaf", [0, 0, -.004], .017, .035, .012, hi), box("vein", [0, 0, .003], [.005, .046, .01], gr, mode="sub")], at=[0, 0, -.001], repeat=lin(nx=n, sx=step))
    carve = on_slopes("Relief", [border(pw_f), leaves(12, .043)], [border(pw_e), leaves(6, .042)])
    tw, td = w2-2*inset, d2-2*inset; ty = ct+lh
    fl = ty+.012                                   # floor of the sunk top panel
    def flat(n, kids, at): return grp(n, kids, at=at, rotate=[-90, 0, 0])
    petal = lambda i: grp(f"petal{i}", [almond("leaf", [0, .054, 0], .019, .037, .012, hi), box("vein", [0, .056, .006], [.005, .046, .008], gr, mode="sub")], rotate=[0, 0, 45*i])
    fx, fz_ = (tw-.07)/2, (td-.07)/2
    top = [grp("Top_panel", [box("slab", [0, ty+.009, 0], [tw-.012, .026, td-.012], hi, round=.2),
                             box("field", [0, fl+.02, 0], [tw-.07, .04, td-.07], gr, mode="sub")]),
           flat("Rosette", [*[petal(i) for i in range(8)], cyl("hub", [0, 0, 0], .021, .014, hi, axis="z", round=.3), ball("eye", [0, 0, .007], [.018, .018, .01], hi)], [0, fl+.004, 0]),
           grp("Fans", [grp("fan", [cyl("disc", [fx, fl+.003, fz_], .06, .01, hi),
                                    cyl("groove_o", [fx, fl+.008, fz_], .046, .008, gr, mode="sub"), cyl("inner", [fx, fl+.003, fz_], .04, .01, hi),
                                    *[box(f"ray{j}", [fx-math.cos(math.radians(a))*.042, fl+.008, fz_-math.sin(math.radians(a))*.042], [.05, .008, .005], gr, mode="sub", rotate=[0, -a, 0]) for j, a in enumerate((22.5, 45, 67.5))],
                                    box("quarter", [fx-.1, fl, fz_-.1], [.2, .1, .2], hi, mode="intersect")])], mirror="xz")]
    lockm = [grp("Escutcheon", [cyl("plate", [0, cy, D/2+.012], .038, .016, IRON_D, axis="z", round=.3), box("point", [0, cy-.032, D/2+.01], [.038, .038, .012], IRON_D, rotate=[0, 0, 45]),
                                cyl("eye", [0, cy+.008, D/2+.02], .009, .03, HOLE, axis="z", mode="sub"), box("ward", [0, cy-.008, D/2+.02], [.007, .026, .03], HOLE, mode="sub")]),
             grp("Catch", [box("catch", [0, yt+.012, D/2+.022], [.05, .05, .018], IRON, round=.25), ball("pin", [0, yt+.02, D/2+.032], .018, IRON_L)])]
    return "Carved casket: bracket feet and moulded foot, recessed fields with one raised four-scroll ornament, cornice, hipped lid with leaf rows in moulded panels and a rosette top.", [
        L("Wood", [*body, *orn, *foot, *cornice, lid, *carve, *top], .6), L("Metal", lockm, .5, .7)]


def strongbox():
    """Small squat iron box: riveted plates, brass edges and corners, thick lid, padlock."""
    W, D, yg, H = .4, .29, .175, .265
    y0 = .022
    body = [box("Body", [0, (y0+yg)/2, 0], [W, yg-y0, D], IRON, round=.04),
            box("shadow", [0, yg+.004, 0], [W-.03, .016, D-.03], HOLE),
            box("Lid", [0, (yg+.01+H)/2, 0], [W+.026, H-yg-.01, D+.026], IRON, round=.08),
            box("top_plate", [0, H, 0], [W-.09, .016, D-.09], IRON_D, round=.2),
            box("front_plate", [0, (y0+yg)/2, D/2], [W-.1, yg-y0-.055, .012], IRON_D, round=.1, mirror="z"),
            box("end_plate", [W/2, (y0+yg)/2, 0], [.012, yg-y0-.055, D-.1], IRON_D, round=.1, mirror="x")]
    def edges(m, w, d, ya, yb_, e=.028, post=True):
        k = [box("rail_x", [0, y, d/2-e/2+.006], [w+.012, e, e], BRASS, round=.2, mirror="z") for y in (ya+e/2-.004, yb_-e/2+.004)]
        for i, s in enumerate(k): s["name"] = f"rail_x{i}"
        for i, y in enumerate((ya+e/2-.004, yb_-e/2+.004)): k.append(box(f"rail_z{i}", [w/2-e/2+.006, y, 0], [e, e, d+.012], BRASS, round=.2, mirror="x"))
        k.append(box("post", [w/2-e/2+.006, (ya+yb_)/2, d/2-e/2+.006], [e, yb_-ya, e], BRASS, round=.2, mirror="xz"))
        return grp(m, k)
    brass = [edges("Body_edges", W, D, y0, yg), edges("Lid_edges", W+.026, D+.026, yg+.01, H, e=.026),
             corners("Corners", W+.008, D+.008, y0, yg, BRASS, s=.064, p=.01, rivet="#d0b064"),
             corners("Lid_corners", W+.034, D+.034, yg+.012, H+.004, BRASS, s=.056, p=.008, rivet="#d0b064"),
             grp("Feet", [box("foot", [W/2-.035, .013, D/2-.035], [.065, .026, .065], BRASS, round=.3)], mirror="xz")]
    f = D/2+.006
    rivets = [grp("Riv_front", [ball("r", [0, 0, f+.001], .014, IRON_L, mirror="z")], at=[0, y0+.045, 0], repeat=lin(nx=7, sx=.042)),
              grp("Riv_front_hi", [ball("r", [0, 0, f+.001], .014, IRON_L, mirror="z")], at=[0, yg-.045, 0], repeat=lin(nx=7, sx=.042)),
              grp("Riv_top", [ball("r", [0, H+.008, .082], .014, IRON_L, mirror="z")], repeat=lin(nx=7, sx=.044)),
              grp("Riv_end", [ball("r", [W/2+.007, 0, 0], .014, IRON_L, mirror="x")], at=[0, y0+.045, 0], repeat=lin(nz=4, sz=.052)),
              box("hinge", [.11, yg+.005, -D/2-.014], [.07, .034, .03], IRON_D, round=.5, mirror="x")]
    py = .082
    padlock = [box("hasp", [0, yg+.012, D/2+.022], [.05, .09, .012], BRASS, round=.2), ball("hasp_r", [0, yg+.04, D/2+.028], .016, "#d0b064"),
               box("staple", [0, yg-.022, D/2+.028], [.018, .018, .032], IRON_L, round=.4),
               grp("Shackle", [cyl("o", [0, 0, 0], .03, .014, IRON_L, axis="z", round=.4), cyl("i", [0, 0, 0], .018, .1, IRON_L, axis="z", mode="sub")], at=[0, py+.042, D/2+.036]),
               grp("Padlock", [box("case", [0, py, D/2+.036], [.084, .074, .036], BRASS, round=.25),
                               cyl("belly", [0, py-.022, D/2+.036], .042, .036, BRASS, axis="z", round=.15),
                               cyl("eye", [0, py-.012, D/2+.055], .01, .03, HOLE, axis="z", mode="sub"),
                               box("ward", [0, py-.031, D/2+.055], [.008, .028, .03], HOLE, mode="sub")]),
               grp("Handles", [box("eye", [W/2+.014, .125, .055], [.024, .03, .024], BRASS, round=.3, mirror="z"),
                               box("leg", [W/2+.024, .104, .055], [.015, .05, .015], BRASS, round=.6, mirror="z"),
                               box("grip", [W/2+.024, .082, 0], [.018, .018, .128], BRASS, round=.8)], mirror="x")]
    return "Strongbox: squat box of riveted iron plates with a thick lid, brass edges and corner plates, hasp and padlock, end handles, hinges.", [
        L("Metal", [*body, *rivets], .55, .75), L("Accent", [*brass, *padlock], .4, .85)]


ALL = {"chest_domed_iron": "storage", "chest_plank": "storage", "trunk_leather": "storage", "chest_brass": "storage",
       "chest_flat_strapped": "storage", "casket_carved": "storage", "strongbox": "treasure"}
if __name__ == "__main__":
    for i, cat in ALL.items():
        if len(sys.argv) > 1 and i not in sys.argv[1:]: continue
        about, layers = globals()[i]()
        d = ROOT/"fantasy/props"/cat/i/"candidates"; d.mkdir(exist_ok=True)
        json.dump({"about": about, "layers": layers}, open(d/(("c02" if i in ("trunk_leather", "casket_carved") else "c01")+".json"), "w"))
