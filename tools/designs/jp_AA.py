"""Japanese set, batch AA (kyosoku armrest, writing desk, chabudai, box bellows).  python tools/designs/jp_AA.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

def cap(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, IRON, IRON2, BRONZE, GOLD = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45", "#555b63", "#6f7f5f", "#c39a3c"
FRONT_W = "#c99c6a"
LAC, LAC2, SEAM, VERM = "#6b2f22", "#54291f", "#2f1f15", "#b8432f"


def armrest_kyosoku():
    INDIGO, INDIGO2, CORD = "#46527a", "#2f3858", "#d9bf7a"
    LEGC, BROC = "#8a3a2a", "#d0a24a"
    cush = [grp("Zabuton", [box("pad", [0, .05, 0], [.70, .10, .70], INDIGO, round=.9),
                            ball("puff", [0, .068, 0], [.66, .112, .66], INDIGO, blend=.035),
                            box("piping", [0, .05, 0], [.9, .001, .9], INDIGO2, mode="seam", blend=.012)])]
    cush += [ball("tuft_dimple", [0, .126, 0], [.09, .035, .09], INDIGO2, mode="sub"),
             grp("Centre_tuft", [ball("knot", [0, .112, 0], [.034, .022, .034], CORD),
                                 box("thread", [0, .112, 0], [.085, .008, .01], CORD, repeat=rad(4, 0))])]
    tassel = grp("Corner_tassel", [cap("cord", (.29, .052, .29), (.358, .026, .358), .007, CORD),
                                   ball("tie", [.362, .025, .362], .034, CORD),
                                   grp("lie", [lathe("skirt", [0, 0, 0], [[.011, -.036], [.016, .006], [.025, .036]], VERM, rotate=[0, 0, -90]),
                                               box("strands", [.014, 0, 0], [.055, .1, .004], "#8f3022", mode="sub", repeat=lin(1, 1, 3, 0, 0, .014))],
                                       at=[.392, .025, .392], rotate=[0, -45, 0])], mirror="xz")

    R, T, Y = 1.0, .042, .375          # arched lacquer board: a ring segment whose crown is at Y
    def arc(n, ro, ri, half, depth, c, rnd=.012):
        return grp(n, [cyl("o", [0, Y-R, 0], ro, depth, c, axis="z", round=rnd), cyl("i", [0, Y-R, 0], ri, depth+.1, c, axis="z", mode="sub"),
                       box("len", [0, Y, 0], [2*half, .3, depth+.1], c, mode="intersect", round=.08)])
    bar = grp("Bar", [arc("beam", R, R-T, .31, .14, LAC),
                      grp("groove", [cyl("o", [0, Y-R, .07], R-T/2+.005, .012, SEAM, axis="z"), cyl("i", [0, Y-R, .07], R-T/2-.004, .1, SEAM, axis="z", mode="sub"),
                                     box("len", [0, Y, .07], [.52, .3, .1], SEAM, mode="intersect")], mode="sub", mirror="z")])
    on = lambda x, r: Y-R+math.sqrt(r*r-x*x)      # height of the arc of radius r at x
    pillow = grp("Arm_pad", [spl("pillow", [(x, on(x, R-.014), 0, t) for x, t in ((-.212, .03), (-.17, .056), (0, .06), (.17, .056), (.212, .03))], VERM),
                             cyl("seat", [0, Y-R, 0], R-.002, .4, VERM, axis="z", mode="sub"),
                             box("brocade", [0, Y+.04, 0], [.5, .2, .022], BROC, mode="seam", blend=.008),
                             box("stitch", [.15, Y, 0], [.004, .3, .3], "#7d2a20", mode="seam", blend=.008, mirror="x")])
    buttons = grp("Buttons", [ball("button", [x, on(x, R+.045), 0], [.026, .018, .026], GOLD) for x in (0, .09)], mirror="x")
    def leg():
        k = [box("board", [0, .22, 0], [.042, .23, .15], LEGC),
             cyl("waist", [0, .22, .13], .076, .2, LEGC, axis="x", mode="sub", mirror="z"),
             almond("eye", [0, .222, 0], .026, .056, .2, SEAM, rotate=[0, 90, 0], mode="sub")]
        return grp("Leg_pair", [grp("Carved", k, at=[.215, 0, 0]),
                                box("capital", [.215, .322, 0], [.07, .03, .128], DKW, round=.2),
                                grp("Foot", [box("foot", [0, .115, 0], [.085, .038, .25], DKW, round=.18),
                                             box("relief", [0, .093, 0], [.2, .022, .11], SEAM, mode="sub", round=.4),
                                             box("step", [0, .136, 0], [.064, .018, .17], LEGC, round=.25)], at=[.215, 0, 0])], mirror="x")
    wood = [bar, leg()]
    gline = grp("Leg_lines", [box("line", [.215, y, 0], [.046, .007, .152], GOLD) for y in (.153, .297)], mirror="x")
    caps = grp("End_cap", [grp("fitting", [arc("cap", R+.004, R-T-.004, .314, .147, GOLD, .006),
                                           box("only_end", [.29, Y-.05, 0], [.06, .3, .3], GOLD, mode="intersect"),
                                           cyl("cloud", [.26, Y, 0], .027, .3, GOLD, mode="sub"),
                                           cyl("cloud_side", [.26, Y, .052], .02, .3, GOLD, mode="sub", mirror="z"),
                                           ball("rivet", [.29, on(.29, R+.004), 0], .016, "#e0bc62")])], mirror="x")
    about = ("Kyosoku on a zabuton, 0.75 m. Mass: an arched lacquer board on two waisted leg boards with broad feet; a soft pillow lashed on top; puffed square floor cushion. "
             "Cut: board side grooves, pierced leg motif, foot reliefs, cloud edge on the metal end fittings, piping and brocade seams. Legs, fittings and tassels built once and mirrored.")
    return about, [L("Wood", wood, .35), L("Accent", cush+[tassel, pillow, buttons, caps, gline], .8)]


def pull(n, x, y, z, r, **k):
    return grp(n, [box("plate", [0, 0, .003], [r*2.7, r*.75, .008], IRON, round=.1),
                   grp("bail", [cyl("o", [0, 0, .01], r, .01, IRON2, axis="z"), cyl("i", [0, 0, .01], r*.66, .1, IRON2, axis="z", mode="sub"),
                                box("low", [0, -r, .01], [3*r, 2*r, .1], IRON2, mode="intersect")])], at=[x, y, z], **k)


def desk_writing():
    TY = .34                      # top surface
    CASE, FRONT, LEG = "#a8754a", "#c99c6a", "#7d5436"
    top = grp("Top", [box("board", [0, TY-.025, 0], [1.0, .05, .44], AGW, round=.1),
                      box("breadboard", [.43, TY, 0], [.006, .03, .6], SEAM, mode="seam", blend=.006, mirror="x"),
                      box("boards", [0, TY, 0], [1.2, .2, .15], SEAM, mode="seam", blend=.004)])
    lip = grp("Upturn", [box("lip", [.492, TY+.004, 0], [.11, .075, .46], DKW, round=.1),
                         cyl("sweep", [.425, TY+.098, 0], .092, .6, DKW, axis="z", mode="sub"),
                         box("inner", [.40, TY+.09, 0], [.05, .2, .6], DKW, mode="sub")], mirror="x")
    leg = grp("Panel_leg", [box("panel", [0, .155, 0], [.045, .28, .38], LEG, round=.05),
                            grp("cloud", [cyl("crest", [0, .172, 0], .05, .2, SEAM, axis="x"),
                                          cyl("lobe", [0, .152, .064], .04, .2, SEAM, axis="x", mirror="z"),
                                          cyl("curl", [0, .128, .1], .022, .2, SEAM, axis="x", mirror="z"),
                                          box("floor", [0, .132, 0], [.2, .045, .19], SEAM)], mode="sub"),
                            box("toe_gap", [0, .02, 0], [.2, .075, .2], SEAM, mode="sub", round=.6),
                            box("foot", [0, .018, .15], [.07, .036, .12], LAC2, round=.2, mirror="z"),
                            box("cleat", [0, .272, 0], [.062, .022, .41], LAC2, round=.15)], at=[.40, 0, 0], mirror="x")
    FZ = .19
    case = grp("Drawer_case", [box("case", [0, .235, 0], [.755, .11, 2*FZ], CASE, round=.04),
                               box("opening", [.18, .231, FZ], [.33, .074, .26], SEAM, mode="sub", mirror="x")])
    shut = box("front_shut", [-.18, .231, FZ-.02], [.318, .062, .04], FRONT, round=.1)
    OPEN = .075
    drawer = grp("Drawer_open", [box("front", [0, 0, -.02], [.318, .062, .04], FRONT, round=.1),
                                 grp("tray", [box("sides", [0, -.004, -.13], [.3, .052, .19], PALE),
                                              box("inside", [0, .012, -.13], [.27, .052, .165], "#6e4a30", mode="sub")])], at=[.18, .231, FZ+OPEN])
    stretcher = grp("Stretcher", [box("bar", [0, .083, 0], [.91, .036, .045], CASE, round=.15),
                                  box("wedge", [.44, .083, 0], [.018, .085, .016], DKW, cone=.3, round=.1, mirror="x")])
    bbox = grp("Brush_box", [box("box", [0, .025, 0], [.085, .05, .26], LAC, round=.1),
                             box("lid_line", [0, .035, 0], [.3, .001, .5], SEAM, mode="seam", blend=.006),
                             box("lid_panel", [0, .052, 0], [.058, .008, .23], SEAM, mode="seam", blend=.005)], at=[.345, TY, .02])
    brush = lambda n, z, x: grp(n, [cyl("shaft", [0, 0, 0], .011, .22, PALE, axis="x"), cyl("collar", [-.115, 0, 0], .014, .025, DKW, axis="x"),
                                    ball("hair", [-.148, 0, 0], [.062, .028, .028], "#2a211c"), cyl("end", [.112, 0, 0], .014, .018, VERM, axis="x")], at=[x, TY+.053, z])
    wood = [top, lip, case, shut, drawer, leg, stretcher, bbox, brush("Brush_a", .055, -.085), brush("Brush_b", .12, -.07)]
    def plate(n, x, z):
        return grp(n, [cyl("plate", [0, 0, .003], .022, .008, IRON, axis="z", round=.2),
                       cyl("eye", [0, 0, .009], .007, .012, IRON2, axis="z"),
                       grp("ring", [cyl("o", [0, -.015, .013], .019, .007, GOLD, axis="z"), cyl("i", [0, -.015, .013], .0125, .1, GOLD, axis="z", mode="sub")])], at=[x, .236, z])
    metal = [plate("Pull_shut", -.18, FZ), plate("Pull_open", .18, FZ+OPEN),
             grp("Corner", [box("top_plate", [.46, TY-.025, .2], [.082, .054, .044], IRON, round=.1),
                            box("notch", [.415, TY-.025, .22], [.032, .032, .1], SEAM, mode="sub", rotate=[0, 0, 45]),
                            cyl("rivet", [.462, TY-.025, .224], .008, .006, GOLD, axis="z", round=.4)], mirror="xz")]
    SL, SL2, INK = "#575c61", "#71767a", "#14161a"
    stone = [grp("Inkstone", [box("slab", [0, .022, 0], [.19, .044, .26], SL, round=.12),
                              box("field", [0, .047, .025], [.14, .022, .15], SL2, mode="sub", round=.25),
                              box("pool", [0, .044, -.075], [.14, .05, .065], INK, mode="sub", round=.5),
                              box("ink", [0, .024, -.075], [.125, .008, .055], INK)], at=[-.30, TY, -.035], rotate=[0, 8, 0]),
             box("ink_stick", [-.15, TY+.015, -.11], [.036, .03, .11], INK, round=.2, rotate=[0, -20, 0]),
             grp("Brush_rest", [box("mount", [0, .025, 0], [.036, .05, .135], SL2, round=.2),
                                cyl("dip", [0, .056, .0325], .016, .1, SL2, axis="x", mode="sub", repeat=lin(1, 1, 2, 0, 0, .065))], at=[-.085, TY, .0875-.0]),
             grp("Water_dropper", [ball("body", [0, .034, 0], [.1, .072, .1], "#8aa59a"), cyl("flat", [0, .068, 0], .03, .016, "#8aa59a", round=.3),
                                   cyl("hole", [0, .078, 0], .008, .03, INK, mode="sub"), cap("spout", (.04, .042, 0), (.075, .062, 0), .009, "#8aa59a")], at=[-.36, TY, .15]),
             box("paperweight", [.13, TY+.018, -.075], [.15, .028, .026], SL, round=.3)]
    PAPER, INK2 = "#e8e0c8", "#1c1e1c"
    paper = [box("sheet", [.13, TY+.002, .065], [.19, .006, .31], PAPER),
             *[grp(f"word{i}", [brush_char("char", i, .095, [0, 0, 0], INK2, d=.006)], at=[.13, TY+.006, z], rotate=[-90, 0, 0]) for i, z in ((1, .015), (2, .14))],
             grp("Scroll", [cyl("roll", [0, .03, 0], .03, .24, PAPER, axis="x", round=.1), cyl("band", [0, .03, 0], .032, .025, VERM, axis="x"),
                            cyl("rod", [0, .03, 0], .012, .28, DKW, axis="x", round=.3)], at=[.16, TY, -.155])]
    about = ("Tsukue, 1.05 x 0.42 x 0.48 m. Mass: thick boarded top with upturned end lips on two carved panel legs with cloud openings; through stretcher with wedged tenons. "
             "Two drawers in a case, one pulled open, with round plates and ring pulls; iron corner plates. On top: inkstone with pool, ink stick, two brushes on a rest, water dropper, "
             "brush box, rolled scroll, a written sheet under a weight.")
    return about, [L("Wood", wood, .45), L("Stone", stone, .55), L("Metal", metal, .45, 1), L("Accent", paper, .9)]


def table_chabudai():
    TY = .35
    RED, RED2, DARK = "#8e4a2e", "#6b3724", "#4a2418"
    top = grp("Top", [cyl("disc", [0, TY-.026, 0], .45, .052, RED, round=.3),
                      cyl("well", [0, TY+.008, 0], .415, .04, "#a86438", mode="sub"),
                      box("boards", [0, TY-.012, 0], [1.2, .012, .202], SEAM, mode="seam", blend=.004),
                      ring("edge_groove", TY-.03, TY-.022, .47, .442, SEAM, mode="sub")])
    bead = grp("Bead", [ring("roll", TY-.008, TY+.01, .449, .421, RED2, round=.5),
                        box("nick", [0, TY+.01, 0], [.05, .008, .006], SEAM, mode="sub", repeat=rad(48, .436))])
    inlay = ring("Inlay", TY-.016, TY-.0095, .365, .337, DARK)
    X = Z = .28
    leg = grp("Folding_legs", [cap("leg", (X, .30, Z), (.34, .012, .34), .022, RED),
                               box("foot", [.342, .012, .342], [.06, .024, .06], DARK, round=.2, rotate=[0, 45, 0]),
                               box("hinge", [X, TY-.068, Z], [.095, .04, .05], DARK, round=.15),
                               cyl("pin", [X, TY-.072, Z], .01, .115, "#c99c6a", axis="x", round=.3)], mirror="xz")
    frame = grp("Frame", [box("rail", [0, .25, .292], [.57, .032, .024], RED2, round=.2),
                          box("brace_up", [0, .15, .307], [.64, .024, .016], RED, rotate=[0, 0, 15.5]),
                          box("brace_down", [0, .15, .322], [.64, .024, .016], RED, rotate=[0, 0, -15.5]),
                          cyl("rivet", [0, .15, .334], .014, .012, "#c99c6a", axis="z", round=.3)], mirror="z")
    W = TY-.012                   # floor of the well
    MAT, POT, CUP, TEA = "#d9bf7a", "#4f6354", "#dcd6c4", "#8a9a45"
    mat = grp("Mat", [cyl("weave", [0, W+.005, 0], .255, .012, MAT, round=.2),
                      ring("coil1", W+.008, W+.02, .2, .19, "#a88f52", mode="sub"),
                      ring("coil2", W+.008, W+.02, .12, .11, "#a88f52", mode="sub"),
                      box("warp", [0, W+.014, 0], [.6, .006, .006], "#a88f52", mode="sub", repeat=rad(3, 0))])
    M = W+.011
    pot = grp("Teapot", [lathe("body", [0, .045, 0], [[.04, -.045], [.072, -.02], [.074, .01], [.045, .04]], POT),
                         cyl("lid", [0, .088, 0], .042, .014, POT, round=.3), ball("knob", [0, .105, 0], .028, DARK),
                         cap("spout", (.055, .045, 0), (.12, .085, 0), .013, POT), cap("handle", (0, .05, .06), (0, .068, .135), .015, DARK)],
              at=[-.09, M, -.06], rotate=[0, -25, 0])
    def cup(n, x, z):
        return grp(n, [lathe("bowl", [0, .026, 0], [[.022, -.026], [.034, -.008], [.037, .026]], CUP),
                       cyl("hollow", [0, .05, 0], .031, .05, CUP, mode="sub"), cyl("tea", [0, .033, 0], .031, .01, TEA)], at=[x, M, z])
    dish = grp("Dish", [lathe("plate", [0, .013, 0], [[.06, -.013], [.095, .004], [.103, .013]], "#6d7787"),
                        cyl("hollow", [0, .038, 0], .088, .042, "#8b95a3", mode="sub"),
                        *[grp(f"mikan{i}", [ball("fruit", [0, 0, 0], [.066, .056, .066], "#e08a2c"), cyl("stem", [0, .029, 0], .006, .008, "#5d6b2f")], at=[x, y, z])
                          for i, (x, y, z) in enumerate(((-.034, .042, .018), (.034, .042, .018), (0, .042, -.036)))]], at=[.11, M, .03])
    about = ("Chabudai, 0.9 m across, 0.35 high, with folding legs. Mass: a thick round top with a nicked bead rim; two leg frames on hinge blocks with pinned dowels, "
             "a rail and crossed braces in each. Cut: dished top, board seams, edge groove, bead nicks; dark inlay ring. On a woven mat: teapot, two cups, a dish of mandarins.")
    return about, [L("Wood", [top, bead, inlay, leg, frame], .4), L("Accent", [mat, pot, cup("Cup_a", -.14, .11), cup("Cup_b", .03, .15), dish], .6)]


def fuigo_bellows():
    CLAY, CLAY2, BRICK, CHAR, ST, ST2, STEEL = "#b3a184", "#8f7d66", "#a4563c", "#24211f", "#8c8e87", "#6d716c", "#7b848f"
    G = .10                                   # top of the plank base
    base = [grp("Planks", [box("deck", [0, .07, 0], [1.46, .06, .72], AGW, round=.06),
                           box("joints", [0, .1, 0], [2, .1, .24], SEAM, mode="seam", blend=.008),
                           box("butt", [.31, .1, -.24], [.001, .1, .23], SEAM, mode="seam", blend=.008)]),
            box("sleeper", [.55, .023, 0], [.12, .046, .78], DKW, round=.1, mirror="x")]
    # box bellows along x, at the back
    Z, H, Y0 = -.17, .34, G+.05
    cy = Y0+H/2
    bel = grp("Bellows", [box("case", [0, cy, 0], [.90, H, .28], PALE),
                          box("lid_joint", [0, Y0+H-.05, 0], [1.2, .001, .6], SEAM, mode="seam", blend=.008),
                          box("side_joint", [0, Y0+.14, 0], [1.2, .001, .6], SEAM, mode="seam", blend=.006),
                          box("end_recess", [.45, cy, 0], [.03, H-.08, .2], AGW, mode="sub", mirror="x")], at=[-.05, 0, Z])
    frames = grp("Frame_place", [grp("Frame", [box("band", [.42, cy, 0], [.07, H+.03, .31], DKW, round=.05),
                                               box("hollow", [.42, cy, 0], [.09, H-.06, .22], DKW, mode="sub"),
                                               box("chock", [.3, G+.025, 0], [.11, .05, .36], DKW, round=.08)], mirror="x")], at=[-.05, 0, Z])
    lid = grp("Lid_cleats", [box("cleat", [.17, Y0+H+.012, 0], [.05, .024, .29], AGW, round=.15, mirror="x")], at=[-.05, 0, Z])
    valve = [box("valve_hole", [.39, cy-.065, Z], [.04, .07, .09], SEAM, mode="sub"),
             grp("Flap", [box("board", [0, -.045, 0], [.014, .092, .115], FRONT_W, round=.1),
                          box("leather", [-.003, 0, 0], [.022, .022, .09], "#5a3324", round=.3)], at=[.415, cy-.02, Z], rotate=[0, 0, 14])]
    RY = cy+.075
    rod = [box("rod", [.55, RY, Z], [.34, .036, .036], FRONT_W, round=.15),
           cyl("grip", [.70, RY, Z], .03, .2, DKW, axis="z", round=.3),
           ball("knob", [.70, RY, Z+.11], .072, DKW), ball("knob_far", [.70, RY, Z-.11], .072, DKW),
           cyl("guide", [.405, RY, Z], .042, .034, DKW, axis="x", round=.2)]
    wood = base+[bel, frames, lid, *valve, *rod]
    # clay hearth in front of the bellows, fed by a nozzle through the fire wall
    HX, HZ = -.30, .19
    clay = [grp("Hearth", [box("trough", [0, G+.085, 0], [.66, .17, .32], CLAY, round=.15),
                           box("bed", [0, G+.17, 0], [.54, .17, .21], CLAY2, mode="sub", round=.3),
                           box("mouth", [.33, G+.17, 0], [.18, .09, .11], CLAY2, mode="sub", round=.2),
                           box("lump_a", [-.33, G+.17, .16], [.07, .07, .07], CLAY2, mode="sub", rotate=[30, 45, 20]),
                           box("lump_b", [-.08, G+.19, .175], [.09, .06, .06], CLAY2, mode="sub", rotate=[45, 20, 35]),
                           box("crack", [-.2, G+.1, .16], [.008, .16, .03], "#6b5b49", mode="sub", rotate=[0, 0, 24]),
                           box("plinth_line", [0, G+.03, 0], [.9, .001, .6], CLAY2, mode="seam", blend=.008)], at=[HX, 0, HZ]),
            grp("Fire_wall", [box("wall", [0, G+.18, 0], [.34, .36, .07], CLAY, round=.2),
                              cyl("crown_cut", [.19, G+.38, 0], .09, .2, CLAY2, axis="z", mode="sub", mirror="x")], at=[HX, 0, .07]),
            cyl("tuyere", [HX, G+.155, -.0], .05, .09, CLAY2, axis="z", round=.15)]
    bricks = grp("Mouth_bricks", [box("brick", [.035, G+.0215+.043, .092], [.085, .04, .056], BRICK, round=.12, mirror="z", repeat=lin(1, 3, 1, 0, .043, 0)),
                                  box("step", [.04, G+.0215, 0], [.08, .043, .24], BRICK, round=.12)], at=[0, 0, HZ])
    lump = lambda n, x, z, y, s, r, c=CHAR: box(n, [HX+x, G+y, HZ+z], s, c, rotate=r, round=.2)
    stone = [box("ash", [HX, G+.092, HZ], [.55, .03, .22], "#55504a"), bricks,
             lump("c1", -.2, .02, .135, [.09, .07, .08], [10, 30, 15]), lump("c2", -.12, -.045, .135, [.08, .06, .07], [-15, 60, 8]),
             lump("c3", .15, .03, .13, [.09, .07, .07], [8, -20, -18]), lump("c4", .21, -.035, .125, [.07, .06, .08], [20, 15, 30]),
             lump("g1", -.07, .035, .14, [.085, .065, .075], [20, 15, 30], "#d8522a"), lump("g2", .02, -.035, .14, [.08, .07, .08], [-30, 40, 10], "#f08a2c"),
             lump("g3", .07, .04, .135, [.075, .06, .065], [15, -35, 20], "#c23a22"),
             ball("g4", [HX-.02, G+.16, HZ+.02], [.085, .05, .075], "#f7b23c"), ball("g5", [HX-.12, G+.15, HZ+.045], [.06, .045, .06], "#e8702a")]
    AX, AZ = .34, .14
    wood.append(grp("Stump", [cyl("trunk", [0, .065, 0], .15, .13, "#7a5434", round=.12),
                              box("bark", [0, .06, 0], [.04, .2, .016], DKW, mode="sub", repeat=rad(11, .15)),
                              ring("growth", .122, .14, .1, .09, DKW, mode="sub")], at=[AX, G, AZ]))
    stone += [grp("Anvil_stone", [box("block", [0, .06, 0], [.23, .12, .2], ST, round=.1, cone=.08),
                                  box("chip1", [.12, .12, .1], [.07, .07, .07], ST2, mode="sub", rotate=[30, 45, 30]),
                                  box("chip2", [-.12, .0, .1], [.05, .05, .05], ST2, mode="sub", rotate=[40, 20, 45]),
                                  box("chip3", [-.11, .12, -.1], [.05, .05, .05], ST2, mode="sub", rotate=[45, 30, 10])], at=[AX, G+.13, AZ])]
    AT = G+.25                                # top of the stone
    metal = [box("anvil_face", [AX, AT+.012, AZ], [.18, .036, .13], STEEL, round=.12),
             cap("nozzle", (HX, G+.2, .03), (HX, G+.21, .165), .028, IRON2),
             cyl("nozzle_collar", [HX, G+.202, .112], .047, .022, IRON, axis="z", round=.2),
             box("blade", [HX+.21, G+.175, HZ], [.34, .016, .034], STEEL, rotate=[0, 0, -3]),
             box("blade_hot", [HX-.0, G+.186, HZ], [.11, .02, .036], "#ff8a30", rotate=[0, 0, -3]),
             grp("Straps", [grp("end", [grp("cleat", [box("angle", [.415, cy+H/2-.025, 0], [.09, .09, .322], IRON, round=.05),
                                                      box("inner", [.385, cy+H/2-.055, 0], [.12, .12, .5], IRON, mode="sub"),
                                                      box("middle", [.42, cy+H/2, 0], [.3, .3, .24], IRON, mode="sub")]),
                                        grp("foot_cleat", [box("angle", [.415, cy-H/2+.025, 0], [.09, .09, .322], IRON, round=.05),
                                                           box("inner", [.385, cy-H/2+.055, 0], [.12, .12, .5], IRON, mode="sub"),
                                                           box("middle", [.42, cy-H/2, 0], [.3, .3, .24], IRON, mode="sub")]),
                                        cyl("nail", [.405, cy, .161], .011, .012, IRON2, axis="z", repeat=lin(1, 2, 1, 0, H-.02, 0)),
                                        cyl("nail_end", [.463, cy, .14], .011, .012, IRON2, axis="x", repeat=lin(1, 2, 1, 0, H-.09, 0))], mirror="x")], at=[-.05, 0, Z]),
             grp("Hammer", [box("head", [0, .03, 0], [.055, .055, .12], IRON, round=.12),
                            box("eye_band", [0, .03, 0], [.06, .06, .03], IRON2, round=.1)], at=[AX-.02, AT+.027, AZ-.01], rotate=[0, 25, 0])]
    wood.append(grp("Haft", [box("haft", [0, 0, 0], [.22, .022, .03], PALE, round=.3)], at=[AX+.08, AT+.06, AZ-.057], rotate=[0, 25, 0]))
    # tong rack behind the quench tub
    KX, KZ, KY = .62, .01, G+.31
    wood.append(grp("Rack", [box("post", [.09, .165, 0], [.03, .33, .04], DKW, round=.1, mirror="x"),
                             box("bar", [0, .31, 0], [.23, .028, .03], AGW, round=.2),
                             box("foot", [.09, .012, 0], [.04, .024, .13], DKW, round=.2, mirror="x")], at=[KX, G, KZ]))
    metal.append(grp("Tongs", [box("handle", [.012, -.07, .026], [.014, .18, .014], IRON, rotate=[0, 0, 7], mirror="x"),
                               box("over", [0, .022, .012], [.05, .014, .042], IRON, round=.2),
                               cyl("pivot", [0, -.16, .026], .018, .022, IRON2, axis="z"),
                               box("jaw", [.012, -.2, .026], [.016, .08, .016], IRON2, rotate=[0, 0, -9], mirror="x")],
                     at=[KX, KY, KZ], repeat=lin(2, 1, 1, .09, 0, 0)))
    TX, TZ = .61, .21
    wood.append(grp("Quench_tub", [lathe("pail", [0, .08, 0], [[.085, -.08], [.1, .08]], PALE),
                                   cyl("hollow", [0, .14, 0], .08, .1, AGW, mode="sub"),
                                   box("staves", [0, .08, 0], [.007, .2, .03], SEAM, mode="sub", repeat=rad(10, .1))], at=[TX, G, TZ]))
    stone.append(cyl("water", [TX, G+.108, TZ], .083, .03, "#3f5258"))
    metal.append(grp("Tub_hoops", [ring("low", .025, .045, .093, .08, IRON), ring("high", .11, .13, .104, .09, IRON)], at=[TX, G, TZ]))
    about = ("Fuigo and forge on a plank base 1.46 x 0.72 m on two sleepers. Mass: one bellows box with framed ends, iron corner straps and nails, lid and board seams, "
             "a hanging air flap and a T piston rod half drawn; rough clay hearth with a brick mouth, fire wall and iron nozzle; glowing coals with a blade blank heating; "
             "stone anvil on a stump with steel face and hammer; tongs on a rack; hooped quench tub.")
    return about, [L("Wood", wood, .7), L("Plaster", clay, .95), L("Stone", stone, .9), L("Metal", metal, .45, 1)]


ALL = {f.__name__: f for f in (armrest_kyosoku, desk_writing, table_chabudai, fuigo_bellows)}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        d = next((ROOT / "japanese").glob(f"*/*/{name}"))
        about, layers = ALL[name]()
        n = 1 + max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0)
        (d / "candidates" / f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(name, f"c{n:02d}")
