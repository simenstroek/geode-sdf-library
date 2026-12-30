"""Grow sheet 22, rows 5 and 6: breakfast, toast and bakery. python tools/designs/gr_22c.py [id ...]"""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

WHITE, WHITE_D = "#f1efe9", "#d8d4c9"
CRUST, CRUMB, TOAST, TOAST_D, INSIDE = "#d0903c", "#f8d68e", "#f4bb58", "#dd9d40", "#f2dcae"


def G(n, kids, at=(0, 0, 0), yaw=0, **k):
    """Group placed at `at`, turned by yaw about y."""
    if yaw: k["rotate"] = [0, yaw, 0]
    return grp(n, kids, at=P(*at), **k)


def polar(r, a, y): return [r*cs(a), y, r*sn(a)]


def outline(n, g, y0, y1, c):
    """Bread slice lying flat, 11 x 11.5 cm, domed top to -z; g: how far the outline is drawn in."""
    y, h = (y0+y1)/2, y1-y0
    return grp(n, [box("body", [0, y, .0125], [.098-2*g, h, .090-2*g], c, round=.06),
                   cyl("lobe", [.0275, y, -.0270], .0285-g, h, c, mirror="x", round=.04),
                   S("cylinder", "dome", [0, y, -.0280], [.078-2*g, h, .062-2*g], c)])


def slice_(n, at=(0, 0, 0), yaw=0, th=.016, toasted=True):
    kids = [outline("crust", 0, 0, th, CRUST), outline("crumb", .0055, .002, th+.0008, CRUMB)]
    if toasted:
        kids += [outline("golden", .012, .004, th+.0014, TOAST),
                 ball("brown_a", [-.008, th, -.012], [.052, .0042, .040], TOAST_D), ball("brown_b", [.014, th, .020], [.040, .0040, .046], TOAST_D)]
    return G(n, kids, at, yaw)


def plate(R, c=WHITE):
    """Plate of radius R, its floor at y .007."""
    return shell("plate", [[R*.62, 0], [R*.68, .003], [R*.93, .012], [R, .018]], .0055, c, floor=.007)


def bacon(n, at, yaw, L=.14, w=.028):
    red, dark, fat = "#a83a22", "#8a2a18", "#efc39a"
    m, st, kids = 8, L/8, []
    y = lambda z: .0055+.0042*math.sin(z/L*6*math.pi)
    for i in range(m):
        a, b = -L/2+i*st, -L/2+(i+1)*st
        ang = -math.degrees(math.atan2(y(b)-y(a), st)); ln = math.hypot(st, y(b)-y(a))+.003
        q = [0, (y(a)+y(b))/2, (a+b)/2]
        kids.append(box(f"meat{i}", P(*q), [w, .0055, ln], red if i % 3 else dark, rotate=[ang, 0, 0], round=.25))
        for j, (dx, fw) in enumerate(((-w*.2, w*.17), (w*.27, w*.11))):
            kids.append(box(f"fat{j}_{i}", P(dx+.0014*math.sin(i*1.9+j*2), q[1]+.0005, q[2]), [fw, .0061, ln], fat, rotate=[ang, 0, 0]))
    return G(n, kids, at, yaw)


@piece("granola")
def granola():
    # bowl 15 cm across, 7 cm high, heaped with oat clusters
    rnd = random.Random(3)
    bowl = shell("bowl", [[.036, 0], [.040, .007], [.058, .016], [.070, .034], [.076, .070]], .006, WHITE, floor=.010)
    cols = ("#c48a42", "#a96d2c", "#d9a75c")
    mound = [lathe("bed", [0, 0, 0], [[.045, .018], [.064, .045], [.068, .060], [.045, .072], [.015, .078]], "#8f5b25")]
    spots = [(0, 0, .083)] + [(r*cs(i*360/m+o), r*sn(i*360/m+o), y) for m, r, y, o in ((6, .018, .081, 0), (11, .035, .076, 12), (16, .051, .069, 0), (21, .062, .061, 8)) for i in range(m)]
    for k, (x, z, y) in enumerate(spots):
        c = cols[rnd.randrange(3)]; d = rnd.uniform(.0125, .0165)
        kids = [ball("a", [0, 0, 0], [d, d*.8, d], c)]
        for j in range(2):
            a = rnd.uniform(0, 360)
            kids.append(ball(f"b{j}", P(d*.42*cs(a), rnd.uniform(-.001, .004), d*.42*sn(a)), [d*.65]*3, c, blend=.0012))
        mound.append(G(f"cluster{k}", kids, (x+rnd.uniform(-.002, .002), y+rnd.uniform(-.002, .003), z+rnd.uniform(-.002, .002))))
    return "Stoneware bowl 15 cm heaped with golden oat clusters", [layer("Ceramic", "ceramic", [bowl]), layer("Food", "food", mound, rough=.75)], {"mount": "surface", "setting": ["kitchen"]}


