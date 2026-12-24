"""Greek props, batch gr_p1: painted vessels, bronzes, lamps, marble mortar and pestle.
Usage: python tools/designs/gr_p1.py [name ...]   writes greek/props/.../candidates/c01.json"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, ball, grp, rad, L, almond
from ro_p1 import smooth, turned, body, bore, torus, spline, strap, T
import classical_kit as K

CLAY, CLAY_D, BLACK, BLACK_D, WHITE = "#c26a3a", "#96502f", "#343438", "#242427", "#e8dfc6"
BRONZE, BRONZE_L, BRONZE_D, IRON = "#85703f", "#a68c50", "#5e4f2e", "#4c5055"
MARBLE, MARBLE_D, ALAB, ALAB_D, ROPE, LEATHER = "#e2ddd1", "#c2bcae", "#dcc7a0", "#bda57e", "#8a5a34", "#7a4527"
GLOSS = .25

D = {}
def design(path):
    def reg(f):
        D[path.split("/")[1]] = (path, f); return f
    return reg


def tags(is_, aka, layers, mount="surface", setting=("home",), **k):
    return T(is_, aka, layers, mount, setting, style=["classical"], **k)


def clay(*finish, **k):
    return {"material": "terracotta", "finish": list(finish or ("painted", "glazed")), "hollow": True, **k}


def ringof(n, shapes, count, turn=0, **k):
    """shapes drawn once at the front (+z), repeated count times round the y axis."""
    g = grp(n, shapes, repeat=rad(count, 0), **k)
    return grp(n + "_turn", [g], rotate=[0, turn, 0], **{x: g.pop(x) for x in ("mode", "blend") if x in g}) if turn else g


def band(n, f, y0, y1, c, motif, count, grow=.004, turn=0, rails=True):
    """Painted band as raised relief: a shell of the body clipped to a motif repeated round it, so it closes on every side."""
    ym, h = (y0+y1)/2, y1-y0
    R = max(f(ym), 0.01)
    keep = [ringof("motif", motif(2*math.pi*R/count, ym, h, R), count, turn)]
    if rails:
        for y in (y0-h*.16, y1+h*.16):
            keep.append(cyl(f"rail{len(keep)}", [0, y, 0], max(f(y), R)+.05, h*.13, c))
    return grp(n, [body("shell", f, c, grow=grow, N=22), grp("keep", keep, mode="intersect")])


def meander(c):
    def m(p, ym, h, R):
        s = h*.17; d = R*.6
        bar = lambda n, x0, x1, a, b: box(n, [(x0+x1)/2*p, ym+(a+b)/2*h, R], [(x1-x0)*p+s, (b-a)*h+s, d], c)
        return [bar("up", -.38, -.38, -.42, .42), bar("top", -.38, .30, .42, .42), bar("down", .30, .30, -.14, .42),
                bar("in", -.06, .30, -.14, -.14), bar("hook", -.06, -.06, -.14, .14), bar("foot", -.38, .62, -.42, -.42)]
    return m


def tongues(c):
    return lambda p, ym, h, R: [box("tongue", [0, ym, R], [p*.52, h, R*.6], c, round=.3)]


def zigzag(c):
    def m(p, ym, h, R):
        length, a = math.hypot(p/2, h*.8), math.degrees(math.atan2(h*.8, p/2))
        return [box("rise", [-p/4, ym, R], [length+h*.12, h*.2, R*.6], c, rotate=[0, 0, a]),
                box("fall", [p/4, ym, R], [length+h*.12, h*.2, R*.6], c, rotate=[0, 0, -a])]
    return m


def laurel(c):
    """Pairs of pointed leaves along a stem."""
    def m(p, ym, h, R):
        a, b = h*.17, min(h*.52, p*.55)
        return [box("stem", [0, ym, R], [p*1.1, h*.09, R*.6], c),
                almond("up", [0, ym+h*.24, R], a, b, R*.6, c, rotate=[0, 0, -62]),
                almond("low", [0, ym-h*.24, R], a, b, R*.6, c, rotate=[0, 0, -118])]
    return m


def upright(c):
    """Standing leaves with a bud between."""
    def m(p, ym, h, R):
        return [almond("leaf", [0, ym, R], p*.27, h*.5, R*.6, c), cyl("bud", [p/2, ym-h*.26, R], h*.11, R*.6, c, axis="z")]
    return m


def loop_h(n, rx, y, w, out, up, r, c, blend=.012, **k):
    """Side handle: a level loop from two roots at (rx, y, +-w), bowing out and up. Mirrored to both sides."""
    half = [(rx-r*.6, y-r*.3, w, r*1.15), (rx+out*.55, y+up*.35, w*.98, r), (rx+out*.93, y+up*.85, w*.62, r), (rx+out, y+up, 0, r)]
    pts = half + [(x, yy, -z, q) for x, yy, z, q in half[-2::-1]]
    return grp(n, [spline("loop", pts, c)], blend=blend, mirror="x", **k)


def handle(n, pts, r, c, blend=.012, plane="x", **k):
    """One strap handle: two strands side by side. pts (u, y[, r]) with u along +x, or along -z (plane='z')."""
    def at(u, y, off, q):
        return (u, y, off, q) if plane == "x" else (off, y, -u, q)
    return grp(n, [spline(s, [at(p[0], p[1], o, p[2] if len(p) > 2 else r) for p in pts], c, blend=b) for s, o, b in (("a", r*.65, 0), ("b", -r*.65, r*.8))], blend=blend, **k)


def foot(c, R, h, stem, top, n="Foot"):
    """Stepped echinus foot: a flat disc, a swelling shoulder, a stem."""
    f = smooth([(R*.99, 0), (R, h*.2), (R*.85, h*.38), (stem*1.25, h*.62), (stem, h*.80), (top, h)])
    return body(n, f, c, N=18)


def one(about, tg, layers):
    return about, tg, layers


# ---------------------------------------------------------------- painted pottery
@design("ceramics/krater_calyx")
def krater_calyx():
    f = smooth([(.055, .10), (.112, .122), (.146, .158), (.147, .198), (.146, .25), (.155, .32), (.175, .39), (.196, .435), (.212, .458)])
    sh = [body("Body", f, BLACK, N=22), foot(BLACK, .118, .105, .038, .07) | {"blend": .012},
          torus("foot_edge", [0, .008, 0], .114, .0075, CLAY), torus("collar", [0, .098, 0], .05, .012, CLAY, blend=.004),
          loop_h("Handles", f(.178), .178, .07, .058, .062, .0145, BLACK),
          band("Laurel", f, .378, .418, CLAY, laurel(CLAY), 20),
          band("Leaves", f, .207, .258, CLAY, upright(CLAY), 16),
          torus("Lip", [0, .458, 0], .208, .011, BLACK, blend=.006), torus("lip_line", [0, .469, 0], .207, .005, CLAY),
          bore("Inside", f, .016, .14, BLACK_D, N=22)]
    return one("Mass: turned flaring calyx on a moulded foot. Cut: the hollow. Added: two upturned loop handles low on the bowl, a laurel band and a band of standing leaves repeated round the wall, clay edges on lip and foot.",
               tags("krater", ["mixing bowl", "wine bowl", "vase", "crater"], {"Terracotta": clay()}, setting=("home", "palace"), sockets={"wine": {"for": "wine", "at": [0, .41, 0], "size": .34}}),
               [L("Terracotta", sh, GLOSS)])


def hydria_parts(c, dark):
    f = smooth([(.072, .03), (.095, .062), (.134, .13), (.163, .22), (.165, .265), (.14, .315), (.092, .348), (.064, .375), (.060, .405), (.068, .425), (.082, .44)])
    return f, [body("Body", f, c, N=22), foot(c, .095, .042, .062, .072) | {"blend": .006}]


@design("ceramics/hydria")
def hydria():
    f, sh = hydria_parts(c=BLACK, dark=BLACK_D)
    sh += [torus("foot_edge", [0, .007, 0], .092, .007, CLAY),
           loop_h("Side_handles", f(.255), .255, .05, .052, .028, .0135, BLACK),
           handle("Back_handle", [(.066, .428), (.108, .452), (.142, .415), (.152, .345), (f(.29)-.008, .29, .017)], .012, BLACK, plane="z"),
           band("Tongues", f, .308, .338, CLAY, tongues(CLAY), 34),
           band("Meander", f, .13, .175, CLAY, meander(CLAY), 14),
           torus("Lip", [0, .44, 0], .082, .014, CLAY, blend=.006),
           bore("Inside", f, .014, .06, BLACK_D, N=22)]
    return one("Mass: turned egg-shaped body with neck on a low foot. Cut: the hollow. Added: two level side handles, one upright back handle, tongue pattern on the shoulder, a meander round the belly, a clay lip.",
               tags("hydria", ["water jar", "jar", "vase", "urn"], {"Terracotta": clay()}, setting=("home", "kitchen"), sockets={"water": {"for": "water", "at": [0, .37, 0], "size": .09}}),
               [L("Terracotta", sh, GLOSS)])


@design("ceramics/oinochoe")
def oinochoe():
    f = smooth([(.055, .012), (.080, .040), (.098, .095), (.092, .14), (.064, .172), (.036, .195), (.030, .218), (.035, .245), (.050, .268)])
    pinch = grp("Pinch", [cyl("p", [-.040, .275, .050], .024, .09, BLACK)], mode="sub", blend=.014, mirror="z")
    sh = [body("Body", f, BLACK, N=22), foot(BLACK, .066, .024, .05, .054) | {"blend": .004}, torus("foot_edge", [0, .006, 0], .063, .006, CLAY),
          spline("Spout", [(-.030, .250, 0, .017), (-.056, .272, 0, .014), (-.082, .284, 0, .010)], BLACK, blend=.02),
          handle("Handle", [(.044, .262), (.064, .308), (.100, .318), (.122, .28), (.118, .215), (.100, .158), (f(.135)-.01, .132, .015)], .0105, BLACK),
          band("Tongues", f, .146, .168, CLAY, tongues(CLAY), 30),
          band("Meander", f, .074, .108, CLAY, meander(CLAY), 12),
          pinch,
          bore("Inside", f, .009, .03, BLACK_D, N=22),
          spline("Channel", [(-.01, .270, 0, .020), (-.052, .284, 0, .011), (-.10, .296, 0, .010)], BLACK_D, mode="sub", blend=.008)]
    return one("Mass: turned round jug with a narrow neck. Cut: the hollow; the lip pinched in at both sides to a trefoil with a pouring channel. Added: tall strap handle above the lip, tongue and meander bands.",
               tags("jug", ["wine jug", "pitcher", "ewer", "oinochoe"], {"Terracotta": clay()}, setting=("home", "tavern"), sockets={"wine": {"for": "wine", "at": [0, .185, 0], "size": .05}}),
               [L("Terracotta", sh, GLOSS)])


@design("ceramics/lekythos")
def lekythos():
    f = smooth([(.043, .022), (.050, .045), (.060, .10), (.0665, .17), (.0665, .205), (.060, .222)])
    sh_f = smooth([(.060, .218), (.048, .233), (.028, .246), (.019, .262)])
    mouth = smooth([(.018, .288), (.023, .305), (.035, .322), (.045, .342)])
    sh = [body("Body", f, WHITE, N=18), body("Shoulder", sh_f, CLAY, N=12, blend=.003),
          foot(BLACK, .048, .028, .034, .045),
          cyl("Neck", [0, .278, 0], .019, .056, CLAY, blend=.006),
          body("Mouth", mouth, BLACK, N=10, blend=.003),
          band("Meander", f, .172, .204, BLACK, meander(BLACK), 11, grow=.003),
          torus("low_line", [0, .066, 0], f(.066)+.001, .0035, BLACK),
          torus("low_line2", [0, .079, 0], f(.079)+.001, .0035, BLACK),
          handle("Handle", [(.012, .292), (.040, .302), (.060, .285), (.064, .25), (.048, .222, .012)], .0085, BLACK, blend=.006),
          cyl("bore_mouth", [0, .36, 0], .030, .06, BLACK_D, mode="sub", round=.3),
          cyl("bore", [0, .28, 0], .010, .14, BLACK_D, mode="sub"),
          ball("belly_hollow", [0, .14, 0], [.108, .16, .108], BLACK_D, mode="sub")]
    return one("Mass: slim white cylinder body, flat clay shoulder, thin neck, black cup mouth and foot. Cut: the hollow and neck bore. Added: strap handle, a black meander under the shoulder, two lines low down.",
               tags("lekythos", ["oil flask", "flask", "bottle", "vase", "oil jar"], {"Terracotta": clay()}, setting=("home", "graveyard", "bath"), contents=["oil"]),
               [L("Terracotta", sh, .3)])


@design("ceramics/krater_volute")
def krater_volute():
    f = smooth([(.062, .075), (.118, .115), (.166, .19), (.188, .28), (.180, .345), (.140, .392), (.118, .435), (.118, .48), (.132, .515), (.162, .545)])
    vol = K.scroll("v", .20, .13, CLAY, turns=2.0, eye=.2, rim=.13, lead=((.21, -.10), (.20, .10), (.12, .19)), hand=-1)
    sh = [body("Body", f, CLAY, N=22), foot(CLAY, .112, .082, .045, .07) | {"blend": .012}, torus("foot_line", [0, .01, 0], .108, .008, BLACK),
          torus("collar", [0, .077, 0], .060, .012, CLAY, blend=.004),
          grp("Volutes", [grp("scroll", [vol], at=[.196, .565, 0], size=.3)], mirror="x"),
          handle("Stems", [(f(.33)-.012, .325, .022), (.196, .375), (.232, .45), (.246, .525), (.246, .565)], .014, CLAY, mirror="x"),
          band("Neck_leaves", f, .45, .495, BLACK, upright(BLACK), 16, grow=.003),
          band("Garland", f, .262, .312, BLACK, laurel(BLACK), 16, grow=.003),
          band("Low", f, .158, .182, BLACK, zigzag(BLACK), 20, grow=.003),
          torus("Lip", [0, .545, 0], .160, .015, CLAY, blend=.008), torus("lip_line", [0, .56, 0], .159, .005, BLACK),
          bore("Inside", f, .018, .12, CLAY_D, N=22)]
    return one("Mass: turned krater with a tall neck on a foot. Cut: the hollow. Added: two tall handles ending in wound scrolls above the rim, leaf, garland and zigzag bands in black.",
               tags("krater", ["volute krater", "vase", "mixing bowl", "wine bowl", "urn"], {"Terracotta": clay("painted")}, setting=("palace", "shrine"),
                    sockets={"wine": {"for": "wine", "at": [0, .49, 0], "size": .22}}),
               [L("Terracotta", sh, .4)])


@design("tableware/kylix")
def kylix():
    f = smooth([(.022, .068), (.072, .078), (.112, .096), (.136, .117), (.148, .142)])
    t = .010

    def eye(x):
        y = .112; e = .002
        tilt = math.degrees(math.atan((f(y+e)-f(y-e))/(2*e)))
        parts = [almond("outline", [0, 0, 0], .019, .034, .07, CLAY, rotate=[0, 0, 90]), almond("white", [0, 0, 0], .011, .025, .08, BLACK, mode="sub", rotate=[0, 0, 90]),
                 cyl("iris", [0, 0, 0], .0105, .07, CLAY, axis="z"), cyl("pupil", [0, 0, 0], .0045, .08, BLACK, axis="z", mode="sub")]
        return grp("eye", [grp("flat", parts, at=[0, y, f(y)], rotate=[tilt, 0, 0])], rotate=[0, math.degrees(x/f(y)), 0])

    def brow(x):
        y = .131
        return grp("brow", [box("b", [0, y, f(y)], [.05, .0065, .05], CLAY)], rotate=[0, math.degrees(x/f(.112)), 0])

    pairs = [grp(f"side{a}", [eye(-.048), eye(.048), brow(-.048), brow(.048), grp("nose", [box("n", [0, .106, f(.106)], [.008, .03, .05], CLAY, round=.6)])], rotate=[0, a, 0]) for a in (0, 180)]
    sh = [body("Bowl", f, BLACK, N=22),
          foot(BLACK, .074, .074, .0165, .026) | {"blend": .008}, torus("foot_edge", [0, .0065, 0], .071, .0065, CLAY),
          loop_h("Handles", f(.122), .122, .052, .062, .020, .0105, BLACK, blend=.008),
          grp("Eyes", [body("shell", f, CLAY, grow=.003, N=22), grp("keep", pairs, mode="intersect")]),
          torus("Lip", [0, .141, 0], .146, .0065, CLAY, blend=.003),
          bore("Inside", f, t, .079, BLACK_D, N=22)]
    # tondo: a clay ring lying on the curved floor
    ys = [.079+i*.0005 for i in range(100)]
    y = next(y for y in ys if f(y)-t*1.25 >= .058)
    sh += [torus("tondo", [0, y, 0], .055, .0055, CLAY), torus("tondo_in", [0, .08, 0], .024, .0045, CLAY)]
    return one("Mass: wide shallow bowl on a thin stem and disc foot. Cut: the hollow. Added: two level loop handles, a pair of big eyes with brows and nose on each face of the outside, rings in the floor, clay lip and foot edge.",
               tags("kylix", ["cup", "wine cup", "drinking cup", "bowl"], {"Terracotta": clay()}, setting=("home", "tavern"), sockets={"wine": {"for": "wine", "at": [0, .128, 0], "size": .25}}),
               [L("Terracotta", sh, GLOSS)])


@design("tableware/skyphos")
def skyphos():
    f = smooth([(.078, .018), (.090, .04), (.110, .085), (.126, .14), (.130, .185), (.134, .215), (.142, .232)])

    def owl(p, _=None):
        R = f(.12); c = CLAY; d = .09
        disc = lambda n, x, y, w, h, col=c, **k: {**cyl(n, [x, y, R], .5, d, col, axis="z", **k), "size": [w, d, h]}
        return [disc("body", 0, .095, .082, .10), disc("head", 0, .158, .096, .066),
                almond("ear", [.033, .190, R], .010, .024, d, c, rotate=[0, 0, -28], mirror="x"),
                box("tail", [0, .045, R], [.03, .035, d], c),
                grp("eyes", [cyl("socket", [.023, .160, R], .022, d+.01, BLACK, axis="z")], mode="sub", mirror="x"),
                cyl("iris", [.023, .160, R], .0155, d, c, axis="z", mirror="x"),
                cyl("pupil", [.023, .160, R], .007, d+.02, BLACK, axis="z", mode="sub", mirror="x"),
                almond("beak", [0, .140, R], .007, .016, d+.02, BLACK, mode="sub"),
                grp("wing", [almond("w", [.022, .090, R], .009, .042, d+.02, BLACK, rotate=[0, 0, -14])], mode="sub", mirror="x"),
                box("legs", [.018, .037, R], [.010, .022, d], c, mirror="x")]

    def sprig(x):
        R = f(.12); d = .09
        leaves = [almond(f"l{i}{s}", [s*.022, y+.016, R], .0085, .027, d, CLAY, rotate=[0, 0, -s*48]) for i, y in enumerate((.055, .095, .135)) for s in (-1, 1)]
        stem = box("stem", [0, .115, R], [.0085, .16, d], CLAY)
        return grp(f"sprig{x}", [stem, *leaves, almond("tip", [0, .208, R], .008, .024, d, CLAY)], rotate=[0, x, 0])

    faces = [grp(f"face{a}", [grp("owl", owl(0)), sprig(-47), sprig(47)], rotate=[0, a, 0]) for a in (0, 180)]
    sh = [body("Body", f, BLACK, N=22), foot(BLACK, .090, .028, .076, .078) | {"blend": .006}, torus("foot_edge", [0, .008, 0], .087, .008, CLAY),
          loop_h("Handles", f(.205), .205, .046, .064, .006, .0135, BLACK),
          grp("Paint", [body("shell", f, CLAY, grow=.004, N=22), grp("keep", faces, mode="intersect")]),
          torus("Lip", [0, .231, 0], .136, .0085, BLACK, blend=.004), torus("lip_line", [0, .239, 0], .1355, .004, CLAY),
          bore("Inside", f, .013, .04, BLACK_D, N=22)]
    return one("Mass: deep turned cup with a flaring lip on a ring foot. Cut: the hollow. Added: two level handles under the rim; on each face an owl between two olive sprigs.",
               tags("skyphos", ["cup", "drinking cup", "wine cup", "owl cup", "mug"], {"Terracotta": clay()}, setting=("home", "tavern"), scale=2,
                    sockets={"wine": {"for": "wine", "at": [0, .20, 0], "size": .24}}),
               [L("Terracotta", sh, GLOSS)])


@design("tableware/kantharos")
def kantharos():
    f = smooth([(.040, .130), (.096, .150), (.113, .185), (.112, .235), (.113, .285), (.125, .335), (.142, .37)])
    sh = [body("Bowl", f, BLACK, N=22), foot(BLACK, .095, .14, .027, .05) | {"blend": .012},
          torus("foot_edge", [0, .009, 0], .091, .009, CLAY), torus("knot", [0, .10, 0], .030, .009, CLAY, blend=.003),
          handle("Handles", [(.130, .355), (.150, .440), (.190, .488), (.230, .462), (.235, .38), (.200, .28), (.140, .205), (.095, .165, .017)], .0115, BLACK, mirror="x"),
          band("Lower", f, .182, .212, CLAY, tongues(CLAY), 30),
          band("Upper", f, .298, .326, CLAY, laurel(CLAY), 18),
          torus("Lip", [0, .368, 0], .139, .0075, BLACK, blend=.004), torus("lip_line", [0, .375, 0], .1385, .004, CLAY),
          bore("Inside", f, .012, .155, BLACK_D, N=22)]
    return one("Mass: deep turned cup on a tall stem. Cut: the hollow. Added: two strap handles looping high over the rim down to the bowl's foot, a clay laurel line and tongues, clay edges.",
               tags("kantharos", ["cup", "goblet", "chalice", "wine cup"], {"Terracotta": clay()}, setting=("shrine", "home"), scale=2,
                    sockets={"wine": {"for": "wine", "at": [0, .34, 0], "size": .23}}),
               [L("Terracotta", sh, GLOSS)])


@design("containers/pyxis")
def pyxis():
    R, H = .158, .175
    f = smooth([(R, 0), (R, H)])
    wall = [cyl("Drum", [0, H/2, 0], R, H, CLAY),
            torus("Base", [0, .016, 0], R+.002, .016, CLAY, blend=.004), torus("base_line", [0, .038, 0], R+.001, .006, CLAY),
            torus("top_bead", [0, H-.024, 0], R+.001, .008, CLAY),
            band("Zigzag", f, .062, .122, BLACK, zigzag(BLACK), 16, grow=.004),
            cyl("Inside", [0, H/2+.03, 0], R-.018, H, CLAY_D, mode="sub", round=.08)]
    top = H+.034
    n = 20; p = 2*math.pi*.108/n
    a = math.degrees(math.atan2(.032, p/2)); ln = math.hypot(p/2, .032)+.006
    zz = ringof("zz", [box("rise", [-p/4, top, .112], [ln, .008, .0085], BLACK, rotate=[0, -a, 0]), box("fall", [p/4, top, .112], [ln, .008, .0085], BLACK, rotate=[0, a, 0])], n)
    lid = [cyl("disc", [0, H+.017, 0], R+.008, .034, CLAY, round=.25), cyl("seat", [0, H-.008, 0], R-.022, .024, CLAY_D),
           zz, torus("ring_out", [0, top, 0], .140, .0048, BLACK), torus("ring_in", [0, top, 0], .085, .0048, BLACK),
           turned("Knob", [(.052, top-.004), (.040, top+.008), (.018, top+.018), (.016, top+.030), (.031, top+.043), (.033, top+.055), (.022, top+.066), (0, top+.071)], CLAY, blend=.004)]
    return one("Mass: drum box and a flat loose lid with a turned knob. Cut: the hollow under the lid. Added: moulded base and bead, a black zigzag round the wall and another round the lid.",
               tags("pyxis", ["box", "round box", "jewellery box", "trinket box", "lidded jar"], {"Terracotta": clay("painted"), "Terracotta_lid": {"material": "terracotta", "finish": ["painted"]}},
                    scale=2, parts={"lid": {"layers": ["Terracotta_lid"], "joint": "loose"}}),
               [L("Terracotta", wall, .45), L("Terracotta_lid", lid, .45)])


@design("containers/flask_pilgrim")
def flask_pilgrim():
    neck = smooth([(.040, .205), (.029, .232), (.028, .268), (.033, .285)])
    globe = smooth([(.046, 0), (.086, .022), (.111, .068), (.117, .115), (.108, .160), (.085, .192), (.050, .214), (.026, .224)])
    sh = [body("Belly", globe, CLAY, N=22), body("Neck", neck, CLAY, N=12, blend=.022), torus("Lip", [0, .287, 0], .035, .010, CLAY, blend=.004),
          torus("neck_ring", [0, .262, 0], .031, .0055, CLAY, blend=.002),
          grp("Lugs", [torus("eye", [.100, .180, 0], .019, .0095, CLAY, rotate=[90, 0, 0])], blend=.01, mirror="x"),
          band("Zigzag", globe, .178, .198, BLACK, zigzag(BLACK), 16, grow=.003),
          bore("inside", globe, .012, .014, CLAY_D, N=20, over=.01),
          cyl("bore", [0, .25, 0], .0175, .12, CLAY_D, mode="sub")]
    path = [(-.105, .186, 0), (-.126, .145, .008), (-.124, .085, .032), (-.100, .034, .070), (-.050, .0095, .108), (.030, .0095, .138),
            (.125, .0095, .140), (.196, .0095, .095), (.208, .0095, .025), (.178, .016, -.020), (.142, .085, -.012), (.122, .150, 0), (.105, .186, 0)]
    strap_ = [spline("strap", [(x, y, z, .0095) for x, y, z in path], LEATHER), grp("knots", [ball("knot", [.107, .184, 0], [.028, .032, .030], LEATHER)], mirror="x")]
    return one("Mass: a globe flask with a flat foot. Cut: thin-walled hollow and neck bore. Added: short neck with a rolled lip, two eyes on the shoulders, a leather carrying strap tied through them and lying on the ground in front.",
               tags("flask", ["pilgrim flask", "water flask", "canteen", "bottle"], {"Terracotta": clay("polished"), "Leather": {"material": "leather"}}, setting=("camp", "road"),
                    sockets={"water": {"for": "water", "at": [0, .18, 0], "size": .16}}),
               [L("Terracotta", sh, .45), L("Leather", strap_, .85)])


@design("containers/alabastron")
def alabastron():
    f = smooth([(.050, 0), (.070, .022), (.080, .07), (.076, .13), (.060, .21), (.042, .28), (.033, .32), (.034, .345), (.044, .365)])
    stone = [body("Body", f, ALAB, N=22), cyl("Lip", [0, .371, 0], .062, .018, ALAB, round=.45, blend=.008),
             cyl("mouth", [0, .39, 0], .030, .034, ALAB_D, mode="sub", round=.4),
             cyl("bore", [0, .33, 0], .016, .12, ALAB_D, mode="sub"),
             ball("hollow", [0, .12, 0], [.11, .19, .11], ALAB_D, mode="sub")]
    y = .302; r = f(y)
    def on(yy, a, out=.009):
        q = f(yy)+out; return (q*math.sin(math.radians(a)), yy, q*math.cos(math.radians(a)))
    cord = [torus("wrap", [0, y, 0], r+.004, .0075, ROPE), torus("wrap2", [0, y+.014, 0], f(y+.014)+.003, .0075, ROPE),
            ball("knot", list(on(y+.005, 35, .012)), [.030, .026, .026], ROPE),
            spline("end_a", [(*on(yy, a), .0085) for yy, a in ((y, 37), (.27, 45), (.23, 50), (.19, 52))], ROPE),
            spline("end_b", [(*on(yy, a), .0085) for yy, a in ((y, 33), (.275, 24), (.245, 20), (.22, 21))], ROPE),
            ball("tip_a", list(on(.185, 52)), [.022, .03, .022], ROPE), ball("tip_b", list(on(.215, 21)), [.022, .03, .022], ROPE)]
    return one("Mass: one turned drop-shaped stone flask with a wide flat lip. Cut: hollow and narrow neck. Added: a cord wound twice round the neck, knotted, two ends hanging.",
               tags("alabastron", ["perfume bottle", "perfume flask", "oil flask", "unguent jar", "vial"], {"Stone": {"material": "stone", "finish": ["polished"], "hollow": True}, "Cord": {"material": "rope"}},
                    setting=("bath", "bedroom"), scale=2, contents=["oil"]),
               [L("Stone", stone, .35), L("Cord", cord, .9)])


# ---------------------------------------------------------------- bronze, iron
@design("containers/hydria_bronze")
def hydria_bronze():
    f, sh = hydria_parts(c=BRONZE, dark=BRONZE_D)
    R = f(.27)

    def lion():
        c, d = BRONZE_L, BRONZE_D
        # built facing +z, then turned to face +x
        return [ball("mane", [0, 0, 0], [.116, .128, .044], c),
                ball("groove", [0, 0, .018], [.0075, .040, .012], d, mode="sub", blend=.003, repeat=rad(18, .044, "z")),
                ball("head", [0, .004, .026], [.066, .074, .056], c, blend=.006),
                ball("brow", [.015, .024, .050], [.032, .014, .020], c, rotate=[0, 0, 18], blend=.004, mirror="x"),
                box("muzzle", [0, -.012, .062], [.038, .028, .044], c, round=.75, blend=.008),
                ball("pads", [.010, -.018, .080], [.024, .020, .022], c, blend=.003, mirror="x"),
                box("chin", [0, -.036, .040], [.034, .030, .026], c, round=.6, blend=.006),
                box("jaw", [0, -.045, .056], [.030, .014, .044], c, round=.7, blend=.006),
                ball("ear", [.030, .044, .024], [.020, .026, .014], c, blend=.004, mirror="x"),
                ball("nose", [0, -.008, .090], [.022, .012, .010], d, blend=.002),
                ball("eye_socket", [.016, .010, .052], [.020, .012, .018], d, mode="sub", blend=.002, mirror="x"),
                ball("eye", [.016, .010, .046], [.013, .009, .010], c, mirror="x"),
                box("gape", [0, -.032, .080], [.050, .013, .056], d, mode="sub", round=.6, blend=.002),
                cyl("fang", [.011, -.028, .078], .0045, .014, c, mirror="x", round=.6)]

    sh += [torus("foot_bead", [0, .008, 0], .093, .0085, BRONZE_L, blend=.003),
           torus("neck_bead", [0, .358, 0], f(.358)+.001, .007, BRONZE_L, blend=.002),
           grp("Lions", [grp("seat", [grp("lion", lion(), rotate=[0, 90, 0])], at=[R+.006, .272, 0])], mirror="x", blend=.006),
           handle("Side_loops", [(R-.012, .30), (R+.014, .345), (R-.006, .375), (f(.335)-.012, .336)], .0085, BRONZE_L, mirror="x", blend=.006),
           handle("Back_handle", [(.066, .428), (.108, .455), (.142, .415), (.152, .345), (f(.29)-.008, .29, .017)], .012, BRONZE_L, plane="z"),
           torus("Lip", [0, .44, 0], .086, .015, BRONZE_L, blend=.006),
           bore("Inside", f, .012, .06, BRONZE_D, N=22)]
    return one("Mass: turned bronze jar on a low foot. Cut: the hollow. Added: two lion heads on the shoulders with loops rising over them, an upright back handle, heavy rolled lip and beads.",
               tags("hydria", ["bronze jar", "water jar", "urn", "vase", "lion jar"], {"Bronze": {"material": "bronze", "finish": ["polished"], "hollow": True}}, setting=("palace", "shrine"),
                    sockets={"water": {"for": "water", "at": [0, .37, 0], "size": .09}}),
               [L("Bronze", sh, .35, 1)])


@design("containers/watering_jug")
def watering_jug():
    f = smooth([(.074, .014), (.103, .045), (.122, .095), (.112, .145), (.084, .176), (.068, .192), (.072, .215)])
    base, ang = (-.098, .098), 48  # spout: from the belly, leaning out and up
    L_ = .125
    u = (-math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    tube = turned("tube", [(.036, 0), (.023, .05), (.024, .085), (.043, L_-.012), (.044, L_)], CLAY)
    spout = grp("Spout", [tube], at=[base[0], base[1], 0], rotate=[0, 0, ang], blend=.02)
    hole = lambda n, x, z, **k: cyl(n, [x, L_, z], .0068, .05, BLACK_D, **k)
    pierce = grp("Pierce", [turned("way", [(.012, .0), (.012, .06), (.031, L_-.014), (.031, L_-.009)], CLAY_D),
                            hole("mid", 0, 0), *[hole(f"h{i}", .023*math.cos(i*math.pi/3), .023*math.sin(i*math.pi/3)) for i in range(6)]],
                 at=[base[0], base[1], 0], rotate=[0, 0, ang], mode="sub")
    sh = [body("Body", f, CLAY, N=22), torus("Foot", [0, .013, 0], .074, .013, CLAY, blend=.006), spout,
          torus("Lip", [0, .215, 0], .075, .0125, CLAY, blend=.006),
          handle("Handle", [(.064, .208), (.108, .236), (.150, .208), (.152, .148), (f(.10)-.012, .100, .019)], .0135, CLAY),
          band("Zigzag", f, .092, .122, CLAY_D, zigzag(CLAY_D), 18, grow=.0035),
          bore("Inside", f, .012, .03, CLAY_D, N=22), pierce]
    return one("Mass: squat turned pot with a wide mouth. Cut: the hollow; the spout's channel and seven holes through its rose. Added: flaring spout, strap handle, rolled lip, a zigzag band between raised lines.",
               tags("watering_can", ["sprinkler", "sprinkler jug", "watering jug", "clay jug"], {"Terracotta": clay("polished")}, setting=("garden", "home"),
                    sockets={"water": {"for": "water", "at": [round(base[0]+u[0]*L_, 3), round(base[1]+u[1]*L_, 3), 0], "dir": [round(u[0], 2), round(u[1], 2), 0], "size": .06}}),
               [L("Terracotta", sh, .5)])


@design("containers/amphora_stand")
def amphora_stand():
    R, H = .245, .80
    path = [(.252, H-.01, .019), (.262, .66, .018), (.236, .48, .018), (.232, .32, .018), (.272, .16, .019), (.345, .050, .019), (.39, .019, .019), (.425, .035, .018), (.425, .075, .017), (.398, .086, .017)]
    legs = [grp(f"leg{i}", [spline("bar", [(x, y, 0, r) for x, y, r in path], IRON), ball("rivet", [.268, H-.012, 0], [.030, .034, .034], IRON)], rotate=[0, a, 0], blend=.008)
            for i, a in enumerate((90, 210, 330))]
    sh = [torus("Ring", [0, H, 0], R+.012, .022, IRON), *legs, torus("Low_ring", [0, .42, 0], .232, .015, IRON, blend=.006),
          ]
    return one("Mass: an open iron ring on three bent bar legs with curled feet. Added: a brace ring at half height, rivets.",
               tags("stand", ["amphora stand", "jar stand", "pot stand", "tripod"], {"Iron": {"material": "wrought_iron"}}, mount="ground", setting=("market", "harbour", "home")),
               [L("Iron", sh, .5, 1)])


@design("religious/phiale")
def phiale():
    f = smooth([(.150, 0), (.190, .008), (.222, .028), (.240, .055), (.250, .098)])
    t = .016

    def flute(n, c, off, r, y0, y1):
        pts = [y0+(y1-y0)*i/3 for i in range(4)]
        kids = [{"name": f"s{i}", "brush": "cylinder", "from": [0, round(a, 4), round(f(a)+off, 4)], "to": [0, round(b, 4), round(f(b)+off, 4)], "radius": r, "round": 1, "color": c, "blend": 0}
                for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        return ringof(n, kids, 36, mode="sub")

    sh = [body("Dish", f, BRONZE, N=16), torus("Rim", [0, .098, 0], .247, .0095, BRONZE_L, blend=.004),
          bore("Inside", f, t, .016, BRONZE_L, N=18),
          flute("Flutes_in", BRONZE_D, -t+.0005, .0075, .034, .082), flute("Flutes_out", BRONZE_D, .006, .0095, .026, .078),
          turned("Boss", [(.075, .012), (.068, .022), (.055, .026), (.050, .040), (.038, .054), (.020, .063), (0, .066)], BRONZE_L, blend=.005),
          torus("circle", [0, .017, 0], .098, .0048, BRONZE_L)]
    return one("Mass: shallow turned bronze bowl. Cut: the hollow; thirty-six flutes inside and out. Added: rolled rim, raised navel boss in the middle with a ring round it. No handles.",
               tags("bowl", ["phiale", "offering bowl", "libation dish", "bronze dish", "patera"], {"Bronze": {"material": "bronze", "finish": ["polished"]}}, setting=("shrine",), scale=2,
                    sockets={"wine": {"for": "wine", "at": [0, .062, 0], "size": .44}}),
               [L("Bronze", sh, .3, 1)])


@design("religious/thymiaterion")
def thymiaterion():
    f = smooth([(.040, .065), (.080, .082), (.100, .11), (.106, .14), (.108, .16)])
    legs = [grp(f"leg{i}", [spline("leg", [(x, y, 0, r) for x, y, r in ((.068, .09, .018), (.108, .07, .015), (.104, .04, .011), (.112, .016, .012))], BRONZE),
                            ball("paw", [.119, .013, 0], [.044, .026, .034], BRONZE_L, blend=.006),
                            box("toes", [.138, .006, 0], [.02, .02, .0045], BRONZE_D, mode="sub", repeat={"linear": [1, 1, 2], "steps": [0, 0, .012]})], rotate=[0, a, 0])
            for i, a in enumerate((-90, 30, 150))]
    bowl = [body("Bowl", f, BRONZE, N=18), *legs,
            torus("Rim", [0, .160, 0], .108, .010, BRONZE_L, blend=.003), torus("belt", [0, .134, 0], f(.134)+.001, .0055, BRONZE_L),
            grp("Rings", [ball("boss", [.108, .134, 0], [.028, .034, .034], BRONZE_L, blend=.004), torus("ring", [.119, .108, 0], .023, .0058, BRONZE_L, rotate=[0, 0, 90])], mirror="x"),
            bore("Inside", f, .009, .082, BRONZE_D, N=18)]
    g = smooth([(.107, .170), (.098, .192), (.070, .230), (.038, .268), (.022, .284)])

    def holes(n, y, count, r, turn):
        return ringof(n, [cyl("h", [0, y, g(y)-.004], r, .05, BRONZE_D, axis="z")], count, turn, mode="sub")

    lid = [body("Dome", g, BRONZE_L, N=16), torus("lid_rim", [0, .173, 0], .103, .008, BRONZE_L, blend=.002),
           cyl("seat", [0, .161, 0], .094, .022, BRONZE_D),
           bore("lid_in", g, .008, .148, BRONZE_D, N=16, over=.004),
           holes("row1", .196, 16, .0095, 0), holes("row2", .220, 13, .0085, 13), holes("row3", .243, 10, .0075, 0), holes("row4", .262, 7, .006, 25),
           turned("Finial", [(.028, .278), (.030, .288), (.012, .298), (.011, .308), (.022, .320), (.019, .332), (.008, .352), (0, .362)], BRONZE, blend=.003)]
    return one("Mass: round bowl on three lion feet and a loose conical lid. Cut: both hollow; four rows of holes through the lid. Added: rolled rims, two hanging ring handles, turned finial.",
               tags("incense_burner", ["censer", "thymiaterion", "incense holder", "brazier"], {"Bronze": {"material": "bronze", "hollow": True}, "Bronze_lid": {"material": "bronze", "hollow": True}},
                    setting=("shrine", "home"), parts={"lid": {"layers": ["Bronze_lid"], "joint": "loose"}}, sockets={"smoke": {"for": "smoke", "at": [0, .235, 0], "size": .08}}),
               [L("Bronze", bowl, .35, 1), L("Bronze_lid", lid, .3, 1)])


# ---------------------------------------------------------------- lamps
@design("lighting/lamp_multi_spout")
def lamp_multi_spout():
    f = smooth([(.064, 0), (.090, .018), (.101, .038), (.088, .060), (.060, .073), (.040, .077)])
    angles = (45, 135, 225, 315)
    nozzles = [grp(f"nozzle{i}", [box("arm", [0, .040, .100], [.048, .036, .10], CLAY, round=.7), ball("tip", [0, .040, .150], [.072, .052, .072], CLAY, blend=.018), box("top", [0, .082, .15], [.09, .05, .09], CLAY, mode="sub")],
                   rotate=[0, a, 0], blend=.028) for i, a in enumerate(angles)]
    holes = ringof("wicks", [cyl("wick", [0, .058, .151], .017, .045, BLACK_D, round=.2)], 4, 45, mode="sub")
    sh = [body("Body", f, CLAY, N=14), torus("Foot", [0, .009, 0], .060, .009, CLAY, blend=.004), *nozzles,
          torus("collar", [0, .077, 0], .040, .010, CLAY, blend=.008),
          ringof("lips", [torus("lip", [0, .056, .151], .0215, .0052, CLAY, blend=.002)], 4, 45),
          handle("Handle", [(.078, .045), (.114, .052), (.136, .085), (.124, .128), (.092, .132), (.070, .098), (.048, .062)], .0095, CLAY, plane="z"),
          ringof("studs", [ball("stud", [0, .070, .070], [.024, .012, .012], CLAY, blend=.003)], 4),
          cyl("filler", [0, .078, 0], .031, .05, BLACK_D, mode="sub", round=.2),
          ball("hollow", [0, .038, 0], [.14, .050, .14], BLACK_D, mode="sub"),
          holes]
    s = math.sin(math.pi/4)*.151
    sockets = {f"flame_{i+1}": {"for": "fire", "at": [round(x*s, 3), .052, round(z*s, 3)], "size": .022} for i, (x, z) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1)))}
    return one("Mass: squat turned oil chamber with four nozzles blended out on the diagonals. Cut: the chamber, the filling hole, a wick hole in each nozzle. Added: collar, rings round the wick holes, loop handle at the back, four studs.",
               tags("lamp", ["oil lamp", "clay lamp", "four wick lamp", "lantern"], {"Terracotta": clay("polished")}, setting=("home", "shrine"), scale=2, contents=["oil"], sockets=sockets),
               [L("Terracotta", sh, .55)])


@design("lighting/lamp_column_bronze")
def lamp_column_bronze():
    basef = smooth([(.088, 0), (.090, .010), (.072, .022), (.042, .038), (.030, .056), (.027, .072)])
    shaft = [turned("shaft", [(.027, .06), (.0235, .16), (.022, .245)], BRONZE),
             ringof("flutes", [cyl("flute", [0, .155, .0275], .0062, .15, BRONZE_D, round=1)], 12, mode="sub")]
    cup = smooth([(.024, .262), (.055, .276), (.073, .296), (.072, .312), (.056, .322)])
    sh = [body("Base", basef, BRONZE, N=16), torus("base_bead", [0, .010, 0], .084, .010, BRONZE_L, blend=.003),
          grp("Column", shaft, blend=.004),
          torus("ring_low", [0, .074, 0], .029, .008, BRONZE_L, blend=.002), torus("ring_top", [0, .236, 0], .025, .008, BRONZE_L, blend=.002),
          turned("capital", [(.022, .238), (.036, .252), (.040, .260), (.030, .268)], BRONZE_L, blend=.004),
          body("Lamp", cup, BRONZE, N=14, blend=.006),
          spline("Nozzle", [(-.045, .296, 0, .026), (-.09, .299, 0, .018), (-.130, .304, 0, .020)], BRONZE, blend=.022),
          ball("nozzle_end", [-.136, .305, 0], [.050, .036, .046], BRONZE, blend=.01),
          spline("Handle", [(x, y, 0, r) for x, y, r in ((.064, .304, .013), (.104, .308, .011), (.126, .336, .0105), (.120, .368, .0105), (.098, .376, .0105), (.089, .360, .011))], BRONZE_L, blend=.008),
          torus("filler_ring", [0, .322, 0], .034, .007, BRONZE_L, blend=.003),
          ball("hollow", [0, .299, 0], [.116, .032, .116], BRONZE_D, mode="sub"),
          cyl("filler", [0, .33, 0], .028, .05, BRONZE_D, mode="sub"),
          cyl("wick", [-.138, .325, 0], .010, .05, BRONZE_D, mode="sub", round=.2)]
    lid = [turned("cap", [(.030, .322), (.038, .327), (.030, .337), (.012, .343), (.008, .350), (.014, .358), (.009, .367), (0, .370)], BRONZE_L),
           cyl("seat", [0, .314, 0], .0285, .022, BRONZE_D)]
    return one("Mass: a moulded round base, fluted stem, and a bowl lamp on top with one long nozzle. Cut: flutes, the oil chamber, filling and wick holes. Added: beads, curled handle, loose filler cap with a knob.",
               tags("lamp", ["oil lamp", "bronze lamp", "lamp stand", "candelabrum"], {"Bronze": {"material": "bronze", "finish": ["polished"], "hollow": True}, "Bronze_lid": {"material": "bronze"}},
                    setting=("palace", "home", "shrine"), contents=["oil"], parts={"lid": {"layers": ["Bronze_lid"], "joint": "loose"}},
                    sockets={"flame": {"for": "fire", "at": [-.138, .318, 0], "size": .016}}),
               [L("Bronze", sh, .3, 1), L("Bronze_lid", lid, .3, 1)])


# ---------------------------------------------------------------- marble
@design("kitchen/mortar_marble")
def mortar_marble():
    f = smooth([(.095, .028), (.104, .05), (.132, .085), (.148, .13), (.150, .17), (.150, .192)])
    sh = [body("Bowl", f, MARBLE, N=18), turned("Foot", [(.092, 0), (.101, .012), (.099, .028), (.090, .040), (.094, .055)], MARBLE, blend=.010),
          torus("Rim", [0, .188, 0], .142, .017, MARBLE, blend=.012),
          spline("Spout", [(-.12, .158, 0, .038), (-.162, .180, 0, .030), (-.185, .190, 0, .022)], MARBLE, blend=.028),
          box("top", [0, .305, 0], [.6, .2, .4], MARBLE, mode="sub"),
          bore("Inside", f, .030, .065, MARBLE_D, N=18),
          spline("Channel", [(-.09, .212, 0, .026), (-.16, .207, 0, .017), (-.21, .204, 0, .014)], MARBLE_D, mode="sub", blend=.006)]
    return one("Mass: heavy turned stone bowl on a broad foot. Cut: the deep hollow and the pouring channel. Added: thick rim and the lip of the spout, grown out of the wall.",
               tags("mortar", ["marble mortar", "grinding bowl", "stone bowl", "herb bowl"], {"Marble": {"material": "marble", "finish": ["polished"]}}, setting=("kitchen", "laboratory")),
               [L("Marble", sh, .4)])


@design("kitchen/pestle_marble")
def pestle_marble():
    pts = [(-.006, .016, .040), (-.010, .050, .030), (-.008, .13, .032), (.008, .22, .040), (.040, .29, .054), (.064, .33, .060)]
    sh = [spline("Body", [(x, y, 0, r) for x, y, r in pts], MARBLE),
          ball("butt", [-.006, .030, 0], [.092, .060, .092], MARBLE, blend=.018),
          box("flat", [0, -.1, 0], [.4, .2, .4], MARBLE, mode="sub"),
          torus("grip_line", [-.010, .064, 0], .034, .0055, MARBLE_D, mode="sub")]
    return one("Mass: one bent thumb-shaped stone, thick grinding end up, narrow waist, knob at the grip end it stands on. Cut: a flat to stand on and a groove above the knob.",
               tags("pestle", ["marble pestle", "grinder", "crusher", "masher"], {"Marble": {"material": "marble", "finish": ["polished"]}}, mount="held", setting=("kitchen", "laboratory"), scale=2),
               [L("Marble", sh, .4)])


if __name__ == "__main__":
    for name in sys.argv[1:] or D:
        path, fn = D[name]
        about, tg, layers = fn()
        p = ROOT/"greek/props"/path/"candidates"/"c01.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        print(path, "c01")
