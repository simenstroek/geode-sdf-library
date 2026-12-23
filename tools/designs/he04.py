"""HE04 heroes, First Nations: eagle totem pole, eagle, raven and wolf masks. Generic forms, not copies of one real work.
Usage: python tools/designs/he04.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Shared by later batches (import them): `paint`, `stroke`, `ovoid`, `eye`, `brow`, `lips`, `inflate`.
Coloured fields are inlaid relief: an outline (tubes and prisms) clipped by a copy of the carved body that is a little larger."""
import copy, json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, almond, L
from he01 import Field, view, drape, frame, spl, R

BLACK, RED, GREEN, CREAM, YELLOW = "#262626", "#a5342a", "#4f9a84", "#d9b36a", "#c98f2e"


# ---------------------------------------------------------------- shared formline helpers
def inflate(shapes, d, c):
    """The same body, d larger all round, in colour c."""
    out = []
    for x in shapes:
        y = copy.deepcopy(x); e = -d if y.get("mode") == "sub" else d
        y["color"] = c
        if "children" in y: y["children"] = inflate(y["children"], e, c); y.pop("color")
        elif "points" in y: y["points"] = [[*p[:3], round(max(.01, p[3]+e), 4)] for p in y["points"]]
        else: y["size"] = [round(max(.001, s+2*e), 4) for s in y["size"]]
        out.append(y)
    return out
def paint(n, skin, outline, c, rise, edge=0, **k):
    """Inlaid relief: `outline` (shapes that pass through the surface) standing `rise` proud of `skin` (the body's shapes there)."""
    return grp(n, [grp("outline", [{**x, **({} if "children" in x else {"color": c})} for x in outline]), grp("skin", inflate(skin, rise, c), mode="intersect", blend=edge)], **k)
def stroke(F, n, v, pts, c=BLACK, mirror="x", **k):
    """Formline: a swelling tube laid on the surface, points (a, b, radius) in view v. Use inside `paint`."""
    out = [[*F.hit(*v(a, b))[0], r] for a, b, r in pts]
    return spl(n, out, c, 0, **({"mirror": mirror} if mirror else {}), **k)
def ovoid(n, at, w, h, c, depth=.1, ang=(0, 0, 0), grow=0, **k):
    """Northwest Coast ovoid as a prism along local z: a box with round corners, its top bowed up, its bottom nearly flat."""
    w, h = w+2*grow, h+2*grow; r = w*w/(8*h*.30)+h*.15
    return grp(n, [box("body", [0, 0, 0], [w, depth, h], c, bevel=.8, rotate=[90, 0, 0]), cyl("bow", [0, h/2-r, 0], r, depth*2, c, axis="z", mode="intersect", blend=h*.12)], at=R(at), rotate=list(ang), **k)
def eye(p, nn, a, b, tilt, wood, bulge=.45, up=(0, 1, 0), step=None, iris=.80, cream=CREAM, look=0, sink=0, mirror="x", lid=True):
    """Carved eye on the surface point p with normal nn: a ball under terraced lids. a, b: half length and half height of the lid opening."""
    s = step or b*.075; D = b*2*bulge; g = 2*a*1.55, 2*b*1.75
    ell = lambda n, d, c, **k: ball(n, [0, 0, 0], [g[0]+2*d, g[1]+2*d, 2*D+2*d], c, **k)
    def tier(n, grow, d, c): return grp(n, [almond("lid", [0, 0, 0], b, a, 6*D, c, grow=grow, rotate=[0, 0, 90]), ell("ball", d, c, mode="intersect")])
    q = b*iris; z = D*.98
    kids = ([tier("lid", b*.42, 0, wood)] if lid else []) + [tier("line", b*.20, s, BLACK), tier("white", 0, 1.9*s, cream),
            ball("iris", [look, 0, z*.86], [2*q*1.0, 2*q, 2*(z*.14+3.6*s)], BLACK)]
    return grp("eye", [grp("tilt", kids, rotate=[0, 0, tilt])], at=R(np.array(p)-np.array(nn)*(D*.72+sink)), rotate=frame(np.array(nn), up), mirror=mirror)
def brow(F, v, pts, inner=None, c=BLACK, depth=2):
    """Brow outline: a swelling stroke, its inner end cut square at x = inner. Wrap in `paint`."""
    s = stroke(F, "brow", v, pts, c)
    return s if inner is None else grp("brow", [s, box("square_end", [inner+5, 0, 0], [10, 20, 20], c, mode="intersect", rotate=[0, 0, 0])], mirror="x")
