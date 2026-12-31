"""Grow sheet 28, rows 1 and 2: film things, candles, flowers, food carriers and boxes, a nest."""
import pathlib, sys, math, random
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KRAFT, KRAFT2, KRAFT_IN = "#c8a47a", "#bc986d", "#b38f66"


def ell(n, at, size, c, **k): return ball(n, at, list(size), c, **k)


@piece("movie_clapboard")
def movie_clapboard():
    # real size 30 cm wide, about 29 cm high with the stick open; board 1.6 cm, sticks 2.2 cm
    K, K2, W, S_ = "#2b2c30", "#3a3b40", "#f2f1ec", "#c3c6ca"
    board = [bx("slate", -.15, .15, 0, .185, -.008, .008, K, round=.12),
             bx("low", -.15, .15, .184, .214, -.011, .011, K2, round=.08),
             poly("cheek", [(-.152, .183), (-.108, .183), (-.116, .228), (-.152, .236)], -.012, .012, K2)]
    lines = [bx(f"row{i}", -.132, .132, y-.0018, y+.0018, .0078, .0092, W) for i, y in enumerate((.152, .103, .070, .040))]
    lines += [bx("col_a", -.042, -.0384, .103, .152, .0078, .0092, W), bx("col_b", .050, .0536, .103, .152, .0078, .0092, W),
              bx("col_c", -.050, -.0464, .010, .040, .0078, .0092, W), bx("col_d", .044, .0476, .010, .040, .0078, .0092, W)]
    def stripes(n, y, x0, x1):
        return grp(n, [poly(f"s{i}", [(x, y-.0145), (x+.027, y-.0145), (x+.052, y+.0145), (x+.025, y+.0145)], .0100, .0118, W)
                       for i, x in enumerate([x0 + .058*j for j in range(int((x1-x0)/.058)+1)]) if x+.052 <= x1+.01])
    lowstripes = stripes("low_stripes", .199, -.100, .148)
    piv = [-.140, .222, 0]
    top = [grp("stick", [bx("bar", -.012, .292, -.002, .030, -.011, .011, K2, round=.08),
                         grp("top_stripes", [stripes("st", .014, .030, .290)])], at=piv, rotate=[0, 0, 15])]
    white_top = [grp("stick_w", [stripes("st", .014, .030, .290)], at=piv, rotate=[0, 0, 15])]
    top = [grp("stick", [bx("bar", -.012, .292, -.002, .030, -.011, .011, K2, round=.08)], at=piv, rotate=[0, 0, 15])]
    screws = [cyl(f"screw{i}", [x, y, .012], .0045, .004, S_, axis="z", round=.3) for i, (x, y) in enumerate([(-.138, .199), (-.138, .222), (-.118, .206)])]
    return ("Clapperboard 30 cm: black slate with ruled lines, striped bottom stick, striped top stick open on its hinge",
            [layer("Plastic", "plastic", board), layer("Plastic_marks", "plastic", lines+[lowstripes], finish="painted"),
             layer("Plastic_stick", "plastic", top), layer("Plastic_stick_marks", "plastic", white_top, finish="painted"), layer("Steel", "steel", screws)],
            {"mount": "surface", "parts": {"stick": part(["Plastic_stick", "Plastic_stick_marks"], "hinge", piv, [0, 0, 1])}})


@piece("directors_chair")
def directors_chair():
    # real size 58 cm wide, 90 cm high, 46 cm deep; seat 50 cm up
    A, A2, C, C2, S_ = "#c39561", "#b08250", "#57504b", "#4b4540", "#9a9da1"
    Z = .19
    def beam(n, a, b, t, d, col):
        l = math.dist(a[:2], b[:2]); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        return box(n, P((a[0]+b[0])/2, (a[1]+b[1])/2, a[2]), P(l, t, d), col, rotate=[0, 0, ang], round=.15)
    wood = []
    for i, z in enumerate((Z, -Z)):
        wood += [beam(f"leg_a{i}", (-.245, .012, z+.014), (.235, .475, z+.014), .040, .028, A),
                 beam(f"leg_b{i}", (.245, .012, z-.014), (-.235, .475, z-.014), .040, .028, A2)]
    wood += [bx("foot", .222, .268, 0, .032, -Z-.04, Z+.04, A, round=.25, mirror="x"),
             bx("seat_rail", .220, .260, .462, .502, -Z-.035, Z+.035, A, round=.2, mirror="x"),
             bx("arm", .232, .298, .665, .693, -Z-.02, Z+.055, A, round=.35, mirror="x"),
             bx("front_post", .238, .272, .49, .668, Z-.015, Z+.020, A2, round=.2, mirror="x"),
             bx("back_post", .238, .272, .49, .900, -Z-.035, -Z, A, round=.2, mirror="x"),
             rod("stretcher", [0, .246, -Z], [0, .246, Z], .013, A2)]
    seat = [grp("seat", [bx("sling", -.232, .232, .465, .495, -Z-.01, Z+.015, C, round=.2),
                         cyl("sag", [0, .66, 0], .18, .6, C2, axis="z", mode="sub")]),
            bx("back", -.243, .243, .735, .882, -Z-.028, -Z-.008, C, round=.3),
            bx("wrap", .232, .277, .732, .885, -Z-.040, -Z+.006, C2, round=.3, mirror="x")]
    seat[0]["children"][1] = cyl("sag", [0, 1.085, 0], .61, .6, C2, axis="z", mode="sub")
    pins = [cyl("pin", [0, .246, z], .009, .074, S_, axis="z", round=.3) for z in (Z, -Z)]
    return ("Director's chair 90 cm: two folding wooden X frames, arm rests, posts, canvas sling seat and back band",
            [layer("Wood", "lumber", wood), layer("Canvas", "canvas", seat), layer("Steel", "steel", pins)])


