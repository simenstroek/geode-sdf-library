"""Sheet 4, rows 1-2: wall decor, mobile, rolls, doily, sewing things, potion flask."""
import math, random, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

def V(a, b, t): return [a[i]+(b[i]-a[i])*t for i in range(3)]
def xr(n, x0, x1, y, z, r, c, **k): return rod(n, [x0, y, z], [x1, y, z], r, c, **k)   # rod along x


@piece("plaque")
def plaque():
    # wall plaque 46 x 33 x 3 cm: arched top and bottom, hollow corners, moulded rim, carved scrolls
    D, M, F = "#8a5a35", "#a87044", "#bd8655"
    W, H = .23, .13
    def outline(n, d, z0, z1, c, **k):
        kids = [bx("body", -W+d, W-d, -H+d, H-d, z0, z1, c)]
        for s in (1, -1):
            R = .221
            kids.append(grp(f"arch{s}", [cyl("disc", [0, s*(H+.04-R), (z0+z1)/2], R-d, z1-z0, c, axis="z"),
                                         bx("keep", -.13+d*.5, .13-d*.5, *sorted((s*(H-.03), s*(H+.06))), z0-.01, z1+.01, c, mode="intersect")]))
            kids.append(cyl(f"notch{s}", [W, s*H, (z0+z1)/2], .045+d, .1, c, axis="z", mode="sub", mirror="x"))
        return grp(n, kids, **k)
    Y = H+.04
    base = [outline("slab", .004, 0, .017, D)]
    rim = [grp("rim", [outline("outer", 0, .004, .029, M), outline("inner", .018, -.05, .08, M, mode="sub")], blend=0),
           grp("step", [outline("o", .026, .016, .022, M), outline("i", .033, -.05, .08, M, mode="sub")])]
    field = [bx("field", -.165, .165, -.085, .085, .015, .02, F, round=.05)]
    scroll = [fine(f"sc{sx}{sy}", [spl("s", [[sx*x, sy*y, .02, r] for x, y, r in ((.005, .110, .0055), (.035, .130, .0065), (.072, .122, .006), (.082, .106, .0052), (.066, .100, .005), (.060, .113, .0045))], M)], 10) for sx in (1, -1) for sy in (1, -1)]
    leaf = [ball(f"bud{s}", [0, s*.122, .018], [.022, .034, .014], M) for s in (1, -1)]
    screws = [ball("screw", [.145, y, .0205], [.012, .012, .007], "#c29a4e", mirror="x") for y in (.062, -.062)]
    lift = lambda l: [grp("up", l, at=[0, Y, 0])]
    return "Wall plaque 46 cm: walnut board with arched top and bottom, moulded rim, carved scrolls, four brass screws", [layer("Wood", "lumber", lift(base+rim+field+scroll+leaf), finish="varnished"), layer("Brass", "brass", lift(screws))], {"mount": "wall"}


@piece("garland")
def garland():
    # autumn garland 1.2 m wide, 50 cm high, on the wall
    rnd = random.Random(4)
    ST, COL = "#76512f", ["#d9772f", "#e0a53a", "#b84a2c", "#d9772f", "#e0a53a"]
    def sy(x): return .27 + .18*(x/.6)**2
    stem = [spl("main", [[-.62, sy(.6)+.04, .02, .008], [-.3, sy(.3), .03, .012], [0, sy(0), .032, .013], [.3, sy(.3), .03, .012], [.62, sy(.6)+.04, .02, .008]], ST)]
    stem += [spl("droop", [[.52, sy(.52), .025, .009], [.575, sy(.52)-.15, .03, .008], [.56, sy(.52)-.29, .028, .0065]], ST, mirror="x")]
    leaves = []
    def leaf(n, base, ang, size, col, z):
        a = math.radians(ang); L = []
        for i, (turn, ln, w) in enumerate(((0, 1, .5), (52, .84, .42), (-52, .84, .42), (115, .52, .36), (-115, .52, .36))):
            u = math.radians(turn); l = ln*size*.82
            # a pointed oval is one mirrored cylinder, so it builds fast; the small grow keeps its tips from crumbling
            L.append(almond(f"lobe{i}", P(math.cos(u)*l*.5, math.sin(u)*l*.5, i*.0004), w*size*.38, l*.53, .016, col, grow=.0015, rotate=[0, 0, turn-90]))
        c = [base[0]+math.cos(a)*size*.42, base[1]+math.sin(a)*size*.42, z]
        leaves.append(grp(n, L, at=P(*c), rotate=[rnd.randint(-30, 30), rnd.randint(-30, 30), round(ang)]))
        stem.append(rod(n+"s", [base[0], base[1], .028], c, .0065, ST, round_=1))
    xs = [-.55, -.47, -.385, -.30, -.215, -.13, -.045, .045, .13, .215, .30, .385, .47, .55]
    for i, x in enumerate(xs):
        up_ = i % 3 == 0
        leaf(f"leaf{i}", (x, sy(x)), (80 if up_ else -90) + rnd.randint(-38, 38), rnd.uniform(.108, .132), COL[i % 5], .048 + .03*(i % 2))
    for i, x in enumerate((-.43, -.17, .09, .34)):
        leaf(f"top{i}", (x, sy(x)), 92 + rnd.randint(-40, 40), .094, COL[(i+1) % 5], .026)
    for s in (1, -1):
        for j, d in enumerate((.07, .16, .25)):
            leaf(f"hang{s}{j}", (s*(.55+.022*(d/.29)), sy(.52)-d), (-90 + (s if j % 2 else -s)*55), .082, COL[(j+2) % 5], .038+.006*j)
    berries = []
    def cluster(n, x, y, z):
        for i, (dx, dy, dz) in enumerate(((0, -.038, .006), (.026, -.022, -.004), (-.024, -.026, .002))):
            berries.append(ball(f"{n}b{i}", [x+dx, y+dy, z+dz], [.033, .04, .033], "#c0342a"))
            stem.append(rod(f"{n}s{i}", [x, y, z], [x+dx, y+dy, z+dz], .0062, ST, round_=1))
    for k, x in enumerate((-.34, -.085, .175, .42)): cluster(f"c{k}", x, sy(x)-.012, .092)
    for s in (1, -1): cluster(f"e{s}", s*.56, sy(.52)-.285, .028)
    low = sy(.52)-.285-.058
    lift = lambda l: [grp("g", l, at=[0, -low, 0])]
    return "Autumn garland 1.2 m: sagging branch, maple leaves in three colours, red berries, hanging ends", [layer("Leaf", "leaf", lift(leaves)), layer("Wood", "bark", lift(stem)), layer("Fruit", "fruit", lift(berries))], {"mount": "wall"}


