"""Grow sheet 25, rows 3-4: party tricks and Christmas things. python tools/designs/gr_25b.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from gr_16a import Head, patches, patch, hbody, bounds, inflate, A, R
OUT.clear()

def el(n, at, d, c, **k): return ball(n, P(*at), P(*d), c, **k)
def small(n, pts, c, blend=0, **k): return fine(n, [spl(n, pts, c, blend, **k)], 10)


@piece("joy_buzzer")
def joy_buzzer():
    # 4 cm disc, 1.8 cm high, key loop to the side, 7 cm over all
    S_, D, Rd = "#c9ccd0", "#8e9298", "#b23a30"
    body = [lathe("case", [0, 0, 0], [[.0185, 0], [.020, .0012], [.020, .0068], [.0188, .0076], [.020, .0084], [.020, .0122], [.018, .0140], [.0165, .0142]], S_),
            torus("lip", [0, .0142, 0], .0165, .0011, S_)]
    grille = [torus(f"g{i}", [0, .0143, 0], r, .0008, D) for i, r in enumerate((.0128, .0092, .0056))] + [
        cyl("button", [0, .0150, 0], .0028, .0022, S_, round=.6), box("spoke", [0, .0143, 0], [.031, .0012, .0012], D), box("spoke2", [0, .0143, 0], [.0012, .0012, .031], D)]
    stem = [rod("stem", [.018, .0075, 0], [.035, .0075, 0], .0022, S_), grp("loop", [torus("oval", [0, 0, 0], .0082, .0020, S_)], at=[.0435, .0075, 0])]
    stem[1] = bent("loop", [(.035, .0075, -.001), (.036, .0075, -.0085), (.050, .0075, -.0085), (.054, .0075, 0), (.050, .0075, .0085), (.036, .0075, .0085), (.035, .0075, .001)], .0018, S_, f=.005)
    collar = [cyl("collar", [.0215, .0075, 0], .0042, .0045, Rd, axis="x", round=.2)]
    return "Joy buzzer: chrome palm disc with a ringed grille, winding key with an oval loop", [layer("Steel", "steel", body+grille, finish="plated"), layer("Steel_key", "steel", stem, finish="plated"), layer("Plastic_collar", "plastic", collar)], {"mount": "held", "parts": {"key": part(["Steel_key"], "spin", [.02, .0075, 0], [1, 0, 0])}}


@piece("rubber_chicken")
def rubber_chicken():
    # squeaky toy 40 cm high, standing
    Y, Rd, O, W, K = "#f7c823", "#d0342a", "#ee8a20", "#f8f6ee", "#1c1712"
    body = [spl("body", [(0, .108, -.004, .030), (0, .150, 0, .052), (0, .200, .002, .042), (0, .255, .002, .022), (0, .310, .004, .0165), (0, .338, .006, .024)], Y, .01),
            el("head", (0, .346, .008), (.054, .056, .054), Y, blend=.012),
            spl("wing", [(.030, .230, .004, .012), (.052, .190, .010, .014), (.050, .150, .024, .011), (.032, .140, .046, .010)], Y, .006, mirror="x"),
            spl("thigh", [(.022, .125, 0, .020), (.031, .085, .002, .0105)], Y, .012, mirror="x")]
    legs = [rod("shin", [.031, .092, .002], [.034, .012, .0], .0072, O, mirror="x"),
            grp("toe_o", [spl("t1", [(.034, .011, 0, .0105), (.064, .0095, .026, .0095)], O), spl("t2", [(.034, .011, 0, .0105), (.040, .0095, .042, .0095)], O), spl("t3", [(.034, .011, 0, .0105), (.014, .0095, .030, .0095)], O)], mirror="x", blend=.004)]
    beak = [small("upper", [(0, .342, .028, .012), (0, .340, .046, .008), (0, .336, .058, .003)], O, .002), small("lower", [(0, .322, .026, .009), (0, .315, .042, .006), (0, .312, .048, .003)], O, .002)]
    red = [el("mouth", (0, .329, .029), (.020, .018, .018), "#8e2018"), el("comb1", (0, .376, .010), (.012, .030, .018), Rd), el("comb2", (0, .372, -.004), (.012, .024, .018), Rd, blend=.004), el("comb3", (0, .372, .022), (.012, .020, .016), Rd, blend=.004),
           el("wattle", (.006, .306, .030), (.011, .024, .010), Rd, mirror="x"),
           el("bow", (.017, .262, .026), (.030, .017, .010), Rd, rotate=[0, 0, 12], mirror="x"), el("knot", (0, .261, .029), (.012, .013, .012), Rd)]
    eyes = [el("white", (.0135, .358, .027), (.022, .025, .018), W, mirror="x")]
    pup = [el("pupil", (.0125, .357, .036), (.008, .009, .005), K, mirror="x")]
    return "Rubber chicken: yellow squeaky toy with a long neck, red comb, open orange beak and big feet", [layer("Rubber", "rubber", body, hollow=True, rough=.5), layer("Rubber_orange", "rubber", legs+beak, rough=.5),
        layer("Rubber_red", "rubber", red, rough=.5), layer("Rubber_white", "rubber", eyes, rough=.4), layer("Rubber_black", "rubber", pup, rough=.3)], {"mount": "surface", "depicts": "chicken", "sockets": {"head": {"takes": "head", "at": [0, .366, .008], "size": .054}}}


@piece("magic_trick_hat")
def magic_trick_hat():
    # top hat upside down, crown 19 cm, brim 31 cm, 18 cm high; toy rabbit peeping out; wand in front
    K, Pu, W, Pk, E = "#26242a", "#6a3aa0", "#f4f2ee", "#eaa6ae", "#241c1c"
    crown = shell("crown", [[.094, 0], [.100, .010], [.091, .065], [.095, .125], [.103, .172]], .009, K, floor=.012)
    brim = [ring("brim", .166, .180, .148, .097, K), torus("curl", [0, .176, 0], .148, .0095, K)]
    band = [ring("band", .122, .160, .1045, .093, Pu)]
    bunny = [lathe("seat", [0, 0, 0], [[.060, .008], [.066, .08], [.052, .15], [.030, .17]], W), el("face", (0, .185, .008), (.104, .100, .090), W, blend=.015),
             el("cheek", (.022, .170, .040), (.050, .040, .040), W, mirror="x", blend=.012),
             grp("ear", [el("flap", (0, .09, 0), (.056, .185, .032), W), el("hollow", (0, .095, .019), (.032, .135, .018), W, mode="sub", blend=.004)], at=[.030, .205, -.004], rotate=[0, 0, -13], mirror="x", blend=.008)]
    pink = [grp("inner", [el("lining", (0, .092, .0075), (.030, .132, .010), Pk)], at=[.030, .205, -.004], rotate=[0, 0, -13], mirror="x"), el("nose", (0, .183, .057), (.018, .012, .012), Pk)]
    eyes = [el("eye", (.022, .203, .047), (.013, .017, .012), E, mirror="x")]
    a, b = (-.055, .009, .112), (.205, .009, .085)
    lerp = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
    wand = [rod("stick", lerp(.14), lerp(.86), .0075, K)]
    tips = [rod("tip_a", lerp(0), lerp(.15), .0085, W, round_=.2), rod("tip_b", lerp(.85), lerp(1), .0085, W, round_=.2)]
    return "Magic trick hat: black top hat with purple band, a toy rabbit's ears and face peeping out, and a wand", [layer("Felt", "felt", [crown, *brim], hollow=True), layer("Silk_band", "silk", band), layer("Cotton_rabbit", "cotton", bunny, hollow=True), layer("Felt_pink", "felt", pink),
        layer("Plastic_eyes", "plastic", eyes, rough=.15), layer("Wood_wand", "lumber", wand+tips, finish="painted", rough=.3)], {"mount": "surface", "depicts": "rabbit"}


@piece("gift_basket")
def gift_basket():
    # wicker basket 36 cm across, handle to 42 cm, fruit and presents under a ribbon
    Wk, Wd, Rd, Ye, Gr, Cr = "#c4904e", "#a8753a", "#c22f2a", "#eec232", "#9bb13c", "#eadfc2"
    basket = [shell("bowl", [[.128, 0], [.138, .012], [.166, .075], [.180, .140]], .016, Wk, floor=.016)]
    basket += [torus(f"weave{i}", [0, y, 0], r, .0075, Wd) for i, (y, r) in enumerate(((.018, .137), (.052, .153), (.087, .168), (.116, .174)))]
    basket += [torus("rim", [0, .142, 0], .174, .013, Wk)]
    basket += [grp(f"stake{i}", [rod("s", [.134, .012, 0], [.180, .140, 0], .0065, Wk)], rotate=[0, i*22.5, 0]) for i in range(16)]
    pts = [(.172*math.cos(math.radians(a)), .140+.245*math.sin(math.radians(a)), -.012) for a in range(0, 181, 15)]
    basket += [bent("handle", pts, .011, Wk)]
    straw = [cyl("bed", [0, .100, 0], .158, .05, "#e2c878", round=.3)]
    fr = [("a1", (-.095, .160, .062), .078, Rd), ("lemon", (.005, .166, .100), .074, Ye), ("a2", (.090, .155, .070), .066, "#d8622c"), ("pear", (-.115, .175, -.025), .072, Gr),
          ("l2", (-.035, .210, .030), .070, Ye), ("a3", (.050, .205, .030), .068, Rd), ("a4", (-.080, .200, .040), .060, Gr)]
    fruit = [el(n, p, (d, d*.95, d), c) for n, p, d, c in fr] + [el("neck", (-.115, .213, -.025), (.038, .05, .038), Gr, blend=.014)] + [rod(f"stalk_{n}", [p[0], p[1]+d*.4, p[2]], [p[0]+.006, p[1]+d*.6, p[2]], .0042, "#6a4a28") for n, p, d, c in fr[:3]]
    jar = [cyl("jar", [.108, .187, -.010], .033, .11, "#a83a48", round=.3)]
    lid = [cyl("lid", [.108, .247, -.010], .035, .022, "#e0b848", round=.2)]
    gift = [grp("present", [box("carton", [0, 0, 0], [.11, .13, .06], "#3f7a54", round=.06), box("band", [0, 0, 0], [.022, .136, .066], Cr)], at=[-.035, .215, -.068], rotate=[0, 8, 7]),
            grp("present2", [box("carton", [0, 0, 0], [.072, .10, .05], Cr, round=.06), box("band", [0, 0, 0], [.078, .022, .056], Rd)], at=[.050, .215, -.064], rotate=[0, -10, -9])]
    wrap = [grp("frill", [el("sheet", (0, .045, 0), (.052, .105, .012), "#dbe9f0")], at=[0, .392, -.016], rotate=[0, 0, a]) for a in (-56, -28, 0, 28, 56)]
    bow = [spl("loop", [(0, .385, .002, .012), (.050, .420, .006, .013), (.082, .395, .008, .012), (.055, .370, .006, .012), (0, .385, .002, .012)], Rd, 0, mirror="x"),
           spl("tail", [(.008, .382, .004, .012), (.030, .345, .016, .012), (.052, .300, .014, .011)], Rd, mirror="x"), el("knot", (0, .385, .004), (.040, .036, .036), Rd)]
    return "Gift basket: round wicker basket with a high handle, full of fruit, a jar and presents, red bow and cellophane frill", [layer("Wicker", "wicker", basket), layer("Straw", "straw", straw), layer("Fruit", "fruit", fruit, rough=.4), layer("Ceramic_jar", "ceramic", jar, hollow=True),
        layer("Tin_lid", "tin", lid), layer("Cardboard", "cardboard", gift, hollow=True), layer("Plastic_wrap", "plastic", wrap, rough=.1), layer("Silk_bow", "silk", bow)], {"mount": "surface", "setting": ["home", "shop"]}


@piece("red_carpet")
def red_carpet():
    # carpet 1.5 x 4.2 m, six brass posts 1.05 m with rope between
    Rd, Rr, G = "#b51f28", "#8e1420", "#d9ad45"
    carpet = [box("runner", [0, .022, 0], [1.5, .044, 4.2], Rd, round=.012), grp("hem", [box("l", [.66, .044, 0], [.03, .02, 3.98], Rd, mirror="x"), box("e", [0, .044, 1.99], [1.35, .02, .03], Rd, mirror="z")], mode="seam", blend=.007)]
    zs = (-1.7, 0, 1.7)
    posts = [grp("post", [lathe("p", [0, 0, 0], [[.17, 0], [.172, .03], [.14, .055], [.05, .08], [.032, .12], [.030, .90], [.048, .915], [.048, .94], [.025, .96], [.022, .985]], G), ball("knob", [0, 1.03, 0], .10, G)], at=[1.0, 0, z], mirror="x") for z in zs]
    ropes = [bent(f"rope{i}", [(1.0, .925, a+(b-a)*t/8) if t in (0, 8) else (1.0, .925-.30*4*(t/8)*(1-t/8), a+(b-a)*t/8) for t in range(9)], .030, Rr, mirror="x") for i, (a, b) in enumerate(zip(zs, zs[1:]))]
    return "Red carpet: long runner flanked by brass posts with sagging velvet ropes", [layer("Velvet", "velvet", carpet, rough=.95), layer("Brass", "brass", posts, hollow=True, finish="polished"), layer("Rope_velvet", "velvet", ropes, rough=.85)], {"setting": ["city", "theatre"]}


@piece("ballroom_floor")
def ballroom_floor():
    # parquet dance floor section 3 x 3 m, 11 cm high: 6 x 6 tiles of four slats, laid crosswise
    base = [box("bed", [0, .04, 0], [2.98, .08, 2.98], "#5e3d22")]
    frame_ = [box("side", [1.48, .0525, 0], [.09, .105, 3.05], "#8a5a30", round=.015, mirror="x"), box("end", [0, .052, 1.48], [2.87, .104, .09], "#8a5a30", round=.015, mirror="z")]
    tones = ["#c58e52", "#b57c42", "#d09c60", "#bb8448"]; s = 2.86/6; w = s/4
    slats = []
    for i in range(6):
        for j in range(6):
            x, z = -1.43+s*(i+.5), -1.43+s*(j+.5); ax = (i+j) % 2
            for k in range(4):
                o = -s/2+w*(k+.5); c = tones[(k+i*3+j) % 4]
                slats.append(box(f"s{i}{j}{k}", P(x+(o if ax else 0), .09, z+(0 if ax else o)), P(w-.006 if ax else s-.006, .02, s-.006 if ax else w-.006), c, round=.02))
    return "Ballroom floor: square section of basket-weave parquet in a dark wooden frame", [layer("Oak", "oak", slats, finish="varnished", rough=.3), layer("Wood_frame", "lumber", base+frame_, finish="varnished", rough=.35)], {"setting": ["home", "theatre"]}


def star5(n, at, R_, r, t, c):
    kids = []
    for i in range(5):
        a = math.radians(90+72*i); b = math.radians(36)
        pts = [(0, 0), (r*math.cos(a-b), r*math.sin(a-b)), (R_*math.cos(a), R_*math.sin(a)), (r*math.cos(a+b), r*math.sin(a+b))]
        kids.append(poly(f"ray{i}", [P(*q) for q in pts], -t/2, t/2, c))
    return grp(n, kids, at=P(*at))

@piece("christmas_tree")
def christmas_tree():
    # 2 m to the top of the star, lowest boughs 1.4 m across
    G, G2, Dk, Au, Rd = "#3f7a3a", "#356a34", "#2c5630", "#e7bc48", "#c4302c"
    tiers = [(.34, .70, 11), (.56, .61, 10), (.78, .52, 9), (.99, .43, 9), (1.19, .35, 8), (1.38, .27, 7), (1.55, .19, 6)]   # tip height, reach, boughs
    boughs, tips = [], []
    for i, (y, r, n) in enumerate(tiers):
        l = r/math.cos(math.radians(24)); root = y+l*math.sin(math.radians(24))
        for k in range(n):
            a = 360*k/n+i*17; c = G if (k+i) % 2 else G2
            kids = [el("spray", (0, 0, l*.50), (l*.40, l*.17, l*.95), c), el("lobe", (l*.15, -.012, l*.56), (l*.17, l*.11, l*.50), c, rotate=[0, 30, 0], blend=.012, mirror="x"),
                    el("tip", (0, .012, l*.90), (l*.14, l*.10, l*.30), c, rotate=[-18, 0, 0], blend=.02)]
            boughs.append(grp(f"bough{i}_{k}", kids, at=[0, round(root, 4), 0], rotate=[24, round(a, 1), 0]))
            tips.append((i, k, P(sn(a)*r*.93, y-.012, cs(a)*r*.93)))
    core = [lathe("core", [0, 0, 0], [[.20, .36], [.42, .46], [.24, .90], [.15, 1.25], [.06, 1.60], [.022, 1.82]], Dk)]
    trunk = [cyl("trunk", [0, .22, 0], .055, .42, "#6a4428"), box("foot", [0, .035, 0], [.52, .07, .08], "#6a4428", round=.1), box("foot2", [0, .035, 0], [.08, .07, .52], "#6a4428", round=.1)]
    balls_red, balls_gold = [], []
    for i, k, p in tips:
        if i < 6 and (k+i) % 2 == 0:
            (balls_red if (k//2+i) % 2 else balls_gold).append(ball(f"b{i}_{k}", [p[0], p[1]-.028, p[2]], .075 if i < 4 else .062, Rd if (k//2+i) % 2 else Au))
    env = lambda y: next((a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]) for a, b in zip(tiers, tiers[1:]) if y <= b[0]), tiers[-1][1])
    N, gar = 96, []
    for k in range(N+1):
        t = k/N; y = .48+1.05*t; a = math.radians(20+360*3.6*t); r = env(y+.06)*.90+.012
        gar.append((r*math.sin(a), y+.018*math.sin(k*math.pi/4), r*math.cos(a)))
    garland = [bent("garland", gar, .013, Au, f=.03, seg=1)]
    star = [star5("star", [0, 1.89, 0], .125, .055, .035, Au), cyl("socket", [0, 1.78, 0], .024, .07, Au)]
    return "Christmas tree: layered drooping boughs, red and gold baubles, a gold bead garland and a gold star, on a cross foot", [layer("Leaf", "leaf", boughs+core, rough=.85), layer("Log", "log", trunk), layer("Plastic_red", "plastic", balls_red, hollow=True, finish="glazed", rough=.15),
        layer("Plastic_gold", "plastic", balls_gold+garland, hollow=True, finish="gilded", rough=.25, metal=.6), layer("Tin_star", "tin", star, finish="gilded", metal=.7)], {"setting": ["home", "city"]}


@piece("christmas_ornament")
def christmas_ornament():
    # glass bauble 8 cm, gold cap, loop and hook, 14 cm over all
    Gl, Au = "#dfeaee", "#d9ac44"
    glass = [shell("bauble", [[.004, 0], [.020, .004], [.033, .014], [.040, .033], [.040, .047], [.033, .066], [.020, .076], [.010, .080]], .0016, Gl)]
    stars = []
    for i, (az, el_, s) in enumerate(((0, 8, .016), (38, -28, .010), (-42, 30, .011), (75, 14, .013), (-80, -18, .014), (130, 20, .012), (185, -5, .016), (232, 28, .010), (285, 2, .012), (20, 42, .008), (-18, -35, .008))):
        stars.append(grp(f"star{i}", [grp("s", [el("a", (0, 0, .0400), (s, s*.22, .0016), Au), el("b", (0, 0, .0400), (s*.22, s, .0016), Au), el("d", (0, 0, .0400), (s*.42, s*.42, .0016), Au)])], at=[0, .040, 0], rotate=[-el_, az, 0]))
    cap = [lathe("cap", [0, 0, 0], [[.0135, .0775], [.0135, .091], [.011, .093]], Au), grp("crimp", [box("cut", [0, .0775, .0135], [.0035, .008, .008], Au)], mode="sub", repeat=rad(1, 0))]
    cap = [cap[0]] + [cyl(f"scallop{i}", [.0128*sn(i*36), .079, .0128*cs(i*36)], .0036, .006, Au, round=1) for i in range(10)]
    hook = [torus("loop", [0, .0995, 0], .0075, .0012, Au, axis="z"), bent("hook", [(0, .106, 0), (0, .132, 0), (.002, .138, 0), (.008, .139, 0), (.011, .134, 0)], .0011, Au, f=.004)]
    return "Christmas ornament: clear glass bauble with gold stars, crimped gold cap, loop and hook", [layer("Clear_glass", "clear_glass", glass), layer("Brass", "brass", cap+hook, finish="polished"), layer("Gold_stars", "gold", stars)], {"mount": "surface", "setting": ["home"]}


@piece("christmas_lights")
def christmas_lights():
    # coil of fairy lights 62 cm across, lying flat
    Cd = "#26452f"
    N = 110; pts = []
    for k in range(N+1):
        t = k/N; a = 2*math.pi*2.25*t; r = .235-.125*t+.008*math.sin(5*a)
        pts.append((r*math.sin(a), .013+.004*math.sin(3*a), r*math.cos(a)))
    cord = [bent("cord", pts, .0062, Cd, f=.03, seg=1), bent("end", [pts[0], (.05, .011, .262), (.11, .011, .265)], .0062, Cd), box("plug", [.125, .014, .266], [.042, .028, .030], Cd, round=.3, rotate=[0, 6, 0])]
    cols = ["#f0c02c", "#d8332c", "#2faa4a", "#2a7fd8"]
    socks, bulbs = [], [[], [], [], []]
    for i in range(22):
        k = int(2+i*(N-4)/21); p = pts[k]; q = pts[k+1]
        out = math.degrees(math.atan2(p[0], p[2])); yaw = out+(28 if i % 2 else -28)
        socks.append(grp(f"sock{i}", [cyl("s", [0, 0, .014], .009, .022, Cd, axis="z", round=.2)], at=[p[0], .0135, p[2]], rotate=[0, round(yaw, 1), 0]))
        bulbs[i % 4].append(grp(f"bulb{i}", [small("g", [(0, 0, .026, .0095), (0, 0, .040, .0135), (0, 0, .054, .009), (0, 0, .066, .0022)], cols[i % 4])], at=[p[0], .0135, p[2]], rotate=[0, round(yaw, 1), 0]))
    return "Christmas lights: coiled green string with red, yellow, green and blue bulbs, unlit", [layer("Plastic_cord", "plastic", cord+socks, rough=.5), layer("Plastic_bulbs", "plastic", sum(bulbs, []), hollow=True, rough=.08)], {"mount": "surface", "setting": ["home"]}


@piece("christmas_stocking")
def christmas_stocking():
    # knitted stocking 47 cm with its loop, back flat against the wall
    Rd, W = "#bf2a2e", "#f1ece0"
    path = [(-.050, .400, 0, .070), (-.048, .250, 0, .067), (-.030, .135, 0, .078), (.040, .090, 0, .074), (.112, .080, 0, .064)]
    def sock(n, c, g=0.0): return grp(n, [spl("leg", [(x, y, z, r+g) for x, y, z, r in path], c), box("flat", [0, .22, 0], [.7, .6, .084+2*g], c, round=.3, mode="intersect", blend=.025)])
    def zone(n, shapes, g=.0022): return grp(n, [sock("skin", W, g), grp("keep", shapes, mode="intersect")])
    mouth = lambda: cyl("mouth", [-.050, .44, 0], .056, .16, Rd, mode="sub")
    red = [grp("red", [sock("s", Rd), cyl("top", [-.050, .50, 0], .2, .16, Rd, mode="sub"), mouth()])]
    zig = [box(f"d{i}", P(-.13+i*.030, .268+(.010 if i % 2 else -.010), 0), [.020, .020, .3], W, rotate=[0, 0, 45]) for i in range(9)]
    zig += [box(f"e{i}", P(-.13+i*.026, .172, 0), [.013, .013, .3], W, rotate=[0, 0, 45]) for i in range(10)]
    white = [zone("toe", [cyl("t", [.160, .070, 0], .072, .3, W, axis="z")]), zone("heel", [cyl("h", [-.098, .068, 0], .064, .3, W, axis="z")]),
             zone("stripe", [box("a", [0, .315, 0], [.5, .018, .3], W), box("b", [0, .221, 0], [.5, .018, .3], W)]), zone("zig", zig)]
    cuff = [grp("cuff", [cyl("band", [0, 0, 0], .5, 1, W), ]) ]
    cuff = [grp("cuff", [S("cylinder", "band", [-.050, .385, 0], [.166, .095, .106], W, round=.35), S("cylinder", "open", [-.050, .42, 0], [.128, .11, .072], W, mode="sub")]
                + [rod(f"rib{i}", [-.050+.0835*sn(a), .345, .053*cs(a)], [-.050+.0835*sn(a), .425, .053*cs(a)], .0062, W, round_=1) for i, a in enumerate(range(0, 360, 20))])]
    loop = [bent("loop", [(-.118, .415, 0), (-.140, .455, 0), (-.128, .487, 0), (-.103, .478, 0), (-.100, .425, 0)], .007, Rd, f=.02)]
    at = [.0, -.012, .058]
    lay = lambda n, s: [grp(n, s, at=at)]
    return "Christmas stocking: red knitted stocking with white ribbed cuff, heel, toe and pattern bands, hanging loop, empty", [layer("Wool_red", "wool", lay("r", red+loop), hollow=True), layer("Wool_white", "wool", lay("w", white+cuff), hollow=True)], {"mount": "wall", "setting": ["home"]}


@piece("christmas_star")
def christmas_star():
    # tree topper, 34 cm high with its ring, eight faceted rays
    Au, Au2 = "#e2b74e", "#c99a34"
    rays = []
    for i in range(8):
        L, w = (.160, .060) if i % 2 == 0 else (.122, .050)
        rays.append(grp(f"ray{i}", [S("polygon", "r", [0, L/2, 0], [w, L, .046 if i % 2 == 0 else .036], Au if i % 2 == 0 else Au2, points=4, cone=.93)], at=[0, .160, 0], rotate=[0, 0, i*45]))
    hang = [torus("ring", [0, .329, 0], .012, .0035, Au, axis="z")]
    return "Christmas star: gold tree topper with eight ridged rays and a hanging ring", [layer("Tin", "tin", rays+hang, finish="gilded", metal=.75, rough=.3)], {"mount": "surface", "setting": ["home"]}


@piece("christmas_wreath")
def christmas_wreath():
    # door wreath 58 cm across, back flat on the wall
    G, G2, G3, Br, Br2, Rd, Rb = "#3c6e38", "#2f5a32", "#4d8244", "#8a5a34", "#6a4226", "#c22c28", "#c8262c"
    C, Rr = (0, .29), .215
    core = [torus("vine", [0, C[1], .045], Rr, .044, G2, axis="z")]
    leaves = []
    for i in range(24):
        a = i*15
        tw = [el("m", (.025, 0, .030), (.130, .034, .026), G, rotate=[0, -10, 0]), el("o", (.015, .040, .010), (.125, .032, .024), G2 if i % 2 else G3, rotate=[0, 0, 36]),
              el("i", (.015, -.036, .012), (.115, .030, .024), G3 if i % 2 else G2, rotate=[0, 0, -36])]
        leaves.append(grp(f"twig{i}", [grp("t", tw, at=[0, Rr, .048], rotate=[0, 0, 0])], at=[0, C[1], 0], rotate=[0, 0, a]))
    def on(a, r=Rr, z=.105): return (r*sn(a), C[1]+r*cs(a), z)
    cones = []
    for i, a in enumerate((62, 108, 222, 262, 305)):
        kids = [lathe("c", [0, 0, 0], [[.012, -.040], [.028, -.026], [.022, -.017], [.032, -.006], [.024, .004], [.028, .014], [.018, .023], [.020, .028], [.006, .040]], Br)]
        cones.append(grp(f"cone{i}", kids, at=P(*on(a, z=.100)), rotate=[0, 0, 30 if i % 2 else -35]))
    berries = []
    for i, a in enumerate((45, 90, 160, 200, 243, 285)):
        x, y, z = on(a, Rr+(.022 if i % 2 else -.022), .108)
        berries += [ball(f"be{i}a", P(x, y, z), .030, Rd), ball(f"be{i}b", P(x+.024, y+.010, z-.008), .026, Rd), ball(f"be{i}c", P(x+.006, y-.024, z-.008), .026, Rd)]
    Y = C[1]+Rr
    bow = [grp("loop", [poly("o", [(0, -.014), (.115, -.052), (.125, .050), (0, .016)], -.018, .018, Rb, soft=.012), poly("h", [(.030, -.012), (.095, -.026), (.098, .026), (.030, .012)], -.05, .05, Rb, mode="sub", blend=.006)], at=[0, Y+.005, .120], mirror="x"),
           grp("tail", [poly("t", [(-.022, -.165), (.022, -.150), (.014, 0), (-.014, 0)], -.008, .008, Rb)], at=[.010, Y, .118], rotate=[0, 0, 24], mirror="x"),
           el("knot", (0, Y+.004, .128), (.052, .046, .040), "#a81e24")]
    return "Christmas wreath: ring of fir twigs with pine cones, red berries and a red bow", [layer("Leaf", "leaf", core+leaves), layer("Wood_cones", "lumber", cones, rough=.85), layer("Fruit_berries", "fruit", berries, rough=.35), layer("Silk", "silk", bow)], {"mount": "wall", "setting": ["home"]}


@piece("christmas_cracker")
def christmas_cracker():
    # 32 cm long, 6 cm thick, lying at a slant
    Rd, Au, In = "#c42b30", "#dcae46", "#f2ece0"
    def L(n, x, prof, c, **k): return lathe(n, [x, .031, 0], prof, c, axis="x", **k)
    mid = [cyl("body", [0, .031, 0], .031, .150, Rd, axis="x", round=.08)]
    ends = []
    for s, x in ((-1, -.132), (1, .132)):
        ends += [grp(f"end{s}", [cyl("tube", [x, .031, 0], .029, .060, Rd, axis="x", round=.06), cyl("bore", [x+s*.02, .031, 0], .0245, .06, In, axis="x", mode="sub")])]
    neck = [cyl("neck", [s*.088, .031, 0], .012, .040, Rd, axis="x") for s in (-1, 1)]
    for s in (-1, 1):
        for x, big in ((s*.078, -s), (s*.099, s)):
            neck.append(L(f"pleat{s}{int(x*1000)}", x, [[.011, -.011], [.029, .011]] if big > 0 else [[.029, -.011], [.011, .011]], Rd))
    gold = [ring_ for s in (-1, 1) for ring_ in (torus(f"rim{s}", [s*.160, .031, 0], .0272, .0030, Au, axis="x"), torus(f"hoop{s}", [s*.116, .031, 0], .0290, .0024, Au, axis="x"), torus(f"mid{s}", [s*.062, .031, 0], .0310, .0022, Au, axis="x"),
                                                     torus(f"tie{s}", [s*.0885, .031, 0], .0128, .0030, Au, axis="x"))]
    gold += [grp(f"fr{s}{i}", [grp("f", [poly("p", [(0, -.004), (.034, -.011), (.030, 0), (.034, .011), (0, .004)] if False else [(0, -.004), (.036, -.010), (.036, .010), (0, .004)], -.0022, .0022, Au)], rotate=[0, 0, 0])], at=[s*.0885, .031, 0], rotate=[a, 0, 90 if s > 0 else 90]) for s in (-1, 1) for i, a in enumerate(())]
    for s in (-1, 1):
        for a in (-35, 35, 145, 215):
            gold.append(grp(f"rib{s}{a}", [box("r", [0, .030, 0], [.009, .046, .0035], Au, rotate=[0, 0, s*-22])], at=[s*.0885, .031, 0], rotate=[a, 0, 0]))
    for a in (0, 70, 180, 290):
        gold.append(grp(f"star{a}", [star5("s", [0, 0, .0308], .022, .010, .0035, Au)], at=[0, .031, 0], rotate=[a-25, 0, 0]))
    turn = lambda n, s: [grp(n, s, rotate=[0, 32, 0])]
    return "Christmas cracker: red paper tube with pinched, frilled necks, gold bands and stars", [layer("Paper_red", "paper", turn("r", mid+ends+neck), hollow=True, rough=.45), layer("Paper_gold", "paper", turn("g", gold), finish="gilded", metal=.6, rough=.35)], {"mount": "surface", "setting": ["home"]}


@piece("sleigh")
def sleigh():
    # one-horse size sleigh 2.1 m long, 1.3 m high, front to +z; drawn as (u forward, y) and turned
    Rd, Rd2, V, G = "#a82a26", "#8c201e", "#b8332e", "#c99c46"
    def side_cut(n, u, y, r): return cyl(n, [u, y, 0], r, 1.6, Rd, axis="z", mode="sub")
    W = .84
    def shape(n, c, g=0.0, w=W):
        return grp(n, [bx("stock", -.74-g, .74+g, .36-g, 1.22+g, -w/2, w/2, c, round=.02),
                       cyl("dip", [.10, 1.40, 0], .66-g, 1.6, c, axis="z", mode="sub"), cyl("frontlow", [.80, 1.33, 0], .40-g, 1.6, c, axis="z", mode="sub"),
                       cyl("toe", [.84, .30, 0], .30-g, 1.6, c, axis="z", mode="sub"), cyl("rear", [-.86, .34, 0], .24-g, 1.6, c, axis="z", mode="sub"),
                       cyl("backtop", [-.30, 1.30, 0], .22-g, 1.6, c, axis="z", mode="sub"), cyl("backrear", [-.90, .86, 0], .19-g, 1.6, c, axis="z", mode="sub")])
    body = [grp("hull", [shape("out", Rd), bx("cab", -.64, .46, .43, 1.6, -.375, .375, Rd2, mode="sub"), bx("dash", .46, .64, .72, 1.6, -.375, .375, Rd2, mode="sub")]),
            rod("frontroll", [.52, .98, -.45], [.52, .98, .45], .085, Rd, round_=.3), rod("backroll", [-.69, 1.14, -.44], [-.69, 1.14, .44], .060, Rd, round_=.3)]
    seat = [bx("base", -.62, -.12, .42, .62, -.372, .372, V, round=.15), bx("cush", -.62, -.10, .61, .72, -.36, .36, V, round=.45)]
    seat += [grp("back", [bx("pad", -.04, .08, 0, .46, -.355, .355, V, round=.4)] + [bx(f"tuft{i}", .055, .11, .0, .5, z-.008, z+.008, V, mode="sub", blend=.02) for i, z in enumerate((-.21, -.07, .07, .21))], at=[-.64, .68, 0], rotate=[0, 0, 6])]
    edge = [(-.69, 1.19), (-.55, 1.17), (-.46, 1.02), (-.36, .90), (-.20, .80), (0, .745), (.20, .75), (.34, .79), (.44, .88), (.50, 1.00), (.53, 1.065)]
    trim = [bent("top", [(u, y, z) for u, y in edge], .022, G) for z in (-.405, .405)]
    low = [(-.69, 1.19), (-.74, 1.06), (-.72, .84), (-.74, .60), (-.64, .46), (-.54, .365), (0, .36), (.40, .36), (.56, .42), (.62, .60), (.62, .82), (.54, .92)]
    trim += [bent(f"low{int(z*10)}", [(u, y, z) for u, y in low], .022, G) for z in (-.405, .405)]
    trim += [ball(f"cap{int(z*10)}{int(u*10)}", [u, y, z], d, G) for u, y, d in ((.52, .98, .11), (-.69, 1.14, .09)) for z in (-.455, .455)]
    run_ = [(.70, .38), (.76, .34), (.82, .38), (.81, .45), (.73, .48), (.64, .42), (.64, .28), (.74, .14), (.88, .14), (.98, .24), (.99, .40), (.92, .52), (.80, .55)]
    run_ = [(.74, .46), (.82, .42), (.85, .49), (.80, .56), (.90, .58), (1.00, .48), (1.00, .30), (.90, .14), (.70, .045), (.30, .035), (-.60, .035), (-.82, .07), (-.92, .18), (-.86, .27), (-.78, .22)]
    runners = [bent(f"runner{int(z*10)}", [(u, y, z) for u, y in run_], .030, G, f=.08) for z in (-.38, .38)]
    runners += [bent(f"strut{int(z*10)}{i}", [(a, .04, z), (a+.02, .20, z), (b, .40, z)], .026, G) for z in (-.38, .38) for i, (a, b) in enumerate(((-.54, -.46), (-.05, -.05), (.44, .34)))]
    runners += [rod(f"cross{i}", [u, .22, -.38], [u, .22, .38], .022, G) for i, u in enumerate((-.52, .46))]
    turn = lambda n, s: [grp(n, s, rotate=[0, -90, 0], at=[0, -.005, -.04])]
    return "Sleigh: red carved sleigh with a high tufted seat, curled front, gold trim and curled runners, empty", [layer("Wood", "lumber", turn("b", body), hollow=True, finish="varnished", rough=.3), layer("Velvet", "velvet", turn("s", seat), hollow=True), layer("Brass", "brass", turn("t", trim+runners), finish="polished")], {"setting": ["winter", "outdoors"]}


@piece("reindeer_with_red_nose")
def reindeer():
    # young reindeer figure, 55 cm at the shoulder, about 1.15 m to the antler tips
    C, D, W, H, Au = "#c07c44", "#8a5430", "#f2e6d0", "#3a2a22", "#7a4c2c"
    b = hbody(H=.56, L=.50, belly=.31, r=.135, t=.070, c=C, hoof=dict(r=.040, h=.055, horn=H, cloven=True), step=.07)
    neck = [spl("neck", [(0, .47, .15, .098), (0, .62, .23, .070), (0, .74, .27, .062)], C, .045)]
    h = Head(C)
    h.mass(el("skull", (0, .02, .25), (.66, .62, .62), C), spl("snout", [(0, -.07, .38, .21), (0, -.10, .66, .165), (0, -.10, .84, .135)], C, .10), el("cheek", (.13, -.10, .36), (.34, .34, .40), C, blend=.08, mirror="x"))
    h.mass(patches("muzzle_w", h.coat[:], [el("m", (0, -.20, .78), (.46, .26, .48), W)], W, .010, blend=0))
    h.mass(patches("eyering", h.coat[:], [el("r", (.22, .08, .50), (.20, .28, .24), W)], W, .006, blend=0))
    h.line("mouth", [(.93, -.17), (.86, -.195), (.76, -.19), (.68, -.165)], .020, "#6a3a2a", deep=.016)
    h.eye((.175, .05, .50), 42, .115, .112, -4, sink=.10, iris="#4a2410", el=4, brow=.45, white="#f6f2e8", iris_r=.82)
    h.ear((.27, .17, .12), (0, 30, -68), .46, .24, inner="#e8b8a4")
    hd = h.place((0, .815, .185), (12, 0, 0), .345)
    nose = [el("nose", (0, .781, .495), (.100, .085, .080), "#dc241e")]
    def ant(n, pts): return spl(n, pts, Au, .012, mirror="x")
    antl = [ant("beam", [(.045, .880, .235, .022), (.085, .980, .200, .019), (.150, 1.050, .185, .016), (.170, 1.140, .200, .014)]),
            ant("brow", [(.064, .935, .218, .017), (.052, .985, .270, .013), (.060, 1.030, .292, .012)]),
            ant("tine", [(.100, 1.000, .196, .016), (.090, 1.070, .170, .013), (.088, 1.125, .172, .012)]),
            ant("fork", [(.150, 1.050, .186, .015), (.215, 1.075, .190, .012), (.245, 1.120, .195, .011)])]
    under = [*b.coat, *neck]
    chest = patches("chest", under, [patch("bib", (0, .46, .27), (.20, .30, .18)), patch("under", (0, .29, 0), (.20, .14, .42)), patch("rump", (0, .52, -.28), (.19, .20, .14))], W, .007, blend=.02)
    spots = patches("spots", under, [patch(f"sp{i}", (s*.135, y, z), (.12, d, d), ) for i, (s, y, z, d) in enumerate(((1, .52, -.03, .042), (1, .49, -.13, .034), (1, .545, -.17, .032), (1, .46, -.01, .028), (-1, .52, -.05, .042), (-1, .48, -.15, .034), (-1, .545, -.13, .03)))], W, .007, blend=0, only=("barrel", "hl_thigh", "hr_thigh", "topline"))
    tail = [spl("tail", [(0, .52, -.24, .045), (0, .60, -.31, .035), (0, .65, -.31, .016)], C, .02), spl("tail_w", [(0, .535, -.285, .028), (0, .60, -.335, .024), (0, .65, -.325, .012)], W, .006)]
    coat = [x for x in under if not x["name"].endswith(("_sinew", "_tendon"))] + hd["coat"] + [chest, spots] + tail
    ls = [("Plastic", "plastic", coat, .45, True), ("Plastic_nose", "plastic", nose, .08, False), ("Plastic_antlers", "plastic", antl, .6, False), ("Plastic_hooves", "plastic", b.horn+hd["horn"], .3, False), ("Plastic_eyes", "plastic", hd["eyes"], .1, False)]
    ls = [l for l in ls if l[2]]
    lo, hi = zip(*[bounds(l[2]) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0); off = A([0, -lo[1], -(lo[2]+hi[2])/2])
    out = [layer(n, m, [grp(n, s, at=R(off))], rough=r, hollow=hl, finish="painted") for n, m, s, r, hl in ls]
    return "Reindeer with a red nose: friendly toy figure of a young reindeer with big eyes, small antlers, pale bib and spots, upturned tail", out, {"depicts": "reindeer", "setting": ["home", "winter"], "sockets": {"head": {"takes": "head", "at": R(A((0, .86, .24))+off), "size": .23}}}


@piece("nutcracker_soldier")
def nutcracker():
    # painted wooden figure 41 cm
    Rd, K, W, Au, Sk, Pk, E = "#b92a26", "#24222a", "#f0ebe0", "#d8a93c", "#e6bd98", "#d8907c", "#1d1a1a"
    stand = [lathe("base", [0, 0, 0], [[.068, 0], [.070, .004], [.070, .022], [.064, .027]], Rd)]
    legs = [bx("boot", .006, .040, .025, .105, -.018, .018, K, round=.3, mirror="x"), bx("foot", .006, .040, .025, .048, -.012, .040, K, round=.4, mirror="x"),
            ring("boottop", .097, .108, .0195, .0, Au) if False else bx("boottop", .005, .041, .098, .107, -.0195, .0195, Au, round=.2, mirror="x"),
            bx("trouser", .006, .038, .105, .170, -.017, .017, W, round=.3, mirror="x")]
    coat = [lathe("coat", [0, 0, 0], [[.046, .163], [.047, .175], [.040, .195], [.047, .238], [.042, .250], [.020, .256]], Rd),
            grp("skirt_slit", [bx("s", -.003, .003, .150, .186, .0, .07, Rd)], mode="sub"),
            rod("arm", [.053, .238, 0], [.062, .158, .004], .0135, Rd, round_=.5, mirror="x"), ball("shoulder", [.050, .236, 0], .032, Rd, mirror="x"),
            bx("collar", -.022, .022, .250, .262, -.020, .024, K, round=.2)]
    belt = [ring("belt", .186, .199, .0450, .034, K)]
    trim = [bx("buckle", -.011, .011, .184, .201, .040, .048, Au, round=.2), ring("hem", .162, .170, .0485, .040, Au),
            cyl("epaulet", [.054, .249, 0], .021, .009, Au, round=.3, mirror="x"), cyl("cuff", [.0613, .166, .0035], .0155, .012, Au, round=.2, mirror="x")]
    for y, w, z in ((.208, .022, .0425), (.222, .027, .0455), (.236, .031, .0468)):
        trim += [rod(f"braid{int(y*1000)}", [-w, y+.002, z-.004], [w, y+.002, z-.004], .0030, Au, round_=1), ball(f"btn{int(y*1000)}", [.0125, y+.002, z-.001], .009, Au, mirror="x")]
    hands = [ball("hand", [.063, .147, .005], .025, Sk, mirror="x")]
    head = [grp("head", [cyl("block", [0, .286, 0], .033, .064, Sk, round=.25), bx("mouthroom", -.019, .019, .240, .271, .014, .06, Sk, mode="sub")]),
            lathe("nose", [0, .281, .034], [[.0075, -.009], [.0045, .006], [.002, .012]], Pk), ball("cheek", [.020, .277, .0265], [.014, .012, .008], Pk, mirror="x")]
    face = [ball("eyewhite", [.0125, .295, .0305], [.015, .013, .007], W, mirror="x"), ball("pupil", [.012, .295, .0340], .0068, E, mirror="x"),
            rod("brow", [.005, .3050, .0325], [.021, .3062, .0285], .0028, E, round_=1, mirror="x"),
            spl("moustache", [(.002, .2720, .0365, .0045), (.014, .2700, .0350, .0042), (.024, .2735, .0300, .0022)], E, mirror="x") if False else small("moustache", [(.002, .2720, .0368, .0045), (.014, .2695, .0352, .0042), (.025, .2740, .0300, .0020)], E, mirror="x")]
    jaw = [bx("jaw", -.0175, .0175, .244, .266, .012, .031, Sk, round=.12), bx("lip", -.011, .011, .262, .267, .029, .0325, "#a8382e")]
    teeth = [bx("teeth", -.011, .011, .2655, .2705, .020, .030, W)]
    hair = [ball("side", [.032, .278, -.004], [.022, .062, .040], W, mirror="x", blend=.006), ball("back", [0, .278, -.026], [.062, .068, .032], W, blend=.01)]
    beard = [small("beard", [(0, .256, .033, .0130), (0, .236, .044, .0115), (0, .214, .048, .0040)], W)]
    hat = [lathe("shako", [0, 0, 0], [[.0345, .311], [.0355, .316], [.039, .372], [.037, .378]], K), ball("visor", [0, .314, .026], [.052, .008, .036], K)]
    hattrim = [ring("hatband", .318, .327, .0378, .030, Au), ring("hattop", .366, .374, .0405, .030, Au), ball("badge", [0, .346, .037], [.020, .028, .008], Au), cyl("stud", [0, .382, 0], .006, .010, Au), ball("knob", [0, .393, 0], .017, Au)]
    return "Nutcracker soldier: painted wooden figure in a red braided coat and tall black shako, white beard and hinged jaw, on a round red base", [
        layer("Wood", "lumber", stand+legs+coat+belt+trim+hands+head+face+teeth+hat+hattrim, finish="painted", rough=.35), layer("Wood_jaw", "lumber", jaw, finish="painted", rough=.35),
        layer("Wool", "wool", hair), layer("Wool_beard", "wool", beard)], {"mount": "surface", "setting": ["home"], "parts": {"jaw": part(["Wood_jaw", "Wool_beard"], "slide", [0, .26, .025], [0, -1, 0])},
        "sockets": {"head": {"takes": "head", "at": [0, .308, 0], "size": .068}}}


import numpy as np
run(__file__)
