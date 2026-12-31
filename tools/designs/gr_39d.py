"""Grow sheet 39, rows 7 and 8: dessert, snacks, bread, fries, nachos, burritos, pasta and cabbage rolls."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32c import heap, put
from gr_32d import at_, leaflet
OUT.clear()

DISH = {"mount": "surface", "setting": ["kitchen"]}
def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)
def glazed(shapes, name="Ceramic"): return layer(name, "ceramic", shapes, finish="glazed")


def plate(R, c="#e9e3d5", rim="#b48a60"):
    """Stoneware plate, the food stands on y = .007."""
    return [lathe("plate", [0, 0, 0], [[R*.66, 0], [R*.76, .003], [R*.95, .01], [R, .017]], c),
            lathe("well", [0, 0, 0], [[R*.7, .007], [R*.88, .013], [R*.975, .024]], c, mode="sub"),
            torus("lip", [0, .0164, 0], R-.0016, .0026, rim)]
def bowl(R, H, c="#ebe5d7", rim="#b48a60"):
    """Wide shallow bowl, its inner floor on y = .014."""
    prof = [[R*.55, 0], [R*.66, .006], [R*.86, H*.45], [R*.97, H*.75], [R, H]]
    return [shell("bowl", prof, .007, c, floor=.014), torus("lip", [0, H, 0], R-.0035, .0042, rim)]
def baking_dish(R, H, outer="#c9793a", inner="#efe7d6"):
    """Round oven dish with two flat ear handles at the sides, inner floor on y = .012."""
    out = [shell("dish", [[R*.8, 0], [R*.9, .006], [R*.97, H*.6], [R, H]], .0085, inner, floor=.012),
           torus("lip", [0, H, 0], R-.004, .0055, inner)]
    for s in (-1, 1):
        out.append(grp(f"ear{s+1}", [E("tab", [s*(R+.010), H-.006, 0], [.046, .013, .070], inner),
                                     cyl("keep", [0, H-.006, 0], R-.006, .05, inner, mode="sub")]))
    band = grp("band", [lathe("skin", [0, 0, 0], [[R*.815, .001], [R*.915, .007], [R*.982, H*.6], [R*1.004, H*.74]], outer),
                        lathe("core", [0, 0, 0], [[R*.76, -.01], [R*.87, .007], [R*.94, H*.6], [R*.955, H*.85]], outer, mode="sub")])
    return out+[band]


# ---------------------------------------------------------------- affogato
@piece("affogato")
def affogato():
    # glass 7.6 cm wide, 8 cm high, the scoop stands to 11 cm; the bands show through the glass wall
    G, V, K, D = "#dce8ec", "#f4e9cc", "#3d1d0c", "#a8601f"
    glass = [lathe("foot", [0, 0, 0], [[.028, 0], [.0305, .003], [.0315, .014]], G),
             shell("wall", [[.0345, .046], [.0358, .058], [.0375, .072]], .0028, G, floor=-1),
             torus("lip", [0, .072, 0], .0364, .0019, G)]
    cream = [lathe("low", [0, 0, 0], [[.0314, .0135], [.0332, .029]], V)]
    for i, (a, h) in enumerate(((75, .020), (20, .026), (140, .030), (250, .027), (320, .022))):
        cream.append(E(f"swirl{i}", [.024*cs(a), h+.006, .024*sn(a)], [.018, .016, .018], V, blend=.004))
    coffee = [lathe("shot", [0, 0, 0], [[.0333, .029], [.0338, .037], [.0346, .047]], K)]
    for i, (a, d) in enumerate(((62, .017), (105, .007), (30, .006), (180, .012), (290, .010))):
        coffee.append(E(f"run{i}", [.0317*cs(a), .031-d*.45, .0317*sn(a)], [.0075, d+.006, .0075], K, blend=.003))
    scoop = [E("scoop", [0, .083, 0], [.062, .058, .062], V), E("base", [0, .061, 0], [.060, .030, .060], V, blend=.008)]
    for i in range(8):
        a = i*45+12
        scoop.append(E(f"frill{i}", [.0255*cs(a), .0695+.002*(i % 3), .0255*sn(a)], [.019, .013, .019], V, blend=.006))
    pour = [E("cap", [.002, .1095, .002], [.034, .010, .030], D)]
    for i, (a, low, w) in enumerate(((35, .083, .0042), (78, .097, .0034), (160, .092, .0036), (300, .094, .0040))):
        c, sq = cs(a), sn(a); mid = (.111+low)/2
        pour.append(fine(f"drip{i}", [spl("s", [[.006*c, .1108, .006*sq, .0045], [.022*c, .1045, .022*sq, w], [.0300*c, mid-.002, .0300*sq, w*.6], [.0315*c, low-.004, .0315*sq, w]], D)], 10))
    pour.append(E("splash", [-.014, .1055, .012], [.016, .008, .013], D, blend=.004))
    return "Affogato: a scoop of vanilla in a short glass, espresso in the bottom and poured over", [layer("Glass", "clear_glass", glass), layer("Sugar_cream", "sugar", cream+scoop, rough=.55),
        layer("Chocolate_coffee", "chocolate", coffee+pour, rough=.25)], DISH


# ---------------------------------------------------------------- croquettes
def crumbs(n, L, r, c, seed, count, x0=None, x1=None):
    """Low bumps on a croquette lying along x, centred on the origin."""
    rng = random.Random(seed); out = []
    x0 = -L/2+r*.5 if x0 is None else x0; x1 = L/2-r*.5 if x1 is None else x1
    for i in range(count):
        x = x0+(x1-x0)*(i+.5)/count; a = i*137.5+rng.uniform(-15, 15); q = r*.91
        out.append(E(f"{n}{i}", [x, q*sn(a), q*cs(a)], [.011, .009, .009], c, blend=.004))
    return out
@piece("croquette")
def croquette():
    # plate 22 cm; a whole croquette 11 cm long, 4.6 cm thick, and one broken in two in front of it
    C, C2, I = "#e2992a", "#eeae40", "#fff0b8"
    L, r = .112, .0235
    body = [rod("core", [-L/2+r, 0, 0], [L/2-r, 0, 0], r, C, round_=1), *crumbs("bump", L, r, C2, 3, 34)]
    for s in (-1, 1): body.append(E(f"end{s+1}", [s*(L/2-r*.8), 0, 0], [r*1.7, r*1.9, r*1.9], C, blend=.008))
    whole = at_("whole", body+[bx("sole", -.1, .1, -.05, -r+.002, -.05, .05, C, mode="sub")], -.020, .007+r-.002, -.024, 34)
    crust, inside = [], []
    for k, (x, z, a) in enumerate(((-.036, .040, -32), (.040, .040, 250))):
        l = .056; rng = random.Random(9+k)
        sh = [rod("core", [-l/2+r, 0, 0], [l/2, 0, 0], r, C), E("end", [-l/2+r*.9, 0, 0], [r*1.8, r*1.98, r*1.98], C, blend=.008),
              *crumbs("bump", l, r, C2, 20+k, 14, -l/2+.012, l/2-.008),
]
        for i in range(6):
            t = i*60+rng.uniform(-20, 20)
            sh.append(E(f"tear{i}", [l/2+.001, r*cs(t), r*sn(t)], [.012, .010, .010], C, mode="sub", blend=.002))
        sh.append(bx("sole", -.1, .1, -.05, -r+.002, -.05, .05, C, mode="sub"))
        fill = [E("cream", [l/2, 0, 0], [.012, r*1.62, r*1.62], I)]
        for i in range(5):
            t = i*72+rng.uniform(-20, 20)
            fill.append(E(f"soft{i}", [l/2+.003+rng.uniform(-.001, .002), .009*cs(t), .009*sn(t)], [.010, .014, .014], I, blend=.005))
        crust.append(at_(f"half{k}", sh, x, .007+r-.002, z, a))
        inside.append(at_(f"fill{k}", fill, x, .007+r-.002, z, a))
    bits = [E(f"crumb{i}", [x, .0082, z], [.006, .0045, .0055], C2) for i, (x, z) in enumerate(((.008, .058), (.019, .050), (.004, .040), (.066, -.01)))]
    return "Two croquettes in a golden crumb coat, one broken open to its creamy filling, on a plate", [glazed(plate(.11)), layer("Bread", "bread", [whole, *crust, *bits], rough=.8),
        layer("Vegetable", "vegetable", inside, rough=.6)], DISH


# ---------------------------------------------------------------- pretzel sticks
@piece("pretzel_sticks")
def pretzel_sticks():
    # sticks 17 cm long, 1.3 cm thick, on a plate 22 cm; salt grains on top
    C = ["#bb661c", "#cc7826", "#aa5815"]; r = .0066; rng = random.Random(5)
    low = [(-.052, .000, 96), (-.031, .008, 92), (-.009, -.006, 89), (.014, .004, 93), (.037, -.004, 87), (.058, .006, 84)]
    mid = [(-.038, -.004, 94), (-.012, .006, 86), (.026, .000, 92)]
    top = [(.004, .004, 63)]
    sticks, salt = [], []
    for k, (rows, y) in enumerate(((low, .007+r), (mid, .007+r*2.75), (top, .007+r*4.6))):
        for i, (x, z, a) in enumerate(rows):
            L = rng.uniform(.158, .172) if k < 2 else .17
            if abs(x) > .045: L = .148
            col = C[(i+k) % 3]
            st = [rod("stick", [-L/2, 0, 0], [L/2, 0, 0], r, col, round_=1), E("knob", [L/2-.007, 0, 0], [.018, .0138, .0146], col, blend=.003)]
            sticks.append(at_(f"s{k}{i}", st, x, y, z, a))
            if k or i in (0, 5):
                gr = [bx(f"g{j}", t-.0026, t+.0026, r-.0018, r+.0022, q-.0022, q+.0022, "#f7f1e2", round=.4) for j, (t, q) in
                      enumerate((-L/2+L*(j+.6)/6+rng.uniform(-.006, .006), rng.uniform(-.002, .002)) for j in range(6))]
                salt.append(at_(f"salt{k}{i}", gr, x, y, z, a))
    return "A pile of salted pretzel sticks on a plate", [glazed(plate(.11)), layer("Bread", "bread", sticks, rough=.35), layer("Spice_salt", "spice", salt, rough=.5)], DISH


# ---------------------------------------------------------------- sourdough
@piece("sourdough_loaf")
def sourdough_loaf():
    # board 32 x 24 cm; round loaf 20 cm across, 12 cm high, its front cut off, one slice before it
    W, C, EAR, FL, CR, HO = "#c3925c", "#c07c2c", "#e2a84e", "#e6cf9e", "#fbe9bc", "#d8bd87"
    board = [bx("board", -.165, .165, 0, .016, -.125, .125, W, round=.3)]
    a, b, c, yc, zcut = .100, .082, .096, .040, .040
    def dome(n, col, d=0.0, **k):
        return [E(n, [0, yc, 0], [2*(a-d), 2*(b-d), 2*(c-d)], col, **k), bx("sole", -.2, .2, -.1, .008+d, -.2, .2, col, mode="sub", blend=.006)]
    def on(x, z, lift=0.0):
        return [x, yc+b*math.sqrt(max(1-(x/a)**2-(z/c)**2, 0))+lift, z]
    holes = [(-.050, .050, .013, .008), (-.018, .086, .009, .007), (.028, .060, .016, .010), (.058, .035, .008, .006), (-.030, .028, .008, .006), (.008, .034, .011, .007), (.048, .072, .007, .006)]
    crust = [*dome("dome", C), bx("front", -.2, .2, -.1, .2, zcut, .2, C, mode="sub", blend=.004),
             fine("slash", [spl("s", [[*on(x, z, .004), r] for x, z, r in ((-.066, -.026, .006), (-.030, .002, .012), (.020, .006, .012), (.064, -.022, .006))], C)], 1)]
    crust[-1] = grp("slash", [spl("s", [[*on(x, z+.014, -.002), r] for x, z, r in ((-.064, -.014, .004), (-.028, .012, .009), (.020, .016, .009), (.062, -.012, .004))], C)], mode="sub", blend=.004)
    ear = [fine("ear", [spl("s", [[*on(x, z, .003), r] for x, z, r in ((-.068, -.004, .0045), (-.030, .014, .0100), (.020, .017, .0100), (.066, -.006, .0045))], EAR)], 10),
           fine("bed", [spl("s", [[*on(x, z+.014, -.010), r] for x, z, r in ((-.056, -.012, .004), (-.024, .008, .007), (.018, .011, .007), (.052, -.012, .004))], "#e8bd72")], 10)]
    flour = []
    for i, pts in enumerate((((-.082, .010), (-.062, -.040), (-.020, -.064), (.030, -.062)), ((-.080, -.020), (-.050, -.060), (.000, -.078), (.048, -.054)),
                             ((.078, .016), (.070, -.028), (.046, -.056), (.014, -.076)), ((-.084, .030), (-.060, .026), (-.040, .030), (-.020, .036)))):
        flour.append(fine(f"line{i}", [spl("s", [[*on(x, z, -.0014), .0040] for x, z in pts], FL)], 10))
    face_ = grp("crumb", [*dome("disc", CR, .0065), bx("slab", -.2, .2, -.1, .2, zcut-.006, zcut+.0015, CR, mode="intersect"),
                          *[E(f"hole{i}", [x, y, zcut+.002], [w, h, .009], CR, mode="sub", blend=.001) for i, (x, y, w, h) in enumerate(holes)]])
    loaf = lambda shapes, n: at_(n, shapes, -.040, .016-.008, -.024, 14)
    def slab(n, w, d, t, y, col):
        return grp(n, [E("oval", [0, y, 0], [w, .06, d], col), bx("flat", -.2, .2, y-t/2, y+t/2, -.2, .2, col, mode="intersect", blend=.004),
                       bx("heel", -.2, .2, -.1, .2, d*.36, .2, col, mode="sub", blend=.012)])
    skin = slab("skin", .130, .116, .016, 0, C)
    soft = slab("soft", .116, .100, .0165, .0012, CR)
    soft["children"] += [E(f"pore{i}", [x, .0095, z], [w, .007, w*.8], CR, mode="sub", blend=.001) for i, (x, z, w) in enumerate(((-.028, -.010, .012), (.012, -.026, .009), (.026, .006, .014), (-.006, .016, .008), (-.040, .012, .007)))]
    sl = lambda shapes, n: at_(n, shapes, .082, .0238, .064, -20)
    return "Round sourdough loaf with a raised ear and flour lines, cut open beside one slice on a wooden board", [layer("Wood", "lumber", board),
        layer("Bread", "bread", [loaf(crust, "loaf"), loaf(ear, "ear"), sl([skin], "slice_crust")], rough=.75), layer("Dough_crumb", "bread", [loaf([face_], "face"), sl([soft], "slice")], rough=.85),
        layer("Spice_flour", "spice", [loaf(flour, "flour")], rough=.9)], DISH


# ---------------------------------------------------------------- beignets
def pillow(n, c, s=.074, h=.034):
    return grp(n, [bx("square", -s/2, s/2, 0, h*.82, -s/2, s/2, c, round=.75),
                   E("puff", [0, h*.55, 0], [s*.86, h*.9, s*.86], c, blend=.012),
                   bx("sole", -.1, .1, -.05, .0015, -.1, .1, c, mode="sub", blend=.003)])
@piece("beignet")
def beignet():
    # plate 23 cm; four puffy squares 7.4 cm, 3.4 cm high, under soft sugar
    C, PALE, SU = "#d8902f", "#efc477", "#fbf7ee"
    dough, sugar = [], []
    spots_ = [(-.050, .007, -.012, 14, 0, 0), (.040, .007, -.042, -22, 0, 0), (.022, .007, .044, 8, 0, 0), (-.004, .0385, -.006, 36, -8, 6)]
    rng = random.Random(8)
    for i, (x, y, z, a, t, r) in enumerate(spots_):
        side = grp("waist", [bx("band", -.0378, .0378, .012, .0175, -.0378, .0378, PALE, round=.9)])
        dough.append(at_(f"b{i}", [pillow("body", C), side], x, y, z, a, tilt=t, roll=r))
        cap = grp("coat", [E("top", [0, .019, 0], [.090, .0345, .090], SU), bx("sq", -.035, .035, .0, .05, -.035, .035, SU, mode="intersect", blend=.012),
                           bx("under", -.1, .1, -.05, .0255, -.1, .1, SU, mode="sub", blend=.002)])
        dots = [E(f"d{j}", [.034*cs(q)+rng.uniform(-.003, .003), .0290, .034*sn(q)+rng.uniform(-.003, .003)], [.007, .0048, .007], SU) for j, q in enumerate(range(10, 370, 45))]
        sugar.append(at_(f"s{i}", [cap, *dots], x, y+.0012, z, a, tilt=t, roll=r))
    sugar += [E(f"spill{i}", [x, .0076, z], [.010, .003, .009], SU) for i, (x, z) in enumerate(((-.062, .046), (-.040, .066), (.074, .008), (.066, .030)))]
    return "Four puffy square beignets under powdered sugar on a plate", [glazed(plate(.116)), layer("Dough", "dough", dough, rough=.65), layer("Sugar", "sugar", sugar, rough=.95)], DISH


# ---------------------------------------------------------------- coconut macaroons
def mound(n, seed, c, tip, base):
    rng = random.Random(seed)
    k = [E("dome", [0, .016, 0], [.047, .038, .047], c), E("top", [rng.uniform(-.003, .003), .030, rng.uniform(-.003, .003)], [.026, .022, .026], c, blend=.008),
         cyl("foot", [0, .004, 0], .0232, .008, base, round=.6)]
    for i in range(30):
        f = (i+.5)/30; el = math.asin(.04+.93*f); az = i*2.39996+rng.uniform(-.2, .2)
        px, py, pz = .0228*math.cos(el)*math.cos(az), .016+.0198*math.sin(el), .0228*math.cos(el)*math.sin(az)
        d = [rng.uniform(-1, 1) for _ in range(3)]; l = math.sqrt(sum(q*q for q in d)) or 1; d = [q/l*.0068 for q in d]
        col = tip if i % 4 == 0 else c
        k.append(rod(f"f{i}", [px-d[0], max(py-d[1]*.6, .004), pz-d[2]], [px+d[0], max(py+d[1]*.6, .004)+.0015, pz+d[2]], .0027, col, round_=1, blend=.0012))
    return grp(n, k)
@piece("macaroon")
def macaroon():
    # plate 20 cm; six coconut mounds 5 cm across, 4 cm high
    C, T, B = "#fadc8a", "#dd9630", "#c27f2b"
    k = []
    for i, (x, z) in enumerate(((-.052, -.018), (.000, -.046), (.052, -.016), (-.030, .037), (.031, .038), (.001, -.003))):
        k.append(at_(f"m{i}", [mound("mound", 31+i, C, T, B)], x, .0065 if i < 5 else .024, z, i*67))
    return "Six shaggy coconut macaroons with toasted tips on a plate", [glazed(plate(.102)), layer("Fruit_coconut", "fruit", k, rough=.85)], DISH


# ---------------------------------------------------------------- potato wedges
def face(n, normal, point, c, soft=0, B=.3):
    """Keep what lies behind the plane through point; normal in the y-z plane, pointing outward."""
    l = math.hypot(*normal); ny, nz = (q/l for q in normal)
    return box(n, P(0, point[0]-ny*B/2, point[1]-nz*B/2), P(B, B, B), c, rotate=[round(math.degrees(math.atan2(nz, ny)), 3), 0, 0], mode="intersect", blend=soft)
def wedge_(n, L, flesh, skin, toast):
    """Potato wedge along x: round skin below, two cut faces meeting in the straight ridge above."""
    cut = lambda d, c: [face("f1", (.50, .87), (.014-d, 0), c, .0015), face("f2", (.50, -.87), (.014-d, 0), c, .0015)]
    meat = grp("meat", [E("body", [0, 0, 0], [L, .060, .052], flesh), *cut(0, flesh)])
    peel = grp("peel", [E("body", [0, -.001, 0], [L*1.025, .0635, .0550], skin), *cut(.0035, skin), bx("low", -.1, .1, -.1, -.004, -.1, .1, skin, mode="intersect", blend=.001)])
    return [meat, peel]
@piece("potato_wedges")
def potato_wedges():
    # plate 24 cm; eleven wedges 9 cm long, heaped
    rng = random.Random(12)
    pl = [(-.050, -.030), (.014, -.048), (.056, -.014), (-.060, .022), (-.008, .002), (.050, .034), (-.028, .052), (.020, .050), (-.020, -.012), (.022, -.002), (.000, .020)]
    Ls = [rng.uniform(.082, .100) for _ in pl]
    cloud = lambda L: [[-L*.36, -.006, 0, .009], [-L*.18, -.008, 0, .018], [0, -.008, 0, .021], [L*.18, -.008, 0, .018], [L*.36, -.006, 0, .009]]
    yaws = [70, 8, 110, 82, 50, 68, 20, 165, 100, 45, 130]
    tl = [[115], [-60], [180], [60], [-115], [115], [180], [60], [-60, 180], [115, -115], [180, 60]]
    items = [(cloud(L), x, z, yaws[i], tl[i]) for i, ((x, z), L) in enumerate(zip(pl, Ls))]
    k = []
    for i, ((at, rot), L) in enumerate(zip(heap(items, .004, w=.16, reach=.074), Ls)):
        fl = ["#fbd468", "#ffdc74", "#f4c653"][i % 3]
        k.append(put(f"w{i}", wedge_("w", L, fl, "#a4611b", "#d08a22"), ([at[0], at[1]+.0065, at[2]], rot)))
    return "A heap of potato wedges with their skin on, on a plate", [glazed(plate(.12)), layer("Vegetable", "vegetable", k, rough=.6)], DISH


# ---------------------------------------------------------------- cheese fries
@piece("cheese_fries")
def cheese_fries():
    # plate 23 cm; fries 8 cm long, 1 cm thick, under thick melted cheese, bacon and spring onion
    rng = random.Random(21); r = .0052
    n = 44; L = [rng.uniform(.060, .088) for _ in range(n)]
    cloud = lambda l: [[-l/2+r+(l-2*r)*j/8, 0, 0, r] for j in range(9)]
    pl = [(.064*math.sqrt((i+.4)/n)*math.cos(i*2.4), .058*math.sqrt((i+.4)/n)*math.sin(i*2.4)) for i in range(n)]
    pl = [pl[(i*17) % n] for i in range(n)]
    items = [(cloud(L[i]), x, z, rng.uniform(0, 180), [rng.uniform(-24, 24)]) for i, (x, z) in enumerate(pl)]
    poses = heap(items, .0045, w=.12, reach=.074)
    fries, pts = [], []
    for i, (at, rot) in enumerate(poses):
        C = ["#f0b535", "#f7c449", "#e5a227"][i % 3]; l = L[i]
        y = at[1]+.0068; fries.append(put(f"fry{i}", [bx("stick", -l/2, l/2, -r, r, -r, r, C, round=.35)], ([at[0], y, at[2]], rot)))
        c, s = cs(rot[1]), sn(rot[1])
        for t in (-.3, -.1, .1, .3): pts.append((at[0]+t*l*c, y+t*l*sn(rot[0])*0, at[2]-t*l*s))
    def top(x, z): return max([p[1] for p in pts if math.hypot(p[0]-x, p[2]-z) < .012] or [.012])
    CH = "#f29a0c"; melt, drips = [], []
    spots_ = [(0, 0), (.018, .004), (-.019, -.003), (.002, .019), (-.004, -.019), (.030, -.014), (-.028, .015), (.020, .022), (-.022, -.020), (.040, .006), (-.040, -.002), (.004, .034)]
    for i, (x, z) in enumerate(spots_):
        y = top(x, z)
        melt.append(E(f"c{i}", [x, y+.001, z], [.040, .015, .034], CH, blend=.012))
    for i, (x, z) in enumerate(((.040, .006), (-.040, -.002), (.004, .034), (.030, -.014), (-.028, .015))):
        y = top(x, z); ex, ez = x*1.35, z*1.35
        drips.append(fine(f"drip{i}", [spl("s", [[x, y+.002, z, .007], [ex, y-.002, ez, .0045], [ex*1.04, max(y-.022, .012), ez*1.04, .0048]], CH)], 10))
    bac = [at_(f"bacon{i}", [bx("bit", -.006, .006, -.003, .003, -.0042, .0042, "#8e2f1c", round=.4)], x, top(x, z)+.0085, z, i*53, tilt=rng.uniform(-18, 18))
           for i, (x, z) in enumerate(((.008, .002), (-.016, .008), (.022, -.008), (-.004, -.017), (.012, .022), (-.028, -.008), (.032, .010), (-.012, .024)))]
    green = [at_(f"onion{i}", [torus("ring", [0, 0, 0], .0042, .0022, "#4f9a2e")], x, top(x, z)+.0085, z, 0, tilt=rng.uniform(-20, 20))
             for i, (x, z) in enumerate(((-.002, .010), (.018, .014), (-.020, -.012), (.004, -.006), (.032, -.006), (-.028, .012)))]
    return "Cheese fries: a heap of fries under thick melted cheese with bacon bits and spring onion", [glazed(plate(.115)), layer("Vegetable", "vegetable", fries, rough=.6),
        layer("Cheese", "cheese", melt+drips, rough=.35), layer("Pork", "pork", bac, rough=.5), layer("Vegetable_onion", "vegetable", green, rough=.5)], DISH


# ---------------------------------------------------------------- loaded nachos
def chip(n, x, y, z, a, tilt, c, s=.068):
    """Triangle tortilla chip, its tip pointing along +x, lifted by tilt degrees."""
    tri = poly("tri", [(-s*.42, -s*.5), (s*.58, 0), (-s*.42, s*.5)], -.0026, .0026, c, soft=.0015, rotate=[90, 0, 0])
    return at_(n, [tri], x, y, z, a, roll=tilt)
@piece("loaded_nachos")
def loaded_nachos():
    # plate 25 cm; a star of corn chips heaped with beef, beans, cheese, tomato, jalapeno and sour cream
    rng = random.Random(17); chips = []
    for i in range(11):
        a = i*360/11+rng.uniform(-8, 8)
        chips.append(chip(f"outer{i}", .070*cs(a), .0165+.0012*(i % 2), -.070*sn(a), a, 6+4*(i % 3), ["#eeb13c", "#e59f2b"][i % 2]))
    for i in range(7):
        a = i*360/7+20
        chips.append(chip(f"inner{i}", .034*cs(a), .023+.002*(i % 3), -.034*sn(a), a, rng.uniform(8, 18), ["#f4bd4a", "#e9a633"][i % 2]))
    heart = [E("mound", [0, .020, 0], [.118, .030, .112], "#6e3318")]
    def hy(x, z): return .020+.015*math.sqrt(max(1-(x/.059)**2-(z/.056)**2, 0))
    def spots2(n, r, off): return [(r*math.sqrt((i+.5)/n)*math.cos(i*2.4+off)+rng.uniform(-.003, .003), r*math.sqrt((i+.5)/n)*math.sin(i*2.4+off)+rng.uniform(-.003, .003)) for i in range(n)]
    beef = [E(f"beef{i}", [x, hy(x, z), z], [.014, .011, .013], "#7c3a1b", blend=.002) for i, (x, z) in enumerate(spots2(18, .060, .3))]
    beans = [E(f"bean{i}", [x, hy(x, z)+.004, z], [.012, .008, .0085], "#4a1712", rotate=[0, i*47, 0]) for i, (x, z) in enumerate(spots2(14, .056, 1.9))]
    cheese = [E(f"cheese{i}", [x, hy(x, z)+.006, z], [.032, .011, .028], "#ffbc1a", blend=.008) for i, (x, z) in enumerate(spots2(8, .040, 4.0))]
    cheese += [E(f"run{i}", [x, .023, z], [.020, .008, .016], "#ffbc1a", blend=.006) for i, (x, z) in enumerate(((.064, .012), (-.050, .040), (-.030, -.058), (.024, .060)))]
    tom = [at_(f"tom{i}", [bx("dice", -.005, .005, -.0045, .0045, -.005, .005, "#d4321f", round=.3)], x, hy(x, z)+.012, z, i*37, tilt=rng.uniform(-20, 20)) for i, (x, z) in enumerate(spots2(15, .046, 5.3))]
    jal = []
    for i, (x, z) in enumerate(((.000, -.012), (.024, .010), (-.022, .012), (.004, .030), (-.028, -.018), (.030, -.022))):
        jal.append(at_(f"jal{i}", [torus("skin", [0, 0, 0], .0078, .0033, "#3f7d1c"), cyl("core", [0, -.0005, 0], .0066, .0028, "#b9cf6a")], x, hy(x, z)+.0155, z, 0, tilt=rng.uniform(-16, 16), roll=rng.uniform(-16, 16)))
    cream = [E("dollop", [.000, .0445, .006], [.030, .014, .028], "#f8f3e6"), E("peak", [.002, .052, .005], [.016, .012, .016], "#f8f3e6", blend=.006)]
    return "Loaded nachos: corn chips under beef, beans, melted cheese, tomato, jalapeno rings and sour cream", [glazed(plate(.128)), layer("Vegetable_chips", "vegetable", chips, rough=.65),
        layer("Beef", "beef", heart+beef, rough=.55), layer("Vegetable_beans", "vegetable", beans+tom+jal, rough=.35), layer("Cheese", "cheese", cheese+cream, rough=.35)], DISH


# ---------------------------------------------------------------- burritos
def lay(n, shapes, **k):
    """Shapes made along y, laid down so that +y points to +x."""
    return grp(n, shapes, rotate=[0, 0, -90], **k)
@piece("bean_burrito")
def bean_burrito():
    # plate 24 cm; burrito 17 cm long, 7 cm thick, open at one end where the beans show
    T, T2, SP = "#f4d692", "#fde6ae", "#c4822f"
    R = .035
    roll = lay("roll", [lathe("body", [0, 0, 0], [[R*.93, -.078], [R, -.066], [R*1.03, 0], [R*.98, .050], [R*.86, .072], [R*.55, .086], [R*.15, .091]], T),
                        lathe("mouth", [0, 0, 0], [[R*.83, -.100], [R*.84, -.070], [R*.78, -.046], [R*.3, -.038]], "#e6c98e", mode="sub")])
    # the last wrap: a second skin over the top whose edge runs slantwise round the roll
    flap = grp("flap", [lay("skin", [lathe("o", [0, 0, 0], [[R*1.11, -.064], [R*1.14, 0], [R*1.08, .050], [R*.92, .076], [R*.5, .092]], T2),
                                      lathe("i", [0, 0, 0], [[R*.96, -.09], [R*.96, 0], [R*.9, .055], [R*.3, .082]], T2, mode="sub")]),
                        bx("slant", -.2, .2, -.006, .2, -.2, .2, T2, mode="intersect", blend=.003),
                        box("edge", [-.075, .02, 0], [.10, .2, .2], T2, rotate=[0, 0, -30], mode="sub", blend=.003),
                        E("tongue", [-.022, 0, R], [.05, .05, .05], T2, mode="sub", blend=.006)])
    spots_ = [E(f"spot{i}", [x, (R*1.135)*cs(a), (R*1.135)*sn(a)], [w, .0022, w*.75], SP, rotate=[a, 0, 0]) for i, (x, a, w) in
              enumerate(((-.014, -8, .010), (.012, 26, .013), (.036, -24, .008), (.050, 14, .009), (.022, 52, .007), (.064, -2, .006), (-.002, -40, .007)))]
    rng = random.Random(6); beans, corn, sour = [], [], []
    def bean(n, x, y, z): return E(n, [x, y, z], [.0155, .010, .011], rng.choice(["#8d4a26", "#a35a2e", "#743a1e"]), rotate=[rng.uniform(-40, 40), rng.uniform(0, 180), rng.uniform(-30, 30)])
    k = 0
    for x, rr, m in ((-.079, .022, 9), (-.086, .011, 6), (-.090, .0, 1), (-.066, .022, 8)):
        for i in range(m):
            a = i*360/m+x*4000
            beans.append(bean(f"b{k}", x+rng.uniform(-.004, .004), rr*cs(a), rr*sn(a))); k += 1
    fill = [lay("paste", [cyl("core", [0, -.060, 0], R*.80, .048, "#7a3d1f", round=.4)])]
    for i, (y, z) in enumerate(((.018, -.008), (.010, .014), (-.006, -.016), (.022, .008))):
        corn.append(E(f"corn{i}", [-.091, y, z], [.009, .008, .009], "#f5c32c"))
    for i, (y, z) in enumerate(((.004, .002), (.013, .001))):
        sour.append(E(f"sour{i}", [-.092, y, z], [.015, .013, .015], "#f8f2e2", blend=.004))
    yaw, cx, cz = 62, .006, -.008
    place = lambda shapes, n: at_(n, shapes, cx, .007+R, cz, yaw)
    spill = []
    ux, uz = -cs(yaw), sn(yaw)
    for i, (d, s) in enumerate(((.098, -.014), (.099, .004), (.097, .020), (.108, -.004), (.109, .014), (.117, .004))):
        spill.append(bean(f"s{i}", cx+ux*d+uz*s*-1, .0118, cz+uz*d+ux*s))
    return "Bean burrito: a soft flour tortilla rolled and open at one end, beans, corn and sour cream inside and spilling out", [glazed(plate(.122)),
        layer("Bread", "bread", [place([roll, flap, *spots_], "tortilla")], rough=.85), layer("Vegetable_beans", "vegetable", [place(beans+fill+corn, "filling"), *spill], rough=.4),
        layer("Cheese", "cheese", [place(sour, "cream")], rough=.4)], DISH


@piece("chimichanga")
def chimichanga():
    # plate 24 cm; fried parcel 16 cm long, 7 cm wide, 5.5 cm high, salsa across and jalapeno on top
    C, C2, D = "#eaa634", "#f6bc4c", "#c07418"
    H = .054
    body = [bx("parcel", -.080, .080, 0, H, -.035, .035, C, round=.8), E("belly", [0, H*.55, 0], [.14, H*.98, .068], C, blend=.014)]
    rng = random.Random(14)
    for i in range(12):
        x = -.064+.128*(i % 6)/5+rng.uniform(-.008, .008); a = rng.uniform(-70, 70)
        body.append(E(f"blister{i}", [x, H*.5+H*.42*cs(a), .030*sn(a)], [.020, .010, .016], C2 if i % 2 else C, blend=.007))
    for s in (-1, 1):   # the folded ends: a rolled seam on each
        body.append(torus(f"coil{s+1}", [s*.079, H*.5, 0], .0155, .0042, C2, axis="x", blend=.002))
        body.append(E(f"eye{s+1}", [s*.081, H*.5, 0], [.010, .014, .014], D, blend=.002))
    body.append(fine("seam", [spl("s", [[-.070, H-.004, .016, .0035], [-.02, H-.001, .024, .0045], [.03, H-.002, .020, .0045], [.072, H-.008, .026, .0035]], C2)], 10))
    body.append(bx("sole", -.2, .2, -.1, .002, -.2, .2, C, mode="sub", blend=.004))
    RED = "#c22b13"
    salsa = [grp("band", [bx("o", -.034, .030, .004, H+.0048, -.0395, .0395, RED, round=.85), E("top", [-.002, H*.62, 0], [.074, H*1.08, .078], RED, blend=.008),
                          bx("core", -.2, .2, -.05, H-.0045, -.031, .031, RED, mode="sub", blend=.006),
                          E("bite1", [.036, H*.9, .016], [.028, .05, .022], RED, mode="sub", blend=.006), E("bite2", [-.040, H*.8, -.008], [.028, .05, .024], RED, mode="sub", blend=.006),
                          E("bite3", [.030, H*.55, -.036], [.03, .04, .03], RED, mode="sub", blend=.006), bx("low", -.2, .2, -.1, .012, -.2, .2, RED, mode="sub", blend=.006)])]
    for i, (x, z, y) in enumerate(((-.014, .0385, .016), (.014, .0395, .024), (-.020, -.038, .018))):
        salsa.append(E(f"drip{i}", [x, y, z], [.011, .024, .007], RED, blend=.004))
    chunk = [at_(f"chunk{i}", [bx("d", -.004, .004, -.0035, .0035, -.004, .004, "#f0d9c4", round=.5)], x, H+.0048, z, i*40) for i, (x, z) in enumerate(((-.022, .016), (.020, .012), (-.018, -.018), (.022, -.014), (.006, .024)))]
    jal = []
    for i, (x, z, y, t, r) in enumerate(((-.012, -.006, H+.0085, 8, -10), (.012, .006, H+.0095, -10, 10), (.000, .001, H+.0145, 6, 4))):
        jal.append(at_(f"jal{i}", [cyl("skin", [0, 0, 0], .0155, .0052, "#4c8a20", round=.6), cyl("flesh", [0, 0, 0], .0118, .0064, "#c3d877", round=.4),
                                   *[E(f"seed{j}", [.0055*cs(q), .0034, .0055*sn(q)], [.0042, .0024, .0032], "#eee3a4") for j, q in enumerate((20, 140, 260))]], x, y, z, i*50, tilt=t, roll=r))
    place = lambda shapes, n: at_(n, shapes, -.004, .0062, -.004, 52)
    drops = [E(f"puddle{i}", [x, .0078, z], [w, .005, w*.8], RED, blend=.004) for i, (x, z, w) in enumerate(((.050, .032, .024), (.061, .040, .013), (.038, .055, .009)))]
    return "Chimichanga: a crisp deep-fried burrito parcel with red salsa across it and jalapeno slices on top", [glazed(plate(.122)),
        layer("Bread", "bread", [place(body, "shell")], rough=.55), layer("Vegetable_salsa", "vegetable", [place(salsa, "salsa"), *drops], rough=.25),
        layer("Vegetable_jalapeno", "vegetable", [place(jal+chunk, "toppings")], rough=.5)], DISH


# ---------------------------------------------------------------- pasta
def arc(n, cx, cz, R, a0, a1, y0, y1, r, c, m=6, wob=0.0):
    """Noodle: an arc of round rods."""
    pts = []
    for i in range(m+1):
        t = i/m; a = a0+(a1-a0)*t; q = R+wob*math.sin(t*math.pi*3)
        pts.append((cx+q*cs(a), y0+(y1-y0)*t+.002*math.sin(t*math.pi*2), cz+q*sn(a)))
    return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
@piece("beef_stroganoff")
def beef_stroganoff():
    # bowl 23 cm; curled egg noodles, beef pieces in cream sauce on top, parsley
    rng = random.Random(3); N = ["#f1cd62", "#e8bd4c", "#f6d878"]
    noodles = [E("bed", [0, .020, 0], [.160, .030, .160], "#e3bb50")]
    for i in range(46):
        q = .076*math.sqrt((i+.5)/46); a = i*137.5; y = .030+.014*(1-q/.076)+rng.uniform(-.003, .004)
        a0 = rng.uniform(0, 360)
        noodles.append(arc(f"n{i}", q*cs(a), q*sn(a), rng.uniform(.009, .015), a0, a0+rng.uniform(180, 300), y, y+rng.uniform(-.004, .005), .0043, N[i % 3], 5))
    S_, B = "#e2c29a", ["#96603f", "#a87050", "#875236"]
    sauce = [E("pool", [0, .043, 0], [.098, .026, .092], S_)]
    for i, (x, z, w) in enumerate(((.040, .016, .044), (-.038, .020, .040), (.006, .042, .040), (-.020, -.036, .042), (.030, -.030, .036), (-.046, -.008, .030), (.004, .002, .060))):
        sauce.append(E(f"s{i}", [x, .043 if i < 6 else .050, z], [w, .016, w*.85], S_, blend=.008))
    beef = []
    for i in range(13):
        q = .046*math.sqrt((i+.4)/13); a = i*137.5+40; x, z = q*cs(a), q*sn(a); y = .0505+.010*(1-q/.046)
        kids = [E("a", [0, 0, 0], [rng.uniform(.022, .029), .015, rng.uniform(.015, .019)], B[i % 3]), E("b", [.006, .002, .004], [.015, .013, .014], B[i % 3], blend=.004)]
        beef.append(at_(f"beef{i}", kids, x, y, z, rng.uniform(0, 180), tilt=rng.uniform(-18, 18)))
    sauce += [E(f"over{i}", [x, .0605+.004*(i < 2), z], [.026, .008, .020], S_, blend=.004) for i, (x, z) in enumerate(((.004, -.006), (-.016, .014), (.030, .018), (-.026, -.022), (.018, -.030)))]
    herbs = [leaflet(f"p{i}", x, y-.003, z, i*67, "#3f8a2a", .010) for i, (x, y, z) in enumerate(((.000, .072, .004), (.022, .066, .016), (-.024, .064, .008), (.010, .064, -.022), (-.008, .062, .028), (.034, .059, -.008), (-.030, .060, -.020)))]
    return "Beef stroganoff: strips of beef in cream sauce over curled egg noodles in a bowl", [glazed(bowl(.115, .052)), layer("Dough", "dough", noodles, rough=.45),
        layer("Spice_sauce", "spice", sauce, rough=.3), layer("Beef", "beef", beef, rough=.45), layer("Herb", "herb", herbs)], DISH


@piece("cannelloni")
def cannelloni():
    # round oven dish 25 cm with ears; four filled tubes 16 cm long in tomato sauce, browned cheese across
    RED, P_, F, CH, BR = "#bd2f12", "#edbb52", "#8a7436", "#f6cc62", "#c4701c"
    sauce = [lathe("sauce", [0, 0, 0], [[.104, .010], [.1115, .027]], RED)]
    for i in range(14):
        a = i*360/14; sauce.append(E(f"wave{i}", [.096*cs(a), .026, .096*sn(a)], [.028, .010+.003*(i % 2), .028], RED, blend=.008))
    tubes, fill = [], []
    for i, x in enumerate((-.0525, -.0175, .0175, .0525)):
        l = [.142, .162, .164, .146][i]
        t = grp(f"t{i}", [rod("skin", [x, .040, -l/2], [x, .040, l/2], .0185, P_), rod("bore", [x, .040, -l], [x, .040, l], .0125, "#d9a044", mode="sub")])
        tubes.append(t)
        fill += [rod(f"in{i}", [x, .040, -l/2+.006], [x, .040, l/2-.006], .0127, F),
                 *[E(f"f{i}{s+1}", [x+.003*s, .037, s*(l/2-.006)], [.017, .014, .008], "#a98a3e") for s in (-1, 1)]]
    top = [E("sheet", [0, .060, -.004], [.142, .017, .080], CH)]
    for i, x in enumerate((-.0525, -.0175, .0175, .0525)):
        top.append(rod(f"ridge{i}", [x, .058, -.038+.006*(i % 2)], [x, .058, .034+.009*((i+1) % 2)], .0095, CH, round_=1, blend=.010))
        top.append(E(f"lob{i}", [x+.004, .056, .040+.012*((i+1) % 2)], [.022, .013, .024], CH, blend=.008))
    brown = [E(f"spot{i}", [x, y, z], [w, .0045, w*.75], BR, blend=.002) for i, (x, z, w, y) in
             enumerate(((-.040, -.012, .024, .0672), (.010, .010, .030, .0680), (.044, -.020, .018, .0662), (-.012, -.028, .016, .0672), (-.050, .020, .014, .0655), (.036, .022, .017, .0665)))]
    herbs = [leaflet(f"p{i}", x, .0692, z, i*71, "#53702a", .011) for i, (x, z) in enumerate(((-.014, .000), (.026, -.006), (.000, .022)))]
    turn = lambda n, s: at_(n, s, 0, 0, 0, 34)
    return "Cannelloni: filled pasta tubes in tomato sauce under browned cheese, in an oven dish", [glazed(baking_dish(.122, .046)), layer("Vegetable_sauce", "vegetable", sauce, rough=.3),
        layer("Dough", "dough", [turn("tubes", tubes)], rough=.45), layer("Spice_filling", "spice", [turn("fill", fill)], rough=.7),
        layer("Cheese", "cheese", [turn("melt", top), turn("browned", brown)], rough=.35), layer("Herb", "herb", [turn("herbs", herbs)])], DISH


@piece("carbonara")
def carbonara():
    # bowl 23 cm; a nest of thick spaghetti with bacon and an egg yolk
    rng = random.Random(11); N = ["#f2d069", "#f7da7e", "#e9c052"]
    pasta = [lathe("bed", [0, 0, 0], [[.066, .012], [.066, .022], [.050, .036], [.028, .046], [.008, .050]], "#e6bd50")]
    for i in range(28):
        t = i/27
        R = rng.uniform(.030, .050)-.012*t; q = (.070-R*.8)*(1-t*.6); b = i*137.5
        y = .022+.040*t
        a0 = b+rng.uniform(-110, 110); span = rng.uniform(150, 260)
        R2 = min(R, .078-q)
        pasta.append(arc(f"n{i}", q*cs(b), q*sn(b), R2, a0-span/2, a0+span/2, y+rng.uniform(-.006, .006), y+rng.uniform(-.004, .009), .0037, N[i % 3], 8, wob=rng.uniform(-.006, .006)))
    bacon, fat = [], []
    for i in range(14):
        q = .056*math.sqrt((i+.5)/14); a = i*137.5+70; y = .069-.34*q
        pos = (q*cs(a), y, q*sn(a)); yaw = rng.uniform(0, 180); tl = rng.uniform(-20, 20)
        bacon.append(at_(f"b{i}", [bx("meat", -.0110, .0110, -.0040, .0040, -.0075, .0075, ["#cf5c50", "#dd6e5e", "#c04c42"][i % 3], round=.5)], *pos, yaw, tilt=tl))
        fat.append(at_(f"f{i}", [bx("fat", -.0090, .0090, -.0022, .0042, -.0016, .0022, "#f0c9ae", round=.4)], *pos, yaw, tilt=tl))
    yolk = [E("yolk", [.002, .0695, .002], [.034, .024, .034], "#f7a70f")]
    pepper = [E(f"p{i}", [x, y, z], [.0045, .0038, .0045], "#3a3026") for i, (x, y, z) in enumerate(((.026, .061, .018), (-.024, .060, .022), (-.012, .063, -.024), (.038, .054, -.012), (.006, .058, .036), (-.040, .050, -.004)))]
    return "Spaghetti carbonara: a nest of thick spaghetti with bacon, an egg yolk and black pepper in a bowl", [glazed(bowl(.115, .048)), layer("Dough", "dough", pasta, rough=.35),
        layer("Pork", "pork", bacon+fat, rough=.45), layer("Food_egg", "cheese", yolk, rough=.2), layer("Spice_pepper", "spice", pepper)], DISH


@piece("lasagna_slice")
def lasagna_slice():
    # plate 22 cm; a square slice 10 x 9 cm, 6.5 cm high: four wavy pasta sheets, meat sauce and cheese between, browned top
    PA, ME, CH, BR = "#f3cd6c", "#a8321a", "#f6cf68", "#b8601a"
    hx, hz = .050, .046
    pasta, meat, white = [], [], []
    def rim(n, y, c, r, amp, ph, out=0.0):
        pts = []
        cor = [(-hx-out, -hz-out), (hx+out, -hz-out), (hx+out, hz+out), (-hx-out, hz+out)]
        s = 0
        for a, b in zip(cor, cor[1:]+cor[:1]):
            for i in range(8):
                t = i/8
                pts.append((a[0]+(b[0]-a[0])*t, y+amp*math.sin(s*math.pi/2+ph), a[1]+(b[1]-a[1])*t)); s += 1
        pts.append(pts[0])
        return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    for k, y in enumerate((.0125, .0285, .0445)):
        pasta += [bx(f"sheet{k}", -hx+.001, hx-.001, y-.0028, y+.0028, -hz+.001, hz-.001, PA), rim(f"edge{k}", y, PA, .0036, .0028, k*1.9, .001)]
    for k, y in enumerate((.0205, .0365, .0522)):
        meat.append(bx(f"sauce{k}", -hx+.002, hx-.002, y-.0062, y+.0058, -hz+.002, hz-.002, ME, round=.3))
        for i in range(10):
            a = i*36+k*13; x = max(-hx, min(hx, .075*cs(a))); z = max(-hz, min(hz, .070*sn(a)))
            meat.append(E(f"lump{k}{i}", [x*.96, y+.001*((i % 3)-1), z*.96], [.013, .0095, .013], ME, blend=.002))
        white.append(rim(f"bechamel{k}", y+.0022, "#f8e3a4", .0021, .0022, k*2.3+1.4, -.001))
    top = [bx("top", -hx-.001, hx+.001, .056, .065, -hz-.001, hz+.001, CH, round=.7)]
    for i, (x, z, w) in enumerate(((-.028, -.022, .040), (.022, -.018, .044), (-.016, .022, .046), (.028, .022, .036), (0, 0, .050))):
        top.append(E(f"puff{i}", [x, .0625, z], [w, .010, w*.85], CH, blend=.007))
    for i, (x, z, low) in enumerate(((-.022, hz+.002, .040), (.026, hz+.001, .050), (hx+.002, .006, .036), (hx+.001, -.028, .048))):
        top.append(E(f"drip{i}", [x, (.062+low)/2, z], [.011, .066-low, .009], CH, blend=.005))
    brown = [E(f"spot{i}", [x, .0668, z], [w, .0042, w*.75], BR, blend=.0015) for i, (x, z, w) in
             enumerate(((-.026, -.020, .020), (.024, -.022, .016), (-.006, .004, .024), (.028, .016, .019), (-.030, .024, .014), (.006, .030, .012), (.004, -.030, .013)))]
    pool = [E(f"pool{i}", [x, .0078, z], [w, .0055, w*.8], ME, blend=.006) for i, (x, z, w) in enumerate(((.050, .046, .036), (.066, .034, .016), (-.040, .050, .020)))]
    basil_ = [leaflet("b0", -.004, .0688, -.004, 30, "#3f8a2a", .022), leaflet("b1", .002, .0692, .002, 150, "#4c9c33", .019)]
    turn = lambda n, s: at_(n, s, 0, 0, -.002, 24)
    return "A square slice of lasagna: wavy pasta sheets, meat sauce and white sauce in layers under browned cheese", [glazed(plate(.112)),
        layer("Dough", "dough", [turn("sheets", pasta)], rough=.5), layer("Beef", "beef", [turn("ragu", meat), *pool], rough=.4),
        layer("Cheese", "cheese", [turn("melt", top), turn("white", white), turn("browned", brown)], rough=.4), layer("Herb", "herb", [turn("basil", basil_)])], DISH


@piece("cabbage_rolls")
def cabbage_rolls():
    # oven dish 25 cm; three leaf parcels 12 cm long in tomato sauce
    RED, G, G2, V, BR = "#c0431a", "#9fae3c", "#b5c04c", "#e4e49a", "#b9822c"
    sauce = [lathe("sauce", [0, 0, 0], [[.104, .010], [.1115, .025]], RED)]
    for i in range(12):
        a = i*30; sauce.append(E(f"wave{i}", [.092*cs(a), .024, .092*sn(a)], [.032, .008+.003*(i % 2), .032], RED, blend=.009))
    leaves, veins, spots_, glaze = [], [], [], []
    L, W, H = .128, .060, .048
    def on(x, a, lift=0.0):
        k = math.sqrt(max(1-(2*x/(L*1.04))**2, .05))
        return [x, H/2*cs(a)*k+lift*cs(a), W/2*sn(a)*k+lift*sn(a)]
    for i, (x, z, a) in enumerate(((-.056, -.004, 92), (.004, .002, 86), (.062, -.002, 90))):
        W_, x_ = W, x
        body = [E("core", [0, 0, 0], [L, H, W_*.97], G), rod("fat", [-L*.26, 0, 0], [L*.26, 0, 0], H*.47, G, round_=1, blend=.014),
                # the outer wrap: its edge runs slantwise over the back of the parcel
                grp("wrap", [E("skin", [0, 0, 0], [L*.80, H*1.10, W_*1.07], G2), box("cut", [.0, -.02, -.03], [.2, .09, .075], G2, rotate=[0, 24, 0], mode="intersect", blend=.004)], blend=.0015),
                grp("end_fold", [E("flap", [-L*.33, .002, 0], [L*.34, H*.99, W_*.93], G2), bx("trim", -.2, -L*.27, -.1, .1, -.1, .1, G2, mode="intersect", blend=.006)], blend=.002)]
        leaves.append(at_(f"roll{i}", body, x, .0425, z, a))
        vv = [fine("mid", [spl("s", [on(-.052, 6, .0012)+[.0032], on(-.015, -2, .0020)+[.0026], on(.022, 4, .0020)+[.0022], on(.050, 8, .0010)+[.0018]], V)], 10)]
        for j, (x0, a1, x1) in enumerate(((-.032, 52, -.008), (-.030, -50, -.004), (.004, 54, .032), (.006, -50, .034))):
            vv.append(fine(f"v{j}", [spl("s", [on(x0, 0, .0016)+[.0021], on((x0+x1)/2, a1*.55, .0022)+[.0018], on(x1, a1, .0014)+[.0015]], V)], 10))
        veins.append(at_(f"veins{i}", vv, x, .0425, z, a))
        spots_.append(at_(f"browned{i}", [E("s0", on(.026, 14, .0016), [.026, .005, .017], BR), E("s1", on(-.026, -22, .0010), [.019, .005, .013], BR, rotate=[-22, 0, 0])], x, .0425, z, a))
        glaze.append(at_(f"glaze{i}", [E("g0", on(.006, -4, .0022), [.022, .0055, .030], RED), E("g1", on(.018, 30, .0018), [.016, .0055, .016], RED, rotate=[30, 0, 0], blend=.003)], x, .0425, z, a))
    turn = lambda n, s: at_(n, s, 0, 0, 0, 30)
    return "Cabbage rolls: three leaf-wrapped parcels with pale veins, baked in tomato sauce in an oven dish", [glazed(baking_dish(.124, .046)), layer("Vegetable_sauce", "vegetable", sauce+[turn("glazing", glaze)], rough=.25),
        layer("Leaf", "vegetable", [turn("rolls", leaves)], rough=.5), layer("Leaf_vein", "vegetable", [turn("veins", veins)], rough=.5),
        layer("Spice_browned", "spice", [turn("spots", spots_)], rough=.4)], DISH


run(__file__)
