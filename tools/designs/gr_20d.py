"""Grow sheet 20, rows 7 and 8: pasta, pizza and Chinese and Thai dishes, life size."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

WHITE, BROWN_RIM = "#efece4", "#a8764a"
S_ = {"mount": "surface", "setting": ["kitchen"]}


def plate(R, c=WHITE, rim=None):
    """Plate of radius R: the well's floor lies at y = .010, the lip at .022."""
    g = grp("plate", [lathe("disc", [0, 0, 0], [[R*.62, 0], [R*.68, .005], [R*.93, .014], [R, .022]], c),
                      lathe("well", [0, 0, 0], [[R*.70, .010], [R*.80, .012], [R*.95, .020], [R*1.02, .034]], c, mode="sub")])
    return [g] + ([torus("rim", [0, .0214, 0], R*.978, .0026, rim)] if rim else [])
def bowl(c=WHITE, k=1.0):
    """Bowl 25 cm wide (times k), rim at .072."""
    return shell("bowl", [[.062*k, 0], [.068*k, .008], [.103*k, .028], [.122*k, .055], [.127*k, .072]], .007, c, floor=.012)
def heap(n, rx, h, y0, c, rz=None, at=(0, 0), **k):
    """Flat bottomed mound."""
    rz = rx if rz is None else rz
    return grp(n, [ball("body", [at[0], y0, at[1]], [2*rx, 2*h, 2*rz], c), bx("keep", at[0]-rx, at[0]+rx, y0, y0+h+.01, at[1]-rz, at[1]+rz, c, mode="intersect")], **k)
def dome(x, z, rx, h, y0): return y0 + h*math.sqrt(max(1-(x*x+z*z)/(rx*rx), 0))
def noodles(n, count, rx, h, y0, r, cols, seed, segs=4, step=.036, lift=0):
    """Loose loops of noodle lying over a mound."""
    g = random.Random(seed); out = []
    for i in range(count):
        a = i*2.39996; d = rx*.9*math.sqrt((i+.5)/count); x, z = d*math.cos(a), d*math.sin(a)
        head = a + math.pi/2 + g.uniform(-.8, .8); turn = g.choice((-1, 1))*g.uniform(.5, 1.25); pts = []
        for j in range(segs+1):
            q = math.hypot(x, z)
            if q > rx*.95: x, z = x*rx*.95/q, z*rx*.95/q
            pts.append([x, max(dome(x, z, rx, h, y0) + g.uniform(-.2, 1.1)*r + lift, y0+r*.6), z, r])
            head += turn; x += step*math.cos(head); z += step*math.sin(head)
        out.append(spl(f"n{i}", pts, cols[i % len(cols)]))
    return fine(n, out, 10)
def leaf(n, at, L, c, yaw, pitch=0, roll=0):
    """A leaf L long with a midrib, lying flat."""
    W, T = L*.56, max(L*.1, .0036)
    return grp(n, [ball("blade", [0, 0, 0], [L, T*2, W], c), ball("cut", [0, 0, 0], [L*1.02, T, W*1.02], c, mode="intersect"),
                   bx("rib", -L*.42, L*.42, T*.25, T, -.0009, .0009, c, mode="seam", blend=.001),
                   rod("stalk", [-L*.62, 0, 0], [-L*.4, 0, 0], T*.34, c)], at=P(*at), rotate=[roll, yaw, pitch])
def lumpy(n, at, d, c, seed, knobs=5, blend=.007, **k):
    """Irregular morsel: a core with knobs grown out of it."""
    g = random.Random(seed); kids = [ball("core", [0, 0, 0], [d, d*.82, d*.9], c)]
    for i in range(knobs):
        a, b = i*2.4 + g.uniform(-.5, .5), g.uniform(-.3, .9)
        kids.append(ball(f"k{i}", P(d*.3*math.cos(a)*math.cos(b), d*.28*math.sin(b), d*.3*math.sin(a)*math.cos(b)), d*g.uniform(.45, .6), c, blend=blend))
    return grp(n, kids, at=P(*at), rotate=[0, g.uniform(0, 360), 0], **k)


@piece("mac_and_cheese")
def mac():
    # baking dish 24 cm wide over its ears, 9 cm to the top of the pasta
    D, B, C1, C2, C3 = "#ece4d0", "#b47a4c", "#f3bd3e", "#f8cf58", "#cf8424"
    dish = shell("dish", [[.082, 0], [.094, .008], [.103, .03], [.108, .062]], .008, D, floor=.012)
    lip = torus("lip", [0, .061, 0], .105, .0052, D)
    ears = grp("ears", [bx("ear", .104, .138, .048, .061, -.03, .03, D, round=.7), cyl("bore", [.101, .05, 0], .012, .1, D, mode="sub")], mirror="x")
    band = torus("band", [0, .008, 0], .092, .0045, B)
    base = [lathe("fill", [0, 0, 0], [[.075, .011], [.092, .032], [.098, .05]], C1), heap("top", .097, .024, .049, C1)]
    g = random.Random(3); el = []
    for i in range(46):
        a = i*2.39996; d = .091*math.sqrt((i+.5)/46); x, z = d*math.cos(a), d*math.sin(a); y = dome(x, z, .097, .024, .049) + .003
        h = g.uniform(0, 6.3); u, v = math.cos(h), math.sin(h); s = .0105
        el.append(spl(f"e{i}", [[x-u*s, y-.002, z-v*s, .0056], [x-v*s*.8, y+.004, z+u*s*.8, .0056], [x+u*s, y-.001, z+v*s, .0056]], (C2, C1, C2)[i % 3]))
    crust = [heap(f"crust{i}", r*.72, .0095, dome(x, z, .097, .024, .049)+.006, C3, rz=r*.5, at=(x, z)) for i, (x, z, r) in enumerate([(-.008, -.01, .034), (.042, .022, .019), (-.042, .03, .016), (.02, -.05, .017)])]
    return "Macaroni and cheese in a two-handled baking dish: elbows in cheese sauce with browned patches", [
        layer("Ceramic", "ceramic", [dish, lip, ears, band], finish="glazed"), layer("Dough", "dough", [fine("elbows", el, 10)]), layer("Cheese", "cheese", base + crust, rough=.5)], S_


