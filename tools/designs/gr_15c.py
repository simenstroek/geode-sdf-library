"""Grow sheet 15, rows 5 and 6: machines and kitchen cutlery."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KITCHEN = {"mount": "surface", "setting": ["kitchen"]}
INOX, INOX2, BLACK = "#c9cdd1", "#a4a9ae", "#35322f"

def rep(n, x, y, z):
    """n copies, spaced (x, y, z), centred on the shape."""
    return lin(*[n if q else 1 for q in (x, y, z)], x, y, z)

def flat(n, pts, y0, y1, c, soft=0, **k):
    """Plate lying on the table: corners (x, z) counter-clockwise in (x, z) numbers, from height y0 to y1."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
    return poly(n, pts, -y1, -y0, c, soft, rotate=[90, 0, 0], **k)


@piece("wind_turbine")
def wind_turbine():
    # hub 80 m up, rotor 92 m across (life size); nothing thinner than 1.3 m
    W, W2 = "#e6e8ea", "#c6cace"
    tower = [lathe("foot", [0, 0, 0], [[4.6, 0], [4.6, 1.2], [3.6, 2.0]], W2),
             lathe("tower", [0, 0, 0], [[2.9, 1.5], [2.45, 30], [1.75, 79]], W),
             ring("joint1", 26, 26.5, 2.62, 2.2, W2), ring("joint2", 52, 52.5, 2.27, 1.8, W2),
             bx("door", -.9, .9, 2.0, 5.2, 2.5, 3.0, "#8d949b", round=.25)]
    nac = [box("nacelle", [0, 80.6, -1.8], [5.0, 4.6, 10.5], W, round=.55, blend=.3), cyl("yaw", [0, 78.6, 0], 2.0, 1.2, W2), cyl("neck", [0, 80.5, 3.6], 1.7, 1.0, W2, axis="z")]
    hub = [lathe("spinner", [0, 80.5, 4.0], [[2.1, 0], [2.15, 1.6], [1.5, 3.2], [.15, 4.2]], W, axis="z")]
    for i, a in enumerate((0, 120, 240)):
        hub.append(grp(f"blade{i}", [cyl("root", [0, 3.0, 0], 1.05, 4.0, W),
                   poly("foil", [(-1.3, 3.5), (1.1, 3.5), (3.3, 12), (.45, 46), (-.55, 46), (-1.3, 12)], -.7, .7, W, soft=.6)], at=[0, 80.5, 5.4], rotate=[0, 0, a]))
    return "Wind turbine: tapering tower with a door, nacelle and three-bladed rotor", [layer("Steel", "steel", tower + nac, hollow=True, finish="painted"), layer("Plastic_rotor", "plastic", hub, hollow=True)], {
        "parts": {"rotor": part(["Plastic_rotor"], "spin", [0, 80.5, 5.4], [0, 0, 1])}}


@piece("power_transformer")
def power_transformer():
    # oil transformer 1.8 m long, 1.2 m deep, 2.0 m high with bushings
    G, G2, G3, P1, B = "#a3abb0", "#858d93", "#c2c7ca", "#6e3b2b", "#b9a06a"
    skids = [bx("skid", .48, .62, 0, .14, -.62, .62, G2, round=.1, mirror="x"), bx("tie", -.6, .6, .06, .14, -.3, -.22, G2, mirror="z")]
    tank = [bx("tank", -.70, .70, .14, 1.36, -.40, .40, G, round=.04), bx("lid", -.79, .79, 1.34, 1.40, -.49, .49, G3, round=.15)]
    fins = [bx("fin_front", -.411, -.381, .26, 1.27, .39, .60, G, round=.3, repeat=rep(7, .083, 0, 0), mirror="z"),
            bx("fin_front2", .379, .409, .26, 1.27, .39, .60, G, round=.3, repeat=rep(7, .083, 0, 0), mirror="z"),
            bx("fin_side", .69, .90, .26, 1.27, -.016, .014, G, round=.3, repeat=rep(9, 0, 0, .081), mirror="x"),
            bx("manifold", -.66, -.13, 1.16, 1.22, .38, .47, G2, mirror="xz"), bx("manifold_s", .68, .77, 1.16, 1.22, -.34, .34, G2, mirror="x"),
            bx("plate", -.10, .10, .85, 1.05, .39, .42, G3, round=.1)]
    bolts = [cyl("bolt", [0, 1.41, -.42], .02, .045, G2, repeat=rep(9, .18, 0, 0)), cyl("bolt_f", [0, 1.41, .42], .02, .045, G2, repeat=rep(9, .18, 0, 0))]
    bush, caps = [], []
    for i, (x, z, h) in enumerate([(-.48, -.22, .46), (0, -.22, .52), (.48, -.22, .46), (-.30, .20, .38), (.10, .20, .38), (.50, .20, .34)]):
        n = min(4, int((h - .08) / .07))
        prof = [[.05, 0]]
        for k in range(n):
            y = .04 + k*((h-.09)/n); prof += [[.052, y], [.095, y+.018], [.095, y+.032], [.052, y+.055]]
        prof += [[.045, h-.02], [.035, h]]
        bush.append(lathe(f"bushing{i}", [x, 1.43, z], prof, P1))
        caps += [cyl(f"flange{i}", [x, 1.42, z], .085, .05, G2, round=.2), cyl(f"cap{i}", [x, 1.43+h+.015, z], .045, .05, B, round=.3), cyl(f"stud{i}", [x, 1.43+h+.065, z], .018, .07, B)]
    return "Power transformer: tank with cooling fins, bolted lid, six ribbed bushings on skids", [layer("Steel", "steel", skids + tank + fins + bolts + caps[0::3], hollow=True, finish="painted"),
        layer("Porcelain", "porcelain", bush, rough=.3), layer("Brass", "brass", [c for i, c in enumerate(caps) if i % 3])]


