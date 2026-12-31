"""Grow sheet 35, rows 5-6: flowers and small plants. Stems are straight capsules, leaves flat ellipsoids: no splines."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

G, G2, G3, VEIN, SOIL = "#78bc4c", "#66a840", "#90cc5c", "#c2e48e", "#8a5e3c"
TAU = math.tau


def add(a, *b): return [a[i] + sum(v[i] for v in b) for i in range(3)]
def mul(a, s): return [q*s for q in a]
def way(yaw, elev): return [cs(elev)*sn(yaw), sn(elev), cs(elev)*cs(yaw)]


def turned(n, kids, at, rot, **k): return grp(n, kids, at=P(*at), rotate=P(*rot), **k)


def rolled(n, kids, at, yaw, elev, roll, **k):
    return turned(n, [turned("roll", kids, [0, 0, 0], [0, 0, roll])] if roll else kids, at, [-elev, yaw, 0], **k)


def lens(n, L, W, h, c, y=0, **k):
    """Pointed oval in the x-z plane from z=0 to z=L, width W, height h."""
    a, b = W/2, L/2; R = (a*a+b*b)/(2*a)
    return grp(n, [cyl("a", [R-a, y, b], R, h, c, round=0), cyl("b", [a-R, y, b], R, h, c, round=0, mode="intersect")], **k)


def blade(n, base, yaw, elev, L, W, t, c, sag=0.0, rib=None, roll=0):
    """Pointed leaf or petal from base; sag > 0 its ends bend down, < 0 they curl up."""
    if abs(sag) < 1e-4: kids = [lens("shape", L, W, t, c)]
    else:
        Rc = ((L/2)**2 + sag*sag)/(2*abs(sag))
        cy = sag - Rc if sag > 0 else sag + Rc
        out, inn = (Rc, Rc - t) if sag > 0 else (Rc + t, Rc)
        kids = [ball("out", [0, cy, L/2], 2*out, c), ball("in", [0, cy, L/2], 2*inn, c, mode="sub"),
                lens("cut", L, W, abs(sag)*2 + t*4, c, y=0, mode="intersect", blend=t*.5)]
    if rib: kids.append(box("rib", [0, 0, L*.46], [max(W*.045, t*.5), L, L*.86], rib, mode="seam", blend=t*.3))
    return rolled(n, kids, base, yaw, elev, roll)


def spoon(n, base, yaw, elev, L, W, d, c, cup=.42, notch=False, roll=0):
    """Cupped petal with a soft rim: a flat ellipsoid with a second one taken out of its upper face."""
    kids = [ball("out", [0, 0, L/2], [W, d, L], c), ball("in", [0, d*cup, L*.53], [W*.86, d*.9, L*.84], c, mode="sub")]
    if notch: kids.append(ball("notch", [0, 0, L*1.01], [W*.16, d*3, L*.17], c, mode="sub", blend=d*.1))
    return rolled(n, kids, base, yaw, elev, roll)


def strap(n, pts, w, t, c, roll=None):
    """Long flat leaf along a polyline: overlapping flat ellipsoids, its face turned a little to the front."""
    kids = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = [b[j]-a[j] for j in range(3)]; l = math.dist(a, b); yaw = math.degrees(math.atan2(v[0], v[2])); el = math.degrees(math.asin(v[1]/l))
        mid = [(a[j]+b[j])/2 + (v[j]*.14 if i == 0 else 0) for j in range(3)]
        ro = 55*sn(yaw) if roll is None else roll
        ln = l*(1.2 if i == 0 else 1.5)
        kids.append(rolled(f"seg{i}", [ball("s", [0, 0, 0], P(w*(.75 if i == 0 else .7 if i == len(pts)-2 else 1), t, ln), c)], mid, yaw, el, ro, blend=t*.9))
    kids.append(rod("core", mid, [b[j] + (b[j]-a[j])*.21 for j in range(3)], t*.5, c, round_=1))
    return grp(n, kids)


def oval(n, base, yaw, el, L, W, t, c, rib=VEIN, roll=None):
    """Broad pointed leaf: two discs' overlap, a capsule to its tip, a groove for the midrib."""
    k = [lens("blade", L, W, t, c), rod("core", [0, 0, L*.3], [0, 0, L*.95], t*.48, c, round_=1)]
    if rib: k.append(box("rib", [0, 0, L*.45], [max(W*.04, t*.45), L, L*.74], rib, mode="seam", blend=t*.3))
    return rolled(n, k, base, yaw, el, 45*sn(yaw) if roll is None else roll)


def lstrap(n, pts, w, t, c, roll=None):
    """strap() for plants with many leaves: flat boxes, the last length pointed."""
    kids = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = [b[j]-a[j] for j in range(3)]; l = math.dist(a, b); yaw = math.degrees(math.atan2(v[0], v[2])); el = math.degrees(math.asin(v[1]/l))
        ro = 55*sn(yaw) if roll is None else roll
        if i == len(pts)-2:
            seg = [lens("tip", l*1.55, w, t, c)]; at = [a[j] - v[j]*.35 for j in range(3)]
            kids.append(rod("core", a, [b[j] + v[j]*.12 for j in range(3)], t*.5, c, round_=1))
        else:
            seg = [box("s", [0, 0, 0], [w*(.75 if i == 0 else 1), t, l*1.12], c, round=.9)]; at = [(a[j]+b[j])/2 for j in range(3)]
        kids.append(rolled(f"seg{i}", seg, at, yaw, el, ro))
    return grp(n, kids)


def facing(n, kids, base, turn, tilt=25, **k):
    """A leaf made along +z, hung so that its face looks to the front; turn: 0 points down, 90 to the right."""
    return turned(n, [turned("flat", kids, [0, 0, 0], [90 - tilt, 0, 0])], base, [0, 0, turn], **k)


def mound(r, h, seed=1, lumps=9):
    q = random.Random(seed)
    s = [lathe("mound", [0, 0, 0], [[r, 0], [r*.9, h*.45], [r*.55, h*.85], [r*.1, h]], SOIL)]
    for i in range(lumps):
        a, d = i*2.4, r*(.45 + .5*q.random())
        s.append(ball(f"lump{i}", [d*math.sin(a), h*.45*(1.3 - d/r), d*math.cos(a)], [r*.22, h*.55, r*.2], "#7a5133" if i % 2 else "#9b6d47", blend=r*.03))
    return s


def big(shapes): return shapes   # no splines here, so nothing needs building larger


def done(about, soil=None, leaf=None, flower=None, extra=(), mount="ground", **tags):
    L = []
    if soil: L.append(layer("Soil", "soil", big(soil), rough=.95))
    if leaf: L.append(layer("Leaf", "leaf", big(leaf), rough=.7))
    if flower: L.append(layer("Flower", "flower", big(flower), rough=.6))
    for n, m, s in extra: L.append(layer(n, m, big(s)))
    return about, L, {"mount": mount, "setting": ["garden"], **tags}


def stem(n, pts, r0, r1, c=G2, m=2):
    cur = curve3(pts); N = m*(len(pts)-1)
    q = [cur(i/N) for i in range(N+1)]
    return grp(n, [rod(f"r{i}", a, b, r0 + (r1-r0)*(i+.5)/N, c, round_=1) for i, (a, b) in enumerate(zip(q, q[1:]))])


# ------------------------------------------------------------------ hydrangea
def mophead(n, at, R, c, body, lean, q):
    kids = [ball("body", [0, 0, 0], [R*1.62, R*1.42, R*1.62], body)]
    N = 10
    for i in range(N):
        ny = 1 - (i + .5)/N*1.5; rr = math.sqrt(max(0, 1-ny*ny)); a = i*2.39996
        nv = [rr*math.sin(a), ny, rr*math.cos(a)]
        p = [nv[0]*R*.83, nv[1]*R*.72, nv[2]*R*.83]
        tilt = math.degrees(math.acos(ny)); sp = q.uniform(0, 90); col = c[i % len(c)]
        cross = [ball("a", [0, 0, 0], [R*1.14, R*.22, R*.60], col, rotate=[0, sp, 0]), ball("b", [0, 0, 0], [R*.60, R*.22, R*1.14], col, rotate=[0, sp, 0])]
        kids.append(turned(f"floret{i}", cross, p, [tilt, math.degrees(a), 0]))
    return turned(n, kids, at, lean)


