"""Japanese set, batch K (memorial stone, road marker, sacred stump).  python tools/designs/jp_K.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST, STL = "#9a9c94", "#7d8079", "#5f635f", "#aaaca2"
TILE, TILE2, STRAW, PAPER, VERM, GOLD, MOSS, IRON = "#6d7787", "#59626f", "#d9bf7a", "#e6dfcd", "#b8432f", "#c39a3c", "#6f8a45", "#3b3f45"
BARK, BARK2, HEART, VOID = "#7d5a3e", "#6b4a32", "#4a3626", "#241a12"


# brush characters: strokes (x0, y0, x1, y1, w0, w1) in a unit square; each stroke is one tapered rounded box
KANJI = {"kawa": [(-.3, .4, -.44, -.44, .14, .07), (0, .3, 0, -.3, .11, .13), (.34, .46, .34, -.46, .11, .15)],
         "ten": [(-.3, .38, .3, .42, .11, .13), (-.44, .1, .44, .14, .11, .14), (.0, .36, -.42, -.46, .14, .06), (.0, .1, .44, -.44, .07, .18)],
         "yama": [(0, -.32, 0, .46, .15, .10), (-.38, -.32, -.38, .14, .13, .10), (.38, -.36, .38, .14, .10, .14), (-.44, -.32, .42, -.34, .12, .14)],
         "mizu": [(0, -.46, 0, .48, .09, .14), (-.44, .2, -.1, .18, .10, .12), (-.1, .18, -.44, -.3, .12, .05), (.4, .32, .08, .1, .13, .05), (.06, .12, .46, -.36, .07, .18)],
         "kokoro": [(-.38, .12, -.46, -.24, .08, .15), (-.18, .24, -.02, -.34, .09, .15), (-.02, -.36, .34, -.22, .15, .06), (.06, .42, .16, .2, .07, .16), (.34, .18, .48, -.1, .07, .16)]}
def kanji(n, ch, s, at, c, d=.05):
    kids = []
    for i, (x0, y0, x1, y1, w0, w1) in enumerate(KANJI[ch]):
        dx, dy = (x1-x0)*s, (y1-y0)*s; w = max(w0, w1)*s
        a = math.degrees(math.atan2(-dx, dy)); taper = 1-min(w0, w1)/max(w0, w1)
        if w0 < w1: a += 180                      # cone narrows toward +Y
        kids.append(box(f"stroke{i}", [(x0+x1)/2*s, (y0+y1)/2*s, 0], [w, math.hypot(dx, dy)+w*.5, d], c, rotate=[0, 0, a], cone=taper*.7, round=.5))
    return grp(n, kids, at=at, mode="sub")


def spline(n, pts, c, **k):
    return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def moss(n, at, size, **k): return ball(n, at, size, MOSS, **k)      # paint mode does not show in the preview: thin proud clumps


def stone_monument_sekihi():
    T = .19
    base = [plinth("Base", 2.05, .16, 2.4, DKST, ch=.07),
            box("base_joints", [0, .08, 0], [.69, .3, 2.6], VOID, mode="seam", blend=.018, repeat=lin(2, 1, 1, .69))]
    shell = grp("Shell", [ball("dome", [0, .46, 0], [1.56, .88, 1.66], ST2),
                          box("flat", [0, .08, 0], [3, .72, 3], ST2, mode="sub"),
                          S("polygon", "plates", [0, .75, 0], [.5, 1, .5], DKST, points=6, mode="seam", blend=.032, repeat=lin(3, 1, 4, .46, 0, .46)),
                          ball("rim", [0, .45, 0], [1.56, .09, 1.66], ST),
                          ball("scallop", [0, .45, 0], [.22, .1, .22], ST, repeat=rad(30, .77))])
    body = ball("body", [0, .38, .02], [1.22, .36, 1.42], DKST)
    def leg(n, sz, reach):
        foot = [.93, .22, sz*reach]
        return grp(n, [spline("limb", [[.4, .42, sz*.4, .17], [.86, .42, sz*.55, .15], [.93, .24, sz*(reach-.06), .11]], ST2),
                       box("paw", [foot[0], .21, foot[2]+.05], [.27, .12, .24], ST, round=.45),
                       box("claws", [foot[0], .19, foot[2]+.2], [.05, .12, .06], STL, rotate=[90, 0, 0], cone=.9, repeat=lin(3, 1, 1, .085))], mirror="x")
    head = grp("Head", [spline("neck", [[0, .42, .6, .22], [0, .55, .98, .17], [0, .84, 1.1, .14], [0, .98, 1.17, .14]], ST2),
                        ball("skull", [0, 1.03, 1.23], [.38, .3, .44], ST, blend=.04),
                        box("jaw_line", [0, .98, 1.43], [.6, .022, .3], VOID, mode="sub"),
                        ball("socket", [.14, 1.08, 1.35], .11, DKST, mode="sub", mirror="x"),
                        ball("eye", [.126, 1.078, 1.342], .065, STL, mirror="x"),
                        box("brow", [.13, 1.14, 1.33], [.13, .04, .14], ST2, rotate=[0, 0, -12], round=.3, mirror="x")])
    tail = spline("tail", [[0, .4, -.7, .11], [.05, .3, -.98, .07], [.24, .2, -1.08, .025]], ST2)
    turtle = [body, leg("Front_legs", 1, .78), leg("Back_legs", -1, .76), shell, head, tail]
    socket = [plinth("Socket", 1.34, .14, .66, ST, ch=.05, y=.82),
              box("step", [0, 1.02, 0], [1.2, .12, .54], STL, round=.08)]
    # one tall natural stone: a slab, a domed top, six big shallow cuts and one chipped corner
    cut = lambda n, x, y, a, rz=0: box(n, [x, y, 0], [1, 3.2, 1.2], ST2, mode="sub", rotate=[0, rz, a])
    slab = grp("Slab", [box("body", [0, 2.02, 0], [1.16, 2.0, 2*T], ST, round=.03),
                        cyl("crown", [.05, 1.95, 0], 1.08, 1, ST, axis="z", mode="intersect"),
                        cut("left_low", -1.03, 1.0, 8), cut("left_high", -1.01, 3.0, -11, 7), cut("right_low", 1.05, 1.2, -6, -6), cut("right_high", 1.03, 3.05, 12),
                        box("shoulder", [-.62, 3.02, 0], [.7, .5, 1], ST2, mode="sub", rotate=[0, 0, 24]),
                        box("chip", [.5, 2.92, .2], [.34, .34, .34], STL, mode="sub", rotate=[35, 20, 45]),
                        box("face_cut", [0, 1.95, T], [.66, 1.58, .08], STL, mode="sub", mirror="z")]
                  + [kanji(f"char{i}", ch, .31, [0, 2.53-i*.385, T-.045], VOID) for i, ch in enumerate(("ten", "yama", "mizu", "kokoro"))])
    dish = grp("Dish", [lathe("bowl", [0, .05, 0], [[.1, -.05], [.14, -.01], [.2, .05]], STL),
                        cyl("hollow", [0, .11, 0], .16, .08, DKST, mode="sub"),
                        ball("offering", [0, .085, 0], .085, PAPER, repeat=lin(3, 1, 1, .08))], at=[.42, .155, 1.14])
    vase = grp("Vase", [lathe("jar", [0, .15, 0], [[.08, -.15], [.12, -.05], [.05, .09], [.07, .15]], DKST),
                        cyl("stem", [0, .38, 0], .014, .2, MOSS),
                        ball("petals", [0, .48, 0], [.07, .045, .07], VERM, repeat=rad(5, .05)),
                        ball("heart", [0, .49, 0], .055, GOLD),
                        ball("leaf", [.05, .36, 0], [.12, .025, .05], MOSS, rotate=[0, 0, 30])], at=[-.42, .155, 1.14])
    mosses = [moss("moss_a", [-.78, .16, .95], [.34, .06, .26]), moss("moss_a2", [-.64, .16, 1.06], [.22, .05, .18]), moss("moss_b", [.82, .16, -.95], [.3, .06, .34]),
              moss("moss_c", [.42, .8, -.42], [.34, .1, .28], rotate=[-24, 0, -22]), moss("moss_c2", [.3, .84, -.55], [.22, .09, .2], rotate=[-30, 0, -14])]
    about = ("Kifu memorial stone. Mass: a base slab, a tortoise (body, scalloped shell, elbowed clawed legs, raised head), a stepped socket, one tall natural slab. "
             "Cut: six shallow planes and one chip on the slab, sunken face, a column of four brush characters, shell plates as seams. "
             "Added: offering dish and flower vase, moss patches.")
    return about, [L("Stone", base+turtle+socket+[slab, dish, vase]+mosses, .92)]


def stone_waymarker():
    H = .23
    stones = [box(f"stone{i}", [math.sin(math.radians(a))*.45, .05, math.cos(math.radians(a))*.45], sz, c, rotate=[5, a, 8], round=.35, cone=.2)
              for i, (a, sz, c) in enumerate([(15, [.4, .2, .26], ST2), (85, [.3, .18, .3], DKST), (158, [.38, .25, .28], ST), (232, [.34, .18, .28], ST2), (305, [.36, .2, .3], DKST)])]
    tuft = lambda n, at: grp(n, [grp("blades", [box("blade", [0, .09, .045], [.045, .2, .024], MOSS, cone=.65, rotate=[26, 0, 0])], repeat=rad(7, .001))], at=at)
    grass = [tuft("tuft_a", [.47, 0, .26]), tuft("tuft_b", [-.3, 0, .52])]
    floor = box("floor", [0, -.5, 0], [3, 1, 3], DKST, mode="sub")

    Y = .2                                        # pivot of the lean; heights below are above it
    panel = lambda nm, **k: box(nm, [0, .56, H], [.35, .84, .08], STL, mode="sub", **k)
    zc = H-.045
    front = [kanji(f"f{i}", ch, .15, [0, .55-i*.175, zc], VOID) for i, ch in enumerate(("yama", "kawa", "ten"))]
    back = grp("back_writing", [kanji("b0", "kokoro", .25, [0, .6, zc], VOID)], rotate=[0, 180, 0], mode="sub")
    left = grp("left_writing", [kanji("l0", "mizu", .25, [0, .6, zc], VOID)], rotate=[0, -90, 0], mode="sub")
    pillar = grp("Pillar", [box("shaft", [0, .52, 0], [2*H, 1.04, 2*H], ST, round=.07),
                            panel("panel_fb", mirror="z"),
                            grp("sides", [panel("panel_lr", mirror="z")], rotate=[0, 90, 0], mode="sub"),
                            box("broken_corner", [.25, 1.04, .25], [.2, .24, .2], STL, mode="sub", rotate=[35, 45, 0]),
                            box("wear_a", [-.25, .3, .25], [.07, .2, .07], ST2, mode="sub", rotate=[0, 45, 8]),
                            box("crack_a", [-.14, .93, H], [.012, .26, .1], VOID, mode="sub", rotate=[0, 0, -32])]
                    + front+[back, left])
    HC, z = "#c4c3b4", H-.03
    hand = grp("Hand", [box("cuff", [-.1, 0, 0], [.055, .17, .05], ST2, round=.1),
                        box("palm", [-.025, -.005, 0], [.12, .14, .05], HC, round=.4),
                        box("index", [.085, .042, 0], [.16, .05, .05], HC, round=.8),
                        box("thumb", [0, .085, 0], [.11, .04, .045], HC, round=.8, rotate=[0, 0, 16]),
                        box("curled", [.038, -.03, .002], [.085, .034, .05], HC, round=.8, repeat=lin(1, 3, 1, 0, .037))], at=[-.02, .825, z])
    arrow = grp("Arrow", [grp("a", [box("shaft", [0, -.02, z], [.05, .34, .045], HC, round=.2),
                                    box("head", [.05, .1, z], [.045, .17, .045], HC, rotate=[0, 0, 45], mirror="x", round=.2)], at=[0, .66, 0])], rotate=[0, 90, 0])
    cap = [box("neck", [0, 1.07, 0], [.42, .07, .42], DKST),
           box("eave", [0, 1.155, 0], [.66, .11, .66], ST, round=.1),
           grp("Roof", [box("block", [0, 1.34, 0], [.62, .27, .62], STL),
                        cyl("scoop_x", [.38, 1.51, 0], .31, 1, STL, axis="z", mode="sub", mirror="x"),
                        cyl("scoop_z", [0, 1.51, .38], .31, 1, STL, axis="x", mode="sub", mirror="z")]),
           lathe("jewel", [0, 1.6, 0], [[.055, -.1], [.095, -.02], [.075, .04], [0, .11]], ST)]
    def sandal(n, x, a):
        return grp(n, [box("sole", [0, 0, 0], [.1, .22, .03], STRAW, round=.8),
                       box("strap", [.022, .025, .022], [.018, .1, .018], VERM, rotate=[0, 0, 32], mirror="x", round=.5)], at=[x, .6, .345], rotate=[0, 0, a])
    sandals = grp("Sandals", [spline("cord_a", [[0, .99, .325, .012], [-.05, .7, .345, .012]], PALE),
                              sandal("sandal_a", -.055, -8), sandal("sandal_b", .06, 10)], rotate=[0, -45, 0])
    lean = grp("Leaning", [pillar, hand, arrow, *cap, box("cord_band", [0, .99, 0], [.475, .025, .475], PALE), sandals], at=[0, Y, 0], rotate=[0, 0, 3.5])
    foot = box("foot", [0, .13, 0], [.66, .2, .66], ST2, round=.15, cone=.1)
    about = ("Michishirube. Mass: a leaning square shaft on a foot stone held by six half-sunk set stones. Cut: sunken panel on four faces, brush characters on three, "
             "broken corner, worn edges, a crack, concave cap slopes. Added: pointing hand in front, one arrow, heavy cap with jewel, straw sandals on a cord, grass tufts.")
    return about, [L("Stone", stones+[foot, lean, floor], .92), L("Ground", grass, 1)]


def shrine_tree_stump():
    Y = 3.3
    FRESH = "#b58a5c"
    def root(n, a, reach, r, top, start=.95):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        p = lambda d, y, rr, off=0: [s*d+c*off, y, c*d-s*off, rr]
        return spline(n, [p(.82, top, .06, .05), p(.83, (top+start)/2+.1, .12, -.05), p(.84, start, r*.85), p(1.02, .34, r, .03), p(reach*.82, .12, r*.62, -.08), p(reach, .03, r*.22, .05)], BARK2, blend=.07)
    roots = [root("root0", 48, 1.7, .27, 2.6), root("root1", 98, 1.6, .21, 2.9, .7), root("root2", 148, 1.8, .29, 2.5, 1.15),
             root("root3", 208, 1.7, .25, 2.9, .8), root("root4", 262, 1.75, .28, 2.4, 1.05), root("root5", 312, 1.6, .25, 2.8)]
    def ridge(n, a, y0, y1):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        return spline(n, [[s*.86, y0, c*.86, .11], [s*.86+c*.05, (y0+y1)/2, c*.86-s*.05, .12], [s*.83, y1, c*.83, .05]], BARK2, blend=.07)
    ridges = [ridge("ridge0", 76, .4, 2.7), ridge("ridge1", 122, .5, 3.0), ridge("ridge2", 178, .3, 2.8), ridge("ridge3", 236, .5, 2.6)]
    def shard(n, a, y, h, w, t, lean):
        return grp(n, [box("tooth", [0, h/2-.1, .74], [w, h, t], BARK, cone=.995, rotate=[lean, 0, 0]),
                       box("fresh", [w*.14, h*.36-.1, .66], [w*.6, h*.72, t*.7], FRESH, cone=.995, rotate=[lean*.7, 0, 4])], at=[0, y, 0], rotate=[0, a, 0])
    crown = [shard(f"shard{i}", *v) for i, v in enumerate([(182, 2.95, 1.25, .5, .24, 14), (146, 2.95, .8, .34, .2, 24), (216, 2.86, .9, .32, .2, 20),
                                                              (262, 2.9, .65, .36, .2, 28), (104, 2.85, .75, .32, .2, 22), (318, 2.8, .55, .4, .18, 26), (40, 2.75, .46, .36, .18, 30)])]
    knot = lambda n, a, y: grp(n, [ball("boss", [0, 0, .9], [.3, .38, .2], BARK2, blend=.05), ball("eye", [0, 0, 1.0], [.13, .19, .14], HEART, mode="sub")], at=[0, y, 0], rotate=[0, a, 0])
    trunk = grp("Trunk", [lathe("bole", [0, Y/2, 0], [[1.2, -1.65], [.99, -1.25], [.9, -.6], [.87, .3], [.9, 1.2], [.89, 1.65]], BARK),
                          *roots, *ridges,
                          box("break_a", [.3, 3.6, .7], [2.8, 1.2, 2.4], FRESH, mode="sub", rotate=[20, 0, -14]),
                          box("break_b", [-.95, 3.5, .5], [1.2, .9, 1.6], FRESH, mode="sub", rotate=[0, -20, 34]),
                          box("wedge", [0, 3.25, 0], [.34, .34, 2.6], FRESH, mode="sub", rotate=[0, 62, 45]),
                          lathe("hollow", [0, 2.75, 0], [[0, -1.45], [.45, -1.1], [.6, -.3], [.64, .9], [.66, 1.7]], FRESH, mode="sub"),
                          *[cyl(f"growth{i}", [0, 3.1, 0], r, 1.4, HEART, mode="seam", blend=.022) for i, r in enumerate((.71, .8))],
                          box("bark_lines", [0, 1.6, 0], [.05, 2.6, 4.4], HEART, mode="seam", blend=.045, rotate=[0, 20, 0], repeat=rad(7, .001)),
                          *crown,
                          knot("knot_a", -38, 2.05), knot("knot_b", 55, 1.2),
                          box("door_niche", [0, 1.24, .95], [.8, 1.3, .66], VOID, mode="sub"),
                          box("floor", [0, -1, 0], [8, 2, 8], BARK, mode="sub"),
                          grp("Moss_low", [moss("clump", [0, .62, 1.02], [.42, .5, .18])], rotate=[0, -68, 0]), grp("Moss_mid", [moss("clump", [0, 1.5, .87], [.36, .7, .12])], rotate=[0, -60, 0]), grp("Moss_high", [moss("clump", [0, 2.35, .87], [.3, .42, .1])], rotate=[0, -72, 0])])
    branch = spline("branch", [[-.75, 1.95, .35, .11], [-1.15, 2.1, .55, .065], [-1.35, 2.42, .62, .035]], BARK)
    door = [box("sill", [0, .57, .9], [.98, .1, .34], AGW, round=.06),
            box("jamb", [.42, 1.22, .93], [.11, 1.24, .16], VERM, mirror="x", round=.06),
            box("lintel", [0, 1.84, .94], [1.1, .11, .18], VERM, round=.06),
            box("leaf", [.18, 1.14, .78], [.34, 1.04, .06], PALE, mirror="x"),
            box("leaf_boards", [0, 1.14, .81], [.11, 1.0, .05], DKW, mode="seam", blend=.016, repeat=lin(5, 1, 1, .115)),
            box("band", [.18, 1.14, .815], [.34, .055, .03], DKW, repeat=lin(1, 3, 1, 0, .4)),
            box("stud", [.05, 1.14, .835], [.04, .04, .03], GOLD, round=.5, mirror="x"),
            box("hood_bracket", [.48, 1.9, 1.1], [.09, .09, .66], AGW, mirror="x"),
            box("hood_plate", [.48, 1.97, 1.2], [.09, .07, .86], DKW, mirror="x"),
            grp("Gable_board", [box("tri", [0, 2.18, 1.43], [1.3, .6, .05], PALE),
                                box("cut", [.58, 2.49, 1.43], [1.6, .5, .2], PALE, mode="sub", rotate=[0, 0, -30], mirror="x")]),
            box("barge", [.36, 2.29, 1.63], [.88, .1, .06], DKW, rotate=[0, 0, -30], mirror="x"),
            box("king", [0, 2.2, 1.47], [.08, .42, .04], VERM),
            # offering box on the middle step
            box("saisen", [0, .47, 1.35], [.44, .27, .22], AGW, round=.06),
            box("saisen_slot", [0, .61, 1.35], [.35, .08, .16], VOID, mode="sub"),
            box("saisen_bars", [0, .59, 1.35], [.03, .03, .18], PALE, repeat=lin(4, 1, 1, .085))]
    hood = grp("Hood", [gable_roof("Roof", .9, .86, .52, TILE, TILE2, ridge=.1, pitch=.18, roll=.028, course=.19, t=.055)], at=[0, 2.0, 1.2], rotate=[0, 90, 0])
    steps = [box("step_top", [0, .25, 1.07], [1.14, .5, .32], ST, round=.04),
             box("step_mid", [0, .17, 1.33], [1.22, .34, .26], ST2, round=.04),
             box("step_low", [0, .09, 1.55], [1.3, .18, .22], ST, round=.04),
             box("cheek", [.68, .2, 1.3], [.18, .4, .68], DKST, round=.1, mirror="x")]
    rocks = [box(f"rock{i}", a, sz, c, rotate=[6, r, 10], round=.3, cone=.3)
             for i, (a, sz, c, r) in enumerate([([-1.25, .12, 1.0], [.55, .34, .42], ST2, 30), ([1.18, .09, .6], [.4, .24, .34], DKST, -25), ([-1.66, .08, -.1], [.34, .2, .3], ST, 70), ([1.18, .11, -1.22], [.46, .28, .36], ST, 10)])]
    RY, R = 2.82, .97
    rope_ = grp("Shimenawa", [grp("strand", [ball("lobe", [0, 0, 0], [.11, .19, .15], STRAW, rotate=[0, 0, 42])], repeat=rad(64, R))], at=[0, RY, 0])
    shide = grp("Shide", [grp("ring8", [grp("zigzag", [box("fold0", [-.05, -.13, 0], [.1, .14, .022], PAPER), box("fold1", [0, -.25, .008], [.1, .14, .022], PAPER), box("fold2", [.05, -.37, .016], [.1, .14, .022], PAPER)],
                                               at=[0, RY, R+.08])], repeat=rad(8, .001))], rotate=[0, 22.5, 0])
    tassel = lambda n, a: grp(n, [lathe("straw", [0, -.24, R+.06], [[.085, -.17], [.07, 0], [.03, .12], [.035, .18]], STRAW),
                                  box("tie", [0, -.14, R+.06], [.1, .03, .1], PALE)], at=[0, RY, 0], rotate=[0, a, 0])
    straw = [rope_, tassel("tassel_l", -45), tassel("tassel_r", 45)]
    lantern = grp("Lantern", [cyl("cord", [0, .25, 0], .012, .24, IRON), cyl("lid", [0, .15, 0], .09, .05, IRON, round=.2),
                              lathe("paper", [0, 0, 0], [[.09, -.14], [.15, -.05], [.15, .05], [.09, .14]], PAPER),
                              ring("rib", -.008, .008, .157, .12, VERM, repeat=lin(1, 3, 1, 0, .07)),
                              cyl("foot", [0, -.155, 0], .09, .05, IRON, round=.2)], at=[.68, 1.68, 1.45])
    leaves = [grp("Leaves", [ball("leaf", [0, 0, .12], [.13, .05, .26], MOSS, rotate=[14, 0, 0]), ball("leaf_up", [0, .08, .07], [.11, .05, .2], "#86a455", rotate=[-35, 0, 0])], at=[0, 0, 0], repeat=rad(5, .001))]
    cluster = grp("Cluster", leaves, at=[-1.36, 2.44, .63])
    about = ("Sacred stump. Mass: a flared lathe bole, six roots that run up as bark ridges. Cut: hollow heart, break planes and wedges, growth rings and fissures as seams, knots, a door niche. "
             "Added: outward leaning splinters with pale inner wood, a branch with leaves, a tiled gabled porch with lantern, stone steps, offering box, rope with tassels and eight zigzag shide, moss, rocks.")
    return about, [L("Wood", [trunk, branch, *door], .85), L("Tile", [hood], .8), L("Stone", steps+rocks, .92), L("Straw", straw, .9), L("Accent", [shide, lantern, cluster], .8)]


DIRS = {"stone_monument_sekihi": "japanese/props/statues/stone_monument_sekihi", "stone_waymarker": "japanese/props/statues/stone_waymarker",
        "shrine_tree_stump": "japanese/architecture/shrine/shrine_tree_stump"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
