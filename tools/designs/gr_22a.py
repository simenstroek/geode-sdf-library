"""Sheet 22, rows 1 and 2: bakery."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

GOLD, BROWN, DEEP = "#e8ad55", "#bd7a30", "#995222"
PALE, CRUMB, WHITE = "#e9c581", "#f2dca9", "#f5ead0"
CHOC, COOKIE, CREAM = "#4a2718", "#52352a", "#f6f1e2"
FOOD = {"mount": "surface", "setting": ["kitchen"]}


def bread(shapes, name="Bread"): return layer(name, "bread", shapes, rough=.6)
def turn(n, kids, at, ry=0, **k): return grp(n, kids, at=P(*at), rotate=[0, ry, 0], **k)
def under(y=0, W=1.0): return bx("table", -W, W, y - W, y, -W, W, GOLD, mode="sub")   # flat where it lies
def disc(n, at, rx, h, rz, c, r=0, **k): return S("cylinder", n, P(*at), P(2*rx, h, 2*rz), c, round=r, **k)


@piece("breadstick")
def breadstick():
    # three breadsticks 24 cm, 2.4 cm thick: two crossed, one short broken one in front resting against them
    def stick(n, pts, r, marks):
        kids = [fine(n+"_s", [spl("dough", [[*p, rr] for p, rr in zip(pts, r)], "#eeb45c")], 10)]
        a, b = pts[0], pts[-1]; yaw = math.degrees(math.atan2(-(b[2]-a[2]), b[0]-a[0]))
        for i, t in enumerate(marks):
            j = t*(len(pts)-1); j0 = int(j); f = j-j0; p = [pts[j0][q]*(1-f)+pts[j0+1][q]*f for q in range(3)]
            rr = r[j0]*(1-f)+r[j0+1]*f
            kids.append(ball(f"score{i}", P(p[0], p[1]+rr*.74, p[2]), P(.040, rr*.85, .0085), "#f8dc9c", rotate=[0, round(yaw+26, 1), 0], blend=.002))
        return grp(n, kids)
    a = stick("long_a", [(-.115, .012, .050), (-.040, .0125, .020), (.040, .0125, -.012), (.115, .012, -.048)], [.0110, .0126, .0130, .0114], (.18, .39, .61, .82))
    b = stick("long_b", [(-.082, .012, .074), (-.028, .028, .030), (.030, .028, -.020), (.086, .012, -.074)], [.0110, .0128, .0125, .0112], (.2, .4, .6, .8))
    short = stick("broken", [(-.038, .0125, .064), (.004, .013, .050), (.048, .0126, .033), (.088, .012, .016)], [.0122, .0130, .0126, .0112], (.3, .55, .8))
    pith = ball("pith", [-.038, .0125, .064], [.014, .021, .022], "#f8e3ae", rotate=[0, 18, 0])
    pits = [ball(f"pit{i}", P(-.0455, y, z-.008), .006, "#f8e3ae", mode="sub", blend=.001) for i, (y, z) in enumerate([(.016, .071), (.009, .077)])]
    return "Three breadsticks, two crossed and a broken short one, pale score marks", [bread([a, b, grp("end", [short, pith, *pits])])], FOOD


@piece("banana_bread")
def banana_bread():
    # loaf 17 cm long (one slice gone), 10 cm wide, 9 cm high; a slice 1.8 cm leans in front of its cut end
    CR, IN = "#aa6026", "#e3b268"
    def body(n, L):
        return [bx(n+"_tin", -.047, .047, 0, .064, -L/2, L/2, CR, round=.012),
                S("cylinder", n+"_dome", [0, .061, 0], [.106, L, .054], CR, axis="z", round=.012, blend=.004)]
    cr = lambda n, pts: dict(fine(n, [spl("c", pts, "#d99a4c")], 10), mode="sub", blend=.0025)
    crack = [cr("crack", [[-.004, .0885, -.070, .0042], [.011, .0895, -.040, .0075], [-.008, .0900, -.008, .0055], [.009, .0900, .028, .0082], [-.004, .0885, .064, .0050]]),
             cr("branch1", [[.009, .0893, -.038, .0035], [.028, .084, -.026, .0030], [.033, .081, -.010, .0022]]),
             cr("branch2", [[-.008, .0896, -.006, .0035], [-.027, .085, .012, .0030], [-.030, .083, .034, .0022]])]
    loaf = grp("loaf", [*body("loaf", .17), *crack, bx("cut", -.07, .07, -.01, .11, .070, .12, IN, mode="sub")])
    holes = [ball(f"hole{i}", P(x, y, .070), P(d, d*.7, .004), "#b57a3a", mode="sub", blend=.001) for i, (x, y, d) in enumerate([(-.020, .030, .007), (.014, .048, .006), (.024, .022, .005), (-.006, .064, .005), (.000, .016, .006), (-.028, .052, .004)])]
    big = turn("main", [grp("l", [loaf, *holes])], [.020, 0, -.036], -34)
    t = .018
    slab = grp("slab", [grp("o", [bx("o", -.046, .046, 0, .060, -t/2, t/2, CR, round=.006), S("cylinder", "od", [0, .056, 0], [.102, t, .048], CR, axis="z", round=.004, blend=.003)]),
                        grp("i", [bx("i", -.039, .039, .007, .060, -t/2, t/2+.0014, IN, round=.0012), S("cylinder", "id", [0, .056, .0007], [.088, t+.0014, .037], IN, axis="z")]),
                        *[ball(f"h{i}", P(x, y, t/2+.0014), P(d, d*.7, .003), "#b57a3a", mode="sub", blend=.001) for i, (x, y, d) in enumerate([(-.018, .025, .006), (.012, .044, .007), (.020, .018, .005), (-.004, .060, .005)])]])
    sl = grp("slice", [grp("tilt", [slab], rotate=[-58, 0, 0])], at=[-.012, .0076, .074], rotate=[0, -14, 0])
    return "Banana bread loaf with a split crown, cut end showing the crumb, one slice in front", [bread([big, sl])], FOOD


@piece("challah")
def challah():
    # braided loaf 36 cm long, 15 cm wide, 10 cm high; one slice in front
    L, T = .175, .170
    def env(x): return max(1 - (abs(x)/(L+.012))**3.2, .06)**.5
    strands = []
    for k, c in enumerate(("#c26a20", "#d07d27", "#c87222")):
        pts = []
        for i in range(19):
            x = -L + 2*L*i/18; ph = 2*math.pi*(x/T) + 2*math.pi*k/3; e = env(x)
            pts.append([x, .040 + .019*math.sin(2*ph)*e, .040*math.sin(ph)*e, (.0295 + .0065*math.sin(2*ph))*e])
        strands.append(spl(f"strand{k}", pts, c, blend=.0015))
    core = spl("core", [[-.15, .034, 0, .012], [-.07, .038, 0, .027], [.07, .038, 0, .027], [.15, .034, 0, .012]], "#f4cc6c", blend=.004)
    braid = grp("braid", [fine("strands", strands + [core], 4), under(0)])
    loaf = turn("loaf", [braid], [0, 0, -.025], 12)
    def outline(n, y0, y1, g, c):
        y = (y0+y1)/2; h = y1-y0
        return grp(n, [disc("o", [0, y, 0], .064+g, h, .041+g, c, r=.002 if g == 0 else 0),
                       *[cyl(f"notch{i}", [x, y, z], .011-g, .05, c, mode="sub", round=0, blend=.006) for i, (x, z) in enumerate([(-.022, .047), (.022, .046), (-.004, -.048)])]])
    slab = grp("slab", [outline("crust", -.009, .009, 0, "#c0742a"), outline("crumb", -.005, .0104, -.0062, "#fbe7a8")])
    sl = grp("slice", [grp("tilt", [slab], rotate=[30, 0, 0])], at=[.052, .028, .056], rotate=[0, 16, 0])
    return "Challah: three braided strands with a glossy brown crust, one slice with pale yellow crumb", [bread([loaf, sl])], FOOD


@piece("cinnamon_roll")
def cinnamon_roll():
    # 10 cm across, 6 cm high: baked side, spiral band on top with cinnamon in its gap, thick set icing with runs
    W = "#f4e3d2"
    side = lathe("side", [0, 0, 0], [[.040, 0], [.0485, .008], [.051, .022], [.049, .036], [.044, .042]], "#e8ac58")
    fill = disc("filling", [0, .0415, 0], .043, .007, .043, "#9c5026", r=.002)
    def spiral(n, r0, r1, turns, y0, y1, rr0, rr1, c, m):
        pts = []
        for i in range(m):
            t = i/(m-1); a = 2*math.pi*turns*t; r = r0+(r1-r0)*t
            pts.append([r*math.cos(a), y0+(y1-y0)*t, r*math.sin(a), rr0+(rr1-rr0)*t])
        return fine(n, [spl(n+"s", pts, c)], 10)
    seam_ = dict(fine("outer_wrap", [spl("w", [[.051*cs(a), y, .051*sn(a), .0022] for a, y in ((-20, .040), (40, .032), (100, .024), (150, .012), (175, .004))], "#a85c28")], 10), mode="sub", blend=.002)
    coil = spiral("coil", .004, .041, 2.35, .052, .043, .0068, .0074, "#dc9440", 22)
    skin = spiral("icing_skin", .004, .041, 2.35, .0530, .0440, .0069, .0075, W, 22)
    blobs = grp("where", [ball(f"b{i}", P(x, .052, z), P(dx, .03, dz), W) for i, (x, z, dx, dz) in enumerate([(.024, .020, .050, .044), (-.030, .008, .034, .052), (.004, -.034, .050, .028), (.034, -.014, .030, .036), (-.006, .004, .024, .022), (-.014, .034, .036, .026)])], mode="intersect", blend=.002)
    ice = grp("icing", [skin, blobs])
    edge = [lathe("shoulder", [0, 0, 0], [[.0475, .0385], [.0490, .0430], [.0470, .0470], [.0420, .0490]], W)]
    drips = []
    for i, (a, low, w) in enumerate([(15, .022, .0085), (62, .008, .0080), (105, .030, .0095), (150, .018, .0075), (215, .026, .0085), (300, .024, .0090)]):
        x, z = cs(a), sn(a)
        drips.append(fine(f"drip{i}", [spl("d", [[x*.040, .0460, z*.040, w*.8], [x*.0475, .038, z*.0475, w*.85], [x*.0490, (low+.038)/2, z*.0490, w*.45], [x*.0495, low, z*.0495, w*.6]], W, blend=.003)], 10))
        drips[-1]["blend"] = .004
    spoke = [ball(f"flow{i}", P(.026*cs(a), .0515, .026*sn(a)), [.030, .009, .016], W, rotate=[0, -a, 0], blend=.004) for i, a in enumerate((40, 135, 250, 330))]
    return "Cinnamon roll: spiral of dough with cinnamon between the turns, thick white icing running down", [bread([grp("base", [side, seam_]), fill, coil]), layer("Sugar", "sugar", [ice, *edge, *drips], rough=.35)], FOOD


@piece("danish_pastry")
def danish_pastry():
    # 12 cm across, 3.5 cm high: one coiled band of laminated dough, raspberry filling in the gap between its turns
    pts = []
    for i in range(23):
        t = i/22; a = 1.0 + 2*math.pi*2.15*t; r = .004+.045*t
        pts.append([r*math.cos(a), .017+.001*(1-t), r*math.sin(a), .0068+.0042*t])
    coil = fine("coil", [spl("c", pts, "#eaa848")], 10)
    base = disc("base", [0, .006, 0], .047, .012, .047, "#cf8a34", r=.004)
    folds = []
    for i in range(30):
        t = .50 + .49*i/29; a = 1.0 + 2*math.pi*2.15*t; r = .004+.045*t
        folds.append(box(f"fold{i}", P(r*math.cos(a), .0285, r*math.sin(a)), [.022, .007, .0017], "#b9671f", rotate=[0, round(-math.degrees(a)+28, 1), 0], mode="sub", blend=.0012))
    jam = disc("jam", [0, .0155, 0], .034, .011, .034, "#b81f40", r=.003)
    tail = fine("tail", [spl("t", [[-.030, .013, .040, .0100], [-.047, .013, .027, .0115], [-.054, .012, .008, .0065]], "#d08a34")], 10)
    return "Danish pastry: coiled flaky dough with folds and red jam between the turns", [bread([base, grp("band", [coil, *folds]), tail]), layer("Fruit", "fruit", [jam], rough=.25)], FOOD


@piece("profiterole")
def profiterole():
    # 7 cm across, 7 cm high: split choux bun, piped cream between, chocolate zigzags over the top
    low = lathe("bottom", [0, 0, 0], [[.023, 0], [.031, .005], [.035, .013], [.033, .020], [.027, .024]], "#e8a850")
    cream = lathe("cream", [0, .021, 0], [[.029, 0], [.039, .005], [.035, .009], [.0375, .013], [.031, .019], [.022, .022]], "#fdf8ea")
    swirl = box("pipe", [0, .033, 0], [.014, .03, .0032], "#fdf8ea", rotate=[40, 0, 0], mode="sub", blend=.0025, repeat=rad(13, .039))
    cy, a, b = .044, .034, .0235
    top = ball("cap", [0, cy, 0], [2*a, 2*b, 2*a], "#ecae54")
    L = [(-.016, .058, .008, .026), (.018, .056, -.010, .028), (.006, .052, .022, .022)]
    lumps = [ball(f"lump{i}", P(x, y, z), P(d, d*.75, d), "#ecae54", blend=.006) for i, (x, y, z, d) in enumerate(L)]
    crown = grp("top", [top, *lumps, under(.036)])
    def surf(x, z):
        y = cy + b*math.sqrt(max(1-(x*x+z*z)/a**2, 0))
        for px, py, pz, d in L:
            q = 1-((x-px)**2+(z-pz)**2)/(d/2)**2
            if q > 0: y = max(y, py + d*.375*math.sqrt(q))
        return y + .0008
    lines = []
    paths = [[(-.031, .006), (-.015, .018), (.000, -.004), (.014, .016), (.030, -.002)], [(-.026, -.015), (-.008, .000), (.008, -.022), (.020, .000), (.022, .023)],
             [(-.006, -.030), (-.018, -.008), (-.004, .012), (-.010, .031)], [(.010, .032), (.006, .012), (.022, .006), (.031, .012)]]
    for i, path in enumerate(paths):
        pp = [((p[0]*(1-t)+q[0]*t), (p[1]*(1-t)+q[1]*t)) for p, q in zip(path, path[1:]) for t in (0, .5)] + [path[-1]]
        lines.append(fine(f"drizzle{i}", [spl("d", [[x, surf(x, z), z, .0024] for x, z in pp], "#54301c", blend=.001)], 10))
    for i, (x, z, low_) in enumerate([(-.010, .031, .034), (.030, .014, .037), (.022, .024, .036)]):
        lines.append(fine(f"run{i}", [spl("d", [[x, surf(x, z), z, .0024], [x*1.07, (surf(x, z)+low_)/2+.002, z*1.07, .0022], [x*1.08, low_, z*1.08, .0030]], "#54301c")], 10))
    return "Profiterole: split choux bun with a ridged swirl of cream and set chocolate zigzags", [bread([low, crown]), layer("Food_cream", "cheese", [grp("cr", [cream, swirl])], rough=.45), layer("Chocolate", "chocolate", lines, rough=.2)], FOOD


@piece("strudel")
def strudel():
    # roll 17 cm long, 9 cm wide, 6 cm high with cut ends; one cut piece 5 cm in front of it
    D, SUG = "#e8ac56", "#fbf6ec"
    def roll(n, L, slits):
        body = S("cylinder", "pastry", [0, .028, 0], [.064, L, .092], D, rotate=[0, 0, 90], round=.008)
        cap = S("cylinder", "dust", [0, .0292, 0], [.064, L-.012, .089], SUG, rotate=[0, 0, 90], round=.006)
        m = max(2, round(L/.016))
        edge = [ball(f"patch{i}", P(-L/2+L*(i+.5)/m, .064, (.006 if i % 2 else -.005)), P(.028, .044, .066 if i % 3 else .082), SUG, blend=.004) for i in range(m)]
        sugar = grp("sugar_cap", [cap, grp("edge", edge, mode="intersect", blend=.002)])
        cuts = [box(f"slit{i}", [x, .062, 0], [.009, .015, .048], "#c27a2e", rotate=[0, 26, 0], mode="sub", blend=.002, round=.004) for i, x in enumerate(slits)]
        ends = [S("cylinder", "mouth", [s*L/2, .028, 0], [.048, .018, .074], "#f4d088", rotate=[0, 0, 90], mode="sub") for s in (-1, 1)]
        shell_ = grp("shell", [body, sugar, *cuts, *ends, under(0)])
        fill = S("cylinder", "filling", [0, .028, 0], [.050, L-.016, .076], "#c88a3c", rotate=[0, 0, 90])
        bits = []
        for s in (-1, 1):
            for j, (y, z, d, c) in enumerate([(.033, -.022, .022, "#f7da8c"), (.019, -.005, .020, "#f0cc74"), (.040, .006, .018, "#e8b458"), (.022, .021, .022, "#f8de94"), (.040, .023, .012, "#96522a"), (.015, -.024, .012, "#96522a")]):
                bits.append(ball(f"apple{j}{s}", P(s*(L/2-.007), y, z), P(.013, d*.85, d), c, rotate=[j*31 % 50-25, 0, 0]))
        return grp(n, [shell_, fill, *bits])
    big = turn("main", [roll("big", .17, (-.04, .0, .04))], [-.022, 0, -.022], 66)
    small = turn("piece", [roll("small", .046, (.0,))], [.052, 0, .048], 66)
    return "Apple strudel: slit pastry roll dusted with sugar, apple filling at the cut ends, one cut piece", [bread([big, small])], FOOD


def triangle(n, pts, h, c, soft):
    """Flat prism, corners (x, z), from the table up."""
    q = sorted(pts, key=lambda p: math.atan2(p[1], p[0]))
    return grp(n, [poly("p", [(x, -z) for x, z in q][::-1], 0, h, c, soft=soft)], rotate=[-90, 0, 0])


@piece("turnover")
def turnover():
    # triangle 13 cm on the long side, 4 cm high, layered edges; a cut piece with filling against its right corner
    C, LAY = "#e9aa50", "#fbdc98"
    pts = [(-.070, .034), (.066, .030), (.020, -.060)]
    body = triangle("pastry", pts, .046, C, .006)
    dome = ball("dome", [.004, -.010, .002], [.176, .100, .148], C, mode="intersect", blend=.006)
    grooves = [grp(f"leaf{i}", [bx("slab", -.1, .1, y-.0012, y+.0012, -.1, .1, LAY), grp("keep", [triangle("in", [(x*.90, z*.90) for x, z in pts], .046, LAY, .006)], mode="sub")], mode="sub", blend=.001) for i, y in enumerate((.009, .018))]
    scores = [ball(f"score{i}", [x, .0385 - .004*abs(i-1), z], [.046, .010, .0055], "#bd7426", rotate=[0, 40, 0], mode="sub", blend=.002) for i, (x, z) in enumerate([(-.018, .006), (.004, -.004), (.024, -.012)])]
    crimp = [ball(f"crimp{i}", P(-.058+.0165*i, .008, .033-.0006*i), [.010, .022, .010], "#b86c22", mode="sub", blend=.002) for i in range(8)]
    main = turn("turnover", [grp("t", [body, dome, *grooves, *scores])], [-.026, 0, -.018], -8)
    def arch(n, w, h, L, c, y=0, **k):
        return grp(n, [S("cylinder", "a", [0, y, 0], [w, L, 2*h], c, axis="z", round=.003), bx("floor", -w, w, -1, y, -L, L, c, mode="sub")], **k)
    cut = grp("cut_piece", [arch("crust", .060, .036, .038, C),
                            arch("mouth", .046, .026, .012, "#f6cf84", y=.005, at=[0, 0, .019], mode="sub"),
                            bx("layer1", -.04, .04, .0125, .0143, -.017, .010, LAY, mode="sub"),
                            *[box(f"mark{i}", [0, .036, z], [.04, .005, .003], "#bd7426", rotate=[0, 25, 0], mode="sub", blend=.0015) for i, z in enumerate((-.008, .006))]])
    fill = arch("filling", .048, .028, .024, "#c4852f", y=.004, at=[0, 0, 0])
    apple = [ball(f"apple{i}", [x, y, .013], [d, d*.75, .007], c) for i, (x, y, d, c) in enumerate([(-.009, .012, .018, "#fbe096"), (.010, .017, .016, "#f4d27c"), (.001, .008, .012, "#9c5a28")])]
    piece_ = turn("half", [cut, fill, *apple], [.040, 0, .030], 18)
    return "Apple turnover: puffed triangle with flaky layered sides and scored top, a cut piece showing the apple", [bread([main, piece_])], FOOD


@piece("scone")
def scone():
    # two wedges 8 cm, 5 cm high, craggy domed golden tops, chocolate chips
    I, T = "#f6dc9e", "#e4a44a"
    def wedge(n, pts, chips):
        def slab(nm, k, y0, c):
            return grp(nm, [triangle("p", [(x*k, z*k) for x, z in pts], .06, c, .006),
                            ball("dome", [0, y0, 0], [.150*k, .070*k, .150*k], c, mode="intersect", blend=.008)])
        low = slab("body", 1, .002, I)
        humps = [(-.012, .030, .008, .028), (.012, .032, -.006, .026), (.004, .029, .016, .024)]
        mound = [ball(f"m{i}", P(x, y, z), P(d, d*.45, d), I, blend=.006) for i, (x, y, z, d) in enumerate(humps)]
        crust_ = grp("crust", [slab("c", 1.02, .0026, T),
                               *[ball(f"t{i}", P(x, y+.0012, z), P(d*1.04, d*.47, d*1.04), T, blend=.006) for i, (x, y, z, d) in enumerate(humps)],
                               grp("ragged", [bx("cap", -.1, .1, .027, .1, -.1, .1, T),
                                              *[ball(f"r{i}", P(x*.6, .027, z*.6), [.022, .012, .022], T, blend=.005) for i, (x, z) in enumerate(pts)]], mode="intersect", blend=.002)])
        nicks = [ball(f"n{i}", P(x, y, z), P(d, d*.55, d), "#eac882", mode="sub", blend=.003) for i, (x, y, z, d) in enumerate(
            [((pts[0][0]+pts[1][0])/2-.008, .016, (pts[0][1]+pts[1][1])/2, .012), ((pts[0][0]+pts[1][0])/2+.014, .009, (pts[0][1]+pts[1][1])/2, .010),
             (pts[1][0]*.5+pts[2][0]*.5, .012, pts[1][1]*.5+pts[2][1]*.5, .012), (.006, .0405, .006, .009), (-.014, .038, -.004, .008)])]
        dots = [ball(f"chip{i}", P(*c_), [.0095, .0075, .0095], "#4a261a") for i, c_ in enumerate(chips)]
        return grp(n, [grp("dough", [low, *mound, crust_, *nicks, under(0)]), *dots])
    a = [(-.056, .036), (.048, .040), (.008, -.056)]
    A = turn("big", [wedge("a", a, [(-.024, .012, .0370), (.012, .021, .0385), (-.004, .009, .0380), (.028, .013, .0390), (-.014, .0355, .014), (.018, .0365, -.004), (-.002, .033, .027), (.002, .037, -.022)])], [-.030, 0, -.006], 6)
    b = [(-.042, .030), (.042, .026), (.004, -.048)]
    B = turn("small", [wedge("b", b, [(-.016, .012, .0285), (.018, .020, .0272), (.003, .008, .0280), (.012, .0355, -.002), (-.012, .034, .010), (.002, .034, -.018)])], [.033, 0, .030], 34)
    return "Two craggy triangle scones with chocolate chips and golden tops", [bread([A, B])], FOOD


@piece("biscuit")
def biscuit():
    # american biscuit 7 cm across, 4.5 cm high; a split lower half with soft crumb, the whole one leaning on it
    S_, IN = "#f8e2ac", "#fcf0c8"
    def lumpy(n, h, y, m, R, d, c, a0=0):
        return [ball(f"{n}{i}", P(R*cs(a0+360*i/m), y+.0016*sn(i*137), R*sn(a0+360*i/m)), P(d, h, d), c, blend=.005) for i in range(m)]
    whole = grp("whole", [grp("sides", [lathe("dough", [0, 0, 0], [[.028, 0], [.034, .008], [.034, .032], [.028, .040]], S_),
                                        *lumpy("low", .019, .010, 9, .028, .017, S_), *lumpy("up", .019, .030, 8, .028, .018, S_, 22),
                                        torus("split", [0, .020, 0], .037, .0032, "#e8bc6c", mode="sub", blend=.003)]),
                          lathe("brown", [0, 0, 0], [[.031, .035], [.030, .040], [.025, .0435], [.012, .0455]], "#e8a448"),
                          ball("blister", [.008, .043, -.006], [.030, .009, .026], "#f0bc60", blend=.003),
                          ball("blister2", [-.012, .043, .010], [.022, .008, .018], "#d68c34", blend=.003)],
                at=[-.012, .022, -.010], rotate=[16, 0, 18])
    tufts = [ball(f"tuft{i}", P(x, .0195, z), P(d, .008, d*.8), IN, rotate=[0, i*47, 0], blend=.003) for i, (x, z, d) in enumerate([(.012, .010, .024), (.014, -.012, .020), (-.006, .016, .018), (-.008, -.008, .022), (.004, .000, .016)])]
    pits = [ball(f"pit{i}", P(x, .0232, z), P(d, .006, d*.7), "#f0d69c", mode="sub", blend=.002, rotate=[0, i*61, 0]) for i, (x, z, d) in enumerate([(.020, .002, .011), (.002, .022, .012), (.002, -.001, .009), (.016, .020, .008), (.012, -.022, .010)])]
    half = grp("half_body", [grp("b", [lathe("base", [0, 0, 0], [[.029, 0], [.035, .005], [.035, .013], [.031, .019]], S_), *lumpy("h", .016, .009, 9, .028, .017, S_),
                                       lathe("crumb", [0, 0, 0], [[.031, .016], [.030, .0205], [.022, .022]], IN), *tufts, *pits, under(0)])],
               at=[.026, 0, .016])
    return "Buttermilk biscuit: tall flaky one with a golden top leaning on a split half with pale crumb", [bread([half, whole])], FOOD


@piece("english_muffin")
def english_muffin():
    # 9.5 cm across, 3 cm high; one half open with a pat of butter, the whole one leaning on it
    SIDE = "#faecc4"
    def puck(n, h, r=.047):
        return lathe(n, [0, 0, 0], [[r-.009, 0], [r-.002, h*.14], [r, h*.4], [r-.0005, h*.68], [r-.004, h*.9], [r-.012, h]], SIDE)
    half = grp("open", [puck("base", .019), disc("toast", [0, .0184, 0], .039, .0024, .039, "#e8b461", r=.001),
                        *[ball(f"nook{i}", [x, .0198, z], [2*rx, .004, 2*rz], "#fadc9c", mode="sub", blend=.0012, rotate=[0, i*40, 0]) for i, (x, z, rx, rz) in enumerate([(.018, .016, .007, .005), (-.008, .024, .006, .004), (.026, -.010, .005, .007), (-.020, -.004, .008, .006), (.002, -.026, .006, .005), (-.022, .016, .004, .004), (.012, -.012, .005, .004)])]],
               at=[.026, 0, .020])
    butter = turn("pat", [bx("butter", -.015, .015, 0, .009, -.015, .015, "#fce68a", round=.003)], [.040, .0188, .028], 24)
    whole = grp("whole", [puck("w", .030),
                          disc("griddle", [0, .0296, 0], .034, .0024, .034, "#d69440", r=.001),
                          disc("centre", [.003, .0304, -.002], .018, .0024, .018, "#edbc68", r=.001),
                          disc("fleck", [-.012, .0300, .012], .009, .0024, .007, "#bf7a30", r=.001)],
                at=[-.022, .022, -.016], rotate=[20, 0, 20])
    return "English muffin: browned griddle faces and pale sides, one split half toasted with a pat of butter", [bread([half, whole]), layer("Butter", "butter", [butter], rough=.3)], FOOD


@piece("crumpet")
def crumpet():
    # 9 cm across, 2.4 cm high: straight sides, holes in the top, a pat of butter
    body = lathe("body", [0, 0, 0], [[.042, 0], [.0455, .004], [.0455, .020], [.042, .024]], "#f8dea0")
    top = disc("top", [0, .0232, 0], .0405, .003, .0405, "#ecb254", r=.001)
    def holes(n, R, m, d, a=0):
        return grp(n, [cyl("h", [0, .026, 0], d/2, .016, "#b9782c", mode="sub", repeat=rad(m, R), round=0)], rotate=[0, a, 0], mode="sub", blend=.0012) if False else cyl(n, [0, .026, 0], d/2, .016, "#c4852f", mode="sub", blend=.001, repeat=rad(m, R))
    cut = [holes("r1", .0125, 7, .0085), holes("r2", .0235, 13, .0082), holes("r3", .0342, 19, .0080)]
    cake = grp("cake", [body, top, *cut])
    foot = torus("foot_line", [0, .0045, 0], .0462, .0012, "#d9a455", mode="sub", blend=.001)
    butter = turn("pat", [bx("butter", -.0145, .0145, 0, .009, -.0145, .0145, "#fae48f", round=.003)], [.002, .0232, .001], 28)
    return "Crumpet: round griddle cake full of holes on top with a square of butter", [bread([grp("c", [cake, foot])]), layer("Butter", "butter", [butter], rough=.3)], FOOD


@piece("blueberry_muffin")
def blueberry_muffin():
    # 7.5 cm across, 8 cm high in a pleated paper case; a half muffin in front showing its crumb
    B = "#38395f"
    def case_(n):
        return grp(n, [lathe("paper", [0, 0, 0], [[.025, 0], [.033, .038]], "#d8c6a6"),
                       box("pleat", [0, .019, 0], [.006, .06, .0036], "#bfa883", rotate=[0, 45, 0], mode="sub", blend=.001, repeat=rad(26, .0312))])
    def top_(n):
        return [lathe("stump", [0, 0, 0], [[.026, .020], [.031, .040]], "#e8c178"),
                lathe("dome", [0, 0, 0], [[.031, .037], [.041, .041], [.042, .048], [.036, .060], [.024, .069], [.006, .073]], "#d69a45"),
                ball("knob", [.008, .066, -.004], [.034, .018, .032], "#e2ae5a", blend=.006)]
    def berries(pts, d=.0105): return [ball(f"berry{i}", P(*p), [d, d*.9, d], B) for i, p in enumerate(pts)]
    A = turn("whole", [case_("case"), *top_("t"), *berries([(-.004, .072, .016), (.020, .068, .006), (-.026, .060, .026), (.030, .044, .028), (.004, .074, -.002), (-.020, .066, .012), (.016, .063, .022), (-.006, .055, .0375), (.031, .056, -.004), (-.033, .052, .012), (.024, .049, .030), (-.012, .068, -.018), (.010, .050, -.038), (-.034, .051, -.016)])],
             [-.030, 0, .008], 40)
    face = "#fbe4aa"
    halfbody = grp("cut_body", [lathe("lower", [0, 0, 0], [[.025, 0], [.033, .038]], "#c9853a"), *top_("h"), bx("knife", -.07, .07, -.01, .1, .004, .07, face, mode="sub")])
    inner = grp("crumb_face", [lathe("lc", [0, 0, 0], [[.022, .004], [.029, .038]], face), lathe("dc", [0, 0, 0], [[.029, .036], [.037, .042], [.037, .048], [.031, .058], [.020, .065], [.006, .069]], face),
                               bx("slab", -.06, .06, -.01, .1, .001, .0052, face, mode="intersect")])
    dots = berries([(-.012, .018, .0045), (.012, .028, .0045), (-.020, .042, .0045), (.004, .047, .0045), (.022, .048, .0045), (-.006, .060, .0045), (.008, .012, .0045), (-.008, .033, .0045)], .0085)
    dots = [dict(d, size=[d["size"][0], d["size"][1], .0045]) for d in dots]
    H = turn("half", [halfbody, inner, *dots], [.024, 0, -.002], 44)
    return "Blueberry muffin in a pleated paper case, with a cut half showing crumb and berries", [bread([grp("whole_b", A["children"][1:], at=A["at"], rotate=A["rotate"]), H]), layer("Paper", "paper", [grp("liner", [A["children"][0]], at=A["at"], rotate=A["rotate"])])], FOOD


@piece("oatmeal_cookie")
def oatmeal_cookie():
    # 9 cm across, 1.7 cm thick, a bite out of it; a broken half lies against it
    C, D = "#dc9e50", "#b0702c"
    def cookie(n, r):
        return [lathe(n, [0, 0, 0], [[r-.005, 0], [r, .005], [r-.002, .010], [r-.012, .0140], [.012, .0160]], C),
                *[ball(f"{n}e{i}", P((r-.005)*cs(a), .0072, (r-.005)*sn(a)), [d, .012, d], C, blend=.004) for i, (a, d) in enumerate([(20, .018), (85, .016), (150, .019), (215, .015), (290, .017)])],
                *[ball(f"{n}lump{i}", P(x*r, .0138, z*r), P(d, .0065, d*.8), C, rotate=[0, i*53, 0], blend=.0025) for i, (x, z, d) in enumerate([(-.45, -.4, .018), (.15, .35, .020), (-.55, .25, .015), (.25, -.55, .016), (-.05, -.05, .022), (.45, .02, .014), (-.15, .65, .013), (-.7, -.1, .012)])]]
    def cracks(paths):
        return [dict(fine(f"crack{i}", [spl("c", [[x, .0172, z, .0020] for x, z in path], D)], 10), mode="sub", blend=.0018) for i, path in enumerate(paths)]
    bite = [cyl(f"bite{i}", [x, .008, z], r, .05, "#eec070", mode="sub", round=0) for i, (x, z, r) in enumerate([(.046, .012, .014), (.035, .031, .012), (.048, -.008, .011)])]
    main = grp("whole", [*cookie("c", .045), *cracks([[(-.040, -.004), (-.022, .003), (-.012, -.008), (.004, -.010)], [(.000, .042), (-.005, .026), (.008, .018)], [(.018, -.040), (.014, -.022), (.029, -.014)], [(-.028, .030), (-.018, .017), (-.027, .006)], [(.004, .008), (.018, .004), (.024, .014)], [(-.020, -.030), (-.006, -.024), (-.004, -.035)]]), *bite],
               at=[-.020, 0, -.014])
    brk = grp("broken", [*cookie("h", .040), bx("snap", -.09, -.004, -.01, .05, -.09, .09, "#eec070", mode="sub"), ball("jag", [-.004, .008, .010], [.016, .03, .022], "#eec070", mode="sub", blend=.003),
                         *cracks([[(.000, .000), (.014, -.004), (.026, .008)], [(.004, .022), (.016, .016), (.018, .030)]])],
              at=[.014, 0, .020], rotate=[0, -22, 0])
    return "Oatmeal cookie with cracks, a bite out of it, and a broken half beside", [bread([main, brk])], FOOD


@piece("sandwich_cookie")
def sandwich_cookie():
    # 4.6 cm across, 1.6 cm thick; one flat, one leaning on it; rim of ticks and a four-leaf stamp
    R = .023
    def wafer(n, y0, y1, up_=True):
        mid = (y0+y1)/2; face = y1 if up_ else y0; s = 1 if up_ else -1
        kids = [disc("w", [0, mid, 0], R, y1-y0, R, COOKIE, r=.0012),
                box("scallop", [0, mid, 0], [.0028, .02, .0028], COOKIE, rotate=[0, 45, 0], mode="sub", repeat=rad(36, R+.0006))]
        deco = [torus("rim", [0, face, 0], R-.0035, .0007, "#6a4638"),
                box("tick", [0, face, 0], [.0050, .0014, .0012], "#6a4638", repeat=rad(24, R-.0071)),
                torus("inner", [0, face, 0], .0122, .0006, "#6a4638"),
                *[ball(f"leaf{i}", [.0052*cs(a), face, .0052*sn(a)], [.0085, .0018, .0042], "#6a4638", rotate=[0, -a, 0]) for i, a in enumerate((0, 90, 180, 270))],
                ball("dot", [0, face, 0], [.004, .002, .004], "#6a4638")]
        return [grp(n, kids), grp(n+"_stamp", deco)]
    def cookie(n):
        return grp(n, [*wafer("bottom", 0, .0058, False), *wafer("top", .0102, .016, True)])
    def cream(n): return grp(n, [disc("cream", [0, .008, 0], R-.0018, .0052, R-.0018, CREAM, r=.0015)])
    flat_at = [-.016, .0006, .006]
    lean = dict(at=[.019, .0165, -.002], rotate=[18, 0, 36])
    def tipped(g): return grp(g["name"]+"_lean", [grp("c", [g], at=[0, -.008, 0])], **lean)
    A = grp("flat", [cookie("a")], at=flat_at, rotate=[0, 8, 0])
    return "Two chocolate sandwich cookies with cream filling, one flat and one leaning on it", [bread([A, tipped(cookie("b"))]), layer("Sugar", "sugar", [grp("flat_c", [cream("a")], at=flat_at), tipped(cream("b"))], rough=.5)], FOOD


@piece("fortune_cookie")
def fortune_cookie():
    # 7 cm wide, 4.5 cm high: a disc folded in half and bent, two plump pointed wings meeting in a sharp crease; a broken tip beside
    C, D = "#eeb45c", "#c98a38"
    def wing(i, s):
        return fine(f"wing{i}", [spl("w", [[s*.022, .004, .024, .0028], [s*.0245, .016, .012, .0125], [s*.018, .031, -.001, .0172], [s*.002, .032, -.010, .0105]], C)], 10)
    lips = [dict(fine(f"lip{i}", [spl("f", [[s*.022, .003, .028, .0020], [s*.022, .017, .024, .0022], [s*.012, .030, .012, .0020]], D)], 10), mode="sub", blend=.001) for i, s in enumerate((-1, 1))]
    main = grp("cookie", [wing(0, -1), wing(1, 1), *lips, under(0)], at=[-.012, 0, -.006], rotate=[0, 12, 0])
    mouth = poly("mouth", [(-.0095, .0015), (.0095, .0015), (0, .019)], -.004, .03, "#c98a38", soft=.001, mode="sub")
    tip = grp("tip", [grp("t", [poly("wafer", [(-.0145, 0), (.0145, 0), (0, .028)], -.008, .008, C, soft=.003), mouth], rotate=[-22, 0, 0]), under(0)], at=[.020, 0, .016], rotate=[0, 30, 0])
    crumb = box("flake", [.010, .0016, .036], [.012, .0032, .009], C, rotate=[0, 25, 0], round=.001)
    return "Fortune cookie: folded wafer with two wings and a crease, a broken tip beside it", [bread([main, tip])], FOOD


run(__file__)
