"""Form-rule rework of batch 12 (sk_12.py): one moulded shell, faired wings, stepped seams, no colour-only plates.
Writes wing_canard c91 (from the level piece c90) and c03 of the rest. Run: python tools/designs/sk_r12.py [id ...]"""
import json, math, sys
from sk_12 import *          # sk_12 sets sys.path, parts and wing tools
from sk_05 import pbox

def soft(g, **blends):
    """Set blend on named cuts of a group: soft(w.body(..), face0=.14)."""
    for k in g["children"]:
        if k["name"] in blends: k["blend"] = blends[k["name"]]; k.pop("chamfer", None)
    return g

def wedge(w, c):
    """The level piece's wing section: broad soft crest, crisp trailing edge."""
    if w.sym: return soft(w.body("fin", c), face0=.05, face3=.05, face2=.02, face5=.02, face1=.008, face4=.008)
    return soft(w.body("wedge", c), face0=.12, face1=.02, face2=.04, face3=.015)

def field(w, n, a, b):
    """Stepped inspection panel between the slat and flap lines, turned with the sweep; a, b are span fractions."""
    a, b = a*w.S, b*w.S
    p, q = w.pt(a, .46), w.pt(b, .46)
    d = [q[0]-p[0], q[1]-p[1]]; ln = math.hypot(*d); d = [d[0]/ln, d[1]/ln]
    ch = w.lez(b)-w.tez(b)                                   # outboard chord: the narrowest
    def bx(name, t, k, l, wd, r, bl, **kw):
        s = a+(b-a)*t
        return pbox(name, w.f, [s, 0, w.pt(s, k)[1]], [d[0], 0, d[1]], [0, 1, 0], [l, 1, wd], DARK, round=r, blend=bl, **kw)
    return grp(n, [bx("main", .5, .45, ln, .26*ch, .12, 0), bx("step", .2, .58, .34*ln, .17*ch, .2, .04),
                   bx("notch", .92, .57, .3*ln, .14*ch, .2, .04, mode="sub")], mode="seam", blend=.009)

def rounded(n, at, size, **k): return box(n, at, size, DARK, round=k.pop("round", .12), **k)


def wing_canard():
    d = json.loads((PARTS_DIR/"wings/wing_canard/candidates/c90.json").read_text())
    wing = next(s for l in d["layers"] for s in l["shapes"] if s["name"] == "Canards")
    p = next(c for c in wing["children"] if c["name"] == "wing_panel")
    # the old panel ran across the slat line: keep it wholly between slat and flap/aileron hinges
    def bx(n, x, z, l, wd, **k): return box(n, [x, .06, z], [l, 1, wd], DARK, rotate=[0, 18, 0], **k)
    p["children"] = [bx("field", 1.05, .78, .76, .27, round=.12), bx("step", .84, .76, .26, .22, round=.2, blend=.045),
                     bx("notch", 1.36, .59, .24, .16, round=.2, blend=.04, mode="sub")]
    return d["about"], d["layers"]


def soft_oct(n, x, y, w_, h, z0, z1, ch, c, soften, **k):
    return grp(n, [box("block", [0, 0, 0], [w_, h, z1-z0], c),
                   box("corner", [w_/2, h/2, 0], [ch*2**.5, ch*2**.5, 3], c, rotate=[0, 0, 45], mode="sub", blend=soften, mirror="xy")],
               at=[x, y, (z0+z1)/2], **k)

