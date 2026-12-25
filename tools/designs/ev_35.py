"""Food and clothing. python tools/designs/ev_35.py [id ...] [cNN]. Also writes each type.json. Designed in any unit (about 1); emit() scales."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_34 import *
from ev_33 import A_, F as FD, bowl_, plate_, on_hanger, garment, tube, tor, heap, pol
from ev_20 import lat
from ev_30 import hanger, star_
from ev_29 import convex

WHITE_, BLUE_ = "#f6f8fa", "#2f6fd0"
def bowl_of(aka, about, c, rim, layers, **o): return FD(aka, about, [("Ceramic", "ceramic", bowl_(c, rim)), *layers], **o)
def scatter(m, R_, y, make_, seed=5):
    rnd = random.Random(seed)
    return [make_(i, pol(R_*math.sqrt((i+.4)/m), i*137.5, y+rnd.uniform(-.02, .02)), rnd) for i in range(m)]
def tumble(r, a=25): return [r.uniform(-a, a), r.uniform(0, 360), r.uniform(-a, a)]

# ---------------------------------------------------------------- fruit, vegetables, nuts
def peas(t, d):
    g, g2 = "#4a9a30", "#3a8024"
    pod = [ball("shell", [0, .18, 0], [1.5, .36, .42], g), box("top", [0, .72, 0], [2, 1, 1], g, mode="sub"), ball("open", [0, .22, 0], [1.3, .2, .3], g, mode="sub"), rod("stalk", [-.7, .2, 0], [-.9, .34, 0], .035, g2), spl("tip", [(.7, .2, 0, .045), (.86, .26, 0, .022)], g2, 0),
           *[ball(f"sep{i}", [-.72, .2, z], [.2, .07, .09], g2, rotate=[0, y, 20]) for i, (z, y) in enumerate(((.07, -30), (-.07, 30)))]]
    ps = [ball(f"p{i}", [-.46+i*.23, .2, 0], s, ("#8ad43c", "#7cc830")[i % 2]) for i, s in enumerate((.2, .23, .25, .24, .19))]
    return FD(["pea pod", "pea", "green peas", "peapod"], "Open green pea pod with five round peas in a row.", [("Vegetable", "vegetable", pod+ps)])
def cranberries(t, d):
    def one(i, at, r): return grp(f"c{i}", [ball("b", [0, 0, 0], [.2, .25, .2], ("#c41830", "#a80e24", "#d8303c")[i % 3]), ball("s", [-.045, .045, .075], .05, "#ff8a90"), ball("e", [0, .122, 0], .045, "#4a0c14")], at=at, rotate=tumble(r, 60))
    ps = scatter(16, .42, .11, one)+scatter(7, .22, .26, lambda i, a, r: {**one(i, a, r), "name": f"t{i}"}, 9)+[one(90, [0, .39, 0], random.Random(1))]
    return FD(["cranberry", "red berries"], "Small heap of glossy dark red cranberries.", [("Fruit", "fruit", [ball("core", [0, .12, 0], [.55, .22, .55], "#a80e24")]+ps)])
def blackberry(t, d):
    k = ("#3a1c48", "#261030", "#4c265c"); ds = [ball("core", [0, .42, 0], [.44, .62, .44], k[1])]
    n = 0
    for y, R_, m in ((.17, .14, 6), (.29, .23, 9), (.43, .25, 10), (.57, .22, 9), (.69, .14, 6), (.75, .0, 1)):
        for i in range(m):
            p = pol(R_, i*360/m+n*7, y); ds.append(ball(f"d{n}", p, .17, k[(i+n) % 3])); ds.append(ball(f"g{n}", [p[0]*1.25-.02, p[1]+.045, p[2]*1.25+.02], .035, "#b89ac8")); n += 1
    top = [ball(f"sep{i}", pol(.13, i*72, .79), [.24, .05, .1], "#4a9a30", rotate=[0, i*72, -18]) for i in range(5)]+[rod("stem", [0, .72, 0], [.08, 1.0, 0], .035, "#6a8a2a")]
    return FD(["blackberries", "bramble berry", "berry"], "Ripe blackberry made of many small shiny dark beads, with a green cap and stem.", [("Fruit", "fruit", ds), ("Leaf", "leaf", top)], scale=18)
def chestnut(t, d):
    c = "#8a3c18"
    nut = [ball("nut", [0, .42, 0], [1.0, .84, .72], c), spl("tip", [(0, .72, 0, .12), (0, .9, 0, .035)], c, .1), ball("scar", [0, .17, .0], [.82, .4, .66], "#d8b07c"),
           ball("shine", [-.2, .58, .32], [.16, .24, .06], "#c4784a", rotate=[0, -20, 30])]
    return FD(["chest nut", "conker", "nut"], "Glossy brown chestnut with a pale scar at its base and a little pointed tip.", [("Food", "food", nut+[box("flat", [0, -.5, 0], [2, 1, 2], c, mode="sub")])], scale=3)
def sprouts(t, d):
    def one(n, at, s, yaw):
        kids = [ball("core", [0, 0, 0], .5, "#8cc448"), *[grp(f"lf{i}", [ball("o", [0, -.02, .05], [.5, .48, .5], ("#5a9a2c", "#6eae34", "#4a8a24")[i]), ball("cut", [0, .14, .09], [.46, .52, .48], "#8cc448", mode="sub")], rotate=[0, i*120, 0]) for i in range(3)],
                rod("vein", [0, -.24, 0], [0, -.3, 0], .12, "#d8e8a0")]
        return grp(n, kids, at=at, rotate=[8, yaw, 6], size=s)
    return FD(["brussels sprouts", "brussel sprouts", "sprout"], "Little pile of round green brussels sprouts with wrapped leaves.",
              [("Vegetable", "vegetable", [one("a", [-.27, .26, .04], 1, 20), one("b", [.27, .25, .06], .96, 150), one("c", [0, .24, -.3], .92, 260), one("d", [.02, .6, -.04], .9, 75), one("e", [.1, .15, .36], .6, 10)])])
def asparagus(t, d):
    g, g2 = "#6aa83c", "#8a6aa0"
    sp = []
    for i, (x, z, h) in enumerate(((-.17, .05, 1.5), (0, .09, 1.62), (.17, .05, 1.48), (-.09, -.09, 1.6), (.1, -.09, 1.54), (0, -.01, 1.7))):
        sp += [rod(f"s{i}", [x*.8, 0, z*.8], [x*1.25, h-.2, z*1.25], .075, g if i % 2 else "#7cba48"), spl(f"tip{i}", [(x*1.25, h-.24, z*1.25, .09), (x*1.3, h-.08, z*1.3, .075), (x*1.32, h+.07, z*1.32, .025)], "#4a8a30", .01)]
        sp += [ball(f"sc{i}_{j}", [x*1.25+.05*(-1)**j, h-.17+.05*j, z*1.25+.055], [.07, .13, .05], g2, rotate=[0, 0, -22*(-1)**j]) for j in range(3)]
        sp += [spl(f"br{i}", [(x*1.05+.03, h*.52, z+.06, .035), (x*1.05+.06, h*.62, z+.08, .022)], g2, 0)]
    band = [ring("band", .5, .66, .29, .2, "#e8d8a0")]
    return FD(["asparagus spears", "asparagus bunch"], "Bunch of green asparagus spears with pointed purple-green tips, tied with a band.", [("Vegetable", "vegetable", sp), ("Raffia", "raffia", band)])
def ginger(t, d):
    c, k = "#dcb474", "#b88a48"
    root = [spl("main", [(-.75, .2, 0, .16), (-.3, .25, .02, .23), (.2, .22, -.03, .2), (.62, .22, .05, .16)], c, 0),
            spl("k1", [(-.3, .26, 0, .17), (-.42, .34, .36, .13), (-.38, .36, .55, .09)], c, .08), spl("k2", [(.05, .26, 0, .17), (.16, .42, -.34, .13), (.34, .48, -.48, .09)], c, .08), spl("k3", [(.45, .25, .03, .14), (.68, .26, .32, .1)], c, .08),
            *[ball(f"end{i}", p, s, "#f0dca0") for i, (p, s) in enumerate((([-.86, .2, 0], .17), ([-.37, .37, .62], .11), ([.39, .5, -.52], .11)))],
            *[tor(f"r{i}", [x, .23, .0], rr, .022, k, "x") for i, (x, rr) in enumerate(((-.52, .19), (-.12, .22), (.34, .185)))]]
    return FD(["ginger root", "root ginger"], "Knobbly tan ginger root with several stubby fingers and ringed skin.", [("Spice", "spice", root)])
def cantaloupe(t, d):
    skin, net, flesh = "#c4b878", "#efe4b8", "#ff9a3c"; C_ = (-.2, .52, -.05)
    melon = [ball("melon", C_, [1.04, 1.0, 1.04], skin)]
    nets = [tor(f"n{i}", [C_[0], C_[1], C_[2]], .505, .022, net, "y") for i in range(1)]
    nets += [grp(f"m{i}", [tor("r", [0, 0, 0], .505, .02, net, "z")], at=list(C_), rotate=[0, i*36+9, (i % 2)*14-7]) for i in range(5)]
    nets += [tor(f"p{i}", [C_[0], C_[1]+y, C_[2]], math.sqrt(.51**2-y*y)-.005, .02, net, "y") for i, y in enumerate((-.28, .26))]
    stem = [cyl("stem", [C_[0], C_[1]+.52, C_[2]], .05, .08, "#8a7a3a")]
    def moon(n, r, c, th): return grp(n, [cyl("o", [0, 0, 0], r, th, c, axis="z"), box("top", [0, .5, 0], [1.2, 1.0, 1], c, mode="sub")])
    wedge = [grp("w", [moon("rind", .46, skin, .2), moon("pale", .415, "#d8e89c", .215), moon("flesh", .37, flesh, .23), *[ball(f"sd{i}", [x, -.035, .11], [.035, .06, .03], "#f8e0a0", rotate=[0, 0, x*200]) for i, x in enumerate((-.12, -.04, .04, .12))]], at=[.42, .46, .5], rotate=[0, -14, 0])]
    return FD(["melon", "rockmelon", "muskmelon"], "Round netted cantaloupe melon with an orange slice leaning against it.", [("Fruit", "fruit", melon+nets+stem+wedge)])
def pecans(t, d):
    def one(i, at, r): return grp(f"p{i}", [ball("b", [0, 0, 0], [.2, .13, .34], ("#a85c24", "#8a481c", "#bc7030")[i % 3]), box("mid", [0, .07, 0], [.025, .06, .3], "#4a2008", mode="sub"),
                                          *[box(f"g{j}{s}", [s*.05, .07, z], [.09, .045, .018], "#5a2a0c", mode="sub", rotate=[0, s*30, 0]) for j, z in enumerate((-.07, .03)) for s in (-1, 1)]], at=at, rotate=tumble(r, 20))
    return FD(["pecan", "pecan nuts", "nuts"], "Small heap of wrinkled brown pecan halves.", [("Food", "food", [ball("core", [0, .06, 0], [.62, .15, .62], "#8a481c")]+scatter(10, .42, .09, one)+scatter(4, .18, .21, lambda i, a, r: {**one(i, a, r), "name": f"t{i}"}, 8))])
def almonds(t, d):
    def one(i, at, r): return grp(f"a{i}", [ball("b", [0, 0, -.02], [.21, .12, .27], ("#c07c40", "#a86830")[i % 2]), spl("tip", [(0, 0, .07, .05), (0, 0, .2, .02)], "#c07c40", .03),
                                          *[box(f"l{j}", [x, .058, -.03], [.018, .022, .18], "#7a4418", rotate=[0, x*90, 0]) for j, x in enumerate((-.045, 0, .045))]], at=at, rotate=tumble(r, 18))
    return FD(["almond", "almond nuts", "nuts"], "Small heap of pointed light brown almonds.", [("Food", "food", [ball("core", [0, .05, 0], [.62, .13, .62], "#a86830")]+scatter(12, .42, .08, one)+scatter(4, .18, .19, lambda i, a, r: {**one(i, a, r), "name": f"t{i}"}, 8))])
def pistachios(t, d):
    def one(i, at, r): return grp(f"p{i}", [ball("sh", [0, 0, 0], [.22, .17, .32], "#e8d4a8"), box("slit", [0, .08, .04], [.1, .12, .34], "#7a5a30", mode="sub"), ball("nut", [0, .02, .02], [.13, .13, .26], "#a8c84c"), ball("skin", [0, .07, -.04], [.08, .055, .1], "#8a4a68")], at=at, rotate=tumble(r, 18))
    return FD(["pistachio", "pistachio nuts", "nuts"], "Small heap of split cream shells showing green pistachio nuts.", [("Food", "food", [ball("core", [0, .05, 0], [.62, .13, .62], "#c8b484")]+scatter(11, .34, .09, one)+scatter(3, .14, .21, lambda i, a, r: {**one(i, a, r), "name": f"t{i}"}, 8))])

# ---------------------------------------------------------------- dishes
def applesauce(t, d):
    a = "#eccb58"
    food = [ball("sauce", [0, .22, 0], [.72, .16, .72], a), ball("m", [.04, .3, -.02], [.42, .14, .42], "#f4d872", blend=.05), spl("swirl", [(.2*(1-i/16)*math.cos(i*.7), .33+i*.004, .2*(1-i/16)*math.sin(i*.7), .03) for i in range(17)], "#f8e694", 0),
            *[ball(f"cin{i}", [x, .362, z], [.035, .03, .035], "#a8642c") for i, (x, z) in enumerate(((.06, .02), (-.08, -.05), (.02, -.1), (-.04, .08)))]]
    spoon = [rod("handle", [.2, .26, 0], [.6, .55, 0], .028, "#c8d0d8", round=.6), ball("scoop", [.19, .26, 0], [.17, .08, .12], "#c8d0d8", rotate=[0, 0, 36])]
    return bowl_of(["apple sauce", "apple puree"], "Blue bowl of smooth golden applesauce with a spoon.", "#3c8cd8", WHITE_, [("Food", "food", food), ("Steel", "steel", spoon)])
def crisps(t, d):
    def one(i, at, r): return grp(f"c{i}", [cyl("d", [0, 0, 0], .15, .032, ("#f6c844", "#ecb430", "#fcd860")[i % 3], round=.3)], at=at, rotate=tumble(r, 40))
    chips = [ball("core", [0, .22, 0], [.66, .22, .66], "#e8ac28")]+scatter(17, .34, .31, one)+scatter(8, .2, .41, lambda i, a, r: {**one(i, a, r), "name": f"u{i}"}, 11)+[grp("fell", [one(99, [0, 0, 0], random.Random(3))], at=[.32, .035, .15])]
    return bowl_of(["potato chips", "chips", "potato crisps"], "Red bowl heaped with thin golden potato chips.", "#d8342c", WHITE_, [("Food", "food", chips)])
def coleslaw(t, d):
    rnd = random.Random(2); cols = ("#f2f4d8", "#c8e49c", "#ff9a2c", "#f8f8e8", "#a85a9a", "#e4eec0")
    sh = [ball("core", [0, .22, 0], [.68, .24, .68], "#e8ecc8")]
    for i in range(60):
        q = math.sqrt((i+.4)/60); p = pol(.33*q, i*137.5, .37-.09*q*q+rnd.uniform(-.02, .02)); a = rnd.uniform(0, math.tau); l = .09
        sh.append(spl(f"s{i}", [(p[0]-l*math.cos(a), p[1]-.02, p[2]-l*math.sin(a), .022), (p[0], p[1]+.03, p[2], .024), (p[0]+l*math.cos(a), p[1]-.02, p[2]+l*math.sin(a), .022)], cols[i % 6], 0))
    return bowl_of(["cole slaw", "slaw", "cabbage salad"], "Green bowl of coleslaw: shredded cabbage and carrot.", "#4ca85c", WHITE_, [("Vegetable", "vegetable", sh)])
def stew(t, d):
    bits = [cyl("base", [0, .15, 0], .28, .1, "#9a4a1c", round=.4)]
    def one(i, at, r):
        k = i % 4
        if k == 0: return cyl(f"car{i}", at, .065, .06, "#ff8a1f", round=.2, rotate=tumble(r))
        if k == 1: return box(f"pot{i}", at, [.11, .09, .11], "#f4d478", round=.3, rotate=tumble(r))
        if k == 2: return box(f"beef{i}", at, [.12, .1, .11], "#6a3018", round=.3, rotate=tumble(r))
        return ball(f"pea{i}", at, .075, "#63b83f")
    bits += scatter(20, .30, .23, one)
    spoon = [rod("handle", [.24, .22, 0], [.66, .54, 0], .03, "#c9a26a", round=.6), ball("scoop", [.23, .22, 0], [.19, .09, .14], "#c9a26a", rotate=[0, 0, 36])]
    return bowl_of(["beef stew", "bowl of stew", "casserole soup"], "Brown bowl of chunky stew pieces (beef, carrot, potato, peas) with a wooden spoon; the gravy comes from the socket.",
                   "#8a5a3a", "#e8d4a8", [("Food", "food", bits), ("Wood", "wood", spoon)], sockets={"stew": {"for": "stew", "at": [0, .25, 0], "size": .68}})
def meatloaf(t, d):
    c, gl = "#8a4422", "#c8301c"
    loaf = [box("loaf", [-.14, .27, 0], [.66, .42, .48], c, round=.55), box("cut", [.36, .27, 0], [.4, 1, 1], "#b06c44", mode="sub")]
    top = [ball("glaze", [-.17, .455, 0], [.55, .11, .37], gl), *[ball(f"drip{i}", [x, .4, z], [.08, .15, .05], gl) for i, (x, z) in enumerate(((-.3, .205), (-.05, .215), (-.18, -.21)))]]
    slice_ = [grp("sl", [box("s", [0, 0, 0], [.13, .42, .48], c, round=.4), box("face", [.04, 0, 0], [.07, .34, .40], "#b06c44", round=.4), box("g", [0, .19, 0], [.14, .06, .34], gl, round=.4),
                        *[ball(f"b{i}", [.075, y, z], [.02, .05, .05], col) for i, (y, z, col) in enumerate(((.06, .08, "#ff8a1f"), (-.07, -.05, "#63b83f"), (-.02, .13, "#d8a878"), (.09, -.1, "#63b83f")))]], at=[.34, .17, .02], rotate=[0, 0, -38])]
    return FD(["meat loaf", "minced meat loaf"], "Meatloaf with a red glaze on top and one thick slice cut off, on a plate.", [("Ceramic", "ceramic", plate_(r=.62)), ("Food", "food", loaf+top+slice_)])
def casserole(t, d):
    dish, gold = "#2f8a9a", "#eeb43c"
    pot = [box("dish", [0, .2, 0], [1.1, .36, .72], dish, round=.2), box("in", [0, .34, 0], [.96, .36, .58], dish, mode="sub", round=.1), grp("handle", [box("h", [.62, .3, 0], [.18, .07, .3], dish, round=.4)], mirror="x"), box("band", [0, .34, 0], [1.14, .05, .76], "#e8f0f0", round=.2), box("bandin", [0, .34, 0], [.96, .2, .58], dish, mode="sub")]
    food = [box("fill", [0, .25, 0], [.97, .22, .59], "#e09a30"), *[ball(f"b{i}", [-.36+(i % 4)*.24+.03*(i//4), .36, -.17+(i//4)*.17], [.27, .14, .22], gold if i % 3 else "#f8cc58") for i in range(12)],
            *[ball(f"br{i}", [x, .415, z], [.14, .055, .11], "#c4781c") for i, (x, z) in enumerate(((-.3, -.1), (.08, .12), (.33, -.08), (-.08, -.02)))],
            *[ball(f"hb{i}", [x, .43, z], [.06, .03, .045], "#3f9a3c") for i, (x, z) in enumerate(((-.18, .08), (.2, -.14), (.3, .14), (-.36, .1), (.02, -.15)))]]
    return FD(["casserole dish", "bake", "hotpot"], "Teal oven dish of casserole with a bubbly golden browned top.", [("Ceramic", "ceramic", pot), ("Food", "food", food)])

# ---------------------------------------------------------------- baked and sweets
def fudge(t, d):
    c, l = "#6e3a1c", "#96582c"
    def sq(n, at, yaw): return grp(n, [box("b", [0, 0, 0], [.42, .26, .42], c, round=.12), box("top", [0, .13, 0], [.38, .035, .38], l, round=.3), spl("sw", [(-.13, .15, -.07, .025), (-.02, .15, .06, .03), (.1, .15, -.02, .025)], "#b47844", 0),
                                      *[ball(f"n{i}", [x, y, .21], .06, "#d8a868") for i, (x, y) in enumerate(((-.1, 0), (.08, -.05), (.12, .06)))]], at=at, rotate=[0, yaw, 0])
    return FD(["chocolate fudge", "fudge squares"], "Three squares of soft brown fudge stacked on a plate.", [("Ceramic", "ceramic", plate_(r=.62)), ("Chocolate", "chocolate", [sq("a", [-.23, .19, .02], 8), sq("b", [.24, .19, -.04], -12), sq("c", [0, .45, 0], 30)])])
def peppermint(t, d):
    red, w = "#e0242c", "#fdf6f0"
    disc = [cyl("disc", [0, .46, 0], .46, .24, w, axis="z", round=.5)]
    for i in range(8):
        pts = [(q*math.cos(i*math.pi/4+q*2.6), .46+q*math.sin(i*math.pi/4+q*2.6), .112-.02*(q/.4)**3, .03+.045*q) for q in (.05, .14, .23, .32, .39)]
        disc += [spl(f"s{i}", pts, red, 0), spl(f"b{i}", [(x, y, -z, r) for x, y, z, r in pts], red, 0)]
    return FD(["mint", "peppermint candy", "candy cane mint", "mint sweet"], "Round peppermint candy with red and white swirled stripes.", [("Sugar", "sugar", disc+[box("flat", [0, -.5, 0], [2, 1, 2], w, mode="sub")])], scale=30, mount="surface")
def licorice(t, d):
    k, k2 = "#26222a", "#48424e"
    def twist(n, a, b):
        a, b = np.array(a, float), np.array(b, float); out = [rod("core", a, b, .075, k)]
        ax = (b-a)/np.linalg.norm(b-a); u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u)
        for j in range(3):
            out.append(spl(f"s{j}", [(*(a+(b-a)*s+(u*math.cos(s*9+j*2.09)+v*math.sin(s*9+j*2.09))*.062), .04) for s in np.linspace(0, 1, 17)], k2 if j == 0 else k, 0))
        return grp(n, out)
    coil = spl("coil", [((.07+.011*i)*math.cos(i*.55)-.0, .075, (.07+.011*i)*math.sin(i*.55)+.34, .055) for i in range(40)], k, 0)
    return FD(["liquorice", "licorice candy", "black licorice"], "Black licorice: two twisted sticks and a rolled-up wheel.",
              [("Sugar", "sugar", [twist("a", (-.75, .1, -.33), (.7, .1, -.18)), twist("b", (-.5, .25, -.14), (.62, .25, -.36)), coil, rod("j", [0, .1, -.22], [0, .075, .15], .05, k)])])
def gumdrops(t, d):
    cols = ("#e8303c", "#ffb81c", "#3cb44a", "#ff7a1c", "#8a4ad0", "#ff6aa8")
    def drop(n, at, c, tilt=0):
        kids = [lathe("d", [0, .17, 0], [[.17, -.17], [.175, -.08], [.14, .08], [.07, .16], [0, .17]], c)]
        for i in range(16):
            y = (.05, .13, .22, .29)[i % 4]; r = (.172, .158, .128, .085)[i % 4]; p = pol(r, i*67, y); kids.append(ball(f"g{i}", p, .032, "#fff6ec"))
        return grp(n, kids, at=at, rotate=[0, 0, tilt])
    spots = ((-.38, .0, .16), (.02, .0, .26), (.4, .0, .1), (-.22, .0, -.2), (.2, .0, -.2))
    ds = [drop(f"d{i}", list(p), cols[i]) for i, p in enumerate(spots)]+[drop("top", [0, .25, -.05], cols[5])]
    return FD(["gumdrop", "gum drops", "jelly sweets"], "Cluster of dome-shaped coloured gumdrops dusted with sugar.", [("Sugar", "sugar", ds+[cyl("base", [0, .012, .0], .4, .024, "#fff6ec")])], scale=2)
def taffy(t, d):
    def one(n, at, yaw, c, c2):
        kids = [rod("body", [-.2, 0, 0], [.2, 0, 0], .13, c, round=.6), rod("s1", [-.06, 0, 0], [0, 0, 0], .136, c2), rod("s2", [.08, 0, 0], [.14, 0, 0], .136, c2)]
        for s in (-1, 1): kids += [ball(f"knot{s}", [s*.25, 0, 0], [.09, .1, .1], c), *[ball(f"fan{s}{i}", [s*.34, 0, z], [.17, .05, .09], c, rotate=[0, -s*z*350, 0]) for i, z in enumerate((-.06, 0, .06))]]
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    w = "#fff6f2"
    return FD(["salt water taffy", "toffee chew", "candy chews"], "A few wrapped taffy candies with twisted paper ends, in pink, blue, yellow and green.",
              [("Sugar", "sugar", [one("a", [-.3, .13, .2], 20, "#ff86b4", w), one("b", [.34, .13, .16], -35, "#5cc4e8", w), one("c", [.0, .13, -.24], 5, "#ffd23c", w), one("d", [.02, .36, .02], 65, "#8ad860", w)])], scale=2)
def caramel(t, d):
    c, l = "#c8781c", "#e8a040"
    def sq(n, at, yaw): return grp(n, [box("b", [0, 0, 0], [.4, .24, .4], c, round=.2), box("top", [0, .115, 0], [.32, .03, .32], l, round=.4), ball("gl", [-.09, .132, -.08], [.1, .015, .05], "#ffd890")], at=at, rotate=[0, yaw, 0])
    wrapped = [grp("w", [box("b", [0, 0, 0], [.42, .24, .34], "#f4e4b8", round=.3), box("mid", [0, 0, 0], [.14, .25, .35], "#c8781c", round=.3), *[ball(f"e{s}{i}", [s*.28, 0, z], [.18, .06, .1], "#f4e4b8", rotate=[0, -s*z*300, 0]) for s in (-1, 1) for i, z in enumerate((-.07, .07))]], at=[.2, .12, .1], rotate=[0, -25, 0])]
    return FD(["caramels", "toffee", "caramel candy"], "Soft golden caramel squares, one still in its wrapper.", [("Sugar", "sugar", [sq("a", [-.3, .12, .02], 12), sq("b", [.14, .12, -.22], -20), sq("c", [-.1, .35, -.08], 35)]), ("Paper", "paper", wrapped)], scale=2)
def sugar_cubes(t, d):
    w, s = "#fbfbf8", "#dce4ee"
    def cube(n, at, yaw):
        return grp(n, [box("b", [0, 0, 0], [.3, .3, .3], w, round=.08), *[box(f"g{i}", p, [.035, .035, .035], s, rotate=[45, 45, 0]) for i, p in enumerate(([-.07, .15, .05], [.08, .15, -.06], [.02, .03, .15], [-.08, -.07, .15], [.15, .04, -.04], [.15, -.08, .08]))]], at=at, rotate=[0, yaw, 0])
    return FD(["sugar", "sugar lumps", "sugar cube"], "Small stack of white sugar cubes.", [("Sugar", "sugar", [cube("a", [-.33, .15, .02], 8), cube("b", [0, .15, -.02], -6), cube("c", [.33, .15, .03], 14), cube("d", [-.17, .45, 0], -18), cube("e", [.17, .45, -.01], 10), cube("f", [0, .75, 0], 30), cube("g", [.3, .15, .4], 40)])], scale=2)
def cornbread(t, d):
    c, crust = "#f8c83c", "#c4801c"
    def sq(n, at, yaw): return grp(n, [box("b", [0, 0, 0], [.46, .25, .46], c, round=.12), box("top", [0, .13, 0], [.47, .06, .47], crust, round=.4), *[ball(f"h{i}", [x, y, .232], .035, "#d89c20", mode="sub") for i, (x, y) in enumerate(((-.12, .02), (.05, -.05), (.14, .04), (-.02, .05)))],
                                      *[ball(f"k{i}", [x, .158, z], [.06, .03, .06], "#e8a428") for i, (x, z) in enumerate(((-.1, -.08), (.09, .05), (-.04, .12)))]], at=at, rotate=[0, yaw, 0])
    return FD(["corn bread", "maize bread"], "Squares of golden cornbread with browned tops on a plate.", [("Ceramic", "ceramic", plate_(r=.62)), ("Bread", "bread", [sq("a", [-.25, .19, .03], 7), sq("b", [.26, .19, -.04], -10), sq("c", [.0, .46, 0], 32)])])
def fruitcake(t, d):
    c, cr = "#a8601c", "#7a3c10"; cols = ("#d8202c", "#3ca03c", "#ffd23c", "#5a1c30", "#ff8a1c")
    loaf = [box("loaf", [-.16, .28, 0], [.7, .46, .46], cr, round=.15), ball("dome", [-.16, .48, 0], [.72, .22, .46], cr), box("face", [.19, .28, 0], [.04, .42, .41], c)]
    bits = [ball(f"f{i}", [.21, y-.05, z], [.03, .08, .08], cols[i % 5]) for i, (y, z) in enumerate(((.22, -.12), (.25, .08), (.4, -.02), (.44, .13), (.42, -.15), (.18, .0), (.33, .14)))]
    bits += [ball(f"t{i}", [x, .58-.3*(x+.16)**2, z], [.11, .06, .11], cols[i % 3]) for i, (x, z) in enumerate(((-.38, .05), (-.2, -.08), (-.02, .07), (-.28, .1), (.08, -.06)))]
    sl = [grp("sl", [box("s", [0, 0, 0], [.12, .5, .46], cr, round=.2), box("f", [.055, -.01, 0], [.03, .43, .4], c), *[ball(f"b{i}", [.075, y, z], [.03, .085, .085], cols[(i+2) % 5]) for i, (y, z) in enumerate(((-.12, -.1), (-.08, .1), (.05, 0), (.14, -.12), (.12, .12)))]], at=[.38, .27, .03], rotate=[0, 0, 16])]
    return FD(["fruit cake", "christmas cake"], "Brown fruitcake loaf studded with red, green and yellow candied fruit, one slice cut.", [("Ceramic", "ceramic", plate_(r=.66)), ("Bread", "bread", loaf+sl), ("Fruit", "fruit", bits)])
def crackers(t, d):
    c, e = "#f4cc6c", "#d89a3c"
    def one(n, at, rot): return grp(n, [box("b", [0, 0, 0], [.62, .08, .62], c, round=.15), *[box(f"r{i}", p, s, e) for i, (p, s) in enumerate((([0, .035, .3], [.56, .03, .05]), ([0, .035, -.3], [.56, .03, .05]), ([.3, .035, 0], [.05, .03, .56]), ([-.3, .035, 0], [.05, .03, .56])))],
                                     *[cyl(f"h{i}{j}", [x, .04, z], .03, .05, "#a86a20", mode="sub") for i, x in enumerate((-.15, 0, .15)) for j, z in enumerate((-.15, 0, .15))]], at=at, rotate=rot)
    return FD(["cracker", "biscuits", "soda crackers"], "Stack of square golden crackers with little holes, one leaning against it.",
              [("Bread", "bread", [one(f"c{i}", [-.1+.012*(-1)**i, .04+i*.078, 0], [0, (i*7) % 13-6, 0]) for i in range(5)]+[one("lean", [.4, .24, .05], [0, 8, 52])])])
def tortilla(t, d):
    c, s = "#f4dca0", "#b87c34"
    out = []
    for i in range(6):
        x, z = .025*math.sin(i*2.3), .025*math.cos(i*1.7)
        out.append(cyl(f"t{i}", [x, .03+i*.052, z], .5, .056, c if i % 2 else "#ecd08c", round=.4))
    out += [ball(f"sp{i}", [x, .322, z], [w, .02, w*.8], s) for i, (x, z, w) in enumerate(((-.2, -.1, .14), (.15, .2, .11), (.25, -.18, .09), (-.05, .28, .08), (-.3, .18, .07), (.02, -.02, .12), (.08, -.3, .07), (.34, .08, .07)))]
    return FD(["tortillas", "flatbread", "wrap"], "Stack of thin round tortillas with toasted brown spots, on a plate.", [("Ceramic", "ceramic", plate_(r=.62)), ("Bread", "bread", [grp("stack", out, at=[0, .05, 0])])])
def pepperoni(t, d):
    c, dk, fat = "#c4321c", "#8a1c10", "#f0b0a0"
    stick = [rod("stick", [-.75, .2, -.12], [.25, .2, -.12], .19, dk, round=.5), rod("face", [.24, .2, -.12], [.27, .2, -.12], .17, c), ball("end", [-.76, .2, -.12], .1, "#e8d8b0"),
             *[ball(f"f{i}", [.275, .2+y, -.12+z], [.02, .05, .05], fat) for i, (y, z) in enumerate(((.07, .04), (-.05, .08), (-.08, -.06), (.03, -.09)))]]
    def sl(n, at, rot): return grp(n, [cyl("s", [0, 0, 0], .19, .05, c, round=.2), tor("skin", [0, 0, 0], .18, .025, dk), *[ball(f"f{i}", [x, .025, z], [.055, .016, .055], fat) for i, (x, z) in enumerate(((.07, .03), (-.05, .08), (-.08, -.05), (.03, -.09), (0, .0)))]], at=at, rotate=rot)
    return FD(["pepperoni sausage", "salami sausage", "sausage slices"], "Red pepperoni sausage with a few round slices cut off it.", [("Meat", "meat", stick+[sl("a", [.48, .035, -.04], [0, 0, 0]), sl("b", [.34, .075, .2], [0, 50, 8]), sl("c", [.66, .08, .16], [0, 100, -12])])], scale=2)
def flour_sack(t, d):
    c, dk, w = "#dcc394", "#b89a66", "#fbf8f0"
    sack = [box("body", [0, .45, 0], [.78, .9, .52], c, round=.6), ball("belly", [0, .3, 0], [.86, .58, .58], c, blend=.1), lathe("neck", [0, .95, 0], [[.24, -.1], [.14, .02], [.23, .14]], c), ball("mouth", [0, 1.11, 0], [.34, .1, .34], c, mode="sub"),
            box("flat", [0, -.5, 0], [2, 1, 2], c, mode="sub"), grp("seam", [box("s", [.3, .45, .27], [.02, .7, .06], dk, mode="sub")], mode="sub", mirror="x")]
    tie = [tor("string", [0, .965, 0], .155, .03, "#a8542c"), spl("end", [(.1, .96, .11, .026), (.2, .85, .24, .024), (.19, .74, .3, .022)], "#a8542c", 0)]
    ear = [rod("stalk", [0, .28, .295], [0, .66, .3], .022, "#c8901c"), *[ball(f"gr{i}{s}", [s*.052, .44+i*.075, .29], [.07, .12, .05], "#c8901c", rotate=[0, 0, -s*32]) for i in range(3) for s in (-1, 1)], ball("tip", [0, .69, .29], [.06, .12, .05], "#c8901c")]
    flour = [ball("fl", [0, 1.04, 0], [.3, .1, .3], w), ball("spill", [.42, .02, .3], [.34, .1, .26], w), ball("spill2", [.55, .01, .22], [.18, .06, .18], w)]
    return FD(["sack of flour", "flour bag", "flour"], "Tied cloth sack of flour with a wheat ear on the front and a little white flour spilled.", [("Jute", "jute", sack+ear), ("Rope", "rope", tie), ("Food", "food", flour)], mount="ground", setting=("kitchen", "farm"))

# ---------------------------------------------------------------- clothing
CL = ("home", "bedroom")
def hung(aka, about, y, layers, drop=.07): return A_(aka, about, on_hanger(y, drop, layers), mount="wall", setting=CL)
def legs_(c, x0, x1, y0, y1, n="leg", th=.04, **k): return grp(n, [span("l", x0, x1, y0, y1, -th, th, c, round=.15)], mirror="x", **k)
def uniform(t, d):
    c, dk, g = "#2457c0", "#183a86", "#ffc62b"
    body = garment(c, w=.2, top=.54, sleeve=.34)+[box("vee", [0, .55, .06], [.12, .12, .1], c, rotate=[0, 0, 45], mode="sub"), span("belt", -.205, .205, .13, .19, -.052, .052, dk)]
    shirt = [box("shirt", [0, .5, 0], [.1, .08, .06], WHITE_), rod("lapel", [.095, .53, .05], [.012, .39, .05], .022, dk, mirror="x"),
             grp("cuff", [rod("c", [.305, .155, 0], [.34, .12, 0], .072, dk)], mirror="x"), grp("shoulder", [box("s", [.17, .545, 0], [.11, .035, .1], dk, rotate=[0, 0, -12])], mirror="x"), grp("flap", [box("f", [.11, .31, .05], [.1, .035, .02], dk)], mirror="x")]
    brass = [*[cyl(f"b{i}", [0, .34-i*.08, .052], .022, .024, g, axis="z", round=.3) for i in range(4)], cyl("buckle", [0, .16, .058], .035, .02, g, axis="z")]
    cap = [cyl("band", [0, .72, 0], .115, .05, dk), lathe("crown", [0, .775, 0], [[.115, -.03], [.165, .01], [.15, .035], [0, .045]], c), ball("peak", [0, .70, .11], [.2, .03, .13], "#20242c", rotate=[12, 0, 0]), cyl("badge", [0, .735, .115], .028, .02, g, axis="z")]
    return A_(["uniform jacket", "guard uniform", "jacket and cap"], "Plain blue uniform jacket with brass buttons on a hanger, with a matching peaked cap above.", on_hanger(.57, .07, [("Wool", "wool", body+shirt+cap), ("Brass", "brass", brass)]), mount="wall", setting=CL)
def tights(t, d):
    c, dk = "#d8344c", "#a81c34"
    body = [span("seat", -.17, .17, .72, 1.02, -.04, .04, c, round=.25), legs_(c, .02, .15, .1, .8), grp("foot", [ball("f", [.14, .075, 0], [.2, .11, .09], c)], mirror="x")]
    band = [span("waist", -.175, .175, .98, 1.05, -.045, .045, dk, round=.2)]
    return hung(["pantyhose", "leggings", "stockings with a seat"], "Red tights on a hanger: a waistband and two long legs with feet.", 1.09, [("Cotton", "cotton", body+band)], .05)
def stockings(t, d):
    a, b = "#8a4ad0", "#f4d040"
    one = [span("leg", .03, .16, .1, .92, -.035, .035, a, round=.2), ball("foot", [.14, .075, 0], [.21, .11, .085], a)]
    stripes = [span(f"s{i}", .025, .165, y, y+.06, -.042, .042, b, round=.2) for i, y in enumerate((.26, .42, .58, .74))]+[span("top", .02, .17, .88, .96, -.045, .045, "#5a2a98", round=.2)]
    return hung(["long socks", "stocking", "striped stockings"], "Pair of long purple stockings with yellow stripes hanging from a hanger.", .99,
                [("Cotton", "cotton", [grp("pair", one+stripes, mirror="x")]+[span("clip", -.12, .12, .935, .975, -.012, .012, a)])], .05)
def blouse(t, d):
    c, k = "#ff8ab4", "#fff4f8"
    body = [lathe("body", [0, .25, 0], [[.23, -.25], [.175, -.05], [.2, .28]], c), box("fb", [0, .3, .22], [.7, .8, .3], c, mode="sub"), box("bk", [0, .3, -.22], [.7, .8, .3], c, mode="sub"),
            grp("puff", [ball("p", [.22, .46, 0], [.2, .19, .14], c)], mirror="x"), grp("arm", [rod("a", [.25, .43, 0], [.34, .24, 0], .055, c)], mirror="x"), box("neck", [0, .56, 0], [.12, .1, .3], c, rotate=[0, 0, 45], mode="sub")]
    trim = [grp("collar", [ball("c", [.08, .505, .07], [.15, .09, .035], k, rotate=[0, 0, -28])], mirror="x"), grp("cuff", [rod("c", [.33, .26, 0], [.355, .215, 0], .062, k)], mirror="x"),
            span("placket", -.022, .022, .02, .46, .06, .078, k), *[cyl(f"b{i}", [0, .4-i*.09, .08], .017, .015, "#c83c74", axis="z") for i in range(4)]]
    return hung(["ladies shirt", "womens shirt", "top"], "Pink blouse on a hanger with puffed sleeves, a white round collar, cuffs and buttons.", .55, [("Cotton", "cotton", body+trim)])
def jumpsuit(t, d):
    c, dk = "#ff8a1f", "#c85a08"
    body = garment(c, w=.17, top=1.1, sleeve=.34)
    body = [span("torso", -.17, .17, .6, 1.12, -.045, .045, c, round=.2), grp("arm", [rod("a", [.13, 1.04, 0], [.3, .66, 0], .062, c, round=.2)], mirror="x"), legs_(c, .012, .17, .05, .68, th=.045), box("vee", [0, 1.13, .05], [.11, .11, .1], c, rotate=[0, 0, 45], mode="sub")]
    trim = [span("zip", -.012, .012, .66, 1.07, .035, .055, "#d8dee4"), span("belt", -.175, .175, .66, .73, -.052, .052, dk, round=.15), grp("collar", [box("c", [.085, 1.11, .035], [.12, .05, .05], dk, rotate=[0, 0, -30])], mirror="x"),
            grp("pk", [span("p", .045, .13, .87, .97, .035, .055, dk, round=.2)], mirror="x"), grp("cuff", [span("c", .008, .175, .05, .1, -.05, .05, dk)], mirror="x"), grp("hand", [rod("h", [.285, .695, 0], [.31, .645, 0], .068, dk)], mirror="x")]
    return hung(["boiler suit", "coveralls", "one piece suit"], "Orange one-piece jumpsuit on a hanger with a front zip, belt, collar and pockets.", 1.14, [("Cotton", "cotton", body+trim)])
def snowsuit(t, d):
    c, dk, fur = "#e8343c", "#2a3a8a", "#f8f4ec"
    body = [span("torso", -.21, .21, .42, .9, -.09, .09, c, round=.6), grp("arm", [rod("a", [.15, .82, 0], [.36, .52, 0], .095, c, round=.7)], mirror="x"), legs_(c, .015, .2, .06, .52, th=.085), ball("hood", [0, .99, -.035], [.34, .32, .22], c), ball("face", [0, .985, .08], [.2, .2, .14], dk, mode="sub")]
    trim = [tor("furr", [0, .985, .068], .115, .036, fur, "z"), span("zip", -.012, .012, .47, .88, .07, .1, "#d8dee4"), span("belt", -.215, .215, .5, .55, -.098, .098, dk, round=.4),
            grp("cuff", [rod("c", [.34, .55, 0], [.38, .49, 0], .085, dk, round=.3)], mirror="x"), grp("boot", [span("b", .012, .205, .03, .12, -.095, .095, dk, round=.4)], mirror="x"), *[span(f"q{i}", -.212, .212, y, y+.014, -.093, .093, "#b81c28", round=.1) for i, y in enumerate((.64, .76))]]
    return hung(["snow suit", "ski suit", "winter suit"], "Puffy red snowsuit on a hanger with a fur-edged hood, a zip and blue cuffs.", 1.13, [("Synthetic", "synthetic", body+trim)])
def nightgown(t, d):
    c, k = "#a8d4f8", "#ffffff"
    body = [lathe("gown", [0, .48, 0], [[.33, -.48], [.19, .1], [.15, .28], [.19, .48]], c), box("fb", [0, .5, .34], [1, 1.2, .52], c, mode="sub"), box("bk", [0, .5, -.34], [1, 1.2, .52], c, mode="sub"),
            grp("arm", [rod("a", [.16, .9, 0], [.3, .62, 0], .055, c)], mirror="x"), box("neck", [0, .99, 0], [.14, .14, .3], c, rotate=[0, 0, 45], mode="sub")]
    trim = [grp("frill", [ball(f"f{i}", [-.3+i*.1, .025, 0], [.13, .08, .17], k) for i in range(7)]), grp("cuff", [rod("c", [.29, .645, 0], [.32, .59, 0], .068, k)], mirror="x"),
            span("yoke", -.16, .16, .78, .82, -.085, .085, k, round=.2), grp("bow", [ball("l", [.04, .78, .09], [.08, .045, .03], "#ff7fb0", rotate=[0, 0, 20])], mirror="x"), ball("knot", [0, .78, .095], .032, "#ff7fb0"),
            *[star_(f"st{i}", [x, y, .086], .032, .014, .016, "#ffd23c") for i, (x, y) in enumerate(((-.1, .55), (.08, .42), (-.05, .26), (.13, .2), (.06, .65), (-.14, .14)))]]
    return hung(["nightie", "night dress", "sleeping gown"], "Long light blue nightgown on a hanger with little yellow stars, a pink bow and a white frill hem.", .93, [("Cotton", "cotton", body+trim)])
def jersey(t, d):
    c, w = "#2f9a4a", "#f8f8f4"
    body = garment(c, w=.21, top=.56, sleeve=.14)+[cyl("neck", [0, .575, 0], .085, .2, c, axis="z", mode="sub")]
    trim = [*[span(f"s{i}", -.216, .216, y, y+.055, -.052, .052, w, round=.2) for i, y in enumerate((.1, .22, .34))], tor("collar", [0, .575, .03], .095, .022, w, "z", 180, 360, 12),
            grp("cuff", [rod("c", [.31, .37, 0], [.34, .335, 0], .072, w)], mirror="x")]
    return hung(["sports shirt", "team shirt", "football shirt"], "Green sports jersey on a hanger with three white stripes, short sleeves and white collar and cuffs.", .57, [("Cotton", "cotton", body+trim)])
def suspenders(t, d):
    c, k = "#d8342c", "#24303c"
    st = [grp("strap", [rod("s", [.13, .98, 0], [.13, .14, 0], .035, c)], mirror="x"), span("cross", -.13, .13, .62, .7, -.025, .025, c, round=.3), rod("x1", [-.13, .97, -.012], [.13, .66, -.012], .028, c)]
    st += [rod("x2", [.13, .97, -.012], [-.13, .66, -.012], .028, c), span("waist", -.16, .16, .14, .19, -.022, .022, k)]
    clips = [grp("clip", [box("a", [.13, .12, 0], [.09, .12, .055], "#c8d0d8", round=.2), box("t", [.13, .055, 0], [.06, .05, .04], "#c8d0d8"), box("adj", [.13, .42, .01], [.1, .075, .06], "#c8d0d8", round=.2)], mirror="x")]
    return hung(["braces", "trouser braces"], "Red suspenders with metal clips, hanging from a hanger.", 1.03, [("Cotton", "cotton", st), ("Clips", "steel", clips)], .06)
def spacesuit(t, d):
    w, g, o, visor = "#f2f4f6", "#aab4be", "#ff8a1f", "#23345a"
    stand_ = [cyl("base", [0, .03, -.05], .42, .06, "#5a636e", round=.2), rod("pole", [0, .05, -.2], [0, 1.2, -.2], .04, "#5a636e"), rod("arm", [0, 1.1, -.2], [0, 1.1, -.08], .035, "#5a636e")]
    suit = [ball("chest", [0, 1.08, 0], [.52, .52, .36], w), lathe("hips", [0, .78, 0], [[.17, -.12], [.2, .0], [.18, .14]], w), grp("leg", [rod("l", [.11, .78, 0], [.15, .16, 0], .1, w, round=.3), ball("boot", [.16, .11, .05], [.22, .15, .3], g)], mirror="x"),
            grp("arm", [rod("u", [.23, 1.2, 0], [.42, .9, 0], .09, w), rod("f", [.42, .9, 0], [.46, .66, .06], .08, w), ball("el", [.42, .9, 0], .18, w), ball("glove", [.47, .6, .07], [.14, .17, .13], g)], mirror="x"),
            ball("helmet", [0, 1.48, 0], [.46, .44, .44], w), box("pack", [0, 1.08, -.2], [.4, .52, .2], g, round=.3)]
    trim = [tor("neck", [0, 1.29, 0], .17, .035, o), grp("cuff", [tor("c", [.455, .69, .05], .08, .028, o), tor("k", [.13, .46, 0], .1, .025, o), tor("a", [.15, .2, 0], .105, .03, g)], mirror="x"), tor("waist", [0, .84, 0], .195, .03, o),
            box("panel", [0, 1.04, .175], [.24, .18, .07], g, round=.3), *[ball(f"knob{i}", [x, 1.06, .215], .05, col) for i, (x, col) in enumerate(((-.06, "#e8343c"), (.01, "#2fbf5a"), (.07, "#ffd23c")))],
            spl("hose", [(.09, .98, .19, .025), (.2, .86, .2, .025), (.19, .9, .02, .025)], g, 0)]
    glass = [ball("visor", [0, 1.48, .09], [.36, .3, .3], visor), ball("glint", [-.08, 1.54, .235], [.08, .05, .025], "#9ac8f0", rotate=[0, 0, 30])]
    return A_(["space suit", "astronaut suit"], "Empty white spacesuit on a stand: helmet with a dark visor, backpack, chest buttons, gloves and boots.",
              [("Synthetic", "synthetic", suit+trim), ("Clear_glass", "clear_glass", glass), ("Steel", "steel", stand_)], setting=("home",))
def wstand(top, r=.035): return [cyl("foot", [0, .03, 0], .24, .06, "#8a5a32", round=.2), cyl("pole", [0, top/2, 0], r, top, "#8a5a32")]
def veil(t, d):
    w, p = "#fbfcff", "#ffb4d0"
    cloth = [grp("v", [lathe("o", [0, .7, -.02], [[.42, -.5], [.33, -.15], [.22, .25], [.19, .38], [.1, .47], [0, .49]], w), lathe("i", [0, .67, -.02], [[.39, -.52], [.3, -.15], [.19, .24], [.16, .36], [.08, .44], [0, .46]], w, mode="sub"),
                       box("open", [0, .65, .27], [1, 1.04, .5], w, mode="sub")])]
    cloth += [ball(f"hem{i}", [.41*math.sin(a), .215, -.02+.41*math.cos(a)], .065, w) for i, a in enumerate(np.linspace(math.radians(89), math.radians(271), 13))]
    crown = [tor("band", [0, 1.075, -.02], .15, .028, p), *[ball(f"fl{i}", pol(.15, i*45, 1.09), .08, p if i % 2 else "#ffffff") for i in range(8)]]
    crown = [grp("c", crown, at=[0, 0, 0])]
    stand_ = wstand(.98)+[ball("head", [0, .99, -.02], [.28, .22, .28], "#e9dccb")]
    return A_(["bridal veil", "wedding veil"], "White wedding veil with a ring of little flowers, shown on a wooden stand.", [("Silk", "silk", cloth), ("Flower", "flower", crown), ("Wood", "wood", stand_)], setting=CL)
def bonnet(t, d):
    c, k = "#ffd23c", "#ff7fb0"
    hat_ = [grp("cap", [ball("o", [0, .86, -.03], [.46, .46, .44], c), ball("i", [0, .85, .03], [.38, .38, .42], c, mode="sub"), box("front", [0, .85, .4], [1, 1, .5], c, mode="sub")]),
            grp("brim", [cyl("o", [0, 0, 0], .29, .08, c, axis="z", round=.3), cyl("i", [0, 0, 0], .2, .3, c, axis="z", mode="sub"), box("chin", [0, -.3, 0], [.8, .3, .4], c, mode="sub")], at=[0, .86, .15]),
            *[ball(f"fr{i}", [.265*math.cos(a), .86+.265*math.sin(a), .19], .07, "#ffffff") for i, a in enumerate(np.linspace(math.radians(-20), math.radians(200), 14))]]
    ties = [grp("tie", [spl("t", [(.22, .76, .13, .035), (.14, .62, .19, .032), (.04, .57, .2, .03)], k, 0), spl("tail", [(.04, .57, .2, .03), (.12, .38, .2, .04)], k, 0), ball("loop", [.1, .59, .21], [.15, .08, .045], k, rotate=[0, 0, 18])], mirror="x"), ball("knot", [0, .57, .22], .08, k),
            tor("ribbon", [0, .86, .05], .22, .03, k, "z", 10, 170, 14)]
    stand_ = wstand(.82)+[ball("head", [0, .82, -.04], [.3, .3, .3], "#e9dccb"), rod("top", [0, .8, -.05], [0, 1.065, -.05], .03, "#e9dccb")]
    return A_(["baby bonnet", "sun bonnet"], "Yellow bonnet with a frilled brim and pink ribbon tied in a bow, on a wooden stand.", [("Cotton", "cotton", hat_+ties), ("Wood", "wood", stand_)], setting=CL)
def bandanna(t, d):
    c, w = "#d8242c", "#ffffff"
    cloth = [convex("tri", [(-.55, .9), (.55, .9), (0, .3)], .05, c), spl("top", [(-.55, .9, 0, .05), (0, .87, .01, .06), (.55, .9, 0, .05)], c, .01),
             grp("tie", [spl("a", [(.53, .9, 0, .05), (.68, .97, 0, .03)], c, .01), spl("b", [(.53, .9, 0, .045), (.66, .82, 0, .025)], c, .01)], mirror="x")]
    dots = [cyl(f"d{i}", [x, y, 0], .028, .07, w, axis="z") for i, (x, y) in enumerate(((-.3, .8), (-.1, .8), (.1, .8), (.3, .8), (-.2, .68), (0, .68), (.2, .68), (-.1, .56), (.1, .56), (0, .44)))]
    stand_ = wstand(.9)+[rod("bar", [-.56, .9, -.04], [.56, .9, -.04], .028, "#8a5a32")]
    return A_(["bandana", "neckerchief", "kerchief"], "Red triangular bandanna with white dots, draped on a little wooden rail.", [("Cotton", "cotton", cloth+dots), ("Wood", "wood", stand_)], setting=CL)
def handkerchief(t, d):
    c, k = "#f8f8fc", "#4a90d8"
    sq = [box("s", [0, .025, 0], [1.0, .05, 1.0], c, round=.1), grp("fold", [box("f", [-.19, .065, -.19], [.6, .04, .6], "#eef0f8", round=.1)]), ball("lift", [.05, .085, .05], [.2, .05, .2], c)]
    edge = [box(f"e{i}", p, s, k) for i, (p, s) in enumerate((([0, .052, .42], [.9, .022, .045]), ([0, .052, -.42], [.9, .022, .045]), ([.42, .052, 0], [.045, .022, .9]), ([-.42, .052, 0], [.045, .022, .9]),
            ([-.19, .086, .06], [.5, .02, .035]), ([.06, .086, -.19], [.035, .02, .5])))]
    mono = [ball(f"p{i}", [.24+.06*math.cos(i*1.257), .055, .24+.06*math.sin(i*1.257)], [.075, .03, .075], "#ff7fb0") for i in range(5)]+[ball("m", [.24, .06, .24], .045, "#ffd23c")]
    return A_(["hanky", "hankie", "pocket square"], "Folded white handkerchief with a blue border line and a little embroidered flower in one corner.", [("Cotton", "cotton", sq+edge+mono)], mount="surface", setting=CL)
def moustache(t, d):
    h = "#4a2a14"
    card = [box("card", [0, .35, -.03], [1.1, .7, .05], "#f4ead0", round=.1), box("foot", [0, .025, -.03], [.6, .05, .25], "#c8b088", round=.2)]
    m = [grp("half", [spl("m", [(.02, .38, .03, .09), (.15, .39, .035, .105), (.3, .31, .03, .07), (.42, .33, .025, .04), (.46, .43, .022, .025)], h, .01)], mirror="x"),
         *[spl(f"l{i}", [(.06+.08*i, .43-.025*i, .11-.01*i, .022), (.13+.08*i, .35-.025*i, .1-.01*i, .022)], "#6e4422", 0, mirror="x") for i in range(3)]]
    return A_(["mustache", "fake moustache", "false moustache", "whiskers"], "Curly brown false moustache mounted on a small stand-up card.", [("Paper", "paper", card), ("Hair", "hair", m)], mount="surface", setting=CL, scale=1)
def locket(t, d):
    g, dg = "#f4c234", "#c8901c"
    def heart(n, grow, z, depth, c): return grp(n, [cyl("l", [-.105, .06, 0], .14+grow, depth, c, axis="z", round=.3), cyl("r", [.105, .06, 0], .14+grow, depth, c, axis="z", round=.3), box("v", [0, -.045, 0], [.21+grow*1.4, .21+grow*1.4, depth], c, rotate=[0, 0, 45], round=.1)], at=[0, .4, z])
    body = [heart("back", 0, 0, .12, g), heart("rim", -.035, .055, .03, dg), heart("face", -.055, .07, .035, g), ball("gem", [0, .43, .095], [.09, .09, .05], "#e0245c"), tor("bail", [0, .625, 0], .048, .022, g, "z")]
    chain = [tor(f"c{i}", [s*x, y, 0], .045, .016, g, "z", 0, 360, 10) for i, (s, x, y) in enumerate([(s, x, y) for s in (-1, 1) for x, y in ((.055, .7), (.11, .76), (.16, .825), (.195, .9), (.215, .98))])]
    stand_ = [cyl("foot", [0, .035, -.05], .24, .07, "#6a3a22", round=.2), rod("pole", [0, .05, -.1], [0, 1.0, -.1], .03, "#6a3a22"), rod("bar", [-.25, 1.02, -.02], [.25, 1.02, -.02], .032, "#6a3a22"), rod("n", [0, 1.0, -.1], [0, 1.02, -.02], .03, "#6a3a22")]
    return A_(["heart locket", "necklace", "pendant"], "Gold heart locket with a red stone on a chain, hanging from a small wooden stand.", [("Gold", "gold", body+chain), ("Wood", "wood", stand_)], mount="surface", setting=CL, scale=3)
def barrette(t, d):
    c, k = "#ff5a9a", "#ffd23c"
    bar = [ball("top", [0, .14, 0], [1.3, .18, .36], c), rod("clip", [-.55, .05, 0], [.55, .05, 0], .04, "#c8d0d8"),
           *[rod(f"end{i}", [x, .05, 0], [x, .13, 0], .045, "#c8d0d8") for i, x in enumerate((-.52, .52))]]
    flower = [*[ball(f"p{i}", [-.18+.11*math.cos(i*1.257), .23, .11*math.sin(i*1.257)], [.14, .07, .14], "#ffffff") for i in range(5)], ball("m", [-.18, .25, 0], .09, k),
              *[ball(f"d{i}", [x, .225, z], [.09, .05, .09], k) for i, (x, z) in enumerate(((.13, .03), (.3, -.04), (.45, .02), (-.45, .0)))]]
    return A_(["hair clip", "hair slide", "hairclip"], "Pink hair barrette with a white flower and yellow dots on a silver clip.", [("Plastic", "plastic", [bar[0]]+flower), ("Steel", "steel", bar[1:])], mount="surface", setting=CL, scale=2)

FOODS = dict(peas=.12, applesauce=.14, fudge=.18, peppermint=.75, crisps=.22, meatloaf=.3, cranberries=.09, licorice=.18, gumdrops=.14, coleslaw=.18, cornbread=.2, pecans=.11, taffy=.2, casserole=.38, cantaloupe=.24,
             fruitcake=.28, pistachios=.09, blackberry=.36, chestnut=.12, sprouts=.12, asparagus=.24, crackers=.1, pepperoni=.44, stew=.18, sugar_cubes=.1, flour_sack=.45, caramel=.12, ginger=.14, almonds=.09, tortilla=.24)
WEAR = dict(uniform=.95, tights=.95, spacesuit=1.8, blouse=.75, moustache=.12, snowsuit=1.15, jumpsuit=1.5, nightgown=1.2, bandanna=.6, stockings=.85, veil=.9, jersey=.75, locket=.36, barrette=.17, bonnet=.45, suspenders=.95, handkerchief=.3)
T35 = {**{n: ("food", d, globals()[n]) for n, d in FOODS.items()}, **{n: ("clothing", d, globals()[n]) for n, d in WEAR.items()}}
if __name__ == "__main__": run(T35)
