"""HE49: Indian showpiece props: tiered lamp, pierced lantern, tabla, sitar, royal parasol, talwar, gada, two door rings, swing seat.
Usage: python tools/designs/he49.py [type ...]   (writes candidates/c01.json)

New here: petal_plan() scalloped dish outline, bird() small cast peacock, gore() point on a six- or twelve-sided dome, on_lathe() a point on a turned body."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L
from kr01 import nspline
from he01 import spl, R, frame, curve
from he16 import fine, up
from he41 import clean
from he28 import plates
from beasts import Hide, lay, groove, side, look
from sh30 import M, tags, sock, turn, hoop, rod, at_, BR, BR_L, BR_D, BR_IN
from sh29 import bx, sin, cos, count
X, XZ = dict(mirror="x"), dict(mirror="xz")
V = lambda *a: np.array(a, float)
r4 = lambda v: round(float(v), 4)
FUN, TYPES = {}, {}
def design(p):
    def f(fn): t = p.split("/")[-1]; TYPES[t] = "indian/props/"+p; FUN[t] = fn; return fn
    return f
DARK = "#5b431a"
def trn(n, pts, c, y=0, **k):
    pts = [list(p) for p in pts]
    for a, b in zip(pts, pts[1:]): b[1] = max(b[1], a[1]+.0004)
    return lathe(n, [0, r4(y), 0], [R(p) for p in pts], c, **k)
def smooth(pts, m=4):
    """Turned profile through a few points, rounded."""
    q = curve([(*p, 0, 0) for p in pts], m)[:, :2]; out = [q[0]]
    for p in q[1:]:
        if p[1] > out[-1][1]+1e-4: out.append(p)
    return [(max(0, a), b) for a, b in out]
def around(n, kids, m, a0=0):
    """m turned copies of kids round the y axis, written out (kids at angle 0 lie towards +z)."""
    return [grp(f"{n}{i}", kids, rotate=[0, r4(a0+360*i/m), 0]) for i in range(m)]

def six(n, kids, corner=False):
    """Six copies round the y axis from two, folded by mirrors: on the sides (kids lie towards +z) or on the corners between them."""
    if corner: return [grp(n+"0", [grp("t", kids, rotate=[0, 90, 0])], mirror="x"), grp(n+"1", [grp("t", kids, rotate=[0, 30, 0])], mirror="xz")]
    return [grp(n+"0", kids, mirror="z"), grp(n+"1", [grp("t", kids, rotate=[0, 60, 0])], mirror="xz")]

# ================================================================ tiered lamp
def petal_plan(n, Ro, h, c, y, k=8, off=0, tip=.21, **q):
    """Flat outline of k round lobes, each drawn out into a narrow pointed lip (k/2 crossed pointed ovals)."""
    kids = [cyl("disc", [0, 0, 0], r4(Ro*.76+off), h, c), grp("lobes", [cyl("lobe", [0, 0, 0], r4(Ro*.285+off), h, c, repeat=rad(k, r4(Ro*.565)))], blend=.02*Ro)]
    a, b = tip*Ro, Ro; Rc = (a*a+b*b)/(2*a)
    kids += [grp(f"lip{i}", [cyl("arc", R([a-Rc, 0, 0]), r4(Rc+off), h, c, **X)], rotate=[0, 360/k*i, 0], blend=Ro*.09) for i in range(k//2)]
    return grp(n, kids, at=R([0, y, 0]), **q)
def bird():
    """Cast peacock, 1.6 high in its own units, standing on y 0, looking along +z, the closed train swept up behind it."""
    C, G, D, E = BR, DARK, BR_D, BR_L; s_ = lambda n, pts, c=C, b=.03, **k: spl(n, pts, c, b, **k)
    k = [ball("body", [0, .46, .02], [.52, .54, .80], C, rotate=[-18, 0, 0]), ball("breast", [0, .56, .27], [.44, .50, .40], C, blend=.10),
         s_("neck", [(0, .58, .30, .20), (0, .80, .44, .145), (0, 1.02, .43, .098), (0, 1.20, .36, .080), (0, 1.33, .38, .080)], C, .08), ball("head", [0, 1.36, .43], [.19, .20, .25], C, blend=.04),
         s_("beak", [(0, 1.355, .53, .055), (0, 1.335, .63, .038), (0, 1.285, .69, .016)], E, .01), ball("eye", [.085, 1.385, .47], [.05, .06, .06], E, **X)]
    for i, a in enumerate((-34, 0, 34)): k += [s_(f"plume{i}", [(0, 1.44, .41, .022), (0, 1.44+.13*cos(a), .40+.13*sin(a), .022)], C, 0), ball(f"plume_eye{i}", R([0, 1.44+.17*cos(a), .40+.17*sin(a)]), [.07, .085, .085], E)]
    for i, (y, r, z) in enumerate(((.84, .140, .435), (.93, .118, .432), (1.01, .100, .427))): k.append(s_(f"collar{i}", [(r*sin(a), y+.02*cos(a), z+r*cos(a), .022) for a in range(0, 361, 45)], E if i % 2 else D, 0))
    # wing: a cushion with long quills below and two rows of raised coverts
    wing = ball("w", [.215, .52, -.04], [.17, .40, .66], C, rotate=[-18, 6, 0]); wh = Hide([wing]); v = side(1); c_, n_ = cos(18), sin(18)
    pt = lambda a, b: (-.04-a*c_-b*n_, .52-a*n_+b*c_)          # a: backwards along the wing, b: up across it
    k.append(grp("Wing", [wing]+[groove(f"quill{i}", wh, v, [pt(.04, b), pt(.16, b*.85), pt(.29, b*.35)], .020, G, .022) for i, b in enumerate((.09, .0, -.09))], **X))
    rays, ups = [], []
    for a, bs in ((.02, (-.10, -.02, .06)), (-.09, (-.13, -.05, .03, .11)), (-.19, (-.08, 0, .08))):
        for b in bs: rays.append(v(*pt(a, b))); ups.append(V(0, n_, c_))
    k += plates("covert", wh, rays, ups, .11, .14, .05, E, 16, .004, **X)
    # train: a core and long feathers that sweep back and up and roll over at the top, each with an eye
    path = [V(0, .42, -.25), V(0, .46, -.50), V(0, .72, -.68), V(0, 1.02, -.66), V(0, 1.27, -.56)]
    k.append(s_("train", [(*p, r) for p, r in zip(path, (.22, .20, .16, .13, .06))], C, .10))
    for j, (x, l, z) in enumerate(((0, 1.0, .0), (.085, .97, .02), (.16, .86, .05), (.20, .70, .08))):
        q = [(x*(.5+.5*i/4), p[1]*l+.42*(1-l), p[2]-r-.005+z*i/4, .045) for i, (p, r) in enumerate(zip(path, (.18, .19, .14, .10, .05)))]
        k.append(s_(f"feather{j}", q, E if j % 2 else C, .006, **(X if x else {})))
        e = V(*q[-1][:3])+V(0, .06, .01); k.append(grp(f"eye{j}", [ball("vane", [0, 0, 0], [.17, .22, .13], C), ball("sink", [0, .01, -.065], [.105, .14, .05], G, mode="sub"), ball("pupil", [0, .0, -.05], [.06, .085, .05], E)], at=R(e), rotate=[14, 0, 0], **(X if x else {})))
        if x < .12: k.append(ball(f"front_eye{j}", R(e+V(0, 0, .055)), [.09, .13, .05], E, **(X if x else {})))
    k += [s_("leg", [(.11, .30, .05, .06), (.12, .05, .08, .045)], D, .02, **X), *[s_(f"toe{i}", [(.12, .05, .08, .04), (.12+dx, .035, .08+dz, .03)], D, .01, **X) for i, (dx, dz) in enumerate(((-.05, .15), (.05, .15), (0, -.12)))]]
    return k
@design("lighting/lamp_tiers")
def lamp_tiers():
    C, G, D, E = BR, BR_IN, BR_D, BR_L; b, w, so = [], [], {}
    b.append(trn("base", [(.150, 0), (.156, .006), (.158, .016), (.150, .024), (.134, .032), (.130, .042), (.134, .052), (.148, .060), (.155, .068), (.155, .078), (.146, .082), (.134, .078), (.112, .080), (.092, .090), (.072, .108), (.054, .132), (.041, .158), (.034, .182), (.032, .205)], C))
    b += [hoop("base_lip", .0135, .1505, .018, C, round=1), hoop("base_lip2", .071, .1485, .017, C, round=1)]
    b += [hoop("base_line", .078, .108, .007, E), hoop("cone_line", .120, .0635, .006, E), hoop("cone_line2", .1295, .0565, .005, D)]
    st = [(.027, .20), (.027, .75)]; b.append(trn("stem", [(.0135, .19), (.0135, .755)], C))
    def knots(y0, y1, n):         # turned beads between two dishes: a big ball in the middle, rings above and below
        ym = (y0+y1)/2; h = y1-y0; o = [ball(f"bulb{n}", R([0, ym, 0]), R([.054, .048, .054]), C)]
        for i, (d, r, t) in enumerate(((.030, .029, .011), (.042, .021, .008), (.056, .026, .010))):
            for s in (1, -1): o.append(cyl(f"ring{n}{i}{s}", R([0, ym+s*d, 0]), r, t, E if i != 1 else D, round=.5))
        return o
    tiers = [(.300, .235, 8), (.480, .192, 8), (.650, .152, 8)]
    b += knots(.318, .466, 0)+knots(.496, .638, 1)+[cyl("neck_ring", [0, .222, 0], .036, .016, E, round=.5), cyl("neck_ring2", [0, .240, 0], .027, .012, D, round=.5)]
    for t, (y, Ro, k) in enumerate(tiers):
        h = .024
        dish = grp(f"Dish{t}", [petal_plan("plan", Ro, .10, C, 0, k), trn("under", smooth([(.02, -.034), (Ro*.30, -.032), (Ro*.60, -.025), (Ro*.78, -.012), (Ro*.88, .003), (Ro*.965, .006)], 4)+[(Ro*.97, .022)], C, mode="intersect"),
                                grp("well", [petal_plan("w", Ro, .3, G, 0, k, off=-.0070), box("floor", [0, .504, 0], [1, 1, 1], G, mode="intersect")], mode="sub"), trn("line", [(Ro*.52, .0), (Ro*.52, .01)], D, mode="seam", blend=.0022)], at=[0, y, 0])
        b += [dish, trn(f"calyx{t}", [(.018, -.066), (.026, -.060), (.030, -.052), (.022, -.044), (.030, -.036), (.040, -.026), (.05, -.018)], C, y), ball(f"calyx_leaf{t}", R([0, y-.034, 0]), R([.026, .030, .018]), E, repeat=rad(8, r4(.040))),
              trn(f"boss{t}", [(.036, 0), (.034, .008), (.024, .014), (.020, .022), (.026, .028), (.022, .034), (.0135, .038)], E, y)]
        for i in range(k):
            a = 360/k*i; p, q = V(*at_(a, Ro*.70, y+.0065)), V(*at_(a, Ro*.97-.010, y+.0215))
            w += [rod(f"wick{t}{i}", p, q, .0042, "#e8ddc0", .6), ball(f"char{t}{i}", R(q-V(0, .001, 0)), .0115, "#3a3026")]
            if t == 0: so[f"flame_{i+1}"] = sock("fire", q+V(0, .005, 0), .012)
    b += [trn("top", [(.0135, .69), (.018, .694), (.026, .700), (.026, .706), (.017, .711), (.015, .718), (.024, .728), (.027, .736), (.021, .745), (.017, .749), (.026, .754), (.036, .760), (.036, .766), (.026, .771), (0, .773)], C)]
    b.append(grp("Peacock", bird(), at=[-.004, .768, 0], rotate=[0, 90, 0], size=.100, blend=0))
    about = ("Cast brass, .9 m high, taken apart by screws in the stem. Mass: one turned spool base that rises in a cone, a stem of turned balls and rings, three shallow dishes that get smaller upwards. "
             "Each dish: a turned bowl clipped to an outline of eight pointed petals (four crossed pointed ovals), its well cut with the same outline a rim's width smaller, so every petal is a spout; a cotton wick lies in each. "
             "Added: a calyx of eight leaves under each dish, and on top a cast peacock with a crest, cut wings and its closed train swept up. Unlit; the eight flames of the lowest ring are sockets.")
    return about, tags("oil_lamp", ["temple lamp", "tiered lamp", "brass lamp", "diya stand", "aarti lamp", "peacock lamp"], "ground", {"Brass": M("brass", "polished", hollow=True), "Cotton": M("cotton")}, sockets=so, setting=["temple", "festival", "home"]), [L("Brass", b, .32, 1), L("Cotton", w, .9)]

# ================================================================ pierced lantern
def slab(n, y0, y1, ap, c, **k):
    """Six-sided plate, apothem ap, flat sides at 0, 60, 120 degrees from +z."""
    y = r4((y0+y1)/2); return grp(n, [box("a", [0, y, 0], R([4*ap, y1-y0, 2*ap]), c)]+[box(f"b{i}", [0, y, 0], R([4*ap, y1-y0+.01, 2*ap]), c, rotate=[0, 60*i, 0], mode="intersect") for i in (1, 2)], **k)
class Vault:
    """Six-sided dome: apothem n(y) = sqrt(Rd^2-(y-y0)^2)+o, three crossed vaults cut from each other."""
    def __init__(s, y0, y1, a0, a1): h = abs(y1-y0); d = a0-a1; s.y0 = y0; s.Rd = (h*h+d*d)/(2*d); s.o = a0-s.Rd
    def n(s, y): return math.sqrt(max(0, s.Rd**2-(y-s.y0)**2))+s.o
    def solid(s, n, c, off=0, **k):
        v = lambda i: [cyl("v", R([0, s.y0, s.o]), r4(s.Rd+off), .5, c, axis="x", mirror="z")]
        return grp(n, [grp("v0", v(0))]+[grp(f"v{i}", v(i), rotate=[0, 60*i, 0], mode="intersect") for i in (1, 2)], **k)
    def p(s, x, y, out=0): return (x, y, s.n(y)+out)
def spiral(x, y, r, a0, turns, hand=1, r1=.25, m=9):
    k = max(5, int(turns*m)); return [(x+r*(1-(1-r1)*i/k)*cos(a0+hand*360*turns*i/k), y+r*(1-(1-r1)*i/k)*sin(a0+hand*360*turns*i/k)) for i in range(k+1)]
@design("lighting/lantern_pierced")
def lantern_pierced():
    C, G, D, E = BR, DARK, BR_D, BR_L; A = .077; b, gl = [], []; F = 5
    def openwork(n, v, ylo, yhi, up_, wid):
        """Shell with its six gores sawn out and filled with scrollwork; up_: +1 dome, -1 bowl. ylo: the wide edge of the gore, yhi: the narrow one."""
        t30 = math.tan(math.radians(30)); y0, y1 = min(ylo, yhi), max(ylo, yhi)
        win = grp("window", [bx("w", -.2, .2, y0, y1, 0, .2, D), grp("edge", [box("half", [.5, .3, 0], [1, 2, 2], D)], at=R([-.0065/cos(30), 0, 0]), rotate=[0, 30, 0], mode="sub"), grp("edge2", [box("half", [-.5, .3, 0], [1, 2, 2], D)], at=R([.0065/cos(30), 0, 0]), rotate=[0, -30, 0], mode="sub")])
        shell = grp(n, [v.solid("outer", C), v.solid("inner", D, -.0055, mode="sub"), bx("cut", -.2, .2, min(v.y0, yhi+up_*.012), max(v.y0, yhi+up_*.012), -.2, .2, C, mode="intersect"), grp("gores", six("g", [win]), mode="sub")])
        q = lambda f, x: v.p(x, ylo+(yhi-ylo)*f, -.0022); H = abs(yhi-ylo); w = lambda f: v.n(ylo+(yhi-ylo)*f)*t30-.0065
        ln = lambda nm, pts, r=.0024, c=E, **k: spl(nm, [(*q(f, x), r) for x, f in pts], c, 0, **k)
        sc = lambda nm, x, f, r, a0, t, hand, **k: ln(nm, [(xx, max(-.03, ff/H)) for xx, ff in spiral(x, f*H, r, a0, t, hand)], **k)
        g = [ln("stem", [(0, -.02), (0, .25), (0, .5)]), sc("curl_low", w(.2)*.52, .23, .0125*wid, 180, 1.25, -1, **X), sc("curl_up", w(.55)*.50, .60, .0088*wid, 200, 1.2, -1, **X),
             ln("link", [(.001, .40), (w(.42)*.55, .435), (w(.42)*1.02, .42)], .0021, **X), ln("tip", [(0, .5), (.0055, .68), (0, .84), (0, 1.02)], .0021), ln("tip_l", [(0, .5), (-.0055, .68), (0, .84)], .0021),
             ball("sprig", R(q(.12, w(.12)*.93)), [.0045, .011, .0045], C, rotate=[0, 0, -20], **X), ball("sprig_in", R(q(.10, .0055)), [.0042, .010, .0045], C, rotate=[0, 0, -28], **X), ball("sprig_up", R(q(.80, w(.80)*.62)), [.0042, .011, .0045], C, rotate=[0, 0, 22], **X),
             ln("arch_line", [(w(.03)*.95, .02), (w(.3)*.98, .30), (w(.6)*.96, .60), (w(.82)*.9, .82), (.001, 1.0)], .0020, C, **X),
             ball("bud", R(q(.45, 0)), [.0095, .012, .008], C), ball("berry", R(q(.2, w(.2)*.52)), .0070, C, **X), ball("berry_up", R(q(.60, w(.55)*.50)), .0055, C, **X), ball("berry_top", R(q(.67, 0)), [.005, .007, .005], C)]
        rib = [(0, y, v.n(y)/cos(30)-.0005, .0042) for y in np.linspace(v.y0, yhi+up_*.008, 7)]
        return [shell]+six(n+"_scroll", [fine("s", g, F)])+six(n+"_rib", [fine("r", [spl("rib", rib, C)], F)], True)
    # y levels: finial 0-.047, bowl .105, foot plate .122, body .285, eave .31, dome .39, cap .43, ring
    dome, bowl = Vault(.312, .407, .080, .015), Vault(.108, .045, .072, .012)
    b += openwork("Dome", dome, .321, .392, 1, 1.18)+openwork("Bowl", bowl, .100, .060, -1, .85)
    b += [slab("foot_low", .100, .108, .083, D), slab("foot", .107, .117, .094, C), slab("foot_top", .116, .124, .086, E), slab("eave_low", .284, .291, .086, D), slab("eave", .290, .300, .098, C), slab("eave_top", .299, .307, .090, E), slab("eave_neck", .306, .315, .084, C)]
    b += [grp("hollow_eave", [cyl("c", [0, .30, 0], .062, .06, D)], mode="sub")]
    def arch(g, z0, z1, c, n, **k):          # cusped and pointed at both ends
        kids = [bx("mid", -.0265-g, .0265+g, .168, .240, z0, z1, c)]
        for s, y in ((1, .240), (-1, .168)):
            kids += [cyl(f"foil{s}", R([.0165, y, (z0+z1)/2]), r4(.0100+g), r4(z1-z0), c, axis="z", **X), cyl(f"head{s}", R([0, y+s*.0085, (z0+z1)/2]), r4(.0135+g), r4(z1-z0), c, axis="z"), box(f"tip{s}", R([0, y+s*.0195, (z0+z1)/2]), R([.014+1.4*g, .014+1.4*g, z1-z0]), c, rotate=[0, 0, 45])]
        return grp(n, kids, **k)
    leaf = lambda i, s: grp(f"leaf{i}", [ball("l", [.0292, .204+s*.058, A+.0005], [.0065, .0165, .004], E, rotate=[0, 0, s*30], **X), ball("l2", [.0195, .204+s*.0635, A+.0005], [.014, .006, .004], E, rotate=[0, 0, -s*14], **X)])
    panel = [bx("plate", -.044, .044, .122, .287, A-.006, A, C), arch(.0040, A-.004, A+.0025, E, "moulding"), arch(0, 0, .2, D, "arch", mode="sub"), leaf(0, 1), leaf(1, -1),
             grp("frieze", [box("dia", [0, .2768, A], [.0062, .0062, .03], G, rotate=[0, 0, 45])], repeat=lin(6, 1, 1, .0115, 0, 0), mode="sub"), grp("frieze_low", [box("dia", [0, .1312, A], [.0062, .0062, .03], G, rotate=[0, 0, 45])], repeat=lin(6, 1, 1, .0115, 0, 0), mode="sub"),
             bx("bead_up", -.042, .042, .2675, .2700, A-.002, A+.0022, E, .3), bx("bead_low", -.042, .042, .1380, .1405, A-.002, A+.0022, E, .3)]
    b += [grp("Panels", six("side", panel))]
    rc = A/cos(30)-.001
    b += six("post", [cyl("shaft", R([0, .204, rc]), .0052, .164, C), ball("knop", R([0, .204, rc]), [.0145, .012, .0145], E), cyl("ring_u", R([0, .262, rc]), .0068, .005, E, round=.6), cyl("ring_l", R([0, .146, rc]), .0068, .005, E, round=.6), ball("urna", R([0, .3105, rc+.012]), [.011, .013, .011], E)], True)
    b += [trn("cap", [(.034, .372), (.034, .377), (.026, .381), (.0215, .388), (.024, .392), (.024, .397), (.0165, .402), (.0165, .408), (.0135, .416), (.009, .422), (.0045, .428), (0, .429)], C, .015), trn("cap_ring", [(.027, .3885), (.029, .3905), (.029, .3935), (.027, .3955)], E, .015),
          fine("eyelet", [spl("eye", [(0, .4495+.0085*sin(a), .0085*cos(a), .0030) for a in range(0, 361, 45)], C)], F),
          trn("finial", [(0, 0), (.0035, .003), (.0065, .010), (.0050, .017), (.0040, .021), (.0100, .025), (.0115, .030), (.0095, .035), (.0070, .038), (.013, .042), (.020, .047), (.026, .053), (.026, .057)], C)]
    # inside: a floor plate with an oil cup and its wick
    b += [slab("floor", .112, .122, .075, D), trn("cup", [(.018, .120), (.013, .126), (.016, .134), (.021, .142), (.022, .150)], C), trn("cup_well", [(.010, .138), (.0185, .144), (.0195, .152)], G, mode="sub"), cyl("wick_tube", [0, .148, 0], .0045, .022, C)]
    b[-2] = grp("cup_cut", [trn("cup_well", [(.010, .138), (.0185, .144), (.0195, .156)], G)], mode="sub")
    for i in range(6): c = ("#d9922e", "#b5442f")[i % 2]; gl.append(grp(f"pane{i}", [bx("glass", -.036, .036, .136, .272, A-.0105, A-.0055, c)], rotate=[0, 60*i, 0]))
    rng = [fine("Ring", [spl("ring", [(.0225*sin(a), .4775+.0225*cos(a), 0, .0031) for a in range(0, 361, 30)], E)], F)]
    about = ("Six-sided hanging lantern of cast and sawn brass, .50 m high with its ring. Mass: a body of six plates between two moulded six-sided cornices, a dome above and a bowl below, each three vaults cut from each other so that six curved gores meet in ridges, hollow. "
             "Cut: every gore of dome and bowl is sawn out and filled with scrollwork that follows its curve; every side has an opening with cusped, pointed ends behind a raised edge, and rows of small diamonds. Added: ribs, corner posts with knops, amber and ruby panes behind the openings, turned cap and finial, a floor plate with an oil cup. The ring hangs in the eyelet and is a part. Unlit: the flame is a socket.")
    return about, tags("lantern", ["brass lantern", "hanging lantern", "pierced lantern", "mughal lantern", "moroccan lantern", "lamp"], "ceiling", {"Brass": M("brass", "polished"), "Glass": M("stained_glass"), "Brass_ring": M("brass", "polished")},
                       parts={"ring": {"layers": ["Brass_ring"], "joint": "hinge", "pivot": [0, .4495, 0], "axis": [1, 0, 0]}}, sockets={"flame": sock("fire", [0, .160, 0], .010)}, setting=["palace", "temple", "home"], style=["ornate"]), [L("Brass", b, .32, 1), L("Glass", gl, .2), L("Brass_ring", rng, .3, 1)]

# ================================================================ tabla
WD, WD_L, WD_D = "#6f4226", "#8a5630", "#4a2b18"
HIDE, HIDE_L, HIDE_D = "#d9c7a0", "#e8dcc0", "#b99f70"
@design("instruments/tabla")
def tabla():
    F = 4
    def drum(ctrl, x, pegs, spot):
        f = nspline(ctrl); y0, y1 = ctrl[0][0], ctrl[-1][0]; rt = ctrl[-1][1]; at = [x, 0, 0]
        ys = np.linspace(y0, y1, 20); w = [trn("shell", [(f(y), y) for y in ys], WD)]
        for i, y in enumerate((.60, .66)): yy = y0+(y1-y0)*y; w.append(ring(f"line{i}", yy-.002, yy+.002, f(yy)+.02, f(yy)-.002, WD_D, mode="sub"))
        yb = y0+(y1-y0)*(.40 if pegs else .52); w.append(hoop("belt", yb, f(yb), .007, WD_L)) if not pegs else None
        h = [trn("skin", [(rt+.001, y1-.006), (rt+.002, y1-.001), (rt-.001, y1+.0025), (rt-.006, y1+.0035), (0, y1+.0045)], HIDE_L), ring("border", y1-.001, y1+.0058, rt-.003, rt*.80, HIDE, round=.15),
             lathe("paste", R([spot[0], y1+.004, spot[1]]), [R(q) for q in ((rt*.45, 0), (rt*.44, .0018), (rt*.36, .0030), (0, .0040))], "#26262a"), ring("paste_ring", y1+.003, y1+.0062, rt*.37, rt*.345, "#3a3a40", at=R([spot[0], .0002, spot[1]])),
             hoop("braid_core", y1-.0065, rt+.0015, .011, HIDE_D), ball("braid", R([0, y1-.0065, 0]), [.0098, .0165, .0150], HIDE, rotate=[0, 0, 0], repeat=rad(int(rt*2*math.pi/.0135), r4(rt+.003))),
             hoop("ring_foot", y0+.016, f(y0+.016)+.002, .009, HIDE_D)]
        st, d = [], 360/32
        yt, yl = y1-.009, y0+.016
        for i in range(8):
            a0, a1 = (i*d, (i+1)*d) if i % 2 == 0 else ((i+1)*d, i*d); pts = []       # from the braid (even multiples) down to the foot ring
            for t in (0, .10, .25, .40, .50, .60, .75, .90, 1):
                y = yt+(yl-yt)*t; a = a0+(a1-a0)*t; e = .0035
                if pegs and abs(y-yb) < .001: y = yb
                if pegs: e += (.0145 if min(abs(a-22.5), abs(a-67.5)) < 10 else 0)*math.exp(-((y-yb)/.016)**2)
                pts.append((*[(f(y)+e)*q for q in (sin(a),)], y, (f(y)+e)*cos(a), .0034))
            st.append(spl(f"strap{i}", [(p[0], p[1], p[2], p[3]) for p in pts], HIDE if i % 2 else HIDE_L))
        h.append(grp("Straps", [fine("s", st, F)], **XZ))
        if pegs: w += [grp("pegs", [grp(f"p{i}", [cyl("peg", [0, 0, 0], .0085, .044, WD_L, axis="x", round=.25)], at=R([(f(yb)+.0065)*sin(a), yb, (f(yb)+.0065)*cos(a)]), rotate=[0, a, 0]) for i, a in enumerate((22.5, 67.5))], **XZ)]
        return [grp("Drum", w, at=at)], [grp("Head", h, at=at)]
    def cushion(x, Rr, r, c, k=16):
        pts = [(Rr*sin(a), r-.001, Rr*cos(a), r*(1.0 if i % 2 else .90)) for i, a in enumerate(np.linspace(0, 360, 2*k+1))]
        tie = grp("ties", [fine("t", [spl(f"tie{i}", [((Rr+r*.93*cos(b))*sin(a), r-.001+r*.93*sin(b), (Rr+r*.93*cos(b))*cos(a), .0030) for b in range(0, 361, 45)], HIDE_L) for i, a in enumerate((0, 22.5, 45, 67.5, 90))], F)], **XZ)
        return grp("Cushion", [spl("roll", pts, c), tie, box("floor", [0, -.05, 0], [1, .1, 1], c, mode="sub")], at=[x, 0, 0])
    b = drum([(.014, .060), (.040, .090), (.080, .114), (.130, .1245), (.180, .121), (.225, .109), (.262, .099)], -.112, False, (.014, -.012)); d = drum([(.014, .054), (.040, .075), (.075, .090), (.115, .0945), (.160, .088), (.205, .077), (.250, .070)], .118, True, (0, 0))
    cl = [cushion(-.112, .096, .0275, "#a83c30"), cushion(.118, .0805, .0265, "#a83c30")]
    about = ("The pair on its ring cushions, .46 m wide. Mass: two turned wooden shells, the wide low bass drum on the left and the narrower treble drum, each one smooth profile. Heads: a stretched skin with a second ring of skin round its edge, a black spot of tuning paste (off centre on the bass drum), a plaited hide hoop. "
             "Lacing: one hide strap that zigzags sixteen times between the hoop and a ring at the foot and lies on the shell; on the treble drum it runs over eight turned tuning blocks. One quarter is built and folded by two mirrors. Cushions: stuffed cloth rolls pinched by cream ties. Both drums lift off.")
    ly = lambda: M("lumber", "polished", hollow=True)
    return about, tags("drum", ["tabla", "tabla pair", "hand drums", "indian drums", "bongos", "percussion"], "surface", {"Cloth": M("cotton"), "Wood_bass": ly(), "Hide_bass": M("rawhide"), "Wood_treble": ly(), "Hide_treble": M("rawhide")},
                       parts={"bass": {"layers": ["Wood_bass", "Hide_bass"], "joint": "loose"}, "treble": {"layers": ["Wood_treble", "Hide_treble"], "joint": "loose"}}, setting=["home", "palace", "theatre"]), [L("Cloth", cl, .9), L("Wood_bass", b[0], .45), L("Hide_bass", b[1], .75), L("Wood_treble", d[0], .45), L("Hide_treble", d[1], .75)]

# ================================================================ sitar
RW, RW_L, RW_D, IV, IV_D = "#8a3f26", "#a5532f", "#53241a", "#e6d8b8", "#c4b189"
@design("instruments/sitar")
def sitar():
    cy, R0 = .178, .172; yN, yT = .30, 1.222; hw = .041; zf = .0            # front of the soundboard and neck at z about 0; body behind it
    def tear(n, r, w, z0, z1, c, bl, top=.44, **k):       # outline of the face: a circle drawn out into the neck
        zm, d = (z0+z1)/2, z1-z0; return grp(n, [cyl("disc", R([0, cy, zm]), r4(r), r4(d), c, axis="z"), box("stem", R([0, (cy+top)/2, zm]), R([2*w, top-cy, d]), c, blend=bl), bx("flat", -1, 1, -1, 2, z0, z1, c, mode="intersect")], **k)
    bowl = [ball("gourd", [0, cy, -.020], [2*R0, 2*R0, .300], RW), box("root", [0, .36, -.036], [2*hw+.004, .24, .062], RW, round=.35, blend=.10), bx("face_cut", -1, 1, -1, 2, zf-.010, 1, RW, mode="sub")]
    # carved leaves where the neck grips the gourd: a skin 6 mm thicker, clipped to five leaf outlines seen from behind, ribs cut through it
    g = .012; tab = ((0, .265, .195, 0, .058), (.050, .282, .165, 20, .050), (.096, .292, .120, 40, .044)); m = lambda a: X if a else {}
    lv = [grp("Leaves", [ball("skin", [0, cy, -.020], [2*R0+g, 2*R0+g, .300+g], RW_L), box("skin_root", [0, .36, -.036], [2*hw+.004+g, .24, .062+g], RW_L, round=.35, blend=.10),
                         grp("outline", [ball(f"leaf{i}", R([a, y, -.10]), R([w, ln, .9]), RW_L, rotate=[0, 0, t], **m(a)) for i, (a, y, ln, t, w) in enumerate(tab)], mode="intersect"),
                         grp("ribs", [box(f"rib{i}", R([a, y+.006, -.2]), R([.0038, ln*.74, .4]), RW_D, rotate=[0, 0, t], **m(a)) for i, (a, y, ln, t, w) in enumerate(tab)], mode="sub"), bx("back", -1, 1, 0, 1, -.030, 1, RW_L, mode="sub")])]
    neck = [grp("Neck", [box("neck", R([0, (yN+yT)/2+.02, -.031]), R([2*hw, yT-yN-.04, .058]), RW, round=.12), cyl("round_back", R([0, (yN+yT)/2+.02, -.034]), .0405, r4(yT-yN-.04), RW), bx("front", -1, 1, 0, 2, -.004, 1, RW_D, mode="sub"),
                         bx("groove", -hw+.010, hw-.010, .432, 1.075, -.013, .1, RW_D, mode="sub"), bx("head_top", -.1, .1, yT-.045, yT+.1, -.2, .1, RW, mode="intersect") if 0 else bx("line", -1, 1, 1.0855, 1.0885, -1, 1, RW_D, mode="seam", blend=.002)]),
            grp("pegbox", [bx("slot", -.021, .021, 1.112, 1.186, -.036, .1, RW_D, .1)], mode="sub"),
            box("top_cap", R([0, yT-.003, -.032]), [.088, .014, .064], RW_L, round=.4), box("heel_ring", [0, .452, -.0325], [2*hw+.007, .012, .069], RW_L, round=.3)]
    neck[-1] = grp("heel", [neck[-1], bx("f", -1, 1, 0, 1, -.006, 1, RW_L, mode="sub")])
    # upper gourd, screwed on behind the neck
    gy, gz = 1.005, -.170
    gp = smooth([(.0, -.098), (.045, -.090), (.080, -.062), (.097, -.018), (.093, .026), (.070, .058), (.042, .074), (.031, .084)], 3)
    gourd = grp("Gourd", [lathe("g", [0, 0, 0], [R(q) for q in gp[:22]], RW_L), hoop("collar", .078, .034, .012, RW_D), hoop("collar2", .060, .066, .005, RW_D), hoop("band", -.018, .0965, .0045, RW_D), cyl("screw", [0, .098, 0], .021, .06, RW_D), cyl("button", [0, -.099, 0], .013, .010, IV, round=.6), hoop("button_ring", -.0935, .030, .004, RW_D)], at=[0, gy, gz], rotate=[90, 0, 0])
    wood = [grp("Bowl", bowl)]+lv+neck+[gourd]
    board = [tear("board", R0-.013, hw-.002, -.014, .000, "#9c4a2c", .07, .430), grp("belly", [ball("swell", [0, cy, -.001], [.27, .27, .017], "#9c4a2c")])]
    # carved sprays on the soundboard
    def zb(x, y): q = 1-((x)/.135)**2-((y-cy)/.135)**2; return -.001+.0085*math.sqrt(max(0, q)) if q > 0 else 0.
    zz = lambda x, y: max(.0005, zb(x, y))
    def spray(n, pts, tw, s=1, **k):
        c = curve([(x, y, 0, 0) for x, y in pts], 12)[:, :2]; o = [spl("stem", [(x, y, zz(x, y)+.0006, .0024) for x, y in c[::6]], IV_D)]; m = len(tw)
        for i, (t, sd) in enumerate(tw):
            j = min(len(c)-2, int(t*(len(c)-1))); p = c[j]; d = c[j+1]-c[j]; an = math.degrees(math.atan2(d[1], d[0]))+sd*48; e = p+V(cos(an), sin(an))*.0135*s; o.append(ball(f"leaf{i}", R([*e, zz(*e)+.0008]), R([.024*s, .0115*s, .006]), IV_D, rotate=[0, 0, an]))
        for i, t in enumerate((0, .5, 1)):
            p = c[int(t*(len(c)-1))]; o += [grp(f"flower{i}", [ball("petal", [0, 0, 0], [.0085, .0085, .006], IV, repeat=rad(5, .0068, "z")), ball("heart", [0, 0, .001], [.0065, .0065, .0075], "#c39a3c")], at=R([*p, zz(*p)+.0015]))]
        return fine(n, o, 5)
    tw = [(t, 1 if i % 2 else -1) for i, t in enumerate((.12, .22, .34, .42, .60, .68, .80, .90))]
    tu = [(.22, -1), (.42, 1), (.66, -1), (.80, 1)]
    ivory = [grp("binding", [tear("o", R0+.0015, hw+.003, -.016, -.0005, IV, .073, .440), tear("i", R0-.010, hw-.0045, -.1, .1, IV, .066, .60, mode="sub")]),
             bx("throat", -hw+.004, hw-.004, .405, .437, -.012, .0030, IV, .1), grp("edges", [bx("edge", hw-.0085, hw+.0015, .432, 1.215, -.010, .0045, IV, .15)], **X), bx("top_edge", -hw, hw, 1.205, 1.2155, -.010, .0035, IV, .1),
             bx("nut", -.036, .036, 1.076, 1.088, -.012, .0165, IV, .15), bx("nut2", -.036, .036, 1.0955, 1.103, -.012, .010, IV, .2),
             grp("Bridge", [box("top", [0, 0, .0235], [.084, .028, .0055], IV, round=.25), box("leg", [.027, 0, .012], [.014, .022, .022], IV_D, round=.1, **X)], at=[0, .132, .004], rotate=[-3, 0, 0]), box("small_bridge", [0, .192, .0125], [.044, .012, .012], IV, round=.3),
             spray("spray_low", [(.040, .058), (.082, .080), (.108, .120), (.116, .165)], tw), spray("spray_low_l", [(-.116, .165), (-.108, .120), (-.082, .080), (-.040, .058)], tw), spray("spray_up", [(-.090, .222), (-.066, .252), (-.036, .272)], tu, .9), spray("spray_up_r", [(.036, .272), (.066, .252), (.090, .222)], tu, .9)]
    # arched frets: each a brass rod bent over the neck, tied down at its ends
    frets = [(.468+.605*(1-2**(-i/9.5))/(1-2**(-18/9.5))) for i in range(19)]; frets = [1.541-y for y in frets]
    fr = [spl("rod", [(x, 0, .0025+.0115*(1-(x/.039)**4), .0028) for x in np.linspace(-.039, .039, 7)], "#d0ae5e")]
    brass = [grp(f"fret{i}", [fine("r", fr, 4)], at=R([0, y, 0])) for i, y in enumerate(frets)]
    brass += [grp("Tailpiece", [box("plate", [0, .040, .003], [.046, .046, .008], BR, round=.2), box("lip", [0, .014, -.012], [.040, .016, .044], BR, round=.3), cyl("pin", [-.0165, .052, .009], .0030, .010, BR_L, axis="z", round=.5, repeat=lin(1, 1, 1, 0, 0, 0)), ball("knob", [0, .006, -.034], [.018, .018, .016], BR_L)])]
    brass[-1]["children"][2] = grp("pins", [cyl("pin", [0, .052, .0085], .0028, .010, BR_L, axis="z", round=.5)], repeat=lin(5, 1, 1, .0085, 0, 0))
    xs = [-.022, -.011, 0, .011, .022]; steel = []
    for i, x in enumerate(xs):
        q = [(x*.77, .052, .0125), (x, .132, .0310), (x*.95, 1.082, .0175), (x*.8, 1.0995, .0110), (x*.55, 1.125+.014*i, -.014)]
        steel += [rod(f"string{i}{j}", a, b, .0016, "#cfd2d4", 1) for j, (a, b) in enumerate(zip(q, q[1:]))]
    # pegs: turned, two rows at the head, a file of small ones down the left side for the under-strings
    def peg(n, at, rt, s=1.0): return grp(n, [lathe("p", [0, 0, 0], [R((a*s, b*s)) for a, b in ((.0045, -.050), (.0055, 0), (.0062, .012), (.0100, .016), (.0062, .020), (.0062, .024), (.0125, .030), (.0168, .038), (.0165, .046), (.0105, .053), (.0050, .057), (.0045, .061), (0, .0635))], RW_D)], at=R(at), rotate=rt)
    wood += [peg("peg_l0", (-.040, 1.130, -.026), [0, 0, 90]), peg("peg_l1", (-.040, 1.172, -.026), [0, 0, 90]), peg("peg_r0", (.040, 1.122, -.026), [0, 0, -90]), peg("peg_r1", (.040, 1.164, -.026), [0, 0, -90]), peg("peg_f0", (0, 1.198, -.002), [90, 0, 0], .85)]
    ys = [.520+.0775*i for i in range(8)]; wood += [peg(f"tarab{i}", (-.040, y, -.024), [0, 0, 90], .72) for i, y in enumerate(ys)]
    about = ("Sitar, 1.23 m, built standing on its body with the strings to the front. Mass: a gourd body blended into the root of a long hollow neck with a rounded back, cut flat in front for a thin soundboard; the outline of board and binding is a circle drawn out into the neck. A second, smaller gourd is screwed on behind the upper neck. "
             "Added: ivory-coloured binding, broad bridge and small bridge, two nuts; nineteen brass frets arched over the neck, closer together towards the body; five steel strings from the tailpiece over bridge and nut into the peg box; five turned tuning pegs and eight small ones down the side; carved leaves over the neck joint, flower sprays on the board.")
    return about, tags("sitar", ["indian lute", "string instrument", "indian guitar", "lute", "musical instrument"], "held", {"Wood": M("lumber", "polished", hollow=True), "Wood_board": M("lumber", "polished"), "Bone": M("bone", "carved"), "Brass": M("brass", "polished"), "Steel": M("steel")}, setting=["palace", "home", "theatre"]), [L("Wood", wood, .35), L("Wood_board", board, .35), L("Bone", ivory, .5), L("Brass", brass, .3, 1), L("Steel", steel, .3, 1)]

# ================================================================ royal parasol
@design("decor/parasol_royal")
def parasol_royal():
    C, G, D, E = BR, DARK, BR_D, BR_L; R0, Y0, H = .78, 1.50, .565
    fr = lambda y: R0*max(0., 1-(max(0, y-Y0)/H)**2.15)**.5
    ys = [1.44, 1.50]+[Y0+H*q for q in (.10, .20, .30, .40, .50, .59, .67, .74, .80, .85, .89, .925, .955, .98)]
    def nrm(a, y): e = .004; sl = (fr(y+e)-fr(y-e))/(2*e); n = V(1, -sl)/math.hypot(1, sl); return V(n[0]*sin(a), n[1], n[0]*cos(a))
    P = lambda a, y, off=0.: V(fr(y)*sin(a), y, fr(y)*cos(a))+nrm(a, y)*off
    hem = lambda u: 1.12+math.sqrt(.43**2-(R0*sin(15*u))**2)            # u -1..1 across a gore
    scal = lambda n, dy, c: grp(n, [grp(f"c{a}", [cyl("arch", R([0, 1.12+dy, .75]), .43, .9, c, axis="z")], rotate=[0, a, 0], **XZ) for a in (15, 45, 75)], mode="sub")
    def shell(n, o1, o2, c, dy, ci): pr = lambda o: [(max(.001, fr(y)-o), y-(o*.9 if y > 1.6 else 0)) for y in ys]; return grp(n, [trn("out", pr(o1), c), trn("in", [(pr(o2)[0][0], 1.40)]+pr(o2)[1:], ci, mode="sub"), scal("scallops", dy, c)])
    can = [shell("Shell", 0, .014, C, 0, BR_IN)]
    q = lambda n, pts, c, r, off=.2, **k: spl(n, [(*P(a, y, r_*off), r_) for (a, y), r_ in zip(pts, r if isinstance(r, (list, tuple)) else [r]*len(pts))], c, 0, **k)
    # one quarter: ribs at 0, 30, 60, 90 and three gores between them
    can.append(grp("Ribs", [q(f"rib{a}", [(a, y) for y in (1.505, 1.56, 1.65, 1.75, 1.85, 1.93, 1.99, 2.03, 2.055)], E, .0125, .35) for a in (0, 30, 60, 90)], **XZ))
    trim, mot = [], []
    for i, a0 in enumerate((15, 45, 75)):
        U = np.linspace(-1, 1, 9); w = lambda y: 15*1.0
        trim += [q(f"hem{i}", [(a0+15*u, hem(u)+.006) for u in U], E, .0125, .1), q(f"line{i}", [(a0+14.4*u, hem(u)*.72+1.549*.28+.082) for u in U], E, .0085, .2)]
        for j, u in enumerate((-.80, -.40, 0, .40, .80)):
            y = hem(u)*.86+1.549*.14+.047; a = a0+14.6*u; trim.append(ball(f"lozenge{i}{j}", R(P(a, y)), R([.062, .036, .020]), D if j % 2 else E, rotate=frame(nrm(a, y), (0, 1, 0))))
        m = lambda n, pts, c, r, **k: [q(f"{n}{i}{'lr'[s > 0]}", [(a0+s*x, y) for x, y in pts], c, r, .25, **k) for s in (1, -1)]
        mot += [q(f"stem{i}", [(a0, y) for y in (1.655, 1.70, 1.745)], E, .010)]
        mot += m("drop", [(0, 1.735), (4.3, 1.765), (5.6, 1.812), (4.0, 1.862), (0, 1.918)], E, .0095)
        mot += m("scroll", [(0, 1.668), (4.5, 1.660), (8.7, 1.682), (9.6, 1.720), (7.4, 1.738), (5.9, 1.718), (7.2, 1.704)], C, [.010, .012, .012, .011, .010, .0095, .0095])
        mot += m("arch", [(8.6, 1.755), (10.6, 1.80), (10.4, 1.86), (8.5, 1.915), (0, 1.978)], D, .0075)
        for j, (x, y, wd, h, t) in enumerate(((0, 1.800, .050, .085, 0), (3.0, 1.700, .030, .058, 32), (-3.0, 1.700, .030, .058, -32), (0, 1.946, .026, .040, 0))): mot.append(ball(f"leaf{i}{j}", R(P(a0+x, y)), R([wd, h, .022]), D if j == 0 else E, rotate=frame(nrm(a0+x, y), (-sin(t)*cos(a0), 1, sin(t)*sin(a0)))))
    can += [grp("Trim", trim, **XZ), grp("Motifs", mot, **XZ)]
    bell = lambda s: [R((a*s, b*s)) for a, b in ((.006, -.122), (.012, -.118), (.012, -.108), (.006, -.102), (.030, -.098), (.0345, -.092), (.031, -.080), (.026, -.066), (.022, -.052), (.013, -.043), (.006, -.040), (.006, -.032), (.013, -.026), (.014, -.018), (.008, -.010), (.0065, .006))]
    can.append(grp("Bells", [lathe(f"bell_big{a}", at_(a, R0-.004, 1.502), bell(1.05), E) for a in (0, 30, 60, 90)]+[lathe(f"bell_small{a}", at_(a, R0-.007, 1.549), bell(.72), C) for a in (15, 45, 75)], **XZ))
    can = [grp("Canopy", can, rotate=[0, 15, 0])]
    fin = [trn("finial", [(.120, 2.030), (.125, 2.042), (.118, 2.058), (.095, 2.070), (.060, 2.080), (.040, 2.096), (.036, 2.110), (.052, 2.120), (.062, 2.134), (.060, 2.150), (.042, 2.164), (.028, 2.172), (.028, 2.182), (.044, 2.192), (.046, 2.204), (.030, 2.216), (.034, 2.232), (.034, 2.252), (.024, 2.300), (.013, 2.350), (0, 2.400)], E), ball("finial_leaf", [0, 2.056, 0], [.040, .040, .062], C, repeat=rad(16, .108))]
    pole = [cyl("pole", [0, 1.08, 0], .0270, 1.96, C), grp("flutes", [cyl("fl", [0, 1.08, 0], .0052, 1.7, D, repeat=rad(8, .0285))], mode="sub")]
    for i, y in enumerate((.42, .92, 1.33)): pole += [trn(f"knop{i}", [(.027, -.062), (.036, -.056), (.036, -.048), (.030, -.042), (.036, -.030), (.049, -.012), (.051, 0), (.049, .012), (.036, .030), (.030, .042), (.036, .048), (.036, .056), (.027, .062)], E, y), ball(f"knop_rib{i}", [0, y, 0], [.014, .052, .016], D, repeat=rad(12, .046))]
    foot = [trn("foot", [(.262, 0), (.272, .010), (.274, .024), (.266, .036), (.250, .042), (.243, .050), (.243, .058), (.225, .070), (.190, .080), (.150, .094), (.112, .114), (.080, .142), (.058, .176), (.046, .214), (.042, .250), (.050, .262), (.054, .274), (.048, .286), (.036, .294), (.028, .300)], C), hoop("foot_roll", .022, .264, .030, E, round=1), hoop("foot_line", .144, .080, .010, E),
            grp("Petals", [grp(f"petal{i}", [grp("t", [ball("p", [0, 0, 0], [.078, .032, .150], E if i % 2 == 0 else C), box("rib", [0, .016, .004], [.006, .010, .100], D, mode="sub")], at=R([0, .083-(i % 2)*.003, .172]), rotate=[23, 0, 0])], rotate=[0, 22.5*i, 0]) for i in range(5)], **XZ)]
    under = [trn("runner", [(.028, 1.66), (.044, 1.668), (.050, 1.685), (.044, 1.702), (.060, 1.712), (.060, 1.728), (.036, 1.740), (.028, 1.75)], C), grp("struts", [rod(f"strut{a}", (.05*sin(a), 1.720, .05*cos(a)), P(a, 1.79, -.032), .0125, D, .5) for a in (0, 30, 60, 90)]+[spl(f"spoke{a}", [(*P(a, y, -.028), .0120) for y in (1.53, 1.62, 1.74, 1.86, 1.95, 2.01)]+[(.03*sin(a), 2.035, .03*cos(a), .0120)], C, 0) for a in (0, 30, 60, 90)], **XZ)]
    under = [grp("Under", under, rotate=[0, 15, 0])]
    lining = [grp("Lining", [shell("lining", .0125, .0225, "#8e2b2c", .012, "#a5383a")], rotate=[0, 15, 0])]
    about = ("Processional parasol of gilt brass on a pole with a foot, 2.4 m high, the canopy 1.57 m wide. Mass: a turned dome, hollow, its hem cut by twelve arches into scallops; a turned finial; a fluted pole with three knops; a stepped round foot with a ring of petals. "
             "Repeats: twelve ribs that end in the points of the hem, twelve gores with an embossed palmette, scrolls and a border of lozenges that follow the dome (one quarter built, folded by two mirrors), bells on every point and arch. Inside: a crimson silk lining, twelve spokes and struts from a runner on the pole.")
    return about, tags("parasol", ["royal umbrella", "chhatra", "ceremonial parasol", "umbrella", "sunshade", "canopy"], "ground", {"Brass": M("brass", "gilded", hollow=True), "Silk": M("silk")}, setting=["palace", "temple", "festival"], style=["ornate"]), [L("Brass", can+fin+pole+foot+under, .32, 1), L("Silk", lining, .7)]

# ================================================================ sword in its sheath
class Turned:
    """Points and normals on a turned body r = f(y)."""
    def __init__(s, f): s.f = f
    def n(s, a, y, e=.002): sl = (s.f(y+e)-s.f(y-e))/(2*e); n = V(1, -sl)/math.hypot(1, sl); return V(n[0]*sin(a), n[1], n[0]*cos(a))
    def p(s, a, y, off=0.): r = s.f(y); return V(r*sin(a), y, r*cos(a))+s.n(a, y)*off
    def line(s, n, pts, r, c, off=.2, **k): rs = r if isinstance(r, (list, tuple)) else [r]*len(pts); return spl(n, [(*s.p(a, y, q*off), q) for (a, y), q in zip(pts, rs)], c, 0, **k)
    def leaf(s, n, a, y, w, h, t, c, turn=0, **k): return ball(n, R(s.p(a, y)), R([w, h, t]), c, rotate=frame(s.n(a, y), (sin(turn)*cos(a), cos(turn), -sin(turn)*sin(a))), **k)
@design("arms/talwar")
def talwar():
    C, G, D, E = BR, DARK, BR_D, BR_L; LE, LE_D, LE_L = "#54283a", "#34161f", "#6b3547"; Rc = 2.4; yh = .772; yq = yh+.014; F = 4
    arc = lambda y0, y1, dx, r, m=9: [(xc(y)+(dx-(.004 if dx > 0 else -.004 if dx < 0 else 0)*max(0, (yh-y)/yh)**1.5)*cos(lean(y)), y+dx*sin(lean(y)), 0, r) for y in np.linspace(y1, y0, m)]
    def sweep(n, w, t, c, y0, y1, **k):
        """Flat section with round edges (half width w, half thickness t) swept along the blade's arc: three tubes melted together; a little narrower towards the point."""
        return grp(n, [spl(f"tube{i}", arc(y0-.05, y1+.05, dx, t-.0016), c, 0 if i == 0 else .008) for i, dx in enumerate((0, w-t, t-w))]+[bx("cut", -.2, .4, y0, y1, -.1, .1, c, mode="intersect")], **k)
    xc = lambda y: Rc-math.sqrt(Rc*Rc-(yh-y)**2); lean = lambda y: math.degrees(math.asin((yh-y)/Rc)); w0, t0 = .0285, .0125
    def on(n, y, kids, **k): return grp(n, kids, at=R([xc(y), y, 0]), rotate=[0, 0, r4(lean(y))], **k)
    hollow = grp("slot", [spl("s", arc(.052, yh+.05, 0, .0200), LE_D), box("thin", [.1, .4, 0], [1, 2, .0094], LE_D, mode="intersect")], mode="sub")
    # sheath: stamped leather near the mouth, plain below
    lt = [grp("Sheath", [sweep("body", w0, t0, LE, .050, yh), hollow])]
    top = grp("Stamped", [sweep("skin", w0+.0012, t0+.0012, LE_L, .640, yh-.004), grp("quilting", [grp(f"d{s}", [box("line", [0, 0, 0], [.0022, .2, .1], LE_D)], at=[.004, .705, 0], rotate=[0, 0, 38*s], repeat=lin(9, 1, 1, .0175, 0, 0)) for s in (1, -1)], mode="seam", blend=.0012), hollow]); top["children"][1] = grp("quilting", [grp(f"d{s}", [grp("t", [box("line", [0, 0, 0], [.0016, .3, .1], LE_D)], at=R([.003+.021*i, .705, 0]), rotate=[0, 0, 40*s]) for i in range(-3, 4)]) for s in (1, -1)], mode="seam", blend=.0016)
    lt.append(top)
    b = []
    def band(n, y0, y1, o, c, **k): m = (y0+y1)/2; w = w0-.0038*((yh-m)/yh)**1.5; return grp(n, [box("b", R([xc(m), m, 0]), R([2*(w+o), y1-y0, 2*(t0+o)]), c, bevel=1, rotate=[0, 0, r4(lean(m))]), hollow], **k)
    b += [band("mouth", yh-.012, yh+.001, .0026, C), band("mouth_edge", yh-.0045, yh-.0005, .0040, E)]
    for i, y in enumerate((.632, .420)):
        b += [band(f"band{i}", y-.017, y+.017, .0026, C), band(f"band_a{i}", y+.0135, y+.0185, .0044, E), band(f"band_b{i}", y-.0185, y-.0135, .0044, E),
              on(f"bosses{i}", y, [ball("boss", [0, 0, t0+.0028], [.012, .015, .0065], E, mirror="z"), ball("side", [.0145, 0, t0+.0016], [.0085, .011, .006], D, **XZ)]),
              on(f"lug{i}", y, [fine("l", [spl("lug", [(w0*.93-(i*.002)+.009*cos(a)*.8+.004, .009*sin(a), 0, .0028) for a in range(-150, 151, 50)], C)], F), fine("r", [spl("ring", [(w0+.0190-(i*.002)+.0115*cos(a), -.0060, .0115*sin(a), .0024) for a in range(0, 361, 40)], E)], F)])]
    # chape: cap over the point with a cusped upper edge and a button
    ch = band("chape", .020, .118, .0026, C); yc = .118
    b += [grp("Chape", [ch, *[on(f"cusp{s}", yc, [cyl("c", [s*.0185, .003, 0], .0165, .1, C, axis="z")], mode="sub") for s in (1, -1)]]), on("chape_line", .062, [grp("t", [ball("leaf", [0, .012, t0+.0026], [.010, .044, .0055], E), ball("leaf2", [.0095, -.006, t0+.0022], [.007, .026, .005], D, rotate=[0, 0, -16], **X)], mirror="z")]), band("chape_ring", .026, .032, .0045, E),
          on("foot", .0225, [ball("cap", [0, .001, 0], [.0515, .030, .0285], C), ball("button", [0, -.0165, 0], [.0125, .014, .0125], E)])]
    # sword: hilt cast in one piece, blade in the sheath
    star = lambda n, g, z, c, **k: grp(n, [box("b", R([0, -.006, 0]), R([.080-2*g, .096-3*g, z]), c), *[cyl(f"u{i}", R([sx, sy, 0]), r4(r+g), .2, c, axis="z", mode="sub", **X) for i, (sx, sy, r) in enumerate(((.043, .041, .036), (.0485, -.047, .0415)))]], **k)
    gd = [star("plate", 0, .0390, C), grp("field", [star("f", .0032, .02, D)], at=[0, 0, .0285], mode="sub", mirror="z"), grp("ridges", [grp("t", [ball("rise_v", [0, -.006, 0], [.0085, .084, .0085], E), ball("rise_h", [0, 0, 0], [.056, .0080, .0085], E)], at=[0, 0, .0178])], mirror="z"),
          grp("flower", [ball("petal", [0, 0, .0200], [.0072, .0072, .0055], C, repeat=rad(8, .0074, "z")), ball("heart", [0, 0, .0210], [.0085, .0085, .0065], E)], mirror="z"),
          bx("throat", -.05, .05, -.2, yh-yq+.0006, -.0166, .0166, D, mode="sub"), bx("over", -.05, .05, .0135, .1, -.0140, .0140, D, mode="sub"),
          grp("quillon", [lathe("q", [0, 0, 0], [R(q) for q in ((.0085, .020), (.0070, .034), (.0062, .040), (.0085, .0425), (.0085, .0455), (.0065, .047), (.0095, .050), (.0112, .054), (.0100, .058), (.0060, .0615), (.0030, .064), (0, .0645))], C)], rotate=[0, 0, -90], mirror="x") if 0 else grp("quillons", [grp("t", [lathe("q", [0, 0, 0], [R(q) for q in ((.0085, .020), (.0070, .034), (.0062, .040), (.0085, .0425), (.0085, .0455), (.0065, .047), (.0095, .050), (.0112, .054), (.0100, .058), (.0060, .0615), (.0030, .064), (0, .0645))], C)], rotate=[0, 0, -90])], mirror="x")]
    hilt = [grp("Guard", gd, at=[0, yq, 0])]
    gf = nspline([(yq+.010, .0125), (yq+.030, .0118), (yq+.045, .0145), (yq+.064, .0178), (yq+.082, .0150), (yq+.096, .0112), (yq+.110, .0118)]); T = Turned(gf)
    hilt += [trn("grip", [(gf(y), y) for y in np.linspace(yq+.010, yq+.110, 20)], C), *[hoop(f"grip_ring{i}", yq+y, gf(yq+y), .0036, E, round=1) for i, y in enumerate((.034, .040, .090, .096))]]
    for a in (0, 90): hilt.append(grp(f"medal{a}", [fine("m", [T.line("oval", [(a+34*sin(q), yq+.064+.0195*cos(q)) for q in range(0, 361, 30)], .0014, E, .1), T.leaf("bud", a, yq+.066, .0095, .017, .005, E), T.leaf("lf", a+14, yq+.055, .0055, .013, .004, D, 28), T.leaf("lf2", a-14, yq+.055, .0055, .013, .004, D, -28)], F)], **(dict(mirror="z") if a == 0 else X)))
    hilt.append(grp("Pommel", [trn("disc", [(.0118, -.012), (.0135, -.009), (.018, -.005), (.028, -.001), (.0365, .0025), (.0382, .0045), (.0375, .0065), (.0350, .0068), (.0300, .0052), (.0215, .0050), (.0165, .0068), (.0130, .0105), (.0085, .0130), (.0065, .0155), (.0065, .0180), (.0100, .0205), (.0105, .0235), (.0080, .0275), (.0040, .0325), (0, .0365)], C), hoop("rim", .0048, .0372, .0040, E, round=1), ball("petal", [0, .0058, 0], [.0078, .0052, .0112], E, repeat=rad(16, .0265))], at=R([0, yq+.117, 0]), rotate=[0, 0, 7]))
    hilt.append(fine("Bow", [spl("bow", [(-.0455, yq+.002, 0, .0040), (-.0560, yq+.018, 0, .0038), (-.0635, yq+.044, 0, .0036), (-.0610, yq+.074, 0, .0034), (-.0510, yq+.098, 0, .0032), (-.0465, yq+.114, 0, .0030), (-.0500, yq+.1265, 0, .0029), (-.0580, yq+.1275, 0, .0028), (-.0600, yq+.1205, 0, .0027), (-.0555, yq+.1175, 0, .0027)], E)], F))
    pts = [(xc(y)+dx, y, 0, w) for y, w, dx in ((yh+.030, .0180, 0), (.62, .0180, 0), (.46, .0178, 0), (.30, .0175, 0), (.19, .0165, .0005), (.12, .0130, .0025), (.085, .0100, .004))]
    bl = [grp("Blade", [spl("blade", pts, "#a4a9ae"), box("thin", [.1, .4, 0], [1, 2, .0062], "#a4a9ae", mode="intersect"), bx("top", -.1, .1, yh+.008, 1, -.1, .1, "#a4a9ae", mode="sub"), spl("fuller", [(x+.007, y, .0121, .0100) for x, y, _, r in pts[:5]], "#8b9096", mode="sub", mirror="z")])]
    about = ("Talwar in its sheath, .94 m, hilt up, broad face to the front. Sheath: one flat section with round edges swept along the blade's arc, narrower towards the point, hollowed by a slot of the blade's shape; plum leather, a stamped piece with crossed lines at the mouth. Brass on it: mouth band, two bands with a lug and a carrying ring, a chape with a cusped edge, leaf and button. "
             "Sword: a guard plate of four hollow sides with a sunk field, ridges and a blossom, its two langets astride the sheath; knobbed cross bars, a swelling grip with ovals, a tilted dished disc with petals and a bud, a hand guard that curls outwards. The curved steel blade stands in the slot. The sword with its hilt lifts out.")
    return about, tags("sword", ["talwar", "indian sword", "curved sword", "sabre", "scimitar", "sheathed sword"], "held", {"Leather": M("leather"), "Brass": M("brass", "polished"), "Brass_sword": M("brass", "polished"), "Steel_sword": M("steel", "polished")},
                       parts={"sword": {"layers": ["Brass_sword", "Steel_sword"], "joint": "loose"}}, setting=["palace", "battlefield"]), [L("Leather", lt, .5), L("Brass", b, .32, 1), L("Brass_sword", hilt, .3, 1), L("Steel_sword", bl, .25, 1)]

