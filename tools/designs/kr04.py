"""KR04, Korean props: pouch, norigae, hairpins, padlock, bowl, spoon set, cauldron, quern, mortars, mallet, lamp.
Usage: python tools/designs/kr04.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L

BR, BRD, BRL = "#c09a45", "#96732f", "#d4b25c"
STONE, STONE_D = "#a5a297", "#85827a"
IRON, IRON_L = "#5b5e60", "#74777a"


def R(v): return [round(float(x), 4) for x in v]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def cr(pts, m=20):
    """Catmull-Rom through (radius, height) points: a smooth lathe profile with rising heights."""
    q = [pts[0], *pts, pts[-1]]; out = []; n = len(pts)-1
    for j in range(m):
        u = j/(m-1)*n; i = min(int(u), n-1); t = u-i; a, b, c, d = q[i:i+4]
        out.append([.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)])
    keep = [out[0]]
    for p in out[1:]:
        if p[1] > keep[-1][1]+.001: keep.append(p)
    return [[round(max(0, r), 4), round(y, 4)] for r, y in keep]
def oval(n, at, w, h, d, c, ang=0, **k):
    """Elliptical plate facing +z, turned ang degrees."""
    return grp(n, [S("cylinder", n+"_disc", [0, 0, 0], [w, d, h], c, rotate=[90, 0, 0], **k)], at=at, rotate=[0, 0, ang])
def spec(about, is_, aka, mount, layers, lt, **k):
    return about, {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": lt, **k}, layers


# ---------------------------------------------------------------- silk pouch
def pouch_silk():
    C, CD, RD, RDD = "#ead9b4", "#d8c292", "#a63a2b", "#7e2a20"
    a, b, c, cy = .165, .145, .105, .145
    front = lambda x, y, s=1: c*math.sqrt(max(.02, 1-(x/a)**2-((y-cy)/b)**2))*s
    body = [ball("belly", [0, cy, 0], [2*a, 2*b, 2*c], C),
            ball("base", [0, .075, 0], [.27, .15, .18], C, blend=.04),
            cyl("neck", [0, .30, 0], .055, .07, C, blend=.05)]
    folds = []
    for i, x in enumerate((-.10, -.05, 0, .05, .10)):
        for side in (1, -1):
            y1 = .215 - abs(x)*.25
            folds.append(spl(f"fold{i}_{side}", [(x*.3, .30, side*.053, .014), (x*.68, .268, side*(front(x*.68, .262)+.0), .012), (x, y1, side*(front(x, y1)-.012), .01)], C, blend=.012))
    leaves = []
    for side in (1, -1):
        angs = (-40, -20, 0, 20, 40) if side > 0 else (-30, -10, 10, 30)
        for i, g in enumerate(angs):
            u = math.radians(g); l = .056
            leaves.append(grp(f"flute{side}_{i}", [ball("petal", [0, l, 0], [.05, .112, .026], C if i % 2 else "#e0cb9c")], at=[math.sin(u)*.03, .315, side*(.022+.006*(i % 2))], rotate=[side*17, 0, -g], blend=.008))
    top = grp("ruffle", leaves + [ball("mouth", [0, .425, 0], [.13, .06, .04], CD, mode="sub")])
    tie = [ring("tie", .298, .318, .068, .045, RD),
           grp("beads", [ball("wrap", [0, 0, 0], [.022, .03, .022], C)], at=[0, .325, 0], repeat=rad(14, .058))]
    # embroidery: flat patches clipped once per colour by an inflated belly
    def patch(n, col, discs):
        return grp(n, [cyl(f"{n}{i}", [x, y, .08], r, .12, col, axis="z") for i, (x, y, r) in enumerate(discs)]
                   + [ball("clip", [0, cy, 0], [2*a+.008, 2*b+.008, 2*c+.008], col, mode="intersect")])
    def flower(x, y, s): return [(x+s*math.cos(math.radians(90+72*k)), y+s*math.sin(math.radians(90+72*k)), s*.68) for k in range(5)]
    red = flower(0, .135, .023) + flower(-.085, .09, .015) + flower(.085, .09, .015)
    pink = flower(-.052, .165, .0135) + flower(.056, .162, .0135) + flower(0, .065, .014)
    gold = [(0, .135, .014), (-.085, .09, .009), (.085, .09, .009), (-.052, .165, .008), (.056, .162, .008), (0, .065, .009)]
    greens = [(-.045, .10, .014), (-.03, .089, .010), (.045, .10, .014), (.03, .089, .010), (-.11, .125, .012), (.11, .125, .012), (-.035, .195, .009), (.035, .195, .009), (0, .188, .011)]
    blue = flower(-.112, .155, .0095) + flower(.112, .155, .0095) + flower(0, .20, .010)
    emb = [patch("blue", "#3d6ea8", blue), patch("leaves", "#4f8a58", greens), patch("red", "#b8382c", red), patch("pink", "#d4707a", pink), patch("hearts", "#d9a834", gold)]
    cords = [spl("cord", [(.05, .308, .045, .0115), (.115, .282, .055, .011), (.165, .22, .05, .011), (.198, .16, .03, .011), (.205, .135, .025, .011)], RD, mirror="x")]
    tas = grp("tassel", [cyl("knot", [0, .128, 0], .018, .026, RDD, round=.3), cyl("band_blue", [0, .108, 0], .021, .017, "#2f5d9a"), cyl("band_gold", [0, .092, 0], .0225, .017, "#d9a834"),
                         grp("brush", [lathe("fringe", [0, .042, 0], [[.039, -.042], [.033, -.02], [.022, .02], [.018, .044]], RD),
                                       grp("strands", [box("cut", [0, 0, 0], [.014, .12, .006], RDD)], at=[0, -.015, 0], mode="sub", repeat=rad(11, .037))])], at=[.208, 0, .025], mirror="x")
    return spec("Soft lucky pouch: flattened ellipsoid belly blended into a narrow neck, gathered folds as tapering ridges, a flared pleated and scalloped mouth, red tie with cream wraps. "
                "Raised embroidery flowers clipped to the belly. Two cords to banded tassels, mirrored.",
                "pouch", ["lucky pouch", "silk bag", "bokjumeoni", "purse", "coin pouch"], "surface",
                [L("Silk", body+folds+[top]+emb+[tas], .55), L("Rope", tie+cords, .7)],
                {"Silk": {"material": "silk", "hollow": True}, "Rope": {"material": "silk"}}, scale=2)


# ---------------------------------------------------------------- norigae
def pendant_norigae():
    CO, COD, J, JD, G = "#d4786a", "#a4473c", "#9cccae", "#5e9274", "#c39a3c"
    loop = grp("loop", [S("cylinder", "out", [0, 0, 0], [.044, .012, .072], CO, rotate=[90, 0, 0]), S("cylinder", "in", [0, 0, 0], [.022, .05, .05], CO, rotate=[90, 0, 0], mode="sub")], at=[0, .443, 0])
    eye = lambda n, x, y, ro: grp(n, [cyl("o", [0, 0, 0], ro, .014, CO, axis="z", round=.3), cyl("i", [0, 0, 0], ro*.42, .05, COD, axis="z", mode="sub")], at=[x, y, 0])
    knot = [cyl("stem", [0, .40, 0], .008, .055, CO), eye("top", 0, .404, .019), eye("left", -.026, .382, .022), eye("right", .026, .382, .022), eye("low", 0, .362, .019),
            box("heart", [0, .382, 0], [.024, .024, .018], COD, rotate=[0, 0, 45]), cyl("neck", [0, .345, 0], .008, .03, CO), cyl("bead", [0, .340, 0], .014, .014, G, round=.4),
            cyl("drop", [0, .225, 0], .009, .04, CO)]
    disc = [cyl("jade", [0, .285, 0], .056, .024, J, axis="z", round=.3),
            ]
    flower = [grp("petals", [ball("petal", [0, 0, 0], [.036, .0085, .012], COD)], at=[0, .285, .012], repeat=rad(8, .019, "z")),
              grp("tips", [ball("tip", [0, 0, 0], .011, COD)], at=[0, .285, .0115], repeat=rad(8, .040, "z")),
              cyl("eye", [0, .285, .013], .012, .012, G, axis="z", round=.4)]
    def tassel(x, z, i):
        return grp(f"tassel{i}", [ball("head", [0, .213, 0], [.028, .030, .028], COD), cyl("wrap", [0, .196, 0], .015, .014, G), cyl("wrap2", [0, .183, 0], .0165, .014, CO, round=.2),
                                  grp("brush", [lathe("fringe", [0, .089, 0], [[.026, -.089], [.022, -.04], [.017, .02], [.012, .09]], CO),
                                                grp("strands", [box("cut", [0, 0, 0], [.009, .15, .004], COD)], at=[0, .05, 0], mode="sub", repeat=rad(9, .0215))])], at=[x, 0, z])
    split = [rod("branch", (0, .235, 0), (.034, .212, 0), .007, CO, mirror="x")]
    return spec("Norigae hanging upright: a long hanging loop, a knot of five cord eyes around a square heart, a jade disc with a turned groove and a raised coral flower, three fringed tassels with wrapped heads.",
                "pendant", ["norigae", "tassel pendant", "charm", "tassel ornament"], "held",
                [L("Rope", [loop]+knot+split+[tassel(-.035, -.004, 0), tassel(.035, -.004, 1), tassel(0, .009, 2)], .75), L("Stone", disc, .25), L("Cloth", flower, .6)],
                {"Rope": {"material": "silk"}, "Stone": {"material": "jade"}, "Cloth": {"material": "silk"}})


# ---------------------------------------------------------------- hairpins
def hairpins_brass():
    def shaft():
        return [lathe("shaft", [0, .15, 0], [[0, -.15], [.0075, -.12], [.011, -.06], [.0115, .10], [.0125, .15]], BR),
                cyl("collar1", [0, .298, 0], .019, .012, BRL, round=.3), cyl("neck", [0, .312, 0], .013, .02, BRD), cyl("collar2", [0, .326, 0], .018, .012, BRL, round=.3)]
    crown = shaft() + [ball("cup", [0, .348, 0], [.05, .044, .036], BR),
        *[spl(f"prong{i}", [(0, .35, 0, .0105), (x*.6, .378+y*.2, 0, .01), (x, .385+y, 0, .01)], BR, blend=.006) for i, (x, y) in enumerate(((-.052, -.006), (-.03, .028), (0, .045), (.03, .028), (.052, -.006)))],
        *[ball(f"bud{i}", [x, .385+y, 0], .028, BRL) for i, (x, y) in enumerate(((-.052, -.006), (-.03, .028), (0, .045), (.03, .028), (.052, -.006)))],
        ball("boss", [0, .362, .016], .022, BRL)]
    paddle = shaft() + [spl("swan_neck", [(0, .33, 0, .012), (-.012, .352, 0, .011), (-.004, .372, 0, .011), (.008, .39, 0, .013)], BR),
        grp("head", [oval("leaf", [.012, .418, 0], .082, .098, .018, BR, -25),
                     oval("rim_in", [.012, .418, .009], .062, .078, .008, BRD, -25, mode="sub"),
                     *[cyl(f"hole{i}", [.012+x, .418+y, 0], .0085, .08, BRD, axis="z", mode="sub") for i, (x, y) in enumerate(((0, .024), (.014, .006), (-.012, .002), (.002, -.018), (.018, -.016), (-.018, .022)))],
                     ball("heart", [.014, .421, .003], [.019, .019, .014], BRL)])]
    return spec("A pair of binyeo pins standing crossed: tapered turned shafts to a point, ringed collars. One head is a fan of five budded prongs, the other a curved neck with a pierced leaf-shaped paddle.",
                "hairpin", ["binyeo", "hair stick", "hair pin", "pair of hairpins"], "held",
                [L("Metal", [grp("crown_pin", crown, at=[.03, 0, .008], rotate=[0, 0, 11]), grp("leaf_pin", paddle, at=[-.03, 0, -.008], rotate=[0, 0, -11])], .35, 1)],
                {"Metal": {"material": "brass"}}, scale=2)


# ---------------------------------------------------------------- butterfly padlock
def padlock_butterfly():
    cy = .115
    up = lambda n, c, d, gr=0: [oval(n+"_up", [.078, .037, 0], .165+gr, .092+gr, d, c, 24), oval(n+"_tip", [.122, .065, 0], .07+gr, .062+gr, d, c)]
    lo = lambda n, c, d, gr=0: [oval(n+"_low", [.057, -.047, 0], .098+gr, .118+gr, d, c, 35), oval(n+"_tail", [.085, -.078, 0], .052+gr, .05+gr, d, c)]
    wing = grp("wing", up("w", BR, .028) + lo("w", BR, .028) + [
        grp("sunk_up", [oval("s", [.083, .042, 0], .118, .052, .02, BRD, 26), ], at=[0, 0, .019], mode="sub"),
        grp("sunk_low", [oval("s", [.058, -.05, 0], .05, .068, .02, BRD, 35)], at=[0, 0, .019], mode="sub"),
        rod("vein_a", (.012, .008, .012), (.128, .07, .012), .006, BR), rod("vein_b", (.012, -.008, .012), (.082, -.082, .012), .006, BR),
        *[ball(f"stud{i}", [x, y, z], d, BRL) for i, (x, y, z, d) in enumerate(((.136, .069, .016, .022), (.106, .039, .012, .018), (.062, .056, .014, .016), (.075, -.038, .014, .016), (.048, -.074, .014, .018)))],
        *[cyl(f"bite{i}", [x, y, 0], r, .1, BRD, axis="z", mode="sub") for i, (x, y, r) in enumerate(((.17, .03, .014), (.095, .098, .011), (.112, -.045, .015), (.052, -.122, .012)))],
    ], at=[0, cy, 0], mirror="x")
    body = [cyl("barrel", [0, cy+.052, -.012], .024, .17, BRD, axis="x", round=.15),
            grp("abdomen", [lathe("thorax", [0, cy-.015, .022], cr([(0, -.098), (.018, -.085), (.026, -.04), (.024, .0), (.02, .028), (.027, .045), (.02, .065), (0, .07)], 20), BRL),
                            grp("segments", [ring("seg", -.004, .004, .05, .02, BRD)], at=[0, cy-.05, .022], mode="sub", repeat=lin(1, 4, 1, 0, .022, 0))]),
            ball("head", [0, cy+.066, .022], [.044, .036, .036], BRL),
            spl("antenna", [(.008, cy+.075, .02, .01), (.022, cy+.11, .016, .01), (.048, cy+.118, .014, .01), (.056, cy+.102, .014, .011)], BR, mirror="x")]
    sh = [grp("bow", [ring("u", -.0, .001, .001, 0, BR)], at=[0, 0, 0])]
    sh = [grp("bow", [cyl("o", [0, 0, 0], .085, .03, BR, axis="z", round=.45), cyl("i", [0, 0, 0], .055, .1, BR, axis="z", mode="sub"), box("upper", [0, .1, 0], [.3, .2, .1], BR, mode="intersect")], at=[0, .245, -.012]),
          cyl("leg", [.07, .202, -.012], .0155, .09, BR, mirror="x"),
          cyl("collar", [-.07, .205, -.012], .022, .018, BRL, round=.2), cyl("collar2", [-.07, .18, -.012], .022, .012, BRD)]
    return spec("Butterfly lock facing front: two wings (one built, mirrored) as layered oval plates with sunk panels, raised veins and studs, scalloped bites; a segmented body with head and antennae; a lock barrel behind and a U shackle.",
                "padlock", ["butterfly lock", "lock", "brass lock", "latch"], "surface",
                [L("Metal", [wing]+body+sh, .35, 1)], {"Metal": {"material": "brass", "hollow": True}}, scale=2)


# ---------------------------------------------------------------- lidded brass bowl
def bowl_brass_lidded():
    body = [lathe("body", [0, 0, 0], cr([(.085, .022), (.122, .035), (.152, .068), (.166, .11), (.17, .15), (.172, .186)], 20), BR),
            ring("foot", 0, .028, .098, .08, BR),
            lathe("cavity", [0, 0, 0], cr([(0, .042), (.09, .046), (.135, .075), (.15, .115), (.156, .16), (.157, .2)], 20), BRD, mode="sub"),
            ring("lip", .172, .188, .178, .157, BRL, round=.2),
            ring("girdle", .148, .154, .1745, .165, BRL)]
    lid = [ring("flange", .186, .206, .186, .146, BR, round=.25),
           lathe("dome", [0, 0, 0], cr([(.181, .202), (.165, .222), (.13, .243), (.09, .255), (0, .262)], 16) , BR),
           lathe("under", [0, 0, 0], [[.15, .18], [.148, .206], [.11, .228], [0, .242]], BRD, mode="sub"),
           ring("step", .244, .266, .092, .0, BR, round=.15),
           ring("groove_ring", .262, .27, .072, .062, BRL),
           lathe("knob", [0, .296, 0], cr([(.026, -.032), (.014, -.018), (.016, -.008), (.029, .006), (.027, .022), (.012, .032), (0, .034)], 18), BRL)]
    return spec("Turned brass rice bowl: smooth lathe body hollowed, standing on a foot ring, moulded lip and girdle; a loose domed lid with flange, raised flat crown and a turned knob.",
                "bowl", ["rice bowl", "brass bowl", "lidded bowl", "bangjja"], "surface",
                [L("Metal", body, .35, 1), L("Metal_lid", lid, .35, 1)],
                {"Metal": {"material": "brass"}, "Metal_lid": {"material": "brass"}}, scale=2,
                parts={"lid": {"layers": ["Metal_lid"], "joint": "loose"}})


# ---------------------------------------------------------------- spoon and chopsticks
def spoon_chopsticks():
    sx, cx = -.062, .062
    spoon = [grp("bowl", [oval("shell", [0, 0, 0], .11, .15, .03, BR, 0, round=.4),
                          ball("hollow", [0, .002, .038], [.09, .128, .06], BRD, mode="sub")], at=[sx, .475, 0]),
             spl("neck", [(sx, .41, -.002, .012), (sx, .37, -.004, .0105), (sx, .31, 0, .0115)], BR, blend=.012),
             spl("handle", [(sx, .31, 0, .0115), (sx, .20, 0, .012), (sx, .10, 0, .016), (sx, .045, 0, .0205), (sx, .022, 0, .018)], BR, blend=.008)]
    sticks = grp("sticks", [grp("stick", [box("taper", [0, .128, 0], [.017, .256, .017], BR, round=.25), box("upper", [0, .392, 0], [.021, .28, .019], BR, round=.2),
                                          box("band", [0, .50, 0], [.024, .008, .022], BRL), box("band2", [0, .48, 0], [.024, .008, .022], BRL)], at=[.02, 0, 0], mirror="x")], at=[cx, 0, 0])
    rest = [box("bar", [0, .34, -.022], [.27, .082, .032], BRL, round=.45),
            *[cyl(f"wave{i}", [x, .34+side*(.041+.075-.012), -.022], .075, .06, BRD, axis="z", mode="sub") for i, (x, side) in enumerate(((sx, 1), (cx, 1), (sx, -1), (cx, -1)))]]
    return spec("Table set standing upright, broad face forward: a long-handled round-bowled spoon and a pair of flat tapering chopsticks lying across a waved rest behind them.",
                "cutlery", ["spoon", "chopsticks", "sujeo", "spoon and chopsticks"], "held",
                [L("Metal", spoon+[sticks], .35, 1), L("Metal_rest", rest, .4, 1)],
                {"Metal": {"material": "brass"}, "Metal_rest": {"material": "brass"}}, scale=2)


# ---------------------------------------------------------------- gamasot
def cauldron_gamasot():
    body = [lathe("belly", [0, 0, 0], cr([(.13, 0), (.215, .022), (.28, .075), (.313, .14), (.322, .21), (.322, .29)], 20), IRON),
            lathe("flange", [0, 0, 0], [[.30, .158], [.39, .178], [.40, .192], [.392, .205], [.30, .218]], IRON),
            ring("rib", .248, .264, .334, .30, IRON_L, round=.2),
            ring("lip", .278, .298, .336, .30, IRON_L, round=.2),
            lathe("cavity", [0, 0, 0], cr([(0, .045), (.16, .058), (.25, .105), (.29, .18), (.298, .25), (.298, .31)], 20), IRON, mode="sub")]
    lid = [lathe("dome", [0, 0, 0], cr([(.318, .295), (.31, .322), (.27, .355), (.2, .384), (.11, .402), (0, .408)], 20), IRON),
           lathe("under", [0, 0, 0], [[.28, .27], [.27, .31], [.15, .368], [0, .38]], IRON, mode="sub"),
           ring("edge", .294, .316, .328, .26, IRON_L, round=.2),
           ring("step1", .35, .372, .256, .225, IRON_L, round=.2), ring("step2", .385, .402, .16, .14, IRON_L, round=.2),
           cyl("boss", [0, .41, 0], .07, .016, IRON_L, round=.2),
           lathe("knob", [0, .452, 0], [[.038, -.042], [.027, -.02], [.029, .022], [.043, .04], [.043, .056], [.035, .062]], IRON_L)]
    return spec("Cast-iron rice cauldron: round-bottomed hollow lathe belly with a broad hearth flange and two cast ribs, a heavy loose domed lid with stepped rings and a flared stub knob.",
                "cauldron", ["gamasot", "rice pot", "iron pot", "cooking pot"], "surface",
                [L("Iron", body, .55, 1), L("Iron_lid", lid, .5, 1)],
                {"Iron": {"material": "cast_iron"}, "Iron_lid": {"material": "cast_iron"}},
                parts={"lid": {"layers": ["Iron_lid"], "joint": "loose"}})


# ---------------------------------------------------------------- hand quern
def chip(n, at, size, rot, c): return box(n, at, size, c, mode="sub", rotate=rot)
def quern_hand():
    basin = grp("basin", [lathe("tray", [0, 0, 0], [[.27, 0], [.315, .02], [.33, .06], [.333, .11], [.325, .122]], STONE),
                          box("spout", [0, .085, .33], [.13, .064, .11], STONE, round=.55, blend=.025),
                          ring("hollow", .055, .2, .285, .0, STONE_D, mode="sub"),
                          box("channel", [0, .11, .34], [.05, .06, .2], STONE_D, mode="sub"),
                          chip("c1", [-.33, .12, .08], [.06, .06, .1], [20, 30, 40], STONE), chip("c2", [.22, .13, -.25], [.07, .05, .06], [35, 10, 30], STONE),
                          chip("c3", [.3, .0, .16], [.08, .05, .07], [10, 45, 35], STONE)])
    low = grp("lower", [cyl("stone", [0, .112, 0], .222, .13, STONE, round=.12), cyl("boss", [0, .182, 0], .04, .02, STONE_D),
                        chip("c4", [-.12, .17, .2], [.05, .04, .06], [40, 20, 35], STONE)])
    up = [grp("upper", [cyl("stone", [0, .248, 0], .216, .13, STONE, round=.12),
                        cyl("dish", [0, .314, 0], .16, .03, STONE_D, mode="sub"),
                        cyl("eye", [-.005, .3, 0], .032, .1, "#45433f", mode="sub"),
                        box("ear", [.235, .25, .03], [.14, .07, .10], STONE, round=.2),
                        cyl("ear_end", [.29, .25, .03], .052, .07, STONE, round=.2),
                        cyl("socket", [.285, .28, .03], .029, .1, STONE_D, mode="sub"),
                        chip("c5", [-.19, .31, .09], [.05, .05, .07], [25, 40, 45], STONE), chip("c6", [.02, .19, .22], [.06, .04, .05], [45, 15, 30], STONE)])]
    peg = [cyl("peg", [.285, .325, .03], .0275, .17, "#7a4a2c"), lathe("grip", [.285, .445, .03], [[.028, -.055], [.033, -.02], [.035, .05], [.028, .066], [0, .07]], "#7a4a2c")]
    return spec("Maetdol: a wide shallow stone tray with a pouring spout, a fixed lower millstone, a loose upper stone with a sunk top, feed eye and a side ear carrying an upright wooden handle. A few chipped edges.",
                "quern", ["hand mill", "millstone", "maetdol", "grinder"], "ground",
                [L("Stone", [basin, low], .9), L("Stone_upper", up, .9), L("Wood_upper", peg, .6)],
                {"Stone": {"material": "granite"}, "Stone_upper": {"material": "granite"}, "Wood_upper": {"material": "lumber"}},
                parts={"upper_stone": {"layers": ["Stone_upper", "Wood_upper"], "joint": "spin", "pivot": [0, .18, 0], "axis": [0, 1, 0]}})


# ---------------------------------------------------------------- mortars
def scale(x, k):
    y = dict(x)
    for key in ("at", "size"):
        if key in y: y[key] = R([v*k for v in y[key]])
    if "profile" in y: y["profile"] = R2(y["profile"], k)
    if "children" in y: y["children"] = [scale(c, k) for c in y["children"]]
    if "blend" in y: y["blend"] = y["blend"]*k
    return y
def R2(pr, k): return [R([a*k, b*k]) for a, b in pr]
def mortar_wood():
    W, WD, WL, P = "#75422a", "#4d2818", "#8a5434", "#9c6440"
    body = [lathe("bowl", [0, 0, 0], cr([(.135, .05), (.15, .09), (.205, .15), (.245, .23), (.255, .30), (.25, .385)], 20), W),
            lathe("foot", [0, 0, 0], [[.165, 0], [.172, .018], [.158, .045], [.135, .06]], W),
            ring("foot_ring", .056, .072, .152, .1, WD, round=.2),
            lathe("cavity", [0, 0, 0], cr([(0, .11), (.11, .125), (.18, .19), (.21, .27), (.215, .33), (.216, .42)], 18), WD, mode="sub"),
            ring("rim", .352, .40, .27, .214, WL, round=.3),
            ring("rim_line", .318, .334, .265, .251, WD, mode="sub")]
    a, b = (-.045, .135, 0), (.235, .60, -.01)
    pt = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
    pestle = [rod("tail", pt(0), pt(.55), .052, P, round=.5), rod("waist", pt(.5), pt(.9), .042, P),
              rod("collar", pt(.86), pt(.91), .052, WD, round=.3), ball("knob", pt(.97), .108, P, blend=.01)]
    return spec("Turned wooden mortar: smooth lathe bowl hollowed deep, a heavy rolled rim over a turned groove, a stepped flaring foot; a knob-ended pestle leaning in it.",
                "mortar", ["mortar and pestle", "wooden mortar", "grinding bowl", "jeolgu"], "surface",
                [L("Wood", body, .45), L("Wood_pestle", pestle, .45)],
                {"Wood": {"material": "lumber"}, "Wood_pestle": {"material": "lumber"}},
                parts={"pestle": {"layers": ["Wood_pestle"], "joint": "loose"}})


def mortar_stone():
    G, GD, GL = "#a5a297", "#7c7a73", "#b3afa3"
    chips = [chip(f"c{i}", R((r*math.cos(t), y, r*math.sin(t))), R((s, s*.8, s*1.2)), [rx, ry, 40], G) for i, (r, t, y, s, rx, ry) in enumerate(
        ((.195, 1.9, .282, .03, 30, 20), (.19, .2, .29, .022, 15, 50), (.135, 4.0, .008, .034, 40, 10), (.14, .9, .006, .028, 20, 35), (.194, 3.2, .185, .022, 45, 45)))]
    body = [lathe("foot", [0, 0, 0], [[.128, 0], [.132, .025], [.108, .06], [.098, .085]], G),
            lathe("bowl", [0, 0, 0], cr([(.092, .072), (.142, .10), (.176, .15), (.187, .21), (.184, .28)], 18), G),
            ring("rim_roll", .245, .287, .187, .13, G, round=.6, blend=.008),
            lathe("cavity", [0, 0, 0], cr([(0, .12), (.075, .13), (.12, .17), (.138, .22), (.142, .31)], 16), GD, mode="sub"), *chips]
    body = [scale(x, .9) for x in body]
    a, b = (-.035, .135, .01), (.138, .362, -.01)
    pt = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
    pestle = [rod("shaft", pt(0), pt(1), .04, GL, round=.25), rod("butt", pt(0), pt(.4), .05, GL, round=.6, blend=.02)]
    return spec("Heavy granite mortar: thick-walled round bowl with a flat rim band, hollowed, on a splayed foot, a few spalled chips; a thick stone pestle leaning in it.",
                "mortar", ["stone mortar", "mortar and pestle", "grinding stone", "hwakdok"], "surface",
                [L("Stone", body, .95), L("Stone_pestle", pestle, .9)],
                {"Stone": {"material": "granite"}, "Stone_pestle": {"material": "granite"}},
                parts={"pestle": {"layers": ["Stone_pestle"], "joint": "loose"}})


# ---------------------------------------------------------------- rice cake mallet
def mallet_rice():
    W, WD, H = "#a86f42", "#754728", "#b98450"
    hy = .80
    head = [lathe("barrel", [0, hy, 0], cr([(.092, -.19), (.104, -.10), (.11, 0), (.104, .10), (.092, .19)], 15), W, axis="x"),
            grp("end_grooves", [ring("g", -.006, .006, .066, .052, WD)], at=[.19, hy, 0], rotate=[0, 0, 90], mirror="x", mode="sub") if False else
            grp("end_grooves", [grp("g", [cyl("o", [0, 0, 0], .062, .016, WD, axis="x"), cyl("i", [0, 0, 0], .048, .05, WD, axis="x", mode="sub")], at=[.19, hy, 0])], mirror="x", mode="sub"),
            grp("girth", [grp("g", [cyl("o", [0, 0, 0], .2, .01, WD, axis="x"), cyl("i", [0, 0, 0], .0935, .05, WD, axis="x", mode="sub")], at=[.145, hy, 0])], mirror="x", mode="sub")]
    handle = [lathe("shaft", [0, .41, 0], [[.028, -.41], [.035, -.39], [.035, -.34], [.027, -.30], [.027, .20], [.033, .38]], H),
              cyl("pommel_cut", [0, .052, 0], .05, .008, WD, mode="sub") if False else cyl("shoulder", [0, hy-.115, 0], .044, .03, H, round=.3),
              box("tenon", [0, hy+.11, 0], [.05, .03, .044], H, round=.15), box("wedge", [0, hy+.12, 0], [.014, .03, .048], WD)]
    return spec("Tteok mallet standing on its handle: a fat barrel head turned across the top with ring grooves in both end faces, a round handle with a swelled grip, its wedged tenon showing on top.",
                "mallet", ["rice cake mallet", "tteok mallet", "wooden hammer", "pounder"], "held",
                [L("Wood", head, .55), L("Wood_handle", handle, .5)],
                {"Wood": {"material": "lumber"}, "Wood_handle": {"material": "lumber"}})


# ---------------------------------------------------------------- oil lamp stand
def lamp_oil_stand():
    rx = .128
    base = [cyl("pan", [0, .016, 0], .135, .032, BR, round=.15), ring("pan_rim", .024, .05, .14, .122, BRL, round=.25),
            lathe("mound", [0, 0, 0], [[.085, .028], [.075, .042], [.045, .052], [.03, .066]], BR)]
    stem = [lathe("stem", [0, 0, 0], cr([(.03, .05), (.015, .09), (.02, .125), (.017, .14), (.035, .165), (.018, .19), (.015, .215), (.022, .245), (.04, .265)], 22), BRL),
            cyl("disc1", [0, .135, 0], .03, .012, BR, round=.3), cyl("disc2", [0, .215, 0], .028, .012, BR, round=.3)]
    cup = grp("cup", [lathe("bowl", [0, 0, 0], cr([(.035, .258), (.08, .275), (.106, .30), (.116, .338)], 12), BR),
                      lathe("hollow", [0, 0, 0], [[0, .287], [.065, .294], [.095, .315], [.104, .35]], BRD, mode="sub"),
                      ring("lip", .33, .345, .122, .103, BRL, round=.25)])
    wick = [spl("wick_holder", [(-.10, .328, 0, .014), (-.127, .355, 0, .012), (-.13, .395, 0, .01)], BRL)]
    post = [cyl("post", [rx, .29, 0], .0105, .54, BR), cyl("foot_boss", [rx, .042, 0], .02, .03, BRL, round=.3),
            cyl("clasp", [rx-.008, .336, 0], .018, .022, BRL, round=.3),
            grp("eye", [cyl("o", [0, 0, 0], .03, .016, BR, axis="z", round=.3), cyl("i", [0, 0, 0], .013, .05, BR, axis="z", mode="sub")], at=[rx, .58, 0]),
            spl("hook", [(rx, .515, 0, .01), (.075, .50, 0, .01), (.04, .522, 0, .01), (.012, .505, 0, .01), (.012, .48, 0, .011)], BR)]
    return spec("Brass lamp stand: a rimmed drip pan, a turned baluster stem, an open oil cup with a lip and an upturned wick holder; a tall side rod from the pan with a ring top and a curled hook for the wick pick.",
                "oil_lamp", ["lamp", "lamp stand", "deungjan", "brass lamp"], "surface",
                [L("Metal", base+stem+[cup]+wick+post, .35, 1)], {"Metal": {"material": "brass"}},
                contents=["oil"], sockets={"flame": {"for": "fire", "at": [-.13, .405, 0], "size": .02}})


DIRS = {"pouch_silk": "clothing", "pendant_norigae": "jewellery", "hairpins_brass": "jewellery", "padlock_butterfly": "hardware", "bowl_brass_lidded": "tableware",
        "spoon_chopsticks": "tableware", "cauldron_gamasot": "kitchen", "quern_hand": "kitchen", "mortar_wood": "kitchen", "mortar_stone": "kitchen",
        "mallet_rice": "tools", "lamp_oil_stand": "lighting"}
if __name__ == "__main__":
    memo = ROOT / "_scratch/kr04/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or DIRS:
        d = ROOT / "korean/props" / DIRS[t] / t / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
