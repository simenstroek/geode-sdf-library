"""Grow sheet 35, rows 3-4: horse jump, plow, two bags, scythe, garden flowers and water plants; repair of the lemon meringue pie."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_34b import dish, rim, filling, around, at_, KIT
OUT.clear()

GREEN, DARK, LIGHT, STEM, SOIL = "#4f8f34", "#356b28", "#7cae4a", "#5d8c35", "#6e4a30"
GARDEN = {"setting": ["garden"]}


# ---------------------------------------------------------------- parts of plants
def put(n, shapes, at=(0, 0, 0), yaw=0, pitch=0, **k):
    """Shapes built along +x: tipped up by pitch, then turned by yaw, then moved to `at`."""
    inner = [grp(n + "_p", shapes, rotate=[0, 0, pitch])] if pitch else shapes
    return grp(n, inner, at=P(*at), rotate=[0, yaw, 0], **k)
def head(n, shapes, at, tilt=0, yaw=0):
    """A bloom built facing +y, tipped toward +z by tilt and turned by yaw."""
    return at_(n, shapes, *at, a=yaw, tilt=tilt)
def petal(L, W, T, d, c, point=False, notch=False):
    """Cupped petal along +x from 0: hollow side up, T thick in the middle, its rim d*.4 higher than its middle."""
    l = L*(.95 if point else 1)
    k = [ball("b", P(l/2, 0, 0), P(l, 2*d, W), c),
         ball("cup", P(L/2, -d+T+1.5*d, 0), P(L*1.2, 3*d, W*1.2), c, mode="sub", blend=T*.35)]
    if point: k.append(rod("point", P(L*.76, -d*.3, 0), [L, 0, 0], max(T*.5, .0038), c, round_=1, blend=T*.6))
    if notch:
        k += [ball(f"nick{i}", P(L*1.01, 0, W*q), P(L*.2, 6*d, W*.13), c, mode="sub") for i, q in enumerate((-.2, .06, .3))]
    return k
def whorl(n, count, pitch, r0, y, make, a0=0.0, jit=0):
    return [put(f"{n}{i}", make(i), (r0*cs(a0+360*i/count), y, -r0*sn(a0+360*i/count)), a0+360*i/count, pitch + (jit if i % 2 else 0)) for i in range(count)]
def leaf(n, L, W, t, c, at, yaw, pitch, rib=LIGHT, roll=0):
    """Pointed oval leaf with a raised midrib."""
    a, b = L/2, W/2; R = (a*a+b*b)/(2*b)
    k = [cyl("a", P(a, 0, R-b), R, t, c, round=.6), cyl("b", P(a, 0, b-R), R, t, c, mode="intersect"),
         *([rod("rib", [0, t*.4, 0], P(L*.86, t*.4, 0), t*.26, rib, round_=1)] if rib else [])]
    if roll: k = [grp("roll", k, rotate=[roll, 0, 0])]
    return put(n, k, at, yaw, pitch)
def oval(n, L, W, t, c, at, yaw, pitch, rib=LIGHT, roll=0):
    k = [ball("a", P(L*.46, 0, 0), P(L*.92, t, W), c), rod("point", [L*.7, 0, 0], [L, 0, 0], t*.45, c, round_=1)]
    if rib: k.append(rod("rib", [0, t*.4, 0], P(L*.82, t*.4, 0), t*.26, rib, round_=1))
    if roll: k = [grp("roll", k, rotate=[roll, 0, 0])]
    return put(n, k, at, yaw, pitch)
def blade(n, pts, w, t, c, yaw, at=(0, 0, 0)):
    """Strap leaf: flat, bending in its own upright plane. pts (out, up); it ends in a point."""
    ws = [w*.42, w*.52, w*.42, w*.09]
    s = spl("s", [[x, y, 0, r] for (x, y), r in zip(pts, ws)], c)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    slab = bx("slab", min(xs)-w, max(xs)+w, min(ys)-w, max(ys)+w, -t/2, t/2, c, mode="intersect", round=.5)
    return grp(n, [s, slab], at=P(*at), rotate=[0, yaw, 0])
def stem(n, pts, r, c=STEM):
    return spl(n, [[*p, r] for p in pts], c)
def mound(R, h):
    """Little heap of earth the plant grows from."""
    k = [lathe("heap", [0, 0, 0], [[R*.92, 0], [R, h*.18], [R*.72, h*.62], [R*.38, h*.9], [.004, h]], SOIL)]
    r = random.Random(5)
    k += [ball(f"clod{i}", P(R*.78*cs(q), h*.3, R*.78*sn(q)), P(R*.34, h*.7, R*.3), "#7d5638" if i % 2 else SOIL, blend=h*.25) for i, q in enumerate(r.uniform(0, 360) for _ in range(9))]
    return layer("Soil", "soil", k)
def bud(n, at, d, h, c, tilt=0, yaw=0):
    b = [lathe("bud", [0, 0, 0], [[d*.18, 0], [d*.5, h*.3], [d*.42, h*.6], [d*.08, h]], c),
         *[rod(f"line{i}", P(d*.5*cs(q), h*.3, d*.5*sn(q)), [0, h*1.02, 0], d*.07, c, round_=1, mode="sub", blend=d*.08) for i, q in enumerate((60, 180, 300))]]
    cal = [lathe("cup", [0, -h*.06, 0], [[d*.12, 0], [d*.4, h*.14], [d*.46, h*.27]], DARK),
           *[rod(f"sep{i}", P(d*.42*cs(q), h*.2, d*.42*sn(q)), P(d*.34*cs(q), h*.62, d*.34*sn(q)), d*.09, DARK, round_=1) for i, q in enumerate((0, 120, 240))]]
    return head(n, b, at, tilt, yaw), head(n + "c", cal, at, tilt, yaw)


# ---------------------------------------------------------------- roses, daffodils, iris
def rose_head(n, s=1.0, c="#c4182c", d="#9d0f22"):
    k = [lathe("core", [0, 0, 0], [[.006*s, 0], [.017*s, .008*s], [.017*s, .024*s], [.01*s, .034*s]], d)]
    k += [grp("swirl", [rod(f"g{i}", P(.012*s*cs(q), .034*s, .012*s*sn(q)), P(.004*s*cs(q+110), .035*s, .004*s*sn(q+110)), .0022*s, "#6e0816", round_=1) for i, q in enumerate((0, 130, 250))])]
    k += whorl("in", 3, 78, .010*s, .006*s, lambda i: petal(.034*s, .036*s, .005*s, .009*s, c))
    k += whorl("mid", 5, 56, .012*s, .003*s, lambda i: petal(.040*s, .043*s, .005*s, .010*s, d if i % 2 else c), a0=25)
    k += whorl("out", 5, 25, .010*s, 0, lambda i: petal(.050*s, .052*s, .0055*s, .010*s, c), a0=60, jit=6)
    return k


@piece("rose_bush")
def rose_bush():
    # 75 cm high, 70 cm wide: woody canes from a heap of earth, seven open roses, three buds, many leaflets
    r = random.Random(11); wood, leaves, blooms = [], [], []
    base = (0, .02, 0)
    heads = [(.10, .69, -.02, 30, 0), (-.24, .53, .09, 55, -25), (.25, .52, .04, 55, 30), (-.08, .46, .23, 70, -8), (.13, .39, .22, 72, 12), (-.14, .62, -.14, 40, 200), (.16, .58, -.18, 45, 150)]
    for i, (x, y, z, tl, yw) in enumerate(heads):
        mid = (x*.35, y*.55, z*.35)
        wood.append(stem(f"cane{i}", [base, mid, (x*.82, y*.86, z*.82), (x, y, z)], .0085, "#5a6e30"))
        blooms.append(head(f"rose{i}", rose_head("r", 1.35), (x, y, z), tl, yw))
        leaves.append(lathe(f"calyx{i}", [x, y-.016, z], [[.008, 0], [.022, .014], [.025, .022]], DARK))
    for i, (x, y, z) in enumerate([(-.04, .73, .04), (-.31, .35, .05), (.32, .37, -.02)]):
        wood.append(stem(f"bstem{i}", [base, (x*.45, y*.6, z*.45), (x, y, z)], .007, "#5a6e30"))
        b, cal = bud(f"bud{i}", (x, y, z), .045, .072, "#c4182c", 10, 0); blooms.append(b); leaves.append(cal)
    k = 0
    for i in range(46):
        y = .15 + .46*r.random(); q = i*137.5 + r.uniform(-15, 15); R = (.08 + .2*r.random())*(1-.35*max(0, y-.45)/.2)
        x, z = R*cs(q), R*sn(q)
        if z > .12 and y > .36 and abs(x) < .2: z = .08
        leaves.append(stem(f"twig{i}", [(x*.2, y*.6, z*.2), (x*.65, y*.93, z*.65), (x, y, z)], .0055, "#4c6b2a"))
        yaw = -q
        leaves.append(leaf(f"lf{i}", .085, .055, .009, GREEN if i % 3 else DARK, (x*.93, y, z*.93), yaw, r.uniform(-5, 25), roll=r.uniform(10, 35)*(1 if z > 0 else -1)))
        for s in (1, -1):
            leaves.append(leaf(f"lf{i}_{s}", .064, .042, .008, GREEN if i % 3 else DARK, (x*.93, y-.003, z*.93), yaw+s*68, r.uniform(-10, 18)))
    return "Rose bush: woody canes from a heap of earth, seven open red roses, buds and toothless oval leaflets in threes", [
        layer("Flower", "flower", blooms, rough=.6), layer("Leaf", "leaf", leaves, rough=.6), layer("Wood", "log", wood), mound(.19, .05)], GARDEN


def tepal(L, W, c):
    return [grp("t", [ball("a", P(L*.46, 0, 0), P(L*.92, .009, W), c), rod("point", [L*.6, 0, 0], [L, 0, 0], .0042, c, round_=1, blend=.006)])]
def daff_head():
    Y, G = "#f7dc3a", "#f2a20c"
    k = [ball("eye", [0, .002, 0], .02, "#d9b41c")]
    k += whorl("out", 3, 12, .006, 0, lambda i: tepal(.062, .044, Y), a0=30)
    k += whorl("in", 3, 20, .006, .004, lambda i: tepal(.058, .039, "#fbe659"), a0=90)
    cup = shell("trumpet", [[.011, 0], [.014, .012], [.015, .028], [.02, .038], [.025, .043]], .0048, G, floor=.006, inside="#e88c06")
    frill = [torus("lip", [0, .042, 0], .0232, .0032, G)] + [ball(f"ruf{i}", P(.0235*cs(45*i), .044, .0235*sn(45*i)), .0085, "#f7b01c") for i in range(8)]
    k += [cup, *frill, rod("pistil", [0, .006, 0], [0, .03, 0], .003, "#f6e27a", round_=1)]
    return k


@piece("daffodil")
def daffodil():
    # a clump 42 cm high: six nodding flowers, strap leaves, earth
    heads = [(-.075, .385, .0, 74, -18), (.085, .375, -.02, 72, 22), (-.155, .285, .045, 78, -55), (-.035, .25, .095, 76, -5), (.075, .275, .08, 76, 15), (.165, .31, .02, 74, 62)]
    fl, st, lv = [], [], []
    for i, (x, y, z, tl, yw) in enumerate(heads):
        fl.append(head(f"bloom{i}", daff_head(), (x, y, z), tl, yw))
        bx_, bz = x*.18, z*.2
        neck = (x - .02*sn(yw), y, z - .02*cs(yw))
        st.append(stem(f"stem{i}", [(bx_, .02, bz), (x*.45, y*.55, z*.4-.012), (neck[0]*.95, y*.98+.012, neck[2]-.008), neck], .0055))
        st.append(ball(f"ovary{i}", P(*neck), .017, "#6d9a3a"))
    r = random.Random(4)
    for i in range(17):
        q = i*360/17 + r.uniform(-8, 8); out = r.uniform(.07, .17); h = r.uniform(.17, .29)
        droop = .04 if i % 3 == 0 else 0
        lv.append(blade(f"leaf{i}", [(.012, .01), (.028+out*.15, h*.6), (out*.7, h), (out+droop*1.5, h-droop)], .024, .006, GREEN if i % 2 else DARK, q, (cs(q)*.015, 0, -sn(q)*.015)))
    return "Daffodils: six yellow flowers of six petals round a frilled orange trumpet, strap leaves, a heap of earth", [
        layer("Flower", "flower", fl, rough=.55), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.55), mound(.13, .035)], GARDEN


def iris_head():
    V, D, L = "#7d68d6", "#5a43bd", "#a593ea"
    k = [ball("heart", [0, .006, 0], [.032, .042, .032], D)]
    for i, a in enumerate((-90, 30, 150)):
        inner = [put("claw", petal(.045, .030, .008, .009, V), (0, 0, 0), 0, 18),
                 put("fall", petal(.082, .068, .007, .013, D), (.032, .013, 0), 0, -48),
                 stem("beard", [(.008, .014, 0), (.034, .025, 0), (.058, .006, 0)], .0062, "#f2bc22")]
        k.append(put(f"f{i}", inner, (0, 0, 0), a))
    for i, a in enumerate((90, -30, 210)):
        k.append(put(f"s{i}", [put("a", petal(.06, .046, .007, .012, L), (.004, .006, 0), 0, 62), put("b", petal(.052, .055, .007, .014, L if i else V), (.033, .050, 0), 0, 112)], (0, 0, 0), a))
    return [grp("big", k, size=1.45)]


@piece("iris")
def iris():
    # 75 cm: three bearded iris on upright stems, a bud, sword leaves
    fl, st, lv = [], [], []
    for i, (x, y, z, yw) in enumerate([(0, .66, -.01, 0), (-.16, .50, .03, -15), (.16, .52, .02, 18)]):
        fl.append(head(f"bloom{i}", iris_head(), (x, y, z), 8, yw))
        st.append(stem(f"stem{i}", [(x*.2, .02, z), (x*.55, y*.5, z), (x, y-.03, z), (x, y+.004, z)], .0085))
        st.append(lathe(f"sheath{i}", [x, y-.055, z], [[.008, 0], [.017, .03], [.012, .062]], LIGHT))
    st.append(stem("budstem", [(.02, .02, .02), (.045, .24, .04), (.05, .34, .045)], .007))
    fl.append(head("bud", [lathe("b", [0, 0, 0], [[.008, 0], [.021, .022], [.015, .05], [.003, .07]], "#8d79d8")], (.05, .345, .045), 5, 0))
    st.append(lathe("budcup", [.05, .332, .045], [[.008, 0], [.02, .024], [.019, .036]], LIGHT))
    r = random.Random(8)
    for i in range(15):
        q = i*360/15 + r.uniform(-9, 9); out = r.uniform(.06, .19); h = r.uniform(.25, .44)
        lv.append(blade(f"leaf{i}", [(.012, .012), (.022+out*.2, h*.45), (out*.65, h*.82), (out, h)], .034, .0085, GREEN if i % 2 else DARK, q, (cs(q)*.022, 0, -sn(q)*.022)))
    return "Iris: three blue-violet flowers, three petals standing and three falling with yellow beards, a bud, sword leaves, a heap of earth", [
        layer("Flower", "flower", fl, rough=.55), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.55), mound(.15, .04)], GARDEN


# ---------------------------------------------------------------- water plants
def pad(n, R, at, yaw, y_edge=.012, c="#6fa238", rim_c="#8a9a3a", gap=26, waves=11, cup=0.0):
    """Round leaf with a wedge notch, a low raised rim and veins from the middle; lies on y = at[1]."""
    t = R*.07
    if not cup:
        body = [lathe("leaf", [0, 0, 0], [[R*.96, 0], [R*.99, t*.45], [R*.93, t*.75], [.004, t*.85]], c), torus("rim", [0, t*.72, 0], R*.945, t*.42, rim_c)]
    else:
        body = [shell("leaf", [[R*.25, 0], [R*.7, cup*.4], [R*.93, cup*.82], [R, cup+t]], t, c, floor=t*.8), torus("rim", [0, cup+t*.85, 0], R*.965, t*.42, rim_c)]
    k = list(body)
    k += [ball(f"wave{i}", P(R*1.06*cs(q), t/2+cup, R*1.06*sn(q)), P(R*.2, R*.6, R*.2), c, mode="sub", blend=R*.05) for i, q in enumerate(360*(j+.5)/waves for j in range(waves)) if 25 < q < 335]
    k += [rod(f"vein{i}", [0, t*.82, 0], P(R*.84*cs(q), t*.7+cup*.82, R*.84*sn(q)), R*.014, "#9cc653", round_=1) for i, q in enumerate(range(30, 340, 30))] if not cup else \
         [bent(f"vein{i}", [(0, t*.85, 0), (R*.45*cs(q), t+cup*.14, R*.45*sn(q)), (R*.9*cs(q), t*.9+cup*.82, R*.9*sn(q))], R*.016, "#9cc653", f=R*.2, seg=3) for i, q in enumerate(range(30, 340, 36))]
    g = gap/2
    k += [poly("notch", [(0, 0), (R*1.4, -R*1.4*math.tan(math.radians(g))), (R*1.4, R*1.4*math.tan(math.radians(g)))], -R, R, c, rotate=[-90, 0, 0], mode="sub")]
    return grp(n, k, at=P(*at), rotate=[0, yaw, 0])
def two_tone(n, L, W, T, d, base, tip, cut=.6):
    """Pointed petal with a coloured end: the tip is the same petal, a hair proud, kept beyond cut*L."""
    T, d = T*1.35, d*.9
    def lens(l, w, th, c):
        a, b = l/2, w/2; R = (a*a+b*b)/(2*b)
        return [cyl("a", P(a, 0, R-b), R, th, c, round=.5), cyl("b", P(a, 0, b-R), R, th, c, mode="intersect")]
    base_ = lens(L, W, T*1.25, base)
    cap = lens(L*1.006, W*1.02, T*1.4, tip) + [ball("keep", P(L*1.05, 0, 0), P(L*(1.05-cut)*2, 8*d, W*1.5), tip, mode="intersect")]
    return [grp(n + "_base", base_), grp(n + "_tip", cap)]


@piece("lotus")
def lotus():
    # 62 cm high: open flower with its seed head, a bud, one raised cupped leaf, one floating pad
    fl, st = [], []
    W, PINK = "#fbe9ee", "#e0558e"
    cx, cy, cz = .09, .47, .0
    k = [lathe("receptacle", [0, 0, 0], [[.012, 0], [.022, .012], [.036, .048], [.033, .053]], "#e6c93a")]
    k += [ball(f"seed{i}", P(.02*cs(q)*(i > 0), .054, .02*sn(q)*(i > 0)), [.012, .007, .012], "#b79a1c") for i, q in enumerate([0]+list(range(0, 360, 51))[:7])]
    for i in range(10):
        q = 36*i; k += [rod(f"fil{i}", P(.02*cs(q), .012, .02*sn(q)), P(.05*cs(q), .048, .05*sn(q)), .0028, "#f6dc4a", round_=1), ball(f"anther{i}", P(.05*cs(q), .049, .05*sn(q)), .0095, "#f0b818")]
    k += whorl("p1", 6, 66, .030, .006, lambda i: two_tone("p", .098, .062, .007, .016, W, PINK, .72), a0=10)
    k += whorl("p2", 7, 40, .026, .002, lambda i: two_tone("p", .122, .078, .007, .018, W, PINK, .74), a0=32)
    k += whorl("p3", 7, 10, .018, -.002, lambda i: two_tone("p", .128, .082, .007, .017, "#f6d3de", PINK, .76), a0=12, jit=-8)
    fl.append(head("bloom", k, (cx, cy, cz), 24, 0))
    st.append(stem("fstem", [(.06, .012, -.01), (.085, .25, -.015), (cx, cy, cz)], .010))
    bx_, by = -.17, .46
    bd = [lathe("core", [0, 0, 0], [[.015, 0], [.036, .03], [.032, .07], [.004, .12]], "#f0b5c9")]
    bd += whorl("b", 4, 78, .022, .002, lambda i: two_tone("p", .11, .062, .007, .019, "#f4c4d4", PINK, .6))
    fl.append(head("bud", bd, (bx_, by, -.02), 4, 0))
    st.append(stem("bstem", [(-.03, .012, -.02), (-.11, .28, -.035), (bx_, by+.008, -.02)], .009))
    st.append(lathe("bcup", [bx_, by-.01, -.02], [[.009, 0], [.028, .018], [.03, .035]], "#8aa84a"))
    lv = [at_("bigleaf", [pad("l", .15, (0, 0, 0), 130, c="#4f9440", gap=14, waves=9, cup=.055)], -.10, .235, .055, a=0, tilt=20),
          pad("floating", .115, (.17, 0, .13), -60, c="#6fa238")]
    st.append(stem("lstem", [(-.01, .012, .02), (-.075, .13, .03), (-.10, .242, .055)], .009))
    st += [stem("root", [(-.03, .012, -.02), (-.01, .012, .02), (.06, .012, -.01)], .014, "#7a6a3a"), stem("root2", [(.06, .012, -.01), (.10, .009, .05), (.15, .006, .10)], .009, "#7a6a3a")]
    return "Lotus: pink-tipped white flower with its yellow seed head, a bud, a raised wavy leaf and a floating pad", [
        layer("Flower", "flower", fl, rough=.5), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.5)], \
        {"mount": "water", "setting": ["garden"], "sockets": {"water": {"for": "water", "at": [0, .008, 0], "size": .5}}}


@piece("water_lily")
def water_lily():
    # 42 cm across, 11 cm high: a white star of pointed petals floating flat among two pads
    W = "#f8f6ee"
    k = [ball("cushion", [0, .006, 0], [.06, .03, .06], "#e9e4c8")]
    k += whorl("p1", 10, 8, .016, .006, lambda i: petal(.108, .045, .007, .012, W, point=True), jit=4)
    k += whorl("p2", 9, 34, .018, .012, lambda i: petal(.092, .042, .0085, .013, "#fffdf6", point=True), a0=20)
    k += whorl("p3", 7, 62, .016, .013, lambda i: petal(.072, .035, .009, .012, W, point=True), a0=6)
    k += [rod(f"stamen{i}", P(.008*cs(q), .016, .008*sn(q)), P((.022+.008*(i % 2))*cs(q), .064-.008*(i % 2), (.022+.008*(i % 2))*sn(q)), .004, "#f7cf1c" if i % 2 else "#f2b90c", round_=1) for i, q in enumerate(range(0, 360, 24))]
    fl = [at_("bloom", k, .045, .014, .01)]
    lv = [pad("left", .125, (-.095, 0, .035), 195), pad("back", .105, (.085, 0, -.065), 35, c="#5b9334")]
    return "Water lily: a white many-petalled star with a yellow heart floating flat between two notched pads", [
        layer("Flower", "flower", fl, rough=.45), layer("Leaf", "leaf", lv, rough=.4)], \
        {"mount": "water", "setting": ["garden"], "sockets": {"water": {"for": "water", "at": [0, .006, 0], "size": .42}}}


@piece("lily_pad")
def lily_pad():
    # one pad 32 cm across, notched, rim raised, veins from the middle
    lv = [pad("pad", .16, (0, 0, 0), -55, gap=38, waves=13, c="#6da535")]
    return "Lily pad: one round leaf with a deep notch, wavy raised rim and pale veins", [layer("Leaf", "leaf", lv, rough=.35)], \
        {"mount": "water", "setting": ["garden"], "sockets": {"water": {"for": "water", "at": [0, .005, 0], "size": .34}}}


# ---------------------------------------------------------------- carnation, marigold, pansy, petunia, hibiscus
def disc(L, W, th, c, neck=.0052):
    """Round-ended petal: a disc at the end of a short claw."""
    return [cyl("b", P(L-W/2, 0, 0), W/2, th, c, round=.6), rod("claw", [0, 0, 0], P(L-W/2, 0, 0), neck, c, round_=1)]
def carn_head():
    A, B, C = "#ee6f95", "#f792b1", "#e45a82"
    k = []
    for t, (R, y, n, c) in enumerate(((.040, 0, 13, A), (.031, .010, 11, B), (.020, .020, 8, C))):
        tier = [lathe("saucer", [0, y, 0], [[.008, 0], [R*.72, .006], [R, .013], [R*.9, .017]], c)]
        tier += [cyl(f"tooth{i}", P(R*1.02*cs(360*i/n+13*t), y+.012, R*1.02*sn(360*i/n+13*t)), R*.135, .03, c, mode="sub") for i in range(n)]
        tier += [rod(f"pleat{i}", [0, y+.019, 0], P(R*cs(360*(i+.5)/n+13*t), y+.017, R*sn(360*(i+.5)/n+13*t)), .0032, c, round_=1, mode="sub") for i in range(0, n, 2)]
        k.append(grp(f"tier{t}", tier))
    k += [ball(f"curl{i}", P(.008*cs(120*i), .037, .008*sn(120*i)), [.018, .014, .009], B if i % 2 else A, rotate=[0, 70*i, 0]) for i in range(3)]
    return k
def narrow(n, a, b, c_, r, col):
    """Narrow bending leaf from two capsules."""
    return [rod(n + "a", P(*a), P(*b), r, col, round_=1), rod(n + "b", P(*b), P(*c_), r*.62, col, round_=1)]


@piece("carnation")
def carnation():
    # 45 cm: five ruffled pink blooms on jointed stems with long calyx tubes, buds, narrow blue-green leaves
    BG, BG2 = "#79ad98", "#5e9380"
    fl, st, lv = [], [], []
    for i, (x, y, z, tl, yw) in enumerate([(.02, .42, -.02, 30, 0), (-.14, .31, .04, 50, -35), (.16, .34, .01, 48, 35), (.02, .235, .11, 62, 5), (-.07, .37, -.09, 35, 215)]):
        fl.append(head(f"bloom{i}", [grp("big", carn_head(), size=1.35)], (x, y, z), tl, yw))
        st.append(head(f"calyx{i}", [lathe("t", [0, -.040, 0], [[.0065, 0], [.011, .012], [.012, .030], [.017, .045]], "#6d9c76")], (x, y, z), tl, yw))
        dx, dz = sn(yw)*sn(tl)*.032, cs(yw)*sn(tl)*.032
        st.append(stem(f"stem{i}", [(x*.15, .02, z*.15), (x*.5, y*.5, z*.5), (x-dx, y-.036*cs(tl), z-dz)], .0043, BG))
        st.append(ball(f"node{i}", P(x*.5, y*.5, z*.5), .016, BG2))
        s_ = 1 if i % 2 else -1; m = (x*.5, y*.5, z*.5)
        lv += narrow(f"nl{i}", m, (m[0]+s_*.035, m[1]+.035, m[2]+.008), (m[0]+s_*.065, m[1]+.05, m[2]+.014), .0062, BG)
    for i, (x, y, z) in enumerate([(.11, .42, -.03), (-.13, .39, .0), (.11, .25, .07), (-.035, .33, .04)]):
        st.append(stem(f"bstem{i}", [(x*.2, .02, z*.2), (x*.6, y*.6, z*.6), (x, y, z)], .004, BG))
        st.append(lathe(f"bt{i}", [x, y-.006, z], [[.005, 0], [.012, .014], [.011, .032], [.005, .043]], "#6d9c76"))
        if i < 3: fl.append(lathe(f"tip{i}", [x, y+.03, z], [[.006, 0], [.011, .012], [.008, .024], [.003, .028]], "#ee6f95"))
    r = random.Random(2)
    for i in range(20):
        q = i*137.5; out = r.uniform(.07, .17); h = r.uniform(.07, .2)
        lv += narrow(f"leaf{i}", (.008*cs(q), .02, -.008*sn(q)), (out*.55*cs(q), h*.8, -out*.55*sn(q)), (out*cs(q), h*r.uniform(.75, 1.1), -out*sn(q)), .0075, BG if i % 3 else BG2)
    return "Carnations: five fringed pink blooms in long green calyces, buds, narrow blue-green leaves, a heap of earth", [
        layer("Flower", "flower", fl, rough=.6), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.7), mound(.12, .035)], GARDEN


def mari_head():
    A, B, C = "#f08a0c", "#fba81c", "#de6a06"
    k = []
    for t, (R, y, n, w, c, c2) in enumerate(((.030, 0, 9, .0125, A, C), (.023, .010, 8, .0115, B, A), (.015, .019, 6, .0100, A, C), (.0065, .027, 4, .0080, B, A))):
        k.append(cyl(f"core{t}", [0, y+.004, 0], R, .010, c2, round=.4))
        k += [cyl(f"lobe{t}_{i}", P(R*cs(360*i/n+23*t), y+.006+.002*(i % 2), R*sn(360*i/n+23*t)), w, .008, c if i % 2 else B, round=.7) for i in range(n)]
    return k
def pinnate(n, at, yaw, pitch, L):
    """Ferny leaf: a stalk with pairs of small pointed leaflets."""
    k = [rod("stalk", [0, 0, 0], [L*.8, 0, 0], .0033, STEM, round_=1), leaf("end", L*.42, L*.17, .0062, GREEN, (L*.75, 0, 0), 0, 0, rib=None)]
    for j, u in enumerate((.25, .55)):
        k += [leaf(f"l{j}_{s}", L*(.46-.05*j), L*.17, .0062, GREEN if j % 2 else DARK, (L*u, 0, 0), 48*s, 0, rib=None) for s in (1, -1)]
    return put(n, k, at, yaw, pitch)


@piece("marigold")
def marigold():
    # 34 cm: six dense orange pompons, two buds, ferny leaves
    fl, st, lv = [], [], []
    for i, (x, y, z, tl, yw) in enumerate([(.03, .315, -.04, 28, 0), (-.13, .27, 0, 42, -35), (.14, .235, .0, 45, 38), (-.055, .20, .085, 52, -10), (.07, .14, .11, 55, 12)] ):
        fl.append(head(f"bloom{i}", [grp("big", mari_head(), size=1.2)], (x, y, z), tl, yw))
        st.append(head(f"calyx{i}", [lathe("t", [0, -.028, 0], [[.006, 0], [.015, .012], [.019, .031]], STEM)], (x, y, z), tl, yw))
        st.append(stem(f"stem{i}", [(x*.15, .02, z*.15), (x*.55, y*.55, z*.5), (x, y-.018, z-.008)], .005))
    for i, (x, y, z) in enumerate([(.11, .245, -.02), (-.16, .16, .05)]):
        st.append(stem(f"bstem{i}", [(x*.2, .02, z*.2), (x*.65, y*.65, z*.6), (x, y, z)], .005))
        st.append(lathe(f"bt{i}", [x, y-.005, z], [[.005, 0], [.014, .014], [.012, .034]], STEM))
        fl.append(lathe(f"tip{i}", [x, y+.026, z], [[.011, 0], [.012, .012], [.005, .022]], "#f9a61a"))
    r = random.Random(6)
    for i in range(10):
        q = i*137.5 + 20; y = .035 + .11*(i % 4)/3
        out = .05 if i % 4 < 2 else .025
        lv.append(pinnate(f"fern{i}", (out*.3*cs(q), y, -out*.3*sn(q)), q, r.uniform(2, 30), r.uniform(.11, .16)))
    st.append(stem("trunk", [(0, .02, 0), (0, .09, 0), (.01, .16, 0)], .009))
    return "Marigold: six dense orange pompon heads and two buds over ferny leaves, a heap of earth", [
        layer("Flower", "flower", fl, rough=.6), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.6), mound(.11, .032)], GARDEN


def pansy_head(top, side, low, blotch=True):
    """Flat face toward +y; the flower's upper side is toward -z. 7 cm across."""
    def lobe(n, x, z, w, l, y, c, turn=0):
        return ball(n, P(x, y, z), P(w, .012, l), c, rotate=[0, turn, 0])
    k = [lobe("t1", -.012, -.019, .037, .039, -.003, top, 18), lobe("t2", .013, -.017, .037, .039, -.001, top, -18),
         lobe("s1", -.020, .002, .037, .034, .002, side), lobe("s2", .020, .002, .037, .034, .003, side),
         grp("lip", [lobe("low", 0, .018, .048, .036, .0055, low), ball("nick", [0, .0055, .039], [.009, .03, .008], low, mode="sub", blend=.002)])]
    if blotch:
        D = "#2c0c3c"
        k += [ball("b0", [0, .0095, .014], [.026, .006, .020], D), ball("b1", [-.016, .006, .003], [.020, .006, .013], D, rotate=[0, 20, 0]), ball("b2", [.016, .007, .003], [.020, .006, .013], D, rotate=[0, -20, 0])]
    k += [ball("eye", [0, .011, .003], [.010, .008, .012], "#f6b81a"), ball("eye2", [0, .012, -.002], [.007, .006, .005], "#fbfbe8")]
    return k


