"""Grow sheet 25, rows 1 to 2: party things and lawn games."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

PARTY = {"setting": ["party"]}
def T(**k): return {**PARTY, **k}


@piece("dj_table")
def dj_table():
    # real size 1.5 x .6 m folding table .75 high, two decks and a mixer on it: .95 high in all
    W, S_, K, D, M, A = "#e6e4de", "#9a9da1", "#2e3034", "#191a1d", "#c3c6ca", "#c9762f"
    top = [bx("top", -.75, .75, .715, .76, -.31, .31, W, round=.015)]
    leg = [bent("frame", [(.56, .02, .29), (.56, .14, .22), (.56, .73, .22), (.56, .73, -.22), (.56, .14, -.22), (.56, .02, -.29)], .016, S_, f=.08, mirror="x"),
           rod("brace", [.56, .45, .22], [.30, .72, .22], .012, S_, mirror="xz"), rod("rail", [.56, .25, -.22], [.56, .25, .22], .012, S_, mirror="x")]
    feet = [cyl("foot", [.56, .02, .29], .024, .04, D, mirror="xz", round=.2)]
    decks, plat, rec, lab, steel = [], [], [], [], []
    for s in (-1, 1):
        x = s*.46
        decks += [bx(f"deck{s}", x-.22, x+.22, .775, .85, -.18, .18, K, round=.012), cyl(f"pad{s}", [x-.18, .768, .14], .025, .02, D), cyl(f"pad{s}b", [x+.18, .768, .14], .025, .02, D),
                  cyl(f"pad{s}c", [x-.18, .768, -.14], .025, .02, D), cyl(f"pad{s}d", [x+.18, .768, -.14], .025, .02, D)]
        plat += [cyl(f"platter{s}", [x-.035, .858, 0], .158, .022, M, round=.1)]
        rec += [cyl(f"record{s}", [x-.035, .874, 0], .142, .014, D), torus(f"groove{s}", [x-.035, .88, 0], .1, .003, "#2b2c31")]
        lab += [cyl(f"label{s}", [x-.035, .882, 0], .045, .006, A)]
        steel += [cyl(f"spindle{s}", [x-.035, .89, 0], .006, .024, M), cyl(f"armbase{s}", [x+.168, .865, -.12], .032, .034, M, round=.15),
                  bent(f"arm{s}", [(x+.168, .895, -.12), (x+.172, .9, .02), (x+.09, .892, .09)], .008, M, f=.05),
                  bx(f"shell{s}", x+.072, x+.105, .878, .9, .075, .112, K, round=.004), bx(f"pitch{s}", x+.162, x+.2, .845, .862, .03, .15, M, round=.004),
                  cyl(f"start{s}", [x-.19, .852, .15], .022, .016, M)]
    mix = [bx("mixer", -.19, .19, .765, .865, -.2, .19, "#3a3d42", round=.012)]
    knobs = [cyl("knob", [-.13, .876, -.15], .017, .03, M, round=.2, repeat=lin(5, 1, 4, .065, 0, .06)),
             bx("slot", -.135, -.115, .862, .868, .08, .175, D, repeat=lin(2, 1, 1, .25)), bx("fader", -.145, -.105, .862, .888, .11, .135, W, repeat=lin(2, 1, 1, .25)),
             bx("cross_slot", -.07, .07, .862, .868, .135, .155, D), bx("cross", -.012, .012, .862, .89, .127, .163, W)]
    return "DJ table: white folding table with two turntables and a mixer", [layer("Plastic_top", "plastic", top), layer("Steel", "steel", leg, finish="painted"), layer("Rubber", "rubber", feet),
            layer("Plastic_decks", "plastic", decks+mix), layer("Aluminium", "aluminium", plat+steel+knobs), layer("Plastic_records", "plastic", rec+lab, rough=.25)], T(aka=["turntables"])


@piece("stage")
def stage():
    # real size 6 m wide, 3.2 m deep, deck .6 m, proscenium 4.4 m high; nothing thinner than .06
    W, WD, WL, R_, RD, K, M = "#8a5732", "#6e4226", "#b98452", "#a9262c", "#7d1a22", "#2c2a2b", "#b9bcc0"
    deck = [grp("platform", [bx("core", -3, 3, 0, .6, -1.6, 1.0, W, round=.02), bx("apron", -2.2, 2.2, 0, .6, .8, 1.45, W, round=.02),
                             bx("panel", -2.95, -2.45, .12, .46, .97, 1.2, WD, mode="sub", repeat=lin(2, 1, 1, 5.4)), bx("panel_c", -2.05, -1.05, .12, .46, 1.42, 1.6, WD, mode="sub", mirror="x")]),
            bx("lip", -3.04, 3.04, .55, .62, -1.62, 1.03, WD, round=.015), bx("lip_front", -2.24, 2.24, .552, .622, .9, 1.49, WD, round=.015),
            bx("boards", -2.9, 2.9, .6, .645, -1.55, .95, WL), bx("boards_front", -2.15, 2.15, .6, .645, .9, 1.42, WL),
            bx("plank_gap", -2.5, -2.475, .63, .7, -1.6, 1.5, WD, mode="sub", repeat=lin(11, 1, 1, .5)),
            bx("step1", -.8, .8, 0, .2, 1.4, 2.05, WD, round=.02), bx("tread1", -.83, .83, .17, .23, 1.4, 2.08, WL, round=.012),
            bx("step2", -.8, .8, 0, .4, 1.4, 1.75, WD, round=.02), bx("tread2", -.83, .83, .37, .43, 1.4, 1.78, WL, round=.012)]
    frame = [grp("column", [bx("base", 2.42, 3.0, .6, 1.05, .35, .9, W, round=.025), bx("shaft", 2.5, 2.92, 1.0, 3.9, .42, .82, W, round=.02),
                            bx("flute", 2.62, 2.8, 1.3, 3.6, .78, .9, WD, mode="sub"), bx("capital", 2.42, 3.0, 3.8, 3.98, .35, .9, WL, round=.025)], mirror="x"),
             bx("beam", -3.0, 3.0, 3.95, 4.38, .34, .88, W, round=.02), bx("cornice", -3.12, 3.12, 4.34, 4.52, .28, .98, WD, round=.035), bx("moulding", -3.02, 3.02, 3.95, 4.05, .34, .93, WL, round=.02),
             bx("back_wall", -2.85, 2.85, .6, 4.1, -1.62, -1.46, "#7c4e2e"), bx("back_panel", -2.35, -1.25, .9, 3.8, -1.7, -1.585, WD, mode="sub", repeat=lin(4, 1, 1, 1.2)), rod("side_tie", [2.75, 4.1, -1.5], [2.75, 4.1, .6], .06, WD, mirror="x")]
    back = [grp("back_cloth", [bx("sheet", -2.75, 2.75, .62, 4.0, -1.48, -1.36, RD),
                               rod("fold", [-2.4, .66, -1.42], [-2.4, 4.0, -1.42], .24, R_, round_=.1, blend=.16, repeat=lin(7, 1, 1, .8))])]
    side = []
    for j, (x0, xw, xb, z) in enumerate(((2.42, 2.45, 2.52, .34), (2.1, 2.38, 2.4, .27), (1.78, 2.3, 2.3, .32), (1.46, 2.22, 2.19, .25))):
        side.append(spl(f"drape{j}", [[x0, 4.0, z, .17], [x0+.25*(xw-x0), 3.0, z, .16], [xw, 2.0, z, .075], [xb, .72, z, .15]], R_ if j % 2 == 0 else "#97202a", blend=.06))
    curt = grp("curtains", side, mirror="x")
    val = [bx("valance", -2.55, 2.55, 3.76, 4.02, .38, .56, R_, round=.05)]
    for j, x in enumerate((-1.7, 0, 1.7)):
        for k, (dy, rr) in enumerate(((.0, .1), (.17, .1), (.33, .09))):
            val.append(spl(f"swag{j}_{k}", [[x-.85, 3.88, .5, rr*.7], [x-.42, 3.73-dy, .52+.02*k, rr], [x+.42, 3.73-dy, .52+.02*k, rr], [x+.85, 3.88, .5, rr*.7]], R_ if k % 2 == 0 else RD, blend=.04))
    ties = [bx("tie", 2.14, 2.62, 1.92, 2.04, .2, .46, "#d2a63f", round=.04, mirror="x")]
    lamps = []
    for x in (1.0, 1.9):
        lamps += [grp(f"spot{x}", [rod("stem", [0, 0, 0], [0, -.2, .1], .04, K), rod("can", [0, -.2, .02], [-.1, -.42, .22], .13, K, round_=.15), rod("rim", [-.09, -.4, .2], [-.115, -.45, .245], .145, M)], at=[x, 3.98, .66], mirror="x")]
    foot = [grp("floor_lamp", [cyl("base", [0, .665, 0], .13, .06, K, round=.1), ball("head", [0, .78, 0], [.26, .22, .26], K), cyl("lens", [0, .8, .11], .075, .06, M, axis="z")], at=[1.9, 0, 1.15], mirror="x")]
    return ("Wooden stage 6 m wide with red curtains, steps and unlit lamps",
            [layer("Wood", "lumber", deck+frame, hollow=True), layer("Velvet", "velvet", back+[curt]+val, rough=.85), layer("Rope", "rope", ties), layer("Steel", "steel", lamps+foot, finish="painted", hollow=True)], T(aka=[]))


@piece("dance_floor")
def dance_floor():
    # real size 4 x 4 m, .14 high: 4 x 4 pillowed tiles in a dark frame with a sloping edge
    K, KL = "#24252c", "#3b3d47"
    cols = ["#d94fd0 #36c6e8 #f0962f #3f78e8", "#f4c93a #e64a70 #8f55dc #2fd3c0", "#3f78e8 #f4c93a #d94fd0 #f0962f", "#2fd3c0 #f0962f #36c6e8 #e64a70"]
    base = [grp("frame", [bx("plate", -2.1, 2.1, 0, .11, -2.1, 2.1, K, round=.04), bx("well", -.475, .475, .06, .3, -.475, .475, KL, mode="sub", repeat=lin(4, 1, 4, 1.0), at_=0)])]
    base[0]["children"][1] = bx("well", -1.975, -1.025, .06, .3, -1.975, -1.025, KL, mode="sub", repeat=lin(4, 1, 4, 1.0))
    tiles = [bx(f"tile{i}{j}", -1.965+i, -1.035+i, .045, .14, -1.965+j, -1.035+j, c, round=.04) for j, row in enumerate(cols) for i, c in enumerate(row.split())]
    light = {"#d94fd0": "#ee8ae8", "#36c6e8": "#86e4f7", "#f0962f": "#ffbd6a", "#3f78e8": "#7aa6fa", "#f4c93a": "#ffe482", "#e64a70": "#f8849e", "#8f55dc": "#b68cf0", "#2fd3c0": "#82ece0"}
    tiles += [bx(f"mid{i}{j}", -1.76+i, -1.24+i, .1, .146, -1.76+j, -1.24+j, light[c], round=.02) for j, row in enumerate(cols) for i, c in enumerate(row.split())]
    lamps = [cyl("led", [0, .055, 2.1], .025, .03, "#c9d2e0", axis="z", repeat={"linear": [4, 1, 1], "steps": [1, 0, 0]})]
    return "Dance floor 4 m: coloured tiles in a dark frame", [layer("Plastic_frame", "plastic", base, hollow=True), layer("Plastic_tiles", "plastic", tiles, rough=.18, hollow=True), layer("Aluminium", "aluminium", [bx("trim", -2.115, 2.115, .085, .105, 2.085, 2.115, "#aeb4bd", mirror="z"), bx("trim_s", 2.085, 2.115, .085, .105, -2.115, 2.115, "#aeb4bd", mirror="x")])], T()


@piece("photo_booth")
def photo_booth():
    # real size 1.6 w x .9 d x 2.1 h: cabinet on the left, curtained doorway on the right
    W, WD, A, C, K, G = "#8a5a3a", "#6b432b", "#b4b9bf", "#f3ead4", "#2b2c30", "#77797f"
    body = [bx("cabinet", -.78, .78, .1, 1.82, -.43, .43, W), bx("room", .02, .72, .16, 1.76, -.36, .5, WD, mode="sub"),
            bx("front_low", -.69, -.09, .2, .84, .405, .5, WD, mode="sub"), bx("front_low_in", -.63, -.15, .26, .78, .39, .5, W),
            bx("side_low", -.82, -.755, .2, .84, -.34, .34, WD, mode="sub"), bx("side_high", -.82, -.755, .96, 1.72, -.34, .34, WD, mode="sub"),
            bx("right_low", .755, .82, .2, .84, -.34, .34, WD, mode="sub"), bx("right_high", .755, .82, .96, 1.72, -.34, .34, WD, mode="sub"),
            bx("back_low", -.7, .7, .2, .84, -.46, -.405, WD, mode="sub"), bx("back_high", -.7, .7, .96, 1.72, -.46, -.405, WD, mode="sub")]
    frame = [bx("post", .755, .805, .06, 2.1, .405, .455, A, round=.008, mirror="xz"), bx("post_mid", -.04, .03, .1, 1.84, .41, .452, A, round=.008),
             bx("sill_f", -.79, .79, .1, .16, .41, .452, A, mirror="z"), bx("sill_s", .762, .802, .1, .16, -.43, .43, A, mirror="x"),
             bx("belt", -.79, .02, .87, .93, .41, .45, A), bx("belt_b", -.79, .79, .87, .93, -.45, -.41, A), bx("belt_s", .762, .8, .87, .93, -.43, .43, A, mirror="x"),
             bx("head_f", -.8, .8, 1.79, 1.85, .405, .455, A, mirror="z"), bx("head_s", .755, .805, 1.79, 1.85, -.43, .43, A, mirror="x"),
             bx("crown_f", -.8, .8, 2.06, 2.11, .405, .455, A, mirror="z"), bx("crown_s", .755, .805, 2.06, 2.11, -.43, .43, A, mirror="x"),
             bx("win_frame", -.66, -.14, 1.18, 1.72, .42, .455, A, round=.012), bx("win_in", -.62, -.18, 1.22, 1.68, .435, .5, A, mode="sub"),
             bx("panel", -.66, -.22, .94, 1.14, .42, .46, K, round=.012), bx("slot", -.5, -.26, .56, .68, .39, .425, A, round=.012), bx("slot_cut", -.47, -.29, .6, .635, .41, .5, K, mode="sub"),
             cyl("coin", [-.11, 1.05, .45], .028, .03, A, axis="z")]
    sign = [bx("sign", -.77, .77, 1.845, 2.065, -.42, .42, C, round=.02), bx("window", -.625, -.175, 1.215, 1.685, .42, .442, C), bx("sidelight", .7, .76, .95, 1.74, .43, .448, C)]
    lens = [cyl("lens", [-.44, 1.04, .465], .05, .03, "#111216", axis="z"), bx("button", -.33, -.27, 1.01, 1.07, .455, .475, "#b8323a", round=.008)]
    cur = [rod("cfold", [.10, .52, .36], [.10, 1.76, .38], .055, G, round_=.3, blend=.035, repeat=lin(6, 1, 1, .088)), bx("chead", .06, .56, 1.68, 1.77, .33, .41, G, blend=.02)]
    red = [rod("rfold", [.63, .55, .30], [.63, 1.76, .34], .05, "#a62b33", round_=.3, blend=.03, repeat=lin(2, 1, 1, .07))]
    rail = [rod("rail", [.02, 1.74, .37], [.74, 1.74, .37], .014, A), cyl("stool_post", [.38, .34, -.1], .035, .38, A), cyl("stool_foot", [.38, .175, -.1], .13, .04, A, round=.2)]
    seat = [cyl("seat", [.38, .54, -.1], .16, .08, "#8f2630", round=.6)]
    feet = [cyl("foot", [.7, .06, .36], .045, .12, K, mirror="xz", round=.1)]
    return ("Photo booth: wood and aluminium cabinet, unlit sign panels, window, open curtained doorway with a stool",
            [layer("Wood", "plywood", body, hollow=True), layer("Aluminium", "aluminium", frame+rail), layer("Plastic_signs", "plastic", sign, rough=.3, hollow=True), layer("Plastic_dark", "plastic", lens+feet),
             layer("Cloth_curtain", "cloth", cur+red), layer("Leather", "leather", seat)], T())


def bracket(xs, y0, top, r, c, f=.04):
    """U handle from two side pivots up and over."""
    return bent("handle", [(-xs, y0, 0), (-xs, top, 0), (xs, top, 0), (xs, y0, 0)], r, c, f=f)


@piece("fog_machine")
def fog_machine():
    # real size .46 long with the nozzle, .22 deep, .32 high with the handle
    G, GD, K, M = "#b9bdc2", "#8f9399", "#26272b", "#5b5e64"
    body = [bx("case", -.2, .18, .035, .21, -.11, .11, G, round=.012),
            bx("lid_seam", -.21, .19, .178, .183, .106, .13, GD, mode="sub"), bx("lid_seam_b", -.21, .19, .178, .183, -.13, -.106, GD, mode="sub")]
    plate = [bx("end_r", .176, .196, .045, .2, -.1, .1, K, round=.006), bx("end_l", -.214, -.196, .045, .2, -.1, .1, K, round=.006),
             bx("vent", -.165, -.065, .14, .158, .105, .115, M, round=.003, mirror="z"), bx("vent2", -.04, .07, .14, .158, .105, .115, M, round=.003, mirror="z")]
    noz = [cyl("flange", [.2, .12, 0], .044, .02, K, axis="x", round=.2), cyl("tube", [.225, .12, 0], .028, .05, M, axis="x", round=.1),
           cyl("lip", [.25, .12, 0], .034, .018, K, axis="x", round=.2), cyl("bore", [.255, .12, 0], .019, .05, "#101012", axis="x", mode="sub")]
    top = [cyl("cap", [-.11, .222, -.03], .03, .032, K, round=.15), cyl("cap2", [.08, .22, -.04], .022, .028, K, round=.15), cyl("cap_base", [-.11, .212, -.03], .04, .012, M),
           bx("switch", .08, .13, .205, .222, .02, .06, K, round=.005), cyl("knob", [-.0, .12, .118], .034, .028, K, axis="z", round=.25, mirror="z")]
    hand = [grp("h", [bracket(.135, .0, .205, .013, K)], at=[0, .12, 0], size=1)]
    hand = [bent("handle", [(0, .12, .128), (0, .325, .128), (0, .325, -.128), (0, .12, -.128)], .013, K, f=.035)]
    hand += [rod("pin", [0, .12, -.13], [0, .12, .13], .012, K)]
    feet = [cyl("foot", [.15, .022, .08], .022, .044, K, mirror="xz", round=.2), cyl("foot2", [-.17, .022, .08], .022, .044, K, mirror="z", round=.2)]
    return ("Fog machine: metal case with a carry bracket and a nozzle, no fog",
            [layer("Steel", "steel", body, finish="painted", hollow=True), layer("Plastic_trim", "plastic", plate+noz+top), layer("Steel_handle", "steel", hand, finish="painted"), layer("Rubber", "rubber", feet)],
            T(sockets={"smoke": {"for": "smoke", "at": [.262, .12, 0], "size": .04}}))


@piece("bubble_machine")
def bubble_machine():
    # real size .34 w x .26 d x .36 h with the handle; the bubble wheel faces front
    G, GD, K, M, B = "#c2c6cb", "#9297a0", "#25262a", "#6a6e75", "#4f86d8"
    case = [bx("case", -.14, .14, .03, .27, -.125, .125, G, round=.014),
            box("chamfer", [0, .27, .125], [.4, .1, .1], G, rotate=[45, 0, 0], mode="sub"),
            box("shoulder_r", [.14, .27, 0], [.09, .09, .4], G, rotate=[0, 0, 45], mode="sub"), box("shoulder_l", [-.14, .27, 0], [.09, .09, .4], G, rotate=[0, 0, 45], mode="sub"),
            cyl("well", [0, .135, .13], .098, .06, GD, axis="z", mode="sub")]
    face = [cyl("back_plate", [0, .135, .1], .099, .012, K, axis="z"), torus("bezel", [0, .135, .127], .104, .01, K, axis="z"),
            bx("badge", -.06, .06, .038, .052, .118, .13, GD, round=.004)]
    wheel = [cyl("hub", [0, .135, .126], .026, .05, B, axis="z", round=.2)]
    for k in range(7):
        a = math.radians(90+k*360/7); x, y = .062*math.cos(a), .135+.062*math.sin(a)
        wheel += [torus(f"wand{k}", [x, y, .136], .025, .0065, B, axis="z"), rod(f"spoke{k}", [0, .135, .128], [.045*math.cos(a)*.95, .135+.045*math.sin(a)*.95, .136], .007, B)]
    hand = [bent("handle", [(-.155, .15, -.02), (-.155, .345, -.02), (.155, .345, -.02), (.155, .15, -.02)], .012, M, f=.045), rod("pin", [-.158, .15, -.02], [.158, .15, -.02], .011, M)]
    knob = [cyl("knob", [.163, .15, -.02], .03, .028, K, axis="x", round=.25, mirror="x"),
            cyl("wheel", [.152, .055, -.075], .055, .03, K, axis="x", round=.35, mirror="x"), cyl("cap", [.17, .055, -.075], .022, .014, GD, axis="x", round=.2, mirror="x"),
            cyl("hole", [.14, .09, .02], .008, .006, K, axis="x", repeat={"linear": [1, 3, 4], "steps": [0, .026, .026]}, mirror="x"),
            cyl("foot", [.1, .02, .09], .022, .04, K, mirror="x", round=.2), cyl("fill", [-.05, .276, -.06], .028, .022, K, round=.2)]
    return ("Bubble machine: chamfered metal case, wheel of bubble wands, carry bracket, side wheels",
            [layer("Steel", "steel", case, finish="painted", hollow=True), layer("Plastic_trim", "plastic", face+knob), layer("Plastic_wheel", "plastic", wheel), layer("Steel_handle", "steel", hand, finish="painted")],
            T(parts={"wheel": part(["Plastic_wheel"], "spin", [0, .135, .126], [0, 0, 1])}, sockets={"water": {"for": "water", "at": [0, .075, .11], "size": .1}}))


@piece("balloon_arch")
def balloon_arch():
    # real size 2.5 m wide, 2.45 m high, balloons 23 to 30 cm
    cols = ["#ff9fc4", "#ffdf55", "#8fe2fb", "#ff9a80", "#a6f2cb", "#cbabf6", "#fff6fa"]
    H, R = 1.35, .95; L = 2*(H-.14)+math.pi*R; n = 27
    def at(s):
        h = H-.14
        if s < h: return (-R, .14+s), (1, 0)
        if s > h+math.pi*R: return (R, H-(s-h-math.pi*R)), (-1, 0)
        a = math.pi-(s-h)/R; return (R*math.cos(a), H+R*math.sin(a)), (-math.cos(a), -math.sin(a))
    balls = []
    for i in range(n):
        (x, y), (nx, ny) = at(L*i/(n-1))
        for k in range(4):
            a = math.pi/4*((i % 2))+k*math.pi/2+.2
            off, z = .125*math.cos(a), .125*math.sin(a)
            d = (.27, .24, .29, .25, .23)[(i*3+k*2) % 5]; c = cols[(i*5+k*3+(i//3)) % 7]
            px, py = x+nx*off, y+ny*off
            py = max(py, d*.54)
            balls.append(ball(f"b{i}_{k}", [round(px, 4), round(py, 4), round(z, 4)], [d, round(d*1.08, 4), d], c))
    return "Balloon arch 2.5 m wide in pastel colours", [layer("Latex", "latex", balls, rough=.22, hollow=True)], T()


@piece("ice_sculpture")
def ice_sculpture():
    # real size .75 w x .34 d x .92 h: a swan seen from its side, head to the left, wings raised, on a block
    I, I2 = "#e0f4fd", "#c4e6f7"
    base = [bx("block", -.34, .34, 0, .13, -.17, .17, I, round=.018), bx("groove", -.36, .36, .085, .097, .164, .2, I2, mode="sub"), bx("groove_b", -.36, .36, .085, .097, -.2, -.164, I2, mode="sub"),
            bx("plinth", -.27, .27, .12, .17, -.12, .12, I, round=.015)]
    body = [spl("body", [[-.17, .32, 0, .08], [-.07, .29, 0, .15], [.09, .3, 0, .14], [.2, .36, 0, .075], [.3, .44, 0, .014]], I, blend=.05),
            ball("breast", [-.11, .31, 0], [.24, .27, .24], I, blend=.07),
            spl("neck", [[-.15, .34, 0, .09], [-.24, .48, 0, .05], [-.15, .64, 0, .034], [-.11, .76, 0, .03], [-.16, .84, 0, .033], [-.23, .835, 0, .04]], I, blend=.035),
            ball("head", [-.24, .825, 0], [.11, .085, .08], I, blend=.02),
            spl("beak", [[-.27, .815, 0, .03], [-.31, .775, 0, .02], [-.335, .73, 0, .011]], I2, blend=.008),
            ball("eye", [-.255, .84, .037], .022, I2, mirror="z")]
    wing = [spl("arm", [[-.08, .37, .1, .045], [-.02, .52, .128, .034], [.08, .69, .128, .026], [.185, .86, .128, .016]], I, blend=.02),
            poly("web", [(-.08, .35), (.16, .34), (.3, .42), (.33, .54), (.3, .68), (.19, .84), (.06, .7), (-.04, .52)], .11, .146, I, soft=.014, blend=.02)]
    for k, (tx, ty) in enumerate(((.218, .798), (.258, .736), (.292, .672), (.306, .606), (.312, .54), (.304, .476), (.29, .42))):
        wing.append(cyl(f"scallop{k}", [tx, ty, .128], .037, .036, I, axis="z", round=.35, blend=.004))
    for k, (a, b) in enumerate(((.225, .775), (.285, .68), (.315, .575), (.325, .475), (.29, .4))):
        wing.append(spl(f"groove{k}", [[-.02+.028*k, .5-.028*k, .152, .011], [a*.55, b*.6+.19, .152, .011], [a+.03, b+.015, .146, .012]], I2, mode="sub", blend=.006))
    return "Ice sculpture: swan with raised wings on a block of ice", [layer("Ice", "ice", base+body+[grp("wings", wing, mirror="z")])], T()


@piece("party_table")
def party_table():
    # real size table 1.6 x .9, .75 high; cloth hanging with dipped corners; plates, cups and a flower jug
    C, CD, W = "#f4ecd8", "#e2d6bc", "#a8713f"
    cloth = [bx("drape", -.84, .84, .46, .775, -.49, .49, C, round=.03), bx("under", -.815, .815, .2, .752, -.465, .465, CD, mode="sub"),
             poly("hem_f", [(-.79, .2), (.79, .2), (.6, .56), (-.6, .56)], -.7, .7, C, mode="sub"),
             grp("hem_s", [poly("h", [(-.44, .2), (.44, .2), (.27, .56), (-.27, .56)], -1.1, 1.1, C)], rotate=[0, 90, 0], mode="sub"),
             rod("fold", [-.62, .73, .478], [-.66, .56, .495], .022, C, round_=1, blend=.035, mirror="xz"), rod("fold_m", [0, .72, .475], [0, .58, .49], .022, C, round_=1, blend=.035, mirror="z"),
             rod("fold_s", [.828, .72, .2], [.845, .57, .22], .022, C, round_=1, blend=.035, mirror="xz")]
    legs = [bx("leg", .66, .74, 0, .74, .31, .39, W, round=.012, mirror="xz"), bx("apron", -.72, .72, .66, .75, .33, .36, W, mirror="z"), bx("apron_s", .68, .71, .66, .75, -.35, .35, W, mirror="x")]
    dots = []
    for k, (x, y, c) in enumerate(((-.66, .66, "#ef8d8d"), (-.45, .7, "#79c4c0"), (-.21, .66, "#f2c14e"), (0, .69, "#ef8d8d"), (.21, .65, "#79c4c0"), (.45, .7, "#f2c14e"), (.66, .66, "#ef8d8d"))):
        dots += [cyl(f"dot{k}", [x, y, .488], .028, .012, c, axis="z", mirror="z")]
    for k, (z, y, c) in enumerate(((-.24, .66, "#f2c14e"), (.02, .69, "#ef8d8d"), (.27, .65, "#79c4c0"))):
        dots += [cyl(f"sdot{k}", [.838, y, z], .028, .012, c, axis="x", mirror="x")]
    plates = [grp(f"plate{k}", [shell("p", [[.085, 0], [.12, .02]], .012, "#ef93ae", floor=.008)], at=[x, .773, z]) for k, (x, z) in enumerate(((-.5, .26), (.05, .28), (.55, .24), (-.45, -.26), (.45, -.26)))]
    cups = [shell(f"cup{k}", [[.032, 0], [.045, .12]], .008, c, at=(x, .773, z), floor=.012) for k, (x, z, c) in enumerate(
        ((-.64, .06, "#e8615c"), (-.27, .14, "#f29a3e"), (.33, .12, "#52b7b0"), (.66, .02, "#e8615c"), (-.2, -.24, "#8fb6e6"), (.2, -.2, "#f2c14e")))]
    jug = [shell("vase", [[.045, 0], [.075, .05], [.07, .11], [.038, .15], [.048, .185]], .01, "#d9a441", at=(0, .773, -.02), floor=.015)]
    stems, heads = [], []
    for k, (x, y, z, c) in enumerate(((0, 1.14, -.02, "#e8556f"), (-.11, 1.09, .0, "#f29a3e"), (.11, 1.1, -.04, "#8a7ad6"), (-.06, 1.04, .08, "#f4d35e"), (.07, 1.03, .07, "#e8556f"), (.02, 1.07, -.12, "#f7f3ea"))):
        stems.append(rod(f"stem{k}", [0, .8, -.02], [x, y, z], .008, "#5d8c4a"))
        heads += [ball(f"petal{k}", [x, y, z], [.075, .05, .075], c), ball(f"eye{k}", [x, y+.024, z], .03, "#f4d35e")]
        stems.append(ball(f"leafb{k}", [x*.55, .8+(y-.8)*.62, -.02+(z+.02)*.55], [.05, .025, .04], "#6fa055"))
    return ("Party table: cloth with coloured dots, pink plates, cups and a vase of flowers",
            [layer("Cotton", "cotton", cloth+dots, hollow=True), layer("Wood", "lumber", legs), layer("Paper", "paper", plates+cups, rough=.6), layer("Ceramic", "ceramic", jug, finish="glazed"), layer("Flower", "flower", stems+heads)], T())


@piece("limbo_bar")
def limbo_bar():
    # real size 2.2 m wide, posts 1.6 m, bar at 1.15 m on pegs
    W, WD, R_, C = "#cf9d62", "#8a5f36", "#cc3c34", "#f2ead8"
    post = [grp("post", [bx("upright", -.035, .035, .03, 1.6, -.035, .035, W, round=.012), cyl("hole", [0, .45, .035], .016, .05, WD, axis="z", mode="sub", repeat=lin(1, 10, 1, 0, .11)),
                         bx("foot_x", -.21, .21, 0, .06, -.04, .04, W, round=.014), bx("foot_z", -.04, .04, 0, .061, -.25, .25, W, round=.014), bx("boss", -.055, .055, .05, .12, -.055, .055, W, round=.015)], at=[.9, 0, 0], mirror="x")]
    peg = [rod("peg", [.9, 1.115, 0], [.9, 1.115, .11], .016, WD, mirror="x")]
    bar = [rod("bar", [-1.1, 1.152, .075], [1.1, 1.152, .075], .024, C, round_=.2), rod("stripe", [-.99, 1.152, .075], [-.83, 1.152, .075], .027, R_, repeat=lin(6, 1, 1, .364))]
    return "Limbo bar: two posts with peg holes on cross feet, a striped bar", [layer("Wood", "lumber", post+peg), layer("Wood_bar", "lumber", bar, finish="painted")], T(parts={"bar": part(["Wood_bar"], "loose")})


def bag(n, at, c, yaw=0, tilt=0):
    """Square bean bag 15 cm: a pinched pillow."""
    return grp(n, [bx("cloth", -.075, .075, -.013, .013, -.075, .075, c, round=.012), ball("belly", [0, .001, 0], [.14, .058, .14], c, blend=.025),
                   ball("ear", [.068, -.006, .068], [.03, .018, .03], c, blend=.02, mirror="xz")], at=at, rotate=[tilt, yaw, 0])


@piece("cornhole")
def cornhole():
    # real size board 1.2 x .6 m, low end .07, high end .30; four bags of 15 cm
    W, WD, E = "#e0bd86", "#b88d57", "#c9a06a"
    board = [grp("board", [bx("plate", -.3, .3, -.02, .02, -.6, .6, W, round=.008), bx("rim", -.3, .3, -.075, -.01, -.6, .6, E, round=.008), bx("under", -.262, .262, -.1, -.018, -.562, .562, WD, mode="sub"),
                           cyl("hole", [0, 0, -.34], .085, .3, WD, mode="sub"), bx("joint", -.002, .002, .017, .03, -.6, .6, WD, mode="sub")], at=[0, .184, 0], rotate=[11, 0, 0])]
    legs = [rod("leg", [.23, .02, -.56], [.23, .24, -.5], .032, E, round_=.15, mirror="x"), rod("brace", [-.23, .12, -.532], [.23, .12, -.532], .016, WD)]
    on = bag("on", [.02, .212, .06], "#c23b34", yaw=20, tilt=11)
    far = bag("far", [-.16, .322, -.5], "#3565b5", yaw=-10, tilt=11)
    low = [bag("yellow", [.37, .028, .2], "#f0bd36", yaw=15), bag("blue", [.35, .029, .37], "#3565b5", yaw=-25)]
    return "Cornhole: sloping board with a hole, four bean bags", [layer("Wood", "plywood", board+legs, hollow=True), layer("Canvas", "canvas", [on, far]+low)], T(aka=["bean bag toss"], setting=["garden"])


@piece("ring_toss")
def ring_toss():
    # real size crossed boards .8 m, five pegs .3 m, rings 20 cm
    W, WL = "#c9975c", "#dbb078"
    base = [grp("cross", [bx("a", -.42, .42, 0, .048, -.045, .045, W, round=.01), bx("b", -.045, .045, 0, .05, -.42, .42, W, round=.01)], rotate=[0, 24, 0])]
    u, v = (cs(24), -sn(24)), (sn(24), cs(24))
    pegs, at = [], [(0, 0), (u[0]*.34, u[1]*.34), (-u[0]*.34, -u[1]*.34), (v[0]*.34, v[1]*.34), (-v[0]*.34, -v[1]*.34)]
    for k, (x, z) in enumerate(at):
        pegs += [rod(f"peg{k}", [x, .03, z], [x, .34, z], .021, WL, round_=.6), cyl(f"collar{k}", [x, .056, z], .03, .018, W, round=.2)]
    (ax, az), (bx_, bz) = at[1], at[2]
    rings = [torus("red", [ax+.035, .062, az+.01], .095, .014, "#c8343a"), torus("green", [.035, .066, .02], .095, .014, "#3f9a55"),
             torus("blue", [bx_-.01, .064, bz+.055], .095, .014, "#2f62b8"), torus("yellow", [.24, .014, .27], .095, .014, "#f0b62c")]
    rings[3] = torus("yellow", [at[3][0]+.095, .014, at[3][1]-.02], .095, .014, "#f0b62c")
    return "Ring toss: crossed boards with five pegs and four coloured rings", [layer("Wood", "lumber", base+pegs), layer("Plastic_rings", "plastic", rings)], T(parts={"rings": part(["Plastic_rings"], "loose")}, setting=["garden"])


def shoe(n, x, yaw):
    """Pitching horseshoe 22 cm, standing on its open ends, leaning back."""
    C, D = "#8f949a", "#4a4d52"
    pts = [(-.062, .014), (-.096, .085), (-.082, .175), (0, .215), (.082, .175), (.096, .085), (.062, .014)]
    kids = [bent("u", [(a, b, 0) for a, b in pts], .019, C, f=.06, seg=4),
            bx("calk", -.085, -.042, 0, .026, -.022, .03, C, round=.006, mirror="x"), bx("toe", -.022, .022, .2, .24, -.02, .026, C, round=.006)]
    kids += [ball(f"nail{k}", [a, b, .019], .014, D) for k, (a, b) in enumerate(((-.09, .075), (-.091, .12), (-.076, .165), (.076, .165), (.091, .12), (.09, .075)))]
    return grp(n, up(kids, 1.35), at=[x, .008, .605], rotate=[-33, yaw, 0])


@piece("horseshoes_game")
def horseshoes_game():
    # real size pit 1.0 x 1.0 m, boards .11 high, stakes .62 high, shoes 22 cm
    W, WD, S_, I = "#bd8c56", "#97683b", "#a98a60", "#6f7378"
    frame = [bx("board_f", -.5, .5, 0, .12, .43, .5, W, round=.012, mirror="z"), bx("board_s", .43, .5, 0, .119, -.45, .45, W, round=.012, mirror="x"),
             bx("cap", -.505, -.425, .1, .128, -.04, .04, WD, mirror="x")]
    sand = [bx("sand", -.44, .44, 0, .072, -.44, .44, S_), ball("heap", [-.2, .06, -.02], [.38, .07, .4], S_, blend=.03), ball("heap2", [.22, .06, .1], [.34, .06, .34], S_, blend=.03),
            ball("dip", [.19, .09, -.14], [.18, .05, .18], S_, mode="sub", blend=.02)]
    stakes = [rod("stake", [.19, .03, -.14], [.19, .62, -.14], .016, I, mirror="x"), cyl("head", [.19, .62, -.14], .025, .028, I, round=.3, mirror="x")]
    shoes = [shoe("shoe_l", -.23, 10), shoe("shoe_r", .24, -10)]
    return "Horseshoes game: boarded sand pit with two iron stakes, two horseshoes leaning on the front", [layer("Wood", "lumber", frame), layer("Sand", "sand", sand, rough=.95), layer("Iron", "iron", stakes), layer("Steel", "steel", shoes)], T(setting=["garden"])


def mallet(n, head, tip, yaw, band):
    """Mallet: head centre, end of the handle, turn of the head about y."""
    x, y, z = head; u = (cs(yaw)*.095, 0, -sn(yaw)*.095)
    W, WD = "#cf9a5e", "#a8743f"
    wood = [rod(f"{n}_head", [x-u[0], y, z-u[2]], [x+u[0], y, z+u[2]], .044, W, round_=.2), rod(f"{n}_shaft", head, tip, .018, W, round_=.5)]
    lerp = lambda t: [head[i]+(tip[i]-head[i])*t for i in range(3)]
    paint = [rod(f"{n}_band", lerp(.3), lerp(.37), .021, band), rod(f"{n}_cap", [x+u[0]*.45, y, z+u[2]*.45], [x+u[0]*.68, y, z+u[2]*.68], .047, WD)]
    return wood, paint


@piece("croquet_set")
def croquet_set():
    # real size mallets .9 m, stake .72, hoops .34, balls 9 cm; all leaning or touching
    W, R_, G, B, Y, M = "#cf9a5e", "#c5353a", "#3c9457", "#2f78a8", "#efbb30", "#c4c8cd"
    w1, p1 = mallet("m1", [-.3, .044, .12], [.14, .88, -.01], 60, R_)
    w2, p2 = mallet("m2", [.12, .044, .03], [-.24, .88, .022], -25, B)
    stake = [rod("stake", [.38, .06, -.06], [.38, .72, -.06], .026, W, round_=.6), lathe("point", [.38, 0, -.06], [[.006, 0], [.026, .08]], W)]
    bands = [rod(f"sb{k}", [.38, y, -.06], [.38, y+.04, -.06], .0285, c) for k, (y, c) in enumerate(((.49, R_), (.535, G), (.58, R_)))]
    lie = [rod("lying", [-.04, .026, .27], [.52, .026, -.06], .026, W, round_=.4)]
    lp = [rod(f"lb{k}", [-.04+.56*t, .026, .27-.33*t], [-.04+.56*(t+.07), .026, .27-.33*(t+.07)], .029, c) for k, (t, c) in enumerate(((.62, B), (.72, R_)))]
    hoops = []
    for k, (x, z, yaw) in enumerate(((-.25, -.2, 8), (.2, -.24, -10), (-.02, -.08, 4))):
        a = (cs(yaw)*.11, -sn(yaw)*.11)
        hoops.append(bent(f"hoop{k}", [(x-a[0], .008, z-a[1]), (x-a[0], .34-.05*(k == 2), z-a[1]), (x+a[0], .34-.05*(k == 2), z+a[1]), (x+a[0], .008, z+a[1])], .01, M, f=.035))
    tie = [rod("ground_a", [-.359, .01, -.185], [.308, .01, -.221], .009, M), rod("ground_c", [.308, .01, -.221], [.38, .02, -.06], .009, M), rod("ground_d", [-.13, .01, -.072], [-.02, .01, -.075], .009, M), rod("ground_b", [-.02, .01, -.203], [-.02, .026, .25], .009, M)]
    balls = [ball("red", [.02, .047, .22], .094, R_), ball("yellow", [.12, .047, .14], .094, Y)]
    return ("Croquet set: two crossed mallets, striped stake, steel hoops, two balls", [layer("Wood", "lumber", w1+w2+stake+lie, finish="varnished"), layer("Wood_paint", "lumber", p1+p2+bands+lp, finish="painted"),
            layer("Steel", "steel", hoops+tie, finish="painted"), layer("Plastic", "plastic", balls, rough=.2)], T(setting=["garden"]))


@piece("bocce_balls")
def bocce_balls():
    # real size tray .9 x .6 m, balls 11 cm, jack 5 cm
    W, G, S_ = "#b9824c", "#4f7d4c", "#d8b47c"
    tray = [bx("base", -.45, .45, 0, .03, -.3, .3, W, round=.008), bx("side_f", -.45, .45, 0, .062, .265, .3, W, round=.006, mirror="z"), bx("side_s", .415, .45, 0, .061, -.27, .27, W, round=.006, mirror="x")]
    rim = [bx("rim_f", -.455, .455, .055, .08, .26, .305, G, round=.008, mirror="z"), bx("rim_s", .41, .455, .055, .079, -.265, .265, G, round=.008, mirror="x")]
    floor = [bx("felt", -.42, .42, .02, .042, -.27, .27, S_)]
    balls = [ball(n, [x, .04+d/2, z], d, c) for n, x, z, d, c in (("navy", -.2, .09, .12, "#3c4268"), ("green", .09, -.15, .115, "#2f7a49"), ("blue", .14, .02, .115, "#3b4bb0"),
             ("red", .3, -.09, .115, "#b3343c"), ("jack", .05, .15, .05, "#f3f0e8"), ("small", -.04, .05, .048, "#e8a13f"))]
    return "Bocce balls in a shallow wooden tray with a green rim", [layer("Wood", "lumber", tray), layer("Wood_rim", "lumber", rim, finish="painted"), layer("Felt", "felt", floor), layer("Plastic", "plastic", balls, rough=.18)], T(setting=["garden"])


@piece("whoopee_cushion")
def whoopee_cushion():
    # real size 22 cm across plus the neck: .29 long, .05 high
    P1, P2 = "#f68d9e", "#de6c80"
    bag_ = [lathe("pillow", [0, 0, 0], [[.075, 0], [.098, .006], [.108, .016], [.1, .024], [.075, .038], [.04, .046], [.004, .048]], P1)]
    for k in range(13):
        a = math.radians(k*360/13+8)
        bag_.append(ball(f"frill{k}", [round(.101*math.cos(a), 4), .013, round(.101*math.sin(a), 4)], [.052, .016, .052], P1, blend=.008))
    for k in range(13):
        a = math.radians((k+.5)*360/13+8)
        bag_.append(rod(f"crease{k}", [round(.075*math.cos(a), 4), .044, round(.075*math.sin(a), 4)], [round(.11*math.cos(a), 4), .024, round(.11*math.sin(a), 4)], .004, P1, round_=1, mode="sub", blend=.012))
    neck = [poly("flat", [(-.019, .085), (.019, .085), (.017, .135), (-.017, .135)], -.019, -.004, P1, soft=.005, rotate=[90, 0, 0], blend=.014),
            poly("mouth", [(-.017, .128), (.017, .128), (.042, .183), (-.042, .183)], -.013, -.003, P1, soft=.003, rotate=[90, 0, 0], blend=.008),
            poly("notch", [(-.001, .168), (.001, .168), (.006, .2), (-.006, .2)], -.05, .01, P2, rotate=[90, 0, 0], mode="sub")]
    seam = [torus("seam", [0, .016, 0], .091, .0028, P2)]
    body = [grp("all", bag_+[grp("tail", neck[:2], blend=.012), neck[2]], rotate=[0, -38, 0])]
    return "Whoopee cushion: flat pink rubber bag with a frilled edge and a split neck", [layer("Rubber", "rubber", body, rough=.45, hollow=True)], T(mount="surface", setting=["home"])


run(__file__)
