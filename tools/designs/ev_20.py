"""Food: more fruit, vegetables, treats and drinks. python tools/designs/ev_20.py [id ...] [cNN]. Also writes each type.json."""
import json, math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from animal_kit import *
from ev_09 import food, rod, leaf, skin, turn
from ev_05 import scaled

PI = math.pi
def pol(r, a, y): return [r*math.cos(turn(a)), y, -r*math.sin(turn(a))]
def fl(c, y=0, w=1.0): return box("floor", [0, y-w/2, 0], [w, w, w], c, mode="sub")
def lat(n, prof, c, y=0, **k):
    """lathe from (radius, absolute height) pairs."""
    mid = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [0, y+mid, 0], [[r, round(h-mid, 5)] for r, h in prof], c, **k)
def arc_pts(R, n, y, r): return [(R*math.cos(2*PI*i/n), y, R*math.sin(2*PI*i/n), r) for i in range(n+1)]

def tomato():
    c, g = "#e32b1f", "#3f8f2e"
    s = [ball("body", [0, .032, 0], [.076, .064, .076], c)]+[ball(f"lobe{i}", pol(.012, i*72, .034), .056, c, blend=.012) for i in range(5)]
    s += [ball("dimple", [0, .068, 0], [.02, .012, .02], "#b8231a", mode="sub", blend=.006), fl(c, .003)]
    star = [grp(f"sep{i}", [ball("b", [0, 0, .013], [.012, .005, .032], g), ball("t", [0, 0, .025], [.006, .004, .016], g)], at=[0, .0662, 0], rotate=[9, i*60+15, 0]) for i in range(6)]
    return food("tomato", ["tomatoes"], "Round red tomato with a green star and short stalk.", ("Fruit", "fruit", s, .25), ("Leaf", "leaf", [cyl("hub", [0, .064, 0], .008, .009, g), *star, rod("stalk", [0, .06, 0], [.004, .077, 0], .0033, g)], .6))

