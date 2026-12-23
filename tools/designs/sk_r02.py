"""Form-rule rework of batch 02 (sk_02.py). Usage: python tools/designs/sk_r02.py [type ...]  (writes the next candidate of each type)."""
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


def B(s, v):
    """Set the blend of a shape or group."""
    s["blend"] = v
    return s


def rocket():
    def pipe(n, rr, r, R, z0, z1, y0, y1, c, turn, count, couple):
        stub = lambda nm, y, z: cyl(nm, [0, (y-rr-R)/2, z], r, rr-R-y+.01, c)
        kids = [cyl("run", [0, 0, (z0+z1)/2], r, z1-z0-2*R+.02, c, axis="z"),
                bend("elbow_a", R, r, "x", [0, -R, z0+R], [-2*r, 0, -R-2*r], [2*r, R+2*r, 0], c),
                bend("elbow_b", R, r, "x", [0, -R, z1-R], [-2*r, 0, 0], [2*r, R+2*r, R+2*r], c),
                stub("stub_a", y0, z0), stub("stub_b", y1, z1),
                B(cyl("collar_a", [0, 0, z0+R], 1.3*r, .04, c, axis="z", round=.15), .006), B(cyl("collar_b", [0, 0, z1-R], 1.3*r, .04, c, axis="z", round=.15), .006),
                cyl("flange_a", [0, y0-rr+.02, z0], 1.7*r, .04, FRAME, round=.15), cyl("flange_b", [0, y1-rr+.02, z1], 1.7*r, .04, FRAME, round=.15),
                B(cyl("coupling", [0, 0, couple], 1.35*r, .10, HULL_L, axis="z", round=.12), .006)]
        return grp(n, [grp("ring", kids, repeat=rad(count, rr, "z"))], rotate=[0, 0, turn])

    def boss(n, r, z, turn, count, top):   # cast boss the pipe flange is bolted to
        return B(grp(n, [grp("ring", [cyl("boss", [0, 0, 0], 1.9*r, .14, HULL, round=.08)], repeat=rad(count, top-.07, "z"))], at=[0, 0, z], rotate=[0, 0, turn]), .016)

    def cover(n, a):
        o = [box("main", [0, .5, .43], [.21, .12, .26], DARK, round=.2),
             B(box("step", [.05, .5, .55], [.11, .12, .08], DARK, round=.2), .02),
             B(box("notch", [-.11, .5, .33], [.08, .14, .08], DARK, round=.2, mode="sub"), .02)]
        return grp(n, [grp("line", o, mode="seam", blend=.008)], rotate=[0, 0, a])

    body = [zc("neck", .08, .22, .33, FRAME),
            B(zc("drum", .18, .66, .50, HULL, round=.04), .022),
            B(zc("rear_band", .16, .23, .545, HULL_L, round=.12), .006), B(zc("head_band", .60, .69, .545, HULL_L, round=.12), .006),
            B(zc("core", .6, 1.22, .34, FRAME), .03),
            B(zc("band_a", .73, .81, .40, HULL_L, round=.12), .008), B(zc("band_b", 1.00, 1.08, .40, HULL_L, round=.12), .008),
            B(zc("chamber", 1.16, 1.40, .525, HULL, round=.04), .03),
            B(zc("chamber_rim_a", 1.16, 1.20, .56, HULL_L, round=.15), .006), B(zc("chamber_rim_b", 1.36, 1.40, .56, HULL_L, round=.15), .006),
            B(grp("lugs", [box("lug", [0, 0, 0], [.1, .08, .14], HULL, round=.15)], at=[0, 0, 1.28], repeat=rad(8, .545, "z")), .012),
            B(box("pump_saddle", [0, .39, .89], [.19, .16, .30], HULL, round=.15), .03),
            B(cyl("pump_drum", [0, .52, .89], .165, .46, HULL, axis="z", round=.06), .018),
            B(cyl("pump_flange_r", [0, .52, .68], .19, .05, HULL_L, axis="z", round=.15), .006),
            B(cyl("pump_volute", [0, .52, 1.06], .19, .10, HULL_L, axis="z", round=.35), .01),
            cyl("pump_cap", [0, .52, 1.14], .11, .10, HULL, axis="z", round=.2),
            boss("boss_feed_a", .072, .40, 45, 4, .53), boss("boss_feed_b", .072, 1.29, 45, 4, .55),
            boss("boss_fuel_a", .042, .28, 90, 2, .53), boss("boss_fuel_b", .042, 1.20, 90, 2, .55),
            B(box("pockets", [0, 0, .43], [.09, .08, .24], DARK, round=.3, mode="sub", repeat=rad(2, .52, "z")), .012),
            cover("cover_l", 67.5), cover("cover_r", -67.5),
            zc("collar_joint", 1.27, 1.285, .7, DARK, mode="seam", blend=.008)]
    bell = [zl("throat_shell", [[.38, 1.34], [.44, 1.45], [.54, 1.60], [.585, 1.73]], HULL),
            zl("shell", [[.575, 1.70], [.66, 1.95], [.70, 2.24]], HULL),
            B(zc("root_flange", 1.40, 1.45, .49, HULL_L, round=.15), .012),
            B(grp("ribs", [grp("tilt", [box("rib", [0, 0, 0], [.035, .06, .36], HULL_L, round=.25, rotate=[-8, 0, 0])])], at=[0, 0, 1.96], repeat=rad(16, .653, "z")), .01),
            B(zring("stiffener", 1.76, 1.84, .665, .57, HULL_L), .008),
            B(zring("lip", 2.14, 2.27, .735, .62, HULL_L), .006),
            zl("bore", [[.20, 1.36], [.36, 1.45], [.49, 1.68], [.585, 1.95], [.62, 2.20], [.63, 2.34]], DARK, mode="sub")]
    hull = [grp("casting", body), grp("bell", bell), None]
    hull[-1] = grp("cover_bolts", [grp(f"at{i}", [cyl("a", [.06, .503, .35], .017, .02, STEEL, round=.3), cyl("b", [-.06, .503, .50], .017, .02, STEEL, round=.3)],
                                       rotate=[0, 0, a]) for i, a in enumerate((67.5, -67.5))])
    frame = [zring("heat_edge", 1.66, 1.70, .60, .50, FRAME),
             grp("channels_a", [box("rib", [0, 0, 0], [.022, .03, .28], FRAME, rotate=[-29, 0, 0])], at=[0, 0, 1.575], repeat=rad(24, .425, "z")),
             grp("channels_b", [box("rib", [0, 0, 0], [.024, .035, .50], FRAME, rotate=[-13.5, 0, 0])], at=[0, 0, 1.93], repeat=rad(24, .552, "z"))]
    metal = [mount(.56),
             pipe("feed_pipes", .69, .072, .12, .40, 1.29, .53, .55, STEEL, 45, 4, .68),
             pipe("fuel_lines", .66, .042, .08, .28, 1.20, .53, .55, BRONZE, 90, 2, .74),
             grp("valve", [grp("body", [cyl("case", [0, .69, .98], .105, .15, FRAME, axis="z", round=.25), B(cyl("neck", [0, .79, .98], .045, .08, FRAME, round=.15), .015)]),
                           cyl("stem", [0, .83, .98], .024, .12, STEEL),
                           torus("wheel", .09, .018, "y", ACCENT, at=(0, .88, .98)), box("spoke", [0, .88, .98], [.18, .022, .025], ACCENT)], rotate=[0, 0, 45]),
             zring("throat_ring", 1.43, 1.49, .385, .325, STEEL),
             grp("injector_plate", [zc("plate", 1.36, 1.43, .36, HULL_L),
                                    cut("holes_out", [0, 0, 1.43], [.04, .04, .06], repeat=rad(16, .26, "z")),
                                    cut("holes_in", [0, 0, 1.43], [.04, .04, .06], repeat=rad(8, .16, "z"))]),
             zl("injector_cone", [[.09, 1.42], [.065, 1.51], [0, 1.60]], STEEL),
             grp("lip_bolts", [cyl("nut", [0, 0, 0], .018, .03, STEEL, axis="z")], at=[0, 0, 2.27], repeat=rad(20, .675, "z"))]
    return ("Piped rocket engine. Bolted mounting flange on z=0 (bore axis +z); powerhead, waist, chamber collar, turbopump and pipe bosses are one casting; "
            "thick-walled ribbed bell with crisp lip and stiffener flanges. Four feed pipes and two fuel lines grow from bolted flanges on cast bosses; "
            "a hand valve sits on one feed pipe.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def petal():
    tilt = 7.5
    def leaf(n, w, end, c):
        r = w*.36
        return grp(n, [box("plate", [0, 0, (end-r-.42)/2], [w, .045, end-r+.42], c),
                       cut("taper", [w/2+.085, 0, -.04], [.2, .2, 1.1], c, rotate=[0, -2.6, 0], mirror="x"),
                       B(ycyl("tip", [0, 0, end-r], r, .045, c), .01)])
    def cover(n, a):
        o = [box("main", [0, .6, .33], [.31, .14, .28], DARK, round=.18),
             B(box("tab", [.0, .6, .17], [.17, .14, .1], DARK, round=.2), .025),
             B(box("notch", [.155, .6, .45], [.09, .16, .09], DARK, round=.2, mode="sub"), .025)]
        return grp(n, [grp("line", o, mode="seam", blend=.009)], rotate=[0, 0, a])
    def lid(n, a):
        return grp(n, [grp("lid", [box("plate", [-.015, .59, .32], [.2, .05, .19], HULL_L, round=.2)]),
                       latch("latch", [.05, .618, .36]), latch("latch2", [-.08, .618, .36])], rotate=[0, 0, a])

    body = [zc("rear_drum", .08, .58, .60, HULL, round=.04),
            grp("slots", [box("slot", [0, 0, .33], [.035, .08, .34], DARK, round=.6, repeat=rad(32, .6, "z")),
                          box("sides", [0, 0, .33], [1.6, .46, 1], DARK, mode="intersect")], mode="sub", blend=.008),
            B(zc("core", .5, 1.34, .42, FRAME), .02),
            B(grp("ring", [zc("o", .56, .86, .76, HULL_L, round=.06), zc("i", .5, .95, .55, HULL, mode="sub"),
                           cut("notch", [0, 0, .71], [.16, .08, .4], repeat=rad(5, .77, "z"))]), .025),
            B(zc("ring_web", .57, .70, .57, HULL), .02),
            B(grp("ram_bosses", [box("boss", [0, 0, 0], [.16, .12, .06], HULL, round=.25)], at=[0, 0, .86], repeat=rad(5, .66, "z")), .016),
            B(grp("core_ribs", [cyl("rib", [0, 0, 1.08], .47, .05, FRAME, axis="z", round=.15, repeat=lin(nz=3, sz=.11))]), .008),
            B(zc("nozzle_collar", 1.30, 1.44, .56, HULL, round=.06), .022),
            B(zc("collar_rim", 1.38, 1.44, .575, HULL_L, round=.15), .006),
            cover("cover_l", 42), cover("cover_r", -42),
            zc("ring_joint", .705, .72, .9, DARK, mode="seam", blend=.012)]
    def outer():
        return [leaf("leaf", .255, .45, HULL_L),
                B(box("spine", [0, .028, -.08], [.06, .04, .66], HULL_L, round=.3), .018),
                B(box("root", [0, .022, -.37], [.215, .05, .1], HULL_L, round=.25), .016),
                B(cyl("barrel", [0, .018, -.42], .034, .20, HULL_L, axis="x", round=.15), .012)]
    hull = [grp("casting", body), lid("lid_l", 42), lid("lid_r", -42),
            grp("inner_petals", [grp("turn", [grp("petal", [leaf("leaf", .17, .33, HULL), B(box("spine", [0, .02, -.08], [.03, .03, .62], HULL, round=.2), .012)],
                                                  rotate=[tilt, 0, 0])], at=[0, 0, 1.79], repeat=rad(10, .485, "z"))], rotate=[0, 0, 18]),
            grp("outer_petals", [grp("petal", outer(), rotate=[tilt, 0, 0])], at=[0, 0, 1.79], repeat=rad(10, .515, "z"))]
    frame = [grp("liner", [zl("skin", [[.52, 1.38], [.47, 1.72], [.40, 2.14]], FRAME),
                           B(zring("exit_rim", 2.08, 2.15, .42, .34, FRAME), .006),
                           zl("bore", [[.22, 1.42], [.40, 1.55], [.39, 1.8], [.345, 2.18]], DARK, mode="sub")]),
             zc("flameholder", 1.40, 1.48, .25, DARK), zl("centre_cone", [[.12, 1.46], [.09, 1.6], [0, 1.74]], FRAME),
             grp("vanes", [box("vane", [0, 0, 0], [.02, .24, .05], FRAME)], at=[0, 0, 1.46], repeat=rad(10, .17, "z"))]
    def eye_x(n, y, z):
        return [cyl(n, [0, y, z], .055, .11, FRAME, axis="x", round=.15), cyl(n+"_pin", [0, y, z], .024, .16, STEEL, axis="x")]
    metal = [mount(.66),
             grp("actuators", [*eye_x("eye_rear", 0, .92),
                               cyl("barrel", [0, 0, 1.06], .048, .22, STEEL, axis="z", round=.1),
                               cyl("gland", [0, 0, 1.18], .062, .06, FRAME, axis="z", round=.15),
                               {"name": "rod", "brush": "cylinder", "from": [0, 0, 1.17], "to": [0, -.075, 1.43], "radius": .028, "color": STEEL, "blend": 0},
                               *eye_x("eye_front", -.08, 1.43)], repeat=rad(5, .66, "z")),
             grp("hinges", [cyl("pin", [0, 0, 0], .018, .24, STEEL, axis="x", round=.15)], at=[0, 0, 1.38], repeat=rad(10, .563, "z")),
             zring("sync_ring", 1.20, 1.235, .50, .45, STEEL)]
    light = [zring("glow", 1.45, 1.50, .345, .265, LIGHT)]
    return ("Variable petal nozzle engine. Mounting flange on z=0; rear drum, actuator ring, waist and nozzle collar are one casting with cooling slots and "
            "two latched access covers; five eyed rams on cast bosses, ten wide outer petals overlapping ten narrow inner ones, liner with glowing flame holder.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Light", light, .4, 0)])


