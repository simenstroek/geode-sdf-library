"""SH34: Indian kit part two (sh29, sh32) and three Chinese buildings. Usage: python tools/designs/sh34.py [type ...]"""
import json, math, sys
from sh32 import (ROOT, R, r4, sin, cos, M, CARVED, tags, walls, bx, disc, count, turned, sq, octa, pointed, cusped, grp, lin, rad, L, S, box, cyl, ball, almond,
                  spl, spiral, polar, dome, lotus_cap, bud, post_col, rosette, sqr, outline)
from sh29 import battlement, arch_points, RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def I(p): return design("indian/architecture/" + p)
D_ = design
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
                almond("cup", R([0, ym-b*.02, z1]), half*.62, b*.74, .034, c, mode="sub"),
                almond("rib", R([0, ym-b*.12, z1-.016]), half*.17, b*.62, .026, cl)]
        return grp(n, [grp("p", kids, rotate=[0, 0, ang])], at=[0, .5, 0])
    for i in range(8):
        sh.append(petal_(f"a{i}", 45*i+22.5, .15, .418, .094, 0, .08, "#9d845f", "#c3aa84"))
    for i in range(8):
        sh.append(petal_(f"b{i}", 45*i, .09, .40, .106, .03, .125, "#bda47e", "#e2d0ae"))
    for i in range(8):
        sh.append(petal_(f"c{i}", 45*i+22.5, .05, .23, .066, .08, .17, "#d0ba95", "#f0e3c6"))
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
        w = a+.17; lr = a*.17; y0 = 2.40; h = a+.04
        pts = arch_points(a, y0, h, (.12, .43, .72))
        cut = [pointed("core", a, y0, h, 1.0, .6, CD)]+[cyl(f"l{i}", R([px, py, 0]), r4(lr), .6, CD, axis="z", mirror="x") for i, (px, py) in enumerate(pts)]
        rim = [grp("o", [pointed("core", a+.06, y0, h+.08, 1.0, .28, CL_)]+[cyl(f"l{i}", R([px, py, 0]), r4(lr+.05), .28, CL_, axis="z", mirror="x") for i, (px, py) in enumerate(pts)]),
               grp("i", cut, mode="sub"), bx("cl", -w, w, 2.42, 3.45, -.3, .3, CL_, mode="intersect")]
        return grp(n, [grp("t", [bx("s", -w, w, 2.42, 3.45, -.11, .11, C), grp("cut", cut, mode="sub"), bx("low", -a+.03, a-.03, 2.3, 2.6, -.3, .3, CD, mode="sub"), grp("rim", rim)], rotate=[0, ry, 0])], at=R([x, 0, z]))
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
    a = 1.24
    screen = [bx("s", -W, W, 2.40, 3.9, zf-.16, zf+.14, C), cusped("cut", a, 2.40, 1.27, 2.0, 5, .8, CD, z=zf, mode="sub"), bx("cut2", -a+.03, a-.03, 2.30, 2.60, zf-.4, zf+.4, CD, mode="sub"),
              grp("frame", [bx("o", -W+.10, W-.10, 2.40, 3.84, zf+.12, zf+.18, CL_), bx("i", -W+.16, W-.16, 2.2, 3.79, 0, 2, CL_, mode="sub")])]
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

# ================================================================ PART 2
SS, SS_L, SS_D, SS_J = "#c4a27c", "#d8ba94", "#a58664", "#7d6249"
DOORC, DOORL = "#6e4630", "#8a5c3e"
def W_(m="teak", **k): return {"material": m, **k}
def door_leaves(x_half, y0, y1, z, c, cl, studs=True):
    """Two leaves meeting at x 0: returns (left wood, right wood, parts)."""
    out = []
    for s, n in ((-1, "l"), (1, "r")):
        a, b = sorted((s*.008, s*x_half))
        k = [bx("leaf", a, b, y0, y1, z-.05, z+.05, c)]
        for j, y in enumerate((.12, .50, .88)):
            k.append(bx(f"rail{j}", a+.04, b-.04, y0+(y1-y0)*y-.05, y0+(y1-y0)*y+.05, z+.03, z+.08, cl))
        k.append(ball("ring", [r4(s*.12), r4(y0+(y1-y0)*.45), r4(z+.08)], [.12, .12, .08], cl))
        out.append(k)
    parts = {f"door_{n}": {"layers": [f"Wood_door_{n}"], "joint": "hinge", "pivot": R([s*x_half, y0, z]), "axis": [0, 1, 0]} for s, n in ((-1, "l"), (1, "r"))}
    return out[0], out[1], parts

