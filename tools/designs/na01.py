"""Native American baskets, pots, hide and bark containers.  python tools/designs/na01.py [id ...]
Geode's paint mode has no effect, so painted patterns are thin raised shapes: pattern clipped to the surface inflated by a millimetre or two."""
import sys, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

def off(prof, d): return [[round(max(0, r+d), 4), y] for r, y in prof]
def radius(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    return prof[-1][0]
def turn(n, a, kids, **k): return grp(n, kids, rotate=[0, a, 0], **k)
def paint(n, shapes, prof, h, c, **k):
    """`shapes` (colour c) laid on the turned surface `prof`, h proud."""
    return grp(n, shapes+[lathe("skin", [0, 0, 0], off(prof, h), c, mode="intersect")], **k)
def band(n, y0, y1, prof, h, c): return paint(n, [cyl("band", [0, (y0+y1)/2, 0], .4, y1-y0, c)], prof, h, c)
def half_ring(n, cx, cy, r, w, z, d, c, up=True, **k):
    return grp(n, [cyl("o", [cx, cy, z], r+w/2, d, c, axis="z"), cyl("i", [cx, cy, z], r-w/2, d+.05, c, axis="z", mode="sub"),
                   box("half", [cx, cy+(.2 if up else -.2), z], [.4, .4, d+.1], c, mode="intersect")], **k)

# ---------------------------------------------------------------- coiled basket
def basket_coiled():
    STRAW, LIGHT, DARK, IN = "#ddbd7c", "#ecd497", "#74402b", "#bd9a5e"
    P = [(.112, 0), (.150, .035), (.172, .09), (.178, .15), (.170, .21), (.163, .265), (.163, .30)]
    n, h = 13, .0215
    coils = []
    for i in range(n):
        y0 = i*h; r = radius(P, y0+h/2) + (.004 if i == n-1 else 0); c = LIGHT if i == n-1 else STRAW
        prof = [[r-.011, y0-.001], [r, y0+.007], [r, y0+h-.007], [r-.011, y0+h+.001]]
        coils.append(lathe(f"coil{i}", [0, 0, 0], prof, c))
        if i < n-1:
            t = (i % 8)/4; a = 5+22*(t if t <= 1 else 2-t)
            angs = [a, -a] + ([30] if i in (2, 3, 4) else [])
            pats = [turn(f"at{j}", q, [box("stitch", [0, y0+h/2, 0], [r*math.radians(9.5 if q != 30 else 14), h*1.05, .05], DARK, repeat=rad(6, r-.012))]) for j, q in enumerate(angs)]
            coils.append(paint(f"dark{i}", pats, prof, .0018, DARK))
    core = lathe("core", [0, 0, 0], [[r-.012, y] for r, y in P[:-1]]+[[.15, n*h-.008]], STRAW)
    cav = lathe("cavity", [0, 0, 0], [[.08, .022], [.128, .045], [.150, .09], [.156, .15], [.149, .22], [.142, .27], [.144, .32]], IN, mode="sub")
    grooves = grp("inner_coils", [cyl("g", [0, .1475, 0], .3, .0045, "#9a7a44", repeat=lin(1, 11, 1, 0, h, 0)),
                                  grp("wall", [lathe("o", [0, 0, 0], [[.132, .045], [.154, .09], [.160, .15], [.153, .22], [.146, .262]], "#9a7a44"),
                                               lathe("i", [0, 0, 0], [[.08, .02], [.12, .045], [.14, .09], [.146, .15], [.139, .22], [.132, .29]], "#9a7a44", mode="sub")], mode="intersect")], mode="sub")
    stitch = box("stitches", [0, .15, 0], [.004, .4, .03], IN, mode="sub", repeat=rad(40, .178))
    return ("Mass: 13 stacked coils (lathe discs with rounded edges) over a lathe core. Paint: dark stitched segments, six-fold, their angle walking "
            "up and down the rows to make stepped diamonds. Cut: one hollow inside. Symmetry: six-fold repeats.",
            {"schema": 1, "is": "basket", "aka": ["coiled basket", "woven basket", "gathering basket", "straw bowl"], "mount": "ground", "layers": {"Straw": {"material": "straw"}}},
            [L("Straw", [core, *coils, cav, grooves], .9)])

# ---------------------------------------------------------------- painted pueblo jar
def jar_pueblo_painted():
    RED, CREAM, BLK = "#bd6143", "#eaddba", "#37302b"
    P = [(.074, 0), (.104, .018), (.142, .065), (.162, .125), (.158, .17), (.132, .22), (.100, .258), (.086, .283), (.085, .305), (.096, .332), (.104, .346)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], RED, round=0)
    cav = lathe("cavity", [0, 0, 0], [[0, .02], [.085, .032], [.128, .07], [.146, .125], [.142, .17], [.117, .218], [.082, .258], [.072, .285], [.071, .305], [.082, .335], [.091, .36]], "#8a3f2e", mode="sub")
    pat = [band("cream", .078, .304, P, .001, CREAM)]
    for i, (a, b) in enumerate([(.075, .084), (.090, .095), (.210, .219), (.225, .230), (.288, .294), (.301, .307)]):
        pat.append(band(f"line{i}", a, b, P, .0022, BLK))
    pat.append(band("red_line", .282, .288, P, .0022, RED))
    # shoulder: eight pointed tongues, red with a black edge; black ticks between them
    def tongue(n, w, y0, y1, c): return box(n, [0, (y0+y1)/2, .12], [w, y1-y0, .12], c, cone=.72)
    for k in range(8):
        a = k*45+22.5
        pat.append(turn(f"tongue_edge{k}", a, [paint("e", [tongue("t", .074, .228, .288, BLK)], P, .0018, BLK)]))
        pat.append(turn(f"tongue{k}", a, [paint("t", [tongue("t", .056, .228, .276, RED)], P, .003, RED)]))
        pat.append(turn(f"tick{k}", a+22.5, [paint("k", [box("t", [0, .262, .12], [.013, .055, .12], BLK)], P, .0026, BLK)]))
    # belly: four running scrolls (two-centre spirals), a sweep and black stair steps between them
    Y, Z = .152, .15
    def spiral(nm, w, c):
        return [half_ring(nm+"a", 0, Y, .047, w, Z, .09, c, True), half_ring(nm+"b", -.008, Y, .039, w, Z, .09, c, False),
                half_ring(nm+"c", .001, Y, .030, w, Z, .09, c, True), half_ring(nm+"d", -.006, Y, .023, w, Z, .09, c, False),
                half_ring(nm+"tail", .078, Y, .031, w, Z, .09, c, False)]
    for k in range(4):
        a = k*90
        pat.append(turn(f"scroll_edge{k}", a, [paint("e", spiral("e", .021, BLK), P, .0018, BLK)]))
        pat.append(turn(f"scroll{k}", a, [paint("s", spiral("s", .0125, RED)+[cyl("eye", [-.001, Y, Z], .009, .09, RED, axis="z")], P, .0032, RED)]))
        steps = [box(f"st{i}", [-.026+i*.017, .206-i*.0125, .12], [.018, .025, .12], BLK) for i in range(4)]
        low = [box(f"sl{i}", [-.022+i*.017, .122-i*.0125, .12], [.018, .025, .12], BLK) for i in range(4)]
        pat.append(turn(f"steps{k}", a+45, [paint("s", steps+low, P, .0026, BLK)]))
    return ("Mass: one lathe jar, narrow foot, round belly, flared neck, hollowed. Paint as thin raised relief: cream ground, black lines, eight shoulder "
            "tongues, four running two-centre scrolls with stair steps between them. Symmetry: four- and eight-fold.",
            {"schema": 1, "is": "jar", "aka": ["pueblo pot", "painted pot", "pottery", "water jar", "olla"], "mount": "ground",
             "layers": {"Terracotta": {"material": "terracotta", "finish": ["painted"]}}},
            [L("Terracotta", [body, *pat, cav], .65)])

