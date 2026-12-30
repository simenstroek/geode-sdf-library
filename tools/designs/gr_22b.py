"""Grow sheet 22, rows 3 and 4: baked things and breakfast."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KITCHEN = {"mount": "surface", "setting": ["kitchen"]}
def torus_(n, at, major, minor, c, **k): return {"preset": "torus", "name": n, "at": P(*at), "major": round(major, 5), "minor": round(minor, 5), "axis": "y", "color": c, **k}
def ell(n, at, d, c, **k): return ball(n, P(*at), P(*d), c, **k)
def ring_at(n, r, y, k, a0=0): return [(i, a, r*math.sin(a), y, r*math.cos(a)) for i, a in ((i, math.radians(a0+360*i/k)) for i in range(k))]
def plate(R, c="#efede8"):
    """Shallow plate of radius R; its eating surface is at y = .006."""
    dish = grp("dish", [lathe("body", [0, 0, 0], P2([[R*.60, 0], [R*.68, .004], [R*.97, .0135], [R, .016]]), c),
                        lathe("hollow", [0, 0, 0], P2([[R*.72, .006], [R*.78, .0075], [R*.95, .0155], [R*.99, .022]]), c, mode="sub")])
    return layer("Porcelain_plate", "porcelain", [dish], finish="glazed")
def P2(prof): return [P(*p) for p in prof]


@piece("shortbread")
def shortbread():
    # finger 10 x 3.4 x 1.7 cm: flat bar with soft corners, two staggered rows of prick holes, baked top paler sides
    side = bx("bar", -.050, .050, 0, .0158, -.017, .017, "#efca82", round=.3)
    top = [bx("crust", -.0488, .0488, .0128, .0174, -.0158, .0158, "#f8d994", round=.6)]
    holes = [cyl("prick_c", [0, .0174, 0], .0017, .007, "#b98a45", mode="sub", repeat=lin(6, 1, 1, .0148, 0, 0)),
             cyl("prick_a", [0, .0174, -.0085], .0019, .007, "#b98a45", mode="sub", repeat=lin(6, 1, 1, .0148, 0, 0)),
             cyl("prick_b", [0, .0174, .0085], .0019, .007, "#b98a45", mode="sub", repeat=lin(6, 1, 1, .0148, 0, 0))]
    edge = bx("waist", -.06, .06, .0042, .0050, -.0174, .0174, "#d3a860", mode="seam", blend=.0008)
    return "Shortbread finger with two rows of prick holes", [layer("Bread", "bread", [grp("bar", [side, edge, *holes]), grp("top", top+holes)])], KITCHEN


@piece("wafer")
def wafer():
    # three wafer biscuits 9 x 4.4 x 1.7 cm: five sheets with cream between, gridded top; two below, one lying across
    WF, CR, GR = "#fbdc9e", "#c88e5c", "#d9ab6c"
    L, W = .082, .040
    def sheets(y0):
        out = []
        for i in range(3):
            y = y0+i*.0084
            kids = [bx("sheet", -L/2, L/2, y, y+.0046, -W/2, W/2, WF, round=.12)]
            if i == 2:
                kids += [grp(f"grid{j}", [box("g", [0, y+.005, 0], [.0014, .0018, .16], GR, repeat=lin(21, 1, 1, .0062, 0, 0))], rotate=[0, a, 0], mode="sub") for j, a in enumerate((45, -45))]
            out.append(grp(f"s{i}", kids))
        return out
    def fill(y0): return [bx(f"cream{i}", -L/2+.002, L/2-.002, y0+.0044+i*.0084, y0+.0086+i*.0084, -W/2+.0012, W/2-.0012, CR) for i in range(2)]
    places = [([-.028, 0, .022], 12), ([.030, 0, -.026], -22), ([.002, .0212, -.004], 34)]
    wafers = [grp(f"w{n}", sheets(0), at=at, rotate=[0, a, 0]) for n, (at, a) in enumerate(places)]
    creams = [grp(f"c{n}", fill(0), at=at, rotate=[0, a, 0]) for n, (at, a) in enumerate(places)]
    return "Three wafer biscuits: layered sheets and cream, gridded tops", [layer("Bread_wafer", "bread", wafers), layer("Sugar_cream", "sugar", creams)], KITCHEN


@piece("waffle_cone")
def waffle_cone():
    # 17 cm high, mouth 7 cm, wall 2.5 mm; diamond lattice of ridges, scalloped rim, stands on its tip leaning a little
    A, B = "#eaae60", "#fbd08a"
    H, R, r0 = .17, .035, .0025
    rr = lambda t: r0+(R-r0)*t
    body = shell("cone", [[r0, 0], [R, H]], .0026, A, floor=.012, inside="#dc9e54")
    nick = grp("rim_teeth", [ball("n", [0, H-.0006, 0], [.0094, .0095, .0032], B)], repeat=rad(18, R-.0004))
    ridges = []
    for d, sign in enumerate((1, -1)):
        ts = [.06, .13, .22, .33, .47, .64, .80, .91]
        pts = []
        for t in ts:
            a = math.radians(sign*135*math.log(t/ts[0])/math.log(ts[-1]/ts[0])*1.25)
            pts.append(((rr(t)+.0001)*math.sin(a), t*H, (rr(t)+.0001)*math.cos(a)))
        line = [rod(f"r{d}_{i}", a, b, .00105, B, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        ridges.append(grp(f"lattice{d}", line, repeat=rad(10, 0)))
    band = grp("lip", [lathe("o", [0, 0, 0], P2([[rr(.93)+.0009, H*.93], [R+.0009, H]]), B), lathe("i", [0, 0, 0], P2([[rr(.9)-.0015, H*.9], [R-.0012, H+.004]]), B, mode="sub")])
    all_ = grp("tilt", [grp("cone_and_rim", [body, *ridges, band, nick])], at=[-.033, .002, 0], rotate=[0, 0, -22])
    return "Waffle cone: diamond lattice, scalloped rim, empty", [layer("Bread_waffle", "bread", [all_])], KITCHEN


@piece("donut_with_sprinkles")
def donut_with_sprinkles():
    # 9 cm across, hole 2.8 cm, 3.4 cm high: golden ring, pale proof line round the middle, pink set icing with a wavy edge and sprinkles
    R, r, y = .0295, .0158, .0158
    dough = [torus_("ring", [0, y, 0], R, r, "#e9aa57")]
    band = grp("band", [torus_("b", [0, y, 0], R, r+.0004, "#fbdc98"), box("slab", [0, y-.0015, 0], [.2, .0062, .2], "#fbdc98", mode="intersect", blend=.002)])
    keep = [box("over", [0, y+.052, 0], [.2, .1, .2], "#ff9cc0")]
    for i, (dn, a) in enumerate(zip((.009, .004, .0065, .011, .003, .008, .005, .0095, .004, .0075, .006), range(0, 330, 30))):
        a = math.radians(a+7*(i % 3))
        keep.append(ell(f"drip{i}", [(R+r*.93)*math.sin(a), y+.003, (R+r*.93)*math.cos(a)], [.012, 2*dn, .012], "#ff9cc0", blend=.003))
    keep.append(ell("drip_in", [0, y+.003, -R+r*.9], [.010, .012, .010], "#ff9cc0"))
    icing = grp("icing", [torus_("i", [0, y+.0003, 0], R, r+.0011, "#ff9cc0"), grp("edge", keep, mode="intersect", blend=.0012)])
    rnd = random.Random(4); spr = []; cols = ["#fdf6e3", "#f3c63c", "#3fb8c9", "#e4576b", "#6cbf5a"]
    for i in range(70):
        th = 2*math.pi*(i+rnd.random()*.6)/70; ph = math.radians(90+rnd.choice((-52, -28, -6, 16, 40))+rnd.uniform(-9, 9))
        rr = r+.0019; rho = R+rr*math.cos(ph); c = (rho*math.sin(th), y+.0003+rr*math.sin(ph), rho*math.cos(th))
        yaw = rnd.uniform(0, math.pi); d = (math.cos(yaw)*.0022, 0, math.sin(yaw)*.0022)
        nr = (math.cos(ph)*math.sin(th), math.sin(ph), math.cos(ph)*math.cos(th)); dot = sum(a*b for a, b in zip(d, nr)); d = [a-dot*b for a, b in zip(d, nr)]
        spr.append(rod(f"s{i}", [a-b for a, b in zip(c, d)], [a+b for a, b in zip(c, d)], .00085, cols[i % 5], round_=1))
    return "Donut with pink icing and sprinkles", [layer("Bread", "bread", dough+[band]), layer("Sugar_icing", "sugar", [icing], rough=.3, finish="glazed"), layer("Sugar_sprinkles", "sugar", spr, rough=.45)], KITCHEN


@piece("jelly_donut")
def jelly_donut():
    # filled donut 8.6 cm across, 4.8 cm high: one whole behind, one half in front with its cut face showing crumb and jam
    G, BAND, CRUMB, SUGAR, JAM = "#e09b4c", "#fbdc98", "#f6dfa6", "#f7f1e6", "#a5122c"
    prof = [[.028, 0], [.038, .004], [.0425, .013], [.0418, .018], [.043, .024], [.041, .034], [.032, .0435], [.018, .0475], [.002, .048]]
    cap = [[.0402, .0325], [.0397, .037], [.0328, .0443], [.0184, .0485], [.002, .049]]
    def body(): return lathe("bun", [0, 0, 0], P2(prof), G)
    def waist(): return grp("waist", [lathe("w", [0, 0, 0], P2([[.0415, .0135], [.0432, .0175], [.0432, .0215], [.0425, .0245]]), BAND)])
    def dust(): return lathe("dust", [0, 0, 0], P2(cap), SUGAR)
    cut = lambda: box("behind", [0, .03, -.06], [.2, .1, .12], CRUMB, mode="intersect")
    whole_at, half_at, turn = [-.028, 0, -.022], [.026, 0, .030], 14
    bread = [grp("whole", [body(), waist()], at=whole_at),
             grp("half", [body(), waist(), box("behind", [0, .03, -.06], [.2, .1, .12], G, mode="intersect")], at=half_at, rotate=[0, turn, 0])]
    face = grp("face", [lathe("crumbf", [0, 0, 0], P2([[.026, .0035], [.035, .0065], [.0395, .014], [.040, .024], [.038, .033], [.030, .0405], [.017, .044], [.002, .0448]]), CRUMB),
                        box("thin", [0, .03, 0], [.2, .1, .0016], CRUMB, mode="intersect")], at=half_at, rotate=[0, turn, 0])
    jam = grp("jam", [ell("a", [0, .025, 0], [.027, .019, .009], JAM), ell("b", [.007, .021, .0005], [.015, .014, .009], JAM, blend=.004),
                      ell("c", [-.006, .027, .0006], [.014, .013, .009], JAM, blend=.004), ell("d", [.002, .014, .001], [.009, .013, .008], JAM, blend=.005),
                      ell("hi", [-.003, .029, .0042], [.006, .005, .003], "#d0364e")], at=half_at, rotate=[0, turn, 0])
    sugar = [grp("top_whole", [dust()], at=whole_at), grp("top_half", [dust(), cut()], at=half_at, rotate=[0, turn, 0])]
    return "Jelly donut: one whole with powdered sugar, one half showing the jam", [layer("Bread", "bread", bread), layer("Bread_crumb", "bread", [face]), layer("Sugar_powder", "sugar", sugar, rough=.95), layer("Fruit_jam", "fruit", [jam], rough=.2)], KITCHEN


@piece("donut_hole")
def donut_hole():
    # pile of six glazed donut holes, each 4 cm: three in front, two behind, one on top
    spots = [(-.040, .0195, .014), (.000, .0195, .024), (.040, .0195, .010), (-.022, .0195, -.022), (.022, .0195, -.025), (.000, .0505, -.002)]
    balls, dabs, rnd = [], [], random.Random(11)
    for i, (x, y, z) in enumerate(spots):
        balls.append(ell(f"b{i}", [x, y, z], [.0405, .039, .0405], ("#dc9244", "#e49c4c", "#d58a3e")[i % 3]))
        for j in range(9):
            th = rnd.uniform(-1.6, 2.2); ph = rnd.uniform(.1, 1.3)
            n = (math.cos(ph)*math.sin(th), math.sin(ph), math.cos(ph)*math.cos(th))
            dabs.append(ell(f"g{i}_{j}", [x+n[0]*.0166, y+n[1]*.0161, z+n[2]*.0166], [rnd.uniform(.007, .0095)]*3, "#e9bd85"))
    return "Pile of six glazed donut holes", [layer("Bread", "bread", balls, rough=.35), layer("Sugar_glaze", "sugar", dabs, rough=.25)], KITCHEN


@piece("croissant_sandwich")
def croissant_sandwich():
    # croissant 16 cm long, split: seven slanted rolled segments, tips bent back; lettuce, ham and cheese hang out of the split
    # segments: x, z, length along x, height, depth, yaw
    seg = [(0, .004, .038, .060, .072, 34), (-.026, .002, .031, .053, .063, 38), (.026, .002, .031, .053, .063, 30), (-.048, -.006, .028, .042, .048, 48), (.048, -.006, .028, .042, .048, 14),
           (-.066, -.018, .026, .028, .031, 60), (.066, -.018, .026, .028, .031, -34)]
    cols = ["#e29a40", "#bd6c22", "#bd6c22", "#e8a548", "#e8a548", "#b06220", "#b06220"]
    def body(i, y=.0285):
        x, z, w, h, d, a = seg[i]
        return ell(f"s{i}", [x, y, z], [w*1.12, h, d], cols[i], rotate=[0, a, 0], blend=.0024)
    def half(name, lift, low, high):
        kids = [body(i) for i in range(5)]+[box("clip", [0, (low+high)/2, 0], [.3, high-low, .3], "#f6d694", mode="intersect", blend=.003)]
        return grp(name, kids, at=[0, lift, 0])
    ends = []
    for i, m in ((5, -1), (6, 1)):
        ends.append(grp(f"end{i}", [body(i, .021), ell("tip", [m*.078, .0095, -.026], [.019, .017, .019], "#8f4c18", blend=.009)]))
    bread = [half("bottom", 0, .001, .0235), half("top", .0155, .022, .08), *ends]
    core = [ell("crumb", [0, .034, -.010], [.090, .016, .040], "#f6d694")]
    leaves = [ell("leaf", [0, .0285, .004], [.128, .006, .060], "#8fbe3c")]
    for i, x in enumerate((-.060, -.045, -.030, -.015, .000, .015, .030, .045, .060)):
        z = .033-.020*(x/.06)**2
        leaves.append(ell(f"frill{i}", [x, .0285+(.0022 if i % 2 else -.0028), z], [.021, .0062, .020], "#9ccb46" if i % 2 else "#83b236", rotate=[14 if i % 2 else -10, x*-350, 0], blend=.003))
    ham = [box("slice", [-.006, .0322, .010], [.098, .005, .058], "#e58f8c", round=.9, rotate=[0, 4, 0]),
           ell("fold", [.022, .032, .036], [.046, .009, .016], "#eda19b", rotate=[0, -10, 0])]
    cheese = [box("sheet", [-.012, .0365, .008], [.070, .0038, .056], "#f5d478", round=.25, rotate=[0, 6, 0]),
              grp("corner", [box("c", [0, 0, 0], [.036, .0038, .036], "#f5d478", round=.25, rotate=[0, 45, 0]), box("half", [0, 0, -.03], [.08, .01, .06], "#f5d478", mode="sub")], at=[-.016, .0362, .032], rotate=[13, 4, 0])]
    return "Croissant sandwich with ham, cheese and lettuce", [layer("Bread", "bread", bread), layer("Bread_crumb", "bread", core), layer("Vegetable_lettuce", "vegetable", leaves),
                                                            layer("Pork_ham", "pork", ham), layer("Cheese", "cheese", cheese, rough=.5)], KITCHEN


@piece("bagel_with_cream_cheese")
def bagel_with_cream_cheese():
    # bagel 11 cm, hole 3.4 cm, split: lower half with swirled cream cheese in front, sesame topped upper half leaning against it
    R, r = .0365, .0185
    CRUST, CRUMB, CHEESE, SEED = "#e09a46", "#fbe2aa", "#fbf8ee", "#f7e4b4"
    lower = grp("lower", [torus_("ring", [0, r, 0], R, r, CRUST), box("below", [0, r-.05, 0], [.2, .1, .2], CRUST, mode="intersect", blend=.002)], at=[.034, 0, .010])
    crumb = grp("cut_face", [torus_("c", [0, r, 0], R, r-.0022, CRUMB), box("thin", [0, r, 0], [.2, .0016, .2], CRUMB, mode="intersect")], at=[.034, 0, .010])
    spread = [torus_("bed", [0, r+.0005, 0], R, .0065, CHEESE)]
    for i, a, x, y, z in ring_at("d", R+.001, r+.0036, 13):
        spread.append(ell(f"dab{i}", [x, y+(.0012 if i % 3 == 0 else 0), z], [.022+.004*(i % 2), .0095, .0165], CHEESE, rotate=[0, math.degrees(a)+28, 0], blend=.004))
    spread += [cyl("bore", [0, r+.01, 0], .0185, .05, CHEESE, mode="sub", round=0), box("under", [0, r-.025, 0], [.2, .05, .2], CHEESE, mode="sub")]
    cream = grp("cream", spread, at=[.034, 0, .010])
    tilt = 19
    up_at = [-.036, .0168, -.014]
    top = grp("upper", [torus_("ring", [0, 0, 0], R, r, CRUST), box("above", [0, .05, 0], [.2, .1, .2], CRUST, mode="intersect", blend=.002)], at=up_at, rotate=[0, 0, tilt])
    under = grp("upper_face", [torus_("c", [0, 0, 0], R, r-.0025, CRUMB), box("thin", [0, 0, 0], [.2, .0014, .2], CRUMB, mode="intersect")], at=[up_at[0]+.0002, up_at[1]-.0005, up_at[2]], rotate=[0, 0, tilt])
    rnd = random.Random(7); seeds = []
    for i in range(46):
        th = 2*math.pi*(i+rnd.random()*.7)/46; ph = math.radians(90+(-48, -18, 14, 44)[i % 4]+rnd.uniform(-10, 10))
        rr = r+.0001; rho = R+rr*math.cos(ph)
        seeds.append(ell(f"seed{i}", [rho*math.sin(th), rr*math.sin(ph), rho*math.cos(th)], [.0042, .002, .0026], SEED, rotate=[0, rnd.uniform(0, 180), 0]))
    return "Bagel with cream cheese: spread lower half, sesame top leaning on it", [layer("Bread", "bread", [lower, top], rough=.5), layer("Bread_crumb", "bread", [crumb, under]),
                                                                               layer("Cheese_cream", "cheese", [cream], rough=.45), layer("Spice_sesame", "spice", [grp("seeds", seeds, at=up_at, rotate=[0, 0, tilt])])], KITCHEN


def bread_outline(name, y0, y1, grow, c, **k):
    """A toast slice seen from above: square body, two swelling shoulders at the back."""
    h = y1-y0; y = (y0+y1)/2
    return grp(name, [box("body", [0, y, .006], [.086+2*grow, h, .088+2*grow], c, round=.15),
                      cyl("shoulder", [.027, y, -.030], .029+grow, h, c, mirror="x", blend=.012, round=.15),
                      cyl("crown", [0, y, -.034], .032+grow, h, c, blend=.012, round=.15),
                      box("flat", [0, y, .006], [.086+2*grow, h, .070], c, round=.15)], **k)


@piece("french_toast")
def french_toast():
    # plate 23 cm; two thick slices of fried bread 10.5 cm, powdered sugar, three blueberries and two raspberries
    CRUST, FACE, MID = "#c2742e", "#f2b450", "#d38c36"
    slices, faces, sugar, rnd = [], [], [], random.Random(3)
    for n, (at, a) in enumerate((([-.012, .006, -.002], -12), ([-.014, .0295, -.014], 7))):
        slices.append(bread_outline(f"slice{n}", 0, .0235, .002, CRUST, at=at, rotate=[0, a, 0]))
        faces.append(grp(f"face{n}", [bread_outline("f", .021, .0248, -.0045, FACE),
                                       box("brown", [0, .0247, -.002], [.060, .0012, .056], MID, round=.8)], at=at, rotate=[0, a, 0]))
    for i in range(34):
        x, z = rnd.gauss(.000, .014), rnd.gauss(-.014, .013)
        sugar.append(ell(f"d{i}", [x, .0551, z], [rnd.uniform(.0035, .0075), .0022, rnd.uniform(.0035, .0075)], "#fbf7ee"))
    blue = []
    for i, (x, y, z) in enumerate(((-.040, .0618, -.012), (-.014, .0135, .060), (.005, .0135, .066), (.070, .0135, -.020))):
        blue += [ell(f"b{i}", [x, y, z], [.0165, .0155, .0165], "#41528c"), cyl(f"eye{i}", [x, y+.0078, z+.001], .0028, .004, "#232c52", mode="sub", round=.4)]
    rasp = []
    for i, (cx, cz) in enumerate(((.050, .040), (.068, .012))):
        kids = [ell("core", [0, .0145, 0], [.017, .017, .017], "#b01f3e")]
        for lvl, (y, rr, k, d) in enumerate(((.0112, .0078, 8, .0082), (.0170, .0080, 8, .0082), (.0222, .0052, 5, .0076))):
            kids += [ell(f"p{lvl}_{j}", [x, yy, z], [d]*3, "#c92a48") for j, a, x, yy, z in ring_at("p", rr, y, k, lvl*22)]
        kids.append(cyl("cup", [0, .026, 0], .0034, .012, "#8d1530", mode="sub", round=.3))
        rasp.append(grp(f"rasp{i}", kids, at=[cx, 0, cz]))
    return "French toast on a plate with powdered sugar and berries", [plate(.115), layer("Bread", "bread", slices), layer("Bread_fried", "bread", faces, rough=.45), layer("Sugar_powder", "sugar", sugar, rough=.95),
                                                                   layer("Fruit_blueberry", "fruit", blue, rough=.4), layer("Fruit_raspberry", "fruit", rasp, rough=.35)], KITCHEN


@piece("hash_browns")
def hash_browns():
    # round patty of grated potato 13 x 11 cm, 1.6 cm high: crisp darker rim, shreds sticking out all round and lying on top
    A, B, C = "#eaa83e", "#f8c65c", "#cf8628"
    rnd = random.Random(9)
    base = [ell("patty", [0, .006, 0], [.108, .017, .088], A)]
    for i in range(14):
        a = 2*math.pi*i/14
        base.append(ell(f"lump{i}", [.047*math.sin(a)+rnd.uniform(-.004, .004), .0055, .037*math.cos(a)+rnd.uniform(-.004, .004)], [rnd.uniform(.020, .032), .012, rnd.uniform(.018, .028)], (A, "#de9632")[i % 2], blend=.004))
    base.append(box("flat", [0, -.02, 0], [.2, .04, .2], A, mode="sub"))
    def shred(n, p, a, l, bend, col, r=.0016):
        m = (p[0]+l*.5*math.sin(a), p[1]+rnd.uniform(0, .0015), p[2]+l*.5*math.cos(a)); q = (m[0]+l*.5*math.sin(a+bend), p[1], m[2]+l*.5*math.cos(a+bend))
        return [rod(n+"a", p, m, r, col, round_=1), rod(n+"b", m, q, r, col, round_=1)]
    edge = []
    for i in range(52):
        a = 2*math.pi*(i+rnd.random()*.6)/52
        p0 = (.047*math.sin(a), rnd.uniform(.0035, .008), .037*math.cos(a))
        edge += shred(f"e{i}", p0, a+rnd.uniform(-.8, .8), rnd.uniform(.018, .030), rnd.choice((-1, 1))*rnd.uniform(.5, 1.3), (A, C, C, B)[i % 4])
    top = []
    for i in range(64):
        a = i*2.399; q = math.sqrt((i+.5)/64)*.92; x, z = .050*q*math.sin(a), .040*q*math.cos(a)
        y = .0064+.0085*math.sqrt(max(1-(x/.054)**2-(z/.044)**2, .05))
        top += shred(f"t{i}", (x, y, z), rnd.uniform(0, 6.28), rnd.uniform(.011, .017), rnd.choice((-1, 1))*rnd.uniform(.6, 1.4), (B, "#fbd375", A, B, C)[i % 5], .0013)
    return "Hash brown patty with crisp shreds", [layer("Vegetable_potato", "vegetable", [grp("base", base), grp("edge", edge), grp("top", top)], rough=.55)], KITCHEN


@piece("poached_egg")
def poached_egg():
    # plate 20 cm; poached egg 9 cm, 3.8 cm high, cut open at the front: thick yolk runs out as a set tongue on the plate
    W, Y, YD = "#f6f3ea", "#f5a913", "#e8900a"
    white = [ell("dome", [-.004, .011, -.006], [.086, .056, .072], W), ell("lobe", [-.020, .010, .000], [.062, .040, .062], W, blend=.012),
             ell("lobe2", [.018, .010, -.008], [.060, .044, .058], W, blend=.012), ell("skirt", [-.002, .008, -.004], [.100, .010, .084], W, blend=.008),
             box("plate_cut", [0, -.044, 0], [.3, .1, .3], W, mode="sub")]
    # wedge opened toward the front: two cut planes meeting near the middle
    wedge = poly("wedge", [(.002, -.004), (.030, .070), (-.012, .070)], -.07, .001, "#f8efd6", rotate=[90, 0, 0], mode="sub", blend=.003)
    yolk = [ell("yolk", [.004, .0165, .003], [.036, .027, .042], Y)]
    run_ = [ell("tongue", [.008, .0095, .027], [.017, .014, .042], Y, rotate=[14, 16, 0]), ell("pool", [.018, .0064, .046], [.050, .0062, .030], Y, blend=.008),
            ell("pool2", [.030, .0064, .040], [.028, .0056, .024], Y, blend=.006), ell("neck", [.006, .014, .014], [.016, .016, .022], YD, blend=.008)]
    rnd = random.Random(2)
    pepper = []
    for i in range(14):
        x, z = -.016+rnd.gauss(0, .010), -.014+rnd.gauss(0, .009)
        y = .011+.028*math.sqrt(max(1-((x+.004)/.043)**2-((z+.006)/.036)**2, 0))
        pepper.append(ell(f"p{i}", [x, y+.0002, z], [.0022]*3, "#b5402a"))
    return "Poached egg on a plate, cut open with the yolk out", [plate(.095), layer("Food_white", "food", [grp("white", white+[wedge])], rough=.3), layer("Food_yolk", "food", yolk+run_, rough=.2),
                                                              layer("Spice_pepper", "spice", pepper)], KITCHEN


@piece("egg_benedict")
def egg_benedict():
    # plate 21 cm; half muffin 9.5 cm, two folds of ham, poached egg, thick hollandaise with tongues down the sides, pepper
    SAUCE = "#fce27c"
    muffin = [lathe("muffin", [0, 0, 0], P2([[.036, .0062], [.045, .009], [.047, .016], [.044, .025], [.038, .027]]), "#f8d48c"),
              box("split", [0, .0175, 0], [.2, .0014, .2], "#b97a34", mode="seam", blend=.0012)]
    toast = [lathe("toasted", [0, 0, 0], P2([[.040, .0245], [.0435, .0265], [.038, .0285]]), "#e0a250")]
    ham = []
    for i, (x, y, z, a, tz) in enumerate(((-.014, .0305, .004, 20, 7), (.016, .0335, -.004, -35, -8), (.002, .036, .010, 65, 4))):
        ham.append(grp(f"ham{i}", [cyl("s", [0, 0, 0], .037, .0042, ("#dd7f78", "#e8948a", "#d97870")[i], round=.3), ell("fold", [.026, .0015, .016], [.040, .008, .026], "#e8948a", blend=.005), ell("fold2", [-.024, -.001, .022], [.030, .007, .024], "#dd7f78", blend=.005)], at=[x, y, z], rotate=[0, a, tz]))
    egg = [ell("egg", [0, .048, 0], [.068, .042, .064], "#f6f3ea"), ell("bulge", [.018, .045, .006], [.040, .032, .040], "#f6f3ea", blend=.008), ell("bulge2", [-.020, .044, .008], [.034, .028, .036], "#f6f3ea", blend=.008)]
    keep = [box("top", [0, .108, 0], [.2, .1, .2], SAUCE)]
    for i, (a, low, w) in enumerate(((8, .032, .018), (-50, .040, .017), (58, .044, .016), (115, .038, .018), (-115, .042, .018), (180, .046, .018))):
        keep.append(ell(f"tongue{i}", [.033*sn(a), (.064+low)/2, .031*cs(a)], [w, .064-low, w], SAUCE, blend=.006))
    cap = grp("cap", [ell("s", [0, .048, 0], [.0712, .0452, .0672], SAUCE), ell("sb", [.018, .045, .006], [.0428, .0348, .0428], SAUCE, blend=.008), ell("sl", [-.020, .044, .008], [.0368, .0308, .0388], SAUCE, blend=.008),
                      grp("keep", keep, mode="intersect", blend=.0015)])
    beads = [ell("bead", [.0048, .034, .0322], [.011, .012, .009], SAUCE)]
    rnd = random.Random(5); pepper = []
    for i in range(16):
        x, z = .004+rnd.gauss(0, .009), rnd.gauss(0, .008)
        y = max(.061+.011*math.sqrt(max(1-((x-.006)/.026)**2-((z+.002)/.025)**2, 0)), .0495+.0224*math.sqrt(max(1-(x/.0357)**2-(z/.0337)**2, 0)))
        pepper.append(ell(f"p{i}", [x, y, z], [.0021]*3, "#4c4a2c"))
    return "Eggs benedict: muffin, ham, poached egg and hollandaise", [plate(.089), layer("Bread", "bread", muffin+toast), layer("Pork_ham", "pork", ham), layer("Food_egg", "food", egg, rough=.3),
                                                                   layer("Food_hollandaise", "food", [cap, *beads], rough=.25), layer("Spice_pepper", "spice", pepper)], KITCHEN


@piece("deviled_eggs")
def deviled_eggs():
    # two egg halves 6.4 x 4.6 cm, 2.4 cm high, cut face up, a star piped swirl of yolk on each, a sprig on one
    WHITE, FACE, Y, YL = "#f4f1e8", "#fbf9f1", "#efb92a", "#f8d34e"
    whites, yolks, herb = [], [], []
    def egg_half(n, at, yaw):
        kids = [ell("shell", [0, .024, 0], [.064, .048, .047], WHITE), ell("blunt", [-.006, .024, 0], [.052, .048, .048], WHITE, blend=.006),
                box("cut", [0, .074, 0], [.2, .1, .2], FACE, mode="sub", round=0), ell("hole", [-.004, .0245, 0], [.028, .012, .025], FACE, mode="sub")]
        whites.append(grp(f"white{n}", kids, at=at, rotate=[0, yaw, 0]))
        swirl = [lathe("mound", [0, 0, 0], P2([[.006, .018], [.0135, .0225], [.0135, .0262], [.0095, .030], [.007, .034], [.0028, .0385], [.0008, .042]]), Y)]
        for j in range(8):
            pts = []
            for r, y, tw in ((.0148, .0252, 0), (.0112, .0300, 34), (.0072, .0342, 72), (.0030, .0388, 112), (.0004, .0425, 150)):
                a = math.radians(45*j+tw); pts.append((r*math.sin(a), y, r*math.cos(a)))
            swirl += [rod(f"ridge{j}_{i}", a, b, .0026-.0003*i, YL, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        yolks.append(grp(f"yolk{n}", swirl, at=[at[0]-.004*cs(yaw), 0, at[2]+.004*sn(yaw)]))
    egg_half(0, [-.0275, 0, -.0115], -18); egg_half(1, [.0275, 0, .0115], -28)
    for i, (x, y, z, a) in enumerate(((0, 0, 0, 0), (.003, -.001, .001, 70), (-.002, -.001, .002, 140), (.001, .001, -.002, 40))):
        herb.append(ell(f"leaf{i}", [.0245+x, .0428+y, .0095+z], [.0075, .0028, .0032], "#6d9b33", rotate=[0, a, 25]))
    return "Two deviled eggs with piped yolk", [layer("Food_white", "food", whites, rough=.25), layer("Food_yolk", "food", yolks, rough=.5), layer("Herb", "herb", herb)], KITCHEN


@piece("quiche")
def quiche():
    # quiche 20 cm, 4.2 cm high on a 26 cm plate: fluted pastry wall, set egg filling with spinach, one wedge cut out at the front
    PASTRY, DARK, FILL, TOP = "#dca257", "#c3853c", "#f3d476", "#efbc45"
    def wedge(): return poly("wedge", [(0, 0), (.12, .17), (-.034, .20)], -.09, -.0058, "#e9c675", rotate=[90, 0, 0], mode="sub")
    y0 = .006
    crust = grp("crust", [lathe("tin", [0, y0, 0], P2([[.090, 0], [.096, .006], [.101, .036], [.100, .042], [.095, .0426]]), PASTRY),
                          cyl("inside", [0, y0+.035, 0], .091, .056, PASTRY, mode="sub", round=0),
                          grp("flutes", [cyl("f", [0, y0+.024, 0], .0058, .06, DARK)], repeat=rad(34, .1035), mode="sub", blend=.002),
                          grp("scallops", [ball("s", [0, y0+.044, 0], [.008, .009, .012], DARK)], repeat=rad(34, .098), mode="sub"),
                          wedge()])
    floor = grp("base", [cyl("b", [0, y0+.004, 0], .092, .008, PASTRY), wedge()])
    filling = grp("filling", [cyl("set", [0, y0+.021, 0], .0918, .029, FILL, round=.04), wedge()])
    skin = grp("skin", [cyl("top", [0, y0+.036, 0], .0915, .003, TOP, round=.2), wedge()])
    spin, brown, rnd = [], [], random.Random(8)
    for i, (r, a) in enumerate(((.022, 100), (.048, 70), (.070, 125), (.040, 160), (.066, 185), (.030, 220), (.056, 245), (.073, 285), (.040, 300), (.012, 260), (.060, 325), (.075, 52), (.070, 222))):
        x, z = r*sn(a), r*cs(a)
        spin.append(grp(f"leaf{i}", [ell("a", [0, 0, 0], [.017, .0042, .0085], "#4f7a2a"), ell("b", [.006, 0, .006], [.012, .004, .011], "#5f8c30", blend=.003)], at=[x, y0+.0377, z], rotate=[0, rnd.uniform(0, 180), 0]))
    for i, (r, a) in enumerate(((.068, 92), (.033, 130), (.074, 160), (.050, 205), (.020, 340), (.078, 262), (.055, 282), (.076, 310), (.045, 90))):
        brown.append(ell(f"spot{i}", [r*sn(a), y0+.0368, r*cs(a)], [rnd.uniform(.016, .027), .0026, rnd.uniform(.013, .02)], "#d78a2c", rotate=[0, a, 0]))
    # spinach showing in the two cut faces
    for i, (px, pz, r, y) in enumerate(((.12, .17, .03, .016), (.12, .17, .062, .027), (-.034, .20, .045, .022), (-.034, .20, .072, .014))):
        l = math.hypot(px, pz); spin.append(ell(f"in{i}", [px/l*r, y0+y, pz/l*r], [.008, .005, .008], "#5f8c30"))
    return "Quiche on a plate with one wedge cut out", [plate(.13), layer("Bread_pastry", "bread", [crust, floor]), layer("Food_filling", "food", [filling, skin, *brown], rough=.45),
                                                     layer("Vegetable_spinach", "vegetable", spin)], KITCHEN


@piece("crepe")
def crepe():
    # crepe folded in quarters, 17 cm radius: pointed back, round front edge, four thin layers, one flap turned over, powdered sugar
    A, B, BROWN = "#f9ce72", "#fddc92", "#eab052"
    apex = -.080
    rnd = random.Random(6)
    def sector(a0, a1, y0, y1, c):
        tri = poly("angle", [(0, 0), (.4*sn(a1), .4*cs(a1)), (.4*sn(a0), .4*cs(a0))], -y1-.012, -y0+.012, c, rotate=[90, 0, 0], mode="intersect")
        return tri
    def fan(name, a0, a1, R, y0, c, tilt, t=.0034, extra=()):
        """A leaf of the fold hinged at the point, lifted toward the front by tilt degrees."""
        kids = [cyl("disc", [0, y0+t/2, 0], R, t, c, round=.3), sector(a0, a1, y0, y0+t, c)]
        return grp(name, [grp("leaf", kids), *extra], at=[0, 0, apex], rotate=[-tilt, 0, 0])
    def edge(name, pts, c, tilt):
        """A soft rolled edge: points (radius from the point, angle, height, thickness)."""
        return grp(name, [fine("thin", [spl("roll", [[r*sn(a), y, r*cs(a), w] for r, a, y, w in pts], c)], 10)], at=[0, 0, apex], rotate=[-tilt, 0, 0])
    layers_ = [fan("l0", -46, 44, .160, 0, A, 0), fan("l1", -42, 41, .150, .0028, B, 2.2), fan("l2", -44, 45, .156, .0054, A, 4.4)]
    lips = [edge("front", [(.152, -42, .0074, .0030), (.157, -20, .0100, .0034), (.150, 0, .0066, .0030), (.158, 20, .0094, .0034), (.150, 43, .0070, .0028)], B, 4.4),
            edge("front_low", [(.154, -44, .0026, .0028), (.163, -15, .0030, .0030), (.156, 12, .0022, .0028), (.160, 43, .0026, .0026)], B, 0)]
    # the last fold: one side turned over the top, a soft cushion with a rolled edge from the point to the front
    k = math.tan(math.radians(4.4)); top = lambda r, a: .0088+r*cs(a)*k
    dome = grp("cushion", [ell("c", [-.030, .0090, .078], [.062, .0140, .112], B, rotate=[0, -17, 0])])
    flap = [fan("flap", -44, -2, .140, .0082, B, 4.4, .0040), grp("dome", [dome], at=[0, 0, apex], rotate=[-4.4, 0, 0])]
    lips.append(edge("fold", [(.006, 0, .0110, .0030), (.050, 6, .0142, .0055), (.092, 1, .0164, .0062), (.128, -9, .0138, .0048), (.140, -20, .0112, .0030)], "#fde6ac", 4.4))
    lips.append(edge("turned", [(.140, -20, .0112, .0030), (.142, -32, .0118, .0034), (.132, -43, .0106, .0028)], B, 4.4))
    spots = []
    for i, (r, a, d) in enumerate(((.130, 8, .020), (.085, 22, .024), (.056, 30, .013), (.122, 30, .017), (.136, -4, .014), (.096, 14, .012), (.122, -26, .016))):
        flat = a > 2
        y = top(r, a)+(-.0004 if flat else .0034)
        spots.append(ell(f"sp{i}", [r*sn(a), y, apex+r*cs(a)], [d, .0018, d*.75], BROWN, rotate=[-4.4, a, 0]))
    sugar = []
    for i in range(60):
        r, a = rnd.gauss(.088, .024), rnd.gauss(-12, 14)
        r = min(max(r, .03), .130); x, z = r*sn(a), r*cs(a)
        u, v = (x+.030)*cs(-17)-(z-.078)*sn(-17), (x+.030)*sn(-17)+(z-.078)*cs(-17)
        q = 1-(u/.031)**2-(v/.056)**2
        y = .0122+z*k+(.0000 if q <= 0 else max(.0090+.0070*math.sqrt(q)-.0122, 0))
        if a > -1: y = top(r, a)+.0003
        sugar.append(ell(f"d{i}", [x, y, apex+z], [rnd.uniform(.0028, .0058), .0018, rnd.uniform(.0028, .0058)], "#fffbf2"))
    ham = [fan("ham", 14, 47, .160, .0034, "#ee9f98", 2.2, .0026)]
    return "Folded crepe with powdered sugar", [layer("Bread_crepe", "bread", layers_+flap+lips, rough=.55), layer("Bread_browned", "bread", spots), layer("Pork_ham", "pork", ham), layer("Sugar_powder", "sugar", sugar, rough=.95)], KITCHEN


@piece("blini")
def blini():
    # two small pancakes 8 cm, 9 mm thick, one resting on the other; on the upper one soured cream and black caviar
    RIM, FACE, SPOT = "#fbd48a", "#e39e44", "#c27d2e"
    rnd = random.Random(12)
    def pancake(name, r, spots_seed):
        rn = random.Random(spots_seed)
        base = [lathe("cake", [0, 0, 0], P2([[r*.90, 0], [r, .003], [r*.99, .007], [r*.90, .0095]]), RIM)]
        face = [cyl("brown", [0, .0093, 0], r*.78, .0012, FACE, round=.3)]
        for i in range(16):
            q = math.sqrt(rn.random())*r*.82; a = rn.uniform(0, 6.28)
            face.append(ell(f"f{i}", [q*math.sin(a), .0097, q*math.cos(a)], [rn.uniform(.003, .007), .0012, rn.uniform(.003, .007)], (SPOT, "#f4bc62")[i % 2]))
        return base, face
    b0, f0 = pancake("low", .040, 1); b1, f1 = pancake("high", .041, 2)
    at0, at1, tilt = [-.031, 0, -.006], [.030, .0072, .008], 9
    bread = [grp("low", b0, at=at0), grp("high", b1, at=at1, rotate=[0, 0, -tilt])]
    faces = [grp("low_face", f0, at=at0), grp("high_face", f1, at=at1, rotate=[0, 0, -tilt])]
    cream = [ell("dollop", [.004, .0125, .002], [.042, .012, .036], "#faf7ee"), ell("d2", [.012, .0128, -.005], [.026, .012, .024], "#faf7ee", blend=.006),
             ell("d3", [-.006, .0122, .008], [.024, .010, .022], "#faf7ee", blend=.006), box("floor", [0, -.0405, 0], [.1, .1, .1], "#faf7ee", mode="sub")]
    eggs = []
    for lvl, (y, rr, n) in enumerate(((.0188, .0098, 14), (.0194, .0058, 9), (.0198, .0018, 3), (.0222, .0062, 8), (.0232, .0022, 4))):
        for i in range(n):
            a = 2*math.pi*(i+.3*lvl)/n+rnd.uniform(-.1, .1); q = rr+rnd.uniform(-.0006, .0008)
            eggs.append(ell(f"e{lvl}_{i}", [.006+q*math.sin(a)*1.1, y, q*math.cos(a)], [.0044]*3, "#1f2126"))
    top = [grp("cream", cream, at=at1, rotate=[0, 0, -tilt]), grp("caviar", eggs, at=at1, rotate=[0, 0, -tilt])]
    return "Two blini, one topped with soured cream and caviar", [layer("Bread", "bread", bread), layer("Bread_browned", "bread", faces, rough=.55), layer("Food_cream", "food", top[:1], rough=.3),
                                                             layer("Fish_caviar", "fish", top[1:], rough=.15)], KITCHEN


run(__file__)
