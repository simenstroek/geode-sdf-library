"""Sheet 2 rows 7-8: a femur, three pressed clay tablets and twelve signs as solid upright objects."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import curve

T = .10      # thickness of a sign
D = .3       # depth of the outline shapes, before the slab trims them


def seg(n, a, b, w, c, **k):
    """Flat bar of the outline from a to b (x, y), square ends."""
    return box(n, P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), P(math.dist(a, b), w, D), c, rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 3)], **k)
def cir(n, x, y, r, c, **k): return cyl(n, P(x, y, 0), r, D, c, axis="z", **k)
def stroke(n, pts, w, c, caps=False, smooth=True):
    """Even flat stroke along a curve through the points."""
    if smooth: pts = [(float(q[0]), float(q[1])) for q in curve([(x, y, 0) for x, y in pts], 5)]
    pts = [p for i, p in enumerate(pts) if not i or math.dist(p, pts[i-1]) > 1e-4]
    pts = [pts[0], *[p for p in pts[1:-1] if min(math.dist(p, pts[0]), math.dist(p, pts[-1])) > w/2], pts[-1]]
    ends = pts if caps else pts[1:-1]
    return grp(n, [seg(f"s{i}", a, b, w, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))] + [cir(f"j{i}", x, y, w/2, c) for i, (x, y) in enumerate(ends)])
def slab(n, outline, c, t=T, soft=.014, more=()):
    """Outline shapes trimmed to a plate standing on y = 0, every edge softly bevelled."""
    return grp(n, [grp("outline", outline), box("plate", [0, 1, 0], [2, 2, t], c, mode="intersect", blend=soft), *more])
def sign(about, shapes, material="plastic", **tags):
    return about, [layer(material.capitalize(), material, shapes)], tags
def px(x, y, s=.00215, x0=150, y0=252):
    """Point of a 300 px reference picture in metres."""
    return (round((x-x0)*s, 4), round((y0-y)*s, 4))


@piece("femur")
def femur():
    # thigh bone 45 cm, lying on the ground
    C = "#e8dcc0"
    bone = [spl("shaft", [[-.16, .042, .004, .026], [-.07, .034, -.004, .019], [.05, .034, -.004, .019], [.15, .045, .002, .028]], C, blend=.015),
            ball("flare", [.152, .045, 0], [.075, .062, .055], C, blend=.025), ball("trochanter", [.176, .040, -.030], [.06, .05, .06], C, blend=.015),
            rod("neck", [.158, .048, 0], [.197, .066, .055], .02, C, round_=1, blend=.018), ball("head", [.206, .072, .068], .066, C, blend=.004),
            ball("flare2", [-.170, .043, 0], [.07, .06, .078], C, blend=.025),
            grp("condyles", [ball("a", [-.200, .040, .027], [.068, .08, .048], C), ball("b", [-.200, .040, -.027], [.068, .08, .048], C)], blend=.012)]
    return "Femur 46 cm: shaft, ball head on a neck, two knuckles at the knee end", [layer("Bone", "bone", bone)], {}


def tablet(n, cuts):
    C = "#d98e66"
    return grp(n, [box("plate", [0, .235, 0], [.34, .47, .08], C, round=.3), *cuts])
def press(n, x, y, w, h, ang=0, deep=.02):
    """Rounded hollow pressed into the front face."""
    return ball(n, P(x, y, .04+.012-deep/2), P(w, h, .024+deep), "#a4603f", mode="sub", rotate=[0, 0, ang], blend=.004)
def finger(n, a, b, r, deep=.018):
    z = .04+r-deep
    return rod(n, (a[0], a[1], z), (b[0], b[1], z), r, "#a4603f", round_=1, mode="sub", blend=.004)


@piece("footprint")
def footprint():
    sole = [press("heel", -.008, .10, .11, .12), press("ball", .004, .275, .16, .13), press("m1", .016, .155, .08, .12)]
    for q in sole: del q["mode"]; q["blend"] = .03
    heel = [grp("sole", sole, mode="sub", blend=.004)]
    toes = [press("t1", -.048, .385, .068, .078)] + [press(f"t{i+2}", x, y, d, d*1.15) for i, (x, y, d) in enumerate([(.012, .398, .044), (.052, .385, .038), (.086, .364, .034), (.114, .337, .031)])]
    return sign("Footprint pressed into an upright clay tablet 47 cm", [tablet("tablet", heel+toes)], "terracotta", depicts="footprint")


@piece("handprint")
def handprint():
    hand = [press("palm", .0, .15, .15, .15, deep=.022), press("thenar", -.035, .13, .075, .12, -20, .026), finger("thumb", (-.05, .14), (-.122, .235), .024),
            finger("index", (-.042, .205), (-.064, .375), .019), finger("middle", (.0, .21), (.002, .40), .02), finger("ring", (.038, .205), (.059, .378), .019),
            finger("little", (.064, .175), (.114, .312), .017)]
    for q in hand: del q["mode"]; q["blend"] = .012
    cuts = [grp("hand", hand, mode="sub", blend=.004)]
    return sign("Handprint pressed into an upright clay tablet 47 cm", [tablet("tablet", cuts)], "terracotta", depicts="hand")


@piece("fingerprint")
def fingerprint():
    C, R = "#e9d9b8", "#7a5a48"
    cy = .235
    plate = slab("plate", [ball("oval", [0, cy, 0], [.34, .47, 2.0], C)], C, t=.09, soft=.02)
    def ridge(n, pts, r=.0065): return spl(n, [[x, cy+y, .045, r] for x, y in pts], R)
    ridges = [ridge("core", [(-.004, -.04), (-.004, .012), (.012, .02), (.02, -.02)])]
    # nested loops round the core, then arches above and below
    for i, (w, top, foot) in enumerate([(.033, .050, -.055), (.056, .082, -.065), (.079, .114, -.070)]):
        ridges.append(ridge(f"loop{i}", [(-w*.9, foot), (-w, 0), (-w*.7, top*.8), (.004, top), (w*.75, top*.75), (w, 0), (w*1.05, foot*.8)]))
    ridges += [ridge("outer", [(-.125, -.065), (-.108, .07), (-.06, .14), (.008, .155), (.075, .13), (.118, .06), (.125, -.04)]),
               ridge("top", [(-.09, .155), (-.04, .19), (.03, .192), (.085, .16)]),
               ridge("left", [(-.140, .02), (-.135, .08), (-.11, .128)]), ridge("right", [(.142, .03), (.130, .09), (.105, .132)]),
               ridge("b1", [(-.118, -.11), (-.06, -.098), (.0, -.11), (.06, -.098), (.115, -.09)]),
               ridge("b2", [(-.092, -.15), (-.03, -.136), (.035, -.142), (.092, -.128)]),
               ridge("b3", [(-.05, -.185), (.0, -.176), (.055, -.180)])]
    return sign("Big fingerprint: raised ridges on an upright oval plate 47 cm", [plate, grp("ridges", ridges)], depicts="fingerprint")


@piece("question_mark")
def question_mark():
    C = "#3f7fd6"
    hook = stroke("hook", [px(x, y) for x, y in [(101, 108), (113, 68), (150, 52), (190, 62), (206, 96), (192, 128), (164, 148), (150, 168), (149, 204)]], .082, C)
    return sign("Question mark 46 cm: a thick hook over a dot", [slab("mark", [hook, cir("dot", 0, .052, .052, C)], C)])


@piece("exclamation_mark")
def exclamation_mark():
    C = "#f08a24"
    bar = poly("bar", [(-.035, .100), (.035, .100), (.058, .47), (-.058, .47)], -D/2, D/2, C)
    return sign("Exclamation mark 47 cm: a tapered bar over a dot", [slab("mark", [bar, cir("dot", 0, .052, .052, C)], C)])


@piece("check_mark")
def check_mark():
    C = "#3fa648"
    return sign("Green check mark 45 cm", [slab("mark", [stroke("tick", [(-.20, .23), (-.06, .045), (.21, .43)], .105, C, smooth=False)], C)])


@piece("x_mark")
def x_mark():
    C = "#e0362f"
    bars = [seg("a", (-.19, .02), (.19, .40), .105, C), seg("b", (-.19, .40), (.19, .02), .105, C)]
    return sign("Red x mark 45 cm", [slab("mark", bars, C)])


@piece("plus_sign")
def plus_sign():
    C = "#2fae9e"
    return sign("Plus sign 45 cm", [slab("mark", [bx("v", -.075, .075, 0, .46, -D/2, D/2, C), bx("h", -.23, .23, .155, .305, -D/2, D/2, C)], C)])


@piece("dollar_sign")
def dollar_sign():
    C = "#4c9a57"
    s = stroke("s", [px(x, y) for x, y in [(202, 103), (184, 76), (150, 70), (114, 80), (103, 107), (118, 132), (152, 145), (188, 162), (200, 192), (184, 216), (148, 224), (115, 215), (100, 193)]], .062, C)
    return sign("Dollar sign 48 cm: a thick S crossed by an upright bar", [slab("mark", [s, seg("bar", (0, 0), (0, .48), .046, C)], C)])


@piece("music_note")
def music_note():
    C = "#8656c9"
    def head(n, x, y): return S("cylinder", n, [x, y, 0], [.15, D, .11], C, rotate=[90, 0, 25])
    heads = [head("h1", -.12, .058), head("h2", .095, .125)]
    stems = [bx("s1", -.081, -.047, .065, .40, -D/2, D/2, C), bx("s2", .134, .168, .13, .46, -D/2, D/2, C)]
    beam = poly("beam", [(-.081, .335), (.168, .395), (.168, .47), (-.081, .41)], -D/2, D/2, C)
    return sign("Two joined music notes 47 cm", [slab("mark", heads+stems+[beam], C)])


@piece("peace_symbol")
def peace_symbol():
    C, R, w = "#35a9dc", .23, .052
    ring_ = grp("ring", [cir("o", 0, R, R, C), cir("i", 0, R, R-w, C, mode="sub")])
    a = (R-w/2)*math.sin(math.radians(45))
    bars = [seg("v", (0, .01), (0, 2*R-.01), w, C), seg("l", (0, R), (-a, R-a), w, C), seg("r", (0, R), (a, R-a), w, C)]
    return sign("Peace symbol 46 cm: ring with a bar and two spokes", [slab("mark", [ring_, *bars], C)])


@piece("yin_yang")
def yin_yang():
    K, W, R = "#232326", "#f4f1e8", .23
    r = R-.01
    dark = slab("dark", [cir("o", 0, R, R, K)], K, t=.09)
    light = grp("light", [cir("disc", 0, R, r, W), bx("half", -.3, 0, 0, .5, -D, D, W, mode="intersect"),
                          cir("belly", 0, R+r/2, r/2, W), cir("bite", 0, R-r/2, r/2, K, mode="sub"),
                          box("plate", [0, 1, 0], [2, 2, .096], W, mode="intersect", blend=.002)])
    dots = [cyl("dot_dark", [0, R+r/2, 0], .033, .102, K, axis="z", round=.1), cyl("dot_light", [0, R-r/2, 0], .033, .102, W, axis="z", round=.1)]
    return sign("Yin yang disc 46 cm, both faces", [dark, light, *dots])


def heart_outline(c):
    """Two convex halves that overlap in the middle: lobe arc, straight side down to the tip."""
    cy, lx, r = .32, .108, .128
    d = math.hypot(lx, cy); a = math.atan2(cy, lx) - math.asin(r/d); l = math.sqrt(d*d-r*r)
    tx, ty = l*math.cos(a), l*math.sin(a)
    a0 = math.atan2(ty-cy, tx-lx); a1 = math.acos(-lx/r)
    arc = [(lx+r*math.cos(a0+(a1-a0)*i/14), cy+r*math.sin(a0+(a1-a0)*i/14)) for i in range(15)]
    half = [(0, -.004), *arc, (-.09, cy-.02)]
    return [poly("right", half, -D/2, D/2, c), poly("left", [(-x, y) for x, y in half[::-1]], -D/2, D/2, c),
            poly("low", [(0, -.004), (tx*.97, ty*.97), (-tx*.97, ty*.97)], -D/2, D/2, c), cir("lobe_r", lx, cy, r, c), cir("lobe_l", -lx, cy, r, c)]
def puffy(n, outline, c):
    return grp(n, [grp("outline", outline), ball("puff", [0, .25, 0], [.62, .74, .14], c, mode="intersect", blend=.04)])


@piece("heart_red_solid")
def heart():
    C = "#d7282f"
    return sign("Red puffy heart 45 cm", [puffy("heart", heart_outline(C), C)], aka=["love"])


@piece("broken_heart")
def broken_heart():
    C, K = "#d7282f", "#8f1a22"
    zig = [(.012, .47), (-.028, .33), (.030, .25), (-.024, .165), (.012, .095), (0, .05)]
    crack = grp("crack", [seg(f"c{i}", a, b, w, K) for i, (a, b, w) in enumerate(zip(zig, zig[1:], (.03, .028, .024, .018, .01)))] + [cir(f"k{i}", x, y, w/2, K) for i, ((x, y), w) in enumerate(zip(zig[1:-1], (.028, .024, .018, .012)))], mode="sub")
    h = puffy("heart", heart_outline(C), C)
    return sign("Red heart 45 cm split by a zigzag crack, held together at the tip", [grp("broken", [h, crack])])


def face(colour, about, features):
    """Thick domed coin 45 cm with a face sunk into both sides' front."""
    R, cy = .23, .23
    disc = cyl("disc", [0, cy, 0], R, .128, colour, axis="z", round=.8)
    return sign(about, [grp("face", [disc, *features])], depicts="face")
B = "#6b3a1c"
def eyes(y=.285): return ball("eye", [.072, y, .062], [.05, .078, .032], B, mode="sub", mirror="x")
def line(n, pts, r=.014): return spl(n, [[x, y, .06, r] for x, y in pts], B, mode="sub")


@piece("smiley_face")
def smiley():
    return face("#ffce2e", "Yellow smiley face 46 cm", [eyes(), line("mouth", [(-.125, .17), (-.07, .105), (0, .085), (.07, .105), (.125, .17)], .017)])


run(__file__)
