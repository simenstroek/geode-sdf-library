"""Grow 28, rows 7-8: a diving helmet and fifteen pieces of footwear (one of each pair), built on one shoe last."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
OUT.clear()

DEG = math.degrees


def plan(n, pts, y0, y1, c, **k):
    """Convex plate seen from above: points (x, z), counter-clockwise, from y0 to y1."""
    return grp(n, [poly("p", pts, -y1, -y0, c)], rotate=[90, 0, 0], **k)
def side(n, pts, half, c, **k):
    """Convex plate seen from the side: points (z, y), counter-clockwise, x from -half to half."""
    return grp(n, [poly("p", pts, -half, half, c)], rotate=[0, -90, 0], **k)
def at_(line, z):
    if z <= line[0][0]: return line[0][1]
    for (a, b), (c, d) in zip(line, line[1:]):
        if z <= c: return b+(d-b)*(z-a)/(c-a)
    return line[-1][1]
def solid(n, top, bot, c, e=.004, **k):
    """Everything between two side lines [(z, y), ...], as overlapping slices."""
    zs = sorted({z for z, _ in top} | {z for z, _ in bot}); zs = [z for z in zs if top[0][0] <= z <= top[-1][0]]
    kids = []
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        s = lambda ln: (at_(ln, b)-at_(ln, a))/(b-a)
        ee = min(e, .0015/max(abs(s(top)), abs(s(bot)), 1e-6))   # a steep step must not shoot out
        a2, b2 = a-(ee if i else 0), b+(ee if i < len(zs)-2 else 0)
        y = lambda ln, z: at_(ln, a)+s(ln)*(z-a)
        kids.append(side(f"s{i}", [(a2, y(bot, a2)), (b2, y(bot, b2)), (b2, y(top, b2)), (a2, y(top, a2))], .14, c, blend=.003))
    return grp(n, kids, **k)
def outline(n, o, g, c, **k):
    """The sole seen from above, grown by g."""
    L, wh, wb, tw, tl, form = o["L"], o["wh"], o["wb"], o["tw"], o["tl"], o.get("form", "round")
    zh, zb, zt = -L/2+wh*1.1, o.get("zb", .2*L), L/2-tl
    H = dict(y0=-.2, y1=.6)
    kids = [S("cylinder", "heel", [0, .2, zh], [2*(wh+g), .8, 2.2*(wh+g*.9)], c),
            plan("waist", [(-wh-g, zh), (wh+g, zh), (wb+g, zb), (-wb-g, zb)], c=c, blend=.015, **H),
            S("cylinder", "ball", [0, .2, zb], [2*(wb+g), .8, .10], c, blend=.015)]
    if form == "point":
        kids += [plan("fore", [(-wb-g, zb), (wb+g, zb), (tw+g, zt), (-tw-g, zt)], c=c, blend=.015, **H),
                 plan("tip", [(-tw-g, zt-.004), (tw+g, zt-.004), (.011+g, L/2+g-.006), (-.011-g, L/2+g-.006)], c=c, blend=.006, **H),
                 S("cylinder", "nose", [0, .2, L/2-.013], [2*(.013+g), .8, 2*(.013+g)], c, blend=.008)]
    else:
        kids += [plan("fore", [(-wb-g, zb), (wb+g, zb), (tw+g, zt), (-tw-g, zt)], c=c, blend=.015, **H)]
        if form == "square": kids += [bx("toe", -tw-g, tw+g, -.2, .6, zt-.02, L/2+g, c, round=0, blend=.01, bevel=.012)]
        else: kids += [S("cylinder", "toe", [0, .2, zt], [2*(tw+g), .8, 2*(tl+g)], c, blend=.012)]
    return grp(n, kids, **k)
def last(n, o, top, foot, c, extra=(), cuts=(), puff=1.0, soft=.008):
    """The upper: round masses over the footbed, trimmed by the side line and the sole outline; extra is joined on, cuts are taken away."""
    L, wh, wb, tw, tl = o["L"], o["wh"], o["wb"], o["tw"], o["tl"]
    def mass(m, z, rz, rx, k=1.22):
        y = at_(foot, z); h = (at_(top, z)-y)*k*puff
        return S("sphere", m, [0, y, z], [2*rx, 2*h, 2*rz], c, blend=.022)
    back = S("cylinder", "counter", [0, at_(top, -L/2+.03)/2+.02, -L/2+.060], [2*wh+.006, at_(top, -L/2+.03)+.03-at_(foot, -L/2+.03), .112], c, blend=.012)
    back["at"][1] = (at_(foot, -L/2+.03)+at_(top, -L/2+.03)+.03)/2-.004
    zs = [back, mass("ankle", -L/2+.10, .075, wh+.005), mass("mid", -.005, .085, wb*.98),
          mass("ball", .2*L-.008, .072, wb+.006), mass("toe", L/2-max(tl, .042)-.006, max(tl, .042)+.01, tw+.007, 1.25)]
    body = grp("form", zs+[solid("line", top, foot, c, mode="intersect", blend=soft), outline("trim", o, 0, c, mode="intersect", blend=soft*.8)])
    return grp(n, [body, *extra, *cuts])
def sole(n, o, foot, ground, c, g=.004, kids=(), soft=.003):
    """Sole between the footbed and the ground line, a welt's width proud of the upper."""
    top = [(z, y+.003) for z, y in foot]
    return grp(n, [solid("slab", top, ground, c), outline("trim", o, g, c, mode="intersect", blend=soft), *kids])
def mouth(z, rx, rz, floor, c, fore=None):
    """The opening, from the insole up, and the room under the vamp."""
    out = [S("cylinder", "mouth", [0, floor+.3, z], [2*rx, .6, 2*rz], c, mode="sub", blend=.004)]
    if fore: out.append(ball("room", [0, floor+.018, z+fore[0]], [1.7*rx, fore[1], fore[2]], c, mode="sub", blend=.004))
    return out
def insole(z, rx, rz, floor, c): return S("cylinder", "insole", [0, floor+.001, z], [2*rx+.004, .006, 2*rz+.004], c)
def ring_(n, z, rx, rz, yf, r, c, m=8, gap=None):
    """Rolled edge round an opening; yf(z) its height."""
    a = [2*math.pi*i/m for i in range(m+1)]
    return fine(n, [spl("r", [[rx*math.sin(t), yf(z+rz*math.cos(t)), z+rz*math.cos(t), r] for t in a], c)], 8)
def lugs(n, z0, z1, y, pitch, c, w=.009, d=.006):
    """Grooves across the underside."""
    k = int((z1-z0)/pitch)+1
    return grp(n, [box("g", [0, y, z0], [.3, 2*d, w], c, repeat=lin(1, 1, k, 0, 0, pitch))], mode="sub")
def tilt(top, z0, z1): return DEG(math.atan2(at_(top, z0)-at_(top, z1), z1-z0))
def seamline(n, top, z0, z1, x, c, w=.0022, **k):
    """A groove along the top at distance x from the middle."""
    z = (z0+z1)/2
    return box(n, [x, (at_(top, z0)+at_(top, z1))/2, z], [w, .03, abs(z1-z0)], c, rotate=[round(tilt(top, z0, z1), 2), 0, 0], mode="seam", blend=.002, **k)
