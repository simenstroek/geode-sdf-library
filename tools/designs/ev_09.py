"""Food: fruit and ready foods. python tools/designs/ev_09.py [id ...] [cNN]. Everything is built centred on x = z = 0."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from ev_08 import slab

def food(is_, aka, about, *layers, **k):
    """layers: (name, material, shapes, roughness[, metallic]); k: contents, sockets, parts, hollow (layer names)."""
    lt = {l[0]: {"material": l[1]} for l in layers}
    for n in k.pop("hollow", ()): lt[n]["hollow"] = True
    return about, tags(is_, list(aka), "ground", lt, setting=["kitchen"], **k), [L(l[0], l[2], *l[3:]) for l in layers]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 5) for v in a], "to": [round(v, 5) for v in b], "radius": r, "color": c, "blend": 0, "round": k.pop("round", .3), **k}
def floor(c="#888888", y=0): return box("floor", [0, y-.3, 0], [.9, .6, .9], c, mode="sub")
def leaf(at, ln, w, yaw=0, pitch=0, c="#3f9b35", rib="#7cc455", t=.0045):
    return grp("leaf", [grp("blade", [ball("a", [0, 0, 0], [w, t, ln], c), ball("tip", [0, 0, ln*.32], [w*.45, t*.9, ln*.55], c, blend=.004)]),
                        box("rib", [0, t*.45, 0], [w*.07, t*.35, ln*.8], rib, round=.5)], at=list(at), rotate=[pitch, yaw, 0])
def skin(n, body, spots, c, rise=.0007):
    """The body's surface in another colour where the spots pass through it (body: shapes with a size)."""
    return grp(n, [grp("spots", spots), grp("over", inflate(body, rise, c), mode="intersect")])
def turn(a): return math.radians(a)

def apple():
    c, brown = "#d5202c", "#6b4226"
    body = [ball("core", [0, .038, 0], [.082, .072, .080], c), ball("sh_l", [-.013, .048, 0], [.056, .052, .066], c, blend=.012), ball("sh_r", [.013, .048, 0], [.056, .052, .066], c, blend=.012), ball("foot", [0, .024, 0], [.056, .046, .056], c, blend=.012)]
    s = [*body, skin("blush", body, [ball("y", [-.030, .020, .030], [.05, .045, .05], "#f0a92e"), ball("y2", [-.038, .032, .012], [.03, .04, .03], "#f0a92e")], "#e9772a"),
         ball("dimple", [0, .081, 0], [.030, .022, .030], "#b9781f", mode="sub", blend=.008), ball("eye", [0, -.001, 0], [.016, .012, .016], "#7a4a1c", mode="sub", blend=.003)]
    stem = [rod("stalk", [0, .062, 0], [.003, .080, 0], .0028, brown), rod("stalk_top", [.003, .079, 0], [.009, .092, 0], .0028, brown)]
    return food("apple", ["red apple", "fruit"], "Red apple: round shoulders, dimple with a brown stalk and one green leaf, warm blush low down.",
                ("Fruit", "fruit", s, .3), ("Wood_stem", "wood", stem, .8), ("Leaf", "leaf", [leaf((.022, .083, .004), .042, .022, 80, -16)], .6))

def banana():
    c, tip, brown = "#ffd632", "#5a3a1a", "#7a5a25"
    pts = [(0, .050, -.078, .009), (0, .032, -.060, .016), (0, .020, -.030, .020), (0, .018, .006, .0205), (0, .022, .042, .019), (0, .034, .068, .014), (0, .046, .084, .0085)]
    s = [spl("body", pts, c), ball("tip", [0, .048, .087], [.013, .012, .014], tip, blend=.003), ball("neck", [0, .052, -.081], [.017, .016, .017], "#b9c23a", blend=.006),
         box("facet_l", [-.064, .03, 0], [.094, .2, .3], c, mode="sub"), box("facet_r", [.064, .03, 0], [.094, .2, .3], c, mode="sub")]
    s += [ball(f"freckle{i}", [x, y, z], [.004, .004, .006], "#a8761f") for i, (x, y, z) in enumerate(((.0165, .028, -.024), (.0168, .022, .016), (.0163, .034, .036), (-.0165, .026, .002), (.0166, .016, -.004)))]
    return food("banana", ["plantain", "fruit"], "One curved yellow banana with flat sides, a green-brown stalk and a dark tip.",
                ("Fruit", "fruit", s, .45), ("Wood_stem", "wood", [rod("stalk", [0, .051, -.081], [0, .064, -.094], .0055, brown), rod("cap", [0, .063, -.093], [0, .066, -.096], .0062, tip)], .8))

