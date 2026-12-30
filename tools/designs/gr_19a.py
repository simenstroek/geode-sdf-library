"""Grow sheet 19, rows 1-2: kitchen things."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

ST, CHR, BLK, DK = "#c3c6c8", "#d9dcde", "#2b2b2d", "#47484b"


def ecyl(n, x, y0, y1, z, w, d, c, **k):
    """Upright elliptic cylinder w wide, d deep."""
    return S("cylinder", n, P(x, (y0+y1)/2, z), P(w, y1-y0, d), c, **k)


def arch(n, pts, r, c, **k):
    return bent(n, pts, r, c, f=.04, seg=4, **k)


@piece("slow_cooker")
def slow_cooker():
    # oval, 41 cm over the handles, 28 cm high, 28 cm deep
    pot = [ecyl("shell", 0, .035, .19, 0, .34, .26, ST, round=.12), ecyl("inside", 0, .06, .3, 0, .31, .23, DK, mode="sub")]
    base = [grp("base", [ecyl("ring", 0, .012, .05, 0, .345, .265, BLK, round=.3), ecyl("in", 0, .034, .1, 0, .31, .23, BLK, mode="sub")]),
            ecyl("foot", .105, 0, .02, .07, .035, .035, BLK, mirror="xz")]
    crock = [grp("crock", [ecyl("rim", 0, .175, .212, 0, .355, .275, BLK, round=.35), ecyl("in", 0, .07, .3, 0, .312, .232, BLK, mode="sub")]),
             grp("liner", [ecyl("wall", 0, .06, .19, 0, .316, .236, BLK), ecyl("in", 0, .072, .3, 0, .295, .215, BLK, mode="sub")])]
    ears = [grp("handle", [bx("plate", .158, .212, .148, .178, -.055, .055, BLK, round=.5), bx("grip", .172, .196, .13, .2, -.028, .028, BLK, mode="sub")], mirror="x")]
    front = [cyl("dial", [0, .098, .133], .027, .022, BLK, axis="z", round=.25), bx("grip", -.006, .006, .076, .12, .138, .154, BLK, round=.5)]
    mark = [bx("mark", -.0025, .0025, .102, .12, .152, .157, "#e8e8e8"), ball("tick", [.04, .12, .128], .008, BLK), ball("tick2", [-.04, .12, .128], .008, BLK)]
    glass = [grp("dome", [ball("out", [0, .198, 0], [.325, .11, .245], "#aebfc2"), ball("in", [0, .198, 0], [.31, .096, .23], "#aebfc2", mode="sub"), bx("cut", -.2, .2, .209, .3, -.2, .2, "#aebfc2", mode="intersect")])]
    rim = [grp("lidring", [ecyl("o", 0, .207, .22, 0, .312, .232, ST, round=.4), ecyl("i", 0, .19, .24, 0, .29, .21, ST, mode="sub")])]
    knob = [lathe("knob", [0, .248, 0], [[.024, 0], [.016, .008], [.014, .016], [.029, .022], [.028, .034], [.012, .04]], BLK)]
    return "Slow cooker 41 cm: oval steel pot on a black base, black crock rim, two handles, front dial, glass lid with knob", [
        layer("Stainless_steel", "stainless_steel", pot+mark, hollow=True), layer("Plastic", "plastic", base+ears+front), layer("Ceramic", "ceramic", crock, rough=.2, finish="glazed"),
        layer("Clear_glass_lid", "clear_glass", glass, rough=.1), layer("Stainless_steel_lid", "stainless_steel", rim), layer("Plastic_lid", "plastic", knob)], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"lid": part(["Clear_glass_lid", "Stainless_steel_lid", "Plastic_lid"], "loose")}, "sockets": {"food": {"for": "stew", "at": [0, .15, 0], "size": .22}}}


@piece("rice_cooker")
def rice_cooker():
    # 27 cm across, 27 cm high
    W, G, R = "#efeee9", "#d6d5d0", "#c0392f"
    base = [lathe("base", [0, 0, 0], [[.092, .012], [.112, .02], [.124, .045], [.127, .062]], W), cyl("foot", [.065, .01, .065], .018, .02, G, mirror="xz")]
    band = [shell("band", [[.126, .058], [.131, .11], [.130, .175]], .008, ST, floor=-1)]
    collar = [ring("collar", .172, .19, .136, .11, W, round=.2), bx("hinge", -.045, .045, .14, .2, -.15, -.12, W, round=.4),
              bx("ear", .122, .148, .15, .19, -.022, .022, W, round=.6, mirror="x")]
    lid = [grp("dome", [lathe("top", [0, 0, 0], [[.132, .19], [.132, .205], [.12, .23], [.085, .246], [.02, .252]], W),
                        cyl("groove", [0, .19, 0], .2, .006, G, mode="sub")]),
           arch("grip", [[-.07, .235, .02], [-.055, .27, .02], [.055, .27, .02], [.07, .235, .02]], .009, W),
           bx("latch", -.03, .03, .19, .232, .118, .14, W, round=.5)]
    panel = [bx("panel", -.038, .038, .065, .165, .11, .14, W, round=.35)]
    keys = [bx("key", -.022, .022, .082, .1, .136, .146, G, round=.6), bx("slot", -.018, .018, .112, .122, .137, .143, DK)]
    light = [bx("light", -.015, .015, .137, .149, .136, .145, R, round=.8)]
    return "Rice cooker 27 cm: white foot and domed lid with grip and latch, brushed steel pot band, front panel with switch and red light", [
        layer("Plastic", "plastic", base+collar+panel), layer("Stainless_steel", "stainless_steel", band, hollow=True), layer("Plastic_lid", "plastic", lid, hollow=True),
        layer("Plastic_keys", "plastic", keys), layer("Plastic_light", "plastic", light)], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .19, -.135], [1, 0, 0])}}


@piece("stand_mixer")
def stand_mixer():
    # 38 cm long, 36 cm high, 23 cm wide; side view to +z, head points +x
    B, B2 = "#a9d3df", "#94c2d0"
    base = [grp("foot", [ecyl("pad", .07, 0, .035, 0, .23, .22, B, round=.5), bx("back", -.17, .06, 0, .035, -.085, .085, B, round=.7)], blend=.04),
            ecyl("seat", .07, .025, .048, 0, .12, .12, B, round=.4),
            spl("neck", [[-.11, .03, 0, .066], [-.125, .11, 0, .045], [-.12, .18, 0, .042], [-.095, .245, 0, .055]], B, blend=.035), bx("ground", -.4, .4, -.2, 0, -.3, .3, B, mode="sub")]
    head = [grp("head", [spl("body", [[-.09, .305, 0, .055], [-.02, .312, 0, .068], [.07, .31, 0, .062], [.14, .308, 0, .045]], B),
                         cyl("drop", [.075, .25, 0], .037, .04, B, round=.3)], blend=.02)]
    band = [grp("band", [cyl("o", [.125, .309, 0], .057, .016, CHR, axis="x"), cyl("i", [.125, .309, 0], .047, .1, CHR, axis="x", mode="sub")]),
            cyl("hub", [.188, .308, 0], .028, .026, CHR, axis="x", round=.3), cyl("collar", [.075, .228, 0], .03, .014, CHR, round=.3),
            bx("trim", -.09, .1, .278, .288, .056, .068, CHR, round=.8, mirror="z")]
    lever = [ball("lever", [-.06, .283, .072], .022, BLK)]
    bowl = [shell("bowl", [[.045, .046], [.043, .062], [.07, .08], [.095, .12], [.103, .17], [.105, .196], [.11, .202]], .005, ST, at=(.07, 0, 0), floor=.008),
            arch("handle", [[.17, .185, 0], [.222, .18, 0], [.218, .12, 0], [.16, .105, 0]], .009, ST)]
    beater = [rod("shaft", [.075, .235, 0], [.075, .17, 0], .007, ST), arch("paddle", [[.075, .185, 0], [.12, .16, 0], [.11, .095, 0], [.075, .082, 0], [.04, .095, 0], [.03, .16, 0], [.075, .185, 0]], .006, ST),
              rod("mid", [.075, .185, 0], [.075, .082, 0], .005, ST)]
    return "Stand mixer 36 cm high: pale blue pedestal and tilting motor head, chrome band and hub, flat beater in an empty steel bowl with handle", [
        layer("Aluminium", "aluminium", base, rough=.25, finish="painted"), layer("Aluminium_head", "aluminium", head, rough=.25, hollow=True, finish="painted"),
        layer("Stainless_steel_trim", "stainless_steel", band), layer("Plastic_lever", "plastic", lever), layer("Stainless_steel_bowl", "stainless_steel", bowl, rough=.2),
        layer("Stainless_steel_beater", "stainless_steel", beater)], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"head": part(["Aluminium_head", "Stainless_steel_trim", "Stainless_steel_beater"], "hinge", [-.095, .27, 0], [0, 0, 1]),
        "bowl": part(["Stainless_steel_bowl"], "loose")}, "sockets": {"bowl": {"for": "milk", "at": [.07, .15, 0], "size": .17}}}


@piece("hand_mixer")
def hand_mixer():
    # 28 cm long, standing as it rests: on its heel and beater tips
    C, G = "#ece4cc", "#b9bcbe"
    t = math.radians(33); co, si = math.cos(t), math.sin(t)
    lift = .126
    def turned(n, kids): return grp(n, kids, at=[0, lift, 0], rotate=[0, 0, -33])
    body = [grp("motor", [spl("hull", [[-.085, 0, 0, .037], [-.035, .004, 0, .047], [.05, -.004, 0, .042], [.11, -.014, 0, .03]], C),
                          bx("belly", -.14, .16, -.043, .08, -.07, .07, C, round=.15, mode="intersect", blend=.012)]),
            arch("grip", [[-.04, .032, 0], [-.012, .093, 0], [.07, .082, 0], [.098, .0, 0]], .0165, C, blend=.012)]
    trim = [grp("stripe", [spl("skin", [[-.085, 0, 0, .0385], [-.035, .004, 0, .0485], [.05, -.004, 0, .0435], [.11, -.014, 0, .0315]], G), bx("slab", -.08, .1, -.022, -.012, -.07, .07, G, mode="intersect")]),
            bx("vent", -.098, -.07, .004, .011, -.045, .045, DK, repeat=lin(ny=2, sy=.012))]
    keys = [ball("turbo", [-.045, .052, 0], [.034, .02, .026], DK), ball("eject", [-.01, .097, 0], [.03, .016, .024], DK),
            cyl("cord", [.135, -.016, 0], .009, .04, DK, axis="x", round=.4)]
    wires = []
    for k, z in enumerate((-.027, .027)):
        x = -.052
        wires += [rod(f"shaft{k}", [x, -.03, z], [x, -.125, z], .0048, CHR), cyl(f"hub{k}", [x, -.122, z], .008, .016, CHR),
                  arch(f"loop{k}a", [[x, -.12, z], [x-.022, -.135, z], [x-.022, -.183, z], [x+.022, -.183, z], [x+.022, -.135, z], [x, -.12, z]], .0035, CHR),
                  arch(f"loop{k}b", [[x, -.12, z], [x, -.135, z-.019], [x, -.183, z-.019], [x, -.183, z+.019], [x, -.135, z+.019], [x, -.12, z]], .0035, CHR)]
    low = min(min(-x*si + y*co for x, y in ((-.074, -.183), (-.03, -.183), (-.052, -.1865))), -.11*si - .043*co)
    lift = -low
    return "Hand mixer 28 cm: cream motor body with loop handle, vents and speed keys, two wire beaters, resting on heel and beaters", [
        layer("Plastic", "plastic", [turned("body", body)]), layer("Plastic_trim", "plastic", [turned("trim", trim)]), layer("Plastic_keys", "plastic", [turned("keys", keys)]),
        layer("Stainless_steel_beaters", "stainless_steel", [turned("beaters", wires)])], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"beaters": part(["Stainless_steel_beaters"], "loose")}}


@piece("toaster_oven")
def toaster_oven():
    # 48 x 31 x 36 cm; open cavity behind a door frame, three dials on the right
    S1, S2 = "#bfc2c4", "#a9acaf"
    case = [bx("case", -.24, .24, .025, .31, -.17, .16, S1, round=.12), bx("cavity", -.217, .108, .058, .272, -.145, .3, DK, mode="sub"),
            grp("vents", [bx("vent", .225, .3, .19, .2, -.11, -.02, DK, repeat=lin(ny=4, nz=2, sy=.022, sz=.13))], mode="sub", mirror="x")]
    face = [bx("plate", .12, .228, .048, .285, .156, .166, S2, round=.1)]
    rails = [bx("rail", -.217, -.208, y, y+.008, -.13, .15, ST) for y in (.11, .18)] + [bx("railr", .099, .108, y, y+.008, -.13, .15, ST) for y in (.11, .18)]
    rack = [grp("wires", [rod(f"wire{i}", [-.205+.0274*i, .118, -.13], [-.205+.0274*i, .118, .14], .0035, CHR) for i in range(12)]),
            rod("front", [-.214, .118, .135], [.105, .118, .135], .0045, CHR), rod("back", [-.214, .118, -.125], [.105, .118, -.125], .0045, CHR),
            rod("elem", [-.217, .072, -.07], [.108, .072, -.07], .006, "#77797c"), rod("elem2", [-.217, .072, .07], [.108, .072, .07], .006, "#77797c"),
            rod("elem3", [-.217, .255, 0], [.108, .255, 0], .006, "#77797c")]
    door = [grp("door", [bx("frame", -.228, .116, .046, .284, .158, .176, S1, round=.15), bx("window", -.205, .093, .082, .236, .1, .3, S1, mode="sub")]),
            rod("handle", [-.2, .262, .2], [.088, .262, .2], .01, CHR, .6), rod("stand", [-.18, .262, .17], [-.18, .262, .2], .007, CHR), rod("stand2", [.068, .262, .17], [.068, .262, .2], .007, CHR)]
    dials, marks = [], []
    for k, y in enumerate((.235, .167, .099)):
        dials += [cyl(f"skirt{k}", [.174, y, .168], .028, .008, DK, axis="z"), cyl(f"dial{k}", [.174, y, .18], .021, .026, CHR, axis="z", round=.3)]
        marks += [bx(f"mark{k}", .1715, .1765, y, y+.022, .189, .196, BLK)]
    feet = [cyl("foot", [.195, .015, .12], .022, .03, BLK, round=.2, mirror="x"), cyl("foot2", [.195, .015, -.13], .022, .03, BLK, round=.2, mirror="x")]
    return "Toaster oven 48 cm: steel case with side vents, door frame with bar handle, rack and elements inside, three dials", [
        layer("Stainless_steel", "stainless_steel", case+face+rails, hollow=True), layer("Steel", "steel", rack), layer("Stainless_steel_door", "stainless_steel", door, rough=.2),
        layer("Aluminium", "aluminium", dials), layer("Plastic", "plastic", feet+marks)], {
        "setting": ["kitchen"], "mount": "surface", "parts": {"door": part(["Stainless_steel_door"], "hinge", [-.056, .05, .167], [1, 0, 0])}}


@piece("popcorn_machine")
def popcorn_machine():
    # table-top popper 46 x 74 x 36 cm; front open, glass sides and back, empty kettle
    R, CR, W, GL = "#c02a2c", "#f2dfae", "#e9e6df", "#b9cdd1"
    base = [bx("base", -.22, .22, .025, .12, -.17, .17, R, round=.08), bx("deck", -.205, .205, .115, .135, -.155, .155, ST),
            cyl("foot", [.18, .015, .13], .024, .03, BLK, mirror="xz")]
    posts = [bx("post", .188, .212, .12, .57, .138, .162, ST, mirror="xz")]
    lips = [bx("siderail", .19, .21, .12, .17, -.15, .15, ST, mirror="x"), bx("hinge", -.214, -.19, .25, .3, .158, .17, ST, repeat=lin(ny=2, sy=.22)), bx("lip", -.19, .19, .12, .21, .142, .154, ST), bx("lipb", -.19, .19, .12, .16, -.154, -.142, ST)]
    plate = [bx("plate", -.11, .11, .052, .095, .166, .176, W, round=.3)]
    glass = [bx("rear", -.19, .19, .13, .56, -.154, -.146, "#d8e4e6")]
    head = [bx("band", -.225, .225, .555, .635, -.175, .175, R, round=.06),
            grp("canopy", [poly("front", [(-.245, .63), (.245, .63), (.19, .735), (-.19, .735)], -.19, .19, R),
                           grp("side", [poly("s", [(-.19, .63), (.19, .63), (.135, .735), (-.135, .735)], -.3, .3, R)], rotate=[0, 90, 0], mode="intersect")]),
            bx("cap", -.195, .195, .73, .742, -.14, .14, R, round=.3)]
    th = math.degrees(math.atan2(.055, .105))
    stripes = [grp("front", [bx("s", -.013, .013, -.048, .048, -.004, .006, CR, repeat=lin(nx=6, sx=.0564))], at=[0, .683, .162], rotate=[-th, 0, 0]),
               grp("side", [bx("s", -.004, .006, -.048, .048, -.013, .013, CR, repeat=lin(nz=4, sz=.0567))], at=[.218, .683, 0], rotate=[0, 0, th], mirror="x")]
    knobs = [cyl("knob", [-.035, .596, .18], .016, .02, BLK, axis="z", round=.3), cyl("knob2", [.035, .596, .18], .016, .02, BLK, axis="z", round=.3)]
    kettle = [shell("pot", [[.06, .34], [.075, .35], [.082, .44], [.09, .448]], .008, ST, at=(-.01, 0, 0), floor=.012),
              lathe("lid", [-.01, 0, 0], [[.084, .444], [.075, .455], [.02, .466]], ST), cyl("stem", [-.01, .515, 0], .011, .11, ST), cyl("boss", [-.01, .558, 0], .026, .016, ST),
              rod("yoke", [-.095, .43, 0], [.075, .43, 0], .007, ST), arch("arm", [[.07, .43, 0], [.14, .43, 0], [.14, .35, .02], [.2, .34, .02]], .007, ST)]
    grip = [cyl("grip", [.228, .34, .02], .014, .05, R, axis="x", round=.5)]
    return "Popcorn machine 74 cm: red base and striped hood, four steel posts, glass sides, empty hanging kettle with tilt handle", [
        layer("Steel_body", "steel", base[:1]+head, rough=.3, hollow=True, finish="painted"), layer("Stainless_steel", "stainless_steel", base[1:2]+posts+lips),
        layer("Plastic", "plastic", base[2:]+knobs+grip), layer("Plastic_stripes", "plastic", stripes+plate), layer("Clear_glass", "clear_glass", glass, rough=.1),
        layer("Stainless_steel_kettle", "stainless_steel", kettle, hollow=True)], {
        "mount": "surface", "setting": ["theatre", "festival"], "parts": {"kettle": part(["Stainless_steel_kettle"], "hinge", [-.01, .43, 0], [1, 0, 0])}}


@piece("coffee_grinder")
def coffee_grinder():
    # burr grinder 17 cm wide, 41 cm high; empty hopper and bin
    body = [grp("body", [lathe("hull", [0, 0, 0], [[.083, .025], [.08, .08], [.069, .2], [.066, .235]], ST),
                         bx("bay", -.048, .048, .033, .142, .03, .2, DK, mode="sub")])]
    black = [lathe("base", [0, 0, 0], [[.086, 0], [.089, .008], [.087, .03]], BLK), lathe("shoulder", [0, 0, 0], [[.068, .23], [.066, .25], [.056, .26]], BLK),
             bx("facia", -.045, .045, .143, .235, .04, .078, BLK, round=.25)]
    bin_ = [grp("bin", [bx("cup", -.043, .043, .03, .132, .025, .083, "#59463c", round=.2), bx("in", -.036, .036, .04, .2, .032, .076, "#59463c", mode="sub")])]
    dial = [cyl("dial", [0, .19, .083], .026, .022, CHR, axis="z", round=.25), bx("tick", -.003, .003, .192, .214, .092, .097, BLK)]
    ring_ = [lathe("collar", [0, 0, 0], [[.055, .258], [.06, .265], [.058, .283]], CHR)]
    hopper = [shell("hopper", [[.052, .282], [.058, .3], [.075, .385], [.076, .392]], .0055, "#c5d3d4", floor=.006)]
    lid = [lathe("lid", [0, 0, 0], [[.079, .39], [.079, .404], [.07, .412]], BLK)]
    return "Coffee grinder 41 cm: tapered steel body, ground-coffee bin in a front bay, dial, empty glass hopper with black lid", [
        layer("Stainless_steel", "stainless_steel", body+ring_+dial[:1], hollow=True), layer("Plastic", "plastic", black+dial[1:]), layer("Plastic_bin", "plastic", bin_, rough=.15),
        layer("Clear_glass", "clear_glass", hopper, rough=.1), layer("Plastic_lid", "plastic", lid)], {
        "mount": "surface", "setting": ["kitchen", "shop"], "parts": {"lid": part(["Plastic_lid"], "loose"), "bin": part(["Plastic_bin"], "slide", [0, .08, .06], [0, 0, 1])}}


@piece("french_press")
def french_press():
    # 17 cm wide with handle, 26 cm high
    G = "#c3d6d8"
    glass = [shell("beaker", [[.049, .028], [.05, .04], [.05, .178]], .0035, G, floor=.006)]
    frame = [ring("foot", .026, .045, .0535, .0485, CHR), ring("top", .158, .178, .0535, .0485, CHR), ring("mid", .148, .153, .053, .0485, CHR)]
    legs = []
    for a in (45, 135, 225, 315):
        x, z = sn(a), cs(a)
        legs += [rod(f"strap{a}", [.0515*x, .04, .0515*z], [.0515*x, .165, .0515*z], .0042, CHR), rod(f"leg{a}", [.05*x, .035, .05*z], [.061*x, .004, .061*z], .005, CHR, .8)]
    spout = [poly("spout", [(-.068, .178), (-.046, .156), (-.046, .178)], -.013, .013, CHR, soft=.002)]
    handle = [arch("handle", [[.05, .162, 0], [.093, .165, 0], [.102, .11, 0], [.085, .058, 0], [.05, .048, 0]], .0085, BLK)]
    lid = [lathe("lid", [0, 0, 0], [[.055, .176], [.055, .188], [.048, .192], [.043, .208], [.027, .222], [.008, .226]], CHR), cyl("rod", [0, .235, 0], .0045, .03, CHR),
           cyl("stem", [0, .12, 0], .004, .14, CHR), cyl("disc", [0, .058, 0], .046, .007, CHR), ring("spring", .05, .056, .047, .034, CHR),
           bx("cross", -.045, .045, .06, .065, -.004, .004, CHR)]
    knob = [ball("knob", [0, .253, 0], [.03, .027, .03], BLK)]
    return "French press 26 cm: glass beaker in a chrome frame on four legs, black loop handle, domed lid with plunger knob", [
        layer("Clear_glass", "clear_glass", glass, rough=.05), layer("Stainless_steel", "stainless_steel", frame+legs+spout, rough=.2), layer("Plastic", "plastic", handle),
        layer("Stainless_steel_plunger", "stainless_steel", lid, rough=.2), layer("Plastic_knob", "plastic", knob)], {
        "mount": "surface", "setting": ["kitchen", "shop"], "parts": {"plunger": part(["Stainless_steel_plunger", "Plastic_knob"], "slide", [0, .2, 0], [0, 1, 0])},
        "sockets": {"drink": {"for": "water", "at": [0, .13, 0], "size": .085}}}


@piece("espresso_machine")
def espresso_machine():
    # 31 cm wide, 40 cm high, 33 cm deep
    S1, S2, G = "#c0c3c5", "#a5a8ab", "#5d6468"
    body = [grp("tower", [bx("back", -.14, .14, .02, .385, -.15, -.02, S1, round=.1), bx("head", -.145, .145, .25, .39, -.12, .13, S1, round=.12)]),
            grp("tray", [bx("base", -.145, .145, .018, .078, -.05, .165, S1, round=.15), bx("well", -.122, .122, .064, .1, -.02, .148, DK, mode="sub")]),
            bx("cheek", -.145, -.126, .03, .28, -.1, -.01, S1, round=.3, mirror="x"),
            grp("ridges", [bx("ridge", -.006, .006, .385, .398, -.11, .09, S2, round=.5, repeat=lin(nx=7, sx=.035))])]
    grate = [bx("bar", -.124, .124, .066, .076, .058, .072, S2, repeat=lin(nz=7, sz=.0255))]
    tank = [bx("tank", -.135, .135, .09, .37, -.175, -.14, G, round=.15)]
    gauge = [cyl("face", [0, .32, .135], .029, .012, "#f1efe6", axis="z")]
    chrome = [torus("bezel", [0, .32, .14], .032, .006, CHR, axis="z"),
              *[cyl(f"btn{i}", [x, .325, .136], .013, .016, CHR, axis="z", round=.35) for i, x in enumerate((-.1, -.062, .062, .1))],
              cyl("group", [-.005, .235, .07], .045, .036, CHR, round=.1), cyl("basket", [-.005, .205, .07], .036, .03, CHR, round=.2),
              cyl("spoutl", [-.02, .183, .07], .008, .022, CHR), cyl("spoutr", [.01, .183, .07], .008, .022, CHR),
              arch("wand", [[.145, .28, .06], [.168, .262, .075], [.17, .15, .085], [.165, .11, .09]], .0065, CHR)]
    black = [rod("needle", [0, .32, .142], [.016, .335, .142], .0028, BLK), rod("neck", [-.005, .207, .09], [.02, .2, .135], .011, BLK),
             rod("grip", [.02, .2, .135], [.062, .188, .212], .018, BLK, .7), ball("steamknob", [.158, .29, .045], [.035, .04, .04], BLK),
             cyl("tip", [.165, .108, .09], .01, .018, BLK),
             cyl("foot", [.12, .011, .135], .016, .022, BLK, mirror="x"), cyl("foot2", [.12, .011, -.12], .016, .022, BLK, mirror="x")]
    end = [ball("pommel", [.064, .187, .216], .037, CHR)]
    return "Espresso machine 40 cm: steel tower and head, gauge and buttons, group head with black-handled portafilter, steam wand, slotted drip tray", [
        layer("Stainless_steel", "stainless_steel", body, hollow=True), layer("Stainless_steel_grate", "stainless_steel", grate), layer("Plastic_tank", "plastic", tank, rough=.15),
        layer("Enamel", "enamel", gauge), layer("Stainless_steel_chrome", "stainless_steel", chrome+end, rough=.15), layer("Plastic", "plastic", black)], {
        "mount": "surface", "setting": ["kitchen", "shop"]}


def frustum(n, x, z, y0, y1, w0, d0, w1, d1, c, **k):
    """Tapered square block: w0 x d0 at the foot, w1 x d1 at the top."""
    return grp(n, [poly("x", [(-w0/2, y0), (w0/2, y0), (w1/2, y1), (-w1/2, y1)], -.5*max(d0, d1), .5*max(d0, d1), c),
                   grp("z", [poly("p", [(-d0/2, y0), (d0/2, y0), (d1/2, y1), (-d1/2, y1)], -w1, w1, c)], rotate=[0, 90, 0], mode="intersect")], at=[x, 0, z], **k)


@piece("ice_cube_tray")
def ice_cube_tray():
    # 29 x 4.2 x 13 cm, two rows of five tapered cells
    B = "#4a9be0"
    xs = [-.108+.054*i for i in range(5)]; zs = [-.028, .028]
    cells = [bx("flange", -.145, .145, .033, .042, -.065, .065, B, round=.6)]
    cells += [frustum(f"cell{i}{j}", x, z, 0, .037, .043, .045, .054, .056, B) for i, x in enumerate(xs) for j, z in enumerate(zs)]
    cells += [frustum(f"hole{i}{j}", x, z, .006, .06, .0352, .037, .052, .054, B, mode="sub") for i, x in enumerate(xs) for j, z in enumerate(zs)]
    return "Ice cube tray 29 cm: blue tray of ten empty tapered cells with a rim", [layer("Plastic", "plastic", cells)], {"mount": "surface", "setting": ["kitchen"]}


@piece("ice_cube")
def ice_cube():
    # 3 cm cube, soft edges, each face a little sunk
    C = "#cfe4ee"
    s = [bx("cube", -.015, .015, 0, .03, -.015, .015, C, round=.45)]
    for k, at in enumerate(([0, .0785, 0], [.0635, .015, 0], [-.0635, .015, 0], [0, .015, .0635], [0, .015, -.0635])):
        s.append(ball(f"dent{k}", at, .1, C, mode="sub", blend=.002))
    return "Ice cube 3 cm with soft edges and slightly sunken faces", [layer("Ice", "ice", s)], {"mount": "surface", "setting": ["kitchen"]}


@piece("dish_rack")
def dish_rack():
    # 49 x 20 x 34 cm: drip tray, wire basket, cutlery cup at front left
    W, T, C = "#b9bcbd", "#8f9395", "#a5a9ab"
    tray = [grp("tray", [bx("plate", -.245, .245, .008, .04, -.17, .17, T, round=.3), bx("well", -.23, .23, .022, .1, -.155, .155, T, mode="sub")]),
            cyl("foot", [.2, .006, .13], .016, .012, T, mirror="xz")]
    X, Z, x1, z1, top = .2, .125, .232, .15, .19
    rim = [bent("top", [[0, top, z1], [x1, top, z1], [x1, top, -z1], [-x1, top, -z1], [-x1, top, z1], [0, top, z1]], .006, W, f=.03),
           bent("low", [[0, .055, Z], [X, .055, Z], [X, .055, -Z], [-X, .055, -Z], [-X, .055, Z], [0, .055, Z]], .005, W, f=.03)]
    wires = [grp("front", [rod(f"f{i}", [-.18+.03*i, .055, Z], [-.207+.0345*i, top, z1], .0032, W) for i in range(13)]),
             grp("rear", [rod(f"b{i}", [-.18+.03*i, .055, -Z], [-.207+.0345*i, top, -z1], .0032, W) for i in range(13)])]
    wires += [grp("ends", [rod(f"e{i}", [X, .055, -.09+.036*i], [x1, top, -.108+.0432*i], .0032, W) for i in range(6)], mirror="x")]
    floor = [rod(f"g{i}", [-X+.036*i+.02, .055, -Z], [-X+.036*i+.02, .055, Z], .0032, W) for i in range(11)]
    floor += [rod("cross", [-X, .052, 0], [X, .052, 0], .004, W), rod("post", [.17, .02, .1], [.17, .055, .1], .006, W, mirror="xz")]
    cup = [grp("cup", [bx("out", -.214, -.13, .06, .175, .045, .16, C, round=.2), bx("in", -.205, -.139, .07, .3, .054, .151, C, mode="sub")])]
    return "Dish rack 49 cm: empty coated wire basket over a drip tray, cutlery cup at one front corner", [
        layer("Plastic_tray", "plastic", tray), layer("Steel", "steel", rim+wires+floor, finish="painted"), layer("Plastic_cup", "plastic", cup)], {
        "mount": "surface", "setting": ["kitchen"]}


@piece("dish_soap")
def dish_soap():
    # waisted bottle 9 x 26 x 6 cm
    G, W, D = "#7fcf9a", "#f1f0ea", "#1f8a55"
    bottle = [grp("bottle", [lathe("body", [0, 0, 0], [[.034, 0], [.045, .012], [.047, .055], [.04, .1], [.033, .125], [.038, .155], [.037, .175], [.024, .197], [.018, .205]], G),
                             ecyl("flat", 0, -.01, .3, 0, .11, .066, G, mode="intersect", blend=.012)])]
    cap = [cyl("neck", [0, .21, 0], .02, .018, W, round=.2), lathe("cap", [0, 0, 0], [[.022, .216], [.021, .238], [.012, .246]], W)]
    tip = [lathe("tip", [0, 0, 0], [[.008, .243], [.008, .254], [.014, .256], [.012, .266], [.005, .27]], D)]
    return "Dish soap 27 cm: waisted flat green bottle, white cap and green pull tip", [
        layer("Plastic", "plastic", bottle, rough=.15, hollow=True), layer("Plastic_cap", "plastic", cap), layer("Plastic_tip", "plastic", tip)], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"tip": part(["Plastic_tip"], "slide", [0, .25, 0], [0, 1, 0])}}


@piece("paper_towel")
def paper_towel():
    # roll on a steel holder, 17 cm foot, 34 cm high
    P_, M, CORE = "#f3f2ee", "#b3aca2", "#b79a74"
    holder = [lathe("foot", [0, 0, 0], [[.086, 0], [.087, .012], [.078, .02]], M), cyl("post", [0, .17, 0], .012, .32, M), cyl("cap", [0, .325, 0], .017, .03, M, round=.3),
              rod("arm", [.072, .012, -.02], [.072, .26, -.02], .005, M, 1)]
    roll = [grp("roll", [cyl("paper", [0, .156, 0], .062, .272, P_, round=.04), cyl("bore", [0, .16, 0], .022, .4, P_, mode="sub"),
                         bx("edge", .03, .075, .02, .3, .0615, .09, P_, mode="sub")]),
            bx("sheet", .0, .092, .022, .29, -.064, -.057, P_, round=.3)]
    core = [ring("core", .022, .292, .024, .016, CORE)]
    return "Paper towel 34 cm: full roll with a loose end on a brushed steel holder", [
        layer("Stainless_steel", "stainless_steel", holder, rough=.4), layer("Paper", "paper", roll), layer("Cardboard", "cardboard", core)], {
        "mount": "surface", "setting": ["kitchen"], "parts": {"roll": part(["Paper", "Cardboard"], "spin", [0, .156, 0], [0, 1, 0])}}


@piece("trivet")
def trivet():
    # cast iron trivet 20 cm across, 3.4 cm high
    C = "#645e57"; y = .027
    def turn(pts, a):
        return [[x*cs(a) + z*sn(a), y, -x*sn(a) + z*cs(a)] for x, z in pts]
    s = [torus("rim", [0, y, 0], .094, .0065, C), torus("hub", [0, y, 0], .019, .0048, C)]
    for a in (0, 90, 180, 270):
        s.append(bent(f"loop{a}", turn([(0, .019), (-.017, .045), (-.027, .072), (-.013, .09), (0, .091), (.013, .09), (.027, .072), (.017, .045), (0, .019)], a), .0044, C, f=.016, blend=.002))
        b = a+45
        s.append(rod(f"spoke{a}", *turn([(0, .019), (0, .052)], b), .0044, C))
        for k, sx in enumerate((-1, 1)):
            s.append(bent(f"curl{a}{k}", turn([(0, .05), (sx*.012, .066), (sx*.022, .083), (sx*.008, .094), (sx*.001, .08), (sx*.01, .074)], b), .0042, C, f=.012, blend=.002))
    for a in (45, 135, 225, 315):
        s.append(lathe(f"foot{a}", [.092*sn(a), 0, .092*cs(a)], [[.007, 0], [.009, .006], [.007, .02], [.01, .029]], C))
    return "Trivet 20 cm: cast iron ring with scroll openwork on four feet", [layer("Cast_iron", "cast_iron", s)], {"mount": "surface", "setting": ["kitchen"]}


@piece("cooling_rack")
def cooling_rack():
    # chrome wire rack 40 x 2.2 x 27 cm
    y = .02; r = .0032
    s = [bent("frame", [[0, y, .135], [.2, y, .135], [.2, y, -.135], [-.2, y, -.135], [-.2, y, .135], [0, y, .135]], .0042, CHR, f=.022)]
    s += [rod(f"w{i}", [-.2, y+.002, -.1125+.0225*i], [.2, y+.002, -.1125+.0225*i], r, CHR) for i in range(11)]
    s += [rod(f"c{i}", [x, y-.003, -.135], [x, y-.003, .135], .0038, CHR) for i, x in enumerate((-.1, 0, .1))]
    for i, z in enumerate((-.135, .135)):
        for j, x in enumerate((-.155, .155)):
            s.append(bent(f"leg{i}{j}", [[x-.028, y, z], [x-.016, .0042, z], [x+.016, .0042, z], [x+.028, y, z]], .0042, CHR, f=.008))
    return "Cooling rack 40 cm: chrome wire grid on short bent feet", [layer("Stainless_steel", "stainless_steel", s, rough=.2)], {"mount": "surface", "setting": ["kitchen"]}


run(__file__)
