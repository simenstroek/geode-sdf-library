"""Grow sheet 17, rows 7-8 (camp things, jewelry) and the repair of pit_bull. python tools/designs/gr_17d.py [id ...]"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from gr_07a import brilliant
from gr_16a import stand, done, A, B, T, M, eye, mouthline, patches
OUT.clear()

GOLD, GOLD2 = "#f2c65c", "#e3b148"
SILVER = "#c9ccd1"

def S_(brush, n, x0, x1, y0, y1, z0, z1, c, **k):
    return {"name": n, "brush": brush, "at": P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), "size": P(x1-x0, y1-y0, z1-z0), "color": c, "blend": k.pop("blend", 0), **k}

# ---------------------------------------------------------------- camp things
@piece("zip_line")
def zip_line():
    # cable 80 cm piece, trolley 16 cm, handle 40 cm
    ST, DK, RB = "#b9bec4", "#80868e", "#2b2c2e"
    cab = lambda x: .420-.11*x
    cable = [rod("cable", (-.40, cab(-.40), 0), (.40, cab(.40), 0), .0075, "#c4c9cf")]
    for i in range(30):
        x = -.385+i*.0265
        cable.append(rod(f"lay{i}", (x-.006, cab(x-.006)+.0035, .0035), (x+.008, cab(x+.008)-.0035, .0035), .0042, "#9aa0a7"))
    plates = []
    for s in (1, -1):
        z0, z1 = (.012, .022) if s > 0 else (-.022, -.012)
        plates.append(grp(f"cheek{s}", [S_("cylinder", "l", 0, .001, 0, .001, z0, z1, ST) if False else cyl("l", [-.038, .463, (z0+z1)/2], .046, z1-z0, ST, axis="z"),
                                       cyl("r", [.038, .457, (z0+z1)/2], .046, z1-z0, ST, axis="z"),
                                       poly("tail", [(-.018, .335), (.018, .335), (.078, .452), (-.078, .462)], z0, z1, ST),
                                       cyl("boss", [0, .343, (z0+z1)/2], .024, z1-z0, ST, axis="z"),
                                       cyl("eye", [0, .343, 0], .011, .1, ST, axis="z", mode="sub")]))
    bolts = [cyl(f"bolt{i}", [x, y, 0], .011, .056, DK, axis="z", round=.3) for i, (x, y) in enumerate(((-.038, .467), (.038, .459), (0, .400)))]
    wheels = [layer(f"Steel_wheel_{i+1}", "steel", [grp("w", [cyl("disc", [0, 0, 0], .036, .02, DK, axis="z"), torus("groove", [0, 0, 0], .036, .006, DK, axis="z", mode="sub")], at=[x, y, 0])])
              for i, (x, y) in enumerate(((-.038, cab(-.038)+.040), (.038, cab(.038)+.040)))]
    link = [bent("shackle", [(0, .352, 0), (.028, .325, 0), (.022, .215, 0), (0, .195, 0), (-.022, .215, 0), (-.028, .325, 0), (0, .352, 0)], .0075, ST, f=.02),
            torus("swivel", [0, .180, 0], .019, .0075, DK, axis="x"),
            bent("yoke", [(0, .165, 0), (.026, .12, 0), (.026, .045, 0)], .0075, ST, f=.02), bent("yoke2", [(0, .165, 0), (-.026, .12, 0), (-.026, .045, 0)], .0075, ST, f=.02)]
    bar = grp("bar", [cyl("core", [0, 0, 0], .013, .40, ST, axis="x"), cyl("clamp", [0, 0, 0], .022, .075, DK, axis="x", round=.2), cyl("end", [.198, 0, 0], .019, .012, ST, axis="x", mirror="x")], at=[0, .034, 0], rotate=[0, -30, 0])
    grips = grp("grips", [grp("g", [cyl("rubber", [.118, 0, 0], .024, .14, RB, axis="x", round=.25)]+[torus(f"rib{i}", [.065+i*.018, 0, 0], .024, .003, "#1d1e20", axis="x") for i in range(7)], mirror="x")], at=[0, .034, 0], rotate=[0, -30, 0])
    return "Zip line: steel cable with a two-wheel trolley, shackle, swivel and a handle bar with rubber grips", [layer("Steel", "steel", cable+plates+bolts+link+[bar]), *wheels, layer("Rubber", "rubber", [grips])], {
        "mount": "held", "setting": ["playground", "forest"], "parts": {f"wheel_{i+1}": part([f"Steel_wheel_{i+1}"], "spin", [x, cab(x)+.040, 0], [0, 0, 1]) for i, x in enumerate((-.038, .038))}}


@piece("horse_saddle")
def horse_saddle():
    # western saddle: 62 cm long, 72 cm from stirrup to horn; horn to -x, the side faces +z
    L1, L2, L3 = "#a65d31", "#b9713d", "#7d4423"
    def arch(n, ro, ri, outline, c, dip=True):
        cut = [ball("dip", [.045, .672, 0], [.34, .15, .7], c, mode="sub", blend=.02)] if dip else []
        return grp(n, [cyl("o", [0, .36, 0], ro, .80, c, axis="x", round=0), cyl("i", [0, .36, 0], ri, 1.2, c, axis="x", mode="sub", round=0),
                       bx("low", -1, 1, -1, .385, -1, 1, c, mode="sub"), *cut, grp("keep", outline, mode="intersect")])
    skirt = arch("skirt", .222, .180, [bx("k", -.17, .26, 0, 1, -1, 1, L1), cyl("r", [.235, .475, 0], .095, 1, L1, axis="z"), cyl("f", [-.155, .49, 0], .085, 1, L1, axis="z")], L1)
    seat = [ball("seat", [.050, .580, 0], [.36, .085, .235], L2), ball("dish", [.070, .650, 0], [.22, .075, .17], L2, mode="sub", blend=.02),
            spl("cantle", [[.205, .540, -.160, .028], [.262, .668, -.095, .032], [.278, .712, 0, .036], [.262, .668, .095, .032], [.205, .540, .160, .028]], L1, blend=.008),
            ball("back", [.205, .605, 0], [.175, .165, .245], L1, blend=.025), ball("swell", [-.135, .600, 0], [.140, .120, .210], L1, blend=.025),
            spl("fork", [[-.12, .515, -.155, .040], [-.155, .625, -.065, .055], [-.157, .632, .065, .055], [-.12, .515, .155, .040]], L1, blend=.012),
            grp("horn", [lathe("stem", [0, 0, 0], [[.044, 0], [.026, .040], [.024, .074]], L3), lathe("cap", [0, .074, 0], [[.023, 0], [.048, .010], [.046, .026], [.012, .036]], L3)], at=[-.175, .655, 0], rotate=[0, 0, 14])]
    def flap(n, c, z0, z1, pts, rounds):
        return grp(n, [poly("p", pts, z0, z1, c), *[cyl(f"r{i}", [x, y, (z0+z1)/2], r, z1-z0, c, axis="z", round=.2) for i, (x, y, r) in enumerate(rounds)]], mirror="z")
    side = [flap("jockey", L2, .208, .228, [(-.13, .47), (.12, .46), (.14, .53), (-.11, .555)], [(.115, .50, .045), (-.11, .51, .042)]),
            flap("fender", L1, .222, .240, [(-.095, .21), (.080, .21), (.035, .50), (-.065, .50)], [(-.045, .215, .052), (.030, .215, .052)]),
            bx("stirrup_strap", -.040, .025, .140, .20, .222, .240, L3, mirror="z", round=.15),
            bx("keeper", -.064, .030, .330, .362, .222, .248, L3, mirror="z", round=.2),
            bx("billet", .130, .165, .20, .47, .205, .220, L3, mirror="z", round=.3), bx("latigo", -.170, -.140, .26, .47, .205, .220, L3, mirror="z", round=.3),
            torus("ring", [-.155, .252, .213], .024, .0068, L3, axis="z", mirror="z"), bx("tie", .215, .232, .30, .44, .205, .218, L3, mirror="z", round=.3)]
    irons = [grp(f"stirrup{s}", [bent("loop", [(-.082, .030, 0), (-.052, .155, 0), (.038, .155, 0), (.068, .030, 0)], .013, "#c3c7cb", f=.03), bx("tread", -.098, .084, 0, .034, -.042, .042, "#a08b72", round=.4)], at=[0, 0, z])
             for s, z in ((1, .232), (-1, -.232))]
    conchos = [ball("c1", [-.085, .535, .226], [.040, .040, .018], "#e0e2e6", mirror="z"), ball("c2", [.19, .515, .222], [.040, .040, .018], "#e0e2e6", mirror="z")]
    pad = [arch("blanket", .190, .166, [bx("k", -.26, .345, 0, 1, -1, 1, "#d2a84a")], "#d2a84a", dip=False),
           arch("fold", .194, .184, [bx("k", -.232, -.208, 0, 1, -1, 1, "#8c5a2a"), bx("k2", .305, .328, 0, 1, -1, 1, "#8c5a2a")], "#8c5a2a", dip=False)]
    return "Western saddle: skirts, dished seat with a high cantle, swell and horn, wide fenders, iron stirrups and a saddle blanket", [
        layer("Leather", "leather", [skirt, *seat, *side]), layer("Steel", "steel", irons+conchos), layer("Wool", "wool", pad)], {"setting": ["farm"]}


@piece("horse_trailer")
def horse_trailer():
    # two-horse bumper-pull trailer: box 3.1 x 2.0 m, 2.65 m high, 4.3 m with the drawbar
    W, W2, BK, ST = "#e9ebee", "#cfd3d8", "#24262a", "#a8adb3"
    X = -.52
    def shape(n, g, y0, y1, c):
        return [bx(n+"back", -1.6, 1.02, y0, y1, -.95-g, .95+g, c, round=.04), S_("cylinder", n+"nose", .50-g, 1.50+g, y0, y1, -.95-g, .95+g, c)]
    wheels_at = [(-1.14, .34), (-.42, .34)]
    body = [*shape("b", 0, .56, 2.50, W), S_("cylinder", "roof", -1.55, 1.05, 2.38, 2.64, -.91, .91, W, rotate=None) if False else
            {"name": "roof", "brush": "cylinder", "at": [-.27, 2.47, 0], "size": [.30, 2.62, 1.82], "rotate": [0, 0, -90], "color": W, "blend": .02},
            S_("cylinder", "roofnose", .55, 1.45, 2.42, 2.60, -.90, .90, W, blend=.03),
            grp("win", [bx("w1", -1.28, -.88, 1.72, 2.18, .91, 1.1, BK, round=.15), bx("w2", -.66, -.26, 1.72, 2.18, .91, 1.1, BK, round=.15), bx("w3", .35, .66, 1.68, 2.18, .91, 1.1, BK, round=.15)], mode="sub", mirror="z"),
            grp("door", [bx("o", .14, .86, .68, 2.34, .90, 1.05, W2), bx("i", .165, .835, .705, 2.315, .8, 1.2, W2, mode="sub")], mode="sub"),
            bx("rear_gap", -1.7, -1.585, .62, 2.36, -.012, .012, W2, mode="sub"), bx("rear_line", -1.7, -1.585, 1.42, 1.445, -.86, .86, W2, mode="sub")]
    body += [cyl(f"well{i}", [x, y, 0], .41, 2.5, W2, axis="z", mode="sub", round=0) for i, (x, y) in enumerate(wheels_at)]
    body += [bx("inner", -1.54, .98, .62, 2.42, -.89, .89, W2, mode="sub")]
    trim = [bx("stripe", -1.50, .10, 1.45, 1.50, .945, .958, BK, mirror="z"), bx("stripe2", -1.50, -.05, 1.37, 1.40, .945, .958, BK, mirror="z"),
            bx("handle", .20, .26, 1.45, 1.55, .945, .975, BK), bx("hinge", .83, .88, .95, 1.05, .945, .972, ST), bx("hinge2", .83, .88, 2.0, 2.10, .945, .972, ST),
            bx("bar", -1.66, -1.61, .7, 2.3, .09, .13, ST, mirror="z"), bx("lamp", -1.615, -1.59, .66, .82, .75, .88, "#c0392b", mirror="z"),
            bx("marker", 1.0, 1.12, 2.36, 2.42, .93, .965, "#e8962a", mirror="z")]
    glass = [bx("g1", -1.29, -.87, 1.71, 2.19, .905, .925, "#33404a", mirror="z"), bx("g2", -.67, -.25, 1.71, 2.19, .905, .925, "#33404a", mirror="z"), bx("g3", .34, .67, 1.67, 2.19, .905, .925, "#33404a", mirror="z")]
    plate = grp("plate", [*shape("p", .014, .58, 1.06, ST), bx("front", .88, 2, 0, 2, -2, 2, ST, mode="intersect"), grp("in", shape("q", -.04, 0, 2, ST), mode="sub")])
    fender = grp("fender", [poly("f", [(-1.66, .56), (.10, .56), (-.08, .83), (-1.48, .83)], .90, 1.13, ST)]+[cyl(f"arch{i}", [x, y, 1.0], .39, .6, ST, axis="z", mode="sub", round=0) for i, (x, y) in enumerate(wheels_at)], mirror="z")
    frame = [bx("frame", -1.62, 1.25, .48, .575, -.72, .72, ST, round=.1),
             rod("tongue", (1.15, .52, .55), (2.45, .52, .03), .045, ST, mirror="z"), bx("coupler", 2.36, 2.66, .48, .58, -.07, .07, ST, round=.3),
             rod("jack", (2.12, .10, .0), (2.12, .86, .0), .032, ST), rod("jackarm", (2.12, .56, -.2), (2.12, .56, .2), .03, ST), bx("jackcap", 2.08, 2.16, .84, .90, -.04, .04, BK)]
    frame += [rod(f"axle{i}", (x, .34, -.92), (x, .34, .92), .045, BK) for i, (x, y) in enumerate(wheels_at)]
    frame += [bx(f"spring{i}", x-.06, x+.06, .34, .50, -.6, .6, BK) for i, (x, y) in enumerate(wheels_at)]
    frame.append(cyl("jwheel", [2.12, .09, 0], .09, .07, BK, axis="z", round=.3))
    layers = [layer("Aluminium", "aluminium", [grp("body", body, at=[X, 0, 0]), grp("trim", trim, at=[X, 0, 0])], rough=.4, metal=.35, hollow=True, finish="painted"),
              layer("Steel", "steel", [grp("chassis", [plate, fender, *frame], at=[X, 0, 0])]), layer("Glass", "clear_glass", [grp("glass", glass, at=[X, 0, 0])])]
    parts = {}; k = 0
    for x, y in wheels_at:
        for z in (1.0, -1.0):
            k += 1; s = 1 if z > 0 else -1
            layers.append(layer(f"Rubber_wheel_{k}", "rubber", [grp("tyre", [cyl("t", [0, 0, 0], .34, .22, "#242527", axis="z", round=.45), cyl("bore", [0, 0, 0], .20, .4, "#242527", axis="z", mode="sub", round=0)], at=[x+X, y, z])], hollow=True))
            layers.append(layer(f"Steel_wheel_{k}", "steel", [grp("rim", [cyl("r", [0, 0, 0], .205, .17, "#c3c7cc", axis="z", round=.1),
                                torus("dish", [0, 0, s*.09], .125, .03, "#c3c7cc", axis="z", mode="sub"), cyl("hub", [0, 0, s*.085], .06, .05, "#8a9096", axis="z", round=.4)], at=[x+X, y, z])]))
            parts[f"wheel_{k}"] = part([f"Rubber_wheel_{k}", f"Steel_wheel_{k}"], "spin", [x+X, y, z], [0, 0, 1])
    return "Two-horse trailer, empty: white body with a rounded nose, three windows, side door, rear doors, tandem wheels under a fender, drawbar with coupler and jack", layers, {"setting": ["farm", "road"], "parts": parts}


@piece("bird_feeder")
def bird_feeder():
    # hopper feeder 28 cm wide, 44 cm to the top of the hanging loop
    WD, W2, W3 = "#cf9a62", "#b98450", "#e0ae74"
    wood = [bx("floor", -.13, .13, 0, .024, -.11, .11, W2), bx("lipf", -.14, .14, 0, .055, .10, .122, WD, mirror="z", round=.15), bx("lips", .122, .144, 0, .055, -.11, .11, WD, mirror="x", round=.15),
            bx("post", .068, .09, .02, .285, .048, .070, WD, mirror="xz"), bx("railz", -.075, .075, .262, .282, .050, .068, WD, mirror="z"), bx("railx", .070, .088, .262, .282, -.05, .05, WD, mirror="x"),
            poly("gable", [(-.09, .278), (.09, .278), (0, .352)], .052, .068, W3, mirror="z")]
    a = math.degrees(math.atan2(.09, .135))
    for s in (1, -1):
        for j in range(3):
            d = .030+j*.053; x = s*d*cs(a); y = .375-d*sn(a)+.004*(j % 2)-.001*j
            wood.append(box(f"roof{s}{j}", [round(x, 4), round(y, 4), 0], [.062, .016, .215], (WD, W3, WD)[j], rotate=[0, 0, -s*a], round=.15))
    wood.append(bx("ridge", -.016, .016, .366, .392, -.112, .112, W2, round=.3))
    glass = [bx("pane", -.069, .069, .176, .264, .053, .058, "#cfe0e2", mirror="z"), bx("panes", .073, .078, .176, .264, -.05, .05, "#cfe0e2", mirror="x")]
    seed = [bx("fill", -.077, .077, .022, .180, -.060, .060, "#d9b876", round=.05), ball("heap", [0, .178, 0], [.135, .048, .100], "#d9b876", blend=.01),
            ball("spill", [0, .022, .078], [.14, .032, .045], "#c9a35c"), bx("cut", -1, 1, -1, .020, -1, 1, "#c9a35c", mode="sub")]
    loop = [torus("eye", [0, .398, 0], .011, .0042, "#8d9298", axis="z"), bent("strap", [(0, .406, 0), (.017, .425, 0), (.011, .475, 0), (-.011, .475, 0), (-.017, .425, 0), (0, .406, 0)], .0048, "#8d9298", f=.012)]
    return "Bird feeder: wooden tray and four posts round a seed hopper with glass panes, shingled gable roof and a hanging loop", [
        layer("Wood", "lumber", wood), layer("Glass", "clear_glass", glass, hollow=True), layer("Nut", "nut", seed), layer("Steel", "steel", loop)], {"mount": "ceiling", "setting": ["garden"]}


@piece("bear_box")
def bear_box():
    # steel food locker 1.15 x .70 x .92 m
    G, G2, G3, ST = "#56795f", "#486a53", "#658a6e", "#a3a9b0"
    body = [bx("case", -.54, .54, .12, .87, -.32, .31, G, round=.02), bx("cavity", -.50, .50, .17, .83, -.29, .4, G2, mode="sub"),
            bx("top", -.575, .575, .865, .915, -.345, .355, G3, round=.15), bx("leg", .475, .545, 0, .14, .235, .305, G2, mirror="x", round=.05), bx("legb", .475, .545, 0, .14, -.315, -.245, G2, mirror="x", round=.05),
            bx("foot", .463, .557, 0, .018, .223, .317, G2, mirror="x"), bx("footb", .463, .557, 0, .018, -.327, -.233, G2, mirror="x")]
    def door(s):
        x0, x1 = (-.497, -.004) if s < 0 else (.004, .497)
        return [grp("door", [bx("leaf", x0, x1, .173, .827, .285, .325, G, round=.05),
                             grp("panel", [bx("o", x0+.035, x1-.035, .208, .792, .315, .4, G2), bx("i", x0+.05, x1-.05, .223, .777, .2, .5, G2, mode="sub")], mode="sub")])]
    steel = [cyl("hinge", [.505, y, .325], .016, .09, ST, mirror="x") for y in (.27, .72)] + [bx("strap", .45, .505, .252, .288, .318, .334, ST, mirror="x"), bx("strap2", .45, .505, .702, .738, .318, .334, ST, mirror="x")]
    latch = lambda s: [bx("seat", s*.030-.02 if s > 0 else -.06, .06 if s > 0 else -.02, .44, .58, .318, .336, "#2a3a30", round=.2), bx("handle", s*.040-.009, s*.040+.009, .455, .565, .332, .360, ST, round=.4)]
    plate = [bx("plate", .09, .20, .66, .73, .318, .334, "#c6c9cc", round=.1), bx("slot", .11, .18, .685, .705, .328, .338, "#6a7076")]
    return "Bear box: green steel food locker on four legs with two hinged doors, latch handles and a plate", [
        layer("Steel", "steel", body, finish="painted", hollow=True), layer("Steel_door_1", "steel", door(-1)+latch(-1), finish="painted"), layer("Steel_door_2", "steel", door(1)+latch(1)+plate, finish="painted"),
        layer("Steel_hinge", "steel", steel)], {"setting": ["forest", "camp"], "parts": {"door_1": part(["Steel_door_1"], "hinge", [-.505, .5, .325], [0, 1, 0]), "door_2": part(["Steel_door_2"], "hinge", [.505, .5, .325], [0, 1, 0])}}


@piece("life_vest_child")
def life_vest_child():
    # child's foam vest 34 cm wide, 48 cm high, 17 cm deep
    O, O2, BK, LN = "#ff8a34", "#ff9c4a", "#23272e", "#2e3442"
    Y = .035
    torso = [bx("foam", -.162, .162, Y, Y+.37, -.082, .086, O, round=.22, blend=0),
             bx("core", -.130, .130, -.1, .6, -.048, .048, LN, mode="sub", round=.4, blend=.02),
             cyl("arm", [.165, Y+.315, 0], .092, .13, O, axis="x", mirror="x", mode="sub", round=.2),
             poly("neck", [(-.068, Y+.40), (0, Y+.215), (.068, Y+.40)], 0, .2, LN, mode="sub"),
             bx("zip", -.006, .006, -.1, Y+.25, .03, .2, LN, mode="sub"),
             grp("seam", [bx("l", -.2, .2, Y+.118, Y+.124, .070, .2, O, mirror=None)], mode="seam", blend=.006)]
    collar = [spl("collar", [[.058, Y+.285, .072, .030], [.100, Y+.375, .040, .042], [.085, Y+.405, -.055, .046], [0, Y+.415, -.078, .048]], O2, mirror="x", blend=.012),
              bx("zipline", -.006, .006, .0, Y+.21, .052, .062, BK)]
    def belt(n, y):
        return grp(n, [bx("o", -.170, .170, y, y+.026, -.090, .094, BK, round=.1), bx("i", -.154, .154, y-.1, y+.2, -.074, .078, BK, mode="sub", round=.2)])
    straps = [belt("b1", Y+.070), belt("b2", Y+.180), bx("leg", .045, .072, 0, Y+.02, .040, .056, BK), bx("leg2", -.072, -.045, 0, Y+.02, .040, .056, BK),
              bx("crotch", -.072, .072, 0, .018, .040, .056, BK), bx("tab", .070, .094, Y+.005, Y+.075, .080, .096, BK),
              bx("cross", .098, .112, Y+.06, Y+.11, .086, .096, BK, mirror="x")]
    buckles = [bx("bk1", -.036, .036, Y+.063, Y+.103, .088, .108, "#14161a", round=.25), bx("bk2", -.036, .036, Y+.173, Y+.213, .088, .108, "#14161a", round=.25),
               bx("slot1", -.004, .004, Y+.063, Y+.103, .104, .112, "#3a3f48"), bx("slot2", -.004, .004, Y+.173, Y+.213, .104, .112, "#3a3f48"), bx("clip", .068, .096, Y+.02, Y+.045, .088, .106, "#14161a", round=.3)]
    return "Child's life vest: orange foam vest with a thick head collar, front zip, two buckled belts and a crotch strap", [
        layer("Cloth", "cloth", torso+collar, hollow=True), layer("Cloth_strap", "cloth", straps), layer("Plastic", "plastic", buckles)], {"setting": ["harbour", "home"]}


@piece("snow_tube")
def snow_tube():
    # inflatable sledding tube 1.12 m across, 34 cm high
    BL, BK = "#2f5fa8", "#1f2227"
    R, t, h = .39, .172, .168
    def ringo(n, c, g=0):
        angs = [math.radians(a) for a in range(-90, 91, 15)]
        ys = [round(h+(h+g)*math.sin(a), 4) for a in angs]
        return grp(n, [lathe("o", [0, 0, 0], [[round(R+(t+g)*max(math.cos(a), .05), 4), y] for a, y in zip(angs, ys)], c),
                       lathe("i", [0, 0, 0], [[round(R-(t+g)*max(math.cos(a), .05), 4), y] for a, y in zip(angs, ys)], c, mode="sub")])
    creases = [box(f"c{i}", P(.53*sn(i*15+7), h-.03, .53*cs(i*15+7)), [.014, .26, .09], BL, rotate=[0, i*15+7, 0]) for i in range(24)]
    blue = [ringo("top", BL), grp("crease", creases, mode="sub", blend=.02), bx("low", -1, 1, -1, h-.015, -1, 1, BL, mode="sub"), cyl("hole", [0, h, 0], .315, .6, BL, mode="sub", round=0)]
    black = [ringo("base", BK), grp("crease", creases, mode="sub", blend=.02), grp("keep", [bx("low", -1, 1, -1, h-.015, -1, 1, BK), cyl("in", [0, h, 0], .315, .6, BK, round=0)], mode="intersect")]
    handles = [grp(f"h{a}", [bent("strap", [(-.085, .318, .425), (-.05, .375, .425), (.05, .375, .425), (.085, .318, .425)], .016, BK, f=.03),
                             bx("patch", .055, .125, .300, .345, .39, .46, BK, mirror="x", round=.3)], rotate=[0, a, 0]) for a in (45, 135, 225, 315)]
    return "Snow tube: fat inflatable ring, blue on top and black below, creased valleys and four carry handles", [
        layer("Rubber", "rubber", blue, rough=.45, hollow=True), layer("Rubber_base", "rubber", black+handles, rough=.55, hollow=True)], {"setting": ["mountain", "playground"]}

# ---------------------------------------------------------------- jewelry
@piece("engagement_ring")
def engagement_ring():
    # band 22 mm across, 2.4 mm thick; a 7.6 mm brilliant in four prongs
    C, R, t = "#eceef2", .0100, .00125
    y = R+t; top = y+R
    band = [torus("band", [0, y, 0], R, t, C, axis="z"), lathe("basket", [0, top-.0002, 0], [[.0012, 0], [.0022, .0016], [.0032, .0034]], C, blend=.0005),
            spl("x", [[0, 0, 0, 0]]*2, C) if False else grp("shoulder", [rod("s", (.0035, top-.0010, 0), (.0012, top+.0016, 0), .0008, C, mirror="x")])]
    g = top+.0055
    for a in (45, 135, 225, 315):
        dx, dz = sn(a), cs(a)
        band.append(rod(f"prong{a}", (dx*.0018, top+.0012, dz*.0018), (dx*.0040, g+.0006, dz*.0040), .00062, C, round_=1))
        band.append(ball(f"claw{a}", P(dx*.0037, g+.0010, dz*.0037), .0016, C))
    stone = brilliant("stone", .0039, ("#dfeaf5", "#ffffff", "#aec4da", "#eef4fb"), at=(0, g, 0))
    return "Engagement ring: silver-white band with a round brilliant held by four prongs", [layer("Silver", "silver", band, rough=.18), layer("Diamond", "diamond", [stone], rough=.05, metal=.3)], {"mount": "surface"}


@piece("wedding_rings")
def wedding_rings():
    # two gold bands 23 mm across, one leaning on the other
    R, t = .0100, .0016
    def band(n, c): return grp(n, [lathe("o", [0, 0, 0], [[R+t*.3, -t*1.15], [R+t*.75, -t*.9], [R+t, -t*.4], [R+t*1.05, 0], [R+t, t*.4], [R+t*.75, t*.9], [R+t*.3, t*1.15]], c), cyl("i", [0, 0, 0], R-t*.55, .02, c, mode="sub", round=0)])
    a = 14.0; x2 = .0068
    r1 = grp("one", [band("b", GOLD)], at=[-.0068, t*1.15, 0])
    r2 = grp("two", [band("b", "#efc25a")], at=P(x2, t*1.15+(R+t)*sn(a), .001), rotate=[0, 0, -a])
    return "Two plain gold wedding rings, one lying, the other resting on it", [layer("Gold", "gold", [r1, r2], rough=.18)], {"mount": "surface"}


def chain(n, pts, link, wire, c, flat=0, stand_=70):
    """Links along a closed or open path of (x, z) points, lying flat; every second one stands up."""
    out = []; pitch = (link-wire)*1.55
    segs = [(a, b, math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs); k = max(1, round(total/pitch)); step = total/k
    for i in range(k):
        d = (i+.5)*step
        for a, b, l in segs:
            if d <= l or (a, b, l) == segs[-1]: break
            d -= l
        u = d/l; x, z = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
        yaw = math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))
        tilt = flat if i % 2 == 0 else stand_
        out.append(grp(f"{n}{i}", [torus("t", [0, 0, 0], link-wire, wire, c, rotate=None) if False else torus("t", [0, 0, 0], link-wire, wire, c)], at=P(x, 0, z), rotate=[0, round(yaw, 2), tilt]))
    return out

def circle(R, a0=0, a1=360, n=48, sz=1.0, cx=0, cz=0):
    return [(round(cx+R*sn(a0+(a1-a0)*i/n), 5), round(cz+sz*R*cs(a0+(a1-a0)*i/n), 5)) for i in range(n+1)]


@piece("pearl_necklace")
def pearl_necklace():
    # pearls of 8 to 11 mm on a ring 15 cm across, gold clasp at the back
    R = .070; pearls = []; a = -166.0
    while a <= 166.0:
        d = .0095+.0040*(1-abs(a)/180)
        pearls.append(ball(f"p{len(pearls)}", P(R*sn(a), .0068, R*cs(a)), round(d, 5), ("#fffaf0", "#faf2e4")[len(pearls) % 2]))
        a += math.degrees(d*.97/R)
    b = a
    y = .0068
    ends = [(R*sn(-169), R*cs(-169)), (R*sn(b-2), R*cs(b-2))]
    clasp = [torus("loop", [0, y, -R], .0052, .0015, GOLD), rod("w1", (ends[0][0], y, ends[0][1]), (-.0045, y, -R), .0013, GOLD), rod("w2", (ends[1][0], y, ends[1][1]), (.0045, y, -R), .0013, GOLD),
             ball("c1", P(ends[0][0], y, ends[0][1]), .0042, GOLD), ball("c2", P(ends[1][0], y, ends[1][1]), .0042, GOLD)]
    return "Pearl necklace: graduated white pearls in a ring with a gold clasp, lying flat", [layer("Shell", "shell", pearls, rough=.18, metal=.25), layer("Gold", "gold", clasp)], {"mount": "surface"}


@piece("diamond_necklace")
def diamond_necklace():
    # chain laid out 17 cm long, a 13 mm brilliant in a gold setting at the point of the V
    tip = (0, .046)
    half = [tip, (.014, .025), (.034, -.012), (.050, -.048), (.052, -.070), (.040, -.086), (.020, -.094), (0, -.096)]
    loop = half+[(-x, z) for x, z in half[::-1][1:]]
    ch = [grp("chain", chain("l", loop, .0029, .00085, GOLD), at=[0, .0028, 0])]
    zc = .072; R = .0105
    pend = [torus("bail", [0, .0032, .0475], .0026, .0010, GOLD, axis="x"), poly("leaf", [(-.0008, .050), (.0008, .050), (.0034, .0585), (-.0034, .0585)], -.0015, .0015, GOLD, rotate=None) if False else
            rod("leaf", (0, .0032, .049), (0, .0032, zc-R), .0017, GOLD, round_=1),
            torus("seat", [0, .0030, zc], R*.93, .0015, GOLD)]
    for a in (45, 135, 225, 315):
        pend.append(ball(f"claw{a}", P(R*sn(a), .0062, zc+R*cs(a)), .0032, GOLD))
    pend.append(lathe("cup", [0, 0, zc], [[.0025, 0], [.0070, .0035]], GOLD))
    stone = brilliant("stone", R, ("#dfeaf5", "#ffffff", "#aec4da", "#eef4fb"), at=(0, .0055, zc))
    return "Diamond necklace: fine gold chain lying in a V with one large round diamond pendant in four claws", [layer("Gold", "gold", ch+pend), layer("Diamond", "diamond", [stone], rough=.05, metal=.3)], {"mount": "surface"}


@piece("gold_chain")
def gold_chain():
    # heavy curb chain lying in a ring 16 cm across
    R = .075
    links = chain("l", circle(R, -172, 172, 72), .0074, .0019, GOLD, flat=32, stand_=-38)
    for i, g in enumerate(links): g["children"][0] = torus("t", [0, 0, 0], .0054, .0021, (GOLD, "#efc55c")[i % 2])
    y = .0058
    clasp = [torus("eye", [0, y, -R], .0064, .0019, GOLD2), rod("j1", (R*sn(-172), y, R*cs(-172)), (-.0058, y, -R), .0022, GOLD2, round_=1), rod("j2", (R*sn(172), y, R*cs(172)), (.0058, y, -R), .0022, GOLD2, round_=1)]
    return "Gold chain: thick curb chain lying in a ring with a clasp ring", [layer("Gold", "gold", [grp("chain", links, at=[0, y, 0]), *clasp])], {"mount": "surface"}


@piece("charm_bracelet")
def charm_bracelet():
    # ring 66 mm across with six charms lying outward and a short tail chain
    R = .031; y = .0030
    links = chain("l", circle(R, -171, 171, 60), .0034, .0009, SILVER)
    clasp = [torus("eye", [0, y, -R], .0030, .0010, SILVER)]
    tail = chain("t", [(.002, -R-.002), (.010, -R-.008), (.019, -R-.011)], .0029, .0008, SILVER)
    charms = [torus("end", [.0215, y, -R-.0118], .0025, .0009, SILVER)]
    def heart(c): return [ball("a", [-.0028, 0, .0035], [.0072, .0042, .0072], c), ball("b", [.0028, 0, .0035], [.0072, .0042, .0072], c),
                          box("v", [0, 0, .0062], [.0062, .0036, .0062], c, rotate=[0, 45, 0], blend=.0006)]
    def star(c, k): return [ball("m", [0, 0, .005], [.005, .0036, .005], c)]+[rod(f"r{i}", (0, 0, .005), (.0056*sn(i*360/k), 0, .005+.0056*cs(i*360/k)), .0009, c, round_=1) for i in range(k)]
    def coin(c): return [cyl("d", [0, 0, .005], .0055, .0026, c, round=.2), torus("rim", [0, .0012, .005], .0045, .0008, c), ball("pip", [0, .0012, .005], [.004, .003, .004], "#dfe2e6")]
    def lock(c): return [bx("body", -.0042, .0042, -.0020, .0020, .004, .0105, c, round=.3), torus("shackle", [0, 0, .004], .0028, .0009, c), ball("hole", [0, .0022, .0072], [.0022, .002, .003], "#6d7178")]
    def flower(c): return [ball(f"p{i}", P(.0034*sn(i*72), 0, .005+.0034*cs(i*72)), [.0042, .0030, .0042], c) for i in range(5)]+[ball("c", [0, .0012, .005], .0030, "#aeb2b8")]
    for i, (a, make) in enumerate(((0, heart(SILVER)), (38, star(SILVER, 6)), (88, coin(SILVER)), (140, coin(SILVER)), (-42, star(SILVER, 8)), (-90, lock(SILVER)), (-138, flower(SILVER)))):
        charms.append(grp(f"charm{i}", [torus("bail", [0, 0, .0018], .0023, .0008, SILVER, axis="x"), grp("body", make, at=[0, 0, .0022])], at=P(R*sn(a), y, R*cs(a)), rotate=[0, a, 0]))
    return "Charm bracelet: silver link chain with seven small charms (heart, stars, discs, padlock, flower) and a tail chain", [
        layer("Silver", "silver", [grp("chain", links+tail, at=[0, y, 0]), *clasp, *charms])], {"mount": "surface"}


@piece("friendship_bracelet")
def friendship_bracelet():
    # woven band 66 mm across, 11 mm high, 3 mm thick, standing on its edge, tied at the back
    R, H, T_ = .032, .0110, .0030
    COL = ["#d8486a", "#efa23a", "#f1d24a", "#4ba56a", "#4a7fc0"]
    def ringo(n, grow, c, **k):
        return grp(n, [lathe("o", [0, 0, 0], [[R+T_/2+grow-.0006, -grow], [R+T_/2+grow, .0012], [R+T_/2+grow, H-.0012], [R+T_/2+grow-.0006, H+grow]], c),
                       cyl("i", [0, H/2, 0], R-T_/2-grow, .05, c, mode="sub", round=0)], **k)
    band = [ringo("base", 0, "#8a5a9c")]
    N = 40
    for j, c in enumerate(COL):
        ch = []
        for i in range(j, N, len(COL)):
            a = 360*i/N
            ch.append(grp(f"v{i}", [box("up", [0, H*.74, R], [.0028, H*.66, .008], c, rotate=[0, 0, 42]), box("dn", [0, H*.26, R], [.0028, H*.66, .008], c, rotate=[0, 0, -42])], rotate=[0, a, 0]))
        band.append(grp(f"col{j}", ch+[ringo("keep", .00025, c, mode="intersect")]))
    y = H/2; z = -R
    knot_ = [ball("knot", [0, y, z-.0012], [.0085, .0075, .0062], "#d8486a"), torus("wrap", [0, y, z-.0012], .0036, .0012, "#f1d24a", axis="x")]
    for s in (1, -1):
        for j, (dy, dz) in enumerate(((.0040, -.0040), (0, -.0095), (-.0040, -.0050))):
            end = (s*(.021+.002*(j == 1)), y+dy, z+dz)
            knot_.append(rod(f"cord{s}{j}", (0, y, z-.0012), end, .0009, COL[(j*2+(s > 0)) % 5], round_=1))
            knot_.append(rod(f"tip{s}{j}", end, (end[0]+s*.0045, end[1]+dy*.25, end[2]-.001), .0014, COL[(j+2+(s > 0)) % 5], round_=1))
    return "Friendship bracelet: woven cotton band with chevrons in five colours, tied in a knot with loose ends", [layer("Cotton", "cotton", band+knot_)], {"mount": "surface"}


@piece("anklet")
def anklet():
    # fine silver chain 8 cm across with five bezel-set drops, lobster clasp and extender
    R = .037; y = .0022
    links = chain("l", circle(R, -168, 160, 72, sz=.86), .0023, .00065, SILVER)
    sz = .86
    p0 = (R*sn(160), sz*R*cs(160)); p1 = (R*sn(192), sz*R*cs(192))
    clasp = [grp("claw", [torus("b", [0, 0, 0], .0033, .0012, SILVER), rod("neck", (0, 0, .003), (0, 0, .0075), .0014, SILVER, round_=1), ball("nub", [.0036, 0, 0], .0024, SILVER)], at=P(-.0045, y, -sz*R-.0005), rotate=[0, 80, 0])]
    join = [rod("j1", (p0[0], y, p0[1]), (-.0005, y, -sz*R), .0007, SILVER, round_=1), rod("j2", (p1[0], y, p1[1]), (-.0085, y, -sz*R), .0007, SILVER, round_=1)]
    tail = chain("t", [(.001, -sz*R-.001), (.010, -sz*R-.009), (.022, -sz*R-.012)], .0027, .0007, SILVER)
    drops, stones = [torus("end", [.0243, y, -sz*R-.0123], .0022, .0008, SILVER)], []
    for i, a in enumerate((-96, -50, 0, 50, 96)):
        x, z = R*sn(a), sz*R*cs(a); ux, uz = sn(a), cs(a)
        q = (x+ux*.0062, z+uz*.0062)
        drops += [rod(f"stem{i}", (x, y, z), (q[0], y, q[1]), .00075, SILVER, round_=1), cyl(f"bezel{i}", [round(q[0], 5), y-.0004, round(q[1], 5)], .0034, .0034, SILVER, round=.25)]
        stones.append(ball(f"gem{i}", P(q[0], y+.0012, q[1]), [.0048, .0032, .0048], "#e8f2fb"))
    return "Anklet: very fine silver chain with five little bezel-set stones, a clasp and an extender chain", [
        layer("Silver", "silver", [grp("chain", links+tail, at=[0, y, 0]), *clasp, *join, *drops]), layer("Diamond", "diamond", stones, rough=.08, metal=.3)], {"mount": "surface"}


@piece("hoop_earrings")
def hoop_earrings():
    # one hoop 34 mm across, tube 4.6 mm, hinged post at the top
    R, t = .0150, .0024; y = R+t
    hoop = [grp("hoop", [torus("h", [0, 0, 0], R, t, GOLD, axis="z"), poly("gap", [(0, 0), (.0085, .022), (-.0015, .022)], -.01, .01, GOLD, mode="sub")], at=[0, y, 0]),
            rod("post", (-.0028, y+R-.0002, 0), (.0062, y+R-.0022, 0), .0008, GOLD2, round_=1),
            torus("knuckle", [-.0028, y+R-.0002, 0], .0016, .0013, GOLD2, axis="x"), ball("catch", [.0064, y+R-.0023, 0], [.0028, .0042, .0048], GOLD2)]
    return "Hoop earring: one thick gold hoop with a thin hinged post across the gap at the top", [layer("Gold", "gold", [grp("set", hoop, rotate=[0, -18, 0])], rough=.16)], {"mount": "surface", "is": "hoop_earring"}

# ---------------------------------------------------------------- pit bull
@piece("pit_bull")
def pit_bull():
    # 50 cm at the withers (6 units); broad flat skull, strong cheeks, short square muzzle, ears folded at half height, deep wide chest
    br, dk, wh, nose_c = "#a4825f", "#7d5f44", "#f4f0e8", "#1d1715"
    core, cl, paws = stand(br, cw=1.20, depth=1.10, L=.92, legr=1.14, pw=1.05, x=1.02, pc=wh)
    core += [T("body_neck", [(0, 5.0, 1.7, 1.45), (0, 6.3, 2.65, 1.12)], br, .55), B("body_pec", (0, 4.0, 2.05), (2.9, 2.6, 1.9), br, .45), B("body_deep", (0, 4.0, .75), (2.6, 2.7, 2.8), br, .5)]
    hc = A((0, 6.65, 3.05)); s = 1.2
    def Q(x, y, z): return hc+A([x, y, z])*s
    def BX(n, at, d, rnd, blend, **k): return box(n, [round(float(v), 4) for v in Q(*at)], [round(v*s, 4) for v in d], br, round=rnd, blend=blend, **k)
    head = [BX("head_skull", (0, .10, -.05), (2.16, 1.26, 1.50), .72, .3), B("head_cheek", Q(.64, -.30, .18), (1.10*s, 1.05*s, 1.15*s), br, .3, mirror="x"),
            BX("head_muzzle", (0, -.38, .80), (1.10, .74, .82), .55, .26), BX("head_jaw", (0, -.72, .58), (.90, .42, .92), .7, .14),
            B("head_flew", Q(.29, -.57, .96), (.56*s, .52*s, .62*s), br, .1, mirror="x")]
    nose = [B("nose", Q(0, -.14, 1.20), (.58*s, .38*s, .34*s), nose_c, .03)]
    mouth = [mouthline(head, [(hc[2]+1.20*s, hc[1]-.66*s), (hc[2]+.86*s, hc[1]-.70*s), (hc[2]+.56*s, hc[1]-.63*s)], r=.035*s),
             T("philtrum", [(*Q(0, -.30, 1.23), .03*s), (*Q(0, -.58, 1.22), .03*s)], "#2a1a14")]
    eyes = eye(head, hc, 28, 13, .125*s, "#7a4a1c", sink=.55)
    ears = grp("head_ear", [M("e1", Q(.70, .48, -.12), Q(1.34, .80, -.08), .20*s, .46*s, br, long=1.35, nrm=(0, 0, 1)),
                            M("e2", Q(1.28, .80, -.06), Q(1.46, .22, .14), .15*s, .42*s, dk, .04, long=1.35, nrm=(.35, .1, 1))], mirror="x", blend=.05)
    tail = [T("tail", [(0, 5.0, -2.75, .32), (0, 3.9, -3.55, .18), (0, 3.2, -4.35, .10)], br, .2)]
    stripes = [B(f"st{i}", (0, 5.15, z), (5.0, 2.3, .17), dk, rotate=[r, 0, 0]) for i, (z, r) in enumerate(((.45, -14), (-.35, -10), (-1.15, -16), (-2.05, -24)))]
    st = patches("brindle", core, stripes, dk, .012, blend=0, only=["body_b", "body_h"])
    white = patches("white", core+cl+head, [B("bib", (0, 4.15, 3.2), (1.9, 3.3, 3.0), wh), B("under", (0, 2.9, 2.0), (1.3, 1.2, 2.2), wh),
                    B("muzzle", Q(0, -.56, 1.10), (1.30*s, .78*s, .80*s), wh), T("blaze", [(*Q(0, -.14, 1.10), .21*s), (*Q(0, .30, .74), .13*s), (*Q(0, .80, .15), .08*s)], wh)],
                    wh, .03, blend=.45, only=["body_b", "body_c", "body_p", "body_d", "body_n", "leg_f", "head_"])
    return done("Pit bull standing: muscular brown dog with faint brindle bands, a broad flat head, square short muzzle, ears folded at half height, deep chest, white blaze, chest and toes.",
                .50/6, core+head, [*core, *cl, *head, ears, *tail, st, white, *paws], Q(0, .25, 0), 2.2, skin=nose+mouth, eyes=eyes)

run(__file__)
