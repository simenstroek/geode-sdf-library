"""Form-rule rework of batch 20 (sk_20.py): pressed/cast one-piece frames and housings, rounded openings, rolled rims,
real covers only, no colour plates. Writes the next candidate. Run: python tools/designs/sk_r20.py [id ...]"""
import json, math, sys
from sk_20 import *          # sk_20 sets sys.path


def rr(n, w, h, z0, z1, r, c, at=(0, 0), **k):
    """Rounded rectangle w x h (corner radius r) running z0..z1."""
    z, d = (z0+z1)/2, z1-z0
    return grp(n, [box("wide", [0, 0, z], [w, h-2*r, d], c), box("tall", [0, 0, z], [w-2*r, h, d], c),
                   cyl("corner", [w/2-r, h/2-r, z], r, d, c, axis="z", mirror="xy")], at=[at[0], at[1], 0], **k)


def oct_(n, w, h, z0, z1, ch, c, soften=0, at=(0, 0), **k):
    """Clipped-corner block; `soften` rounds the turns between its faces."""
    return grp(n, [box("block", [0, 0, (z0+z1)/2], [w, h, z1-z0], c),
                   box("clip", [w/2, h/2, (z0+z1)/2], [ch*2**.5, ch*2**.5, 3], c, rotate=[0, 0, 45], mode="sub", blend=soften, mirror="xy")],
               at=[at[0], at[1], 0], **k)


def cowl_opening():
    d = json.loads((PARTS_DIR/"cowl_opening/spec.json").read_text())
    old = {s["name"]: s for l in d["layers"] for s in l["shapes"]}
    cuts = {k["name"]: k for k in old["hood"]["children"]}
    cast = grp("casting", [
        oct_("body", 1.2, .52, .03, .39, .17, HULL, .03),
        cuts["brow"] | {"blend": .025}, cuts["chin"] | {"blend": .025}, cuts["plan"] | {"blend": .025},
        clip_plate("flange", 1.3, .6, .05, .1, HULL, bevel=.012, blend=.016),
        oct_("lip", 1.09, .39, .355, .42, .135, HULL_L, .02, at=(0, -.01), blend=.016),
        oct_("mouth", .98, .28, .07, .7, .095, DARK, .025, at=(0, -.01), mode="sub", blend=.014),
        grp("cover_line", [box("cover", [0, .26, .145], [.62, .07, .15], DARK, round=.15),
                           box("tab", [0, .26, .08], [.24, .07, .07], DARK, round=.2, blend=.025)], mode="seam", blend=.007)])
    return (d["about"].split(":")[0] + ": a one-piece cast hood and flange with soft facets, a rolled lip round one long rounded "
            "octagonal slot, three crisp blades and two splitters, a latched top cover. 1.3 x 0.6 m, back flat on z = 0, facing +z.",
            layers(Hull=[cast, old["blades"], old["struts"]], Metal=[old["corner"], old["latches"]]))


def grille_mesh():
    T = .1
    frame = grp("pressing", [
        clip_plate("slab", .97, .74, T, .05, HULL_L, bevel=.018),
        rr("step", .865, .625, T-.014, .3, .065, HULL_L, mode="sub", blend=.006),
        rr("well", .83, .59, .015, .3, .05, DARK, mode="sub", blend=.014),
        box("mid_rail", [0, 0, .075], [.86, .085, .05], HULL_L, round=.08, blend=.014),
        box("posts", [.11, 0, .113], [.032, .045, .04], HULL_L, mirror="x", round=.15, blend=.007)])
    mesh = grp("mesh", [box("sheet", [0, 0, .06], [.85, .61, .034], HULL_D),
                        box("ribs", [0, 0, .075], [.016, .59, .016], HULL_D, repeat=lin(5, sx=.137), blend=.006),
                        grp("slot", [capsule("s", .03, .11, -.1, .2, DARK, rotate=[0, 0, 90])], mode="sub", blend=.004,
                            repeat=lin(6, 12, 1, .137, .047))])
    handle = cyl("handle", [0, 0, .136], .016, .27, ACCENT, axis="x", round=.4)
    locks = grp("locks", [cyl("disc", [.447, .332, T+.005], .022, .016, STEEL, axis="z", round=.2),
                          box("key_slot", [.447, .332, T+.013], [.036, .009, .012], DARK, mode="sub", rotate=[0, 0, 45])], mirror="xy")
    return ("Removable filter grille: a one-piece pressed frame with a stepped rounded opening and filleted mid rail, holding a ribbed "
            "slotted sheet over a dark cavity, a pull handle and four quarter-turn locks. 0.97 x 0.74 m, back flat on z = 0, facing +z.",
            layers(Hull=[frame, mesh], Metal=[locks], Accent=[handle]))