def lips(F, v, pts, r, rise, c=RED, blend=0, **k):
    """A lip with volume: a tube round the mouth, pts from the middle above to the middle below."""
    return drape(F, "lips", v, pts, r, c, rise=rise, taper=False, blend=blend, **k)


def pricked_ear(at, ang, f, wood, thick=.056):
    """Upright ear, f times .17 high: a leaf slab with a black bowl, a red one deeper in it and a tongue. Mirrored in x."""
    def leaf(n, d, c, z0, depth, **k):
        pts = [(0, -.05, 0, .062-d), (0, .02, 0, .054-d), (.004, .075, 0, .036-d*.85), (.008, .108, 0, .020-d*.45)]
        return grp(n, [spl("leaf", np.array(pts)*f, c), box("slab", [0, 0, (z0+depth/2)*f], [f, f, depth*f], c, mode="intersect")], **k)
    return grp("ear", [leaf("shell", 0, wood, .026-thick, thick), leaf("black_bowl", .008, BLACK, .017, .05, mode="sub"), leaf("red_bowl", .025, RED, .008, .05, mode="sub"),
                       spl("tongue", np.array([(0, -.05, .010, .022), (0, -.005, .010, .016), (.002, .028, .008, .010)])*f, wood)], at=at, rotate=ang, mirror="x")


# ---------------------------------------------------------------- eagle mask
W1, W1D = "#b98446", "#6d4622"
def mask_eagle():
    W, D = W1, W1D
    crown = cyl("crown", [0, -.14, 0], .60, 1, W, axis="z", mode="intersect", blend=.02)
    fr = view([0, 0, 0]); sd = view([0, 0, 0], 48)
    shell = [ball("face", [0, .28, 0], [.375, .56, .33], W), ball("jaw", [0, .15, .015], [.30, .30, .28], W, blend=.06),
             ball("mouth_mound", [0, .112, .105], [.28, .15, .115], W, blend=.04)]
    skin = shell+[spl("brow_ridge", [(0, .350, .148, .030), (.07, .358, .140, .032), (.130, .345, .108, .030), (.165, .312, .065, .022)], W, .03, mirror="x"),
                  ball("socket", [.108, .268, .200], [.200, .135, .170], W, mode="sub", blend=.016, mirror="x"),
                  ball("cheek", [.100, .184, .098], [.14, .075, .085], W, blend=.03, mirror="x")]
    F = Field(skin)
    # painted fields
    green = paint("eye_field", skin, [stroke(F, "field_in", fr, [(.030, .284, .024), (.075, .286, .032), (.120, .284, .035), (.156, .270, .034)]),
                                      stroke(F, "field_low", fr, [(.058, .254, .022), (.09, .238, .031), (.130, .232, .033), (.156, .244, .032)])], GREEN, .0022)
    black = paint("black_forms", skin, [
        brow(F, fr, [(-.01, .338, .020), (.03, .347, .0225), (.080, .363, .025), (.130, .353, .022), (.168, .312, .013)], .014),
        stroke(F, "u_form", fr, [(.016, .388, .005), (.029, .414, .013), (.054, .434, .019), (.086, .432, .018), (.108, .404, .009)]),
        stroke(F, "u_form2", sd, [(.020, .386, .006), (.036, .416, .015), (.068, .424, .019), (.102, .398, .016), (.124, .335, .006)]),
        stroke(F, "cheek_line", sd, [(.030, .186, .006), (.070, .200, .011), (.112, .190, .0135), (.120, .140, .012), (.098, .085, .009), (.066, .050, .005)]),
        grp("chin_patch", [spl("patch", [(0, .035, .14, .046), (0, .0, .1, .06)], BLACK), cyl("arc", [0, .112, 0], .072, 1, BLACK, axis="z", mode="sub")])], BLACK, .0035)
    red = paint("red_forms", skin, [
        stroke(F, "u_red", fr, [(.036, .392, .005), (.062, .406, .0125), (.092, .394, .005)]),
        stroke(F, "u_red2", sd, [(.050, .392, .006), (.070, .402, .011), (.092, .380, .008), (.104, .345, .005)]),
        stroke(F, "cheek_red", sd, [(.054, .172, .005), (.086, .172, .0125), (.093, .138, .0125), (.074, .092, .006)])], RED, .0045)
    p, nn = F.hit(*fr(.103, .266)); nn = nn*.35+np.array([.22, .02, .95])*.65; nn /= np.linalg.norm(nn)
    e = eye(p, nn, .050, .031, -4, W, iris=.95, sink=-.008, lid=False)
    # beak: hooked, with a crest line; swollen cere with nostrils
    x = -.007
    beak = [spl("beak", [(x, .318, .150, .028), (x, .272, .184, .044), (x, .212, .210, .053), (x, .150, .222, .044), (x, .095, .214, .029), (x, .050, .190, .013)], YELLOW, 0, mirror="x"),
            ball("cere", [.044, .194, .172], [.066, .092, .10], YELLOW, blend=.014, mirror="x"),
            drape(F, "cere_line", fr, [(.044, .250), (.058, .243), (.078, .222), (.086, .188), (.070, .150)], .010, D, sink=.005, blend=.002),
            ball("nostril", [.060, .182, .216], [.026, .036, .05], "#3a2410", mode="sub", blend=.005, mirror="x", rotate=[0, 0, -30])]
    lp = lips(F, fr, [(0, .136), (.045, .148), (.090, .150), (.122, .138), (.130, .114), (.112, .090), (.06, .076), (0, .058)], .021, .013)
    mouth = grp("mouth", [box("slot", [0, .114, .15], [.218, .034, .30], "#17110d", round=.9)], mode="sub", blend=.004)
    lines = [drape(F, "smile", fr, [(.072, .180), (.11, .186), (.146, .166), (.158, .125), (.138, .078)], .0100, D, sink=.0045)]
    hollow = [ball("hollow", [0, .24, -.03], [.315, .40, .28], D, mode="sub"), box("rim_plane", [0, .3, -.535], [2, 2, 1], D, mode="sub")]
    shapes = [grp("mask", skin+[*lines, lp, mouth, green, black, red, e, crown]+hollow), grp("beak", beak)]
    return ("Mass: an upright egg with jaw and lip mound blended, top cut by one big arc. Cut: eye sockets, mouth slot, nostrils, cheek line, hollow back. Added: hooked beak whose crest is two mirrored half tubes, terraced lids and iris, lip ring. "
            "Painted fields: swelling formline strokes clipped by a slightly larger copy of the face, so they stand proud as inlaid relief. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "eagle", "aka": ["eagle mask", "bird mask", "carved mask", "dance mask", "northwest coast mask"], "mount": "wall",
             "layers": {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}},
            [L("Wood", shapes, .55)])