def laces(pts, w, c, r=.0026, rise=.004, cross=False):
    """Bars of lace over a line [(y, z), ...], bending over the tongue; cross: from one row to the next."""
    out = []
    if cross:
        for i, ((y, z), (y2, z2)) in enumerate(zip(pts, pts[1:])):
            for s in (1, -1):
                out.append(rod(f"x{i}{s}", [-w*s, y-.001, z], [w*s, y2-.001+(.0015 if s > 0 else 0), z2], r, c, round_=1))
    for i, (y, z) in enumerate(pts):
        if cross and i not in (0, len(pts)-1): continue
        out += [rod(f"l{i}a", [-w, y-.002, z], [0, y+rise*.5, z+.001], r, c, round_=1), rod(f"l{i}b", [0, y+rise*.5, z+.001], [w, y-.002, z], r, c, round_=1)]
    return out
def eyelets(pts, w, c, d=.008): return [ball(f"e{i}", [w, y-.002, z], [d, d*.8, d], c, mirror="x") for i, (y, z) in enumerate(pts)]
def bow(y, z, c, r=.0026, s=1.0):
    loops = [spl("loop", [[0, y, z, r], [.018*s, y+.010*s, z-.004, r], [.030*s, y+.002, z+.004, r], [.004, y, z+.003, r]], c, mirror="x"),
             spl("end", [[0, y, z, r], [.016*s, y-.001, z+.012*s, r], [.030*s, y-.014*s, z+.016*s, r]], c, mirror="x"),
             ball("knot", [0, y+.001, z], [.011, .008, .009], c)]
    return fine("bow", loops, 8)
ST = dict(mount="surface", setting=["home", "shop"])
WORN = dict(setting=["home", "shop"], mount="ground")


@piece("diving_helmet")
def diving_helmet():
    # old diver's helmet with breastplate: 46 cm wide, 50 cm high, 42 cm deep
    C, B, D, G = "#b4844a", "#c9a356", "#8c6a35", "#a9d3d8"
    Y = .33
    def port(n, yaw, pitch, R, dist, bars=True):
        # built looking along +z from the dome's middle, then turned
        ring_o = grp("frame", [cyl("o", [0, 0, dist], R+.016, .045, B, axis="z", round=.15), cyl("i", [0, 0, dist], R-.004, .1, B, axis="z", mode="sub")])
        kids = [ring_o, torus("lip", [0, 0, dist+.023], R+.006, .007, D, axis="z")]
        if bars:
            e, z = R+.001, dist+.018
            kids += [rod(f"v{i}", [u, -e, z], [u, e, z], .0078, B) for i, u in enumerate((R*.36, -R*.36))]
            kids += [rod(f"h{i}", [-e, u, z], [e, u, z], .0078, B) for i, u in enumerate((R*.36, -R*.36))]
        kids += [ball(f"b{i}", [(R+.008)*math.cos(a), (R+.008)*math.sin(a), dist+.021], .012, D) for i, a in enumerate(math.radians(q) for q in (45, 135, 225, 315))]
        return grp(n, kids, at=[0, Y, 0], rotate=[-pitch, yaw, 0])
    def glass(n, yaw, pitch, R, dist): return grp(n, [cyl("g", [0, 0, dist+.006], R, .006, G, axis="z")], at=[0, Y, 0], rotate=[-pitch, yaw, 0])
    ports = [("front", 0, 0, .070, .158, True), ("left", 90, 3, .050, .163, True), ("right", -90, 3, .050, .160, True), ("crown", 0, 86, .052, .160, True)]
    def hole(n, yaw, pitch, R, dist): return grp(n, [cyl("h", [0, 0, .17], R-.003, .12, C, axis="z")], at=[0, Y, 0], rotate=[-pitch, yaw, 0], mode="sub")
    dome = grp("dome", [ball("o", [0, Y, 0], .34, C), ball("i", [0, Y, 0], .31, C, mode="sub"), *[hole(f"{n}_hole", a, p, R, d) for n, a, p, R, d, _ in ports],
                        cyl("open", [0, .15, 0], .11, .12, C, mode="sub")])
    neck = shell("neck", [[.150, .105], [.138, .135], [.128, .185], [.140, .215]], .014, C, floor=-.1)
    band = [torus("band_low", [0, .128, 0], .146, .011, B), torus("band_high", [0, .205, 0], .137, .012, B), torus("seam_dome", [0, .262, 0], .156, .007, D)]
    plate = grp("plate", [shell("saddle", [[.230, 0], [.222, .022], [.190, .065], [.150, .108], [.140, .122]], .016, B, floor=-.1),
                          cyl("arm", [0, -.045, 0], .112, .6, B, axis="x", mode="sub"), bx("deep", -.3, .3, -.1, .4, -.205, .205, B, mode="intersect")])
    def on_plate(a, r, y, n, d, col):
        return ball(n, [r*math.sin(a), y, max(-.2, min(.2, r*math.cos(a)))], d, col)
    bolts = [on_plate(math.radians(a), .198, .056, f"bolt{a}", .024, D) for a in (0, 30, -30, 58, -58, 180, 150, -150, 122, -122)]
    strap = [on_plate(math.radians(a), .163, .095, f"stud{a}", .018, D) for a in (18, -18, 162, -162)]
    valves = [grp("valves", [cyl("stem", [.075, .245, .150], .022, .05, B, axis="z", round=.2), cyl("cap", [.075, .245, .178], .028, .018, D, axis="z", round=.3)], mirror="x"),
              cyl("exhaust", [.172, .27, .03], .024, .05, B, axis="x"), cyl("exhaust_cap", [.20, .27, .03], .030, .016, D, axis="x", round=.3),
              rod("elbow", [0, .30, -.155], [0, .30, -.215], .028, B), ball("elbow_end", [0, .30, -.215], .06, D),
              cyl("knob", [.092, .418, .110], .030, .035, B, rotate=[42, 0, 0], round=.3)]
    fit = [port(n, a, p, R, d, b) for n, a, p, R, d, b in ports]
    return "Old brass and copper diving helmet: hollow dome on a bolted breastplate, barred round windows in front, sides and crown, air valves", [
        layer("Copper", "copper", [dome, neck], hollow=True), layer("Brass", "brass", [plate, *band, *bolts, *strap, *valves, *fit], hollow=True),
        layer("Clear_glass", "clear_glass", [glass(n, a, p, R, d) for n, a, p, R, d, _ in ports])], {"mount": "surface", "setting": ["ship", "harbour"], "sockets": {"worn": {"fits": "head", "at": [0, .10, 0], "size": .23}}}