@piece("spaghetti_and_meatballs")
def spaghetti():
    # plate 27 cm
    N1, N2, RED, M, G = "#edc064", "#e2ae4e", "#c23a22", "#a8602e", "#4f7d2c"
    core = heap("core", .09, .024, .010, "#e0ad4c")
    strands = noodles("strands", 36, .100, .03, .011, .0031, (N1, N2), 5, segs=5, step=.037)
    sauce = grp("sauce", [heap("s0", .058, .017, .032, RED)] + [ball(f"s{i}", [x, .037, z], [d, .016, d*.8], RED, blend=.012) for i, (x, z, d) in enumerate([(.045, .022, .04), (-.05, .012, .036), (.006, .05, .038), (-.02, -.05, .04), (.038, -.034, .03)])])
    balls = [lumpy(f"meat{i}", [x, y, z], .047, M, 11+i, knobs=9, blend=.006) for i, (x, y, z) in enumerate([(-.005, .066, -.04), (-.044, .06, .006), (.045, .062, -.006), (.004, .064, .038)])]
    herbs = [leaf(f"h{i}", [x, y, z], .018, G, a) for i, (x, y, z, a) in enumerate([(-.005, .087, -.04, 20), (.004, .085, .038, 130), (-.022, .056, .034, 70), (.046, .083, -.006, -40), (.02, .052, .008, 210)])]
    return "Spaghetti and four meatballs in tomato sauce on a plate", [layer("Porcelain", "porcelain", plate(.135)), layer("Dough", "dough", [core, strands], rough=.55),
        layer("Vegetable", "vegetable", [sauce], rough=.4), layer("Beef", "beef", balls, rough=.6), layer("Herb", "herb", herbs)], S_


@piece("pasta")
def penne():
    # plate 27 cm, penne 5 cm long
    C1, C2, R1, R2, G = "#f49a3c", "#f9b052", "#c4301c", "#d84a2a", "#3f7a2a"
    def tube(n, at, yaw, pitch, c):
        r, L = .0088, .052
        cut = lambda s: box(f"slant{s}", [s*(L/2+.01), 0, 0], [.02, .05, .04], c, rotate=[0, s*27, 0], mode="sub")
        return grp(n, [rod("o", [-L/2-.006, 0, 0], [L/2+.006, 0, 0], r, c), rod("i", [-L, 0, 0], [L, 0, 0], r*.48, c, mode="sub"), cut(1), cut(-1)], at=P(*at), rotate=[0, round(yaw, 1), round(pitch, 1)])
    g = random.Random(8); tubes = []; k = 0
    for count, rr, y, spread in ((17, .09, .018, 40), (13, .064, .030, 50), (8, .04, .042, 60), (3, .016, .054, 70)):
        for i in range(count):
            a = i*2*math.pi/count + y*40; d = rr*(g.uniform(.55, 1) if count > 5 else 1)
            tubes.append(tube(f"p{k}", [d*math.cos(a), y, d*math.sin(a)], -math.degrees(a) + g.uniform(-spread, spread), g.uniform(-12, 12), (C1, C2)[k % 2])); k += 1
    sauce = [heap("bed", .075, .026, .010, R2)]
    chunks = [box(f"t{i}", [x, y, z], [.022, .015, .018], (R1, R2)[i % 2], rotate=[g.uniform(-20, 20), g.uniform(0, 180), g.uniform(-20, 20)], round=.6) for i, (x, y, z) in enumerate([(.0, .058, .018), (.03, .05, -.02), (-.035, .048, .025), (.015, .042, .055), (-.05, .038, -.02), (.055, .036, .02), (-.008, .065, -.012), (.002, .052, .038)])]
    basil = [leaf("b0", [-.024, .071, -.006], .046, G, 190, 6), leaf("b1", [.022, .072, -.014], .046, G, 20, 8), leaf("b2", [.006, .071, .02], .038, G, -80, 5), rod("stem", [0, .05, -.004], [0, .071, -.002], .003, G)]
    return "Penne in tomato sauce with chunks of tomato and three basil leaves, on a plate", [layer("Porcelain", "porcelain", plate(.135)), layer("Dough", "dough", tubes, rough=.5),
        layer("Vegetable", "vegetable", sauce + chunks, rough=.4), layer("Leaf", "leaf", basil)], S_


@piece("fettuccine_alfredo")
def alfredo():
    # bowl 25 cm
    N1, N2, CR, CH, CB, G = "#f1dc98", "#e9cf83", "#f6edcf", "#efd9ae", "#c4863f", "#4f7d2c"
    fill = [lathe("fill", [0, 0, 0], [[.06, .011], [.098, .03], [.111, .052]], N2), heap("core", .104, .022, .051, N2)]
    strands = noodles("strands", 40, .104, .027, .054, .0046, (N1, N1, N2), 14, segs=5, step=.031)
    sauce = grp("sauce", [heap("s0", .052, .014, .076, CR)] + [ball(f"s{i}", [x, .077, z], [d, .015, d*.75], CR, blend=.01) for i, (x, z, d) in enumerate([(.042, .02, .036), (-.045, .016, .032), (.0, .046, .034)])])
    strips = []
    for i, (x, z, yaw) in enumerate([(-.042, -.004, -62), (-.016, .004, -76), (.012, .006, -96), (.038, .0, -112), (.004, -.036, -20)]):
        y = .095 + (.004 if i % 2 else 0) + (.004 if i == 4 else 0)
        at, rot = P(x, y, z+.004), [0, yaw, 7]
        strips.append(grp(f"strip{i}", [box("meat", [0, 0, 0], [.072, .011, .028], CH, round=.7), ball("belly", [.012, 0, 0], [.046, .012, .036], CH, blend=.008)], at=at, rotate=rot))
        strips.append(grp(f"crust{i}", [rod("edge", [-.03, .0015, -.0135], [.032, .0015, -.0135], .0042, CB, round_=1), rod("mark0", [-.012, .0052, -.009], [-.004, .0052, .011], .0022, CB, round_=1),
                                        rod("mark1", [.012, .0052, -.011], [.02, .0052, .009], .0022, CB, round_=1)], at=at, rotate=rot))
    herbs = [leaf(f"h{i}", [x, y, z], .014, G, a) for i, (x, y, z, a) in enumerate([(-.028, .108, .012, 20), (.0, .112, -.008, 100), (.028, .109, .018, -30), (.012, .109, -.028, 200), (-.008, .108, .03, 60), (.05, .092, -.025, 130), (-.055, .09, .03, -100)])]
    return "Fettuccine alfredo: ribbons in cream sauce with sliced chicken and parsley, in a bowl", [layer("Porcelain", "porcelain", [bowl()]), layer("Dough", "dough", fill + [strands], rough=.45),
        layer("Cheese", "cheese", [sauce], rough=.35), layer("Poultry", "poultry", strips, rough=.55), layer("Herb", "herb", herbs)], S_