@piece("fuse_box")
def fuse_box():
    # breaker panel 36 x 58 x 11 cm on a wall, door swung open to the right
    G, G2, IN, K, K2 = "#b4b9bd", "#979da2", "#c6cacd", "#2f3133", "#565a5e"
    case = grp("case", [bx("shell", -.18, .18, 0, .58, 0, .11, G, round=.04), bx("cavity", -.162, .162, .018, .562, .014, .14, IN, mode="sub"),
                        torus("knock1", [-.181, .47, .055], .030, .004, G2, axis="x", mode="sub"), torus("knock2", [-.181, .11, .055], .030, .004, G2, axis="x", mode="sub"),
                        torus("knock3", [.181, .47, .055], .030, .004, G2, axis="x", mode="sub"), torus("knock4", [.181, .11, .055], .030, .004, G2, axis="x", mode="sub")])
    front = grp("deadfront", [bx("plate", -.165, .165, .016, .564, .012, .062, IN), bx("window", -.098, .098, .09, .42, .045, .09, G2, mode="sub"),
                              bx("mainwin", -.045, .045, .455, .515, .05, .09, G2, mode="sub")])
    frame = [bx("lip_v", .118, .128, .05, .535, .060, .067, G, mirror="x"), bx("lip_h", -.128, .128, .050, .060, .060, .067, G), bx("lip_h2", -.128, .128, .525, .535, .060, .067, G),
             cyl("screw", [.145, .545, .064], .007, .008, G2, axis="z", mirror="x"), cyl("screw_b", [.145, .035, .064], .007, .008, G2, axis="z", mirror="x")]
    br = [bx("back", -.098, .098, .09, .42, .013, .047, K2),
          bx("breaker", .008, .092, .2465, .2705, .04, .066, K, round=.12, repeat=rep(12, 0, .027, 0), mirror="x"),
          bx("toggle", .030, .052, .2535, .2645, .063, .078, K2, round=.25, repeat=rep(12, 0, .027, 0), mirror="x"),
          bx("main", -.042, .042, .46, .51, .045, .070, K, round=.1), bx("main_toggle", -.012, .012, .47, .50, .066, .082, "#a8392f", round=.3)]
    door = [grp("door", [bx("panel", -.344, 0, .006, .574, 0, .014, G, round=.15), bx("press", -.31, -.034, .045, .535, -.004, .004, G2, mode="sub"),
                         bx("sheet", -.27, -.09, .12, .45, .000, .006, "#efece2"),
                         bx("latch", -.335, -.305, .27, .33, -.012, .004, G2, round=.25)], at=[.176, 0, .112], rotate=[0, 162, 0])]
    hinge = [cyl("knuckle", [.178, .11, .112], .008, .08, G2), cyl("knuckle2", [.178, .47, .112], .008, .08, G2)]
    return "Breaker box with its door open: two rows of switches behind a cover plate and a main switch", [
        layer("Steel", "steel", [case, front] + frame + hinge, hollow=True, finish="painted"), layer("Plastic", "plastic", br),
        layer("Steel_door", "steel", door, finish="painted", hollow=True)], {"mount": "wall", "setting": ["factory"],
        "parts": {"door": part(["Steel_door"], "hinge", [.176, .29, .112], [0, 1, 0])}}