@piece("sandals")
def sandals():
    # one leather sandal 27.5 cm: cork footbed with a raised edge on a treaded sole, two buckled straps and a heel strap
    K, E, D, B_, S_ = "#c4955f", "#3b2c22", "#8a4f2a", "#9d5d33", "#c9cbcd"
    o = dict(L=.275, wh=.042, wb=.054, tw=.045, tl=.05)
    flat = [(-.16, .034), (-.05, .032), (.04, .028), (.10, .028), (.16, .033)]
    gr = [(-.16, .0), (.09, .0), (.16, .010)]
    bed = grp("bed", [solid("s", flat, [(z, y+.010) for z, y in gr], K), outline("t", o, .004, K, mode="intersect", blend=.006),
                      grp("dish", [outline("in", o, -.007, K), solid("above", [(z, .09) for z, _ in flat], [(z, y-.006) for z, y in flat], K, mode="intersect")], mode="sub", blend=.005)])
    under = grp("under", [solid("s", [(z, y+.011) for z, y in gr], gr, E), outline("t", o, .006, E, mode="intersect", blend=.003), lugs("tread", -.13, .13, 0, .022, E, .007, .004)])
    def strap(n, z, rx, h, w, c=D):
        y = at_(flat, z)-.012
        return grp(n, [S("cylinder", "o", [0, y, z], [2*rx, w, 2*h], c, rotate=[90, 0, 0]), S("cylinder", "i", [0, y, z], [2*rx-.012, .2, 2*h-.012], c, rotate=[90, 0, 0], mode="sub"),
                       bx("up", -.1, .1, y+.004, .3, z-.05, z+.05, c, mode="intersect")])
    straps = [strap("toes", .060, .058, .060, .048), strap("instep", -.004, .054, .075, .040)]
    # the heel: a broad band round the back on two side tabs
    band = grp("ankle", [S("cylinder", "o", [0, .080, -.092], [.092, .024, .100], D, round=.15), S("cylinder", "i", [0, .080, -.092], [.080, .1, .088], D, mode="sub")])
    heel = [band, bx("tab", .034, .046, .024, .080, -.100, -.066, D, round=.4, mirror="x")]
    def buckle(n, x, y, z, a):
        return grp(n, [bx("o", -.012, .012, -.004, .004, -.014, .014, S_, round=.3), bx("i", -.0065, .0065, -.02, .02, -.0085, .0085, S_, mode="sub"),
                       rod("pin", [-.012, .002, 0], [.008, .003, 0], .0022, S_)], at=[x, y, z], rotate=[0, 0, a])
    buckles = [buckle("b1", .028, at_(flat, .060)-.012+.053, .060, -36), buckle("b2", .027, at_(flat, -.004)-.012+.066, -.004, -40)]
    return "Brown leather sandal: contoured cork footbed, treaded sole, two straps with steel buckles, heel and ankle strap", [
        layer("Cork", "cork", [bed]), layer("Rubber", "rubber", [under]), layer("Leather", "leather", straps+heel, rough=.5), layer("Steel", "steel", buckles)], dict(WORN)


@piece("flip_flops")
def flip_flops():
    # one rubber flip-flop 27.5 cm, 2 cm sole, Y strap with a toe post
    C, D, T = "#666a72", "#4c4f55", "#84888f"
    o = dict(L=.275, wh=.040, wb=.053, tw=.043, tl=.055)
    top = [(-.16, .022), (-.04, .021), (.06, .017), (.11, .018), (.16, .026)]
    gr = [(-.16, .0), (.08, .0), (.16, .009)]
    base = grp("base", [solid("s", top, gr, C), outline("t", o, .002, C, mode="intersect", blend=.006), box("stripe", [0, .008, 0], [.3, .0022, .4], D, mode="seam", blend=.002),
                        grp("foot", [outline("in", o, -.008, C), bx("cut", -.1, .1, .0188, .05, -.2, .2, C, mode="intersect")], mode="sub", blend=.002)])
    post = [.006, .072]
    strap = [rod("post", [post[0], .012, post[1]], [post[0], .046, post[1]], .0065, T, round_=1)]
    for s, x in ((1, .044), (-1, -.047)):
        strap.append(fine(f"arm{s}", [spl("a", [[post[0], .045, post[1], .0062], [post[0]+(x-post[0])*.42, .052, .043, .007], [x*.90, .040, .004, .0075], [x, .014, -.022, .008]], T)], 8))
    return "Dark rubber flip-flop: thick contoured sole and a Y strap on a toe post", [layer("Rubber", "rubber", [base]), layer("Rubber_strap", "rubber", strap, rough=.6)], dict(WORN)


@piece("slippers")
def slippers():
    # one fluffy house slipper 28 cm, open at the back, thick rolled cuff
    W, K, S_, I = "#c3a283", "#eadcc3", "#c9a98a", "#e2d0b2"
    o = dict(L=.280, wh=.046, wb=.056, tw=.050, tl=.055)
    foot = [(-.16, .026), (.09, .024), (.16, .028)]
    top = [(-.16, .034), (-.04, .042), (-.005, .092), (.055, .088), (.142, .042)]
    cut = [S("cylinder", "mouth", [0, .075, -.03], [.092, .13, .10], W, axis="z", mode="sub", blend=.006) if False else
           ball("room", [0, .026, -.012], [.086, .11, .15], W, mode="sub", blend=.005), bx("floor", -.2, .2, -.05, .029, -.2, .2, W, blend=0)]
    cut.pop()
    up_ = grp("upper", [ball("vamp", [0, .026, .048], [.116, .134, .192], W), ball("toe", [0, .026, .082], [.106, .100, .122], W, blend=.02),
                        outline("trim", o, 0, W, mode="intersect", blend=.012), bx("floor", -.2, .2, -.1, .026, -.2, .2, W, mode="sub"),
                        ball("room", [0, .028, -.012], [.088, .108, .150], W, mode="sub", blend=.005), bx("back", -.2, .2, -.1, .3, -.3, -.006, W, mode="sub", blend=.006)])
    cuff = fine("cuff", [spl("c", [[-.048, .034, -.030, .014], [-.045, .072, -.006, .019], [-.026, .092, .002, .021], [0, .098, .004, .022],
                                    [.026, .092, .002, .021], [.045, .072, -.006, .019], [.048, .034, -.030, .014]], K)], 8)
    base = sole("sole", o, foot, [(-.16, 0), (.09, 0), (.16, .008)], S_, g=.004, soft=.006)
    bed = grp("bed", [solid("s", [(z, y+.008) for z, y in foot], foot, I), outline("t", o, -.002, I, mode="intersect", blend=.004)])
    rim = fine("heel_edge", [spl("h", [[-.047, .030, -.055, .008], [-.042, .033, -.115, .009], [0, .034, -.135, .009], [.042, .033, -.115, .009], [.047, .030, -.055, .008]], K)], 8)
    return "Fluffy tan slipper with an open heel: rounded toe, thick cream fleece cuff and footbed, flat sole", [
        layer("Wool", "wool", [up_]), layer("Wool_cuff", "wool", [cuff, rim, bed]), layer("Rubber", "rubber", [base])], dict(WORN)


