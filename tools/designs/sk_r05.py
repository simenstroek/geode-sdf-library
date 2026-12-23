"""Form-rule rework of batch 05 (sk_05.py): moulded soft-faceted bodies and pods, wings faired into them, rolled lips,
stepped seams that outline real panels, no decals or colour-only plates. Writes c03. Run: python tools/designs/sk_r05.py [id ...]"""
import json, math, sys
from sk_12 import *          # sk_12 sets sys.path and re-exports batch 05's wing tools
from sk_05 import fairing, ROOT
from sk_r12 import soft, wedge, field
from scifi_kit import WHITE

def wing_lines(w, flap=(.08, .5), ail=(.54, .92), slat=(.1, .9), slat_f=.15):
    """Flap, aileron and slat gaps only (no plates)."""
    s = surfaces(w, flap, ail, slat, slat_f=slat_f)[0]
    for k in s: k["blend"] = .011 if k["name"].startswith("slat") else .013
    return s

def panel_(w, n, a, b): return field(w, n, a, b) | {"blend": .011}

def body(name, c, nose, tail, hw, h, *a):
    """The moulded centre body: batch 05's six cuts, turned softly; widest at the nose, the underside nearly crisp."""
    return soft(fairing(name, c, nose, tail, hw, h, *a), face0=.14*h, face1=.13*h, face2=.1*h, face3=.2*h, face4=.015, face5=.1*h)

def step(n, y, z_hi, z_lo, nose=1):
    """Stepped frame line round a body: above height y at z_hi, below at z_lo, the corner turned with a radius."""
    return grp(n, [box("hi", [0, y+1, z_hi+nose], [3, 2, 2], DARK, round=.05), box("lo", [0, y-1, z_lo+nose], [3, 2, 2], DARK, round=.05, blend=.035)],
               mode="seam", blend=.012)

def cover(n, y, z, wd, ln):
    """Removable cover with a stepped tab, outlined in one seam."""
    return grp(n, [box("main", [0, y, z], [wd, .2, ln], DARK, round=.3),
                   box("tab", [0, y, z-ln*.55], [wd*.5, .2, ln*.45], DARK, round=.3, blend=.035)], mode="seam", blend=.011)

def mouth(n, at, w_, h, d, c, lip=.035, fair=.015):
    """Opening facing z with a rolled lip: (lip to add, hole to cut)."""
    return (box(n+"_lip", at, [w_+2*lip, h+2*lip, d], c, round=.4, blend=fair),
            box(n+"_hole", at, [w_, h, d*2.6], DARK, mode="sub", round=.4, blend=.018))

def tip_pod(n, x, w_, h, z0, z1, c, nose, tail):
    return soft(pod(n, x, w_, h, z0, z1, c, nose, tail), face0=.18*h, face1=.15*h, face2=.2*h, face3=.18*h) | {"blend": .035}


def wing_swept_canted():
    w = Wing(2.05, .55, -.95, -.72, -1.3, .24, .085)
    c = math.radians(70)
    tip = Frame((2.0, .04, 0), (math.cos(c), math.sin(c), 0), (-math.sin(c), math.cos(c), 0))
    fin = Wing(.8, -.5, -1.42, -1.14, -1.54, .11, .05, tip, sym=True)
    rs = fin.flap("rudder", .12, .82, .68, HULL, depth=.011)[0]
    half = grp("Wings", [wedge(w, HULL), *wing_lines(w, slat=(.1, .9), slat_f=.17), panel_(w, "panel", .32, .76),
                         tip_pod("rail", 2.03, .18, .16, -1.46, -.48, HULL, .3, .22),
                         grp("canted", [wedge(fin, HULL), rs, rudder_gap(fin, .16, .76, .68)], blend=.035)], mirror="x", blend=.05)
    spine = grp("spine", [box("block", [0, .33, -.3], [.36, .2, 1.2], HULL, round=.25),
                          cut("ramp", plane([0, .43, .02], [1, .43, .02], [0, .34, .32], [0, 1, 1]), FLAT, HULL) | {"blend": .035}], blend=.035)
    core = grp("Body", [body("core", HULL, 1.35, -1.12, .4, .36, .13), spine,
                        cover("nose_cover", .34, 1.0, .26, .26), step("nose_line", .17, .7, .58), step("aft_line", .17, -.5, -.66, -1)])
    il, ih = mouth("intake", [.3, .28, .34], .12, .1, .36, HULL, .03, .05)
    nl, nh = mouth("nozzle", [.19, .16, -1.1], .19, .11, .14, HULL)
    openings = grp("Openings", [il, ih, nl, nh], mirror="x")
    vent = box("vent_bay", [0, .44, -.55], [.24, .08, .4], DARK, mode="sub", round=.3, blend=.014)
    metal = [cyl("jet", [.19, .16, -1.06], .045, .07, STEEL, axis="z", mirror="x", round=.3),
             box("vent_slats", [0, .41, -.55], [.26, .02, .035], STEEL, round=.4, repeat=lin(1, 1, 4, 0, 0, .095)),
             box("intake_vane", [.3, .28, .4], [.15, .016, .07], STEEL, mirror="x", round=.4)]
    return ("Swept wing pair on a low fairing: the main lifting part of a fighter or shuttle. A moulded soft-faceted centre body "
            "with rolled-lip intakes and twin nozzles, a louvred vent and a nose cover; one wing per side faired into it, with slat, "
            "flap and aileron gaps and a stepped panel; canted tip fins with rudders on stout rails. Flat underside on y = 0 mounts "
            "on a hull; nose +z.",
            layers(Hull=[core, half, openings, vent], Metal=metal,
                   Light=[box("nav", [2.03, .09, -.475], [.05, .04, .03], LIGHT, mirror="x", round=.4)]))


