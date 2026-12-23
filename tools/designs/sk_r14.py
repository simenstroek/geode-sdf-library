"""Form-rule rework of batch 14 (copy of sk_14.py): moulded shells with rolled lips, cast engine cases, pipes welded into bosses,
stepped seam groups, no colour bands. Run: python tools/designs/sk_r14.py [type ...]"""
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

def seams(n, kids, d=.01): return grp(n, kids, mode="seam", blend=d)
def pb(n, at, size, **k): return box(n, at, size, FRAME, round=k.pop("round", .2), **k)
def torus(n, z, major, minor, c, **k):
    return grp(n, [{"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": major, "minor": minor, "axis": "z", "color": c}], at=[0, 0, z], **k)


def nose():
    a, b, clip, L_ = .60, .52, .26, 2.45
    def plane(n, p, normal_axis, ang, c, **k):
        """Cutter whose inner face passes through p; its outward normal is +x or +-y, tipped `ang` degrees toward +z."""
        s, t = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        if normal_axis == "x": return box(n, [p[0]+1.5*t, p[1], p[2]+1.5*s], [3, 3, 4], c, mode="sub", rotate=[0, -ang, 0], **k)
        sg = 1 if normal_axis == "+y" else -1
        return box(n, [p[0], p[1]+sg*1.5*t, p[2]+1.5*s], [3, 3, 4], c, mode="sub", rotate=[sg*ang, 0, 0], **k)
    def solid(c):
        d = (a+b-clip)/2**.5; ang = math.degrees(math.atan((d-.20)/(L_-.85)))
        def one(n, turn):
            return grp(n, [grp("t", [box("p", [d+1.5*math.cos(math.radians(ang)), 0, .85+1.5*math.sin(math.radians(ang))], [3, 3, 4], c, rotate=[0, -ang, 0]),
                                     box("p_rear", [d+1.5, 0, -.2], [3, 3, 2.12], c)], rotate=[0, 0, turn])], mode="sub", blend=.07)
        # the block starts behind z = 0 so the soft cuts never round the mating face; `face` trims it flat at the end
        return [box("block", [0, 0, (L_-.2)/2], [2*a, 2*b, L_+.2], c),
                plane("side", [a, 0, .95], "x", math.degrees(math.atan((a-.2)/(L_-.95))), c, mirror="x", blend=.09),
                plane("top", [0, b, .80], "+y", math.degrees(math.atan((b-.10)/(L_-.80))), c, blend=.09),
                plane("chin", [0, -b, 1.35], "-y", math.degrees(math.atan((b-.24)/(L_-1.35))), c, blend=.09),
                one("ch_ur", 45), one("ch_ul", 135), one("ch_ll", 225), one("ch_lr", 315)]
    def face(c): return box("face", [0, 0, 1.6], [3, 3, 3.2], c, mode="intersect")

    horns = grp("horns", [box("base", [.42, .46, .25], [.14, .14, .74], HULL_L, round=.3),
                          box("base_rake", [.42, .55, .66], [.3, .2, .4], HULL_L, mode="sub", rotate=[35, 0, 0], blend=.02),
                          box("fin", [.42, .59, .22], [.07, .22, .44], HULL_L, round=.1, blend=.015),
                          box("rake", [.42, .74, .46], [.3, .3, .8], HULL_L, mode="sub", rotate=[40, 0, 0], blend=.008)], mirror="x", blend=.045)
    shell = grp("shell", solid(WHITE) + [
        grp("bay", [box("in", [0, -.05, .42], [.90, .72, 1.04], HULL, round=.2),
                    box("notch", [0, .45, .28], [.74, .60, .90], HULL, round=.15),
                    box("vee", [0, .50, .72], [.52, .5, .52], HULL, rotate=[0, 45, 0])], mode="sub", blend=.025),
        box("intake", [.60, -.08, .66], [.14, .17, .50], FRAME, mode="sub", mirror="x", round=.4, blend=.025),
        box("intake_ramp", [.615, -.08, .98], [.12, .13, .34], FRAME, mode="sub", rotate=[0, -20, 0], mirror="x", blend=.02),
        box("tip_off", [0, 0, 2.55], [2, 2, 1.14], DARK, mode="sub"),
        seams("joint", [pb("fwd", [0, 0, 2.25], [2, 2, 1.3], round=0), pb("tabs", [.5, -.08, 1.58], [.5, .26, .2], mirror="x", blend=.03)]),
        seams("hatch", [pb("main", [0, .5, 1.17], [.42, .7, .34]), pb("step", [0, .5, 1.38], [.22, .7, .16], blend=.03),
                        pb("bite", [.2, .5, 1.0], [.14, .7, .1], mode="sub", blend=.02)]),
        seams("flank_cover", [pb("main", [.6, .14, .66], [.3, .15, .66], mirror="x"), pb("tab", [.6, .12, .28], [.3, .11, .2], mirror="x", blend=.025)]),
        seams("belly", [pb("main", [0, -.5, .86], [.54, .3, .66]), pb("nose_tab", [0, -.5, 1.26], [.28, .3, .24], blend=.04)]),
        horns, face(WHITE)])
    radome = grp("tip", solid(FRAME) + [box("keep", [0, 0, 2.556], [2, 2, 1.152], FRAME, mode="intersect")])
    ribs = box("ribs", [0, -.40, .48], [.92, .05, .07], HULL_D, round=.2, repeat=lin(nz=3, sz=.28))
    keel = box("keel_rail", [.30, -.40, .50], [.08, .07, .90], HULL_D, round=.2, mirror="x")
    tang = .42/1.65
    ang = math.degrees(math.atan(tang))
    window = grp("window", [box("bezel", [0, .002, 0], [.28, .03, .24], STEEL, round=.3),
                            box("pane", [0, .016, 0], [.21, .012, .17], GLASS, round=.3)], at=[0, .515-(2.17-.80)*tang, 2.17], rotate=[ang, 0, 0])
    lens = [cyl("lens_ring", [0, -.07, 2.45], .085, .03, STEEL, axis="z", round=.3), cyl("lens", [0, -.07, 2.465], .055, .02, GLASS, axis="z", round=.3)]
    avionics = [box("unit_a", [-.21, .08, .79], [.30, .36, .22], HULL_L, round=.15), box("unit_b", [.21, -.03, .76], [.28, .24, .28], FRAME, round=.15),
                box("face_a", [-.21, .08, .675], [.22, .26, .02], DARK), box("face_b", [.21, -.03, .615], [.20, .16, .02], DARK),
                spline("cable", [[-.21, .24, .78], [-.14, .34, .79], [.04, .28, .77], [.21, .07, .76]], .022, RUBBER),
                cyl("gland_a", [-.21, .27, .78], .04, .05, STEEL, round=.2), cyl("gland_b", [.21, .10, .76], .04, .05, STEEL, round=.2)]
    bulk = grp("bulkhead", [box("plate", [0, -.05, .93], [.94, .76, .08], HULL_D), ribs, keel], blend=.0)
    metal = [bolt("bolts", [0, -.32, .97], r=.03, repeat=lin(3, 1, 1, .30, 0, 0)), *avionics, window, *lens]
    return ("Nose fairing. One moulded clipped-octagon shell (mating face 1.2 x 1.05 on z=0, the kit octagon at 0.75 scale) whose facets turn softly into a "
            "blunt radome at +z, with two finned horns faired into it. The rear is an open bay with a bulkhead, ribs and cabled avionics, so it slips over a "
            "hull front. Flush flank intakes, stepped access covers, sensor window and lens.",
            [L("Hull", [shell, radome], .45, .5), L("Frame", [bulk], .6, .7), L("Metal", metal, .35, 1)])