@piece("movie_ticket")
def movie_ticket():
    # real size 15 x 7.5 cm, card 2 mm; lies flat, long side to the front
    C, L = "#e8d2a8", "#a9824f"
    W, H, T = .075, .0375, .002
    card = [bx("card", -W, W, 0, T, -H, H, C)]
    card += [cyl(f"corner{i}", [sx*W, 0, sz*H], .0085, .02, C, mode="sub") for i, (sx, sz) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)])]
    card += [cyl(f"tooth{i}_{s}", [s*(W+.0008), 0, -.0225+i*.0075], .0028, .02, C, mode="sub") for i in range(7) for s in (1, -1)]
    def line(n, x0, x1, z0, z1): return bx(n, x0, x1, T-.0005, T+.0005, z0, z1, L)
    ink = [line("top", -.052, .052, -.0292, -.0278), line("bottom", -.052, .052, .0278, .0292),
           line("left_out", -.0658, -.0644, -.0185, .0185), line("right_out", .0644, .0658, -.0185, .0185),
           line("stub_l", -.0472, -.0458, -.0285, .0285), line("stub_r", .0458, .0472, -.0285, .0285)]
    ink += [grp(f"turn{i}", [torus("arc", [0, 0, 0], .0125, .0007, L),
                             bx("keep", min(0, -sx*.02), max(0, -sx*.02), -.01, .01, min(0, -sz*.02), max(0, -sz*.02), L, mode="intersect")], at=[sx*.0651, T, sz*.0285])
            for i, (sx, sz) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)])]
    ink += [line("join_tl", -.0525, .0525, .0279, .0291)]
    return ("Cinema ticket 15 cm: cream card with scalloped ends, notched corners and a printed double frame",
            [layer("Paper", "paper", card), layer("Paper_ink", "paper", ink, finish="printed")], {"mount": "surface"})


@piece("film_strip")
def film_strip():
    # real size: 35 mm film, coil 13 cm across; a little over one and a half turns
    B, F, th, h = "#514b47", "#948a80", .0018, .035
    def pos(t):   # t in turns, ending at the front right
        r = .026 + .022*t
        a = math.radians(360*(t-1.75) + 35)
        return r*math.sin(a), r*math.cos(a)
    film, frames = [], []
    t, i, seg = 0.0, 0, .0140
    while t < 1.75:
        r = .026 + .022*t
        dt = seg/(2*math.pi*r)
        a, b = pos(t), pos(t+dt)
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        yaw = math.degrees(math.atan2(-(b[1]-a[1]), b[0]-a[0]))
        l = math.dist(a, b)
        film.append(grp(f"s{i}", [bx("base", -l/2-.0006, l/2+.0006, 0, h, -th/2, th/2, B),
                                  grp("holes", [bx("hole", -.0018, .0018, .0028, .0068, -.004, .004, B)], at=[-l/4, 0, 0], mode="sub", repeat=lin(2, 1, 2, l/2, h-.0096, 0))],
                        at=[mid[0], 0, mid[1]], rotate=[0, yaw, 0]))
        film[-1]["children"][1] = grp("holes", [bx("h0", -l/4-.0018, -l/4+.0018, .0028, .0068, -.004, .004, B), bx("h1", l/4-.0018, l/4+.0018, .0028, .0068, -.004, .004, B),
                                                bx("h2", -l/4-.0018, -l/4+.0018, h-.0068, h-.0028, -.004, .004, B), bx("h3", l/4-.0018, l/4+.0018, h-.0068, h-.0028, -.004, .004, B)], mode="sub")
        frames.append(box(f"f{i}", P(mid[0], h/2, mid[1]), P(l-.0028, h-.0180, th+.0009), F, rotate=[0, yaw, 0]))
        t += dt; i += 1
    return ("Curl of 35 mm film: a loose spiral of strip with sprocket holes along both edges and a row of frames",
            [layer("Plastic", "plastic", film), layer("Plastic_frames", "plastic", frames)], {"mount": "surface"})


@piece("candle_in_a_jar")
def candle_in_a_jar():
    # real size 8.5 cm across, 10 cm high
    G, W, W2, K = "#dfe9ea", "#f3e6c4", "#ead9b0", "#3a322c"
    glass = [shell("jar", [[.035, 0], [.039, .002], [.0405, .008], [.0425, .097], [.043, .100]], .0028, G, floor=.010)]
    wax = [lathe("wax", [0, 0, 0], [[.035, .0095], [.0385, .014], [.0398, .075], [.0385, .0775]], W),
           cyl("pool", [0, .0795, 0], .033, .006, W2, mode="sub", round=.6)]
    wick = [bent("wick", [(0, .072, 0), (0, .083, 0), (.0022, .088, 0)], .0013, K, f=.003)]
    return ("Candle in a glass: thick-bottomed clear jar, cream wax with a shallow pool, unlit wick",
            [layer("Clear_glass", "clear_glass", glass, hollow=True), layer("Wax", "wax", wax), layer("Cotton_wick", "cotton", wick)],
            {"mount": "surface", "sockets": {"flame": {"for": "fire", "at": [.0022, .089, 0], "size": .012}}})


