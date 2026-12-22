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
            grp("medallions", [cyl("m", [0, 0, 0], .032, .016, GLAZE, axis="z", round=.2)], at=[0, .182, 0], repeat=rad(8, .258)),
            cyl("hollow", [0, .30, 0], .198, .24, GLAZE, mode="sub"),
            grp("Feet", [lathe("foot", [0, 0, 0], [[.04, 0], [.052, .02], [.045, .075]], FOOT)], repeat=rad(3, .15))]
    ash = [lathe("ash", [0, 0, 0], [[.202, .18], [.202, .292], [.12, .306], [0, .31]], ASH),
           grp("rake", [ring("r1", .30, .34, .172, .160, ASH2), ring("r2", .302, .34, .142, .130, ASH2)], mode="sub")]
    coals = []
    for i, (x, z, a, l) in enumerate([(.02, .105, 8, .11), (.085, .065, -52, .095), (-.065, .08, 38, .10), (.02, .06, 80, .07)]):
        coals.append(grp(f"coal{i}", [cyl("stick", [0, 0, 0], .022, l, COAL, axis="x", round=.25)], at=[x, .320 + (.022 if i == 3 else 0), z], rotate=[0, a, 0]))
    fire = [grp(f"ember{i}", [cyl("end", [l/2, 0, 0], .019, .016, EMBER, axis="x", round=.4)], at=[x, .320, z], rotate=[0, a, 0])
            for i, (x, z, a, l) in enumerate([(.02, .105, 8, .11), (.085, .065, -52, .095), (-.065, .08, 38, .10)])]
    fire += [ball("heart", [.01, .308, .082], [.085, .035, .06], GLOW)]
    KY = .385
    kettle = [grp("Trivet", [ring("hoop", KY-.02, KY+.004, .115, .09, IRON2), grp("legs", [box("leg", [0, .335, 0], [.022, .09, .026], IRON2)], repeat=rad(3, .104))], at=[-.045, 0, -.055]),
              grp("Kettle", [lathe("body", [0, KY, 0], [[.07, 0], [.105, .02], [.115, .052], [.1, .092], [.062, .12], [.05, .124]], IRON),
                             ring("seam_band", KY+.044, KY+.058, .123, .10, IRON2),
                             cyl("lid", [0, KY+.130, 0], .06, .022, IRON2, round=.3), ball("knob", [0, KY+.155, 0], [.042, .038, .042], "#8a6a34"),
                             rod("spout", (.09, KY+.055, 0), (.165, KY+.115, 0), .019, IRON), cyl("spout_lip", [.163, KY+.113, 0], .024, .016, IRON2, rotate=[0, 0, -52]),
                             grp("bail", [cyl("o", [0, KY+.105, 0], .106, .024, IRON2, axis="z"), cyl("i", [0, KY+.105, 0], .087, 1, IRON2, axis="z", mode="sub"), box("upper", [0, KY+.305, 0], [.4, .36, .1], IRON2, mode="intersect")]),
                             box("lug", [.095, KY+.10, 0], [.03, .04, .045], IRON2, mirror="x", round=.2)], at=[-.045, 0, -.055], rotate=[0, -28, 0]),
              grp("Tongs", [rod("a", (.11, .29, -.03), (.21, .47, -.06), .008, IRON), rod("b", (.135, .29, -.055), (.235, .46, -.11), .008, IRON),
                            ball("cap_a", [.21, .47, -.06], .028, "#8a6a34"), ball("cap_b", [.235, .46, -.11], .028, "#8a6a34")])]
    about = ("Mass: one turned porcelain bowl with a broad rim on three turned stub feet (one, radial). Cut: hollow, rim line, two indigo grooves, raked ash rings. "
             "Added: indigo belly band with round medallions (radial), ash bed, charcoal sticks with glowing ends, iron trivet, tetsubin with spout and bail, fire tongs stuck in the ash.")
    return about, [L("Terracotta", bowl, .3), L("Ground", ash + coals, .95), L("Metal", kettle, .45, 1), L("Accent", fire, .6)]


