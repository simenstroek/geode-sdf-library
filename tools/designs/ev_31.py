"""Food, vehicles and public buildings. python tools/designs/ev_31.py [id ...] [cNN]. Also writes each type.json."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_10 import wheels, wheel, road
from ev_11 import thing, part, rod, span, slab
from ev_09 import food, leaf
from ev_20 import pol, lat, mktype
from ev_30 import wedge, sectors, star_
from animal_kit import ROOT, write, spl
from sdfkit import S, ring, rad, cyl, box, ball, grp, lin, lathe

WHITE, DK, GREY, CHROME, TYRE = "#f4f6f8", "#30353c", "#9aa4ad", "#d3dbe2", "#2b2d31"
RED, BLUE, YEL, GRN, ORG, PINK, PUR = "#e8453c", "#2f7fd6", "#ffc928", "#3fae5a", "#ff8a1f", "#ff7fb0", "#8a4fd0"
LEAF = "#4e9e3a"
def ell(n, at, d, c, rot=(0, 0, 0), **k): return ball(n, list(at), list(d), c, rotate=list(rot), **k)
def bowl(c, rim): return [lat("bowl", [(.045, 0), (.05, .008), (.082, .04), (.092, .065)], c), lat("in", [(.038, .014), (.072, .04), (.084, .07)], c, mode="sub"), ring("rim", .058, .066, .094, .083, rim)]
def plate(c, rim): return [lat("plate", [(.07, 0), (.085, .004), (.12, .016)], c), cyl("well", [0, .018, 0], .082, .012, c, mode="sub"), ring("edge", .013, .017, .118, .108, rim)]

# ---- food ----
def ketchup_bottle():
    r = "#d8261c"
    b = [lat("bottle", [(.038, 0), (.045, .012), (.045, .13), (.034, .162), (.022, .178), (.021, .19)], r)]
    tom = [ball("tom", [0, .072, .044], [.046, .04, .012], "#ff6a45"), *[ball(f"sep{i}", [.009*math.cos(a), .091+.003*math.sin(a), .048], [.018, .007, .007], LEAF) for i, a in enumerate((0, math.pi))], ball("stem", [0, .096, .048], [.006, .012, .006], LEAF)]
    label = [ring("label", .038, .112, .0465, .042, "#fff3d8")]
    cap = [cyl("cap", [0, .202, 0], .027, .03, WHITE, round=.15), grp("grip", [box("g", [0, 0, .027], [.004, .032, .006], "#cfd6dc", mode="sub")], at=[0, .202, 0], mode="sub", repeat=rad(14, 0))]
    return food("ketchup_bottle", ["ketchup", "tomato sauce", "catsup"], "Red ketchup bottle with a white cap and a tomato on its label.",
                ("Plastic", "plastic", b, .3), ("Paper_label", "paper", label, .7), ("Fruit_tomato", "fruit", tom, .3), ("Plastic_cap", "plastic", cap, .35), parts={"cap": part(["Plastic_cap"], "loose")})

def mustard_bottle():
    y = "#ffc91a"
    b = [lat("bottle", [(.037, 0), (.046, .012), (.046, .06), (.039, .085), (.046, .115), (.042, .14), (.022, .162), (.021, .17)], y)]
    cap = [cyl("ring", [0, .176, 0], .027, .018, "#e0a400", round=.15), lat("nozzle", [(.021, .184), (.006, .232)], "#e0a400"), cyl("tip", [0, .234, 0], .007, .01, "#e0a400", round=.3)]
    return food("mustard_bottle", ["mustard", "squeeze bottle"], "Yellow squeeze bottle of mustard with a pointed nozzle.",
                ("Plastic", "plastic", b, .3), ("Plastic_cap", "plastic", cap, .35), parts={"cap": part(["Plastic_cap"], "loose")})

def pudding():
    body = [lat("flan", [(.062, .012), (.058, .03), (.043, .072), (.036, .078)], "#f6c858"), grp("flutes", [ball("g", [.063, .04, 0], [.02, .09, .016], "#eab23e", mode="sub")], mode="sub", repeat=rad(10, 0))]
    top = [lat("caramel", [(.0455, .066), (.038, .08), (.02, .084)], "#9a4a10"), *[ball(f"drip{i}", pol(.043, a, .064), [.016, h, .016], "#9a4a10") for i, (a, h) in enumerate(((20, .03), (95, .02), (170, .034), (250, .022), (315, .028)))]]
    cherry = [ball("cherry", [0, .096, 0], .028, "#d11f33"), rod("stem", [0, .106, 0], [.014, .13, 0], .0025, "#5a7a25")]
    return food("pudding", ["custard", "flan", "creme caramel", "dessert"], "Wobbly golden custard pudding with caramel on top and a cherry, on a plate.",
                ("Ceramic", "ceramic", plate("#bfe3f5", "#4f9fd6"), .2), ("Food", "food", body, .25), ("Sugar", "sugar", top, .12), ("Fruit", "fruit", cherry, .15))

def brownie():
    c, top = "#6b3518", "#8a4a24"
    def sq(n, y, x, yaw):
        return grp(n, [span("cake", -.04, .04, 0, .033, -.04, .04, c, round=.12), span("crust", -.041, .041, .029, .037, -.041, .041, top, round=.3),
                       *[box(f"crack{i}", [px, .037, pz], [.038, .006, .004], "#3f1d0b", mode="sub", rotate=[0, a, 0]) for i, (px, pz, a) in enumerate(((-.012, -.01, 30), (.014, .012, -40), (.004, -.018, 80)))]], at=[x, y, 0], rotate=[0, yaw, 0])
    s = [sq("a", 0, -.022, 8), sq("b", 0, .062, -14), sq("top", .035, .015, 40)]
    nuts = [ell(f"n{i}", p, (.015, .009, .011), "#d9a566", (0, i*55, 0)) for i, p in enumerate(((.0, .072, .006), (.028, .072, -.012), (.02, .072, .024), (-.042, .037, .018), (.075, .037, -.014), (.008, .072, -.02)))]
    return food("brownie", ["brownies", "chocolate cake", "chocolate brownie"], "Stack of three chunky chocolate brownies with cracked tops and nut pieces.",
                ("Chocolate", "chocolate", s, .55), ("Food_nuts", "food", nuts, .6))

def sundae():
    g = [lat("glass", [(.042, 0), (.044, .006), (.011, .016), (.011, .045), (.03, .058), (.066, .11), (.07, .122)], "#cdeefa"), lat("in", [(.022, .062), (.058, .11), (.064, .13)], "#cdeefa", mode="sub")]
    ice = [ball("core", [0, .10, 0], [.085, .06, .085], "#fff0c2"), ball("a", [-.026, .128, .006], .062, "#ff9fc0"), ball("b", [.028, .128, -.004], .062, "#fff0c2"), ball("c", [0, .162, .0], .062, "#9a5a32")]
    sauce = [ball("cap", [0, .176, 0], [.052, .038, .052], "#4a2008"), *[ball(f"d{i}", pol(.028, a, y), [.012, .024, .012], "#4a2008") for i, (a, y) in enumerate(((40, .168), (150, .163), (275, .166)))]]
    cherry = [ball("cherry", [0, .204, 0], .028, "#d11f33"), rod("stem", [0, .213, 0], [-.014, .238, 0], .0028, "#5a7a25")]
    wafer = [box("wafer", [.044, .172, -.012], [.022, .085, .008], "#e8b05a", rotate=[0, 0, -28], round=.15), *[box(f"l{i}", [.044+(i-1)*.011, .172+(i-1)*.02, -.012], [.026, .004, .01], "#c28430", mode="sub", rotate=[0, 0, -28]) for i in range(3)]]
    return food("sundae", ["ice cream sundae", "ice cream cup", "dessert"], "Glass cup with three scoops of ice cream, chocolate sauce, a wafer and a cherry.",
                ("Glass", "clear_glass", g, .08), ("Food_ice_cream", "food", ice, .6), ("Chocolate", "chocolate", sauce, .2), ("Fruit", "fruit", cherry, .15), ("Bread_wafer", "bread", wafer, .6))

def blueberries():
    c, d = "#3f5bb5", "#1f2c66"
    pos = [(-.018, .011, .012), (.004, .011, .018), (.022, .011, .002), (-.012, .011, -.01), (.008, .011, -.016), (.003, .011, .0), (-.028, .011, -.004), (-.006, .027, .006), (.012, .027, -.002), (-.008, .027, -.01), (.002, .040, -.001)]
    b = [ball(f"b{i}", list(p), .023, c if i % 3 else "#5273cf") for i, p in enumerate(pos)]
    crowns = [ball(f"c{i}", [x, y+.0115, z], .0075, d, mode="sub") for i, (x, y, z) in enumerate(pos)]
    lv = [leaf((-.03, .022, -.018), .05, .028, yaw=-130, pitch=-15), leaf((.018, .024, -.022), .045, .025, yaw=140, pitch=-20), rod("stalk", [-.012, .014, -.012], [-.028, .022, -.018], .002, "#6b4226")]
    return food("blueberries", ["blueberry", "berries", "bilberry"], "Little heap of blueberries with their crowns and two leaves.", ("Fruit", "fruit", b+crowns, .4), ("Leaf", "leaf", lv, .7))

def raspberry():
    c = "#e3245c"
    b = [ball("core", [0, .014, 0], [.02, .022, .02], "#b8164a")]
    for i, (y, R, n, d) in enumerate(((.005, .006, 5, .0095), (.0115, .0108, 8, .0095), (.0185, .0108, 8, .0095), (.0248, .0076, 6, .009), (.0285, .0015, 1, .009))):
        b += [ball(f"d{i}_{j}", pol(R, j*360/n+i*23, y), d, c if (i+j) % 3 else "#f0457a") for j in range(n)]
    lv = [*[ell(f"sep{i}", pol(.008, i*72, .030), (.016, .0032, .007), LEAF, (0, i*72, -18)) for i in range(5)], rod("stalk", [0, .028, 0], [.004, .043, 0], .0016, LEAF)]
    about, tg, ls = food("raspberry", ["raspberries", "berry"], "One big raspberry made of round bumps, with a green cap and stalk; modelled four times life size.", ("Fruit", "fruit", b, .35), ("Leaf", "leaf", lv, .7), scale=4)
    return about, tg, [{**l, "shapes": [grp("big", l["shapes"], size=4)]} for l in ls]

def radish():
    r, w = "#e0264f", "#fbf4ee"
    b = [ball("bulb", [0, .036, 0], [.05, .046, .05], r), lat("tail", [(.001, 0), (.006, .009), (.014, .018)], w), ball("tip", [0, .019, 0], [.032, .018, .032], w)]
    green = [rod(f"st{i}", [0, .056, 0], [x, .083, z], .0028, "#8fc46a") for i, (x, z) in enumerate(((-.018, .004), (.016, .006), (.002, -.014)))]
    green += [leaf((-.027, .097, .006), .05, .03, yaw=-80, pitch=-55), leaf((.025, .097, .009), .05, .03, yaw=75, pitch=-55), leaf((.002, .1, -.022), .05, .03, yaw=180, pitch=-55)]
    return food("radish", ["radishes", "red radish"], "Round red radish with a white root tip and a tuft of leaves.", ("Vegetable", "vegetable", b, .35), ("Leaf", "leaf", green, .7))

def cauliflower():
    w = "#fbf3d8"
    head = [ball("core", [0, .085, 0], [.15, .10, .15], "#f0e4bf"), ball("top", [0, .132, 0], .06, w)]
    for n, (R, y, k, d) in enumerate(((.038, .122, 6, .055), (.063, .098, 9, .052))):
        head += [ball(f"f{n}_{i}", pol(R, i*360/k+n*20, y), d, w if i % 2 else "#f7eccb") for i in range(k)]
    stalk = [cyl("stalk", [0, .025, 0], .035, .05, "#cfe0a0", round=.2)]
    lv = [grp(f"lv{i}", [ell("blade", (0, 0, 0), (.085, .018, .10), LEAF if i % 2 else "#63ad45"), box("rib", [0, .008, 0], [.008, .006, .085], "#cfe0a0")], at=pol(.075, i*60, .055), rotate=[0, i*60+90, 0], children_=None) for i in range(0)]
    for i in range(6):
        a = i*60+10
        lv.append(grp(f"leaf{i}", [ell("blade", (0, 0, .045), (.085, .016, .115), LEAF if i % 2 else "#63ad45"), box("rib", [0, .008, .045], [.008, .006, .09], "#cfe0a0")], at=pol(.028, a, .03), rotate=[-48, a+90, 0]))
    return food("cauliflower", ["cauli flower"], "Cauliflower: a creamy white head of florets cupped in green leaves.", ("Vegetable", "vegetable", head+stalk, .7), ("Leaf", "leaf", lv, .7))

def celery():
    c, c2 = "#a8d465", "#8cc04c"
    st, lv = [], []
    for i, (x, z, tx, tz, h) in enumerate(((-.018, .008, -.055, .012, .25), (.018, .008, .052, .014, .26), (0, .016, .004, .032, .23), (-.008, -.012, -.028, -.03, .29), (.012, -.012, .024, -.028, .28))):
        st += [rod(f"s{i}", [x, .012, z], [tx, h, tz], .014, c if i % 2 else c2, round=.3), rod(f"groove{i}", [x, .03, z+.015], [tx, h, tz+.015], .006, "#cdeb95", mode="sub")]
        lv += [ball(f"l{i}{j}", [tx+dx, h+dy, tz+dz], [d, d*.75, d*.55], "#4e9e3a" if j % 2 else "#69b548") for j, (dx, dy, dz, d) in enumerate(((0, .012, 0, .045), (-.018, .0, .006, .032), (.018, .004, -.004, .032), (.004, .034, .002, .028)))]
    st.append(lat("foot", [(.02, 0), (.034, .02), (.028, .055)], "#e3efc0"))
    return food("celery", ["celery sticks", "celery stalk"], "Bunch of pale green celery stalks with leafy tops.", ("Vegetable", "vegetable", st, .5), ("Leaf", "leaf", lv, .7))

def eggplant():
    p, g = "#5b2a80", "#4e9e3a"
    b = [spl("body", [(-.07, .05, 0, .048), (-.03, .052, 0, .05), (.02, .055, 0, .038), (.065, .066, 0, .027), (.092, .08, 0, .022)], p, .0)]
    b = [ell("belly", (-.045, .05, 0), (.12, .10, .10), p, (0, 0, 8)), rod("neck", [-.03, .052, 0], [.07, .072, 0], .033, p, round=.9, blend=.04), ball("shine", [-.06, .08, .036], [.04, .018, .018], "#8d55b5")]
    cap = [ball("cap", [.072, .073, 0], [.035, .068, .068], g), *[ell(f"sep{i}", (.05, .073+.03*math.cos(i*math.tau/5), .03*math.sin(i*math.tau/5)), (.052, .016, .016), g, (0, -20*math.sin(i*math.tau/5), 22*math.cos(i*math.tau/5))) for i in range(5)],
           rod("stalk", [.075, .075, 0], [.118, .098, 0], .010, "#3d7d2c")]
    return food("eggplant", ["aubergine", "brinjal"], "Glossy purple eggplant with a green cap and stalk, lying down.", ("Vegetable", "vegetable", b, .25), ("Leaf_cap", "leaf", cap, .6))

def omelet():
    y = "#ffcb2e"
    half = grp("fold", [ball("d", [0, .014, 0], [.18, .09, .16], y), box("front", [0, .018, .2], [.4, .4, .4], y, mode="sub"), box("low", [0, -.186, 0], [.4, .4, .4], y, mode="sub")], at=[0, 0, .035])
    top = lambda x, z: .014+.045*math.sqrt(1-(x/.09)**2-((z-.035)/.08)**2)
    egg = [half, *[ball(f"toast{i}", [x, top(x, z)-.004, z], [w, .012, w*.6], "#e8981a") for i, (x, z, w) in enumerate(((-.03, -.01, .048), (.038, .006, .034)))]]
    fill = [ball(f"v{i}", [x, yy, .038], d, c) for i, (x, yy, d, c) in enumerate(((-.05, .024, .019, RED), (-.035, .036, .014, GRN), (.012, .03, .02, GRN), (.026, .046, .014, RED), (.055, .026, .017, RED)))]
    herbs = [ball(f"h{i}", [x, top(x, z), z], [.011, .006, .007], "#3f8f2e") for i, (x, z) in enumerate(((-.008, .002), (.016, -.018), (-.05, .016), (.052, .02), (.0, -.022)))]
    return food("omelet", ["omelette", "eggs"], "Folded yellow omelet with red and green pieces peeping out, on a plate.",
                ("Ceramic", "ceramic", plate("#f4f6f8", "#4f9fd6"), .2), ("Food", "food", egg+fill+herbs, .5))

def soup():
    random.seed(3); bits = [cyl("base", [0, .026, 0], .055, .03, "#e3892b", round=.4)]
    for i in range(16):
        a, R = i*137.5, .062*math.sqrt((i+.5)/16); at = pol(R, a, .046+random.uniform(-.003, .005))
        k = i % 3
        bits.append(cyl(f"carrot{i}", at, .012, .011, ORG, round=.2, rotate=[20, i*30, 0]) if k == 0 else (ball(f"pea{i}", at, .017, "#63b83f") if k == 1 else box(f"potato{i}", at, [.019, .017, .019], "#f7dc8a", round=.25, rotate=[10, i*40, 8])))
    spoon = [rod("handle", [.05, .045, 0], [.135, .11, 0], .006, CHROME, round=.6), ell("scoop", (.042, .042, 0), (.038, .014, .028), CHROME, (0, 0, 36))]
    return food("soup", ["bowl of soup", "vegetable soup", "broth"], "Blue bowl of soup vegetables with a spoon; the broth comes from the socket.",
                ("Ceramic", "ceramic", bowl("#2f7fd6", "#ffffff"), .15), ("Food", "food", bits, .6), ("Steel", "steel", spoon, .3, .5), sockets={"soup": {"for": "stew", "at": [0, .052, 0], "size": .158}})

def macaroni():
    random.seed(5); p = [ball("heap", [0, .04, 0], [.14, .045, .14], "#f0a81c")]
    for i in range(24):
        a, R = i*137.5, .068*math.sqrt((i+.5)/24); y = .072-R*R*3.2+(i % 2)*.004
        p.append(grp(f"elbow{i}", [ring("bend", -.007, .007, .017, .006, "#ffd041" if i % 3 else "#ffbf26"), box("cut", [0, 0, -.02], [.05, .05, .04], "#ffd041", mode="sub")], at=pol(R, a, y), rotate=[random.uniform(-25, 25), random.uniform(0, 360), random.uniform(-25, 25)]))
    return food("macaroni", ["macaroni and cheese", "mac and cheese", "pasta"], "Red bowl heaped with golden elbow macaroni.",
                ("Ceramic", "ceramic", bowl("#d8392f", "#ffffff"), .15), ("Food", "food", p, .5))

def bagel():
    c = "#c87c2a"
    pts = [(.048*math.cos(i*math.tau/14), .026, .048*math.sin(i*math.tau/14), .027) for i in range(15)]
    b = [spl("ring", pts, c, 0), cyl("hole", [0, .03, 0], .018, .1, "#e8ad5c", mode="sub"), box("flat", [0, -.05, 0], [.3, .104, .3], "#e8ad5c", mode="sub")]
    seeds = [ell(f"s{i}", pol(.035+.009*(i % 3), i*51, .0515-(.0025 if i % 3 != 1 else 0)), (.0085, .0045, .0045), "#fff2cf", (0, i*67, 0)) for i in range(21)]
    return food("bagel", ["bagels", "bread roll"], "Golden bagel ring sprinkled with sesame seeds.", ("Bread", "bread", b, .45), ("Food_seeds", "food", seeds, .6))

def popsicle():
    def bar(n, y0, y1, c): return grp(n, [slab("s", [0, .112, 0], .076, .13, .03, .034, c), box("clip", [0, (y0+y1)/2, 0], [.2, y1-y0, .1], c, mode="intersect")])
    ice = [bar("low", .046, .09, ORG), bar("mid", .09, .133, "#ffd23c"), bar("top", .133, .2, RED), box("groove", [.016, .11, .017], [.008, .085, .008], "#ffffff", mode="sub", mirror="x", round=.5)]
    stick = [span("stick", -.012, .012, .006, .07, -.005, .005, "#e5c08a", round=.3), cyl("end", [0, .011, 0], .012, .01, "#e5c08a", axis="z")]
    return food("popsicle", ["ice lolly", "ice pop", "lolly"], "Three-colour ice lolly on a wooden stick.", ("Ice", "ice", ice, .15), ("Wood", "lumber", stick, .7))

def gumball_machine():
    r = RED
    base = [lat("foot", [(.14, 0), (.15, .02), (.10, .07), (.07, .09)], r), cyl("stem", [0, .15, 0], .055, .14, r), cyl("body", [0, .26, 0], .12, .13, r, round=.12), cyl("seat", [0, .33, 0], .10, .03, CHROME, round=.2)]
    mech = [cyl("plate", [0, .265, .12], .055, .02, CHROME, axis="z", round=.2), box("knob", [0, .265, .14], [.075, .022, .025], CHROME, round=.3), span("chute", -.032, .032, .20, .235, .09, .132, CHROME, round=.2), span("hole", -.022, .022, .207, .228, .11, .15, DK, mode="sub")]
    globe = [ball("globe", [0, .47, 0], .30, "#d8f2ff"), ball("in", [0, .47, 0], .28, "#d8f2ff", mode="sub")]
    top = [cyl("lid", [0, .618, 0], .065, .035, r, round=.2), ball("knob_top", [0, .648, 0], .042, CHROME)]
    cols = (RED, YEL, BLUE, GRN, PINK, ORG, PUR, "#ffffff")
    gum = [cyl("tray", [0, .355, 0], .075, .03, "#f7b0c8")]
    d, i = .058, 0
    for y, rings in ((.375, ((0, 1), (.052, 6))), (.419, ((.027, 3), (.078, 9))), (.463, ((0, 1), (.052, 6), (.095, 11)))):
        for R, n in rings:
            for j in range(n):
                gum.append(ball(f"g{i}", pol(R, j*360/n+y*700, y), d, cols[(i*3+j) % 8])); i += 1
    return food("gumball_machine", ["gumball", "gumballs", "candy machine"], "Red gumball machine with a glass globe full of coloured gumballs.",
                ("Metal", "steel", base, .3, .4), ("Steel", "steel", mech, .3, .7), ("Glass", "clear_glass", globe, .05), ("Sugar", "sugar", gum, .25), ("Metal_lid", "steel", top, .3, .4), parts={"lid": part(["Metal_lid"], "loose")}, hollow=("Metal",))

# ---- vehicles ----
def V(is_, aka, about, layers, parts=None, hollow=(), painted=()):
    """layers: {name: shapes}; the material is the name's first word(s)."""
    mats = ("Aluminium", "Clear_glass", "Leather", "Plastic", "Rubber", "Steel", "Canvas", "Cloth", "Lumber")
    a, t, out = thing(is_, aka, about, [(n, next(m for m in mats if n.startswith(m)).lower(), s) for n, s in layers.items() if s], parts=parts, hollow=hollow, setting=("street",))
    for n in painted: t["layers"][n]["finish"] = ["painted"]
    return a, t, out