@piece("hydrangea")
def hydrangea():
    # life size: bush 75 cm wide, 58 cm high; mop heads 21 cm
    q = random.Random(3)
    blue, lilac = (["#7f9fe6", "#8fb0ee", "#7392dc"], "#5f7cc4"), (["#a98ad8", "#b89ae2", "#9a7ccc"], "#8265b4")
    heads = [(-.04, .46, -.11, blue), (.20, .39, -.07, lilac), (-.22, .38, -.04, blue), (.02, .33, .09, blue), (-.18, .23, .15, lilac), (.17, .22, .16, lilac)]
    fl, lf = [], []
    for i, (x, y, z, (c, b)) in enumerate(heads):
        fl.append(mophead(f"head{i}", [x, y, z], .108, c, b, [z*90, 0, -x*80], q))
        lf.append(stem(f"stem{i}", [(x*.1, .02, z*.1), (x*.5, y*.55, z*.5), (x, y-.03, z)], .010, .007, m=1))
    for i in range(8):
        ring = i % 3; a = i*TAU/8*1.0 + ring*.1
        yaw = math.degrees(a) + q.uniform(-8, 8)
        r0, y, el, L = [(.20, .11, 4, .21), (.14, .20, 20, .20), (.08, .16, 34, .22)][ring]
        base = [r0*sn(yaw), y, r0*cs(yaw)]
        lf.append(rod(f"ls{i}", [0, .02, 0], add(base, mul(way(yaw, el), .015)), .007, G2, round_=1))
        lf.append(oval(f"leaf{i}", base, yaw, el - 6, L*1.08, L*.74, .014, [G, G2, G3][ring], rib=None))
    return done("Hydrangea bush: eight round mop heads of small four-petalled florets, blue and lilac, over broad veined leaves, on a patch of soil.",
                soil=mound(.27, .05, 2, 6), leaf=lf, flower=fl)


# ------------------------------------------------------------------ peony
def peony_bloom(n, at, rot, s, q):
    PALE, MID, DEEP = "#f7b6cc", "#ef8fb1", "#e26b97"
    k = [ball("cup", [0, .012*s, 0], [.066*s, .045*s, .066*s], DEEP)]
    for ring, (num, r0, y, el, L, W, c) in enumerate([(5, .012, .000, 10, .070, .082, MID), (5, .012, .008, 44, .062, .070, PALE),
                                                      (3, .008, .014, 72, .048, .064, MID)]):
        for i in range(num):
            yaw = i*360/num + ring*27 + q.uniform(-7, 7)
            if ring:
                v = way(yaw, el)
                k.append(ball(f"p{ring}_{i}", [r0*s*sn(yaw) + v[0]*L*s*.45, y*s + v[1]*L*s*.45, r0*s*cs(yaw) + v[2]*L*s*.45], [W*s*.82, .017*s, L*s*.92], c, rotate=[-el, yaw, 0]))
                continue
            k.append(spoon(f"p{ring}_{i}", [r0*s*sn(yaw), y*s, r0*s*cs(yaw)], yaw, el + q.uniform(-4, 4), L*s, W*s, .022*s, c, notch=False, roll=q.uniform(-10, 10)))
    k.append(ball("heart", [0, .028*s, 0], [.026*s, .052*s, .026*s], "#f2b03c"))
    return turned(n, k, at, rot)


def leaflets(n, base, yaw, el, L, c, q):
    """Three narrow pointed leaflets on one short stalk."""
    end = add(base, mul(way(yaw, el), L*.3))
    k = [rod("stalk", base, end, .004, G2, round_=1)]
    for i, (dy, f) in enumerate(((0, 1), (40, .80), (-40, .80))):
        k.append(oval(f"l{i}", add(base, mul(way(yaw, el), L*.22)), yaw+dy, el - abs(dy)*.15, L*f, L*f*.32, .010, c, rib=None))
    return grp(n, k)


@piece("peony")
def peony():
    # life size: bush 70 cm wide, 62 cm high; blooms 14-16 cm
    q = random.Random(5)
    heads = [((-.03, .52, -.10), (14, 0, 4), 1.08), ((-.25, .37, .02), (38, -35, 0), 1.0), ((.24, .34, .03), (40, 38, 0), 1.0), ((.02, .27, .17), (52, 4, 0), 1.12), ((.17, .46, -.12), (20, 30, -12), .8)]
    fl, lf = [], []
    for i, (at, rot, s) in enumerate(heads):
        fl.append(peony_bloom(f"bloom{i}", at, rot, s, q))
        lf.append(stem(f"stem{i}", [(at[0]*.12, .02, at[2]*.12), (at[0]*.55, at[1]*.6, at[2]*.55-.01), (at[0], at[1]+.008, at[2]-.008)], .010, .009, m=1))
    bud = (.27, .55, -.04)
    lf.append(stem("bud_stem", [(.02, .02, -.02), (.16, .36, -.06), bud], .008, .006, m=1))
    fl += [ball("bud", [bud[0], bud[1]+.022, bud[2]], [.05, .056, .05], "#ee80a8")]
    lf += [spoon(f"sepal{i}", [bud[0], bud[1]-.006, bud[2]], i*120+20, 62, .048, .034, .016, G) for i in range(3)]
    for i in range(6):
        yaw = i*360/6 + (i % 2)*9; low = i % 2
        y = .10 if low else .20; r = .08 if low else .05
        base = [r*sn(yaw), y, r*cs(yaw)]
        lf.append(rod(f"ls{i}", [0, .02, 0], base, .0055, G2, round_=1))
        lf.append(leaflets(f"leaf{i}", base, yaw, 12 if low else 30, .21 if low else .19, G if low else G2, q))
    return done("Peony bush: five full ruffled pink blooms with golden hearts and a bud above deeply divided pointed leaves, on a patch of soil.",
                soil=mound(.22, .045, 4, 6), leaf=lf, flower=fl)


# ------------------------------------------------------------------ chrysanthemum
def mum(n, at, rot, s):
    k = [ball("base", [0, .006*s, 0], [.052*s, .038*s, .052*s], "#e59a12")]
    for i, (num, r, y, el, L, c) in enumerate([(11, .030, .008, 14, .052, "#f6b51e"), (8, .021, .022, 44, .048, "#fac127"), (5, .010, .032, 70, .040, "#fccb33")]):
        for j in range(num):
            az = i*13 + j*360/num
            a = [sn(az)*(r - L*.34*cs(el))*s, (y - L*.34*sn(el))*s, cs(az)*(r - L*.34*cs(el))*s]
            b = [sn(az)*(r + L*.34*cs(el))*s, (y + L*.34*sn(el))*s, cs(az)*(r + L*.34*cs(el))*s]
            k.append(rod(f"ring{i}_{j}", a, b, .0085*s, c if j % 2 else "#f4ac18", round_=1))
    k.append(ball("heart", [0, .034*s, 0], [.022*s, .018*s, .022*s], "#e8960f"))
    return turned(n, k, at, rot)


def lobed(n, base, yaw, el, L, c):
    """Deeply lobed chrysanthemum leaf."""
    k = [lens("mid", L, L*.34, .008, c), rod("core", [0, 0, L*.3], [0, 0, L*.96], .0038, c, round_=1)]
    for i, (z, a, f) in enumerate(((.30, 50, .46), (.30, -50, .46), (.56, 42, .38), (.56, -42, .38))):
        v = way(a, 0)
        k.append(rod(f"lobe{i}", [0, 0, L*z], [v[0]*L*f*.8, 0, L*z + v[2]*L*f*.8], .0058, c, round_=1))
    return turned(n, k, base, [-el, yaw, 40*sn(yaw)])


