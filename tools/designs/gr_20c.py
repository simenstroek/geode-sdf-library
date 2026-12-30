"""Grow sheet 20, rows 5 and 6: meat, pies and seafood meals, chowder, risotto; repair of the VR headset."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_19d import rrect
OUT.clear()

CHINA, RIM = "#ece7dc", "#b48a62"
TAGS = {"mount": "surface", "setting": ["kitchen"]}


def plate(R, rz=1.0, at=(0, 0, 0)):
    """Shallow plate with a brown rim, its well's floor at .008; rz < 1: oval."""
    def disc(n, prof, c, **k): return lathe(n, [0, 0, 0], prof, c, **k)
    if rz == 1.0:
        body = grp("plate", [disc("body", [[.62*R, 0], [.67*R, .003], [.97*R, .014], [R, .019]], CHINA),
                             disc("well", [[.66*R, .008], [.77*R, .0105], [.93*R, .018], [.95*R, .032]], CHINA, mode="sub")])
        return [grp("plate_at", [body, torus("rim", [0, .0185, 0], R-.0032, .0033, RIM)], at=list(at))]
    ov = lambda n, r, y0, y1, c, **k: S("cylinder", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r*rz], c, **k)
    return [grp("plate_at", [grp("plate", [ov("body", R, 0, .018, CHINA, round=.3), ov("well", R-.014, .008, .03, CHINA, mode="sub")]),
                             grp("rim", [ov("out", R, .015, .0205, RIM, round=.3), ov("in", R-.008, 0, .03, RIM, mode="sub")])], at=list(at))]


def at_(n, shapes, x, y, z, a=0, tilt=0, roll=0, **k):
    """Shapes moved to (x, y, z) and turned a degrees about y."""
    g = grp(n, shapes, at=P(x, y, z), **k)
    if tilt or a or roll:
        inner = grp(n+"_tip", shapes, rotate=[tilt, 0, roll]) if (tilt or roll) else None
        g = grp(n, [inner] if inner else shapes, at=P(x, y, z), rotate=[0, a, 0], **k)
    return g


def oval(n, at, x, y, z, c, round_=.4, **k): return S("cylinder", n, list(at), [x, y, z], c, round=round_, **k)


def lemon(n, x, z, a):
    """Lemon wedge lying on its peel, the cut face tipped toward the front."""
    peel = grp("peel", [ball("skin", [0, 0, 0], [.066, .046, .052], "#efc52f"), bx("cut", -.05, .05, 0, .05, -.05, .05, "#efc52f", mode="sub")])
    face = [oval("pith", [0, .0002, 0], .06, .0022, .046, "#f7edc4"), oval("pulp", [0, .0008, 0], .05, .0026, .036, "#f3d95a")]
    ribs = [box("rib", [0, .002, 0], [.0022, .002, .03], "#f7edc4", rotate=[0, q, 0]) for q in (-55, 0, 55)]
    return at_(n, [peel, *face, *ribs], x, .028, z, a, tilt=32)


def ramekin(n, x, z, fill=None, fc=None):
    cup = shell("cup", [[.026, 0], [.03, .006], [.036, .032]], .0042, "#f4f2ec", floor=.006)
    s = [at_(n, [cup], x, .007, z)]
    if fill is None: return s, []
    dip = [lathe("dip", [0, 0, 0], [[.0245, .004], [.032, .027], [.022, .033], [.003, .035]], fc), ball("swirl", [.006, .033, .002], [.022, .01, .018], fc, blend=.006)]
    return s, [at_(n+"_dip", dip, x, .007, z)]


def herb(n, x, y, z, a, c="#4f7d35", s=1.0):
    """Sprig: a stem with short needles."""
    k = [rod("stem", [-.04*s, 0, 0], [.04*s, .003, 0], .0022, "#5f7a38", round_=1)]
    for i, t in enumerate((-.028, -.008, .012, .03)):
        for q in (1, -1):
            k.append(rod(f"leaf{i}{q}", [t*s, .001, 0], [(t+.017)*s, .005, q*.015*s], .003, c, round_=1))
    return at_(n, k, x, y, z, a)


@piece("chicken_leg")
def chicken_leg():
    # leg quarter 19 cm on a 27 cm plate: broad thigh left, drumstick rising to the knuckle back right
    A, D, B = "#c8781f", "#a4540f", "#d99a48"
    meat = [spl("thigh", [[-.084, .028, .04, .018], [-.054, .042, .036, .04], [-.016, .04, .034, .035], [.008, .034, .016, .02]], A, blend=.012),
            ball("heel", [-.066, .028, .052], [.062, .044, .052], A, blend=.014),
            spl("drum", [[-.012, .033, .034, .02], [.028, .042, .004, .029], [.05, .045, -.032, .015], [.07, .058, -.06, .0088]], A, blend=.005),
            ball("knob", [.078, .064, -.067], [.024, .023, .022], D, blend=.004), ball("knob2", [.066, .062, -.071], .019, D, blend=.004)]
    patches = [ball("brown1", [-.056, .078, .03], [.046, .014, .036], D, blend=.008), ball("brown2", [.028, .067, .004], [.032, .012, .032], D, blend=.008),
               ball("light", [-.02, .07, .05], [.034, .012, .024], B, blend=.008)]
    return "Roast chicken leg quarter on a plate", [layer("Ceramic", "ceramic", plate(.135), finish="glazed"),
                                                     layer("Poultry", "poultry", [fine("leg", meat+patches, 10)], rough=.4, finish="glazed")], TAGS


def wing(n, x, y, z, a, c, roll=0):
    """One wing: club drumette, elbow, broad flat forearm and the thin tip, open at a wide angle."""
    flat = lambda nm, at, size, turn: box(nm, at, size, c, round=.85, rotate=[0, turn, 0], blend=.006)
    k = [spl("drumette", [[-.058, .004, -.004, .0125], [-.042, .003, -.006, .0185], [-.016, .001, -.003, .0105], [.002, 0, 0, .0095]], c, blend=.004),
         flat("flat", [.022, -.002, .012], [.055, .019, .028], -30),
         spl("tip", [[.04, -.002, .022, .0085], [.06, -.004, .03, .0055], [.074, -.006, .028, .0026]], "#86360b", blend=.003),
         ball("joint", [.001, 0, .001], .023, c, blend=.006),
         ball("shine", [-.038, .019, -.006], [.024, .007, .012], "#d9791f", blend=.004), ball("shine2", [.022, .008, .012], [.022, .006, .011], "#d9791f", blend=.004)]
    return at_(n, [fine("wing", k, 11)], x, y, z, a, roll=roll)