def orange():
    c, pit, R = "#ff8f14", "#e0700a", .040
    s = [ball("body", [0, R, 0], [2*R, 2*R*.97, 2*R], c)]
    for i in range(64):
        y = 1-2*(i+.5)/64; r = math.sqrt(1-y*y); a = i*2.39996
        s.append(ball(f"pit{i}", [(R+.0021)*r*math.cos(a), R+(R*.97+.0021)*y, (R+.0021)*r*math.sin(a)], .0058, pit, mode="sub"))
    s.append(floor(c, .002))
    star = [ball(f"sepal{i}", [.0075*math.cos(turn(i*72)), .0778, .0075*math.sin(turn(i*72))], [.014, .0045, .0075], "#4d8f2a", rotate=[0, -i*72, 0]) for i in range(5)]
    star += [rod("knob", [0, .0765, 0], [0, .083, 0], .0038, "#7a8f2e")]
    return food("orange", ["tangerine", "mandarin", "fruit"], "Round orange with pitted peel and a green star stalk.", ("Fruit", "fruit", s, .5), ("Leaf", "leaf", star, .6))

def lemon():
    c, pit = "#ffd81f", "#eab80c"
    s = [ball("body", [0, .031, 0], [.060, .060, .078], c), ball("nose", [0, .031, .040], [.020, .020, .022], c, blend=.012), ball("tail", [0, .031, -.039], [.022, .022, .022], c, blend=.012),
         ball("stalk_scar", [0, .031, -.0505], [.008, .008, .006], "#6f8a2a")]
    for i in range(56):
        z = 1-2*(i+.5)/56; r = math.sqrt(1-z*z); a = i*2.39996
        if abs(z) < .88: s.append(ball(f"pit{i}", [.0315*r*math.cos(a), .031+.0315*r*math.sin(a), .0405*z], .0047, pit, mode="sub"))
    s.append(floor(c, .002))
    return food("lemon", ["citrus", "fruit"], "Yellow lemon with pointed ends and pitted skin.", ("Fruit", "fruit", s, .45))

def mango():
    c = "#ff9a1f"
    body = [ball("belly", [0, .045, -.012], [.082, .090, .092], c), ball("toe", [0, .036, .030], [.062, .062, .060], c, blend=.022)]
    s = [*body, skin("blush", body, [ball("r", [.004, .080, -.030], [.090, .062, .074], "#e8362a"), ball("r2", [.034, .058, -.014], [.040, .050, .046], "#e8362a")], "#e8432a", .0006),
         skin("green", body, [ball("g", [-.006, .014, .056], [.072, .050, .052], "#b9c930")], "#c5c432", .0007),
         ball("dimple", [0, .094, -.016], [.014, .012, .014], "#8a5a1a", mode="sub", blend=.004), floor(c, .002)]
    green = [rod("stalk", [0, .082, -.015], [0, .102, -.019], .0032, "#6b4a22"), leaf((.020, .099, -.010), .052, .024, 65, -10)]
    return food("mango", ["fruit"], "Kidney-shaped mango, orange with a red blush and a green-yellow tip, stalk with one leaf.", ("Fruit", "fruit", s, .35), ("Leaf", "leaf", green, .6))

