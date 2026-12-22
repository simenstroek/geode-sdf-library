"""Open-world fantasy, props.  python tools/designs/fantasy_props.py [id ...]"""
import sys
from fantasy_architecture import *
LEA, RED, PAPER, WAX, GRN, COAL = "#7a4a30", "#8c2f3a", "#d9c9a0", "#a8322e", "#6fae5a", "#3a3d3f"

def shingled_gable(w, d, y, ang, rows, per, c1, c2, t=.06):
    """Small gable roof, ridge along x: one slope of shingle courses, mirrored in z."""
    H = d*math.tan(math.radians(ang)); LEN = d/math.cos(math.radians(ang)); st = LEN/rows
    side = [box("deck", [0, 0, 0], [w-.06, .07, LEN+.05], c2)]
    for i in range(rows):
        m = per-(i % 2); p = w/per
        side.append(grp(f"course_{i+1}", [box("shingle", [0, 0, 0], [p-.015, t, st*1.4], c1 if i % 2 else c2, round=.12, repeat=lin(m, 1, 1, p, 0, 0))], at=[0, t+.01, LEN/2-st*(i+.5)], rotate=[5, 0, 0]))
    return grp("Roof", [grp("slope", side, at=[0, y+H/2, d/2], rotate=[ang, 0, 0])], mirror="z"), y+H

def street_waystone():
    tilt = dict(at=[0, .16, 0], rotate=[0, 0, 5])
    stone = [grp("Megalith", [box("mass", [0, 1.18, 0], [1.10, 2.40, .52], ST, cone=.30, round=.05), box("break_top", [-.42, 2.42, 0], [.9, .5, 1.2], ST, mode="sub", rotate=[0, 0, 28]), box("break_top_2", [.50, 2.44, .1], [.5, .4, 1.2], ST, mode="sub", rotate=[0, 12, -34]),
                               box("chip_side", [.58, 1.15, .28], [.24, .5, .3], ST, mode="sub", rotate=[10, 35, 8]), box("chip_low", [-.60, .55, .25], [.26, .4, .3], ST, mode="sub", rotate=[-12, -35, 6]),
                               grp("eye_ring", [cyl("o", [0, 1.78, 0], .33, 1, DK, axis="z"), cyl("i", [0, 1.78, 0], .285, 2, DK, axis="z", mode="sub"), box("skin", [0, 1.78, 0], [1, 1, .30], DK, mode="sub")], mode="sub"),
                               almond("eye", [0, 1.78, 0], .15, .235, 2, DK, mode="sub"),
                               grp("runes", [rune("a", [0, 1.18, .245], .30, 0, DK, d=.10, mode="add"), rune("b", [0, .80, .255], .30, 3, DK, d=.10, mode="add"), rune("c", [0, .42, .265], .30, 1, DK, d=.10, mode="add")], mirror="z", mode="sub"),
                               box("rune_border", [.26, .80, .255], [.03, 1.15, .07], DK, mode="sub", mirror="xz")], **tilt),
             grp("Footing", [S("polygon", "slab", [0, .09, 0], [1.6, .18, 1.6], DK, points=7, round=.12), box("rock_a", [.55, .20, .30], [.42, .34, .36], ST, rotate=[14, 30, 10], round=.12), box("rock_b", [-.56, .18, .28], [.36, .30, .40], DR, rotate=[-8, 50, 12], round=.12),
                             box("rock_c", [-.40, .18, -.42], [.44, .30, .34], ST, rotate=[10, -20, -8], round=.12), box("rock_d", [.46, .16, -.40], [.32, .26, .36], DR, rotate=[0, 25, 14], round=.12), box("ground", [0, 3, 0], [6, 6, 6], DK, mode="intersect")])]
    metal = [grp("Eye_metal", [almond_ring("ring", [0, 1.78, 0], .13, .215, .035, .46, BZ), grp("claws", [box("claw", [.11, 1.78, .20], [.10, .05, .10], BZ, round=.2)], mirror="xz")], **tilt)]
    glass = [grp("Eye_gem", [almond("gem", [0, 1.78, 0], .115, .20, .22, CY, round=.4)], **tilt)]
    return "Mass: one tapered block, tilted as a group. Cut: broken top, chips, pierced almond eye, ring groove, runes on both faces. Crystal held in the eye by a bronze ring.", [L("Stone", stone, .95), L("Metal", metal, .35, 1), L("Glass", glass, .1)]