@piece("control_panel")
def control_panel():
    # wall cabinet 60 x 78 x 25 cm, its door carries the meters, knobs and the stop button
    G, G2, G3, K, W = "#c9ccc6", "#a2a6a1", "#878b87", "#2e3032", "#eeeee8"
    case = [grp("case", [bx("shell", -.30, .30, 0, .78, 0, .225, G, round=.04), bx("cavity", -.28, .28, .02, .76, .02, .30, G2, mode="sub")])]
    louv = [bx("louvre", .295, .312, .17, .185, .05, .17, G3, round=.4, repeat=rep(6, 0, .032, 0)),
            torus("gland", [.301, .62, .11], .042, .006, G2, axis="x")]
    door = [bx("door", -.29, .29, .01, .77, .222, .25, G, round=.12),
            cyl("hinge", [-.292, .17, .235], .011, .09, G3), cyl("hinge2", [-.292, .61, .235], .011, .09, G3),
            bx("latch", .245, .272, .10, .16, .245, .262, G3, round=.3), bx("latch2", .245, .272, .62, .68, .245, .262, G3, round=.3)]
    f = .25
    glass, black, white, green, red, yellow = [], [], [], [], [], []
    for i, (x, y, w, h) in enumerate([(-.10, .63, .15, .14), (.13, .66, .13, .10)]):
        black.append(grp(f"meter{i}", [bx("frame", x-w/2, x+w/2, y-h/2, y+h/2, f-.004, f+.018, K, round=.1), bx("well", x-w/2+.015, x+w/2-.015, y-h/2+.015, y+h/2-.015, f+.009, f+.05, K, mode="sub")]))
        glass.append(bx(f"face{i}", x-w/2+.014, x+w/2-.014, y-h/2+.014, y+h/2-.014, f+.004, f+.012, "#dfe4da" if i == 0 else "#6d8a80"))
    black.append(rod("needle", [-.10, .595, f+.014], [-.07, .65, f+.014], .004, "#8a2f28"))
    for r, y in enumerate((.48, .39, .30)):
        for c, x in enumerate((-.15, -.075, 0, .075, .15)):
            white.append(bx(f"label{r}{c}", x-.024, x+.024, y+.030, y+.046, f-.002, f+.004, W, round=.2))
            col, lst = ("#2f9457", green) if (r, c) in ((0, 3), (0, 4)) else (("#c23a2e", red) if (r, c) == (2, 4) else (K, black))
            white.append(cyl(f"collar{r}{c}", [x, y, f+.004], .024, .012, W if lst is black else G3, axis="z", round=.2))
            lst.append(cyl(f"knob{r}{c}", [x, y, f+.020], .017, .028, col, axis="z", round=.35))
    yellow.append(cyl("estop_disc", [0, .14, f+.005], .058, .012, "#e0b52c", axis="z", round=.2))
    red += [cyl("estop_stem", [0, .14, f+.022], .022, .030, "#c23a2e", axis="z"), lathe("estop", [0, .14, f+.030], [[.038, 0], [.042, .012], [.034, .026], [.012, .032]], "#c23a2e", axis="z")]
    return "Electrical control cabinet: two meters, rows of knobs and lamps, red stop button, vents on the side", [
        layer("Steel", "steel", case + louv, hollow=True, finish="painted"),
        layer("Steel_door", "steel", door, finish="painted", hollow=True), layer("Plastic_door", "plastic", black + white + yellow),
        layer("Plastic_lamp", "plastic", green + red, rough=.2), layer("Glass_door", "clear_glass", glass, rough=.2)], {"mount": "wall", "setting": ["factory"],
        "parts": {"door": part(["Steel_door", "Plastic_door", "Plastic_lamp", "Glass_door"], "hinge", [-.292, .39, .235], [0, 1, 0])}}


@piece("vending_machine")
def vending_machine():
    # snack machine 1.02 x 1.83 x 0.84 m, empty, no brands
    D, D2, S1, S2, K = "#4b4f56", "#686d74", "#b9bec3", "#8e9398", "#232528"
    body = [grp("cab", [bx("shell", -.51, .51, .09, 1.83, -.42, .38, D, round=.04), bx("cavity", -.45, .19, .66, 1.72, -.36, .5, "#8d939a", mode="sub"),
                        bx("bin", -.36, .10, .27, .48, .14, .5, K, mode="sub")]),
            cyl("foot", [-.45, .05, .30], .045, .10, K, mirror="x"), cyl("foot_b", [-.45, .05, -.34], .045, .10, K, mirror="x")]
    shelves = []
    for i in range(5):
        y = .72 + i*.205
        shelves += [bx(f"shelf{i}", -.46, .20, y, y+.022, -.37, .30, S2), bx(f"rail{i}", -.46, .20, y-.012, y+.045, .295, .32, S1, round=.2),
                    bx(f"divider{i}", -.143, -.126, y+.01, y+.075, -.30, .30, S1, repeat=rep(4, .128, 0, 0))]
    frame = [grp("frame", [bx("out", -.47, .21, .63, 1.755, .375, .415, S1, round=.1), bx("in", -.43, .17, .67, 1.715, .3, .5, S1, mode="sub")])]
    col = [bx("column", .245, .485, .66, 1.74, .375, .40, S1, round=.15),
           bx("slot_rim", -.385, .125, .25, .50, .375, .395, S1, round=.15), bx("slot_hole", -.355, .095, .28, .47, .37, .42, K, mode="sub")]
    keys = [bx("screen", .28, .45, 1.46, 1.60, .395, .41, "#33566b", round=.1),
            bx("key", .347, .380, 1.19, 1.225, .395, .415, K, round=.25, repeat=rep(3, .055, 0, 0)),
            bx("key2", .347, .380, 1.25, 1.285, .395, .415, K, round=.25, repeat=rep(3, .055, 0, 0)),
            bx("key3", .347, .380, 1.31, 1.345, .395, .415, K, round=.25, repeat=rep(3, .055, 0, 0)),
            bx("notes", .29, .44, 1.04, 1.12, .395, .42, D2, round=.2), bx("notes_slit", .31, .42, 1.072, 1.088, .41, .43, K),
            bx("coin", .34, .39, .90, .98, .395, .415, D2, round=.3), bx("coin_slit", .360, .370, .915, .965, .41, .425, K),
            bx("cup", .30, .43, .73, .83, .395, .41, D2, round=.2), bx("cup_in", .32, .41, .75, .81, .40, .43, K, mode="sub")]
    flap = [bx("flap", -.35, .09, .285, .462, .372, .386, D2, round=.1), bx("lip", -.22, -.04, .30, .322, .382, .398, S2, round=.4)]
    return "Snack vending machine: empty shelves behind a framed door, keypad column, pick-up flap", [
        layer("Steel", "steel", body + shelves, hollow=True, finish="painted"), layer("Aluminium", "aluminium", col, hollow=True), layer("Plastic", "plastic", keys),
        layer("Aluminium_door", "aluminium", frame), layer("Steel_flap", "steel", flap, finish="painted", hollow=True)], {
        "setting": ["street"], "parts": {"door": part(["Aluminium_door"], "hinge", [-.47, 1.19, .40], [0, 1, 0]), "flap": part(["Steel_flap"], "hinge", [-.13, .46, .38], [1, 0, 0])}}