def oats(n, w, h, d, seed):
    """Block of pressed oats standing on y 0, length along x: a core with rows of flat grains."""
    rnd = random.Random(seed); cols = ("#e2ae58", "#d49c48", "#ecc070", "#cb9140")
    kids = [bx("core", -w/2, w/2, 0, h-.002, -d/2, d/2, "#cf9848", round=.18)]
    nx, nz = max(2, round(w/.0095)), max(2, round(d/.0095))
    def grain(nm, q, s): kids.append(ball(nm, P(*q), P(*s), cols[rnd.randrange(4)], rotate=[0, rnd.randint(0, 179), 0], blend=.0006))
    for i in range(nx):
        x = -w/2+(i+.5)*w/nx
        for j in range(nz): grain(f"t{i}_{j}", (x+rnd.uniform(-.001, .001), h-.0025+rnd.uniform(-.001, .0012), -d/2+(j+.5)*d/nz), (.0115, .0062, .0095))
        for s in (-1, 1):
            for j, y in enumerate((.0048, h*.5, h-.0062)): grain(f"s{i}_{j}_{s+1}", (x+(j*.003), y, s*(d/2-.0008)), (.0105, .0072, .0048))
    for s in (-1, 1):
        for j in range(nz):
            for k, y in enumerate((.0048, h*.5, h-.0062)): grain(f"e{j}_{k}_{s+1}", (s*(w/2-.0008), y, -d/2+(j+.5)*d/nz), (.0048, .0072, .0105))
    for i in range(max(3, int(w*60))):
        kids.append(ball(f"raisin{i}", P(rnd.uniform(-w/2+.008, w/2-.008), h-.001, rnd.uniform(-d/2+.006, d/2-.006)), [.008, .0045, .006], "#5a2f1c", rotate=[0, rnd.randint(0, 179), 0]))
    return grp(n, kids)


@piece("granola_bar")
def granola_bar():
    # bar 11 x 3.5 x 1.9 cm, a broken-off end and three oats
    bar = G("bar", [oats("long", .108, .022, .036, 5)], (-.008, 0, -.012), yaw=30)
    end = G("broken", [oats("short", .040, .022, .034, 9)], (.035, 0, .013), yaw=-14)
    crumbs = [ball(f"crumb{i}", [x, .0022, z], [.010, .0046, .0085], "#d7a14e", rotate=[0, a, 0]) for i, (x, z, a) in enumerate(((.0085, .024, 20), (.016, .0285, 75), (.0125, .0350, -30)))]
    crumbs += [rod("touch", [.0085, .0016, .024], [.022, .0016, .022], .0016, "#c3873a"), rod("touch2", [.0085, .0016, .024], [.016, .0016, .0285], .0016, "#c3873a"), rod("touch3", [.016, .0016, .0285], [.0125, .0016, .0350], .0016, "#c3873a")]
    crumbs.append(rod("touch4", [.0085, .0016, .024], [.022, .006, .012], .0016, "#d49c48"))
    return "Granola bar with a broken-off end, pressed oats and raisins, a few loose flakes", [layer("Food", "food", [bar, end, *crumbs], rough=.75)], {"mount": "surface", "setting": ["kitchen"]}


@piece("oatmeal")
def oatmeal():
    # bowl 16 cm, porridge with banana and strawberry
    rnd = random.Random(4)
    bowl = shell("bowl", [[.038, 0], [.041, .007], [.060, .016], [.074, .036], [.080, .072]], .006, "#f4f3ef", floor=.010)
    por = [lathe("fill", [0, 0, 0], [[.045, .018], [.064, .040], [.0735, .060], [.050, .067], [.010, .070]], "#e3c89a")]
    for i in range(44):
        r = .068*math.sqrt((i+.5)/44); a = i*137.5
        por.append(ball(f"lump{i}", P(r*cs(a), .0665-.004*(r/.068)**2+rnd.uniform(-.001, .001), r*sn(a)), [.019, .0085, .017], "#e3c89a" if i % 4 else "#ecd6ab", blend=.004))
    fruit = []
    for i, (x, z, a) in enumerate(((.006, -.026, -8), (.028, -.002, 12))):
        fruit.append(G(f"banana{i}", [cyl("flesh", [0, 0, 0], .0185, .008, "#f3dd93", round=.25), cyl("heart", [0, .001, 0], .010, .0078, "#f8e9ae", round=.2),
                                      box("core", [0, .0045, 0], [.010, .0016, .0024], "#b28a45", repeat=rad(3, .0001))], (x, .0745+i*.001, z)))
    berry = []
    for i, (x, z, a, tl) in enumerate(((-.030, -.010, 20, 0), (-.026, .006, -5, 1), (-.016, .018, -30, 0), (-.004, .024, -55, 1), (-.038, .004, 45, 1))):
        berry.append(G(f"berry{i}", [ball("red", [0, 0, 0], [.034, .007, .014], "#c4362b"), ball("pale", [.002, .0014, 0], [.022, .0062, .0075], "#e98a6c")], (x, .0728+tl*.0028, z), yaw=a))
    return "Bowl of porridge topped with banana coins and strawberry slices", [layer("Ceramic", "ceramic", [bowl]), layer("Food", "food", por, rough=.8), layer("Fruit", "fruit", fruit+berry, rough=.45)], {"mount": "surface", "setting": ["kitchen"]}