def nacelle():
    door = grp("door", [pb("main", [0, .6, 1.34], [.30, .3, .50]), pb("step", [0, .6, 1.66], [.18, .3, .2], blend=.035)], rotate=[0, 0, -45])
    cowl = grp("cowl", [zl("body", [[.50, .56], [.56, .80], [.62, 1.25], [.61, 1.75], [.57, 2.12], [.553, 2.28], [.505, 2.38]], WHITE),
                        zc("duct", 1.55, 2.7, .43, HULL_L, mode="sub", blend=.045),
                        seams("lip_joint", [pb("fwd", [0, 0, 2.6], [2, 2, 1.3], round=0), pb("step", [0, -.6, 1.93], [.46, .4, .14], blend=.03)]),
                        seams("belly_cover", [pb("main", [0, -.6, 1.30], [.44, .3, .46]), pb("tab", [0, -.6, 1.62], [.22, .3, .22], blend=.035)]),
                        seams("doors", [door, grp("door_l", [pb("main", [0, .6, 1.34], [.30, .3, .50]), pb("step", [0, .6, 1.66], [.18, .3, .2], blend=.035)],
                                                  rotate=[0, 0, 45])])])
    # side fairings and pylon: moulded with the cowl, wide fairings at the roots
    ears = grp("ears", [box("pod", [.62, 0, 1.22], [.24, .34, .92], WHITE, round=.35),
                        box("nose_cut", [.80, 0, 1.70], [.2, .6, .5], WHITE, mode="sub", rotate=[0, 40, 0], blend=.04),
                        box("tail_cut", [.80, 0, .74], [.2, .6, .5], WHITE, mode="sub", rotate=[0, -40, 0], blend=.04),
                        box("lug", [.75, 0, .96], [.09, .22, .18], HULL_L, round=.2, blend=.012),
                        box("vent", [.75, 0, 1.30], [.10, .20, .36], DARK, mode="sub", round=.25, blend=.008)], mirror="x", blend=.055)
    pylon = grp("pylon", [box("strut", [0, .70, 1.32], [.20, .38, .72], HULL_L, round=.25),
                          box("rake_f", [0, .80, 1.78], [.4, .5, .3], HULL_L, mode="sub", rotate=[-35, 0, 0], blend=.03),
                          box("rake_r", [0, .80, .86], [.4, .5, .3], HULL_L, mode="sub", rotate=[35, 0, 0], blend=.03),
                          box("mount_plate", [0, .885, 1.32], [.42, .06, .78], HULL_L, round=.15, blend=.02)], blend=.07)
    hull = [grp("shell", [cowl, ears, pylon]), zring("aft_collar", .52, .66, .522, .3, HULL_L)]
    frame = [zc("aft_core", .42, .70, .40, FRAME), zl("tail_cone", [[0, .03], [.09, .12], [.18, .34], [.21, .52]], FRAME),
             zc("fan_back", 1.54, 1.62, .45, DARK),
             fan("blades", 1.98, .14, .43, 18, FRAME, chord=.12),
             around("petals", 14, [grp("petal", [box("plate", [0, 0, 0], [.17, .045, .50], HULL_D, round=.2),
                                                 box("spine", [0, .03, 0], [.04, .035, .50], HULL_D, round=.3, blend=.01)],
                                        at=[0, .42, .36], rotate=[-13, 0, 0])]),
             zc("liner", .30, .55, .33, DARK),
             box("slat", [.715, 0, 1.30], [.045, .205, .022], HULL_L, rotate=[0, 35, 0], mirror="x", repeat=lin(nz=5, sz=.07))]
    metal = [grp("plate_bolts", [cyl("nut", [.15, .92, 1.32], .028, .03, STEEL, round=.2)], mirror="x"),
             grp("plate_bolts_ends", [cyl("nut", [.15, .92, 1.32], .028, .03, STEEL, round=.2, repeat=lin(nz=2, sz=.62))], mirror="x"),
             cyl("lug_pin", [.795, 0, .96], .045, .06, STEEL, axis="x", round=.2, mirror="x"),
             box("latches", [.12, -.607, 1.24], [.05, .025, .09], STEEL, round=.3, mirror="x"),
             zl("spinner", [[.17, 1.95], [.15, 2.10], [.09, 2.25], [0, 2.36]], STEEL),
             zc("hub", 1.60, 1.97, .17, STEEL),
             around("collar_bolts", 16, [cyl("nut", [0, .46, .52], .018, .03, STEEL, axis="z")])]
    return ("Smooth jet nacelle. One moulded white cowl with a rolled intake lip, fan and spinner at +z, the two side fairings and the top pylon faired into "
            "it, pinned lugs, vented side bays, stepped cowl doors, and a fourteen-petal exhaust round a tail cone. Mounts under a wing or hull by the "
            "bolted pylon plate on top (its top face is at the origin).",
            [L(n, [grp("at_mount", sh, at=(0, -.915, -1.32))], ro, me) for n, sh, ro, me in
             [("Hull", hull, .45, .5), ("Frame", frame, .6, .7), ("Metal", metal, .35, 1)]])


