"""Grow sheet 1, rows 3-4: vase, basket, furniture, fan, folded cloth, lock, bell, doormat, umbrella stand."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

OAK, OAK2, OAK3, BRASS, DARK = "#b98a55", "#9c7040", "#c89b66", "#c4a056", "#3a3430"


def beam(n, a, b, w, d, c, **k):
    """Square-section bar from a to b."""
    dx, dy, dz = (b[i]-a[i] for i in range(3))
    return box(n, P(*((a[i]+b[i])/2 for i in range(3))), P(w, math.sqrt(dx*dx+dy*dy+dz*dz), d), c,
               rotate=[round(math.degrees(math.atan2(dz, dy)), 3), 0, round(-math.degrees(math.atan2(dx, dy)), 3)], **k)


def flat(n, shape, w=3):
    """The shape with whatever reaches below the floor cut off."""
    return grp(n, [shape, bx("under", -w, w, -w, 0, -w, w, DARK, mode="sub")])


@piece("vase")
def vase():
    # 30 cm high, 18 cm across
    C = "#eee3ca"
    body = shell("body", [[.054, 0], [.058, .008], [.052, .018], [.064, .045], [.084, .10], [.092, .155], [.088, .19], [.07, .222], [.046, .245], [.041, .265], [.046, .283], [.062, .294], [.062, .30]], .009, C, floor=.018)
    lip = torus("lip", [0, .2955, 0], .0565, .0062, C, blend=.007)
    foot = torus("foot", [0, .0075, 0], .0535, .0072, C, blend=.007)
    return "Vase 30 cm: foot ring, full belly, narrow neck, flared lip, empty", [layer("Ceramic", "ceramic", [body, lip, foot], rough=.15, finish="glazed")], {"mount": "surface"}


@piece("basket")
def basket():
    # 42 cm across, 42 cm to the top of the handle
    A, B, D = "#d6a56b", "#b9854d", "#e6bd83"
    prof = [[.135, 0], [.162, .035], [.188, .11], [.198, .21]]
    def rr(y): return next(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= y <= b[1])
    body = [shell("body", prof, .012, B, floor=.015)]
    stakes = []
    for i in range(28):
        a = 360*i/28
        pts = [(rr(y)*cs(a), y, rr(y)*sn(a)) for y in (.008, .035, .11, .205)]
        stakes += [rod(f"stake{i}_{j}", p, q, .0065, A, round_=1) for j, (p, q) in enumerate(zip(pts, pts[1:]))]
    bands = [torus(f"band{i}", [0, y, 0], rr(y)+.002, .0095, A if i % 2 else D) for i, y in enumerate((.014, .042, .07, .098, .126, .154, .182))]
    rim = [torus("rim", [0, .205, 0], .199, .0125, D), torus("rim2", [0, .221, 0], .197, .009, A), torus("foot", [0, .008, 0], .14, .008, B)]
    arc = [(.199*cs(t), .205+.20*sn(t), 0) for t in range(0, 181, 15)]
    handle = [rod(f"handle{i}", p, q, .0125, A, round_=1) for i, (p, q) in enumerate(zip(arc, arc[1:]))]
    for i, t in enumerate(range(12, 180, 12)):
        handle.append(torus(f"twist{i}", [0, 0, 0], .0125, .0042, D))
        handle[-1].update(at=P(.199*cs(t), .205+.20*sn(t), 0), rotate=[25, 0, t])
    wraps = [cyl("wrap", [.199, .215, 0], .019, .05, D, round=.4, mirror="x")]
    return "Basket 42 cm: ribbed wicker bowl, thick rim, arched twisted handle", [layer("Wicker", "wicker", body+stakes+bands+rim+handle+wraps)], {"mount": "surface"}


@piece("box")
def box_():
    # .42 x .28 body, .18 high, lid open
    S_ = "#8d9195"
    W, D, H = .21, .14, .17
    body = [bx("body", -W, W, 0, H, -D, D, OAK, round=.02), bx("inside", -W+.018, W-.018, .02, .3, -D+.018, D-.018, OAK2, mode="sub"),
            grp("joints", [bx(f"j{i}", W-.018, W+.01, y, y+.022, D-.002, D+.01, OAK2) for i, y in enumerate((.02, .075, .13))], mode="seam", blend=.0025, mirror="x"),
            grp("boards", [bx("g1", -.3, .3, .058, .061, D-.0015, D+.01, DARK), bx("g2", -.3, .3, .113, .116, D-.0015, D+.01, DARK)], mode="sub", mirror="z")]
    at, tilt = [0, H+.004, -D], [-103, 0, 0]
    lid = grp("lid", [bx("plate", -W, W, 0, .055, 0, 2*D, OAK, round=.02), bx("hollow", -W+.022, W-.022, -.05, .036, .022, 2*D-.022, OAK3, mode="sub"),
                      grp("boards", [bx(f"g{i}", -W+.03, W-.03, .033, .0375, z, z+.004, DARK) for i, z in enumerate((.09, .185))], mode="sub")], at=at, rotate=tilt)
    latch = grp("latch", [bx("plate", -.022, .022, .006, .04, 2*D-.004, 2*D+.005, S_, round=.1), bx("tongue", -.009, .009, -.02, .012, 2*D+.001, 2*D+.008, S_, round=.2)], at=at, rotate=tilt)
    catch = [bx("catch", -.028, .028, .118, .15, D-.003, D+.006, S_, round=.15), bx("slot", -.012, .012, .128, .136, D+.002, D+.02, DARK, mode="sub")]
    hinge = [cyl("hinge", [.12, H+.002, -D-.004], .007, .06, S_, axis="x", mirror="x")]
    return "Wooden box, jointed boards, lid stands open, latch", [layer("Wood", "lumber", body), layer("Wood_lid", "lumber", [lid]), layer("Steel", "steel", catch+hinge), layer("Steel_latch", "steel", [latch])], {"mount": "surface", "parts": {"lid": part(["Wood_lid", "Steel_latch"], "hinge", [0, H+.003, -D-.003], [1, 0, 0])}}


@piece("shelf")
def shelf():
    # .80 wide, 1.60 high, .30 deep
    side = grp("side", [bx("board", .37, .40, 0, 1.60, -.15, .15, OAK, round=.06),
                        cyl("arch", [.385, 0, 0], .07, .1, DARK, axis="x", mode="sub")], mirror="x")
    boards = [bx(f"shelf{i}", -.375, .375, y, y+.028, -.145, .138, OAK3, round=.08) for i, y in enumerate((.09, .465, .84, 1.215))]
    top = [bx("top", -.375, .375, 1.555, 1.59, -.145, .146, OAK, round=.08), bx("kick", -.375, .375, .04, .095, .095, .12, OAK2)]
    back = [bx("back", -.375, .375, .08, 1.58, -.14, -.122, OAK2), grp("planks", [bx("g", -.0025, .0025, 0, 2, -.125, -.1, DARK)], mode="sub", repeat=lin(5, 1, 1, .125, 0, 0))]
    return "Shelf unit: two sides, four boards, plank back, empty", [layer("Wood", "lumber", [side, *boards, *top, grp("back", back)])]


@piece("dresser")
def dresser():
    # .90 wide, .82 high, .48 deep
    carcass = [bx("case", -.44, .44, .09, .785, -.21, .215, OAK, round=.01), bx("open", -.40, .40, .13, .755, -.19, .3, DARK, mode="sub"),
               grp("panel", [bx("p", .428, .5, .16, .72, -.15, .155, OAK, round=.01)], mode="sub", mirror="x")]
    frame = [bx("leg", .395, .45, 0, .785, .17, .228, OAK2, round=.1, mirror="x"), bx("leg_b", .395, .45, 0, .785, -.22, -.165, OAK2, round=.1, mirror="x"),
             bx("rail1", -.41, .41, .345, .365, -.19, .213, OAK), bx("rail2", -.41, .41, .555, .575, -.19, .213, OAK), bx("mid", -.011, .011, .57, .76, -.19, .213, OAK),
             bx("top", -.475, .475, .785, .815, -.235, .25, OAK3, round=.15)]
    layers, parts = [], {}
    for n, (x0, x1, y0, y1) in enumerate(((-.392, .392, .134, .342), (-.392, .392, .369, .552), (-.392, -.015, .579, .751), (.015, .392, .579, .751)), 1):
        dr = [grp("tray", [bx("tub", x0+.012, x1-.012, y0+.006, y1-.025, -.18, .212, OAK2), bx("in", x0+.028, x1-.028, y0+.022, 1, -.164, .196, OAK2, mode="sub")]),
              bx("front", x0, x1, y0, y1, .205, .232, OAK3, round=.1)]
        xs = [(x0+x1)/2] if x1-x0 < .5 else [-.22, .22]
        knobs = [g for i, x in enumerate(xs) for g in (rod(f"neck{i}", (x, (y0+y1)/2, .228), (x, (y0+y1)/2, .25), .009, BRASS), ball(f"knob{i}", [x, (y0+y1)/2, .253], [.036, .036, .024], BRASS))]
        layers += [layer(f"Wood_drawer_{n}", "lumber", dr), layer(f"Brass_drawer_{n}", "brass", knobs)]
        parts[f"drawer_{n}"] = part([f"Wood_drawer_{n}", f"Brass_drawer_{n}"], "slide", [(x0+x1)/2, (y0+y1)/2, .2], [0, 0, 1])
    return "Chest of drawers: two small over two wide, brass knobs", [layer("Wood", "lumber", [grp("carcass", carcass), *frame]), *layers], {"parts": parts, "setting": ["home"]}


@piece("stool")
def stool():
    # 62 cm high
    seat = lathe("seat", [0, 0, 0], [[.15, .565], [.17, .573], [.176, .595], [.17, .612], [.15, .62]], OAK3)
    top, bot = .10, .165
    legs = grp("legs", [flat("leg", beam("l", (bot+.0009, -.02, bot+.0009), (top, .575, top), .042, .042, OAK, round=.15))], mirror="xz")
    at = lambda y: bot-(bot-top)*y/.575
    apron = [bx("apron_x", -.1, .1, .525, .568, .09, .112, OAK2, mirror="z"), bx("apron_z", .09, .112, .525, .568, -.1, .1, OAK2, mirror="x")]
    rungs = [bx("rung_x", -at(.17), at(.17), .155, .185, at(.17)-.011, at(.17)+.011, OAK, round=.3, mirror="z"),
             bx("rung_z", at(.24)-.011, at(.24)+.011, .225, .255, -at(.24), at(.24), OAK, round=.3, mirror="x")]
    return "Stool: round turned seat, four splayed square legs, rungs", [layer("Wood", "lumber", [seat, legs, *apron, *rungs])]


@piece("bench")
def bench():
    # 1.5 m long, seat .45, back to .9
    seat = [bx(f"seat{i}", -.75, .75, .43, .462, z, z+.088, OAK3, round=.15) for i, z in enumerate((-.14, -.04, .06, .16))]
    end = [flat("front", beam("f", (.60, -.02, .245), (.60, .43, .17), .065, .065, OAK, round=.12)),
           flat("rear", beam("r", (.60, -.02, -.195), (.60, .43, -.135), .065, .065, OAK, round=.12)),
           beam("post", (.60, .41, -.135), (.60, .89, -.245), .065, .045, OAK, round=.12),
           bx("bearer", .575, .625, .385, .432, -.16, .24, OAK2, round=.1), bx("stretch", .58, .62, .17, .215, -.17, .21, OAK2, round=.1)]
    lean = -math.degrees(math.atan2(.11, .48))
    back = [box(f"back{i}", P(0, y, -.135-(y-.41)*.229+.030), P(1.46, .085, .024), OAK3, rotate=[round(lean, 3), 0, 0], round=.15) for i, y in enumerate((.60, .715, .83))]
    peg = [ball("peg", [.60, y, -.135-(y-.41)*.229+.043], [.022, .022, .012], OAK2, mirror="x") for y in (.60, .715, .83)]
    return "Slatted bench: four seat slats, three back slats, splayed end frames", [layer("Wood", "lumber", [*seat, grp("ends", end, mirror="x"), *back, *peg])]


@piece("cupboard")
def cupboard():
    # 1.0 wide, 1.8 high, .50 deep
    case = [bx("case", -.47, .47, .10, 1.73, -.23, .225, OAK, round=.008), bx("open", -.43, .43, .15, 1.68, -.21, .3, DARK, mode="sub"),
            grp("panel", [bx("p", .458, .52, .18, 1.65, -.17, .165, OAK)], mode="sub", mirror="x")]
    frame = [bx("leg", .425, .485, 0, 1.73, .185, .245, OAK2, round=.1, mirror="x"), bx("leg_b", .425, .485, 0, 1.73, -.24, -.18, OAK2, round=.1, mirror="x"),
             bx("shelf1", -.44, .44, .62, .645, -.21, .19, OAK2), bx("shelf2", -.44, .44, 1.15, 1.175, -.21, .19, OAK2),
             bx("apron", -.43, .43, .10, .152, .2, .238, OAK2), bx("frieze", -.43, .43, 1.678, 1.73, .2, .238, OAK2),
             bx("cornice", -.51, .51, 1.73, 1.765, -.255, .27, OAK3, round=.15), bx("cap", -.50, .50, 1.76, 1.79, -.248, .258, OAK)]
    layers, parts = [], {}
    for side, s in (("left", -1), ("right", 1)):
        xa, xb = sorted((s*.003, s*.427))
        door = [bx("leaf", xa, xb, .155, 1.675, .212, .247, OAK3, round=.05),
                grp("fields", [bx(f"f{i}", xa+.07, xb-.07, y0, y1, .232, .3, OAK2) for i, (y0, y1) in enumerate(((.23, .82), (.93, 1.60)))], mode="sub"),
                *[bx(f"raised{i}", xa+.095, xb-.095, y0+.025, y1-.025, .225, .242, OAK, round=.3) for i, (y0, y1) in enumerate(((.23, .82), (.93, 1.60)))]]
        knob = [rod("neck", (s*.038, .87, .24), (s*.038, .87, .266), .011, BRASS), ball("knob", [s*.038, .87, .272], .038, BRASS)]
        layers += [layer(f"Wood_door_{side}", "lumber", door), layer(f"Brass_door_{side}", "brass", knob)]
        parts[f"door_{side}"] = part([f"Wood_door_{side}", f"Brass_door_{side}"], "hinge", [s*.427, .9, .245], [0, s, 0])
    return "Cupboard: two panelled doors, cornice, feet, two shelves inside", [layer("Wood", "lumber", [grp("case", case), *frame]), *layers], {"parts": parts, "setting": ["home"]}


@piece("drawer")
def drawer():
    # .50 wide, .42 deep, .17 high
    tray = [bx("tub", -.22, .22, .006, .132, -.21, .19, OAK3, round=.015), bx("in", -.198, .198, .034, .4, -.19, .192, OAK, mode="sub"),
            grp("runner", [bx("g", .212, .25, .06, .076, -.3, .17, OAK2)], mode="sub", mirror="x")]
    front = [bx("front", -.25, .25, 0, .17, .182, .212, OAK, round=.06)]
    handle = [bent("bow", [(-.065, .09, .208), (-.065, .09, .24), (.065, .09, .24), (.065, .09, .208)], .0075, "#77736c", f=.02),
              cyl("rose", [.065, .09, .213], .016, .008, "#77736c", axis="z", mirror="x")]
    return "Single drawer: open box, wider front board, bow handle", [layer("Wood", "lumber", [grp("tray", tray), *front]), layer("Steel", "steel", handle)], {"mount": "surface"}


@piece("fan")
def fan():
    # desk fan 43 cm high, cage 34 cm
    G, L, B = "#b4b7b4", "#d3d5d1", "#c3cbce"
    cy = .265
    stand = [lathe("foot", [0, 0, 0], [[.11, 0], [.112, .018], [.10, .032], [.05, .042], [.028, .07]], G),
             lathe("neck", [0, 0, -.045], [[.032, .03], [.022, .09], [.024, .14]], G),
             rod("arm", (0, .13, -.045), (0, cy, -.085), .022, G, round_=1),
             cyl("motor", [0, cy, -.085], .052, .085, G, axis="z", round=.35), cyl("shaft", [0, cy, -.025], .01, .05, G, axis="z"),
             bx("switch", -.022, .022, .03, .046, .06, .09, DARK, round=.3)]
    cage = [torus("rim", [0, cy, 0], .166, .0095, L, axis="z"),
            torus("mid_f", [0, cy, .0395], .112, .0036, L, axis="z"), torus("mid_b", [0, cy, -.0475], .112, .0036, L, axis="z"),
            cyl("cap", [0, cy, .048], .040, .012, L, axis="z", round=.4), cyl("back_hub", [0, cy, -.052], .048, .012, L, axis="z")]
    for i in range(36):
        a = 10*i
        def p(r, z): return (r*cs(a), cy+r*sn(a), z)
        for j, path in enumerate((((.034, .047), (.112, .039), (.150, .028), (.165, .006)), ((.042, -.052), (.112, -.048), (.150, -.035), (.165, -.006)))):
            if j and i == 27: continue  # hidden in the arm
            cage += [rod(f"w{j}_{i}_{k}", p(*u), p(*v), .0032, L, round_=1) for k, (u, v) in enumerate(zip(path, path[1:]))]
    blades = [grp(f"blade{i}", [ball("leaf", [.012, .074, 0], [.092, .13, .007], B, rotate=[0, 27, -8])], at=[0, cy, 0], rotate=[0, 0, 120*i]) for i in range(3)]
    blades.append(cyl("hub", [0, cy, 0], .030, .034, B, axis="z", round=.2))
    return "Desk fan: weighted foot, motor, round wire cage, three blades", [layer("Plastic", "plastic", stand), layer("Steel", "steel", cage, finish="painted"), layer("Plastic_blades", "plastic", blades)], {"mount": "surface", "parts": {"blades": part(["Plastic_blades"], "spin", [0, cy, 0], [0, 0, 1])}}


def fold(n, y0, y1, x0, x1, z0, z1, c, gap=.007, g=0.0):
    """One doubled layer of cloth: fat rounded bend at x0, two soft leaves running to x1. g swells it (for stripes)."""
    R, ym, zm = (y1-y0)/2, (y0+y1)/2, (z0+z1)/2
    return grp(n, [cyl("bend", [x0, ym, zm], R+g, z1-z0+2*g, c, axis="z", round=.45),
                   bx("low", x0, x1+g, y0, ym+.001, z0-g, z1+g, c, round=.85, blend=.006),
                   bx("high", x0, x1-.014+g, ym-.001, y1+g, z0+.006-g, z1-.006+g, c, round=.85, blend=.006),
                   ball("puff", [(x0+x1)/2, y1-.012+g, zm], [(x1-x0)*.9, .03, (z1-z0)*.86], c, blend=.02),
                   bx("crease", x0, x1+.1, ym-gap/2, ym+gap/2, z0-.1, z1+.1, c, mode="sub"),
                   cyl("eye", [x0, ym, 0], gap*.75, 1, c, axis="z", mode="sub")])


@piece("blanket")
def blanket():
    # folded, .52 x .43 x .19
    A, B, C = "#b3a392", "#cabdac", "#dcd3c3"
    up_ = (.097, .198, -.18, .215, -.192, .187)
    folds = [fold("lower", 0, .105, -.19, .22, -.202, .20, A, gap=.01), fold("upper", *up_, A, gap=.01)]
    stripes = [grp(f"stripe{i}", [fold("s", *up_, c, gap=.01, g=.0016), bx("keep", a, b, 0, .3, -.3, .3, c, mode="intersect")]) for i, (a, b, c) in enumerate(((-.125, -.055, B), (-.025, .075, C)))]
    stripes += [grp("low_stripe", [fold("s", 0, .105, -.19, .22, -.202, .20, B, gap=.01, g=.0016), bx("keep", -.125, -.055, 0, .3, -.3, .3, B, mode="intersect")])]
    flap = [bx("flap", .0, .215, .186, .226, -.195, .085, B, round=.8), bx("flap_band", .055, .115, .1885, .2275, -.1965, .0865, C, round=.8)]
    fringe = []
    for i in range(14):
        x = .014+i*.0142; w = .005*(-1)**i
        pts = [(x, .208, .075), (x+w/2, .207, .102), (x+w, .186, .128)]
        fringe += [rod(f"t{i}_{j}", p, q, .0058, C if i % 3 else B, round_=1) for j, (p, q) in enumerate(zip(pts, pts[1:]))]
    return "Folded wool blanket: two thick doubled folds with stripes, turned-back end with fringe", [layer("Wool", "wool", [grp("folded", [*folds, *stripes], rotate=[0, 180, 0]), *flap, *fringe])], {"mount": "surface", "setting": ["home"]}


@piece("bed_sheet")
def bed_sheet():
    # folded, .52 x .43 x .12
    W, W2 = "#f2f1ec", "#e6e6e2"
    folds = [fold("lower", 0, .064, -.21, .23, -.20, .20, W, gap=.006), fold("upper", .058, .122, -.198, .218, -.192, .19, W, gap=.006)]
    turn = grp("turned", [poly("tri", [(-.205, -.02), (.06, .19), (-.205, .19)], .0, .014, W2, rotate=[-90, 0, 0])], at=[0, .1235, 0], blend=.004)
    roll = rod("roll", (-.198, .132, .014), (.054, .132, -.186), .0085, W, round_=1)
    return "Folded white sheet: two thick doubled folds, one corner turned back", [layer("Cotton", "cotton", [grp("folded", folds, rotate=[0, 180, 0]), turn, roll])], {"mount": "surface", "setting": ["home"]}


@piece("lock")
def lock():
    # 5.4 cm wide, 8.4 cm high
    G, S_ = "#c9a552", "#c3c6c8"
    body = [bx("body", -.027, .027, 0, .045, -.011, .011, G, round=.18),
            cyl("eye", [0, .024, .011], .0056, .012, DARK, axis="z", mode="sub"), bx("slot", -.0027, .0027, .009, .023, .005, .02, DARK, mode="sub")]
    face = [cyl("well", [0, .024, .0035], .007, .003, DARK, axis="z"), bx("wslot", -.0036, .0036, .008, .024, .002, .005, DARK)]
    arc = [(-.017, .038, 0)]+[(-.017*cs(t), .062+.017*sn(t), 0) for t in range(0, 181, 10)]+[(.017, .038, 0)]
    shackle = [rod(f"s{i}", p, q, .0056, S_, round_=1) for i, (p, q) in enumerate(zip(arc, arc[1:]))]
    collar = [cyl("collar", [.017, .0452, 0], .0072, .002, "#a8873f", mirror="x")]
    return "Brass padlock, steel shackle, keyhole", [layer("Brass", "brass", [grp("body", body), *face, *collar]), layer("Steel", "steel", shackle)], {"mount": "surface"}


@piece("bell")
def bell():
    # hand bell 26 cm high, mouth 14 cm
    G, W = "#cda75a", "#8a4f2a"
    cup = grp("cup", [lathe("out", [0, 0, 0], [[.070, 0], [.071, .006], [.066, .014], [.058, .03], [.051, .05], [.046, .07], [.041, .088], [.030, .102], [.014, .110]], G),
                      lathe("in", [0, 0, 0], [[.063, -.01], [.062, .006], [.051, .03], [.044, .05], [.039, .07], [.033, .086], [.022, .095], [.006, .100]], G, mode="sub")])
    fit = [torus("lip", [0, .0068, 0], .0662, .0062, G), torus("line", [0, .029, 0], .0578, .0025, G),
           lathe("ferrule", [0, 0, 0], [[.015, .106], [.020, .112], [.014, .118], [.018, .126], [.017, .134]], G),
           rod("stem", (0, .10, 0), (0, .03, 0), .004, G), ball("clapper", [0, .028, 0], .026, "#8c7443"),
           ball("finial", [0, .258, 0], .019, G), cyl("fneck", [0, .248, 0], .006, .012, G)]
    handle = lathe("handle", [0, 0, 0], [[.013, .132], [.016, .14], [.0135, .155], [.0175, .19], [.0185, .215], [.015, .236], [.009, .245]], W)
    return "Hand bell: hollow brass cup, clapper, turned wooden handle, finial", [layer("Brass", "brass", [cup, *fit]), layer("Wood", "lumber", [handle], rough=.35, finish="varnished")], {"mount": "surface"}


@piece("doormat")
def doormat():
    # .75 x .45, 2.2 cm
    A, B = "#bd8d55", "#8f6538"
    base = [bx("backing", -.372, .372, 0, .008, -.222, .222, "#55463a", round=.5)]
    mat = [bx("pad", -.375, .375, .004, .022, -.225, .225, A, round=.6),
           grp("stripe", [bx("o", -.335, .335, .015, .0225, -.185, .185, B), bx("i", -.305, .305, 0, .1, -.155, .155, B, mode="sub")])]
    return "Coir doormat: soft pad, dark border stripe, backing", [layer("Rubber", "rubber", base), layer("Straw", "straw", mat)], {"mount": "ground", "setting": ["home"]}


@piece("umbrella_stand")
def umbrella_stand():
    # 25 cm across, 55 cm high
    S_, T = "#b9bcbd", "#8f9294"
    tube = shell("tube", [[.12, 0], [.12, .55]], .008, S_, floor=.03, inside="#6d7072")
    slot = grp("slot", [bx("mid", -.045, .045, .405, .49, .05, .2, DARK), cyl("end", [.045, .4475, .125], .0425, .15, DARK, axis="z", mirror="x")], mode="sub")
    rims = [torus("top", [0, .548, 0], .118, .0065, S_), torus("base", [0, .012, 0], .121, .0065, T), torus("seam", [0, .07, 0], .1192, .0028, T)]
    cross = [rod("bar_x", (-.115, .53, 0), (.115, .53, 0), .006, S_), rod("bar_z", (0, .53, -.115), (0, .53, .115), .006, S_)]
    return "Steel umbrella stand: open tube with a window, rolled rim", [layer("Steel", "stainless_steel", [grp("tube", [tube, slot]), *rims, *cross], finish="polished")]


run(__file__)