@piece("pumpkin_with_candle")
def pumpkin_with_candle():
    # real size 32 cm across, 34 cm with the stalk
    O, O2, IN, G, W, K = "#e8801f", "#db7119", "#f2b04a", "#6b6a3a", "#f1e2bc", "#3a322c"
    ribs = []
    for i in range(14):
        a = 360*i/14
        ribs.append(grp(f"rib{i}", [ell("lobe", [0, 0, .075], [.085, .272, .170], O if i % 2 else O2)], at=[0, .136, 0], rotate=[0, a, 0], blend=.008))
    body = [ell("core", [0, .136, 0], [.27, .25, .27], O), *ribs,
            bx("sole", -.3, .3, -.1, .004, -.3, .3, O2, mode="sub"),
            ell("hollow", [0, .136, 0], [.265, .232, .265], IN, mode="sub")]
    def cut(n, pts): return poly(n, pts, .05, .25, IN, mode="sub")
    body += [cut("eye_l", [(-.098, .150), (-.028, .160), (-.066, .212)]), cut("eye_r", [(.028, .160), (.098, .150), (.066, .212)]),
             cut("nose", [(-.022, .122), (.022, .122), (0, .156)])]
    mouth = grp("mouth", [cyl("low", [0, .165, .15], .112, .2, IN, axis="z"), cyl("lip", [0, .232, .15], .132, .24, IN, axis="z", mode="sub"),
                          bx("tooth_a", -.046, -.020, .083, .120, .0, .3, IN, mode="sub"), bx("tooth_b", .020, .046, .083, .120, .0, .3, IN, mode="sub"),
                          bx("tooth_c", -.014, .014, .030, .073, .0, .3, IN, mode="sub")], mode="sub")
    body.append(mouth)
    stalk = [fine("stalk", [spl("s", [[0, .252, 0, .026], [.002, .288, 0, .016], [.018, .318, 0, .012], [.040, .330, 0, .012]], G)], 4),
             cyl("boss", [0, .258, 0], .030, .014, G, round=.6)]
    candle = [cyl("candle", [0, .038, .065], .030, .060, W, round=.15)]
    wick = [rod("wick", [0, .065, .065], [0, .082, .065], .003, K)]
    return ("Carved pumpkin lantern: ribbed hollow pumpkin with triangle eyes and nose and a toothed grin, unlit candle inside",
            [layer("Vegetable", "vegetable", body), layer("Vegetable_stalk", "vegetable", stalk), layer("Wax", "wax", candle), layer("Cotton_wick", "cotton", wick)],
            {"mount": "surface", "sockets": {"flame": {"for": "fire", "at": [0, .083, .065], "size": .022}}})


def daisy(n, at, tilt, turn, R, petal, col, mid, petals=9):
    """A flower head facing up before it is tipped by tilt (toward +z) and turned."""
    ps = [grp(f"p{j}", [ell("petal", [0, 0, R*.55], [R*.56, R*.28, R*.95], col)], rotate=[0, 360*j/petals, 0]) for j in range(petals)]
    return (grp(n, ps, at=P(*at), rotate=[tilt, turn, 0]), grp(n+"_mid", [ell("eye", [0, R*.10, 0], [R*.66, R*.46, R*.66], mid)], at=P(*at), rotate=[tilt, turn, 0]))


@piece("flower_basket")
def flower_basket():
    # real size 40 cm across the flowers, basket 30 cm, 40 cm high with the handle
    W1, W2, W3 = "#b88651", "#a3713f", "#c99a63"
    basket = [shell("tub", [[.102, 0], [.112, .012], [.135, .07], [.148, .135]], .012, W2, floor=.014)]
    basket += [torus(f"band{i}", [0, y, 0], r, .008, W1 if i % 2 else W3) for i, (y, r) in enumerate([(.014, .111), (.045, .1235), (.075, .1345), (.105, .1405)])]
    basket += [torus("rim", [0, .138, 0], .148, .012, W3)]
    for i in range(18):
        a = math.radians(20*i)
        basket.append(rod(f"stake{i}", [.113*math.sin(a), .012, .113*math.cos(a)], [.148*math.sin(a), .132, .148*math.cos(a)], .0065, W1, round_=1))
    arc = [(-.145*math.cos(math.radians(q)), .132+.255*math.sin(math.radians(q)), -.01) for q in range(0, 181, 15)]
    for k, col in ((0, W1), (1, W3)):
        pts = []
        for j, p in enumerate(arc):
            s = 1 if (j+k) % 2 else -1
            pts.append((p[0], p[1], p[2]+s*.006))
        basket.append(grp(f"handle{k}", [rod(f"h{j}", a, b, .0085, col, round_=1) for j, (a, b) in enumerate(zip(pts, pts[1:]))]))
    greens = [ell("mound", [0, .128, 0], [.26, .13, .26], "#4f7a37")]
    PINK, YEL, WHITE, RED, VIO = "#d9689b", "#f0b52a", "#f1e6ee", "#cf4a4c", "#8a6fb8"
    cols = {"pink": [], "yellow": [], "white": [], "red": [], "violet": []}
    # x, y, z, tilt toward the front, turn, radius, colour
    heads = [(0, .262, .030, 20, 0, .038, "yellow"), (-.040, .192, .128, 68, -10, .038, "yellow"), (.092, .226, .075, 45, 40, .030, "yellow"),
             (.038, .185, .135, 72, 12, .042, "white"), (.070, .255, .030, 30, 45, .036, "white"), (.020, .305, -.030, 8, 0, .034, "white"),
             (-.075, .238, .070, 45, -40, .038, "pink"), (-.038, .292, .000, 15, -30, .038, "pink"), (-.125, .185, .075, 65, -55, .036, "pink"), (.130, .185, .045, 60, 65, .032, "pink"),
             (.100, .250, -.035, 25, 100, .034, "red"), (.098, .172, .108, 75, 40, .030, "red"), (-.100, .262, -.030, 20, -90, .032, "red"),
             (-.045, .250, -.085, 35, 205, .036, "yellow"), (.048, .245, -.090, 38, 155, .036, "pink"), (0, .195, -.130, 68, 180, .038, "white"), (-.108, .195, -.075, 60, 235, .034, "white"), (.108, .192, -.078, 62, 125, .034, "red")]
    mids = []
    for i, (x, y, z, ti, tu, r, c) in enumerate(heads):
        col = {"pink": PINK, "yellow": YEL, "white": WHITE, "red": RED, "violet": VIO}[c]
        f, m = daisy(f"fl{i}", (x, y, z), ti, tu, r, .0, col, "#d98a1c" if c != "red" else "#f0b52a")
        cols[c].append(f); mids.append(m)
        greens.append(rod(f"stem{i}", [x*.4, .14, z*.4], [x, y-.004, z], .0055, "#5d8a3e"))
    for i, (x, y, z, dx, dz) in enumerate([(-.125, .315, -.01, -.028, 0), (.035, .345, -.06, .008, -.01), (.145, .265, .0, .034, .0)]):
        greens.append(rod(f"sp{i}", [x*.5, .15, z*.5], [x, y, z], .0050, "#5d8a3e"))
        cols["violet"] += [ell(f"bud{i}_{j}", [x-dx*j*.22, y-j*.017, z-dz*j*.22+(.005 if j % 2 else -.005)], [.022, .026, .022], VIO) for j in range(4)]
    for i, (x, y, z, ry, rz) in enumerate([(-.165, .180, .04, 0, 15), (.170, .175, .02, 0, -15), (-.070, .150, .140, 60, 0), (.092, .148, .128, -55, 0),
                                           (-.140, .225, -.02, 0, -30), (.150, .230, -.04, 0, 30), (0, .160, .152, 90, 0), (-.05, .165, -.15, -75, 0), (.075, .170, -.14, 65, 0)]):
        greens.append(grp(f"leaf{i}", [ell("blade", [0, 0, 0], [.085, .014, .040], "#66964a")], at=[x, y, z], rotate=[0, ry, rz]))
        greens.append(rod(f"lstem{i}", [x*.5, .14, z*.5], [x, y, z], .005, "#5d8a3e"))
    layers = [layer("Wicker", "wicker", basket), layer("Leaf", "leaf", greens)]
    layers += [layer(f"Flower_{k}", "flower", v) for k, v in cols.items()]
    layers.append(layer("Flower_eyes", "flower", mids))
    return "Flower basket: woven tub with a twisted hoop handle, heaped with daisies, lavender spikes and leaves", layers, {"mount": "surface"}