def street_portal_ring():
    Y, RO, RI = 2.12, 1.72, 1.24
    stone = [grp("Ring", [cyl("disc", [0, Y, 0], RO, .52, ST, axis="z", round=.04), cyl("bore", [0, Y, 0], RI, 2, ST, axis="z", mode="sub"), box("joints", [0, Y, 0], [.04, .8, 2], ST, mode="sub", repeat=rad(12, (RO+RI)/2, "z")),
                          grp("face_groove", [cyl("o", [0, Y, .26], 1.335, .07, DK, axis="z", mirror="z"), cyl("i", [0, Y, 0], 1.295, 2, DK, axis="z", mode="sub")], mode="sub")]),
             grp("Ring_core", [cyl("o", [0, Y, 0], RO-.05, .42, DK, axis="z"), cyl("i", [0, Y, 0], RI+.05, 2, DK, axis="z", mode="sub")]),
             *[grp(f"Runes_{k+1}", [grp("r", [rune("g", [0, 0, .26], .26, k, DK, d=.10, mode="add")], repeat=rad(4, 1.53, "z"))], at=[0, Y, 0], rotate=[0, 0, 15+30*k], mode="sub") for k in (0, 2)],
             grp("Dais", [box("step_1", [0, .11, 0], [4.0, .22, 2.0], DK, round=.10), box("step_2", [0, .31, 0], [3.3, .20, 1.45], ST, round=.10), box("step_3", [0, .49, 0], [2.6, .18, 1.0], DR, round=.10),
                          box("joints", [0, .11, .98], [.035, .4, .1], DK, mode="sub", mirror="z", repeat=lin(4, 1, 1, .95, 0, 0)), box("joints_2", [0, .32, .70], [.035, .3, .1], ST, mode="sub", mirror="z", repeat=lin(3, 1, 1, .95, 0, 0))]),
             grp("Horn_buttress", [horn("horn", [-.15, 1.98, 0], 2.02, .34, .12, -62, 8, .70, DR, round=.04)], mirror="x"), grp("Crown", [box("key", [0, Y+RO-.06, 0], [.46, .62, .66], DR, rotate=[180, 0, 0], cone=.22, round=.05)])]
    metal = [grp("Bezels", [grp("b", [cyl("bezel", [0, 0, 0], .15, .62, BZ, axis="z", round=.1)], repeat=rad(4, 1.50, "z"))], at=[0, Y, 0], rotate=[0, 0, 45]),
             grp("Inner_band", [cyl("o", [0, Y, 0], RI+.01, .22, BZ, axis="z"), cyl("i", [0, Y, 0], RI-.05, 1, BZ, axis="z", mode="sub"), box("notch", [0, Y, 0], [.10, .2, 1], BZ, mode="sub", repeat=rad(24, RI-.09, "z"))])]
    glass = [grp("Studs", [grp("g", [ball("stud", [0, 0, .29], [.20, .20, .16], CY, mirror="z")], repeat=rad(4, 1.50, "z"))], at=[0, Y, 0], rotate=[0, 0, 45]), grp("Crown_gem", [almond("gem", [0, Y+RO-.05, .31], .09, .17, .10, CY, round=.3)], mirror="z")]
    return "Mass: a thick disc with a bore on a stepped dais. Cut: twelve joints, face groove, two rune shapes each repeated four times round. Horn buttresses mirrored.", [L("Stone", stone, .9), L("Metal", metal, .35, 1), L("Glass", glass, .1)]

