"""Pieces of the grow list the judge made after two weak rounds: hands, mouth, teeth. python tools/designs/gr_judge.py [id ...]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from human_kit import head, hand, thumb_nail, tooth_arch, CURLED
SK, NA, IN = "#dba07c", "#efc9b4", "#b9654f"
WR = lambda y=-.030: bx("cut", -.2, .2, -.3, y, -.2, .2, IN, mode="sub")
def out(about, skin, nails, tags=None, **k):
    f = lambda s: [grp("hand", s, at=[0, .030, 0], **k)]
    return about, [layer("Skin", "skin", f(skin), rough=.6), layer("Nail", "horn", f(nails), rough=.35)], {"mount": "surface", **(tags or {})}


@piece("hand")
def hand_():
    s, n = hand(SK, NA)
    lines = [fine("line", [spl("l", [[-.036, .070, .0165, .0011], [-.014, .056, .0140, .0010], [-.004, .024, .0170, .0010]], "#c98a68")], 10), fine("line2", [spl("l", [[.036, .066, .0150, .0010], [.010, .064, .0130, .0010], [-.020, .076, .0150, .0009]], "#c98a68")], 10)]
    for l in lines: l.update(mode="sub", blend=.0022)
    return out("Open hand from real bone lengths, palm forward, cut flat at the wrist", [*s, *lines, WR()], [*n, thumb_nail([-.0745, .0980, .0085], [0, 40, 24], NA)])


@piece("fist")
def fist():
    s, n = hand(SK, NA, dict(index=CURLED, middle=CURLED, ring=CURLED, little=(4, 80, 100, 48)), ((-.0430, .0400, .0270), (-.0310, .0620, .0530), (-.0030, .0680, .0600)))
    return out("Closed fist: four fingers rolled into the palm, thumb across them", [*s, WR()], [thumb_nail([-.0050, .0683, .0668], [90, 0, 0], NA) | {"rotate": [0, 8, 72]}])


@piece("peace_sign_hand")
def peace():
    s, n = hand(SK, NA, dict(index=(-12, 3, 5, 3), middle=(9, 2, 4, 3), ring=CURLED, little=(4, 80, 100, 48)), ((-.0420, .0400, .0260), (-.0240, .0560, .0500), (.0040, .0660, .0600)))
    return out("Peace sign: index and middle finger up, thumb over the ring finger", [*s, WR()], [*n[:2], thumb_nail([.0015, .0655, .0660], [0, 8, 72], NA)])


@piece("thumbs_up")
def thumbs():
    s, n = hand(SK, NA, {f: CURLED for f in ("index", "middle", "ring")} | {"little": (4, 80, 100, 48)}, ((-.0430, .0440, .0120), (-.0780, .0560, .0100), (-.1070, .0480, .0040)))
    turn = lambda q: [grp("hand", q, at=[-.045, .045, 0], rotate=[0, 0, -90])]
    return "Thumb up: fist on its side, thumb straight up", [layer("Skin", "skin", turn([*s, WR()]), rough=.6), layer("Nail", "horn", turn([thumb_nail([-.1040, .0500, -.0035], [0, 0, 84], NA)]), rough=.35)], {"mount": "surface"}


@piece("mouth")
def mouth():
    # the part of the head around the lips, 8.5 cm wide, cut flat behind
    S1, LIP = SK, "#c65f5c"
    from human_kit import head as H
    shapes = [x for x in H(S1, neck=False, open_eyes=False, lip=LIP, dark="#6d2a2a") if x["name"] not in ("ear", "lids", "nostril", "wing", "bridge")]
    keep = [S("cylinder", "keep", [0, .0500, .10], [.088, .20, .062], S1, axis="z", mode="intersect", round=0), bx("back", -.2, .2, -.2, .4, -.3, .070, IN, mode="sub")]
    return "Mouth: the lips and the skin around them, from the head of human_kit", [layer("Skin", "skin", [grp("mouth", [*shapes, *keep], at=[0, -.0190, -.088])], rough=.55)], {"mount": "surface"}


@piece("teeth")
def teeth():
    # dental model: both jaws 6.4 cm wide, open 2.4 cm, on plaster bases with a steel hinge behind
    G, G2, T, PL, ST = "#d9707a", "#c55c68", "#f4eedd", "#e7ddc6", "#9aa0a4"
    up = [.0086, .0068, .0078, .0070, .0068, .0100, .0094]; lo = [.0056, .0061, .0070, .0071, .0072, .0108, .0102]; z0 = -.008
    def jaw(y, s, a, b):
        arch = [grp("ridge", [S("cylinder", "o", [0, y+s*.0045, z0], [2*a+.010, .0115, 2*b+.010], G, round=.6), S("cylinder", "i", [0, y+s*.004, z0], [2*a-.013, .05, 2*b-.015], G2, mode="sub", blend=.003), bx("front", -.1, .1, -.1, .2, z0-.002, .1, G, mode="intersect")]),
                S("cylinder", "vault", [0, y+s*.0085, z0], [2*a, .004, 2*b], G2), bx("half", -.1, .1, -.1, .2, z0-.018, .1, G, mode="intersect")]
        for i in range(-5, 6):   # the gum rises between the teeth and bulges over every root
            t = i*14.5; arch.append(ball(f"root{i}", [a*1.09*sn(t), y+s*.0035, z0+b*1.07*cs(t)], [.0072, .0130, .0050], G, blend=.003, rotate=[0, t, 0]))
        return arch
    pts = [(-.034, -.026), (.034, -.026), (.037, .004), (.026, .036), (.010, .043), (-.010, .043), (-.026, .036), (-.037, .004)]
    base = lambda n, y0, y1: grp(n, [poly("plate", pts, y0, y1, PL, soft=.002)], rotate=[-90, 0, 0], mirror="z") if False else grp(n, [grp("t", [poly("plate", [(x, -z) for x, z in reversed(pts)], y0, y1, PL, soft=.002)], rotate=[-90, 0, 0])])
    U, D = .0560, .0270
    gums = [*jaw(U, 1, .0305, .0400), *jaw(D, -1, .0290, .0378)]
    gums = [bx("clip", 0, .001, 0, .001, 0, .001, G)][:0]+gums
    bone = tooth_arch("u", .0308, .0402, U+.0015, U-.0110, z0, T, up)+tooth_arch("l", .0292, .0380, D-.0015, D+.0098, z0, T, lo)
    hinge = [rod("post", [.026, .010, -.029], [.026, .073, -.029], .0022, ST, mirror="x"), rod("bar", [-.030, .0415, -.029], [.030, .0415, -.029], .0026, ST), bx("foot_low", .020, .032, .006, .012, -.031, -.022, ST, mirror="x"), bx("foot_top", .020, .032, .071, .077, -.031, -.022, ST, mirror="x")]
    return "Dental model: two tooth arches with gums on plaster bases, hinged behind", [layer("Plaster", "plaster", [base("base_low", .0, .0175), base("base_top", .0655, .083)]), layer("Plastic_gum", "plastic", gums, rough=.45), layer("Bone_teeth", "bone", bone, rough=.25), layer("Steel", "steel", hinge)], {"mount": "surface", "setting": ["hospital"]}


HEART = "#cf2430"
def heart_shapes():
    """Two leaning eggs that cross at the tip: 46 cm wide, 42 high, 21 deep, thickest in the middle."""
    # the outline of two circles and the wedge that touches both, swollen by an ellipsoid
    plan = [cyl("lobe_r", [.100, .290, 0], .115, .3, HEART, axis="z"), cyl("lobe_l", [-.100, .290, 0], .115, .3, HEART, axis="z", blend=.006), poly("wedge", [(0, .010), (.1845, .212), (.100, .300), (-.100, .300), (-.1845, .212)], -.15, .15, HEART, blend=.010)]
    return [grp("heart", [*plan, ball("swell", [0, .225, 0], [.490, .500, .235], HEART, mode="intersect", blend=.045)])]


@piece("heart_red_solid")
def heart():
    return "Red heart: one puffy smooth form", [layer("Plastic", "plastic", heart_shapes(), rough=.25, hollow=True)], {"is": "heart"}


@piece("broken_heart")
def broken():
    # a jagged gap from the notch down, closing above the tip where the halves still touch
    z = [(.006, .46), (-.030, .345), (.028, .275), (-.024, .205), (.020, .145), (-.004, .095)]
    gap = [grp(f"gap{i}", [box("cut", [0, 0, 0], [.017-.0018*i, math.dist(a, b)+.012, .5], "#8e1620")], at=[(a[0]+b[0])/2, (a[1]+b[1])/2, 0], rotate=[0, 0, round(-math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 2)]) for i, (a, b) in enumerate(zip(z, z[1:]))]
    return "Broken heart: a puffy heart split by a jagged gap", [layer("Plastic", "plastic", [*heart_shapes(), grp("crack", gap, mode="sub")], rough=.25, hollow=True)], {}


@piece("skirt")
def skirt():
    # knee length, 52 cm; sixteen knife pleats, each lapping over the next, on a waistband 26 cm across
    C, C2, N = "#34508f", "#2a4178", 16
    r0, r1, H = .128, .262, .475; tilt = math.degrees(math.atan2(r1-r0, H)); L_ = math.hypot(r1-r0, H)
    panel = grp("panel", [grp("yaw", [poly("cloth", [(-.0640, -L_/2), (.0640, -L_/2), (.0315, L_/2), (-.0315, L_/2)], -.0045, .0045, C)], rotate=[0, 13, 0])], rotate=[-tilt, 0, 0])
    pleats = grp("pleats", [panel], at=[0, H/2, 0], repeat=rad(N, (r0+r1)/2-.004), blend=.0015)
    band = [ring("band", .468, .515, .141, .124, C2, round=.15), cyl("button", [0, .492, .1415], .0085, .006, "#d8c9a4", axis="z", round=.3)]
    return "Pleated skirt: sixteen flat knife pleats that lap one over the other, waistband with a button", [layer("Cloth", "wool", [pleats, *band])], {"setting": ["home"]}


@piece("fingerprint")
def fingerprint():
    # an oval slab 40 x 55 cm with the loop pattern of a finger tip: nested loops that lean, their legs running out to the lower edge
    B, R = "#d9cdb0", "#8d5a44"; T = .011
    loops = []
    for i in range(10):
        r = .0135+.0215*i; w = .0100
        loops.append(grp(f"loop{i}", [grp("arc", [cyl("o", [0, 0, 0], r+w/2, T, R, axis="z"), cyl("i", [0, 0, 0], max(r-w/2, .001), 1, R, axis="z", mode="sub"), bx("upper", -1, 1, 0, 1, -1, 1, R, mode="intersect")]),
                                      grp("leg", [box("l", [0, -.175, 0], [w, .352, T], R)], at=[r, 0, 0], rotate=[0, 0, 4+1.6*i]), grp("leg2", [box("l", [0, -.175, 0], [w, .352, T], R)], at=[-r, 0, 0], rotate=[0, 0, -4-1.6*i])]))
    print_ = grp("print", [grp("lean", [*loops, grp("core", [box("c", [0, -.09, 0], [.0100, .16, T], R)])], at=[.006, .285, .0615], rotate=[0, 0, -11]), S("cylinder", "edge", [0, .275, .06], [.355, .2, .505], R, axis="z", mode="intersect")])
    slab = [S("cylinder", "slab", [0, .275, 0], [.400, .115, .550], B, axis="z", round=.12), bx("foot", -.09, .09, 0, .02, -.0575, .0575, B, round=.1)]
    return "Fingerprint: nested leaning loops raised on an oval slab", [layer("Stone", "sandstone", slab), layer("Plastic", "plastic", [print_])], {}


@piece("recycling_symbol")
def recycling():
    # three bent bands chasing each other clockwise round a triangle, 46 cm wide; thin struts behind hold them together
    G, G2, W, Q = "#3f9e46", "#2f7f38", .076, .200
    def leg(n, side_, a, b, c, z):   # a band from the corner along one side; side_ 1 runs down to the right
        dx, dy = side_*.5, -.8660254; m = (a+b)/2
        return grp(n, [box("band", [0, 0, 0], [W, b-a, .036], c, round=.12)], at=P(dx*m, Q+dy*m, z), rotate=[0, 0, side_*30])
    tip = grp("tip", [poly("head", [(-.074, 0), (0, -.092), (.074, 0)], -.018, .018, G, soft=.004)], at=P(.5*.138, Q-.8660254*.138, .004), rotate=[0, 0, 30])
    unit = [grp("arrow", [grp("bend", [leg("tail", -1, -.03, .072, G2, 0), leg("run", 1, -.03, .142, G, .004), bx("flat", -.3, .3, -.3, Q+.020, -.3, .3, G, mode="intersect")]), tip]), rod("strut", [0, Q, -.024], [.1732, -Q/2, -.024], .0085, G2)]
    return "Recycling symbol: three folded arrows chasing clockwise", [layer("Plastic", "plastic", [grp(f"turn{i}", unit, at=[0, .175, 0], rotate=[0, 0, -120*i]) for i in range(3)])], {}


@piece("crumpled_paper")
def crumpled():
    # a sheet squeezed into a ball of 8 cm: sharp folds stand out all round, two whites
    import random
    r = random.Random(11); C, C2 = "#f1efe8", "#dedbd1"; sheets = [ball("core", [0, .040, 0], .060, C2)]
    for i in range(46):
        a, h = i*137.508, 1-2*(i+.5)/46; q = math.sqrt(1-h*h); d = (q*cs(a), h, q*sn(a)); o = r.uniform(.015, .021); s = r.uniform(.024, .034)
        sheets.append(box(f"fold{i}", P(d[0]*o, .040+d[1]*o, d[2]*o), P(s, s*r.uniform(.6, 1), s*r.uniform(.45, .8)), C if i % 3 else C2, rotate=[round(r.uniform(0, 180), 1) for _ in range(3)]))
    return "Crumpled sheet of paper: a ball of sharp folds", [layer("Paper", "paper", [*sheets, bx("ground", -.2, .2, -.2, .0035, -.2, .2, C2, mode="sub")], hollow=True)], {"mount": "surface"}


@piece("tutu")
def tutu():
    # ballet skirt 76 cm across: four thin sheets of tulle, pleated, each a little shorter and steeper than the one above; satin band
    out = []
    for i, (r, y, c) in enumerate(((.380, .245, "#f7cfe0"), (.365, .205, "#f3bcd3"), (.345, .165, "#eda9c6"), (.315, .125, "#e697ba"))):
        n = 34; yo = .292-.006*i; a = math.degrees(math.atan2(yo-y, r-.115)); l = math.hypot(yo-y, r-.115); m = (r+.115)/2; ym = (yo+y)/2
        sheet = lathe("sheet", [0, 0, 0], [[r-.012, y-.0045], [r, y], [.120, yo], [.105, yo+.0045]], c)
        under = lathe("under", [0, 0, 0], [[r-.030, y-.012], [.100, yo-.0085]], c, mode="sub")
        pleat = grp("pleats", [grp("tilt", [box("p", [0, 0, 0], [.0085, .0105, l*.97], c, rotate=[0, 0, 0])], rotate=[a, 0, 0])], at=[0, ym-.0005, 0], repeat=rad(n, m))
        wave = grp("wave", [cyl("w", [0, 0, 0], .0165, .2, c)], at=[0, y, 0], repeat=rad(n, r+.0095), mode="sub", rotate=[0, 180/n, 0])
        out.append(grp(f"tulle{i}", [sheet, under, pleat, wave], rotate=[0, 3.1*i, 0]))
    band = [ring("band", .270, .318, .128, .112, "#c94f86", round=.2)]
    return "Ballet tutu: four pleated sheets of tulle under a satin band", [layer("Cloth", "cloth", out), layer("Silk_band", "silk", band, rough=.45)], {"setting": ["theatre"]}


run(__file__)