@piece("oil_pump")
def oil_pump():
    # pumpjack 9.6 m long, 8 m high; horsehead to -x, gearbox and counterweights to +x
    G, G2, G3, RU, RD = "#66737f", "#515c66", "#8c969e", "#8a5a3c", "#a63d2f"
    PX, PY = -.6, 6.1   # walking beam pivot
    skid = [bx("pad", -2.6, 4.8, 0, .22, -1.15, 1.15, RU, round=.1), bx("rail", -2.6, 4.8, .2, .46, .72, .96, G2, mirror="z"),
            bx("cross", 1.0, 1.3, .2, .42, -.9, .9, G2, repeat=rep(5, 1.7, 0, 0)), bx("well_pad", -5.4, -3.8, 0, .2, -.8, .8, RU, round=.1),
            bx("tie", -4.0, -2.4, 0, .14, -.16, .16, G2)]
    legs = [rod("leg_a", [-2.1, .4, .85], [PX-.12, 5.7, .26], .13, G, mirror="z"), rod("leg_b", [.9, .4, .85], [PX+.12, 5.7, .26], .13, G, mirror="z"),
            rod("brace", [-1.55, 2.1, .65], [.4, 2.1, .65], .075, G, mirror="z"), rod("brace2", [-1.1, 3.8, .46], [-.1, 3.8, .46], .07, G, mirror="z"),
            rod("diag", [-1.55, 2.1, .65], [-.1, 3.8, .46], .06, G, mirror="z"), rod("cross1", [-1.55, 2.1, -.65], [-1.55, 2.1, .65], .07, G), rod("cross2", [-1.1, 3.8, -.46], [-1.1, 3.8, .46], .07, G),
            bx("saddle", PX-.38, PX+.38, 5.6, 5.9, -.42, .42, G2, round=.15)]
    ladder = [rod("stile", [-2.55, .4, .30], [-1.15, 5.7, .30], .07, G3, mirror="z")]
    for i in range(10):
        t = (i+1)/11; x = -2.55 + 1.4*t; y = .4 + 5.3*t
        ladder.append(rod(f"rung{i}", [x, y, -.30], [x, y, .30], .055, G3))
    ladder += [rod("hold_lo", [-2.1, 2.1, .30], [-1.55, 2.1, .65], .055, G3, mirror="z"), rod("hold_hi", [-1.5, 4.4, .30], [-.95, 4.4, .42], .055, G3, mirror="z")]
    beam = [bx("web", -3.9, 2.7, PY-.22, PY+.22, -.11, .11, G), bx("flange", -3.9, 2.7, PY+.20, PY+.32, -.26, .26, G, round=.15), bx("flange2", -3.9, 2.7, PY-.32, PY-.20, -.26, .26, G, round=.15),
            cyl("bearing", [PX, PY-.22, 0], .26, .72, G2, axis="z"), cyl("equalizer", [2.45, PY-.25, 0], .17, 1.5, G2, axis="z")]
    R = 3.9
    head = grp("horsehead", [cyl("outer", [PX, PY, 0], R, .62, G2, axis="z"), cyl("inner", [PX, PY, 0], 2.85, 1.0, G2, axis="z", mode="sub", round=0),
                             poly("sector", [(PX, PY), (PX-5, PY+2.2), (PX-5, PY-2.1)], -.5, .5, G2, mode="intersect"),
                             cyl("hole1", [PX-3.35, PY+.72, 0], .25, 1.0, G2, axis="z", mode="sub", round=0), cyl("hole2", [PX-3.35, PY-.66, 0], .22, 1.0, G2, axis="z", mode="sub", round=0)])
    face = grp("facing", [cyl("outer", [PX, PY, 0], R+.07, .74, RU, axis="z"), cyl("inner", [PX, PY, 0], R-.08, 1.0, RU, axis="z", mode="sub", round=0),
                          poly("sector", [(PX, PY), (PX-5, PY+2.2), (PX-5, PY-2.1)], -.5, .5, RU, mode="intersect")])
    hx = PX - R - .10
    well = [rod("bridle", [hx, 6.1, .2], [hx, 3.9, .2], .055, G3, mirror="z"), bx("yoke", hx-.12, hx+.12, 3.75, 3.95, -.3, .3, RD, round=.2),
            rod("polished", [hx, 3.85, 0], [hx, .9, 0], .065, G3),
            cyl("flange_w", [hx, .26, 0], .36, .16, G2), cyl("casing", [hx, .65, 0], .2, .8, G), cyl("tee", [hx, .72, 0], .11, 1.0, G, axis="x"), cyl("stuffing", [hx, 1.1, 0], .12, .3, G2),
            torus("valve", [hx, .72, .62], .24, .055, RD, axis="z"), rod("spoke", [hx-.23, .72, .62], [hx+.23, .72, .62], .045, RD), rod("spoke2", [hx, .49, .62], [hx, .95, .62], .045, RD),
            rod("stem", [hx, .72, 0], [hx, .72, .64], .055, G3)]
    CX, CY = 2.15, 2.25
    gear = [bx("pedestal", 1.55, 2.75, .4, 1.6, -.55, .55, G, round=.1), bx("gearbox", 1.45, 2.85, 1.45, 2.75, -.48, .48, G, round=.35),
            bx("motor", 3.55, 4.55, .75, 1.5, -.45, .45, G3, round=.45), bx("motor_bed", 3.6, 4.5, .4, .8, -.5, .5, G2),
            cyl("pulley", [3.9, 1.15, .55], .28, .2, G2, axis="z"), cyl("sheave", [CX, CY, .56], .55, .18, G2, axis="z"),
            rod("belt", [CX, CY+.55, .58], [3.9, 1.43, .58], .06, "#2f3133"), rod("belt2", [CX, CY-.55, .58], [3.9, .87, .58], .06, "#2f3133")]
    crank = [cyl("shaft", [CX, CY, 0], .14, 1.7, G3, axis="z")]
    for s, z in (("f", .80), ("b", -.80)):
        crank += [grp(f"arm{s}", [bx("arm", -.22, 1.45, -.19, .19, -.09, .09, G2, round=.5), bx("weight", .55, 1.55, -.46, .46, -.13, .13, G2, round=.45)], at=[CX, CY, z], rotate=[0, 0, -38]),
                  cyl(f"pin{s}", [CX+.47, CY-.37, z*1.0], .11, .34, G3, axis="z")]
    pitman = [rod("pitman", [CX+.47, CY-.37, .72], [2.45, PY-.25, .66], .085, G, mirror="z")]
    return "Oil pumpjack: walking beam with a horsehead on an A-frame with a ladder, cranks with counterweights, motor and wellhead", [
        layer("Steel", "steel", skid + legs + ladder + well + gear, hollow=True, finish="painted"),
        layer("Steel_beam", "steel", beam + [head, face], hollow=True, finish="painted"),
        layer("Steel_crank", "steel", crank, finish="painted", hollow=True), layer("Steel_pitman", "steel", pitman, hollow=True, finish="painted")], {"setting": ["factory"],
        "parts": {"beam": part(["Steel_beam"], "hinge", [PX, PY-.22, 0], [0, 0, 1]), "crank": part(["Steel_crank"], "spin", [CX, CY, 0], [0, 0, 1])}}


