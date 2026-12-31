"""Grow sheet 36, rows 7 and 8: ride-on and model toys, toys, and five pieces of furniture."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def wheel(i, x, y, z, R, w, tyre, rim, hub, spokes=0, mats=("rubber", "steel"), finish="painted"):
    """Wheel on an x axle: tyre ring, rim disc or spokes, hub cap on the outer side. Returns (layers, part)."""
    o = 1 if x > 0 else -1
    T = [torus("tyre", [x, y, z], R-w/2, w/2, tyre, axis="x")]
    if spokes:
        M = [torus("rim", [x, y, z], R-w*1.15, w*.28, rim, axis="x"), cyl("hub", [x, y, z], R*.16, w*1.3, hub, axis="x")]
        for k in range(spokes):
            a = 2*math.pi*k/spokes
            M.append(rod(f"spoke{k}", [x, y, z], [x, y+(R-w)*math.sin(a), z+(R-w)*math.cos(a)], max(w*.14, .0036), hub))
    else:
        M = [cyl("disc", [x, y, z], R-w*.9, w*.55, rim, axis="x"), cyl("cap", [x+o*w*.3, y, z], R*.3, w*.5, hub, axis="x", round=.4)]
    names = [f"{mats[0].capitalize()}_tyre_{i}", f"{mats[1].capitalize()}_wheel_{i}"]
    return [layer(names[0], mats[0], T), layer(names[1], mats[1], M, finish=finish if mats[1] != "rubber" else None)], part(names, "spin", [x, y, z], [1, 0, 0])

def wheels(rows, **k):
    L, P_ = [], {}
    for i, (x, y, z, R, w) in enumerate(rows, 1):
        l, p = wheel(i, x, y, z, R, w, **k); L += l; P_[f"wheel_{i}"] = p
    return L, P_


@piece("toy_wagon")
def toy_wagon():
    # tray .60 x .30 x .09, wheels .15, about .95 m long with the pull handle
    R, B, W = "#c4342c", "#2b2a2c", "#efece4"
    tray = [bx("tray", -.16, .16, .16, .26, -.31, .31, R, round=.3), bx("flare", -.163, .163, .24, .262, -.313, .313, R, round=.4),
            bx("well", -.142, .142, .178, .34, -.292, .292, R, mode="sub", round=.25)]
    frame = [bx("spine", -.04, .04, .125, .165, -.24, .24, B, round=.15), rod("axle_r", [-.17, .075, -.20], [.17, .075, -.20], .011, B), rod("axle_f", [-.17, .075, .20], [.17, .075, .20], .011, B),
             bx("strut_r", -.07, .07, .07, .14, -.215, -.185, B, round=.2), bx("strut_f", -.07, .07, .07, .14, .185, .215, B, round=.2), bx("tongue", -.025, .025, .06, .095, .20, .325, B, round=.3)]
    handle = [rod("pin", [-.035, .082, .315], [.035, .082, .315], .014, B), bent("shaft", [(0, .082, .315), (0, .11, .36), (0, .48, .50)], .011, B, f=.04),
              bent("loop", [(0, .48, .50), (-.055, .505, .51), (-.05, .565, .532), (.05, .565, .532), (.055, .505, .51), (0, .48, .50)], .012, B, f=.025)]
    L, Pw = wheels([(x, .075, z, .075, .036) for z in (.20, -.20) for x in (.182, -.182)], tyre=B, rim=W, hub=R)
    Pw["handle"] = part(["Steel_handle"], "hinge", [0, .082, .315], [1, 0, 0])
    return "Red toy wagon: deep tray with flared rim, black undercarriage, four white-rimmed wheels and a pull handle", [layer("Steel", "steel", tray, hollow=True, finish="painted"), layer("Steel_frame", "steel", frame, finish="painted"), layer("Steel_handle", "steel", handle, finish="painted"), *L], {"parts": Pw, "style": ["toy"]} if False else {"parts": Pw}


@piece("pedal_car")
def pedal_car():
    # child's pedal car 1.0 m long, .50 wide, .55 high; grille to +z
    R, Rd, S_, B, W = "#bd2f29", "#8f231f", "#c9ccd0", "#27262a", "#eeeae0"
    hood = [spl("hood", [[0, .30, .02, .135], [0, .295, .20, .12], [0, .29, .29, .11]], R),
            bx("floor", -.17, .17, .13, .28, -.36, .12, R, round=.45), spl("tail", [[0, .29, -.20, .15], [0, .30, -.30, .14], [0, .27, -.41, .085]], R, blend=.04),
            bx("belly", -.095, .095, .18, .385, .25, .40, R, round=.3, blend=.02),
            bx("cockpit", -.125, .125, .19, .65, -.29, .02, R, mode="sub", round=.45)]
    louvres = grp("louvres", [box("slot", [.125, .285, .12], [.04, .09, .012], Rd, mirror="x", repeat=lin(1, 1, 6, 0, 0, .033))], mode="sub")
    grille = [bx("shell", -.095, .095, .17, .41, .385, .43, S_, round=.45), bx("face", -.07, .07, .19, .385, .42, .46, S_, mode="sub", round=.3)]
    bars = [rod(f"bar{k}", [x, .19, .422], [x, .385, .422], .005, "#9da1a7") for k, x in enumerate((-.052, -.026, 0, .026, .052))] + [ball("cap", [0, .415, .405], .032, S_),
            bx("bumper", -.14, .14, .145, .175, .40, .44, S_, round=.4), rod("lamp_bar", [-.14, .265, .39], [.14, .265, .39], .009, S_)]
    lamps = [ball("lamp", [.14, .275, .40], [.07, .07, .06], S_, mirror="x")]
    glass = [cyl("lens", [.14, .275, .428], .025, .012, "#e8eef0", axis="z", round=.3, mirror="x")]
    seat = [bx("cushion", -.12, .12, .185, .225, -.27, -.10, B, round=.5), bx("back", -.125, .125, .21, .40, -.30, -.255, B, round=.6)]
    steer = [torus("ring", [0, .50, -.035], .085, .013, B, axis="z"), rod("spoke", [-.08, .50, -.035], [.08, .50, -.035], .008, B), rod("column", [0, .50, -.035], [0, .36, .07], .012, B), ball("boss", [0, .50, -.035], .035, B)]
    steer[0] = grp("tilt", [steer[0]])
    axles = [rod("axle_f", [-.23, .13, .30], [.23, .13, .30], .013, B), rod("axle_r", [-.23, .14, -.28], [.23, .14, -.28], .013, B), bx("post_f", -.05, .05, .12, .20, .275, .325, B, round=.2),
             bx("post_r", -.07, .07, .13, .20, -.305, -.255, B, round=.2)]
    L, Pw = wheels([(x, y, z, r, .042) for z, y, r in ((.30, .13, .13), (-.28, .14, .14)) for x in (.228, -.228)], tyre=B, rim=W, hub=R)
    # red centres inside the white walls
    for i, (x, y, z) in enumerate([(x, y, z) for z, y in ((.30, .13), (-.28, .14)) for x in (.228, -.228)], 1):
        o = 1 if x > 0 else -1
        L.append(layer(f"Steel_centre_{i}", "steel", [cyl("centre", [x+o*.012, y, z], .058, .012, R, axis="x", round=.3), ball("pin", [x+o*.022, y, z], .028, S_)], finish="painted"))
        Pw[f"wheel_{i}"]["layers"].append(f"Steel_centre_{i}")
    return "Red pedal car: long louvred bonnet, chrome grille and lamps, open cockpit with black seat and wheel, whitewall wheels", [layer("Steel", "steel", hood+[louvres], hollow=True, finish="painted"), layer("Steel_chrome", "stainless_steel", grille+bars+lamps, finish="polished"),
        layer("Clear_glass", "clear_glass", glass), layer("Leather", "leather", seat), layer("Plastic_steering", "plastic", steer), layer("Steel_axles", "steel", axles, finish="painted"), *L], {"parts": Pw}


@piece("remote_control_car")
def remote_control_car():
    # toy monster buggy .36 m long with its hand controller lying against the front wheel
    B, BL, O, G, D = "#26262a", "#2f4f7c", "#e0762c", "#5f636a", "#3a3b40"
    body = [spl("nose", [[0, .105, .145, .032], [0, .12, .08, .048], [0, .125, -.02, .055]], BL), bx("tub", -.06, .06, .085, .145, -.12, .08, BL, round=.45, blend=.015),
            bx("cab", -.048, .048, .13, .197, -.085, .035, BL, round=.4, blend=.008),
            box("windscreen", [0, .20, .048], [.10, .05, .03], BL, mode="sub", rotate=[-45, 0, 0])]
    glass = [box("front_pane", [0, .173, .027], [.072, .034, .008], "#1c2430", rotate=[-45, 0, 0]), bx("side_pane", -.0495, .0495, .15, .18, -.065, .005, "#1c2430", round=.4)]
    trim = [bx("stripe", -.014, .014, .15, .1765, .045, .11, O, round=.4, rotate=[0, 0, 0]), bx("flash", -.063, .063, .10, .118, -.10, .06, O, round=.4), ball("lamp", [.026, .112, .172], .018, "#dfe6ea", mirror="x")]
    wing = [bx("plate", -.10, .10, .215, .228, -.195, -.135, B, round=.3), bx("lip", -.10, .10, .222, .236, -.20, -.185, B, round=.3), bx("end", .092, .106, .20, .245, -.20, -.13, O, round=.3, mirror="x"),
            rod("stay", [.035, .13, -.11], [.055, .218, -.165], .007, B, mirror="x")]
    chassis = [bx("plate", -.045, .045, .065, .09, -.14, .15, B, round=.25), bx("bumper", -.07, .07, .062, .085, .15, .178, B, round=.45),
               rod("axle_f", [-.12, .065, .115], [.12, .065, .115], .009, G), rod("axle_r", [-.12, .065, -.115], [.12, .065, -.115], .009, G),
               rod("shock_f", [.04, .12, .09], [.095, .068, .115], .009, O, mirror="x"), rod("shock_r", [.045, .125, -.09], [.095, .068, -.115], .009, O, mirror="x"),
               rod("aerial", [-.04, .14, -.11], [-.045, .25, -.13], .004, B)]
    L, Pw = wheels([(x, .065, z, .065, .046) for z in (.115, -.115) for x in (.125, -.125)], tyre=B, rim=O, hub=D, mats=("rubber", "plastic"), finish=None)
    for i, (x, z) in enumerate([(x, z) for z in (.115, -.115) for x in (.125, -.125)]):
        L[2*i]["shapes"] += [box(f"lug{k}", [x, .065+.058*math.sin(math.radians(a)), z+.058*math.cos(math.radians(a))], [.047, .014, .016], B, rotate=[-a+90, 0, 0], mode="sub") for k, a in enumerate(range(0, 360, 36))]
    # controller lies flat, its left grip against the front right tyre
    cx, cz = .175, .205
    pad = [bx("top", cx-.062, cx+.062, 0, .03, cz-.028, cz+.03, D, round=.5), spl("grip_l", [[cx-.047, .016, cz, .018], [cx-.062, .016, cz+.058, .015]], D, blend=.012),
           spl("grip_r", [[cx+.047, .016, cz, .018], [cx+.062, .016, cz+.058, .015]], D, blend=.012), rod("feeler", [cx, .016, cz-.02], [cx, .016, cz-.075], .006, D),
           rod("link", [cx-.05, .016, cz-.01], [.14, .022, .14], .008, D)]
    keys = [cyl("stick", [cx-.028, .036, cz], .013, .02, B, round=.3), ball("knob", [cx-.028, .046, cz], [.022, .012, .022], G),
            cyl("red1", [cx+.03, .03, cz-.01], .007, .012, O, round=.3), cyl("red2", [cx+.042, .03, cz+.006], .007, .012, "#c4342c", round=.3), cyl("red3", [cx+.018, .03, cz+.006], .007, .012, "#c4342c", round=.3)]
    return "Remote control buggy: blue body with orange flash, rear wing, big knobbly tyres, and its controller beside it", [layer("Plastic", "plastic", body, hollow=True), layer("Plastic_window", "plastic", glass, rough=.1), layer("Plastic_trim", "plastic", trim),
        layer("Plastic_wing", "plastic", wing), layer("Plastic_chassis", "plastic", chassis), layer("Plastic_remote", "plastic", pad, hollow=True), layer("Plastic_keys", "plastic", keys), *L], {"parts": Pw}


@piece("drone")
def drone():
    # camera quadcopter .42 m tip to tip, .17 high
    G, D, R, B = "#8d9298", "#4a4d53", "#c4342c", "#232428"
    Y = .115
    body = [spl("hull", [[0, Y, -.055, .034], [0, Y+.004, .0, .045], [0, Y, .06, .028]], G), bx("waist", -.045, .045, Y-.025, Y+.02, -.05, .05, G, round=.6, blend=.02)]
    arms, motors, red, skid, props, parts, L = [], [], [], [], [], {}, []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)), 1):
        mx, mz = sx*.125, sz*.115
        body.append(spl(f"arm{i}", [[sx*.025, Y, sz*.025, .022], [sx*.08, Y+.004, sz*.075, .014], [mx, Y+.004, mz, .013]], G, blend=.02))
        motors += [cyl(f"motor{i}", [mx, Y+.012, mz], .019, .036, D, round=.2), cyl(f"spindle{i}", [mx, Y+.036, mz], .005, .016, D)]
        if sz > 0: red.append(ball(f"led{i}", [mx*.96, Y-.008, mz*.96], .022, R))
        a = 25 if sx*sz > 0 else -35
        blades = [box("blade", [s*.043, 0, 0], [.08, .006, .019], B, round=.6, rotate=[s*9, 0, 0]) for s in (1, -1)] + [cyl("boss", [0, 0, 0], .009, .013, B, round=.3)]
        L.append(layer(f"Plastic_prop_{i}", "plastic", [grp("prop", blades, at=[mx, Y+.046, mz], rotate=[0, a, 0])]))
        parts[f"prop_{i}"] = part([f"Plastic_prop_{i}"], "spin", [mx, Y+.046, mz], [0, 1, 0])
    skid = [bent("skid", [(.03, Y-.015, .045), (.075, .006, .075), (.075, .006, -.075), (.03, Y-.015, -.045)], .0065, D, f=.025, mirror="x")]
    cam = [bx("yoke", -.012, .012, Y-.055, Y-.02, .035, .055, D, round=.2), ball("head", [0, Y-.06, .052], [.05, .044, .046], D), cyl("barrel", [0, Y-.06, .078], .015, .018, B, axis="z", round=.2)]
    lens = [ball("lens", [0, Y-.06, .087], [.018, .018, .008], "#33465a")]
    return "Grey quadcopter drone: rounded hull, four arms with motors and two-blade rotors, landing skids, camera underneath", [layer("Plastic", "plastic", body, hollow=True), layer("Plastic_motors", "plastic", motors), layer("Plastic_red", "plastic", red), layer("Plastic_skid", "plastic", skid), layer("Plastic_camera", "plastic", cam), layer("Clear_glass", "clear_glass", lens), *L], {"parts": parts}


@piece("model_airplane")
def model_airplane():
    # fighter model, span .48, .40 long, nose to +z, on a black stand
    G, Gd, B, S_, BL, Y = "#a3aca6", "#7f8a86", "#25252a", "#cfd3d6", "#3a5a8c", "#d8b13c"
    fus = [lathe("fuselage", [0, .20, 0], [[.007, -.19], [.017, -.13], [.031, -.04], [.037, .04], [.035, .10], [.028, .145]], G, axis="z"),
           spl("spine", [[0, .222, .02, .019], [0, .214, -.06, .016], [0, .205, -.12, .01]], G, blend=.015)]
    half = [(0, -.035), (.235, -.005), (.24, .02), (.22, .035), (0, .07)]
    def plate(n, pts, y, t, c): return poly(n, pts, -t/2, t/2, c, soft=.003, at=[0, y, 0], rotate=[90, 0, 0])
    wings = [plate("wing_r", half, .185, .011, G), plate("wing_l", [(-x, z) for x, z in half][::-1], .185, .011, G)]
    tail = [(0, -.19), (.09, -.175), (.092, -.158), (.075, -.15), (0, -.125)]
    wings += [plate("tail_r", tail, .205, .008, G), plate("tail_l", [(-x, z) for x, z in tail][::-1], .205, .008, G)]
    # fin in the side plane: local x is world z (reversed)
    fin = poly("fin", [(.12, .205), (.19, .205), (.192, .28), (.18, .295), (.162, .29)], -.0045, .0045, G, soft=.003, rotate=[0, 90, 0])
    canopy = [spl("canopy", [[0, .232, .055, .016], [0, .241, .02, .021], [0, .228, -.035, .012]], "#8fb0c4")]
    frame = [torus("frame", [0, .230, .028], .022, .0032, Gd, axis="z")]
    roundel = [cyl("ring", [s*.16, .191, .013], .022, .003, BL) for s in (1, -1)] + [cyl("dot", [s*.16, .1928, .013], .009, .003, "#e8e4d8") for s in (1, -1)]
    spinner = [lathe("spinner", [0, .20, 0], [[.028, .145], [.022, .172], [.010, .19], [.002, .196]], S_, axis="z"), cyl("hub", [0, .20, .143], .024, .012, B, axis="z")]
    blades = [grp("blades", [grp(f"b{k}", [box("blade", [0, .05, 0], [.018, .085, .0055], B, round=.6), box("tip", [0, .09, 0], [.015, .012, .0065], Y, round=.4)], rotate=[0, 0, 20+120*k]) for k in range(3)], at=[0, .20, .158])]
    pipes = [box("pipe", [.033, .212, .095], [.008, .009, .012], B, mirror="x", repeat=lin(1, 1, 4, 0, 0, -.018))]
    stand = [bx("base", -.075, .075, 0, .022, -.075, .065, B, round=.15), bx("step", -.06, .06, .02, .03, -.055, .045, B, round=.2),
             box("post", [0, .095, -.008], [.022, .14, .038], B, rotate=[10, 0, 0], round=.2), bx("cradle", -.014, .014, .155, .172, -.035, .04, B, round=.3)]
    plaque = [bx("plaque", -.035, .035, .006, .017, .062, .068, "#b99a4e", round=.1)]
    return "Model fighter plane on a black stand: tapered wings with roundels, bubble canopy, three-blade propeller", [layer("Plastic", "plastic", fus+wings+[fin], hollow=True), layer("Clear_glass", "clear_glass", canopy, hollow=True), layer("Plastic_marks", "plastic", roundel+frame),
        layer("Plastic_prop", "plastic", spinner+blades), layer("Plastic_dark", "plastic", pipes), layer("Plastic_stand", "plastic", stand), layer("Brass", "brass", plaque)], {"mount": "surface", "is": "model_airplane", "depicts": "airplane", "parts": {"propeller": part(["Plastic_prop"], "spin", [0, .20, .158], [0, 0, 1])}}


@piece("model_ship")
def model_ship():
    # three-masted model ship, .56 m over the bowsprit, .46 high, on a cradle; bow to -x
    H, Hd, Dk, C, M, R = "#a9713f", "#3d2a22", "#c89a62", "#e9dfc6", "#7a5231", "#b23a2c"
    def hullshape(n, grow, c):
        return grp(n, [spl("keelbody", [[-.215, .125, 0, .016], [-.14, .11, 0, .052+grow], [.02, .108, 0, .062+grow], [.15, .12, 0, .05+grow], [.195, .13, 0, .036+grow]], c)])
    lower = [hullshape("h", 0, H), bx("cut", -.3, .3, .135, .3, -.1, .1, H, mode="sub"), bx("stern", .12, .215, .115, .172, -.047, .047, H, round=.25), bx("bow", -.205, -.13, .12, .15, -.022, .022, H, round=.3, blend=.02),
             bx("well", .13, .205, .158, .25, -.037, .037, H, mode="sub", round=.2)]
    dark = [grp("low", [hullshape("h", .0025, Hd), bx("keep", -.3, .3, 0, .093, -.1, .1, Hd, mode="intersect")]), bx("keel", -.17, .16, .042, .075, -.006, .006, Hd, round=.2)]
    deck = [grp("deck", [hullshape("h", -.007, Dk), bx("keep", -.19, .125, .132, .139, -.1, .1, Dk, mode="intersect")])]
    wale = [grp("wale", [hullshape("h", .003, M), bx("keep", -.3, .3, .126, .14, -.1, .1, M, mode="intersect"), grp("in", [hullshape("h2", -.006, M)], mode="sub")])]
    ports = [box("port", [-.105+.045*k, .112, s*(.063 if 0 < k < 5 else .057)], [.016, .014, .008], Hd) for k in range(6) for s in (1, -1)]
    spars = [rod("bowsprit", [-.18, .145, 0], [-.30, .21, 0], .006, M)]
    sails, lines = [], []
    def sail(n, x, y0, y1, w, yaw):
        h = y1-y0; Rr = h*.9; cx = math.sqrt(Rr*Rr-(h/2)**2); ym = (y0+y1)/2
        sh = grp(n, [cyl("o", [cx, ym, 0], Rr, w, C, axis="z"), cyl("i", [cx, ym, 0], Rr-.0065, w+.02, C, axis="z", mode="sub"),
                     bx("keep", -Rr, .001, y0, y1, -w, w, C, mode="intersect")])
        spar = rod("yard", [0, y1, -w/2-.008], [0, y1, w/2+.008], .0048, M)
        return grp(n+"_s", [sh], at=[x, 0, 0], rotate=[0, yaw, 0]), grp(n+"_y", [spar], at=[x, 0, 0], rotate=[0, yaw, 0])
    for i, (x, top, ws) in enumerate(((-.105, .40, (.15, .125, .095)), (.015, .45, (.17, .14, .105)), (.13, .385, (.12, .10, .075)))):
        spars.append(rod(f"mast{i}", [x, .12, 0], [x, top+.02, 0], .0065, M))
        base = .185; span = top-base
        for j, (f0, f1) in enumerate(((0, .39), (.41, .73), (.75, .98))):
            s, y = sail(f"sail{i}{j}", x-.008, base+f0*span, base+f1*span, ws[j], 48)
            sails.append(s); spars.append(y)
    flag = [bx("flag", .017, .06, .453, .475, -.0033, .0033, R, round=.3)]
    jib = [poly("jib", [(-.285, .208), (-.14, .19), (-.115, .34)], -.0032, .0032, C), poly("jib2", [(-.245, .19), (-.155, .165), (-.15, .26)], .005, .0114, C)]
    jib[1] = grp("jib2g", [poly("jib2", [(-.25, .188), (-.17, .165), (-.15, .25)], -.0032, .0032, C)], at=[0, 0, 0])
    lines = [rod("stay_fore", [-.30, .21, 0], [-.105, .41, 0], .0032, Hd), rod("stay_jib", [-.245, .18, 0], [-.11, .30, 0], .0032, Hd), rod("stay_main", [-.105, .40, 0], [.015, .465, 0], .0032, Hd),
             rod("stay_miz", [.015, .465, 0], [.13, .40, 0], .0032, Hd), rod("stay_aft", [.13, .40, 0], [.205, .17, 0], .0032, Hd)]
    for x, y in ((-.105, .33), (.015, .37), (.13, .32)):
        lines.append(rod(f"shroud{int(x*1000)}", [x, y, 0], [x+.035, .137, .056], .0032, Hd, mirror="z"))
    cradle = [bx("plinth", -.14, .14, 0, .022, -.055, .055, M, round=.2), box("chock", [-.08, .042, 0], [.022, .05, .06], Hd, round=.2), box("chock2", [.085, .042, 0], [.022, .05, .06], Hd, round=.2)]
    return "Model sailing ship: wooden hull with dark bottom and gun ports, three masts of billowing square sails, jibs and rigging, on a cradle", [layer("Wood", "lumber", lower+wale+spars, finish="varnished"), layer("Wood_dark", "lumber", dark+ports, finish="painted"), layer("Pine", "pine", deck),
        layer("Cloth_sail", "canvas", sails+jib), layer("Rope", "rope", lines), layer("Cloth_flag", "cloth", flag), layer("Wood_stand", "lumber", cradle, finish="varnished")], {"mount": "surface", "is": "model_ship", "depicts": "ship"}


@piece("model_rocket")
def model_rocket():
    # .48 m hobby rocket standing on a small launch base
    W, R, G, D, S_ = "#eceae4", "#bd2f2b", "#9a9ea4", "#43454b", "#c7cbd0"
    tube = [lathe("tube", [0, 0, 0], [[.026, .10], [.033, .12], [.034, .34], [.031, .38]], W), cyl("porthole_seat", [0, .325, .03], .022, .012, W, axis="z")]
    seams = [torus("band_lo", [0, .255, 0], .0338, .0035, D), torus("band_hi", [0, .292, 0], .0338, .0035, D), torus("band_top", [0, .378, 0], .0298, .004, D)]
    nose = [lathe("nose", [0, 0, 0], [[.031, .378], [.028, .405], [.019, .44], [.008, .468], [.002, .48]], R)]
    port = [torus("bezel", [0, .325, .036], .017, .005, S_, axis="z")]
    glass = [ball("pane", [0, .325, .035], [.028, .028, .012], "#4d6b86")]
    pane = [cyl("hatch", [0, .274, .0325], .016, .008, G, axis="z", round=.3)]
    fin = [(.024, .19), (.028, .10), (.082, .022), (.096, .022), (.092, .095), (.05, .165)]
    fins = []
    for k in range(3):
        fins.append(grp(f"fin{k}", [poly("a", [(.022, .10), (.082, .02), (.096, .02), (.092, .09)], -.0055, .0055, R, soft=.004), poly("b", [(.022, .10), (.092, .09), (.066, .15), (.028, .205)], -.0055, .0055, R, soft=.004)], rotate=[0, 30+120*k-90+60, 0]))
    nozzle = [lathe("nozzle", [0, 0, 0], [[.024, .07], [.015, .10], [.02, .112]], D), rod("rail", [0, .02, 0], [0, .09, 0], .008, D), cyl("seat", [0, .026, 0], .022, .012, D, round=.3)]
    base = [bx("plate", -.085, .085, 0, .022, -.085, .085, G, round=.1), bx("pad", -.06, .06, .02, .028, -.06, .06, S_, round=.3)]
    return "Model rocket: white tube with dark bands and porthole, red nose cone and three swept fins, on a square launch base", [layer("Plastic", "plastic", tube, hollow=True, finish="glazed") if False else layer("Plastic", "plastic", tube, hollow=True), layer("Plastic_red", "plastic", nose+fins), layer("Plastic_dark", "plastic", seams+nozzle),
        layer("Steel_port", "stainless_steel", port+pane, finish="polished"), layer("Clear_glass", "clear_glass", glass), layer("Plastic_base", "plastic", base)], {"mount": "surface", "is": "model_rocket", "depicts": "rocket"}


@piece("doll_carriage")
def doll_carriage():
    # .65 m long, .66 high: tub with folding hood, spoked wheels, push handle at -x
    P1, P2, S_, T, L_ = "#ecc9bf", "#d9a89e", "#a9adb2", "#d9cbb0", "#b79272"
    tub = [bx("tub", -.22, .22, .27, .43, -.13, .13, P1, round=.45), bx("upper", -.225, .225, .35, .44, -.135, .135, P1, round=.25, blend=.01),
           bx("well", -.205, .205, .30, .6, -.115, .115, P1, mode="sub", round=.3)]
    rim = [grp("rim", [bx("o", -.232, .232, .428, .448, -.142, .142, P2, round=.4), bx("i", -.205, .205, .3, .6, -.115, .115, P2, mode="sub", round=.3)])]
    def dome(n, ro, c, t=.012):
        return grp(n, [cyl("o", [0, 0, 0], ro, .284, c, axis="z", round=.25), cyl("i", [0, 0, 0], ro-t, .262, c, axis="z", mode="sub", round=.2),
                       bx("front", -.4, 0, -.4, .4, -.2, .2, c, mode="sub") if False else bx("keep", -.02, .3, 0, .3, -.2, .2, c, mode="intersect")], at=[.085, .44, 0])
    hood = [dome("hood", .185, P1)]
    hood[0]["children"][2] = bx("keep", -.075, .3, -.004, .3, -.2, .2, P1, mode="intersect")
    ribs = []
    for k, a in enumerate((55, 100)):
        q = math.radians(a); ribs.append(rod(f"rib{k}", [.085+.184*math.cos(q), .44+.184*math.sin(q), -.135], [.085+.184*math.cos(q), .44+.184*math.sin(q), .135], .0065, P2))
    ribs += [bent("brow", [(.02, .44, .14), (.015, .56, .135), (.02, .615, .09), (.02, .615, -.09), (.015, .56, -.135), (.02, .44, -.14)], .009, P2, f=.06)]
    pivot = [cyl("hinge", [.085, .445, .14], .016, .014, S_, axis="z", round=.3, mirror="z")]
    frame = [bent("chassis", [(-.175, .09, .125), (-.04, .22, .125), (.20, .30, .125)], .009, S_, f=.05, mirror="z"),
             bent("chassis2", [(.185, .09, .125), (.05, .22, .125), (-.19, .31, .125)], .009, S_, f=.05, mirror="z"),
             rod("axle_a", [-.175, .09, -.165], [-.175, .09, .165], .0075, S_), rod("axle_b", [.185, .09, -.165], [.185, .09, .165], .0075, S_),
             rod("cross", [-.19, .31, -.125], [-.19, .31, .125], .008, S_), rod("cross2", [.20, .30, -.125], [.20, .30, .125], .008, S_),
             bent("push", [(-.19, .31, .125), (-.25, .42, .14), (-.35, .555, .14)], .009, S_, f=.04, mirror="z")]
    grip = [rod("bar", [-.35, .555, -.155], [-.35, .555, .155], .018, L_, round_=.6)]
    L, Pw = wheels([(x_, .09, z, .09, .022) for x_, z in ((-.175, .152), (-.175, -.152), (.185, .152), (.185, -.152))], tyre=T, rim=S_, hub=S_)
    # the wheels roll along x here, so they turn about z
    for l in L:
        l["shapes"] = [grp("turn", [dict(s) for s in l["shapes"]])]
    specs = [(-.175, .152), (-.175, -.152), (.185, .152), (.185, -.152)]
    L, Pw = [], {}
    for i, (wx, wz) in enumerate(specs, 1):
        tyre = [torus("tyre", [wx, .09, wz], .079, .011, T, axis="z")]
        met = [torus("rim", [wx, .09, wz], .066, .006, S_, axis="z"), cyl("hub", [wx, .09, wz], .017, .028, S_, axis="z", round=.3)]
        met += [rod(f"spoke{k}", [wx, .09, wz], [wx+.068*math.cos(k*math.pi/5), .09+.068*math.sin(k*math.pi/5), wz], .0038, S_) for k in range(10)]
        L += [layer(f"Rubber_tyre_{i}", "rubber", tyre), layer(f"Steel_wheel_{i}", "steel", met, finish="plated")]
        Pw[f"wheel_{i}"] = part([f"Rubber_tyre_{i}", f"Steel_wheel_{i}"], "spin", [wx, .09, wz], [0, 0, 1])
    return "Pink doll carriage: deep tub with piped rim, folded-up hood with ribs, crossed steel chassis, spoked wheels and push handle", [layer("Cloth", "cotton", tub, hollow=True), layer("Cloth_piping", "cotton", rim+ribs, hollow=True), layer("Cloth_hood", "cotton", hood, hollow=True), layer("Steel", "steel", frame+pivot, finish="plated"), layer("Leather", "leather", grip), *L], {"parts": Pw}


@piece("sock_puppet")
def sock_puppet():
    # .40 m high rainbow sock puppet, open below, mouth to +z
    cols = ["#c8506e", "#4aa3b5", "#e6bd4a", "#5a78b8", "#c8506e", "#6fae6a", "#e6bd4a", "#4aa3b5", "#c8506e", "#5a78b8", "#e6bd4a", "#c8506e"]
    def sock(c):
        return [spl("arm", [[0, .01, -.035, .058], [0, .12, -.035, .052], [0, .23, -.035, .062], [0, .285, -.02, .066]], c),
                spl("upper", [[0, .29, -.02, .067], [0, .325, .045, .066], [0, .322, .10, .05]], c, blend=.018),
                spl("lower", [[0, .235, -.02, .055], [0, .205, .045, .045], [0, .195, .095, .032]], c, blend=.018),
                box("mouth_cut", [0, .262, .115], [.3, .05, .16], c, mode="sub", rotate=[-4, 0, 0], round=.6, blend=.008)]
    cuts = [.0, .028, .06, .09, .12, .15, .18, .21, .245, .28, .312, .346, .42]
    by = {}
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        g = 0
        band = grp(f"band{k}", sock(cols[k]) + [bx("slab", -.2, .2, a, b+.001, -.2, .22, cols[k], mode="intersect"), lathe("inside", [0, 0, -.035], [[.047, -.02], [.040, .12], [.03, .19]], cols[k], mode="sub")])
        by.setdefault(cols[k], []).append(band)
    cuff = [torus("hem", [0, .014, -.035], .052, .011, "#b23f5d")]
    mouth = [spl("throat", [[0, .262, .01, .042], [0, .263, .035, .03]], "#a62f3c"),
             ball("roof", [0, .287, .072], [.10, .018, .10], "#a62f3c"), ball("floor", [0, .232, .060], [.082, .018, .095], "#a62f3c")]
    tongue = [spl("tongue", [[0, .240, .04, .018], [0, .238, .08, .022], [0, .232, .112, .015]], "#e48a9a")]
    eyes = [ball("eye", [.038, .392, .055], .066, "#f2f0ea", mirror="x")]
    pupils = [ball("pupil", [.036, .394, .087], [.026, .028, .012], "#201f22", mirror="x")]
    layers = [layer("Wool" if i == 0 else f"Wool_{i}", "wool", v, hollow=True) for i, v in enumerate(by.values())]
    return "Sock puppet: plump striped sock with open felt mouth, tongue and two big button eyes, open below", layers + [layer("Wool_hem", "wool", cuff), layer("Felt", "felt", mouth), layer("Felt_tongue", "felt", tongue), layer("Plastic", "plastic", eyes), layer("Plastic_pupil", "plastic", pupils)], {"mount": "surface"}


@piece("ray_gun")
def ray_gun():
    # retro toy ray gun .32 m long, muzzle to -x, standing on its grip
    BL, O, S_, Y, D = "#2f8fb3", "#e2632c", "#b9bec4", "#e8c23c", "#22647f"
    H = .17
    body = [lathe("barrel", [0, H, 0], [[.022, -.045], [.043, -.02], [.05, .03], [.048, .07], [.035, .105], [.02, .122]], BL, axis="x"),
            box("grip", [.062, .075, 0], [.052, .15, .042], BL, rotate=[0, 0, 17], round=.55, blend=.02), bx("heel", .065, .105, .0, .028, -.022, .022, BL, round=.45, blend=.012),
            bent("guard", [(-.01, H-.04, 0), (-.012, .08, 0), (.05, .072, 0)], .008, BL, f=.025)]
    neck = [cyl(f"coil{k}", [-.048-.013*k, H, 0], .027, .009, S_, axis="x", round=.4) for k in range(3)] + [rod("core", [-.03, H, 0], [-.145, H, 0], .011, S_)]
    fins = [cyl(f"disc{k}", [x, H, 0], r, .009, O, axis="x", round=.5) for k, (x, r) in enumerate(((-.088, .045), (-.108, .037), (-.126, .029)))]
    tip = [ball("bulb", [-.155, H, 0], .034, O), lathe("tail_cone", [0, H, 0], [[.02, .12], [.012, .14], [.004, .15]], O, axis="x"), ball("tail", [.152, H, 0], .018, O)]
    top = [poly("fin", [(-.005, .212), (.085, .212), (.135, .268), (.06, .252)], -.007, .007, O, soft=.008)]
    trigger = [bent("trigger", [(.022, H-.045, 0), (.014, .105, 0), (.022, .09, 0)], .0075, O, f=.012)]
    pads = [box(f"pad{k}", [.043+.0092*k*1.0, .098-.03*k, 0], [.02, .025, .05], O, rotate=[0, 0, 17], round=.5) for k in range(3)]
    pads = [box(f"pad{k}", [.040-.0 + .0095*(k-1) + .006, .09-.028*(k-1) - .028*0, 0], [.022, .024, .048], O, rotate=[0, 0, 17], round=.5) for k in range(3)]
    pads = [box(f"pad{k}", [x, y, 0], [.02, .024, .049], O, rotate=[0, 0, 17], round=.5) for k, (x, y) in enumerate(((.047, .095), (.056, .066), (.065, .037)))]
    side = [ball("oval", [.035, H, .046], [.085, .042, .016], O, mirror="z"), ball("window", [.035, H, .052], [.058, .024, .012], Y, mirror="z"), cyl("screw", [.088, .232, .006], .007, .006, S_, axis="z", mirror="z"), cyl("stud", [.09, H, .042], .008, .012, Y, axis="z", mirror="z")]
    return "Retro toy ray gun: blue body with orange fin, ringed nozzle with a ball tip, pistol grip with trigger", [layer("Plastic", "plastic", body, hollow=True), layer("Plastic_chrome", "plastic", neck, rough=.15, metal=.6), layer("Plastic_orange", "plastic", fins+tip+top+trigger+pads), layer("Plastic_trim", "plastic", side)], {"mount": "held"}


@piece("toy_cash_register")
def toy_cash_register():
    # .30 wide, .28 high, drawer open toward +z
    Yl, BL, R, G, S_, B = "#e9b92f", "#2f6db0", "#c9352f", "#4f9a52", "#c6cace", "#39434a"
    base = [bx("base", -.15, .15, 0, .085, -.14, .12, BL, round=.12), bx("slot", -.127, .127, .012, .073, -.11, .2, BL, mode="sub")]
    drawer = [bx("front", -.135, .135, .004, .078, .185, .205, R, round=.25), bx("tray", -.124, .124, .014, .062, -.08, .19, R, round=.1), bx("well", -.112, .112, .024, .2, .0, .183, R, mode="sub", round=.15),
              bx("divide", -.004, .004, .02, .05, -.005, .184, R), bx("divide2", .054, .062, .02, .05, -.005, .184, R), bx("divide3", -.062, -.054, .02, .05, -.005, .184, R)]
    lock = [cyl("lock", [0, .041, .206], .012, .008, S_, axis="z", round=.3)]
    # keyboard wedge: side outline (z, y), turned into the x direction
    prof = [(-.135, .083), (.11, .083), (.11, .11), (-.035, .19), (-.135, .19)]
    top = [poly("wedge", [(-z, y) for z, y in prof][::-1], -.13, .13, Yl, soft=.012, rotate=[0, 90, 0])]
    slope_ = math.degrees(math.atan2(.08, .145))
    def on(x, t, h):   # t: distance down the slope from its top edge; h: height over it
        a = math.radians(slope_); return [x, .19-t*math.sin(a)+h*math.cos(a), -.035+t*math.cos(a)+h*math.sin(a)]
    keys = {c: [] for c in (R, BL, G)}
    for r_, t in enumerate((.035, .064, .093, .122)):
        for k, x in enumerate((-.096, -.062, -.028, .006, .040, .086)):
            c = R if k < 2 else (G if k == 5 and r_ in (1, 2) else R if k == 5 else BL)
            keys[c].append(cyl(f"key{r_}{k}", on(x, t, .004), .0125 if k < 5 else .0145, .012, c, round=.4, rotate=[slope_, 0, 0]))
    bezel = [bx("window_frame", -.012, .11, .188, .2, -.115, -.055, Yl, round=.3)]
    screen = [bx("lcd", -.002, .10, .196, .2025, -.106, -.064, "#9fb3a0"), bx("tag", -.11, -.035, .188, .1945, -.105, -.065, "#e6e6e0", round=.3)]
    post = [bx("stem", .025, .065, .18, .235, -.135, -.11, Yl, round=.2), bx("head", -.01, .10, .225, .285, -.145, -.105, Yl, round=.3)]
    disp = [bx("glass", .002, .088, .238, .272, -.108, -.102, B, round=.15)]
    return "Toy cash register: yellow keyboard on a blue base, coloured blank keys, display on a stalk, red drawer pulled out and empty", [layer("Plastic", "plastic", base, hollow=True), layer("Plastic_top", "plastic", top+bezel+post, hollow=True), layer("Plastic_drawer", "plastic", drawer),
        layer("Plastic_red", "plastic", keys[R]), layer("Plastic_blue", "plastic", keys[BL]), layer("Plastic_green", "plastic", keys[G]), layer("Plastic_screen", "plastic", screen+disp, rough=.15), layer("Steel", "steel", lock)], {"mount": "surface", "parts": {"drawer": part(["Plastic_drawer", "Steel"], "slide", [0, .04, .2], [0, 0, 1])}}


@piece("side_table")
def side_table():
    # round walnut side table .50 across, .55 high, four splayed tapered legs
    W, Wd = "#a8744e", "#8d5f40"
    top = [lathe("top", [0, 0, 0], [[.225, .515], [.245, .524], [.252, .536], [.25, .55]], W)]
    apron = [lathe("disc", [0, 0, 0], [[.14, .49], [.15, .517]], Wd)]
    legs = []
    for k in range(4):
        legs.append(grp(f"leg{k}", [{"name": "stick", "brush": "lathe", "at": [0, 0, 0], "profile": [[.013, 0], [.018, .2], [.026, .515]], "color": W, "blend": 0}], rotate=[0, 0, 0]))
    legs = []
    for k in range(4):
        tilt = math.degrees(math.atan2(.07, .505))
        legs.append(grp(f"leg{k}", [grp("lean", [lathe("stick", [0, -.505, 0], [[.0135, 0], [.019, .22], [.0255, .50], [.0255, .515]], W)], at=[0, .508, .125], rotate=[-tilt, 0, 0])], rotate=[0, 45+90*k, 0]))
    return "Round wooden side table 55 cm high: thin top with bevelled underside, four splayed tapering legs", [layer("Wood", "oak", top+apron+legs, finish="varnished")], {"setting": ["home"]}


@piece("folding_table")
def folding_table():
    # camping table 1.20 x .60 x .72, top folds across the middle
    T, A, S_, B = "#d5cbb8", "#b9bdc2", "#8f949a", "#2c2c30"
    half = [bx("board", -.595, -.002, .69, .722, -.30, .30, T, round=.3)]
    rims, legs, feet, hinge = [], [], [], []
    for side in (-1, 1):
        x0, x1 = sorted((side*.004, side*.60))
        rims.append(grp(f"rim{side}", [bx("o", x0, x1, .684, .718, -.305, .305, A, round=.45), bx("i", x0+.018, x1-.018, .6, .8, -.287, .287, A, mode="sub", round=.2)]))
    boards = [bx("left", -.586, -.010, .692, .723, -.29, .29, T, round=.1), bx("right", .010, .586, .692, .723, -.29, .29, T, round=.1)]
    for x in (-.49, .49):
        for z in (-.24, .24):
            s = 1 if x > 0 else -1
            legs += [rod(f"leg{x}{z}", [x, .03, z], [x, .69, z], .016, S_), cyl(f"collar{x}{z}", [x, .22, z], .0195, .045, A, round=.2),
                     rod(f"brace{x}{z}", [x, .42, z], [x-s*.22, .688, z], .009, S_), rod(f"mount{x}{z}", [x-s*.25, .682, z], [x-s*.19, .682, z], .012, S_)]
            feet.append(lathe(f"foot{x}{z}", [x, 0, z], [[.022, 0], [.023, .012], [.018, .04]], B))
        legs += [rod(f"bar{x}", [x, .42, -.24], [x, .42, .24], .012, S_), rod(f"head{x}", [x, .672, -.24], [x, .672, .24], .015, S_)]
    hinge = [bx("hinge", -.03, .03, .672, .70, z-.02, z+.02, S_, round=.3) for z in (-.292, .292)] + [rod("pin", [0, .686, -.31], [0, .686, .31], .009, S_)]
    return "Folding camping table: two-leaf top with aluminium edge and middle hinge, tube legs with braces and rubber feet", [layer("Plastic", "plastic", boards, hollow=True), layer("Aluminium", "aluminium", rims), layer("Steel", "steel", legs+hinge), layer("Rubber", "rubber", feet)], {"setting": ["home", "camp"] if False else ["home"]}


@piece("folding_chair")
def folding_chair():
    # steel folding chair, seat .45 high, .80 to the top of the back
    F, C, B = "#a89c8b", "#b9ac98", "#4a4540"
    X = .215
    # long frame: from the arched top of the back down to the front feet
    front = [bent("hoop", [(X, .012, .235), (X-.01, .47, -.07), (X-.035, .72, -.19), (X-.07, .79, -.222), (0, .815, -.232), (-(X-.07), .79, -.222), (-(X-.035), .72, -.19), (-(X-.01), .47, -.07), (-X, .012, .235)], .0125, F, f=.07),
             rod("front_bar", [-.212, .10, .178], [.212, .10, .178], .009, F)]
    rear = [bent("rear", [(.19, .012, -.27), (.19, .43, .07), (.19, .455, .16)], .0125, F, f=.04, mirror="x"), rod("rear_bar", [-.19, .11, -.19], [.19, .11, -.19], .009, F)]
    under = [rod("side", [.19, .442, -.09], [.19, .442, .18], .010, F, mirror="x"), rod("pivot", [-.232, .253, -.075+.155-.0], [.232, .253, .08], .005, F)]
    under = [rod("side", [.19, .442, -.09], [.19, .442, .18], .010, F, mirror="x"), rod("pivot", [-.222, .442, -.06], [.222, .442, -.06], .009, F)]
    cross = [cyl("rivet", [.205, .265, .07], .014, .03, F, axis="x", round=.3, mirror="x")]
    pan = [bx("pan", -.205, .205, .442, .462, -.12, .20, F, round=.4)]
    seat = [bx("cushion", -.195, .195, .455, .50, -.11, .192, C, round=.55), grp("piping", [bx("o", -.199, .199, .461, .469, -.114, .196, C, round=.3), bx("i", -.188, .188, .4, .6, -.103, .185, C, mode="sub")])]
    back = [grp("pad", [bx("cushion", -.182, .182, -.085, .085, -.022, .022, C, round=.7), cyl("crown", [0, -.20, 0], .295, .048, C, axis="z", mode="intersect", blend=.015)], at=[0, .70, -.178], rotate=[-14, 0, 0])]
    feet = [rod("shoe_f", [X, .0, .243], [X-.001, .035, .220], .016, B, mirror="x"), rod("shoe_r", [.19, .0, -.28], [.19, .035, -.252], .016, B, mirror="x")]
    return "Folding chair: arched tube frame crossing the rear legs, padded seat and back, rubber shoes", [layer("Steel", "steel", front+rear+under+cross+pan, finish="painted"), layer("Cloth", "canvas", seat+back), layer("Rubber", "rubber", feet)], {"setting": ["home"]}


@piece("gaming_chair")
def gaming_chair():
    # racing style chair 1.32 high, seat .50, five castors
    B, D, G, M = "#44464e", "#5d606a", "#b4b7bf", "#60636b"
    base, casters = [cyl("boss", [0, .11, 0], .055, .06, M, round=.3), cyl("sleeve", [0, .20, 0], .038, .14, B, round=.1), cyl("piston", [0, .31, 0], .025, .12, G)], []
    for k in range(5):
        q = math.radians(72*k); ex, ez = .31*math.sin(q), .31*math.cos(q)
        base += [spl(f"spoke{k}", [[0, .125, 0, .03], [ex*.55, .11, ez*.55, .022], [ex, .085, ez, .018]], M), rod(f"stem{k}", [ex, .055, ez], [ex, .088, ez], .012, M)]
        casters.append(grp(f"castor{k}", [cyl("wheel", [0, .03, 0], .03, .022, B, axis="x", round=.35, mirror=None) if False else cyl("wheel_a", [.016, .03, 0], .03, .02, B, axis="x", round=.35), cyl("wheel_b", [-.016, .03, 0], .03, .02, B, axis="x", round=.35), bx("hood", -.022, .022, .032, .068, -.022, .022, B, round=.6)], at=[ex, 0, ez], rotate=[0, 72*k, 0]))
    mech = [bx("mech", -.12, .12, .355, .405, -.12, .11, B, round=.2), rod("lever", [.08, .375, .02], [.29, .355, .05], .011, B), ball("knob", [.29, .355, .05], [.05, .022, .03], B)]
    seat = [bx("pan", -.245, .245, .39, .48, -.22, .26, B, round=.4), bx("cushion", -.17, .17, .455, .515, -.20, .275, D, round=.55, blend=.012),
            spl("bolster_r", [[.215, .478, -.18, .04], [.225, .49, .08, .045], [.21, .47, .24, .034]], B, blend=.015), spl("bolster_l", [[-.215, .478, -.18, .04], [-.225, .49, .08, .045], [-.21, .47, .24, .034]], B, blend=.015),
            grp("seam", [bx("l", .148, .156, .4, .6, -.19, .28, B, mirror="x")], mode="seam", blend=.006)]
    def plate(n, pts, c, t0, t1, soft=.03): return poly(n, pts, t0, t1, c, soft=soft)
    def both(n, pts, c, t0, t1, soft=.03): return [plate(n+"_r", pts, c, t0, t1, soft), plate(n+"_l", [(-x, y) for x, y in pts][::-1], c, t0, t1, soft)]
    # back in its own frame: origin at its foot, leaning back
    shell_ = [plate("lumbar", [(-.19, .0), (.19, .0), (.165, .30), (-.165, .30)], B, -.07, .05),
              grp("chest", [plate("chest", [(-.165, .26), (.165, .26), (.245, .50), (.21, .60), (-.21, .60), (-.245, .50)], B, -.07, .05)], blend=.02),
              grp("head", [plate("head", [(-.17, .57), (.17, .57), (.135, .80), (.08, .835), (-.08, .835), (-.135, .80)], B, -.06, .048)], blend=.025),
              bx("belt_hole", .052, .10, .62, .70, -.1, .1, B, mode="sub", round=.6, blend=.008, mirror="x")]
    wings = [spl("wing_r", [[.175, .04, .035, .03], [.155, .25, .04, .028], [.225, .48, .05, .042], [.17, .60, .025, .03]], B), spl("wing_l", [[-.175, .04, .035, .03], [-.155, .25, .04, .028], [-.225, .48, .05, .042], [-.17, .60, .025, .03]], B)]
    inner = [bx("panel", -.12, .12, .14, .55, .025, .058, D, round=.3), grp("lines", [box("line", [0, y, .058], [.26, .011, .02], D, mode="sub") for y in (.26, .38)])]
    inner = [grp("panel", [bx("panel", -.115, .115, .16, .55, .03, .068, D, round=.3), box("g1", [0, .29, .07], [.26, .012, .016], D, mode="sub"), box("g2", [0, .42, .07], [.26, .012, .016], D, mode="sub")])]
    stripes = both("stripe", [(.118, .12), (.145, .12), (.20, .47), (.168, .47)], G, .04, .064, .006)
    pillows = [bx("lumbar_pillow", -.13, .13, .07, .185, .03, .135, B, round=.75), bx("head_pillow", -.095, .095, .68, .765, .02, .10, B, round=.75)]
    def lean(n, sh): return grp(n, sh, at=[0, .46, -.185], rotate=[-10, 0, 0])
    hinge = [cyl("hinge", [.235, .47, -.17], .045, .045, M, axis="x", round=.25, mirror="x")]
    arms = [bent("post", [(.20, .385, .0), (.31, .39, .0), (.31, .655, -.01)], .022, M, f=.05, mirror="x")]
    pads = [bx("pad", .265, .355, .645, .69, -.14, .14, B, round=.6, mirror="x")]
    rail = [bx("rail", -.22, .22, .37, .41, -.04, .04, B, round=.3)]
    return "Gaming chair: tall racing back with side wings, belt holes, grey stripes and pillows, padded arms, five-star base on castors", [layer("Leather", "leather", seat+[lean("back", [grp("shell", shell_)]+wings)], hollow=True), layer("Leather_panel", "leather", [lean("inner", inner)]), layer("Leather_stripe", "leather", [lean("stripes", stripes)]),
        layer("Leather_pillow", "leather", [lean("pillows", pillows)]), layer("Plastic", "plastic", casters+pads+mech+rail), layer("Steel", "steel", base+hinge+arms, finish="painted")], {"setting": ["home", "office"]}


@piece("lounge_chair")
def lounge_chair():
    # mid-century armchair .78 wide, .84 high, seat .45
    C, C2, W, Bt = "#c9bfac", "#d3cab8", "#8a5533", "#aba08c"
    base = [bx("base", -.33, .33, .22, .37, -.30, .325, C, round=.55)]
    def arm(s):
        # outline in (-z, y), turned into the side plane
        side = [(-.33, .23), (.335, .23), (.335, .66), (.20, .645), (-.29, .56), (-.335, .50)]
        return grp(f"arm{s}", [poly("side", side, -.05, .05, C, soft=.04, rotate=[0, 90, 0])], at=[s*.332, 0, 0], rotate=[0, 0, -s*3], blend=.03)
    back = [grp("back", [bx("slab", -.335, .335, -.25, .25, -.065, .065, C, round=.65), cyl("crown", [0, -.45, 0], .73, .2, C, axis="z", mode="intersect", blend=.05),
                         ball("dimple", [.11, .09, .075], .045, C, mode="sub", blend=.018, mirror="x")], at=[0, .60, -.265], rotate=[-11, 0, 0])]
    buttons = [grp("buttons", [ball("button", [.11, .09, .058], [.036, .036, .022], Bt, mirror="x")], at=[0, .60, -.265], rotate=[-11, 0, 0])]
    cushion = [bx("cushion", -.283, .283, .365, .47, -.21, .345, C2, round=.55), grp("welt", [bx("o", -.287, .287, .412, .423, -.214, .349, C2, round=.3), bx("i", -.27, .27, .3, .6, -.197, .332, C2, mode="sub")])]
    legs = []
    for sx in (1, -1):
        for sz in (1, -1):
            legs.append(grp(f"leg{sx}{sz}", [lathe("stick", [0, -.245, 0], [[.015, 0], [.022, .12], [.032, .25]], W)], at=[sx*.28, .245, sz*.24+.01], rotate=[-sz*13, 0, sx*11]))
    return "Upholstered lounge chair: flared rolled arms, curved buttoned back, loose seat cushion with welt, splayed tapered wooden legs", [layer("Cloth", "linen", base+[arm(1), arm(-1)]+back), layer("Cloth_cushion", "linen", cushion), layer("Cloth_button", "linen", buttons), layer("Wood", "oak", legs, finish="varnished")], {"setting": ["home"]}


run(__file__)