@piece("rose_in_a_glass_dome")
def rose_in_a_glass_dome():
    # real size 17 cm across the base, 27 cm high
    WD, WD2, G, ST, LF, R1, R2 = "#8a5836", "#9c6942", "#dfe9ea", "#4f7a34", "#5e9040", "#b3202c", "#c92d37"
    base = [lathe("foot", [0, 0, 0], [[.082, 0], [.086, .006], [.084, .016], [.076, .020], [.075, .028], [.070, .032]], WD),
            torus("groove", [0, .0322, 0], .062, .0025, WD2, mode="sub")]
    dome = [lathe("bell", [0, 0, 0], [[.0635, .030], [.0635, .190], [.060, .216], [.050, .238], [.033, .254], [.015, .262], [0, .264]], G),
            lathe("air", [0, 0, 0], [[.0607, .020], [.0607, .190], [.0572, .215], [.0476, .236], [.0312, .2514], [.0138, .2592], [0, .261]], G, mode="sub")]
    stem = [bent("stem", [(0, .028, 0), (.004, .09, 0), (-.002, .14, 0), (0, .180, 0)], .0032, ST, f=.03),
            rod("twig_l", [.003, .085, 0], [-.022, .108, .004], .0020, ST), rod("twig_r", [.001, .115, 0], [.022, .134, .004], .0020, ST),
            lathe("sepal", [0, .174, 0], [[.004, 0], [.015, .010], [.022, .016]], ST)]
    def leaf(n, at, rz, s): return grp(n, [ell("blade", [0, 0, 0], [.034*s, .022*s, .006], LF), bx("vein", -.015*s, .015*s, -.0006, .0006, .0022, .006, LF, mode="sub")], at=at, rotate=[0, 0, rz])
    stem += [leaf("l1", [-.030, .112, .005], -30, 1.15), leaf("l2", [-.015, .095, .004], 35, .8), leaf("l3", [.030, .138, .005], 30, 1.1), leaf("l4", [.012, .122, .004], -40, .75)]
    head = []
    def cup(n, r, h, y, turn, k, col, tilt=0):
        prof = [[r*.25, 0], [r*.72, h*.14], [r*.96, h*.46], [r, h*.75], [r*1.02, h]]
        kids = [shell("cup", prof, .0028, col, floor=.006)]
        for j in range(k):   # notches between petals
            a = turn + 360*j/k
            kids.append(grp(f"notch{j}", [box("v", [0, h*1.12, r], P(r*.62, r*.62, r*1.4), col, rotate=[0, 0, 45], mode="add")], rotate=[0, a, 0], mode="sub"))
        return grp(n, kids, at=[0, y, 0], rotate=[tilt, 0, 0])
    head += [cup("outer", .040, .030, .180, 0, 5, R1), cup("second", .031, .034, .184, 36, 5, R2), cup("third", .022, .036, .188, 10, 4, R1), cup("inner", .0135, .034, .192, 55, 3, R2),
             ell("bud", [0, .210, 0], [.016, .026, .016], R1)]
    head = [grp("rose", head, at=[0, .183, 0])]
    head[0] = grp("rose", [grp("low", head[0]["children"], at=[0, -.183, 0])], at=[0, .181, .002], rotate=[24, 0, 0])
    return ("Rose under glass: turned wooden base, one red rose with leaves, a clear dome that lifts off",
            [layer("Wood", "lumber", base, finish="polished"), layer("Flower", "flower", head), layer("Leaf", "leaf", stem),
             layer("Clear_glass_dome", "clear_glass", dome, hollow=True)],
            {"mount": "surface", "parts": {"dome": part(["Clear_glass_dome"], "loose", [0, .030, 0])}})