def grille_perforated():
    T = .09
    holes = lambda n, x, ny: grp(n, [cyl("hole", [0, 0, .12], .024, .21, DARK, axis="z")], at=[x, 0, 0], mode="sub", blend=.006,
                                 mirror="x", repeat=lin(ny=ny, sy=.08))
    plate = grp("pressing", [
        clip_plate("slab", .98, .74, T, .05, HULL_L, bevel=.014),
        cyl("collar", [0, 0, .093], .33, .034, HULL_L, axis="z", round=.3, blend=.016),
        cyl("seat", [0, 0, .2], .3, .21, HULL_L, axis="z", mode="sub", blend=.006),
        cyl("fan_well", [0, 0, .12], .27, .21, DARK, axis="z", mode="sub", blend=.014),
        holes("holes_a", .374, 7), holes("holes_b", .43, 6)])
    blades = grp("blades", [box("blade", [.155, 0, 0], [.19, .11, .012], HULL, rotate=[32, 0, 0])], at=[0, 0, .046], repeat=rad(5, 0, "z"))
    hub = grp("hub", [cyl("boss", [0, 0, .048], .085, .078, HULL_L, axis="z", round=.25),
                      cyl("cap", [0, 0, .092], .04, .024, HULL_L, axis="z", round=.4, blend=.007)])
    return ("Fan plate: a one-piece pressed 0.98 x 0.74 m plate with a rolled collar stepping down into a deep five-blade fan well "
            "and a staggered column pair of round holes each side. Back flat on z = 0 on a hull or wall, facing +z.",
            layers(Hull=[plate, blades, hub], Metal=[bolt("corner", [.443, .32, T], .022, mirror="xy")]))


def intake_armoured():
    D = .46
    cast = grp("casting", [
        oct_("body", 1.32, .66, .03, D, .2, HULL, .035),
        halfcut("brow", .33, .22, .24, .11) | {"blend": .035},
        halfcut("chin", -.33, .3, -.16, .09) | {"blend": .035},
        box("plan", [.66, 0, D], [.22, 1, .22], HULL, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.03),
        oct_("notch", .46, .25, .13, 1.1, .09, HULL, .02, at=(0, .335), mode="sub", blend=.016),
        clip_plate("flange", 1.42, .74, .06, .14, HULL, bevel=.014, blend=.018),
        oct_("lip", 1.14, .46, .42, .52, .15, HULL_L, .03, at=(0, -.05), blend=.022),
        grp("mouths", [oct_("m", .47, .33, .14, .8, .1, DARK, .03)], at=[.29, -.05, 0], mode="sub", blend=.015, mirror="x"),
        box("cheek_seat", [.665, -.02, .18], [.04, .3, .23], HULL, mode="sub", round=.2, blend=.008, mirror="x")])
    blades = grp("mouth_blades", [louvres("blades", .49, .35, 4, .058, HULL_L, at=(0, 0, D-.075), tilt=50)], at=[.29, -.05, 0], mirror="x")
    post = box("splitters", [.29, -.05, D-.02], [.022, .34, .05], HULL, mirror="x")
    top = box("notch_cover", [0, .215, .24], [.19, .03, .19], HULL_L, round=.15)
    cheek = box("cheek_covers", [.649, -.02, .18], [.024, .26, .19], HULL_L, round=.15, mirror="x")
    studs = grp("cheek_bolts", [cyl("head", [.664, 0, 0], .016, .016, STEEL, axis="x", round=.3)], at=[0, -.02, .18], mirror="x", repeat=lin(1, 2, 2, 0, .18, .11))
    top_studs = cyl("notch_bolts", [.062, .232, .185], .014, .014, STEEL, mirror="x", round=.3, repeat=lin(1, 1, 2, 0, 0, .11))
    return ("Armoured twin intake: a one-piece cast armour hood with soft facets, a deep centre notch, a rolled lip round two rounded "
            "louvred mouths, bolted covers in the cheeks and notch and a bolted flange. 1.42 x 0.74 m, back flat on z = 0, facing +z.",
            layers(Hull=[cast, blades, post, top, cheek], Metal=[bolt("corner", [.62, .28, .06], .022, mirror="xy"), studs, top_studs]))