def kamado_stove():
    PL, PL2, SOOT, ST, ST2, WD, WD2 = "#d8cbb0", "#8a6a4c", "#3a2f28", "#8b8e86", "#5f635f", "#9a7040", "#5b3b28"
    PX = .45
    def mouth(n, r, depth, c, z=.42, **k):
        return grp(n, [box("jamb", [0, .24, z], [2*r, .20, depth], c), cyl("arch", [0, .34, z], r, depth, c, axis="z")], at=[PX, 0, 0], **k)
    body = [box("mass", [0, .34, 0], [1.74, .42, .80], PL, round=.16),
            cyl("collar", [PX, .55, 0], .385, .14, PL, round=.35, blend=.03, mirror="x"),
            box("foot_band", [0, .17, 0], [1.78, .07, .84], PL2, round=.2),
            mouth("surround", .215, .10, PL2, z=.38, mirror="x"),
            mouth("fire_mouth", .155, .62, SOOT, z=.34, mode="sub", mirror="x"),
            cyl("pot_hole", [PX, .62, 0], .272, .28, SOOT, mode="sub", mirror="x"),
            box("end_panel", [.875, .34, 0], [.05, .22, .52], PL2, mode="sub", round=.1, mirror="x"),
            box("back_vent", [PX, .30, -.40], [.14, .11, .12], SOOT, mode="sub", mirror="x"),
            box("vent_sill", [PX, .235, -.405], [.20, .03, .05], PL2, round=.2, mirror="x"),
            box("middle_line", [0, .5, 0], [.014, .5, 1.2], PL2, mode="seam", blend=.012)]
    stone = [box("plinth", [0, .065, .03], [1.92, .13, 1.02], ST, round=.06),
             grp("joints", [box("j", [0, .065, .03], [.012, .3, 1.2], ST2, repeat=lin(3, 1, 1, .52)), box("je", [0, .065, .03], [2.2, .3, .012], ST2)], mode="seam", blend=.012),
             box("hearth_slab", [PX, .135, .47], [.44, .035, .16], ST2, round=.1, mirror="x")]
    pot = [lathe("belly", [0, 0, 0], [[.14, .50], [.235, .56], [.255, .68], [.245, .76]], IRON),
           ring("flange", .665, .705, .325, .22, IRON2, round=.3),
           ring("lip", .745, .775, .265, .215, IRON2, round=.3)]
    metal = [grp("Pots", pot, at=[PX, 0, 0], mirror="x")]
    lid = [cyl("disc", [0, .800, 0], .248, .055, WD, round=.12),
           box("board_line", [0, .83, 0], [.010, .03, .6], WD2, mode="seam", blend=.008, repeat=lin(3, 1, 1, .13)),
           box("batten", [0, .852, .08], [.34, .06, .055], WD2, round=.15, mirror="z")]
    wood = [grp("Lid_L", lid, at=[-PX, 0, 0], rotate=[0, 14, 0]), grp("Lid_R", lid, at=[PX, 0, 0], rotate=[0, -22, 0]),
            grp("Logs", [rod("log_a", (-.05, .175, .20), (-.09, .175, .56), .034, "#6b4a30"), rod("log_b", (.05, .175, .18), (.10, .175, .53), .03, WD2),
                         rod("log_c", (.02, .225, .16), (-.01, .215, .50), .028, "#7a5636")], at=[PX, 0, 0], mirror="x"),
            grp("Blow_pipe", [rod("pipe", (-.09, .15, .52), (.10, .155, .50), .022, "#a8a35a"), box("node", [.01, .153, .51], [.014, .052, .052], "#7d7a3e", round=.5)])]
    flames = [lathe("tongue_a", [0, .15, .16], [[.05, 0], [.062, .06], [.035, .14], [0, .24]], EMBER),
              lathe("tongue_b", [-.07, .15, .19], [[.035, 0], [.042, .04], [0, .15]], GLOW),
              lathe("tongue_c", [.072, .15, .19], [[.035, 0], [.04, .045], [0, .17]], GLOW),
              lathe("core", [.0, .15, .225], [[.032, 0], [.036, .035], [0, .12]], FLAME),
              box("embers", [0, .15, .22], [.24, .03, .2], EMBER, round=.6)]
    about = ("Mass: one rounded clay body with two raised pot collars on a stone plinth; one half built, mirrored. Cut: arched fire mouths through a proud arch surround, pot holes, "
             "middle plaster joint, plinth joints. Added: two flanged iron hagama, heavy board lids with two battens, split logs, a bamboo blow pipe, flames in their own layer.")
    return about, [L("Plaster", body, .9), L("Stone", stone, .9), L("Metal", metal, .45, 1), L("Wood", wood, .75), L("Accent", [grp("Fire", flames, at=[PX, 0, 0], mirror="x")], .6)]


