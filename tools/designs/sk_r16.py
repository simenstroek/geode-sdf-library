"""Batch R16: sk_16 reworked to the FORM RULES (welded pressure vessels, crisp fittings, no decals). Usage: python tools/designs/sk_r16.py [type ...]  (writes the next candidate of each)."""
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


def weld(n, r, at, axis, c, **k):
    """Weld bead: a fine ring half sunk in the shell, filleted to it."""
    return grp(n, [torus("bead", r, .007, axis, c, at=at)], blend=.006, **k)
def pad(n, R, centre, axis, at, size, c, **k):
    """Reinforcing pad: the part of a shell 1 cm proud of radius R that lies inside the box."""
    return grp(n, [cyl("skin", centre, R+.01, 2, c, axis=axis), box("cut", at, size, c, mode="intersect", round=.15)], blend=.003, **k)
def wheel(n, at, r, axis="y"):
    """Cast handwheel: rim, spokes and hub in one piece, the nut separate."""
    other = {"y": ([2*r, .2*r, .22*r], [.22*r, .2*r, 2*r], [0, .1*r, 0]), "z": ([2*r, .2*r, .22*r], [.2*r, 2*r, .22*r], [0, 0, .17*r])}[axis]
    return grp(n, [grp("cast", [torus("rim", r, .16*r, axis, ACCENT), box("spoke_a", [0, 0, 0], other[0], ACCENT, round=.4, blend=.07*r),
                                box("spoke_b", [0, 0, 0], other[1], ACCENT, round=.4, blend=.07*r),
                                cyl("hub", [0, 0, 0], .28*r, .34*r, ACCENT, axis=axis, round=.15, blend=.07*r)]),
                   cyl("nut", other[2], .14*r, .2*r, STEEL, axis=axis, round=.2)], at=at)


def horizontal():
    R, cy = .32, .46
    neck = lambda n, z, h: cyl(n, [0, cy+R+h/2-.03, z], .085, h+.06, HULL_L, blend=.015)
    saddle = grp("saddles", [grp("saddle", [
        box("web", [0, .20, 0], [.60, .34, .09], FRAME, round=.05),
        box("foot", [0, .03, 0], [.76, .06, .16], FRAME, round=.1, blend=.015),
        cyl("seat", [0, cy, 0], R-.012, .4, FRAME, axis="z", mode="sub"),
        box("window", [.17, .15, 0], [.13, .11, .3], FRAME, mode="sub", round=.3, mirror="x")], at=[0, 0, .40])], mirror="z", blend=.012)
    vessel = grp("vessel", [
        zl("shell", [[0, -.74], [.17, -.72], [.27, -.66], [R, -.53], [R, -.2], [R, .2], [R, .53], [.27, .66], [.17, .72], [0, .74]], HULL_L, at=[0, cy, 0]),
        weld("weld_f", R, [0, cy, .53], "z", HULL_L), weld("weld_r", R, [0, cy, -.53], "z", HULL_L),
        grp("pads", [grp("pos", [pad("pad", R, [0, cy, 0], "z", [0, cy-.26, 0], [.70, .30, .17], HULL)], at=[0, 0, .40])], mirror="z", blend=.003),
        saddle,
        neck("neck_front", .2, .09), neck("neck_rear", -.2, .06),
        cyl("manhole_neck", [0, cy+.05, -.715], .15, .085, HULL, axis="z", round=.08, blend=.022),
        cyl("port_boss", [0, cy, .745], .095, .07, HULL, axis="z", round=.1, blend=.016),
        cyl("drain_boss", [0, cy-.19, -.685], .05, .08, HULL, axis="z", blend=.01)])
    flanges = [grp(f"cap_{n}", [cyl("cap", [0, cy+R+h, z], .115, .045, HULL_D, round=.12), cyl("plug", [0, cy+R+h+.033, z], .05, .03, STEEL, round=.2),
                                grp("nuts", [cyl("nut", [0, 0, 0], .012, .022, STEEL)], at=[0, cy+R+h+.027, z], repeat=rad(6, .083))]) for n, z, h in (("front", .2, .09), ("rear", -.2, .06))]
    strap = grp("straps", [grp("strap", [zring("band", -.035, .035, R+.024, R-.02, FRAME, at=[0, cy, 0]),
                                        box("buckle", [R+.03, cy+.06, 0], [.05, .13, .10], STEEL, round=.2, mirror="x"),
                                        cyl("screw", [R+.055, cy+.06, 0], .018, .03, DARK, axis="x", mirror="x")], at=[0, 0, .40])], mirror="z")
    metal = [*flanges, valve("valve", [0, cy+R+.11, .2], .085, ACCENT),
             cyl("stand", [0, cy+R+.01, 0], .022, .08, STEEL), gauge("gauge", [0, cy+R+.09, -.01], .075),
             cyl("union", [0, cy, .79], .058, .05, STEEL, axis="z", round=.15),
             pipe("hose", [(0, cy, .80), (0, cy, .875), (0, .14, .875), (0, .14, .44)], .032, .09, BRONZE),
             cyl("manhole_lid", [0, cy+.05, -.766], .13, .028, HULL_D, axis="z", round=.12),
             grp("manhole_bolts", [cyl("nut", [0, 0, 0], .014, .022, STEEL, axis="z")], at=[0, cy+.05, -.784], repeat=rad(8, .10, "z")),
             cyl("drain_pipe", [0, cy-.19, -.74], .028, .07, STEEL, axis="z"),
             wheel("drain_wheel", [0, cy-.19, -.775], .055, "z")]
    return ("Horizontal gas tank. A welded pressure vessel along z: domed heads welded to the shell, two nozzles, a manway and port bosses grown out of it, "
            "two saddle cradles welded on through reinforcing pads (base y=0), a crisp strap over each. Bolted caps, hand valve, gauge and manway lid; "
            "front port whose hose runs down through two elbows into the front saddle. Stands on a deck or hull.",
            [L("Hull", [vessel], .45, .7), L("Frame", [strap], .6, .7), L("Metal", metal, .35, 1)])