def coconut():
    c, lit, dark = "#7a4a28", "#a9753f", "#2e1a0e"
    body = [ball("husk", [0, .068, 0], [.140, .140, .170], c)]
    fib = []
    for i in range(30):
        a, z = i*47 % 360, -.045+.09*((i*11) % 30)/29
        fib.append(box(f"f{i}", [0, .068, z], [.0022, .2, .075], lit, rotate=[0, 0, a]))
    s = [*body, skin("fibres", body, fib, lit, .0009)]
    for i, (x, y) in enumerate(((0, .030), (-.023, -.006), (.023, -.006))):
        z = .085*math.sqrt(1-(x/.07)**2-(y/.07)**2)
        s += [ball(f"rim{i}", [x, .072+y, z-.0085], .022, lit), ball(f"eye{i}", [x, .072+y, z+.0045], .019, dark, mode="sub")]
    s += [spl(f"tuft{i}", [(0, .072, -.076, .007), (x, .072+y, -.094, .003)], lit) for i, (x, y) in enumerate(((0, .016), (.014, -.004), (-.012, -.010), (.004, -.016)))]
    s.append(floor(c, .002))
    return food("coconut", ["cocoanut", "fruit"], "Brown hairy coconut with three dark eyes and a fibre tuft.", ("Fruit_husk", "fruit", s, .9))

def watermelon():
    c, dark = "#4fa53c", "#1d5e28"
    body = [ball("rind", [0, .128, 0], [.270, .262, .360], c)]
    bars = [box(f"s{k}_{i}", [0, .128, -.156+.052*i], [.019 if i % 2 else .022, .6, .056], dark, rotate=[0, 0, k*22.5+(1.8 if i % 2 else -1.8)]) for k in range(8) for i in range(7)]
    s = [*body, skin("stripes", body, bars, dark, .001), floor(c, .002)]
    flesh = [ball("flesh", [0, .128, 0], [.225, .217, .312], "#f0425a")]
    stem = [rod("stalk", [0, .128, .175], [0, .144, .192], .0065, "#8a7a35"), rod("curl", [0, .143, .191], [.016, .160, .190], .0048, "#8a7a35")]
    return food("watermelon", ["water melon", "melon", "fruit"], "Whole striped watermelon with a curly stalk; red flesh inside.", ("Fruit_rind", "fruit", s, .4), ("Fruit_flesh", "fruit", flesh, .5), ("Wood_stem", "wood", stem, .8))

def egg():
    c = "#f6e3c4"
    s = [lathe("shell", [0, .030, 0], [[0, -.030], [.0125, -.0275], [.0200, -.020], [.0232, -.008], [.0226, .002], [.0190, .014], [.0135, .0232], [.0082, .0282], [0, .030]], c)]
    return food("egg", ["eggs", "hen egg", "chicken egg"], "One cream-coloured hen's egg, blunt end down.", ("Food", "food", s, .35))