def xcyl(n, at, r, w, c, **k): return cyl(n, at, r, w, c, axis="x", **k)
def zcyl(n, at, r, w, c, **k): return cyl(n, at, r, w, c, axis="z", **k)
def lamps(hw, y, zf, zr, r=.11):
    return [zcyl("head", [hw, y, zf], r, .08, "#fffbe0", mirror="x", round=.3), span("tail", hw-.08, hw+.08, y-.08, y+.08, zr-.04, zr+.04, "#d9221f", mirror="x", round=.3)]

def jeep():
    c, dk, seat = "#4f8a3c", "#2f343a", "#8a5a34"
    body = [span("tub", -.78, .78, .48, 1.10, -1.75, .55, c, round=.1), span("hood", -.56, .56, .48, 1.12, .5, 1.75, c, round=.14),
            span("cockpit", -.66, .66, .72, 1.6, -1.6, .34, "#3f6f30", mode="sub"), span("step", .74, 1.0, .70, 1.6, -.55, .25, c, mode="sub", mirror="x"),
            grp("arches", [xcyl("a", [.8, .42, 1.2], .52, .7, dk), xcyl("b", [.8, .42, -1.15], .52, .7, dk)], mode="sub", mirror="x"),
            grp("fenders", [span("top", .5, .96, .96, 1.05, .72, 1.68, dk, round=.2), span("f", .5, .96, .66, 1.0, 1.66, 1.74, dk, round=.2), span("link", .5, .6, .7, 1.0, 1.1, 1.3, dk),
                            span("rtop", .72, .96, .96, 1.05, -1.66, -.64, dk, round=.2)], mirror="x"),
            span("grille", -.44, .44, .66, 1.02, 1.73, 1.77, dk), grp("slots", [box("s", [0, 0, 1.78], [.74, .045, .03], CHROME)], at=[0, .84, 0], repeat=lin(1, 3, 1, 0, .11, 0)),
            span("frame", -.45, .45, .35, .55, -1.6, 1.6, dk), rod("axle_f", [-.8, .42, 1.2], [.8, .42, 1.2], .06, dk), rod("axle_r", [-.8, .42, -1.15], [.8, .42, -1.15], .06, dk),
            span("bump_f", -.86, .86, .46, .62, 1.72, 1.9, dk, round=.2), span("bump_r", -.82, .82, .48, .64, -1.9, -1.72, dk, round=.2), zcyl("spare_hub", [0, .96, -1.8], .1, .16, dk)]
    bars = [rod("wf", [.68, 1.08, .5], [.68, 1.78, .38], .045, dk, mirror="x"), rod("wt", [-.68, 1.76, .383], [.68, 1.76, .383], .045, dk), rod("wb", [-.68, 1.16, .49], [.68, 1.16, .49], .04, dk),
            rod("roll", [.68, 1.0, -.55], [.68, 1.78, -.62], .055, dk, mirror="x"), rod("roll_t", [-.68, 1.76, -.62], [.68, 1.76, -.62], .055, dk), rod("brace", [.68, 1.76, -.62], [.68, 1.05, -1.6], .045, dk, mirror="x"),
            rod("column", [-.32, .95, .42], [-.32, 1.22, .1], .03, dk), grp("steer", [ring("o", -.025, .025, .19, .14, dk), box("sp", [0, 0, 0], [.32, .035, .05], dk)], at=[-.32, 1.22, .1], rotate=[-48, 0, 0])]
    seats = [grp(f"seat{i}", [span("base", -.22, .22, .72, .92, -.22, .2, seat, round=.3), span("back", -.22, .22, .85, 1.45, -.32, -.16, seat, round=.3)], at=[x, 0, z]) for i, (x, z) in enumerate(((-.34, -.25), (.34, -.25), (-.34, -1.1), (.34, -1.1)))]
    layers = {"Steel": body, "Steel_bars": bars, "Leather_seats": seats, "Clear_glass": [box("screen", [0, 1.47, .436], [1.34, .58, .025], "#9fd0e8", rotate=[-10, 0, 0])],
              "Plastic_lamps": lamps(.38, .86, 1.77, -1.75)+[],
              "Rubber_spare": [zcyl("tyre", [0, .96, -1.91], .4, .2, TYRE, round=.35), zcyl("hole", [0, .96, -2.01], .2, .1, DK, mode="sub")]}
    layers["Plastic_lamps"] = [zcyl("head", [.3, .93, 1.76], .09, .06, "#fffbe0", mirror="x", round=.3), span("tail", .6, .72, .82, 1.0, -1.79, -1.73, "#d9221f", mirror="x")]
    parts = {}; wheels(layers, parts, [(.84, 1.2), (-.84, 1.2), (.84, -1.15), (-.84, -1.15)], .42, .28)
    return V("jeep", ["off road car", "4x4", "offroader"], "Green open-topped jeep with a roll bar, flat mudguards and a spare wheel on the back.", layers, parts, painted=("Steel",))