# ---------------------------------------------------------------- raven mask
W2, W2D, BEAK = "#8a5630", "#3f2716", "#2b2b2c"
def circle3(p, q, r):
    """Circle through three points of a plane: centre and radius."""
    A = 2*np.array([[q[0]-p[0], q[1]-p[1]], [r[0]-p[0], r[1]-p[1]]]); b = np.array([q[0]**2+q[1]**2-p[0]**2-p[1]**2, r[0]**2+r[1]**2-p[0]**2-p[1]**2])
    c = np.linalg.solve(A, b); return c[0], c[1], math.hypot(p[0]-c[0], p[1]-c[1])
def mask_raven():
    """Beak along +z, 0.72 long. Points of the side views are (-z, y)."""
    W, D, K = W2, W2D, BEAK
    sd = view([0, 0, 0], 90); q = view([0, 0, 0], 60); fr = view([0, 0, 0])
    skin = [ball("cranium", [0, .325, -.04], [.29, .33, .46], W), ball("cheeks", [0, .235, -.05], [.25, .27, .42], W, blend=.06),
            spl("brow_ridge", [(.0, .405, .150, .034), (.055, .412, .140, .036), (.110, .398, .060, .036), (.128, .365, -.03, .026)], W, .03, mirror="x"),
            ball("socket", [.158, .300, .105], [.150, .160, .24], W, mode="sub", blend=.02, mirror="x")]
    F = Field(skin)
    x = -.030
    upper = [spl("upper_beak", [(x, .283, .03, .119), (x, .287, .15, .120), (x, .272, .28, .106), (x, .232, .385, .080), (x, .165, .465, .056), (x, .098, .500, .034)], K, 0, mirror="x")]
    zc, yc, rr = circle3((.05, .196), (.27, .200), (.475, .098))
    roof = cyl("mouth_roof", [0, yc, zc], rr, 1, RED, axis="x", mode="sub")
    B = Field(upper)
    edge = lambda z, up: (-z, yc+math.sqrt((rr+up)**2-(z-zc)**2))
    whole = Field(skin+upper)
    lip = drape(whole, "lip_upper", sd, [edge(z, .013) for z in (.466, .43, .385, .33, .27, .21, .15, .10, .06)]+[(-.020, .213), (.008, .202), (.018, .182), (.010, .164), (-.006, .152)],
                [.011, .013, .015, .016, .017, .017, .017, .017, .017, .017, .017, .016, .015, .013], RED, rise=.010, taper=False)
    slot = grp("mouth_slot", [cyl("end", [0, .178, .020], .018, 1, "#1a100c", axis="x"), box("gap", [0, .178, .22], [1, .036, .40], "#1a100c"), box("jaw_room", [0, .06, .25], [1, .25, .40], "#1a100c")], mode="sub")
    nos = [drape(B, "nostril_rim", sd, [(-.262, .262), (-.250, .286), (-.222, .296), (-.196, .284), (-.188, .262), (-.225, .256), (-.262, .262)], .009, RED, rise=.006, taper=False),
           grp("nostril", [spl("hole", [(.09, .268, .248, .008), (.09, .278, .224, .012), (.09, .268, .202, .008)], "#140d0a")], mode="sub", mirror="x")]
    nos[1]["children"][0]["points"] = [[*(B.hit(*sd(-z, y))[0]), r] for z, y, r in ((.246, .268, .010), (.224, .276, .013), (.202, .268, .010))]
    green = paint("eye_field", skin, [stroke(F, "field_top", q, [(-.100, .312, .034), (-.045, .324, .036), (.010, .322, .040), (.058, .304, .040)]),
                                      stroke(F, "field_low", q, [(-.100, .290, .034), (-.070, .272, .032), (-.020, .258, .034), (.030, .258, .036), (.062, .276, .036)])], GREEN, .0028)
    black = paint("black_forms", skin, [
        brow(F, q, [(-.150, .388, .022), (-.100, .400, .025), (-.040, .408, .028), (.030, .392, .028), (.085, .345, .020), (.105, .300, .010)]),
        stroke(F, "cheek_band", sd, [(.112, .345, .008), (.120, .290, .020), (.098, .225, .034), (.064, .170, .032), (.030, .125, .020)]),
        stroke(F, "crown_u", sd, [(-.075, .440, .005), (-.020, .462, .012), (.050, .456, .017), (.110, .420, .018), (.150, .360, .015), (.165, .290, .008)])], K, .0045)
    red = paint("red_forms", skin, [stroke(F, "crown_red", sd, [(.030, .428, .006), (.070, .412, .011), (.106, .372, .011), (.128, .320, .006)]),
                                    stroke(F, "cheek_red", sd, [(.138, .250, .005), (.138, .205, .009), (.112, .160, .010), (.080, .125, .006)])], RED, .0045)
    p, nn = F.hit(*q(.018, .301)); nn = nn*.3+np.array([.86, .02, .50])*.7; nn /= np.linalg.norm(nn)
    e = eye(p, nn, .056, .036, -4, W, iris=.92, sink=-.012, lid=False)
    hollow = [ball("hollow", [0, .29, -.12], [.200, .31, .38], D, mode="sub"), box("rim_plane", [0, .3, -.65], [2, 2, 1], D, mode="sub")]
    # lower jaw, its own piece on a hinge pin through the cheeks: built closed, tilted open
    J = [spl("jaw", [(-.012, -.030, .06, .080), (-.012, -.026, .14, .080), (-.012, -.018, .25, .064), (-.012, -.002, .335, .038), (-.012, .008, .385, .018)], K, 0, mirror="x"),
         ball("jaw_root", [0, -.012, .030], [.205, .17, .24], K, blend=.06)]
    JF = Field(J); top = [box("flat", [0, .5, .2], [1, 1, 2], RED, mode="sub")]
    jaw = grp("jaw", J+[drape(JF, "lip_lower", sd, [(-z, -.014) for z in (.0, .06, .13, .20, .27, .33, .375)], [.016, .016, .016, .015, .014, .012, .009], RED, rise=.007, taper=False), *top,
                        spl("trough", [(0, .012, -.02, .055), (0, .012, .06, .055), (0, .012, .16, .044), (0, .012, .27, .026), (0, .010, .33, .012)], "#7c251d", mode="sub")],
              at=[0, .140, .045], rotate=[15, 0, 0])
    pin = cyl("hinge_pin", [0, .118, .030], .013, .218, W2D, axis="x", round=.2)
    shapes = [grp("mask", [grp("head", skin+[slot]), grp("beak", upper+[roof, ball("eye_room", [.158, .296, .060], [.19, .165, .25], K, mode="sub", mirror="x"), *nos]), lip, box("corner_clean", [0, .178, .043], [.27, .034, .072], "#1a100c", mode="sub", round=.3), green, black, red, e]+hollow)]
    return ("Mass: cranium and cheeks blended, one long hooked beak of two mirrored half tubes (crest line). Cut: the mouth roof as one big cylinder, mouth corner, nostrils, eye sockets, hollow back; the jaw is cut flat and troughed. "
            "Added: lip ridges draped along the beak edge, terraced eyes; painted fields are formline strokes clipped by a slightly larger copy of the head. The lower jaw is its own piece on a hinge. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "raven", "aka": ["raven mask", "bird mask", "crow mask", "dance mask", "beaked mask"], "mount": "wall",
             "layers": {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}, "Wood_jaw": {"material": "cedar", "finish": ["carved", "painted"]}},
             "parts": {"jaw": {"layers": ["Wood_jaw"], "joint": "hinge", "pivot": [0, .118, .030], "axis": [1, 0, 0]}}},
            [L("Wood", shapes, .5), L("Wood_jaw", [jaw, pin], .5)])