@piece("gnocchi")
def gnocchi():
    # plate 26 cm, gnocchi 3.6 cm long
    C1, C2, B, G = "#efd27e", "#f4dc92", "#c98d3c", "#4a7332"
    def one(n, at, yaw, c, tip=0):
        kids = [ball("body", [0, 0, 0], [.038, .027, .030], c)]
        kids += [rod(f"groove{i}", [x-.004, .0142-abs(x)*.12, -.016], [x+.004, .0142-abs(x)*.12, .016], .0022, c, mode="sub", blend=.0022) for i, x in enumerate((-.009, 0, .009))]
        return grp(n, kids, at=P(*at), rotate=[tip, round(yaw, 1), 0])
    g = random.Random(4); items = []
    spots = [(-.072, .0), (-.048, .042), (-.01, .066), (.032, .058), (.066, .03), (.074, -.012), (.052, -.046), (.012, -.064), (-.032, -.056), (-.06, -.032),
             (-.036, .006), (-.004, .03), (.034, .018), (.028, -.022), (-.012, -.022)]
    for i, (x, z) in enumerate(spots): items.append(one(f"g{i}", [x, .023, z], g.uniform(0, 180), (C1, C2)[i % 2], g.uniform(-12, 12)))
    for i, (x, z) in enumerate([(-.028, .032), (.018, .008), (-.014, -.012), (.04, -.008), (.002, -.038), (-.044, -.018)]): items.append(one(f"u{i}", [x, .044, z], g.uniform(0, 180), (C2, C1)[i % 2], g.uniform(-18, 18)))
    sage = [leaf(f"s{i}", [x, y, z], .042, G, a, p) for i, (x, y, z, a, p) in enumerate([(-.004, .06, .012, 25, 6), (.038, .048, .038, -35, -8), (-.052, .042, .016, 40, 12), (.022, .06, -.028, 160, 4), (-.024, .046, -.042, 100, -10)])]
    toast = [ball(f"b{i}", [x, y, z], [.009, .004, .007], B) for i, (x, y, z) in enumerate([(-.028, .056, .03), (.018, .057, .006), (.04, .056, -.01), (-.044, .055, -.018), (.034, .035, .061), (-.072, .036, .0)])]
    return "Gnocchi with their grooves, browned butter specks and sage leaves, on a plate", [layer("Ceramic", "ceramic", plate(.132, "#e8e2d4"), finish="glazed"), layer("Dough", "dough", items, rough=.5),
        layer("Leaf", "leaf", sage), layer("Spice", "spice", toast)], S_


def wedge(R, half, c):
    """Two cutters that keep a wedge with its tip at the origin, opening to -z, half angle in degrees."""
    out = []
    for s in (1, -1):
        dx, dz = s*sn(half), -cs(half)
        nx, nz = (dz, -dx) if s == 1 else (-dz, dx)     # inward normal
        out.append(box(f"side{s}", P(dx*R + nx*R, 0, dz*R + nz*R), P(2*R, 1, 4*R), c, rotate=[0, round(math.degrees(math.atan2(-nz, nx)), 3), 0], mode="intersect"))
    return out

@piece("pizza_slice")
def pizza_slice():
    # a slice of a 45 cm pizza on a 27 cm plate: 22 cm from tip to crust
    D, CR, CH, RED, PEP, PEPR = "#e8b465", "#cf8a3c", "#f6c14c", "#bd3a20", "#b32a1e", "#8e1e18"
    L, H = .215, 25
    def slab(n, R, y0, y1, c, h=H, **k): return grp(n, [cyl("disc", [0, (y0+y1)/2, 0], R, y1-y0, c, round=.25)] + wedge(R*1.2, h, c), **k)
    base = [slab("base", L, .011, .022, D), grp("crust", [torus("ring", [0, .024, 0], L-.008, .0135, CR)] + wedge(L*1.3, H, CR), blend=.006)]
    sauce = [slab("sauce", L-.014, .020, .0245, RED)]
    cheese = [slab("cheese", L-.026, .0225, .028, CH, h=H-2.5)]
    cheese += [ball(f"drip{i}", P(s*sn(H-1.5)*d, .0205, -cs(H-1.5)*d), [.016, .011, .026], CH, blend=.006) for i, (s, d) in enumerate([(1, .085), (1, .15), (-1, .115)])]
    pep = []
    for i, (x, z, r) in enumerate([(0, -.048, .019), (-.022, -.094, .022), (.026, -.108, .022), (-.005, -.145, .023), (-.049, -.158, .022), (.051, -.158, .022)]):
        pep.append(grp(f"p{i}", [cyl("disc", [0, 0, 0], r, .006, PEP, round=.4), cyl("cup", [0, .0042, 0], r*.78, .004, PEP, mode="sub", round=.5)], at=P(x, .0295, z)))
    move = lambda n, s: grp(n, s, at=[-.078, 0, .08], rotate=[0, -46, 0])
    return "One pizza slice with a raised crust, sagging cheese and pepperoni, on a plate", [layer("Porcelain", "porcelain", plate(.14, "#e9e3d8", BROWN_RIM)),
        layer("Bread", "bread", [move("base", base)]), layer("Vegetable", "vegetable", [move("sauce", sauce)], rough=.4), layer("Cheese", "cheese", [move("cheese", cheese)], rough=.45),
        layer("Pork", "pork", [move("pep", pep)], rough=.45)], S_


