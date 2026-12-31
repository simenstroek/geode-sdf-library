"""Grow sheet 34, rows 3-4: stews and hot dishes, takeout noodles, seven pies, a pie slice, a cake slice and a chocolate cake."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KIT = {"mount": "surface", "setting": ["kitchen"]}


def E(n, at, size, c, rot=None, **k):
    return ball(n, P(*at), P(*size), c, **(dict(rotate=rot) if rot else {}), **k)
def at_(n, shapes, x, y, z, a=0, tilt=0, roll=0, **k):
    if tilt or roll: shapes = [grp(n + "_t", shapes, rotate=[tilt, 0, roll])]
    return grp(n, shapes, at=P(x, y, z), rotate=[0, a, 0], **k)
def around(n, count, R, y, make, a0=0.0):
    """count copies on a circle; in each copy local +x points outward."""
    out = []
    for i in range(count):
        q = a0 + 360*i/count
        out.append(at_(f"{n}{i}", make(i), R*cs(q), y, R*sn(q), -q))
    return out


# ---------------------------------------------------------------- pies
CRUST, EDGE = "#e2a552", "#d18b37"


def dish(c, flutes=None, lip=True):
    k = [shell("dish", [[.082, 0], [.089, .004], [.113, .034], [.118, .039]], .006, c, floor=.008)]
    if lip: k.append(torus("lip", [0, .037, 0], .117, .0036, c))
    if flutes:
        k += around("flute", 40, 0, 0, lambda i: [rod("r", [.0885, .005, 0], [.1145, .033, 0], .0028, flutes, round_=1)])
    return k


def rim(c=CRUST, e=EDGE, n=24):
    """Pastry edge: a ring on the dish's lip, crimped into scallops."""
    k = [shell("case", [[.08, .007], [.088, .010], [.111, .038], [.114, .044]], .008, c, floor=.006), torus("roll", [0, .044, 0], .108, .0085, c)]
    k += around("crimp", n, .1095, .047, lambda i: [E("b", [0, 0, 0], [.028, .017, .02], e, rot=[0, 38, 0], blend=.008)])
    return grp("rim", k, blend=.003)


def filling(c, top=.046, edge=None):
    return lathe("filling", [0, 0, 0], [[.075, .008], [.091, .013], [.104, top-.007], [.0995, top-.002], [.06, top-.0005], [.002, top]], edge or c)


def lattice(n_, pitch, w, y, c, c2, yaw=40, R=.104):
    """Woven strips: all strips lie flat; at each crossing a raised patch of the strip that goes over."""
    k = []; xs = [(i-(n_-1)/2)*pitch for i in range(n_)]
    for i, p in enumerate(xs):
        L = math.sqrt(max(R*R-p*p, 0))*2
        k.append(bx(f"ex{i}", -L/2, L/2, y-.004, y+.0025, p-w/2, p+w/2, c, round=.35))
        k.append(bx(f"ez{i}", p-w/2, p+w/2, y-.004, y+.002, -L/2, L/2, c2, round=.35))
    for i, x in enumerate(xs):
        for j, z in enumerate(xs):
            if math.hypot(x, z) > R-.008: continue
            sx, sz = (w*2.1, w) if (i+j) % 2 == 0 else (w, w*2.1)
            k.append(E(f"over{i}_{j}", [x, y+.0022, z], [sx*1.05, .0105, sz*1.05], c if (i+j) % 2 == 0 else c2, blend=.0025))
    return grp("lattice", k, rotate=[0, yaw, 0])


def pie(about, dcol, fill, crust_extra, layers=(), dmat="ceramic", flutes=None, ftop=.044, rimc=(CRUST, EDGE), fillmat="fruit", frough=.3):
    ls = [layer("Ceramic" if dmat == "ceramic" else "Glass" if dmat == "clear_glass" else "Aluminium", dmat, dish(dcol, flutes), finish="glazed" if dmat == "ceramic" else None),
          layer("Bread", "bread", [rim(*rimc), *crust_extra], rough=.6),
          layer("Fruit_filling" if fillmat == "fruit" else "Vegetable_filling" if fillmat == "vegetable" else "Food_filling", fillmat, fill, rough=frough), *layers]
    return about, ls, dict(KIT)


@piece("apple_pie")
def apple_pie():
    # 24 cm dish, 6 cm high: wide woven lattice over amber apple chunks
    r = random.Random(3); ch = [filling("#9c4f10", .040)]
    for i in range(34):
        q, d = r.uniform(0, 6.28), .09*math.sqrt(r.random())
        ch.append(box(f"apple{i}", P(d*math.cos(q), .039, d*math.sin(q)), [.019, .008, .014], "#d98a24", round=.6, rotate=[0, r.uniform(0, 180), 0], blend=.002))
    return pie("Apple pie: crimped crust and a woven lattice over apple chunks, in a fluted white dish", "#eeeae2", ch, [lattice(4, .048, .025, .0495, "#f2c470", "#e0a046")], flutes="#eeeae2")