def limousine():
    c = "#2c3242"; L2, hw = 3.3, .9
    low = span("tub", -hw, hw, .25, .95, -L2, L2, c, round=.3)
    cab = grp("cabin", [span("house", -.83, .83, .83, 1.52, -2.45, 1.75, c, round=.2), box("screen", [0, 1.62, 1.95], [2.2, 1.3, .7], c, mode="sub", rotate=[-42, 0, 0]), box("back", [0, 1.65, -2.66], [2.2, 1.3, .7], c, mode="sub", rotate=[38, 0, 0])])
    hood = box("hood_cut", [0, 1.28, 2.9], [2.2, .6, 2.0], c, mode="sub", rotate=[6, 0, 0])
    wins = [grp("side", [span("w", .5, 1.2, 1.02, 1.40, z, z+.55, c, round=.15) for z in (-1.92, -1.29, -.66, -.03, .6)], mirror="x"),
            span("front", -.66, .66, 1.02, 1.42, 1.3, 2.3, c), span("rear", -.62, .62, 1.04, 1.40, -2.9, -2.1, c)]
    mass = [grp("lower", [low, hood]), cab]
    layers, parts = road(mass, wins, (2.3, -2.3), .37, .24, .78, hw, c, rim=CHROME, trim=CHROME, trim_layer="Aluminium_trim")
    st = layers["Steel"]
    st += [span(f"door{i}", hw-.08, hw+.1, .36, .94, z-.006, z+.006, "#10131c", mode="sub", mirror="x") for i, z in enumerate((-1.35, -.72, 1.2))]
    layers["Aluminium_trim"] += [span("bump_f", -.92, .92, .32, .48, L2-.12, L2+.07, CHROME, round=.5), span("bump_r", -.92, .92, .32, .48, -L2-.07, -L2+.12, CHROME, round=.5),
                                 span("stripe", hw-.02, hw+.012, .72, .76, -1.75, 1.75, CHROME, mirror="x"), span("grille", -.32, .32, .52, .72, L2-.08, L2+.012, CHROME, round=.2),
                                 *[span(f"handle{i}", hw-.02, hw+.025, .80, .84, z, z+.16, CHROME, mirror="x") for i, z in enumerate((-1.3, -.66, 1.0))]]
    layers["Plastic_lights"] = lamps(.62, .66, L2, -L2)
    return V("limousine", ["limo", "long car"], "Long dark limousine with a row of side windows and chrome trim.", layers, parts, hollow=("Steel",), painted=("Steel",))