@piece("wreath")
def wreath():
    # twig wreath 48 cm with four pine cones
    rnd = random.Random(7)
    cx, cy, R = 0, .24, .16
    def at(a, r, z): return [cx+r*math.cos(a), cy+r*math.sin(a), z]
    core = [torus("core", [cx, cy, .04], R, .017, "#5d4029", axis="z")]
    tw = []
    for i in range(72):
        a = i/72*6.2832 + rnd.uniform(-.05, .05); r = R + rnd.uniform(-.028, .03); z = rnd.uniform(.018, .072); tilt = rnd.uniform(.02, .055)
        half = rnd.uniform(.25, .4)
        p0, p2 = at(a-half, r-tilt*.6, z-.006), at(a+half, r+tilt, z+rnd.uniform(-.008, .012))
        p1 = at(a, r+.008, z)
        col = ["#8a6440", "#76522f", "#9b7650"][i % 3]
        tw += [rod(f"t{i}a", p0, p1, .0062, col, round_=1), rod(f"t{i}b", p1, p2, .0052, col, round_=1)]
    cones = []
    for k, deg in enumerate((128, 48, 222, 318)):
        a = math.radians(deg)
        g = [lathe("core", [0, 0, 0], [[.008, -.045], [.022, -.025], [.02, .01], [.005, .045]], "#4f3421")]
        for row, (y, r, n) in enumerate(((-.034, .021, 5), (-.018, .027, 6), (-.001, .027, 6), (.016, .022, 5), (.031, .014, 4))):
            for j in range(n):
                t = (j+.5*(row % 2))/n*6.2832
                g.append(ball(f"s{row}_{j}", [(r+.003)*math.cos(t), y, (r+.003)*math.sin(t)], [.022, .0095, .017], "#9a6c40" if row % 2 else "#a87a4a", rotate=[0, round(-math.degrees(t)), 32]))
        g.append(ball("tip", [0, .043, 0], [.014, .018, .014], "#83592f"))
        cones.append(grp(f"cone{k}", g, at=P(*at(a, R, .08)), rotate=[0, 0, deg + (0 if k % 2 else 180)]))
    greens, red = [], []
    for k, deg in enumerate((262, 285, 20, 165, 80)):
        a = math.radians(deg)
        for s in (-1, 1):
            greens.append(ball(f"l{k}{s}", P(*at(a+s*.07, R+.012*s, .075)), [.05, .026, .012], "#7f9a45", rotate=[0, 0, deg+90+s*35]))
    for k, deg in enumerate((10, 192, 250)):
        for j, (da, dr) in enumerate(((0, 0), (.09, .012), (.04, -.016))):
            red.append(ball(f"b{k}{j}", P(*at(math.radians(deg)+da, R+dr, .073)), .02, "#a83a30"))
    return "Wreath 48 cm: woven dry twigs, four pine cones, green leaves and red berries", [layer("Wood", "bark", core+tw), layer("Wood_cone", "bark", cones), layer("Leaf", "leaf", greens), layer("Fruit", "fruit", red)], {"mount": "wall"}


