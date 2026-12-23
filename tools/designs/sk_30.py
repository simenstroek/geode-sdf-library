"""Batch SK30, scifi_kitbash/parts/power. Run: python tools/designs/sk_30.py [type ...]  (writes the next candidate of each type)."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow
from sk_24 import span
from sk_r14 import bend, spline, around, seams
from sk_level import weld_ends

PARTS = ROOT / "scifi_kitbash/parts/power"


def nut(n, at, r=.016, axis="z", **k): return cyl(n, at, r, r*1.3, STEEL, axis=axis, round=.25, **k)


# cables run along x, the collar sits on a wall saddle (back z = 0)
def cable_bundle():
    z0 = .17
    def run(n, pts, r, c):     # pts: (x, y, dz) from the collar outward on the +x side; ends run level into a ferrule
        return spline(n, [[x, y, z0+dz] for x, y, dz in pts], r, c)
    def cable(n, yi, zi, yl, yr, zl, zr, xl, xr, r, c, ferrule=HULL_L):
        pts = [(-xl, yl, zl), (-xl+.07, yl, zl), (-.24, yl*.55+yi*.45, (zl+zi)/2), (-.12, yi, zi), (0, yi, zi), (.12, yi, zi),
               (.24, yr*.55+yi*.45, (zr+zi)/2), (xr-.07, yr, zr), (xr, yr, zr)]
        cab = run(n, pts, r, c)
        ends = [cyl(f"{n}_end_l", [-xl, yl, z0+zl], r*1.35, .055, ferrule, axis="x", round=.2),
                cyl(f"{n}_end_r", [xr, yr, z0+zr], r*1.35, .055, ferrule, axis="x", round=.2)]
        return cab, ends
    cables, ends = [], []
    for args in [("power_top", .050, .010, .24, .19, .01, .03, .50, .54, .027, RUBBER), ("power_low", -.050, .010, -.23, -.25, .03, .00, .55, .48, .027, RUBBER),
                 ("sig_top", .022, .055, .12, .09, .07, .09, .46, .50, .015, BRONZE), ("sig_low", -.022, .055, -.10, -.13, .09, .06, .52, .45, .015, BRONZE)]:
        c, e = cable(*args); cables.append(c); ends += e
    # armoured conduit: straight diagonal through the collar, ringed both sides
    cond = grp("conduit", [cyl("hose", [0, 0, 0], .030, 1.08, FRAME, axis="x"),
                           grp("ribs", [cyl("rib", [.30, 0, 0], .039, .022, FRAME, axis="x", round=.4)], mirror="x"),
                           grp("ribs_r", [cyl("rib", [0, 0, 0], .039, .022, FRAME, axis="x", round=.4)], at=[.31, 0, 0], repeat=lin(nx=5, sx=.042)),
                           grp("ribs_l", [cyl("rib", [0, 0, 0], .039, .022, FRAME, axis="x", round=.4)], at=[-.31, 0, 0], repeat=lin(nx=5, sx=.042)),
                           grp("ends", [cyl("f", [.54, 0, 0], .044, .05, HULL_L, axis="x", round=.2)], mirror="x")],
               at=[0, -.002, z0-.035], rotate=[0, 0, 7])
    collar = grp("clamp", [
        cyl("sleeve", [0, 0, z0], .112, .19, HULL, axis="x", round=.06),
        grp("cheeks", [cyl("cheek", [.072, 0, z0], .14, .055, HULL, axis="x", round=.12)], mirror="x", blend=.006),
        box("neck", [0, 0, .07], [.13, .15, .11], HULL, round=.1, blend=.015),
        box("foot", [0, 0, .02], [.19, .40, .04], HULL, round=.15, blend=.012),
        box("lug", [0, .145, z0], [.10, .05, .07], HULL, round=.2, blend=.01),
        seams("split", [box("half", [0, -.5, z0+.3], [1, 1, .6], DARK)], .008)])
    metal = [grp("foot_bolts", [nut("b", [0, .165, .045], .018)], mirror="y"), nut("clamp_screw", [0, .175, z0], .02, "y")]
    return ("Tied cable bundle. Two power cables, two bronze signal leads and one ringed armour conduit fan out both ways from a split clamp with two "
            "raised cheeks; every free end has a ferrule. The clamp's foot bolts to a wall or hull (back flat on z=0), cables run along x.",
            [L("Frame", [collar], .55, .7), L("Rubber", cables + [cond], .8, .1), L("Metal", ends + metal, .35, 1)])


def cable_tray():
    def long(n, at, size, **k): return box(n, at, [1.2, size[0], size[1]], HULL, **k)
    tray = grp("channel", [
        long("web", [0, 0, .02], [.40, .04]),
        long("flange", [0, .185, .085], [.04, .17], blend=.012), long("flange_b", [0, -.185, .085], [.04, .17], blend=.012),
        long("lip", [0, .156, .155], [.04, .03], blend=.006), long("lip_b", [0, -.156, .155], [.04, .03], blend=.006),
        # pressed grooves along the run: same section at both ends
        long("groove", [0, .207, .075], [.022, .022], mode="sub", blend=.004), long("groove_b", [0, -.207, .075], [.022, .022], mode="sub", blend=.004),
        box("cut", [0, 0, .1], [1.0, 1, .4], HULL, mode="intersect")])
    def lay(n, pts, r, c): return spline(n, [[x, y, z] for x, y, z in pts], r, c)
    def cable(n, ya, ym, yb, z, r, c, zm=None):    # ends at the same y on both faces, so trays tile
        zm = zm or z
        return lay(n, [(-.53, ya, z), (-.42, ya, z), (-.22, ya, z), (-.08, ym, zm), (.08, ym, zm), (.22, yb, z), (.42, yb, z), (.53, yb, z)], r, c)
    cables = [cable("c1", .112, .112, .112, .066, .024, RUBBER), cable("c2", .064, .020, .064, .062, .022, RUBBER, .10),
              cable("c3", .019, .064, .019, .060, .019, BRONZE), cable("c4", -.027, -.027, -.027, .068, .026, FRAME),
              cable("c5", -.078, -.112, -.078, .064, .023, RUBBER), cable("c6", -.119, -.078, -.119, .058, .018, BRONZE, .096),
              cable("c7", .088, .088, .088, .112, .017, FRAME), cable("c8", -.052, -.052, -.052, .116, .020, RUBBER)]
    cut = box("trim", [0, 0, .1], [1.0, 1, .4], RUBBER, mode="intersect")
    cables = [grp("run", cables + [cut])]
    ribbed = grp("armour", [grp("r", [cyl("rib", [0, 0, 0], .032, .018, FRAME, axis="x", round=.4)], at=[-.11, -.027, .068], repeat=lin(nx=7, sx=.036))])
    strap = grp("straps", [box("bar", [.29, 0, .179], [.07, .42, .022], FRAME, round=.2),
                           box("foot", [.29, .19, .17], [.085, .07, .03], FRAME, round=.2, blend=.006, mirror="y"),
                           box("slot", [.29, 0, .19], [.022, .20, .012], FRAME, mode="sub", round=.4)], mirror="x")
    metal = [grp("strap_bolts", [nut("b", [.29, .192, .19], .017)], mirror="xy")]
    return ("Cable tray. One metre of pressed channel (web and two lipped flanges, a groove along each) carrying eight cables that cross over in the middle "
            "and leave both ends at the same places, so trays tile end to end; two bolted straps hold them. Back flat on z=0.",
            [L("Hull", [tray], .5, .7), L("Frame", [strap, ribbed], .6, .7), L("Rubber", cables, .8, .1), L("Metal", metal, .35, 1)])


# rear mounting face on z = 0, mating face with pins toward +z
def connector_power():
    def zc(n, z0, z1, r, c, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    body = grp("barrel", [
        zc("base", 0, .045, .105, HULL, round=.08),
        zc("throat", .03, .15, .072, HULL, blend=.008),
        zc("main", .14, .34, .105, HULL, round=.05, blend=.012),
        zc("nose", .33, .54, .092, HULL, round=.04, blend=.004),
        zc("lip", .515, .565, .102, HULL, round=.12, blend=.004),
        box("saddle", [0, .095, .23], [.09, .05, .11], HULL, round=.2, blend=.016),
        cyl("pivot", [0, .125, .23], .042, .05, HULL, round=.1, blend=.012),
        zc("socket", .43, .62, .073, DARK, mode="sub", blend=.006),
        seams("joint", [zc("a", .165, .5, .3, DARK)], .009),
        zc("nose_groove", .470, .484, .2, DARK, mode="seam", blend=.008),
        # sunk flat pad on the flank, square to the axis
        grp("pad", [box("cut", [.11, 0, .255], [.1, .07, .11], HULL, round=.1), zc("keep", 0, .6, .095, HULL, mode="sub")], mode="sub", blend=.004)])
    ribs = grp("boot", [zc("r", .058, .08, .09, RUBBER, round=.35, repeat=lin(nz=3, sz=.033))])
    ringg = grp("lock_ring", [zc("o", .355, .44, .122, BLUE, round=.1), zc("bore", .3, .5, .088, BLUE, mode="sub"),
                              around("flutes", 10, [box("f", [0, .128, .3975], [.028, .02, .2], BLUE, round=.3)], mode="sub", blend=.006)])
    lever = grp("lever", [box("arm", [0, .178, .16], [.036, .022, .20], STEEL, round=.3, rotate=[14, 0, 0]),
                          cyl("boss", [0, .158, .23], .032, .03, STEEL, round=.2, blend=.008)])
    grip = box("grip", [0, .207, .048], [.046, .034, .08], ACCENT, round=.5, rotate=[14, 0, 0])
    pins = [zc("insert", .41, .44, .075, DARK), zc("pin_c", .43, .53, .014, STEEL, round=.4),
            around("pins", 5, [cyl("p", [0, .043, .48], .011, .10, STEEL, axis="z", round=.4)])]
    metal = [lever, nut("lever_screw", [0, .174, .23], .018, "y"), around("base_bolts", 6, [nut("b", [0, .088, .048], .012)])] + pins[1:]
    return ("Power connector. A turned plug body on a six-bolt rear face (z=0) with a ribbed rubber boot, a fluted blue locking ring, a throw lever on a "
            "saddle cast into the body and a five-pin socket in a rolled mouth at +z.",
            [L("Hull", [body], .45, .7), L("Frame", [ringg, pins[0]], .5, .7), L("Rubber", [ribs], .85, 0), L("Metal", metal, .35, 1), L("Accent", [grip], .6, 0)])


def generator_frame():
    # roll cage: a rounded loop at each end, four rails welded between them
    X, ya, yb, Z, R, r = .48, .03, .72, .30, .09, .028
    loop = [cyl("top", [X, yb, 0], r, 2*(Z-R)+.01, FRAME, axis="z"), cyl("bot", [X, ya, 0], r, 2*(Z-R)+.01, FRAME, axis="z"),
            cyl("side", [X, (ya+yb)/2, Z], r, yb-ya-2*R+.01, FRAME, mirror="z")]
    for i, (sy, sz) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        lo = [-.1, -R-r if sy < 0 else 0, -R-r if sz < 0 else 0]; hi = [.1, R+r if sy > 0 else 0, R+r if sz > 0 else 0]
        loop.append(bend(f"b{i}", R, r, "x", [X, yb-R if sy > 0 else ya+R, sz*(Z-R)], lo, hi, FRAME))
    cage = grp("cage", [grp("loops", loop, mirror="x"),
                        cyl("rail_top", [0, yb, Z-R], r*.9, 2*X, FRAME, axis="x", mirror="z", blend=.012),
                        cyl("rail_bot", [0, ya, Z-R], r, 2*X, FRAME, axis="x", mirror="z", blend=.012)])
    y0, y1, hx, hz, c = .10, .66, .43, .24, .08
    zf = hz
    face = [(-hx, y0, -hz), (hx, y0, -hz), (hx, y1-c, -hz), (-hx, y1-c, -hz)]
    shell = grp("case", [
        box("block", [0, (y0+y1)/2, 0], [2*hx, y1-y0, 2*hz], HULL, round=.08),
        box("cham", [0, y1, hz], [1.2, c*2**.5, c*2**.5], HULL, mode="sub", rotate=[45, 0, 0], mirror="z", blend=.022),
        box("bay", [-.19, .345, zf], [.33, .39, .05], HULL_D, mode="sub", round=.2, blend=.006),
        box("bay_r", [.19, .345, zf], [.33, .39, .05], HULL_D, mode="sub", round=.2, blend=.006),
        box("door", [-.19, .345, zf-.025], [.29, .35, .04], HULL, round=.15, blend=.003),
        box("door_r", [.19, .345, zf-.025], [.29, .35, .04], HULL, round=.15, blend=.003),
        box("grille_bay", [hx, .40, 0], [.07, .34, .32], DARK, mode="sub", round=.15, blend=.006),
        seams("back_cover", [follow("back", face, [.06, .06, .05, .06], corner=.05, inside=(0, .35, 0), c=DARK, t=.08),
                             span("over_shoulder", (.06, .25), (.45, .80), (-.3, -.08), DARK, blend=.04)], .014),
        seams("end_line", [follow("end", [(-hx, y0, -hz), (-hx, y0, hz), (-hx, y1-c, hz), (-hx, y1-c, -hz)], .055, corner=.05, cut=[2],
                                  inside=(0, .35, 0), c=DARK, t=.08)], .012)])
    mounts = [grp("mounts", [cyl("m", [.34, .065, .21], .035, .08, RUBBER, round=.2)], mirror="xz")]
    fittings = [box("screen_bezel", [-.19, .41, zf], [.19, .14, .035], FRAME, round=.15), box("screen_bezel_r", [.19, .41, zf], [.19, .14, .035], FRAME, round=.15),
                box("hatch", [-.14, y1+.008, 0], [.30, .035, .26], HULL_L, round=.2),
                box("hatch_hinge", [-.14, y1+.022, -.13], [.18, .025, .03], FRAME, round=.3),
                cyl("filler_neck", [.20, y1+.012, 0], .075, .035, FRAME, round=.15),
                box("intake_frame_t", [hx-.005, .563, 0], [.025, .03, .36], FRAME, round=.3),
                box("intake_frame_b", [hx-.005, .237, 0], [.025, .03, .36], FRAME, round=.3)]
    slats = grp("louvres", [grp("row", [box("slat", [0, 0, 0], [.02, .045, .31], HULL_L, rotate=[0, 0, 35])], repeat=lin(ny=6, sy=.052))], at=[hx-.015, .40, 0])
    glass = [box("screen", [-.19, .41, zf+.018], [.14, .09, .012], GLASS, round=.3), box("screen_r", [.19, .41, zf+.018], [.14, .09, .012], GLASS, round=.3)]
    metal = [cyl("filler_cap", [.20, y1+.042, 0], .052, .03, STEEL, round=.25),
             grp("sockets", [cyl("ring", [-.26, .235, zf], .038, .035, STEEL, axis="z", round=.2), cyl("hole", [-.26, .235, zf+.02], .022, .04, DARK, axis="z", mode="sub")]),
             grp("sockets2", [cyl("ring", [-.14, .235, zf], .038, .035, STEEL, axis="z", round=.2), cyl("hole", [-.14, .235, zf+.02], .022, .04, DARK, axis="z", mode="sub")]),
             box("latch", [-.075, .345, zf+.004], [.025, .08, .02], STEEL, round=.3), box("latch_r", [.075, .345, zf+.004], [.025, .08, .02], STEEL, round=.3),
             cyl("exhaust", [-hx-.012, .24, -.09], .045, .06, STEEL, axis="x", round=.1),
             cyl("exhaust_bore", [-hx-.045, .24, -.09], .028, .02, DARK, axis="x")]
    acc = [grp("knobs", [cyl("knob", [.14, .235, zf+.006], .03, .045, ACCENT, axis="z", round=.3)], repeat=lin(nx=2, sx=.11))]
    return ("Portable generator. A chamfered case on four rubber mounts inside a welded tube roll cage: two instrument doors with screens, sockets and knobs "
            "in front, louvred intake at +x, exhaust at -x, hatch and filler on top, a stepped back cover running over the shoulder. Stands on y=0.",
            [L("Hull", [shell, slats] + fittings[2:3], .5, .6), L("Frame", [cage] + fittings[:2] + fittings[3:], .55, .7), L("Rubber", mounts, .85, 0),
             L("Glass", glass, .15, 0), L("Metal", metal, .35, 1), L("Accent", acc, .6, 0)])


def generator_module():
    W, H, cy, t, X = .72, .72, .36, .15, .46     # end frames: W deep (z), H high, at x = +-X
    ch = .13
    def block(n, sx):
        s = ch*2**.5
        kids = [box("plate", [0, 0, 0], [t, H, W], HULL, round=.05),
                grp("clips", [box("clip", [0, H/2, W/2], [t*3, s, s], HULL, rotate=[45, 0, 0])], mirror="yz", mode="sub", blend=.014),
                box("face", [sx*(t/2), 0, 0], [.05, .46, .46], HULL, mode="sub", round=.1, blend=.008),
                grp("holes", [cyl("h", [sx*t/2, .275, .275], .035, .05, DARK, axis="x")], mirror="yz", mode="sub", blend=.004)]
        return grp(n, kids, at=[sx*X, cy, 0])
    def pad(n, sx):     # raised octagon cover in the recessed face, edges parallel to the frame's
        a = .38
        return grp(n, [box("sq", [0, 0, 0], [.05, a, a], HULL_L, round=.1),
                       box("oct", [0, 0, 0], [.2, a*1.2, a*1.2], HULL_L, rotate=[45, 0, 0], mode="intersect", blend=.012)], at=[sx*(X+t/2-.018), cy, 0])
    frames = grp("frames", [block("end_a", 1), block("end_b", -1),
                            box("rail", [0, cy+.28, .28], [.82, .09, .09], HULL, round=.15, blend=.02, mirror="z"),
                            box("rail_b", [0, cy-.28, .28], [.82, .09, .09], HULL, round=.15, blend=.02, mirror="z"),
                            box("deck", [0, cy+.285, 0], [.82, .07, .40], HULL, round=.1, blend=.018),
                            box("keel", [0, cy-.29, 0], [.82, .06, .36], HULL, round=.1, blend=.018),
                            seams("deck_line", [follow("top", [(-.385, cy+.32, -.2), (-.385, cy+.32, .2), (.385, cy+.32, .2), (.385, cy+.32, -.2)], [.05, .06, .05, .06],
                                                       corner=.03, cut=[1], inside=(0, cy, 0), c=DARK, t=.05)], .012),
                            # one box per slot: a repeated cutter in a sub group broke the field away from it (round hole in the march)
                            *[box(f"slot{i}", [.06+(i-1.5)*.065, cy+.32, 0], [.035, .035, .22], DARK, round=.4, mode="sub", blend=.004) for i in range(4)]])
    core = grp("core", [cyl("drum", [0, cy, 0], .19, .80, FRAME, axis="x"),
                        cyl("fin", [-.19, cy, 0], .235, .028, FRAME, axis="x", round=.2, blend=.008, repeat=lin(nx=5, sx=.055)),
                        cyl("band", [.17, cy, 0], .225, .13, FRAME, axis="x", round=.1, blend=.006),
                        cyl("end_collar", [.34, cy, 0], .215, .05, FRAME, axis="x", round=.15, blend=.006, mirror="x")])
    side = [box("unit", [.17, cy-.02, .215], [.24, .20, .09], HULL_L, round=.12), box("unit_lid", [.17, cy-.02, .262], [.17, .13, .02], HULL, round=.15),
            box("unit_back", [-.10, cy, -.22], [.34, .24, .09], HULL_L, round=.12),
            seams("back_lid", [follow("lid", [(-.27, cy-.12, -.265), (.07, cy-.12, -.265), (.07, cy+.12, -.265), (-.27, cy+.12, -.265)], .03, corner=.02, cut=[2],
                                      inside=(-.1, cy, 0), c=DARK, t=.03)], .008)]
    def pipe(n, y, z):
        return grp(n, [cyl("tube", [0, y, z], .035, .80, BRONZE, axis="x"),
                       cyl("collar", [.33, y, z], .05, .05, BRONZE, axis="x", round=.2, blend=.005, mirror="x"),
                       cyl("union", [-.06 if y > cy else .04, y, z], .048, .09, BRONZE, axis="x", round=.15, blend=.003)])
    pipes = [pipe("pipe_fu", cy+.19, .30), pipe("pipe_fl", cy-.19, .30), pipe("pipe_bk", cy-.19, -.29), pipe("pipe_bu", cy+.19, -.29)]
    xf = X+t/2+.012     # just proud of the raised pads
    fan = grp("grille", [cyl("ring", [xf, cy, 0], .13, .03, FRAME, axis="x", round=.2), cyl("bore", [xf+.01, cy, 0], .105, .04, DARK, axis="x", mode="sub")])
    slats = [grp("slats", [box("sl", [xf+.002, cy-.072, 0], [.016, .018, .20], HULL_L, round=.3, repeat=lin(ny=5, sy=.036))]),
             ]
    metal = [grp("bolts", [nut("b", [X+t/2-.02, cy+.275, .275], .022, "x")], mirror="x"),
             grp("bolts2", [nut("b", [X+t/2-.02, cy-.275, .275], .022, "x")], mirror="x"),
             grp("bolts3", [nut("b", [X+t/2-.02, cy+.275, -.275], .022, "x")], mirror="x"),
             grp("bolts4", [nut("b", [X+t/2-.02, cy-.275, -.275], .022, "x")], mirror="x"),
             cyl("cap", [-xf, cy, 0], .07, .045, STEEL, axis="x", round=.2),
             grp("cap_bolts", [nut("b", [-xf+.006, 0, .12], .014, "x")], at=[0, cy, 0], repeat=rad(6, 0, "x"))]
    return ("Reactor module. Two chamfered cast end frames tied by four rails, a deck and a keel round a finned core; four heated-metal pipes with collars "
            "run between the frames, a louvred fan port faces +x, a service cap -x, control boxes on both flanks. Stands on y=0.",
            [L("Hull", [frames, pad("pad_a", 1), pad("pad_b", -1)] + side, .5, .7), L("Frame", [core, fan], .55, .8), L("Metal", pipes + slats + metal, .35, 1)])


def pump_motor():
    ay = .38
    def zc(n, z0, z1, r, c=HULL, x=0, **k): return cyl(n, [x, ay, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    PF = .272/2
    def holes(n, at, axis, **k): return grp(n, [cyl("h", [0, 0, 0], .015, .09, DARK, axis=axis)], at=at, mode="sub", repeat=rad(8, .109, axis), **k)
    # pipe standard: inlet face toward +z at z=.54, outlet face up at y=.82
    volute = grp("volute", [
        zc("scroll", .12, .34, .28, round=.22),
        zc("cover", .32, .38, .22, round=.15, blend=.006),
        zc("neck", .36, .52, .08, blend=.018),
        zc("inlet_flange", .50, .54, PF, round=.08, blend=.012),
        cyl("riser", [.17, (ay+.80)/2, .23], .08, .80-ay, HULL, blend=.04),
        cyl("outlet_flange", [.17, .80, .23], PF, .04, HULL, round=.08, blend=.012),
        cyl("riser_boss", [.17, .65, .23], .098, .05, HULL, round=.15, blend=.008),
        zc("bearing", -.06, .16, .13, blend=.03),
        box("foot", [0, .10, .22], [.36, .13, .13], HULL, round=.12, blend=.025),
        zc("bore", .2, .7, .058, DARK, mode="sub", blend=.004),
        cyl("bore_up", [.17, .80, .23], .058, .14, DARK, mode="sub", blend=.004),
        holes("holes_in", [0, ay, .52], "z"), holes("holes_up", [.17, .80, .23], "y"),
        zc("cover_ring", .35, .42, .165, DARK, mode="seam", blend=.009)])
    motor = grp("motor", [
        zc("barrel", -.46, -.05, .19, round=.06),
        zc("face", -.09, -.02, .23, round=.15, blend=.008),
        around_z("fins", 20, [box("fin", [0, .205, -.265], [.018, .07, .36], HULL, round=.3)], ay),
        zc("cowl", -.64, -.43, .225, round=.14, blend=.008),
        zc("cowl_groove", -.55, -.535, .4, DARK, mode="seam", blend=.008),
        box("saddle", [0, .17, -.26], [.30, .14, .36], HULL, round=.1, blend=.025),
        box("feet", [.17, .07, -.26], [.12, .05, .40], HULL, round=.12, blend=.012, mirror="x"),
        box("term_base", [0, ay+.23, -.25], [.20, .09, .22], HULL, round=.1, blend=.015),
        grp("vents", [box("vent", [0, 0, 0], [.24, .022, .05], DARK, round=.4, repeat=lin(ny=5, sy=.05))], at=[0, ay, -.645], mode="sub", blend=.004)])
    top = ay+.305
    lid = grp("term_lid", [box("lid", [0, ay+.285, -.25], [.23, .05, .25], HULL_L, round=.15),
                           seams("lid_line", [follow("top", [(-.115, top+.005, -.375), (-.115, top+.005, -.125), (.115, top+.005, -.125), (.115, top+.005, -.375)],
                                                     .032, corner=.02, cut=[1], inside=(0, ay, -.25), c=DARK, t=.025)], .007)])
    rails = grp("base", [box("rail", [.19, .025, -.06], [.09, .05, .80], FRAME, round=.12),
                         box("tie", [0, .022, .22], [.40, .036, .10], FRAME, round=.15, blend=.006),
                         box("tie_b", [0, .022, -.34], [.40, .036, .10], FRAME, round=.15, blend=.006)])
    rails["children"][0]["mirror"] = "x"
    metal = [around_z("cover_bolts", 8, [nut("b", [0, .245, .345], .017)], ay, turn=22.5),
             grp("rail_bolts", [nut("b", [.19, .056, .28], .018, "y")], mirror="x"),
             grp("rail_bolts2", [nut("b", [.19, .056, -.40], .018, "y")], mirror="x"),
             grp("feet_bolts", [nut("b", [.19, .10, -.12], .016, "y")], mirror="x"),
             cyl("gland", [.125, ay+.23, -.25], .03, .06, STEEL, axis="x", round=.2),
             cyl("drain", [0, ay-.255, .30], .028, .07, STEEL, axis="z", round=.2)]
    return ("Pump with motor. A cast volute with the set's flanged pipe joints (inlet +z, outlet up), a bearing neck to a finned motor with a slotted fan "
            "cowl and bolted terminal box, all on two base rails. Stands on y=0.",
            [L("Hull", [volute, motor, lid], .5, .7), L("Frame", [rails], .6, .7), L("Metal", metal, .35, 1)])


def around_z(n, count, kids, y, turn=0):
    return grp(n, [grp("one", kids, repeat=rad(count, 0, "z"))], at=[0, y, 0], rotate=[0, 0, turn])


if __name__ == "__main__":
    types = {f.__name__: f for f in (cable_bundle, cable_tray, connector_power, generator_frame, generator_module, pump_motor)}
    for t in sys.argv[1:] or types:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = types[t]()
        (d / f"c{num:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(t, f"c{num:02}")
