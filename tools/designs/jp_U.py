"""Japanese set, batch U (engawa, tatami, irori, tokonoma).  python tools/designs/jp_U.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERM, PLASTER, GOLD, BRONZE = "#b8432f", "#cdbb92", "#c39a3c", "#6f7f5f"
DKW, AGW, PALE, BAMB, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#a8a35a", "#3b3f45"
ST, ST3, DKST = "#9a9c94", "#7d8079", "#5f635f"


def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}


def cap(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, **k}


def floor_engawa():
    W = 1.82; A, B, C, GAP = "#9a7149", "#916a43", "#a0774e", "#3f2a1c"
    board = lambda n, z, c, m: box(n, [0, .57, z], [W, .04, .125], c, **({"repeat": lin(1, 1, m, 0, 0, .396)} if m > 1 else {}))
    wood = [
        grp("Deck", [box("under", [0, .553, -.05], [W, .012, .65], GAP), board("boards_a", -.116, A, 2), board("boards_b", .016, B, 2), board("boards_c", -.05, C, 1),
                     box("butt_a", [-.34, .59, .082], [.008, .03, .125], GAP, mode="seam", blend=.006),
                     box("butt_b", [.42, .59, -.182], [.008, .03, .125], GAP, mode="seam", blend=.006),
                     cyl("nails", [0, .589, -.05], .011, .008, "#2e2622", repeat=lin(4, 1, 5, .455, 0, .132))]),
        # front beam with a half-round nose, joist tenons showing through
        grp("Edge_beam", [box("beam", [0, .545, .335], [W, .11, .11], AGW), cyl("nose", [0, .545, .39], .055, W, AGW, axis="x"),
                          box("groove", [0, .545, .445], [W+.1, .012, .02], GAP, mode="sub"),
                          box("tenon", [0, .53, .444], [.045, .06, .016], PALE, repeat=lin(4, 1, 1, .455, 0, 0))]),
        box("wall_sill", [0, .545, -.415], [W, .11, .07], AGW),
        box("joist", [0, .495, -.005], [.08, .11, .88], "#6e4a31", round=.04, repeat=lin(4, 1, 1, .455, 0, 0)),
        box("girder_front", [0, .41, .28], [W, .09, .10], AGW),
        box("girder_back", [0, .41, -.29], [W, .09, .10], AGW),
        grp("Posts", [S("polygon", "post_f", [.455, .23, .28], [.125, .30, .125], AGW, points=8, rotate=[0, 22.5, 0]),
                      S("polygon", "post_b", [.455, .23, -.29], [.125, .30, .125], AGW, points=8, rotate=[0, 22.5, 0])], mirror="x"),
        cyl("post_peg", [0, .41, .332], .016, .02, PALE, axis="z", repeat=lin(2, 1, 1, .91, 0, 0)),
        box("nuki_back", [0, .24, -.29], [W, .06, .035], "#6e4a31", round=.05),
        box("nuki_side", [.455, .18, -.005], [.035, .055, .66], "#6e4a31", round=.05, mirror="x"),
        box("wedge", [.54, .275, -.29], [.035, .045, .05], PALE, mirror="x", rotate=[0, 0, -12]),
    ]
    def geta(n, x, z, turn):
        return grp(n, [box("sole", [0, .185, 0], [.085, .022, .20], "#b98f5e", round=.3),
                       box("teeth", [0, .162, 0], [.085, .03, .022], "#8a6242", repeat=lin(1, 1, 2, 0, 0, .10)),
                       box("strap", [.018, .202, .012], [.014, .014, .10], "#7a2e24", rotate=[0, 28, 0], round=.4),
                       box("strap2", [-.018, .202, .012], [.014, .014, .10], "#7a2e24", rotate=[0, -28, 0], round=.4)], at=[x, 0, z], rotate=[0, turn, 0])
    wood += [geta("geta_l", -.065, .31, 5), geta("geta_r", .07, .295, -8)]
    def foot(n, x, z, turn, c, w, d):
        return grp(n, [S("polygon", "slab", [0, .045, 0], [w, .09, d], c, points=7, round=.25),
                       box("chip", [w*.55, .09, 0], [.1, .09, .3], c, mode="sub", rotate=[0, 12, 35]),
                       box("chip2", [-.04, .1, d*.55], [.3, .07, .08], c, mode="sub", rotate=[32, -15, 0])], at=[x, 0, z], rotate=[0, turn, 0])
    stones = [foot("s_fl", -.455, .28, 20, ST, .27, .23), foot("s_fr", .455, .28, 140, ST3, .25, .25),
              foot("s_bl", -.455, -.29, 250, ST3, .24, .26), foot("s_br", .455, -.29, 75, ST, .28, .22),
              grp("Step_stone", [S("polygon", "slab", [0, .075, 0], [.64, .15, .34], "#a8a9a1", points=7, round=.2),
                                 box("chip", [.33, .15, .1], [.14, .12, .3], "#a8a9a1", mode="sub", rotate=[0, 35, 35]),
                                 box("chip2", [-.31, .14, -.14], [.2, .1, .2], "#a8a9a1", mode="sub", rotate=[20, -40, -30])], at=[0, 0, .27])]
    about = ("Engawa module 1.82 x 0.9 x 0.59 m, ends flush to tile. Stone: four flat footing stones of different shape, a low step stone under the front edge. "
             "Carried: octagonal posts, two girders notched under four joists whose tenons show in the half-round front beam, five boards in three near tones with rows of nail caps. A pair of geta on the step stone.")
    return about, [L("Wood", wood, .6), L("Stone", stones, .9)]


def floor_tatami():
    MAT, MAT2, MAT3, GRV = "#b5b06e", "#aca865", "#b0ad72", "#7f7c46"
    CLOTH, THREAD, STRAW = "#27364f", "#a8904e", "#c4a45c"
    def mat(n, x, z, sx, sz, c, turned=False):
        g = .006; m = int((sx if turned else sz)/.028)
        weft = (box("weft", [0, .0745, 0], [.008, .008, 2], GRV, mode="sub", rotate=[0, 0, 45], repeat=lin(m, 1, 1, .028, 0, 0)) if turned else
                box("weft", [0, .0745, 0], [2, .008, .008], GRV, mode="sub", rotate=[45, 0, 0], repeat=lin(1, 1, m, 0, 0, .028)))
        return grp(n, [box("rush", [0, .064, 0], [sx-g, .018, sz-g], c, round=.6), weft,
                       grp("core", [box("straw", [0, .042, 0], [sx-g, .028, sz-g], STRAW),
                                    box("layers", [0, .042, 0], [2, .004, 2], "#8d7440", mode="seam", blend=.004, repeat=lin(1, 2, 1, 0, .011, 0))])], at=[x, 0, z])
    mats = [mat("Full", -.455, 0, .91, 1.82, MAT), mat("Half_a", .455, .455, .91, .91, MAT2, True), mat("Half_b", .455, -.455, .91, .91, MAT3, True)]
    def heri(n, at, L_, gap, turn=0):
        return grp(n, [box("band", [0, .066, 0], [.034, .016, L_], CLOTH, round=.2),
                       box("diamond", [0, .0735, 0], [.018, .003, .018], THREAD, rotate=[0, 45, 0], repeat=lin(1, 1, int(L_/.05), 0, 0, .05)),
                       box("eye", [0, .0745, 0], [.007, .003, .007], CLOTH, rotate=[0, 45, 0], repeat=lin(1, 1, int(L_/.05), 0, 0, .05))],
                   at=at, rotate=[0, turn, 0], repeat=lin(2, 1, 1, gap, 0, 0))
    bands = [heri("Heri_full", [-.455, 0, 0], 1.814, .872),
             heri("Heri_half_a", [.455, 0, .455], .904, .872, 90), heri("Heri_half_b", [.455, 0, -.455], .904, .872, 90)]
    wood = [box("bed", [0, .014, 0], [1.82, .028, 1.82], AGW),
            box("joint_x", [0, .014, 0], [.008, .1, 2], DKW, mode="seam", blend=.006, repeat=lin(5, 1, 1, .303, 0, 0))]
    about = ("Tatami module 1.82 x 1.82 x 0.075 m: one full mat and two half mats turned a quarter, on a plank bed. Each mat: slightly rounded rush face with fine weft ridges running across the short way, layered straw core, gap lines. "
             "Narrow cloth heri with a woven diamond chain along each mat's long sides. Gap lines continue across tiles.")
    return about, [L("Accent", mats+bands, .9), L("Wood", wood, .8)]


def irori_hearth():
    H = .34; FR, SIDE, DK = "#8a6343", "#9b7251", "#6e4a31"
    frame = grp("Frame", [box("slab", [0, .275, 0], [1.4, .13, 1.4], FR, round=.06),
                          box("opening", [0, .3, 0], [1.0, .4, 1.0], DK, mode="sub"),
                          box("step", [0, H, 0], [1.05, .04, 1.05], SIDE, mode="sub"),
                          box("mitre", [.6, H, .6], [.34, .1, .008], "#3d281a", mode="seam", blend=.008, rotate=[0, -45, 0], mirror="xz")])
    pit = grp("Box", [box("wall", [0, .105, 0], [1.28, .21, 1.28], SIDE, round=.02),
                      box("hollow", [0, .2, 0], [1.02, .3, 1.02], SIDE, mode="sub"),
                      box("board_line", [0, .105, 0], [1.5, .008, 1.5], DK, mode="seam", blend=.008),
                      box("panel_f", [0, .105, .645], [.34, .13, .045], DK, mode="sub", repeat=lin(3, 1, 1, .39, 0, 0), mirror="z"),
                      box("panel_s", [.645, .105, 0], [.045, .13, .34], DK, mode="sub", mirror="x", repeat=lin(1, 1, 3, 0, 0, .39))])
    corner = grp("Corner_posts", [box("post", [.625, .11, .625], [.11, .22, .11], DK, round=.08)], mirror="xz")
    bracket = grp("Bracket", [box("post", [0, 1.095, -.60], [.14, 1.53, .14], SIDE, round=.06),
                              box("shoe", [0, .37, -.60], [.21, .07, .19], DK, round=.08),
                              box("arm", [0, 1.80, -.27], [.11, .13, .86], SIDE, round=.06),
                              box("cap", [0, 1.89, -.60], [.19, .06, .19], DK, round=.1),
                              box("brace", [0, 1.57, -.42], [.08, .08, .52], DK, round=.05, rotate=[-45, 0, 0]),
                              box("arm_end", [0, 1.80, .15], [.135, .155, .04], DK, round=.1),
                              cyl("peg", [0, 1.80, -.60], .028, .2, PALE, axis="x")])
    fish = grp("Fish", [ball("body", [0, 0, 0], [.34, .14, .085], PALE),
                        cyl("gill", [.17, 0, 0], .095, .3, DKW, axis="z", mode="seam", blend=.01),
                        grp("tail", [box("fin", [-.205, 0, 0], [.11, .15, .04], PALE, round=.08),
                                     box("notch", [-.265, 0, 0], [.09, .09, .1], PALE, mode="sub", rotate=[0, 0, 45])]),
                        box("back_fin", [-.01, .072, 0], [.13, .05, .022], AGW, round=.3, rotate=[0, 0, -8]),
                        box("belly_fin", [-.03, -.068, 0], [.07, .045, .022], AGW, round=.3, rotate=[0, 0, 25]),
                        cyl("eye_socket", [.115, .018, 0], .022, .14, DKW, axis="z", mode="sub"),
                        cyl("eye", [.115, .018, 0], .012, .076, "#2a1c12", axis="z"),
                        box("mouth", [.17, -.012, 0], [.07, .009, .12], DKW, mode="sub", rotate=[0, 0, -10])], at=[.035, 1.08, 0], rotate=[0, 0, 12])
    skew = [cap("skewer_a", [-.35, .24, .22], [-.22, .66, .13], .009, PALE), cap("skewer_b", [.36, .24, .16], [.23, .66, .09], .009, PALE)]
    wood = [frame, pit, corner, bracket,
            cyl("bamboo", [0, 1.49, 0], .048, .46, BAMB),
            cyl("node", [0, 1.49, 0], .056, .022, "#7f7a3c", repeat=lin(1, 3, 1, 0, .19, 0), round=.3),
            cap("cord", [-.15, 1.09, 0], [-.03, 1.29, 0], .008, "#c9b07a"), fish, *skew]
    metal = [ring_z("arm_ring", [0, 1.715, 0], .036, .019, .025, IRON),
             cyl("rod", [0, 1.09, 0], .014, .42, IRON),
             ring_z("hook", [0, .845, 0], .058, .030, .03, "#50555d", keep=box("open", [.045, .012, 0], [.07, .05, .1], IRON, mode="sub")),
             lathe("kettle", [0, .60, 0], [[.12, -.095], [.19, -.06], [.21, -.005], [.17, .055], [.095, .085]], IRON),
             cyl("belt", [0, .59, 0], .217, .024, "#2e3136", round=.2),
             cyl("lid", [0, .692, 0], .105, .026, "#565b63", round=.2), ball("knob", [0, .722, 0], .05, BRONZE),
             cap("spout", [.17, .60, 0], [.30, .70, 0], .03, IRON),
             ring_z("bail", [0, .65, 0], .165, .140, .028, "#50555d", keep=box("half", [0, -.12, 0], [.5, .24, .2], IRON, mode="sub")),
             cyl("lug", [.152, .665, 0], .026, .05, IRON, axis="z", mirror="x"),
             ring("trivet", .48, .508, .175, .135, IRON),
             grp("legs", [box("leg", [0, .37, 0], [.032, .24, .032], IRON, round=.1)], repeat=rad(3, .158)),
             cap("tong_a", [.27, .25, -.27], [.34, .62, -.34], .009, IRON), cap("tong_b", [.33, .25, -.26], [.35, .62, -.34], .009, IRON),
             ring_z("tong_ring", [.345, .635, -.34], .028, .014, .014, IRON),
             box("plate", [.60, H+.004, .60], [.12, .012, .12], IRON, round=.1, mirror="xz"),
             ball("nail", [.63, H+.012, .63], .022, BRONZE, mirror="xz")]
    logs = []
    for i, a in enumerate((20, 140, 260)):
        u, w = math.cos(math.radians(a)), math.sin(math.radians(a)); p = lambda r, y: [r*u, y, r*w]
        logs += [cap(f"log{i}", p(.07, .292), p(.36, .275), .04, "#2b2421"), cap(f"glow{i}", p(.035, .293), p(.075, .292), .035, "#e8622a")]
    def roast(n, a, b):
        t = .68; x, y, z = (p+(q-p)*t for p, q in zip(a, b)); tilt = math.degrees(math.atan2(a[0]-b[0], b[1]-a[1]))
        return grp(n, [ball("body", [0, 0, 0], [.075, .21, .05], "#c28a44"),
                       box("tail", [0, .12, 0], [.08, .07, .018], "#8f5a2c"),
                       box("notch", [0, .16, 0], [.04, .04, .1], "#8f5a2c", mode="sub", rotate=[0, 0, 45]),
                       ball("eye", [0, -.065, .022], .018, "#2a1c12")], at=[x, y, z], rotate=[0, 0, tilt])
    cup = grp("Cup", [lathe("cup", [.56, .385, .34], [[.028, -.045], [.045, -.03], [.052, .045]], "#6f8f94"),
                      cyl("hollow", [.56, .41, .34], .04, .07, "#3f575c", mode="sub")])
    ash = [grp("Ash", [box("bed", [0, .13, 0], [1.03, .26, 1.03], "#b9b3a5"),
                       ball("heap", [0, .255, 0], [.56, .07, .56], "#c8c3b6"),
                       ring("rake_a", .24, .32, .40, .385, "#8f897c", mode="sub"),
                       ring("rake_b", .24, .32, .455, .44, "#8f897c", mode="sub")]),
           *logs, roast("Fish_a", [-.35, .24, .22], [-.22, .66, .13]), roast("Fish_b", [.36, .24, .16], [.23, .66, .09]), cup]
    about = ("Sunken irori, 1.4 m square. Panelled plank box, corner posts, heavy mitred frame; ash bed with raked rings and three charred logs meeting with glowing ends, two skewered fish, iron tongs, a cup on the frame. "
             "One braced post and arm; bamboo tube, iron rod through a carved fish lever held by a cord, J hook holding the bail of a tetsubin on its trivet.")
    return about, [L("Wood", wood, .65), L("Ground", ash, 1.0), L("Metal", metal, .45, .8)]


def ring_z(n, at, ro, ri, d, c, keep=None):
    return grp(n, [cyl("o", [0, 0, 0], ro, d, c, axis="z"), cyl("i", [0, 0, 0], ri, d+.3, c, axis="z", mode="sub"), *([keep] if keep else [])], at=at)


def thin(g, f):
    for x in g["children"]: x["size"][0] *= f
    return g


def tokonoma():
    H = 2.4; INK, PAPER, LAC, TOKO = "#2c2a27", "#ece4cc", "#4a1f1a", "#3d251a"
    TP, sx = .29, -.49
    trunk = grp("Toko_bashira", [lathe("trunk", [0, 1.2, 0], [[.092, -1.2], [.078, -.92], [.086, -.55], [.070, -.28], [.080, .22], [.066, .52], [.076, .72], [.062, 1.2]], "#b07f52"),
                                 cyl("stub", [.02, .72, .07], .034, .035, "#7a4c2c", axis="z"), cyl("stub_core", [.02, .72, .088], .017, .012, "#4a2c1a", axis="z"),
                                 ball("knot_b", [-.04, 1.52, .062], [.055, .09, .035], "#6d4327"), ball("knot_b_cut", [-.04, 1.52, .085], [.022, .05, .03], "#4a2c1a", mode="sub"),
                                 ball("knot_c", [.045, .42, .065], [.045, .06, .03], "#6d4327")], at=[TP, 0, .29])
    def shelf(n, x, y, w, end):
        return grp(n, [box("board", [x, y, -.135], [w, .055, .29], PALE, round=.08),
                       box("upturn", [x+end*(w/2-.022), y+.043, -.135], [.04, .05, .29], PALE, round=.2),
                       cyl("roll", [x+end*(w/2-.022), y+.072, -.135], .024, .29, DKW, axis="z", round=.2)])
    frame = [
        box("post_front", [-.865, 1.2, .29], [.09, H, .09], DKW, round=.06),
        box("post_back", [.865, 1.2, -.30], [.09, H, .09], DKW, round=.06, mirror="x"),
        box("back_rail", [0, 1.2, -.34], [1.66, .08, .025], DKW, round=.1, repeat=lin(1, 3, 1, 0, .8, 0)),
        box("back_stud", [0, 1.2, -.338], [.08, H-.1, .022], DKW, round=.1),
        box("head_back", [0, 2.355, -.30], [1.82, .09, .10], DKW, round=.05),
        box("head_side", [-.865, 2.355, 0], [.09, .08, .55], DKW, round=.05),
        box("side_sill", [-.865, .05, 0], [.09, .10, .55], DKW, round=.05),
        box("side_rail", [-.875, .78, 0], [.07, .07, .55], DKW, round=.05),
        box("lintel", [-.30, 1.99, .29], [1.20, .11, .11], AGW, round=.05),
        box("post_tie", [TP, 2.355, .13], [.07, .08, .34], DKW, round=.05),
        # ceiling over the back half
        grp("Ceiling", [box("boards", [0, 2.388, -.165], [1.82, .024, .33], PALE),
                        box("gaps", [0, 2.388, -.165], [2, .1, .008], DKW, mode="seam", blend=.006, rotate=[90, 0, 0], repeat=lin(1, 3, 1, 0, .085, 0)),
                        box("battens", [0, 2.362, -.14], [.035, .03, .38], DKW, repeat=lin(5, 1, 1, .34, 0, 0)),
                        box("edge", [0, 2.372, .03], [1.82, .056, .045], DKW)]),
        trunk,
        grp("Tokogamachi", [box("sill", [-.29, .075, .29], [1.10, .15, .10], LAC, round=.08),
                            box("line", [-.29, .09, .345], [1.3, .012, .03], "#8c3a2a", mode="sub")]),
        box("floor_frame", [-.29, .075, -.01], [1.10, .15, .52], AGW),
        grp("Tokoita", [box("board", [-.29, .178, .025], [1.08, .056, .62], TOKO, round=.05),
                        box("bevel", [-.29, .206, .335], [1.3, .035, .035], "#7a4a30", mode="sub", rotate=[45, 0, 0])]),
        box("jiita", [.575, .07, -.02], [.55, .05, .54], AGW, round=.05),
        box("jiita_front", [.575, .045, .26], [.55, .09, .07], DKW, round=.05),
        shelf("Shelf_low", .49, .87, .42, -1), shelf("Shelf_high", .66, 1.17, .40, 1),
        box("strut", [.575, 1.02, -.08], [.05, .26, .05], DKW, round=.15),
        grp("Cupboard", [box("case", [.575, 1.82, -.13], [.55, .38, .28], AGW, round=.02),
                         box("front", [.575, 1.82, .02], [.49, .31, .07], DKW, mode="sub"),
                         box("door_a", [.455, 1.82, -.002], [.25, .30, .018], "#d8cba6"),
                         box("door_b", [.695, 1.82, -.014], [.25, .30, .018], "#d8cba6"),
                         cyl("pull_a", [.53, 1.82, .006], .022, .014, INK, axis="z"),
                         cyl("pull_b", [.62, 1.82, -.004], .022, .014, INK, axis="z")]),
        box("cup_rail", [.575, 1.59, .0], [.55, .03, .03], DKW),
    ]
    plaster = [box("back", [0, 1.2, -.31], [1.72, H-.08, .05], PLASTER), box("side_l", [-.875, 1.2, 0], [.035, H-.10, .56], "#c2ae83")]
    accent = [
        box("mount", [sx, 1.17, -.275], [.48, 1.22, .016], "#4f5e56"),
        box("band_top", [sx, 1.66, -.265], [.48, .065, .012], "#a8863f"),
        box("band_low", [sx, .69, -.265], [.48, .065, .012], "#a8863f"),
        box("paper", [sx, 1.175, -.263], [.37, .84, .012], PAPER),
        cyl("rod_top", [sx, 1.785, -.262], .018, .52, DKW, axis="x"),
        cyl("rod_low", [sx, .55, -.26], .028, .54, DKW, axis="x"),
        cyl("rod_knob", [sx, .55, -.26], .035, .04, PALE, axis="x", repeat=lin(2, 1, 1, .57, 0, 0)),
        cap("cord_a", [sx-.18, 1.79, -.262], [sx, 1.915, -.275], .006, INK), cap("cord_b", [sx+.18, 1.79, -.262], [sx, 1.915, -.275], .006, INK),
        ball("nail", [sx, 1.915, -.28], .028, GOLD),
        thin(brush_char("kanji_a", 1, .30, [sx, 1.38, -.255], INK, d=.012), .62),
        thin(brush_char("kanji_b", 2, .30, [sx, 1.01, -.255], INK, d=.012), .62),
        box("seal", [sx-.12, .82, -.255], [.045, .045, .01], VERM),
        box("stand", [-.14, .232, .14], [.26, .055, .22], LAC, round=.15),
        lathe("vase", [-.14, .385, .14], [[.055, -.13], [.095, -.06], [.085, .01], [.035, .07], [.032, .11], [.05, .13]], "#5d7a78"),
        spl("branch", [(-.14, .48, .14, .016), (-.17, .67, .15, .012), (-.10, .82, .14, .009), (-.14, .97, .13, .007)], "#4f3524"),
        spl("twig", [(-.16, .66, .15, .009), (-.25, .76, .16, .006)], "#4f3524"),
        ball("bloom_a", [-.25, .77, .16], [.065, .06, .05], VERM), ball("bloom_b", [-.10, .83, .15], [.07, .065, .05], VERM),
        ball("bloom_c", [-.145, .975, .14], [.05, .06, .045], "#d9705a"),
        box("box", [.44, .942, -.13], [.18, .09, .14], "#26201e", round=.06),
        box("box_cord", [.44, .942, -.13], [.025, .10, .15], VERM, round=.1),
        lathe("censer", [.62, 1.265, -.12], [[.035, -.068], [.075, -.022], [.065, .028], [.02, .053], [.0, .066]], BRONZE),
    ]
    about = ("Tokonoma module 1.82 x 2.4 x 0.68 m for a wall run. Plaster back and left side; front right open. Board ceiling with battens over the back half. "
             "Left bay: lacquer sill, bevelled dark polished floor board, hanging scroll with cords and rollers, vase with a branch. A round knotted trunk post divides it from the right bay: ground board, thick staggered shelves with upturned ends and a strut, cupboard.")
    return about, [L("Wood", frame, .55), L("Plaster", plaster, .95), L("Accent", accent, .8)]


ALL = dict(floor_engawa=floor_engawa, floor_tatami=floor_tatami, irori_hearth=irori_hearth, tokonoma=tokonoma)
for i in sys.argv[1:] or ALL:
    d = ROOT/"japanese/architecture/interior"/i
    n = max([int(p.stem[1:]) for p in (d/"candidates").glob("c*.json")], default=0)+1
    about, layers = ALL[i]()
    (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(d/"candidates"/f"c{n:02d}.json")