@piece("calzone")
def calzone():
    # folded pizza 30 cm long, cut across in two, on a 32 cm plate
    D, DK, CH, RED = "#e9ad57", "#9c5a26", "#f7e3a0", "#c0391f"
    RX, RZ, H, Y = .14, .10, .062, .010
    bread, fill, red = [], [], []
    for s, yaw, at in ((-1, -28, (-.014, 0, -.016)), (1, 28, (.014, 0, -.016))):
        x0, x1 = (-RX-.03, -.012) if s < 0 else (.012, RX+.03)
        keep = lambda y0, y1, c: bx("half", x0, x1, y0, y1, -.05, .14, c, mode="intersect")
        dome_ = grp("dome", [ball("puff", [0, Y, -.028], [2*RX, 2*H, 2*RZ], D), bx("flat", -.2, .2, Y, .09, -.028, .1, D, mode="intersect", blend=.012)])
        hem = [ball(f"c{i}", P(RX*.985*math.cos(a), Y+.008, -.028+RZ*.985*math.sin(a)), [.027, .016, .027], D, blend=.005) for i, a in enumerate(math.radians(q) for q in range(8, 176, 12))]
        half = [grp("half", [dome_, *hem, keep(Y, .09, D)])]
        bread.append(grp(f"h{s}", half, at=P(*at), rotate=[0, yaw, 0]))
        face = grp("cheese", [ball("face", [s*.012, Y, .018], [.014, .098, .082], CH), bx("up", -.05, .05, Y, .09, -.05, .1, CH, mode="intersect")])
        fill.append(grp(f"f{s}", [face, ball("ooze", [s*.008, Y+.006, .045], [.036, .02, .046], CH, blend=.008)], at=P(*at), rotate=[0, yaw, 0]))
        red.append(grp(f"r{s}", [ball(f"t{i}", [s*.0055, y, z], [.009, .011, .017], RED) for i, (y, z) in enumerate([(.044, .016), (.024, -.004), (.03, .042), (.018, .026)])], at=P(*at), rotate=[0, yaw, 0]))
    pool = grp("pool", [ball("p0", [0, .011, .02], [.08, .011, .07], CH), ball("p1", [-.012, .011, .055], [.045, .008, .036], CH, blend=.012),
                        ball("p2", [.016, .011, .048], [.03, .008, .03], CH, blend=.01), ball("p3", [0, .016, .024], [.04, .022, .03], CH, blend=.016)])
    char = [ball(f"q{i}", [x, y, z], [d, .006, d*.8], DK, rotate=[rx, 0, rz]) for i, (x, y, z, d, rx, rz) in enumerate([(-.066, .0665, -.008, .024, 4, 14), (.06, .0675, -.012, .026, 4, -12), (-.09, .058, -.002, .015, 8, 26), (.094, .056, .0, .016, 8, -28)])]
    return "Calzone cut in two: crimped half moons of golden dough, cheese and tomato showing, on a plate", [layer("Ceramic", "ceramic", plate(.17, "#e8e2d4", BROWN_RIM), finish="glazed"),
        layer("Bread", "bread", bread + char, rough=.6), layer("Cheese", "cheese", fill + [pool], rough=.4), layer("Vegetable", "vegetable", red, rough=.4)], S_


def pie(R, y0, D, CR, RED, CH):
    base = [cyl("base", [0, y0+.007, 0], R-.008, .014, D, round=.3), torus("crust", [0, y0+.0125, 0], R-.0145, .0145, CR, blend=.004)]
    return base, [cyl("sauce", [0, y0+.0135, 0], R-.027, .006, RED)], None

@piece("margherita_pizza")
def margherita():
    # 32 cm
    D, CR, RED, CH, G, DK = "#eab866", "#dc9c4c", "#c4381f", "#f6e9c4", "#3d7229", "#7a4722"
    base, sauce, _ = pie(.16, 0, D, CR, RED, CH)
    g = random.Random(21); moz = []
    for i, (x, z, d) in enumerate([(-.07, -.055, .052), (.005, -.085, .046), (.075, -.05, .05), (-.095, .015, .042), (-.022, -.018, .058), (.055, .012, .048), (.1, .03, .034), (-.062, .068, .05), (.012, .062, .046), (.066, .078, .04), (-.012, .108, .034)]):
        kids = [ball("m", [0, 0, 0], [d, .0068, d*.85], CH)] + [ball(f"k{j}", [d*.34*math.cos(j*2.2+i), 0, d*.34*math.sin(j*2.2+i)], [d*.52, .0064, d*.46], CH, blend=.008) for j in range(3)]
        moz.append(grp(f"moz{i}", kids, at=P(x, .0168, z), rotate=[0, g.uniform(0, 360), 0]))
    basil = [leaf(f"b{i}", [x, .0235, z], .056, G, a, 4) for i, (x, z, a) in enumerate([(-.055, -.064, -20), (.05, -.072, 45), (.092, -.004, 15), (.012, -.006, 5), (-.08, .034, 25), (-.012, .078, 70), (.064, .05, -35)])]
    char = [ball(f"q{i}", P(.1455*math.cos(a), .0262, .1455*math.sin(a)), [d, .006, d*.75], DK, rotate=[0, -math.degrees(a)+90, 0]) for i, (a, d) in enumerate([(.5, .022), (1.4, .014), (2.6, .02), (3.4, .012), (4.3, .024), (5.4, .016)])]
    return "Margherita pizza: puffed crust, tomato, patches of mozzarella and basil leaves", [layer("Bread", "bread", base + char, rough=.65), layer("Vegetable", "vegetable", sauce, rough=.4),
        layer("Cheese", "cheese", moz, rough=.45), layer("Leaf", "leaf", basil)], S_


