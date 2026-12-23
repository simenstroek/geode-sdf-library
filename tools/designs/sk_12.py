"""scifi_kitbash batch 12: folding tail, canard nose, engine-pod wing, cross tail, exhaust stack, louvre vent.
Wing tools are batch 05's. Run: python tools/designs/sk_12.py [id ...]"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from sdfkit import box, cyl, grp, lathe, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, ACCENT, YELLOW, GLASS, LIGHT, BLUE, bolt, clip_plate, louvres
from sk_05 import (Frame, FLAT, Wing, plane, cut, surfaces, panel, stripe, band, pod, mir, line, layers, prims, pbox)

TIP = "#6480a8"  # the lighter BLUE of tail_l: kit BLUE turns navy on a fin face
PARTS_DIR = HERE.parents[1] / "scifi_kitbash/parts"


def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "blend": 0, **k}


def union_seam(n, parts, depth=.007):
    """Groove round the union of boxes (at, size): the stepped line. The unwanted edges lie outside the body."""
    return grp(n, [box(f"a{i}", a, z, DARK) for i, (a, z) in enumerate(parts)], mode="seam", blend=depth)


def step_line(w, n, sa, sb, z):
    """Stepped line across a wing or fin: at span sa forward of chord station z, at sb aft of it."""
    f = w.f
    return grp(n, [pbox(f"a{i}", f, [(a+w.S+.6)/2, 0, z+d*1.5], [1, 0, 0], [0, 1, 0], [w.S+.6-a, 1, 3], DARK)
                   for i, (a, d) in enumerate(((sa, 1), (sb, -1)))], mode="seam", blend=.013)


def rudder_gap(w, a, b, f, depth=1):
    """Open slot through the fin along the rudder hinge; the fin still holds it at both ends."""
    mid, d, ln, _ = w.strip(a*w.S, b*w.S, f, 1)
    return pbox("slot", w.f, [mid[0], 0, mid[1]], [d[0], 0, d[1]], [0, 1, 0], [ln, depth, .045], DARK, mode="sub")


def tail_folding():
    w = Wing(1.85, .45, -.88, -.25, -1.0, .2, .075, Frame((.34, 0, 0)))
    seams, plates = surfaces(w, (.1, .52), (.55, .92), (.12, .9), flap_c=HULL_D, slat_c=HULL)
    hs, hp, hb = w.hatch("hatch", .55, .48, .15, .12)
    a = math.radians(8)
    fin = Wing(1.45, .35, -.85, -.5, -1.08, .14, .065,
               Frame((-.24, .44, 0), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0)), sym=True)
    rs, rp = fin.flap("rudder", .12, .86, .68, HULL_D, depth=.011, plate_w=.3)
    fh = [fin.hatch("fin_hatch", .45, .42, .15, .11, side) for side in (1, -1)]
    ss, sp = fin.flap("lead", .1, .9, .2, HULL_L, -1, .009, plate_w=.2)
    tip = fin.f.pt([1.46, 0, -.79])
    blocks = [box("plane_root", [.3, .1, -.22], [.24, .2, 1.3], HULL_D),
              box("fin_root", [-.21, .4, -.25], [.26, .18, 1.22], HULL_D, rotate=[0, 0, 8])]
    hinge = grp("Knuckles", [
        grp("plane_knuckles", [cyl("k", [0, 0, 0], .095, .185, FRAME, axis="z", round=.1),
                               box("arm", [.13, -.055, 0], [.26, .08, .15], FRAME)], at=[0, .2, -.22], repeat=lin(1, 1, 3, 0, 0, .4)),
        grp("fin_knuckles", [cyl("k", [0, 0, 0], .095, .185, HULL_L, axis="z", round=.1),
                             box("arm", [-.09, .09, 0], [.24, .09, .15], HULL_L, rotate=[0, 0, -45])], at=[0, .2, -.22], repeat=lin(1, 1, 2, 0, 0, .4))])
    z = -.22
    rams = []
    for i, zz in enumerate((z+.56, z-.56)):
        p, q = [.37, .23, zz], [-.22, .5, zz]
        m = [x+(y-x)*.55 for x, y in zip(p, q)]
        rams += [rod(f"gland{i}", p, m, .05, FRAME), rod(f"rod{i}", m, q, .028, STEEL),
                 cyl(f"eye_a{i}", p, .055, .1, STEEL, axis="z", round=.2), cyl(f"eye_b{i}", q, .055, .1, STEEL, axis="z", round=.2)]
    metal = [hb, fh[0][2], fh[1][2], cyl("pin", [0, .2, z], .038, 1.08, STEEL, axis="z", round=.2), *rams,
             cyl("tip_rail", [round(tip[0], 4), round(tip[1], 4), -.79], .04, .66, STEEL, axis="z", round=.6)]
    hull = [w.body("wedge", HULL_L), *seams, panel(w, "panel", .9, 1.4, .25, .66), hs, *blocks, hinge,
            grp("Fin", [fin.body("fin", HULL_L), rs, ss, rudder_gap(fin, .14, .84, .68), fh[0][0],
                         step_line(fin, "step_lo", .78, .66, -.4), step_line(fin, "step_hi", 1.1, 1.0, -.55)]), line("root_line", -.4, 3, depth=.006)]
    accent = [stripe(w, "stripe", 1.35, 1.7, .48), *band(fin, "fin_band", 1.25, .09, ACCENT)]
    light = [box("nav", [2.17, .055, -.3], [.06, .04, .05], LIGHT)]
    return ("Folding tail: an upright fin and a tailplane joined by an exposed barrel hinge (alternating knuckles on one pin) with a "
            "hydraulic ram fore and aft. Aerofoil surfaces with flap, slat and rudder lines, hatches, a rail on the fin tip. "
            "Flat underside of the plane and hinge root on y = 0 mounts on a hull; nose +z.",
            layers(Hull=hull, Frame=[*plates, hp, rp, sp, fh[0][1], fh[1][1]], Metal=metal, Accent=accent, Light=light))


def wing_canard():
    w = Wing(1.66, 1.5, .36, .8, .28, .19, .075, Frame((.22, .06, 0)))
    seams, plates = surfaces(w, (.14, .5), (.53, .9), (.16, .88), flap_c=HULL_D, slat_c=HULL)
    H, NOSE = .58, 1.8
    both = lambda n, pl: cut(n, pl, FLAT, HULL) | {"mirror": "x"}
    nose = grp("nose", [box("stock", [0, H/2, NOSE/2], [.84, H, NOSE], HULL),
                        both("shoulder", plane([.42, H-.19, 0], [.23, H, 0], [.42, H-.19, 1], [1, 1, 0])),
                        both("chine", plane([.42, .14, 0], [.28, 0, 0], [.42, .14, 1], [1, -1, 0])),
                        both("plan", plane([.42, 0, .98], [.42, 1, .98], [.13, 0, NOSE], [1, 0, 1])),
                        cut("brow", plane([0, H, 1.12], [1, H, 1.12], [0, .2, NOSE], [0, 1, 1]), FLAT, HULL),
                        cut("chin", plane([0, 0, 1.45], [1, 0, 1.45], [0, .12, NOSE], [0, -1, 1]), FLAT, HULL),
                        union_seam("ring", [([0, .8, 2.04], [2, 1, 2]), ([0, -.2, 1.92], [2, 1, 2])]),
                        line("aft_line", .3, depth=.007)])
    a = math.degrees(math.atan2(.38, .68))
    window = [box("window_frame", [0, .412, 1.42], [.27, .05, .3], FRAME, rotate=[a, 0, 0], round=.15),
              box("window", [0, .418, 1.423], [.19, .058, .21], GLASS, rotate=[a, 0, 0], round=.2)]
    hatch = grp("hatch", [box("lid", [0, H+.012, .66], [.42, .056, .7], HULL_L, round=.12),
                          box("lid_split", [0, H, .72], [.6, .3, .016], DARK, mode="seam", blend=.008)])
    intake = grp("intake", [box("scoop", [.43, .32, .74], [.17, .18, .56], HULL_L),
                            box("ramp", [.56, .32, .46], [.2, .4, .2], HULL_L, mode="sub", rotate=[0, 45, 0]),
                            box("mouth", [.49, .32, 1.02], [.16, .11, .36], DARK, mode="sub")], mirror="x")
    collar = clip_plate("collar", .94, H+.1, .16, .2, FRAME, at=(0, H/2+.02, 0))
    tips = pod("tip", 1.9, .12, .17, .18, .9, HULL_L, .22, .18)
    half = [w.body("wedge", HULL_L), *seams, panel(w, "panel", .8, 1.3, .24, .66), tips]
    latch = [box("latches", [.215, H+.028, .66], [.06, .034, .09], STEEL, mirror="x", round=.3, repeat=lin(1, 1, 2, 0, 0, .4)),
             grp("hinges", [cyl("knuckle", [0, 0, 0], .024, .09, STEEL, axis="x")], at=[0, H+.03, .31], repeat=lin(2, 1, 1, .24))]
    metal = [*latch, box("intake_vane", [.45, .32, .9], [.1, .016, .05], STEEL, mirror="x"),
             bolt("collar_bolt", [.37, .5, .16], .022, mirror="x"), bolt("collar_bolt_low", [.37, .14, .16], .022, mirror="x")]
    accent = [mir("marks", [stripe(w, "stripe", 1.05, 1.5, .45, ACCENT, .09)])]
    light = [box("nav", [1.9, .08, .9], [.045, .05, .04], LIGHT, mirror="x")]
    ls = layers(Hull=[grp("Body", [nose, intake, hatch]), mir("Canards", half)], Frame=[window[0], collar, mir("plates", plates)],
                Metal=metal, Accent=accent, Light=light)
    ls.append(L("Glass", [window[1]], .15, .2))
    return ("Nose with canards: a short faceted nose with a sensor window on the brow, a stepped seam ring, a latched avionics "
            "hatch on top, a scoop intake on each flank and two large forward wings. One wedge aerofoil per side with flap, "
            "aileron and slat and a tip pod. The flat octagon collar on z = 0 (0.94 x 0.68, the kit mating face scaled down) "
            "mounts on a fuselage; nose +z, underside flat on y = 0.", ls)


def octa(n, x, y, w_, h, z0, z1, ch, c, **k):
    """Octagonal-section bar along z: a box clipped by a turned box."""
    d = (w_/2+h/2-ch)*2**.5
    return grp(n, [box("block", [0, 0, 0], [w_, h, z1-z0], c), box("corners", [0, 0, 0], [d, d, z1-z0+.1], c, rotate=[0, 0, 45], mode="intersect")],
               at=[x, y, (z0+z1)/2], **k)


def wing_engine_pod():
    w = Wing(2.0, .5, -.85, -.05, -.95, .26, .18, Frame((.1, .14, 0)))
    seams, plates = surfaces(w, (.1, .42), (.45, .76), (.1, .76), flap_c=HULL_D, slat_c=HULL_D)
    hs, hp, hb = w.hatch("hatch", .7, .48, .2, .15)
    X, Y = 2.35, .42
    body = [octa("shell", X, Y, .8, .84, -1.45, 1.05, .2, HULL_L),
            box("mouth", [X, Y, 1.05], [.52, .56, .9], DARK, mode="sub", round=.2),
            line("lip_line", .72, 9, Y, depth=.01), line("aft_line", -.9, 9, Y, depth=.01),
            union_seam("step_mid", [([X, Y+1, -1.35], [3, 2, 2]), ([X, Y-1, -1.55], [3, 2, 2])], .01),
            box("side_vent", [X+.4, Y-.04, .3], [.1, .28, .4], DARK, mode="sub"),
            box("cheek_bay", [X+.31, Y+.31, .3], [.12, .2, .42], DARK, mode="sub", rotate=[0, 0, 45])]
    spine = grp("spine", [box("ridge", [X, Y+.43, -.3], [.3, .12, 1.8], HULL, round=.1),
                          box("ramp_f", [X, Y+.52, .62], [.5, .14, .3], HULL, mode="sub", rotate=[35, 0, 0]),
                          box("ramp_a", [X, Y+.52, -1.22], [.5, .14, .3], HULL, mode="sub", rotate=[-35, 0, 0]),
                          box("spine_line", [X, Y+.45, -.45], [.5, .2, .016], DARK, mode="seam", blend=.008)])
    hatch = box("access", [X+.4, Y-.02, -.55], [.035, .42, .48], HULL, round=.08)
    cheek = grp("cheek", [box("slat", [0, 0, 0], [.03, .2, .03], HULL_L, rotate=[0, 0, 45])], at=[X+.285, Y+.285, .3], repeat=lin(1, 1, 4, 0, 0, .1))
    lip = grp("lip", [octa("ring", X, Y, .74, .78, 1.02, 1.13, .2, FRAME),
                      box("hole", [X, Y, 1.08], [.52, .56, .4], DARK, mode="sub", round=.2)])
    vanes = louvres("vanes", .56, .54, 5, .09, HULL_D, at=(X, Y, .84))
    side = louvres("side_blades", .36, .26, 4, .04, HULL_D, at=(0, 0, 0))
    side = grp("side_slats", [side], at=[X+.37, Y-.04, .3], rotate=[0, 90, 0])
    orange = grp("band", [octa("outer", X, Y, .815, .855, .82, .91, .203, ACCENT), octa("inner", X, Y, .78, .82, .7, 1.0, .19, ACCENT, mode="sub")])
    nozzle = [cyl("can", [X, Y, -1.54], .34, .22, FRAME, axis="z", round=.1),
              grp("petals", [lathe("shell", [X, Y, -1.8], [[.325, -.17], [.245, .17]], HULL_D, rotate=[-90, 0, 0]),
                             grp("slots", [box("slot", [0, 0, 0], [.8, .03, .28], DARK)], at=[X, Y, -1.92], repeat=rad(6, 0, "z"), mode="sub"),
                             cyl("throat", [X, Y, -1.92], .2, .6, DARK, axis="z", mode="sub")])]
    root = grp("Root", [box("flange", [.06, .27, -.19], [.12, .54, 1.62], HULL_D),
                        box("corners", [.06, .54, .62], [.3, .2, .2], HULL_D, mode="sub", rotate=[45, 0, 0]),
                        box("corners_aft", [.06, .54, -1.0], [.3, .2, .2], HULL_D, mode="sub", rotate=[45, 0, 0])])
    bolts = [grp(f"root_bolts{i}", [cyl("nut", [0, 0, 0], .034, .05, STEEL, axis="x")], at=[.125, y, -.19], repeat=lin(1, 1, 5, 0, 0, .31))
             for i, y in enumerate((.075, .465))]
    latches = box("latches", [X+.425, Y+.12, -.55], [.03, .06, .09], STEEL, round=.3, repeat=lin(1, 2, 2, 0, -.26, .3))
    metal = [hb, latches, *bolts, cyl("cone", [X, Y, -1.72], .09, .2, STEEL, axis="z", round=.6)]
    hull = [w.body("wedge", HULL), *seams, panel(w, "panel", 1.15, 1.65, .25, .66), hs, root, grp("Pod", [*body, spine, hatch]), cheek]
    frame = [*plates, hp, lip, *nozzle]
    accent = [orange, stripe(w, "stripe", 1.62, 1.92, .45)]
    light = [box("nav", [X+.3, Y+.3, -1.45], [.07, .07, .05], LIGHT)]
    return ("Wing with engine pod: a thick stub wing carrying a boxed octagonal engine at its tip, with a deep vaned intake, a raised "
            "spine, latched access hatch, cheek and side vents and a petal nozzle. The bolted root flange on x = 0 bolts to a hull "
            "side (mirror it for the other side). Nose +z, underside of the pod on y = 0.",
            layers(Hull=[*hull, grp("Intake", [vanes, side])], Frame=frame, Metal=metal, Accent=accent, Light=light))


def tail_cross():
    w = Wing(1.35, -.05, -.95, -.72, -1.25, .15, .06, Frame((.18, .12, 0)))
    seams, plates = surfaces(w, (.1, .52), (.55, .9), (.12, .88), flap_c=HULL_D, slat_c=HULL)
    fin = Wing(1.35, -.05, -1.12, -.95, -1.4, .15, .06, Frame((0, .34, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs, rp = fin.flap("rudder", .2, .86, .68, HULL_D, depth=.011, plate_w=.3)
    fh = [fin.hatch("fin_hatch", .42, .42, .14, .11, side) for side in (1, -1)]
    H = .4
    both = lambda n, pl: cut(n, pl, FLAT, HULL) | {"mirror": "x"}
    boom = grp("boom", [box("stock", [0, H/2, -.2], [.46, H, 1.9], HULL),
                        both("shoulder", plane([.23, H-.13, 0], [.1, H, 0], [.23, H-.13, 1], [1, 1, 0])),
                        both("chine", plane([.23, .1, 0], [.13, 0, 0], [.23, .1, 1], [1, -1, 0])),
                        both("plan", plane([.23, 0, -.35], [.23, 1, -.35], [.08, 0, -1.15], [1, 0, -1])),
                        cut("belly", plane([0, 0, -.35], [1, 0, -.35], [0, .2, -1.15], [0, -1, -1]), FLAT, HULL),
                        line("front_line", .5, depth=.008), line("aft_line", -.82, depth=.007)])
    collar = clip_plate("collar", .54, .46, .1, .12, FRAME, at=(0, .2, .74))
    spigot = cyl("spigot", [0, .2, .87], .12, .08, FRAME, axis="z", round=.1)
    tip = pod("tip_pod", 1.54, .13, .17, -1.32, -.64, HULL_L, .2, .16)
    half = [w.body("wedge", HULL_L), *seams, panel(w, "panel", .62, 1.05, .25, .66), tip]
    frames = [clip_plate(f"frame{i}", .52, .43, .09, .12, FRAME, at=(0, .215, z)) for i, z in enumerate((.2, -.44))]
    door = box("door", [.228, .2, .5], [.03, .2, .3], HULL_D, round=.1, mirror="x")
    sensor = [cyl("sensor_drum", [0, .3, -1.19], .095, .14, FRAME, axis="z", round=.2),
              cyl("sensor_nose", [0, .3, -1.28], .065, .08, HULL_D, axis="z", round=.5)]
    lens = box("sensor_lens", [0, .3, -1.32], [.06, .06, .03], LIGHT, round=.6)
    latches = box("door_latches", [.248, .2, .5], [.022, .05, .05], STEEL, mirror="x", repeat=lin(1, 1, 2, 0, 0, .18))
    cap = fin.f.pt([1.36, 0, -1.18])
    top = cyl("tip_rail", [0, round(cap[1], 4), -1.18], .045, .52, TIP, axis="z", round=.6)
    metal = [bolt("face_bolts", [.18, .34, .84], .022, mirror="x"), bolt("face_bolts_low", [.18, .06, .84], .022, mirror="x"),
             latches, fh[0][2], fh[1][2], cyl("pin", [0, .2, .9], .045, .06, STEEL, axis="z", round=.2)]
    accent = [mir("marks", [stripe(w, "stripe", .85, 1.18, .48)]), *band(fin, "fin_tip", 1.2, .3, TIP, -.1, 1.1, ("le", "te")), top]
    light = [lens, box("nav", [1.54, .08, -.64], [.05, .05, .04], LIGHT, mirror="x")]
    hull = [mir("Planes", half), boom, grp("Fin", [fin.body("fin", HULL_L), rs, rudder_gap(fin, .2, .8, .68), fh[0][0]]), door]
    frame = [*frames, *sensor, collar, spigot, mir("plates", plates), rp, fh[0][1], fh[1][1]]
    return ("Cross tail: one tall swept fin and two swept tailplanes on a faceted boom that tapers aft. Aerofoil surfaces with slat, "
            "flap, elevator and rudder lines, two boom frames, access doors, a tail sensor, a blue fin tip and small tip pods. The bolted collar and spigot at the front (+z) plug into "
            "a fuselage; underside flat on y = 0.", layers(Hull=hull, Frame=frame, Metal=metal, Accent=accent, Light=light))


def exhaust_stack():
    base = [cyl("foot_ring", [0, .035, 0], .3, .07, FRAME, round=.1),
            cyl("seat", [0, .1, 0], .255, .07, HULL_D, round=.1),
            grp("gussets", [box("rib", [0, 0, 0], [.045, .11, .045], FRAME, round=.15)], at=[0, .11, 0], repeat=rad(10, .255))]
    drum = grp("drum", [cyl("body", [0, .38, 0], .24, .52, HULL, round=.04),
                        box("course_hi", [0, .56, 0], [.6, .012, .6], DARK, mode="seam", blend=.007),
                        box("panel_line", [-.24, .34, 0], [.2, .3, .22], DARK, mode="seam", blend=.006)])
    cone = [lathe("shoulder", [0, .71, 0], [[.235, -.08], [.15, .08]], HULL_L),
            cyl("neck", [0, .8, 0], .162, .04, FRAME, round=.2)]
    slant = box("slant", [0, 1.17, 0], [.6, .2, .7], DARK, mode="sub", rotate=[28, 0, 0])
    pipe = grp("pipe", [cyl("tube", [0, .95, 0], .14, .34, HULL_L), cyl("bore", [0, .99, 0], .115, .4, DARK, mode="sub"), slant])
    hazard = grp("hazard", [cyl("band", [0, .89, 0], .144, .09, YELLOW),
                            grp("stripes", [box("stripe", [0, 0, 0], [.04, .15, .05], DARK, rotate=[35, 0, 35])], at=[0, .89, 0], repeat=rad(9, .145)),
                            cyl("clip", [0, .89, 0], .146, .09, DARK, mode="intersect"),
                            cyl("core", [0, .89, 0], .135, .2, DARK, mode="sub")])
    vent = grp("vent", [box("pad", [0, .36, .235], [.27, .36, .09], HULL_D, round=.08),
                        box("bay", [0, .36, .31], [.2, .29, .2], DARK, mode="sub"),
                        box("bay_back", [0, .36, .244], [.21, .3, .016], DARK),
                        louvres("blades", .215, .28, 5, .026, HULL_L, at=(0, .36, .265))])
    shield = grp("shield", [cyl("outer", [0, .37, 0], .29, .38, HULL_L), cyl("inner", [0, .37, 0], .265, .5, DARK, mode="sub"),
                            box("back_half", [0, .37, -.3], [.4, .6, .26], HULL_L, mode="intersect")])
    clamps = grp("clamp", [cyl("band", [0, 0, 0], .268, .04, FRAME, round=.2), cyl("bore", [0, 0, 0], .232, .2, FRAME, mode="sub")],
                 at=[0, .37, 0], repeat=lin(1, 2, 1, 0, .28))
    eye = grp("lift_eye", [cyl("lug", [0, .755, -.212], .055, .04, STEEL, axis="x", round=.15),
                           cyl("hole", [0, .765, -.228], .026, .1, DARK, axis="x", mode="sub")])
    metal = [cyl("pad_bolts", [.117, .52, .282], .011, .014, STEEL, axis="z", mirror="x"),
             cyl("pad_bolts_low", [.117, .2, .282], .011, .014, STEEL, axis="z", mirror="x"),
             grp("rivets", [cyl("rivet", [0, 0, 0], .012, .02, STEEL, axis="x")], at=[-.237, .24, 0], repeat=lin(1, 2, 2, 0, .2, .1))]
    return ("Exhaust stack: a slant-cut pipe with a hazard band on a cone shoulder, a drum with a louvred deep access vent on the front, a clamped "
            "heat shield and lifting eye on the back and "
            "a footed base ring with gussets. Stands on a hull or deck, base on y = 0.",
            layers(Hull=[drum, *cone, pipe, vent, shield, eye], Frame=[*base, clamps], Metal=metal, Accent=[hazard]))


def vent_louvre():
    D = .24
    shell = grp("box", [box("shell", [0, 0, D/2], [.66, .6, D], HULL_D),
                        box("edge_r", [.33, .3, D/2], [.1, .1, 1], HULL_D, mode="sub", rotate=[0, 0, 45], mirror="xy"),
                        box("side_bay", [.33, 0, .11], [.06, .42, .13], DARK, mode="sub", mirror="x"),
                        box("top_bay", [0, .3, .11], [.46, .06, .13], DARK, mode="sub", mirror="y"),
                        box("deep_bay", [0, 0, .34], [.62, .56, .3], DARK, mode="sub")])
    duct = [clip_plate("duct_flange", .76, .7, .035, .07, FRAME)]
    ribs = [box("side_ribs", [.3, 0, .11], [.022, .44, .02], HULL, mirror="x", repeat={"linear": [1, 1, 3], "steps": [0, 0, .042]}),
            box("top_ribs", [0, .27, .11], [.02, .022, .15], HULL, mirror="y", repeat={"linear": [4, 1, 1], "steps": [.11, 0, 0]})]
    face = grp("face", [clip_plate("flange", .84, .76, .1, .06, HULL, at=(0, 0, D-.01), bevel=.018),
                        box("lip", [0, 0, D+.09], [.7, .62, .05], HULL_L, round=.12),
                        box("bay", [0, 0, D+.05], [.62, .56, .44], DARK, mode="sub")])
    blades = louvres("blades", .64, .56, 8, .029, HULL_L, at=(0, 0, D+.045), tilt=40)
    metal = [bolt("corner", [.37, .33, D+.09], .024, mirror="xy"), bolt("duct_bolt", [.355, .2, .035], .016, mirror="xy")]
    return ("Louvre vent: a thick bevelled frame with four corner bolts, eight angled blades over a deep dark bay, and a shallow "
            "box with a bolted duct flange behind, ribbed side and top recesses. Back flat on z = 0 on a hull or wall, facing +z. 0.84 x 0.76 m.",
            layers(Hull=[shell, face, blades], Frame=[*duct, *ribs], Metal=metal))


PARTS = {"wings": [tail_folding, wing_canard, wing_engine_pod, tail_cross], "vents": [exhaust_stack, vent_louvre]}

if __name__ == "__main__":
    for cat, fs in PARTS.items():
        for f in fs:
            if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
            about, ls = f()
            d = PARTS_DIR / cat / f.__name__ / "candidates"
            n = sum(prims(x) for l in ls for x in l["shapes"])
            print(f.__name__, n, "primitives"); assert n <= {"tail_folding": 75, "exhaust_stack": 40, "vent_louvre": 28}.get(f.__name__, 85)
            (d / "c02.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
