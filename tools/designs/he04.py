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
    skin = [ball("cranium", [0, .325, -.02], [.29, .33, .42], W), ball("cheeks", [0, .235, .0], [.27, .27, .36], W, blend=.06),
            spl("brow_ridge", [(.0, .405, .150, .034), (.055, .412, .140, .036), (.110, .398, .060, .036), (.128, .365, -.03, .026)], W, .03, mirror="x"),
            ball("socket", [.158, .300, .105], [.150, .160, .24], W, mode="sub", blend=.02, mirror="x")]
    F = Field(skin)
    x = -.030
    upper = [spl("upper_beak", [(x, .290, .04, .118), (x, .292, .16, .116), (x, .275, .28, .102), (x, .232, .385, .080), (x, .165, .465, .056), (x, .098, .500, .034)], K, 0, mirror="x")]
    zc, yc, rr = circle3((.05, .196), (.27, .200), (.475, .098))
    roof = cyl("mouth_roof", [0, yc, zc], rr, 1, RED, axis="x", mode="sub")
    B = Field(upper)
    edge = lambda z, up: (-z, yc+math.sqrt((rr+up)**2-(z-zc)**2))
    lip_u = drape(B, "lip_upper", sd, [edge(z, .013) for z in (.09, .16, .24, .32, .39, .445, .478)], [.017, .017, .017, .016, .015, .013, .010], RED, rise=.007, taper=False)
    corner = drape(F, "lip_corner", sd, [(-.115, .212), (-.075, .214), (-.035, .207), (-.012, .186), (-.030, .163), (-.070, .152), (-.115, .148)], .017, RED, rise=.010, taper=False)
    slot = grp("mouth_slot", [cyl("end", [0, .183, .040], .016, 1, "#1a100c", axis="x"), box("gap", [0, .168, .22], [1, .062, .36], "#1a100c", rotate=[7, 0, 0])], mode="sub")
    nos = [drape(B, "nostril_rim", sd, [(-.262, .262), (-.250, .286), (-.222, .296), (-.196, .284), (-.188, .262), (-.225, .256), (-.262, .262)], .009, RED, rise=.006, taper=False),
           grp("nostril", [spl("hole", [(.09, .268, .248, .008), (.09, .278, .224, .012), (.09, .268, .202, .008)], "#140d0a")], mode="sub", mirror="x")]
    nos[1]["children"][0]["points"] = [[*(B.hit(*sd(-z, y))[0]), r] for z, y, r in ((.246, .268, .010), (.224, .276, .013), (.202, .268, .010))]
    green = paint("eye_field", skin, [stroke(F, "field_top", q, [(-.090, .310, .030), (-.045, .322, .036), (.010, .318, .042), (.056, .298, .040)]),
                                      stroke(F, "field_low", q, [(-.066, .268, .026), (-.020, .258, .034), (.030, .258, .036), (.062, .276, .036)])], GREEN, .0028)
    black = paint("black_forms", skin, [
        brow(F, q, [(-.150, .388, .022), (-.100, .400, .025), (-.040, .408, .028), (.030, .392, .028), (.085, .345, .020), (.105, .300, .010)]),
        stroke(F, "cheek_band", sd, [(.105, .345, .008), (.112, .290, .019), (.098, .225, .027), (.050, .180, .026), (.030, .135, .018)]),
        stroke(F, "crown_u", sd, [(-.060, .452, .007), (-.020, .464, .012), (.050, .456, .017), (.110, .420, .018), (.150, .360, .015), (.165, .290, .008)])], K, .0045)
    red = paint("red_forms", skin, [stroke(F, "crown_red", sd, [(.030, .428, .006), (.070, .412, .011), (.106, .372, .011), (.128, .320, .006)]),
                                    stroke(F, "cheek_red", sd, [(.150, .245, .006), (.143, .205, .011), (.112, .165, .011), (.080, .130, .006)])], RED, .0045)
    p, nn = F.hit(*q(-.012, .298)); nn = nn*.3+np.array([.86, .02, .50])*.7; nn /= np.linalg.norm(nn)
    e = eye(p, nn, .062, .038, -4, W, iris=.92, sink=-.012, lid=False)
    hollow = [ball("hollow", [0, .29, -.10], [.225, .33, .38], D, mode="sub"), box("rim_plane", [0, .3, -.65], [2, 2, 1], D, mode="sub")]
    # lower jaw, its own piece on a hinge pin through the cheeks: built closed, tilted open
    J = [spl("jaw", [(-.012, -.030, .0, .080), (-.012, -.026, .12, .078), (-.012, -.018, .24, .062), (-.012, -.002, .335, .038), (-.012, .008, .385, .018)], K, 0, mirror="x")]
    JF = Field(J); top = [box("flat", [0, .5, .2], [1, 1, 2], RED, mode="sub")]
    jaw = grp("jaw", J+[drape(JF, "lip_lower", sd, [(-z, -.014) for z in (.03, .12, .20, .27, .33, .375)], [.015, .015, .015, .014, .012, .009], RED, rise=.007, taper=False), *top,
                        spl("trough", [(0, .012, .02, .040), (0, .012, .16, .040), (0, .012, .27, .026), (0, .010, .33, .012)], "#7c251d", mode="sub")],
              at=[0, .148, .055], rotate=[15, 0, 0])
    pin = cyl("hinge_pin", [0, .128, .062], .013, .235, W2D, axis="x", round=.2)
    shapes = [grp("mask", [grp("head", skin), grp("beak", upper+[roof, lip_u, *nos]), corner, slot, green, black, red, e]+hollow)]
    return ("Mass: cranium and cheeks blended, one long hooked beak of two mirrored half tubes (crest line). Cut: the mouth roof as one big cylinder, mouth corner, nostrils, eye sockets, hollow back; the jaw is cut flat and troughed. "
            "Added: lip ridges draped along the beak edge, terraced eyes; painted fields are formline strokes clipped by a slightly larger copy of the head. The lower jaw is its own piece on a hinge. Mirror x.",
            {"schema": 1, "is": "mask", "depicts": "raven", "aka": ["raven mask", "bird mask", "crow mask", "dance mask", "beaked mask"], "mount": "wall",
             "layers": {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}, "Wood_jaw": {"material": "cedar", "finish": ["carved", "painted"]}},
             "parts": {"jaw": {"layers": ["Wood_jaw"], "joint": "hinge", "pivot": [0, .128, .062], "axis": [1, 0, 0]}}},
            [L("Wood", shapes, .5), L("Wood_jaw", [jaw, pin], .5)])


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