def hamburger():
    bun, crumb, seed = "#d8892f", "#f3d596", "#fdf0c8"
    bread = [lathe("bottom", [0, .011, 0], [[.044, -.011], [.052, -.006], [.053, .004], [.049, .011]], bun),
             lathe("top", [0, .072, 0], [[.050, -.017], [.056, -.011], [.053, .002], [.043, .012], [.027, .019], [0, .022]], bun)]
    for i, (r, a) in enumerate([(0, 0)]+[(.018, j*60+10) for j in range(6)]+[(.034, j*36) for j in range(10)]):
        y = .0936 if r == 0 else .0920 if r < .02 else .0868
        bread.append(ball(f"seed{i}", [r*math.cos(turn(a)), y, r*math.sin(turn(a))], [.0075, .0038, .0046], seed, rotate=[0, (i*53) % 180, 0]))
    green = [cyl("sheet", [0, .024, 0], .052, .007, "#5fbf35", round=.3)]+[ball(f"frill{i}", [.052*math.cos(turn(i*30)), .023+(.003 if i % 2 else -.001), .052*math.sin(turn(i*30))], [.028, .009, .028], "#6fd03e" if i % 2 else "#4faa2c") for i in range(12)]
    tomato = [cyl("slice", [0, .0305, 0], .054, .009, "#e3392c", round=.3)]
    patty = [cyl("patty", [0, .0425, 0], .056, .018, "#6e3519", round=.55)]+[ball(f"crust{i}", [.052*math.cos(turn(i*40+5)), .043, .052*math.sin(turn(i*40+5))], [.014, .012, .014], "#5a2912", blend=.004) for i in range(9)]
    ch = "#ffc21c"
    cheese = [box("slice", [0, .0525, 0], [.092, .0055, .092], ch, rotate=[0, 22, 0], round=.1)]
    for i in range(4):
        a = turn(i*90+23); x, z = math.cos(a), -math.sin(a)
        cheese.append(rod(f"droop{i}", [.052*x, .0525, .052*z], [.062*x, .040, .062*z], .0065, ch, round=.9))
    return food("hamburger", ["burger", "cheeseburger"], "Cheeseburger: domed seeded bun, frilly lettuce, tomato, thick patty, melting cheese.",
                ("Bread", "bread", bread, .55), ("Meat", "meat", patty, .6), ("Cheese", "cheese", cheese, .35), ("Vegetable_lettuce", "vegetable", green, .5), ("Vegetable_tomato", "vegetable", tomato, .3))

def pizza():
    crust, ch, red = "#d99a46", "#ffd052", "#c0301c"
    bread = [cyl("base", [0, .007, 0], .160, .014, crust, round=.2), grp("edge", [cyl("o", [0, .015, 0], .175, .030, crust, round=.7), cyl("i", [0, .02, 0], .148, .05, "#b9762c", mode="sub")])]
    bread += [ball(f"bubble{i}", [.161*math.cos(turn(a)), .022, .161*math.sin(turn(a))], [.034, .019, .034], "#c07f31", blend=.008) for i, a in enumerate((15, 80, 140, 205, 265, 330))]
    cheese = [cyl("sauce", [0, .0145, 0], .152, .006, "#d8432a"), cyl("melt", [0, .0170, 0], .139, .007, ch, round=.3)]
    cheese += [ball(f"blob{i}", [r*math.cos(turn(a)), .018, r*math.sin(turn(a))], [d, .0065, d*.8], "#ffe18a") for i, (r, a, d) in enumerate(((.10, 30, .05), (.06, 150, .06), (.11, 200, .045), (.09, 300, .055), (.02, 0, .04), (.12, 100, .04)))]
    pep = [(0, 0), (.085, 0), (.085, 60), (.085, 122), (.085, 180), (.085, 241), (.085, 300), (.043, 93), (.045, 275), (.122, 35), (.120, 215)]
    meat = [cyl(f"pep{i}", [r*math.cos(turn(a)), .0215, r*math.sin(turn(a))], .022, .006, red, round=.35) for i, (r, a) in enumerate(pep)]
    veg = [grp(f"pepper{i}", [cyl("o", [0, 0, 0], .014, .006, "#3f9b35", round=.3), cyl("i", [0, 0, 0], .008, .02, "#3f9b35", mode="sub")], at=[r*math.cos(turn(a)), .0225, r*math.sin(turn(a))]) for i, (r, a) in enumerate(((.045, 25), (.113, 148), (.050, 200), (.118, 278), (.115, 335)))]
    veg += [grp(f"olive{i}", [cyl("o", [0, 0, 0], .009, .006, "#2f2a30", round=.3), cyl("i", [0, 0, 0], .0035, .02, "#2f2a30", mode="sub")], at=[r*math.cos(turn(a)), .0225, r*math.sin(turn(a))]) for i, (r, a) in enumerate(((.050, 340), (.05, 148), (.125, 80), (.075, 328), (.125, 250), (.115, 5)))]
    return food("pizza", ["pizza pie", "pepperoni pizza"], "Whole pepperoni pizza: puffy raised crust, tomato rim, melted cheese, green pepper rings and olives.",
                ("Bread", "bread", bread, .7), ("Cheese", "cheese", cheese, .35), ("Meat_pepperoni", "meat", meat, .4), ("Vegetable_topping", "vegetable", veg, .4))