@piece("steel_plate")
def steel_plate():
    # thick plate 1.0 x 0.6 m, 9 cm: 420 kg
    slab = [bx("slab", -.50, .50, 0, .09, -.30, .30, "#77716d", round=.06)]
    face = [bx("milled", -.485, .485, .08, .0915, -.285, .285, "#86848a", round=.02)]
    return "Thick steel plate with worn, rounded edges", [layer("Steel", "steel", slab + face, rough=.5)], {"is": "steel_plate"}


@piece("toxic_waste_barrel")
def toxic_waste_barrel():
    # 200 l drum: 59 cm across, 89 cm high; plain trefoil sign
    Y, Y2, RU, K = "#f4c52b", "#dcae22", "#8a5a28", "#232323"
    R = .288
    drum = [lathe("drum", [0, 0, 0], [[R, .012], [R, .878]], Y),
            torus("rib1", [0, .29, 0], R, .013, Y, blend=.006), torus("rib2", [0, .60, 0], R, .013, Y, blend=.006),
            cyl("top_cut", [0, .90, 0], R-.014, .07, Y2, mode="sub", round=0)]
    rims = [torus("chime_top", [0, .876, 0], R-.002, .012, RU), torus("chime_foot", [0, .014, 0], R-.002, .014, RU)]
    bungs = [cyl("bung", [.17, .871, .08], .038, .02, RU, round=.2), cyl("bung2", [-.18, .869, -.06], .026, .016, RU, round=.2)]
    def on_drum(n, shapes, out, c):
        return grp(n, [grp("flat", shapes), cyl("hug", [0, .45, 0], R+out, .8, c, mode="intersect", round=0), cyl("core", [0, .45, 0], R-.004, .9, c, mode="sub", round=0)])
    cy = .435
    def tri(n, r, c): return poly(n, [(r*cs(a), cy+r*sn(a)) for a in (-150, -30, 90)], 0, .4, c)
    def blade(n, a):
        p = lambda r, q: (r*cs(q), cy-.012+r*sn(q))
        return poly(n, [p(.026, a-30), p(.084, a-30), p(.092, a), p(.084, a+30), p(.026, a+30)], 0, .4, K)
    sign = [on_drum("border", [tri("t", .215, K)], .004, K), on_drum("field", [tri("t", .172, "#f4cf2d")], .0065, "#f4cf2d")]
    mark = [on_drum(f"leaf{i}", [blade("b", a)], .009, K) for i, a in enumerate((90, 210, 330))] + [on_drum("dot", [cyl("d", [0, cy-.012, .2], .017, .4, K, axis="z", round=0)], .009, K)]
    sign = [grp("sign_turn", sign[:1], rotate=[0, 28, 0]), *[grp(f"field_turn{i}", [q], rotate=[0, 28, 0]) for i, q in enumerate(sign[1:])]]
    mark = [grp("mark_turn", mark, rotate=[0, 28, 0])]
    return "Yellow drum with rolling ribs, rusty rims, two bungs and a trefoil warning sign", [
        layer("Steel", "steel", drum + sign[1:], hollow=True, finish="painted"), layer("Steel_rim", "steel", rims + bungs), layer("Plastic", "plastic", sign[:1] + mark, rough=.6)]