@piece("loafers")
def loafers():
    # one man's penny loafer 29 cm: moccasin toe, strap with a slot, low heel
    L_, D, S_, I = "#c06f3d", "#96502a", "#5c3822", "#d6a06a"
    o = dict(L=.285, wh=.040, wb=.052, tw=.042, tl=.05)
    foot = [(-.16, .034), (-.055, .032), (.03, .014), (.10, .013), (.16, .020)]
    top = [(-.16, .082), (-.145, .092), (-.10, .086), (-.05, .080), (-.015, .084), (.05, .068), (.10, .059), (.128, .050), (.145, .036)]
    mz, mx, ml, fl = -.082, .032, .056, .038
    cuts = mouth(mz, mx, ml, fl, L_, (.045, .04, .11))
    cuts += [box("counter", [0, .05, -.085], [.3, .11, .0022], D, mode="seam", blend=.0015, rotate=[-25, 0, 0]),
             box("quarter", [0, .03, -.01], [.3, .11, .0022], D, mode="seam", blend=.0015, rotate=[38, 0, 0])]
    up_ = last("upper", o, top, foot, L_, cuts=cuts)
    y = lambda z: at_(top, z)
    apron = fine("apron", [spl("a", [[-.026, y(-.004)-.004, -.004, .0042], [-.030, y(.06)-.003, .058, .0042], [-.022, y(.105)-.001, .105, .0042], [0, y(.120)+.001, .121, .0042],
                                     [.022, y(.105)-.001, .105, .0042], [.030, y(.06)-.003, .058, .0042], [.026, y(-.004)-.004, -.004, .0042]], D)], 8)
    a = round(tilt(top, -.01, .04), 2)
    strap = grp("strap", [fine("s", [spl("s", [[-.047, .042, .012, .0085], [-.032, y(.012)-.004, .012, .0085], [0, y(.012)+.001, .012, .0085], [.032, y(.012)-.004, .012, .0085], [.047, .042, .012, .0085]], L_)], 8),
                          box("slot", [0, y(.012)+.008, .012], [.024, .014, .0055], S_, rotate=[a, 0, 0], mode="sub", round=.4)])
    rim = ring_("rim", mz, mx+.002, ml+.002, lambda z: y(z)-.004, .0042, D)
    base = sole("sole", o, foot, [(-.16, 0), (-.063, 0), (-.0625, .022), (.04, .0), (.09, 0), (.16, .010)], S_, kids=[box("lift", [0, .013, -.11], [.3, .002, .11], S_, mode="seam", blend=.0015)])
    return "Brown penny loafer: moccasin apron seam, slotted strap over the instep, low stacked heel", [
        layer("Leather", "leather", [up_, apron, strap, rim], rough=.4), layer("Leather_sole", "leather", [base], rough=.55), layer("Leather_insole", "leather", [insole(mz, mx, ml, fl, I)])], dict(WORN)


@piece("dress_shoes")
def dress_shoes():
    # one man's cap-toe lace-up 30 cm: long almond toe, open facings, thin sole, stacked heel
    L_, D, S_, I = "#9a4a2a", "#6c311c", "#4a2e1f", "#c99260"
    o = dict(L=.300, wh=.039, wb=.051, tw=.033, tl=.045)
    foot = [(-.17, .036), (-.06, .034), (.03, .013), (.11, .013), (.17, .022)]
    top = [(-.17, .088), (-.15, .100), (-.11, .094), (-.065, .092), (-.045, .110), (.035, .075), (.09, .062), (.13, .055), (.155, .036)]
    mz, mx, ml, fl = -.096, .030, .046, .040
    y = lambda z: at_(top, z)
    cuts = mouth(mz, mx, ml, fl, L_, (.045, .04, .10))
    cuts += [box("cap", [0, .05, .088], [.3, .09, .0024], D, mode="seam", blend=.002), box("cap2", [0, .05, .095], [.3, .09, .0014], D, mode="seam", blend=.0012),
             box("counter", [0, .06, -.090], [.3, .12, .002], D, mode="seam", blend=.0015, rotate=[-22, 0, 0]),
             box("tongue_cut", [0, y(-.008)+.009, -.008], [.014, .022, .078], D, rotate=[round(tilt(top, -.04, .03), 2), 0, 0], mode="sub", blend=.002),
             seamline("facing", top, -.045, .035, .026, D, mirror="x"), seamline("facing2", top, -.045, .035, -.026, D),
             box("facing_end", [0, y(.035), .035], [.054, .02, .0024], D, mode="seam", blend=.002)]
    up_ = last("upper", o, top, foot, L_, cuts=cuts)
    pts = [(y(z)+.001, z) for z in (-.038, -.022, -.006, .010, .024)]
    lc = laces(pts, .017, S_, r=.0025, rise=.002)+[bow(pts[0][0]+.001, pts[0][1]-.006, S_, .0022)]
    rim = ring_("rim", mz, mx+.0015, ml+.0015, lambda z: y(z)-.004, .0038, D)
    base = sole("sole", o, foot, [(-.17, 0), (-.068, 0), (-.0675, .024), (.04, .0), (.09, 0), (.17, .012)], S_, g=.0035,
                kids=[box("lift", [0, .013, -.12], [.3, .002, .11], S_, mode="seam", blend=.0015)])
    return "Polished brown cap-toe dress shoe: stitched toe cap, laced open facings, stacked leather heel", [
        layer("Leather", "leather", [up_, rim], rough=.28), layer("Leather_sole", "leather", [base], rough=.5), layer("Leather_insole", "leather", [insole(mz, mx, ml, fl, I)]),
        layer("Cotton_laces", "cotton", lc)], dict(WORN)


@piece("ballet_slippers")
def ballet_slippers():
    # one pink satin pointe shoe 26 cm with a flat blunt toe, drawstring bow and two ribbons lying loose
    P_, D, S_, I = "#ffe2db", "#f4b4b0", "#dab294", "#fbe6da"
    o = dict(L=.255, wh=.031, wb=.041, tw=.026, tl=.03, form="square")
    foot = [(-.15, .006), (.15, .006)]
    top = [(-.15, .050), (-.125, .060), (-.07, .042), (.0, .040), (.035, .054), (.085, .052), (.130, .040)]
    cuts = [ball("room", [0, .050, -.048], [.054, .085, .150], P_, mode="sub", blend=.003), bx("keep", -.2, .2, -.1, .008, -.2, .2, P_, mode="sub")]
    cuts.pop()
    cuts += [box("vamp", [0, .05, .075], [.3, .09, .002], D, mode="seam", blend=.0014, rotate=[32, 0, 0])]
    up_ = last("upper", o, top, foot, P_, cuts=cuts, soft=.010)
    base = sole("sole", o, foot, [(-.15, 0), (.15, 0)], S_, g=-.003)
    y = lambda z: at_(top, z)
    rim = fine("binding", [spl("r", [[0, y(.026)-.001, .028, .0032], [.022, .046, .006, .0032], [.029, .044, -.05, .0032], [.022, .050, -.105, .0032], [0, .058, -.122, .0032],
                                     [-.022, .050, -.105, .0032], [-.029, .044, -.05, .0032], [-.022, .046, .006, .0032], [0, y(.026)-.001, .028, .0032]], D)], 8)
    bw = bow(y(.030)+.002, .031, D, .002, .55)
    def band(n, pts, w=.006):
        out = []
        for i, (dx) in enumerate((-w*.5, w*.5)):
            out.append(spl(f"e{i}", [[x, yy, z+dx, .0036] for x, yy, z in pts], P_, .004))
        return fine(n, out, 8)
    # ribbons: from the sides of the heel part, over the instep, and trailing on the floor
    rib = [band("strap", [(-.028, .034, -.075), (-.014, .056, -.052), (.012, .058, -.030), (.031, .034, -.012)]),
           band("cross", [(.028, .034, -.075), (.014, .059, -.052), (-.012, .061, -.030), (-.031, .034, -.012)]),
           band("tail_r", [(.028, .026, -.060), (.062, .008, -.050), (.088, .004, -.010), (.078, .004, .035)]),
           band("tail_l", [(-.027, .026, -.060), (-.060, .008, -.070), (-.092, .004, -.045), (-.095, .004, .000)])]
    return "Pink satin ballet pointe shoe: blunt toe box, bound opening with a drawstring bow, ribbons trailing", [
        layer("Silk", "silk", [up_, rim, bw], rough=.4), layer("Silk_ribbon", "silk", rib, rough=.35), layer("Leather", "leather", [base, insole(-.075, .018, .035, .007, I)])], dict(WORN)