def sandwich():
    crust, crumb = "#b97a35", "#fbe7b4"
    A, Z = .058, .037   # half the cut edge, half the depth: cut face toward +z
    def tri(n, y, h, c, grow=0, **k):
        """Right triangle, cut edge along x at z = Z + grow."""
        a = A+grow; t = math.degrees(math.atan2(2*Z, A)); g = 2*A*2*Z/math.hypot(A, 2*Z)
        def side(sx): return grp(f"side{sx}", [box("half", [0, 0, .045], [.15, h+.004, .09], c)], at=[sx*a, 0, Z+grow], rotate=[0, -sx*t, 0], mode="intersect")
        return grp(n, [box("slab", [0, 0, 0], [2*a, h, 2*(Z+grow)], c, round=k.pop("round", .15)), side(1), side(-1)], at=[0, y+h/2, 0])
    bread = [tri("low", 0, .018, crust), tri("low_crumb", .0015, .0175, crumb, -.003), box("low_face", [0, .010, Z-.001], [2*A-.016, .014, .004], crumb),
             tri("top", .046, .020, crust), tri("top_crumb", .0475, .0195, crumb, -.003), box("top_face", [0, .056, Z-.001], [2*A-.016, .016, .004], crumb)]
    green = [tri("leaf", .0175, .007, "#63c23a", .001)]+[ball(f"frill{i}", [-.046+.0131*i, .021+(.0025 if i % 2 else -.001), Z-.001], [.020, .008, .014], "#74d247" if i % 2 else "#4fa82c") for i in range(8)]
    tomato = [cyl(f"slice{i}", [x, .028, Z-.019], .021, .008, "#e2382b", round=.3) for i, x in enumerate((-.024, .014))]
    ham = [tri("ham", .0305, .007, "#f08f8c", -.001)]+[ball(f"fold{i}", [x, .0345, Z-.002], [.032, .009, .012], "#f5a09c") for i, x in enumerate((-.030, .002, .033))]
    ch = "#ffc72a"
    cheese = [tri("cheese", .037, .0095, ch, 0), box("corner", [.022, .037, Z+.001], [.020, .020, .005], ch, rotate=[0, 0, 45])]
    return food("sandwich", ["sarnie", "sub", "club sandwich"], "Triangle half sandwich, cut face forward: two slices of bread with crust, lettuce, tomato, ham and cheese.",
                ("Bread", "bread", bread, .75), ("Vegetable_lettuce", "vegetable", green, .5), ("Meat_ham", "meat", ham, .45), ("Cheese", "cheese", cheese, .35), ("Vegetable_tomato", "vegetable", tomato, .3))

def cake():
    sp, fill, ic, drip, red = "#e9b25a", "#fff3e0", "#ff8fbb", "#ff8fbb", "#d11f33"
    sponge = [cyl("low", [0, .040, 0], .145, .080, sp, round=.08), cyl("high", [0, .112, 0], .095, .068, sp, round=.08)]
    icing = [cyl("fill_low", [0, .038, 0], .1475, .010, fill), cyl("fill_high", [0, .110, 0], .0975, .009, fill)]
    for n, y, R, m in (("low", .080, .145, 16), ("high", .146, .095, 11)):
        icing.append(cyl(f"cap_{n}", [0, y, 0], R+.005, .016, ic, round=.45))
        for i in range(m):
            a = turn(i*360/m+7); ln = (.022, .012, .030, .016)[i % 4]; x, z = (R+.001)*math.cos(a), (R+.001)*math.sin(a)
            icing.append(rod(f"drip_{n}{i}", [x, y-.004, z], [x, y-.004-ln, z], .0075, drip, round=.95))
    cherries = [ball(f"cherry{i}", [.119*math.cos(turn(i*45+22)), .097, .119*math.sin(turn(i*45+22))], .025, red) for i in range(8)]
    wax, sockets = [], {}
    for i, col in enumerate(("#4fb3ff", "#ffd23c", "#6ed36a", "#ffffff", "#b98cff")):
        a = turn(i*72+90); x, z = (round(.052*math.cos(a), 4), round(.052*math.sin(a), 4))
        wax += [cyl(f"candle{i}", [x, .176, z], .0075, .050, col, round=.15), cyl(f"wick{i}", [x, .204, z], .0028, .010, "#33271f")]
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": [x, .209, z], "size": .008}
    return food("cake", ["birthday cake", "party cake"], "Two-tier cake: golden sponge with cream filling, pink dripping icing, cherries and five candles.",
                ("Food_sponge", "food", sponge, .8), ("Food_icing", "food", icing, .35), ("Fruit_cherry", "fruit", cherries, .2), ("Wax_candles", "wax", wax, .4), sockets=sockets)

