"""Batch 16, scifi_kitbash tanks. Usage: python tools/designs/sk_16.py [type ...]  (writes the next candidate of each)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *
from sk_02 import zc, zring, torus, bend
from sk_02 import zl as _zl

TANKS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/tanks"
AX = "xyz"
BLUE_L = "#6480a8"


def skin(n, plate, r, at, c, axis="z", **k):
    """A plate that follows a round body: the flat box cut to a cylinder 3 mm proud of it."""
    return grp(n, [plate, cyl("skin", at, r+.003, 3, c, axis=axis, mode="intersect")], **k)


def zl(n, prof, c, at=(0, 0, 0), **k):
    g = _zl(n, prof, c, **k); g["at"] = [at[0], at[1], g["at"][2]+at[2]]
    return g
def yl(n, prof, c, **k):
    mid = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [0, mid, 0], [[r, y-mid] for r, y in prof], c, **k)
def yring(n, y0, y1, ro, ri, c, **k):
    return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.04), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.1, c, mode="sub")], **k)


def pipe(n, pts, r, R, c, collar=FRAME):
    """Axis-aligned pipe run through pts: straights, real quarter-ring elbows, a collar at both ends of each bend and a flange at both ends."""
    def unit(p, q):
        d = [b-a for a, b in zip(p, q)]; m = max(map(abs, d))
        return [round(x/m) for x in d]
    def ax(u): return AX[[abs(x) for x in u].index(1)]
    def along(p, u, t): return [a+b*t for a, b in zip(p, u)]
    kids, start = [], pts[0]
    kids.append(cyl("end_a", pts[0], 1.6*r, .04, collar, axis=ax(unit(pts[0], pts[1])), round=.15))
    for i in range(1, len(pts)):
        u = unit(pts[i-1], pts[i]); last = i == len(pts)-1
        end = pts[i] if last else along(pts[i], u, -R)
        length = abs(sum((e-s)*x for s, e, x in zip(start, end, u)))
        if length > .005:
            kids.append(cyl(f"run{i}", [(s+e)/2 for s, e in zip(start, end)], r, length+.01, c, axis=ax(u)))
        if last:
            break
        v = unit(pts[i], pts[i+1]); centre = [p-a*R+b*R for p, a, b in zip(pts[i], u, v)]
        normal = AX[[u[j] or v[j] for j in range(3)].index(0)]
        lo, hi = [], []
        for j in range(3):
            d = u[j]-v[j]
            lo.append(-2*r if not d else (0 if d > 0 else -R-2*r))
            hi.append(2*r if not d else (R+2*r if d > 0 else 0))
        kids += [bend(f"elbow{i}", R, r, normal, centre, lo, hi, c),
                 cyl(f"col_in{i}", end, 1.3*r, .035, collar, axis=ax(u)), cyl(f"col_out{i}", along(pts[i], v, R), 1.3*r, .035, collar, axis=ax(v))]
        start = along(pts[i], v, R)
    kids.append(cyl("end_b", pts[-1], 1.6*r, .04, collar, axis=ax(unit(pts[-2], pts[-1])), round=.15))
    return grp(n, kids)


def gauge(n, at, r, **k):
    """Dial facing +z, its back at `at`."""
    return grp(n, [zc("case", -.01, .055, r, STEEL, round=.2), zc("well", .035, .09, .76*r, WHITE, mode="sub"),
                   box("needle", [.18*r, .18*r, .037], [r*.85, .013, .012], RED, rotate=[0, 0, 45]), zc("pin", .02, .05, .13*r, DARK)], at=at, **k)
def valve(n, at, r, c, **k):
    """Hand valve on top of a port at `at`: body, stem, wheel of radius r."""
    return grp(n, [cyl("body", [0, .04, 0], .55*r, .10, HULL_D, round=.2), cyl("stem", [0, .12, 0], .18*r, .09, STEEL),
                   torus("wheel", r, .17*r, "y", c, at=(0, .165, 0)), box("spoke", [0, .165, 0], [2*r, .2*r, .24*r], c),
                   box("spoke2", [0, .165, 0], [.24*r, .2*r, 2*r], c), cyl("nut", [0, .175, 0], .25*r, .035, STEEL)], at=at, **k)


def horizontal():
    R, cy = .32, .46
    body = grp("vessel", [zl("shell", [[0, -.74], [.17, -.72], [.27, -.66], [R, -.53], [R, -.2], [R, .2], [R, .53], [.27, .66], [.17, .72], [0, .74]], HULL_L, at=[0, cy, 0]),
                          cyl("welds", [0, cy, .54], .5, .014, DARK, axis="z", mode="seam", blend=.008, mirror="z")])
    body["children"] += [box("hatch", [R, cy+.02, 0], [.2, .16, .34], HULL_D, mode="seam", blend=.008)]
    def neck(n, z, h):
        y = cy+R
        return grp(n, [cyl("pipe", [0, y+h/2-.03, 0], .085, h+.06, HULL), cyl("collar", [0, y+.01, 0], .115, .05, FRAME, round=.15),
                       cyl("cap", [0, y+h, 0], .11, .055, HULL_D, round=.15), cyl("plug", [0, y+h+.035, 0], .05, .03, STEEL, round=.2),
                       grp("nuts", [cyl("nut", [0, 0, 0], .012, .022, STEEL)], at=[0, y+h+.03, 0], repeat=rad(6, .083))], at=[0, 0, z])
    saddle = grp("saddles", [grp("saddle", [box("web", [0, .2, 0], [.62, .36, .10], FRAME, round=.05), box("foot", [0, .03, 0], [.76, .06, .16], HULL_D, round=.1),
                                           cyl("seat", [0, cy, 0], R-.012, .4, FRAME, axis="z", mode="sub"),
                                           box("window", [.17, .14, 0], [.13, .10, .3], FRAME, mode="sub", round=.3, mirror="x")], at=[0, 0, .40])], mirror="z")
    strap = grp("straps", [grp("strap", [zring("band", -.045, .045, R+.022, R-.02, HULL_D, at=[0, cy, 0]),
                                        box("buckle", [R+.03, cy+.06, 0], [.05, .13, .12], STEEL, round=.2, mirror="x"),
                                        cyl("screw", [R+.055, cy+.06, 0], .018, .03, DARK, axis="x", mirror="x"),
                                        box("ear", [R+.01, cy-.14, 0], [.07, .07, .10], FRAME, round=.1, mirror="x")], at=[0, 0, .40])], mirror="z")
    port = [cyl("boss", [0, cy, .745], .10, .07, HULL_D, axis="z", round=.15),
            cyl("union", [0, cy, .79], .058, .05, STEEL, axis="z"),
            pipe("hose", [(0, cy, .80), (0, cy, .875), (0, .14, .875), (0, .14, .47)], .032, .09, BRONZE)]
    metal = [neck("neck_front", .2, .09), neck("neck_rear", -.2, .06), valve("valve", [0, cy+R+.11, .2], .085, YELLOW),
             cyl("stand", [0, cy+R+.01, 0], .022, .08, STEEL), gauge("gauge", [0, cy+R+.09, -.01], .075), *port,
             cyl("manhole_neck", [0, cy+.05, -.72], .15, .07, HULL_D, axis="z", round=.1),
             cyl("manhole_lid", [0, cy+.05, -.757], .12, .03, HULL, axis="z", round=.2),
             grp("manhole_bolts", [cyl("nut", [0, 0, 0], .014, .025, STEEL, axis="z")], at=[0, cy+.05, -.774], repeat=rad(8, .092, "z")),
             cyl("drain_pipe", [0, cy-.19, -.71], .035, .10, STEEL, axis="z"),
             torus("drain_wheel", .055, .012, "z", YELLOW, at=(0, cy-.19, -.765)), box("drain_spoke", [0, cy-.19, -.765], [.11, .016, .016], YELLOW)]
    acc = [zring("tag", -.29, -.22, R+.004, R-.03, YELLOW, at=[0, cy, 0])]
    return ("Horizontal gas tank. One domed shell along z on two bolted-down saddle cradles (base y=0), buckled straps over each saddle, two capped necks on "
            "top with a hand valve and a gauge, front port whose hose runs down through two elbows into the front saddle. Stands on a deck or hull.",
            [L("Hull", [body], .45, .7), L("Frame", [saddle, strap], .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def reactor():
    R = .30
    vessel = grp("vessel", [yl("pot", [[0, .30], [.14, .315], [.25, .37], [R, .47], [R, .6], [R, .9], [R, 1.12]], HULL),
                            cyl("weld", [0, .66, 0], .5, .016, DARK, mode="seam", blend=.008),
                            box("nameplate", [0, .84, R], [.18, .12, .1], HULL_D, mode="seam", blend=.008)])
    lid = yl("lid", [[.305, 1.14], [.30, 1.20], [.25, 1.29], [.16, 1.35], [0, 1.37]], HULL_L)
    flanges = [yring("flange_low", 1.085, 1.13, .355, .25, HULL_L), yring("flange_up", 1.135, 1.18, .355, .25, HULL_D),
               yring("skirt_band", .46, .54, R+.022, .26, HULL_D)]
    clamps = grp("clamps", [grp("clamp", [box("jaw", [0, 1.132, 0], [.11, .17, .085], FRAME, round=.1),
                                          box("mouth", [-.045, 1.132, 0], [.07, .09, .2], FRAME, mode="sub"),
                                          cyl("screw", [.015, 1.235, 0], .016, .06, STEEL), cyl("handle", [.015, 1.265, 0], .012, .09, STEEL, axis="z")])],
                 repeat=rad(6, .375), rotate=[0, 30, 0])
    legs = grp("legs", [grp("leg", [{"name": "strut", "brush": "cylinder", "from": [.25, .56, 0], "to": [.40, .03, 0], "radius": .038, "color": HULL, "blend": 0},
                                    box("bracket", [.285, .50, 0], [.09, .14, .11], HULL_D, round=.15),
                                    cyl("foot", [.405, .022, 0], .08, .044, HULL_D, round=.1), cyl("boot", [.395, .065, 0], .052, .05, STEEL)])],
               repeat=rad(3, 0), rotate=[0, 90, 0])
    brace = torus("brace", .335, .018, "y", HULL, at=(0, .26, 0))
    metal = [cyl("neck", [0, 1.38, 0], .085, .07, HULL_D, round=.1),
             pipe("overhead", [(0, 1.40, 0), (0, 1.62, 0), (.50, 1.62, 0), (.50, .70, 0), (.29, .70, 0)], .048, .11, HULL_L),
             cyl("union", [.50, 1.12, 0], .068, .09, STEEL, round=.15),
             cyl("tee", [.50, 1.12, .05], .03, .07, STEEL, axis="z"), torus("wheel", .07, .015, "z", RED, at=(.50, 1.12, .11)),
             box("spoke", [.50, 1.12, .11], [.14, .018, .018], RED), box("spoke2", [.50, 1.12, .11], [.018, .14, .018], RED),
             cyl("drain", [0, .28, 0], .055, .08, STEEL), cyl("drain_cap", [0, .235, 0], .075, .035, FRAME, round=.2),
             gauge("gauge", [-.09, .98, R-.01], .07), cyl("sight_cap", [.12, .975, .29], .03, .06, STEEL, axis="z"),
             cyl("sight_low", [.12, .715, .29], .03, .06, STEEL, axis="z"),
             cyl("fit_top", [.12, .975, .315], .048, .05, STEEL, round=.2), cyl("fit_low", [.12, .715, .315], .048, .05, STEEL, round=.2)]
    glass = [cyl("sight", [.12, .845, .315], .032, .23, GLASS)]
    acc = [yring("mark", .555, .595, R+.005, .27, RED)]
    return ("Process vessel. Domed pot with a clamped, flanged lid (six screw clamps), standing on three splayed legs with foot pads (base y=0), an overhead "
            "pipe from the lid neck over and down into the side through three elbows with a hand valve, gauge and sight tube on the front, drain underneath.",
            [L("Hull", [vessel, lid, *flanges], .45, .7), L("Frame", [clamps, legs, brace], .6, .7), L("Metal", metal, .35, 1), L("Glass", glass, .1, 0), L("Accent", acc, .6, 0)])


def scrubber():
    R = .31
    body = grp("vessel", [yl("shell", [[R, .14], [R, .5], [R, .9], [R, 1.04], [.28, 1.13], [.21, 1.20], [.12, 1.23]], HULL_L),
                          cyl("weld", [0, .26, 0], .5, .016, DARK, mode="seam", blend=.008),
                          cyl("weld2", [0, 1.03, 0], .5, .016, DARK, mode="seam", blend=.008)])
    base = [cyl("plinth", [0, .035, 0], .29, .07, HULL_D, round=.08), cyl("waist", [0, .09, 0], .24, .08, FRAME),
            yring("foot_ring", .11, .18, R+.012, .2, HULL)]
    neck = grp("neck", [cyl("tube", [0, 1.32, 0], .16, .24, HULL), yring("lip", 1.40, 1.47, .185, .12, HULL_L), yring("root", 1.20, 1.26, .20, .12, HULL_D),
                        cyl("mouth", [0, 1.40, 0], .125, .3, DARK, mode="sub")])
    bands = grp("bands", [grp("band", [yring("hoop", -.05, .05, R+.028, R-.03, HULL_D),
                                       grp("closure", [box("ear", [.032, 0, R+.04], [.035, .11, .06], STEEL, round=.15, mirror="x"),
                                                      cyl("bolt", [0, 0, R+.052], .016, .13, DARK, axis="x")], rotate=[0, 48, 0])], at=[0, y, 0]) for y in (.40, .91)])
    clip = lambda c: box("window", [0, .655, .3], [.22, .34, .3], c, mode="intersect")
    stripes = [grp("placard", [yring("face", .45, .86, R+.003, R-.03, YELLOW), clip(YELLOW)]),
               grp("stripes", [yring("face", .45, .86, R+.005, R-.03, DARK), clip(DARK),
                               grp("bars", [box("bar", [0, 0, 0], [.5, .045, .9], DARK, rotate=[0, 0, 40])], at=[0, .655, 0], repeat=lin(ny=5, sy=.12), mode="intersect")])]
    metal = [pipe("side_bend", [(.19, 1.15, 0), (.46, 1.15, 0), (.46, .66, 0), (.30, .66, 0)], .055, .11, HULL),
             cyl("union", [.46, .90, 0], .078, .10, STEEL, round=.15),
             gauge("gauge", [0, 1.075, .28], .065),
             grp("bolts_back", [cyl("nut", [.085, 0, -R+.008], .018, .025, STEEL, axis="z", mirror="x")], at=[0, .655, 0], repeat=lin(ny=2, sy=.22))]
    return ("Upright filter tank. Domed-shoulder shell on a waisted base ring (base y=0), open flanged intake neck on top, two bolted clamp bands with lugs, "
            "hazard placard on the front, a fat side pipe bending from the shoulder down into the flank, bolted access plate on the back.",
            [L("Hull", [body, *base, neck, skin("access", box("plate", [0, .655, -R], [.24, .30, .14], HULL_D), R+.006, [0, .655, 0], HULL_D, axis="y")], .45, .7), L("Frame", [bands], .6, .7), L("Metal", metal, .35, 1), L("Accent", stripes, .6, 0)])


def strapped():
    R, cy = .36, .50
    cap = grp("caps", [grp("cap", [zl("dome", [[.415, .49], [.415, .60], [.38, .68], [.30, .735], [.18, .765], [0, .775]], WHITE),
                                   zc("cap_seam", .585, .60, .6, FRAME, mode="seam", blend=.01),
                                   box("notch", [0, .41, .57], [.09, .05, .2], FRAME, mode="sub", repeat=rad(6, 0, "z"))], at=[0, cy, 0])], mirror="z")
    drum = grp("drum", [cyl("shell", [0, cy, 0], R, 1.04, BLUE_L, axis="z"),
                        box("panel", [R, cy, 0], [.2, .24, .44], DARK, mode="seam", blend=.01),
                        box("top_panel", [0, cy+R, 0], [.22, .2, .44], DARK, mode="seam", blend=.01)])
    strap = grp("straps", [grp("strap", [grp("hoop", [zc("o", -.055, .055, .45, HULL_D, round=.1), box("flat", [0, .02, 0], [.94, .86, .2], HULL_D, mode="intersect", round=.05),
                                                      zc("i", -.1, .1, R-.02, HULL_D, mode="sub")], at=[0, cy, 0]),
                                        box("ears", [.47, cy+.08, 0], [.055, .03, .12], STEEL, round=.2, repeat=lin(ny=2, sy=.11)),
                                        cyl("tension", [.475, cy+.08, 0], .013, .19, DARK),
                                        cyl("nut", [.475, cy+.175, 0], .025, .025, STEEL),
                                        box("top_block", [0, cy+.455, 0], [.18, .05, .15], FRAME, round=.15),
                                        box("foot", [.29, .05, 0], [.20, .10, .17], FRAME, round=.1, mirror="x"),
                                        box("leg", [.27, .14, 0], [.11, .18, .11], FRAME, mirror="x")], at=[0, 0, .34])], mirror="z")
    rails = [box("rail", [.245, cy+.325, 0], [.075, .075, .64], HULL, round=.2, mirror="x"),
             box("skid", [.30, .045, 0], [.09, .06, .76], HULL_D, round=.2, mirror="x")]
    port = [zring("port_ring", .755, .81, .23, .15, HULL_D, at=[0, cy, 0]), zring("port_mid", .76, .80, .13, .085, STEEL, at=[0, cy, 0]),
            cyl("port_back", [0, cy, .77], .16, .03, DARK, axis="z"),
            grp("port_bolts", [cyl("nut", [0, 0, 0], .016, .03, STEEL, axis="z")], at=[0, cy, .81], repeat=rad(10, .19, "z")),
            cyl("rear_fill", [0, cy, -.785], .12, .05, HULL_D, axis="z", round=.2), cyl("rear_plug", [0, cy, -.815], .06, .04, STEEL, axis="z", round=.2),
            cyl("valve_body", [0, cy+.425, .54], .045, .09, HULL_D, round=.2), cyl("valve_stem", [0, cy+.49, .54], .015, .06, STEEL),
            torus("valve_wheel", .07, .014, "y", ACCENT, at=(0, cy+.52, .54)), box("valve_spoke", [0, cy+.52, .54], [.14, .016, .022], ACCENT),
            gauge("gauge", [0, cy+.29, .715], .06)]
    acc = [cyl("hub", [0, cy, .80], .06, .06, ACCENT, axis="z", round=.3),
           skin("side_tags", box("tag", [R, cy-.02, -.05], [.1, .07, .24], ACCENT), R, [0, cy, 0], ACCENT, mirror="x")]
    return ("Strapped fuel tank. Blue drum along z with two white domed end caps, two flat-sided straps with buckles joined by top rails, standing on a "
            "skid cradle (base y=0); round bolted port with orange hub on the front dome, filler plug on the rear.",
            [L("Hull", [drum, cap], .45, .6), L("Frame", [strap, *rails], .6, .7), L("Metal", port, .35, 1), L("Accent", acc, .6, 0)])


def canister():
    R, cy = .30, .325
    body = grp("capsule", [zl("shell", [[.20, -.74], [.245, -.715], [.285, -.64], [R, -.54], [R, -.2], [R, .2], [R, .54], [.285, .64], [.245, .715], [.20, .74]], WHITE, at=[0, cy, 0]),
                           cyl("seams", [0, cy, .545], .6, .015, FRAME, axis="z", mode="seam", blend=.008), cyl("seams_r", [0, cy, -.545], .6, .015, FRAME, axis="z", mode="seam", blend=.008),
                           box("hatch", [R, cy, .02], [.2, .20, .36], FRAME, mode="seam", blend=.008),
                           cyl("face_well", [0, cy, .76], .165, .12, HULL_D, axis="z", mode="sub")])
    bands = grp("bands", [zring("band", .34, .43, R+.022, R-.02, FRAME, at=[0, cy, 0]), zring("band_edge", .455, .475, R+.008, R-.02, STEEL, at=[0, cy, 0])], mirror="z")
    front = [zring("face_ring", .68, .72, .12, .08, HULL_L, at=[0, cy, 0]), cyl("face_hub", [0, cy, .70], .05, .05, STEEL, axis="z", round=.3),
             grp("face_bolts", [cyl("nut", [0, 0, 0], .013, .025, STEEL, axis="z")], at=[0, cy, .745], repeat=rad(10, .182, "z"))]
    tail = [zring("end_ring", -.875, -.82, .25, .19, BLUE_L, at=[0, cy, 0]), cyl("tail_neck", [0, cy, -.755], .11, .05, HULL_D, axis="z")]
    tail += [grp("struts", [box("strut", [0, 0, 0], [.05, .05, .13], STEEL)], at=[0, cy, -.775], repeat=rad(4, .218, "z"), rotate=None)]
    lugs = [box("spine", [0, cy+R, 0], [.15, .07, .66], HULL_D, round=.15),
            grp("hanger", [box("block", [0, cy+R+.055, 0], [.10, .08, .11], FRAME, round=.15), cyl("hole", [0, cy+R+.065, 0], .025, .3, DARK, axis="x", mode="sub")], at=[0, 0, .22], mirror="z")]
    acc = [grp("nose_stripe", [zring("s", .245, .295, R+.004, R-.03, BLUE_L, at=[0, cy, 0])], mirror="z"),
           skin("tags", box("tag", [R, cy+.02, .02], [.1, .05, .20], ACCENT), R, [0, cy, 0], ACCENT, mirror="x")]
    body["children"].append(grp("filler_well", [cyl("well", [R, 0, 0], .075, .07, HULL_D, axis="x")], at=[0, cy, -.17], rotate=[0, 0, 48], mode="sub"))
    filler = grp("filler", [cyl("cap", [R-.025, 0, 0], .052, .035, STEEL, axis="x", round=.15), box("grip", [R-.006, 0, 0], [.018, .022, .08], DARK)], at=[0, cy, -.17], rotate=[0, 0, 48])
    return ("Drop canister. Smooth white capsule along z with two dark bands, dished nose face with bolt ring, blue tail ring on four struts, "
            "a top spine with two pierced hanger lugs that hook under a wing or hull. Lowest point at y=0.",
            [L("Hull", [body, *front, filler], .4, .5), L("Frame", [bands, *lugs], .6, .7), L("Accent", [*tail, *acc], .5, 0)])


def chamber():
    R, cy = .38, .62
    vessel = grp("vessel", [cyl("drum", [0, cy, -.04], R, .50, HULL, axis="z"), cyl("weld", [0, cy, -.04], .6, .016, DARK, axis="z", mode="seam", blend=.008)])
    cover = grp("cover", [zc("flange", .17, .31, .48, HULL_L, round=.08), zc("flange_seam", .235, .25, .7, DARK, mode="seam", blend=.01),
                          zc("dish", .25, .45, .355, HULL_D, mode="sub"), zring("dish_lip", .29, .335, .385, .35, HULL_L),
                          grp("spokes", [box("spoke", [0, 0, .275], [.72, .065, .065], HULL_L, round=.2, rotate=[0, 0, a]) for a in (45, -45)]),
                          zc("hub", .24, .34, .105, HULL_L, round=.15),
                          grp("bolts", [zc("washer", .30, .325, .036, FRAME), zc("nut", .31, .355, .022, STEEL)], repeat=rad(10, .432, "z"))], at=[0, cy, 0])
    rear = grp("rear", [zc("flange", -.37, -.25, .46, HULL_L, round=.08), zc("boss", -.41, -.35, .26, HULL_D, round=.1),
                        grp("bolts", [zc("nut", -.415, -.36, .032, STEEL)], repeat=rad(10, .40, "z"))], at=[0, cy, 0])
    neck = grp("top_neck", [cyl("tube", [0, cy+R+.05, 0], .125, .16, HULL), cyl("flange", [0, cy+R+.14, 0], .19, .065, HULL_L, round=.1),
                            cyl("bore", [0, cy+R+.14, 0], .10, .2, DARK, axis="y", mode="sub"),
                            grp("bolts", [cyl("nut", [0, 0, 0], .018, .025, STEEL)], at=[0, cy+R+.175, 0], repeat=rad(8, .152))], at=[0, 0, -.04])
    def port(n, x):
        return grp(n, [cyl("tube", [R+.02, cy, -.04], .15, .12, HULL, axis="x"), cyl("rim", [R+.10, cy, -.04], .175, .065, HULL_L, axis="x", round=.15),
                       cyl("bore", [R+.12, cy, -.04], .11, .12, DARK, axis="x", mode="sub"), cyl("lens", [R+.065, cy, -.04], .085, .03, GLASS, axis="x")], mirror=x)
    stand = [box("base", [0, .035, -.04], [.66, .07, .50], HULL_D, round=.1),
             grp("saddle", [box("web", [0, .20, -.04], [.48, .30, .30], FRAME, round=.05), cyl("seat", [0, cy, -.04], R-.012, .6, FRAME, axis="z", mode="sub"),
                            box("window", [0, .15, -.04], [.18, .09, .5], FRAME, mode="sub", round=.3)]),
             cyl("anchor", [.28, .08, -.04], .025, .03, STEEL, mirror="x", repeat=lin(nz=2, sz=.36))]
    latch = [box("hinge_leaf", [-.475, cy, .315], [.11, .24, .04], HULL_D, round=.2), cyl("hinge_barrel", [-.525, cy, .325], .032, .30, STEEL, round=.15),
             box("keeper", [.475, cy, .325], [.09, .10, .07], HULL_D, round=.2)]
    acc = [cyl("hub_cap", [0, cy, .35], .055, .045, RED, axis="z", round=.3),
           {"name": "lever", "brush": "cylinder", "from": [.49, cy, .365], "to": [.54, cy-.24, .39], "radius": .022, "round": 1, "color": RED, "blend": 0}]
    dial = [cyl("gauge_stem", [.27, cy+.36, -.04], .022, .22, STEEL), gauge("gauge", [.27, cy+.49, -.065], .07)]
    return ("Pressure chamber. Short round vessel lying along z on a saddle base (base y=0): a ten-bolt front cover with four spokes in a dished "
            "face and a red hub, plain bolted rear flange, bolted neck flange on top, a glazed side port on +x.",
            [L("Hull", [vessel, cover, rear, neck, port("port", None), *latch, *dial], .45, .7), L("Frame", stand, .6, .7), L("Accent", acc, .6, 0)])


def bottles():
    r, bx, bz = .125, .17, .20
    bottle = grp("bottles", [grp("bottle", [yl("shell", [[0, -.50], [.08, -.485], [.115, -.45], [r, -.38], [r, 0], [r, .18], [.11, .27], [.07, .32], [.042, .345], [.04, .37]], HULL_L),
                                            cyl("weld", [0, -.36, 0], .2, .012, DARK, mode="seam", blend=.006)], at=[bx, 0, bz])], mirror="x")
    straps = grp("straps", [grp("strap", [yring("hoop", -.033, .033, r+.018, r-.012, HULL_D, at=[bx, 0, bz]),
                                          box("lug", [bx, 0, bz-r-.02], [.10, .066, .09], HULL_D, round=.1),
                                          box("buckle", [bx, 0, bz+r+.02], [.075, .085, .035], STEEL, round=.2),
                                          cyl("screw", [bx, 0, bz+r+.04], .016, .02, DARK, axis="z")], at=[0, y, 0]) for y in (-.28, .10)], mirror="x")
    frame = [box("rail", [.21, -.08, .025], [.07, .74, .05], HULL_D, round=.1, mirror="x"),
             box("bar", [0, -.28, .03], [.50, .08, .06], HULL_D, round=.1), box("bar_up", [0, .10, .03], [.50, .08, .06], HULL_D, round=.1),
             box("spine", [0, .10, .025], [.08, .92, .05], HULL_D, round=.1),
             grp("handle", [box("loop", [0, .585, .025], [.24, .10, .045], HULL_D, round=.3), box("window", [0, .583, .025], [.16, .042, .2], HULL_D, mode="sub", round=.3)]),
             bolt("bolts", [.21, .25, .05], mirror="x")]
    heads = grp("valves", [grp("head", [cyl("collar", [0, .365, 0], .058, .035, FRAME, round=.15), cyl("block", [0, .425, 0], .048, .10, STEEL, round=.15),
                                        cyl("stem", [0, .49, 0], .016, .05, STEEL), torus("wheel", .06, .014, "y", RED, at=(0, .52, 0)),
                                        box("spoke", [0, .52, 0], [.12, .016, .022], RED), box("spoke2", [0, .52, 0], [.022, .016, .12], RED),
                                        cyl("hub", [0, .53, 0], .022, .025, STEEL)], at=[bx, 0, bz])], mirror="x")
    metal = [heads, cyl("cross", [0, .43, bz], .024, .34, STEEL, axis="x"), cyl("tee", [0, .43, bz], .042, .09, HULL_D, axis="x", round=.15),
             cyl("union", [.07, .43, bz], .033, .03, BRONZE, axis="x", mirror="x"),
             cyl("gauge_stem", [0, .485, bz], .016, .08, STEEL), gauge("gauge", [0, .545, bz-.025], .045),
             pipe("feed", [(-.21, .425, bz), (-.29, .425, bz), (-.29, -.08, bz), (-.29, -.08, .04)], .022, .06, BRONZE),
             box("feed_lug", [-.26, -.08, .035], [.11, .08, .05], HULL_D)]
    acc = [grp("shoulders", [yring("band", .19, .235, r+.004, r-.03, RED, at=[bx, 0, bz])], mirror="x"),
           skin("tags", box("tag", [bx, -.09, bz+r], [.08, .11, .05], YELLOW), r, [bx, -.09, bz], YELLOW, axis="y", mirror="x")]
    return ("Gas bottle pair for a wall or hull: back frame flat on z=0 (centred on the origin). Two domed bottles held by buckled straps, a valve head with "
            "red hand wheel on each, a cross pipe with tee and gauge between them, and a feed pipe from the left valve down into the frame.",
            [L("Hull", [bottle], .45, .7), L("Frame", [straps, *frame], .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, list) else x


if __name__ == "__main__":
    types = {"tank_horizontal": horizontal, "tank_reactor": reactor, "tank_scrubber": scrubber, "tank_strapped": strapped,
             "canister_smooth": canister, "pressure_chamber": chamber, "bottles_gas_pair": bottles}
    for t in sys.argv[1:] or types:
        d = TANKS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump(clean({"about": about, "layers": layers}), open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