def ball_thruster():
    zm, R = .66, .40
    def boss(n): return grp(n, [zc("socket", .34, .435, .125, HULL, round=.1)])
    def bell(n):   # along +z from the ball centre
        return grp(n, [zc("neck", .42, .48, .085, STEEL),
                       grp("cup", [zl("shell", [[.10, .46], [.115, .53], [.155, .62], [.175, .72]], HULL),
                                   zc("band", .565, .59, .152, HULL_L, round=.2, blend=.006),
                                   zring("lip", .70, .75, .19, .14, HULL_L, blend=.005),
                                   zl("bore", [[.04, .50], [.085, .56], [.125, .64], [.14, .78]], DARK, mode="sub")])])
    def place(f, **k):
        return [grp("equator", [around("four", 4, [grp("point", [f("b")], rotate=[-90, 0, 0])])], at=[0, 0, zm], **k),
                grp("forward", [around("four", 4, [grp("point", [f("b")], rotate=[-48, 0, 0])])], at=[0, 0, zm], rotate=[0, 0, 45], **k)]
    feeds = []
    for k, (x, y) in enumerate([(1, 0), (0, 1)]):   # from the flange neck to the +x and +y bells
        p = lambda d, z: [d*x, d*y, z]
        ax = "x" if x else "y"
        feeds.append(grp(f"feed{k}", [cyl("boss_in", p(.13, .20), .052, .07, HULL, axis=ax, round=.2),
                                      spline("pipe", [p(.10, .20), p(.29, .19), p(.42, .29), p(.455, .45), p(.455, .63)], .032, STEEL) | {"blend": .012},
                                      cyl("collar", p(.455, .53), .045, .04, HULL_L, axis="z", round=.2, blend=.005),
                                      cyl("boss_out", p(.453, .625), .048, .05, HULL, axis="z", round=.3, blend=.012)], blend=.012))
    casting = grp("casting", [
        grp("sphere", [ball("shell", [0, 0, zm], 2*R, HULL_L), zc("face_flat", zm+.36, zm+.6, .4, HULL_L, mode="sub"),
                       seams("split", [pb("rear", [0, 0, zm-.47], [1.2, 1.2, .6], round=0),
                                       around("steps", 4, [pb("tab", [0, .38, zm-.12], [.2, .24, .16])], turn=45, blend=.03)], .009)]),
        *place(boss, blend=.025),
        zc("stalk", .06, zm-.25, .13, HULL, blend=.035), zc("saddle", .20, .30, .22, HULL, round=.2, blend=.015),
        zc("face_ring", zm+.32, zm+.39, .17, HULL, round=.15, blend=.012),
        box("gusset", [0, .14, .2], [.05, .12, .22], HULL, round=.15, mirror="y", blend=.016),
        *feeds])
    metal = [flange("mount_flange", .17, t=.07, bolts=8),
             zc("face_cap", zm+.38, zm+.42, .11, STEEL, round=.3),
             around("face_bolts", 6, [cyl("nut", [0, .14, zm+.39], .016, .03, STEEL, axis="z", round=.2)])]
    acc = [cyl("posts", [.065, 0, zm+.445], .016, .07, ACCENT, axis="z", mirror="x", round=.2),
           cyl("handle", [0, 0, zm+.48], .018, .17, ACCENT, axis="x", round=.5)]
    return ("Attitude thruster ball. One cast sphere on a short flanged stalk (flange on z=0) with eight nozzle bosses grown from it and two feed pipes "
            "welded from the neck; eight small bells screw into the bosses, four square to the axis and four canted forward between them. A stepped "
            "split line, and a bolted service cap with a handle on the front.",
            [L("Hull", [casting, *place(bell)], .45, .6), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def plasma():
    rear = grp("rear_drum", [zc("o", .10, .52, .50, BLUE, round=.12),
                             seams("covers", [around("three", 3, [grp("c", [pb("main", [0, .5, .29], [.34, .2, .22]), pb("tab", [0, .5, .43], [.18, .2, .1], blend=.025)])],
                                                     turn=60)], .009)], blend=.015)
    def pipe(rr):   # welded run: boss on the drum, elbow, run with a union, elbow, boss on the head
        r, R, z0, z1 = .065, .12, .34, 1.74
        return [cyl("boss_a", [0, .50, z0], 1.6*r, .08, BLUE, round=.25), cyl("boss_b", [0, .51, z1], 1.6*r, .08, HULL, round=.25),
                cyl("stub_a", [0, (.44+rr-R)/2, z0], r, rr-R-.44+.02, STEEL, blend=.014), cyl("stub_b", [0, (.46+rr-R)/2, z1], r, rr-R-.46+.02, STEEL, blend=.014),
                bend("elbow_a", R, r, "x", [0, rr-R, z0+R], [-.1, 0, -.22], [.1, .22, 0], STEEL),
                bend("elbow_b", R, r, "x", [0, rr-R, z1-R], [-.1, 0, 0], [.1, .22, .22], STEEL),
                cyl("run", [0, rr, (z0+z1)/2], r, z1-z0-2*R+.02, STEEL, axis="z"),
                cyl("coupling", [0, rr, 1.0], 1.35*r, .20, HULL_L, axis="z", round=.12, blend=.003),
                cyl("collar_a", [0, rr, z0+R], 1.3*r, .045, HULL_L, axis="z", round=.2, blend=.004),
                cyl("collar_b", [0, rr, z1-R], 1.3*r, .045, HULL_L, axis="z", round=.2, blend=.004)]
    head = grp("head", [zc("o", 1.56, 1.98, .50, HULL, round=.1),
                        zc("bore", 1.70, 2.1, .33, BLUE, mode="sub", blend=.012),
                        around("notches", 8, [box("n", [0, .5, 1.80], [.07, .08, .26], DARK, round=.3)], turn=22.5, mode="sub", blend=.008),
                        seams("cap_line", [pb("aft", [0, 0, 1.36], [1.6, 1.6, .6], round=0),
                                           around("steps", 3, [pb("tab", [0, .5, 1.71], [.3, .24, .18])], blend=.03)], .009)], blend=.015)
    case = grp("casting", [
        zc("core", .5, 1.6, .29, BRONZE), rear,
        zc("cooling_disc", .64, .68, .36, FRAME, round=.3, blend=.008), zc("cooling_disc2", .86, .90, .36, FRAME, round=.3, blend=.008),
        zc("cooling_disc3", 1.08, 1.12, .36, FRAME, round=.3, blend=.008),
        around("vanes", 8, [box("vane", [0, .36, .87], [.08, .11, .76], HULL, round=.2)], blend=.014),
        zc("tail", .50, .57, .36, FRAME, round=.1, blend=.012),
        grp("mid_ring", [zc("o", 1.22, 1.46, .53, BLUE, round=.12), zc("g", 1.33, 1.35, 1, DARK, mode="seam", blend=.01)], blend=.012),
        zc("neck", 1.44, 1.58, .40, FRAME, blend=.014), head,
        around("clamps", 4, [box("bar", [0, .50, 1.66], [.20, .11, .62], BLUE, round=.25),
                             box("lug", [0, .565, 1.78], [.11, .06, .14], HULL_L, round=.25, blend=.012)], turn=45, blend=.018),
        zring("mouth", 1.96, 2.08, .43, .33, BLUE, blend=.006),
        around("pipes", 3, pipe(.69), blend=.018)])
    frame = [around("throat_teeth", 18, [box("tooth", [0, .31, 1.96], [.055, .08, .17], HULL_D, round=.1)]),
             zring("throat_back", 1.70, 1.76, .34, .17, FRAME)]
    metal = [flange("mount_flange", .30, t=.11, bolts=12),
             around("mouth_bolts", 12, [cyl("nut", [0, .385, 2.08], .018, .03, STEEL, axis="z", round=.2)])]
    light = [zc("glow", 1.74, 1.80, .25, PALE, round=.2), ball("core_glow", [0, 0, 1.79], [.34, .34, .20], PALE)]
    return ("Plasma engine. Mounting flange on z=0; one casting of blue rear drum, core with cooling fins and vanes, blue ring and clamped head with a "
            "toothed throat and glowing emitter at +z, and three feed pipes welded from bosses on the drum to bosses on the head.",
            [L("Hull", [case], .45, .5), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Light", light, .4, 0)])


def intake():
    w, h, rc = 1.40, 1.16, .34
    def rr(n, w, h, r, z0, z1, c, **k):
        """Rounded-rectangle prism along z."""
        zm, d = (z0+z1)/2, z1-z0
        return grp(n, [box("tall", [0, 0, zm], [w-2*r, h, d], c), box("wide", [0, 0, zm], [w, h-2*r, d], c),
                       cyl("corner", [w/2-r, h/2-r, zm], r, d, c, axis="z", mirror="xy")], **k)
    lip = grp("lip", [rr("outer", w+.07, h+.07, rc+.03, 1.42, 1.72, HULL_L),
                      box("roll", [0, 0, 1.28], [w+.07, h+.07, .88], HULL_L, mode="intersect", round=.22)], blend=.025)
    shell = grp("shell", [rr("body", w, h, rc, .08, 1.48, WHITE), lip,
                          rr("duct", 1.04, .82, .24, .72, 2.0, DARK, mode="sub", blend=.02),
                          rr("mouth", 1.16, .94, .29, 1.64, 2.0, HULL_L, mode="sub", blend=.06),
                          grp("open_top", [box("well", [0, .52, .10], [.92, .76, .96], HULL, round=.12),
                                           box("slant", [0, .62, .58], [.92, .5, .5], HULL, rotate=[45, 0, 0])], mode="sub", blend=.03),
                          box("aft_slope", [0, .80, -.02], [2, .5, .8], WHITE, mode="sub", rotate=[-30, 0, 0], blend=.08),
                          box("belly_rake", [0, -.80, -.05], [2, .5, .9], WHITE, mode="sub", rotate=[30, 0, 0], blend=.08),
                          seams("lip_joint", [pb("fwd", [0, 0, 1.9], [2, 2, 1.36], round=0), pb("top_step", [0, .6, 1.17], [.5, .3, .22], blend=.04),
                                              pb("belly_step", [0, -.6, 1.17], [.5, .3, .22], blend=.04)]),
                          seams("flank_cover", [pb("main", [.7, .17, .72], [.2, .24, .52], mirror="x"), pb("tab", [.7, .12, 1.0], [.2, .14, .16], mirror="x", blend=.03)]),
                          seams("belly_cover", [pb("main", [0, -.6, .66], [.56, .3, .46]), pb("tab", [0, -.6, .93], [.30, .3, .18], blend=.035)]),
                          box("vent", [.70, -.21, .45], [.12, .11, .34], DARK, mode="sub", mirror="x", round=.3, blend=.012),
                          # rear face trimmed flat again after the soft cuts
                          box("face", [0, 0, 1.58], [3, 3, 3], WHITE, mode="intersect")])
    side = grp("side_rail", [box("rail", [.715, -.08, .98], [.12, .16, .72], HULL_L, round=.35),
                             box("end", [.75, -.08, .66], [.13, .22, .15], HULL_L, round=.2, blend=.012),
                             box("slot", [.79, -.08, 1.06], [.06, .055, .36], DARK, mode="sub", round=.3, blend=.008)], mirror="x", blend=.04)
    drum = grp("bay_casting", [cyl("drum", [0, .24, .35], .19, .46, HULL_L, axis="z", round=.2, blend=.02),
                               cyl("drum_bands", [0, .24, .35], .205, .05, HULL_L, axis="z", round=.2, blend=.006, repeat=lin(nz=3, sz=.16)),
                               cyl("pipes", [.31, .22, .39], .045, .54, STEEL, axis="z", mirror="x", blend=.012),
                               cyl("pipe_bosses", [.31, .22, .575], .07, .06, HULL, axis="z", mirror="x", round=.25, blend=.014),
                               cyl("pipe_collars", [.31, .22, .36], .062, .04, HULL_L, axis="z", mirror="x", round=.2, blend=.005, repeat=lin(nz=2, sz=.44)),
                               box("manifold", [.20, .22, .17], [.24, .08, .08], HULL_L, round=.35, mirror="x", blend=.016)], blend=.018)
    ribs = box("wall_ribs", [.46, .30, .27], [.04, .34, .045], HULL, round=.2, blend=.012, repeat=lin(nz=3, sz=.15), mirror="x")
    slats = box("slat", [.665, -.21, .45], [.04, .12, .022], HULL_L, repeat=lin(nz=4, sz=.085), mirror="x")
    frame = [zc("back_wall", .66, .76, .36, FRAME),
             box("struts_h", [0, 0, 1.08], [1.06, .035, .14], FRAME, round=.3), box("struts_v", [0, 0, 1.08], [.035, .84, .14], FRAME, round=.3),
             zc("hub", .74, 1.34, .19, FRAME, round=.08),
             fan("blades", .90, .18, .50, 16, FRAME, chord=.13)]
    metal = [zl("spike", [[.20, 1.32], [.17, 1.44], [.10, 1.66], [.035, 1.84], [0, 1.90]], STEEL),
             zc("spike_collar", 1.29, 1.34, .215, STEEL, round=.2),
             flange("mount_flange", .17, t=.08, bolts=8, at=(0, -.20, 0)),
             cyl("drum_cap", [0, .24, .11], .10, .05, STEEL, axis="z", round=.3),
             cyl("rail_bolts", [.815, -.08, .66], .03, .04, STEEL, axis="x", mirror="x", round=.2),
             box("latches", [.703, .07, .54], [.025, .08, .06], STEEL, round=.3, repeat=lin(nz=2, sz=.34), mirror="x")]
    return ("Intake fairing. One moulded soft-square shell with a rolled intake lip, a centre spike on a cross of struts and a fan deep in the duct, facing "
            "+z; open on top aft between two raked walls, with a cast drum and feed pipes in the bay; a faired side rail, latched flank cover and vent on each "
            "side, stepped panel lines. Mounting flange on the rear face at z=0.",
            [L("Hull", [shell, side, drum, ribs, slats], .45, .6), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1)])


def turbine():
    cover = [pb("main", [0, .76, 1.0], [.38, .24, .14]), pb("step", [-.11, .76, .935], [.16, .24, .09], blend=.025)]
    cowl = grp("cowl", [zl("skin", [[.70, .56], [.745, .66], [.755, .95], [.72, 1.14]], WHITE),
                        zc("bore", .9, 1.3, .60, HULL_D, mode="sub"),
                        seams("case_joint", [pb("aft", [0, 0, .48], [2, 2, .58], round=0),
                                             around("steps", 3, [pb("tab", [0, .75, .80], [.34, .3, .14])], turn=15, blend=.03)]),
                        seams("covers", [grp("a", cover, rotate=[0, 0, 40]), grp("b", cover, rotate=[0, 0, -35]), grp("c", cover, rotate=[0, 0, 180])])])
    nose_ring = grp("intake_ring", [zc("o", 1.12, 1.38, .68, HULL_L, round=.08),
                                    around("lip_ribs", 8, [box("rib", [0, .675, 1.24], [.065, .065, .24], HULL_L, round=.25)], turn=22.5, blend=.012),
                                    torus("roll", 1.39, .625, .05, HULL_L, blend=.02),
                                    zc("bore", .9, 1.6, .58, HULL_D, mode="sub", blend=.02)])
    gear = grp("gearbox", [box("case", [.77, -.08, .80], [.18, .32, .36], HULL_D, round=.3),
                           cyl("boss_cap", [.855, -.11, .76], .115, .06, HULL_D, axis="x", round=.2, blend=.012),
                           cyl("boss_oil", [.80, -.08, .985], .058, .06, HULL_D, axis="z", round=.2, blend=.014),
                           cyl("boss_ring", [.69, -.08, 1.23], .062, .05, HULL_L, axis="x", round=.2, blend=.014),
                           spline("oil_pipe", [[.80, -.08, .97], [.81, -.08, 1.11], [.76, -.08, 1.21], [.66, -.08, 1.23]], .036, STEEL) | {"blend": .014}], blend=.03)
    def teeth(n, count, r, z, w, d, c, turn=0): return around(n, count, [box("tooth", [0, r, z], [w, .09, d], c, round=.12)], turn=turn, blend=.008)
    case = grp("exhaust_case", [zc("step_a", .30, .48, .65, HULL_D, round=.1), zc("groove", .20, .34, .50, FRAME, blend=.015),
                                zc("step_b", .09, .24, .58, HULL_D, round=.1, blend=.015),
                                teeth("teeth_a", 22, .665, .38, .12, .22, HULL), teeth("teeth_b", 18, .59, .17, .13, .17, HULL, turn=10),
                                zc("aft_band", .46, .58, .73, HULL_L, round=.15, blend=.006)])
    frame = [zc("fan_back", .86, .94, .62, DARK),
             fan("blades", 1.20, .17, .59, 28, FRAME, pitch=38, chord=.14),
             zc("shaft", .9, 1.2, .2, FRAME)]
    metal = [flange("mount_flange", .30, t=.11, bolts=12),
             zc("hub", 1.10, 1.28, .19, STEEL),
             zl("spinner", [[.18, 1.27], [.155, 1.38], [.09, 1.46], [0, 1.50]], STEEL),
             cyl("gear_cap", [.89, -.11, .76], .085, .03, HULL_L, axis="x", round=.3),
             around("lip_bolts", 20, [cyl("nut", [0, .625, 1.44], .018, .03, STEEL, axis="z", round=.2)])]
    acc = [box("handle", [.912, -.11, .76], [.025, .035, .13], ACCENT, round=.4)]
    return ("Short turbine. Wide 28-blade fan with a polished spinner facing +z inside a ribbed intake ring with a rolled lip, a moulded white fan cowl with "
            "stepped covers, a cast two-step toothed exhaust case behind, and an accessory gearbox grown from the +x side with its oil pipe. "
            "Mounting flange on z=0.",
            [L("Hull", [case, cowl, nose_ring, gear], .45, .5), L("Frame", frame, .6, .7), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


if __name__ == "__main__":
    types = {"hull/nose_cone_faired": nose, "engines/engine_nacelle": nacelle, "engines/thruster_ball": ball_thruster, "engines/engine_plasma": plasma,
             "engines/intake_nacelle_front": intake, "engines/engine_turbine_short": turbine}
    for t in sys.argv[1:] or types:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