def cookie():
    c, ch = "#dd9c4e", "#4a2410"
    disc = [(0, 0, .034), (.015, .010, .027), (-.014, .012, .028), (-.012, -.015, .028), (.017, -.012, .025)]
    dough = [slab("dough", disc, .012, c, rnd=.5, blend=.006), ball("dome", [0, .008, 0], [.070, .014, .068], c, blend=.008), floor(c)]
    chips = [box(f"chip{i}", [x, y+.004, z], [d, .009, d*.85], ch, rotate=[8*(-1)**i, i*47, 6], round=.45) for i, (x, z, d, y) in enumerate(((0, .004, .015, .0135), (.022, .016, .012, .011), (-.019, .018, .013, .0115), (-.024, -.015, .011, .0105), (.012, -.018, .013, .0115), (.027, -.008, .010, .012), (-.006, .030, .010, .0105), (-.006, -.033, .009, .010)))]
    return food("cookie", ["biscuit", "chocolate chip cookie"], "Golden chocolate chip cookie with an uneven edge.", ("Bread", "bread", dough, .85), ("Chocolate_chips", "chocolate", chips, .4))

def candy():
    paper, band = "#e8283f", "#ffd23c"
    body = [ball("wrap", [0, .0175, 0], [.052, .035, .036], paper)]
    wrap = [*body, skin("stripes", body, [box(f"s{i}", [x, .02, 0], [.0075, .044, .042], band, rotate=[0, 28, 0]) for i, x in enumerate((-.015, 0, .015))], band, .0006)]
    for sx in (-1, 1):
        wrap.append(ball(f"knot{sx}", [sx*.027, .0175, 0], [.010, .012, .012], band, blend=.003))
        for j, a in enumerate((-34, 0, 34)):
            d = turn(a); wrap.append(ball(f"fan{sx}{j}", [sx*(.028+.0125*math.cos(d)), .0175+(.001 if j == 1 else 0), .0125*math.sin(d)], [.026, .0065 if j != 1 else .005, .012], paper if j != 1 else "#ff5266", rotate=[0, -sx*a, 0], blend=.002))
    return food("candy", ["sweet", "sweets", "bonbon"], "Wrapped sweet: striped red and yellow paper twisted into a fan at each end.",
                ("Sugar", "sugar", [ball("sweet", [0, .0175, 0], [.042, .028, .029], "#ffb347")], .2), ("Paper_wrapper", "paper", wrap, .3), hollow=("Paper_wrapper",))

