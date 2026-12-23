"""Batch 09, scifi_kitbash engines. Usage: python tools/designs/sk_09.py [type ...]  (writes the next candidate of each)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import *
from sk_02 import ENG, zc, zl, zring, mount, cut, torus, bend, latch


def deg(a, b): return math.degrees(math.atan2(a, b))


def ribs_round(n, z, R, count, size, c, tilt):
    return grp(n, [box("rib", [0, 0, 0], size, c, rotate=[tilt, 0, 0])], at=[0, 0, z], repeat=rad(count, R, "z"))


def bell(n, z0, z1, r0, r1, t, c, ribs, **k):
    """Thick-walled flaring bell along +z, inner radius r0 -> r1, wall t, thin ribs lying on the inside."""
    zm = (z0+z1)/2; rm = r0+(r1-r0)*.68
    inner = [[r0, z0], [rm, zm], [r1, z1]]
    a, b = z0+.15*(z1-z0), z1-.04
    ra, rb = r0+(rm-r0)*.3, rm+(r1-rm)*.9
    length = math.hypot(b-a, rb-ra)
    return grp(n, [zl("shell", [[r+t, z] for r, z in inner], c),
                   zl("bore", [[r0*.7, z0+.02], [r0, z0+.07], [rm, zm+.04], [r1, z1], [r1+.005, z1+.08]], DARK, mode="sub"),
                   ribs_round("inner_ribs", (a+b)/2, (ra+rb)/2-.006, ribs, [.018, .028, length], FRAME, -deg(rb-ra, b-a)),
                   zring("lip", z1-.05, z1+.02, r1+t+.015, r1-.005, HULL_L)], **k)


def six():
    e = .0; cx, cy = .54, .59
    def six_of(n, kids, **k): return grp(n, [grp("cell", kids, repeat=lin(3, 2, 1, cx, cy, 0))], **k)
    hull = [six_of("cans", [zc("can", .16, .86, .235, HULL, round=.04),
                            zc("can_seam", .40, .415, .4, DARK, mode="seam", blend=.008),
                            zring("band_rear", .22, .30, .258, .2, HULL_L), zring("band_front", .76, .86, .258, .2, HULL_L),
                            zring("throat_collar", .90, .97, .19, .1, HULL_L),
                            bell("bell", .95, 1.40, .10, .215, .035, HULL, 12)]),
            grp("hatches", [box("lid", [0, cy/2+.232, .55], [.17, .035, .24], HULL_L, round=.1),
                            box("lid_line", [0, cy/2+.25, .55], [.12, .03, .19], DARK, mode="seam", blend=.006),
                            latch("latch", [0, cy/2+.255, .47])], repeat=lin(nx=3, sx=cx), mirror="y")]
    top_y = .63
    frame = [clip_plate("backplate", 2*cx+.52, cy+.52, .11, .14, FRAME, at=(0, 0, .07), bevel=.025),
             six_of("necks", [zc("rear_cap", .13, .19, .17, FRAME, round=.1), zc("throat", .84, .99, .13, FRAME),
                              cyl("throat_rib", [0, 0, .875], .165, .022, FRAME, axis="z"),
                              zl("cone", [[.085, .95], [.06, 1.04], [0, 1.14]], STEEL)]),
             box("beam", [0, 0, .34], [2*cx+.1, .15, .09], FRAME, round=.1, repeat=lin(nz=2, sz=.36)),
             box("post", [cx/2, 0, .52], [.09, cy, .46], FRAME, round=.08, mirror="x"),
             grp("gussets", [grp("gusset", [box("web", [0, 0, .27], [.045, .12, .22], HULL_D, round=.1),
                                            cut("slope", [0, .08, .40], [.1, .14, .2], HULL_D, rotate=[45, 0, 0])], at=[cx+.17, cy/2+.18, 0], rotate=[0, 0, -45])], mirror="xy")]
    X = cx+.33; R = .09; r = .045; y1 = cy/2; z = .72
    side = [bend("elbow_low", R, r, "z", [X-R, R, z], [0, -.2, -.1], [.2, 0, .1], STEEL),
            cyl("riser", [X, y1/2, z], r, y1-2*R+.02, STEEL),
            bend("elbow_up", R, r, "z", [X-R, y1-R, z], [0, 0, -.1], [.2, .2, .1], STEEL),
            cyl("into", [(X-R+cx+.2)/2, y1, z], r, X-R-cx-.2+.02, STEEL, axis="x"),
            cyl("flange_can", [cx+.245, y1, z], 1.7*r, .05, BRONZE, axis="x", round=.1),
            cyl("collar_a", [X, R, z], 1.3*r, .035, BRONZE), cyl("collar_b", [X, y1-R, z], 1.3*r, .035, BRONZE)]
    metal = [mount(.34),
             cyl("header", [0, 0, z], r, 2*(X-R)+.02, STEEL, axis="x"),
             cyl("header_coupling", [cx/2, 0, z], 1.45*r, .09, BRONZE, axis="x", round=.1, mirror="x"),
             grp("pipes", side, mirror="xy"),
             grp("top_riser", [cyl("riser", [X, (y1+top_y-R)/2, z], r, top_y-R-y1+.02, STEEL),
                               bend("elbow_top", R, r, "z", [X-R, top_y-R, z], [0, 0, -.1], [.2, .2, .1], STEEL)], mirror="x"),
             cyl("top_header", [0, top_y, z], r, 2*(X-R)+.02, STEEL, axis="x"),
             cyl("top_stub", [0, (.52+top_y)/2, z], r, top_y-.52, STEEL, repeat=lin(nx=3, sx=cx)),
             cyl("top_flange", [0, .535, z], 1.7*r, .04, BRONZE, repeat=lin(nx=3, sx=cx)),
             grp("rear_bolts", [cyl("nut", [0, 0, 0], .022, .035, STEEL, axis="z")], at=[0, 0, .065], repeat=rad(12, .44, "z")),
             cyl("connector", [.64, 0, .045], .075, .07, BRONZE, axis="z", round=.15, mirror="x"),
             cyl("connector_pin", [.64, 0, .03], .04, .06, STEEL, axis="z", round=.2, mirror="x"),
             zc("header_hub", z-.08, z+.08, .085, HULL_L, round=.2),
             six_of("lip_bolts", [grp("n", [cyl("nut", [0, 0, 0], .013, .025, STEEL, axis="z")], at=[0, 0, 1.425], repeat=rad(10, .232, "z"))])]
    acc = [six_of("marks", [zring("mark", .66, .70, .242, .22, ACCENT)])]
    return ("Six-thruster cluster, 3 x 2. Bolted flange and clipped backplate on z=0, cross beams and posts holding six banded cans, each with a ribbed "
            "throat and a thick bell with inner ribs; one header pipe between the rows feeds the outer cans by collared elbows. Latched hatches top and bottom.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def turbofan():
    def blades(n, z, count, hub, tip, chord, c):
        h = (tip-hub)/2
        return grp(n, [box("root", [0, -h/2, 0], [chord*.75, h+.02, .022], c, rotate=[0, 28, 0]),
                       box("tip", [0, h/2, 0], [chord, h+.02, .018], c, rotate=[0, 48, 0])], at=[0, 0, z], repeat=rad(count, (hub+tip)/2, "z"))
    side = [box("pod", [.70, 0, .98], [.17, .40, .62], HULL, round=.12),
            box("pod_lid", [.78, 0, .98], [.06, .28, .42], HULL_L, round=.1),
            box("lid_line", [.81, 0, .98], [.06, .20, .34], DARK, mode="seam", blend=.008),
            cyl("hinge", [.775, .17, .98], .028, .30, STEEL, axis="z", round=.1),
            box("clasp", [.80, -.12, 1.12], [.05, .09, .07], STEEL, round=.2),
            box("clasp2", [.80, -.12, .84], [.05, .09, .07], STEEL, round=.2)]
    hull = [grp("cowl", [zl("skin", [[.66, 1.22], [.72, 1.42], [.73, 1.66], [.69, 1.90]], HULL),
                         zc("duct", 1.28, 2.0, .575, DARK, mode="sub"),
                         zc("seam_a", 1.40, 1.42, .9, DARK, mode="seam", blend=.01),
                         box("seam_b", [0, .7, 1.62], [.5, .4, .24], DARK, mode="seam", blend=.01),
                         box("split", [.7, 0, 1.66], [.4, .012, .44], DARK, mode="seam", blend=.008, mirror="x"),
                         grp("step_seam", [zc("aft", 1.0, 1.52, .9, DARK), box("tongue", [.55, .55, 1.56], [.7, .7, .26], DARK)], mode="seam", blend=.012),
                         grp("latch_row", [grp("turn", [box("latch", [0, .728, 1.50], [.085, .045, .05], STEEL, round=.3, repeat=lin(nz=3, sz=.11))], rotate=[0, 0, -28])], mirror="x")]),
            zring("lip", 1.86, 1.97, .70, .565, HULL_L),
            zring("cowl_band", 1.20, 1.29, .72, .5, HULL_L),
            grp("rear_cowl", [zl("skin", [[.60, .14], [.69, .30], [.70, .62]], HULL),
                              zc("seam", .44, .46, .9, DARK, mode="seam", blend=.01),
                              box("notch", [0, 0, .15], [.14, .2, .5], DARK, mode="sub", repeat=rad(8, .72, "z"))]),
            zring("rear_band", .58, .67, .72, .5, HULL_L),
            grp("top_box", [box("body", [0, .70, .96], [.42, .18, .68], HULL, round=.1),
                            box("lid", [0, .80, .96], [.30, .06, .46], HULL_L, round=.1),
                            box("vent", [0, .83, .84], [.20, .06, .035], DARK, mode="sub", repeat=lin(nz=4, sz=.07))]),
            grp("side_pods", side, mirror="x")]
    def drum(n, z, rr, c):
        return grp(n, [zc("body", z-.11, z+.11, rr, c, round=.05), zc("groove", z-.008, z+.008, .8, DARK, mode="seam", blend=.012),
                       cut("teeth", [0, 0, z+.075], [.04, .07, .09], c, repeat=rad(24, rr, "z"))])
    frame = [zc("core", .2, 1.42, .34, HULL_L),
             drum("drum_low", .76, .50, HULL_L), drum("drum_high", 1.07, .46, BRONZE),
             grp("rails", [grp("four", [box("rail", [0, 0, .92], [.10, .10, .72], FRAME, round=.1)], repeat=rad(4, .63, "z"))], rotate=[0, 0, 45]),
             zc("fan_back", 1.30, 1.40, .59, DARK),
             cyl("tail_cone_plate", [0, 0, .16], .50, .08, FRAME, axis="z", round=.2)]
    metal = [mount(.42),
             cyl("core_pipe", [.50, .27, .91], .045, .66, STEEL, axis="z", mirror="xy"),
             cyl("core_collar", [.50, .27, .65], .062, .045, BRONZE, axis="z", mirror="xy", repeat=lin(nz=2, sz=.52)),
             blades("fan", 1.55, 20, .18, .585, .13, STEEL),
             zc("fan_hub", 1.34, 1.66, .20, STEEL),
             zl("spinner", [[.20, 1.64], [.16, 1.77], [.08, 1.91], [0, 1.98]], HULL_L),
             grp("lip_bolts", [cyl("nut", [0, 0, 0], .018, .035, STEEL, axis="z")], at=[0, 0, 1.97], repeat=rad(18, .632, "z"))]
    R = .09; r = .045; y = -.60
    pipe = [cyl("run", [0, y, .93], r, .66-2*R+.02, STEEL, axis="z"),
            bend("elbow_a", R, r, "x", [0, y+R, .60+R], [-.1, -.2, -.2], [.1, 0, 0], STEEL),
            bend("elbow_b", R, r, "x", [0, y+R, 1.26-R], [-.1, -.2, 0], [.1, 0, .2], STEEL),
            cyl("stub_a", [0, (y+R-.42)/2, .60], r, -.40-y-R+.04, STEEL), cyl("stub_b", [0, (y+R-.42)/2, 1.26], r, -.40-y-R+.04, STEEL),
            cyl("collar_a", [0, y, .60+R], 1.3*r, .035, BRONZE, axis="z"), cyl("collar_b", [0, y, 1.26-R], 1.3*r, .035, BRONZE, axis="z"),
            cyl("flange_a", [0, -.41, .60], 1.7*r, .05, BRONZE), cyl("flange_b", [0, -.41, 1.26], 1.7*r, .05, BRONZE)]
    metal.append(grp("belly_pipes", [grp("one", pipe, at=[.15, 0, 0])], mirror="x"))
    acc = [zring("mark", 1.73, 1.78, .736, .70, ACCENT)]
    return ("Turbofan. Bolted flange on z=0, rear cowl, open middle section showing the core with copper coil rings between four structural rails, "
            "hinged gear pods on both sides and a vented box on top, belly pipes with collared elbows, thick intake cowl with a 20-blade fan and spinner facing +z.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def jet():
    def tank(n, a, z0, z1, rr, r):
        return grp(n, [grp("t", [zc("body", z0, z1, r, HULL_L, round=.25),
                                 grp("straps", [zring("strap", -.025, .025, r+.018, r-.04, FRAME)], at=[0, 0, (z0+z1)/2], repeat=lin(nz=2, sz=z1-z0-.29)),
                                 zc("end", z1-.02, z1+.05, r*.45, STEEL, round=.2),
                                 box("saddle", [0, -r, (z0+z1)/2], [.09, .14, .07], FRAME, repeat=lin(nz=2, sz=z1-z0-.29))], at=[0, rr, 0])], rotate=[0, 0, a])
    petal = [box("leaf", [0, 0, 0], [.17, .045, .48], HULL, round=.15, rotate=[-12, 0, 0]),
             box("spine", [0, .028, 0], [.045, .04, .46], HULL_L, round=.3, rotate=[-12, 0, 0])]
    hull = [grp("intake", [zl("skin", [[.54, 1.82], [.60, 2.00], [.60, 2.20], [.56, 2.36]], HULL),
                           zc("duct", 1.86, 2.5, .47, DARK, mode="sub"),
                           zc("seam", 2.03, 2.05, .8, DARK, mode="seam", blend=.01)]),
            zring("lip", 2.33, 2.43, .575, .46, HULL_L),
            zring("intake_band", 1.78, 1.88, .59, .4, HULL_L),
            grp("compressor", [zc("drum", 1.34, 1.80, .44, HULL, round=.03),
                               zc("seam_a", 1.48, 1.50, .7, DARK, mode="seam", blend=.012), zc("seam_b", 1.64, 1.66, .7, DARK, mode="seam", blend=.012),
                               box("seam_l", [0, .45, 1.57], [.012, .2, .46], DARK, mode="seam", blend=.008)]),
            zring("flange_a", 1.28, 1.36, .49, .3, HULL_L),
            zring("flange_b", .86, .94, .46, .3, HULL_L),
            grp("turbine", [zc("drum", .46, .88, .41, HULL, round=.03), zc("seam", .66, .68, .7, DARK, mode="seam", blend=.012)]),
            zring("nozzle_ring", .43, .53, .46, .3, HULL_L),
            tank("tank_top", 0, .72, 1.72, .57, .12),
            tank("tank_low_l", 142, .62, 1.62, .55, .095),
            tank("tank_low_r", -142, .62, 1.62, .55, .095),
            grp("gearbox", [box("body", [.52, 0, 1.30], [.24, .34, .52], HULL_L, round=.1),
                            box("lid", [.65, 0, 1.30], [.05, .24, .36], HULL, round=.1),
                            box("lid_line", [.68, 0, 1.30], [.05, .17, .29], DARK, mode="seam", blend=.008),
                            latch("latch", [.69, -.09, 1.42], rotate=[0, 90, 0])], mirror="x")]
    frame = [zc("core", .5, 1.95, .28, HULL),
             zc("combustor", .9, 1.32, .33, HULL),
             cyl("combustor_ribs", [0, 0, 1.11], .36, .03, STEEL, axis="z", repeat=lin(nz=5, sz=.075)),
             grp("cans", [zc("can", .92, 1.30, .075, BRONZE, round=.2)], repeat=rad(8, .38, "z")),
             zc("fan_back", 1.84, 1.94, .49, DARK),
             zl("tail_stem", [[.19, .04], [.17, .2], [.22, .42], [.30, .52]], FRAME),
             grp("rails", [grp("four", [box("rail", [0, 0, 1.11], [.08, .07, 1.42], STEEL, round=.2)], repeat=rad(4, .47, "z"))], rotate=[0, 0, 45]),
             grp("liner", [zl("skin", [[.34, .10], [.40, .28], [.43, .50]], FRAME),
                           zl("bore", [[.29, .02], [.30, .10], [.36, .28], [.37, .46]], DARK, mode="sub")]),
             ribs_round("liner_ribs", .28, .335, 12, [.02, .045, .36], FRAME, -12)]
    fan_h = .15
    metal = [mount(.24),
             grp("petals", petal, at=[0, 0, .31], repeat=rad(14, .415, "z")),
             grp("fan", [box("root", [0, -fan_h/2, 0], [.07, fan_h+.02, .02], STEEL, rotate=[0, 28, 0]),
                         box("tip", [0, fan_h/2, 0], [.095, fan_h+.02, .016], STEEL, rotate=[0, 46, 0])], at=[0, 0, 2.08], repeat=rad(22, .33, "z")),
             zc("fan_hub", 1.88, 2.18, .18, STEEL),
             zl("spinner", [[.18, 2.16], [.14, 2.28], [.07, 2.42], [0, 2.50]], HULL_L),
             grp("lip_bolts", [cyl("nut", [0, 0, 0], .016, .03, STEEL, axis="z")], at=[0, 0, 2.43], repeat=rad(16, .518, "z"))]
    R = .10; r = .05; X = .57
    pipe = [cyl("run", [X, 0, 1.11], r, 1.06-2*R+.02, STEEL, axis="z"),
            bend("elbow_a", R, r, "y", [X-R, 0, .58+R], [0, -.1, -.2], [.2, .1, 0], STEEL),
            bend("elbow_b", R, r, "y", [X-R, 0, 1.64-R], [0, -.1, 0], [.2, .1, .2], STEEL),
            cyl("stub_a", [(X-R+.38)/2, 0, .58], r, X-R-.38+.03, STEEL, axis="x"), cyl("stub_b", [(X-R+.42)/2, 0, 1.64], r, X-R-.42+.03, STEEL, axis="x"),
            cyl("collar_a", [X, 0, .58+R], 1.3*r, .035, BRONZE, axis="z"), cyl("collar_b", [X, 0, 1.64-R], 1.3*r, .035, BRONZE, axis="z"),
            cyl("flange_a", [.42, 0, .58], 1.7*r, .05, BRONZE, axis="x"), cyl("flange_b", [.45, 0, 1.64], 1.7*r, .05, BRONZE, axis="x")]
    metal.append(grp("side_pipes", [grp("turn", pipe, rotate=[0, 0, -28])], mirror="x"))
    acc = [zring("mark", 2.12, 2.17, .608, .57, ACCENT)]
    return ("Open jet engine. Flange on z=0 on a tail stem inside a ribbed petal exhaust, exposed turbine, combustor with eight burner cans and compressor "
            "drums held by four rails, strapped tanks, side gearboxes, collared pipe loops, and a thick intake with fan and spinner facing +z.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def twin():
    X = .55
    def pair(n, kids): return grp(n, [grp("one", kids, at=[X, 0, 0])], mirror="x")
    def leaf(n, w, end, c):
        rr = w*.36
        return [box("plate", [0, 0, (end-rr-.25)/2], [w, .04, end-rr+.25], c),
                cut("taper", [w/2+.085, 0, -.02], [.2, .2, .7], c, rotate=[0, -3, 0], mirror="x"),
                cyl("tip", [0, 0, end-rr], rr, .04, c)]
    outer = [grp("leaf", leaf("o", .25, .24, HULL_L)+[box("spine", [0, .028, -.05], [.045, .035, .38], HULL, round=.3)], rotate=[10, 0, 0])]
    inner = [grp("leaf", [box("plate", [0, 0, -.03], [.17, .035, .44], HULL_D, round=.1)], rotate=[10, 0, 0])]
    hull = [pair("drums", [zc("drum", .16, 1.10, .44, HULL, round=.06),
                           zring("rear_band", .22, .34, .475, .38, HULL_L), zring("front_band", .96, 1.10, .475, .38, HULL_L),
                           zc("seam_a", .46, .475, .7, DARK, mode="seam", blend=.012),
                           box("step", [.3, .3, .72], [.4, .4, .34], DARK, mode="seam", blend=.01),
                           zring("actuator_ring", 1.16, 1.28, .465, .36, HULL_L)]),
            grp("access_drum", [grp("armour", [box("plate", [.44, 0, .71], [.09, .40, .46], HULL_L, round=.1),
                                               box("line", [.49, 0, .71], [.06, .28, .34], DARK, mode="seam", blend=.008),
                                               latch("latch", [.49, -.10, .71], rotate=[0, 90, 0])]),
                                grp("top_hatch", [box("lid", [0, .435, .72], [.32, .08, .44], HULL_L, round=.1),
                                                  box("slot", [0, .48, .66], [.18, .05, .03], DARK, mode="sub", repeat=lin(nz=4, sz=.06))])], at=[X, 0, 0]),
            grp("saddle", [box("bridge", [0, .02, .66], [.36, .50, .72], HULL, round=.08),
                           box("spine", [0, .29, .66], [.24, .09, .60], HULL_L, round=.2),
                           box("hatch_line", [0, .33, .66], [.15, .08, .36], DARK, mode="seam", blend=.01),
                           box("front_slot", [0, .02, 1.02], [.20, .045, .1], DARK, mode="sub", repeat=lin(ny=4, sy=.09))])]
    frame = [box("backplate", [0, 0, .12], [1.0, .42, .12], FRAME, round=.08),
             box("cross", [0, -.28, .66], [.5, .1, .5], FRAME, round=.1),
             pair("necks", [zc("rear_cap", .08, .2, .30, FRAME, round=.15), zc("core", 1.06, 1.30, .36, FRAME),
                            grp("liner", [zl("skin", [[.40, 1.24], [.385, 1.45], [.33, 1.66]], FRAME),
                                          zl("bore", [[.20, 1.27], [.31, 1.36], [.31, 1.48], [.27, 1.67], [.265, 1.75]], DARK, mode="sub")]),
                            ribs_round("liner_ribs", 1.52, .292, 14, [.02, .04, .28], HULL_D, 11),
                            zc("flame_plate", 1.26, 1.34, .24, DARK),
                            zl("cone", [[.11, 1.32], [.08, 1.45], [0, 1.60]], FRAME)])]
    metal = [mount(.30),
             pair("petals", [grp("turn", [grp("ring", inner, at=[0, 0, 1.45], repeat=rad(10, .372, "z"))], rotate=[0, 0, 18]),
                             grp("ring", outer, at=[0, 0, 1.45], repeat=rad(10, .40, "z"))]),
             pair("rams", [grp("ram", [box("foot", [0, 0, 1.04], [.09, .08, .08], FRAME, round=.1),
                                       cyl("barrel", [0, 0, 1.15], .035, .2, STEEL, axis="z", round=.1),
                                       cyl("gland", [0, 0, 1.25], .048, .05, FRAME, axis="z", round=.1)], repeat=rad(6, .475, "z"))]),
             pair("lip_bolts", [grp("n", [cyl("nut", [0, 0, 0], .014, .025, STEEL, axis="z")], at=[0, 0, 1.11], repeat=rad(14, .455, "z"))])]
    R = .09; r = .045; y = .40
    pipe = [cyl("run", [0, y, .66], r, .60-2*R+.02, STEEL, axis="z"),
            bend("elbow_a", R, r, "x", [0, y-R, .36+R], [-.1, 0, -.2], [.1, .2, 0], STEEL),
            bend("elbow_b", R, r, "x", [0, y-R, .96-R], [-.1, 0, 0], [.1, .2, .2], STEEL),
            cyl("stub_a", [0, (y-R+.26)/2, .36], r, y-R-.26+.03, STEEL), cyl("stub_b", [0, (y-R+.26)/2, .96], r, y-R-.26+.03, STEEL)]
    y2 = .55
    run = [cyl("run", [0, y2, .64], .055, .68-2*R+.02, STEEL, axis="z"),
           bend("elbow_a", R, .055, "x", [0, y2-R, .30+R], [-.1, 0, -.2], [.1, .2, 0], STEEL),
           bend("elbow_b", R, .055, "x", [0, y2-R, .98-R], [-.1, 0, 0], [.1, .2, .2], STEEL),
           cyl("stub_a", [0, (y2-R+.42)/2, .30], .055, y2-R-.42+.03, STEEL), cyl("stub_b", [0, (y2-R+.42)/2, .98], .055, y2-R-.42+.03, STEEL),
           cyl("flange_a", [0, .45, .30], .09, .05, FRAME), cyl("flange_b", [0, .45, .98], .09, .05, FRAME),
           cyl("coupling", [0, y2, .64], .075, .10, HULL_L, axis="z", round=.15)]
    metal.append(grp("pipe_drum", [grp("turn", run, rotate=[0, 0, 32])], at=[-X, 0, 0]))
    metal.append(grp("saddle_pipes", [grp("one", pipe, at=[.13, 0, 0])], mirror="x"))
    acc = [zring("mark", .86, .91, .448, .41, ACCENT, at=[X, 0, 0])]
    return ("Twin engine block. Flange and backplate on z=0, two armoured drums joined by a saddle bridge with collared pipes on top; each ends in an "
            "actuator ring with six rams, twelve converging petals and a thick ribbed liner with flame holder facing +z.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def fans():
    X = 1.12; zp = .56
    # each pod is drawn along local +z and turned so that local z is world up; local -y is the front
    def pods(n, kids): return grp(n, [grp("pod", kids, at=[X, 0, zp], rotate=[-90, 0, 0])], mirror="x")
    hull = [pods("ducts", [zl("skin", [[.46, -.30], [.55, -.14], [.56, .28], [.53, .46]], HULL_L),
                           zc("bore", -.6, .7, .415, DARK, mode="sub"),
                           zc("seam_a", -.09, -.075, .8, DARK, mode="seam", blend=.01),
                           box("seam_front", [0, -.55, .11], [.34, .3, .26], DARK, mode="seam", blend=.01),
                           box("seam_side", [.55, 0, .12], [.3, .24, .30], DARK, mode="seam", blend=.01),
                           zring("top_lip", .43, .52, .545, .40, HULL), zring("band", .28, .34, .575, .45, HULL),
                           grp("hatch", [box("lid", [.56, 0, .12], [.05, .18, .22], HULL, round=.1),
                                         box("lid_line", [.59, 0, .12], [.04, .12, .16], DARK, mode="seam", blend=.006)]),
                           grp("nozzle", [zl("shell", [[.41, -.55], [.47, -.42], [.49, -.28]], HULL),
                                          zl("bore", [[.36, -.64], [.365, -.55], [.415, -.28]], DARK, mode="sub")]),
                           zring("exhaust_ring", -.66, -.53, .43, .355, HULL_L),
                           grp("vanes", [grp("rows", [box("vane", [0, 0, 0], [.76, .022, .10], STEEL, rotate=[25, 0, 0])], at=[0, 0, -.60], repeat=lin(ny=4, sy=.17)),
                                         cyl("clip", [0, 0, -.60], .37, .2, STEEL, axis="z", mode="intersect")]),
                           ribs_round("nozzle_slats", -.40, .465, 18, [.055, .04, .22], FRAME, -14)]),
            grp("bridge", [box("body", [0, 0, .52], [.66, .56, .86], HULL_L, round=.08),
                           cut("bev", [.33, .28, .52], [.17, .17, 1.2], HULL_L, rotate=[0, 0, 45], mirror="xy"),
                           box("side_line", [.33, 0, .52], [.2, .26, .5], DARK, mode="seam", blend=.01, mirror="x"),
                           cut("deck", [0, .29, .56], [.36, .08, .5], HULL_D),
                           grp("steps", [box("a", [.33, .2, .80], [.3, .3, .3], DARK), box("b", [.33, .0, .94], [.2, .3, .3], DARK)], mode="seam", blend=.012, mirror="x")]),
            grp("deck_gear", [box("console", [0, .26, .56], [.30, .07, .42], HULL, round=.1),
                              box("vent", [0, .30, .48], [.2, .04, .03], DARK, mode="sub", repeat=lin(nz=3, sz=.06)),
                              box("cap", [0, .30, .68], [.14, .05, .09], HULL_L, round=.2)]),
            grp("front_hatch", [box("lid", [0, .03, .96], [.34, .30, .05], HULL, round=.15),
                                box("lid_line", [0, .03, .99], [.26, .22, .04], DARK, mode="seam", blend=.008),
                                latch("latch", [.09, .03, .995], rotate=[0, 0, 90])])]
    frame = [pods("guts", [box("strut", [0, 0, .08], [.05, .25, .07], FRAME, repeat=rad(5, .31, "z")),
                           zc("motor", -.05, .30, .19, FRAME, round=.15),
                           zl("tail", [[0, -.34], [.09, -.22], [.16, -.04]], FRAME)]),
             box("rear_plate", [0, 0, .09], [.56, .44, .08], FRAME, round=.08),
             cyl("shoulder", [.47, 0, zp], .17, .32, FRAME, axis="x", mirror="x"),
             grp("belly", [cyl("drum", [0, -.33, .52], .24, .14, FRAME, round=.1),
                           cyl("ridge", [0, -.40, .52], .265, .035, FRAME, round=.2)])]
    fan_h = .12
    metal = [mount(.26),
             pods("fan", [grp("blades", [box("root", [0, -fan_h/2, 0], [.09, fan_h+.02, .022], STEEL, rotate=[0, 26, 0]),
                                          box("tip", [0, fan_h/2, 0], [.125, fan_h+.02, .018], STEEL, rotate=[0, 44, 0])], at=[0, 0, .34], repeat=rad(16, .295, "z")),
                          zc("hub", .26, .42, .18, STEEL, round=.1),
                          zl("spinner", [[.17, .40], [.12, .48], [0, .56]], HULL_D),
                          grp("lip_bolts", [cyl("nut", [0, 0, 0], .016, .03, STEEL, axis="z")], at=[0, 0, .525], repeat=rad(14, .475, "z"))]),
             grp("trunnions", [cyl("collar_in", [.355, 0, zp], .22, .06, HULL, axis="x", round=.15),
                               cyl("collar_out", [.57, 0, zp], .22, .08, HULL, axis="x", round=.15),
                               cyl("gear", [.45, 0, zp], .235, .06, STEEL, axis="x"),
                               grp("teeth", [box("tooth", [0, 0, 0], [.06, .045, .04], STEEL)], at=[.45, 0, zp], repeat=rad(18, .245, "x")),
                               cyl("pinion", [.45, .23, zp+.21], .075, .08, BRONZE, axis="x", round=.1),
                               box("tilt_motor", [.37, .21, zp+.19], [.14, .12, .12], FRAME, round=.15)], mirror="x"),
             grp("cable", [{"name": "run", "points": [[.24, .29, .80, .024], [.34, .40, .88, .024], [.52, .38, .93, .024], [.66, .26, .95, .024], [.73, .2, .93, .024]], "color": RUBBER, "blend": 0},
                           cyl("gland_bridge", [.24, .29, .80], .045, .07, STEEL, round=.15),
                           {"name": "gland_pod", "brush": "cylinder", "from": [.74, .2, .91], "to": [.70, .2, .96], "radius": .045, "color": STEEL, "blend": 0}], mirror="x"),
             cyl("belly_cap", [0, -.43, .52], .13, .05, STEEL, round=.2)]
    acc = [pods("marks", [zring("mark", -.24, -.17, .535, .46, ACCENT)])]
    return ("Twin lift fans. Bolted flange on the rear (z=0) of a bevelled centre bridge with deck console and front hatch; two trunnion shafts carry "
            "vertical ducted fans with thick lips, 16 blades on a strutted motor, and ribbed lower nozzles.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"thrusters_six": six, "engine_turbofan": turbofan, "engine_jet_open": jet, "engine_twin": twin, "fan_tiltrotor_pair": fans}
    for t in sys.argv[1:] or types:
        d = ENG / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