def tail_delta_fin():
    w = Wing(1.6, .75, -.95, -.72, -1.15, .2, .055)
    fin = Wing(1.35, .2, -.98, -.72, -1.22, .16, .06, Frame((0, .12, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .2, .84, .7, HULL, depth=.012)[0]
    planes = grp("Planes", [wedge(w, HULL), *wing_lines(w, (.14, .52), (.56, .9), (.18, .88)), panel_(w, "panel", .34, .74)],
                 mirror="x", blend=.045)
    saddle = grp("saddle", [box("block", [0, .28, -.28], [.28, .26, 1.4], HULL, round=.2),
                            cut("ramp", plane([0, .41, .1], [1, .41, .1], [0, .29, .42], [0, 1, 1]), FLAT, HULL) | {"blend": .035}], blend=.04)
    core = grp("Body", [body("core", HULL, 1.22, -1.05, .27, .3, .11, .08, .07), saddle,
                        cover("nose_cover", .3, .8, .24, .24), step("nose_line", .15, .54, .42), step("aft_line", .15, -.52, -.68, -1)])
    fin_ = grp("Fin", [wedge(fin, HULL), rs, rudder_gap(fin, .24, .78, .7), panel_(fin, "fin_panel", .22, .66)], blend=.05)
    nozzle = [cyl("nozzle_lip", [0, .17, -1.09], .15, .16, HULL, axis="z", round=.35, blend=.02),
              cyl("nozzle_bore", [0, .17, -1.18], .11, .22, DARK, axis="z", mode="sub", blend=.015)]
    metal = [cyl("jet", [0, .17, -1.07], .055, .1, STEEL, axis="z", round=.3)]
    light = [box("tail_light", [0, .39, -.965], [.09, .06, .05], LIGHT, round=.4)]
    return ("Delta tail: a clipped delta tailplane with one tall swept centre fin, the rear control surface of a ship. Planes and fin "
            "faired into a moulded soft-faceted spine body with a rolled nozzle; slat, flap, aileron and rudder gaps, stepped panels, "
            "a nose cover and a tail light. Flat underside on y = 0; nose +z.",
            layers(Hull=[core, planes, fin_, *nozzle], Metal=metal, Light=light))


def wing_tip_pod():
    w = Wing(2.0, .55, -.7, .1, -.8, .22, .1, Frame((.2, 0, 0)))
    wing = grp("wing", [wedge(w, HULL), *wing_lines(w, (.14, .5), (.53, .9), (.14, .9)), panel_(w, "panel", .3, .73),
                        step_line(w, "tip_joint", 1.87, 1.83, -.3)], blend=.055)
    soft_cut = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"blend": b}
    root = grp("Body", [box("stock", [.19, .18, 0], [.38, .36, 1.92], HULL),
                        soft_cut("shoulder", plane([.38, .24, 0], [.26, .36, 0], [.38, .24, 1], [1, 1, 0]), .045),
                        soft_cut("nose_side", plane([.38, 0, .5], [.38, 1, .5], [.14, 0, .96], [1, 0, 1]), .05),
                        soft_cut("nose", plane([0, .1, .96], [1, .1, .96], [0, .36, .35], [0, 1, 1]), .07),
                        soft_cut("tail", plane([0, .36, -.55], [1, .36, -.55], [0, .24, -.96], [0, 1, -1]), .045),
                        step("fore_line", .2, .34, .22), step("aft_line", .2, -.52, -.66, -1)])
    rail = tip_pod("rail", 2.3, .28, .26, -1.08, .46, HULL, .5, .34)
    fin = Wing(.95, .15, -.8, -.5, -1.0, .14, .06, Frame((.17, .3, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .16, .84, .7, HULL, depth=.011)[0]
    fin_ = grp("Fin", [wedge(fin, HULL), rs, rudder_gap(fin, .2, .78, .7), panel_(fin, "fin_panel", .24, .66)], blend=.05)
    il, ih = mouth("intake", [.19, .24, .68], .15, .08, .3, HULL)
    nl, nh = mouth("nozzle", [.17, .15, -.95], .18, .11, .12, HULL)
    cuts = [box("rail_window", [2.44, .12, -.32], [.09, .11, .5], DARK, mode="sub", round=.4, blend=.018),
            cyl("muzzle_lip", [2.3, .13, .43], .075, .1, HULL, axis="z", round=.4, blend=.015),
            cyl("muzzle", [2.3, .13, .47], .048, .24, DARK, axis="z", mode="sub", blend=.012)]
    metal = [cyl("jet", [.17, .15, -.9], .045, .07, STEEL, axis="z", round=.3), cyl("barrel", [2.3, .13, .4], .026, .2, STEEL, axis="z", round=.2),
             box("conduit", [2.4, .12, -.32], [.035, .035, .5], STEEL, round=.6)]
    light = [box("nav", [2.3, .257, -.6], [.09, .03, .14], LIGHT, round=.4)]
    return ("Wing with a root fin and a tip pod: a one-sided wing that carries a weapon or sensor pod at its tip. The flat root face "
            "on x = 0 bolts to a hull side (mirror it for the other side). Wing, fin and pod moulded into one shell with slat, flap, "
            "aileron and rudder gaps, stepped panels, a rolled intake, nozzle and muzzle. Nose +z, underside flat on y = 0.",
            layers(Hull=[root, wing, fin_, rail, il, ih, nl, nh, *cuts], Metal=metal, Light=light))


def wing_straight_body():
    w = Wing(2.0, .6, -.5, .05, -.62, .26, .09, Frame((.2, 0, 0)))
    pfin = Wing(.3, -.3, -.78, -.56, -.8, .07, .035, Frame((2.3, .17, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    half = grp("Wings", [wedge(w, WHITE), *wing_lines(w, (.14, .5), (.53, .86), (.14, .86)), panel_(w, "panel", .3, .72),
                         tip_pod("tip_pod", 2.27, .26, .2, -.82, .3, WHITE, .36, .26), wedge(pfin, WHITE) | {"blend": .025}],
               mirror="x", blend=.055)
    spine = grp("spine", [box("block", [0, .53, -.22], [.3, .24, 1.3], HULL, round=.25),
                          cut("ramp", plane([0, .65, .12], [1, .65, .12], [0, .5, .5], [0, 1, 1]), FLAT, HULL) | {"blend": .05},
                          cut("shoulder", plane([.15, .59, 0], [.09, .65, 0], [.15, .59, 1], [1, 1, 0]), FLAT, HULL) | {"mirror": "x", "blend": .025},
                          cut("aft", plane([0, .65, -.62], [1, .65, -.62], [0, .5, -.87], [0, 1, -1]), FLAT, HULL) | {"blend": .04}], blend=.045)
    core = grp("Body", [body("core", HULL, 1.25, -1.0, .42, .53, .18, .2, .14), spine,
                        cover("nose_cover", .5, .78, .34, .3), step("nose_line", .24, .58, .44), step("aft_line", .24, -.42, -.6, -1)])
    il, ih = mouth("intake", [.38, .33, .2], .14, .13, .46, HULL, .04, .06)
    nl, nh = mouth("nozzle", [.2, .2, -.98], .2, .15, .16, HULL)
    openings = grp("Openings", [il, ih, nl, nh], mirror="x")
    recess = box("spine_recess", [0, .66, -.18], [.18, .07, .4], DARK, mode="sub", round=.35, blend=.016)
    metal = [cyl("jet", [.2, .2, -.93], .06, .09, STEEL, axis="z", mirror="x", round=.3),
             box("intake_vanes", [.38, .3, .36], [.19, .018, .1], STEEL, mirror="x", round=.4, repeat=lin(1, 2, 1, 0, .06)),
             box("spine_latches", [0, .632, -.18], [.07, .03, .05], STEEL, round=.3, repeat=lin(1, 1, 2, 0, 0, .2))]
    light = [box("nav", [2.27, .09, .29], [.05, .05, .05], LIGHT, mirror="x", round=.4),
             box("beacon", [0, .65, -.55], [.08, .04, .1], LIGHT, round=.4)]
    return ("Straight tapered wing pair on a tall centre body: the wing module of a transport or drone. A moulded soft-faceted body "
            "with raised spine, rolled-lip side intakes and twin nozzles; white wings faired into it with slat, flap and aileron gaps "
            "and stepped panels, tip pods with small fins and lamps. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[core, half, openings, recess], Metal=metal, Light=light))


def tail_l():
    w = Wing(1.9, .2, -.75, -.22, -.82, .17, .08, Frame((.14, 0, 0)))
    soft_cut = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"blend": b}
    root = grp("Body", [box("stock", [.04, .15, .035], [.44, .3, 1.97], HULL),
                        soft_cut("side", plane([.26, .2, 0], [.16, .3, 0], [.26, .2, 1], [1, 1, 0]), .04),
                        soft_cut("back_side", plane([-.18, .2, 0], [-.08, .3, 0], [-.18, .2, 1], [-1, 1, 0]), .04),
                        soft_cut("nose_r", plane([.26, 0, .45], [.26, 1, .45], [.06, 0, 1.02], [1, 0, 1]), .045),
                        soft_cut("nose_l", plane([-.18, 0, .5], [-.18, 1, .5], [-.04, 0, 1.02], [-1, 0, 1]), .045),
                        soft_cut("nose", plane([0, .09, 1.02], [1, .09, 1.02], [0, .3, .4], [0, 1, 1]), .06),
                        box("upper_step", [.02, .3, -.3], [.24, .08, 1.0], HULL, round=.3, blend=.03),
                        cover("nose_cover", .27, .5, .2, .24), step("root_line", .17, .3, .16), step("root_line_aft", .17, -.55, -.7, -1),
                        box("flange", [.04, .03, -.14], [.62, .06, 1.34], HULL_D, round=.15)])
    wing = grp("wing", [wedge(w, WHITE), *wing_lines(w, (.14, .52), (.55, .9), (.16, .9)), panel_(w, "panel", .32, .74)], blend=.05)
    rail = tip_pod("tip_pod", 2.09, .22, .2, -.98, .14, WHITE, .34, .24)
    fin = Wing(1.4, .3, -.82, -.55, -1.08, .18, .08, Frame((0, .26, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .2, .84, .68, HULL, depth=.012)[0]
    fin_ = grp("Fin", [wedge(fin, WHITE), rs, rudder_gap(fin, .24, .78, .68), panel_(fin, "fin_panel", .2, .62),
                       step_line(fin, "cap_joint", 1.26, 1.2, -.6)], blend=.055)
    nl, nh = mouth("nozzle", [.02, .14, -.94], .2, .11, .12, HULL)
    bolts = cyl("mount_bolts", [-.23, .066, -.14], .024, .03, STEEL, round=.3, repeat=lin(1, 1, 5, 0, 0, .3))
    metal = [bolts, cyl("jet", [.02, .14, -.89], .045, .07, STEEL, axis="z", round=.3)]
    light = [box("nav", [2.09, .08, .135], [.05, .05, .05], LIGHT, round=.4)]
    return ("L tail: one upright swept fin and one tailplane growing from a single moulded root block, the offset tail of a small "
            "craft (mirror for a pair). Surfaces faired into the root, with slat, flap, aileron and rudder gaps and stepped panels, "
            "a tip pod, a rolled nozzle and a bolted mounting flange. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[root, wing, rail, fin_, nl, nh], Metal=metal, Light=light))


PARTS = [wing_swept_canted, tail_delta_fin, wing_tip_pod, wing_straight_body, tail_l]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, ls = f()
        n = sum(prims(x) for l in ls for x in l["shapes"])
        print(f.__name__, n, "primitives"); assert n <= 100
        (ROOT / f.__name__ / "candidates" / "c03.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