@piece("cherry_pie")
def cherry_pie():
    # 24 cm: narrow lattice over dark red filling, whole cherries showing
    r = random.Random(7); ch = [filling("#94121f", .043)]
    xs = [(i-2)*.037 for i in range(5)]; mids = [(a+b)/2 for a, b in zip(xs, xs[1:])] + [-.092, .092]
    k = 0
    for x in mids:
        for z in mids:
            if math.hypot(x, z) > .097: continue
            px, pz = x*cs(40)+z*sn(40), -x*sn(40)+z*cs(40)
            for dx, dz in ((-.004, -.003), (.0055, .004)):
                ch.append(ball(f"cherry{k}", P(px+dx, .0435, pz+dz), .0135, ("#c2172b", "#ab1024")[k % 2])); k += 1
    return pie("Cherry pie: narrow woven lattice with glossy cherries in the gaps", "#e9dcc6", ch, [lattice(5, .037, .0155, .0505, "#eebd69", "#e8b25c")], frough=.15, ftop=.043)


@piece("blueberry_pie")
def blueberry_pie():
    # 24 cm: round top crust with six slits, a ring of berries between it and the crimped edge; metal tin
    top = [lathe("lid", [0, 0, 0], [[.082, .038], [.087, .046], [.078, .054], [.05, .060], [.003, .063]], "#e9b864")]
    top += around("scallop", 16, .083, .047, lambda i: [E("s", [0, 0, 0], [.018, .010, .030], "#e9b864", blend=.005)])
    top += around("slit", 6, .029, .061, lambda i: [E("cut", [0, 0, 0], [.026, .022, .0062], "#3c2158", mode="sub", blend=.002)], a0=10)
    top.append(ball("hole", [0, .063, 0], .009, "#3c2158", mode="sub", blend=.002))
    berries = [filling("#38194f", .047)]
    berries += around("berry", 24, .096, .047, lambda i: [ball("b", [0, .001*(i % 2), 0], .0155, ("#31347a", "#262660")[i % 2]), ball("eye", [0, .0085+.001*(i % 2), 0], .0055, "#15133a", mode="sub", blend=.001)])
    berries += around("berry_in", 12, .083, .047, lambda i: [ball("b", [0, 0, 0], .0135, "#3b3f8c")], a0=15)
    return pie("Blueberry pie: top crust with a star of slits and a ring of berries, in a metal tin", "#a9adb1", berries, [grp("top", top)], dmat="aluminium", frough=.25)


@piece("pumpkin_pie")
def pumpkin_pie():
    # 24 cm: smooth orange custard with a swirl, piped whipped cream in the middle
    sw = [[r*cs(q), .0455, r*sn(q)] for q, r in ((t, .030+.052*t/620) for t in range(0, 621, 24))]
    fill = [filling("#d9741a", .046), bent("swirl", sw, .0017, "#e58a2a", f=.01, seg=2, mode="seam", blend=.0018)]
    cream = [lathe("cream", [0, .044, 0], [[.034, 0], [.04, .007], [.03, .012], [.022, .013], [.024, .018], [.012, .021], [.009, .025], [.002, .030]], "#fdf6e6"),
             spl("curl", [[0, .072, 0, .007], [.006, .078, .002, .0055], [.015, .079, .004, .005]], "#fdf6e6", blend=.006)]
    return pie("Pumpkin pie: smooth orange filling with a swirl and a rosette of cream", "#f1e6cf", fill, [], [layer("Food_cream", "cheese", [grp("rosette", cream)], rough=.45)], fillmat="vegetable", frough=.4)


def dollop(n, c, tip, d, h, lean=0):
    """Pointed peak of meringue or piped cream: a swelling foot drawn up into a bent tip."""
    k = [lathe("foot", [0, 0, 0], [[d*.44, 0], [d*.55, h*.2], [d*.42, h*.46], [d*.22, h*.68], [d*.09, h*.86]], c)]
    k.append(rod("tip", [0, h*.78, 0], [lean*d*1.2, h*1.0, 0], d*.075, tip, round_=1, blend=d*.12))
    return grp(n, k)


@piece("lemon_meringue_pie")
def lemon_meringue_pie():
    # 24 cm, 10 cm high at the crown: yellow curd under a mound of browned meringue peaks, glass dish
    W, T = "#fdf8ea", "#e3ae66"
    mound = [lathe("mound", [0, 0, 0], [[.094, .040], [.096, .047], [.08, .060], [.05, .071], [.003, .077]], W)]
    mound.append(dollop("crown", W, T, .06, .042, .12) | {"at": [0, .066, 0]})
    mound += around("inner", 6, .033, .062, lambda i: [dollop("p", W, T, .048, .032, .3) | {"rotate": [0, 0, -20]}])
    mound += around("mid", 11, .058, .052, lambda i: [dollop("p", W, T, .046, .03, .25) | {"rotate": [0, 0, -30]}], a0=14)
    mound += around("outer", 16, .079, .042, lambda i: [dollop("p", W, T, .042, .027, .2) | {"rotate": [0, 0, -35]}])
    return pie("Lemon meringue pie: a mound of peaked meringue with browned tips over yellow curd", "#dfe4dc", [filling("#f2c531", .046)], [],
               [layer("Sugar_meringue", "sugar", mound, rough=.6)], dmat="clear_glass")