@piece("pansy")
def pansy():
    # 22 cm high, 28 wide: seven flat faced blooms over a rosette of oval leaves
    PU, DP, YE, LI, WH = "#6a2396", "#4a1470", "#f6c81c", "#8f7ad8", "#eeeaf8"
    cols = [(PU, YE, YE), (PU, WH, WH), (PU, LI, LI), (PU, YE, YE), (LI, LI, LI), (DP, YE, YE), (DP, PU, PU)]
    pos = [(-.005, .175, -.02, 56, 0), (.062, .140, .012, 60, 16), (-.085, .118, .035, 62, -20), (-.008, .095, .078, 62, 0), (.04, .195, -.07, 40, 10), (.108, .10, .045, 62, 36), (-.05, .155, -.065, 48, -38)]
    fl, st, lv = [], [], []
    for i, ((a, b, c), (x, y, z, tl, yw)) in enumerate(zip(cols, pos)):
        fl.append(head(f"bloom{i}", pansy_head(a, b, c), (x, y, z), tl, yw))
        st.append(stem(f"stem{i}", [(x*.2, .02, z*.2), (x*.7, y*.65, z*.5-.01), (x, y-.006, z-.006)], .0042))
    r = random.Random(9)
    for i in range(26):
        q = i*137.5; lay_ = i % 3
        y = .03 + .022*lay_; R = .075 - .022*lay_
        x, z = R*cs(q), -R*sn(q)
        lv.append(leaf(f"leaf{i}", .072, .044, .007, GREEN if i % 3 else LIGHT, (x*.65, y, z*.65), q, r.uniform(0, 28), rib="#97c45e"))
        st.append(rod(f"lstem{i}", [0, .022, 0], P(x*.68, y, z*.68), .0035, STEM, round_=1))
    return "Pansies: seven flat five-petal faces in violet, yellow and white with dark blotches over oval leaves, a heap of earth", [
        layer("Flower", "flower", fl, rough=.6), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.6), mound(.095, .03)], GARDEN