def street_wishing_well():
    roof, top = shingled_gable(2.0, .82, 1.96, 40, 5, 7, SL, SL2)
    stone = [cyl("Drum", [0, .44, 0], .82, .76, ST), cyl("Rim", [0, .88, 0], .92, .18, DR, round=.2), cyl("Foot", [0, .08, 0], .98, .16, DK, round=.15), cyl("Shaft", [0, .8, 0], .56, 1.1, DK, mode="sub"),
             ring("Bed", .465, .50, 1.2, .77, ST, mode="sub"), box("Heads", [0, .30, 0], [.035, .36, .12], ST, mode="sub", repeat=rad(10, .82)), grp("Heads_b", [box("h", [0, .64, 0], [.035, .32, .12], ST, repeat=rad(10, .82))], rotate=[0, 18, 0], mode="sub"),
             box("Rim_joints", [0, .88, 0], [.03, .3, .5], DR, mode="sub", repeat=rad(10, .80)), grp("Rune_plaques", [almond("p", [0, .50, 0], .15, .23, .14, DR), rune("r", [0, .50, .07], .22, 2, DK, d=.05)], repeat=rad(4, .82))]
    wood = [grp("Posts", [box("post", [.80, 1.46, 0], [.17, 1.30, .20], WD, round=.08), box("foot", [.80, .99, 0], [.24, .10, .30], WL, round=.12)], mirror="x"), box("Tie_beam", [0, 2.06, 0], [1.98, .17, .19], WD, round=.08),
            grp("Braces", [horn("brace", [.24, 1.46, 0], .56, .13, .07, 0, 84, .13, WL)], mirror="x"), box("Ridge", [0, top+.06, 0], [2.1, .15, .16], WD, round=.1), grp("Gable_fill", [grp("tri", [box("b", [.91, 2.36, 0], [.08, .62, .9], WL), grp("cut", [box("c", [0, 1, 0], [6, 2, 4], WL)], at=[0, 1.93, .82], rotate=[40, 0, 0], mode="sub"), grp("cut2", [box("c", [0, 1, 0], [6, 2, 4], WL)], at=[0, 1.93, -.82], rotate=[-40, 0, 0], mode="sub")])], mirror="x"),
            cyl("Windlass", [0, 1.36, 0], .095, 1.56, WL, axis="x", round=.05), grp("Bucket", [lathe("pail", [0, 1.0-.02, 0], [[.12, -.14], [.17, .14]], WL), cyl("hollow", [0, 1.10, 0], .135, .2, WD2, mode="sub")])]
    metal = [grp("Rope", [cyl("coil", [0, 1.36, 0], .125, .05, BZ2, axis="x", round=.5, repeat=lin(5, 1, 1, .05, 0, 0)), cyl("drop", [0, 1.20, 0], .025, .30, BZ2)]), grp("Bucket_bands", [ring("b", .90, .935, .160, .12, BZ), ring("b2", 1.05, 1.085, .18, .14, BZ), box("bail", [0, 1.10, 0], [.34, .035, .04], BZ, round=.3)]),
             grp("Crank", [cyl("axle", [.98, 1.36, 0], .035, .26, BZ, axis="x"), box("arm", [1.09, 1.26, 0], [.05, .26, .06], BZ, round=.2), cyl("grip", [1.18, 1.15, 0], .035, .18, WD, axis="x", round=.4)]), grp("Ridge_caps", [ball("cap", [1.06, top+.06, 0], .20, BZ)], mirror="x")]
    glass = [cyl("Water", [0, .55, 0], .57, .06, CY2)]
    return "Mass: drum and rim. Cut: shaft, joints. Roof: one slope of shingle courses mirrored in z. Posts, horn braces and ridge caps mirrored in x.", [L("Stone", stone, .9), L("Wood", wood, .8), L("Tile", [roof], .7), L("Metal", metal, .4, 1), L("Glass", glass, .05)]