@I("walls/facade_haveli_bay")
def facade_haveli_bay():
    C, CL_, CD = "#cdb08a", "#e0c8a4", "#8f7456"
    W = 1.5; zc = 1.05
    sh = [bx("p0", -W, W, 0, .20, -.33, 1.42, CD), bx("p1", -W, W, .19, .46, -.29, 1.32, C), bx("p2", -W, W, .45, .55, -.31, 1.38, CL_),
          bx("back", -W, W, .54, 7.0, -.25, .25, C),
          grp("steps", [bx("s0", -.75, .75, 0, .19, 1.3, 1.75, CD), bx("s1", -.75, .75, 0, .37, 1.3, 1.55, C)]) if False else bx("pl", -W, W, .24, .40, 1.28, 1.34, CD),
          bx("doorcut", -.60, .60, .55, 2.60, .08, .5, "#4a3526", mode="sub"),
          grp("doorframe", [bx("o", -.74, .74, .55, 2.76, .22, .33, CL_), bx("i", -.60, .60, .4, 2.60, 0, 1, CL_, mode="sub")]),
          pointed("win", .34, 5.55, .46, 4.6, .34, "#4a3526", z=.25, mode="sub"),
          grp("winframe", [pointed("o", .44, 5.55, .58, 4.5, .1, CL_, z=.27), pointed("i", .34, 5.55, .46, 4.6, .3, CL_, z=.27, mode="sub")]),
          grp("jaliw", [box("v", [0, 5.25, .12], [.06, 1.4, .06], CL_), box("h", [0, 4.95, .12], [.7, .06, .06], CL_), box("h2", [0, 5.35, .12], [.7, .06, .06], CL_)])]
    def arcade(tag, y0, spring, top, a):
        col = [bx("base", -.20, .20, y0, y0+.24, -.20, .20, CL_), turned("shaft", [(0, y0+.23), (.15, y0+.235), (.11, y0+.34), (.095, spring-.34), (.14, spring-.28), (.10, spring-.22), (.19, spring-.06), (0, spring-.059)], C),
               bx("cap", -.20, .20, spring-.08, spring+.04, -.20, .20, CL_)]
        h = a+.05
        scr = [bx("s", -W, W, spring+.0, top, -.13, .13, C),
               cusped("cut", a, spring+.03, h, spring-.6, 4, .6, CD, mode="sub"),
               bx("low", -a+.03, a-.03, spring-.2, spring+.2, -.4, .4, CD, mode="sub"),
               grp("frame", [bx("o", -W+.12, W-.12, spring+.05, top-.06, .11, .17, CL_), bx("i", -W+.18, W-.18, spring-.5, top-.12, 0, 1, CL_, mode="sub")])]
        return [grp(tag+"cols", [grp("c", col, at=[W, 0, zc]), bx("cl", 0, W, -1, 12, -3, 3, C, mode="intersect")], mirror="x"), grp(tag+"arch", scr, at=[0, 0, zc])]
    sh += arcade("g", .54, 2.55, 3.66, 1.02) + arcade("u", 4.0, 5.85, 6.95, 1.02)
    def eave(tag, y):
        return [bx(tag+"beam", -W, W, y-.04, y+.14, -.25, 1.24, CL_),
                grp(tag+"eave", [bx("s", -W, W, -.045, .045, 0, .66, CL_), bx("lip", -W, W, -.09, .02, .62, .69, C)], at=[0, y+.30, 1.08], rotate=[20, 0, 0]),
                bx(tag+"deck", -W, W, y+.12, y+.36, -.25, 1.20, C),
                grp(tag+"corb", [bx("a", -.05, .05, y-.12, y+.16, 1.15, 1.40, C), bx("b", -.04, .04, y+.04, y+.18, 1.15, 1.62, C)], repeat=lin(6, 1, 1, .5, 0, 0))]
    sh += eave("m", 3.64) + eave("t", 6.93)
    rail = [bx("bot", -W, W, 4.0, 4.14, 1.02, 1.22, C), bx("top", -W, W, 4.82, 4.94, 1.03, 1.23, CL_), bx("panel", -W, W, 4.12, 4.84, 1.09, 1.17, C),
            grp("holes", [box("h", [0, 0, 0], [.12, .12, .4], CD, rotate=[0, 0, 45])], at=[0, 4.34, 1.13], mode="sub", repeat=lin(14, 1, 1, .20, 0, 0)),
            grp("holes2", [box("h", [0, 0, 0], [.12, .12, .4], CD, rotate=[0, 0, 45])], at=[0, 4.62, 1.13], mode="sub", repeat=lin(14, 1, 1, .20, 0, 0))]
    sh.append(grp("rail", rail))
    par = [bx("w", -W, W, 7.28, 7.92, .88, 1.02, C), bx("cap", -W, W, 7.91, 8.04, .84, 1.06, CL_),
           grp("holes", [box("h", [0, 0, 0], [.14, .14, .4], CD, rotate=[0, 0, 45])], at=[0, 7.50, .95], mode="sub", repeat=lin(12, 1, 1, .24, 0, 0)),
           grp("holes2", [box("h", [0, 0, 0], [.14, .14, .4], CD, rotate=[0, 0, 45])], at=[0, 7.74, .95], mode="sub", repeat=lin(11, 1, 1, .24, 0, 0))]
    sh += [grp("par", par), grp("posts", [bx("p", W-.12, W, 7.26, 8.14, .80, 1.10, CL_)], mirror="x")]
    dl, dr, parts = door_leaves(.62, .55, 2.62, .12, DOORC, DOORL)
    about = ("Mass: one bay of a haveli courtyard front, 3 m wide, 8.1 m high: a plinth, a back wall (.5 thick on z 0) with a double door below and an arched window above, two storeys of cusped arches on columns halved at the ends, sloping eaves on corbels, a pierced balcony rail and parapet. Ends flat at x +-1.5: repeats at 3 m.")
    tg = tags("facade", ["haveli front", "courtyard facade", "two storey arcade", "house front", "arched gallery"], "ground", {"Stone": STONE(), "Wood_door_l": W_(), "Wood_door_r": W_()}, setting=["palace", "town"], sockets=walls(), parts=parts)
    return about, tg, [L("Stone", sh, .75), L("Wood_door_l", dl, .6), L("Wood_door_r", dr, .6)]

@I("town/stepwell_side")
def stepwell_side():
    W = 4.0; T = [SS, "#bc9a75", "#ccab85"]
    sh = []
    levels = [(0, 2.4, 1.6), (2.4, 4.8, .1), (4.8, 7.2, -1.4)]
    for i, (y0, y1, zf) in enumerate(levels):
        sh += [bx(f"block{i}", -W, W, y0, y1, -2.6, zf, T[i])]
        cuts = [pointed("p", .62, y0+1.30, .80, y0+.16, 1.4, SS_J, z=zf)]
        sh.append(grp(f"arches{i}", cuts, mode="sub", repeat=lin(4, 1, 1, 2.0, 0, 0)))
        sh.append(grp(f"rims{i}", [grp("r", [pointed("o", .72, y0+1.30, .93, y0+.16, .12, SS_L, z=zf), pointed("i", .62, y0+1.30, .80, y0, .5, SS_L, z=zf, mode="sub")])], repeat=lin(4, 1, 1, 2.0, 0, 0)))
        col = [bx("s", -.09, .09, y0+.1, y0+1.35, zf-.36, zf-.14, SS_L), bx("c", -.17, .17, y0+1.25, y0+1.42, zf-.42, zf-.08, SS_L)]
        sh.append(grp(f"cols{i}", col, repeat=lin(4, 1, 1, 2.0, 0, 0)))
        sh.append(grp(f"piers{i}", [bx("p", -.10, .10, y0, y1-.2, zf-.05, zf+.10, SS_L)], repeat=lin(3, 1, 1, 2.0, 0, 0)))
        sh += [grp(f"end{i}", [bx("p", W-.10, W, y0, y1-.2, zf-.05, zf+.10, SS_L)], mirror="x"),
               bx(f"corn{i}", -W, W, y1-.22, y1, zf-.3, zf+.20, SS_L), bx(f"corn_low{i}", -W, W, y1-.34, y1-.21, zf-.3, zf+.10, SS_D)]
    for i, (y0, y1, zf) in enumerate(((2.4, 4.8, 1.6), (4.8, 7.2, .1))):     # flights on the ledges, rising to the ends
        st = []
        for k in range(8):
            x0 = 1.0+.36*k
            st.append(bx(f"s{k}", x0, W, y0+.3*k, y0+.3*(k+1), zf-.80, zf-.02, T[k % 3]))
        sh.append(grp(f"flight{i}", st, mirror="x"))
    par = [bx("w", -W, W, 7.19, 7.9, -1.66, -1.42, SS), bx("cap", -W, W, 7.88, 8.0, -1.70, -1.38, SS_L),
           grp("holes", [pointed("p", .12, 7.55, .18, 7.34, .6, SS_J, z=-1.54)], mode="sub", repeat=lin(16, 1, 1, .5, 0, 0))]
    sh.append(grp("par", par))
    about = ("Mass: one side of a stepwell, 8 m wide, 8 m high: three terraces stepping back, each an arcade of four pointed niches on 2 m centres with cornices, two flights of steps on each ledge rising from the middle to the ends so that they meet the next copy in a point, a parapet on top. Ends flat at x +-4: repeats at 8 m.")
    return about, tags("stepwell", ["stepwell wall", "baori", "vav", "terraced well side", "stepped tank wall"], "ground", {"Stone": STONE(True)}, setting=["town", "temple", "village"]), [L("Stone", sh, .8)]

