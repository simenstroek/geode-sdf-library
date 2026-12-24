"""Food: breakfast, vegetables, treats and meals. python tools/designs/ev_26.py [id ...] [cNN]. Also writes each type.json."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from ev_09 import food, rod, leaf
from ev_05 import scaled
from ev_11 import part
from ev_20 import pol, fl, lat, mktype

def ell(n, at, d, c, rot=(0, 0, 0), **k): return ball(n, list(at), list(d), c, rotate=list(rot), **k)

def bacon():
    red, fat = "#a8321f", "#f4cfa4"; s = []
    n, L_ = 9, .22; step = L_/n
    for k, x in enumerate((-.038, 0, .038)):
        y = lambda z: .013+.0085*math.sin(z/L_*5*math.pi+k*.25)
        for i in range(n):
            a, b = -L_/2+i*step, -L_/2+(i+1)*step; ya, yb = y(a), y(b)
            ang = -math.degrees(math.atan2(yb-ya, step)); ln = math.hypot(step, yb-ya)+.004; at = [x, (ya+yb)/2, (a+b)/2]
            s.append(box(f"m{k}_{i}", at, [.040, .0075, ln], red if i % 3 else "#8e2616", rotate=[ang, 0, 0], round=.3))
            for j, (dx, w) in enumerate(((-.009, .008), (.011, .005))):
                s.append(box(f"f{k}_{j}_{i}", [x+dx+.002*math.sin(i*2+j), at[1]+.0006, at[2]], [w, .0083, ln], fat, rotate=[ang, 0, 0]))
    return food("bacon", ["rashers", "bacon strips"], "Three wavy rashers of fried bacon with pale fat stripes, side by side.", ("Meat", "pork", s, .45))

def fried_egg():
    w, y = "#fdfbf3", "#ffb312"
    blobs = [(0, 0, .058), (.040, .012, .036), (-.040, .018, .034), (-.022, -.036, .036), (.026, -.032, .032), (.006, .044, .034)]
    s = [cyl(f"w{i}", [x, .006, z], r, .012, w, round=.8, blend=.012) for i, (x, z, r) in enumerate(blobs)]
    s += [cyl("brown", [0, .002, 0], .062, .004, "#d9a45a", round=.2), fl(w)]
    yolk = [ball("yolk", [.004, .012, .002], [.056, .038, .056], y), ball("cut", [.004, -.016, .002], [.07, .04, .07], y, mode="sub")]
    shine = [ball("shine", [-.008, .0285, .012], [.012, .006, .009], "#fff0b0")]
    return food("fried_egg", ["egg", "sunny side up", "eggs"], "Fried egg seen sunny side up: wobbly white with browned edge and a domed orange yolk.",
                ("Food_white", "food", s, .35), ("Food_yolk", "food", yolk+shine, .15))

def waffle():
    c, dk = "#e8a33e", "#c27a1e"
    s = [box("slab", [0, .012, 0], [.15, .024, .15], c, round=.15),
         box("pocket", [0, .024, 0], [.027, .018, .027], dk, mode="sub", repeat=lin(4, 1, 4, .035, 0, .035)),
         box("under", [0, 0, 0], [.027, .01, .027], dk, mode="sub", repeat=lin(4, 1, 4, .035, 0, .035))]
    syrup = [cyl("pool", [0, .019, 0], .040, .010, "#8a3d08", round=.3)]+[ball(f"run{i}", pol(.040, a, .019), [.034, .01, .028], "#8a3d08") for i, a in enumerate((30, 160, 265))]
    butter = [box("pat", [0, .031, 0], [.034, .018, .030], "#ffe766", rotate=[0, 22, 0], round=.25)]
    return food("waffle", ["waffles", "belgian waffle"], "Square golden waffle with deep pockets, a pool of syrup and a pat of butter.",
                ("Bread", "bread", s, .7), ("Sugar_syrup", "sugar", syrup, .12), ("Butter", "butter", butter, .35))

def pretzel():
    c = "#b4621f"; t = .135
    path = [(-.46, .68, .16), (-.22, .36, .17), (.02, .02, .20), (.26, -.30, .15), (.56, -.62, .14), (.90, -.44, .14), (.98, .02, .14), (.78, .50, .14), (.34, .80, .14), (0, .84, .14),
            (-.34, .80, .14), (-.78, .50, .14), (-.98, .02, .14), (-.90, -.44, .14), (-.56, -.62, .14), (-.26, -.30, .17), (-.02, .02, .36), (.22, .36, .20), (.46, .68, .16)]
    s = [spl("knot", [(x, y, z, t) for x, z, y in path], c, 0)]
    random.seed(4); salt = []
    for i, k in enumerate((1, 4, 5, 6, 7, 9, 11, 12, 13, 14, 18, 3, 16)):
        x, z, y = path[k]
        salt.append(box(f"salt{i}", [x+random.uniform(-.04, .04), y+t-.005, z+random.uniform(-.04, .04)], [.075, .055, .075], "#fdfaf2", rotate=[0, random.uniform(0, 90), 0], round=.15))
    return scaled(food("pretzel", ["soft pretzel", "brezel", "bretzel"], "Twisted golden-brown soft pretzel with salt crystals, lying flat.", ("Bread", "bread", s, .4), ("Food_salt", "food", salt, .3)), .068)

def marshmallow():
    w, p = "#fff8ee", "#ff9fc4"
    def m(n, at, c, rot=(0, 0, 0)): return grp(n, [cyl("m", [0, 0, 0], .019, .036, c, round=.45)], at=list(at), rotate=list(rot))
    s = [m("a", (-.019, .018, 0), w), m("b", (.019, .018, .002), p), m("c", (0, .050, 0), w, (0, 35, 10))]
    return food("marshmallow", ["marshmallows", "sweet"], "Three soft marshmallows, two white and one pink, in a little stack.", ("Sugar", "sugar", s, .9))

def milkshake():
    pink, deep, cream = "#ff8fb4", "#e8638f", "#fff6e6"
    g = [lat("glass", [(.040, 0), (.043, .008), (.012, .022), (.012, .030), (.034, .045), (.050, .170), (.054, .176)], pink),
         lat("in", [(.028, .048), (.045, .168), (.048, .185)], deep, mode="sub")]
    top = [ball("base", [0, .172, 0], [.102, .040, .102], cream), cyl("plug", [0, .162, 0], .044, .026, cream)]
    for i, (y, R, t) in enumerate(((.190, .030, .017), (.208, .019, .014), (.222, .008, .011))):
        top.append(spl(f"coil{i}", [(R*math.cos(2*math.pi*j/10+i*2), y+.008*j/10, R*math.sin(2*math.pi*j/10+i*2), t) for j in range(11)], cream))
    top += [cyl("core", [0, .202, 0], .016, .05, cream, round=.6)]
    cherry = [ball("cherry", [0, .242, 0], .030, "#d11f33"), rod("stem", [0, .252, 0], [.014, .280, 0], .003, "#5a7a25")]
    straw = [rod("straw", [.012, .10, .006], [.068, .262, .012], .007, "#3fb2e8", round=.2)]
    return food("milkshake", ["shake", "smoothie", "strawberry milkshake"], "Tall pink milkshake glass with a whipped cream swirl, a cherry and a blue straw.",
                ("Glass", "clear_glass", g, .08), ("Food_cream", "food", top, .5), ("Fruit_cherry", "fruit", cherry, .15), ("Paper_straw", "paper", straw, .5),
                sockets={"drink": {"for": "milk", "at": [0, .15, 0], "size": .088}})

def chocolate_bar():
    c, dk = "#6b3a1f", "#4a2410"
    bar = [box("slab", [0, .009, -.01], [.088, .018, .16], c, round=.08),
           box("long", [0, .018, -.01], [.004, .008, .17], dk, mode="sub"), box("cross", [0, .018, -.01], [.10, .008, .004], dk, mode="sub", repeat=lin(1, 1, 4, 0, 0, .037)),
           *[cyl(f"bite{i}", [x, .01, z], r, .06, "#8a5030", mode="sub") for i, (x, z, r) in enumerate(((.044, -.090, .024), (.014, -.096, .019), (.048, -.062, .015)))]]
    foil = [box("foil", [0, .010, .045], [.096, .024, .084], "#d5dbe2", round=.1),
            *[box(f"tear{i}", [x, .012, .002], [.020, .05, .020], "#d5dbe2", rotate=[0, 45, 0], mode="sub") for i, x in enumerate((-.042, -.014, .014, .042))]]
    paper = [box("sleeve", [0, .011, .062], [.101, .028, .062], "#1fa59a", round=.08), box("band", [0, .012, .062], [.104, .030, .012], "#ff8a5c", round=.08)]
    return food("chocolate_bar", ["chocolate", "candy bar", "choc"], "Chocolate bar of squares in torn silver foil and a teal wrapper, a bite taken from one corner.",
                ("Chocolate", "chocolate", bar, .35), ("Aluminium", "aluminium", foil, .3, .7), ("Paper", "paper", paper, .5))

def peanut():
    c, dk = "#d9a860", "#a87430"
    lobes = [ball("a", [-.0125, .012, 0], [.025, .023, .023], c), ball("b", [.0125, .012, 0], [.027, .024, .024], c), ball("waist", [0, .012, 0], [.020, .014, .014], c, blend=.004)]
    dents = [ball(f"d{k}_{i}", [x, .012+.0129*math.cos(i*math.pi/4+k*.4), .0129*math.sin(i*math.pi/4+k*.4)], .0038, dk, mode="sub") for k, x in enumerate((-.019, -.013, -.007, .007, .013, .019)) for i in range(8)]
    nut = [ell("nut", (.004, .0065, .0155), (.019, .0125, .0125), "#b5562e", (0, 20, 0))]
    return food("peanut", ["peanuts", "nut", "monkey nut"], "Peanut in its knobbly tan shell with one red-skinned nut beside it.", ("Food_shell", "food", lobes+dents, .85), ("Food_nut", "food", nut, .4))

def cucumber():
    c, lt, flesh, seed = "#2f7d32", "#5fae45", "#d9f2b4", "#f6f8d8"
    body = [spl("body", [(-.11, .026, -.008, .016), (-.075, .026, .004, .025), (0, .026, .010, .026), (.070, .026, .004, .025), (.100, .026, -.006, .019)], c, 0)]
    stripes = [spl(f"s{i}", [(-.085, y, z, .0105), (0, y, z+.008, .0105), (.075, y, z, .0105)], lt, 0) for i, (y, z) in enumerate(((.043, .006), (.031, .022), (.031, -.014)))]
    stub = [ball("end", [-.11, .026, -.008], .022, "#a8c85a")]
    def disc(n, r, t, col): return cyl(n, [0, 0, 0], r, t, col, axis="z")
    slice_ = [grp("slice", [disc("skin", .028, .010, c), disc("flesh", .0245, .0115, flesh), *[ball(f"seed{i}", [.009*math.cos(i*1.047), .009*math.sin(i*1.047), .0058], [.005, .007, .003], seed, rotate=[0, 0, i*60+90]) for i in range(6)]],
                  at=[.045, .026, .040], rotate=[-18, 12, 0])]
    return food("cucumber", ["cucumbers", "gherkin"], "Long dark green cucumber with pale stripes and a cut slice leaning on it.", ("Vegetable", "vegetable", body+stripes+stub+slice_, .4))

def broccoli():
    stem, g1, g2 = "#a8cf6a", "#2e7d32", "#3d9440"
    s = [lat("stalk", [(.030, 0), (.026, .012), (.022, .06), (.026, .08)], stem)]
    s += [rod(f"br{i}", [0, .04, 0], pol(.045, i*72, .098), .012, stem) for i in range(5)]
    heads = [(0, .128, 0, .075)]+[(*pol(.050, i*60, .105)[::2], 0, 0) for i in range(0)]
    random.seed(8); top = [ball("mid", [0, .118, 0], [.085, .065, .085], g1)]
    for i in range(6): top.append(ball(f"h{i}", pol(.050, i*60, .103), [.058, .052, .058], g2 if i % 2 else g1))
    pts = [(0, 0)]+[(.028, i*72) for i in range(5)]+[(.052, i*40+10) for i in range(9)]+[(.070, i*30) for i in range(12)]
    for i, (r, a) in enumerate(pts):
        y = .156-.055*(r/.07)**2
        top.append(ball(f"f{i}", pol(r, a, y), .026+random.uniform(-.002, .004), ("#35893a", "#2e7d32", "#43a047")[i % 3]))
    return food("broccoli", ["brocoli", "vegetable", "greens"], "Broccoli floret: thick pale stalk and a bumpy dome of dark green heads.", ("Vegetable", "vegetable", s+top, .85))

def chili_pepper():
    c, g = "#e0201a", "#3f8f2e"
    pts = [(-.55, .22, 0, .21), (-.25, .21, .05, .21), (.10, .17, .09, .17), (.42, .12, .06, .12), (.66, .09, -.06, .075), (.82, .10, -.22, .035)]
    s = [spl("pod", pts, c, 0), ball("shoulder", [-.54, .22, 0], [.40, .42, .42], c, blend=.06)]
    cap = [ell("cup", (-.70, .22, -.005), (.20, .36, .36), g), spl("stalk", [(-.72, .23, 0, .07), (-.90, .28, 0, .06), (-.98, .42, -.04, .05)], g, 0)]
    cap += [ell(f"sep{i}", (-.63, .22+.15*math.cos(a), .15*math.sin(a)), (.18, .09, .09), g) for i, a in enumerate((0, 1.26, 2.5, 3.8, 5.0))]
    return scaled(food("chili_pepper", ["chilli", "chili", "hot pepper"], "Curved glossy red chili with a green cap and bent stalk.", ("Vegetable", "vegetable", s, .2), ("Vegetable_stalk", "vegetable", cap, .6)), .068)

def bell_pepper():
    c, c2 = "#e5251c", "#f03a28"
    s = [ball("core", [0, .050, 0], [.072, .082, .072], c)]
    s += [ell(f"lobe{i}", pol(.020, i*90+45, .052), (.056, .096, .056), c if i % 2 else c2, blend=.004) for i in range(4)]
    s += [ball("top", [0, .108, 0], [.036, .022, .036], "#b51a14", mode="sub", blend=.006), ball("bot", [0, .002, 0], [.022, .012, .022], c, mode="sub", blend=.004)]
    st = [cyl("base", [0, .092, 0], .017, .010, "#3f8f2e", round=.3), rod("stalk", [0, .088, 0], [.004, .112, 0], .0075, "#4a9a32"), rod("tip", [.004, .110, 0], [.014, .122, 0], .0068, "#4a9a32")]
    return food("bell_pepper", ["pepper", "capsicum", "sweet pepper", "paprika"], "Big glossy red bell pepper with four lobes and a green stalk.", ("Vegetable", "vegetable", s, .2), ("Vegetable_stalk", "vegetable", st, .6))

def lettuce():
    s = [ball("heart", [0, .085, 0], [.13, .14, .13], "#c3e27a")]
    for j, (n, r, y, tilt, w, h, c, off) in enumerate(((7, .072, .052, 38, .125, .120, "#4f9d32", 0), (6, .058, .080, 20, .115, .125, "#6cb83c", 30), (5, .038, .108, 8, .090, .105, "#94cf52", 12))):
        for i in range(n):
            a = i*360/n+off
            kids = [ell("blade", (0, 0, 0), (.018, h, w), c), *[ball(f"ruffle{k}", [.002*(k % 2), h*.40, (k-1)*w*.28], [.020, .030, .038], c, blend=.008) for k in range(3)]]
            s.append(grp(f"l{j}_{i}", [grp("tilt", kids, rotate=[0, 0, -tilt])], at=pol(r, a, y), rotate=[0, a, 0]))
    s.append(fl("#4f9d32"))
    return food("lettuce", ["salad leaves", "cabbage", "greens"], "Round leafy head of lettuce, ruffled leaves dark outside and pale at the heart.", ("Vegetable", "vegetable", s, .8))

def avocado():
    skin, flesh, mid, pit = "#2f4a1c", "#c9da5c", "#f1ea8c", "#8a4f22"
    def body(g, c): return [ball("wide", [0, .040, .018], [.088-g, .072-g, .088-g], c), ball("narrow", [0, .040, -.032], [.052-g, .050-g, .062-g], c, blend=.028)]
    def top(y, c): return box("cut", [0, y+.1, 0], [.3, .2, .3], c, mode="sub")
    out = [grp("half", [*body(0, skin), grp("in", body(.009, skin), mode="sub"), top(.040, skin), fl(skin, .006)])]
    in_ = [grp("half", [*body(.009, flesh), top(.0385, flesh), box("under", [0, -.094, 0], [.3, .2, .3], flesh, mode="sub")])]
    ring_ = [cyl("glow", [0, .0375, .016], .030, .004, mid)]
    hole = [ball("hole", [0, .040, .016], .040, mid, mode="sub")]
    stone = [ball("pit", [0, .037, .016], .040, pit), ball("shine", [-.007, .054, .022], [.010, .005, .008], "#b9773c")]
    return food("avocado", ["half avocado", "guacamole"], "Half an avocado cut face up: dark skin, pale green flesh and a big brown stone.",
                ("Fruit_skin", "fruit", out, .75), ("Fruit_flesh", "fruit", in_+ring_+hole, .4), ("Wood_stone", "wood", stone, .3))

def croissant():
    c, lt = "#d98a2c", "#eda945"; s = []
    for i, (a, d, w) in enumerate(((-118, .022, .022), (-92, .032, .026), (-64, .045, .030), (-34, .057, .033), (0, .068, .040), (34, .057, .033), (64, .045, .030), (92, .032, .026), (118, .022, .022))):
        t = math.radians(a); at = (.055*math.sin(t), d*.40, -.055*math.cos(t)+.03)
        s.append(ell(f"seg{i}", at, (w, d*.82, d), lt if i % 2 == 0 else c, (0, -a+(14 if a < 0 else -14 if a > 0 else 0), 0)))
    s.append(spl("core", [(-.049, .009, .055, .008), (-.052, .012, .012, .015), (0, .022, -.022, .022), (.052, .012, .012, .015), (.049, .009, .055, .008)], c, 0))
    return food("croissant", ["pastry", "crescent roll"], "Golden crescent croissant with rolled layers.", ("Bread", "bread", s+[fl(c)], .45))

def birthday_cake():
    sp, ic, cr = "#f0bd62", "#ff86b8", "#fff6e6"
    plate = [lat("plate", [(.09, 0), (.10, .006), (.138, .014), (.14, .019)], "#dfe9f6")]
    cake = [cyl("sponge", [0, .058, 0], .105, .086, sp, round=.08)]
    band = [cyl("band", [0, .055, 0], .1075, .014, cr), *[ball(f"pearl{i}", pol(.105, i*18, .021), .017, cr) for i in range(20)]]
    icing = [cyl("cap", [0, .100, 0], .112, .020, ic, round=.5)]
    icing += [rod(f"drip{i}", pol(.106, i*30, .102), pol(.107, i*30, .102-(.040, .022, .030)[i % 3]), .0095, ic, round=.95) for i in range(12)]
    candles, sockets = [], {}
    for i, c in enumerate(("#3fb2e8", "#ffd21f", "#6cc64a", "#a860e0", "#ff5a3c")):
        p = pol(.058, i*72+90, 0)
        candles += [cyl(f"c{i}", [p[0], .135, p[2]], .0085, .058, c, round=.15), cyl(f"stripe{i}", [p[0], .135, p[2]], .0092, .009, "#ffffff"), cyl(f"wick{i}", [p[0], .170, p[2]], .003, .016, "#3a2a20")]
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": [round(p[0], 4), .174, round(p[2], 4)], "size": .012}
    berries = [ball(f"b{i}", pol(.088, i*45+22, .113), [.020, .018, .020], "#e0202c") for i in range(8)]
    return food("birthday_cake", ["cake with candles", "party cake", "birthday"], "Pink iced birthday cake with drips and five coloured candles on a plate.",
                ("Ceramic_plate", "ceramic", plate, .2), ("Bread", "bread", cake, .8), ("Sugar_cream", "sugar", band, .5), ("Sugar_icing", "sugar", icing, .3),
                ("Wax_candles", "wax", candles, .4), ("Fruit_berries", "fruit", berries, .2), sockets=sockets)

def jelly_beans():
    cols = ("#e8243c", "#ff8a12", "#ffd21f", "#4cb83a", "#2f8fe0", "#9a4fd0", "#ff7fb6")
    glass = "#cfeaf5"; random.seed(6)
    jar = [lat("base", [(.052, 0), (.060, .006), (.060, .020)], glass), lat("neck", [(.060, .128), (.046, .140), (.046, .156)], glass), lat("mouth", [(.038, .10), (.038, .17)], glass, mode="sub"),
           *[rod(f"post{i}", pol(.056, i*90+45, .012), pol(.056, i*90+45, .134), .0055, glass) for i in range(4)]]
    beans = [cyl("fill", [0, .072, 0], .042, .116, "#c8406a")]
    for j in range(7):
        for i in range(12):
            a = i*30+j*13+random.uniform(-5, 5); y = .027+j*.0165+random.uniform(-.002, .002)
            beans.append(ell(f"b{j}_{i}", pol(.048, a, y), (.014, .016, .026), cols[(i+j*3+random.randrange(2)) % 7], (random.uniform(-40, 40), a, 0)))
    lid = [cyl("lid", [0, .164, 0], .052, .018, "#e8303c", round=.2), ball("knob", [0, .178, 0], [.028, .022, .028], "#e8303c")]
    return food("jelly_beans", ["jellybeans", "sweets", "candy jar"], "Glass jar full of bright jelly beans with a red lid.",
                ("Glass", "clear_glass", jar, .05), ("Sugar", "sugar", beans, .2), ("Metal_lid", "steel", lid, .35, .4), parts={"lid": part(["Metal_lid"], "loose")})

def salad():
    bowl = [lat("bowl", [(.052, 0), (.058, .008), (.095, .035), (.108, .070), (.112, .074)], "#f4f8fc"), lat("in", [(.050, .012), (.090, .040), (.103, .085)], "#e2eef8", mode="sub"),
            grp("stripe", [cyl("o", [0, .060, 0], .1065, .010, "#3f86d0"), cyl("i", [0, .060, 0], .100, .02, "#3f86d0", mode="sub")])]
    random.seed(9); greens = [ball("bed", [0, .058, 0], [.19, .052, .19], "#5aa832")]
    for i in range(16):
        r, a = (.078, i*36) if i < 10 else (.040, i*60)
        greens.append(ell(f"lf{i}", pol(r, a, .072+(.006 if i >= 10 else 0)+random.uniform(-.003, .003)), (.058, .016, .044), ("#4f9d32", "#7cc445", "#a4d860")[i % 3], (random.uniform(-18, 18), a+random.uniform(-25, 25), 18)))
    tom = []
    for i, (r, a) in enumerate(((.055, 25), (.052, 145), (.050, 265), (.0, 0))):
        p = pol(r, a, .094)
        tom += [ball(f"t{i}", p, [.036, .028, .036], "#e32b1f")]
    cuc = []
    for i, (r, a) in enumerate(((.056, 85), (.056, 205), (.056, 325))):
        cuc.append(grp(f"cu{i}", [cyl("sk", [0, 0, 0], .022, .008, "#2f7d32"), cyl("fl", [0, 0, 0], .018, .0095, "#d9f2b4"), cyl("core", [0, 0, 0], .008, .0105, "#eaf6c8")], at=pol(r, a, .090), rotate=[18, a, 10]))
    car = [rod(f"car{i}", pol(.010, a, .093), pol(.062, a+18, .090), .0042, "#ff8a12") for i, a in enumerate((50, 115, 180, 295, 350))]
    return food("salad", ["bowl of salad", "green salad"], "White bowl of green leaves with tomatoes, cucumber slices and carrot sticks.",
                ("Ceramic_bowl", "ceramic", bowl, .15), ("Vegetable", "vegetable", greens+cuc+car, .7), ("Fruit_tomato", "fruit", tom, .2))

def french_fries():
    red, gold = "#2f8fd8", "#ffd04a"
    def shell(c, g, lo=0): return [box("b", [0, .046+lo/2, 0], [.104-g, .092-lo, .050-g], c), box("side", [.078-g/2, .046, 0], [.04, .14, .1], c, rotate=[0, 0, -10], mode="sub", mirror="x")]
    carton = [*shell(red, 0), grp("hole", shell(red, .011, .010), mode="sub"), cyl("scoop", [0, .116, .025], .042, .04, red, axis="z", mode="sub"),
              grp("band", [*shell("#f7f4ec", -.003), box("keep", [0, .030, 0], [.2, .013, .2], "#f7f4ec", mode="intersect"), grp("hole", shell("#f7f4ec", .006), mode="sub")])]
    random.seed(2); fries = [box("bunch", [0, .050, 0], [.070, .072, .032], "#e8ab30")]
    for r, (z, n, h) in enumerate(((-.012, 6, .125), (0, 6, .137), (.011, 5, .108))):
        for i in range(n):
            x = (i-(n-1)/2)*.0125+random.uniform(-.002, .002); lean = -x*230+random.uniform(-5, 5); top = h+random.uniform(-.008, .012)
            fries.append(box(f"f{r}_{i}", [x*1.25, (top+.03)/2, z], [.0105, top-.03, .0105], gold if (i+r) % 2 else "#ffc22e", rotate=[random.uniform(-4, 4), 0, lean], round=.1))
    return food("french_fries", ["fries", "chips", "potato fries"], "Golden fries standing in a blue carton.", ("Cardboard", "cardboard", carton, .5), ("Vegetable", "vegetable", fries, .6))

def burrito():
    c, br, foil = "#eccb86", "#b9762c", "#d5dbe2"
    def body(n, x0, x1, r, col): return rod(n, [x0, .036, 0], [x1, .036, 0], r, col, round=.35)
    def cutter(col): return box("slant", [.138, .045, 0], [.1, .2, .2], col, rotate=[0, 0, 28], mode="sub")
    wrap = [grp("tortilla", [body("t", -.095, .105, .036, c), cutter("#f6e2b0"), cyl("bore", [.085, .036, 0], .029, .09, "#f6e2b0", axis="x", mode="sub")])]
    wrap += [box(f"mark{i}", [x, .0715, 0], [.008, .0035, .038], br, rotate=[0, 30, 0]) for i, x in enumerate((.000, .022, .044))]
    random.seed(12); fill = {"rice": [rod("bed", [-.02, .036, 0], [.064, .036, 0], .030, "#fbf4dc")], "meat": [], "veg": []}
    for i in range(22):
        r, a = .022*math.sqrt(random.random()), random.uniform(0, 6.28)
        k, col, d = (("rice", "#fffaea", .012), ("meat", "#7a3a18", .017), ("veg", "#4fa832", .017), ("veg", "#e32b1f", .015), ("veg", "#ffd21f", .010))[i % 5]
        y = .036+r*math.sin(a); fill[k].append(ball(f"{k}{i}", [.070+(y-.036)*-.5+random.uniform(-.002, .004), y, r*math.cos(a)], d, col))
    al = [grp("wrap", [body("o", -.099, .004, .0385, foil), *[box(f"crease{i}", [x, .036, 0], [.0025, .1, .1], "#aab2bc", rotate=[0, a, 20], mode="sub") for i, (x, a) in enumerate(((-.07, 15), (-.04, -20), (-.012, 10)))],
                       grp("core", [body("i", -.092, .02, .034, foil)], mode="sub")])]
    return food("burrito", ["wrap", "tortilla wrap", "taco"], "Burrito in a grilled tortilla, foil round one end, the cut end showing rice, meat and vegetables.",
                ("Bread", "bread", wrap, .75), ("Rice", "rice", fill["rice"], .8), ("Meat", "meat", fill["meat"], .6), ("Vegetable", "vegetable", fill["veg"], .5), ("Aluminium", "aluminium", al, .3, .7))

def kiwi():
    skin, green, pale = "#8a6030", "#7cc22e", "#eef5c8"
    def half(c, g): return ball("h", [0, .030, 0], [.066-g, .060-g, .056-g], c)
    cut = lambda y, c: box("cut", [0, y+.05, 0], [.2, .1, .2], c, mode="sub")
    s = [grp("half", [half(skin, 0), cut(.032, skin), fl(skin, .003)])]
    face = [cyl("face", [0, .0315, 0], .5, .003, green)]
    face[0]["size"] = [.061, .003, .0515]
    face += [cyl("core", [0, .033, 0], .5, .003, pale)]; face[1]["size"] = [.022, .003, .017]
    seeds = [ball(f"seed{i}", [.0165*math.cos(i*math.pi/8), .0335, .0137*math.sin(i*math.pi/8)], [.0062, .0035, .0032], "#201810", rotate=[0, -i*22.5, 0]) for i in range(16)]
    whole = [ball("whole", [-.050, .028, -.020], [.064, .056, .054], skin), ball("end", [-.081, .028, -.020], [.012, .012, .012], "#5a3a18")]
    return food("kiwi", ["kiwi fruit", "kiwifruit"], "Kiwi: one brown whole fruit and one half showing green flesh, black seeds and a pale heart.",
                ("Fruit_skin", "fruit", s+whole, .9), ("Fruit_flesh", "fruit", face, .25), ("Fruit_seeds", "fruit", seeds, .3))

def garlic():
    w, v = "#f6f0e2", "#b98fc0"
    s = [ball("core", [0, .026, 0], [.050, .046, .050], w)]
    s += [ell(f"clove{i}", pol(.014, i*60, .026), (.040, .048, .030), w if i % 2 else "#efe6d8", (0, i*60, 0)) for i in range(6)]
    s += [lat("neck", [(.020, .040), (.010, .052), (.0055, .064), (.005, .072)], w)]
    s += [rod(f"vein{i}", pol(.0335, i*60, .022), pol(.020, i*60, .045), .0017, v) for i in range(6)]+[fl(w, .004)]
    roots = [cyl("plate", [0, .0045, 0], .011, .006, "#c9a25a")]+[rod(f"root{i}", [0, .004, 0], pol(.021, i*51, .0022), .0022, "#c9a25a") for i in range(7)]
    tuft = [cyl("tuft", [0, .074, 0], .0065, .010, "#d9c08a"), rod("dry", [0, .074, 0], [.006, .086, 0], .0028, "#d9c08a")]
    return food("garlic", ["garlic bulb", "clove of garlic"], "White garlic bulb of plump cloves with purple streaks, dry neck and roots.", ("Vegetable", "vegetable", s, .45), ("Vegetable_dry", "vegetable", roots+tuft, .8))

def muffin():
    case, c = "#8a4a26", "#dc9a42"
    paper = [lat("case", [(.029, 0), (.039, .042)], case)]+[box(f"flute{i}", pol(.0352, i*20, .021), [.004, .07, .005], "#b5713c", rotate=[0, i*20, -13], mode="sub") for i in range(18)]
    cake = [lat("body", [(.026, .004), (.036, .040), (.039, .046)], c), ball("top", [0, .050, 0], [.100, .062, .100], c), box("flat", [0, .020, 0], [.2, .04, .2], c, mode="sub"), lat("plug", [(.026, .004), (.036, .042)], c)]
    cake += [ball(f"bump{i}", pol(.031, i*72+20, .060), [.040, .030, .040], "#e4a84e", blend=.008) for i in range(5)]
    chips = [ball(f"chip{i}", pol(r, a, y), .0125, "#4a2410") for i, (r, a, y) in enumerate(((0, 0, .080), (.026, 10, .076), (.028, 130, .075), (.025, 250, .076), (.042, 60, .061), (.043, 175, .060), (.042, 300, .061), (.046, 100, .052), (.047, 345, .051)))]
    return food("muffin", ["chocolate chip muffin", "bun"], "Muffin with a big golden domed top and chocolate chips in a brown paper case.",
                ("Paper_case", "paper", paper, .6), ("Bread", "bread", cake, .8), ("Chocolate", "chocolate", chips, .3))

def cereal():
    bowl = [lat("bowl", [(.045, 0), (.050, .007), (.078, .032), (.086, .060), (.090, .064)], "#e8483c"), lat("in", [(.042, .012), (.074, .036), (.082, .075)], "#fbf4ea", mode="sub")]
    random.seed(13); o = [ball("bed", [0, .045, 0], [.150, .030, .150], "#d8943a")]
    spots = [(0, 0)]+[(.028, i*60) for i in range(6)]+[(.055, i*33) for i in range(11)]
    for i, (r, a) in enumerate(spots):
        y = .072-.014*(r/.055)**2+random.uniform(-.002, .003); col = ("#f0b040", "#e89a2c", "#ffc85a")[i % 3]
        o.append(grp(f"o{i}", [cyl("o", [0, 0, 0], .0145, .011, col, round=.5), cyl("i", [0, 0, 0], .0055, .03, col, mode="sub")], at=pol(r, a, y-.004), rotate=[random.uniform(-25, 25), 0, random.uniform(-25, 25)]))
    berries = [ball(f"berry{i}", pol(r, a, .078), .019, "#d8202c") for i, (r, a) in enumerate(((.022, 30), (.040, 190), (.034, 300)))]
    spoon = [rod("handle", [.045, .060, .0], [.130, .118, .0], .0055, "#c8d0d8", round=.6), ell("scoop", (.040, .057, 0), (.036, .012, .026), "#c8d0d8", (0, 0, 34))]
    return food("cereal", ["bowl of cereal", "breakfast", "cornflakes"], "Red bowl of golden cereal rings and berries with a spoon; milk comes from the socket.",
                ("Ceramic_bowl", "ceramic", bowl, .15), ("Food_cereal", "food", o, .7), ("Fruit_berries", "fruit", berries, .2), ("Steel_spoon", "steel", spoon, .3, .5),
                sockets={"milk": {"for": "milk", "at": [0, .058, 0], "size": .158}})

DIMS = dict(bacon=.22, fried_egg=.15, waffle=.15, pretzel=.14, marshmallow=.075, milkshake=.28, chocolate_bar=.18, peanut=.048, cucumber=.245, broccoli=.17, chili_pepper=.13,
            bell_pepper=.122, lettuce=.23, avocado=.11, croissant=.15, birthday_cake=.28, jelly_beans=.19, salad=.225, french_fries=.15, burrito=.21, kiwi=.12, garlic=.087, muffin=.10, cereal=.22)
TYPES = {n: globals()[n] for n in DIMS}
if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in TYPES] or list(TYPES)
    for n in names: mktype("food/props/food", "props/food", "food", "8 Food", n, TYPES[n](), DIMS[n])
    write(TYPES, names, pack="food/props/food")