def street_quest_board():
    roof, top = shingled_gable(2.36, .42, 2.0, 40, 3, 9, SL, SL2)
    stone = [grp("Feet", [box("foot", [.94, .17, 0], [.50, .34, .62], ST, round=.08, cone=.15), box("base", [.94, .05, 0], [.60, .10, .74], DK, round=.12), rune("r", [.94, .19, .285], .20, 4, DK, d=.07)], mirror="x")]
    wood = [grp("Posts", [box("post", [.94, 1.16, 0], [.20, 1.86, .22], WD, round=.06), horn("knee", [.38, 1.62, 0], .55, .12, .06, 0, 78, .13, WL), box("arm", [.94, 1.98, 0], [.18, .13, .74], WD, round=.08)], mirror="x"),
            grp("Board", [box("planks", [0, 1.22, 0], [1.72, .245, .09], WL, round=.12, repeat=lin(1, 4, 1, 0, .25, 0))]), box("Rail_top", [0, 1.76, 0], [1.9, .13, .17], WD, round=.08), box("Rail_low", [0, .68, 0], [1.9, .13, .17], WD, round=.08), box("Ledge", [0, .76, .13], [1.7, .05, .18], WD, round=.1),
            box("Ridge", [0, top+.05, 0], [2.46, .13, .14], WD, round=.1), box("Plate", [0, 2.02, 0], [2.0, .12, .3], WD2)]
    sheet = lambda n, x, y, w, h, r, c=PAPER: grp(n, [box("sheet", [0, 0, 0], [w, h, .035], c, round=.1), box("torn", [w*.42, -h*.5, 0], [w*.4, h*.16, .2], c, mode="sub", rotate=[0, 0, 24]), box("lines", [0, h*.06, .018], [w*.66, .016, .014], LEA, mode="sub", repeat=lin(1, 4, 1, 0, h*.15, 0)), box("title", [0, h*.38, .018], [w*.4, .03, .014], LEA, mode="sub")], at=[x, y, .062], rotate=[0, 0, r])
    acc = [sheet("Notice_big", -.42, 1.27, .50, .68, 3), sheet("Notice_mid", .16, 1.40, .38, .46, -5), sheet("Notice_low", .24, .98, .42, .30, 4), sheet("Bounty", .62, 1.28, .32, .50, -3),
           *[cyl(f"Seal_{i}", [x, y, .09], .045, .03, WAX, axis="z", round=.4) for i, (x, y) in enumerate([(-.40, 1.01), (.17, 1.23), (.62, 1.09)])], box("Scroll_body", [-.35, .83, .15], [.02, .02, .02], PAPER), cyl("Scroll", [-.42, .825, .15], .045, .42, PAPER, axis="x", round=.1), cyl("Scroll_tie", [-.42, .825, .15], .05, .06, RED, axis="x")]
    metal = [*[ball(f"Pin_{i}", [x, y, .09], [.05, .05, .045], BZ) for i, (x, y) in enumerate([(-.44, 1.57), (.14, 1.60), (.23, 1.11), (.61, 1.50)])], grp("Corner_plates", [box("plate", [.82, 1.50, 0], [.16, .10, .20], BZ, round=.1), box("plate2", [.82, .94, 0], [.16, .10, .20], BZ, round=.1)], mirror="x"),
             grp("Crest", [almond("c", [0, 2.06, .40], .10, .16, .10, BZ), almond("gem", [0, 2.06, .44], .055, .10, .08, CY, round=.3)]) , box("Crest_arm", [0, 2.03, .26], [.10, .08, .28], BZ)]
    return "Mass: posts, rails and one plank repeated four times. Roof: one slope mirrored. Notices are thick slabs with cut lines and torn corners, pinned and sealed.", [L("Stone", stone, .9), L("Wood", wood, .8), L("Tile", [roof], .7), L("Accent", acc, .9), L("Metal", metal, .4, 1)]

