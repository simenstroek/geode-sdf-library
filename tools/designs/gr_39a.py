"""Grow list sheet 39, rows 1 and 2: sixteen dishes."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32b import tube
from gr_32d import at_, leaflet, polar
OUT.clear()

def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)
def glazed(shapes, name="Ceramic", mat="ceramic"): return layer(name, mat, shapes, finish="glazed")
TAGS = {"mount": "surface", "setting": ["kitchen"]}

def plate(R, c="#ece8df", lip="#cdbfa6"):
    return [lathe("plate", [0, 0, 0], [[R*.68, 0], [R*.74, .004], [R*.95, .008], [R, .0125]], c), lathe("well", [0, 0, 0], [[R*.74, .0075], [R*.86, .0105], [R*.955, .018]], c, mode="sub"),
            torus("lip", [0, .0122, 0], R-.0016, .0018, lip)]

def rrect(n, hx, hz, R, y0, y1, c, **k):
    """Box with round corners in plan."""
    return grp(n, [bx("a", -hx, hx, y0, y1, -hz+R, hz-R, c), bx("b", -hx+R, hx-R, y0, y1, -hz, hz, c),
                   *[cyl(f"c{i}", [sx*(hx-R), (y0+y1)/2, sz*(hz-R)], R, y1-y0, c, round=0) for i, (sx, sz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)])]], **k)

def spots(n, R, d, seed, jit=.25):
    """About n points spread evenly in a circle (sunflower)."""
    r = random.Random(seed)
    for i in range(n):
        q = i*137.508; rr = R*math.sqrt((i+.5)/n)
        yield i, rr*cs(q)+r.uniform(-d, d)*jit, rr*sn(q)+r.uniform(-d, d)*jit, rr/R, r


@piece("baked_beans")
def baked_beans():
    # stoneware bowl 14 cm, 7 high; beans 16 mm
    C, Br, S_ = "#dcd3c2", "#9a5a2c", "#a8461c"
    bowl = [shell("bowl", [[.034, 0], [.04, .007], [.058, .022], [.069, .045], [.071, .068]], .006, C, floor=.01), torus("lip", [0, .068, 0], .068, .0036, Br)]
    sauce = lathe("sauce", [0, 0, 0], [[.03, .009], [.053, .025], [.0635, .048], [.0648, .059], [.04, .0625], [.008, .064]], S_)
    cols = ["#d9853c", "#cf7430", "#e0924a", "#c4682a"]
    beans = [at_(f"bean{i}", [E("b", [0, 0, 0], [.0165, .0105, .0115], cols[i % 4])], x, .0615+.005*(1-q*q)+r.uniform(-.001, .0015), z, r.uniform(0, 180), tilt=r.uniform(-18, 18), roll=r.uniform(-18, 18)) for i, x, z, q, r in spots(58, .0595, .012, 3)]
    return "Bowl of baked beans in sauce", [glazed(bowl), layer("Vegetable", "vegetable", [sauce, *beans], rough=.28)], TAGS


@piece("green_bean_casserole")
def green_bean_casserole():
    # baking dish 28 x 19 cm with two end handles, 5.5 high
    C, T = "#e8dcc0", "#c98a4a"
    dish = grp("dish", [rrect("outer", .12, .092, .03, 0, .054, C), rrect("lip", .126, .098, .034, .046, .056, C, blend=.004),
                        rrect("inner", .112, .084, .024, .012, .1, C, mode="sub", blend=.006)])
    base = rrect("foot", .1215, .0935, .031, 0, .016, T)
    basec = grp("band", [base, rrect("in", .11, .082, .024, .008, .1, T, mode="sub")])
    ears = [grp(f"ear{s}", [rrect("h", .02, .045, .016, .042, .055, C), rrect("g", .008, .03, .007, .02, .08, C, mode="sub", blend=.002)], at=[s*.136, 0, 0]) for s in (-1, 1)]
    bed = rrect("bed", .114, .086, .025, .011, .032, "#c9bd86")
    r = random.Random(5); beans = []
    cols = ["#6f9a2e", "#5c8426", "#83ab3a"]
    for k, (ny, y) in enumerate([(5, .034), (4, .041)]):
        for i in range(ny):
            for j in range(5):
                x = -.082+j*.041+r.uniform(-.008, .008)+k*.008; z = -.064+i*(.128/(ny-1))+r.uniform(-.006, .006)
                a = math.radians(r.choice([20, -15, 35, 5])+r.uniform(-12, 12)); l = .024
                x = max(-.082, min(.082, x)); z = max(-.062, min(.062, z))
                beans.append(rod(f"bean{k}_{i}_{j}", [x-l*math.cos(a), y+r.uniform(-.002, .002), z+l*math.sin(a)], [x+l*math.cos(a), y+r.uniform(-.002, .003), z-l*math.sin(a)], .0052, cols[(i+j+k) % 3], round_=1))
    onion = [E("heap", [0, .045, 0], [.1, .03, .074], "#c98a32")]
    oc = ["#d9983a", "#c47c26", "#e7ae52"]
    for i, x, z, q, r in spots(48, 1, .08, 9):
        x *= .058; z *= .044; y = .049+.018*(1-q*q)+r.uniform(-.002, .003); a = r.uniform(0, math.pi); l = .009; dx, dz = l*math.cos(a), l*math.sin(a); b = r.uniform(-.006, .006)
        m = [x-dz*b/l, y+.0025, z+dx*b/l]
        onion += [rod(f"o{i}a", [x-dx, y-.002, z-dz], m, .0021, oc[i % 3], round_=1), rod(f"o{i}b", m, [x+dx, y-.001, z+dz], .0019, oc[i % 3], round_=1)]
    return "Green bean casserole in a baking dish with crisp onions on top", [glazed([dish, *ears, basec]), layer("Vegetable", "vegetable", [bed, *beans], rough=.4), layer("Dough", "dough", onion, rough=.6)], TAGS


@piece("cranberry_sauce")
def cranberry_sauce():
    # glass bowl 13 cm, chunky sauce with whole berries
    G = "#b4556a"
    bowl = [shell("bowl", [[.034, 0], [.039, .006], [.054, .018], [.064, .04], [.066, .062]], .0042, G, floor=.008), torus("lip", [0, .062, 0], .0648, .0028, "#e3c9d0")]
    sauce = lathe("sauce", [0, 0, 0], [[.031, .0075], [.05, .02], [.0605, .04], [.0618, .05], [.035, .0535], [.008, .055]], "#8e0f24")
    cols = ["#b5122c", "#c2202f", "#a00d28"]
    berries = [E(f"berry{i}", [x, .051+.011*(1-q*q)+r.uniform(-.002, .002), z], [.0145, .0125, .0145], cols[i % 3], blend=.0018) for i, x, z, q, r in spots(34, .053, .012, 4)]
    return "Glass bowl of chunky cranberry sauce with whole berries", [layer("Glass", "clear_glass", bowl), layer("Fruit", "fruit", [sauce, *berries], rough=.15)], TAGS


@piece("gravy_boat")
def gravy_boat():
    # boat 19 cm long on its oval saucer, spout to -x, handle to +x
    C, G = "#e6dcc4", "#a5651f"
    def hull(nm, c, g, dy):
        return grp(nm, [E("belly", [.008, .058+dy, 0], [.116+2*g, .074+2*g, .082+2*g], c),
                        tube("spout", [[0, .056+dy, 0, .03+g], [-.045, .068+dy, 0, .022+g], [-.068, .079+dy, 0, .013+g], [-.084, .087+dy, 0, .007+g]], c)])
    outer = hull("outer", C, 0, 0); outer["children"][1]["blend"] = .018
    cut = hull("inner", C, -.005, .0035); cut["mode"] = "sub"; cut["children"][1]["blend"] = .016
    dip = cyl("dip", [-.012, .262, 0], .183, .2, C, axis="z", mode="sub", blend=.004)
    boat = grp("boat", [outer, cut, dip])
    lip_cut = cyl("dip", [-.012, .262, 0], .1875, .2, G, axis="z", mode="sub")
    gin = hull("fill", G, -.0047, .0035)
    gravy = grp("gravy", [gin, lip_cut])
    foot = lathe("foot", [.008, 0, 0], [[.035, .006], [.033, .01], [.023, .018], [.025, .027]], C)
    foot_blend = grp("foot_g", [foot, E("join", [.008, .027, 0], [.05, .012, .04], C, blend=.008)])
    handle = tube("handle", [[.056, .074, 0, .0062], [.082, .1, 0, .0068], [.108, .082, 0, .0064], [.088, .05, 0, .0056]], C)
    handle2 = tube("handle2", [[.088, .05, 0, .0056], [.076, .043, 0, .0054], [.056, .045, 0, .0062]], C)
    saucer = grp("saucer", [E("disc", [0, .016, 0], [.21, .032, .13], C), bx("keep", -.2, .2, 0, .0105, -.1, .1, C, mode="intersect", blend=.002),
                            E("well", [0, .0185, 0], [.184, .024, .11], C, mode="sub", blend=.003)])
    return "Gravy boat full of gravy, standing on its oval saucer", [glazed([saucer, foot_blend, boat, handle, handle2]), layer("Stew", "vegetable", [gravy], rough=.2)], TAGS


@piece("stuffing")
def stuffing():
    # stoneware bowl 16 cm, a crumbly heap of bread pieces 2 cm
    C, Br = "#d9d0bd", "#8d6a48"
    bowl = [shell("bowl", [[.042, 0], [.047, .008], [.067, .026], [.079, .05], [.081, .07]], .0065, C, floor=.011), torus("lip", [0, .07, 0], .078, .0036, Br)]
    bed = lathe("bed", [0, 0, 0], [[.038, .01], [.06, .027], [.073, .052], [.072, .064], [.045, .076], [.01, .084]], "#c99440")
    cols = ["#e3b456", "#d39c3e", "#edc670", "#bd7f2c"]
    bits = []
    for i, x, z, q, r in spots(52, .066, .014, 8):
        s = r.uniform(.015, .022); y = .07+.022*(1-q*q)+r.uniform(-.003, .003); c = cols[r.randrange(4)]
        bits.append(at_(f"bit{i}", [box("a", [0, 0, 0], P(s, s*.75, s*.85), c, round=.55), ball("k", P(s*.35, s*.2, s*.2), s*.65, c, blend=.003)], x, y, z, r.uniform(0, 360), tilt=r.uniform(-30, 30), roll=r.uniform(-30, 30)))
    green = [leaflet(f"herb{i}", x, .082+.022*(1-q*q), z, r.uniform(0, 360), "#557f2a", .008) for i, x, z, q, r in spots(18, .056, .012, 21)]
    return "Bowl of crumbly bread stuffing with herbs", [glazed(bowl), layer("Bread", "bread", [bed, *bits], rough=.75), layer("Herb", "herb", green)], TAGS


@piece("caviar")
def caviar():
    # glass bowl 14 cm with ice, a mound of black roe, mother of pearl spoon
    G = "#dbe6e8"
    bowl = [shell("bowl", [[.04, 0], [.046, .006], [.063, .018], [.07, .034], [.0715, .056]], .0045, G, floor=.008), torus("lip", [0, .056, 0], .07, .0028, G),
            torus("step", [0, .019, 0], .0628, .0026, G)]
    ice = [lathe("bed", [0, 0, 0], [[.036, .0075], [.058, .02], [.066, .036], [.064, .048]], "#cfe2ea")]
    r = random.Random(2)
    for i in range(17):
        q = i*360/17; rr = .056+r.uniform(-.003, .002)
        ice.append(box(f"cube{i}", P(rr*cs(q), .054+r.uniform(-.003, .004), rr*sn(q)), [.0165, .015, .0165], ["#e4f1f6", "#d3e8f0", "#f2f9fb"][i % 3], round=.3, rotate=[r.uniform(-25, 25), r.uniform(0, 90), r.uniform(-25, 25)]))
    BK, B2 = "#2a2e2a", "#565c4a"
    roe = [lathe("mound", [0, 0, 0], [[.046, .048], [.047, .056], [.036, .064], [.02, .069], [.005, .071]], BK)]
    D = .0056
    for k, (n, R, y) in enumerate([(30, .0445, .0575), (27, .039, .0625), (22, .032, .0665), (17, .0245, .069), (12, .017, .0708), (7, .009, .0718)]):
        roe.append(grp(f"ring{k}", [ball("egg", [0, 0, 0], D, B2 if k % 2 else BK, repeat=rad(n, R))], at=[0, y, 0], rotate=[0, k*7, 0]))
    roe.append(ball("top", [0, .0722, 0], D, B2))
    W = "#efe6d6"
    spoon = [grp("scoop", [E("s", [0, 0, 0], [.034, .012, .022], W), E("in", [0, .007, 0], [.028, .008, .017], W, mode="sub")], at=[.01, .075, -.002], rotate=[0, 0, 14]),
             tube("handle", [[.022, .076, -.002, .0032], [.045, .09, -.006, .0036], [.068, .108, -.01, .0042], [.082, .118, -.012, .0064]], W)]
    on = [ball(f"on{i}", P(x, .0755+(i < 3)*.004, z), D, BK if i % 2 else B2) for i, (x, z) in enumerate([(.008, -.003), (.012, .001), (.007, .002), (.002, -.005), (.001, .002), (.006, .0055), (.012, -.006), (.017, -.001), (.015, .004), (.004, -.002), (.011, .0065), (.019, .002)])]
    return "Caviar on ice in a glass bowl with a mother of pearl spoon", [layer("Glass", "clear_glass", bowl), layer("Ice", "ice", ice), layer("Fish", "fish", roe+on, rough=.1), layer("Shell", "shell", spoon, rough=.2)], TAGS


def snail(i, x, z, a):
    """Escargot shell lying on its side: a coil that widens to a mouth full of parsley butter."""
    C, C2, D, G = "#bf9058", "#a87742", "#4f2f17", "#6f9430"
    def at(t):
        q = 90+t*760; R = .0014+.0148*t**1.2
        return [R*cs(q), .0185-.008*t, R*sn(q)], .0042+.0064*t
    N = 22; pts = [at(k/N) for k in range(N+1)]
    coil = [rod(f"c{k}", a_[0], b_[0], (a_[1]+b_[1])/2, C if (k//2) % 2 else C2, round_=1, blend=0) for k, (a_, b_) in enumerate(zip(pts, pts[1:]))]
    line = []
    for k in range(3, N-4):
        t = k/N
        def g(t):
            p, r = at(t); q = 90+t*760
            return [p[0]-cs(q)*r*.8, p[1]+r*.68, p[2]-sn(q)*r*.8]
        line.append(rod(f"g{k}", g(t), g(t+1/N), .0012+.0005*t, D, round_=1))
    end, r = pts[-1]; q = math.radians(90+760)
    tx, tz = -math.sin(q), math.cos(q)
    m = [end[0]+tx*.0105, end[1]+.0085, end[2]+tz*.0105]
    mouth = [grp("mouth", [torus("rim", [0, 0, 0], r*.9, .0028, "#ecd3a4"), cyl("butter", [0, -.0012, 0], r*.86, .005, "#4f7a1c", round=.3)],
                 at=P(*m), rotate=[0, round(-math.degrees(math.atan2(tz, tx)), 3), -28])]
    return at_(f"snail{i}", coil+line+mouth, x, .027, z, a, tilt=12)

@piece("escargot")
def escargot():
    # terracotta dish 17 cm with two lug handles, six shells in garlic butter
    T, C = "#9c4a22", "#ede0bc"
    dish = [shell("dish", [[.062, 0], [.07, .005], [.083, .022], [.086, .04]], .006, T, floor=.008), torus("lip", [0, .04, 0], .0835, .0038, T)]
    for s in (-1, 1):
        dish.append(grp(f"ear{s}", [rrect("h", .02, .032, .014, .029, .04, T), rrect("g", .007, .018, .006, .01, .07, T, mode="sub", blend=.002)], at=[s*.096, 0, 0]))
    pos = [(0, .002, 0), (-.044, -.022, 40), (.01, -.049, -30), (.049, -.014, 200), (-.032, .038, -10), (.033, .038, 150)]
    butter = grp("butter", [cyl("s", [0, .018, 0], .079, .022, C, round=0), *[ball(f"dimple{i}", [x, .042, z], [.047, .028, .047], C, mode="sub", blend=.006) for i, (x, z, a) in enumerate(pos)]])
    shells = [snail(i, x, z, a*.3) for i, (x, z, a) in enumerate(pos)]
    pools = [E(f"pool{i}", [x, .0288, z], [.05, .0035, .048], "#a8b852", blend=.001) for i, (x, z, a) in enumerate(pos)]
    herbs = pools + [leaflet(f"herb{i}", x, .0292, z, r.uniform(0, 360), "#6d9430", .0065) for i, x, z, q, r in spots(30, .074, .012, 13) if all(math.hypot(x-p[0], z-p[1]) > .024 for p in pos)]
    return "Escargot: six snail shells in garlic butter in a terracotta dish", [glazed(dish), layer("Butter", "butter", [butter], rough=.25), layer("Shell", "shell", shells, rough=.35), layer("Herb", "herb", herbs)], TAGS


def oyster(i, a, R, y, seed):
    """Half shell, hinge toward the middle of the platter, pearly inside, plump meat."""
    r = random.Random(seed); O, I, M = "#bdb6a2", "#f4f1e6", "#c3b291"
    def form(nm, c, sx, sz, h):
        return grp(nm, [E("a", [.006, 0, 0], [.064*sx, h, .046*sz], c), E("b", [-.018, 0, 0], [.036*sx, h*.8, .026*sz], c, blend=.008)])
    out = form("out", O, 1, 1, .026)
    lobes = [E(f"l{k}", [.006+.029*cs(q), r.uniform(-.001, .001), .02*sn(q)], [r.uniform(.012, .018), .009, r.uniform(.012, .018)], O, blend=.003) for k, q in enumerate(range(-140, 160, 33))]
    sh = grp("shell", [out, *lobes, bx("top", -.06, .06, .0035, .05, -.05, .05, O, mode="sub", blend=.001), E("hollow", [.007, .0075, 0], [.053, .018, .036], I, mode="sub", blend=.003)])
    pearl = grp("pearl", [E("p", [.007, .004, 0], [.058, .017, .041], I), E("h", [.007, .0075, 0], [.0525, .018, .0355], I, mode="sub"), bx("top", -.06, .06, .0044, .05, -.05, .05, I, mode="sub")])
    meat = [E("m", [.008, .0012, 0], [.044, .0135, .03], M), E("m2", [-.003, .0022, .003], [.03, .0145, .021], "#e9dfc6", blend=.011), E("fr", [.019, .003, -.005], [.019, .0105, .016], "#7d745c", blend=.003), *[E(f"frill{k}", [.008+.019*cs(q), .004, .0125*sn(q)], [.01, .007, .008], "#8c8268", blend=.003) for k, q in enumerate((40, 90, 140, 200, 250))]]
    x, z = polar(R, a)
    return at_(f"oy{i}", [sh, pearl], x, y, z, -a, roll=6), at_(f"meat{i}", [grp("up", meat, at=[0, .0022, 0])], x, y, z, -a, roll=6)

@piece("oysters_on_ice")
def oysters_on_ice():
    # pewter-grey platter 26 cm, crushed ice, five oysters and a lemon wedge
    T = "#a9aca9"
    dish = [shell("dish", [[.11, 0], [.118, .004], [.128, .018], [.13, .026]], .006, T, floor=.008), torus("lip", [0, .026, 0], .127, .0032, "#8e918e")]
    ice = [cyl("bed", [0, .0155, 0], .119, .017, "#cddfe6", round=0)]
    r = random.Random(3)
    for i, x, z, q, _ in spots(56, .112, .012, 6):
        ice.append(box(f"ice{i}", P(x, .025+r.uniform(-.002, .002), z), P(r.uniform(.015, .022), .012, r.uniform(.015, .022)), ["#e6f3f7", "#d2e6ee", "#f4fafb"][i % 3], round=.25, rotate=[r.uniform(-20, 20), r.uniform(0, 90), r.uniform(-20, 20)]))
    shells, meats = zip(*[oyster(i, a, .072, .042, 40+i) for i, a in enumerate((150, 210, 270, 330, 90))])
    lemon = at_("lemon", [grp("w", [cyl("rind", [0, 0, 0], .031, .022, "#f2c419", axis="z", round=.35), bx("half", -.05, .05, -.05, 0, -.05, .05, "#f2c419", mode="sub")]),
                          grp("pith", [cyl("p", [0, .0006, 0], .0272, .0214, "#fbf3cf", axis="z"), bx("half", -.05, .05, -.05, .0006, -.05, .05, "#fbf3cf", mode="sub")], at=[0, .0006, 0]),
                          grp("pulp", [cyl("p", [0, .0012, 0], .0245, .0226, "#f7da52", axis="z"), bx("half", -.05, .05, -.05, .003, -.05, .05, "#f7da52", mode="sub"),
                                       *[rod(f"v{k}", [0, .003, .0112], [.025*cs(q), .003+.025*sn(q), .0112], .0009, "#fbf3cf") for k, q in enumerate((36, 72, 108, 144))]])], .062, .033, .066, 35, tilt=-28)
    return "Oysters on a bed of ice with a lemon wedge", [layer("Steel", "stainless_steel", dish, rough=.45), layer("Ice", "ice", ice), layer("Shell", "shell", list(shells), rough=.5), layer("Fish", "fish", list(meats), rough=.2), layer("Fruit", "fruit", [lemon], rough=.4)], TAGS


def leg(n, hip, knee, ankle, toe, c, d):
    def m(a, b, t, dy=0): return [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t+dy, a[2]+(b[2]-a[2])*t]
    thigh = tube("thigh", [[*hip, .0085], [*m(hip, knee, .35, .002), .0155], [*m(hip, knee, .72), .0102], [*knee, .006]], c)
    shin = tube("shin", [[*knee, .0058], [*m(knee, ankle, .3, .001), .0102], [*m(knee, ankle, .7), .0048], [*ankle, .0034]], c)
    foot = [rod("foot", ankle, toe, .0032, d, round_=1)]
    for s, e in ((-1, .006), (1, .006)):
        foot.append(rod(f"toe{s}", m(ankle, toe, .55), [toe[0]+s*e, toe[1]-.001, toe[2]-.002], .0022, d, round_=1))
    for q_ in (thigh, shin): q_["blend"] = .003
    return grp(n, [thigh, shin, E("knee", knee, [.013, .012, .013], c, blend=.005), *foot], blend=0)

@piece("frog_legs")
def frog_legs():
    # white plate 21 cm, two fried pairs joined at the hips
    C, D = "#e9b055", "#c4832f"
    def pair(n, dx, dz, a, y):
        h = [0, 0, -.035]
        legs = [leg("l", [-.006, .002, -.032], [-.04, 0, .004], [-.008, -.002, .03], [-.03, -.004, .066], C, D),
                leg("r", [.006, .002, -.032], [.036, .002, -.002], [.012, -.002, .034], [.022, -.004, .072], C, D)]
        hips = [E("hip", [0, .003, -.037], [.034, .024, .028], C), E("back", [0, .009, -.047], [.02, .016, .022], D, blend=.006), *[E(f"crisp{k}", [u, .011, w], [.011, .007, .01], D, blend=.004) for k, (u, w) in enumerate([(-.009, -.031), (.01, -.036)])]]
        return at_(n, hips+legs, dx, y, dz, a)
    legs = [pair("p1", -.038, .01, -30, .025), pair("p2", .036, -.012, 22, .028)]
    herbs = [leaflet(f"herb{i}", x, .0082, z, r.uniform(0, 360), "#5d8a2e", .006) for i, x, z, q, r in spots(16, .072, .02, 30)]
    return "Plate of fried frog legs, two pairs", [glazed(plate(.105), "Porcelain", "porcelain"), layer("Poultry", "poultry", legs, rough=.45), layer("Herb", "herb", herbs)], TAGS


@piece("tv_dinner")
def tv_dinner():
    # foil tray 25 x 20 cm, 3.5 high, three compartments
    A, A2 = "#dde1e6", "#c6cbd1"
    tray = grp("tray", [rrect("outer", .12, .096, .022, 0, .032, A), rrect("flange", .128, .104, .028, .028, .034, A),
                        rrect("inner", .113, .089, .018, .006, .1, A, mode="sub", blend=.002)])
    walls = [rod(f"div{i}", a, b, .0032, A, round_=1) for i, (a, b) in enumerate([([0, .0315, -.092], [0, .0315, -.018]), ([0, .0315, -.018], [-.117, .0315, .03]), ([0, .0315, -.018], [.117, .0315, .03])])]
    fins = [bx(f"fin{i}", -.0022, .0022, .005, .031, -.092, -.018, A) if i == 0 else box(f"fin{i}", [s*.0585, .018, .006], [.1265, .026, .0044], A, rotate=[0, -s*22.3, 0]) for i, s in enumerate((0, -1, 1))]
    crimp = [bx("t", -.0015, .0015, 0, .05, .1, .11, A2, mode="sub", repeat=lin(nx=1, sx=0))]
    ribs = [rod(f"rib{s}{k}", [-.1+k*.0143, .006, s*.0962], [-.1+k*.0143, .029, s*.0962], .0022, A2, round_=1) for s in (-1, 1) for k in range(15)]
    # mashed potato, back left
    swirl = [[-.058+(.03-.028*t/660)*cs(t), .028+.016*t/660, -.05+(.024-.022*t/660)*sn(t)] for t in range(0, 661, 55)]
    mash = grp("mash", [E("m", [-.058, .012, -.05], [.094, .04, .066], "#f4e6b4"), bx("flat", -.2, .2, .004, .1, -.2, .2, "#f4e6b4", mode="intersect"),
                        bent("swirl", swirl, .007, "#f4e6b4", f=.01, seg=2, blend=.008)])
    peas = [E("bed", [.058, .012, -.052], [.092, .022, .06], "#4f8a22")]
    r = random.Random(4)
    for iz in range(5):
        for ix in range(8):
            x = .014+ix*.0128+(iz % 2)*.006+r.uniform(-.001, .001); z = -.08+iz*.0122
            if z > -.02+abs(x)*-.0+.0 or (z > -.034 and x < .04) or (z > -.022 and x < .07): continue
            peas.append(ball(f"pea{ix}_{iz}", P(x, .022+r.uniform(-.002, .002)+.004*(iz in (1, 2, 3)), z), .0128, ["#6aab2c", "#5c9a26", "#7aba38"][(ix+iz) % 3]))
    corn = [E("cbed", [.046, .011, .05], [.108, .022, .066], "#dca21c")]
    for iz in range(6):
        for ix in range(8):
            x = .014+ix*.0128+(iz % 2)*.006+r.uniform(-.001, .001); z = .008+iz*.0128+r.uniform(-.001, .001)
            if x > .108 or z > .08 or z < .41*x-.014+.012: continue
            corn.append(E(f"k{ix}_{iz}", [x, .021+r.uniform(-.001, .002), z], [.0128, .0125, .0115], ["#f6c822", "#eeb51a", "#fbd43c"][(ix+2*iz) % 3]))
    gravy = grp("sauce", [E("g", [-.05, .008, .046], [.12, .018, .078], "#8a4416"), E("g2", [-.02, .009, .03], [.052, .016, .042], "#8a4416", blend=.01), bx("flat", -.2, .2, .004, .1, -.2, .2, "#8a4416", mode="intersect")])
    steak = at_("steak", [grp("s", [E("a", [-.008, 0, 0], [.07, .026, .048], "#6c3514"), E("b", [.014, 0, -.003], [.06, .024, .042], "#6c3514", blend=.012),
                                    *[rod(f"g{k}", [-.028+k*.017, .0135, -.028], [-.012+k*.017, .0135, .026], .0026, "#3f1c08", round_=1, mode="sub", blend=.002) for k in range(3)]])], -.05, .022, .05, 18)
    return "TV dinner: foil tray with mashed potato, peas, a steak in gravy and sweet corn", [layer("Aluminium", "aluminium", [tray, *fins, *walls, *ribs]),
        layer("Vegetable", "vegetable", [mash, *peas, *corn], rough=.45), layer("Beef", "beef", [gravy, steak], rough=.3)], TAGS


@piece("canned_food")
def canned_food():
    # tin can 7.6 cm across, 11 cm high, lid bent up at the back, tomatoes inside
    S_, D, G = "#b9bcbb", "#989c9c", "#c9b98a"
    R, H = .038, .108
    can = [grp("can", [cyl("wall", [0, H/2, 0], R, H, S_, round=0), cyl("in", [0, H/2+.006, 0], R-.0014, H, S_, mode="sub", round=0)])]
    can += [torus("rim0", [0, .0022, 0], R, .0022, D), torus("rim1", [0, H-.0018, 0], R, .002, D)]
    can += [torus(f"rib{i}", [0, .024+i*.0085, 0], R-.0002, .0016, S_) for i in range(8)]
    red = [cyl("juice", [0, .052, 0], R-.001, .096, "#a81c10", round=0)]
    cols = ["#d92a18", "#e8391f", "#c42112"]
    for i, (x, z, y, a) in enumerate([(-.018, .012, .099, 20), (.012, .018, .101, -30), (.02, -.008, .1, 70), (-.002, -.018, .102, 10), (-.022, -.012, .097, -60), (.0, .001, .106, 45)]):
        red.append(at_(f"tom{i}", [E("t", [0, .004, 0], [.03, .022, .022], cols[i % 3]), E("tip", [.01, .001, 0], [.015, .015, .015], cols[i % 3], blend=.005)], x, y+.001, z, a, tilt=14 if i % 2 else -10, roll=8))
    px, py, pz = .006, H, -R+.001
    lid = [grp("lid", [cyl("disc", [0, R, 0], R-.001, .0022, G, axis="z", round=0), torus("edge", [0, R, 0], R-.002, .0018, "#b3a272", axis="z"),
                       torus("r1", [0, R, .0012], R-.009, .0011, "#d8cb9e", axis="z"), torus("r2", [0, R, .0012], .012, .001, "#d8cb9e", axis="z")], at=P(.0, H+.0015, -R+.001), rotate=[-12, 0, 0])]
    return "Open tin can of tomatoes, its lid bent up", [layer("Steel", "steel", can, rough=.35, finish="plated"), layer("Steel_lid", "steel", lid, rough=.35, finish="plated"), layer("Vegetable", "vegetable", red, rough=.2)], \
        {**TAGS, "parts": {"lid": part(["Steel_lid"], "hinge", [0, H+.0015, -R+.001], [1, 0, 0])}}


@piece("crab_cake")
def crab_cake():
    # plate 22 cm, one cake 11 cm across and 3.5 thick
    Y, Br, Dk = "#e2b65c", "#b86a1e", "#8a4612"
    r = random.Random(12)
    side = [cyl("body", [0, .024, 0], .052, .031, Y, round=.6)]
    for i in range(26):
        q = i*360/26
        side.append(E(f"lump{i}", [.05*cs(q), .022+r.uniform(-.008, .006), .05*sn(q)], [.014, r.uniform(.012, .018), .014], ["#e2b65c", "#eccb78", "#d29c44"][i % 3], blend=.0035))
    top = [cyl("crust", [0, .0385, 0], .048, .008, Br, round=.9, blend=.002)]
    for i, x, z, q, r2 in spots(34, .045, .012, 7):
        top.append(E(f"c{i}", [x, .0405+.0025*(1-q*q)+r2.uniform(-.0008, .001), z], [r2.uniform(.01, .017), .0055, r2.uniform(.009, .014)], [Br, "#c98028", Dk, "#d8973a", Br][i % 5], blend=.0022))
    herbs = [leaflet(f"herb{i}", x, .0462, z, i*71, "#4e8426", .009) for i, (x, z) in enumerate([(-.006, .002), (.006, -.006), (.004, .009), (-.012, -.008), (.014, .004), (-.001, -.002)])]
    herbs += [leaflet(f"crumb{i}", x, .0082, z, i*83, "#4e8426", .007) for i, (x, z) in enumerate([(-.072, .025), (-.064, .038), (.058, .045), (.072, .012), (.066, .032), (.078, -.02)])]
    return "Crab cake with a crisp golden crust on a plate, with parsley", [glazed(plate(.11), "Porcelain", "porcelain"), layer("Fish", "fish", side+top, rough=.6), layer("Herb", "herb", herbs)], TAGS


def tender(n, L, seed):
    """Breaded strip along x, lumpy with sharp crumb."""
    r = random.Random(seed); cols = ["#eca840", "#f4b752", "#e29834"]
    pts = [[-L/2, 0, .002, .008], [-L*.2, .001, -.004, .0145], [L*.18, 0, .002, .016], [L*.45, -.001, .004, .011]]
    k = [tube("core", pts, "#e9a13a")]
    for i in range(42):
        x = -L*.48+L*.94*((i+.5)/42); q = i*137.5 % 360; q = q if q < 200 or q > 340 else q-160
        t = max(0, min(.999, (x+L/2)/(L*.95)))*3; j = int(t); a, b = pts[j], pts[j+1]; f = t-j
        rr = a[3]+(b[3]-a[3])*f; zz = a[2]+(b[2]-a[2])*f
        s = r.uniform(.0075, .01)
        k.append(box(f"cr{i}", P(x, rr*.82*sn(q), zz+rr*.86*cs(q)), P(s, s*.7, s*.85), cols[i % 3], round=.3, rotate=[r.uniform(0, 90), r.uniform(0, 90), r.uniform(0, 90)], blend=.0024))
    return grp(n, k)

@piece("chicken_tenders")
def chicken_tenders():
    # plate 22 cm, four crumbed strips piled
    put = [(-.022, .024, -.038, 14, 0, .1), (.044, .024, .002, 80, 0, .09), (-.028, .025, .036, -10, 0, .09), (-.004, .049, .004, 50, 12, .12)]
    strips = [at_(f"t{i}", [tender("s", L, 60+i)], x, y, z, a, roll=tl) for i, (x, y, z, a, tl, L) in enumerate(put)]
    crumbs = [box(f"crumb{i}", [x, .0088, z], [.0055, .004, .0045], "#c9761c", round=.1, rotate=[0, i*40, 0]) for i, (x, z) in enumerate([(.066, .038), (.074, .022), (.05, .06), (-.075, -.022)])]
    return "Plate of crispy chicken tenders", [glazed(plate(.11, "#e6dfd2"), "Porcelain", "porcelain"), layer("Poultry", "poultry", strips+crumbs, rough=.65)], TAGS


@piece("sandwich_toast_ham_and_cheese")
def sandwich_toast_ham_and_cheese():
    # two toasted triangles, 11 cm sides, stacked on a plate
    CR, TO, IN, HAM, CH = "#b96f24", "#d9902e", "#eec478", "#eb9c98", "#f7bd2a"
    def tri(n, y0, y1, c, g=0.0, soft=.004):
        # right isoceles triangle seen from above: corners (-.055,.03), (.055,.03), (0,-.033)
        pts = [(-.067-g*2, -.03-g), (.067+g*2, -.03-g), (0, .046+g*1.6)]
        h = (y1-y0)/2
        return grp(n, [poly("p", pts, -h, h, c, soft=soft)], at=P(0, (y0+y1)/2, 0), rotate=[-90, 0, 0])
    def half(n, seed):
        r = random.Random(seed)
        br, ham, ch = [], [], []
        br += [tri("b0", 0, .0095, CR, 0), tri("b0i", .0012, .0083, IN, .0008), tri("b1", .0205, .0305, TO, 0), tri("b1i", .0216, .029, IN, .0008)]
        br += [tri("toast", .0292, .0316, "#e8a840", -.0045, .002)]
        br += [E(f"spot{i}", [x, .0309, z], [w, .0022, w*.75], ["#d58a2a", "#cd8024", "#dc942f"][i % 3], blend=.0018) for i, (x, z, w) in enumerate([(-.022, .012, .024), (.012, .008, .03), (.0, -.012, .018), (.03, .018, .016), (-.004, .022, .018)])]
        ham += [tri("h", .009, .0155, HAM, .001, .002)]
        ham += [E(f"hw{i}", [x, .0128+r.uniform(-.0015, .0015), .03+r.uniform(-.001, .002)], [.03, .0058, .016], HAM, blend=.003) for i, x in enumerate((-.036, -.008, .024, .042))]
        ch += [tri("c", .0148, .0212, CH, .0015, .002)]
        ch += [grp("drip", [E("d1", [.008, .0165, .032], [.038, .006, .016], CH), E("d2", [.008, .0115, .0368], [.018, .014, .0065], CH, blend=.006), E("d3", [-.034, .0162, .031], [.02, .006, .012], CH, blend=.004)])]
        return br, ham, ch
    a, b = half("a", 1), half("b", 2)
    Br, Hm, Ch = [], [], []
    for n, (h, x, y, z, ang, tl) in enumerate([(a, -.002, .0085, .004, 14, 0), (b, .006, .0405, -.006, -16, 3)]):
        for L, shapes in zip((Br, Hm, Ch), h): L.append(at_(f"half{n}", shapes, x, y, z, ang, tilt=tl))
    return "Toasted ham and cheese sandwich cut in two triangles on a plate", [glazed(plate(.098), "Porcelain", "porcelain"), layer("Bread", "bread", Br, rough=.7), layer("Pork", "pork", Hm, rough=.5), layer("Cheese", "cheese", Ch, rough=.35)], TAGS


@piece("peach_cobbler")
def peach_cobbler():
    # ribbed ramekin 13 cm, 7 high
    C, O = "#eee8da", "#d79a55"
    pot = [shell("pot", [[.049, 0], [.054, .006], [.063, .064]], .006, C, floor=.009), torus("lip", [0, .064, 0], .061, .0042, C)]
    ribs = [rod(f"rib{i}", [.0535*cs(q), .007, .0535*sn(q)], [.0614*cs(q), .052, .0614*sn(q)], .0026, C, round_=1) for i, q in enumerate(range(0, 360, 10))]
    foot = [grp("band", [lathe("b", [0, 0, 0], [[.0498, 0], [.0548, .006], [.0572, .019]], O), lathe("h", [0, 0, 0], [[.046, .006], [.05, .03]], O, mode="sub")])]
    fill = [lathe("syrup", [0, 0, 0], [[.046, .008], [.056, .045], [.0568, .06], [.035, .0645], [.008, .066]], "#dd7a30")]
    def peach(n, x, y, z, a, tl):
        sl = [grp("s", [E("m", [0, 0, 0], [.042, .016, .023], "#fbae14"), E("cut", [0, -.001, -.017], [.036, .04, .019], "#fbae14", mode="sub", blend=.004)])]
        return at_(n, sl, x, y, z, a, tilt=tl)
    fruit = [peach(f"peach{i}", x, y-.0015, z, a, tl*.6) for i, (x, y, z, a, tl) in enumerate([(-.026, .065, .018, 30, 8), (.008, .067, .032, -15, -6), (.03, .065, .004, -100, 10), (.004, .068, -.004, 20, -12), (-.016, .065, -.03, 150, 8), (-.036, .063, -.008, 80, -8), (.022, .064, -.03, 200, 10)])]
    biscuit = []
    for k, (x, z, s) in enumerate([(-.004, .012, .024), (.028, .028, .017), (-.038, .022, .016), (.012, -.022, .022), (-.022, -.012, .019), (.041, -.016, .015), (-.006, -.043, .016)]):
        r = random.Random(k+2)
        biscuit.append(grp(f"lump{k}", [E("a", [x, .064, z], [s*1.1, s*.42, s], "#eab462"), *[E(f"b{i}", [x+r.uniform(-.35, .35)*s, .065+r.uniform(0, .14)*s, z+r.uniform(-.35, .35)*s], [s*.55, s*.34, s*.55], ["#f0c272", "#d9943c", "#f3cd85"][i], blend=.0035) for i in range(3)]]))
    return "Peach cobbler in a ribbed ramekin: peach slices and golden biscuit lumps in syrup", [glazed(pot+ribs+foot), layer("Fruit", "fruit", fill+fruit, rough=.2), layer("Dough", "dough", biscuit, rough=.6)], TAGS


@piece("rice_pudding")
def rice_pudding():
    # glass tumbler 9 cm across, 6.5 high, filled, cinnamon on top
    G, C = "#e6e2d0", "#f1e8cf"
    glass = [shell("glass", [[.039, 0], [.042, .004], [.047, .064]], .0035, G, floor=.008), torus("lip", [0, .064, 0], .0455, .0022, G)]
    body = [lathe("pud", [0, 0, 0], [[.037, .0075], [.0425, .052], [.042, .057], [.026, .065], [.006, .069]], C)]
    for i, x, z, q, r in spots(70, .0375, .006, 17):
        body.append(at_(f"rice{i}", [E("r", [0, 0, 0], [.0095, .0056, .0066], ["#f6efda", "#f2e9ce", "#faf5e6"][i % 3], blend=.0055)], x, .0575+.0125*(1-q*q)+r.uniform(-.001, .001), z, r.uniform(0, 180), tilt=r.uniform(-20, 20)))
    cin = []
    for i, x, z, q, r in spots(26, .022, .007, 33):
        y = .0575+.0125*(1-(math.hypot(x, z)/.037)**2)+.0024
        cin.append(E(f"cin{i}", [x, y, z], [r.uniform(.004, .0095), .0016, r.uniform(.0035, .0075)], ["#c4884a", "#cf9a5c", "#b5763a"][i % 3], blend=.0008))
    return "Glass of rice pudding with cinnamon on top", [layer("Glass", "clear_glass", glass), layer("Rice", "rice", body, rough=.45), layer("Spice", "spice", cin, rough=.8)], TAGS


run(__file__)