@piece("tap_shoes")
def tap_shoes():
    # one black lace-up tap shoe 29 cm with steel plates under toe and heel
    L_, D, S_, I, M = "#5a5a63", "#3a3a41", "#b0805a", "#b87448", "#d5d8dc"
    o = dict(L=.285, wh=.040, wb=.051, tw=.040, tl=.05)
    lift = .008
    foot = [(-.16, .050), (-.055, .046), (.03, .022), (.10, .022), (.16, .032)]
    top = [(-.16, .100), (-.14, .110), (-.11, .104), (-.065, .102), (-.045, .116), (.035, .078), (.09, .062), (.125, .056), (.148, .040)]
    mz, mx, ml, fl = -.090, .030, .045, .054
    y = lambda z: at_(top, z)
    cuts = mouth(mz, mx, ml, fl, I, (.045, .038, .10))
    cuts += [box("cap", [0, .05, .090], [.3, .10, .0024], D, mode="seam", blend=.002), box("counter", [0, .07, -.085], [.3, .13, .002], D, mode="seam", blend=.0015, rotate=[-22, 0, 0]),
             seamline("facing", top, -.043, .035, .025, D, mirror="x"), seamline("facing2", top, -.043, .035, -.025, D)]
    up_ = last("upper", o, top, foot, L_, cuts=cuts)
    pts = [(y(z)+.001, z) for z in (-.036, -.020, -.004, .012, .026)]
    lc = laces(pts, .017, D, r=.0028, rise=.002)+[bow(pts[0][0]+.001, pts[0][1]-.006, D, .0026, 1.2)]
    rim = ring_("rim", mz, mx+.0015, ml+.0015, lambda z: y(z)-.004, .004, I)
    ground = [(-.16, lift), (-.068, lift), (-.0675, .034), (.04, lift), (.09, lift), (.16, .022)]
    base = sole("sole", o, foot, ground, S_, g=.0035)
    def plate(n, z0, z1):
        g = [(z, v) for z, v in ground]
        return grp(n, [solid("s", [(z, v+.001) for z, v in g], [(z, v-lift) for z, v in g], M), outline("t", o, .0055, M, mode="intersect", blend=.0015),
                       bx("span", -.2, .2, -.1, .2, z0, z1, M, mode="intersect")])
    screws = [ball(f"s{i}", [x, v, z], .008, M, mirror="x") for i, (x, v, z) in enumerate(((.046, .006, .075), (.038, .011, .118), (.043, .005, -.115), (.040, .005, -.085)))]
    return "Black lace-up tap shoe: leather sole and heel with silver steel taps under toe and heel", [
        layer("Leather", "leather", [up_], rough=.33), layer("Leather_lining", "leather", [rim, insole(mz, mx, ml, fl, I)]), layer("Leather_sole", "leather", [base], rough=.5),
        layer("Steel", "steel", [plate("toe_tap", .066, .2), plate("heel_tap", -.2, -.070), *screws], rough=.3), layer("Cotton_laces", "cotton", lc)], dict(WORN)


@piece("clown_shoes")
def clown_shoes():
    # one huge clown shoe 48 cm: bulb toe, yellow front, blue ankle, fat black sole, yellow laces
    R_, Y_, B_, K, I = "#cf2f2a", "#f0bd2b", "#2c55a8", "#27242a", "#8c2a26"
    o = dict(L=.45, wh=.062, wb=.084, tw=.094, tl=.094, zb=.04)
    foot = [(-.25, .042), (.25, .042)]
    top = [(-.25, .150), (-.215, .185), (-.12, .180), (-.07, .172), (.03, .125), (.12, .110), (.17, .125), (.23, .09)]
    mz, mx, ml, fl = -.145, .045, .058, .048
    y = lambda z: at_(top, z)
    def part_(n, z0, z1, c, extra=()):
        cuts = mouth(mz, mx, ml, fl, I)+[bx("span", -.3, .3, -.1, .4, z0, z1, c, mode="intersect", blend=.002)]
        return last(n, o, top, foot, c, extra=extra, cuts=cuts, soft=.016)
    shaft = lambda c: S("cylinder", "shaft", [0, .155, -.14], [.118, .15, .142], c, round=.3, blend=.02)
    blue = part_("ankle", -.190, -.035, B_, [shaft(B_)])
    yellow = part_("front", -.038, .10, Y_)
    heel = part_("heel_red", -.3, -.187, R_, [shaft(R_)])
    toe = grp("toe", [ball("bulb", [0, .088, .132], [.200, .150, .196], R_), bx("floor", -.2, .2, .040, .3, -.2, .3, R_, mode="intersect", blend=.006)])
    tongue = box("tongue", [0, .205, -.072], [.056, .095, .018], R_, rotate=[-18, 0, 0], round=.8)
    rim = ring_("rim", mz, mx+.004, ml+.004, lambda z: .230, .0085, Y_)
    base = sole("sole", o, foot, [(-.25, 0), (-.07, 0), (-.069, .012), (.02, .012), (.021, 0), (.15, 0), (.25, .014)], K, g=.011, soft=.008,
                kids=[box("welt", [0, .030, 0], [.4, .004, .6], K, mode="seam", blend=.003)])
    pts = [(.215, -.067), (.190, -.064)]+[(y(z)+.004, z) for z in (-.04, -.012, .016)]
    lc = laces(pts, .030, Y_, r=.0058, rise=.008, cross=True)+[bow(pts[0][0]+.008, -.064, Y_, .0055, 1.7)]
    return "Giant clown shoe: round red bulb toe, yellow front, blue ankle with red heel, fat black sole, big yellow laces", [
        layer("Leather_red", "leather", [toe, heel, tongue, insole(mz, mx, ml, fl, R_)], rough=.3), layer("Leather_yellow", "leather", [yellow, rim], rough=.35),
        layer("Leather_blue", "leather", [blue], rough=.35), layer("Rubber", "rubber", [base]), layer("Cotton_laces", "cotton", lc)], dict(WORN)


def tube(n, z, a, b, y0, y1, c, **k): return S("cylinder", n, [0, (y0+y1)/2, z], [2*a, y1-y0, 2*b], c, **k)
def front_z(z, a, b, x): return z+b*math.sqrt(max(0, 1-(x/a)**2))