@piece("bunting")
def bunting():
    # pennant string 1.6 m, seven flags 19 x 22 cm
    h, w = .22, .19
    def cy(x): return h+.012 + .2*(x/.8)**2
    cord = [bent("cord", [[x, cy(x), .014] for x in (-.8, -.64, -.48, -.32, -.16, 0, .16, .32, .48, .64, .8)], .009, "#a8814f")]
    cord += [ball("knot", [.8, cy(.8), .014], .032, "#a8814f", mirror="x")]
    flags = []
    for i, col in enumerate(("#d9778a", "#e08a45", "#8fae6a", "#e3b440", "#6c9fb8", "#d45f66", "#e08a45")):
        x = (i-3)*.205
        ang = math.degrees(math.atan2(cy(x+w/2)-cy(x-w/2), w))
        mid = (cy(x+w/2)+cy(x-w/2))/2
        a, b = w/2, w/2*(1-.3); c = w/2*(1-.45)
        flags.append(grp(f"flag{i}", [poly("cloth", [(-a, 0), (0, -h), (a, 0)], .006, .02, col),
                                      poly("stripe", [(-b, -.3*h), (-c, -.45*h), (c, -.45*h), (b, -.3*h)], .0048, .0212, "#f1e8d4"),
                                      xr("hem", -a+.004, a-.004, 0, .014, .0125, col, round_=1)], at=[x, mid, 0], rotate=[0, 0, round(ang, 2)]))
    return "Bunting 1.6 m: seven striped cloth pennants on a sagging cord", [layer("Rope", "rope", cord), layer("Cotton", "cotton", flags)], {"mount": "wall"}


@piece("mobile_sculpture")
def mobile():
    # hanging mobile 75 cm high, 50 cm wide: three bowed arms turned different ways, wooden shapes on plumb cords
    A, B, S_ = "#a8703f", "#c08a55", "#b9a382"
    wood, cord = [], [rod("hanger", [0, .66, 0], [0, .76, 0], .0048, S_)]
    wood.append(torus("eye", [0, .66, 0], .016, .006, A, axis="z"))
    def arm(n, y, half, yaw):
        t = math.radians(yaw); e = lambda s, dy=0: [s*half*math.cos(t), y+dy, -s*half*math.sin(t)]
        wood.append(spl(n, [[*e(-1), .0085], [*e(-.5, .018), .01], [*e(0, .025), .011], [*e(.5, .018), .01], [*e(1), .0085]], A))
        wood.extend([ball(n+"k0", e(-1), .024, A), ball(n+"k1", e(1), .024, A)])
        return e
    top = arm("top", .55, .24, 8)
    for s in (-1, 1): cord.append(rod(f"bridle{s}", [0, .655, 0], top(s*.62, .014), .0045, S_))
    mid = arm("mid", .425, .15, 65)
    low = arm("low", .31, .13, -40)
    cord += [rod("c1", [0, .575, 0], [0, .45, 0], .0045, S_), rod("c2", [0, .45, 0], [0, .335, 0], .0045, S_)]
    def hang(n, p, y, shape):
        cord.append(rod(n+"c", p, [p[0], y, p[2]], .0045, S_))
        wood.append(grp(n, shape, at=P(p[0], y, p[2])))
    disc = lambda r, c: cyl("d", [0, -r+.006, 0], r, .018, c, axis="z", round=.3)
    hang("disc", low(0, .025), .085, [disc(.048, B)])
    hang("moon", top(1), .25, [grp("m", [cyl("o", [0, -.04, 0], .045, .018, B, axis="z"), cyl("i", [-.022, -.022, 0], .042, .05, B, axis="z", mode="sub")])])
    hang("plank", top(-1), .25, [bx("p", -.024, .024, -.1, .006, -.009, .009, A, round=.6)])
    hang("oval", mid(1), .225, [ball("o", [0, -.035, 0], [.045, .08, .024], A)])
    hang("tri", mid(-1), .25, [poly("t", [(-.042, -.072), (.042, -.072), (0, .006)], -.009, .009, B)])
    hang("bead", low(1), .2, [ball("b", [0, -.02, 0], .05, B)])
    hang("flat", low(-1), .19, [lathe("f", [0, -.012, 0], [[.02, -.012], [.042, 0], [.02, .012]], A)])
    for p, y in ((top(-1), .39), (mid(1), .31), (top(1), .38)): wood.append(lathe("washer", [p[0], y, p[2]], [[.012, -.012], [.033, 0], [.012, .012]], B))
    low_y = .085-.09
    lift = lambda l: [grp("g", l, at=[0, -low_y, 0])]
    return "Hanging mobile 75 cm: three bowed wooden arms turned different ways, moon, discs and shapes on cords", [layer("Wood", "lumber", lift(wood), finish="varnished"), layer("Rope", "rope", lift(cord))], {"mount": "ceiling"}


