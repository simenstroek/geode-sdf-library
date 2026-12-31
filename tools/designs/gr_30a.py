"""Grow sheet 30 rows 1-2 (window box .. windsock) and the repairs of sandals and ballet_slippers."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_28d import at_, solid, outline, lugs, WORN
OUT.clear()

GARDEN = dict(setting=["home", "garden"])
FAIR = dict(setting=["festival", "playground"])
TAU = 2*math.pi


def water(x, y, z, size): return {"water": {"for": "water", "at": P(x, y, z), "size": size}}
def fire(x, y, z, size): return {"flame": {"for": "fire", "at": P(x, y, z), "size": size}}


def leaf(n, x, y, z, yaw, pitch, L, w, c, t=.008):
    """Flat leaf starting at (x, y, z), pointing to yaw, raised by pitch degrees."""
    d = (cs(pitch)*sn(yaw), sn(pitch), cs(pitch)*cs(yaw))
    return ball(n, P(x+d[0]*L*.46, y+d[1]*L*.46, z+d[2]*L*.46), [w, t, L*.96], c, rotate=[round(-pitch, 2), round(yaw, 2), 0])


def flower(n, x, y0, y1, z, petal, heart, R=.032):
    stem = rod(f"{n}s", [x, y0, z], [x, y1, z], .008, "#5d8a3a")
    pet = [ball(f"{n}p{k}", P(x+R*.62*sn(k*60), y1, z+R*.62*cs(k*60)), [R*.74, .022, R*1.08], petal, rotate=[0, k*60, 0]) for k in range(6)]
    return stem, pet+[ball(f"{n}h", [x, y1+.005, z], [R*.7, R*.45, R*.7], heart)]


@piece("window_box")
def window_box():
    # window box 80 x 26 cm, box 22 cm high, flowers to about 44 cm
    A, D = "#c6844c", "#a96a3a"
    body = [bx("body", -.375, .375, .030, .205, -.11, .11, A, round=.01), bx("cavity", -.350, .350, .06, .3, -.085, .085, D, mode="sub"),
            box("slats_z", [0, .115, .11], [.006, .15, .012], D, mode="sub", repeat=lin(9, 1, 1, .075), mirror="z"),
            box("slats_x", [.375, .115, 0], [.012, .15, .006], D, mode="sub", repeat=lin(1, 1, 2, 0, 0, .08), mirror="x")]
    trim = [grp("rim", [bx("o", -.40, .40, .190, .225, -.13, .13, A, round=.12), bx("i", -.350, .350, .1, .3, -.085, .085, D, mode="sub")]),
            bx("base", -.395, .395, .018, .050, -.125, .125, D, round=.12), bx("foot", .30, .385, 0, .025, -.122, -.07, D, mirror="xz"), bx("foot_front", .30, .385, 0, .025, .07, .122, D, mirror="x")]
    soil = [bx("soil", -.352, .352, .055, .200, -.087, .087, "#4a3426")]
    rnd = random.Random(4)
    leaves, stems, white, pink, purple, gold = [], [], [], [], [], []
    for i, x in enumerate((-.29, -.20, -.10, 0, .10, .19, .28)):
        z = (.022, -.028)[i % 2]
        for k in range(7):
            yaw = k*360/7+rnd.uniform(-20, 20)
            leaves.append(leaf(f"l{i}_{k}", x, .200+rnd.uniform(0, .035), z, yaw, rnd.uniform(18, 62), rnd.uniform(.085, .115), .050, ("#4f8a34", "#6aa344")[k % 2], t=.022))
    spots = [(-.31, .315, .035, "w"), (-.235, .345, -.035, "w"), (-.25, .285, .065, "p"), (-.155, .315, .060, "w"), (-.09, .350, -.020, "w"), (-.02, .300, .070, "w"),
             (.07, .375, -.045, "u"), (.13, .335, .020, "u"), (.04, .345, -.010, "u"), (.215, .330, .050, "p"), (.305, .310, .010, "p"), (.26, .355, -.050, "u"), (-.33, .28, -.045, "p")]
    for i, (x, y, z, k) in enumerate(spots):
        petal, heart, to = {"w": ("#f6f2e6", "#f0c030", white), "p": ("#e2687a", "#f3c64a", pink), "u": ("#b98ad0", "#f3d66a", purple)}[k]
        s, f = flower(f"f{i}", x, .2, y, z, petal, heart, .040 if k == "w" else .034)
        stems.append(s); to += f[:-1]; gold.append(f[-1])
    return "Wooden window box 80 cm: slatted sides, moulded rim and foot, soil with leaves and three kinds of flowers", [
        layer("Wood", "lumber", body+trim), layer("Soil", "soil", soil, rough=.95), layer("Leaf", "leaf", leaves+stems), layer("Flower_white", "flower", white),
        layer("Flower_pink", "flower", pink), layer("Flower_purple", "flower", purple), layer("Flower_yellow", "flower", gold)], dict(GARDEN, mount="surface")


@piece("raised_garden_bed")
def raised_garden_bed():
    # raised bed 1.3 x .85 m, planks .30 high, young vegetables to .52
    A, D, G, G2 = "#d6ab74", "#bd8e5a", "#5fa23e", "#8cc456"
    walls = []
    for k in range(3):
        y0 = .012+k*.098; y1 = y0+.092
        walls += [bx(f"long{k}", -.63, .63, y0, y1, .385, .425, A, round=.08, mirror="z"), bx(f"short{k}", .605, .645, y0, y1, -.40, .40, A, round=.08, mirror="x")]
    posts = [bx("post", .585, .665, 0, .325, .365, .445, D, round=.08, mirror="xz"), bx("liner", -.615, .615, .02, .26, .37, .39, D, mirror="z"), bx("liner_x", .59, .61, .02, .26, -.39, .39, D, mirror="x")]
    soil = [bx("soil", -.60, .60, 0, .255, -.375, .375, "#4b3528"), grp("lumps", [ball(f"m{i}", [x, .248, z], [.34, .055, .24], "#4b3528", blend=.03) for i, (x, z) in enumerate(((-.35, .1), (.1, -.12), (.33, .12), (-.1, .18)))])]
    rnd = random.Random(7); big, light, stems = [], [], []
    for i, (x, z, L, n) in enumerate(((-.43, -.20, .23, 7), (-.14, -.19, .27, 8), (.16, -.21, .28, 8), (.44, -.16, .22, 7), (.43, .11, .21, 9), (-.42, .08, .19, 6))):
        to = light if i in (3, 4) else big
        stems.append(rod(f"st{i}", [x, .24, z], [x, .31, z], .012, G2))
        for k in range(n):
            yaw = k*360/n*1.0+rnd.uniform(-18, 18)+i*25; pitch = rnd.uniform(32, 72)
            ln = L*rnd.uniform(.8, 1.1); to.append(leaf(f"v{i}_{k}", x, .265, z, yaw, pitch, ln, L*.42, G2 if i in (3, 4) else G, t=.048))
            to.append(rod(f"rib{i}_{k}", [x, .27, z], [x+ln*.95*cs(pitch)*sn(yaw), .265+ln*.95*sn(pitch), z+ln*.95*cs(pitch)*cs(yaw)], .008, G2 if i in (3, 4) else G, round_=1))
    for i, (x, z) in enumerate(((-.24, .20), (-.03, .09), (.08, .26), (.24, .22), (-.02, .27), (.20, .03))):
        for k in range(4):
            light.append(leaf(f"sd{i}_{k}", x, .262, z, k*90+i*20, 30, .085, .050, G2, t=.032))
    red = []
    for i, (x, z) in enumerate(((-.27, .06), (-.235, .075), (-.265, .10))):
        stems.append(rod(f"rs{i}", [x, .24, z], [x, .30, z], .006, G2))
        red += [ball(f"r{i}_{k}", P(x+.018*sn(k*72), .302, z+.018*cs(k*72)), [.026, .022, .036], "#d8542c", rotate=[0, k*72, 0]) for k in range(5)]
    return "Raised garden bed 1.3 m: three plank courses, corner posts, soil and young vegetables", [
        layer("Wood", "lumber", walls+posts), layer("Soil", "soil", soil, rough=.95), layer("Leaf", "leaf", big+stems), layer("Leaf_light", "leaf", light), layer("Flower", "flower", red)], dict(GARDEN)


@piece("greenhouse_small")
def greenhouse_small():
    # small aluminium greenhouse 2.0 wide x 2.5 long, eaves 1.55, ridge 2.25; door in the front gable
    A, GL, W = "#c3c8cc", "#cfe6e4", "#b98e5c"
    X, Z, E, R, b = 1.0, 1.25, 1.55, 2.22, .022
    bar = lambda n, p, q, r=b, **k: rod(n, p, q, r, A, **k)
    f = [bx("sill_x", -X-.035, X+.035, 0, .09, Z-.035, Z+.035, A, mirror="z"), bx("sill_z", X-.035, X+.035, 0, .09, -Z, Z, A, mirror="x")]
    for i, z in enumerate((-Z, -Z/3, Z/3, Z)):
        f += [bar(f"post{i}", [X, .05, z], [X, E, z], mirror="x"), bar(f"rafter{i}", [X, E, z], [0, R, z], mirror="x")]
    f += [bar("eave", [X, E, -Z], [X, E, Z], .03, mirror="x"), bar("ridge", [0, R, -Z-.03], [0, R, Z+.03], .035), bar("purlin", [.5, (E+R)/2, -Z], [.5, (E+R)/2, Z], .018, mirror="x"),
          bar("tie", [-X, E, Z], [X, E, Z], mirror="z"), bar("back_mid", [-.33, .05, -Z], [-.33, E+(R-E)*.67, -Z], mirror="x"), bar("door_jamb", [.42, .05, Z], [.42, E+(R-E)*.58, Z], mirror="x"),
          bar("lintel", [-.42, 1.86, Z], [.42, 1.86, Z]), bar("brace", [X, .1, Z/3+.05], [X, E-.05, Z-.05], .014, mirror="x")]
    # panes: walls and roof, each one thin clear sheet
    gable = lambda n, z: grp(n, [poly("p", [(-X, .08), (X, .08), (X, E), (0, R), (-X, E)], z-.008, z+.008, GL)])
    front = gable("front", Z); front["children"].append(bx("doorway", -.42, .42, 0, 1.86, Z-.1, Z+.1, GL, mode="sub"))
    slope_len = math.hypot(X, R-E); ang = math.degrees(math.atan2(R-E, X))
    panes = [bx("side", X-.008, X+.008, .08, E, -Z, Z, GL, mirror="x"), front, gable("back", -Z),
             grp("roof", [box("r", [X/2, (E+R)/2, 0], [slope_len, .016, 2*Z], GL, rotate=[0, 0, -round(ang, 3)])], mirror="x")]
    door = [bar("d_side", [.395, .10, Z+.03], [.395, 1.83, Z+.03], .02, mirror="x"), bar("d_top", [-.395, 1.83, Z+.03], [.395, 1.83, Z+.03], .02),
            bar("d_bot", [-.395, .11, Z+.03], [.395, .11, Z+.03], .028), bar("d_mid", [-.395, .95, Z+.03], [.395, .95, Z+.03], .018), bar("handle", [.30, .98, Z+.065], [.30, 1.16, Z+.065], .016),
            bar("h1", [.33, .99, Z+.04], [.30, .99, Z+.065], .012), bar("h2", [.33, 1.15, Z+.04], [.30, 1.15, Z+.065], .012)]
    dglass = [bx("d_pane", -.39, .39, .11, 1.82, Z+.022, Z+.038, GL)]
    bench = []
    for y in (.75, 1.2):
        bench += [bx(f"shelf{int(y*100)}_{k}", .56+k*.135, .67+k*.135, y, y+.035, -Z+.06, Z-.18, W, round=.1, mirror="x") for k in range(3)]
    bench += [rod(f"leg{i}", [.60, .05, z], [.60, 1.2, z], .018, W, mirror="x") for i, z in enumerate((-1.14, -.05, 1.02))]
    bench += [rod(f"arm{i}{int(y*10)}", [.58, y-.005, z], [.98, y-.005, z], .016, W, mirror="x") for i, z in enumerate((-1.14, -.05, 1.02)) for y in (.75, 1.2)]
    return "Small aluminium greenhouse: gabled frame, clear panes, hinged front door, empty slatted staging inside", [
        layer("Aluminium", "aluminium", f), layer("Glass", "clear_glass", panes, hollow=True), layer("Aluminium_door", "aluminium", door), layer("Glass_door", "clear_glass", dglass), layer("Wood", "lumber", bench)], dict(
        GARDEN, parts={"door": part(["Aluminium_door", "Glass_door"], "hinge", [-.40, .1, Z+.03], [0, 1, 0])})


@piece("lawn")
def lawn():
    # square of turf 1 x 1 m, 12 cm thick, gently uneven top
    G, G2, S1, S2 = "#5f9a36", "#73ad40", "#6e4c31", "#8a6440"
    soil = [bx("earth", -.49, .49, .030, .085, -.49, .49, S1, round=.01), bx("under", -.475, .475, 0, .032, -.475, .475, S2, round=.02)]
    turf = [bx("turf", -.50, .50, .080, .115, -.50, .50, G, round=.3)]
    turf += [ball(f"rise{i}", [x, .105, z], [w, .040, w*.8], G, blend=.03) for i, (x, z, w) in enumerate(((-.22, -.2, .46), (.24, .14, .42), (-.15, .27, .34), (.22, -.27, .34), (0, .02, .30)))]
    rnd = random.Random(3); tufts = []
    spots = [(t, .475) for t in (-.42, -.23, -.02, .2, .41)]+[(t, -.475) for t in (-.3, .05, .34)]+[(.475, t) for t in (-.34, -.08, .17, .38)]+[(-.475, t) for t in (-.18, .14, .36)]
    spots += [(-.28, -.05), (.08, -.18), (.30, .30), (-.12, .15), (.34, -.08), (-.3, .28)]
    for i, (x, z) in enumerate(spots):
        for k in range(5):
            a = k*72+rnd.uniform(-20, 20); lean = 0 if k == 0 else .028
            tufts.append(rod(f"t{i}_{k}", [x, .10, z], [x+lean*sn(a), .150+rnd.uniform(-.008, .012), z+lean*cs(a)], .0075, G2, round_=1))
    return "Patch of lawn 1 m square: turf with a gently uneven top and a few tufts, two bands of soil", [
        layer("Grass", "grass", turf, rough=.95), layer("Grass_tufts", "grass", tufts, rough=.95), layer("Soil", "soil", soil, rough=.95)], dict(GARDEN)


@piece("chiminea")
def chiminea():
    # clay chiminea 1.15 m: round belly 62 cm wide on three legs, chimney with lip, open mouth
    C, D, L_ = "#c4784d", "#a85f39", "#d18a5e"
    belly = [[.13, .18], [.25, .24], [.305, .34], [.315, .43], [.295, .54], [.22, .65], [.135, .72], [.11, .78], [.098, .95], [.105, 1.085]]
    cut = [[.10, .215], [.22, .265], [.27, .35], [.28, .43], [.26, .53], [.19, .62], [.10, .70], [.075, .78], [.065, .95], [.07, 1.2]]
    mouth_ = lambda n, r, z0, z1, c, **k: cyl(n, [0, .43, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    body = grp("body", [lathe("out", [0, 0, 0], belly, C), grp("collar", [mouth_("o", .200, .12, .296, C)], blend=.02), lathe("in", [0, 0, 0], cut, "#6b3e2a", mode="sub"),
                        mouth_("open", .163, 0, .5, "#6b3e2a", mode="sub", blend=.006)])
    trim = [torus("mouth_rim", [0, .43, .292], .183, .025, L_, axis="z"), torus("lip", [0, 1.095, 0], .100, .026, L_), torus("neck_band", [0, .765, 0], .115, .018, D),
            grp("waist_band", [torus("t", [0, .43, 0], .312, .016, D), bx("gap", -.2, .2, .2, .7, .1, .5, D, mode="sub")])]
    legs = []
    for k, a in enumerate((60, 180, 300)):
        u = (sn(a), cs(a))
        legs.append(fine(f"leg{k}", [spl("s", [[u[0]*.16, .24, u[1]*.16, .050], [u[0]*.215, .12, u[1]*.215, .036], [u[0]*.26, .033, u[1]*.26, .033]], D)], 1))
    return "Terracotta chiminea 1.15 m: round belly with open rimmed mouth, tall chimney with lip, three splayed legs, empty", [
        layer("Terracotta", "terracotta", [body, *trim, *legs], rough=.8)], dict(GARDEN, sockets=fire(0, .24, .02, .3))


@piece("brick_barbecue")
def brick_barbecue():
    # brick grill 1.6 m wide with shelves, 1.5 m high, .65 deep
    B1, M, S_, K, W = "#b86a4a", "#9b9690", "#c8cbce", "#3c3d40", "#b88550"
    def brick(n, x0, x1, y0, y1, z0, z1):
        kids = [bx("b", x0, x1, y0, y1, z0, z1, B1)]
        h = .09; i = 0; y = .08
        while y < y1-.02:
            if y > y0+.02: kids.append(bx(f"bed{i}", x0-.1, x1+.1, y-.006, y+.006, z0-.1, z1+.1, M, mode="seam", blend=.006))
            top = min(y+h, y1); bot = max(y, y0)
            if top-bot > .03:
                for axis, a0, a1 in (("x", x0, x1), ("z", z0, z1)):
                    p = a0+(.09 if i % 2 else .18); j = 0
                    while p < a1-.05:
                        if a1-a0 > .2:
                            kids.append(bx(f"h{axis}{i}_{j}", p-.005, p+.005, bot, top, z0-.05, z1+.05, M, mode="seam", blend=.005) if axis == "x" else
                                        bx(f"h{axis}{i}_{j}", x0-.05, x1+.05, bot, top, p-.005, p+.005, M, mode="seam", blend=.005))
                        p += .19; j += 1
            y += h; i += 1
        return grp(n, kids)
    base = [bx("plinth", -.50, .50, 0, .08, -.31, .31, M, round=.02), bx("hearth", -.38, .38, .52, .60, -.29, .28, M)]
    walls = [brick("wall_l", -.48, -.34, .08, 1.30, -.29, .29), brick("wall_r", .34, .48, .08, 1.30, -.29, .29), brick("back", -.34, .34, .08, 1.38, -.29, -.17),
             brick("step_l", -.48, -.34, 1.30, 1.43, -.29, .12), brick("step_r", .34, .48, 1.30, 1.43, -.29, .12), brick("top_l", -.48, -.34, 1.43, 1.53, -.29, -.08), brick("top_r", .34, .48, 1.43, 1.53, -.29, -.08)]
    steel = [bx("panel", -.355, .355, .74, .86, .255, .30, S_, round=.1), bx("tray", -.345, .345, .80, .83, -.175, .26, K)]
    for k, y in enumerate((.93, 1.16)):
        steel += [bx(f"g_side{k}", .315, .345, y-.012, y+.012, -.175, .26, K, mirror="x"), rod(f"g_front{k}", [-.34, y, .255], [.34, y, .255], .014, S_),
                  cyl(f"g_bar{k}", [0, y, .04], .009, .43, S_, axis="z", repeat=lin(12, 1, 1, .052))]
    knobs = [grp(f"knob{i}", [cyl("base", [x, .80, .305], .034, .012, S_, axis="z"), cyl("cap", [x, .80, .325], .025, .03, K, axis="z", round=.15), bx("grip", x-.006, x+.006, .778, .822, .335, .355, K)]) for i, x in enumerate((-.24, -.08, .08, .24))]
    steel += [bx("shelf_l", -.82, -.47, .93, .965, -.20, .22, S_, round=.15), rod("br_l1", [-.47, .78, .12], [-.66, .93, .12], .014, S_), rod("br_l2", [-.47, .78, -.12], [-.66, .93, -.12], .014, S_),
              bx("frame_r", .47, .82, .90, .93, -.20, .22, S_, round=.15), rod("br_r1", [.47, .76, .12], [.66, .91, .12], .014, S_), rod("br_r2", [.47, .76, -.12], [.66, .91, -.12], .014, S_)]
    wood = [bx(f"slat{k}", .49+k*.082, .555+k*.082, .925, .96, -.19, .21, W, round=.1) for k in range(4)]
    wood += [bx(f"rack{k}", -.30+k*.135, -.21+k*.135, .115, .15, -.17, .27, W, round=.15) for k in range(5)]
    wood += [bx("batten", -.34, .34, .08, .118, .14, .19, W), bx("batten2", -.34, .34, .08, .118, -.12, -.07, W)]
    return "Brick barbecue: stepped brick walls, two grill grates, steel front with four knobs, side shelves, empty wood store below, unlit", [
        layer("Brick", "brick", walls), layer("Concrete", "concrete", base), layer("Steel", "steel", steel), layer("Steel_knobs", "steel", knobs, rough=.3), layer("Wood", "lumber", wood)], dict(GARDEN, sockets=fire(0, .85, .02, .55))


@piece("hot_tub")
def hot_tub():
    # round wooden hot tub 2.1 m across, rim .95 high, two steps; empty
    A, D, W, S_ = "#b97a45", "#98602f", "#eef0f1", "#b9bfc5"
    staves = grp("staves", [lathe("o", [0, 0, 0], [[.99, .03], [1.01, .06], [1.01, .86]], A), cyl("i", [0, .6, 0], .93, 1.0, D, mode="sub"),
                            box("joint", [0, .46, 0], [.014, .9, .05], D, mode="sub", repeat=rad(44, 1.012))])
    foot = [ring("kick", 0, .07, .96, .88, "#5b4a3c"), cyl("floor", [0, .08, 0], .95, .08, D)]
    bands = [ring("band_lo", .17, .225, 1.028, .98, S_), ring("band_hi", .70, .755, 1.028, .98, S_)]
    shellp = [[.90, .12], [.90, .86], [1.00, .86], [1.06, .885], [1.062, .945], [1.02, .975], [.90, .975], [.85, .95], [.82, .80], [.78, .56], [.56, .53], [.53, .34], [.50, .22], [.001, .22]]
    acrylic = [grp("liner", [lathe("o", [0, 0, 0], [[.905, .12], [.905, .86], [1.00, .862], [1.06, .885], [1.062, .945], [1.02, .975], [.90, .976]], W),
                             lathe("i", [0, 0, 0], [[.001, .20], [.52, .22], [.56, .50], [.60, .54], [.76, .57], [.82, .84], [.87, .95], [.89, 1.05]], W, mode="sub")])]
    jets = [cyl(f"jet{i}", P(.775*sn(a), .71, .775*cs(a)), .045, .08, S_, axis="z", rotate=[0, a, 0]) if False else ball(f"jet{i}", P(.79*sn(a), .70, .79*cs(a)), [.085, .085, .085], S_) for i, a in enumerate((60, 120, 180, 240, 300, 0))]
    pads = [ball(f"pad{i}", P(.955*sn(a), .975, .955*cs(a)), [.26, .09, .10], "#8c949c", rotate=[0, a, 0]) for i, a in enumerate((150, 210, 285))]
    knobs = [cyl("control", P(.96*sn(105), .985, .96*cs(105)), .055, .03, "#8c949c", round=.3)]
    steps = []
    for k, (y, z0, z1) in enumerate(((.42, .0, .27), (.21, .27, .54))):
        steps += [bx(f"tread{k}", -.37, .37, y-.05, y, z0, z1+.03, A, round=.08), bx(f"side{k}", .28, .345, 0, y-.04, z0+.02, z1-.01, D, mirror="x"), bx(f"riser{k}", -.30, .30, y-.13, y-.045, z1-.05, z1-.02, D)]
    st = grp("steps", steps, at=P(.99*sn(42), 0, .99*cs(42)), rotate=[0, 42, 0])
    return "Round wooden hot tub: stave sides with two steel bands, white moulded shell with bench and jets, headrests, two-step stair, empty", [
        layer("Wood", "lumber", [staves, *foot, st]), layer("Plastic", "plastic", acrylic, finish="polished"), layer("Steel", "stainless_steel", bands+jets), layer("Plastic_grey", "plastic", pads+knobs)], dict(GARDEN, sockets=water(0, .84, 0, 1.7))


@piece("above_ground_pool")
def above_ground_pool():
    # frame pool 3.6 m across, 1.05 high, ladder at the front right; empty
    BL, BD, LB, W, S_ = "#2f7fd0", "#2468ae", "#8fd0ee", "#e8edf0", "#bfc5ca"
    R = 1.80
    liner = [grp("wall", [cyl("o", [0, .495, 0], R, .99, BL), cyl("i", [0, .60, 0], R-.04, 1.1, LB, mode="sub")])]
    floor = [cyl("floor", [0, .025, 0], R-.02, .05, LB)]
    liner += [torus("top_tube", [0, 1.0, 0], R, .055, BL), torus("belt", [0, .33, 0], R+.012, .028, BD)]
    posts, caps = [], []
    for k in range(10):
        a = k*36+8; u = (sn(a), cs(a))
        posts += [rod(f"post{k}", [u[0]*(R+.07), .03, u[1]*(R+.07)], [u[0]*(R+.05), 1.0, u[1]*(R+.05)], .033, S_), cyl(f"foot{k}", P(u[0]*(R+.075), .015, u[1]*(R+.075)), .07, .03, S_, round=.2)]
        caps.append(box(f"joint{k}", P(u[0]*(R+.012), 1.01, u[1]*(R+.012)), [.24, .115, .15], W, rotate=[0, a, 0], round=.6))
    ladder = []
    for s in (-.24, .24):
        ladder.append(bent(f"rail{s}", [(s, .02, R+.56), (s, .06, R+.46), (s, 1.20, R+.16), (s, 1.38, R+.03), (s, 1.38, R-.17), (s, 1.22, R-.27), (s, .10, R-.32)], .028, S_, f=.14))
        ladder.append(ball(f"pad{s}", [s, .03, R+.555], [.09, .06, .12], S_))
    for k in range(4):
        y = .24+k*.25; z = R+.46-(y-.06)*.263
        ladder.append(bx(f"step{k}", -.25, .25, y-.02, y+.02, z-.06, z+.06, W, round=.2))
        ladder.append(bx(f"instep{k}", -.25, .25, y-.02, y+.02, R-.36, R-.25, W, round=.2)) if k < 3 else None
    lad = grp("ladder", ladder, rotate=[0, 40, 0])
    return "Round frame swimming pool 3.6 m: blue liner wall with top tube and belt, steel posts with white joints, ladder over the side, empty", [
        layer("Plastic", "plastic", liner, hollow=True), layer("Plastic_floor", "plastic", floor), layer("Steel", "steel", posts+[lad]), layer("Plastic_white", "plastic", caps)], dict(GARDEN, sockets=water(0, .88, 0, 3.45))


@piece("skeeball_machine")
def skeeball_machine():
    # alley bowler 2.8 m long, .92 wide, 2.15 high; player end at +z, target board at the back
    A, D, Y_, BR, K, RD = "#ad6540", "#8c4c30", "#e8b83a", "#e0c08a", "#33302f", "#8e2a2a"
    lane = [(-.45, .80), (.20, .74), (1.36, .66)]
    deck = [side3("lane", [(-.45, .60), (1.36, .48), (1.36, .66), (.20, .74), (-.45, .80)], -.34, .34, BR)]
    hop = [side3("hop", [(-.56, .72), (-.14, .775), (-.56, .90)], -.33, .33, "#c99c66")]
    walls = [side3("wall", [(-.60, .55), (1.38, .44), (1.38, .78), (-.60, .97)], .33, .45, A, mirror="x")]
    rails = [rod("rail", [.39, .975, -.58], [.39, .79, 1.37], .036, Y_, mirror="x")]
    cab = [bx("tower_side", .34, .45, .30, 1.90, -1.40, -.90, A, round=.03, mirror="x"),
           side3("cheek", [(-.91, .85), (-.55, .85), (-.90, 1.80)], .36, .45, A, mirror="x"),
           bx("back", -.36, .36, .30, 1.90, -1.40, -1.33, D), bx("box", -.45, .45, .30, .72, -1.38, -.58, D, round=.02)]
    legs = [bx("leg_f", .31, .44, 0, .52, 1.20, 1.36, A, round=.05, mirror="x"), bx("leg_b", .31, .44, 0, .40, -1.38, -1.22, D, mirror="x"), bx("leg_m", .33, .43, 0, .56, -.55, -.43, D, mirror="x")]
    ret = [bx("front", -.33, .33, .36, .60, 1.26, 1.40, K, round=.05), bx("slot", -.26, .26, .50, .66, 1.30, 1.42, K, mode="sub")]
    # the target board leans back; its holes are real
    tilt_ = -38; L = .98; c0 = (0, 1.20, -1.02)
    holes = [(0, -.13, .075), (0, .08, .068), (0, .265, .060), (-.25, .33, .058), (.25, .33, .058)]
    plate = [bx("plate", -.36, .36, -L/2, L/2, -.05, .0, RD)]
    plate += [cyl(f"hole{i}", [x, y, 0], r, .3, K, axis="z", mode="sub") for i, (x, y, r) in enumerate(holes)]
    board = grp("board", [grp("b", plate)], at=list(c0), rotate=[tilt_, 0, 0])
    rings = [torus("ring_big", [0, -.02, .01], .315, .027, "#e9d9b4", axis="z"), torus("ring_mid", [0, -.02, .012], .215, .024, "#e9d9b4", axis="z"),
             *[torus(f"r{i}", [x, y, .012], r+.012, .020, "#e9d9b4", axis="z") for i, (x, y, r) in enumerate(holes)]]
    rg = grp("rings", [grp("cut", rings)], at=list(c0), rotate=[tilt_, 0, 0])
    dark = grp("dark", [bx("well", -.34, .34, -L/2+.04, L/2-.04, -.12, -.09, K)], at=list(c0), rotate=[tilt_, 0, 0])
    head = [bx("head", -.47, .47, 1.84, 2.16, -1.42, -1.02, A, round=.06)]
    face = [bx("frame", -.43, .43, 1.88, 2.12, -1.03, -1.005, Y_, round=.1), bx("screen", -.25, .25, 1.93, 2.07, -1.02, -.990, RD), bx("win", .30, .38, 1.95, 2.05, -1.02, -.990, "#f2ead8", mirror="x")]
    knobs = [ball("button", [.39, .872, .85], [.09, .05, .12], K, mirror="x")]
    return "Skee ball machine: long rising lane with yellow rails, ball hop, tilted target board with holes and rings, blank score head, ball return", [
        layer("Wood", "lumber", walls+cab+legs+head+[board]), layer("Wood_lane", "lumber", deck+hop, rough=.4), layer("Paint_yellow", "plastic", rails+[face[0]]),
        layer("Plastic_rings", "plastic", [rg]), layer("Plastic_dark", "plastic", ret+[dark]+knobs), layer("Plastic_screen", "plastic", face[1:])], dict(FAIR)


def side3(n, pts, x0, x1, c, **k):
    """Convex plate seen from the side: points (z, y), from x0 to x1."""
    q = [(-z, y) for z, y in pts]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
    return grp(n, [poly("p", q, x0, x1, c)], rotate=[0, 90, 0], **k)


@piece("bumper_boat")
def bumper_boat():
    # inflatable bumper boat 2.1 m long, 1.34 wide, 1.0 high with the motor
    BL, W, K, G = "#2f66b8", "#eef0f2", "#2c2d31", "#6c7178"
    R, t, H, y = .49, .175, .36, .215
    def wedge(n, cz, a0, a1, c):
        half = lambda nm, a: grp(nm, [bx("h", 0, 2, -1, 1, -2, 2, c)], rotate=[0, a, 0], mode="intersect")
        # half(a) keeps the side towards angle a+90 (angles from +z to +x)
        return grp(n, [torus("t", [0, 0, 0], R, t, c), half("a", a0), half("b", a1-180)], at=[0, y, cz])
    blue, white, strip = [], [], []
    front = [(-90, -54, blue), (-54, -18, white), (-18, 18, blue), (18, 54, white), (54, 90, blue)]
    for i, (a0, a1, to) in enumerate(front):
        to.append(wedge(f"f{i}", H, a0, a1, BL if to is blue else W))
    for i, (a0, a1, to) in enumerate(front):
        to.append(wedge(f"r{i}", -H, a0+180, a1+180, BL if to is blue else W))
    for sx in (-1, 1):
        white.append(cyl(f"mid_w{sx}", [sx*R, y, .12], t, .46, W, axis="z"))
        blue.append(cyl(f"mid_b{sx}", [sx*R, y, -.23], t, .24, BL, axis="z"))
        blue.append(cyl(f"mid_b2{sx}", [sx*R, y, .36], t, .04, BL, axis="z") if False else cyl(f"end{sx}", [sx*R, y, -.34], t, .02, BL, axis="z"))
    for cz in (H, -H):
        strip.append(grp(f"strip{cz}", [torus("t", [0, y-.03, cz], R+t-.006, .026, K), bx("half", -1, 1, 0, 1, cz if cz > 0 else cz-1, cz+1 if cz > 0 else cz, K, mode="intersect")]))
    strip.append(rod("strip_side", [R+t-.006, y-.03, -H], [R+t-.006, y-.03, H], .026, K, mirror="x"))
    floor = [bx("floor", -.42, .42, .06, .18, -.66, .66, G, round=.2)]
    hull = [grp("console", [ball("nose", [0, .34, .50], [.66, .36, .70], W), ball("cowl", [0, .42, .34], [.46, .30, .42], W, blend=.06), bx("cut", -.5, .5, .1, .8, -.2, .20, W, mode="sub"),
                            bx("under", -.5, .5, 0, .30, -.5, 1.2, W, mode="sub")]),
            bx("coaming", .29, .40, .28, .50, -.50, .24, W, round=.5, mirror="x"), bx("stern", -.40, .40, .28, .52, -.62, -.47, W, round=.4)]
    seat = [bx("cushion", -.30, .30, .18, .37, -.42, -.10, K, round=.3), bx("back", -.30, .30, .33, .76, -.54, -.39, K, round=.35),
            grp("ribs", [box("g", [0, .58, -.385], [.012, .30, .02], "#1c1d20", repeat=lin(3, 1, 1, .15))])]
    badge = [ball("badge", [0, .50, .745], [.09, .05, .05], "#c8392f")]
    wheel = grp("wheel", [torus("rim", [0, 0, 0], .13, .022, K, axis="z"), rod("s1", [-.12, 0, 0], [.12, 0, 0], .014, K), rod("s2", [0, -.12, 0], [0, 0, 0], .014, K), cyl("hub", [0, 0, 0], .035, .05, G, axis="z")], at=[0, .66, .17], rotate=[30, 0, 0])
    column = [rod("column", [0, .46, .32], [0, .66, .17], .025, G)]
    motor = [bx("cover", -.17, .17, .66, .93, -.90, -.62, G, round=.6), bx("band", -.175, .175, .70, .74, -.905, -.615, K, round=.2), bx("neck", -.07, .07, .42, .68, -.80, -.66, K, round=.3), bx("bracket", -.10, .10, .44, .52, -.70, -.56, K)]
    return "Bumper boat: striped blue and white inflatable ring with a black rubbing strip, white console with steering wheel, black bench, outboard motor", [
        layer("Plastic_blue", "rubber", blue, rough=.35), layer("Plastic_white", "rubber", white, rough=.35), layer("Rubber", "rubber", strip), layer("Plastic_hull", "plastic", hull+floor),
        layer("Leather", "leather", seat, rough=.5), layer("Plastic_badge", "plastic", badge), layer("Plastic_wheel", "plastic", [wheel]), layer("Plastic_motor", "plastic", motor+column)], dict(
        FAIR, mount="water", parts={"wheel": part(["Plastic_wheel"], "spin", [0, .66, .17], [0, -.5, .866])})


@piece("tunnel_of_love_boat")
def tunnel_of_love_boat():
    # swan boat 2.7 m long, 1.3 wide, canopy at 2.0, swan head at +z
    W, W2, CR, O, K, S_ = "#f4f2ec", "#e3e0d8", "#eadfc4", "#e98a2b", "#232327", "#b9bec3"
    body = grp("hull", [ball("keel", [0, .36, -.08], [1.30, .66, 2.40], W), ball("prow", [0, .34, .78], [.80, .52, .80], W, blend=.14), ball("stern", [0, .44, -.86], [1.02, .62, .74], W, blend=.14),
                        bx("floor_cut", -1, 1, -.5, .10, -2, 2, W, mode="sub"), bx("deck_cut", -1, 1, .60, 1.4, -2, 2, W, mode="sub", blend=.03),
                        bx("cockpit", -.47, .47, .27, 1.2, -.74, .46, W2, mode="sub", round=.25, blend=.02),
                        box("waterline", [0, .25, 0], [2, .022, 3], W2, mode="seam", blend=.010)])
    seats = [bx("bench", -.47, .47, .25, .46, -.74, -.42, W2, round=.2), bx("bench_back", -.47, .47, .42, .92, -.82, -.68, W, round=.4), bx("front_step", -.47, .47, .25, .36, .24, .46, W2, round=.15)]
    wings = []
    for i, (z, y, lz, h) in enumerate(((-.28, .60, .80, .30), (-.62, .68, .62, .38), (-.90, .76, .46, .44))):
        wings.append(ball(f"feather{i}", [.55-i*.025, y, z], [.10, h, lz], W, rotate=[round(22+i*10, 1), 0, -8], mirror="x", blend=.012))
    tail = [fine(f"tail{i}", [spl("t", [[x, .55, -1.02, .12], [x*1.25, .80, -1.22, .07], [x*1.5, h, -1.34, .022]], W)], 1) for i, (x, h) in enumerate(((0, 1.10), (.20, .98), (-.20, .98)))]
    neck = [fine("neck", [spl("n", [[0, .48, .86, .235], [0, .78, 1.19, .135], [0, 1.10, 1.14, .100], [0, 1.38, .96, .090], [0, 1.62, .98, .085], [0, 1.70, 1.14, .095]], W, .05)], 1),
            ball("head", [0, 1.68, 1.17], [.22, .22, .30], W, rotate=[22, 0, 0], blend=.05)]
    beak = [fine("beak", [spl("b", [[0, 1.66, 1.28, .070], [0, 1.60, 1.40, .045], [0, 1.54, 1.49, .022]], O)], 1)]
    mask = [ball("mask", [0, 1.665, 1.285], [.165, .105, .10], K, rotate=[30, 0, 0]), ball("eye", [.102, 1.71, 1.20], [.035, .045, .045], K, mirror="x")]
    posts = [rod(f"post{i}", [.50, .45, z], [.50, 1.84, z], .022, S_, mirror="x") for i, z in enumerate((.28, -.74))]
    posts += [rod("rail_t", [.50, 1.84, -.82], [.50, 1.84, .36], .02, S_, mirror="x")]
    roof = [grp("canopy", [cyl("o", [0, 1.39, -.23], .74, 1.26, CR, axis="z"), cyl("i", [0, 1.36, -.23], .72, 1.5, CR, axis="z", mode="sub"), bx("keep", -.62, .62, 1.84, 2.4, -1.2, .8, CR, mode="intersect", blend=.01)])]
    scal = [grp("val_side", [bx("b", .585, .615, 1.77, 1.86, -.86, .40, CR), cyl("s", [.60, 1.775, -.23], .075, .03, CR, axis="x", repeat=lin(1, 1, 8, 0, 0, .154))], mirror="x")]
    for z in (.385, -.845):
        scal.append(grp(f"val_end{int(z*100)}", [bx("b", -.60, .60, 1.79, 1.87, z-.014, z+.014, CR), cyl("s", [0, 1.795, z], .075, .028, CR, axis="z", repeat=lin(8, 1, 1, .15))]))
    return "Swan boat for a tunnel of love: white swan hull with raised neck and head, feathered sides and tail, bench, scalloped canopy on four posts", [
        layer("Plastic", "plastic", [body, *seats, *wings, *tail, *neck], finish="polished"), layer("Plastic_beak", "plastic", beak), layer("Plastic_black", "plastic", mask),
        layer("Steel", "steel", posts), layer("Canvas", "canvas", roof+scal)], dict(FAIR, mount="water")


@piece("haunted_ride_car")
def haunted_ride_car():
    # ghost train car 2.0 long, 1.2 wide, 2.15 high; lamps and front at +z
    K, D, B_, G, SE = "#75707c", "#5d5864", "#b0905a", "#cdae6c", "#8c3c42"
    tub = grp("tub", [bx("o", -.55, .55, .34, 1.02, -.95, .95, K, round=.02), bx("i", -.48, .48, .44, 1.4, -.86, .86, D, mode="sub"),
                      bx("door_cut", .40, .7, .62, 1.3, -.22, .26, D, mode="sub", mirror="x"),
                      *[bx(f"panel{i}", .535, .7, .44, .90, z-.20, z+.20, D, mode="sub", round=.05) for i, z in enumerate((-.60,))],
                      bx("panel_f", .535, .7, .44, .90, .40, .80, D, mode="sub", mirror="x"), bx("panel_b", .535, .7, .44, .90, -.80, -.40, D, mode="sub", mirror="x"),
                      bx("front_panel", -.40, .40, .46, .90, .935, 1.1, D, mode="sub")])
    chassis = [bx("frame", -.50, .50, .26, .36, -1.0, 1.0, D, round=.1), rod("axle", [-.64, .24, .62], [.64, .24, .62], .03, D), rod("axle2", [-.64, .24, -.62], [.64, .24, -.62], .03, D),
               bx("bumper", -.45, .45, .25, .34, .98, 1.07, D, round=.3)]
    trim = [bx("cap_side", .49, .575, 1.00, 1.06, .28, .97, B_, round=.2, mirror="x"), bx("cap_side_b", .49, .575, 1.00, 1.06, -.97, -.24, B_, round=.2, mirror="x"),
            bx("cap_end", -.55, .55, 1.00, 1.06, .89, .975, B_, round=.2, mirror="z"),
            box("diamond_f", [.55, .67, .60], [.03, .19, .19], G, rotate=[45, 0, 0], mirror="x"), box("diamond_b", [.55, .67, -.60], [.03, .19, .19], G, rotate=[45, 0, 0], mirror="x"),
            box("diamond_front", [0, .68, .945], [.20, .20, .03], G, rotate=[0, 0, 45])]
    trim += [torus(f"lamp_ring{i}", [x, .70, .975], .085, .026, G, axis="z") for i, x in enumerate((-.31, .31))]
    lamps = [ball("lens", [.31, .70, .955], [.14, .14, .09], "#e8dfc0", mirror="x")]
    posts = []
    for i, z in enumerate((-.90, -.32, .34, .90)):
        posts.append(rod(f"post{i}", [.52, 1.02, z], [.52, 1.83, z], .028, K, mirror="x"))
        posts.append(ball(f"knob{i}", [.52, 1.45, z], [.085, .11, .085], K, mirror="x"))
    posts += [rod("top_rail", [.52, 1.80, -.92], [.52, 1.80, .92], .035, K, mirror="x"), rod("end_rail", [-.52, 1.80, .90], [.52, 1.80, .90], .035, K, mirror="z")]
    roof = [grp("roof", [cyl("o", [0, 1.21, 0], .90, 2.14, D, axis="z"), cyl("i", [0, 1.16, 0], .88, 2.4, D, axis="z", mode="sub"), bx("keep", -.66, .66, 1.82, 2.4, -1.2, 1.2, D, mode="intersect", blend=.01)])]
    ribs = [grp(f"rib{i}", [cyl("o", [0, 1.215, z], .915, .06, B_, axis="z"), cyl("i", [0, 1.16, z], .88, .3, B_, axis="z", mode="sub"), bx("keep", -.67, .67, 1.815, 2.4, -1.2, 1.2, B_, mode="intersect")]) for i, z in enumerate((-1.04, 0, 1.04))]
    lace = [grp("lace_side", [bx("b", .585, .62, 1.74, 1.85, -1.05, 1.05, K), cyl("s", [.60, 1.745, 0], .09, .035, K, axis="x", repeat=lin(1, 1, 11, 0, 0, .189)),
                              cyl("hole", [.60, 1.745, 0], .035, .2, K, axis="x", mode="sub", repeat=lin(1, 1, 11, 0, 0, .189))], mirror="x")]
    for z in (1.01, -1.01):
        lace.append(grp(f"lace_end{int(z > 0)}", [bx("b", -.60, .60, 1.80, 1.87, z-.018, z+.018, K), cyl("s", [0, 1.80, z], .08, .035, K, axis="z", repeat=lin(8, 1, 1, .15))]))
    seats = [bx("bench_b", -.48, .48, .42, .70, -.86, -.50, SE, round=.3), bx("back_b", -.48, .48, .66, 1.18, -.90, -.74, SE, round=.35),
             bx("bench_f", -.48, .48, .42, .70, .08, .42, SE, round=.3), bx("back_f", -.48, .48, .66, 1.18, -.02, .14, SE, round=.35)]
    wheels, parts = [], {}
    for name, x, z, r in (("wheel_1", -.62, .62, .24), ("wheel_2", .62, .62, .24), ("wheel_3", -.62, -.62, .24), ("wheel_4", .62, -.62, .24)):
        w = grp(name, [torus("tyre", [0, 0, 0], r-.035, .038, "#7a6e62", axis="x"), cyl("hub", [0, 0, 0], .065, .11, B_, axis="x", round=.2),
                       *[rod(f"sp{k}", [0, 0, 0], [0, (r-.05)*cs(k*45), (r-.05)*sn(k*45)], .018, "#7a6e62") for k in range(8)]], at=[x, r, z])
        wheels.append(layer(f"Iron_{name}", "iron", [w], rough=.5)); parts[name] = part([f"Iron_{name}"], "spin", [x, r, z], [1, 0, 0])
    return "Ghost train car: dark panelled tub with brass trim and two dead lamps, red benches, posts and an arched roof with scalloped lace, four spoked wheels", [
        layer("Wood", "lumber", [tub]+roof, hollow=True), layer("Iron", "iron", chassis+posts+lace, rough=.5), layer("Brass", "brass", trim+ribs, rough=.45), layer("Clear_glass", "clear_glass", lamps),
        layer("Leather", "leather", seats), *wheels], dict(FAIR, parts=parts)


@piece("sandcastle_big")
def sandcastle_big():
    # big sandcastle 1.7 m across, 1.25 high with flags
    C, C2, D, RD = "#dcbc85", "#d2b078", "#8f7248", "#d8483a"
    base = [lathe("mound", [0, 0, 0], [[.66, 0], [.62, .045], [.50, .085], [.001, .10]], C2)]
    base += [ball(f"spill{i}", [x, .01, z], [w, .12, d], C2, blend=.07) for i, (x, z, w, d) in enumerate(((-.60, .20, .50, .42), (.55, .35, .48, .40), (.15, .60, .60, .34), (-.30, -.52, .5, .4), (.58, -.25, .46, .5), (-.35, .52, .42, .34)))]
    base += [bx("flat", -2, 2, -.5, 0, -2, 2, C2, mode="sub")]
    def tower(n, x, z, r, y0, y1, merlons=True, cone=0.0):
        kids = [lathe("shaft", [0, 0, 0], [[r*1.10, y0], [r, y0+.08], [r, y1]], C)]
        if merlons:
            kids += [lathe("crown", [0, 0, 0], [[r*1.02, y1-.06], [r*1.18, y1-.02], [r*1.18, y1+.075]], C), cyl("well", [0, y1+.08, 0], r*.82, .10, C, mode="sub"),
                     box("notch", [0, y1+.07, 0], [r*.5, .06, r*.55], C, mode="sub", repeat=rad(6, r*1.05))]
        if cone:
            kids += [lathe("eave", [0, 0, 0], [[r*1.0, y1-.03], [r*1.22, y1+.01], [r*1.22, y1+.035]], C), lathe("roof", [0, 0, 0], [[r*1.14, y1+.025], [.014, y1+cone]], C)]
        kids += [bx("window", -.022, .022, y1-.17, y1-.09, r*.6, r*2, D, mode="sub"), cyl("arch", [0, y1-.09, r*1.3], .022, r*1.4, D, axis="z", mode="sub")]
        return grp(n, kids, at=[x, 0, z])
    parts_ = [tower("t_fl", -.40, .30, .105, .06, .46), tower("t_fr", .40, .30, .105, .06, .46), tower("t_bl", -.40, -.30, .105, .06, .52), tower("t_br", .40, -.30, .105, .06, .52),
              tower("g_l", -.16, .36, .085, .06, .38), tower("g_r", .16, .36, .085, .06, .38),
              tower("keep", 0, -.10, .20, .06, .72), tower("turret_top", 0, -.10, .105, .68, .98, False, .19),
              tower("s_l", -.27, -.20, .080, .06, .82, False, .17), tower("s_r", .27, -.20, .080, .06, .82, False, .17)]
    def wall(n, x0, x1, z0, z1, h):
        kids = [bx("w", x0, x1, .06, h, z0, z1, C)]
        if x1-x0 > z1-z0:
            kids.append(box("notch", [(x0+x1)/2, h, (z0+z1)/2], [.04, .08, .2], C, mode="sub", repeat=lin(max(1, int((x1-x0-.06)/.09)), 1, 1, .09)))
        else:
            kids.append(box("notch", [(x0+x1)/2, h, (z0+z1)/2], [.2, .08, .04], C, mode="sub", repeat=lin(1, 1, max(1, int((z1-z0-.06)/.09)), 0, 0, .09)))
        return grp(n, kids)
    walls = [wall("w_l", -.44, -.36, -.30, .30, .32), wall("w_r", .36, .44, -.30, .30, .32), wall("w_b", -.40, .40, -.34, -.26, .34), wall("w_fl", -.40, -.20, .26, .34, .30), wall("w_fr", .20, .40, .26, .34, .30),
             grp("gate", [bx("w", -.12, .12, .06, .36, .28, .38, C), bx("door", -.058, .058, .05, .18, .30, .5, D, mode="sub"), cyl("arch", [0, .18, .40], .058, .20, D, axis="z", mode="sub"),
                          box("notch", [0, .36, .33], [.04, .07, .2], C, mode="sub", repeat=lin(2, 1, 1, .12))])]
    flags, poles = [], []
    for i, (x, z, y) in enumerate(((0, -.10, 1.17), (-.27, -.20, .99), (.27, -.20, .99))):
        poles.append(rod(f"pole{i}", [x, y-.04, z], [x, y+.14, z], .010, "#8a6a45"))
        flags.append(poly(f"flag{i}", [(x+.005, y+.055), (x+.125, y+.095), (x+.005, y+.142)], z-.009, z+.009, RD))
    return "Big sandcastle: smooth packed sand mound, curtain walls with battlements, gate, round towers, tall keep, pointed turrets with little red flags", [
        layer("Sand", "sand", [grp("mound", base), *walls, *parts_], rough=.95), layer("Wood", "lumber", poles), layer("Cloth", "cloth", flags)], {"setting": ["playground"]}


@piece("turnstile")
def turnstile():
    # waist-high tripod turnstile: 1.0 wide, 1.05 high, passage about .55
    S_, S2, K = "#c9ced3", "#aeb4ba", "#33363b"
    post = [bx("pillar", -.52, -.34, .02, .98, -.20, .20, S_, round=.5), bx("cab", .34, .50, .02, .92, -.17, .17, S_, round=.08),
            grp("beam", [bx("b", -.52, .52, .90, 1.05, -.16, .16, S_, round=.12), box("joint", [0, .945, 0], [1.4, .008, .5], S2, mode="seam", blend=.006)]),
            bx("foot_l", -.535, -.325, 0, .035, -.215, .215, S2, round=.2), bx("foot_r", .325, .515, 0, .035, -.185, .185, S2, round=.2),
            bx("panel", .36, .48, .12, .70, .168, .180, S2), cyl("lock", [.42, .55, .182], .018, .012, K, axis="z")]
    screen = [bx("reader", -.49, -.36, 1.045, 1.065, -.09, .09, K, round=.2), bx("lamp", -.455, -.395, 1.06, 1.072, -.04, .04, "#6fbf7a"), cyl("eye", [.02, .975, .162], .022, .012, K, axis="z")]
    hub = (.20, .84, .21)
    boss = [rod("boss", [.20, .91, .12], list(hub), .06, S2)]
    arms = [ball("hub", list(hub), .135, S2)]
    for k, d in enumerate(((-1, 0, .10), (-.22, -.95, .08), (.50, -.80, .25))):
        l = math.hypot(*d); e = [hub[i]+d[i]/l*.48 for i in range(3)]
        arms += [rod(f"arm{k}", list(hub), e, .028, S_), ball(f"tip{k}", e, .068, S2)]
    return "Tripod turnstile in brushed stainless steel: rounded end pillar, cabinet, top housing with card reader, three turning arms", [
        layer("Stainless_steel", "stainless_steel", post+boss), layer("Stainless_steel_arms", "stainless_steel", arms), layer("Plastic", "plastic", screen)], {
        "setting": ["street"], "parts": {"arms": part(["Stainless_steel_arms"], "spin", hub, [-.4, -.55, .73])}}


@piece("weather_vane")
def weather_vane():
    # rooster weather vane 1.25 m high, arrow 1.0 m long; flat silhouette facing +z
    C, C2 = "#b3a48c", "#978670"
    pole = [rod("pole", [0, 0, 0], [0, .72, 0], .017, C2), cyl("foot", [0, .02, 0], .07, .04, C2, round=.2),
            *[ball(f"knop{i}", [0, y, 0], [d, d*.8, d], C) for i, (y, d) in enumerate(((.13, .065), (.36, .085), (.46, .05), (.64, .055)))]]
    dirs = [rod("arm_x", [-.34, .36, 0], [.34, .36, 0], .012, C2), rod("arm_z", [0, .36, -.34], [0, .36, .34], .012, C2)]
    # no letters: a different simple finial for each quarter
    dirs += [ball("n", [0, .36, -.36], .075, C), ball("s", [0, .36, .36], .075, C), box("e", [.37, .36, 0], [.07, .07, .03], C, rotate=[0, 0, 45]), box("w", [-.37, .36, 0], [.07, .07, .03], C, rotate=[0, 0, 45])]
    y = .72
    arrow = [rod("shaft", [-.45, y, 0], [.45, y, 0], .014, C2), poly("head", [(.42, y-.055), (.56, y), (.42, y+.055)], -.012, .012, C),
             grp("fletch", [poly("top", [(-.52, y+.062), (-.40, y+.062), (-.32, y+.005), (-.44, y+.005)], -.011, .011, C),
                            poly("bot", [(-.44, y-.005), (-.32, y-.005), (-.40, y-.062), (-.52, y-.062)], -.011, .011, C),
                            box("cut", [-.42, y, 0], [.012, .2, .1], C, rotate=[0, 0, 40], mode="sub", repeat=lin(2, 1, 1, .045))]),
             cyl("sleeve", [0, y, 0], .028, .07, C)]
    T = .040
    def disc(n, x, yy, w, h, rz=0, t=T, c=C): return ball(n, [x, yy, 0], [w, h, t], c, rotate=[0, 0, rz], blend=.012)
    cock = grp("cock", [disc("body", .025, .945, .25, .17, 15, .06), disc("breast", .095, .975, .13, .16, 0, .058),
                        fine("neck", [spl("n", [[.085, .985, 0, .050], [.135, 1.055, 0, .032], [.140, 1.115, 0, .026]], C, .012)], 4),
                        disc("head", .150, 1.130, .085, .072, 0, .042), poly("beak", [(.175, 1.108), (.235, 1.118), (.180, 1.145)], -.011, .011, C2),
                        *[ball(f"comb{i}", [x, yy, 0], [.035, .048, .024], C2) for i, (x, yy) in enumerate(((.115, 1.168), (.143, 1.181), (.171, 1.168)))],
                        ball("wattle", [.170, 1.083, 0], [.030, .058, .024], C2), disc("wing", .020, .945, .15, .085, -8, .075, C2),
                        *[fine(f"sickle{i}", [spl("t", [[-.055, .955+i*.006, 0, .028], [mx, my, 0, .022], [ex, ey, 0, .010]], C if i % 2 == 0 else C2)], 8) for i, (mx, my, ex, ey) in
                          enumerate(((-.125, 1.165, -.245, 1.055), (-.165, 1.105, -.255, .965), (-.165, 1.030, -.225, .900), (-.085, 1.150, -.170, 1.130)))],
                        rod("leg", [.05, .885, 0], [.065, .755, 0], .014, C2, mirror=None) if False else rod("leg", [.04, .88, 0], [.055, .735, 0], .015, C2),
                        rod("leg2", [-.02, .885, 0], [-.015, .735, 0], .015, C2), rod("toes", [-.06, .735, 0], [.10, .735, 0], .011, C2)])
    return "Rooster weather vane: cockerel silhouette over a long arrow that turns, four direction arms with plain finials on a turned pole", [
        layer("Bronze", "bronze", pole+dirs, rough=.55), layer("Bronze_vane", "bronze", arrow+[cock], rough=.5)], {"setting": ["farm", "home"], "parts": {"vane": part(["Bronze_vane"], "spin", [0, .72, 0], [0, 1, 0])}}


@piece("windsock")
def windsock():
    # windsock on a 3 m pole: sock 1.25 m long, mouth .46
    O, W, S_ = "#ec6a2c", "#f2efe8", "#b7bdc3"
    pole = [rod("pole", [0, 0, 0], [0, 2.95, 0], .033, S_), cyl("foot", [0, .02, 0], .12, .04, S_, round=.2), ball("cap", [0, 2.99, 0], .12, "#8d939a")]
    start, n, L = .10, 5, 1.30
    R = lambda s: .235-(.235-.105)*s/L
    orange, white = [], []
    for k in range(n):
        a, b = k*L/n, (k+1)*L/n
        seg = grp(f"seg{k}", [lathe("o", [0, 0, 0], [[R(a), a], [R(b), b]], O if k % 2 == 0 else W), lathe("i", [0, 0, 0], [[R(a)-.022, a-.02], [R(b)-.022, b+.02]], "#a9481f" if k % 2 == 0 else "#cfccc4", mode="sub")])
        (orange if k % 2 == 0 else white).append(seg)
    tilt_ = -101
    at = [.20, 2.70, 0]
    orange = [grp("sock_o", orange, at=at, rotate=[0, 0, tilt_])]; white = [grp("sock_w", white, at=at, rotate=[0, 0, tilt_])]
    u = (cs(-11), sn(-11)); nrm = (-u[1], u[0])
    rim = grp("ring", [torus("t", [0, 0, 0], .232, .018, S_)], at=at, rotate=[0, 0, tilt_])
    top = [at[0]+nrm[0]*.232, at[1]+nrm[1]*.232, 0]; bot = [at[0]-nrm[0]*.232, at[1]-nrm[1]*.232, 0]
    swivel = [rim, cyl("collar_hi", [0, 2.86, 0], .055, .08, S_), cyl("collar_lo", [0, 2.48, 0], .055, .08, S_),
              rod("stay_hi", [0, 2.86, 0], top, .014, S_), rod("stay_lo", [0, 2.48, 0], bot, .014, S_), rod("stay_z", [0, 2.70, 0], [at[0], at[1], .232], .012, S_, mirror="z")]
    return "Windsock on a steel pole: tapering open sock in orange and white bands on a mouth ring that swivels", [
        layer("Steel", "steel", pole), layer("Steel_ring", "steel", swivel), layer("Cloth_orange", "cloth", orange, hollow=True), layer("Cloth_white", "cloth", white, hollow=True)], {
        "setting": ["road", "farm"], "parts": {"sock": part(["Steel_ring", "Cloth_orange", "Cloth_white"], "spin", [0, 2.7, 0], [0, 1, 0])}}


def band(n, pts, across, w, t, c, k=4):
    """Flat ribbon: k thin splines side by side. pts centre line, across: unit vector of its width (one, or one per point)."""
    ac = across if isinstance(across[0], (list, tuple)) else [across]*len(pts)
    out = []
    for i in range(k):
        o = -w/2+t+(w-2*t)*i/(k-1)
        out.append(spl(f"e{i}", [[p[0]+a[0]*o, p[1]+a[1]*o, p[2]+a[2]*o, t] for p, a in zip(pts, ac)], c, t*.8))
    return fine(n, out, 10)


@piece("sandals")
def sandals():
    # one leather sandal 28 cm: cork footbed on a thin treaded sole, two arched buckled straps, a heel strap
    K, E, D, S_ = "#cfa06a", "#4a382c", "#a0603a", "#d4d6d8"
    o = dict(L=.275, wh=.042, wb=.054, tw=.045, tl=.05)
    flat = [(-.16, .034), (-.05, .032), (.04, .028), (.10, .028), (.16, .033)]
    gr = [(-.16, .0), (.09, .0), (.16, .010)]
    bed = grp("bed", [solid("s", flat, [(z, y+.010) for z, y in gr], K), outline("t", o, .004, K, mode="intersect", blend=.006),
                      grp("dish", [outline("in", o, -.007, K), solid("above", [(z, .09) for z, _ in flat], [(z, y-.006) for z, y in flat], K, mode="intersect")], mode="sub", blend=.005)])
    under = grp("under", [solid("s", [(z, y+.011) for z, y in gr], gr, E), outline("t", o, .006, E, mode="intersect", blend=.003), lugs("tread", -.13, .13, 0, .022, E, .007, .004)])
    def arch(n, z, w, rx, h):
        y = .026
        return grp(n, [S("cylinder", "o", [0, y, z], [2*rx, w, 2*h], D, axis="z", round=.04), S("cylinder", "i", [0, y, z], [2*rx-.010, .2, 2*h-.010], D, axis="z", mode="sub"),
                       bx("up", -.1, .1, .027, .3, z-.05, z+.05, D, mode="intersect")])
    straps = [arch("toes", .060, .046, .057, .054), arch("instep", -.006, .048, .052, .066)]
    def buckle(n, z, rx, h, a):
        x, y = rx*sn(a), .026+h*cs(a)
        tx, ty = rx*cs(a), -h*sn(a); ang = math.degrees(math.atan2(ty, tx))
        frame = grp(n, [bx("o", -.009, .009, -.003, .003, -.014, .014, S_, round=.3), bx("i", -.0045, .0045, -.02, .02, -.008, .008, S_, mode="sub"), rod("pin", [-.011, .002, 0], [.007, .003, 0], .0022, S_)],
                    at=[x*1.015, y+.001, z], rotate=[0, 0, round(ang, 2)])
        tab = box(n+"_tab", [x*1.0+tx/math.hypot(tx, ty)*.014, y+ty/math.hypot(tx, ty)*.014, z], [.022, .006, .019], D, rotate=[0, 0, round(ang, 2)], round=.3)
        return frame, tab
    b1, t1 = buckle("b1", .060, .057, .054, 44); b2, t2 = buckle("b2", -.006, .052, .066, 46)
    # heel: a flat strap from the sole beside the instep strap, up and round the back
    pts = [(.043, .028, -.030), (.043, .060, -.066), (.038, .078, -.100), (.022, .082, -.128), (0, .083, -.136), (-.022, .082, -.128), (-.038, .078, -.100), (-.043, .060, -.066), (-.043, .028, -.030)]
    heel = band("heel", pts, (0, 1, 0), .022, .003, D)
    ankle = [band(f"riser{s}", [(.042*s, .028, -.080), (.040*s, .055, -.093), (.037*s, .078, -.102)], (0, 0, 1), .018, .003, D) for s in (1, -1)]
    return "Brown leather sandal: contoured cork footbed, treaded sole, two arched straps with steel buckles, heel strap", [
        layer("Cork", "cork", [bed]), layer("Rubber", "rubber", [under]), layer("Leather", "leather", straps+[t1, t2, heel]+ankle, rough=.5), layer("Steel", "steel", [b1, b2])], dict(WORN)


@piece("ballet_slippers")
def ballet_slippers():
    # one satin pointe shoe 25 cm: slim, flat-ended toe box, low vamp, two ribbons; +z is the toe
    P_, D, S_, I = "#ffdcd6", "#f4bab6", "#cfa582", "#fbe6da"
    prof = [[.008, -.127], [.022, -.121], [.032, -.106], [.0345, -.080], [.0315, -.025], [.0365, .030], [.037, .058], [.0325, .088], [.027, .112], [.0235, .125]]
    form = lambda n, pr, c, **k: lathe(n, [0, .030, 0], pr, c, axis="z", **k)
    body = grp("shoe", [form("o", prof, P_), bx("sole_cut", -.1, .1, -.1, .007, -.2, .2, P_, mode="sub", blend=.006), solid("line", [(-.14, .052), (-.105, .062), (-.06, .052), (.0, .049), (.045, .056), (.085, .050), (.13, .039)], [(-.14, -.01), (.13, -.01)], P_, mode="intersect", blend=.009), bx("toe_end", -.1, .1, -.1, .2, .122, .3, P_, mode="sub", blend=.006),
                        form("in", [[.004, -.119], [.020, -.112], [.027, -.095], [.027, -.070], [.024, -.020], [.026, .030], [.020, .070]], I, mode="sub"),
                        ball("mouth", [0, .066, -.040], [.049, .062, .160], I, mode="sub", blend=.004),
                        ball("waist", [0, .072, -.040], [.20, .056, .130], P_, mode="sub", blend=.008)])
    rim_pts = [(0, .045, .036), (.017, .050, .018), (.0255, .044, -.030), (.0255, .046, -.060), (.022, .054, -.100), (0, .058, -.119), (-.022, .054, -.100), (-.0255, .046, -.060), (-.0255, .044, -.030), (-.017, .050, .018), (0, .045, .036)]
    rim = fine("binding", [spl("r", [[x, y, z, .0028] for x, y, z in rim_pts], D)], 10)
    tie = fine("tie", [spl("l", [[0, .047, .040, .0022], [.010, .051, .048, .0022], [.018, .052, .040, .0022], [.003, .048, .038, .0022]], D), spl("r", [[0, .047, .040, .0022], [-.010, .051, .048, .0022], [-.018, .052, .040, .0022], [-.003, .048, .038, .0022]], D),
                       spl("e1", [[0, .047, .040, .0022], [.006, .056, .054, .0022], [.012, .058, .068, .0022]], D), spl("e2", [[0, .047, .040, .0022], [-.006, .056, .054, .0022], [-.012, .058, .068, .0022]], D)], 10)
    X, Z = (1, 0, 0), (0, 0, 1)
    ribbons = [band("rib_r", [(.027, .030, -.040), (.042, .056, -.040), (.064, .038, -.034), (.070, .008, -.012), (.082, .004, .030), (.070, .004, .072), (.082, .004, .105)], [Z, Z, Z, Z, X, X, X], .020, .0017, P_, 6),
               band("rib_l", [(-.027, .030, -.055), (-.040, .058, -.060), (-.062, .036, -.064), (-.070, .006, -.080), (-.060, .004, -.112), (-.078, .004, -.135), (-.066, .004, -.160)], [Z, Z, Z, X, X, X, X], .020, .0017, P_, 6)]
    sole_ = [grp("sole", [bx("s", -.016, .016, .004, .0085, -.100, .096, S_, round=.3)])]
    return "Pink satin pointe shoe: slim rounded body with a flat-ended toe box, low open vamp with a bound edge and drawstring, thin sole, two soft ribbons", [
        layer("Silk", "silk", [body, rim, tie], rough=.35), layer("Silk_ribbon", "silk", ribbons, rough=.3), layer("Leather", "leather", sole_)], dict(WORN)


run(__file__)
