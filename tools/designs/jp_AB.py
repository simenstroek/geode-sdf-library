"""Japanese set, batch AB (hibachi, kamado, floor andon, hanging lantern).  python tools/designs/jp_AB.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2] / "japanese" / "props"
FLAME, EMBER, GLOW = "#ffc24a", "#e8561c", "#ff8a2a"
IRON, IRON2, COAL = "#3b3f45", "#2c3036", "#2e2b29"


def rod(n, a, b, r, c): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": .3, "blend": 0}


def scaled(o, f, key=""):
    """Every length in a spec times f (angles, counts and fractions stay)."""
    if isinstance(o, dict): return {k: scaled(v, f, k) for k, v in o.items()}
    if isinstance(o, list): return [scaled(v, f, key) for v in o]
    return o*f if key in ("at", "size", "from", "to", "radius", "profile", "steps", "blend") and isinstance(o, (int, float)) else o


def hibachi_brazier():
    GLAZE, INDIGO, FOOT, ASH, ASH2 = "#d5dcd6", "#31517a", "#a2714d", "#b9b4a8", "#928d84"
    prof = [[.15, .035], [.215, .075], [.252, .15], [.256, .22], [.232, .285], [.238, .315]]
    bowl = [lathe("bowl", [0, 0, 0], prof, GLAZE), ring("rim", .30, .35, .278, .19, GLAZE, round=.35),
            ring("rim_line", .342, .36, .252, .232, INDIGO, mode="sub"),
            ring("band_low", .082, .097, .40, .212, INDIGO, mode="sub"), ring("band_high", .262, .284, .40, .236, INDIGO, mode="sub"),
            grp("belly_band", [lathe("skin", [0, 0, 0], [[x+.005, y] for x, y in prof[1:5]], INDIGO), ring("cut", .135, .228, .40, .19, INDIGO, mode="intersect")]),
            *[grp(f"waves{k}", [grp("wave", [cyl("o", [0, 0, 0], .057, .016, GLAZE, axis="z"), cyl("i", [0, 0, 0], .045, .2, GLAZE, axis="z", mode="sub"), cyl("o2", [0, 0, 0], .031, .016, GLAZE, axis="z"), cyl("i2", [0, 0, 0], .019, .2, GLAZE, axis="z", mode="sub"), 
                                          box("upper", [0, .06, 0], [.2, .12, .2], GLAZE, mode="intersect")], repeat=rad(14, .256))], at=[0, y, 0], rotate=[0, k*180/14, 0]) for k, y in enumerate((.16,))],
            cyl("hollow", [0, .30, 0], .198, .24, GLAZE, mode="sub"),
            grp("Feet", [grp("foot", [box("lobe", [0, .042, 0], [.12, .084, .056], INDIGO, round=.25), cyl("arch", [0, 0, 0], .024, .2, INDIGO, axis="z", mode="sub"),
                                    cyl("waist", [.074, .042, 0], .03, .2, INDIGO, axis="z", mode="sub", mirror="x")], repeat=rad(3, .15))], rotate=[0, 60, 0])]
    ash = [lathe("ash", [0, 0, 0], [[.202, .18], [.202, .292], [.12, .306], [0, .31]], ASH),
           grp("rake", [ring("r1", .299, .34, .186, .172, ASH2), ring("r2", .299, .34, .156, .142, ASH2)], mode="sub")]
    spots = [(.02, .11, 8, .11), (.10, .06, -55, .095), (-.07, .09, 38, .10), (.025, .055, 85, .08)]
    coals = [grp(f"coal{i}", [cyl("stick", [0, 0, 0], .023, l, COAL, axis="x", round=.25)], at=[x, .322 + (.022 if i == 3 else 0), z], rotate=[0, a, 0]) for i, (x, z, a, l) in enumerate(spots)]
    fire = [grp(f"glow{i}", [cyl("crack", [0, 0, 0], .0245, .007, "#ff7a1a", axis="x", repeat=lin(3, 1, 1, l*.3))], at=[x, .322 + (.022 if i == 3 else 0), z], rotate=[0, a, 0]) for i, (x, z, a, l) in enumerate(spots)]
    fire += [ball("heart", [.015, .31, .085], [.11, .04, .08], GLOW)]
    KY = .385
    kettle = [grp("Trivet", [ring("hoop", KY-.02, KY+.004, .115, .09, IRON2), grp("legs", [box("leg", [0, .335, 0], [.022, .09, .026], IRON2)], repeat=rad(3, .104))], at=[-.045, 0, -.055]),
              grp("Kettle", [lathe("body", [0, KY, 0], [[.07, 0], [.105, .02], [.115, .052], [.1, .092], [.062, .12], [.05, .124]], "#4a4f55"),
                             ring("seam_band", KY+.044, KY+.058, .123, .10, "#3c4147"),
                             grp("dots", [ball("dot", [0, 0, 0], .016, "#646a71")], at=[0, KY+.076, 0], repeat=rad(18, .108)),
                             cyl("lid", [0, KY+.130, 0], .06, .022, "#3c4147", round=.3), ball("knob", [0, KY+.155, 0], [.042, .038, .042], "#8a6a34"),
                             rod("spout", (.09, KY+.055, 0), (.165, KY+.115, 0), .019, "#4a4f55"), cyl("spout_lip", [.163, KY+.113, 0], .024, .016, "#3c4147", rotate=[0, 0, -52]),
                             grp("bail", [cyl("o", [0, KY+.105, 0], .106, .024, "#3c4147", axis="z"), cyl("i", [0, KY+.105, 0], .087, 1, "#3c4147", axis="z", mode="sub"), box("upper", [0, KY+.305, 0], [.4, .36, .1], "#3c4147", mode="intersect")]),
                             box("lug", [.095, KY+.10, 0], [.03, .04, .045], "#3c4147", mirror="x", round=.2)], at=[-.045, 0, -.055], rotate=[0, -28, 0]),
              grp("Tongs", [rod("a", (.11, .29, -.03), (.21, .47, -.06), .008, IRON), rod("b", (.135, .29, -.055), (.235, .46, -.11), .008, IRON),
                            ball("cap_a", [.21, .47, -.06], .028, "#8a6a34"), ball("cap_b", [.235, .46, -.11], .028, "#8a6a34")])]
    about = ("Mass: one turned porcelain bowl with a broad rim on three turned stub feet (one, radial). Cut: hollow, rim line, two indigo grooves, raked ash rings. "
             "Added: indigo belly band with a row of raised wave arcs (radial), ash bed, charcoal sticks with glowing ends, iron trivet, tetsubin with spout and bail, fire tongs stuck in the ash.")
    return about, [L("Terracotta", bowl, .3), L("Ground", ash + coals, .95), L("Metal", kettle, .45, 1), L("Accent", fire, .6)]


def kamado_stove():
    PL, PL2, SOOT, ST, ST2, WD, WD2 = "#d8cbb0", "#8a6a4c", "#3a2f28", "#8b8e86", "#5f635f", "#9a7040", "#5b3b28"
    PX = .45
    def mouth(n, r, depth, c, z=.42, **k):
        return grp(n, [box("jamb", [0, .24, z], [2*r, .20, depth], c), cyl("arch", [0, .34, z], r, depth, c, axis="z")], at=[PX, 0, 0], **k)
    body = [box("mass", [0, .34, 0], [1.74, .42, .80], PL, round=.16),
            cyl("collar", [PX, .55, 0], .385, .14, PL, round=.35, blend=.03, mirror="x"),
            box("foot_band", [0, .17, 0], [1.78, .07, .84], PL2, round=.2),
            mouth("surround", .228, .10, "#56463a", z=.38, mirror="x"),
            mouth("fire_mouth", .155, .62, SOOT, z=.34, mode="sub", mirror="x"),
            cyl("pot_hole", [PX, .62, 0], .272, .28, SOOT, mode="sub", mirror="x"),
            grp("niche", [box("hole", [.87, .30, 0], [.20, .16, .30], PL2), cyl("arch", [.87, .36, 0], .15, .20, PL2, axis="x"), box("clip", [.87, .34, 0], [.3, .24, .4], PL2, mode="intersect")], mode="sub", mirror="x"),
            box("back_vent", [PX, .30, -.40], [.14, .11, .12], SOOT, mode="sub", mirror="x"),
            box("vent_sill", [PX, .235, -.405], [.20, .03, .05], PL2, round=.2, mirror="x"),
            box("middle_line", [0, .5, 0], [.014, .5, 1.2], PL2, mode="seam", blend=.012)]
    stone = [box("plinth", [0, .065, .03], [1.92, .13, 1.02], ST, round=.06),
             grp("joints", [box("j", [0, .065, .03], [.012, .3, 1.2], ST2, repeat=lin(3, 1, 1, .52)), box("je", [0, .065, .03], [2.2, .3, .012], ST2)], mode="seam", blend=.012),
             box("hearth_slab", [PX, .135, .47], [.44, .035, .16], ST2, round=.1, mirror="x"),
             box("niche_shelf", [.845, .222, 0], [.09, .03, .34], ST2, round=.1, mirror="x"),
             lathe("niche_jar", [.835, .235, 0], [[.035, 0], [.055, .04], [.03, .09], [.038, .11]], "#8a4f33", mirror="x")]
    pot = [lathe("belly", [0, 0, 0], [[.14, .50], [.235, .56], [.255, .68], [.245, .76]], IRON),
           ring("flange", .665, .705, .325, .22, IRON2, round=.3),
           ring("lip", .745, .775, .265, .215, IRON2, round=.3),
             cyl("hollow", [0, .77, 0], .216, .18, "#202328", mode="sub")]
    metal = [grp("Pots", pot, at=[PX, 0, 0], mirror="x")]
    lid = [cyl("disc", [0, 0, 0], .248, .055, WD, round=.12),
           box("board_line", [0, .03, 0], [.010, .03, .6], WD2, mode="seam", blend=.008, repeat=lin(3, 1, 1, .13)),
           box("batten", [0, .052, .08], [.34, .06, .055], WD2, round=.15, mirror="z")]
    logs = [((-.06, .175, .22), (-.11, .17, .58), .036), ((.06, .175, .2), (.11, .17, .55), .032), ((-.10, .215, .26), (.09, .20, .40), .027)]
    wood = [grp("Lid_L", lid, at=[-PX, .80, 0], rotate=[0, 14, 0]), grp("Lid_aside", lid, at=[PX+.25, .79, -.05], rotate=[0, -20, -8]),
            grp("Logs", [rod(f"log{i}", a, b, q, ("#6b4a30", WD2, "#7a5636")[i]) for i, (a, b, q) in enumerate(logs)], at=[PX, 0, 0], mirror="x"),
            grp("Stack", [cyl("row1", [0, .055, 0], .056, .50, "#7a5636", axis="z", repeat=lin(3, 1, 1, .105)), cyl("row2", [0, .148, 0], .056, .47, "#6b4a30", axis="z", repeat=lin(2, 1, 1, .105)),
                          cyl("row3", [0, .24, 0], .056, .44, "#7a5636", axis="z"), cyl("end1", [0, .055, 0], .036, .512, "#c29a68", axis="z", repeat=lin(3, 1, 1, .105))
                          ], at=[-1.06, 0, .05]),
            grp("Blow_pipe", [rod("pipe", (-1.02, .10, .47), (-.875, .66, .36), .034, "#a8a35a"), rod("mouth_ring", (-.885, .62, .3679), (-.874, .665, .359), .041, "#5d5a2e")])]
    def tongue(n, x, z, w, h, lean, c): return lathe(n, [x, .16, z], [[w*.55, 0], [w, h*.22], [w*.72, h*.48], [w*.28, h*.78], [0, h]], c, rotate=[0, 0, lean])
    flames = [tongue("back", .01, .17, .058, .27, 6, EMBER), tongue("left", -.065, .23, .04, .20, 17, EMBER), tongue("right", .07, .23, .038, .18, -19, EMBER),
              tongue("mid", -.012, .26, .034, .165, -9, FLAME),
              box("embers", [0, .15, .24], [.25, .034, .2], EMBER, round=.6),
              grp("log_glow", [ball("a", [-.075, .19, .32], [.082, .05, .07], GLOW), ball("b", [.078, .188, .31], [.076, .046, .07], GLOW)])]
    rice = [grp("Rice", [lathe("mound", [0, 0, 0], [[.214, .69], [.212, .735], [.15, .772], [.07, .79], [0, .794]], "#f4efe0"),
                         *[grp(f"steam{i}", [ball("s1", [0, .815, 0], [.04, .075, .04], "#ffffff", rotate=[0, 0, t]), ball("s2", [-t*.0006, .872, 0], [.033, .072, .033], "#ffffff", rotate=[0, 0, -t]),
                                             ball("s3", [0, .925, 0], [.022, .062, .022], "#ffffff", rotate=[0, 0, t])], at=[x, -.012, z]) for i, (x, z, t) in enumerate(((-.09, -.02, 24),))]], at=[PX, 0, 0])]
    about = ("Mass: one rounded clay body with two raised pot collars on a stone plinth; one half built, mirrored. Cut: arched fire mouths through a proud arch surround, pot holes, "
             "middle plaster joint, plinth joints. Added: two flanged iron hagama, heavy board lids with two battens, split logs, a bamboo blow pipe, flames in their own layer.")
    return about, [L("Plaster", body + rice, .9), L("Stone", stone, .9), L("Metal", metal, .45, 1), L("Wood", wood, .75), L("Accent", [grp("Fire", flames, at=[PX, 0, 0], mirror="x")], .6)]


def andon_floor():
    WD, WD2, WL, PAPER, INK = "#5b3b28", "#42291b", "#8a6242", "#f0d898", "#3a2a20"
    Y0, Y1, HB, HT = .225, .735, .185, .130
    a = math.degrees(math.atan((HB-HT)/(Y1-Y0))); mid = (Y0+Y1)/2; H = Y1-Y0
    hw = lambda y: HB+(HT-HB)*(y-Y0)/H
    base = [grp("Feet", [box("foot", [.182, .037, .182], [.092, .078, .092], WD2, round=.12), cyl("curve_x", [.132, 0, .182], .044, .2, WD2, axis="z", mode="sub"),
                         ], mirror="xz"),
            box("case", [0, .125, 0], [.42, .14, .42], WD, round=.03),
            box("drawer_gap", [0, .122, .215], [.31, .095, .03], WD2, mode="sub"),
            box("drawer", [0, .122, .203], [.295, .082, .022], WL, round=.08),
            grp("pull", [cyl("plate", [0, .122, .218], .022, .012, "#2c2420", axis="z"), ball("knob", [0, .122, .228], .024, "#6a5130")]),
            grp("carving", [grp("petals", [cyl("p", [0, 0, 0], .024, .04, WL, axis="x")], at=[.21, .122, 0], repeat=rad(4, .026, "x"))], mode="sub", mirror="x"),
            box("back_panel", [0, .122, -.213], [.29, .085, .016], WD2, mode="sub"),
            box("top_board", [0, .21, 0], [.47, .035, .47], WD2, round=.12)]
    posts = [box("post", [(HB+HT)/2, mid, (HB+HT)/2], [.036, H+.03, .036], WD, round=.08, rotate=[-a, 0, a], mirror="xz")]
    def rail(n, y, t, c): return grp(n, [box("r", [0, y, 0], [2*hw(y)+.014, t, 2*hw(y)+.014], c), box("h", [0, y, 0], [2*hw(y)-.03, t+.02, 2*hw(y)-.03], c, mode="sub")])
    top = [grp("Top_frame", [box("frame", [0, Y1+.012, 0], [.325, .034, .325], WD2, round=.1), box("opening", [0, Y1, 0], [.22, .2, .22], WD2, mode="sub")]),
           grp("Handle", [cyl("o", [0, Y1+.02, 0], .155, .034, WD, axis="z"), cyl("i", [0, Y1+.02, 0], .118, 1, WD, axis="z", mode="sub"), box("upper", [0, Y1+.22, 0], [.5, .40, .2], WD, mode="intersect")]),
           box("grip_wrap", [0, Y1+.157, 0], [.085, .05, .048], "#b09a5e", round=.4)]
    frame = base + posts + [rail("rail_low", Y0+.045, .026, WD), rail("rail_high", Y1-.085, .02, WL)] + top
    frame += [box("muntin_fb", [.078, mid, hw(mid)+.001], [.007, H, .009], WL, rotate=[-a, 0, 0], mirror="xz"),
              box("muntin_sides", [hw(mid)+.001, mid, .06], [.009, H, .007], WL, rotate=[0, 0, a], mirror="xz"),
              rail("rail_top", Y1-.045, .008, WL)]
    # sliding panel on the right face, drawn up in its groove
    dy = mid+.085; dx = hw(dy)+.016
    frame += [grp("door_frame", [box("top", [0, .225, 0], [.022, .026, .235], WD), box("bottom", [0, -.21, 0], [.022, .03, .235], WD), box("sides", [0, .007, .108], [.02, .46, .018], WD, mirror="z"),
                                 box("cross", [0, .02, 0], [.016, .007, .21], WL), box("pull", [.008, -.175, 0], [.016, .022, .07], "#2c2420", round=.3)], at=[dx, dy, 0], rotate=[0, 0, a])]
    metal = [box("case_corner", [.196, .172, .196], [.044, .05, .044], "#b08a3a", round=.15, mirror="xz"),
             box("top_corner", [.147, Y1+.012, .147], [.044, .042, .044], "#b08a3a", round=.15, mirror="xz")]
    paper = [box("shade", [0, mid, 0], [2*HB, H, 2*HB], PAPER, cone=1-HT/HB),
             box("inside", [0, mid+.03, 0], [2*HB-.022, H, 2*HB-.022], "#ffc873", cone=1-(HT-.011)/(HB-.011), mode="sub"),
             box("door_sheet", [dx-.002, dy, 0], [.012, .43, .205], "#f7e2a6", rotate=[0, 0, a]),
             grp("Writing", [brush_char("c1", 1, .115, [0, .068, 0], INK, d=.008), brush_char("c2", 2, .115, [0, -.068, 0], INK, d=.008)], at=[0, mid-.015, hw(mid-.015)+.001], rotate=[-a, 0, 0])]
    lamp = [cyl("stand", [0, .46, 0], .014, .46, "#8a6a34"), cyl("stand_foot", [0, .235, 0], .09, .024, "#8a6a34", round=.2),
            lathe("dish", [0, .682, 0], [[.02, 0], [.085, .022], [.098, .046]], "#8a6a34"), cyl("oil", [0, .74, 0], .082, .03, "#4a3018", mode="sub"),
            cyl("wick", [0, .735, .01], .011, .045, "#2a2018"),
            lathe("flame", [0, .748, .01], [[.014, 0], [.038, .024], [.034, .048], [.015, .09], [0, .13]], FLAME),
            lathe("flame_core", [0, .752, .034], [[.012, 0], [.024, .022], [0, .068]], GLOW)]
    about = ("Mass: a drawer case on four block feet, four leaning posts (one, mirrored) holding a tapered paper shade, an open top frame and an arched carry handle. "
             "Cut: drawer gap, side panels, hollow shade, top opening. Added: rails and muntins, brush writing on the front, oil-dish lamp with flame in its own layer.")
    return about, [L("Wood", frame, .75), L("Plaster", paper, .9), L("Accent", lamp, .5), L("Metal", metal, .35, 1)]


def lantern_hanging_bronze():
    BZ, BZ2, GOLD, WD, WD2 = "#6f7f5f", "#55634a", "#c39a3c", "#8a6242", "#6e4c32"
    T = [0, 30, 0]  # flat faces toward 0, 60, ... degrees
    hexa = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=6, rotate=T, **k)
    turn = lambda n, kids, deg, **k: grp(n, kids, rotate=[0, deg, 0], **k)
    fire_box = [hexa("box", .325, .135, .31, BZ), hexa("hollow", .325, .112, .28, BZ2, mode="sub"),
                grp("windows", [box("w", [0, .315, 0], [.078, .21, .10], BZ2), cyl("top", [0, .42, 0], .039, .10, BZ2, axis="z")], mode="sub", repeat=rad(6, .12)),
                *[turn(f"lattice{d}", [box("v", [0, .33, .108], [.011, .27, .011], BZ2, repeat=lin(2, 1, 1, .028)), box("h", [0, .29, .108], [.09, .012, .012], BZ2)], d) for d in (120, 180, 300)],
                grp("crescent_panel", [box("plate", [0, .325, .108], [.09, .27, .018], BZ), cyl("moon", [0, .345, .108], .033, .1, BZ2, axis="z", mode="sub"), cyl("bite", [.017, .357, .108], .027, .018, BZ, axis="z")]),
                turn("flower_panel", [box("plate", [0, .325, .108], [.09, .27, .018], BZ), grp("petals", [cyl("p", [0, 0, 0], .016, .1, BZ2, axis="z")], at=[0, .345, .108], repeat=rad(5, .023, "z"), mode="sub")], 60)]
    low = [hexa("sill", .165, .158, .03, BZ2), hexa("head", .485, .158, .03, BZ2),
           lathe("base", [0, 0, 0], [[.03, .075], [.07, .09], [.055, .11], [.12, .135], [.14, .155]], BZ),
           ball("drop", [0, .06, 0], [.06, .065, .06], GOLD)]
    # one corner: a fern hook (disc less an off-centre disc) and a wind bell, repeated round the six corners
    hook = grp("hook", [cyl("o", [0, .458, .012], .05, .022, BZ2, axis="x"), cyl("i", [0, .473, .002], .042, .2, BZ2, axis="x", mode="sub"),
                        box("half", [0, .458, .06], [.1, .14, .11], BZ2, mode="intersect")])
    bell = [cyl("wire", [0, .385, 0], .005, .06, BZ2), lathe("bell", [0, .318, 0], [[.024, 0], [.019, .012], [.017, .036], [0, .05]], GOLD)]
    roof = [grp("Top", [lathe("sweep", [0, 0, 0], [[.235, .41], [.23, .432], [.16, .458], [.095, .508], [.058, .555], [.045, .565]], BZ),
                        hexa("hex", .50, .236, .22, BZ, mode="intersect"),
                        box("ribs", [0, .5, 0], [.012, .3, .6], BZ2, mode="seam", blend=.010, repeat=rad(3, .001)),
                        turn("Curls", [grp("set", [hook], repeat=rad(6, .222))], 30), turn("Bells", [grp("set", bell, repeat=rad(6, .208))], 30),
                        hexa("neck", .575, .058, .03, BZ2),
                        lathe("jewel", [0, 0, 0], [[.03, .585], [.058, .615], [.048, .645], [0, .69]], GOLD),
                        grp("Hang_ring", [cyl("o", [0, .72, 0], .055, .028, BZ, axis="x"), cyl("i", [0, .72, 0], .033, 1, BZ, axis="x", mode="sub")]),
                        grp("Link", [cyl("o", [0, .793, 0], .033, .022, IRON, axis="z"), cyl("i", [0, .793, 0], .017, 1, IRON, axis="z", mode="sub")]),
                        box("staple", [0, .828, 0], [.022, .045, .05], IRON, round=.2)], at=[0, .09, 0])]
    arm = [grp("Board", [box("plank", [0, .535, -.335], [.20, 1.07, .07], WD2), box("chamfer_v", [.10, .535, -.30], [.032, 1.2, .032], WD, mode="sub", rotate=[0, 45, 0], mirror="x")]),
           grp("Arm", [box("beam", [0, .967, -.11], [.082, .085, .40], WD), box("cove", [.041, 1.01, -.06], [.028, .028, .5], WD, mode="sub", rotate=[0, 0, 45], mirror="x"),
                       cyl("cloud_a", [0, .972, .10], .06, .082, WD, axis="x"), cyl("cloud_b", [0, .932, .068], .038, .082, WD, axis="x"), 
                       grp("curls", [cyl("o", [.042, .975, .103], .034, .018, WD2, axis="x"), cyl("i", [.042, .975, .103], .022, .1, WD2, axis="x", mode="sub"), box("open", [.042, .945, .08], [.1, .05, .05], WD2, mode="sub")], mode="sub", mirror="x")]),
           box("strut", [0, .855, -.215], [.055, .055, .27], WD, rotate=[-42, 0, 0]),
           box("plate", [0, .93, -.296], [.14, .22, .012], IRON, round=.1), 
           grp("nails", [ball("n", [0, 0, 0], .026, GOLD)], at=[0, .93, -.289], repeat=lin(2, 2, 1, .10, .17))]
    glow = [hexa("core", .325, .09, .275, "#ffae45")]
    about = ("Mass: tall hexagonal fire box between two hex sills on a turned base, under a flared roof (turned concave sweep clipped to a hexagon). Cut: arched windows, crescent and flower panels, hollow, "
             "ridge seams, cloud curls in the arm. Added: lattice bars, six fern-hook corners each with a wind bell, jewel finial, ring and link, chamfered timber backboard with iron plates, nails, cloud-headed arm and brace.")
    return about, scaled([L("Metal", fire_box + low + roof, .4, 1), L("Wood", arm, .75), L("Accent", glow, .6)], .86)


DIRS = {"hibachi_brazier": "kitchen", "kamado_stove": "kitchen", "andon_floor": "lighting", "lantern_hanging_bronze": "lighting"}
if __name__ == "__main__":
    for t in sys.argv[1:] or DIRS:
        d = ROOT / DIRS[t] / t / "candidates"
        n = 1 + max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = globals()[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