@piece("chrysanthemum")
def chrysanthemum():
    # life size: bush 52 cm wide, 45 cm high; heads 11 cm
    q = random.Random(7)
    heads = [((-.10, .37, -.10), (16, -20, 0), 1.0), ((.07, .38, -.11), (14, 15, 0), 1.0), ((-.19, .29, -.01), (30, -50, 0), 1.0), ((.19, .30, -.02), (30, 48, 0), 1.0),
             ((.00, .31, .01), (30, 0, 0), 1.15), ((-.09, .22, .11), (48, -22, 0), 1.05), ((.11, .22, .11), (46, 28, 0), 1.0)]
    fl, lf = [], []
    for i, (at, rot, s) in enumerate(heads):
        fl.append(mum(f"head{i}", at, rot, s))
        lf.append(stem(f"stem{i}", [(at[0]*.15, .02, at[2]*.15), (at[0]*.6, at[1]*.6, at[2]*.6-.01), (at[0], at[1]+.004, at[2]-.004)], .007, .006, m=1))
    for i, p in enumerate(((-.25, .24, .03), (.25, .23, .02), (.15, .39, -.05), (-.02, .43, -.07), (.20, .16, .10))):
        lf.append(stem(f"bstem{i}", [(p[0]*.2, .06, p[2]*.2), (p[0]*.7, p[1]*.75, p[2]*.7), p], .005, .004, m=1))
        fl.append(ball(f"bud{i}", p, [.030, .028, .030], "#f2ae1c"))
        fl.append(ball(f"budtip{i}", [p[0], p[1]+.012, p[2]], [.016, .014, .016], "#fccb33"))
    for i in range(10):
        yaw = i*137.5; y = .05 + .055*(i % 3); r = .07 - .012*(i % 3)
        base = [r*sn(yaw), y, r*cs(yaw)]
        lf.append(rod(f"ls{i}", [0, .012, 0], base, .006, G2, round_=1))
        lf.append(lobed(f"leaf{i}", base, yaw, 6 + 14*(i % 3), .15 - .012*(i % 3), [G2, G, "#3f7a32"][i % 3]))
    return done("Chrysanthemum bush: eight domed golden heads of many narrow incurved petals and small buds over lobed leaves, on a patch of soil.",
                soil=mound(.19, .04, 6, 6), leaf=lf, flower=fl)


# ------------------------------------------------------------------ forget-me-not
@piece("forget_me_not")
def forget_me_not():
    # life size: tuft 26 cm wide, 24 cm high; flowers 2.2 cm
    q = random.Random(11)
    sprays = [(-.095, .130, .025), (-.085, .178, -.015), (-.035, .150, .045), (.005, .198, -.045), (.040, .225, -.015), (.055, .165, .030), (.100, .140, .000), (.030, .110, .060), (-.050, .105, .065), (.095, .090, .045)]
    fl, lf = [], []
    for i, (x, y, z) in enumerate(sprays):
        lf.append(stem(f"stem{i}", [(x*.12, .012, z*.12), (x*.55, y*.66, z*.55), (x, y-.012, z-.006)], .0040, .0032, G))
        for j in range(2):
            a = j*TAU/3 + i; d = .023
            p = [x + d*math.cos(a), y + d*math.sin(a)*.8 + q.uniform(-.004, .004), z + q.uniform(-.006, .008)]
            lf.append(rod(f"ped{i}_{j}", [x, y-.014, z-.006], p, .0030, G, round_=1))
            petal = ball("petal", [0, 0, .0082], [.0136, .0052, .0150], "#7fb2f2" if (i+j) % 4 else "#9cc6f7")
            head = [ball(f"petal{k}", [.0082*sn(k*72), 0, .0082*cs(k*72)], petal["size"], petal["color"], rotate=[0, k*72, 0]) for k in range(5)] + [ball("eye", [0, .0030, 0], [.0078, .0052, .0078], "#f4bf25")]
            fl.append(turned(f"f{i}_{j}", head, p, [62 - y*120 + q.uniform(-8, 8), x*330 + q.uniform(-10, 10), 0]))
    for i in range(10):
        yaw = i*360/10 + q.uniform(-9, 9); r = .11 if i % 2 else .085; h = .045 if i % 2 else .085
        v = [sn(yaw), cs(yaw)]
        lf.append(lstrap(f"leaf{i}", [(v[0]*.008, .014, v[1]*.008), (v[0]*r*.4, h*.9, v[1]*r*.4), (v[0]*r*.9, h*1.25, v[1]*r*.9)], .024, .0060, G if i % 2 else G3))
    return done("Forget-me-not tuft: sprays of small sky-blue five-petal flowers with yellow eyes on thin stems over narrow leaves, on a patch of soil.",
                soil=mound(.085, .022, 8, 5), leaf=lf, flower=fl)


# ------------------------------------------------------------------ snowdrop
@piece("snowdrop")
def snowdrop():
    # life size: 19 cm high; drooping bells 3.4 cm
    W, W2, GR = "#f6f7f2", "#e6ebe0", "#86b84a"
    fl, lf = [], []
    heads = [((-.064, .113, .012), -55), ((-.028, .143, .030), -15), ((-.012, .082, .046), -5), ((.027, .085, .040), 20), ((.040, .152, -.008), 30), ((.070, .122, .006), 60)]
    for i, (p, yaw) in enumerate(heads):
        x, y, z = p; v = way(yaw, 0)
        neck = add(p, [0, .012, 0]); top = add(p, mul(v, -.012), [0, .028, 0])
        lf.append(stem(f"stem{i}", [(x*.12, .01, z*.12-.004), (top[0]*.62, top[1]*.6, top[2]*.6), tuple(top)], .0036, .0032, G))
        lf.append(stem(f"crook{i}", [tuple(top), tuple(add(p, mul(v, -.004), [0, .024, 0])), tuple(neck)], .0028, .0026, GR))
        lf.append(ball(f"spathe{i}", add(top, [0, .006, 0]), [.0075, .020, .0075], G3))
        bell = [ball("ovary", [0, .008, 0], [.009, .012, .009], GR)]
        for k in range(3):
            # outer petal: hangs from the ovary, swinging outward
            petal = [ball("p", [0, -.014, .0068], [.0125, .033, .0048], W, rotate=[-17, 0, 0])]
            bell.append(turned(f"outer{k}", petal, [0, .003, 0], [0, k*120, 0]))
        cup = [lathe("cup", [0, 0, 0], [[.0062, -.022], [.0060, -.012], [.004, 0]], W2), cyl("hole", [0, -.022, 0], .0040, .018, W2, mode="sub", round=0),
               grp("marks", [ball("mark", [0, -.0195, .0058], [.0048, .0055, .0022], "#5f9a3a")], repeat=rad(3, 0))]
        bell.append(turned("inner", cup, [0, .002, 0], [0, 60, 0]))
        fl.append(turned(f"bell{i}", bell, p, [-10, yaw, 0], size=1.28))
    for i, (yaw, r, h) in enumerate(((-80, .070, .070), (-40, .040, .135), (10, .050, .060), (75, .072, .075), (130, .040, .150), (-140, .045, .125), (40, .030, .130), (-10, .022, .160))):
        v = way(yaw, 0)
        lf.append(strap(f"leaf{i}", [(v[0]*.006, .008, v[2]*.006), (v[0]*r*.35, h*.62, v[2]*r*.35), (v[0]*r*.75, h*.95, v[2]*r*.75), (v[0]*r*1.25, h*.96, v[2]*r*1.25)], .0135, .0060, G2 if i % 2 else G))
    return done("Snowdrops: six single white drooping bells, each three long outer petals round a short green-marked cup, on arching stalks among narrow leaves in a patch of soil.",
                soil=mound(.050, .016, 9, 8), leaf=lf, flower=fl)


# ------------------------------------------------------------------ bluebell
def bluebell_bell(n, at, yaw, s, c):
    s *= 1.22
    prof = [[.0135*s, -.038*s], [.0100*s, -.031*s], [.0092*s, -.015*s], [.0070*s, -.004*s], [.0018*s, .001*s]]
    hole = [[.0098*s, -.046*s], [.0056*s, -.030*s], [.0050*s, -.014*s], [.0010*s, -.008*s]]
    k = [lathe("bell", [0, 0, 0], prof, c), lathe("hole", [0, 0, 0], hole, "#4a3f9e", mode="sub"),
         grp("tips", [ball("tip", [0, -.0385*s, .0145*s], [.0090*s, .0058*s, .0110*s], "#b4aefc", rotate=[-22, 0, 0])], repeat=rad(6, 0))]
    return turned(n, k, at, [-18, yaw, 0])