def trailer():
    w, c = "#f6f2e6", "#2fa9a0"
    body = [span("shell", -1.0, 1.0, .55, 2.35, -1.8, 1.8, w, round=.45), span("door_gap", .9, 1.2, .65, 1.95, -.1, .65, "#8a8f94", mode="sub"),
            *[span(f"wg{i}", -1.2, 1.2, 1.35, 1.95, z0, z1, "#8a8f94", mode="sub") for i, (z0, z1) in enumerate(((-1.35, -.45),))],
            span("wg_side", -1.2, -.85, 1.35, 1.95, .5, 1.35, "#8a8f94", mode="sub"), span("wg_r", .85, 1.2, 1.35, 1.95, .85, 1.45, "#8a8f94", mode="sub"), span("wg_f", -.6, .6, 1.35, 1.95, 1.65, 2.0, "#8a8f94", mode="sub"),
            grp("arch", [xcyl("a", [1.0, .38, -.45], .46, .5, DK)], mode="sub", mirror="x")]
    stripe = [grp("s", [span("o", -1.008, 1.008, 1.0, 1.2, -1.808, 1.808, c, round=.45), span("dg", .9, 1.2, .9, 1.3, -.1, .65, c, mode="sub"), xcyl("arch", [0, .38, -.45], .46, 2.4, c, mode="sub")])]
    frames = [*[span(f"f{i}", sx0, sx1, 1.31, 1.99, z0, z1, c, round=.15) for i, (sx0, sx1, z0, z1) in enumerate(((.93, 1.015, -1.39, -.41), (-1.015, -.93, -1.39, -.41), (-1.015, -.93, .46, 1.39), (.93, 1.015, .81, 1.49)))]]
    glass = [span(f"g{i}", x0, x1, 1.37, 1.93, z0, z1, "#4f8fc0") for i, (x0, x1, z0, z1) in enumerate(((.94, 1.022, -1.33, -.47), (-1.022, -.94, -1.33, -.47), (-1.022, -.94, .52, 1.33), (.94, 1.022, .87, 1.43)))]
    glass += [span("gf", -.55, .55, 1.4, 1.9, 1.66, 1.81, "#4f8fc0", round=.2)]
    door = [span("door", .93, 1.012, .67, 1.93, -.085, .635, c, round=.1), xcyl("port", [1.0, 1.6, .27], .17, .05, "#4f8fc0"), span("knob", .99, 1.05, 1.15, 1.22, .48, .56, CHROME, round=.5)]
    frame = [span("chassis", -.7, .7, .45, .6, -1.5, 1.5, DK), rod("axle", [-1.0, .38, -.45], [1.0, .38, -.45], .05, DK), rod("bar_l", [-.55, .52, 1.4], [0, .52, 2.45], .055, DK), rod("bar_r", [.55, .52, 1.4], [0, .52, 2.45], .055, DK),
             ball("hitch", [0, .54, 2.48], .17, CHROME), rod("jack", [0, .1, 2.15], [0, .52, 2.15], .045, DK), cyl("pad", [0, .04, 2.15], .12, .08, DK), rod("leg", [.55, .04, -1.5], [.55, .52, -1.5], .045, DK, mirror="x"), cyl("vent", [0, 2.37, -.4], .28, .12, c, round=.3), span("step", .9, 1.2, .42, .5, .0, .55, DK)]
    layers = {"Aluminium": body+stripe+frames, "Aluminium_door": door, "Clear_glass": glass, "Steel_frame": frame}
    parts = {"door": part(["Aluminium_door"], "hinge", [1.0, 1.3, -.085], [0, 1, 0])}; wheels(layers, parts, [(1.0, -.45), (-1.0, -.45)], .38, .26)
    return V("trailer", ["caravan", "camper", "camping trailer"], "White caravan with a teal stripe, windows, a door and a tow bar on two wheels.", layers, parts, hollow=("Aluminium",), painted=("Aluminium", "Aluminium_door"))