# ---------------------------------------------------------------- blackware bowl
def bowl_blackware():
    BLK, MAT, DIM = "#3a3c40", "#777b82", "#2c2e31"
    P = [(.080, 0), (.108, .012), (.142, .052), (.156, .108), (.150, .152), (.128, .192), (.117, .207), (.122, .219), (.115, .227)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], BLK)
    cav = lathe("cavity", [0, 0, 0], [[0, .024], [.085, .034], [.125, .065], [.140, .108], [.135, .150], [.114, .188], [.102, .208], [.106, .245]], DIM, mode="sub")
    def carve(n, shapes, depth=.0035, c=MAT, **k):
        skin = grp("skin", [cyl("all", [0, .12, 0], .3, .4, c), lathe("keep", [0, 0, 0], off(P, -depth), c, mode="sub")], mode="intersect")
        return grp(n, shapes+[skin])
    cuts = [grp(f"groove{i}", [carve(f"line{i}", [cyl("b", [0, y, 0], .3, .0055, MAT)], .003)], mode="sub") for i, y in enumerate([.060, .074, .171, .185])]
    Y, Z, w = .122, .145, .0105
    for k in range(5):
        g = [half_ring("a", 0, Y, .032, w, Z, .09, MAT, True), half_ring("b", -.0065, Y, .0255, w, Z, .09, MAT, False), half_ring("c", .001, Y, .018, w, Z, .09, MAT, True),
             cyl("eye", [-.006, Y, Z], .007, .09, MAT, axis="z"),
             half_ring("tail", .055, Y+.002, .023, w, Z, .09, MAT, False), half_ring("crest", .083, Y+.004, .018, w*.8, Z, .09, MAT, True)]
        cuts.append(turn(f"wave{k}", k*72, [carve("w", g)], mode="sub"))
        cuts.append(turn(f"foam{k}", k*72+40, [carve("f", [box("s1", [-.006, .147, Z], [.052, .008, .09], MAT, rotate=[0, 0, 34], round=.3), box("s2", [.006, .099, Z], [.052, .008, .09], MAT, rotate=[0, 0, 34], round=.3), box("s3", [.014, .155, Z], [.026, .007, .09], MAT, rotate=[0, 0, -30], round=.3)])], mode="sub"))
    return ("Mass: one lathe bowl, small foot, wide belly, turned-in mouth and lip, hollowed. Cut: four ring lines and a shallow carved band of five "
            "running waves, matte against the polish. Symmetry: five-fold.",
            {"schema": 1, "is": "bowl", "aka": ["black pottery", "blackware pot", "carved bowl", "clay bowl"], "mount": "ground",
             "layers": {"Terracotta": {"material": "terracotta", "finish": ["polished"]}}},
            [L("Terracotta", [body, cav, *cuts], .28)])

