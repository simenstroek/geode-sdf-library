"""Grow sheet 37, rows 1-2: seats and beds."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

LIN, LIN2, LINS = "#c3baab", "#bab0a0", "#9d9385"
WOOD, DWOOD = "#8f5a34", "#6f4326"
SHEET, DUVET, PILLOW = "#e9e6df", "#e4ded2", "#f0ede6"


def cush(n, x0, x1, y0, y1, z0, z1, c, r=.45, puff=.018, face="y", **k):
    """Stuffed cushion: rounded box whose top (face y) or front (face z) swells."""
    w, h, d = x1-x0, y1-y0, z1-z0; mx, my, mz = (x0+x1)/2, (y0+y1)/2, (z0+z1)/2
    body = bx("core", x0, x1, y0, y1, z0, z1, c, round=r)
    if face == "y": swell = ball("swell", [mx, y1-puff*1.5, mz], [w*.9, puff*5, d*.9], c, blend=.05)
    else: swell = ball("swell", [mx, my, z1-puff*1.5], [w*.9, h*.9, puff*5], c, blend=.05)
    return grp(n, [body, swell], **k)


def leg(n, x, z, h, rt, rb, c, lean=(0, 0), **k):
    """Tapered round leg from the floor to height h, its foot leaning outward."""
    return {**spl(n, [[x+lean[0], rb, z+lean[1], rb], [x+lean[0]*.5, h*.5, z+lean[1]*.5, (rt+rb)/2], [x, h, z, rt]], c), **k}


def post(n, x, z, prof, c):
    return lathe(n, [x, 0, z], prof, c)


def outline(n, x0, x1, z0, z1, y, r, c, f=.08):
    """Piping round a rectangle at height y."""
    return bent(n, [(0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0), (0, y, z0)], r, c, f=f)


@piece("chaise_longue")
def chaise_longue():
    # 1.70 long x .75 deep x .92 high: scrolled raised end at -x, one swooping arm along the back
    base = [bx("base", -.74, .55, .17, .32, -.365, .365, LIN, round=.15), cyl("base_toe", [.50, .245, 0], .365, .15, LIN, round=.3),
            cush("seat", -.66, .60, .31, .455, -.25, .37, LIN2, r=.55, puff=.016), cyl("seat_toe", [.49, .385, 0], .37, .14, LIN2, round=.7, blend=.03)]
    base.append(bx("seat_rear", -.2, .6, .31, .45, -.365, -.2, LIN2, round=.6, blend=.02))
    wing = [poly("wing_a", [(-.74, .30), (-.54, .30), (-.54, .66), (-.74, .84)], -.355, -.235, LIN, soft=.02),
            poly("wing_b", [(-.55, .30), (-.36, .30), (-.36, .56), (-.55, .68)], -.355, -.235, LIN, soft=.02),
            poly("wing_c", [(-.37, .30), (-.14, .30), (-.14, .53), (-.37, .57)], -.355, -.235, LIN, soft=.02)]
    roll = spl("wing_roll", [[-.75, .84, -.295, .07], [-.57, .70, -.295, .068], [-.38, .56, -.295, .068], [-.14, .535, -.295, .068]], LIN, blend=.02)
    stump = bx("arm_end", -.2, -.08, .3, .55, -.362, -.228, LIN, round=.8)
    back = grp("back", [bx("slab", -.085, .075, 0, .55, -.365, .365, LIN, round=.55),
                        cyl("scroll", [-.055, .545, 0], .105, .74, LIN, axis="z", round=.35, blend=.025),
                        cyl("eye", [-.055, .545, 0], .045, .9, LINS, axis="z", mode="sub", blend=.02) if False else ball("eye", [-.055, .545, .385], [.09, .09, .05], LINS, mode="sub", blend=.01, mirror="z")],
               at=[-.70, .27, 0], rotate=[0, 0, 12])
    legs = [leg("leg_front", x, z, .19, .036, .019, WOOD, lean=(sx*.02, sz*.02)) for x, z, sx, sz in ((-.68, .29, -1, 1), (-.68, -.29, -1, -1), (.68, .24, 1, 1), (.68, -.24, 1, -1))]
    return "Chaise longue 1.7 m: one high scrolled end, a swooping half arm, long seat, four turned legs", [layer("Linen", "linen", base+[back, roll, stump]+wing, hollow=True), layer("Wood", "oak", legs, finish="varnished")], {"setting": ["home"]}


@piece("love_seat")
def love_seat():
    # 1.45 wide x .86 deep x .86 high: two seats, narrow arms that flare outward, high splayed legs
    base = [bx("base", -.66, .66, .19, .33, -.40, .37, LIN, round=.15), bx("rear", -.66, .66, .3, .72, -.42, -.27, LIN, round=.35)]
    seats = [cush("seat", .006, .60, .325, .475, -.29, .41, LIN2, r=.45, puff=.018, mirror="x")]
    backs = [grp("back", [cush("pad", -.295, .295, 0, .40, -.075, .085, LIN2, r=.6, puff=.02, face="z"),
                          ball("dent", [.11, .24, .10], [.04, .04, .04], LINS, mode="sub", blend=.03, mirror="x"),
                          ball("button", [.11, .24, .08], .024, LIN, mirror="x")], at=[s*.303, .455, -.255], rotate=[-10, 0, 0]) for s in (-1, 1)]
    arms = [grp("arm", [bx("slab", -.055, .055, 0, .46, -.41, .41, LIN, round=.45), bx("cap", -.065, .07, .415, .47, -.405, .405, LIN, round=.8, blend=.02)], at=[s*.655, .19, -.005], rotate=[0, 0, -s*8]) for s in (-1, 1)]
    legs = [leg("leg", s*.62, z, .21, .036, .018, WOOD, lean=(s*.045, sz*.035)) for s in (-1, 1) for z, sz in ((.32, 1), (-.34, -1))]
    return "Love seat for two, 1.45 m: flared narrow arms, two buttoned back cushions, high splayed legs", [layer("Linen", "linen", base+seats+backs+arms, hollow=True), layer("Wood", "oak", legs, finish="varnished")], {"setting": ["home"]}


@piece("futon")
def futon():
    # 2.0 wide x .95 deep x .88 high: wooden frame with slatted sides, one thick tufted mattress folded into seat and back
    W, D = "#b9854e", "#9d6d3c"
    frame = []
    for s in (-1, 1):
        x = s*.95
        frame += [bx("leg_f", x-.035, x+.035, 0, .60, .34, .41, W, round=.15), bx("leg_b", x-.035, x+.035, 0, .60, -.41, -.34, W, round=.15),
                  bx("armrest", x-.06, x+.06, .595, .635, -.46, .46, W, round=.35), bx("low", x-.028, x+.028, .19, .27, -.36, .36, D, round=.1),
                  *[bx("slat", x-.018, x+.018, .26, .60, z-.028, z+.028, W, round=.2) for z in (-.18, 0, .18)]]
    frame += [bx("front_rail", -.93, .93, .20, .29, .34, .39, W, round=.15), bx("back_rail", -.93, .93, .20, .29, -.39, -.34, D, round=.15),
              bx("deck", -.93, .93, .25, .27, -.33, .34, D),
              grp("back_frame", [bx("top", -.92, .92, .50, .56, -.03, .02, D, round=.2), bx("post", .84, .90, 0, .52, -.03, .02, D, mirror="x")], at=[0, .27, -.34], rotate=[-17, 0, 0])]
    seat = grp("seat", [bx("core", -.915, .915, .27, .43, -.32, .43, LIN, round=.6),
                        ball("tuft", [0, .44, -.08], [.07, .07, .07], LINS, mode="sub", blend=.05, repeat=lin(5, 1, 2, .34, 0, .25)) if False else
                        grp("tufts", [ball("tuft", [x, .452, z], [.05, .05, .05], LINS) for x in (-.68, -.34, 0, .34, .68) for z in (-.07, .2)], mode="sub", blend=.045),
                        grp("puffs", [ball("puff", [x, .41, z], [.32, .075, .25], LIN, blend=.03) for x in (-.51, -.17, .17, .51) for z in (-.17, .065, .31)])])
    back = grp("back", [bx("core", -.915, .915, -.02, .53, -.08, .08, LIN, round=.65),
                        grp("tufts", [ball("tuft", [x, y, .102], [.05, .05, .05], LINS) for x in (-.68, -.34, 0, .34, .68) for y in (.17, .37)], mode="sub", blend=.045),
                        grp("puffs", [ball("puff", [x, y, .055], [.32, .2, .08], LIN, blend=.03) for x in (-.51, -.17, .17, .51) for y in (.1, .27, .44)])],
               at=[0, .39, -.265], rotate=[-17, 0, 0])
    return "Futon 2 m: slatted wooden frame with flat armrests, a thick tufted mattress folded into seat and back", [layer("Wood", "oak", frame, finish="varnished"), layer("Cotton_mattress", "cotton", [grp("mattress", [seat, back])], hollow=True)], {"setting": ["home"]}


@piece("sofa_bed")
def sofa_bed():
    # 2.0 wide x .95 deep x .87 high: broad flat arms to the floor, deep base holding the bed, pull-out front with strap
    arms = [bx("arm", .83, 1.0, .045, .66, -.47, .47, LIN, round=.18, mirror="x"), grp("arm_seam", [bx("line", .826, .832, .0, .7, -.5, .5, LINS)], mode="seam", blend=.006, mirror="x")]
    body = [bx("rear", -.84, .84, .045, .74, -.475, -.29, LIN, round=.1), bx("box", -.84, .84, .08, .28, -.3, .36, LINS)]
    front = [bx("drawer", -.822, .822, .06, .285, .34, .455, LIN, round=.12), outline("welt", -.79, .79, .36, .455, .275, .008, LINS, f=.02)]
    seats = [cush("seat", .006, .822, .29, .46, -.3, .46, LIN2, r=.35, puff=.014, mirror="x")]
    backs = [grp("back", [cush("pad", -.405, .405, 0, .42, -.08, .08, LIN2, r=.45, puff=.016, face="z"),
                          grp("channel", [bx("l", x-.002, x+.002, -.1, .5, .06, .14, LINS) for x in (-.135, .135)], mode="seam", blend=.012),
                          grp("tufts", [ball("t", [x, .24, .097], .038, LINS) for x in (-.2, 0, .2)], mode="sub", blend=.03)], at=[s*.412, .45, -.27], rotate=[-9, 0, 0]) for s in (-1, 1)]
    strap = [bent("strap", [(-.11, .2, .45), (-.11, .15, .49), (.11, .15, .49), (.11, .2, .45)], .015, "#6c5138", f=.03)]
    feet = [bx("foot", .84, .96, 0, .06, z-.05, z+.05, DWOOD, round=.2, mirror="x") for z in (-.39, .39)]
    wheels = [cyl("roller", [.7, .037, .40], .037, .07, "#3b3835", axis="x", mirror="x")]
    stem = [bx("stem", .675, .725, .04, .08, .375, .425, "#3b3835", mirror="x")]
    return "Sofa bed 2 m: broad flat arms to the floor, pull-out front on rollers with a strap, two tufted back cushions", [
        layer("Linen", "linen", arms+body+seats+backs, hollow=True), layer("Linen_pullout", "linen", front, hollow=True), layer("Leather_strap", "leather", strap),
        layer("Wood", "oak", feet), layer("Plastic", "plastic", wheels+stem)], {"setting": ["home"], "parts": {"pullout": part(["Linen_pullout", "Leather_strap"], "slide", [0, .17, .4], [0, 0, 1])}}


@piece("sectional_sofa")
def sectional_sofa():
    # 2.65 wide x 1.65 deep x .84 high: L of modules, long chaise module at +x, low block feet
    bases = [bx("left_base", -1.30, -.42, .07, .27, -.45, .45, LIN, round=.12), bx("mid_base", -.412, .452, .07, .27, -.45, .45, LIN, round=.12),
             bx("chaise_base", .46, 1.34, .07, .27, -.45, 1.17, LIN, round=.12), bx("rear", -1.30, 1.34, .2, .68, -.48, -.29, LIN, round=.25)]
    arms = [bx("arm_l", -1.33, -1.13, .07, .60, -.475, .47, LIN, round=.3), bx("arm_r", 1.17, 1.34, .07, .60, -.475, .47, LIN, round=.3)]
    seats = [cush("seat_l", -1.128, -.422, .265, .45, -.3, .47, LIN2, puff=.016), cush("seat_m", -.41, .452, .265, .45, -.3, .47, LIN2, puff=.016),
             cush("seat_chaise", .465, 1.165, .265, .45, -.3, 1.19, LIN2, puff=.02), bx("chaise_side", 1.10, 1.335, .265, .449, .478, 1.188, LIN2, round=.4, blend=.02)]
    backs = [grp("back", [cush("pad", -w/2, w/2, 0, .41, -.085, .09, LIN2, r=.65, puff=.028, face="z")], at=[x, .43, -.27], rotate=[-10, 0, 0])
             for x, w in ((-.775, .69), (.022, .85), (.81, .69))]
    feet = [bx("foot", x-.045, x+.045, 0, .08, z-.045, z+.045, DWOOD, round=.25) for x, z in ((-1.25, -.40), (-1.25, .40), (-.46, .40), (.52, 1.11), (1.28, 1.11), (1.28, -.40), (.52, -.40))]
    return "Sectional sofa, L of three modules with a long chaise end, low square arms and block feet", [layer("Linen", "linen", bases+arms+seats+backs, hollow=True), layer("Wood", "oak", feet)], {"setting": ["home"]}


@piece("leather_sofa")
def leather_sofa():
    # Chesterfield 2.15 wide x .92 deep x .78 high: rolled arms level with the rolled back, deep buttons, bun feet
    L, L2, LD = "#9a5a38", "#a5633e", "#5e3320"
    body = [bx("base", -.93, .93, .10, .33, -.43, .40, L, round=.1), bx("rear", -.95, .95, .2, .68, -.43, -.27, L, round=.1)]
    btn = [(i*.17, .52 if i % 2 else .63) for i in range(-4, 5)] + [(i*.17, .41 if i % 2 == 0 else .52) for i in range(-4, 5)]
    btn = sorted(set(btn))
    tufts = grp("tufts", [ball("t", [x, y, -.262], [.075, .075, .085], LD) for x, y in btn], mode="sub", blend=.045)
    creases = grp("creases", [rod(f"c{i}{j}", [a, b, -.267], [c, d, -.267], .009, LD, round_=1) for i, (a, b) in enumerate(btn) for j, (c, d) in enumerate(btn) if c > a and math.hypot(c-a, d-b) < .21], mode="sub", blend=.022)
    back = grp("back", [*body[1:], cyl("roll", [0, .68, -.35], .10, 1.9, L, axis="x", round=.3, blend=.03), creases, tufts])
    buttons = [ball(f"b{i}", [x, y, -.295], .03, LD) for i, (x, y) in enumerate(btn)]
    arms = []
    for s in (-1, 1):
        arms.append(grp("arm", [bx("wall", s*.93-.08, s*.93+.08, .10, .66, -.43, .41, L, round=.15),
                                cyl("roll", [s*.965, .665, -.01], .115, .86, L, axis="z", round=.25, blend=.035),
                                grp("eyes", [ball("e", [s*(.81), y, z], [.08, .065, .065], LD) for y, z in ((.56, -.14), (.56, .08), (.56, .29))], mode="sub", blend=.04),
                                cyl("scroll_eye", [s*.965, .665, .425], .045, .05, LD, axis="z", mode="sub", blend=.012),
                                ball("centre", [s*.965, .665, .40], .045, L2)]))
    studs = [ball("stud", [s*x, y, .415], .026, "#b59455") for s in (-1, 1) for x, y in [(.875, .16+.065*i) for i in range(7)]]
    seats = [cush(f"seat{i}", x-.27, x+.27, .325, .455, -.28, .44, L2, r=.55, puff=.016) for i, x in enumerate((-.575, 0, .575))]
    apron = [grp("apron", [bx("front", -.85, .85, .11, .32, .36, .43, L, round=.3),
                           grp("dimples", [ball("d", [i*.19, .215, .44], .05, LD) for i in range(-4, 5)], mode="sub", blend=.035)]),
             *[ball("ab", [i*.19, .215, .414], .028, LD) for i in range(-4, 5)]]
    feet = [lathe("foot", [x, 0, z], [[.032, 0], [.05, .03], [.052, .06], [.03, .085], [.045, .11]], DWOOD) for x in (-.93, .93) for z in (-.36, .34)]
    return "Leather chesterfield sofa: rolled arms level with a rolled back, deep diamond buttoning, stud trim, three seat cushions, bun feet", [
        layer("Leather", "leather", [body[0], back, *arms, *seats, *apron, *buttons], rough=.42, hollow=True), layer("Brass", "brass", studs), layer("Wood", "oak", feet, finish="varnished")], {"setting": ["home"]}


@piece("footstool")
def footstool():
    # .60 x .45 x .43: thick square cushion on an upholstered box, four splayed tapered legs
    pad = [bx("frame", -.29, .29, .19, .295, -.22, .22, LIN, round=.3), cush("top", -.30, .30, .29, .42, -.23, .23, LIN2, r=.55, puff=.016),
           outline("piping", -.283, .283, -.213, .213, .293, .008, LINS, f=.05)]
    legs = [leg("leg", sx*.22, sz*.155, .215, .031, .016, WOOD, lean=(sx*.045, sz*.035)) for sx in (-1, 1) for sz in (-1, 1)]
    return "Footstool: padded rectangular top with piping on four splayed legs", [layer("Linen", "linen", pad, hollow=True), layer("Wood", "oak", legs, finish="varnished")], {"setting": ["home"]}


def pillow(n, x, y, z, w, h, d, c, tilt=18):
    """Pillow leaning back: thick in the middle, thin at its edges."""
    return grp(n, [bx("edge", -w/2, w/2, -h/2, h/2, -d*.22, d*.22, c, round=.9), ball("belly", [0, 0, 0], [w*.9, h*.9, d], c, blend=.04),
                   ball("dent", [0, -h*.05, d*.66], [w*.3, h*.5, d*.5], c, mode="sub", blend=.06)], at=[x, y, z], rotate=[-tilt, 0, 0])


def duvet(n, hw, top, z0, z1, drop, c, lip=True):
    """Cover over a mattress of half width hw: hangs down at both sides and the foot, its head edge folded back."""
    kids = [bx("sheet", -hw-.035, hw+.035, top-drop, top+.055, z0, z1+.035, c, round=.22),
            bx("under", -hw-.002, hw+.002, top-drop-.1, top-.02, z0-.1, z1+.002, c, mode="sub")]
    if lip: kids.append(bx("fold", -hw-.045, hw+.045, top+.02, top+.085, z0-.01, z0+.17, c, round=.8, blend=.025))
    kids += [rod("crease1", [-hw*.7, top+.11, z0+.45], [hw*.15, top+.108, z1-.2], .062, c, round_=1, mode="sub", blend=.05),
             rod("crease2", [hw*.3, top+.11, z0+.35], [hw*.8, top+.108, z1-.55], .062, c, round_=1, mode="sub", blend=.05),
             ball("puff", [-hw*.35, top+.02, z1-.45], [hw*.9, .1, .55], c, blend=.08)]
    return grp(n, kids)


@piece("king_size_bed")
def king_size_bed():
    # mattress 1.93 x 2.03, headboard 2.05 wide x 1.25 high: upholstered tufted headboard, platform, made up
    U, UD = "#bfb4a3", "#968b7b"
    head = [bx("board", -1.03, 1.03, .08, 1.25, -1.17, -1.04, U, round=.3),
            grp("cols", [bx("line", x-.003, x+.003, .5, 1.4, -1.05, -1.02, UD) for x in (-.62, -.21, .21, .62)], mode="seam", blend=.01),
            grp("rows", [bx("line", -1.1, 1.1, y-.003, y+.003, -1.05, -1.02, UD) for y in (.80, 1.03)], mode="seam", blend=.01),
            grp("buttons_in", [ball("b", [x, y, -1.035], .06, UD) for x in (-.62, -.21, .21, .62) for y in (.80, 1.03)], mode="sub", blend=.035)]
    frame = [bx("platform", -1.02, 1.02, .09, .37, -1.08, 1.10, U, round=.14), outline("welt", -1.012, 1.012, -1.0, 1.092, .34, .011, UD, f=.05)]
    feet = [lathe("foot", [x, 0, z], [[.04, 0], [.055, .1]], WOOD) for x in (-.92, .92) for z in (-1.04, 1.0)]
    mat = [bx("mattress", -.965, .965, .35, .59, -1.04, 1.015, SHEET, round=.3)]
    cover = [duvet("duvet", .965, .59, -.38, 1.015, .25, DUVET)]
    pillows = [pillow("big_l", -.46, .79, -.93, .80, .46, .2, PILLOW), pillow("big_r", .46, .79, -.93, .80, .46, .2, PILLOW),
               pillow("small_l", -.34, .72, -.74, .55, .33, .17, "#cbbfae", 24), pillow("small_r", .38, .72, -.74, .55, .33, .17, "#cbbfae", 24)]
    throw = [grp("throw", [bx("band", -1.02, 1.02, .40, .675, .28, .78, "#8c7a68", round=.2), bx("under", -.998, .998, .2, .632, .2, .9, "#8c7a68", mode="sub")]),
             grp("stripes", [bx("s", -1.027, 1.027, .40, .682, z, z+.05, "#d3c8b6", round=.2) for z in (.33, .66)] + [bx("under", -.999, .999, .2, .633, .2, .9, "#d3c8b6", mode="sub")])]
    return "King size bed: wide tufted headboard, upholstered platform, white duvet folded back, four pillows and a striped throw", [
        layer("Linen", "linen", head+frame, hollow=True), layer("Wood", "oak", feet), layer("Cotton_mattress", "cotton", mat, hollow=True),
        layer("Cotton_duvet", "cotton", cover, hollow=True), layer("Cotton_pillows", "cotton", pillows, hollow=True), layer("Wool_throw", "wool", throw, hollow=True)], {"setting": ["home"]}


@piece("canopy_bed")
def canopy_bed():
    # 1.75 x 2.2 x 2.15: square posts joined by a top frame, curtains tied back at all four corners, low arched headboard
    W, D = "#a8713f", "#8b5a30"; X, Z = .84, 1.07
    frame = [bx("post", X-.04, X+.04, 0, 2.15, z-.04, z+.04, W, round=.12, mirror="x") for z in (-Z, Z)]
    frame += [bx("top_end", -X, X, 2.075, 2.14, z-.03, z+.03, W, round=.15) for z in (-Z, Z)] + [bx("top_side", X-.03, X+.03, 2.074, 2.139, -Z, Z, W, round=.15, mirror="x")]
    frame += [bx("side_rail", X-.035, X+.02, .25, .43, -Z, Z, W, round=.1, mirror="x"), bx("foot_rail", -X, X, .251, .429, Z-.03, Z+.025, W, round=.1), bx("slats", -X, X, .27, .31, -Z, Z, D)]
    frame += [grp("headboard", [bx("panel", -X, X, .25, .80, -Z-.025, -Z+.03, D, round=.05), cyl("arch", [0, -.62, -Z+.002], 1.52, .055, D, axis="z"),
                                bx("clip", -.62, .62, .79, 1.1, -Z-.1, -Z+.1, D, mode="intersect")][:1]),
              poly("crest", [(-.62, .78), (.62, .78), (.34, .93), (0, .98), (-.34, .93)], -Z-.025, -Z+.025, D, soft=.05),
              bent("crest_edge", [(-.8, .80, -Z), (-.62, .80, -Z), (-.34, .93, -Z), (0, .985, -Z), (.34, .93, -Z), (.62, .80, -Z), (.8, .80, -Z)], .03, W, f=.15)]
    curtains, ties = [], []
    C, C2 = "#ded3c0", "#d2c5ae"
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i, (off, col) in enumerate(((0, C), (.085, C2), (.17, C), (.255, C2))):
                x = sx*(X+.055-off); xt = sx*(X+.05-off*.22); xb = sx*(X+.06-off*.62); z = sz*(Z+.035) + sz*(.015 if i % 2 else -.005)
                curtains.append(spl("fold", [[x, 2.09, z, .046], [sx*(X+.05-off*.6), 1.5, z, .04], [xt, 1.02, sz*(Z+.055), .026], [xb, .5, z, .044], [xb-sx*off*.1, .06, z, .058]], col, blend=.012))
            ties.append(torus("tie", [sx*(X+.012), 1.02, sz*(Z+.04)], .072, .022, "#b7a488"))
    mat = [bx("mattress", -.80, .80, .31, .56, -1.03, 1.02, SHEET, round=.3)]
    cover = [duvet("duvet", .80, .56, -.40, 1.0, .19, DUVET)]
    pillows = [pillow("p_l", -.38, .74, -.9, .66, .40, .19, PILLOW, 24), pillow("p_r", .38, .74, -.9, .66, .40, .19, PILLOW, 24), pillow("p_m", .1, .68, -.71, .42, .27, .14, "#c9bda9", 26)]
    return "Canopy bed: four square posts with a top frame, curtains tied back at each corner, arched headboard, made up", [
        layer("Wood", "oak", frame, finish="varnished"), layer("Linen_curtain", "linen", curtains+ties, rough=.9), layer("Cotton_mattress", "cotton", mat, hollow=True),
        layer("Cotton_duvet", "cotton", cover, hollow=True), layer("Cotton_pillows", "cotton", pillows, hollow=True)], {"setting": ["home"]}


@piece("four_poster_bed")
def four_poster_bed():
    # 1.75 x 2.25 x 2.1: four tall turned posts with spire finials, scrolled headboard, panelled footboard, no canopy
    W, D = "#91512c", "#763f22"; X, Z = .84, 1.08
    head_prof = [[.04, 0], [.062, .045], [.035, .09], [.05, .12], [.05, .72], [.068, .75], [.04, .80], [.033, .88], [.062, 1.02], [.058, 1.12], [.028, 1.24], [.046, 1.27], [.028, 1.30],
                 [.042, 1.42], [.024, 1.86], [.04, 1.89], [.02, 1.92], [.042, 1.99], [.018, 2.05], [.012, 2.12]]
    posts = [post("post", x, z, head_prof, W) for x in (-X, X) for z in (-Z, Z)]
    blocks = [bx("block", X-.062, X+.062, .20, .66, z-.062, z+.062, W, round=.1, mirror="x") for z in (-Z, Z)]
    rails = [bx("side_rail", X-.035, X+.025, .24, .44, -Z, Z, W, round=.1, mirror="x"), bx("slats", -X, X, .27, .31, -Z, Z, D)]
    foot = [grp("footboard", [bx("panel", -X, X, .22, .56, Z-.028, Z+.028, W, round=.08), bx("recess", -X+.16, X-.16, .28, .49, Z+.014, Z+.1, D, mode="sub"),
                              bx("field", -X+.21, X-.21, .315, .455, Z, Z+.03, W, round=.2)]),
            bx("cap", -X, X, .555, .605, Z-.042, Z+.042, D, round=.4)]
    head = [bx("head_panel", -X, X, .25, .95, -Z-.028, -Z+.028, D, round=.05),
            cyl("hump", [0, .98, -Z], .27, .056, D, axis="z"), cyl("shoulder", [.47, .93, -Z], .16, .055, D, axis="z", mirror="x"),
            bent("head_cap", [(-.8, .96, -Z), (-.62, 1.07, -Z), (-.47, 1.09, -Z), (-.33, 1.04, -Z), (-.27, 1.10, -Z), (-.19, 1.19, -Z), (0, 1.255, -Z), (.19, 1.19, -Z), (.27, 1.10, -Z), (.33, 1.04, -Z), (.47, 1.09, -Z), (.62, 1.07, -Z), (.8, .96, -Z)], .03, W, f=.06),
            cyl("medallion", [0, 1.04, -Z+.025], .085, .025, W, axis="z", round=.6)]
    mat = [bx("mattress", -.80, .80, .31, .57, -1.04, 1.03, SHEET, round=.3)]
    cover = [duvet("duvet", .80, .57, -.45, .985, .15, DUVET)]
    runner = [grp("runner", [bx("band", -.853, .853, .44, .66, .05, .62, "#b4a58c", round=.2), bx("under", -.832, .832, .2, .615, -.1, .8, "#b4a58c", mode="sub")])]
    pillows = [pillow("p_l", -.38, .76, -.91, .66, .40, .19, PILLOW, 24), pillow("p_r", .38, .76, -.91, .66, .40, .19, PILLOW, 24)]
    return "Four poster bed: four tall turned posts with spire finials, scrolled headboard, panelled footboard, made up", [
        layer("Wood", "lumber", posts+blocks+rails+foot+head, finish="varnished"), layer("Cotton_mattress", "cotton", mat, hollow=True),
        layer("Cotton_duvet", "cotton", cover, hollow=True), layer("Cotton_pillows", "cotton", pillows, hollow=True), layer("Wool_runner", "wool", runner, hollow=True)], {"setting": ["home"]}


@piece("toddler_bed")
def toddler_bed():
    # 1.45 long x .80 wide x .76 high, lying along x, head at -x: arched slatted ends, half guard rails on both sides
    W = "#d3b287"; X, Z = .70, .37
    wood = []
    for x, h, a in ((-X, .66, .10), (X, .50, .09)):
        wood += [bx("post", x-.03, x+.03, 0, h, z-.03, z+.03, W, round=.2) for z in (-Z, Z)]
        wood += [bent("arch", [(x, h-.025, -Z), (x, h+a*.72, -Z*.55), (x, h+a, 0), (x, h+a*.72, Z*.55), (x, h-.025, Z)], .032, W, f=.14),
                 bx("mid", x-.022, x+.022, .19, .27, -Z, Z, W, round=.2)]
        wood += [bx("slat", x-.013, x+.013, .25, h-.04+a*f, z-.022, z+.022, W, round=.35) for z, f in ((-.24, .55), (-.12, .9), (0, 1.0), (.12, .9), (.24, .55))]
    for s in (-1, 1):
        z = s*Z
        wood += [bx("rail", -X, X, .18, .28, z-.02, z+.02, W, round=.2),
                 bent("guard", [(-X, .53, z), (.02, .53, z), (.06, .47, z), (.06, .27, z)], .025, W, f=.07),
                 *[bx("g_slat", x-.018, x+.018, .27, .52, z-.012, z+.012, W, round=.35) for x in (-.54, -.42, -.30, -.18, -.06)]]
    mat = [bx("mattress", -.675, .675, .24, .37, -.345, .345, SHEET, round=.35)]
    quilt = [bx("base", -.26, .665, .29, .392, -.355, .355, "#eef0ee", round=.25)]
    cols = ["#8fbcd4", "#f0d58a", "#eef0ee", "#e59f83", "#a9cfa4"]
    for i in range(5):
        for j in range(4):
            x, z = -.245+i*.18, -.34+j*.17
            c = cols[(i*2+j*3) % 5]
            if c != "#eef0ee": quilt.append(bx("patch", x+.006, x+.174, .36, .398, z+.006, z+.164, c, round=.2))
    quilt.append(bx("fold", -.28, -.17, .35, .415, -.357, .357, "#eef0ee", round=.8))
    pil = [grp("pillow", [bx("edge", -.145, .145, -.03, .03, -.23, .23, "#f3efe6", round=.9), ball("belly", [0, 0, 0], [.27, .11, .43], "#f3efe6", blend=.03)], at=[-.49, .41, 0], rotate=[0, 0, -8]),
           grp("print", [bx("p", -.53, -.45, .448, .468, z-.04, z+.04, c, round=.6) for z, c in ((-.09, "#e59f83"), (.08, "#8fbcd4"))][:0] or [ball("p", [-.49, .455, 0], [.11, .02, .22], "#f0d58a")])]
    return "Toddler bed: low light wood bed with arched slatted ends, half guard rails, patchwork quilt and one pillow", [
        layer("Wood", "lumber", wood, finish="painted"), layer("Cotton_mattress", "cotton", mat, hollow=True), layer("Cotton_quilt", "cotton", quilt, hollow=True), layer("Cotton_pillow", "cotton", pil, hollow=True)], {"setting": ["home"]}


@piece("race_car_bed")
def race_car_bed():
    # 2.15 long x 1.10 wide x .72 high, nose at +x, spoiler at the head (-x): car-shaped sides round an open bed
    R, K, G = "#c3302a", "#2e2d2f", "#d9b347"
    sides = []
    for s in (-1, 1):
        z0, z1 = sorted((s*.38, s*.50))
        parts = [poly("rear", [(-1.03, .09), (-.45, .09), (-.45, .50), (-.62, .57), (-1.0, .52)], z0, z1, R, soft=.05),
                 poly("door", [(-.5, .09), (.45, .09), (.45, .36), (-.5, .36)], z0, z1, R, soft=.04),
                 poly("front", [(.4, .09), (1.02, .09), (1.02, .22), (.75, .37), (.4, .44)], z0, z1, R, soft=.05)]
        parts += [cyl("well", [x, .19, s*.51], .225, .2, K, axis="z", mode="sub") for x in (-.68, .66)]
        sides.append(grp("side", parts))
        sides += [torus("arch", [x, .19, s*.485], .228, .038, R, axis="z") for x in (-.68, .66)]
    arches_cut = grp("body", sides + [bx("floor_cut", -1.3, 1.3, -.3, .08, -.7, .7, R, mode="sub")])
    ends = [bx("head_wall", -1.04, -.93, .09, .54, -.44, .44, R, round=.35),
            grp("nose", [poly("hood", [(.62, .09), (1.08, .09), (1.08, .19), (.92, .29), (.62, .40)], -.44, .44, R, soft=.07),
                         bx("mouth", 1.03, 1.2, .12, .185, -.2, .2, K, mode="sub", blend=.02)])]
    deck = [bx("deck", -.95, .7, .09, .19, -.40, .40, K)]
    spoiler = [bx("wing", -1.09, -.93, .665, .715, -.55, .55, R, round=.6), bx("tip", -1.10, -.92, .63, .745, .53, .57, R, round=.5, mirror="z"),
               rod("stay", [-.98, .48, .27], [-1.02, .68, .27], .033, R, mirror="z")]
    stripe = [bx("door_stripe", -.40, .34, .20, .265, .49, .512, G, round=.3, mirror="z"),
              grp("hood_stripe", [bx("s", -.19, .19, -.012, .012, -.075, .075, G, round=.3)], at=[.81, .343, 0], rotate=[0, 0, -20])]
    lamps = [ball("lamp", [.985, .235, .29], [.13, .07, .15], "#eef2f4", mirror="z")]
    seatback = [bx("mouth_back", 1.0, 1.045, .11, .195, -.21, .21, K)]
    wheels = {}
    layers = [layer("Plastic", "plastic", [arches_cut]+ends+spoiler, hollow=True), layer("Plastic_trim", "plastic", stripe+lamps, hollow=True), layer("Plastic_dark", "plastic", deck+seatback, hollow=True)]
    for i, (x, s) in enumerate(((-.68, 1), (.66, 1), (-.68, -1), (.66, -1)), 1):
        tyre = [grp("tyre", [cyl("t", [x, .19, s*.49], .19, .14, K, axis="z", round=.35), cyl("bore", [x, .19, s*.55], .115, .09, K, axis="z", mode="sub")])]
        hub = [cyl("disc", [x, .19, s*.505], .12, .05, "#b9bec4", axis="z"), grp("spokes", [bx("sp", -.018, .018, .02, .115, -.02, .02, "#d5d9dd", repeat=rad(5, 0, "z"))], at=[x, .19, s*.535]),
               ball("cap", [x, .19, s*.545], .055, "#d5d9dd")]
        axle = [cyl("axle", [x, .19, s*.40], .028, .12, K, axis="z")]
        layers += [layer(f"Plastic_wheel_{i}", "plastic", tyre+axle, hollow=True), layer(f"Aluminium_hub_{i}", "aluminium", hub, hollow=True)]
        wheels[f"wheel_{i}"] = part([f"Plastic_wheel_{i}", f"Aluminium_hub_{i}"], "spin", [x, .19, s*.49], [0, 0, 1])
    mat = [bx("mattress", -.94, .63, .18, .37, -.385, .385, SHEET, round=.3)]
    cover = [grp("blanket", [bx("b", -.38, .635, .30, .40, -.39, .39, "#3f6fae", round=.3), bx("fold", -.40, -.28, .355, .42, -.39, .39, "#e9e6df", round=.8)])]
    pil = [pillow("pillow", -.79, .45, 0, .5, .25, .14, PILLOW, 0)]
    pil = [grp("pillow_flat", [bx("edge", -.14, .14, -.03, .03, -.27, .27, PILLOW, round=.9), ball("belly", [0, 0, 0], [.27, .12, .5], PILLOW, blend=.03)], at=[-.72, .42, 0])]
    layers += [layer("Cotton_mattress", "cotton", mat, hollow=True), layer("Cotton_blanket", "cotton", cover, hollow=True), layer("Cotton_pillow", "cotton", pil, hollow=True)]
    return "Race car bed: red car-shaped sides and nose round a mattress, spoiler at the head, four wheels", layers, {"setting": ["home"], "parts": wheels}


@piece("air_mattress")
def air_mattress():
    # 1.0 x 1.92 x .25, along z: blow-up bed with lengthwise air tubes on top, two welded seams, valve panel
    C, CD = "#d6cebf", "#b3aa9a"
    body = [bx("body", -.5, .5, 0, .21, -.96, .96, C, round=.75)]
    tubes = [rod("tube", [x, .192, -.81], [x, .192, .81], .056, C, round_=1, blend=.012) for x in (-.33, -.22, -.11, 0, .11, .22, .33)]
    rim = [outline("rim", -.435, .435, -.895, .895, .187, .052, C, f=.16)]
    seams = [outline("seam_low", -.492, .492, -.952, .952, .065, .012, CD, f=.17), outline("seam_high", -.488, .488, -.948, .948, .158, .012, CD, f=.17)]
    valve = [bx("panel", -.085, .085, .07, .155, .945, .972, "#3d4246", round=.3), cyl("valve", [-.035, .112, .974], .027, .02, "#8b9298", axis="z", round=.3), cyl("switch", [.04, .112, .974], .016, .016, "#c9ced2", axis="z")]
    return "Air mattress: inflated bed with rounded lengthwise ribs, welded seams and a valve panel at the end", [
        layer("Plastic", "plastic", body+tubes+rim+seams, rough=.6, hollow=True), layer("Plastic_valve", "plastic", valve)], {"setting": ["home"]}


@piece("mattress")
def mattress():
    # 1.5 x 2.0 x .27, along z: quilted top in diamonds, piped edges, quilted side border
    C, CD = "#eeece6", "#c5c1b8"
    body = bx("body", -.75, .75, 0, .27, -1.0, 1.0, C, round=.3)
    quilt = []
    for a in (45, -45):
        quilt.append(grp("lines", [box("l", [i*.24, .27, 0], [.006, .02, 4.0], CD) for i in range(-6, 7)], rotate=[0, a, 0]))
    top = grp("quilting", [body, grp("cut", [grp("net", quilt), bx("in", -.66, .66, .2, .35, -.91, .91, CD, mode="intersect")], mode="seam", blend=.016)])
    sides = [grp(f"side{a}", [box("l", [0, .135, i*.2], [1.7, .2, .006], CD, rotate=[a, 0, 0]) for i in range(-4, 5)]) for a in (45, -45)]
    ends = [grp(f"end{a}", [box("l", [i*.2, .135, 0], [.006, .2, 2.2], CD, rotate=[0, 0, a]) for i in range(-3, 4)]) for a in (45, -45)]
    side = grp("side_quilt", [grp("net", sides+ends), bx("band", -.9, .9, .05, .22, -1.1, 1.1, CD, mode="intersect")], mode="seam", blend=.01)
    piping = [outline("pipe_top", -.736, .736, -.986, .986, .248, .013, CD, f=.05), outline("pipe_bottom", -.736, .736, -.986, .986, .022, .013, CD, f=.05)]
    return "Mattress: thick white mattress with a diamond quilted top and piped edges", [layer("Cotton", "cotton", [grp("body_quilt", [top, side])]+piping, hollow=True)], {"setting": ["home"]}


@piece("sleeping_bag")
def sleeping_bag():
    # 2.15 x .82 x .14, along z, head at -z: rounded hood end, puffed cross channels, one corner of the top folded back, zip
    C, CD, IN, Z_ = "#8f8778", "#716a5e", "#c9c1b0", "#3f3d39"
    pad = [bx("pad", -.43, .43, 0, .07, -.72, 1.07, C, round=.9), cyl("head_end", [0, .035, -.68], .455, .07, C, round=.6, blend=.04)]
    chan = [ball("puff", [0, .062, z], [.87, .105, .215], C, blend=.035) for z in (-.20, .0, .20, .40, .60, .80)] + [bx("toe", -.41, .41, .02, .115, .86, 1.055, C, round=.85, blend=.012)]
    chest = [bx("chest", -.42, .42, .03, .105, -.56, -.28, IN, round=.8)]
    hood = [bent("hood_rim", [(-.385, .072, -.50), (-.40, .075, -.78), (-.27, .078, -.99), (0, .08, -1.045), (.27, .078, -.99), (.40, .075, -.78), (.385, .072, -.50)], .055, C, f=.14),
            ball("hood_pad", [0, .055, -.80], [.64, .075, .36], IN, blend=.02)]
    flap = [poly("flap", [(-.30, .30), (.37, .24), (.37, .66)], .0, .045, IN, soft=.015, rotate=[90, 0, 0])]
    flap = [grp("flap", [poly("tri", [(-.37, -.55), (.435, -.62), (.435, -.12)], -.022, .022, IN, soft=.018)], at=[0, .115, 0], rotate=[90, 0, 0]),
            rod("fold_edge", [-.36, .122, -.548], [.424, .122, -.125], .022, IN, round_=1)]
    zipper = [bent("zip", [(.434, .055, -.55), (.44, .045, .92), (.35, .045, 1.066), (-.35, .045, 1.066)], .012, Z_, f=.1)]
    return "Sleeping bag laid flat: hooded rounded head, padded cross channels, corner folded back to show the lining, side zip", [
        layer("Cloth", "cloth", pad+chan+hood[:1], hollow=True), layer("Cotton_lining", "cotton", chest+hood[1:]+flap, hollow=True), layer("Plastic_zip", "plastic", zipper)], {"setting": ["camp"]}


@piece("hammock_with_stand")
def hammock_with_stand():
    # 3.3 x 1.2 x 1.3: steel stand (floor beam, two slanting arms, two cross feet) and a sagging cloth bed with spreader bars
    S_, C, CS = "#8a857e", "#e6dcc6", "#c49a6c"
    stand = [rod("beam", [-.95, .10, 0], [.95, .10, 0], .038, S_),
             bent("arm_l", [(-.8, .10, 0), (-1.02, .11, 0), (-1.66, 1.27, 0)], .036, S_, f=.12),
             bent("arm_r", [(.8, .10, 0), (1.02, .11, 0), (1.66, 1.27, 0)], .036, S_, f=.12),
             bent("foot_l", [(-.98, .032, -.55), (-.98, .085, -.2), (-.98, .10, 0), (-.98, .085, .2), (-.98, .032, .55)], .032, S_, f=.1),
             bent("foot_r", [(.98, .032, -.55), (.98, .085, -.2), (.98, .10, 0), (.98, .085, .2), (.98, .032, .55)], .032, S_, f=.1),
             ball("hook", [1.66, 1.27, 0], .09, S_, mirror="x")]
    # the bed: an arc of a circle, ends at x=+-1.05, y=.86, lowest point .46
    R = (1.05**2+.40**2)/.8; cy = .46+R
    def y(x): return cy-math.sqrt(R*R-x*x)
    def arc(n, z0, z1, c, grow=0):
        return grp(n, [cyl("outer", [0, cy, (z0+z1)/2], R+.014+grow, z1-z0, c, axis="z"), cyl("inner", [0, cy, (z0+z1)/2], R-.014-grow, z1-z0+.2, c, axis="z", mode="sub"),
                       bx("keep", -1.05, 1.05, 0, 1.0, z0-.1, z1+.1, c, mode="intersect")])
    cloth = [arc("sheet", -.46, .46, C)]
    stripes = [arc("stripe", z-.032, z+.032, CS, grow=.006) for z in (-.27, 0, .27)]
    hems = [bent("hem", [(x, y(x), z) for x in (-1.05, -.8, -.5, -.2, 0, .2, .5, .8, 1.05)], .027, C, f=.05, seg=2) for z in (-.46, .46)]
    bars = [cyl("bar", [1.06, y(1.05), 0], .032, 1.04, "#b98a55", axis="z", round=.5, mirror="x")]
    ropes = [rod("rope", [1.065, y(1.05), z], [1.64, 1.265, z*.04], .014, "#d8ccb0", mirror="x") for z in (-.44, -.264, -.088, .088, .264, .44)]
    return "Hammock with stand: striped cloth bed sagging between two spreader bars, roped to the arms of a steel tube stand", [
        layer("Steel", "steel", stand, finish="painted"), layer("Canvas", "canvas", cloth+stripes+hems), layer("Wood", "lumber", bars), layer("Rope", "rope", ropes)], {"setting": ["garden"]}


run(__file__)
