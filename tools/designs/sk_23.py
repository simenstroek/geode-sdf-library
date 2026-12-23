"""Batch 23, scifi_kitbash landing gear and trims. Usage: python tools/designs/sk_23.py [type ...]  (writes the next candidate of each).

SKIRT END SECTION (skirt_plain, skirt_plated, skirt_slotted; join end to end in any order), y up, z out from the wall:
  top flange z 0..0.05, y 0.06..0.20; 45 degree slope from (z .05, y .06) to (z .18, y -.07); front lip z .14..0.18 down to y -.20.
  Body HULL, ends flat at x = +-0.5, a bolt at x = +-0.465 on the flange and on the front face."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp, lin, L
from scifi_kit import *
from sk_16 import clean

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"


def cut(n, at, size, c=DARK, **k): return box(n, at, size, c, mode="sub", **k)
def rod(n, a, b, r, c): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": .1, "blend": 0}


# ---- skirts ----
def slope(n, kids, **k):
    """Frame lying on the 45 degree face: local z out of it, local y up the slope (face is +-0.092 high)."""
    return grp(n, [grp(n + "_t", kids, at=(0, -.005, .115), rotate=[-45, 0, 0])], **k)


def section(*extra):
    """One pressed sheet: folds are blended (the section is constant in x, so the ends still match); ends and back face clipped flat."""
    s = .3 * .5**.5
    return grp("skirt", [box("body", [0, -.07, .09], [1.02, .26, .18], HULL),
                         cut("slope", [0, -.005 + s/2, .115 + s/2], [1.02, .3, .3], HULL, rotate=[45, 0, 0], blend=.022),
                         box("flange", [0, .12, .025], [1.02, .16, .05], HULL, blend=.014),
                         cut("top_bevel", [0, .2, .05], [1.02, .022, .022], HULL, rotate=[45, 0, 0], blend=.003),
                         cut("under", [0, -.19, .06], [1.02, .1, .16], HULL, blend=.006),
                         *extra,
                         box("ends", [0, 0, .2], [1.0, .6, .4], HULL, mode="intersect")])


def lines(*kids, depth=.007): return grp("lines", list(kids), mode="seam", blend=depth)


def skirt(about, extra=(), metal=(), more=()):
    ends = [bolt("end_top", [.465, .13, .05], r=.012, mirror="x"), bolt("end_low", [.465, -.135, .18], r=.012, mirror="x")]
    return about, [L("Hull", [section(*extra)]), L("Metal", ends + list(metal), .4, 1), *more]


def skirt_plain():
    panel = slope("swage", [box("swage", [0, 0, -.006], [.34, .09, .03], HULL, round=.1)], blend=.014)
    joint = lines(box("upper", [0, .05, 0], [.48, .4, .5], DARK), box("lower", [0, -.175, 0], [.64, .14, .5], DARK, blend=.025))
    return skirt("Folded skirt: one pressed sheet with rounded folds and a swaged stiffener on the slope; one stepped joint line, bolted "
                 "top flange. Back flat on z = 0; 1.00 m long, shares its end section with the other skirts.",
                 [panel, joint],
                 [bolt("top", [.17, .13, .05], r=.012, mirror="x"), bolt("top_mid", [0, .13, .05], r=.012),
                  bolt("low", [.2, -.155, .18], r=.012, mirror="x")])


def skirt_plated():
    five = lin(nx=5, sx=.19)
    pockets = [grp("slope_pockets", [slope("p", [cut("pocket", [0, -.004, .004], [.155, .15, .032], HULL, round=.1)])], mode="sub", blend=.003, repeat=five),
               cut("front_pocket", [0, -.135, .18], [.155, .09, .03], HULL, round=.1, blend=.003, repeat=five),
               grp("plates", [slope("pl", [box("plate", [0, -.004, -.016], [.11, .105, .022], HULL, round=.2)])], blend=.001, repeat=five),
               grp("front_plates", [box("front_plate", [0, -.135, .162], [.11, .052, .022], HULL, round=.2)], blend=.001, repeat=five),
               lines(box("bay", [0, .18, 0], [.19, .14, .5], DARK, repeat=lin(nx=2, sx=.38)),
                     box("bay_neck", [0, .1, 0], [.13, .06, .5], DARK, blend=.02, repeat=lin(nx=2, sx=.38)), depth=.006)]
    return skirt("Plated skirt: one pressed sheet with the folded skirt section, five rounded recesses with raised centres on slope and lip, "
                 "ribs between them. Back flat on z = 0; 1.00 m long, shares its end section with the other skirts.",
                 pockets, [bolt("top", [0, .13, .05], r=.012, repeat=five)])


def skirt_slotted():
    boss = [box("vent_boss", [.25, .128, .045], [.25, .09, .032], HULL, round=.25, blend=.005, mirror="x"),
            cut("vent_slot", [.25, .128, .07], [.19, .034, .08], HULL, round=.45, blend=.002, mirror="x"),
            cut("flap_seat", [.25, -.135, .18], [.25, .11, .016], HULL, blend=.002, mirror="x"),
            lines(box("centre", [0, .06, 0], [.2, .38, .5], DARK), box("waist", [0, -.175, 0], [.09, .14, .5], DARK, blend=.025))]
    flap = grp("flap", [box("leaf", [.25, -.135, .178], [.22, .092, .02], HULL_L, round=.25),
                        cut("slot", [.25, -.152, .18], [.15, .026, .1], HULL_L, round=.45, blend=.002),
                        cyl("knuckle", [.25, -.089, .185], .016, .13, HULL_L, axis="x", round=.2, blend=.004)], mirror="x")
    return skirt("Skirt with service slots: one pressed sheet with the folded skirt section and two bossed vent slots in the top flange; "
                 "two hinged slotted flaps sit in seats on the lip. Back flat on z = 0; 1.00 m long, shares its end section with the other skirts.",
                 boss,
                 [grp("hinges", [cyl("pin", [.25, -.089, .185], .008, .15, STEEL, axis="x"),
                                 bolt("latch", [.25, -.12, .188], r=.011)], mirror="x"),
                  bolt("top", [.07, .13, .05], r=.012, mirror="x"), bolt("low", [.07, -.155, .18], r=.012, mirror="x")],
                 [L("Frame", [flap], .5, .8)])


# ---- rail ----
def rail_accessory():
    def tooth(n, w, y, h, **k):
        return grp(n, [grp("one", [box("block", [0, 0, .047], [w, h, .094], HULL, round=.03),
                                   cut("chamfer_x", [w/2, h/2, .05], [.035, .035, .2], HULL, rotate=[0, 0, 45], blend=.0015),
                                   cut("chamfer_x2", [-w/2, h/2, .05], [.035, .035, .2], HULL, rotate=[0, 0, 45], blend=.0015),
                                   cut("chamfer_z", [0, h/2, .094], [w + .1, .035, .035], HULL, rotate=[45, 0, 0], blend=.0015)], at=(0, y, 0))], blend=.003, **k)
    body = [box("channel", [0, 0, .0375], [1.02, .17, .075], HULL),
            cut("groove", [0, 0, .075], [1.02, .066, .08], HULL, blend=.003),
            cut("lip_top", [0, .085, .075], [1.02, .026, .026], HULL, rotate=[45, 0, 0], blend=.0015),
            cut("lip_low", [0, -.085, .075], [1.02, .026, .026], HULL, rotate=[45, 0, 0], blend=.0015),
            grp("posts", [box("post", [x, 0, .048], [.064, .2, .096], HULL, round=.08) for x in (.125, .375)], mirror="x", blend=.003),
            tooth("cap", .064, .11, .05, repeat=lin(nx=4, sx=.25)), tooth("block", .13, .105, .045, repeat=lin(nx=3, sx=.25)),
            grp("foot", [box("foot", [0, -.108, .032], [.1, .045, .064], HULL, round=.1),
                         cut("foot_ch", [0, -.13, .064], [.2, .034, .034], HULL, rotate=[45, 0, 0], blend=.0015)], blend=.003, repeat=lin(nx=3, sx=.25)),
            box("ends", [0, 0, .2], [1.0, .6, .4], HULL, mode="intersect")]
    return ("Castellated accessory rail: machined from one bar, a channel with four clamp posts, chamfered teeth above and feet below, "
            "screwed down through the channel floor; anything clips between the teeth. Back flat on z = 0; 1.00 m long, tiles end to end.",
            [L("Hull", [grp("rail", body)]),
             L("Metal", [bolt("screw", [0, 0, .035], r=.018, repeat=lin(nx=3, sx=.25)),
                         bolt("post_screw", [0, .065, .096], r=.012, repeat=lin(nx=4, sx=.25)),
                         bolt("post_screw_low", [0, -.065, .096], r=.012, repeat=lin(nx=4, sx=.25))], .4, 1)])


# ---- leading edge cover ----
def cover_leading_edge():
    shell = grp("shell", [cyl("nose", [0, 0, -.04], .2, 1.02, HULL, axis="x"),
                          box("lips", [0, .2, .011], [1.02, .05, .022], HULL, blend=.01, mirror="y"),
                          grp("seats", [cyl("seat", [.27, 0, -.04], .25, .14, HULL, axis="x"),
                                        cyl("core", [.27, 0, -.04], .191, .2, HULL, axis="x", mode="sub"),
                                        box("keep", [.27, .16, .15], [.2, .21, .3], HULL, mode="intersect")], mode="sub", blend=.004, mirror="xy"),
                          lines(box("strip", [0, 0, .1], [1.02, .09, .4], DARK), box("centre", [0, 0, .1], [.24, .17, .4], DARK, blend=.035), depth=.007),
                          box("clip_body", [0, 0, .2], [1.0, .6, .4], HULL, mode="intersect")])
    tab = grp("tab", [cyl("strap", [.27, 0, -.04], .212, .1, HULL_L, axis="x", round=.15),
                      box("keep", [.27, .16, .15], [.14, .2, .3], HULL_L, mode="intersect", blend=.004),
                      cut("window", [.27, .105, .17], [.045, .03, .12], HULL_L, round=.45, blend=.002),
                      cyl("knuckle", [.27, .063, .15], .019, .12, HULL_L, axis="x", round=.2, blend=.004)], mirror="xy")
    screws = [grp(n, [grp("t", [bolt("s", [0, 0, .21], r=.014)], at=(0, 0, -.04), rotate=[a, 0, 0])], at=(x, 0, 0))
              for n, x, a in (("s1", .27, -42), ("s2", -.27, -42), ("s3", .27, 42), ("s4", -.27, 42))]
    return ("Leading-edge cover: a moulded rounded nose fairing for the front edge of a wing or hull, with a stepped parting line along the "
            "nose and four hinged clip tabs in seats; lips top and bottom on the mounting face. Back flat on z = 0; 1.00 m long, tiles end to end.",
            [L("Hull", [shell]), L("Frame", [tab], .5, .8),
             L("Metal", screws + [grp("pins", [cyl("pin", [.27, .063, .15], .009, .14, STEEL, axis="x")], mirror="xy"),
                                  bolt("lip", [.44, .2, .022], r=.01, mirror="xy"), bolt("lip_mid", [.09, .2, .022], r=.01, mirror="xy"),
                                  bolt("centre", [0, 0, .158], r=.022)], .4, 1)])


# ---- landing ----
def caster_wheel():
    y, z = .14, -.05      # axle
    tyre = grp("tyre", [cyl("tread", [0, y, z], .14, .11, RUBBER, axis="x", round=.45), cyl("bore", [0, y, z], .092, .3, RUBBER, axis="x", mode="sub", blend=.004),
                        seam("grooves", [0, y, z], [.04, .5, .5], depth=.007)])
    rim = grp("rim", [cyl("disc", [0, y, z], .095, .088, HULL, axis="x", round=.15),
                      cyl("dish", [.052, y, z], .075, .034, HULL, axis="x", mode="sub", blend=.004), cyl("dish2", [-.052, y, z], .075, .034, HULL, axis="x", mode="sub", blend=.004),
                      cyl("hub", [0, y, z], .033, .1, HULL, axis="x", round=.15, blend=.006),
                      grp("holes", [cyl("hole", [0, 0, 0], .017, .3, HULL, axis="x")], at=(0, y, z), mode="sub", blend=.002,
                          repeat={"radial": 6, "radius": .054, "axis": "x"})])
    fork = grp("fork", [box("crown", [0, .386, 0], [.19, .042, .15], HULL, round=.3),
                        cyl("neck", [0, .405, 0], .082, .02, HULL, round=.2, blend=.005),
                        grp("cheek", [box("arm", [.081, .262, -.024], [.027, .25, .08], HULL, rotate=[11.8, 0, 0], round=.3),
                                      cyl("boss", [.081, y, z], .048, .028, HULL, axis="x", round=.2, blend=.006)], mirror="x", blend=.012)])
    top = grp("plate", [box("slab", [0, .485, 0], [.28, .03, .28], HULL_L, round=.15),
                        box("clip", [.14, .485, .14], [.07, .2, .07], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="xz", blend=.005),
                        cyl("boss", [0, .47, 0], .105, .018, HULL_L, round=.2, blend=.006),
                        cyl("hole", [.095, .485, .095], .022, .1, HULL_L, mode="sub", mirror="xz", blend=.001),
                        cyl("dimple", [0, .505, 0], .075, .016, HULL_L, mode="sub", blend=.002)])
    return ("Swivel caster: one-piece top plate with four fixing holes, ball race, one-piece pressed fork with trailing axle, rubber tyre on a "
            "holed cast rim, toe brake lever. Stands on y = 0; the plate on top bolts under the vehicle.",
            [L("Hull", [top, fork, rim]),
             L("Frame", [cyl("race_low", [0, .421, 0], .098, .026, FRAME, round=.3), cyl("balls", [0, .44, 0], .08, .022, DARK),
                         cyl("race_top", [0, .456, 0], .098, .016, FRAME, round=.3)], .5, .8),
             L("Metal", [cyl("axle", [0, y, z], .014, .23, STEEL, axis="x", round=.15),
                         cyl("nut", [.103, y, z], .026, .022, STEEL, axis="x", round=.25, mirror="x"),
                         cyl("kingpin", [0, .498, 0], .03, .016, STEEL, round=.4)], .4, 1),
             L("Rubber", [tyre], .9),
             L("Accent", [grp("brake", [box("lever", [0, .378, -.105], [.05, .016, .08], ACCENT, rotate=[-14, 0, 0], round=.3),
                                        box("pedal", [0, .368, -.145], [.1, .024, .045], ACCENT, rotate=[-14, 0, 0], round=.35, blend=.004)])], .6)])


def outrigger_pair():
    X = .64
    block = grp("block", [box("core", [0, .66, 0], [.3, .52, .16], HULL, round=.1),
                          box("clip", [.15, .92, 0], [.09, .09, .4], HULL, mode="sub", rotate=[0, 0, 45], mirror="x", blend=.02),
                          box("clip_low", [.15, .40, 0], [.09, .09, .4], HULL, mode="sub", rotate=[0, 0, 45], mirror="x", blend=.02),
                          box("face", [0, .66, .072], [.17, .42, .04], HULL, round=.2, mirror="z", blend=.008),
                          box("mount", [0, .935, 0], [.32, .04, .24], HULL, round=.2, blend=.02),
                          lines(box("waist", [.2, .66, 0], [.24, .1, .6], DARK), box("step", [.2, .63, 0], [.3, .1, .6], DARK, blend=.02),
                                depth=.007) | {"mirror": "x"}])

    def link(y):
        one = grp("bar_eyes", [box("bar", [0, 0, .098], [.44, .058, .03], HULL_L, round=.25),
                               cyl("eye_in", [-.22, 0, .098], .045, .036, HULL_L, axis="z", round=.2, blend=.006),
                               cyl("eye_out", [.22, 0, .098], .045, .036, HULL_L, axis="z", round=.2, blend=.006),
                               cut("slot", [0, 0, .118], [.24, .02, .02], HULL_L, round=.45, blend=.002)], mirror="z")
        pins = [cyl("pin_in", [-.22, 0, 0], .022, .25, STEEL, axis="z", round=.25), cyl("pin_out", [.22, 0, 0], .022, .25, STEEL, axis="z", round=.25)]
        return (grp("links", [grp("pair", [one], at=(.325, y, 0), rotate=[0, 0, -11])], mirror="x"),
                grp("pins", [grp("pair", pins, at=(.325, y, 0), rotate=[0, 0, -11])], mirror="x"))
    (l1, p1), (l2, p2) = link(.635), link(.475)
    jack = grp("jack", [cyl("sleeve", [X, .555, 0], .078, .52, HULL),
                        cyl("collar_low", [X, .32, 0], .095, .07, HULL, round=.25, blend=.004),
                        cyl("collar_top", [X, .80, 0], .095, .07, HULL, round=.25, blend=.004),
                        cyl("cap", [X, .85, 0], .062, .07, HULL, round=.6, blend=.004),
                        box("lug_hi", [.565, .595, 0], [.09, .085, .13], HULL, round=.25, blend=.012),
                        box("lug_lo", [.565, .435, 0], [.09, .085, .13], HULL, round=.25, blend=.012),
                        cyl("hex", [X, .895, 0], .03, .04, HULL, round=.2, blend=.002)], mirror="x")
    screw = grp("screw", [cyl("rod", [X, .19, 0], .042, .24, STEEL), cyl("thread", [X, .185, 0], .051, .014, STEEL, round=.4, blend=.002, repeat=lin(ny=5, sy=.033))], mirror="x")
    foot = grp("foot", [box("pad", [X, .022, 0], [.22, .044, .22], HULL_L, round=.2),
                        box("clip", [X + .11, .022, .11], [.06, .2, .06], HULL_L, mode="sub", rotate=[0, 45, 0], blend=.003),
                        cyl("socket", [X, .062, 0], .062, .05, HULL_L, round=.4, blend=.008),
                        cyl("hole", [X + .07, .044, .07], .016, .05, HULL_L, mode="sub", blend=.004)], mirror="x")
    screws = [bolt("face", [.05, .82, .092], r=.018, mirror="x"), bolt("face2", [.05, .50, .092], r=.018, mirror="x"),
              cyl("top_bolt", [.11, .958, .07], .022, .025, STEEL, mirror="xz", round=.3)]
    return ("Outrigger pair: cast centre block with its top mount, two parallel forged link arms per side carrying screw jacks whose sleeves, "
            "collars and lugs are one casting, ball-socket foot plates. Stands on y = 0; bolts up under a chassis by the top plate.",
            [L("Hull", [block, jack, foot]), L("Frame", [l1, l2], .5, .8), L("Metal", [screw, p1, p2] + screws, .4, 1)])


def tripod_mount():
    A, B = (.235, .60, 0), (.69, .095, 0)
    at = lambda t: [A[i] + (B[i] - A[i])*t for i in range(3)]
    brace_in, brace_out = (.21, .30, 0), at(.57)
    def legs(n, kids, **k): return grp(n, [grp("one", kids, rotate=[0, -45, 0])], mirror="xz", **k)
    def fused(r, d): d["blend"] = r; return d
    pillar = grp("pillar", [box("core", [0, .50, 0], [.32, .52, .32], HULL, round=.1),
                            box("panel_z", [0, .50, .165], [.17, .37, .05], HULL, mode="sub", mirror="z", blend=.007, round=.15),
                            box("panel_x", [.165, .50, 0], [.05, .37, .17], HULL, mode="sub", mirror="x", blend=.007, round=.15),
                            box("rib_z", [0, .44, .135], [.2, .06, .035], HULL, mirror="z", blend=.006),
                            box("rib_x", [.135, .44, 0], [.035, .06, .2], HULL, mirror="x", blend=.006),
                            box("cap", [0, .785, 0], [.37, .06, .37], HULL, round=.2, blend=.01),
                            box("foot_band", [0, .25, 0], [.35, .05, .35], HULL, round=.2, blend=.007),
                            legs("lugs", [box("lug_top", [.215, .60, 0], [.09, .1, .075], HULL, round=.3),
                                          box("lug_low", [.215, .30, 0], [.07, .07, .06], HULL, round=.3)], blend=.01)])
    leg = legs("leg", [rod("sleeve", A, at(.62), .048, HULL_L), fused(.004, rod("gland", at(.56), at(.66), .059, HULL_L)),
                       cyl("hub_top", A, .052, .11, HULL_L, axis="z", round=.25, blend=.007),
                       fused(.006, rod("boss", at(.54), at(.6), .052, HULL_L)), cyl("brace_b", brace_out, .034, .11, HULL_L, axis="z", round=.25, blend=.008)])
    pistons = legs("piston", [rod("rod", at(.6), B, .03, STEEL), fused(.004, cyl("hub_foot", B, .038, .09, STEEL, axis="z", round=.25)),
                              cyl("pin_top", A, .02, .135, STEEL, axis="z", round=.3), cyl("pin_foot", B, .018, .125, STEEL, axis="z", round=.3),
                              rod("brace", brace_in, brace_out, .024, STEEL), cyl("brace_a", brace_in, .032, .085, STEEL, axis="z", round=.25, blend=.004)])
    feet = legs("feet", [grp("foot", [box("pad", [.70, .02, 0], [.17, .04, .16], HULL, round=.25),
                                      box("ear", [.69, .07, .056], [.07, .085, .022], HULL, round=.35, mirror="z", blend=.008)]),
                         cyl("screw", [.755, .045, .055], .014, .014, STEEL, mirror="z", round=.3)])
    return ("Four-leg mount: a cast square pillar with rounded recessed faces and lugs, on four telescoping legs (welded outer tube, sliding "
            "rod) braced back to the pillar, on pinned one-piece foot plates. Stands on y = 0; equipment bolts to the top cap.",
            [L("Hull", [pillar, feet]), L("Frame", [leg], .5, .8),
             L("Metal", [pistons, cyl("top_bolt", [.13, .818, .13], .022, .02, STEEL, mirror="xz", round=.3)], .4, 1)])


if __name__ == "__main__":
    types = {f.__name__: f for f in (caster_wheel, outrigger_pair, tripod_mount, skirt_plain, skirt_plated, skirt_slotted, rail_accessory, cover_leading_edge)}
    for t in sys.argv[1:] or types:
        d = DIR / ("landing" if t in ("caster_wheel", "outrigger_pair", "tripod_mount") else "trims") / t
        num = max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / "candidates" / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
