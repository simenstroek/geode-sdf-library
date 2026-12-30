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


run(__file__)