def pecan(n, s=1.0):
    """One pecan half lying along x: plump oval, a deep middle furrow and two side folds."""
    c, d = "#b4641f", "#5c2a0a"
    k = [E("nut", [0, 0, 0], [.033*s, .011*s, .0165*s], c),
         rod("mid", [-.019*s, .0062*s, 0], [.019*s, .0062*s, 0], .0016*s, d, round_=1, mode="sub", blend=.0012*s),
         rod("s1", [-.012*s, .0053*s, .0047*s], [.012*s, .0053*s, .0047*s], .0009*s, d, round_=1, mode="sub", blend=.0008*s),
         rod("s2", [-.012*s, .0053*s, -.0047*s], [.012*s, .0053*s, -.0047*s], .0009*s, d, round_=1, mode="sub", blend=.0008*s)]
    return grp(n, k)


@piece("pecan_pie")
def pecan_pie():
    # 24 cm: pecan halves laid in rings on a glossy brown filling, glass dish
    nuts = around("outer", 16, .076, .05, lambda i: [pecan("p", 1.25)])
    nuts += around("mid", 9, .043, .052, lambda i: [pecan("p", 1.1)], a0=12)
    nuts += around("centre", 6, .015, .054, lambda i: [pecan("p", .9)])
    return pie("Pecan pie: pecan halves laid in rings on a glossy brown filling", "#d8c8b4", [filling("#6e300c", .047)], [],
               [layer("Food_pecans", "vegetable", nuts, rough=.4)], dmat="clear_glass", fillmat="sugar", frough=.15)


def star(n, d, c="#fdf8ea", g="#ece3cc"):
    """Piped rosette of cream, d across."""
    k = [lathe("body", [0, 0, 0], [[d*.46, 0], [d*.54, d*.18], [d*.42, d*.38], [d*.33, d*.46], [d*.22, d*.6], [d*.06, d*.68]], c)]
    k += [rod(f"g{i}", P(d*.57*cs(60*i), d*.14, d*.57*sn(60*i)), P(d*.09*cs(60*i+80), d*.72, d*.09*sn(60*i+80)), d*.048, g, round_=1, mode="sub", blend=d*.08) for i in range(6)]
    return grp(n, k)


def lime_slice(n, x, y, z, a, tilt):
    R = .022
    k = [cyl("rind", [0, 0, 0], R, .0065, "#3f8f24", round=.4), cyl("pith", [0, 0, 0], R-.0024, .0076, "#eef6cf", round=.2), cyl("flesh", [0, 0, 0], R-.0045, .0086, "#a9d23c", round=.2)]
    k += [rod(f"seg{i}", [0, .0043, 0], P((R-.004)*cs(45*i+20), .0043, (R-.004)*sn(45*i+20)), .0009, "#eef6cf", round_=1) for i in range(8)]
    return at_(n, k, x, y, z, a, tilt=tilt)


@piece("key_lime_pie")
def key_lime_pie():
    # 24 cm: pale green filling, a ring of piped cream, three lime slices in the middle
    cream = around("rosette", 18, .082, .043, lambda i: [star("s", .032)])
    cream.append(star("centre", .038) | {"at": [0, .043, 0]})
    limes = [lime_slice("lime1", 0, .058, .021, 0, 30), lime_slice("lime2", .022, .056, -.012, 120, 30), lime_slice("lime3", -.022, .056, -.012, 240, 30)]
    return pie("Key lime pie: pale green filling, a ring of piped cream and lime slices", "#d6ded2", [filling("#c3dc72", .046)], [],
               [layer("Food_cream", "cheese", cream, rough=.45), layer("Fruit_lime", "fruit", limes, rough=.3)], dmat="clear_glass", fillmat="cheese", frough=.3)


# ---------------------------------------------------------------- slices
def sector(n, R, y0, y1, ang, c, inset=0.0, round_=.0, x0=None):
    """Wedge of a round: tip on the left (x = -.058), front cut face facing +z, curved rind to +x."""
    zf = .11*sn(ang)/2; x0 = -.058 if x0 is None else x0; B = .4
    return grp(n, [cyl("round", [x0, (y0+y1)/2, zf], R, y1-y0, c, round=round_),
                   bx("front", -B, B, y0-.02, y1+.02, zf-B, zf-inset, c, mode="intersect", blend=.0012),
                   box("back", P(x0 + B/2*sn(ang), (y0+y1)/2, zf + B/2*cs(ang) + inset/cs(ang)), [B, y1-y0+.04, B], c, rotate=[0, ang, 0], mode="intersect", blend=.0012)])