@piece("cowboy_boots")
def cowboy_boots():
    # one western boot: 30 cm long, 34 cm high, pointed toe, slanted 5 cm heel, flared stitched shaft
    L_, D, T, S_, I = "#b4673a", "#854524", "#e3b077", "#54361f", "#d6a674"
    o = dict(L=.300, wh=.040, wb=.050, tw=.031, tl=.055, form="point")
    foot = [(-.17, .060), (-.06, .055), (.035, .017), (.10, .017), (.17, .036)]
    top = [(-.17, .130), (-.12, .140), (-.06, .135), (-.02, .128), (.04, .082), (.10, .060), (.152, .044)]
    Z = -.078
    shaft = [lathe("shaft", [0, 0, Z], [[.054, .085], [.052, .15], [.055, .23], [.063, .335]], L_, blend=.022)]
    cuts = [lathe("in", [0, 0, Z], [[.040, .064], [.045, .15], [.048, .23], [.056, .335], [.058, .36]], I, mode="sub"),
            # the top is cut high at the sides, low in front and behind
            cyl("dip", [0, .385, Z], .056, .3, L_, axis="z", mode="sub", blend=.004),
            box("vamp", [0, .09, -.012], [.3, .13, .0026], D, mode="seam", blend=.002, rotate=[40, 0, 0]),
            box("counter", [0, .09, -.095], [.3, .13, .0026], D, mode="seam", blend=.002, rotate=[-28, 0, 0]),
            box("side", [0, .25, Z], [.3, .28, .0026], D, mode="seam", blend=.002)]
    up_ = last("upper", o, top, foot, L_, extra=shaft, cuts=cuts)
    pulls = [grp("pull", [bx("strap", .052, .067, .27, .36, Z-.014, Z+.014, D, round=.4), bx("eye", .03, .09, .333, .352, Z-.007, Z+.007, D, mode="sub")], mirror="x")]
    def rad_(y): return at_([(.085, .054), (.15, .052), (.23, .055), (.335, .063)], y)
    def on(a, y, r=.0022):
        a = math.radians(a); R = rad_(y)+.0004
        return [R*math.sin(a), y, Z+R*math.cos(a), r]
    stitch = []
    for s in (1, -1):
        stitch += [spl(f"flame{s}", [on(0, .165), on(22*s, .200), on(10*s, .232), on(30*s, .262), on(38*s, .290)], T),
                   spl(f"curl{s}", [on(20*s, .198), on(52*s, .215), on(50*s, .248), on(34*s, .238)], T),
                   spl(f"low{s}", [on(0, .185), on(14*s, .165), on(42*s, .172), on(62*s, .200)], T)]
    y = lambda z: at_(top, z)
    stitch += [spl("toe", [[-.020, y(.085)-.002, .085, .0022], [0, y(.108)+.0006, .108, .0022], [.020, y(.085)-.002, .085, .0022]], T),
               spl("toe2", [[-.022, y(.065)-.002, .065, .0022], [0, y(.088)+.0006, .088, .0022], [.022, y(.065)-.002, .065, .0022]], T)]
    stitch = [fine("stitch", stitch, 10)]
    base = sole("sole", o, foot, [(-.17, 0), (-.085, 0), (-.084, .040), (.045, 0), (.09, 0), (.17, .022)], S_, g=.0035,
                kids=[grp("slant", [side("w", [(-.20, -.02), (-.118, -.02), (-.158, .052), (-.20, .052)], .2, S_)], mode="sub"),
                      box("lift", [0, .014, -.11], [.3, .0024, .09], S_, mode="seam", blend=.002)])
    return "Brown western boot: pointed toe, slanted stacked heel, flared shaft with scalloped top, pull straps and curling stitches", [
        layer("Leather", "leather", [up_, *pulls, insole(Z, .036, .036, .064, I)], rough=.45), layer("Leather_stitch", "leather", stitch), layer("Leather_sole", "leather", [base], rough=.55)], dict(WORN)


@piece("rain_boots")
def rain_boots():
    # one rubber rain boot: 29 cm long, 34 cm high, smooth round foot, straight shaft, strap with buckle, pull tab
    C, D, I, E, M = "#5d7893", "#465d74", "#c3c9cf", "#3f4f5e", "#c3c8cd"
    o = dict(L=.290, wh=.047, wb=.058, tw=.050, tl=.055)
    foot = [(-.17, .034), (-.03, .032), (.04, .022), (.11, .022), (.17, .030)]
    top = [(-.17, .11), (-.12, .13), (-.05, .14), (-.01, .128), (.04, .098), (.10, .082), (.135, .066), (.15, .05)]
    Z = -.073
    shaft = [lathe("shaft", [0, 0, Z], [[.060, .07], [.056, .14], [.060, .22], [.066, .335]], C, blend=.03)]
    cuts = [lathe("in", [0, 0, Z], [[.040, .040], [.049, .14], [.053, .22], [.059, .335], [.060, .36]], I, mode="sub")]
    up_ = last("upper", o, top, foot, C, extra=shaft, cuts=cuts, soft=.018)
    trim = [torus("lip", [0, .335, Z], .0628, .0048, D), torus("foxing", [0, -.5, 0], .001, .001, D)][:1]
    fox = grp("foxing", [outline("o", o, .0028, D), solid("s", [(z, v+.022) for z, v in foot], foot, D, mode="intersect")])
    liner = torus("liner", [0, .332, Z], .0565, .003, I)
    strap = [torus("band", [0, .292, Z], .0645, .0045, D, ), bx("tab", -.078, -.058, .278, .306, Z-.016, Z+.022, D, round=.4) if False else
             grp("plate", [bx("p", .058, .072, .276, .308, Z-.008, Z+.030, D, round=.35)])]
    buckle = [grp("buckle", [bx("o", .069, .077, .278, .306, Z-.002, Z+.028, M, round=.3), bx("i", .05, .09, .286, .298, Z+.006, Z+.020, M, mode="sub")]),
              rod("pin", [.073, .292, Z-.002], [.073, .292, Z+.020], .0028, M)]
    tab = grp("tab", [bx("t", -.016, .016, .30, .370, Z-.074, Z-.060, D, round=.4), bx("e", -.007, .007, .343, .360, Z-.1, Z, D, mode="sub")])
    base = sole("sole", o, foot, [(-.17, 0), (.09, 0), (.17, .010)], E, g=.0065, kids=[lugs("tread", -.12, .12, 0, .024, E, .009, .007)])
    return "Navy rubber rain boot: tall open shaft, strap with a buckle, pull tab, thick treaded sole", [
        layer("Rubber", "rubber", [up_, fox, tab], rough=.3), layer("Rubber_trim", "rubber", [*trim, *strap, base], rough=.55), layer("Cotton", "cotton", [liner]),
        layer("Steel", "steel", buckle)], dict(WORN)


def boot(o, foot, top, Z, a, b, H, C, I, floor, cuts=(), extra=(), flare=1.0, fore=None):
    """Upper with an oval ankle shaft of half widths a, b up to H, hollow."""
    shaft = [tube("shaft", Z, a, b, .07, H, C, round=.04, blend=.022), *extra]
    hole = [tube("in", Z, a-.008, b-.009, floor, H+.1, I, mode="sub", blend=.003)]
    return last("upper", o, top, foot, C, extra=shaft, cuts=hole+list(cuts))