@piece("chicken_wings")
def chicken_wings():
    # five glazed wings about 13 cm each heaped on a 27 cm plate
    w = [wing("w1", -.052, .026, -.006, 68, "#a2440f"), wing("w2", .0, .026, -.022, -108, "#c2641a"), wing("w3", .052, .026, .004, 76, "#a2440f"),
         wing("w4", -.022, .05, .004, 22, "#c2641a", -6), wing("w5", .024, .051, .03, -34, "#b65414", 6)]
    return "Plate of glazed chicken wings", [layer("Ceramic", "ceramic", plate(.135), finish="glazed"), layer("Poultry", "poultry", w, rough=.3, finish="glazed")], TAGS


def nugget(n, x, y, z, a, c, tilt=0, roll=0):
    k = [ball("a", [0, 0, 0], [.05, .023, .04], c)]
    for i, (px, pz, d) in enumerate([(.014, .005, .026), (.006, -.01, .023), (-.014, -.005, .027), (-.01, .009, .022)]):
        k.append(ball(f"lump{i}", [px, .001*(i % 3-1), pz], [d, d*.9, d], c, blend=.008))
    return at_(n, k, x, y, z, a, tilt=tilt, roll=roll)


@piece("chicken_nuggets")
def chicken_nuggets():
    # nuggets 6 cm, seven on a 25 cm plate, one broken in two showing white meat
    A, B = "#e09a2e", "#cf8623"
    whole = [nugget("n1", -.052, .019, -.026, 20, A), nugget("n2", .004, .019, -.058, -35, B), nugget("n3", .056, .019, -.018, 50, B),
             nugget("n4", -.062, .019, .03, -15, B), nugget("n5", -.006, .032, -.018, 75, A, tilt=8)]
    halves, inner = [], []
    for i, (x, z, a) in enumerate([(-.012, .048, -35), (.048, .032, 35)]):
        cut = grp("half", [nugget("body", 0, 0, 0, 0, A), bx("off", .006, .06, -.03, .03, -.04, .04, A, mode="sub")])
        halves.append(at_(f"half{i}", [cut], x, .02, z, a-60 if i == 0 else a-95))
        inner.append(at_(f"white{i}", [oval("face", [.0058, 0, 0], .017, .0018, .032, "#f1dfbc", rotate=[0, 0, 90])], x, .02, z, a-60 if i == 0 else a-95))
    return "Plate of chicken nuggets, one broken open", [layer("Ceramic", "ceramic", plate(.125), finish="glazed"), layer("Bread", "bread", whole+halves, rough=.85), layer("Poultry", "poultry", inner)], TAGS


def slice_(n, x, y, z, a, L, W, crust, meat, roll=0, tilt=0, streak=None):
    k = [oval("crust", [0, 0, 0], L, .009, W, crust, .6), oval("meat", [0, .0008, 0], L-.012, .0094, W-.012, meat, .6)]
    if streak: k.append(oval("streak", [.004, .0052, .002], L*.42, .0016, .006, streak, .8, rotate=[0, 24, 0]))
    return at_(n, k, x, y, z, a, tilt=tilt, roll=roll)


@piece("turkey_dinner")
def turkey_dinner():
    # 28 cm plate: four carved slices fanned right, stuffing left, mash with a gravy well at the back, cranberry in front
    meat = [slice_(f"slice{i}", x, .022+i*.002, z, 62, .096, .06, "#b4702c", "#f0d9b8", roll=-18, streak="#e2c29c") for i, (x, z) in enumerate([(.092, -.05), (.066, -.022), (.04, .008), (.012, .04)])]
    stuff = []
    for i, (x, y, z, d) in enumerate([(-.092, .02, -.012, .032), (-.066, .019, -.022, .03), (-.05, .02, .006, .03), (-.076, .02, .016, .034), (-.1, .018, .016, .028), (-.058, .019, .03, .028),
                                      (-.08, .039, -.002, .03), (-.064, .037, .006, .028), (-.092, .034, .012, .024), (-.072, .036, -.02, .024), (-.074, .053, .004, .022)]):
        stuff.append(ball(f"crumb{i}", [x, y, z], [d, d*.86, d*.93], "#d6a752" if i % 3 else "#bd8838"))
        stuff.append(ball(f"crust{i}", [x+d*.2, y+d*.22, z+d*.12], d*.55, "#d6a752" if i % 3 else "#bd8838", blend=.003))
    mash = [ball("mound", [-.012, .016, -.07], [.1, .05, .074], "#f1dc9c"), ball("lobe", [.018, .014, -.072], [.06, .038, .056], "#f1dc9c", blend=.012),
            bx("base", -.07, .06, -.05, .008, -.12, -.02, "#f1dc9c", mode="sub"), ball("well", [-.012, .046, -.064], [.046, .026, .036], "#e7cc86", mode="sub", blend=.006)]
    berry = [ball(f"berry{i}", [x, y, z], d, "#9c1c30" if i % 2 else "#b12a3c") for i, (x, y, z, d) in enumerate([(-.056, .016, .062, .022), (-.038, .016, .07, .02), (-.048, .016, .08, .019), (-.064, .015, .077, .017), (-.048, .027, .07, .017)])]
    berry.append(ball("jelly", [-.052, .009, .071], [.052, .012, .038], "#9c1c30"))
    return "Turkey dinner: carved slices, stuffing, mash and cranberry", [
        layer("Ceramic", "ceramic", plate(.14), finish="glazed"), layer("Poultry", "poultry", meat), layer("Bread", "bread", stuff, rough=.9),
        layer("Vegetable", "vegetable", mash), layer("Fruit", "fruit", berry, rough=.25)], {**TAGS, "sockets": {"gravy": {"for": "stew", "at": [-.012, .037, -.064], "size": .036}}}


