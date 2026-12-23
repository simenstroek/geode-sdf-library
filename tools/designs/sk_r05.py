"""Form-rule rework of batch 05 (sk_05.py): moulded soft-faceted bodies and pods, wings faired into them, rolled lips,
stepped seams that outline real panels, no decals or colour-only plates. Round 2 (c04): crisper body facets, scoop intakes, recessed bolts, inset lamps. Writes c04. Run: python tools/designs/sk_r05.py [id ...]"""
import json, math, sys
from sk_12 import *          # sk_12 sets sys.path and re-exports batch 05's wing tools
from sk_05 import fairing, ROOT
from sk_r12 import soft, wedge, field
from scifi_kit import WHITE

def wing_lines(w, flap=(.08, .5), ail=(.54, .92), slat=(.1, .9), slat_f=.15, deep=.013):
    """Flap, aileron and slat gaps only (no plates)."""
    s = surfaces(w, flap, ail, slat, slat_f=slat_f)[0]
    for k in s: k["blend"] = deep-.002 if k["name"].startswith("slat") else deep
    return s

def panel_(w, n, a, b, deep=.011): return field(w, n, a, b) | {"blend": deep}

def body(name, c, nose, tail, hw, h, *a):
    """The moulded centre body: batch 05's six cuts, turned softly; widest at the nose, the underside nearly crisp."""
    return soft(fairing(name, c, nose, tail, hw, h, *a), face0=.025, face1=.022, face2=.022, face3=.033, face4=.008, face5=.022)

def step(n, y, z_hi, z_lo, nose=1):
    """Stepped frame line round a body: above height y at z_hi, below at z_lo, the corner turned with a radius."""
    return grp(n, [box("hi", [0, y+1, z_hi+nose], [3, 2, 2], DARK, round=.05), box("lo", [0, y-1, z_lo+nose], [3, 2, 2], DARK, round=.05, blend=.035)],
               mode="seam", blend=.012)

def cover(n, y, z, wd, ln):
    """Removable cover with a stepped tab, outlined in one seam."""
    return grp(n, [box("main", [0, y, z], [wd, .2, ln], DARK, round=.3),
                   box("tab", [0, y, z-ln*.55], [wd*.5, .2, ln*.45], DARK, round=.3, blend=.035)], mode="seam", blend=.011)

def nozzle_lip(n, at, w_, h, d, c, lip=.03):
    """Nozzle facing z with a thin lip: (lip to add, hole to cut)."""
    return (box(n+"_lip", at, [w_+2*lip, h+2*lip, d], c, round=.3, blend=.008),
            box(n+"_hole", at, [w_, h, d*2.6], DARK, mode="sub", round=.4, blend=.01))

def scoop(hw, y, wd, ht, zf, za, c):
    """Side intake: a wedge flush with the hull side x = hw at za, rising to a rounded rectangular mouth at zf, split off the hull."""
    x1 = hw+wd
    return grp("scoop", [
        box("stock", [(hw-.1+x1)/2, y, (zf+za)/2], [x1-hw+.1, ht, zf-za], c, round=.25),
        cut("ramp", plane([x1, 0, zf-.14], [x1, 1, zf-.14], [hw, 0, za], [1, 0, -1]), FLAT, c) | {"blend": .012},
        cut("back", plane([0, y+ht/2, zf-.14], [1, y+ht/2, zf-.14], [0, y, za], [0, 1, -1]), FLAT, c) | {"blend": .012},
        box("splitter", [hw+.014, y, zf], [.028, ht+.1, .34], DARK, mode="sub", round=.3),
        box("duct", [(hw+.05+x1-.022)/2, y, zf], [x1-hw-.072, ht-.044, .42], DARK, mode="sub", round=.4, blend=.006)],
        mirror="x", blend=.01)

def tip_pod(n, x, w_, h, z0, z1, c, nose, tail):
    return soft(pod(n, x, w_, h, z0, z1, c, nose, tail), face0=.02, face1=.018, face2=.022, face3=.02) | {"blend": .035}