# ================================================================ ribbed mace
@design("arms/gada")
def gada():
    C, G, D, E = BR, DARK, BR_D, BR_L; yc, Rh, Hh = .672, .130, .127
    T = Turned(lambda y: Rh*math.sqrt(max(1e-4, 1-abs((y-yc)/Hh)**2.1))); F = 3
    ys = [yc+Hh*q for q in (-.965, -.93, -.88, -.81, -.72, -.60, -.45, -.28, -.10, .10, .28, .45, .60, .72, .81, .88, .93, .965)]
    head = [trn("ball", [(T.f(y), y) for y in ys], C)]; lev = [yc+Hh*q for q in (-.95, -.84, -.62, -.32, 0, .32, .62, .84, .95)]
    q = lambda grow: [(0, y) for y in lev]
    head.append(grp("Furrows", [T.line(f"cut{a}", [(a, y) for y in lev], [.010, .012, .0135, .0145, .015, .0145, .0135, .012, .010], D, .45) for a in (0, 45, 90)], mode="sub", **XZ))
    head.append(grp("Ribs", [T.line(f"rib{a}", [(a, y) for y in lev], [.0058, .0068, .0078, .0084, .0086, .0084, .0078, .0068, .0058], E, -.55) for a in (0, 45, 90)], **XZ))
    orn = []
    for i, a in enumerate((22.5, 67.5)):
        m = lambda n, pts, c, r, **k: [T.line(f"{n}{i}{'lr'[s > 0]}", [(a+s*x, yc+y) for x, y in pts], r, c, .15, **k) for s in (1, -1)]
        orn += [T.line(f"stem{i}", [(a, yc-.074), (a, yc-.040), (a, yc-.010)], .0036, E), *m("leafline", [(0, -.012), (6.5, .006), (7.5, .030), (4.5, .052), (0, .074)], E, .0036), *m("curl", [(0, -.066), (6, -.060), (10.5, -.040), (9.5, -.021), (6.0, -.023), (6.4, -.036)], C, [.0040, .0042, .0042, .0040, .0037, .0036]),
                T.leaf(f"bud{i}", a, yc+.022, .016, .040, .010, E), *[T.leaf(f"side{i}{s}", a+s*11.5, yc+.022, .010, .032, .008, D, s*16) for s in (1, -1)], *[T.leaf(f"low{i}{s}", a+s*4.4, yc-.046, .007, .020, .007, D, s*22) for s in (1, -1)], *[T.leaf(f"up{i}{s}", a+s*8.5, yc+.066, .008, .020, .007, D, -s*24) for s in (1, -1)], T.leaf(f"dot{i}", a, yc+.090, .009, .009, .008, E), T.leaf(f"dot_low{i}", a, yc-.090, .009, .009, .008, E)]
    head.append(grp("Ornament", [fine("o", orn, F)], **XZ)); head = [grp("Head", head, rotate=[0, 22.5, 0])]
    # collars below and above the head, spike
    fit = [trn("collar_low", [(.026, .468), (.034, .474), (.037, .482), (.034, .490), (.030, .496), (.031, .516), (.040, .526), (.056, .534), (.061, .541), (.058, .549), (.046, .554), (.046, .566)], C), hoop("collar_ring", .4820, .0345, .008, E, round=1), hoop("collar_ring2", .5415, .0585, .009, E, round=1), ball("collar_bead", [0, .506, 0], [.009, .016, .009], E, repeat=rad(16, .0305)),
           trn("collar_up", [(.046, .778), (.050, .790), (.064, .797), (.067, .803), (.062, .810), (.050, .815), (.045, .822), (.047, .828), (.042, .835), (.028, .842), (.021, .850), (.021, .856), (.027, .861)], C), hoop("up_ring", .8035, .0640, .009, E, round=1), hoop("up_ring2", .8275, .0445, .007, E, round=1), ball("up_leaf", [0, .7925, 0], [.0140, .0150, .0140], E, repeat=rad(20, .0600)),
           trn("spike", [(.022, .855), (.030, .861), (.0315, .867), (.0300, .873), (.0255, .888), (.0170, .908), (.0085, .928), (0, .946)], E), hoop("spike_ring", .8650, .0300, .0050, C, round=1)]
    # shaft: turned rod with bands; bud at the foot
    sh = [trn("shaft", [(.0195, .080), (.0190, .100), (.0185, .200), (.0190, .300), (.0205, .400), (.0230, .470)], C)]; rs = lambda y: .0185+max(0, y-.25)*.018
    for i, y in enumerate((.112, .124, .250, .262, .372, .384, .440, .452)): sh.append(hoop(f"band{i}", y, rs(y)+.0005, .0062, E, round=1))
    TS = Turned(rs)
    for k, (y0, y1, n) in enumerate(((.187, .100, 1), (.317, .095, 1))):
        o = [w for i in range(3) for y in (y0-.032+.032*i,) for w in (TS.leaf(f"dia{k}{i}", 0 if i % 2 else 45, y, .0125, .030, .0055, E if i == 1 else D), TS.leaf(f"dib{k}{i}", 90 if i % 2 else 45, y, .0125, .030, .0055, E if i == 1 else D))[:2 if i % 2 else 1]]
        sh.append(grp(f"Leaves{k}", o, **XZ))
    sh += [ball("dots", [0, .118, 0], [.0052, .0052, .0052], D, repeat=rad(14, .0188)), ball("neck_leaf", [0, .418, 0], [.0100, .036, .0070], E, repeat=rad(10, .0205)),
           trn("bud", [(0, 0), (.0070, .006), (.0150, .018), (.0235, .034), (.0275, .044), (.0265, .051), (.0200, .057), (.0175, .062), (.0215, .067), (.0290, .072), (.0300, .078), (.0265, .084), (.0195, .090)], C), hoop("bud_ring", .0760, .0285, .0060, E, round=1), ball("bud_leaf", [0, .030, 0], [.0125, .034, .0100], E, repeat=rad(8, .0195))]
    about = ("Brass mace, .95 m, head up. Mass: a turned slender shaft and a near round head, both one profile. Head: eight furrows cut from pole to pole, a raised rib standing in each; every gore between them carries a raised bud in a leaf-shaped line with scrolls and small leaves that lie on the curve (one quarter built, folded by two mirrors). "
             "Added: moulded collars with beads and a ring of leaves below and above, a turned spike, paired rings and raised leaves on the shaft, a leafed bud at the foot. Grip between the lower ring pairs.")
    return about, tags("mace", ["gada", "indian mace", "hanuman mace", "club", "war mace", "royal mace"], "held", {"Brass": M("brass", "polished", hollow=True)}, setting=["palace", "temple", "battlefield"], style=["ornate"]), [L("Brass", head+fit+sh, .32, 1)]