@piece("fabric_roll")
def fabric_roll():
    # bolt of cloth 60 cm wide, 17 cm roll, 27 cm pulled out to the front
    A, R, cz = "#dcc9a4", .085, -.08
    L = .30
    def roll(n, x0, x1, r, c): return grp(n, [cyl("r", [(x0+x1)/2, R, cz], r, x1-x0, c, axis="x"), cyl("bore", [0, R, cz], .026, 1, c, axis="x", mode="sub")])
    def sheet(n, x0, x1, t, c):
        g = [bx("flat", -L, L, 0, t, cz, .2, c)]
        g += [xr(f"fold{i}", -L, L, t-.012, z, .012, c, blend=.03) for i, z in enumerate((.04, .13))]
        g += [cyl(f"wave{i}", [x, .02, .2+.11-.016], .11, .2, c, mode="sub", blend=.02) for i, x in enumerate((-.17, .14))]
        g += [bx("keep", x0, x1, 0, .1, cz, .3, c, mode="intersect")]
        return grp(n, g)
    body = [grp("roll", [roll("r", -L, L, R, A)] + [grp(f"turn{i}", [cyl("o", [s*L, R, cz], r, .012, A, axis="x"), cyl("i", [s*L, R, cz], r-.004, .1, A, axis="x", mode="sub")], mode="sub")
                                                    for i, (s, r) in enumerate((s, r) for s in (-1, 1) for r in (.068, .05))]), sheet("sheet", -L, L, .008, A)]
    for i, (x0, x1, c) in enumerate(((-.26, -.20, "#c8714a"), (-.17, -.155, "#6f9a8a"), (-.09, -.02, "#6f9a8a"), (.01, .03, "#c8714a"), (.08, .14, "#7c8fb0"), (.17, .185, "#c8714a"), (.21, .265, "#c8714a"))):
        body += [roll(f"band{i}", x0, x1, R+.0015, c), sheet(f"stripe{i}", x0, x1, .0095, c)]
    core = [grp("tube", [cyl("o", [0, R, cz], .028, 2*L+.008, "#a98d68", axis="x"), cyl("i", [0, R, cz], .02, 1, "#a98d68", axis="x", mode="sub")])]
    return "Bolt of striped cloth 60 cm: rolled on a card tube, the end pulled out in soft folds", [layer("Cotton", "cotton", body), layer("Cardboard", "cardboard", core)], {"mount": "surface"}


@piece("wrapping_paper")
def wrapping_paper():
    # roll of gift paper 70 cm long, 9 cm across, 26 cm unrolled with a curled end
    A, R, cz, L = "#f1e7d4", .045, -.1, .35
    COL = ["#e0894a", "#5aa8a0", "#d2655a", "#e5bd55"]
    def tube(n, x0, x1, ro, ri, c): return grp(n, [cyl("o", [(x0+x1)/2, R, cz], ro, x1-x0, c, axis="x"), cyl("i", [(x0+x1)/2, R, cz], ri, x1-x0+.1, c, axis="x", mode="sub")])
    paper = [tube("roll", -L, L, R, .022, A), bx("sheet", -L, L, 0, .007, cz, .14, A),
             grp("curl", [xr("o", -L, L, .016, .14, .016, A), xr("i", -L-.01, L+.01, .016, .14, .009, A, mode="sub"), bx("cut", -L-.01, L+.01, .014, .05, .08, .14, A, mode="sub")])]
    for i in range(8):
        x = -.305 + i*.087
        for j, deg in enumerate((-45, 30, 105, 180)):
            t = math.radians(deg+25*(i % 2))
            paper.append(grp(f"p{i}_{j}", [tube("t", x-.028, x+.028, R+.0013, R-.004, COL[(i+j) % 4]),
                                           box("w", [x, R+R*math.cos(t), cz+R*math.sin(t)], [.07, .045, .042], COL[(i+j) % 4], rotate=[deg+25*(i % 2), 0, 0], mode="intersect")]))
        for j, z in enumerate((-.045, .025, .095)):
            paper.append(box(f"q{i}_{j}", [x+(.022 if j % 2 else -.012), .0045, z], [.052, .0075, .048], COL[(i+j+1) % 4], rotate=[0, 14 if (i+j) % 2 else -14, 0]))
    core = [tube("core", -L-.006, L+.006, .024, .017, "#a98d68")]
    return "Roll of gift paper 70 cm: bold patches, sheet pulled out with a curled end", [layer("Paper", "paper", paper), layer("Cardboard", "cardboard", core)], {"mount": "surface"}


