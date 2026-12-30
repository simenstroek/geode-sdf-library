"""Grow sheet 15, rows 3 and 4: tanks, workshop machines and engines."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

ZR, XR = [90, 0, 0], [0, 0, -90]   # turn a lathe's +y to +z, to +x
STEEL, LIGHT, MID, DARK, BLACK = "#a9adb0", "#c9ccce", "#8b9096", "#565b61", "#2e3033"
BRASS, COPPER, RED = "#b8934f", "#a87455", "#b2453a"


def zl(n, x, y, z, prof, c, **k):
    """Round thing whose axis runs along z; profile heights are along +z from z."""
    return lathe(n, [x, y, z], prof, c, rotate=ZR, **k)
def xl(n, x, y, z, prof, c, **k):
    return lathe(n, [x, y, z], prof, c, rotate=XR, **k)
def wheel(n, x, y, z, R, t, c, spokes=6, hub=None, axis="z"):
    """Spoked wheel in the plane across `axis`."""
    out = [torus(n+"rim", [x, y, z], R, t, c, axis=axis), cyl(n+"hub", [x, y, z], hub or R*.2, t*2.6, c, axis=axis, round=t*.3)]
    for i in range(spokes):
        a = 2*math.pi*i/spokes + .3
        u, v = R*math.cos(a), R*math.sin(a)
        end = (x+u, y+v, z) if axis == "z" else (x, y+v, z+u) if axis == "x" else (x+u, y, z+v)
        out.append(rod(f"{n}s{i}", (x, y, z), end, t*.6, c))
    return out


@piece("oil_drum")
def oil_drum():
    # 200 l drum: 0.58 m across, 0.88 m high
    C, D = "#9b9fa3", "#7d8288"
    prof = [[.278, 0], [.29, .012], [.284, .026], [.284, .868], [.29, .88]]
    body = [lathe("body", [0, 0, 0], prof, C), cyl("top", [0, .885, 0], .27, .05, C, mode="sub", round=.004), cyl("bottom", [0, -.005, 0], .262, .05, C, mode="sub")]
    hoops = [torus(f"hoop{i}", [0, y, 0], .284, .011, C) for i, y in enumerate((.285, .315, .575, .605))] + [torus(f"rib{i}", [0, y, 0], .283, .006, C) for i, y in enumerate((.10, .135, .755, .79))]
    rim = [torus("rim_top", [0, .874, 0], .284, .008, D), torus("rim_foot", [0, .009, 0], .283, .009, D)]
    bungs = [cyl("bung1", [-.17, .863, .08], .038, .016, D, round=.004), cyl("cap1", [-.17, .874, .08], .022, .01, DARK, round=.003),
             cyl("bung2", [.18, .863, -.04], .026, .014, D, round=.004), cyl("cap2", [.18, .872, -.04], .013, .009, DARK, round=.002)]
    return "Oil drum, 200 litres: rolling hoops, chimes, two bungs in the lid", [layer("Steel", "steel", body+hoops+rim+bungs, hollow=True)]


@piece("propane_tank")
def propane_tank():
    # 9 kg bottle: 0.31 m across, 0.46 m high
    W, D = "#dcdbd3", "#b9b6aa"
    body = lathe("body", [0, 0, 0], [[.07, .04], [.12, .052], [.147, .08], [.155, .11], [.155, .27], [.146, .325], [.11, .357], [.05, .372], [.004, .375]], W)
    seam = torus("seam", [0, .19, 0], .154, .005, D)
    foot = grp("foot", [ring("band", 0, .062, .11, .098, W),
                        grp("holes", [cyl("h", [0, .022, 0], .019, .06, W, axis="z", round=.004)], mode="sub", repeat={"radial": 8, "radius": .104, "axis": "y"})])
    collar = grp("collar", [ring("band", .352, .462, .1, .088, W),
                            bx("front", -.052, .052, .375, .5, .04, .14, W, mode="sub", round=.02),
                            bx("slotl", -.14, -.05, .41, .445, -.028, .028, W, mode="sub", round=.015),
                            bx("slotr", .05, .14, .41, .445, -.028, .028, W, mode="sub", round=.015),
                            bx("back", -.04, .04, .385, .43, -.14, -.05, W, mode="sub", round=.018)])
    valve = [cyl("boss", [0, .378, 0], .034, .022, BRASS, round=.004), cyl("stem", [0, .41, 0], .02, .056, BRASS, round=.005), cyl("side", [0, .405, .024], .014, .05, BRASS, axis="z", round=.003),
             cyl("nut", [0, .405, .046], .018, .012, BRASS, axis="z", round=.002), cyl("neck", [0, .443, 0], .008, .02, BRASS)]
    knob = [cyl("knob", [0, .456, 0], .031, .014, STEEL, round=.006), grp("grips", [cyl("g", [0, .456, 0], .007, .016, STEEL, mode="sub")], repeat={"radial": 6, "radius": .033, "axis": "y"})]
    return "Propane bottle: welded shell, foot ring with air holes, open collar round the brass valve", [
        layer("Steel", "steel", [body, seam, foot, collar], hollow=True, finish="painted"), layer("Brass", "brass", valve), layer("Steel_knob", "steel", knob)], {"parts": {"knob": part(["Steel_knob"], "spin", [0, .456, 0], [0, 1, 0])}}


@piece("gas_cylinder")
def gas_cylinder():
    # industrial bottle 0.20 m across, 0.72 m high with valve
    C = "#9ea2a3"
    body = [lathe("body", [0, 0, 0], [[.088, 0], [.1, .012], [.102, .035], [.102, .50], [.095, .545], [.07, .578], [.038, .595], [.033, .625]], C),
            torus("footline", [0, .045, 0], .101, .0035, C), cyl("neckring", [0, .622, 0], .04, .022, DARK, round=.004)]
    valve = [cyl("stem", [0, .66, 0], .022, .072, BRASS, round=.004), cyl("hex", [0, .655, 0], .03, .022, BRASS, round=.003),
             cyl("outlet", [-.035, .66, 0], .016, .055, BRASS, axis="x", round=.003), cyl("nut", [-.062, .66, 0], .022, .018, BRASS, axis="x", round=.002),
             cyl("relief", [.028, .668, 0], .011, .03, BRASS, axis="x", round=.002), cyl("spindle", [0, .707, 0], .01, .03, BRASS)]
    handle = wheel("hand", 0, .72, 0, .04, .0085, STEEL, spokes=4, hub=.014, axis="y")
    return "Gas cylinder: tall steel bottle, rounded shoulder, brass valve with handwheel", [
        layer("Steel", "steel", body, hollow=True), layer("Brass", "brass", valve), layer("Steel_wheel", "steel", handle)], {"parts": {"wheel": part(["Steel_wheel"], "spin", [0, .72, 0], [0, 1, 0])}}


@piece("water_tank")
def water_tank():
    # poly tank 1.2 m across, 1.47 m high
    C, D = "#a9adb2", "#8f949a"
    body = lathe("body", [0, 0, 0], [[.57, 0], [.605, .035], [.605, 1.19], [.585, 1.24], [.45, 1.31], [.2, 1.37], [.02, 1.38]], C)
    ribs = [torus(f"rib{i}", [0, y, 0], .604, .022, C) for i, y in enumerate((.17, .35, .53, .71, .89, 1.15))]
    lugs = grp("lugs", [poly("lug", [(-.11, 0), (.11, 0), (.07, .13), (-.07, .13)], -.09, .09, C, soft=.02)], at=[0, 1.26, 0], repeat={"radial": 4, "radius": .43, "axis": "y"}, rotate=[0, 45, 0])
    neck = cyl("neck", [0, 1.385, 0], .225, .07, C, round=.012)
    lid = [cyl("lid", [0, 1.44, 0], .24, .055, C, round=.02), torus("lidring", [0, 1.466, 0], .13, .012, C),
           grp("knobs", [cyl("k", [0, 1.468, 0], .032, .025, C, round=.01)], repeat={"radial": 3, "radius": .065, "axis": "y"})]
    a = math.radians(78); ux, uz = math.sin(a), math.cos(a)
    def at(r, y): return (ux*r, y, uz*r)
    tap = [rod("pipe", at(.57, .13), at(.73, .13), .033, D), rod("flange", at(.595, .13), at(.63, .13), .058, D), rod("nut", at(.67, .13), at(.705, .13), .048, D),
           rod("stem", at(.73, .13), at(.73, .21), .016, D), rod("lever", (at(.73, .21)[0]-uz*.06, .21, at(.73, .21)[2]+ux*.06), (at(.73, .21)[0]+uz*.06, .21, at(.73, .21)[2]-ux*.06), .016, D)]
    return "Water tank: ribbed plastic shell, domed top with four lugs, screw lid, tap at the foot", [
        layer("Plastic", "plastic", [body, *ribs, lugs, neck, *tap], rough=.55, hollow=True), layer("Plastic_lid", "plastic", lid, rough=.55, hollow=True)], {"parts": {"lid": part(["Plastic_lid"], "loose")}}


@piece("conveyor_belt")
def conveyor_belt():
    # 2.4 m long, .62 wide, .8 high
    F, B = "#a4a8ac", "#34373a"
    belt = [bx("loop", -1.16, 1.16, .63, .80, -.25, .25, B, round=.084),
            bx("gap", -1.138, 1.138, .652, .778, -.3, .3, B, mode="sub", round=.062),
            grp("cleats", [bx("c", -.009, .009, .789, .82, -.3, .3, B, mode="sub")], mode="sub", repeat=lin(17, sx=.125))]
    drums = {}
    for n, x in (("a", -1.075), ("b", 1.075)):
        drums[n] = [cyl("drum", [x, .715, 0], .068, .50, STEEL, axis="z", round=.008), cyl("shaft", [x, .715, 0], .022, .66, STEEL, axis="z", round=.004),
                    cyl("cap", [x, .715, .325], .042, .022, STEEL, axis="z", round=.006), bx("key", x-.008, x+.008, .68, .75, .322, .345, DARK)]
    frame = [bx("rail", -1.075, 1.075, .625, .735, .252, .296, F, round=.018), bx("raill", -1.075, 1.075, .625, .735, -.296, -.252, F, round=.018),
             grp("slots", [bx("s", -.05, .05, .666, .694, .288, .31, F, mode="sub", round=.01)], mode="sub", repeat=lin(6, sx=.3))]
    frame = [grp("front", [frame[0], frame[2]]), frame[1], bx("bed", -1.0, 1.0, .655, .69, -.26, .26, F)]
    legs = [bx("leg", .78, .85, .02, .64, .22, .29, F, mirror="xz", round=.008), bx("foot", .755, .875, 0, .025, .195, .315, F, mirror="xz", round=.008),
            bx("cross", .79, .84, .22, .28, -.24, .24, F, mirror="x"), bx("brace", -.82, .82, .22, .28, .23, .275, F, mirror="z")]
    drive = [bx("motor", .80, 1.02, .50, .635, .12, .31, MID, round=.02), cyl("can", [.91, .50, .20], .075, .2, MID, axis="x", round=.015),
             bx("panel", .90, 1.10, .645, .72, .29, .318, DARK, round=.008), cyl("button", [.955, .684, .318], .018, .016, RED, axis="z", round=.004), cyl("button2", [1.04, .684, .318], .018, .016, "#4f8a55", axis="z", round=.004)]
    return "Belt conveyor: cleated rubber belt on two drums, side rails, braced legs, drive motor", [
        layer("Steel", "steel", frame+legs+drive, hollow=True, finish="painted"), layer("Rubber", "rubber", belt),
        layer("Steel_drum_1", "steel", drums["a"], hollow=True), layer("Steel_drum_2", "steel", drums["b"], hollow=True)], {
        "parts": {"drum_1": part(["Steel_drum_1"], "spin", [-1.075, .715, 0], [0, 0, 1]), "drum_2": part(["Steel_drum_2"], "spin", [1.075, .715, 0], [0, 0, 1])}}


@piece("robot_arm")
def robot_arm():
    # industrial arm about 1.6 m high; side view in the xy plane faces +z
    W, D = "#c4c7ca", "#777c83"
    base = [bx("plate", -.32, .32, 0, .05, -.30, .30, D, round=.015), cyl("bolt", [.265, .055, .245], .022, .02, DARK, mirror="xz", round=.004),
            cyl("drum", [0, .12, 0], .22, .15, D, round=.018), bx("junction", -.37, -.19, .05, .24, -.12, .10, D, round=.02)]
    turret = [cyl("turn", [0, .24, 0], .21, .11, W, round=.02), bx("cheek", -.13, .13, .27, .44, -.17, -.06, W, round=.045),
              cyl("sh_back", [0, .46, -.115], .14, .13, W, axis="z", round=.03), cyl("motor", [-.17, .38, .02], .075, .2, D, axis="x", round=.02)]
    lower = [cyl("sh", [0, .46, .01], .13, .14, W, axis="z", round=.025),
             poly("beam", [(-.085, .45), (.085, .47), (-.165, 1.17), (-.305, 1.13)], -.035, .075, W, soft=.035),
             cyl("elbow", [-.235, 1.17, .02], .115, .14, W, axis="z", round=.025), cyl("sh_cap", [0, .46, .09], .068, .045, D, axis="z", round=.012), cyl("el_cap", [-.235, 1.17, .10], .06, .04, D, axis="z", round=.012)]
    upper = [cyl("el_house", [-.235, 1.19, -.08], .12, .13, W, axis="z", round=.03), bx("motorbox", -.38, -.14, 1.13, 1.30, -.13, -.02, W, round=.05),
             rod("fore", (-.235, 1.22, -.04), (.25, 1.43, -.04), .072, W, round_=.02), rod("collar", (-.07, 1.291, -.04), (-.02, 1.313, -.04), .086, D, round_=.008),
             cyl("wrist_pin", [.27, 1.44, -.04], .082, .15, W, axis="z", round=.025), cyl("wr_cap", [.27, 1.44, .045], .04, .025, D, axis="z", round=.008)]
    hand = [rod("neck", (.27, 1.44, -.04), (.40, 1.29, -.04), .055, W, round_=.015), rod("flange", (.385, 1.307, -.04), (.415, 1.273, -.04), .075, DARK, round_=.008),
            rod("palm", (.41, 1.28, -.04), (.47, 1.21, -.04), .05, D, round_=.012)]
    for n, s in (("a", 1), ("b", -1)):
        u, v = .759*s*.001, 0
        hand += [bent(f"finger_{n}", [(.455, 1.225, -.04), (.455+s*.083, 1.225+s*.07, -.04), (.56+s*.055, 1.11+s*.048, -.04), (.575+s*.012, 1.045+s*.01, -.04)], .019, STEEL, f=.02),
                 cyl(f"knuckle_{n}", [.455+s*.083, 1.225+s*.07, -.04], .028, .055, DARK, axis="z", round=.006)]
    cable = [bent("hose", [(-.12, .36, -.19), (-.16, .75, -.12), (-.34, 1.12, -.14), (-.36, 1.34, -.12), (-.18, 1.38, -.12), (-.04, 1.34, -.08)], .016, BLACK, f=.1, seg=5)]
    return "Robot arm: bolted base, turning shoulder, two arm links, wrist and two-finger gripper", [
        layer("Steel_base", "steel", base, hollow=True, finish="painted"), layer("Steel_turret", "steel", turret, hollow=True, finish="painted"),
        layer("Steel_lower", "steel", lower, hollow=True, finish="painted"), layer("Steel_upper", "steel", upper, hollow=True, finish="painted"),
        layer("Steel_hand", "steel", hand), layer("Rubber", "rubber", cable)], {"parts": {
        "turret": part(["Steel_turret"], "spin", [0, .2, 0], [0, 1, 0]),
        "lower_arm": part(["Steel_lower", "Rubber"], "hinge", [0, .46, 0], [0, 0, 1], on="turret"),
        "upper_arm": part(["Steel_upper"], "hinge", [-.235, 1.17, 0], [0, 0, 1], on="lower_arm"),
        "hand": part(["Steel_hand"], "hinge", [.27, 1.44, -.04], [0, 0, 1], on="upper_arm")}}


@piece("printer_3d")
def printer_3d():
    # desktop printer .46 wide, .52 high to the frame plus the filament tube, .44 deep
    F, I = "#666c74", "#44484e"
    frame = [bx("cube", -.23, .23, .012, .47, -.21, .21, F, round=.018),
             bx("cut_front", -.195, .195, .105, .435, -.3, .3, F, mode="sub", round=.012),
             bx("cut_side", -.3, .3, .105, .435, -.175, .175, F, mode="sub", round=.012),
             bx("cut_top", -.195, .195, .40, .6, -.175, .175, F, mode="sub", round=.008),
             bx("floor_cut", -.19, .19, .09, .2, -.17, .17, F, mode="sub"),
             cyl("feet", [.19, .009, .17], .022, .018, I, mirror="xz", round=.004)]
    rods = [rod("zrod", (.12, .08, -.185), (.12, .45, -.185), .009, STEEL), rod("zrod2", (-.12, .08, -.185), (-.12, .45, -.185), .009, STEEL), rod("screw", (0, .08, -.185), (0, .45, -.185), .006, STEEL),
            rod("yr", (.185, .43, -.2), (.185, .43, .2), .008, STEEL), rod("yl", (-.185, .43, -.2), (-.185, .43, .2), .008, STEEL),
            rod("xr", (-.19, .34, .0), (.19, .34, .0), .0085, STEEL), rod("xr2", (-.19, .30, .0), (.19, .30, .0), .0085, STEEL),
            bx("endl", -.198, -.165, .28, .44, -.022, .022, I, round=.006), bx("endr", .165, .198, .28, .44, -.022, .022, I, round=.006)]
    head = [bx("carriage", -.07, .0, .27, .365, -.018, .045, I, round=.008), cyl("fan", [-.035, .318, .047], .022, .012, DARK, axis="z", round=.003), lathe("nozzle", [-.035, .244, .018], [[.004, 0], [.014, .028]], BRASS)]
    bed = [bx("plate", -.145, .145, .188, .204, -.13, .15, "#9aa1a9", round=.004), bx("carrier", -.11, .11, .168, .191, -.10, .12, I, round=.004), bx("arm", -.13, .13, .155, .175, -.19, -.08, I)]
    spool = [cyl("flange", [.20, .24, .01], .082, .012, I, axis="x", round=.003), cyl("flange2", [.255, .24, .01], .082, .012, I, axis="x", round=.003), cyl("core", [.227, .24, .01], .032, .06, I, axis="x")]
    wound = [cyl("wound", [.2275, .24, .01], .067, .045, "#2f6fc4", axis="x", round=.008)]
    holder = [rod("pin", (.16, .24, .01), (.268, .24, .01), .011, I), bx("boss", .162, .182, .08, .265, -.01, .03, I)]
    screen = [bx("bezel", .04, .165, .022, .095, .205, .218, I, round=.004), bx("glass", .052, .128, .034, .083, .214, .221, "#4fa4d8"), cyl("knob", [.147, .058, .216], .011, .014, STEEL, axis="z", round=.003)]
    tube = [bent("tube", [(-.035, .36, .012), (-.035, .52, .012), (.03, .585, .0), (.14, .585, -.03), (.21, .52, -.05), (.225, .40, -.02), (.227, .30, .01)], .007, "#dfe2e4", f=.09, seg=5)]
    return "3D printer: open cube frame, gantry rods, print head over the bed, spool of blue filament, small screen", [
        layer("Plastic", "plastic", frame+holder, hollow=True), layer("Steel", "steel", rods), layer("Plastic_head", "plastic", head), layer("Plastic_bed", "plastic", bed),
        layer("Plastic_spool", "plastic", spool), layer("Plastic_filament", "plastic", wound), layer("Plastic_screen", "plastic", screen, rough=.2), layer("Plastic_tube", "plastic", tube)], {
        "mount": "surface", "parts": {"head": part(["Plastic_head"], "slide", [-.035, .32, 0], [1, 0, 0]), "bed": part(["Plastic_bed"], "slide", [0, .19, 0], [0, 1, 0]),
                                      "spool": part(["Plastic_spool", "Plastic_filament"], "spin", [.227, .24, .01], [1, 0, 0])}}


@piece("lathe")
def lathe_():
    # engine lathe 1.8 m long, 1.3 m high; headstock at -x
    W, G, D = "#bfc3c4", "#64717d", "#4b545d"
    base = [bx("cab", -.88, -.42, 0, .50, -.27, .25, G, round=.025), bx("plinth", -.9, -.40, 0, .05, -.29, .27, D, round=.01),
            bx("foot", .55, .85, 0, .50, -.22, .20, G, round=.025), bx("tray", -.44, .88, .40, .50, -.24, .28, G, round=.02), bx("tray_in", -.40, .84, .47, .6, -.21, .25, G, mode="sub"),
            grp("vents", [bx("v", -.76, -.54, -.008, .008, .236, .28, G, mode="sub", round=.006)], at=[0, .27, 0], mode="sub", repeat=lin(1, 5, sy=.035))]
    bed = [bx("bed", -.45, .86, .49, .72, -.11, .10, MID, round=.012), bx("groove", -.45, .9, .585, .65, .075, .2, MID, mode="sub", round=.008),
           bx("way_f", -.45, .86, .71, .74, .04, .10, STEEL, round=.006), bx("way_b", -.45, .86, .71, .74, -.11, -.05, STEEL, round=.006),
           rod("leadscrew", (-.45, .545, .15), (.86, .545, .15), .018, STEEL), rod("feedrod", (-.45, .605, .13), (.86, .605, .13), .014, STEEL), bx("bearing", .83, .88, .52, .63, .07, .175, MID, round=.008)]
    head = [bx("head", -.88, -.43, .49, 1.12, -.21, .19, W, round=.05), bx("top", -.82, -.55, 1.11, 1.17, -.14, .12, W, round=.015),
            bx("panel", -.66, -.45, .55, .82, .18, .215, W, round=.012), bx("plate", -.82, -.72, .70, .86, .185, .196, BRASS, round=.008),
            grp("knob", [cyl("k", [0, 0, 0], .027, .05, DARK, axis="z", round=.008)], at=[-.555, .73, .225], repeat=lin(2, 2, sx=.11, sy=.11)),
            cyl("dial", [-.75, 1.01, .192], .048, .022, DARK, axis="z", round=.006), cyl("dial2", [-.60, 1.0, .195], .032, .03, RED, axis="z", round=.008), cyl("dial3", [-.50, .93, .195], .028, .03, DARK, axis="z", round=.008)]
    chuck = [cyl("spindle", [-.41, .90, 0], .075, .08, STEEL, axis="x", round=.01), cyl("chuck", [-.34, .90, 0], .13, .10, STEEL, axis="x", round=.016),
             grp("jaws", [bx("j", -.03, .03, -.022, .022, -.022, .022, DARK, round=.005)], at=[-.28, .90, 0], repeat={"radial": 3, "radius": .075, "axis": "x"})]
    carriage = [bx("saddle", -.08, .20, .72, .77, -.15, .16, MID, round=.01), bx("apron", -.08, .20, .53, .75, .14, .21, W, round=.02),
                bx("cross", -.02, .14, .76, .82, -.12, .13, STEEL, round=.01), bx("comp", 0, .12, .81, .87, -.07, .07, MID, round=.012),
                bx("post", .015, .105, .86, .97, -.045, .045, DARK, round=.008), bx("tool", -.08, .03, .89, .915, -.012, .012, STEEL), rod("lever", (.06, .96, 0), (.13, 1.01, .06), .012, STEEL),
                cyl("boss", [.06, .63, .22], .05, .03, DARK, axis="z", round=.006), *wheel("hw", .06, .63, .255, .085, .015, STEEL, spokes=3, hub=.025), rod("hwgrip", (.06, .715, .255), (.06, .715, .305), .014, DARK)]
    tail = [bx("base", .50, .76, .72, .78, -.11, .12, MID, round=.01), bx("body", .55, .72, .77, .92, -.065, .065, W, round=.035),
            cyl("barrel", [.60, .90, 0], .065, .30, W, axis="x", round=.015), cyl("quill", [.40, .90, 0], .032, .14, STEEL, axis="x"), xl("centre", .29, .90, 0, [[.004, 0], [.032, .05]], STEEL),
            *wheel("tw", .80, .90, 0, .08, .015, STEEL, spokes=3, hub=.022, axis="x"), rod("tshaft", (.72, .90, 0), (.80, .90, 0), .018, STEEL), rod("tlock", (.66, .95, 0), (.66, 1.02, .05), .011, DARK)]
    lamp = [bent("arm", [(-.50, 1.13, -.12), (-.46, 1.36, -.12), (-.10, 1.39, -.08), (.02, 1.30, -.04)], .014, STEEL, f=.05), xl("shade", .02, 1.27, -.04, [[.02, -.03], [.055, .045]], DARK)]
    lamp[1] = lathe("shade", [.04, 1.265, -.035], [[.055, -.04], [.02, .045]], DARK, rotate=[0, 0, 35])
    return "Engine lathe: headstock with chuck, ribbed bed with lead screw, carriage and tool post, tailstock, lamp", [
        layer("Steel_base", "steel", base, hollow=True, finish="painted"), layer("Cast_iron", "cast_iron", bed, rough=.45), layer("Steel_head", "steel", head, hollow=True, finish="painted"),
        layer("Steel_chuck", "steel", chuck), layer("Steel_carriage", "steel", carriage), layer("Steel_tailstock", "steel", tail), layer("Steel_lamp", "steel", lamp)], {
        "parts": {"chuck": part(["Steel_chuck"], "spin", [-.36, .90, 0], [1, 0, 0]), "carriage": part(["Steel_carriage"], "slide", [.06, .75, 0], [1, 0, 0]), "tailstock": part(["Steel_tailstock"], "slide", [.63, .75, 0], [1, 0, 0])}}


@piece("assembly_line")
def assembly_line():
    # roller line 3.2 m long with a work station; no goods
    F, W, D = "#a7abae", "#c6c8c6", "#5d636a"
    frame = [bx("rail", -1.6, 1.6, .69, .78, .25, .29, F, mirror="z", round=.01),
             bx("leg", 1.44, 1.51, .03, .70, .225, .285, F, mirror="xz"), bx("foot", 1.42, 1.53, 0, .04, .20, .31, D, mirror="xz", round=.01),
             bx("leg2", .66, .73, .03, .70, .225, .285, F, mirror="xz"), bx("foot2", .64, .75, 0, .04, .20, .31, D, mirror="xz", round=.01),
             bx("cross", 1.45, 1.50, .24, .30, -.26, .26, F, mirror="x"), bx("cross2", .67, .72, .24, .30, -.26, .26, F, mirror="x"), bx("brace", .69, 1.48, .24, .29, .23, .27, F, mirror="xz")]
    rollers = [grp("rollers", [cyl("r", [0, .755, 0], .038, .53, LIGHT, axis="z", round=.008)], repeat=lin(27, sx=.118))]
    cab = [bx("low", -.62, .02, .05, .66, -.30, .33, W, round=.015), bx("foot", -.60, -.54, 0, .06, .25, .31, D, round=.01), bx("foot2", -.06, 0, 0, .06, .25, .31, D, round=.01),
           bx("foot3", -.60, -.54, 0, .06, -.28, -.22, D, round=.01), bx("foot4", -.06, 0, 0, .06, -.28, -.22, D, round=.01),
           bx("post", -.62, -.55, .64, 1.34, .28, .35, W), bx("post2", -.05, .02, .64, 1.34, .28, .35, W), bx("post3", -.62, -.55, .64, 1.34, -.35, -.28, W), bx("post4", -.05, .02, .64, 1.34, -.35, -.28, W),
           bx("side", -.62, .02, .63, .69, .29, .35, W), bx("side2", -.62, .02, .63, .69, -.35, -.29, W),
           bx("hood", -.64, .04, 1.32, 1.50, -.37, .37, W, round=.015), bx("door", -.53, -.07, .12, .56, .326, .345, F, round=.008), cyl("handle", [-.12, .36, .35], .014, .07, D, round=.004)]
    tool = [cyl("motor", [-.30, 1.57, 0], .085, .16, D, round=.02), ball("dome", [-.30, 1.65, 0], [.13, .09, .13], D),
            rod("ram", (-.30, 1.34, 0), (-.30, 1.10, 0), .035, STEEL), bx("headb", -.39, -.21, 1.02, 1.12, -.08, .08, D, round=.015), cyl("noz", [-.34, .98, 0], .022, .10, STEEL), cyl("noz2", [-.25, .98, 0], .022, .10, STEEL)]
    ctrl = [bx("box", .12, .52, .55, 1.38, -.54, -.34, W, round=.02), bx("stem", .22, .42, 0, .57, -.50, -.38, D, round=.01), bx("tie", -.02, .14, .40, .48, -.34, -.28, D), bx("tie2", .12, .25, .40, .48, -.42, -.28, D),
            bx("panel", .17, .47, .92, 1.28, -.35, -.33, D, round=.006),
            grp("btn", [cyl("b", [0, 0, 0], .022, .025, LIGHT, axis="z", round=.006)], at=[.32, 1.14, -.33], repeat=lin(3, 2, sx=.085, sy=.09)), cyl("stop", [.32, .99, -.325], .04, .035, RED, axis="z", round=.012),
            rod("pole", (.32, 1.37, -.44), (.32, 1.48, -.44), .016, D)]
    lamps = [cyl("red", [.32, 1.60, -.44], .038, .065, RED, round=.008), cyl("amber", [.32, 1.535, -.44], .038, .065, "#cc9a3c", round=.008), cyl("green", [.32, 1.47, -.44], .038, .065, "#4f8f58", round=.008), cyl("capl", [.32, 1.64, -.44], .03, .025, D, round=.008)]
    return "Assembly line: roller table through a work station with tool head, control cabinet with signal tower", [
        layer("Steel", "steel", frame+cab, hollow=True, finish="painted"), layer("Steel_rollers", "steel", rollers, hollow=True), layer("Steel_tool", "steel", tool, finish="painted"),
        layer("Steel_control", "steel", ctrl, hollow=True, finish="painted"), layer("Plastic", "plastic", lamps)], {"parts": {"tool": part(["Steel_tool"], "slide", [-.3, 1.2, 0], [0, 1, 0])}}


@piece("hydraulic_press")
def hydraulic_press():
    # workshop H-frame press: .95 wide, 1.95 high
    F, D = "#858d95", "#62696f"
    def channel(n, x):
        return grp(n, [bx("c", x-.045, x+.045, .06, 1.66, -.075, .075, F, round=.006), bx("web", x-.022, x+.022, 0, 1.7, .045, .12, F, mode="sub"),
                       grp("holes", [cyl("h", [0, 0, 0], .014, .4, F, axis="z")], at=[x, .56, 0], mode="sub", repeat=lin(1, 4, sy=.12))])
    frame = [channel("upl", -.36), channel("upr", .36),
             bx("runner", .30, .42, 0, .07, -.36, .36, F, mirror="x", round=.01), bx("tie", -.34, .34, .10, .17, -.04, .04, F)]
    beams = []
    for n, y0, y1 in (("top", 1.48, 1.62), ("bed", .66, .80), ("low", .46, .56)):
        beams += [bx(n+"f", -.45, .45, y0, y1, .075, .12, F, mirror="z", round=.006), bx(n+"flt", -.45, .45, y1-.022, y1, .075, .15, F, mirror="z"), bx(n+"flb", -.45, .45, y0, y0+.022, .075, .15, F, mirror="z")]
    beams += [cyl("bolt", [.36, 1.55, .125], .022, .02, LIGHT, axis="z", mirror="x", round=.004), cyl("pin", [.36, .73, .125], .026, .03, LIGHT, axis="z", mirror="x", round=.006),
              bx("saddle", -.11, .11, 1.52, 1.60, -.10, .10, D, round=.01)]
    cylr = [cyl("barrel", [0, 1.74, 0], .10, .34, F, round=.015), cyl("cap", [0, 1.92, 0], .115, .05, D, round=.012), cyl("gland", [0, 1.47, 0], .09, .09, D, round=.012)]
    ram = [cyl("rod", [0, 1.33, 0], .055, .24, LIGHT, round=.006), cyl("nose", [0, 1.18, 0], .075, .10, STEEL, round=.012), bx("tag", -.075, .075, 1.25, 1.29, -.075, .075, COPPER, round=.008)]
    table = [bx("plate", -.27, .27, .795, .845, -.19, .19, D, round=.008), grp("vee", [bx("block", -.20, -.06, .84, .92, -.14, .14, "#8a7463", round=.008), bx("block2", .06, .20, .84, .92, -.14, .14, "#8a7463", round=.008),
             bx("notch", -.3, .3, .89, .95, -.035, .035, "#8a7463", mode="sub")])]
    pump = [bx("box", .39, .53, .92, 1.22, -.08, .10, MID, round=.02), cyl("btn", [.49, 1.12, .10], .025, .03, RED, axis="z", round=.008), cyl("btn2", [.49, 1.03, .10], .02, .025, DARK, axis="z", round=.006), rod("handle", (.52, .98, .02), (.66, 1.06, .02), .016, DARK)]
    hose = [bent("hose", [(.02, 1.93, 0), (.10, 2.02, 0), (.28, 1.98, 0), (.46, 1.72, 0), (.47, 1.20, 0)], .015, BLACK, f=.12, seg=5), bent("hose2", [(.48, .93, 0), (.48, .62, 0), (.40, .50, .02)], .015, BLACK, f=.09)]
    return "Hydraulic press: H frame of channel posts and double beams, cylinder and ram over a bed with V blocks, pump box", [
        layer("Steel", "steel", frame+beams+cylr+pump, hollow=True, finish="painted"), layer("Steel_ram", "steel", ram), layer("Iron", "iron", table), layer("Rubber", "rubber", hose)], {
        "parts": {"ram": part(["Steel_ram"], "slide", [0, 1.3, 0], [0, 1, 0])}}


@piece("furnace")
def furnace():
    # workshop furnace: cabinet .7 x 1.2 x .65 on feet, flue to 1.9 m
    G, D, P_ = "#a5a9a8", "#5f6466", "#b98a63"
    cab = [bx("body", -.42, .28, .08, 1.24, -.30, .30, G, round=.022), bx("top", -.44, .30, 1.22, 1.265, -.32, .32, G, round=.012),
           bx("recess_u", -.36, .08, .74, 1.14, .27, .4, G, mode="sub", round=.012), bx("recess_l", -.36, .08, .18, .64, .27, .4, G, mode="sub", round=.012),
           grp("louvre", [bx("v", .26, .4, -.010, .010, -.12, .12, G, mode="sub", round=.006)], at=[0, .36, 0], mode="sub", repeat=lin(1, 6, sy=.045)),
           grp("louvre2", [bx("v", .14, .24, -.007, .007, .28, .4, G, mode="sub", round=.004)], at=[0, .98, 0], mode="sub", repeat=lin(1, 5, sy=.03)),
           bx("leg", .19, .27, 0, .10, .21, .29, D, round=.008), bx("leg2", -.41, -.33, 0, .10, .21, .29, D, round=.008), bx("leg3", .19, .27, 0, .10, -.29, -.21, D, round=.008), bx("leg4", -.41, -.33, 0, .10, -.29, -.21, D, round=.008)]
    parts = {}
    for n, y0, y1 in (("upper", .745, 1.135), ("lower", .185, .635)):
        m = (y0+y1)/2
        parts[n] = [bx("leaf", -.355, .075, y0, y1, .27, .325, D, round=.012), bx("field", -.31, .03, y0+.045, y1-.045, .312, .36, D, mode="sub", round=.006),
                    bx("panel", -.30, .02, y0+.055, y1-.055, .30, .33, D, round=.008), bx("plate", -.22, -.06, m-.05, m+.06, .32, .342, P_, round=.006),
                    cyl("hinge", [-.37, y0+.08, .32], .022, .08, BLACK, round=.005), cyl("hinge2", [-.37, y1-.08, .32], .022, .08, BLACK, round=.005),
                    bx("latch", .02, .10, m-.02, m+.02, .32, .36, BLACK, round=.008), cyl("knob", [.055, m-.04, .345], .018, .09, BLACK, round=.008)]
    flue = [cyl("collar", [-.08, 1.29, -.02], .135, .06, LIGHT, round=.008), bent("elbow", [(-.08, 1.25, -.02), (-.08, 1.56, -.02), (.16, 1.66, -.02)], .11, STEEL, f=.18, seg=7),
            rod("mouth", (.12, 1.643, -.02), (.19, 1.672, -.02), .128, LIGHT, round_=.006), torus("band", [-.08, 1.40, -.02], .11, .012, LIGHT)]
    pipe = [bent("stack", [(.24, .52, -.18), (.50, .58, -.18), (.50, .95, -.18), (.50, 1.85, -.18)], .095, STEEL, f=.22, seg=7),
            torus("j1", [.50, .80, -.18], .096, .012, LIGHT), torus("j2", [.50, 1.50, -.18], .096, .012, LIGHT), torus("lip", [.50, 1.85, -.18], .09, .016, LIGHT),
            cyl("bore", [.50, 1.85, -.18], .072, .16, DARK, mode="sub"), cyl("flange", [.29, .53, -.18], .125, .04, LIGHT, axis="x", round=.008)]
    return "Furnace: steel cabinet with two firing doors, vent louvres, elbow flue and a standing stack", [
        layer("Steel", "steel", cab, hollow=True, finish="painted"), layer("Iron_door_1", "iron", parts["upper"], hollow=True), layer("Iron_door_2", "iron", parts["lower"], hollow=True),
        layer("Steel_flue", "steel", flue+pipe, hollow=True)], {
        "parts": {"door_1": part(["Iron_door_1"], "hinge", [-.37, .94, .32], [0, 1, 0]), "door_2": part(["Iron_door_2"], "hinge", [-.37, .41, .32], [0, 1, 0])},
        "sockets": {"flame": {"for": "fire", "at": [-.14, .3, .05], "size": .3}, "smoke": {"for": "smoke", "at": [.50, 1.87, -.18], "size": .15}}}


@piece("boiler")
def boiler():
    # horizontal boiler: drum 1.5 long, .76 across, on a skid; 1.6 m to the top of the fittings
    C, D, K = "#aaafb2", "#6a7076", "#c08a5c"
    r, cy = .38, .66
    drum = [xl("drum", 0, cy, 0, [[.12, -.77], [.27, -.74], [.35, -.69], [r, -.61], [r, .61], [.35, .69], [.27, .74], [.12, .77]], C),
            torus("seam", [-.55, cy, 0], r, .012, C, axis="x"), torus("seam2", [.55, cy, 0], r, .012, C, axis="x"),
            xl("hatch", -.80, cy, 0, [[.10, 0], [.13, .012], [.13, .05]], D), cyl("stub", [-.83, cy, 0], .04, .06, D, axis="x", round=.008),
            cyl("tap", [-.62, cy-.12, .36], .03, .1, BRASS, axis="z", round=.006)]
    skid = [bx("rail", -.72, .72, 0, .08, .24, .32, D, mirror="z", round=.01), bx("cross", .50, .60, 0, .08, -.28, .28, D, mirror="x"),
            bx("post", .46, .56, .06, .42, .18, .26, D, mirror="xz"), grp("saddle", [bx("s", .44, .58, .22, .44, -.27, .27, D), cyl("cut", [.51, cy, 0], r-.01, .3, D, axis="x", mode="sub")], mirror="x")]
    def gauge(n, x, y, z, R):
        return [cyl(n+"case", [x, y, z], R, .06, BRASS, axis="z", round=.014)], [cyl(n+"face", [x, y, z+.028], R*.76, .014, "#eae7da", axis="z"),
                rod(n+"needle", (x, y, z+.038), (x+R*.4, y+R*.42, z+.038), R*.08, DARK), cyl(n+"pin", [x, y, z+.038], R*.12, .01, DARK, axis="z")]
    brass, faces = [], []
    for n, x, y, z, R in (("g1", -.45, 1.33, .06, .12), ("g2", -.24, 1.17, .10, .065), ("g3", .16, 1.28, .04, .08), ("g4", .46, 1.40, .0, .075)):
        a, b = gauge(n, x, y, z, R); brass += a + [rod(n+"stem", (x, .98, z-.01), (x, y-R*.8, z-.01), .022, BRASS), cyl(n+"nip", [x, 1.05, z-.01], .038, .035, BRASS, round=.006)]; faces += b
    brass += [rod("valve", (.33, 1.0, -.02), (.33, 1.24, -.02), .035, BRASS), cyl("vcap", [.33, 1.25, -.02], .055, .035, BRASS, round=.008), rod("cross1", (-.54, 1.09, .05), (-.24, 1.09, .09), .022, BRASS)]
    pipes = [bent("main", [(.0, 1.0, -.08), (.0, 1.20, -.08), (.79, 1.20, -.08), (.80, .20, -.08), (.80, .20, .30), (.55, .20, .30)], .026, K, f=.07),
             bent("low", [(.20, .40, .33), (.20, .20, .34), (.55, .20, .34), (.55, .20, .28)], .022, K, f=.05),
             bent("front", [(.45, .93, .26), (.45, .93, .40), (.45, .42, .40), (.66, .25, .34), (.66, .20, .28)], .02, K, f=.07),
             rod("branch", (.79, .72, -.08), (.93, .72, -.08), .022, K), rod("union", (.45, .92, .20), (.45, .92, .32), .035, K),
             rod("pipe_base", (.22, .40, .28), (.22, .46, .28), .034, K), cyl("cock", [.45, .68, .40], .04, .07, BRASS, round=.008), cyl("cock2", [.30, .65, .38], .035, .08, BRASS, axis="z", round=.006),
             rod("sight", (.30, .65, .40), (.45, .65, .40), .016, BRASS)]
    valve = wheel("red", .945, .72, -.08, .075, .014, RED, spokes=4, hub=.022, axis="x")
    small = [cyl("g_case", [.33, .28, .375], .065, .045, BRASS, axis="z", round=.012)]; faces.append(cyl("g_face", [.33, .28, .398], .048, .012, "#eae7da", axis="z"))
    small.append(rod("g_in", (.33, .2, .34), (.33, .28, .36), .02, BRASS))
    return "Boiler: riveted drum with domed ends on a skid, pressure gauges, copper pipes and a red valve wheel", [
        layer("Steel", "steel", drum, hollow=True), layer("Iron", "iron", skid), layer("Brass", "brass", brass+small), layer("Ceramic_dial", "ceramic", faces),
        layer("Copper", "copper", pipes), layer("Iron_wheel", "iron", valve, finish="painted")], {"parts": {"wheel": part(["Iron_wheel"], "spin", [.945, .72, -.08], [1, 0, 0])}}


@piece("steam_engine")
def steam_engine():
    # stationary engine 2.1 m long, flywheel 1.1 m, chimney to 1.55 m
    I, D, W, B = "#5e6268", "#404348", "#8a5238", BRASS
    bed = [bx("wood", -1.05, 1.05, 0, .11, -.38, .38, W, round=.015), bx("moulding", -1.01, 1.01, .10, .145, -.34, .34, W, round=.012),
           grp("panels", [bx("p", -.18, .18, .03, .085, .372, .4, W, mode="sub", round=.008)], mode="sub", repeat=lin(4, sx=.46))]
    frame = [bx("sole", -.96, .96, .14, .20, -.28, .28, D, round=.012),
             poly("saddle", [(-.90, .19), (-.34, .19), (-.42, .42), (-.82, .42)], -.14, .14, I, soft=.02),
             poly("aframe_f", [(.30, .19), (.86, .19), (.64, .72), (.52, .72)], .03, .09, I, soft=.015),
             poly("aframe_b", [(.30, .19), (.86, .19), (.64, .72), (.52, .72)], -.27, -.21, I, soft=.015),
             cyl("bear", [.58, .71, .06], .085, .09, I, axis="z", round=.012), cyl("bear2", [.58, .71, -.24], .085, .09, I, axis="z", round=.012),
             bx("guide", -.20, .20, .19, .44, -.02, .14, I, round=.015), bx("gslot", -.16, .16, .25, .38, -.1, .3, I, mode="sub", round=.02),
             bx("guidetop", -.24, .24, .43, .49, .0, .14, I, round=.01)]
    pot = [xl("drum", -.62, .56, 0, [[.23, -.30], [.24, -.27], [.21, -.25], [.21, .22], [.24, .24], [.24, .28]], D),
           xl("cover", -.95, .56, 0, [[.10, 0], [.19, .02], [.19, .04]], I), cyl("boss", [-.965, .56, 0], .055, .06, B, axis="x", round=.012),
           grp("bolts", [cyl("b", [0, 0, 0], .017, .05, B, axis="x", round=.004)], at=[-.93, .56, 0], repeat={"radial": 10, "radius": .15, "axis": "x"}),
           bx("chest", -.48, -.28, .54, .82, -.06, .14, I, round=.03),
           cyl("chimfoot", [-.70, .80, 0], .10, .08, I, round=.012), cyl("chimney", [-.70, 1.12, 0], .068, .68, D), cyl("chimrim", [-.70, 1.48, 0], .105, .06, I, round=.02), torus("chimband", [-.70, .96, 0], .07, .012, I),
           cyl("chimbore", [-.70, 1.5, 0], .058, .2, BLACK, mode="sub")]
    brass = [cyl("lub_foot", [-.36, .84, .04], .07, .05, B, round=.01), cyl("lub", [-.36, .93, .04], .05, .15, B, round=.014), cyl("lub_cap", [-.36, 1.02, .04], .065, .035, B, round=.012),
             lathe("finial", [-.36, 1.03, .04], [[.025, 0], [.012, .04], [.022, .07], [.006, .10]], B),
             bent("steam", [(-.40, .90, .04), (-.55, .90, .15), (-.60, .72, .19)], .022, B, f=.07), bent("oil", [(-.33, .90, .06), (-.15, .80, .12), (-.10, .46, .10)], .018, B, f=.08)]
    motion = [rod("piston", (-.34, .34, .17), (.02, .42, .17), .028, STEEL), rod("piston_in", (-.45, .56, .12), (-.30, .34, .17), .035, STEEL),
              bx("cross", -.02, .10, .38, .47, .13, .21, STEEL, round=.012), rod("conrod", (.04, .42, .17), (.58, .55, .17), .032, STEEL), cyl("bigend", [.58, .55, .17], .055, .07, STEEL, axis="z", round=.012),
              cyl("smallend", [.04, .42, .15], .045, .09, B, axis="z", round=.012)]
    fly = [*wheel("fly", .58, .71, -.09, .50, .048, I, spokes=6, hub=.10), torus("flyface", [.58, .71, -.09], .46, .025, D, axis="z"),
           rod("shaft", (.58, .71, -.31), (.58, .71, .17), .035, STEEL), cyl("collar", [.58, .71, .125], .06, .04, B, axis="z", round=.01),
           rod("crank", (.58, .71, .16), (.58, .55, .16), .045, D, round_=.012)]
    return "Steam engine: cylinder with chimney and brass lubricator, rods and crank, big spoked flywheel on a wooden bed", [
        layer("Lumber", "lumber", bed, finish="varnished"), layer("Cast_iron", "cast_iron", frame+pot, hollow=True), layer("Brass", "brass", brass), layer("Steel_rods", "steel", motion), layer("Cast_iron_wheel", "cast_iron", fly, rough=.45)], {
        "parts": {"flywheel": part(["Cast_iron_wheel"], "spin", [.58, .71, -.09], [0, 0, 1])},
        "sockets": {"smoke": {"for": "smoke", "at": [-.70, 1.52, 0], "size": .11}}}


@piece("jet_engine")
def jet_engine():
    # turbofan on a stand: intake 1.7 m across at +z, 2.9 m long, 2.15 m high
    C, D, F, K = "#b4b9bd", "#6d737a", "#787f88", "#a48a66"
    cy = 1.30
    duct = [zl("case", 0, cy, .30, [[.74, 0], [.78, .10], [.80, .35], [.82, .75], [.85, .93], [.83, 1.02], [.79, 1.05]], C),
            cyl("bore", [0, cy, .85], .725, 1.4, D, axis="z", mode="sub"),
            torus("lip", [0, cy, 1.34], .775, .04, LIGHT, axis="z"), torus("flange1", [0, cy, .92], .815, .022, D, axis="z"), torus("flange2", [0, cy, .62], .80, .018, LIGHT, axis="z"), torus("flange3", [0, cy, .34], .75, .03, D, axis="z")]
    vanes = [grp("vanes", [box("v", [0, 0, 0], [.035, .50, .09], D)], at=[0, cy, .50], repeat={"radial": 9, "radius": .51, "axis": "z"})]
    fan = [grp("blades", [box("b", [0, 0, 0], [.17, .54, .028], F, round=.012, rotate=[0, 42, 0])], at=[0, cy, 1.07], repeat={"radial": 22, "radius": .44, "axis": "z"}),
           cyl("disc", [0, cy, 1.04], .22, .14, D, axis="z", round=.02), zl("spinner", 0, cy, 1.09, [[.21, 0], [.19, .07], [.12, .20], [.05, .28], [.008, .31]], DARK), cyl("shaft", [0, cy, .76], .09, .50, D, axis="z")]
    core = [zl("core", 0, cy, -1.20, [[.30, 0], [.36, .06], [.38, .30], [.50, .42], [.52, .78], [.45, .86], [.36, .95], [.34, 1.45], [.48, 1.52], [.48, 1.70]], D),
            *[torus(f"r{i}", [0, cy, z], R, t, c, axis="z") for i, (z, R, t, c) in enumerate(((-.82, .51, .028, C), (-.62, .53, .022, C), (-.46, .50, .03, LIGHT), (-.20, .355, .025, K), (-.02, .35, .025, LIGHT), (.15, .36, .03, K), (-1.12, .37, .025, LIGHT)))],
            zl("nozzle", 0, cy, -1.45, [[.20, 0], [.29, .27]], MID), cyl("noz_bore", [0, cy, -1.44], .16, .2, BLACK, axis="z", mode="sub"), zl("plug", 0, cy, -1.55, [[.015, 0], [.13, .22]], D)]
    core += [grp("lugs", [box("l", [0, 0, 0], [.07, .07, .26], MID, round=.015)], at=[0, cy, -.66], repeat={"radial": 12, "radius": .525, "axis": "z"})]
    pipes = []
    for i, a in enumerate((20, 70, 125, 200, 330)):
        u, v = cs(a), sn(a)
        pipes.append(bent(f"pipe{i}", [(u*.36, cy+v*.36, .33), (u*.44, cy+v*.44, .12), (u*.41, cy+v*.41, -.22), (u*.55, cy+v*.55, -.50), (u*.51, cy+v*.51, -.85)], .022, K, f=.1))
    stand = [bx("rail", .46, .56, 0, .10, -1.05, 1.0, D, mirror="x", round=.012), bx("cross", -.55, .55, .0, .09, .86, .96, D), bx("cross2", -.55, .55, 0, .09, -.98, -.88, D),
             bx("post", .47, .55, .08, .78, .62, .70, D, mirror="x"), bx("post2", .47, .55, .08, 1.02, -.66, -.58, D, mirror="x"),
             bx("beam", .47, .55, .46, .54, -.66, .68, D, mirror="x"),
             rod("arm", (.51, .76, .66), (.44, .80, .66), .045, D), rod("arm2", (.51, .99, -.62), (.34, 1.08, -.62), .045, D)]
    return "Jet engine on a stand: intake lip, twenty-two fan blades with spinner, ringed core with pipes, exhaust cone", [
        layer("Aluminium", "aluminium", duct, hollow=True), layer("Steel", "steel", core+vanes, hollow=True), layer("Steel_fan", "steel", fan, rough=.3), layer("Brass", "brass", pipes), layer("Steel_stand", "steel", stand, finish="painted")], {
        "parts": {"fan": part(["Steel_fan"], "spin", [0, cy, 1.07], [0, 0, 1])}}


@piece("car_engine")
def car_engine():
    # V8 on a rolling stand: .9 wide, 1.25 high, 1.0 long; pulleys at +z
    A, D, K, H = "#b4b7b9", "#83878d", "#52565c", "#ced0d1"
    block = [bx("crank", -.19, .19, .44, .68, -.36, .30, A, round=.04), bx("pan", -.15, .15, .34, .46, -.30, .24, D, round=.035),
             bx("front_cover", -.17, .17, .46, .86, .27, .33, A, round=.025),
             bx("valley", -.13, .13, .64, .86, -.33, .28, D, round=.02)]
    for s in (-1, 1):
        def bank(n, u0, u1, v0, v1, z0, z1, c, r, s=s):
            # box in the frame of a cylinder bank leaning 40 degrees
            um, vm = (u0+u1)/2, (v0+v1)/2
            x = s*(um*cs(40) + vm*sn(40)); y = .58 - um*sn(40) + vm*cs(40)
            return box(n, [x, y, (z0+z1)/2], [u1-u0, v1-v0, z1-z0], c, round=r, rotate=[0, 0, -40*s])
        block += [bank(f"cyl{s}", -.10, .10, .02, .24, -.34, .27, A, .025), bank(f"head{s}", -.115, .115, .23, .34, -.35, .28, H, .022),
                  bank(f"gasket{s}", -.12, .12, .222, .24, -.355, .285, D, .005)]
    covers = []
    for s in (-1, 1):
        def bank(n, u, v, z, size, c, r, s=s):
            x = s*(u*cs(40) + v*sn(40)); y = .58 - u*sn(40) + v*cs(40)
            return box(n, [x, y, z], size, c, round=r, rotate=[0, 0, -40*s])
        covers += [bank(f"cover{s}", 0, .365, -.035, [.17, .08, .60], K, .03), *[bank(f"coil{s}{i}", .01, .41, -.24+i*.14, [.07, .05, .06], D, .012) for i in range(4)]]
    intake = [bx("plenum", -.16, .16, .93, 1.05, -.30, .20, K, round=.045), bx("lid", -.11, .11, 1.035, 1.09, -.24, .14, K, round=.022),
              bx("rib", .035, .06, 1.08, 1.105, -.20, .10, D, mirror="x", round=.008),
              bx("neck", -.08, .08, .84, .95, -.20, .12, K, round=.02), cyl("throttle", [0, .985, .24], .065, .12, D, axis="z", round=.012)]
    heads = []
    for s in (-1, 1):
        for i, z in enumerate((-.25, -.10, .05, .20)):
            heads.append(bent(f"runner{s}{i}", [(s*.27, .73, z), (s*.39, .72, z), (s*.39, .55, z*.6-.08), (s*.30, .49, -.20)], .032, H, f=.09, seg=5))
        heads += [rod(f"coll{s}", (s*.30, .49, -.22), (s*.27, .44, -.44), .052, H, round_=.012), bx(f"flange{s}", s*.255-.012, s*.255+.012, .69, .77, -.30, .25, D, round=.006)]
    pulleys, belt = [], []
    for n, x, y, R in (("crankp", 0, .50, .105), ("alt", .235, .74, .065), ("pump", -.02, .74, .075), ("idler", -.22, .66, .058)):
        pulleys += [cyl(n, [x, y, .37], R, .05, D, axis="z", round=.01), cyl(n+"hub", [x, y, .40], R*.45, .03, H, axis="z", round=.008),
                    torus(n+"lip", [x, y, .394], R*.82, .008, H, axis="z")]
    def span(n, a, b): return rod(n, (*a, .37), (*b, .37), .014, K)
    belt = [span("b1", (.09, .445), (.29, .71)), span("b2", (.27, .795), (.0, .815)), span("b3", (-.05, .808), (-.255, .705)), span("b4", (-.265, .63), (-.07, .42))]
    acc = [cyl("altbody", [.235, .74, .29], .085, .12, H, axis="z", round=.02), rod("altarm", (.13, .66, .27), (.23, .74, .29), .03, D),
           rod("idarm", (-.13, .60, .29), (-.22, .66, .32), .03, D), cyl("pumpbody", [-.02, .74, .33], .055, .05, A, axis="z"),
           cyl("idhub", [-.22, .66, .34], .025, .06, D, axis="z"), cyl("althub", [.235, .74, .35], .025, .04, D, axis="z"), cyl("crankhub", [0, .50, .34], .04, .05, D, axis="z"),
           cyl("filter", [.22, .50, .12], .055, .13, K, axis="x", round=.012)]
    stand = [bx("rail", .30, .36, .09, .15, -.48, .48, K, mirror="x", round=.01), bx("cross", -.35, .35, .09, .15, .40, .46, K), bx("cross2", -.35, .35, .09, .15, -.46, -.40, K),
             bx("post", .28, .33, .13, .42, .09, .15, K, mirror="x"), bx("post2", .28, .33, .13, .42, -.25, -.19, K, mirror="x"),
             bx("mount", .16, .33, .40, .46, .09, .15, K, mirror="x"), bx("mount2", .16, .33, .40, .46, -.25, -.19, K, mirror="x"),
             bx("fork", .305, .355, .05, .10, .42, .47, D, mirror="xz")]
    casters = [cyl("caster", [.33, .045, .445], .045, .045, K, axis="x", mirror="xz", round=.012), cyl("axle", [.33, .045, .445], .016, .06, STEEL, axis="x", mirror="xz")]
    return "V8 engine on a rolling stand: two leaning cylinder banks, black covers and intake, header pipes, belt and pulleys", [
        layer("Aluminium", "aluminium", block+acc, rough=.45, hollow=True), layer("Plastic", "plastic", covers+intake, rough=.45, hollow=True), layer("Stainless_steel", "stainless_steel", heads),
        layer("Steel_pulleys", "steel", pulleys), layer("Rubber", "rubber", belt), layer("Steel_stand", "steel", stand, finish="painted"), layer("Rubber_casters", "rubber", casters)], {
        "parts": {"pulleys": part(["Steel_pulleys"], "spin", [0, .50, .37], [0, 0, 1])}}


@piece("turbine")
def turbine():
    # steam/pump turbine set on a skid: 2.1 m long along z, casing at +z, 1.25 m high
    C, B, D, S_ = "#a5abaf", "#7d96ab", "#5b6e80", "#6f8495"
    cy = .60
    skid = [bx("rail", .28, .38, 0, .14, -1.05, 1.05, S_, mirror="x", round=.008), bx("web", .36, .42, .03, .11, -1.1, 1.1, S_, mirror="x", mode="sub"),
            bx("end", -.34, .34, .02, .12, .93, 1.02, S_), bx("end2", -.34, .34, .02, .12, -1.02, -.93, S_), bx("mid", -.34, .34, .02, .12, -.05, .05, S_),
            bx("deck", -.34, .34, .12, .16, -1.0, 1.0, S_, round=.008)]
    casing = [zl("volute", 0, cy, .50, [[.26, 0], [.34, .03], [.36, .10], [.36, .24], [.31, .30]], C),
              zl("cover", 0, cy, .78, [[.25, 0], [.25, .05], [.15, .09], [.13, .20]], C),
              cyl("flange", [0, cy, 1.0], .175, .06, C, axis="z", round=.01), cyl("eye", [0, cy, 1.05], .085, .14, DARK, axis="z", mode="sub"), torus("lipf", [0, cy, 1.03], .12, .014, LIGHT, axis="z"),
              torus("split", [0, cy, .66], .36, .022, C, axis="z"),
              grp("bolts", [cyl("b", [0, 0, 0], .022, .07, D, axis="z", round=.006)], at=[0, cy, .79], repeat={"radial": 10, "radius": .29, "axis": "z"}),
              grp("bolts2", [cyl("b", [0, 0, 0], .015, .07, D, axis="z", round=.004)], at=[0, cy, 1.02], repeat={"radial": 8, "radius": .14, "axis": "z"}),
              cyl("neck", [0, 1.0, .65], .11, .28, C), cyl("oflange", [0, 1.15, .65], .175, .06, C, round=.01), cyl("obore", [0, 1.16, .65], .085, .16, DARK, mode="sub"), torus("lipo", [0, 1.18, .65], .12, .014, LIGHT),
              bx("pedestal", -.22, .22, .14, .36, .54, .76, C, round=.025)]
    bearing = [cyl("house", [0, cy, .34], .17, .34, C, axis="z", round=.03), bx("bfoot", -.16, .16, .14, .50, .26, .42, C, round=.02), torus("bring", [0, cy, .26], .17, .018, LIGHT, axis="z"), cyl("oilcup", [0, cy+.19, .36], .03, .08, BRASS, round=.008)]
    coupling = [cyl("shaft", [0, cy, .06], .06, .34, STEEL, axis="z"), cyl("disc1", [0, cy, .13], .21, .06, D, axis="z", round=.012), cyl("hubc", [0, cy, .06], .16, .09, STEEL, axis="z", round=.01), cyl("disc2", [0, cy, -.01], .22, .06, D, axis="z", round=.012),
                grp("cb", [cyl("b", [0, 0, 0], .02, .09, LIGHT, axis="z", round=.005)], at=[0, cy, .13], repeat={"radial": 8, "radius": .165, "axis": "z"})]
    motor = [cyl("body", [0, cy, -.52], .29, .72, B, axis="z", round=.03), cyl("endf", [0, cy, -.12], .26, .12, D, axis="z", round=.03), zl("endb", 0, cy, -1.02, [[.20, 0], [.29, .05], [.31, .08], [.31, .16]], B),
             grp("fins", [torus("f", [0, 0, 0], .292, .013, B, axis="z")], at=[0, cy, -.52], repeat=lin(1, 1, 9, 0, 0, .065)),
             bx("tbox", -.14, .14, cy+.25, cy+.43, -.54, -.28, C, round=.015), bx("tlid", -.155, .155, cy+.42, cy+.46, -.555, -.265, C, round=.008), bx("plate", .283, .30, cy-.02, cy+.07, -.60, -.46, BRASS, round=.006),
             bx("mfoot", -.24, .24, .14, .36, -.30, -.18, D, round=.015), bx("mfoot2", -.24, .24, .14, .36, -.86, -.74, D, round=.015)]
    return "Turbine set: bolted casing with inlet and outlet flanges, bearing housing, coupling and ribbed drive motor on a channel skid", [
        layer("Steel_skid", "steel", skid, finish="painted"), layer("Cast_iron", "cast_iron", casing+bearing, hollow=True, rough=.45), layer("Steel_coupling", "steel", coupling), layer("Steel_motor", "steel", motor, hollow=True, finish="painted")], {
        "parts": {"coupling": part(["Steel_coupling"], "spin", [0, cy, .06], [0, 0, 1])}}


run(__file__)