def turned(n, shapes, x, y, z, a): return grp(n, shapes, at=P(x, y, z), rotate=[0, a, 0])


@piece("christmas_ham")
def christmas_ham():
    # glazed ham 22 cm, rind scored in diamonds with cloves, cut face with the bone turned to the front right, three slices
    G, D = "#a8481a", "#5a2a14"
    RX, RY, RZ, X0 = .118, .072, .072, .042
    def surf(x, a): q = math.sqrt(max(1-(x/RX)**2, 0)); return [x, RY*q*cs(a), RZ*q*sn(a)]
    score = []
    for i, q in enumerate((45, -45)):
        score.append(grp(f"score{i}", [grp("one", [box("plane", [0, 0, 0], [.0024, .22, .4], D, rotate=[0, q, 0])], repeat=lin(9, 1, 1, .036, 0, 0))], mode="seam", blend=.0045))
    body = grp("ham", [ball("rind", [0, 0, 0], [2*RX, 2*RY, 2*RZ], G), *score,
                       bx("face", X0, .2, -.1, .1, -.1, .1, "#c77a58", mode="sub"), bx("under", -.2, .2, -.1, -.058, -.1, .1, G, mode="sub")])
    cloves = [ball(f"clove{i}", surf(x, a), .0095, D) for i, (x, a) in enumerate([(-.066, -18), (-.066, 36), (-.03, 4), (-.03, 58), (-.03, -48), (.006, 30), (.006, -20), (.012, 66)])]
    q = math.sqrt(1-(X0/RX)**2); fy, fz = 2*RY*q, 2*RZ*q
    face = [oval("fat", [X0+.0002, .004, 0], fy-.016, .0022, fz-.008, "#f3d9c4", .2, rotate=[0, 0, 90]),
            oval("pink", [X0+.0008, .002, 0], fy-.028, .0028, fz-.022, "#d8707a", .2, rotate=[0, 0, 90]),
            box("streak", [X0+.0022, .022, -.012], [.0016, .006, .046], "#eeb4b0", round=.5, rotate=[18, 0, 0]),
            box("streak2", [X0+.0022, -.022, .012], [.0016, .005, .04], "#eeb4b0", round=.5, rotate=[-24, 0, 0])]
    bone = [cyl("bone", [X0+.004, .0, .012], .01, .012, "#efe3c6", axis="x", round=.25), cyl("marrow", [X0+.0102, .0, .012], .0045, .003, "#b4785a", axis="x")]
    A = -14; ham = lambda n, s: turned(n, s, -.04, .066, -.022, A)
    slices = [slice_(f"slice{i}", x, .014+i*.0065, z, 38, .1, .056, "#9a3c18", "#da7d84", streak="#f3d9c4") for i, (x, z) in enumerate([(.098, .046), (.084, .04), (.07, .032)])]
    garnish = [herb("rosemary", -.066, .016, .072, -28), herb("rosemary2", .05, .02, -.08, 25)]
    return "Glazed Christmas ham with cloves, cut face and bone, carved slices and rosemary", [
        layer("Ceramic", "ceramic", plate(.175, .76), finish="glazed"), layer("Pork", "pork", [ham("body", [body]), ham("cut", face), *slices], rough=.35, finish="glazed"),
        layer("Bone", "bone", [ham("bone", bone)]), layer("Spice", "spice", [ham("cloves", cloves)]), layer("Herb", "herb", garnish)], TAGS


@piece("roast_beef")
def roast_beef():
    # tied roast 18 cm, dark crust, rosy cut face to the front right, two carved slices
    C, D = "#6e3a20", "#3f1f10"
    X0 = .052
    loaf = [box("loaf", [-.012, 0, 0], [.185, .096, .11], C, round=.75), ball("swell", [-.03, .012, 0], [.12, .1, .112], C, blend=.02),
            grp("string", [box("tie", [-.062, 0, 0], [.0045, .2, .2], D)], mode="seam", blend=.005, repeat=lin(3, 1, 1, .042, 0, 0)),
            box("lengthwise", [-.02, .05, -.004], [.2, .05, .004], D, mode="seam", blend=.004),
            bx("face", X0, .2, -.1, .1, -.1, .1, "#8a4a30", mode="sub"), bx("under", -.2, .2, -.1, -.042, -.1, .1, C, mode="sub")]
    face = [oval("ring", [X0+.0002, .004, 0], .074, .0022, .09, "#a5705a", .15, rotate=[0, 0, 90]),
            oval("pink", [X0+.0008, .003, 0], .064, .0028, .078, "#cc535c", .15, rotate=[0, 0, 90]),
            oval("red", [X0+.0016, -.004, .006], .028, .003, .046, "#b63a48", .15, rotate=[0, 0, 90])]
    A = -16; beef = lambda n, s: turned(n, s, -.028, .05, -.022, A)
    slices = [slice_(f"slice{i}", x, .014+i*.007, z, 42, .092, .056, "#5c2c18", "#c4555c") for i, (x, z) in enumerate([(.09, .046), (.07, .03)])]
    return "Roast beef with a rosy cut face, two slices and rosemary", [
        layer("Ceramic", "ceramic", plate(.14), finish="glazed"), layer("Beef", "beef", [beef("body", [grp("roast", loaf)]), beef("cut", face), *slices], rough=.45),
        layer("Herb", "herb", [herb("rosemary", -.05, .106, -.018, 20, s=.8)])], TAGS