# ================================================================ door ring, elephant
@design("hardware/knocker_elephant")
def knocker_elephant():
    from he44 import elephant_head
    P = dict(C="#8f7038", G="#43320f", D="#765a28", E="#a98a4c"); C, G, D, E = P["C"], P["G"], P["D"], P["E"]
    # y 0 is the middle of the plate while building; back on z 0
    def star(n, g, z0, z1, c, cut=0, **k):         # eight-pointed outline: two squares and a disc, shoulders beside the four main points
        h = .0715-g; zc, d = (z0+z1)/2, z1-z0
        kids = [box("sq", R([0, 0, zc]), R([2*h, 2*h, d]), c), box("sq45", R([0, 0, zc]), R([2*h, 2*h, d]), c, rotate=[0, 0, 45]), cyl("disc", R([0, 0, zc]), r4(.0850-g), r4(d), c, axis="z"),
                *[grp(f"ogee{i}", [cyl("c", R([.0150, .0790, zc]), r4(.0112-g*.5), r4(d), c, axis="z", **X)], rotate=[0, 0, 90*i]) for i in range(4)]]
        return grp(n, kids, **k)
    pl = [grp("Plate", [star("rim", 0, 0, .0125, C), star("sunk", .0062, .0088, .05, G, mode="sub"), star("bead", .0100, .004, .0105, E), star("inner", .0128, .0080, .05, G, mode="sub")])]
    orn = []
    for i, a in enumerate((0, 45, 90, 135, 180)):         # a palmette in each point, mirrored in x
        k = X if i not in (0, 4) else {}
        orn.append(grp(f"palm{i}", [grp("t", [ball("bud", [0, .0775, .0085], [.0125, .0215, .0100], E), ball("cut", [0, .0770, .0135], [.0055, .0120, .0040], G, mode="sub"), *[ball(f"side{s}", R([s*.0105, .0690, .0082]), [.0075, .0190, .0080], C, rotate=[0, 0, -s*28]) for s in (1, -1)]], rotate=[0, 0, -a])], **k))
    for i, a in enumerate((22.5, 67.5, 112.5, 157.5)):
        r = [(.0125*(1-.72*t)*cos(200-430*t)*s, .0655+.0118*(1-.72*t)*sin(200-430*t), .0086, .0027) for s in (1,) for t in np.linspace(0, 1, 9)]
        orn.append(grp(f"scroll{i}", [grp("t", [fine("s", [spl("curl", r, C)], 4), ball("eye", [0, .0655, .0086], [.0060, .0060, .0070], E), ball("leaf", [.0, .0820, .0080], [.0065, .0090, .0070], D)][:2], rotate=[0, 0, -a])], **X))
    pl.append(grp("Relief", orn)); pl.append(cyl("disc", [0, 0, .010], .054, .012, D, axis="z", round=.2)); pl.append(cyl("disc_bead", [0, 0, .0148], .0025, .005, E, axis="z", round=.9, repeat=rad(36, .0515, "y")))
    # head: the carved elephant of the kit, bare, its skull sunk in the plate
    hs = .112; hd = elephant_head(P, ear_a=4, dress=False, tusk=.95, rings=13)
    F = Hide(hd[:8]); fr_ = lambda x, y: (V(x, y, 4.), V(0, 0, -1.))
    wr = [groove(f"wrinkle{i}", F, fr_, [(-w, y+.012), (0, y-.010), (w, y+.012)], .0085, G, .008) for i, (y, w) in enumerate(((.20, .10), (.145, .115), (.09, .12)))]+[groove("brow_line", F, fr_, [(.030, .33), (.045, .24), (.040, .16)], .009, G, .008, **X)]
    head = grp("Head", hd+wr, at=[0, .026, .034], size=hs); zr, yr, Rr = .0390, -.0500, .0745
    ry = yr-Rr+.0
    loop = grp("ring_way", [fine("w", [spl("way", [(Rr*sin(a), ry+Rr*cos(a), zr, .0125) for a in range(-60, 61, 15)], G)], 2)], mode="sub")
    lugs = [grp("Lug", [cyl("lug", [0, yr+.002, zr-.014], .0150, .046, D, axis="z", round=.2), loop])]
    body = grp("Body", [head, bx("back", -.2, .2, -.3, .3, -.2, .0, C, mode="sub"), loop])
    rivets = [grp("rivets", [ball("rivet", [.0585, .0585, .0100], [.0085, .0085, .0080], E)], mirror="x")] if 0 else []
    rg = [grp("Ring", [spl("ring", [(Rr*sin(a), ry+Rr*cos(a), zr, .0104) for a in range(0, 361, 24)], "#9a7a3e"),
                       ball("drop", R([0, ry-Rr-.001, zr]), [.040, .044, .040], E), *[grp(f"cuffs", [cyl("cuff", R([.0225, 0, 0]), .0140, .0065, C, axis="x", round=.5), cyl("cuff2", R([.0310, .0, 0]), .0128, .0050, D, axis="x", round=.5)], at=R([0, ry-Rr+.0025, zr]), mirror="x")]])]
    dy = -(ry-Rr-.023); mv = lambda n, k: [grp(n, k, at=R([0, dy, 0]))]
    about = ("Cast brass door ring, .29 m high, back flat on the wall. Mass: a plate whose outline is two crossed squares, a disc and small shoulders beside the main points, with a raised rim, a bead line and a sunk ground. Carved on it: a palmette in every main point, a scroll between them, a beaded disc. Out of it comes an elephant's head in the round: domed skull with cut wrinkles, lidded eyes, veined ears, ringed trunk that hangs down and curls, two tusks. "
             "Below the jaw, behind the trunk, a lug is bored for the ring; the ring is thick, with a ball between two pairs of cuffs, swings to the front and is a part of its own.")
    M_ = lambda: M("brass", "polished", condition=["tarnished"])
    return about, tags("door_knocker", ["elephant door knocker", "door ring", "elephant knocker", "door handle", "temple door ring"], "wall", {"Brass": M_(), "Brass_ring": M_()}, parts={"ring": {"layers": ["Brass_ring"], "joint": "hinge", "pivot": R([0, ry+Rr+dy, zr]), "axis": [1, 0, 0]}}, depicts="elephant", setting=["temple", "palace", "home"], style=["ornate"]), \
        [L("Brass", mv("Mount", pl+lugs+[body]), .38, 1), L("Brass_ring", mv("Ring_at", rg), .34, 1)]