@piece("hiking_boots")
def hiking_boots():
    # one hiking boot 30 cm long, 18 cm high: brown leather, dark toe and heel rand, padded collar, hooks, deep lugs
    L_, D, K, S_, M, I, Rd = "#ac7a4a", "#80583a", "#4a4642", "#8d7a5e", "#b9bdc0", "#54493f", "#a8432c"
    o = dict(L=.295, wh=.048, wb=.060, tw=.052, tl=.055)
    foot = [(-.17, .050), (-.04, .048), (.04, .038), (.11, .038), (.17, .048)]
    top = [(-.17, .13), (-.13, .15), (-.05, .15), (-.02, .138), (.04, .105), (.095, .090), (.13, .080), (.155, .062)]
    Z, a, b, H = -.078, .051, .060, .205
    y = lambda z: at_(top, z)
    cuts = [box("toecap", [0, .08, .085], [.3, .10, .0025], D, mode="seam", blend=.002, rotate=[18, 0, 0]),
            box("quarter", [0, .08, -.020], [.3, .14, .0025], D, mode="seam", blend=.002, rotate=[35, 0, 0]),
            seamline("facing", top, -.015, .065, .030, D, mirror="x"), seamline("facing2", top, -.015, .065, -.030, D)]
    up_ = boot(o, foot, top, Z, a, b, H, L_, I, .056, cuts=cuts)
    rand = grp("rand", [outline("o", o, .003, K), solid("s", [(-.2, .085), (-.12, .085), (-.09, .055), (.07, .052), (.11, .070), (.2, .070)], foot, K, mode="intersect"),
                        outline("in", o, -.008, K, mode="sub")])
    collar = fine("collar", [spl("c", [[(a-.003)*math.sin(t), H+.001-.010*max(0, math.cos(t))**4, Z+(b-.004)*math.cos(t), .0095] for t in (i*math.pi/4 for i in range(9))], K)], 8)
    tongue = box("tongue", [0, .170, Z+b-.008], [.048, .090, .014], D, rotate=[-12, 0, 0], round=.7)
    zf = front_z(Z, a, b, .022)
    pts = [(y(z)+.002, z) for z in (.062, .040, .018, -.004)]+[(.150, zf+.002), (.172, zf), (.192, zf-.001)]
    hooks = eyelets(pts, .022, M, .010)
    lc = laces(pts, .022, S_, r=.0034, rise=.005, cross=True)+[bow(.198, front_z(Z, a, b, 0)+.004, S_, .0032, 1.2)]
    base = sole("sole", o, foot, [(-.17, .004), (-.14, 0), (.08, 0), (.17, .020)], K, g=.0075,
                kids=[box("mid", [0, .030, 0], [.3, .0028, .4], K, mode="seam", blend=.0025), lugs("tread", -.125, .13, 0, .030, K, .013, .013)])
    mid = grp("midsole", [outline("o", o, .0095, S_), solid("s", [(z, v-.004) for z, v in foot], [(z, v-.018) for z, v in foot], S_, mode="intersect", blend=.003)])
    loop = torus("loop", [0, .206, Z-b+.004], .012, .0038, Rd, axis="x")
    return "Brown hiking boot: padded collar, dark rubber rand, metal lace hooks, thick sole with deep lugs", [
        layer("Leather", "leather", [up_, tongue, insole(Z, .037, .044, .056, I)]), layer("Rubber", "rubber", [rand, base, collar]), layer("Rubber_midsole", "rubber", [mid]),
        layer("Steel", "steel", hooks), layer("Cotton_laces", "cotton", lc), layer("Cloth", "cloth", [loop])], dict(WORN)


@piece("snow_boots")
def snow_boots():
    # one winter boot 30 cm long, 29 cm high: rubber foot, quilted grey shaft, fur cuff, two straps
    G, D, K, F, S_, M = "#77797d", "#55585d", "#34353a", "#b9b7b4", "#c5c2ba", "#b9bdc0"
    o = dict(L=.300, wh=.050, wb=.061, tw=.053, tl=.058)
    foot = [(-.17, .040), (.05, .036), (.11, .036), (.17, .046)]
    top = [(-.17, .10), (-.12, .13), (-.05, .14), (-.01, .13), (.04, .105), (.10, .09), (.14, .075), (.16, .055)]
    Z, a, b = -.072, .060, .068
    # foot: rubber shell, the quilted shaft above it
    hole = [tube("in", Z, a-.012, b-.013, .046, .5, D, mode="sub", blend=.003)]
    low = last("foot", o, top, foot, K, cuts=hole, soft=.016)
    quilt = [tube("q", Z, a+.002, b+.002, .092, .258, G, round=.12),
             *[box(f"s{i}", [0, y, Z], [.3, .004, .3], D, mode="seam", blend=.006) for i, y in enumerate((.138, .174, .214))]]
    front = ball("instep", [0, .112, -.018], [.094, .074, .100], G, blend=.03)
    shaft = grp("shaft", quilt+[front, tube("in", Z, a-.012, b-.013, .06, .5, D, mode="sub"), bx("low", -.2, .2, .098, .5, -.2, .2, G, mode="intersect", blend=.004)])
    cuff = [fine("cuff", [spl("c", [[(a-.003)*math.sin(t), y, Z+(b-.003)*math.cos(t), .019] for t in (i*math.pi/4 for i in range(9))], F)], 8) for y in (.258, .276)]
    pts = [(y_, front_z(Z, a, b+.006, .026)) for y_ in (.158, .194, .230)]
    lc = laces([(.130, pts[0][1]+.016), *pts], .024, K, r=.0035, rise=.004, cross=True)
    def strap(n, y): return grp(n, [tube("o", Z, a+.0055, b+.0065, y, y+.014, K, round=.3), tube("i", Z, a-.008, b-.009, .0, .5, K, mode="sub")])
    buckles = [bx(f"b{i}", a-.001, a+.011, y-.003, y+.017, Z-.004, Z+.020, M, round=.3) for i, y in enumerate((.154, .214))]
    base = sole("sole", o, foot, [(-.17, .004), (-.13, 0), (.08, 0), (.17, .022)], S_, g=.006, soft=.004)
    tread = grp("tread", [outline("o", o, .0075, K), solid("s", [(-.17, .016), (.08, .012), (.17, .030)], [(-.17, .004), (-.13, 0), (.08, 0), (.17, .022)], K, mode="intersect"),
                          lugs("lugs", -.12, .13, 0, .028, K, .011, .008)])
    return "Grey snow boot: rubber foot, quilted shaft with a fleece cuff, laces and buckled straps, ridged sole", [
        layer("Rubber", "rubber", [low, tread], rough=.6), layer("Cloth", "cloth", [shaft], rough=.7, hollow=True), layer("Rubber_straps", "rubber", [strap("s1", .150), strap("s2", .212)]),
        layer("Wool", "wool", cuff), layer("Rubber_sole", "rubber", [base]), layer("Cotton_laces", "cotton", lc), layer("Steel", "steel", buckles), layer("Wool_lining", "wool", [insole(Z, .044, .050, .046, F)])], dict(WORN)


@piece("combat_boots")
def combat_boots():
    # one combat boot 30 cm long, 25 cm high: olive-brown worn leather, many crossed laces, lugged sole
    L_, D, K, C, M, I = "#8a7a54", "#62553a", "#48413a", "#3a352d", "#bdb7a4", "#a39270"
    o = dict(L=.295, wh=.047, wb=.058, tw=.050, tl=.056)
    foot = [(-.17, .044), (-.04, .042), (.04, .030), (.11, .030), (.17, .040)]
    top = [(-.17, .11), (-.13, .14), (-.05, .14), (-.02, .130), (.04, .092), (.095, .078), (.13, .072), (.155, .055)]
    Z, a, b, H = -.076, .050, .059, .250
    y = lambda z: at_(top, z)
    cuts = [box("toecap", [0, .07, .080], [.3, .10, .0028], D, mode="seam", blend=.0025), box("toecap2", [0, .07, .088], [.3, .10, .0016], D, mode="seam", blend=.0012),
            box("counter", [0, .08, -.095], [.3, .14, .0025], D, mode="seam", blend=.002, rotate=[-24, 0, 0]),
            box("shaft_seam", [0, .19, Z-.012], [.3, .14, .0025], D, mode="seam", blend=.002),
            seamline("facing", top, -.015, .062, .028, D, mirror="x"), seamline("facing2", top, -.015, .062, -.028, D),
            box("band", [0, H-.022, Z], [.3, .0028, .3], D, mode="seam", blend=.002)]
    up_ = boot(o, foot, top, Z, a, b, H, L_, I, .050, cuts=cuts)
    tongue = box("tongue", [0, .190, Z+b-.010], [.040, .115, .012], D, rotate=[-5, 0, 0], round=.6)
    zf = front_z(Z, a, b, .019)+.001
    pts = [(y(z)+.002, z) for z in (.056, .032, .008)]+[(.128, zf+.004), (.152, zf), (.180, zf), (.208, zf), (.234, zf)]
    eyes = eyelets(pts, .019, M, .009)
    lc = laces(pts, .019, C, r=.003, rise=.004, cross=True)+[bow(.238, front_z(Z, a, b, 0)+.004, C, .0028, 1.1)]
    tab = grp("tab", [bx("t", -.012, .012, .225, .278, Z-b-.006, Z-b+.006, D, round=.4), bx("e", -.005, .005, .256, .268, Z-.2, Z, D, mode="sub")])
    base = sole("sole", o, foot, [(-.17, 0), (-.06, 0), (-.059, .012), (.03, .006), (.08, 0), (.17, .016)], K, g=.0075,
                kids=[box("welt", [0, .028, 0], [.3, .0028, .4], K, mode="seam", blend=.0025), lugs("tread", -.125, .13, 0, .026, K, .011, .011)])
    return "Worn olive-brown combat boot: tall laced shaft, stitched toe cap, pull tab, heavy lugged sole", [
        layer("Leather", "leather", [up_, tongue, tab, insole(Z, .037, .044, .050, I)], rough=.65), layer("Rubber", "rubber", [base]), layer("Steel", "steel", eyes), layer("Cotton_laces", "cotton", lc)], dict(WORN)