def furn_alchemy_table():
    T = .86
    wood = [box("Top", [0, T-.05, 0], [1.8, .10, .78], WD, round=.12), box("Top_planks", [0, T, 0], [1.9, .02, .012], WD2, mode="sub", repeat=lin(1, 1, 2, 0, 0, .26)), box("Apron", [0, T-.17, 0], [1.56, .15, .60], WL, round=.05),
            grp("Trestles", [horn("leg", [.62-.42, .40, 0], .62, .17, .12, -40, 42, .60, WD, round=.05), box("foot", [.66, .05, 0], [.24, .10, .74], WD, round=.15), box("pierce", [.80, .42, 0], [1, .34, .26], WD2, mode="sub", round=.4)], mirror="x"), box("Stretcher", [0, .30, 0], [1.44, .11, .16], WL, round=.1),
            grp("Shelf", [box("upright", [.80, 1.21, -.31], [.09, .72, .15], WD, round=.08), horn("cap", [.62, 1.50, -.31], .22, .07, .03, 0, 100, .13, WL)], mirror="x"), box("Shelf_low", [0, 1.18, -.30], [1.62, .055, .19], WL, round=.1), box("Shelf_high", [0, 1.50, -.30], [1.62, .055, .19], WL, round=.1), box("Shelf_back", [0, 1.21, -.385], [1.6, .66, .03], WD2)]
    fl = lambda n, x, y, z, s, c, p: lathe(n, [x, y+.5*s, z], [[r*s, (h-.5)*s] for r, h in p], c)
    RND, CON, TALL = [[.20, 0], [.44, .22], [.40, .42], [.13, .64], [.11, .90], [.17, 1]], [[.42, 0], [.42, .08], [.12, .68], [.11, .90], [.16, 1]], [[.20, 0], [.22, .08], [.22, .66], [.10, .80], [.14, 1]]
    glass = [fl("Flask_round", -.28, T, .06, .32, CY, RND), fl("Flask_cone", .02, T, .18, .25, GRN, CON), *[fl(f"Shelf_bottle_{i}", x, y, -.29, s, c, p) for i, (x, y, s, c, p) in enumerate([(-.62, 1.205, .24, CY2, TALL), (-.44, 1.205, .20, GRN, RND), (-.22, 1.205, .24, RED, CON), (.10, 1.205, .25, CY, TALL), (.30, 1.205, .21, RED, RND), (.60, 1.205, .24, GRN, TALL), (-.52, 1.525, .24, GRN, CON), (-.24, 1.525, .22, CY, RND), (.50, 1.525, .24, CY2, TALL)])],
             grp("Burner_crystal", [crystal("a", [0, 0, 0], .045, .17, CY), crystal("b", [.05, 0, .01], .03, .11, CY2, rot=(0, 0, -18)), crystal("c", [-.05, 0, .01], .03, .12, CY2, rot=(0, 0, 18))], at=[.66, T+.05, .16])]
    metal = [grp("Burner", [cyl("dish", [.66, T+.03, .16], .12, .06, BZ, round=.3), box("legs", [.66, T+.13, .16], [.03, .24, .03], BZ, repeat=rad(3, .11)), ring("ring", T+.235, T+.265, .13, .085, BZ, at=[.66, 0, .16])]), lathe("Cauldron", [.66, T+.36, .16], [[.07, -.11], [.14, -.04], [.14, .05], [.115, .08], [.14, .11]], COAL), cyl("Cauldron_brew", [.66, T+.45, .16], .10, .10, GRN, mode="sub"),
             grp("Corner_straps", [box("s", [.86, T-.05, .35], [.10, .115, .10], BZ, round=.1)], mirror="xz"), box("Flask_stand", [-.28, T+.012, .06], [.20, .03, .20], BZ, round=.2)]
    acc = [grp("Open_book", [box("cover", [0, .02, 0], [.44, .03, .30], RED, round=.1), box("page", [.105, .055, 0], [.20, .05, .27], PAPER, round=.25, mirror="x", rotate=[0, 0, -6]), box("lines", [.105, .082, 0], [.14, .02, .012], LEA, mode="sub", mirror="x", repeat=lin(1, 1, 5, 0, 0, .042))], at=[-.62, T, .20], rotate=[0, 14, 0]),
           grp("Book_stack", [box("b1", [0, .035, 0], [.24, .07, .18], GRN, round=.1), box("b2", [.01, .10, 0], [.21, .06, .16], LEA, round=.1, rotate=[0, 14, 0])], at=[.18, 1.525, -.29])]
    stone = [grp("Mortar", [lathe("bowl", [0, .07, 0], [[.06, -.07], [.05, -.04], [.10, .07]], DR), cyl("hollow", [0, .13, 0], .075, .10, DK, mode="sub"), cyl("pestle", [.035, .15, 0], .02, .20, ST, rotate=[0, 0, -28], round=.8)], at=[.32, T, .14])]
    return "Mass: slab top on two horn-shaped trestles. Bottles: three lathe profiles, reused at different sizes. Cut: plank lines, trestle piercing, book lines.", [L("Wood", wood, .8), L("Glass", glass, .1), L("Metal", metal, .4, 1), L("Accent", acc, .8), L("Stone", stone, .9)]

