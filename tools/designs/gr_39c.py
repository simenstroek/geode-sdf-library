"""Grow sheet 39, rows 5-6: fruit, vegetables, pickles, bowls and an egg tart."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32d import at_, polar, basil, leaflet
from gr_34a import plate, glazed
OUT.clear()

KITCHEN = {"mount": "surface", "setting": ["kitchen"]}
def soupy(y, size): return {**KITCHEN, "sockets": {"soup": {"for": "stew", "at": [0, y, 0], "size": size}}}
def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)


# ---------------------------------------------------------------- fruit
@piece("pineapple_rings")
def pineapple_rings():
    # plate 18 cm; three rings 9 cm across, 3 cm core hole, 1.3 cm thick, overlapping
    Y, L, D = "#ffe45c", "#fff3a6", "#f5cd3c"
    def ring_(n, x, y, z, a, tilt=0, roll=0, c=Y):
        R, ri, h = .045, .016, .013
        k = [cyl("disc", [0, 0, 0], R, h, c, round=.35), cyl("hole", [0, 0, 0], ri, .05, D, mode="sub", blend=.0025, round=0)]
        for i in range(24):
            q = i*15+(i % 3)*2
            k.append(cyl(f"nick{i}", P((R+.0012)*cs(q), 0, (R+.0012)*sn(q)), .0032, .04, D, mode="sub", blend=.001, round=0))
        rays = [rod(f"ray{i}", P((ri+.004)*cs(q), h/2-.0006, (ri+.004)*sn(q)), P((R-.007-(i % 3)*.003)*cs(q), h/2-.0006, (R-.007-(i % 3)*.003)*sn(q)), .0011, L, round_=1) for i, q in enumerate(range(5, 365, 20))]
        core = torus("core", [0, h/2-.0012, 0], ri+.0045, .0016, L)
        return at_(n, [grp(n + "_d", k), core, *rays], x, y, z, a, tilt=tilt, roll=roll)
    rings = [ring_("back", .0, .0137, -.03, 10, c="#ffdd50"), ring_("left", -.034, .0137, .022, 50, c="#ffe154"), ring_("front", .027, .024, .016, -10, tilt=3, roll=12)]
    return "Three pineapple rings with notched edges overlapping on a plate", [glazed(plate(.092)), layer("Fruit", "fruit", rings, rough=.35)], KITCHEN


@piece("kumquat")
def kumquat():
    # plate 15 cm; kumquats 4.4 x 3.2 cm: five whole, one halved toward the front
    O, O2, S_, W, G = "#ffab1c", "#ff980c", "#ffcc55", "#fbe7b0", "#6f8a2f"
    def fruit(n, x, y, z, a, roll, c, stem=True):
        k = [ball("skin", [0, 0, 0], [.045, .033, .033], c)]
        if stem: k += [ball("calyx", [.0222, 0, 0], [.0035, .01, .01], G), rod("stalk", [.022, 0, 0], [.0265, .001, 0], .0016, G, round_=1)]
        else: k.append(ball("end", [-.0222, 0, 0], [.003, .005, .005], "#b97318"))
        return at_(n, k, x, y, z, a, roll=roll)
    fr = [fruit("a", -.031, .0235, .002, 22, 0, O), fruit("b", .033, .0235, .0, 155, 0, O2, False), fruit("c", -.022, .0228, -.034, -15, 0, O2),
          fruit("d", .022, .0228, -.033, 40, 0, O, False), fruit("e", .0, .047, -.017, 25, 16, O)]
    # half: cut face tipped up toward the viewer
    half = [grp("rind", [ball("skin", [0, 0, 0], [.035, .035, .042], O), bx("cut", -.05, .05, -.05, .05, 0, .06, W, mode="sub")]),
            cyl("pith", [0, 0, -.0002], .0158, .0016, W, axis="z", round=0), cyl("flesh", [0, 0, .0002], .0139, .0018, S_, axis="z", round=0),
            cyl("heart", [0, 0, .0009], .0028, .0014, W, axis="z")]
    half += [rod(f"seg{i}", [0, 0, .0009], P(.0138*cs(q), .0138*sn(q), .0009), .0007, W, round_=1) for i, q in enumerate(range(10, 370, 45))]
    fr.append(at_("half", half, .004, .0225, .034, 0, tilt=-28))
    return "Kumquats heaped on a plate, one cut open to show its segments", [glazed(plate(.075)), layer("Fruit", "fruit", fr, rough=.3)], KITCHEN


@piece("rutabaga")
def rutabaga():
    # root 13 cm across, 16 cm from tail to crown, lying on a 20 cm plate: purple shoulders, ridged crown
    C, V, T, R_ = "#efd596", "#a2628f", "#b39a5e", "#d8bb7a"
    prof = [[.004, -.085], [.012, -.07], [.022, -.06], [.043, -.048], [.06, -.026], [.066, .0], [.063, .026], [.05, .047], [.032, .058], [.024, .066], [.021, .074]]
    body = lathe("root", [0, 0, 0], prof, C)
    skin = grp("purple", [lathe("o", [0, 0, 0], [[r+.0007, h] for r, h in prof], V), grp("keep", [ball("main", [.012, .085, .018], .17, V), *[ball(f"edge{i}", P(x, y, z), d, V, blend=.008) for i, (x, y, z, d) in enumerate([(.045, -.004, .03, .05), (-.048, .012, .032, .034), (.0, -.008, .056, .03), (.052, .006, -.03, .036), (-.03, .002, -.05, .04), (-.062, .022, -.004, .028)])]], mode="intersect", blend=.001)])
    crown = [torus(f"scar{i}", [0, y, 0], r, .0038, c) for i, (y, r, c) in enumerate([(.062, .025, T), (.068, .022, "#c9b274"), (.074, .019, T)])]
    crown += [cyl("top", [0, .075, 0], .019, .008, "#c9b274", round=.4)]
    crown += [rod(f"stub{i}", [x, .074, z], [x*1.5, .085, z*1.5], .0045, "#a9a45c" if i % 2 else T, round_=1) for i, (x, z) in enumerate([(.0, .0), (.009, .006), (-.008, .005), (.002, -.01)])]
    creases = [torus(f"crease{i}", [0, y, 0], r, .0016, R_) for i, (y, r) in enumerate([(-.062, .0203), (-.052, .0365), (-.037, .0526)])]
    tail = [spl_ for spl_ in [fine("tail", [spl("t", [[.0, -.078, 0, .006], [.002, -.092, .002, .0036], [-.008, -.104, .006, .0022]], R_)], 10)]]
    hairs = [rod(f"hair{i}", a, b, .0014, R_, round_=1) for i, (a, b) in enumerate([([.02, -.058, .006], [.034, -.072, .012]), ([-.012, -.064, .014], [-.018, -.078, .026]), ([.006, -.07, -.012], [.012, -.084, -.022])])]
    lie = grp("lie", [grp("turn", [body, skin, *crown, *creases, *tail, *hairs], rotate=[0, 0, -58])], at=[.004, .074, -.002], rotate=[0, 22, 0])
    return "Rutabaga: round cream root with purple shoulders and a ridged leaf-scar crown, on a plate", [glazed(plate(.1)), layer("Vegetable", "vegetable", [lie], rough=.6)], KITCHEN


# ---------------------------------------------------------------- greens
@piece("bok_choy")
def bok_choy():
    # 24 cm long, lying: fat white spoon stems wrapped together at the base, broad cupped dark leaves
    W, W2, W3, V = "#eef2d6", "#dde9b8", "#c3d98f", "#c8dc98"
    def leaf(n, L, Wd, c, base, yaw, pitch, roll):
        R, t = .11, .0046
        def y_(u, w=0): return R - math.sqrt(R*R - (L*u - L/2)**2 - w*w) + t*.5
        blade = grp("blade", [ball("o", [L/2, R, 0], 2*R, c), ball("i", [L/2, R, 0], 2*(R-t), c, mode="sub"),
                              ball("keep", [L/2, .03, 0], [L, .11, Wd], c, mode="intersect", blend=.001),
                              *[ball(f"wave{i}", P(L*u, .02, s*Wd*.57), [L*.16, .07, Wd*.16], c, mode="sub", blend=.006) for i, (u, s) in enumerate([(.4, 1), (.7, -1), (.82, 1), (.28, -1)])]])
        rib = fine("rib", [spl("r", [[-.02, y_(.04)-.002, 0, .0065], [L*.22, y_(.22)+.0012, 0, .0042], [L*.52, y_(.52)+.0006, 0, .0025], [L*.82, y_(.82), 0, .0014]], V)], 10)
        veins = [bent(f"v{i}", [(L*u, y_(u)+.0003, 0), (L*(u+.1), y_(u+.1, Wd*.17)+.0003, s*Wd*.17), (L*(u+.22), y_(u+.22, Wd*.3)+.0002, s*Wd*.3)], .0012, V, f=.01, seg=2) for i, (u, s) in enumerate([(.24, 1), (.3, -1), (.46, 1), (.52, -1)])]
        return grp(n, [blade, rib, *veins], at=P(*base), rotate=[roll, yaw, pitch])
    def stem(n, pts, c): return fine(n, [spl(n, pts, c, blend=.001)], 10)
    stems = [stem("s_front", [[.006, .024, .008, .019], [.05, .024, .024, .017], [.092, .031, .03, .009], [.125, .04, .034, .0045]], W),
             stem("s_back", [[.006, .026, -.008, .019], [.05, .028, -.022, .016], [.092, .038, -.028, .009], [.125, .048, -.032, .0045]], W2),
             stem("s_top", [[.006, .032, .0, .018], [.05, .042, .002, .015], [.09, .054, .0, .0085], [.125, .066, -.002, .0045]], W2),
             stem("s_mid", [[.006, .022, .0, .02], [.05, .024, .002, .017], [.1, .027, .004, .009], [.13, .03, .006, .0045]], W3),
             stem("s_low", [[.006, .019, .012, .016], [.04, .016, .032, .012], [.08, .018, .05, .007], [.105, .022, .06, .0045]], W3)]
    butt = [ball("belly", [.022, .026, .0], [.05, .042, .05], W), cyl("butt", [-.002, .025, .0], .0145, .012, "#e3dbb4", axis="x", round=.4), cyl("scar", [-.0085, .025, 0], .0095, .003, "#cfc490", axis="x", round=.3)]
    leaves = [leaf("l_back", .125, .082, "#3d7c30", (.11, .04, -.03), 24, 30, 30),
              leaf("l_top", .145, .09, "#579a38", (.11, .06, -.002), 4, 36, 10),
              leaf("l_front", .12, .078, "#478a32", (.11, .033, .032), -26, 18, -26),
              leaf("l_mid", .13, .072, "#66a83e", (.112, .03, .006), -2, 10, -4),
              leaf("l_low", .095, .056, "#3d7c30", (.09, .016, .052), -36, 4, -10)]
    g = lambda n, s: grp(n, [grp(n + "_o", s, at=[-.11, 0, 0])], rotate=[0, 30, 0])
    return "Bok choy lying: white spoon stems wrapped together, broad cupped dark leaves", [layer("Vegetable", "vegetable", [g("stems", stems + butt)], rough=.45), layer("Leaf", "leaf", [g("leaves", leaves)], rough=.55)], KITCHEN


@piece("endive")
def endive():
    # two heads 16 cm long, 5.5 cm thick, lying side by side: tight pointed buds of pale leaves, yellow tips
    W, W2, Y, Y2, B = "#fcfbea", "#f1efd2", "#f2ea78", "#e0e66a", "#d9c79a"
    prof = [[.015, 0], [.022, .008], [.028, .035], [.027, .06], [.022, .09], [.0155, .115], [.009, .14], [.004, .158]]
    def grow(g): return [[max(r+g, .0025), h + (g if i == len(prof)-1 else 0)] for i, (r, h) in enumerate(prof)]
    def head(n, x, z, yaw, seed):
        k = [lathe("core", [0, 0, 0], prof, W2), cyl("cut", [0, .0005, 0], .012, .004, B, round=.3)]
        for i, (q, g, reach, c) in enumerate([(90, .002, .163, W), (200, .0028, .14, W), (-20, .0036, .148, W), (145, .0044, .112, W2), (38, .0052, .122, W), (-95, .0033, .132, W2)]):
            q += seed
            def blade(nm, g_, col, extra=()):
                return grp(nm, [lathe("o", [0, 0, 0], grow(g_), col), lathe("h", [0, 0, 0], [[max(r-.004, .001), h] for r, h in prof[:-1]], col, mode="sub"),
                                ball("keep", P(.03*cs(q), reach*.34, .03*sn(q)), [.052, reach*1.34, .052], col, mode="intersect", blend=.0008), *extra])
            k.append(blade(f"leaf{i}", g, c))
            k.append(blade(f"tip{i}", g+.0005, Y if i % 2 else Y2, [ball("above", P(.014*cs(q), reach+.012, .014*sn(q)), .1+(i % 3)*.008, Y, mode="intersect")]))
        k.append(lathe("point", [0, 0, 0], [[.012, .132], [.0075, .15], [.0035, .161]], Y))
        lay = grp(n + "_lay", [grp(n + "_axis", k, rotate=[0, 0, -90])], at=[-.08, 0, 0])
        return grp(n, [lay], at=[x, .031, z], rotate=[0, yaw, 0])
    heads = [head("back", -.014, -.028, 34, 0), head("front", .022, .03, 30, 24)]
    return "Two endives: tight pointed buds of white leaves with pale yellow tips", [layer("Vegetable", "vegetable", heads, rough=.45)], KITCHEN


@piece("shallot")
def shallot():
    # plate 19 cm; three copper shallots 5 cm wide, 6.5 high, one halved showing purple rings
    C, C2, St, N, R_ = "#d8805c", "#eda67a", "#bb654c", "#c9a06a", "#a98a60"
    prof = [[.009, -.028], [.019, -.023], [.0248, -.01], [.025, .002], [.021, .015], [.012, .026], [.0055, .033], [.0035, .04]]
    def rad_(h): return next((a[0]+(b[0]-a[0])*(h-a[1])/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= h <= b[1]), .004)
    def neck(n, x): return [fine(n + "neck", [spl("n", [[0, .036, 0, .004], [x, .046, 0, .0026], [x*2.6, .053, .002, .0016]], N)], 10),
                            fine(n + "wisp", [spl("w", [[0, .038, 0, .0024], [-x, .044, .003, .0016], [-x*2, .048, .004, .0011]], N)], 10)]
    def bulb(n, x, y, z, a, tilt, roll, s, c):
        k = [lathe("bulb", [0, 0, 0], prof, c)]
        for i, q in enumerate(range(0, 360, 40)):
            pts = [((rad_(h)+.0001)*cs(q+i % 2*9), h, (rad_(h)+.0001)*sn(q+i % 2*9)) for h in (-.022, -.01, .004, .016, .027, .036)]
            k.append(bent(f"vein{i}", pts, .00075, C2 if i % 3 else St, f=.006, seg=1))
        k += neck(n, .003)
        k += [cyl("root", [0, -.0285, 0], .0085, .005, R_, round=.5)] + [rod(f"r{i}", P(.005*cs(q), -.029, .005*sn(q)), P(.009*cs(q), -.0345, .009*sn(q)), .0011, R_, round_=1) for i, q in enumerate(range(0, 360, 60))]
        return at_(n, [grp(n + "_s", k, size=s)] if s != 1 else k, x, y, z, a, tilt=tilt, roll=roll)
    bulbs = [bulb("a", -.04, .031, -.004, 10, 8, 62, 1.0, C), bulb("b", -.001, .037, -.033, -30, 4, -24, 1.06, St), bulb("c", -.012, .0285, .04, 20, -4, 78, .95, C)]
    # the half: flat face up toward the viewer, layered rings
    def flat(n, k, d, col):
        return grp(n, [lathe("o", [0, 0, 0], [[r*k, h*k - (1-k)*.009] for r, h in prof], col), bx("slab", -.05, .05, -.06, .06, -.006, d, col, mode="intersect")])
    half = [grp("skin", [lathe("o", [0, 0, 0], prof, C), bx("cut", -.05, .05, -.06, .06, 0, .06, C, mode="sub")])]
    half += [flat(f"ring{i}", k, .0002+i*.00022, col) for i, (k, col) in enumerate([(.93, "#f4eaf0"), (.79, "#a9628f"), (.73, "#f4eaf0"), (.58, "#a9628f"), (.52, "#f4eaf0"), (.36, "#b4749e"), (.29, "#f6efe4"), (.12, "#e5d6c6")])]
    half += neck("h", .002)
    bulbs.append(at_("half", half, .046, .027, .018, -14, tilt=-48, roll=-26))
    return "Shallots on a plate, one halved to show its purple rings", [glazed(plate(.098)), layer("Vegetable", "vegetable", bulbs, rough=.4)], KITCHEN


@piece("chives")
def chives():
    # bundle 30 cm long of 36 thin tubes, tied a third up from the cut ends; tips fan out
    rnd = random.Random(4)
    G = ["#3f8426", "#4c9430", "#5aa23a", "#36761f"]
    spots = [(0, 0)] + [(.0036*cs(q), .0036*sn(q)) for q in range(0, 360, 60)] + [(.0071*cs(q+15), .0071*sn(q+15)) for q in range(0, 360, 30)] + [(.0105*cs(q), .0105*sn(q)) for q in range(0, 360, 21)]
    tubes, tops = [], []
    for i, (u, v) in enumerate(spots[:36]):
        y, z = .0145+v, u
        a = (-.15 + rnd.uniform(-.008, .009), max(.0022, y+v*.7+rnd.uniform(-.002, .002)), z*2.4+rnd.uniform(-.003, .003))
        m = (-.06, y, z)
        fan = rnd.uniform(-.008, .008)
        b = (.035+rnd.uniform(-.01, .01), max(.004, y+v*1.6+rnd.uniform(-.003, .004)), z*2.6+fan)
        t = (.125+rnd.uniform(-.022, .024), max(.0024, y+v*3+rnd.uniform(-.008, .012)), z*5.6+fan*2.2+rnd.uniform(-.008, .008))
        c = G[i % 4]
        tubes += [rod(f"a{i}", P(*a), P(*m), .0019, c, round_=.4), rod(f"b{i}", P(*m), P(*b), .0019, c, round_=1), rod(f"c{i}", P(*b), P(*t), .0017, c, round_=1)]
        tops.append(ball(f"end{i}", P(a[0]-.0002, a[1], a[2]), [.0018, .0031, .0031], "#b9d67c"))
    tie = [torus("tie", [-.06, .0145, 0], .0125, .0022, "#d8c48a", axis="x"), torus("tie2", [-.0565, .0145, 0], .0124, .0017, "#c8b274", axis="x")]
    g = lambda n, s: grp(n, s, rotate=[0, 32, 0])
    return "Bunch of chives tied together, cut ends level and tips fanning out", [layer("Herb", "herb", [g("tubes", tubes + tops)], rough=.55), layer("Straw", "straw", [g("tie", tie)])], KITCHEN


# ---------------------------------------------------------------- pickles
def glass_bowl():
    """Small glass bowl 11 cm, 5 cm high, thick rim."""
    C = "#cfdcda"
    return [shell("bowl", [[.034, 0], [.043, .004], [.05, .016], [.052, .03], [.0525, .042]], .0032, C, floor=.006), torus("lip", [0, .0425, 0], .0524, .0025, C),
            torus("band", [0, .033, 0], .0522, .0014, C)]


@piece("capers")
def capers():
    # glass bowl 11 cm heaped with capers 1 cm across
    rnd = random.Random(7)
    cols = ["#858a32", "#959a3c", "#727a2a", "#9ea046"]
    buds = [lathe("bed", [0, 0, 0], [[.035, .006], [.047, .018], [.0485, .036], [.03, .044], [.008, .047]], "#555c20")]
    k = 0
    for R, n, y in [(.0435, 26, .042), (.0345, 20, .046), (.0245, 14, .0495), (.0145, 8, .0525), (.0045, 3, .055)]:
        for i in range(n):
            q = i*360/n + R*3000 + rnd.uniform(-4, 4)
            x, z = R*cs(q), R*sn(q); d = rnd.uniform(.0092, .0118); yy = y+rnd.uniform(-.0015, .002)
            buds.append(ball(f"c{k}", P(x, yy, z), P(d, d*.9, d*1.05), cols[k % 4]))
            if k % 4 == 1: buds.append(ball(f"nub{k}", P(x+d*.25, yy+d*.42, z), .0036, "#9a9648", blend=.002))
            k += 1
    return "Capers heaped in a small glass bowl", [layer("Clear_glass", "clear_glass", glass_bowl(), hollow=True), layer("Vegetable", "vegetable", buds, rough=.25)], KITCHEN


@piece("pickled_onions")
def pickled_onions():
    # glass bowl 11 cm full of pink onion rings
    rnd = random.Random(3)
    cols = ["#e0407f", "#ee6a9d", "#c92a6c", "#f49abc"]
    core = [lathe("bed", [0, 0, 0], [[.035, .006], [.047, .018], [.0485, .036], [.032, .045], [.008, .049]], "#c53a70")]
    rings = []
    spots = [(.031, 0, .041, 8), (.031, 52, .043, 10), (.031, 103, .041, 9), (.031, 155, .042, 8), (.031, 207, .043, 11), (.031, 258, .041, 8), (.031, 310, .042, 9),
             (.019, 25, .049, 12), (.019, 100, .048, 9), (.019, 170, .049, 11), (.019, 245, .048, 10), (.019, 318, .049, 12), (.006, 60, .055, 15), (.01, 220, .056, 13)]
    for i, (r, q, y, tilt) in enumerate(spots):
        x, z = polar(r, q); R = rnd.uniform(.0125, .0165) if r > .008 else .018
        rings.append(at_(f"ring{i}", [torus("r", [0, 0, 0], R, .0022, cols[i % 4])], x, y, z, rnd.uniform(0, 360), tilt=tilt+rnd.uniform(-4, 14), roll=rnd.uniform(-14, 14)))
        if i % 2 == 0: rings.append(at_(f"in{i}", [torus("r", [0, 0, 0], R*.55, .0019, cols[(i+2) % 4])], x, y-.0006, z, rnd.uniform(0, 360), tilt=tilt, roll=rnd.uniform(-10, 10)))
    for i in range(10):
        q = i*36+14; r = .036 if i % 2 else .024
        pts = [(r*cs(q+d*9)+.002*cs(q)*d*d, (.052 if r < .03 else .042)+.003*(1-d*d), r*sn(q+d*9)) for d in (-1.3, 0, 1.3)]
        rings.append(bent(f"strip{i}", pts, .0021, cols[(i+1) % 4], f=.01, seg=2))
    return "Pink pickled onion rings in a small glass bowl", [layer("Clear_glass", "clear_glass", glass_bowl(), hollow=True), layer("Vegetable", "vegetable", core + rings, rough=.25)], KITCHEN


def stone_bowl(c="#d9d0bc", lip="#a9885f", inside=None, R=.072, H=.06):
    k = R/.072; h = H/.06
    return [shell("bowl", [[.036*k, 0], [.04*k, .007*h], [.058*k, .019*h], [.069*k, .038*h], [.072*k, .06*h]], .0058, c, floor=.01, inside=inside), torus("lip", [0, .06*h, 0], .0692*k, .0032, lip)]


@piece("sauerkraut")
def sauerkraut():
    # stoneware bowl 14.5 cm heaped with pale shreds
    rnd = random.Random(11)
    cols = ["#fbeeb0", "#f4e298", "#fff5cc"]
    heap = [lathe("bed", [0, 0, 0], [[.035, .0095], [.055, .024], [.0645, .048], [.05, .059], [.027, .069], [.006, .074]], "#ead78a")]
    def top(r): return .084 - .03*(r/.06)**2
    for i in range(38):
        r = .047*math.sqrt((i+.5)/38); q = i*137.5
        x, z = polar(r, q); a = rnd.uniform(0, 360); L = rnd.uniform(.022, .03); bend = rnd.choice((-1, 1))
        pts = []
        for j, (f, g) in enumerate([(-1, 0), (-.4, .009), (.25, -.004), (1, .007)]):
            px, pz = x+L*f*cs(a)-g*bend*sn(a), z+L*f*sn(a)+g*bend*cs(a)
            d = math.hypot(px, pz)
            if d > .062: px, pz = px*.062/d, pz*.062/d
            pts.append((px, top(min(d, .062))+rnd.uniform(-.0045, .0045)-(.003 if j in (0, 3) else 0), pz))
        heap.append(bent(f"shred{i}", pts, .0023, cols[i % 3], f=.009, seg=2))
    return "Sauerkraut: a heap of pale shredded cabbage in a stoneware bowl", [glazed(stone_bowl()), layer("Vegetable", "vegetable", heap, rough=.35)], KITCHEN


# ---------------------------------------------------------------- soy
@piece("tempeh")
def tempeh():
    # plate 20 cm: block 10 x 4.5 x 5.5 cm and two cut slices, beans showing on every face
    M, B, B2, S_ = "#d8a252", "#f6dc9c", "#eecb80", "#ecce8c"
    rnd = random.Random(5)
    def beans(n, w, h, d, faces):
        out = []
        for f in faces:
            u, v = {"top": (w, d), "front": (w, h), "back": (w, h), "right": (d, h), "left": (d, h)}[f]
            nu, nv = max(2, round(u/.0135)), max(1, round(v/.0115))
            for i in range(nu):
                for j in range(nv):
                    a = -u/2+u*(i+.5+(.25 if j % 2 else -.25)*.8)/nu + rnd.uniform(-.001, .001); b = -v/2+v*(j+.5)/nv+rnd.uniform(-.001, .001)
                    su, sv, st = rnd.uniform(.0105, .0145), rnd.uniform(.0085, .0105), .002
                    col = B if (i+j) % 3 else B2; turn = rnd.uniform(-65, 65)
                    if f == "top": out.append(E(f"{n}t{i}_{j}", (a, h/2-.0005, b), (su, st, sv), col, rotate=[0, turn, 0]))
                    elif f in ("front", "back"): out.append(E(f"{n}{f[0]}{i}_{j}", (a, b, (d/2-.0005)*(1 if f == "front" else -1)), (su, sv, st), col, rotate=[0, 0, turn]))
                    else: out.append(E(f"{n}{f[0]}{i}_{j}", ((w/2-.0005)*(1 if f == "right" else -1), b, a), (st, sv, su), col, rotate=[turn, 0, 0]))
        return out
    def cake(n, w, h, d, faces, x, y, z, a, roll=0, tilt=0, c=M):
        return at_(n, [box("core", [0, 0, 0], [w, h, d], c, round=.12), *beans(n, w, h, d, faces)], x, y, z, a, roll=roll, tilt=tilt)
    block = cake("block", .096, .044, .052, ("top", "front", "right", "left", "back"), -.024, .029, -.026, 30)
    s1 = cake("slice1", .088, .032, .013, ("front", "top", "right", "left"), .0, .0225, .016, 30, tilt=-22, c=S_)
    s2 = cake("slice2", .086, .013, .032, ("top", "front", "right", "left"), .018, .0135, .043, 30, c=M)
    return "Block of tempeh with two slices cut off, the soybeans showing, on a plate", [glazed(plate(.102)), layer("Vegetable", "vegetable", [block, s1, s2], rough=.7)], KITCHEN


@piece("edamame")
def edamame():
    # stoneware bowl 16 cm heaped with pods 7 cm long; two split open to show the beans
    cols = ["#7fae2c", "#8fbc36", "#6f9e24", "#9ac442"]; Bn = "#c0da6a"
    def pod(n, x, y, z, a, tilt, roll, c, open_=False):
        k = [E("a", (-.0185, 0, .002), (.025, .0135, .0165), c), E("m", (0, 0, -.0015), (.026, .0145, .0175), c, blend=.008), E("b", (.0185, 0, .002), (.025, .0135, .0165), c, blend=.008),
             rod("tip", [.028, 0, .003], [.037, .001, .006], .0024, c, round_=1, blend=.004), rod("stem", [-.029, 0, .003], [-.037, .001, .005], .0021, "#97a63c", round_=1, blend=.003)]
        if open_:
            k = [grp("case", [*k, bx("slit", -.028, .028, .001, .02, -.0055, .0055, "#b5d465", mode="sub", blend=.003)])]
            k += [E(f"bean{i}", (u, .0016, w), (.0125, .0095, .0105), Bn) for i, (u, w) in enumerate([(-.016, .001), (0, -.001), (.016, .001)])]
        return at_(n, k, x, y, z, a, tilt=tilt, roll=roll)
    heap = [lathe("bed", [0, 0, 0], [[.035, .0095], [.058, .025], [.0675, .046], [.04, .055], [.008, .058]], "#5f8a1e")]
    k = 0
    for x, y, z, a, t, r in [(-.04, .058, -.028, 40, 14, 4), (.004, .058, -.044, -8, 16, -4), (.042, .059, -.026, -50, 12, -6), (.048, .057, .016, 82, -4, -10), (.022, .058, .044, 20, -12, -3),
                             (-.026, .058, .042, -28, -12, 5), (-.05, .057, .01, 98, 0, 12), (-.012, .066, -.016, 12, 6, 6), (.02, .068, -.008, 112, 8, 8), (-.026, .068, .012, -55, -6, 10),
                             (.028, .07, .02, -18, -6, -12), (.0, .075, -.002, 48, 4, -8)]:
        heap.append(pod(f"pod{k}", x, y, z, a, t, r, cols[k % 4])); k += 1
    heap += [pod("open1", -.008, .072, .026, 14, -16, 0, cols[1], True), pod("open2", .006, .082, -.016, -32, -10, -8, cols[3], True)]
    return "Edamame pods heaped in a bowl, two split open with their beans", [glazed(stone_bowl("#d8d2c2", "#9c8766", R=.08, H=.062)), layer("Vegetable", "vegetable", heap, rough=.45)], KITCHEN


# ---------------------------------------------------------------- bowls
@piece("miso_soup")
def miso_soup():
    # lacquer bowl 12.4 cm, 7.6 high, black outside and red inside, on a foot ring
    K, R_, S_, T = "#2a2422", "#a32a1e", "#c78c35", "#ffeeb0"
    bowl = [shell("bowl", [[.03, .006], [.046, .017], [.056, .032], [.0605, .052], [.062, .076]], .0046, K, floor=.008, inside=R_), torus("lip", [0, .076, 0], .0598, .0026, R_),
            ring("foot", 0, .01, .033, .027, K)]
    y = .063
    broth = lathe("soup", [0, 0, 0], [[.028, .012], [.047, .027], [.0545, .045], [.057, y]], S_)
    tofu = [at_(f"tofu{i}", [box("c", [0, 0, 0], [.019, .015, .019], T, round=.18)], x, y+.0035, z, a, tilt=t) for i, (x, z, a, t) in enumerate([(-.012, -.029, 20, 5), (.024, -.017, -15, -6), (-.033, .006, 50, 4), (-.008, .03, 10, -4), (.027, .019, 35, 6)])]
    weed = []
    for i, (x, z, a) in enumerate([(.004, .002, 0), (.016, .037, 70), (-.026, -.012, 130), (.038, -.002, 40), (-.012, .008, 200)]):
        weed.append(at_(f"weed{i}", [E("a", (0, 0, 0), (.021, .0032, .011), "#2f5a1e"), E("b", (.006, .0006, .005), (.012, .0032, .012), "#3f7226", blend=.002), E("c", (-.008, .0004, -.004), (.011, .0032, .008), "#2f5a1e", blend=.002)], x, y+.0009, z, a))
    onion = [at_(f"onion{i}", [torus("r", [0, 0, 0], .0042, .0017, "#b8d86a" if i % 2 else "#7fae38")], x, y+.0018+(.002 if i < 3 else 0), z, 0, tilt=8+i*3) for i, (x, z) in enumerate([(.002, .004), (.011, -.004), (-.006, -.006), (.009, -.039), (-.035, -.027), (.043, .012), (-.026, .031), (.012, .019), (-.042, .024), (.005, .048)])]
    return "Miso soup in a black and red lacquer bowl: tofu cubes, seaweed and spring onion", [layer("Wood", "lumber", bowl, rough=.25, finish="varnished"), layer("Vegetable", "vegetable", [broth], rough=.15),
        layer("Cheese", "cheese", tofu, rough=.5), layer("Herb", "herb", weed + onion)], soupy(y, .11)


@piece("poke_bowl")
def poke_bowl():
    # bowl 18 cm: rice, tuna cubes front left, avocado back left, cucumber back right, soybeans front right
    rnd = random.Random(9)
    y = .058
    rice = [lathe("bed", [0, 0, 0], [[.042, .0105], [.068, .028], [.08, .05], [.06, .057], [.012, .06]], "#f4f0e2")]
    rice += [E(f"grain{i}", (x, .056, z), (.009, .0055, .005), "#fbf8ee", rotate=[0, i*47, 0]) for i, (x, z) in enumerate((r*cs(q), r*sn(q)) for r, q in
             [(.068, 80), (.071, 92), (.064, 87), (.07, 101), (.06, 74), (.058, 98), (.049, 84), (.066, 68), (.073, 74), (.053, 92), (.04, 80), (.072, 108), (.063, 109)])]
    def cube(n, x, yy, z, s, c, a, tilt=0, roll=0): return at_(n, [box("c", [0, 0, 0], s, c, round=.16)], x, yy, z, a, tilt=tilt, roll=roll)
    tuna = []
    for i, (x, yy, z) in enumerate([(-.056, .066, .006), (-.036, .068, .015), (-.014, .069, .012), (-.048, .066, .03), (-.025, .067, .037), (-.003, .066, .036), (-.033, .064, .054), (-.01, .064, .057), (-.031, .08, .026)]):
        tuna.append(cube(f"tuna{i}", x, yy, z, [.0205, .019, .0205], "#c8313f" if i % 3 else "#de4a52", rnd.uniform(-30, 40), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
    avo = []
    for i, (x, yy, z) in enumerate([(-.052, .066, -.022), (-.031, .068, -.03), (-.04, .065, -.047), (-.016, .066, -.053), (-.063, .064, -.006), (-.034, .082, -.033), (-.01, .067, -.03)]):
        avo.append(cube(f"avo{i}", x, yy, z, [.02, .018, .02], "#b9d65c" if i % 2 else "#d3e47c", rnd.uniform(-30, 30), rnd.uniform(-10, 10), rnd.uniform(-10, 10)))
    cuc = []
    for i, (x, yy, z, a, t) in enumerate([(.012, .065, -.055, 10, 38), (.03, .066, -.044, -14, 34), (.046, .067, -.029, -40, 34), (.018, .068, -.033, 0, 24), (.059, .067, -.008, -66, 30), (.033, .07, -.016, -30, 18)]):
        cuc.append(at_(f"cuc{i}", [cyl("skin", [0, 0, 0], .016, .0085, "#3f7d2a", round=.25), cyl("flesh", [0, .0006, 0], .0134, .0088, "#d5ecaa", round=.15), cyl("seed", [0, .0011, 0], .006, .0088, "#bcdc85", round=.3)], x, yy, z, a, tilt=t))
    peas = []
    for i, (x, z) in enumerate([(.016, .006), (.032, .002), (.049, .006), (.064, .012), (.01, .021), (.026, .019), (.042, .021), (.057, .027), (.016, .036), (.033, .034), (.048, .039), (.009, .051), (.025, .05), (.039, .052), (.016, .064), (.022, .013), (.038, .012), (.032, .045), (.052, .016)]):
        peas.append(E(f"pea{i}", (x, .0645+(.008 if i > 14 else 0), z), (.0145, .0128, .0135), "#5e9c28" if i % 3 else "#79b436", rotate=[0, i*53, 0]))
    herbs = [leaflet(f"herb{i}", x, yy, z, i*61, "#2f5c20" if i % 2 else "#477a2a", .0085) for i, (x, yy, z) in enumerate([(-.008, .0795, .008), (.002, .0705, -.008), (-.004, .072, .0), (-.018, .079, .016), (-.031, .0905, .028), (.006, .0715, .006), (-.006, .0705, -.016)])]
    seeds = [E(f"seed{i}", (x, yy, z), (.0045, .002, .0028), "#f2dfa4", rotate=[0, i*49, 0]) for i, (x, yy, z) in enumerate([(-.035, .0782, .017), (-.012, .0792, .01), (-.047, .0758, .031), (-.024, .0768, .04), (-.028, .0898, .024), (-.009, .0738, .055), (-.056, .0758, .004), (-.004, .0755, .037)])]
    return "Poke bowl: rice under tuna cubes, avocado, cucumber and soybeans in sectors", [glazed(stone_bowl("#dcd5c6", "#9c8462", R=.09, H=.068)), layer("Rice", "rice", rice), layer("Fish", "fish", tuna, rough=.3),
        layer("Fruit", "fruit", avo, rough=.45), layer("Vegetable", "vegetable", cuc + peas, rough=.4), layer("Herb", "herb", herbs), layer("Spice", "spice", seeds)], KITCHEN


@piece("pho")
def pho():
    # white deep bowl 19 cm, 8.6 high: clear broth, rice noodles, beef slices, mint, sprouts and a lime wedge
    W, Br, N = "#f5f3ec", "#cfa04a", "#fbf6e4"
    bowl = [shell("bowl", [[.042, .007], [.064, .019], [.082, .04], [.091, .062], [.0945, .086]], .0062, W, floor=.009), torus("lip", [0, .086, 0], .0914, .0034, W), ring("foot", 0, .012, .045, .038, W)]
    y = .074
    broth = lathe("soup", [0, 0, 0], [[.038, .014], [.062, .028], [.078, .048], [.0862, y]], Br)
    noodles = []
    rnd = random.Random(2)
    for i in range(24):
        r = .024+(i % 5)*.012+rnd.uniform(-.003, .003); q0 = i*83
        cx, cz = .012*cs(i*137), .012*sn(i*137)
        pts = []
        for j in range(5):
            q = q0+j*30; rr = r+(j % 2)*.006; x, z = cx+rr*cs(q), cz+rr*sn(q); d = math.hypot(x, z)
            if d > .078: x, z = x*.078/d, z*.078/d
            pts.append((x, y+.0005+(i % 3)*.0016+(.0018 if j % 2 else 0), z))
        noodles.append(bent(f"noodle{i}", pts, .0029, "#fffbea" if i % 3 else "#fdf3d4", f=.02, seg=2))
    beef = []
    for i, (x, yy, z, a, tilt) in enumerate([(-.022, .0825, .018, -34, 8), (.0, .0838, .024, -6, 6), (.022, .083, .018, 22, 9)]):
        sl = [E("a", (0, 0, 0), (.033, .0052, .05), "#8f5a48"), E("b", (.004, 0, .014), (.03, .0052, .024), "#8f5a48", blend=.006), E("c", (-.003, -.0002, -.015), (.026, .005, .024), "#8f5a48", blend=.006),
              E("pink", (.001, .0016, .002), (.019, .003, .03), "#b97868"), rod("fat", [-.004, .0032, -.016], [.005, .0032, .014], .0011, "#e3c9b6", round_=1)]
        beef.append(at_(f"beef{i}", [grp("cut", sl, size=.85)], x, yy, z, a, tilt=tilt))
    sprouts = []
    for i, p in enumerate([[(.004, .081, -.012), (.022, .086, .004), (.034, .083, .024)], [(-.016, .08, -.016), (.008, .087, -.004), (.016, .087, .018)], [(.02, .08, -.022), (.012, .086, .002), (-.008, .086, .012)], [(.038, .079, -.006), (.02, .085, -.006), (.002, .085, .012)]]):
        sprouts += [bent(f"sprout{i}", p, .0021, "#f4f0d4", f=.012, seg=2), E(f"bud{i}", p[-1], (.0065, .0048, .0048), "#e4d674")]
    def mint(n, x, yy, z, a, s, tilt):
        k = [E("blade", (.022*s, 0, 0), (.044*s, .0055, .027*s), "#3f8a2c"), E("tip", (.04*s, 0, 0), (.018*s, .004, .011*s), "#3f8a2c", blend=.006),
             *[E(f"tooth{j}", (u*s, 0, w*s), (.009*s, .004, .006*s), "#3f8a2c", rotate=[0, -35 if w > 0 else 35, 0], blend=.002) for j, (u, w) in enumerate([(.018, .0125), (.03, .0105), (.018, -.0125), (.03, -.0105)])],
             rod("vein", [0, .0026, 0], [.036*s, .0028, 0], .0011, "#8fc060", round_=1), rod("stalk", [-.01*s, 0, 0], [.004, 0, 0], .0018, "#5c9a3c", round_=1)]
        return at_(n, k, x, yy, z, a, roll=tilt)
    herbs = [mint("m1", .004, .09, -.012, 160, .78, 10), mint("m2", .004, .09, -.012, -20, .75, 8), mint("m3", .004, .091, -.012, 80, .62, 16), rod("sprig", [.004, .08, -.012], [.004, .091, -.012], .002, "#5c9a3c", round_=1)]
    herbs += [leaflet(f"onion{i}", x, y+.0055, z, i*71, "#5f9a30", .009) for i, (x, z) in enumerate([(-.048, -.03), (-.056, .004), (-.03, -.05), (.062, .02), (.02, .062)])]
    wedge_ = [grp("lime", [ball("skin", [0, 0, 0], [.046, .046, .046], "#6ea624"), bx("a", -.05, .05, -.05, 0, -.05, .05, "#e3eeb0", mode="sub"),
                           box("b", P(0, .0, -.03), [.1, .1, .06], "#e3eeb0", rotate=[0, 0, 0], mode="sub")])]
    pulp = [rod(f"pulp{i}", [0, .0006, .0004], P(.0185*cs(q), .0006, .0185*sn(q)), .0016, "#c4dc62", round_=1) for i, q in enumerate(range(20, 180, 35))]
    lime = at_("limewedge", wedge_ + pulp, .052, y+.008, -.028, -50, tilt=-10)
    return "Bowl of pho: rice noodles in clear broth with beef slices, sprouts, mint and lime", [glazed(bowl), layer("Vegetable", "vegetable", [broth, *sprouts], rough=.15), layer("Dough", "dough", noodles, rough=.35),
        layer("Beef", "beef", beef, rough=.5), layer("Herb", "herb", herbs), layer("Fruit", "fruit", [lime], rough=.35)], soupy(y, .17)


@piece("egg_tart")
def egg_tart():
    # plate 13 cm; tart 7.6 cm across, 3.6 high: ridged flaky case, glossy custard with brown spots
    P1, P2, P3, C, Br, Br2 = "#dd9c3e", "#edb65a", "#c47c28", "#ffd23c", "#a4480f", "#d9801a"
    y0 = .007
    case = [lathe("cup", [0, 0, 0], [[.0255, 0], [.028, .003], [.033, .018], [.0368, .031]], P1),
            lathe("hole", [0, 0, 0], [[.022, .007], [.029, .022], [.0325, .045]], P2, mode="sub")]
    case += [rod(f"groove{i}", P(.029*cs(q), -.002, .029*sn(q)), P(.0385*cs(q), .03, .0385*sn(q)), .0021, P3, round_=1, mode="sub", blend=.0022) for i, q in enumerate(range(0, 360, 18))]
    flakes = []
    for i in range(26):
        q = i*360/26
        x, z = polar(.0348, q)
        flakes.append(at_(f"flake{i}", [E("f", (0, 0, 0), (.0075, .0052+(i % 3)*.0008, .0115), P2 if i % 3 else "#f4c56a")], x, .0318+(i % 2)*.0008, z, -q, roll=14))
    flakes += [torus("layer1", [0, .028, 0], .0348, .0021, P1), torus("layer2", [0, .0245, 0], .0338, .0017, P2)]
    fill = lathe("custard", [0, 0, 0], [[.022, .0065], [.029, .022], [.0325, .0295], [.024, .0325], [.006, .0335]], C)
    def top(r): return .0335 if r < .006 else .0335-(r-.006)/.018*.001 if r < .024 else .0325-(r-.024)/.0085*.003
    spots = []
    for i, (x, z, a, b, c) in enumerate([(-.012, -.01, .013, .01, Br2), (-.0135, -.011, .007, .0055, Br), (.01, -.015, .009, .007, Br2), (.011, -.0155, .004, .0035, Br), (.016, .005, .011, .009, Br2), (.017, .0055, .0055, .005, Br),
                                         (-.004, .012, .007, .006, Br2), (-.019, .009, .006, .0045, Br2), (.003, .021, .005, .004, Br), (-.0005, -.022, .0045, .0035, Br)]):
        r = math.hypot(x, z)
        spots.append(E(f"spot{i}", (x, top(r)-.0004+(.00018 if c == Br else 0), z), (a*1.3, .0016, b*1.3), c, rotate=[0, i*40, 0]))
    g = lambda n, s: grp(n, s, at=[0, y0, 0])
    return "Egg tart: flaky ridged pastry case with glossy, scorched yellow custard, on a plate", [glazed(plate(.066)), layer("Bread", "bread", [g("case", [grp("shellc", case), *flakes])], rough=.65),
        layer("Cheese", "cheese", [g("filling", [fill, *spots])], rough=.15)], KITCHEN


run(__file__)