def petunia_head(c, deep):
    """Fluted trumpet facing +y, 6 cm across, five soft lobes."""
    fun = shell("funnel", [[.0065, -.036], [.008, -.018], [.012, -.008], [.022, .000], [.033, .005]], .0098, c, floor=.01, inside=c)
    nicks = [ball(f"nick{i}", P(.0385*cs(72*i+36), .004, .0385*sn(72*i+36)), [.012, .04, .012], c, mode="sub") for i in range(5)]
    k = [grp("bell", [fun, *nicks])]
    k += [rod(f"rib{i}", [0, -.008, 0], P(.024*cs(72*i), .0015, .024*sn(72*i)), .0026, deep, round_=1) for i in (0, 2, 3)]
    k += [ball("throat", [0, -.014, 0], [.019, .01, .019], "#2e0a45"), ball("eye", [0, -.008, 0], .006, "#f2df7a")]
    return k


@piece("petunia")
def petunia():
    # 26 cm high, 36 wide: a low dome crowded with trumpets in violet, purple and magenta
    V, VD, M, MD, Pk, PkD = "#7c4bd0", "#512a9c", "#c22a86", "#841358", "#c668c8", "#8e3a96"
    cols = [(V, VD), (M, MD), (Pk, PkD)]
    spots = [  # x, y, z, tilt, yaw, colour
        (-.02, .235, -.02, 15, 0, 0), (.065, .225, -.05, 30, 40, 1), (-.09, .212, -.05, 30, -32, 0), (.02, .185, .075, 50, 5, 2),
        (-.075, .175, .07, 52, -28, 0), (.10, .175, .05, 52, 35, 1), (-.02, .12, .125, 72, -5, 0), (.07, .125, .11, 70, 22, 1),
        (-.11, .11, .09, 70, -42, 2), (.145, .12, .015, 68, 75, 0), (-.155, .14, .0, 66, -80, 1), (.03, .065, .145, 85, 8, 0),
        (.12, .20, -.06, 45, 100, 0), (-.135, .19, -.04, 48, -100, 0), (.03, .205, -.115, 55, 170, 2), (-.09, .13, -.11, 62, 215, 1), (.11, .12, -.095, 65, 135, 2)]
    fl, st, lv = [], [], []
    for i, (x, y, z, tl, yw, ci) in enumerate(spots):
        c, d = cols[ci]
        fl.append(head(f"bloom{i}", petunia_head(c, d), (x, y, z), tl, yw))
        dx, dy, dz = sn(yw)*sn(tl)*.033, cs(tl)*.033, cs(yw)*sn(tl)*.033
        st.append(stem(f"stem{i}", [(x*.1, .02, z*.1), (x*.6, y*.6, z*.6), (x-dx, y-dy, z-dz)], .0037))
    r = random.Random(12)
    for i in range(28):
        q = i*137.5; lay_ = i % 4
        y = .035 + .04*lay_; R = .125 - .022*lay_
        x, z = R*cs(q), -R*sn(q)
        lv.append(leaf(f"leaf{i}", .07, .046, .0095, GREEN if i % 3 else DARK, (x*.75, y, z*.75), q, r.uniform(-5, 35), rib=LIGHT))
        st.append(rod(f"lstem{i}", [x*.1, .022, z*.1], P(x*.77, y, z*.77), .0035, STEM, round_=1))
    return "Petunias: a low mound crowded with fluted five-lobed trumpets in violet, magenta and mauve, a heap of earth", [
        layer("Flower", "flower", fl, rough=.6), layer("Herb", "herb", st), layer("Leaf", "leaf", lv, rough=.7), mound(.12, .035)], GARDEN