def plate(R, c="#f1eee6", lip="#cdb998"):
    return [lathe("plate", [0, 0, 0], [[R*.66, 0], [R*.72, .004], [R*.94, .009], [R, .014]], c), lathe("well", [0, 0, 0], [[R*.68, .0075], [R*.86, .012], [R*.955, .019]], c, mode="sub"),
            torus("lip", [0, .0136, 0], R-.0014, .0018, lip)]


@piece("slice_of_pie")
def slice_of_pie():
    # wedge 11.5 cm long, 5 cm high on an 18 cm plate: apple chunks bulge from the cut, thick crimped edge
    A = 48; zf = .11*sn(A)/2; x0 = -.058; y = .0075
    crust = [sector("base", .112, y, y+.01, A, CRUST),
             grp("lid", [sector("top", .112, y+.036, y+.046, A, "#e9b056", round_=.1),
                         box("slit1", P(.004, y+.046, -.001), [.028, .008, .0042], "#a8651f", rotate=[0, 62, 0], round=.6, mode="sub", blend=.002),
                         box("slit2", P(.024, y+.046, .004), [.022, .008, .0042], "#a8651f", rotate=[0, -40, 0], round=.6, mode="sub", blend=.002)])]
    for i in range(5):
        q = 4 + i*(A-8)/4
        crust.append(E(f"edge{i}", [x0 + .113*cs(q), y+.044 + .002*(i % 2), zf - .113*sn(q)], [.02, .022, .023], EDGE, rot=[0, q+30, 0], blend=.006))
    crust.append(grp("back_wall", [cyl("o", [x0, y+.024, zf], .116, .04, CRUST, round=.1), cyl("i", [x0, y+.024, zf], .106, .06, CRUST, mode="sub"),
                                   bx("f", -.3, .3, -.02, .1, -.3, zf-.001, CRUST, mode="intersect"),
                                   box("b", P(x0 + .2*sn(A), y+.024, zf + .2*cs(A)), [.4, .1, .4], CRUST, rotate=[0, A, 0], mode="intersect")]))
    fill = [sector("jam", .108, y+.008, y+.038, A, "#c4631f", inset=.005)]
    r = random.Random(11)
    for i in range(13):
        x = -.024 + .068*(i % 7)/6 + r.uniform(-.003, .003); yy = y+.016 + (.013 if i >= 7 else 0) + r.uniform(-.002, .002)
        if i >= 7: x += .005
        fill.append(box(f"chunk{i}", P(x, yy, zf-.0055), [.015, .012, .013], ("#f2b640", "#e08a26", "#f7c85c")[i % 3], round=.8, rotate=[r.uniform(-20, 20), r.uniform(-25, 25), r.uniform(-30, 30)]))
    for i, (x, z, s) in enumerate(((.012, zf+.008, .014), (-.008, zf+.006, .010), (.036, zf+.009, .012))):
        fill.append(box(f"drop{i}", P(x, y+.002+s*.3, z), [s, s*.8, s*.9], "#efb040", round=.6, rotate=[0, 30*i+15, 8]))
    fill.append(sector("seat", .108, y+.002, y+.01, A, "#c4631f", inset=.006))
    return "Slice of apple pie on a plate: flaky top crust, chunky filling, crimped edge", [layer("Ceramic", "ceramic", plate(.09), finish="glazed"), layer("Bread", "bread", crust, rough=.6),
        layer("Fruit_filling", "fruit", fill, rough=.25)], dict(KIT)


@piece("slice_of_cake")
def slice_of_cake():
    # wedge 11 cm long, 10 cm high on a 19 cm plate: three sponge layers, cream between, iced top and back, two rosettes
    A = 42; zf = .11*sn(A)/2; x0 = -.058; y = .0075; S_, I = "#a4672f", "#f8efd8"
    sponge, ice = [], []
    h = .0235
    for i in range(3):
        y0 = y + i*(h+.0075)
        sponge.append(sector(f"sponge{i}", .11, y0, y0+h, A, S_, inset=.0008))
        if i < 2: ice.append(sector(f"fill{i}", .1108, y0+h-.0005, y0+h+.008, A, I))
    top = y + 3*h + 2*.0075
    ice.append(sector("icing", .1145, top-.0005, top+.012, A, I, round_=.12))
    ice.append(grp("back_ice", [cyl("o", [x0, (y+top)/2, zf], .1145, top-y+.004, I, round=.05), cyl("i", [x0, (y+top)/2, zf], .108, .3, I, mode="sub"),
                                bx("f", -.3, .3, -.02, .2, -.3, zf+.0006, I, mode="intersect"),
                                box("b", P(x0 + .2*sn(A), .06, zf + .2*cs(A)), [.4, .2, .4], I, rotate=[0, A, 0], mode="intersect")]))
    for i, (d, q) in enumerate(((.092, 12), (.092, 30))):
        ice.append(star(f"rosette{i}", .027, "#fdf6e6", "#eadfc4") | {"at": P(x0 + d*cs(q), top+.0105, zf - d*sn(q))})
    return "Slice of layer cake on a plate: three sponge layers, cream filling, iced top with two rosettes", [layer("Ceramic", "ceramic", plate(.095), finish="glazed"),
        layer("Bread_sponge", "bread", sponge, rough=.8), layer("Food_icing", "cheese", ice, rough=.45)], dict(KIT)