@piece("ribs")
def ribs():
    # rack of six ribs 23 x 12 cm, glazed, arched, bone ends out of the front
    G, H, B = "#8c3114", "#b04c1c", "#ecdfbd"
    slab = [box("slab", [0, .03, -.004], [.222, .04, .108], G, round=.5), ball("arch", [0, .03, -.004], [.23, .066, .14], G, blend=.014)]
    bones, glaze = [], []
    for i in range(6):
        x = -.0925+i*.037; y = .045+.009*math.sin(math.pi*(i+.5)/6)
        slab.append(spl(f"rib{i}", [[x, y-.009, -.052, .0125], [x, y+.001, -.012, .0145], [x, y-.001, .024, .0145], [x, y-.012, .05, .0125]], G, blend=.006))
        bones.append(rod(f"bone{i}", [x, .027, .036], [x, .019, .084], .0085, B, round_=.3))
        bones.append(ball(f"knuckle{i}", [x, .019, .083], [.02, .018, .015], B, blend=.003))
        glaze.append(ball(f"shine{i}", [x, y+.0138, -.006], [.015, .006, .056], H, blend=.003))
    cuts = [grp("grooves", [box("cut", [-.074, .072, 0], [.0035, .03, .16], "#4e1806")], mode="seam", blend=.006, repeat=lin(5, 1, 1, .037, 0, 0)),
            bx("under", -.2, .2, -.05, .009, -.2, .2, G, mode="sub")]
    return "Rack of glazed pork ribs on a plate", [layer("Ceramic", "ceramic", plate(.15), finish="glazed"),
        layer("Pork", "pork", [turned("rack", [fine("meat", slab+cuts+glaze, 10)], 0, 0, -.006, 22)], rough=.3, finish="glazed"), layer("Bone", "bone", [turned("bones", bones, 0, 0, -.006, 22)])], TAGS


def sector(n, a0, a1, c, **k):
    """Upright wedge of space between the angles a0 and a1 (from +x toward +z), out from the origin."""
    half = lambda nm, a, s, **q: grp(nm, [box("half", [0, .05, s*.2], [.4, .3, .4], c)], rotate=[0, -a, 0], **q)
    return grp(n, [half("from", a0, 1), half("to", a1, -1, mode="intersect")], **k)


CR, CR2 = "#e3a84e", "#c07a2c"


def crimp(n, R, y, count=30):
    return grp(n, [box("fold", [0, 0, 0], [.02, .016, .0155], CR, round=.85, rotate=[0, 38, 0])], at=[0, y, 0], repeat=rad(count, R))


def slits(y):
    return [grp(f"slit{i}", [box("cut", [.022, y, 0], [.034, .022, .0055], "#7a4518", round=.6)], rotate=[0, q, 0], mode="sub") for i, q in enumerate((80, 200, 320))]


@piece("meat_pie")
def meat_pie():
    # 22 cm pie in a fluted foil tin, one 60 degree wedge drawn out to the front right
    F = "#94572c"
    def pastry():
        return [grp("case", [lathe("wall", [0, 0, 0], [[.09, .004], [.106, .044]], "#d8a255"), lathe("room", [0, 0, 0], [[.08, .012], [.095, .06]], "#e8c27a", mode="sub")]),
                lathe("lid", [0, 0, 0], [[.108, .042], [.104, .05], [.075, .058], [.035, .062], [.002, .063]], CR), crimp("crimp", .103, .047)]
    def filling():
        lumps = [ball(f"mince{i}", [r*cs(a), y, r*sn(a)], .014, "#8d522c" if i % 2 else "#683a1e") for i, (r, a, y) in enumerate(
            [(.03, 30, .024), (.05, 30, .033), (.07, 30, .022), (.084, 30, .034), (.028, 90, .034), (.048, 90, .022), (.068, 90, .033), (.084, 90, .023)])]
        return [cyl("fill", [0, .028, 0], .09, .034, F), *lumps]
    cut = lambda: sector("gap", 30, 90, F, mode="sub")
    main_p = grp("pie", pastry()+slits(.064)+[cut()], at=[0, .003, 0]); main_f = grp("pie_fill", filling()+[cut()], at=[0, .003, 0])
    move = dict(at=[.048, -.003, .136], rotate=[0, 89, 0])
    out_p = grp("slice", [grp("cut_p", pastry()+[sector("keep", 31, 89, CR, mode="intersect")])], **move); out_f = grp("slice_fill", [grp("cut_f", filling()+[sector("keep", 31, 89, F, mode="intersect")])], **move)
    tin = [grp("tin", [lathe("pan", [0, 0, 0], [[.094, 0], [.114, .03], [.118, .033]], "#aeb4ba"), lathe("room", [0, 0, 0], [[.09, .004], [.111, .033], [.113, .04]], "#aeb4ba", mode="sub"),
                        grp("flutes", [cyl("flute", [0, .012, 0], .0045, .05, "#aeb4ba")], mode="sub", repeat=rad(44, .1115))])]
    return "Meat pie in a foil tin with one wedge cut out", [layer("Bread", "bread", [main_p, out_p], rough=.55, finish="glazed"), layer("Beef", "beef", [main_f, out_f]), layer("Aluminium", "aluminium", tin)], TAGS


@piece("chicken_pot_pie")
def chicken_pot_pie():
    # round white casserole 23 cm with two ear handles, crimped lid with a wedge out showing chicken, potato, carrot and peas
    W = "#f0ebe0"
    dish = [shell("pot", [[.082, 0], [.095, .008], [.106, .04], [.11, .064]], .008, W, floor=.01),
            grp("flutes", [cyl("flute", [0, .028, 0], .006, .044, W, round=.8)], mode="sub", repeat=rad(28, .1075)),
            bx("ear", .098, .14, .047, .062, -.034, .034, W, round=.6, mirror="x", blend=.006)]
    fill = [cyl("sauce", [0, .032, 0], .097, .046, "#e6c98a")]
    for i, (r, a, d, c) in enumerate([(.028, 42, .028, "#f3e2bd"), (.056, 34, .026, "#f6ead0"), (.08, 44, .024, "#e88a2a"), (.05, 62, .024, "#e9cf7e"), (.078, 70, .028, "#f6ead0"),
                                     (.035, 78, .02, "#e88a2a"), (.066, 52, .016, "#6f9a3a"), (.085, 57, .022, "#f3e2bd"), (.04, 55, .016, "#6f9a3a"), (.062, 80, .016, "#6f9a3a")]):
        fill.append(box(f"bit{i}", [r*cs(a), .056, r*sn(a)], [d, d*.8, d*.9], c, round=.55, rotate=[0, i*37 % 90, i*13 % 20]))
    lid = [lathe("lid", [0, 0, 0], [[.108, .062], [.105, .07], [.075, .078], [.035, .083], [.002, .084]], CR), crimp("crimp", .106, .068, 32), *slits(.085), sector("gap", 22, 90, CR2, mode="sub")]
    return "Chicken pot pie in a casserole, wedge of crust taken out", [layer("Ceramic", "ceramic", dish, finish="glazed"), layer("Bread", "bread", lid, rough=.55, finish="glazed"),
                                                                        layer("Poultry", "poultry", fill)], TAGS