def andon_floor():
    WD, WD2, WL, PAPER, INK = "#5b3b28", "#42291b", "#8a6242", "#ffd98c", "#3a2a20"
    Y0, Y1, HB, HT = .225, .735, .185, .130
    a = math.degrees(math.atan((HB-HT)/(Y1-Y0))); mid = (Y0+Y1)/2; H = Y1-Y0
    hw = lambda y: HB+(HT-HB)*(y-Y0)/H
    base = [grp("Feet", [box("foot", [.185, .035, .185], [.075, .07, .075], WD2, round=.12)], mirror="xz"),
            box("case", [0, .125, 0], [.42, .14, .42], WD, round=.03),
            box("drawer_gap", [0, .122, .215], [.31, .095, .03], WD2, mode="sub"),
            box("drawer", [0, .122, .203], [.295, .082, .022], WL, round=.08),
            grp("pull", [cyl("plate", [0, .122, .218], .022, .012, "#2c2420", axis="z"), ball("knob", [0, .122, .228], .024, "#6a5130")]),
            box("side_panel", [.213, .122, 0], [.016, .085, .29], WD2, mode="sub", mirror="x"),
            box("back_panel", [0, .122, -.213], [.29, .085, .016], WD2, mode="sub"),
            box("top_board", [0, .21, 0], [.47, .035, .47], WD2, round=.12)]
    posts = [box("post", [(HB+HT)/2, mid, (HB+HT)/2], [.036, H+.03, .036], WD, round=.08, rotate=[-a, 0, a], mirror="xz")]
    def rail(n, y, t, c): return grp(n, [box("r", [0, y, 0], [2*hw(y)+.014, t, 2*hw(y)+.014], c), box("h", [0, y, 0], [2*hw(y)-.03, t+.02, 2*hw(y)-.03], c, mode="sub")])
    top = [grp("Top_frame", [box("frame", [0, Y1+.012, 0], [.325, .034, .325], WD2, round=.1), box("opening", [0, Y1, 0], [.22, .2, .22], WD2, mode="sub")]),
           grp("Handle", [cyl("o", [0, Y1+.02, 0], .155, .034, WD, axis="z"), cyl("i", [0, Y1+.02, 0], .118, 1, WD, axis="z", mode="sub"), box("upper", [0, Y1+.22, 0], [.5, .40, .2], WD, mode="intersect")]),
           box("grip_wrap", [0, Y1+.157, 0], [.085, .05, .048], "#b09a5e", round=.4)]
    frame = base + posts + [rail("rail_low", Y0+.045, .026, WD), rail("rail_high", Y1-.085, .02, WL)] + top
    frame += [box("muntin_side", [(hw(mid))+.001, mid, 0], [.012, H, .016], WL, rotate=[0, 0, a], mirror="x"),
              box("muntin_back", [0, mid, -(hw(mid))-.001], [.016, H, .012], WL, rotate=[a, 0, 0])]
    paper = [box("shade", [0, mid, 0], [2*HB, H, 2*HB], PAPER, cone=1-HT/HB),
             box("inside", [0, mid+.03, 0], [2*HB-.022, H, 2*HB-.022], "#ffc873", cone=1-(HT-.011)/(HB-.011), mode="sub"),
             grp("Writing", [brush_char("c1", 1, .115, [0, .068, 0], INK, d=.008), brush_char("c2", 2, .115, [0, -.068, 0], INK, d=.008)], at=[0, mid-.015, hw(mid-.015)+.001], rotate=[-a, 0, 0])]
    lamp = [cyl("stand", [0, .42, 0], .014, .38, "#8a6a34"), cyl("stand_foot", [0, .235, 0], .09, .024, "#8a6a34", round=.2),
            lathe("dish", [0, .605, 0], [[.02, 0], [.07, .018], [.078, .035]], "#6a5130"),
            lathe("flame", [0, .635, 0], [[.014, 0], [.036, .022], [.033, .045], [.014, .085], [0, .125]], FLAME),
            lathe("flame_core", [0, .63, .012], [[.016, 0], [.028, .025], [0, .07]], GLOW)]
    about = ("Mass: a drawer case on four block feet, four leaning posts (one, mirrored) holding a tapered paper shade, an open top frame and an arched carry handle. "
             "Cut: drawer gap, side panels, hollow shade, top opening. Added: rails and muntins, brush writing on the front, oil-dish lamp with flame in its own layer.")
    return about, [L("Wood", frame, .75), L("Plaster", paper, .9), L("Accent", lamp, .5)]