def blimp():
    w, c, y = "#dfe6ee", "#2f7fd6", "#ffc928"
    hull = [ball("hull", [0, 6.2, 0], [7.6, 7.6, 20], w), grp("band", [ball("o", [0, 6.2, 0], [7.68, 7.68, 20.08], c), box("k", [0, 6.0, 0], [10, 1.3, 30], c, mode="intersect")]),
            ball("nose", [0, 6.2, 9.6], [1.6, 1.6, 1.2], c)]
    def fin(n, rot): return grp(n, [box("f", [0, 3.4, -8.0], [.35, 3.0, 3.0], y, round=.1), box("cut", [0, 5.2, -6.2], [1, 3, 2.4], y, mode="sub", rotate=[45, 0, 0])], at=[0, 6.2, 0], rotate=[0, 0, rot])
    hull += [fin(f"fin{i}", a) for i, a in enumerate((0, 90, -90, 180))]
    gon = [span("cabin", -1.1, 1.1, 1.0, 2.6, -1.6, 2.4, "#e8453c", round=.5), *[span(f"strut{i}", -.6, .6, 2.3, 2.9, z, z+.3, DK) for i, z in enumerate((-.9, 1.4))],
           grp("engine", [rod("arm", [.9, 1.7, -.8], [2.0, 1.7, -.8], .14, DK), zcyl("pod", [2.0, 1.7, -.8], .4, 1.1, GREY, round=.4), box("blade", [2.0, 1.7, -1.42], [.22, 1.7, .08], DK), ball("spin", [2.0, 1.7, -1.42], .3, y)], mirror="x"),
           rod("leg", [0, .4, 0], [0, 1.1, 0], .12, DK), xcyl("wheel", [0, .4, 0], .4, .3, DK, round=.4)]
    glass = [grp("w", [span("p", 1.02, 1.14, 1.65, 2.3, -.35, .35, "#bfe6fa", round=.2)], at=[0, 0, .45], repeat=lin(1, 1, 4, 0, 0, .9), mirror="x"), span("front", -.8, .8, 1.6, 2.3, 2.34, 2.44, "#bfe6fa", round=.2)]
    return V("blimp", ["airship", "zeppelin", "dirigible"], "Fat silver airship with a blue band, yellow tail fins and a red cabin with engines underneath.",
             {"Cloth": hull, "Steel": gon, "Clear_glass": glass}, hollow=("Cloth",), painted=("Steel",))

def forklift():
    y, dk = "#ffb514", "#33383f"
    body = [span("body", -.55, .55, .25, 1.05, -1.0, .55, y, round=.18), ball("weight", [0, .68, -.95], [1.1, .85, .6], y),
            grp("arches", [xcyl("a", [.58, .34, .3], .42, .4, dk), xcyl("b", [.58, .28, -.72], .34, .4, dk)], mode="sub", mirror="x"),
            rod("axle_f", [-.55, .34, .3], [.55, .34, .3], .06, dk), rod("axle_r", [-.55, .28, -.72], [.55, .28, -.72], .05, dk)]
    cage = [rod("pf", [.48, 1.0, .45], [.48, 2.15, .3], .045, dk, mirror="x"), rod("pr", [.48, 1.0, -.7], [.48, 2.15, -.6], .045, dk, mirror="x"), span("roof", -.55, .55, 2.12, 2.2, -.68, .4, dk, round=.3),
            span("seat", -.22, .22, 1.0, 1.15, -.55, -.15, "#4a525c", round=.4), span("back", -.22, .22, 1.1, 1.6, -.62, -.48, "#4a525c", round=.4),
            rod("column", [0, 1.0, .35], [0, 1.38, .12], .035, dk), grp("steer", [ring("o", -.025, .025, .18, .13, dk), box("sp", [0, 0, 0], [.3, .035, .045], dk)], at=[0, 1.38, .12], rotate=[-35, 0, 0]), cyl("beacon", [0, 2.26, -.3], .09, .14, ORG, round=.3)]
    mast = [span("rail", .3, .42, .1, 2.45, .62, .74, dk, mirror="x"), *[span(f"cross{i}", -.42, .42, h, h+.1, .62, .72, dk) for i, h in enumerate((.3, 1.4, 2.33))], span("mount", .2, .42, .4, .6, .5, .66, dk, mirror="x"), rod("ram", [0, .3, .68], [0, 2.38, .68], .045, CHROME)]
    forks = [span("carriage", -.5, .5, .2, .72, .72, .82, GREY), span("up", .18, .34, .02, .9, .8, .9, GREY, mirror="x"), span("tine", .18, .34, .02, .1, .85, 1.95, GREY, mirror="x")]
    layers = {"Steel": body, "Steel_cage": cage, "Steel_mast": mast, "Steel_forks": forks, "Plastic_lamps": [zcyl("head", [.42, 1.9, .39], .07, .08, "#fffbe0", mirror="x")]}
    parts = {"forks": part(["Steel_forks"], "slide", [0, .4, .8], [0, 1, 0])}
    wheels(layers, parts, [(.6, .3), (-.6, .3)], .34, .28, rim=y)
    for i, (x, z) in enumerate(((.55, -.72), (-.55, -.72)), 3):
        t, s = wheel(x, .28, z, .28, .24, y); layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = t, s
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, .28, z], [1, 0, 0])
    return V("forklift", ["fork lift", "lift truck"], "Yellow forklift with a tall mast, two forks and a driver's cage.", layers, parts, painted=("Steel",))

def garbage_truck():
    g, c, dk = "#3f9e54", "#f4f6f8", "#33383f"
    cab = [span("cab", -1.15, 1.15, .8, 2.85, 1.7, 3.5, c, round=.18), span("win_f", -.95, .95, 1.85, 2.6, 3.2, 3.7, c, mode="sub"), span("win_s", .9, 1.3, 1.85, 2.6, 2.25, 3.2, c, mode="sub", mirror="x"),
           grp("arch", [xcyl("a", [1.15, .55, 2.5], .68, .8, dk)], mode="sub", mirror="x"), span("bumper", -1.2, 1.2, .65, .98, 3.4, 3.66, dk, round=.25), span("grille", -.6, .6, 1.15, 1.5, 3.46, 3.53, dk)]
    box_ = [span("body", -1.25, 1.25, 1.05, 3.25, -2.6, 1.55, g, round=.12),
            *[span(f"rib{i}", -1.31, 1.31, 1.25, 3.05, z-.08, z+.08, "#2f7d40", round=.2) for i, z in enumerate((-1.8, -.9, 0, .9))],
            span("hopper", -1.2, 1.2, .8, 3.0, -3.5, -2.5, "#ffc928", round=.2), box("slope", [0, 3.15, -3.55], [3, 1.3, 1.4], "#ffc928", mode="sub", rotate=[42, 0, 0]),
            span("mouth", -.95, .95, 1.35, 2.2, -3.8, -3.0, dk, mode="sub")]
    frame = [span("chassis", -.6, .6, .55, 1.1, -3.2, 3.2, dk), *[rod(f"axle{i}", [-1.1, .55, z], [1.1, .55, z], .09, dk) for i, z in enumerate((2.5, -.85, -2.05))]]
    glass = [span("gf", -.99, .99, 1.81, 2.64, 3.36, 3.42, "#4f8fc0"), span("gs", 1.06, 1.12, 1.81, 2.64, 2.21, 3.24, "#4f8fc0", mirror="x")]
    lights = [zcyl("head", [.85, 1.25, 3.5], .14, .08, "#fffbe0", mirror="x", round=.3), span("beacon", -.3, .3, 2.82, 3.0, 2.3, 2.6, ORG, round=.4), span("tail", .95, 1.18, .9, 1.1, -3.54, -3.45, "#d9221f", mirror="x")]
    layers = {"Steel": cab, "Steel_body": box_, "Steel_frame": frame, "Clear_glass": glass, "Plastic_lights": lights}
    parts = {}; wheels(layers, parts, [(s*1.08, z) for z in (2.5, -.85, -2.05) for s in (1, -1)], .55, .38)
    return V("garbage_truck", ["bin lorry", "trash truck", "dustbin lorry", "rubbish truck"], "Garbage truck with a white cab, a ribbed green body and a yellow rear hopper on six wheels.", layers, parts, painted=("Steel", "Steel_body"))