def hib_head():
    R, R2, D = "#e73436", "#f4524a", "#8e0c22"
    k = [ball("heart", [0, .004, 0], [.03, .022, .03], D)]
    for i in range(5):
        a = 72*i+54
        C = R if i % 2 else R2
        pt = disc(.083, .072, .0105, C, .009) + [cyl("eye", [.018, .0035, 0], .0135, .007, D, round=.5), rod("vein", [.02, .0045, 0], [.058, .0045, 0], .0025, "#b81428", round_=1)]
        k.append(put(f"petal{i}", pt, (.004*cs(a), .001*i, -.004*sn(a)), a, 19))
    k += [stem("column", [(0, .005, 0), (0, .05, .002), (0, .092, .012)], .006, "#e8606a")]
    k += [ball(f"pollen{i}", P(.008*cs(q), .06+.008*i, .004+.008*sn(q)+.0005*i), .0095, "#f6bd1c") for i, q in enumerate(range(0, 400, 100))]
    k += [ball(f"stigma{i}", P(.008*cs(q), .097, .013+.008*sn(q)), .0095, "#c0102a") for i, q in enumerate(range(0, 360, 120))]
    return k


@piece("hibiscus")
def hibiscus():
    # 70 cm: five big red flowers with long stamen columns on a leafy shrub
    fl, st, lv = [], [], []
    heads = [(.09, .62, -.02, 40, 12), (-.215, .44, .06, 58, -45), (-.02, .33, .21, 68, -5), (.23, .38, .07, 58, 45), (-.07, .50, -.18, 48, 205)]
    for i, (x, y, z, tl, yw) in enumerate(heads):
        fl.append(head(f"bloom{i}", [grp("big", hib_head(), size=1.3)], (x, y, z), tl, yw))
        dx, dz = sn(yw)*sn(tl)*.02, cs(yw)*sn(tl)*.02
        st.append(stem(f"stem{i}", [(x*.1, .02, z*.1), (x*.4, y*.55, z*.35), (x-dx, y-.014, z-dz)], .0105, "#6a6a30"))
        st.append(head(f"calyx{i}", [lathe("t", [0, -.03, 0], [[.008, 0], [.017, .012], [.022, .028]], DARK)], (x, y, z), tl, yw))
    r = random.Random(21)
    for i in range(20):
        y = .10 + .42*(i % 10)/9 + r.uniform(-.03, .03); q = i*137.5
        R = .19*(1-max(0, y-.36)*1.9) * r.uniform(.6, 1.05)
        x, z = R*cs(q), -R*sn(q)
        lv.append(leaf(f"leaf{i}", r.uniform(.13, .16), .098, .009, GREEN if i % 3 else DARK, (x*.7, y, z*.7), q, r.uniform(-8, 30), roll=r.uniform(8, 30)*(1 if z > 0 else -1)))
        st.append(rod(f"lstem{i}", [x*.15, y*.65, z*.15], P(x*.72, y, z*.72), .006, "#587a2c", round_=1))
    for i, (x, y, z) in enumerate([(-.11, .62, .0), (-.14, .57, -.05), (.0, .57, .05)]):
        lv.append(leaf(f"tipleaf{i}", .09, .056, .008, LIGHT, (x, y, z), 180*i+20, 40))
        st.append(stem(f"tstem{i}", [(0, .1, 0), (x*.5, y*.65, z*.5), (x, y, z)], .007, "#587a2c"))
    return "Hibiscus: a leafy shrub with five broad red flowers, dark throats and long stamen columns", [
        layer("Flower", "flower", fl, rough=.55), layer("Leaf", "leaf", lv, rough=.55), layer("Wood", "log", st), mound(.17, .045)], GARDEN