def intake_scoop_louvre():
    cast = grp("casting", [
        oct_("shell", 1.0, .86, .04, .94, .25, HULL, .045),
        halfcut("brow", .43, .42, .45, .12) | {"blend": .045},
        halfcut("chin", -.43, .5, -.37, .1) | {"blend": .045},
        clip_plate("flange", 1.14, 1.0, .09, .25, HULL, bevel=.018, blend=.028),
        oct_("lip", .88, .64, .9, 1.03, .2, HULL_L, .04, at=(0, -.01), blend=.028),
        box("pods", [.5, -.02, .37], [.12, .34, .42], HULL, round=.25, blend=.022, mirror="x"),
        box("lugs", [.475, -.02, .95], [.15, .07, .055], HULL_L, round=.25, blend=.012, mirror="x"),
        box("struts", [.24, -.34, .9], [.035, .1, .12], HULL, round=.1, blend=.012, mirror="x"),
        oct_("mouth", .73, .49, .42, 1.4, .145, DARK, .035, at=(0, -.01), mode="sub", blend=.02),
        grp("top_cover", [box("cover", [0, .43, .24], [.36, .08, .25], DARK, round=.2),
                          box("tab", [0, .43, .1], [.18, .08, .08], DARK, round=.2, blend=.03)], mode="seam", blend=.008),
        box("pod_cover", [.56, -.02, .33], [.06, .23, .24], DARK, mode="seam", round=.3, blend=.008, mirror="x")])
    blades = louvres("blades", .75, .5, 5, .072, HULL_L, at=(0, -.01, .84), tilt=42)
    ram = cyl("actuator", [.535, -.02, .64], .034, .18, FRAME, axis="z", round=.2, mirror="x")
    shaft = cyl("actuator_rod", [.535, -.02, .83], .018, .24, STEEL, axis="z", mirror="x")
    splitter = box("splitter", [0, -.385, .875], [.72, .032, .31], HULL_L, round=.1)
    handle = [cyl("handle", [0, .468, .3], .014, .2, ACCENT, axis="x", round=.4),
              box("handle_posts", [.08, .447, .3], [.024, .044, .028], ACCENT, mirror="x", round=.2)]
    metal = [bolt("corner", [.44, .34, .09], .028, mirror="xy"), shaft]
    return ("Armoured intake scoop: a one-piece cast octagonal duct with soft facets, a rolled lip round a deep louvred mouth, cast "
            "actuator pods with rams to the lip, a ram-air splitter below, a top access cover with handle and a bolted flange. "
            "1.14 x 1.0 x 1.03 m, back flat on z = 0, mouth to +z.",
            layers(Hull=[cast, blades, splitter], Frame=[ram], Metal=metal, Accent=handle))


def strip_vent_slots():
    H, T = .26, .09
    press = grp("pressing", [
        box("slab", [0, 0, T/2], [1, H, T], HULL),
        box("bevel", [0, H/2, T], [2, .05, .05], HULL, mode="sub", rotate=[45, 0, 0], mirror="y"),
        box("field", [0, 0, T], [2, .19, .024], HULL, mode="sub", blend=.006),
        box("rim", [0, .102, T-.004], [1, .024, .026], HULL, round=.6, mirror="y", blend=.008),
        capsule("ledge", .068, .17, T-.028, .2, HULL, mode="sub", blend=.006, repeat=lin(10, sx=.1)),
        capsule("slot", .046, .148, .015, .2, DARK, mode="sub", blend=.006, repeat=lin(10, sx=.1)),
        box("hoods", [0, .072, .087], [.07, .018, .046], HULL, rotate=[32, 0, 0], round=.25, blend=.008, repeat=lin(10, sx=.1))])
    studs = bolt("stud", [0, 0, T-.012], .012, repeat=lin(5, sx=.2))
    return ("Slotted vent strip: a 1 m one-piece bevelled pressing with rolled rims and ten deep round-ended slots (0.1 m pitch), each "
            "under a pressed hood, studs every 0.2 m. Constant section at both ends, tiles along x. Back flat on z = 0, facing +z.",
            layers(Hull=[press], Metal=[studs]))


