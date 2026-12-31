"""Grow sheet 39, rows 3-4: puddings, seafood, roasts, breakfast and sweets."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32b import tube, E, top_bun, split_roll
from gr_32d import at_
from gr_34a import plate
from gr_34c import straw_body, blueberry
OUT.clear()

DISH = {"mount": "surface", "setting": ["kitchen"]}
LEAF = "#4f8a2e"
def stone(shapes, name="Ceramic"): return layer(name, "ceramic", shapes, finish="glazed")


# ---------------------------------------------------------------- bread pudding
@piece("bread_pudding")
def bread_pudding():
    # ramekin 14 cm across (18 with its ears), 5.5 cm high; bread cubes stand to 7.5 cm
    C, F = "#ecdfc4", "#c99a62"
    r = random.Random(4)
    dish = [shell("pot", [[.052, 0], [.060, .006], [.067, .02], [.070, .055]], .0065, C, floor=.008),
            torus("lip", [0, .0548, 0], .0673, .0036, C),
            grp("ears", [grp("e", [bx("tab", .064, .091, .040, .052, -.022, .022, C, round=.9), cyl("keep", [0, .046, 0], .066, .03, C, mode="sub")], blend=.003),
                         grp("w", [bx("tab", -.091, -.064, .040, .052, -.022, .022, C, round=.9), cyl("keep", [0, .046, 0], .066, .03, C, mode="sub")], blend=.003)], rotate=[0, 28, 0])]
    foot = [lathe("foot", [0, 0, 0], [[.0528, .0004], [.0606, .0062], [.0646, .0145]], F)]
    body = [lathe("custard", [0, 0, 0], [[.048, .008], [.058, .025], [.062, .045], [.060, .050]], "#e2a94a")]
    cubes, tips = [], []
    spots = [(0, 0)] + [(.025, a) for a in range(10, 370, 60)] + [(.047, a) for a in range(0, 360, 33)]
    for i, (q, a) in enumerate(spots):
        x, z = q*cs(a), q*sn(a); s = r.uniform(.021, .026) if q < .04 else r.uniform(.017, .021)
        y = (.057 if q == 0 else .055 if q < .04 else .050) + r.uniform(-.002, .004)
        rot = [r.uniform(-28, 28), r.uniform(0, 90), r.uniform(-28, 28)]
        col = ("#e7ad48", "#d9953a", "#efc064")[i % 3]
        cubes.append(box(f"c{i}", P(x, y, z), P(s, s*.85, s), col, rotate=[round(v, 1) for v in rot], round=.28))
        tips.append(grp(f"t{i}", [box("cap", P(0, s*.36, 0), P(s*.9, s*.22, s*.9), "#9a4f1c", round=.7)], at=P(x, y, z), rotate=[round(v, 1) for v in rot]))
    S_ = "#f6e3a8"
    sauce = [E("pool", [0, .0662, .002], [.036, .011, .030], S_),
             tube("a", [[-.050, .062, .012, .0038], [-.022, .070, -.004, .0052], [.004, .069, .006, .006], [.026, .070, -.008, .0048], [.048, .062, -.016, .0035]], S_, blend=.003),
             tube("b", [[-.006, .068, -.042, .0034], [.008, .070, -.018, .005], [-.004, .070, .006, .0055], [.010, .068, .030, .0048], [.006, .058, .051, .0036]], S_, blend=.003),
             tube("c", [[.000, .069, .004, .005], [-.018, .068, .024, .0042], [-.028, .061, .043, .0033]], S_, blend=.003)]
    return "Bread pudding: golden soaked bread cubes with toasted tops and vanilla sauce in an eared stoneware dish", [
        stone(dish), stone(foot, "Ceramic_foot"), layer("Bread", "bread", body+cubes, rough=.55), layer("Bread_crust", "bread", tips, rough=.6), layer("Sugar_sauce", "sugar", sauce, rough=.3)], DISH


# ---------------------------------------------------------------- parfait
@piece("parfait")
def parfait():
    # tumbler 8.5 cm across, 11.5 cm high
    G = "#e2edf0"
    prof = [[.033, 0], [.035, .004], [.0435, .115]]
    glass = [shell("glass", prof, .0028, G, floor=.009)]
    def R(y): return .035+(.0435-.035)*(y-.004)/.111 - .0027
    def fill(n, y0, y1, c): return lathe(n, [0, 0, 0], [[R(y0), y0], [R(y1), y1]], c)
    r = random.Random(9)
    berry = [fill("jam", .0088, .030, "#b81f35")]
    cream = [fill("low", .0295, .054, "#f8f4ea"), fill("high", .069, .096, "#f8f4ea"), E("swirl", [-.006, .095, .004], [.058, .016, .056], "#f8f4ea", blend=.006),
             E("swirl2", [.014, .097, -.012], [.034, .014, .034], "#f8f4ea", blend=.006)]
    gran = [fill("mid", .0535, .0695, "#c48a45")]
    for i in range(12):
        a = i*30+r.uniform(-8, 8); y = .0615+r.uniform(-.004, .004); q = R(y)-.0042
        gran.append(ball(f"m{i}", P(q*cs(a), y, q*sn(a)), round(r.uniform(.009, .012), 4), ("#c48a45", "#a86e32", "#d9a35a")[i % 3], blend=.0015))
    gran.append(E("heap", [0, .100, 0], [.060, .022, .058], "#c99048"))
    for i in range(26):
        q = .030*math.sqrt((i+.5)/26); a = i*137.5
        gran.append(box(f"g{i}", P(q*cs(a), .112-q*q*7+r.uniform(-.0015, .002), q*sn(a)), [round(r.uniform(.008, .012), 4)]*3, ("#d9a35a", "#b87c38", "#e6b566")[i % 3],
                        rotate=[r.randint(-40, 40), r.randint(0, 90), r.randint(-40, 40)], round=.55, blend=.001))
    for i, (x, y, z, a) in enumerate(((-.016, .116, .010, 20), (.020, .113, .006, 70), (.002, .112, -.022, 130))):
        berry.append(box(f"red{i}", P(x, y, z), [.013, .008, .010], "#c8253c", rotate=[10, a, 14], round=.7))
    for i, (x, y, z) in enumerate(((-.002, .117, .012), (.014, .114, .020), (-.020, .113, -.008))):
        berry.append(ball(f"blue{i}", P(x, y, z), .0095, "#3b2a55"))
    return "Parfait: a tall glass of berry compote, yoghurt and granola in layers, topped with granola and berries", [
        layer("Glass", "clear_glass", glass), layer("Fruit", "fruit", berry, rough=.3), layer("Cheese_yoghurt", "cheese", cream, rough=.35), layer("Spice_granola", "bread", gran, rough=.7)], DISH


# ---------------------------------------------------------------- hush puppies
@piece("hush_puppies")
def hush_puppies():
    # six fried cornmeal balls of 5.5 cm on a 21 cm plate
    r = random.Random(12)
    balls, dark = [], []
    spots = [(-.047, .034, -.028), (.020, .034, -.052), (-.050, .033, .030), (.054, .034, .000), (.004, .033, .046), (-.002, .072, -.004)]
    for i, (x, y, z) in enumerate(spots):
        c = ("#d8872c", "#c97522", "#df9234")[i % 3]; d = r.uniform(.052, .056)
        kids = [E("core", [0, 0, 0], [d, d*r.uniform(.9, .96), d*r.uniform(.95, 1.02)], c)]
        for k in range(16):
            v = 1-2*(k+.5)/16; q = math.sqrt(1-v*v); a = k*137.5+i*40; R = d*.40
            kids.append(ball(f"n{k}", P(R*q*cs(a), R*v*.93, R*q*sn(a)), round(d*r.uniform(.22, .28), 5), c, blend=.0035))
        balls.append(grp(f"ball{i}", kids, at=P(x, y, z)))
        for k in range(4):
            v = r.uniform(.0, .9); q = math.sqrt(1-v*v); a = r.uniform(0, 180); R = d*.503
            dark.append(ball(f"f{i}_{k}", P(x+R*q*cs(a), y+R*v*.93, z+R*q*sn(a)), [.0062, .0050, .0062], "#8c4a16"))
    return "Hush puppies: a pile of rough golden fried cornmeal balls on a plate", [stone(plate(.108)), layer("Dough", "dough", balls, rough=.7), layer("Dough_brown", "dough", dark, rough=.65)], DISH


# ---------------------------------------------------------------- lobster roll
@piece("lobster_roll")
def lobster_roll():
    # split-top bun 18 cm on a 23 cm plate
    r = random.Random(17); W, Rd = "#f6dccd", "#d9432c"
    bun = split_roll(.182, .034, "#d58a30", "#f4dba2")
    white = [tube("bed", [[-.062, .042, 0, .013], [0, .045, 0, .017], [.062, .042, 0, .013]], W)]
    red = []
    for i in range(30):
        x = -.068+.136*((i*7) % 30)/29+r.uniform(-.004, .004); z = r.uniform(-.015, .015)
        y = .057-abs(z)*.25-(x*x)*.8+r.uniform(-.002, .006)
        rot = [r.randint(-35, 35), r.randint(0, 180), r.randint(-35, 35)]
        white.append(E(f"m{i}", [x, y, z], [r.uniform(.017, .023), .012, .012], (W, "#fbece2", "#f2c9b8")[i % 3], rot=rot, blend=.001))
        if i % 3 == 0:
            red.append(E(f"skin{i}", [x, y+.0042, z+.001], [.014, .0065, .0095], (Rd, "#e4664a")[i % 2], rot=rot, blend=.001))
    # two whole claw pieces on top
    for i, (x, z, a) in enumerate(((-.030, .004, 25), (.032, -.002, 160))):
        red.append(at_(f"claw{i}", [E("palm", [0, 0, 0], [.030, .016, .020], Rd), tube("finger", [[.010, 0, .004, .006], [.022, .001, .007, .0042], [.030, 0, .001, .0018]], Rd, blend=.003),
                                    tube("thumb", [[.008, 0, -.006, .0042], [.018, 0, -.008, .003], [.024, 0, -.004, .0016]], Rd, blend=.002)], x, .066, z, a))
        white.append(E(f"stub{i}", [x-.010*cs(a), .063, z+.010*sn(a)], [.022, .015, .018], W, blend=.002))
    chive = [bx(f"ch{i}", -.0045, .0045, 0, .0035, -.0022, .0022, "#5d9a2c") for i in range(0)]
    for i, (x, y, z, a) in enumerate(((-.052, .0635, .006, 30), (-.006, .0685, .010, -50), (.012, .0675, -.008, 70), (.052, .062, .004, 10), (-.020, .066, -.008, 100))):
        chive.append(box(f"ch{i}", P(x, y, z), [.010, .0035, .0035], "#5d9a2c", rotate=[0, a, 12], round=.4))
    g = lambda n, k: grp(n, k, at=[0, .007, 0], rotate=[0, 32, 0])
    flecks = [box(f"p{i}", P(x, .0074, z), [.008, .0024, .005], "#5d9a2c", rotate=[0, a, 0], round=.5) for i, (x, z, a) in enumerate(((.050, .060, 20), (.062, .050, 80), (.038, .074, -30)))]
    return "Lobster roll: chunks of claw meat heaped in a split-top bun on a plate", [stone(plate(.118)), layer("Bread", "bread", [g("bun", [bun])]),
        layer("Fish", "fish", [g("meat", white)], rough=.4), layer("Fish_shell", "fish", [g("red", red)], rough=.4), layer("Herb", "herb", [g("chives", chive)]+flecks)], DISH


# ---------------------------------------------------------------- shrimp cocktail
@piece("shrimp_cocktail")
def shrimp_cocktail():
    # coupe 11 cm across and 11.5 cm high, six shrimp hooked over the rim
    G = "#e2edf0"
    glass = [lathe("foot", [0, 0, 0], [[.036, 0], [.037, .003], [.022, .007], [.008, .012], [.0062, .030], [.009, .040], [.0062, .046], [.008, .056]], G),
             shell("bowl", [[.009, .054], [.024, .061], [.042, .082], [.0555, .115]], .0028, G, floor=.006), torus("lip", [0, .115, 0], .0542, .0017, G)]
    sauce = [lathe("sauce", [0, 0, 0], [[.008, .0605], [.0215, .0645], [.039, .083], [.0495, .106]], "#b7241c")]
    r = random.Random(2)
    for i in range(14):
        q = .040*math.sqrt((i+.5)/14); a = i*137.5
        sauce.append(E(f"lump{i}", [q*cs(a), .106, q*sn(a)], [.016, r.uniform(.005, .008), .016], ("#b7241c", "#c93424")[i % 2], blend=.004))
    flesh, stripe, tails = [], [], []
    # (radius, height, thickness) from the fat end inside the glass, over the rim, down to the tail
    path = [(.033, .104, .0095), (.042, .123, .0125), (.057, .132, .0130), (.071, .124, .0120), (.077, .108, .0105), (.075, .093, .0085), (.068, .082, .0060)]
    def along(s):
        j = min(int(s), len(path)-2); f = s-j
        return [path[j][q]*(1-f)+path[j+1][q]*f for q in range(3)]
    for k, (a, lift) in enumerate(((62, 0), (116, -.003), (172, .002), (8, .001), (222, 0), (268, -.002))):
        body, bands = [], []
        for i in range(10):
            s = i*(len(path)-1)/9; q, y, t = along(s); tw = .012*math.sin(math.pi*i/9)
            body.append(ball(f"seg{i}", P(q, y+lift, tw), round(t*1.9, 5), "#f5a583" if i % 2 else "#fbc4a8", blend=.0012))
        for i in (2, 4, 6):
            s = (i+.5)*(len(path)-1)/9; q, y, t = along(s); tw = .012*math.sin(math.pi*(i+.5)/9)
            q2, y2, _ = along(s+.15); el = math.degrees(math.atan2(y2-y, q2-q))
            bands.append(cyl(f"band{i}", P(q, y+lift, tw), t*.97, .0028, "#ef6f45", axis="x", rotate=[0, 0, round(el, 1)], round=.6))
        fan = [tube("stem", [[.069, .083+lift, 0, .0055], [.063, .075+lift, 0, .0042]], "#ea6436")]
        for j, s in enumerate((-1, 0, 1)):
            fan.append(tube(f"fin{j}", [[.065, .078+lift, 0, .0035], [.058, .068+lift, s*.008, .0052], [.051-(s == 0)*.002, .060+lift+abs(s)*.004, s*.015, .0016]], "#e2502a" if s else "#ee7444", blend=.002))
        flesh.append(grp(f"s{k}", body, rotate=[0, -a, 0])); stripe.append(grp(f"b{k}", bands, rotate=[0, -a, 0])); tails.append(grp(f"t{k}", fan, rotate=[0, -a, 0]))
    # lemon wedge astride the rim, back right
    def half(n, rr, th, c): return grp(n, [cyl("d", [0, 0, 0], rr, th, c, axis="z", round=.25), bx("keep", -.05, .05, 0, .05, -.05, .05, c, mode="intersect", blend=.002)])
    lemon = [grp("wedge", [half("peel", .027, .014, "#f3c51d"), grp("pith", [half("p", .023, .0154, "#fbf0b8")]), grp("pulp", [half("q", .020, .0164, "#f5d93a")]),
                           *[box(f"rib{i}", P(.010*cs(q), .010*sn(q), 0), [.020, .0014, .0172], "#fbf0b8", rotate=[0, 0, q]) for i, q in enumerate((45, 90, 135))]],
                 at=[.034, .112, -.042], rotate=[0, 40, 22])]
    return "Shrimp cocktail: six shrimp hooked over a glass of red cocktail sauce with a lemon wedge", [
        layer("Glass", "clear_glass", glass), layer("Vegetable_sauce", "vegetable", sauce, rough=.25), layer("Fish", "fish", flesh, rough=.4),
        layer("Fish_stripes", "fish", stripe, rough=.4), layer("Fish_tail", "fish", tails, rough=.4), layer("Fruit", "fruit", lemon, rough=.45)], DISH


# ---------------------------------------------------------------- pot roast
def chunk(n, at, size, c, rot, seed, grooves=3):
    """Braised meat: a soft lumpy block with its grain cut in."""
    r = random.Random(seed); w, h, d = size
    k = [box("block", [0, 0, 0], P(w, h, d), c, round=.55)]
    for i in range(6):
        k.append(E(f"l{i}", [r.uniform(-.3, .3)*w, r.uniform(-.22, .22)*h, r.uniform(-.3, .3)*d], [w*.45, h*.62, d*.45], c, blend=.008))
    k.append(grp("grain", [box(f"g{i}", P(-w*.34+w*.68*i/(grooves-1), h*.45, 0), P(.0045, h*.45, d*1.3), "#4a2412", rotate=[0, 24, 14]) for i in range(grooves)], mode="seam", blend=.003))
    return grp(n, k, at=P(*at), rotate=list(rot))

def carrot(n, at, yaw, tilt, L=.052, R=.0105):
    return at_(n, [lathe("c", [0, -L/2, 0], [[R*.55, 0], [R*.82, L*.07], [R, L*.82], [R*.8, L*.95], [R*.45, L]], "#e9761d", rotate=[0, 0, 0])], *at, a=yaw, tilt=tilt)

@piece("pot_roast")
def pot_roast():
    # wide bowl 25 cm across, 7.5 cm high; two chunks of beef in gravy with carrots and potatoes
    C, RIM = "#e8e0cf", "#a9825a"
    bowl = [shell("bowl", [[.062, 0], [.068, .008], [.100, .026], [.119, .050], [.125, .075]], .008, C, floor=.012), torus("lip", [0, .0745, 0], .121, .0046, RIM)]
    gravy = [lathe("gravy", [0, 0, 0], [[.060, .011], [.094, .029], [.110, .050]], "#8a4a18")]
    meat = [chunk("big", [-.022, .068, .010], (.082, .050, .068), "#6e361c", [6, 25, -6], 3, 4),
            chunk("side", [.040, .068, -.022], (.068, .048, .060), "#7d401f", [-8, -35, 16], 5),
            chunk("back", [-.012, .058, -.050], (.055, .036, .042), "#5f2e18", [0, 10, 0], 8)]
    veg = [carrot("c0", (.040, .055, .062), 68, 90, .060, .012), carrot("c1", (-.082, .056, -.004), -20, 84, .050), carrot("c2", (.082, .058, .006), 160, 74, .048),
           carrot("c3", (-.056, .055, -.058), 50, 90, .044), carrot("c4", (-.076, .054, .038), 35, 96, .040, .0095), carrot("c5", (.074, .054, -.050), -40, 88, .042, .010)]
    pot = [E(f"p{i}", [x, y, z], s, "#b9742e", rot=[8, a, 12]) for i, (x, y, z, s, a) in enumerate(((-.040, .057, .066, [.046, .034, .036], 30), (.014, .052, .080, [.030, .024, .028], -10), (.082, .055, .034, [.034, .030, .036], 0)))]
    herb = [tube("stem", [[-.038, .092, .014, .0016], [-.018, .100, .006, .0016], [.004, .098, -.004, .0014]], "#4f7a26")]
    for i, (x, y, z, a) in enumerate(((-.032, .095, .012, 40), (-.024, .098, .009, -50), (-.015, .100, .005, 70), (-.006, .100, .001, -30), (.004, .098, -.004, 20))):
        for s in (-1, 1):
            herb.append(E(f"l{i}{s}", [x+s*.004*sn(a), y+.001, z+s*.006*cs(a)], [.0045, .0032, .016], "#5f9430" if i % 2 else "#4f7a26", rot=[-10, a+s*45, 0]))
    return "Pot roast: two chunks of braised beef with carrots and potatoes in gravy in a wide stoneware bowl", [
        stone(bowl), layer("Vegetable_gravy", "vegetable", gravy, rough=.18), layer("Beef", "beef", meat, rough=.45), layer("Vegetable", "vegetable", veg+pot, rough=.4), layer("Herb", "herb", herb)], DISH


# ---------------------------------------------------------------- brisket
@piece("brisket")
def brisket():
    # plate 31 cm; the joint 17 x 10 x 7.5 cm with its cut face to the front left, three slices fanned before it
    BK, BK2, PINK, ROSE, CRUMB = "#43221a", "#6a3018", "#d8707a", "#a9544a", "#7a3a20"
    r = random.Random(31)
    def lx(n, x0, x1, y0, y1, z0, z1, c, round_): return bx(n, x0, x1, y0, y1, z0, z1, c, round=round_)
    crust = [lx("joint", -.085, .095, -.012, .078, -.052, .052, BK, .62)]
    for i in range(16):
        x = -.062+.140*(i % 8)/7+r.uniform(-.006, .006); z = (-.022, .022)[i//8]+r.uniform(-.008, .008)
        crust.append(E(f"lump{i}", [x, .064+r.uniform(-.003, .004), z], [.036, .028, .038], (BK, BK2, "#341a14")[i % 3], blend=.007))
    crust.append(grp("score", [box(f"g{i}", P(-.035+.036*i, .080, 0), [.0055, .020, .13], "#2a140e", rotate=[0, -18, 0]) for i in range(4)], mode="seam", blend=.004))
    crust.append(bx("cut", -.2, -.064, -.05, .2, -.1, .1, BK, mode="sub"))
    crust.append(bx("floor", -.2, .2, -.1, 0, -.1, .1, BK, mode="sub"))
    ring_ = [lx("pink", -.0652, -.0600, .0045, .069, -.043, .043, PINK, .2)]
    core = [lx("rose", -.0662, -.0610, .014, .059, -.033, .033, ROSE, .2),
            E("fat", [-.0662, .046, .006], [.0016, .007, .044], "#e9b7a8", rot=[14, 0, 0]), E("fat2", [-.0662, .028, -.008], [.0016, .005, .036], "#d98f88", rot=[-8, 0, 0])]
    g = lambda n, k: grp(n, k, at=[.030, .007, -.038], rotate=[0, 30, 0])
    crust, ring_, core = [g("j", crust)], [g("jr", ring_)], [g("jc", core)]
    for i, (x, z, a, y, L) in enumerate(((-.040, .014, 14, .0105, .122), (-.046, .050, 22, .0150, .128), (-.040, .086, 30, .0125, .120))):
        def ov(n, l, w, h, yy, c, rr=.9): return box(n, P(0, yy, 0), P(l, h, w), c, round=rr)
        wob = lambda n, l, w, h, yy, c: grp(n, [ov("a", l, w, h, yy, c, 1), E("b", [-l*.17, yy, .003], [l*.55, h, w*1.08], c, blend=.008), E("d", [l*.22, yy, -.003], [l*.46, h, w*1.02], c, blend=.008)])
        pose = dict(at=P(x, y, z), rotate=[9, a, 0])
        crust.append(grp(f"s{i}", [wob("o", L, .046, .011, 0, BK)], **pose))
        ring_.append(grp(f"p{i}", [wob("o", L-.012, .036, .0035, .0046, PINK)], **pose))
        core.append(grp(f"c{i}", [wob("o", L-.032, .022, .0032, .0054, "#c0666a" if i != 1 else ROSE), E("fat", [.006, .0070, -.002], [L*.5, .0016, .0045], "#e9b7a8", rot=[0, -5, 0])], **pose))
    crumbs = [box(f"cr{i}", P(x, .0095, z), [s, s*.8, s], CRUMB, rotate=[0, a, 0], round=.4) for i, (x, z, s, a) in enumerate(((.078, .050, .009, 20), (.092, .036, .006, 50), (.070, .066, .006, 5), (.088, .058, .005, 35), (.060, .060, .0045, 70)))]
    return "Smoked brisket: a joint with dark bark and a pink smoke ring, three slices fanned before it, on a plate", [
        stone(plate(.150)), layer("Beef_bark", "beef", crust+crumbs, rough=.6), layer("Beef_ring", "beef", ring_, rough=.4), layer("Beef", "beef", core, rough=.4)], DISH


# ---------------------------------------------------------------- pulled pork sandwich
@piece("pulled_pork_sandwich")
def pulled_pork_sandwich():
    # brioche bun 11 cm, sandwich 10 cm high on an 18 cm plate
    r = random.Random(14)
    heel = [lathe("heel", [0, .007, 0], [[.046, 0], [.054, .006], [.056, .014], [.052, .021]], "#d18a34"), cyl("crumb", [0, .0275, 0], .050, .004, "#efd59c", round=.3)]
    core = [E("heap", [0, .044, 0], [.090, .036, .090], "#7a3416")]
    cols = ("#8c3c18", "#a9521f", "#6f2c12", "#b9662a")
    strands = []
    for i in range(38):
        if i < 28:   # round the rim, hanging out over the heel
            a = i*360/28+r.uniform(-7, 7); q = r.uniform(.038, .050); y = .033+.024*((i*3) % 5)/4
            da = r.uniform(25, 55)*(1 if i % 2 else -1)
            pts = [[q*.86*cs(a-da*.5), y+r.uniform(.000, .008), q*.86*sn(a-da*.5), .0028],
                   [(q+.012)*cs(a), y+r.uniform(-.003, .004), (q+.012)*sn(a), .0038],
                   [(q+r.uniform(-.002, .012))*cs(a+da*.6), y-r.uniform(.001, .010), (q+.004)*sn(a+da*.6), .0022]]
        else:
            a = i*97; x, z = .022*cs(a), .022*sn(a); b = r.uniform(0, 180); L = .028
            pts = [[x-L*cs(b), .052, z-L*sn(b), .0028], [x, .062+r.uniform(-.002, .002), z, .0038], [x+L*cs(b), .050, z+L*sn(b), .0022]]
        strands.append(tube(f"s{i}", [[round(v, 5) for v in p] for p in pts], cols[i % 4]))
    onion = [torus(f"ring{i}", [x, y, z], .014, .0026, "#e8c57c", rotate=[t, a, 6]) for i, (x, y, z, t, a) in enumerate(((-.012, .061, .040, 22, 10), (.024, .060, .034, 18, -20)))]
    lid = grp("lid", [top_bun(0, R=.057, H=.040, c="#c9731f")], at=[-.002, .0615, -.004], rotate=[-7, 0, -3])
    return "Pulled pork sandwich: shredded pork in sauce and onion rings in a glossy brioche bun", [stone(plate(.092)), layer("Bread", "bread", heel+[lid], rough=.35),
        layer("Pork", "pork", core+strands, rough=.35), layer("Vegetable", "vegetable", onion, rough=.35)], DISH


# ---------------------------------------------------------------- breakfast burrito
def burrito_half(n, L, seed):
    """Lies along +z, cut face at z = 0, closed end at z = -L; axis on y = 0. Returns tortilla, spots, egg, meat, pepper."""
    r = random.Random(seed); R = .030; T = "#f1dcae"
    def turned(name, kids): return grp(name, kids, at=[0, 0, -L], rotate=[90, 0, 0])
    tort = [turned("wrap", [lathe("skin", [0, 0, 0], [[R*.45, 0], [R*.80, .006], [R*.97, .018], [R, .035], [R*1.01, L]], T),
                            cyl("mouth", [0, L, 0], R-.0036, .012, T, mode="sub", round=0)])]
    tort.append(grp("flap", [tube("edge", [[-.024, .0185, -L+.014, .0022], [-.006, .0298, -L*.6, .0026], [.016, .0262, -L*.3, .0024], [.028, .0125, -.008, .0022]], "#f6e6c0")]))
    spots = [E(f"sp{i}", [(R-.0008)*cs(a), (R-.0008)*sn(a), z], [s, .0032, s*.8], "#c98f4a", rot=[0, 0, a-90]) for i, (a, z, s) in
             enumerate(((70, -L*.35, .014), (100, -L*.68, .011), (45, -L*.18, .008), (130, -L*.3, .009), (20, -L*.55, .012), (160, -L*.6, .010), (85, -L*.15, .006)))]
    egg = [cyl("fill", [0, 0, -.009], R-.0030, .010, "#e9b23c", axis="z", round=.2)]
    meat, pep = [], []
    for i in range(18):
        q = .022*math.sqrt((i+.5)/18); a = i*137.5+seed*31; x, y = q*cs(a), q*sn(a); z = -.0045+r.uniform(-.0015, .0015)
        if i % 3 == 0: egg.append(E(f"e{i}", [x, y, z+.0004], [.017, .013, .009], "#f8c822", rot=[0, 0, r.randint(0, 180)], blend=.0015))
        elif i % 7 == 1: pep.append(box(f"v{i}", P(x, y, z+.001), [.008, .0045, .006], "#c73a22", rotate=[0, 0, r.randint(0, 180)], round=.4))
        else: meat.append(E(f"m{i}", [x, y, z], [r.uniform(.008, .011), r.uniform(.007, .010), .008], ("#8a4020", "#6d3019", "#a85a2c")[i % 3]))
    return tort, spots, egg, meat, pep

@piece("breakfast_burrito")
def breakfast_burrito():
    # plate 23 cm, two halves of 9 cm, 6 cm thick
    a = burrito_half("a", .098, 2); b = burrito_half("b", .098, 5)
    out = []
    for k in range(5):
        out.append([grp("front", a[k], at=[.008, .0372, .062], rotate=[0, -26, 0]),
                    grp("back", [grp("tip", b[k], rotate=[-16, 0, 0])], at=[-.004, .052, -.012], rotate=[0, 34, 0])])
    return "Breakfast burrito cut in two, showing egg, sausage and pepper, on a plate", [stone(plate(.118)), layer("Dough", "dough", out[0], rough=.65),
        layer("Dough_brown", "dough", out[1], rough=.6), layer("Cheese_egg", "cheese", out[2], rough=.45), layer("Pork", "pork", out[3], rough=.5), layer("Vegetable", "vegetable", out[4], rough=.45)], DISH


# ---------------------------------------------------------------- cereal bowl
@piece("cereal_bowl")
def cereal_bowl():
    # bowl 16.5 cm across, 8 cm high; flakes and strawberry slices in milk
    C, RIM = "#e6e0d2", "#a98a64"
    bowl = [shell("bowl", [[.040, 0], [.044, .008], [.062, .018], [.078, .043], [.083, .078]], .0062, C, floor=.012), torus("lip", [0, .0775, 0], .0798, .0036, RIM)]
    milk = [lathe("milk", [0, 0, 0], [[.038, .011], [.056, .019], [.072, .043], [.0755, .062]], "#f4f0e4")]
    r = random.Random(23); flakes = []
    spots = []
    for i in range(44):
        q = .057*math.sqrt((i+.5)/44); a = i*137.5
        spots.append((q*cs(a)+.006, .0635+(1-(q/.06)**2)*.008+r.uniform(-.001, .002), q*sn(a)-.006))
    spots += [(r.uniform(-.026, .030), .075+r.uniform(-.002, .003), r.uniform(-.028, .022)) for _ in range(10)]
    for i, (x, y, z) in enumerate(spots):
        c = ("#d99a42", "#c8842f", "#e5ae55")[i % 3]; a = r.randint(0, 180)
        flakes.append(grp(f"f{i}", [E("a", [0, 0, 0], [.022, .0046, .017], c), E("b", [.006, .0012, .004], [.014, .0042, .013], c, blend=.001)],
                          at=P(x, y, z), rotate=[r.randint(-26, 26), a, r.randint(-26, 26)]))
    skin, flesh, pale = [], [], []
    for i, (x, y, z, a, t) in enumerate(((-.040, .0765, .008, -75, 10), (.026, .083, -.026, 55, 16), (.020, .0815, .026, -22, 12))):
        def heart(n, s, h, yy, c): return grp(n, [E("round", [-.007*s, yy, 0], [.026*s, h, .030*s], c), E("mid", [.003*s, yy, 0], [.024*s, h, .023*s], c, blend=.006), E("tip", [.014*s, yy, 0], [.016*s, h, .010*s], c, blend=.008)])
        pose = dict(at=P(x, y, z), rotate=[t, a, 4])
        skin.append(grp(f"s{i}", [heart("o", 1.06, .0075, 0, "#c81f26")], **pose))
        flesh.append(grp(f"p{i}", [heart("o", .84, .0030, .0031, "#ee6660")], **pose))
        pale.append(grp(f"c{i}", [E("core", [-.001, .0046, 0], [.019, .0014, .0075], "#fbd3c4")], **pose))
    return "Bowl of cereal: flakes and strawberry slices in milk", [stone(bowl), layer("Cheese_milk", "cheese", milk, rough=.25),
        layer("Bread_flakes", "bread", flakes, rough=.55), layer("Fruit", "fruit", skin+flesh+pale, rough=.35)], DISH


# ---------------------------------------------------------------- fruit tart
@piece("fruit_tart")
def fruit_tart():
    # tart 11 cm across with a fluted crust 3 cm high on a 17 cm plate
    CR, CD = "#dca452", "#c4853a"
    crust = [lathe("shellb", [0, .007, 0], [[.043, 0], [.047, .004], [.056, .030]], CR)]
    flutes = [cyl(f"fl{i}", P(.0574*cs(i*15), .024, .0574*sn(i*15)), .0044, .05, CD, mode="sub") for i in range(24)]
    crust += [grp("flutes", flutes, mode="sub", blend=.002), torus("edge", [0, .036, 0], .0520, .0032, CR), cyl("well", [0, .041, 0], .050, .016, CD, mode="sub", round=0)]
    custard = [cyl("custard", [0, .032, 0], .0505, .006, "#f3cf55", round=.3), E("mound", [0, .033, 0], [.088, .018, .088], "#f3cf55")]
    orange, pith, kiwi, kpale, seeds, blue, red, rpale, green = [], [], [], [], [], [], [], [], []
    for i, (x, y, z, a, t) in enumerate(((-.036, .046, -.004, 12, 34), (-.024, .048, .006, 4, 36), (-.012, .050, .016, -6, 34))):
        def half(n, rr, th, c): return grp(n, [cyl("d", [0, 0, 0], rr, th, c, axis="x", round=.25), bx("keep", -.05, .05, -.004, .05, -.05, .05, c, mode="intersect", blend=.001)])
        pose = dict(at=P(x, y-.006, z), rotate=[0, a+8, t])
        orange.append(grp(f"o{i}", [half("peel", .024, .0062, "#f08a14")], **pose))
        pith.append(grp(f"p{i}", [half("w", .0212, .0070, "#fbd98a")], **pose))
        orange.append(grp(f"q{i}", [half("pulp", .0192, .0078, "#f9a723")]+[box(f"rib{j}", P(0, .0095*sn(q), .0095*cs(q)), [.0084, .0012, .019], "#fbd98a", rotate=[-q, 0, 0]) for j, q in enumerate((45, 90, 135))], **pose))
    kp = dict(at=[.004, .048, .027], rotate=[38, -4, 0])
    kiwi.append(grp("kiwi", [cyl("skin", [0, 0, 0], .0232, .0070, "#8a7a2c", round=.3), cyl("flesh", [0, 0, 0], .0214, .0078, "#8cbc2e", round=.3)], **kp))
    kpale.append(grp("kheart", [cyl("heart", [0, 0, 0], .0078, .0086, "#e8efc0", round=.4)]+[box(f"ray{i}", [0, 0, 0], [.026, .0082, .0012], "#c8dc80", rotate=[0, i*36, 0]) for i in range(5)], **kp))
    seeds.append(grp("seeds", [ball(f"s{i}", P(.0122*cs(i*30), .0040, .0122*sn(i*30)), [.0026, .0018, .0026], "#1f2414") for i in range(12)], **kp))
    for i, (x, y, z) in enumerate(((.026, .049, -.002), (.040, .046, .010), (.028, .049, .016), (.008, .052, -.008), (.016, .046, .040), (.030, .043, .032))):
        blue.append(blueberry(f"b{i}", (x, y, z), .0142, tip=(25, 8*(i-2))))
    for i, (x, y, z, h, rz, rx) in enumerate(((-.022, .038, -.028, .038, 8, -6), (.034, .040, -.020, .034, -22, -8))):
        red.append(grp(f"straw{i}", [straw_body(h)]+[ball(f"seed{k}", P(q*cs(a), yy, q*sn(a)), .0026, "#e8c56a") for k, (yy, a, q) in enumerate(((h*.25, 60, h*.385), (h*.25, 120, h*.385), (h*.45, 90, h*.355), (h*.62, 55, h*.29), (h*.62, 125, h*.29)))], at=P(x, y, z), rotate=[rx, 0, rz]))
    hp = dict(at=[.004, .040, -.033], rotate=[-10, 0, -4])
    def slab(n, s, th, zz, c): return grp(n, [grp("body", [lathe("berry", [0, 0, 0], [[.0075*s, 0], [.018*s, .006], [.0195*s, .016], [.014*s, .032], [.006*s, .042], [.0018, .046*s]], c)]),
                                                bx("thin", -.03, .03, -.01, .06, -th, th, c, mode="intersect", blend=.001)], at=[0, (1-s)*.02, zz])
    red.append(grp("slice", [slab("o", 1, .0050, 0, "#cc2430")], **hp)); rpale.append(grp("sliceface", [slab("i", .76, .0012, .0048, "#f4a093"), E("core", [0, .022, .0062], [.007, .026, .0016], "#fbe3d6")], **hp))
    return "Fruit tart: fluted pastry with custard, orange slices, kiwi, blueberries and strawberries, on a plate", [
        stone(plate(.090)), layer("Dough", "dough", crust, rough=.65), layer("Sugar_custard", "sugar", custard, rough=.3), layer("Fruit_orange", "fruit", orange, rough=.3),
        layer("Fruit_pith", "fruit", pith+rpale, rough=.4), layer("Fruit_kiwi", "fruit", kiwi, rough=.3), layer("Fruit_kiwi_heart", "fruit", kpale, rough=.35),
        layer("Fruit_seeds", "fruit", seeds), layer("Fruit_blueberry", "fruit", blue, rough=.4), layer("Fruit_strawberry", "fruit", red, rough=.3)], DISH


# ---------------------------------------------------------------- lemon bar
@piece("lemon_bar")
def lemon_bar():
    # square 9 cm, 4 cm high, on a 19 cm plate
    r = random.Random(41); H = .045
    pose = dict(at=[0, .007, 0], rotate=[0, 32, 0])
    crust = [bx("base", -.045, .045, 0, .012, -.045, .045, "#d9ab62", round=.16)]
    for i in range(20):
        side, u = i % 4, -.036+.018*(i//4)+r.uniform(-.004, .004)
        x, z = [(u, .043), (.043, u), (u, -.043), (-.043, u)][side]
        crust.append(ball(f"cr{i}", P(x, r.uniform(.005, .009), z), round(r.uniform(.006, .009), 4), "#d9ab62", blend=.002))
    curd = [bx("curd", -.0448, .0448, .0112, .0385, -.0448, .0448, "#f7d32c", round=.14)]
    top = [bx("set", -.0446, .0446, .0375, .0415, -.0446, .0446, "#f9e27a", round=.6)]
    sugar = [bx("snow", -.0420, .0420, .0405, .0432, -.0420, .0420, "#fbf8ee", round=.8)]
    for i in range(34):
        x, z = r.uniform(-.040, .040), r.uniform(-.040, .040)
        sugar.append(E(f"d{i}", [x, .0430, z], [r.uniform(.006, .010), .0024, r.uniform(.006, .010)], "#fbf8ee"))
    g = lambda n, k: [grp(n, k, **pose)]
    loose = [E(f"o{i}", [x, .0074, z], [s, .0018, s], "#fbf8ee") for i, (x, z, s) in enumerate(((.052, .052, .007), (.064, .038, .004), (.040, .066, .0045), (.070, .022, .0035), (-.050, .058, .004), (.055, .062, .003), (.030, .072, .0035)))]
    return "Lemon bar: a square of shortbread and lemon curd dusted with sugar, on a plate", [stone(plate(.096)), layer("Dough", "dough", g("c", crust), rough=.75),
        layer("Sugar_curd", "sugar", g("l", curd)+g("t", top), rough=.35), layer("Sugar", "sugar", g("s", sugar)+loose, rough=.85)], DISH


# ---------------------------------------------------------------- chocolate fondue
@piece("chocolate_fondue")
def chocolate_fondue():
    # saucer 24 cm, pot 12 cm across and 10 cm high, skewers, dipped marshmallows and two strawberries; no burner
    C, CH, W = "#e3d3b4", "#4a2213", "#d9b074"
    px, pz = .000, -.020
    pot = [shell("pot", [[.046, .007], [.050, .012], [.057, .060], [.061, .106]], .0065, C, at=[px, 0, pz], floor=.010), torus("lip", [px, .1055, pz], .0578, .0040, C)]
    choc = [lathe("choc", [px, 0, pz], [[.042, .015], [.0505, .060], [.0540, .094]], CH),
            tube("swirl", [[px+.027, .0935, pz, .0038], [px, .0945, pz+.024, .004], [px-.021, .0945, pz, .0038], [px, .0945, pz-.016, .0034], [px+.012, .0945, pz, .003], [px, .095, pz+.008, .0026]], CH, blend=.004)]
    sticks = [rod("dip", (px-.002, .088, pz+.004), (px+.046, .172, pz-.020), .0028, W, round_=.6),
              rod("x1", (.055, .0125, .088), (.118, .040, -.030), .0028, W, round_=.6), rod("x2", (.033, .0118, .094), (.138, .0262, .006), .0028, W, round_=.6),
              rod("left", (-.070, .030, .048), (-.134, .058, .000), .0028, W, round_=.6)]
    # two dipped marshmallows, front left
    mallow = []
    for i, (x, z, a, y) in enumerate(((-.070, .048, 20, .030), (-.044, .074, -28, .0235))):
        mallow.append(box(f"m{i}", P(x, y, z), [.031, .031, .031], "#57281a", rotate=[0, a, 0], round=.45))
        choc.append(E(f"drip{i}", [x+.004, .0085, z+.006], [.040, .0050, .034], CH))
    red, green = [], []
    for i, (x, z, a) in enumerate(((.082, .012, 200), (.066, -.046, 120))):
        berry = [straw_body(.040)]+[ball(f"seed{k}", P(.0155*cs(q), .014, .0155*sn(q)), .0026, "#e8c56a") for k, q in enumerate(range(20, 340, 55))]
        pose = dict(at=P(x, .022, z), rotate=[0, a, 58])
        red.append(grp(f"b{i}", berry, **pose))
        green.append(grp(f"g{i}", [E("cap", [0, -.0005, 0], [.016, .005, .016], LEAF)]+[grp(f"s{k}", [E("leaf", [.0085, -.001, 0], [.018, .0042, .007], LEAF)], rotate=[0, k*60, -10]) for k in range(6)], **pose))
    return "Chocolate fondue: a pot of chocolate with skewers, dipped marshmallows and strawberries on a saucer", [
        stone(pot+plate(.120)), layer("Chocolate", "chocolate", choc, rough=.2), layer("Chocolate_dip", "chocolate", mallow, rough=.25), layer("Wood", "lumber", sticks),
        layer("Fruit", "fruit", red, rough=.3), layer("Leaf", "leaf", green)], DISH


# ---------------------------------------------------------------- chocolate strawberries
COAT = [[.0040, -.0016], [.0095, .0015], [.0180, .007], [.0232, .017], [.0236, .026], [.0220, .031]]
RED = [[.006, 0], [.019, .006], [.0225, .018], [.0228, .028], [.0205, .040], [.0165, .049], [.008, .0545]]

def dipped(n, at, rot, seed):
    """Berry 5.5 cm standing on its dipped tip (y = 0), crown up."""
    red = [lathe("fruit", [0, 0, 0], RED, "#cf2a28")]
    seeds = [ball(f"s{i}", P(q*cs(a), y, q*sn(a)), .0028, "#efd070") for i, (y, q, a) in enumerate(
        (y, q, a0+51*k) for y, q, a0 in ((.038, .0211, 0), (.047, .0175, 25)) for k in range(7))]
    coat = [lathe("coat", [0, 0, 0], COAT, "#43200f")]
    white = [grp("stripes", [lathe("skin", [0, 0, 0], [[r+.0008, y] for r, y in COAT[:-1]]+[[.0229, .0302]], "#f6ecd4"),
                             grp("slabs", [box("s", [0, 0, 0], [.08, .0022, .08], "#f6ecd4", repeat=lin(1, 4, 1, 0, .0078, 0))], at=[0, .0165, 0], rotate=[14, 0, 20], mode="intersect")])]
    leaves = [cyl("hub", [0, .0550, 0], .0085, .0045, LEAF, round=.4)]
    for i in range(7):
        a = i*360/7+seed*17
        leaves.append(tube(f"l{i}", [[.004*cs(a), .0552, .004*sn(a), .0032], [.0145*cs(a+7), .0565, .0145*sn(a+7), .0038], [.025*cs(a), .0525+.009*(i % 2), .025*sn(a), .0012]], LEAF, blend=.001))
    leaves.append(tube("stalk", [[0, .055, 0, .0028], [.001, .064, 0, .0022], [.006, .069, .001, .0022]], "#6a9a34"))
    w = lambda nm, s: grp(n+nm, s, at=P(*at), rotate=list(rot))
    return w("r", red), w("s", seeds), w("c", coat), w("w", white), w("l", leaves)

@piece("chocolate_strawberries")
def chocolate_strawberries():
    # four berries on a 19 cm plate: one upright at the back, two leaning out, one tipped forward in front
    bs = [dipped("a", (.000, .0085, -.038), (-4, 0, 3), 1), dipped("b", (-.030, .016, .000), (6, 0, 34), 2),
          dipped("c", (.036, .016, -.002), (4, 0, -36), 3), dipped("d", (-.002, .022, .058), (-62, 0, -16), 4)]
    g = lambda i: [b[i] for b in bs]
    drops = [E(f"drop{i}", [x, .0078, z], [s, .0034, s*.75], "#43200f") for i, (x, z, s) in enumerate(((-.046, .048, .012), (.052, .040, .015), (.058, .030, .008)))]
    return "Chocolate strawberries: four berries standing round, half dipped and striped with white chocolate, on a plate", [
        stone(plate(.098)), layer("Fruit", "fruit", g(0), rough=.3), layer("Fruit_seeds", "fruit", g(1)), layer("Chocolate", "chocolate", g(2)+drops, rough=.22),
        layer("Chocolate_white", "chocolate", g(3), rough=.35), layer("Leaf", "leaf", g(4))], DISH


# ---------------------------------------------------------------- candied orange
@piece("candied_orange")
def candied_orange():
    # four slices 8 cm across, 7 mm thick, overlapping on a 21 cm plate
    rind, pith, pulp, ribs, sugar = [], [], [], [], []
    r = random.Random(19)
    for i, (x, y, z, rx, rz, a) in enumerate(((-.028, .0108, -.040, 0, 0, 10), (.030, .0148, -.028, 4, -5, 40), (-.030, .0165, .026, -5, 6, -8), (.031, .0238, .030, -7, -8, 25))):
        pose = dict(at=P(x, y, z), rotate=[rx, 0, rz])
        rind.append(grp(f"r{i}", [cyl("peel", [0, 0, 0], .041, .0074, "#ee7a0c", round=.6)], **pose))
        pith.append(grp(f"w{i}", [cyl("pith", [0, .0005, 0], .0360, .0074, "#fccb6a", round=.3)], **pose))
        segs = [cyl("pulp", [0, .0012, 0], .0322, .0074, "#f89416", round=.3)]
        segs.append(grp("cuts", [box(f"c{k}", [0, .0055, 0], [.069, .0034, .0024], "#fccb6a", rotate=[0, a+36*k, 0]) for k in range(5)], mode="seam", blend=.0008))
        pulp.append(grp(f"p{i}", segs, **pose))
        ribs.append(grp(f"s{i}", [cyl("core", [0, .0048, 0], .0055, .0016, "#fddc92", round=.5)]+[box(f"rib{k}", [0, .0046, 0], [.063, .0012, .0015], "#fddc92", rotate=[0, a+36*k, 0]) for k in range(5)], **pose))
        grains = []
        for k in range(9):
            q = r.uniform(.012, .038); t = r.uniform(0, 360)
            grains.append(box(f"g{k}", P(q*cs(t), .0050, q*sn(t)), [.0026, .0022, .0026], "#fff6e0", rotate=[0, r.randint(0, 90), 0], round=.3))
        sugar.append(grp(f"g{i}", grains, **pose))
    return "Candied orange slices, sugared and overlapping on a plate", [stone(plate(.105)), layer("Fruit_peel", "fruit", rind, rough=.3), layer("Fruit_pith", "fruit", pith, rough=.3),
        layer("Fruit", "fruit", pulp, rough=.2), layer("Fruit_ribs", "fruit", ribs, rough=.3), layer("Sugar", "sugar", sugar, rough=.4)], dict(DISH, **{"is": "candied_orange"})


# ---------------------------------------------------------------- coconut half
@piece("coconut_half")
def coconut_half():
    # half a coconut 12 cm across, cup tipped toward the viewer
    BR, BD, WH = "#80502c", "#5c381e", "#f7f4ea"
    W, D = .122, .116
    def bowl(n, w, d, c): return E(n, [0, 0, 0], [w, d, w], c)
    def top(c, y): return bx("top", -.1, .1, y, .1, -.1, .1, c, mode="sub")
    grooves = grp("grooves", [box(f"g{i}", [0, -.035, 0], [.0030, .085, .16], BD, rotate=[0, i*22.5, 0]) for i in range(8)], mode="seam", blend=.0022)
    husk = [bowl("out", W, D, BR), grooves, bowl("in", W-.011, D-.011, BD) | {"mode": "sub"}, top(BR, 0)]
    for i in range(14):
        a = i*360/14+9; y = -.012-.026*((i*5) % 7)/6; q = .061*math.sqrt(1-(y/.058)**2)-.0008
        husk.append(tube(f"fib{i}", [[q*cs(a), y+.008, q*sn(a), .0012], [(q+.0015)*cs(a+5), y-.002, (q+.0015)*sn(a+5), .0014], [(q-.002)*cs(a+9), y-.011, (q-.002)*sn(a+9), .0010]], "#a57442"))
    flesh = [bowl("meat", W-.010, D-.010, WH), bowl("hollow", W-.033, D-.036, WH) | {"mode": "sub"}, top(WH, .0026)]
    tip = 40
    # lowest point of the tipped shell is its back under side
    lift = math.sqrt((W/2*sn(tip))**2+(D/2*cs(tip))**2)-.0006
    g = lambda n, k: [grp(n, k, at=P(0, lift, 0), rotate=[tip, 0, 0])]
    return "Half a coconut: rough brown shell, thick white flesh, empty", [layer("Nut_shell", "wood", g("h", husk), rough=.9), layer("Fruit_flesh", "fruit", g("f", flesh), rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


run(__file__)
