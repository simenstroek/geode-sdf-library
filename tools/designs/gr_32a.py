"""Sheet 32 rows 1-2: sweets."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

T = {"mount": "surface", "setting": ["kitchen"]}
def turn(n, kids, at, yaw=0, tilt=0, roll=0, **k):
    g = grp(n, kids, at=P(*at), **k); g["rotate"] = [tilt, yaw, roll]; return g
def sugar(shapes, rough=.22, name="Sugar"): return layer(name, "sugar", shapes, rough=rough)


@piece("candy_corn")
def candy_corn():
    # kernel 26 mm long, 16 wide, 10 thick; four lying in a touching group
    W, O, Y = "#f6f0df", "#f08a24", "#f7cc3a"
    def kernel(n, x, z, yaw, y=.0049):
        out = [(-.0022, 0), (.0022, 0), (.0042, .002), (.0081, .0195), (.0072, .0237), (.0035, .026), (-.0035, .026), (-.0072, .0237), (-.0081, .0195), (-.0042, .002)]
        def band(nm, y0, y1, c, th):
            return grp(nm, [poly("o", [(x, y-.013) for x, y in out], -th, th, c, soft=.0022), bx("cut", -.02, .02, y0-.013, y1-.013, -.02, .02, c, mode="intersect", blend=.0005)])
        k = [band("tip", -.002, .0087, W, .0047), band("mid", .0085, .0181, O, .005), band("base", .0179, .028, Y, .0048)]
        return turn(n, [turn("lay", k, [0, 0, 0], tilt=90)], [x, y, z], yaw=yaw)
    ks = [kernel("a", -.0165, .0075, -78), kernel("b", -.0085, -.018, 192), kernel("c", .001, -.001, 174), kernel("d", .0122, .0065, 162)]
    return "Four candy corns, white tip, orange middle, yellow base, lying together", [sugar(ks, .3)], T


@piece("rock_candy")
def rock_candy():
    # stick 19 cm with a wooden knob; crystal cluster 11 cm long, 4 cm thick
    r = random.Random(7); PINK = ["#ee9ac4", "#f3aecf", "#e88ab9", "#f7c0da"]
    def gem(n, p, d, s, c):
        yaw = math.degrees(math.atan2(d[0], d[2])); tilt = math.degrees(math.acos(max(-1, min(1, d[1]))))
        return turn(n, [turn("t", [crystal("k", [0, 0, 0], s*.62, s*1.5, c)], [0, 0, 0], tilt=tilt)], p, yaw=yaw)
    # built lying along x, axis at height 0, then tipped so knob and crystals both rest
    x0, x1 = -.015, .09
    core = [rod("core", [x0, 0, 0], [x1, 0, 0], .0115, PINK[0], round_=1)]
    gems = []
    n = 13
    for i in range(n):
        x = x0+.003+(x1-x0-.004)*i/(n-1)
        for j in range(6):
            a = math.radians(j*60+(i % 2)*30+r.uniform(-10, 10)); d = [r.uniform(-.35, .35), math.cos(a), math.sin(a)]
            l = math.hypot(*d); d = [q/l for q in d]
            gems.append(gem(f"g{i}_{j}", [x+r.uniform(-.002, .002), .008*math.cos(a), .008*math.sin(a)], d, r.uniform(.0065, .0095), r.choice(PINK)))
    for j, d in enumerate([(1, 0, 0), (.8, .5, .3), (.8, -.5, -.3), (.8, .2, -.6), (.8, -.2, .6)]):
        l = math.hypot(*d); gems.append(gem(f"end{j}", [x1, 0, 0], [q/l for q in d], .009, PINK[j % 4]))
    st = [rod("stick", [-.085, 0, 0], [x0+.02, 0, 0], .0038, "#d9b47c"), ball("knob", [-.089, 0, 0], .022, "#c9985c")]
    ang = math.degrees(math.atan2(.019-.011, .15)); lift = .011+.089*math.sin(math.radians(ang))
    mk = lambda n, k: turn(n, [turn("t", k, [0, 0, 0], roll=ang)], [0, lift, 0], yaw=95)
    return "Rock candy: pink sugar crystals grown on a wooden stick with a knob end", [sugar([mk("candy", core+gems)], .12), layer("Wood", "lumber", [mk("stick", st)])], T


@piece("gummy_bears")
def gummy_bears():
    # bear 23 mm high; a little pile of seven
    def bear(n, c, at, yaw=0, tilt=0, roll=0):
        b = .0022
        k = [ball("body", [0, .0092, 0], [.012, .0125, .0092], c),
             ball("head", [0, .0176, .0002], [.0104, .0096, .0088], c, blend=.0012),
             ball("ear", [.0042, .0216, 0], [.0042, .0042, .0036], c, blend=.0008, mirror="x"),
             ball("muzzle", [0, .0164, .0042], [.0048, .0036, .0036], c, blend=.0008),
             ball("arm", [.0064, .0114, .0022], [.0046, .0058, .005], c, blend=.001, mirror="x"),
             ball("leg", [.0047, .0034, .0016], [.0058, .0068, .0082], c, blend=.0012, mirror="x"),
             ball("eye", [.0021, .0188, .0047], .0016, c, mode="sub", mirror="x")]
        return turn(n, k, at, yaw=yaw, tilt=tilt, roll=roll)
    R, O, Y, G = "#d62f3c", "#f5871f", "#f7c325", "#6fbf2e"
    bs = [bear("a", R, [-.0165, 0, -.008], 18, -6), bear("b", O, [-.0005, .001, -.011], 0, -8), bear("c", Y, [.0165, 0, -.007], -20, -5, -6),
          bear("d", G, [-.0135, .002, .0085], 22, -16, 8), bear("e", R, [.0145, .002, .0085], -24, -14, -6),
          bear("f", Y, [.0005, .0046, .0185], 4, -78), bear("g", O, [.0015, .008, -.0025], -8, -20)]
    return "Gummy bears: seven in red, orange, yellow and green in a small pile", [sugar(bs, .1)], T


def catmull(pts, step):
    out = []
    P_ = [pts[0], *pts, pts[-1]]
    for i in range(1, len(P_)-2):
        a, b, c, d = P_[i-1:i+3]
        for k in range(40):
            t = k/40
            out.append([.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(3)])
    out.append(list(pts[-1])); res = [out[0]]
    for p in out:
        if math.dist(p, res[-1]) >= step: res.append(p)
    return res
def hexc(a, b, t): return "#" + "".join(f"{round(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t):02x}" for i in (1, 3, 5))
def grad(cols, t):
    t = min(max(t, 0), .999)*(len(cols)-1); i = int(t); f = min(max((t-i-.3)/.4, 0), 1); return hexc(cols[i], cols[i+1], f)


@piece("gummy_worms")
def gummy_worms():
    # worms 11 cm long, 9 mm thick, ringed; four crossing in a heap
    TE, OR, RE, YE = "#1c9aa6", "#f39a1e", "#d8303a", "#f6cf2e"
    r = .0054
    def worm(n, pts, cols):
        ps = catmull(pts, .0033); m = len(ps)
        return [ball(f"{n}{i}", P(*p), P(*[2*r*(.82 if i in (0, m-1) else 1)]*3)[0], grad(cols, i/(m-1))) for i, p in enumerate(ps)]
    low, hi = r, .0128
    ws = [*worm("a", [(-.048, low, -.012), (-.025, low, -.016), (0, low, -.004), (.02, low, .008), (.048, low, .016)], [TE, RE, OR, RE]),
          *worm("b", [(-.046, low, .016), (-.02, low+.001, .012), (-.004, hi, -.004), (.018, low+.002, -.018), (.046, low, -.01)], [YE, OR, YE]),
          *worm("c", [(-.012, low, .036), (.006, low, .022), (.012, hi, .006), (.003, hi, -.012), (.012, low+.003, -.028), (.033, low, -.033)], [TE, YE, RE, OR]),
          *worm("d", [(-.04, low, -.03), (-.02, low, -.02), (-.026, hi-.002, -.002), (-.02, low+.001, .018), (-.038, low, .03)], [RE, OR, TE])]
    return "Gummy worms: four ringed two-colour worms crossing each other", [sugar(ws, .1)], T


@piece("butterscotch")
def butterscotch():
    # drops 23 mm across, 11 mm high, a dimple on top; seven together
    C = ["#e2992e", "#e9a63c", "#d98e24"]
    def drop(n, x, y, z, c, tilt=0, roll=0):
        return turn(n, [lathe("d", [0, 0, 0], [[.0065, -.0055], [.0101, -.0042], [.0115, 0], [.0103, .0037], [.0076, .0054], [.005, .0057]], c),
                        ball("dent", [0, .0098, 0], [.0115, .0105, .0115], "#c67c1a", mode="sub", blend=.0012)], [x, y, z], tilt=tilt, roll=roll)
    ds = [drop("m", 0, .0085, 0, C[1], 9)]
    for i in range(6):
        a = math.radians(i*60+5)
        ds.append(drop(f"r{i}", .0218*math.cos(a), .0055, .0218*math.sin(a), C[i % 3]))
    return "Butterscotch drops: seven round amber sweets with a dimple", [sugar(ds, .12)], T


@piece("marzipan")
def marzipan():
    # marzipan fruits about 3 to 5 cm: strawberry, two oranges, pear
    GR = "#4f8c2c"; OR = "#f08419"
    straw = [lathe("body", [0, 0, 0], [[.003, 0], [.0075, .003], [.0135, .012], [.0172, .022], [.0168, .028], [.013, .033], [.004, .0348]], "#d4292e")]
    rr = [(.0045, .0092, 5), (.0115, .014, 8), (.0188, .0163, 9), (.0262, .0171, 9)]
    for j, (y, rad_, n) in enumerate(rr):
        for i in range(n):
            a = 2*math.pi*(i+.5*(j % 2))/n
            straw.append(ball(f"s{j}_{i}", P((rad_+.0005)*math.sin(a), y, (rad_+.0005)*math.cos(a)), [.0024, .0030, .0024], "#f2c14a", mode="sub"))
    cap = [turn("sep", [ball("l", [0, 0, .0092], [.0062, .003, .019], GR)], [0, .0355, 0], yaw=i*60+10, tilt=10) for i in range(6)]
    cap.append(rod("stem", [0, .033, 0], [.001, .041, 0], .0016, GR, round_=.5))
    s = turn("strawberry", straw+cap, [-.026, .001, .012], tilt=6, roll=-7)
    def orange(n, x, z):
        return turn(n, [ball("o", [0, .0165, 0], [.0345, .033, .0345], OR, blend=0), ball("navel", [0, .0336, 0], .0055, "#d86f10", mode="sub"),
                        *[turn(f"l{i}", [ball("l", [0, 0, .0028], [.0025, .0018, .0058], GR)], [0, .0318, 0], yaw=i*72) for i in range(5)]], [x, 0, z])
    pear = [lathe("p", [0, 0, 0], [[.007, 0], [.0135, .0025], [.0172, .008], [.0184, .014], [.0172, .021], [.014, .027], [.0108, .033], [.009, .039], [.0072, .0445], [.004, .0475], [.001, .0484]], "#cfcb45"),
            rod("stem", [0, .046, 0], [.003, .058, .001], .0017, "#7a5128", round_=.6)]
    return "Marzipan fruits: strawberry, two oranges and a pear", [sugar([s, orange("o1", -.002, -.02), orange("o2", .009, .019), turn("pear", pear, [.031, 0, -.009], roll=-4)], .6)], T


@piece("nougat")
def nougat():
    # bar 9 x 3.2 x 4.5 cm, almonds showing as cut ovals in every face
    C = "#f3ead6"; X, H, Z = .045, .032, .0225
    bar = [bx("bar", -X, X, 0, H, -Z, Z, C, round=.12)]
    r = random.Random(3); rim, mid = [], []
    def nut(face, u, v, w, h, a):
        i = len(rim)
        for lst, s, d, c in ((rim, 1, .0004, "#b57a3c"), (mid, .62, .0007, "#e8cd94")):
            if face == "top": g = turn(f"n{i}", [ball("b", [0, 0, 0], [w*s, .002, h*s], c)], [u, H-.001+d, v], yaw=a)
            elif face in ("front", "back"): sg = 1 if face == "front" else -1; g = turn(f"n{i}", [ball("b", [0, 0, 0], [w*s, h*s, .002], c)], [u, v, sg*(Z-.001+d)], roll=a)
            else: sg = 1 if face == "right" else -1; g = turn(f"n{i}", [ball("b", [0, 0, 0], [.002, h*s, w*s], c)], [sg*(X-.001+d), v, u], tilt=a)
            lst.append(g)
    for u, v, a in [(-.033, -.009, 20), (-.02, .010, -40), (-.006, -.011, 65), (.007, .006, 10), (.02, -.01, -25), (.033, .009, 50), (-.035, .012, -10), (.035, -.012, 80), (-.01, .013, 0)]:
        nut("top", u, v, r.uniform(.012, .015), r.uniform(.0085, .01), a)
    for f in ("front", "back"):
        for u, v, a in [(-.033, .011, 30), (-.022, .022, -20), (-.009, .01, 50), (.004, .022, 10), (.016, .009, -35), (.028, .021, 25), (.036, .009, -5)]:
            nut(f, u, v, r.uniform(.0115, .0145), r.uniform(.0085, .01), a)
    for f in ("left", "right"):
        for u, v, a in [(-.01, .011, 25), (.008, .022, -30), (.012, .008, 60)]: nut(f, u, v, .012, .009, a)
    return "Nougat bar: cream white block with almonds showing in its cut faces", [sugar(bar, .45), layer("Fruit", "fruit", rim+mid, rough=.55)], T


@piece("turkish_delight")
def turkish_delight():
    # cubes 28 mm, dusted: four below, one on top
    s = .028
    def cube(n, x, y, z, yaw, c, top):
        return turn(n, [box("c", [0, s/2, 0], [s, s, s], c, round=.42), box("dust", [0, s-.0042, 0], [s*.86, .0092, s*.86], top, round=.7, blend=.005)], [x, y, z], yaw=yaw)
    cs_ = [cube("l", -.030, 0, .002, 12, "#f8e3a6", "#fdf4da"), cube("f", .0, 0, .018, -28, "#f4bcc4", "#fce6e8"), cube("r", .030, 0, -.004, 8, "#f3b6ba", "#fbe4e5"),
           cube("b", -.002, 0, -.016, 20, "#f9f0de", "#fefcf6"), cube("t", -.001, .0272, .001, 32, "#f9e7ae", "#fdf6e0")]
    return "Turkish delight: five soft sugar-dusted cubes, rose and lemon, one on top", [sugar(cs_, .75)], T


@piece("hard_candy")
def hard_candy():
    # boiled sweets 26 x 19 x 12 mm, ovals with a pressed ridge; six together
    def sweet(n, x, z, yaw, c, y=.006, tilt=0, roll=0):
        return turn(n, [ball("b", [0, 0, 0], [.027, .0125, .020], c), ball("hollow", [0, .0098, 0], [.019, .0095, .012], c, mode="sub", blend=.001),
                        ball("boss", [0, .0036, 0], [.011, .0048, .0052], c, blend=.0012)], [x, y, z], yaw=yaw, tilt=tilt, roll=roll)
    ss = [sweet("purple", -.024, -.011, 25, "#8a2a72", .0062), sweet("green", -.001, -.0205, -10, "#4fae2c"), sweet("orange", -.002, -.0015, -35, "#ee7518", .0078, 7),
          sweet("red", .0235, -.005, 15, "#d2222e"), sweet("red2", -.022, .012, -8, "#d8263c"), sweet("yellow", .0055, .0185, 20, "#e9c322")]
    return "Hard candy: six glossy oval boiled sweets in purple, green, orange, red and yellow", [sugar(ss, .06)], T


@piece("candy_necklace")
def candy_necklace():
    # candy beads 10 mm on a string, doubled: outer loop 13 cm, inner 9 cm
    COL = ["#f5a9bd", "#f8e08a", "#a9d8ee", "#bfe3a8", "#f9bf8e", "#d3bce8"]
    beads, string = [], []
    def loop(tag, cx, cz, R, start):
        n = int(2*math.pi*R/.0089); da = 2*math.pi/n
        for i in range(n):
            a = i*da; p = (cx+R*math.cos(a), .0064, cz+R*math.sin(a)); t = (-math.sin(a), 0, math.cos(a)); h = .0043
            beads.append(rod(f"{tag}{i}", [p[j]-t[j]*h for j in range(3)], [p[j]+t[j]*h for j in range(3)], .0064, COL[(i*1+start+(i//7)) % 6], round_=.7))
        string.append(torus(f"{tag}s", [cx, .0064, cz], R, .0012, "#f4f2ec"))
    loop("o", 0, 0, .064, 0); loop("i", -.0088, .002, .043, 2)
    tie = [bent("tie", [(.032, .01, -.012), (.047, .016, -.024), (.059, .013, -.040), (.052, .008, -.0372)], .0012, "#f4f2ec", f=.01)]
    return "Candy necklace: pastel candy beads on an elastic, coiled twice", [sugar(beads, .45), layer("Cotton", "cotton", string+tie)], T


@piece("bubble_gum")
def bubble_gum():
    # gumballs 25 mm; a group of eight below, two on top
    d = .025
    def g(n, x, y, z, c): return ball(n, [x, y, z], d, c)
    bs = [g("a", -.036, d/2, .001, "#ee8a1e"), g("b", -.0125, d/2, -.004, "#1e72c8"), g("c", .0115, d/2, .000, "#f08a1c"), g("d", .036, d/2, -.003, "#ec6aa4"),
          g("e", -.024, d/2, .0175, "#ea5f9c"), g("f", .0, d/2, .019, "#f6cc1c"), g("g", .024, d/2, .018, "#1a78c4"),
          g("h", -.012, d/2, -.027, "#2c9c45"), g("i", .0118, d/2, -.0262, "#f2c41e"), g("j", .0002, .0298, -.0165, "#d4242c")]
    return "Bubble gum balls: ten bright round gumballs heaped together", [sugar(bs, .08)], T


@piece("sprinkles")
def sprinkles():
    # a small heap 7 cm across of rods 8 mm long
    COL = ["#f4efe4", "#e8557a", "#f39a2c", "#f6d23c", "#35a9c4", "#f4efe4", "#e9789c"]
    r = random.Random(11); R, H = .027, .0125
    hh = lambda d: H*max(0, 1-(d/R)**2)
    core = [lathe("core", [0, 0, 0], [[R*.88, 0], [R*.82, H*.27], [R*.6, H*.6], [R*.33, H*.86], [.002, H*.96]], "#eac9a6")]
    rods = []
    for i in range(112):
        d = R*math.sqrt((i+.5)/112)*1.04; a = i*2.39996+r.uniform(-.2, .2); yaw = r.uniform(0, math.pi)
        x, z = d*math.cos(a), d*math.sin(a); y = max(hh(d)+.0004, .0012); h = .005
        ux, uz = math.cos(yaw)*h, math.sin(yaw)*h
        ya = max(hh(math.hypot(x-ux, z-uz))+.0004, .0012); yb = max(hh(math.hypot(x+ux, z+uz))+.0004, .0012)
        rods.append(rod(f"s{i}", [x-ux, ya, z-uz], [x+ux, yb, z+uz], .00135, COL[i % 7], round_=.8))
    for i, a in enumerate((.3, 1.5, 2.2, 3.4, 4.3, 5.2, 5.9)):
        c, s = math.cos(a), math.sin(a)
        rods.append(rod(f"stray{i}", [R*.9*c, .0012, R*.9*s], [R*.9*c+.0085*math.cos(a+.3), .0012, R*.9*s+.0085*math.sin(a+.3)], .00135, COL[(i+1) % 5], round_=.8))
    return "Sprinkles: a small heap of many-coloured sugar rods", [sugar(core+rods, .35)], T


@piece("honeycomb")
def honeycomb():
    # square of comb 10 x 3.8 x 7.5 cm, six-sided cells cut into the top, cell walls showing on the sides
    C, IN, DK = "#f8cc55", "#d28f1c", "#eaa82c"
    X, H, Z = .05, .038, .037
    w = .0105; dz = w*math.sqrt(3)/2
    comb = [bx("block", -X, X, 0, H, -Z, Z, C, round=.06)]
    def cell(n, x, z): return S("polygon", n, [x, H, z], [.0105, .019, .0105], IN, points=6, mode="sub", rotate=[0, 30, 0])
    rows = 8
    for j in range(rows):
        z = (j-(rows-1)/2)*dz; odd = j % 2
        m = 9 if not odd else 8
        for i in range(m):
            comb.append(cell(f"c{j}_{i}", (i-(m-1)/2)*w, z))
    for i in range(12):
        x = -X+.0046+i*(2*X-.0092)/11
        comb.append(rod(f"f{i}", [x, .004, Z+.0012], [x, H+.002, Z+.0012], .0028, DK, mode="sub", round_=.6))
        comb.append(rod(f"b{i}", [x, .004, -Z-.0012], [x, H+.002, -Z-.0012], .0028, DK, mode="sub", round_=.6))
    for i in range(9):
        z = -Z+.0046+i*(2*Z-.0092)/8
        comb.append(rod(f"l{i}", [-X-.0012, .004, z], [-X-.0012, H+.002, z], .0028, DK, mode="sub", round_=.6))
        comb.append(rod(f"r{i}", [X+.0012, .004, z], [X+.0012, H+.002, z], .0028, DK, mode="sub", round_=.6))
    for i, (x, z, d) in enumerate([(-X, -Z, .022), (X, -Z*.4, .014), (X*.3, Z, .012)]):
        comb.append(ball(f"ragged{i}", [x, H+.003, z], [d, d*.8, d], DK, mode="sub", blend=.002))
    return "Honeycomb: a square cut of wax comb with six-sided cells", [layer("Wax", "wax", comb, rough=.3)], T


def hull(pts):
    pts = sorted(pts)
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts)+half(pts[::-1])


@piece("maple_candy")
def maple_candy():
    # pressed maple leaves 42 mm, 10 mm thick; five together
    C, V = "#e3b272", "#c28a4c"; th = .0115
    def mir(p): return [(-x, y) for x, y in p]
    mid = [(-.0045, -.004), (.0045, -.004), (.006, .010), (-.006, .010)]
    tip = [(0, .002), (.0095, .0125), (.0035, .0125), (0, .021), (-.0035, .0125), (-.0095, .0125)]
    side = [(0, -.004), (.012, -.002), (.0205, .0085), (.013, .0075), (.0125, .0125), (0, .005)]
    low = [(0, -.006), (.012, -.013), (.0115, -.006), (.015, -.003), (0, .004)]
    def leaf(n, x, y, z, yaw):
        parts = [mid, tip[:1]+[tip[1], tip[3], tip[5]], side, mir(side), low, mir(low)]
        k = [poly(f"p{i}", hull(p), 0, th, C, soft=.002) for i, p in enumerate(parts)]
        k.append(rod("stem", [0, -.004, th/2], [0, -.012, th/2], .003, C, round_=.5))
        for i, (a, b) in enumerate([((0, -.008), (0, .016)), ((0, -.002), (.015, .007)), ((0, -.002), (-.015, .007)), ((0, -.003), (.009, -.0095)), ((0, -.003), (-.009, -.0095))]):
            k.append(rod(f"v{i}", [*a, th+.0002], [*b, th+.0002], .0011, V, mode="sub", round_=1))
        return turn(n, [turn("lay", k, [0, 0, 0], tilt=-90)], [x, y, z], yaw=yaw)
    ls = [leaf("back", .001, 0, -.0195, 0), leaf("left", -.0245, .0004, .000, 32), leaf("right", .0245, .0002, -.001, -34), leaf("front", .001, .0012, .0175, -5)]
    return "Maple sugar candy: four pressed maple leaves with veins", [sugar(ls, .55)], T


@piece("smores")
def smores():
    # crackers 7 cm square: cracker, chocolate, squashed toasted marshmallow, cracker
    BR, HOLE, CH, W, TO = "#dca65c", "#b47a36", "#663720", "#f9f3e6", "#dfaa62"
    def cracker(n, y, yaw):
        k = [bx("c", -.035, .035, 0, .0085, -.035, .035, BR, round=.15)]
        for i in range(4):
            for j in range(4):
                k.append(ball(f"h{i}_{j}", [-.0225+i*.015, .0092, -.0225+j*.015], [.004, .0042, .004], HOLE, mode="sub"))
        k.append(bx("score", -.0006, .0006, .0076, .012, -.04, .04, HOLE, mode="sub"))
        return turn(n, k, [0, y, 0], yaw=yaw)
    choc = [bx("slab", -.030, .030, .0083, .0145, -.030, .030, CH, round=.2)]
    for i, (x, z, a, b) in enumerate([(-.012, .031, .017, .010), (.017, .029, .012, .009), (.031, .006, .010, .018), (-.030, -.008, .010, .016), (.006, -.030, .02, .010)]):
        choc.append(ball(f"melt{i}", [x, .0105, z], [a, .0072, b], CH, blend=.004))
    choc.append(rod("drip", [-.010, .012, .0345], [-.010, .0045, .0362], .003, CH, round_=1, blend=.003))
    mm = [lathe("m", [0, .0142, 0], [[.022, 0], [.0285, .003], [.0298, .0085], [.027, .0145], [.020, .0172]], W)]
    for i, (x, z, d) in enumerate([(.019, .019, .019), (-.022, .012, .016), (.010, -.024, .017), (-.012, .023, .015)]):
        mm.append(ball(f"ooze{i}", [x, .0205, z], [d, .0115, d], W, blend=.006))
    toast = [lathe("toast", [0, .0142, 0], [[.0296, .0097], [.0291, .0115], [.0273, .0147], [.0203, .0174]], TO),
             ball("char", [.012, .0235, .0262], [.022, .009, .008], "#b9783a", blend=.002)]
    return "S'mores: two graham crackers with chocolate and a soft toasted marshmallow", [
        layer("Bread", "bread", [cracker("bottom", 0, 0), cracker("top", .0305, 9)], rough=.75), layer("Chocolate", "chocolate", choc, rough=.25), sugar(mm+toast, .6)], T


@piece("marshmallow_cereal_bar")
def marshmallow_cereal_bar():
    # square 10 x 4.5 x 6.5 cm of puffed rice held in marshmallow
    r = random.Random(5); COL = ["#f7e4b4", "#f2dba6", "#faeac4"]
    X, H, Z = .047, .041, .030
    k = [bx("core", -X, X, .002, H, -Z, Z, "#eddcb0", round=.15)]
    def puff(p, flat):
        d = [r.uniform(.0105, .0135), r.uniform(.0075, .0095), r.uniform(.0085, .0105)]
        if flat == 0: d = [d[1], d[2], d[0]]
        k.append(turn(f"p{len(k)}", [ball("b", [0, 0, 0], d, r.choice(COL))], p, yaw=r.uniform(-30, 30) if flat == 1 else 0, roll=r.uniform(-35, 35) if flat == 2 else 0, tilt=r.uniform(-35, 35) if flat == 0 else 0))
    j = lambda: r.uniform(-.0026, .0026)
    for i in range(10):
        x = -X+.003+i*(2*X-.006)/9
        for q in range(6): puff([x+j(), H+j()*.6, -Z+.004+q*(2*Z-.008)/5+j()+(i % 2)*.0025*(1 if q < 5 else 0)], 1)
        for q in range(4):
            y = .0052+q*(H-.008)/3+(.0028 if i % 2 and q < 3 else 0)
            puff([x+j(), y+j()*.5, Z+j()*.6], 2); puff([x+j(), y+j()*.5, -Z+j()*.6], 2)
    for q in range(1, 5):
        for s in range(4):
            for sg in (-1, 1): puff([sg*(X+j()*.6), .0052+s*(H-.008)/3+j()*.5, -Z+.004+q*(2*Z-.008)/5+j()], 0)
    return "Marshmallow cereal bar: a square of puffed rice stuck together", [layer("Rice", "rice", k, rough=.65)], T


run(__file__)