@piece("hawaiian_pizza")
def hawaiian():
    # 30 cm pizza cut in eight on a round peel with a handle
    W, D, CR, CH, HAM, HAM2, PIN, RED = "#a9713f", "#e6ae5e", "#d9974a", "#f4c558", "#e69187", "#d9756e", "#f8d938", "#bf3c20"
    R, y = .15, .018
    hole = cyl("hole", [.153, y/2, -.153], .009, .06, W, mode="sub")
    board = [grp("board", [cyl("round", [0, y/2, 0], .172, y, W, round=.25), grp("handle", [bx("grip", -.026, .026, 0, y, -.255, -.14, W, round=.3)], rotate=[0, -45, 0], blend=.02), hole])]
    cuts = [box(f"cut{i}", [0, y+.028, 0], [.0028, .03, .34], D, rotate=[0, i*45+8, 0], mode="sub") for i in range(4)]
    base = [grp("base", [cyl("base", [0, y+.007, 0], R-.008, .014, D, round=.3), torus("crust", [0, y+.012, 0], R-.0135, .0135, CR, blend=.004), *cuts])]
    sauce = [grp("sauce", [cyl("sauce", [0, y+.0135, 0], R-.026, .005, RED), *cuts])]
    cheese = [grp("cheese", [cyl("cheese", [0, y+.0158, 0], R-.033, .006, CH, round=.3), *cuts])]
    ham, pine = [], []
    g = random.Random(6)
    for i in range(8):
        a = math.radians(i*45 - 8 + 22.5 + 90)
        for j, (d, da) in enumerate([(.06, .1), (.098, -.16)]):
            x, z = d*math.cos(a+da), d*math.sin(a+da)
            if j == 0 or i % 2: ham.append(box(f"ham{i}_{j}", P(x, y+.0192, z), [.036, .0045, .028], (HAM, HAM2)[(i+j) % 2], rotate=[0, g.uniform(0, 90), 0], round=.3))
    for i, (x, z, a) in enumerate([(-.035, -.083, 10), (.05, -.072, 100), (.084, .012, 200), (.04, .074, 290), (-.038, .082, 150), (-.086, .012, 250), (-.04, -.022, 80), (.026, .02, 190), (.008, -.038, 330)]):
        pine.append(grp(f"pine{i}", [poly("chunk", [(-.022, -.016), (.022, -.016), (.007, .019), (-.007, .019)], -.0055, .0055, PIN, soft=.003, rotate=[90, 0, 0])], at=P(x, y+.0245, z), rotate=[0, a, 0]))
    return "Hawaiian pizza cut in eight, ham squares and pineapple wedges, on a wooden peel", [layer("Wood", "lumber", board, rough=.6), layer("Bread", "bread", base, rough=.65),
        layer("Vegetable", "vegetable", sauce, rough=.4), layer("Cheese", "cheese", cheese, rough=.45), layer("Pork", "pork", ham, rough=.5), layer("Fruit", "fruit", pine, rough=.45)], S_


@piece("pad_thai")
def pad_thai():
    # plate 27 cm
    N1, N2, SH, SW, TL, LG, LP, LF, SP, G, EG = "#dfa953", "#cf9341", "#f07f48", "#f9d3b8", "#d9502a", "#5f9426", "#e8efc0", "#a9cf45", "#f2efdc", "#3f7a2a", "#f3cf55"
    core = heap("core", .088, .022, .010, N2)
    strands = noodles("strands", 36, .096, .028, .011, .0031, (N1, N2, N1), 31, segs=5, step=.028)
    shrimp, stripes = [], []
    for k, (cx, cz, start, turn, y) in enumerate([(-.04, .016, -70, -1, .056), (.012, .002, 110, 1, .058)]):
        R = .026; pts, qs = [], []
        for i in range(6):
            a = math.radians(start + turn*i*54); r = .0158 - i*.0019
            pts.append([cx + R*math.cos(a), y - i*.001, cz + R*math.sin(a), r]); qs.append((pts[-1], a))
        shrimp.append(spl(f"body{k}", pts, SH))
        for i, ((x, yy, z, r), a) in enumerate(qs[1:5]):
            stripes.append(torus(f"s{k}_{i}", [0, 0, 0], r-.0006, .0018, SW, axis="z"))
            stripes[-1] = grp(f"st{k}_{i}", [stripes[-1]], at=P(x, yy, z), rotate=[0, round(-math.degrees(a), 2), 0])
        (x, yy, z, r), a = qs[-1]; tx, tz = -math.sin(a)*turn, math.cos(a)*turn
        for j, s in enumerate((-32, 32)):
            u, v = tx*cs(s)-tz*sn(s), tx*sn(s)+tz*cs(s)
            stripes.append(ball(f"tail{k}_{j}", P(x+u*.013, yy, z+v*.013), [.026, .006, .012], TL, rotate=[0, round(-math.degrees(math.atan2(v, u)), 2), 0], blend=.002))
    lime = grp("lime", [ball("rind", [0, 0, 0], [.076, .06, .05], LG), bx("half", -.05, .05, -.04, 0, -.03, .03, LG, mode="intersect")], at=[.078, .046, .05], rotate=[48, 34, 6])
    face = grp("face", [S("cylinder", "pith", [0, .0004, 0], [.069, .005, .044], LP), grp("flesh", [S("cylinder", "f", [0, .0018, 0], [.06, .0046, .036], LF)] +
                        [box(f"rib{i}", [0, .0032, 0], [.075, .003, .0022], LF, rotate=[0, a, 0], mode="seam", blend=.0012) for i, a in enumerate((0, 38, -38, 90))])], at=[.078, .046, .05], rotate=[48, 34, 6])
    sprouts = [spl(f"sp{i}", [[x0, y0, z0, .0034], [(x0+x1)/2+d, max(y0, y1)+.012, (z0+z1)/2, .0032], [x1, y1, z1, .0026]], SP) for i, (x0, y0, z0, x1, y1, z1, d) in enumerate([
        (.03, .03, -.02, .065, .048, -.085, .008), (.042, .032, -.016, .09, .036, -.062, -.006), (.052, .03, -.006, .104, .034, -.03, .006), (.022, .036, -.03, .03, .056, -.092, -.004),
        (.046, .042, -.03, .08, .056, -.072, .01), (.06, .03, -.028, .035, .052, -.078, .004), (.04, .04, -.01, .098, .046, -.046, -.008)])]
    buds = [ball(f"bud{i}", [x, y, z], [.01, .008, .008], EG) for i, (x, y, z) in enumerate([(.065, .048, -.085), (.09, .036, -.062), (.104, .034, -.03), (.03, .056, -.092), (.08, .056, -.072)])]
    herbs = [leaf(f"h{i}", [x, y, z], .024, G, a, p) for i, (x, y, z, a, p) in enumerate([(-.012, .05, -.044, 30, 8), (-.002, .053, -.05, 110, 14), (-.022, .049, -.052, -50, 10), (.05, .036, .012, 70, 0), (-.06, .03, .045, 200, 0)])]
    nuts = [ball(f"nut{i}", [x, dome(x, z, .096, .028, .011)+.008, z], [.011, .008, .009], EG) for i, (x, z) in enumerate([(-.06, -.02), (-.03, .058), (.012, .055), (-.068, .03), (.02, -.04), (-.04, -.035)])]
    return "Pad thai: flat noodles with two curled shrimp, bean sprouts, a lime wedge and coriander, on a plate", [layer("Ceramic", "ceramic", plate(.135, "#e8e2d4", BROWN_RIM), finish="glazed"),
        layer("Dough", "dough", [core, strands], rough=.5), layer("Fish", "fish", [fine("shrimp", shrimp, 10), fine("stripes", stripes, 10)], rough=.4),
        layer("Fruit", "fruit", [lime, face], rough=.45), layer("Vegetable", "vegetable", [fine("sprouts", sprouts, 10), *buds, *nuts], rough=.5), layer("Herb", "herb", herbs)], S_