# ================================================================ door ring, lion
@design("hardware/knocker_lion_indian")
def knocker_lion_indian():
    P = dict(C="#a07c3a", G="#4d3712", D="#87672d", E="#b8954e"); C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.01, **k: spl(n, pts, c, b, **k)
    # unit: half the width of the mane; the line of the eyes at y 0, back on z 0
    mass = [ball("skull", [0, .08, .12], [1.04, 1.02, .78], C), ball("forehead", [0, .24, .28], [.66, .44, .42], C, blend=.08), ball("cheek", [.27, -.16, .26], [.42, .60, .48], C, blend=.08, **X), ball("cheekbone", [.36, -.07, .33], [.24, .16, .24], C, blend=.08, **X),
            box("muzzle", [0, -.36, .42], [.46, .34, .56], C, round=.8, blend=.09), s_("bridge", [(0, .16, .40, .125), (0, .0, .52, .120), (0, -.14, .62, .118), (0, -.25, .68, .110)], C, .06), ball("pad", [.150, -.455, .60], [.33, .28, .34], C, blend=.03, **X)]
    F = Hide(mass); fr_ = lambda x, y: (V(x, y, 4.), V(0, 0, -1.)); ob = look([.2, -.1, .3], 32, 0)
    jaw = [ball("jaw", [0, -.775, .34], [.40, .24, .52], C), ball("chin", [0, -.80, .50], [.30, .20, .24], C, blend=.05), s_("lip_low", [(0, -.722, .605, .036), (.09, -.722, .580, .036), (.155, -.700, .510, .034), (.185, -.650, .40, .030)], D, .012, **X)]
    mouth = grp("mouth", [box("gape", [0, -.640, .52], [.40, .13, .56], G, round=.7), ball("throat", [0, -.64, .30], [.34, .17, .3], G)], mode="sub", blend=.012)
    f = [mouth, s_("tongue", [(0, -.705, .30, .070), (0, -.700, .46, .060), (0, -.690, .55, .030)], D, .01)]
    f += [s_("fang", [(.118, -.555, .660, .034), (.122, -.625, .665, .026), (.118, -.672, .650, .010)], E, 0, **X), s_("fang_low", [(.140, -.735, .565, .032), (.143, -.665, .580, .025), (.138, -.615, .575, .010)], E, 0, **X), *[ball(f"tooth{i}", [x, -.580, z], [.044, .055, .04], E, **X) for i, (x, z) in enumerate(((.024, .675), (.070, .672)))]]
    f += [ball("nose", [0, -.285, .755], [.27, .155, .15], C, blend=.02), ball("wing", [.098, -.292, .725], [.145, .130, .15], C, blend=.02, **X), ball("nostril", [.085, -.318, .795], [.088, .052, .08], G, mode="sub", blend=.008, rotate=[0, 0, 24], **X)]
    F2 = Hide(mass+f[-3:-1])
    f += [groove("philtrum", F2, fr_, [(0, -.365), (0, -.43), (0, -.52), (0, -.60)], .013, G, .022)]
    side_ = look([.15, -.45, .5], 42, 0); whisk = [groove(f"whisker{i}", F, side_, [(-.10, y), (.0, y+.012), (.11, y+.022), (.155, y+.035)], .0115, G, .014, **X) for i, y in enumerate((.062, .015, -.034))]
    f += whisk+[groove("muzzle_line", F, look([.25, -.2, .4], 35, 0), [(-.13, .10), (-.06, .0), (.02, -.10), (.05, -.22)], .015, G, .014, **X), groove("cheek_line", F, look([.3, -.2, .3], 42, 0), [(-.02, .07), (.04, -.03), (.06, -.15), (.03, -.27)], .015, G, .012, **X)]
    # eyes: a socket under a heavy brow, ball, two lids
    v = look([.265, .0, .3], 24, 0); (p,), (nn,) = F.hits([v(0, 0)]); fr = frame(nn, (0, 1, 0))
    f += [ball("socket", R(p+nn*.012), [.265, .150, .10], G, mode="sub", blend=.03, rotate=fr, **X),
          grp("Eye", [ball("eyeball", [0, 0, -.030], [.150, .120, .120], E), cyl("iris", [-.006, .0, .032], .034, .03, G, axis="z", mode="sub"), ball("pupil", [-.006, 0, .020], [.036, .036, .02], E),
                      s_("lid_up", [(-.112, -.022, -.006, .017), (-.058, .038, .024, .024), (.010, .052, .028, .025), (.075, .030, .010, .022), (.115, -.010, -.02, .015)], C, .008), s_("lid_low", [(-.112, -.024, -.006, .016), (-.050, -.050, .016, .019), (.020, -.054, .018, .019), (.080, -.034, .002, .017), (.115, -.010, -.02, .014)], C, .008)], at=R(p), rotate=fr, **X),
          lay("brow", F, fr_, [(.075, .075), (.120, .135), (.215, .150), (.330, .125), (.420, .055)], [.042, .064, .064, .050, .024], .008, C, .035, **X), *[groove(f"frown{i}", F, fr_, q, .014, G, .014, **X) for i, q in enumerate((((.040, .10), (.045, .19), (.085, .27)), ((.150, .235), (.215, .275), (.300, .265))))], groove("under_eye", F, look([.265, .0, .3], 24, 0), [(-.10, -.105), (.0, -.125), (.10, -.095)], .012, G, .010, **X)]
    ear = grp("ear", [ball("leaf", [0, .065, 0], [.35, .43, .18], C), ball("cup", [0, .055, .090], [.225, .300, .16], G, mode="sub"), *[s_(f"hair{i}", [(x, -.07, .045, .030), (x*1.25, .02, .045, .026), (x*.8, .10, .03, .010)], D, .004) for i, x in enumerate((-.035, .035))]], at=[.520, .360, .36], rotate=[-8, 20, -46], **X)
    # mane: tapering locks in three rows on a dark core, leaving the face along a radius and falling with gravity; every second one parted by a line
    core = [ball("core", [0, -.10, .02], [1.52, 1.66, .50], G), ball("core_low", [0, -.72, .08], [.92, .80, .46], G)]
    dr = lambda a: V(sin(a), cos(a), 0)
    def lk(n, a, sc, L, z0, z1, r, c, flip, line=False):
        ry = .56 if a < 90 else .66; q = V(.53*sin(a)*sc, -.08+ry*cos(a)*sc, z0); g = sin(a); k = X if a > 1 and a < 179 else {}
        dz = V(0, 0, (z1-z0)/3); p1 = q+dr(a+8*g)*L*.36+dz*.5; p2 = p1+dr(a+42*g+flip*10)*L*.36+dz; p3 = p2+dr(a+66*g-flip*20)*L*.32+dz; p4 = p3+dr(a+44*g-flip*46)*L*.18+dz*.5; pt = [q, p1, p2, p3, p4]; rr = [r*.34, r*.86, r*.95, r*.62, .012]; pt[0] = pt[0]-V(0, 0, r*.35)
        o = [spl(n, [(*w, t) for w, t in zip(pt, rr)], c, 0, **k)]
        if line: o.append(spl(n+"_line", [(*(w+V(0, 0, t*z)), .010) for w, t, z in zip(pt[:4], rr, (1.6, 1.0, .97, 1.45))], G, .004, mode="sub", **k))
        return o
    mane = []
    for row, (angs, sc, ln, z0, z1, r) in enumerate(((np.linspace(0, 180, 14), 1.16, .37, .25, .06, .084), (np.linspace(6, 174, 13), 1.05, .39, .36, .19, .078), (np.r_[0, 13, 26, 72, 84, 97, 110, 124, 139], .97, .36, .44, .32, .066))):
        for i, a in enumerate(angs):
            if row == 1 and 38 < a < 62: continue          # room for the ear
            low = max(0, (a-120)/60); mane += lk(f"lock{row}_{i}", float(a), sc, ln*(1+.16*low+.05*sin(i*140)), z0-.05*low*(row > 0), z1-.04*low, r*(1+.08*cos(i*100)), (C, D, E)[(i+row) % 3] if row else (D, C)[i % 2], 0 if a in (0, 180) else 1 if (i+row) % 2 else -1, True)
    beard = [q for i, (x, y, z, ln) in enumerate(((0, -.845, .50, .34), (.075, -.835, .485, .30), (.140, -.800, .43, .27), (.040, -.795, .575, .20), (.105, -.775, .540, .18))) for q in [s_(f"beard{i}", [(x, y, z, .040), (x*1.15, y-ln*.35, z-.015, .050), (x*1.05, y-ln*.70, z-.06, .036), (x*.75, y-ln, z-.10, .010)], (E, C, D)[i % 3], 0, **(X if x else {}))]]
    beard += [s_("beard_line", [(0, -.86, .556, .010), (0, -.98, .540, .010), (0, -1.10, .480, .010)], G, .003, mode="sub")]
    zr, Rr, rt = .47, .515, .068; ytop = -.648; yc = ytop-Rr; k_ = .1155; dy = (-(yc-Rr-.125))*k_
    way = grp("ring_way", [s_("way", [(Rr*sin(a), yc+Rr*cos(a), zr, rt+.012) for a in range(-75, 76, 15)], G)], mode="sub")
    back = bx("back", -3, 3, -3, 3, -3, 0, C, mode="sub")
    lion = grp("Lion", [grp("Mane", core+mane), ear, grp("Jaw", jaw+beard), grp("Face", mass+f), way, back], at=R([0, dy, 0]), size=k_)
    rg = grp("Ring", [s_("ring", [(Rr*sin(a), yc+Rr*cos(a), zr, rt) for a in range(0, 361, 24)], E, 0), ball("drop", [0, yc-Rr-.005, zr], [.25, .25, .25], C), *[grp("cuffs", [cyl("cuff", [.135, 0, 0], .092, .042, C, axis="x", round=.6)], at=R([0, yc-Rr+.010, zr]), **X)]], at=R([0, dy, 0]), size=k_)
    about = ("Cast brass door ring, .30 m high, back flat on the wall. Mass: the head of a lion in high relief: skull, brow, cheeks, broad nose bridge and two whisker pads blended as one, the lower jaw apart. Cut: open mouth, eye sockets, nostrils, whisker, cheek and frown lines that lie on the surface. "
             "Added: lidded eyes, brows, fangs, cupped ears, a beard. Mane: three rows of tapering locks, each parted by a line, that leave the face like rays and fall downwards; built on one side and mirrored. The ring lies in the jaws, in a channel cut to its shape, has a ball between cuffs, swings to the front and is a part of its own.")
    M_ = lambda: M("brass", "polished")
    return about, tags("door_knocker", ["lion door knocker", "door ring", "lion knocker", "door handle", "lion head"], "wall", {"Brass": M_(), "Brass_ring": M_()}, parts={"ring": {"layers": ["Brass_ring"], "joint": "hinge", "pivot": R([0, dy+ytop*k_, zr*k_]), "axis": [1, 0, 0]}}, depicts="lion", setting=["temple", "palace", "home"], style=["ornate"]), \
        [L("Brass", [lion], .36, 1), L("Brass_ring", [rg], .32, 1)]