@piece("bluebell")
def bluebell():
    # life size: 34 cm high; three arching stems of nodding bells 4 cm long
    fl, lf = [], []
    stems = [[(-.012, .012, 0), (-.022, .19, -.005), (-.055, .285, .005), (-.130, .268, .020)],
             [(.000, .012, -.012), (.004, .21, -.030), (.035, .325, -.030), (.105, .335, -.020)],
             [(.014, .012, .008), (.034, .14, .022), (.070, .215, .040), (.145, .185, .045)]]
    spots = [[(1, -28), (.82, 26), (.63, -20), (.45, 30), (.27, -24)], [(1, 24), (.82, -26), (.63, 22), (.45, -30), (.27, 26)], [(1, 26), (.78, -24), (.55, 26), (.32, -22)]]
    for i, (pts, sp) in enumerate(zip(stems, spots)):
        lf.append(stem(f"stem{i}", pts, .0056, .0040, "#6ea656"))
        cur = curve3(pts)
        for j, (t, yaw) in enumerate(sp):
            # bells hang from the arching part
            p = cur(.45 + .55*t)
            v = way(yaw, 0)
            end = add(p, mul(v, .016), [0, -.010, 0])
            lf.append(bent(f"ped{i}_{j}", [p, add(p, mul(v, .011), [0, .003, 0]), end], .0032, "#6ea656", f=.006, seg=2))
            fl.append(bluebell_bell(f"bell{i}_{j}", add(end, [0, .002, 0]), yaw, 1.0 - .05*(j == 0), ["#857ce8", "#968ef2", "#7c72de"][(i+j) % 3]))
    for i, (yaw, r, h) in enumerate(((-90, .115, .105), (-50, .070, .150), (-10, .075, .075), (50, .085, .110), (95, .120, .120), (150, .060, .160), (-140, .070, .140), (20, .040, .170))):
        v = way(yaw, 0)
        lf.append(strap(f"leaf{i}", [(v[0]*.008, .012, v[2]*.008), (v[0]*r*.3, h*.66, v[2]*r*.3), (v[0]*r*.7, h, v[2]*r*.7), (v[0]*r*1.15, h*.82, v[2]*r*1.15)], .020, .0090, G2 if i % 2 else G))
    return done("Bluebells: three arching stems hung with nodding violet-blue bells whose tips curl back, over long strap leaves in a patch of soil.",
                soil=mound(.070, .022, 10, 9), leaf=lf, flower=fl)


def curve3(pts):
    """Point at fraction t (0..1) along a Catmull-Rom curve through pts."""
    q = [[2*pts[0][i]-pts[1][i] for i in range(3)]] + [list(p) for p in pts] + [[2*pts[-1][i]-pts[-2][i] for i in range(3)]]
    def at(t):
        n = len(pts)-1; s = min(int(t*n), n-1); u = t*n - s; a, b, c, d = q[s:s+4]
        return [.5*(2*b[i] + (c[i]-a[i])*u + (2*a[i]-5*b[i]+4*c[i]-d[i])*u*u + (3*b[i]-a[i]-3*c[i]+d[i])*u**3) for i in range(3)]
    return at


# ------------------------------------------------------------------ lily of the valley
def valley_bell(n, at, yaw, s):
    W = "#f7f8f0"
    k = [lathe("bell", [0, 0, 0], [[.0070*s, -.0145*s], [.0088*s, -.0095*s], [.0075*s, -.003*s], [.0030*s, .0005*s]], W),
         cyl("hole", [0, -.0145*s, 0], .0052*s, .014*s, "#d9dfc8", mode="sub", round=.4),
         grp("frill", [ball("f", [0, -.0142*s, .0068*s], [.0046*s, .0032*s, .0044*s], W, rotate=[-25, 0, 0])], repeat=rad(6, 0))]
    return turned(n, k, at, [-12, yaw, 0])


@piece("lily_of_the_valley")
def lily_of_the_valley():
    # life size: 26 cm high; round white bells 1.8 cm, two broad leaves and a shorter one
    fl, lf = [], []
    stems = [([(-.006, .012, .010), (-.012, .130, .014), (-.028, .215, .016), (-.082, .232, .016)], -1),
             ([(.010, .012, .014), (.020, .140, .028), (.040, .228, .022), (.085, .262, .012)], 1)]
    for i, (pts, side) in enumerate(stems):
        lf.append(stem(f"stem{i}", pts, .0048, .0030, "#8cbc52"))
        cur = curve3(pts)
        for j in range(8):
            t = .34 + .66*(j/7); p = cur(t)
            # all the bells on the one side, toward the front
            end = add(p, [side*(-.004) if j < 3 else 0, -.010, .013])
            lf.append(bent(f"ped{i}_{j}", [p, add(p, [0, .002, .010]), end], .0024, "#7cac48", f=.005, seg=2))
            fl.append(valley_bell(f"bell{i}_{j}", end, side*14, 1.42 - .52*(j/7)))
    for i, (yaw, elev, L, W, c) in enumerate(((-72, 72, .215, .078, G), (68, 70, .220, .080, G2), (178, 72, .200, .062, G3))):
        v = way(yaw, 0); base = [v[0]*.012, .030, v[2]*.012]
        lf.append(rod(f"sheath{i}", [v[0]*.003, .006, v[2]*.003], add(base, mul(way(yaw, elev), .012)), .005, G2, round_=1))
        lf.append(blade(f"leaf{i}", base, yaw, elev, L, W, .0065, c, sag=.020, rib=VEIN, roll=0 if i == 2 else 42*sn(yaw)))
    return done("Lily of the valley: two arching stems of small round white bells, all on one side, between broad upright leaves in a patch of soil.",
                soil=mound(.055, .018, 12, 8), leaf=lf, flower=fl)


# ------------------------------------------------------------------ morning glory
def trumpet(n, at, rot, s):
    s *= 1.0
    wall = .0030
    BL, PALE = "#6a6fe0", "#f2eefc"
    prof = [[.0055*s, 0], [.0075*s, .030*s], [.0150*s, .046*s], [.0340*s, .060*s], [.0490*s, .065*s]]
    k = [lathe("horn", [0, 0, 0], prof, BL), lathe("hole", [0, 0, 0], [[.0015*s, .022*s], [.0050*s, .040*s], [.0130*s, .053*s], [.0330*s, .066*s], [.0485*s, .0715*s], [.060*s, .078*s]], BL, mode="sub"),
         cyl("tube", [0, .012*s, 0], .0068*s, .030*s, PALE, round=.3),
         grp("star", [rod("ray", [0, .0430*s, .0050*s], [0, .0605*s, .0340*s], .0030*s, "#b9a8f2", round_=1)], repeat=rad(5, 0)),
         ball("throat", [0, .040*s, 0], [.020*s, .012*s, .020*s], PALE), ball("anther", [0, .050*s, 0], .006*s, "#f6d65a")]
    k += [blade(f"sepal{i}", [0, -.002*s, 0], i*72, 66, .026*s, .008*s, .003*s, G2) for i in range(5)]
    return turned(n, k, at, rot)


def heart(n, base, yaw, el, L, c):
    W = L*.84
    k = [ball("l", [-W*.20, 0, L*.27], [W*.62, .0100, L*.54], c, rotate=[0, -22, 0]), ball("r", [W*.20, 0, L*.27], [W*.62, .0100, L*.54], c, rotate=[0, 22, 0], blend=.002),
         grp("point", [lens("p", L*1.02, W*.72, .0100, c)], at=[0, 0, L*.16], blend=.002),
         box("rib", [0, 0, L*.5], [.0040, .05, L*.8], VEIN, mode="seam", blend=.0028)]
    return turned(n, k, base, [-el, yaw, 0])