@piece("shepherds_pie")
def shepherds_pie():
    # white baking dish 26 x 19 cm with end handles, browned mash, a spoonful taken at the front showing mince
    W, M, Br = "#f0ebe0", "#f4dc8e", "#d58f30"
    dish = [bx("body", -.122, .122, 0, .064, -.092, .092, W, round=.35), bx("room", -.111, .111, .01, .09, -.081, .081, "#ded8ca", mode="sub", round=.2),
            bx("ear", .11, .152, .042, .058, -.048, .048, W, round=.5, mirror="x"), bx("ear_hole", .128, .14, .03, .07, -.03, .03, W, mode="sub", round=.4, mirror="x")]
    scoop = lambda: ball("scoop", [.035, .072, .082], [.12, .075, .09], "#6e3d1e", mode="sub", blend=.008)
    mince = [bx("meat", -.111, .111, .008, .052, -.081, .081, "#8a4c24")]
    for i, (x, y, z) in enumerate([(.0, .042, .062), (.022, .036, .07), (.046, .042, .06), (.068, .046, .066), (.03, .048, .048), (.054, .034, .074), (.012, .046, .05), (.078, .046, .048)]):
        mince.append(ball(f"lump{i}", [x, y+.01, z], .023, "#b06a30" if i % 2 else "#7c3f1a"))
    mince.append(grp("keep_lumps", [ball("hole", [.035, .084, .082], [.11, .044, .082], "#8a4c24")], mode="sub"))
    mash = [bx("mash", -.112, .112, .045, .076, -.082, .082, M, round=.55), ball("swell", [-.022, .068, -.012], [.18, .038, .134], M, blend=.014),
            grp("fork", [box("line", [-.075, .088, 0], [.004, .012, .17], "#e2b852", rotate=[0, 28, 0])], mode="seam", blend=.0025, repeat=lin(6, 1, 1, .031, 0, 0)), scoop()]
    crust = [grp("edge", [bx("outer", -.113, .113, .058, .0705, -.083, .083, Br, round=.55), bx("inner", -.096, .096, .03, .1, -.066, .066, Br, mode="sub", round=.4)])]
    for i, (x, z, s) in enumerate([(-.055, -.03, .05), (.02, -.042, .036), (.062, -.012, .03), (-.032, .03, .032), (-.078, .012, .028), (.002, .002, .022)]):
        crust.append(ball(f"toast{i}", [x, (.0855, .083, .079, .082, .076, .086)[i], z], [s, .0075, s*.7], Br))
    crust.append(scoop())
    return "Shepherd's pie in a baking dish, a spoonful taken out", [layer("Ceramic", "ceramic", dish, finish="glazed"), layer("Beef", "beef", mince), layer("Vegetable", "vegetable", mash), layer("Cheese", "cheese", crust, rough=.45)], TAGS


@piece("fish_sticks")
def fish_sticks():
    # six crumbed fingers 10 cm long on a 27 cm plate, a cup of tartar sauce and a lemon wedge
    A, B = "#efa93a", "#e2942a"
    st = lambda n, x, y, z, a, c, t=0: at_(n, [bx("finger", -.052, .052, -.0115, .0115, -.015, .015, c, round=.45)], x, y, z, a, roll=t)
    sticks = [st("s1", -.062, .019, -.042, 12, A), st("s2", -.052, .019, .002, 30, B), st("s3", -.024, .019, .05, 78, A), st("s4", .034, .019, .034, -38, B),
              st("s5", .004, .033, .024, -66, A, -6), st("s6", -.036, .033, .002, 45, A, 4)]
    cup, dip = ramekin("tartar", .036, -.066, True, "#f3eed8")
    bits = [ball(f"caper{i}", [.036+x, .0425, -.066+z], .006, "#8da24a") for i, (x, z) in enumerate([(-.012, .006), (.006, -.012), (.014, .008), (-.004, .016)])]
    return "Fish sticks with tartar sauce and lemon", [layer("Ceramic", "ceramic", plate(.14)+cup, finish="glazed"), layer("Bread", "bread", sticks, rough=.85),
        layer("Cheese_dip", "cheese", dip, rough=.3), layer("Herb", "herb", bits), layer("Fruit", "fruit", [lemon("lemon", .09, -.008, -55)])], TAGS


def shrimp(n, x, y, z, a, roll=0, tilt=0):
    """Crumbed shrimp curled in a C, thick at the head end, its red tail fan at the thin end."""
    body, tail = [], []
    N = 11
    for i in range(N):
        t = i/(N-1); q = -40+262*t; R = .031-.005*t; r = .0165-.0085*t
        body.append(ball(f"seg{i}", [R*cs(q), 0, R*sn(q)], [2*r, 1.75*r, 2*r], "#f09c3c" if i % 2 else "#ea9234", blend=.0055))
    q = 222; ex, ez = .026*cs(q), .026*sn(q)
    for j, (turn, up_) in enumerate([(-34, 30), (6, 48), (40, 26)]):
        h = math.radians(q+90+turn); L = .032
        tail.append(rod(f"spine{j}", [ex, .002, ez], [ex+L*.6*math.cos(h), .002+L*.6*sn(up_), ez+L*.6*math.sin(h)], .0042, "#c8421c", round_=1))
        tail.append(ball(f"fin{j}", [ex+L*.72*math.cos(h), .002+L*.72*sn(up_), ez+L*.72*math.sin(h)], [.017, .009, .017], "#d8542a", blend=.005))
    return at_(n, body, x, y, z, a, roll=roll, tilt=tilt), at_(n+"_tail", tail, x, y, z, a, roll=roll, tilt=tilt)