@piece("fruit_cart")
def fruit_cart():
    # real size 1.7 m long with the handles, 1.95 m high, 95 cm deep
    A, A2, A3, C1, C2 = "#96693f", "#83592f", "#a97b4c", "#e9d9b4", "#c9a679"
    wood = [grp("tub", [bx("body", -.55, .55, .48, .86, -.34, .34, A), bx("inside", -.52, .52, .52, 1.0, -.31, .31, A2, mode="sub"),
                        grp("planks", [bx("gap", -.7, .7, .605, .615, .325, .36, A2), bx("gap2", -.7, .7, .725, .735, .325, .36, A2)], mode="seam", blend=.008, mirror="z")]),
            bx("top_rail", -.60, .60, .855, .895, .31, .37, A3, mirror="z"), bx("end_rail", .54, .60, .855, .895, -.33, .33, A3, mirror="x"),
            bx("low_rail", -.56, .56, .48, .525, .33, .36, A3, mirror="z"),
            bx("corner", .50, .56, .48, .87, .30, .355, A2, mirror="xz"),
            bx("leg", -.53, -.46, 0, .50, .27, .34, A2, mirror="z"),
            rod("handle", [-.50, .80, .39], [-.90, .80, .39], .026, A3, round_=.5, mirror="z"), rod("grip_bar", [-.82, .80, -.39], [-.82, .80, .39], .020, A2),
            bx("post", .50, .55, .86, 1.66, .27, .32, A2, mirror="xz"),
            bx("eave_beam", -.57, .57, 1.60, 1.65, .27, .32, A, mirror="z"),
            bx("ridge", -.66, .66, 1.855, 1.895, -.02, .02, A),
            rod("axle", [.33, .30, -.40], [.33, .30, .40], .028, A2), bx("axle_block", .28, .38, .28, .50, .28, .34, A2, mirror="z")]
    wood += [poly(f"gable{i}", [(-.30, 0), (.30, 0), (0, .235)], -.012, .012, A3, rotate=[0, 90, 0], at=[x, 1.645, 0]) if False else
             grp(f"gable{i}", [poly("tri", [(-.31, 0), (.31, 0), (0, .235)], -.012, .012, A3)], at=[x, 1.645, 0], rotate=[0, 90, 0]) for i, x in enumerate((-.535, .535))]
    # awning: two slopes in stripes, scalloped at the eaves
    aw1, aw2 = [], []
    ang = math.degrees(math.atan2(.27, .46)); L_ = math.hypot(.46, .27)
    n = 9; w = 1.36/n
    for s in (1, -1):
        for i in range(n):
            x = -.68 + w*(i+.5); col = C1 if i % 2 == 0 else C2; dst = aw1 if i % 2 == 0 else aw2
            dst.append(box(f"slope{i}_{s}", P(x, 1.89-.135, s*.23), P(w+.002, .030, L_+.02), col, rotate=[s*ang, 0, 0]))
            dst.append(bx(f"drop{i}_{s}", x-w/2, x+w/2+.001, 1.575, 1.63, s*.462-.010, s*.462+.010, col))
            dst.append(cyl(f"scallop{i}_{s}", [x, 1.575, s*.462], w/2, .020, col, axis="z"))
    red, yellow, green = [], [], []
    trays = []
    for k, (x, lst, col) in enumerate(((-.34, yellow, "#e8bd2c"), (0, red, "#cc3b2e"), (.34, green, "#83a632"))):
        T = [grp("tray", [bx("box", -.165, .165, 0, .10, -.29, .29, A3), bx("in", -.145, .145, .02, .2, -.27, .27, A2, mode="sub")])]
        trays.append(grp(f"tray{k}", T, at=[x, .87, 0], rotate=[14, 0, 0]))
        balls = []
        for ix in range(3):
            for iz in range(6):
                balls.append(ball(f"f{ix}_{iz}", [-.092+ix*.092+(.012 if iz % 2 else -.012), .085, -.225+iz*.09], .098, col))
        for ix in range(2):
            for iz in range(5):
                balls.append(ball(f"t{ix}_{iz}", [-.046+ix*.092, .140, -.18+iz*.09], .094, col))
        lst.append(grp(f"heap{k}", balls, at=[x, .87, 0], rotate=[14, 0, 0]))
    wood += trays
    wood.append(bx("deck", -.53, .53, .80, .875, -.30, .30, A2))
    def wheel(z):
        k = [torus("rim", [0, 0, 0], .262, .030, A, axis="z"), cyl("hub", [0, 0, 0], .065, .11, A2, axis="z", round=.2)]
        k += [rod(f"spoke{j}", [0, 0, 0], [.255*math.cos(math.radians(45*j+22)), .255*math.sin(math.radians(45*j+22)), 0], .022, A3) for j in range(8)]
        return [grp("wheel", k, at=[.33, .292, z])]
    iron = [cyl("cap", [.33, .292, z], .028, .022, "#55524f", axis="z", round=.3) for z in (.468, -.468)]
    return ("Fruit cart: plank barrow on two spoked wheels and two legs, push handles, trays of fruit under a striped scalloped awning",
            [layer("Wood", "lumber", wood), layer("Wood_wheel_1", "lumber", wheel(.405)), layer("Wood_wheel_2", "lumber", wheel(-.405)),
             layer("Canvas", "canvas", aw1), layer("Canvas_stripe", "canvas", aw2), layer("Iron", "iron", iron),
             layer("Fruit_yellow", "fruit", yellow), layer("Fruit_red", "fruit", red), layer("Fruit_green", "fruit", green)],
            {"parts": {"wheel_1": part(["Wood_wheel_1"], "spin", [.33, .292, .405], [0, 0, 1]), "wheel_2": part(["Wood_wheel_2"], "spin", [.33, .292, -.405], [0, 0, 1])}})


