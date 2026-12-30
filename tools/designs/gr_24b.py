"""Sheet 24, rows 3-4 of _brief/GROW.md: bathroom things, laundry and cleaning."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

HOME = {"mount": "surface", "setting": ["home"]}
FLOOR = {"mount": "ground", "setting": ["home"]}
def T(base=HOME, parts=None, **k): return {**base, **({"parts": parts} if parts else {}), **k}

def front(n, pts, d, c, soft=.008, **k):
    """A front outline: convex points (x, y) counter-clockwise, d half depth."""
    return poly(n, pts, -d, d, c, soft=soft, **k)


@piece("cotton_swabs")
def cotton_swabs():
    # clear tray 9 x 6 x 2.2 cm, swabs 7.5 cm lying along x, four layers heaped above the rim
    G, WOOD, W = "#c9dde6", "#d2ab74", "#f7f5ef"
    tray = [bx("tray", -.045, .045, 0, .0145, -.030, .030, G, round=.25), bx("in", -.0425, .0425, .0025, .05, -.0275, .0275, G, round=.2, mode="sub")]
    sticks, tips = [], []
    for row, (y, n) in enumerate(((.0055, 8), (.0113, 8), (.0171, 8), (.0229, 8), (.0285, 6))):
        z0 = 0
        sticks.append(grp(f"sticks{row}", [rod("stick", [-.033, y, z0], [.033, y, z0], .0012, WOOD)], repeat=lin(1, 1, n, 0, 0, .0066)))
        tips.append(grp(f"tips{row}", [ball("tip", [.0345, y, z0], [.013, .0062, .0062], W, mirror="x")], repeat=lin(1, 1, n, 0, 0, .0066)))
    return "Cotton swabs: open clear tray heaped with wooden swabs, a white tip at both ends", [layer("Clear_plastic", "plastic", tray, rough=.1),
        layer("Bamboo", "bamboo", sticks), layer("Cotton", "cotton", tips)], T(aka=["q-tip", "cotton buds"])

@piece("deodorant")
def deodorant():
    # stick 6.6 x 4 cm, 13.5 cm high: waisted oval case, turn wheel foot, domed cap
    W, CAP, TE = "#f3f3ee", "#cfe1e4", "#4f9c94"
    def oval(n, y0, y1, w, d, c, **k): return S("cylinder", n, [0, (y0+y1)/2, 0], [w, y1-y0, d], c, **k)
    foot = [oval("foot", 0, .020, .066, .042, W, round=.12), bx("wheel", -.011, .011, -.002, .010, .016, .03, W, round=.3, mode="sub")]
    wheel = [bx("tab", -.0095, .0095, .001, .0085, .012, .0205, TE, round=.4)]
    body = [grp("body", [oval("o", .021, .100, .064, .040, W, round=.05), cyl("waist", [.180, .058, 0], .150, .08, W, axis="z", mode="sub", mirror="x")]),
            oval("neck", .018, .024, .058, .034, W)]
    cap = [grp("cap", [oval("o", .101, .140, .064, .040, CAP, round=.22), front("dome", [(-.033, .09), (.033, .09), (.031, .122), (.022, .134), (0, .137), (-.022, .134), (-.031, .122)], .03, CAP, soft=.012, mode="intersect")])]
    band = [oval("band", .096, .101, .0655, .0415, TE)]
    zf = .0208
    leaf = [grp("leaf", [cyl("a", [-.009, .062, zf-.001], .018, .0022, TE, axis="z"), cyl("b", [.009, .062, zf-.001], .018, .0022, TE, axis="z", mode="intersect")], at=[0, 0, 0]),
            rod("stalk", [0, .040, zf-.0005], [0, .066, zf], .0013, TE)]
    return "Deodorant stick: waisted oval case with a turn wheel and a domed frosted cap, a leaf on the front", [layer("Plastic", "plastic", foot+body, hollow=True),
        layer("Plastic_trim", "plastic", wheel+band+leaf), layer("Plastic_cap", "plastic", cap, hollow=True, rough=.2)], T(parts={"cap": part(["Plastic_cap"], "loose")})

@piece("sunscreen")
def sunscreen():
    # squeeze bottle 6.4 x 3.6 cm, 17 cm high, standing on its foot, flip cap on top, a sun
    CR, OR, Y, SUN = "#f4e6c6", "#e8863c", "#f3b23c", "#e8702c"
    prof = [[.025, 0], [.0275, .006], [.0295, .040], [.032, .095], [.0315, .122], [.027, .140], [.019, .148], [.018, .152]]
    def depth(c, e=0): return S("cylinder", "depth", [0, .08, 0], [.09+e, .2, .037+e], c, mode="intersect")
    body = [grp("body", [lathe("l", [0, 0, 0], prof, CR), depth(CR), grp("taper", [poly("p", [(-.014, -.02), (.014, -.02), (.0188, .012), (.0188, .095), (.0125, .165), (-.0125, .165), (-.0188, .095), (-.0188, .012)], -.06, .06, CR, soft=.008)], rotate=[0, -90, 0], mode="intersect")])]
    cap = [grp("cap", [lathe("l", [0, 0, 0], [[.0205, .153], [.0205, .172], [.018, .176]], OR), depth(OR, .001)]), bx("thumb", -.008, .008, .170, .18, .012, .03, OR, round=.5, mode="sub")]
    foot = [grp("band", [lathe("l", [0, 0, 0], [[.0285, .012], [.0300, .030]], OR), depth(OR, .0012)])]
    z = .0187
    sign = [cyl("disc", [0, .086, z-.0012], .0115, .0034, SUN, axis="z", round=.3)]
    for i in range(8):
        a = math.radians(45*i)
        sign.append(rod(f"ray{i}", [.0158*math.cos(a), .086+.0158*math.sin(a), z-.0004], [.0222*math.cos(a), .086+.0222*math.sin(a), z-.0008], .0019, SUN, round_=1))
    return "Sunscreen bottle 18 cm: flat squeeze bottle with an orange flip cap and a sun on the front", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_cap", "plastic", cap), layer("Plastic_trim", "plastic", foot+sign)], T(parts={"cap": part(["Plastic_cap"], "hinge", [0, .153, -.018], [1, 0, 0])}, aka=["sun cream", "sunblock"])

@piece("wet_wipes")
def wet_wipes():
    # soft pack 19 x 10.5 cm, 5 cm high, crimped end seals, flip lid open on top
    PK, W, BL = "#cfe4e2", "#f6f7f5", "#3f8fbe"
    pack = [bx("pack", -.083, .083, 0, .048, -.052, .052, PK, round=.75),
            bx("seal", .072, .102, .016, .024, -.047, .047, PK, round=.3, mirror="x", blend=.014),
            grp("crimp", [bx("c", .093, .0955, .010, .030, -.06, .06, PK)], mode="seam", blend=.0016, mirror="x")]
    frame = [bx("frame", -.040, .040, .044, .053, -.030, .030, W, round=.5), bx("mouth", -.028, .028, .0505, .07, -.018, .020, W, round=.6, mode="sub")]
    lid = [grp("lid", [bx("plate", -.040, .040, 0, .008, 0, .058, W, round=.4), bx("inner", -.028, .028, -.004, .002, .010, .048, W, round=.3),
                       bx("tab", -.011, .011, 0, .007, .052, .066, W, round=.5)], at=[0, .0535, -.029], rotate=[-108, 0, 0]),
           cyl("hinge", [0, .0525, -.029], .0035, .05, W, axis="x")]
    z = .0515
    sign = [bx("panel", -.038, .038, .009, .041, .0495, .0528, BL, round=.3), ball("d1", [0, .021, .0527], [.016, .016, .004], W), ball("d2", [0, .0265, .0527], [.010, .012, .004], W, blend=.002),
            ball("d3", [0, .032, .0527], [.003, .007, .004], W, blend=.002)]
    return "Wet wipes: soft pale pack with crimped ends, flip lid standing open, a blue panel with a drop", [layer("Plastic_pack", "plastic", pack, rough=.45),
        layer("Plastic", "plastic", frame), layer("Plastic_lid", "plastic", lid), layer("Paper_label", "paper", sign)], T(parts={"lid": part(["Plastic_lid"], "hinge", [0, .0535, -.029], [1, 0, 0])}, aka=["baby wipes"])

@piece("washcloth")
def washcloth():
    # two washcloths folded to 17 x 15 cm, stacked, the folded edge to the front
    A, B, ST = "#8fb8b4", "#e3b7a0", "#f4efe4"
    def cloth(n, c, at, turn):
        k = [bx("low", -.085, .085, 0, .0115, -.075, .066, c, round=.6), bx("top", -.085, .085, .0115, .023, -.072, .066, c, round=.6),
             S("cylinder", "fold", [0, .0115, .063], [.023, .170, .024], c, axis="x", round=.25, blend=.003),
             ball("dent", [.02, .034, -.01], [.12, .026, .09], c, mode="sub", blend=.012), ball("dent2", [-.06, .029, .045], [.05, .016, .06], c, mode="sub", blend=.01)]
        return grp(n, k, at=at, rotate=[0, turn, 0])
    stripe = lambda n, at, turn: grp(n, [bx("s", .050, .064, -.0004, .0233, -.0754, .0665, ST, round=.2), S("cylinder", "sf", [.057, .0115, .063], [.0247, .014, .0256], ST, axis="x", round=.1)], at=at, rotate=[0, turn, 0])
    return "Washcloths: two soft folded cloths stacked, rounded fold to the front, a woven stripe near one side", [layer("Cotton", "cotton", [cloth("lower", A, [0, 0, 0], -4)]),
        layer("Cotton_top", "cotton", [cloth("upper", B, [.004, .0222, -.004], 7)]), layer("Cotton_stripe", "cotton", [stripe("s1", [0, 0, 0], -4), stripe("s2", [.004, .0222, -.004], 7)])], T(aka=["face cloth", "flannel"])

@piece("laundry_detergent")
def laundry_detergent():
    # jug 18 x 10 cm, 29 cm high, grip hole upper right, ribbed cap upper left
    W, BL, L = "#eef0f2", "#2f74b8", "#8cc6e0"
    out = [(-.082, 0), (.082, 0), (.092, .040), (.090, .180), (.070, .232), (.030, .250), (-.046, .250), (-.078, .215), (-.092, .120), (-.092, .040)]
    body = [grp("jug", [front("f", out, .052, W, soft=.022), bx("depth", -.12, .12, -.01, .30, -.047, .047, W, round=.55, mode="intersect"),
                        grp("shoulders", [poly("p", [(-.047, -.02), (.047, -.02), (.047, .185), (.028, .252), (-.028, .252), (-.047, .185)], -.12, .12, W, soft=.022)], rotate=[0, -90, 0], mode="intersect"),
                        grp("hole", [S("cylinder", "h", [0, 0, 0], [.036, .2, .086], W, axis="x" if False else "z")], at=[.045, .177, 0], rotate=[0, 0, 28], mode="sub", blend=.009),
                        bx("panel", -.072, .022, .025, .155, .043, .08, W, round=.3, mode="sub")]),
            cyl("neck", [-.028, .255, 0], .026, .018, W, round=.1)]
    cap = [cyl("cap", [-.028, .279, 0], .029, .034, BL, round=.15), grp("ribs", [cyl("r", [0, 0, 0], .0022, .026, BL, round=.5, repeat=rad(24, .0288))], at=[-.028, .277, 0])]
    label = [bx("card", -.068, .018, .030, .150, .0405, .0448, BL, round=.2)]
    x, y, z = -.025, .088, .0440
    shirt = [poly("body", [(x-.018, y-.032), (x+.018, y-.032), (x+.018, y+.022), (x-.018, y+.022)], z, z+.0022, W, soft=.003),
             poly("arm_r", [(x+.012, y+.001), (x+.033, y-.004), (x+.036, y+.008), (x+.015, y+.022), (x+.012, y+.022)], z, z+.0022, W, soft=.002),
             poly("arm_l", [(x-.033, y-.004), (x-.012, y+.001), (x-.012, y+.022), (x-.015, y+.022), (x-.036, y+.008)], z, z+.0022, W, soft=.002),
             cyl("neck", [x, y+.024, z+.001], .0095, .01, W, axis="z", mode="sub")]
    swoosh = [ball(f"bubble{i}", [bx_, by_, .0446], [s, s, .004], L) for i, (bx_, by_, s) in enumerate(((-.050, .130, .018), (-.030, .140, .011), (.002, .128, .014)))]
    return "Laundry detergent jug: white with a grip hole, ribbed blue cap, blue label with a shirt and bubbles", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_cap", "plastic", cap), layer("Paper_label", "paper", label+[grp("shirt", shirt)]+swoosh)], T(parts={"cap": part(["Plastic_cap"], "loose")}, aka=["detergent"])

@piece("clothes_hamper")
def clothes_hamper():
    # wicker hamper 42 cm across the rim, 55 cm high, two loop handles
    C, D = "#e6dccb", "#cfc2ab"
    r = lambda y: .160+(.203-.160)*y/.52
    body = [shell("tub", [[.152, 0], [.162, .012], [r(.52), .52]], .014, D)]
    staves = [rod(f"stave{i}", [r(.015)*math.cos(a), .015, r(.015)*math.sin(a)], [r(.515)*math.cos(a), .515, r(.515)*math.sin(a)], .009, C, round_=.5)
              for i, a in ((i, 2*math.pi*(i+.5)/28) for i in range(28))]
    rows = [torus(f"row{i}", [0, y, 0], r(y)+.004, .0085, C) for i, y in enumerate((.065, .120, .175, .230, .285, .340, .395, .450))]
    rim = [torus("rim", [0, .526, 0], r(.52), .017, C), torus("foot", [0, .016, 0], r(.015)+.002, .015, C)]
    handles = []
    for s in (-1, 1):
        x = s*.205
        handles.append(bent(f"handle{'l' if s < 0 else 'r'}", [(s*.198, .505, -.075), (x, .590, -.055), (s*.212, .605, 0), (x, .590, .055), (s*.198, .505, .075)], .0125, C, f=.04))
    return "Clothes hamper: tapered wicker basket with woven bands, rolled rim and two loop handles, empty", [layer("Wicker", "wicker", body+staves+rows+rim+handles, hollow=True)], T(FLOOR, aka=["laundry basket"])

@piece("drying_rack")
def drying_rack():
    # winged clothes airer 1.7 m long, 55 cm deep, 95 cm high
    G, D, F = "#c4c8cc", "#9aa0a6", "#4b4f55"
    R, H = .011, .92
    deck = [rod("end", [.50, H, -.28], [.50, H, .28], .012, G, round_=1, mirror="x")]
    deck += [rod(f"rail{i}", [-.50, H, z], [.50, H, z], R, G) for i, z in enumerate((-.28, -.187, -.093, 0, .093, .187, .28))]
    def wing(s):
        x0, x1, y1 = s*.50, s*.83, H+.17
        k = [rod("out", [x1, y1, -.28], [x1, y1, .28], .012, G, round_=1), rod("side", [x0, H, -.28], [x1, y1, -.28], .012, G, round_=1), rod("side2", [x0, H, .28], [x1, y1, .28], .012, G, round_=1)]
        for i, t in enumerate((.25, .5, .75)):
            k.append(rod(f"w{i}", [x0+(x1-x0)*t, H+(y1-H)*t, -.28], [x0+(x1-x0)*t, H+(y1-H)*t, .28], R, G))
        return k
    legs = []
    for k, (bot, top, z) in enumerate(((-.42, .36, .27), (.42, -.36, .245))):
        for s in (-1, 1): legs.append(rod(f"leg{k}{s+1}", [bot, .02, s*z], [top, H, s*z], .013, D, round_=1))
        legs.append(rod(f"foot{k}", [bot, .02, -z], [bot, .02, z], .013, D, round_=1))
    pin = [rod("pin", [-.008, .48, -.285], [-.008, .48, .285], .012, F, round_=.5)]
    feet = [cyl(f"pad{i}", [x, .02, z], .019, .045, F, axis="z", round=.3) for i, (x, z) in enumerate(((-.42, .27), (-.42, -.27), (.42, .245), (.42, -.245)))]
    return "Drying rack: winged steel airer on crossed legs, thin rails along the deck, both wings raised", [layer("Steel", "steel", deck+legs, finish="painted"),
        layer("Steel_wing_1", "steel", wing(-1), finish="painted"), layer("Steel_wing_2", "steel", wing(1), finish="painted"), layer("Plastic", "plastic", pin+feet)], \
        T(FLOOR, parts={"wing_left": part(["Steel_wing_1"], "hinge", [-.50, H, 0], [0, 0, 1]), "wing_right": part(["Steel_wing_2"], "hinge", [.50, H, 0], [0, 0, 1])}, aka=["clothes horse", "airer"])

@piece("washboard")
def washboard():
    # 33 cm wide, 60 cm high: two posts, soap shelf board, corrugated zinc panel
    W, D, M = "#c9a878", "#b39163", "#b9c0c5"
    wood = [bx("post", .134, .165, 0, .575, -.016, .016, W, round=.15, mirror="x"),
            bx("top", -.178, .178, .570, .600, -.022, .022, W, round=.2),
            bx("shelf", -.136, .136, .468, .572, -.012, .004, D), bx("ledge", -.136, .136, .450, .472, -.014, .018, W, round=.2),
            bx("low", -.136, .136, .112, .142, -.014, .014, W, round=.2)]
    zinc = [bx("sheet", -.138, .138, .138, .452, -.006, .002, M)]
    zinc.append(grp("ribs", [cyl("rib", [0, .2955, .0025], .0085, .272, M, axis="x", round=.1)], repeat=lin(1, 16, 1, 0, .0185, 0)))
    return "Washboard: wooden frame on two legs, soap ledge and a ribbed zinc rubbing panel", [layer("Wood", "lumber", wood), layer("Zinc", "steel", zinc, rough=.35, metal=.7)], T(aka=["scrubbing board"])

@piece("bleach_bottle")
def bleach_bottle():
    # 2 litre: 12.6 cm round, 30 cm high, neck to the left, loop handle to the right
    W, C, BL, Y = "#eceef0", "#c8473f", "#2d5f9e", "#f2c744"
    prof = [[.056, 0], [.063, .010], [.063, .170], [.066, .178], [.063, .186], [.063, .205], [.052, .245], [.035, .268]]
    body = [grp("jug", [lathe("l", [0, 0, 0], prof, W),
                        front("cut", [(-.075, -.02), (.075, -.02), (.070, .205), (.040, .258), (.006, .272), (-.046, .272), (-.066, .200)], .09, W, soft=.022, mode="intersect"),
                        grp("hole", [S("cylinder", "h", [0, 0, 0], [.028, .2, .062], W, axis="z")], at=[.026, .222, 0], rotate=[0, 0, 42], mode="sub", blend=.007)]),
            cyl("neck", [-.022, .275, 0], .022, .022, W, round=.1)]
    cap = [cyl("cap", [-.022, .297, 0], .025, .028, C, round=.15), grp("ribs", [cyl("r", [0, 0, 0], .002, .022, C, round=.5, repeat=rad(22, .0248))], at=[-.022, .296, 0])]
    label = [lathe("band", [0, 0, 0], [[.0640, .040], [.0640, .150]], BL), ring("hem", .032, .040, .0645, .060, Y), ring("hem2", .150, .158, .0645, .060, Y)]
    z = .0646
    def spark(n, x, y, s):
        return grp(n, [ball("v", [x, y, z-.0012], [s*.28, s*2, .006], W), ball("h", [x, y, z-.0012], [s*2, s*.28, .006], W), ball("c", [x, y, z-.0012], [s*.7, s*.7, .0062], W, blend=s*.3)])
    return "Bleach bottle: round white jug with a loop handle, red ribbed cap, blue label with sparkles", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_cap", "plastic", cap), layer("Paper_label", "paper", label+[spark("s1", -.008, .092, .030), spark("s2", .020, .122, .014)])], T(parts={"cap": part(["Plastic_cap"], "loose")}, aka=["bleach"])

def trigger(y, W, C):
    """Spray head over a neck whose top is y; nozzle to -x."""
    collar = [cyl("collar", [0, y+.012, 0], .019, .026, W, round=.1), grp("ribs", [cyl("r", [0, 0, 0], .0016, .022, W, round=.5, repeat=rad(20, .0188))], at=[0, y+.012, 0]),
              cyl("stem", [0, y+.034, 0], .011, .022, W)]
    head = [front("housing", [(-.052, y+.046), (.000, y+.042), (.030, y+.052), (.034, y+.064), (.016, y+.080), (-.052, y+.080)], .0145, W, soft=.006),
            bx("nozzle", -.068, -.050, y+.057, y+.081, -.0115, .0115, C, round=.25)]
    lever = [spl("trigger", [[-.026, y+.050, 0, .0065], [-.031, y+.024, 0, .006], [-.040, y+.004, 0, .0055], [-.052, y-.012, 0, .005]], C)]
    return collar+head, lever

@piece("spray_bottle")
def spray_bottle():
    # 27 cm: white trigger bottle with a ridged grip neck and a swelling belly
    W, H, C, GR, L = "#eef0ec", "#f4f5f2", "#4f9e6e", "#6cb07e", "#dfeeda"
    prof = [[.044, 0], [.051, .009], [.055, .045], [.051, .085], [.036, .118], [.022, .140], [.018, .160], [.019, .180], [.015, .190], [.015, .196]]
    body = [grp("body", [lathe("l", [0, 0, 0], prof, W), bx("depth", -.06, .06, -.01, .21, -.030, .030, W, round=.7, mode="intersect"),
                         grp("grip", [torus("g", [0, .150, 0], .021, .0035, W)], repeat=lin(1, 3, 1, 0, .011, 0), mode="sub")])]
    head, lever = trigger(.196, H, C)
    z = .030
    card = [grp("card", [lathe("o", [0, 0, 0], [[rr+.0008, yy] for rr, yy in ((.0541, .030), (.0548, .055), (.0508, .088))], L), bx("depth", -.031, .031, .02, .1, -.0308, .0308, L, round=.3, mode="intersect")])]
    leaf = [grp("leaf", [cyl("a", [-.014, 0, 0], .025, .0036, GR, axis="z"), cyl("b", [.014, 0, 0], .025, .0036, GR, axis="z", mode="intersect")], at=[0, .064, z+.0002], rotate=[0, 0, -30]),
            rod("stalk", [-.016, .037, z+.0004], [.002, .067, z+.0014], .0016, GR)]
    return "Spray bottle 28 cm: white bottle with a ridged grip neck, trigger head with a green lever, a leaf label", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_head", "plastic", head), layer("Plastic_trigger", "plastic", lever), layer("Paper_label", "paper", card+leaf)], \
        T(parts={"trigger": part(["Plastic_trigger"], "hinge", [-.024, .244, 0], [0, 0, 1])}, aka=["spritz bottle"])

@piece("window_cleaner")
def window_cleaner():
    # 27 cm: blue clear bottle, broad foot, straight taper to the neck, white trigger, a window sign
    BL, W, C, FR = "#49a8d8", "#f3f5f4", "#e9ecec", "#2b6f9c"
    out = [(-.052, 0), (.052, 0), (.056, .020), (.050, .075), (.017, .158), (-.017, .158), (-.040, .110), (-.056, .025)]
    body = [grp("body", [front("f", out, .030, BL, soft=.012), bx("depth", -.08, .08, -.01, .20, -.029, .029, BL, round=.8, mode="intersect")]),
            cyl("neck", [0, .170, 0], .016, .036, BL, round=.1), cyl("flange", [0, .188, 0], .019, .006, BL, round=.3)]
    head, lever = trigger(.190, W, C)
    z = .0292
    card = [bx("card", -.030, .030, .026, .084, .024, z+.0012, W, round=.25)]
    win = [bx("frame", -.020, .020, .035, .075, z, z+.0026, FR, round=.1)]
    win += [bx(f"pane{i}{j}", sx*.0095-.0065, sx*.0095+.0065, .055+sy*.0095-.0065, .055+sy*.0095+.0065, z+.0008, z+.01, FR, mode="sub") for i, sx in enumerate((-1, 1)) for j, sy in enumerate((-1, 1))]
    return "Window cleaner: blue bottle tapering to a white trigger head, label with a four-pane window", [layer("Clear_plastic", "plastic", body, hollow=True, rough=.12),
        layer("Plastic_head", "plastic", head), layer("Plastic_trigger", "plastic", lever), layer("Paper_label", "paper", card+[grp("window", win)])], \
        T(parts={"trigger": part(["Plastic_trigger"], "hinge", [-.024, .238, 0], [0, 0, 1])}, aka=["glass cleaner"])

@piece("squeegee")
def squeegee():
    # lying flat: 26 cm blade at the back, handle to the front with a hanging hole
    W, G, K = "#eef0ee", "#aab2b8", "#2b2d31"
    bar = [bx("channel", -.130, .130, .004, .022, -.098, -.074, W, round=.35), bx("groove", -.14, .14, .009, .017, -.11, -.092, W, mode="sub")]
    blade = [bx("rubber", -.133, .133, .0105, .0155, -.112, -.090, K, round=.2), bx("cap", .128, .137, .003, .023, -.099, -.072, K, round=.4, mirror="x")]
    neck = [grp("yoke", [poly("p", [(-.048, -.080), (.048, -.080), (.014, -.026), (-.014, -.026)], -.007, .007, W, soft=.004)], at=[0, .013, 0], rotate=[0, 0, 0]) if False else
            grp("yoke", [poly("p", [(-.012, -.030), (.012, -.030), (.046, .030), (-.046, .030)], -.0075, .0075, W, soft=.005)], at=[0, .013, -.050], rotate=[-90, 0, 0])]
    grip = [spl("grip", [[0, .013, -.028, .011], [0, .013, .020, .0095], [0, .013, .065, .012], [0, .013, .098, .0125]], W, blend=.006),
            bx("end", -.014, .014, .003, .022, .090, .122, W, round=.9, blend=.006), cyl("hole", [0, .013, .108], .0058, .05, W, mode="sub")]
    collar = [torus("band", [0, .013, .030], .0108, .0028, G, axis="z")]
    return "Squeegee: white handle with a hanging hole, flaring to a wide channel that holds a black rubber blade", [layer("Plastic", "plastic", bar+neck+grip),
        layer("Plastic_band", "plastic", collar), layer("Rubber", "rubber", blade)], T(aka=["window squeegee"])

@piece("scrub_brush")
def scrub_brush():
    # 16 x 6.5 cm back, 3 cm bristles, a high open handle rising at the left end
    W, B, BR = "#eef0ec", "#5fb0ac", "#cfd6d6"
    block = [grp("back", [S("cylinder", "oval", [0, .040, 0], [.190, .022, .068], W, round=.3), bx("len", -.078, .086, .02, .06, -.04, .04, W, round=.5, mode="intersect")])]
    tufts = [grp("tufts", [grp("t", [lathe("t", [0, 0, 0], [[.0068, 0], [.0046, .031]], BR)], at=[.004, .001, 0])], repeat=lin(11, 1, 4, .0142, 0, .0152))]
    handle = [spl("arch", [[-.058, .046, 0, .012], [-.050, .086, 0, .0105], [-.008, .096, 0, .0095], [.055, .093, 0, .0105]], B, blend=.008),
              bx("end", .044, .080, .086, .101, -.015, .015, B, round=.8, blend=.008), cyl("hole", [.066, .093, 0], .0062, .05, B, mode="sub"),
              ball("root", [-.056, .049, 0], [.044, .016, .032], B, blend=.012)]
    return "Scrub brush: oval back with chunky bristle tufts and a high open hand grip", [layer("Plastic", "plastic", block), layer("Plastic_handle", "plastic", handle),
        layer("Nylon", "plastic", tufts, rough=.6)], T(aka=["scrubbing brush"])

@piece("broom_and_dustpan")
def broom_and_dustpan():
    # broom 1.2 m standing on its bristles, handle leaning right; dustpan 30 cm on the floor beside it
    G, D, BR, PAN = "#dde1e4", "#aeb6bd", "#7f8890", "#bcd0da"
    bx0 = -.17
    bristles = [rod(f"t{i}{j}", [bx0+.0235*(i-6), .135, .024*(j-1)], [bx0+.033*(i-6)-.012, .0125, .036*(j-1)], .0125, BR, round_=.3) for i in range(13) for j in range(3)]
    head = [bx("clamp", bx0-.165, bx0+.165, .120, .162, -.045, .045, D, round=.35),
            grp("neck", [poly("p", [(-.11, .155), (.11, .155), (.025, .235), (-.025, .235)], -.025, .025, D, soft=.012)], at=[bx0, 0, 0])]
    a, b = (bx0, .215, 0), (bx0+.33, 1.22, 0)
    stick = [rod("stick", a, b, .0135, G, round_=1), rod("socket", a, (bx0+.033, .316, 0), .020, D, round_=.3),
             rod("grip", (bx0+.29, 1.098, 0), b, .019, D, round_=.8), torus("loop", [b[0]+.008, b[1]+.024, 0], .018, .0065, D, axis="z")]
    x0, x1 = -.018, .29
    pan = [bx("floor", x0, x1, 0, .010, -.155, .17, PAN, round=.2),
           bx("lip", x0, x1, 0, .006, .16, .195, PAN, round=.3),
           grp("wall_l", [poly("p", [(-.16, 0), (.12, 0), (-.05, .085), (-.16, .085)], -.007, .007, PAN, soft=.004)], at=[x0+.007, .002, 0], rotate=[0, -90, 0]),
           grp("wall_r", [poly("p", [(-.16, 0), (.12, 0), (-.05, .085), (-.16, .085)], -.007, .007, PAN, soft=.004)], at=[x1-.007, .002, 0], rotate=[0, -90, 0]),
           bx("back", x0, x1, 0, .087, -.165, -.148, PAN, round=.3), bx("deck", x0, x1, .074, .087, -.165, -.112, PAN, round=.3)]
    cx = (x0+x1)/2
    ph = [spl("arm", [[cx, .080, -.145, .019], [cx+.01, .15, -.180, .016], [cx+.02, .24, -.210, .017]], D, blend=.008),
          torus("eye", [cx+.023, .272, -.221], .027, .012, D, axis="z")]
    dust = lambda n, k: grp(n, k, at=[cx+.012, 0, 0], rotate=[0, -22, 0])
    pan = [dust("pan", [grp("shift", pan, at=[-cx, 0, 0])])]; ph = [dust("pan_grip", [grp("shift", ph, at=[-cx, 0, 0])])]
    return "Broom and dustpan: broom with flat bristle head and long leaning handle, a dustpan with an upright grip beside it", [layer("Plastic_bristles", "plastic", bristles, rough=.6),
        layer("Plastic_head", "plastic", head), layer("Steel", "steel", stick[:1], finish="painted"), layer("Plastic_grip", "plastic", stick[1:]),
        layer("Plastic_pan", "plastic", pan), layer("Plastic_pan_grip", "plastic", ph)], T(FLOOR, aka=["dustpan and brush", "broom"])

@piece("mop_and_bucket")
def mop_and_bucket():
    # bucket 32 cm across, 30 cm high with wringer; string mop 1.25 m leaning on its rim
    BK, DK, M, C, C2 = "#bcd6e4", "#87a9bd", "#dde1e4", "#f2eee2", "#e0d9c8"
    X = .075
    tub = [shell("tub", [[.118, 0], [.128, .010], [.158, .290]], .010, BK, at=(X, 0, 0)), torus("rim", [X, .290, 0], .157, .0095, BK), torus("band", [X, .235, 0], .150, .0065, BK)]
    wr = [grp("wringer", [lathe("cone", [0, 0, 0], [[.075, .215], [.149, .298]], DK), lathe("in", [0, 0, 0], [[.062, .214], [.140, .300], [.150, .312]], DK, mode="sub"),
                          bx("half", .005, .2, .1, .4, -.2, .2, DK, mode="intersect"),
                          grp("slots", [bx("s", -.2, .2, .235, .280, -.008, .008, DK)], mode="sub", repeat=lin(1, 1, 5, 0, 0, .036))], at=[X, 0, 0])]
    bail = [bent("bail", [(X, .262, .158), (X+.03, .215, .185), (X+.135, .175, .135), (X+.175, .165, 0), (X+.135, .175, -.135), (X+.03, .215, -.185), (X, .262, -.158)], .0075, M, f=.05),
            cyl("lug", [X, .262, .154], .014, .02, M, axis="z", mirror="z")]
    hx = -.22
    strands = []
    for i in range(22):
        a = 2*math.pi*i/22; l = .175 if i % 2 else .148; ux, uz = math.cos(a), math.sin(a)
        strands.append(spl(f"s{i}", [[hx+.015*ux, .105, .015*uz, .014], [hx+.070*ux, .072, .070*uz, .014], [hx+.110*ux, .018, .110*uz, .013], [hx+l*ux, .013, l*uz, .012]], C if i % 2 else C2))
    knot_ = [ball("core", [hx, .06, 0], [.15, .11, .15], C2, blend=.02)]
    a = (hx, .11, 0); b = (.150, 1.24, 0)
    hold = [cyl("ferrule", [hx, .120, 0], .030, .045, DK, round=.3), rod("socket", a, (a[0]+(b[0]-a[0])*.09, a[1]+(b[1]-a[1])*.09, 0), .020, DK, round_=.4)]
    stick = [rod("stick", a, b, .013, M, round_=1)]
    grip = [rod("grip", (a[0]+(b[0]-a[0])*.86, a[1]+(b[1]-a[1])*.86, 0), b, .019, DK, round_=.8)]
    return "Mop and bucket: tapered bucket with wringer and bail, a string mop leaning against it", [layer("Plastic", "plastic", tub), layer("Plastic_wringer", "plastic", wr),
        layer("Steel_bail", "steel", bail), layer("Cotton", "cotton", strands+knot_), layer("Steel", "steel", stick, finish="painted"), layer("Plastic_grip", "plastic", hold+grip)], T(FLOOR, aka=["mop", "mop bucket"])


run(__file__)
