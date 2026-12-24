"""AR02: redos of the First Nations fish platform, grease dish and fringed bag, and the Norse house kit.
Usage: python tools/designs/ar02.py type [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, almond, L
import fn03
from fn01 import paint, spl, tags
from fn03 import seg, M, cvx, rring, hoop, lash, disc, leaf
from he16 import up, fine
from he03 import weave
from no05 import plait
from fantasy_kit import chain


# ================================================================ PART 1
def salmon(n, i):
    """A split salmon lying open, flat in local x-y facing +z, head at -y."""
    SKIN, HEAD, FL, FAT = "#4b5c62", "#93a7ad", "#f08a62", "#ffd2b4"
    body = [(0, -.335), (.048, -.285), (.092, -.19), (.112, -.07), (.104, .06), (.070, .17), (.028, .245), (-.028, .245), (-.070, .17), (-.104, .06), (-.112, -.07), (-.092, -.19), (-.048, -.285)]
    flesh = [(.080, -.200), (.100, -.07), (.092, .058), (.060, .162), (.019, .237), (-.019, .237), (-.060, .162), (-.092, .058), (-.100, -.07), (-.080, -.200)]
    kids = [cvx("skin", body, .034, SKIN),
            cvx("head", [(0, -.327), (.043, -.280), (.074, -.215), (-.074, -.215), (-.043, -.280)], .042, HEAD),
            cvx("flesh", flesh, .048, FL),
            cvx("tail", [(-.026, .230), (.026, .230), (.108, .355), (-.108, .355)], .030, SKIN),
            cvx("fork", [(0, .285), (.075, .390), (-.075, .390)], .2, SKIN, mode="sub"),
            box("spine", [0, .02, .024], [.014, .40, .020], FAT, mode="sub"),
            grp("ribs", [box("r", [.040, 0, .024], [.066, .014, .020], FAT, mode="sub", rotate=[0, 0, 34]), box("l", [-.040, 0, .024], [.066, .014, .020], FAT, mode="sub", rotate=[0, 0, -34])],
                at=[0, .005, 0], mode="sub", repeat=lin(1, 5, 1, 0, .064, 0)),
            ball("eye", [.030, -.262, .020], [.026, .026, .018], "#e9e2c8", mirror="x"),
            ball("pupil", [.030, -.262, .029], [.013, .013, .010], "#141a1c", mirror="x")]
    return grp(n, kids)

def rack_fish_grill():
    about, tg, layers = fn03.rack_fish_grill()
    H = .50
    fish = [grp(f"fish{i}", [grp("flat", up([salmon("s", i)], 1.14), rotate=[-90, 0, 0])], at=[x, H+.100, (.035, -.005, .04, 0)[i]], rotate=[0, (4, -5, 2, -4)[i], 0]) for i, x in enumerate((-.47, -.157, .157, .47))]
    about = ("Mass: a low platform of four posts, two long rails and two end poles lashed to them, eight grill sticks laid across. Added: four split salmon lying open and flat, "
             "pink flesh up with spine and rib cuts, a dark skin edge, head with eyes and a forked tail.")
    return about, tg, layers[:2] + [L("Fish", fish, .45)]


def dish_grease():
    W, WI, WD = "#a4673a", "#bd7f4a", "#6a3d1e"
    def plate(n, pts, y, t, c, **k): return grp(n, [cvx("p", pts, t, c)], at=[0, y, 0], rotate=[-90, 0, 0], **k)
    handle = grp("handle", [plate("root", [(.10, -.070), (.150, -.058), (.197, -.034), (.197, .034), (.150, .058), (.10, .070)], .088, .036, W),
                            plate("end", [(.188, -.034), (.229, -.054), (.233, -.046), (.233, .046), (.229, .054), (.188, .034)], .090, .032, W, blend=.014),
                            spl("web", [(.135, .058, 0, .042), (.170, .075, 0, .022), (.205, .085, 0, .010)], W, blend=.025)], blend=.028, mirror="x")
    mass = grp("block", [ball("hull", [0, .090, 0], [.345, .208, .222], W), handle])
    cuts = [box("top_cut", [0, .205, 0], [.7, .2, .4], WI, mode="sub"),
            box("foot_cut", [0, -.09, 0], [.7, .2, .4], W, mode="sub"),
            ball("hollow", [0, .122, 0], [.280, .172, .168], WI, mode="sub")]
    about = ("Mass: one block carved to a deep oval bowl whose two ends flow out, without a joint, into flat waisted handles level with the rim. Flat foot, hollowed, "
             "Empty, with a socket for grease.")
    return about, tags("dish", ["grease dish", "wooden bowl", "two handled dish", "feast dish", "serving bowl"], "surface", {"Wood": M("cedar")},
                       sockets={"grease": {"for": "oil", "at": [0, .08, 0], "size": .22}}), [L("Wood", [mass]+cuts, .3)]


def bag_beaded_fringed():
    HIDE, HD, TH = "#c99546", "#93662a", "#b98a40"
    CY = .195
    outline = grp("u", [box("upper", [0, .262, 0], [.236, .134, .2], HIDE), cyl("lower", [0, CY, 0], .121, .2, HIDE, axis="z")])
    pillow = ball("pillow", [0, .200, 0], [.40, .47, .086], HIDE, mode="intersect")
    skin = [outline, pillow]
    hem = [grp("hem", [box("h", [0, .355, 0], [.232, .068, .032], HIDE, round=.2),
                       *[cyl(f"dip{i}", [x, .389+.040, 0], .052, .2, HIDE, axis="z", mode="sub") for i, x in enumerate((-.0575, 0, .0575))],
                       *[seg(f"fold{i}", (x, .335, s*.020), (x*1.05, .395, s*.020), .0075, HD, mode="sub") for i, x in enumerate((-.0575, 0, .0575)) for s in (1,)]])]
    casing = [seg("cord_f", (-.117, .330, .027), (0, .323, .040), .0062, HD), seg("cord_f2", (.117, .330, .027), (0, .323, .040), .0062, HD),
              seg("cord_b", (-.117, .330, -.027), (.117, .330, -.027), .0062, HD), ball("bow", [0, .323, .041], [.022, .018, .014], HD)]
    pts = [(.108, .330, .022), (.140, .322, .010), (.158, .296, .006), (.163, .262, .006), (.160, .232, .006)]
    string = grp("drawstring", [*[seg(f"c{i}", a, b, .0055, HD, round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))],
                                ball("knot", [.160, .231, .006], [.022, .024, .022], TH),
                                *[seg(f"t{i}", (.160, .230, .006), (x, y, .006), .0046, TH) for i, (x, y) in enumerate(((.146, .178), (.160, .172), (.176, .180)))]], mirror="x")
    fr = []
    starts = [((.116, y), (.55, -1)) for y in (.245, .228, .211)]
    for i in range(16):
        a = math.radians(-88+88*(15-i)/15*1.0) if False else math.radians(-2-86*i/15)
        p = (.114*math.cos(a), CY+.114*math.sin(a)); d = (math.cos(a)*.55, math.sin(a)*.55-1)
        starts.append((p, d))
    for i, ((x, y), d) in enumerate(starts):
        u = np.array(d, float); u /= np.linalg.norm(u)
        ln = .066 + .006*(i % 2)
        x1, y1 = x+u[0]*ln, y+u[1]*ln
        fr.append(seg(f"f{i}", (x, y, 0), (x1, max(.006, y1), 0), .0052, TH if i % 2 else HIDE, round=.3, mirror="x"))
    fr.append(seg("f_mid", (0, .08, 0), (0, .007, 0), .0052, HIDE))
    welt = [spl("welt", [(.116*math.cos(t), CY+.116*math.sin(t), 0, .0105) for t in np.linspace(math.pi, 2*math.pi, 25)], HD)]
    RD, BL, GR, WH, YE = "#a92f2a", "#8fa8d8", "#2f7a50", "#ece6d4", "#d9a62e"
    def layer(n, shapes, c, rise): return paint(n, skin, shapes, c, rise)
    def petals(n, x, y, k, r, w, ln, c, a0=90):
        return grp(n, [almond(f"p{i}", [x+r*math.cos(math.radians(a0+360*i/k)), y+r*math.sin(math.radians(a0+360*i/k)), 0], w, ln, .4, c, rotate=[0, 0, a0+360*i/k-90]) for i in range(k)])
    def stem(n, pts): return grp(n, [seg(f"s{i}", (*a, .042), (*b, .042), .0058, GR, round=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    green = [grp("g", [stem("st", [(.020, .165), (.050, .160), (.068, .180), (.072, .210), (.072, .250)]),
                       leaf("a", .048, .208, .052, .022, -55, GR), leaf("b", .091, .228, .050, .022, 40, GR), leaf("c", .050, .137, .048, .022, 65, GR), leaf("d", .082, .162, .042, .019, 125, GR)], mirror="x")]
    beads = [layer("green", green, GR, .0035),
             layer("red", [petals("red", 0, .165, 5, .025, .0165, .025, RD), disc("redc", 0, .165, .012, RD)], RD, .006),
             layer("blue", [grp("b", [petals("blue", .072, .272, 7, .020, .0075, .018, BL)], mirror="x")], BL, .006),
             layer("white", [disc("w", 0, .165, .012, WH), grp("c", [disc("d", .072, .272, .009, YE)], mirror="x")], WH, .0095)]
    about = ("Mass: one flat soft hide pouch, U-shaped with bulging faces and pinched edges, a welt round the bottom and a thin wavy top hem. Added: a thin drawstring tied in front, "
             "its ends hanging in tassels, a fine cut fringe. Beadwork: one red flower, two blue daisies, green stems and leaves.")
    return about, tags("bag", ["beaded bag", "fringed bag", "pouch", "medicine bag", "purse"], "surface", {"Leather": M("leather", hollow=True), "Beads": M("glass")}), \
        [L("Leather", skin+hem+casing+[string]+fr+welt, .85), L("Beads", beads, .35)]


# ================================================================ PART 2: Norse house kit (walls 3 x 2.4 x .4)
W_, WL, WD, G = "#8a5836", "#b57d49", "#6e4429", "#40281a"
IRON, IRON_D = "#565a5f", "#383b3f"
STONE, STONE_L, STONE_D = "#8f8d84", "#a5a398", "#6f6e68"
NS = ["home", "town"]


def OAK(**k): return {"material": "oak", "finish": ["carved"], **k}
def walls2(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def twist(n, ln, amp, r, waves, put, c=WL):
    m = int(waves*24)
    st = [[(ln*i/m, g*amp*math.sin(math.pi*waves*i/m), r) for i in range(m+1)] for g in (1, -1)]
    return grp(n, weave(n, st, put, c, amp=.55, step=r*1.2, lift=-.1))
def clipx(x=1.5): return box("ends", [0, 2, 0], [2*x, 8, 8], W_, mode="intersect")


def wall_stave():
    staves = [box("core", [0, 1.18, 0], [3.0, 1.86, .10], G),
              grp("staves", [cyl("stave", [0, 0, 0], .146, 1.90, W_)], at=[0, 1.18, 0], repeat=lin(10, 1, 1, .30, 0, 0)),
              S("cylinder", "batten", [0, 1.18, .085], [.06, 1.90, .075], WL, repeat=lin(9, 1, 1, .30, 0, 0), mirror="z")]
    sill = grp("sill", [box("beam", [0, .14, 0], [3.0, .28, .40], WD), box("bevel", [0, .28, .20], [3.2, .085, .085], WD, mode="sub", rotate=[45, 0, 0], mirror="z"),
                        grp("pegs", [ball("peg", [0, .12, .198], [.075, .075, .05], WL, mirror="z")], repeat=lin(5, 1, 1, .6, 0, 0))])
    head = grp("head", [box("beam", [0, 2.24, 0], [3.0, .32, .40], W_), box("field", [0, 2.235, .20], [3.2, .20, .08], G, mode="sub", mirror="z"),
                        box("top_line", [0, 2.355, .20], [3.2, .018, .03], G, mode="sub", mirror="z")])
    band = grp("band", [twist("tw", 3.0, .058, .027, 10, lambda u, v, h: (u-1.5, 2.235+v, .172+h))], mirror="z")
    return ("Mass: a stave wall: ten upright half-round staves tongued with slim battens between a heavy sill and a head beam. Cut: bevelled sill, a sunk field in the head. Carved: a two-strand twist along the head beam, both faces. Added: sill pegs. Flat ends.",
            tags("wall", ["stave wall", "wooden wall", "plank wall", "longhouse wall", "timber wall"], "ground", {"Wood": OAK()}, setting=NS, sockets=walls2()),
            [L("Wood", staves+[sill, head, band], .75)])


def wall_turf():
    rng = np.random.default_rng(5)
    stones = [box("core", [0, .27, 0], [3.0, .54, .30], STONE_D)]
    for j, (y, h) in enumerate(((.135, .27), (.41, .265))):
        ws = rng.uniform(.7, 1.3, 7 if j == 0 else 8); ws *= 3.0/ws.sum(); x = -1.5
        for i, w in enumerate(ws):
            stones.append(box(f"st{j}{i}", [round(float(x+w/2), 3), y, 0], [round(float(w)-.018, 3), h, round(float(rng.uniform(.43, .52)), 3)], [STONE, STONE_L, STONE_D][int(rng.integers(3))], round=.45))
            x += w
    turf = [box("core", [0, 1.35, 0], [3.0, 1.62, .32], "#3a2c1c")]
    p = 3.0/12
    for i in range(7):
        y = .655+i*.232; col = "#8a6c42" if i % 2 else "#765a36"; ang = 42 if i % 2 else -42
        turf.append(grp(f"row{i}", [box("row", [0, y, 0], [3.0, .216, .43+.012*(i % 2)], col),
                                     box("cut", [0, y, .222], [.030, .36, .075], "#3a2c1c", mode="sub", rotate=[0, 0, ang], mirror="z", repeat=lin(13, 1, 1, p, 0, 0))]))
    G1, G2 = "#6f8638", "#8a9a44"
    grass = [box("sod", [0, 2.22, 0], [3.0, .17, .45], "#5c6e30", round=.3)]
    for i in range(22):
        x = -1.42+2.84*i/21
        grass.append(ball(f"lump{i}", [round(x, 3), round(2.33+float(rng.uniform(-.01, .02)), 3), round(float(rng.uniform(-.09, .09)), 3)], [.28, .12, round(float(rng.uniform(.30, .42)), 3)], G1 if i % 3 else G2))
    for i in range(34):
        x = -1.42+2.84*((i*13) % 34)/33; z = float(rng.uniform(-.17, .17)); hh = float(rng.uniform(.10, .19))
        grass.append(lathe(f"tuft{i}", [round(x, 3), 2.34, round(z, 3)], [[.045, 0], [.030, round(hh*.5, 3)], [.006, round(hh, 3)]], G2 if i % 2 else G1,
                           rotate=[round(float(rng.uniform(-22, 22)), 1), 0, round(float(rng.uniform(-22, 22)), 1)]))
    grass.append(clipx())
    return ("Mass: a turf wall on a foot of two courses of uneven stones; seven courses of cut turf laid herringbone, grass and tufts along the top. Cut: the slanting joints between the turf blocks, both faces. Flat ends.",
            tags("wall", ["turf wall", "sod wall", "earth wall", "longhouse wall", "viking wall"], "ground",
                 {"Stone": M("stone"), "Turf": M("soil"), "Grass": M("grass")}, setting=NS, sockets=walls2()),
            [L("Stone", stones, .9), L("Turf", turf, .95), L("Grass", grass, .95)])


def door_carved_stave():
    SP = 1.55
    def hole(c, r=.55): return grp("hole", [box("h", [0, SP/2-.1, 0], [2*r, SP+.2, .8], c), cyl("a", [0, SP, 0], r, .8, c, axis="z")], mode="sub")
    frame_ = grp("frame", [box("slab", [0, 1.27, 0], [1.90, 2.54, .42], W_), hole(G),
                           box("panel", [.755, .98, .21], [.23, 1.04, .08], G, mode="sub", mirror="xz"),
                           grp("archfield", [cyl("o", [0, SP, .21], .825, .08, G, axis="z"), cyl("i", [0, SP, .21], .625, 1, G, axis="z", mode="sub"), box("up", [0, SP+.6, .21], [2, 1.16, .2], G, mode="intersect")], mode="sub", mirror="z"),
                           grp("edge", [cyl("o", [0, SP, .21], .578, .03, G, axis="z"), cyl("i", [0, SP, .21], .562, 1, G, axis="z", mode="sub"), box("up", [0, SP+.5, .21], [2, 1.0, .2], G, mode="intersect")], mode="sub", mirror="z")])
    trim = [grp("plinth", [box("b", [.755, .17, 0], [.37, .34, .52], WD, round=.08), box("v", [.755, .17, .26], [.14, .14, .05], G, mode="sub", rotate=[0, 0, 45], mirror="z")], mirror="x"),
            grp("capital", [box("c", [.755, 1.59, 0], [.38, .12, .50], WL, round=.15), box("n", [.755, 1.505, 0], [.31, .05, .47], WD, round=.3)], mirror="x"),
            box("cornice", [0, 2.55, 0], [2.02, .12, .52], WD, round=.1),
            grp("dentil", [box("d", [0, 2.475, 0], [.09, .06, .47], WL, round=.2)], repeat=lin(10, 1, 1, .19, 0, 0))]
    carve = []
    st = plait(1, 5, .17, .96, .029, .50)
    carve.append(grp("jambknot", weave("j", st, lambda u, v, h: (.755+u, v, .182+h), WL, amp=.55, step=.028, lift=-.15), mirror="xz"))
    Ra = .725
    carve.append(grp("archtwist", [twist("a", math.pi*Ra, .060, .030, 8, lambda u, v, h: ((Ra+v)*math.cos(math.pi-u/Ra), SP+(Ra+v)*math.sin(math.pi-u/Ra), .182+h))], mirror="z"))
    # one beast in each upper corner: a coiled body, its head stretching to the middle with open jaws
    def sp(n, pts, c=WL, **k): return spl(n, [(x, y, .212, r) for x, y, r in pts], c, **k)
    coil = [(.735+rr*math.cos(t), 2.22+rr*math.sin(t), .034*(1-.55*i/30)) for i, (t, rr) in enumerate((math.radians(90+i*18), .135-.0038*i) for i in range(31))]
    beast = [sp("coil", coil[::-1]), sp("neck", [(.735, 2.355, .034), (.56, 2.40, .036), (.40, 2.39, .038), (.30, 2.37, .046)]),
             ball("head", [.29, 2.37, .212], [.13, .10, .09], WL), sp("upper", [(.28, 2.39, .034), (.20, 2.405, .024), (.14, 2.44, .018)]), sp("lower", [(.29, 2.345, .030), (.21, 2.315, .018), (.155, 2.325, .012)]),
             sp("ear", [(.33, 2.41, .022), (.42, 2.455, .016), (.50, 2.45, .010)]), ball("eye", [.285, 2.385, .262], [.040, .030, .02], G)]
    carve.append(grp("beasts", beast, mirror="xz"))
    carve.append(grp("boss", [rring("r", [0, 2.375, .215], .085, .048, .06, WL, rnd=.4), ball("b", [0, 2.375, .22], [.06, .06, .06], WL)], mirror="z"))
    # leaf
    def inside(c, t): return grp("leafshape", [box("h", [0, SP/2+.008, 0], [1.104, SP-.008, t], c), cyl("a", [0, SP, 0], .552, t, c, axis="z")])
    leaf_ = grp("leaf", [inside(WD, .10), box("j", [0, 1.1, 0], [.016, 2.4, .5], G, mode="seam", blend=.016, repeat=lin(5, 1, 1, .184, 0, 0))])
    def iron(n, pts, r=.018, z=.058): return spl(n, [(x, y, z, r) for x, y in pts], IRON, blend=.004)
    hinge = [box("strap", [-.22, 0, .058], [.64, .055, .025], IRON), cyl("knuckle", [-.54, 0, .055], .030, .17, IRON_D, round=.3)]
    for sgn in (1, -1):
        hinge.append(iron(f"curl{sgn}", [(-.02, 0), (.09, sgn*.03), (.14, sgn*.09), (.11, sgn*.14), (.055, sgn*.125), (.06, sgn*.08), (.095, sgn*.085)]))
        hinge.append(iron(f"back{sgn}", [(-.36, 0), (-.43, sgn*.045), (-.45, sgn*.10), (-.41, sgn*.125), (-.385, sgn*.095)]))
    hinge += [iron("tip", [(.09, 0), (.19, 0)], .016), grp("nails", [ball("n", [0, 0, .072], [.032, .032, .022], IRON_D)], at=[-.22, 0, 0], repeat=lin(4, 1, 1, .15, 0, 0))]
    irons = [grp("hinges", hinge, repeat=lin(1, 2, 1, 0, 1.08, 0), at=[0, .93, 0]),
             cyl("plate", [.33, 1.02, .056], .075, .022, IRON, axis="z", round=.2), {"name": "ring", "preset": "torus", "at": [.33, .955, .088], "major": .085, "minor": .017, "axis": "z", "color": IRON, "blend": 0},
             cyl("staple", [.33, 1.035, .075], .024, .05, IRON_D, axis="z", round=.4)]
    return ("Mass: a deep oak surround with a round-arched opening and its plank door. Cut: sunk panels on the jambs and round the arch, plank joints. Carved on both faces: a plait up each jamb, a twist round the arch, a coiled beast in each corner, jaws to the middle. Added: plinths, capitals, cornice; iron scroll hinges and ring.",
            tags("door", ["carved door", "stave church door", "viking door", "arched door", "portal"], "opening",
                 {"Wood": OAK(), "Wood_leaf": {"material": "oak"}, "Metal_leaf": {"material": "iron"}}, setting=NS,
                 cut={"shape": "arch", "at": [0, 0, 0], "size": [1.5, 2.31]},
                 parts={"door": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.55, .95, 0], "axis": [0, 1, 0]}}),
            [L("Wood", [frame_, *trim, *carve], .7), L("Wood_leaf", [leaf_], .75), L("Metal_leaf", irons, .45, .8)])


def window_shutter():
    K = .86
    body = grp("frame", [box("slab", [0, .55, 0], [.94, 1.02, .42], W_), box("opening", [0, .53, 0], [.52, .62, .8], G, mode="sub"),
                         box("jambfield", [.365, .53, .21], [.13, .62, .07], G, mode="sub", mirror="xz"), box("headfield", [0, .93, .21], [.64, .12, .07], G, mode="sub", mirror="z")])
    gab = [cvx("gable", [(-.50, 1.05), (.50, 1.05), (0, 1.33)], .40, WD),
           grp("rake", [box("r", [.25, 1.215, 0], [.60, .085, .48], WL, rotate=[0, 0, -29.3], round=.15)], mirror="x"),
           cyl("apex", [0, 1.36, 0], .055, .50, WL, axis="z", round=.3),
           grp("knot", [rring("a", [-.045, 1.145, .20], .072, .040, .045, WL, rnd=.4), rring("b", [.045, 1.145, .204], .072, .040, .045, WL, rnd=.4)], mirror="z")]
    trim = [box("sill", [0, .06, 0], [1.08, .12, .54], WD, round=.12), box("sill_lip", [0, .175, 0], [.70, .07, .49], WL, round=.2),
            box("lintel", [0, 1.045, 0], [1.02, .09, .50], WD, round=.1), box("head_lip", [0, .855, 0], [.60, .045, .46], WL, round=.3)]
    st = plait(1, 4, .09, .56, .018, .25)
    carve = [grp("jk", weave("j", st, lambda u, v, h: (.365+u, v, .186+h), WL, amp=.5, step=.02, lift=-.15), mirror="xz"),
             grp("hk", [twist("h", .60, .030, .017, 5, lambda u, v, h: (u-.30, .93+v, .186+h))], mirror="z"),
             grp("corner", [ball("c", [.365, .93, .19], [.085, .085, .06], WL), ball("d", [.365, .175, .205], [.075, .075, .05], WL)], mirror="xz")]
    sh = [box("planks", [.265, 0, 0], [.53, .64, .055], WD), box("j", [.265, 0, 0], [.012, .7, .2], G, mode="seam", blend=.010, repeat=lin(3, 1, 1, .132, 0, 0)),
          box("ledge", [.265, .20, .036], [.49, .075, .03], WL), box("ledge2", [.265, -.20, .036], [.49, .075, .03], WL)]
    irons = [box("strap_a", [.19, .20, .056], [.38, .045, .016], IRON), box("strap_b", [.19, -.20, .056], [.38, .045, .016], IRON),
             grp("tips", [ball("t", [.385, y, .056], [.075, .075, .018], IRON) for y in (.20, -.20)]),
             cyl("pin", [.005, 0, .03], .022, .56, IRON_D, round=.3),
             {"name": "ring", "preset": "torus", "at": [.45, -.04, .046], "major": .042, "minor": .012, "axis": "z", "color": IRON_D, "blend": 0}]
    hinge = [-.262, .53, .225]
    mk = lambda n, k: grp(n, k, at=hinge, rotate=[0, -58, 0])
    return ("Mass: a small deep window frame under a carved gable head. Cut: the opening, sunk fields. Carved: a plait up each jamb, a twist over the head, linked rings in the gable, bosses. Added: sill and lintel; one plank shutter with iron straps, standing open.",
            tags("window", ["shuttered window", "small window", "viking window", "longhouse window", "carved window"], "opening",
                 {"Wood": OAK(), "Wood_shutter": {"material": "oak"}, "Metal_shutter": {"material": "iron"}}, setting=NS,
                 cut={"shape": "rect", "at": [0, round(.11*K, 4), 0], "size": [round(.72*K, 4), round(.88*K, 4)]},
                 parts={"shutter": {"layers": ["Wood_shutter", "Metal_shutter"], "joint": "hinge", "pivot": [round(v*K, 4) for v in hinge], "axis": [0, 1, 0]}}),
            [L("Wood", up([body, *gab, *trim, *carve], K), .7), L("Wood_shutter", up([mk("shutter", sh)], K), .75), L("Metal_shutter", up([mk("iron", irons)], K), .45, .8)])


RH, RD, Y0 = 1.90, 1.60, .10
RA = math.degrees(math.atan2(RH, RD)); SL = math.hypot(RH, RD)
def slope(n, kids, **k):
    """Children in slope coordinates: x along the ridge, z down the slope from the ridge, y out of the roof. Mirrored to both sides."""
    return grp(n, [grp("turn", kids, at=[0, RH+Y0, 0], rotate=[RA, 0, 0])], mirror="z", **k)
def roof_frame(SL=SL):
    return [box("boards", [0, -.035, SL/2], [2.80, .07, SL], WD), box("rafter", [0, -.12, SL/2], [.12, .12, SL-.1], W_, repeat=lin(3, 1, 1, 1.15, 0, 0)),
            box("purlin", [0, -.12, SL-.16], [3.0, .13, .14], WL), box("purlin_mid", [0, -.12, SL*.45], [3.0, .13, .14], WL)]


def roof_shingle_section():
    T1, T2 = "#8a6f52", "#6d553e"
    n, m = 12, 10; p = 2.76/n; s = SL/m; d = p*.70
    rows = []
    for i in range(m):
        c = T1 if i % 2 else T2; off_ = 0 if i % 2 else p/2
        rows.append(grp(f"row{i}", [box("strip", [0, 0, -s*.20], [2.76, .046, s*.85], c),
                                    grp("teeth", [box("t", [0, 0, 0], [d, .046, d], c, rotate=[0, 45, 0])], at=[off_, 0, s*.22], repeat=lin(n+(0 if off_ == 0 else 1), 1, 1, p, 0, 0)),
                                    box("g", [off_+p/2, .0, -s*.05], [.016, .1, s*.9], G, mode="sub", repeat=lin(n+1, 1, 1, p, 0, 0)),
                                    box("w", [0, 0, 0], [2.76, 1, 2], c, mode="intersect")], at=[0, .030, (i+.55)*s], rotate=[-4.5, 0, 0]))
    roof = slope("shingles", rows)
    barge = [box("board", [1.44, -.03, SL/2+.01], [.12, .30, SL+.02], W_), box("field", [1.50, -.03, SL/2+.05], [.07, .18, SL-.30], G, mode="sub"),
             grp("scallop", [cyl("c", [0, 0, 0], .085, .5, W_, axis="x")], at=[1.44, -.22, SL/2], repeat=lin(1, 1, 9, 0, 0, .25), mode="sub")]
    knot_ = twist("bk", SL-.36, .052, .026, 9, lambda u, v, h: (1.468+h, -.03+v, .23+u))
    frame_ = slope("frame", roof_frame()+[grp("barge", [grp("b", barge), knot_], mirror="x")])
    top = RH+Y0; ca, sa = math.cos(math.radians(RA)), math.sin(math.radians(RA))
    fin = []
    for sg, x in ((1, 1.455), (-1, 1.425)):
        z = -sg*.20*ca; y = top+.20*sa
        head = (-sg*.43*ca, top+.43*sa)
        fin.append(grp(f"finial{sg}", [box("arm", [x, y+.03, z], [.085, .13, .52], W_, rotate=[sg*RA, 0, 0], round=.2),
                                        cyl("curl", [x, head[1]+.03, head[0]], .10, .09, W_, axis="x", round=.3), cyl("eye", [x, head[1]+.03, head[0]], .045, .3, G, axis="x", mode="sub")]))
    ridge = [box("ridge", [0, top+.05, 0], [3.0, .13, .20], WD, round=.2),
             grp("teeth", [box("t", [0, 0, 0], [.11, .10, .10], WL, rotate=[45, 0, 0], round=.1)], at=[0, top+.13, 0], repeat=lin(13, 1, 1, .20, 0, 0))]
    fin = [grp("finials", fin, mirror="x")]
    return ("Mass: two roof slopes, 3 m along the ridge, on rafters and purlins. Repeats: ten courses of pointed shingles a side, lapped and lifted. Carved: bargeboards with a sunk two-strand twist and scalloped lower edge, crossed curled finials, a toothed ridge.",
            tags("roof", ["shingle roof", "wooden roof", "longhouse roof", "viking roof", "roof section"], "roof", {"Wood": OAK(), "Tile": M("lumber", condition=["weathered"])}, setting=NS),
            [L("Wood", [frame_, *ridge, *fin], .75), L("Tile", [roof], .85)])


def down(x, d=.085): return [grp("lower", x, at=[0, -d, 0])]


def roof_turf_section():
    rng = np.random.default_rng(9)
    S2 = SL-.14
    BK, SOIL, G1, G2 = "#d9ceb4", "#6e5133", "#6f8638", "#8c9c45"
    bark = slope("bark", [box("sheet", [0, .016, S2/2-.03], [2.80, .040, S2-.04], BK),
                          grp("tongue", [box("t", [0, 0, 0], [.19, .032, .19], BK, rotate=[0, 45, 0])], at=[0, .016, S2-.08], repeat=lin(11, 1, 1, .25, 0, 0)),
                          box("dash", [0, .02, S2-.02], [.09, .08, .016], "#5a4634", mode="sub", repeat=lin(9, 1, 1, .30, 0, 0))])
    soil = [box("turf", [0, .155, (S2-.20)/2], [2.76, .23, S2-.20], SOIL),
            box("layer", [0, .12, S2-.19], [3, .022, .05], "#453220", mode="sub"), box("layer2", [0, .19, S2-.19], [3, .022, .05], "#453220", mode="sub"),
            box("cuts", [0, .11, S2-.19], [.02, .15, .06], "#453220", mode="sub", repeat=lin(8, 1, 1, .34, 0, 0))]
    soil = slope("soil", soil)
    g = [box("sod", [0, .29, (S2-.22)/2], [2.76, .09, S2-.22], "#5f7232", round=.4)]
    for j in range(7):
        for i in range(8):
            x = -1.20+i*.345+float(rng.uniform(-.06, .06))+(.08 if j % 2 else -.08)
            g.append(ball(f"l{j}{i}", [round(x, 3), .31, round(.14+j*.32+float(rng.uniform(-.05, .05)), 3)], [round(float(rng.uniform(.34, .46)), 3), round(float(rng.uniform(.10, .17)), 3), .40], G1 if rng.random() < .6 else G2))
    for i in range(44):
        x = float(rng.uniform(-1.28, 1.28)); z = float(rng.uniform(.06, S2-.55)); hh = float(rng.uniform(.13, .24))
        g.append(lathe(f"tuft{i}", [round(x, 3), .32, round(z, 3)], [[.05, 0], [.032, round(hh*.5, 3)], [.013, round(hh, 3)]], G2 if i % 2 else "#a0a850", rotate=[round(float(rng.uniform(-60, -25)), 1), 0, round(float(rng.uniform(-18, 18)), 1)]))
    g.append(box("clip", [0, 0, S2/2], [2.76, 3, S2+2], G1, mode="intersect"))
    grass = [slope("grass", g), cyl("ridge_sod", [0, RH+Y0+.33, 0], .15, 2.76, "#5f7232", axis="x", round=.3),
             grp("ridge_lumps", [ball("l", [0, 0, 0], [.42, .24, .36], G1)], at=[0, RH+Y0+.38, 0], repeat=lin(8, 1, 1, .33, 0, 0))]
    wood = slope("frame", roof_frame(S2)+[cyl("turf_log", [0, .19, S2-.11], .095, 3.0, WL, axis="x", round=.15),
                        box("hook", [0, .09, S2-.015], [.09, .24, .06], WD, round=.3, repeat=lin(4, 1, 1, .80, 0, 0)),
                        box("hook_foot", [0, .0, S2-.07], [.09, .08, .16], WD, round=.3, repeat=lin(4, 1, 1, .80, 0, 0)),
                        grp("verge", [box("b", [1.44, .09, S2/2], [.12, .42, S2-.06], W_), box("line", [1.50, .20, S2/2], [.05, .03, S2+.1], G, mode="sub"),
                                      box("line2", [1.50, -.03, S2/2], [.05, .03, S2+.1], G, mode="sub"), cyl("peg", [1.50, .085, S2/2], .035, .05, WL, axis="x", round=.4, repeat=lin(1, 1, 6, 0, 0, .40))], mirror="x")])
    ends = [grp("ridge_end", [cyl("e", [1.44, RH+Y0+.24, 0], .21, .12, W_, axis="x", round=.15), cyl("r", [1.50, RH+Y0+.24, 0], .12, .05, G, axis="x", mode="sub"), ball("boss", [1.485, RH+Y0+.24, 0], [.07, .12, .12], WL)], mirror="x")]
    return ("Mass: two roof slopes, 3 m along the ridge: boards, birchbark sheets with their edge showing at the eave, a thick layer of turf and lumpy grass, a turf log along each eave held by wooden hooks, verge boards. Flat ends.",
            tags("roof", ["turf roof", "grass roof", "sod roof", "longhouse roof", "viking roof"], "roof",
                 {"Wood": M("oak"), "Bark": M("birchbark"), "Turf": M("soil"), "Grass": M("grass")}, setting=NS),
            [L("Wood", down([wood, *ends]), .75), L("Bark", down([bark]), .7), L("Turf", down([soil]), .95), L("Grass", down(grass), .95)])


def column_stave():
    R = .27
    stone = [box("plinth", [0, .10, 0], [.92, .20, .92], STONE, round=.18), box("c", [.46, .20, .46], [.22, .22, .22], STONE, mode="sub", rotate=[0, 45, 0], mirror="xz")]
    wood = [lathe("base", [0, 0, 0], [[.33, .18], [.42, .24], [.44, .33], [.41, .42], [.30, .50], [.28, .54]], W_),
            cyl("shaft", [0, 1.95, 0], R, 2.95, W_),
            *[cyl(f"ring{i}", [0, y, 0], r, h, c, round=.5) for i, (y, r, h, c) in enumerate(((.62, .315, .09, WL), (.73, .295, .06, WD), (2.42, .30, .07, WD), (3.30, .31, .10, WL)))],
            grp("capital", [box("block", [0, 3.60, 0], [.68, .52, .68], W_), ball("cushion", [0, 3.78, 0], [.96, .96, .96], W_, mode="intersect"),
                            cyl("shield", [0, 3.66, .34], .20, .05, G, axis="z", mode="sub", mirror="z"), box("shx", [.34, 3.66, 0], [.05, .32, .32], G, mode="sub", round=.9, mirror="x")]),
            grp("boss", [ball("b", [0, 3.66, .32], [.17, .17, .12], WL), rring("r", [0, 3.66, .325], .165, .125, .05, WL, rnd=.4)], mirror="z"),
            box("abacus", [0, 3.92, 0], [.80, .12, .80], WD, round=.15)]
    st = plait(1, 6, .30, 1.56, .037, .80)
    def round_(u, v, h): t = u/(R*.95); rr = R-.008+h; return (rr*math.sin(t), v, rr*math.cos(t))
    carve = [grp("k", weave("k", st, round_, WL, amp=.55, step=.035, lift=-.1), mirror="z")]
    brace = [box("tie", [0, 3.60, 0], [2.10, .17, .22], W_, round=.08), box("tie_line", [0, 3.60, .11], [1.9, .025, .03], G, mode="sub", mirror="z"),
             grp("knee", [spl("arc", [(.20, 2.55, 0, .085), (.34, 2.92, 0, .075), (.55, 3.22, 0, .072), (.78, 3.42, 0, .08), (.95, 3.55, 0, .095)], W_),
                          spl("groove", [(.24, 2.66, .08, .016), (.36, 2.94, .077, .016), (.56, 3.22, .072, .016), (.80, 3.42, .08, .016)], G, mode="sub")], mirror="x"),
             grp("ends", [cyl("e", [1.05, 3.60, 0], .12, .24, WL, axis="z", round=.2), cyl("i", [1.05, 3.60, 0], .055, .5, G, axis="z", mode="sub")], mirror="x")]
    Z = R
    face = [ball("head", [0, 2.82, Z-.02], [.44, .58, .30], W_), box("helm", [0, 3.10, Z-.01], [.48, .10, .32], WD, round=.6),
            spl("brow", [(0, 2.945, Z+.135, .035), (.075, 2.975, Z+.13, .036), (.17, 2.935, Z+.08, .028)], WL, mirror="x"),
            ball("socket", [.083, 2.885, Z+.135], [.13, .085, .09], G, mode="sub", mirror="x"), ball("eye", [.083, 2.882, Z+.10], [.092, .058, .06], "#d9b27a", mirror="x"), ball("pupil", [.083, 2.882, Z+.132], [.033, .033, .02], G, mirror="x"),
            spl("nose", [(0, 2.95, Z+.12, .026), (0, 2.85, Z+.165, .034), (0, 2.775, Z+.19, .048)], WL),
            spl("moustache", [(0, 2.715, Z+.15, .044), (.09, 2.70, Z+.14, .036), (.17, 2.65, Z+.09, .028), (.21, 2.71, Z+.05, .016)], WL, mirror="x"),
            ball("mouth", [0, 2.655, Z+.12], [.13, .05, .08], G, mode="sub"),
            spl("beard", [(0, 2.60, Z+.08, .10), (0, 2.45, Z+.04, .075), (0, 2.30, Z+.015, .03)], WL),
            grp("braid", [spl("g", [(0, 2.62, Z+.19, .014), (0, 2.45, Z+.13, .014), (0, 2.30, Z+.05, .012)], G, mode="sub")], at=[0, 0, 0]),
            spl("lock", [(.055, 2.60, Z+.09, .04), (.12, 2.48, Z+.05, .03), (.14, 2.37, Z+.01, .014)], WL, mirror="x")]
    face = [grp("mask", face)]
    return ("Mass: a tall round stave on a stone plinth and a turned cushion base, with a cushion capital. Carved: a bearded mask head under a helmet band, a two-strand plait round the lower shaft. Added: a cross tie with two curved knee braces, shields on the capital.",
            tags("column", ["stave column", "carved column", "wooden pillar", "mask pillar", "stave church column"], "ground", {"Stone": M("stone"), "Wood": OAK()}, setting=NS),
            [L("Stone", stone, .9), L("Wood", wood+carve+brace+face, .7)])


def hearth_long():
    rng = np.random.default_rng(3)
    stones = []
    def stone(n, x, z, sx, sz): 
        h = float(rng.uniform(.19, .27))
        stones.append(box(n, [round(x, 3), round(h/2, 3), round(z, 3)], [round(sx, 3), round(h, 3), round(sz, 3)], [STONE, STONE_L, STONE_D][int(rng.integers(3))], round=.55, rotate=[0, round(float(rng.uniform(-9, 9)), 1), 0]))
    for side, z in enumerate((.46, -.46)):
        ws = rng.uniform(.7, 1.3, 8 if side else 7); ws *= 2.56/ws.sum(); x = -1.28
        for i, w in enumerate(ws): stone(f"s{side}{i}", float(x+w/2), z+float(rng.uniform(-.015, .015)), float(w)+.005, float(rng.uniform(.18, .24))); x += w
    for i, z in enumerate((-.23, .02, .25)):
        for sg in (1, -1): stone(f"e{i}{sg}", sg*1.19, z*sg, .22, .29)
    ash = [box("bed", [0, .045, 0], [2.34, .09, .84], "#8d8880", round=.2), *[ball(f"heap{i}", [x, .08, z], [.55, .08, .42], "#a19c93") for i, (x, z) in enumerate(((-.55, .08), (.1, -.1), (.68, .05)))]]
    coals = [seg(f"log{i}", a, b, .055, "#2c2622", round=.2) for i, (a, b) in enumerate((((-.42, .12, -.22), (.30, .16, .14)), ((-.30, .12, .24), (.40, .15, -.20)), ((-.05, .20, -.27), (.06, .17, .28))))]
    for i in range(20):
        x, z = float(rng.uniform(-.80, .80)), float(rng.uniform(-.27, .27)); s_ = float(rng.uniform(.09, .16))
        coals.append(box(f"coal{i}", [round(x, 3), .11, round(z, 3)], [round(s_, 3), round(s_*.75, 3), round(s_*.9, 3)], "#35302c" if i % 3 else "#4a3430", round=.35, rotate=[round(float(rng.uniform(-25, 25)), 1), round(float(rng.uniform(0, 90)), 1), 0]))
    X = .94
    iron = [grp("upright", [cyl("post", [X, .66, 0], .030, 1.24, IRON, round=.3), spl("fork", [(X-.085, 1.40, 0, .024), (X-.06, 1.30, 0, .026), (X, 1.255, 0, .030), (X+.06, 1.30, 0, .026), (X+.085, 1.40, 0, .024)], IRON),
                            spl("foot_f", [(X, .30, 0, .026), (X+.02, .14, .15, .026), (X+.03, .06, .30, .028)], IRON, mirror="z"),
                            *[cyl(f"knop{i}", [X, y, 0], .048, .05, IRON_D, round=.5) for i, y in enumerate((.36, .98))]], mirror="x"),
            cyl("bar", [0, 1.29, 0], .030, 2.10, IRON_D, axis="x", round=.4)]
    ch, ln = chain("chain", [0, 1.285, 0], .42, link=.12, c=IRON)
    top = 1.285-ln
    pot = [ch, spl("bail", [(.19*math.cos(t), top-.17+.19*math.sin(t), 0, .016) for t in np.linspace(0, math.pi, 17)], IRON),
           grp("pot", [lathe("body", [0, top-.40, 0], [[.001, 0], [.12, .012], [.19, .07], [.22, .15], [.205, .22], [.185, .25], [.205, .27]], IRON_D),
                       lathe("in", [0, top-.40, 0], [[.001, .05], [.14, .07], [.185, .15], [.165, .25], [.175, .30]], IRON_D, mode="sub")]),
           grp("ears", [ball("e", [.195, top-.155, 0], [.05, .06, .05], IRON)], mirror="x")]
    return ("Mass: a long low hearth: a kerb of uneven stones round a bed of ash with charred logs and ember stones. Added: two forked iron uprights, a crossbar, a chain and an empty pot. Sockets for fire and smoke.",
            tags("hearth", ["long hearth", "fire pit", "cooking fire", "longhouse fireplace", "cauldron fire"], "ground",
                 {"Stone": M("stone"), "Ash": M("ash"), "Coals": M("charcoal"), "Metal": M("wrought_iron")}, setting=NS,
                 sockets={"flame": {"for": "fire", "at": [0, .17, 0], "size": .9}, "smoke": {"for": "smoke", "at": [0, 1.5, 0], "size": .6}}),
            [L("Stone", stones, .95), L("Ash", ash, 1.0), L("Coals", coals, .9), L("Metal", iron+pot, .45, .8)])


def bench_wall():
    EARTH = "#5f4a34"
    earth = [box("fill", [0, .19, -.02], [2.88, .38, .80], EARTH, round=.05)]
    wood = [box("plank_lo", [0, .11, .40], [2.94, .19, .08], WD, round=.15), box("plank_hi", [0, .30, .405], [2.94, .175, .08], W_, round=.15),
            box("back_board", [0, .22, -.43], [2.94, .40, .07], WD), box("end", [1.45, .20, -.02], [.08, .40, .84], W_, mirror="x"),
            box("sitting_beam", [0, .43, .36], [2.96, .11, .22], WL, round=.2), box("back_rail", [0, .41, -.42], [2.96, .08, .12], W_, round=.2),
            grp("deck", [box("d", [0, .40, -.06], [2.88, .06, .64], W_), box("j", [0, .40, -.06], [.016, .2, .8], G, mode="seam", blend=.012, repeat=lin(9, 1, 1, .31, 0, 0))]),
            grp("pegs", [ball("p", [0, 0, 0], [.06, .06, .045], WL)], at=[0, .11, .44], repeat=lin(6, 1, 1, .46, 0, 0))]
    wood.append(twist("edge", 2.8, .040, .020, 12, lambda u, v, h: (u-1.4, .43+v, .466+h)))
    def post(n, x, h):
        k = [box("post", [x, h/2, .42], [.17, h, .17], W_, round=.1), box("foot", [x, .04, .42], [.22, .08, .22], WD, round=.2),
             grp("rings", [box("r", [x, y, .42], [.19, .03, .19], G) for y in (h-.20, h-.27)], mode="sub"),
             box("panel", [x, .30, .51], [.09, .30, .03], G, mode="sub"),
             spl("twine", [(x+.024*math.sin(t*math.pi*4), .17+.26*t, .492, .014) for t in np.linspace(0, 1, 25)], WL),
             cyl("neck", [x, h+.02, .42], .06, .07, WD), ball("head", [x, h+.13, .43], [.17, .19, .18], W_),
             spl("snout", [(x, h+.14, .48, .055), (x, h+.12, .56, .038), (x, h+.135, .60, .030)], W_),
             ball("eye", [x+.062, h+.165, .49], [.038, .038, .038], G, mode="sub"), ball("eye2", [x-.062, h+.165, .49], [.038, .038, .038], G, mode="sub"),
             box("jaw", [x, h+.09, .58], [.2, .016, .10], G, mode="sub"),
             spl("mane", [(x, h+.21, .45, .035), (x, h+.25, .36, .03), (x, h+.19, .30, .018)], WL)]
        return grp(n, k)
    wood += [post("post_l", -1.40, .80), post("post_r", 1.40, .80), post("post_m", 0, .62)]
    FUR, FUR_D = "#cfc0a0", "#8a6a4c"
    def pelt(n, x, c, c2, ang):
        return grp(n, [ball("body", [0, 0, 0], [.84, .09, .56], c, blend=.04), *[ball(f"leg{i}", [sx*.36, -.004, sz*.22], [.28, .06, .17], c, blend=.05, rotate=[0, -sx*sz*35, 0]) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
                       *[ball(f"tuft{i}", [-.27+.135*i, .025, (.08, -.09, .06, -.05, .09)[i]], [.20, .07, .18], c2, blend=.03) for i in range(5)]], at=[x, .455, -.08], rotate=[0, ang, 0])
    fur = [pelt("pelt_a", -.72, FUR, "#ded2b6", 7), pelt("pelt_b", .70, FUR_D, "#9d7c5a", -9)]
    return ("Mass: a raised side bench 3 m long: an earth-filled platform held by a plank front, deck boards and a broad sitting beam. Carved: a twist along the beam, three posts with beast heads. Added: two pelts.",
            tags("bench", ["side bench", "wall bench", "longhouse bench", "sleeping platform", "raised bench"], "ground", {"Wood": OAK(), "Earth": M("soil"), "Fur": M("fur")}, setting=NS),
            [L("Earth", earth, .95), L("Wood", wood, .75), L("Fur", fur, .95)])


def dock_ship():
    rng = np.random.default_rng(11)
    ROPE = "#c3a268"
    planks = []
    n = 17; p = 4.0/n
    for i in range(n):
        x = -2.0+p*(i+.5); ln = 1.62+float(rng.uniform(-.06, .10)); z = float(rng.uniform(-.035, .035))
        planks.append(box(f"plank{i}", [round(x, 3), .962, round(z, 3)], [round(p-.022, 3), .075, round(ln, 3)], [W_, WL, "#9a6a42"][int(rng.integers(3))], round=.12))
        planks += [ball(f"nail{i}{j}", [round(x, 3), .998, s_*.55], [.045, .022, .045], "#3b332d") for j, s_ in enumerate((1, -1))]
    frame_ = [box("stringer", [0, .865, .55], [3.96, .14, .15], WD, mirror="z")]
    for i, x in enumerate((-1.68, 0, 1.68)):
        frame_.append(box(f"cap{i}", [x, .76, 0], [.18, .14, 1.56], W_, round=.1))
    piles = []
    for i, x in enumerate((-1.68, 0, 1.68)):
        for sg in (1, -1):
            tall = (x != 0 and sg > 0); h = 1.52 if tall else .84
            z = sg*(.80 if tall else .62)
            piles += [cyl(f"pile{i}{sg}", [x, h/2, z], .125, h, WD, round=.08), cyl(f"collar{i}{sg}", [x, .16, z], .14, .06, G, round=.4)]
            if tall:
                piles += [ball(f"knob{i}", [x, h+.02, z], [.22, .18, .22], W_), cyl(f"neck{i}", [x, h-.09, z], .14, .05, WL, round=.5), box(f"peg{i}", [x, 1.20, z], [.40, .06, .06], WL, round=.3)]
                piles.append(box(f"tiebeam{i}", [x, .76, .70], [.16, .12, .22], W_))
    for i, x in enumerate((-1.68, 0, 1.68)):
        for sg in (1, -1):
            piles.append(seg(f"brace{i}{sg}", (x+sg*.04, .14, -.62*sg), (x+sg*.04, .74, .62*sg), .045, W_))
    ropes = []
    for i, x in enumerate((-1.68, 1.68)):
        ropes += [hoop(f"wrap{i}{j}", 1.06+.052*j, .138, .030, ROPE, at=(x, .80)) for j in range(3)]
    ropes += [hoop(f"coil{j}", 1.030+.048*j, .25-.03*j, .032, ROPE, at=(.85, -.22)) for j in range(3)] + [hoop("coil_in", 1.030, .165, .032, ROPE, at=(.85, -.22))]
    ropes.append(spl("run", [(-1.68+.13, 1.11, .84, .030), (-1.2, .86, .90, .030), (-.4, .74, .93, .030), (.5, .76, .92, .030), (1.2, .90, .89, .030), (1.55, 1.11, .86, .030)], ROPE))
    return ("Mass: a 4 m timber jetty, deck at 1 m: uneven nailed planks on two stringers and three cap beams over six piles with cross braces. Added: two tall mooring posts with rope turns, a slack mooring line, a coil on the deck.",
            tags("dock", ["jetty", "pier", "wooden dock", "landing stage", "ship dock"], "ground", {"Wood": M("oak", condition=["weathered"]), "Rope": M("rope")}, setting=["harbour"]),
            [L("Wood", planks+frame_+piles, .8), L("Rope", ropes, .9)])


def palisade_wood():
    BARK, CUT = "#7d5334", "#c99a66"
    logs = []
    for k, (h, x0, c) in enumerate(((2.66, -1.375, BARK), (2.52, -1.125, "#6c472d"))):
        logs.append(grp(f"logs{k}", [lathe("log", [0, 0, 0], [[.124, 0], [.129, .05], [.125, h-.42]], c), lathe("point", [0, 0, 0], [[.125, h-.43], [.118, h-.36], [.004, h]], CUT)],
                        at=[x0+1.25, 0, 0], repeat=lin(6, 1, 1, .50, 0, 0)))
    logs += [box("rail_front", [0, 1.86, .12], [3.0, .15, .09], WD, round=.1), box("rail_foot", [0, .34, .12], [3.0, .15, .09], WD, round=.1),
             grp("pegs", [cyl("p", [0, 0, 0], .032, .08, WL, axis="z", round=.3)], at=[0, 1.86, .17], repeat=lin(12, 1, 1, .25, 0, 0)),
             grp("pegs2", [cyl("p", [0, 0, 0], .032, .08, WL, axis="z", round=.3)], at=[0, .34, .17], repeat=lin(12, 1, 1, .25, 0, 0))]
    walk = [box("plank_a", [0, 1.36, -.30], [3.0, .08, .22], WL, round=.1), box("plank_b", [0, 1.355, -.54], [3.0, .08, .23], W_, round=.1), box("plank_c", [0, 1.362, -.79], [3.0, .08, .24], WL, round=.1),
            box("ledger", [0, 1.26, -.17], [3.0, .14, .12], WD),
            grp("support", [box("post", [1.22, .63, -.82], [.15, 1.26, .15], W_, round=.15), box("joist", [1.22, 1.27, -.50], [.13, .11, .80], WD),
                            seg("brace", (1.22, .70, -.78), (1.22, 1.22, -.22), .050, W_), box("shoe", [1.22, .04, -.82], [.24, .08, .24], WD, round=.2)], mirror="x"),
            box("post_mid", [0, .63, -.82], [.15, 1.26, .15], W_, round=.15), box("joist_mid", [0, 1.27, -.50], [.13, .11, .80], WD), seg("brace_mid", (0, .70, -.78), (0, 1.22, -.22), .050, W_),
            box("shoe_mid", [0, .04, -.82], [.24, .08, .24], WD, round=.2)]
    wood = [grp("all", logs+walk), clipx()]
    return ("Mass: a 3 m run of twelve pointed logs, tall and short in turn, bound by two pegged rails, with a plank wall walk on posts and braces behind. Flat ends.",
            tags("palisade", ["palisade wall", "log wall", "stockade", "wooden fence", "fort wall"], "ground", {"Wood": M("log")}, setting=["town"], sockets=walls2()),
            [L("Wood", wood, .8)])


def stone_rune_picture():
    ST, RL, LN = "#8b897f", "#bdbaa8", "#55544d"
    T = .36; z = T/2
    mass = [grp("outline", [cyl("head", [0, 1.78, 0], .80, T, ST, axis="z", round=.1), cvx("stem", [(-.58, 0), (.58, 0), (.46, 1.28), (-.46, 1.28)], T, ST)]),
            box("chip_top", [.55, 2.60, 0], [.5, .3, 1], ST, mode="sub", rotate=[0, 0, -38]),
            box("chip_l", [-.90, 1.55, 0], [.3, .5, 1], ST, mode="sub", rotate=[0, 0, 12]),
            box("back_a", [-.5, 2.35, -.28], [1.6, .9, .3], ST, mode="sub", rotate=[-16, 14, 20]),
            box("back_b", [.55, .55, -.30], [1.0, 1.4, .3], ST, mode="sub", rotate=[6, -18, -8]),
            box("back_c", [.0, 1.45, -.34], [2.2, .7, .3], ST, mode="sub", rotate=[9, 6, -30]),
            box("back_d", [-.75, .7, -.28], [.9, 1.6, .3], ST, mode="sub", rotate=[0, 28, -6]),
            box("back_e", [.75, 1.9, -.29], [.8, 1.2, .3], ST, mode="sub", rotate=[4, -26, 14]),
            box("back_f", [.1, 2.0, -.31], [.9, .5, .3], ST, mode="sub", rotate=[-8, -8, -22]),
            box("back_g", [-.25, .25, -.30], [1.0, .6, .3], ST, mode="sub", rotate=[-14, 8, 12]),
            box("side_r", [.83, 1.30, 0], [.3, .45, 1], ST, mode="sub", rotate=[0, 0, -24]),
            box("top_l", [-.62, 2.58, 0], [.5, .3, 1], ST, mode="sub", rotate=[0, 0, 40]),
            box("foot", [0, -.5, 0], [3, 1, 2], ST, mode="sub")]
    foot = [box("socket", [0, .07, 0], [1.34, .14, .58], STONE_D, round=.35), ball("rock_l", [-.60, .09, .16], [.34, .20, .28], STONE), ball("rock_r", [.56, .08, -.18], [.40, .19, .30], STONE_D)]
    def bar_(n, a, b, w, c=RL, d=.05, zz=z): 
        dx, dy = b[0]-a[0], b[1]-a[1]
        return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, zz], [math.hypot(dx, dy)+w*.5, w, d], c, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], round=.2)
    def path_(n, pts, w, **k): return grp(n, [bar_(f"b{i}", a, b, w, **k) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    def arc_(cx, cy, r, a0, a1, m): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/m)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/m))) for i in range(m+1)]
    rel = [path_("border", [(-.47, .20), (-.38, 1.26)]+arc_(0, 1.78, .69, 222, -42, 24)+[(.38, 1.26), (.47, .20), (-.47, .20)], .050),
           path_("band", [(-.53, 1.38), (.53, 1.38)], .045), path_("band2", [(-.51, 1.30), (.51, 1.30)], .030)]
    # horse and rider in the head field
    rider = [ball("barrel", [-.02, 1.84, z-.005], [.54, .23, .07], RL), ball("chest", [.20, 1.87, z-.005], [.22, .27, .07], RL), ball("rump", [-.23, 1.86, z-.005], [.24, .25, .07], RL),
             bar_("neck", (.22, 1.90), (.36, 2.10), .12), bar_("head", (.34, 2.12), (.52, 2.01), .085), bar_("ear", (.34, 2.14), (.32, 2.22), .035),
             *[path_(f"leg{i}", pts, .048) for i, pts in enumerate(([(.24, 1.80), (.40, 1.66), (.39, 1.52)], [(.14, 1.78), (.18, 1.64), (.10, 1.53)], [(-.20, 1.78), (-.15, 1.64), (-.21, 1.52)], [(-.29, 1.82), (-.42, 1.66), (-.40, 1.52)]))],
             path_("tail", [(-.31, 1.91), (-.47, 1.87), (-.50, 1.68), (-.57, 1.61)], .060),
             bar_("torso", (-.04, 1.92), (-.02, 2.17), .13), ball("face", [-.01, 2.27, z], [.12, .13, .07], RL), path_("arm", [(-.02, 2.12), (.13, 2.04), (.30, 2.06)], .045),
             cyl("shield", [-.14, 2.06, z+.012], .105, .05, RL, axis="z", round=.3), rring("shield_line", [-.14, 2.06, z+.042], .068, .048, .03, LN, rnd=0, mode="sub"),
             path_("spear", [(-.27, 2.30), (.20, 2.40)], .028), cvx("point", [(.18, 2.37), (.32, 2.42), (.17, 2.43)], .05, RL, z=z)]
    # ship with a chequered sail below
    hull_top = [(-.34, .66), (-.20, .58), (.20, .58), (.34, .66)]
    ship = [cvx("hull", [(-.33, .63), (-.20, .46), (.20, .46), (.33, .63), (.19, .59), (-.19, .59)][::1][:4], .052, RL, z=z),
            path_("stem_r", [(.29, .60), (.38, .74), (.37, .88), (.30, .90), (.28, .84)], .045), path_("stem_l", [(-.29, .60), (-.38, .74), (-.37, .88), (-.30, .90), (-.28, .84)], .045),
            box("plank_line", [0, .55, z+.02], [.7, .018, .05], LN, mode="sub"),
            box("mast", [0, .80, z], [.040, .40, .05], RL),
            cvx("sail", [(-.20, .78), (.20, .78), (.27, 1.20), (-.27, 1.20)], .054, RL, z=z),
            grp("lattice", [box("a", [0, 0, 0], [.022, 1.0, .06], LN, rotate=[0, 0, 40], repeat=lin(6, 1, 1, .14, 0, 0))], at=[0, .99, z+.028], mode="sub"),
            grp("lattice2", [box("a", [0, 0, 0], [.022, 1.0, .06], LN, rotate=[0, 0, -40], repeat=lin(6, 1, 1, .14, 0, 0))], at=[0, .99, z+.028], mode="sub"),
            path_("waves", [(-.40+.10*i, .29+(.085 if i % 2 else 0)) for i in range(9)], .040)]
    rel += [grp("rider", rider, at=[0, -.015, 0]), grp("ship", ship)]
    return ("Mass: a mushroom-shaped picture stone, its back broken in big planes, set among foot stones. Raised in low relief: a plaited-free plain border, a rider with shield and spear on a horse, a ship with a chequered sail on waves. No runes.",
            tags("stone", ["picture stone", "rune stone", "viking monument", "standing stone", "memorial stone"], "ground", {"Stone": M("limestone")}, setting=["town"]),
            [L("Stone", [grp("slab", mass), grp("relief", rel), *foot], .9)])


TYPES = {"rack_fish_grill": "first_nations/props/camp", "dish_grease": "first_nations/props/kitchen", "bag_beaded_fringed": "first_nations/props/clothing",
         **{t: "norse/architecture/"+c for c, ts in (("walls", "wall_stave wall_turf"), ("doors", "door_carved_stave"), ("windows", "window_shutter"),
            ("roofs", "roof_shingle_section roof_turf_section"), ("columns", "column_stave"), ("interior", "hearth_long bench_wall"), ("docks", "dock_ship"),
            ("fences", "palisade_wood"), ("monuments", "stone_rune_picture")) for t in ts.split()}}


def main(names):
    memo = ROOT / "_scratch/ar02/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
    print(" ".join(f"{TYPES[t]}/{t}:{nums[t]}" for t in names))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