@piece("fried_rice")
def fried_rice():
    # bowl 25 cm
    R1, R2, PEA, CAR, EG, ON = "#e8cd8e", "#f3e2ae", "#57962f", "#ea7a22", "#f6c52f", "#9bbb56"
    RX, H, Y = .11, .048, .052
    fill = [lathe("fill", [0, 0, 0], [[.06, .011], [.1, .032], [.112, .054]], R1), heap("mound", RX, H, Y, R1)]
    def spot(i, n, k=.96):
        a = i*2.39996; d = RX*k*math.sqrt((i+.5)/n); return d*math.cos(a), d*math.sin(a)
    g = random.Random(2); grains = []
    for i in range(170):
        x, z = spot(i, 170)
        grains.append(ball(f"g{i}", P(x, dome(x, z, RX, H, Y)+.0012, z), [.0115, .0068, .0068], R2 if i % 3 else R1, rotate=[g.uniform(-30, 30), g.uniform(0, 180), g.uniform(-30, 30)]))
    bits = {"pea": [], "carrot": [], "egg": [], "onion": []}
    for i in range(46):
        a = i*2.39996+1.1; d = RX*.92*math.sqrt((i+.5)/46); x, z = d*math.cos(a), d*math.sin(a); y = dome(x, z, RX, H, Y)+.004
        k = ("pea", "carrot", "pea", "egg", "onion")[i % 5]
        if k == "pea": bits[k].append(ball(f"p{i}", P(x, y, z), .0125, PEA))
        elif k == "carrot": bits[k].append(box(f"c{i}", P(x, y, z), [.0125, .011, .0125], CAR, rotate=[g.uniform(-25, 25), g.uniform(0, 90), g.uniform(-25, 25)], round=.25))
        elif k == "egg": bits[k].append(lumpy(f"e{i}", [x, y-.001, z], .017, EG, i, knobs=3, blend=.004))
        else: bits[k].append(cyl(f"o{i}", P(x, y-.001, z), .0055, .005, ON, rotate=[g.uniform(-30, 30), 0, g.uniform(-30, 30)]))
    return "Fried rice heaped in a bowl with peas, carrot dice, egg and spring onion", [layer("Porcelain", "porcelain", [bowl()]), layer("Rice", "rice", fill + grains, rough=.6),
        layer("Vegetable", "vegetable", bits["pea"] + bits["carrot"] + bits["onion"], rough=.45), layer("Cheese_egg", "cheese", bits["egg"], rough=.55)], S_


def sticks(n, spec, c, w=.009):
    """Cut vegetable sticks: (x, y, z, yaw, tilt, length)."""
    return [box(f"{n}{i}", P(x, y, z), [L, w*.8, w], c, rotate=[0, a, t], round=.55) for i, (x, y, z, a, t, L) in enumerate(spec)]


@piece("chow_mein")
def chow_mein():
    # plate 27 cm
    N1, N2, N3, CAR, G, G2 = "#c98a2e", "#dca441", "#a96a1f", "#e8701f", "#4f8a2a", "#8fb83e"
    core = heap("core", .092, .03, .010, N3)
    strands = noodles("strands", 38, .1, .04, .011, .0033, (N1, N2, N1, N3), 77, segs=5, step=.035)
    def on(i, x, z, yaw, tilt, L, dy=.008): return (x, dome(x, z, .1, .04, .011)+dy, z, yaw, tilt, L)
    car = sticks("carrot", [on(i, *v) for i, v in enumerate([(-.062, -.015, 70, 10, .042), (-.028, .048, -20, -8, .04), (.05, -.028, 25, -12, .044), (.022, .012, 115, 4, .034), (-.01, -.052, 160, 0, .036)])], CAR, .0075)
    pods = []
    for i, (x, z, a) in enumerate([(-.045, .022, 15), (.04, .036, -35), (.058, .0, 60), (.002, -.02, -10), (-.035, -.035, 45), (.005, .06, 80)]):
        y = dome(x, z, .1, .04, .011)+.009; u, v = cs(a)*.026, -sn(a)*.026
        pods.append(spl(f"pod{i}", [[x-u, y-.004, z-v, .0034], [x, y+.003, z, .0048], [x+u, y-.004, z+v, .0028]], (G, G2)[i % 2]))
    peas = [ball(f"pea{i}", [x, dome(x, z, .1, .04, .011)+.009, z], .012, G) for i, (x, z) in enumerate([(.012, -.042), (-.02, .012), (.07, .025)])]
    return "Chow mein: brown fried noodles with carrot sticks and green beans, on a plate", [layer("Porcelain", "porcelain", plate(.135)), layer("Dough", "dough", [core, strands], rough=.45),
        layer("Vegetable", "vegetable", car + [fine("pods", pods, 10)] + peas, rough=.45)], S_