def black_grip(n, pts, x0, x1, c=BLACK):
    """Flat-sided riveted handle along x: spline [[x, y, z, r]], split by the steel tang."""
    g = fine(n, [spl("g", pts, c), bx("flat", x0, x1, 0, .018, -.035, .035, c, mode="intersect", blend=.004)], 10)
    return grp(n + "h", [g, bx("tang", x0, x1+.02, .0078, .0102, -.035, .035, c, mode="sub")])


@piece("chef_knife")
def chef_knife():
    # 34 cm, lying flat: tip to -x, edge to +z
    edge = [(-.17, -.004), (-.155, .006), (-.13, .016), (-.095, .025), (-.05, .031), (.0, .033), (.040, .033)]
    top = [(.040, -.017), (-.045, -.0175), (-.095, -.015), (-.135, -.011)]
    blade = flat("blade", edge + top, .007, .011, INOX)
    bevel = flat("bevel", [(-.155, .006), (-.13, .016), (-.095, .025), (-.05, .031), (.0, .033), (.035, .033), (.035, .022), (-.02, .022), (-.09, .016), (-.14, .007)], .0065, .0115, "#e2e5e8")
    bolster = fine("bolster", [spl("b", [[.036, .009, .006, .020], [.048, .009, -.002, .012], [.058, .009, -.003, .0115]], INOX2), bx("flat", .034, .06, .0005, .0175, -.03, .03, INOX2, mode="intersect", blend=.003)], 10)
    heel = flat("heel", [(.034, -.012), (.046, -.011), (.046, .016), (.034, .032)], .005, .013, INOX2)
    grip = black_grip("grip", [[.055, .009, -.003, .0125], [.095, .009, -.001, .0135], [.135, .009, -.003, .0130], [.165, .009, .003, .0165]], .054, .178)
    rivets = [cyl(f"rivet{i}", [x, .009, z], .005, .019, "#e2e5e8", round=.15) for i, (x, z) in enumerate([(.075, -.002), (.112, -.002), (.150, 0)])]
    tang = bx("core", .050, .172, .0075, .0105, -.008, .005, INOX2)
    return "Chef's knife: broad pointed blade, bolster and black handle with three rivets", [layer("Steel", "stainless_steel", [blade, bevel, bolster, heel, tang] + rivets), layer("Plastic", "plastic", [grip])], KITCHEN


@piece("butter_knife")
def butter_knife():
    # table knife 23 cm: blunt rounded blade, waisted neck, spoon-ended handle with a raised border
    blade = grp("blade", [flat("flat", [(-.098, -.011), (-.075, -.0125), (.0, -.0055), (.0, .0055), (-.02, .0135), (-.075, .0125), (-.098, .008)], .0025, .006, INOX),
                          cyl("tip", [-.095, .00425, -.0005], .0115, .0035, INOX, round=0)])
    def handle(n, pts, y, c, **k): return fine(n, [spl("g", [[x, y, 0, r] for x, r in pts], c), bx("flat", -.03, .15, .0008, .0095, -.03, .03, c, mode="intersect", blend=.003)], 10, **k) if k else fine(n, [spl("g", [[x, y, 0, r] for x, r in pts], c), bx("flat", -.03, .15, .0008, .0095, -.03, .03, c, mode="intersect", blend=.003)], 10)
    neck = handle("neck", [(-.008, .0058), (.025, .0052), (.055, .0062)], .0048, INOX)
    grip = handle("grip", [(.045, .0058), (.085, .0078), (.114, .0128)], .0048, INOX)
    body = grp("body", [neck, grip], blend=.004)
    groove = grp("groove", [bent("g", [(.040, .0097, -.0030), (.078, .0097, -.0046), (.106, .0097, -.0086), (.120, .0097, -.006), (.1235, .0097, 0), (.120, .0097, .006), (.106, .0097, .0086), (.078, .0097, .0046), (.040, .0097, .0030)], .0011, INOX2, f=.006)])
    return "Table knife: blunt rounded blade, slim neck and rounded handle with a rim", [layer("Steel", "stainless_steel", [blade, body, groove])], KITCHEN