@piece("chocolate_cake")
def chocolate_cake():
    # 20 cm round, 10 cm high on a white stand plate: swirled top, shell border above and below
    C, D, H = "#804326", "#6b351d", "#96552f"
    stand = [lathe("plate", [0, 0, 0], [[.085, 0], [.095, .004], [.124, .007], [.127, .013], [.122, .016]], "#f0ede6")]
    body = [cyl("cake", [0, .062, 0], .1, .095, C, round=.07)]
    sw = [[r*cs(q), .1095, r*sn(q)] for q, r in ((t, .008+.055*t/560) for t in range(0, 561, 40))]
    body.append(bent("swirl", sw, .0028, H, f=.012, seg=2, blend=.004))
    top = around("shell", 26, .087, .111, lambda i: [E("head", [0, .001, .004], [.02, .016, .017], H, rot=[0, -35, 0]), E("tail", [-.003, -.002, -.009], [.01, .009, .016], H, rot=[0, 30, 0], blend=.007)])
    low = around("bead", 34, .1005, .022, lambda i: [ball("b", [0, 0, 0], .0155, D)])
    return "Chocolate cake: smooth frosting with a swirl and piped shell borders on a white plate", [layer("Ceramic", "ceramic", stand, finish="glazed"),
        layer("Chocolate", "chocolate", body + top + low, rough=.35)], dict(KIT)


# ---------------------------------------------------------------- hot dishes
@piece("ratatouille")
def ratatouille():
    # oven dish 26 cm (32 with handles), 7 cm high: overlapping courgette, tomato, squash slices in rings
    C, B = "#e4d3b4", "#a86f44"
    d = [shell("dish", [[.103, 0], [.113, .006], [.128, .03], [.133, .058]], .009, C, floor=.012), torus("lip", [0, .058, 0], .129, .006, B),
         grp("ears", [torus("ring", [.14, .05, 0], .024, .0075, C), bx("keep", .13, .2, 0, .1, -.04, .04, C, mode="intersect")], mirror="x", blend=.003)]
    fill = [lathe("sauce", [0, 0, 0], [[.1, .01], [.112, .022], [.121, .037]], "#b23a18")]
    kinds = (("#d13b22", "#e8643c"), ("#3f6b26", "#cbd468"), ("#e59a1f", "#f7c94a"))
    def disc(k, r=.026):
        a, b = kinds[k % 3]
        return [grp("slice", [cyl("rim", [0, 0, 0], r, .0075, a, round=.35), cyl("face", [0, 0, 0], r-.0042, .0088, b, round=.2)], rotate=[38, 0, 0])]
    fill += around("outer", 27, .092, .052, lambda i: disc(i))
    fill += around("inner", 15, .048, .057, lambda i: disc(i+1, .025))
    fill += [at_("middle", [cyl("rim", [0, 0, 0], .025, .008, "#3f6b26", round=.35), cyl("face", [0, 0, 0], .0205, .0096, "#d8c860", round=.2), cyl("eye", [0, 0, 0], .009, .0108, "#e8803a", round=.2)], 0, .064, 0, tilt=12),
             lathe("heart", [0, 0, 0], [[.03, .03], [.022, .06]], "#b23a18")]
    herbs = [at_(f"herb{i}", [E("leaf", [0, 0, 0], [.011, .0035, .0055], "#3f7a28")], x, y, z, a) for i, (x, y, z, a) in
             enumerate(((.01, .069, .004, 20), (-.008, .069, -.006, -50), (.05, .066, .012, 70), (-.045, .066, .025, 10)))]
    return "Ratatouille: rings of overlapping vegetable slices in an oven dish with two handles", [layer("Ceramic", "ceramic", d, finish="glazed"), layer("Vegetable", "vegetable", fill, rough=.35),
        layer("Herb", "herb", herbs)], dict(KIT)


