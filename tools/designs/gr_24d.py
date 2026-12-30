"""Grow sheet 24, rows 7-8: power tools, garden and site machines."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

GREY, LIGHT, DARK, BLACK, STEEL, BRASS, RED = "#a9adb0", "#c6c9cb", "#44484c", "#2c2f32", "#8c9196", "#c19a4e", "#b8382e"
ALONG_X, ALONG_MX, ALONG_Z = [0, 0, -90], [0, 0, 90], [90, 0, 0]


def wheel(i, at, R, w, axis="x", hubc=GREY):
    """Wheel i: (rubber tyre, hub with dish and cap, part)."""
    hr = R*.6
    tyre = grp(f"tyre{i}", [cyl("t", [0, 0, 0], R, w, BLACK, axis=axis, round=.5), cyl("bore", [0, 0, 0], hr*.96, w*3, BLACK, axis=axis, mode="sub")], at=list(at))
    k = 0 if axis == "x" else 2
    off = [0, 0, 0]; off[k] = w*.42
    mo = dict(mirror=axis)
    hub = grp(f"hub{i}", [cyl("disc", [0, 0, 0], hr, w*.8, hubc, axis=axis, round=.1), cyl("dish", off, hr*.75, w*.4, hubc, axis=axis, mode="sub", **mo),
                          cyl("cap", [0, 0, 0], hr*.34, w*.9, STEEL, axis=axis, round=.2)], at=list(at))
    return tyre, hub


def wheels(spec, axis="x"):
    """[(at, R, w)] -> layers and parts."""
    layers, parts = [], {}
    for i, (at, R, w) in enumerate(spec, 1):
        t, h = wheel(i, at, R, w, axis)
        layers += [layer(f"Rubber_wheel_{i}", "rubber", [t]), layer(f"Steel_wheel_{i}", "steel", [h], finish="painted")]
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", at, [1, 0, 0] if axis == "x" else [0, 0, 1])
    return layers, parts


@piece("sander")
def sander():
    # random orbital sander 30 cm long, 15 cm high, pad 13 cm
    paper = [cyl("sheet", [0, .004, 0], .068, .008, "#b39a6e", round=.2)]
    pad = [cyl("pad", [0, .014, 0], .066, .014, BLACK, round=.3)]
    skirt = [grp("skirt", [lathe("s", [0, 0, 0], [[.064, .019], [.066, .03], [.058, .045], [.04, .058]], GREY),
                           bx("slot", -.03, .03, .030, .036, .045, .09, GREY, mode="sub", round=.4)])]
    body = [lathe("neck", [0, 0, 0], [[.046, .05], [.037, .072], [.034, .095], [.04, .112]], DARK),
            grp("head", [box("top", [.008, .122, 0], [.11, .044, .064], DARK, round=.75),
                         spl("grip", [[.02, .127, 0, .023], [.07, .132, -.008, .019], [.125, .124, -.018, .018]], DARK, blend=.012)], blend=.012)]
    trim = [box("nose", [-.046, .123, 0], [.018, .03, .038], LIGHT, round=.3), box("band", [.012, .112, 0], [.085, .014, .068], LIGHT, round=.5),
            rod("duct", [.035, .052, 0], [.085, .052, .008], .025, GREY, round_=.2)]
    bag = [grp("can", [cyl("c", [0, 0, 0], .034, .085, BLACK, axis="x", round=.3), ring_x("lip", -.035, .037), cyl("end", [.045, 0, 0], .028, .012, BLACK, axis="x", round=.3)], at=[.115, .052, .012], rotate=[0, -8, 0])]
    btn = [ball("button", [-.028, .144, 0], [.016, .009, .016], RED)]
    cord = [bent("cord", [(.12, .124, -.018), (.165, .118, -.024), (.19, .07, -.03), (.2, .008, -.035), (.16, .008, -.085), (.1, .008, -.09)], .0055, BLACK, f=.03)]
    return "Random orbital sander: paper disc, pad, vented skirt, grip with button, dust canister, cord", [
        layer("Paper", "paper", paper), layer("Rubber", "rubber", pad+cord), layer("Plastic", "plastic", skirt+trim), layer("Plastic_dark", "plastic", body+bag), layer("Plastic_button", "plastic", btn)], {"mount": "surface"}


def turned(layers):
    """The working end to +x, where the iso view looks into it."""
    for l in layers: l["shapes"] = [grp("turned", l["shapes"], rotate=[0, 180, 0])]
    return layers


def ring_x(n, x, r):
    return cyl(n, [x, 0, 0], r, .014, BLACK, axis="x", round=.3)


@piece("nail_gun")
def nail_gun():
    # pneumatic brad nailer 30 cm long, 29 cm high
    cx = -.075
    head = [lathe("motor", [cx, 0, 0], [[.028, .118], [.036, .132], [.037, .225], [.043, .232], [.043, .252]], LIGHT),
            box("shoulder", [-.042, .215, 0], [.05, .052, .05], LIGHT, round=.3, blend=.008),
            cyl("butt", [.092, .222, 0], .03, .048, LIGHT, axis="x", round=.3),
            poly("strut", [(.066, .112), (.092, .112), (.104, .21), (.072, .21)], -.013, .013, LIGHT)]
    cap = [lathe("cap", [cx, 0, 0], [[.043, .25], [.043, .278], [.036, .29], [.012, .294]], GREY),
           cyl("screw", [cx, .292, 0], .006, .008, DARK, mirror="x", round=.2) if False else cyl("boss", [cx, .293, 0], .016, .008, GREY, round=.3)]
    grip = [rod("grip", [-.035, .218, 0], [.075, .224, 0], .023, BLACK, round_=.3),
            grp("bands", [cyl("b", [0, 0, 0], .0245, .006, BLACK, axis="x")], at=[.02, .221, 0], repeat=lin(4, 1, 1, .017))]
    nose = [bx("nose", cx-.014, cx+.016, .035, .125, -.014, .014, DARK, round=.1), bx("foot", cx-.01, cx+.008, .014, .045, -.01, .01, DARK),
            grp("mag", [bx("m", 0, .205, -.022, .022, -.012, .012, DARK, round=.1), bx("slot", .025, .065, -.008, .002, -.02, .02, DARK, mode="sub", repeat=lin(3, 1, 1, .058)) ], at=[cx, .072, 0], rotate=[0, 0, 18])]
    rail = [grp("rail", [bx("r", .01, .195, .018, .032, -.008, .008, STEEL)], at=[cx, .072, 0], rotate=[0, 0, 18])]
    trig = [poly("trigger", [(-.038, .158), (-.024, .164), (-.012, .198), (-.034, .2)], -.007, .007, STEEL),
            cyl("pin", [-.03, .2, 0], .006, .06, STEEL, axis="z")]
    brass = [lathe("fitting", [.112, .222, 0], [[.013, 0], [.013, .014], [.008, .018], [.008, .034], [.011, .038], [.009, .046]], BRASS, rotate=ALONG_X),
             lathe("tip", [cx-.001, 0, 0], [[.003, 0], [.006, .006], [.006, .02]], BRASS)]
    return "Pneumatic nail gun: motor cylinder with cap, rubber grip, air fitting, slanted magazine, nose", [
        layer("Aluminium", "aluminium", head+cap), layer("Rubber", "rubber", grip), layer("Steel_dark", "steel", nose, finish="painted"), layer("Steel", "steel", rail+trig), layer("Brass", "brass", brass)], {"mount": "surface"}


@piece("welding_torch")
def welding_torch():
    # MIG welding gun with coiled lead: coil 40 cm across, gun tip 40 cm up
    r = .0115
    coil = [torus("loop1", [-.03, r, 0], .18, r, BLACK), torus("loop2", [-.015, r*2.6, .006], .17, r, BLACK), torus("loop3", [-.035, r*4.1, -.004], .175, r, BLACK),
            bent("up", [(.14, .045, 0), (.19, .07, 0), (.2, .14, 0), (.18, .19, 0)], r, BLACK, f=.04),
            bent("lead", [(-.13, r, .12), (-.2, r, .17), (-.27, r, .18)], r, BLACK, f=.04)]
    boot = [rod(f"boot{i}", [.19-.0065*i, .165+.014*i, 0], [.187-.0065*i, .171+.014*i, 0], .02-.0012*i, BLACK, round_=.3) for i in range(4)] + [rod("core", [.19, .165, 0], [.158, .235, 0], .013, BLACK)]
    handle = [grp("h", [spl("grip", [[.165, .222, 0, .022], [.12, .28, 0, .026], [.075, .32, 0, .024], [.055, .35, 0, .021]], GREY),
                        box("guard", [.105, .265, 0], [.012, .07, .02], GREY, rotate=[0, 0, 38], round=.4)], blend=.01)]
    dark = [spl("inlay", [[.172, .245, 0, .012], [.125, .3, 0, .014], [.09, .33, 0, .012]], DARK),
            poly("trigger", [(.072, .278), (.086, .27), (.11, .29), (.092, .302)], -.008, .008, DARK)]
    neck = [bent("neck", [(.06, .345, 0), (.02, .385, 0), (-.04, .4, 0), (-.08, .405, 0)], .01, DARK, f=.04),
            cyl("collar", [-.075, .404, 0], .015, .035, DARK, axis="x", round=.2)]
    nozzle = [lathe("nozzle", [-.09, .405, 0], [[.017, 0], [.017, .055], [.014, .07]], "#b9784a", rotate=ALONG_MX),
              ]
    nozzle = [grp("noz", nozzle+[cyl("bore", [-.165, .405, 0], .01, .05, "#6b4630", axis="x", mode="sub")])]
    brass = [lathe("plug", [-.265, r, .18], [[.014, 0], [.014, .02], [.02, .022], [.02, .038], [.009, .042], [.009, .065]], BRASS, rotate=ALONG_MX)]
    for s in brass: s["at"] = [-.262, .02, .18]
    return "Welding gun: copper nozzle, bent neck, grip with trigger, coiled black lead with brass plug", [
        layer("Rubber", "rubber", coil+boot), layer("Plastic", "plastic", handle), layer("Plastic_dark", "plastic", dark), layer("Steel", "steel", neck), layer("Copper", "copper", nozzle), layer("Brass", "brass", brass)], {
        "sockets": {"flame": {"for": "fire", "at": [-.165, .405, 0], "size": .02}}}


@piece("welding_mask")
def welding_mask():
    # welding helmet 25 cm wide, 31 cm high, open at back and below
    C = "#545a61"
    out = [[.074, 0], [.102, .02], [.12, .07], [.128, .17], [.122, .232], [.098, .28], [.06, .304], [.008, .315]]
    inn = [[.06, -.02], [.086, .02], [.102, .07], [.108, .17], [.104, .228], [.085, .265], [.05, .29], [.006, .298]]
    face = grp("face", [lathe("o", [0, 0, 0], out, C), bx("flat", -.2, .2, -.1, .4, .12, .3, C, mode="sub"),
                        lathe("i", [0, 0, 0], inn, C, mode="sub"),
                        box("back", [0, .08, -.15], [.4, .36, .2], C, rotate=[20, 0, 0], mode="sub")])
    ridge = [grp("crest", [lathe("o", [0, 0, 0], [[r+.006, h] for r, h in out[3:]], C), lathe("i", [0, 0, 0], [[.1, .14], [.122, .19], [.115, .235], [.09, .278], [.05, .301], [.006, .308]], C, mode="sub"),
                           bx("band", -.028, .028, .232, .4, -.04, .2, C, mode="intersect", round=.2)])]
    plate = [grp("plate", [lathe("o", [0, 0, 0], [[r+.007, h] for r, h in out[:6]], C), bx("front", -.092, .092, .02, .255, .06, .128, C, mode="intersect", round=.25),
                           lathe("i", [0, 0, 0], inn, C, mode="sub"), bx("gap", -.066, .066, .147, .223, .09, .2, C, mode="sub")])]
    ridge += plate
    frame = [grp("fr", [bx("frame", -.082, .082, .132, .238, .1, .132, BLACK, round=.2), bx("well", -.066, .066, .147, .223, .124, .15, BLACK, mode="sub")])]
    glass = [bx("window", -.067, .067, .146, .224, .11, .126, "#7563ad")]
    chin = [box("vent", [0, .062, .114], [.085, .022, .02], BLACK, round=.5, rotate=[14, 0, 0])]
    knobs = [cyl("knob", [.128, .185, 0], .022, .026, BLACK, axis="x", round=.25, mirror="x"), cyl("hub", [.14, .185, 0], .01, .012, GREY, axis="x", mirror="x", round=.3)]
    return "Welding helmet: dark shell with crest, framed tinted window, chin vent, side pivot knobs", [
        layer("Plastic", "plastic", [face]+ridge, hollow=True), layer("Plastic_dark", "plastic", frame+knobs+chin), layer("Clear_glass_window", "clear_glass", glass)], {
        "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .14, -.01], "size": .2}}}


@piece("air_compressor")
def air_compressor():
    # portable air compressor 62 cm long, 55 cm high
    tank = [cyl("tank", [0, .19, 0], .13, .52, LIGHT, axis="x", round=.45),
            grp("welds", [torus("w", [0, 0, 0], .129, .006, LIGHT, axis="x")], at=[0, .19, 0], repeat=lin(2, 1, 1, .34))]
    feet = [bx("foot", .14, .19, 0, .07, -.09, -.04, DARK, mirror="z", round=.2),
            bx("plate", -.17, .16, .3, .335, -.07, .07, DARK, round=.2), cyl("axle", [-.17, .085, 0], .012, .34, STEEL, axis="z"),
            bx("bracket", -.19, -.15, .08, .14, -.06, .06, DARK)]
    motor = [cyl("motor", [-.015, .40, 0], .075, .19, BLACK, axis="x", round=.2),
             grp("fins", [cyl("fin", [0, 0, 0], .084, .009, BLACK, axis="x")], at=[.02, .40, 0], repeat=lin(6, 1, 1, .02))]
    head = [cyl("endcap", [-.135, .40, 0], .074, .06, LIGHT, axis="x", round=.3), bx("cyl_head", -.155, -.085, .44, .515, -.045, .045, LIGHT, round=.2),
            bx("topbar", -.13, .01, .49, .52, -.035, .035, LIGHT, round=.3), cyl("switchbox", [.11, .39, 0], .06, .06, GREY, axis="x", round=.3)]
    handle = [bent("handle", [(.06, .32, .055), (.08, .5, .055), (.2, .55, .055), (.2, .55, -.055), (.08, .5, -.055), (.06, .32, -.055)], .013, DARK, f=.05),
              bx("hbase", .03, .17, .31, .335, -.065, .065, DARK)]
    reg = [bx("manifold", .09, .17, .31, .38, .03, .085, GREY, round=.2), cyl("gauge", [.11, .36, .09], .032, .022, LIGHT, axis="z", round=.2), cyl("dial", [.11, .36, .102], .022, .006, DARK, axis="z")]
    red = [bx("switch", .12, .155, .42, .48, -.02, .02, RED, round=.3)]
    switch_base = [bx("sbase", .105, .14, .41, .47, -.025, .025, DARK)]
    brass = [cyl("coupler", [.19, .34, .06], .016, .06, BRASS, axis="x", round=.15), cyl("plug", [-.02, .016, .24], .016, .06, BRASS, axis="x", round=.15)]
    hose = [bent("hose", [(.21, .34, .06), (.3, .34, .09), (.34, .2, .13), (.32, .03, .18), (.22, .016, .23), (.0, .016, .24)], .011, GREY, f=.09, seg=6)]
    wl, parts = wheels([([-.17, .085, .165], .085, .05), ([-.17, .085, -.165], .085, .05)], axis="z")
    return "Air compressor: tank on two wheels, finned motor and pump head, carry handle, gauge, hose", [
        layer("Steel_tank", "steel", tank, hollow=True, finish="painted"), layer("Steel", "steel", feet+handle+switch_base, finish="painted"), layer("Cast_iron", "cast_iron", motor),
        layer("Aluminium", "aluminium", head+reg), layer("Plastic", "plastic", red), layer("Brass", "brass", brass), layer("Rubber_hose", "rubber", hose)]+wl, {"parts": parts}


@piece("generator")
def generator():
    # portable petrol generator 66 x 52 x 56 cm
    r = .019
    frame = [grp("ends", [bent("loop", [(.31, .05, .06), (.31, .05, .24), (.31, .54, .24), (.31, .54, -.24), (.31, .05, -.24), (.31, .05, .06)], r, BLACK, f=.07)], mirror="x"),
             rod("low", [-.31, .05, .24], [.31, .05, .24], r, BLACK, mirror="z"), rod("high", [-.31, .375, -.24], [.31, .375, -.24], r, BLACK),
             rod("cross", [-.31, .08, 0], [.31, .08, 0], r, BLACK)]
    feet = [bx("foot", .25, .31, 0, .042, .2, .26, BLACK, mirror="xz", round=.3)]
    tank = [box("tank", [0, .475, 0], [.6, .13, .45], LIGHT, round=.35), box("lip", [0, .455, 0], [.62, .018, .465], LIGHT, round=.2)]
    cap = [cyl("cap", [-.03, .548, .02], .052, .032, BLACK, round=.25), cyl("cap_top", [-.03, .565, .02], .03, .012, BLACK, round=.3)]
    engine = [bx("block", -.28, -.02, .09, .36, -.17, .14, "#5a5f64", round=.15), bx("airbox", -.29, -.19, .2, .37, .1, .2, BLACK, round=.2),
              cyl("alt", [.13, .19, -.02], .11, .3, "#7b8085", axis="x", round=.15), bx("mount", -.27, .27, .07, .11, -.06, .06, DARK)]
    starter = [grp("starter", [cyl("s", [-.1, .185, .165], .098, .09, GREY, axis="z", round=.3),
                                box("slot", [-.1, .185, .215], [.012, .034, .03], GREY, mode="sub", repeat=rad(16, .06, "z")),
                                cyl("dimple", [-.1, .185, .215], .028, .02, GREY, axis="z", mode="sub")]),
               cyl("boss", [-.1, .185, .205], .018, .016, STEEL, axis="z", round=.3)]
    panel = [bx("panel", .0, .29, .22, .385, .15, .235, DARK, round=.1), bx("strut", .12, .18, .375, .42, .1, .2, DARK)]
    sockets = [grp("plugs", [cyl("sock", [0, 0, 0], .028, .03, BLACK, axis="z", round=.2), cyl("hole", [0, 0, .016], .016, .02, BLACK, axis="z", mode="sub")], at=[.19, .325, .24], repeat=lin(3, 1, 1, .067)),
               bx("meter", .03, .12, .24, .28, .23, .243, BLACK, round=.1)]
    red = [cyl("button", [.17, .255, .24], .019, .03, RED, axis="z", round=.3)]
    muffler = [cyl("muffler", [.12, .2, -.17], .065, .24, STEEL, axis="x", round=.3), cyl("pipe", [-.01, .2, -.16], .022, .08, STEEL, axis="x")]
    return "Generator: tube frame, fuel tank with cap, engine with recoil starter, socket panel, muffler", [
        layer("Steel_frame", "steel", frame, finish="painted"), layer("Rubber", "rubber", feet+cap), layer("Steel_tank", "steel", tank, hollow=True, finish="painted"),
        layer("Cast_iron", "cast_iron", engine), layer("Aluminium", "aluminium", starter), layer("Plastic", "plastic", panel+sockets), layer("Plastic_button", "plastic", red), layer("Steel", "steel", muffler)]


@piece("water_pump")
def water_pump():
    # electric centrifugal pump 46 cm long, 27 cm high; inlet toward -x, outlet up
    cy = .12
    volute = [cyl("volute", [-.095, cy, 0], .105, .07, LIGHT, axis="x", round=.45), cyl("face", [-.135, cy, 0], .075, .03, LIGHT, axis="x", round=.4),
              cyl("flange", [-.055, cy, 0], .112, .022, LIGHT, axis="x", round=.2), cyl("neck", [-.02, cy, 0], .07, .06, LIGHT, axis="x", round=.1),
              grp("inlet", [lathe("in", [-.14, cy, 0], [[.048, 0], [.04, .012], [.04, .055], [.05, .058], [.05, .09]], LIGHT, rotate=ALONG_MX),
                            cyl("bore", [-.21, cy, 0], .033, .09, LIGHT, axis="x", mode="sub")]),
              grp("outlet", [lathe("out", [-.095, cy+.07, 0], [[.037, 0], [.034, .055], [.042, .058], [.042, .09]], LIGHT),
                             cyl("bore", [-.095, cy+.15, 0], .027, .1, LIGHT, mode="sub")])]
    bolts = [grp("bolts", [cyl("bolt", [0, 0, 0], .009, .035, STEEL, axis="x")], at=[-.055, cy, 0], repeat=rad(8, .102, "x")), cyl("plug", [-.155, cy-.045, 0], .012, .02, STEEL, axis="x")]
    motor = [cyl("motor", [.095, cy, 0], .076, .18, GREY, axis="x"), grp("fins", [box("fin", [0, 0, 0], [.17, .016, .008], GREY, repeat=rad(24, .08, "x"))], at=[.09, cy, 0]),
             cyl("endbell", [.2, cy, 0], .097, .055, GREY, axis="x", round=.35), cyl("endcap", [.232, cy, 0], .07, .016, GREY, axis="x", round=.3)]
    box_ = [bx("terminal", .03, .15, cy+.07, cy+.135, -.055, .055, DARK, round=.15), bx("lid", .025, .155, cy+.133, cy+.15, -.06, .06, DARK, round=.25),
            cyl("gland", [.08, cy+.1, .06], .016, .02, BLACK, axis="z", round=.3)]
    base = [bx("foot", .02, .17, 0, .014, -.095, .095, STEEL, round=.2), bx("web", .05, .14, .01, .06, -.055, .055, STEEL), bx("toe", -.12, -.07, 0, .03, -.05, .05, STEEL, round=.2)]
    return "Water pump: round pump housing with inlet and outlet pipes, bolted flange, finned motor, terminal box, foot", turned([
        layer("Stainless_steel", "stainless_steel", volute), layer("Steel", "steel", bolts+base), layer("Aluminium", "aluminium", motor, finish="painted"), layer("Plastic", "plastic", box_)])


@piece("leaf_blower")
def leaf_blower():
    # cordless leaf blower 92 cm long, 27 cm high; nozzle toward -x
    tube = [grp("tube", [rod("t", [-.45, .047, 0], [-.02, .12, 0], .045, BLACK), rod("bore", [-.5, .0385, 0], [-.35, .064, 0], .036, BLACK, mode="sub")]),
            rod("collar", [-.07, .1115, 0], [.02, .127, 0], .057, BLACK, round_=.3), rod("lip", [-.45, .047, 0], [-.42, .052, 0], .05, BLACK, round_=.3)]
    house = [grp("housing", [spl("nose", [[-.02, .12, 0, .05], [.08, .13, 0, .072], [.18, .13, 0, .082], [.27, .14, 0, .06]], LIGHT),
                             box("belly", [.16, .11, 0], [.16, .1, .13], LIGHT, round=.6, blend=.03),
                             bent("handle", [(.06, .17, 0), (.11, .278, 0), (.29, .278, 0), (.31, .17, 0)], .023, LIGHT, f=.05, blend=.012),
                             box("vent", [.15, .12, 0], [.012, .055, .2], LIGHT, mode="sub", repeat=lin(5, 1, 1, .025), round=.3)]),
             cyl("core", [.16, .12, 0], .05, .11, DARK, axis="z")]
    grip = [rod("grip", [.14, .278, 0], [.26, .278, 0], .028, BLACK, round_=.5), poly("trigger", [(.21, .228), (.232, .232), (.238, .265), (.213, .265)], -.012, .012, BLACK)]
    batt = [bx("battery", .29, .385, .075, .235, -.065, .065, DARK, round=.3), bx("clip", .3, .37, .23, .248, -.03, .03, DARK, round=.3)]
    red = [box("button", [.12, .296, 0], [.03, .014, .024], RED, round=.4)]
    return "Leaf blower: long black nozzle, rounded motor housing with vents, loop handle with trigger, battery", turned([
        layer("Plastic_tube", "plastic", tube+grip), layer("Plastic", "plastic", house), layer("Plastic_battery", "plastic", batt), layer("Plastic_button", "plastic", red)]), {"mount": "surface"}


@piece("hedge_trimmer")
def hedge_trimmer():
    # electric hedge trimmer 1.05 m long; blade toward -x, teeth flat
    y = .075
    blade = [bx("bar", -.55, .03, y-.006, y+.006, -.027, .027, "#c2c6c9", round=.3),
             grp("teeth", [poly("tooth", [(-.016, 0), (.016, 0), (.008, .036), (-.006, .036)], -.0055, .0055, "#c2c6c9", rotate=ALONG_Z, at=[0, 0, .022])], at=[-.25, y, 0], repeat=lin(13, 1, 1, .043), mirror="z")]
    spine = [bx("spine", -.555, .03, y+.004, y+.019, -.011, .011, STEEL, round=.3)]
    body = [grp("body", [box("gear", [.06, y+.005, 0], [.13, .09, .13], LIGHT, round=.4),
                         spl("motor", [[.08, y+.012, 0, .062], [.18, y+.02, 0, .062], [.27, y+.025, 0, .045]], LIGHT, blend=.02),
                         box("vent", [.17, y+.02, 0], [.01, .045, .2], LIGHT, mode="sub", repeat=lin(4, 1, 1, .022))]),
            cyl("core", [.17, y+.02, 0], .035, .09, DARK, axis="z"),
            bent("rear", [(.24, y+.05, 0), (.31, y+.11, 0), (.42, y+.1, 0), (.43, y+.0, 0), (.3, y-.01, 0), (.24, y+.0, 0)], .022, LIGHT, f=.05)]
    front = [bent("loop", [(.07, y-.02, .085), (.045, y+.14, .09), (.045, y+.16, -.09), (.07, y-.02, -.085)], .018, BLACK, f=.06),
             rod("bar", [.07, y-.02, -.09], [.07, y-.02, .09], .018, BLACK),
             box("guard", [-.008, y+.04, 0], [.014, .11, .19], BLACK, rotate=[0, 0, 12], round=.4)]
    red = [rod("switch", [.047, y+.165, -.045], [.047, y+.165, .045], .012, RED, round_=.5)]
    cord = [bent("cord", [(.43, y+.04, 0), (.49, y+.03, 0), (.5, .02, .02)], .009, BLACK, f=.04)]
    return "Hedge trimmer: long toothed blade, motor housing, front loop handle and guard, rear grip, cord", turned([
        layer("Steel_blade", "stainless_steel", blade), layer("Steel", "steel", spine), layer("Plastic", "plastic", body), layer("Plastic_handle", "plastic", front), layer("Plastic_switch", "plastic", red), layer("Rubber", "rubber", cord)]), {"mount": "surface"}


@piece("weed_whacker")
def weed_whacker():
    # string trimmer 1.45 m along the shaft, standing on its head; battery end up to +x
    A, B = (-.48, .11, 0), (.43, 1.02, 0)
    on = lambda t: [A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t, 0]
    shaft = [rod("shaft", A, B, .018, "#c9ccce")]
    grip = [rod("foam", on(.73), on(.93), .027, BLACK, round_=.4), rod("joint", on(.5), on(.54), .027, BLACK, round_=.3),
            torus("loop", [on(.63)[0]-.02, on(.63)[1]+.02, 0], .085, .017, BLACK, rotate=[0, 0, -45], axis="y") if False else
            bent("loop", [(on(.63)[0], on(.63)[1], .02), (on(.63)[0]-.1, on(.63)[1]+.1, .085), (on(.63)[0]-.1, on(.63)[1]+.1, -.085), (on(.63)[0], on(.63)[1], -.02)], .018, BLACK, f=.07),
            rod("clamp", on(.605), on(.655), .032, BLACK, round_=.2)]
    top = [grp("motor", [box("m", [0, .06, 0], [.11, .2, .1], LIGHT, round=.45), box("batt", [-.045, .1, 0], [.07, .13, .09], LIGHT, round=.35),
                         box("recess", [0, .07, .055], [.06, .09, .02], LIGHT, mode="sub", round=.2)], at=list(B), rotate=[0, 0, -45]),
           poly("trigger", [(.27, .815), (.31, .8), (.35, .845), (.33, .865)], -.01, .01, LIGHT)]
    plate = [grp("plate", [box("p", [0, .07, .0], [.07, .08, .015], DARK, round=.3)], at=[B[0], B[1], .042], rotate=[0, 0, -45])]
    head = [lathe("motorhead", [A[0], .045, 0], [[.045, 0], [.055, .02], [.045, .055], [.022, .095]], GREY)]
    spool = [lathe("spool", [A[0], 0, 0], [[.035, 0], [.062, .01], [.062, .04], [.05, .048]], DARK)]
    guard = [grp("guard", [cyl("g", [0, 0, 0], .17, .026, DARK, round=.3), cyl("in", [0, -.012, 0], .14, .022, DARK, mode="sub"),
                           bx("front", -.02, .3, -.1, .1, -.3, .3, DARK, mode="intersect"), cyl("hole", [0, 0, 0], .05, .1, DARK, mode="sub")], at=[A[0]+.01, .055, 0]),
             bx("tie", A[0]+.03, A[0]+.08, .05, .07, -.02, .02, DARK)]
    string = [rod("string", [A[0]-.22, .02, .05], [A[0], .02, 0], .0085, "#d8d4c6", round_=1), rod("string2", [A[0], .02, 0], [A[0]+.16, .02, -.11], .0085, "#d8d4c6", round_=1)]
    return "String trimmer: spool head with cutting line and guard, long shaft, loop handle, grip, motor with battery", [
        layer("Aluminium", "aluminium", shaft), layer("Rubber", "rubber", grip), layer("Plastic", "plastic", top+head), layer("Plastic_guard", "plastic", spool+guard+plate), layer("Plastic_line", "plastic", string)]


@piece("riding_lawn_mower")
def riding_lawn_mower():
    # lawn tractor 1.8 m long, 1.1 wide, 1.15 high; front to +z
    hood = [grp("hood", [poly("side", [(-.9, .42), (-.22, .42), (-.22, .82), (-.62, .76), (-.86, .68), (-.9, .6)], -.28, .28, LIGHT, rotate=[0, 90, 0], soft=.06),
                         box("round", [0, .6, .55], [.56, .5, .72], LIGHT, round=.45, mode="intersect", blend=.02),
                         bx("grille", -.19, .19, .49, .63, .86, 1.0, LIGHT, mode="sub", round=.3)])]
    fender = [grp("rear", [bx("body", -.42, .42, .36, .66, -.88, -.24, LIGHT, round=.3), bx("seatwell", -.21, .21, .55, .8, -.74, -.2, LIGHT, mode="sub", round=.2),
                           cyl("arch", [.47, .27, -.55], .29, .3, LIGHT, axis="x", mode="sub", mirror="x")]),
              bx("floor", -.42, .42, .34, .39, -.3, .12, LIGHT, round=.3), bx("dash", -.2, .2, .6, .82, -.24, -.12, LIGHT, round=.3)]
    grille = [grp("bars", [bx("bar", -.2, .2, -.012, .012, -.02, .02, BLACK, round=.4)], at=[0, .56, .855], repeat=lin(1, 4, 1, 0, .038)),
              bx("chassis", -.2, .2, .27, .45, -.75, .72, DARK), bx("pivot", -.08, .08, .15, .3, .55, .65, DARK), rod("axle_f", [-.4, .17, .6], [.4, .17, .6], .03, DARK), rod("axle_r", [-.45, .25, -.55], [.45, .25, -.55], .035, DARK),
              bx("bumper", -.25, .25, .34, .4, .8, .93, DARK, round=.3)]
    lamps = [box("lamp", [.14, .67, .85], [.13, .055, .06], "#f4efd8", round=.45, rotate=[-20, 0, 0], mirror="x")]
    stripe = [bx("stripe", .268, .286, .66, .71, .3, .76, BLACK, mirror="x", round=.4)]
    deck = [grp("deck", [cyl("shell", [0, .19, .06], .43, .13, GREY, round=.4), cyl("under", [0, .12, .06], .39, .14, GREY, mode="sub"),
                         bx("narrow", -.5, .5, 0, .4, -.3, .42, GREY, mode="intersect", round=.3)]), bx("hanger", -.14, .14, .22, .3, -.02, .14, GREY)]
    seat = [box("cushion", [0, .72, -.5], [.4, .13, .36], BLACK, round=.6), box("back", [0, .93, -.69], [.38, .38, .12], BLACK, round=.6, rotate=[-12, 0, 0]),
            bx("post", -.08, .08, .52, .7, -.6, -.44, BLACK)]
    steer = [rod("column", [0, .75, -.18], [0, 1.0, -.3], .028, BLACK), torus("rim", [0, 1.0, -.3], .15, .022, BLACK, rotate=[-28, 0, 0]),
             grp("spokes", [rod("s1", [-.15, 0, 0], [.15, 0, 0], .014, BLACK), rod("s2", [0, 0, -.15], [0, 0, 0], .014, BLACK)], at=[0, 1.0, -.3], rotate=[-28, 0, 0])]
    wl, parts = wheels([([.44, .17, .6], .17, .14), ([-.44, .17, .6], .17, .14), ([.49, .25, -.55], .25, .22), ([-.49, .25, -.55], .25, .22)])
    return "Riding lawn mower: hood with grille and lamps, steering wheel, seat, rear fenders, cutting deck, four wheels", [
        layer("Steel", "steel", hood+fender, finish="painted", hollow=True), layer("Steel_frame", "steel", grille+stripe, finish="painted"), layer("Steel_deck", "steel", deck, finish="painted"),
        layer("Lamp", "lamp", lamps), layer("Plastic", "plastic", seat+steer)]+wl, {"parts": parts}


@piece("wood_chipper")
def wood_chipper():
    # towed wood chipper 2.3 m long, 1.75 m high; hitch toward -x, feed hopper toward +x
    hopper = [grp("hopper", [poly("o", [(.2, .7), (.98, 1.0), (.78, 1.62), (.18, 1.02)], -.3, .3, LIGHT),
                             poly("i", [(.3, .8), (1.12, 1.11), (.92, 1.73), (.28, .98)], -.26, .26, DARK, mode="sub")])]
    lip = [grp("rim", [box("r", [0, 0, 0], [.07, .7, .66], LIGHT, round=.2), box("h", [0, 0, 0], [.2, .57, .52], LIGHT, mode="sub")], at=[.89, 1.31, 0], rotate=[0, 0, 18])]
    drum = [cyl("drum", [.08, .82, 0], .32, .34, GREY, axis="z", round=.15), cyl("cover", [.08, .82, .19], .19, .07, GREY, axis="z", round=.3),
            bx("base", -.2, .34, .48, .72, -.19, .19, GREY, round=.1)]
    chute = [grp("chute", [bent("duct", [(-.04, 1.05, 0), (-.08, 1.55, 0), (-.25, 1.73, 0), (-.56, 1.69, 0)], .11, GREY, f=.2, seg=6),
                           rod("bore", [-.7, 1.675, 0], [-.35, 1.722, 0], .09, DARK, mode="sub")]),
             cyl("collar", [-.045, 1.14, 0], .135, .06, GREY, round=.2), box("flap", [-.57, 1.76, 0], [.2, .03, .22], GREY, rotate=[0, 0, 12], round=.3)]
    frame = [bx("beam", -1.2, .4, .45, .53, -.07, .07, STEEL, round=.2), bx("cross", -.04, .16, .34, .5, -.36, .36, STEEL), rod("axle", [.06, .3, -.48], [.06, .3, .48], .035, STEEL),
             bx("drop", .0, .12, .28, .48, -.25, .25, STEEL), rod("jack", [-.82, .03, 0], [-.82, .5, 0], .033, STEEL), cyl("pad", [-.82, .018, 0], .08, .036, STEEL, round=.2),
             grp("eye", [torus("e", [-1.25, .49, 0], .05, .022, STEEL)]), rod("strut", [.3, .5, 0], [.55, .82, 0], .035, STEEL)]
    bolt = [cyl("hub", [.08, .82, .23], .055, .05, BLACK, axis="z", round=.3), grp("bolts", [cyl("b", [0, 0, 0], .018, .04, BLACK, axis="z")], at=[.08, .82, .22], repeat=rad(6, .13, "z"))]
    wl, parts = wheels([([.06, .3, .46], .3, .17), ([.06, .3, -.46], .3, .17)], axis="z")
    return "Wood chipper on a trailer: feed hopper, cutting drum, curved discharge chute, drawbar with jack, two wheels", [
        layer("Steel", "steel", hopper+lip+drum+chute, finish="painted", hollow=True), layer("Steel_frame", "steel", frame), layer("Cast_iron", "cast_iron", bolt)]+wl, {"parts": parts}


@piece("snow_blower")
def snow_blower():
    # two-stage snow blower 0.75 wide, 1.45 long, 1.1 high; auger to +z
    house = [grp("housing", [bx("o", -.37, .37, .05, .5, .2, .66, LIGHT, round=.2), cyl("back", [0, .27, .42], .26, 1.0, LIGHT, axis="x", mode="intersect", blend=.02),
                             bx("open", -.34, .34, .06, .7, .36, .9, LIGHT, mode="sub", round=.15), cyl("bowl", [0, .27, .4], .205, .68, LIGHT, axis="x", mode="sub")]),
             bx("cheek", .34, .37, .03, .42, .34, .68, LIGHT, mirror="x", round=.3)]
    scraper = [bx("scraper", -.37, .37, .02, .07, .25, .66, DARK, round=.2), bx("shoe", .37, .39, 0, .07, .5, .7, DARK, mirror="x", round=.3)]
    auger = [rod("axle", [-.35, .24, .46], [.35, .24, .46], .028, STEEL),
             grp("blades", [ring_turn("blade", [.11+.085*i, .24, .46], (-1)**i*18) for i in range(3)], mirror="x"),
             cyl("impeller", [0, .24, .42], .1, .06, STEEL, axis="x")]
    chute = [grp("chute", [bent("duct", [(0, .42, .24), (0, .8, .2), (0, .98, .3), (0, .98, .42)], .075, GREY, f=.14, seg=5),
                           rod("bore", [0, .98, .3], [0, .98, .55], .058, DARK, mode="sub")]), cyl("collar", [0, .5, .235], .11, .06, GREY, round=.25)]
    engine = [bx("block", -.2, .2, .27, .58, -.18, .15, DARK, round=.15), cyl("starter", [.2, .45, -.02], .11, .08, DARK, axis="x", round=.3),
              bx("top", -.14, .14, .57, .66, -.14, .1, DARK, round=.35), bx("frame", -.18, .18, .12, .3, -.3, .26, DARK, round=.15)]
    tank = [bx("tank", -.15, .15, .64, .75, -.16, .06, GREY, round=.4)]
    cap = [cyl("cap", [.06, .76, -.05], .032, .03, BLACK, round=.25), cyl("knob", [.25, .45, -.02], .04, .03, BLACK, axis="x", round=.3)]
    handles = [bent("bar", [(.19, .25, -.24), (.22, .62, -.45), (.25, .98, -.7), (.27, 1.02, -.79)], .022, BLACK, f=.08, mirror="x"),
               rod("brace", [-.21, .6, -.44], [.21, .6, -.44], .018, BLACK)]
    grips = [rod("grip", [.258, .995, -.715], [.285, 1.035, -.84], .031, BLACK, round_=.5, mirror="x")]
    panel = [box("panel", [0, .9, -.63], [.48, .09, .15], GREY, rotate=[32, 0, 0], round=.3)]
    levers = [rod("lever", [.12, .92, -.63], [.14, 1.07, -.56], .012, BLACK, mirror="x"), ball("knob", [.14, 1.075, -.557], .045, RED, mirror="x")]
    wl, parts = wheels([([.31, .18, -.18], .18, .14), ([-.31, .18, -.18], .18, .14)])
    axle = [rod("axle", [-.3, .18, -.18], [.3, .18, -.18], .025, STEEL)]
    return "Snow blower: open auger housing with spiral blades, discharge chute, engine, control panel, two handlebars, wheels", [
        layer("Steel", "steel", house+chute+tank+panel, finish="painted", hollow=True), layer("Steel_frame", "steel", scraper+handles, finish="painted"), layer("Steel_auger", "steel", auger+axle),
        layer("Cast_iron", "cast_iron", engine), layer("Rubber", "rubber", grips+cap), layer("Plastic", "plastic", levers)]+wl, {"parts": parts}


def ring_turn(n, at, a):
    return grp(n, [cyl("o", [0, 0, 0], .17, .018, DARK, axis="x"), cyl("i", [0, 0, 0], .115, .1, DARK, axis="x", mode="sub"), rod("spoke", [0, -.14, 0], [0, .14, 0], .016, DARK)], at=at, rotate=[a*2 % 360 if False else 0, a, a*3])


@piece("pressure_washer")
def pressure_washer():
    # electric pressure washer 0.9 m high, 0.38 wide
    body = [grp("body", [poly("side", [(-.16, .05), (.16, .02), (.19, .2), (.13, .46), (-.1, .48), (-.16, .4)], -.15, .15, LIGHT, rotate=[0, -90, 0], soft=.05),
                         box("round", [0, .26, 0], [.32, .62, .46], LIGHT, round=.4, mode="intersect", blend=.02),
                         bx("vent", -.07, .07, .23, .245, .12, .3, LIGHT, mode="sub", repeat=lin(1, 4, 1, 0, .034))]),
            bx("foot", .06, .14, 0, .05, .08, .17, LIGHT, mirror="x", round=.3)]
    dark = [bx("core", -.08, .08, .2, .35, .05, .13, BLACK), bx("cap", -.09, .09, .46, .53, -.12, .06, BLACK, round=.4),
            torus("port", [0, .11, .178], .038, .016, BLACK, axis="z"), cyl("portin", [0, .11, .165], .034, .03, DARK, axis="z"),
            rod("axle", [-.2, .11, -.13], [.2, .11, -.13], .016, BLACK)]
    frame = [bent("frame", [(.11, .42, -.1), (.11, .88, -.14), (-.11, .88, -.14), (-.11, .42, -.1)], .018, BLACK, f=.05),
             rod("cross", [-.11, .6, -.12], [.11, .6, -.12], .015, BLACK)]
    reel = [cyl("drum", [0, .67, -.085], .045, .11, BLACK, axis="z"), cyl("flange", [0, .67, -.022], .062, .018, "#5a5f65", axis="z", round=.3),
            cyl("flange2", [0, .67, -.12], .11, .016, BLACK, axis="z", round=.3), cyl("knob", [0, .67, -.005], .025, .035, LIGHT, axis="z", round=.3)]
    wound = [torus(f"coil{i}", [0, .67, z], R, .011, BLACK, axis="z") for i, (z, R) in enumerate([(-.042, .085), (-.07, .09), (-.098, .085), (-.056, .065), (-.085, .065)])]
    hose = [bent("hose", [(.085, .66, -.07), (.22, .55, -.05), (.25, .15, 0), (.28, .012, .02), (.34, .012, .06)], .011, BLACK, f=.08, seg=5),
            torus("floor1", [.34, .012, -.05], .11, .012, BLACK), torus("floor2", [.345, .033, -.045], .1, .012, BLACK)]
    gun = [spl("gungrip", [[-.175, .6, .0, .022], [-.19, .72, 0, .025], [-.2, .79, 0, .025]], DARK),
           bx("gunhead", -.23, -.17, .76, .83, -.025, .1, DARK, round=.3), rod("lance", [-.2, .62, 0], [-.19, .14, .03], .011, DARK),
           bx("holder", -.18, -.1, .4, .45, -.03, .03, DARK), bx("holder2", -.19, -.11, .66, .7, -.135, .015, DARK)]
    red = [box("trigger", [-.2, .73, .033], [.014, .07, .02], RED, round=.3)]
    wl, parts = wheels([([.19, .11, -.13], .11, .06), ([-.19, .11, -.13], .11, .06)])
    return "Pressure washer: grey motor body with vents and water port, tall handle frame, hose reel, spray gun, coiled hose, two wheels", [
        layer("Plastic", "plastic", body, hollow=True), layer("Plastic_dark", "plastic", dark+frame+reel), layer("Plastic_gun", "plastic", gun), layer("Rubber_hose", "rubber", wound+hose), layer("Plastic_trigger", "plastic", red)]+wl, {"parts": parts}


@piece("cement_mixer")
def cement_mixer():
    # site mixer 1.4 m high, 0.95 wide; drum mouth tipped up toward +z
    tilt, C = 52, (0, .9, 0)
    prof = [[.14, -.34], [.27, -.28], [.34, -.1], [.35, .04], [.27, .28], [.25, .33]]
    drum = [grp("drum", [shell("pot", prof, .022, LIGHT, floor=.03, inside="#4d5156"),
                         torus("lip", [0, .33, 0], .245, .022, LIGHT), torus("belt", [0, -.02, 0], .35, .018, LIGHT),
                         bx("paddle", .2, .33, -.2, .18, -.012, .012, GREY, mirror="x"), bx("paddle2", -.012, .012, -.2, .18, .2, .33, GREY, mirror="z")], at=list(C), rotate=[tilt, 0, 0])]
    yoke = [bent("yoke", [(.43, .9, 0), (.4, .56, -.08), (0, .46, -.2), (-.4, .56, -.08), (-.43, .9, 0)], .028, STEEL, f=.12),
            rod("trunnion", [.3, .9, 0], [.53, .9, 0], .028, STEEL), rod("trunnion2", [-.45, .9, 0], [-.3, .9, 0], .028, STEEL),
            rod("shaft", [0, .46, -.2], [0, .71, -.24], .035, STEEL)]
    legs = [rod("upright", [.43, .92, 0], [.43, .42, 0], .03, STEEL, mirror="x"),
            rod("legf", [.43, .5, 0], [.36, .04, .42], .027, STEEL, mirror="x"), rod("legb", [.43, .5, 0], [.4, .13, -.38], .027, STEEL, mirror="x"),
            rod("rail", [.4, .25, -.26], [-.4, .25, -.26], .022, STEEL), rod("rail2", [.385, .25, .24], [-.385, .25, .24], .022, STEEL),
            bx("foot", .31, .41, 0, .045, .38, .48, STEEL, mirror="x", round=.3), rod("axle", [-.45, .13, -.38], [.45, .13, -.38], .02, STEEL)]
    motor = [bx("box", -.62, -.43, .72, 1.06, -.13, .13, DARK, round=.2), bx("lid", -.6, -.45, 1.04, 1.1, -.11, .11, DARK, round=.45),
             cyl("switch", [-.625, .92, .05], .025, .02, RED, axis="x")]
    hand = [torus("rim", [.55, .9, 0], .23, .018, STEEL, axis="x"), cyl("hub", [.55, .9, 0], .045, .07, STEEL, axis="x", round=.3),
            grp("spokes", [rod("s1", [0, -.23, 0], [0, .23, 0], .012, STEEL), rod("s2", [0, 0, -.23], [0, 0, .23], .012, STEEL)], at=[.55, .9, 0])]
    wl, parts = wheels([([.48, .13, -.38], .13, .07), ([-.48, .13, -.38], .13, .07)])
    axis = [0, round(cs(tilt), 4), round(sn(tilt), 4)]
    parts["drum"] = part(["Steel_drum"], "spin", C, axis)
    return "Cement mixer: empty tilted drum on a yoke, hand wheel, motor box, steel legs and two wheels", [
        layer("Steel_drum", "steel", drum, finish="painted"), layer("Steel", "steel", yoke+legs+hand, finish="painted"), layer("Plastic", "plastic", motor)]+wl, {"parts": parts}


@piece("road_barrier")
def road_barrier():
    # water-filled plastic road barrier 1.5 m long, 0.8 high, 0.45 base
    def body(n, c, g):
        return [poly("foot", [(-.22-g, .0), (.22+g, 0), (.22+g, .14), (-.22-g, .14)], -.75, .75, c, rotate=[0, 90, 0], soft=.02),
                poly("slope", [(-.22-g, .13), (.22+g, .13), (.11+g, .3), (-.11-g, .3)], -.75, .75, c, rotate=[0, 90, 0], soft=.02),
                poly("wall", [(-.11-g, .29), (.11+g, .29), (.075+g, .8), (-.075-g, .8)], -.75, .75, c, rotate=[0, 90, 0], soft=.02)]
    W = "#e9e7e0"
    white = [grp("b", [grp("u", body("b", W, 0)), bx("slot", .24, .48, -.05, .07, -.4, .4, W, mode="sub", mirror="x", round=.2)]),
             cyl("peg", [.62, .83, 0], .04, .09, W, mirror="x", round=.2)]
    stripes = [grp("s", [grp("u", body("s", "#d8602c", .006)),
                         grp("bars", [box("bar", [0, .53, 0], [.13, .8, .6], "#d8602c", rotate=[0, 0, -35])], repeat=lin(5, 1, 1, .29), mode="intersect"),
                         bx("band", -.7, .7, .33, .74, -.4, .4, "#d8602c", mode="intersect")])]
    return "Road barrier: white plastic block with wide base, orange slanted stripes, pegs and fork slots", [
        layer("Plastic", "plastic", white, hollow=True), layer("Plastic_stripes", "plastic", stripes, hollow=True)]


run(__file__)
