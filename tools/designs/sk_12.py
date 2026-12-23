"""scifi_kitbash batch 12: folding tail, canard nose, engine-pod wing, cross tail, exhaust stack, louvre vent.
Wing tools are batch 05's. Run: python tools/designs/sk_12.py [id ...]"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from sdfkit import box, cyl, grp, lathe, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, ACCENT, YELLOW, GLASS, LIGHT, BLUE, bolt, clip_plate, louvres
from sk_05 import (Frame, FLAT, Wing, plane, cut, surfaces, panel, stripe, band, pod, mir, line, layers, prims)

PARTS_DIR = HERE.parents[1] / "scifi_kitbash/parts"


def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, "blend": 0, **k}


def tail_folding():
    w = Wing(1.85, .45, -.88, -.25, -1.0, .2, .075, Frame((.34, 0, 0)))
    seams, plates = surfaces(w, (.1, .52), (.55, .92), (.12, .9), flap_c=HULL_D, slat_c=HULL)
    hs, hp, hb = w.hatch("hatch", .55, .48, .15, .12)
    a = math.radians(8)
    fin = Wing(1.45, .35, -.85, -.5, -1.08, .14, .065,
               Frame((-.24, .44, 0), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0)), sym=True)
    rs, rp = fin.flap("rudder", .12, .86, .68, HULL_D, depth=.011, plate_w=.3)
    fh = [fin.hatch("fin_hatch", .45, .42, .15, .11, side) for side in (1, -1)]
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
            grp("Fin", [fin.body("fin", HULL_L), rs, fh[0][0]]), line("root_line", -.4, 3, depth=.006)]
    accent = [stripe(w, "stripe", 1.35, 1.7, .48), *band(fin, "fin_band", 1.25, .09, ACCENT)]
    light = [box("nav", [2.17, .055, -.3], [.06, .04, .05], LIGHT)]
    return ("Folding tail: an upright fin and a tailplane joined by an exposed barrel hinge (alternating knuckles on one pin) with a "
            "hydraulic ram fore and aft. Aerofoil surfaces with flap, slat and rudder lines, hatches, a rail on the fin tip. "
            "Flat underside of the plane and hinge root on y = 0 mounts on a hull; nose +z.",
            layers(Hull=hull, Frame=[*plates, hp, rp, fh[0][1], fh[1][1]], Metal=metal, Accent=accent, Light=light))


def wing_canard():
    w = Wing(1.12, .95, .12, .34, -.08, .15, .06, Frame((.34, .08, 0)))
    seams, plates = surfaces(w, (.08, .5), (.53, .9), (.1, .88), flap_c=HULL_D, slat_c=HULL)
    H, NOSE = .58, 1.8
    both = lambda n, pl: cut(n, pl, FLAT, HULL) | {"mirror": "x"}
    nose = grp("nose", [box("stock", [0, H/2, NOSE/2], [.84, H, NOSE], HULL),
                        both("shoulder", plane([.42, H-.19, 0], [.23, H, 0], [.42, H-.19, 1], [1, 1, 0])),
                        both("chine", plane([.42, .14, 0], [.28, 0, 0], [.42, .14, 1], [1, -1, 0])),
                        both("plan", plane([.42, 0, .95], [.42, 1, .95], [.13, 0, NOSE], [1, 0, 1])),
                        cut("brow", plane([0, H, 1.12], [1, H, 1.12], [0, .2, NOSE], [0, 1, 1]), FLAT, HULL),
                        cut("chin", plane([0, 0, 1.45], [1, 0, 1.45], [0, .12, NOSE], [0, -1, 1]), FLAT, HULL),
                        box("trough", [0, H, .66], [.42, .34, .86], DARK, mode="sub"),
                        line("nose_line", 1.3, depth=.007), line("aft_line", .34, depth=.007),
                        box("sensor", [.4, .24, 1.0], [.1, .1, .22], DARK, mode="sub", mirror="x")])
    canopy = [box("glass", [0, .43, .72], [.34, .12, .62], GLASS, round=.3)]
    ribs = grp("hoops", [box("hoop", [0, .5, 0], [.44, .06, .05], HULL_L)], at=[0, 0, .5], repeat=lin(1, 1, 3, 0, 0, .22))
    rails = box("sill", [.265, H, .62], [.09, .06, .98], HULL_L, mirror="x", round=.2)
    collar = clip_plate("collar", .94, H+.1, .16, .2, FRAME, at=(0, H/2+.02, 0))
    hoop = grp("arch", [box("post", [.29, H+.03, .14], [.12, .16, .14], HULL_L, mirror="x"),
                        box("lintel", [0, H+.11, .14], [.7, .07, .14], HULL_L, round=.15)])
    tips = pod("tip", 1.47, .1, .15, -.14, .44, HULL_L, .18, .14)
    half = [w.body("wedge", HULL_L), *seams, tips]
    metal = [cyl("sensor_lens", [.36, .24, 1.0], .032, .1, STEEL, axis="x", mirror="x"),
             bolt("collar_bolt", [.37, .5, .16], .022, mirror="x"), bolt("collar_bolt_low", [.37, .14, .16], .022, mirror="x")]
    accent = [mir("marks", [stripe(w, "stripe", .72, 1.02, .45, ACCENT, .08)])]
    light = [box("nav", [1.47, .07, .44], [.04, .05, .04], LIGHT, mirror="x")]
    ls = layers(Hull=[grp("Body", [nose, ribs, rails, hoop]), mir("Canards", half)], Frame=[collar, mir("plates", plates)],
                Metal=metal, Accent=accent, Light=light)
    ls.append(L("Glass", canopy, .15, .2))
    return ("Nose with canards: a short faceted nose with an open sensor and cockpit trough under three hoops and two forward wings. "
            "One wedge aerofoil per side with flap, aileron and slat and a small tip pod. The flat octagon collar on z = 0 "
            "(0.94 x 0.68, the kit mating face scaled down) mounts on a fuselage; nose +z, underside flat on y = 0.", ls)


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
            box("side_vent", [X+.4, Y, -.25], [.1, .3, .5], DARK, mode="sub"),
            box("top_hatch", [X, Y+.42, -.25], [.4, .1, .7], HULL_L, mode="seam", blend=.01)]
    lip = grp("lip", [octa("ring", X, Y, .74, .78, 1.02, 1.13, .2, FRAME),
                      box("hole", [X, Y, 1.08], [.52, .56, .4], DARK, mode="sub", round=.2)])
    vanes = louvres("vanes", .56, .54, 5, .09, HULL_D, at=(X, Y, .84))
    side = louvres("side_blades", .46, .28, 4, .045, HULL_D, at=(0, 0, 0))
    side = grp("side_slats", [side], at=[X+.37, Y, -.25], rotate=[0, 90, 0])
    orange = grp("band", [octa("outer", X, Y, .815, .855, .82, .91, .203, ACCENT), octa("inner", X, Y, .78, .82, .7, 1.0, .19, ACCENT, mode="sub")])
    nozzle = [cyl("can", [X, Y, -1.6], .33, .34, FRAME, axis="z", round=.06),
              grp("ribs", [box("rib", [0, 0, 0], [.07, .05, .28], HULL_D)], at=[X, Y, -1.62], repeat=rad(14, .325, "z")),
              cyl("tail_ring", [X, Y, -1.83], .28, .16, FRAME, axis="z", round=.1),
              cyl("bore", [X, Y, -1.95], .21, .5, DARK, axis="z", mode="sub")]
    root = grp("Root", [box("plate", [.07, .22, -.17], [.14, .44, 1.55], HULL_D, round=.12),
                        box("loop", [.14, .55, -.3], [.12, .34, .5], HULL_L, round=.2),
                        box("loop_hole", [.14, .53, -.3], [.3, .18, .28], HULL_L, mode="sub", round=.2)])
    metal = [hb, cyl("cone", [X, Y, -1.74], .09, .14, STEEL, axis="z", round=.6),
             grp("root_bolts", [cyl("nut", [0, 0, 0], .035, .05, STEEL, axis="x")], at=[.14, .22, -.17], repeat=lin(1, 1, 4, 0, 0, .39))]
    hull = [w.body("wedge", HULL), *seams, panel(w, "panel", 1.15, 1.65, .25, .66), hs, root, grp("Pod", body)]
    frame = [*plates, hp, lip, *nozzle]
    accent = [orange, stripe(w, "stripe", 1.62, 1.92, .45)]
    light = [box("nav", [X+.3, Y+.3, -1.45], [.07, .07, .05], LIGHT)]
    return ("Wing with engine pod: a thick stub wing carrying a boxed octagonal engine at its tip, with a deep vaned intake, side "
            "louvres, an orange lip band and a ribbed nozzle. The flat root plate on x = 0 with its lifting loop bolts to a hull "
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
    metal = [bolt("face_bolts", [.18, .34, .84], .022, mirror="x"), bolt("face_bolts_low", [.18, .06, .84], .022, mirror="x"),
             fh[0][2], fh[1][2], cyl("pin", [0, .2, .9], .045, .06, STEEL, axis="z", round=.2)]
    accent = [mir("marks", [stripe(w, "stripe", .85, 1.18, .48)]), *band(fin, "fin_band", 1.1, .11, BLUE, .36, .98)]
    light = [box("nav", [1.54, .08, -.64], [.05, .05, .04], LIGHT, mirror="x")]
    hull = [mir("Planes", half), boom, grp("Fin", [fin.body("fin", HULL_L), rs, fh[0][0]])]
    frame = [collar, spigot, mir("plates", plates), rp, fh[0][1], fh[1][1]]
    return ("Cross tail: one tall swept fin and two swept tailplanes on a faceted boom that tapers aft. Aerofoil surfaces with slat, "
            "flap, elevator and rudder lines, hatches and small tip pods. The bolted collar and spigot at the front (+z) plug into "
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
    vent = grp("vent", [box("pad", [0, .36, .215], [.27, .36, .09], HULL_D, round=.08),
                        box("bay", [0, .36, .27], [.2, .29, .12], DARK, mode="sub"),
                        louvres("blades", .215, .28, 6, .03, HULL_L, at=(0, .36, .236))])
    metal = [cyl("pad_bolts", [.117, .52, .262], .011, .014, STEEL, axis="z", mirror="x"),
             cyl("pad_bolts_low", [.117, .2, .262], .011, .014, STEEL, axis="z", mirror="x"),
             grp("rivets", [cyl("rivet", [0, 0, 0], .012, .02, STEEL, axis="x")], at=[-.237, .24, 0], repeat=lin(1, 2, 2, 0, .2, .1))]
    return ("Exhaust stack: a slant-cut pipe with a hazard band on a cone shoulder, a drum with a louvred access vent on the front and "
            "a footed base ring with gussets. Stands on a hull or deck, base on y = 0.",
            layers(Hull=[drum, *cone, pipe, vent], Frame=base, Metal=metal, Accent=[hazard]))


def vent_louvre():
    D = .24
    shell = grp("box", [box("shell", [0, 0, D/2], [.66, .6, D], HULL_D),
                        box("edge_r", [.33, .3, D/2], [.1, .1, 1], HULL_D, mode="sub", rotate=[0, 0, 45], mirror="xy"),
                        box("side_bay", [.33, 0, .11], [.06, .42, .13], DARK, mode="sub", mirror="x"),
                        box("top_bay", [0, .3, .11], [.46, .06, .13], DARK, mode="sub", mirror="y")])
    ribs = [box("side_ribs", [.3, 0, .11], [.022, .44, .02], HULL, mirror="x", repeat={"linear": [1, 1, 3], "steps": [0, 0, .042]}),
            box("top_ribs", [0, .27, .11], [.02, .022, .15], HULL, mirror="y", repeat={"linear": [4, 1, 1], "steps": [.11, 0, 0]})]
    face = grp("face", [clip_plate("flange", .84, .76, .1, .06, HULL, at=(0, 0, D-.01), bevel=.018),
                        box("lip", [0, 0, D+.09], [.7, .62, .05], HULL_L, round=.12),
                        box("bay", [0, 0, D+.05], [.62, .56, .44], DARK, mode="sub")])
    blades = louvres("blades", .64, .56, 8, .045, HULL_L, at=(0, 0, D+.045), tilt=40)
    metal = [bolt("corner", [.37, .33, D+.09], .024, mirror="xy")]
    return ("Louvre vent: a thick bevelled frame with four corner bolts, eight angled blades over a deep dark bay, and a shallow "
            "box behind with ribbed side and top recesses. Back flat on z = 0 on a hull or wall, facing +z. 0.84 x 0.76 m.",
            layers(Hull=[shell, face, blades], Frame=ribs, Metal=metal))


PARTS = {"wings": [tail_folding, wing_canard, wing_engine_pod, tail_cross], "vents": [exhaust_stack, vent_louvre]}

if __name__ == "__main__":
    for cat, fs in PARTS.items():
        for f in fs:
            if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
            about, ls = f()
            d = PARTS_DIR / cat / f.__name__ / "candidates"
            n = sum(prims(x) for l in ls for x in l["shapes"])
            print(f.__name__, n, "primitives"); assert n < (85 if cat == "wings" else 60)
            (d / "c01.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