def reactor():
    R = .30
    leg = grp("leg", [{"name": "strut", "brush": "cylinder", "from": [.24, .54, 0], "to": [.40, .03, 0], "radius": .038, "color": HULL, "blend": 0},
                      pad("pad", R, [0, .52, 0], "y", [R, .515, 0], [.14, .15, .13], HULL_L),
                      cyl("foot", [.405, .022, 0], .08, .044, HULL, round=.1, blend=.012)])
    pot = grp("vessel", [
        yl("pot", [[0, .30], [.14, .315], [.25, .37], [R, .47], [R, .6], [R, .9], [R, 1.12]], HULL),
        weld("weld_low", R, [0, .475, 0], "y", HULL),
        grp("legs", [leg], repeat=rad(3, 0), rotate=[0, 90, 0], blend=.012),
        torus("brace", .335, .018, "y", HULL, at=(0, .26, 0)),
        yring("flange_neck", 1.07, 1.13, .355, .25, HULL_L),
        cyl("nozzle_side", [.305, .70, 0], .062, .07, HULL, axis="x", round=.1, blend=.012),
        cyl("nozzle_sight_top", [.12, .975, .29], .034, .09, HULL, axis="z", blend=.008),
        cyl("nozzle_sight_low", [.12, .715, .29], .034, .09, HULL, axis="z", blend=.008),
        cyl("nozzle_gauge", [-.09, .98, .29], .035, .06, HULL, axis="z", blend=.008),
        cyl("nozzle_drain", [0, .29, 0], .06, .07, HULL, blend=.012)])
    pot["children"][3]["blend"] = .006
    lid = grp("lid", [yl("dome", [[.305, 1.14], [.30, 1.20], [.25, 1.29], [.16, 1.35], [0, 1.37]], HULL_L),
                      yring("flange_up", 1.14, 1.19, .355, .25, HULL_L, blend=.01),
                      cyl("neck", [0, 1.385, 0], .08, .08, HULL_L, blend=.014)])
    clamps = grp("clamps", [grp("clamp", [box("jaw", [0, 1.132, 0], [.11, .17, .085], FRAME, round=.1),
                                          box("mouth", [-.045, 1.132, 0], [.07, .125, .2], FRAME, mode="sub"),
                                          cyl("screw", [.015, 1.235, 0], .016, .06, STEEL), cyl("handle", [.015, 1.265, 0], .012, .09, STEEL, axis="z")])],
                 repeat=rad(6, .375), rotate=[0, 30, 0])
    metal = [pipe("overhead", [(0, 1.40, 0), (0, 1.62, 0), (.50, 1.62, 0), (.50, .70, 0), (.33, .70, 0)], .048, .11, HULL_L),
             cyl("union", [.50, 1.12, 0], .068, .09, STEEL, round=.15),
             cyl("tee", [.50, 1.12, .05], .03, .07, STEEL, axis="z"), wheel("wheel", [.50, 1.12, .11], .07, "z"),
             cyl("drain", [0, .255, 0], .045, .03, STEEL), cyl("drain_cap", [0, .23, 0], .075, .035, FRAME, round=.2),
             gauge("gauge", [-.09, .98, R+.01], .07), cyl("sight_cap", [.12, .975, .345], .03, .03, STEEL, axis="z"),
             cyl("fit_top", [.12, .975, .325], .048, .04, STEEL, round=.2), cyl("fit_low", [.12, .715, .325], .048, .04, STEEL, round=.2)]
    glass = [cyl("sight", [.12, .845, .325], .03, .23, GLASS)]
    return ("Process vessel. A welded pot: dished bottom, three splayed legs welded on through pads and tied by a ring (base y=0), nozzles grown out of the shell, "
            "a domed lid cast with its flange and neck, held by six screw clamps. Overhead pipe from the lid neck over and down into the side through three "
            "elbows with a hand valve; gauge and sight tube on the front, drain underneath.",
            [L("Hull", [pot, lid], .45, .7), L("Frame", [clamps], .6, .7), L("Metal", metal, .35, 1), L("Glass", glass, .1, 0)])