@I("town/ghat_steps")
def ghat_steps():
    W = 2.5; T = [SS, "#bc9a75", "#cfae88"]
    sh = []
    n, rise, run = 12, .26, .38
    for k in range(n):
        z1 = 2.6-run*k
        sh.append(bx(f"s{k}", -W, W, rise*k, rise*(k+1), -2.6, z1, T[k % 3]))
        sh.append(bx(f"nose{k}", -W, W, rise*(k+1)-.07, rise*(k+1)+.012, z1-.10, z1+.05, SS_L))
    top = rise*n
    sh.append(grp("joints", [box("j", [0, 1.6, 0], [.022, 4.0, 6], SS_J, mode="add")], mode="seam", blend=.022, repeat=lin(4, 1, 1, 1.25, 0, 0)))
    y = rise*5
    pf = [bx("die", -.80, .80, 0, y, .4, 2.75, SS_D), bx("m0", -.88, .88, 0, .18, .4, 2.83, SS), bx("m1", -.86, .86, y-.34, y-.22, .4, 2.81, SS_L), bx("top", -.92, .92, y-.02, y+.14, .4, 2.87, SS_L),
          grp("sink", [bx("p", -.20, .20, .34, .84, 2.6, 2.9, SS_J)], mode="sub", repeat=lin(3, 1, 1, .48, 0, 0)),
          turned("base", [(0, y+.13), (.30, y+.14), (.22, y+.26), (0, y+.261)], SS)]
    pf[-1] = grp("seat", [sq("a", y+.13, y+.22, .38, SS), sq("b", y+.21, y+.34, .28, SS_D), sq("c", y+.33, y+.42, .34, SS_L)], at=[0, 0, 2.2])
    sh.append(grp("platform", pf))
    about = ("Mass: a flight of river steps 5 m wide, twelve steps rising 3.1 m with a lipped tread, joints every 1.25 m, and in the middle a small square moulded platform standing out into the river with a low seat stone. Sides and back flat: repeats at 5 m.")
    return about, tags("steps", ["ghat", "river steps", "bathing steps", "stone stairs", "embankment"], "ground", {"Stone": STONE()}, setting=["town", "temple", "village"]), [L("Stone", sh, .85)]

@I("temple/platform_star")
def platform_star():
    C, CL_, CD = "#c8a882", "#dbbd96", "#a1825f"
    def plan(n, y0, y1, g, c):
        a = 2.75+g
        return grp(n, [bx("a", -a, a, y0, y1, -a, a, c), box("d", [0, r4((y0+y1)/2), 0], R([2*(2.70+g), y1-y0, 2*(2.70+g)]), c, rotate=[0, 45, 0]),
                       bx("px", -3.9-g, 3.9+g, y0, y1, -1.55-g, 1.55+g, c), bx("pz", -1.55-g, 1.55+g, y0, y1, -3.9-g, 3.9+g, c)])
    prof = [(0, .18, .30, CD), (.17, .34, .17, C), (.33, .44, .24, CL_), (.43, .66, .0, CD), (.65, .74, .14, CL_), (.73, .98, .02, C), (.97, 1.12, .20, CL_), (1.11, 1.38, -.02, CD), (1.37, 1.50, .10, C), (1.49, 1.70, .22, CL_)]
    sh = [plan(f"l{i}", y0, y1, g, c) for i, (y0, y1, g, c) in enumerate(prof)]
    sh.append(plan("floor", 1.69, 1.73, .0, C))
    st = [bx("gap", -1.0, 1.0, .02, 2.5, 3.3, 6, CD, mode="sub")]
    n = 7; h = 1.70/n
    flight = [bx(f"s{k}", -1.0, 1.0, 0, h*(n-k), 3.25+.30*k, 3.25+.30*(k+1)+.02, C if k % 2 else CL_) for k in range(n)]
    cheek = [bx("low", 1.0, 1.45, 0, .75, 4.1, 5.45, C), bx("lc", .95, 1.50, .73, .92, 4.05, 5.52, CL_), bx("hi", 1.0, 1.45, 0, 1.35, 3.3, 4.3, CD), bx("hc", .95, 1.50, 1.33, 1.52, 3.3, 4.36, CL_)]
    for i, a in enumerate((0, 90, 180, 270)):
        sh.append(grp(f"stair{i}", [grp("t", flight+[grp("cheeks", cheek, mirror="x")], rotate=[0, a, 0])]))
    about = ("Mass: a temple platform about 11 m across and 1.7 m high on a star plan (two squares set across each other with a projection on every side), built up in ten mouldings that step in and out, a flat paved top and a flight of steps with stepped cheek walls on all four sides. Top bare.")
    return about, tags("platform", ["temple platform", "star plinth", "jagati", "terrace", "temple base"], "ground", {"Stone": STONE()}, setting=["temple"]), [L("Stone", [grp("all", sh, size=.93)], .8)]

@I("buildings/hall_barrel")
def hall_barrel():
    C, CL_, CD = "#cbab84", "#dfc29c", "#8f7354"
    X, Z = 4.4, 2.5
    sh = [bx("floor0", -X-.3, X+.3, 0, .22, -Z-.45, Z+.45, CD), bx("floor1", -X-.15, X+.15, .21, .46, -Z-.3, Z+.3, C)]
    col = [bx("base", -.30, .30, .45, .70, -.30, .30, CL_), turned("shaft", [(0, .69), (.27, .70), (.20, .86), (.17, 2.70), (.24, 2.78), (.18, 2.86), (.20, 3.0), (.33, 3.16), (0, 3.161)], C),
           bx("cap", -.34, .34, 3.15, 3.30, -.34, .34, CL_), bx("br_x", -.62, .62, 3.29, 3.46, -.18, .18, C), bx("br_z", -.18, .18, 3.29, 3.46, -.55, .55, C)]
    for i, x in enumerate((1.02, 3.06)) :
        sh.append(grp(f"col{i}", [grp("c", col, at=[x*1.33 if False else x, 0, Z-.35])], mirror="xz"))
    sh.append(grp("col_end", [grp("c", col, at=[X-.35, 0, Z-.35])], mirror="xz") if False else grp("col_mid", [grp("c", col, at=[0, 0, Z-.35])], mirror="z"))
    sh.append(grp("col_c", [grp("c", col, at=[4.1, 0, Z-.35])], mirror="xz"))
    sh += [grp("beam", [bx("b", -X, X, 3.45, 3.80, Z-.62, Z-.08, CL_)], mirror="z"), grp("tie", [bx("b", X-.55, X-.02, 3.45, 3.80, -Z+.3, Z-.3, CL_)], mirror="x"),
           grp("eave", [grp("e", [bx("s", -X-.25, X+.25, -.06, .06, 0, .85, CL_), bx("lip", -X-.25, X+.25, -.12, .03, .79, .89, C)], at=[0, 3.95, Z-.15], rotate=[18, 0, 0])], mirror="z"),
           bx("deck_f", -X, X, 3.78, 4.12, Z-.75, Z-.02, C, mirror="z")]
    yv = 4.10
    def vault(n, x0, x1, ro, ri, c):
        h = x1-x0; xm = (x0+x1)/2
        return grp(n, [cyl("o", [r4(xm), yv, 0], ro, h, c, axis="x"), cyl("i", [r4(xm), yv, 0], ri, h+.2, c, axis="x", mode="sub"), bx("cut", x0-.2, x1+.2, yv-4, yv, -4, 4, c, mode="sub")])
    R0 = Z-.05
    sh += [vault("vault", -X, X, R0, R0-.26, C), vault("rim_l", -X-.12, -X+.22, R0+.10, R0-.34, CL_), vault("rim_r", X-.22, X+.12, R0+.10, R0-.34, CL_)]
    sh.append(grp("ribs", [vault("rib", -.07, .07, R0+.055, R0-.1, CL_)], repeat=lin(7, 1, 1, 1.20, 0, 0)))
    for i, a in enumerate((35, 62, 90)):
        yy, zz = yv+R0*sin(a), R0*cos(a)
        sh.append(box(f"course{i}", R([0, yy, zz]), [2*X+.1, .03, .10], CD, rotate=[-a+90, 0, 0], mode="sub", **({"mirror": "z"} if a != 90 else {})))
    sh.append(bx("impost", -X-.1, X+.1, yv-.04, yv+.16, R0-.30, R0+.08, CL_, mirror="z"))
    about = ("Mass: an open stone hall 9.4 x 5.9 m and 6.6 m high: a two step floor, two rows of five turned columns with bracket capitals, beams, a sloping eave on both long sides and a barrel vault roof with raised end arches and ribs, open at the gable ends. Bare inside.")
    return about, tags("hall", ["pillared hall", "barrel roofed hall", "mandapa", "open pavilion", "chaitya hall"], "ground", {"Stone": STONE(True)}, setting=["temple", "palace"]), [L("Stone", sh, .75)]

