"""HE12 heroes: First Nations dugout canoe, raven rattle, crested bird rattle, painted hand drum; Latin American glyph panel, clay jaguar.
Usage: python tools/designs/he12.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, L, almond
from he01 import Field as Field0, view, drape, frame, R, spl
from he04 import paint, inflate, ovoid, eye
from he02 import spiral, smooth
from na02 import poly
class Field(Field0):
    """A ray that just misses lands on the nearest skin instead."""
    def hit(s, o, d):
        t, best = 0, (9, None)
        while t < 4:
            e = s(o+d*t)
            if e < best[0]: best = (e, o+d*t)
            if e < .0004: break
            t += max(e*.6, .0004)
        p = best[1]; grad = lambda p: np.array([s(p+v)-s(p-v) for v in np.eye(3)*.003])
        for _ in range(12):
            e = s(p)
            if abs(e) < .0004: break
            g = grad(p); p = p-g/np.linalg.norm(g)*e*.8
        g = grad(p); return p, g/np.linalg.norm(g)
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}


# ---------------------------------------------------------------- dugout canoe
def canoe_plain():
    W, WI, RIB, GUN, PALE = "#a4562f", "#bd7444", "#7c3f20", "#38433f", "#d0a068"
    A, H, B, YC, PB = 2.95, 1.27, .74, 1.27, .66      # ellipsoid half axes, its centre height, half beam of the pointed plan
    Y0, SA, SH = .62, 3.10, .98                       # sheer: an ellipse
    q = (A*A+PB*PB)/(2*PB)
    def half(x, y): return min(B*math.sqrt(max(0, 1-(x/A)**2-((y-YC)/H)**2)), math.sqrt(q*q-x*x)-(q-PB))
    sheer = lambda x: Y0+SH*(1-math.sqrt(1-(x/SA)**2))
    def hull(n, d, c, **k):
        return grp(n, [ball("rocker", [0, YC, 0], [2*(A+d), 2*(H+d), 2*(B+d)], c),
                       cyl("plan", [0, 1, PB-q], q+d, 6, c, mirror="z", mode="intersect", blend=.05)], **k)
    def over(d, c, mode="sub"): return S("cylinder", "sheer", [0, Y0+SH, 0], [2*(SA-d), 4, 2*(SH-d)], c, axis="z", mode=mode)
    top = lambda c: box("above", [0, Y0+SH+1, 0], [8, 2, 4], c, mode="sub")
    shell = [hull("outside", 0, W), hull("inside", -.075, WI, mode="sub"), over(0, W), top(W),
             S("cylinder", "carved_line", [0, Y0+SH, 0], [2*(SA+.21), 4, 2*(SH+.21)], RIB, axis="z", mode="seam", blend=.014)]
    ribs = grp("ribs", [hull("rib_out", -.05, RIB), hull("rib_in", -.135, RIB, mode="sub"), box("rib", [0, .8, 0], [.095, 3, 3], RIB, repeat=lin(11, 1, 1, .40, 0, 0), mode="intersect"), over(.05, RIB), top(RIB)])
    keel = grp("floor_ridge", [hull("k_out", -.05, RIB), hull("k_in", -.12, RIB, mode="sub"), box("k", [0, .4, 0], [4.6, 1.6, .13], RIB, mode="intersect")])
    gun = grp("gunwale", [hull("g_out", .050, GUN), hull("g_in", -.105, GUN, mode="sub"), over(-.045, GUN),
                          over(.11, GUN, "intersect")])
    # `over` as an intersect keeps what lies inside the grown ellipse
    gun["children"][-1]["size"] = [2*(SA+.11), 4, 2*(SH+.11)]
    gun["children"].append(top(GUN))
    gun["children"].insert(0, gun["children"].pop(0))
    th = []
    for i, x in enumerate((0, 1.25)):
        y = sheer(x)-.115; h = half(x, y)-.02
        th.append(grp(f"thwart{i}", [box("bar", [0, 0, 0], [.21, .075, 2*h], PALE, round=.35), cyl("waist", [1.06, 0, 0], .985, .4, PALE, mode="sub", mirror="x")], at=R([x, y, 0]), **({"mirror": "x"} if x else {})))
    e = lambda a, d=0: ((A+d)*math.cos(math.radians(a)), YC+(H+d)*math.sin(math.radians(a)))
    pts = [(2.985, 1.50, 0, .040), (2.975, 1.40, 0, .056)]+[(*e(a, -.02), 0, r) for a, r in ((-3, .064), (-14, .062), (-26, .058), (-38, .052), (-50, .042), (-60, .026))]
    stem = spl("stem", pts, GUN, mirror="x")
    return ("Mass: one long ellipsoid, so that keel and stems are a single smooth rocker line, cut to a pointed plan by two big cylinders. Cut: the same hull smaller as the hollow, an elliptic sheer rising to both ends, one carved line below it. "
            "Repeats: ribs as one repeated slab clipped between two hulls. Added: thick gunwale clipped between two hulls and two sheers, stem posts, waisted thwarts. Symmetry: x and z.",
            tags("canoe", ["dugout canoe", "cedar canoe", "boat", "rowing boat", "paddle boat"], "water", {"Wood": {"material": "cedar", "finish": ["carved"]}, "Wood_painted": {"material": "cedar", "finish": ["painted"]}}, setting=["forest"]),
            [L("Wood", [grp("hull", shell), ribs, keel]+th, .7), L("Wood_painted", [gun, stem], .55)])


# ---------------------------------------------------------------- bird rattles: built lying along z (beak +z, back +y), then turned sideways and tilted
def side(n, kids, **k): return grp(n, kids, rotate=[0, -90, 0], **k)      # draw in (z, y), runs right through the body
def chan(n, outline, skin, depth, c, **k):
    """Channel of even depth: the outline prism less a smaller copy of the body."""
    return grp(n, [side("outline", outline)]+[{**x, "mode": "sub"} for x in inflate(skin, -depth, c)], mode="sub", **k)
def ovring(n, z, y, w, h, t, c, tilt=0):
    return grp(n, [ovoid("o", [0, 0, 0], w, h, c, .5), ovoid("i", [0, 0, 0], w-2*t, h-2*t, c, .7, mode="sub")], at=[z, y, 0], rotate=[0, 0, tilt])
def pose(shapes, tilt, yaw):
    """Side to the viewer, head up to the right. Lowest point is set on y = 0 by `ground`."""
    return grp("rattle", [grp("tilted", [grp("bird", shapes, rotate=[0, 90, 0])], rotate=[0, 0, tilt])], rotate=[0, yaw, 0])
def handle(z0, z1, y, r, c, d):
    """One straight round grip ending in a disc with a hole through it."""
    return [spl("grip", [(0, y, z0, r*1.25), (0, y, z0+(z1-z0)*.35, r), (0, y, z0+(z1-z0)*.7, r*.95), (0, y, z1, r*1.05)], c, .012),
            cyl("end", [0, y, z1], r*1.75, r*1.9, c, axis="x", round=.45, blend=.008), cyl("hole", [0, y, z1], r*.80, .2, d, axis="x", mode="sub"),
            box("grip_line", [0, y, z1+.050], [.2, .2, .005], d, mode="seam", blend=.003), box("grip_line2", [0, y, z1+.066], [.2, .2, .005], d, mode="seam", blend=.003)]
def ground(shapes, tilt, yaw, low):
    g = pose(shapes, tilt, yaw); a = math.radians(tilt); z, y, r = low
    g["at"] = R([0, r-(z*math.sin(a)+y*math.cos(a)), 0]); return g

def rattle_raven():
    K, KL, O, RD, WD_ = "#3b3b40", "#4a4a50", "#d8843f", "#b23a28", "#b3713d"
    sd = view([0, 0, 0], 90)
    body = [spl("body", [(0, .004, -.135, .030), (0, .000, -.07, .052), (0, -.004, .015, .066), (0, .016, .085, .054), (0, .050, .130, .042)], K, 0),
            ball("cranium", [0, .080, .166], [.088, .090, .116], K, blend=.022)]
    beak = [spl("upper_beak", [(0, .084, .195, .036), (0, .087, .238, .032), (0, .080, .278, .026), (0, .062, .312, .018), (0, .038, .330, .010)], K, .010),
            spl("lower_beak", [(0, .058, .185, .026), (0, .050, .232, .021), (0, .040, .272, .015), (0, .030, .300, .010)], K, .004)]
    F = Field(body+beak); B = Field(body)
    wsk = [ball("wing", [0, .014, -.045], [.150, .154, .330], K)]
    out = [(.078, -.012), (.096, .026), (.072, .072), (.0, .095), (-.20, .034), (-.206, .018), (-.11, -.022), (0, -.042), (.052, -.036)]
    inn = [(x*.90-.002, y*.80+.004) for x, y in out]
    wing = grp("wings", [*wsk, side("outline", [poly("leaf", out, .5, K)], mode="intersect"),
                         side("edge", [poly("leaf", inn, .5, O)], mode="seam", blend=.004),
                         chan("ovoid", [ovring("ring", .034, .020, .084, .070, .0085, O)], wsk, .006, O),
                         chan("bars", [box("bar", [-.026, .02, 0], [.0075, .2, .5], O, rotate=[0, 0, 14]), box("bar2", [-.044, .02, 0], [.0075, .2, .5], O, rotate=[0, 0, 14]),
                                       poly("within", inn, .7, O, mode="intersect")], wsk, .006, O),
                         chan("quills", [box(f"q{i}", [-.115, y, 0], [.125, .0075, .5], O, rotate=[0, 0, a]) for i, (y, a) in enumerate(((.043, -17), (.021, -5), (.000, 8)))], wsk, .006, O),
                         box("back_split", [0, .1, -.05], [.010, .06, .5], O, mode="sub")])
    pad = paint("red_eye", wsk, [side("o", [ovoid("p", [.034, .020, 0], .044, .034, RD, .5)])], RD, .004)
    pup = paint("pupil", wsk, [side("o", [ovoid("p", [.034, .020, 0], .020, .015, K, .5)])], O, .008)
    tail = grp("tail", [box("fan", [0, .004, -.165], [.082, .020, .130], K, round=.3), box("feathers", [0, .004, -.19], [.007, .1, .10], O, mode="sub", repeat=lin(3, 1, 1, .022, 0, 0))])
    g = lambda n, pts, r, s, c=O, f=F, **k: drape(f, n, sd, [(-z, y) for z, y in pts], r, c, sink=s, **k)
    lines = [g("mouth", [(.158, .050), (.185, .061), (.225, .066), (.262, .058), (.296, .044), (.318, .030)], .010, .0070, RD),
             g("breast1", [(.098, .058), (.112, .020), (.102, -.018), (.070, -.046), (.030, -.060)], [.010, .011, .012, .011, .010], .0055),
             g("breast2", [(.030, -.052), (-.02, -.050), (-.07, -.036), (-.110, -.016)], .010, .0050),
             g("collar", [(.112, .086), (.140, .060), (.156, .022)], .010, .0050),
             g("brow", [(.128, .096), (.145, .112), (.172, .115), (.200, .104), (.214, .092)], [.010, .011, .012, .011, .010], .0050),
             grp("nostril", [ball("n", [.030, .096, .236], [.018, .010, .020], O)], mirror="x", mode="sub")]
    p, nn = F.hit(*sd(-.172, .086))
    ey = eye(p, nn, .022, .0145, 6, O, iris=.86, sink=.001, step=.0018, cream="#e9c98d")
    hd = handle(-.10, -.285, -.014, .018, WD_, "#4b2814")
    g_ = ground([grp("carving", body+beak+lines), wing, pad, pup, tail, ey], 34, 24, (-.285, -.014, .0315))
    h_ = ground(hd, 34, 24, (-.285, -.014, .0315))
    return ("Mass: one flowing tube from tail to head, long hooked beak, one straight grip on the same axis. The folded wings are a leaf outline clipped by one ellipsoid. "
            "Cut: channels of even depth (ovoid ring, bars, quills), breast lines, mouth, hole through the grip end, tail feathers. Added: red inlay, lidded eyes. Mirror x of the bird; posed side on, tilted 34 degrees.",
            tags("rattle", ["raven rattle", "bird rattle", "shaker", "dance rattle", "carved raven"], "held", {"Wood_painted": {"material": "cedar", "finish": ["carved", "painted"], "hollow": True}, "Wood": {"material": "cedar", "finish": ["carved"]}}, depicts="raven"),
            [L("Wood_painted", [g_], .45), L("Wood", [h_], .55)])

def rattle_bird():
    W, WL_, D, PALE = "#b9723e", "#cf9058", "#54290f", "#e0b27c"
    sd = view([0, 0, 0], 90)
    body = [spl("body", [(0, .010, -.150, .024), (0, .002, -.085, .050), (0, -.006, .000, .068), (0, .008, .068, .054), (0, .052, .108, .034), (0, .104, .120, .027), (0, .138, .142, .029)], W, 0),
            ball("head", [0, .148, .160], [.066, .066, .098], W, blend=.016)]
    bill = [spl("bill", [(0, .148, .195, .022), (0, .143, .232, .015), (0, .137, .280, .012), (0, .131, .322, .0115), (0, .119, .334, .010)], WL_, .008)]
    crest = [spl(f"crest{i}", [(0, .150+.010*i, .150, .022), (0, y1, z1, .017), (0, y2, z2, .010)], W, .006) for i, (y1, z1, y2, z2) in enumerate(((.142, .098, .126, .066), (.166, .092, .160, .046), (.186, .104, .196, .058)))]
    F = Field(body+bill); wsk = [ball("wing", [0, .020, -.060], [.152, .140, .350], W)]
    out = [(.050, -.020), (.066, .020), (.044, .066), (-.03, .090), (-.225, .040), (-.232, .026), (-.13, -.014), (-.02, -.040), (.030, -.036)]
    C = (.012, .020)
    circ = lambda n, r, t: grp(n, [cyl("o", [*C, 0], r, .5, D, axis="z"), cyl("i", [*C, 0], r-t, .7, D, axis="z", mode="sub")])
    scal = lambda n, z, c: cyl(n, [z+.085, .020, 0], .085, .5, c, axis="z")
    wing = grp("wings", [*wsk, side("outline", [poly("leaf", out, .5, W)], mode="intersect"),
                         chan("circles", [circ("c1", .038, .0065), circ("c2", .022, .0065)], wsk, .006, D),
                         chan("coverts", [grp("a", [scal("s", -.052, D), scal("t", -.045, D)][:1]+[{**scal("t", -.045, D), "mode": "sub"}]), grp("b", [scal("s", -.080, D), {**scal("t", -.073, D), "mode": "sub"}])], wsk, .006, D),
                         chan("quills", [box(f"q{i}", [-.155, y, 0], [.125, .0065, .5], D, rotate=[0, 0, a]) for i, (y, a) in enumerate(((.048, -14), (.030, -3), (.013, 9)))], wsk, .006, D),
                         box("back_split", [0, .1, -.05], [.009, .06, .5], D, mode="sub")])
    boss = paint("boss", wsk, [side("o", [cyl("p", [*C, 0], .0095, .5, PALE, axis="z")])], PALE, .004)
    tail = grp("tail", [box("fan", [0, .008, -.190], [.074, .020, .130], W, round=.3), box("feathers", [0, .008, -.215], [.007, .1, .10], D, mode="sub", repeat=lin(3, 1, 1, .020, 0, 0))])
    g = lambda n, pts, r, s, c=D, **k: drape(F, n, sd, [(-z, y) for z, y in pts], r, c, sink=s, **k)
    lines = [g("mouth", [(.180, .134), (.210, .138), (.255, .137), (.305, .130)], .010, .0040),
             g("neck1", [(.090, .098), (.118, .088), (.146, .092)], .010, .0045), g("neck2", [(.078, .076), (.108, .064), (.140, .066)], .010, .0045),
             *[g(f"breast{i}", [(.088-.004*i, .036-.024*i), (.098-.012*i, .006-.022*i), (.074-.018*i, -.022-.013*i), (.030-.024*i, -.047-.006*i)], .010, .0045) for i in range(2)],
             g("belly", [(-.03, -.052), (-.075, -.036), (-.115, -.016)], .010, .0045)]
    p, nn = F.hit(*sd(-.165, .154))
    ey = eye(p, nn, .0165, .0120, 4, WL_, iris=.86, sink=.001, step=.0016, cream=PALE)
    hd = handle(-.11, -.300, -.012, .0175, W, D)
    g_ = ground([grp("carving", body+bill+crest+lines), wing, boss, tail, ey, grp("handle", hd)], 25, 24, (-.300, -.012, .0306))
    return ("Mass: one flowing tube from tail through a curved neck to a small head, slender straight bill, swept crest of three points, straight grip on the body's axis. Folded wings: a leaf outline clipped by one ellipsoid. "
            "Cut: channels of even depth (circles, covert scallops, quills), neck rings, breast lines, hole through the grip end. Added: lidded eyes. Mirror x of the bird; posed side on, tilted 25 degrees.",
            tags("rattle", ["bird rattle", "shaker", "carved bird", "duck rattle", "wooden rattle"], "held", {"Wood": {"material": "cedar", "finish": ["carved"], "hollow": True}}, depicts="bird"), [L("Wood", [g_], .5)])


# ---------------------------------------------------------------- painted hand drum
def drum_hand():
    HIDE, HD, W, CORD, K, RD = "#dcc797", "#b99a63", "#8a5230", "#efe0bb", "#1f1f21", "#b5302a"
    Rr, Y, Z = .285, .285, .066
    hoop = [grp("hoop", [cyl("out", [0, Y, -.012], Rr-.008, .115, W, axis="z", round=.05), cyl("bore", [0, Y, -.04], Rr-.036, .165, "#6d3f22", axis="z", mode="sub")])]
    skin = [grp("skin", [cyl("head", [0, Y, Z-.045], Rr, .090, HIDE, axis="z", round=.42), cyl("under", [0, Y, Z-.063], Rr-.036, .100, HD, axis="z", mode="sub"),
                         grp("scallops", [cyl("bite", [0, 0, 0], .034, .3, HIDE, axis="y")], at=[0, Y, -.036], repeat=rad(14, Rr, "z"), mode="sub")])]
    lace = []
    for i, s in enumerate((1, -1)):
        lace.append(grp(f"lace{i}", [rod("cord", [-s*.055, .002, -.064], [s*.055, .002, .010], .0075, CORD, round=.6)], at=[0, Y, 0], repeat=rad(14, Rr-.004, "z")))
    grip = [grp("spokes", [rod("s", [0, -.140, 0], [0, .105, 0], .0085, CORD)], at=[0, Y, -.062], repeat=rad(6, .140, "z")),
            grp("ring", [cyl("o", [0, Y, -.062], .046, .024, CORD, axis="z", round=.6), cyl("i", [0, Y, -.062], .025, .1, HD, axis="z", mode="sub")])]
    # the painting: flat shapes in the plane of the skin, in units of the skin
    zt = lambda t, kids, n, c: grp(n, kids+[box("face", [0, 0, 0], [2, 2, 2*t], c, mode="intersect")], at=[0, Y-.002, Z])
    T = lambda n, pts, c, m="x": spl(n, [(x, y, 0, r) for x, y, r in pts], c, **({"mirror": m} if m else {}))
    ov = lambda n, x, y, w, h, c, tilt=0, **k: ovoid(n, [x, y, 0], w, h, c, .05, (0, 0, tilt), **k)
    quill = [((.098, .050), (.102, -.070)), ((.140, .062), (.154, -.066)), ((.181, .068), (.202, -.042)), ((.216, .066), (.235, .000))]
    black = [ov("body", 0, -.020, .136, .158, K), T("neck", [(0, .04, .040), (.004, .10, .036)], K, None), ov("head", .012, .146, .126, .098, K),
             T("beak", [(.050, .156, .034), (.088, .160, .029), (.122, .146, .020), (.139, .120, .012), (.137, .100, .010)], K, None),
             T("jaw", [(.045, .116, .016), (.085, .112, .012), (.106, .108, .010)], K, None),
             T("crest", [(.020, .188, .014), (-.022, .206, .014), (-.056, .200, .013), (-.074, .178, .011), (-.062, .160, .010)], K, None),
             T("arm", [(.050, .020, .034), (.100, .066, .040), (.160, .092, .036), (.212, .086, .026), (.240, .058, .012)], K),
             *[T(f"feather{i}", [(*a, .0185), ((a[0]+b[0])/2, (a[1]+b[1])/2, .0185), (*b, .010)], K) for i, (a, b) in enumerate(quill)],
             T("tail_side", [(.026, -.085, .022), (.046, -.150, .023), (.064, -.212, .016)], K), T("tail_mid", [(0, -.08, .022), (0, -.15, .021), (0, -.222, .016)], K, None),
             T("leg", [(.050, -.068, .014), (.092, -.112, .013), (.112, -.128, .012)], K), T("claw_a", [(.108, -.124, .011), (.142, -.126, .010), (.152, -.144, .010)], K), T("claw_b", [(.108, -.124, .011), (.120, -.156, .010), (.110, -.172, .010)], K)]
    cream = [ov("c_body", 0, -.020, .108, .126, HIDE), ov("c_head", .002, .146, .078, .058, HIDE), ov("c_wing", .112, .066, .066, .054, HIDE, 22, mirror="x"),
             T("c_arm", [(.166, .094, .013), (.205, .088, .011)], HIDE), T("c_beak", [(.066, .134, .010), (.094, .133, .010), (.116, .122, .010)], HIDE, None),
             T("c_tail", [(.030, -.112, .010), (0, -.106, .010)], HIDE)]
    for x in cream: x["mode"] = "sub"
    red = [grp("belly", [ov("r_body", 0, -.020, .094, .112, RD), ov("r_hole", 0, -.012, .064, .056, HIDE, mode="sub")]), ov("r_wing", .112, .066, .050, .039, RD, 22, mirror="x"),
           *[T(f"r_feather{i}", [(a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25, .0105), (a[0]*.3+b[0]*.7, a[1]*.3+b[1]*.7, .010)], RD) for i, (a, b) in enumerate(quill[:3])],
           T("r_tail", [(.050, -.155, .0115), (.060, -.196, .010)], RD), T("r_tail_mid", [(0, -.150, .0115), (0, -.200, .010)], RD, None), T("r_crest", [(.016, .1185, .010), (.040, .1185, .010)], RD, None)][:-1]
    eyes = [ov("pupil", 0, -.012, .036, .030, K), ov("eye", .002, .146, .046, .034, K), ov("wing_eye", .112, .066, .024, .018, K, 22, mirror="x")]
    art = [zt(.0055, black+cream, "black", K), zt(.0070, red, "red", RD), zt(.0085, eyes, "pupils", K)]
    return ("Mass: a wooden hoop with a rawhide head drawn over its front and down its side. Cut: the open back, scallops between the lacing points. Repeats: one crossed lace 14 times round the side, six cords to a ring grip at the back. "
            "Added: the painted thunderbird as thin raised shapes, black formlines with cut windows and red and black inlay; mirrored in x but for the head, which is in profile.",
            tags("drum", ["hand drum", "frame drum", "painted drum", "thunderbird drum", "skin drum"], "held", {"Wood": {"material": "cedar"}, "Hide": {"material": "rawhide", "hollow": True}, "Paint": {"material": "rawhide", "finish": ["painted"]}, "Cord": {"material": "sinew"}}, depicts="thunderbird"),
            [L("Wood", hoop, .6), L("Hide", skin, .65), L("Paint", art, .6), L("Cord", lace+grip, .8)])


# ---------------------------------------------------------------- glyph panel
def glyph_block():
    C, G, FL = "#b0a58c", "#6f6652", "#847a64"
    T = lambda n, pts, **k: spl(n, [(x, y, k.pop("z", .150) if False else z, r) for x, y, z, r in pts], k.pop("c", C), k.pop("blend", 0), **k)
    line = lambda n, pts, r=.0125, z=.157: spl(n, [(x, y, z, r) for x, y in pts], G, 0, mode="sub")
    tile = lambda n, x, y, w, h, rd=.8, top=.152, **k: box(n, [x, y, top-.06], [w, h, .12], C, round=rd, **k)
    frame_ = [grp("frame", [box("slab", [0, .46, .085], [.92, .92, .17], C, round=.14), box("field", [0, .46, .17], [.766, .766, .20], FL, mode="sub", round=.35),
                            box("rim_line", [0, .46, .17], [.840, .840, .2], G, mode="seam", blend=.007, round=.3),
                            box("chip1", [.46, .925, .16], [.13, .10, .10], C, rotate=[24, 12, 40], mode="sub"), box("chip2", [-.47, .16, .175], [.06, .16, .06], C, rotate=[8, 38, 6], mode="sub"),
                            box("chip3", [-.20, -.005, .18], [.17, .05, .06], C, rotate=[38, 0, 5], mode="sub")])]
    # prefix: dots with crescents between them, two upright bars
    pre = []
    for i, y in enumerate((.765, .575, .385, .195)):
        pre.append(grp(f"dot{i}", [cyl("d", [-.318, y, .085], .046, .125, C, axis="z", round=.55), cyl("ring", [-.318, y, .1], .026, .3, G, axis="z", mode="seam", blend=.007)]))
    pre += [grp(f"filler{i}", [tile("f", -.318, y, .088, .052, .8, .135), box("nick", [-.318, y, .14], [.012, .1, .03], G, mode="sub")]) for i, y in enumerate((.670, .480, .290))]
    pre += [grp(f"bar{i}", [tile("b", x, .46, .062, .73, .55), box("groove", [x, .46, .152], [.012, .62, .022], G, mode="sub")]) for i, x in enumerate((-.228, -.160))]
    # superfix, postfix and subfix cartouches
    def nest(n, x, y, w, h):
        return grp(n, [tile("t", x, y, w, h), grp("ring", [box("o", [x, y+.004, .155], [w*.66, h*.62, .034], G, round=.5), box("i", [x, y+.004, .155], [w*.66-.034, h*.62-.034, .06], G, round=.5, mode="sub")], mode="sub"), cyl("pit", [x, y+.004, .15], .013, .04, G, axis="z", mode="sub")])
    def scroll(n, x, y, w, h, hand=1, r=.050, a0=200, turns=1.35):
        return grp(n, [tile("t", x, y, w, h), line("spiral", spiral(x, y, r, .012, turns, a0, hand), .0125)])
    sup = [scroll("sup_a", -.035, .755, .150, .150), nest("sup_b", .130, .755, .160, .150), scroll("sup_c", .295, .755, .150, .150, -1, a0=-20)]
    post = [grp("post_a", [tile("t", .310, .580, .125, .170), box("bar1", [.310, .620, .152], [.075, .016, .03], G, mode="sub"), box("bar2", [.279, .580, .152], [.016, .096, .03], G, mode="sub"), box("bar3", [.318, .540, .152], [.062, .016, .03], G, mode="sub"), box("bar4", [.341, .562, .152], [.016, .058, .03], G, mode="sub")]),
            grp("post_b", [tile("t", .310, .400, .125, .165), *[cyl(f"dot{i}", [.310, .400+.045*(i-1), .150], .0155, .045, G, axis="z", mode="sub") for i in range(3)]]),
            scroll("post_c", .310, .200, .125, .200, 1, .040, 90, 1.25)]
    def foot_(n, x, w, hand):
        return grp(n, [tile("t", x, .160, w, .130), line("u", [(x-hand*w*.27, .215), (x-hand*w*.27, .150), (x-hand*w*.05, .124), (x+hand*w*.22, .140), (x+hand*w*.20, .176), (x+hand*w*.02, .176)])])
    sub = [foot_("sub_a", -.055, .125, 1), foot_("sub_b", .078, .125, -1), foot_("sub_c", .196, .098, 1)]
    # main sign: a head in profile, looking left
    b = lambda n, x, y, z, w, h, d, bl=.012, **k: ball(n, [x, y, z], [w, h, d], C, blend=bl, **k)
    head = [box("skull", [.095, .455, .085], [.250, .350, .110], C, round=.9), b("cheek", .045, .400, .095, .20, .19, .125, .03), b("forehead", -.010, .560, .085, .180, .170, .130, .03),
            spl("nose", [(-.050, .590, .100, .026), (-.075, .535, .115, .033), (-.098, .480, .120, .038), (-.100, .455, .118, .036)], C, .014), b("nose_wing", -.056, .447, .120, .070, .056, .085, .008),
            b("upper_lip", -.066, .395, .112, .100, .046, .100, .008), b("lower_lip", -.060, .347, .110, .092, .046, .095, .008), b("chin", -.028, .290, .095, .125, .088, .115, .016),
            b("jaw", .080, .310, .085, .200, .110, .110, .02)]
    eye_ = [grp("eye", [almond("lid", [0, 0, 0], .036, .066, .10, C, rotate=[0, 0, 90], round=.1), almond("white", [0, 0, .04], .024, .048, .05, G, rotate=[0, 0, 90], mode="sub"), ball("ball", [-.006, 0, .012], [.056, .044, .076], C),
                        cyl("pupil", [-.008, 0, .06], .0095, .05, G, axis="z", mode="sub")], at=[.026, .500, .118])]
    face = [spl("brow", [(-.036, .553, .134, .015), (.020, .574, .142, .020), (.080, .562, .142, .019), (.112, .520, .134, .013)], C, .003),
            line("mouth", [(-.115, .371), (-.060, .372), (-.010, .368), (.014, .352)], .0125, .152), line("mouth_fold", [(-.022, .432), (.010, .408), (.022, .376)], .011, .160),
            line("cheek_scroll", spiral(.085, .385, .046, .012, 1.3, 100, -1), .0125, .161), ball("nostril", [-.074, .447, .160], [.022, .020, .03], G, mode="sub"),
            line("jaw_line", [(.045, .290), (.100, .296), (.146, .326)], .011, .144)]
    ear_ = [grp("ear_flare", [cyl("disc", [.186, .452, .100], .047, .120, C, axis="z", round=.35), cyl("ring", [.186, .452, .16], .030, .04, G, axis="z", mode="sub"), cyl("plug", [.186, .452, .11], .016, .1, C, axis="z", round=.3)]),
            tile("ear_drop", .186, .362, .046, .080, .8, .150)]
    band = [grp("headband", [tile("b", .070, .643, .310, .052, .6, .158), box("beads", [.070, .643, .158], [.011, .1, .03], G, mode="sub", repeat=lin(5, 1, 1, .055, 0, 0))])]
    whole = frame_+pre+sup+post+sub+[grp("head", head+face), *eye_, *ear_, *band]
    return ("Mass: one square slab. Cut: a deep field inside a raised frame, a line round the frame, chipped edges. The signs are pillowy raised blocks left standing in the field, each with one bold cut (scroll, nested ring, hook, dots). "
            "Main sign: a head in profile, blended masses with crisp cuts for eye, mouth and cheek scroll. No symmetry; invented signs, no real text.",
            tags("relief", ["glyph block", "carved stone panel", "stone carving", "ancient glyphs", "temple carving", "stone tablet"], "wall", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["chipped"]}}, depicts="face"),
            [L("Stone", whole, .85)])


# ---------------------------------------------------------------- clay jaguar
def figurine_jaguar():
    C, D, K, RD, IV = "#c98446", "#5a2a17", "#2c3340", "#a8412a", "#ead9b2"
    m = {"mirror": "x"}
    body = [spl("torso", [(0, .198, -.140, .070), (0, .204, -.050, .072), (0, .208, .040, .078), (0, .218, .090, .076)], C, 0),
            ball("chest", [0, .182, .090], [.150, .150, .120], C, blend=.03), ball("shoulder", [.052, .185, .072], [.090, .140, .112], C, blend=.022, **m), ball("haunch", [.050, .175, -.140], [.098, .160, .140], C, blend=.022, **m),
            spl("foreleg", [(.066, .160, .078, .042), (.074, .090, .082, .034), (.076, .040, .088, .033)], C, .016, **m),
            spl("hindleg", [(.066, .130, -.140, .044), (.074, .085, -.165, .034), (.076, .040, -.152, .032)], C, .016, **m),
            ball("forepaw", [.077, .024, .110], [.082, .050, .100], C, blend=.012, **m), ball("hindpaw", [.077, .024, -.128], [.080, .050, .100], C, blend=.012, **m),
            spl("tail", [(0, .225, -.180, .036), (0, .245, -.235, .028), (0, .305, -.268, .025), (0, .370, -.255, .025), (0, .412, -.215, .027), (0, .418, -.180, .028)], C, .02)]
    head = [ball("skull", [0, .300, .160], [.188, .160, .170], C, blend=.03), ball("cheek", [.052, .272, .182], [.098, .108, .110], C, blend=.02, **m),
            ball("muzzle", [.026, .278, .248], [.078, .068, .092], C, blend=.016, **m), spl("bridge", [(0, .338, .205, .026), (0, .312, .262, .023)], C, .016),
            ball("jaw", [0, .206, .212], [.112, .046, .128], C, blend=.016), ball("jaw_hinge", [.050, .232, .165], [.060, .080, .080], C, blend=.02, **m)]
    F = Field(body+head)
    mouth = grp("mouth", [ball("throat", [0, .236, .205], [.094, .046, .150], D), box("gape", [0, .238, .268], [.120, .036, .110], D, round=.5)], mode="sub", blend=.006)
    legs = [box("belly_gap", [0, .0, -.02], [.4, .001, .001], C, mode="sub")][:0]
    toes = [box("toes_f", [.077, .024, .158], [.0065, .06, .040], D, mode="sub"), box("toes_h", [.077, .024, -.080], [.0065, .06, .040], D, mode="sub")]
    toes = [grp(f"toes{i}", [box("cut", [0, 0, 0], [.0060, .050, .044], D, repeat=lin(3, 1, 1, .021, 0, 0))], at=[.077, .034, z], mode="sub", mirror="x") for i, z in enumerate((.158, -.080))]
    sole = box("sole", [0, -.5, 0], [2, 1, 2], C, mode="sub")
    teeth = [spl("fang", [(.032, .258, .272, .012), (.033, .238, .276, .011), (.033, .222, .276, .010)], IV, **m), spl("fang_low", [(.025, .214, .256, .011), (.026, .236, .259, .010)], IV, **m),
             ball("incisor", [.009, .249, .284], [.018, .024, .016], IV, **m), ball("incisor_low", [.009, .226, .264], [.016, .020, .014], IV, **m),
             ball("tongue", [0, .222, .222], [.052, .022, .090], RD)]
    nose = grp("nose", [ball("pad", [0, .304, .290], [.050, .032, .030], D), ball("nostril", [.014, .299, .304], [.014, .012, .014], "#2a130b", mode="sub", **m)])
    ear_ = grp("ear", [ball("shell", [0, 0, 0], [.070, .072, .044], C), ball("bowl", [0, .002, .024], [.046, .048, .036], RD, mode="sub")], at=[.070, .372, .135], rotate=[-8, 30, -24], mirror="x", blend=.006)
    p, nn = F.hit(*view([.050, .318, .20], 32, 12)(0, 0))
    ey = eye(p, nn, .0245, .0170, -14, C, iris=.62, sink=.000, step=.0020, cream=IV)
    # painted marks: straight prisms along the surface normal, all clipped once by a slightly larger body
    sv = view([0, 0, 0], 90)
    def ros(i, a, y, r, t, v=sv, **k):
        p, nn = F.hit(*v(a, y)); w = r*.40
        return grp(f"rosette{i}", [cyl("o", [0, 0, 0], r, .034, K, axis="z"), cyl("i", [0, 0, 0], r-w, .06, K, axis="z", mode="sub"), box("gap", [r, 0, 0], [r, r*.55, .1], K, mode="sub"), box("gap2", [-r*.8, r*.8, 0], [r*.9, r*.45, .1], K, rotate=[0, 0, -45], mode="sub"), cyl("dot", [0, 0, 0], r*.26, .034, K, axis="z")],
                   at=R(p), rotate=frame(nn, (0, 1, 0), 0)[:2]+[t], **m)
    def spot(i, a, y, w, h, v=sv, t=0): 
        p, nn = F.hit(*v(a, y)); return ball(f"spot{i}", R(p), [w, h, .030], K, rotate=frame(nn, (0, 1, 0)), **m)
    marks = [ros(0, -.070, .215, .031, 20), ros(1, .010, .232, .027, 160), ros(2, .012, .172, .023, -60), ros(3, .080, .222, .027, 80), ros(4, .140, .178, .031, 200), ros(5, -.082, .142, .021, 120)]
    marks += [spot(i, *q) for i, q in enumerate([(-.028, .185, .016, .024), (-.034, .262, .024, .016), (.052, .196, .016, .024), (.092, .165, .016, .022), (.170, .225, .018, .024), (-.088, .095, .026, .015), (-.090, .068, .022, .014), (.150, .115, .026, .015), (.158, .085, .024, .014)])]
    fr = view([0, 0, 0], 20, 35)
    whisk = [spot(20+i, *q) for i, q in enumerate([])]
    bands = [box(f"tail_band{i}", R([0, y, z]), [.1, .1, t], K, rotate=[a, 0, 0]) for i, (y, z, a, t) in enumerate(((.262, -.254, -48, .015), (.302, -.267, -82, .015), (.342, -.264, -100, .015)))]
    bands.append(box("tail_tip", [0, .430, -.185], [.1, .1, .09], K, rotate=[0, 0, 0]))
    skin = body+head
    rise = .0028
    black = grp("dark_paint", marks+bands+[grp("clip", inflate(skin, rise, K), mode="intersect")])
    cv = view([0, 0, 0], 60, 25)
    hd = [spot(30, .0, 0, .01, .01)][:0]
    H = view([0, .30, .16], 55, 30); H2 = view([0, .30, .16], 0, 50)
    hs = [spot(40+i, *q, H) for i, q in enumerate([(.030, .050, .020, .015), (.052, .010, .015, .022), (.030, -.045, .022, .015), (.060, -.030, .015, .020)])]+[spot(50, .022, .035, .013, .030, H2), spot(51, .018, -.010, .012, .024, H2)]
    face_p = grp("face_paint", hs+[grp("clip", inflate(head, rise, K), mode="intersect")])
    pr = view([0, .2, .0], 0, 0)
    redp = grp("red_paint", [grp("collar", [cyl("o", [0, .235, .098], .150, .020, RD, axis="z")], rotate=[0, 0, 0]), box("back", [0, .30, -.055], [.042, .1, .200], RD, round=.5), grp("clip", inflate(body, .0020, RD), mode="intersect")])
    return ("Mass: torso, stout legs, big head and an upright curled tail, blended like wet clay. Cut: the open mouth, toes, ear bowls, flat soles. Added: fangs, tongue, nose, lidded eyes. "
            "Paint: broken-ring rosettes and spots as prisms along the surface normal, clipped once by a slightly larger body. Mirror x.",
            tags("figurine", ["jaguar figurine", "clay jaguar", "leopard statue", "pottery cat", "big cat figure", "effigy"], "surface", {"Clay": {"material": "ceramic", "finish": ["painted", "polished"], "hollow": True}}, depicts="jaguar"),
            [L("Clay", [grp("beast", body+head+[mouth, *toes, sole]), black, face_p, redp, *teeth, nose, ear_, ey], .35)])


FI, LA = "first_nations/props", "latin_american"
TYPES = {"canoe_plain": FI+"/vehicles", "rattle_raven": FI+"/instruments", "rattle_bird": FI+"/instruments", "drum_hand": FI+"/instruments", "glyph_block": LA+"/architecture/carvings", "figurine_jaguar": LA+"/props/ceramics"}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x

if __name__ == "__main__":
    memo = ROOT / "_scratch/he12/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