def wing_swept_canted():
    w = Wing(2.05, .55, -.95, -.72, -1.3, .24, .085)
    c = math.radians(70)
    tip = Frame((2.0, .04, 0), (math.cos(c), math.sin(c), 0), (-math.sin(c), math.cos(c), 0))
    fin = Wing(.8, -.5, -1.42, -1.14, -1.54, .11, .05, tip, sym=True)
    rs = fin.flap("rudder", .12, .82, .68, HULL, depth=.011)[0]
    half = grp("Wings", [wedge(w, HULL_L), *wing_lines(w, slat=(.1, .9), slat_f=.17, deep=.016), panel_(w, "panel", .32, .76, .015),
                         tip_pod("rail", 2.03, .18, .16, -1.46, -.48, HULL, .3, .22),
                         grp("canted", [wedge(fin, HULL), rs, rudder_gap(fin, .16, .76, .68)], blend=.035)], mirror="x", blend=.05)
    spine = grp("spine", [box("block", [0, .33, -.3], [.36, .2, 1.2], HULL, round=.12),
                          cut("ramp", plane([0, .43, .02], [1, .43, .02], [0, .34, .32], [0, 1, 1]), FLAT, HULL) | {"blend": .018}], blend=.022)
    core = grp("Body", [body("core", HULL, 1.35, -1.12, .4, .36, .13), spine,
                        cover("nose_cover", .34, 1.0, .26, .26), step("nose_line", .17, .7, .58), step("aft_line", .17, -.5, -.66, -1)])
    nl, nh = nozzle_lip("nozzle", [.19, .16, -1.1], .19, .11, .14, HULL)
    openings = grp("Openings", [nl, nh], mirror="x")
    vent = box("vent_bay", [0, .44, -.55], [.24, .08, .4], DARK, mode="sub", round=.3, blend=.014)
    metal = [cyl("jet", [.19, .16, -1.06], .045, .07, STEEL, axis="z", mirror="x", round=.3),
             box("vent_slats", [0, .41, -.55], [.26, .02, .035], STEEL, round=.4, repeat=lin(1, 1, 4, 0, 0, .095)),
             box("intake_vane", [.489, .205, .47], [.11, .016, .05], STEEL, mirror="x", round=.4)]
    return ("Swept wing pair on a low fairing: the main lifting part of a fighter or shuttle. A moulded soft-faceted centre body "
            "with split-off scoop intakes and twin nozzles, a louvred vent and a nose cover; one wing per side faired into it, with slat, "
            "flap and aileron gaps and a stepped panel; canted tip fins with rudders on stout rails. Flat underside on y = 0 mounts "
            "on a hull; nose +z.",
            layers(Hull=[core, half, openings, scoop(.4, .205, .17, .17, .57, -.12, HULL), vent], Metal=metal,
                   Light=[box("nav", [2.03, .045, -.497], [.026, .02, .04], LIGHT, mirror="x", round=.4)]))