def vent_hooded():
    a = math.degrees(math.atan2(.28, .25))
    n = (math.sin(math.radians(a)), math.cos(math.radians(a)))
    mid = lambda d: [0, .265-n[0]*d, .24-n[1]*d]
    cast = grp("casting", [
        box("block", [0, 0, .21], [.76, .8, .38], HULL),
        halfcut("slope", .39, .1, *n) | {"blend": .03},
        halfcut("chin", -.28, .4, -.16, .11) | {"blend": .03},
        box("side_edge", [.38, 0, .4], [.07, 1, .07], HULL, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.03),
        clip_plate("flange", .9, .92, .06, .09, HULL, bevel=.014, blend=.018),
        cyl("cheek_boss", [.392, -.23, .2], .036, .05, HULL, axis="x", round=.2, blend=.008, mirror="x"),
        cyl("flange_boss", [.425, -.23, .066], .03, .04, HULL, axis="z", round=.2, blend=.007, mirror="x"),
        rr("front_bay", .65, .345, .24, .7, .045, DARK, at=(0, -.075), mode="sub", blend=.016),
        grp("slope_bay", [rr("bay", .65, .285, -.1, .12, .045, DARK)], at=mid(.02), rotate=[-a, 0, 0], mode="sub", blend=.016),
        box("hatch_line", [.38, -.005, .175], [.07, .26, .18], DARK, mode="seam", round=.3, blend=.007, mirror="x")])
    front = louvres("front_blades", .66, .345, 5, .058, HULL_L, at=(0, -.075, .34), tilt=42)
    top = grp("slope_blades", [louvres("blades", .66, .285, 4, .058, HULL_L, tilt=48)], at=mid(.05), rotate=[-a, 0, 0])
    catch = box("hatch_catch", [.388, -.005, .23], [.022, .07, .028], STEEL, round=.3, mirror="x")
    cable = {"name": "cable", "brush": "cylinder", "from": [.408, -.23, .2], "to": [.425, -.23, .075], "radius": .017, "color": RUBBER, "blend": 0, "mirror": "x"}
    leaf = box("hinge_leaf", [0, .402, .05], [.66, .014, .06], HULL_D, round=.2)
    pin = cyl("hinge_pin", [0, .41, .082], .012, .68, STEEL, axis="x")
    knuckles = grp("knuckles", [cyl("knuckle", [0, 0, 0], .023, .11, FRAME, axis="x", round=.15)], at=[0, .41, .082], repeat=lin(4, sx=.17))
    return ("Protruding vent: a one-piece cast wedge housing and flange with rolled rounded openings, deep louvres in the upright front "
            "and sloped top, a latched cheek hatch and cable bosses each side, a knuckle hinge along the hood top. 0.9 x 0.92 m, back "
            "flat on z = 0, facing +z.",
            layers(Hull=[cast, front, top, leaf], Frame=[knuckles], Rubber=[cable],
                   Metal=[bolt("corner", [.4, .41, .06], .02, mirror="xy"), catch, pin]))


PARTS = [cowl_opening, grille_mesh, grille_perforated, intake_armoured, intake_scoop_louvre, strip_vent_slots, vent_hooded]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, ls = f()
        d = PARTS_DIR / f.__name__ / "candidates"
        n = sum(prims(x) for l in ls for x in l["shapes"])
        name = f"c{max(int(p.stem[1:]) for p in d.glob('c*.json'))+1:02d}"
        print(f.__name__, name, n, "primitives"); assert n <= 60
        (d / f"{name}.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