def lantern_hanging_bronze():
    BZ, BZ2, GOLD, WD, WD2 = "#6f7f5f", "#55634a", "#c39a3c", "#5b3b28", "#42291b"
    hexa = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=6, **k)
    fire_box = [hexa("box", .285, .135, .235, BZ), hexa("hollow", .285, .112, .205, BZ2, mode="sub"),
                grp("windows", [box("w", [0, .28, 0], [.08, .145, .10], BZ2), cyl("top", [0, .352, 0], .04, .10, BZ2, axis="z")], mode="sub", repeat=rad(6, .12)),
                grp("lattice", [box("v", [0, .295, 0], [.012, .19, .012], BZ2, repeat=lin(2, 1, 1, .028)), box("h", [0, .262, 0], [.09, .012, .012], BZ2)], repeat=rad(6, .110)),
                grp("panels", [box("p", [0, .186, 0], [.085, .02, .012], BZ2)], mode="sub", repeat=rad(6, .118))]
    low = [hexa("sill", .165, .158, .03, BZ2, round=.1), hexa("head", .41, .158, .03, BZ2, round=.1),
           lathe("base", [0, 0, 0], [[.03, .075], [.07, .09], [.055, .11], [.12, .135], [.14, .155]], BZ),
           ball("drop", [0, .06, 0], [.06, .065, .06], GOLD)]
    roof = [grp("Top", [grp("Roof", [lathe("sweep", [0, 0, 0], [[.235, .41], [.23, .432], [.16, .458], [.095, .508], [.058, .555], [.045, .565]], BZ),
                         hexa("hex", .50, .236, .22, BZ, mode="intersect"),
                         box("ribs", [0, .5, 0], [.012, .3, .6], BZ2, mode="seam", blend=.010, repeat=rad(3, .001))]),
            grp("Curls", [grp("curl", [cyl("o", [0, 0, 0], .038, .032, BZ2, axis="x", round=.1), cyl("i", [0, 0, 0], .014, .2, BZ2, axis="x", mode="sub")])], at=[0, .452, 0], repeat=rad(6, .232)),
            hexa("neck", .575, .058, .03, BZ2, round=.15),
            lathe("jewel", [0, 0, 0], [[.03, .585], [.058, .615], [.048, .645], [0, .69]], GOLD),
            grp("Hang_ring", [cyl("o", [0, .72, 0], .055, .028, BZ, axis="x"), cyl("i", [0, .72, 0], .033, 1, BZ, axis="x", mode="sub")]),
            grp("Link", [cyl("o", [0, .793, 0], .033, .022, IRON, axis="z"), cyl("i", [0, .793, 0], .017, 1, IRON, axis="z", mode="sub")]),
            box("staple", [0, .828, 0], [.022, .045, .05], IRON, round=.2)], at=[0, .012, 0])]
    arm = [box("backboard", [0, .475, -.335], [.19, .95, .07], WD2, round=.04),
           box("board_edge", [0, .475, -.30], [.11, .85, .03], WD2, mode="sub"),
           box("board_face", [0, .475, -.325], [.09, .83, .03], WD),
           box("arm", [0, .877, -.12], [.085, .085, .40], WD, round=.06),
           box("arm_cap", [0, .877, .09], [.105, .105, .035], IRON, round=.1),
           box("brace", [0, .765, -.215], [.06, .06, .28], WD, rotate=[-42, 0, 0], round=.06),
           grp("nails", [ball("n", [0, 0, 0], .034, IRON)], at=[0, .475, -.305], repeat=lin(1, 2, 1, 0, .72))]
    glow = [hexa("core", .285, .092, .20, "#ffae45")]
    about = ("Mass: hexagonal fire box between two hex sills on a turned base, under a flared roof (turned concave sweep clipped to a hexagon). Cut: six arched windows (radial), hollow, "
             "ridge seams, sill panels. Added: lattice bars, six curled corners, jewel finial, heavy ring and link to a solid timber wall arm with brace and backboard; lamp glow in its own layer.")
    return about, scaled([L("Metal", fire_box + low + roof, .4, 1), L("Wood", arm, .75), L("Accent", glow, .6)], .94)


DIRS = {"hibachi_brazier": "kitchen", "kamado_stove": "kitchen", "andon_floor": "lighting", "lantern_hanging_bronze": "lighting"}
if __name__ == "__main__":
    for t in sys.argv[1:] or DIRS:
        d = ROOT / DIRS[t] / t / "candidates"
        n = 1 + max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = globals()[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