# ---------------------------------------------------------------- flat painted motifs (front face +z)
def strip(n, x, y, z, w, h, c, r=0, t=.004, **k): return box(n, [x, y, z], [w, h, t], c, **({"rotate": [0, 0, r]} if r else {}), **k)

def stripe(n, y0, y1, z, w, ys, cream, red, blue):
    """Beaded panel strip: blue borders, red edges, a column of diamonds. z is its front face."""
    ym, h = (y0+y1)/2, y1-y0
    out = [strip("ground", 0, ym, z-.001, w, h, cream), strip("edge", w/2-.005, ym, z, .010, h, blue, mirror="x"), strip("edge2", w/2-.015, ym, z, .007, h, red, mirror="x")]
    for i, y in enumerate(ys):
        out += [strip(f"d{i}", 0, y, z+.0012, w*.42, w*.42, red if i % 2 else blue, 45), strip(f"e{i}", 0, y, z+.0024, w*.20, w*.20, cream, 45)]
    return grp(n, out)

# ---------------------------------------------------------------- handled hide bag
def bag_parfleche_handled():
    HIDE, FLAP, EDGE, SEAM = "#e6ce9c", "#efd9a8", "#b4925f", "#8a6a42"
    RED, BLUE, CREAM, LEA = "#a63a2b", "#2f4f7a", "#e9dcb8", "#8a5a32"
    a = math.degrees(math.atan2(.022, .30))
    def side(c): return box("side_cut", [.17+.1, .15, 0], [.2, .6, .4], c, mode="sub", rotate=[0, 0, a], mirror="x")
    body = [grp("Sack", [box("sack", [0, .15, 0], [.352, .30, .096], HIDE, round=.22), side(HIDE),
                         box("flat", [0, -.1, 0], [1, .2, 1], HIDE, mode="sub")]),
            strip("gusset", .143, .15, .047, .006, .34, SEAM, a, .006, mirror="x", mode="seam"),
            box("base_seam", [0, .022, 0], [.34, .006, .2], SEAM, mode="seam", blend=.004),
            box("back_seam", [0, .15, -.05], [.27, .25, .012], SEAM, mode="seam", blend=.004, round=.1),
            stripe("Bead_lower", .012, .175, .051, .066, [.04, .09, .14], CREAM, RED, BLUE)]
    def tri(n, x, y, z, w, h, r, c):
        a = math.degrees(math.atan2(h, w/2)); sn, cs = math.sin(math.radians(a)), math.cos(math.radians(a))
        cut = lambda nm, s_: box(nm, [s_*(w/4+.1*sn), .1*cs, 0], [.3, .2, .05], c, mode="sub", rotate=[0, 0, -s_*a])
        return grp(n, [box("plate", [0, 0, 0], [w, h, .004], c), cut("left", -1), cut("right", 1)], at=[x, y, z], rotate=[0, 0, r])
    def motif(n, x, y, z, up):
        r = -35 if up > 0 else -145
        dx, dy = math.sin(math.radians(-r)), math.cos(math.radians(r))
        return grp(n, [tri("red", x, y, z, .080, .062, r, RED), tri("cream", x-dx*.004, y-dy*.004, z+.0012, .052, .040, r, CREAM), tri("blue", x-dx*.008, y-dy*.008, z+.0024, .033, .026, r, BLUE),
                       strip("tick", x-.012, y+up*.045, z, .030, .008, LEA, up*-20), strip("dot", x+.028, y-up*.040, z, .018, .008, RED, 35*up)])
    body.append(grp("Motifs_low", [motif("low", .080, .088, .049, -1)], mirror="x"))
    flap = [grp("Edge", [box("plate", [0, .272, .037], [.604, .256, .012], SEAM), under(1, SEAM, -.012), under(-1, SEAM, -.012)]),
            grp("Flap", [box("front", [0, .236, .050], [.34, .142, .020], FLAP, round=.18), box("top", [0, .302, .004], [.336, .018, .106], FLAP, round=.5),
                         side(FLAP), box("stitch_line", [0, .177, .06], [.318, .006, .02], SEAM, mode="seam", blend=.004),
                         box("stitch_sides", [.150, .24, .06], [.006, .128, .02], SEAM, mode="seam", blend=.004, rotate=[0, 0, a], mirror="x")]),
            stripe("Bead_flap", .168, .303, .062, .066, [.20, .265], CREAM, RED, BLUE),
            grp("Motifs_high", [motif("high", .084, .234, .060, 1)], mirror="x")]
    def handle(n, z, lean):
        return grp(n, [grp("legs", [box("leg", [.0505, .042, 0], [.016, .098, .016], LEA, rotate=[0, 0, 24], round=.3)], mirror="x"),
                       grp("top", [cyl("o", [0, 0, 0], .039, .016, LEA, axis="z"), cyl("i", [0, 0, 0], .023, .05, LEA, axis="z", mode="sub"),
                                   box("upper", [0, .05, 0], [.1, .1, .1], LEA, mode="intersect")], at=[0, .075, 0])], at=[0, .303, z], rotate=[lean, 0, 0])
    strap = [handle("front", .026, -6), handle("back", -.026, 6),
             grp("tabs", [box("tab", [.070, .312, .026], [.024, .024, .018], LEA, round=.3), box("tab_b", [.070, .312, -.026], [.024, .024, .018], LEA, round=.3)], mirror="x"),
             ball("knot", [0, .176, .064], [.028, .022, .018], LEA),
             grp("thongs", [box("cord", [.017, .135, .064], [.009, .085, .008], LEA, rotate=[0, 0, 17], round=.5)], mirror="x"),
             box("loop", [0, .188, .063], [.010, .032, .010], LEA)]
    hinge = {"flap": {"layers": ["Leather_flap", "Leather_strap"], "joint": "hinge", "pivot": [0, .305, -.045], "axis": [1, 0, 0]}}
    return ("Mass: a tapered flat sack with rounded hide edges; a front flap folded over the top. Cut: slanted sides, gusset and stitch seams. "
            "Paint as thin relief: a beaded centre strip with diamonds, four triangle motifs. Added: two arched hide handles, knotted tie. Symmetry: mirror x.",
            {"schema": 1, "is": "bag", "aka": ["hide bag", "beaded bag", "satchel", "pouch", "handbag"], "mount": "ground",
             "layers": {"Leather": {"material": "leather", "hollow": True}, "Leather_flap": {"material": "leather"}, "Leather_strap": {"material": "leather"}},
             "parts": hinge},
            [L("Leather", body, .85), L("Leather_flap", flap, .85), L("Leather_strap", strap, .7)])

