"""Batch 14, scifi_kitbash nose fairing and five engines. Usage: python tools/designs/sk_14.py [type ...]  (writes the next candidate)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import *

PALE = "#bfe3f2"   # plasma glow only
PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"


# engines run along +z
def zc(n, z0, z1, r, c, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
def zl(n, prof, c, **k):
    mid = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [0, 0, mid], [[r, z-mid] for r, z in prof], c, rotate=[90, 0, 0], **k)
def zring(n, z0, z1, ro, ri, c, **k):
    return grp(n, [zc("o", z0, z1, ro, c, round=.04), zc("i", z0-.05, z1+.05, ri, c, mode="sub")], **k)
def around(n, count, kids, turn=0, **k):
    """`kids` (built at +y) copied `count` times about the z axis."""
    return grp(n, [grp("one", kids, repeat=rad(count, 0, "z"))], rotate=[0, 0, turn], **k)
def bend(n, R, r, axis, centre, lo, hi, c):
    """Quarter ring: a torus at `centre` kept inside the box lo..hi (relative to the centre)."""
    ring = {"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": R, "minor": r, "axis": axis, "color": c}
    return grp(n, [ring, box("quadrant", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")], at=centre)
def fan(n, z, r0, r1, count, c, pitch=32, chord=.1):
    l = r1-r0+.04
    return around(n, count, [grp("blade", [box("vane", [0, 0, 0], [chord, l, .022], c, rotate=[0, pitch, 0])], at=[0, (r0+r1)/2, z])])


def spline(n, pts, rr, c): return {"name": n, "points": [[*p, rr] for p in pts], "color": c, "blend": 0}


def nose():
    a, b, clip, L_ = .60, .52, .26, 2.45
    def plane(n, p, normal_axis, ang, c, **k):
        """Cutter whose inner face passes through p; its outward normal is +x or +-y, tipped `ang` degrees toward +z."""
        s, t = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        if normal_axis == "x": return box(n, [p[0]+1.5*t, p[1], p[2]+1.5*s], [3, 3, 4], c, mode="sub", rotate=[0, -ang, 0], **k)
        sg = 1 if normal_axis == "+y" else -1
        return box(n, [p[0], p[1]+sg*1.5*t, p[2]+1.5*s], [3, 3, 4], c, mode="sub", rotate=[sg*ang, 0, 0], **k)
    def body(c):
        return [box("block", [0, 0, L_/2], [2*a, 2*b, L_], c, round=.04),
                plane("side", [a, 0, .95], "x", math.degrees(math.atan((a-.2)/(L_-.95))), c, mirror="x"),
                plane("top", [0, b, .80], "+y", math.degrees(math.atan((b-.10)/(L_-.80))), c),
                plane("chin", [0, -b, 1.35], "-y", math.degrees(math.atan((b-.24)/(L_-1.35))), c)]
    def chamfers(c):
        d = (a+b-clip)/2**.5; ang = math.degrees(math.atan((d-.20)/(L_-.85)))
        def one(n, turn):
            # flat corner facet that follows the taper: a wide cutter in a frame turned onto the diagonal
            return grp(n, [grp("t", [box("p", [d+1.5*math.cos(math.radians(ang)), 0, .85+1.5*math.sin(math.radians(ang))], [3, 3, 4], c, rotate=[0, -ang, 0]),
                                     box("p_rear", [d+1.5, 0, 0], [3, 3, 1.72], c)], rotate=[0, 0, turn])], mode="sub")
        return [one("ch_ur", 45), one("ch_ul", 135), one("ch_ll", 225), one("ch_lr", 315)]
    def solid(c): return body(c) + chamfers(c)

    shell = grp("shell", solid(WHITE) + [
        # open rear: hollow bay from the mating face, open on top between two horns
        grp("bay", [box("in", [0, -.05, .42], [.90, .72, 1.04], HULL, round=.1),
                    box("notch", [0, .45, .28], [.74, .60, .90], HULL_D),
                    box("vee", [0, .50, .72], [.52, .5, .52], HULL_D, rotate=[0, 45, 0])], mode="sub"),
        box("tip_off", [0, 0, 2.55], [2, 2, 1.14], DARK, mode="sub"),
        box("ring_line", [0, 0, 1.45], [2, 2, .34], FRAME, mode="seam", blend=.012),
        box("hatch_line", [0, .5, 1.22], [.40, .8, .32], FRAME, mode="seam", blend=.01),
        box("intake", [.60, -.08, .60], [.14, .17, .46], FRAME, mode="sub", mirror="x"),
        box("intake_ramp", [.60, -.08, .89], [.12, .17, .34], FRAME, mode="sub", rotate=[0, -20, 0], mirror="x"),
        box("intake_vanes", [.555, -.08, .60], [.07, .022, .50], HULL_L, mirror="x", repeat=lin(ny=2, sy=.06)),
        grp("step_line", [box("a", [0, .60, .30], [1.6, .90, 1.0], FRAME), box("b", [0, .66, 1.00], [1.6, .88, .56], FRAME)], mode="seam", blend=.01),
        box("belly_line", [0, -.5, .95], [.5, .3, .9], FRAME, mode="seam", blend=.01)])
    tip = grp("tip", solid(FRAME) + [box("keep", [0, 0, 2.55], [2, 2, 1.16], FRAME, mode="intersect"),
                                     box("tip_line", [0, 0, 2.30], [2, 2, .02], DARK, mode="seam", blend=.01)])
    hull = [shell, tip]
    tang = .42/1.65
    ang = math.degrees(math.atan(tang))
    window = grp("window", [box("bezel", [0, .002, 0], [.28, .02, .24], STEEL, round=.2),
                            box("pane", [0, .010, 0], [.21, .012, .17], GLASS, round=.2)], at=[0, .52-(2.17-.80)*tang, 2.17], rotate=[ang, 0, 0])
    lens = [cyl("lens_ring", [0, -.07, 2.45], .085, .03, STEEL, axis="z", round=.2), cyl("lens", [0, -.07, 2.465], .055, .02, GLASS, axis="z", round=.3)]
    avionics = [box("unit_a", [-.21, .08, .79], [.30, .36, .22], HULL_L, round=.08), box("unit_b", [.21, -.03, .76], [.28, .24, .28], FRAME, round=.08),
                box("face_a", [-.21, .08, .675], [.22, .26, .02], DARK), box("face_b", [.21, -.03, .615], [.20, .16, .02], DARK),
                spline("cable", [[-.21, .24, .78], [-.14, .34, .79], [.04, .28, .77], [.21, .07, .76]], .022, RUBBER),
                cyl("gland_a", [-.21, .27, .78], .04, .05, STEEL), cyl("gland_b", [.21, .10, .76], .04, .05, STEEL)]
    frame = [box("bulkhead", [0, -.05, .93], [.94, .76, .08], HULL_D),
             box("ribs", [0, -.40, .48], [.92, .05, .07], FRAME, round=.2, repeat=lin(nz=3, sz=.28)),
             box("keel_rail", [.30, -.40, .50], [.08, .07, .90], FRAME, round=.2, mirror="x"),
             grp("horn_fins", [box("base", [.42, .46, .31], [.14, .12, .62], HULL),
                               box("base_rake", [.42, .54, .66], [.3, .2, .4], HULL, mode="sub", rotate=[35, 0, 0]),
                               box("fin", [.42, .59, .22], [.07, .22, .44], HULL_L),
                               box("rake", [.42, .74, .46], [.3, .3, .8], HULL_L, mode="sub", rotate=[40, 0, 0])], mirror="x")]
    metal = [bolt("bolts", [0, -.32, .97], r=.03, repeat=lin(3, 1, 1, .30, 0, 0)), *avionics, window, *lens]
    acc = [box("stripe", [.453, .60, .17], [.01, .06, .20], ACCENT, mirror="x")]
    return ("Nose fairing. Clipped-octagon shell (mating face 1.2 x 1.05 on z=0, the kit octagon at 0.75 scale) tapering through flat facets to a blunt dark "
            "tip at +z. The rear is an open bay with a bulkhead and ribs, open on top between two finned horns, so it slips over a hull front. Avionics and cabling on the bulkhead, "
            "flush flank intakes, sensor window and lens in the tip.",
            [L("Hull", hull, .45, .5), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def nacelle():
    cowl = grp("cowl", [zl("body", [[.46, .62], [.56, .80], [.62, 1.25], [.61, 1.75], [.55, 2.15], [.52, 2.24]], WHITE),
                        zc("duct", 1.55, 2.5, .43, DARK, mode="sub"),
                        zc("line_a", 1.02, 1.04, .9, FRAME, mode="seam", blend=.012), zc("line_b", 1.60, 1.62, .9, FRAME, mode="seam", blend=.012),
                        box("long_line", [0, 0, 1.31], [1.5, .02, .58], FRAME, mode="seam", blend=.01, rotate=[0, 0, 32]),
                        box("long_line2", [0, 0, 1.31], [1.5, .02, .58], FRAME, mode="seam", blend=.01, rotate=[0, 0, -32]),
                        box("hatch", [0, -.6, 1.3], [.3, .3, .42], FRAME, mode="seam", blend=.01)])
    # side fairings: a flat chamfered pod with a raised lug block
    ears = grp("ears", [box("pod", [.63, 0, 1.22], [.22, .34, .92], HULL_L, round=.12),
                        box("nose_cut", [.80, 0, 1.70], [.2, .6, .5], HULL_L, mode="sub", rotate=[0, 40, 0]),
                        box("tail_cut", [.80, 0, .74], [.2, .6, .5], HULL_L, mode="sub", rotate=[0, -40, 0]),
                        box("vent", [.74, 0, 1.30], [.10, .20, .36], DARK, mode="sub"),
                        box("slat", [.705, 0, 1.30], [.05, .21, .022], HULL_L, rotate=[0, 35, 0], repeat=lin(nz=5, sz=.07)),
                        box("lug", [.75, 0, .96], [.09, .24, .20], FRAME, round=.15),
                        cyl("lug_pin", [.79, 0, .96], .045, .06, STEEL, axis="x", round=.2)], mirror="x")
    pylon = grp("pylon", [box("strut", [0, .68, 1.32], [.20, .40, .72], HULL_L, round=.1),
                          box("rake_f", [0, .80, 1.78], [.4, .5, .3], HULL_L, mode="sub", rotate=[-35, 0, 0]),
                          box("rake_r", [0, .80, .86], [.4, .5, .3], HULL_L, mode="sub", rotate=[35, 0, 0])])
    hull = [cowl, ears, pylon,
            zring("lip", 2.20, 2.38, .55, .43, HULL_L),
            zring("aft_collar", .52, .66, .52, .3, HULL_L)]
    frame = [zc("aft_core", .42, .70, .40, FRAME), zl("tail_cone", [[0, .03], [.09, .12], [.18, .34], [.21, .52]], FRAME),
             box("mount_plate", [0, .885, 1.32], [.42, .06, .78], FRAME, round=.15),
             zc("fan_back", 1.54, 1.62, .45, DARK),
             fan("blades", 1.98, .14, .43, 18, FRAME, chord=.12),
             around("petals", 14, [grp("petal", [box("plate", [0, 0, 0], [.17, .045, .50], HULL_D, round=.2),
                                                 box("spine", [0, .03, 0], [.04, .035, .50], HULL, round=.3)],
                                        at=[0, .42, .36], rotate=[-13, 0, 0])]),
             zc("liner", .30, .55, .33, DARK)]
    metal = [grp("plate_bolts", [cyl("nut", [.15, .925, 1.32], .028, .03, STEEL)], mirror="x"),
             grp("plate_bolts_ends", [cyl("nut", [.15, .925, 1.32], .028, .03, STEEL, repeat=lin(nz=2, sz=.62))], mirror="x"),
             zl("spinner", [[.17, 1.95], [.15, 2.10], [.09, 2.25], [0, 2.36]], STEEL),
             zc("hub", 1.60, 1.97, .17, STEEL),
             zring("lip_band", 2.14, 2.21, .57, .48, BRONZE), zring("aft_band", .66, .72, .53, .40, BRONZE),
             around("lip_bolts", 16, [cyl("nut", [0, .49, 2.38], .018, .03, STEEL, axis="z")])]
    acc = [zring("mark_band", 1.84, 1.90, .601, .50, ACCENT)]
    return ("Smooth jet nacelle. Egg-section white cowl with open fan intake and spinner at +z, two flat side fairings with pinned lugs, a top service "
            "fairing with vents, and a fourteen-petal exhaust round a tail cone. Mounts under a wing or hull by the bolted pylon plate on top "
            "(its top face is at the origin).",
            [L(n, [grp("at_mount", sh, at=(0, -.915, -1.32))], ro, me) for n, sh, ro, me in
             [("Hull", hull, .45, .5), ("Frame", frame, .6, .7), ("Metal", metal, .35, 1), ("Accent", acc, .6, 0)]])


def ball_thruster():
    zm, R = .66, .40
    def bell(n):   # along +z from the ball centre
        return grp(n, [zc("socket", .34, .435, .125, FRAME, round=.1), zc("neck", .42, .48, .085, STEEL),
                       grp("cup", [zl("shell", [[.10, .46], [.115, .53], [.155, .62], [.175, .72]], HULL),
                                   zl("bore", [[.04, .50], [.085, .56], [.125, .64], [.14, .78]], DARK, mode="sub")]),
                       zring("lip", .70, .75, .19, .14, HULL_L), zring("band", .56, .59, .155, .11, BRONZE)])
    core = grp("core", [ball("shell", [0, 0, 0], 2*R, HULL_L),
                        box("mer_x", [0, 0, .25], [.02, 1, .6], FRAME, mode="seam", blend=.01),
                        box("mer_y", [0, 0, .25], [1, .02, .6], FRAME, mode="seam", blend=.01),
                        zc("face_flat", .36, .6, .4, HULL_L, mode="sub")], at=[0, 0, zm])
    band = grp("band", [ball("skin", [0, 0, 0], 2*R+.012, BLUE), box("slab", [0, 0, -.13], [1, 1, .16], BLUE, mode="intersect")], at=[0, 0, zm])
    hull = [core, band]
    feeds, collars = [], []
    for k, (x, y) in enumerate([(1, 0), (0, 1)]):   # from the flange neck to the +x and +y bells
        p = lambda d, z: [d*x, d*y, z]
        feeds.append(spline(f"feed{k}", [p(.10, .20), p(.29, .19), p(.42, .29), p(.455, .45), p(.455, .63)], .032, STEEL))
        collars += [cyl(f"collar_in{k}", p(.14, .20), .05, .04, BRONZE, axis="x" if x else "y"), cyl(f"collar_out{k}", p(.455, .56), .05, .04, BRONZE, axis="z")]
    bells = [grp("equator", [around("four", 4, [grp("point", [bell("bell")], rotate=[-90, 0, 0])])], at=[0, 0, zm]),
             grp("forward", [around("four", 4, [grp("point", [bell("bell")], rotate=[-48, 0, 0])])], at=[0, 0, zm], rotate=[0, 0, 45])]
    frame = [zc("stalk", .06, zm-.25, .13, FRAME),
             zc("saddle", .20, .30, .22, FRAME, round=.2),
             zc("face_ring", zm+.32, zm+.39, .17, FRAME, round=.1),
             box("gusset", [0, .14, .2], [.05, .12, .22], FRAME, round=.1, mirror="y")]
    metal = [flange("mount_flange", .17, t=.07, bolts=8),
             zc("face_cap", zm+.38, zm+.42, .11, STEEL, round=.3),
             around("face_bolts", 6, [cyl("nut", [0, .14, zm+.39], .016, .03, STEEL, axis="z")]), *feeds, *collars]
    acc = [cyl("posts", [.065, 0, zm+.445], .016, .07, ACCENT, axis="z", mirror="x"),
           cyl("handle", [0, 0, zm+.48], .018, .17, ACCENT, axis="x", round=.5)]
    return ("Attitude thruster ball. Panelled sphere on a short flanged stalk (flange on z=0) with eight small bells: four square to the axis and four "
            "canted forward between them, each on its own socket with a banded throat; two feed pipes from the flange neck and a service cap with a handle on the front.",
            [L("Hull", hull + bells, .45, .6), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def plasma():
    def seg(n, z0, z1, r, c): return grp(n, [zc("o", z0, z1, r, c, round=.06), zc("g", (z0+z1)/2-.01, (z0+z1)/2+.01, 1, DARK, mode="seam", blend=.012)])
    hull = [seg("rear_drum", .10, .52, .50, BLUE), seg("mid_ring", 1.22, 1.46, .53, BLUE),
            grp("head", [zc("o", 1.56, 1.98, .50, HULL, round=.06),
                         zc("bore", 1.70, 2.1, .33, BLUE, mode="sub"),
                         around("notches", 8, [box("n", [0, .5, 1.80], [.07, .08, .26], DARK)], turn=22.5, mode="sub"),
                         zc("head_line", 1.66, 1.68, 1, DARK, mode="seam", blend=.012)]),
            zring("mouth", 1.96, 2.08, .43, .33, BLUE),
            around("clamps", 4, [box("bar", [0, .50, 1.66], [.20, .11, .62], BLUE, round=.15),
                                 box("lug", [0, .565, 1.78], [.11, .06, .14], HULL_L, round=.2)], turn=45)]
    frame = [zc("core", .5, 1.6, .29, BRONZE),
             around("vanes", 8, [box("vane", [0, .36, .87], [.08, .11, .72], HULL, round=.15)]),
             cyl("cooling_disc", [0, 0, .66], .36, .04, FRAME, axis="z", round=.3, repeat=lin(nz=3, sz=.22)),
             zc("neck", 1.46, 1.57, .40, FRAME), zc("tail", .06, .12, .36, FRAME),
             around("throat_teeth", 18, [box("tooth", [0, .31, 1.96], [.055, .08, .17], HULL_D, round=.1)]),
             zring("throat_back", 1.70, 1.76, .34, .17, FRAME)]
    def pipe(rr):   # out of the rear drum, along, down into the head: two real elbows, collars, coupling
        r, R, z0, z1 = .065, .12, .34, 1.74
        return [cyl("stub_a", [0, (.44+rr-R)/2, z0], r, rr-R-.44+.02, STEEL), cyl("stub_b", [0, (.46+rr-R)/2, z1], r, rr-R-.46+.02, STEEL),
                bend("elbow_a", R, r, "x", [0, rr-R, z0+R], [-.1, 0, -.22], [.1, .22, 0], STEEL),
                bend("elbow_b", R, r, "x", [0, rr-R, z1-R], [-.1, 0, 0], [.1, .22, .22], STEEL),
                cyl("run", [0, rr, (z0+z1)/2], r, z1-z0-2*R+.02, STEEL, axis="z"),
                cyl("coupling", [0, rr, 1.0], 1.35*r, .20, HULL_L, axis="z", round=.15),
                cyl("collar_a", [0, rr, z0+R], 1.3*r, .045, BRONZE, axis="z"), cyl("collar_b", [0, rr, z1-R], 1.3*r, .045, BRONZE, axis="z"),
                cyl("foot_a", [0, .50, z0], 1.6*r, .07, FRAME, round=.2), cyl("foot_b", [0, .52, z1], 1.6*r, .07, FRAME, round=.2)]
    metal = [flange("mount_flange", .30, t=.09, bolts=12),
             around("pipes", 3, pipe(.69)),
             zring("rear_band", .45, .50, .515, .47, BRONZE),
             around("mouth_bolts", 12, [cyl("nut", [0, .385, 2.08], .018, .03, STEEL, axis="z")])]
    light = [zc("glow", 1.74, 1.80, .25, PALE, round=.2), ball("core_glow", [0, 0, 1.79], [.34, .34, .20], PALE),
             zring("core_band", .755, .805, .32, .2, PALE, repeat=lin(nz=2, sz=.22))]
    return ("Plasma engine. Mounting flange on z=0, blue rear drum, an open waist of cooling discs and longitudinal vanes round the core, a blue ring and "
            "a clamped head with a toothed throat and glowing emitter at +z. Three wrapped feed pipes bridge the waist, each with two elbows and collars.",
            [L("Hull", hull, .45, .5), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Light", light, .4, 0)])


def intake():
    w, h, rc = 1.40, 1.16, .34
    def rr(n, w, h, r, z0, z1, c, **k):
        """Rounded-rectangle prism along z."""
        zm, d = (z0+z1)/2, z1-z0
        return grp(n, [box("tall", [0, 0, zm], [w-2*r, h, d], c), box("wide", [0, 0, zm], [w, h-2*r, d], c),
                       cyl("corner", [w/2-r, h/2-r, zm], r, d, c, axis="z", mirror="xy")], **k)
    shell = grp("shell", [rr("body", w, h, rc, .08, 1.46, WHITE),
                          rr("duct", 1.04, .82, .24, .72, 2.0, DARK, mode="sub"),
                          # open half shell aft: top cut out between two side walls, ending in a slanted edge
                          grp("open_top", [box("well", [0, .52, .10], [.92, .76, .96], HULL_D),
                                           box("slant", [0, .62, .58], [.92, .5, .5], HULL_D, rotate=[45, 0, 0])], mode="sub"),
                          box("aft_slope", [0, .80, -.02], [2, .5, .8], WHITE, mode="sub", rotate=[-30, 0, 0]),
                          box("belly_rake", [0, -.80, -.05], [2, .5, .9], HULL, mode="sub", rotate=[30, 0, 0]),
                          box("line_a", [0, 0, 1.12], [2, 2, .02], FRAME, mode="seam", blend=.012),
                          box("line_b", [0, -.20, .55], [2, .46, .64], FRAME, mode="seam", blend=.01),
                          box("line_top", [0, .6, 1.19], [.46, .3, .34], FRAME, mode="seam", blend=.01)])
    lip = grp("lip", [rr("outer", w+.06, h+.06, rc+.02, 1.44, 1.72, STEEL),
                      rr("inner", 1.08, .86, .26, 1.3, 1.9, STEEL, mode="sub"),
                      rr("mouth", 1.20, .98, .31, 1.66, 1.9, STEEL, mode="sub"),
                      box("lip_line", [0, 0, 1.53], [2, 2, .015], DARK, mode="seam", blend=.01)])
    side = grp("side_rail", [box("rail", [.72, -.08, .98], [.12, .17, .72], HULL_L, round=.15),
                             box("end", [.75, -.08, .66], [.14, .23, .16], FRAME, round=.15),
                             box("slot", [.79, -.08, 1.06], [.06, .06, .36], DARK, mode="sub")], mirror="x")
    ribs = box("wall_ribs", [.455, .30, .27], [.04, .34, .045], HULL_L, round=.2, repeat=lin(nz=3, sz=.15), mirror="x")
    flank = [box("vent", [.70, -.21, .45], [.12, .11, .34], DARK, mode="sub", mirror="x"),
             box("slat", [.665, -.21, .45], [.04, .12, .022], HULL_L, repeat=lin(nz=4, sz=.085), mirror="x")]
    hull = [grp("shell_vented", [shell, *flank]), lip, side, ribs]
    drum = [cyl("drum", [0, .24, .35], .19, .46, HULL_L, axis="z", round=.1),
            cyl("drum_bands", [0, .24, .35], .205, .05, FRAME, axis="z", repeat=lin(nz=3, sz=.16)),
            cyl("drum_cap", [0, .24, .11], .10, .05, STEEL, axis="z", round=.3),
            cyl("pipes", [.31, .22, .39], .045, .54, STEEL, axis="z", mirror="x"),
            cyl("pipe_collars", [.31, .22, .36], .062, .04, BRONZE, axis="z", mirror="x", repeat=lin(nz=2, sz=.44)),
            box("manifold", [.20, .22, .17], [.24, .07, .07], FRAME, round=.3, mirror="x")]
    frame = [zc("back_wall", .66, .76, .36, FRAME),
             box("struts_h", [0, 0, 1.08], [1.06, .035, .14], FRAME, round=.2), box("struts_v", [0, 0, 1.08], [.035, .84, .14], FRAME, round=.2),
             zc("hub", .74, 1.34, .19, FRAME, round=.08),
             fan("blades", .90, .18, .50, 16, FRAME, chord=.13),
             box("floor_ribs", [0, .14, .30], [.94, .05, .06], FRAME, round=.2, repeat=lin(nz=2, sz=.22))]
    metal = [zl("spike", [[.20, 1.32], [.17, 1.44], [.10, 1.66], [.035, 1.84], [0, 1.90]], STEEL),
             zc("spike_collar", 1.29, 1.34, .215, BRONZE),
             flange("mount_flange", .17, t=.08, bolts=8, at=(0, -.20, 0)),
             cyl("rail_bolts", [.815, -.08, .66], .03, .04, STEEL, axis="x", mirror="x"), *drum]
    acc = [box("latches", [.708, .03, .52], [.03, .09, .06], ACCENT, round=.3, repeat=lin(nz=3, sz=.22), mirror="x")]
    return ("Intake fairing. Soft-square polished lip with a centre spike on a cross of struts and a fan deep in the duct, facing +z; a white half shell runs "
            "aft, open on top between two raked side walls, with a drum and feed pipes in the open bay, and a side rail, latch row and vent on each flank. Mounting flange on the rear face at z=0.",
            [L("Hull", hull, .45, .6), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def turbine():
    hull = [grp("band", [zl("skin", [[.70, .56], [.745, .66], [.755, .95], [.72, 1.12]], WHITE),
                         zc("bore", .9, 1.3, .60, DARK, mode="sub"),
                         zc("line", .84, .86, 1, FRAME, mode="seam", blend=.014),
                         around("splits", 3, [box("s", [0, .75, .70], [.016, .2, .28], FRAME)], turn=20, mode="seam", blend=.01),
                         box("hatch", [.6, .45, .99], [.34, .34, .18], FRAME, mode="seam", blend=.01)]),
            zring("nose_ring", 1.12, 1.36, .68, .585, HULL_L),
            zring("lip", 1.36, 1.44, .66, .57, HULL),
            around("lip_ribs", 8, [box("rib", [0, .675, 1.24], [.06, .06, .27], HULL, round=.2)], turn=22.5),
            zring("aft_band", .46, .58, .73, .4, HULL_L)]
    def teeth(n, count, r, z, w, d, c, turn=0): return around(n, count, [box("tooth", [0, r, z], [w, .09, d], c, round=.12)], turn=turn)
    frame = [zc("step_a", .30, .48, .65, FRAME, round=.1), zc("groove", .24, .32, .50, DARK), zc("step_b", .10, .26, .58, FRAME, round=.1),
             teeth("teeth_a", 22, .665, .38, .12, .22, STEEL), teeth("teeth_b", 18, .59, .17, .13, .18, HULL, turn=10),
             zc("fan_back", .86, .94, .62, DARK),
             fan("blades", 1.20, .17, .59, 28, FRAME, pitch=38, chord=.14),
             zc("shaft", .9, 1.2, .2, FRAME)]
    gear = [box("gearbox", [.79, -.08, .80], [.16, .32, .36], HULL_D, round=.12), cyl("gear_cap", [.875, -.11, .76], .105, .05, HULL_L, axis="x", round=.2),
            cyl("gear_cap_small", [.875, .03, .89], .05, .05, STEEL, axis="x", round=.2),
            spline("oil_pipe", [[.80, -.08, .95], [.81, -.08, 1.11], [.76, -.08, 1.21], [.64, -.08, 1.24]], .036, STEEL),
            cyl("gland_box", [.80, -.08, .99], .055, .05, BRONZE, axis="z"), cyl("gland_ring", [.685, -.08, 1.235], .058, .04, BRONZE, axis="x")]
    metal = [*gear, flange("mount_flange", .30, t=.11, bolts=12),
             zc("hub", 1.10, 1.28, .19, STEEL),
             zl("spinner", [[.18, 1.27], [.155, 1.38], [.09, 1.46], [0, 1.50]], STEEL),
             around("lip_bolts", 20, [cyl("nut", [0, .62, 1.44], .018, .03, STEEL, axis="z")]),
             zring("seam_band", 1.09, 1.13, .735, .6, BRONZE)]
    acc = [box("handle", [.90, -.11, .76], [.02, .03, .14], ACCENT, round=.4)]
    return ("Short turbine. Wide 28-blade fan with a polished spinner facing +z in a ribbed nose ring, a fat white fan casing with service lines, and two "
            "stepped toothed exhaust rings behind, an accessory gearbox with its oil pipe on the +x side. Mounting flange on z=0.",
            [L("Hull", hull, .45, .5), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"hull/nose_cone_faired": nose, "engines/engine_nacelle": nacelle, "engines/thruster_ball": ball_thruster, "engines/engine_plasma": plasma,
             "engines/intake_nacelle_front": intake, "engines/engine_turbine_short": turbine}
    for t in sys.argv[1:] or types:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