def furn_crystal_throne():
    stone = [box("Step_1", [0, .09, .12], [1.8, .18, 1.6], DK, round=.10), box("Step_2", [0, .26, .02], [1.44, .16, 1.24], ST, round=.10), box("Seat_block", [0, .56, 0], [1.10, .46, .86], ST, round=.04), box("Seat_recess", [0, .54, .44], [.70, .30, .10], DK, mode="sub", round=.1),
             grp("Back", [almond("slab", [0, 1.42, -.32], .52, 1.12, .24, ST), box("cut_low", [0, .2, 0], [3, .8, 3], ST, mode="sub")]), almond("Back_recess", [0, 1.42, -.18], .36, .86, .10, DK, mode="sub"), almond_ring("Back_moulding", [0, 1.42, -.20], .40, .92, .035, .07, DR),
             grp("Arms", [box("arm", [.56, .98, .04], [.24, .14, .90], DR, round=.15), box("side", [.56, .72, .02], [.18, .46, .74], ST, round=.05), box("side_panel", [.655, .70, .02], [.06, .28, .44], DK, mode="sub", round=.2), cyl("scroll", [.56, .95, .47], .13, .25, DR, axis="x", round=.1), cyl("scroll_eye", [.56, .95, .47], .06, .4, DK, axis="x", mode="sub")], mirror="x"),
             rune("Seat_rune_mid", [0, .53, .40], .20, 0, DR, mode="add", d=.05), grp("Seat_runes", [rune("r", [.23, .53, .40], .17, 2, DR, mode="add", d=.05)], mirror="x")]
    fan = [(0, 1.05, .13, 0), (1, .95, .115, 17), (1, .82, .10, 34), (1, .62, .085, 52)]
    glass = [grp("Crystal_fan", [crystal("mid", [0, 0, 0], .13, 1.62, CY), *[grp(f"side_{i}", [crystal("c", [0, 0, 0], r, h+.55, CY if i % 2 else CY2)], rotate=[0, 0, -a]) for i, (_, h, r, a) in enumerate(fan[1:])]], at=[0, 1.12, -.42], mirror="x"),
             grp("Back_gem", [almond("g", [0, 1.98, -.20], .09, .15, .12, CY, round=.3)]), grp("Arm_gems", [ball("g", [.56, .95, .47], [.30, .10, .10], CY2)], mirror="x")]
    metal = [almond_ring("Gem_bezel", [0, 1.98, -.21], .09, .15, .03, .08, BZ), box("Step_band", [0, .345, .02], [1.18, .03, .95], BZ), grp("Arm_straps", [box("s", [.56, .98, -.02], [.26, .16, .08], BZ, round=.1)], mirror="x"), box("Crystal_clamp", [0, 1.10, -.46], [1.0, .24, .20], BZ, round=.15), box("Clamp_studs", [0, 1.10, -.57], [.07, .07, .05], BZ2, round=.3, repeat=lin(5, 1, 1, .2, 0, 0))]
    acc = [box("Cushion", [0, .84, .06], [.84, .12, .74], RED, round=.6), box("Cushion_seam", [0, .84, .44], [1, .014, .06], RED, mode="sub"), almond("Back_pad", [0, 1.36, -.19], .29, .62, .11, RED, round=.5), grp("Pad_button", [ball("b", [0, 1.36+dy, -.135], .05, BZ) for dy in (-.22, .06, .34)])]
    return "Mass: stepped base, seat block and a pointed-oval back (one folded cylinder). Cut: recesses, scroll eyes. Crystal fan: one side built and mirrored, clamped behind the back.", [L("Stone", stone, .9), L("Glass", glass, .1), L("Metal", metal, .35, 1), L("Accent", acc, .8)]

def cont_dragon_chest():
    W, D, Y = 1.16, .68, .46
    wood = [box("Body", [0, .27, 0], [W, .38, D], WD, round=.04), box("Body_planks", [0, .27, D/2], [W+.1, .016, .03], WD2, mode="sub", mirror="z", repeat=lin(1, 2, 1, 0, .13, 0)),
            grp("Lid", [cyl("barrel", [0, Y+.03, 0], D/2+.012, W, WL, axis="x"), box("top_only", [0, Y+.53, 0], [2, 1, 2], WL, mode="intersect"), grp("staves", [box("s", [0, .355, 0], [W+.1, .03, .016], WD2)], at=[0, Y+.03, 0], rotate=[22.5, 0, 0], mode="sub"), *[grp(f"stave_{i}", [box("s", [0, .355, 0], [W+.1, .03, .016], WD2)], at=[0, Y+.03, 0], rotate=[a, 0, 0], mode="sub") for i, a in enumerate((0, -22.5, 45, -45, 67.5, -67.5))]])]
    metal = [grp("Ribs", [grp("rib", [cyl("arc", [0, Y+.03, 0], D/2+.05, .11, BZ, axis="x", round=.1), box("top", [0, Y+.53, 0], [2, 1, 2], BZ, mode="intersect")]), box("low", [0, .27, 0], [.11, .40, D+.07], BZ, round=.06)], repeat=lin(3, 1, 1, .50, 0, 0)),
             box("Rim_low", [0, Y-.03, 0], [W+.05, .05, D+.05], BZ2, round=.1), box("Rim_lid", [0, Y+.055, 0], [W+.07, .05, D+.08], BZ, round=.1),
             grp("Teeth", [box("tooth", [0, Y-.005, D/2+.035], [.07, .11, .05], PAPER, rotate=[180, 0, 0], cone=.85, repeat=lin(8, 1, 1, .135, 0, 0))]), grp("Teeth_side", [box("t", [W/2+.03, Y-.005, 0], [.05, .11, .07], PAPER, rotate=[180, 0, 0], cone=.85, repeat=lin(1, 1, 4, 0, 0, .15))], mirror="x"),
             grp("Lock", [almond("plate", [0, .41, D/2+.06], .11, .17, .07, BZ, round=.1), cyl("hole", [0, .43, D/2+.09], .025, .08, COAL, axis="z", mode="sub"), box("slot", [0, .385, D/2+.09], [.022, .08, .08], COAL, mode="sub")]),
             grp("Claw_feet", [box("leg", [W/2-.05, .10, D/2-.05], [.17, .16, .17], BZ, round=.2), grp("toes", [box("toe", [W/2-.05, .045, D/2+.055], [.045, .09, .13], BZ2, round=.5, repeat=lin(3, 1, 1, .055, 0, 0))])], mirror="xz"),
             grp("Handles", [box("plate", [W/2+.01, .30, 0], [.04, .10, .26], BZ, round=.2), {"name": "ring", "preset": "torus", "at": [W/2+.06, .25, 0], "major": .085, "minor": .02, "axis": "x", "color": BZ2}], mirror="x"),
             grp("Eyes", [horn("brow", [.25, .70, D/2-.03], .13, .05, .03, 30, 150, .16, BZ)], mirror="x"), grp("Rivets", [hexbolt("r", [.50, 0, D/2+.045], .022, BZ2, repeat=lin(1, 2, 1, 0, .20, 0))], at=[0, .27, 0], mirror="x")]
    acc = [grp("Eye_gems", [ball("gem", [.25, .725, D/2-.06], [.13, .10, .16], CY)], mirror="x"), box("Tongue_strap", [0, .56, D/2+.045], [.12, .17, .05], RED, round=.2)]
    return "Mass: box body, half-cylinder lid. Cut: planks and stave lines. Repeats: three ribs, teeth. The lid seam is the jaw: rims, teeth, brows with crystal eyes, claw feet (one, mirrored xz).", [L("Wood", wood, .8), L("Metal", metal, .35, 1), L("Accent", acc, .3)]