@piece("platform_shoes")
def platform_shoes():
    # one black platform lace-up 27 cm: 5 cm front, 9 cm block heel, ridged edge
    L_, D, K, I = "#6a6772", "#48454e", "#55525b", "#9a8474"
    o = dict(L=.275, wh=.044, wb=.056, tw=.050, tl=.052)
    foot = [(-.16, .100), (-.06, .096), (.03, .058), (.11, .056), (.16, .064)]
    top = [(-.16, .150), (-.14, .162), (-.10, .156), (-.06, .152), (-.04, .166), (.035, .120), (.09, .106), (.12, .100), (.145, .082)]
    mz, mx, ml, fl = -.084, .033, .046, .104
    y = lambda z: at_(top, z)
    cuts = mouth(mz, mx, ml, fl, I, (.045, .036, .09))
    cuts += [box("counter", [0, .12, -.080], [.3, .11, .0022], D, mode="seam", blend=.0018, rotate=[-22, 0, 0]),
             seamline("facing", top, -.040, .040, .027, D, mirror="x"), seamline("facing2", top, -.040, .040, -.027, D),
             seamline("apron", top, .040, .105, .030, D, mirror="x"), seamline("apron2", top, .040, .105, -.030, D),
             box("apron_end", [0, y(.105), .105], [.063, .025, .0024], D, mode="seam", blend=.002)]
    up_ = last("upper", o, top, foot, L_, cuts=cuts)
    pts = [(y(z)+.001, z) for z in (-.032, -.014, .004, .022)]
    lc = laces(pts, .018, D, r=.003, rise=.003)+[bow(pts[0][0]+.001, pts[0][1]-.006, D, .0028, 1.15)]
    rim = ring_("rim", mz, mx+.0015, ml+.0015, lambda z: y(z)-.004, .0045, D)
    base = sole("sole", o, foot, [(-.16, 0), (-.062, 0), (-.052, .040), (-.015, .036), (.025, 0), (.10, 0), (.16, .012)], K, g=.0075, soft=.006,
                kids=[box("welt", [0, .0, 0], [.3, .004, .42], K, mode="seam", blend=.0025, at_=None) if False else
                      grp("welt", [solid("w", [(z, v-.009) for z, v in foot], [(z, v-.013) for z, v in foot], K)], mode="sub"),
                      lugs("tread", -.12, .13, 0, .025, K, .012, .014)])
    core = grp("welt_core", [outline("o", o, .002, D), solid("s", [(z, v-.008) for z, v in foot], [(z, v-.014) for z, v in foot], D, mode="intersect")])
    return "Black platform lace-up: thick ridged sole rising to a chunky block heel, round toe, apron seam", [
        layer("Leather", "leather", [up_, rim], rough=.3), layer("Rubber", "rubber", [base, core], rough=.6), layer("Cotton_laces", "cotton", lc), layer("Leather_insole", "leather", [insole(mz, mx, ml, fl, I)])], dict(WORN)


@piece("soccer_cleats")
def soccer_cleats():
    # one football boot 29 cm: low black upper, white collar and tongue, white studs
    L_, D, W, E, I = "#53555e", "#8e929b", "#f2f3f5", "#e2e4e8", "#c9ccd0"
    o = dict(L=.285, wh=.039, wb=.052, tw=.042, tl=.052)
    foot = [(-.16, .032), (-.05, .029), (.03, .022), (.10, .022), (.16, .032)]
    top = [(-.16, .078), (-.135, .100), (-.10, .084), (-.06, .078), (-.025, .096), (.04, .066), (.095, .050), (.125, .044), (.148, .032)]
    mz, mx, ml, fl = -.083, .031, .050, .036
    y = lambda z: at_(top, z)
    cuts = mouth(mz, mx, ml, fl, I, (.045, .034, .09))
    cuts += [box("counter", [0, .05, -.092], [.3, .10, .0022], D, mode="seam", blend=.0018, rotate=[-30, 0, 0])]
    up_ = last("upper", o, top, foot, L_, cuts=cuts)
    ribs = [fine("ribs", [spl(f"r{i}", [[-.040, y(z)-.022, z-.008, .0022], [-.015, y(z+.006)-.0004, z+.006, .0022], [.015, y(z+.006)-.0004, z+.006, .0022], [.040, y(z)-.022, z-.008, .0022]], D)
                          for i, z in enumerate((.066, .086, .106))], 10)]
    tongue = box("tongue", [0, y(-.03)+.001, -.036], [.038, .012, .042], W, rotate=[round(tilt(top, -.05, -.01), 2)-8, 0, 0], round=.9)
    pts = [(y(z)+.002, z) for z in (-.016, -.001, .014, .029, .043)]
    lc = laces(pts, .019, D, r=.0028, rise=.003, cross=True)
    rim = ring_("rim", mz, mx+.002, ml+.002, lambda z: y(z)-.004, .0062, W)
    base = sole("sole", o, foot, [(-.16, .016), (-.06, .016), (.09, .016), (.16, .030)], E, g=.003)
    studs = []
    for i, (x, z) in enumerate(((.027, -.110), (.028, -.070), (.038, .030), (.038, .075), (.025, .112))):
        studs.append(lathe(f"stud{i}", [x, 0, z], [[.0065, 0], [.0105, .0185 if z < .1 else .022]], W, mirror="x"))
    heel_patch = grp("heel_white", [outline("o", o, .0022, W), solid("s", [(-.17, .098), (-.105, .074), (-.095, .040)], [(-.17, .050), (-.105, .040), (-.095, .038)], W, mode="intersect"),
                                    outline("in", o, -.006, W, mode="sub")])
    return "Black football boot: low laced upper with stitched ribs on the toe, white collar, tongue and heel, studded white sole", [
        layer("Leather", "leather", [up_], rough=.38), layer("Leather_stitch", "leather", ribs), layer("Leather_white", "leather", [rim, tongue, heel_patch]),
        layer("Plastic", "plastic", [base, *studs]), layer("Cotton_laces", "cotton", lc), layer("Cloth", "cloth", [insole(mz, mx, ml, fl, I)])], dict(WORN)


run(__file__)