@piece("fried_shrimp")
def fried_shrimp():
    # five shrimps about 9 cm curled, on a 27 cm plate with a cup of sauce and lemon
    s = [shrimp("s1", -.078, .022, -.012, 20), shrimp("s2", -.012, .022, -.056, -70), shrimp("s3", -.046, .024, .05, 75), shrimp("s4", .032, .023, .056, 150), shrimp("s5", -.022, .042, .0, 120, tilt=-10)]
    cup, dip = ramekin("sauce", .056, -.044, True, "#eda27c")
    return "Fried shrimp with a cup of dipping sauce and lemon", [layer("Ceramic", "ceramic", plate(.14)+cup, finish="glazed"), layer("Bread", "bread", [a for a, _ in s], rough=.7),
        layer("Shell", "shell", [b for _, b in s], rough=.35), layer("Cheese_dip", "cheese", dip, rough=.3), layer("Fruit", "fruit", [lemon("lemon", .09, .022, -60)])], TAGS


@piece("lobster_dinner")
def lobster_dinner():
    # boiled lobster 30 cm, claws forward, on a 40 x 30 cm oval plate with lemon and parsley; head to the front left
    R_, D, L_ = "#c9301c", "#98200f", "#e0512b"
    body = [ball("carapace", [0, .044, -.002], [.064, .056, .1], R_), ball("head", [0, .043, .04], [.046, .042, .05], R_, blend=.012),
            rod("rostrum", [0, .05, .055], [0, .054, .082], .0055, R_, round_=1, blend=.006),
            box("neck_line", [0, .07, .012], [.09, .03, .0035], D, mode="seam", blend=.0035, rotate=[28, 0, 0])]
    tail = []
    for i, (y, z, w, h) in enumerate([(.042, -.052, .058, .046), (.044, -.069, .054, .044), (.042, -.085, .05, .04), (.038, -.1, .045, .035), (.032, -.113, .039, .028), (.026, -.125, .032, .022)]):
        tail.append(ball(f"seg{i}", [0, y, z], [w, h, .033], R_ if i % 2 == 0 else L_))
    for j, q in enumerate((-48, -17, 17, 48)):
        tail.append(at_(f"fan{j}", [ball("flap", [0, 0, -.022], [.024, .01, .045], D if abs(q) > 30 else R_)], 0, .02, -.128, q))
    eyes = [ball("eye", [.017, .058, .057], .012, "#181413", mirror="x")]
    limbs = []
    for s in (1, -1):
        sx = lambda x: s*x
        limbs += [rod(f"arm{s}", [sx(.022), .032, .03], [sx(.058), .03, .05], .0085, D, round_=1), rod(f"wrist{s}", [sx(.058), .03, .05], [sx(.062), .03, .082], .0115, R_, round_=1)]
        for k, (z0, z1) in enumerate([(.022, .048), (.002, .008), (-.018, -.03), (-.038, -.068)]):
            limbs += [rod(f"leg_a{s}{k}", [sx(.02), .034, z0], [sx(.058), .036, (z0+z1)/2], .005, R_, round_=1),
                      rod(f"leg_b{s}{k}", [sx(.058), .036, (z0+z1)/2], [sx(.076), .012, z1], .0042, D, round_=1)]
        claw = [ball("palm", [0, 0, 0], [.056, .034, .07], R_),
                spl("fixed", [[.014, 0, .016, .016], [.017, 0, .045, .01], [.004, 0, .07, .0035]], R_, blend=.008),
                spl("mover", [[-.016, 0, .02, .01], [-.022, 0, .044, .008], [-.007, 0, .064, .003]], D, blend=.005)]
        limbs.append(at_(f"claw{s}", [fine("claw", claw, 10)], sx(.058), .028, .11, -s*12 if s > 0 else 12))
        limbs.append(grp(f"feeler{s}", [fine("feeler", [spl("antenna", [[sx(.012), .06, .058, .0028], [sx(.036), .082, .07, .0024], [sx(.082), .066, .042, .0022], [sx(.106), .034, -.01, .002]], D)], 10)]))
    A = -38
    lob = [turned("body", [grp("shellfish", body), *tail, *limbs], .004, 0, -.008, A)]
    lem = [lemon("lemon1", .128, .028, -70), lemon("lemon2", -.064, -.074, 25)]
    leaves = [ball(f"leaf{i}", [x, y, z], [.026, .01, .02], "#4c8a34" if i % 2 else "#3d7429") for i, (x, y, z) in enumerate(
        [(-.128, .012, -.022), (-.112, .014, -.04), (-.132, .013, -.044), (-.11, .018, -.024), (-.096, .012, -.056), (.12, .012, -.052), (.136, .012, -.038), (.114, .013, -.034)])]
    leaves += [rod("stalk", [-.124, .012, -.03], [-.09, .011, -.056], .003, "#4c8a34"), rod("stalk2", [.126, .012, -.042], [.1, .01, -.03], .003, "#4c8a34")]
    return "Lobster dinner: whole boiled lobster with lemon and parsley", [layer("Ceramic", "ceramic", plate(.2, .76), finish="glazed"), layer("Shell", "shell", lob, rough=.28),
        layer("Obsidian", "obsidian", [turned("eyes", eyes, .004, 0, -.008, A)]), layer("Fruit", "fruit", lem), layer("Herb", "herb", leaves)], TAGS