def tech_rune_forge():
    hx = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=6, rotate=[0, 30, 0], **k)   # flat faces to the front
    F = dict(at=[-.12, 0, 0])
    stone = [grp("Hearth", [hx("base", .10, .98, .20, DK, round=.06), hx("body", .48, .84, .62, ST), hx("rim", .84, .95, .16, DR, round=.08), hx("bowl", .92, .64, .5, DK, mode="sub"), hx("floor", .70, .66, .06, COAL),
                               grp("fire_door", [almond("d", [0, .46, .02], .17, .25, .5, DK)], repeat=rad(3, .80), mode="sub"), grp("door_frame", [almond_ring("f", [0, .46, -.02], .17, .25, .055, .14, DR)], repeat=rad(3, .73))], **F),
             grp("Hood_horns", [grp("h", [grp("turn", [horn("horn", [.38, 1.32, 0], .52, .17, .17, 106, 252, .20, DR, round=.04)], rotate=[0, -90, 0])], repeat=rad(3, .55))], at=[-.12, 0, 0], rotate=[0, 60, 0]),
             grp("Hood", [lathe("skirt", [0, 2.02, 0], [[.80, -.26], [.74, -.16], [.36, .20], [.30, .36]], ST), lathe("hollow", [0, 1.95, 0], [[.72, -.24], [.20, .24]], COAL, mode="sub"), cyl("lip", [0, 1.78, 0], .84, .11, DR, round=.2), cyl("lip_hole", [0, 1.76, 0], .70, .20, COAL, mode="sub"), cyl("stack", [0, 2.45, 0], .29, .34, ST), cyl("stack_lip", [0, 2.58, 0], .36, .11, DR, round=.2), cyl("flue", [0, 2.6, 0], .19, .5, COAL, mode="sub")], **F)]
    glass = [grp("Fire_bed", [crystal("a", [0, 0, 0], .11, .50, CY), crystal("b", [.22, 0, .08], .09, .34, CY2, rot=(0, 0, -20)), crystal("c", [-.20, 0, .12], .09, .36, CY, rot=(8, 0, 20)), crystal("d", [.04, 0, .26], .08, .28, CY2, rot=(24, 0, 0)), crystal("e", [-.06, 0, -.24], .09, .32, CY2, rot=(-20, 0, 6)), crystal("f", [.28, 0, -.16], .07, .26, CY, rot=(-14, 0, -24))], at=[-.12, .72, 0]), grp("Ember_core", [cyl("core", [0, .46, 0], .50, .40, CY2)], **F)]
    metal = [grp("Hood_band", [ring("band", 2.28, 2.36, .345, .25, BZ)], **F), grp("Rim_runes", [rune("r", [0, .84, .0], .13, 1, BZ, mode="add", d=.05)], repeat=rad(6, .95*math.cos(math.pi/6)), **F),
             grp("Anvil", [box("waist", [0, .60, 0], [.20, .16, .16], COAL, round=.1), box("foot", [0, .50, 0], [.34, .07, .24], COAL, round=.1), box("head", [0, .73, 0], [.38, .13, .20], COAL, round=.06), box("horn", [.30, .74, 0], [.09, .26, .13], COAL, rotate=[0, 0, -90], cone=.8, round=.1), box("hardy", [-.12, .80, 0], [.05, .06, .05], DK, mode="sub")], at=[1.02, 0, .42], rotate=[0, -20, 0])]
    wood = [grp("Stump", [cyl("log", [1.02, .24, .42], .27, .48, WL, round=.05), box("bark", [1.02, .24, .42], [.05, .5, .05], WD2, mode="sub", repeat=rad(12, .275)), cyl("root", [1.02, .05, .42], .33, .10, WD2, round=.3)]), box("Plank_tie", [.72, .05, .28], [.7, .10, .5], WD, round=.08)]
    return "Mass: six-sided hearth, turned hood. Cut: bowl, three almond fire doors onto a lit core, hood hollow and flue. Repeats: doors, horns, rim runes, all radial. Anvil group on a stump.", [L("Stone", stone, .9), L("Glass", glass, .1), L("Metal", metal, .4, 1), L("Wood", wood, .85)]