@piece("chop_suey")
def chop_suey():
    # bowl 25 cm: stir fried vegetables and chicken, no noodles
    SA, CH, CH2, MU, CAR, G, G2, CE = "#b7a86a", "#ecd4a4", "#e3c284", "#b08960", "#ea7420", "#3f8a2c", "#a4c64a", "#dbe49a"
    RX, H, Y = .11, .026, .052
    fill = [lathe("fill", [0, 0, 0], [[.06, .011], [.1, .032], [.112, .054]], SA), heap("mound", RX, H, Y, SA)]
    def at(x, z, dy=.008): return dome(x, z, RX, H, Y)+dy
    meat = [lumpy(f"m{i}", [x, at(x, z, .008), z], d, (CH, CH2)[i % 2], 40+i, knobs=3) for i, (x, z, d) in enumerate([(-.052, .012, .034), (.006, .044, .032), (.052, .004, .036), (-.004, -.018, .034), (-.042, -.05, .03), (.038, -.052, .032), (.04, .058, .028), (-.05, .056, .028), (.082, -.03, .026)])]
    caps = []
    for i, (x, z, a) in enumerate([(-.02, .018, 30), (.03, -.018, -40), (-.08, -.014, 70), (.076, .034, 10), (.008, -.066, 100)]):
        caps.append(grp(f"mush{i}", [ball("cap", [0, 0, 0], [.036, .014, .03], MU), bx("keep", -.03, .03, -.002, .02, -.03, .03, MU, mode="intersect"),
                                     box("stem", [0, -.004, .006], [.012, .007, .018], CH, round=.5)], at=P(x, at(x, z, .011), z), rotate=[12, a, 0]))
    cab = [lumpy(f"cab{i}", [x, at(x, z, .0), z], .03, CE, 80+i, knobs=3, blend=.004) for i, (x, z) in enumerate([(-.085, .03), (-.03, .08), (.03, .082), (.08, .02), (.062, -.058), (-.02, -.082), (-.082, -.038), (.022, .016), (-.026, -.018), (.05, -.012)])]
    g = random.Random(12)
    def scatter(n, k, off, c, L, w, dy):
        spec = []
        for i in range(n):
            a = i*2.39996+off; d = .092*math.sqrt((i+.5)/n); x, z = d*math.cos(a), d*math.sin(a)
            spec.append((x, at(x, z, dy+g.uniform(0, .01)), z, g.uniform(0, 180), g.uniform(-22, 22), L*g.uniform(.85, 1.1)))
        return sticks(k, spec, c, w)
    veg = scatter(12, "carrot", .3, CAR, .05, .009, .012) + scatter(11, "bean", 2.2, G, .048, .009, .01) + scatter(12, "celery", 4.1, CE, .034, .013, .006) + scatter(7, "chive", 1.3, G2, .044, .008, .016)
    return "Chop suey: chicken, mushrooms, carrot, celery and greens in a glossy sauce, in a bowl", [layer("Porcelain", "porcelain", [bowl()]), layer("Poultry", "poultry", meat, rough=.4),
        layer("Vegetable", "vegetable", fill + veg + caps + cab, rough=.35)], S_


@piece("orange_chicken")
def orange_chicken():
    # bowl 25 cm of glazed, battered pieces with sesame
    C = ("#d97a1c", "#c96a15", "#e58c26")
    fill = [lathe("fill", [0, 0, 0], [[.06, .011], [.1, .032], [.11, .052]], "#a5500f")]
    spots = [(-.074, .062, -.022), (-.072, .06, .036), (-.03, .058, .076), (.026, .058, .078), (.072, .06, .044), (.082, .062, -.014), (.05, .062, -.066), (-.006, .062, -.082), (-.05, .06, -.062),
             (-.03, .082, .03), (.026, .084, .034), (.042, .084, -.024), (-.004, .086, -.04), (-.044, .082, -.016), (.0, .106, -.002), (.006, .07, .0)]
    meat = [lumpy(f"c{i}", [x, y, z], .047, C[i % 3], 60+i, knobs=8, blend=.004) for i, (x, y, z) in enumerate(spots)]
    g = random.Random(9); seeds = []
    for i, (x, y, z) in enumerate(spots):
        for j in range(7 if y > .07 else 4):
            dx, dz = g.uniform(-.013, .013), g.uniform(-.013, .013); top = y + .0196 - (dx*dx+dz*dz)*16
            seeds.append(ball(f"s{i}_{j}", P(x+dx, top, z+dz), [.009, .0055, .0058], "#fbefc8", rotate=[0, g.uniform(0, 180), 0]))
    return "Orange chicken: glazed battered pieces with sesame seeds heaped in a bowl", [layer("Porcelain", "porcelain", [bowl()]), layer("Poultry", "poultry", fill + meat, rough=.25), layer("Spice", "spice", seeds)], S_