@piece("crab_legs")
def crab_legs():
    # snow crab cluster 25 cm: white knuckle meat left, four jointed legs to the right; cup of butter in front
    O, D, M = "#e0562a", "#b9381c", "#f2e6cc"
    meat = [box("knuckle", [-.078, .028, .002], [.036, .038, .04], M, round=.6, rotate=[0, 20, 0])]
    for i, (x, y, z, a, q) in enumerate([(-.094, .024, .028, -25, 8), (-.096, .025, -.022, 35, -10), (-.082, .046, .004, 60, 14), (-.072, .024, .038, 10, 0)]):
        meat.append(box(f"flake{i}", [x, y, z], [.036, .024, .022], M if i % 2 else "#f8efdc", round=.5, rotate=[q, a, q], blend=.002))
    legs, tips = [], []
    for i, pts in enumerate([
            [(-.066, .032, -.03), (.004, .038, -.076), (.07, .034, -.07), (.104, .012, -.034)],
            [(-.064, .038, -.012), (.014, .046, -.042), (.08, .04, -.028), (.124, .012, .012)],
            [(-.064, .038, .008), (.012, .044, -.004), (.076, .034, .014), (.11, .012, .056)],
            [(-.07, .03, .022), (-.012, .03, .03), (.048, .028, .052), (.074, .012, .09)]]):
        a, b, c, d = pts
        lerp = lambda p, q, t: [p[j]+(q[j]-p[j])*t for j in range(3)]
        legs.append(spl(f"merus{i}", [[*lerp(a, b, 0), .009], [*lerp(a, b, .3), .0145], [*lerp(a, b, .75), .0125], [*lerp(a, b, .99), .0075]], O, blend=.003))
        legs.append(ball(f"joint{i}", list(b), .015, D))
        legs.append(spl(f"shin{i}", [[*b, .0075], [*lerp(b, c, .45), .0105], [*c, .0065]], O, blend=.003))
        legs.append(ball(f"joint2_{i}", list(c), .012, D))
        legs.append(spl(f"claw{i}", [[*c, .0062], [*lerp(c, d, .55), .0055], [d[0], d[1]-.002, d[2], .0026]], D, blend=.003))
    cup = [at_("cup", [shell("cup", [[.03, 0], [.034, .006], [.041, .036]], .0045, "#f4f2ec", floor=.006), grp("flutes", [cyl("flute", [0, .02, 0], .0028, .026, "#f4f2ec")], mode="sub", repeat=rad(24, .0398))], .01, .007, .074)]
    butter = [at_("pat", [bx("block", -.022, .022, -.009, .009, -.016, .016, "#f6d24a", round=.3), ball("curl", [.002, .009, 0], [.028, .01, .018], "#f9df6a", blend=.004)], .01, .022, .074, 25)]
    return "Plate of snow crab legs with a cup of butter", [layer("Ceramic", "ceramic", plate(.15)+cup, finish="glazed"), layer("Fish", "fish", meat, rough=.55),
        layer("Shell", "shell", [fine("legs", legs, 10), grp("cap", [ball("dome", [-.066, .044, -.004], [.04, .046, .082], O), bx("off", -.14, -.068, 0, .09, -.07, .07, O, mode="sub")])], rough=.35), layer("Butter", "butter", butter, rough=.3)], TAGS


@piece("clam_chowder")
def clam_chowder():
    # stoneware soup bowl 17 cm with two loop handles, chunks of potato, clams and parsley heaped up to the soup line
    C, B = "#d9cdb2", "#9a6c42"
    bowl = [shell("bowl", [[.05, 0], [.055, .008], [.074, .02], [.086, .05], [.082, .072], [.079, .082]], .007, C, floor=.012),
            torus("lip", [0, .081, 0], .0762, .0046, B), torus("foot", [0, .006, 0], .053, .004, B)]
    ears = [grp("ear", [torus("ring", [.093, .056, 0], .02, .007, C), bx("keep", .083, .13, .04, .07, -.04, .04, C, mode="intersect")], mirror="x")]
    base = [lathe("stock", [0, 0, 0], [[.05, .011], [.069, .025], [.076, .048], [.072, .056]], "#eadfc0")]
    bits, clams, green = [], [], []
    spots = [(0, 0), (.024, 10), (.028, 82), (.026, 150), (.028, 222), (.025, 292), (.052, 0), (.054, 36), (.052, 72), (.054, 108), (.053, 144), (.054, 180), (.052, 216), (.054, 252), (.053, 288), (.054, 324)]
    for i, (r, a) in enumerate(spots):
        x, z = r*cs(a), r*sn(a); y = .058+(i*7 % 3)*.0025
        if i % 3 == 1: clams.append(at_(f"clam{i}", [ball("meat", [0, 0, 0], [.027, .018, .02], "#d9b27c"), ball("foot", [.01, .001, .004], [.016, .012, .012], "#c6925c", blend=.004)], x, y, z, i*67))
        else: bits.append(box(f"potato{i}", [x, y, z], [.022, .018, .021], "#f2dc94" if i % 2 else "#f6e8b8", round=.45, rotate=[i*11 % 18, i*41 % 90, i*23 % 18]))
    shells = []
    for j, (x, z, a) in enumerate([(-.028, .032, -25), (.038, -.006, 60)]):
        k = [ball("valve", [0, 0, 0], [.044, .022, .036], "#b9ada0"), bx("half", -.04, .04, -.04, -.001, -.04, .04, "#b9ada0", mode="sub"),
             grp("ribs", [grp("rib", [box("groove", [0, .006, .012], [.0022, .03, .06], "#8f8378")], rotate=[0, q, 0]) for q in (-44, -15, 15, 44)], at=[0, 0, -.015], mode="seam", blend=.0025),
             ball("hinge", [0, .002, -.016], [.014, .008, .008], "#8f8378")]
        shells.append(at_(f"shell{j}", k, x, .068, z, a, tilt=10))
    for i, (x, z, a) in enumerate([(.004, .006, 20), (-.012, -.026, 100), (.02, .03, 140), (-.044, -.004, 60), (.014, -.044, 10)]):
        green.append(at_(f"leaf{i}", [ball("leaf", [0, 0, 0], [.014, .005, .007], "#4f8436")], x, .0715, z, a))
    return "Clam chowder: stoneware bowl with potato, clams and parsley", [layer("Ceramic", "ceramic", bowl+ears, finish="glazed"), layer("Vegetable", "vegetable", base+bits),
        layer("Fish", "fish", clams), layer("Shell", "shell", shells, rough=.4), layer("Herb", "herb", green)], {**TAGS, "sockets": {"soup": {"for": "stew", "at": [0, .07, 0], "size": .14}}}


def mushroom(n, x, y, z, a, tilt=0):
    """Slice of mushroom lying flat: half round cap with a brown rim, pale flesh, short stalk."""
    cap = lambda nm, r, h, c, dy: grp(nm, [cyl("round", [0, dy, 0], r, h, c, round=.25), bx("flat", -.04, .04, -.02, .02, .004, .04, c, mode="sub")])
    k = [cap("rim", .022, .0075, "#6e452a", 0), cap("flesh", .0175, .0085, "#dfc49a", .0004),
         cap("gills", .0095, .0092, "#a57a54", .0006), bx("stalk", -.0065, .0065, -.0038, .0046, -.002, .021, "#ead6ae", round=.5)]
    return at_(n, k, x, y, z, a, tilt=tilt)


