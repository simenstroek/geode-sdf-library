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

# ================================================================ tiered lamp
def petal_plan(n, Ro, h, c, y, k=8, off=0, tip=.19, **q):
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
    for i, (y, r) in enumerate(((.80, .150), (.90, .128), (1.00, .110))): k.append(s_(f"collar{i}", [(r*sin(a), y-.055*cos(a)+.03, .425+r*cos(a), .020) for a in range(0, 361, 45)], E if i % 2 else D, 0))
    w = [ball("w", [0, 0, 0], [.16, .36, .62], C)]+[box(f"quill{i}", [.08, .02-.085*i, -.10-.02*i], [.10, .022, .42], G, mode="sub", rotate=[-8+7*i, 0, 0]) for i in range(3)]+[ball("shoulder", [.045, .04, .17], [.13, .22, .22], E)]
    k.append(grp("Wing", w, at=[.23, .50, .0], rotate=[-20, 6, 0], **X))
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
    b += [hoop("base_line", .078, .108, .007, E), hoop("cone_line", .120, .0635, .006, E), hoop("cone_line2", .1295, .0565, .005, D)]
    st = [(.027, .20), (.027, .795)]; b.append(trn("stem", [(.0135, .19), (.0135, .80)], C))
    def knots(y0, y1, n):         # turned beads between two dishes: a big ball in the middle, rings above and below
        ym = (y0+y1)/2; h = y1-y0; o = [ball(f"bulb{n}", R([0, ym, 0]), R([.054, .048, .054]), C)]
        for i, (d, r, t) in enumerate(((.030, .029, .011), (.042, .021, .008), (.056, .026, .010))):
            for s in (1, -1): o.append(cyl(f"ring{n}{i}{s}", R([0, ym+s*d, 0]), r, t, E if i != 1 else D, round=.5))
        return o
    tiers = [(.300, .235, 8), (.480, .192, 8), (.650, .152, 8)]
    b += knots(.318, .466, 0)+knots(.496, .638, 1)+[cyl("neck_ring", [0, .222, 0], .036, .016, E, round=.5), cyl("neck_ring2", [0, .240, 0], .027, .012, D, round=.5)]
    for t, (y, Ro, k) in enumerate(tiers):
        h = .024
        dish = grp(f"Dish{t}", [petal_plan("plan", Ro, .10, C, 0, k), trn("under", smooth([(.02, -.034), (Ro*.30, -.032), (Ro*.60, -.025), (Ro*.78, -.012), (Ro*.88, .003), (Ro*1.0, .011), (Ro*1.05, .014)], 4)+[(Ro*1.05, .022)], C, mode="intersect"),
                                petal_plan("well", Ro, .06, G, .034, k, off=-.0070, mode="sub"), trn("line", [(Ro*.52, .0), (Ro*.52, .01)], D, mode="seam", blend=.0022)], at=[0, y, 0])
        b += [dish, trn(f"calyx{t}", [(.018, -.066), (.026, -.060), (.030, -.052), (.022, -.044), (.030, -.036), (.040, -.026), (.05, -.018)], C, y), ball(f"calyx_leaf{t}", R([0, y-.034, 0]), R([.026, .030, .018]), E, repeat=rad(8, r4(.040))),
              trn(f"boss{t}", [(.036, 0), (.034, .008), (.024, .014), (.020, .022), (.026, .028), (.022, .034), (.0135, .038)], E, y)]
        for i in range(k):
            a = 360/k*i; p, q = V(*at_(a, Ro*.70, y+.0065)), V(*at_(a, Ro-.012, y+.0215))
            w += [rod(f"wick{t}{i}", p, q, .0042, "#e8ddc0", .6), ball(f"char{t}{i}", R(q), .0095, "#3a3026")]
            if t == 0: so[f"flame_{i+1}"] = sock("fire", q+V(0, .005, 0), .012)
    b += [trn("top", [(.0135, .69), (.018, .694), (.026, .700), (.026, .706), (.017, .711), (.015, .718), (.024, .728), (.027, .736), (.021, .745), (.017, .749), (.026, .754), (.036, .760), (.036, .766), (.026, .771), (0, .773)], C)]
    b.append(grp("Peacock", bird(), at=[-.004, .768, 0], rotate=[0, 90, 0], size=.100, blend=0))
    about = ("Cast brass, .9 m high, taken apart by screws in the stem. Mass: one turned spool base that rises in a cone, a stem of turned balls and rings, three shallow dishes that get smaller upwards. "
             "Each dish: a turned bowl clipped to an outline of eight pointed petals (four crossed pointed ovals), its well cut with the same outline a rim's width smaller, so every petal is a spout; a cotton wick lies in each. "
             "Added: a calyx of eight leaves under each dish, and on top a cast peacock with a crest, cut wings and its closed train swept up. Unlit; the eight flames of the lowest ring are sockets.")
    return about, tags("oil_lamp", ["temple lamp", "tiered lamp", "brass lamp", "diya stand", "aarti lamp", "peacock lamp"], "ground", {"Brass": M("brass", "polished", hollow=True), "Cotton": M("cotton")}, sockets=so, setting=["temple", "festival", "home"]), [L("Brass", b, .32, 1), L("Cotton", w, .9)]

# ================================================================ writing
NUM = {}
def main(args):
    for t in args or TYPES:
        about, tg, layers = FUN[t]()
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(ROOT/TYPES[t]/"candidates"/f"{NUM.get(t, 'c01')}.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