@piece("peking_duck")
def peking_duck():
    # plate 31 cm: carved slices with lacquered skin, spring onions, a dish of hoisin
    SK, MT, FAT, WH, G, SA = "#a93c12", "#d9947a", "#efd2a8", "#eef0d8", "#4f8a2c", "#3d1c10"
    meat, skin, fat = [], [], []
    def slice_(n, x, z, yaw, lift, s=1.0):
        at, rot = P(x, .019+lift, z), [0, yaw, 32]
        oval = lambda nm, dz, w, t, l, c, **k: ball(nm, [0, 0, dz], [w*s, t, l*s], c, **k)
        meat.append(grp(f"m{n}", [oval("cut", .002, .032, .012, .07, MT)], at=at, rotate=rot))
        fat.append(grp(f"f{n}", [oval("band", -.002, .034, .0125, .074, FAT), oval("in", .019, .036, .03, .07, FAT, mode="sub")], at=at, rotate=rot))
        skin.append(grp(f"k{n}", [oval("rind", -.005, .037, .0145, .08, SK), oval("in", .022, .042, .03, .072, SK, mode="sub")], at=at, rotate=rot))
    for i in range(7):   # the front row, fallen against each other
        t = i/6; slice_(i, -.098 + t*.118, .022 + t*.042, -8 - t*30, .002*math.sin(math.pi*t), .92 + .12*math.sin(math.pi*t))
    # the rest of the breast behind, scored into thick slices
    loaf = lambda: {"at": [-.03, .019, -.058], "rotate": [0, 36, 0]}
    skin.append(grp("breast", [ball("loaf", [0, 0, 0], [.125, .056, .068], SK), bx("flat", -.07, .07, -.008, .04, -.04, .04, SK, mode="intersect"),
                               grp("scores", [bx(f"s{i}", x-.0012, x+.0012, -.02, .04, -.05, .05, SK) for i, x in enumerate((-.036, -.016, .004, .024, .044))], mode="seam", blend=.004)], **loaf()))
    meat.append(grp("end", [ball("e", [-.052, .004, 0], [.022, .038, .054], MT)], **loaf()))
    onions = []
    for i, (dx, dz) in enumerate([(0, 0), (.011, .008), (.022, .016), (.006, -.004), (.016, .004)]):
        y = .017 + (.008 if i > 2 else 0)
        onions.append((rod(f"white{i}", [.085+dx, y, -.018+dz], [.058+dx, y, -.056+dz], .0048, WH, round_=1),
                       spl(f"leaf{i}", [[.058+dx, y, -.056+dz, .0046], [.038+dx*1.3, y+.004, -.088+dz, .0042], [.012+dx*2, y+.002, -.112+dz*1.6, .0026]], G)))
    cup = shell("cup", [[.026, .011], [.034, .016], [.042, .032], [.044, .044]], .0055, WHITE, floor=.008, at=(.087, 0, .045))
    paste = grp("paste", [lathe("p", [0, 0, 0], [[.028, .018], [.0365, .032], [.035, .035], [.012, .037]], SA), torus("swirl", [0, .0362, 0], .016, .0022, SA, blend=.003)], at=[.087, 0, .045])
    return "Peking duck carved in slices with red lacquered skin, spring onions and a dish of hoisin paste", [layer("Porcelain", "porcelain", plate(.155) + [cup]), layer("Poultry", "poultry", meat, rough=.55), layer("Poultry_fat", "poultry", fat, rough=.5),
        layer("Poultry_skin", "poultry", skin, rough=.2, finish="glazed"), layer("Vegetable", "vegetable", [a for a, b in onions] + [fine("leaves", [b for a, b in onions], 10)], rough=.5),
        layer("Food_sauce", "vegetable", [paste], rough=.2)], S_


@piece("dim_sum")
def dim_sum():
    # bamboo steamer 23 cm, 8 cm high, four dumplings of 7 cm
    B, BD, CR, YE, PK, G = "#d9ae6f", "#b9874a", "#f3e7cc", "#eec04c", "#e98470", "#7aa53a"
    steamer = [shell("wall", [[.113, 0], [.113, .074]], .010, B, floor=.044), torus("band0", [0, .008, 0], .113, .0055, BD), torus("band1", [0, .04, 0], .113, .0045, BD),
               torus("lip", [0, .0715, 0], .110, .0052, B)]
    mat = [grp("slats", [bx(f"slat{i}", -.11, .11, .042, .048, x-.009, x+.009, "#c99c5c") for i, x in enumerate((-.075, -.05, -.025, 0, .025, .05, .075))] + [cyl("in", [0, .045, 0], .104, .03, B, mode="intersect")])]
    Y = .046
    def bao(n, x, z, s):
        body = lathe("body", [0, 0, 0], [[.028*s, 0], [.042*s, .012*s], [.040*s, .03*s], [.024*s, .046*s], [.008*s, .055*s]], CR)
        folds_ = [spl(f"f{i}", [[.038*s*math.cos(a), .022*s, .038*s*math.sin(a), .0022], [.028*s*math.cos(a+.35), .046*s, .028*s*math.sin(a+.35), .0032], [.005*math.cos(a+.8), .058*s, .005*math.sin(a+.8), .0024]], CR, mode="sub", blend=.004) for i, a in enumerate(k*2*math.pi/9 for k in range(9))]
        return grp(n, [body, fine("folds", folds_, 10), ball("knot", [0, .056*s, 0], [.016, .012, .016], CR, blend=.004)], at=P(x, Y, z), size=1.08)
    def shumai(n, x, z, c, s=1.0):
        kids = [lathe("cup", [0, 0, 0], [[.026*s, 0], [.036*s, .012], [.031*s, .034], [.028*s, .042], [.037*s, .056]], c, blend=0),
                lathe("mouth", [0, 0, 0], [[.02*s, .046], [.033*s, .065]], c, mode="sub"),
                grp("pleats", [ball("p", [0, .036, 0], [.008, .06, .008], c, mode="sub", blend=.004)], repeat=rad(10, .037*s), mode="sub", blend=.004)]
        kids[2] = grp("pleat", [ball("p", [0, .036, 0], [.009, .062, .009], c)], repeat=rad(10, .037*s), mode="sub", blend=.005)
        return grp(n, kids, at=P(x, Y, z))
    dough_y = [shumai("y", -.052, -.012, YE)]
    dough_w = [shumai("w", -.002, -.056, CR), bao("bao0", .052, -.004, 1.05), bao("bao1", -.004, .046, .97)]
    meat = [lumpy("top0", [-.052, Y+.049, -.012], .037, "#d6a088", 1, knobs=4), lumpy("top1", [-.002, Y+.049, -.056], .037, PK, 2, knobs=4)]
    dots = [ball("dot0", [-.002, Y+.064, -.056], .012, "#d9503a"), ball("dot1", [-.004, Y+.059, .046], [.012, .008, .012], G),
            ball("d2", [-.06, Y+.063, -.008], .007, G), ball("d3", [-.045, Y+.063, -.018], .007, G)]
    return "Dim sum: a bamboo steamer with two open shumai and two pleated buns", [layer("Bamboo", "bamboo", steamer + mat, rough=.6), layer("Dough", "dough", dough_w, rough=.45),
        layer("Dough_wrapper", "dough", dough_y, rough=.45), layer("Pork", "pork", meat, rough=.5), layer("Vegetable", "vegetable", dots, rough=.5)], S_


run(__file__)
