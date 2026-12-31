"""Grow list sheet 32, rows 3 and 4: cupcake, sundae, ice pop, burgers, dogs and sandwiches."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def E(n, at, size, c, rot=None, **k):
    return ball(n, P(*at), P(*size), c, **(dict(rotate=rot) if rot else {}), **k)
def tube(n, pts, c, f=10, **k):
    """Spline [x, y, z, r] built f times larger, so that it may be thin."""
    g = fine(n, [spl("s", pts, c)], f); g.update(k); return g


# ---------------------------------------------------------------- burger parts
def base_bun(R=.054, c="#d28a3c", inner="#efd59c"):
    return [lathe("heel", [0, 0, 0], [[R*.84, 0], [R*.97, .006], [R, .013], [R*.95, .021]], c),
            cyl("crumb", [0, .0205, 0], R*.91, .004, inner, round=.3)]
def top_bun(y, R=.056, H=.037, c="#cf7f2c", x=0, z=0):
    return grp("top_bun", [ball("dome", [0, y+.004, 0], [2*R, 2*H, 2*R], c),
                           bx("cut", -.1, .1, y, y+.1, -.1, .1, c, mode="intersect", blend=.008)], at=[x, 0, z])
def patty(n, y, R=.054, h=.017, c="#6b3a22", seed=1):
    r = random.Random(seed)
    kids = [cyl("disc", [0, y+h/2, 0], R*.95, h, c, round=.7)]
    for i in range(11):
        a = i*math.tau/11 + r.uniform(-.1, .1)
        kids.append(E(f"lump{i}", [(R-.0118)*math.cos(a), y+h/2+r.uniform(-.0015, .0015), (R-.0118)*math.sin(a)], [.022, h*r.uniform(.8, .95), .022], c, blend=.005))
    return grp(n, kids)
def lettuce(n, y, R=.06, c="#7fb537", waves=8, seed=2, amp=.0068):
    r = random.Random(seed)
    kids = [cyl("leaf", [0, y, 0], R*.86, .006, c, round=.6)]
    for i in range(waves*2):
        a = i*math.tau/(waves*2); q = R*(.89 if i % 2 else .82) + r.uniform(-.002, .003)
        kids.append(E(f"w{i}", [q*math.cos(a), y + (amp if i % 2 else -amp*.55), q*math.sin(a)], [.024, .007, .024], c, blend=.008))
    return grp(n, kids)
def cheese(n, y, half=.040, c="#f5b31c", turn=0, drop=.022, R=.055, corners=(0, 1, 2, 3)):
    """Square slice on a patty: corners stand out over the rim and hang down."""
    kids = [bx("sheet", -half, half, y, y+.0035, -half, half, c, round=.2)]
    for i in corners:
        tip = [bx("lap", -.022, .022, y, y+.0035, half-.008, R+.001, c, round=.2),
               poly("flap", [(-.021, y+.0035), (-.008, y-drop*(1 if i % 2 == 0 else .7)), (.006, y-drop*(1 if i % 2 == 0 else .7)), (.021, y+.0035)], R-.005, R, c, soft=.005)]
        kids.append(grp(f"corner{i}", tip, rotate=[0, 90*i, 0], blend=.002))
    return grp(n, kids, rotate=[0, turn, 0])
def tomato(n, at, R=.029, rot=None, c="#cc3426", light="#e9604a", t=.008):
    k = [cyl("skin", [0, 0, 0], R, t, c, round=.5), cyl("flesh", [0, 0, 0], R*.72, t+.0014, light, round=.4),
         cyl("core", [0, 0, 0], R*.22, t+.0024, "#f08a6a", round=.4)]
    return grp(n, k, at=P(*at), **(dict(rotate=rot) if rot else {}))
def pickle(n, at, R=.022, rot=None):
    k = [cyl("rind", [0, 0, 0], R, .0065, "#5e7d1f", round=.5), cyl("flesh", [0, 0, 0], R*.76, .0078, "#a9b848", round=.4)]
    return grp(n, k, at=P(*at), **(dict(rotate=rot) if rot else {}))

def cheeseburger_layers(x=0.0, z=0.0):
    move = lambda s: [grp("g", s, at=[x, 0, z])]
    bun = base_bun() + [top_bun(.062)]
    leaf = [lettuce("lettuce", .0255)]
    tom = [tomato("tom_low", [.012, .0325, .022]), tomato("tom_low2", [-.022, .0325, -.012]),
           tomato("tom_a", [.024, .059, .024], rot=[4, 0, -3]), tomato("tom_b", [-.012, .059, -.026])]
    pick = [pickle("pick_a", [-.026, .0585, .030], rot=[5, 0, 4]), pickle("pick_b", [-.008, .060, .010]), pickle("pick_c", [.026, .0585, -.020])]
    meat = [patty("patty", .035)]
    ch = [cheese("cheese", .0515, turn=12, drop=.021)]
    return [layer("Bread", "bread", move(bun)), layer("Leaf", "vegetable", move(leaf)), layer("Fruit", "fruit", move(tom)),
            layer("Vegetable_pickle", "vegetable", move(pick)), layer("Beef", "beef", move(meat)), layer("Cheese", "cheese", move(ch))]

@piece("cheeseburger")
def cheeseburger():
    # 12 cm across, 10.5 cm high
    return "Cheeseburger: soft bun, lettuce, tomato, beef patty, cheese with hanging corners, pickles", cheeseburger_layers(), {"mount": "surface"}

@piece("double_burger")
def double_burger():
    # 12 cm across, 12 cm high
    bun = base_bun() + [top_bun(.079, R=.055, H=.040)]
    leaf = [lettuce("lettuce", .025, R=.059, waves=7, seed=5, amp=.0035)]
    white = [cheese("slice_white", .0275, half=.042, c="#f1dc95", turn=50, drop=.008, corners=(0, 2))]
    meat = [patty("patty_low", .0315, h=.018, seed=3), patty("patty_high", .0545, h=.018, seed=8)]
    ch = [cheese("cheese_low", .0495, turn=-8, drop=.018, corners=(0, 1, 3)), cheese("cheese_high", .0725, turn=34, drop=.020, corners=(0, 2, 3))]
    tom = [tomato("tom", [.026, .0795, .024], R=.025, rot=[4, 0, -4]), tomato("tom2", [-.016, .0795, -.024], R=.025)]
    pick = [pickle("pick_a", [-.025, .0795, .028], rot=[5, 0, 4]), pickle("pick_b", [.02, .0795, -.022])]
    return "Double burger: two beef patties, two slices of cheddar, pickles, tomato", [layer("Bread", "bread", bun), layer("Leaf", "vegetable", leaf),
        layer("Cheese_white", "cheese", white), layer("Beef", "beef", meat), layer("Cheese", "cheese", ch), layer("Fruit", "fruit", tom), layer("Vegetable_pickle", "vegetable", pick)], {"mount": "surface"}

@piece("veggie_burger")
def veggie_burger():
    # 12.5 cm across, 11 cm high; sesame bun, bean and carrot patty, avocado, sprouts
    y0, R, H = .068, .056, .043
    bun = base_bun(c="#c88438") + [top_bun(y0, R, H, c="#c67b2e")]
    r = random.Random(4); seeds = []
    for q, n, off in ((.0, 1, 0), (.014, 6, .2), (.027, 11, .5), (.039, 15, .1), (.048, 17, .4)):
        for i in range(n):
            a = off + i*math.tau/n + r.uniform(-.12, .12); qq = q + r.uniform(-.002, .002)
            y = y0+.004 + H*math.sqrt(max(0, 1-(qq/R)**2))
            tilt = math.degrees(math.atan2(H*qq, R*math.sqrt(max(1e-6, R*R-qq*qq))))
            seeds.append(grp(f"seed{len(seeds)}", [E("s", [0, 0, 0], [.0036, .0024, .006], "#f3e2b4", rot=[0, r.uniform(-60, 60), 0])],
                             at=P(qq*math.cos(a), y-.0002, qq*math.sin(a)), rotate=[round(tilt*math.sin(a), 2), 0, round(-tilt*math.cos(a), 2)]))
    leaf = [lettuce("lettuce", .027, R=.063, waves=8, seed=9, amp=.0055)]
    meat = [patty("patty", .031, R=.055, h=.019, c="#bf7128", seed=12)]
    avo = []
    for i, a in enumerate((-55, -5, 45, 130, 215)):
        s, c = sn(a), cs(a)
        kids = [E("rind", [0, 0, 0], [.050, .010, .027], "#4f7a26"), E("flesh", [0, .0012, -.0015], [.046, .0105, .023], "#c3d65c")]
        avo.append(grp(f"slice{i}", kids, at=P(.036*s, .0545+.0014*(i % 2), .036*c), rotate=[7, a+12, 0]))
    spr = []
    for i in range(24):
        a = i*math.tau/24 + r.uniform(-.1, .1); b = a + r.uniform(-.9, .9); y = .061+r.uniform(0, .006)
        p0 = (.022*math.cos(b), y, .022*math.sin(b)); p1 = (.045*math.cos((a+b)/2), y+r.uniform(-.001, .004), .045*math.sin((a+b)/2)); p2 = (.062*math.cos(a), y+r.uniform(-.006, .001), .062*math.sin(a))
        spr.append(rod(f"sp{i}a", p0, p1, .0012, "#a9cf6a", round_=1)); spr.append(rod(f"sp{i}b", p1, p2, .0012, "#a9cf6a", round_=1))
    bed = [cyl("bed", [0, .063, 0], .040, .012, "#8fbc48", round=.6)]
    return "Veggie burger: sesame bun, golden bean patty, avocado slices, sprouts and lettuce", [layer("Bread", "bread", bun), layer("Seeds", "spice", seeds),
        layer("Leaf", "vegetable", leaf+bed+spr), layer("Vegetable_patty", "vegetable", meat), layer("Fruit_avocado", "fruit", avo)], {"mount": "surface"}

@piece("burger_and_fries")
def burger_and_fries():
    # burger 12 cm beside a heap of fries, together 23 cm
    r = random.Random(11); fries = []
    # (x, z, y of the middle, yaw, pitch)
    heap = [(.050,.040,.005,35,0), (.066,.012,.005,-15,0), (.085,-.020,.005,50,0), (.098,.030,.005,70,0), (.072,.048,.005,5,0), (.060,-.030,.005,-35,0),
            (.102,.000,.005,20,0), (.078,.022,.014,62,8), (.058,.020,.015,15,14), (.092,-.008,.014,-30,10), (.068,-.012,.016,55,-16), (.090,.034,.014,-5,-9),
            (.052,.004,.022,40,24), (.078,.006,.024,-20,20), (.096,.014,.020,52,-18), (.066,.030,.022,72,15), (.074,-.018,.026,10,28),
            (.070,.012,.033,45,30), (.086,.002,.031,-50,-24), (.060,-.004,.032,75,35), (.080,.024,.034,22,-30), (.072,-.004,.043,-8,38), (.066,.014,.042,58,-36)]
    for i, (x, z, y, yaw, pitch) in enumerate(heap):
        L = r.uniform(.062, .082)
        fries.append(box(f"fry{i}", P(x-.003, max(y*.8, .0047 + abs(sn(pitch*.5))*L/2), z*.9), P(L, .0094, .0094), ("#f7c64a", "#f2b83c", "#e9a632")[i % 3], round=.3, rotate=[r.uniform(-8, 8), yaw, pitch*.5]))
    return "Burger and fries: cheeseburger beside a heap of chips", cheeseburger_layers(x=-.042, z=-.006) + [layer("Vegetable_fries", "vegetable", fries)], {"mount": "surface"}


# ---------------------------------------------------------------- long rolls
def roll(n, L, R, c, top, squash=0.012, cut=0.0, scores=(), face="#f2ddac", end=None):
    """Half a long roll along x with its flat face on y = 0. top: dome upward, else downward."""
    h = L/2 - R*.75
    pts = [[-h, -squash, 0, R*.80], [-h*.5, -squash, 0, R], [h*.5, -squash, 0, R], [h, -squash, 0, R*.80]]
    half = [tube("loaf", pts, c), bx("keep", -L, L, 0, .2, -.1, .1, c, mode="intersect", blend=.006)]
    crumb = [tube("loaf_in", [[p[0], p[1], p[2], p[3]-.0045] for p in pts], face), bx("thin", -L, L, -.0012, .004, -.1, .1, face, mode="intersect")]
    kids = [grp("crust", half), grp("crumb", crumb)]
    for i, x in enumerate(scores):
        y = R - squash + .0012
        kids.append(tube(f"score{i}", [[x-.024, y-.010, -.028, .002], [x-.008, y-.001, -.009, .0048], [x+.008, y-.001, .009, .0048], [x+.024, y-.010, .028, .002]], "#f7dfa6", mode="sub", blend=.002))
    if end is not None:
        kids = [grp("trimmed", kids + [bx("trim", end, L, -.2, .2, -.1, .1, c, mode="intersect", blend=.003)]),
                grp("cut_face", [tube("in", [[p_[0], p_[1], p_[2], p_[3]-.0055] for p_ in pts], face), bx("slab", end-.0012, end+.004, .003, .2, -.1, .1, face, mode="intersect")])]
    if not top: kids = [grp("flip", kids, rotate=[180, 0, 0])]
    return grp(n, kids)
def frill(n, L, y, z, c, num=13, side=1, seed=3, w=.028):
    r = random.Random(seed); kids = []
    for i in range(num):
        x = -L/2 + L*i/(num-1)
        kids.append(E(f"f{i}", [x, y + (.0045 if i % 2 else -.0035) + r.uniform(-.001, .001), z*side + (.004 if i % 2 else 0)*side], [w, .0085, .026], c, rot=[12*side, r.uniform(-18, 18), 14 if i % 2 else -14], blend=.006))
    return grp(n, kids)
def fold(n, at, c, w=.052, d=.040, rot=(0, 0, 0), t=.0048):
    """Thin slice of meat or cheese folded in a soft wave."""
    kids = [E(f"p{i}", [(i-1.5)*w/4.6, .0035 if i % 2 else -.001, 0], [w/2.6, t, d], c, rot=[0, 0, 24 if i in (0, 2) else -24], blend=.005) for i in range(4)]
    return grp(n, kids, at=P(*at), rotate=list(rot))

@piece("sub_sandwich")
def sub_sandwich():
    # 26 cm long, 10 cm wide, 10 cm high
    L = .26
    bread = [grp("heel", [roll("r", L, .041, "#d9984a", top=False, squash=.015, end=-.114)], at=[0, .026, 0]),
             grp("lid", [roll("r", L*.98, .043, "#d99040", top=True, squash=.003, scores=(-.062, 0, .062), end=-.108)], at=[0, .059, -.010], rotate=[-10, 0, 0])]
    fill = [cyl("core", [0, .034, 0], .022, L*.74, "#e58f8a", axis="x", round=.8)]
    leaf = [frill("front", .215, .031, .034, "#86bd3c"), frill("back", .215, .031, .032, "#86bd3c", side=-1, seed=8)]
    ham, ch, tom = [], [], []
    r = random.Random(6)
    for i, x in enumerate((-.085, -.043, 0, .043, .082)):
        ham.append(fold(f"ham{i}", [x, .039+.002*(i % 2), .024], "#df8884", rot=(14, r.uniform(-15, 15), r.uniform(-6, 6))))
        ham.append(fold(f"ham_b{i}", [x+.02*(i < 4), .046, .020], "#eaa29a", rot=(10, r.uniform(-20, 20), r.uniform(-8, 8))))
        ham.append(fold(f"ham_r{i}", [x, .042, -.026], "#df8884", rot=(-12, r.uniform(-15, 15), 0)))
    for i, x in enumerate((-.064, .012, .07)):
        ch.append(fold(f"ch{i}", [x, .0515, .019], "#f4e6ae", w=.050, rot=(12, 8*(i-1), 5*(i-1)), t=.004))
    for i, x in enumerate((-.06, -.008, .050)):
        tom.append(tomato(f"tom{i}", [x, .0575+.001*i, .022+.002*(i % 2)], R=.022, rot=[14, 0, (-6, 4, -3)[i]]))
    return "Submarine sandwich: long crusty roll with ham, cheese, tomato and lettuce", [layer("Bread", "bread", bread), layer("Leaf", "vegetable", leaf),
        layer("Pork", "pork", fill+ham), layer("Cheese", "cheese", ch), layer("Fruit", "fruit", tom)], {"mount": "surface"}

@piece("steak_sandwich")
def steak_sandwich():
    # 24 cm long, 10 cm high: shaved beef heaped, provolone melting over the front
    L = .24
    bread = [grp("heel", [roll("r", L, .042, "#c98a42", top=False, squash=.016)], at=[0, .0255, 0]),
             grp("lid", [roll("r", L*.95, .044, "#c9822f", top=True, squash=.003, scores=(-.05, .012, .068))], at=[-.008, .061, -.012], rotate=[-10, 0, 0])]
    r = random.Random(21); meat = [cyl("core", [0, .036, 0], .022, L*.78, "#5d3424", axis="x", round=.8)]
    for i in range(34):
        x = -.108 + .216*(i % 17)/16 + r.uniform(-.006, .006); front = i < 17 or i % 3 == 0
        z = r.uniform(.016, .038) if front else r.uniform(-.036, -.012); y = r.uniform(.029, .050)
        meat.append(fold(f"sh{i}", [x, y, z], ("#7a4a30", "#94603e", "#683a26")[i % 3], w=r.uniform(.032, .046), d=r.uniform(.018, .028), rot=(r.uniform(-20, 35), r.uniform(-50, 50), r.uniform(-30, 30)), t=.0055))
    ch = []
    for i, x in enumerate((-.055, .008, .068)):
        ch.append(bx(f"melt{i}", x-.033, x+.033, .0525, .0575, -.01, .040, "#f2d57e", round=.3))
        ch.append(poly(f"drip{i}", [(x-.031, .057), (x-.008+.012*i, .030+.006*(i % 2)), (x+.001+.012*i, .030+.006*(i % 2)), (x+.031, .057)], .037, .043, "#f2d57e", soft=.003))
    pep = [fold(f"pep{i}", [x, .045, .040], "#4f8a2c", w=.022, d=.012, rot=(30, 20-30*i, 15)) for i, x in enumerate((-.022, .042))]
    return "Steak sandwich: hoagie roll heaped with shaved beef, melted provolone, green pepper", [layer("Bread", "bread", bread), layer("Beef", "beef", meat),
        layer("Cheese", "cheese", ch), layer("Vegetable", "vegetable", pep)], {"mount": "surface"}

def split_roll(L, R, c, face="#f4dfae"):
    """Long roll slit along the top: a boat with a trough, its flat bottom on y = 0."""
    h = L/2 - R*.8; y = R*.62
    pts = [[-h, y, 0, R*.80], [-h*.5, y, 0, R], [h*.5, y, 0, R], [h, y, 0, R*.80]]
    boat = [tube("loaf", pts, c), bx("flat", -L, L, 0, R+.012, -.1, .1, c, mode="intersect", blend=.008),
            tube("trough", [[-h-.012, R*1.42, 0, R*.62], [-h*.4, R*1.38, 0, R*.66], [h*.4, R*1.38, 0, R*.66], [h+.012, R*1.42, 0, R*.62]], face, mode="sub", blend=.003)]
    return grp("boat", boat)

@piece("chili_dog")
def chili_dog():
    # 19 cm sausage in a 17 cm bun, 7 cm high
    bread = [split_roll(.175, .039, "#dda257")]
    saus = [tube("sausage", [[-.089, .034, .004, .0135], [-.03, .031, .004, .0142], [.03, .031, .004, .0142], [.089, .036, .004, .0135]], "#a8412a")]
    r = random.Random(5); chili = [tube("bed", [[-.062, .043, -.002, .012], [0, .045, -.002, .0145], [.062, .043, -.002, .012]], "#8a3a1c")]
    for i in range(34):
        x = -.066 + .132*i/33 + r.uniform(-.004, .004); z = r.uniform(-.018, .018)
        chili.append(E(f"bit{i}", [x, .0555 - abs(z)*.35 + r.uniform(-.002, .003), z], [r.uniform(.010, .015)]*3, ("#7a3218", "#99451f", "#6a2a15")[i % 3], blend=.002))
    zig = []
    pts = [(-.062 + .0113*i, .0622 + (.0012 if i % 3 == 0 else 0), (.014 if i % 2 else -.014)) for i in range(12)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        zig.append(rod(f"z{i}", a, b, .0028, "#f7bd25", round_=1))
    pts2 = [(-.052 + .0165*i, .0646, (-.009 if i % 2 else .009)) for i in range(7)]
    for i, (a, b) in enumerate(zip(pts2, pts2[1:])):
        zig.append(rod(f"y{i}", a, b, .0024, "#f7bd25", round_=1))
    return "Chilli dog: sausage in a soft bun, heaped with chilli and zigzags of cheese", [layer("Bread", "bread", bread), layer("Pork", "pork", saus),
        layer("Beef", "beef", chili), layer("Cheese", "cheese", zig)], {"mount": "surface"}

@piece("meatball_sub")
def meatball_sub():
    # 24 cm long, the roll opened like a book: four meatballs in tomato sauce
    L = .24
    bread = [split_roll(L, .040, "#dc9d4c"),
             grp("back", [roll("r", L*.95, .030, "#d18c38", top=True, squash=.006, scores=(-.045, .045))], at=[0, .045, -.034], rotate=[-52, 0, 0])]
    sauce = [tube("bed", [[-.095, .038, .004, .011], [-.04, .042, .004, .017], [.04, .042, .004, .017], [.095, .038, .004, .011]], "#b8331d")]
    sauce.append(tube("lip", [[-.092, .048, .022, .005], [-.045, .052, .0275, .0075], [.045, .052, .0275, .0075], [.092, .048, .022, .005]], "#b8331d"))
    for i, (x, d) in enumerate(((-.066, .010), (-.022, .004), (.016, .013), (.058, .006))):
        sauce.append(E(f"run{i}", [x, .047-d*.4, .0335], [.018, .012+d, .010], "#b8331d", rot=[-22, 0, 0], blend=.006))
    meat, ch = [], []
    for i, x in enumerate((-.072, -.024, .024, .072)):
        meat.append(E(f"ball{i}", [x, .064, .006], [.047, .045, .047], ("#8a4524", "#7c3c20")[i % 2]))
        for j, (dx, dy, dz) in enumerate(((.015, .006, .014), (-.013, -.004, .018), (-.006, .016, .012))):
            meat.append(E(f"knob{i}{j}", [x+dx, .064+dy, .006+dz], [.014]*3, ("#8a4524", "#7c3c20")[i % 2], blend=.005))
        cap = [ball("melt", [0, 0, 0], [.052, .050, .052], "#f3e3b0"),
               bx("top", -.016, .016, .006, .05, -.05, .05, "#f3e3b0", mode="intersect", blend=.008)]
        ch.append(grp(f"cap{i}", cap, at=[x, .064, .006]))
        ch.append(E(f"drip{i}", [x+(.006 if i % 2 else -.007), .0715, .0285], [.012, .026, .009], "#f3e3b0", rot=[-38, 0, 0], blend=.004))
    return "Meatball sub: opened roll with four meatballs, tomato sauce and melted mozzarella", [layer("Bread", "bread", bread), layer("Vegetable_sauce", "vegetable", sauce),
        layer("Beef", "beef", meat), layer("Cheese", "cheese", ch)], {"mount": "surface"}


# ---------------------------------------------------------------- dogs on sticks, ice
@piece("corn_dog")
def corn_dog():
    # 27 cm: batter 15 cm long, 5 cm thick, flat wooden stick
    batter = [tube("batter", [[-.035, .025, 0, .019], [-.004, .025, 0, .0245], [.06, .025, 0, .0245], [.095, .025, 0, .0225]], "#c9761f"),
              E("lip", [-.044, .025, 0], [.026, .028, .028], "#dc9436", blend=.008)]
    stick = [bx("stick", -.145, -.02, .0215, .0285, -.0055, .0055, "#d9ab6b", round=.3), cyl("tip", [-.145, .025, 0], .0055, .007, "#d9ab6b", round=.3)]
    pts = []
    for i in range(9):
        x = -.026 + .0148*i; z = (.011 if i % 2 else -.011)*(1 if 0 < i < 8 else .4)
        pts.append((x, .025 + math.sqrt(.0245**2 - z*z) + .0006 - (.0022 if i in (0, 8) else 0), z))
    must = [tube(f"mustard{i}", [[*a, .0034], [(a[0]+b[0])/2, .0504, (a[2]+b[2])/2, .0034], [*b, .0034]], "#f5bd16") for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    return "Corn dog on a flat wooden stick with a zigzag of mustard", [layer("Bread", "bread", batter), layer("Wood", "lumber", stick), layer("Spice_mustard", "spice", must)], {"mount": "surface"}

@piece("popsicle_stick")
def popsicle_stick():
    # 17 cm: rainbow ice 11 x 5.6 x 2.4 cm on a flat stick
    cols = ("#b886c8", "#5cbfae", "#a5d468", "#f6cf4c", "#f1707c")
    xs = (-.050, -.028, -.007, .015, .037, .066)
    bands = []
    for i, c in enumerate(cols):
        g = .00025*(i % 2)
        kids = [bx("slab", -.050, .034, .001+g, .025-g, -.028+g, .028-g, c, round=.45),
                cyl("nose", [.034, .013, 0], .028-g, .024-2*g, c, round=.45, blend=.004),
                cyl("flute_a", [.008, .0282, -.0125], .0058, .088, c, axis="x", round=.5, mode="sub", blend=.002),
                cyl("flute_b", [.008, .0282, .0125], .0058, .088, c, axis="x", round=.5, mode="sub", blend=.002),
                bx("band", xs[i], xs[i+1], -.02, .05, -.05, .05, c, mode="intersect")]
        bands.append(grp(f"band{i}", kids))
    ice = [grp("ice", bands)]
    W = "#dfb57a"
    stick = [bx("stick", -.108, -.035, .009, .016, -.0075, .0075, W, round=.25), cyl("tip", [-.108, .0125, 0], .0075, .007, W, round=.25)]
    return "Rainbow ice pop with two flutes on a flat wooden stick", [layer("Ice", "ice", ice, rough=.45), layer("Wood", "lumber", stick)], {"mount": "surface"}


# ---------------------------------------------------------------- sweets
@piece("birthday_cupcake")
def birthday_cupcake():
    # 7.5 cm across, 12.5 cm with the candle
    W = "#f1ebe0"
    liner = [lathe("cup", [0, 0, 0], [[.0255, 0], [.0345, .040]], "#e2d9c8")]
    for i in range(24):
        a = i*math.tau/24
        liner.append(rod(f"rib{i}", [.0252*math.cos(a), .002, .0252*math.sin(a)], [.0347*math.cos(a), .040, .0347*math.sin(a)], .0022, W, round_=1))
    cake = [lathe("crown", [0, 0, 0], [[.031, .034], [.0385, .042], [.036, .049], [.022, .055], [.002, .057]], "#e2a447")]
    pink = "#f29ab4"
    pts = []
    n = 22
    for i in range(n+1):
        t = i/n; a = t*math.tau*2.7; q = .030*(1-t)**.85 + .002
        pts.append([q*math.cos(a), .0535 + .030*t, q*math.sin(a), .0098*(1-t*.55)])
    ice = [lathe("core", [0, 0, 0], [[.030, .048], [.031, .054], [.020, .068], [.010, .080], [.003, .086]], pink),
           tube("swirl", pts, pink, blend=.001)]
    r = random.Random(8); spr = []
    for i in range(20):
        k = 1 + int(i*(n-6)/20); p = pts[k]; q = math.hypot(p[0], p[2]); a = math.atan2(p[2], p[0]) + r.uniform(-.15, .15); rr = p[3]
        at = ((q+rr*.72)*math.cos(a), p[1]+rr*.70, (q+rr*.72)*math.sin(a))
        yaw = r.uniform(0, math.pi); d = (.0028*math.cos(yaw), r.uniform(-.001, .001), .0028*math.sin(yaw))
        spr.append(rod(f"sp{i}", [at[j]-d[j] for j in range(3)], [at[j]+d[j] for j in range(3)], .0014, ("#d8323c", "#f4c531", "#5fb052", "#d8323c")[i % 4], round_=1))
    candle = [cyl("candle", [0, .097, 0], .0042, .038, "#f6c6d6", round=.2)]
    for i in range(4):
        candle.append(cyl(f"stripe{i}", [0, .086+.0085*i, 0], .0047, .0028, "#e2517f", rotate=[0, 0, 24], round=.3))
    wick = [rod("wick", [0, .114, 0], [0, .1215, 0], .0010, "#4a3f36", round_=1)]
    return "Birthday cupcake: pleated paper case, pink swirl, sprinkles and one unlit striped candle", [layer("Paper", "paper", liner), layer("Dough", "bread", cake),
        layer("Sugar_icing", "sugar", ice, rough=.55), layer("Sugar_sprinkles", "sugar", spr), layer("Wax", "wax", candle), layer("Cotton", "cotton", wick)], {"mount": "surface", "sockets": {"flame": {"for": "fire", "at": [0, .123, 0], "size": .008}}}

@piece("hot_fudge_sundae")
def hot_fudge_sundae():
    # tulip glass 11 cm across, 20 cm with the cherry
    G = "#dfeaee"; F = "#4a2314"; V = "#f6ecd2"
    foot = [lathe("foot", [0, 0, 0], [[.034, 0], [.035, .004], [.026, .009], [.010, .014], [.0075, .024], [.0085, .034], [.014, .042]], G)]
    bowl = [shell("bowl", [[.010, .038], [.024, .048], [.036, .070], [.044, .094], [.050, .110], [.060, .122]], .0028, G, floor=.006)]
    for i in range(8):
        a = i*math.tau/8
        bowl.append(ball(f"notch{i}", [.064*math.cos(a), .1275, .064*math.sin(a)], .026, G, mode="sub", blend=.004))
    def fill(n, y0, y1, c, gap=.0022):
        prof = [(.010, .038), (.024, .048), (.036, .070), (.044, .094), (.050, .110)]
        def rr(y): return next((a+(c_-a)*(y-b)/(d-b) for (a, b), (c_, d) in zip(prof, prof[1:]) if b <= y <= d), prof[-1][0]) - gap
        mids = [y for _, y in prof if y0 < y < y1]
        return lathe(n, [0, 0, 0], [[round(rr(y), 4), y] for y in (y0, *mids, y1)], c)
    cream = [fill("low", .045, .058, V), fill("mid", .066, .096, V),
             E("scoop", [0, .126, 0], [.084, .066, .084], V)]
    for i in range(7):
        a = i*math.tau/7 + .3
        cream.append(E(f"curl{i}", [.031*math.cos(a), .114, .031*math.sin(a)], [.030, .022, .030], V, blend=.006))
    fudge = [fill("f0", .040, .047, F, .0016), fill("f1", .056, .069, F, .0016), fill("f2", .094, .105, F, .0016),
             E("cap", [0, .1505, 0], [.062, .022, .062], F)]
    for i, (a, d) in enumerate(((20, 30), (75, 17), (130, 35), (200, 22), (265, 31), (325, 19))):
        c, s = cs(a), sn(a); y = .159 - d*.001
        fudge.append(tube(f"drip{i}", [[.020*c, .156, .020*s, .0065], [.0355*c, .147, .0355*s, .0048], [.042*c, .136 - (d-17)*.0002, .042*s, .0034], [.0425*c, y-.008, .0425*s, .0046]], F, blend=.002))
    whip = [E("w0", [0, .160, 0], [.048, .020, .048], "#fbf7ee")]
    pts = []
    for i in range(15):
        t = i/14; a = t*math.tau*2; q = .019*(1-t)+.002
        pts.append([q*math.cos(a), .162+.020*t, q*math.sin(a), .0075*(1-t*.5)])
    whip.append(tube("swirl", pts, "#fbf7ee"))
    cherry = [ball("cherry", [0, .188, 0], [.022, .021, .022], "#c8141f"), ball("dimple", [.001, .1995, 0], .006, "#c8141f", mode="sub", blend=.002)]
    stem = [tube("stem", [[0, .196, 0, .0015], [.004, .209, 0, .0015], [.013, .217, 0, .0015], [.022, .219, 0, .0019]], "#8c2a22")]
    return "Hot fudge sundae: tulip glass with layers of vanilla and fudge, cream and a cherry", [layer("Glass", "clear_glass", foot+bowl), layer("Sugar_cream", "sugar", cream+whip, rough=.6),
        layer("Chocolate", "chocolate", fudge, rough=.25), layer("Fruit", "fruit", cherry, rough=.2), layer("Plant", "vegetable", stem)], {"mount": "surface"}


# ---------------------------------------------------------------- sliced bread
def outline(n, s, y0, y1, c, i=0.0):
    """Shape of a slice of bread s wide, flat, its domed end to -z, pulled in by i."""
    h = s/2; q = s*.20
    return grp(n, [bx("body", -h+i, h-i, y0, y1, -h+q, h-i, c),
                   cyl("ear_l", [-h+q, (y0+y1)/2, -h+q], q-i, y1-y0, c, round=0),
                   cyl("ear_r", [h-q, (y0+y1)/2, -h+q], q-i, y1-y0, c, round=0),
                   bx("crown", -h+q, h-q, y0, y1, -h+i, -h+q+.001, c)])
def slice_(n, y, t, s, crust, crumb):
    return grp(n, [outline("crust", s, y, y+t, crust), outline("crumb", s, y-.0008, y+t+.0008, crumb, .0048)])
def half(n, y, t, s, crust, crumb):
    """Triangle half: the cut lies on z = 0, facing +z."""
    def part_(nm, y0, y1, c, i, front):
        return grp(nm, [grp("turn", [outline("o", s, y0, y1, c, i)], rotate=[0, 45, 0]),
                        bx("cut", -.2, .2, -.1, .2, -.2, front, c, mode="intersect", blend=.0012)])
    return grp(n, [part_("crust", y, y+t, crust, 0, -.0012), part_("crumb", y-.0008, y+t+.0008, crumb, .0048, 0)])
def filling(n, s, y0, y1, c, inset, front):
    return grp(n, [grp("turn", [outline("o", s, y0, y1, c, inset)], rotate=[0, 45, 0]),
                   bx("cut", -.2, .2, -.1, .2, -.2, front, c, mode="intersect", blend=.002)])
def pair(shapes_of, seed):
    """Two halves side by side, cut faces to the front."""
    out = []
    for k, (x, y, z, a, tilt) in enumerate(((-.040, 0, -.006, 26, 0), (.046, .025, .016, -34, -21))):
        out.append(grp(f"half{k}", shapes_of(k, random.Random(seed+k)), at=[x, y, z], rotate=[0, a, tilt]))
    return out
S_ = .112
W_ = .070   # half length of the cut face that fillings may use

@piece("peanut_butter_and_jelly_sandwich")
def pbj():
    # two triangles of white bread, 27 cm together, 3.8 cm high
    bread = pair(lambda k, r: [half("low", .001, .013, S_, "#c08142", "#f5e9ca"), half("up", .025, .013, S_, "#c08142", "#f5e9ca")], 1)
    def pb(k, r):
        kids = [filling("spread", S_, .0135, .0200, "#c8872f", .003, .0015)]
        for i in range(9):
            kids.append(E(f"b{i}", [-.062+.0155*i, .0170+r.uniform(-.001, .001), -.001], [.022, .0075, r.uniform(.008, .012)], "#c8872f", blend=.004))
        return kids
    def jelly(k, r):
        kids = [filling("spread", S_, .0195, .0255, "#8e1030", .004, .002)]
        for i, dy in enumerate((0, -.002, .001, 0, -.0035, 0, .001, -.0015)):
            x = -.058+.0165*i + r.uniform(-.003, .003)
            kids.append(E(f"j{i}", [x, .0222+dy*.6, .0008], [.020, .0085-dy, r.uniform(.009, .013)], "#8e1030", blend=.004))
        return kids
    return "Peanut butter and jelly sandwich on white bread, cut in two triangles", [layer("Bread", "bread", bread), layer("Butter_peanut", "butter", pair(pb, 3)), layer("Fruit_jelly", "fruit", pair(jelly, 7), rough=.25)], {"mount": "surface"}

@piece("tuna_sandwich")
def tuna_sandwich():
    # two triangles of brown bread, 4.6 cm high, flaked tuna and lettuce
    bread = pair(lambda k, r: [half("low", .001, .013, S_, "#8f5524", "#c6975c"), half("up", .033, .013, S_, "#8f5524", "#c6975c")], 1)
    def fish(k, r):
        kids = [filling("mass", S_, .0165, .033, "#e3c3a6", .008, -.001)]
        for i in range(20):
            x = -.055+.0058*i + r.uniform(-.002, .002); y = (.0215, .0285, .025)[i % 3] + r.uniform(-.001, .001)
            kids.append(E(f"flake{i}", [x, y, r.uniform(-.001, .003)], [r.uniform(.012, .018), r.uniform(.007, .010), r.uniform(.008, .012)], ("#e3c3a6", "#eed4bc", "#d4ab8e")[i % 3], rot=[0, r.uniform(-40, 40), r.uniform(-35, 35)], blend=.0012))
        return kids
    def leaf(k, r):
        kids = [filling("sheet", S_, .0132, .0172, "#79ad34", .002, -.001)]
        for i in range(13):
            x = -.060+.010*i
            kids.append(E(f"w{i}", [x, .0165+(.0022 if i % 2 else -.0012), .001 if i % 2 else .003], [.019, .0052, .013], "#79ad34", rot=[0, 0, 18 if i % 4 < 2 else -18], blend=.005))
        return kids
    return "Tuna sandwich on brown bread with lettuce, cut in two triangles", [layer("Bread", "bread", bread), layer("Fish", "fish", pair(fish, 13)), layer("Leaf", "vegetable", pair(leaf, 5))], {"mount": "surface"}

@piece("egg_salad_sandwich")
def egg_salad_sandwich():
    # two thick triangles of white sandwich bread, 4.8 cm high, chunky egg salad
    bread = pair(lambda k, r: [half("low", .001, .013, S_, "#d29a55", "#f8efd6"), half("up", .035, .013, S_, "#d29a55", "#f8efd6")], 1)
    def yolk(k, r):
        kids = [filling("mass", S_, .0132, .0355, "#f4d870", .006, -.001)]
        for i in range(17):
            x = -.058+.0072*i; y = (.0185, .030, .024)[i % 3]
            kids.append(E(f"lump{i}", [x, y+r.uniform(-.0015, .0015), r.uniform(-.001, .0025)], [r.uniform(.012, .016)]*2+[.012], "#f4d870" if i % 4 else "#eec23f", blend=.003))
        return kids
    def white(k, r):
        kids = []
        for i, (x, y) in enumerate(((-.049, .027), (-.031, .019), (-.010, .029), (.006, .020), (.028, .027), (.047, .021))):
            kids.append(box(f"cube{i}", P(x+r.uniform(-.003, .003), y, .002), P(.0115, .0105, .010), "#fdfbf0", round=.55, rotate=[r.uniform(-20, 20), r.uniform(-35, 35), r.uniform(-35, 35)]))
        return kids
    def herb(k, r):
        return [E(f"chive{i}", [x, y, .0048], [.0055, .0035, .004], "#6f9a2c", rot=[0, 0, r.uniform(-60, 60)]) for i, (x, y) in enumerate(((-.0436, .0185), (-.0004, .0185), (.0428, .0185), (.0212, .0185)))]
    return "Egg salad sandwich on soft white bread, cut in two triangles", [layer("Bread", "bread", bread), layer("Food_egg", "cheese", pair(yolk, 17)), layer("Food_white", "cheese", pair(white, 23)), layer("Herb", "herb", pair(herb, 2))], {"mount": "surface"}

@piece("blt_sandwich")
def blt_sandwich():
    # two whole slices of toast 11.5 cm, 7 cm high: lettuce, tomato, wavy bacon
    s = .112
    bread = [slice_("low", .001, .014, s, "#8d5120", "#dca04e"),
             grp("lid", [slice_("up", 0, .015, s, "#96571f", "#e2a852")], at=[.002, .050, -.004], rotate=[0, 5, 0])]
    leaf = [grp("leaf", [lettuce("l", 0, R=.068, waves=9, seed=4, amp=.0052)], at=[0, .0215, 0])]
    tom = [tomato(f"tom{i}", [x, .0315, z], R=.027, rot=[a, 0, b]) for i, (x, z, a, b) in enumerate(((-.030, .040, 3, 3), (.028, .042, 4, -3), (.026, -.028, -3, 0), (-.028, -.026, 0, 3)))]
    bac, fat = [], []
    def strip(n, along, at, turn, phase):
        red, pale = [], []
        for i in range(8):
            x = -.0595+.017*i; up = 1 if (i+phase) % 2 else -1
            red.append(box(f"s{i}", P(x, up*.0022, 0), [.0205, .0048, .026], "#9e3a24", round=.6, rotate=[0, 0, up*15 if i % 2 else -up*15], blend=.003))
            pale.append(box(f"f{i}", P(x, up*.0022+.0007, .003), [.0205, .0048, .006], "#e9b48c", round=.6, rotate=[0, 0, up*15 if i % 2 else -up*15], blend=.002))
        bac.append(grp(n, red, at=at, rotate=[0, turn, 0])); fat.append(grp(n+"_fat", pale, at=at, rotate=[0, turn, 0]))
    strip("a", 0, [-.004, .0405, .034], 7, 0); strip("b", 0, [.004, .0445, .008], -9, 0); strip("c", 0, [0, .0425, -.030], 4, 0)
    return "BLT: toasted bread, wavy bacon, tomato slices and lettuce", [layer("Bread", "bread", bread), layer("Leaf", "vegetable", leaf), layer("Fruit", "fruit", tom),
        layer("Pork", "pork", bac, rough=.45), layer("Pork_fat", "pork", fat, rough=.45)], {"mount": "surface"}


run(__file__)
