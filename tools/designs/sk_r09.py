"""Batch R09: sk_09 reworked to the FORM RULES (moulded cowls, castings, stepped seams, no colour-only rings). Usage: python tools/designs/sk_r09.py [type ...]"""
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


def B(s, blend): return s | {"blend": blend}
def sline(n, kids, depth=.008): return grp(n, kids, mode="seam", blend=depth)
def pb(n, at, size, r=.2, c=DARK, **k): return box(n, at, size, c, round=r, **k)
def lip(R, r, z, c=HULL_L, blend=.022): return grp("lip", [torus("ring", R, r, "z", c, at=(0, 0, z))], blend=blend)
def turned(n, a, kids, **k): return grp(n, kids, rotate=[0, 0, a], **k)


def six():
    cx, cy = .54, .59
    def six_of(n, kids, **k): return grp(n, [grp("cell", kids, repeat=lin(3, 2, 1, cx, cy, 0))], **k)
    R = .09; r = .045; y1 = cy/2; z = .72; X = cx+.33; top_y = .63
    # one casting per can: can, its two flanges, throat collar and throat; pipe bosses forged on
    cans = six_of("cans", [zc("can", .16, .86, .232, HULL, round=.2),
                           B(zc("band_rear", .22, .30, .256, HULL_L, round=.15), .004), B(zc("band_front", .76, .86, .256, HULL_L, round=.15), .004),
                           B(zc("throat", .84, .99, .13, HULL_D), .018), B(zc("throat_collar", .90, .97, .185, HULL_L, round=.15), .012),
                           B(cyl("throat_rib", [0, 0, .875], .165, .022, HULL_D, axis="z"), .006),
                           sline("joint", [zc("aft", 0, .50, .5, DARK), pb("tongue", [0, .24, .52], [.19, .3, .16], .25, blend=.03)])])
    casting = grp("block", [cans, cyl("boss_side", [cx+.232, y1, z], .075, .05, HULL_L, axis="x", round=.2, blend=.02, mirror="xy")])
    bells = six_of("bells", [bell("bell", .95, 1.40, .10, .215, .035, HULL, 12),
                             zl("cone", [[.085, .95], [.06, 1.04], [0, 1.14]], STEEL)])
    hatches = grp("hatches", [box("lid", [0, cy/2+.232, .55], [.17, .035, .24], HULL_L, round=.25),
                              latch("latch", [0, cy/2+.255, .47])], repeat=lin(nx=3, sx=cx), mirror="y")
    frame = [grp("chassis", [clip_plate("backplate", 2*cx+.52, cy+.52, .11, .14, FRAME, at=(0, 0, .07), bevel=.025),
                             box("beam", [0, 0, .34], [2*cx+.1, .15, .09], FRAME, round=.2, blend=.03, repeat=lin(nz=2, sz=.36)),
                             box("post", [cx/2, 0, .52], [.09, cy, .46], FRAME, round=.2, blend=.03, mirror="x"),
                             grp("gussets", [grp("gusset", [box("web", [0, 0, .27], [.045, .12, .22], FRAME, round=.2),
                                                            cut("slope", [0, .08, .40], [.1, .14, .2], FRAME, rotate=[45, 0, 0])], at=[cx+.17, cy/2+.18, 0], rotate=[0, 0, -45])], mirror="xy", blend=.02)])]
    side = [bend("elbow_low", R, r, "z", [X-R, R, z], [0, -.2, -.1], [.2, 0, .1], STEEL),
            cyl("riser", [X, y1/2, z], r, y1-2*R+.02, STEEL),
            bend("elbow_up", R, r, "z", [X-R, y1-R, z], [0, 0, -.1], [.2, .2, .1], STEEL),
            cyl("into", [(X-R+cx+.2)/2, y1, z], r, X-R-cx-.2+.02, STEEL, axis="x"),
            cyl("flange_can", [cx+.262, y1, z], 1.7*r, .03, STEEL, axis="x", round=.15, blend=.012),
            cyl("collar_a", [X, R, z], 1.25*r, .035, STEEL, round=.15, blend=.004), cyl("collar_b", [X, y1-R, z], 1.25*r, .035, STEEL, round=.15, blend=.004)]
    pipes = [grp("header_net", [cyl("header", [0, 0, z], r, 2*(X-R)+.02, STEEL, axis="x"),
                                cyl("header_coupling", [cx/2, 0, z], 1.4*r, .09, STEEL, axis="x", round=.15, blend=.005, mirror="x"),
                                grp("pipes", side, mirror="xy")]),
             grp("top_net", [cyl("top_header", [0, top_y, z], r, 2*(X-R)+.02, STEEL, axis="x"),
                             grp("top_riser", [cyl("riser", [X, (y1+top_y-R)/2, z], r, top_y-R-y1+.02, STEEL),
                                               bend("elbow_top", R, r, "z", [X-R, top_y-R, z], [0, 0, -.1], [.2, .2, .1], STEEL)], mirror="x"),
                             cyl("top_stub", [0, (.52+top_y)/2, z], r, top_y-.52, STEEL, blend=.014, repeat=lin(nx=3, sx=cx)),
                             cyl("top_flange", [0, .535, z], 1.7*r, .035, STEEL, round=.15, blend=.012, repeat=lin(nx=3, sx=cx))])]
    metal = [mount(.34), *pipes,
             grp("rear_bolts", [cyl("nut", [0, 0, 0], .022, .035, STEEL, axis="z")], at=[0, 0, .065], repeat=rad(12, .44, "z")),
             cyl("connector", [.64, 0, .045], .075, .07, STEEL, axis="z", round=.15, mirror="x"),
             six_of("lip_bolts", [grp("n", [cyl("nut", [0, 0, 0], .013, .025, STEEL, axis="z", round=.25)], at=[0, 0, 1.425], repeat=rad(10, .232, "z"))])]
    return ("Six-thruster cluster, 3 x 2. Bolted flange and cast chassis on z=0 holding six cast cans, each with flanges, throat and a ribbed bell; "
            "one header pipe between the rows feeds the outer cans from forged bosses by elbows. Latched hatches top and bottom.",
            [L("Hull", [casting, bells, hatches], .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def fanblades(n, z, count, hub, tip, chord, c):
    h = (tip-hub)/2
    return grp(n, [box("root", [0, -h/2, 0], [chord*.75, h+.02, .022], c, rotate=[0, 28, 0]),
                   box("tip", [0, h/2, 0], [chord, h+.02, .018], c, rotate=[0, 48, 0])], at=[0, 0, z], repeat=rad(count, (hub+tip)/2, "z"))


def turbofan():
    cowl = grp("cowl", [zl("skin", [[.66, 1.22], [.72, 1.42], [.73, 1.66], [.685, 1.91]], HULL),
                        B(zc("aft_flange", 1.20, 1.28, .722, HULL_L, round=.2), .004),
                        zc("duct", 1.15, 2.1, .575, DARK, mode="sub", blend=.006),
                        lip(.632, .063, 1.908),
                        sline("joint", [zc("aft", 1.0, 1.42, .9, DARK), pb("tongue", [0, -.7, 1.45], [.46, .5, .18], .25, blend=.05)], .018),
                        sline("covers", [turned("turn", -45, [pb("main", [0, .72, 1.63], [.34, .3, .24], .2), pb("step", [.08, .72, 1.76], [.18, .3, .12], .25, blend=.035)])], .018) | {"mirror": "x"}])
    rear = grp("rear_cowl", [zl("skin", [[.60, .14], [.685, .28], [.70, .62]], HULL),
                             B(zc("front_flange", .57, .66, .722, HULL_L, round=.2), .004),
                             box("notch", [0, 0, .15], [.14, .2, .5], DARK, mode="sub", round=.35, blend=.022, repeat=rad(8, .72, "z")),
                             sline("joint", [zc("aft", 0, .46, .9, DARK), pb("tongue", [0, .7, .47], [.3, .4, .14], .3, blend=.04)], .018)])
    top = grp("top_box", [box("body", [0, .70, .96], [.42, .18, .68], HULL, round=.35),
                          box("neck", [0, .50, .96], [.24, .30, .46], HULL, round=.25, blend=.035)])
    lids = grp("top_lid", [box("lid", [0, .80, .96], [.30, .05, .46], HULL_L, round=.3),
                           box("vent", [0, .83, .84], [.20, .06, .035], DARK, mode="sub", round=.4, repeat=lin(nz=4, sz=.07))])
    side = grp("side_pods", [grp("casting", [box("pod", [.70, 0, .98], [.17, .40, .62], HULL, round=.4),
                                             box("neck", [.50, 0, .98], [.34, .22, .36], HULL, round=.25, blend=.035)]),
                             box("pod_lid", [.785, 0, .98], [.04, .27, .42], HULL_L, round=.4),
                             cyl("hinge", [.79, .145, .98], .024, .30, STEEL, axis="z", round=.2),
                             box("clasp", [.80, -.12, 1.10], [.04, .07, .06], STEEL, round=.3, repeat=lin(nz=2, sz=-.24))], mirror="x")
    latches = grp("cowl_latches", [turned("turn", -45, [box("latch", [-.09, .722, 1.54], [.05, .03, .08], STEEL, round=.35, repeat=lin(nx=2, sx=.14))])], mirror="x")
    def drum(n, z, rr, c):
        return grp(n, [zc("body", z-.11, z+.11, rr, c, round=.12), zc("groove", z-.008, z+.008, .8, DARK, mode="seam", blend=.012),
                       cut("teeth", [0, 0, z+.075], [.04, .07, .09], c, repeat=rad(24, rr, "z"))], blend=.012)
    core = grp("core_cast", [zc("core", .2, 1.42, .34, HULL_L), drum("drum_low", .76, .55, HULL_L),
                             B(cyl("tail_cone_plate", [0, 0, .16], .50, .08, HULL_L, axis="z", round=.3), .03)])
    frame = [core, drum("drum_high", 1.07, .52, BRONZE),
             grp("rails", [grp("four", [box("rail", [0, 0, .92], [.07, .06, .72], HULL_L, round=.25),
                                        box("foot", [0, -.01, .66], [.13, .08, .07], HULL_L, round=.25, blend=.018),
                                        box("foot_f", [0, -.01, 1.18], [.13, .08, .07], HULL_L, round=.25, blend=.018)], repeat=rad(4, .65, "z"))], rotate=[0, 0, 45]),
             zc("fan_back", 1.30, 1.40, .59, DARK)]
    R = .09; r = .045; y = -.65; a, b = .73, 1.11
    pipe = [cyl("run", [0, y, (a+b)/2], r, b-a-2*R+.02, STEEL, axis="z"),
            bend("elbow_a", R, r, "x", [0, y+R, a+R], [-.1, -.2, -.2], [.1, 0, 0], STEEL),
            bend("elbow_b", R, r, "x", [0, y+R, b-R], [-.1, -.2, 0], [.1, 0, .2], STEEL),
            cyl("collar_a", [0, y, a+R], 1.25*r, .03, STEEL, axis="z", round=.2, blend=.004), cyl("collar_b", [0, y, b-R], 1.25*r, .03, STEEL, axis="z", round=.2, blend=.004),
            cyl("boss_a", [0, -.55, a], 1.6*r, .04, STEEL, round=.2, blend=.012), cyl("boss_b", [0, -.55, b], 1.6*r, .04, STEEL, round=.2, blend=.012)]
    metal = [mount(.42),
             grp("core_pipes", [cyl("core_pipe", [.50, .27, .91], .045, .66, STEEL, axis="z"),
                                cyl("core_boss", [.50, .27, .65], .068, .05, STEEL, axis="z", round=.2, blend=.014, repeat=lin(nz=2, sz=.53))], mirror="xy"),
             fanblades("fan", 1.55, 20, .18, .585, .13, STEEL),
             grp("spinner_hub", [zc("fan_hub", 1.34, 1.66, .20, STEEL), B(zl("spinner", [[.195, 1.64], [.16, 1.77], [.08, 1.91], [0, 1.98]], STEEL), .006)]),
             grp("belly_pipes", [grp("one", pipe, at=[.15, 0, 0])], mirror="x"), latches]
    return ("Turbofan. Bolted flange on z=0, moulded rear cowl, open middle section showing the cast core with copper coil rings between four rails, "
            "faired gear pods on both sides and a vented box on top, belly pipes with elbows, moulded intake cowl with a rolled lip, 20-blade fan and spinner facing +z.",
            [L("Hull", [cowl, rear, top, lids, side], .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def jet():
    def tank(n, a, z0, z1, rr, r):
        return grp(n, [grp("t", [grp("shell", [zc("body", z0, z1, r, HULL_L, round=.55), B(zc("end", z1-.02, z1+.05, r*.45, HULL_L, round=.25), .012)]),
                                 grp("straps", [zring("strap", -.025, .025, r+.018, r-.04, FRAME)], at=[0, 0, (z0+z1)/2], repeat=lin(nz=2, sz=z1-z0-.29)),
                                 box("saddle", [0, -r, (z0+z1)/2], [.09, .14, .07], FRAME, round=.2, repeat=lin(nz=2, sz=z1-z0-.29))], at=[0, rr, 0])], rotate=[0, 0, a])
    petal = [box("leaf", [0, 0, 0], [.17, .045, .48], HULL, round=.25, rotate=[-12, 0, 0]),
             box("spine", [0, .028, 0], [.045, .04, .42], HULL, round=.6, blend=.014, rotate=[-12, 0, 0])]
    intake = grp("intake", [zl("skin", [[.54, 1.82], [.605, 2.02], [.605, 2.20], [.562, 2.37]], HULL),
                            B(zc("aft_flange", 1.78, 1.87, .59, HULL_L, round=.2), .006),
                            zc("duct", 1.70, 2.6, .47, DARK, mode="sub", blend=.006),
                            lip(.518, .055, 2.375),
                            sline("joint", [zc("aft", 1.6, 1.98, .8, DARK), pb("tongue", [0, -.6, 2.01], [.36, .4, .16], .25, blend=.04)], .018),
                            sline("covers", [turned("turn", -45, [pb("main", [0, .6, 2.14], [.28, .26, .2], .2), pb("step", [-.07, .6, 2.25], [.14, .26, .1], .25, blend=.03)])], .018) | {"mirror": "x"}])
    compressor = grp("compressor", [zc("drum", 1.34, 1.80, .44, HULL, round=.08), B(zc("flange_a", 1.28, 1.37, .49, HULL_L, round=.2), .012),
                                    sline("joint", [zc("aft", 1.0, 1.56, .7, DARK), pb("tongue", [.4, .2, 1.59], [.3, .24, .14], .3, blend=.04)], .018)])
    turbine = grp("turbine", [zc("drum", .46, .90, .41, HULL, round=.08), B(zc("flange_b", .86, .94, .46, HULL_L, round=.2), .012),
                              B(zc("nozzle_ring", .43, .53, .46, HULL_L, round=.2), .012), zc("seam", .66, .68, .7, DARK, mode="seam", blend=.018)])
    gear = grp("gearbox", [grp("casting", [box("body", [.52, 0, 1.30], [.24, .34, .52], HULL_L, round=.35),
                                           box("neck", [.39, 0, 1.30], [.20, .22, .34], HULL_L, round=.25, blend=.035)]),
                           box("lid", [.645, 0, 1.30], [.04, .24, .36], HULL, round=.4),
                           latch("latch", [.67, -.09, 1.42], rotate=[0, 90, 0])], mirror="x")
    hull = [intake, compressor, turbine, tank("tank_top", 0, .72, 1.72, .57, .12), tank("tank_low_l", 142, .62, 1.62, .55, .095),
            tank("tank_low_r", -142, .62, 1.62, .55, .095), gear]
    frame = [grp("core_cast", [zc("core", .5, 1.95, .28, HULL), B(zc("combustor", .9, 1.32, .33, HULL, round=.15), .02),
                               B(cyl("combustor_ribs", [0, 0, 1.11], .355, .03, HULL, axis="z", round=.2, repeat=lin(nz=5, sz=.075)), .006),
                               B(zl("tail_stem", [[.22, .04], [.175, .2], [.22, .42], [.30, .54]], HULL), .03)]),
             grp("cans", [zc("can", .92, 1.30, .075, BRONZE, round=.4)], repeat=rad(8, .38, "z")),
             zc("fan_back", 1.84, 1.94, .49, DARK),
             grp("rails", [grp("four", [box("rail", [0, 0, 1.11], [.08, .07, 1.42], STEEL, round=.3),
                                        box("foot", [0, -.02, .50], [.13, .10, .09], STEEL, round=.25, blend=.018),
                                        box("foot_f", [0, -.02, 1.80], [.13, .10, .09], STEEL, round=.25, blend=.018)], repeat=rad(4, .47, "z"))], rotate=[0, 0, 45]),
             grp("liner", [zl("skin", [[.34, .10], [.40, .28], [.43, .50]], FRAME),
                           zl("bore", [[.29, .02], [.30, .10], [.36, .28], [.37, .46]], DARK, mode="sub")]),
             ribs_round("liner_ribs", .28, .335, 12, [.02, .045, .36], FRAME, -12)]
    fan_h = .15
    R = .10; r = .05; X = .57
    pipe = [cyl("run", [X, 0, 1.11], r, 1.06-2*R+.02, STEEL, axis="z"),
            bend("elbow_a", R, r, "y", [X-R, 0, .58+R], [0, -.1, -.2], [.2, .1, 0], STEEL),
            bend("elbow_b", R, r, "y", [X-R, 0, 1.64-R], [0, -.1, 0], [.2, .1, .2], STEEL),
            cyl("stub_a", [(X-R+.38)/2, 0, .58], r, X-R-.38+.03, STEEL, axis="x"), cyl("stub_b", [(X-R+.42)/2, 0, 1.64], r, X-R-.42+.03, STEEL, axis="x"),
            cyl("collar_a", [X, 0, .58+R], 1.25*r, .035, STEEL, axis="z", round=.2, blend=.004), cyl("collar_b", [X, 0, 1.64-R], 1.25*r, .035, STEEL, axis="z", round=.2, blend=.004),
            cyl("boss_a", [.425, 0, .58], 1.6*r, .05, STEEL, axis="x", round=.2, blend=.014), cyl("boss_b", [.455, 0, 1.64], 1.6*r, .05, STEEL, axis="x", round=.2, blend=.014)]
    metal = [mount(.24),
             grp("petals", petal, at=[0, 0, .31], repeat=rad(14, .415, "z")),
             grp("fan", [box("root", [0, -fan_h/2, 0], [.07, fan_h+.02, .02], STEEL, rotate=[0, 28, 0]),
                         box("tip", [0, fan_h/2, 0], [.095, fan_h+.02, .016], STEEL, rotate=[0, 46, 0])], at=[0, 0, 2.08], repeat=rad(22, .33, "z")),
             grp("spinner_hub", [zc("fan_hub", 1.88, 2.18, .18, STEEL), B(zl("spinner", [[.175, 2.16], [.14, 2.28], [.07, 2.42], [0, 2.50]], STEEL), .006)]),
             grp("side_pipes", [grp("turn", pipe, rotate=[0, 0, -28])], mirror="x")]
    return ("Open jet engine. Flange on z=0 on a tail stem inside a petal exhaust, exposed turbine casting, combustor with eight burner cans and compressor "
            "drum held by four rails, strapped tanks, faired gearboxes, pipes out of bosses, and a moulded intake with a rolled lip, fan and spinner facing +z.",
            [L("Hull", hull, .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def twin():
    X = .55
    def pair(n, kids): return grp(n, [grp("one", kids, at=[X, 0, 0])], mirror="x")
    def leaf(w, end, c):
        rr = w*.36
        return [box("plate", [0, 0, (end-rr-.25)/2], [w, .04, end-rr+.25], c),
                cut("taper", [w/2+.085, 0, -.02], [.2, .2, .7], c, rotate=[0, -3, 0], mirror="x"),
                cyl("tip", [0, 0, end-rr], rr, .04, c)]
    outer = [grp("leaf", leaf(.25, .24, HULL_L)+[box("spine", [0, .028, -.05], [.045, .035, .38], HULL_L, round=.6, blend=.012)], rotate=[10, 0, 0])]
    inner = [grp("leaf", [box("plate", [0, 0, -.03], [.17, .035, .44], HULL_D, round=.2)], rotate=[10, 0, 0])]
    drums = pair("drums", [zc("drum", .16, 1.10, .44, HULL, round=.16),
                           B(zc("rear_band", .22, .33, .472, HULL_L, round=.2), .008), B(zc("front_band", .97, 1.10, .472, HULL_L, round=.2), .008),
                           B(zc("actuator_ring", 1.14, 1.28, .465, HULL_L, round=.15), .004), B(zc("ring_neck", 1.08, 1.16, .41, HULL), .012),
                           sline("joint", [zc("aft", 0, .46, .7, DARK), pb("tongue", [.3, -.3, .50], [.3, .3, .14], .3, blend=.04)], .012),
                           sline("cover", [turned("turn", -135, [pb("main", [0, .44, .74], [.30, .2, .26], .2), pb("step", [.08, .44, .87], [.14, .2, .12], .25, blend=.035)])], .01)])
    saddle = grp("saddle", [box("bridge", [0, .02, .66], [.36, .50, .72], HULL, round=.2),
                            box("spine", [0, .28, .66], [.22, .08, .60], HULL, round=.45, blend=.035)], blend=.07)
    hatches = [grp("access_drum", [grp("armour", [box("plate", [.445, 0, .71], [.08, .38, .44], HULL_L, round=.35), latch("latch", [.49, -.10, .71], rotate=[0, 90, 0])]),
                                   grp("top_hatch", [box("lid", [0, .44, .72], [.30, .07, .42], HULL_L, round=.3),
                                                     box("slot", [0, .48, .66], [.18, .05, .03], DARK, mode="sub", round=.4, repeat=lin(nz=4, sz=.06))])], at=[X, 0, 0]) | {"mirror": "x"},
               box("saddle_lid", [0, .325, .66], [.15, .03, .36], HULL_L, round=.4)]
    block = grp("block", [box("backplate", [0, 0, .12], [1.0, .42, .12], FRAME, round=.2),
                          box("cross", [0, -.28, .66], [.5, .1, .5], FRAME, round=.25, blend=.02),
                          pair("necks", [zc("rear_cap", .08, .2, .30, FRAME, round=.25)]) | {"blend": .03}])
    frame = [block, pair("aft_necks", [zc("core", 1.06, 1.30, .36, FRAME),
                             grp("liner", [zl("skin", [[.40, 1.24], [.385, 1.45], [.33, 1.66]], FRAME),
                                           zl("bore", [[.20, 1.27], [.31, 1.36], [.31, 1.48], [.27, 1.67], [.265, 1.75]], DARK, mode="sub")]),
                             ribs_round("liner_ribs", 1.52, .292, 14, [.02, .04, .28], HULL_D, 11),
                             zc("flame_plate", 1.26, 1.34, .24, DARK),
                             zl("cone", [[.11, 1.32], [.08, 1.45], [0, 1.60]], FRAME)])]
    metal = [mount(.30),
             pair("petals", [grp("turn", [grp("ring", inner, at=[0, 0, 1.45], repeat=rad(10, .372, "z"))], rotate=[0, 0, 18]),
                             grp("ring", outer, at=[0, 0, 1.45], repeat=rad(10, .40, "z"))]),
             pair("rams", [grp("ram", [box("foot", [0, 0, 1.04], [.09, .08, .08], FRAME, round=.25),
                                       cyl("barrel", [0, 0, 1.15], .035, .2, STEEL, axis="z", round=.1),
                                       cyl("gland", [0, 0, 1.25], .048, .05, FRAME, axis="z", round=.2)], repeat=rad(6, .475, "z"))]),
             pair("lip_bolts", [grp("n", [cyl("nut", [0, 0, 0], .014, .025, STEEL, axis="z", round=.25)], at=[0, 0, 1.11], repeat=rad(14, .455, "z"))])]
    R = .09
    def loop(y, r, z0, z1, foot):
        return [cyl("run", [0, y, (z0+z1)/2], r, z1-z0-2*R+.02, STEEL, axis="z"),
                bend("elbow_a", R, r, "x", [0, y-R, z0+R], [-.1, 0, -.2], [.1, .2, 0], STEEL),
                bend("elbow_b", R, r, "x", [0, y-R, z1-R], [-.1, 0, 0], [.1, .2, .2], STEEL),
                cyl("stub_a", [0, (y-R+foot)/2, z0], r, y-R-foot+.03, STEEL), cyl("stub_b", [0, (y-R+foot)/2, z1], r, y-R-foot+.03, STEEL),
                cyl("boss", [0, foot+.015, z0], 1.55*r, .045, STEEL, round=.2, blend=.014), cyl("boss_b", [0, foot+.015, z1], 1.55*r, .045, STEEL, round=.2, blend=.014)]
    metal.append(grp("pipe_drum", [grp("turn", loop(.55, .055, .30, .98, .43), rotate=[0, 0, 32])], at=[-X, 0, 0]))
    metal.append(grp("saddle_pipes", [grp("one", loop(.40, .045, .36, .96, .30), at=[.13, 0, 0])], mirror="x"))
    return ("Twin engine block. Flange and cast backplate on z=0, two drums and the saddle bridge between them as one faired casting with pipes out of bosses; "
            "each drum ends in an actuator ring with six rams, converging petals and a ribbed liner with flame holder facing +z.",
            [L("Hull", [grp("casting", [drums, saddle]), *hatches], .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def fans():
    X = 1.12; zp = .56
    # each pod is drawn along local +z and turned so that local z is world up; local -y is the front
    def pods(n, kids): return grp(n, [grp("pod", kids, at=[X, 0, zp], rotate=[-90, 0, 0])], mirror="x")
    ducts = pods("ducts", [zl("skin", [[.47, -.30], [.548, -.12], [.555, .22], [.522, .47]], HULL_L),
                           cyl("root_boss", [-.50, 0, 0], .235, .16, HULL_L, axis="x", round=.3, blend=.07),
                           zc("bore", -.6, .7, .415, DARK, mode="sub", blend=.006),
                           lip(.47, .052, .47, HULL_L, .025),
                           sline("joint", [zc("low", -.6, -.10, .8, DARK), pb("tongue", [0, .55, -.07], [.34, .3, .14], .3, blend=.04)], .01),
                           sline("cover", [pb("main", [-.03, -.55, .14], [.34, .3, .24], .2), pb("step", [.11, -.55, .27], [.16, .3, .12], .25, blend=.035)], .01),
                           box("lid", [.55, 0, .12], [.045, .18, .22], HULL, round=.4)])
    nozzle = pods("nozzles", [zl("shell", [[.41, -.55], [.47, -.42], [.49, -.28]], HULL),
                              B(zc("exhaust_flange", -.66, -.53, .43, HULL_L, round=.2), .012),
                              zl("bore", [[.355, -.70], [.365, -.55], [.415, -.28], [.42, -.20]], DARK, mode="sub"),
                              ribs_round("nozzle_slats", -.40, .465, 18, [.05, .035, .20], HULL, -14) | {"blend": .006}])
    vanes = pods("vanes", [grp("rows", [box("vane", [0, 0, 0], [.76, .022, .10], STEEL, rotate=[25, 0, 0])], at=[0, 0, -.60], repeat=lin(ny=4, sy=.17)),
                           cyl("clip", [0, 0, -.60], .37, .2, STEEL, axis="z", mode="intersect")])
    bridge = grp("bridge", [box("body", [0, 0, .52], [.66, .56, .86], HULL_L, round=.16),
                            cut("bev", [.33, .28, .52], [.17, .17, 1.2], HULL_L, rotate=[0, 0, 45], mirror="xy", blend=.045),
                            box("console", [0, .27, .56], [.30, .08, .42], HULL_L, round=.45, blend=.035),
                            cyl("shoulder", [.40, 0, zp], .19, .18, HULL_L, axis="x", round=.25, blend=.06, mirror="x"),
                            box("vent", [0, .31, .48], [.2, .04, .03], DARK, mode="sub", round=.4, repeat=lin(nz=3, sz=.06)),
                            sline("front", [pb("main", [0, .02, .95], [.44, .40, .2], .25), pb("step", [0, -.19, .95], [.22, .14, .2], .3, blend=.035)], .011)])
    hatch = grp("front_hatch", [box("lid", [0, .03, .955], [.32, .28, .05], HULL, round=.4), latch("latch", [.09, .03, .99], rotate=[0, 0, 90])])
    frame = [pods("guts", [box("strut", [0, 0, .08], [.05, .25, .07], FRAME, repeat=rad(5, .31, "z")),
                           B(zc("motor", -.05, .30, .19, FRAME, round=.3), .025),
                           B(zl("tail", [[0, -.34], [.09, -.22], [.175, -.03]], FRAME), .015)]),
             box("rear_plate", [0, 0, .09], [.56, .44, .08], FRAME, round=.2),
             grp("belly", [cyl("drum", [0, -.33, .52], .24, .14, FRAME, round=.3),
                           cyl("ridge", [0, -.40, .52], .262, .04, FRAME, round=.3, blend=.008),
                           cyl("cap", [0, -.43, .52], .13, .05, FRAME, round=.3, blend=.012)])]
    fan_h = .12
    metal = [mount(.26),
             pods("fan", [grp("blades", [box("root", [0, -fan_h/2, 0], [.09, fan_h+.02, .022], STEEL, rotate=[0, 26, 0]),
                                          box("tip", [0, fan_h/2, 0], [.125, fan_h+.02, .018], STEEL, rotate=[0, 44, 0])], at=[0, 0, .34], repeat=rad(16, .295, "z")),
                          grp("spinner_hub", [zc("hub", .26, .42, .18, STEEL, round=.1), B(zl("spinner", [[.17, .40], [.12, .48], [0, .56]], STEEL), .008)])]),
             grp("trunnions", [grp("shaft", [cyl("shaft", [.47, 0, zp], .15, .28, STEEL, axis="x"),
                                             cyl("collar_in", [.515, 0, zp], .21, .05, STEEL, axis="x", round=.2, blend=.01)]),
                               cyl("gear", [.43, 0, zp], .235, .05, STEEL, axis="x"),
                               grp("teeth", [box("tooth", [0, 0, 0], [.05, .045, .04], STEEL)], at=[.43, 0, zp], repeat=rad(18, .245, "x")),
                               cyl("pinion", [.43, .23, zp+.21], .075, .08, STEEL, axis="x", round=.2),
                               box("tilt_motor", [.36, .21, zp+.19], [.14, .12, .12], FRAME, round=.3)], mirror="x"),
             grp("cable", [{"name": "run", "points": [[.24, .29, .80, .024], [.34, .40, .88, .024], [.52, .38, .93, .024], [.66, .26, .95, .024], [.73, .2, .93, .024]], "color": RUBBER, "blend": 0},
                           cyl("gland_bridge", [.24, .29, .80], .045, .07, STEEL, round=.2),
                           {"name": "gland_pod", "brush": "cylinder", "from": [.74, .2, .91], "to": [.70, .2, .96], "radius": .045, "color": STEEL, "blend": 0}], mirror="x")]
    return ("Twin lift fans. Bolted flange on the rear (z=0) of a soft cast centre bridge with deck console and front hatch; two trunnion shafts carry "
            "vertical ducted fans, moulded with rolled lips and faired root bosses, 16 blades on a strutted motor, and ribbed lower nozzles.",
            [L("Hull", [ducts, nozzle, vanes, bridge, hatch], .5, .7), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


if __name__ == "__main__":
    types = {"thrusters_six": six, "engine_turbofan": turbofan, "engine_jet_open": jet, "engine_twin": twin, "fan_tiltrotor_pair": fans}
    for t in sys.argv[1:] or types:
        d = ENG / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