def scrubber():
    R = .31
    vessel = grp("vessel", [
        yl("shell", [[R, .14], [R, .5], [R, .9], [R, 1.04], [.28, 1.13], [.21, 1.20], [.12, 1.23]], HULL_L),
        weld("weld_low", R, [0, .26, 0], "y", HULL_L), weld("weld_top", R, [0, 1.035, 0], "y", HULL_L),
        yring("foot_ring", .11, .18, R+.016, .2, HULL, blend=.012),
        cyl("waist", [0, .09, 0], .25, .09, HULL, blend=.014),
        cyl("plinth", [0, .03, 0], .29, .06, HULL, round=.08, blend=.012),
        cyl("tube", [0, 1.32, 0], .16, .24, HULL_L, blend=.028),
        yring("lip", 1.40, 1.47, .185, .12, HULL_L, blend=.004),
        cyl("mouth", [0, 1.40, 0], .125, .3, DARK, mode="sub"),
        cyl("nozzle_top", [.25, 1.15, 0], .072, .10, HULL_L, axis="x", round=.1, blend=.016),
        cyl("nozzle_flank", [.305, .66, 0], .075, .07, HULL_L, axis="x", round=.1, blend=.014),
        cyl("nozzle_gauge", [0, 1.075, .27], .038, .07, HULL_L, axis="z", blend=.01),
        pad("cover_frame", R, [0, .655, 0], "y", [0, .655, -R], [.28, .35, .16], HULL)])
    cover = skin("cover", box("plate", [0, .655, -R], [.22, .29, .16], HULL_D, round=.12), R+.022, [0, .655, 0], HULL_D, axis="y")
    bands = grp("bands", [grp("band", [yring("hoop", -.04, .04, R+.026, R-.03, FRAME),
                                       grp("closure", [box("ear", [.032, 0, R+.04], [.035, .10, .06], STEEL, round=.15, mirror="x"),
                                                      cyl("bolt", [0, 0, R+.052], .016, .13, DARK, axis="x")], rotate=[0, 48, 0])], at=[0, y, 0]) for y in (.40, .91)])
    metal = [pipe("side_bend", [(.31, 1.15, 0), (.46, 1.15, 0), (.46, .66, 0), (.35, .66, 0)], .055, .07, HULL),
             cyl("union", [.46, .90, 0], .078, .10, STEEL, round=.15),
             gauge("gauge", [0, 1.075, .30], .065),
             grp("bolts_back", [cyl("nut", [.08, 0, -R-.018], .016, .022, STEEL, axis="z", mirror="x")], at=[0, .655, 0], repeat=lin(ny=2, sy=.22))]
    return ("Upright filter tank. One welded vessel: shell with a domed shoulder, flared intake neck grown out of it, skirt ring and waisted base welded on "
            "(base y=0), nozzles for the side pipe and gauge. Two bolted clamp bands, a fat side pipe from the shoulder down into the flank, a bolted access cover on the back.",
            [L("Hull", [vessel, cover], .45, .7), L("Frame", [bands], .6, .7), L("Metal", metal, .35, 1)])


