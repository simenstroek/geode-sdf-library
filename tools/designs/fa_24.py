"""Fantasy batch FA24: braziers, stone fire bowl and lantern, campfire, two cauldrons.  python tools/designs/fa_24.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

COAL, EMBER, ASH, STEW, CHAR = "#3b332f", "#d8641e", "#6a625a", "#7a4a2a", "#453831"

def M(s): return L("Metal", s, .45, 1)
def around(n, kids, count, turn=0, at=(0, 0, 0), **k):
    return grp(n, [grp(n+"_ring", kids, repeat=rad(count, 0))], at=at, rotate=[0, turn, 0], **k)
def arc(n, cx, cy, R, t, a0, a1, d, c, **k):
    """Flat bar bent to a circle arc in x-y (centre line radius R, angles a0..a1, span <= 180)."""
    out = R+t/2
    half = lambda m, a: grp(m, [box("half", [0, out+.01, 0], [2*out+.04, 2*out+.02, d+1], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [cyl("o", [0, 0, 0], out, d, c, axis="z", round=.1), cyl("i", [0, 0, 0], R-t/2, d+.1, c, axis="z", mode="sub"),
                   half("from", a0), half("to", a1-180)], at=[cx, cy, 0], **k)

def coals(n, seed, rx, y0, rise, count, s):
    """Heap of faceted lumps, radius rx, heaped `rise` high in the middle. Returns (dark layer shapes, glowing layer shapes)."""
    r = random.Random(seed); dark, hot = [], []
    for i in range(count):
        a, q = i*2.4, math.sqrt((i+.5)/count)
        x, z = math.cos(a)*q*rx, math.sin(a)*q*rx; y = y0+(1-q*q)*rise+r.uniform(-.2, .2)*s
        glow = i % 3 == 0
        # one tumbled block a lump: enough facets at this size
        lump = box(f"{n}{i}", [x, y, z], [s*r.uniform(1, 1.4), s*r.uniform(.7, 1), s], EMBER if glow else COAL, round=.08,
                   rotate=[r.uniform(-40, 40), r.uniform(0, 90), r.uniform(-40, 40)])
        (hot if glow else dark).append(lump)
    return dark, hot

def fire(y, h, spread):
    """Several tongues of different height standing on the coals."""
    spots = [(0, 0, 1.0), (-.75, .25, .62), (.7, -.3, .72), (.35, .7, .48), (-.3, -.7, .55)]
    return [flame(f"fire{i}", [x*spread, y, z*spread], h*s) for i, (x, z, s) in enumerate(spots)]

def fire_layers(dark, hot, flames):
    return [L("Coal", dark, .95), L("Glow", hot, .6), L("Flame", flames, .5)]


def brazier_tall():
    d = .04
    leg = [arc("upper", .705, .75, .545, .032, 146.6, 180, d, IRON), box("shank", [.16, .55, 0], [.032, .42, d], IRON),
           arc("lower", .515, .34, .355, .032, 180, 235, d, IRON),
           grp("curl", [cyl("o", [0, 0, 0], .05, d+.008, IRON_L, axis="z", round=.15), cyl("i", [0, 0, 0], .022, .2, IRON_L, axis="z", mode="sub")], at=[.34, .05, 0]),
           *[box(f"clamp{i}", [.165, y, 0], [.058, .062, d+.022], IRON_L, round=.15) for i, y in enumerate((.74, .34))],
           *[ball(f"rivet{i}", [.195, y, 0], .024, IRON_L) for i, y in enumerate((.74, .34))]]
    bars = [box("bar", [.275, 1.205, 0], [.022, .33, .034], IRON, rotate=[0, 0, -6]),
            box("ear", [.296, 1.385, 0], [.024, .06, .036], IRON_L, rotate=[0, 0, -28])]
    iron = [around("Legs", leg, 4, turn=45),
            ring("collar_hi", .722, .758, .19, .145, IRON), ring("collar_lo", .322, .358, .19, .145, IRON),
            lathe("pan", [0, 1.055, 0], [[0, -.035], [.17, -.03], [.255, .005], [.27, .035], [0, .036]], IRON),
            ring("hoop_low", 1.075, 1.12, .285, .245, IRON_L), ring("hoop_mid", 1.19, 1.22, .292, .262, IRON), ring("hoop_top", 1.31, 1.36, .31, .275, IRON_L),
            around("Basket", bars, 14),
            around("Studs", [ball("stud", [.308, 1.335, 0], .022, BRASS)], 14, turn=12.9)]
    dark, hot = coals("coal", 3, .2, 1.11, .08, 26, .085)
    return ("Mass: fire basket (pan, three hoops, flared bars) on four S-bowed strap legs with scroll feet, two ring collars with clamps. Cut: ring bores, open basket. Repeats: legs and bars radial.",
            [M(iron), *fire_layers(dark, hot, fire(1.2, .42, .11))])

def brazier_basket():
    y0, y1, r0, r1 = .24, .96, .24, .31
    R = lambda y: r0+(r1-r0)*(y-y0)/(y1-y0)
    tilt = -math.degrees(math.atan2(r1-r0, y1-y0))
    hoop = lambda n, y, h, c: ring(n, y-h/2, y+h/2, R(y)+.012, R(y)-.016, c)
    bar = [box("bar", [R(.63)+.008, .63, 0], [.022, .8, .046], IRON, rotate=[0, 0, tilt]),
           box("tip", [R(1.065)+.008, 1.065, 0], [.022, .11, .046], IRON_L, rotate=[0, 0, tilt], cone=.9)]
    nails = [ball(f"nail{i}", [R(y)+.022, y, 0], .026, IRON_L) for i, y in enumerate((.29, .52, .74, .945))]
    leg = [arc("knee", .2, .13, .11, .044, 0, 105, .06, IRON), arc("shin", .375, .13, .065, .044, 180, 262, .06, IRON),
           grp("toe", [cyl("o", [0, 0, 0], .045, .07, IRON_L, axis="z", round=.2), cyl("i", [0, 0, 0], .018, .2, IRON_L, axis="z", mode="sub")], at=[.378, .045, 0]),
           box("collar", [.305, .135, 0], [.075, .036, .082], IRON_L, round=.2)]
    iron = [around("Legs", leg, 3, turn=30),
            lathe("floor", [0, .245, 0], [[0, -.03], [.2, -.022], [.245, 0], [.243, .025], [0, .026]], IRON),
            hoop("hoop0", .29, .065, IRON_L), hoop("hoop1", .52, .042, IRON), hoop("hoop2", .74, .042, IRON), hoop("hoop3", .945, .055, IRON_L),
            around("Bars", bar, 12), around("Nails", nails, 12)]
    dark, hot = coals("coal", 8, .19, .31, .2, 30, .11)
    return ("Mass: flared strap-iron basket (bars radial, four hoops with nail heads) open between the straps, coals inside. Three cabriole feet radial. Cut: hoop bores, scroll toes.",
            [M(iron), *fire_layers(dark, hot, fire(.46, .58, .15))])

def firebowl_stone():
    chip = lambda n, at, s, c: box(n, at, [s, s, s], c, rotate=[35, 45, 20], mode="sub")
    base = [box("step0", [0, .075, 0], [.74, .15, .74], STONE_D, round=.06), box("step1", [0, .2, 0], [.6, .11, .6], STONE, round=.08),
            box("flare", [0, .3, 0], [.5, .1, .5], STONE_L, cone=.3),
            box("shaft", [0, .54, 0], [.34, .42, .34], STONE, cone=.14),
            grp("cap", [box("flare", [0, 0, 0], [.4, .1, .4], STONE, cone=.28)], at=[0, .77, 0], rotate=[180, 0, 0]),
            box("abacus", [0, .845, 0], [.44, .055, .44], STONE_L, round=.15),
            grp("panels", [box("panel", [.19, .53, 0], [.05, .3, .17], STONE_D, rotate=[0, 0, 2.6])], mode="sub"),
            chip("chip0", [.37, .15, .37], .11, STONE_D), chip("chip1", [-.37, .15, .2], .06, STONE_D), chip("chip2", [-.3, .255, .3], .06, STONE)]
    # the panel on all four faces
    base[6] = grp("panels", [around("panel", [box("p", [.175, .535, 0], [.04, .3, .16], STONE_D, rotate=[0, 0, 1.6])], 4)], mode="sub")
    bowl = [lathe("bowl", [0, 1.06, 0], [[0, -.2], [.2, -.19], [.36, -.12], [.47, -.01], [.505, .08], [.5, .09], [0, .095]], STONE),
            ring("neck", .855, .9, .22, 0.01, STONE_L), ring("lip", 1.12, 1.2, .55, .3, STONE_L, round=.3),
            ring("band", 1.04, 1.065, .53, .46, STONE_D),
            lathe("hollow", [0, 1.16, 0], [[0, -.17], [.22, -.15], [.36, -.07], [.43, .01], [.44, .1]], STONE_D, mode="sub"),
            grp("joints", [box("j", [0, 1.17, 0], [1.3, .11, .012], JOINT)], rotate=[0, 25, 0], mode="seam", blend=.012),
            chip("nick0", [.54, 1.2, .1], .08, STONE), chip("nick1", [-.3, 1.205, .45], .06, STONE), chip("nick2", [-.45, 1.19, -.3], .045, STONE)]
    dark, hot = coals("coal", 5, .33, 1.04, .11, 32, .13)
    return ("Mass: stepped square plinth, flared square pedestal, wide turned bowl with a heavy rounded lip. Cut: sunk panel each face, bowl hollow, chips, lip joint. Coals and flames in the bowl.",
            [L("Stone", base+bowl, .9), *fire_layers(dark, hot, fire(1.14, .44, .17))])

def lantern_stone():
    def gable(n, w, h, depth, y, c):
        a = math.degrees(math.atan2(h, w/2)); s = 1.2
        nx, ny = math.sin(math.radians(a)), math.cos(math.radians(a))
        return grp(n, [box("block", [0, h/2, 0], [w, h, depth], c),
                       box("slope", [w/4+nx*s/2, h/2+ny*s/2, 0], [s, s, depth+.2], c, rotate=[0, 0, -a], mode="sub", mirror="x"),
                       cyl("eye", [0, h*.34, depth/2], h*.14, .05, JOINT, axis="z", mode="sub"),
                       cyl("eye_back", [0, h*.34, -depth/2], h*.14, .05, JOINT, axis="z", mode="sub")], at=[0, y, 0])
    chip = lambda n, at, s: box(n, at, [s, s, s], STONE_D, rotate=[35, 45, 20], mode="sub")
    lean = math.degrees(math.atan2(.05, .76))
    stone = [box("step0", [0, .08, 0], [.66, .16, .66], STONE_D, round=.06), box("step1", [0, .22, 0], [.54, .12, .54], STONE, round=.08),
             box("foot", [0, .32, 0], [.46, .08, .46], STONE_L, cone=.18),
             box("post", [0, .74, 0], [.38, .78, .38], STONE, cone=.26),
             grp("panels", [around("panel", [box("p", [.172, .73, 0], [.036, .6, .18], STONE_D, rotate=[0, 0, lean+.4])], 4)], mode="sub"),
             box("neck", [0, 1.15, 0], [.34, .06, .34], STONE_D), box("shelf", [0, 1.22, 0], [.52, .09, .52], STONE_L, round=.12),
             box("sill", [0, 1.29, 0], [.44, .06, .44], STONE),
             box("house", [0, 1.49, 0], [.38, .36, .38], STONE, round=.04),
             box("lintel", [0, 1.7, 0], [.44, .07, .44], STONE_L, round=.08),
             box("eave", [0, 1.765, 0], [.58, .07, .58], STONE_D, round=.1),
             box("room", [0, 1.49, 0], [.27, .27, .27], JOINT, mode="sub"),
             box("window_z", [0, 1.49, 0], [.23, .26, .6], JOINT, mode="sub"), box("window_x", [0, 1.49, 0], [.6, .26, .23], JOINT, mode="sub"),
             chip("chip0", [.33, .16, .33], .1), chip("chip1", [-.27, 1.265, .26], .06), chip("chip2", [.29, 1.8, .29], .07),
             gable("roof_z", .52, .3, .54, 1.795, STONE),
             grp("roof_x", [gable("g", .52, .3, .54, 0, STONE)], at=[0, 1.795, 0], rotate=[0, 90, 0]),
             box("spire", [0, 2.04, 0], [.22, .22, .22], STONE_L, cone=.6, rotate=[0, 45, 0]),
             lathe("finial", [0, 2.11, 0], [[.04, -.05], [.035, -.03], [.075, .01], [.05, .05], [0, .09]], STONE_L)]
    bars = [around("Bars", [box("up", [.172, 1.49, 0], [.024, .29, .022], IRON), box("across", [.172, 1.49, 0], [.022, .022, .25], IRON)], 4)]
    return ("Mass: stepped plinth, tapering square post, open light house, cross-gabled pointed cap with spire and finial. Cut: sunk panel each face, hollow and four windows, gable eyes, chips. Repeats: crossed bars radial.",
            [L("Stone", stone, .9), M(bars), L("Glow", [box("light", [0, 1.45, 0], [.19, .2, .19], "#ffb84a", round=.3)], .5),
             L("Flame", [flame("wick", [0, 1.53, 0], .12)], .5)])

def pot(n, R, y, feet=False):
    """Cast iron pot with belly radius R, bottom at y: rolled rim, hollow. Returns (shapes, rim y, lug x)."""
    p = lambda pts: [[a*R, b*R] for a, b in pts]
    body = [lathe("belly", [0, y, 0], p([(0, 0), (.62, .03), (.92, .24), (1.0, .56), (.92, .91), (.76, 1.11), (.775, 1.2), (.87, 1.25), (0, 1.27)]), IRON),
            ring("rolled_rim", y+1.22*R, y+1.38*R, .94*R, .5*R, IRON_L, round=.6),
            ring("band", y+.8*R, y+.86*R, .975*R, .5*R, IRON_L, round=.3),
            lathe("hollow", [0, y, 0], p([(0, .13), (.62, .19), (.87, .58), (.68, 1.1), (.76, 1.42), (.76, 1.7)]), IRON, mode="sub")]
    return grp(n, body), y+1.38*R, .93*R

def stew(R, y, seed, c=STEW):
    """Liquid surface below the rim with a few lumps."""
    r = random.Random(seed)
    s = [cyl("surface", [0, y+.98*R, 0], .76*R, .05*R, c)]
    for i in range(6):
        a, q = i*2.4, .15+.08*i
        s.append(box(f"lump{i}", [math.cos(a)*q*R, y+R, math.sin(a)*q*R], [R*r.uniform(.14, .22), R*.1, R*.14], r.choice(["#9a6a38", "#8b5a3c", "#a88a48"]),
                     round=.5, rotate=[r.uniform(-10, 10), r.uniform(0, 90), 0]))
    return L("Stew", s, .35)

def lug(n, x, y, c=IRON_L, s=1.0):
    """Ring ear at +-x for the bail."""
    return grp(n, [box("root", [x-.01*s, y-.02*s, 0], [.04*s, .08*s, .07*s], c, round=.3),
                   grp("eye", [cyl("o", [0, 0, 0], .052*s, .036*s, c, axis="z", round=.4), cyl("i", [0, 0, 0], .025*s, .2, c, axis="z", mode="sub")], at=[x+.022*s, y, 0])], mirror="x")

def cauldron_legs():
    R = .3; body, rim, lx = pot("Pot", R, .13)
    foot = [cyl("thigh", [0, 0, 0], .05, 0, IRON), cyl("shin", [0, 0, 0], .034, 0, IRON)]
    for s, a, b in ((foot[0], [.14, .19, 0], [.245, .1, 0]), (foot[1], [.243, .105, 0], [.224, .03, 0])):
        del s["at"], s["size"]; s.update({"from": a, "to": b, "radius": .05 if s["name"] == "thigh" else .032, "round": 1})
    foot += [ball("knee", [.242, .1, 0], .09, IRON), ball("paw", [.248, .026, 0], [.12, .052, .085], IRON_L), ring("collar", .06, .08, .045, .01, IRON_L, at=[.231, 0, 0])]
    foot[2]["blend"] = foot[3]["blend"] = .012
    ex = lx+.03; ey = rim-.05
    bail = grp("Bail", [arc("loop", 0, 0, ex, .024, 0, 180, .024, IRON_L),
                        cyl("grip", [0, ex, 0], .022, .14, IRON, axis="x", round=.4)], at=[0, ey, 0], rotate=[112, 0, 0])
    iron = [body, around("Feet", foot, 3, turn=-90, blend=.02), lug("Lugs", lx, ey), bail]
    return ("Mass: one turned cast-iron belly with a neck and rolled rim. Cut: hollow. Added: three cabriole feet with collars (radial, blended in), two ring lugs (mirrored), bail resting on the front. Stew below the rim.",
            [M(iron), stew(R, .13, 2)])

def pot_hanging():
    R = .27; body, rim, lx = pot("Pot", R, 0)
    ey = rim-.04; ex = lx+.03; up = .05
    bail = [box("upright", [ex, ey+up/2, 0], [.024, up+.01, .024], IRON_L, mirror="x"), arc("loop", 0, ey+up, ex, .024, 0, 180, .024, IRON_L)]
    top = ey+up+ex
    hook = [grp("eye", [cyl("o", [0, 0, 0], .05, .034, IRON_L, axis="x", round=.4), cyl("i", [0, 0, 0], .024, .2, IRON_L, axis="x", mode="sub")], at=[0, top+.022, 0]),
            box("shank", [0, top+.125, 0], [.028, .12, .028], IRON, round=.2),
            grp("top_eye", [cyl("o", [0, 0, 0], .045, .028, IRON_L, axis="z", round=.4), cyl("i", [0, 0, 0], .022, .2, IRON_L, axis="z", mode="sub")], at=[0, top+.21, 0])]
    iron = [body, lug("Lugs", lx, ey), grp("Bail", bail), grp("Hook", hook)]
    return ("Mass: turned cast-iron pot with rolled rim and belly band. Cut: hollow. Added: mirrored ring lugs, high bail, S of eye, shank and hanging ring. Stew below the rim.",
            [M(iron), stew(R, 0, 5)])

def campfire_cauldron():
    r = random.Random(4)
    def rod(n, a, b, rr, c, **k): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": rr, "color": c, "round": .2, "blend": 0, **k}
    py, px = 1.34, .78                      # cross pole
    wood = [rod("pole", [-.92, py, 0], [.92, py+.02, 0], .028, OAK)]
    for side in (1, -1):
        for j, z in enumerate((1, -1)):
            foot = [side*(px+r.uniform(-.04, .06)), .01, z*.46]
            tip = [side*(px-.015*z), py+.18, -z*.085]
            wood.append(rod(f"leg{side}{j}", foot, tip, .03, OAK_D if j else OAK))
    lash = []
    for side in (1, -1):
        lash.append(grp(f"lash{side}", [ring(f"turn{i}", -.014, .014, .062, .02, ROPE, round=.6, at=[0, i*.028, 0]) for i in (-1, 0, 1)], at=[side*px, py+.015, 0]))
    R = .22; base = .56
    body, rim, lx = pot("Pot", R, base)
    ey = rim-.03; ex = lx+.025
    bail = arc("Bail", 0, ey, ex, .02, 0, 180, .02, IRON_L)
    ch, _ = chain("Chain", [0, py-.02, 0], py-.02-(ey+ex), link=.075, c=IRON_L)
    iron = [body, lug("Lugs", lx, ey, s=.8), bail, ch]
    stones = []
    for i in range(15):
        a = i/15*2*math.pi+r.uniform(-.05, .05); s = r.uniform(.15, .2); c = r.choice([STONE, STONE, STONE_L, STONE_D])
        h = s*r.uniform(.6, .85)
        stones.append(grp(f"stone{i}", [box("a", [0, 0, 0], [s*1.15, h, s], c, round=.2), box("b", [0, 0, 0], [s*1.2, h*1.35, s*1.15], c, rotate=[r.uniform(30, 50), r.uniform(0, 90), r.uniform(30, 50)], mode="intersect")],
                          at=[math.cos(a)*.56, h*.4, math.sin(a)*.56], rotate=[r.uniform(-8, 8), -math.degrees(a)+90, r.uniform(-8, 8)]))
    logs = []
    for i in range(7):
        a = i/7*2*math.pi+.3+r.uniform(-.15, .15); u, v = math.cos(a), math.sin(a)
        logs.append(rod(f"log{i}", [u*.43, .045, v*.43], [-u*.04+v*.03, .14+.015*(i % 3), -v*.04-u*.03], r.uniform(.035, .048), CHAR if i % 3 else OAK_D))
    ash = [lathe("ash", [0, .03, 0], [[.4, -.03], [.34, 0], [0, .035]], ASH)]
    dark, hot = coals("coal", 11, .27, .05, .06, 24, .08)
    return ("Mass: two crossed-stick trestles lashed to a cross pole, pot on a chain over a ring of varied faceted stones, crossed charred logs, embers and flames. Cut: pot hollow, rope bores.",
            [L("Wood", wood+logs, .85), L("Rope", lash, .9), M(iron), L("Stone", stones, .9), L("Ground", ash, .95), *fire_layers(dark, hot, fire(.1, .5, .12)), stew(R, base, 9)])


ALL = [(brazier_tall, "props/lighting"), (brazier_basket, "props/lighting"), (firebowl_stone, "props/lighting"), (lantern_stone, "props/lighting"),
       (campfire_cauldron, "props/camp"), (cauldron_legs, "props/household"), (pot_hanging, "props/household")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        p = ROOT/"fantasy"/cat/f.__name__/"candidates/c01.json"
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