@piece("lace_doily")
def doily():
    # crocheted doily 30 cm, 5 mm thick
    C = "#efe9da"
    def pol(r, deg, y=.0025): return [r*math.cos(math.radians(deg)), y, r*math.sin(math.radians(deg))]
    g = [cyl("disc", [0, .0025, 0], .134, .005, C)]
    g += [cyl(f"scallop{i}", pol(.133, i*18), .022, .005, C) for i in range(20)]
    g += [cyl(f"eye{i}", pol(.1395, i*18), .008, .03, C, mode="sub") for i in range(20)]
    g += [cyl(f"h1_{i}", pol(.121, i*18+9), .008, .03, C, mode="sub") for i in range(20)]
    g += [cyl(f"h2_{i}", pol(.106, i*9), .0058, .03, C, mode="sub") for i in range(40)]
    g += [grp("band", [cyl("o", [0, .0025, 0], .094, .03, C), cyl("i", [0, .0025, 0], .066, .05, C, mode="sub")], mode="sub")]
    for i in range(20):
        a = i*18
        g += [rod(f"x{i}", pol(.064, a), pol(.096, a+13), .0024, C), rod(f"y{i}", pol(.064, a+13), pol(.096, a), .0024, C)]
    g += [cyl(f"h3_{i}", pol(.055, i*22.5), .0065, .03, C, mode="sub") for i in range(16)]
    g += [rod(f"petal{i}", pol(.017, i*45), pol(.036, i*45), .0068, C, round_=1, mode="sub") for i in range(8)]
    g += [cyl("eye", [0, .0025, 0], .007, .03, C, mode="sub")]
    return "Lace doily 30 cm: scalloped edge and rings of open work", [layer("Cotton", "cotton", [grp("lace", g)])], {"mount": "surface"}


@piece("match")
def match():
    # matchbox 11 x 6.6 x 3.6 cm, tray slid half out, one match beside it
    W, D, T, S_, H = "#d2ae76", "#e6d3ac", "#6e3a2c", "#e3c27c", "#a8342c"
    sleeve = [bx("s", -.02, .09, 0, .036, -.033, .033, W, round=.04), bx("hole", -.05, .12, .0022, .0338, -.031, .031, W, mode="sub"),
              grp("frame", [grp("f", [bx("o", -.012, .082, .03, .05, -.025, .025, W), bx("i", -.009, .079, 0, .1, -.022, .022, W, mode="sub")])], mode="sub")]
    strike = [bx("strike", -.014, .084, .006, .03, .0325, .0338, T), bx("strike2", -.014, .084, .006, .03, -.0338, -.0325, T)]
    tray = [bx("t", -.078, .03, .0025, .031, -.0308, .0308, D), bx("in", -.0755, .0275, .005, .06, -.0285, .0285, D, mode="sub")]
    fill = [bx("bed", -.07, .026, .004, .02, -.027, .027, S_)]
    heads = []
    for i in range(8):
        z = -.0245+i*.007; dx = (i*5 % 3)*.0018
        fill.append(bx(f"m{i}", -.066+dx, .027, .019, .0255, z-.0027, z+.0027, S_, round=.2))
        heads.append(ball(f"h{i}", [-.066+dx, .0225, z], [.01, .0075, .0068], H))
    one = [rod("stick", [.004, .003, .0355], [.096, .003, .056], .0029, S_)]
    tip = [ball("head", [.004, .0038, .0355], [.011, .0076, .0076], H, rotate=[0, -12.5, 0])]
    return "Box of matches: card sleeve with striking strips, tray slid half out, one match beside it", [layer("Cardboard", "plywood", sleeve), layer("Cardboard_striker", "cardboard", strike), layer("Cardboard_tray", "cardboard", tray),
        layer("Wood_tray", "lumber", fill), layer("Wax_tray", "wax", heads), layer("Wood", "lumber", one), layer("Wax", "wax", tip)], {"mount": "surface", "parts": {"tray": part(["Cardboard_tray", "Wood_tray", "Wax_tray"], "slide", [0, .018, 0], [-1, 0, 0])}}


