"""Batch 02, scifi_kitbash engines. Usage: python tools/designs/sk_02.py  (writes the next candidate of each type)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import math
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *

ENG = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/engines"


# everything here runs along +z: discs, rings and turned profiles (r, z)
def zc(n, z0, z1, r, c, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
def zl(n, prof, c, **k):
    mid = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [0, 0, mid], [[r, z-mid] for r, z in prof], c, rotate=[90, 0, 0], **k)
def zring(n, z0, z1, ro, ri, c, **k):
    return grp(n, [zc("o", z0, z1, ro, c, round=.04), zc("i", z0-.05, z1+.05, ri, c, mode="sub")], **k)
def mount(r): return flange("mount_flange", r/1.7, t=.1, bolts=12)


def cut(n, at, size, c=DARK, **k): return box(n, at, size, c, mode="sub", **k)
def ycyl(n, at, r, h, c, **k): return cyl(n, at, r, h, c, **k)
def torus(n, R, r, axis, c, at=(0, 0, 0)): return {"preset": "torus", "name": n, "at": list(at), "major": R, "minor": r, "axis": axis, "color": c}
def bend(n, R, r, axis, centre, lo, hi, c):
    """Quarter ring: a torus at `centre` kept inside the box lo..hi (relative to the centre)."""
    return grp(n, [torus("ring", R, r, axis, c), box("quadrant", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")], at=centre)
def latch(n, at, **k): return box(n, at, [.035, .03, .07], STEEL, round=.3, **k)


def rocket():
    # pipe drawn at +y of its copy origin (radius rr): run, two quarter-ring elbows with collars, two stubs, a flange on each skin
    def pipe(n, rr, r, R, z0, z1, y0, y1, c, turn, count, couple):
        stub = lambda nm, y, z: cyl(nm, [0, (y-rr-R)/2, z], r, rr-R-y+.01, c)
        kids = [cyl("run", [0, 0, (z0+z1)/2], r, z1-z0-2*R+.02, c, axis="z"),
                bend("elbow_a", R, r, "x", [0, -R, z0+R], [-2*r, 0, -R-2*r], [2*r, R+2*r, 0], c),
                bend("elbow_b", R, r, "x", [0, -R, z1-R], [-2*r, 0, 0], [2*r, R+2*r, R+2*r], c),
                stub("stub_a", y0, z0), stub("stub_b", y1, z1),
                cyl("collar_a", [0, 0, z0+R], 1.3*r, .04, FRAME, axis="z"), cyl("collar_b", [0, 0, z1-R], 1.3*r, .04, FRAME, axis="z"),
                cyl("flange_a", [0, y0-rr+.03, z0], 1.7*r, .06, FRAME, round=.15), cyl("flange_b", [0, y1-rr+.03, z1], 1.7*r, .06, FRAME, round=.15),
                cyl("coupling", [0, 0, couple], 1.35*r, .10, HULL_L, axis="z", round=.15)]
        return grp(n, [grp("ring", kids, repeat=rad(count, rr, "z"))], rotate=[0, 0, turn])

    hull = [zc("powerhead", .18, .66, .50, HULL, round=.05),
            zc("head_seam", .30, .33, .7, DARK, mode="seam", blend=.008),
            cut("panels", [0, 0, .5], [.014, .12, .28], repeat=rad(10, .5, "z")),
            zc("chamber_collar", 1.16, 1.40, .53, HULL, round=.05), zc("collar_seam", 1.27, 1.29, .7, DARK, mode="seam", blend=.008),
            zring("band_a", .72, .82, .40, .3, HULL_L), zring("band_b", 1.00, 1.10, .40, .3, HULL_L),
            zring("head_band", .60, .70, .54, .3, HULL_L), zring("rear_band", .16, .24, .54, .3, HULL_L),
            grp("bell", [zl("throat_shell", [[.38, 1.34], [.44, 1.45], [.54, 1.60], [.585, 1.73]], BRONZE),
                         zl("shell", [[.575, 1.70], [.66, 1.95], [.70, 2.24]], HULL),
                         zl("bore", [[.20, 1.36], [.36, 1.45], [.49, 1.68], [.585, 1.95], [.62, 2.20], [.63, 2.34]], DARK, mode="sub")]),
            zring("lip", 2.14, 2.26, .73, .62, HULL_L), zring("stiffener", 1.76, 1.84, .66, .57, HULL_L),
            box("bell_ribs", [0, 0, 1.96], [.035, .05, .34], HULL_L, repeat=rad(16, .655, "z"), rotate=[-8, 0, 0])]
    frame = [zc("neck", .08, .2, .33, FRAME), zc("core", .6, 1.22, .34, FRAME),
             zring("heat_edge", 1.66, 1.70, .60, .50, FRAME),
             grp("lugs", [box("lug", [0, 0, 0], [.1, .08, .12], FRAME, round=.1)], at=[0, 0, 1.28], repeat=rad(8, .545, "z")),
             grp("channels_a", [box("rib", [0, 0, 0], [.022, .03, .28], FRAME, rotate=[-29, 0, 0])], at=[0, 0, 1.575], repeat=rad(24, .425, "z")),
             grp("channels_b", [box("rib", [0, 0, 0], [.024, .035, .50], FRAME, rotate=[-13.5, 0, 0])], at=[0, 0, 1.93], repeat=rad(24, .552, "z")),
             grp("turbopump", [zc("drum", .66, 1.12, .165, HULL), zc("cap_rear", .64, .70, .18, FRAME, round=.2), zc("cap_front", 1.08, 1.18, .12, STEEL, round=.2),
                               zring("drum_band", .86, .92, .185, .1, HULL_L), box("saddle", [0, -.16, .89], [.18, .16, .30], FRAME, round=.1)], at=[0, .52, 0])]
    metal = [mount(.56),
             pipe("feed_pipes", .69, .072, .12, .40, 1.29, .48, .51, STEEL, 45, 4, .68),
             pipe("fuel_lines", .66, .042, .08, .28, 1.20, .48, .51, BRONZE, 90, 2, .74),
             grp("valve", [cyl("body", [0, .69, .98], .105, .15, FRAME, axis="z", round=.3), cyl("stem", [0, .81, .98], .03, .14, STEEL),
                           torus("wheel", .09, .018, "y", ACCENT, at=(0, .88, .98)), box("spoke", [0, .88, .98], [.18, .022, .025], ACCENT)], rotate=[0, 0, 45]),
             zring("throat_ring", 1.43, 1.49, .385, .325, STEEL),
             grp("injector_plate", [zc("plate", 1.36, 1.43, .36, HULL_L),
                                    cut("holes_out", [0, 0, 1.43], [.04, .04, .06], repeat=rad(16, .26, "z")),
                                    cut("holes_in", [0, 0, 1.43], [.04, .04, .06], repeat=rad(8, .16, "z"))]),
             zl("injector_cone", [[.09, 1.42], [.065, 1.51], [0, 1.60]], STEEL),
             grp("lip_bolts", [cyl("nut", [0, 0, 0], .018, .03, STEEL, axis="z")], at=[0, 0, 2.26], repeat=rad(20, .675, "z"))]
    acc = [zring("mark", .38, .42, .512, .47, ACCENT)]
    return ("Piped rocket engine. Bolted mounting flange on z=0 (bore axis +z), powerhead drum, waist core with two bands and a turbopump drum on top, "
            "chamber collar and a thick-walled bell (heat-tinted throat section, cooling channels inside, injector plate). Four feed pipes and two fuel "
            "lines run flange to flange with collared elbows; a hand valve sits on one feed pipe.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def petal():
    tilt = 7.5
    def leaf(n, w, end, c):   # tapered plate, rounded tip disc, z relative to the petal middle
        r = w*.36
        return grp(n, [box("plate", [0, 0, (end-r-.42)/2], [w, .045, end-r+.42], c),
                       cut("taper", [w/2+.085, 0, -.04], [.2, .2, 1.1], c, rotate=[0, -2.6, 0], mirror="x"),
                       ycyl("tip", [0, 0, end-r], r, .045, c)])
    def cover(n, a):
        return grp(n, [grp("cover", [box("lid", [0, .595, .33], [.27, .06, .25], HULL_L, round=.08),
                                     box("lid_line", [0, .62, .33], [.21, .06, .19], DARK, mode="seam", blend=.008),
                                     latch("latch", [.07, .633, .43], mirror="x")])], rotate=[0, 0, a])
    hull = [zc("rear_drum", .08, .58, .60, HULL, round=.05),
            grp("slots", [box("slot", [0, 0, .33], [.03, .08, .34], DARK, repeat=rad(32, .6, "z")),
                          box("sides", [0, 0, .33], [1.6, .46, 1], DARK, mode="intersect")], mode="sub"),
            grp("steps", [box("s1", [0, .6, .14], [.34, .5, .1], DARK), box("s2", [0, .6, .28], [.18, .5, .2], DARK)], mode="seam", blend=.012),
            zc("drum_seam", .49, .51, .8, DARK, mode="seam", blend=.008),
            cover("cover_l", 42), cover("cover_r", -42),
            zring("actuator_ring", .56, .86, .76, .55, HULL_L),
            zc("ring_groove", .70, .73, .9, DARK, mode="seam", blend=.015),
            cut("ring_notch", [0, 0, .71], [.16, .08, .4], repeat=rad(5, .77, "z")),
            grp("inner_petals", [grp("turn", [grp("petal", [leaf("leaf", .17, .33, HULL_D), box("spine", [0, .022, -.08], [.022, .025, .62], HULL, round=.2)],
                                                  rotate=[tilt, 0, 0])], at=[0, 0, 1.79], repeat=rad(10, .485, "z"))], rotate=[0, 0, 18]),
            grp("outer_petals", [grp("petal", [leaf("leaf", .255, .45, HULL_L), box("spine", [0, .03, -.08], [.045, .035, .66], HULL, round=.3),
                                               box("root", [0, .025, -.37], [.2, .035, .08], HULL_D, round=.2)],
                                     rotate=[tilt, 0, 0])], at=[0, 0, 1.79], repeat=rad(10, .515, "z"))]
    frame = [zc("core", .5, 1.34, .42, FRAME),
             cyl("core_ribs", [0, 0, 1.08], .47, .05, FRAME, axis="z", repeat=lin(nz=3, sz=.11)),
             zc("nozzle_collar", 1.30, 1.44, .56, FRAME, round=.08),
             grp("liner", [zl("skin", [[.52, 1.38], [.47, 1.72], [.40, 2.14]], FRAME),
                           zl("bore", [[.22, 1.42], [.40, 1.55], [.39, 1.8], [.345, 2.18]], DARK, mode="sub")]),
             zc("flameholder", 1.40, 1.48, .25, DARK), zl("centre_cone", [[.12, 1.46], [.09, 1.6], [0, 1.74]], FRAME),
             grp("vanes", [box("vane", [0, 0, 0], [.02, .24, .05], FRAME)], at=[0, 0, 1.46], repeat=rad(10, .17, "z"))]
    eye_x = lambda n, y, z: [cyl(n, [0, y, z], .055, .11, FRAME, axis="x", round=.15), cyl(n+"_pin", [0, y, z], .024, .16, STEEL, axis="x")]
    metal = [mount(.66),
             grp("actuators", [box("foot", [0, 0, .87], [.14, .09, .05], FRAME, round=.1), *eye_x("eye_rear", 0, .92),
                               cyl("barrel", [0, 0, 1.06], .048, .22, STEEL, axis="z", round=.1),
                               cyl("gland", [0, 0, 1.18], .062, .06, FRAME, axis="z", round=.15),
                               {"name": "rod", "brush": "cylinder", "from": [0, 0, 1.17], "to": [0, -.075, 1.43], "radius": .028, "color": STEEL, "blend": 0},
                               *eye_x("eye_front", -.08, 1.43)], repeat=rad(5, .66, "z")),
             grp("hinges", [cyl("knuckle", [0, 0, 0], .032, .17, STEEL, axis="x", round=.15)], at=[0, 0, 1.40], repeat=rad(10, .565, "z")),
             zring("sync_ring", 1.20, 1.235, .50, .45, BRONZE)]
    light = [zring("glow", 1.45, 1.50, .345, .265, LIGHT)]
    acc = [grp("marks", [box("m", [0, 0, 0], [.12, .03, .05], ACCENT)], at=[0, 0, .62], repeat=rad(3, .76, "z"))]
    return ("Variable petal nozzle engine. Mounting flange on z=0, rear drum with stepped seams, two latched access covers and side cooling slots, "
            "actuator ring with five eyed rams, ten wide outer petals overlapping ten narrow inner ones, liner with glowing flame holder deep inside.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Light", light, .4, 0), L("Accent", acc, .6, 0)])


def pod():
    def zlx(n, x, prof, c): g = zl(n, prof, c); g["at"][0] = x; return g
    wing = grp("wing", [box("plate", [.92, 0, 1.06], [.90, .19, 1.1], HULL_L),
                        cut("taper", [.937, .172, 1.06], [1.3, .2, 1.6], HULL_L, rotate=[0, 0, -4.5], mirror="y"),
                        cut("lead", [1.066, 0, 1.59], [1.6, .4, .6], HULL_D, rotate=[0, 28, 0]),
                        cut("trail", [.977, 0, .38], [1.6, .4, .6], HULL_D, rotate=[0, -10, 0]),
                        {"name": "nose", "brush": "cylinder", "from": [.55, 0, 1.505], "to": [1.34, 0, 1.085], "radius": .034, "round": 1, "color": HULL, "blend": 0},
                        box("flap_line", [.95, 0, .66], [.62, .4, .24], DARK, mode="seam", blend=.012),
                        box("panel_line", [.92, 0, 1.08], [.28, .4, .3], DARK, mode="seam", blend=.007),
                        zl("root", [[0, .42], [.10, .62], [.13, 1.0], [.10, 1.42], [0, 1.66]], HULL),
                        zlx("tip_pod", 1.37, [[0, .58], [.055, .70], [.085, 1.0], [.065, 1.22], [0, 1.42]], HULL)], mirror="x")
    wing["children"][-2]["at"][0] = .57
    fin = grp("fin", [box("blade", [0, .88, 1.02], [.19, .92, 1.1], HULL_L),
                      cut("taper", [.171, .95, 1.02], [.2, 1.5, 1.6], HULL_L, rotate=[0, 0, 3.8], mirror="x"),
                      cut("lead", [0, 1.07, 1.52], [.5, 1.6, .6], HULL_D, rotate=[-34.5, 0, 0]),
                      cut("trail", [0, .846, .231], [.5, 1.6, .6], HULL_D, rotate=[-10, 0, 0]),
                      cut("vent", [.08, .93, .90], [.1, .40, .32], mirror="x"),
                      box("rudder_line", [0, .95, .50], [.4, .56, .26], DARK, mode="seam", blend=.012, rotate=[-10, 0, 0]),
                      box("cap", [0, 1.33, .72], [.14, .08, .50], HULL, round=.4)])
    hull = [zl("body", [[.40, .46], [.53, .60], [.59, .9], [.60, 1.5], [.58, 1.92]], HULL),
            grp("steps_deep", [box("a", [.6, .25, .78], [.6, .4, .34], DARK), box("b", [.6, .05, 1.02], [.6, .5, .36], DARK)], mode="seam", blend=.014, mirror="x"),
            grp("steps_fine", [box("a", [.6, -.25, 1.55], [.6, .3, .3], DARK), box("b", [.6, -.12, 1.3], [.6, .2, .3], DARK)], mode="seam", blend=.007, mirror="x"),
            zring("intake_lip", 1.86, 2.14, .60, .47, HULL_L),
            zc("duct", 1.45, 2.3, .47, DARK, mode="sub"),
            zc("line_a", .72, .74, .8, DARK, mode="seam", blend=.008), zc("line_b", 1.68, 1.70, .8, DARK, mode="seam", blend=.012),
            box("spine", [0, .565, 1.14], [.34, .16, 1.42], HULL_L, round=.25),
            grp("keel", [box("block", [0, -.555, 1.14], [.40, .22, 1.20], HULL_L, round=.08),
                         cut("nose", [0, -.68, 1.76], [.6, .2, .3], HULL_L, rotate=[-40, 0, 0]),
                         cut("tail", [0, -.68, .52], [.6, .2, .3], HULL_L, rotate=[40, 0, 0]),
                         box("line", [0, -.66, 1.14], [.22, .2, .6], DARK, mode="seam", blend=.01)]),
            grp("side_hatch", [grp("turn", [box("lid", [0, .59, 1.16], [.34, .08, .46], HULL_L, round=.1),
                                            box("lid_line", [0, .63, 1.16], [.26, .08, .38], DARK, mode="seam", blend=.009),
                                            latch("latch", [.11, .635, 1.04]), latch("latch2", [.11, .635, 1.28])], rotate=[0, 0, -55])], mirror="x"),
            wing, fin]
    blade = [box("root", [0, -.075, 0], [.072, .17, .036], FRAME, rotate=[0, 24, 0]), box("tip", [0, .07, 0], [.095, .17, .032], FRAME, rotate=[0, 48, 0])]
    frame = [zc("neck", .08, .5, .28, FRAME),
             cyl("bellows", [0, 0, .28], .37, .055, FRAME, axis="z", round=.4, repeat=lin(nz=4, sz=.095)),
             grp("louvres", [box("slat", [0, 0, 0], [.09, .032, .30], FRAME, rotate=[35, 0, 0])], at=[0, .93, .90], repeat=lin(ny=5, sy=.076)),
             zring("intake_band", 1.82, 1.90, .625, .5, FRAME),
             grp("fan", blade, at=[0, 0, 1.56], repeat=rad(14, .32, "z")),
             zc("fan_back", 1.42, 1.48, .48, DARK)]
    spiral = []
    for i in range(14):
        t = i/13; z = 1.67+.34*t; r = .19-.05*(z-1.64)/.16 if z < 1.80 else (.14-.07*(z-1.80)/.16 if z < 1.96 else .07*(2.08-z)/.12)
        a = t*math.pi*3
        spiral.append([round(r*math.cos(a), 3), round(r*math.sin(a), 3), round(z, 3), round(.028-.014*t, 3)])
    metal = [mount(.46), zc("fan_hub", 1.45, 1.66, .19, STEEL),
             zl("spinner", [[.19, 1.64], [.14, 1.80], [.07, 1.96], [0, 2.08]], STEEL),
             grp("lip_bolts", [cyl("nut", [0, 0, 0], .018, .03, STEEL, axis="z")], at=[0, 0, 2.14], repeat=rad(16, .535, "z"))]
    acc = [{"name": "spiral", "points": spiral, "color": ACCENT, "blend": 0},
           zring("tip_mark", .90, .98, .095, .06, ACCENT, at=[1.37, 0, 0], mirror="x")]
    return ("Finned jet pod. Mounting flange on z=0 behind a ribbed bellows coupling, round pod with spine fairing, clipped keel and latched side hatches, "
            "deep intake with twisted fan blades and a spiral-marked spinner facing +z, two tapered side wings with tip pods and a dorsal fin with rudder and louvres.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def quad():
    a = .40; e = .45; R = .09; zm = e+1.20; zb = .80
    d = a*2**.5
    def cans(n, kids): return grp(n, [grp("four", kids, repeat=rad(4, d, "z"))], rotate=[0, 0, 45])
    hull = [cans("cans", [zc("can", .2, .86+e, .30, HULL, round=.06),
                          grp("steps", [box("s1", [0, .3, .62], [.3, .3, .3], DARK), box("s2", [.1, .3, .86], [.3, .3, .3], DARK)], mode="seam", blend=.009),
                          zring("band_a", .30, .38, .325, .27, HULL_L), zring("band_b", 1.12, 1.20, .325, .27, HULL_L),
                          grp("panel", [box("lid", [0, .292, .86], [.19, .055, .34], HULL_L, round=.1),
                                        box("lid_line", [0, .32, .86], [.13, .05, .28], DARK, mode="seam", blend=.007),
                                        latch("latch", [0, .327, .75]), latch("latch2", [0, .327, .97])]),
                          grp("bell", at=[0, 0, e], kids=[zl("shell", [[.20, .94], [.235, 1.05], [.285, 1.22], [.31, 1.42]], HULL_L),
                                       zl("throat", [[.08, .96], [.17, 1.06], [.235, 1.22], [.27, 1.40], [.278, 1.52]], DARK, mode="sub")]),
                          zring("lip", 1.40+e, 1.44+e, .315, .28, HULL_L), torus("bead", .312, .018, "z", HULL_L, at=(0, 0, 1.44+e))])]
    frame = [clip_plate("backplate", .84, .84, .2, .18, FRAME, at=(0, 0, .13), bevel=.03), zc("flange_neck", .07, .16, .2, FRAME),
             cans("fittings", [zc("rear_cap", .08, .22, .22, FRAME, round=.1),
                               zc("throat_neck", .84+e, .98+e, .21, FRAME),
                               cyl("throat_ribs", [0, 0, .935+e], .235, .025, FRAME, axis="z", repeat=lin(nz=2, sz=.055)),
                               zc("injector", .94+e, 1.0+e, .10, FRAME),
                               grp("bell_ribs", [box("rib", [0, 0, 0], [.016, .026, .34], FRAME, rotate=[-15, 0, 0])], at=[0, 0, 1.23+e], repeat=rad(12, .222, "z"))]),
             box("strut_h", [0, a, .7], [.34, .09, .16], FRAME, round=.1, mirror="y", repeat=lin(nz=2, sz=.5)),
             box("strut_v", [a, 0, .7], [.09, .34, .16], FRAME, round=.1, mirror="x", repeat=lin(nz=2, sz=.5)),
             zc("hub", .26, zm+.05, .15, FRAME, round=.08), zring("hub_band", .66, .76, .19, .1, FRAME)]
    y1 = a+.16; r = .05
    feed = [cyl("out", [0, (.14+y1-R)/2, zm], r, y1-R-.14+.01, STEEL), cyl("flange_hub", [0, .19, zm], 1.7*r, .05, BRONZE),
            bend("elbow_a", R, r, "x", [0, y1-R, zm-R], [-.1, 0, 0], [.1, .2, .2], STEEL),
            cyl("run", [0, y1, (zm+zb)/2], r, zm-zb-2*R+.02, STEEL, axis="z"),
            cyl("collar_a", [0, y1, zm-R], 1.3*r, .04, BRONZE, axis="z"), cyl("collar_b", [0, y1, zb+R], 1.3*r, .04, BRONZE, axis="z"),
            bend("elbow_b", R, r, "y", [R, y1, zb+R], [-.2, -.1, -.2], [0, .1, 0], STEEL),
            cyl("into", [(R+.16)/2, y1, zb], r, .16-R+.02, STEEL, axis="x"),
            cyl("flange_can", [.13, y1, zb], 1.7*r, .05, BRONZE, axis="x")]
    metal = [mount(.40),
             grp("feeds", [grp("one", feed, repeat=rad(4, 0, "z"))]),
             zc("manifold", zm-.09, zm+.09, .19, HULL_L, round=.15),
             zc("hub_cap", zm+.08, zm+.15, .12, STEEL, round=.2),
             grp("hub_bolts", [cyl("nut", [0, 0, 0], .018, .03, STEEL, axis="z")], at=[0, 0, zm+.15], repeat=rad(8, .085, "z"))]
    acc = [cans("marks", [zring("mark", .50, .54, .31, .27, ACCENT)])]
    return ("Four-thruster cluster. Mounting flange on z=0, clipped backplate, four thrusters (banded can with latched service panel, ribbed throat, "
            "thin-lipped bell with cooling ribs) around a central manifold that feeds each can by an outside pipe with two elbows and flanges.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"engine_rocket_piped": rocket, "engine_nozzle_petal": petal, "pod_winged_jet": pod, "thrusters_quad": quad}
    for t in sys.argv[1:] or types:
        d = ENG / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