# ================================================================ swing seat
@design("furniture/jhoola")
def jhoola():
    C, G, D, E = "#7a4a2c", "#3f2414", "#5f3820", "#96603a"; w, st, br, sb = [], [], [], []
    def turned_at(n, x, z, y0, y1, r, c, k=None):      # turned post: vase below, slender shaft, rings
        h = y1-y0; t = [(.78, 0), (.80, .03), (.55, .05), (.62, .075), (.95, .13), (1.0, .18), (.80, .25), (.52, .30), (.50, .32), (.72, .34), (.72, .36), (.52, .38), (.60, .50), (.60, .62), (.50, .70), (.72, .725), (.72, .745), (.50, .77), (.66, .84), (.90, .90), (.60, .95), (.80, 1)]
        return lathe(n, R([x, (y0+y1)/2, z]), [R((r*a, (b-.5)*h)) for a, b in t], c)
    def lotus(n, at, r, c, e, d=.02, k=8, **q): return grp(n, [cyl("disc", [0, 0, 0], r4(r), r4(d), c, axis="z", round=.2), ball("petal", [0, 0, r4(d*.5)], R([r*.50, r*.82, d*1.1]), e, repeat=rad(k, r4(r*.56), "z")), ball("heart", [0, 0, r4(d*.6)], R([r*.46, r*.46, d*1.4]), c)], at=R(at), **q)
    # ---- frame, one side built and mirrored: foot, legs, post, bracket
    px = 1.02; sd = [bx("foot", px-.065, px+.065, 0, .115, -.50, .50, C, .06), bx("foot_line", px+.050, px+.2, .038, .076, -.40, .40, G, 0, mode="sub"), bx("foot_line_in", px-.2, px-.050, .038, .076, -.40, .40, G, 0, mode="sub"), bx("foot_top", px-.052, px+.052, .11, .140, -.34, .34, E, .2),
                     *[cyl(f"foot_scroll{q}", R([px, .080, q*.500]), .080, .124, C, axis="x", round=.06) for q in (1, -1)], *[ball(f"foot_rose{q}{t}", R([px+t*.062, .080, q*.500]), [.020, .082, .082], E) for q in (1, -1) for t in (1, -1)]]
    sd = [grp("Foot", sd)]
    for q in (1, -1):
        sd.append(grp(f"leg{q}", [cyl("o", R([px, .638, q*.545]), .535, .062, C, axis="x"), cyl("i", R([px, .663, q*.565]), .478, .2, D, axis="x", mode="sub"), bx("clip", px-.1, px+.1, .10, .665, *sorted((q*.02, q*.43)), C, 0, mode="intersect")]))
        sd.append(cyl(f"leg_roll{q}", R([px, .668, q*.075]), .034, .074, E, axis="x", round=.2)); sd.append(cyl(f"leg_toe{q}", R([px, .150, q*.428]), .040, .076, E, axis="x", round=.2))
    sd += [grp("Base", [bx("block", px-.066, px+.066, .12, .56, -.066, .066, C, .05), bx("panel", px-.036, px+.036, .20, .48, .052, .2, G, 0, mode="sub"), bx("panel_b", px-.036, px+.036, .20, .48, -.2, -.052, G, 0, mode="sub")]), bx("panel_in", px-.026, px+.026, .215, .465, -.0595, .0595, E, .1),
           bx("cap", px-.078, px+.078, .555, .590, -.078, .078, E, .15), turned_at("shaft", px, 0, .585, 1.72, .064, C), *[ball(f"petals{y}", R([px, y, 0]), [.030, .10, .024], E, repeat=rad(12, .0555)) for y in (.775,)],
           bx("head_cap", px-.076, px+.076, 1.715, 1.750, -.076, .076, E, .15), grp("Head", [bx("block", px-.064, px+.064, 1.745, 2.06, -.064, .064, C, .05)]), lotus("head_rose", [px, 1.875, .060], .050, D, E), lotus("head_rose_b", [px, 1.875, -.060], .050, D, E, rotate=[0, 180, 0]), grp("side_rose", [lotus("r", [0, 0, 0], .050, D, E)], at=[px+.060, 1.875, 0], rotate=[0, 90, 0]),
           grp("Bracket", [cyl("o", [.752, 1.835, 0], .215, .052, C, axis="z"), cyl("i", [.735, 1.815, 0], .172, .2, D, axis="z", mode="sub"), bx("clip", .752, 1.0, 1.835, 2.06, -.1, .1, C, 0, mode="intersect")]), cyl("bracket_roll", [.958, 1.832, 0], .024, .062, E, axis="z", round=.2),
           lathe("finial", R([px, 2.29, 0]), [R(q) for q in ((.052, -.085), (.056, -.070), (.036, -.055), (.030, -.045), (.048, -.030), (.058, -.008), (.052, .020), (.032, .045), (.018, .060), (.022, .068), (.016, .078), (0, .105))], C), ball("finial_leaf", R([px, 2.272, 0]), [.024, .062, .018], E, repeat=rad(10, .050))]
    w.append(grp("Side", sd, **X))
    # ---- beam with its hanging border and crest
    w += [grp("Beam", [bx("beam", -1.16, 1.16, 2.05, 2.185, -.072, .072, C, .05), bx("line", -.93, .93, 2.085, 2.150, .060, .2, G, 0, mode="sub", mirror="z")]), bx("beam_top", -1.18, 1.18, 2.180, 2.208, -.086, .086, E, .2), ball("beam_dot", [0, 2.1175, .061], [.050, .040, .020], E, repeat=lin(19, 1, 1, .098, 0, 0)), ball("beam_dot_b", [0, 2.1175, -.061], [.050, .040, .020], E, repeat=lin(19, 1, 1, .098, 0, 0)),
          grp("ends", [grp("t", [lotus("r", [0, 0, 0], .054, D, E)], at=[1.158, 2.1175, 0], rotate=[0, 90, 0])], **X),
          grp("Valance", [bx("board", -.70, .70, 1.965, 2.055, -.016, .016, C), grp("scallops", [cyl("c", [0, 1.950, 0], .056, .2, D, axis="z")], repeat=lin(11, 1, 1, .1273, 0, 0), mode="sub")]), ball("valance_drop", [0, 1.962, 0], [.026, .048, .030], E, repeat=lin(12, 1, 1, .1273, 0, 0)), ball("valance_eye", [0, 2.028, 0], [.030, .024, .044], E, repeat=lin(11, 1, 1, .1273, 0, 0))]
    cr = [grp("board", [cyl("arch", [0, 2.195, 0], .165, .040, C, axis="z"), cyl("wing", [.165, 2.195, 0], .095, .040, C, axis="z", **X), cyl("wing2", [.325, 2.195, 0], .065, .040, C, axis="z", **X), box("tip", [0, 2.345, 0], [.060, .060, .040], C, rotate=[0, 0, 45]), bx("clip", -1, 1, 2.2, 3, -1, 1, C, 0, mode="intersect")])]
    for q in (1, -1): cr.append(grp(f"face{q}", [lotus("rose", [0, 2.285, .016], .068, D, E, .018), *[spl(f"scroll{i}", [(x+r*(1-.72*t)*cos(a0-hand*400*t), y+r*(1-.72*t)*sin(a0-hand*400*t), .020, .0100) for t in np.linspace(0, 1, 10)], E, 0, **X) for i, (x, y, r, a0, hand) in enumerate(((.178, 2.236, .042, 200, 1), (.325, 2.226, .026, 200, 1)))], spl("rim", [(.150*sin(a), 2.198+.150*cos(a), .020, .0100) for a in range(-78, 79, 26)], E)], **({} if q > 0 else dict(rotate=[0, 180, 0]))))
    w.append(grp("Crest", cr))
    # ---- the seat
    ys = .46; sx, sz = .69, .275
    st += [grp("Rails", [bx("long", -.805, .805, ys-.085, ys, sz-.032, sz+.032, C, .08, mirror="z"), bx("cut", -.62, .62, ys-.062, ys-.024, sz+.022, sz+.1, G, 0, mode="sub", mirror="z")]), bx("cross", sx-.035, sx+.035, ys-.075, ys-.005, -sz, sz, C, .05, **X), bx("cross_mid", -.03, .03, ys-.080, ys-.02, -sz, sz, D),
           grp("Seat", [bx("boards", -.725, .725, ys-.012, ys+.022, -.300, .312, E, .25), *[bx(f"gap{i}", -1, 1, ys-.1, ys+.1, z-.001, z+.001, G, 0, mode="seam", blend=.005) for i, z in enumerate((-.147, .006, .159))]]),
           ball("rail_dot", [0, ys-.043, sz+.023], [.052, .030, .018], E, repeat=lin(13, 1, 1, .094, 0, 0)), ball("rail_dot_b", [0, ys-.043, -sz-.023], [.052, .030, .018], E, repeat=lin(13, 1, 1, .094, 0, 0)), grp("rail_ends", [ball("knob", [.812, ys-.043, sz], [.045, .070, .055], E)], **XZ),
           grp("Skirt", [bx("board", -.655, .655, ys-.160, ys-.080, sz-.012, sz+.012, C), grp("scallops", [cyl("c", [0, ys-.170, sz], .050, .2, D, axis="z")], repeat=lin(11, 1, 1, .1191, 0, 0), mode="sub")], mirror="z"), grp("skirt_drops", [ball("d", [0, ys-.158, sz], [.024, .042, .032], E, repeat=lin(12, 1, 1, .1191, 0, 0))], mirror="z")]
    # arms: front post, rail with a rolled end, three spindles
    ya = .735; arm = [turned_at("front_post", sx, .262, ys+.018, ya, .034, C), bx("rail", sx-.036, sx+.036, ya-.008, ya+.034, -.275, .285, C, .35), cyl("roll", R([sx, ya+.004, .292]), .036, .084, C, axis="x", round=.15), ball("roll_rose", R([sx+.040, ya+.004, .292]), [.016, .044, .044], E), ball("roll_rose_in", R([sx-.040, ya+.004, .292]), [.016, .044, .044], E),
                      *[turned_at(f"spindle{i}", sx, z, ys+.018, ya, .022, E) for i, z in enumerate((-.140, -.005, .130))], bx("back_post", sx-.034, sx+.034, ys-.05, 1.015, -.300, -.232, C, .08), bx("post_cap", sx-.042, sx+.042, 1.008, 1.032, -.308, -.224, E, .2),
                      lathe("post_bud", R([sx, 1.065, -.266]), [R(q) for q in ((.026, -.036), (.018, -.024), (.030, -.010), (.034, .004), (.022, .024), (.008, .038), (0, .050))], C)]
    st.append(grp("Arm", arm, **X))
    # back: rails, stiles, lattice at the sides, a pierced lotus in the middle, a cusped crest
    zb = -.266; f = lambda n, x0, x1, y0, y1, c, d=.022, **k: bx(n, x0, x1, y0, y1, zb-d, zb+d, c, .12, **k)
    st += [f("low_rail", -sx, sx, .545, .590, C), f("top_rail", -sx, sx, .925, .975, C, .026), f("stile", .200, .235, .58, .94, C, **X), f("top_bead", -.655, .655, .905, .927, E, .018), f("low_bead", -.655, .655, .588, .608, E, .018)]
    lat = [grp(f"slats{q}", [grp("t", [box("slat", R([.0+(i-4)*.082, 0, q*.004]), [.0165, .80, .017], E if q > 0 else C)], rotate=[0, 0, q*42]) for i in range(9)]) for q in (1, -1)]
    st.append(grp("Lattice", [grp("l", lat, at=[.445, .757, zb]), bx("clip", .228, .662, .60, .915, zb-.05, zb+.05, C, 0, mode="intersect")], **X))
    st.append(grp("lattice_roses", [ball("r", [.445, .757, zb], [.090, .090, .046], C), ball("petal", [.445, .757, zb], [.034, .050, .040], E, repeat=rad(8, .040, "z"))], **X))
    wheel_ = [grp("ring", [cyl("o", [0, 0, 0], .152, .036, C, axis="z", round=.2), cyl("i", [0, 0, 0], .128, .2, D, axis="z", mode="sub")]), ball("petal", [0, 0, 0], [.056, .104, .030], E, repeat=rad(8, .083, "z")), cyl("hub", [0, 0, 0], .038, .042, C, axis="z", round=.3), ball("heart", [0, 0, 0], [.040, .040, .060], E), ball("bead", [0, 0, 0], [.018, .018, .046], E, repeat=rad(24, .140, "z")),
              grp("corner", [ball("leaf", [.150, .118, 0], [.036, .118, .028], C, rotate=[0, 0, -52]), ball("leaf2", [.175, .070, 0], [.026, .070, .026], E, rotate=[0, 0, -20])], mirror="xy")]
    st.append(grp("Lotus", wheel_, at=[0, .757, zb]))
    crest = [grp("board", [cyl("arch", [0, .975, 0], .150, .036, C, axis="z"), cyl("w1", [.180, .965, 0], .090, .036, C, axis="z", **X), cyl("w2", [.340, .965, 0], .068, .036, C, axis="z", **X), cyl("w3", [.470, .965, 0], .050, .036, C, axis="z", **X), box("tip", [0, 1.115, 0], [.050, .050, .036], C, rotate=[0, 0, 45]), bx("clip", -1, 1, .965, 2, -1, 1, C, 0, mode="intersect")])]
    for q in (1, -1): crest.append(grp(f"face{q}", [lotus("rose", [0, 1.050, .014], .052, D, E, .016), *[spl(f"scroll{i}", [(x+r*(1-.7*t)*cos(200-400*t), y+r*(1-.7*t)*sin(200-400*t), .017, .0100) for t in np.linspace(0, 1, 9)], E, 0, **X) for i, (x, y, r) in enumerate(((.186, 1.006, .034), (.342, .997, .023)))]], **({} if q > 0 else dict(rotate=[0, 180, 0]))))
    st.append(grp("Back_crest", crest, at=[0, 0, zb]))
    # ---- one chain, folded to four: turned links between rings, leaning in towards the beam
    cx = .757; p0, p1 = V(cx, ys-.0, sz), V(cx, 2.005, .052); ln = np.linalg.norm(p1-p0); tilt = -math.degrees(math.atan2(p0[2]-p1[2], p1[1]-p0[1])); n = 6; stp = (ln-.075)/n; ch = []
    ch += [ball("socket", [0, .004, 0], [.052, .028, .052], BR_D), cyl("stem", [0, .022, 0], .0105, .05, BR)]
    tor = lambda nm, y, ax, r=.0205, c=BR_L: spl(nm, [((r*sin(a) if ax else 0), y+r*cos(a), (0 if ax else r*sin(a)), .0100) for a in range(0, 361, 45)], c)
    for i in range(n):
        y = .055+i*stp; ch.append(tor(f"ring{i}", y+.004, i % 2)); h = stp-.030
        ch.append(lathe(f"link{i}", R([0, y+.004+.0165+h/2, 0]), [R((a, b*h)) for a, b in ((.0105, -.5), (.0120, -.43), (.0095, -.36), (.0095, -.20), (.0170, -.15), (.0110, -.11), (.0240, -.03), (.0240, .03), (.0110, .11), (.0170, .15), (.0095, .20), (.0095, .36), (.0120, .43), (.0105, .5))], BR if i % 2 else BR_L))
    ch.append(tor("ring_top", .055+n*stp+.004, 0))
    sb.append(grp("Chains", [grp("t", ch, at=R(p0), rotate=[r4(tilt), 0, 0])], **XZ))
    br.append(grp("Hooks", [spl("eye", [(cx, 2.026+.021*cos(a), .049+.021*sin(a), .0100) for a in range(0, 361, 45)], BR), cyl("plate", [cx, 2.050, .046], .024, .016, BR_D, round=.2)], **XZ))
    lum = lambda: M("teak", "carved", "polished")
    about = ("Indoor swing of carved teak, 2.36 m wide, 2.4 m high. Frame: two sledge feet with rolled ends, each with two curved legs against a post (square foot with sunk panels, turned shaft, square head with lotus roses); one beam on top with a sunk bead line, a scalloped hanging border and a cusped crest. "
             "Seat: rails with a skirt, four boards with joints, arms of turned spindles with rolled ends, a back of crossed lattice, a pierced lotus wheel and a cusped crest. Side, arm and chain are built once and mirrored. Four chains of turned brass links and rings go from the rail ends to eyes under the beam, leaning in. Seat and chains are one part that swings about the beam. Bare: no cushions.")
    return about, tags("swing", ["jhoola", "indian swing", "swing seat", "porch swing", "hanging bench", "oonjal"], "ground", {"Wood": lum(), "Brass": M("brass", "polished"), "Wood_seat": lum(), "Brass_seat": M("brass", "polished")},
                       parts={"seat": {"layers": ["Wood_seat", "Brass_seat"], "joint": "hinge", "pivot": [0, 2.02, 0], "axis": [1, 0, 0]}}, setting=["home", "palace", "garden"], style=["ornate"]), [L("Wood", w, .5), L("Brass", br, .32, 1), L("Wood_seat", st, .5), L("Brass_seat", sb, .32, 1)]

# ================================================================ writing
NUM = {}
def main(args):
    for t in args or TYPES:
        about, tg, layers = FUN[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(ROOT/TYPES[t]/"candidates"/f"{NUM.get(t, 'c01')}.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