def strapped():
    R, cy = .36, .50
    vessel = grp("vessel", [
        cyl("shell", [0, cy, 0], R, 1.04, BLUE_L, axis="z"),
        grp("heads", [zl("dome", [[R, .46], [.378, .52], [.38, .60], [.355, .675], [.29, .73], [.18, .764], [0, .775]], WHITE),
                      weld("weld", R+.004, [0, 0, .50], "z", WHITE)], at=[0, cy, 0], mirror="z", blend=.012),
        cyl("port_boss", [0, cy, .765], .24, .05, WHITE, axis="z", round=.2, blend=.025),
        cyl("fill_boss", [0, cy, -.775], .12, .06, WHITE, axis="z", round=.15, blend=.018),
        cyl("valve_nozzle", [0, cy+.385, .54], .048, .07, WHITE, round=.1, blend=.012),
        cyl("gauge_nozzle", [0, cy+.29, .71], .032, .08, WHITE, axis="z", blend=.008)])
    strap = grp("straps", [grp("strap", [grp("saddle", [
                                            grp("hoop", [zc("o", -.05, .05, .45, HULL_D, round=.1), box("flat", [0, .02, 0], [.94, .86, .2], HULL_D, mode="intersect", round=.05),
                                                         zc("i", -.1, .1, R-.004, HULL_D, mode="sub")], at=[0, cy, 0]),
                                            box("leg", [.27, .14, 0], [.11, .18, .11], HULL_D, mirror="x", blend=.014),
                                            box("foot", [.29, .05, 0], [.20, .10, .17], HULL_D, round=.1, mirror="x", blend=.014),
                                            box("top_block", [0, cy+.445, 0], [.18, .06, .12], HULL_D, round=.15, blend=.012)]),
                                        box("ears", [.47, cy+.08, 0], [.055, .03, .12], STEEL, round=.2, repeat=lin(ny=2, sy=.11)),
                                        cyl("tension", [.475, cy+.08, 0], .013, .19, DARK),
                                        cyl("nut", [.475, cy+.175, 0], .025, .025, STEEL)], at=[0, 0, .34])], mirror="z")
    rails = [box("rail", [.245, cy+.325, 0], [.075, .075, .64], HULL, round=.2, mirror="x"),
             box("skid", [.30, .045, 0], [.09, .06, .76], HULL_D, round=.2, mirror="x")]
    port = [zring("port_ring", .775, .812, .22, .15, HULL_D, at=[0, cy, 0]), zring("port_mid", .775, .805, .13, .085, STEEL, at=[0, cy, 0]),
            cyl("port_back", [0, cy, .78], .09, .024, DARK, axis="z"), cyl("hub", [0, cy, .80], .058, .045, STEEL, axis="z", round=.3),
            grp("port_bolts", [cyl("nut", [0, 0, 0], .016, .026, STEEL, axis="z")], at=[0, cy, .818], repeat=rad(10, .186, "z")),
            cyl("rear_plug", [0, cy, -.815], .07, .03, STEEL, axis="z", round=.2),
            cyl("valve_body", [0, cy+.43, .54], .042, .05, HULL_D, round=.2), cyl("valve_stem", [0, cy+.485, .54], .015, .07, STEEL),
            wheel("valve_wheel", [0, cy+.52, .54], .07),
            gauge("gauge", [0, cy+.29, .745], .06)]
    return ("Strapped fuel tank. A welded blue drum along z with two white domed heads, port bosses and nozzles grown out of them; two flat-sided strap "
            "cradles with welded legs and feet, tensioned by bolts and joined by rails, on a skid (base y=0). Round bolted port on the front dome, filler plug on the rear.",
            [L("Hull", [vessel], .45, .6), L("Frame", [strap, *rails], .6, .7), L("Metal", port, .35, 1)])


