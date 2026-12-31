"""Grow sheet 34, rows 7-8: pastries, frozen sweets, chocolate things; repairs of fencing_mask and double_bass.
  python tools/designs/gr_34d.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_33a import scroll, spread
OUT.clear()

TAU = math.tau
def E(n, at, size, c, **k): return ball(n, at, list(size), c, **k)
def tube(n, pts, c, blend=0, **k):
    """Spline of any fineness: built ten times larger."""
    return fine(n, [spl("s", pts, c, blend=blend)], 10) | k
def plate(n, R, c="#e9e2d4", inside=None):
    return shell(n, [[R*.62, 0], [R*.72, .003], [R*.93, .009], [R, .016]], .0045, c, floor=.006, inside=inside)
def swirl(n, y0, h, R, r, c, turns=2.6, phase=0.0, per=8):
    pts = []
    m = int(turns*per)
    for i in range(m+1):
        t = i/m; a = phase+t*turns*TAU; q = R*(1-t)**.9+.0015
        pts.append([q*math.cos(a), y0+h*t, q*math.sin(a), r*(1-.62*t)])
    return tube(n, pts, c, blend=.0012)

@piece("baklava")
def baklava():
    # piece 8 x 8 cm, 5 cm high, on an 18 cm plate
    dough = [bx(f"bl{i}", -.040+j, .040-j*.5, .0055+.0042*i, .0100+.0042*i, -.040+j*.4, .040-j, c, round=.3) for i, (j, c) in enumerate(((0, "#c88a38"), (.0012, "#e8b260"), (.0002, "#c9862f")))]
    top = []
    for i, j in enumerate((0, .0016, .0003, .0018, .0006)):
        top.append(bx(f"t{i}", -.041+j, .041-j*.6, .029+.0042*i, .0336+.0042*i, -.041+j*.5, .041-j, ("#dc9c3c", "#f6cc74")[i % 2], round=.3))
    top.append(bx("crust", -.0412, .0412, .0485, .056, -.0412, .0412, "#eeae40", round=.45))
    cut = []
    for k, a in enumerate((45, -45)):
        for i in (-1, 0, 1):
            d = i*.028
            cut.append(bx(f"cut{k}{i+1}", -.08, .08, .0495, .07, -.0006, .0006, "#b4711f", mode="seam", blend=.002) | {"at": P(d*sn(a), .056, d*cs(a)), "rotate": [0, a, 0]})
    top += cut
    nuts = [bx("fill", -.037, .037, .017, .030, -.037, .037, "#93802e")]
    bits = []
    for s in range(4):
        row = []
        for i in range(9):
            x = -.033+.0082*i; y = .0215+.0042*((i*7+s*3) % 3)/2+(.001 if i % 2 else 0)
            row.append(ball(f"n{s}{i}", [x, y, .0365+.0008*(i % 3)], [.010, .0085, .008], ("#8fa53a", "#b3bd55", "#6f8430")[(i+s) % 3]))
        bits.append(grp(f"side{s}", row, rotate=[0, 90*s, 0]))
    crumbs = []
    for i in range(22):
        a = i*2.4; q = .0145*math.sqrt((i+.5)/22)
        crumbs.append(ball(f"c{i}", [q*math.cos(a), .0535+(.0025 if i < 8 else 0), q*math.sin(a)], [.0055, .0042, .0048], ("#8fa53a", "#aab84a", "#6f8430")[i % 3]))
    turn = [0, 28, 0]
    return "Baklava 8 cm: flaky pastry layers, pistachio filling, diamond-scored golden top with chopped pistachios, on a plate", [
        layer("Ceramic", "ceramic", [plate("plate", .09)], finish="glazed"),
        layer("Dough", "bread", [grp("pastry", [grp("low", dough), grp("high", top)], rotate=turn)], rough=.45),
        layer("Food", "food", [grp("nuts", nuts+bits+crumbs, rotate=turn)])], {"mount": "surface"}

def cannolo(n, at, yaw):
    A, B = "#d08f42", "#eab066"
    def roll(n, ro, ri, h, c, **k): return grp(n, [cyl("o", [0, 0, 0], ro, h, c, axis="x", round=.08), cyl("i", [0, 0, 0], ri, h+.05, c, axis="x", mode="sub")], **k)
    shellp = [roll("tube", .0215, .0165, .118, A),
              grp("flap", [roll("band", .0232, .019, .112, B), bx("cut", -.028, .028, 0, .06, -.04, .04, B, mode="intersect", rotate=[0, 38, 0]),
                           bx("front", -.07, .07, -.006, .06, -.004, .06, B, mode="intersect", rotate=[-12, 0, 0])])]
    cream, sugar = [], []
    for s in (-1, 1):
        shellp.append(torus(f"lipp{s}", [s*.058, 0, 0], .0195, .0029, "#c07a30", axis="x"))
        cream.append(cyl(f"core{s}", [s*.052, 0, 0], .0172, .024, "#fbf7ea", axis="x", round=.3))
        cream.append(ball(f"mound{s}", [s*.065, 0, 0], [.026, .036, .036], "#fbf7ea", blend=.002))
        for i in range(6):
            a = i*TAU/6+.4
            cream.append(ball(f"p{s}{i}", [s*.069, .0125*math.cos(a), .0125*math.sin(a)], [.022, .012, .012], "#fbf7ea", blend=.001))
        cream.append(ball(f"tip{s}", [s*.081, .001, 0], [.018, .012, .012], "#fbf7ea", blend=.002))
    for i in range(26):
        x = -.045+.0036*i; a = math.sin(i*2.4)*.75; q = .0233 if abs(x) < .05 else .0216
        sugar.append(ball(f"fleck{i}", [x, q*math.cos(a), q*math.sin(a)], [.0042, .0022, .0036], "#f6efe0"))
    pose = dict(at=P(*at), rotate=[0, yaw, 0])
    return grp(n+"s", shellp, **pose), grp(n+"c", cream, **pose), grp(n+"d", sugar, **pose)

@piece("cannoli")
def cannoli():
    # two cannoli 15 cm long on a 21 cm plate
    a = cannolo("a", (-.016, .029, .026), 36); b = cannolo("b", (.012, .029, -.028), 36)
    return "Two cannoli on a plate: fried pastry tubes with an overlapping flap, piped cream at both ends, dusted with sugar", [
        layer("Ceramic", "ceramic", [plate("plate", .105)], finish="glazed"),
        layer("Dough", "bread", [a[0], b[0]], rough=.5),
        layer("Food_cream", "food", [a[1], b[1]], rough=.55),
        layer("Sugar", "sugar", [a[2], b[2]])], {"mount": "surface"}

@piece("banana_split")
def banana_split():
    # boat dish 30 cm long, 14 cm wide
    W = "#f4f2ec"
    dish = [E("o", [0, .066, 0], [.31, .13, .148], W), bx("cut", -.2, .2, .010, .054, -.1, .1, W, mode="intersect", round=0),
            E("i", [0, .068, 0], [.288, .108, .130], "#e6e3da", mode="sub"),
            cyl("foot", [0, .0065, 0], .5, .013, W) | {"size": [.17, .013, .080], "round": .2}]
    ears = [grp(f"ear{s}", [E("o", [s*.148, .0505, 0], [.052, .011, .075], W), E("i", [s*.127, .052, 0], [.040, .05, .060], W, mode="sub")]) for s in (-1, 1)]
    banana = []
    for s in (1, -1):
        pts = [[-.124, .064, s*.024, .0075], [-.085, .050, s*.047, .016], [0, .044, s*.055, .0175], [.085, .050, s*.047, .016], [.127, .067, s*.024, .006]]
        half = [tube("skin", pts, "#f6dc7a"), bx("flat", -.15, .15, 0, .1, -s*.1 - .1, -s*.1 + .1, "#f8ecbb", mode="sub")]
        half[1] = bx("flat", -.15, .15, 0, .1, min(s*.040, -s*.12), max(s*.040, -s*.12), "#f8ecbb", mode="sub")
        banana.append(grp(f"banana{s}", half))
    ice, choc, cream, red, stems = [], [], [], [], []
    for k, (x, col, sauce) in enumerate(((-.072, "#fae8a6", "#5a2d18"), (0, "#8c5634", "#3a1c0e"), (.072, "#f6aab6", "#d63a56"))):
        cy = .065+(.005 if k == 1 else 0); R = .039
        ice.append(ball(f"scoop{k}", [x, cy, 0], 2*R, col))
        for i in range(9):
            a = i*TAU/9+k
            ice.append(ball(f"frill{k}_{i}", [x+.032*math.cos(a), cy-.017-.002*(i % 2), .032*math.sin(a)], [.026, .018, .026], col, blend=.003))
        cap = grp(f"cap{k}", [ball("o", [x, cy, 0], 2*R+.004, sauce), ball("i", [x, cy, 0], 2*R-.006, sauce, mode="sub"),
                              bx("top", x-.05, x+.05, cy+.022, cy+.06, -.05, .05, sauce, mode="intersect")])
        drips = [cap]
        for i, (ang, low) in enumerate(((15, 2), (70, 22), (125, -8), (180, 14), (235, -2), (300, 20))):
            pts = []
            for j, el in enumerate((52, 32, low)):
                q = R+.0006
                pts.append([x+q*cs(el)*cs(ang+k*20), cy+q*sn(el), q*cs(el)*sn(ang+k*20), (.0036, .0026, .0033)[j]])
            drips.append(tube(f"drip{i}", pts, sauce, blend=.001))
        (red if k == 2 else choc).append(grp(f"sauce{k}", drips))
        top = cy+R
        cream += [E(f"w{k}0", [x, top+.001, 0], [.038, .016, .038], "#fbf8ef", blend=.003), E(f"w{k}1", [x, top+.009, 0], [.028, .014, .028], "#fbf8ef", blend=.003),
                  E(f"w{k}2", [x+.001, top+.016, 0], [.017, .012, .017], "#fbf8ef", blend=.003)]
        if k != 1:
            red.append(ball(f"cherry{k}", [x, top+.029, 0], .022, "#c4121e"))
            stems.append(tube(f"stem{k}", [[x, top+.036, 0, .0016], [x+.004, top+.052, 0, .0016], [x+.018, top+.060, 0, .0018]], "#a3352a"))
        else:
            cream.append(tube("peak", [[x, top+.018, 0, .0055], [x+.003, top+.028, 0, .0035], [x+.008, top+.031, 0, .0018]], "#fbf8ef", blend=.003))
            choc.append(tube("trickle", [[x-.014, top+.005, .012, .0022], [x-.002, top+.019, .006, .0022], [x+.010, top+.012, .010, .0022]], "#2e150b"))
    turn = [0, 14, 0]
    g = lambda n, s: grp(n, s, rotate=turn)
    return "Banana split: long boat dish, two banana halves, three scoops with sauce, whipped cream and cherries", [
        layer("Ceramic", "ceramic", [g("dish", [grp("body", dish), *ears])], finish="glazed"), layer("Fruit_banana", "fruit", [g("bananas", banana)], rough=.6),
        layer("Food_ice", "food", [g("ice", ice)], rough=.6), layer("Chocolate", "chocolate", [g("choc", choc)], rough=.25),
        layer("Food_cream", "food", [g("cream", cream)], rough=.6), layer("Fruit_cherry", "fruit", [g("red", red)], rough=.2),
        layer("Plant", "vegetable", [g("stems", stems)])], {"mount": "surface"}

@piece("ice_cream_sandwich")
def ice_cream_sandwich():
    # 13 x 6.4 x 3.4 cm
    W, C = "#7a4428", "#faf1d6"
    wafers = []
    for n, y0, y1 in (("low", 0, .0085), ("high", .0255, .034)):
        kids = [bx("slab", -.065, .065, y0, y1, -.032, .032, W, round=.1)]
        h = cyl("hole", [0, y1, 0], .0028, .0055, "#3a1c0f", mode="sub", round=.3) | {"repeat": lin(8, 1, 4, .0145, 0, .0145)}
        kids.append(h)
        wafers.append(grp(n, kids))
    cream = [bx("cream", -.0625, .0625, .0075, .0265, -.0295, .0295, C, round=.45)]
    for i, (x, y, z, d) in enumerate(((-.040, .019, .028, .020), (.012, .015, .0285, .026), (.046, .020, .0275, .018), (.0612, .017, .006, .016), (-.0612, .016, -.008, .018), (-.008, .02, -.028, .022))):
        cream.append(E(f"lump{i}", [x, y, z], [d, .013, .006] if abs(z) > .02 else [.006, .013, d], C, blend=.004))
    turn = [0, -24, 0]
    return "Ice cream sandwich: vanilla ice cream between two chocolate wafers with rows of holes", [
        layer("Dough", "bread", [grp("wafers", wafers, rotate=turn)], rough=.7), layer("Food", "food", [grp("filling", cream, rotate=turn)], rough=.6)], {"mount": "surface"}

@piece("ice_cream_bar")
def ice_cream_bar():
    # bar 9.5 x 5 x 2.6 cm on a flat stick, lying, a bite out of the far corner
    C, V = "#85462a", "#fbf2d6"
    def body(g, c):
        return [bx("slab", -.025-g, .025+g, .013-.013-g, .013+.013+g, -.026-g, .048+g, c, round=.42),
                cyl("end", [0, .013, -.022], .5, .026+2*g, c) | {"size": [.050+2*g, .026+2*g, .052+2*g], "round": .42, "blend": .004}]
    def bite(c):
        return [cyl(f"bite{i}", [x, .013, z], r, .06, c, mode="sub", round=0) for i, (x, z, r) in enumerate(((.0215, -.0425, .0130), (.0095, -.0505, .0090), (.0270, -.0290, .0085)))]
    coat = [grp("shellbody", body(0, C)), grp("hollow", body(-.0032, C), mode="sub"), *bite(C)]
    core = [grp("core", body(-.0032, V)), *bite(V)]
    for c in coat[2:]: c["color"] = C
    W = "#dcb377"
    stick = [bx("stick", -.0058, .0058, .0105, .0152, .040, .098, W, round=.1), cyl("tip", [0, .01285, .098], .0058, .0047, W, round=.2)]
    turn = [0, -38, 0]
    return "Chocolate-coated ice cream bar on a wooden stick with a bite taken", [
        layer("Chocolate", "chocolate", [grp("coat", [grp("c", coat)], rotate=turn)], rough=.28),
        layer("Food", "food", [grp("core", [grp("v", core)], rotate=turn)], rough=.6),
        layer("Wood", "lumber", [grp("stick", stick, rotate=turn)])], {"mount": "surface"}

@piece("soft_serve")
def soft_serve():
    # flat-based wafer cone 9 cm, swirl to 19 cm
    W, Wd = "#dca759", "#b9813a"
    prof = [[.023, 0], [.025, .004], [.034, .060], [.0385, .065], [.0405, .089], [.0415, .093]]
    cone = [shell("cone", prof, .004, W, floor=.008),
            grp("rings", [torus(f"r{i}", [0, y, 0], .040+(.0008 if i else 0), .0011, Wd) for i, y in enumerate((.069, .084))], mode="seam", blend=.0016)]
    def cr(y): return .025+(.034-.025)*(y-.004)/.056+.0003
    for i in range(12):
        for d in (-1, 1):
            pts = [(cr(y)*math.cos(i*TAU/12+d*k*.36), y, cr(y)*math.sin(i*TAU/12+d*k*.36)) for k, y in enumerate((.006, .024, .042, .060))]
            cone += [rod(f"lat{i}{d}{k}", a, b, .0011, "#c48a42", round_=1) for k, (a, b) in enumerate(zip(pts, pts[1:]))]
    V, C = "#fbf4e2", "#c08c66"
    core = [lathe("core", [0, 0, 0], [[.030, .072], [.034, .092], [.033, .102], [.022, .125], [.011, .150], [.004, .168]], V)]
    a = [swirl("v", .097, .085, .029, .0145, V, turns=2.7)]
    b = [swirl("c", .097, .085, .029, .0138, C, turns=2.7, phase=math.pi)]
    a.append(tube("tip", [[.001, .172, 0, .0065], [0, .186, 0, .0038], [.006, .192, 0, .0024], [.012, .1905, 0, .0017]], V, blend=.002))
    return "Soft serve: flat-based wafer cone with a tall two-tone vanilla and chocolate swirl", [
        layer("Dough", "bread", cone, rough=.65), layer("Food_vanilla", "food", core+a, rough=.5), layer("Food_chocolate", "food", b, rough=.5)], {"mount": "surface"}

def scoop(n, x, y, z, R, c, dk, k=0):
    g = [ball("ball", [x, y, z], 2*R, c)]
    for i in range(10):
        a = i*TAU/10+k
        g.append(ball(f"f{i}", [x+.76*R*math.cos(a), y-.45*R-.0015*(i % 2), z+.76*R*math.sin(a)], [.55*R, .38*R, .55*R], c, blend=.003))
    for i, (az, el) in enumerate(((40, 35), (100, 55), (150, 20), (75, 12), (20, 60), (250, 40), (300, 25), (190, 50), (60, 40), (120, 8))):
        az += 37*k
        g.append(ball(f"d{i}", [x+.82*R*cs(el)*cs(az), y+.82*R*sn(el), z+.82*R*cs(el)*sn(az)], .46*R, c, blend=.0025))
    return grp(n, g)

@piece("sorbet")
def sorbet():
    # footed glass 11.5 cm across and 10 cm high, three scoops of berry sorbet
    G = "#dfeaee"
    glass = [lathe("foot", [0, 0, 0], [[.038, 0], [.040, .004], [.028, .009], [.010, .014], [.0075, .024], [.0085, .034], [.015, .043]], G),
             shell("bowl", [[.012, .040], [.036, .050], [.050, .064], [.056, .084], [.0575, .102]], .0028, G, floor=.006)]
    ice = [scoop("a", -.018, .075, .006, .027, "#f4687e", "", 0), scoop("b", .019, .074, .004, .026, "#e85670", "", 1),
           scoop("c", .001, .073, -.020, .025, "#ec5c75", "", 2), scoop("top", -.002, .108, .0, .031, "#f87488", "", 3)]
    return "Sorbet: three scoops of berry sorbet in a footed glass dish", [layer("Glass", "clear_glass", glass), layer("Food", "food", ice, rough=.75)], {"mount": "surface"}

@piece("frozen_yogurt")
def frozen_yogurt():
    # paper cup 9.6 cm across, 7 cm high; yogurt swirl to 13 cm
    K, Wh, Y = "#d6b286", "#f3efe6", "#faf5e6"
    cup = [shell("cup", [[.034, 0], [.046, .068]], .003, K, floor=.005, inside=Wh), torus("rim", [0, .068, 0], .046, .0028, Wh)]
    yog = [lathe("fill", [0, 0, 0], [[.033, .006], [.0425, .062], [.030, .070], [.012, .075]], Y), swirl("s", .073, .047, .025, .0135, Y, turns=2.3)]
    yog.append(tube("tip", [[0, .112, 0, .007], [.001, .126, 0, .004], [.008, .132, 0, .002]], Y, blend=.002))
    red, blue = [], []
    for i, az in enumerate((25, 112, 170, 318)):
        berry = [lathe("b", [0, -.019, 0], [[.002, 0], [.009, .006], [.0155, .020], [.0145, .031], [.008, .037]], "#dd3430"),
                 E("face", [0, .002, .0125], [.020, .028, .008], "#f8907c"), E("heart", [0, .004, .0162], [.007, .016, .003], "#fbe0d0")]
        x, z = .031*cs(az), .031*sn(az)
        red.append(grp(f"straw{i}", [grp("h", berry)], at=P(x, .083, z), rotate=[-20, round(90-az), 0]))
    for i, (az, q, y) in enumerate(((60, .035, .075), (84, .033, .078), (140, .036, .075), (0, .035, .075), (232, .033, .076), (280, .034, .075))):
        x, z = q*cs(az), q*sn(az)
        blue.append(grp(f"blue{i}", [ball("b", [x, y, z], .0170, "#43579a"), ball("crown", [x*1.06, y+.0078, z*1.06], .0058, "#1c2347", mode="sub", blend=.001)]))
    return "Frozen yogurt: paper cup with a soft swirl, halved strawberries and blueberries", [
        layer("Paper", "paper", cup), layer("Food_yogurt", "food", yog, rough=.45), layer("Fruit_strawberry", "fruit", red, rough=.35), layer("Fruit_blueberry", "fruit", blue, rough=.5)], {"mount": "surface"}

@piece("snow_cone")
def snow_cone():
    # white paper cone 12.5 cm high, 10 cm across, dome of shaved ice to 18 cm
    W = "#f4f2ec"
    cone = [shell("cone", [[.0045, 0], [.050, .125]], .0028, W, floor=.006), torus("rim", [0, .125, 0], .050, .0024, W)]
    cols = ("#ee7486", "#f4d554", "#86c96b", "#4fa8dc")
    edges = (-.07, -.020, .002, .024, .07)
    def band(x): return next(i for i in range(4) if x < edges[i+1])
    ice = [[] for _ in range(4)]
    for i in range(4):
        ice[i].append(grp(f"core{i}", [E("dome", [0, .126, 0], [.098, .100, .098], cols[i]), bx("slab", edges[i]-.0003, edges[i+1]+.0003, .124, .2, -.07, .07, cols[i], mode="intersect")]))
    N = 150
    for i in range(N):
        y = 1-(i+.5)/N*.96; q = math.sqrt(1-y*y); a = i*2.39996
        x, yy, z = .0475*q*math.cos(a), .128+.0485*y, .0475*q*math.sin(a)
        b = band(x)
        ice[b].append(ball(f"g{i}", [x, yy, z], .0075+.0038*((i*5) % 3)/2, cols[b], blend=.0032))
    return "Snow cone: rough dome of rainbow shaved ice in a pointed white paper cone", [
        layer("Paper", "paper", cone), *[layer(f"Ice_{n}", "ice", ice[i], rough=.5) for i, n in enumerate(("pink", "yellow", "green", "blue"))]], {"mount": "surface"}

@piece("chocolate_fountain")
def chocolate_fountain():
    # table fountain 42 cm: motor base, wide basin, three tiers and a crown, dry
    S_, D, K = "#c9ccd1", "#9da2a9", "#33343a"
    base = [lathe("motor", [0, 0, 0], [[.135, 0], [.145, .008], [.140, .046], [.110, .056]], S_),
            shell("basin", [[.105, .050], [.165, .064], [.185, .094], [.188, .100]], .007, S_, floor=.010, inside=D),
            torus("lip", [0, .099, 0], .184, .0055, S_)]
    col = [cyl("stem", [0, .205, 0], .020, .30, S_)]
    tiers = []
    for i, (R, y, h) in enumerate(((.108, .128, .060), (.082, .214, .052), (.060, .292, .046))):
        prof = [[R, y], [R*.99, y+h*.22], [R*.86, y+h*.55], [R*.55, y+h*.82], [.022, y+h]]
        tiers.append(grp(f"tier{i}", [lathe("dome", [0, 0, 0], prof, S_), lathe("under", [0, 0, 0], [[R-.006, y-.01], [R*.86-.009, y+h*.45], [.025, y+h*.72]], D, mode="sub")]))
        tiers.append(torus(f"bead{i}", [0, y+.004, 0], R-.002, .0048, S_))
        tiers.append(grp(f"spokes{i}", [bx("s", -.003, .003, y+h*.3, y+h*.55, 0, R-.008, D, repeat=rad(3, 0))]))
        tiers.append(cyl(f"collar{i}", [0, y+h, 0], .029, .012, S_, round=.3))
    crown = [shell("crown", [[.018, .352], [.034, .362], [.042, .385], [.047, .404]], .005, S_, floor=.008, inside=D), torus("crownlip", [0, .403, 0], .045, .0045, S_),
             cyl("spout", [0, .385, 0], .013, .050, S_, round=.3)]
    knob = [cyl("knob", [0, .028, .143], .016, .016, K, axis="z", round=.3), bx("mark", -.002, .002, .030, .044, .149, .153, S_)]
    return "Chocolate fountain: motor base with a knob, wide steel basin, three domed tiers on a column and a crown cup, empty", [
        layer("Steel", "stainless_steel", base+col+tiers+crown, rough=.25, metal=.75), layer("Plastic", "plastic", knob)], {
        "mount": "surface", "sockets": {"chocolate": {"for": "hot_chocolate", "at": [0, .08, 0], "size": .32}}}

@piece("box_of_chocolates")
def box_of_chocolates():
    # open square box 23 x 23 x 5 cm, 16 chocolates of five forms in a grid
    Bx, Gd, Tr = "#5e2c3c", "#e0bd66", "#4a2616"
    box_ = [bx("body", -.115, .115, 0, .042, -.115, .115, Bx, round=.03), bx("in", -.108, .108, .008, .1, -.108, .108, Tr, mode="sub")]
    lip = [bx("frame", -.1155, .1155, .040, .050, -.1155, .1155, Gd), bx("in", -.107, .107, 0, .1, -.107, .107, Gd, mode="sub")]
    walls = []
    for i in (-1, 0, 1):
        walls += [bx(f"wx{i}", i*.0538-.0016, i*.0538+.0016, .006, .037, -.109, .109, Tr), bx(f"wz{i}", -.109, .109, .006, .037, i*.0538-.0016, i*.0538+.0016, Tr)]
    choc = [[], [], []]
    def one(kind, n, x, z):
        y = .026
        if kind == 0:   # round with a piped spiral
            return 0, [E("b", [x, y, z], [.038, .040, .038], "#7a4024"), tube("sw", [[x-.010, y+.0185, z-.004, .0022], [x, y+.0215, z+.007, .0022], [x+.008, y+.020, z-.002, .0022], [x, y+.021, z-.006, .0022]], "#9a5a36")]
        if kind == 1:   # nut on top
            return 1, [E("b", [x, y, z], [.040, .034, .040], "#a86a40"), E("n1", [x-.005, y+.018, z], [.012, .010, .020], "#c99555", blend=.001), E("n2", [x+.005, y+.018, z], [.012, .010, .020], "#c99555", blend=.001)]
        if kind == 2:   # square with three bars
            return 0, [bx("b", x-.019, x+.019, .008, .043, z-.019, z+.019, "#83462a", round=.3)]+[rod(f"s{i}", (x-.012+d, .043, z+.012+d), (x+.012+d, .043, z-.012+d), .0022, "#83462a", round_=1) for i, d in enumerate((-.007, 0, .007))]
        if kind == 3:   # milk dome with a ring
            return 1, [E("b", [x, y, z], [.040, .038, .040], "#b0744a"), torus("r", [x, y+.0165, z], .009, .0028, "#b0744a")]
        return 2, [E("b", [x, y, z], [.038, .037, .038], "#e6cfa3")]+[ball(f"d{i}", [x+.007*cs(a), y+.0175, z+.007*sn(a)], .0062, "#e6cfa3") for i, a in enumerate((30, 150, 270))]
    kinds = (0, 1, 3, 2, 3, 2, 4, 0, 4, 0, 1, 3, 1, 3, 2, 4)
    for i, k in enumerate(kinds):
        x, z = (i % 4-1.5)*.0538, (i//4-1.5)*.0538
        m, s = one(k, i, x, z)
        choc[m].append(grp(f"c{i}", s))
    turn = [0, 22, 0]
    g = lambda n, s: grp(n, s, rotate=turn)
    return "Box of chocolates: open square box with a gold rim, dividers and sixteen chocolates of five kinds", [
        layer("Cardboard", "cardboard", [g("box", [grp("b", box_)])]), layer("Paper_gold", "paper", [g("lip", [grp("l", lip)])], rough=.35, metal=.6), layer("Paper_tray", "paper", [g("walls", walls)]),
        layer("Chocolate", "chocolate", [g("dark", choc[0])], rough=.3), layer("Chocolate_milk", "chocolate", [g("milk", choc[1])], rough=.3), layer("Chocolate_white", "chocolate", [g("white", choc[2])], rough=.35)], {"mount": "surface"}

@piece("chocolate_truffle")
def chocolate_truffle():
    # seven truffles 3.6 cm on an 18 cm plate
    D, M, L = "#723a20", "#94522e", "#d8a474"
    spots = ((-.048, .006, 0), (-.022, -.040, 1), (.024, -.042, 2), (.052, -.006, 3), (-.024, .038, 4), (.000, .000, 5), (.027, .037, 6))
    truffles, drizzle = [], []
    for x, z, k in spots:
        y = .0238; R = .0185
        truffles.append(ball(f"t{k}", [x, y, z], 2*R, (D, M, D, M, M, D, D)[k]))
        def on(az, el, q=R): return (x+q*cs(el)*cs(az), y+q*sn(el), z+q*cs(el)*sn(az))
        if k in (4, 5):   # parallel stripes
            for i, off in enumerate((-48, -18, 14, 44)):
                pts = []
                for t in (-64, -30, 0, 30, 64):
                    a, b = math.radians(t), math.radians(off)
                    q = R+.0002
                    u, v, w = q*math.sin(a), q*math.cos(a)*math.cos(b), q*math.cos(a)*math.sin(b)
                    pts.append([x+u*.8+w*.6, y+v, z-u*.6+w*.8, .0014])
                drizzle.append(tube(f"s{k}{i}", pts, L))
        elif k == 1:   # piped rosette
            for i in range(6):
                drizzle.append(tube(f"p{k}{i}", [[*on(i*60, 88), .0017], [*on(i*60+25, 65), .0017], [*on(i*60+10, 45), .0013]], L))
        elif k == 3:   # sprinkled with nuts
            for i in range(18):
                drizzle.append(ball(f"n{i}", list(on(i*137, 25+(i*23) % 65)), .0048, "#c49257"))
        elif k == 0:
            for i in range(14):
                drizzle.append(ball(f"m{i}", list(on(i*137+20, 30+(i*29) % 60)), .0042, "#8c5a37"))
        elif k == 6:
            drizzle.append(tube("z", [[*on(200, 40), .0014], [*on(120, 70), .0014], [*on(60, 62), .0014], [*on(20, 75), .0014], [*on(350, 40), .0014]], L))
    return "Chocolate truffles on a plate: seven round truffles with stripes, piping and chopped nuts", [
        layer("Ceramic", "ceramic", [plate("plate", .092)], finish="glazed"), layer("Chocolate", "chocolate", truffles, rough=.35), layer("Chocolate_decor", "chocolate", drizzle, rough=.4)], {"mount": "surface"}

EGG = [[.014, 0], [.027, .004], [.037, .016], [.0430, .040], [.0425, .058], [.0370, .082], [.0265, .103], [.0140, .1155], [.002, .120]]
def er(y): return next(a+(c-a)*(y-b)/(d-b) for (a, b), (c, d) in zip(EGG, EGG[1:]) if b <= y <= d+1e-9)

@piece("chocolate_egg")
def chocolate_egg():
    # moulded egg 12 cm high, 8.6 cm across, with raised bands and flowers
    C, Hi = "#a35c34", "#b56d42"
    body = [lathe("egg", [0, 0, 0], EGG, C)]
    deco = []
    for i, y in enumerate((.022, .092)):
        for dy in (-.0085, .0085):
            deco.append(torus(f"band{i}{'a' if dy < 0 else 'b'}", [0, y+dy, 0], er(y+dy)+.0001, .0016, Hi))
        pts = []
        n = 48
        for k in range(n+1):
            a = k*TAU/n; yy = y+.0048*math.sin(k*math.pi/3); q = er(yy)+.0002
            pts.append([q*math.cos(a), yy, q*math.sin(a), .0015])
        deco.append(tube(f"wave{i}", pts, Hi))
    def flower(n, az, y, s, petals):
        q = er(y)
        g = []
        for i in range(petals):
            a = i*360/petals
            g.append(grp(f"p{i}", [E("e", [0, .0092*s, 0], [.0052*s, .013*s, .0050], Hi)], rotate=[0, 0, a]))
        g.append(ball("mid", [0, 0, .001], .0085*s, Hi))
        slope = math.degrees(math.atan2(er(y-.008)-er(y+.008), .016))
        return grp(n, g, at=P(q*sn(az)*.985, y, q*cs(az)*.985), rotate=[round(-slope, 2), az, 0])
    for i, az in enumerate((0, 180)): deco.append(flower(f"big{i}", az, .056, 1.15, 10))
    for i, az in enumerate((74, -74)): deco.append(flower(f"small{i}", az, .056, .8, 4))
    return "Chocolate Easter egg: moulded egg with scalloped bands and raised flowers", [layer("Chocolate", "chocolate", body+deco, rough=.3)], {"mount": "surface"}

@piece("chocolate_bunny")
def chocolate_bunny():
    # moulded sitting rabbit 18 cm to the ear tips; side view from the picture: px 197 -> x 0, px y 318 -> y 0, .66 mm per px
    C = "#aa663c"; k = .008
    body = [E("haunch", [.022, .042, 0], [.082, .078, .060], C),
            E("back", [.006, .056, 0], [.066, .070, .052], C, blend=.014),
            E("chest", [-.016, .050, 0], [.052, .068, .048], C, blend=.014),
            E("neck", [-.022, .072, 0], [.040, .044, .040], C, blend=.012),
            E("head", [-.031, .096, 0], [.056, .050, .046], C, blend=.008),
            E("muzzle", [-.050, .087, 0], [.036, .030, .032], C, blend=.010),
            ball("tail", [.063, .032, 0], .030, C, blend=.003)]
    for s in (-1, 1):
        body += [E(f"cheek{s}", [-.038, .088, s*.012], [.028, .024, .020], C, blend=.006),
                 E(f"thigh{s}", [.026, .034, s*.022], [.062, .056, .026], C, blend=.003),
                 E(f"foot{s}", [.006, .0085, s*.024], [.068, .017, .022], C, blend=.003),
                 tube(f"leg{s}", [[-.022, .048, s*.014, .0115], [-.030, .028, s*.0145, .0095], [-.031, .012, s*.0145, .0090]], C, blend=.004),
                 E(f"paw{s}", [-.037, .0078, s*.0145], [.030, .0156, .019], C, blend=.004)]
    for s in (-1, 1):
        ear = [E("ear", [0, .040, 0], [.025, .090, .013], C), E("cup", [-.001, .044, s*.0085], [.013, .064, .009], "#935431", mode="sub", blend=.002)]
        body.append(grp(f"ear{s}", ear, at=[-.026+(.004 if s > 0 else -.001), .104, s*.0095], rotate=[s*7, 0, -16-(6 if s < 0 else 0)], blend=.004))
    for s in (-1, 1):
        body.append(grp(f"socket{s}", [torus("lid", [-.040, .1005, s*.0208], .0052, .0016, C, axis="z")]))
        body.append(ball(f"eye{s}", [-.040, .1005, s*.0205], [.008, .0075, .0055], "#70381c"))
        body.append(rod(f"nose{s}", (-.0675, .092, 0), (-.0655, .097, s*.0065), .0016, "#70381c", round_=1))
        for i, (x, y) in enumerate(((-.012, .0), (-.018, -.006))):
            body.append(rod(f"toe{s}{i}", (-.053, .014, s*(.0115+.006*i)), (-.046, .0165, s*(.0115+.006*i)), .0011, "#70381c", round_=1))
    body.append(rod("mouth", (-.066, .091, 0), (-.063, .081, 0), .0015, "#70381c", round_=1))
    body.append(bx("floor", -.2, .2, -.1, 0, -.2, .2, C, mode="sub"))
    return "Chocolate bunny: smooth moulded rabbit sitting, long ears up", [layer("Chocolate", "chocolate", [grp("bunny", body, rotate=[0, 28, 0])], rough=.28)], {"mount": "surface"}

BERRY = [[.006, 0], [.019, .004], [.0240, .014], [.0225, .028], [.0155, .042], [.0075, .052], [.0025, .056]]
def br(y): return next(a+(c-a)*(y-b)/(d-b) for (a, b), (c, d) in zip(BERRY, BERRY[1:]) if b <= y <= d+1e-9)

def berry(n, at, yaw, tilt):
    Rd, Ch, Wh, Gr = "#da332c", "#6a361c", "#f8e8c8", "#5c9c34"
    red = [lathe("fruit", [0, 0, 0], BERRY, Rd)]
    seeds = []
    for i in range(16):
        a = i*137.5; y = .006+.017*((i*7) % 16)/16; q = br(y)
        seeds.append(ball(f"s{i}", [q*cs(a), y, q*sn(a)], .0030, "#e8c56a"))
    coat = [lathe("coat", [0, 0, 0], [[br(.0255)+.0016, .0255], [br(.031)+.0016, .031], [br(.042)+.0016, .042], [br(.052)+.0016, .052], [.0036, .0578]], Ch)]
    drz = []
    for i, y in enumerate((.0295, .0355, .0415, .047)):
        pts = []
        for j, a in enumerate((185, 225, 270, 315, 355)):   # -z is up once it lies down
            yy = y+(j-2)*.0016; q = br(yy)+.0018
            pts.append([q*cs(a), yy, q*sn(a), .0012])
        drz.append(tube(f"d{i}", pts, Wh))
    leaves = [cyl("hub", [0, .001, 0], .009, .005, Gr, round=.4)]
    for i in range(7):
        a = i*360/7+12
        leaves.append(tube(f"l{i}", [[.004*cs(a), .001, .004*sn(a), .0035], [.017*cs(a+8), -.001, .017*sn(a+8), .0038], [.028*cs(a), -.007, .028*sn(a), .0012]], Gr, blend=.001))
    leaves.append(tube("stalk", [[0, 0, 0, .0030], [0, -.008, -.002, .0025], [0, -.014, -.008, .0022]], Gr))
    pose = dict(at=P(*at), rotate=[90+tilt, yaw, 0])
    w = lambda nm, s: grp(n+nm, [grp("shift", s, at=[0, -.028, 0])], **pose)
    return w("r", red), w("s", seeds), w("c", coat), w("d", drz), w("l", leaves)

@piece("chocolate_covered_strawberry")
def chocolate_covered_strawberry():
    # three berries 5.6 cm, dipped, on an 18 cm plate
    bs = [berry("a", (-.030, .032, .016), 50, 8), berry("b", (.032, .032, .018), -52, 8), berry("c", (.002, .036, -.032), 14, -30)]
    g = lambda i: [b[i] for b in bs]
    return "Chocolate covered strawberries: three berries half dipped, white drizzle and green hulls, on a plate", [
        layer("Ceramic", "ceramic", [plate("plate", .095)], finish="glazed"), layer("Fruit", "fruit", g(0), rough=.3), layer("Fruit_seeds", "fruit", g(1)),
        layer("Chocolate", "chocolate", g(2), rough=.28), layer("Chocolate_white", "chocolate", g(3), rough=.35), layer("Leaf", "leaf", g(4))], {"mount": "surface"}

def coin(n, at, c, hi, rot=(0, 0, 0), turn=0):
    g = [cyl("disc", [0, 0, 0], .019, .0056, c, round=.12),
         grp("face", [cyl("dish", [0, .0031, 0], .0158, .0022, c, mode="sub", round=0)], mode="sub"),
         torus("milled", [0, 0, 0], .0188, .0009, hi)]
    g = [g[0], cyl("dish", [0, .0031, 0], .0155, .0020, c, mode="sub", round=0), g[2]]
    for i in range(5):
        g.append(grp(f"ray{i}", [poly("k", [(0, -.0012), (.0038, .0036), (0, .0112), (-.0038, .0036)], 0, .0013, hi)], at=[0, .0016, 0], rotate=[-90, 72*i+turn, 0]))
    return grp(n, g, at=P(*at), rotate=list(rot))

@piece("chocolate_coins")
def chocolate_coins():
    # foil coins 3.8 cm, a stack of five with others round it
    G, Gh, Si, Sh, Cu, Ch = "#dba833", "#efc65a", "#c3c7cc", "#e2e5e8", "#a8663c", "#c4825a"
    gold = [coin(f"s{i}", (x, .0028+.0056*i, z), G, Gh, turn=i*31) for i, (x, z) in enumerate(((0, 0), (.002, -.001), (-.0015, .001), (.0025, .001), (-.001, -.002)))]
    gold += [coin("front", (.022, .0028, .036), G, Gh, turn=20), coin("lean", (-.012, .0085, .030), G, Gh, rot=(0, 0, 0)) if False else coin("back", (-.010, .0028, -.034), G, Gh, turn=50)]
    silver = [coin("sil", (-.032, .0028, .022), Si, Sh, turn=10), coin("sil2", (.033, .0028, -.024), Si, Sh, turn=40)]
    copper = [coin("cop", (-.036, .0028, -.012), Cu, Ch, turn=5), coin("cop2", (.036, .0028, .008), Cu, Ch, turn=55)]
    return "Chocolate coins in foil: a stack and loose coins with raised rims and stars", [
        layer("Chocolate_gold", "chocolate", gold, rough=.28, metal=.8, finish="gilded"), layer("Chocolate_silver", "chocolate", silver, rough=.3, metal=.8),
        layer("Chocolate_copper", "chocolate", copper, rough=.32, metal=.7)], {"mount": "surface"}

# ---------------------------------------------------------------- repairs
@piece("fencing_mask")
def fencing_mask():
    # fencing mask 37 cm with its bib: egg-shaped head part .22 wide, .30 high, .24 deep, stands on the bib
    W, W2, BK, MS, IN = "#efebdf", "#d5d0c3", "#222327", "#777d86", "#2b2d32"
    cy = .236; zr = -.012
    def face(n, g, c, **k):   # two ellipsoids meet in a soft middle ridge
        return grp(n, [E("l", [-.017, cy, 0], [.254+2*g, .300+2*g, .240+2*g], c), E("r", [.017, cy, 0], [.254+2*g, .300+2*g, .240+2*g], c, mode="intersect", blend=.006)], **k)
    def skin(n, g, t, c, *keep, **k): return grp(n, [face("o", g, c), face("i", g-t, c, mode="sub"), *keep], **k)
    def front(c): return bx("front", -.2, .2, 0, .5, zr, .2, c, mode="intersect")
    wires = grp("wires", [bx("v", -.0016, .0016, cy-.16, cy+.16, -.13, .13, MS, repeat=lin(23, 1, 1, .0100, 0, 0)),
                          bx("h", -.13, .13, cy-.0016, cy+.0016, -.13, .13, MS, repeat=lin(1, 31, 1, 0, .0100, 0))], mode="intersect")
    mesh = [skin("mesh", 0, .0045, MS, wires, front(MS))]
    back_dark = [skin("lining", -.0052, .003, IN, front(IN))]
    rim = [skin("rim", .0085, .020, BK, bx("slab", -.2, .2, 0, .5, zr-.011, zr+.009, BK, mode="intersect", round=.0))]
    crown = [skin("crown", .0005, .006, "#4a4d54", bx("zone", -.2, .2, .268, .5, -.092, zr, BK, mode="intersect"))]
    straps = [skin("strap_top", .003, .008, BK, bx("band", -.016, .016, .24, .5, -.2, zr, BK, mode="intersect")),
              skin("strap_back", .002, .008, BK, bx("slab", -.2, .2, .232, .256, -.2, zr, BK, mode="intersect"))]
    sides = [skin("flap", .002, .009, W, bx("zone", -.2, .2, .100, .232, -.088, zr-.008, W, mode="intersect"),
                  bx("open", -.066, .066, 0, .5, -.3, .3, W2, mode="sub"),
                  grp("stitch", [bx("s", -.2, .2, 0, .5, -.0745, -.0715, W2)], mode="seam", blend=.003))]
    pv = .122
    def wall(n, g, c, **k): return cyl(n, [0, -.07, -.070], .5, .5, c, **k) | {"size": [.250+2*g, .5, .280+2*g], "round": 0}
    apron = grp("apron", [wall("o", 0, W), wall("i", -.009, W2, mode="sub"),
                          bx("fr", -.2, .2, -.2, .03, -.01, .2, W, mode="intersect"),
                          cyl("u", [0, -.012, 0], .5, .5, W, axis="z", mode="intersect", blend=.006) | {"size": [.226, .5, .228]},
                          grp("quilt", [bx("v", -.0012, .0012, -.2, .03, -.2, .2, W2, mode="add", repeat=lin(3, 1, 1, .052, 0, 0)),
                                        bx("h", -.2, .2, -.0812, -.0788, -.2, .2, W2)], mode="seam", blend=.0038)], at=[0, pv, 0], rotate=[-17, 0, 0])
    bib = [grp("bib", [apron, face("inside", -.006, W2, mode="sub")])]
    hem = [skin("collar", .006, .014, W, bx("low", -.2, .2, .0, .128, zr, .2, W, mode="intersect"))]
    def rx(y, z): return .129*math.sqrt(1-((y-cy)/.152)**2-(z/.122)**2)-.017
    screws = [ball(f"rivet{i}{s}", [s*rx(y, -.040), y, -.040], .012, "#b9bcc2") for i, y in enumerate((.158, .205)) for s in (-1, 1)]
    return "Fencing mask: tall egg-shaped dark mesh face with a soft ridge, black padded rim, white quilted bib, side flaps, head straps, open behind", [
        layer("Steel", "steel", mesh+screws, rough=.4, metal=.7), layer("Steel_shade", "steel", back_dark, rough=.6, metal=.4),
        layer("Leather", "leather", rim+crown+straps), layer("Canvas", "canvas", bib+sides+hem)], {
        "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .2, -.03], "size": .2}}}

def outline(n, y0, g, z0, z1, c, **k):
    """Body outline grown by g, from z0 to z1: two bouts, sloping shoulders, waist circles that leave four corners."""
    zm, dz = (z0+z1)/2, z1-z0
    def oval(nm, x, u, a, b, **q): return cyl(nm, [x, y0+u, zm], .5, dz, c, axis="z", **q) | {"size": [2*a, q.pop("h", dz), 2*b]}
    return grp(n, [oval("lower", 0, .255, .336+g, .255+g), bx("belly", -.268-g, .268+g, y0+.20, y0+.74, z0, z1, c, blend=.02),
                   oval("upper", 0, .745, .268+g, .205+g, blend=.02), oval("shoulder", 0, .80, .150+g, .30+g, blend=.09),
                   *[cyl(f"waist{s}", [s*.372, y0+.545, zm], .5, dz+.2, c, axis="z", mode="sub") | {"size": [2*(.187-g), dz+.2, 2*(.135-g)]} for s in (-1, 1)]], **k)

@piece("double_bass")
def double_bass():
    # double bass 1.81 m: body 1.10 m x .67 m x .21 m on a 17 cm end pin, front at +z
    side, top, dk, back, BK = "#b4521f", "#da7a34", "#7e3812", "#a4481c", "#2a2220"
    y0 = .17; d = .095
    ribs = outline("ribs", y0, -.004, -d, d-.004, side)
    backp = outline("back", y0, .004, -d-.008, -d+.006, back)
    plate_ = grp("top", [outline("p", y0, .005, d-.008, d+.05, top),
                         E("arch", [0, y0+.52, d-.050], [.96, 1.72, .160], top, mode="intersect")])
    body = [ribs, backp, plate_, outline("cavity", y0, -.022, -d+.012, d-.010, "#1d0f07", mode="sub")]
    for s in (-1, 1):
        pts = [(.088, .560), (.108, .566), (.122, .550), (.126, .520), (.126, .485), (.130, .450), (.138, .420), (.150, .392), (.168, .383), (.182, .394)]
        cut = []
        for i, ((ax, au), (bx_, bu)) in enumerate(zip(pts, pts[1:])):
            a, b = (s*ax, y0+au), (s*bx_, y0+bu)
            L = math.dist(a, b); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
            w = .013 if i in (0, 8) else .019
            cut.append(box(f"seg{i}", P((a[0]+b[0])/2, (a[1]+b[1])/2, d+.02), P(L+w*.8, w, .11), "#160b05", rotate=[0, 0, round(ang, 2)], round=.0))
        cut += [cyl("eye_hi", [s*.088, y0+.556, d+.02], .0165, .11, "#160b05", axis="z"), cyl("eye_lo", [s*.182, y0+.398, d+.02], .0205, .11, "#160b05", axis="z"),
                box("nick_in", [s*.108, y0+.478, d+.02], [.016, .008, .11], "#160b05"), box("nick_out", [s*.146, y0+.478, d+.02], [.016, .008, .11], "#160b05")]
        body.append(grp(f"fhole{s}", cut, mode="sub"))
    wood = [grp("body", body)]
    top_y = y0+1.10; nut = 1.615; byb = y0+.47
    zn = d+.062; zf = d+.118; zbr = d+.150
    def tilted(n, ya, za, yb, zb, wa, wb, th, c):
        """Flat tapered bar whose front face runs from (ya, za) to (yb, zb)."""
        L = math.hypot(yb-ya, zb-za); ang = math.degrees(math.atan2(zb-za, yb-ya))
        return grp(n, [poly("p", [(-wa/2, -L/2), (wa/2, -L/2), (wb/2, L/2), (-wb/2, L/2)], -th, 0, c)], at=P(0, (ya+yb)/2, (za+zb)/2), rotate=[round(ang, 3), 0, 0])
    wood += [tilted("neck", top_y-.06, zf-.040, nut, zn-.022, .070, .054, .046, side),
             bx("heel", -.035, .035, top_y-.085, top_y+.020, -d, d+.02, side, round=.25),
             rod("neck_round", (0, top_y-.01, d+.022), (0, nut, d+.026), .023, side),
             grp("pegbox", [bx("b", -.030, .030, nut-.005, 1.745, d-.005, d+.062, side, round=.15),
                            bx("slot", -.012, .012, nut+.02, 1.725, d+.012, d+.1, "#2a1409", mode="sub")]),
             scroll(1.764, d+.020, .047, side, dk)]
    dark = [tilted("fingerboard", y0+.63, zf, nut, zn, .098, .056, .022, BK),
            bx("nut", -.029, .029, nut-.008, nut+.010, d+.03, zn+.006, "#141010"),
            poly("tail", [(-.026, y0+.085), (.026, y0+.085), (.064, y0+.315), (-.064, y0+.315)], d+.052, d+.074, BK),
            rod("gut_l", (-.015, y0+.10, d+.058), (-.012, y0+.004, d+.02), .007, "#141010", round_=1),
            rod("gut_r", (.015, y0+.10, d+.058), (.012, y0+.004, d+.02), .007, "#141010", round_=1),
            bx("saddle", -.04, .04, y0-.008, y0+.02, d*.3, d+.022, "#141010", round=.2),
            cyl("socket", [0, y0-.010, 0], .030, .05, BK, round=.3)]
    ivory = [grp("bridge", [poly("b", [(-.085, d+.01), (.085, d+.01), (.052, zbr), (-.052, zbr)], 0, 1, "#e0bd83") | {}], at=[0, 0, 0])]
    # the bridge stands across the strings: a plate in x-z, 14 mm thick in y
    bridge = [bx("plate", -.082, .082, byb-.007, byb+.007, d+.012, zbr, "#e0bd83"),
              cyl("waist_l", [-.085, byb, d+.085], .034, .05, "#e0bd83", mode="sub"), cyl("waist_r", [.085, byb, d+.085], .034, .05, "#e0bd83", mode="sub"),
              cyl("feet", [0, byb, d+.022], .040, .05, "#e0bd83", mode="sub"),
              cyl("heart", [0, byb, d+.098], .014, .05, "#e0bd83", mode="sub"),
              cyl("crown_l", [-.094, byb, zbr+.008], .040, .05, "#e0bd83", mode="sub"), cyl("crown_r", [.094, byb, zbr+.008], .040, .05, "#e0bd83", mode="sub")]
    ivory = [grp("bridge", bridge)]
    steel = []
    for i, x in enumerate(spread(4, 1)):
        p = [(x*.085, y0+.31, d+.074), (x*.095, byb, zbr+.002), (x*.042, nut, zn+.005), (x*.028, nut+.025+i*.022, d+.035)]
        for j, (a, b) in enumerate(zip(p, p[1:])): steel.append(rod(f"str{i}_{j}", a, b, .0036, "#dfe3e8", round_=1))
    for i, (s, y) in enumerate(((1, 1.640), (-1, 1.665), (1, 1.690), (-1, 1.715))):
        steel += [bx(f"plate{i}", min(s*.028, s*.036), max(s*.028, s*.036), y-.016, y+.016, d+.008, d+.046, "#b9a06a"),
                  rod(f"shaft{i}", (0, y, d+.028), (s*.060, y, d+.028), .007, "#c6c9ce"),
                  E(f"key{i}", [s*.070, y, d+.028], [.026, .042, .014], "#c6c9ce")]
    steel += [rod("pin", (0, .015, 0), (0, y0-.02, 0), .012, "#c6c9ce"), lathe("tip", [0, 0, 0], [[.006, 0], [.020, .014], [.016, .030]], "#2a2a2c")]
    return "Double bass 1.8 m on its end pin: sloping shoulders, waist with corners, broad lower bout, arched top with f-holes, bridge, tailpiece, four strings, scroll with machine tuners", [
        layer("Wood", "wood", wood+ivory, finish="varnished", hollow=True), layer("Wood_dark", "wood", dark, rough=.4), layer("Steel", "steel", steel, rough=.3, metal=.7)]

run(__file__)