@piece("sewing_kit_basket")
def sewing_basket():
    # sewing basket 33 x 23 x 13 cm, lid up, reels, pincushion and a cloth over the rim
    W, D, Rm = "#b98a52", "#96693b", "#cfa468"
    def rrect(n, a, b, y, r, c):   # four straight rods, their round ends make the corners
        return grp(n, [rod("f", [-a, y, b], [a, y, b], r, c, round_=1), rod("b", [-a, y, -b], [a, y, -b], r, c, round_=1),
                       rod("l", [-a, y, -b], [-a, y, b], r, c, round_=1), rod("r", [a, y, -b], [a, y, b], r, c, round_=1)])
    body = [bx("shell", -.152, .152, 0, .12, -.102, .102, W, round=.08), bx("hollow", -.14, .14, .045, .16, -.09, .09, D, mode="sub")]
    body += [rrect("foot", .148, .098, .007, .007, D), rrect("rim", .147, .097, .12, .0095, Rm)]
    body += [rrect(f"band{i}", .1515, .1015, y, .0052, Rm) for i, y in enumerate((.033, .058, .083))]
    for x in (-.105, -.063, -.021, .021, .063, .105):
        body += [rod(f"rf{x}", [x, .008, .1015], [x, .116, .1015], .0055, D), rod(f"rb{x}", [x, .008, -.1015], [x, .116, -.1015], .0055, D)]
    for z in (-.055, 0, .055):
        body += [rod(f"rs{z}", [.1515, .008, z], [.1515, .116, z], .0055, D, mirror="x")]
    body += [ball("button", [0, .088, .108], [.022, .022, .016], D)]
    # the lid in its own frame: hinge at z = 0, it runs towards +z
    lid = [bx("plate", -.155, .155, .0, .018, .006, .214, W, round=.4),
           grp("lrim", [xr("f", -.152, .152, .009, .212, .0095, Rm, round_=1), xr("b", -.152, .152, .009, .008, .0095, Rm, round_=1), rod("s", [.152, .009, .008], [.152, .009, .212], .0095, Rm, round_=1, mirror="x")])]
    lid += [rod(f"slat{x}", [x, .018, .012], [x, .018, .21], .0055, D) for x in (-.105, -.063, -.021, .021, .063, .105)]
    lid += [bent("handle", [[-.045, .018, .11], [-.035, .048, .11], [.035, .048, .11], [.045, .018, .11]], .008, Rm, f=.022)]
    hinge = lambda l: [grp("lid", l, at=[0, .126, -.097], rotate=[-102, 0, 0])]
    strap = [bx("strap", -.016, .016, -.02, .004, .208, .222, "#9a6a3c", round=.2)]
    ends, thread = [], []
    for i, (x, z, c) in enumerate(((-.10, .045, "#8a6aa0"), (-.045, .06, "#4f93a0"), (-.085, -.035, "#c9685c"), (-.02, -.02, "#e0b04c"), (.035, .05, "#6f9a5a"))):
        ends += [cyl(f"a{i}", [x, .05, z], .026, .012, Rm), grp(f"b{i}", [cyl("e", [0, 0, 0], .026, .012, Rm, round=.2), cyl("h", [0, 0, 0], .009, .05, Rm, mode="sub")], at=[x, .122, z])]
        thread.append(cyl(f"t{i}", [x, .086, z], .022, .064, c))
    soft = [ball("cushion", [.07, .085, -.04], [.085, .09, .085], "#d98a8a"), bx("pad", .02, .13, .04, .075, -.07, .07, "#e8dcc2", round=.6)]
    K = "#dce6e0"
    cloth = [grp("cloth", [bx("top", .055, .14, .126, .134, .03, .112, K, round=.4), bx("fall", .055, .14, .035, .133, .106, .113, K, round=.4),
                           xr("roll", .058, .137, .129, .108, .006, K, round_=1),
                           rod("fold1", [.078, .126, .112], [.070, .058, .1125], .0045, K, round_=1), rod("fold2", [.11, .126, .112], [.118, .06, .1125], .0045, K, round_=1),
                           bx("hem", -.0, .20, 0, .06, .08, .14, K, rotate=[0, 0, 20], mode="sub")], blend=.006), bx("under", .07, .13, .07, .128, .02, .07, K, round=.4)]
    lining = [bx("lining", -.132, .132, -.004, .004, .028, .19, "#dccaa6", round=.3), bx("pocket", -.10, .10, -.008, .0, .045, .10, "#c9b189", round=.3)]
    return "Sewing basket 33 cm: wicker with rope-thick rim and ribs, hinged lid stands open, thread reels, pincushion and a cloth", [layer("Wicker", "wicker", body), layer("Wicker_lid", "wicker", hinge(lid)), layer("Leather_lid", "leather", hinge(strap)),
        layer("Wood", "lumber", ends), layer("Cotton", "cotton", thread+soft+cloth), layer("Cloth_lid", "cloth", hinge(lining))], {"mount": "surface", "parts": {"lid": part(["Wicker_lid", "Leather_lid", "Cloth_lid"], "hinge", [0, .126, -.097], [1, 0, 0])}}


@piece("spool_of_thread")
def spool():
    # wooden reel 4.2 x 5.2 cm, many-coloured thread, loose end on the table
    A, B = "#c99d63", "#a87c48"
    def flange(n, y0, s): return lathe(n, [0, y0, 0], [[.0195, 0], [.021, .0015], [.021, .0072], [.0195, .0088]], A)
    wood = [grp("reel", [flange("foot", 0, 1), flange("head", .0432, -1), cyl("core", [0, .026, 0], .009, .04, B),
                         cyl("hole", [0, .03, 0], .0048, .1, B, mode="sub"),
                         grp("ringcut", [cyl("o", [0, .052, 0], .0145, .0016, B), cyl("i", [0, .052, 0], .0128, .01, B, mode="sub")], mode="sub")])]
    def rr(y): return .0136+.0032*math.sin(math.pi*(y-.0085)/.035)
    thread = []
    cols = [c for c, n in (("#b9607a", 3), ("#d88a5a", 2), ("#8aa862", 2), ("#c4706a", 3), ("#58a0a0", 3), ("#d0a94e", 1), ("#8c6aa0", 2), ("#b9607a", 2), ("#58a0a0", 2)) for _ in range(n)]
    for i, c in enumerate(cols):
        y0, y1 = .0085+i*.00175, .0085+(i+1)*.00175; d = .0002 if i % 2 else 0
        thread.append(grp(f"w{i}", [lathe("l", [0, 0, 0], [[rr(y0)+d-.00025, y0], [rr((y0+y1)/2)+d, (y0+y1)/2], [rr(y1)+d-.00025, y1]], c), cyl("bore", [0, (y0+y1)/2, 0], .0085, .01, c, mode="sub")]))
    tail = [fine("tail", [spl("t", [[.0125, .023, .0108, .00055], [.022, .008, .018, .00055], [.022, .0007, .027, .00055], [.034, .0007, .022, .00055], [.042, .0007, .008, .00055]], "#b9607a")], 10)]
    return "Reel of thread 5 cm: turned wooden reel with a hole, bands of coloured thread, loose end", [layer("Wood", "lumber", wood), layer("Cotton", "cotton", thread+tail)], {"mount": "surface"}