@piece("morning_glory")
def morning_glory():
    # life size: two canes 85 cm, trumpet flowers 10 cm, heart leaves 9 cm
    canes, lf, fl = [], [], []
    for i, x in enumerate((-.085, .085)):
        canes += [cyl(f"cane{i}", [x, .43, -.02], .0085, .86, "#b98a55", round=.3),
                  grp("knots", [cyl("knot", [x, .43, -.02], .0108, .009, "#9a6f42", round=.5)], repeat=lin(1, 4, 1, 0, .21, 0))]
    for i, x in enumerate((-.085, .085)):
        pts = [(x*.6, .02, .0)] + [(x + .012*math.sin(k*1.7), .06 + .082*k, -.02 + .012*math.cos(k*1.7)) for k in range(10)]
        lf.append(stem(f"vine{i}", pts, .0072, .0062, m=2))
    lf.append(stem("tendril", [(.085, .72, -.01), (.15, .80, 0), (.20, .76, .02)], .0058, .0050))
    lf.append(stem("cross", [(-.085, .50, -.005), (0, .46, .035), (.085, .52, -.005)], .0058, .0050))
    flowers = [((-.175, .715, .020), (62, -42, 0), 1.35, -.085), ((.040, .575, .050), (80, 5, 0), 1.62, .085), ((.180, .390, .020), (68, 50, 0), 1.3, .085), ((-.040, .265, .055), (82, -6, 0), 1.62, -.085)]
    for i, (p, rot, s, cx) in enumerate(flowers):
        t = way(rot[1], 90-rot[0])
        base = add(p, mul(t, -.040*s))
        fl.append(trumpet(f"flower{i}", base, rot, s))
        lf.append(stem(f"fstem{i}", [(cx, base[1]-.07, -.015), tuple(add(base, mul(t, -.030), [0, -.012, 0])), tuple(add(base, mul(t, .004)))], .0062, .0056))
    bud = (-.175, .350, .010)
    lf.append(stem("budstem", [(-.085, .30, -.01), (-.13, .31, .0), bud], .0060, .0050))
    fl.append(turned("bud", [lathe("twist", [0, 0, 0], [[.004, 0], [.0125, .022], [.009, .045], [.001, .066]], "#6a6fe0"), lathe("cup", [0, 0, 0], [[.006, -.004], [.009, .012], [.004, .022]], G2),
                             ], bud, [20, 0, 42]))
    leaves = [(-.085, .14, -60, 8, .105), (.085, .16, 55, 4, .105), (-.085, .20, -140, 20, .09), (.085, .26, 20, -6, .09), (-.085, .41, -38, 0, .10), (-.085, .55, -75, 10, .09),
              (.085, .31, 120, 14, .09), (.085, .49, 46, -4, .085), (-.085, .62, 25, -8, .085), (.085, .65, 78, 12, .085), (.085, .74, -20, 6, .075), (-.085, .46, 180, 20, .08),
              (-.085, .77, -110, 24, .065), (.085, .83, 110, 20, .06)]
    for i, (x, y, yaw, el, L) in enumerate(leaves):
        sx = 1 if yaw > -10 and yaw < 160 else -1
        base = [x + sx*.035, y + .012, .004 + .004*(i % 3)]
        L *= 1.28
        lf.append(stem(f"pet{i}", [(x, y-.02, -.015), (x + sx*.018, y+.012, -.008), tuple(base)], .0062, .0056))
        k = heart(f"leaf{i}", [0, 0, 0], 0, 0, L, [G, G2, G3][i % 3])["children"]
        lf.append(facing(f"face{i}", k, base, sx*(55 + (i*23) % 50), 18 + (i*11) % 20))
    for i, (x, turn) in enumerate(((-.085, -130), (.19, 125))):
        k = heart("t", [0, 0, 0], 0, 0, .07, G3)["children"]
        lf.append(facing(f"top{i}", k, [x, .82 - .05*i, -.012 + .03*i], turn, 10))
    return done("Morning glory on two canes: a twining stem with heart leaves, four wide blue trumpet flowers with pale five-pointed stars and a twisted bud, on a patch of soil.",
                soil=mound(.16, .04, 14, 10), leaf=lf, flower=fl, extra=[("Bamboo", "bamboo", canes)])


# ------------------------------------------------------------------ honeysuckle
def cluster(n, at, yaw, pink, q):
    k = [ball("knob", [0, 0, 0], [.022, .018, .022], "#8aa848")]
    for i in range(7):
        a = yaw + (i - 3)*38 + q.uniform(-8, 8); e = [8, 48, 22, 70, 2, 55, 16, 62, 30][i]
        v = way(a, e); v2 = way(a, e - 22)
        mid = add(mul(v, .046)); end = add(mid, mul(v2, .036))
        c = ("#e2748e" if i % 2 else "#f3c34a") if pink else ("#f6cf4e" if i % 3 else "#f7e7a8")
        k += [rod(f"tube{i}", [0, 0, 0], mid, .0056, c, round_=1), rod(f"mouth{i}", mid, end, .0080, c, round_=1)]
        if i % 2 == 0:
            # the mouth: a lip curled down and a tongue up
            k.append(ball(f"lip{i}", add(end, mul(way(a, e - 75), .007)), [.013, .0096, .025], "#f9e6a0", rotate=[62 - e, a, 0]))
            k.append(ball(f"hood{i}", add(end, mul(way(a, e + 20), .006)), [.016, .0096, .026], c, rotate=[-e - 15, a, 0]))
            for j, da in enumerate((-14,)):
                s = add(end, mul(way(a + da, e - 20), .036))
                k += [rod(f"thread{i}_{j}", end, s, .0042, "#f4ead0", round_=1), ball(f"pollen{i}_{j}", s, .0110, "#e8a62c")]
    return grp(n, k, at=P(*at))


@piece("honeysuckle")
def honeysuckle():
    # life size: bush 68 cm wide, 66 cm high; flower tubes 7 cm
    q = random.Random(15)
    lf, fl = [], []
    clusters = [((-.17, .545, .00), -35, True), ((.20, .405, .02), 40, True), ((-.085, .325, .10), -5, False), ((.135, .215, .10), 25, True), ((-.26, .33, .02), -70, False)]
    for i, (at, yaw, pink) in enumerate(clusters):
        fl.append(cluster(f"cluster{i}", at, yaw, pink, q))
    branches = [[(-.015, .03, 0), (-.08, .28, -.02), (-.17, .545, .00)], [(.015, .03, 0), (.09, .24, -.01), (.20, .405, .02)], [(0, .03, .01), (-.02, .20, .06), (-.085, .325, .10)],
                [(.01, .03, .02), (.05, .15, .08), (.135, .215, .10)], [(-.02, .03, 0), (-.14, .18, .02), (-.26, .33, .02)], [(0, .03, -.02), (.04, .36, -.07), (.13, .645, -.04)],
                [(-.01, .03, -.02), (-.03, .31, -.11), (-.015, .55, -.10)], [(.02, .03, -.01), (.20, .17, -.06), (.31, .27, -.05)]]
    for i, pts in enumerate(branches[:7]):
        lf.append(stem(f"branch{i}", pts, .0095, .0055, "#948446"))
        cur = curve3(pts)
        ts = [.38, .62, .86] if i not in (3, 6) else [.5, .8]
        for j, t in enumerate(ts):
            p = cur(t); a = i*47 + j*90
            for m, s in enumerate((0, 180)):
                L = .112 - .030*t
                lf.append(oval(f"leaf{i}_{j}_{m}", p, a + s, 16 + 20*t, L, L*.58, .0100, [G, G2, G3][(i+j) % 3]))
        if i >= 5:
            tip = pts[-1]
            for m in range(3):
                lf.append(oval(f"tip{i}_{m}", tip, m*120 + i*30, 50, .07, .036, .0095, G3, rib=None))
            fl.append(turned(f"bud{i}", [ball("b", [0, .022, 0], [.012, .034, .012], "#e9b344")], tip, [15, i*50, 0]))
    return done("Honeysuckle bush: woody stems with paired oval leaves and whorls of slender curling yellow and pink tubes with long stamens, on a patch of soil.",
                soil=mound(.15, .038, 16, 10), leaf=lf, flower=fl)


# ------------------------------------------------------------------ jasmine
def jas(n, at, rot, s):
    W = "#fbfaf2"
    k = [blade(f"petal{i}", [0, 0, 0], i*72, 12, .032*s, .0150*s, .0034*s, W if i % 2 else "#f4f3e8", sag=-.0035*s) for i in range(5)]
    k += [ball("eye", [0, .0025*s, 0], [.0105*s, .006*s, .0105*s], "#e9d24a"), ball("dot", [0, .0058*s, 0], .0045*s, "#d9a826"),
          lathe("tube", [0, 0, 0], [[.0024*s, -.022*s], [.0046*s, .000]], "#dfe6c4")]
    return turned(n, k, at, rot, size=1.32)