def canister():
    R, cy = .30, .325
    filler = dict(at=[0, cy, -.17], rotate=[0, 0, 48])
    body = grp("capsule", [
        zl("shell", [[.20, -.74], [.245, -.715], [.285, -.64], [R, -.54], [R, -.2], [R, .2], [R, .54], [.285, .64], [.245, .715], [.20, .74]], WHITE, at=[0, cy, 0]),
        grp("welds", [weld("weld", R-.002, [0, cy, .535], "z", WHITE)], mirror="z"),
        grp("filler_boss", [cyl("boss", [R-.005, 0, 0], .085, .05, WHITE, axis="x", round=.1)], blend=.014, **filler),
        box("spine", [0, cy+R-.005, 0], [.15, .07, .66], WHITE, round=.25, blend=.018),
        grp("hanger", [box("block", [0, cy+R+.055, 0], [.10, .09, .11], FRAME, round=.15)], at=[0, 0, .22], mirror="z", blend=.016),
        cyl("tail_neck", [0, cy, -.755], .11, .06, WHITE, axis="z", blend=.022),
        cyl("face_well", [0, cy, .76], .165, .12, HULL_D, axis="z", mode="sub"),
        cyl("cap_well", [R+.02, 0, 0], .06, .05, HULL_D, axis="x"),
        cyl("hole", [0, cy+R+.065, .22], .025, .3, DARK, axis="x", mode="sub", mirror="z")])
    well = body["children"][-2]
    body["children"][-2] = grp("cap_well", [well], mode="sub", **filler)
    bands = grp("bands", [zring("band", .34, .43, R+.022, R-.02, FRAME, at=[0, cy, 0])], mirror="z")
    front = [zring("face_ring", .68, .72, .12, .08, HULL_L, at=[0, cy, 0]), cyl("face_hub", [0, cy, .70], .05, .05, STEEL, axis="z", round=.3),
             grp("face_bolts", [cyl("nut", [0, 0, 0], .013, .025, STEEL, axis="z")], at=[0, cy, .745], repeat=rad(10, .182, "z"))]
    tail = grp("tail", [zring("end_ring", -.875, -.82, .25, .19, BLUE_L, at=[0, cy, 0]),
                        grp("struts", [box("strut", [0, 0, 0], [.05, .05, .13], BLUE_L, blend=0)], at=[0, cy, -.775], repeat=rad(4, .218, "z"), blend=.012)])
    cap = grp("filler", [cyl("cap", [R-.012, 0, 0], .05, .035, STEEL, axis="x", round=.15), box("grip", [R+.008, 0, 0], [.018, .022, .08], STEEL, round=.3)], **filler)
    return ("Drop canister. A welded white capsule along z: heads welded to the shell, filler boss, hanger spine and two pierced lugs and the tail neck all grown "
            "out of it; two crisp stiffening bands, dished nose face with bolt ring, blue tail ring welded on four struts. The lugs hook under a wing or hull. Lowest point at y=0.",
            [L("Hull", [body, tail, *front], .4, .5), L("Frame", [bands], .6, .7), L("Metal", [cap], .35, 1)])


