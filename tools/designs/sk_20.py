"""scifi_kitbash batch 20: vents, grilles and intakes. Run: python tools/designs/sk_20.py [id ...]"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from sdfkit import box, cyl, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, STEEL, RUBBER, ACCENT, bolt, clip_plate, louvres
from sk_05 import prims

PARTS_DIR = HERE.parents[1] / "scifi_kitbash/parts/vents"


def layers(**k): return [L(n, s, .55, .35 if n != "Accent" else 0) for n, s in k.items() if s]


def halfcut(n, y, z, ny, nz, c=HULL):
    """Cut away all beyond the line through (y, z) with side-view normal (ny, nz)."""
    d = math.hypot(ny, nz)
    return box(n, [0, y+ny/d, z+nz/d], [4, 4, 2], c, mode="sub", rotate=[-math.degrees(math.atan2(ny, nz)), 0, 0])


def capsule(n, w, h, z0, z1, c, **k):
    """Upright slot w x h with round ends, running z0..z1."""
    r, z, d = w/2, (z0+z1)/2, z1-z0
    return grp(n, [box("mid", [0, 0, z], [w, h-w, d], c), cyl("top", [0, h/2-r, z], r, d, c, axis="z"),
                   cyl("bottom", [0, r-h/2, z], r, d, c, axis="z")], **k)


def strip_vent_slots():
    H, T = .26, .09
    plate = grp("plate", [box("slab", [0, 0, T/2], [1, H, T], HULL),
                          box("bevel", [0, H/2, T], [2, .05, .05], HULL, mode="sub", rotate=[45, 0, 0], mirror="y"),
                          box("field", [0, 0, T], [2, .19, .024], HULL, mode="sub"),
                          capsule("ledge", .066, .186, T-.03, .2, HULL_D, mode="sub", repeat=lin(10, sx=.1)),
                          capsule("slot", .046, .166, .015, .2, DARK, mode="sub", repeat=lin(10, sx=.1))])
    lips = box("lip", [0, .1, T+.002], [1, .022, .016], HULL_L, mirror="y")
    vanes = box("deflector", [0, .076, .092], [.074, .012, .045], HULL_L, rotate=[30, 0, 0], repeat=lin(10, sx=.1))
    studs = bolt("stud", [0, 0, T-.012], .012, repeat=lin(5, sx=.2))
    return ("Slotted vent strip: a 1 m bevelled strip, ten deep round-ended slots (0.1 m pitch) under angled deflector lips, "
            "studs every 0.2 m, two light rails. Constant section at both ends, so copies tile end to end along x with the slot pitch unbroken. "
            "Back flat on z = 0 on a hull or wall, facing +z.", layers(Hull=[plate, lips, vanes], Metal=[studs]))


def grille_perforated():
    T = .09
    holes = lambda n, x, ny: grp(n, [cyl("hole", [0, 0, .12], .024, .21, DARK, axis="z")], at=[x, 0, 0], mode="sub", mirror="x", repeat=lin(ny=ny, sy=.08))
    plate = grp("plate", [clip_plate("slab", .98, .74, T, .05, HULL_L, bevel=.014),
                          cyl("dish", [0, 0, .12], .32, .1, HULL_D, axis="z", mode="sub"),
                          cyl("fan_well", [0, 0, .12], .27, .21, DARK, axis="z", mode="sub"),
                          holes("holes_a", .374, 7), holes("holes_b", .43, 6)])
    blades = grp("blades", [box("blade", [.155, 0, 0], [.19, .11, .012], HULL, rotate=[32, 0, 0])], at=[0, 0, .046], repeat=rad(5, 0, "z"))
    hub = [cyl("boss", [0, 0, .045], .085, .08, HULL_L, axis="z", round=.25), cyl("boss_cap", [0, 0, .09], .04, .02, FRAME, axis="z", round=.4)]
    return ("Fan plate: a 0.98 x 0.74 m clipped-corner plate with a dished centre cut through to a five-blade fan with a raised hub, "
            "and a staggered column pair of round holes each side. Back flat on z = 0 on a hull or wall, facing +z.",
            layers(Hull=[plate, blades, *hub], Metal=[bolt("corner", [.443, .32, T], .022, mirror="xy")]))

def grille_mesh():
    T = .1
    frame = grp("frame", [clip_plate("slab", .97, .74, T, .06, HULL_L, bevel=.018),
                          clip_plate("well", .84, .60, .2, .04, DARK, at=(0, 0, .015), mode="sub")])
    mesh = grp("mesh", [box("sheet", [0, 0, .06], [.85, .61, .034], HULL_D),
                        grp("slot", [capsule("s", .03, .11, -.1, .2, DARK, rotate=[0, 0, 90])], mode="sub", repeat=lin(6, 12, 1, .137, .047))])
    ribs = box("ribs", [0, 0, .078], [.014, .59, .012], HULL_D, round=.2, repeat=lin(5, sx=.137))
    rail = box("mid_rail", [0, 0, .08], [.86, .08, .04], HULL_L, round=.08)
    posts = box("posts", [.11, 0, .115], [.03, .035, .04], FRAME, mirror="x", round=.15)
    handle = cyl("handle", [0, 0, .136], .016, .27, ACCENT, axis="x", round=.4)
    locks = grp("locks", [cyl("disc", [.44, .322, T+.005], .022, .016, STEEL, axis="z", round=.2),
                          box("key_slot", [.44, .322, T+.013], [.036, .009, .012], DARK, mode="sub", rotate=[0, 0, 45])], mirror="xy")
    return ("Removable filter grille: a 0.97 x 0.74 m frame holding a darker slotted sheet over a dark cavity, a mid rail with a pull "
            "handle and four quarter-turn locks. Back flat on z = 0 on a hull or wall, facing +z.",
            layers(Hull=[frame, mesh, ribs, rail], Frame=[posts], Metal=[locks], Accent=[handle]))

def cowl_opening():
    base = clip_plate("flange", 1.3, .6, .05, .1, HULL_D, bevel=.012)
    step = grp("step_line", [box("aft", [0, 0, 0], [1.3, .7, .34], DARK), box("ends", [.49, 0, 0], [.26, .7, .5], DARK, mirror="x")], mode="seam", blend=.009)
    hood = grp("hood", [clip_plate("body", 1.2, .52, .36, .17, HULL, at=(0, 0, .03)),
                        halfcut("brow", .26, .24, .15, .08),
                        halfcut("chin", -.26, .2, -.19, .12),
                        box("plan", [.6, 0, .39], [.2, 1, .2], HULL, mode="sub", rotate=[0, 45, 0], mirror="x"),
                        step,
                        clip_plate("mouth", 1.0, .3, .6, .1, DARK, at=(0, -.01, .07), mode="sub")])
    lip = grp("lip", [clip_plate("outer", 1.07, .37, .03, .13, HULL_L, at=(0, -.01, .375)),
                      clip_plate("inner", .98, .28, .2, .095, DARK, at=(0, -.01, .3), mode="sub")])
    blades = louvres("blades", 1.01, .28, 3, .062, HULL_L, at=(0, -.01, .345), tilt=40)
    struts = box("struts", [.17, -.01, .372], [.018, .31, .03], HULL, mirror="x", round=.1)
    latches = grp("latches", [box("keeper", [.23, .265, .17], [.08, .022, .1], FRAME, round=.1),
                              cyl("latch_bar", [.23, .28, .17], .014, .1, STEEL, axis="x", round=.3)], mirror="x")
    metal = [bolt("corner", [.6, .2, .05], .02, mirror="xy"), latches]
    return ("Opening cowl: a faceted hood with a sloped brow and chin and a stepped seam round it, one long octagonal slot with three "
            "blades and two slim splitters, two latches on top, on a bolted flange. 1.3 x 0.6 m, back flat on z = 0, facing +z.",
            layers(Hull=[base, hood, lip, blades, struts], Metal=metal, Accent=[box("band", [0, .257, .21], [.24, .012, .035], ACCENT)]))

def intake_armoured():
    D = .46
    base = clip_plate("flange", 1.42, .74, .06, .14, HULL_D, bevel=.014)
    hood = grp("hood", [clip_plate("body", 1.32, .66, D-.03, .2, HULL, at=(0, 0, .03)),
                        halfcut("brow", .33, .22, .24, .11),
                        halfcut("chin", -.33, .3, -.16, .09),
                        box("plan", [.66, 0, D], [.22, 1, .22], HULL, mode="sub", rotate=[0, 45, 0], mirror="x"),
                        clip_plate("notch", .46, .25, 1, .09, HULL_D, at=(0, .335, .13), mode="sub"),
                        clip_plate("mouth", .5, .36, .6, .11, DARK, at=(.29, -.05, .14), mode="sub", mirror="x"),
                        box("shoulder_line", [0, .3, 0], [1.0, .3, .18], DARK, mode="seam", blend=.009)])
    lip = grp("armour_lip", [clip_plate("outer", 1.14, .46, .1, .15, HULL_L, at=(0, -.05, .42), bevel=.022),
                             clip_plate("mouths", .47, .33, .4, .1, DARK, at=(.29, -.05, .3), mode="sub", mirror="x")])
    blades = grp("mouth_blades", [louvres("blades", .51, .35, 4, .058, HULL_L, at=(0, 0, D-.075), tilt=50)], at=[.29, -.05, 0], mirror="x")
    post = box("posts", [.29, -.05, D-.04], [.026, .35, .05], HULL, mirror="x")
    plate = box("notch_plate", [0, .218, .24], [.2, .035, .2], HULL_L, round=.12)
    cheek = box("cheek_plates", [.665, -.02, .17], [.04, .28, .21], HULL_L, round=.06, mirror="x")
    studs = grp("cheek_bolts", [cyl("head", [.688, 0, 0], .018, .018, STEEL, axis="x", round=.3)], at=[0, -.02, .17], mirror="x", repeat=lin(1, 2, 2, 0, .2, .13))
    metal = [bolt("corner", [.62, .28, .06], .022, mirror="xy"), studs]
    return ("Armoured twin intake: a faceted armour hood with a deep centre notch, one thick armour lip round both louvred mouths, "
            "a bolted plate on each cheek and a bolted flange. 1.42 x 0.74 m, back flat on z = 0, facing +z.",
            layers(Hull=[base, hood, lip, blades, post, plate, cheek], Metal=metal,
                   Accent=[box("band", [0, -.05, .52], [.035, .2, .008], ACCENT)]))

def intake_scoop_louvre():
    base = clip_plate("flange", 1.14, 1.0, .09, .25, HULL_D, bevel=.018)
    body = grp("body", [clip_plate("shell", 1.0, .86, .9, .25, HULL, at=(0, 0, .04)),
                        halfcut("brow", .43, .42, .45, .12),
                        halfcut("chin", -.43, .5, -.37, .1),
                        clip_plate("mouth", .74, .5, .8, .15, DARK, at=(0, -.01, .5), mode="sub"),
                        box("course", [0, 0, .18], [2, 2, .68], DARK, mode="seam", blend=.011),
                        box("top_panel", [0, .45, .34], [.5, .2, .3], DARK, mode="seam", blend=.009)])
    lip = grp("lip", [clip_plate("outer", .86, .62, .09, .2, HULL_L, at=(0, -.01, .9), bevel=.022),
                      clip_plate("inner", .72, .48, .3, .14, DARK, at=(0, -.01, .82), mode="sub")])
    blades = louvres("blades", .75, .5, 5, .072, HULL_L, at=(0, -.01, .84), tilt=42)
    pod = grp("side_pod", [box("pad", [.51, -.02, .37], [.11, .36, .4], HULL_L, round=.06),
                           box("chamfer", [.565, -.02, .57], [.09, .5, .09], HULL_L, mode="sub", rotate=[0, 45, 0]),
                           box("hatch_line", [.57, -.02, .34], [.1, .24, .22], DARK, mode="seam", blend=.008)], mirror="x")
    rail = box("rails", [.17, .425, .22], [.07, .07, .28], HULL_L, round=.15, mirror="x")
    metal = [bolt("corner", [.47, .36, .09], .028, mirror="xy")]
    gland = cyl("actuator", [.535, -.02, .64], .034, .18, FRAME, axis="z", round=.2, mirror="x")
    shaft = cyl("actuator_rod", [.535, -.02, .83], .018, .24, STEEL, axis="z", mirror="x")
    lug = box("crank_lug", [.485, -.02, .945], [.13, .07, .055], FRAME, round=.2, mirror="x")
    splitter = [box("splitter", [0, -.385, .875], [.72, .032, .31], HULL_L, round=.1),
                box("splitter_struts", [.24, -.34, .83], [.035, .09, .14], HULL_D, mirror="x")]
    accent = [box("band", [0, .432, .41], [.3, .025, .06], ACCENT, round=.2)]
    return ("Armoured intake scoop: an octagonal armour duct with sloped brow and chin, a thick bevelled lip round a deep louvred mouth, "
            "side actuator pods with rods to the louvres, a ram-air splitter below, top rails and a bolted mounting flange. 1.14 x 1.0 x 0.99 m, back flat on z = 0, mouth to +z.",
            layers(Hull=[base, body, lip, blades, pod, rail, *splitter], Frame=[gland, lug], Metal=[*metal, shaft], Accent=accent))


def vent_hooded():
    a = math.degrees(math.atan2(.28, .25))          # slope face: tilt up from +z
    n = (math.sin(math.radians(a)), math.cos(math.radians(a)))   # (y, z) normal
    mid = lambda d: [0, .265-n[0]*d, .24-n[1]*d]
    base = clip_plate("flange", .9, .92, .06, .09, HULL_D, bevel=.014)
    body = grp("body", [box("block", [0, 0, .21], [.76, .8, .38], HULL),
                        halfcut("slope", .39, .1, *n),
                        halfcut("chin", -.28, .4, -.16, .11),
                        box("side_edge", [.38, 0, .4], [.06, 1, .06], HULL, mode="sub", rotate=[0, 45, 0], mirror="x"),
                        box("front_bay", [0, -.075, .4], [.64, .36, .36], DARK, mode="sub"),
                        box("slope_bay", mid(.03), [.64, .29, .18], DARK, mode="sub", rotate=[-a, 0, 0])])
    front = louvres("front_blades", .66, .36, 5, .058, HULL_L, at=(0, -.075, .348), tilt=42)
    top = grp("slope_blades", [louvres("blades", .66, .29, 4, .058, HULL_L, tilt=48)], at=mid(.045), rotate=[-a, 0, 0])
    metal = [bolt("corner", [.405, .415, .06], .02, mirror="xy")]
    hatch = box("cheek_hatch", [.384, -.01, .18], [.022, .28, .19], HULL_L, round=.08, mirror="x")
    catch = box("hatch_catch", [.398, -.01, .245], [.014, .07, .03], STEEL, round=.3, mirror="x")
    glands = [cyl("cheek_gland", [.392, -.23, .2], .034, .045, FRAME, axis="x", round=.2, mirror="x"),
              cyl("flange_gland", [.425, -.23, .068], .03, .04, FRAME, axis="z", round=.2, mirror="x")]
    cable = {"name": "cable", "brush": "cylinder", "from": [.405, -.23, .2], "to": [.425, -.23, .07], "radius": .017, "color": RUBBER, "blend": 0, "mirror": "x"}
    hinge = [box("hinge_leaf", [0, .402, .05], [.66, .012, .06], HULL_D),
             cyl("hinge_pin", [0, .41, .082], .012, .68, STEEL, axis="x"),
             grp("knuckles", [cyl("knuckle", [0, 0, 0], .023, .11, FRAME, axis="x", round=.15)], at=[0, .41, .082], repeat=lin(4, sx=.17))]
    accent = [box("band", [0, .128, .383], [.2, .026, .016], ACCENT, round=.2)]
    return ("Protruding vent: a wedge housing on a bolted flange, deep louvres in the upright front face and in the sloped top face, "
            "a cheek hatch and cable gland each side, a knuckle hinge along the hood top. 0.9 x 0.92 m, back flat on z = 0, facing +z.",
            layers(Hull=[base, body, front, top, hatch, hinge[0]], Frame=[*glands, hinge[2]], Rubber=[cable], Metal=[*metal, catch, hinge[1]], Accent=accent))


PARTS = [cowl_opening, grille_mesh, grille_perforated, intake_armoured, intake_scoop_louvre, strip_vent_slots, vent_hooded]

if __name__ == "__main__":
    for f in PARTS:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, ls = f()
        d = PARTS_DIR / f.__name__ / "candidates"
        n = sum(prims(x) for l in ls for x in l["shapes"])
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        name = f"c{max(nums, default=0)+1:02d}"
        print(f.__name__, name, n, "primitives"); assert n <= {"cowl_opening": 45, "grille_mesh": 32, "grille_perforated": 32, "strip_vent_slots": 24}.get(f.__name__, 50 if "intake" in f.__name__ else 40)
        (d / f"{name}.json").write_text(json.dumps({"about": about, "layers": ls}, indent=1))