@piece("pincushion")
def pincushion():
    # 10 cm: eight soft segments of one stuffed cushion in a gathered cup, seven pins
    A, B = "#e9dcc0", "#c97f62"
    cup = [grp("cup", [lathe("c", [0, 0, 0], [[.030, 0], [.043, .004], [.050, .015], [.048, .027], [.043, .029]], B)] +
               [rod(f"g{i}", [.038*math.cos(i*math.pi/8), -.004, .038*math.sin(i*math.pi/8)], [.054*math.cos(i*math.pi/8), .017, .054*math.sin(i*math.pi/8)], .0028, B, round_=1, mode="sub", blend=.004) for i in range(16)]),
           torus("welt", [0, .028, 0], .044, .0036, B)]
    lobes = [ball("core", [0, .032, 0], [.07, .046, .07], A)]
    for i in range(8):
        a = i*math.pi/4
        lobes.append(ball(f"l{i}", [.021*math.cos(a), .037, .021*math.sin(a)], [.050, .045, .027], A, rotate=[0, -i*45, 0], blend=.0025))
    lobes += [ball("dimple", [0, .068, 0], [.022, .016, .022], A, mode="sub", blend=.006)]
    dots = []
    for i in range(8):
        a = i*math.pi/4
        for j, el in enumerate((15, 50) if i % 2 else (33,)):
            e = math.radians(el); d = .021+.0232*math.cos(e)
            dots.append(ball(f"d{i}{j}", [d*math.cos(a), .037+.0208*math.sin(e), d*math.sin(a)], .0068, ["#d4785e", "#8fa66a", "#d6a24e"][(i+j) % 3]))
    pins, heads = [], []
    for i, (az, lean, c) in enumerate(((200, 48, "#3f8fb0"), (165, 25, "#7c55a8"), (105, 12, "#e9e2cc"), (60, 8, "#c23c36"), (335, 30, "#8a6a4a"), (10, 45, "#e2b43c"), (270, 30, "#4f9a68"))):
        a, l = math.radians(az), math.radians(lean)
        base = [.02*math.cos(a), .048, .02*math.sin(a)]
        d = [math.sin(l)*math.cos(a), math.cos(l), math.sin(l)*math.sin(a)]
        tip = [base[k]+d[k]*.046 for k in range(3)]
        pins.append(rod(f"p{i}", base, tip, .0008, "#b9bec4", round_=1))
        heads.append(ball(f"h{i}", P(*tip), .0085, c))
    return "Pincushion 10 cm: segmented stuffed top in a gathered cup, pins with coloured heads", [layer("Cloth", "cloth", cup), layer("Cotton", "cotton", lobes+dots), layer("Steel", "steel", pins), layer("Plastic", "plastic", heads)], {"mount": "surface"}


@piece("pin")
def pins():
    # sewing pins 6 cm long, stuck through a small cork
    core = [ball("cork", [0, .034, 0], [.034, .030, .034], "#b08a62")]
    rnd = random.Random(3)
    steel, heads = [], []
    cols = ["#c23c48", "#3f8fb0", "#e2b43c", "#e8e6e0", "#3f9a6e", "#d9813c"]
    n = 18
    for i in range(n):
        dy = .12 + .86*(i+.5)/n; az = i*2.39996
        h = math.sqrt(1-dy*dy); d = [h*math.cos(az), dy, h*math.sin(az)]
        o = [rnd.uniform(-.004, .004), .034, rnd.uniform(-.004, .004)]
        head = [o[k]+d[k]*.040 for k in range(3)]
        back = min(.040, (.034-.001)/dy)
        end = [o[k]-d[k]*back for k in range(3)]
        steel.append(rod(f"s{i}", end, head, .001, "#c3c8ce", round_=1))
        heads.append(ball(f"h{i}", P(*head), .0086, cols[i % 6]))
    return "Bunch of sewing pins with coloured heads stuck through a cork", [layer("Cork", "cork", core), layer("Steel", "steel", steel), layer("Plastic", "plastic", heads)], {"mount": "surface"}