@piece("steak_knife")
def steak_knife():
    # 24 cm, all steel: pointed serrated blade, contoured hollow handle
    pts = [(-.12, .010), (-.10, .0135), (-.06, .0135), (.012, .0125), (.012, -.0085), (-.055, -.0085), (-.095, -.003)]
    blade = grp("blade", [flat("flat", pts, .006, .009, INOX),
                          cyl("tooth", [-.0558, .0075, .0170], .0042, .02, INOX, mode="sub", round=0, repeat=rep(13, .0072, 0, 0))])
    collar = fine("collar", [spl("c", [[.006, .0085, .002, .0125], [.022, .0085, .001, .0085], [.036, .0085, .000, .0085]], INOX2), bx("flat", .004, .038, .001, .016, -.03, .03, INOX2, mode="intersect", blend=.003)], 10)
    grip = fine("grip", [spl("g", [[.030, .0085, 0, .0082], [.065, .0085, -.002, .0115], [.095, .0085, .000, .0088], [.116, .0085, .003, .0122]], INOX), bx("flat", .02, .14, 0, .017, -.03, .03, INOX, mode="intersect", blend=.004)], 10)
    return "Steak knife: serrated pointed blade and a shaped steel handle", [layer("Steel", "stainless_steel", [blade, collar, grip])], KITCHEN


@piece("bread_knife")
def bread_knife():
    # 36 cm: long straight blade with a rounded end and scalloped edge, black riveted handle
    blade = grp("blade", [grp("shape", [flat("flat", [(-.162, -.0125), (-.155, -.0135), (.05, -.0135), (.05, .019), (-.162, .019)], .007, .011, INOX),
                                        cyl("nose", [-.162, .009, .003], .016, .004, INOX, round=0)]),
                          cyl("scallop", [-.067, .009, .0240], .0085, .02, INOX, mode="sub", round=0, repeat=rep(16, .0128, 0, 0))])
    bolster = fine("bolster", [spl("b", [[.048, .009, .004, .0165], [.058, .009, -.001, .0115], [.068, .009, -.002, .0112]], INOX2), bx("flat", .046, .07, .0005, .0175, -.03, .03, INOX2, mode="intersect", blend=.003)], 10)
    grip = black_grip("grip", [[.066, .009, -.002, .012], [.105, .009, 0, .0132], [.14, .009, -.002, .0126], [.172, .009, .003, .016]], .064, .186)
    rivets = [cyl(f"rivet{i}", [x, .009, z], .0048, .019, "#e2e5e8", round=.15) for i, (x, z) in enumerate([(.085, -.001), (.120, -.001), (.155, .001)])]
    tang = bx("core", .060, .180, .0075, .0105, -.008, .005, INOX2)
    return "Bread knife: long saw-edged blade with a round end, black handle", [layer("Steel", "stainless_steel", [blade, bolster, tang] + rivets), layer("Plastic", "plastic", [grip])], KITCHEN


@piece("knife_block")
def knife_block():
    # slanted wooden block 13 cm wide, 22 cm high, knives' handles up toward the front
    WD, WD2 = "#c8965c", "#a9773f"
    prof = [(-.01, 0), (.095, 0), (.095, .095), (-.048, .195), (-.12, .17)]   # (z, y)
    block = [poly("body", prof, -.065, .065, WD, soft=.006, rotate=[0, -90, 0]),
             bx("front_board", -.052, .052, .012, .078, .092, .0975, "#d3a56c", round=.1)]
    u = (0, sn(55), cs(55))
    black, steel = [], []
    def on_face(x, t): return [x, .095 + t*.10, .095 - t*.143]   # t 0 front edge of the slanted face, 1 top
    def knife(n, x, t, L, w, h):
        p = on_face(x, t)
        at = lambda d: [p[0], p[1] + u[1]*d, p[2] + u[2]*d]
        steel.append(box(n+"neck", at(.004), [w*.62, h*.75, .024], INOX, rotate=[-55, 0, 0], round=.2))
        black.append(box(n+"grip", at(.012 + L/2), [w, h, L], BLACK, rotate=[-55, 0, 0], round=.85))
        steel.append(box(n+"cap", at(.012 + L), [w*.96, h*.96, .010], INOX, rotate=[-55, 0, 0], round=.6))
        for k, d in enumerate((.3, .72)):
            steel.append(cyl(f"{n}rivet{k}", at(.012 + L*d), .0038, w+.002, INOX, axis="x", round=.1))
    knife("a", -.036, .82, .12, .020, .030)
    knife("b", .004, .84, .13, .021, .032)
    knife("c", -.036, .48, .11, .019, .027)
    knife("d", .004, .50, .105, .019, .027)
    for i in range(5): knife(f"s{i}", -.044 + i*.022, .13, .075, .014, .021)
    p = on_face(.042, .66)
    steel.append(rod("shears_shank", [p[0], p[1]-.005, p[2]-.005], [p[0], p[1]+.042, p[2]+.030], .007, INOX))
    black.append(grp("shears_loop", [torus("loop", [0, 0, 0], .024, .0075, BLACK, axis="x")], at=[p[0], p[1]+.062, p[2]+.044]))
    return "Wooden knife block holding large knives, a row of steak knives and shears", [layer("Wood", "lumber", block), layer("Plastic", "plastic", black), layer("Steel", "stainless_steel", steel)], KITCHEN


