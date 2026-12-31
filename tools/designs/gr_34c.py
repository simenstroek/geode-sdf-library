"""Grow sheet 34, rows 5 and 6: cakes and desserts, plus the repair of beef_jerky."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32c import heap, put
import numpy as np
OUT.clear()

SURF = {"mount": "surface", "setting": ["kitchen"]}
PLATE, CREAM, RED, LEAF = "#eee8df", "#fbf4e4", "#c8232c", "#5c8f33"


def at_(r, deg, y): return P(r*cs(deg), y, r*sn(deg))


def plate(R, c=PLATE, n="plate"):
    # 1.5 cm high, raised lip; its flat top is at y = .010
    return grp(n, [lathe("body", [0, 0, 0], [[R*.66, 0], [R*.72, .004], [R*.93, .009], [R, .0135], [R*.985, .016]], c),
                   lathe("well", [0, 0, 0], [[R*.80, .010], [R*.90, .018]], c, mode="sub")])


def disc(n, y0, y1, R, c, soft=.004):
    s = min(soft, (y1-y0)*.45)
    return lathe(n, [0, 0, 0], [[R-s, y0], [R, y0+s], [R, y1-s], [R-s, y1]], c)


def blobs(n, R, y, c, count, rng, d=.016, h=.010, drip=.35):
    """Uneven edge of a cream layer: soft lumps round the rim, some sagging."""
    out = []
    for i in range(count):
        a = 360*i/count+rng.uniform(-6, 6); s = rng.uniform(.75, 1.2); sag = rng.random() < drip
        out.append(ball(f"{n}{i}", at_(R-d*.33, a, y-(h*.45 if sag else 0)), [d*s, h*(1.55 if sag else 1)*s, d*s], c, blend=.004))
    return out


def wedge(a0, a1, y0, y1, c, R=.4):
    """Cutter for a missing slice: angles in degrees from +x toward +z."""
    am = (a0+a1)/2
    pts = [(0, 0), (R*cs(a0), R*sn(a0)), (R*cs(am), R*sn(am)), (R*cs(a1), R*sn(a1))]
    return poly("slice", pts, -y1, -y0, c, rotate=[90, 0, 0], mode="sub")


def swirl(n, at, d, h, c, flutes=7, twist=65, turn=0, bend=0):
    """Piped star-nozzle dollop: a pointed drop with twisted grooves."""
    r = d/2
    body = lathe("drop", [0, 0, 0], [[r*.80, 0], [r, h*.20], [r*.78, h*.45], [r*.40, h*.70], [r*.14, h*.90], [r*.05, h]], c)
    cuts = []
    for i in range(flutes):
        a = turn+360*i/flutes
        p0, p1, p2 = at_(r*1.08, a, h*.02), at_(r*.86, a+twist*.5, h*.46), at_(r*.26, a+twist, h*.93)
        for j, (u, v) in enumerate(((p0, p1), (p1, p2))):
            cuts.append(rod(f"flute{i}_{j}", u, v, r*(.13 if j == 0 else .09), c, round_=1, mode="sub", blend=r*.16))
    kids = [body, *cuts]
    if bend: kids.append(rod("curl", [0, h*.9, 0], [bend, h*1.04, 0], r*.07, c, round_=1, blend=r*.1))
    return grp(n, kids, at=P(*at))


def straw_body(h, c="#cf2a2c"):
    w = h*.40
    return lathe("berry", [0, 0, 0], [[w*.45, 0], [w*.92, h*.14], [w, h*.32], [w*.72, h*.65], [w*.30, h*.90], [w*.08, h]], c)


def strawberry(n, at, h=.036, rot=(0, 0, 0), crown=True):
    kids = [straw_body(h)]
    if crown:
        kids += [grp(f"sepal{i}", [ball("leaf", [h*.20, 0, 0], [h*.46, h*.10, h*.17], LEAF)], at=[0, 0, 0], rotate=[0, -i*60-15, 14]) for i in range(6)]
        kids.append(rod("stalk", [0, 0, 0], [0, -h*.18, 0], h*.055, LEAF, round_=.5))
    return grp(n, kids, at=P(*at), rotate=list(rot))


def half_straw(n, at, h, rot):
    """Halved strawberry, cut face toward local +z, pale heart. Stands tip up at local +y."""
    return grp(n, [straw_body(h), bx("cut", -h, h, -h, 2*h, 0, h, "#ee7d72", mode="sub"),
                   ball("heart", [0, h*.40, -.0004], [h*.34, h*.60, h*.07], "#f8cdc0"),
                   ball("core", [0, h*.36, .0006], [h*.12, h*.34, h*.07], "#fbe9dc")], at=P(*at), rotate=list(rot))


def raspberry(n, at, d, c="#c22246"):
    s = d*.36
    return grp(n, [ball("core", [0, 0, 0], d*.78, c),
                   *[ball(f"low{i}", at_(d*.34, i*51.4, -d*.06), s, c, blend=d*.03) for i in range(7)],
                   *[ball(f"high{i}", at_(d*.22, i*72+20, d*.25), s, c, blend=d*.03) for i in range(5)],
                   ball("top", [0, d*.38, 0], s*.9, c, blend=d*.03),
                   ball("hole", [0, d*.55, 0], d*.2, "#8c1531", mode="sub", blend=d*.04)], at=P(*at))


def blueberry(n, at, d, tip=(0, 0)):
    return grp(n, [ball("skin", [0, 0, 0], d, "#39406b"), ball("dimple", [0, d*.54, 0], d*.30, "#242845", mode="sub", blend=d*.05)], at=P(*at), rotate=[tip[0], 0, tip[1]])


def cherry(n, at, d, c="#b8141f", stem=True, lean=0, az=0):
    kids = [ball("fruit", [0, 0, 0], [d, d*.92, d], c), ball("dimple", [0, d*.55, 0], d*.30, "#8a0d17", mode="sub", blend=d*.1)]
    if stem:
        kids.append(bent("stem", [(0, d*.32, 0), (d*.10, d*1.05, 0), (d*.55+lean, d*1.62, 0)], .0016, "#8a4a2a", f=d*.6, seg=3))
    return grp(n, kids, at=P(*at), rotate=[0, -az, 0])


@piece("strawberry_shortcake")
def strawberry_shortcake():
    # cake 17 cm across and 11 cm high on a 25 cm plate
    rng = random.Random(3); S1, S2 = "#e9b95f", "#cd8a37"
    sponge = []
    for k, (y0, y1) in enumerate(((.009, .040), (.060, .091))):
        sponge += [disc(f"sponge{k}", y0, y1, .083, S1, .010), disc(f"crust{k}", y1-.0035, y1+.0006, .0815, S2, .002)]
    cream = [disc("fill", .038, .062, .074, CREAM), *blobs("lump", .079, .044, CREAM, 17, rng, .022, .011),
             disc("top", .089, .100, .078, CREAM), *blobs("edge", .081, .093, CREAM, 19, rng, .019, .009, .4)]
    cream += [swirl(f"rosette{i}", at_(.058, i*36+8, .097), .032, .024, CREAM, turn=i*11) for i in range(10)]
    fruit = []
    # sliced strawberries standing out of the middle: points down and outward
    for i in range(11):
        a = i*360/11+12+rng.uniform(-4, 4)
        fruit.append(grp(f"slice{i}", [grp("s", [half_straw("half", [0, 0, 0], .031, [0, 0, 0])], at=[.0795, .0635, 0], rotate=[0, 90, 180])], rotate=[0, -a, 0]))
    fruit += [half_straw("top0", [-.022, .098, .010], .044, [-12, -20, 14]), half_straw("top1", [.004, .098, -.022], .046, [-16, 10, -6]),
              half_straw("top2", [.030, .098, .004], .042, [-14, 45, -20]), strawberry("top3", [.004, .116, .016], .036, [196, 20, 8], crown=False),
              ball("heap", [.002, .102, .004], [.052, .022, .048], "#a81c24")]
    fruit += [half_straw("plate_berry", [.108, .020, .012], .050, [-62, 40, -25]),
              grp("plate_leaves", [ball("leaf", [.010, 0, 0], [.028, .005, .011], LEAF, repeat=rad(5, .006))], at=[.110, .014, .016], rotate=[0, 0, 8])]
    return "Strawberry shortcake: two sponges, cream and sliced berries between, cream rosettes and berries on top", [
        layer("Porcelain", "porcelain", [plate(.135)]), layer("Bread", "bread", sponge, rough=.75), layer("Sugar_cream", "sugar", cream, rough=.55), layer("Fruit", "fruit", fruit, rough=.35)], SURF


@piece("carrot_cake")
def carrot_cake():
    # cake 22 cm across, 9 cm high on a 29 cm plate; naked sides, ten sugar carrots
    rng = random.Random(8); SP, SD = "#b06a2e", "#8e4f22"
    sponge = [disc("base", .009, .040, .108, SP, .009), disc("mid", .052, .080, .107, SP, .007)]
    sponge += [ball(f"crumb{i}", at_(.1055, i*360/15+rng.uniform(-5, 5), rng.uniform(.017, .033) if i % 2 else rng.uniform(.058, .072)), [.012, .009, .012], SD, blend=.003) for i in range(15)]
    cream = [disc("fill", .038, .055, .110, "#fbeac2", .006), *blobs("lump", .1105, .046, "#fbeac2", 18, rng, .022, .011, .25),
             disc("frost", .078, .095, .111, "#fdf0d0", .008), *blobs("edge", .1105, .084, "#fdf0d0", 20, rng, .024, .011, .35),
             torus("knife", [0, .0952, 0], .024, .0030, "#fdf0d0", blend=.005)]
    orange, green = [], []
    for i in range(10):
        a = i*36+4
        orange.append(grp(f"carrot{i}", [rod("body", [.074, .1005, 0], [.050, .1000, 0], .0088, "#ee7a1c", round_=1),
                                         rod("tip", [.052, .0995, 0], [.036, .0975, 0], .0046, "#ee7a1c", round_=1, blend=.008),
                                         rod("ring", [.062, .1098, -.006], [.062, .1098, .006], .0009, "#c95f10", round_=1, mode="sub")], rotate=[0, -a, 0]))
        green.append(grp(f"top{i}", [rod(f"sprig{j}", [.078, .100, 0], [.078+.017*cs(t), .101, .017*sn(t)], .0022, "#4f8a2c", round_=1) for j, t in enumerate((-42, 0, 42))], rotate=[0, -a, 0]))
    return "Whole carrot cake: two spiced sponges, cream cheese filling and frosting, ten little sugar carrots", [
        layer("Porcelain", "porcelain", [plate(.145)]), layer("Bread", "bread", sponge, rough=.85), layer("Sugar_frosting", "sugar", cream, rough=.55),
        layer("Sugar_carrot", "sugar", orange, rough=.45), layer("Sugar_green", "sugar", green, rough=.6)], SURF


@piece("red_velvet_cake")
def red_velvet_cake():
    # cake 22 cm across, 13 cm high, one slice gone: four red sponges, three white fillings
    rng = random.Random(9); SP, W = "#8e1421", "#f8efe0"; a0, a1 = 22, 82
    sponge, cream = [], []
    y = .0095
    for k in range(4):
        sponge.append(grp(f"sponge{k}", [disc("d", y, y+.022, .108, SP, .004), wedge(a0, a1, 0, .3, "#a51c2a")]))
        if k < 3: cream.append(grp(f"fill{k}", [disc("d", y+.0215, y+.0325, .1094, W, .004), wedge(a0, a1, 0, .3, W)]))
        y += .032
    top = y-.010
    sponge.append(grp("crumb_top", [disc("d", top-.001, top+.0045, .103, "#98151f", .003),
                                    *[ball(f"c{i}", at_(rng.uniform(.01, .085), a1+8+i*(360-(a1-a0)-16)/17, top+.0042), [.015, .0062, .012], "#a81b28", blend=.003) for i in range(18)],
                                    wedge(a0, a1, 0, .3, "#a51c2a")]))
    for i in range(30):
        a = i*12+3
        if a0-4 < a < a1+4: continue
        cream.append(swirl(f"pipe{i}", at_(.0985, a, top), .022, .016, W, flutes=5, turn=i*17))
    return "Red velvet cake with a slice gone: four red sponges, three white fillings, piped rim", [
        layer("Porcelain", "porcelain", [plate(.145)]), layer("Bread", "bread", sponge, rough=.85), layer("Sugar_frosting", "sugar", cream, rough=.55)], SURF


@piece("ice_cream_cake")
def ice_cream_cake():
    # frozen cake 21 cm across, 11 cm high, one slice gone
    rng = random.Random(12); PINK, W, CR = "#ffacc6", "#fdf4e2", "#9a6438"; a0, a1 = 20, 86
    def tier(n, y0, y1, r, c, face=None): return grp(n, [disc("d", y0, y1, r, c, .0025), wedge(a0, a1, 0, .3, face or c)])
    biscuit = [tier("crust", .0095, .026, .105, CR)]
    ice = [tier("white_low", .0255, .052, .104, W), tier("pink_mid", .0515, .061, .1046, PINK), tier("white_mid", .0605, .091, .104, W), tier("pink_top", .0905, .112, .1052, PINK)]
    for a, side in ((a0, -1), (a1, 1)):   # chocolate pieces bedded in the cut faces
        for j, r in enumerate((.022, .048, .076)):
            p = at_(r, a, .068+(j % 2)*.006)
            biscuit.append(grp(f"chunk{a}_{j}", [ball("c", [0, 0, 0], [.022, .014, .0046], "#5d3420"), ball("c2", [.007, .004, 0], [.012, .011, .0042], "#5d3420", blend=.002)], at=p, rotate=[0, -a, 0]))
    cream = []
    for i in range(24):
        a = i*15+4
        if not a0-3 < a < a1+3: cream.append(swirl(f"top{i}", at_(.090, a, .110), .030, .022, CREAM, flutes=6, turn=i*13, twist=80))
    for i in range(34):
        a = i*360/34+2
        if not a0-1 < a < a1+1: cream.append(swirl(f"low{i}", at_(.106, a, .0095), .021, .013, CREAM, flutes=4, turn=i*23))
    return "Ice cream cake with a slice gone: biscuit base, white and pink ice cream with chocolate pieces, piped rims", [
        layer("Porcelain", "porcelain", [plate(.142)]), layer("Chocolate_crust", "chocolate", biscuit, rough=.7), layer("Sugar_ice", "sugar", ice, rough=.5), layer("Sugar_cream", "sugar", cream, rough=.55)], SURF


@piece("black_forest_cake")
def black_forest_cake():
    # cake 21 cm across, 12 cm with its swirls: chocolate shavings on the side, cherries on cream
    rng = random.Random(14); CH, CH2 = "#573122", "#80492e"
    choc = [disc("body", .0095, .088, .101, CH, .007)]
    for i in range(46):
        a = i*360/46*1.0+rng.uniform(-3, 3); y = .018+((i*7) % 11)*.0064+rng.uniform(-.002, .002)
        choc.append(grp(f"shaving{i}", [box("flake", [0, 0, 0], [.0065, .022, .015], CH2 if i % 3 else "#57321f", round=.35, rotate=[rng.uniform(-55, 55), 0, rng.uniform(-12, 12)])], at=at_(.1015, a, y), rotate=[0, -a, 0]))
    for i in range(30):
        a = i*12+rng.uniform(-4, 4)
        choc.append(box(f"fallen{i}", at_(rng.uniform(.104, .112), a, .0118), [.017, .005, .007], CH2, rotate=[0, rng.uniform(0, 180), 0], round=.4))
    for i in range(16):   # heap of curls in the middle
        r = .030*math.sqrt((i+.5)/16); a = i*137.5
        choc.append(box(f"curl{i}", at_(r, a, .097+.016*(1-r/.032)+rng.uniform(-.002, .002)), [.030, .0048, .016], CH2 if i % 2 else "#7a4830", rotate=[rng.uniform(-35, 35), rng.uniform(0, 180), rng.uniform(-35, 35)], round=.4))
    choc.append(ball("mound", [0, .094, 0], [.062, .024, .062], CH))
    cream = [disc("top", .086, .096, .098, CREAM, .004), *blobs("edge", .099, .090, CREAM, 22, rng, .017, .008, .5)]
    fruit = []
    for i in range(8):
        a = i*45+22
        cream.append(swirl(f"rosette{i}", at_(.072, a, .094), .045, .024, CREAM, flutes=8, turn=i*9, twist=90))
        fruit.append(cherry(f"cherry{i}", at_(.072, a, .124), .0235, az=a+rng.uniform(-40, 40), lean=rng.uniform(-.004, .006)))
    return "Black forest cake: dark chocolate shavings round the side, eight cream swirls each with a cherry, curls in the middle", [
        layer("Porcelain", "porcelain", [plate(.142)]), layer("Chocolate", "chocolate", choc, rough=.6), layer("Sugar_cream", "sugar", cream, rough=.55), layer("Fruit_cherry", "fruit", fruit, rough=.2)], SURF


@piece("pound_cake")
def pound_cake():
    # loaf 11 x 9 x 20 cm on a board 17 x 36 cm, one slice cut off and lying in front
    CRUST, CRUMB = "#d68a2e", "#ffd66e"
    board = [bx("board", -.085, .085, 0, .016, -.19, .18, "#d2ab78", round=.25)]
    def loaf_cs(n, z0, z1, c, inset=0, y=.0155):
        zc, l = (z0+z1)/2, z1-z0
        return [bx(n+"body", -.052+inset, .052-inset, y+inset, y+.064, z0, z1, c, round=.22),
                S("cylinder", n+"dome", [0, y+.060, zc], [.112-2*inset, l, .054-2*inset], c, rotate=[90, 0, 0], round=.12, blend=.005)]
    loaf = [grp("loaf", [*loaf_cs("", -.165, .035, CRUST),
                         spl("split", [[-.003, .110, -.150, .008], [.004, .106, -.100, .016], [-.004, .107, -.045, .018], [.002, .109, .038, .015]], "#f6c45c", mode="sub", blend=.008),
                         spl("rise", [[.0, .086, -.140, .006], [.004, .091, -.090, .008], [-.004, .092, -.030, .008], [.0, .093, .024, .007]], "#f9d274", blend=.006),
                         bx("cut", -.08, .08, 0, .15, .030, .08, CRUMB, mode="sub")])]
    # the slice lies on the board, its face up
    z = .105
    sl = grp("slice", [grp("crust", [bx("b", -.052, .052, -.009, .009, -.030, .040, CRUST, round=.3),
                                     S("cylinder", "d", [0, 0, -.027], [.110, .018, .050], CRUST, round=.3, blend=.004)]),
                       grp("face", [bx("b", -.046, .046, 0, .0098, -.028, .034, CRUMB, round=.2),
                                    S("cylinder", "d", [0, .0049, -.026], [.097, .0098, .040], CRUMB, round=.2, blend=.003)])], at=[-.012, .0245, z], rotate=[0, 16, 0])
    return "Pound cake: a golden loaf with a split top and one slice cut off, on a wooden board", [
        layer("Wood", "lumber", board), layer("Bread", "bread", loaf+[sl], rough=.7)], SURF


@piece("pineapple_upside_down_cake")
def pineapple_upside_down_cake():
    # cake 23 cm across, 6 cm high on a 29 cm plate; seven rings with a cherry each
    rng = random.Random(16); GOLD, BR = "#c9761f", "#a4561a"
    cake = [disc("body", .0095, .058, .113, GOLD, .010)]
    cake += [ball(f"glaze{i}", at_(.110, i*360/17+rng.uniform(-6, 6), rng.uniform(.044, .052)), [.018, rng.uniform(.016, .028), .018], BR, blend=.006) for i in range(17)]
    cake += [ball(f"bake{i}", at_(.110, i*360/11+9, .016+rng.uniform(0, .007)), [.020, .012, .020], "#de9a35", blend=.005) for i in range(11)]
    cake.append(disc("caramel", .055, .0605, .108, "#b8631c", .003))
    rings, fruit = [], []
    spots_ = [(0, 0), *[(at_(.0735, i*60+0, 0)[0], at_(.0735, i*60, 0)[2]) for i in range(6)]]
    for i, (x, z) in enumerate(spots_):
        g = [lathe("ring", [0, 0, 0], [[.0325, .058], [.0355, .062], [.0345, .0655], [.030, .067]], "#ffcb2e"),
             cyl("hole", [0, .064, 0], .0125, .03, "#c98316", mode="sub"),
             box("notch", [0, .068, 0], [.016, .004, .0024], "#eaa916", mode="sub", repeat=rad(16, .025)),
             box("bite", [0, .062, 0], [.006, .02, .004], "#f2b41c", mode="sub", repeat=rad(16, .0362))]
        rings.append(grp(f"pineapple{i}", g, at=[x, 0, z], rotate=[0, rng.uniform(0, 60), 0]))
        fruit.append(ball(f"cherry{i}", [x, .0615, z], [.0235, .018, .0235], "#c0141d"))
    return "Pineapple upside-down cake: caramel glazed, seven pineapple rings each with a cherry", [
        layer("Porcelain", "porcelain", [plate(.148)]), layer("Bread", "bread", cake, rough=.4), layer("Fruit_pineapple", "fruit", rings, rough=.35), layer("Fruit_cherry", "fruit", fruit, rough=.15)], SURF


@piece("angel_food_cake")
def angel_food_cake():
    # tall ring 21 cm across, 12 cm high, twisted flutes, sugar dusted top, 4 cm core hole
    rng = random.Random(18); C, W = "#e3a64c", "#fbf6ea"
    def flutes(c, rf=.0075):
        out = []
        for i in range(16):
            a = i*22.5
            pts = [at_(.110, a, .006), at_(.103, a+9, .050), at_(.091, a+19, .095), at_(.070, a+29, .126)]
            out += [rod(f"f{i}_{j}", u, v, rf, c, round_=1, mode="sub", blend=.009) for j, (u, v) in enumerate(zip(pts, pts[1:]))]
        return out
    def hole(c): return lathe("core", [0, 0, 0], [[.022, -.01], [.025, .085], [.032, .112], [.043, .135]], c, mode="sub", blend=.006)
    body = grp("ring", [lathe("body", [0, 0, 0], [[.096, .0095], [.104, .018], [.099, .058], [.089, .095], [.074, .115], [.056, .122]], C), *flutes("#d8943c"), hole("#efc06a")])
    cap = grp("dust", [lathe("cap", [0, 0, 0], [[.0925, .092], [.0868, .1005], [.0752, .1164], [.056, .1235]], W), *flutes(W), hole(W),
                       *[ball(f"ragged{i}", at_(.095, i*360/13+rng.uniform(-6, 6), .0915), [.024, rng.uniform(.008, .022), .024], W, mode="sub", blend=.002) for i in range(13)]])
    return "Angel food cake: a tall fluted golden ring dusted with sugar", [
        layer("Porcelain", "porcelain", [plate(.140)]), layer("Bread", "bread", [body], rough=.75), layer("Sugar", "sugar", [cap], rough=.85)], SURF


@piece("swiss_roll")
def swiss_roll():
    # roll 9 cm across, 21 cm long; its spiral shows at both ends
    C, CRUMB, W = "#f0ab50", "#ffdc84", "#fffaf0"; R, yc, L = .047, .0445, .105
    body = [grp("roll", [S("cylinder", "body", [0, yc, 0], [2*R+.004, 2*L+.01, 2*R], C, rotate=[90, 0, 0], round=.12),
                         rod("lap", [R*.98, yc-.022, -L-.02], [R*.98, yc-.022, L+.02], .0026, "#c07c2e", round_=1, mode="sub", blend=.003),
                         bx("flat", -.1, .1, -.05, 0, -.2, .2, C, mode="sub"),
                         bx("end_f", -.1, .1, -.01, .12, L, L+.05, CRUMB, mode="sub"), bx("end_b", -.1, .1, -.01, .12, -L-.05, -L, CRUMB, mode="sub")])]
    n = 46
    path = [((.0050+.0335*i/n)*math.cos(math.radians(100+i*850/n)), yc+(.0050+.0335*i/n)*math.sin(math.radians(100+i*850/n))) for i in range(n+1)]
    cream = [bent(f"spiral{k}", [(x, y, z) for x, y in path], .0047, W, f=.002, seg=1) for k, z in enumerate((L-.0022, -L+.0022))]
    cream.append(ball("heart", [path[0][0], path[0][1], L-.002], [.014, .014, .010], W))
    cream.append(ball("heart_b", [path[0][0], path[0][1], -L+.002], [.014, .014, .010], W))
    rng = random.Random(33); D = "#fbdcaa"
    sugar = [grp("dust", [S("cylinder", "cap", [0, yc+.0006, 0], [2*R+.0046, 2*L-.012, 2*R+.0004], D, rotate=[90, 0, 0], round=.12),
                          bx("low", -.1, .1, -.05, yc+.030, -.2, .2, D, mode="sub"),
                          *[ball(f"e{i}", [s*rng.uniform(.028, .034), yc+.030, -L+.008+i*.0165+rng.uniform(-.005, .005)], [rng.uniform(.010, .022), .014, rng.uniform(.010, .026)], D, mode="sub", blend=.004) for i in range(13) for s in (-1, 1)]])]
    return "Swiss roll: a soft sponge roll with a cream spiral at its ends, dusted on top", [
        layer("Bread", "bread", body, rough=.75), layer("Sugar_cream", "sugar", cream, rough=.55), layer("Sugar_dust", "sugar", sugar, rough=.9)], SURF


@piece("creme_brulee")
def creme_brulee():
    # ramekin 12 cm across, 4.2 cm high, ridged outside; caramel top cracked
    rng = random.Random(22); W = "#f0ece4"
    dish = grp("dish", [lathe("body", [0, 0, 0], [[.050, 0], [.054, .004], [.059, .030], [.0605, .0315], [.0625, .034], [.0632, .0405], [.0615, .043]], W),
                        *[rod(f"flute{i}", at_(.0528, i*11.25, -.004), at_(.0617, i*11.25, .0295), .0036, "#dcd6ca", round_=1, mode="sub", blend=.002) for i in range(32)],
                        lathe("hollow", [0, 0, 0], [[.047, .008], [.0545, .030], [.0568, .050]], W, mode="sub", blend=.002)])
    custard = [lathe("custard", [0, 0, 0], [[.046, .0075], [.0545, .030], [.0555, .0345]], "#ffdc78")]
    crust = [grp("top", [disc("sheet", .0335, .0362, .0558, "#ffb632", .0012),
                         *[bent(f"crack{i}", [at_(r0, a, .0368), at_((r0+r1)/2, a+d, .0368), at_(r1, a-d*.3, .0368)], .0009, "#d07c12", f=.002, seg=1, mode="sub") for i, (a, r0, r1, d) in
                           enumerate([(20, .006, .040, 14), (95, .012, .046, -12), (170, .004, .034, 16), (250, .014, .048, 10), (318, .008, .038, -15)])]])]
    for i, (r, a, sx, sz) in enumerate([(.006, 30, .034, .026), (.022, 160, .022, .018), (.028, 290, .026, .017), (.033, 60, .016, .013), (.038, 220, .015, .012), (.020, 0, .016, .020), (.040, 340, .012, .010)]):
        crust.append(ball(f"burn{i}", at_(r, a, .0356), [sx*1.15, .0022, sz*1.15], "#b85410" if i % 2 == 0 else "#dc7a14", rotate=[0, a*2, 0]))
        if i < 3: crust.append(ball(f"dark{i}", at_(r+.004, a+14, .0362), [sx*.45, .0022, sz*.45], "#6e2d0a"))
    return "Creme brulee in a ridged white ramekin with a browned, cracked sugar crust", [
        layer("Porcelain", "porcelain", [dish]), layer("Cheese_custard", "cheese", custard, rough=.4), layer("Sugar_caramel", "sugar", crust, rough=.15)], SURF


@piece("mochi")
def mochi():
    # four rice cakes 6 cm across on a 19 cm plate, one cut open on red bean paste
    def cake(n, x, z, c, s=1, yaw=0):
        return grp(n, [ball("dome", [0, .016*s, 0], [.064*s, .052*s, .061*s], c), ball("foot", [0, .008*s, 0], [.069*s, .022*s, .066*s], c, blend=.012),
                       bx("flat", -.05, .05, -.05, 0, -.05, .05, c, mode="sub")], at=[x, .0095, z], rotate=[0, yaw, 0])
    rice = [cake("pink", -.006, -.046, "#f0b3bf"), cake("green", -.052, .006, "#b9d392"), cake("cream", .048, -.006, "#f4e2c8", 1, 30)]
    half = grp("half", [ball("dome", [0, .014, 0], [.062, .050, .062], "#c3da90"), ball("foot", [0, .007, 0], [.067, .020, .066], "#c3da90", blend=.012),
                        bx("flat", -.05, .05, -.05, 0, -.05, .05, "#c3da90", mode="sub"),
                        bx("cut", -.05, .05, -.05, .08, .006, .06, "#e4edc0", mode="sub")], at=[.004, .0095, .044], rotate=[0, 14, 0])
    paste = [grp("paste", [ball("bean", [0, .018, .0058], [.035, .027, .005], "#6b2a2c"), ball("shine", [.006, .020, .0072], [.015, .012, .004], "#7f3534", blend=.002)], at=[.004, .0095, .044], rotate=[0, 14, 0])]
    return "Mochi: pink, green and cream rice cakes and one cut open on red bean paste, on a glazed plate", [
        layer("Ceramic", "ceramic", [plate(.105, "#dfe2d6"), torus("lip", [0, .0152, 0], .1018, .0022, "#a98159")], rough=.3),
        layer("Rice", "rice", rice+[half], rough=.85), layer("Vegetable_paste", "vegetable", paste, rough=.35)], SURF


@piece("jello")
def jello():
    # moulded jelly 15 cm across, 9 cm high, fourteen flutes, on a 21 cm plate
    C, C2 = "#e0141f", "#ee1f2a"
    kids = [lathe("core", [0, 0, 0], [[.064, .008], [.063, .030], [.052, .068], [.040, .088], [.030, .092]], C)]
    for i in range(14):
        a = i*360/14+6
        kids += [rod(f"flute{i}", at_(.062, a, .006), at_(.0475, a, .074), .0140, C2, round_=.4, blend=.0022),
                 ball(f"knob{i}", at_(.040, a, .083), [.0225, .022, .0225], C2, blend=.004)]
    kids += [ball("dimple", [0, .108, 0], [.050, .040, .050], "#e8481f", mode="sub", blend=.004),
             bx("flat", -.1, .1, -.05, .0095, -.1, .1, C, mode="sub")]
    return "Red jelly turned out of a fluted mould, with a dimple on top, on a plate", [
        layer("Porcelain", "porcelain", [plate(.112)]), layer("Sugar_jelly", "sugar", [grp("jelly", kids)], rough=.06)], SURF


@piece("trifle")
def trifle():
    # footed glass bowl 17 cm across, 18 cm high; cake, fruit, custard, fruit, cream inside
    rng = random.Random(25); G = "#d6e6ea"
    glass = [lathe("foot", [0, 0, 0], [[.054, 0], [.053, .004], [.036, .009], [.015, .014], [.011, .026], [.014, .040], [.028, .048]], G),
             shell("bowl", [[.028, .046], [.060, .054], [.074, .070], [.079, .100], [.083, .150], [.086, .178]], .0036, G, floor=.006),
             torus("rim", [0, .178, 0], .0843, .0026, G)]
    def fill(n, y0, y1, r0, r1, c): return lathe(n, [0, 0, 0], [[r0, y0], [r1, y1]], c)
    cake = [fill("sponge", .055, .083, .058, .0748, "#e5b35c")]
    fruit = [fill("jam", .0825, .0875, .0742, .0758, "#8e1c2a")]
    fruit += [ball(f"mid{i}", at_(.0685, i*360/17, .093+(i % 3)*.002), [.019, .018, .019], "#b81f35" if i % 3 else "#3b3f66") for i in range(17)]
    fruit.append(fill("berry_bed", .087, .100, .070, .071, "#8e1c2a"))
    custard = [fill("custard", .099, .128, .0756, .0782, "#f3d680"), fill("custard2", .1275, .136, .0775, .0785, "#c9303a")]
    cream = [fill("cream", .1355, .166, .0785, .081, CREAM), ball("mound", [0, .164, 0], [.150, .020, .150], CREAM, blend=.006)]
    cream += [swirl(f"dollop{i}", at_(.058, i*36+12, .166), .034, .021, CREAM, flutes=6, turn=i*14) for i in range(10)]
    top = [half_straw("s0", [-.020, .172, -.006], .038, [-12, -30, 24]), half_straw("s1", [.004, .173, -.018], .040, [-18, 5, -4]),
           strawberry("s2", [.020, .183, .006], .032, [205, 30, 20], crown=False), raspberry("r0", [-.002, .181, .018], .024),
           blueberry("b0", [-.030, .178, .022], .017), blueberry("b1", [.012, .176, .034], .017, (30, 10)), blueberry("b2", [.038, .177, -.012], .016, (10, -30))]
    mint = [ball(f"mint{i}", at_(.014, a, .184), [.030, .0048, .015], "#4f8a2c", rotate=[0, -a, 22]) for i, a in enumerate((205, 265))]
    mint = [grp("mint", [ball("leaf0", [.014, 0, 0], [.030, .0050, .016], "#4f8a2c"), ball("leaf1", [-.004, .001, -.012], [.015, .0050, .028], "#5f9c35")], at=[.030, .1775, -.018], rotate=[8, 20, 16])]
    return "Trifle in a footed glass bowl: sponge, berries, custard and cream in layers, fruit and cream dollops on top", [
        layer("Clear_glass", "clear_glass", glass), layer("Bread", "bread", cake, rough=.8), layer("Fruit", "fruit", fruit+top, rough=.3),
        layer("Cheese_custard", "cheese", custard, rough=.5), layer("Sugar_cream", "sugar", cream, rough=.55), layer("Herb", "herb", mint)], SURF


@piece("mousse")
def mousse():
    # glass 9 cm across, 7 cm high; chocolate mousse with a tall piped swirl
    G, C, C2 = "#d6e6ea", "#6d3d27", "#834b30"
    glass = [shell("glass", [[.038, 0], [.0405, .004], [.0455, .062], [.0465, .070]], .0028, G, floor=.008), torus("rim", [0, .070, 0], .0450, .0019, G)]
    body = [lathe("mousse", [0, 0, 0], [[.036, .0075], [.0434, .064]], C),
            lathe("surface", [0, 0, 0], [[.0428, .062], [.040, .067], [.030, .069]], C),
            swirl("peak", [0, .066, 0], .068, .046, C2, flutes=8, twist=150, bend=.008),
            torus("coil", [0, .0715, 0], .030, .0060, C2, blend=.004)]
    return "Chocolate mousse in a clear glass, piped into a twisted peak", [
        layer("Clear_glass", "clear_glass", glass), layer("Chocolate", "chocolate", body, rough=.55)], SURF


@piece("pavlova")
def pavlova():
    # meringue nest 19 cm across, 7 cm high, cream and berries, on a 27 cm plate
    rng = random.Random(27); M, M2 = "#f5ead3", "#fbf4e4"
    nest = [lathe("core", [0, 0, 0], [[.084, .0095], [.096, .022], [.090, .032], [.079, .038], [.087, .048], [.078, .058], [.064, .064]], M)]
    for i in range(15):   # sweeping ridges of the spoon: slanted grooves
        a = i*24+rng.uniform(-6, 6); deep = rng.uniform(.0045, .0065)
        pts = [at_(.099, a, .012), at_(.0945, a+17, .028), at_(.087, a+31, .042), at_(.082, a+47, .060)]
        nest += [rod(f"groove{i}_{j}", u, v, deep, "#ecdfc2", round_=1, mode="sub", blend=.008) for j, (u, v) in enumerate(zip(pts, pts[1:]))]
    for i in range(9):   # soft peaks round the rim
        a = i*40+rng.uniform(-9, 9)
        nest.append(grp(f"peak{i}", [ball("lump", [0, 0, 0], [.030, .022, .044], M2), ball("tip", [.001, .011, -.010], [.010, .016, .020], M2, rotate=[40, 0, 0], blend=.008)], at=at_(.064, a, .060+rng.uniform(-.003, .004)), rotate=[0, -a-20, 0], blend=.008))
    nest.append(ball("bowl", [0, .098, 0], [.104, .060, .104], M, mode="sub", blend=.006))
    cream = [ball("cream", [0, .062, 0], [.108, .030, .108], "#fffaf0"), *[ball(f"puff{i}", at_(.032, i*72+10, .070), [.040, .024, .040], "#fffaf0", blend=.008) for i in range(5)]]
    fruit = [raspberry(f"rasp{i}", at_(r, a, y), .030) for i, (r, a, y) in enumerate([(.044, 75, .084), (.042, 130, .083), (.040, 15, .083), (.036, 205, .084), (.030, 290, .085), (.004, 0, .096)])]
    fruit += [blueberry(f"blue{i}", at_(r, a, y), .0205, (rng.uniform(-40, 40), rng.uniform(-40, 40))) for i, (r, a, y) in enumerate([(.026, 45, .092), (.047, 105, .080), (.030, 160, .089), (.046, 248, .080), (.046, 340, .081), (.022, 335, .092), (.050, 45, .078)])]
    mint = [grp("mint", [grp(f"leaf{i}", [ball("blade", [.019, 0, 0], [.038, .0056, .023], "#4f8a2c" if i % 2 else "#63a038"), rod("vein", [.004, .0027, 0], [.033, .0027, 0], .0009, "#3d6f22", round_=1, mode="sub")], rotate=[0, a, 13]) for i, a in enumerate((20, 140, 265))],
                at=[-.010, .104, -.008]), rod("stalk", [-.008, .090, -.006], [-.010, .106, -.008], .0028, "#4f8a2c")]
    return "Pavlova: a swirled meringue nest filled with cream, raspberries, blueberries and mint", [
        layer("Porcelain", "porcelain", [plate(.135)]), layer("Sugar_meringue", "sugar", nest, rough=.75), layer("Sugar_cream", "sugar", cream, rough=.5),
        layer("Fruit", "fruit", fruit, rough=.3), layer("Herb", "herb", mint)], SURF


@piece("meringue")
def meringue():
    # seven piped kisses 6 to 7 cm across on a 24 cm plate
    spots_ = [(.0, -.064, 1.0, 0, 30), (-.060, -.030, .96, 0, 200), (.060, -.024, .98, 0, 340), (.002, .002, 1.10, 0, 110),
              (-.052, .040, .97, 0, 160), (.052, .042, .97, 0, 20), (.0, .066, .95, 0, 250)]
    kids = []
    for i, (x, z, s, _, a) in enumerate(spots_):
        y = .0095
        g = swirl(f"kiss{i}", [0, 0, 0], .064*s, (.070 if i == 3 else .056)*s, "#fdf0d0" if i % 2 else "#fff5de", flutes=8, twist=95, turn=i*19, bend=.006*s)
        kids.append(grp(f"m{i}", [g], at=[x, y, z], rotate=[0, -a, 0]))
    return "Seven piped meringue kisses with twisted ridges and curled tips on a plate", [
        layer("Ceramic", "ceramic", [plate(.125, "#e3d8c6")], rough=.3), layer("Sugar_meringue", "sugar", kids, rough=.7)], SURF


@piece("beef_jerky")
def beef_jerky():
    # flat dried strips about 15 x 3.5 cm, 6 mm thick, torn wavy edges, slightly warped, crossed
    rng = random.Random(34); T = .0060
    cols = ["#62211a", "#8d3521", "#75291a"]; dark = "#47150f"
    strips, clouds = [], []
    for k in range(5):
        l = rng.uniform(.140, .162); w = rng.uniform(.0150, .0168)
        zs = [-l/2, -l*.18, l*.18, l/2]
        lift = [.0022, 0, .0004, rng.uniform(.0014, .0026)]
        bow = [rng.uniform(-.003, .003), 0, 0, rng.uniform(-.003, .003)]
        col = cols[k % 3]; parts = []
        for i in range(3):
            dz, dy, dx = zs[i+1]-zs[i], lift[i+1]-lift[i], bow[i+1]-bow[i]
            parts.append(box(f"part{i}", P((bow[i]+bow[i+1])/2, (lift[i]+lift[i+1])/2, (zs[i]+zs[i+1])/2), P(2*w, T, math.hypot(dz, dy)+.003), col, round=.3, blend=.004,
                             rotate=[round(-math.degrees(math.atan2(dy, dz)), 2), round(math.degrees(math.atan2(dx, dz)), 2), 0]))
        def xat(z):
            i = 0 if z < zs[1] else 1 if z < zs[2] else 2; f = (z-zs[i])/(zs[i+1]-zs[i])
            return bow[i]+(bow[i+1]-bow[i])*f
        kids = [*parts]
        for side in (-1, 1):   # torn edges: shallow and deep bites of different sizes
            z = -l/2+rng.uniform(.015, .022); j = 0
            while z < l/2-.015:
                rr = rng.uniform(.009, .022); depth = rng.uniform(.0006, .0034)
                kids.append(cyl(f"bite{side}_{j}", [xat(z)+side*(w+rr-depth), 0, z], rr, .03, col, mode="sub", blend=.0012))
                z += rng.uniform(.016, .030); j += 1
        for e in (-1, 1):
            for j, x in enumerate((-w*.45, w*.5)):
                rr = rng.uniform(.0045, .0068)
                kids.append(cyl(f"end{e}_{j}", [x+xat(e*l*.49)+rng.uniform(-.003, .003), 0, e*(l/2+rr-rng.uniform(.0015, .0062))], rr, .03, col, mode="sub", blend=.0012))
        for j in range(5):   # shallow crooked wrinkles, mostly across
            z = -l/2+l*(j+.8)/6+rng.uniform(-.006, .006); i = 0 if z < zs[1] else 1 if z < zs[2] else 2
            y = lift[i]+(lift[i+1]-lift[i])*(z-zs[i])/(zs[i+1]-zs[i])+T/2+.0022
            x = xat(z)+rng.uniform(-.008, .008); a = rng.uniform(-45, 45); q = rng.uniform(.005, .010)
            kids.append(bent(f"wrinkle{j}", [(x-q*cs(a), y, z-q*sn(a)), (x+rng.uniform(-.002, .002), y, z+rng.uniform(-.004, .004)), (x+q*cs(a), y, z+q*sn(a))], .0032, "#561c14", f=.002, seg=1, mode="sub", blend=.004))
        for j in range(4):
            z = rng.uniform(-l*.35, l*.35); i = 0 if z < zs[1] else 1 if z < zs[2] else 2
            y = lift[i]+(lift[i+1]-lift[i])*(z-zs[i])/(zs[i+1]-zs[i])
            kids.append(ball(f"lump{j}", [xat(z)+rng.uniform(-.008, .008), y+T*.30, z], [rng.uniform(.009, .016), T*.62, rng.uniform(.010, .018)], cols[(k+1) % 3], blend=.004))
        strips.append(kids)
        cl = []
        for i in range(3):
            for g in np.linspace(0, 1, 6):
                z = zs[i]+(zs[i+1]-zs[i])*g
                cl += [[xat(z)+w*f, lift[i]+(lift[i+1]-lift[i])*g, z, T/2] for f in (-.7, -.35, 0, .35, .7)]
        clouds.append(cl)
    lay = [(-.022, -.024, 92), (.032, -.030, 136), (-.030, .030, 138), (.016, .018, 58), (.0, .0, 4)]
    items = [(c, x, z, yaw, list(range(-9, 10, 3))) for c, (x, z, yaw) in zip(clouds, lay)]
    kids = [put(f"strip{i}", s, pose) for i, (s, pose) in enumerate(zip(strips, heap(items, .0012, w=.3, reach=.012)))]
    return "Five flat strips of dried beef jerky with torn, uneven edges and shallow wrinkles, crossed in a pile", [layer("Beef", "beef", kids, rough=.6)], SURF


run(__file__)
