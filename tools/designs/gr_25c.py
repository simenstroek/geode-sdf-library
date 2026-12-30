"""Grow sheet 25, rows 5 to 6: Christmas and Halloween things."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

XMAS = {"setting": ["festival", "home"]}
HALL = {"setting": ["festival", "home"]}
def X(**k): return {**XMAS, **k}
def H(**k): return {**HALL, **k}
def add(a, b): return [a[i]+b[i] for i in range(3)]


def leaf(n, base, yaw, pitch, L, W, c, t=.0075, curl=1.1, notch=False):
    """Broad pointed leaf from base along +x, its outer half bent down; turned by yaw, raised by pitch."""
    def half(q, x0, x1, ox):
        k = [almond("shape", [L/2-ox, 0, 0], W/2, L/2, t, c, grow=.0025, rotate=[90, 90, 0]),
             bx("keep", x0-ox, x1-ox, -.02, .02, -W, W, c, mode="intersect")]
        if notch: k += [cyl("bite", [L*u-ox, 0, s*(W*.5+W*.04)], L*.105, L, c, mode="sub") for u in (.33, .67) for s in (-1, 1)]
        k += [rod("rib", [max(x0, 0)-ox, t*.3, 0], [min(x1, L*.8)-ox, t*.3, 0], t*.45, c, round_=1)]
        return k
    inner = grp("inner", half("a", -.01, L*.56, 0))
    outer = grp("outer", half("b", L*.5, L+.01, L*.53), at=P(L*.53, 0, 0), rotate=[0, 0, P(-18/curl)[0]])
    return grp(n, [grp("tilt", [inner, outer], rotate=[0, 0, pitch])], at=P(*base), rotate=[0, yaw, 0])


def bow(n, at, s, c, dk, tail=1.0):
    """Ribbon bow facing +z: two loops, a knot and two notched tails. s: half width."""
    kids = []
    for d in (-1, 1):
        kids.append(grp(f"loop{d}", [ball("o", [0, 0, 0], [s*1.05, s*.62, s*.34], c), ball("i", [0, 0, 0], [s*.72, s*.3, s], dk, mode="sub")], at=[d*s*.5, s*.08, 0], rotate=[0, 0, d*14]))
        kids.append(grp(f"tail{d}", [bx("strip", -s*.13, s*.13, -s*tail, 0, -s*.045, s*.045, c, round=s*.02),
                                     box("notch", [0, -s*tail, 0], [s*.2, s*.2, s], c, rotate=[0, 0, 45], mode="sub")], at=[d*s*.08, 0, s*.04], rotate=[0, 0, d*44]))
    kids.append(ball("knot", [0, 0, s*.03], [s*.3, s*.34, s*.3], c))
    return grp(n, kids, at=P(*at))


@piece("nativity_scene")
def nativity_scene():
    # table model .46 m wide, .42 high, .24 deep: wooden stable, painted wooden figures, star
    W, WD, WL, G, ST = "#8a5c38", "#6c452a", "#b98b58", "#f0c648", "#d9b45e"
    base = [bx("board", -.23, .23, 0, .028, -.12, .12, WD, round=.005)]
    wall = [bx("back", -.19, .19, .025, .235, -.115, -.098, "#75492b"), bx("gap", -.165, -.161, .03, .3, -.101, -.09, WD, mode="sub", repeat=lin(9, 1, 1, .041)),
            poly("gable", [(-.19, .23), (.19, .23), (0, .335)], -.115, -.098, "#75492b")]
    posts = [bx("post", .175, .197, .02, .235, .065, .087, W, mirror="x"), bx("post_b", .175, .197, .02, .235, -.115, -.09, W, mirror="x"),
             bx("sideb", .178, .194, .215, .232, -.105, .08, W, mirror="x"), bx("tie", -.20, .20, .218, .236, .066, .084, W, round=.002),
             rod("brace", [.182, .165, .077], [.125, .228, .077], .007, W, mirror="x"), bx("king", -.008, .008, .23, .33, .068, .082, W),
             rod("strut", [.006, .24, .075], [.072, .286, .075], .0065, W, mirror="x"),
             bx("side_wall", .182, .19, .025, .12, -.1, -.01, "#7d5031", mirror="x")]
    roof = []
    ang = math.degrees(math.atan2(.115, .225))
    for s in (-1, 1):
        k = [bx("deck", min(0, s*.262), max(0, s*.262), -.012, 0, -.125, .1, W)]
        k += [bx(f"row{i}", min(s*i*.05, s*(i*.05+.062)), max(s*i*.05, s*(i*.05+.062)), -.001, .008+.001*i, -.13, .107, (WL, "#a77a4a")[i % 2], round=.003, rotate=[0, 0, 0]) for i in range(5)]
        k += [bx("cut", -.02, .4, -.05, .05, -.0955 + j*.038, -.0925 + j*.038, WD, mode="seam", blend=.003) for j in range(6)] if False else []
        roof.append(grp(f"slope{s}", k, at=[0, .345, 0], rotate=[0, 0, -s*ang]))
    roof.append(rod("ridge", [0, .348, -.128], [0, .348, .105], .01, WD))
    star = [poly("ray_v", [(-.012, 0), (0, -.052), (.012, 0), (0, .058)], -.005, .005, G), poly("ray_h", [(-.042, 0), (0, -.011), (.042, 0), (0, .011)], -.0046, .0046, G),
            box("core", [0, 0, 0], [.022, .022, .012], G, rotate=[0, 0, 45]),
            poly("diag", [(-.027, 0), (0, -.008), (.027, 0), (0, .008)], -.004, .004, G, rotate=[0, 0, 45]), poly("diag2", [(-.027, 0), (0, -.008), (.027, 0), (0, .008)], -.0043, .0043, G, rotate=[0, 0, -45])]
    star = [grp("star", star, at=[0, .355, .112]), rod("pin", [0, .345, .098], [0, .352, .112], .005, G)]
    straw = [bx("bed", -.215, .215, .026, .032, -.095, .11, ST, round=.003)]
    rnd = random.Random(4)
    straw += [box(f"wisp{i}", [rnd.uniform(-.2, .2), .033, rnd.uniform(-.07, .1)], [.03, .006, .006], "#e6c673", rotate=[0, rnd.uniform(0, 180), 0]) for i in range(26)]
    SK, BL, BD, BR, BRD, CR = "#e8bf98", "#3f7fb8", "#2f628f", "#9a6b45", "#6d4730", "#efe6d0"
    # Mary kneels on the left, leaning to the manger
    mary = grp("mary", [lathe("robe", [0, 0, 0], [[.036, 0], [.037, .012], [.022, .055], [.02, .075], [.009, .09]], BL),
                        ball("knees", [0, .015, .018], [.06, .032, .042], BL, blend=.012),
                        rod("arm", [.022, .07, 0], [.006, .058, .033], .0075, BD, round_=1, mirror="x", blend=.003),
                        ball("hands", [0, .058, .036], [.014, .02, .013], SK), ball("head", [0, .102, .008], [.031, .035, .031], SK),
                        grp("veil", [ball("out", [0, .105, .002], [.042, .046, .042], "#8fc0e0"), ball("face", [0, .098, .025], [.031, .037, .032], "#8fc0e0", mode="sub")]),
                        lathe("drape", [0, 0, -.008], [[.022, .06], [.018, .095], [.006, .11]], "#8fc0e0")], at=[-.075, .03, .002], rotate=[0, 40, 0]) | {"size": 1.35}
    joseph = grp("joseph", [lathe("robe", [0, 0, 0], [[.032, 0], [.031, .012], [.022, .08], [.022, .105], [.01, .122]], BR),
                            bx("sash", -.024, .024, .062, .072, -.024, .024, BRD, round=.012),
                            rod("arm", [.022, .105, 0], [.012, .074, .026], .0085, BRD, round_=1, mirror="x", blend=.003), ball("hands", [0, .076, .029], [.022, .015, .015], SK),
                            ball("head", [0, .137, .003], [.031, .035, .031], SK),
                            grp("hood", [ball("out", [0, .14, -.003], [.04, .042, .04], CR), ball("face", [0, .132, .022], [.032, .036, .034], CR, mode="sub")]),
                            ball("beard", [0, .125, .013], [.025, .022, .018], BRD),
                            rod("staff", [-.031, 0, .012], [-.031, .14, .012], .004, WD), ball("knob", [-.031, .142, .012], .013, WD), rod("grip", [-.022, .09, .008], [-.031, .085, .012], .006, BRD, round_=1)], at=[.072, .03, -.012], rotate=[0, -30, 0]) | {"size": 1.35}
    manger = grp("manger", [rod("leg", [-.03, 0, .022], [.03, .045, -.018], .0055, W, mirror="x"), rod("leg2", [-.03, 0, -.018], [.03, .045, .022], .0055, W, mirror="x"),
                            poly("trough", [(-.03, .028), (.03, .028), (.044, .058), (-.044, .058)], -.026, .026, WL, soft=.002),
                            bx("well", -.036, .036, .045, .07, -.019, .019, WD, mode="sub"),
                            bx("hay", -.037, .037, .044, .056, -.02, .02, ST, round=.008),
                            ball("swaddle", [-.006, .059, 0], [.05, .022, .024], CR), ball("child", [.022, .063, 0], .019, SK)], at=[0, .03, .042], rotate=[0, 14, 0]) | {"size": 1.15}
    lamb = grp("lamb", [ball("body", [0, .022, 0], [.068, .044, .046], "#f2efe6"), ball("head", [.032, .043, .012], [.03, .029, .028], "#f2efe6", blend=.006),
                        ball("muzzle", [.044, .038, .018], [.018, .014, .015], "#dcc9b4", blend=.003), ball("ear", [.028, .052, .026], [.012, .007, .018], "#dcc9b4"),
                        ball("ear2", [.028, .052, -.002], [.012, .007, .018], "#dcc9b4"), ball("fold", [.022, .006, .022], [.03, .014, .012], "#dcc9b4")], at=[-.15, .03, .068], rotate=[0, -12, 0]) | {"size": 1.15}
    ox = grp("ox", [ball("body", [0, .025, 0], [.052, .056, .056], BRD), ball("chest", [-.008, .045, .01], [.036, .044, .036], BRD, blend=.012),
                    ball("head", [-.018, .074, .018], [.036, .033, .033], BRD, blend=.008), ball("muzzle", [-.03, .067, .032], [.026, .02, .022], "#c6a283", blend=.004),
                    rod("horn", [-.02, .086, .014], [-.04, .098, .012], .004, CR, round_=1), rod("horn2", [-.008, .086, .014], [.012, .098, .012], .004, CR, round_=1),
                    ball("legs", [-.012, .01, .028], [.05, .022, .024], BRD, blend=.005)], at=[.145, .03, .06]) | {"size": 1.15}
    return "Nativity scene: wooden stable with shingle roof and star, painted wooden figures of Mary, Joseph, child in the manger, lamb and ox", [
        layer("Wood", "lumber", base+wall+posts+roof), layer("Straw", "straw", straw), layer("Wood_figures", "lumber", [mary, joseph, lamb, ox], finish="painted", rough=.5),
        layer("Wood_manger", "lumber", [manger], finish="painted"), layer("Wood_star", "lumber", star, finish="gilded", rough=.35, metal=.6)], X(mount="surface", depicts="nativity")


@piece("advent_calendar")
def advent_calendar():
    # wooden advent house .40 wide, .47 high, .09 deep: 24 small doors in 4 rows of 6
    W, WD, WL, C, R_, G = "#b5814f", "#8a5a33", "#cd9c69", "#efe4cc", "#b8382f", "#4f7a45"
    body = [bx("case", -.19, .19, .012, .335, -.045, .038, W, round=.003), bx("plinth", -.205, .205, 0, .018, -.05, .05, WD, round=.004),
            bx("cornice", -.198, .198, .325, .341, -.048, .046, WD, round=.003),
            poly("gable", [(-.19, .338), (.19, .338), (0, .452)], -.045, -.012, WD), bx("post", -.19, -.175, .33, .355, -.02, .03, WD, mirror="x")]
    ang = math.degrees(math.atan2(.122, .215))
    for s in (-1, 1):
        body.append(bx(f"roof{s}", -.126, .126, -.008, .009, -.05, .048, WD if s < 0 else WD, round=.003) | {"at": P(s*.108, .405, 0), "rotate": [0, 0, P(-s*ang)[0]]})
    xs = [-.1525+.061*i for i in range(6)]; ys = [.059, .127, .195, .263]
    holes = [bx("hole", x-.027, x+.027, y-.03, y+.03, .026, .06, "#5d3a22", mode="sub") for x in xs for y in ys]
    body = [grp("cabinet", body+holes)]
    def door(n, x, y): return [bx(n, x-.026, x+.026, y-.029, y+.029, .026, .042, WL, round=.003), bx(n+"f", x-.019, x+.019, y-.022, y+.014, .0405, .046, C, round=.0015),
                               ball(n+"k", [x, y+.0215, .043], .009, WD)]
    def pic(k, x, y):
        y -= .004; z = .046
        if k == 0: return [poly(f"tree{x}{y}", [(-.012, -.009), (.012, -.009), (0, .015)], -.003, .003, G, ) | {"at": P(x, y, z)}, bx("trunk", x-.003, x+.003, y-.015, y-.008, z-.003, z+.0026, WD)]
        if k == 1: return [poly("star", [(-.014, -.008), (.014, -.008), (0, .016)], -.003, .003, "#e3b23c") | {"at": P(x, y, z)}, poly("star2", [(0, -.016), (.014, .008), (-.014, .008)], -.0027, .0027, "#e3b23c") | {"at": P(x, y, z)}]
        if k == 2: return [ball("heart", [x-.006, y+.003, z], [.015, .015, .007], R_), ball("heart2", [x+.006, y+.003, z], [.015, .015, .007], R_), poly("tip", [(-.012, .001), (0, -.014), (.012, .001)], -.003, .003, R_) | {"at": P(x, y, z)}]
        return [ball("bauble", [x, y-.002, z], [.023, .023, .009], R_ if k == 3 else G), bx("cap", x-.004, x+.004, y+.008, y+.015, z-.003, z+.003, "#e3b23c")]
    doors, pics, first, fpic = [], [], [], []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if (i, j) == (0, 0): first, fpic = door("open_door", x, y), pic((i+2*j) % 5, x, y)
            else: doors += door(f"d{i}{j}", x, y); pics += pic((i+2*j) % 5, x, y)
    deco = [bx("shelf", -.085, .085, .34, .35, -.014, .03, WL, round=.002),
            lathe("coat", [0, .348, .01], [[.019, 0], [.015, .035], [.007, .045]], R_), ball("head", [0, .399, .01], .022, "#e8bf98"),
            cyl("hat", [0, .417, .01], .01, .022, C, round=.3), ball("beard", [0, .392, .019], [.017, .014, .01], C),
            bx("gift", -.058, -.034, .348, .372, -.002, .022, G, round=.003), bx("ribbon", -.049, -.043, .347, .374, -.003, .023, C),
            bx("gift2", .032, .054, .348, .368, -.002, .02, R_, round=.003), bx("ribbon2", .04, .046, .347, .37, -.003, .021, C),
            ball("apple", [-.072, .358, .01], .022, R_), ball("apple2", [.07, .359, .01], .024, R_), ball("nut", [.02, .355, .018], .015, G)]
    return "Advent calendar: wooden house with 24 small doors, each with a picture and a knob, little figure and gifts in the gable", [
        layer("Wood", "lumber", body), layer("Wood_doors", "lumber", doors+pics, finish="painted"), layer("Wood_door_1", "lumber", first+fpic, finish="painted"),
        layer("Wood_decor", "lumber", deco, finish="painted")], X(mount="surface", parts={"door_1": part(["Wood_door_1"], "hinge", [xs[0]-.026, ys[0], .038], [0, 1, 0])})


@piece("mistletoe")
def mistletoe():
    # hanging bunch .30 wide, .34 high, leaves 7 cm, white berries 16 mm, red bow
    ST, G1, G2, BE, R_, RD = "#6f8a3c", "#6f9440", "#85a54a", "#eeeee4", "#c02b2b", "#8e1b1f"
    top = [0, .265, 0]
    stems, leaves, berries = [], [], []
    stems += [rod(f"end{i}", [x*.3, .26, 0], [x, .34-abs(x)*.3, z], .0042, ST, round_=1) for i, (x, z) in enumerate(((-.012, .004), (.004, -.006), (.018, .006)))]
    tw = [(-.115, .165, .01), (-.09, .095, -.04), (-.055, .06, .035), (-.012, .045, -.015), (.035, .065, .04), (.075, .08, -.035), (.115, .15, .012), (-.06, .15, .045), (.05, .14, -.05), (.02, .12, .045)]
    for i, (x, y, z) in enumerate(tw):
        mid = [x*.35, (y+.265)/2+.012, z*.4]
        stems.append(fine(f"twig{i}", [spl("s", [[*top, .005], [*mid, .0042], [x, y, z, .0034]], ST)], 10))
        d = [x-mid[0], y-mid[1], z-mid[2]]
        heading = math.degrees(math.atan2(d[1], d[0]))
        for s, a in enumerate((-32, 32)):
            h = heading+a
            k = [ball("blade", [.031, 0, 0], [.064, .025, .008], G1 if (i+s) % 2 else G2), rod("neck", [-.004, 0, 0], [.012, 0, 0], .0038, ST)]
            leaves.append(grp(f"leaf{i}_{s}", k, at=P(x, y, z), rotate=[(i*37+s*50) % 60-30, -z*300, P(h)[0]]))
        for j, (dx, dy) in enumerate(((0, .006), (.012, -.007), (-.011, -.008))):
            if j < (3 if i % 3 == 0 else 2): berries.append(ball(f"berry{i}_{j}", [x+dx*.9, y+dy, z+.009+(j % 2)*.004], .017, BE))
    return "Mistletoe: hanging bunch of forked twigs with paired oval leaves, white berries and a red bow", [
        layer("Leaf", "leaf", leaves), layer("Wood", "herb", stems), layer("Fruit", "fruit", berries, rough=.3),
        layer("Cloth", "silk", [bow("bow", [0, .268, .016], .068, R_, RD, tail=.95)], rough=.45)], X(mount="ceiling")


@piece("poinsettia")
def poinsettia():
    # potted plant .45 m high and wide: gold foil pot wrap, green leaves below, red bract stars with yellow centres
    GO, GD, SO, G1, G2, R1, R2, Y = "#d0a94a", "#a9852f", "#4e3624", "#3d6b33", "#4c7f3a", "#c7232c", "#a9161f", "#e9c13c"
    pot = grp("pot", [lathe("wrap", [0, 0, 0], [[.07, 0], [.078, .02], [.112, .17]], GO), lathe("hollow", [0, 0, 0], [[.06, .015], [.102, .172], [.104, .19]], GD, mode="sub")]
              + [box(f"fold{i}", [.118*sn(a), .09, .118*cs(a)], [.01, .3, .01], GD, rotate=[13*cs(a), a, -13*sn(a)*0], mode="seam", blend=.004) for i, a in enumerate(range(0, 0, 30))])
    teeth = []
    for i in range(12):
        a = i*30
        teeth.append(grp(f"tooth{i}", [poly("t", [(-.03, 0), (.03, 0), (0, .05)], -.004, .004, GO, soft=.003)], at=P(.108*sn(a), .163, .108*cs(a)), rotate=[14, a, 0]))
        teeth.append(grp(f"crease{i}", [rod("c", [.079*sn(a+15), .015, .079*cs(a+15)], [.112*sn(a+15), .168, .112*cs(a+15)], .004, GD)]))
    soil = [cyl("soil", [0, .14, 0], .099, .03, SO, round=.1)]
    stems, leaves, red, centre = [], [], [], []
    heads = [(0, .40, .02), (-.11, .335, .04), (.105, .34, .03), (.015, .30, .115), (-.035, .365, -.09), (.08, .37, -.07)]
    for i, h in enumerate(heads):
        stems.append(fine(f"stem{i}", [spl("s", [[h[0]*.2, .14, h[2]*.2, .007], [h[0]*.6, (h[1]+.15)/2, h[2]*.6, .0055], [h[0], h[1], h[2], .005]], G1)], 4))
        tx, tz = h[0]*170, h[2]*170
        star = [leaf(f"b{k}", [0, 0, 0], k*60+i*17, 13, .098, .048, R1 if k % 2 else R2, t=.0075, curl=.9) for k in range(6)]
        star += [leaf(f"u{k}", [0, .008, 0], k*90+i*31+20, 30, .058, .03, R1, t=.0075, curl=.9) for k in range(4)]
        red.append(grp(f"head{i}", star, at=P(*h), rotate=[tz*1.3+16, 0, -tx*1.1]))
        centre.append(grp(f"eye{i}", [ball("y", [0, .016, 0], .013, Y)]+[ball(f"y{k}", [.011*cs(k*72), .014, .011*sn(k*72)], .01, Y if k % 2 else "#7f9a35") for k in range(5)], at=P(*h), rotate=[tz*1.3+16, 0, -tx*1.1]))
    for i in range(10):
        a = i*36+10; y = .215+(i % 3)*.03
        leaves.append(leaf(f"g{i}", [.04*cs(a), y, -.04*sn(a)], a, 14-(i % 2)*16, .165-(i % 3)*.012, .085, G1 if i % 2 else G2, curl=.85))
        stems.append(rod(f"petiole{i}", [0, .15, 0], [.045*cs(a), y, -.045*sn(a)], .0055, G1))
    for i in range(6):
        a = i*60+35
        leaves.append(leaf(f"h{i}", [.02*cs(a), .29, -.02*sn(a)], a, 22, .12, .065, G2 if i % 2 else G1, curl=.85))
        stems.append(rod(f"petiole_h{i}", [0, .15, 0], [.022*cs(a), .29, -.022*sn(a)], .0055, G1))
    return "Poinsettia in a gold foil pot wrap: red bract stars with yellow centres over broad green leaves", [
        layer("Aluminium", "aluminium", [pot]+teeth, finish="plated", rough=.4, metal=.75), layer("Soil", "soil", soil), layer("Leaf", "leaf", leaves+stems),
        layer("Flower", "flower", red), layer("Flower_centre", "flower", centre)], X(mount="surface")


@piece("snow_angel")
def snow_angel():
    # snow patch 2 x 1.9 m, .18 thick, the angel pressed 9 cm into it: head toward -z, arms swept as wings, legs as a skirt
    SN, SH, SL = "#eef2f6", "#c2d1e4", "#dde6f0"
    rnd = random.Random(7)
    slab = [bx("patch", -.93, .93, 0, .17, -.88, .88, SN, round=.07)]
    for i in range(7):
        x = -.8+i*.267
        slab += [ball(f"n{i}", [x, .07, -.86+rnd.uniform(-.03, .03)], [.34, .18, .2+rnd.uniform(0, .08)], SN, blend=.07), ball(f"s{i}", [x, .07, .86+rnd.uniform(-.03, .03)], [.34, .18, .2+rnd.uniform(0, .08)], SN, blend=.07),
                 ball(f"w{i}", [-.92+rnd.uniform(-.03, .03), .07, x], [.2+rnd.uniform(0, .08), .18, .34], SN, blend=.07), ball(f"e{i}", [.92+rnd.uniform(-.03, .03), .07, x], [.2+rnd.uniform(0, .08), .18, .34], SN, blend=.07)]
    def flat(n, pts, y0=.085, y1=.3, c=SH, soft=.03):
        return grp(n, [poly("p", pts, y0, y1, c, soft=soft)], rotate=[-90, 0, 0], mode="sub", blend=.025)
    cut = [cyl("head", [0, .185, -.47], .15, .2, SH, round=.2, mode="sub", blend=.025),
           flat("dress", [(-.42, -.62), (-.18, -.69), (.18, -.69), (.42, -.62), (.11, .28), (-.11, .28)])]
    for s in (-1, 1):
        def m(p): return [(s*x, y) for x, y in p][::s]
        cut += [flat(f"wing_up{s}", m([(.1, .06), (.62, .2), (.72, .5), (.48, .55), (.12, .27)])),
                flat(f"wing_mid{s}", m([(.1, .0), (.66, -.02), (.62, .22), (.12, .22)])),
                flat(f"wing_low{s}", m([(.1, -.02), (.46, -.2), (.68, -.02), (.12, .12)]))]
    ridges = []
    for s in (-1, 1):
        for i, (x, z) in enumerate(((.66, -.46), (.68, -.26), (.66, -.06), (.55, .1))):
            ridges.append(rod(f"feather{s}{i}", [s*.19, .08, -.14+.02*i], [s*x*.93, .085, z*.93], .022, SL, round_=1, blend=.015))
    for i, x in enumerate((-.24, -.08, .08, .24)):
        ridges.append(rod(f"fold{i}", [x*.2, .08, -.14], [x*1.15, .085, .58], .022, SL, round_=1, blend=.015))
    rim = [rod(f"rim{i}", a, b, .03, SN, round_=1, blend=.04) for i, (a, b) in enumerate(())]
    return "Snow angel: the shape of head, wings and skirt pressed into a patch of snow", [layer("Snow", "snow", [grp("ground", slab+cut+ridges)]+rim)], {"setting": ["garden", "playground"], "depicts": "angel"}


@piece("gingerbread_train")
def gingerbread_train():
    # gingerbread locomotive .34 long, .27 high, .15 wide: boiler, cab, cowcatcher, six iced wheels
    G, GD, IC, RD, PK, GR, YE = "#a9642f", "#87491f", "#f5f1e8", "#c5303a", "#e88a95", "#8fae4c", "#e8b63e"
    def turn(n, shapes): return grp(n, shapes, rotate=[0, 26, 0])
    body = [bx("chassis", -.14, .15, .05, .082, -.045, .045, GD, round=.006),
            cyl("boiler", [-.04, .125, 0], .055, .17, G, axis="x", round=.04),
            grp("cab", [bx("house", .035, .155, .07, .215, -.063, .063, G, round=.006), bx("win", .06, .115, .135, .188, -.1, .1, GD, mode="sub"),
                        bx("rear", .13, .2, .135, .188, -.032, .032, GD, mode="sub"), bx("front", .02, .06, .175, .2, -.03, .03, GD, mode="sub")]),
            cyl("saddle", [-.085, .085, 0], .028, .035, GD),
            lathe("chimney", [-.092, 0, 0], [[.019, .168], [.031, .228]], G), lathe("dome", [-.02, 0, 0], [[.019, .17], [.022, .195], [.019, .208]], GD),
            poly("catcher", [(-.19, .015), (-.118, .015), (-.118, .08)], -.055, .055, GD, soft=.002),
            bx("eave", .02, .17, .208, .222, -.076, .076, G, round=.004), poly("roof", [(.02, .22), (.17, .22), (.155, .252), (.035, .252)], -.07, .07, G, soft=.004)]
    ice = [bx("cap", .014, .176, .238, .262, -.074, .074, IC, round=.011)]
    ice += [ball(f"drip{i}{s}", [.028+i*.027, .222+(i % 2)*.004, s*.075], [.022, .026 if i % 2 else .036, .014], IC) for i in range(6) for s in (-1, 1)]
    ice += [ball(f"crown{i}{s}", [.028+i*.027, .24, s*.07], [.032, .022, .022], IC) for i in range(6) for s in (-1, 1)]
    for i, x in enumerate((-.1, -.065, -.03, .005)):
        ice.append(torus(f"band{i}", [x, .125, 0], .055, .0042, IC, axis="x"))
    ice += [torus("face", [-.126, .125, 0], .044, .006, IC, axis="x"), torus("lip", [-.092, .226, 0], .028, .008, IC, axis="y"),
            torus("domecap", [-.02, .2, 0], .016, .005, IC)]
    for s in (-1, 1):
        ice += [bent(f"winframe{s}", [(.055, .13, s*.063), (.12, .13, s*.063), (.12, .175, s*.063), (.0875, .195, s*.063), (.055, .175, s*.063), (.055, .13, s*.063)], .0042, IC, f=.008),
                rod(f"corner{s}", [.152, .09, s*.062], [.152, .208, s*.062], .0042, IC, round_=1), rod(f"corner_b{s}", [.038, .09, s*.062], [.038, .208, s*.062], .0042, IC, round_=1),
                rod(f"sill{s}", [-.135, .082, s*.045], [.15, .082, s*.045], .0042, IC, round_=1)]
    ice += [rod(f"slat{i}", [-.19, .02, z], [-.119, .082, z], .0055, IC, round_=1) for i, z in enumerate((-.044, -.022, 0, .022, .044))]
    ice += [rod("bar", [-.188, .019, -.052], [-.188, .019, .052], .0065, IC, round_=1)]
    candy = [ball("nose", [-.13, .125, 0], [.018, .034, .034], RD), ball("topper", [-.092, .236, 0], [.028, .018, .028], RD),
             ball("buffer", [-.135, .07, .045], .024, PK, mirror="z"), ball("dome_red", [-.02, .212, 0], [.026, .018, .026], RD)]
    for i, (x, z, c) in enumerate(((.04, -.03, RD), (.07, .02, GR), (.095, -.015, YE), (.12, .03, PK), (.145, -.03, GR), (.06, -.045, YE), (.13, -.005, RD), (.045, .04, PK), (.1, .048, RD), (.155, .025, YE))):
        candy.append(ball(f"drop{i}", [x, .262, z], [.017, .012, .017], c))
    wheels, parts = [], {}
    for n, (x, r) in enumerate(((-.082, .032), (-.012, .032), (.098, .05)), 1):
        bk, wi = [], [rod("axle", [x, r, -.066], [x, r, .066], .007, GD)]
        for s in (-1, 1):
            z = s*.062
            bk.append(cyl(f"disc{s}", [x, r, z], r, .014, G, axis="z", round=.08))
            zz = z+s*.0075
            wi.append(torus(f"rim{s}", [x, r, zz], r*.8, .0038, IC, axis="z"))
            wi += [box(f"spoke{s}{k}", [x, r, zz-s*.0006], [r*1.6, .0055, .005], IC, rotate=[0, 0, k*45]) for k in range(4)]
            wi.append(ball(f"hub{s}", [x, r, zz+s*.002], [r*.45, r*.45, .012], RD))
        wheels += [layer(f"Bread_wheel_{n}", "bread", [turn("w", bk)]), layer(f"Sugar_wheel_{n}", "sugar", [turn("i", wi)], rough=.5)]
        parts[f"wheel_{n}"] = part([f"Bread_wheel_{n}", f"Sugar_wheel_{n}"], "spin", [x*cs(26), r, -x*sn(26)], [sn(26), 0, cs(26)])
    return "Gingerbread train: iced locomotive with boiler, cab, cowcatcher, candy drops and six iced wheels", [
        layer("Bread", "bread", [turn("loco", body)], rough=.65), layer("Sugar", "sugar", [turn("icing", ice)], rough=.5), layer("Sugar_candy", "sugar", [turn("candy", candy)], rough=.25)]+wheels, X(mount="surface", parts=parts)


@piece("yule_log")
def yule_log():
    # chocolate roll cake .34 long, .13 across, on the ground of a table: bark ridges, cream swirl, meringue mushrooms, holly
    CH, CL, CD, CR, W, TAN, RD, G = "#7d4a2d", "#9c6846", "#5e3620", "#f0d9a8", "#f4ecdc", "#c79a72", "#bd2630", "#3f6e35"
    Y0, RR = .064, .066
    def turn(n, shapes): return grp(n, shapes, rotate=[0, 32, 0])
    log = [cyl("roll", [0, Y0, 0], RR, .30, CH, axis="x", round=.04)]
    rnd = random.Random(3)
    for i, a in enumerate(range(-100, 120, 24)):
        pts = [[x, Y0+(RR+.0005)*cs(a+d), (RR+.0005)*sn(a+d), .0062] for x, d in zip((-.143, -.05, .05, .143), [rnd.uniform(-9, 9) for _ in range(4)])]
        log.append(spl(f"bark{i}", pts, CL if i % 2 else CH, blend=.004))
    log += [cyl("face", [-.1505, Y0, 0], RR-.008, .006, CD, axis="x")]
    spiral = []
    n = 34
    for i in range(n+1):
        t = i/n; a = math.radians(t*360*2.15); r = .006+t*(RR-.02)
        spiral.append((-.1545, Y0+r*math.cos(a), r*math.sin(a)))
    cream = [rod(f"swirl{i}", a, b, .0062, CR, round_=1) for i, (a, b) in enumerate(zip(spiral, spiral[1:]))]
    def shroom(n, at, s, tilt):
        return grp(n, [lathe("stem", [0, 0, 0], [[.011*s, 0], [.009*s, .016*s], [.0085*s, .034*s]], W),
                       grp("cap", [ball("dome", [0, .033*s, 0], [.046*s, .04*s, .046*s], TAN), bx("under", -.04, .04, -.02, .032*s, -.04, .04, W, mode="sub")]),
                       ball("dot", [.008*s, .051*s, .009*s], .009*s, W), ball("dot2", [-.012*s, .048*s, -.002], .008*s, W), ball("dot3", [.002, .046*s, .019*s], .007*s, W)], at=P(*at), rotate=tilt)
    shrooms = [shroom("m1", [-.07, .12, .012], 1.0, [0, 0, 7]), shroom("m2", [-.028, .125, -.01], 1.18, [0, 0, -5]), shroom("m3", [.085, .018, .078], 1.15, [14, 0, -8])]
    hl = [leaf("h1", [.055, .128, 0], 150, 36, .08, .045, G, t=.007, notch=True), leaf("h2", [.062, .128, 0], 12, 22, .085, .048, "#4d8040", t=.007, notch=True),
          leaf("h3", [.09, .02, .075], -28, 8, .08, .044, G, t=.007, notch=True), leaf("h4", [.075, .016, .075], 208, 2, .07, .04, "#4d8040", t=.007, notch=True),
          rod("twig", [.06, .12, 0], [.055, .134, 0], .006, G), rod("twig2", [.085, .02, .05], [.085, .02, .08], .007, G)]
    berries = [ball(f"b{i}", p, .02, RD) for i, p in enumerate(([.05, .138, .006], [.068, .139, .012], [.06, .139, -.01], [.062, .03, .083], [.073, .019, .09]))]
    return "Yule log: chocolate roll cake with bark ridges, a cream swirl on the cut end, mushrooms and holly", [
        layer("Chocolate", "chocolate", [turn("log", log)], rough=.55), layer("Food", "cheese", [turn("swirl", cream)], rough=.6),
        layer("Sugar_mushrooms", "sugar", [turn("shrooms", shrooms)], rough=.6), layer("Sugar_holly", "sugar", [turn("holly", hl)], rough=.45),
        layer("Sugar_berries", "sugar", [turn("berries", berries)], rough=.25)], X(mount="surface", setting=["festival", "kitchen"])


@piece("tinsel")
def tinsel():
    # garland .75 across lying in a loose coil, 8 cm thick: one tuft of short spikes repeated, silver outside, gold inside
    SI, GO = "#c9ced6", "#d5b24e"
    def path(t, a0, turns, r0, r1, y0, y1):
        a = math.radians(a0+t*360*turns); r = r0+(r1-r0)*t
        return (r*math.cos(a), y0+(y1-y0)*t, r*math.sin(a))
    out = {}
    for name, col, args, L in (("silver", SI, (105, 1.2, .31, .19, .042, .055), 1.85), ("gold", GO, (-75, 1.22, .15, .33, .11, .046), 1.75)):
        n = int(L/.047)
        pts = [path(i/n, *args) for i in range(n+1)]
        k = [rod(f"core{i}", a, b, .014, col, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        for i, (a, b) in enumerate(zip(pts, pts[1:]+[add(pts[-1], [pts[-1][j]-pts[-2][j] for j in range(3)])])):
            yaw = math.degrees(math.atan2(b[0]-a[0], b[2]-a[2]))
            spikes = []
            for j in range(11):
                q = j*360/11+i*26
                spikes.append(grp(f"s{j}", [lathe("p", [0, 0, 0], [[.0078, .004], [.0036, .06 if j % 2 else .048]], col)], rotate=[(18, 52)[j % 2], 0, P(q)[0]]))
            k.append(grp(f"tuft{i}", spikes, at=P(*a), rotate=[0, P(yaw)[0], 0]))
        out[name] = k
    return "Tinsel: thick silver and gold garland lying in a loose coil", [
        layer("Plastic_silver", "plastic", out["silver"], rough=.25, metal=.85, finish="plated"), layer("Plastic_gold", "plastic", out["gold"], rough=.25, metal=.85, finish="plated")], X(mount="surface")


@piece("jingle_bells")
def jingle_bells():
    # four brass sleigh bells 7 cm across on a red bow and ribbon, .24 high
    B, BD, IN, R_, RD = "#d8ac45", "#b58c31", "#3a2a12", "#c22a2c", "#8e1a1e"
    def bell(n, at, yaw, tip, r=.037):
        k = [ball("out", [0, 0, 0], 2*r, B), torus("band", [0, 0, 0], r*.99, .0035, BD), ball("in", [0, 0, 0], 2*r-.008, IN, mode="sub"),
             bx("slot", -.0062, .0062, -r*1.3, -r*.2, -.022, r*1.3, IN, mode="sub"), ball("eye", [.0, -r*.2, r*.95], [.02, .02, .03], IN, mode="sub"),
             ball("eye2", [0, -r*.95, -.022], [.02, .02, .02], IN, mode="sub"), ball("clap", [0, -r*.55, 0], .02, BD),
             cyl("cap", [0, r, 0], .011, .012, BD, round=.2), torus("lug", [0, r+.01, 0], .008, .0032, BD, axis="z")]
        return grp(n, k, at=P(*at), rotate=[tip[0], yaw, tip[1]])
    bells = [bell("front", [0, .04, .016], 0, [-6, 0]), bell("left", [-.058, .072, 0], -30, [0, -22]), bell("right", [.058, .072, 0], 30, [0, 22]), bell("back", [0, .107, -.012], 0, [-14, 0])]
    hub = [ball("hub", [0, .093, 0], .03, BD), rod("a", [0, .093, 0], [-.045, .1, 0], .007, BD), rod("b", [0, .093, 0], [.045, .1, 0], .007, BD), rod("c", [0, .093, 0], [0, .06, .012], .007, BD),
           rod("d", [0, .093, 0], [0, .15, 0], .007, BD)]
    ribbon = [bow("bow", [0, .165, .02], .075, R_, RD, tail=1.0), bx("hang", -.01, .01, .165, .262, .002, .008, R_, round=.002), rod("knot_in", [0, .148, 0], [0, .165, .022], .008, R_),
              torus("loop", [0, .275, .005], .014, .0038, R_, axis="z")]
    return "Jingle bells: four slotted brass bells hung under a red ribbon bow", [
        layer("Brass", "brass", bells+hub, rough=.28, finish="polished"), layer("Cloth", "silk", ribbon, rough=.45)], X(mount="ceiling", aka=["jingle bell", "sleigh bells"])


@piece("ice_rink")
def ice_rink():
    # skating rink 10 x 7 m with a snow bank 11.6 x 8.6, wooden rail fence .95 m open at the front, six lamp posts
    SN, IC, W, WD, M, L = "#edf1f6", "#c4e4f7", "#8b5d3c", "#6d462c", "#565b63", "#fbf1c8"
    def stadium(n, hx, hz, r, y0, y1, c, **k):
        return grp(n, [bx("a", -hx+r, hx-r, y0, y1, -hz, hz, c), bx("b", -hx, hx, y0, y1, -hz+r, hz-r, c), cyl("c", [hx-r, (y0+y1)/2, hz-r], r, y1-y0, c, mirror="xz", round=0)], **k)
    rnd = random.Random(2)
    bank = [stadium("bank", 5.5, 4.0, 2.1, 0, .3, SN)]
    for i in range(30):
        a = i*12
        x = max(-3.6, min(3.6, 6*cs(a)))+1.75*cs(a); z = max(-2.0, min(2.0, 5*sn(a)))+1.75*sn(a)
        bank.append(ball(f"drift{i}", [x+rnd.uniform(-.1, .1), .1, z+rnd.uniform(-.1, .1)], [1.3, .4+rnd.uniform(0, .12), 1.3], SN, blend=.3))
    bank.append(stadium("basin", 4.8, 3.3, 1.6, .2, .9, SN, mode="sub"))
    ice = [stadium("ice", 4.83, 3.33, 1.62, .1, .24, IC)]
    # fence path on the bank just outside the ice, open at the front
    hx, hz, r = 5.0, 3.5, 1.7
    pts = [(1.0, hz)]
    for cx, cz, a0 in ((hx-r, hz-r, 90), (hx-r, -(hz-r), 0), (-(hx-r), -(hz-r), -90), (-(hx-r), hz-r, -180)):
        pts += [(cx+r*cs(a0-q), cz+r*sn(a0-q)) for q in (0, 30, 60, 90)]
    pts.append((-1.0, hz))
    posts, rails = [], []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = math.dist(a, b); m = max(1, round(d/1.05))
        qs = [(a[0]+(b[0]-a[0])*j/m, a[1]+(b[1]-a[1])*j/m) for j in range(m+1)]
        for j, q in enumerate(qs[:-1]):
            posts.append(bx(f"post{i}_{j}", q[0]-.075, q[0]+.075, .22, 1.17, q[1]-.075, q[1]+.075, WD, round=.025))
        for h in (.68, 1.03): rails.append(rod(f"rail{i}_{h}", [a[0], h, a[1]], [b[0], h, b[1]], .065, W, round_=1))
    posts.append(bx("post_end", -1.075, -.925, .22, 1.17, hz-.075, hz+.075, WD, round=.025))
    lamps, bulbs = [], []
    for i, (x, z) in enumerate(((-5.15, 2.2), (5.15, 2.2), (-5.15, -2.2), (5.15, -2.2), (-1.3, -3.75), (1.3, -3.75))):
        lamps += [rod(f"pole{i}", [x, .2, z], [x, 3.1, z], .075, M), cyl(f"foot{i}", [x, .36, z], .15, .2, M, round=.2), cyl(f"cap{i}", [x, 3.45, z], .2, .09, M, round=.3), cyl(f"seat{i}", [x, 3.1, z], .12, .08, M, round=.3)]
        bulbs.append(lathe(f"glass{i}", [x, 0, z], [[.11, 3.12], [.17, 3.42]], L))
    return "Ice rink: oval sheet of ice in a snow bank with a wooden rail fence, an opening at the front and lamp posts", [
        layer("Snow", "snow", [grp("snowbank", bank, size=.8)]), layer("Ice", "ice", [grp("i", ice, size=.8)], rough=.08), layer("Wood", "lumber", [grp("w", posts+rails, size=.8)]), layer("Steel", "steel", [grp("s", lamps, size=.8)], finish="painted"),
        layer("Lamp", "lamp", [grp("l", bulbs, size=.8)])], {"setting": ["town", "festival"]}


@piece("snow_fort")
def snow_fort():
    # snow fort 3.6 x 3.6 m on a snow patch 5 m, walls 1.6 m of packed snow blocks with merlons and an arched doorway in front
    S1, S2, S3, BASE = "#eaf1f9", "#e2ebf6", "#f0f5fb", "#eef2f6"
    rnd = random.Random(5)
    H_, T, n, L = .3, .36, 7, .46
    half = 1.61
    walls = []
    for side, (yaw) in enumerate((0, 90, 180, 270)):
        k = []
        for c in range(5):
            y = .12+c*H_
            off = c % 2
            x = -half-T/2 if off == 0 else -half+T/2
            end = half-T/2 if off == 0 else half+T/2
            w = (end-x)/n
            xs = [x+i*w for i in range(n+1)] if c % 2 == 0 else [x]+[x+(i+.5)*w for i in range(n)]+[end]
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                if side == 0 and c < 2 and abs(a+b) < .6: continue
                k.append(bx(f"b{c}_{i}", a-.004, b+.004, y, y+H_+.012, half-T/2+rnd.uniform(-.005, .005), half+T/2+rnd.uniform(-.005, .005), (S1, S2, S3)[rnd.randrange(3)], round=.3))
        for i, x in enumerate((-1.25, -.625, 0, .625, 1.25)):
            k.append(bx(f"merlon{i}", x-.17, x+.17, .12+5*H_-.01, .12+5*H_+.31, half-T/2+.02, half+T/2-.02, (S1, S3)[i % 2], round=.35))
        k.append(bx(f"corner", half-.2, half+.2, .12+5*H_-.01, .12+5*H_+.34, half-.2, half+.2, S2, round=.35))
        if side == 0:
            k += [bx("door", -.55, .55, -.1, .72, 1.2, 2.1, S2, mode="sub"), cyl("arch", [0, .72, half], .55, .9, S2, axis="z", mode="sub")]
        walls.append(grp(f"wall{side}", k, rotate=[0, yaw, 0]))
    arch = [grp(f"vous{i}", [bx("s", -.11, .11, -.13, .14, -T/2-.015, T/2+.015, (S3, S1)[i % 2], round=.3)], at=P(.66*cs(a), .72+.66*sn(a), half), rotate=[0, 0, a-90]) for i, a in enumerate((12, 46, 90, 134, 168))]
    ground = [cyl("pad", [0, .07, 0], 2.05, .14, BASE, round=.5)]
    for i in range(14):
        a = i*360/14
        ground.append(ball(f"drift{i}", [2.0*cs(a)+rnd.uniform(-.1, .1), .045, 2.0*sn(a)+rnd.uniform(-.1, .1)], [1.1+rnd.uniform(-.2, .2), .18, 1.1+rnd.uniform(-.2, .2)], BASE, blend=.2))
    return "Snow fort: square walls of packed snow blocks with battlements and an arched doorway", [layer("Snow", "snow", walls+arch), layer("Snow_ground", "snow", [grp("patch", ground)])], {"setting": ["garden", "playground"], "aka": ["snow castle"]}


@piece("carved_pumpkin")
def carved_pumpkin():
    # jack-o'-lantern .34 wide, .28 body, .38 with stem: hollow ribbed shell, triangle eyes and nose, toothed grin
    O, O2, IN, ST = "#e2721c", "#d96a17", "#f3b13f", "#7d7440"
    lobes = [grp(f"rib{i}", [ball("lobe", [0, .138, .068], [.11, .272, .2], O if i % 2 else O2)], rotate=[0, i*30, 0], blend=.006) for i in range(12)]
    lobes = [ball("core", [0, .135, 0], [.27, .24, .27], O)]+lobes
    hollow = [ball("cavity", [0, .137, 0], [.29, .235, .29], IN, mode="sub")]
    def cut(n, pts): return poly(n, pts, .05, .25, IN, mode="sub")
    face = [cut("eye_l", [(-.108, .162), (-.026, .152), (-.096, .22)]), cut("eye_r", [(.026, .152), (.108, .162), (.096, .22)]), cut("nose", [(-.022, .128), (.022, .128), (0, .162)])]
    mouth = [poly("m1", [(-.112, .132), (-.066, .068), (-.042, .11)], .05, .25, IN), poly("m2", [(-.07, .074), (-.02, .05), (-.02, .098), (-.056, .114)], .05, .25, IN),
             poly("m3", [(-.024, .054), (.024, .054), (.024, .097), (-.024, .097)], .05, .25, IN), poly("m4", [(.02, .05), (.07, .074), (.056, .114), (.02, .098)], .05, .25, IN),
             poly("m5", [(.066, .068), (.112, .132), (.042, .11)], .05, .25, IN),
             bx("tooth_top", -.044, -.019, .082, .14, .0, .3, IN, mode="sub"), bx("tooth_top2", .019, .044, .082, .14, .0, .3, IN, mode="sub"), bx("tooth_low", -.014, .014, .03, .071, .0, .3, IN, mode="sub")]
    body = [grp("pumpkin", lobes+hollow+face+[grp("mouth", mouth, mode="sub")])]
    stem = [fine("stem", [spl("s", [[0, .262, 0, .028], [.003, .305, 0, .017], [.02, .34, 0, .012], [.045, .36, 0, .011]], ST)], 4), cyl("collar", [0, .266, 0], .036, .012, ST, round=.3)]
    return "Carved pumpkin: hollow ribbed jack-o'-lantern with slanted eyes, nose and toothed grin", [
        layer("Vegetable", "vegetable", body, rough=.55), layer("Wood", "vegetable", stem, rough=.8)], H(mount="surface", aka=["jack-o'-lantern", "halloween pumpkin"], sockets={"flame": {"for": "fire", "at": [0, .04, 0], "size": .05}})


@piece("candy_bucket")
def candy_bucket():
    # plastic pumpkin pail .23 wide, .17 high, .30 with the bail up, filled with wrapped candy
    O, OD, K, W = "#ef7d1c", "#d4660f", "#232022", "#f2eee4"
    prof = [[.062, 0], [.094, .014], [.114, .055], [.116, .09], [.106, .135], [.088, .168]]
    def grooves(c, d): return [box(f"groove{i}", [0, .09, 0], [.006, .4, .4], c, rotate=[0, a, 0], mode="seam", blend=d) for i, a in enumerate((18, 54, 90, 126, 162))]
    pail = [grp("pail", [lathe("body", [0, 0, 0], prof, O)]+grooves(OD, .0045)+[lathe("hollow", [0, 0, 0], [[.07, .012], [.104, .055], [.107, .09], [.097, .135], [.08, .168], [.08, .19]], OD, mode="sub")]),
            torus("rim", [0, .167, 0], .085, .007, O), cyl("lug", [.099, .15, 0], .014, .02, O, axis="x", round=.2, mirror="x")]
    big = [[r+.0022, y] for r, y in prof]
    def p(n, pts): return poly(n, pts, .02, .2, K)
    shapes = [p("eye_l", [(-.066, .092), (-.022, .092), (-.044, .132)]), p("eye_r", [(.022, .092), (.066, .092), (.044, .132)]), p("nose", [(-.014, .07), (.014, .07), (0, .095)]),
              p("m1", [(-.074, .074), (-.042, .033), (-.035, .056)]), p("m2", [(-.043, .033), (0, .022), (0, .052), (-.036, .057)]), p("m3", [(0, .022), (.043, .033), (.036, .057), (0, .052)]),
              p("m4", [(.042, .033), (.074, .074), (.035, .056)])]
    teeth = [bx("t1", -.027, -.011, .045, .09, 0, .3, K, mode="sub"), bx("t2", .011, .027, .045, .09, 0, .3, K, mode="sub"), bx("t3", -.009, .009, 0, .033, 0, .3, K, mode="sub")]
    decal = [grp("face", [lathe("skin", [0, 0, 0], big, K), lathe("under", [0, 0, 0], [[.06, -.01]]+[[r-.003, y] for r, y in prof[1:]]+[[.084, .19]], K, mode="sub"),
                          grp("features", shapes+teeth, mode="intersect")])]
    handle = [bent("bail", [(.108, .15, 0), (.11, .21, 0), (.075, .272, 0), (0, .295, 0), (-.075, .272, 0), (-.11, .21, 0), (-.108, .15, 0)], .0042, K, f=.04)]
    rnd = random.Random(9)
    cols = ["#c8323c", "#e8a92c", "#8e4fb0", "#e7dfd0", "#d9607f", "#7a9e3f", "#c9782a"]
    candy = [lathe("heap", [0, 0, 0], [[.082, .12], [.085, .155], [.05, .172]], "#a8552f")]
    spots = [(0, 0, .195)]+[(.036*cs(a), .036*sn(a), .188) for a in range(0, 360, 60)]+[(.066*cs(a+12), .066*sn(a+12), .17) for a in range(0, 360, 33)]
    candy += [ball(f"sweet{i}", [x, y+rnd.uniform(-.005, .008), z], rnd.uniform(.031, .039), cols[i % 7]) for i, (x, z, y) in enumerate(spots)]
    for i, (x, z) in enumerate(((-.05, .02), (.01, -.04))):
        candy += [rod(f"stick{i}", [x, .17, z], [x*1.15, .212, z], .0035, W), torus(f"pop{i}", [x*1.15, .223, z], .012, .0045, W, axis="z")]
    return "Candy bucket: orange plastic pumpkin pail with a black face and bail, heaped with sweets", [
        layer("Plastic", "plastic", pail), layer("Plastic_face", "plastic", decal, rough=.45), layer("Plastic_handle", "plastic", handle), layer("Sugar", "sugar", candy, rough=.25)], H(mount="ground", aka=["trick or treat", "halloween bucket"], parts={"handle": part(["Plastic_handle"], "hinge", [0, .15, 0], [1, 0, 0])})


@piece("cauldron_with_green_brew")
def cauldron():
    # iron cauldron .52 wide over the ears, .40 high, three legs; empty, the brew is a socket
    I, ID, B = "#4b4d54", "#303238", "#a57c42"
    pot = shell("pot", [[.09, .07], [.165, .095], [.215, .15], [.228, .21], [.212, .28], [.182, .335], [.18, .355], [.197, .37]], .018, I, floor=.022, inside=ID)
    lip = torus("lip", [0, .372, 0], .19, .016, I)
    legs = [grp(f"leg{i}", [lathe("l", [0, 0, 0], [[.019, 0], [.022, .03], [.035, .11]], I)], at=P(.13*sn(a), 0, .13*cs(a)), rotate=[-16*cs(a), 0, 16*sn(a)], blend=.012) for i, a in enumerate((-48, 48, 180))]
    ears = [grp(f"ear{s}", [torus("ring", [s*.233, .29, 0], .034, .01, I, axis="z"), bx("boss", s*.2-.018, s*.2+.018, .305, .335, -.02, .02, I, round=.008, blend=.008)]) for s in (-1, 1)]
    band = [torus("band", [0, .212, 0], .2275, .0065, B)]
    return "Witch cauldron: round cast iron pot with a rolled lip, brass band, two ring ears and three legs, ready for a green brew", [
        layer("Cast_iron", "cast_iron", [pot, lip]+legs+ears), layer("Brass", "brass", band, rough=.5)], H(aka=["witch cauldron", "cauldron"], sockets={"brew": {"for": "potion", "at": [0, .315, 0], "size": .36}})


@piece("spider_decoration")
def spider_decoration():
    # plush spider .55 across the legs, .2 high, facing +z: big abdomen, eight jointed banded legs, amber eyes
    B, BD, BL, EY = "#705645", "#5a4435", "#b39274", "#8a4a1c"
    body = [ball("abdomen", [0, .14, -.085], [.15, .13, .18], B), ball("thorax", [0, .105, .035], [.12, .082, .12], BD, blend=.018),
            ball("headbump", [0, .115, .08], [.085, .066, .062], BD, blend=.015),
            ball("patch", [0, .198, -.085], [.05, .02, .12], BL, blend=.012)]
    body += [fine(f"palp{s}", [spl("p", [[s*.022, .1, .095, .017], [s*.036, .085, .135, .013], [s*.03, .045, .15, .01]], BD)], 2) for s in (-1, 1)]
    eyes = [ball("eye", [.022, .122, .108], .026, EY, mirror="x"), ball("eye_s", [.043, .128, .09], .017, EY, mirror="x")]
    pupils = [ball("pupil", [.0225, .123, .1185], .013, "#120c08", mirror="x")]
    legs = []
    for i, (hz, knee, foot) in enumerate((((.065), (.13, .17, .15), (.19, .012, .255)), ((.04), (.18, .175, .075), (.285, .012, .11)),
                                          ((.012), (.18, .17, -.015), (.29, .012, -.055)), ((-.012), (.14, .17, -.095), (.2, .012, -.225)))):
        for s in (-1, 1):
            k = (s*knee[0], knee[1], knee[2]); f = (s*foot[0], foot[1], foot[2])
            hip = (s*.035, .1, hz)
            mid = (k[0]*.45+f[0]*.55+s*.012, k[1]*.45+f[1]*.55+.022, k[2]*.45+f[2]*.55)
            legs.append(spl(f"thigh{i}{s}", [[*hip, .019], [(hip[0]+k[0])/2, k[1]*.93, (hip[2]+k[2])/2, .016], [*k, .0155]], B))
            legs.append(spl(f"shin{i}{s}", [[*k, .0155], [*mid, .0125], [*f, .0095]], B))
            legs.append(ball(f"knee{i}{s}", list(k), .037, BL))
            legs.append(ball(f"ankle{i}{s}", list(mid), .029, BL))
    return "Spider decoration: plush spider with a big abdomen, eight bent banded legs and amber eyes", [
        layer("Fur", "fur", [grp("body", body)]+legs), layer("Plastic_eyes", "plastic", eyes, rough=.12), layer("Obsidian", "obsidian", pupils)], H(depicts="spider", aka=["toy spider"])


@piece("haunted_tree")
def haunted_tree():
    # dead tree 4.2 m high, 4 m wide: twisted trunk, spreading roots, bare crooked branches, hollow eyes and a mouth
    W, WD, IN = "#877260", "#736050", "#231a14"
    trunk = [spl("trunk", [[0, .05, 0, .46], [-.06, .6, 0, .33], [.04, 1.3, 0, .33], [-.02, 1.85, 0, .25], [.06, 2.35, 0, .17]], W, blend=.1)]
    for i, (a, l) in enumerate(((20, 1.0), (85, .85), (150, .95), (215, .9), (290, 1.05), (340, .8))):
        trunk.append(spl(f"root{i}", [[.1*cs(a), .55, .1*sn(a), .2], [.45*cs(a+8), .14, .45*sn(a+8), .13], [l*cs(a-6), .045, l*sn(a-6), .045]], W, blend=.14))
    trunk += [spl("twist", [[.2, .3, .24, .09], [-.16, .75, .29, .07], [-.29, 1.35, .12, .06], [-.1, 1.95, .2, .05]], WD, blend=.07),
              spl("twist2", [[-.27, .35, .18, .09], [.24, .8, .22, .065], [.3, 1.4, .1, .06], [.12, 2.0, .16, .05]], WD, blend=.07),
              ball("brow", [0, 1.56, .25], [.56, .14, .2], WD, blend=.09)]
    face = [ball("eye_l", [-.125, 1.42, .32], [.16, .19, .3], IN, mode="sub"), ball("eye_r", [.13, 1.43, .32], [.16, .19, .3], IN, mode="sub"),
            grp("mouth", [ball("hole", [0, .99, .33], [.36, .3, .34], IN), ball("lid", [0, 1.17, .33], [.46, .24, .5], IN, mode="sub")], mode="sub"),
            ball("nose", [0, 1.23, .31], [.11, .15, .13], W, blend=.05)]
    br = []
    def limb(n, pts): br.append(spl(n, pts, W, blend=.04))
    limb("l1", [[-.02, 1.8, 0, .17], [-.55, 2.25, .05, .11], [-1.05, 2.3, 0, .08], [-1.45, 2.75, .05, .055]])
    limb("l1a", [[-1.45, 2.75, .05, .055], [-1.8, 2.8, .1, .04], [-2.0, 3.15, .08, .027]])
    limb("l1b", [[-1.45, 2.75, .05, .05], [-1.45, 3.1, -.1, .037], [-1.65, 3.45, -.12, .027]])
    limb("l1c", [[-1.05, 2.3, 0, .06], [-1.45, 2.1, .2, .04], [-1.75, 2.25, .3, .027]])
    limb("l1d", [[-.55, 2.25, .05, .07], [-.75, 2.8, .2, .05], [-.65, 3.15, .3, .027]])
    limb("r1", [[.02, 1.9, 0, .17], [.6, 2.25, -.05, .11], [1.0, 2.65, 0, .075], [1.55, 2.75, -.05, .05]])
    limb("r1a", [[1.55, 2.75, -.05, .05], [1.8, 3.1, 0, .037], [2.05, 3.2, .05, .027]])
    limb("r1b", [[1.55, 2.75, -.05, .045], [1.85, 2.5, .05, .035], [1.95, 2.2, .1, .027]])
    limb("r1c", [[1.0, 2.65, 0, .06], [1.0, 3.15, .2, .042], [1.3, 3.5, .25, .027]])
    limb("r1d", [[.6, 2.25, -.05, .06], [1.0, 2.05, -.3, .04], [1.4, 2.2, -.45, .027]])
    limb("top", [[.06, 2.3, 0, .16], [-.14, 2.9, -.05, .1], [.12, 3.4, 0, .065], [0, 3.85, -.05, .04]])
    limb("top_a", [[0, 3.85, -.05, .04], [.22, 4.05, -.05, .032], [.2, 4.3, 0, .027]])
    limb("top_b", [[0, 3.85, -.05, .035], [-.3, 4.0, 0, .03], [-.42, 4.25, .05, .027]])
    limb("top_c", [[-.14, 2.9, -.05, .075], [-.6, 3.4, -.25, .048], [-.95, 3.95, -.2, .027]])
    limb("top_d", [[.12, 3.4, 0, .05], [.55, 3.6, .15, .037], [.75, 4.05, .2, .027]])
    limb("top_e", [[.06, 2.35, 0, .11], [.4, 3.0, -.3, .065], [.7, 3.15, -.55, .04], [.75, 3.55, -.7, .027]])
    limb("back", [[0, 1.95, -.05, .14], [-.15, 2.4, -.55, .08], [.1, 2.7, -.9, .048], [-.05, 3.15, -1.05, .027]])
    for k, (a, b) in enumerate((([-1.8, 2.8, .1], [-2.05, 2.6, .15]), ([-1.45, 3.1, -.1], [-1.2, 3.35, -.1]), ([-.75, 2.8, .2], [-1.05, 3.0, .3]), ([1.8, 3.1, 0], [1.75, 3.45, 0]), ([1.0, 3.15, .2], [.75, 3.4, .3]),
                                ([-.6, 3.4, -.25], [-.95, 3.45, -.3]), ([.55, 3.6, .15], [.9, 3.62, .2]), ([1.85, 2.5, .05], [2.15, 2.55, .05]), ([.12, 3.4, 0], [.35, 3.85, -.1]), ([-1.05, 2.3, 0], [-1.05, 1.95, -.15]))):
        br.append(rod(f"twig{k}", a, b, .025, W, round_=1, blend=.02))
    limb("fore", [[.08, 2.2, .05, .09], [.35, 2.55, .45, .055], [.3, 2.95, .75, .027]])
    return "Haunted tree: bare gnarled twisted tree with spreading roots, crooked branches and a friendly spooky hollow face", [
        layer("Wood", "log", [grp("tree", trunk+face)]+br, rough=.85)], H(aka=["spooky tree"])


run(__file__)