@I("town/well_indian")
def well_indian():
    C, CL_, CD = "#b07060", "#c48a76", "#7e4a40"
    ROPE = "#c2a26a"
    def oc(n, y0, y1, ap, c, **k): return octa(n, y0, y1, ap/cos(22.5), c, **k)
    stone = [oc("step", 0, .14, 1.35, CD), oc("plat", .13, .28, 1.18, C),
             turned("drum", [(0, .27), (.92, .28), (.92, .38), (.82, .42), (.82, .86), (.88, .90), (.88, .96), (.94, .99), (.94, 1.08), (0, 1.081)], C),
             cyl("bore", [0, 1.0, 0], .68, 1.3, "#4a342c", mode="sub"),
             grp("sunk", [box("p", [0, .64, 0], [.34, .34, .12], CD)], mode="sub", repeat=rad(10, .83))]
    post = [bx("base", -.17, .17, .27, .55, -.17, .17, CL_), bx("shaft", -.11, .11, .54, 2.20, -.11, .11, C), bx("cap", -.16, .16, 1.95, 2.05, -.16, .16, CL_),
            ball("knob", [0, 2.45, 0], [.20, .28, .20], CL_)]
    stone.append(grp("posts", [grp("p", post, at=[1.02, 0, 0])], mirror="x"))
    stone.append(bx("beam", -1.25, 1.25, 2.19, 2.36, -.10, .10, CL_))
    stone.append(bx("hang", -.10, .10, 1.95, 2.22, -.09, -.045, C, mirror="z"))
    yw = 1.90
    wheel = [grp("rim", [cyl("o", [0, yw, 0], .19, .07, DOORL, axis="z"), cyl("i", [0, yw, 0], .14, .2, DOORL, axis="z", mode="sub")]),
             cyl("core", [0, yw, 0], .06, .08, DOORC, axis="z"), box("sp1", [0, yw, 0], [.31, .05, .05], DOORC), box("sp2", [0, yw, 0], [.05, .31, .05], DOORC),
             cyl("axle", [0, yw, 0], .03, .17, DOORC, axis="z")]
    rope = [spl("rope", [(.17, yw, 0, .025), (.17, 1.50, 0, .025), (.17, 1.20, 0, .025)], ROPE), spl("over", [(.17, yw, 0, .025), (.12, yw+.14, 0, .025), (0, yw+.19, 0, .025), (-.12, yw+.14, 0, .025), (-.17, yw, 0, .025)], ROPE),
            spl("tail", [(-.17, yw, 0, .025), (-.30, 1.50, .1, .025), (-.55, 1.12, .2, .025), (-.70, 1.10, .28, .025)], ROPE)]
    bucket = [grp("pail", [turned("b", [(0, .85), (.13, .851), (.18, 1.14), (0, 1.141)], DOORL), cyl("in", [.0, 1.10, 0], .14, .42, "#3f2a1c", mode="sub")], at=[.17, 0, 0]),
              spl("bail", [(.0, 1.12, 0, .016), (.05, 1.22, 0, .016), (.17, 1.27, 0, .016), (.29, 1.22, 0, .016), (.34, 1.12, 0, .016)], "#4a4e52")]
    parts = {"wheel": {"layers": ["Wood_wheel"], "joint": "spin", "pivot": [0, yw, 0], "axis": [0, 0, 1]},
             "bucket": {"layers": ["Wood_bucket", "Rope"], "joint": "loose"}}
    about = ("Mass: a village well 2.4 m high: an eight sided step and platform, a round moulded stone curb, hollow and empty, two stone posts with knobs and a stone beam, a wooden pulley wheel, a rope over it and a wooden bucket hanging above the water.")
    tg = tags("well", ["village well", "water well", "pulley well", "kuan", "draw well"], "ground", {"Stone": STONE(), "Wood_wheel": W_(), "Wood_bucket": W_(), "Rope": {"material": "rope"}},
              setting=["village", "town"], sockets={"water": {"for": "water", "at": [0, .55, 0], "size": 1.3}}, parts=parts)
    return about, tg, [L("Stone", stone, .8), L("Wood_wheel", wheel, .7), L("Wood_bucket", bucket, .7), L("Rope", rope, .95)]

@I("buildings/tower_fort")
def tower_fort():
    T = [RED, "#9d5044", "#b36253"]
    R_ = lambda y: 4.25-.55*min(1, max(0, (y-.6)/3.68))
    sh = [turned("step0", [(0, 0), (4.62, .001), (4.62, .22), (0, .221)], RED_D), turned("step1", [(0, .21), (4.52, .22), (4.52, .42), (0, .421)], RED),
          turned("step2", [(0, .41), (4.42, .42), (4.42, .62), (0, .621)], RED_D)]
    ys = [.6, 1.06, 1.52, 1.98, 2.44, 2.9, 3.36, 3.82, 4.28]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        sh.append(turned(f"c{i}", [(0, a), (R_(a)-.035, a+.001), (R_(a), a+.035), (R_(b), b-.035), (R_(b)-.035, b), (0, b+.001)], T[(0, 1, 0, 2, 0, 1, 2, 0)[i]]))
        sh.append(box(f"v{i}", [0, r4((a+b)/2), 0], [.022, r4(b-a), .10], RED_J, mode="sub", repeat=rad(30+(i % 2)*0, r4((R_(a)+R_(b))/2))) if i % 2 == 0
                  else grp(f"v{i}", [box(f"h{i}", [0, r4((a+b)/2), 0], [.022, r4(b-a), .10], RED_J, repeat=rad(30, r4((R_(a)+R_(b))/2)))], mode="sub", at=[0, 0, 0], rotate=[0, 6, 0]))
    sh += [turned("upper", [(0, 4.27), (3.70, 4.28), (3.70, 5.0), (0, 5.001)], RED),
           turned("band_low", [(0, 4.24), (3.76, 4.241), (3.80, 4.29), (3.75, 4.34), (0, 4.341)], RED_L),
           turned("band_top", [(0, 4.96), (3.75, 4.961), (3.82, 5.01), (3.76, 5.06), (0, 5.061)], RED_L),
           box("slit", [0, 4.66, 0], [.075, .42, .5], "#3a211d", mode="sub", repeat=rad(24, 3.68)),
           grp("parapet", [cyl("o", [0, 5.16, 0], 3.74, .34, RED), cyl("i", [0, 5.2, 0], 3.36, .6, RED, mode="sub")])]
    m = 30
    for i in range(m):
        a = 360*i/m
        mer = battlement("m", 0, 0, .52, .72, .34, RED, RED_D)
        mer["at"] = [0, 5.30, 3.56]
        sh.append(grp(f"mer{i}", [mer], rotate=[0, r4(a), 0]))
    about = ("Mass: a round red sandstone fort bastion 9 m across and 6 m high, the corner and end piece of the 6 m fort wall: the same three plinth steps, block courses with a slight batter, arrow slits, two bands at 4.3 and 5 m, a walk at 5 m and a ring of thirty leaf shaped merlons. A wall socket at the centre of its foot.")
    return about, tags("tower", ["bastion", "fort tower", "round tower", "castle tower", "rampart tower"], "ground", {"Stone": {"material": "sandstone", "hollow": True}}, setting=["fortress", "palace"], sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}), [L("Stone", sh, .85)]