@piece("lunch_tray")
def lunch_tray():
    # real size 38 x 28 cm, 3.5 cm deep, six wells
    C, C2 = "#e9e3d3", "#ded6c2"
    tray = [bx("slab", -.180, .180, 0, .032, -.130, .130, C2),
            bx("lip", -.192, .192, .025, .036, -.142, .142, C, round=.4)]
    wells = [(x, z) for z in (-.065, .062) for x in (-.117, 0, .117)]
    tray += [bx(f"well{i}", x-.0535, x+.0535, .007, .07, z-.0575, z+.0575, C, round=.25, mode="sub") for i, (x, z) in enumerate(wells)]
    rnd = random.Random(3)
    def bits(n, cx, cz, col, k, d, spread=.038, y=.018):
        return [ball(f"{n}{i}", [cx+spread*math.sqrt((i+.5)/k)*math.cos(i*2.4), y+rnd.random()*.006+(.008 if i < k/3 else 0), cz+spread*math.sqrt((i+.5)/k)*math.sin(i*2.4)],
                     [d, d*.8, d], col) for i in range(k)]
    orange = bits("carrot", -.117, -.065, "#e58a2a", 9, .027)
    green = bits("pea", -.108, -.062, "#6d9c3a", 8, .024, .032, .022) + bits("salad", 0, -.065, "#7ba23c", 14, .028)
    purple = bits("beet", .002, -.063, "#9a4a42", 6, .020, .028, .030)
    roll = [ell("roll", [.117, .030, -.065], [.078, .056, .072], "#d9a24e")]
    rice = [ell("heap", [-.117, .016, .062], [.088, .036, .094], "#f2efe4")]
    rice += [ball(f"grain{i}", [-.117+.030*math.sqrt((i+.5)/16)*math.cos(i*2.4), .030-.008*(i/16), .062+.033*math.sqrt((i+.5)/16)*math.sin(i*2.4)], .016, "#f6f3ea", blend=.004) for i in range(16)]
    meat = [grp(f"cutlet{i}", [ell("slice", [0, 0, 0], [.092, .022, .046], c, blend=0)], at=[x, y, z], rotate=[0, 20, rz]) for i, (x, y, z, c, rz) in enumerate([(-.002, .017, .046, "#9a5b2c", 0), (.006, .026, .080, "#aa6a33", -6)])]
    meat += [ball(f"leaf{i}", [-.032+i*.022, .012, .026], [.030, .018, .026], "#7ba23c") for i in range(2)]
    potato = [grp(f"wedge{i}", [bx("cube", -.019, .019, -.016, .016, -.019, .019, c, round=.45)], at=[x, y, z], rotate=[0, a, 0])
              for i, (x, y, z, a, c) in enumerate([(.102, .022, .040, 20, "#dc982f"), (.136, .022, .060, -15, "#e5a83a"), (.108, .022, .088, 40, "#e5a83a")])]
    leaf = meat[2:]; meat = meat[:2]
    return ("School lunch tray: six wells with carrots and peas, salad, a bread roll, rice, two cutlets and potato pieces",
            [layer("Plastic", "plastic", tray), layer("Vegetable_orange", "vegetable", orange), layer("Vegetable_green", "vegetable", green+leaf), layer("Vegetable_red", "vegetable", purple),
             layer("Bread", "bread", roll), layer("Rice", "rice", rice), layer("Pork", "pork", meat), layer("Vegetable_potato", "vegetable", potato)],
            {"mount": "surface", "setting": ["school"]})