@piece("chili")
def chili():
    # bowl 17 cm, 8 cm high, filled with thick chili: beans, meat, a nest of grated cheese
    W, B = "#efebe2", "#c2a47c"
    bowl = [shell("bowl", [[.046, 0], [.052, .008], [.072, .025], [.083, .05], [.086, .08]], .007, W, floor=.011), torus("lip", [0, .08, 0], .0825, .0038, B)]
    body = [lathe("body", [0, 0, 0], [[.042, .011], [.066, .027], [.076, .05], [.0795, .068], [.05, .072], [.003, .074]], "#b4400f")]
    r = random.Random(4); beans, meat = [], []
    pts = []
    for i in range(400):
        if len(pts) >= 62: break
        q, d = r.uniform(0, 6.28), .072*math.sqrt(r.random()); x, z = d*math.cos(q), d*math.sin(q)
        if all(math.hypot(x-a, z-b) > .0125 for a, b in pts): pts.append((x, z))
    for i, (x, z) in enumerate(pts):
        y = .073 - .004*(math.hypot(x, z)/.075)**2
        if i % 3 != 2:
            beans.append(E(f"bean{i}", [x, y, z], [.0165, .0105, .0105], ("#6a1210", "#a83820")[i % 2], rot=[r.uniform(-15, 15), r.uniform(0, 180), r.uniform(-15, 15)], blend=.001))
        else:
            meat.append(E(f"meat{i}", [x, y-.001, z], [.012, .010, .011], ("#8a3a16", "#6c2c12")[i % 2], rot=[0, r.uniform(0, 180), 0], blend=.003))
    ch = []
    for i in range(20):
        x, z = r.uniform(-.018, .018), r.uniform(-.018, .018); a = r.uniform(0, 3.14); L = r.uniform(.016, .026)
        y = .081 + .007*(1-math.hypot(x, z)/.026) + r.uniform(-.002, .002)
        ch.append(bent(f"shred{i}", [(x-L*math.cos(a), y-.003, z-L*math.sin(a)), (x, y+.003, z+r.uniform(-.005, .005)), (x+L*math.cos(a), y-.004, z+L*math.sin(a))], .0019, ("#f6c22e", "#f9d352")[i % 2], f=.012, seg=2))
    ch.append(E("nest", [0, .077, 0], [.036, .012, .032], "#f6c22e"))
    return "Bowl of chili con carne: thick beans and meat with grated cheese on top", [layer("Ceramic", "ceramic", bowl, finish="glazed"), layer("Beef", "beef", body + meat, rough=.4),
        layer("Vegetable_beans", "vegetable", beans, rough=.3), layer("Cheese", "cheese", ch)], dict(KIT)


@piece("fajitas")
def fajitas():
    # cast iron skillet 26 cm, handle to the back right: browned beef strips over pepper strips
    I = "#4a4643"
    pan = [shell("pan", [[.108, 0], [.116, .006], [.13, .045]], .008, I, floor=.012), torus("lip", [0, .045, 0], .126, .0046, I)]
    h = [bx("neck", .118, .165, .032, .046, -.022, .022, I, round=.3), bx("grip", .15, .235, .033, .046, -.016, .016, I, round=.45),
         cyl("end", [.236, .0395, 0], .022, .013, I, round=.3), cyl("eye", [.238, .04, 0], .0095, .05, I, mode="sub")]
    pan.append(grp("handle", h, rotate=[0, 40, 0], blend=.006))
    pan.append(at_("spout", [bx("s", -.01, .01, .037, .048, -.016, .016, I, round=.5)], -.127, 0, .005, 0))
    r = random.Random(9); veg = [lathe("bed", [0, 0, 0], [[.1, .01], [.108, .016], [.07, .022], [.003, .024]], "#8a5a22")]
    cols = ("#d5301c", "#7fae2c", "#f2b51f", "#e8641c")
    for i in range(30):
        q = math.radians(i*360/22 + r.uniform(-8, 8)); d = r.uniform(.070, .095) if i < 22 else r.uniform(.02, .055)
        x, z = d*math.cos(q), d*math.sin(q); t = q + math.pi/2 + r.uniform(-.7, .7); L = .028
        y = .024 + r.uniform(0, .008)
        pts = [(x-L*math.cos(t), y, z-L*math.sin(t)), (x+.009*math.cos(q), y+.006, z+.009*math.sin(q)), (x+L*math.cos(t), y, z+L*math.sin(t))]
        veg.append(bent(f"strip{i}", pts, .0052, cols[i % 4], f=.02, seg=2))
    beef = []
    for i, (x, y, z, a, L) in enumerate(((-.040, .033, .040, 55, .078), (-.012, .035, .030, 48, .092), (.018, .034, .022, 58, .088), (.048, .033, .008, 45, .068),
                                          (-.038, .033, -.028, 20, .07), (.002, .039, -.020, 40, .085), (.034, .036, -.040, 30, .07), (.000, .045, .020, 15, .07))):
        c = ("#6e3016", "#7d3a1a", "#5f2810")[i % 3]
        s = [box("meat", [0, 0, 0], [L, .014, .020], c, round=.6)]
        s += [box(f"sear{j}", P((j-1)*L*.27, .0078, 0), [.006, .005, .028], "#3a1708", rotate=[0, 28, 0], mode="sub", blend=.002) for j in range(3)]
        beef.append(at_(f"beef{i}", s, x, y, z, a, roll=r.uniform(-7, 7)))
    return "Fajitas: beef strips on peppers in a sizzling cast iron pan", [layer("Cast_iron", "cast_iron", pan), layer("Vegetable", "vegetable", veg, rough=.35), layer("Beef", "beef", beef, rough=.4)], dict(KIT)


def capsicum(n, c, c2, R, y0, y1):
    """Four-lobed pepper body between y0 and y1."""
    h = y1-y0; k = []
    for i, q in enumerate((30, 120, 210, 300)):
        k.append(E(f"lobe{i}", [R*.53*cs(q), y0+h*.55, R*.53*sn(q)], [R*1.15, h*1.1, R*1.15], c if i % 2 else c2, blend=.003))
    k.append(E("core", [0, y0+h*.5, 0], [R*1.5, h*.92, R*1.5], c, blend=.003))
    return k