# ================================================================ CHINESE
LAC, LAC_D, OCH, OCH_D, OCH_L = "#8f2f26", "#6e231d", "#c98a2b", "#9c661c", "#dc9f3c"
GRN, GRN_L, GRN_D = "#3f7a62", "#56957b", "#2c5a47"
BRICK, MORTAR, TILE, TILE_D, TILE_L = "#6d6f6e", "#b4b2aa", "#55595a", "#3d4142", "#6d7273"
MARBLE, MARBLE_D, PAINT, PAINT_L = "#d3d0c8", "#aeaaa0", "#2f5d63", "#4f8a78"
def lum(**k): return {"material": "lumber", "finish": ["lacquered"], **k}
PAINTED = {"material": "lumber", "finish": ["painted"]}
def glaze(): return {"material": "roof_tile", "finish": ["glazed"], "hollow": True}
def tier_roof(tag, N, ai, ae, ye, yt, lift, rows, gl, rr=.085, apex=False):
    """A curved tiled roof with N sides (4 or 8): apothem ai at the top yt, ae at the eave ye; corners lift by `lift`."""
    c, cl, cd = gl; k = math.tan(math.pi/N); ck = math.cos(math.pi/N)
    Y = lambda z: ye+(yt-ye)*(1-min(1, max(0, (z-ai)/(ae-ai))))**1.6
    core = []
    ts = [0, .2, .45, .72, 1.0]
    zs = [ae-(ae-ai)*t for t in ts]                       # from the eave up
    for i in range(len(zs)-1):
        a0, a1 = zs[i], zs[i+1]; y0, y1 = Y(a0)-(.14 if i == 0 else .06), Y(a1)
        cone = r4(1-a1/a0)
        if N == 8:
            core.append(grp(f"{tag}f{i}", [S("polygon", "o", [0, 0, 0], R([2*a0/ck, y1-y0, 2*a0/ck]), c, points=8, cone=cone)], at=R([0, (y0+y1)/2, 0]), rotate=[0, 22.5, 0]))
        else:
            core.append(box(f"{tag}f{i}", R([0, (y0+y1)/2, 0]), R([2*a0, y1-y0, 2*a0]), c, cone=cone))
    he = ae*k
    L_ = lambda x, z: lift*(abs(x)/he)**3*max(0, (z-ai)/(ae-ai))**2
    face = []
    n = max(1, rows//2)
    for j in range(n):
        x = he*(j+.5)/n*.96
        z0 = max(ai+.02, x/k)
        if ae-z0 < .15: continue
        zz = [z0+(ae+.08-z0)*t for t in (0, .35, .68, 1.0)]
        face.append(spl(f"row{j}", [(r4(x), r4(Y(z)+L_(x, z)+.03), r4(z), rr) for z in zz], cl))
        face.append(ball(f"end{j}", R([x, ye+L_(x, ae)+.01, ae+.09]), [rr*2.7, rr*2.7, rr*1.6], c))
    xs = [he*t for t in (0, .35, .65, .85, 1.0)]
    face.append(spl("eave", [(r4(x), r4(ye+L_(x, ae)-.09), r4(ae-.02), .10) for x in xs], cd))
    face.append(spl("eave2", [(r4(x), r4(ye+L_(x, ae)-.22), r4(ae-.20), .09) for x in xs], c))
    hz = [ai+(ae-ai)*t for t in (.03, .3, .6, .85, 1.0)]
    hip = [spl("hip", [(r4(z*k), r4(Y(z)+L_(z*k, z)+.10), r4(z), .14) for z in hz], c),
           spl("tip", [(r4(he), r4(ye+lift+.10), r4(ae), .13), (r4(he+.16*math.sin(math.pi/N)), r4(ye+lift+.28), r4(ae+.16), .09), (r4(he+.20*math.sin(math.pi/N)), r4(ye+lift+.52), r4(ae+.20), .05)], cl),
           ball("beast", R([(hz[2])*k, Y(hz[2])+L_(hz[2]*k, hz[2])+.30, hz[2]]), [.2, .28, .2], cl)]
    faces = [grp(f"{tag}s{i}", [grp("t", [grp("m", face, mirror="x")]+hip, rotate=[0, 360*i/N, 0])]) for i in range(N)]
    return core+faces
def lattice(n, x0, x1, y0, y1, z, c, nx=4, ny=4):
    w, h = x1-x0, y1-y0
    k = [grp("fr", [bx("o", x0, x1, y0, y1, z-.05, z+.05, c), bx("i", x0+.09, x1-.09, y0+.09, y1-.09, z-1, z+1, c, mode="sub")])]
    k.append(box("v", R([(x0+x1)/2, (y0+y1)/2, z]), R([.045, h-.1, .05]), c, repeat=lin(nx-1, 1, 1, w/nx, 0, 0)))
    k.append(box("h", R([(x0+x1)/2, (y0+y1)/2, z]), R([w-.1, .045, .05]), c, repeat=lin(1, ny-1, 1, 0, h/ny, 0)))
    return grp(n, k)

@D_("chinese/architecture/buildings/pagoda_three")
def pagoda_three():
    k = cos(22.5)
    def oc(n, y0, y1, ap, c, **kw): return octa(n, y0, y1, ap/k, c, **kw)
    stone = [oc("base", 0, .28, 5.9, MARBLE_D), oc("die", .27, .72, 5.55, MARBLE), oc("top", .71, .90, 5.75, MARBLE),
             grp("steps", [bx(f"s{i}", -1.3, 1.3, 0, .9-.22*(i+1), 5.4, 5.95+.34*i, MARBLE if i % 2 else MARBLE_D) for i in range(3)])]
    wood, beam, gilt = [], [], []
    def ring_cols(tag, ap, y0, y1, r):
        rc = ap/k
        for i, a in enumerate((22.5, 67.5)):
            x, _, z = polar(rc, a, 0)
            wood.append(grp(f"{tag}{i}", [cyl("c", R([x, (y0+y1)/2, z]), r, r4(y1-y0), LAC)], mirror="xz"))
    def walls_(tag, ap, y0, y1, door=False):
        wood.append(oc(tag+"core", y0, y1, ap, LAC_D))
        half = ap*math.tan(math.radians(22.5))
        face = [lattice("lat", -half*.62, half*.62, y0+(y1-y0)*.30, y1-.45, ap+.02, LAC, 4, 3), bx("sill", -half*.8, half*.8, y0+(y1-y0)*.24, y0+(y1-y0)*.30, ap-.1, ap+.10, LAC),
                bx("back", -half*.55, half*.55, y0+(y1-y0)*.33, y1-.5, ap-.02, ap+.012, "#3c2622")]
        for i in range(1 if door else 0, 8):
            wood.append(grp(f"{tag}w{i}", [grp("t", face, rotate=[0, 45*i, 0])]))
    def brackets(tag, ap, y):
        beam.append(oc(tag+"beam", y, y+.26, ap+.16, PAINT))
        beam.append(oc(tag+"beam2", y+.25, y+.36, ap+.34, PAINT_L))
        beam.append(oc(tag+"beam3", y+.35, y+.56, ap+.20, PAINT))
        beam.append(grp(tag+"dg", [box("b", [0, y+.45, 0], [.20, .22, .26], PAINT_L, repeat=rad(32, ap+.42))]))
    def rail(tag, ap, y):
        wood.append(oc(tag+"deck", y-.18, y+.02, ap+.12, LAC_D))
        wood.append(grp(tag+"rail", [oc("o", y+.58, y+.70, ap+.04, LAC), oc("i", y+.4, y+.9, ap-.10, LAC, mode="sub")]))
        wood.append(grp(tag+"rail2", [oc("o", y+.20, y+.28, ap+.02, LAC), oc("i", y, y+.5, ap-.08, LAC, mode="sub")]))
        wood.append(grp(tag+"bal", [box("b", [0, y+.32, 0], [.10, .68, .10], LAC, repeat=rad(48, ap-.03))]))
    # ground storey
    ring_cols("g", 4.6, .9, 4.0, .19); walls_("g", 3.55, .9, 4.1, door=True)
    wood.append(bx("doorframe", -1.12, 1.12, .9, 3.55, 3.45, 3.66, LAC))
    wood.append(bx("doorcut", -.92, .92, .9, 3.35, 3.35, 3.9, "#2e1d18", mode="sub"))
    brackets("g", 4.55, 3.9)
    tile = tier_roof("r1", 8, 3.3, 5.85, 4.75, 6.15, .50, 8, (GRN, GRN_L, GRN_D))
    # second storey
    rail("b2", 3.75, 6.20); ring_cols("m", 3.35, 6.2, 8.35, .15); walls_("m", 2.75, 6.1, 8.4)
    brackets("m", 3.3, 8.25)
    tile += tier_roof("r2", 8, 2.6, 4.75, 9.10, 10.35, .45, 6, (GRN, GRN_L, GRN_D))
    rail("b3", 3.0, 10.40); ring_cols("t", 2.65, 10.4, 12.3, .13); walls_("t", 2.15, 10.3, 12.35)
    brackets("t", 2.6, 12.2)
    tile += tier_roof("r3", 8, .28, 4.15, 13.0, 15.7, .48, 6, (GRN, GRN_L, GRN_D))
    gilt = [turned("fin", [(0, 15.45), (.55, 15.5), (.58, 15.75), (.30, 15.9), (.22, 16.05), (.44, 16.3), (.46, 16.5), (.22, 16.75), (.15, 16.85), (.30, 17.0), (.30, 17.15), (.10, 17.35), (.06, 17.8), (0, 17.81)], "#c39a3c")]
    dl, dr, parts = door_leaves(.94, .9, 3.36, 3.50, LAC, "#c39a3c")
    about = ("Mass: an eight sided three storey tower 18 m high on a white marble platform with steps: a ring of red columns and lattice walls on each storey, painted bracket bands, two balconies with rails, three green glazed roofs with lifted corners and hip ridges, a gilt finial and a double door at the front.")
    tg = tags("pagoda", ["pavilion tower", "three storey tower", "chinese tower", "temple tower", "octagonal pavilion"], "ground",
              {"Stone": {"material": "marble", "hollow": True}, "Wood": lum(hollow=True), "Wood_beam": {**PAINTED, "hollow": True}, "Tile": glaze(), "Gilt": {"material": "gold", "hollow": True}, "Wood_door_l": lum(), "Wood_door_r": lum()},
              setting=["temple", "town"], parts=parts)
    return about, tg, [L("Stone", stone, .7), L("Wood", wood, .4), L("Wood_beam", beam, .6), L("Tile", tile, .3), L("Gilt", gilt, .25, 1), L("Wood_door_l", dl, .35), L("Wood_door_r", dr, .35)]

@D_("chinese/architecture/buildings/drum_tower")
def drum_tower():
    RM, RM_D = "#9c4034", "#7c2f27"
    stone = [sq("base", 0, .3, 4.9, MARBLE_D), sq("die", .29, .68, 4.6, MARBLE), sq("top", .67, .85, 4.8, MARBLE),
             sq("course", .84, 1.7, 3.72, "#a9a79f"), bx("c_cut", -1.15, 1.15, .84, 1.8, 3.4, 4.4, "#8d8b83", mode="sub"),
             grp("j", [box("j", [0, 1.28, 0], [8, .03, 8], "#77766f")], mode="seam", blend=.03),
             grp("steps", [bx(f"s{i}", -1.5, 1.5, 0, .85-.21*(i+1), 4.6, 5.0+.34*i, MARBLE if i % 2 else MARBLE_D) for i in range(3)])]
    wall = [bx("body", -3.6, 3.6, 1.68, 4.2, -3.6, 3.6, RM), pointed("arch", 1.0, 2.75, 1.02, .8, 2.0, "#3a1d18", z=3.6, mode="sub"),
            grp("arch_rim", [pointed("o", 1.22, 2.75, 1.25, 1.7, .12, MARBLE, z=3.6), pointed("i", 1.0, 2.75, 1.02, 1.5, .5, MARBLE, z=3.6, mode="sub")])]
    stone_cut = pointed("acut", 1.0, 2.75, 1.02, .8, 2.0, "#8d8b83", z=3.6, mode="sub"); stone.insert(5, stone_cut)
    beam, wood, tile = [], [], []
    def brackets(tag, a, y):
        beam.append(sq(tag+"b0", y, y+.30, a+.06, PAINT)); beam.append(sq(tag+"b1", y+.29, y+.42, a+.30, PAINT_L)); beam.append(sq(tag+"b2", y+.41, y+.70, a+.12, PAINT))
        for i in range(4):
            beam.append(grp(f"{tag}dg{i}", [grp("t", [box("d", [0, y+.55, a+.24], [.24, .28, .34], PAINT_L, repeat=lin(9, 1, 1, a*2/9, 0, 0))], rotate=[0, 90*i, 0])]))
    brackets("lo", 3.6, 4.15)
    Yg = (OCH, OCH_L, OCH_D)
    tile += tier_roof("r1", 4, 3.1, 5.15, 4.95, 6.35, .55, 20, Yg, rr=.11)
    wood += [sq("deck", 6.0, 6.55, 3.55, LAC_D, 0)]
    beam.append(sq("deck_band", 6.30, 6.52, 3.72, PAINT))
    rail = [grp("r", [sq("o", 7.20, 7.34, 3.62, LAC, 0), sq("i", 7.0, 7.6, 3.46, LAC, 0, mode="sub")]), grp("r2", [sq("o", 6.75, 6.85, 3.60, LAC, 0), sq("i", 6.5, 7.0, 3.46, LAC, 0, mode="sub")])]
    for i in range(4):
        rail.append(grp(f"p{i}", [grp("t", [box("p", [0, 6.92, 3.54], [.13, .80, .13], LAC, repeat=lin(13, 1, 1, .575, 0, 0))], rotate=[0, 90*i, 0])]))
    wood += rail
    cols = []
    for x in (1.45, 3.0):
        cols.append(grp(f"cf{x}", [cyl("c", [x, 7.95, 3.0], .18, 2.9, LAC)], mirror="xz"))
    cols.append(grp("cs", [cyl("c", [3.0, 7.95, 1.0], .18, 2.9, LAC)], mirror="xz"))
    wood += cols + [grp("lintel", [bx("f", -3.1, 3.1, 9.05, 9.30, 2.86, 3.14, LAC)], mirror="z"), grp("lintel_s", [bx("s", 2.86, 3.14, 9.05, 9.30, -3.1, 3.1, LAC)], mirror="x")]
    brackets("hi", 3.0, 9.30)
    tile += tier_roof("r2", 4, 1.7, 4.55, 10.15, 11.9, .55, 18, Yg, rr=.11)
    tile += [bx("ridge_base", -2.0, 2.0, 11.7, 12.15, -.9, .9, OCH), box("gable", [0, 12.25, 0], [3.7, .9, 1.7], OCH, cone=.0),
             bx("ridge", -2.15, 2.15, 12.65, 12.95, -.22, .22, OCH_L), grp("jl", [box("j", [0, 12.25, 0], [.09, .9, 1.9], OCH_D)], mode="sub", repeat=lin(9, 1, 1, .42, 0, 0))]
    tile += [grp("ends", [bx("block", 1.95, 2.30, 12.6, 13.15, -.22, .22, OCH), spl("horn", [(2.15, 13.05, 0, .16), (2.22, 13.35, 0, .12), (2.02, 13.5, 0, .08), (1.86, 13.40, 0, .05)], OCH_L)], mirror="x")]
    # the drum, lying with its skins to front and back, on a stand
    dy = 7.85
    body = [turned("b", [(0, -.72), (.88, -.719), (1.02, -.45), (1.10, 0), (1.02, .45), (.88, .719), (0, .72)], LAC)]
    drum = [grp("d", body, at=[0, dy, 0], rotate=[90, 0, 0]), grp("studs", [ball("s", [0, 0, 0], [.11, .11, .09], "#c39a3c", repeat=rad(20, .91, "z"))], at=[0, dy, .70], mirror=None) if False else
            grp("hoop", [cyl("o", [0, dy, .68], .96, .12, LAC_D, axis="z"), cyl("i", [0, dy, .68], .84, .4, LAC_D, axis="z", mode="sub")]),
            grp("hoop_b", [cyl("o", [0, dy, -.68], .96, .12, LAC_D, axis="z"), cyl("i", [0, dy, -.68], .84, .4, LAC_D, axis="z", mode="sub")])]
    skin = [cyl("f", [0, dy, .72], .85, .08, "#d9c59a", axis="z"), cyl("bk", [0, dy, -.72], .85, .08, "#d9c59a", axis="z")]
    wood += [bx("stand_b", -.9, .9, 6.5, 6.75, -.6, .6, DOORC), grp("stand_l", [bx("l", .50, .72, 6.7, 7.05, -.45, .45, DOORC)], mirror="x")]
    dl, dr, parts = door_leaves(1.0, .85, 3.75, 2.85, LAC, "#c39a3c")
    wall_extra = bx("recess", -1.02, 1.02, .8, 3.8, 2.6, 3.0, "#3a1d18", mode="sub")
    wall.insert(2, wall_extra); stone.insert(6, bx("recess", -1.02, 1.02, .85, 3.8, 2.6, 3.0, "#8d8b83", mode="sub"))
    parts["drum"] = {"layers": ["Wood_drum", "Leather_drum"], "joint": "loose"}
    about = ("Mass: a drum tower 13.5 m high: a marble platform with steps, a square red masonry base on a stone course with an arched double door, painted bracket bands, a yellow glazed roof with lifted corners, a railed gallery, an open storey of red columns round a great lacquered drum on a stand, and a second roof with a ridge and curled ends.")
    tg = tags("drum_tower", ["drum tower", "gate tower", "chinese tower", "watch tower", "temple tower"], "ground",
              {"Stone": {"material": "marble", "hollow": True}, "Brick": {"material": "brick", "finish": ["painted"], "hollow": True}, "Wood": lum(hollow=True), "Wood_beam": {**PAINTED, "hollow": True},
               "Tile": glaze(), "Wood_drum": lum(hollow=True), "Leather_drum": {"material": "leather"}, "Wood_door_l": lum(), "Wood_door_r": lum()}, setting=["town", "temple"], parts=parts)
    return about, tg, [L("Stone", stone, .7), L("Brick", wall, .85), L("Wood", wood, .4), L("Wood_beam", beam, .6), L("Tile", tile, .3), L("Wood_drum", drum, .35), L("Leather_drum", skin, .8), L("Wood_door_l", dl, .35), L("Wood_door_r", dr, .35)]

@D_("chinese/architecture/buildings/house_courtyard_chinese")
def house_courtyard_chinese():
    X, ZF, ZB = 5.9, 2.0, -2.6
    stone = [bx("plat0", -6.4, 6.4, 0, .25, -3.1, 3.0, MARBLE_D), bx("plat1", -6.3, 6.3, .24, .62, -3.0, 2.9, MARBLE),
             grp("steps", [bx("s0", -1.9, 1.9, 0, .21, 2.8, 3.7, MARBLE), bx("s1", -1.9, 1.9, 0, .42, 2.8, 3.36, MARBLE_D)]),
             grp("j", [box("j", [0, .43, 0], [.03, .5, 8], "#8d8b83")], mode="seam", blend=.03, repeat=lin(8, 1, 1, 1.5, 0, 0))]
    brick = [grp("side", [bx("s", X-.55, X, .6, 3.75, ZB, ZF+.45, BRICK)], mirror="x"), bx("back", -X+.3, X-.3, .6, 3.75, ZB, ZB+.4, BRICK),
             grp("dado", [bx("d", 1.72, X-.5, .6, 1.45, ZF-.25, ZF+.05, "#8a8c8a")], mirror="x"),
             grp("courses", [box("c", [0, 2.18, 0], [13, .025, 9], MORTAR)], mode="seam", blend=.02, repeat=lin(1, 13, 1, 0, .24, 0)),
             grp("corbel", [bx("a", X-.62, X+.08, 3.45, 3.62, ZF+.3, ZF+.62, "#8a8c8a"), bx("b", X-.64, X+.10, 3.61, 3.80, ZF+.3, ZF+.80, "#9a9c9a")], mirror="x")]
    wood = []
    for i, x in enumerate((1.6, 3.55, 5.3)):
        wood.append(grp(f"post{i}", [cyl("c", [x, 2.1, ZF+.22], .15 if i != 1 else .11, 3.0, LAC)], mirror="x"))
        stone.append(grp(f"pb{i}", [cyl("c", [x, .70, ZF+.22], .24, .18, MARBLE_D, round=.3)], mirror="x"))
    wood += [bx("beam", -X+.1, X-.1, 3.35, 3.62, ZF+.02, ZF+.36, LAC), bx("plate", -X+.1, X-.1, 3.74, 3.92, ZF, ZF+.5, LAC_D), bx("head", -1.62, 1.62, 2.95, 3.1, ZF-.1, ZF+.1, LAC)]
    paint = [bx("frieze", -X+.3, X-.3, 3.60, 3.78, ZF, ZF+.28, PAINT), grp("blk", [box("b", [0, 3.69, ZF+.34], [.28, .16, .18], PAINT_L)], repeat=lin(17, 1, 1, .62, 0, 0))]
    for s in (-1, 1):
        a, b = sorted((s*1.72, s*(X-.52)))
        wood.append(grp(f"win{s}", [bx("frame", a, b, 1.42, 3.36, ZF-.18, ZF-.02, LAC), bx("hole", a+.14, b-.14, 1.58, 3.20, ZF-1, ZF+1, LAC, mode="sub")]))
        wood.append(bx(f"mul{s}", (a+b)/2-.07, (a+b)/2+.07, 1.5, 3.3, ZF-.16, ZF-.0, LAC))
        for j, (p, q) in enumerate(((a+.12, (a+b)/2-.05), ((a+b)/2+.05, b-.12))):
            wood.append(lattice(f"lat{s}{j}", p, q, 1.56, 3.22, ZF-.10, "#9a4032", 4, 5))
        wood.append(bx(f"dark{s}", a+.1, b-.1, 1.5, 3.3, ZF-.30, ZF-.20, "#33201c"))
        c0, c1 = sorted((s*1.02, s*1.5))
        wood.append(bx(f"side{s}", c0-.04, c1+.04, .6, 3.0, ZF-.14, ZF-.02, LAC))
        wood.append(lattice(f"slat{s}", c0+.02, c1-.02, 1.5, 2.8, ZF+.0, "#9a4032", 2, 5))
    wood += [bx("over", -1.55, 1.55, 3.05, 3.4, ZF-.2, ZF-.1, "#33201c"), lattice("fan", -.95, .95, 3.02, 3.38, ZF-.05, LAC, 6, 2), bx("sill", -1.05, 1.05, .6, .76, ZF-.15, ZF+.08, LAC_D)]
    dl, dr, parts = door_leaves(.99, .74, 2.98, ZF-.08, DOORL, "#a8763f")
    RX, B, H, YE = 6.15, 3.3, 1.9, 3.95
    Y = lambda z: YE+H*max(0, 1-z/B)**1.5
    zs = [0, .7, 1.45, 2.3, B]
    front = []
    for i, (za, zb) in enumerate(zip(zs, zs[1:])):
        ya, yb = Y(za), Y(zb)
        front.append(box(f"pan{i}", R([0, (ya+yb)/2-.07, (za+zb)/2]), R([2*RX, .14, math.hypot(zb-za, yb-ya)+.04]), TILE_D, rotate=[r4(math.degrees(math.atan2(ya-yb, zb-za))), 0, 0]))
    rows = []
    for i in range(14):
        x = .23+.455*i
        rows.append(spl(f"row{i}", [(r4(x), r4(Y(z)+.03), r4(z), .09) for z in (.05, .7, 1.45, 2.3, B+.04)], TILE_L if i % 2 else TILE))
        rows.append(cyl(f"end{i}", R([x, Y(B)+.02, B+.05]), .12, .08, TILE, axis="z", round=.12))
    rows.append(spl("desc", [(RX-.05, r4(Y(z)+.16), r4(z), .14) for z in (.05, .7, 1.45, 2.3, B)], TILE_L))
    rows.append(spl("desc_tip", [(RX-.05, r4(Y(B)+.16), B, .14), (RX-.05, r4(Y(B)+.30), B+.14, .09), (RX-.05, r4(Y(B)+.46), B+.14, .05)], TILE_L))
    front.append(grp("rows", rows, mirror="x"))
    front.append(bx("lip", -RX, RX, YE-.17, YE-.03, B-.14, B+.02, TILE_D))
    tile = [grp("slopes", front, mirror="z"), bx("ridge", -RX+.1, RX-.1, YE+H-.1, YE+H+.22, -.13, .13, TILE), bx("ridge_top", -RX+.05, RX-.05, YE+H+.21, YE+H+.32, -.17, .17, TILE_L)]
    tile.append(grp("ridge_ends", [bx("b", RX-.32, RX+.04, YE+H-.05, YE+H+.40, -.17, .17, TILE), spl("h", [(RX-.12, YE+H+.34, 0, .13), (RX-.02, YE+H+.62, 0, .09), (RX-.14, YE+H+.76, 0, .06), (RX-.3, YE+H+.68, 0, .04)], TILE_L)], mirror="x"))
    rw = [grp("eaves", [grp("raft", [box("r", [0, YE-.20, 2.85], [.13, .16, .85], LAC)], repeat=lin(25, 1, 1, .47, 0, 0)), bx("purlin", -RX+.2, RX-.2, YE-.34, YE-.22, 2.35, 2.55, "#6e4630")], mirror="z")]
    fill = []
    y = 3.74; k = 0
    while y < YE+H-.1:
        top = y+.2
        z = B*(1-(max(0, top-YE)/H)**(1/1.5))-.04
        z = max(.16, z)
        fill.append(bx(f"g{k}", X-.5, X-.06, y, top+.02, -min(2.6, z), min(2.45, z), BRICK)); y = top; k += 1
    stone_gable = [grp("gable_fill", fill, mirror="x")]
    brick += stone_gable
    about = ("Mass: a one storey grey brick house 13 m wide on a stone platform with steps: brick gable walls with stepped tops, grey stone dado, red posts on stone drums, a painted beam, two wide lattice windows, a double panelled door with lattice sidelights and a grey tiled roof with curved slopes and ridge ends.")
    tg = tags("house", ["courtyard house", "chinese house", "brick house", "siheyuan hall", "grey tile house"], "ground",
              {"Stone": {"material": "marble", "hollow": True}, "Brick": {"material": "brick", "hollow": True}, "Wood": lum(hollow=True), "Wood_beam": PAINTED, "Tile": {"material": "roof_tile", "hollow": True}, "Wood_roof": lum(hollow=True), "Wood_door_l": lum(), "Wood_door_r": lum()},
              setting=["home", "town", "village"], parts=parts)
    return about, tg, [L("Stone", stone, .75), L("Brick", brick, .9), L("Wood", wood, .4), L("Wood_beam", paint, .6), L("Tile", tile, .6), L("Wood_roof", rw, .6), L("Wood_door_l", dl, .4), L("Wood_door_r", dr, .4)]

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