def pod():
    def zlx(n, x, prof, c): g = zl(n, prof, c); g["at"][0] = x; return g
    C = HULL_L
    wing = grp("wing", [box("plate", [.92, 0, 1.06], [.90, .19, 1.1], C),
                        B(cut("taper", [.937, .172, 1.06], [1.3, .2, 1.6], C, rotate=[0, 0, -4.5], mirror="y"), .03),
                        B(cut("lead", [1.066, 0, 1.59], [1.6, .4, .6], C, rotate=[0, 28, 0]), .012),
                        cut("trail", [.977, 0, .38], [1.6, .4, .6], C, rotate=[0, -10, 0]),
                        B({"name": "nose", "brush": "cylinder", "from": [.57, 0, 1.49], "to": [1.34, 0, 1.085], "radius": .038, "round": 1, "color": C}, .025),
                        grp("flap", [box("main", [.95, 0, .68], [.56, .4, .22], DARK, round=.1), B(box("step", [.8, 0, .80], [.2, .4, .1], DARK, round=.15), .02)],
                            mode="seam", blend=.01),
                        B(zl("root", [[0, .42], [.09, .62], [.125, 1.0], [.09, 1.42], [0, 1.66]], C), .05),
                        B(zlx("tip_pod", 1.37, [[0, .58], [.055, .70], [.085, 1.0], [.065, 1.22], [0, 1.42]], C), .03)], mirror="x")
    wing["children"][-2]["at"][0] = .57
    fin = grp("fin", [box("blade", [0, .88, 1.02], [.19, .92, 1.1], C),
                      B(cut("taper", [.171, .95, 1.02], [.2, 1.5, 1.6], C, rotate=[0, 0, 3.8], mirror="x"), .02),
                      B(cut("lead", [0, 1.07, 1.52], [.5, 1.6, .6], C, rotate=[-34.5, 0, 0]), .03),
                      cut("trail", [0, .846, .231], [.5, 1.6, .6], C, rotate=[-10, 0, 0]),
                      B(box("vent", [0, .93, .90], [.4, .40, .32], DARK, round=.25, mode="sub"), .02),
                      grp("rudder_line", [box("main", [0, .93, .48], [.4, .54, .24], DARK, round=.1, rotate=[-10, 0, 0]),
                                          B(box("horn", [0, .84, .60], [.4, .18, .1], DARK, round=.15, rotate=[-10, 0, 0]), .02)], mode="seam", blend=.01),
                      B(box("cap", [0, 1.33, .72], [.15, .09, .50], C, round=.4), .025)])
    shell = [zl("body", [[.40, .46], [.53, .60], [.59, .9], [.60, 1.5], [.565, 1.92], [.55, 2.06]], HULL),
             B(box("facets", [0, 0, 1.2], [2, 1, 2.4], HULL, mode="sub", repeat=rad(8, 1.055, "z")), .055),
             B(box("spine", [0, .545, 1.14], [.34, .16, 1.42], HULL, round=.3), .05),
             B(grp("keel", [box("block", [0, -.555, 1.14], [.40, .20, 1.20], HULL, round=.1),
                            B(cut("nose", [0, -.68, 1.76], [.6, .2, .3], HULL, rotate=[-40, 0, 0]), .03),
                            B(cut("tail", [0, -.68, .52], [.6, .2, .3], HULL, rotate=[40, 0, 0]), .03)]), .05),
             B(torus("lip", .522, .058, "z", C, at=(0, 0, 2.07)), .025),
             B(zc("duct", 1.45, 2.4, .468, DARK, mode="sub"), .012),
             zc("cowl_joint", 1.79, 1.805, .8, DARK, mode="seam", blend=.01),
             grp("hatch_lines", [grp("turn", [box("main", [0, .57, 1.18], [.34, .12, .56], DARK, round=.15),
                                              B(box("tab", [0, .57, .86], [.18, .12, .16], DARK, round=.2), .03),
                                              B(box("notch", [.17, .57, 1.46], [.14, .14, .14], DARK, round=.2, mode="sub"), .03)], rotate=[0, 0, -45])],
                 mode="seam", blend=.01, mirror="x"),
             grp("belly_lines", [grp("turn", [box("main", [0, .57, 1.25], [.28, .12, .5], DARK, round=.15),
                                              B(box("step", [.09, .57, .93], [.1, .12, .2], DARK, round=.2), .025)], rotate=[0, 0, -135])],
                 mode="seam", blend=.009, mirror="x")]
    lids = grp("lids", [grp("turn", [box("lid", [0, .555, 1.2], [.23, .05, .34], C, round=.2),
                                     latch("latch", [.06, .582, 1.08]), latch("latch2", [.06, .582, 1.32])], rotate=[0, 0, -45])], mirror="x")
    hull = [grp("shell", shell), B(wing, .07), B(fin, .06), lids]
    blade = [box("root", [0, -.075, 0], [.072, .17, .036], FRAME, rotate=[0, 24, 0]), box("tip", [0, .07, 0], [.095, .17, .032], FRAME, rotate=[0, 48, 0])]
    frame = [zc("neck", .08, .5, .28, FRAME),
             cyl("bellows", [0, 0, .28], .37, .055, FRAME, axis="z", round=.4, repeat=lin(nz=4, sz=.095)),
             grp("louvres", [box("slat", [0, 0, 0], [.09, .032, .30], FRAME, rotate=[35, 0, 0])], at=[0, .93, .90], repeat=lin(ny=5, sy=.076)),
             grp("fan", blade, at=[0, 0, 1.56], repeat=rad(14, .32, "z")),
             zc("fan_back", 1.42, 1.48, .48, DARK)]
    metal = [mount(.46), zc("fan_hub", 1.45, 1.66, .19, STEEL),
             zl("spinner", [[.19, 1.64], [.14, 1.80], [.07, 1.96], [0, 2.08]], STEEL)]
    return ("Finned jet pod. Mounting flange on z=0 behind a ribbed bellows coupling; moulded eight-plane shell with faired spine and keel, rolled intake lip, "
            "twisted fan and spinner facing +z, two side wings with tip pods and a louvred dorsal fin, all faired into the shell; latched side covers.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def quad():
    a = .40; e = .45; R = .09; zm = e+1.20; zb = .80
    d = a*2**.5
    def cans(n, kids, **k): return grp(n, [grp("four", kids, repeat=rad(4, d, "z"))], rotate=[0, 0, 45], **k)
    line = grp("line", [box("main", [0, .3, .72], [.23, .14, .42], DARK, round=.15),
                        B(box("step", [.07, .3, .48], [.09, .14, .12], DARK, round=.2), .025),
                        B(box("notch", [-.12, .3, .95], [.1, .16, .1], DARK, round=.2, mode="sub"), .025)], mode="seam", blend=.008)
    can = [zc("can", .2, .86+e, .30, HULL, round=.05),
           B(zc("rear_cap", .08, .24, .22, HULL, round=.1), .02),
           B(zc("band_a", .30, .38, .325, HULL_L, round=.12), .007), B(zc("band_b", 1.12, 1.20, .325, HULL_L, round=.12), .007),
           B(zc("throat_neck", .82+e, .98+e, .21, FRAME), .025),
           B(cyl("throat_ribs", [0, 0, .935+e], .235, .025, FRAME, axis="z", repeat=lin(nz=2, sz=.055)), .006),
           line]
    bell = [zl("shell", [[.20, .94], [.235, 1.05], [.285, 1.22], [.31, 1.42]], HULL_L),
            B(zring("lip", 1.40, 1.45, .325, .27, HULL_L), .006),
            B(zring("root_flange", .96, 1.0, .25, .15, HULL_L), .01),
            B(grp("ribs", [grp("t", [box("rib", [0, 0, 0], [.022, .04, .34], HULL_L, round=.25, rotate=[-15, 0, 0])])], at=[0, 0, 1.22], repeat=rad(12, .266, "z")), .009),
            zl("throat", [[.08, .96], [.17, 1.06], [.235, 1.22], [.27, 1.40], [.278, 1.52]], DARK, mode="sub")]
    # one casting: backplate, struts, hub, manifold and the four thruster blocks
    block = [clip_plate("backplate", .84, .84, .2, .18, FRAME, at=(0, 0, .13), bevel=.03),
             B(zc("flange_neck", .07, .18, .2, FRAME), .015),
             B(box("strut_h", [0, a, .7], [.34, .11, .18], FRAME, round=.15, mirror="y", repeat=lin(nz=2, sz=.5)), .015),
             B(box("strut_v", [a, 0, .7], [.11, .34, .18], FRAME, round=.15, mirror="x", repeat=lin(nz=2, sz=.5)), .015),
             B(zc("hub", .2, zm+.05, .15, FRAME, round=.05), .03),
             B(zc("hub_band", .66, .76, .19, FRAME, round=.12), .01),
             B(zc("manifold", zm-.10, zm+.09, .19, HULL_L, round=.12), .03),
             B(cans("cans", can), .025),
             B(grp("can_bosses", [grp("one", [cyl("boss", [.175, a+.16, zb], .105, .07, HULL, axis="x", round=.1)], repeat=rad(4, 0, "z"))]), .02),
             B(grp("hub_bosses", [cyl("boss", [0, 0, 0], .095, .07, HULL_L, round=.1)], at=[0, 0, zm], repeat=rad(4, .175, "z")), .015)]
    hull = [grp("block", block),
            cans("lids", [box("lid", [0, .297, .74], [.14, .04, .25], HULL_L, round=.2), latch("latch", [0, .32, .66]), latch("latch2", [0, .32, .82])]),
            cans("bells", [grp("bell", bell, at=[0, 0, e])])]
    frame = [cans("injectors", [zc("injector", .94+e, 1.0+e, .10, FRAME)])]
    y1 = a+.16; r = .05
    feed = [cyl("out", [0, (.21+y1-R)/2, zm], r, y1-R-.21+.01, STEEL), cyl("flange_hub", [0, .225, zm], 1.7*r, .04, FRAME, round=.15),
            bend("elbow_a", R, r, "x", [0, y1-R, zm-R], [-.1, 0, 0], [.1, .2, .2], STEEL),
            cyl("run", [0, y1, (zm+zb)/2], r, zm-zb-2*R+.02, STEEL, axis="z"),
            B(cyl("collar_a", [0, y1, zm-R], 1.3*r, .04, STEEL, axis="z", round=.15), .006), B(cyl("collar_b", [0, y1, zb+R], 1.3*r, .04, STEEL, axis="z", round=.15), .006),
            bend("elbow_b", R, r, "y", [R, y1, zb+R], [-.2, -.1, -.2], [0, .1, 0], STEEL),
            cyl("into", [(R+.16)/2, y1, zb], r, .16-R+.02, STEEL, axis="x"),
            cyl("flange_can", [.125, y1, zb], 1.7*r, .04, FRAME, axis="x", round=.15)]
    metal = [mount(.40),
             grp("feeds", [grp("one", feed, repeat=rad(4, 0, "z"))]),
             zc("hub_cap", zm+.08, zm+.15, .12, STEEL, round=.2),
             grp("hub_bolts", [cyl("nut", [0, 0, 0], .018, .03, STEEL, axis="z")], at=[0, 0, zm+.15], repeat=rad(8, .085, "z"))]
    return ("Four-thruster cluster. Mounting flange on z=0; backplate, struts, central hub, manifold and four thruster blocks are one casting with "
            "crisp flanges and latched service covers; ribbed thin-lipped bells; four feed pipes run from manifold bosses to bosses on the blocks.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


if __name__ == "__main__":
    types = {"engine_rocket_piped": rocket, "engine_nozzle_petal": petal, "pod_winged_jet": pod, "thrusters_quad": quad}
    for t in sys.argv[1:] or types:
        d = ENG / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
