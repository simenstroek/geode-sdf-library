"""SH34: Indian kit part two (sh29, sh32) and three Chinese buildings. Usage: python tools/designs/sh34.py [type ...]"""
import json, math, sys
from sh32 import (ROOT, R, r4, sin, cos, M, CARVED, tags, walls, bx, disc, count, turned, sq, octa, pointed, cusped, grp, lin, rad, L, S, box, cyl, ball, almond,
                  spl, spiral, polar, dome, lotus_cap, bud, post_col, rosette, sqr, outline)
from sh29 import RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def I(p): return design("indian/architecture/" + p)
STONE = lambda hollow=False: {"material": "sandstone", "finish": ["carved"], **({"hollow": True} if hollow else {})}
def brass_pot(n, y, s, x=0, z=0):
    """A kalasha finial s high standing on y."""
    pr = [(0, 0), (.20, .001), (.22, .06), (.09, .12), (.28, .24), (.30, .32), (.22, .40), (.08, .46), (.16, .53), (.17, .58), (.07, .63), (.11, .72), (.06, .82), (.02, 1.0), (0, 1.001)]
    return grp(n, [turned("k", [(a*s, y+b*s) for a, b in pr], BRASS)], at=R([x, 0, z]))
def cross(n, y0, y1, a, c, p=.25, w=.5, rd=0):
    """Square course with a projection in the middle of each side."""
    return grp(n, [bx("sq", -a, a, y0, y1, -a, a, c, rd), bx("px", -a-p, a+p, y0, y1, -a*w, a*w, c, rd), bx("pz", -a*w, a*w, y0, y1, -a-p, a+p, c, rd)])

# ================================================================ PART 1
@I("reliefs/medallion_lotus")
def medallion_lotus():
    C, CL_, CD = "#cbb390", "#e9d9bb", "#8c7254"
    sh = [bx("slab", -.50, .50, 0, 1.0, 0, .05, CD), grp("border", [bx("o", -.50, .50, 0, 1.0, 0, .09, CL_, .02), bx("i", -.452, .452, .048, .952, -1, 1, CL_, mode="sub")]),
          grp("ring", [disc("o", 0, .5, .452, 0, .075, C), disc("i", 0, .5, .418, -.2, .2, C, mode="sub")])]
    def petal_(n, ang, r0, r1, half, z0, z1, c, cl):
        b = (r1-r0)/2; ym = (r0+r1)/2
        kids = [almond("body", R([0, ym, (z0+z1)/2]), half, b, r4(z1-z0), cl),
                almond("cup", R([0, ym-b*.04, z1]), half-.034, b-.058, .030, c, mode="sub"),
                almond("rib", R([0, ym-b*.10, z1-.018]), half*.20, b*.66, .030, cl)]
        return grp(n, [grp("p", kids, rotate=[0, 0, ang])], at=[0, .5, 0])
    for i in range(8):
        sh.append(petal_(f"a{i}", 45*i+22.5, .12, .418, .108, 0, .072, C, C))
    for i in range(8):
        sh.append(petal_(f"b{i}", 45*i, .09, .405, .122, .03, .115, C, CL_))
    for i in range(8):
        sh.append(petal_(f"c{i}", 45*i+22.5, .05, .225, .076, .08, .16, C, CL_))
    sh += [disc("heart", 0, .5, .098, .1, .175, C, round=.2),
           grp("beads", [ball("b", [0, 0, 0], [.038, .038, .034], CL_, repeat=rad(14, .085, "z"))], at=[0, .5, .175]),
           ball("boss", [0, .5, .17], [.11, .11, .08], CL_)]
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        P = lambda x, y: [r4(sx*x), r4(.5+sy*y), .058]
        ang = 45*sx*sy
        cn = [ball("leaf", P(.392, .392), [.135, .058, .046], CL_, rotate=[0, 0, ang]), ball("tip", P(.425, .425), [.075, .032, .042], CL_, rotate=[0, 0, ang])]
        for j, (dx, dy, a2) in enumerate(((.385, .325, 80), (.325, .385, 10))):
            cn.append(ball(f"l{j}", P(dx, dy), [.10, .040, .040], CL_, rotate=[0, 0, a2*sx*sy]))
        for j, pts in enumerate((((.37, .40), (.31, .43), (.25, .425), (.23, .395), (.26, .38)), ((.40, .37), (.43, .31), (.425, .25), (.395, .23), (.38, .26)))):
            cn.append(spl(f"s{j}", [(*P(x, y), .014) for x, y in pts], CL_))
        sh.append(grp(f"corner{k}", cn))
    about = ("Mass: a square sandstone panel 1 m, back flat on z 0, with a raised border and ring. A lotus in three clear tiers of eight pointed, cupped petals with midribs, stepping forward to a beaded boss; the same leaf scroll in all four corners.")
    return about, tags("medallion", ["lotus medallion", "carved rosette", "lotus relief", "wall ornament", "flower panel"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .7)]