# ---------------------------------------------------------------- wolf mask
W3, W3D, TOOTH = "#ad8f68", "#5f4a33", "#e6d8b0"
def mask_wolf():
    W, D = W3, W3D
    fr = view([0, 0, 0]); sd = view([0, 0, 0], 52)
    skin = [ball("face", [0, .225, 0], [.365, .45, .31], W), ball("jaw", [0, .095, .07], [.28, .19, .27], W, blend=.05), ball("chin", [0, .058, .150], [.200, .115, .165], W, blend=.05),
            spl("brow_ridge", [(0, .318, .130, .030), (.06, .334, .135, .034), (.125, .325, .105, .032), (.165, .285, .060, .022)], W, .03, mirror="x"),
            ball("socket", [.112, .252, .195], [.180, .130, .165], W, mode="sub", blend=.016, mirror="x"),
            spl("bridge", [(0, .315, .125, .034), (0, .265, .165, .036), (0, .215, .215, .046), (0, .175, .240, .050)], W, .03),
            ball("muzzle", [.050, .135, .155], [.150, .125, .180], W, blend=.035, mirror="x"),
            ball("cheek", [.118, .180, .090], [.10, .085, .10], W, blend=.035, mirror="x")]
    F = Field(skin)
    green = paint("eye_field", skin, [stroke(F, "field_top", fr, [(.046, .272, .020), (.085, .274, .030), (.125, .272, .034), (.156, .256, .030)]),
                                      stroke(F, "field_low", fr, [(.062, .246, .022), (.095, .230, .030), (.132, .226, .030), (.156, .236, .028)])], GREEN, .0022)
    black = paint("black_forms", skin, [
        brow(F, fr, [(-.01, .300, .019), (.03, .311, .021), (.080, .334, .024), (.128, .328, .021), (.168, .288, .012)], .013),
        stroke(F, "crest", fr, [(.004, .352, .006), (.022, .366, .0115), (.040, .388, .0135), (.043, .412, .008)]),
        stroke(F, "cheek_line", sd, [(.050, .196, .006), (.078, .206, .012), (.112, .190, .016), (.118, .135, .014), (.096, .080, .010), (.066, .045, .006)])], BLACK, .0035)
    red = paint("red_forms", skin, [stroke(F, "crest_red", fr, [(.003, .381, .005), (.012, .392, .0075), (.021, .407, .0075), (.022, .420, .005)]),
                                    stroke(F, "cheek_red", sd, [(.064, .174, .005), (.088, .168, .012), (.092, .130, .012), (.076, .088, .006)])], RED, .0045)
    p, nn = F.hit(*fr(.112, .252)); nn = nn*.35+np.array([.24, .02, .95])*.65; nn /= np.linalg.norm(nn)
    e = eye(p, nn, .047, .030, 6, W, iris=.95, sink=-.006, lid=False)
    z = lambda x, y: float(F.hit(*fr(x, y))[0][2])
    # snarling mouth: a cavity that follows the muzzle, lips round it, teeth on its rims
    cav = [(0, .083, .036), (.045, .086, .037), (.085, .108, .027), (.116, .140, .012)]
    mouth = spl("mouth", [(x, y, z(x, y)-.004, r) for x, y, r in cav], "#3a1210", 0, mode="sub", mirror="x")
    lp = lips(F, fr, [(0, .126), (.030, .121), (.062, .134), (.096, .158), (.126, .164), (.137, .144), (.120, .105), (.086, .066), (.045, .042), (0, .036)],
              [.013, .013, .0135, .014, .014, .014, .015, .016, .016, .016], .012)
    def tooth(n, x, y0, y1, r0, r1, out=0): 
        zz = z(x, .085)-.014+out; ym = (y0+y1)/2
        return spl(n, [(x, y0, zz, r0), (x, ym, zz+.004, r0*.95), (x, y1, zz+.002, r1)], TOOTH, 0, mirror="x")
    teeth = [tooth("fang_up", .050, .128, .068, .0150, .010, .008), tooth("fang_low", .074, .062, .108, .0135, .010, .004)]
    teeth += [box("incisor_up", [.0145, .104, z(.0145, .09)-.012], [.026, .030, .022], TOOTH, round=.4, mirror="x"),
              box("incisor_low", [.0145, .056, z(.0145, .07)-.012], [.026, .026, .022], TOOTH, round=.4, mirror="x"),
              box("incisor_low2", [.043, .057, z(.043, .07)-.013], [.025, .026, .022], TOOTH, round=.4, mirror="x", rotate=[0, 14, 0]),
              ball("molar_up", [.088, .134, z(.088, .125)-.012], [.024, .040, .026], TOOTH, mirror="x"), ball("molar_up2", [.107, .147, z(.107, .14)-.012], [.020, .028, .024], TOOTH, mirror="x")]
    zn = z(0, .175)
    nose = grp("nose", [ball("pad", [0, .182, zn-.004], [.104, .070, .070], BLACK), ball("wing", [.034, .170, zn-.004], [.052, .056, .062], BLACK, blend=.012, mirror="x"),
                        spl("septum", [(0, .165, zn+.012, .012), (0, .146, z(0, .146)+.001, .011), (0, .132, z(0, .132)+.001, .010)], BLACK, .006),
                        ball("nostril_red", [.030, .170, zn+.028], [.034, .032, .030], RED, mode="sub", mirror="x", blend=.003), ball("nostril", [.031, .170, zn+.018], [.022, .021, .036], "#140d0a", mode="sub", mirror="x")])
    lines = [drape(F, "snarl1", fr, [(.052, .215), (.074, .206), (.088, .186), (.094, .166)], .0095, D, sink=.0055), drape(F, "snarl2", fr, [(.090, .204), (.112, .200), (.130, .186), (.142, .164)], .0095, D, sink=.005)]
    ear = pricked_ear([.122, .395, .030], [-4, 14, -15], 1, W)
    hollow = [ball("hollow", [0, .22, -.04], [.305, .37, .27], D, mode="sub"), box("rim_plane", [0, .3, -.535], [2, 2, 1], D, mode="sub")]
    shapes = [grp("mask", skin+[*lines, mouth, lp, green, black, red, e]+hollow), nose, *teeth, ear]
    return ("Mass: egg-shaped face with jaw, muzzle, bridge and brow ridge blended. Cut: eye sockets, a mouth cavity that follows the muzzle, nostrils, snarl lines, ear bowls in two steps, hollow back. "
            "Added: lip ring, fangs and incisors set in the jaws, black nose, terraced eyes, upright ears. Painted fields: formline strokes clipped by a slightly larger copy of the face. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "wolf", "aka": ["wolf mask", "animal mask", "carved mask", "dance mask", "dog mask"], "mount": "wall",
             "layers": {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}},
            [L("Wood", shapes, .6)])