@piece("jasmine")
def jasmine():
    # a cut sprig 30 cm high with stars 6 cm across
    lf, fl = [], []
    main = [(-.012, .004, 0), (.000, .10, -.006), (.010, .19, -.020), (.030, .285, -.030)]
    lf.append(stem("main", main, .0064, .0046, "#7cb044"))
    flowers = [((-.092, .160, .020), (64, -28, 0), 1.0), ((.000, .228, .012), (60, -4, 0), 1.08), ((.004, .140, .040), (74, 6, 0), 1.12),
               ((-.060, .098, .046), (76, -20, 0), 1.0), ((.082, .128, .024), (68, 30, 0), 1.08), ((.066, .197, -.008), (50, 36, 0), .84)]
    for i, (p, rot, s) in enumerate(flowers):
        t = way(rot[1], 90-rot[0]); base = add(p, mul(t, -.028*s))
        root = curve3(main)([.36, .58, .30, .20, .26, .50][i])
        lf.append(stem(f"fstem{i}", [root, tuple(add(mul(add(root, base), .5), [0, .012, -.008])), tuple(add(base, mul(t, .003)))], .0040, .0034, "#7cb044"))
        fl.append(jas(f"flower{i}", p, rot, s))
    for i, (p, lean) in enumerate((((.040, .286, -.028), (6, 0, -8)), ((.012, .266, -.024), (0, 0, 24)), ((.064, .262, -.028), (0, 0, -34)), ((.098, .178, .0), (0, 0, -62)), ((.040, .085, .04), (20, 0, -75)), ((.108, .200, -.015), (0, 0, -40)))):
        root = curve3(main)(max(.1, min(1, (p[1]-.06)/.285)))
        lf.append(stem(f"budstem{i}", [tuple(root), tuple(add(mul(add(root, p), .5), [.004, -.006, 0])), p], .0038, .0032, "#7cb044"))
        fl.append(turned(f"bud{i}", [lathe("b", [0, 0, 0], [[.0022, 0], [.0030, .012], [.0070, .024], [.0050, .034], [.0008, .040]], "#f6f5ea")], p, lean))
    for i, (y, yaw, el, L) in enumerate(((.060, -78, 22, .105), (.062, 76, 18, .105), (.110, -110, 36, .095), (.125, 100, 34, .090), (.190, -80, 42, .080), (.195, 70, 16, .100), (.245, 120, 40, .060), (.230, -130, 50, .055), (.085, 180, 30, .09))):
        on = curve3(main)(min(1, y/.285))
        base = add(on, mul(way(yaw, el), .020))
        lf.append(rod(f"pet{i}", on, add(base, mul(way(yaw, el), .006)), .0024, G2, round_=1))
        lf.append(blade(f"leaf{i}", base, yaw, el, L, L*.56, .0060, [G2, G, "#589a38"][i % 3], sag=L*.09, rib=VEIN, roll=55*sn(yaw)))
    return done("Jasmine sprig: white five-petal star flowers with yellow eyes and slim buds on a green stem with broad pointed leaves.",
                leaf=lf, flower=fl, mount="surface")


# ------------------------------------------------------------------ cherry blossom branch
def sakura(n, at, rot, s):
    k = []
    for i in range(5):
        k.append(spoon(f"petal{i}", [0, 0, 0], i*72, 16, .029*s, .027*s, .0085*s, "#f9c3d3" if i % 2 else "#f7b4c8", notch=True))
    k += [ball("eye", [0, .003*s, 0], [.014*s, .008*s, .014*s], "#d95a86"),
          grp("stamen", [rod("t", [0, .003*s, 0], [0, .014*s, .0095*s], .0009*s, "#d95a86", round_=1), ball("a", [0, .0145*s, .0100*s], .0044*s, "#f4bb34")], repeat=rad(7, 0))]
    return turned(n, k, at, rot, size=1.38)


@piece("cherry_blossom_branch")
def cherry_blossom_branch():
    # a branch 55 cm long, rising from its cut end at the left; blossoms 5.5 cm
    BARK, BARK2 = "#7a5540", "#8f6a50"
    main = [(-.240, .016, 0), (-.140, .085, .004), (-.030, .140, -.006), (.075, .230, -.004), (.175, .330, -.012)]
    wood = [stem("main", main, .0155, .0055, BARK, m=3), ball("cut", [-.240, .016, 0], [.030, .030, .030], "#b08a66")]
    twigs = [[(-.160, .072, .002), (-.175, .150, .0), (-.180, .215, .006)], [(-.080, .114, 0), (-.085, .175, .012), (-.135, .200, .020)],
             [(-.040, .135, -.004), (-.030, .210, .008), (-.015, .260, .012)], [(.020, .180, -.004), (.050, .195, .020), (.100, .170, .032)],
             [(.000, .158, -.004), (.010, .100, .016), (-.025, .055, .030)], [(.075, .230, -.004), (.060, .290, -.008), (.045, .345, -.004)],
             [(.135, .290, -.008), (.185, .275, .006), (.215, .245, .014)], [(.175, .330, -.012), (.200, .365, -.014), (.232, .392, -.014)]]
    for i, t in enumerate(twigs):
        wood.append(stem(f"twig{i}", t, .0062, .0030, BARK2, m=3))
    fl, lf = [], []
    blooms = [((-.195, .150, .030), (80, -18, 0), 1.05), ((-.115, .198, .040), (70, -8, 0), 1.0), ((-.020, .262, .038), (68, 0, 0), 1.08), ((.040, .210, .050), (76, 6, 0), 1.04),
              ((-.040, .142, .050), (84, -4, 0), 1.08), ((-.035, .060, .052), (86, -10, 0), 1.06), ((.052, .345, .020), (52, 4, 0), 1.0), ((.110, .168, .046), (80, 26, 0), .95),
              ((.212, .248, .030), (82, 34, 0), .98), ((.140, .300, .018), (62, 22, 0), .9), ((.065, .290, -.035), (60, 160, 0), .9), ((-.150, .120, -.035), (80, 190, 0), .9)]
    for i, (p, rot, s) in enumerate(blooms):
        t = way(rot[1], 90-rot[0])
        base = add(p, mul(t, -.010))
        cur = [curve3(x) for x in twigs + [main]]
        near = min((c(k/20) for c in cur for k in range(21)), key=lambda q: math.dist(q, base))
        wood.append(rod(f"ped{i}", near, base, .0028, BARK2, round_=1))
        fl.append(sakura(f"bloom{i}", p, rot, s))
    for i, (p, lean) in enumerate((((-.182, .220, .006), (10, 0, 15)), ((-.212, .170, .000), (0, 0, 55)), ((.232, .394, -.014), (0, 0, -35)), ((.200, .385, -.012), (0, 0, 20)),
                                   ((.000, .085, .020), (60, 0, -80)), ((.135, .200, .015), (30, 0, -60)))):
        near = min((curve3(x)(k/20) for x in twigs + [main] for k in range(21)), key=lambda q: math.dist(q, p))
        wood.append(rod(f"budped{i}", near, p, .0026, BARK2, round_=1))
        fl.append(turned(f"bud{i}", [ball("b", [0, .010, 0], [.017, .022, .017], "#ee7fa3"), lathe("cup", [0, 0, 0], [[.0028, -.004], [.0070, .006]], "#a8483c")], p, lean))
    for i, (p, yaw, el) in enumerate((((-.180, .215, .006), -40, 62), ((.232, .392, -.014), 70, 52), ((.215, .245, .014), 100, 8), ((-.140, .085, .0), -120, 40), ((.175, .330, -.012), 20, 70), ((.045, .345, -.004), -80, 60))):
        for j, d in enumerate((-32, 8, 46)):
            lf.append(blade(f"leaf{i}_{j}", p, yaw + d, el - abs(d)*.3, .058 - .008*(j != 1), .019, .0062, ["#8cbc46", "#a3cc58"][j % 2], sag=.005, rib="#c4e08a", roll=35))
    return done("Cherry blossom branch: a rising brown branch with forked twigs, open pink five-petal blossoms with notched tips and gold-tipped stamens, deep pink buds and young leaves.",
                leaf=lf, flower=fl, extra=[("Bark", "bark", wood)], mount="surface")


