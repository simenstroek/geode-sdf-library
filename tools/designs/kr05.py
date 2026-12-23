"""KR05, Korean props: teapot, kettle, brush pot, baskets, boxes, brazier, bucket, abacus, sickle, fan, cushion, pipe, hardware, bell, mat.
Usage: python tools/designs/kr05.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, horn, L
from kr04 import R, rod, spl, cr, oval, spec

BR, BRD, BRL = "#c09a45", "#96732f", "#d4b25c"
IRON, IRON_L = "#565a5f", "#74777a"
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def mat(**k): return {n: ({"material": v} if isinstance(v, str) else v) for n, v in k.items()}
def twist(n, y, r0, r, c, tilt=38):
    """Twisted cord rim: tilted lobes repeated round a circle."""
    m = round(2*math.pi*r0/(r*1.25))
    return grp(n, [ball("lobe", [0, 0, 0], [r*2.7, r*1.55, r*2.1], c, rotate=[0, 0, tilt])], at=[0, y, 0], repeat=rad(m, r0))
def weave(n, rf, y0, y1, rows, m, c, c2, th=.016):
    """Woven wall: rows of bulging weft stitches, every other row turned half a step."""
    h = (y1-y0)/rows; out = []
    for i in range(rows):
        y = y0+h*(i+.5); r = rf(y)
        out.append(grp(f"row{i}", [ball("stitch", [0, 0, 0], [2*math.pi*r/m*.88, h*1.2, th], c if i % 2 else c2, repeat=rad(m, r))], at=[0, y, 0], rotate=[0, (i % 2)*180/m, 0]))
    return grp(n, out)
def interp(prof):
    def f(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y <= y1: return r0+(r1-r0)*max(0, y-y0)/(y1-y0)
        return prof[-1][0]
    return f


# ---------------------------------------------------------------- celadon teapot
def teapot_celadon():
    C, CD, CL, W, WD = "#8fb59d", "#6f9780", "#cfe0c8", "#b98d5a", "#8a6238"
    prof = cr([(.098, .012), (.138, .033), (.17, .1), (.168, .148), (.146, .2), (.11, .23), (.09, .238)], 20)
    body = [lathe("belly", [0, 0, 0], prof, C), ring("foot", 0, .018, .102, .08, CD),
            spl("spout", [(-.13, .09, 0, .048), (-.19, .12, 0, .033), (-.225, .175, 0, .026), (-.262, .228, 0, .022)], C, blend=.012),
            ring("neck", .224, .244, .098, .08, CL, round=.2),
            lathe("cavity", [0, 0, 0], cr([(0, .025), (.11, .036), (.15, .1), (.148, .148), (.125, .194), (.078, .235), (.079, .27)], 18), CD, mode="sub"),
            rod("spout_bore", (-.215, .16, 0), (-.285, .26, 0), .012, CD, mode="sub"),
            box("spout_lip", [-.29, .266, 0], [.09, .045, .1], C, mode="sub", rotate=[0, 0, 36]),
            grp("lug", [ring("eye", -.014, .014, .024, .01, C)], at=[.128, .229, 0], rotate=[90, 0, 0], mirror="x"),
            ring("band_low", .056, .063, .1615, .14, CL), ring("band_high", .19, .197, .1565, .13, CL)]
    body += [grp("medallions", [cyl("m", [0, 0, .18], .032, .05, CL, axis="z"), cyl("m_in", [0, 0, .18], .022, .09, C, axis="z", mode="sub"), cyl("dot", [0, 0, .178], .01, .04, CL, axis="z")], at=[0, .126, 0], repeat=rad(7, 0))]
    clip = lathe("clip", [0, 0, 0], [[r+.004, y] for r, y in prof], CL, mode="intersect")
    body[-1] = grp("inlay", [body[-1], clip])
    lid = [cyl("flange", [0, .25, 0], .092, .016, C, round=.3), lathe("dome", [0, 0, 0], cr([(.078, .254), (.068, .271), (.04, .284), (0, .288)], 12), C),
           ring("lid_band", .266, .272, .074, .05, CL), cyl("stem", [0, .292, 0], .012, .018, C), ball("knob", [0, .31, 0], [.042, .032, .042], C)]
    arc = lambda t: (.14*cos(t), .27+.15*sin(t), 0)
    handle = [spl("hoop", [(.128, .231, 0, .012), (.152, .27, 0, .014), *[(*arc(t), .016) for t in (25, 50, 70, 90, 110, 130, 155)], (-.152, .27, 0, .014), (-.128, .231, 0, .012)], W)]
    for i, t in enumerate(range(32, 150, 13)):
        p = arc(t); d = (-.14*sin(t), .15*cos(t)); l = math.hypot(*d); d = (d[0]/l*.008, d[1]/l*.008)
        handle.append(rod(f"wrap{i}", (p[0]-d[0], p[1]-d[1], 0), (p[0]+d[0], p[1]+d[1], 0), .0205, WD if i % 3 == 0 else "#c9a06a", round=.3))
    return spec("Celadon teapot: wheel-turned belly on a foot ring, hollowed, an S spout with a bore, two eye lugs, pale inlaid bands and ring medallions; a loose domed lid with a knob; a rattan overhead handle with wrapping turns.",
                "teapot", ["celadon teapot", "tea pot", "pot", "cheongja"], "surface",
                [L("Stoneware", body, .25), L("Stoneware_lid", lid, .25), L("Wicker_handle", handle, .7)],
                mat(Stoneware={"material": "stoneware"}, Stoneware_lid="stoneware", Wicker_handle="wicker") and
                {"Stoneware": {"material": "stoneware"}, "Stoneware_lid": {"material": "stoneware"}, "Wicker_handle": {"material": "wicker"}},
                scale=2, sockets={"spout": {"for": "water", "at": [-.268, .237, 0], "dir": R([-.6, .8, 0]), "size": .024}},
                parts={"lid": {"layers": ["Stoneware_lid"], "joint": "loose"}, "handle": {"layers": ["Wicker_handle"], "joint": "hinge", "pivot": [0, .231, 0], "axis": [1, 0, 0]}})


# ---------------------------------------------------------------- brass kettle
def kettle_brass():
    BK = "#2b2b2b"
    prof = cr([(.132, 0), (.176, .026), (.198, .10), (.19, .165), (.165, .22), (.13, .252), (.10, .262)], 20)
    body = [lathe("belly", [0, 0, 0], prof, BR),
            spl("spout", [(-.16, .09, 0, .052), (-.225, .12, 0, .036), (-.255, .187, 0, .028), (-.305, .258, 0, .023)], BR, blend=.01),
            ring("spout_collar", -.008, .008, .06, .0, BRL),
            ring("neck", .246, .272, .112, .092, BRL, round=.2), ring("girdle", .172, .179, .1875, .15, BRD),
            lathe("cavity", [0, 0, 0], cr([(0, .016), (.158, .032), (.182, .1), (.172, .164), (.145, .215), (.09, .254), (.09, .3)], 18), BRD, mode="sub"),
            rod("spout_bore", (-.255, .19, 0), (-.335, .293, 0), .013, BRD, mode="sub"),
            box("spout_lip", [-.335, .295, 0], [.09, .045, .1], BR, mode="sub", rotate=[0, 0, 38]),
            box("ear", [.158, .238, 0], [.035, .048, .036], BRD, round=.35, mirror="x"), ball("rivet", [.17, .245, 0], [.02, .02, .05], BRL, mirror="x")]
    body.pop(2)
    lid = [cyl("flange", [0, .278, 0], .108, .016, BR, round=.3), lathe("dome", [0, 0, 0], cr([(.09, .284), (.078, .304), (.045, .318), (0, .322)], 12), BR),
           ring("lid_step", .298, .306, .084, .06, BRL, round=.2), cyl("stem", [0, .327, 0], .012, .02, BRD)]
    knob = [ball("knob", [0, .352, 0], [.052, .044, .052], BK)]
    pts = [(.168, .245, 0), (.182, .29, 0), (.172, .375, 0), (.14, .445, 0), (.08, .477, 0), (0, .485, 0)]
    handle = [spl("bail", [(*p, .012) for p in pts] + [(-p[0], p[1], 0, .012) for p in pts[-2::-1]], BR)]
    grip = [spl("grip", [(-.10, .472, 0, .022), (-.05, .483, 0, .024), (0, .485, 0, .024), (.05, .483, 0, .024), (.10, .472, 0, .022)], BK),
            rod("ferrule", (.096, .473, 0), (.116, .465, 0), .024, "#444444", mirror="x")]
    return spec("Brass kettle: squat turned belly, hollowed, a curved spout, flat loose lid with a black knob, a tall swing bail riveted to two ears with a black wrapped grip.",
                "kettle", ["brass kettle", "teakettle", "water pot"], "surface",
                [L("Metal", body, .3, 1), L("Metal_lid", lid, .3, 1), L("Wood_lid", knob, .35), L("Metal_handle", handle, .3, 1), L("Wood_handle", grip, .4)],
                {"Metal": {"material": "brass"}, "Metal_lid": {"material": "brass"}, "Wood_lid": {"material": "lumber", "finish": ["lacquered"]}, "Metal_handle": {"material": "brass"}, "Wood_handle": {"material": "lumber", "finish": ["lacquered"]}},
                scale=2, sockets={"spout": {"for": "water", "at": [-.31, .265, 0], "dir": R([-.6, .8, 0]), "size": .026}},
                parts={"lid": {"layers": ["Metal_lid", "Wood_lid"], "joint": "loose"}, "handle": {"layers": ["Metal_handle", "Wood_handle"], "joint": "hinge", "pivot": [0, .245, 0], "axis": [1, 0, 0]}})


# ---------------------------------------------------------------- brush pot
def brush_pot():
    W, WD, H1, H2, BA, BK, BO = "#7a3f24", "#54281a", "#5a3b2a", "#d8cbb0", "#9a6a3c", "#2b2b2b", "#e2d6b8"
    pot = [cyl("drum", [0, .098, 0], .074, .196, W, round=.06), ring("foot", 0, .016, .078, .06, WD, round=.2), ring("lip", .184, .2, .077, .06, WD, round=.3),
           cyl("bore", [0, .13, 0], .061, .2, WD, mode="sub")]
    brushes, hair = [], []
    for i, (bx, bz, tx, tz, top, col) in enumerate(((-.02, .01, -.108, .012, .30, BK), (.005, -.025, -.032, -.022, .325, BA), (.012, .02, .048, .018, .31, W), (.025, -.005, .112, -.008, .278, BK))):
        a = (bx, .03, bz); b = (tx, top, tz); p = lambda t: [a[j]+(b[j]-a[j])*t for j in range(3)]
        d = [b[j]-a[j] for j in range(3)]; ln = math.sqrt(sum(v*v for v in d)); u = [v/ln for v in d]; q = lambda s: [b[j]+u[j]*s for j in range(3)]
        brushes += [rod(f"shaft{i}", a, b, .0085, col if col != BK else BA), rod(f"collar{i}", q(-.055), q(-.018), .0105, BK, round=.3), rod(f"ferrule{i}", q(-.02), q(.012), .0125, BO, round=.2)]
        hair += [ball(f"tuftbase{i}", q(.022), .03, H2), rod(f"tuft{i}", q(.022), q(.045), .0135, H1 if i != 3 else "#7a5a40", round=.8, blend=.01),
                 rod(f"tip{i}", q(.04), q(.068), .0085, H1, round=.6, blend=.012), rod(f"point{i}", q(.062), q(.082), .0045, H1, blend=.008)]
    pot += [grp("grain", [box("g", [0, .1, .0745], [.004, .15, .004], WD, mode="add", repeat=None)], at=[0, 0, 0])] if False else []
    return spec("Brush pot: a turned hardwood drum with a foot and lip ring, bored hollow; four brushes leaning apart, each a shaft, dark collar, bone ferrule and pointed hair tuft.",
                "brush_pot", ["brushes", "calligraphy brushes", "brush holder", "pilstong"], "surface",
                [L("Wood", pot, .35), L("Bamboo_brushes", brushes, .45), L("Fur_brushes", hair, .7)],
                {"Wood": {"material": "lumber", "finish": ["lacquered"]}, "Bamboo_brushes": {"material": "bamboo"}, "Fur_brushes": {"material": "horsehair"}},
                parts={"brushes": {"layers": ["Bamboo_brushes", "Fur_brushes"], "joint": "loose"}})


# ---------------------------------------------------------------- round wicker basket
W1, W2, WB = "#c29a5c", "#ab8046", "#80592e"
def basket_round_wicker():
    prof = cr([(.115, .008), (.158, .03), (.183, .075), (.195, .125), (.2, .185)], 18); f = interp(prof)
    body = [lathe("shell", [0, 0, 0], prof, WB), lathe("cavity", [0, 0, 0], cr([(0, .024), (.105, .028), (.162, .065), (.182, .13), (.185, .2)], 14), WB, mode="sub"),
            weave("outer", lambda y: f(y)+.001, .014, .17, 8, 36, W1, W2),
            weave("inner", lambda y: f(y)-.016, .06, .17, 5, 32, W1, W2, .01),
            ring("foot", 0, .022, .128, .09, W2, round=.5),
            twist("rim", .186, .197, .019, W1), ring("rim_core", .172, .2, .206, .183, W2, round=.8),
            grp("floor", [ring("f1", .02, .03, .1, .082, W1, round=.5), ring("f2", .02, .03, .065, .047, W2, round=.5), ring("f3", .02, .031, .03, .012, W1, round=.5)])]
    return spec("Round wicker basket: hollow turned shell, woven rows of bulging weft stitches offset row by row, a twisted rope rim, foot ring and concentric floor coils.",
                "basket", ["wicker basket", "round basket", "bamboo basket", "bowl basket"], "surface",
                [L("Wicker", body, .8)], mat(Wicker="wicker"))


def basket_tall_wicker():
    prof = [[.138, .006], [.146, .05], [.182, .33], [.19, .36]]; f = interp(prof)
    body = [lathe("shell", [0, 0, 0], prof, WB), lathe("cavity", [0, 0, 0], [[0, .028], [.127, .032], [.172, .34], [.175, .4]], WB, mode="sub"),
            weave("outer", f, .022, .345, 12, 30, W1, W2),
            grp("staves", [box("stave", [0, 0, 0], [.013, .34, .014], W2, rotate=[6.3, 0, 0])], at=[0, .177, 0], repeat=rad(15, .167)),
            twist("foot", .018, .143, .016, W2), twist("rim", .362, .188, .02, W1), ring("rim_core", .345, .375, .197, .172, W2, round=.8),
            grp("handles", [spl("loop", [(.188, .33, -.065, .016), (.202, .385, -.052, .016), (.212, .43, -.02, .016), (.212, .43, .02, .016), (.202, .385, .052, .016), (.188, .33, .065, .016)], W1),
                            ball("bind", [.19, .358, .062], [.045, .06, .032], W2), ball("bind2", [.19, .358, -.062], [.045, .06, .032], W2)], mirror="x")]
    return spec("Tall basket: flaring hollow shell with upright staves and offset weft rows, twisted foot and rim, two cord loop handles bound at the rim (mirrored).",
                "basket", ["tall basket", "wicker basket", "laundry basket", "two handled basket"], "surface",
                [L("Wicker", body, .8)], mat(Wicker="wicker"))


def basket_straw_handled():
    C1, C2, CD = "#cdb06a", "#bd9c58", "#94773e"
    a, b, h = .215, .125, .025
    rows = []
    for i in range(9):
        t = i/8; k = .80+.20*math.sin(t*math.pi/2); y = .014+i*.0225
        rows.append(grp(f"coil{i}", [S("cylinder", "o", [0, 0, 0], [2*(a*k+.03), .029, 2*(b*k+.012)], C1 if i % 2 else C2, round=.75),
                                     S("cylinder", "i", [0, 0, 0], [2*(a*k+.004), .08, 2*(b*k-.014)], CD, mode="sub")], at=[0, y, 0]))
    body = [S("cylinder", "floor", [0, .012, 0], [.40, .022, .21], CD, round=.3), *rows,
            grp("stitches", [box("s", [0, .115, 0], [.0055, .26, .5], CD, mode="sub")], repeat=lin(17, 1, 1, .029, 0, 0), mode="sub")]
    body = [grp("coils", body), grp("rim", [S("cylinder", "o", [0, 0, 0], [2*a+.074, .034, 2*b+.04], C1, round=.8), S("cylinder", "i", [0, 0, 0], [2*a+.006, .08, 2*b-.028], CD, mode="sub")], at=[0, .211, 0])]
    z = b+.014
    handle = [spl("arch", [(-.085, .20, z, .017), (-.075, .28, z*.82, .017), (-.038, .335, z*.62, .017), (0, .35, z*.56, .017), (.038, .335, z*.62, .017), (.075, .28, z*.82, .017), (.085, .20, z, .017)], C1),
              spl("strap", [(.085, .215, z, .016), (.088, .13, z-.001, .013), (.078, .03, b*.86, .012)], C2, mirror="x"),
              grp("turns", [ball("lobe", [0, 0, 0], [.028, .043, .041], C2, rotate=[0, 0, 40])], at=[0, .347, z*.56])]
    for i, (x, y, k) in enumerate(((-.066, .3, .73), (-.036, .336, .62), (.036, .336, .62), (.066, .3, .73))):
        handle.append(ball(f"turn{i}", [x, y, z*k], [.028, .042, .04], C2, rotate=[0, 0, 40-x*600]))
    body += [grp("handles", [grp("one", handle)]), grp("back", [grp("one_b", handle)], rotate=[0, 180, 0])]
    return spec("Straw carrying basket: oval coiled rows flaring upward with stitch grooves and a thick rim; two twisted arch handles, one per long side, with straps running down the walls.",
                "basket", ["straw basket", "carrying basket", "shopping basket", "market basket"], "surface",
                [L("Straw", body, .9)], mat(Straw="straw"))


# ---------------------------------------------------------------- octagonal mother of pearl box
def octa(n, y0, y1, ap, c, **k):
    r = ap/cos(22.5)
    return S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=8, rotate=[0, 22.5, 0], **k)
def box_mother_pearl():
    W, WD, P, P2, P3 = "#4f231d", "#331612", "#e8e4d8", "#a8cfc4", "#e6c6cc"
    ap = .19
    body = [octa("body", 0, .128, ap, W), octa("base_band", .024, .036, ap+.006, WD),
            grp("cuts", [box("under", [0, 0, ap], [.085, .044, .1], WD, round=.3)], mode="sub", repeat=rad(8, 0)),
            octa("cavity", .04, .2, ap-.02, WD, mode="sub")]
    lid = [octa("lid", .133, .205, ap, W), octa("lid_band", .133, .146, ap+.005, WD), octa("under", .1, .185, ap-.02, WD, mode="sub"),
           grp("top_groove", [octa("o", .2, .22, ap-.018, WD), octa("i", .1, .3, ap-.026, WD, mode="sub")], mode="sub")]
    def flower(n, s, col, col2):
        return [grp(n+"_petals", [ball("p", [0, 0, 0], [s*.62, s*.95, .009], col)], at=[0, 0, 0], repeat=rad(5, s*.66, "z")),
                ball(n+"_eye", [0, 0, .001], [s*.6, s*.6, .011], col2)]
    def sprig(n):
        return [grp(n+"_f", flower(n, .019, P, P3), at=[0, .006, 0]),
                grp(n+"_leaves", [ball("l", [.036, .02, 0], [.028, .012, .008], P2, rotate=[0, 0, 30]), ball("l2", [.034, -.022, 0], [.028, .012, .008], P2, rotate=[0, 0, -35])], mirror="x"),
                ball(n+"_bud", [0, -.033, 0], [.016, .016, .008], P3)]
    side = [grp(f"side{k}", [grp("s", sprig("s"), at=[0, .082, ap-.0005])], rotate=[0, 45*k, 0]) for k in (0, 1, 2, 4, 6, 7)]
    side[0] = grp("side0", [grp("front", [grp("leaf", [ball("l", [.05, .082, ap], [.03, .013, .008], P2, rotate=[0, 0, 28]), ball("l2", [.05, .056, ap], [.03, .013, .008], P2, rotate=[0, 0, -28]), ball("bud", [.064, .07, ap], [.014, .014, .008], P)], mirror="x")])])
    top = grp("top", [grp("rose", flower("r", .03, P, P2)), grp("outer", [ball("o", [0, 0, 0], [.022, .032, .008], P2)], repeat=rad(10, .074, "z")),
                      grp("sprays", [ball("a", [0, .012, 0], [.014, .03, .008], P), ball("b", [-.017, -.002, 0], [.012, .024, .008], P3, rotate=[0, 0, 45]), ball("c", [.017, -.002, 0], [.012, .024, .008], P3, rotate=[0, 0, -45])], repeat=rad(8, .124, "z"))],
              at=[0, .2055, 0], rotate=[-90, 0, 0])
    border = grp("border", [box("tick", [0, .2045, ap-.009], [.026, .006, .009], P2, repeat=None)], repeat=None) if False else \
             grp("border", [grp("b", [box("tick", [0, .2048, ap-.011], [.028, .006, .008], P2)], repeat=lin(3, 1, 1, .042, 0, 0))], repeat=rad(8, 0))
    fz = ap+.004
    plate = [cyl("plate", [0, .106, fz], .033, .012, BR, axis="z", round=.2), cyl("rim", [0, .106, fz+.006], .024, .006, BRD, axis="z"), cyl("boss", [0, .106, fz+.008], .018, .008, BRL, axis="z", round=.3),
             ball("pin", [0, .09, fz+.012], .014, BRD)]
    hasp = [box("tongue", [0, .144, fz+.006], [.022, .05, .009], BRL, round=.3), ball("stud", [0, .158, fz+.009], .014, BR),
            box("hinge", [.085, .134, -ap-.003], [.04, .03, .012], BR, round=.2, mirror="x")]
    return spec("Octagonal lacquer box: an eight-sided body on cut feet with a base band, hollow; a hinged lid with a groove round the top. Mother-of-pearl inlay as raised blossom sprigs on the faces, a rosette ring and border on the lid. Round brass lock plate with a hasp.",
                "box", ["lacquer box", "jewellery box", "mother of pearl box", "najeon box", "casket"], "surface",
                [L("Wood", body, .25), L("Wood_lid", lid, .25), L("Shell", side, .25), L("Shell_lid", [top, border], .25), L("Metal", plate, .35, 1), L("Metal_lid", hasp, .35, 1)],
                {"Wood": {"material": "lumber", "finish": ["lacquered"]}, "Wood_lid": {"material": "lumber", "finish": ["lacquered"]}, "Shell": {"material": "shell"}, "Shell_lid": {"material": "shell"}, "Metal": {"material": "brass"}, "Metal_lid": {"material": "brass"}},
                parts={"lid": {"layers": ["Wood_lid", "Shell_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, .133, -ap], "axis": [1, 0, 0]}})


# ---------------------------------------------------------------- gujeolpan
def tray_gujeolpan():
    W, WD, WL = "#7a281e", "#541b15", "#933427"
    ap = .19
    body = [octa("body", .016, .092, ap, W), grp("feet", [box("f", [.052, .012, ap-.02], [.034, .028, .03], WD, round=.2, mirror="x")], repeat=rad(4, 0)),
            octa("band", .048, .056, ap+.005, WD), octa("lip", .084, .094, ap+.004, WL),
            octa("cavity", .046, .2, ap-.017, WD, mode="sub"),
            grp("dividers", [box("wall", [0, .068, .121], [.012, .048, .106], W)], rotate=[0, 22.5, 0], repeat=None),
            ]
    body[-1] = grp("dividers", [grp("d", [box("wall", [0, .068, .121], [.012, .048, .106], WL)], repeat=rad(8, 0))], rotate=[0, 22.5, 0])
    body += [grp("cup", [octa("o", .045, .094, .072, WL), octa("i", .058, .2, .061, WD, mode="sub")])]
    food = [cyl(f"crepe{i}", [.001*(i % 3-1), .061+i*.0065, 0], .054-.001*(i % 2), .007, "#ecdcae" if i % 2 else "#dcc890", round=.4) for i in range(5)]
    cols = ["#d9c49a", "#7f9c3a", "#e07a2e", "#b09060", "#e6dcc4", "#e2b32e", "#c5532c", "#5a4632"]
    for k, c in enumerate(cols):
        kids = [ball("mound", [0, .046, .126], [.082, .036, .052], c)]
        for j, (x, y, z) in enumerate(((-.022, .066, .118), (.002, .07, .122), (.024, .065, .116), (-.031, .061, .142), (-.008, .066, .144), (.017, .064, .141), (.034, .06, .138), (-.012, .063, .102), (.012, .062, .101))):
            kids.append(ball(f"bit{j}", [x, y, z], .025, c))
        food.append(grp(f"heap{k}", kids, rotate=[0, 45*k, 0]))
    return spec("Gujeolpan: an eight-sided lacquer tray on little feet, hollowed, eight radial dividers round an octagonal centre cup; a stack of thin pancakes in the middle and eight heaps of fillings.",
                "tray", ["gujeolpan", "platter", "nine section dish", "food tray"], "surface",
                [L("Wood", body, .3), L("Vegetable", food, .7)],
                {"Wood": {"material": "lumber", "finish": ["lacquered"]}, "Vegetable": {"material": "vegetable"}})


# ---------------------------------------------------------------- brazier
def brazier_brass():
    body = [lathe("foot", [0, 0, 0], cr([(.158, 0), (.15, .025), (.11, .05), (.094, .09), (.098, .125), (.108, .14)], 18), BR),
            ring("foot_rim", 0, .02, .168, .12, BRL, round=.3), ring("waist", .122, .138, .112, .06, BRD, round=.2),
            lathe("foot_hollow", [0, 0, 0], [[.14, -.02], [.125, .02], [.078, .07], [.075, .105], [0, .118]], BRD, mode="sub"),
            box("vent", [0, .062, .12], [.085, .044, .12], "#201c16", round=.7, mode="sub")]
    bowl = [lathe("bowl", [0, 0, 0], cr([(.09, .132), (.155, .155), (.188, .195), (.195, .24), (.196, .275)], 16), BR),
            ring("rim", .268, .29, .232, .17, BRL, round=.25), ring("rim_step", .258, .27, .208, .19, BRD),
            lathe("cavity", [0, 0, 0], [[0, .232], [.16, .2325], [.176, .26], [.178, .31]], BRD, mode="sub")]
    grate = grp("grate", [cyl("plate", [0, .232, 0], .165, .016, "#5d5138"),
                          cyl("h1", [0, .232, 0], .013, .1, "#141210", mode="sub", repeat=rad(8, .085)),
                          cyl("h2", [0, .232, 0], .013, .1, "#141210", mode="sub", repeat=rad(14, .135))])
    hand = grp("handles", [box("lug", [.202, .23, 0], [.038, .034, .038], BRD, round=.3), ball("boss", [.213, .23, 0], [.03, .044, .044], BRL),
                           grp("ring", [ring("r", -.007, .007, .043, .031, BR, round=.4)], at=[.224, .192, 0], rotate=[0, 0, 90])], mirror="x")
    emb = [ball(f"coal{i}", [x, y, z], [s, s*.65, s*.9], c, rotate=[0, a, 12]) for i, (x, y, z, s, a, c) in enumerate(
        ((0, .247, 0, .058, 0, "#c04a22"), (-.04, .244, .018, .045, 40, "#3a2a26"), (.042, .244, -.012, .048, 80, "#3a2a26"), (.012, .245, .042, .04, 20, "#8a2e1c"), (-.01, .244, -.042, .042, 110, "#8a2e1c")))]
    return spec("Brass brazier: flared hollow foot with a slot vent, a deep bowl with a broad flat rim, ring handles on bosses, a pierced grate with embers in the middle.",
                "brazier", ["brass brazier", "hwaro", "fire bowl", "heater"], "ground",
                [L("Metal", body+bowl+[hand], .35, 1), L("Metal_grate", [grate], .55, 1), L("Embers", emb, .9)],
                {"Metal": {"material": "brass"}, "Metal_grate": {"material": "iron"}, "Embers": {"material": "embers"}},
                sockets={"flame": {"for": "fire", "at": [0, .265, 0], "size": .1}})


# ---------------------------------------------------------------- well bucket
def bucket_well():
    W, WD, H, RP, RD = "#8a5c38", "#573620", "#62615e", "#c2a36a", "#97793f"
    rf = lambda y: .143+(.172-.143)*y/.34
    tilt = math.degrees(math.atan(.029/.34))
    body = [lathe("staves", [0, 0, 0], [[rf(0), 0], [rf(.34), .34]], W),
            grp("ears", [box("ear", [.158, .355, 0], [.03, .15, .082], W, round=.15), box("top", [.158, .43, 0], [.03, .022, .056], W, round=.3)], mirror="x"),
            lathe("cavity", [0, 0, 0], [[0, .036], [.123, .0365], [.151, .36], [.151, .5]], WD, mode="sub"),
            grp("joints", [grp("j", [box("j", [0, 0, 0], [.006, .36, .012], WD, rotate=[tilt, 0, 0])], at=[0, .17, 0], repeat=rad(16, .158))], mode="sub")]
    def hoop(n, y): return grp(n, [lathe("o", [0, 0, 0], [[rf(y-.016)+.007, y-.016], [rf(y+.016)+.007, y+.016]], H), cyl("i", [0, y, 0], rf(y)-.012, .1, H, mode="sub")])
    iron = [hoop("hoop_low", .055), hoop("hoop_high", .25), grp("rivets", [ball("r", [0, .25, rf(.25)+.007], .014, IRON_L)], repeat=rad(4, 0))]
    pts = [(.19, .385, .0), (.2, .34, .05), (.175, .25, .12), (.115, .165, .17), (0, .13, .192)]
    rope = [spl("sling", [(*p, .016) for p in pts] + [(-p[0], p[1], p[2], .016) for p in pts[-2::-1]], RP),
            rod("through", (-.2, .385, 0), (-.13, .385, 0), .014, RP), rod("through2", (.13, .385, 0), (.2, .385, 0), .014, RP),
            ball("knot", [.194, .385, 0], [.044, .05, .05], RD, mirror="x"), ball("inner_knot", [.134, .385, 0], [.034, .04, .04], RD, mirror="x")]
    rope = [grp("cord", rope + [grp("lay", [box("turn", [0, .25, .1], [.007, .42, .4], RD, rotate=[0, 0, 32])], mode="seam", blend=.006, repeat=lin(13, 1, 1, .034, 0, 0))])]
    return spec("Well bucket: tapered staves with joint grooves, two stave ears standing up, hollow; two iron hoops with rivets; a thick rope sling knotted through the ears and hanging in front.",
                "bucket", ["well bucket", "wooden bucket", "pail"], "surface",
                [L("Wood", body, .7), L("Metal", iron, .5, 1), L("Rope", rope, .9)],
                {"Wood": {"material": "lumber"}, "Metal": {"material": "iron", "hollow": True}, "Rope": {"material": "rope"}},
                sockets={"water": {"for": "water", "at": [0, .29, 0], "size": .28}})


DIRS = {"teapot_celadon": "tableware", "kettle_brass": "tableware", "brush_pot": "writing", "basket_round_wicker": "containers", "basket_tall_wicker": "containers",
        "basket_straw_handled": "containers", "box_mother_pearl": "containers", "tray_gujeolpan": "tableware", "brazier_brass": "lighting", "bucket_well": "containers"}

# ================================================================ part 2
def zdisc(n, r, t, c, **k): return cyl(n, [0, 0, 0], r, t, c, axis="z", **k)
def around(n, at, count, r, kids): return grp(n, kids, at=at, repeat=rad(count, r, "z"))

def abacus():
    W, WD, BD, BD2 = "#8a5230", "#5c3620", "#4a2a1e", "#5e3527"
    frame = [box("side", [.195, .11, 0], [.02, .22, .042], W, round=.12, mirror="x"),
             box("top", [0, .21, 0], [.39, .02, .04], W, round=.12), box("bottom", [0, .01, 0], [.39, .02, .04], W, round=.12),
             box("beam", [0, .146, 0], [.39, .016, .036], W, round=.12),
             box("corner", [.195, .012, .0215], [.012, .012, .004], "#c09a45", mirror="x"), box("corner2", [.195, .208, .0215], [.012, .012, .004], "#c09a45", mirror="x")]
    rods = [box("rod", [0, .11, 0], [.0085, .2, .0085], WD, round=.6, repeat=lin(10, 1, 1, .036, 0, 0))]
    def bead(n, y, c): return box(n, [0, y, 0], [.0315, .0176, .03], c, round=.85, repeat=lin(10, 1, 1, .036, 0, 0))
    beads = [bead(f"low{i}", .029+i*.0183, BD if i % 2 else BD2) for i in range(5)] + [bead("high0", .163, BD), bead("high1", .1815, BD2)]
    return spec("Abacus standing on its long edge: a dovetailed frame with a reckoning beam, ten rods, rounded beads (five below, two above) repeated along the rods, small brass corner plates.",
                "abacus", ["counting frame", "jupan", "calculator", "beads"], "surface",
                [L("Wood", frame+rods, .4), L("Wood_beads", beads, .3)], {"Wood": {"material": "lumber"}, "Wood_beads": {"material": "lumber", "finish": ["lacquered"]}},
                parts={"beads": {"layers": ["Wood_beads"], "joint": "slide", "pivot": [0, .11, 0], "axis": [0, 1, 0]}})


def sickle_homi():
    IR, ED, W, WD = "#66605e", "#a9adb0", "#8a5a36", "#5a3822"
    ctr, Rr, t0, t1, a0, a1 = (-.082, .315, 0), .128, .064, .004, 18, 180
    u = lambda a: (cos(a), sin(a)); d = [q-p for p, q in zip(u(a0), u(a1))]; m = (t0-t1)/(d[0]**2+d[1]**2); o = [m*x for x in d]
    ri = Rr-(t0+o[0]*u(a0)[0]+o[1]*u(a0)[1])
    blade = [horn("blade", list(ctr), Rr, t0, t1, a0, a1, .014, IR),
             grp("edge", [horn("e", [0, 0, 0], Rr, t0, t1, a0, a1, .017, ED), cyl("back", [o[0], o[1], 0], ri+.013, .1, ED, axis="z", mode="sub")], at=list(ctr)),
             spl("tang", [(.022, .35, 0, .015), (.046, .31, 0, .014), (.035, .265, 0, .012), (.008, .225, 0, .012), (0, .19, 0, .012)], IR),
             box("heel", [.036, .337, 0], [.035, .032, .014], IR, rotate=[0, 0, -40], round=.2)]
    handle = [lathe("grip", [0, 0, 0], [[.02, 0], [.027, .006], [.027, .02], [.021, .045], [.019, .12], [.022, .18]], W), ring("butt_groove", .022, .028, .04, .0215, WD, mode="sub")]
    ferrule = [cyl("ferrule", [0, .187, 0], .0245, .028, "#4b4d50", round=.15), ring("bead", .196, .203, .027, .018, "#74777a", round=.4)]
    return spec("Farm sickle standing on its handle: a turned wooden grip, iron ferrule, a swan-necked tang and a broad crescent blade tapering to a down-turned point, ground bright along the inner edge.",
                "sickle", ["farm sickle", "nat", "scythe", "reaping hook"], "held",
                [L("Iron", blade+ferrule, .5, 1), L("Wood", handle, .55)], {"Iron": {"material": "iron"}, "Wood": {"material": "lumber"}})


def fan_folding():
    P1, P2, W, WD, RD = "#efe6cf", "#d9ccae", "#a8703f", "#7a4a2a", "#b0432f"
    py, Ro, Ri, n, span = .125, .225, .1, 20, 152
    step = span/n; h = step/2+.25
    paper = []
    for i in range(n):
        a = -span/2+step*(i+.5)
        sheet = grp("sheet", [box("s", [0, .16, 0], [.05, .16, .005], P1 if i % 2 else P2, rotate=[0, 22 if i % 2 else -22, 0])])
        clips = [box("cr", [-.5*cos(h), .5*sin(h), 0], [1, 1, .3], P1 if i % 2 else P2, rotate=[0, 0, -h], mode="intersect"),
                 box("cl", [.5*cos(h), .5*sin(h), 0], [1, 1, .3], P1 if i % 2 else P2, rotate=[0, 0, h], mode="intersect")]
        paper.append(grp(f"pleat{i}", [sheet, *clips], rotate=[0, 0, -a]))
    paper = grp("leaf", [grp("pleats", paper), cyl("outer", [0, 0, 0], Ro, .2, P1, axis="z", mode="intersect"), cyl("inner", [0, 0, 0], Ri, .2, P2, axis="z", mode="sub")], at=[0, py, 0])
    def pt(r, a, z=.0075): return (r*sin(a), py+r*cos(a), z)
    tw = [(.14, 32), (.172, 18), (.183, 2), (.196, -10)]
    branch = [rod(f"twig{i}", pt(*tw[i]), pt(*tw[i+1]), .0028, "#7a5844") for i in range(3)] + [rod("twig_side", pt(.172, 18), pt(.2, 9), .0025, "#7a5844")]
    for i, (r, a) in enumerate(((.2, 9), (.19, -13), (.172, -2), (.163, 24), (.196, 25), (.2, -2), (.15, 38))):
        branch.append(ball(f"blossom{i}", list(pt(r, a, .006)), [.017, .017, .009], RD if i % 3 else "#d8887a"))
    ribs = []
    for i in range(13):
        a = -span/2+5+(span-10)*i/12
        ribs.append(grp(f"rib{i}", [box("r", [0, .057, 0], [.0085, .135, .005], W if i % 2 else WD)], at=[0, py, -.003 if i % 2 else .003], rotate=[0, 0, -a]))
    for sgn, nm in ((-1, "guard_l"), (1, "guard_r")):
        ribs.append(grp(nm, [box("g", [0, .098, 0], [.016, .26, .016], W, round=.25)], at=[0, py, 0], rotate=[0, 0, -sgn*(span/2)]))
    pin = [cyl("pin", [0, py, 0], .011, .03, "#c09a45", axis="z", round=.3)]
    cord = [rod("cord", (0, py, .012), (.008, .066, .012), .0052, RD),
            ball("knot", [.008, .068, .012], .026, "#8e3022"), lathe("tassel", [.011, .033, .012], [[.021, -.033], [.017, -.01], [.01, .02], [.007, .032]], RD),
            grp("strands", [box("cut", [0, 0, 0], [.004, .05, .004], "#8e3022")], at=[.011, .015, .012], mode="sub", repeat=rad(9, .019))]
    return spec("Folding fan held open: twenty pleats of paper folded to and fro and clipped to an arc band, a painted blossom branch, thin ribs between two heavier guard sticks, a brass rivet and a red tassel.",
                "fan", ["folding fan", "paper fan", "hand fan", "buchae"], "held",
                [L("Paper", [paper]+branch, .8), L("Bamboo", ribs, .5), L("Metal", pin, .35, 1), L("Rope", cord, .8)],
                {"Paper": {"material": "paper"}, "Bamboo": {"material": "bamboo"}, "Metal": {"material": "brass"}, "Rope": {"material": "silk"}})


def cushion_silk():
    S1, S2, CR, RD, GR, G = "#e3c09a", "#c99c74", "#eee2c6", "#b0453a", "#6f8f58", "#c39a3c"
    a, cy = .285, .082
    puff = lambda n, c, grow=0, **k: ball(n, [0, cy, 0], [.84+grow, .168+grow, .84+grow], c, **k)
    body = [grp("pad", [puff("puff", S1), box("square", [0, cy, 0], [2*a, .3, 2*a], S1, round=.06, mode="intersect")]),
            ball("belly", [0, cy, 0], [.5, .17, .5], S1, blend=.04)]
    corner = lambda s, e: (s*a*.985, cy, e*a*.985)
    pipe = []
    for i, (p, q) in enumerate(((( 1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1)))):
        A, B = corner(*p), corner(*q); M = [(x+y)/2 for x, y in zip(A, B)]
        M = [M[0]*.97, M[1], M[2]*.97]
        pipe.append(spl(f"pipe{i}", [(*A, .013), (*[(x+y)/2 for x, y in zip(A, M)], .013), (*M, .013), (*[(x+y)/2 for x, y in zip(B, M)], .013), (*B, .013)], S2))
    seams = [grp(f"diag{i}", [box("d", [0, .15, .31], [.008, .14, .2], S2, mode="seam", blend=.008)], rotate=[0, t, 0], mode="seam", blend=.008) for i, t in enumerate((45, 135, 225, 315))]
    seams = [box(f"diag{i}", [.215*sin(t), .15, .215*cos(t)], [.008, .14, .2], S2, rotate=[0, t, 0], mode="seam", blend=.008) for i, t in enumerate((45, 135, 225, 315))]
    body = [grp("cover", body+seams)]
    def patch(n, col, kids, grow): return grp(n, [*kids, puff("clip", col, grow, mode="intersect")])
    panel = patch("panel", CR, [box("p", [0, .2, 0], [.3, .2, .3], CR, round=.03)], .024)
    frame = patch("panel_edge", S2, [box("p", [0, .2, 0], [.33, .2, .33], S2, round=.03), box("h", [0, .2, 0], [.3, .4, .3], S2, mode="sub")], .028)
    def spot(n, x, z, r, col): return cyl(n, [x, .2, z], r, .2, col)
    reds = patch("red", RD, [spot("c", 0, 0, .026, RD)]+[spot(f"r{i}", .085*cos(t), .085*sin(t), .018, RD) for i, t in enumerate((30, 150, 270))], .032)
    pinks = patch("pink", "#d98a7c", [spot(f"p{i}", .085*cos(t), .085*sin(t), .015, "#d98a7c") for i, t in enumerate((90, 210, 330))], .032)
    greens = patch("green", GR, [grp("l", [S("sphere", "leaf", [.052, .2, 0], [.04, .3, .02], GR)], rotate=[0, t, 0]) for t in (0, 60, 120, 180, 240, 300)], .032)
    heart = patch("heart", G, [spot("h", 0, 0, .012, G)], .038)
    def tassel(n, sx, sz):
        x, z = sx*a*1.0, sz*a*1.0
        return grp(n, [ball("knot", [x, cy-.006, z], .036, S2), lathe("brush", [x+sx*.012, .034, z+sz*.012], [[.028, -.034], [.022, -.01], [.012, .022], [.009, .04]], S1)])
    tas = [tassel(f"t{i}", x, z) for i, (x, z) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    return spec("Silk floor cushion: a puffed pad pinched at a piped edge, seams running to the corners, a framed cream centre panel with an embroidered flower ring, a tassel at each corner.",
                "cushion", ["floor cushion", "pillow", "bangseok", "seat cushion"], "ground",
                [L("Silk", body+pipe+[panel, frame, reds, pinks, greens, heart]+tas, .6)], {"Silk": {"material": "silk"}})


def pipe_gombangdae():
    W, WD, B, BD = "#7a3524", "#4f2016", "#c09a45", "#8a6c2e"
    stem = [cyl("stem", [0, .34, 0], .0158, .52, W), ring("node", .235, .25, .019, .006, WD, round=.4), ring("node2", .40, .415, .019, .006, WD, round=.4)]
    mouth = [lathe("mouth", [0, 0, 0], [[.011, 0], [.015, .006], [.015, .018], [.008, .032], [.011, .07], [.016, .078], [.016, .1]], B),
             ring("mouth_band", .086, .092, .0185, .008, BD, round=.3)]
    head = [cyl("socket", [0, .605, 0], .0175, .055, B, round=.12), ring("band", .575, .59, .021, .01, BD, round=.3), ring("band2", .625, .636, .02, .01, BD, round=.3),
            spl("neck", [(0, .62, 0, .0145), (-.002, .66, 0, .0145), (-.022, .69, 0, .016), (-.052, .70, 0, .02)], B, blend=.008),
            grp("bowl", [lathe("cup", [0, 0, 0], [[.014, -.036], [.03, -.028], [.04, -.012], [.041, .01], [.037, .028], [.042, .04], [.043, .05]], B),
                         lathe("hole", [0, 0, 0], [[0, -.012], [.024, -.006], [.029, .02], [.033, .06]], "#3a2c18", mode="sub"),
                         ring("groove", .022, .027, .06, .0372, BD, mode="sub")], at=[-.066, .722, 0])]
    return spec("Long tobacco pipe standing on its mouthpiece: a turned brass mouthpiece, a long bamboo stem with nodes, a brass socket with bands, an elbow neck and a small hollow bowl.",
                "pipe", ["tobacco pipe", "long pipe", "smoking pipe", "gombangdae"], "held",
                [L("Bamboo", stem, .35), L("Metal", mouth+head, .3, 1)], {"Bamboo": {"material": "bamboo", "finish": ["lacquered"]}, "Metal": {"material": "brass"}},
                sockets={"smoke": {"for": "smoke", "at": [-.066, .772, 0], "size": .05}})


def door_ring():
    B, BL, BD, I, IL = "#a8863f", "#c9a755", "#7c6230", "#54504e", "#6c6663"
    cy = .30
    plate = [grp("disc", [zdisc("d", .137, .022, B)], at=[0, cy, 0]),
             around("scallops", [0, cy, 0], 12, .13, [zdisc("s", .038, .022, B)]),
             around("notch_dots", [0, cy, .011], 12, .108, [ball("d", [0, 0, 0], [.012, .012, .008], BD)]),
             grp("field", [zdisc("o", .09, .012, BD), zdisc("i", .081, .1, BD, mode="sub")], at=[0, cy, .012], mode="sub"),
             around("studs", [0, cy, .012], 8, .126, [ball("n", [0, 0, 0], [.028, .028, .022], BL)]),
             grp("boss", [zdisc("b", .05, .016, BL, round=.3)], at=[0, cy-.01, .014])]
    staple = [box("leg", [0, .278, .038], [.04, .082, .056], I, round=.35), box("cap", [0, .278, .068], [.048, .06, .018], IL, round=.4)]
    hoop = [grp("ring", [zdisc("o", .14, .032, I, round=.45), zdisc("i", .108, .2, I, mode="sub")], at=[0, .14, .046])]
    return spec("Door pull: a brass scalloped round plate with a turned groove, eight domed nails and a centre boss, an iron staple holding a heavy iron ring that hangs below.",
                "door_ring", ["door knocker", "door pull", "ring handle", "munkori"], "wall",
                [L("Metal", plate, .4, 1), L("Iron", staple, .55, 1), L("Iron_ring", hoop, .5, 1)],
                {"Metal": {"material": "brass"}, "Iron": {"material": "iron"}, "Iron_ring": {"material": "iron"}}, scale=2,
                parts={"ring": {"layers": ["Iron_ring"], "joint": "hinge", "pivot": [0, .278, .046], "axis": [1, 0, 0]}})


def hinge_scalloped():
    B, BL, BD = "#a8863f", "#c9a755", "#7c6230"
    H = .44
    def leaf(side):
        x = lambda v: side*v
        kids = [box("sheet", [x(.082), .22, 0], [.145, .40, .018], B)]
        kids += [zd for zd in (grp("corner_top", [zdisc("c", .033, .018, B)], at=[x(.14), .407, 0]), grp("corner_low", [zdisc("c", .033, .018, B)], at=[x(.14), .033, 0]),
                               grp("mid_point", [zdisc("c", .045, .018, B)], at=[x(.14), .22, 0]))]
        kids += [grp(f"bite{i}", [zdisc("c", .036, .1, BD, mode="sub")], at=[x(.174), y, 0], mode="sub") for i, y in enumerate((.13, .31))]
        kids += [grp("top_bite", [zdisc("c", .022, .1, BD)], at=[x(.085), .428, 0], mode="sub"), grp("low_bite", [zdisc("c", .022, .1, BD)], at=[x(.085), .012, 0], mode="sub")]
        kids += [ball(f"nail{i}", [x(px), py, .009], [.03, .03, .022], BL) for i, (px, py) in enumerate(((.05, .39), (.133, .397), (.147, .22), (.05, .05), (.133, .043)))]
        kids += [box("fold", [x(.031), .22, .011], [.006, .38, .006], BD)]
        return kids
    knuck = lambda i: [cyl(f"knuckle{i}", [0, .0440+i*.088, .006], .026, .084, BL if i % 2 else B, round=.08)]
    left = leaf(-1)+knuck(0)+knuck(2)+knuck(4)+[cyl("pin", [0, .22, .006], .012, .432, BD), ball("finial", [0, .444, .006], [.036, .026, .036], BL)]
    right = leaf(1)+knuck(1)+knuck(3)
    return spec("Brass butt hinge, open flat: two leaves with scalloped outer edges and domed nails, five knuckles round a pin alternating between the leaves.",
                "hinge", ["brass hinge", "cabinet hinge", "furniture fitting", "scalloped hinge"], "wall",
                [L("Metal", left, .4, 1), L("Metal_leaf", right, .4, 1)], {"Metal": {"material": "brass"}, "Metal_leaf": {"material": "brass"}}, scale=2,
                parts={"leaf": {"layers": ["Metal_leaf"], "joint": "hinge", "pivot": [0, .22, .006], "axis": [0, 1, 0]}})


def padlock_bar():
    I, IL, ID, IH = "#57504c", "#7a706a", "#332e2c", "#8d8580"
    body = [box("case", [0, .08, 0], [.40, .16, .09], I, round=.22),
            box("post", [.16, .19, 0], [.085, .20, .09], I, round=.3, mirror="x"),
            grp("lines", [box("l", [0, .018, .045], [.37, .006, .01], ID, mirror="z"), box("l2", [0, .142, .045], [.23, .006, .01], ID, mirror="z")], mode="sub"),
            box("post_band", [.16, .262, 0], [.092, .012, .096], IL, mirror="x"),
            box("keyway", [.2, .09, 0], [.05, .09, .016], "#141210", mode="sub"), cyl("keyhole", [.2, .09, 0], .018, .05, "#141210", axis="x", mode="sub")]
    strap = [box("strap", [0, .082, .046], [.042, .165, .014], IL, round=.15), box("cross", [0, .156, .048], [.082, .022, .018], IL, round=.3),
             *[ball(f"rivet{i}", [0, y, .054], [.022, .022, .014], IH) for i, y in enumerate((.035, .085, .128))]]
    bar = [cyl("bar", [0, .245, 0], .022, .29, IL, axis="x"), cyl("collar", [.108, .245, 0], .028, .016, IH, axis="x", round=.2, mirror="x")]
    return spec("Korean bar lock: a heavy iron case rising into two posts, a sliding bar between their heads, a riveted hasp strap down the front and a key slot in the end.",
                "padlock", ["bar lock", "iron lock", "chest lock", "lock"], "surface",
                [L("Iron", body+strap, .55, 1), L("Iron_bar", bar, .45, 1)], {"Iron": {"material": "iron", "hollow": True}, "Iron_bar": {"material": "iron"}}, scale=2,
                parts={"bar": {"layers": ["Iron_bar"], "joint": "slide", "pivot": [0, .245, 0], "axis": [1, 0, 0]}})


def handbell_brass():
    B, BL, BD = "#b08d3f", "#cbab5c", "#7c6230"
    prof = cr([(.118, .006), (.108, .025), (.092, .05), (.082, .09), (.076, .13), (.06, .158), (.03, .172), (.012, .176)], 22)
    bell = [lathe("body", [0, 0, 0], prof, B),
            ring("lip", 0, .016, .124, .08, BL, round=.4), ring("band", .036, .044, .103, .07, BL, round=.3), ring("band2", .122, .129, .081, .05, BL, round=.3),
            lathe("cavity", [0, 0, 0], cr([(.108, -.02), (.094, .025), (.074, .06), (.066, .12), (.042, .148), (0, .158)], 18), BD, mode="sub"),
            cyl("collar", [0, .182, 0], .03, .016, BL, round=.3),
            lathe("handle", [0, 0, 0], cr([(.022, .186), (.014, .205), (.017, .235), (.027, .29), (.026, .32), (.015, .35), (.02, .372)], 22), B),
            ring("h_band", .205, .216, .022, .006, BL, round=.4), cyl("cap", [0, .376, 0], .022, .012, BL, round=.3),
            grp("eye", [zdisc("o", .036, .016, BL, round=.4), zdisc("i", .02, .1, BL, mode="sub")], at=[0, .41, 0])]
    clap = [cyl("rod", [0, .09, 0], .008, .15, BD), ball("ball", [0, .022, 0], .042, "#565a5f")]
    return spec("Brass handbell: a flaring turned bell, hollow, with a rolled lip and raised bands, a baluster handle ending in a ring, an iron-ball clapper hanging inside.",
                "bell", ["handbell", "hand bell", "temple bell", "ritual bell"], "held",
                [L("Metal", bell, .3, 1), L("Metal_clapper", clap, .5, 1)], {"Metal": {"material": "brass"}, "Metal_clapper": {"material": "brass"}}, scale=2,
                parts={"clapper": {"layers": ["Metal_clapper"], "joint": "loose"}})


def mat_rolled():
    S1, S2, SD, RP, RD = "#cdb06a", "#bb9a55", "#8a6e38", "#e0cfa0", "#b0905c"
    R0, ln, cy = .152, .68, .154
    pts = []
    for j in range(22):
        t = j/21; a = 360*2.6*t-90; r = .134-.118*t
        pts.append((0, cy+r*sin(a), r*cos(a), .0085))
    def groove(n, x): return spl(n, [(x, y, z, w) for _, y, z, w in pts], SD, mode="sub")
    roll = [cyl("roll", [0, cy, 0], R0, ln, S1, axis="x", round=.05),
            grp("flap", [box("f", [0, 0, 0], [ln, .028, .09], S2, round=.3)], at=[0, cy+.115, .087], rotate=[38, 0, 0]),
            grp("warp", [box("slat", [0, 0, 0], [ln+.1, .008, .008], SD)], at=[0, cy, 0], mode="sub", repeat=rad(34, R0, "x")),
            box("weft", [0, cy, 0], [.006, .5, .5], SD, mode="seam", blend=.006, repeat=lin(20, 1, 1, .034, 0, 0)),
            groove("spiral", .34), groove("spiral_back", -.34)]
    def tie(n, x):
        return grp(n, [grp("band", [cyl("o", [0, cy, 0], R0+.014, .022, RP, axis="x", round=.4), cyl("i", [0, cy, 0], R0-.012, .1, RP, axis="x", mode="sub")]),
                       ball("knot", [0, cy+R0*.82, R0*.63], [.05, .045, .045], RD),
                       spl("tail", [(0, cy+R0*.82, R0*.66, .01), (.028, cy+R0*.55, R0*.95, .01), (.045, cy+.02, R0+.012, .01)], RP),
                       spl("tail2", [(0, cy+R0*.82, R0*.66, .01), (-.03, cy+R0*.95, R0*.45, .01), (-.062, cy+R0*.97, R0*.3, .01)], RP)], at=[x, 0, 0])
    return spec("Rolled straw mat lying down: a thick roll with the spiral of its layers cut into both ends, warp grooves and weft stitch lines, the loose edge lapping over, two cord ties knotted on top.",
                "mat", ["rolled mat", "straw mat", "bedroll", "dotjari", "rug"], "ground",
                [L("Straw", roll, .9), L("Rope", [tie("tie_l", -.17), tie("tie_r", .17)], .9)], {"Straw": {"material": "straw"}, "Rope": {"material": "rope"}})


DIRS2 = {"abacus": "writing", "sickle_homi": "tools", "fan_folding": "clothing", "cushion_silk": "furniture", "pipe_gombangdae": "household", "door_ring": "hardware",
         "hinge_scalloped": "hardware", "padlock_bar": "hardware", "handbell_brass": "religious", "mat_rolled": "furniture"}
DIRS.update(DIRS2)

def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, list): return [clean(v) for v in x]
    return x
def main():
    memo = ROOT / "_scratch/kr05/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or DIRS:
        d = ROOT / "korean/props" / DIRS[t] / t / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump(clean({"about": about, "tags": tags, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
    json.dump(nums, open(memo, "w"))