def cookie(n, seed, at, yaw=0, tilt=0):
    """Chocolate chip cookie 8.4 cm, centred on its underside; tilt lifts the -x edge."""
    rnd = random.Random(seed); c = "#dca053"
    dough = [cyl("disc", [0, .0065, 0], .040, .013, c, round=.3)]
    for i in range(9):
        a = i*40+rnd.uniform(-8, 8)
        dough.append(cyl(f"edge{i}", P(*polar(.030, a, .0058)), rnd.uniform(.010, .0125), .0116, c, round=.4, blend=.004))
    dough += [ball("dome", [0, .011, 0], [.060, .008, .058], "#e4aa5e", blend=.004)]
    chips = [ball(f"chip{i}", P(*polar(r, a+seed*31, .0138 if r < .022 else .0122)), [d, .0062, d*.82], "#4a2614", rotate=[0, a*3, 0]) for i, (r, a, d) in
             enumerate(((.004, 0, .012), (.019, 40, .010), (.020, 150, .012), (.021, 265, .009), (.031, 5, .010), (.030, 95, .009), (.031, 205, .010), (.030, 320, .0085)))]
    make = lambda kids: G(n, [grp("tip", kids, rotate=[0, 0, -tilt])], at, yaw)
    return make(dough), make(chips)


@piece("milk_and_cookies")
def milk_and_cookies():
    # glass 13 cm high and empty (milk is the socket), two cookies 8 cm
    gx, gz = -.048, -.022
    glass = shell("glass", [[.031, 0], [.033, .004], [.040, .130]], .0034, "#dfeef0", at=(gx, 0, gz), floor=.012)
    d1, c1 = cookie("back", 2, (.031, 0, -.014), 10)
    d2, c2 = cookie("front", 5, (.016, .011, .040), -15, tilt=14)
    return "Empty milk glass with two chocolate chip cookies, one leaning on the other", [layer("Glass", "clear_glass", [glass]), layer("Bread", "bread", [d1, d2], rough=.85), layer("Chocolate", "chocolate", [c1, c2], rough=.4)], {
        "mount": "surface", "setting": ["kitchen"], "sockets": {"drink": {"for": "milk", "at": [gx, .110, gz], "size": .070}}}


def fried_egg(n, at, yaw, seed):
    rnd = random.Random(seed)
    W, Y = "#fbf8ee", "#ffbf1c"
    white = [cyl("mid", [0, .0035, 0], .036, .007, W, round=.6)]
    for i in range(8):
        a = i*45+rnd.uniform(-10, 10)
        white.append(cyl(f"lobe{i}", P(*polar(rnd.uniform(.022, .030), a, .0030)), rnd.uniform(.016, .020), .006, W, round=.6, blend=.008))
    white.append(cyl("rim", [0, .0016, 0], .047, .0032, "#e3b267", round=.3))
    yolk = [ball("yolk", [.004, .0075, .002], [.035, .022, .035], Y), box("flat", [0, -.02, 0], [.08, .04+.008, .08], Y, mode="sub")]
    return G(n+"_white", white, at, yaw), G(n+"_yolk", yolk, at, yaw)