def popcorn():
    red, white = "#d9242f", "#fbf6ea"
    cup = [lathe("cup", [0, .085, 0], [[.053, -.085], [.078, .085]], red)]
    bars = [box(f"stripe{i}", [.07*math.cos(turn(i*36)), .085, -.07*math.sin(turn(i*36))], [.075, .2, .021], white, rotate=[0, i*36, 0]) for i in range(10)]
    s = [*cup, grp("stripes", [grp("bars", bars), grp("over", [lathe("o", [0, .085, 0], [[.0538, -.085], [.0788, .085]], white)], mode="intersect")]),
         cyl("rim", [0, .171, 0], .081, .010, white, round=.4), lathe("inside", [0, .12, 0], [[.058, -.07], [.074, .062]], white, mode="sub")]
    corn = [lathe("bed", [0, .140, 0], [[.062, -.032], [.072, .022], [.055, .046], [.028, .062], [0, .068]], "#f7dc8a")]
    spots = [(.060, j*40, .176) for j in range(9)]+[(.043, j*60+20, .198) for j in range(6)]+[(.022, j*90, .214) for j in range(4)]+[(0, 0, .226)]
    for i, (r, a, y) in enumerate(spots):
        x, z = r*math.cos(turn(a)), r*math.sin(turn(a)); c = ("#fff3c4", "#fffaf0", "#ffe58f")[i % 3]
        corn.append(ball(f"k{i}", [x, y, z], .027, c))
        corn += [ball(f"k{i}_{j}", [x+.011*math.cos(turn(i*77+j*130)), y+.007*(1 if j else -.3), z+.011*math.sin(turn(i*77+j*130))], .019, c, blend=.002) for j in range(2)]
    return food("popcorn", ["pop corn", "bucket of popcorn"], "Red and white striped flared bucket heaped with popcorn.", ("Cardboard", "cardboard", s, .6), ("Food_popcorn", "food", corn, .8), hollow=("Cardboard",))

def honey_pot():
    c, drip, dark = "#d98a1e", "#ffc52e", "#2b2118"
    body = [ball("belly", [0, .054, 0], [.130, .112, .130], c)]
    out = lambda y: .065*math.sqrt(1-((y-.054)/.056)**2)-.004
    runs = [cyl("collar", [0, .101, 0], out(.101)+.006, .012, drip, round=.6)]
    for i, (a, end) in enumerate(((20, .066), (58, .083), (92, .052), (128, .078), (175, .062), (225, .074), (275, .058), (325, .072))):
        ys = [.101-(.101-end)*k/5 for k in range(6)]
        runs += [ball(f"run{i}_{k}", [out(y)*math.cos(turn(a)), y, out(y)*math.sin(turn(a))], .022 if k == 5 else .017, drip, blend=.004) for k, y in enumerate(ys)]
    pot = [*body, floor(c, .004), *runs, cyl("neck", [0, .106, 0], .040, .016, c), cyl("lip", [0, .113, 0], .047, .008, "#b86f12", round=.4)]
    lid = [cyl("disc", [0, .119, 0], .050, .009, c, round=.35), ball("dome", [0, .121, 0], [.078, .024, .078], c, blend=.004)]
    bee = [ball("abdomen", [-.006, .141, 0], [.032, .023, .024], "#ffd21f"), ball("head", [.015, .142, 0], .019, dark, blend=.001)]
    bee += [skin("bands", [bee[0]], [box(f"b{i}", [x, .141, 0], [.0055, .05, .05], dark) for i, x in enumerate((-.013, -.001))], dark, .0005),
            ball("wing_f", [-.004, .1535, .010], [.018, .006, .022], "#eef6ff", rotate=[-28, 0, 0]),
            ball("wing_b", [-.004, .1535, -.010], [.018, .006, .022], "#eef6ff", rotate=[28, 0, 0]),
            ball("eye_f", [.020, .1455, .0068], .0052, "#ffffff"), ball("eye_b", [.020, .1455, -.0068], .0052, "#ffffff")]
    return food("honey_pot", ["honey", "honey jar", "jar of honey"], "Round amber honey pot with sculpted honey drips and a bee on the lid.",
                ("Ceramic", "ceramic", pot, .15), ("Ceramic_lid", "ceramic", [*lid, *bee], .2), hollow=("Ceramic",), parts={"lid": {"layers": ["Ceramic_lid"], "joint": "loose"}})