# ---------------------------------------------------------------- eagle totem pole
W4, W4D, BILL = "#91593a", "#4a2a1a", "#b9692f"
def totem_eagle():
    """4 m high, one cedar log: eagle with folded wings, feather rows on the chest, big feet on a log base."""
    W, D = W4, W4D
    fr = view([0, 0, 0]); q = view([0, 0, 0], 48); sd = view([0, 0, 0], 84)
    head = [cyl("head_log", [0, 3.06, 0], .70, 1.24, W, round=.35), ball("cheek", [.36, 2.80, .40], [.52, .36, .50], W, blend=.12, mirror="x"),
            spl("brow_ridge", [(0, 3.46, .62, .13), (.27, 3.50, .58, .14), (.52, 3.42, .42, .13), (.66, 3.24, .16, .09)], W, .10, mirror="x"),
            ball("socket", [.42, 3.17, .72], [.74, .50, .62], W, mode="sub", blend=.06, mirror="x")]
    trunk = [cyl("trunk", [0, 1.32, 0], .62, 2.5, W), ball("breast", [0, 1.75, .20], [1.06, 1.5, 1.04], W, blend=.12)]
    H, T = Field(head), Field(trunk)
    HS = [(-.10, 3.40, .025), (.02, 3.47, .060), (.24, 3.46, .085), (.40, 3.28, .085), (.41, 3.00, .070), (.28, 2.76, .055), (.08, 2.68, .025)]
    green = paint("eye_field", head, [stroke(H, "field_top", fr, [(.13, 3.22, .09), (.30, 3.24, .13), (.48, 3.23, .14), (.60, 3.16, .10)]),
                                      stroke(H, "field_low", fr, [(.22, 3.08, .09), (.36, 3.02, .12), (.50, 3.02, .12), (.60, 3.07, .10)])], GREEN, .012)
    brows = paint("brows", head, [brow(H, fr, [(-.04, 3.42, .085), (.12, 3.47, .095), (.32, 3.53, .10), (.50, 3.47, .09), (.64, 3.28, .05)], .05), stroke(H, "temple", sd, HS)], BLACK, .022)
    temple_red = paint("temple_red", head, [stroke(H, "temple_red", sd, [(.10, 3.30, .025), (.21, 3.30, .058), (.27, 3.14, .062), (.22, 2.93, .045), (.12, 2.86, .020)])], RED, .030)
    p, nn = H.hit(*fr(.40, 3.14)); nn = nn*.3+np.array([.34, .02, .92])*.7; nn /= np.linalg.norm(nn)
    e = eye(p, nn, .200, .130, -5, W, iris=.95, sink=-.03, lid=False)
    x = -.035
    bill = grp("bill", [spl("beak", [(x, 3.30, .58, .13), (x, 3.16, .74, .20), (x, 2.94, .90, .235), (x, 2.68, .96, .185), (x, 2.46, .91, .11), (x, 2.33, .83, .052)], BILL, 0, mirror="x"),
                        ball("cere", [.17, 2.90, .70], [.26, .34, .40], BILL, blend=.05, mirror="x"), ball("nostril", [.225, 2.88, .87], [.10, .13, .18], "#38190c", mode="sub", blend=.02, mirror="x", rotate=[0, 0, -30])])
    lp = lips(H, fr, [(0, 2.73), (.18, 2.78), (.36, 2.79), (.52, 2.74), (.565, 2.655), (.50, 2.575), (.34, 2.54), (.17, 2.52), (0, 2.49)], .065, .045)
    mouth = grp("mouth", [box("slot", [0, 2.665, .70], [.98, .10, .90], "#17110d", round=.9)], mode="sub", blend=.01)
    neck = cyl("neck_line", [0, 2.44, 0], .9, .05, D, mode="seam", blend=.03)
    # breast feathers: three staggered rows of U-forms, black with a red heart
    def u(i, cx, y, w=.140, h=.23):
        if cx == 0: return stroke(T, f"u{i}", fr, [(0, y-h, .052), (w*.75, y-h*.68, .046), (w, y+.02, .022)])
        return stroke(T, f"u{i}", fr, [(cx-w, y+.02, .022), (cx-w*.75, y-h*.68, .046), (cx, y-h, .052), (cx+w*.75, y-h*.68, .046), (cx+w, y+.02, .022)])
    us = [(.165, 2.16), (0, 1.80), (.32, 1.80), (.165, 1.43)]
    chest_black = paint("breast_feathers", trunk, [u(i, a, b) for i, (a, b) in enumerate(us)], BLACK, .020)
    chest_red = paint("breast_hearts", trunk, [stroke(T, f"heart{i}", fr, [(a, b+.03, .022), (a, b-.09, .052)]) for i, (a, b) in enumerate(us)], RED, .020)
    # wings: a thick skin over the trunk, folded round the sides, its feather tips free above the feet
    slim = [trunk[0]]
    wing = grp("wing", [spl("outline", [(.62, 1.93, -.08, .50), (.62, 1.45, -.06, .52), (.62, .98, -.10, .44), (.62, .62, -.18, .26)], W), {**grp("skin", inflate(slim, .13, W)), "mode": "intersect", "blend": .05}], mirror="x")
    shell = inflate(slim, .13, W); V = Field(shell)
    wb = paint("wing_black", shell, [
        stroke(V, "shoulder", sd, [(-.17, 2.03, .055), (-.10, 2.20, .070), (.10, 2.24, .075), (.27, 2.12, .070), (.28, 1.92, .055), (.10, 1.83, .045), (-.10, 1.86, .045), (-.17, 2.03, .055)]),
        stroke(V, "lead_edge", sd, [(-.34, 2.02, .025), (-.37, 1.70, .055), (-.35, 1.30, .070), (-.25, .98, .055), (-.17, .80, .025)]),
        *[stroke(V, f"feather{i}", sd, [(a, 1.64, .040), (a+.01, 1.38, .090), (a+.02, b+.22, .085), (a+.03, b, .040)]) for i, (a, b) in enumerate([(-.12, .86), (.12, .68), (.34, .84)])]], BLACK, .022)
    wr = paint("wing_red", shell, [stroke(V, "shoulder_heart", sd, [(-.02, 2.03, .060), (.12, 2.04, .078)]),
                                   *[stroke(V, f"quill{i}", sd, [(a+.005, 1.50, .020), (a+.015, 1.32, .042), (a+.02, b+.26, .036), (a+.027, b+.12, .016)]) for i, (a, b) in enumerate([(-.12, .86), (.12, .68), (.34, .84)])]], RED, .034)
    # legs and feet: feathered thighs, three toes with black talons
    legs = [spl("thigh", [(.29, 1.06, .42, .15), (.30, .82, .50, .180), (.31, .52, .50, .155)], W, 0, mirror="x"), ball("foot", [.32, .36, .54], [.40, .27, .42], W, blend=.05, mirror="x")]
    for i, (dx, dz) in enumerate([(-.125, -.02), (0, .03), (.125, -.02)]):
        legs += [spl(f"toe{i}", [(.32+dx*.7, .43, .57, .060), (.32+dx, .40, .71+dz, .068), (.32+dx*1.05, .29, .79+dz, .055)], W, .015, mirror="x"),
                 spl(f"talon{i}", [(.32+dx*1.05, .30, .81+dz, .048), (.32+dx*1.08, .22, .865+dz, .034), (.32+dx*1.08, .165, .865+dz, .014)], BLACK, 0, mirror="x")]
    tail = grp("tail", [box("fan", [0, .62, .52], [.24, .86, .30], W, round=.15), box("tail_lines", [0, .62, .67], [.026, .9, .05], D, mode="sub", repeat=lin(2, 1, 1, .08, 0, 0)),
                        box("tail_tips", [0, .34, .532], [.25, .26, .30], BLACK, round=.15), box("tip_lines", [0, .34, .68], [.026, .3, .05], D, mode="sub", repeat=lin(2, 1, 1, .08, 0, 0))])
    base = grp("base", [cyl("log_base", [0, .11, .10], .80, .22, W, round=.12)])
    back = [box("back_hollow", [0, 1.75, -.80], [.46, 2.7, .50], D, mode="sub", round=.5)]
    ears = pricked_ear([.40, 3.63, .14], [-4, 10, -9], 4.3, W, thick=.066)
    shapes = [grp("bird", [grp("head", head+[mouth, neck]), grp("body", trunk), wing, *back, chest_black, chest_red, wb, wr, green, brows, temple_red]), e, lp, bill, *legs, tail, base, ears]
    return ("Mass: one cedar log: head drum with brow ridge and cheeks blended, slimmer trunk with a full breast, log base. Cut: eye sockets, mouth, nostrils, ear bowls, neck line, tail lines, hollowed back as on real poles. "
            "Added: hooked beak with a crest, terraced eyes, lip ring, wings as a thick skin over the trunk clipped to a folded-wing outline, thighs, toes and talons. Painted fields: formline strokes clipped by a slightly larger copy of the log. Mirror x.",
            {"schema": 1, "is": "totem_pole", "depicts": "eagle", "aka": ["totem", "eagle pole", "carved pole", "house post", "eagle statue"], "mount": "ground",
             "layers": {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}},
            [L("Wood", shapes, .7)])


TYPES = {"totem_eagle": "first_nations/props/monuments", "mask_eagle": "first_nations/props/masks", "mask_raven": "first_nations/props/masks", "mask_wolf": "first_nations/props/masks"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/he04/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