@piece("risotto")
def risotto():
    # wide shallow bowl 23 cm, creamy rice mound, mushroom slices, parmesan shavings, parsley
    C, W = "#e6ddca", "#eedfb4"
    bowl = [grp("bowl", [lathe("body", [0, 0, 0], [[.062, 0], [.07, .006], [.1, .024], [.115, .046]], C), lathe("room", [0, 0, 0], [[.066, .012], [.094, .027], [.109, .047], [.111, .06]], C, mode="sub")]),
            torus("lip", [0, .046, 0], .112, .0038, "#b48a62")]
    rice = [lathe("bed", [0, 0, 0], [[.064, .01], [.09, .026], [.087, .034], [.06, .044], [.025, .05], [.002, .051]], W)]
    for i in range(46):
        r = .086*math.sqrt((i+.6)/46); a = i*137.5; y = .051-.02*(r/.086)**2
        rice.append(ball(f"grain{i}", [r*cs(a), y-.002, r*sn(a)], [.019, .012, .015], "#f3e6c0" if i % 2 else W, blend=.0025))
    mush = [mushroom("m1", -.03, .056, .006, 30, 8), mushroom("m2", .022, .058, .024, -40, 10), mushroom("m3", .036, .056, -.018, 110, 6), mushroom("m4", -.006, .055, -.034, 200), mushroom("m5", -.018, .052, .048, 70, 12)]
    cheese = [at_(f"shaving{i}", [box("flake", [0, 0, 0], [.04, .0032, .018], "#f8e58c", round=.7)], x, y, z, a, roll=t) for i, (x, y, z, a, t) in enumerate(
        [(-.006, .066, .0, 35, 10), (.012, .066, -.012, -25, -12), (.0, .07, .012, 80, 6)])]
    green = [at_(f"leaf{i}", [ball("leaf", [0, 0, 0], [.017, .006, .01], "#4f8436")], x, y, z, a) for i, (x, y, z, a) in enumerate(
        [(-.044, .055, -.022, 20), (-.05, .053, -.012, 100), (.012, .058, -.04, 60), (.05, .052, .016, 140), (.002, .057, .042, 10)])]
    return "Mushroom risotto in a wide bowl with parmesan and parsley", [layer("Ceramic", "ceramic", bowl, finish="glazed"), layer("Rice", "rice", rice, rough=.5),
        layer("Vegetable", "vegetable", mush), layer("Cheese", "cheese", cheese), layer("Herb", "herb", green)], TAGS


@piece("vr_headset")
def vr_headset():
    # headset 19 x 10 cm visor, side arms, padded strap closing round the back, top strap; 24 cm deep
    W, K, S1, S2, G = "#f1f0ec", "#353a45", "#9ba1aa", "#c4c8ce", "#6d737d"
    visor = [rrect("shell", -.096, .096, .0, .1, -.008, .052, .034, W, soft=.25),
             grp("seam_line", [bx("cut", -.1, .1, -.01, .11, .016, .019, S2)], mode="seam", blend=.0022),
             bx("face_seat", -.075, .075, .012, .088, -.05, .004, S1, mode="sub", round=.3),
             bx("vent", -.03, .03, .097, .105, .02, .036, S1, mode="sub", round=.6)]
    front = [grp("glass", [rrect("plate", -.088, .088, .008, .092, .044, .075, .03, K, soft=.2),
                           cyl("curve", [0, .05, -.09], .162, .2, K, mode="intersect", round=0)]),
             cyl("camera", [.062, .022, .0665], .0075, .008, G, axis="z", round=.3, mirror="x")]
    cushion = [grp("gasket", [bx("outer", -.088, .088, .006, .094, -.034, .004, S1, round=.45), bx("inner", -.066, .066, .022, .078, -.06, .03, S1, mode="sub", round=.45),
                              ball("nose", [0, .004, -.028], [.05, .058, .05], S1, mode="sub", blend=.006)])]
    arms = [grp("arm", [rod("front", [.094, .052, .012], [.108, .054, -.055], .0095, W, round_=1), rod("mid", [.108, .054, -.055], [.106, .054, -.09], .0095, W, round_=1),
                        cyl("pivot", [.098, .052, .004], .019, .014, S2, axis="x", round=.4)], mirror="x")]
    def loop(n, rx, rz, h, y, c): return S("cylinder", n, [0, y, -.085], [2*rx, h, 2*rz], c, round=.25)
    strap = [grp("band", [loop("outer", .112, .112, .024, .054, G), S("cylinder", "inner", [0, .054, -.085], [.206, .1, .206], G, mode="sub"), bx("front_off", -.2, .2, 0, .11, -.085, .1, G, mode="sub")]),
             bent("top", [[0, .094, .006], [0, .148, -.04], [0, .148, -.13], [0, .064, -.19]], .0105, G, f=.06, seg=5)]
    pads = [grp("back_pad", [loop("outer", .114, .116, .046, .054, K), S("cylinder", "inner", [0, .054, -.085], [.19, .1, .19], K, mode="sub"), bx("front_off", -.2, .2, 0, .11, -.152, .1, K, mode="sub", round=0)]),
            bx("top_pad", -.02, .02, .138, .156, -.115, -.05, K, round=.7),
            cyl("dial", [0, .054, -.202], .016, .012, S2, axis="z", round=.3)]
    return "VR headset: white visor with curved dark front, face cushion, head strap closing at the back and over the top", [
        layer("Plastic", "plastic", visor+arms, hollow=True), layer("Plastic_front", "plastic", front, rough=.12), layer("Rubber", "rubber", strap),
        layer("Foam", "foam", cushion+pads, rough=.9)], {"mount": "surface", "setting": ["home"], "sockets": {"worn": {"fits": "head", "at": [0, .055, -.09], "size": .17}}}


run(__file__)