# ---------------------------------------------------------------- parfleche envelope
def envelope_parfleche():
    HIDE, FLAP, FOLD, SEAM = "#dcc392", "#f1ddad", "#cfb27c", "#8f7148"
    RED, BLUE, CREAM, LEA = "#a63a2b", "#35587f", "#ece0bf", "#a07642"
    body = [box("pack", [0, .2, 0], [.60, .40, .066], HIDE, round=.14)]
    # the two side folds: hide laid over from each side, its edge running from the bottom corner to the middle
    ang = math.degrees(math.atan2(.21, .29))
    fold = grp("fold", [box("sheet", [.15, .2, .035], [.292, .385, .008], FOLD),
                        box("under", [0, .02, .035], [.8, .30, .05], FOLD, mode="sub", rotate=[0, 0, 0])])
    def diag(n, z, w, t, c, **k):
        L_ = math.hypot(.285, .215)
        return box(n, [.150, .118, z], [L_, w, t], c, rotate=[0, 0, -math.degrees(math.atan2(.215, .285))], **k)
    body += [grp("folds", [diag("lip", .034, .016, .008, FOLD, round=.3), diag("groove", .040, .005, .012, SEAM, mode="sub"),
                           box("ties", [.205, .083, .037], [.009, .046, .007], LEA, rotate=[0, 0, 52]), box("tie2", [.096, .162, .037], [.009, .046, .007], LEA, rotate=[0, 0, 52])], mirror="x"),
             stripe("Bead_lower", .012, .17, .037, .082, [.052, .118], CREAM, RED, BLUE),
             box("end_folds", [.278, .2, .0], [.006, .5, .2], SEAM, mode="seam", blend=.004, mirror="x"),
             grp("back_flaps", [box("e", [0, .2, -.035], [.50, .30, .012], SEAM, round=.05)], mode="seam", blend=.005),
             box("back_lace", [0, .2, -.033], [.11, .009, .008], LEA, repeat=lin(1, 3, 1, 0, .07, 0))]
    t = math.degrees(math.atan2(.14, .30))
    def vee(n, drop, c):
        return box(n, [.3*math.sin(math.radians(t))*0, .165+drop, .04], [1.2, .4, .2], c)
    def under(sign, c, lift=0):
        s, co = math.sin(math.radians(t)), math.cos(math.radians(t))
        return box(f"below{sign}", [sign*.2*s, .165+lift-.2*co, .04], [1.2, .4, .2], c, mode="sub", rotate=[0, 0, sign*t])
    flap = [grp("Edge", [box("plate", [0, .272, .037], [.604, .256, .012], SEAM), under(1, SEAM, -.012), under(-1, SEAM, -.012)]),
            grp("Flap", [box("front", [0, .278, .040], [.602, .246, .018], FLAP, round=.1), box("top", [0, .394, .006], [.598, .018, .08], FLAP, round=.5),
                         under(1, FLAP), under(-1, FLAP)]),
            grp("Hem", [box("plate", [0, .278, .048], [.574, .222, .006], FLAP), under(1, FLAP, .016), under(-1, FLAP, .016),
                        box("inner", [0, .29, .048], [.560, .202, .02], FLAP, mode="sub"), ]),
            stripe("Bead_flap", .178, .398, .0525, .082, [.225, .290, .355], CREAM, RED, BLUE),
            ball("knot", [0, .165, .054], [.034, .024, .020], LEA),
            grp("thongs", [box("cord", [.014, .095, .048], [.011, .15, .009], LEA, rotate=[0, 0, 5], round=.5)], mirror="x")]
    return ("Mass: a flat pillowed rawhide pack. Added: two side folds with slanted lips and thong ties, a V-pointed top flap with a raised hem. Paint as "
            "thin relief: a beaded centre strip with diamonds. Knot and two hanging thongs. Symmetry: mirror x.",
            {"schema": 1, "is": "envelope", "aka": ["parfleche", "rawhide case", "hide pouch", "satchel", "packet"], "mount": "ground",
             "layers": {"Leather": {"material": "leather", "hollow": True}, "Leather_flap": {"material": "leather"}},
             "parts": {"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .395, -.03], "axis": [1, 0, 0]}}},
            [L("Leather", body, .85), L("Leather_flap", flap, .85)])

# ---------------------------------------------------------------- birchbark box
def box_birchbark():
    BARK, LID, DARK, CORD, WHITE, BLK = "#c4844f", "#d29560", "#4d2e1c", "#d0b07a", "#e8e0cb", "#3a271c"
    W, D, H = .36, .23, .165
    base = [box("walls", [0, H/2, 0], [W, H, D], BARK, round=.12),
            grp("gussets", [box("g", [W/2-.03, .045, D/2], [.006, .13, .012], DARK, rotate=[0, 0, 34])], mirror="x", mode="seam", blend=.005),
            grp("gussets_back", [box("g", [W/2-.03, .045, -D/2], [.006, .13, .012], DARK, rotate=[0, 0, 34])], mirror="x", mode="seam", blend=.005)]
    def bar(n, x, y, z, l, w, r, c, d=.006): return box(n, [x, y, z], [l, w, d], c, rotate=[0, 0, r])
    def chevrons(n, z, s):
        k = []
        for i, (c, grow, lift) in enumerate([(BLK, .010, 0), (WHITE, 0, .0016*s)]):
            h = [grp("v", [bar("up", -.095, .093, z+lift, .062+grow, .015+grow, -40, c), bar("dn", -.095, .055, z+lift, .062+grow, .015+grow, 40, c)]),
                 grp("v2", [bar("up", .095, .093, z+lift, .062+grow, .015+grow, 40, c), bar("dn", .095, .055, z+lift, .062+grow, .015+grow, -40, c)]),
                 box("mid", [0, .074, z+lift], [.014+grow, .056+grow, .006], c, round=.3)]
            k.append(grp(f"c{i}", h))
        return grp(n, k)
    wraps = grp("wraps", [box("turn", [W/2-.022, .075, D/2-.022], [.050, .009, .050], CORD, round=.2)], repeat=lin(1, 3, 1, 0, .013, 0))
    base += [chevrons("front", D/2+.001, 1), chevrons("back", -D/2-.001, -1), grp("corner_wraps", [wraps], mirror="xz")]
    y0 = .150
    lid = [grp("Lid", [box("slab", [0, y0+.029, 0], [.384, .058, .254], LID, round=.13),
                       box("hem_line", [0, y0+.017, 0], [.5, .006, .4], DARK, mode="seam", blend=.005),
                       box("top_line", [0, y0+.06, 0], [.344, .02, .214], DARK, mode="seam", blend=.005, round=.12)]),
           grp("stitch_front", [box("s", [0, y0+.0545, .1185], [.007, .012, .016], DARK, rotate=[45, 0, 0], repeat=lin(13, 1, 1, .026, 0, 0))]),
           grp("stitch_back", [box("s", [0, y0+.0545, -.1185], [.007, .012, .016], DARK, rotate=[-45, 0, 0], repeat=lin(13, 1, 1, .026, 0, 0))]),
           grp("stitch_ends", [box("s", [.1835, y0+.0545, 0], [.016, .012, .007], DARK, rotate=[0, 0, -45], repeat=lin(1, 1, 7, 0, 0, .027))], mirror="x")]
    top = y0+.058
    def arm(n, c, grow, h): return grp(n, [box("a", [.055, top+h, .032], [.11+grow, .006, .016+grow], c, rotate=[0, -30, 0]),
                                           box("b", [.055, top+h, -.032], [.11+grow, .006, .016+grow], c, rotate=[0, 30, 0])], mirror="x")
    lid += [arm("cross_edge", BLK, .010, .0), arm("cross", WHITE, 0, .0018),
            grp("knot", [box("k", [0, top+.005, 0], [.034, .010, .008], CORD, rotate=[0, 35, 0], round=.3), box("k2", [0, top+.006, 0], [.034, .010, .008], CORD, rotate=[0, -35, 0], round=.3)])]
    ties = [grp("latch", [box("cord", [.075, y0+.028, .129], [.010, .062, .008], CORD, round=.4, repeat=lin(3, 1, 1, .013, 0, 0)),
                          box("over", [.075, top+.001, .112], [.010, .008, .036], CORD, repeat=lin(3, 1, 1, .013, 0, 0)),
                          box("band", [.075, y0+.010, .132], [.044, .009, .008], CORD, round=.4)])]
    return ("Mass: a rounded bark box and an overhanging slab lid. Cut: slanted gusset seams at the corners, seams round the lid. Added: slanted stitches round "
            "the lid rim, cord wraps at the four corners, cord latch. Paint as thin relief: white chevrons front and back, crossed bars on the lid. Symmetry: mirror x.",
            {"schema": 1, "is": "box", "aka": ["birchbark box", "bark container", "lidded box", "trinket box"], "mount": "ground",
             "layers": {"Bark": {"material": "bark", "hollow": True}, "Bark_lid": {"material": "bark", "hollow": True}, "Rope_lid": {"material": "rope"}},
             "parts": {"lid": {"layers": ["Bark_lid", "Rope_lid"], "joint": "loose"}}},
            [L("Bark", base, .85), L("Bark_lid", lid, .85), L("Rope_lid", ties, .9)])

# ---------------------------------------------------------------- open splint basket
def basket_splint():
    GAP, WEFT, STAVE, RIM, IN = "#94693a", "#cda266", "#e2bc80", "#d4aa70", "#96703f"
    P = [(.104, 0), (.138, .02), (.167, .07), (.178, .128), (.172, .175), (.156, .218), (.148, .248)]
    body = lathe("body", [0, 0, 0], [list(p) for p in P], GAP)
    weft = paint("weavers", [cyl("w", [0, .128, 0], .3, .0125, WEFT, repeat=lin(1, 12, 1, 0, .019, 0))], P, .0045, WEFT)
    def staves(n, ang, c):
        return grp(n, [grp("one", [box("stave", [0, .125, 0], [.0085, .36, .12], c, rotate=[0, 0, ang])], repeat=rad(22, .145)),
                       lathe("skin", [0, 0, 0], off(P, .0085), c, mode="intersect")])
    cav = lathe("cavity", [0, 0, 0], [[0, .02], [.11, .03], [.146, .07], [.160, .128], [.154, .175], [.138, .218], [.132, .29]], IN, mode="sub")
    inner = grp("inner_weave", [cyl("g", [0, .128, 0], .3, .006, GAP, repeat=lin(1, 11, 1, 0, .019, 0)),
                                grp("shell", [lathe("o", [0, 0, 0], [[.117, .032], [.151, .07], [.165, .128], [.159, .175], [.143, .218], [.137, .24]], GAP),
                                              box("all", [0, .5, 0], [1, .0001, 1], GAP, mode="sub")], mode="intersect")], mode="sub")
    twist = grp("twist", [grp("lobes", [grp("one", [ball("lobe", [0, 0, 0], [.050, .022, .030], RIM, rotate=[0, 0, 32])], repeat=rad(34, .147))], at=[0, .254, 0])])
    core = grp("rim_core", [cyl("o", [0, .252, 0], .157, .022, RIM, round=.6), cyl("i", [0, .252, 0], .136, .1, RIM, mode="sub")])
    foot = grp("foot", [cyl("o", [0, .008, 0], .116, .016, RIM, round=.5), cyl("i", [0, .008, 0], .09, .1, RIM, mode="sub")])
    return ("Mass: a round lathe wall, hollow and open. Repeats: raised horizontal weavers, 22 slanted splints standing proud of them, grooves inside. "
            "Added: twisted rim of tilted lobes, foot ring. Symmetry: radial.",
            {"schema": 1, "is": "basket", "aka": ["splint basket", "woven basket", "wicker basket", "gathering basket"], "mount": "ground", "layers": {"Wicker": {"material": "wicker"}}},
            [L("Wicker", [body, weft, staves("splints", 24, STAVE), cav, core, twist, foot], .85)])

TYPES = {f.__name__: (cat, f) for cat, f in [("containers", basket_coiled), ("ceramics", jar_pueblo_painted), ("ceramics", bowl_blackware), ("containers", bag_parfleche_handled),
                                              ("containers", envelope_parfleche), ("containers", box_birchbark), ("containers", basket_splint)]}

if __name__ == "__main__":
    for name in sys.argv[1:] or TYPES:
        cat, f = TYPES[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        about, tags, layers = f()
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print("wrote", name)