def snowmobile():
    c, dk = "#e8453c", "#30353c"
    body = [span("nose", -.36, .36, .34, .78, .15, 1.15, c, round=.5), box("slope", [0, 1.02, 1.0], [1, .5, .9], c, mode="sub", rotate=[22, 0, 0]), span("tunnel", -.29, .29, .36, .62, -1.15, .35, c, round=.2),
            span("belly", -.3, .3, .26, .42, .1, .9, dk, round=.3), span("stripe", -.37, .37, .50, .56, .2, 1.1, WHITE, round=.3)]
    seat = [span("seat", -.2, .2, .58, .82, -1.05, .02, dk, round=.5), span("tail", -.2, .2, .65, .92, -1.1, -.85, dk, round=.5)]
    bars = [rod("column", [0, .7, .28], [0, 1.02, .12], .045, dk), rod("bar", [-.38, 1.02, .12], [.38, 1.02, .12], .03, CHROME), rod("grip", [.27, 1.02, .12], [.43, 1.02, .12], .045, dk, mirror="x")]
    shield = [box("shield", [0, .95, .42], [.5, .4, .03], "#9fd8f5", rotate=[-35, 0, 0], round=.3)]
    skis = [grp("ski", [span("blade", .34, .52, 0, .06, .35, 1.45, BLUE, round=.3), rod("tip", [.43, .03, 1.42], [.43, .2, 1.64], .045, BLUE), rod("strut", [.43, .05, .82], [.3, .45, .72], .045, dk)], mirror="x")]
    track = [grp("belt", [xcyl("a", [0, .22, .02], .22, .46, TYRE), xcyl("b", [0, .22, -.95], .22, .46, TYRE), span("m", -.23, .23, 0, .44, -.95, .02, TYRE),
                          span("hole", -.3, .3, .13, .31, -.9, -.03, "#17181b", mode="sub"),
                          grp("tread", [box("t", [0, 0, 0], [.6, .05, .05], "#17181b")], at=[0, .0, -.47], mode="sub", repeat=lin(1, 1, 8, 0, 0, .14))])]
    wh = [xcyl(f"w{i}", [0, .22, z], .11, .36, GREY) for i, z in enumerate((-.9, -.48, -.06))]+[span("susp", -.08, .08, .2, .4, -.9, -.06, dk)]
    layers = {"Plastic": body, "Leather_seat": seat, "Steel": bars+skis+wh, "Clear_glass": shield, "Rubber_track": track, "Plastic_lamp": [zcyl("head", [0, .64, 1.1], .1, .1, "#fffbe0", round=.4)]}
    return V("snowmobile", ["snow mobile", "snow scooter", "skidoo"], "Red snowmobile with two blue skis, a rubber track, windscreen and handlebar.", layers)

def go_kart():
    c, dk = "#2f7fd6", "#30353c"
    body = [span("floor", -.42, .42, .10, .17, -.75, .7, dk), span("nose", -.3, .3, .12, .34, .55, 1.0, c, round=.5), box("slope", [0, .5, .92], [1, .3, .6], c, mode="sub", rotate=[25, 0, 0]),
            span("pod", .34, .56, .12, .32, -.3, .3, c, round=.4, mirror="x"), span("bumper", -.55, .55, .10, .2, .94, 1.04, YEL, round=.4), span("rear", -.6, .6, .12, .24, -.98, -.88, YEL, round=.4),
            zcyl("plate", [0, .25, .995], .08, .03, WHITE)]
    frame = [rod("axle_f", [-.55, .16, .62], [.55, .16, .62], .035, CHROME), rod("axle_r", [-.55, .19, -.62], [.55, .19, -.62], .04, CHROME), rod("rail", [.3, .16, -.92], [.3, .16, .7], .035, CHROME, mirror="x"),
             rod("column", [0, .15, .38], [0, .55, .14], .025, dk), grp("steer", [ring("o", -.022, .022, .16, .115, dk), box("sp", [0, 0, 0], [.27, .03, .04], dk)], at=[0, .55, .14], rotate=[-52, 0, 0]),
             span("engine", -.22, .22, .16, .46, -.86, -.64, GREY, round=.2), rod("pipe", [.15, .42, -.75], [.3, .5, -1.02], .045, CHROME)]
    seat = [span("base", -.22, .22, .16, .24, -.45, -.05, RED, round=.4), box("back", [0, .42, -.5], [.46, .48, .1], RED, rotate=[-14, 0, 0], round=.45)]
    layers = {"Plastic": body, "Steel": frame, "Leather_seat": seat}; parts = {}
    for i, (x, z, R, W) in enumerate(((.55, .62, .16, .17), (-.55, .62, .16, .17), (.57, -.62, .19, .24), (-.57, -.62, .19, .24)), 1):
        t, s = wheel(x, R, z, R, W, YEL); layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = t, s
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, R, z], [1, 0, 0])
    return V("go_kart", ["gokart", "kart", "go cart"], "Low blue go-kart with a red seat, steering wheel, small engine and four fat wheels.", layers, parts)

def unicycle():
    y, R = .30, .30
    tyre = [xcyl("t", [0, y, 0], R, .07, TYRE, round=.45), xcyl("b", [0, y, 0], R-.05, .2, TYRE, mode="sub")]
    rim = [xcyl("r", [0, y, 0], R-.045, .045, CHROME), xcyl("ri", [0, y, 0], R-.075, .2, CHROME, mode="sub"), grp("spokes", [box("s", [0, 0, 0], [.012, 2*(R-.06), .014], CHROME)], at=[0, y, 0], repeat=None, rotate=[0, 0, 0])]
    rim = rim[:2]+[box(f"spoke{i}", [0, y, 0], [.014, 2*(R-.06), .014], CHROME, rotate=[i*30, 0, 0]) for i in range(6)]+[xcyl("hub", [0, y, 0], .045, .1, DK)]
    frame = [rod("axle", [-.11, y, 0], [.11, y, 0], .018, DK), rod("fork", [.075, y, 0], [.06, .68, 0], .019, RED, mirror="x"), rod("crown", [-.07, .675, 0], [.07, .675, 0], .024, RED), rod("post", [0, .675, 0], [0, .86, 0], .022, RED)]
    frame += [rod("crank_r", [.11, y, 0], [.11, y-.13, .02], .016, DK), rod("crank_l", [-.11, y, 0], [-.11, y+.13, -.02], .016, DK),
              span("pedal_r", .11, .2, y-.15, y-.11, -.025, .065, DK, round=.2), span("pedal_l", -.2, -.11, y+.11, y+.15, -.065, .025, DK, round=.2)]
    seat = [span("pad", -.06, .06, .85, .915, -.15, .16, DK, round=.6), ball("front", [0, .89, .14], [.09, .06, .09], DK), ball("back", [0, .895, -.13], [.14, .065, .1], DK)]
    layers = {"Rubber_wheel": tyre, "Steel_wheel": rim, "Steel": frame, "Leather_seat": seat}
    return V("unicycle", ["one wheel bike", "circus bike"], "Unicycle: one spoked wheel with pedals, a red fork and a black saddle.", layers, {"wheel": part(["Rubber_wheel", "Steel_wheel"], "spin", [0, y, 0], [1, 0, 0])})

# ---- buildings ----
def B(is_, aka, about, layers, parts=None, hollow=()):
    a, t, out = thing(is_, aka, about, layers, parts=parts, hollow=hollow, setting=("town",))
    return a, t, out

def garage():
    wall, roofc, dk = "#e8c98f", "#b5483a", "#3a3d44"
    walls = [span("block", -2.0, 2.0, .1, 2.8, -2.6, 2.2, wall), span("inside", -1.6, 1.6, .1, 2.45, -2.3, 2.6, "#8d8577", mode="sub"),
             grp("win", [box("o", [2.0, 1.7, 0], [.5, .8, 1.0], "#6d665c", mode="sub")])]
    floor = [span("slab", -2.2, 2.2, 0, .12, -2.8, 3.4, "#b9bcc0")]
    trim = [span("jamb", 1.56, 1.76, .1, 2.6, 2.16, 2.28, WHITE, mirror="x"), span("head", -1.76, 1.76, 2.42, 2.62, 2.16, 2.28, WHITE), span("winf", 1.95, 2.06, 1.22, 2.18, -.58, .58, WHITE), span("winh", 1.9, 2.2, 1.32, 2.08, -.48, .48, WHITE, mode="sub")]
    glass = [span("pane", 1.93, 2.0, 1.28, 2.12, -.52, .52, "#4f8fc0")]
    roof = [grp("gable", [box("g", [0, 3.3, -.2], [4.0, 1.1, 4.8], wall), *[grp(f"c{s}", [box("k", [0, 2, 0], [8, 4, 6], wall)], at=[s*1.0, 3.3, -.2], rotate=[0, 0, -s*28.8], mode="sub") for s in (-1, 1)]])]
    tiles = [box(f"slope{s}", [s*1.12, 3.33, -.2], [2.62, .18, 5.3], roofc, rotate=[0, 0, -s*28.8]) for s in (-1, 1)] + [rod("ridge", [0, 3.99, -2.85], [0, 3.99, 2.45], .12, "#8f3428")]
    door = [span("door", -1.6, 1.6, 1.75, 2.45, 2.17, 2.3, "#f4f6f8", round=.1), grp("slats", [box("s", [0, 0, 2.3], [3.3, .035, .05], "#aab4bc", mode="sub")], at=[0, 2.1, 0], mode="sub", repeat=lin(1, 3, 1, 0, .19, 0)), span("grip", -.2, .2, 1.78, 1.86, 2.28, 2.36, dk)]
    return B("garage", ["car garage", "carport"], "Small garage with a tiled roof, its roll-up door open, side window and drive.",
             [("Concrete", "concrete", floor), ("Brick", "brick", walls+roof), ("Lumber_trim", "lumber", trim), ("Clear_glass", "clear_glass", glass), ("Roof_tile", "roof_tile", tiles), ("Steel_door", "steel", door)],
             parts={"door": part(["Steel_door"], "slide", [0, 2.1, 2.23], [0, 1, 0])}, hollow=("Brick",))