def strawberry():
    c, g, seed = "#e8202c", "#3f9b35", "#ffdf5a"
    prof = [(.006, 0), (.016, .007), (.024, .020), (.028, .033), (.027, .042), (.019, .049), (0, .052)]
    s = [lat("body", prof, c)]
    def rr(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    for j, y in enumerate((.008, .016, .024, .032, .040)):
        m = 6+min(j, 3)*2
        s += [ball(f"seed{j}_{i}", pol(rr(y), i*360/m+j*19, y), [.0032, .0045, .0032], seed) for i in range(m)]
    cap = [cyl("hub", [0, .052, 0], .009, .005, g)]
    cap += [grp(f"sep{i}", [ball("b", [0, 0, .013], [.011, .0042, .028], g), ball("t", [0, 0, .026], [.005, .0032, .014], g)], at=[0, .052, 0], rotate=[14 if i % 2 else -6, i*45, 0]) for i in range(8)]
    return food("strawberry", ["strawberries"], "Heart-shaped red strawberry, yellow seeds, leafy green cap.", ("Fruit", "fruit", s, .35), ("Leaf", "leaf", [*cap, rod("stalk", [0, .052, 0], [.006, .066, 0], .0032, g)], .6))

def grapes():
    random.seed(3); c = ("#7a3bb0", "#8a46bd", "#69309c"); s = []; d = .034
    rows = [(-.066, 4), (-.040, 4), (-.013, 3), (.014, 3), (.040, 2), (.066, 1)]
    for j, (z, m) in enumerate(rows):
        for i in range(m):
            s.append(ball(f"g{j}_{i}", [(i-(m-1)/2)*.029+random.uniform(-.003, .003), .016, z+random.uniform(-.003, .003)], d, c[(i+j) % 3]))
        for i in range(m-1):
            s.append(ball(f"u{j}_{i}", [(i-(m-2)/2)*.029, .040 if j in (0, 1, 2) else .036, z+.008], d*.96, c[(i+j+1) % 3]))
    s += [ball(f"t{j}", [(j % 2-.5)*.014, .061, z], d*.9, c[j % 3]) for j, z in enumerate((-.045, -.020, .006))]
    wood = [rod("core", [0, .022, -.07], [0, .022, .05], .006, "#6f8a2a"), rod("stalk", [0, .022, -.072], [.004, .048, -.098], .005, "#7a5a25"), rod("knot", [.004, .048, -.098], [.014, .052, -.104], .0048, "#7a5a25")]
    lf = [grp("leaf", [ball("a", [0, 0, 0], [.058, .006, .048], "#4a9a32"), ball("b", [.022, 0, .016], [.034, .0055, .03], "#4a9a32"), ball("c", [-.022, 0, .016], [.034, .0055, .03], "#4a9a32"),
                       box("rib", [0, .0028, .004], [.004, .003, .046], "#8ccc5a")], at=[.022, .052, -.078], rotate=[8, 30, -18])]
    return food("grapes", ["grape", "bunch of grapes", "fruit"], "Bunch of purple grapes lying down, brown stalk and one vine leaf.", ("Fruit", "fruit", s, .25), ("Wood_stem", "wood", wood, .8), ("Leaf", "leaf", lf, .6))

def peach():
    c = "#ffab5e"
    body = [ball("l", [-.008, .038, 0], [.068, .076, .074], c), ball("r", [.008, .038, 0], [.068, .076, .074], c, blend=.003), ball("tip", [0, .068, 0], [.022, .02, .022], c, blend=.012)]
    s = [*body, skin("warm", body, [ball("w", [.03, .05, .02], [.085, .085, .08], "#fb8a4e")], "#fb8a4e", .0004), skin("blush", body, [ball("red", [.032, .055, .022], [.062, .064, .056], "#f06a47")], "#f06a47", .0007),
         box("crease", [0, .058, .03], [.0022, .05, .045], "#d9603a", mode="sub", round=1), ball("pit", [0, .078, 0], [.014, .012, .014], "#b56a2a", mode="sub", blend=.004), fl(c, .003)]
    return food("peach", ["nectarine", "fruit"], "Fuzzy orange peach with a red cheek, a crease and one leaf.", ("Fruit", "fruit", s, .75),
                ("Wood_stem", "wood", [rod("stalk", [0, .068, 0], [.002, .086, 0], .003, "#6b4a22")], .8), ("Leaf", "leaf", [leaf((.022, .084, .004), .044, .022, 75, -12)], .6))

def pear():
    c = "#c3d438"
    body = [ball("base", [0, .034, 0], [.072, .068, .072], c), ball("mid", [0, .058, 0], [.048, .048, .048], c, blend=.016), ball("neck", [0, .082, 0], [.032, .036, .032], c, blend=.016)]
    s = [*body, *[ball(f"freckle{i}", p, .0035, "#8f9a2a") for i, p in enumerate(([.036, .036, .002], [.018, .030, .0305], [-.012, .046, .0325], [.031, .052, .012], [-.033, .026, .011]))], fl(c, .003)]
    return food("pear", ["fruit"], "Green-yellow pear: wide bottom, narrow neck, brown stalk and leaf.", ("Fruit", "fruit", s, .35),
                ("Wood_stem", "wood", [rod("stalk", [0, .096, 0], [.004, .117, 0], .0033, "#6b4a22")], .8), ("Leaf", "leaf", [leaf((.02, .108, .003), .038, .02, 80, -8)], .6))

def pineapple():
    c, k, g = "#e9a320", "#a96a14", "#3f8f34"
    prof = [(.040, 0), (.062, .018), (.070, .065), (.068, .125), (.055, .165), (.030, .182)]
    s = [lat("body", prof, c)]
    rr = lambda y: next(r0+(r1-r0)*(y-y0)/(y1-y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    for j in range(7):
        y = .016+j*.025
        for i in range(10):
            a = i*36+j*18; q = grp(f"eye{j}_{i}", [box("d", [0, 0, 0], [.022, .022, .012], "#f4b82c", rotate=[0, 0, 45], round=.2), ball("p", [0, 0, .006], [.009, .009, .007], k)], at=pol(rr(y)-.002, a, y), rotate=[0, a+90, 0])
            s.append(q)
    crown = [cyl("core", [0, .19, 0], .022, .028, g)]
    for ring_, (m, pitch, ln, y) in enumerate(((8, -38, .085, .180), (7, -60, .105, .190), (5, -76, .125, .198))):
        crown += [grp(f"lf{ring_}_{i}", [ball("b", [0, 0, ln*.40], [.028, .012, ln*.85], g if ring_ != 1 else "#54a83e"), ball("t", [0, 0, ln*.75], [.014, .01, ln*.5], "#6dbb45")],
                      at=[0, y, 0], rotate=[pitch, i*360/m+ring_*23, 0]) for i in range(m)]
    return food("pineapple", ["ananas", "fruit"], "Golden pineapple with a diamond skin and a tall spiky green crown.", ("Fruit", "fruit", s, .6), ("Leaf", "leaf", crown, .6))

def cherries():
    c, g = "#c8101f", "#5a8a2a"; s = []
    for n, x, z in (("a", -.021, .004), ("b", .022, -.004)):
        s += [ball(n, [x, .018, z], [.037, .035, .037], c), ball(n+"d", [x*.93, .0365, z], [.012, .009, .012], "#8a0c16", mode="sub", blend=.003)]
    st = [rod("s1", [-.0205, .030, .004], [-.012, .056, .002], .0022, g), rod("s2", [-.012, .056, .002], [.002, .072, 0], .0022, g),
          rod("s3", [.0215, .030, -.004], [.016, .056, -.002], .0022, g), rod("s4", [.016, .056, -.002], [.002, .072, 0], .0022, g), ball("knot", [.002, .072, 0], .008, "#7a5a25")]
    return food("cherries", ["cherry", "pair of cherries", "fruit"], "Two glossy red cherries on joined green stalks with a leaf.", ("Fruit", "fruit", s, .12), ("Wood_stem", "wood", st, .7), ("Leaf", "leaf", [leaf((.020, .071, .002), .038, .02, 85, 4, t=.0035)], .6))

def carrot():
    c, dk, g = "#ff7a14", "#d65a08", "#3f9b35"
    body = lat("root", [(.002, 0), (.006, .012), (.012, .050), (.017, .100), (.021, .145), (.020, .158), (.010, .166)], c)
    s = [body]+[box(f"ring{i}", [x, h, 0], [.02, .0022, .06], dk, mode="sub", rotate=[0, i*70, 0]) for i, (x, h) in enumerate([(.016, .03), (.02, .058), (-.022, .082), (.022, .108), (-.025, .13), (.027, .15)])]
    top = [cyl("crown", [0, .166, 0], .008, .01, g)]
    for i, (dx, dz, h) in enumerate(((-.03, .004, .222), (-.012, -.008, .245), (.006, .006, .250), (.024, -.004, .236), (.036, .008, .212))):
        top.append(rod(f"st{i}", [0, .165, 0], [dx, h, dz], .0033, g))
        top += [ball(f"fr{i}_{j}", [dx*t+(j % 2-.5)*.012, .165+(h-.165)*t, dz*t], [.017, .022, .010], "#4faa35" if j % 2 else g, rotate=[0, 0, (1 if j % 2 else -1)*35]) for j, t in enumerate((.6, .8, 1.0))]
    lie = lambda kids: [grp("lie", kids, at=[.12, .021, 0], rotate=[0, 0, 90])]
    return food("carrot", ["carrots"], "Orange carrot lying down with a bushy green top.", ("Vegetable", "vegetable", lie(s), .55), ("Leaf", "leaf", lie(top), .7))

def potato():
    c, eye = "#c99752", "#7d5426"
    s = [ball("a", [-.014, .033, 0], [.078, .066, .068], c), ball("b", [.022, .032, .004], [.070, .060, .062], c, blend=.02), ball("c", [-.038, .030, -.004], [.044, .046, .048], c, blend=.012)]
    for i, p in enumerate(((-.02, .064, .012), (.03, .056, .018), (.012, .040, .034), (-.04, .040, .022), (.052, .038, .008), (-.012, .03, -.034), (.03, .052, -.022), (-.058, .034, -.004))):
        s.append(ball(f"eye{i}", list(p), [.010, .006, .008], eye, mode="sub", blend=.002))
    s.append(fl(c, .004))
    return food("potato", ["potatoes", "spud"], "Lumpy brown potato with small eyes.", ("Vegetable", "vegetable", s, .85))

def corn_cob():
    c, k, h = "#ffd21f", "#d99a10", "#8fbf4a"
    prof = [(.012, 0), (.026, .012), (.029, .06), (.028, .12), (.022, .165), (.012, .188), (.004, .194)]
    cob = [lat("cob", prof, c)]
    cob += [box(f"long{i}", pol(.031, i*30+15, .10), [.012, .2, .0034], k, mode="sub", rotate=[0, i*30+15, 0]) for i in range(12)]
    cob += [grp(f"ring{j}", [cyl("o", [0, 0, 0], .045, .0034, k), cyl("i", [0, 0, 0], .0245 if j < 9 else .019, .02, k, mode="sub")], at=[0, .022+j*.0155, 0], mode="sub") for j in range(10)]
    husk = [rod("stub", [0, -.022, 0], [0, .008, 0], .012, "#a9c25a"), ball("cup", [0, .012, 0], [.062, .044, .062], h)]
    for i, (a, tilt, ln) in enumerate(((0, 14, .14), (130, 22, .12), (235, 18, .13))):
        husk.append(grp(f"husk{i}", [ball("a", [0, ln*.40, 0], [.040, ln, .009], h if i else "#a3cc58"), ball("t", [0, ln*.85, 0], [.018, ln*.55, .007], "#b9d672")], at=pol(.022, a, .006), rotate=[0, a+90, 0] if False else [0, a+90, 0]))
        husk[-1]["children"] = [grp("out", husk[-1]["children"], rotate=[tilt, 0, 0])]
    lie = lambda kids: [grp("lie", kids, at=[.09, .034, 0], rotate=[0, 0, 90])]
    return food("corn_cob", ["corn", "sweetcorn", "corn on the cob", "maize"], "Yellow corn cob with rows of kernels and peeled-back green husks, lying down.", ("Vegetable", "vegetable", lie(cob), .4), ("Corn_husk", "corn_husk", lie(husk), .8))

def pumpkin():
    c, dk = "#ff8a12", "#e06e08"
    s = [ball("core", [0, .105, 0], [.22, .19, .22], dk)]
    s += [grp(f"lobe{i}", [ball("l", [.062, 0, 0], [.17, .215, .115], c if i % 2 else "#ff9620")], at=[0, .108, 0], rotate=[0, i*36, 0]) for i in range(10)]
    s += [ball("top", [0, .225, 0], [.09, .05, .09], dk, mode="sub", blend=.01), fl(c, .006)]
    st = [rod("base", [0, .18, 0], [0, .22, 0], .024, "#7a6a2a"), rod("stalk", [0, .215, 0], [.022, .258, .004], .017, "#6f7a2a", round=.3)]
    return food("pumpkin", ["squash"], "Big ribbed orange pumpkin with a thick bent stalk.", ("Vegetable", "vegetable", s, .5), ("Wood_stem", "wood", st, .85))

def mushroom():
    cap, st, gill = "#b5652c", "#f4e3c2", "#d9b88a"
    stem = [lat("stem", [(.022, 0), (.026, .008), (.021, .026), (.017, .056), (.02, .068)], st), lat("gills", [(.018, .056), (.046, .060)], gill)]
    top = [lat("cap", [(.046, .058), (.053, .063), (.050, .076), (.040, .090), (.024, .100), (0, .105)], cap)]
    top += [ball(f"dot{i}", p, d, "#f7ead0") for i, (p, d) in enumerate((([0, .104, .004], .016), ([.033, .092, .018], .013), ([-.028, .094, .022], .012), ([-.038, .084, -.02], .014), ([.014, .09, -.038], .012), ([.008, .082, .046], .011), ([.046, .078, -.012], .01)))]
    return food("mushroom", ["toadstool"], "Chunky mushroom: fat cream stalk and a domed brown cap with pale flecks.", ("Fungus_cap", "fungus", top, .5), ("Fungus_stem", "fungus", stem, .75))

def onion():
    c, dk = "#d8913a", "#a8621e"
    body = [lat("bulb", [(.012, .004), (.034, .013), (.045, .032), (.042, .052), (.026, .068), (.009, .080), (.006, .092)], c)]
    s = [*body]+[box(f"line{i}", pol(.047, i*36, .05), [.012, .12, .0022], dk, mode="sub", rotate=[0, i*36, 0]) for i in range(10)]
    s += [cyl("tuft", [0, .094, 0], .0075, .012, "#c9a25a")]+[rod(f"dry{i}", [0, .097, 0], [x, .114, z], .0026, "#c9a25a") for i, (x, z) in enumerate(((-.008, .002), (.009, -.003), (.002, .007)))]
    roots = [cyl("plate", [0, .004, 0], .013, .008, "#e8d9b0")]+[rod(f"root{i}", [0, .006, 0], pol(.022, i*51, .0025), .0025, "#e8d9b0") for i in range(7)]
    return food("onion", ["onions"], "Golden onion bulb with skin lines, dry neck and little roots.", ("Vegetable", "vegetable", s, .35), ("Vegetable_roots", "vegetable", roots, .8))

def plate(r, c="#e9f1fb", rim="#4a8fd6"):
    return [lat("plate", [(r*.6, 0), (r*.66, .004), (r*.98, .014), (r, .018)], c), lat("well", [(r*.62, .010), (r*.9, .019)], c, mode="sub"),
            grp("rim", [cyl("o", [0, .018, 0], r, .004, rim), cyl("i", [0, .018, 0], r*.91, .02, rim, mode="sub")])]

def pancakes():
    c, top, syr = "#f0b355", "#c9781f", "#8a3d08"
    cakes = []
    for i, (x, z, r) in enumerate(((0, 0, .075), (.005, -.004, .073), (-.004, .003, .074), (.002, .001, .070))):
        y = .010+i*.0165
        cakes += [cyl(f"edge{i}", [x, y+.0085, z], r, .0168, "#ffd58a", round=.75), cyl(f"face{i}", [x, y+.0145, z], r*.86, .006, top, round=.4)]
    syrup = [cyl("pool", [0, .0775, 0], .052, .006, syr, round=.4)]
    for i, (a, ln, rr) in enumerate(((250, .045, .069), (300, .024, .069), (200, .030, .070), (20, .052, .070), (105, .022, .069))):
        syrup += [rod(f"run{i}", pol(.045, a, .077), pol(rr, a, .075), .008, syr, round=.9), rod(f"drip{i}", pol(rr, a, .077), pol(rr+.003, a, .077-ln), .0065, syr, round=.95)]
    butter = [box("pat", [0, .086, 0], [.034, .016, .032], "#ffe766", rotate=[0, 24, 0], round=.2)]
    return food("pancakes", ["pancake", "stack of pancakes", "flapjacks"], "Stack of four golden pancakes on a plate with butter and dripping syrup.",
                ("Ceramic_plate", "ceramic", plate(.11), .2), ("Bread", "bread", cakes, .75), ("Sugar_syrup", "sugar", syrup, .12), ("Butter", "butter", butter, .35))

def pie():
    crust, gold, red = "#e0a04a", "#f2bd62", "#c4182f"
    def wedge():
        return grp("slice", [grp("a", [box("h", [0, .05, .2], [.6, .2, .4], red)], rotate=[0, 28, 0]), grp("b", [box("h", [0, .05, .2], [.6, .2, .4], red)], rotate=[0, -28, 0], mode="intersect"),
                             box("front", [0, .05, .2], [.6, .2, .4], red, mode="intersect")], mode="sub")
    shell = [lat("shell", [(.098, 0), (.128, .046), (.130, .052)], crust), lat("hole", [(.090, .012), (.116, .06)], crust, mode="sub"),
             grp("rim", [cyl("o", [0, .052, 0], .136, .016, gold, round=.6), cyl("i", [0, .052, 0], .112, .05, gold, mode="sub")])]
    shell += [ball(f"crimp{i}", pol(.129, i*15, .058), [.02, .012, .02], gold) for i in range(24)]
    lattice = [box(f"sx{i}", [x, .053, 0], [.017, .009, .24], gold, round=.3) for i, x in enumerate((-.072, -.036, 0, .036, .072))]
    lattice += [box(f"sz{i}", [0, .056, z], [.24, .009, .017], "#e8ab50", round=.3) for i, z in enumerate((-.072, -.036, 0, .036, .072))]
    shell += [grp("lattice", [*lattice, cyl("trim", [0, .055, 0], .118, .05, gold, mode="intersect")])]
    fill = [lat("fill", [(.0905, .011), (.1085, .047)], red)]+[ball(f"berry{i}", pol(r, a, .044), .022, "#d92a3e") for i, (r, a) in enumerate([(0, 0)]+[(.038, i*60) for i in range(6)]+[(.078, i*30+15) for i in range(12)])]
    return food("pie", ["cherry pie", "fruit pie", "tart"], "Whole pie with a crimped edge and lattice top, one slice taken from the front showing red fruit.",
                ("Bread", "bread", [*shell, wedge()], .65), ("Fruit_filling", "fruit", [*fill, wedge()], .25))

def cupcake():
    case, ic = "#3fb2e8", "#ff7fb6"
    paper = [lat("case", [(.027, 0), (.038, .040)], case)]+[box(f"flute{i}", pol(.0345, i*18, .02), [.006, .07, .0045], "#ffffff", rotate=[0, i*18, -15]) for i in range(20)]
    paper += [grp("clip", [lat("c", [(.0285, 0), (.0395, .040)], "#2f97cc")], mode="intersect")]
    cake = [lat("cake", [(.026, .004), (.036, .038), (.043, .043), (.038, .052), (.02, .056)], "#d99a46")]
    swirl = []
    for i, (y, R, t) in enumerate(((.056, .028, .013), (.070, .019, .012), (.083, .010, .010))):
        swirl.append(spl(f"coil{i}", [(R*math.cos(2*PI*j/10), y+.008*j/10, R*math.sin(2*PI*j/10), t) for j in range(11)], ic if i != 1 else "#ff95c4"))
    swirl += [cyl("fill", [0, .056, 0], .028, .012, ic), cyl("core", [0, .072, 0], .016, .03, ic, round=.5)]
    swirl += [rod(f"spr{i}", pol(r, a, y), pol(r+.004, a+22, y+.001), .0022, ("#ffe23c", "#ffffff", "#5ad0ff", "#7be04a")[i % 4]) for i, (r, a, y) in enumerate(((.035, 20, .068), (.034, 100, .070), (.035, 190, .069), (.034, 265, .072), (.035, 320, .070), (.025, 60, .082), (.024, 160, .083), (.025, 290, .084)))]
    cherry = [ball("cherry", [0, .100, 0], .024, "#d11f33")]
    return food("cupcake", ["cup cake", "muffin", "fairy cake"], "Cupcake in a fluted blue paper case with a tall pink icing swirl, sprinkles and a cherry.",
                ("Paper_case", "paper", paper, .5), ("Bread", "bread", cake, .8), ("Sugar_icing", "sugar", swirl, .35), ("Fruit_cherry", "fruit", cherry, .15))

def donut():
    c, ic = "#dc9440", "#ff6fae"; R = .033
    ringp = lambda y, r: spl("ring", arc_pts(R, 12, y, r), c)
    dough = [ringp(.019, .019), cyl("flat", [0, -.05, 0], .08, .10, c, mode="sub")]
    wave = [ball(f"w{i}", pol(R+(.019 if i % 2 else -.018), i*22.5, .023+(.002 if i % 4 < 2 else -.003)), [.022, .018, .022], ic) for i in range(16)]
    icing = [grp("skin", [spl("o", arc_pts(R, 12, .0195, .0207), ic), grp("keep", [box("top", [0, .078, 0], [.2, .10, .2], ic), *wave], mode="intersect")])]
    random.seed(5)
    for i in range(26):
        a = i*360/26+random.uniform(-4, 4); r = R+(-.009, 0, .009)[i % 3]; y = .019+math.sqrt(.0207**2-(r-R)**2)
        d = random.uniform(0, 180); p = pol(r, a, y); dx, dz = .005*math.cos(turn(d)), .005*math.sin(turn(d))
        icing.append(rod(f"s{i}", [p[0]-dx, y, p[2]-dz], [p[0]+dx, y, p[2]+dz], .0022, ("#ffe23c", "#ffffff", "#4ac8ff", "#7be04a", "#a860e0")[i % 5]))
    return food("donut", ["doughnut", "ring donut"], "Ring donut with wavy pink icing and coloured sprinkles.", ("Bread", "bread", dough, .65), ("Sugar_icing", "sugar", icing, .25))

def lollipop():
    red, white = "#e8243c", "#fff4f4"; cy, R = .14, .045
    s = [cyl("disc", [0, cy, 0], R, .016, white, axis="z", round=.25)]
    pts = []
    for i in range(64):
        t = i/63; a = t*2.75*2*PI; r = .002+(R-.0065)*t; pts.append((r*math.cos(a), cy+r*math.sin(a)))
    for z in (-.0078, .0078):
        s += [rod(f"sp{i}_{int(z>0)}", [p[0], p[1], z], [q[0], q[1], z], .0042, red, round=1) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    stick = [rod("stick", [0, .0, 0], [0, cy-R+.012, 0], .0048, "#f4f0e2", round=.3)]
    return food("lollipop", ["lolly", "sucker", "candy on a stick"], "Round red and white spiral lollipop on a white stick.", ("Sugar", "sugar", s, .15), ("Paper_stick", "paper", stick, .7))

def ice_cream():
    waf, dk = "#d99a48", "#a86a24"
    cone = [lat("cone", [(.003, 0), (.033, .098)], waf)]
    cuts = [grp(f"g{s}{i}", [box("g", [0, 0, 0], [.1, .0028, .1], dk, rotate=[0, 0, s*35])], at=[0, .012+i*.016, 0]) for s in (1, -1) for i in range(6)]
    cone += [grp("grooves", [grp("lines", cuts), grp("shell", [lat("o", [(.0042, 0), (.0342, .098)], dk), lat("i", [(.0018, -.002), (.0316, .100)], dk, mode="sub")], mode="intersect")], mode="sub"),
             lat("lip", [(.0335, .092), (.036, .095), (.036, .104), (.0335, .107)], "#e6ad5c")]
    def scoop(n, y, d, c):
        return [ball(n, [0, y, 0], [d, d*.9, d], c)]+[ball(f"{n}f{i}", pol(d*.40, i*40, y-d*.30+(.003 if i % 2 else -.002)), d*.27, c, blend=.004) for i in range(9)]
    top = scoop("low", .122, .072, "#ff8fb8")+scoop("high", .176, .062, "#fff0b8")
    return food("ice_cream", ["icecream", "ice cream cone", "cone", "gelato"], "Waffle cone with a pink and a vanilla scoop.", ("Bread", "bread", cone, .75), ("Food_scoops", "food", top, .55))

def hot_dog():
    bun, crumb = "#d8923c", "#f6dca0"
    body = [ball("bun", [0, .028, 0], [.172, .056, .078], bun)]
    b = [*body, box("slot", [0, .056, 0], [.2, .06, .036], crumb, mode="sub", round=.6), fl(bun, .005)]
    saus = [rod("dog", [-.084, .043, 0], [.084, .043, 0], .0165, "#b9402a", round=1)]
    m = [(-.066+i*.0165, .060, .0075 if i % 2 else -.0075) for i in range(9)]
    mustard = [rod(f"z{i}", list(p), list(q), .0042, "#ffd21a", round=1) for i, (p, q) in enumerate(zip(m, m[1:]))]
    return food("hot_dog", ["hotdog", "sausage in a bun", "frankfurter"], "Sausage in a split bun with a zigzag of mustard.", ("Bread", "bread", b, .65), ("Meat", "pork", saus, .35), ("Food_mustard", "food", mustard, .3))

def spaghetti():
    pasta, red = "#ffd766", "#d42a14"
    bowl = [lat("bowl", [(.055, 0), (.06, .008), (.095, .028), (.11, .052), (.113, .058)], "#3f86d0"), lat("in", [(.05, .014), (.088, .032), (.106, .070)], "#f2f6fb", mode="sub")]
    random.seed(11); k = 5; strands = [ball("mound", [0, .040*k, 0], [.168*k, .044*k, .168*k], "#f2c24a")]
    for i in range(22):
        cx, cz = random.uniform(-.035, .035), random.uniform(-.035, .035); r = random.uniform(.022, .048); a0 = random.uniform(0, 6.28); pts = []
        for j in range(7):
            a = a0+j*.75; x, z = cx+r*math.cos(a), cz+r*math.sin(a); d = math.hypot(x, z)
            if d > .086: x, z = x*.086/d, z*.086/d; d = .086
            y = .066-.026*(d/.086)**2+random.uniform(-.003, .004)
            pts.append((x*k, y*k, z*k, .0036*k))
        strands.append(spl(f"n{i}", pts, pasta if i % 3 else "#ffe28a"))
    noodles = [grp("pasta", strands, size=1/k)]
    sauce = [ball("sauce", [0, .065, 0], [.085, .022, .08], red)]+[ball(f"sp{i}", pol(.04, i*72, .063), [.03, .012, .026], red) for i in range(5)]
    meat = [ball(f"mb{i}", p, .038, "#7a3a18") for i, p in enumerate(([.0, .086, -.012], [-.032, .078, .018], [.033, .078, .016]))]
    basil = [leaf((.002, .105, -.012), .028, .018, 40, -10)]
    return food("spaghetti", ["pasta", "noodles", "spaghetti and meatballs"], "Blue bowl heaped with spaghetti, red sauce and three meatballs.",
                ("Ceramic_bowl", "ceramic", bowl, .2), ("Food_pasta", "food", noodles, .45), ("Food_sauce", "food", sauce, .25), ("Meat", "meat", meat, .7), ("Leaf", "leaf", basil, .6))

def toast():
    crust, crumb, brown = "#9a5418", "#eeb95a", "#d18f34"
    def slice_(c, d, g):
        return [box("body", [0, .046, 0], [.096-g, .092-g, d], c, round=.06), cyl("l", [-.024, .086, 0], .030-g/2, d, c, axis="z"), cyl("r", [.024, .086, 0], .030-g/2, d, c, axis="z"), box("mid", [0, .086, 0], [.05, .058-g, d], c)]
    s = [grp("crust", slice_(crust, .018, 0)), grp("crumb", [*slice_(crumb, .0205, .013), box("lift", [0, -.05, 0], [.3, .114, .1], crumb, mode="sub")]),
         grp("browned", [ball("a", [0, .058, 0], [.062, .07, .024], brown), grp("k", slice_(brown, .022, .022), mode="intersect")])]
    butter = [box("pat", [.002, .062, .013], [.030, .028, .008], "#ffe766", rotate=[0, 0, 18], round=.3)]
    return food("toast", ["slice of toast", "bread slice", "toasted bread"], "Upright slice of golden toast with a dark crust and a pat of butter.", ("Bread", "bread", s, .85), ("Butter", "butter", butter, .3))

def lemonade():
    glass, lem = "#ffee8a", "#ffdc28"
    g = [lat("glass", [(.034, 0), (.037, .006), (.046, .150)], glass), lat("in", [(.030, .012), (.0425, .156)], lem, mode="sub")]
    straw = [rod("straw", [-.016, .014, 0], [.030, .200, -.004], .0052, "#ffffff", round=.2)]+[rod(f"band{i}", [-.016+.046*t, .014+.186*t, -.004*t], [-.016+.046*(t+.045), .014+.186*(t+.045), -.004*(t+.045)], .0057, "#e8303c", round=0) for i, t in enumerate((.12, .28, .44, .60, .76, .9))]
    def disc(n, r, t, c): return cyl(n, [0, 0, 0], r, t, c, axis="z")
    slice_ = [grp("slice", [disc("peel", .027, .007, "#ffcc00"), disc("pith", .023, .0082, "#fff8d0"), disc("pulp", .020, .0092, "#ffe95a"),
                           *[box(f"seg{i}", [0, 0, 0], [.040, .0022, .0098], "#fff8d0", rotate=[0, 0, i*45]) for i in range(4)],
                           box("notch", [0, -.020, 0], [.0035, .034, .03], "#fff8d0", mode="sub")], at=[-.042, .152, .004], rotate=[0, 0, 24])]
    socket = {"drink": {"for": "water", "at": [0, .125, 0], "size": .081}}
    return food("lemonade", ["lemon drink", "lemon squash", "glass of lemonade"], "Tall tumbler with a yellow-tinted inside, striped straw and a lemon slice on the rim; the drink comes from the socket.",
                ("Glass", "clear_glass", g, .05), ("Paper_straw", "paper", straw, .5), ("Fruit_slice", "fruit", slice_, .3), sockets=socket)

def coffee_mug():
    c, inner = "#e2453a", "#6a3a1c"
    mug = [lat("mug", [(.040, 0), (.043, .004), (.043, .100)], c), grp("handle", [cyl("o", [.046, .052, 0], .030, .016, c, axis="z", round=.25), cyl("i", [.046, .052, 0], .018, .05, c, axis="z", mode="sub"), box("half", [.066, .052, 0], [.05, .08, .03], c, mode="intersect")]),
           lat("in", [(.035, .012), (.037, .105)], inner, mode="sub"),
           grp("band", [cyl("o", [0, .086, 0], .0438, .007, "#fff6ea"), cyl("i", [0, .086, 0], .041, .02, "#fff6ea", mode="sub")])]
    socket = {"drink": {"for": "water", "at": [0, .088, 0], "size": .072}, "steam": {"for": "steam", "at": [0, .100, 0], "size": .05}}
    return food("coffee_mug", ["mug", "coffee", "cup of coffee", "cocoa"], "Chunky red mug with a coffee-brown inside; drink and steam come from the sockets.", ("Ceramic", "ceramic", mug, .15), sockets=socket)

# id: (largest dimension in metres)
DIMS = dict(tomato=.08, strawberry=.066, grapes=.18, peach=.09, pear=.117, pineapple=.33, cherries=.085, carrot=.25, potato=.12, corn_cob=.22, pumpkin=.26, mushroom=.106, onion=.11,
            pancakes=.22, pie=.27, cupcake=.11, donut=.106, lollipop=.185, ice_cream=.205, hot_dog=.175, spaghetti=.226, toast=.116, lemonade=.2, coffee_mug=.12)
TYPES = {n: globals()[n] for n in DIMS}
def mktype(pack, category, culture, batch, n, res, dim):
    d = ROOT/pack/n; (d/"candidates").mkdir(parents=True, exist_ok=True); about, tg, layers = res
    j = {"id": n, "category": category, "culture": culture, "name": n.replace("_", " ").capitalize(), "brief": about, "max_dim_m": [round(dim*.8, 3), round(dim*1.25, 3)], "batch": batch, "aka": tg["aka"]}
    json.dump(j, open(d/"type.json", "w"), indent=1)
if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in TYPES] or list(TYPES)
    for n in names: mktype("food/props/food", "props/food", "food", "8 Food", n, TYPES[n](), DIMS[n])
    write(TYPES, names, pack="food/props/food")