def wing_engine_pod():
    w = Wing(2.0, .5, -.85, -.05, -.95, .26, .18, Frame((.1, .14, 0)))
    seams, _ = surfaces(w, (.1, .42), (.45, .76), (.1, .76))
    X, Y = 2.35, .42
    spine = grp("spine", [box("ridge", [X, Y+.43, -.3], [.3, .12, 1.8], HULL, round=.3),
                          box("ramp_f", [X, Y+.52, .62], [.5, .14, .3], HULL, mode="sub", rotate=[35, 0, 0], blend=.02),
                          box("ramp_a", [X, Y+.52, -1.22], [.5, .14, .3], HULL, mode="sub", rotate=[-35, 0, 0], blend=.02)], blend=.05)
    pod_ = grp("Pod", [
        soft_oct("shell", X, Y, .8, .84, -1.45, 1.05, .2, HULL_L, .07),
        soft_oct("lip", X, Y, .75, .79, .98, 1.14, .2, HULL_L, .05, blend=.02),
        spine,
        box("mouth", [X, Y, 1.08], [.52, .56, .96], DARK, mode="sub", round=.35, blend=.03),
        box("side_vent", [X+.4, Y-.04, .3], [.1, .28, .4], DARK, mode="sub", round=.3, blend=.012),
        box("cheek_bay", [X+.31, Y+.31, .3], [.12, .2, .42], DARK, mode="sub", rotate=[0, 0, 45], blend=.012),
        grp("step_fwd", [rounded("hi", [X, Y+.85, 1.6], [3, 2, 2], round=.05), rounded("lo", [X, Y-1.15, 1.76], [3, 2, 2], round=.05, blend=.04)],
            mode="seam", blend=.01),
        grp("step_aft", [rounded("hi", [X, Y+1, -1.88], [3, 2, 2], round=.05), rounded("lo", [X, Y-1, -2.05], [3, 2, 2], round=.05, blend=.04)],
            mode="seam", blend=.01)])
    root = grp("Root", [box("flange", [.06, .27, -.19], [.12, .54, 1.62], HULL_D, round=.1),
                        box("corners", [.06, .54, .62], [.3, .2, .2], HULL_D, mode="sub", rotate=[45, 0, 0]),
                        box("corners_aft", [.06, .54, -1.0], [.3, .2, .2], HULL_D, mode="sub", rotate=[45, 0, 0])])
    plane_ = grp("Plane", [wedge(w, HULL), *seams, field(w, "panel", .3, .72)], blend=.06)
    vanes = louvres("vanes", .56, .54, 5, .09, HULL_D, at=(X, Y, .84))
    side = grp("side_slats", [louvres("side_blades", .36, .26, 4, .04, HULL_D)], at=[X+.37, Y-.04, .3], rotate=[0, 90, 0])
    hatch = box("access", [X+.4, Y-.02, -.55], [.035, .42, .48], HULL, round=.3)
    cheek = grp("cheek", [box("slat", [0, 0, 0], [.03, .2, .03], HULL_L, rotate=[0, 0, 45])], at=[X+.285, Y+.285, .3], repeat=lin(1, 1, 4, 0, 0, .1))
    nozzle = [cyl("can", [X, Y, -1.54], .34, .22, FRAME, axis="z", round=.1),
              grp("petals", [lathe("shell", [X, Y, -1.8], [[.325, -.17], [.245, .17]], HULL_D, rotate=[-90, 0, 0]),
                             grp("slots", [box("slot", [0, 0, 0], [.8, .03, .28], DARK)], at=[X, Y, -1.92], repeat=rad(6, 0, "z"), mode="sub"),
                             cyl("throat", [X, Y, -1.92], .2, .6, DARK, axis="z", mode="sub")])]
    bolts = [grp(f"root_bolts{i}", [cyl("nut", [0, 0, 0], .034, .05, STEEL, axis="x", round=.2)], at=[.125, y, -.19], repeat=lin(1, 1, 5, 0, 0, .31))
             for i, y in enumerate((.075, .465))]
    latches = box("latches", [X+.425, Y+.12, -.55], [.03, .06, .09], STEEL, round=.3, repeat=lin(1, 2, 2, 0, -.26, .3))
    metal = [latches, *bolts, cyl("cone", [X, Y, -1.72], .09, .2, STEEL, axis="z", round=.6)]
    light = [box("nav", [X+.29, Y+.29, -1.43], [.07, .07, .06], LIGHT, round=.4)]
    return ("Wing with engine pod: a stub wing faired into a moulded octagonal engine pod with a rolled intake lip, vaned intake, "
            "faired spine, latched access hatch, cheek and side vents and a petal nozzle. The bolted root flange on x = 0 bolts to a "
            "hull side (mirror it for the other side). Nose +z, underside of the pod on y = 0.",
            layers(Hull=[root, pod_, plane_, grp("Intake", [vanes, side]), hatch, cheek], Frame=nozzle, Metal=metal, Light=light))