def chamber():
    R, cy = .38, .62
    z = -.04
    saddle = grp("saddle", [box("web", [0, .20, z], [.48, .30, .28], HULL_D, round=.05),
                            box("base", [0, .035, z], [.66, .07, .50], HULL_D, round=.1, blend=.022),
                            cyl("seat", [0, cy, z], R-.012, .6, HULL_D, axis="z", mode="sub"),
                            box("window", [0, .15, z], [.18, .09, .5], HULL_D, mode="sub", round=.3)])
    saddle["blend"] = .018
    port = lambda n, x: grp(n, [cyl("tube", [R+.02, cy, z], .15, .12, HULL, axis="x")], mirror=x, blend=.02)
    vessel = grp("vessel", [
        cyl("drum", [0, cy, z], R, .50, HULL, axis="z"),
        weld("weld", R, [0, cy, z], "z", HULL),
        pad("pad", R, [0, cy, z], "z", [0, cy-.33, z], [.56, .28, .34], HULL_L),
        saddle,
        cyl("neck", [0, cy+R+.05, z], .125, .16, HULL, blend=.022),
        port("port", None),
        cyl("gauge_boss", [.27, cy+.27, z], .035, .06, HULL, blend=.01)])
    cover = grp("cover", [zc("flange", .17, .31, .48, HULL_L, round=.08), zc("flange_seam", .235, .25, .7, DARK, mode="seam", blend=.01),
                          zc("dish", .25, .45, .355, HULL_D, mode="sub"), zring("dish_lip", .29, .335, .385, .35, HULL_L),
                          grp("spider", [box("spoke", [0, 0, .272], [.72, .065, .06], HULL_L, round=.2, rotate=[0, 0, 45]),
                                         box("spoke_b", [0, 0, .272], [.72, .065, .06], HULL_L, round=.2, rotate=[0, 0, -45], blend=.018),
                                         zc("hub", .24, .34, .105, HULL_L, round=.15, blend=.016)]),
                          grp("bolts", [zc("washer", .30, .325, .036, FRAME), zc("nut", .31, .355, .022, STEEL)], repeat=rad(10, .432, "z"))], at=[0, cy, 0])
    rear = grp("rear", [zc("flange", -.37, -.25, .46, HULL_L, round=.08),
                        zl("head", [[0, -.445], [.14, -.435], [.25, -.41], [.31, -.36]], HULL_L),
                        grp("bolts", [zc("nut", -.39, -.35, .032, STEEL)], repeat=rad(10, .40, "z"))], at=[0, cy, 0])
    rear["children"][1]["blend"] = .016
    top = [cyl("flange", [0, cy+R+.14, z], .19, .065, HULL_L, round=.1), cyl("bore", [0, cy+R+.14, z], .10, .2, DARK, mode="sub")]
    top = grp("top_flange", [*top, grp("bolts", [cyl("nut", [0, 0, 0], .018, .025, STEEL)], at=[0, cy+R+.175, z], repeat=rad(8, .152))])
    sideport = grp("side_port", [cyl("rim", [R+.10, cy, z], .175, .065, HULL_L, axis="x", round=.15),
                                 cyl("bore", [R+.12, cy, z], .11, .12, DARK, axis="x", mode="sub")])
    stand = [cyl("anchor", [.28, .08, z], .025, .03, STEEL, mirror="x", repeat=lin(nz=2, sz=.36))]
    latch = [box("hinge_leaf", [-.475, cy, .315], [.11, .24, .04], HULL_D, round=.2), cyl("hinge_barrel", [-.525, cy, .325], .032, .30, STEEL, round=.15),
             box("keeper", [.475, cy, .325], [.09, .10, .07], HULL_D, round=.2)]
    lever = grp("lever", [{"name": "arm", "brush": "cylinder", "from": [.49, cy, .365], "to": [.54, cy-.24, .39], "radius": .022, "round": 1, "color": ACCENT, "blend": 0},
                          cyl("eye", [.49, cy, .362], .036, .04, ACCENT, axis="z", round=.2, blend=.012)])
    metal = [cyl("hub_cap", [0, cy, .35], .055, .045, STEEL, axis="z", round=.3), cyl("lens", [R+.085, cy, z], .112, .02, GLASS, axis="x"),
             cyl("gauge_stem", [.27, cy+.36, z], .022, .22, STEEL), gauge("gauge", [.27, cy+.49, -.065], .07), *stand]
    return ("Pressure chamber. A short welded vessel lying along z: side port, top neck and saddle base grown out of the drum (base y=0, pad under it), "
            "a dished blind head in the bolted rear flange, a ten-bolt front cover cast with four spokes and hub, hinged, with a lever catch; bolted neck "
            "flange on top, glazed side port on +x.",
            [L("Hull", [vessel, cover, rear, top, sideport, *latch], .45, .7), L("Metal", metal, .35, 1), L("Accent", [lever], .6, 0)])