def restaurant():
    wall, trim, dk = "#f3dcae", "#7a4526", "#3a3d44"
    walls = [span("block", -4.0, 4.0, .15, 4.4, -3.5, .8, wall), span("parapet", -4.15, 4.15, 4.3, 4.65, -3.65, .95, "#c8593f"), span("roofin", -3.8, 3.8, 4.45, 5, -3.3, .6, "#8d6b5a", mode="sub"),
             span("door_hole", -.65, .65, .15, 2.6, .5, 1.2, "#8a5a3a", mode="sub"), *[span(f"wh{i}", x, x+2.3, .9, 2.55, .55, 1.2, "#8a5a3a", mode="sub") for i, x in enumerate((-3.4, 1.1))]]
    floor = [span("deck", -4.4, 4.4, 0, .18, -3.8, 3.6, "#c9a06a"), grp("boards", [box("b", [0, .18, 2.2], [8.9, .05, .035], "#9a7446", mode="sub")], mode="sub", repeat=lin(1, 1, 7, 0, 0, .4))]
    wood = [span("door", -.6, .6, .18, 2.55, .56, .68, trim), *[span(f"fr{i}", x-.08, x+2.38, y, y+.1, .72, .88, trim) for i, (x, y) in enumerate(((-3.4, .84), (1.1, .84)))], span("knob", .3, .45, 1.25, 1.4, .66, .76, "#ffc928", round=.5)]
    glass = [span("door_win", -.4, .4, 1.3, 2.3, .66, .72, "#4f8fc0"), *[span(f"g{i}", x, x+2.3, .92, 2.55, .58, .66, "#4f8fc0") for i, x in enumerate((-3.4, 1.1))]]
    mull = [span(f"m{i}", x-.05, x+.05, .92, 2.55, .64, .72, trim) for i, x in enumerate((-2.25, 2.25))]
    awn = []
    for i in range(12):
        x = -3.85+i*.7; c = "#2f9e58" if i % 2 else "#f8f6ee"
        awn += [box(f"a{i}", [x, 2.95, 1.4], [.705, .1, 1.4], c, rotate=[22, 0, 0]), xcyl(f"s{i}", [x, 2.68, 2.04], .15, .705, c)]
    sign = [slab("board", [0, 3.75, .86], 2.3, 1.1, .16, .25, "#31508f")]
    y, z = 3.75, .97
    cutlery = [span("fk_h", -.52, -.40, y-.4, y+.02, z-.05, z+.03, CHROME, round=.3), span("fk_b", -.62, -.30, y+.0, y+.14, z-.05, z+.03, CHROME, round=.2),
               *[span(f"tine{i}", x, x+.07, y+.1, y+.42, z-.05, z+.03, CHROME, round=.3) for i, x in enumerate((-.62, -.495, -.37))],
               span("kn_h", .40, .53, y-.4, y+.02, z-.05, z+.03, CHROME, round=.3), span("kn_b", .39, .60, y-.02, y+.42, z-.05, z+.03, CHROME, round=.6), span("kn_back", .2, .42, y+.0, y+.5, z-.1, z+.1, CHROME, mode="sub"),
               ring("plate_", -.02, .02, .25, .17, "#fffbe8")]
    cutlery[-1] = grp("dish", [ring("p", -.025, .025, .24, .17, "#ffd23c")], at=[0, y, z-.02], rotate=[90, 0, 0])
    def bigger(x, k, c, top=True):
        x = {**x, "at": [round(c[i]+(x["at"][i]-c[i])*k if top else x["at"][i]*k, 4) for i in range(3)]}
        if "children" in x: x["children"] = [bigger(y_, k, c, False) for y_ in x["children"]]
        else: x["size"] = [v*k for v in x["size"]]
        return x
    sign, cutlery = ([bigger(x, 1.45, (0, 3.45, .8)) for x in part_] for part_ in (sign, cutlery))
    def table(n, x): return grp(n, [cyl("top", [0, .95, 0], .55, .09, "#f8f6ee", round=.2), rod("leg", [0, .18, 0], [0, .95, 0], .07, dk), cyl("foot", [0, .21, 0], .3, .08, dk)], at=[x, 0, 2.5])
    def chair(n, x, s): return grp(n, [span("seat", -.25, .25, .62, .72, -.25, .25, RED), span("back", -.25, .25, .7, 1.35, -.05, .05, RED, round=.2), *[rod(f"l{i}", [a, .18, b], [a, .65, b], .045, dk) for i, (a, b) in enumerate(((.19, .19), (.19, -.19), (-.19, .19), (-.19, -.19)))]], at=[x, 0, 2.5], rotate=[0, 0, 0]) if False else grp(n, [
        span("seat", -.25, .25, .62, .72, -.25, .25, RED), span("back", s*.17, s*.27, .7, 1.4, -.25, .25, RED, round=.2), *[rod(f"l{i}", [a, .18, b], [a, .65, b], .045, dk) for i, (a, b) in enumerate(((.19, .19), (.19, -.19), (-.19, .19), (-.19, -.19)))]], at=[x, 0, 2.5])
    furn = [table("t1", -2.5), table("t2", 2.5), *[chair(f"ch{i}", x, s) for i, (x, s) in enumerate(((-3.3, -1), (-1.7, 1), (1.7, -1), (3.3, 1)))]]
    return B("restaurant", ["cafe", "diner", "bistro"], "Little restaurant with a striped awning, a fork and knife sign and two tables on a wooden terrace.",
             [("Plaster", "plaster", walls), ("Lumber_deck", "lumber", floor), ("Wood", "wood", wood+mull), ("Clear_glass", "clear_glass", glass), ("Canvas", "canvas", awn), ("Lumber_sign", "lumber", sign), ("Steel_sign", "steel", cutlery), ("Plastic", "plastic", furn)], hollow=("Plaster",))

def cinema():
    wall, red, gold = "#4a5a9a", "#d8392f", "#ffc928"
    walls = [span("block", -4.0, 4.0, 0, 5.6, -4.0, 1.0, wall), span("top", -2.4, 2.4, 5.4, 7.2, -.2, 1.05, wall, round=.1), xcyl("cap", [0, 0, 0], .01, .01, wall),
             span("doors_hole", -1.7, 1.7, 0, 2.55, .65, 1.4, "#2a3358", mode="sub"), *[span(f"ph{i}", x-.55, x+.55, .8, 2.5, .9, 1.4, "#2a3358", mode="sub") for i, x in enumerate((-2.9, 2.9))]]
    walls.pop(2)
    cornice = [span("cornice", -4.15, 4.15, 5.45, 5.75, -4.15, 1.15, "#f3e9d0"), span("cap", -2.55, 2.55, 7.15, 7.42, -.35, 1.2, "#f3e9d0"), grp("pilaster", [box("p", [3.82, 2.75, 1.02], [.4, 5.5, .2], "#f3e9d0")], mirror="x")]
    canopy = [span("marquee", -3.0, 3.0, 2.7, 3.5, .8, 2.4, red, round=.15), span("face", -2.75, 2.75, 2.85, 3.35, 2.36, 2.45, "#fff6dc"),
              grp("bulbs", [ball("b", [0, 0, 0], .15, gold)], at=[0, 3.43, 2.42], repeat=lin(15, 1, 1, .39, 0, 0)), grp("bulbs2", [ball("b", [0, 0, 0], .15, gold)], at=[0, 2.77, 2.42], repeat=lin(15, 1, 1, .39, 0, 0))]
    doors = [span("leaf", .05, 1.6, .05, 2.5, .68, .8, red, mirror="x"), span("handle", .2, .32, .9, 1.6, .78, .9, gold, mirror="x", round=.3), span("step", -2.0, 2.0, 0, .14, .9, 1.7, "#b9bcc0")]
    glass = [span("dw", .35, 1.35, 1.2, 2.2, .78, .84, "#8fd0f0", mirror="x")]
    posters = [span(f"po{i}", x-.55, x+.55, .8, 2.5, .9, .98, c, round=.02) for i, (x, c) in enumerate(((-2.9, "#ffb02e"), (2.9, "#2fb5ac")))]
    posters += [star_("pstar", [-2.9, 1.75, .99], .38, .17, .08, "#fff6dc"), cyl("pmoon", [2.9, 1.8, .99], .34, .08, "#fff6dc", axis="z")]
    y = 5.6
    reel = [zcyl("disc", [0, y, 1.3], 1.15, .3, CHROME, round=.1), *[zcyl(f"h{i}", [.66*math.cos(i*math.tau/6+math.pi/2), y+.66*math.sin(i*math.tau/6+math.pi/2), 1.3], .29, 1, DK, mode="sub") for i in range(6)], zcyl("hub", [0, y, 1.42], .2, .16, gold), rod("mount", [0, y, 1.0], [0, y, 1.3], .15, DK),
            span("film", .6, 2.6, y-1.15, y-.82, 1.2, 1.3, DK), grp("perf", [box("h", [0, 0, 1.3], [.11, .09, .4], "#fff6dc", mode="sub")], at=[1.75, y-.91, 0], mode="sub", repeat=lin(6, 1, 1, .27, 0, 0))]
    reel[-2]["at"] = [1.6, y-.985, 1.25]
    return B("cinema", ["movie theater", "movie theatre", "movies"], "Cinema with a red lit canopy, double doors, two posters and a big film reel sign.",
             [("Plaster", "plaster", walls), ("Concrete", "concrete", cornice), ("Steel_canopy", "steel", canopy), ("Wood_doors", "wood", doors), ("Clear_glass", "clear_glass", glass), ("Paper", "paper", posters), ("Steel_sign", "steel", reel)], hollow=("Plaster",))

