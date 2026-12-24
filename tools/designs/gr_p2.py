"""Greek props, batch gr_p2. Usage: python tools/designs/gr_p2.py [name ...]   writes greek/props/.../candidates/cNN.json"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, ball, grp, rad, lin, L, almond, lathe
from ro_p1 import smooth, turned, body, bore, torus, spline, T
from gr_p1 import band, meander, tongues, laurel, zigzag, ringof
import classical_kit as K

CLAY, CLAY_D, BLACK, BLACK_D, WHITE = "#c26a3a", "#96502f", "#343438", "#242427", "#e8dfc6"
BRONZE, BRONZE_L, BRONZE_D, IRON, STEEL = "#85703f", "#a68c50", "#5e4f2e", "#565a5f", "#9a9fa5"
MARBLE, MARBLE_D, LEATHER, LEATHER_D = "#e2ddd1", "#b9b3a5", "#7a4527", "#5a3320"
WOOD, WOOD_D, WOOD_L, BONE, REED = "#7a4a2c", "#4a2f20", "#b98d5a", "#dccfae", "#dab871"

D = {}
def design(path, c="c01"):
    def reg(f):
        D[path.split("/")[1]] = (path, c, f); return f
    return reg


def tags(is_, aka, layers, mount="surface", setting=("home",), **k):
    return T(is_, aka, layers, mount, setting, style=["classical"], **k)


def M(material, *finish, **k):
    return {"material": material, **({"finish": list(finish)} if finish else {}), **k}


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "color": c, "round": k.pop("round", 1), "blend": k.pop("blend", 0), **k}


def ribbon(n, pts, w, th, c, **k):
    """A flat soft strap: fine spline strands side by side, melted together. pts: (x, y, z, nx, ny, nz), n the face normal.
    Drawn 4x in a group of size .25, because a spline is never thinner than radius .01."""
    off = max(w-th, 0)/2
    sides = []
    for i, p in enumerate(pts):
        a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]
        t = [b[j]-a[j] for j in range(3)]; m = p[3:]
        v = [t[1]*m[2]-t[2]*m[1], t[2]*m[0]-t[0]*m[2], t[0]*m[1]-t[1]*m[0]]; l = math.hypot(*v) or 1
        sides.append([x/l for x in v])
    strands = [spline(f"s{u}", [[4*(p[j]+u*off*v[j]) for j in range(3)]+[2*th] for p, v in zip(pts, sides)], c, blend=.012 if q else 0) for q, u in enumerate((-1, 0, 1) if off else (0,))]
    return grp(n, [grp("fine", strands, size=.25)], **k)


# ================================================================ redone
@design("containers/flask_pilgrim", "c02")
def flask_pilgrim():
    R, cy, th = .118, .114, .128
    neck = smooth([(.042, .214), (.028, .240), (.026, .272), (.031, .288)])
    sh = [ball("Belly", [0, cy, 0], [2*R, 2*R, th], CLAY),
          body("Neck", neck, CLAY, N=10, blend=.02), torus("Lip", [0, .290, 0], .032, .010, CLAY, blend=.004),
          torus("neck_ring", [0, .262, 0], .028, .005, CLAY, blend=.002),
          cyl("foot", [0, .008, 0], .045, .018, CLAY, blend=.014, round=.3),
          grp("Lugs", [torus("eye", [.096, .186, 0], .017, .009, CLAY, rotate=[90, 0, 0])], blend=.01, mirror="x"),
          torus("neck_line", [0, .242, 0], .0285, .004, BLACK),
          box("flat", [0, -.05, 0], [.4, .1, .4], CLAY, mode="sub"),
          ball("hollow", [0, cy, 0], [2*R-.022, 2*R-.022, th-.022], CLAY_D, mode="sub"),
          cyl("bore", [0, .25, 0], .016, .13, CLAY_D, mode="sub")]
    W = .030
    strap_ = [ribbon("strap", [(-.104, .190, .004, -.6, .8, .2), (-.102, .160, .040, -.5, .4, .8), (-.062, .112, .062, -.1, 0, 1), (.006, .072, .069, 0, 0, 1),
                               (.068, .038, .058, .2, .3, 1), (.116, .008, .070, 0, 1, 0), (.172, .006, .082, 0, 1, 0), (.212, .006, .044, 0, 1, 0), (.190, .006, -.002, 0, 1, 0),
                               (.156, .026, -.008, .7, .7, 0), (.142, .095, -.002, 1, .1, 0), (.134, .158, 0, 1, .3, 0), (.104, .190, 0, .6, .8, 0)], .028, .009, LEATHER),
              grp("knots", [ball("knot", [.102, .188, 0], [.028, .028, .032], LEATHER)], mirror="x")]
    return ("Mass: a smooth flattened ball on a small flat foot. Cut: thin-walled hollow, neck bore. Added: short neck with rolled lip, two eyes on the shoulders, one flat soft strap tied through the eyes that drapes across the face and lies loose on the ground.",
            tags("flask", ["pilgrim flask", "water flask", "canteen", "bottle"], {"Terracotta": M("terracotta", "polished", hollow=True), "Leather": M("leather")}, setting=("camp", "road"),
                 sockets={"water": {"for": "water", "at": [0, .17, 0], "size": .14}}),
            [L("Terracotta", sh, .4), L("Leather", strap_, .85)])


@design("ceramics/krater_volute", "c02")
def krater_volute():
    f = smooth([(.062, .075), (.112, .112), (.156, .185), (.176, .270), (.170, .330), (.136, .378), (.112, .415), (.112, .455), (.128, .490), (.156, .515)])
    V, cx, cy, t = .066, .192, .556, .044
    e = V*.86
    vol = K.scroll("v", V, t, CLAY, turns=1.7, eye=.22, rim=.15, lead=((-e, -V*.55), (-e*1.01, 0), (-e*.72, e*.70)), hand=-1)
    sh = [body("Body", f, CLAY, N=22), body("Foot", smooth([(.112, 0), (.114, .020), (.082, .038), (.052, .058), (.050, .075), (.066, .090)]), CLAY, N=14, blend=.008),
          torus("foot_line", [0, .011, 0], .112, .007, BLACK),
          torus("collar", [0, .078, 0], .056, .011, CLAY, blend=.004),
          grp("Volutes", [grp("scroll", [vol], at=[cx, cy, 0])], mirror="x"),
          grp("Stems", [spline("stem", [(f(.33)-.012, .322, 0, .022), (.200, .372, 0, .017), (.232, .430, 0, .015), (cx+e+.002, .488, 0, .015), (cx+e-.001, cy-.004, 0, .011)], CLAY)], blend=.008, mirror="x"),
          band("Neck_leaves", f, .428, .470, BLACK, tongues(BLACK), 26, grow=.003),
          band("Garland", f, .250, .304, BLACK, laurel(BLACK), 16, grow=.003),
          band("Low", f, .150, .176, BLACK, zigzag(BLACK), 20, grow=.003),
          torus("Lip", [0, .515, 0], .153, .014, CLAY, blend=.006), torus("lip_line", [0, .528, 0], .152, .0045, BLACK),
          bore("Inside", f, .018, .12, CLAY_D, N=22)]
    return ("Mass: turned krater with a tall neck on a moulded foot. Cut: the hollow. Added: on each side one handle rising from the shoulder into a single wound scroll above the rim; tongue, garland and zigzag bands in black.",
            tags("krater", ["volute krater", "vase", "mixing bowl", "wine bowl", "urn"], {"Terracotta": M("terracotta", "painted", hollow=True)}, setting=("palace", "shrine"),
                 sockets={"wine": {"for": "wine", "at": [0, .46, 0], "size": .20}}),
            [L("Terracotta", sh, .4)])


@design("tableware/kylix", "c02")
def kylix():
    f = smooth([(.024, .058), (.076, .066), (.118, .088), (.140, .120), (.147, .160)])
    ye = .110

    def side(x, parts):
        e = .002
        tilt = math.degrees(math.atan((f(ye+e)-f(ye-e))/(2*e)))
        return grp("p", [grp("flat", parts, at=[0, ye, f(ye)], rotate=[tilt*.6, 0, 0])], rotate=[0, math.degrees(x/f(ye)), 0])

    ex = .066
    def paint(name, color, grow, make):
        keep = [grp(f"face{a}", [side(s*ex, make(s)) for s in (-1, 1)], rotate=[0, a, 0]) for a in (0, 180)]
        return grp(name, [body("shell", f, color, grow=grow, N=22), grp("keep", keep, mode="intersect")])

    lens = lambda a, b, c, y=0: almond("a", [0, y, 0], b, a, .09, c, rotate=[0, 0, 90])     # half width a, half height b
    disc = lambda r, c: [cyl("d", [0, 0, 0], r, .09, c, axis="z")]
    hole = lambda r, c: cyl("h", [0, 0, 0], r, .2, c, axis="z", mode="sub")
    brow = lambda s: [spline("b", [(x*s, y, 0, .0075) for x, y in ((-.056, .030), (-.022, .044), (.018, .045), (.058, .027))], CLAY)]
    sh = [body("Bowl", f, BLACK, N=22),
          body("Stem", smooth([(.070, 0), (.073, .012), (.040, .020), (.019, .032), (.018, .048), (.034, .064)]), BLACK, N=14, blend=.006),
          torus("foot_edge", [0, .007, 0], .069, .0068, CLAY), torus("stem_ring", [0, .038, 0], .019, .0045, CLAY),
          grp("Handles", [spline("loop", [(.136, .134, .056, .014), (.182, .140, .056, .011), (.205, .148, .026, .011), (.208, .150, 0, .011),
                                          (.205, .148, -.026, .011), (.182, .140, -.056, .011), (.136, .134, -.056, .014)], BLACK)], blend=.008, mirror="x"),
          paint("EyeLine", CLAY, .0035, lambda s: [lens(.060, .036, CLAY), lens(.050, .028, CLAY) | {"mode": "sub"}]),
          paint("Brows", CLAY, .0038, brow),
          paint("EyeWhite", WHITE, .0036, lambda s: [lens(.050, .028, WHITE), hole(.026, WHITE)]),
          paint("Iris", CLAY, .0036, lambda s: disc(.026, CLAY) + [hole(.019, CLAY)]),
          paint("IrisRing", BLACK_D, .0036, lambda s: disc(.019, BLACK_D) + [hole(.008, BLACK_D)]),
          paint("Glint", WHITE, .0036, lambda s: disc(.008, WHITE)),
          grp("Nose", [body("shell", f, CLAY, grow=.0035, N=22), grp("keep", [grp(f"n{a}", [grp("t", [box("n", [0, .094, f(.094)], [.012, .042, .09], CLAY, round=.8)], rotate=[0, a, 0])]) for a in (0, 180)], mode="intersect")]),
          torus("Lip", [0, .159, 0], .145, .0065, CLAY, blend=.003),
          bore("Inside", f, .010, .070, BLACK_D, N=22),
          torus("tondo", [0, .0745, 0], .050, .0055, CLAY)]
    return ("Mass: wide shallow bowl on a thin stem and disc foot. Cut: the hollow. Added: two level loop handles; on each face of the outside two big raised eyes with brows that fill the wall, a nose between; a ring in the floor.",
            tags("kylix", ["cup", "wine cup", "drinking cup", "eye cup", "bowl"], {"Terracotta": M("terracotta", "painted", "glazed", hollow=True)}, setting=("home", "tavern"),
                 sockets={"wine": {"for": "wine", "at": [0, .145, 0], "size": .26}}),
            [L("Terracotta", sh, .25)])


@design("kitchen/pestle_marble", "c02")
def pestle_marble():
    pts = [(-.012, .010, .030), (-.012, .050, .032), (-.010, .120, .035), (-.003, .200, .040), (.008, .275, .045), (.018, .320, .048)]
    sh = [spline("Body", [(x, y, 0, r) for x, y, r in pts], MARBLE),
          box("flat", [0, -.1, 0], [.4, .2, .4], MARBLE, mode="sub")]
    return ("One smooth tapering club of stone, slightly bent like a thumb: narrow grip end down with a flat to stand on, thick rounded grinding end up.",
            tags("pestle", ["marble pestle", "grinder", "crusher", "masher"], {"Marble": M("marble", "polished")}, mount="held", setting=("kitchen", "laboratory"), scale=2),
            [L("Marble", sh, .35)])


# ================================================================ furniture
@design("furniture/table_tripod_bowl")
def table_tripod_bowl():
    f = smooth([(.070, .690), (.170, .712), (.242, .760), (.270, .815), (.280, .850)])
    leg = grp("leg", [spline("l", [(0, .025, .335, .017), (0, .055, .292, .016), (0, .14, .272, .016), (0, .42, .262, .016), (0, .70, .250, .017), (0, .80, .268, .019)], BRONZE),
                      box("toe", [0, .012, .350], [.052, .024, .080], BRONZE, round=.4, blend=.012),
                      ball("knob", [0, .795, .272], [.056, .056, .056], BRONZE_L, blend=.006),
                      torus("hang", [0, .710, .296], .062, .012, BRONZE_L, rotate=[90, 0, 0])])
    p = [(.262*math.sin(math.radians(a)), .42, .262*math.cos(math.radians(a))) for a in (0, 120, 240)]
    sh = [body("Bowl", f, BRONZE, N=16), torus("Lip", [0, .852, 0], .282, .016, BRONZE_L, blend=.005),
          grp("Legs", [leg], repeat=rad(3, 0), blend=.006),
          *[rod(f"brace{i}", p[i], (0, .42, 0), .013, BRONZE_D, blend=.008) for i in range(3)],
          *[rod(f"tie{i}", p[i], p[(i+1) % 3], .012, BRONZE, blend=.008) for i in range(3)],
          ball("hub", [0, .42, 0], [.05, .05, .05], BRONZE_L, blend=.01),
          bore("Inside", f, .016, .712, BRONZE_D, N=16)]
    return ("Mass: a turned bronze bowl carried on three thin legs with flat toes, a ring hanging under a knob at each leg head, a triangular brace half way down. Cut: the hollow.",
            tags("washbasin", ["basin", "wash bowl", "tripod", "bronze basin", "bowl stand"], {"Bronze": M("bronze", "polished", hollow=True)}, mount="ground", setting=("bath", "home", "bedroom"),
                 sockets={"water": {"for": "water", "at": [0, .82, 0], "size": .48}}),
            [L("Bronze", sh, .35, 1)])


@design("furniture/table_round_three")
def table_round_three():
    top = .66
    path = [(0, top-.075, .262, .040), (0, .50, .300, .046), (0, .40, .290, .031), (0, .27, .222, .020), (0, .15, .205, .017), (0, .075, .228, .019), (0, .048, .248, .022)]
    leg = grp("leg", [spline("l", path, WOOD),
                      box("block", [0, top-.085, .262], [.07, .09, .06], WOOD, round=.15, blend=.012),
                      grp("hoof", [ball("h", [0, .036, .262], [.056, .09, .075], WOOD_D), box("sole", [0, -.05, .262], [.2, .1, .2], WOOD_D, mode="sub"),
                                   box("cleft", [0, .02, .31], [.008, .07, .07], BLACK_D, mode="sub")], blend=.006),
                      torus("fetlock", [0, .078, .229], .019, .005, WOOD_D, rotate=[-30, 0, 0]),
                      ball("hock", [0, .40, .305], [.036, .06, .034], WOOD, blend=.02)])
    sh = [K.turned("top", [("r", .016, .352), ("f", .030, .372), ("f", .006, .362)], WOOD_L, at=[0, top-.040, 0]),
          torus("top_line", [0, top+.012, 0], .322, .004, WOOD_D, mode="sub"),
          grp("apron", [cyl("o", [0, top-.065, 0], .292, .058, WOOD), cyl("i", [0, top-.065, 0], .262, .2, WOOD, mode="sub")]),
          torus("apron_bead", [0, top-.094, 0], .290, .007, WOOD_D),
          grp("Legs", [leg], repeat=rad(3, 0))]
    return ("Mass: round moulded board on a thin apron ring and three deer legs: bulging thigh, hock, thin shank, cloven hoof.",
            tags("table", ["round table", "three legged table", "side table", "tripod table"], {"Wood": M("lumber", "polished")}, mount="ground", setting=("home", "palace", "tavern")),
            [L("Wood", sh, .45)])


@design("furniture/kline_greek")
def kline_greek():
    W, Dp, rail = 1.90, .80, .44
    def leg(n, x, H):
        h = H
        k = [box("board", [x, h/2, 0], [.13, h, .075], WOOD),
             cyl("waist", [x-.095, .19, 0], .065, .3, WOOD_D, axis="z", mode="sub"), cyl("waist2", [x+.095, .19, 0], .065, .3, WOOD_D, axis="z", mode="sub"),
             box("notch", [x, .19, 0], [.022, .10, .3], WOOD_D, mode="sub", round=1),
             grp("eyes", [cyl("eye", [sx, y, .036], .030, .014, BRONZE_L, axis="z") for sx in (x-.036, x+.036) for y in (.105, .275)]),
             box("shoe", [x, .025, 0], [.145, .05, .09], WOOD_D, round=.1),
             box("collar", [x, .345, 0], [.150, .028, .09], WOOD_D, round=.2),
             K.rosette("rose", .045, .022, BRONZE_L, at=[x, rail, .036], petals=8)]
        return grp(n, k)
    xl, xr = -W/2+.09, W/2-.09
    half = [leg("leg_head", xl, rail+.19), leg("leg_foot", xr, rail+.05)]
    frame = [grp("front", half, at=[0, 0, Dp/2-.04]), grp("back", [leg("leg_head", xl, rail+.19), leg("leg_foot", xr, rail+.05)], at=[0, 0, -Dp/2+.04], rotate=[0, 0, 0]),
             box("rail_f", [0, rail, Dp/2-.045], [W-.12, .085, .05], WOOD, round=.1, mirror="z"),
             box("rail_line", [0, rail-.014, Dp/2-.018], [W-.34, .012, .014], BRONZE_L, mirror="z"),
             box("rail_e", [xl, rail, 0], [.05, .085, Dp-.1], WOOD, round=.1), box("rail_e2", [xr, rail, 0], [.05, .085, Dp-.1], WOOD, round=.1),
             box("slats", [0, rail+.015, 0], [.09, .022, Dp-.08], WOOD_D, repeat=lin(9, sx=.18)),
             grp("headrest", [spline("post", [(xl+.02, rail+.02, 0, .032), (xl-.01, rail+.17, 0, .026), (xl-.055, rail+.29, 0, .024), (xl-.115, rail+.345, 0, .024)], WOOD)], at=[0, 0, Dp/2-.05], mirror=None) if False else
             grp("headrest", [grp("post", [spline("post", [(xl+.01, rail+.10, Dp/2-.05, .032), (xl-.01, rail+.22, Dp/2-.05, .027), (xl-.06, rail+.33, Dp/2-.05, .026), (xl-.12, rail+.37, Dp/2-.05, .026)], WOOD),
                                        ball("finial", [xl-.128, rail+.373, Dp/2-.05], [.075, .075, .075], BRONZE_L)], mirror="z"),
                              box("panel", [xl-.040, rail+.265, 0], [.030, .15, Dp-.09], WOOD_L, rotate=[0, 0, 24], round=.15),
                              cyl("roll", [xl-.115, rail+.365, 0], .024, Dp-.08, WOOD_D, axis="z", round=.3)])]
    mx0, mx1 = xl+.02, xr+.08
    mc, ml = (mx0+mx1)/2, mx1-mx0
    mat = [box("mattress", [mc, rail+.098, 0], [ml, .120, Dp-.07], "#d9cbb0", round=.45),
           grp("stripes", [box("shell", [mc, rail+.098, 0], [ml+.008, .128, Dp-.062], "#a63a2b", round=.45),
                           grp("keep", [box("s", [mc, rail+.098, 0], [.07, .3, 1.2], "#a63a2b", repeat=lin(8, sx=.21)),
                                        box("t", [mc, rail+.098, 0], [.02, .3, 1.2], "#a63a2b", repeat=lin(8, sx=.21))], mode="intersect")]),
           box("piping", [mc, rail+.100, 0], [ml+.02, .016, Dp-.05], "#7a2e22", round=1)]
    return ("Mass: a long low bed frame on four flat cut-out legs (waisted, with volute eyes and a slot), the head pair taller and carrying a raked curving headrest; a striped mattress lies on it. No table, no cushion.",
            tags("couch", ["banquet couch", "kline", "bed", "sofa", "daybed"], {"Wood": M("lumber", "polished"), "Cloth_mattress": M("linen")}, mount="ground", setting=("home", "palace", "bedroom"),
                 parts={"mattress": {"layers": ["Cloth_mattress"], "joint": "loose"}}),
            [L("Wood", frame, .45), L("Cloth_mattress", mat, .9)])


# ================================================================ kitchen
@design("kitchen/brazier_clay")
def brazier_clay():
    f = smooth([(.118, .052), (.116, .09), (.122, .17), (.136, .24), (.150, .29)])
    rest = grp("rest", [spline("r", [(0, .292, .150, .024), (0, .320, .140, .019), (0, .336, .118, .014)], CLAY, blend=.012)])
    sh = [body("Body", f, CLAY, N=14),
          torus("Rim", [0, .290, 0], .148, .017, CLAY, blend=.01), torus("Base", [0, .058, 0], .116, .013, CLAY, blend=.008),
          grp("Feet", [box("foot", [0, .030, .098], [.075, .062, .050], CLAY, round=.3)], repeat=rad(4, 0), blend=.012, rotate=[0, 45, 0]),
          grp("Rests", [rest], repeat=rad(3, 0), rotate=[0, 60, 0]),
          grp("Lugs", [torus("lug", [.146, .215, 0], .024, .009, CLAY, rotate=[90, 0, 0])], blend=.008, mirror="x"),
          box("door_frame", [0, .118, .104], [.116, .096, .030], CLAY, round=.12, blend=.008), cyl("door_arch", [0, .162, .104], .058, .030, CLAY, axis="z", blend=.008),
          bore("Inside", f, .018, .068, CLAY_D, N=14),
          box("door", [0, .112, .13], [.082, .078, .12], BLACK_D, mode="sub"), cyl("door_top", [0, .150, .13], .041, .12, BLACK_D, axis="z", mode="sub"),
          grp("vents", [cyl("v", [0, .24, .14], .011, .06, BLACK_D, axis="z")], mode="sub", repeat=rad(4, 0), rotate=[0, 45, 0])]
    import random
    r = random.Random(3)
    coal = [cyl("bed", [0, .212, 0], .112, .022, "#2b2a29", round=.3)]
    for i in range(14):
        a, q = i*2.4, .09*math.sqrt((i+.5)/14)
        s = r.uniform(.034, .052)
        coal.append(box(f"coal{i}", [round(q*math.cos(a), 3), round(.236+r.uniform(0, .03)*(1-q/.1), 3), round(q*math.sin(a), 3)], [s, s*.8, s*.9], r.choice(["#2b2a29", "#45423f", "#1f1e1e"]),
                        rotate=[r.randint(-40, 40), r.randint(0, 90), r.randint(-40, 40)], round=.12))
    return ("Mass: a flaring clay pot-stove on four stubby feet. Cut: the hollow, an arched fire door in a raised frame, four vents. Added: three pot rests leaning in from the rim, two ring lugs, a bed of unlit charcoal inside.",
            tags("brazier", ["stove", "clay stove", "cooker", "fire pot", "grill"], {"Terracotta": M("terracotta", hollow=True), "Charcoal": M("charcoal")}, setting=("kitchen", "home", "camp"),
                 sockets={"flame": {"for": "fire", "at": [0, .262, 0], "size": .17}}),
            [L("Terracotta", sh, .8), L("Charcoal", coal, .9)])


# ================================================================ instruments
@design("instruments/aulos")
def aulos():
    def pipe(s):
        bx, tx = s*.050, s*.012
        P = lambda y: (bx+(tx-bx)*y/.44, y, 0)
        tube = [rod("tube", P(.004), P(.44), .0125, REED, round=.1),
                {**rod("bell", P(0), P(.034), .0185, REED, round=.3), "blend": .012},
                {**rod("lip", P(0), P(.008), .0215, REED, round=.6), "blend": .004},
                {**rod("bulb1", P(.405), P(.435), .0175, REED, round=1), "blend": .006},
                {**rod("bulb2", P(.438), P(.462), .0155, REED, round=1), "blend": .004},
                rod("reed", P(.455), P(.500), .0062, "#a8823f", round=.5),
                {**rod("bore", P(-.02), P(.03), .0095, WOOD_D, round=0), "mode": "sub"}]
        tube += [cyl(f"hole{i}", [P(y)[0], y, .0125], .0058, .014, WOOD_D, axis="z", mode="sub") for i, y in enumerate((.085, .125, .165, .205, .245, .29))]
        return grp(f"pipe{s}", tube)
    bind = lambda n, y, w, h: box(n, [0, y, 0], [w, h, .033], LEATHER, round=.45)
    leather = [grp("wrap", [bind("a", .378, .066, .016), bind("b", .361, .068, .016), bind("c", .344, .070, .016)]),
               ribbon("loop", [(.030, .350, .014, 0, 0, 1), (.078, .320, .006, 0, 0, 1), (.100, .230, 0, 0, 0, 1), (.104, .140, 0, 0, 0, 1),
                               (.086, .105, 0, 0, 0, 1), (.070, .140, -.004, 0, 0, 1), (.062, .240, -.008, 0, 0, 1), (.034, .340, -.012, 0, 0, 1)], .012, .007, LEATHER_D)]
    return ("Two reed pipes of one instrument in a narrow V, meeting at the mouth end: flared bells, turned bulbs and reeds, finger holes down the front; a leather wrap ties them and carries a hanging wrist loop.",
            tags("aulos", ["double pipe", "double flute", "flute", "pipes", "reed pipe"], {"Reed": M("reed", "polished"), "Leather": M("leather")}, mount="held", setting=("temple", "theatre", "festival")),
            [L("Reed", [pipe(-1), pipe(1)], .5), L("Leather", leather, .8)])


@design("instruments/cymbal")
def cymbal():
    disc = [cyl("brim", [0, .007, 0], .195, .014, BRONZE, round=.4),
            torus("edge", [0, .011, 0], .188, .009, BRONZE_L, blend=.004),
            ball("dome", [0, .004, 0], [.19, .14, .19], BRONZE, blend=.016),
            torus("g1", [0, .0145, 0], .165, .0028, BRONZE_D, mode="sub"), torus("g2", [0, .0145, 0], .122, .0028, BRONZE_D, mode="sub"),
            torus("g3", [0, .016, 0], .150, .0045, BRONZE_L, blend=.002),
            ball("button", [0, .074, 0], [.044, .022, .044], BRONZE_L, blend=.008),
            box("under", [0, -.1, 0], [.6, .2, .6], BRONZE, mode="sub"),
            ball("hollow", [0, -.004, 0], [.165, .12, .165], BRONZE_D, mode="sub")]
    strap_ = [ribbon("loop", [(-.012, .080, 0, -1, 0, 0), (-.055, .130, 0, -1, .2, 0), (-.052, .190, 0, -.7, .7, 0), (0, .215, 0, 0, 1, 0),
                              (.052, .190, 0, .7, .7, 0), (.055, .130, 0, 1, .2, 0), (.012, .080, 0, 1, 0, 0)], .022, .010, LEATHER),
              ball("knot", [0, .088, 0], [.044, .030, .040], LEATHER_D)]
    return ("One hand cymbal lying on its rim: flat grooved brim, hollow central dome, a leather finger loop knotted through the top.",
            tags("cymbal", ["hand cymbal", "finger cymbal", "gong", "percussion"], {"Bronze": M("bronze", "polished", hollow=True), "Leather": M("leather")}, setting=("temple", "festival", "theatre"), scale=2),
            [L("Bronze", disc, .3, 1), L("Leather", strap_, .8)])


# ================================================================ writing, town, market
@design("writing/scroll_tied")
def scroll_tied():
    R, H, y = .046, .32, .048
    PAP, PAP_D = "#dcc592", "#a98d5c"
    spiral = K.spiral(R-.008, .010, 2.6, start=200, step=30)
    groove = lambda n, x: spline(n, [(x, y+b, a, .010) for a, b in spiral], PAP_D)
    sh = [cyl("roll", [0, y, 0], R, H, PAP, axis="x", round=.04),
          grp("coil_r", [grp("fine", [spline("s", [(a*4, b*4, 0, .010) for a, b in spiral], PAP_D)], size=.25, at=[0, 0, 0])], at=[H/2, y, 0], rotate=[0, 90, 0], mode="sub"),
          grp("coil_l", [grp("fine", [spline("s", [(a*4, b*4, 0, .010) for a, b in spiral], PAP_D)], size=.25)], at=[-H/2, y, 0], rotate=[0, -90, 0], mode="sub"),
          grp("edge", [box("flap", [0, 0, R-.001], [H-.008, .030, .005], PAP, round=.3, rotate=[-4, 0, 0])], at=[0, y, 0], rotate=[-42, 0, 0]),
          box("flat", [0, -.05, 0], [.6, .1, .3], PAP, mode="sub")]
    CORD = "#8c5a30"
    turns = [grp(f"turn{i}", [torus("t", [0, 0, 0], R+.003, .0042, CORD, rotate=[0, 0, 90])], at=[x, y, 0]) for i, x in enumerate((-.010, -.001, .008))]
    cord = [*turns, ball("knot", [0, y+R*.72, R*.72], [.020, .018, .020], CORD),
            ribbon("tail1", [(0, y+R*.72, R*.75, 0, 1, 1), (.012, .060, .062, 0, .4, 1), (.030, .012, .074, 0, 1, .3), (.064, .0045, .090, 0, 1, 0), (.090, .0045, .086, 0, 1, 0)], .008, .008, CORD),
            ribbon("tail2", [(0, y+R*.72, R*.75, 0, 1, 1), (-.010, .056, .060, 0, .4, 1), (-.016, .012, .070, 0, 1, .3), (-.030, .0045, .098, 0, 1, 0), (-.022, .0045, .116, 0, 1, 0)], .008, .008, CORD),
            box("cord_flat", [0, -.05, 0], [.6, .1, .3], CORD, mode="sub")]
    return ("A tightly rolled sheet lying on its side: the coil cut as a spiral into both ends, the loose outer edge along the top; three turns of cord round the middle, knotted, two ends trailing.",
            tags("scroll", ["papyrus", "rolled scroll", "letter", "document", "manuscript"], {"Paper": M("paper", hollow=True), "Rope": M("rope")}, setting=("library", "office", "school")),
            [L("Paper", sh, .9), L("Rope", cord, .9)])


@design("town/sundial_hemicycle")
def sundial_hemicycle():
    W, Dp, y0, top, R = .62, .30, .085, .43, .245
    zf = Dp/2
    def lions(x):
        return grp(f"paw{x}", [box("leg", [x, .060, zf-.015], [.085, .075, .085], MARBLE, round=.3), ball("paw", [x, .030, zf+.022], [.095, .060, .080], MARBLE, blend=.022),
                               *[ball(f"toe{i}", [x+dx, .020, zf+.056], [.030, .036, .036], MARBLE, blend=.005) for i, dx in enumerate((-.029, 0, .029))],
                               box("sole", [x, -.05, zf], [.2, .1, .2], MARBLE, mode="sub")])
    hours = [grp(f"h{a}", [box("line", [0, -R/2-.02, -R/2], [.007, R+.06, R+.05], MARBLE_D)], rotate=[0, 0, a]) for a in range(-75, 76, 15)]
    shell = lambda n, t: grp(n, [ball("o", [0, 0, 0], [2*R+.004]*3, MARBLE_D), ball("i", [0, 0, 0], [2*(R-.007)]*3, MARBLE_D, mode="sub")])
    day = lambda n, z: grp(n, [shell("s", 0), box("k", [0, -.2, z], [.8, .4, .008], MARBLE_D, mode="intersect")])
    sh = [box("base", [0, y0/2+.022, 0], [W+.04, .048, Dp+.02], MARBLE),
          box("block", [0, (y0+top)/2, -.005], [W-.06, top-y0, Dp-.02], MARBLE),
          box("cap_l", [W/2-.04, y0+.035, 0], [.055, .07, Dp+.01], MARBLE, mirror="x"),
          lions(-W/2+.03), lions(W/2-.03),
          box("back_feet", [W/2-.045, .040, -zf+.03], [.08, .08, .07], MARBLE, round=.2, mirror="x"),
          ball("bowl", [0, top, zf-.015], [2*R]*3, MARBLE, mode="sub"),
          grp("lines", [shell("shell", 0), grp("keep", [*hours, day("d", -.09).get("children", [None, None])[1] | {"mode": "add"}], mode="intersect")], at=[0, top, zf-.015]),
          grp("arcs", [ball("o", [0, 0, 0], [2*R+.004]*3, MARBLE_D), ball("i", [0, 0, 0], [2*(R-.007)]*3, MARBLE_D, mode="sub"),
                       grp("keep", [box("k1", [0, -.2, -.075], [.8, .4, .009], MARBLE_D), box("k2", [0, -.2, -.150], [.8, .4, .009], MARBLE_D)], mode="intersect")], at=[0, top, zf-.015]),
          box("front_cut", [0, top+.05, zf+.045], [1, .2, .1], MARBLE, mode="sub", rotate=[45, 0, 0])]
    zg = zf-.015
    bronze = [spline("pointer", [(0, top+.004, zg-R-.035, .016), (0, top+.004, zg-R+.04, .013), (0, top+.002, zg-.085, .010)], BRONZE),
              rod("brace", (0, top+.002, zg-.11), (0, top-.085, zg-R+.04), .0085, BRONZE_D),
              box("plug", [0, top+.004, zg-R-.026], [.05, .020, .034], BRONZE_D, round=.2)]
    return ("Mass: a marble block on a plinth with lion paws at the front corners. Cut: a quarter sphere hollowed from the top and front, hour meridians and two day arcs standing in it. Added: a bronze pointer reaching over the hollow from the back edge.",
            tags("sundial", ["sun dial", "clock", "hemicycle", "solar clock"], {"Marble": M("marble"), "Bronze": M("bronze")}, mount="ground", setting=("town", "garden", "temple")),
            [L("Marble", sh, .5), L("Bronze", bronze, .35, 1)])


@design("market/weight_lead")
def weight_lead():
    LEAD, LEAD_D = "#7d8185", "#5d6064"
    H = .35
    sh = [box("block", [0, H/2, 0], [.40, H, .34], LEAD, round=.08),
          *[box(f"side{i}", [s*.30, H/2, 0], [.2, .8, .6], LEAD, mode="sub", rotate=[0, 0, s*8], blend=.01) for i, s in enumerate((-1, 1))],
          *[box(f"face{i}", [0, H/2, s*.27], [.8, .8, .2], LEAD, mode="sub", rotate=[-s*8, 0, 0], blend=.01) for i, s in enumerate((-1, 1))],
          torus("ring", [0, H+.042, 0], .048, .019, LEAD_D, rotate=[90, 0, 0], blend=.014)]
    # raised amphora on the front face, which leans back 8 degrees
    am = [ball("belly", [0, -.015, 0], [.090, .120, .040], LEAD), box("neck", [0, .060, 0], [.032, .050, .030], LEAD, round=.3, blend=.012),
          box("lip", [0, .088, 0], [.064, .016, .030], LEAD, round=.4), box("foot", [0, -.082, 0], [.050, .016, .030], LEAD, round=.4, blend=.008),
          grp("handles", [spline("h", [(.014, .074, 0, .010), (.046, .060, 0, .010), (.040, .012, 0, .010)], LEAD)], mirror="x")]
    sh.append(grp("amphora", am, at=[0, H*.47, .170], rotate=[-8, 0, 0]))
    return ("Mass: a heavy lead block tapering upward with a cast ring on top and a raised amphora as the city's mark on the front.",
            tags("weight", ["lead weight", "scale weight", "counterweight", "market weight"], {"Lead": M("lead")}, setting=("market", "shop", "harbour"), scale=2),
            [L("Lead", sh, .6, .8)])


@design("market/scales_standing")
def scales_standing():
    top, by, half = .53, .465, .200
    stand = [turned("foot", [(.108, 0), (.112, .012), (.092, .024), (.098, .034), (.062, .050), (.024, .068), (.016, .095)], BRONZE),
             cyl("column", [0, .27, 0], .0135, .38, BRONZE),
             *[torus(f"ring{i}", [0, y, 0], .016, .008, BRONZE_L, blend=.003) for i, y in enumerate((.10, .36, .435))],
             ball("knot", [0, .14, 0], [.052, .060, .052], BRONZE, blend=.012),
             box("yoke", [0, by, 0], [.032, .060, .030], BRONZE_L, round=.25),
             cyl("pin", [0, by, .012], .010, .030, BRONZE_L, axis="z"),
             turned("finial", [(.012, .485), (.022, .505), (.010, .520), (.007, .535)], BRONZE_L, blend=.004),
             torus("eye", [0, .552, 0], .019, .0075, BRONZE_L, rotate=[90, 0, 0])]
    z = .022
    beam = [box("beam", [0, by, z], [2*half, .018, .014], BRONZE_L, round=.25),
            ball("hub", [0, by, z], [.040, .040, .020], BRONZE_L, blend=.008),
            torus("end", [half, by, z], .014, .0065, BRONZE_L, rotate=[90, 0, 0], mirror="x")]
    hang, pan_y = by-.012, .185
    for s in (-1, 1):
        x = s*half
        pf = smooth([(.030, pan_y), (.060, pan_y+.008), (.078, pan_y+.028)])
        pan = [body("bowl", pf, BRONZE, N=8), torus("lip", [0, pan_y+.028, 0], .078, .0065, BRONZE_L, blend=.003), bore("in", pf, .009, pan_y+.008, BRONZE_D, N=8)]
        chains = [rod(f"c{i}", (x, hang, z), (x+.075*math.sin(a), pan_y+.028, z+.075*math.cos(a)), .0055, BRONZE) for i, a in enumerate((math.radians(v) for v in (60, 180, 300)))]
        beam += [grp(f"pan{s}", pan, at=[x, 0, z]), *chains, ball(f"knot{s}", [x, hang, z], [.018]*3, BRONZE_L)]
    return ("Mass: a turned column on a moulded round foot with a forked head and a ring finial. Added: a level beam on a pin, a shallow pan hung from each end on three chains. Both pans empty, no weights.",
            tags("scales", ["balance", "weighing scales", "scale", "merchant scales"], {"Bronze": M("bronze", "polished", hollow=True), "Bronze_beam": M("bronze", "polished")}, setting=("market", "shop", "temple"),
                 parts={"beam": {"layers": ["Bronze_beam"], "joint": "hinge", "pivot": [0, by, 0], "axis": [0, 0, 1]}}),
            [L("Bronze", stand, .35, 1), L("Bronze_beam", beam, .35, 1)])


# ================================================================ arms
@design("arms/aspis")
def aspis():
    Y, R = .45, .45
    dome = [(.392, 0), (.386, .030), (.366, .064), (.322, .098), (.238, .122), (.130, .137), (0, .143)]
    lat = lambda n, pts, c, grow=0, dz=0: lathe(n, [0, Y, round(dz+pts[-1][1]/2, 4)], [[round(r+(grow if r else 0), 4), round(h-pts[-1][1]/2, 4)] for r, h in pts], c, rotate=[90, 0, 0])
    RED = "#8f3526"
    star = []
    for i in range(8):
        l = .245 if i % 2 == 0 else .165
        star.append(grp(f"ray{i}", [almond("r", [0, l*.55, 0], .034 if i % 2 == 0 else .026, l*.55, 1.0, RED)], rotate=[0, 0, i*45]))
    face = [lat("dome", dome, BRONZE_L),
            grp("flange", [cyl("o", [0, Y, .012], R, .024, BRONZE_L, axis="z", round=.3), cyl("i", [0, Y, 0], .388, .2, BRONZE_L, axis="z", mode="sub")]),
            grp("rim_bead", [torus("b", [0, 0, 0], R-.010, .012, BRONZE, rotate=[90, 0, 0])], at=[0, Y, .022]),
            grp("red_band", [torus("b", [0, 0, 0], .418, .009, RED, rotate=[90, 0, 0])], at=[0, Y, .023]),
            grp("studs", [ball("s", [0, 0, 0], [.020]*3, BRONZE_L, repeat=rad(32, .418, "z"))], at=[0, Y, .031]),
            grp("star", [lat("shell", dome, RED, grow=.002, dz=.006), grp("keep", [grp("s", star, at=[0, Y, 0]), cyl("hub", [0, Y, 0], .062, 1.0, RED, axis="z")], mode="intersect")]),
            ball("boss", [0, Y, .146], [.075, .075, .032], BRONZE),
            lat("hollow", [(.374, -.02), (.366, .026), (.346, .050), (.304, .080), (.224, .106), (.122, .121), (0, .127)], BRONZE_D) | {"mode": "sub"},
            ]
    zz = lambda u: .128-.10*(u/.34)**2*1.0
    arm = [spline("porpax", [(0, Y-.345, .048, .016), (0, Y-.22, .092, .012), (-.015, Y-.085, .070, .016), (-.020, Y, .048, .018), (-.015, Y+.085, .070, .016), (0, Y+.22, .092, .012), (0, Y+.345, .048, .016)], BRONZE),
           grp("sleeve", [box("s", [-.020, Y, .046], [.085, .130, .016], BRONZE, round=.35), box("s2", [-.020, Y, .070], [.070, .060, .040], BRONZE, round=.4)], blend=.012)]
    grip = [ribbon("grip", [(.205, Y+.085, .092, 0, 0, -1), (.245, Y+.045, .062, -.2, 0, -1), (.258, Y, .056, -.3, 0, -1), (.245, Y-.045, .062, -.2, 0, -1), (.205, Y-.085, .092, 0, 0, -1)], .030, .016, LEATHER),
            grp("anchors", [ball("a", [.205, Y+s*.087, .096], [.038, .034, .030], LEATHER_D) for s in (-1, 1)])]
    return ("Mass: a deep bronze bowl with a flat offset rim standing out all round. Cut: the hollow back. Added: eight-pointed star in red, a red ring and studs on the rim, the arm band across the middle of the back and a leather hand grip near the edge.",
            tags("shield", ["aspis", "hoplite shield", "round shield", "hoplon"], {"Bronze": M("bronze", "polished", hollow=True), "Leather": M("leather")}, mount="held", setting=("battlefield", "arena", "camp")),
            [L("Bronze", face+arm, .35, 1), L("Leather", grip, .8)])


@design("arms/greave")
def greave():
    path = [(0, .004, .000, .052), (0, .060, -.002, .047), (0, .140, -.006, .056), (0, .240, -.014, .076), (0, .310, -.010, .072), (0, .372, -.002, .058), (0, .405, .000, .062)]
    front = lambda y, x=0: [p[2]+p[3] for p in path if p[1] <= y][-1]
    def ridge(n, pts, r=.0105):
        return spline(n, [(x, y, z, r) for x, y, z in pts], BRONZE_L)
    sh = [spline("leg", path, BRONZE),
          ball("knee", [0, .430, .026], [.118, .110, .092], BRONZE, blend=.028),
          box("top_cut", [0, .60, -.0], [.4, .25, .4], BRONZE, mode="sub"), box("foot_cut", [0, -.07, 0], [.4, .17, .4], BRONZE, mode="sub"),
          spline("shin", [(0, .045, .040, .010), (0, .13, .046, .010), (0, .24, .058, .010), (0, .33, .056, .010), (0, .37, .056, .010)], BRONZE, blend=.016),
          grp("calf_lines", [ridge("m", [(.016, .075, .040), (.040, .165, .044), (.055, .250, .040), (.040, .325, .048), (.012, .372, .054)], .010)], mirror="x", blend=.008),
          grp("knee_ring", [torus("r", [0, 0, 0], .034, .0065, BRONZE_L, rotate=[90, 0, 0])], at=[0, .425, .0705], blend=.003),
          ball("knee_boss", [0, .425, .070], [.030, .040, .016], BRONZE_L, blend=.004),
          spline("hollow", [(0, -.05, .000, .042), (0, .060, -.002, .037), (0, .140, -.006, .047), (0, .240, -.014, .067), (0, .310, -.010, .063), (0, .372, -.002, .049), (0, .425, .004, .052), (0, .52, .004, .052)], BRONZE_D, mode="sub"),
          box("back", [0, .25, -.135], [.4, .7, .22], BRONZE_D, mode="sub", blend=.004),
          cyl("ankle_scoop", [0, .004, .06], .034, .10, BRONZE_D, axis="z", mode="sub")]
    return ("One greave standing as worn: a hollow shell swelling over the calf and open behind, a rounded knee cap rising at the top, raised shin ridge and two muscle lines, an arched cut at the ankle.",
            tags("greave", ["shin guard", "leg armour", "armor", "bronze greave"], {"Bronze": M("bronze", "polished", hollow=True)}, mount="held", setting=("battlefield", "arena", "camp")),
            [L("Bronze", sh, .3, 1)])


def blade(n, keys, y0, y1, t, c, rib=None, **k):
    """A leaf blade facing +z: keys (half width, y) turned, cut to a lens section of thickness t, so both edges are sharp."""
    f = smooth(keys); w = max(f(y0+(y1-y0)*i/40) for i in range(41))+.002
    R = (w*w+(t/2)**2)/t
    kids = [body("outline", f, c, N=22),
            cyl("lens_f", [0, (y0+y1)/2, R-t/2], R, y1-y0+.02, c, mode="intersect"), cyl("lens_b", [0, (y0+y1)/2, t/2-R], R, y1-y0+.02, c, mode="intersect")]
    return grp(n, kids, **k)


@design("arms/xiphos")
def xiphos():
    BONE_D = "#b7a47e"
    keys = [(.024, .148), (.021, .220), (.024, .300), (.039, .400), (.041, .455), (.032, .530), (.015, .590), (0, .625)]
    iron = [blade("Blade", keys, .148, .625, .016, STEEL),
            spline("midrib", [(0, .16, 0, .010), (0, .40, 0, .010), (0, .52, 0, .010)], STEEL),
            grp("tang", [box("t", [0, .09, 0], [.016, .12, .012], IRON)])]
    grip = [turned("grip", [(.019, .034), (.017, .050), (.022, .085), (.017, .122), (.019, .136)], BONE),
            *[torus(f"g{i}", [0, y, 0], .0215, .0035, BONE_D, mode="sub") for i, y in enumerate((.062, .074, .086, .098, .110))]]
    bronze = [box("guard", [0, .146, 0], [.104, .026, .038], BRONZE_L, round=.15),
              almond("guard_low", [0, .128, 0], .040, .016, .034, BRONZE_L, rotate=[0, 0, 0]) if False else box("guard_low", [0, .130, 0], [.058, .014, .032], BRONZE, round=.2),
              grp("pommel", [cyl("half", [0, .006, 0], .048, .030, BRONZE_L, axis="z"), box("cut", [0, -.05, 0], [.2, .1, .2], BRONZE_L, mode="sub")], at=[0, .000, 0]),
              box("pommel_neck", [0, .044, 0], [.046, .014, .032], BRONZE, round=.3),
              grp("pommel_mark", [torus("m", [0, 0, 0], .022, .004, BRONZE_D, rotate=[90, 0, 0])], at=[0, .016, .015], mirror=None) if False else
              ball("rivet", [0, .019, .014], [.017, .017, .010], BRONZE_D),
              ball("guard_rivet", [.030, .146, .018], [.012, .012, .010], BRONZE_D, mirror="x")]
    return ("Standing on its pommel, point up: a leaf-shaped blade waisted above the guard, sharp on both edges with a midrib; short bar guard, swelling grooved bone grip, half-round pommel.",
            tags("sword", ["xiphos", "short sword", "leaf sword", "blade"], {"Iron": M("iron"), "Bone_grip": M("bone"), "Bronze": M("bronze", "polished")}, mount="held", setting=("battlefield", "arena", "camp")),
            [L("Iron", iron, .35, 1), L("Bone_grip", grip, .55), L("Bronze", bronze, .35, 1)])


@design("arms/kopis")
def kopis():
    # spine-to-edge stations (y, back x, edge x): the blade hooks forward and is widest two thirds up
    st = [(.150, -.022, .018), (.230, -.026, .012), (.310, -.026, .014), (.390, -.016, .036), (.460, -.002, .066), (.530, .018, .092), (.590, .046, .110), (.640, .082, .118), (.668, .120, .124)]
    f_back = smooth([(x+.3, y) for y, x, _ in st]); f_edge = smooth([(x+.3, y) for y, _, x in st])
    n = 14
    steps = []
    for i in range(n):
        y = .150+(.668-.150)*(i+.5)/n
        a, b = f_back(y)-.3, f_edge(y)-.3
        ya, yb = .150+(.668-.150)*i/n, .150+(.668-.150)*(i+1)/n
        sb = math.degrees(math.atan2(f_back(yb)-f_back(ya), yb-ya))
        steps.append((ya, yb, f_back(ya)-.3, f_edge(ya)-.3, f_back(yb)-.3, f_edge(yb)-.3))
    # outline as a union of trapezoids: a box per step, its two sides trimmed along the chord
    seg = []
    for i, (ya, yb, a0, b0, a1, b1) in enumerate(steps):
        ym, h = (ya+yb)/2, yb-ya+.002
        def half(nm, x0, x1, s):
            ang = math.degrees(math.atan2(x1-x0, yb-ya)); xm = (x0+x1)/2
            return grp(nm, [box("h", [-s*.15, 0, 0], [.30, .4, .1], STEEL)], at=[xm, ym, 0], rotate=[0, 0, -ang], mode="intersect")
        seg.append(grp(f"seg{i}", [box("b", [(a0+b1)/2, ym, 0], [.40, h, .013], STEEL), half("e", b0, b1, 1), half("k", a0, a1, -1)]))
    iron = [*seg,
            spline("spine", [(f_back(y)-.3+.010, y, 0, .0105) for y in (.155, .23, .31, .39, .46, .53, .59, .635, .660)], STEEL),
            spline("fuller", [(f_back(y)-.3+.028, y, s*0, .010) for y in (.20, .30, .38)], IRON) if False else
            grp("fuller", [spline("f", [(f_back(y)-.3+.026, y, .0145, .010) for y in (.19, .28, .36, .44, .52, .585)], IRON)], mode="sub", mirror="z"),
            box("tang", [-.004, .115, 0], [.020, .09, .012], IRON)]
    bone = [spline("grip", [(-.003, .152, 0, .021), (-.008, .115, 0, .019), (-.012, .080, 0, .021), (-.008, .052, 0, .024)], BONE),
            ball("head", [.004, .036, 0], [.070, .072, .042], BONE, blend=.016),
            spline("beak", [(.022, .048, 0, .019), (.052, .046, 0, .014), (.064, .030, 0, .011), (.058, .014, 0, .010)], BONE, blend=.008),
            box("base", [0, -.05, 0], [.3, .1, .1], BONE, mode="sub"),
            torus("eye_ring", [0, 0, 0], .0125, .0038, "#8a7450", rotate=[90, 0, 0]) | {"at": [.004, .046, .0205], "mirror": "z"},
            spline("gape", [(.026, .030, .019, .010), (.046, .032, .016, .010), (.060, .022, .012, .010)], "#8a7450", mode="sub") | {"name": "gape"}]
    brass = [box("collar", [-.003, .150, 0], [.070, .022, .048], BRONZE_L, round=.2),
             ball("eye", [.004, .046, .0215], [.014, .014, .010], BRONZE_D, mirror="z"),
             grp("rivets", [ball("r", [-.010, .085, .020], [.013, .013, .010], BRONZE_L, repeat=lin(ny=2, sy=.035))], mirror="z")]
    return ("Standing on the pommel, point up: a single-edged blade narrow above the grip, then swelling and hooking forward, thick back with a fuller; the grip ends in a bird's head with its beak curled toward the edge.",
            tags("sword", ["kopis", "machete", "falchion", "curved sword", "blade"], {"Iron": M("iron"), "Bone_grip": M("bone"), "Bronze": M("bronze", "polished")}, mount="held", setting=("battlefield", "arena", "camp")),
            [L("Iron", iron, .35, 1), L("Bone_grip", bone, .55), L("Bronze", brass, .35, 1)])


@design("arms/spear_dory")
def spear_dory():
    ASH = "#9a6b42"
    wood = [turned("shaft", [(.025, .18), (.028, .7), (.0275, 1.4), (.024, 2.08)], ASH)]
    keys = [(.022, 2.09), (.026, 2.10), (.078, 2.17), (.072, 2.215), (.044, 2.29), (.020, 2.35), (0, 2.385)]
    iron = [blade("Head", keys, 2.09, 2.385, .022, STEEL),
            turned("socket", [(.029, 1.98), (.027, 2.04), (.021, 2.11), (.012, 2.17)], STEEL),
            spline("midrib", [(0, 2.08, 0, .014), (0, 2.20, 0, .012), (0, 2.30, 0, .010)], STEEL, blend=.006),
            torus("socket_ring", [0, 1.99, 0], .028, .007, IRON)]
    butt = [grp("spike", [box("pyr", [0, .075, 0], [.044, .15, .044], BRONZE, cone=.97)], at=[0, 0, 0]) if False else
            grp("spike", [box("block", [0, .085, 0], [.040, .17, .040], BRONZE),
                          *[grp(f"cut{a}", [box("c", [.120, .085, 0], [.2, .4, .2], BRONZE, rotate=[0, 0, -6.6])], rotate=[0, a, 0], mode="sub") for a in (0, 90, 180, 270)]]),
            turned("butt_socket", [(.022, .15), (.030, .165), (.029, .25), (.026, .27)], BRONZE),
            torus("butt_ring", [0, .262, 0], .029, .007, BRONZE_L), torus("butt_ring2", [0, .168, 0], .029, .008, BRONZE_L)]
    grip = [turned("wrap", [(.032, .98), (.033, 1.00), (.033, 1.24), (.032, 1.26)], LEATHER),
            grp("cords", [torus("c", [0, 0, 0], .033, .0055, LEATHER_D)], at=[0, 1.01, 0], repeat=lin(ny=8, sy=.031))]
    return ("Standing on its square bronze butt spike: long ash shaft, leather grip at the balance, iron socket and leaf head with sharp edges and a midrib.",
            tags("spear", ["dory", "hoplite spear", "lance", "pike"], {"Wood": M("lumber"), "Iron": M("iron"), "Bronze": M("bronze", "polished"), "Leather": M("leather")}, mount="held", setting=("battlefield", "arena", "camp")),
            [L("Wood", wood, .6), L("Iron", iron, .35, 1), L("Bronze", butt, .35, 1), L("Leather", grip, .85)])


# ================================================================ bath, religious, decor
@design("bath/louterion")
def louterion():
    f = smooth([(.092, .625), (.190, .655), (.300, .715), (.345, .775), (.352, .805), (.350, .830), (.392, .855), (.396, .880)])
    lobes = grp("lobe", [spline("l", [(0, y, f(y)-.006, r) for y, r in ((.650, .011), (.690, .018), (.735, .026), (.778, .029))], MARBLE)], repeat=rad(28, 0))
    sh = [K.turned("base", [("r", .045, .215), ("f", .020, .185), ("h", .040, .178, .130), ("r", .030, .140)], MARBLE),
          K.shaft("column", .50, .112, .084, MARBLE, flutes=18, plain=(.035, .035), at=[0, .130, 0]),
          K.turned("cap", [("r", .022, .102), ("f", .012, .090), ("o", .030, .090, .125)], MARBLE, at=[0, .598, 0]),
          body("Basin", f, MARBLE, N=20), lobes,
          torus("Rim", [0, .882, 0], .388, .020, MARBLE, blend=.006),
          torus("under_rim", [0, .815, 0], .354, .011, MARBLE),
          bore("Inside", f, .034, .735, MARBLE_D, N=20),
          torus("floor_ring", [0, .737, 0], .10, .008, MARBLE, blend=.004)]
    return ("Mass: a wide shallow marble basin on a fluted column with a moulded round base, all carved stone. Cut: the hollow and the flutes. Added: raised lobes round the underside, a thick rolled rim.",
            tags("washbasin", ["basin", "louterion", "font", "bird bath", "wash stand"], {"Marble": M("marble", "polished")}, mount="ground", setting=("bath", "temple", "garden"),
                 sockets={"water": {"for": "water", "at": [0, .85, 0], "size": .66}}),
            [L("Marble", sh, .4)])


@design("religious/altar_horned")
def altar_horned():
    a, H = .215, .56
    CL, CL_D, ASH = "#bd6b45", "#8c4a30", "#8d8982"
    plinth = K.square("plinth", a, [("f", .060, .050), ("o", .030, .048, .024), ("f", .016, .014), ("h", .022, .012, 0)], CL)
    cornice = K.square("cornice", a, [("h", .026, 0, .018), ("f", .014, .022), ("o", .032, .022, .050), ("f", .034, .052)], CL, at=[0, H-.106, 0])
    def horn_(n, x, z):
        return grp(n, [box("h", [x, H+.045, z], [.115, .10, .115], CL, round=.3),
                       cyl("top", [x, H+.092, z], .057, .115, CL, axis="z", blend=.008),
                       K.scroll("s", .046, .020, CL, at=[x, H+.088, z+.062], turns=1.7, eye=.24, rim=.22, back=False, hand=1 if x < 0 else -1) if False else
                       grp("coil", [torus("o", [0, 0, 0], .036, .0085, CL, rotate=[90, 0, 0]), ball("eye", [0, 0, 0], [.030, .030, .022], CL)], at=[x, H+.090, z+.058])])
    def wave(n, rot):
        z = a+.004
        coil = [(x, y) for x, y in K.spiral(.052, .012, 1.4, start=90, step=30)]
        left = [(-.085+-x, .28+y) for x, y in coil]
        right = [(.085+x, .28-y) for x, y in coil]
        line = left[::-1]+[(-.040, .325), (0, .288), (.040, .240)]+right
        return grp(n, [grp("wave", [spline("w", [(x, y, z, .0115) for x, y in line], CL_D)]),
                       grp("bud", [ball("b", [0, .355, z-.004], [.030, .060, .024], CL_D), ball("l", [.028, .340, z-.004], [.020, .046, .020], CL_D, rotate=[0, 0, -40], mirror="x")])], rotate=[0, rot, 0])
    sh = [box("body", [0, H/2, 0], [2*a, H-.02, 2*a], CL), plinth, cornice,
          *[horn_(f"horn{i}", x, z) for i, (x, z) in enumerate(((-.205, .205), (.205, .205), (-.205, -.205), (.205, -.205)))],
          *[wave(f"wave{r}", r) for r in (0, 90, 180, 270)],
          cyl("hearth", [0, H+.005, 0], .145, .07, BLACK_D, mode="sub", round=.2),
          torus("hearth_lip", [0, H-.002, 0], .150, .013, CL, blend=.006)]
    ash = [ball("bed", [0, H-.035, 0], [.292, .040, .292], ASH),
           *[ball(f"lump{i}", [x, H-.022, z], [s, s*.3, s*.8], c, rotate=[0, i*40, 6], blend=.016) for i, (x, z, s, c) in enumerate(((.03, .02, .13, "#77736d"), (-.05, -.03, .11, "#77736d"), (.01, -.06, .09, "#9a968f"), (-.03, .06, .09, "#9a968f")))]]
    return ("Mass: a square clay block on a moulded plinth under a spreading cornice, a round-topped horn with a coil on each corner, a raised running spiral and bud on every face. Cut: the round hearth. Added: a bed of cold ash in it.",
            tags("altar", ["horned altar", "shrine", "offering table", "hearth altar"], {"Terracotta": M("terracotta", hollow=True), "Ash": M("ash")}, mount="ground", setting=("temple", "shrine", "home"),
                 sockets={"flame": {"for": "fire", "at": [0, H-.012, 0], "size": .2}}),
            [L("Terracotta", sh, .8), L("Ash", ash, .95)])


@design("decor/mirror_caryatid")
def mirror_caryatid():
    R, cy = .090, .325
    skirt = smooth([(.028, .044), (.022, .075), (.021, .10), (.024, .125), (.015, .150)])
    sh = [turned("foot", [(.064, 0), (.066, .007), (.050, .014), (.052, .019), (.026, .030), (.020, .040)], BRONZE),
          torus("foot_bead", [0, .007, 0], .061, .006, BRONZE_L, blend=.002),
          box("block", [0, .042, 0], [.058, .010, .048], BRONZE_L, round=.2),
          body("skirt", skirt, BRONZE, N=14),
          grp("folds", [cyl("f", [0, .083, .0245], .0032, .072, BRONZE_D, round=1)], repeat=rad(12, 0), mode="sub"),
          ball("feet", [.011, .047, .024], [.018, .012, .022], BRONZE, mirror="x"),
          torus("girdle", [0, .151, 0], .015, .004, BRONZE_L),
          spline("torso", [(0, .150, 0, .0145), (0, .170, 0, .0185), (0, .182, 0, .0165)], BRONZE, blend=.008),
          rod("neck", (0, .180, 0), (0, .205, 0), .0075, BRONZE, blend=.006),
          ball("head", [0, .211, .002], [.030, .035, .030], BRONZE, blend=.004),
          ball("hair", [0, .216, -.005], [.035, .030, .034], BRONZE_D, blend=.003), ball("bun", [0, .208, -.022], [.022, .022, .022], BRONZE_D, blend=.004),
          grp("nose", [box("n", [0, .209, .017], [.006, .012, .006], BRONZE, round=.5)], blend=.004),
          grp("eyes", [ball("e", [.0065, .215, .016], [.006, .004, .005], BRONZE_D)], mirror="x"),
          grp("arms", [spline("a", [(.015, .178, 0, .0105), (.040, .186, .006, .010), (.048, .212, .008, .010), (.047, .240, .004, .010)], BRONZE),
                       ball("hand", [.046, .245, .002], [.022, .018, .018], BRONZE, blend=.004)], mirror="x", blend=.005),
          rod("stem", (0, .222, -.006), (0, cy-R, -.004), .0075, BRONZE_L, blend=.004),
          cyl("disc", [0, cy, 0], R, .012, BRONZE, axis="z"),
          grp("face", [torus("outer", [0, 0, 0], R-.003, .0075, BRONZE_L, rotate=[90, 0, 0]), torus("inner", [0, 0, 0], R-.021, .0028, BRONZE_L, rotate=[90, 0, 0]),
                       ball("bead", [0, 0, .007], [.0085]*3, BRONZE_L, repeat=rad(32, R-.0125, "z"))], at=[0, cy, 0]),
          grp("crest", [K.palmette("p", .060, .046, .014, BRONZE_L, at=[0, 0, -.007], pairs=2, scrolls=False)], at=[0, cy+R-.004, 0])]
    return ("Mass: a bronze hand mirror standing upright: a turned round foot, a small draped woman on a block raising both arms to steady a broad disc with a beaded rim, a palmette on top.",
            tags("mirror", ["hand mirror", "bronze mirror", "caryatid mirror", "looking glass"], {"Bronze": M("bronze", "polished")}, setting=("home", "bedroom")),
            [L("Bronze", sh, .25, 1)])


if __name__ == "__main__":
    for name in sys.argv[1:] or D:
        path, c, fn = D[name]
        about, tg, layers = fn()
        p = ROOT/"greek/props"/path/"candidates"/f"{c}.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
        print(path, c)