def tail_delta_fin():
    w = Wing(1.6, .75, -.95, -.72, -1.15, .2, .055)
    fin = Wing(1.35, .2, -.98, -.72, -1.22, .16, .06, Frame((0, .12, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .2, .84, .7, HULL, depth=.012)[0]
    planes = grp("Planes", [wedge(w, HULL), *wing_lines(w, (.14, .52), (.56, .9), (.18, .88)), panel_(w, "panel", .34, .74)],
                 mirror="x", blend=.045)
    saddle = grp("saddle", [box("block", [0, .28, -.28], [.28, .26, 1.4], HULL, round=.1),
                            cut("ramp", plane([0, .41, .1], [1, .41, .1], [0, .29, .42], [0, 1, 1]), FLAT, HULL) | {"blend": .018}], blend=.02)
    core = grp("Body", [body("core", HULL, 1.22, -1.05, .27, .3, .11, .08, .07), saddle,
                        step("nose_line", .15, .5, .4), step("aft_line", .15, -.52, -.68, -1)])
    fin_ = grp("Fin", [wedge(fin, HULL), rs, rudder_gap(fin, .24, .78, .7), panel_(fin, "fin_panel", .22, .66)], blend=.05)
    # raised stepped cover on the nose slope, ahead of the fin
    hatch = grp("spine_cover", [box("lid", [0, .205, .72], [.22, .034, .26], HULL, rotate=[15.1, 0, 0], round=.35),
                                box("tab", [0, .246, .57], [.12, .034, .12], HULL, rotate=[15.1, 0, 0], round=.35)], blend=.003)
    nozzle = [cyl("collar", [0, .17, -1.065], .17, .045, FRAME, axis="z", round=.2),
              cyl("ring", [0, .17, -1.12], .145, .11, FRAME, axis="z", round=.12),
              cyl("nozzle_bore", [0, .17, -1.18], .108, .22, DARK, axis="z", mode="sub", blend=.006)]
    metal = [cyl("jet", [0, .17, -1.07], .055, .1, STEEL, axis="z", round=.3),
             cyl("cover_bolts", [.075, .222, .72], .016, .02, STEEL, mirror="x", round=.3)]
    light = [box("tail_light", [0, .385, -.966], [.05, .03, .04], LIGHT, round=.4)]
    return ("Delta tail: a clipped delta tailplane with one tall swept centre fin, the rear control surface of a ship. Planes and fin "
            "faired into a moulded soft-faceted spine body with a rolled nozzle; slat, flap, aileron and rudder gaps, stepped panels, "
            "a raised stepped cover, an exhaust ring and a tail light. Flat underside on y = 0; nose +z.",
            layers(Hull=[core, hatch, planes, fin_, *nozzle], Metal=metal, Light=light))


def wing_tip_pod():
    w = Wing(2.0, .55, -.7, .1, -.8, .22, .1, Frame((.2, 0, 0)))
    wing = grp("wing", [wedge(w, HULL), *wing_lines(w, (.14, .5), (.53, .9), (.14, .9)), panel_(w, "panel", .3, .73),
                        step_line(w, "tip_joint", 1.87, 1.83, -.3)], blend=.055)
    soft_cut = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"blend": b}
    root = grp("Body", [box("stock", [.19, .18, 0], [.38, .36, 1.92], HULL),
                        soft_cut("shoulder", plane([.38, .24, 0], [.26, .36, 0], [.38, .24, 1], [1, 1, 0]), .022),
                        soft_cut("nose_side", plane([.38, 0, .5], [.38, 1, .5], [.14, 0, .96], [1, 0, 1]), .024),
                        soft_cut("nose", plane([0, .1, .96], [1, .1, .96], [0, .36, .35], [0, 1, 1]), .033),
                        soft_cut("tail", plane([0, .36, -.55], [1, .36, -.55], [0, .24, -.96], [0, 1, -1]), .022),
                        step("fore_line", .2, .34, .22), step("aft_line", .2, -.52, -.66, -1)])
    rail = tip_pod("rail", 2.3, .28, .26, -1.08, .46, HULL, .5, .34)
    fin = Wing(.95, .15, -.8, -.5, -1.0, .14, .06, Frame((.17, .3, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .16, .84, .7, HULL, depth=.011)[0]
    fin_ = grp("Fin", [wedge(fin, HULL), rs, rudder_gap(fin, .2, .78, .7), panel_(fin, "fin_panel", .24, .66)], blend=.05)
    nl, nh = nozzle_lip("nozzle", [.17, .15, -.95], .18, .11, .12, HULL)
    # flush sensor window in a stepped pocket on the nose slope (slope 23.1 degrees)
    at = lambda z, d: [.17, round(.36-(z-.35)*.4262+d*.92, 4), round(z+d*.392, 4)]
    pane = [box("pocket", at(.66, 0), [.16, .05, .22], DARK, rotate=[23.1, 0, 0], mode="sub", round=.3, blend=.008),
            box("pocket_tab", at(.53, 0), [.08, .05, .1], DARK, rotate=[23.1, 0, 0], mode="sub", round=.3, blend=.008)]
    glass = box("window", at(.66, -.022), [.12, .02, .17], GLASS, rotate=[23.1, 0, 0], round=.3)
    cuts = [box("rail_window", [2.44, .12, -.32], [.09, .11, .5], DARK, mode="sub", round=.4, blend=.018),
            cyl("muzzle_lip", [2.3, .13, .43], .075, .1, HULL, axis="z", round=.4, blend=.015),
            cyl("muzzle", [2.3, .13, .47], .048, .24, DARK, axis="z", mode="sub", blend=.012)]
    metal = [cyl("jet", [.17, .15, -.9], .045, .07, STEEL, axis="z", round=.3), cyl("barrel", [2.3, .13, .4], .026, .2, STEEL, axis="z", round=.2),
             box("conduit", [2.4, .12, -.32], [.035, .035, .5], STEEL, round=.6)]
    light = [box("nav", [2.3, .251, -.6], [.04, .02, .07], LIGHT, round=.4)]
    ls = layers(Hull=[root, wing, fin_, rail, nl, nh, *pane, *cuts], Metal=metal, Light=light) + [L("Glass", [glass], .15, .2)]
    return ("Wing with a root fin and a tip pod: a one-sided wing that carries a weapon or sensor pod at its tip. The flat root face "
            "on x = 0 bolts to a hull side (mirror it for the other side). Wing, fin and pod moulded into one shell with slat, flap, "
            "aileron and rudder gaps, stepped panels, a flush nose sensor window, a nozzle and muzzle. Nose +z, underside flat on y = 0.", ls)


def wing_straight_body():
    w = Wing(2.0, .6, -.5, .05, -.62, .26, .09, Frame((.2, 0, 0)))
    pfin = Wing(.3, -.3, -.78, -.56, -.8, .07, .035, Frame((2.3, .17, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    half = grp("Wings", [wedge(w, WHITE), *wing_lines(w, (.14, .5), (.53, .86), (.14, .86), deep=.016), panel_(w, "panel", .3, .72, .015),
                         tip_pod("tip_pod", 2.27, .26, .2, -.82, .3, WHITE, .36, .26), wedge(pfin, WHITE) | {"blend": .025}],
               mirror="x", blend=.055)
    spine = grp("spine", [box("block", [0, .53, -.22], [.3, .24, 1.3], HULL, round=.12),
                          cut("ramp", plane([0, .65, .12], [1, .65, .12], [0, .5, .5], [0, 1, 1]), FLAT, HULL) | {"blend": .025},
                          cut("shoulder", plane([.15, .59, 0], [.09, .65, 0], [.15, .59, 1], [1, 1, 0]), FLAT, HULL) | {"mirror": "x", "blend": .014},
                          cut("aft", plane([0, .65, -.62], [1, .65, -.62], [0, .5, -.87], [0, 1, -1]), FLAT, HULL) | {"blend": .02}], blend=.022)
    core = grp("Body", [body("core", HULL, 1.25, -1.0, .42, .53, .18, .2, .14), spine,
                        cover("nose_cover", .5, .78, .34, .3), step("nose_line", .24, .58, .44), step("aft_line", .24, -.42, -.6, -1)])
    nl, nh = nozzle_lip("nozzle", [.2, .2, -.98], .2, .15, .16, HULL)
    openings = grp("Openings", [nl, nh], mirror="x")
    recess = box("spine_recess", [0, .66, -.18], [.18, .07, .4], DARK, mode="sub", round=.35, blend=.016)
    metal = [cyl("jet", [.2, .2, -.93], .06, .09, STEEL, axis="z", mirror="x", round=.3),
             box("intake_vanes", [.51, .29, .37], [.12, .016, .05], STEEL, mirror="x", round=.4),
             box("spine_latches", [0, .632, -.18], [.07, .03, .05], STEEL, round=.3, repeat=lin(1, 1, 2, 0, 0, .2))]
    light = [box("nav", [2.27, .05, .282], [.028, .026, .04], LIGHT, mirror="x", round=.4),
             box("beacon", [0, .645, -.55], [.05, .022, .06], LIGHT, round=.4)]
    return ("Straight tapered wing pair on a tall centre body: the wing module of a transport or drone. A moulded soft-faceted body "
            "with raised spine, split-off side scoops and twin nozzles; white wings faired into it with slat, flap and aileron gaps "
            "and stepped panels, tip pods with small fins and lamps. Flat underside on y = 0 mounts on a hull; nose +z.",
            layers(Hull=[core, half, openings, scoop(.42, .29, .18, .18, .47, -.25, HULL), recess], Metal=metal, Light=light))


def tail_l():
    w = Wing(1.9, .2, -.75, -.22, -.82, .17, .08, Frame((.14, 0, 0)))
    soft_cut = lambda n, pl, b: cut(n, pl, FLAT, HULL) | {"blend": b}
    root = grp("Body", [box("stock", [.04, .15, .035], [.44, .3, 1.97], HULL),
                        soft_cut("side", plane([.26, .2, 0], [.16, .3, 0], [.26, .2, 1], [1, 1, 0]), .02),
                        soft_cut("back_side", plane([-.18, .2, 0], [-.08, .3, 0], [-.18, .2, 1], [-1, 1, 0]), .02),
                        soft_cut("nose_r", plane([.26, 0, .45], [.26, 1, .45], [.06, 0, 1.02], [1, 0, 1]), .022),
                        soft_cut("nose_l", plane([-.18, 0, .5], [-.18, 1, .5], [-.04, 0, 1.02], [-1, 0, 1]), .022),
                        soft_cut("nose", plane([0, .09, 1.02], [1, .09, 1.02], [0, .3, .4], [0, 1, 1]), .028),
                        box("upper_step", [.02, .3, -.3], [.24, .08, 1.0], HULL, round=.15, blend=.012),
                        cover("nose_cover", .27, .5, .2, .24), step("root_line", .17, .3, .16), step("root_line_aft", .17, -.55, -.7, -1),
                        grp("flange", [box("plate", [0, 0, 0], [.62, .06, 1.34], HULL_D),
                                       box("bevel_x", [.31, .03, 0], [.034, .034, 2], HULL_D, rotate=[0, 0, 45], mode="sub", mirror="x"),
                                       box("bevel_z", [0, .03, .67], [2, .034, .034], HULL_D, rotate=[45, 0, 0], mode="sub", mirror="z"),
                                       box("corner", [.31, 0, .67], [.09, 1, .09], HULL_D, rotate=[0, 45, 0], mode="sub", mirror="xz"),
                                       cyl("recess", [-.262, .03, 0], .038, .036, DARK, mode="sub", repeat=lin(1, 1, 5, 0, 0, .3))],
                            at=[.04, .03, -.14])])
    wing = grp("wing", [wedge(w, WHITE), *wing_lines(w, (.14, .52), (.55, .9), (.16, .9)), panel_(w, "panel", .32, .74)], blend=.05)
    rail = tip_pod("tip_pod", 2.09, .22, .2, -.98, .14, WHITE, .34, .24)
    fin = Wing(1.4, .3, -.82, -.55, -1.08, .18, .08, Frame((0, .26, 0), (0, 1, 0), (1, 0, 0)), sym=True)
    rs = fin.flap("rudder", .2, .84, .68, HULL, depth=.012)[0]
    fin_ = grp("Fin", [wedge(fin, WHITE), rs, rudder_gap(fin, .24, .78, .68), panel_(fin, "fin_panel", .2, .62),
                       step_line(fin, "cap_joint", 1.26, 1.2, -.6)], blend=.055)
    nl, nh = nozzle_lip("nozzle", [.02, .14, -.94], .2, .11, .12, HULL)
    bolts = cyl("mount_bolts", [-.222, .048, -.14], .022, .02, STEEL, round=.3, repeat=lin(1, 1, 5, 0, 0, .3))
    metal = [bolts, cyl("jet", [.02, .14, -.89], .045, .07, STEEL, axis="z", round=.3)]
    light = [box("nav", [2.09, .045, .122], [.028, .024, .04], LIGHT, round=.4)]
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
        print(f.__name__, n, "primitives"); assert n <= {"tail_delta_fin": 60, "tail_l": 62, "wing_tip_pod": 66}.get(f.__name__, 68)
        (ROOT / f.__name__ / "candidates" / "c04.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