@piece("packed_lunch")
def packed_lunch():
    # real size 27 x 18 x 6.5 cm box, lid stood open behind
    C, C2 = "#e8e0cd", "#d9cfb8"
    base = [grp("tub", [bx("shell", -.135, .135, 0, .060, -.090, .090, C, round=.45), bx("cut_top", -.2, .2, .050, .2, -.2, .2, C, mode="sub")]),
            bx("rim", -.140, .140, .046, .056, -.095, .095, C, round=.4),
            bx("well", -.125, .125, .008, .09, -.080, .080, C2, round=.3, mode="sub"),
            bx("latch", -.022, .022, .032, .052, .090, .100, C2, round=.3)]
    hz = -.094
    lid = [grp("lid", [bx("plate", -.138, .138, .0, .024, 0, .186, C, round=.35),
                       bx("hollow", -.124, .124, -.02, .014, .012, .174, C2, round=.2, mode="sub"),
                       bx("tab", -.022, .022, .004, .016, .178, .200, C2, round=.3)], at=[0, .056, hz], rotate=[-103, 0, 0])]
    hinge = [cyl("knuckle", [.07, .052, hz], .006, .04, C2, axis="x", mirror="x")]
    BR, CR = "#efd9a6", "#b97f3c"
    def slice_(y): return [grp(f"slice{int(y*1000)}", [bx("crust", -.052, .052, -.009, .009, -.052, .052, CR, round=.5), bx("crumb", -.046, .046, -.0095, .0100, -.046, .046, BR, round=.4)], at=[-.052, y, .010], rotate=[0, 8, 0])]
    crust, crumb = [], []
    for y in (.018, .058):
        crust.append(grp(f"cr{int(y*1000)}", [bx("o", -.054, .054, -.009, .009, -.056, .056, CR, round=.5), bx("i", -.047, .047, -.03, .03, -.049, .049, CR, mode="sub")], at=[-.052, y, .010], rotate=[0, 8, 0]))
        crumb.append(grp(f"cb{int(y*1000)}", [bx("c", -.0475, .0475, -.0095, .0095, -.0495, .0495, BR)], at=[-.052, y, .010], rotate=[0, 8, 0]))
    lettuce = [grp("lettuce", [bx("sheet", -.057, .057, -.005, .005, -.059, .059, "#8db443", round=.6)] + [ball(f"frill{i}", [-.045+i*.018, 0, .058], [.024, .012, .016], "#8db443", blend=.003) for i in range(6)], at=[-.052, .031, .010], rotate=[0, 8, 0])]
    cheese = [grp("cheese", [bx("sheet", -.056, .056, -.0045, .0045, -.056, .056, "#f0bc3a")], at=[-.052, .040, .010], rotate=[0, 12, 0])]
    ham = [grp("ham", [bx("sheet", -.050, .050, -.0055, .0055, -.053, .053, "#d9807a", round=.3)], at=[-.052, .048, .010], rotate=[0, 6, 0])]
    apple = [grp("apple", [ell("body", [0, 0, 0], [.072, .066, .070], "#d9543a"), ell("cheek", [.008, .004, .006], [.056, .056, .060], "#e0a13c", blend=.012),
                           ball("dimple", [0, .037, 0], .016, "#c9a04a", mode="sub", blend=.008)], at=[.034, .042, -.034])]
    stalk = [rod("stalk", [.034, .068, -.034], [.038, .085, -.034], .0026, "#6a4a2a")]
    packet = [grp("packet", [bx("pouch", -.024, .024, -.032, .032, -.012, .012, "#ece8dc", round=.6), bx("band", -.0245, .0245, -.010, .010, -.0125, .0125, "#8fb6c9"),
                             bx("seal", -.022, .022, .030, .044, -.004, .004, "#d8d3c4")], at=[.098, .046, -.040], rotate=[-18, -10, 0])]
    sweets = [ell(f"sweet{i}", [x, y, z], [.038, .030, .034], c) for i, (x, y, z, c) in enumerate([(.040, .024, .030, "#e7b23c"), (.080, .023, .018, "#9a68b0"), (.101, .024, .050, "#d9546a"), (.056, .024, .058, "#8fae4a"), (.090, .040, .030, "#e88a3a")])]
    sweets += [torus("roll", [.035, .030, .060], .012, .007, "#b86aa0")]
    return ("Packed lunch: open lunch box with a filled sandwich, an apple, a snack pouch and sweets",
            [layer("Plastic", "plastic", base+hinge), layer("Plastic_lid", "plastic", lid), layer("Bread_crust", "bread", crust), layer("Bread", "bread", crumb),
             layer("Leaf_lettuce", "vegetable", lettuce), layer("Cheese", "cheese", cheese), layer("Pork", "pork", ham), layer("Fruit_apple", "fruit", apple), layer("Wood_stalk", "lumber", stalk),
             layer("Paper_pouch", "paper", packet), layer("Fruit_sweets", "fruit", sweets)],
            {"mount": "surface", "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .056, hz], [1, 0, 0])}})


@piece("pizza_box")
def pizza_box():
    # real size 36 x 36 x 5 cm, closed and empty
    tray = [bx("outer", -.180, .180, 0, .046, -.180, .180, KRAFT2, round=.03), bx("inside", -.174, .174, .005, .2, -.174, .174, KRAFT_IN, mode="sub"),
            bx("cheek", .1795, .1815, .004, .030, -.15, .15, KRAFT2, mirror="x"),
            cyl("thumb", [0, .030, .182], .018, .010, "#6e5335", axis="z", mode="sub")]
    lid = [bx("top", -.1815, .1815, .046, .052, -.1815, .1815, KRAFT, round=.3),
           grp("front_flap", [bx("flap", -.1815, .1815, .024, .048, .1800, .1845, KRAFT), cyl("notch", [0, .024, .182], .019, .03, "#6e5335", axis="z", mode="sub")]),
           bx("side_flap", .1800, .1835, .030, .048, -.178, .181, KRAFT, mirror="x"),
           bx("crease", -.190, .190, .0512, .056, -.150, -.147, KRAFT2, mode="sub")]
    return ("Pizza box, closed and empty: shallow cardboard tray, lid with front and side flaps and thumb notches",
            [layer("Cardboard", "cardboard", tray), layer("Cardboard_lid", "cardboard", lid)],
            {"mount": "surface", "parts": {"lid": part(["Cardboard_lid"], "hinge", [0, .048, -.180], [1, 0, 0])}})


def frustum(n, wb, wt, db, dt, y0, y1, c, **k):
    """Tapered box: full widths and depths at its foot and top."""
    front = poly("front", [(-wb/2, y0), (wb/2, y0), (wt/2, y1), (-wt/2, y1)], -max(db, dt), max(db, dt), c)
    side = grp("side", [poly("s", [(-db/2, y0), (db/2, y0), (dt/2, y1), (-dt/2, y1)], -max(wb, wt), max(wb, wt), c)], rotate=[0, 90, 0], mode="intersect")
    return grp(n, [front, side], **k)


@piece("takeout_box")
def takeout_box():
    # real size 11 cm across the top, 10 cm box, 17 cm with the wire handle
    W = "#8d9196"
    body = [frustum("body", .076, .112, .070, .096, 0, .100, KRAFT),
            frustum("inside", .070, .106, .064, .090, .004, .13, KRAFT_IN, mode="sub")]
    tilt = math.degrees(math.atan2(.013, .100))
    flaps = [grp("front_folds", [poly("fl", [(-.0375, .004), (-.010, .004), (-.0525, .082)], -.0018, .0018, "#d6b68b"),
                                 poly("fr", [(.010, .004), (.0375, .004), (.0525, .082)], -.0018, .0018, "#d6b68b")], at=[0, 0, z], rotate=[s*tilt, 0, 0]) for s, z in ((1, .0352), (-1, -.0352))]
    flaps[0]["name"] = "folds_front"; flaps[1]["name"] = "folds_back"
    top = [bx("back_leaf", -.056, .056, .098, .103, -.048, .004, KRAFT),
           bx("front_leaf", -.056, .056, .099, .104, -.002, .048, KRAFT),
           grp("tongue", [cyl("disc", [0, 0, 0], .025, .004, KRAFT2), bx("half", -.03, .03, -.01, .01, -.03, 0, KRAFT2, mode="sub")], at=[0, .105, -.003]),
           grp("ear_l", [cyl("disc", [0, 0, 0], .022, .0035, KRAFT2), bx("half", -.03, .03, -.01, .01, 0, .03, KRAFT2, mode="sub")], at=[-.028, .1045, .006]),
           grp("ear_r", [cyl("disc", [0, 0, 0], .022, .0035, KRAFT2), bx("half", -.03, .03, -.01, .01, 0, .03, KRAFT2, mode="sub")], at=[.028, .1045, .006])]
    handle = [bent("wire", [(-.0495, .072, 0), (-.063, .085, 0), (-.052, .160, 0), (.052, .160, 0), (.063, .085, 0), (.0495, .072, 0)], .0018, W, f=.014),
              cyl("eye", [.0505, .072, 0], .005, .004, W, axis="x", mirror="x", round=.3)]
    return ("Takeout pail, empty: tapered folded cardboard box with side folds, two top leaves with round tabs and a wire bail",
            [layer("Cardboard", "cardboard", body+flaps), layer("Cardboard_lid", "cardboard", top), layer("Steel", "steel", handle)],
            {"mount": "surface", "parts": {"lid": part(["Cardboard_lid"], "hinge", [0, .10, -.048], [1, 0, 0])}})


@piece("burger_box")
def burger_box():
    # real size 14 cm square at the rim, 9 cm high, closed and empty
    base = [frustum("tray", .108, .134, .108, .134, 0, .040, KRAFT2),
            frustum("inside", .101, .128, .101, .128, .004, .06, KRAFT_IN, mode="sub"),
            grp("lip", [bx("plate", -.075, .075, .034, .040, -.075, .075, KRAFT2), bx("open", -.064, .064, 0, .06, -.064, .064, KRAFT_IN, mode="sub")]),
            bx("catch", -.022, .022, .022, .038, .060, .078, KRAFT2)]
    lid = [frustum("dome", .136, .100, .136, .100, .043, .092, KRAFT),
           frustum("inside", .130, .094, .130, .094, .02, .088, KRAFT_IN, mode="sub"),
           grp("brim", [bx("plate", -.076, .076, .041, .047, -.076, .076, KRAFT), bx("open", -.064, .064, 0, .06, -.064, .064, KRAFT_IN, mode="sub")]),
           bx("tongue", -.017, .017, .032, .044, .0755, .080, KRAFT)]
    base += [bx("slit", -.010, .010, .030, .036, .070, .085, KRAFT_IN, mode="sub")]
    return ("Burger box, closed and empty: cardboard clamshell with a flared tray, a brim, a tapered lid and a front catch",
            [layer("Cardboard", "cardboard", base), layer("Cardboard_lid", "cardboard", lid)],
            {"mount": "surface", "parts": {"lid": part(["Cardboard_lid"], "hinge", [0, .042, -.072], [1, 0, 0])}})


@piece("cake_box")
def cake_box():
    # real size 27 x 27 x 19 cm, tied with twine, empty
    T = "#8f7350"
    box_ = [bx("outer", -.130, .130, 0, .175, -.130, .130, KRAFT2, round=.04), bx("inside", -.126, .126, .004, .3, -.126, .126, KRAFT_IN, mode="sub")]
    lid = [bx("cap", -.137, .137, .122, .182, -.137, .137, KRAFT, round=.08), bx("hollow", -.1305, .1305, .0, .1775, -.1305, .1305, KRAFT_IN, mode="sub")]
    r, y = .0030, .1835
    string = [rod("top_x", [-.1385, y, 0], [.1385, y, 0], r, T, round_=1), rod("top_z", [0, y, -.1385], [0, y, .1385], r, T, round_=1)]
    for s in (1, -1):
        string += [bent(f"down_x{s}", [(s*.1370, y, 0), (s*.1385, .178, 0), (s*.1385, .122, 0), (s*.1312, .116, 0), (s*.1312, .004, 0)], r, T, f=.004),
                   bent(f"down_z{s}", [(0, y, s*.1370), (0, .178, s*.1385), (0, .122, s*.1385), (0, .116, s*.1312), (0, .004, s*.1312)], r, T, f=.004)]
    k = (0, .187, 0)
    for s in (1, -1):
        string += [bent(f"loop{s}", [k, (s*.040, .202, .006), (s*.072, .196, .026), (s*.052, .187, .040), k], r, T, f=.02),
                   bent(f"tail{s}", [k, (s*.022, .187, .040), (s*.040, .185, .080)], r, T, f=.015)]
    string += [ball("knot", [0, .187, 0], [.016, .011, .016], T)]
    return ("Cake box, empty and closed: square cardboard box with a deep lid, tied with twine in a bow",
            [layer("Cardboard", "cardboard", box_), layer("Cardboard_lid", "cardboard", lid), layer("Rope", "rope", string)],
            {"mount": "surface", "parts": {"lid": part(["Cardboard_lid", "Rope"], "loose", [0, .122, 0])}})


@piece("egg_in_a_nest")
def egg_in_a_nest():
    # real size nest 17 cm with the twig ends, egg 6 cm tall
    C = ["#8a6540", "#a57f52", "#6f4f32"]
    rnd = random.Random(11)
    nest = [shell("cup", [[.036, 0], [.054, .007], [.066, .022], [.068, .030]], .012, C[2], floor=.009)]
    for i, (y, R, t, tx, tz, c) in enumerate([(.010, .052, .0065, 0, 3, 0), (.018, .062, .0060, 4, -4, 1), (.025, .066, .0062, -4, 2, 0), (.033, .064, .0058, 4, 3, 2),
                                               (.036, .070, .0048, -5, -4, 1), (.026, .073, .0042, 6, -3, 0)]):
        nest.append(grp(f"coil{i}", [torus("t", [0, 0, 0], R, t, C[c])], at=[rnd.uniform(-.003, .003), y, rnd.uniform(-.003, .003)], rotate=[tx, 0, tz]))
    for i in range(22):
        a = math.radians(360*i/22 + rnd.uniform(-7, 7)); y = rnd.uniform(.010, .034)
        d = 1 if i % 3 else -1
        b = a + d*math.radians(rnd.uniform(42, 60))
        r0, r1 = .064, rnd.uniform(.080, .092)
        nest.append(rod(f"twig{i}", [r0*math.sin(a), y, r0*math.cos(a)], [r1*math.sin(b), max(.006, y+rnd.uniform(-.012, .014)), r1*math.cos(b)], .0028, C[i % 3], round_=1))
    egg = [lathe("egg", [0, 0, 0], [[.008, .008], [.019, .013], [.0255, .026], [.027, .040], [.0245, .056], [.019, .069], [.011, .078], [.003, .082]], "#eecda8")]
    return ("Egg in a nest: a ring of coiled twigs with loose ends round one brown egg",
            [layer("Wood_twigs", "bark", nest), layer("Shell", "shell", egg)], {"mount": "surface"})


run(__file__)