@piece("knitting_needles")
def knitting():
    # ball of yarn 11 cm, two 30 cm needles with knobs stuck through it
    Y, Y2, W = "#c9b394", "#bba384", "#c48a4e"
    c, R = [0, .058, 0], .054
    yarn = [ball("core", c, 2*R, Y2)]
    for g, (rot, offs, rr, col) in enumerate((((0, 0, 8), (-.036, -.027, -.018, .022, .031, .040), R, Y), ((72, 0, -35), (-.020, -.010, .000, .010, .020), R+.0012, "#cfbb9d"), ((15, 40, 62), (-.012, -.003, .006, .015, .024), R+.0024, Y))):
        rings = []
        for i, d in enumerate(offs):
            rad_ = math.sqrt(rr*rr-d*d)
            rings.append(torus(f"r{i}", [0, d, 0], rad_-.0012, .0042, col))
        yarn.append(grp(f"wrap{g}", rings, at=c, rotate=list(rot)))
    tail = [spl("tail", [[.02, .012, .040, .0036], [.045, .0038, .062, .0036], [.075, .0038, .045, .0036], [.10, .0038, .062, .0036], [.12, .0038, .048, .0036]], Y)]
    wood = []
    for i, (mid, deg) in enumerate((([-.012, .074, .057], 43), ([.012, .060, .054], 33))):
        dx, dy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        down = (mid[1]-.0045)/dy
        tip = [mid[0]-dx*down, .0045, mid[2]]; knob = [mid[0]+dx*(.29-down), mid[1]+dy*(.29-down), mid[2]-.012]
        near = V(tip, knob, .1)
        wood += [rod(f"n{i}", near, knob, .0048, W), fine(f"pt{i}", [spl("s", [[*tip, .0007], [*near, .0048]], W)], 10), ball(f"k{i}", knob, .02, W)]
    return "Ball of yarn with two wooden knitting needles stuck through it", [layer("Wool", "wool", yarn+tail), layer("Wood", "lumber", wood, finish="polished")], {"mount": "surface"}


@piece("thimble")
def thimble():
    # brass thimble 2.6 cm high, 2.1 cm across the rim, dimpled
    B = "#b89548"
    prof = [[.0103, 0], [.0104, .0015], [.0097, .0035], [.0084, .019], [.0078, .0222], [.0062, .0247], [.0035, .0258], [.0006, .0261]]
    def r_at(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    g = [lathe("body", [0, 0, 0], prof, B), lathe("hollow", [0, 0, 0], [[.0092, -.002], [.0087, .0035], [.0073, .019], [.0060, .0225], [.0030, .0240], [.0004, .0243]], "#8a6f36", mode="sub"),
         torus("rim", [0, .0011, 0], .0099, .0011, "#c9a85a"), torus("line", [0, .0058, 0], .0095, .0006, "#c9a85a")]
    D = .0022
    for row in range(7):
        y = .0085+row*.00215
        for j in range(18):
            a = (j+.5*(row % 2))*math.pi/9; r = r_at(y)+.00055
            g.append(ball(f"d{row}_{j}", [r*math.cos(a), y, r*math.sin(a)], D, "#80652f", mode="sub"))
    for k, (r, y, n) in enumerate(((.0054, .02505, 12), (.0029, .02592, 6), (0, .0262, 1))):
        for j in range(n):
            a = j*2*math.pi/n
            g.append(ball(f"t{k}_{j}", [r*math.cos(a), y+.0004, r*math.sin(a)], D, "#80652f", mode="sub"))
    return "Brass thimble 2.6 cm: tapered and domed, rolled rim, rows of dimples, open below", [layer("Brass", "brass", g)], {"mount": "surface"}


@piece("magic_potion")
def potion():
    # round potion flask 18 cm with a cork; empty, the potion is a socket
    G = "#bfe0e6"
    flask = [shell("flask", [[.030, 0], [.040, .003], [.052, .017], [.057, .042], [.053, .068], [.041, .087], [.024, .098], [.019, .108], [.019, .142]], .0035, G, floor=.006),
             torus("lip", [0, .143, 0], .0195, .0042, G), torus("collar", [0, .128, 0], .019, .003, G)]
    cork = [lathe("cork", [0, 0, 0], [[.0142, .128], [.0162, .146], [.0195, .1465], [.0225, .172], [.0215, .175]], "#b98652"),
            ]
    return "Potion flask 18 cm: round clear glass, long neck with lip, cork stopper", [layer("Clear_glass", "clear_glass", flask), layer("Cork", "cork", cork)], {"mount": "surface", "sockets": {"drink": {"for": "potion", "at": [0, .062, 0], "size": .102}}, "parts": {"cork": part(["Cork"], "loose")}}


run(__file__)