@piece("stuffed_pepper")
def stuffed_pepper():
    # pepper 9 cm across, 9 cm high on a 21 cm plate, rice and mince heaped inside, its cap leaning on top
    C, C2, F = "#f56a12", "#ff7d1c", "#d9a552"
    y = .0075
    body = capsicum("pepper", C, C2, .051, y, y+.09)
    body += [bx("cut", -.1, .1, y+.072, .2, -.1, .1, C, mode="sub", blend=.004), bx("sit", -.1, .1, -.05, y+.002, -.1, .1, C, mode="sub", blend=.003),
             cyl("hollow", [0, y+.07, 0], .035, .09, "#f0a050", mode="sub", round=.3)]
    r = random.Random(2)
    stuff = [lathe("heap", [0, 0, 0], [[.028, y+.02], [.037, y+.05], [.037, y+.070], [.025, y+.079], [.003, y+.083]], F)]
    for i in range(50):
        q, d = r.uniform(0, 6.28), .037*math.sqrt(r.random())
        stuff.append(ball(f"grain{i}", P(d*math.cos(q), y+.083-.012*(d/.037)**2 + r.uniform(-.002, .001), d*math.sin(q)), r.uniform(.007, .011), ("#e8bd6a", "#d9a04a", "#b7702c")[i % 3], blend=.001))
    cap = capsicum("cap", C, C2, .037, -.014, .024)
    cap.append(bx("under", -.1, .1, -.1, 0, -.1, .1, C, mode="sub", blend=.003))
    stem = [spl("stem", [[0, .017, 0, .0075], [0, .032, 0, .0052], [.007, .044, 0, .0046], [.019, .048, 0, .005]], "#4f8a24")]
    stem.append(ball("base", [0, .021, 0], [.022, .008, .022], "#4f8a24"))
    lid = at_("lid", [*[grp("cap_body", cap)], grp("stem_g", stem)], -.004, y+.079, -.026, 0, tilt=-20)
    lidv = at_("lid_stem", [grp("stem_g", stem)], -.004, y+.079, -.026, 0, tilt=-20)
    lidc = at_("lid_cap", [grp("cap_body", cap)], -.004, y+.079, -.026, 0, tilt=-20)
    crumbs = [ball(f"crumb{i}", P(x, y+.002, z), .007, "#d9a552") for i, (x, z) in enumerate(((.062, .02), (.05, .048), (-.06, .032), (.07, -.006)))]
    return "Stuffed pepper on a plate: hollow orange pepper heaped with rice, its cap leaning on top", [layer("Ceramic", "ceramic", plate(.105), finish="glazed"),
        layer("Vegetable", "vegetable", [grp("pepper", body)], rough=.2), layer("Rice", "rice", stuff + crumbs, rough=.8), layer("Vegetable_lid", "vegetable", [lidc, lidv], rough=.2)], \
        dict(KIT, parts={"lid": part(["Vegetable_lid"], "loose")})


@piece("meatball_sandwich_plate")
def meatball_sandwich_plate():
    # 23 cm plate: an open roll, three big meatballs in sauce with cheese, the top half leaning back behind them
    from gr_32b import roll
    y = .0075
    low = at_("lower", [roll("half", .19, .035, "#dc9d4c", top=False, squash=.015)], 0, y+.019, .004)
    top = grp("upper", [roll("half", .19, .035, "#d18c38", top=True, squash=.010)], at=P(0, y+.05, -.031), rotate=[-24, 0, 0])
    hinge = E("hinge", [0, y+.031, -.027], [.17, .046, .024], "#e8c27c")
    sauce = [bx("bed", -.082, .082, y+.017, y+.023, -.022, .034, "#b8331d", round=.45)]
    sauce += [E(f"run{i}", [x, y+.015, .033], [.018, .016, .008], "#b8331d", blend=.004) for i, x in enumerate((-.055, -.012, .045))]
    meat, ch = [], []
    for i, x in enumerate((-.052, 0, .052)):
        cy = y+.043
        meat.append(E(f"ball{i}", [x, cy, .008], [.05, .047, .049], ("#8a4524", "#7c3c20")[i % 2]))
        meat += [E(f"knob{i}{j}", [x+dx, cy+dy, .008+dz], [.014]*3, "#7a381c", blend=.005) for j, (dx, dy, dz) in enumerate(((.016, .006, .014), (-.014, -.006, .019), (-.004, .004, .022)))]
        sauce.append(grp(f"glaze{i}", [ball("g", [0, 0, 0], [.052, .049, .051], "#a92c15"), bx("top", -.04, .04, .009, .06, -.05, .05, "#a92c15", mode="intersect", blend=.006)], at=P(x, cy, .008)))
        ch.append(grp(f"cap{i}", [ball("melt", [0, 0, 0], [.056, .053, .055], "#f6e2a4"), bx("top", -.019, .019, .014, .06, -.05, .05, "#f6e2a4", mode="intersect", blend=.008)], at=P(x, cy, .008)))
        for j, (dx, L) in enumerate(((-.009, .026), (.01, .018))):
            ch.append(E(f"drip{i}{j}", [x+dx, cy+.0225-L*.2, .0285], [.0085, L, .007], "#f6e2a4", rot=[-42, 0, 0], blend=.004))
    crumbs = [ball(f"crumb{i}", P(x, y+.0015, z), .006, "#dc9d4c") for i, (x, z) in enumerate(((.07, .065), (.085, .05), (-.08, .058)))]
    return "Meatball sandwich on a plate: open roll with three saucy meatballs and melted cheese", [layer("Ceramic", "ceramic", plate(.125), finish="glazed"),
        layer("Bread", "bread", [low, top, hinge, *crumbs]), layer("Vegetable_sauce", "vegetable", sauce, rough=.25), layer("Beef", "beef", meat), layer("Cheese", "cheese", ch)], dict(KIT)