# ------------------------------------------------------------------ flower petals
@piece("flower_petals")
def flower_petals():
    # a small scatter of loose petals 32 cm across, each about 5 cm, curled, touching and overlapping
    q = random.Random(21)
    cols = ["#e0365c", "#f891b4", "#fbbfcd", "#f8c96e", "#cf2e50", "#f27ea2"]
    pale = {"#e0365c": "#ee6482", "#f891b4": "#fcc4d6", "#fbbfcd": "#fde0e4", "#f8c96e": "#fbe3a8", "#cf2e50": "#e25674", "#f27ea2": "#f9aec4"}
    fl = []
    for i in range(24):
        a = i*2.39996; r = .150*math.sqrt((i+.5)/24)
        x, z = r*math.sin(a), r*math.cos(a)*.80
        L = q.uniform(.060, .072); W = L*q.uniform(.70, .84); d = .014; yaw = q.uniform(0, 360)
        c = cols[(i*5 + i//6) % 6]
        kids = [ball("wide", [0, 0, L*.62], [W, d, L*.76], c), ball("heel", [0, 0, L*.32], [W*.52, d*.9, L*.62], c, blend=.008),
                ball("cup", [0, d*.66, L*.60], [W*.82, d*1.15, L*.74], pale[c], mode="sub", blend=.001)]
        if i % 3 == 0: kids.append(ball("notch", [0, 0, L*1.02], [W*.18, d*3, L*.17], c, mode="sub", blend=.002))
        v = way(yaw, 0)
        lift = max(0, 1 - r/.150)*.009 + q.uniform(0, .003)
        fl.append(turned(f"petal{i}", kids, [x - v[0]*L/2, .0062 + lift, z - v[2]*L/2], [q.uniform(-9, 3), yaw, q.uniform(-13, 13)]))
    return done("A scatter of loose flower petals in red, pink, blush and cream yellow, each curled into a shallow cup, lying over one another.", flower=fl, mount="surface")


# ------------------------------------------------------------------ wilted flower
@piece("wilted_flower")
def wilted_flower():
    # life size: 36 cm high; the head hangs over to the left
    ST, DRY, DRY2 = "#a8a656", "#c2b05c", "#a8964a"
    lf, fl = [], []
    main = [(.030, .010, 0), (.040, .150, 0), (.046, .280, 0), (.010, .352, .004), (-.062, .340, .010), (-.092, .285, .016)]
    lf.append(stem("stem", main, .0068, .0048, ST))
    lf.append(ball("node", [.040, .150, 0], [.016, .013, .016], DRY2, blend=.003))
    head = [ball("hip", [0, -.004, 0], [.050, .040, .050], "#9a8c4a")]
    head += [grp("bracts", [ball("b", [0, .001, .028], [.017, .010, .036], DRY, rotate=[10, 0, 0])], repeat=rad(7, 0)),
             ball("crown", [0, .014, 0], [.036, .022, .036], "#a89448")]
    head += [grp("tuft", [ball("t", [0, .024, .010], [.007, .018, .007], "#c0a654", rotate=[25, 0, 0])], repeat=rad(8, 0))]
    fl_head = turned("head", head, (-.092, .278, .018), [18, 0, -28])
    lf.append(fl_head)
    q = random.Random(25)
    cols = ["#f2b496", "#e49e86", "#f8c6a2", "#d49280"]
    for i in range(17):
        yaw = i*360/17 + q.uniform(-7, 7); r = .020 if i % 2 else .014
        base = [-.092 + r*sn(yaw), .270 - (i % 2)*.004, .018 + r*cs(yaw)]
        mid = add(base, mul(way(yaw, -38), .034))
        end = add(mid, mul(way(yaw + q.uniform(-20, 20), -76), q.uniform(.030, .052)))
        fl += [rod(f"petal{i}_a", base, mid, .0085, cols[i % 4], round_=1), rod(f"petal{i}_b", mid, end, .0072, cols[i % 4], round_=1)]
    leaves = [((.045, .262, 0), 70, .050, -55), ((.040, .175, 0), -85, .052, -78), ((.042, .140, 0), 85, .070, -70), ((.035, .090, 0), -100, .040, -50)]
    for i, (p, yaw, run_, drop) in enumerate(leaves):
        a = add(p, mul(way(yaw, 34), .030))
        b = add(a, mul(way(yaw, -35), .032))
        c = add(b, mul(way(yaw + 14, drop), run_))
        d = add(c, mul(way(yaw - 25, drop - 6), .034))
        lf.append(stem(f"pet{i}", [p, tuple(a), tuple(b)], .0050, .0040, DRY2))
        lf.append(lstrap(f"leaf{i}", [a, b, c, d], .034 if i != 3 else .026, .0065, [DRY, "#b4a250", "#ccb864", DRY2][i], roll=68))
    for i, (x, z, yaw, c) in enumerate(((-.085, .052, 40, "#d9987c"), (-.040, .066, 120, "#c98670"), (-.115, .010, -60, "#e2ab8a"))):
        fl.append(spoon(f"fallen{i}", [x, .014, z], yaw, -3, .048, .030, .011, c))
    lf.append(lstrap("dropped_leaf", [(.035, .012, .020), (.080, .016, .042), (.125, .012, .040)], .030, .0046, "#d0b868", roll=0))
    return done("Wilted flower: a limp stem bent over, its head of faded petals hanging, dry drooping leaves, fallen petals and a leaf on the soil.",
                soil=mound(.115, .016, 26, 11), leaf=lf, flower=fl)


# ------------------------------------------------------------------ pitcher plant
def pitcher(n, at, yaw, s, q):
    RED, OUT_, LIP, DARK = "#a8483c", "#a9a844", "#b23a36", "#6e2a2c"
    body = [[.006*s, 0], [.030*s, .012*s], [.041*s, .042*s], [.034*s, .078*s], [.022*s, .112*s], [.023*s, .142*s], [.030*s, .168*s]]
    hole = [[.020*s, .016*s], [.033*s, .042*s], [.027*s, .078*s], [.0155*s, .112*s], [.0165*s, .142*s], [.0235*s, .170*s], [.026*s, .185*s]]
    k = [lathe("body", [0, 0, 0], body, OUT_), ball("belly_back", [0, .11*s, -.008*s], [.036*s, .12*s, .030*s], RED, blend=.01*s),
         lathe("hole", [0, 0, 0], hole, DARK, mode="sub")]
    lip = [lathe("lip", [0, 0, 0], [[.026*s, -.006*s], [.035*s, 0], [.026*s, .006*s]], LIP), cyl("open", [0, 0, 0], .0235*s, .03*s, DARK, mode="sub", round=0), grp("ribs", [ball("r", [0, .003*s, .029*s], [.0085*s, .011*s, .016*s], "#8c2628")], repeat=rad(9, 0))]
    k.append(turned("mouth", lip, [0, .168*s, 0], [14, 0, 0]))
    k.append(stem("neck", [(0, .150*s, -.022*s), (0, .188*s, -.034*s), (0, .205*s, -.022*s)], .0075*s, .0058*s, RED, m=2))
    k.append(oval("lid", [0, .202*s, -.032*s], 0, 20, .070*s, .052*s, .009*s, "#b4603c", rib="#8c2628", roll=0))
    k += [grp("wing", [stem("w", [(0, .022*s, .034*s), (0, .050*s, .042*s), (0, .112*s, .022*s), (0, .165*s, .031*s)], .0046*s, .0042*s, RED, m=1)], at=[sx, 0, 0]) for sx in (-.008*s, .008*s)]
    return turned(n, k, at, [0, yaw, 0])


@piece("carnivorous_pitcher_plant")
def carnivorous_pitcher_plant():
    # a tropical pitcher plant 42 cm high, five pitchers hanging round a short stem down to the ground
    q = random.Random(31)
    lf, pit = [], []
    top = (0, .315, -.005)
    lf.append(stem("stem", [(0, .010, -.005), (.006, .17, -.012), top], .011, .009, "#7a7a34"))
    lf.append(ball("foot", [0, .012, -.005], [.05, .026, .05], "#7a7a34"))
    pots = [((-.108, .030, .030), -42, 1.0), ((-.028, .000, .075), -8, 1.08), ((.062, .004, .062), 24, 1.02), ((.128, .046, .000), 62, .92), ((-.092, .058, -.062), -135, .9), ((.050, .040, -.080), 148, .9)]
    for i, (p, yaw, s) in enumerate(pots[:5]):
        pit.append(pitcher(f"pitcher{i}", p, yaw, s, q))
        # the tendril: the end of a leaf, holding the pitcher by its back
        back = add(p, mul(way(yaw, 0), -.033*s), [0, .160*s, 0])
        root = (.004, .200 + .016*i, -.008)
        over = add(mul(add(root, back), .5), [0, .085, 0])
        lf.append(stem(f"tendril{i}", [root, tuple(over), tuple(add(back, [0, .020, 0])), tuple(back), tuple(add(p, mul(way(yaw, 0), -.022*s), [0, .085*s, 0]))], .0058, .0048, "#96963c", m=1))
    for i, (yaw, el, L, y) in enumerate(((-78, 16, .210, .300), (-38, 2, .185, .290), (6, -6, .170, .295), (52, 4, .200, .300), (96, 20, .205, .310), (-128, 30, .180, .310), (150, 28, .180, .305), (-20, 52, .140, .315), (60, 56, .130, .315), (190, 62, .120, .315))):
        a = [0, y, -.005]
        m = add(a, mul(way(yaw, el + 16), L*.50))
        e = add(m, mul(way(yaw, el - 34), L*.50))
        c = ["#8db83c", "#a4c848", "#7aa634"][i % 3]
        lf.append(lstrap(f"leaf{i}", [a, add(a, mul(way(yaw, el + 26), L*.2)), m, e], .046, .0115, c, roll=42*sn(yaw)))
        if i in (0, 4):
            tip = add(e, mul(way(yaw, el - 50), .02))
            lf.append(stem(f"curl{i}", [tuple(add(e, mul(way(yaw, el - 34), -.012))), tuple(tip), tuple(add(tip, mul(way(yaw, 30), .020)))], .0052, .0042, "#a0503c"))
    return done("Tropical pitcher plant: a rosette of long leaves over six hollow hanging pitchers with ribbed red rims, open lids and two front wings.",
                leaf=lf + [], flower=pit)


# ------------------------------------------------------------------ rhubarb
def rhubarb_leaf(n, at, yaw, el, L, c, roll):
    """Broad crinkled leaf: a flat oval with a rim of smaller ones, dipping and rising, and pale raised veins."""
    W = L*.92; t = .022; L *= .82; W = L*.92
    def h(x, z): return -.16*L*((x/L)**2*2.4 + ((z - .5*L)/L)**2*1.6) + .03*L
    kids = [ball("mid", [0, h(0, L*.5)*.3 - .004, L*.48], [W*.80, t, L*.80], c)]
    for i in range(9):
        a = -144 + i*36
        x, z = W*.37*sn(a), L*.50 + L*.39*cs(a)
        if abs(a) == 180: z = L*.2
        wave = (.030 if i % 2 else -.022)*L
        kids.append(ball(f"rim{i}", [x, h(x, z) + wave, z], [L*.33, t*.85, L*.33], c, rotate=[cs(a)*17, 0, -sn(a)*19], blend=.016))
    veins = [[(0, .02), (0, .46), (0, .84)], [(0, .24), (.30, .42)], [(0, .24), (-.30, .42)], [(0, .48), (.24, .68)], [(0, .48), (-.24, .68)]]
    for i, v in enumerate(veins):
        pts = [[x*W, max(h(x*W, z*L), h(0, L*.5)*.3 - .004) + t*.22, z*L] for x, z in v]
        kids += [rod(f"vein{i}_{j}", a, b, .0105 - .0012*j, "#c4dc84", round_=1) for j, (a, b) in enumerate(zip(pts, pts[1:]))]
    return rolled(n, kids, at, yaw, el, roll)


@piece("rhubarb")
def rhubarb():
    # life size: 95 cm wide, 65 cm high; red ribbed stalks 3 cm thick
    lf, stalks = [], []
    RED, RED2 = "#c2304a", "#a8243c"
    leaves = [(-92, .28, .36, 14, .34, -30), (92, .28, .36, 12, .35, 30), (-38, .22, .25, 42, .33, -18), (40, .21, .24, 40, .33, 18), (3, .15, .30, 52, .30, 0),
              (-150, .21, .42, 30, .34, 0), (148, .20, .44, 28, .33, 0), (184, .10, .50, 50, .30, 0), (-62, .08, .44, 52, .26, -10), (66, .08, .46, 52, .26, 10)][:9]
    for i, (yaw, r, h, el, L, roll) in enumerate(leaves):
        v = way(yaw, 0); base = [v[0]*r*.72, h, v[2]*r*.72]
        foot = [v[0]*.035, .015, v[2]*.035]
        mid = [v[0]*(.035 + r*.25), h*.62, v[2]*(.035 + r*.25)]
        stalks.append(stem(f"stalk{i}", [tuple(foot), tuple(mid), tuple(add(base, [0, -.004, 0]))], .017, .0090, RED if i % 2 else RED2))
        lf.append(rhubarb_leaf(f"leaf{i}", base, yaw, el, L, ["#4f9438", "#5da442", "#468a34"][i % 3], roll))
    stalks.append(ball("crown", [0, .028, 0], [.115, .055, .115], "#b0485a"))
    stalks += [stem(f"young{i}", [(v*.03, .02, .05), (v*.06, .09, .09), (v*.075, .15, .115)], .012, .008, "#d84a5e") for i, v in enumerate((-1, 1))]
    lf += [ball(f"curl{i}", [v*.075, .162, .117], [.050, .036, .030], "#8cbc48", rotate=[20, 0, v*25]) for i, v in enumerate((-1, 1))]
    return done("Rhubarb plant: thick red stalks fanning from a crown, each carrying a big crinkled wavy-edged leaf with pale veins, on a patch of soil.",
                soil=mound(.17, .042, 33, 10), leaf=lf, extra=[("Vegetable", "vegetable", stalks)])


# ------------------------------------------------------------------ seedling
@piece("seedling")
def seedling():
    # life size: 12 cm high: two seed leaves and a tiny shoot on a small mound of earth
    q = random.Random(41)
    soil = [lathe("mound", [0, 0, 0], [[.050, 0], [.040, .008], [.022, .022], [.006, .031]], SOIL)]
    for i in range(30):
        a = i*2.4; r = .006 + .044*math.sqrt((i+.5)/30)
        soil.append(ball(f"crumb{i}", [r*math.sin(a), max(.0045, .033 - r*.64), r*math.cos(a)], [.0105, .0090, .0100], ["#6e482c", "#a06e46", "#7f5535"][i % 3], blend=.0008))
    soil += [ball(f"loose{i}", [x, .0035, z], [.008, .007, .008], "#7f5535") for i, (x, z) in enumerate(((.052, .010), (-.050, .018)))]
    lf = [stem("stem", [(.000, .024, 0), (-.004, .058, 0), (.001, .092, 0)], .0032, .0024, "#8cc04a")]
    for i, (yaw, el, c) in enumerate(((-90, 10, "#8ccc48"), (90, 16, "#9cd852"))):
        base = [(-.003 if yaw < 0 else .005), .093, 0]
        lf.append(rod(f"pet{i}", [.001, .089, 0], add(base, mul(way(yaw, el + 14), .006)), .0021, "#8cc04a", round_=1))
        leaf = blade(f"leaf{i}", base, yaw, el - 4, .056, .037, .0036, c, sag=.0045, rib="#d0ec98", roll=56*sn(yaw))
        lf.append(leaf)
    lf += [blade(f"shoot{i}", [.001, .089, 0], a, 76, .024, .009, .0030, "#8cc04a", sag=-.0022) for i, a in enumerate((15, 195))]
    return done("Seedling: a pale green stem with two oval seed leaves and a tiny shoot between them, on a small mound of crumbly soil.",
                soil=soil, leaf=lf, mount="surface")


# timing of each step, to see what a heavy piece is slow at
import subprocess, time
_real = subprocess.run
def _timed(a, *x, **k):
    t = time.time()
    try: return _real(a, *x, **k)
    finally:
        with open(ROOT / "_scratch/gr35c_time.txt", "a") as f: f.write(f"{pathlib.Path(str(a[2])).parent.parent.name} {a[1]} {time.time()-t:.0f}s {time.strftime('%T')}\n")
subprocess.run = _timed
run(__file__)