def stadium():
    c, grass, line = "#e8e4da", "#4cab45", "#f8fbf4"
    def oval(n, y0, y1, rx, rz, col, **k): return S("cylinder", n, [0, (y0+y1)/2, 0], [2*rx, y1-y0, 2*rz], col, **k)
    stands = [oval("out", 0, 7, 20, 16, c), oval("s1", 5.0, 9, 18.6, 14.6, "#e8453c", mode="sub"), oval("s2", 3.6, 9, 16.6, 12.6, "#2f7fd6", mode="sub"), oval("s3", 2.2, 9, 14.6, 10.6, "#ffc928", mode="sub"), oval("s4", .6, 9, 12.6, 8.8, "#8d949c", mode="sub"),
              *[box(f"gate{i}", [x, 1.4, z], [w, 2.8, d], "#4a4f58", mode="sub") for i, (x, z, w, d) in enumerate(((0, 16, 3.5, 3), (0, -16, 3.5, 3), (20, 0, 3, 3.5), (-20, 0, 3, 3.5)))],
              grp("arches", [box("a", [20, 3.0, 0], [1.4, 2.6, 1.4], "#6c727c", mode="sub")], mode="sub", repeat=None)]
    stands.pop()
    for i in range(20):
        a = math.tau*(i+.5)/20
        stands.append(box(f"slot{i}", [20*math.cos(a), 3.4, 16*math.sin(a)], [1.4, 2.6, 1.4], "#6c727c", mode="sub", rotate=[0, -math.degrees(a), 0]))
    pitch = [span("grass", -9.5, 9.5, .3, .85, -6.5, 6.5, grass), *[span(f"mow{i}", x-1.0, x+1.0, .8, .9, -6.5, 6.5, "#62bd55") for i, x in enumerate((-6, -2, 2, 6))]]
    marks = [span("half", -.14, .14, .86, .97, -6.0, 6.0, line), ring("centre", .86, .97, 2.0, 1.7, line), grp("bz", [span("long", -9.0, 9.0, .86, .96, 6.0, 6.25, line)], mirror="z"), grp("bx", [span("short", 8.75, 9.0, .86, .96, -6.25, 6.25, line)], mirror="x"),
             grp("goal", [rod("post", [9.0, .8, 1.5], [9.0, 2.6, 1.5], .16, line), rod("post2", [9.0, .8, -1.5], [9.0, 2.6, -1.5], .16, line), rod("bar", [9.0, 2.6, -1.5], [9.0, 2.6, 1.5], .16, line)], mirror="x")]
    ground = [oval("base", 0, .35, 13, 9.2, "#c8704a")]
    lights = [grp("tower", [rod("mast", [14, 0, 11.0], [14, 13, 11.0], .4, GREY), box("head", [14, 13.6, 11.0], [2.8, 1.8, .9], DK, rotate=[0, 52, 0]), grp("lamps", [ball("l", [0, 0, -.45], .7, "#fff6c0")], at=[15.2, 13.6, 12.0], rotate=[0, 52, 0], repeat=None)], mirror="xz")]
    lights[0]["children"][2] = grp("lamps", [grp("row", [ball("l", [0, 0, 0], .75, "#fff6c0")], repeat=lin(3, 2, 1, .85, .75, 0))], at=[13.66, 13.6, 10.57], rotate=[0, 52, 0])
    return B("stadium", ["arena", "football ground", "sports ground"], "Small oval stadium with coloured tiers, a striped green pitch with goals and four floodlights.",
             [("Concrete", "concrete", stands+ground), ("Grass", "grass", pitch), ("Plastic", "plastic", marks), ("Steel", "steel", lights)])

def circus_tent():
    red, w = "#e0342c", "#fbf5e6"
    odd = [(i*30, i*30+30) for i in range(0, 12, 2)]
    wall = [lathe("wall", [0, 1.6, 0], [[4.2, -1.6], [4.1, 1.6]], w), sectors("reds", [lathe("w", [0, 1.6, 0], [[4.25, -1.6], [4.15, 1.6]], red)], odd, 5, 4, red, 1.6)]
    prof = lambda g: [[4.75+g, 3.0], [3.2+g, 3.85], [1.6+g, 4.8], [.55+g, 6.1], [.1+g, 6.5]]
    roof = [lat("roof", [tuple(p) for p in prof(0)], w), sectors("reds", [lat("r", [tuple(p) for p in prof(.05)], red)], odd, 6, 5, red, 4.8),
            *[ball(f"sc{i}", pol(4.55, i*30+15, 3.05), [1.0, .7, 1.0], red if i % 2 == 0 else w) for i in range(12)]]
    door = [span("hole", -1.2, 1.2, 0, 2.7, 2.5, 5, "#4a1c2a", mode="sub")]
    wall.append(grp("entry", [span("hole", -1.1, 1.1, -.1, 2.6, 3.3, 5, "#4a1c2a"), box("peak", [0, 2.6, 4.2], [1.55, 1.55, 1.7], "#4a1c2a", rotate=[0, 0, 45])], mode="sub"))
    flaps = [rod(f"flap{s}", [s*.15, 3.0, 4.2], [s*1.45, .1, 4.32], .22, YEL) for s in (-1, 1)]
    pole = [rod("pole", [0, 6.3, 0], [0, 8.0, 0], .1, "#8a5a2c"), ball("knob", [0, 8.05, 0], .34, YEL), span("flag", .05, 1.3, 7.2, 7.8, -.05, .05, BLUE)]
    ropes = [rod(f"rope{i}", pol(4.6, a, 3.1), pol(5.9, a, .15), .08, "#c9a86a") for i, a in enumerate((30, 150, 210, 330, 90))][:4]+[cyl(f"peg{i}", pol(5.9, a, .2), .18, .4, "#8a5a2c") for i, a in enumerate((30, 150, 210, 330))]
    ground = [cyl("ring", [0, .08, 0], 4.6, .16, "#d8b06a")]
    return B("circus_tent", ["circus", "big top", "tent"], "Red and white striped circus tent with a pointed roof, open entrance, flag and guy ropes.",
             [("Canvas", "canvas", wall), ("Canvas_roof", "canvas", roof), ("Cloth_flaps", "cloth", flaps), ("Lumber", "lumber", pole+ground), ("Rope", "rope", ropes)], hollow=("Canvas",))

FOOD = dict(ketchup_bottle=.217, mustard_bottle=.239, pudding=.24, brownie=.16, sundae=.245, blueberries=.085, raspberry=.172, radish=.13, cauliflower=.24, celery=.33, eggplant=.23, omelet=.24, soup=.22, macaroni=.19, bagel=.15, popsicle=.177, gumball_machine=.67)
VEH = dict(jeep=3.9, limousine=6.75, trailer=4.4, blimp=20, forklift=3.0, garbage_truck=7.2, snowmobile=2.7, go_kart=2.05, unicycle=.92)
BLD = dict(garage=6.2, restaurant=8.8, cinema=8.3, stadium=40, circus_tent=11.8)
TYPES = {n: globals()[n] for n in (*FOOD, *VEH, *BLD)}
if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if a in TYPES] or list(TYPES):
        pack, cat, cul, batch, dim = (("food/props/food", "props/food", "food", "8 Food", FOOD[n]) if n in FOOD else ("vehicles/props/vehicles", "props/vehicles", "vehicles", "1 Vehicles", VEH[n]) if n in VEH
                                      else ("everyday/architecture/buildings", "architecture/buildings", "everyday", "14 Buildings and odds", BLD[n]))
        mktype(pack, cat, cul, batch, n, TYPES[n](), dim)
        write(TYPES, [n], pack=pack)