@piece("takeout_noodles")
def takeout_noodles():
    # carton 7 cm square at the foot, 10 cm at the mouth, 10.5 cm high, four flaps open, heaped with noodles
    K, K2, KD = "#c99a68", "#d3a775", "#a87c4e"
    H = .105; b, t = .036, .05
    def taper(n, b0, t0, y0, y1, c, **k):
        a = poly("x_side", [(-b0, y0), (b0, y0), (t0, y1), (-t0, y1)], -.1, .1, c)
        z = poly("z_side", [(-b0, y0), (b0, y0), (t0, y1), (-t0, y1)], -.1, .1, c, rotate=[0, 90, 0], mode="intersect")
        return grp(n, [a, z], **k)
    body = [taper("carton", b, t, 0, H, K), taper("inside", b-.0032, t+.0004, .004, H+.012, KD, mode="sub")]
    # folded corners: a shallow crease on each face
    creases = []
    for i, a in enumerate((0, 90, 180, 270)):
        m = [rod("l", [-b+.001, .004, b+.0012], [0, .048, (b+(t-b)*.45)+.0012], .0016, KD, round_=1), rod("r", [b-.001, .004, b+.0012], [0, .048, (b+(t-b)*.45)+.0012], .0016, KD, round_=1)]
        creases.append(grp(f"crease{i}", m, rotate=[0, a, 0]))
    flaps = []
    for i, (a, tilt, L) in enumerate(((0, 112, .045), (90, 62, .05), (180, 28, .062), (270, 62, .05))):
        w = t - .001
        f = poly("flap", [(-w, 0), (w, 0), (w*.82, L*.78), (w*.55, L), (-w*.55, L), (-w*.82, L*.78)], -.0017, .0017, K2)
        flaps.append(grp(f"side{i}", [grp("hinge", [f, rod("fold", [-w, 0, 0], [w, 0, 0], .0022, K2, round_=1)], at=P(0, H-.001, t-.0012), rotate=[tilt, 0, 0])], rotate=[0, a, 0]))
    r = random.Random(8)
    nood = [lathe("mass", [0, 0, 0], [[.028, .04], [.037, .07], [.040, .098], [.028, .112], [.004, .118]], "#d9992e")]
    for i in range(34):
        q = r.uniform(0, 6.28); d = .036*math.sqrt(r.random()); x, z = d*math.cos(q), d*math.sin(q)
        y = .121 - .019*(d/.038)**2 + r.uniform(-.003, .003); a = r.uniform(0, 6.28); L = .015
        p0 = (x-L*math.cos(a), y-.006, z-L*math.sin(a)); p2 = (x+L*math.cos(a), y-.006, z+L*math.sin(a))
        p1 = (x-L*.9*math.sin(a)*(1 if i % 2 else -1), y+.004, z+L*.9*math.cos(a)*(1 if i % 2 else -1))
        nood.append(bent(f"noodle{i}", [p0, p1, p2], .0024, ("#efbc4c", "#e4a838", "#f6cc62")[i % 3], f=.02, seg=3))
    veg = []
    for i, (x, z, a, c) in enumerate(((.012, .012, 30, "#5d9a2e"), (-.018, -.004, -40, "#e06820"), (.0, -.02, 80, "#5d9a2e"), (-.006, .022, 0, "#e06820"), (.022, -.01, 120, "#e06820"), (-.022, .012, 60, "#5d9a2e"))):
        y = .1235 - .019*(math.hypot(x, z)/.038)**2
        veg.append(at_(f"veg{i}", [box("v", [0, 0, 0], [.018, .0042, .0062], c, round=.5)], x, y, z, a, roll=10))
    return "Takeout noodles: open folded carton with four flaps, heaped with noodles and vegetables", [layer("Cardboard", "cardboard", [grp("box", body), *creases, *flaps], hollow=True),
        layer("Food_noodles", "bread", nood, rough=.4), layer("Vegetable", "vegetable", veg)], dict(KIT)


run(__file__)