@I("entablature/frieze_flowers")
def frieze_flowers():
    W, H, Y = .75, .66, .33
    G = "#6e332c"
    sh = [bx("slab", -W, W, 0, H, 0, .05, G), bx("bot", -W, W, 0, .075, 0, .14, RED), bx("bot_l", -W, W, .07, .105, 0, .125, RED_L),
          bx("top_l", -W, W, .555, .59, 0, .125, RED_L), bx("top", -W, W, .585, H, 0, .14, RED)]
    def wave(n, s, z, x0, x1):
        pts = []
        for i in range(17):
            x = x0+(x1-x0)*i/16
            pts.append((x, Y-s*.190*cos(360*(x+.375)/1.5*1.0*1), z, .022))
        return spl(n, pts, RED_L)
    # two S stems weaving round the flowers: they cross midway between them
    carve = []
    for s, z in ((1, .082), (-1, .092)):
        carve.append(spl(f"st{s}", [(x, Y+s*.195*cos(180*(x+.375)/.75), z, .022) for x in [-W+i*W/18 for i in range(37)]], RED_L))
    for k, fx in enumerate((-.375, .375)):
        kids = []
        for i in range(6):
            kids.append(grp(f"p{i}", [grp("t", [almond("o", [0, .092, .085], .056, .088, .08, RED_L), almond("in", [0, .095, .125], .032, .060, .05, RED_D, mode="sub"), almond("rib", [0, .085, .10], .012, .05, .025, RED_L)], rotate=[0, 0, 60*i])]))
        for i in range(6):
            kids.append(grp(f"s{i}", [ball("s", [0, .135, .065], [.05, .07, .05], RED)], rotate=[0, 0, 60*i+30]))
        kids += [disc("eye_o", 0, 0, .052, .06, .14, RED, round=.3), ball("eye", [0, 0, .14], [.062, .062, .044], RED_L)]
        sh.append(grp(f"fl{k}", kids, at=[fx, Y, 0]))
    for j, cx_ in enumerate((-.75, 0, .75)):
        k = []
        for s in (1, -1):
            for d in (1, -1):
                k.append(spl(f"c{s}{d}", [(x, y, .085, .017) for x, y in spiral(d*.092, Y+s*.135, .047, 90+90*d, -d*s, 1.25, .014)], RED_L))
                k.append(ball(f"e{s}{d}", [d*.092, r4(Y+s*.135), .085], [.038, .038, .04], RED_L))
            k.append(almond(f"bud{s}", [0, r4(Y+s*.075), .105], .033, .08, .05, RED_L))
            for d in (1, -1):
                k.append(ball(f"w{s}{d}", [d*.052, r4(Y+s*.038), .092], [.095, .038, .045], RED_L, rotate=[0, 0, 35*s*d]))
        k.append(disc("tie", 0, Y, .04, .07, .13, RED, round=.3))
        carve.append(grp(f"knot{j}", k, at=[cx_, 0, 0]))
    sh.append(grp("carving", carve+[bx("clip", -W, W, .09, .57, -1, 1, RED_L, mode="intersect")]))
    about = ("Mass: a red sandstone frieze 1.5 m long, .66 high, back flat on z 0, between two proud mouldings. Deep relief on a dark ground: two large six-petal flowers .75 m apart, two S stems weaving round them and crossing between, leaf buds and curls at each crossing (half knots at both ends). Ends flat at x +-.75: repeats at 1.5 m.")
    return about, tags("frieze", ["flower frieze", "scroll frieze", "carved band", "floral border", "stone frieze"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@I("floors/floor_star_marble")
def floor_star_marble():
    J, TAN, W, W2 = "#77603f", "#b4926a", MAR_L, "#ddd3c0"
    A, B, D = .42, .955, .49              # inner grid, outer grid, half diagonal of the four large squares
    dia = [(0, B), (B, 0), (0, -B), (-B, 0)]
    def dsq(n, x, y, grow, z0, z1, c, **k): return sqr(n, x, y, (D+grow)/math.sqrt(2), z0, z1, c, True, **k)
    tan = []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        for j, swap in enumerate((False, True)):
            def q(x0, x1, z0, z1, sx=sx, sz=sz, swap=swap):
                xs, zs = sorted((sx*x0, sx*x1)), sorted((sz*z0, sz*z1))
                if swap: xs, zs = zs, xs
                return bx("t", xs[0], xs[1], 0, .106, zs[0], zs[1], TAN)
            c = (0, sz*B) if not swap else (sz*B, 0)
            tan.append(grp(f"tri{i}{j}", [q(.012, A-.012, A+.012, B), dsq("cut", c[0], c[1], .015, -.1, .5, TAN, mode="sub")]))
    white = [bx("slab", -1.5, 1.5, 0, .10, -1.5, 1.5, W)]
    white += [bx(f"corner{i}", sx*(B+1.5)/2-.2725, sx*(B+1.5)/2+.2725, .05, .1012, sz*(B+1.5)/2-.2725, sz*(B+1.5)/2+.2725, W2) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    lines = [box("gx", [A, .1, 0], [.026, .05, 3.2], J, mirror="x"), box("gx2", [B, .1, 0], [.026, .05, 3.2], J, mirror="x"),
             box("gz", [0, .1, A], [3.2, .05, .026], J, mirror="z"), box("gz2", [0, .1, B], [3.2, .05, .026], J, mirror="z")]
    lines += [dsq(f"clear{i}", x, y, 0, -.1, .5, J, mode="sub") for i, (x, y) in enumerate(dia)]
    lines += [outline(f"o{i}", x, y, D/math.sqrt(2), .013, J, True) for i, (x, y) in enumerate(dia)]
    lines += [grp("star", [grp("o", [sqr("a", 0, 0, .313, .06, .3, J), sqr("b", 0, 0, .44/math.sqrt(2), .06, .3, J, True)]),
                           grp("i", [sqr("a", 0, 0, .287, 0, .4, J), sqr("b", 0, 0, .405/math.sqrt(2), 0, .4, J, True)], mode="sub")])]
    lines += [box("ex", [1.5, .1, 0], [.026, .05, 3.2], J, mirror="x"), box("ez", [0, .1, 1.5], [3.2, .05, .026], J, mirror="z")]
    white.append(grp("joints", lines, mode="sub"))
    about = ("Mass: a square floor tile 3 x 3 m, .1 thick. White marble cut by dark joints: a grid at +-.42 and +-.955, four large squares set on their points at the middle of each side, a clean eight point star in the middle, and eight buff stone triangles round it as the star's points. Same pattern at all four edges: repeats at 3 m both ways.")
    return about, tags("floor", ["marble floor", "star floor", "tiled floor", "inlaid floor", "palace floor"], "ground", {"Marble": M("marble"), "Stone": M("sandstone")}, setting=["palace", "temple"]), [L("Marble", white, .35), L("Stone", tan, .5)]

@I("buildings/temple_stepped")
def temple_stepped():
    C, CL_, CD, V = BUFF, BUFF_L, BUFF_D, "#4a3728"
    sh = [cross("p0", 0, .35, 4.5, CD), cross("p1", .34, .62, 4.3, C), cross("p2", .61, .80, 4.42, CL_), cross("p3", .79, 1.05, 4.15, CD), cross("p4", 1.04, 1.22, 4.3, CL_),
          cross("body", 1.2, 4.6, 3.75, C, .4), cross("b0", 1.2, 1.55, 3.92, CL_, .4), cross("b1", 3.55, 3.75, 3.92, CL_, .4),
          cross("e0", 4.55, 4.75, 4.0, CD, .4), cross("e1", 4.74, 4.98, 4.35, CL_, .4), cross("e2", 4.97, 5.15, 4.05, C, .4), cross("e3", 5.14, 5.32, 4.2, CL_, .4)]
    pil = [bx("p", -.13, .13, 1.5, 4.6, 3.65, 3.90, CL_), bx("cap", -.19, .19, 3.9, 4.15, 3.65, 3.96, C)]
    face = [grp(f"pl{i}", pil, at=[x, 0, 0]) for i, x in enumerate((2.35, 3.45))]
    face += [pointed("niche", .28, 2.75, .45, 1.95, .5, V, x=2.9, z=3.8, mode="add"), bx("nh", 2.45, 3.35, 3.22, 3.4, 3.6, 3.95, CL_), bx("ns", 2.5, 3.3, 1.8, 1.96, 3.6, 3.95, CL_)]
    sh.append(grp("front_back", [grp("half", face, mirror="x")], mirror="z"))
    sh.append(grp("sides", [grp("half", [grp("t", face, rotate=[0, 90, 0])], mirror="z")], mirror="x"))
    def turret(n, x, y, z, s):
        return grp(n, [bx("b", -s/2, s/2, 0, s*.55, -s/2, s/2, C), bx("l", -s*.6, s*.6, s*.5, s*.68, -s*.6, s*.6, CL_),
                       ball("a", [0, r4(s*.90), 0], R([s*.95, s*.55, s*.95]), C), ball("t", [0, r4(s*1.18), 0], R([s*.36, s*.42, s*.36]), CL_)], at=R([x, y, z]))
    y = 5.3; n = 8
    hs = [1.0, .97, .93, .89, .85, .81, .77, .73]
    for i in range(n):
        h = hs[i]; t = i/(n-1); a = 3.55-2.1*t**1.35
        sh += [cross(f"t{i}", y, y+h, a-.22, C, .25, .46), cross(f"tg{i}", y+h*.30, y+h*.45, a-.14, CL_, .25, .46), cross(f"tl{i}", y+h*.76, y+h+.02, a, CL_, .28, .46)]
        s = .78-.30*t
        corner = [turret("c", a-.33, y, a-.33, s)]
        mids = [turret("mx", a*.57, y, a-.20, s*.72)]
        sh.append(grp(f"tu{i}", corner+[grp("m", mids+[turret("my", a-.20, y, a*.57, s*.72)])], mirror="xz"))
        y += h-.01
    top = y
    sh += [cross("cr", top, top+.3, 1.25, CD, .15), turned("neck", [(0, top+.28), (1.0, top+.29), (.9, top+.75), (0, top+.76)], C)]
    am = [ball("a", [0, top+1.2, 0], [3.0, 1.15, 3.0], CL_), box("flat", [0, top+1.2, 0], [4, 1.0, 4], CL_, mode="intersect")]
    am.append(cyl("flute", [0, top+1.2, 0], .11, 1.6, CD, mode="sub", repeat=rad(28, 1.52)))
    sh += [grp("amalaka", am), turned("cap", [(0, top+1.65), (.85, top+1.66), (.9, top+1.82), (.55, top+2.0), (.35, top+2.05), (0, top+2.06)], C)]
    # front spire bay: two niches with their own little roofs
    zf = lambda a: a
    for i, (yy, z, w) in enumerate(((5.35, 3.95, 1.05), (7.55, 3.25, .80))):
        sh.append(grp(f"bay{i}", [bx("w", -w, w, yy, yy+1.55, z-1.0, z, C), bx("ledge", -w-.12, w+.12, yy, yy+.18, z-1.0, z+.14, CL_),
                                  bx("r0", -w-.15, w+.15, yy+1.5, yy+1.7, z-1.0, z+.18, CL_), bx("r1", -w*.75, w*.75, yy+1.69, yy+1.95, z-1.0, z+.05, C),
                                  bx("r2", -w*.45, w*.45, yy+1.94, yy+2.18, z-1.0, z, CL_), ball("knob", R([0, yy+2.28, z-.2]), [.45, .35, .45], C),
                                  pointed("hole", w*.40, yy+.85, w*.62, yy+.25, .8, V, z=z, mode="sub")]))
    # porch and door
    porch = [bx("base", -1.75, 1.75, 0, 1.2, 3.6, 5.0, C), bx("base_m", -1.85, 1.85, .34, .55, 3.6, 5.1, CL_), bx("base_t", -1.85, 1.85, 1.04, 1.22, 3.6, 5.1, CL_),
             bx("walls", -1.45, 1.45, 1.2, 4.0, 3.6, 4.85, C), bx("frame", -.95, .95, 1.2, 3.65, 4.6, 4.98, CL_),
             grp("cols", [bx("c", 1.15, 1.42, 1.2, 3.95, 4.75, 5.0, CL_), bx("cc", 1.08, 1.49, 3.55, 3.8, 4.7, 5.05, C)], mirror="x"),
             bx("lintel", -1.65, 1.65, 3.95, 4.2, 3.6, 5.12, CL_), bx("r1", -1.35, 1.35, 4.19, 4.5, 3.6, 4.9, C), bx("r2", -1.0, 1.0, 4.49, 4.75, 3.6, 4.75, CL_),
             bx("door", -.65, .65, 1.2, 3.35, 4.0, 5.3, V, mode="sub")]
    sh.append(grp("porch", porch))
    sh.append(grp("steps", [bx(f"s{i}", -1.0, 1.0, 0, 1.2-.24*(i+1), 4.9, 5.25+.32*i, CD if i % 2 else C) for i in range(4)]))
    brass = [brass_pot("kalash", top+2.0, 1.6)]
    about = ("Mass: a sandstone temple 10 m square and about 16 m high: a moulded plinth, a shrine block with projecting middles, pilasters and niches, a deep cornice, a tower of eight diminishing storeys each with its mouldings and little turrets, a fluted amalaka and a brass kalasha. Front: a porch with a door recess and steps, two niched bays up the tower. Doorway open, bare.")
    return about, tags("temple", ["stepped temple", "hindu temple", "shikhara", "temple tower", "shrine"], "ground", {"Stone": STONE(True), "Brass": {"material": "brass", "hollow": True}}, setting=["temple"]), [L("Stone", sh, .8), L("Brass", brass, .25, 1)]

@I("buildings/minaret")
def minaret():
    C, CL_, CD, V = "#bd8a6c", "#d3a888", "#9a6b52", "#43302a"
    k = cos(22.5)
    def oc(n, y0, y1, r, c, **kw): return octa(n, y0, y1, r, c, **kw)
    def taper(n, y0, y1, r0, r1, c):
        h = y1-y0
        return grp(n, [S("polygon", "o", [0, 0, 0], R([2*r0, h, 2*r0]), c, points=8, cone=r4(1-r1/r0))], at=R([0, (y0+y1)/2, 0]), rotate=[0, 22.5, 0])
    sh = [oc("s0", 0, .4, 2.9, CD), oc("s1", .39, .75, 2.65, C), oc("s2", .74, 1.0, 2.75, CL_)]
    stages = [(1.0, 6.4, 2.35, 2.05), (7.45, 11.6, 1.98, 1.75), (12.65, 16.0, 1.68, 1.5)]
    wins = []
    for i, (y0, y1, r0, r1) in enumerate(stages):
        sh.append(taper(f"shaft{i}", y0, y1, r0, r1, C))
        ym = (y0+y1)/2; rm = (r0+r1)/2
        sh.append(oc(f"band{i}", ym+.55, ym+.75, rm+.10, CL_))
        sh.append(oc(f"foot{i}", y0, y0+.3, r0+.12, CL_))
        # balcony: corbel rings, little brackets, floor, parapet
        yb = y1
        sh += [oc(f"c0_{i}", yb-.35, yb-.1, r1+.14, CD), oc(f"c1_{i}", yb-.11, yb+.14, r1+.36, C), oc(f"floor{i}", yb+.13, yb+.34, r1+.75, CL_)]
        sh.append(grp(f"br{i}", [box("b", [0, yb-.05, 0], [.22, .42, .42], CL_, repeat=rad(16, r1+.42))]))
        par = [oc("o", yb+.33, yb+1.05, r1+.70, C), oc("in", yb+.2, yb+1.3, r1+.48, C, mode="sub"),
               box("slot", [0, yb+.66, 0], [.22, .40, .5], V, mode="sub", repeat=rad(24, (r1+.6)*k))]
        sh += [grp(f"par{i}", par), grp(f"rail{i}", [oc("o", yb+1.03, yb+1.15, r1+.76, CL_), oc("in", yb+.9, yb+1.3, r1+.44, CL_, mode="sub")])]
        wy = y0+1.35 if i else 4.0
        for j, ang in enumerate((0, 90, 180, 270)):
            ap = (r0+(r1-r0)*(wy-y0)/(y1-y0))*k
            wins.append(grp(f"w{i}{j}", [grp("t", [pointed("f", .30, wy+.55, .46, wy-.15, .16, CL_, z=ap-.01), pointed("h", .20, wy+.52, .32, wy, .5, V, z=ap+.02, mode="sub")])], rotate=[0, ang, 0]))
    sh += wins
    ap = 2.29*k
    sh.append(grp("door", [bx("fr", -.85, .85, 1.0, 3.35, ap-.5, ap+.22, CL_), bx("lin", -1.0, 1.0, 3.3, 3.55, ap-.5, ap+.34, C),
                           pointed("hole", .52, 2.45, .65, 1.0, 1.2, V, z=ap+.2, mode="sub")]))
    sh.append(grp("steps", [bx("a", -.85, .85, 0, .72, 2.0, 2.85, C), bx("b", -.85, .85, 0, .36, 2.0, 3.15, CD)]))
    # kiosk on the top balcony floor
    y = 16.3
    kio = [oc("drum", y, y+2.3, 1.35, C), pointed("ax", .34, y+1.4, .50, y+.35, 3.2, V, mode="sub"),
           grp("az", [pointed("p", .34, y+1.4, .50, y+.35, 3.2, V)], rotate=[0, 90, 0], mode="sub"),
           grp("ad", [pointed("p", .30, y+1.4, .45, y+.35, 3.2, V)], rotate=[0, 45, 0], mode="sub"),
           grp("ad2", [pointed("p", .30, y+1.4, .45, y+.35, 3.2, V)], rotate=[0, -45, 0], mode="sub")]
    sh += [grp("kiosk", kio), oc("k_cap", y+2.2, y+2.42, 1.48, CL_), oc("eave", y+2.4, y+2.55, 1.95, CL_), oc("eave2", y+2.53, y+2.68, 1.65, C), oc("neck", y+2.66, y+3.0, 1.30, C),
           dome("dome", y+2.98, 1.75, 1.45, 16, CL_, C, mid=.36), lotus_cap("cap", y+4.63, .55, .2, 12, C, CL_)]
    brass = [brass_pot("kalash", y+4.75, 1.15)]
    about = ("Mass: an eight sided sandstone minaret about 22 m high: a stepped base with a door, three tapering storeys with pointed windows, each ending in a corbelled balcony with a slotted parapet, then an open eight arched kiosk with an eave, a ribbed dome and a brass finial.")
    return about, tags("minaret", ["tower", "mosque tower", "minar", "watch tower", "mughal minaret"], "ground", {"Stone": STONE(True), "Brass": {"material": "brass", "hollow": True}}, setting=["palace", "town"]), [L("Stone", sh, .8), L("Brass", brass, .25, 1)]

@I("monuments/lamp_tower")
def lamp_tower():
    C, CL_, CD = "#b98f70", "#cfa988", "#96705a"
    k = cos(22.5)
    def oc(n, y0, y1, r, c, **kw): return octa(n, y0, y1, r, c, **kw)
    sh = [oc("b0", 0, .25, 1.75, CD), oc("b1", .24, .42, 1.62, CL_), oc("die", .41, 1.0, 1.45, C), oc("b2", .99, 1.14, 1.60, CL_), oc("b3", 1.13, 1.32, 1.45, C),
          oc("b4", 1.31, 1.45, 1.22, CL_), oc("die2", 1.44, 1.9, .95, C), oc("b5", 1.89, 2.05, 1.08, CL_)]
    sh.append(grp("shaft", [S("polygon", "o", [0, 0, 0], [1.60, 5.4, 1.60], C, points=8, cone=.38)], at=[0, 4.7, 0], rotate=[0, 22.5, 0]))
    sk = {}
    ys = [2.75, 3.75, 4.72, 5.65, 6.55]
    for i, y in enumerate(ys):
        r = .80*(1-.38*(y-2.0)/5.4)
        sh += [oc(f"u{i}", y-.26, y-.08, r+.09, CD), oc(f"r{i}", y-.09, y+.06, r+.22, CL_)]
        rr = r+.48
        sh.append(grp(f"arms{i}", [box("a", [0, y-.05, 0], [.14, .14, .42], C, repeat=rad(8, r+.26))]))
        sh.append(grp(f"cups{i}", [turned("c", [(0, y-.12), (.07, y-.11), (.15, y+.03), (.165, y+.14), (0, y+.141)], CL_)], repeat=rad(8, rr)))
        sh[-1] = grp(f"cups{i}", [grp(f"q{i}", [turned("c", [(0, y-.12), (.07, y-.11), (.15, y+.03), (.165, y+.14), (0, y+.141)], CL_), cyl("h", [0, r4(y+.15), 0], .11, .08, CD, mode="sub")], at=R(polar(rr, 45*j, 0))) for j in range(4)], mirror=None) if False else None
        sh.pop()
        cups = []
        for j in range(8):
            x, _, z = polar(rr, 45*j, 0)
            cups.append(grp(f"q{j}", [turned("c", [(0, y-.13), (.07, y-.12), (.15, y+.02), (.17, y+.14), (0, y+.141)], CL_), cyl("h", [0, r4(y+.15), 0], .11, .1, CD, mode="sub")], at=R([x, 0, z])))
            sk[f"flame_{i*8+j+1}"] = {"for": "fire", "at": R([x, y+.10, z]), "size": .08}
        sh.append(grp(f"cups{i}", cups))
    sh += [oc("top0", 7.36, 7.52, .66, CL_), oc("top1", 7.50, 7.66, .80, C), turned("neck", [(0, 7.64), (.40, 7.65), (.38, 7.80), (0, 7.81)], C),
           turned("bell", [(0, 7.79), (.55, 7.80), (.56, 7.90), (.42, 7.98), (.44, 8.15), (.38, 8.35), (.24, 8.47), (.14, 8.50), (.14, 8.56), (.30, 8.60), (.30, 8.68), (.12, 8.73), (.20, 8.85), (.10, 8.95), (.05, 9.10), (0, 9.15)], CL_)]
    about = ("Mass: a stone lamp tower 9 m high: a two stepped eight sided moulded base, a tapering eight sided shaft with five rings of eight stone lamp cups on brackets, a cap, a bell dome and a pointed finial. Cups empty; a flame socket in each.")
    return about, tags("lamp_tower", ["deepa stambha", "stone lamp post", "temple lamp", "lamp pillar", "light tower"], "ground", {"Stone": STONE()}, setting=["temple"], sockets=sk), [L("Stone", sh, .8)]

@I("gates/torana_gate")
def torana_gate():
    C, CL_, CD = "#c4a27c", "#d8ba94", "#8f7254"
    X = 1.95
    post = [bx("foot", -.55, .55, 0, .28, -.55, .55, CD), bx("foot2", -.45, .45, .27, .55, -.45, .45, CL_), bx("shaft", -.30, .30, .54, 6.95, -.30, .30, C),
            bx("band0", -.36, .36, 1.5, 1.66, -.36, .36, CL_), bx("band1", -.36, .36, 3.55, 3.70, -.36, .36, CL_),
            bx("sink", -.19, .19, 1.9, 3.3, .24, .5, CD, mode="sub", mirror="z"),
            grp("fl", [rosette("r", 0, 2.25, .25, .15, CL_, CD), rosette("r2", 0, 2.95, .25, .15, CL_, CD)]),
            bx("cap0", -.40, .40, 3.95, 4.12, -.40, .40, CL_), ball("bell", [0, 3.90, 0], [.74, .42, .74], C),
            bx("cap1", -.48, .48, 4.11, 4.40, -.40, .40, C)]
    sh = [grp("posts", [grp("p", post, at=[X, 0, 0])], mirror="x")]
    for i, y in enumerate((4.55, 5.55, 6.55)):
        Ra = 22.0; rise = 3.3**2/(2*Ra)
        def arc(n, t, d, lift, c):
            return grp(n, [cyl("o", [0, r4(y+lift+t/2+rise-Ra), 0], r4(Ra), d, c, axis="z"), cyl("i", [0, r4(y+lift+t/2+rise-Ra), 0], r4(Ra-t), r4(d+.2), c, axis="z", mode="sub"),
                           bx("clip", -3.15, 3.15, y-1, y+2, -1, 1, c, mode="intersect")])
        sh += [arc(f"beam{i}", .40, .42, 0, C), arc(f"lip{i}a", .09, .52, .165, CL_), arc(f"lip{i}b", .09, .52, -.165, CL_)]
        yend = y
        sc = [disc("o", 3.20, yend, .34, -.23, .23, CL_), grp("ring", [disc("a", 3.20, yend, .23, .18, .4, CD), disc("b", 3.20, yend, .15, 0, .5, CD, mode="sub")], mode="sub", mirror="z"),
              disc("eye", 3.20, yend, .075, -.27, .27, C, round=.3)]
        sh.append(grp(f"scroll{i}", sc, mirror="x"))
        sh.append(grp(f"rosettes{i}", [rosette(f"r{j}", x, y+rise*(1-(x/3.3)**2), .23, .12, CL_, CD) for j, x in enumerate((.45, 1.15))]+[rosette("r3", 2.55, y+rise*(1-(2.55/3.3)**2), .23, .12, CL_, CD)], mirror="x"))
    for i, y in enumerate((4.55, 5.55)):
        blk = []
        for x in (.55, 1.30):
            yy = y+(3.3**2-x*x)/44
            blk += [bx(f"b{x}", x-.11, x+.11, yy+.18, yy+.84, -.13, .13, C), bx(f"c{x}", x-.16, x+.16, yy+.45, yy+.56, -.17, .17, CL_)]
        sh.append(grp(f"blocks{i}", blk, mirror="x"))
        sh.append(grp(f"over{i}", [bx("b", X-.33, X+.33, y+.16, y+.90, -.26, .26, C), rosette("r", X, y+.52, .27, .17, CL_, CD)], mirror="x"))
    sh.append(grp("brackets", [spl("br", [(2.20, 3.45, 0, .12), (2.48, 3.75, 0, .13), (2.75, 3.95, 0, .14), (2.82, 4.30, 0, .14), (2.85, 4.55, 0, .12)], CL_), ball("h", [2.28, 3.40, 0], [.34, .34, .3], C)], mirror="x"))
    # the wheel of the law on top, between two points
    yw = 7.68
    wheel = [grp("rim", [disc("o", 0, yw, .58, -.11, .11, CL_), disc("i", 0, yw, .43, -1, 1, CL_, mode="sub")]), disc("hub", 0, yw, .15, -.15, .15, C, round=.2),
             grp("spokes", [bx(f"s{i}", -.035, .035, -.47, .47, -.07, .07, C) if False else grp(f"s{i}", [box("s", [0, 0, 0], [.08, .94, .12], C)], rotate=[0, 0, 22.5*i]) for i in range(8)], at=[0, yw, 0]),
             bx("seat", -.45, .45, 6.95, 7.16, -.24, .24, C)]
    sh += [grp("wheel", wheel)]
    sh.append(grp("points", [bx("base", X-.33, X+.33, 6.7, 7.05, -.28, .28, C), almond("leaf", [X, 7.5, 0], .28, .52, .2, CL_), disc("n", X, 7.45, .12, -.14, .14, C, round=.3)], mirror="x"))
    about = ("Mass: a sandstone gateway 7 m wide and 8.3 m high: two square carved posts on stepped feet with bell capitals, three upward bowed beams running past the posts and ending in carved scrolls, short uprights between them, curved brackets and a wheel with two leaf points on top. Freestanding.")
    return about, tags("gate", ["torana", "stupa gate", "carved gateway", "buddhist gate", "ceremonial arch"], "ground", {"Stone": STONE()}, setting=["temple"]), [L("Stone", sh, .8)]

def chajja(n, y, hx, hz, out, drop, t, c, cl):
    """A four sided sloping eave: a truncated pyramid with a thin lip."""
    X, Z = hx+out, hz+out
    return grp(n, [box("slope", [0, r4(y+drop/2), 0], R([2*X, drop, 2*Z]), c, cone=r4(out/max(X, Z))), bx("lip", -X-.04, X+.04, y-t, y+.02, -Z-.04, Z+.04, cl)])

@I("buildings/pavilion_bangla")
def pavilion_bangla():
    C, CL_, CD = "#b87560", "#cf9078", "#8f584a"
    DM, DL = "#d8bd97", "#e9d5b2"
    sh = [bx("p0", -4.0, 4.0, 0, .22, -2.35, 2.35, CD), bx("p1", -3.85, 3.85, .21, .44, -2.2, 2.2, C), bx("p2", -3.95, 3.95, .43, .58, -2.3, 2.3, CL_)]
    cols = [grp("front", [post_col(f"c{i}", x, .57, 3.0, 1.85, .15, C, CL_) for i, x in enumerate((1.15, 3.45))], mirror="x"),
            grp("back", [post_col(f"c{i}", x, .57, 3.0, -1.85, .15, C, CL_) for i, x in enumerate((1.15, 3.45))], mirror="x"),
            grp("mid", [post_col("c", 3.45, .57, 3.0, 0, .15, C, CL_)], mirror="x")]
    sh += cols
    def bay(n, a, x, z, ry=0):
        w = a+.29
        return grp(n, [grp("t", [bx("s", -w, w, 2.35, 3.45, -.11, .11, C), cusped("cut", a, 2.45, a+.04, 1.0, 3, .5, CD, mode="sub"),
                                 bx("imp", -w, w, 3.34, 3.44, -.15, .15, CL_)], rotate=[0, ry, 0])], at=R([x, 0, z]))
    sh += [grp("af", [bay("mid", .86, 0, 1.85)], mirror="z"), grp("as", [bay("s", .86, 2.3, 1.85), bay("s2", .86, -2.3, 1.85), bay("s3", .86, 2.3, -1.85), bay("s4", .86, -2.3, -1.85)]),
           grp("ae", [bay("e", .64, 3.45, .92, 90), bay("e2", .64, 3.45, -.92, 90)], mirror="x")]
    sh += [bx("beam", -3.65, 3.65, 3.40, 3.70, -2.05, 2.05, CL_), bx("hollow", -3.3, 3.3, 3.2, 3.55, -1.7, 1.7, CD, mode="sub"),
           chajja("eave", 3.70, 3.65, 2.05, .95, .45, .09, C, CL_),
           bx("att0", -3.60, 3.60, 4.05, 4.45, -2.0, 2.0, C), bx("att1", -3.72, 3.72, 4.42, 4.58, -2.12, 2.12, CL_)]
    def ell(n, a, b, d, y, c, **k): return ball(n, [0, y, 0], R([2*a, 2*b, 2*d]), c, **k)
    def arch(n, a, b, hz, y, c, extra=()):
        return grp(n, [ell("e", a, b, hz*3.0, y, c), box("clip", [0, y+2.0, 0], [2*a+1, 4.0, 2*hz], c, mode="intersect"), *extra])
    y = 4.3
    sh += [arch("gable", 3.05, 1.55, 1.85, y, C), arch("arch_rim", 3.12, 1.68, 1.97, y, CL_, [ell("in", 2.75, 1.30, 4, y, CL_, mode="sub")])]
    roof = [grp("shell", [ell("o", 3.30, 2.42, 3.0, y, DM), ell("i", 3.05, 1.60, 9, y, DM, mode="sub"), box("clip", [0, y+2.0, 0], [8, 4.0, 3.4], DM, mode="intersect")]),
            grp("band", [ell("o", 3.34, 2.02, 3.04, y, DL), ell("i", 3.05, 1.75, 9, y, DL, mode="sub"), box("clip", [0, y+2.0, 0], [8, 4.0, 3.55], DL, mode="intersect")]),
            grp("ribs", [box("r", [0, y+1.5, 0], [.05, 3.2, 4], DL, mirror="x")]) if False else grp("teeth", [ball("t", [0, 0, 0], [.14, .14, .14], DL, repeat=rad(1, 0))], at=[0, -9, 0])]
    roof = roof[:2]
    sh += roof
    beads = []
    for i in range(11):
        x = -2.0+.4*i
        yy = y-.08+2.02*math.sqrt(max(0, 1-(x/3.34)**2-(1.76/3.04)**2))
        beads.append(ball(f"b{i}", R([x, yy, 1.75]), [.17, .17, .14], C))
    sh.append(grp("beads", beads, mirror="z"))
    for i, x in enumerate((-3.3, 3.3)):
        sh += [grp(f"tur{i}", [turned("drum", [(0, 4.55), (.50, 4.56), (.50, 4.95), (.60, 5.0), (.60, 5.10), (0, 5.11)], CL_),
                               turned("d", [(0, 5.09), (.48, 5.10), (.56, 5.35), (.50, 5.62), (.33, 5.83), (.12, 5.95), (.07, 6.08), (0, 6.09)], DM)], at=[x, 0, 0])]
    brass = [brass_pot("f0", y+2.36, 1.05), brass_pot("f1", y+1.90, .85, x=1.65), brass_pot("f2", y+1.90, .85, x=-1.65),
             brass_pot("t0", 6.02, .6, x=3.3), brass_pot("t1", 6.02, .6, x=-3.3)]
    about = ("Mass: an open sandstone pavilion 9 x 6 m: a three course plinth, ten columns with cusped arches, a deep sloping eave on all sides, a low attic and a bowed Bengal roof with a moulded arched front, two small domed turrets at its ends and brass finials. Bare inside.")
    return about, tags("pavilion", ["bangla pavilion", "curved roof pavilion", "kiosk", "baradari", "garden pavilion"], "ground", {"Stone": STONE(True), "Brass": {"material": "brass", "hollow": True}}, setting=["palace", "temple"]), [L("Stone", sh, .75), L("Brass", brass, .25, 1)]

@I("town/arcade_marble")
def arcade_marble():
    C, CL_, CD = MAR, MAR_L, "#b4ab9b"
    W = 1.75; zf = .9
    sh = [bx("p0", -W, W, 0, .16, -1.25, 1.35, CD), bx("p1", -W, W, .15, .30, -1.2, 1.25, C), bx("p2", -W, W, .29, .38, -1.22, 1.28, CL_),
          bx("back", -W, W, .37, 3.9, -1.2, -.9, C),
          cusped("blind", 1.05, 2.25, 1.15, .6, 4, .2, CD, z=-.87, mode="sub"),
          grp("brim", [cusped("o", 1.15, 2.25, 1.27, .5, 4, .06, CL_, z=-.89), cusped("i", 1.05, 2.25, 1.15, .3, 4, .5, CL_, z=-.89, mode="sub")])]
    a = 1.30
    screen = [bx("s", -W, W, 2.35, 3.9, zf-.16, zf+.14, C), cusped("cut", a, 2.40, 1.38, 2.0, 5, .8, CD, z=zf, mode="sub"),
              grp("rim", [cusped("o", a+.06, 2.40, 1.45, 2.0, 5, .06, CL_, z=zf+.14), cusped("i", a, 2.40, 1.38, 1.9, 5, .6, CL_, z=zf+.14, mode="sub"), bx("cl", -a+.02, a-.02, 2.35, 3.9, -2, 2, CL_, mode="intersect")]),
              grp("frame", [bx("o", -W+.10, W-.10, 2.35, 3.80, zf+.12, zf+.18, CL_), bx("i", -W+.16, W-.16, 2.2, 3.74, 0, 2, CL_, mode="sub")])]
    sh.append(grp("screen", screen))
    col = [bx("base", -.24, .24, .37, .62, -.24, .24, CL_), bx("base2", -.19, .19, .61, .78, -.19, .19, C),
           turned("shaft", [(0, .77), (.17, .775), (.13, .86), (.115, 2.0), (.16, 2.06), (.12, 2.12), (.14, 2.2), (.22, 2.30), (0, 2.301)], C),
           bx("cap", -.23, .23, 2.28, 2.40, -.21, .21, CL_)]
    sh.append(grp("cols", [grp("c", col, at=[W, 0, zf]), bx("cl", 0, W, -1, 5, -3, 3, C, mode="intersect")], mirror="x"))
    sh += [bx("beam", -W, W, 3.86, 4.06, -1.2, 1.12, CL_),
           grp("eave", [bx("s", -W, W, -.045, .045, 0, .72, CL_), bx("lip", -W, W, -.09, .02, .68, .75, C)], at=[0, 4.14, 1.0], rotate=[16, 0, 0]),
           bx("roof", -W, W, 4.0, 4.22, -1.25, 1.05, C),
           grp("corb", [bx("a", -.06, .06, 3.82, 4.08, 1.0, 1.28, C), bx("b", -.05, .05, 3.98, 4.08, 1.0, 1.5, C)], repeat=lin(7, 1, 1, .5, 0, 0)),
           bx("par_base", -W, W, 4.21, 4.33, .78, 1.08, CL_)]
    par = [bx("w", -W, W, 4.32, 4.76, .86, 1.0, C), bx("cap", -W, W, 4.75, 4.86, .82, 1.04, CL_)]
    par.append(grp("jali", [box("h", [0, 4.54, .93], [.14, .14, .5], CD, rotate=[0, 0, 45])], mode="sub", repeat=lin(12, 1, 1, .24, 0, 0)))
    par.append(grp("j2", [box("h", [0, 4.40, .93], [.07, .07, .5], CD, rotate=[0, 0, 45])], mode="sub", repeat=lin(11, 1, 1, .24, 0, 0)))
    par.append(grp("j3", [box("h", [0, 4.68, .93], [.07, .07, .5], CD, rotate=[0, 0, 45])], mode="sub", repeat=lin(11, 1, 1, .24, 0, 0)))
    sh.append(grp("parapet", par))
    sh.append(grp("posts", [bx("p", -.10, .10, 4.3, 5.06, .80, 1.06, CL_)], repeat=lin(3, 1, 1, W, 0, 0)))
    sh[-1] = grp("posts", [bx("p", W-.11, W, 4.3, 4.93, .80, 1.06, CL_)], mirror="x")
    about = ("Mass: one bay of a white marble arcade, 3.5 m between column axes, about 5 m high and 2.6 deep: a stepped floor, a back wall with a blind cusped arch, a cusped arch on two half columns, a beam, a sloping eave on small corbels and a pierced parapet. Ends flat at x +-1.75 through every moulding: repeats at 3.5 m.")
    return about, tags("arcade", ["marble arcade", "cusped arcade", "colonnade", "palace gallery", "arched walkway"], "ground", {"Marble": {"material": "marble", "finish": ["carved"]}}, setting=["palace"]), [L("Marble", sh, .4)]

@I("town/colonnade_red")
def colonnade_red():
    C, CL_, CD = RED, RED_L, RED_D
    W = 1.5; zf = 1.0
    sh = [bx("p0", -W, W, 0, .20, -1.25, 1.55, CD), bx("p1", -W, W, .19, .52, -1.2, 1.40, C), bx("p2", -W, W, .51, .66, -1.25, 1.48, CL_),
          grp("dado", [bx("p", -.17, .17, .27, .45, 1.34, 1.6, CD)], mode="sub", repeat=lin(6, 1, 1, .5, 0, 0)),
          bx("back", -W, W, .65, 3.75, -1.2, -.9, CD),
          grp("door", [bx("fr", -.68, .68, .65, 2.80, -.92, -.78, CL_), bx("lt", -.82, .82, 2.75, 2.95, -.92, -.74, C), bx("in", -.50, .50, .65, 2.60, -1.0, -.6, "#4a2620", mode="sub")])]
    col = [bx("base", -.24, .24, .65, .95, -.24, .24, CL_), bx("base2", -.19, .19, .94, 1.14, -.19, .19, C),
           bx("shaft", -.14, .14, 1.13, 2.0, -.14, .14, C), octa("shaft2", 1.99, 2.75, .155, C), bx("neck", -.19, .19, 2.55, 2.68, -.19, .19, CL_),
           bx("cap", -.20, .20, 2.74, 2.98, -.20, .20, CL_), bx("cap2", -.26, .26, 2.97, 3.10, -.26, .26, C)]
    br = [bx("s1", .1, .36, 2.70, 2.94, -.11, .11, C), bx("s2", .1, .56, 2.93, 3.16, -.11, .11, CL_), bx("s3", .1, .80, 3.15, 3.40, -.11, .11, C),
          cyl("c1", [.30, 2.74, 0], .11, .2, CL_, axis="z"), cyl("c2", [.50, 2.96, 0], .12, .2, C, axis="z"), cyl("c3", [.74, 3.20, 0], .12, .2, CL_, axis="z")]
    half = [grp("c", col+[grp("br", br, mirror="x")], at=[W, 0, 0]), bx("cl", 0, W, -1, 5, -1, 1, C, mode="intersect")]
    for n, z in (("front", zf), ("mid", -.82)):
        sh.append(grp(n, [grp("h", half, mirror="x")], at=[0, 0, z]))
    sh.append(grp("fwd", [bx("s1", W-.11, W, 2.95, 3.16, zf+.1, zf+.42, CL_), bx("s2", W-.11, W, 3.15, 3.40, zf+.1, zf+.66, C)], mirror="x"))
    sh += [bx("beam", -W, W, 3.38, 3.68, -1.2, 1.18, CL_), bx("beam_line", -W, W, 3.48, 3.54, -1.22, 1.21, CD),
           grp("eave", [bx("s", -W, W, -.055, .055, 0, .85, CL_), bx("lip", -W, W, -.11, .03, .80, .89, C), grp("rib", [bx("r", -.03, .03, .03, .09, 0, .82, C)], repeat=lin(6, 1, 1, .5, 0, 0))], at=[0, 3.82, 1.02], rotate=[14, 0, 0]),
           bx("roof", -W, W, 3.66, 3.95, -1.25, 1.12, C),
           bx("par", -W, W, 3.94, 4.52, .72, 1.05, C), bx("par_b", -W, W, 3.94, 4.03, .70, 1.12, CL_), bx("par_c", -W, W, 4.48, 4.62, .68, 1.14, CL_),
           grp("sunk", [bx("s", -W+.0, W, 4.09, 4.43, 1.0, 1.2, CD)], mode="sub")]
    sh.append(grp("flowers", [rosette("f", 0, 4.26, 1.01, .15, CL_, CD)], repeat=lin(8, 1, 1, .375, 0, 0)))
    about = ("Mass: one bay of a red sandstone pillared hall, 3 m between column axes, 4.6 m high: a moulded plinth, two rows of square and eight sided columns halved at the ends, heavy stepped brackets, a back wall with a door recess, a beam, a deep flat eave and a carved parapet. Ends flat at x +-1.5: repeats at 3 m.")
    return about, tags("colonnade", ["pillared hall", "red sandstone colonnade", "portico", "verandah", "mandapa bay"], "ground", {"Stone": STONE()}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

def main(args):
    nf = ROOT / "_scratch/sh34/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{d}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
        nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