# ---------------------------------------------------------------- horse jump
@piece("horse_jump")
def horse_jump():
    # show jump 3.9 m wide, 1.75 m to the flag tips: two white wings, three striped poles, two flower boxes
    W, WD, RED, WOOD, BOX = "#f2efe6", "#d8d3c6", "#c1502f", "#b06a38", "#a85f36"
    wing, slats, boxes = [], [], []
    for s, sg in ((-1, "l"), (1, "r")):
        x = s*1.62
        g = [bx("foot", x-.09, x+.09, 0, .08, -.45, .45, W, round=.2),
             bx("post", x-.055, x+.055, .06, 1.45, -.055, .055, W, round=.12), ball("knob", [x, 1.46, 0], [.13, .07, .13], W),
             bx("holes", x-.02, x+.02, .28, 1.3, .03, .09, WD, mode="sub")]
        g[-1] = grp("holes", [cyl("h", [x, .32, .06], .016, .08, WD, axis="z", repeat=lin(1, 8, 1, 0, .13, 0))], mode="sub")
        xo = x + s*.42
        g += [bx("outer", xo-.04, xo+.04, .06, 1.12, -.045, .045, W, round=.15), bx("lower", min(x, xo), max(x, xo), .16, .24, -.04, .04, W, round=.1),
              rod("top", [x, 1.36, 0], [xo, 1.1, 0], .045, W)]
        wing.append(grp(f"wing_{sg}", g))
        for j, u in enumerate((.36, .70)):
            sx = x + s*.42*u
            slats.append(bx(f"slat_{sg}{j}", sx-.038, sx+.038, .2, 1.36-.26*u, -.022, .022, WOOD, round=.15))
        fx = x
        slats.append(rod(f"flagpole_{sg}", [fx, 1.45, 0], [fx, 1.74, 0], .02, WD))
        # flower box before the wing
        cx = x + s*.14
        b = [bx("case", cx-.27, cx+.27, 0, .22, .20, .46, BOX, round=.08), bx("in", cx-.235, cx+.235, .07, .3, .232, .428, BOX, mode="sub"),
             bx("groove", cx-.3, cx+.3, .105, .115, .455, .475, BOX, mode="sub"), bx("lip_f", cx-.285, cx+.285, .19, .235, .435, .475, "#8f4d2a"), bx("lip_b", cx-.285, cx+.285, .19, .235, .185, .225, "#8f4d2a")]
        boxes.append(grp(f"box_{sg}", b))
    poles_w, poles_r = [], []
    for j, y in enumerate((.42, .78, 1.14)):
        for i in range(7):
            a, b = -1.57 + i*3.14/7, -1.57 + (i+1)*3.14/7
            (poles_w if i % 2 == 0 else poles_r).append(cyl(f"pole{j}_{i}", [(a+b)/2, y, .095], .052, b-a, W if i % 2 == 0 else RED, axis="x"))
        for s in (-1, 1):
            slats.append(grp(f"cup{j}{s}", [bx("c", s*1.57-.04, s*1.57+.04, y-.075, y-.035, .04, .155, "#8d9195"), bx("lip", s*1.57-.04, s*1.57+.04, y-.075, y-.01, .14, .165, "#8d9195")]))
    flags = []
    for s, c in ((-1, "#d4251f"), (1, "#f4f4f0")):
        flags.append(grp(f"flag{s}", [poly("f", [(0, 0), (.22, .065), (0, .13)], -.012, .012, c)], at=[s*1.62, 1.6, 0]))
    soil, leaves, blooms = [], [], []
    r = random.Random(14)
    for s in (-1, 1):
        cx = s*1.62 + s*.14
        soil.append(bx(f"earth{s}", cx-.245, cx+.245, .06, .19, .224, .436, SOIL))
        for i in range(12):
            x = cx - .2 + .4*(i % 6)/5 + r.uniform(-.02, .02); z = .28 + .1*(i//6) + r.uniform(-.015, .015); y = .235 + r.uniform(0, .04)
            leaves.append(ball(f"bush{s}_{i}", P(x, y, z), [.14, .11, .13], GREEN if i % 3 else DARK, blend=.015))
        for i in range(14):
            x = cx - .22 + .44*(i % 7)/6 + r.uniform(-.02, .02); z = .29 + .12*(i//7) + r.uniform(-.02, .02); y = .32 + r.uniform(-.005, .045)
            blooms.append(grp(f"fl{s}_{i}", [ball(f"p{j}", P(.022*cs(72*j), 0, .022*sn(72*j)), [.038, .024, .038], "#ee7fa4" if i % 3 else "#f8c7d6") for j in range(5)] + [ball("eye", [0, .01, 0], .026, "#f4c526")], at=P(x, y, z), rotate=[30, 0, 0]))
    return "Show jump: two white wings with wooden slats and little flags, three red and white poles in cups, flower boxes at their feet", [
        layer("Lumber", "lumber", wing + poles_w, finish="painted"), layer("Lumber_red", "lumber", poles_r, finish="painted"), layer("Wood", "lumber", slats[:] + boxes),
        layer("Cloth", "cloth", flags), layer("Soil", "soil", soil), layer("Leaf", "leaf", leaves), layer("Flower", "flower", blooms)], {"setting": ["farm"]}


# ---------------------------------------------------------------- plow
@piece("plow")
def plow():
    # walking plow 2.1 m long, 1.05 m high: wooden beam and handles, steel share and mouldboard, gauge wheel in front (+x)
    WOOD, DW, IR, ST = "#9a6434", "#7c4c28", "#56524e", "#9a9a9c"
    wood, iron = [], []
    wood.append(bent("beam", [(-.30, .40, 0), (.05, .56, 0), (.45, .50, 0), (.98, .42, 0)], .045, WOOD, f=.16))
    for s in (-1, 1):
        z = s*.20
        wood.append(bent(f"handle{s}", [(.0, .30, s*.035), (-.26, .46, s*.075), (-.74, .93, z), (-.83, .99, z), (-1.02, 1.00, z*1.08)], .028, WOOD, f=.09))
        wood.append(rod(f"grip{s}", [-.90, .995, z*1.03], [-1.06, 1.0, z*1.09], .037, DW, round_=1))
    wood += [rod("rung1", [-.63, .82, -.172], [-.63, .82, .172], .019, DW), rod("rung2", [-.45, .645, -.118], [-.45, .645, .118], .019, DW),
             rod("post", [-.06, .10, 0], [-.04, .53, 0], .04, DW)]
    iron += [rod("standard", [-.22, .11, -.01], [-.16, .48, -.01], .032, IR), rod("foot", [-.38, .085, -.01], [.18, .085, -.01], .032, IR),
             rod("brace", [-.26, .40, .0], [-.05, .34, .0], .02, IR)]
    # mouldboard: a sheet rolled about an axis along the beam, cut to its outline seen from the side
    outline = [(-.56, .30), (-.36, .09), (.06, .05), (.20, .16), (.12, .37), (-.14, .43)]
    mb = grp("mouldboard", [cyl("out", [-.18, .34, -.20], .345, 1.2, ST, axis="x"), cyl("in", [-.18, .34, -.20], .318, 1.3, ST, axis="x", mode="sub"),
                            poly("cut", outline, -.02, .35, ST, soft=.012, mode="intersect")])
    share = grp("share", [poly("blade", [(-.20, .0), (.20, .0), (.42, .045), (.06, .115), (-.18, .085)], -.014, .014, "#c0c2c6", soft=.006)], at=[0, 0, .115], rotate=[14, 0, 0])
    steel = [mb, share, rod("land", [-.2, .06, .02], [.1, .06, .08], .03, "#8b8b8e")]
    # tail rods of the mouldboard
    steel += [rod(f"tail{i}", [-.48, .26+.04*i, .09], [-.68, .33+.075*i, .14], .013, IR, round_=1) for i in range(3)]
    iron.append(bent("coulter", [(.30, .52, .03), (.27, .30, .05), (.34, .12, .07)], .026, IR, f=.09))
    wx, wy = .66, .17
    iron += [rod("fork", [wx, .52, .075], [wx, wy, .075], .024, IR), bx("clamp", wx-.045, wx+.045, .42, .54, -.06, .095, IR, round=.15), rod("pin", [wx, .42, 0], [wx, .58, 0], .022, IR, round_=.5)]
    wheel = [torus("tyre", [wx, wy, .115], wy-.022, .022, IR, axis="z"), cyl("hub", [wx, wy, .11], .042, .07, IR, axis="z", round=.3)]
    wheel += [rod(f"spoke{i}", [wx, wy, .115], P(wx+(wy-.025)*cs(60*i), wy+(wy-.025)*sn(60*i), .115), .013, IR) for i in range(6)]
    iron += [rod("axle", [wx, wy, .06], [wx, wy, .155], .016, ST)]
    iron += [bx("nose", .92, 1.02, .355, .485, -.065, .065, IR, round=.15), rod("bar", [1.03, .30, 0], [1.03, .55, 0], .022, IR, round_=1), bent("hook", [(1.03, .33, 0), (1.05, .24, 0), (1.10, .24, 0), (1.10, .29, 0)], .018, IR, f=.04),
             bx("tie", .97, 1.05, .40, .44, -.02, .02, IR)]
    bands = [bx(f"band{i}", x-.022, x+.022, y-.06, y+.06, -.056, .056, IR, round=.2) for i, (x, y) in enumerate([(-.04, .52), (.40, .505)])]
    return "Walking plow: wooden beam and two handles, curved steel mouldboard and pointed share, coulter, small gauge wheel and hitch", [
        layer("Wood", "lumber", wood), layer("Iron", "iron", iron + bands), layer("Steel", "steel", steel), layer("Iron_wheel", "iron", wheel)], \
        {"is": "plow", "aka": ["plough"], "setting": ["farm"], "parts": {"wheel": part(["Iron_wheel"], "spin", [wx, wy, .115], [0, 0, 1])}}


# ---------------------------------------------------------------- bags and scythe
@piece("seed_bag")
def seed_bag():
    # open jute sack 58 cm high, rolled top, heaped with grain, tied cord, a few spilled seeds
    J, JD, CORD, G, G2 = "#bd9560", "#a57e4c", "#8a5f30", "#dcae52", "#c69038"
    body = [lathe("body", [0, 0, 0], [[.19, 0], [.245, .03], [.232, .09], [.195, .22], [.176, .34], [.172, .44], [.18, .50]], J),
            *[ball(f"corner{i}", [x, .035, z], [.17, .075, .15], J, blend=.05) for i, (x, z) in enumerate([(-.19, .09), (.19, .08), (-.15, -.13), (.16, -.12)])],
            ball("belly", [.03, .16, .06], [.33, .27, .3], J, blend=.08),
            *[rod(f"crease{i}", a, b, .012, JD, round_=1, mode="sub", blend=.028) for i, (a, b) in enumerate([([-.11, .06, .22], [-.165, .30, .14]), ([.13, .07, .215], [.09, .22, .205]), ([.20, .28, .05], [.15, .42, .10]), ([-.20, .20, -.02], [-.16, .40, .06])])],
            cyl("mouth", [0, .50, 0], .145, .12, "#8f6c40", mode="sub", round=.1)]
    roll = [torus("roll", [0, .488, 0], .172, .036, J), torus("edge", [.004, .515, 0], .163, .02, "#c8a26c")]
    cord = [torus("tie", [0, .405, 0], .176, .009, CORD), ball("knot", [.085, .405, .157], [.038, .03, .03], CORD),
            bent("end1", [(.085, .405, .165), (.10, .34, .185), (.096, .25, .213)], .008, CORD, f=.04), bent("end2", [(.088, .41, .162), (.135, .37, .162), (.155, .29, .17)], .008, CORD, f=.04),
            ball("tassel1", [.096, .245, .213], [.022, .032, .022], CORD), ball("tassel2", [.155, .285, .17], [.022, .032, .022], CORD)]
    heap = [lathe("heap", [0, 0, 0], [[.148, .43], [.148, .505], [.11, .552], [.05, .578], [.004, .585]], G2)]
    r = random.Random(3)
    for i in range(110):
        d = .148*math.sqrt((i+.5)/110); q = i*137.5
        y = .589 - d*d*3.6
        heap.append(ball(f"seed{i}", P(d*cs(q), y, d*sn(q)), [.027, .014, .018], G if i % 3 else "#e8c272", rotate=[r.uniform(-20, 20), r.uniform(0, 180), r.uniform(-20, 20)]))
    for i, (x, z) in enumerate([(.19, .17), (.215, .185), (.235, .165), (.22, .21), (.255, .19), (.19, .205), (.27, .165), (.245, .22), (.28, .205), (.205, .235), (.17, .19), (.305, .18)]):
        heap.append(ball(f"spill{i}", [x, .007, z], [.034, .016, .025], G if i % 3 else G2, rotate=[0, 47*i, 0]))
    heap.append(ball("spill_up", [.228, .018, .188], [.032, .016, .024], G, rotate=[10, 20, 12]))
    return "Seed bag: open jute sack with a rolled top and tied cord, heaped with golden grain, a few seeds spilled at its foot", [
        layer("Canvas", "canvas", body + roll, rough=.95, hollow=True), layer("Rope", "rope", cord), layer("Rice_seed", "rice", heap, rough=.6)], {"setting": ["farm", "garden"]}


@piece("fertilizer_bag")
def fertilizer_bag():
    # closed paper sack 65 cm high, 46 wide: pillow shaped, stitched flat ends, a blank sewn panel
    C, D, S_ = "#e2cfa6", "#c9b283", "#9c8154"
    body = [bx("core", -.215, .215, .012, .60, -.062, .062, C, round=.9),
            ball("belly", [0, .27, 0], [.41, .46, .185], C, blend=.07), ball("low", [0, .10, 0], [.47, .17, .17], C, blend=.05),
            bx("foot", -.228, .228, 0, .05, -.05, .05, C, round=.6, blend=.04),
            *[rod(f"fold{i}", a, b, .007, D, round_=1, mode="sub", blend=.02) for i, (a, b) in enumerate([([-.19, .55, .065], [-.14, .46, .09]), ([.19, .56, .065], [.15, .49, .088]), ([-.205, .08, .08], [-.13, .13, .10]), ([.205, .07, .08], [.14, .10, .105])])]]
    top = [grp("top", [bx("flap", -.215, .215, .585, .655, -.022, .022, C, round=.35), ball("dip", [0, .683, 0], [.3, .06, .2], C, mode="sub", blend=.02),
                       bx("stitch_f", -.20, .20, .615, .622, .018, .04, S_, mode="sub"), bx("stitch_b", -.20, .20, .615, .622, -.04, -.018, S_, mode="sub")]),
           bx("fold", -.222, .222, .575, .605, -.036, .036, D, round=.7)]
    stitch = [bx(f"st{i}", -.19+.03*i, -.172+.03*i, .586, .592, .033, .040, S_) for i in range(13)]
    panel = [bx("panel", -.135, .135, .17, .43, .050, .100, "#ead9b4", round=.06)]
    for i in range(10):
        x = -.117 + .026*i
        panel += [bx(f"sb{i}", x-.008, x+.008, .185, .192, .097, .104, S_), bx(f"stp{i}", x-.008, x+.008, .408, .415, .097, .104, S_)]
    for i in range(8):
        y = .210 + .026*i
        panel += [bx(f"sl{i}", -.121, -.114, y-.008, y+.008, .097, .104, S_), bx(f"sr{i}", .114, .121, y-.008, y+.008, .097, .104, S_)]
    return "Fertilizer bag: closed pillow-shaped paper sack with a folded stitched top and a blank sewn panel", [
        layer("Paper", "paper", body + top), layer("Paper_panel", "paper", panel), layer("Cotton", "cotton", stitch)], {"setting": ["farm", "garden"]}


@piece("scythe")
def scythe():
    # snath 1.65 m, blade 0.85 m: S-bent wooden shaft, two grips, long crescent blade set at its top
    WOOD, DW, ST, IR = "#a36a38", "#86522a", "#b9bdc2", "#6f7276"
    snath = [spl("snath", [[-.02, .03, 0, .030], [.17, .27, 0, .026], [.28, .60, 0, .027], [.31, .95, 0, .027], [.42, 1.26, 0, .027], [.55, 1.45, 0, .029]], WOOD),
             ball("butt", [-.022, .030, 0], [.066, .066, .066], DW)]
    grips = []
    for i, (x, y, dx, dz) in enumerate([(.29, .66, -.05, .17), (.19, .33, -.04, .16)]):
        grips += [rod(f"grip{i}", [x, y, 0], [x+dx, y+.02, dz], .021, DW, round_=1), ball(f"end{i}", [x+dx, y+.02, dz], .052, DW), torus(f"ferrule{i}", [x, y, 0], .03, .008, IR)]
    collar = [rod("collar", [.515, 1.385, 0], [.565, 1.485, 0], .042, IR), rod("ring", [.51, 1.375, 0], [.522, 1.40, 0], .047, "#55585c")]
    # crescent: tang at the collar (x .55), the point far to the left and low
    R = .80; cx, cy = .06, .74
    edge = horn("blade", [cx, cy, 0], R, .155, .012, 53, 116, .018, ST)
    spine = horn("spine", [cx, cy, 0], R+.004, .026, .012, 53, 114, .030, IR)
    tang = [rod("tang", [.545, 1.45, 0], P(cx+(R-.055)*cs(55), cy+(R-.055)*sn(55), 0), .022, IR, round_=1)]
    return "Scythe: bent wooden snath with two grips, a long curved steel blade with a stiffening back at its top", [
        layer("Wood", "lumber", snath + grips), layer("Iron", "iron", collar + tang), layer("Steel", "steel", [edge, spine])], {"mount": "held", "setting": ["farm"]}


# ---------------------------------------------------------------- repair: lemon meringue pie
def swirl(n, s, hand):
    """One curl of meringue along +y: a broad foot drawn up and hooked over, its thin end toasted."""
    pts = [[0, -.008*s, 0, .019*s], [.001, .009*s, 0, .0115*s], [.008*s, .0175*s, .003*s*hand, .0052*s], [.020*s, .0175*s, .011*s*hand, .0016*s]]
    W, T = "#fdf8ea", "#dda660"
    mid = [(pts[2][i]+pts[3][i])/2 for i in range(4)]
    toast = [[mid[0], mid[1]+.0003*s, mid[2], mid[3]*1.0], [*pts[3][:3], pts[3][3]*1.05]]
    return [fine("curl", [spl("c", pts, W)], 10), fine("toast", [spl("t", toast, T, blend=.01)], 10)]


@piece("lemon_meringue_pie")
def lemon_meringue_pie():
    # 24 cm, 10 cm high at the crown: yellow curd under a domed mound of curled white meringue peaks with toasted tips, glass dish
    W = "#fdf8ea"
    mnd = [lathe("mound", [0, 0, 0], [[.088, .038], [.096, .046], [.084, .060], [.058, .073], [.03, .081], [.003, .084]], W)]
    def ringof(n, count, R, y, lean, s, a0, hand, turn):
        return [grp(f"{n}{i}", [grp("lean", [grp("spin", swirl("s", s*(1 if i % 2 else .9), hand), rotate=[0, turn, 0], blend=.003)], rotate=[0, 0, -lean], blend=.009)], at=P(R*cs(q), y, R*sn(q)), rotate=[0, -q, 0], blend=.009) for i, q in enumerate(a0+360*j/count for j in range(count))]
    mnd.append(grp("crown", swirl("s", 1.4, 1), at=[0, .080, 0], rotate=[0, 30, 0], blend=.009))
    mnd += ringof("a", 5, .030, .077, 20, 1.3, 10, 1, -80)
    mnd += ringof("b", 9, .056, .065, 40, 1.3, 0, -1, -95)
    mnd += ringof("c", 14, .078, .050, 60, 1.12, 13, 1, -80)
    dmat = "clear_glass"
    return "Lemon meringue pie: a domed mound of soft curled meringue with toasted tips over yellow curd in a glass dish", [
        layer("Glass", dmat, dish("#dfe4dc")), layer("Bread", "bread", [rim()], rough=.6), layer("Fruit_filling", "fruit", [filling("#f2c531", .046)], rough=.3),
        layer("Sugar_meringue", "sugar", [grp("meringue", mnd, blend=.008)], rough=.6)], dict(KIT)


run(__file__)