def milk_carton():
    w, blue, fold = "#f8f8f4", "#3d86d8", "#c9d2da"
    W, H = .074, .168
    def roof(y, c): return [grp(f"slope{s}", [box("half", [0, -.2, 0], [.3, .4, .3], c)], at=[0, y, 0], rotate=[s*42, 0, 0], mode="intersect") for s in (1, -1)]
    top = H+math.tan(turn(42))*W/2
    gable = grp("gable", [box("stock", [0, H+.02, 0], [W, .05, W], w), *roof(top, w)])
    body = box("body", [0, H/2, 0], [W, H, W], w, round=.08)
    s = [body, gable, box("fin", [0, top+.004, 0], [W, .022, .008], w, round=.2),
         skin("band", [body], [box("lo", [0, .052, 0], [.2, .070, .2], blue), ball("wave", [-.016, .088, 0], [.050, .026, .2], blue), ball("wave2", [.024, .086, 0], [.040, .018, .2], blue)], blue, .0006),
         box("seam", [0, H, 0], [.2, .0022, .2], fold, mode="seam", blend=.0015)]
    s += [rod(f"crease{sx}{sz}", [sx*W/2, H, sz*W/2], [sx*W/2, H+.024, 0], .0017, fold, mode="sub") for sx in (-1, 1) for sz in (-1, 1)]
    n = (0, math.cos(turn(42)), math.sin(turn(42))); mid = (.012, (H+top)/2, W/4)
    at = lambda d: [mid[0], mid[1]+n[1]*d, mid[2]+n[2]*d]
    cap = [rod("collar", at(-.003), at(.004), .0135, blue, round=.15), rod("cap", at(.003), at(.014), .0115, blue, round=.2)]
    return food("milk_carton", ["milk", "carton of milk"], "Gable-top milk carton, white with a blue wavy lower half and a blue screw cap.",
                ("Cardboard", "cardboard", s, .5), ("Plastic_cap", "plastic", cap, .3), contents=["milk"], hollow=("Cardboard",), parts={"cap": {"layers": ["Plastic_cap"], "joint": "loose"}})

def soda_can():
    red, al = "#e0252f", "#d6dbe0"
    body = [lathe("can", [0, .061, 0], [[.024, -.061], [.028, -.058], [.033, -.050], [.033, .046], [.0285, .056], [.0275, .0595]], red)]
    s = [*body, lathe("base", [0, .006, 0], [[.0242, -.006], [.0284, -.003], [.0334, .005], [.0334, .0065]], al), lathe("shoulder", [0, .112, 0], [[.0334, -.006], [.0334, -.005], [.0289, .005], [.0279, .0085]], al),
         cyl("rim", [0, .1195, 0], .029, .005, al, round=.3), cyl("well", [0, .123, 0], .0255, .008, al, mode="sub"), ball("punt", [0, -.003, 0], [.04, .018, .04], al, mode="sub")]
    for n, y, h in (("wave", .060, .022), ("line", .040, .005)):
        s.append(grp(n, [cyl("o", [0, y, 0], .0336, h, "#f7f7f2"), cyl("i", [0, y, 0], .030, h+.01, "#f7f7f2", mode="sub")]))
    s += [cyl("rivet", [0, .1198, 0], .0035, .003, al, round=.5), grp("tab", [cyl("o", [0, .1202, .010], .0085, .0026, "#aeb6bf", round=.3), cyl("i", [0, .1202, .0115], .0048, .02, "#aeb6bf", mode="sub"), box("neck", [0, .1202, .002], [.007, .0026, .010], "#aeb6bf")]),
          ball("mouth", [0, .1192, -.011], [.015, .004, .012], "#3a3f45", mode="sub")]
    return food("soda_can", ["soda", "pop", "fizzy drink", "can", "cola"], "Red drink can with silver ends, a white band and a pull tab.", ("Aluminium", "aluminium", s, .28, .7), contents=["water"], hollow=("Aluminium",))

TYPES = {f.__name__: f for f in (apple, banana, orange, lemon, mango, coconut, watermelon, egg, hamburger, pizza, sandwich, cake, cookie, candy, popcorn, honey_pot, milk_carton, soda_can)}
if __name__ == "__main__": write(TYPES, sys.argv[1:], pack="food/props/food")