@piece("bacon_and_eggs")
def bacon_and_eggs():
    # plate 27 cm
    w1, y1 = fried_egg("back", (.006, .0068, -.058), 0, 3)
    w2, y2 = fried_egg("front", (-.050, .0074, .022), 20, 8)
    rashers = [bacon("rasher0", (.044, .0062, .036), -54, L=.125), bacon("rasher1", (.065, .0062, .065), -56, L=.115)]
    return "Plate of two fried eggs and two wavy rashers of bacon", [layer("Ceramic", "ceramic", [plate(.135)]), layer("Food_white", "food", [w1, w2], rough=.35), layer("Food_yolk", "food", [y1, y2], rough=.2), layer("Pork", "pork", rashers, rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


def tri_slice(n, at, yaw):
    """Half a toast slice cut corner to corner, its right angle at the back right."""
    def tri(nm, g, y0, y1, c):
        a, b = .050-g, .050-g*2.4
        return poly(nm, [(-b, -a), (a, -a), (a, b)], -(y1-y0)/2, (y1-y0)/2, c, rotate=[90, 0, 0], at=[0, (y0+y1)/2, 0], soft=.004)
    return G(n, [tri("crust", 0, 0, .013, CRUST), tri("crumb", .0050, .002, .0138, CRUMB), tri("golden", .0105, .004, .0144, TOAST)], at, yaw)


@piece("breakfast_plate")
def breakfast_plate():
    # plate 28 cm: two sausages, scrambled egg, bacon, two toast halves
    rnd = random.Random(6)
    sausages = []
    for i, (x, z) in enumerate(((-.076, -.040), (-.048, -.012))):
        sausages.append(G(f"sausage{i}", [spl("link", [[-.038, 0, .004, .0105], [-.022, 0, 0, .0140], [.020, 0, -.002, .0140], [.040, 0, .003, .0100]], "#8c4a22"),
                                          ball("sear", [0, .0095, 0], [.044, .010, .016], "#6e3414", blend=.003)], (x, .0205, z), yaw=38))
    egg = []
    for i in range(34):
        r = .040*math.sqrt((i+.5)/34); a = i*137.5; d = rnd.uniform(.017, .024)
        egg.append(ball(f"curd{i}", P(-.040+1.15*r*cs(a), .011+.015*(1-(r/.040)**2)+rnd.uniform(-.002, .002), .055+.85*r*sn(a)), [d, d*.65, d*.85], ("#f8d548", "#fbe47a", "#efc434")[i % 3], rotate=[0, rnd.randint(0, 179), 0], blend=.0035))
    rashers = [bacon("rasher0", (.022, .0062, .040), 40, L=.12, w=.026), bacon("rasher1", (.046, .0064, .030), 42, L=.115, w=.026)]
    toast = [tri_slice("under", (.056, .0068, -.024), 4), tri_slice("over", (.040, .0196, -.048), -12)]
    return "Cooked breakfast: sausages, scrambled egg, bacon and toast on a plate", [layer("Ceramic", "ceramic", [plate(.14)]), layer("Pork", "pork", sausages+rashers, rough=.4), layer("Food", "food", egg, rough=.55), layer("Bread", "bread", toast, rough=.85)], {"mount": "surface", "setting": ["kitchen"]}


def spread(n, blobs, y, c, th=.0046, blend=.005):
    return [cyl(f"{n}{i}", [x, y, z], r, th, c, round=.5, blend=blend if i else 0) for i, (x, z, r) in enumerate(blobs)]


@piece("toast_with_jam")
def toast_with_jam():
    rnd = random.Random(2)
    jam = spread("jam", ((-.016, -.018, .022), (.014, -.022, .021), (.022, .002, .019), (-.022, .006, .018), (0, 0, .026), (-.018, .026, .019), (.006, .030, .017), (.024, .026, .015), (.028, -.032, .011), (-.030, -.034, .010)), .0185, "#bc1622")
    for i in range(16):
        r = .030*math.sqrt((i+.5)/16); a = i*137.5
        jam.append(ball(f"lump{i}", P(r*cs(a)+rnd.uniform(-.004, .004), .0196, r*sn(a)+rnd.uniform(-.004, .004)), [rnd.uniform(.010, .016), .0062, rnd.uniform(.009, .013)], "#d8222e" if i % 3 else "#9c0e1e", rotate=[0, rnd.randint(0, 179), 0], blend=.0025))
    return "Slice of golden toast spread with red jam", [layer("Bread", "bread", [slice_("slice", th=.017)], rough=.85), layer("Fruit_jam", "fruit", jam, rough=.12)], {"mount": "surface", "setting": ["kitchen"]}


@piece("avocado_toast")
def avocado_toast():
    rnd = random.Random(8)
    mash = spread("mash", ((-.016, -.018, .023), (.016, -.020, .022), (.022, .006, .021), (-.022, .006, .020), (0, 0, .028), (-.018, .028, .019), (.008, .030, .019), (.026, .028, .013)), .0190, "#a9bf4a", th=.006)
    for i in range(34):
        r = .039*math.sqrt((i+.5)/34); a = i*137.5
        mash.append(ball(f"lump{i}", P(r*cs(a), .0208+rnd.uniform(-.0006, .0012), r*sn(a)*1.04+.002), [.013, .0075, .011], ("#b5cb55", "#94ac38", "#c7d86c")[i % 3], rotate=[0, rnd.randint(0, 179), 0], blend=.0022))
    skin, flesh = [], []
    for i, (x, z, a, tz, y) in enumerate(((-.004, -.016, 100, 6, .0262), (.020, -.020, 15, -5, .0270), (-.012, .010, 155, 8, .0272), (.004, .008, 60, 0, .0262), (.020, .012, -45, -8, .0270))):
        def half(n, ro, t, c): return grp(n, [cyl("disc", [0, 0, 0], ro, t, c, round=.15)])
        place = lambda kid, nm: G(nm, [grp("tilt", [kid], rotate=[0, 0, tz])], (x, y, z), yaw=a)
        flesh.append(place(half("white", .0110, .0040, "#f4f1e4"), f"white{i}"))
        skin.append(place(grp("rim", [half("red", .0126, .0032, "#c4314a"), cyl("bore", [0, 0, 0], .0106, .02, "#c4314a", mode="sub")]), f"rind{i}"))
    return "Toast with mashed avocado and radish slices", [layer("Bread", "bread", [slice_("slice", th=.017)], rough=.85), layer("Fruit_avocado", "fruit", mash, rough=.55), layer("Vegetable_radish", "vegetable", flesh+skin, rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


@piece("peanut_butter_toast")
def peanut_butter_toast():
    PB, PB_L = "#c08450", "#e3b074"
    butter = spread("pb", ((-.016, -.018, .023), (.016, -.020, .022), (.022, .006, .021), (-.022, .006, .020), (-.018, .028, .019), (.008, .030, .019), (.025, .027, .014), (-.028, -.033, .010)) , .0188, PB, th=.0056)
    def swirl(n, cx, cz, r0, r1, a0, a1, m=5):
        pts = []
        for i in range(m):
            t = i/(m-1); r = r0+(r1-r0)*t; a = a0+(a1-a0)*t
            pts.append([cx+r*cs(a), .0204, cz+r*sn(a), .0050])
        return spl(n, pts, PB_L, blend=.005)
    butter += [swirl("swirl_in", .002, .002, .006, .018, 70, 320), swirl("swirl_out", -.002, .002, .029, .033, 100, 250, 4), swirl("swirl_low", .0, .004, .030, .027, 10, 100, 3), swirl("swirl_top", .002, .0, .028, .031, 275, 345, 3)]
    butter.append(box("level", [0, .032, 0], [.2, .012, .2], PB_L, mode="sub"))
    return "Toast spread thick with swirled peanut butter", [layer("Bread", "bread", [slice_("slice", th=.017)], rough=.85), layer("Food_nut", "nut", butter, rough=.3)], {"mount": "surface", "setting": ["kitchen"]}


@piece("grilled_cheese")
def grilled_cheese():
    CH = "#f5bb22"
    def cutter(c): return box("cut", [.162*cs(45), .02, .162*sn(45)], [.3, .09, .4], c, mode="sub", rotate=[0, -45, 0])
    def half_bread(n):
        kids = []
        for i, y in enumerate((0, .025)):
            kids += [grp(f"slice{i}", [outline("crust", .0, y, y+.0170, CRUST), outline("golden", .0065, y+.002, y+.0180, "#f0b552"),
                                       ball("brown", [-.014, y+.0173, -.016], [.060, .0040, .048], "#d38c30"), ball("brown2", [-.026, y+.0172, .016], [.030, .0036, .040], "#da9636")])]
        return grp(n, [*kids, cutter(INSIDE)])
    def half_cheese(n):
        body = grp("slab", [outline("cheese", .002, .0160, .0262, CH), cutter(CH)])
        # melted run bulging from the cut, which lies along x + z = 0 (local)
        q = lambda t, y, o=.014: [t*.7071+o, y, -t*.7071+o]
        drips = [rod("seam", q(-.044, .0210, .0124), q(.056, .0210, .0124), .0062, CH, round_=1)]
        drips += [ball(f"ooze{i}", P(*q(t, y)), [d, h, .016], CH, rotate=[0, 45, 0], blend=.011) for i, (t, y, d, h) in enumerate(((-.022, .0165, .036, .020), (.012, .0140, .030, .027), (.040, .0200, .028, .014)))]
        return grp(n, [body, *drips])
    # local: the cut faces +x+z; yaw turns it towards the front
    left = lambda f, n: G(n, [grp("tip", [G("turn", [f("half")], yaw=-24)], rotate=[14, 0, 0])], (-.050, .012, .010))
    right = lambda f, n: G(n, [grp("tip", [G("turn", [f("half")], yaw=-68)], rotate=[17, 0, -21])], (.032, .029, .004))
    return "Grilled cheese cut in two, golden bread with melted cheese at the cut", [layer("Bread", "bread", [left(half_bread, "left"), right(half_bread, "right")], rough=.8),
            layer("Cheese", "cheese", [left(half_cheese, "left"), right(half_cheese, "right")], rough=.3)], {"mount": "surface", "setting": ["kitchen"]}


@piece("pancakes_with_syrup")
def pancakes_with_syrup():
    # plate 24 cm, five pancakes 13 cm, syrup and butter
    SIDE, FACE, SY = "#f2cd82", "#c9822f", "#a95c0c"
    cakes, n = [], 5
    offs = ((0, 0), (.004, -.003), (-.004, .002), (.003, .003), (0, -.001))
    for i, (x, z) in enumerate(offs):
        y = .007+i*.0150
        cakes += [cyl(f"cake{i}", [x, y+.0080, z], .066-.001*(i % 2), .0160, SIDE, round=.75), cyl(f"face{i}", [x, y+.0128, z], .058, .0068, FACE, round=.45)]
    top = .007+n*.0150+.0012
    syrup = [cyl("cap", [0, top, -.001], .046, .0042, SY, round=.5)]
    for i, (a, drop, w) in enumerate(((95, .052, .016), (58, .024, .013), (140, .034, .012), (188, .044, .014), (18, .036, .015), (270, .030, .013), (325, .022, .012))):
        out = .0650
        syrup += [rod(f"run{i}", polar(.034, a, top), polar(out-.004, a, top-.0012), .0042, SY, round_=1, blend=.006),
                  grp(f"drip{i}", [ball("sheet", [0, 0, 0], [.0075, drop, w], SY), ball("drop", [.0006, -drop*.36, 0], [.0085, .011, w*.75], SY, blend=.004)], at=P(*polar(out-.0008, a, top-drop*.45)), rotate=[0, -a, 0], blend=.004)]
    syrup += [cyl(f"pool{i}", polar(r, a, .0078), q, .0032, SY, round=.5, blend=.006 if i else 0) for i, (a, r, q) in enumerate(((95, .066, .019), (130, .068, .013), (60, .068, .010)))]
    syrup.append(cyl("pool_side", polar(.066, 185, .0078), .014, .0032, SY, round=.5))
    butter = [G("pat", [box("block", [0, 0, 0], [.032, .013, .030], "#fbe589", round=.22)], (.002, top+.0080, -.004), yaw=25)]
    return "Stack of five pancakes with syrup running down and a pat of butter", [layer("Ceramic", "ceramic", [plate(.12)]), layer("Bread", "bread", cakes, rough=.75), layer("Sugar_syrup", "sugar", syrup, rough=.1), layer("Butter", "butter", butter, rough=.35)], {"mount": "surface", "setting": ["kitchen"]}


@piece("croquembouche")
def croquembouche():
    # cream puffs 5.4 cm glued with caramel, 22 cm high
    PUFF, PALE, CAR = "#eeb24e", "#f8d78e", "#d67a0e"
    rnd = random.Random(7)
    puffs, caramel, k = [], [], 0
    for t, (m, r, o) in enumerate(((8, .068, 0), (6, .050, 22), (4, .036, 0), (3, .028, 30), (1, 0, 0))):
        y = .028+t*.043
        for i in range(m):
            a = i*360/m+o+90; q = polar(r, a, y)
            puffs.append(G(f"puff{k}", [ball("shell", [0, 0, 0], [.052, .049, .052], PUFF if k % 3 else "#e29a30"),
                                        ball("pale", P(.013*cs(a+(35 if k % 2 else -35)), -.006, .013*sn(a+(35 if k % 2 else -35))), [.030, .032, .030], PALE, blend=.005)], q))
            caramel.append(ball(f"glaze{k}", P(q[0], y+.0205, q[2]), [.036, .012, .034], CAR, rotate=[0, k*53, 0], blend=.003))
            caramel.append(rod(f"run{k}", [q[0]+.012*cs(a), y+.023, q[2]+.012*sn(a)], [q[0]+.0245*cs(a+(k % 3-1)*22), y+.006-.004*(k % 3), q[2]+.0245*sn(a+(k % 3-1)*22)], .0038, CAR, round_=1, blend=.004))
            k += 1
        if t < 3: puffs.append(cyl(f"core{t}", [0, y+.012, 0], max(r-.018, .016), .040, PUFF, round=.3))
    caramel += [cyl("base", [0, .0025, 0], .074, .005, CAR, round=.4)]
    caramel += [cyl(f"spill{i}", polar(.086, i*47+10, .0022), rnd.uniform(.012, .019), .0044, CAR, round=.5, blend=.006) for i in range(8)]
    return "Croquembouche: a cone of cream puffs glazed with caramel", [layer("Bread", "bread", puffs, rough=.55), layer("Sugar_caramel", "sugar", caramel, rough=.08)], {"mount": "surface", "setting": ["kitchen"]}


def loaf(n, at, rot, L, w, h, c, slash):
    """Long roll, length along x, with three slanted cuts that show pale crumb."""
    kids = [ball("body", [0, 0, 0], [L, h, w], c), ball("belly", [0, -h*.04, 0], [L*.82, h*.95, w*1.03], c, blend=.012)]
    for i in (-1, 0, 1):
        kids.append(ball(f"slash{i+1}", [i*L*.22, h*.54, 0], [.012, h*.30, w*.85], slash, rotate=[0, 35, 0], mode="sub", blend=.004))
    return grp(n, kids, at=P(*at), rotate=list(rot))


@piece("bread_basket")
def bread_basket():
    # wicker basket 28 cm, cloth, six rolls
    W1, W2 = "#b9824a", "#9a6633"
    basket = [shell("tub", [[.092, 0], [.108, .025], [.126, .088]], .009, W2, floor=.012),
              torus("foot", [0, .009, 0], .095, .0075, W1), torus("band1", [0, .030, 0], .110, .0055, W1), torus("band2", [0, .052, 0], .1165, .0055, W1),
              torus("band3", [0, .073, 0], .123, .0055, W1), torus("rim", [0, .089, 0], .125, .0085, W1),
              G("ribs", [grp("rib", [rod("stave", [0, .008, .095], [0, .088, .126], .0042, W1, round_=1)], repeat=rad(32, .0001))])]
    CL, CL2 = "#f4f1e8", "#e6e1d3"
    cloth = [shell("lining", [[.100, .034], [.1215, .090], [.129, .098]], .0045, CL2, floor=.004)]
    for i, a in enumerate((-55, 42, 130, 225)):
        flap = poly("flap", [(-.064, 0), (0, -.056), (.064, 0)], -.0022, .0022, CL if i % 2 == 0 else CL2)
        cloth.append(G(f"corner{i}", [grp("hang", [flap], at=[0, .097, .1235], rotate=[-42, 0, 0])], yaw=a))
    bed = [cyl("heap", [0, .058, 0], .105, .050, "#d99c4a", round=.6)]
    breads = [loaf("left", (-.075, .118, .012), (0, 62, 24), .150, .062, .056, "#e2a654", "#f0d196"),
              loaf("right", (.077, .120, .014), (0, -52, -24), .150, .064, .058, "#d99a46", "#f0d196"),
              loaf("back_l", (-.036, .128, -.056), (0, 8, 48), .140, .060, .058, "#c98a48", "#e8c488"),
              loaf("back_r", (.036, .134, -.060), (0, -10, -55), .135, .066, .062, "#b06e30", "#dcae6c"),
              loaf("middle", (.0, .112, -.012), (0, 80, 18), .130, .068, .060, "#e8b46c", "#f0d196")]
    roll = [ball("dome", [0, 0, 0], [.086, .066, .086], "#e5a650")]
    for i in range(5):
        a = i*72
        roll.append(spl(f"seam{i}", [[*polar(.003, a, .0345), .0050], [*polar(.022, a+25, .0300), .0050], [*polar(.040, a+60, .0130), .0050]], "#f0d196", mode="sub", blend=.002))
    breads.append(grp("roll", roll, at=[.002, .112, .062], rotate=[22, 0, 0]))
    return "Wicker basket lined with a napkin and filled with rolls and small loaves", [layer("Wicker", "wicker", basket, rough=.8), layer("Cloth", "linen", cloth, rough=.9), layer("Bread", "bread", bed+breads, rough=.75)], {"mount": "surface", "setting": ["kitchen"]}


@piece("pie_crust")
def pie_crust():
    # pie 25 cm in a tin, one slice out at the front right
    CR, CR_L, CR_D, FILL = "#ebb25c", "#f5cc7c", "#d5943c", "#e8b43a"
    A0, A1 = 32, 80   # the missing slice, degrees from +x towards +z
    def gap(c):
        h = lambda nm, n, **k: box(nm, P(.2*cs(n), .05, .2*sn(n)), [.4, .2, .4], c, rotate=[0, -n, 0], **k)
        return grp("gap", [h("a", A0+90), h("b", A1-90, mode="intersect")], mode="sub")
    dish = [shell("tin", [[.088, 0], [.096, .006], [.118, .030], [.130, .033]], .006, WHITE, floor=.006)]
    crust = [shell("case", [[.090, .006], [.112, .028], [.119, .046]], .009, CR_D, floor=.008),
             lathe("lid", [0, 0, 0], [[.117, .040], [.108, .050], [.080, .060], [.040, .066], [.004, .068]], CR_L)]
    for i, (r, a, d) in enumerate(((.050, 150, .050), (.066, 250, .044), (.040, 310, .040), (.072, 110, .036), (.072, 0, .034))):
        crust.append(ball(f"blister{i}", P(*polar(r, a, .0615 if r < .06 else .056)), [d, .012, d*.8], CR, rotate=[0, -a, 0], blend=.007))
    for i, a in enumerate((200, 290, 130)):
        crust.append(box(f"vent{i}", P(*polar(.032, a, .068)), [.030, .012, .0055], CR_D, rotate=[0, -a, 0], mode="sub", blend=.002))
    crimp = [ball(f"crimp{i}", P(*polar(.1185, a, .0490)), [.030, .018, .0185], CR if i % 2 else CR_L, rotate=[0, -a-38, 0]) for i, a in enumerate(range(0, 360, 12)) if not A0-4 < a < A1+4]
    rim = [torus("edge", [0, .0440, 0], .117, .0060, CR)]
    top = grp("pastry", [*crust, *rim, *crimp, gap(FILL)])
    fill = [grp("filling", [cyl("body", [0, .030, 0], .105, .034, FILL, round=.2),
                            *[ball(f"apple{i}", P(*polar(r, a, y)), [.022, .013, .018], "#e7bb50", rotate=[0, -a, 0], blend=.003) for i, (r, a, y) in
                              enumerate([(r, a, y) for a in (A0-1, A1+1) for r, y in ((.030, .030), (.055, .040), (.078, .028), (.092, .042))])], gap("#e2ae3c")])]
    return "Fruit pie with a crimped golden crust, one slice taken out", [layer("Ceramic", "ceramic", dish), layer("Bread", "bread", [top], rough=.7), layer("Fruit_filling", "fruit", fill, rough=.35)], {"mount": "surface", "setting": ["kitchen"]}


@piece("stack_of_toast")
def stack_of_toast():
    st = [slice_(f"slice{i}", (x, i*.0178, z), yaw=a, th=.018) for i, (x, z, a) in enumerate(((.004, .003, 28), (-.005, -.002, 17), (.007, .004, 36), (-.002, -.004, 24)))]
    return "Stack of four slices of golden toast", [layer("Bread", "bread", st, rough=.85)], {"mount": "surface", "setting": ["kitchen"]}


@piece("green_apple")
def green_apple():
    # apple 8.4 cm with a cut wedge beside it
    GR, GR_L, FL, BR = "#9ccc33", "#b4d24a", "#f7f4cc", "#7a5628"
    prof = [[.010, 0], [.022, .0018], [.0305, .0075], [.037, .017], [.0410, .029], [.0425, .042], [.0405, .054], [.0355, .0645], [.028, .072], [.018, .0768], [.008, .0775]]
    ax = -.026
    body = [lathe("flesh", [ax, 0, -.008], prof, GR), ball("dimple", [ax, .081, -.008], [.028, .019, .028], "#a9b83c", mode="sub", blend=.008),
            ball("eye", [ax, -.001, -.008], [.014, .012, .014], BR, mode="sub", blend=.003)]
    stem = [rod("stalk", [ax, .068, -.008], [ax+.002, .084, -.008], .0024, BR, round_=.3), rod("stalk_tip", [ax+.002, .083, -.008], [ax+.007, .095, -.008], .0024, BR, round_=.6)]
    # wedge: apple axis along x, skin down, one cut face up to the front
    wprof = [[r, h-.0385] for r, h in prof]
    half = lambda nm, n, **k: box(nm, P(0, .15*sn(n), .15*cs(n)), [.3, .3, .3], FL, rotate=[-n, 0, 0], mode="intersect", **k)
    wedge = [lathe("skin", [0, 0, 0], wprof, GR, axis="x"), half("face_a", 318), half("face_b", 206)]
    # flesh laid over both cut faces, just proud of the skin colour, and the core
    inner = grp("pulp", [lathe("in", [0, 0, 0], [[max(r-.0022, .002), h*.945] for r, h in wprof], FL, axis="x"),
                         box("face_a", P(0, .15*sn(318)+.0008*sn(138), .15*cs(318)+.0008*cs(138)), [.3, .3, .3], FL, rotate=[-318, 0, 0], mode="intersect"),
                         box("face_b", P(0, .15*sn(206)+.0008*sn(26), .15*cs(206)+.0008*cs(26)), [.3, .3, .3], FL, rotate=[-206, 0, 0], mode="intersect")])
    ux, uy, uz = 0, sn(296-58), cs(296-58)
    core = []
    f = math.radians(228)   # direction of the second face, along which the seeds lie
    d2 = math.radians(296)  # direction in the plane of the upper face
    for i, x in enumerate((-.008, .006)):
        core.append(ball(f"seed{i}", P(x, .0085*math.sin(d2), .0085*math.cos(d2)), [.0085, .0042, .0052], "#5a3716"))
    lay = lambda kids, nm: G(nm, [grp("lean", kids, at=[0, .040, 0], rotate=[-26, 0, 0])], (.017, 0, .021), yaw=28)
    return "Green apple with its stalk and a cut wedge beside it", [layer("Fruit", "fruit", body+[lay(wedge, "wedge")], rough=.28), layer("Fruit_flesh", "fruit", [lay([inner, *core], "cut")], rough=.5), layer("Wood_stem", "lumber", stem, rough=.8)], {"mount": "surface", "setting": ["kitchen"]}


run(__file__)