@piece("chopsticks")
def chopsticks():
    # two wooden sticks 24 cm, tips to -x, lying together
    C, C2 = "#c99c66", "#8f6234"
    sticks, bands = [], []
    for i, (a, b) in enumerate([((-.12, .0045, -.0025), (.12, .0045, -.022)), ((-.12, .0045, .0025), (.12, .0045, .022))]):
        dx, dz = b[0]-a[0], b[2]-a[2]; yaw = -math.degrees(math.atan2(dz, dx)); L = math.hypot(dx, dz)
        sticks.append(grp(f"stick{i}", [lathe("body", [0, 0, 0], [[.0024, -L/2], [.0032, -L*.2], [.0045, L/2]], C, axis="x")], at=P((a[0]+b[0])/2, .0045, (a[2]+b[2])/2), rotate=[0, round(yaw, 3), 0]))
        for k, f in enumerate((.80, .84, .88)):
            r = .0046 if k else .0045
            bands.append(grp(f"band{i}{k}", [cyl("b", [0, 0, 0], r, .0035, C2, axis="x", round=.2)], at=P(a[0]+dx*f, .0045, a[2]+dz*f), rotate=[0, round(yaw, 3), 0]))
    return "Pair of wooden chopsticks with carved rings at the top", [layer("Bamboo", "bamboo", sticks), layer("Bamboo_band", "bamboo", bands)], {"mount": "surface", "setting": ["kitchen"]}


@piece("tongs")
def tongs():
    # kitchen tongs 30 cm, open, lying flat: paddles to -x, hinge ring to +x
    arms = {}
    for s, k in (("a", -1), ("b", 1)):
        bar = rod("bar", [.118, .009, k*.007], [-.055, .009, k*.050], .0048, INOX)
        strip = rod("strip", [.112, .009, k*.0085], [-.02, .009, k*.0415], .0058, INOX2)
        neck = rod("neck", [-.05, .009, k*.049], [-.095, .009, k*.050], .0045, INOX)
        pad = grp("pad", [ball("oval", [0, 0, 0], [.072, .016, .040], INOX),
                          bx("slice", -.05, .05, -.0028, .0028, -.03, .03, INOX, mode="intersect"),
                          cyl("wave", [-.0327, 0, -.011], .0055, .02, INOX, mode="sub", round=0, repeat=rep(3, -.0062, 0, .0085)),
                          cyl("wave2", [-.0265, 0, .0195], .0055, .02, INOX, mode="sub", round=0)], at=[-.114, .009, k*.050], rotate=[0, k*4, 0])
        arms[s] = [bar, strip, neck, pad]
    hinge = [cyl("pin", [.122, .009, 0], .011, .018, INOX2, round=.25), bx("yoke", .105, .128, .003, .015, -.012, .012, INOX2, round=.4), torus("ring", [.141, .009, 0], .013, .0028, INOX)]
    return "Kitchen tongs: two sprung steel arms with scalloped ends and a hanging ring", [layer("Steel", "stainless_steel", arms["a"] + hinge), layer("Steel_arm", "stainless_steel", arms["b"])], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"arm": part(["Steel_arm"], "hinge", [.122, .009, 0], [0, 1, 0])}}


@piece("peeler")
def peeler():
    # Y peeler 17 cm, lying flat: blade to -x, long loop handle to +x
    y = .0055
    loop = bent("loop", [(-.005, y, .0065), (.015, y, .017), (.078, y, .019), (.088, y, .009), (.088, y, -.009), (.078, y, -.019), (.015, y, -.017), (-.005, y, -.0065), (-.005, y, .0065)], .0048, INOX, f=.012, seg=4)
    neck = bx("neck", -.022, -.003, .001, .010, -.0095, .0095, INOX, round=.45)
    fork = [bent(f"prong{s}", [(-.014, y, k*.004), (-.028, y, k*.026), (-.045, y, k*.036), (-.075, y, k*.038)], .0048, INOX, f=.014) for s, k in (("a", -1), ("b", 1))]
    caps = [cyl("cap", [-.074, y, .040], .0062, .011, INOX2, axis="z", round=.3, mirror="z")]
    blade = grp("blade", [bx("plate", -.0755, -.0585, .0035, .0075, -.0385, .0385, "#dde1e4", round=.2),
                          bx("slot", -.0705, -.0645, -.01, .02, -.030, .030, "#dde1e4", mode="sub")])
    return "Swivel peeler: looped steel handle, two prongs and a slotted blade across them", [layer("Steel", "stainless_steel", [loop, neck] + fork + caps), layer("Steel_blade", "stainless_steel", [blade])], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"blade": part(["Steel_blade"], "hinge", [-.067, y, 0], [0, 0, 1])}}


run(__file__)