def tail_cross():
    w = Wing(1.35, -.05, -.95, -.72, -1.25, .15, .06, Frame((.18, .12, 0)))
    seams, _ = surfaces(w, (.1, .52), (.55, .9), (.12, .88))
    fin = Wing(1.35, -.05, -1.12, -.95, -1.4, .15, .06, Frame((0, .34, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs, _ = fin.flap("rudder", .2, .86, .68, HULL_D, depth=.011)
    H = .4
    both = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"mirror": "x", "blend": b}
    one = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"blend": b}
    boom = grp("boom", [box("stock", [0, H/2, -.2], [.46, H, 1.9], HULL),
                        both("shoulder", plane([.23, H-.13, 0], [.1, H, 0], [.23, H-.13, 1], [1, 1, 0]), .045),
                        both("chine", plane([.23, .1, 0], [.13, 0, 0], [.23, .1, 1], [1, -1, 0]), .03),
                        both("plan", plane([.23, 0, -.35], [.23, 1, -.35], [.08, 0, -1.15], [1, 0, -1]), .06),
                        one("belly", plane([0, 0, -.35], [1, 0, -.35], [0, .2, -1.15], [0, -1, -1]), .05),
                        grp("front_line", [rounded("hi", [0, 1.2, 1.5], [2, 2, 2], round=.02), rounded("lo", [0, -.8, 1.62], [2, 2, 2], round=.02, blend=.03)],
                            mode="seam", blend=.008)])
    tip = soft(pod("tip_pod", 1.54, .13, .17, -1.32, -.64, HULL_L, .2, .16), face0=.025, face1=.02, face2=.035, face3=.025) | {"blend": .035}
    half = grp("Planes", [wedge(w, HULL_L), *seams, field(w, "panel", .3, .78), tip], mirror="x", blend=.055)
    fin_ = grp("Fin", [wedge(fin, HULL_L), rs, rudder_gap(fin, .2, .8, .68), field(fin, "fin_panel", .25, .68)], blend=.055)
    collar = clip_plate("collar", .54, .46, .1, .12, FRAME, at=(0, .2, .74))
    spigot = cyl("spigot", [0, .2, .87], .12, .08, FRAME, axis="z", round=.1)
    frames = [clip_plate(f"frame{i}", .52, .43, .09, .12, FRAME, at=(0, .215, z), bevel=.012) for i, z in enumerate((.2, -.44))]
    door = box("door", [.228, .2, .5], [.03, .2, .3], HULL_D, round=.3, mirror="x")
    sensor = [cyl("sensor_drum", [0, .3, -1.19], .095, .14, FRAME, axis="z", round=.2),
              cyl("sensor_nose", [0, .3, -1.28], .065, .08, HULL_D, axis="z", round=.5)]
    lens = box("sensor_lens", [0, .3, -1.32], [.06, .06, .03], LIGHT, round=.6)
    latches = box("door_latches", [.248, .2, .5], [.022, .05, .05], STEEL, mirror="x", round=.3, repeat=lin(1, 1, 2, 0, 0, .18))
    cap = fin.f.pt([1.36, 0, -1.18])
    top = cyl("tip_rail", [0, round(cap[1], 4), -1.18], .045, .52, STEEL, axis="z", round=.6)
    metal = [bolt("face_bolts", [.18, .34, .84], .022, mirror="x"), bolt("face_bolts_low", [.18, .06, .84], .022, mirror="x"),
             latches, cyl("pin", [0, .2, .9], .045, .06, STEEL, axis="z", round=.2), top]
    light = [lens, box("nav", [1.54, .075, -.65], [.05, .05, .05], LIGHT, mirror="x", round=.4)]
    return ("Cross tail: one tall swept fin and two swept tailplanes faired into a soft-faceted boom that tapers aft. Slat, flap, elevator "
            "and rudder gaps, stepped panels, two boom frames, access doors, a tail sensor, a fin-tip rail and small tip pods. The bolted "
            "collar and spigot at the front (+z) plug into a fuselage; underside flat on y = 0.",
            layers(Hull=[boom, half, fin_, door], Frame=[*frames, *sensor, collar, spigot], Metal=metal, Light=light))


def tail_folding():
    w = Wing(1.85, .45, -.88, -.25, -1.0, .2, .075, Frame((.34, 0, 0)))
    seams, _ = surfaces(w, (.1, .52), (.55, .92), (.12, .9))
    a = math.radians(8)
    fin = Wing(1.45, .35, -.85, -.5, -1.08, .14, .065,
               Frame((-.24, .44, 0), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0)), sym=True)
    rs, _ = fin.flap("rudder", .12, .86, .68, HULL_D, depth=.011)
    ss, _ = fin.flap("lead", .1, .9, .2, HULL_L, -1, .009)
    tip = fin.f.pt([1.46, 0, -.79])
    # each surface faired into its own root only; nothing blends across the hinge
    plane_ = grp("Plane", [box("plane_root", [.3, .1, -.22], [.24, .2, 1.3], HULL_D, round=.45),
                           grp("half", [wedge(w, HULL_L), *seams, field(w, "panel", .3, .78)], blend=.06)])
    fin_ = grp("Fin", [box("fin_root", [-.21, .4, -.25], [.26, .18, 1.22], HULL_D, rotate=[0, 0, 8], round=.45),
                       grp("half", [wedge(fin, HULL_L), rs, ss, rudder_gap(fin, .14, .84, .68), field(fin, "fin_panel", .25, .7)], blend=.055)])
    hinge = grp("Knuckles", [
        grp("plane_knuckles", [cyl("k", [0, 0, 0], .095, .185, FRAME, axis="z", round=.1),
                               box("arm", [.13, -.055, 0], [.26, .08, .15], FRAME, round=.2, blend=.015)], at=[0, .2, -.22], repeat=lin(1, 1, 3, 0, 0, .4)),
        grp("fin_knuckles", [cyl("k", [0, 0, 0], .095, .185, HULL_L, axis="z", round=.1),
                             box("arm", [-.09, .09, 0], [.24, .09, .15], HULL_L, rotate=[0, 0, -45], round=.2, blend=.015)],
            at=[0, .2, -.22], repeat=lin(1, 1, 2, 0, 0, .4))])
    z = -.22
    rams = []
    for i, zz in enumerate((z+.56, z-.56)):
        p, q = [.37, .23, zz], [-.22, .5, zz]
        m = [x+(y-x)*.55 for x, y in zip(p, q)]
        rams += [rod(f"gland{i}", p, m, .05, FRAME), rod(f"rod{i}", m, q, .028, STEEL),
                 cyl(f"eye_a{i}", p, .055, .1, STEEL, axis="z", round=.2), cyl(f"eye_b{i}", q, .055, .1, STEEL, axis="z", round=.2)]
    metal = [cyl("pin", [0, .2, z], .038, 1.08, STEEL, axis="z", round=.2), *rams,
             cyl("tip_rail", [round(tip[0], 4), round(tip[1], 4), -.79], .04, .66, STEEL, axis="z", round=.6)]
    light = [box("nav", [2.17, .05, -.3], [.07, .04, .05], LIGHT, round=.4)]
    return ("Folding tail: an upright fin and a tailplane, each faired into its own root rail, joined by an exposed barrel hinge "
            "(alternating knuckles on one pin) with a hydraulic ram fore and aft. Flap, slat and rudder gaps, stepped panels, a rail on "
            "the fin tip. Flat underside of the plane and hinge root on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[plane_, fin_, hinge], Metal=metal, Light=light))


def exhaust_stack():
    slant = box("slant", [0, 1.17, 0], [.6, .2, .7], DARK, mode="sub", rotate=[28, 0, 0])
    cast = grp("casting", [
        cyl("foot_ring", [0, .035, 0], .3, .07, HULL_D, round=.1),
        cyl("seat", [0, .09, 0], .255, .07, HULL_D, round=.1, blend=.006),
        cyl("body", [0, .38, 0], .24, .54, HULL, round=.16, blend=.015),
        grp("gussets", [box("rib", [0, 0, 0], [.05, .13, .05], HULL, round=.15)], at=[0, .125, 0], repeat=rad(10, .25), blend=.014),
        lathe("shoulder", [0, .71, 0], [[.225, -.09], [.15, .08]], HULL, blend=.022),
        cyl("tube", [0, .95, 0], .14, .34, HULL_L, blend=.018),
        cyl("neck", [0, .8, 0], .166, .045, HULL_L, round=.15, blend=.004),
        box("pad", [0, .36, .235], [.27, .36, .09], HULL_D, round=.2, blend=.016),
        cyl("lug", [0, .745, -.19], .055, .045, HULL_L, axis="x", round=.15, blend=.018),
        cyl("bore", [0, .99, 0], .115, .4, DARK, mode="sub", blend=.006), slant,
        box("bay", [0, .36, .31], [.2, .29, .2], DARK, mode="sub", round=.2, blend=.01),
        cyl("hole", [0, .76, -.214], .022, .12, DARK, axis="x", mode="sub"),
        grp("course", [box("above", [0, .875, 0], [.8, .59, .8], DARK),
                       box("lift", [-.17, .57, .17], [.2, .09, .2], DARK, rotate=[0, -45, 0], mode="sub", round=.3, blend=.02)],
            mode="seam", blend=.007)])
    vent = louvres("blades", .215, .28, 5, .026, HULL_L, at=(0, .36, .258))
    shield = grp("shield", [cyl("outer", [0, .37, 0], .29, .38, HULL_L, round=.05), cyl("inner", [0, .37, 0], .265, .5, DARK, mode="sub"),
                            box("back_half", [0, .37, -.3], [.4, .6, .26], HULL_L, mode="intersect")])
    clamps = grp("clamp", [cyl("band", [0, 0, 0], .268, .04, FRAME, round=.2), cyl("bore", [0, 0, 0], .232, .2, FRAME, mode="sub")],
                 at=[0, .37, 0], repeat=lin(1, 2, 1, 0, .28))
    metal = [cyl("pad_bolts", [.117, .52, .282], .011, .014, STEEL, axis="z", mirror="x", round=.3),
             cyl("pad_bolts_low", [.117, .2, .282], .011, .014, STEEL, axis="z", mirror="x", round=.3)]
    return ("Exhaust stack: one casting of footed base, drum, shoulder and slant-cut pipe with filleted gussets, vent boss and lifting "
            "lug; a louvred access vent on the front and a clamped heat shield on the back. Stands on a hull or deck, base on y = 0.",
            layers(Hull=[cast, vent, shield], Frame=[clamps], Metal=metal))


def vent_louvre():
    D = .24
    frame = grp("pressing", [
        grp("box", [box("shell", [0, 0, D/2], [.66, .6, D], HULL),
                    box("edge_r", [.33, .3, D/2], [.1, .1, 1], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=.035)]),
        clip_plate("flange", .84, .76, .1, .06, HULL, at=(0, 0, D-.01), bevel=.018, blend=.016),
        box("lip", [0, 0, D+.09], [.7, .62, .06], HULL_L, round=.3, blend=.012),
        box("bay", [0, 0, D+.05], [.62, .56, .46], DARK, mode="sub", round=.22, blend=.016),
        box("side_bay", [.33, 0, .11], [.06, .42, .13], DARK, mode="sub", mirror="x", round=.4, blend=.008),
        box("top_bay", [0, .3, .11], [.46, .06, .13], DARK, mode="sub", mirror="y", round=.4, blend=.008),
        grp("rail_breaks", [rounded("mid", [0, 0, D+.09], [1.2, .3, .2]), rounded("tab", [0, -.11, D+.09], [.77, .16, .2], blend=.03)],
            mode="seam", blend=.007)])
    duct = [clip_plate("duct_flange", .76, .7, .035, .07, FRAME)]
    ribs = [box("side_ribs", [.3, 0, .11], [.022, .44, .02], HULL, mirror="x", repeat={"linear": [1, 1, 3], "steps": [0, 0, .042]}),
            box("top_ribs", [0, .27, .11], [.02, .022, .15], HULL, mirror="y", repeat={"linear": [4, 1, 1], "steps": [.11, 0, 0]})]
    blades = louvres("blades", .64, .56, 8, .029, HULL_L, at=(0, 0, D+.045), tilt=40)
    metal = [bolt("corner", [.37, .33, D+.09], .024, mirror="xy"), bolt("duct_bolt", [.355, .2, .035], .016, mirror="xy")]
    return ("Louvre vent: a one-piece pressed frame with a rolled lip and rounded opening, eight angled blades over a deep dark bay, and "
            "a shallow box with a bolted duct flange behind, ribbed side and top recesses. Back flat on z = 0 on a hull or wall, facing "
            "+z. 0.84 x 0.76 m.", layers(Hull=[frame, blades], Frame=[*duct, *ribs], Metal=metal))


PARTS = {"wings": [tail_folding, wing_canard, wing_engine_pod, tail_cross], "vents": [exhaust_stack, vent_louvre]}

if __name__ == "__main__":
    for cat, fs in PARTS.items():
        for f in fs:
            if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
            about, ls = f()
            n = sum(prims(x) for l in ls for x in l["shapes"])
            print(f.__name__, n, "primitives"); assert n <= {"tail_folding": 75, "exhaust_stack": 40, "vent_louvre": 28}.get(f.__name__, 85)
            c = "c91" if f.__name__ == "wing_canard" else "c03"
            (PARTS_DIR / cat / f.__name__ / "candidates" / f"{c}.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