def light_crook_lantern():
    LX, LY = .62, 2.02
    stone = [S("polygon", "Foot", [0, .10, 0], [.78, .20, .78], DK, points=6, round=.08), box("Rune_stone", [0, .44, 0], [.46, .52, .46], ST, cone=.22, round=.05), *[grp(f"Rune_{i}", [rune("r", [0, .46, .195], .28, i, DK, d=.08, mode="add")], rotate=[0, 90*i, 0], mode="sub") for i in range(4)]]
    wood = [box("Post", [0, 1.42, 0], [.19, 1.6, .19], WD, round=.08), box("Post_edges", [.095, 1.40, .095], [.05, 1.1, .05], WD, mode="sub", rotate=[0, 45, 0], mirror="xz"), horn("Crook", [.42, 2.14, 0], .52, .18, .09, 40, 180, .17, WD, round=.05), horn("Crook_tip", [.42, 2.14, 0], .52, .11, .07, 4, 46, .15, WL, round=.05),horn("Back_horn", [.02, 2.12, 0], .34, .04, .17, 128, 255, .12, WL, round=.05)]
    metal = [box("Band_low", [0, .74, 0], [.25, .10, .25], BZ, round=.1), box("Band_high", [0, 1.98, 0], [.24, .12, .24], BZ, round=.1),
             grp("Lantern", [cyl("hanger", [.28, .34, 0], .035, .14, BZ), cyl("cap_knob", [.28, .29, 0], .08, .08, BZ, round=.4), lathe("cap", [.28, .20, 0], [[.27, -.07], [.24, -.04], [.08, .08]], BZ), cyl("base", [.28, -.34, 0], .20, .08, BZ, round=.2), cyl("base_2", [.28, -.41, 0], .12, .08, BZ, round=.3), ball("drop", [.28, -.47, 0], .10, BZ),box("bars", [.28, -.08, 0], [.045, .48, .045], BZ, round=.1, repeat=rad(6, .19)), ring("belt", -.105, -.055, .225, .165, BZ, at=[.28, 0, 0])], at=[LX, LY, 0])]
    glass = [crystal("Lantern_crystal", [LX+.28, LY-.32, 0], .125, .50, CY)]
    return "Mass: tapered rune stone and a chamfered post. The crook is two horn cuts (disc minus off-centre disc) about one centre, carrying a cage: one bar repeated round a crystal.", [L("Stone", stone, .9), L("Wood", wood, .8), L("Metal", metal, .35, 1), L("Glass", glass, .05)]

IDS = {f.__name__: f for f in (street_waystone, street_portal_ring, street_wishing_well, street_quest_board, furn_alchemy_table, furn_crystal_throne, cont_dragon_chest, tech_rune_forge, light_crook_lantern)}
if __name__ == "__main__": write(sys.argv[1:] or IDS, IDS)
