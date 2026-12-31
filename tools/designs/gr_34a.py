"""Grow sheet 34, rows 1-2: dishes of Japan, India, Greece, the Levant, Germany, Hungary, Ukraine, Poland and Switzerland."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32b import tube
from gr_32d import at_, basil, leaflet
OUT.clear()

DISH = {"mount": "surface", "setting": ["kitchen"]}
def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)
def glazed(shapes, name="Ceramic"): return layer(name, "ceramic", shapes, finish="glazed")


def plate(R, c="#e6e0d0", rim="#a9825a"):
    """Stoneware plate, the food stands on y = .007."""
    return [lathe("plate", [0, 0, 0], [[R*.66, 0], [R*.76, .003], [R*.95, .01], [R, .017]], c),
            lathe("well", [0, 0, 0], [[R*.7, .007], [R*.88, .013], [R*.975, .024]], c, mode="sub"),
            torus("lip", [0, .0164, 0], R-.0016, .0026, rim)]


def face(n, normal, point, c, soft, B=.4):
    """Cut away all that lies beyond the plane through point with this outward normal."""
    l = math.sqrt(sum(q*q for q in normal)); nx, ny, nz = (q/l for q in normal)
    el = math.degrees(math.asin(ny)); az = math.degrees(math.atan2(nx, nz))
    b = box("half", P(point[0]-nx*B/2, point[1]-ny*B/2, point[2]-nz*B/2), P(B, B, B), c)
    # a box turned about its own middle: yaw by the group, pitch by the box
    b["rotate"] = [round(90-el, 3), 0, 0]
    b["at"] = [0, 0, 0]
    g = grp("yaw", [b], rotate=[0, round(az, 3), 0])
    g["at"] = P(point[0]-nx*B/2, point[1]-ny*B/2, point[2]-nz*B/2)
    return grp(n, [g], mode="intersect", blend=soft)


# ---------------------------------------------------------------- gyoza
def gyoza_(n, x, z, a, seed, y=.0065, roll=0):
    r = random.Random(seed); C, D, G = "#f0dca6", "#d9b877", "#c67f2e"
    L = .084; bend = .012
    def zz(u): return -bend*(2*u/L)**2
    body = [tube("skin", [[-L/2, .006, zz(L/2), .0045], [-L*.27, .0125, zz(L*.27), .0155], [0, .0145, .001, .0185], [L*.27, .0125, zz(L*.27), .0155], [L/2, .006, zz(L/2), .0045]], C)]
    for i in range(7):   # the pleated seam: seven folds, each leaning on the next
        u = -L*.39 + L*.13*i; t = 1-(2*u/L)**2
        body.append(E(f"fold{i}", [u, .0135+.0185*t+r.uniform(-.0008, .0008), zz(u)-.0015], [.0135, .016*(.5+.5*t), .0058], C,
                      rotate=[-12, 34+r.uniform(-6, 6), -u*600], blend=.0032))
    for i in range(4):
        u = -L*.25 + L*.166*i
        body.append(E(f"dent{i}", [u+.002, .025-abs(u)*.12, zz(u)+.0172], [.0062, .022, .012], D, rotate=[-35, 0, -20], mode="sub", blend=.003))
    body.append(bx("flat", -.07, .07, -.04, 0, -.05, .05, G, mode="sub"))
    fried = grp("fried", [E("sole", [0, .0075, .0008], [L*.83, .019, .0385], G), E("patch", [-.006, .012, .0125], [.036, .015, .014], "#d69a45", blend=.003), bx("flat", -.07, .07, -.04, 0, -.05, .05, G, mode="sub")])
    return at_(n, [grp("body", body), fried], x, y, z, a, roll=roll)


@piece("gyoza")
def gyoza():
    # plate 21 cm, four dumplings 8.5 cm long, 4 cm high
    g = [gyoza_("g1", -.040, -.043, 22, 1), gyoza_("g2", .047, -.030, -48, 2), gyoza_("g3", -.036, .016, -28, 3), gyoza_("g4", .026, .050, -22, 4)]
    return "Four pan-fried gyoza with pleated seams on a stoneware plate", [glazed(plate(.108)), layer("Dough", "dough", g, rough=.45)], DISH


# ---------------------------------------------------------------- tempura
def shrimp(n, pts, seed):
    """pts: [x, y, z, r] from the fat end to the tail."""
    r = random.Random(seed); C, D = "#fac55c", "#fedd86"
    k = [tube("core", pts, C)]
    for i in range(20):   # the lumpy batter
        s = i/19*(len(pts)-1.15); j = int(s); f = s-j
        p = [pts[j][q]*(1-f)+pts[j+1][q]*f for q in range(4)]
        a = i*2.4; R = p[3]*.82
        k.append(ball(f"lump{i}", P(p[0]+R*math.cos(a), p[1]+R*math.sin(a)*.9, p[2]+r.uniform(-.003, .003)), round(p[3]*r.uniform(.7, 1.0), 5), D if i % 3 else C, blend=.0025))
    x, y, z = pts[-1][:3]; dx, dy, dz = (pts[-1][q]-pts[-2][q] for q in range(3)); l = math.sqrt(dx*dx+dy*dy+dz*dz); dx, dy, dz = dx/l, dy/l, dz/l
    tail = [tube("stem", [[x-dx*.012, y-dy*.012, z-dz*.012, .0085], [x+dx*.008, y+dy*.008, z+dz*.008, .0045]], "#ee7b3c")]
    for i, s in enumerate((-1, 0, 1)):
        ex, ey, ez = x+dx*(.042-abs(s)*.006)+s*.022, y+dy*(.042-abs(s)*.006), z+dz*(.042-abs(s)*.006)
        tail.append(tube(f"fin{i}", [[x, y, z, .0042], [(x+ex)/2+s*.002, (y+ey)/2, (z+ez)/2, .0072], [ex, ey, ez, .002]], "#e8602c" if s else "#f28a45", blend=.003))
    return grp(n, k), grp(n+"_tail", tail)


@piece("tempura")
def tempura():
    # plate 23 cm with a folded paper, three shrimp 15 cm leaning on each other, a battered leaf, two cucumber slices
    W = "#f7f5ee"
    paper = [box("sheet", [0, .0083, 0], [.14, .0028, .135], W, rotate=[0, 24, 0]),
             box("corner", [.068, .016, -.052], [.05, .0026, .05], W, rotate=[18, 24, 26])]
    bodies, tails = [], []
    for n, pts, s in (("s1", [[-.058, .022, .050, .0165], [-.036, .025, .018, .0165], [-.008, .034, -.022, .014], [.010, .055, -.050, .0095]], 5),
                      ("s2", [[-.008, .022, .068, .0165], [-.004, .034, .030, .0165], [-.004, .050, -.006, .014], [-.018, .074, -.034, .0095]], 8),
                      ("s3", [[.048, .022, .052, .016], [.030, .025, .018, .016], [.014, .032, -.020, .0135], [.026, .060, -.042, .0095]], 11)):
        b, t = shrimp(n, pts, s); bodies.append(b); tails.append(t)
    r = random.Random(3)
    leaf = [E("blade", [0, 0, 0], [.044, .014, .085], "#4f7a2e")]
    batter = [E(f"crumb{i}", [r.uniform(-.015, .015), .006, -.032+i*.0064], [.009, .006, .009], "#d9c26a", blend=.002) for i in range(11)]
    veg = [at_("shiso", leaf+batter, .058, .018, .000, -28)]
    cuke = []
    for i, (x, z, y) in enumerate(((-.060, -.038, .0125), (-.052, -.050, .018))):
        cuke += [cyl(f"slice{i}", [x, y, z], .022, .006, "#5c8a32", round=.3), cyl(f"face{i}", [x, y+.0026, z], .0188, .0022, "#d3e29a", round=.2),
                 cyl(f"core{i}", [x, y+.0036, z], .0085, .0016, "#b9cf74", round=.2)]
    return "Three shrimp tempura with red tails on folded paper on a plate, a battered shiso leaf and cucumber slices", \
        [glazed(plate(.115)), layer("Paper", "paper", paper), layer("Dough", "dough", bodies, rough=.55), layer("Fish", "fish", tails, rough=.45), layer("Vegetable", "vegetable", veg+cuke, rough=.5)], DISH


# ---------------------------------------------------------------- onigiri
@piece("onigiri")
def onigiri():
    # rice triangle 9 cm wide, 8.5 high, 4.8 thick, on a plate 17 cm
    W, N = "#f7f5ee", "#1e2c22"
    def tri(n, grow, c):
        pts = [(-.047-grow, 0-grow), (.047+grow, 0-grow), (.047+grow, .017), (.014, .082+grow), (-.014, .082+grow), (-.047-grow, .017)]
        return grp(n, [poly("prism", pts, -.026-grow, .026+grow, c, soft=.012), E("round", [0, .03, 0], [.134+2*grow, .15+2*grow, .056+2*grow], c, mode="intersect", blend=.012)])
    rice = [tri("body", 0, W)]
    r = random.Random(4); k = 0
    spots = [(-.028, .046), (-.012, .066), (.006, .072), (.016, .056), (.030, .040), (.037, .018), (-.036, .024), (-.004, .052), (-.02, .056), (.026, .052), (-.034, .008), (.035, .006)]
    for side in (1, -1):
        for x, y in spots:
            rice.append(E(f"grain{k}", [x+r.uniform(-.002, .002), y, side*(.0262 if abs(x) < .02 and y < .06 else .0222)], [.009, .0056, .0046], W, rotate=[0, 0, r.uniform(-70, 70)], blend=.0012)); k += 1
    for i, (x, y, z) in enumerate([(-.008, .0825, .006), (.006, .083, -.008), (-.023, .067, .0), (.025, .065, .002), (-.038, .044, .004), (.04, .042, -.004), (-.047, .022, .006), (.047, .022, -.006)]):
        rice.append(E(f"edge{i}", [x, y, z], [.0075, .0055, .0075], W, rotate=[0, 0, r.uniform(-60, 60)], blend=.0012))
    nori = grp("wrap", [tri("skin", .0026, N), bx("band", -.0215, .0215, -.01, .043, -.05, .05, N, mode="intersect", blend=.001)])
    return "Onigiri: a rounded triangle of rice with a band of nori, on a small plate", [glazed(plate(.085)), layer("Rice", "rice", [grp("onigiri", [grp("rice", rice)], at=[0, .0102, -.004])], rough=.55),
        layer("Herb", "herb", [grp("nori", [nori], at=[0, .0102, -.004])], rough=.6)], DISH


# ---------------------------------------------------------------- bento box
@piece("bento_box")
def bento_box():
    # lacquer box 26 x 20 cm, 6 high, four compartments
    K, Rd = "#3a2b2b", "#a92e26"
    box_ = [bx("body", -.13, .13, 0, .056, -.10, .10, K, round=.05),
            bx("rim", -.127, .127, .05, .0575, -.097, .097, Rd, round=.2)]
    holes = ((-.122, .018, .004, .092), (-.122, .018, -.092, -.004), (.026, .122, -.092, -.004), (.026, .122, .004, .092))
    for i, (x0, x1, z0, z1) in enumerate(holes):
        box_.append(bx(f"room{i}", x0, x1, .008, .09, z0, z1, Rd, mode="sub", round=.04))
    box_.append(bx("notch_f", -.09, .09, -.01, .005, .088, .12, K, mode="sub", round=.3))
    r = random.Random(6); W = "#f5f3ea"
    rice = [bx("bed", -.120, .016, .006, .044, .006, .090, W, round=.3), E("heap", [-.052, .040, .048], [.11, .018, .068], W, blend=.008)]
    for i in range(28):
        x = -.112 + (i % 7)*.019 + r.uniform(-.004, .004); z = .016 + (i//7)*.021 + r.uniform(-.004, .004)
        y = .0445 + .0045*max(0, 1-((x+.052)/.055)**2-((z-.048)/.034)**2)
        rice.append(E(f"grain{i}", [x, y, z], [.01, .006, .0055], W, rotate=[0, r.uniform(0, 180), 0], blend=.0012))
    sesame = [E(f"seed{i}", [x, .0505, z], [.0055, .003, .0035], "#2f3a22", rotate=[0, i*50, 0]) for i, (x, z) in enumerate([(-.058, .046), (-.048, .052), (-.046, .040), (-.064, .054), (-.038, .048), (-.055, .058)])]
    # back left: croquettes, meatballs and a rolled omelette
    meat, egg, veg = [], [], []
    for i, (x, z, c, d) in enumerate([(-.101, -.026, "#8a5a2a", .040), (-.098, -.068, "#c8842c", .042), (-.058, -.030, "#d79a30", .044), (-.052, -.070, "#7d4a24", .040), (-.014, -.062, "#a8682a", .040)]):
        meat.append(E(f"ball{i}", [x, .008+d*.45, z], [d, d*.9, d], c))
        meat.append(E(f"knob{i}", [x+.006, .008+d*.75, z+.004], [d*.45, d*.3, d*.45], c, blend=.004))
    egg += [cyl("roll", [-.012, .028, -.025], .0185, .034, "#f2c43c", axis="x", round=.25), torus("swirl", [.0048, .028, -.025], .0095, .0022, "#d99a24", axis="x")]
    veg.append(E("leaf1", [-.08, .03, -.048], [.034, .03, .024], "#5d8c2e"))
    # back right: seasoned rice with greens and two slices of fish cake
    Y = "#e8d9a0"
    mix = [bx("bed", .030, .118, .006, .038, -.090, -.006, Y, round=.3)]
    for i in range(10):
        mix.append(E(f"g{i}", [.040 + (i % 5)*.017, .039, -.080 + (i//5)*.014 + r.uniform(-.003, .003)], [.011, .007, .007], "#f1e6bc", rotate=[0, r.uniform(0, 180), 0], blend=.0015))
    veg += [E("nappa", [.064, .040, -.040], [.060, .016, .030], "#4f8530"), E("nappa2", [.084, .042, -.050], [.034, .016, .028], "#6ba03a", blend=.004)]
    for i, x in enumerate((.058, .092)):
        egg += [cyl(f"cake{i}", [x, .043, -.020], .018, .008, "#d98a3c", rotate=[28, 0, 0], round=.3), cyl(f"cakein{i}", [x, .0462, -.0183], .0135, .005, "#f4d9a8", rotate=[28, 0, 0], round=.3)]
    # front right: broccoli and an orange slice
    for i, (x, z) in enumerate([(.045, .024), (.064, .016), (.043, .044)]):
        veg.append(E(f"floret{i}", [x, .026, z], [.028, .026, .028], "#5f9a30"))
        veg += [E(f"bud{i}_{j}", [x+dx, .037, z+dz], [.014, .012, .014], "#74ad3a", blend=.002) for j, (dx, dz) in enumerate([(-.007, -.003), (.006, -.005), (0, .007)])]
        veg.append(cyl(f"stalk{i}", [x, .013, z], .006, .016, "#9cba5a", round=.3))
    orange = [cyl("peel", [.090, .024, .062], .027, .02, "#ee8a1c", round=.3, rotate=[18, 0, 0]), cyl("flesh", [.090, .0272, .063], .0232, .019, "#f8ac38", round=.2, rotate=[18, 0, 0])]
    orange.append(grp("spokes", [box(f"seg{i}", [0, 0, 0], [.043, .004, .0018], "#fbd489", rotate=[0, i*60, 0]) for i in range(3)], at=[.090, .0365, .066], rotate=[18, 0, 0]))
    orange.append(cyl("seat", [.090, .012, .060], .012, .014, "#ee8a1c", round=.3))
    return "Bento box, black and red lacquer: rice with sesame, croquettes and egg roll, greens and fish cake, broccoli and orange", \
        [layer("Wood", "lumber", box_, rough=.3, finish="painted"), layer("Rice", "rice", rice+mix, rough=.6), layer("Spice", "spice", sesame), layer("Pork", "pork", meat, rough=.55),
         layer("Food_egg", "cheese", egg, rough=.45), layer("Vegetable", "vegetable", veg, rough=.6), layer("Fruit", "fruit", orange, rough=.35)], DISH


# ---------------------------------------------------------------- sushi roll
@piece("sushi_roll")
def sushi_roll():
    # eight maki 4.6 cm across on a long plate 27 x 15 cm
    PL, RM, W, N = "#e4dfd0", "#a9825a", "#f4f2e8", "#1d2b23"
    dish = [bx("plate", -.135, .135, 0, .016, -.076, .076, PL, round=.45), bx("well", -.125, .125, .008, .05, -.066, .066, PL, mode="sub", round=.45),
            bent("edge", [(-.13, .016, -.071), (.13, .016, -.071), (.13, .016, .071), (-.13, .016, .071), (-.13, .016, -.071)], .0028, RM, f=.014)]
    R, H, T = .024, .030, 48
    nori, rice, fish, veg = [], [], [], []
    r = random.Random(9); k = 0
    y0 = .0078 + H/2*cs(T) + R*sn(T)
    for row in (0, 1):
        for i in range(4):
            x = -.090 + i*.058 + (row-.5)*.022; z = -.030 + row*.063 - .002
            def put(n, shapes): return at_(n, [grp("tip", shapes, rotate=[T, 0, 0])], x, y0, z, r.uniform(-9, 9) - 8)
            a = r.uniform(0, 1e9)
            def turned(n, shapes):
                rr = random.Random(a); return at_(n, [grp("tip", shapes, rotate=[T, 0, 0])], x, y0, z, rr.uniform(-9, 9) - 8)
            nori.append(turned(f"n{k}", [cyl("sheet", [0, 0, 0], R, H, N, round=.08), cyl("in", [0, H/2, 0], R-.0028, .012, N, mode="sub")]))
            grains = [cyl("core", [0, .0005, 0], R-.0027, H-.001, W, round=.1)]
            for j in range(6):
                q = j*60 + r.uniform(-12, 12)
                grains.append(E(f"g{j}", [.0155*cs(q), H/2-.0005, .0155*sn(q)], [.0082, .0042, .0058], W, rotate=[0, -q+90, 0], blend=.001))
            rice.append(turned(f"r{k}", grains))
            fish.append(turned(f"f{k}", [E("salmon", [-.002, H/2+.0006, -.001], [.020, .0065, .017], "#f0743c"), E("salmon2", [.004, H/2+.001, .002], [.012, .006, .012], "#f58b52", blend=.002),
                                          E("stripe", [-.002, H/2+.0036, -.001], [.016, .002, .0024], "#fbc3a0", rotate=[0, 30, 0])]))
            veg.append(turned(f"v{k}", [bx("cuke", -.010, -.001, H/2-.006, H/2+.0028, .002, .011, "#a5c952", round=.4)]))
            k += 1
    return "Eight maki sushi rolls on a long plate: nori, rice, salmon and cucumber", \
        [glazed(dish), layer("Herb", "herb", nori, rough=.55), layer("Rice", "rice", rice, rough=.55), layer("Fish", "fish", fish, rough=.35), layer("Vegetable", "vegetable", veg)], DISH


# ---------------------------------------------------------------- teriyaki chicken
@piece("teriyaki_chicken")
def teriyaki_chicken():
    # plate 24 cm, sliced glazed thigh: two fans of pieces
    C, D, G = "#bd5f1e", "#4f1d0a", "#6e2a0e"
    r = random.Random(12); meat, seeds, herbs = [], [], []
    spots = [(-.072, -.010, 62, 0), (-.056, .026, 42, 0), (-.024, .050, 22, 0), (-.030, -.034, 66, 0), (.000, .006, 56, .004), (.028, .048, -28, 0),
             (.058, .026, -44, 0), (.072, -.012, -62, 0), (.034, -.040, -56, 0), (-.002, -.058, 82, 0), (.020, -.004, -38, .010)]
    for i, (x, z, a, up_) in enumerate(spots):
        L = r.uniform(.050, .062)
        k = [E("main", [0, .014, 0], [.028, .027, L], C), E("end", [.001, .013, L*.24], [.029, .023, .026], C, blend=.008),
             E("end2", [-.002, .015, -L*.26], [.027, .026, .024], C, blend=.008)]
        for j in range(3):
            v = -L*.27+j*L*.27
            k.append(E(f"stripe{j}", [0, .0232 - abs(j-1)*.0022, v], [.027, .0085, .007], D if j != 1 else "#6a2a0e", rotate=[0, 24+r.uniform(-8, 8), 0], blend=.001))
        meat.append(at_(f"p{i}", k, x, .0062+up_, z, a))
        for j in range(3):
            u, v = r.uniform(-.007, .007), r.uniform(-L*.32, L*.32)
            seeds.append(E(f"s{i}_{j}", [x+u*cs(a)+v*sn(a), .0062+up_+.0275 - abs(u)*.2, z-u*sn(a)+v*cs(a)], [.0055, .0032, .0034], "#f4e6bc", rotate=[0, r.uniform(0, 180), 0]))
    pool = [E("sauce", [x, .0072, z], [w, .0028, d], G, blend=.006) for x, z, w, d in [(-.038, .012, .036, .03), (.034, .012, .034, .03), (.0, -.03, .034, .026), (.012, .064, .024, .018), (-.07, .036, .016, .014)]]
    for i, (x, z) in enumerate([(-.04, .016), (.004, .012), (.04, .022), (-.012, -.038), (.03, -.03), (-.05, -.012)]):
        herbs.append(leaflet(f"h{i}", x, .0338 if i != 1 else .0372, z, i*67, "#4f8c2c", .009))
        herbs.append(rod(f"hs{i}", [x, .025, z], [x, .0338 if i != 1 else .0372, z], .0016, "#4f8c2c"))
    return "Teriyaki chicken: glossy charred pieces with sesame and chive on a plate", \
        [glazed(plate(.12)), layer("Poultry", "poultry", [grp("pieces", meat), grp("glaze", pool)], rough=.2), layer("Spice", "spice", seeds), layer("Herb", "herb", herbs)], DISH


# ---------------------------------------------------------------- stews
def chunks(n, spots, y, seed, cols, size=.026):
    r = random.Random(seed); out = []
    for i, (x, z) in enumerate(spots):
        s = size*r.uniform(.85, 1.15); c = cols[i % len(cols)]
        out.append(grp(f"{n}{i}", [bx("cube", -s/2, s/2, -s*.38, s*.38, -s*.45, s*.45, c, round=.5), E("lump", [s*.2, s*.15, s*.15], [s*.7, s*.55, s*.7], c, blend=s*.2)],
                       at=P(x, y+r.uniform(-.001, .003), z), rotate=[r.uniform(-14, 14), r.uniform(0, 90), r.uniform(-14, 14)]))
    return out


def sprig(n, x, y, z, a, c="#4c9030", s=1.0):
    k = [E(f"l{i}", [.0085*s*cs(q), .0008*i, .0085*s*sn(q)], [.014*s, .0042, .009*s], c, rotate=[0, -q, 0]) for i, q in enumerate((0, 120, 235))]
    return at_(n, k + [E("mid", [0, 0, 0], [.006*s, .005, .006*s], c, blend=.002)], x, y, z, a)


@piece("tikka_masala")
def tikka_masala():
    # copper karahi 19 cm across, 7 cm high, steel rim, two brass loop handles
    CU, ST, BR = "#c4774a", "#c9ccd0", "#c99c4c"
    prof = [[.052, 0], [.072, .008], [.087, .028], [.092, .050], [.093, .068]]
    pan = [shell("pan", prof, .0055, CU, floor=.008, inside=ST)]
    rim = [torus("lip", [0, .068, 0], .0906, .0038, ST)]
    ears = []
    for s in (1, -1):
        ears.append(tube(f"ear{s}", [[s*.090, .058, -.036, .005], [s*.116, .075, -.028, .005], [s*.122, .078, 0, .0052], [s*.116, .075, .028, .005], [s*.090, .058, .036, .005]], BR))
        ears += [ball(f"riv{s}{t}", [s*.0915, .057, t*.036], .012, BR) for t in (1, -1)]
    sauce = [lathe("sauce", [0, 0, 0], [[.050, .007], [.076, .02], [.0852, .042], [.0868, .053]], "#d9671c")]
    meat = chunks("c", [(-.050, -.008), (-.026, .036), (.002, -.002), (.032, .030), (.052, -.010), (-.014, -.042), (.028, -.044), (.010, .056), (-.056, .030)], .056, 21, ["#c2551a", "#cf6a1f", "#b84e16"])
    cream = [tube(f"cream{i}", p, "#f6cf9a", blend=.002) for i, p in enumerate([
        [[-.058, .0538, -.030, .0022], [-.030, .0546, -.016, .003], [-.038, .0546, .014, .003], [-.014, .0538, .018, .0018]],
        [[.018, .0538, .058, .0018], [.040, .0546, .046, .003], [.052, .0546, .018, .003], [.070, .0538, .014, .0018]]])]
    herbs = [sprig("h0", .002, .0705, -.004, 10, s=1.25), sprig("h1", .016, .0665, .006, 70), sprig("h2", -.007, .068, .012, 190, s=.9)]
    return "Chicken tikka masala in a copper karahi: chunks in thick orange sauce with cream and coriander", \
        [layer("Copper", "copper", pan, rough=.45), layer("Steel", "stainless_steel", rim), layer("Brass", "brass", ears, rough=.4),
         layer("Food_sauce", "vegetable", sauce+cream, rough=.3), layer("Poultry", "poultry", meat, rough=.35), layer("Herb", "herb", herbs)], DISH


@piece("goulash")
def goulash():
    # stoneware pot 19 cm across, 8 cm high, two side handles, brown lip
    C, RM = "#cfc3a6", "#97663a"
    pot = [shell("pot", [[.060, 0], [.066, .006], [.086, .022], [.095, .048], [.092, .072], [.096, .080]], .007, C, floor=.01, inside="#b99a70"), torus("lip", [0, .0795, 0], .0925, .0045, RM),
           torus("foot", [0, .004, 0], .062, .004, RM)]
    for s in (1, -1):
        pot.append(tube(f"ear{s}", [[s*.090, .062, -.030, .006], [s*.112, .062, -.022, .0065], [s*.118, .062, 0, .0068], [s*.112, .062, .022, .0065], [s*.090, .062, .030, .006]], C, blend=.004))
    sauce = [lathe("sauce", [0, 0, 0], [[.058, .008], [.082, .026], [.0875, .048], [.0868, .064]], "#a8400f")]
    meat = chunks("m", [(-.040, -.012), (.006, -.028), (.038, .012), (-.012, .040), (-.002, .004), (.054, -.022)], .067, 31, ["#6b3017", "#7a3a1c", "#5c2a14"], .032)
    veg = chunks("p", [(-.056, .026), (-.030, -.050), (.022, -.056), (.028, .048), (.060, .024), (-.034, .014), (.024, -.010)], .065, 32, ["#e8861c", "#eca434", "#d9601a"], .025)
    herbs = [sprig("h0", -.006, .083, .008, 0), sprig("h1", .016, .071, .022, 80, s=.8), sprig("h2", -.030, .071, -.028, 200, s=.8), sprig("h3", .040, .070, -.006, 140, s=.75)]
    return "Goulash in a two-handled stoneware pot: beef cubes, carrot and potato in thick paprika sauce", \
        [glazed(pot), layer("Food_sauce", "vegetable", sauce, rough=.35), layer("Beef", "beef", meat, rough=.45), layer("Vegetable", "vegetable", veg, rough=.45), layer("Herb", "herb", herbs)], DISH


@piece("borscht")
def borscht():
    # white bowl 17 cm across, 7.5 cm high; deep red soup with beet pieces, sour cream and dill
    C = "#e9e4d8"
    bowl = [shell("bowl", [[.045, 0], [.050, .008], [.072, .024], [.083, .048], [.085, .074]], .0065, C, floor=.011), torus("lip", [0, .074, 0], .0817, .0035, C)]
    body = [lathe("soup", [0, 0, 0], [[.042, .0095], [.064, .024], [.0765, .047], [.0785, .062]], "#9c0f30")]
    r = random.Random(41); beet = []
    for i, (x, z, a) in enumerate([(-.052, -.010, 20), (-.040, .026, 70), (-.016, -.048, 110), (.016, -.050, 30), (.046, -.022, 140), (.052, .018, 60), (.028, .044, 100), (-.006, .054, 10), (-.030, -.026, 150), (.034, -.002, 80), (-.020, .040, 130)]):
        beet.append(box(f"b{i}", P(x, .0625+r.uniform(0, .002), z), [.024, .011, .013+r.uniform(0, .004)], ["#c11d40", "#b01336", "#cf2c48"][i % 3], rotate=[r.uniform(-18, 18), a, r.uniform(-18, 18)], round=.3))
    W = "#f7f4ea"
    dollop = [E("base", [0, .065, 0], [.048, .016, .044], W), torus("turn1", [.001, .0715, 0], .0115, .0065, W, blend=.005), torus("turn2", [0, .0775, 0], .0055, .005, W, blend=.004),
              tube("peak", [[0, .078, 0, .0055], [.002, .086, .001, .003], [.008, .089, .002, .0012]], W, blend=.003)]
    dill = []
    for i, (x, z, a) in enumerate([(-.030, .006, 20), (.026, .016, 140), (.008, -.028, 260)]):
        dill.append(at_(f"d{i}", [rod(f"n{j}", [0, 0, 0], [.013*cs(q), .0045 if j % 2 else .002, .013*sn(q)], .0017, "#3f7f2a", round_=1) for j, q in enumerate((0, 55, 120, 185, 250, 310))] + [ball("mid", [0, 0, 0], .006, "#4c9030")], x, .0642, z, a))
    return "Borscht: deep red beetroot soup with beet pieces, a swirl of sour cream and dill in a white bowl", \
        [glazed(bowl), layer("Food_soup", "vegetable", body, rough=.2), layer("Vegetable", "vegetable", beet, rough=.3), layer("Cheese", "cheese", dollop, rough=.5), layer("Herb", "herb", dill)], DISH


# ---------------------------------------------------------------- samosa
def samosa_(n, x, z, a, seed, y=.0068):
    C, D = "#eeac48", "#d9882a"
    V = [(.0, 0, .050), (.047, 0, -.028), (-.047, 0, -.028), (-.002, .072, -.004)]
    body = [bx("stock", -.055, .055, 0, .085, -.045, .06, C)]
    mid = [sum(v[i] for v in V)/4 for i in range(3)]
    for k, skip in enumerate((0, 1, 2)):
        p, q, s = [V[i] for i in range(4) if i != skip]
        u = [q[i]-p[i] for i in range(3)]; w = [s[i]-p[i] for i in range(3)]
        no = [u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]]
        if sum(no[i]*(p[i]-mid[i]) for i in range(3)) < 0: no = [-q_ for q_ in no]
        body.append(face(f"side{k}", no, p, C, .012))
    r = random.Random(seed)
    pts = [V[3], V[0]]
    seam = [tube("seam", [[0, .070, -.003, .0028], [0, .036, .0235, .0042], [0, .004, .047, .0036]], D, blend=.002)]
    for i in range(8):
        t = .08 + i*.115
        seam.append(E(f"crimp{i}", [.0, .070*(1-t)+.004*t, -.003*(1-t)+.047*t], [.012, .0048, .0058], D if i % 2 else C, rotate=[55, 0, 32], blend=.0015))
    # blisters on the two front faces
    for i in range(10):
        s = 1 if i % 2 else -1
        t = r.uniform(.12, .6); w = r.uniform(.15, .7)
        A, B = V[0], (V[1] if s > 0 else V[2])
        base = [A[j]*(1-w)+B[j]*w for j in range(3)]
        p = [base[j]*(1-t)+V[3][j]*t for j in range(3)]
        seam.append(ball(f"blister{i}", P(p[0]-s*.0012, p[1], p[2]-.0012), round(r.uniform(.005, .0085), 4), C if i % 3 else "#f6c463", blend=.002))
    return at_(n, [grp("pastry", body), grp("edge", seam)], x, y, z, a)


@piece("samosa")
def samosa():
    # plate 23 cm, three samosas 9.5 cm wide, 7 cm high
    s = [samosa_("s1", -.043, -.030, 14, 1), samosa_("s2", .047, -.034, -22, 2), samosa_("s3", .000, .032, -6, 3)]
    return "Three golden samosas with crimped seams on a plate", [glazed(plate(.115)), layer("Dough", "dough", s, rough=.45)], DISH


# ---------------------------------------------------------------- wraps
def strip(n, p, s, c, rot, **k): return E(n, p, s, c, rotate=rot, **k)


@piece("gyro")
def gyro():
    # pita cone 20 cm long, 9 cm at the mouth, lower half in paper; built along y, then laid with the mouth to +z
    C, IN, W, BL = "#f2d399", "#f8e4b8", "#eeede8", "#5d7fae"
    pita_o = [[.014, -.095], [.028, -.085], [.034, -.04], [.042, .035], [.046, .075]]
    cut = [[.022, -.055], [.029, -.02], [.0365, .035], [.0405, .09]]
    mouth = lambda: face("slant", [0, .72, .7], [0, .046, 0], IN, .003)   # local +z lies underneath once it is laid: the upper side is cut back
    def lathe_(n, prof, c): return lathe(n, [0, 0, 0], prof, c)
    pita = [grp("pita", [lathe_("out", pita_o, C), grp("in", [lathe_("hole", cut, IN)], mode="sub"), face("slant", [0, .76, -.65], [0, .050, 0], C, .004)])]
    pita.append(grp("fold", [lathe_("skin", [[.0355, -.04], [.0438, .035], [.0478, .068]], "#efd093"), lathe_("in", [[.033, -.05], [.041, .035], [.045, .08]], "#efd093") | {"mode": "sub"},
                             face("edge", [-.75, .66, 0], [0, .012, 0], "#efd093", .002)]))
    spots = []
    for i, (q, y) in enumerate([(165, .028), (140, .052), (120, .014), (185, .050), (60, .040)]):
        R = (.0342 + (y+.04)*.107) - .0022
        spots.append(E(f"spot{i}", [R*cs(q), y, R*sn(q)], [.0064, .013, .011] if abs(cs(q)) > .7 else [.011, .013, .0064], "#cf9a52"))
    paper = [grp("sleeve", [lathe_("out", [[.0155, -.0975], [.030, -.086], [.0362, -.04], [.0444, .035], [.047, .055]], W),
                            lathe_("in", [[.022, -.07], [.033, -.04], [.0405, .035], [.043, .08]], W) | {"mode": "sub"},
                            face("slant", [.62, .78, 0], [0, .006, 0], W, .001)])]
    for i, (q, y, d) in enumerate([(250, -.03, .006), (285, -.05, .004), (262, -.058, .007), (225, -.045, .004), (300, -.022, .0045), (205, -.02, .006), (272, -.015, .0035), (240, -.072, .005)]):
        R = .0362 + (y+.04)*.109
        paper.append(ball(f"dot{i}", P(R*cs(q), y, R*sn(q)), d, BL))
    r = random.Random(8); meat, veg, sauce = [], [], []
    meat.append(E("core", [0, .040, .004], [.066, .06, .06], "#6d3b22"))
    meat += [strip(f"top{i}", [x, y, -.026], [.026, .02, .01], ["#80442a", "#96543a"][i % 2], [r.uniform(-25, 25), r.uniform(-40, 40), r.uniform(-60, 60)]) for i, (x, y) in enumerate([(-.012, .030), (.010, .042), (-.006, .054), (.016, .058)])]
    for i in range(15):
        q = i*137.5; rr = .031*math.sqrt((i+.5)/15)
        meat.append(strip(f"m{i}", [rr*cs(q), .070+r.uniform(-.008, .018)-rr*.2, rr*sn(q)-.002], [.026, .009, .017], ["#80442a", "#6a3520", "#96543a"][i % 3], [r.uniform(-30, 30), r.uniform(0, 180), r.uniform(-30, 30)]))
    for i, (x, y, z, tx) in enumerate([(-.012, .087, -.014, 62), (.014, .085, -.022, 48), (.002, .088, .002, 75)]):
        veg.append(torus(f"onion{i}", [x, y, z], .016, .0036, "#a93a7c", rotate=[tx - 90, 0, i*30-30]))
        veg.append(ball(f"onionseat{i}", [x*.7, y-.012, z+.004], .019, "#f0d8e6"))
    for i, (x, y, z) in enumerate([(-.028, .074, .004), (.028, .076, -.008), (-.014, .072, .024), (.014, .080, -.030), (.026, .068, .018)]):
        veg.append(strip(f"leaf{i}", [x, y, z], [.026, .03, .008], ["#6da536", "#86b944"][i % 2], [r.uniform(-30, 30), r.uniform(0, 180), r.uniform(-40, 40)]))
    for i, (x, y, z) in enumerate([(-.020, .082, -.020), (.022, .086, .004)]):
        veg.append(box(f"tom{i}", [x, y, z], [.015, .012, .015], "#d33a26", rotate=[20, 40*i+15, 25], round=.4))
    sauce += [E("tz", [.006, .086, -.010], [.026, .012, .018], "#f5f3ea"), E("tz2", [.018, .078, -.022], [.016, .022, .012], "#f5f3ea", blend=.006)]
    def lay(n, shapes):
        inner = grp("lie", shapes, rotate=[83, 0, 0])
        return grp(n, [inner], at=[0, .0432, -.012], rotate=[0, -8, 0])
    return "Gyro: open pita cone in a white paper sleeve with shaved meat, red onion, tomato, lettuce and tzatziki", \
        [layer("Bread", "bread", [lay("p", pita+spots)], rough=.75), layer("Paper", "paper", [lay("w", paper)]), layer("Pork", "pork", [lay("m", meat)], rough=.45),
         layer("Vegetable", "vegetable", [lay("v", veg)], rough=.45), layer("Food_sauce", "cheese", [lay("s", sauce)], rough=.3)], DISH


@piece("shawarma")
def shawarma():
    # tight flatbread roll 22 cm long, 7.5 cm thick, one end folded shut, filling at the open end
    C, C2, SP, IN = "#f4dcaa", "#f9e6ba", "#bd8240", "#e6c890"
    def la(n, prof, c): return lathe(n, [0, 0, 0], prof, c)
    hole = lambda: la("hole", [[.020, -.04], [.0305, -.012], [.0325, .12]], IN) | {"mode": "sub"}
    bread = [grp("roll", [la("out", [[.022, -.11], [.033, -.103], [.0372, -.08], [.0368, .03], [.0375, .09]], C), hole(), face("slant", [0, .74, -.67], [0, .068, 0], C, .004)])]
    bread.append(grp("flap", [la("skin", [[.0372, -.082], [.039, -.05], [.0388, .03], [.0395, .096]], C2), la("in", [[.035, -.12], [.0362, .12]], C2) | {"mode": "sub"},
                              face("diag", [.55, -.30, -.78], [0, .025, -.02], C2, .001), face("top", [0, .74, -.67], [0, .077, -.004], C2, .003)]))
    spots = []
    for i, (q, y, d) in enumerate([(265, .055, .015), (230, .03, .009), (300, .012, .012), (255, -.02, .017), (215, -.05, .011), (290, -.062, .009), (330, .04, .010), (268, -.088, .010),
                                   (185, .0, .012), (355, -.02, .012), (245, .075, .007), (315, -.038, .006), (200, .055, .008)]):
        R = .0388 if y > -.082 else .0356
        spots.append(E(f"spot{i}", [(R-.0024)*cs(q), y, (R-.0024)*sn(q)], [.0062, d*1.2, d] if abs(cs(q)) > .7 else [d, d*1.2, .0062], SP if i % 2 else "#cc9650"))
    r = random.Random(18); meat, veg, onion = [], [], []
    meat.append(E("core", [0, .060, 0], [.058, .08, .058], "#8a431d"))
    meat += [strip(f"top{i}", [x, y, -.023], [.012, .034, .012], ["#a4501f", "#bb6427"][i % 2], [r.uniform(-12, 12), 0, r.uniform(-60, 60)]) for i, (x, y) in enumerate([(-.012, .052), (.010, .066), (-.006, .080), (.014, .082)])]
    for i in range(12):
        q = i*137.5; rr = .025*math.sqrt((i+.5)/12)
        meat.append(strip(f"m{i}", [rr*cs(q), .092+r.uniform(-.008, .014), rr*sn(q)], [.012, .034, .012], ["#a4501f", "#7f3617", "#bb6427"][i % 3], [r.uniform(-28, 28), r.uniform(0, 180), r.uniform(-28, 28)]))
    for i, (x, z, ln) in enumerate([(-.020, -.008, .045), (.008, -.022, .04), (.016, .012, .038)]):
        veg.append(box(f"cuke{i}", [x, .098, z], [.011, ln, .011], ["#b9d467", "#98bc48", "#c6da7c"][i], rotate=[(i-1)*14, i*30, x*500], round=.35))
    for i, (x, y, z) in enumerate([(-.024, .090, .012), (.024, .092, -.012), (-.008, .094, -.028), (-.028, .086, -.012)]):
        veg.append(strip(f"leaf{i}", [x, y, z], [.020, .040, .007], ["#6da536", "#86b944"][i % 2], [r.uniform(-22, 22), r.uniform(0, 180), x*600]))
    for i, (x, z) in enumerate([(-.004, -.012), (.022, .002)]):
        onion.append(box(f"onion{i}", [x, .104, z], [.006, .03, .014], "#f2ead8", rotate=[12, 50*i, 24-40*i], round=.4))
    def lay(n, shapes):
        return grp(n, [grp("lie", shapes, rotate=[90, 0, 0])], at=[0, .0392, -.008], rotate=[0, -10, 0])
    return "Shawarma: a tight roll of toasted flatbread with a wrapped flap, filled with spiced chicken strips, cucumber, onion and lettuce", \
        [layer("Bread", "bread", [lay("b", bread+spots)], rough=.75), layer("Poultry", "poultry", [lay("m", meat)], rough=.35), layer("Vegetable", "vegetable", [lay("v", veg+onion)], rough=.45)], DISH


# ---------------------------------------------------------------- schnitzel
@piece("schnitzel")
def schnitzel():
    # plate 26 cm, a flat cutlet 17 x 12 cm, lemon wedge, parsley
    C, D, L_ = "#d48a2c", "#bd701c", "#e7a640"
    T = .0062
    cut = []
    for i, (x, z, w, d) in enumerate([(-.008, .014, .13, .10), (-.048, .022, .072, .066), (.038, .012, .082, .07), (.014, .044, .085, .048), (-.030, -.012, .07, .058),
                                       (.022, -.012, .07, .05), (-.064, .006, .042, .036), (.070, .022, .038, .034), (-.020, .058, .048, .030)]):
        cut.append(E(f"lobe{i}", [x, .0128+i*.0001, z], [w, .0135, d], C, blend=.010))
    r = random.Random(51)
    for i in range(46):
        q = r.uniform(0, 360); rr = math.sqrt((i+.5)/46)
        x, z = -.004 + rr*.064*cs(q), .018 + rr*.042*sn(q)
        cut.append(E(f"crumb{i}", [x, .0213-rr*rr*.0024, z], [r.uniform(.009, .013), .0058, r.uniform(.008, .011)], ["#e39c33", "#f0b450", "#b8661a"][i % 3], rotate=[0, r.uniform(0, 180), 0], blend=.0022))
    for i, (x, z) in enumerate([(-.086, .010), (-.078, .036), (-.056, .052), (-.034, .070), (-.008, .072), (.022, .064), (.048, .050), (.074, .040), (.088, .018), (.076, -.006), (.050, -.024), (.022, -.044), (-.008, -.042), (-.038, -.038), (-.068, -.018)]):
        cut.append(E(f"edge{i}", [x*.95, .0118, z*.95+.0007], [r.uniform(.016, .024), .0095, r.uniform(.016, .022)], [C, D, C][i % 3], rotate=[0, r.uniform(0, 180), 0], blend=.0045))
    cut.append(bx("sole", -.14, .14, -.02, .0066, -.14, .14, D, mode="sub"))
    # lemon wedge: flesh face up, rind below
    def lemon():
        out = [grp("rind", [E("skin", [0, 0, 0], [.072, .052, .052], "#f2c92a"), bx("half", -.1, .1, 0, .1, -.1, .1, "#f2c92a", mode="sub", blend=.002)])]
        pulp = [grp("pith", [E("a", [0, .0006, 0], [.063, .043, .044], "#f8efbc"), bx("h", -.1, .1, .0016, .1, -.1, .1, "#f8efbc", mode="sub"), bx("l", -.1, .1, -.1, -.003, -.1, .1, "#f8efbc", mode="sub")]),
                grp("flesh", [E("a", [0, .0016, 0], [.055, .037, .037], "#f7d94e"), bx("h", -.1, .1, .0028, .1, -.1, .1, "#f7d94e", mode="sub"), bx("l", -.1, .1, -.1, -.002, -.1, .1, "#f7d94e", mode="sub")])]
        pulp += [box(f"rib{i}", [0, .0025, 0], [.0018, .0018, .034], "#fbf1b4", rotate=[0, q, 0]) for i, q in enumerate((-55, 0, 55))]
        return out+pulp
    lem = [grp("wedge", [grp("turn", lemon(), rotate=[48, 0, 0])], at=[.056, .027, -.052], rotate=[0, -28, 0])]
    lem.append(E("seat", [.056, .012, -.056], [.03, .014, .018], "#f2c92a"))
    pars = []
    for i, (x, z, a, s) in enumerate([(-.040, -.050, 0, 1.0), (-.010, -.058, 50, .9), (-.066, -.030, 110, .8), (-.028, -.064, 200, .75), (-.052, -.052, 280, .8)]):
        k = [E(f"l{j}", [.018*s*cs(q), .0015*j, .018*s*sn(q)], [.034*s, .0055, .018*s], ["#4f8f2e", "#62a337"][j % 2], rotate=[0, -q, 8]) for j, q in enumerate((0, 75, 150, 230, 300))]
        pars.append(at_(f"par{i}", k + [E("mid", [0, 0, 0], [.016, .01, .016], "#4f8f2e", blend=.003)], x, .0145+i*.0012, z, a))
    pars += [basil("b1", .000, .0228, .020, 20, .72, 4), basil("b2", .000, .0232, .020, 165, .6, 8), basil("b3", .000, .0235, .020, 285, .45, 6)]
    return "Schnitzel: a flat crumbed cutlet with a lemon wedge and parsley on a plate", \
        [glazed(plate(.13)), layer("Pork", "pork", [grp("cutlet", cut)], rough=.7), layer("Fruit", "fruit", lem, rough=.35), layer("Herb", "herb", pars)], DISH


# ---------------------------------------------------------------- bratwurst
@piece("bratwurst")
def bratwurst():
    # plate 24 cm, curved sausage 18 cm long, 3.8 thick, grill marks, a swirl of mustard
    C, DK = "#bd6e36", "#54270f"
    y = .0255
    pts = [[-.080, y, .026, .0172], [-.040, y, -.012, .019], [.010, y, -.035, .019], [.065, y, -.040, .0172]]
    skin = [tube("sausage", pts, C), ball("end_a", [-.083, y, .030], .022, "#96552e", blend=.006), ball("end_b", [.070, y, -.0405], .022, "#96552e", blend=.006)]
    marks = []
    spots = [(-.064, .0085, -46), (-.047, -.0065, -40), (-.028, -.020, -32), (-.008, -.029, -22), (.012, -.035, -13), (.033, -.039, -7), (.052, -.040, -3)]
    for i, (x, z, a) in enumerate(spots):
        marks.append(grp(f"mark{i}", [tube("skin", [[p[0], p[1], p[2], p[3]+.0005] for p in pts], DK),
                                      box("slab", [x, y+.02, z], [.0056, .03, .06], DK, rotate=[0, a+30, 0], mode="intersect", blend=.001),
                                      E("fade", [x, y+.019, z], [.034, .028, .034], DK, mode="intersect", blend=.001)]))
    Y = "#d8a81f"
    mx, mz = .032, .040
    must = [E("pool", [mx, .0095, mz], [.068, .010, .058], Y), torus("turn1", [mx, .0135, mz], .019, .0062, Y, blend=.004), torus("turn2", [mx+.002, .0185, mz], .0095, .0054, Y, blend=.004),
            E("dome", [mx+.002, .019, mz], [.016, .012, .016], Y, blend=.005), tube("peak", [[mx+.002, .022, mz, .005], [mx+.004, .029, mz, .0028], [mx+.011, .031, mz+.001, .0012]], Y, blend=.003)]
    return "Bratwurst with dark grill marks on a plate beside a swirl of mustard", \
        [glazed(plate(.12)), layer("Pork", "pork", skin+marks, rough=.3), layer("Food_mustard", "spice", must, rough=.3)], DISH


# ---------------------------------------------------------------- pierogi
def pierog(n, x, y, z, a, seed, tilt=0, roll=0):
    r = random.Random(seed); C, D, G = "#eed9a4", "#dfbf7c", "#c98328"
    k = [grp("belly", [E("fill", [0, .011, 0], [.062, .030, .058], C), bx("fold", -.1, .1, -.1, .1, -.1, -.008, C, mode="sub", blend=.008)]),
         E("flange", [0, .006, .010], [.078, .009, .058], C, blend=.006),
         E("fill2", [0, .013, .003], [.044, .024, .036], C, blend=.010)]
    for i in range(9):   # the pinched edge
        q = -80 + i*20
        k.append(E(f"pinch{i}", [.0375*sn(q), .0066+(.001 if i % 2 else 0), .010+.027*cs(q)], [.0115, .0095, .012], C, rotate=[0, q+28, 0], blend=.0016))
        if i < 8:
            q2 = q+10
            k.append(E(f"press{i}", [.0325*sn(q2), .0125, .010+.022*cs(q2)], [.0032, .008, .012], D, rotate=[0, q2, 0], mode="sub", blend=.002))
    k.append(bx("sole", -.08, .08, -.04, .0016, -.08, .08, D, mode="sub"))
    brown = [E(f"brown{j}", [r.uniform(-.014, .014), .0236, r.uniform(-.004, .01)], [r.uniform(.022, .03), .0066, r.uniform(.015, .022)], G if j else "#b96f1c", rotate=[0, r.uniform(0, 180), 0]) for j in range(2)]
    brown.append(E("brown_s", [r.uniform(-.008, .012), .022, .013], [.012, .006, .01], "#d69a42"))
    return at_(n, [grp("dumpling", k), grp("fried", brown)], x, y, z, a, tilt=tilt, roll=roll)


@piece("pierogi")
def pierogi():
    # plate 24 cm, six half-moon dumplings 8 cm wide, two resting on the others
    p = [pierog("a", -.043, .0058, -.010, 250, 1), pierog("b", .022, .0058, -.050, 165, 2), pierog("c", .052, .0058, .006, 100, 3),
         pierog("d", -.030, .0058, .044, -38, 4), pierog("e", .026, .009, .046, 18, 5, tilt=4), pierog("f", .000, .023, -.004, -20, 6, tilt=-3, roll=5)]
    return "Six pierogi with crimped edges and browned patches on a plate", [glazed(plate(.122)), layer("Dough", "dough", p, rough=.45)], DISH


# ---------------------------------------------------------------- fondue
def fork(n, a, b, cube=False):
    """Long fondue fork from the handle end a down to b in the cheese."""
    d = [b[i]-a[i] for i in range(3)]; l = math.sqrt(sum(q*q for q in d)); d = [q/l for q in d]
    at = lambda s: [a[i]+d[i]*s for i in range(3)]
    return [rod(f"{n}_shaft", at(.05), b, .0027, "#b9bec4", round_=1)], [rod(f"{n}_grip", a, at(.058), .0062, "#8a5630", round_=1), ball(f"{n}_knob", P(*a), .016, "#c0392b")]


@piece("fondue")
def fondue():
    # caquelon 19 cm across on an iron stand with a burner, on a round wooden board 34 cm; 20 cm high; forks and bread cubes
    CL, CR, IR, WD = "#c0662a", "#efe0ae", "#3c3a39", "#a8743f"
    board = [cyl("board", [0, .009, 0], .165, .018, WD, round=.3)]
    stand = [torus("ring", [0, .074, 0], .070, .0055, IR), torus("base", [0, .022, 0], .080, .0055, IR)]
    for i, q in enumerate((45, 135, 225, 315)):
        stand.append(tube(f"leg{i}", [[.082*cs(q), .019, .082*sn(q), .0062], [.064*cs(q), .046, .064*sn(q), .0055], [.072*cs(q), .075, .072*sn(q), .0055]], IR))
    stand += [rod("bar_a", [-.078, .022, 0], [.078, .022, 0], .0045, IR), rod("bar_b", [0, .022, -.078], [0, .022, .078], .0045, IR),
              shell("burner", [[.024, 0], [.028, .006], [.028, .028], [.025, .031]], .004, IR, at=(0, .022, 0)),
              cyl("wick_tube", [0, .036, 0], .006, .022, IR, round=.2)]
    base = .0775
    pot = [shell("pot", [[.070, 0], [.082, .006], [.092, .022], [.095, .078], [.097, .082]], .007, CL, at=(0, base, 0), floor=.01, inside=CR), torus("lip", [0, base+.082, 0], .0935, .0045, CR),
           tube("handle", [[.090, base+.060, 0, .010], [.122, base+.068, 0, .0105], [.158, base+.074, 0, .014]], CL, blend=.006), ball("knob", [.160, base+.0745, 0], .030, CL, blend=.006)]
    top = base+.064
    cheese = [lathe("cheese", [0, base, 0], [[.068, .008], [.086, .022], [.0885, .064]], "#f4d670"), torus("swirl", [-.012, top, .010], .024, .0042, "#f8df88", blend=.004),
              torus("swirl2", [-.006, top, .006], .046, .0032, "#f8df88", blend=.004)]
    s1, g1 = fork("f1", [-.128, .236, .045], [-.020, top-.006, .002])
    s2, g2 = fork("f2", [.040, .232, -.135], [.014, top-.006, -.018])
    r = random.Random(61); bread, crust = [], []
    for i, (x, z, y, a) in enumerate([(.090, .100, .018, 10), (.124, .060, .018, 35), (.052, .128, .018, -25), (.096, .097, .046, 48), (.130, .016, .018, -12)]):
        bread.append(box(f"cube{i}", [x, y+.0138, z], [.029, .029, .029], "#f7e3b2", rotate=[0, a, 0], round=.45))
        crust.append(box(f"crust{i}", [x, y+.0274, z], [.030, .007, .030], "#c9873a", rotate=[0, a, 0], round=.4) if i % 2 else box(f"crust{i}", [x+.0137*sn(a), y+.0138, z+.0137*cs(a)], [.030, .030, .007], "#c9873a", rotate=[0, a, 0], round=.4))
    return "Cheese fondue: a clay caquelon on an iron stand over an unlit burner, two long forks, bread cubes on a wooden board", \
        [layer("Wood", "lumber", board, finish="varnished"), layer("Iron", "cast_iron", stand), glazed(pot), layer("Cheese", "cheese", cheese, rough=.3),
         layer("Steel", "stainless_steel", s1+s2), layer("Wood_grip", "lumber", g1+g2), layer("Bread", "bread", bread+crust, rough=.85)], \
        {"mount": "surface", "setting": ["kitchen"], "sockets": {"flame": {"for": "fire", "at": [0, .048, 0], "size": .025}}}


run(__file__)