def bottles():
    r, bx, bz = .125, .17, .20
    bottle = grp("bottles", [grp("bottle", [yl("shell", [[0, -.50], [.08, -.485], [.115, -.45], [r, -.38], [r, 0], [r, .18], [.11, .27], [.07, .32], [.042, .345], [.04, .37]], HULL_L),
                                            weld("weld_low", r-.002, [0, -.375, 0], "y", HULL_L), weld("weld_top", r-.002, [0, .18, 0], "y", HULL_L),
                                            cyl("collar", [0, .355, 0], .058, .04, HULL_L, round=.15, blend=.014)], at=[bx, 0, bz])], mirror="x")
    straps = grp("straps", [grp("strap", [yring("hoop", -.028, .028, r+.018, r-.012, FRAME, at=[bx, 0, bz]),
                                          box("lug", [bx, 0, bz-r-.02], [.10, .066, .09], FRAME, round=.1),
                                          box("buckle", [bx, 0, bz+r+.02], [.075, .085, .035], STEEL, round=.2),
                                          cyl("screw", [bx, 0, bz+r+.04], .016, .02, DARK, axis="z")], at=[0, y, 0]) for y in (-.28, .10)], mirror="x")
    weldment = grp("back_frame", [
        box("rail", [.21, -.08, .025], [.07, .74, .05], HULL_D, round=.1, mirror="x"),
        box("bar", [0, -.28, .03], [.50, .08, .06], HULL_D, round=.1, blend=.012), box("bar_up", [0, .10, .03], [.50, .08, .06], HULL_D, round=.1, blend=.012),
        box("spine", [0, .10, .025], [.08, .92, .05], HULL_D, round=.1, blend=.012),
        box("loop", [0, .585, .025], [.24, .10, .045], HULL_D, round=.3, blend=.014), box("window", [0, .583, .025], [.16, .042, .2], HULL_D, mode="sub", round=.3),
        box("feed_lug", [-.26, -.08, .035], [.11, .08, .05], HULL_D, round=.15, blend=.01),
        box("flat_back", [0, 0, -.1], [2, 2, .2], HULL_D, mode="sub")])
    heads = grp("valves", [grp("head", [grp("cast", [cyl("block", [0, .425, 0], .048, .10, STEEL, round=.15),
                                                     cyl("port", [-.05, .43, 0], .03, .05, STEEL, axis="x", blend=.008),
                                                     cyl("bonnet", [0, .477, 0], .028, .03, STEEL, round=.1, blend=.008)]),
                                        cyl("stem", [0, .50, 0], .016, .05, STEEL), wheel("wheel", [0, .525, 0], .06)], at=[bx, 0, bz])], mirror="x")
    tee = grp("tee", [cyl("run", [0, .43, bz], .042, .09, HULL_D, axis="x", round=.15), cyl("branch", [0, .475, bz], .024, .05, HULL_D, blend=.01)])
    metal = [heads, cyl("cross", [0, .43, bz], .024, .34, STEEL, axis="x"), tee,
             cyl("union", [.07, .43, bz], .033, .03, BRONZE, axis="x", mirror="x"),
             cyl("gauge_stem", [0, .50, bz], .016, .06, STEEL), gauge("gauge", [0, .545, bz-.025], .045),
             pipe("feed", [(-.21, .425, bz), (-.29, .425, bz), (-.29, -.08, bz), (-.29, -.08, .04)], .022, .06, BRONZE),
             bolt("bolts", [.21, .25, .05], mirror="x")]
    return ("Gas bottle pair for a wall or hull: welded back frame flat on z=0 (centred on the origin). Two welded domed bottles with their neck collars, "
            "held by buckled straps; a forged valve head with hand wheel on each, a cross pipe with tee and gauge between them, and a feed pipe from the left valve down into the frame.",
            [L("Hull", [bottle, weldment], .45, .7), L("Frame", [straps], .6, .7), L("Metal", metal, .35, 1)])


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
