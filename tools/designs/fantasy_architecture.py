"""Open-world fantasy, architecture.  python tools/designs/fantasy_architecture.py [id ...]"""
import json, pathlib, sys, math
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
ST, DR, DK, WD, WD2, WL, BZ, BZ2, CY, CY2 = "#9da298", "#c4c6b9", "#70756d", "#6c3f2a", "#532f20", "#8d5d3a", "#b5843c", "#8a622b", "#55d3e3", "#2f9fbd"
SL, SL2, TURF, SOIL = "#3f5f6d", "#34505d", "#6f8a45", "#6b5338"
def hexbolt(n, at, r, c=BZ, **k): return S("polygon", n, at, [2*r, .05, 2*r], c, axis="z", points=6, round=.2, **k)

def wall_rune_ashlar():
    ys = [.36, .86, 1.24, 1.78, 2.28, 2.62, 3.0]
    stone = [box("Slab", [0, 1.5, 0], [3, 3, .5], ST), ashlar("Courses", 3, ys, [2, 3, 2, 3, -1, 2], .25, ST), plinth("Plinth", 3, .36, .74, DK),
             grp("Plinth_joints", [box("j", [0, .16, .37], [.035, .5, .08], DK, mirror="z", repeat=lin(2, 1, 1, 1.5, 0, 0))], mode="sub"),
             box("Coping", [0, 3.08, 0], [3, .24, .66], DR, round=.12), box("Coping_shadow", [0, 2.95, .33], [3.2, .05, .06], DR, mode="sub", mirror="z"),
             almond_ring("Niche_frame", [0, 1.42, .23], .46, .86, .15, .20, DR), almond("Niche", [0, 1.42, .28], .46, .86, .62, DK, mode="sub"),
             grp("Frame_joints", [box("cut", [.40, .42, .35], [.5, .03, .1], DR, rotate=[0, 0, 28]), box("cut2", [.40, -.42, .35], [.5, .03, .1], DR, rotate=[0, 0, -28]), box("cut3", [.55, 0, .35], [.4, .03, .1], DR)], at=[0, 1.42, 0], mirror="x", mode="sub"),
             box("Niche_ledge", [0, .86, .20], [.62, .14, .42], DR, round=.15)]
    metal = [grp("Rune_band", [box("band", [0, 2.45, .24], [3, .27, .09], BZ, mirror="z"), box("lip", [0, 2.45, .275], [3.2, .17, .05], BZ2, mode="sub", mirror="z"),
                               *[rune(f"rune{i}", [-1.25+.5*i, 2.45, .27], .15, i, BZ, mode="add", d=.035) for i in range(6)], box("studs", [0, 2.45, .27], [.05, .27, .05], BZ, repeat=lin(5, 1, 1, .5, 0, 0))])]
    glass = [grp("Crystals", [crystal("tall", [0, 0, 0], .12, .78, CY), crystal("left", [-.13, 0, .03], .085, .50, CY2, rot=(4, 0, 16)), crystal("right", [.14, 0, .02], .09, .56, CY, rot=(4, 20, -15)), crystal("front", [.03, 0, .10], .065, .32, CY2, rot=(18, 0, -4))], at=[0, .90, .20])]
    return "Mass: slab on a bevelled plinth. Cut: irregular courses on both faces, almond niche (one folded cylinder). Added: frame, bronze rune band, crystals.", [L("Stone", stone, .9), L("Metal", metal, .35, 1), L("Glass", glass, .1)]

def wall_timber_hall():
    wood = [grp("Staves", [box("stave", [0, 0, 0], [.235, 2.2, .16], WL, round=.25, repeat=lin(12, 1, 1, .25, 0, 0))], at=[0, 1.5, 0]), box("Core", [0, 1.5, 0], [3, 2.2, .08], WD2),
            grp("Posts", [box("post", [1.33, 1.62, 0], [.34, 2.5, .44], WD, round=.06), box("chamfer", [1.16, 1.6, .22], [.09, 1.6, .09], WD, mode="sub", rotate=[0, 45, 0], mirror="z"),
                          box("foot_block", [1.33, .60, 0], [.342, .28, .54], WD, round=.08), box("cap_block", [1.33, 2.56, 0], [.342, .22, .56], WD, round=.08)], mirror="x"),
            box("Sill_beam", [0, .56, 0], [3, .22, .36], WD, round=.06), box("Head_beam", [0, 2.80, 0], [3, .32, .48], WD, round=.05),
            grp("Head_notches", [box("notch", [0, 2.66, .25], [.12, .10, .10], WD2, mirror="z", repeat=lin(9, 1, 1, .3, 0, 0))], mode="sub"),
            grp("Horn_braces", [horn("brace", [-.55, .62, .14], 1.86, .30, .12, 2, 88, .16, WD, round=.05)], mirror="xz")]
    stone = [plinth("Plinth", 3, .46, .66, ST), grp("Joints", [box("j", [0, .2, .33], [.035, .6, .08], ST, mirror="z", repeat=lin(3, 1, 1, .9, 0, 0))], mode="sub")]
    metal = [grp("Boss", [cyl("disc", [0, 0, 0], .30, .09, BZ, axis="z", round=.3), grp("ring_groove", [cyl("o", [0, 0, .05], .24, .05, BZ2, axis="z"), cyl("i", [0, 0, .05], .19, .2, BZ2, axis="z", mode="sub")], mode="sub"),
                          ball("umbo", [0, 0, .03], [.2, .2, .13], BZ), box("rays", [0, 0, .045], [.035, .10, .04], BZ, repeat=rad(8, .27, "z"))], at=[0, 1.72, .125]),
             grp("Straps", [box("strap", [1.33, 0, 0], [.35, .10, .47], BZ, repeat=lin(1, 2, 1, 0, 1.35, 0))], at=[0, 1.62, 0], mirror="x"),
             grp("Strap_nails", [hexbolt("nail", [1.33, 0, .24], .035, BZ2, repeat=lin(2, 2, 1, .18, 1.35, 0))], at=[0, 1.62, 0], mirror="xz")]
    return "Mass: staves (one, repeated) between posts and beams. Horn braces: disc minus off-centre disc, one quarter mirrored x and z. Boss with ring groove.", [L("Wood", wood, .8), L("Stone", stone, .9), L("Metal", metal, .35, 1)]

def gate_horned_arch():
    stone = [grp("Rune_stones", [box("block", [1.72, .46, 0], [.78, .92, .86], ST, round=.06, cone=.12), box("foot", [1.72, .11, 0], [.96, .22, 1.04], DK, round=.1), rune("rune_f", [1.72, .56, .385], .42, 0, DK, d=.10), rune("rune_b", [1.72, .56, -.385], .42, 2, DK, d=.10)], mirror="x")]
    wood = [grp("Posts", [box("post", [1.72, 1.98, 0], [.46, 2.2, .46], WD, round=.05), box("edge", [1.49, 2.0, .23], [.10, 1.5, .10], WD, rotate=[0, 45, 0], mode="sub", mirror="z"), box("edge2", [1.95, 2.0, .23], [.10, 1.5, .10], WD, rotate=[0, 45, 0], mode="sub", mirror="z")], mirror="x"),
            horn("Horn_right", [-.55, 2.05, .13], 2.55, .50, .10, -4, 92, .25, WD, round=.05), horn("Horn_left", [.55, 2.05, -.13], 2.55, .10, .50, 88, 184, .25, WL, round=.05),
            box("Lintel", [0, 2.98, 0], [3.9, .36, .60], WD2, round=.06), box("Lintel_scoop", [0, 2.78, 0], [2.3, .12, 1], WD2, round=.8, mode="sub"),
            grp("Lintel_ends", [box("dentil", [2.0, 2.98, 0], [.14, .22, .42], WL, round=.1)], mirror="x"),
            grp("Knee_braces", [horn("knee", [.62, 2.0, 0], .92, .20, .12, 5, 82, .22, WL, round=.05)], mirror="x")]
    metal = [grp("Post_bands", [box("band", [1.72, 0, 0], [.50, .13, .50], BZ, repeat=lin(1, 2, 1, 0, 1.3, 0)), hexbolt("bolts", [1.72, 0, .26], .045, BZ2, repeat=lin(1, 2, 1, 0, 1.3, 0), mirror="z")], at=[0, 1.75, 0], mirror="x"),
             grp("Lintel_bands", [box("band", [.95, 2.98, 0], [.16, .40, .64], BZ)], mirror="x"), grp("Crossing_bolt", [cyl("plate", [0, 4.42, 0], .13, .60, BZ, axis="z", round=.1)]),
             grp("Eye_ring", [almond_ring("ring", [0, 3.0, .31], .22, .34, .07, .12, BZ)], mirror="z")]
    glass = [grp("Eye", [almond("gem", [0, 3.0, .30], .22, .34, .14, CY, round=.3)], mirror="z")]
    return "Mass: two posts (one mirrored) on rune stones. The crossing horns are discs minus off-centre discs, one in front of the other so they lap. Cut: chamfers, runes, lintel scoop.", [L("Stone", stone, .9), L("Wood", wood, .8), L("Metal", metal, .35, 1), L("Glass", glass, .1)]

def door_round_burrow():
    Y = 1.22
    clip = lambda c: box("ground_clip", [0, 3, 0], [8, 6, 8], c, mode="intersect")
    ground = [grp("Mound", [cyl("barrel", [0, Y, -.45], 1.50, 1.2, SOIL, axis="z", round=.08), box("sides", [0, Y/2, -.45], [3.0, Y, 1.2], SOIL), clip(SOIL)]), grp("Turf", [cyl("cap", [0, Y, -.40], 1.68, 1.44, TURF, axis="z", round=.18), cyl("hollow", [0, Y-.06, .10], 1.50, 2.4, TURF, axis="z", mode="sub"),
              box("sides", [0, 2.1, 0], [5, 2.6, 5], TURF, mode="intersect")]), box("Turf_skirt", [1.59, .48, -.40], [.18, .84, 1.44], TURF, round=.25, mirror="x")]
    stone = [grp("Front_wall", [cyl("disc", [0, Y, .06], 1.49, .30, ST, axis="z"), box("base", [0, Y/2, .06], [2.98, Y, .30], ST), clip(ST)]),
             grp("Rubble_joints", [box("a", [0, Y, .21], [.04, .7, .08], ST, repeat=rad(11, 1.42, "z")), grp("ring_j", [cyl("o", [0, Y, .21], 1.345, .08, ST, axis="z"), cyl("i", [0, Y, .21], 1.31, .2, ST, axis="z", mode="sub")])], mode="sub"),
             grp("Door_ring", [cyl("ring", [0, Y, .14], 1.17, .42, DR, axis="z", round=.05), box("joints", [0, Y, .3], [.035, .5, .3], DR, mode="sub", repeat=rad(16, 1.08, "z")), clip(DR)]),
             cyl("Door_hole", [0, Y, .3], .92, .9, DK, axis="z", mode="sub"), grp("Keystone", [box("key", [0, Y+1.09, .20], [.34, .46, .46], DR, round=.08, rotate=[180, 0, 0], cone=.25), rune("r", [0, Y+1.09, .43], .24, 3, DK)]),
             box("Threshold", [0, .10, .50], [1.7, .20, .80], DK, round=.12), box("Step", [0, .05, .98], [1.3, .10, .5], ST, round=.12),
             grp("Cheek_stones", [box("cheek", [1.34, .26, .42], [.42, .52, .50], ST, round=.14, rotate=[0, 12, 0])], mirror="x"),
             grp("Chimney", [cyl("stack", [.72, 2.72, -.5], .20, .8, ST, round=.05), cyl("lip", [.72, 3.06, -.5], .26, .12, DR, round=.3), cyl("flue", [.72, 3.1, -.5], .11, .6, DK, mode="sub")])]
    wood = [grp("Door", [box("planks", [0, 0, 0], [.255, 2, .12], WL, round=.14, repeat=lin(7, 1, 1, .265, 0, 0)), cyl("round", [0, 0, 0], .915, .5, WL, axis="z", mode="intersect"),
                         grp("rim", [cyl("o", [0, 0, .06], .915, .10, WD, axis="z", round=.1), cyl("i", [0, 0, .06], .79, .4, WD, axis="z", mode="sub")])], at=[0, Y, .16])]
    metal = [grp("Fan_hinge", [grp("strap", [box("s", [.50, 0, 0], [1.0, .085, .05], BZ, round=.1), ball("tip", [1.0, 0, 0], [.17, .17, .07], BZ)], rotate=[0, 0, r]) for r in (-27, 0, 27)] + [cyl("root", [0, 0, 0], .14, .10, BZ, axis="z", round=.2)], at=[-.80, Y, .25]),
             grp("Knob", [cyl("rose", [0, 0, 0], .13, .05, BZ2, axis="z", round=.2), ball("ball", [0, 0, .08], .16, BZ)], at=[.62, Y, .25])]
    return "Mass: a barrel of earth behind a stone disc. Cut: round hole, radial joints, flue. The door is a row of planks clipped by a cylinder; the turf is a shell clipped to the upper half.", [L("Ground", ground, 1), L("Stone", stone, .9), L("Wood", wood, .8), L("Metal", metal, .35, 1)]

def window_almond_tracery():
    Y, a, b = 1.45, .50, .92
    ys = [.0, .42, .95, 1.40, 1.92, 2.36, 2.8]
    stone = [box("Panel", [0, 1.4, 0], [1.8, 2.8, .42], ST), ashlar("Courses", 1.8, ys, [1, 2, 1, 2, 1, 1], .21, ST),
             grp("Outer_order", [almond_ring("ring", [0, Y, .20], a+.10, b+.14, .14, .16, DR)], mirror="z"), almond("Splay", [0, Y, .22], a+.10, b+.14, .26, DR, mode="sub"), almond("Splay_back", [0, Y, -.22], a+.10, b+.14, .26, DR, mode="sub"),
             almond("Opening", [0, Y, 0], a, b, 2, DR, mode="sub"),
             grp("Tracery", [box("mullion", [0, -.42, 0], [.09, 1.3, .17], DR, round=.1), grp("eye", [cyl("o", [0, .36, 0], .275, .17, DR, axis="z", round=.08), cyl("i", [0, .36, 0], .185, 1, DR, axis="z", mode="sub")]),
                             horn("rib", [-.62, -.30, 0], .92, .09, .09, -40, 36, .16, DR), horn("rib2", [.62, -.30, 0], .92, .09, .09, 144, 220, .16, DR), almond("fit", [0, 0, 0], a+.02, b+.04, 2, DR, mode="intersect")], at=[0, Y, 0]),
             box("Sill", [0, .30, .0], [1.3, .20, .66], DR, round=.12), grp("Sill_brackets", [box("bracket", [.45, .13, .24], [.16, .20, .12], DR, round=.2)], mirror="xz")]
    glass = [grp("Panes", [almond("pane", [0, Y, 0], a+.02, b+.04, .06, CY2)])]
    metal = [grp("Eye_boss", [cyl("boss", [0, Y+.36, 0], .085, .20, BZ, axis="z", round=.2), box("spokes", [0, Y+.36, 0], [.04, .14, .10], BZ, repeat=rad(6, .135, "z"))]),
             grp("Keystud", [almond("stud", [0, Y+b+.10, .25], .07, .11, .1, BZ, round=.3)], mirror="z")]
    return "Mass: one panel. Cut: two stepped almond orders and the opening, each one folded cylinder; irregular courses. Tracery ribs are clipped by the same almond.", [L("Stone", stone, .9), L("Glass", glass, .1), L("Metal", metal, .35, 1)]

def tower_mage_crown():
    o = 180/8
    oc = lambda n, y, r, h, c, **k: grp(n, [S("polygon", "oct", [0, 0, 0], [2*r, h, 2*r], c, points=8, round=k.pop("round", 0))], at=[0, y, 0], rotate=[0, 180/8, 0], **k)   # flat faces to the front
    stone = [cyl("Drum", [0, .5, 0], 1.12, 1.0, ST), ring("Drum_bed", .47, .505, 1.4, 1.07, ST, mode="sub"), box("Drum_heads", [0, .25, 0], [.035, .5, .1], ST, mode="sub", repeat=rad(8, 1.12)), grp("Drum_heads_b", [box("h", [0, .74, 0], [.035, .5, .1], ST, repeat=rad(8, 1.12))], rotate=[0, o, 0], mode="sub"),
             cyl("Drum_ring", [0, 1.0, 0], 1.20, .14, DR, round=.3), lathe("Flare", [0, 1.32, 0], [[1.12, -.30], [1.24, -.05], [1.62, .28]], ST),
             grp("Ribs", [grp("rib", [box("bracket", [0, 0, 0], [.20, .78, .22], DR, round=.2)], rotate=[39, 0, 0], at=[0, 1.30, 1.40])], repeat=rad(8, 0)),
             oc("Room", 2.48, 1.62, 1.75, ST), oc("Room_sill", 1.66, 1.76, .16, DR), oc("Cornice_low", 3.26, 1.72, .14, DR), oc("Cornice", 3.42, 1.84, .22, DR),
             grp("Window_frames", [almond_ring("frame", [0, 2.46, 0], .34, .62, .12, .20, DR)], repeat=rad(8, 1.50)), grp("Windows", [almond("w", [0, 2.46, 0], .34, .62, .60, DK)], repeat=rad(8, 1.50), mode="sub"),
             grp("Cornice_dentils", [box("d", [0, 3.14, .02], [.20, .14, .16], DR, round=.1, repeat=lin(3, 1, 1, .42, 0, 0))], repeat=rad(8, 1.50)), cyl("Spire_seat", [0, 3.55, 0], 1.45, .12, DK, mode="sub")]
    glass = [cyl("Lantern", [0, 2.46, 0], 1.34, 1.4, CY2)]
    metal = [grp("Corner_straps", [box("s", [0, 2.46, -.02], [.10, 1.5, .10], BZ, round=.15)], repeat=rad(8, 1.62), rotate=[0, o, 0]), grp("Mullions", [box("m", [0, 2.46, -.06], [.06, 1.24, .08], BZ), cyl("ring", [0, 2.46, -.06], .15, .10, BZ, axis="z"), cyl("ring_i", [0, 2.46, -.06], .09, .3, BZ, axis="z", mode="sub")], repeat=rad(8, 1.50))]
    return "Mass: drum, turned flare, eight-sided room. One rib, window, frame and dentil row, each repeated radially by 8. Cut: windows through to a lit core, joints, spire seat.", [L("Stone", stone, .9), L("Glass", glass, .1), L("Metal", metal, .35, 1)]

def roof_crooked_spire():
    tiles, wood, N = [], [], 9
    x = y = lean = 0; y = .22; r = 1.62
    for i in range(N):
        h, r1 = .60-.018*i, r*(.74-.008*i); lean = -3.3*max(0, i-1)
        tier = [lathe("skirt", [0, h/2, 0], [[r, -h/2], [r1, h/2]], SL if i % 2 else SL2), box("slots", [0, .10, 0], [.045, .30, .16], SL2, mode="sub", repeat=rad(max(6, 18-2*i), r-.03))]
        tiles.append(grp(f"Tier_{i+1}", tier, at=[round(x, 3), round(y, 3), 0], rotate=[0, 0, lean]))
        s = h*.80; x += -s*math.sin(math.radians(lean)); y += s*math.cos(math.radians(lean)); r = r1*1.15
    wood = [cyl("Eave_ring", [0, .14, 0], 1.50, .28, WD, round=.08), box("Rafters", [0, .15, 0], [.13, .16, .34], WL, round=.1, repeat=rad(16, 1.55)), cyl("Underside", [0, .0, 0], 1.25, .3, WD2, mode="sub")]
    tip = grp("Tip", [cyl("collar", [0, .02, 0], .20, .16, BZ, round=.3), cyl("neck", [0, .14, 0], .12, .16, BZ, round=.2), box("claws", [0, .30, 0], [.06, .30, .06], BZ, round=.3, repeat=rad(4, .12))], at=[round(x, 3), round(y, 3), 0], rotate=[0, 0, lean])
    return "Mass: nine two-point lathe skirts, each narrower, shifted and turned a little more than the last, so the spire bends. Cut: one shingle slot per tier, repeated round it.", \
        [L("Tile", tiles, .7), L("Wood", wood, .8), L("Metal", [tip], .35, 1), L("Glass", [grp("Finial", [crystal("gem", [0, .16, 0], .11, .52, CY)], at=[round(x, 3), round(y, 3), 0], rotate=[0, 0, lean])], .1)]

def roof_horned_gable():
    A, W = 56, 1.62       # slope angle, half width at the eave
    H = W*math.tan(math.radians(A)); LEN = W/math.cos(math.radians(A)); rows = 8; st = LEN/rows
    # one slope: courses climb a turned group; each course is one shingle repeated along z and tipped up at its foot
    side = [box("deck", [0, 0, 0], [LEN+.1, .10, 2.3], SL2)]
    for i in range(rows):
        m = 7 if i % 2 else 8
        side.append(grp(f"course_{i+1}", [box("shingle", [0, 0, 0], [st*1.35, .07, .285], SL if (i*3) % 4 else "#4b6d7b", round=.12, repeat=lin(1, 1, m, 0, 0, .30))], at=[LEN/2-st*(i+.5), .085, 0], rotate=[0, 0, 5]))
    tile = [grp("Slopes", [grp("slope", side, at=[W/2, H/2, 0], rotate=[0, 0, -A])], mirror="x"), box("trim_base", [0, 2, 0], [6, 4, 6], SL, mode="intersect")]
    wood = [box("Ridge", [0, H+.13, 0], [.26, .24, 2.62], WD, round=.1), grp("Eave_beams", [box("eave", [W-.10, .10, 0], [.22, .20, 2.5], WD, round=.08)], mirror="x"),
            grp("Gable", [box("planks", [0, 1.2, 1.02], [.27, 2.4, .10], WL, round=.12, repeat=lin(12, 1, 1, .28, 0, 0)), grp("fit", [box("below", [0, -3, 0], [12, 6, 9], WL)], at=[W-.08, 0, 0], rotate=[0, 0, -A], mode="intersect"),
                          grp("fit_l", [box("below", [0, -3, 0], [12, 6, 9], WL)], at=[-W+.08, 0, 0], rotate=[0, 0, A], mode="intersect"), box("base", [0, 2, 0], [6, 4, 6], WL, mode="intersect"), cyl("eye", [0, .92, 1.02], .27, 1, WD2, axis="z", mode="sub")]),
            grp("Eye_frame", [cyl("o", [0, .92, 1.04], .38, .16, WD, axis="z", round=.1), cyl("i", [0, .92, 1.04], .26, 1, WD, axis="z", mode="sub")]), box("Tie_beam", [0, .13, 1.06], [2*W-.1, .26, .20], WD, round=.06),
            # bargeboards that sweep past the ridge and cross as horns
            grp("Barge_right", [box("board", [-.18, .13, 0], [LEN+.35, .27, .12], WD, round=.06)], at=[W/2, H/2, 1.26], rotate=[0, 0, -A]),
            grp("Barge_left", [box("board", [.18, .13, 0], [LEN+.35, .27, .12], WD, round=.06)], at=[-W/2, H/2, 1.26], rotate=[0, 0, A]),
            horn("Horn_l", [.27, H+.52, 1.26], .66, .05, .25, 128, 222, .12, WL),
            horn("Horn_r", [-.27, H+.52, 1.26], .66, .25, .05, -42, 52, .12, WL)]
    metal = [grp("Ridge_plate", [cyl("disc", [0, H+.10, 1.34], .19, .08, BZ, axis="z", round=.2), cyl("boss", [0, H+.10, 1.38], .08, .10, BZ, axis="z", round=.3)]), grp("Ridge_bands", [box("band", [0, H+.13, -.25], [.30, .28, .14], BZ, repeat=lin(1, 1, 3, 0, 0, .85))]),
             grp("Eave_caps", [box("cap", [W-.10, .10, 1.24], [.26, .24, .08], BZ, round=.1)], mirror="xz")]
    return "Mass: one slope of shingle courses in a turned group, mirrored. Gable planks clipped by the two roof planes. Horns: discs minus off-centre discs.", [L("Tile", tile, .7), L("Wood", wood, .8), L("Metal", metal, .35, 1)]

def stairs_rooted_steps():
    n, rise, run = 6, .20, .40
    stone = []
    for i in range(n):
        z = .5*n*run-run*(i+.5)
        stone.append(grp(f"Step_{i+1}", [box("tread", [0, rise*(i+1)-.07, z+.03], [1.96, .14, run+.08], DR, round=.18), box("riser", [0, rise*i+.05 if i else .04, z-.02], [1.86, rise if i else .1, run], ST), cyl("worn", [.08*(-1)**i, rise*(i+1)+.33, z], .36, run+.3, DR, axis="z", mode="sub", blend=.03),
                                         box("joint", [.38 if i % 2 else -.42, rise*(i+1)-.05, z+.2], [.03, .3, .5], ST, mode="sub")]))
    stone += [grp("Body", [box("b", [0, .25+.1*i, .5*n*run-run*(i+1)-.5*(n-i-1)*run], [1.86, .5+.2*i-.02, max(.05, (n-i-1)*run)], DK) for i in range(1, 4)]), box("ground", [0, 3, 0], [6, 6, 6], DK, mode="intersect")]
    sp = lambda nm, pts, c: {"name": nm, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": .05}
    wood = [sp("Root_right", [[.98, .06, 1.42, .05], [1.04, .16, 1.0, .11], [1.0, .42, .55, .14], [1.10, .62, .1, .16], [1.0, 1.0, -.4, .19], [1.08, 1.2, -.85, .24], [1.0, .9, -1.22, .22], [1.02, .15, -1.30, .16]], WD),
            sp("Root_right_fork", [[1.08, .60, .1, .13], [1.22, .30, .42, .10], [1.18, .08, .86, .06]], WD2), sp("Root_right_grip", [[1.05, .95, -.35, .12], [.72, 1.02, -.18, .09], [.42, .84, .06, .055], [.34, .64, .22, .035]], WD2),
            sp("Root_left", [[-.90, .05, 1.36, .05], [-1.02, .22, .9, .12], [-1.08, .50, .4, .15], [-1.0, .86, -.1, .17], [-1.08, 1.12, -.6, .22], [-1.02, 1.1, -1.05, .24], [-1.04, .2, -1.30, .17]], WD),
            sp("Root_left_grip", [[-1.05, .60, .30, .12], [-.74, .66, .44, .085], [-.50, .46, .66, .05]], WD2), sp("Root_left_fork", [[-1.06, .9, -.2, .13], [-1.24, .45, .0, .10], [-1.20, .07, .34, .06]], WD2),
            sp("Root_back", [[1.0, 1.12, -.95, .18], [.4, 1.26, -1.12, .13], [-.3, 1.22, -1.16, .13], [-1.0, 1.1, -1.0, .19]], WD), box("ground", [0, 3, 0], [6, 6, 6], WD, mode="intersect")]
    # bark: two thinner strands wind round every thick root
    def strands(s, turns=1.6):
        out = []
        for j in (0, 1):
            pts = [[round(x+r*.62*math.cos(turns*i+3.1*j), 3), round(y+r*.62*math.sin(turns*i+3.1*j), 3), z, round(r*.62, 3)] for i, (x, y, z, r) in enumerate(s["points"])]
            out.append(sp(f"{s['name']}_strand{j+1}", pts, WD2 if j else WL)); out[-1]["blend"] = .01
        return out
    wood[-1:-1] = [t for s in wood if s["name"] in ("Root_right", "Root_left", "Root_back") for t in strands(s)]
    return "Mass: six worn slabs, each one box dished by a big shallow cylinder. Roots are the one place splines belong: thick, tapering, resting on the stone. Not mirrored.", [L("Stone", stone, .9), L("Wood", wood, .85)]

def bridge_moon_span():
    C, R, V, VR = -2.2, 3.4, -.95, 1.72
    clip = lambda c: box("clip", [0, 2, 0], [4, 4, 4], c, mode="intersect")
    stone = [grp("Body", [cyl("hump", [0, C, 0], R, 1.5, ST, axis="z"), clip(ST)]),
             grp("Deck_joints", [box("j", [0, C, 0], [.035, .10, 1.3], DK, repeat=rad(44, R, "z"))], mode="sub"),
             grp("Parapet", [cyl("wall", [0, C, .79], R+.46, .24, ST, axis="z"), cyl("coping", [0, C, .79], R+.60, .36, DR, axis="z", round=.12), cyl("coping_under", [0, C, .79], R+.46, .5, DR, axis="z", mode="sub"),
                             cyl("wall_again", [0, C, .79], R+.47, .24, ST, axis="z"), cyl("string", [0, C, .79], R+.06, .32, DR, axis="z", round=.1),
                             grp("piercings", [almond("p", [0, 0, 0], .10, .15, 1, DK)], at=[0, C, .79], repeat=rad(40, R+.27, "z"), mode="sub"), clip(ST)], mirror="z"),
             grp("Arch_ring", [cyl("ring", [0, V, .80], VR+.30, .34, DR, axis="z", round=.03), box("joints", [0, V, .9], [.035, .5, .3], DR, mode="sub", repeat=rad(26, VR+.15, "z")), clip(DR)], mirror="z"),
             cyl("Void", [0, V, 0], VR, 4, DK, axis="z", mode="sub"), grp("Keystone", [box("key", [0, V+VR+.17, .86], [.30, .44, .36], DR, rotate=[180, 0, 0], cone=.25, round=.05)], mirror="z"),
             grp("End_posts", [box("post", [1.80, .72, .79], [.40, 1.44, .46], ST, round=.05), box("cap", [1.80, 1.49, .79], [.50, .14, .56], DR, round=.2), rune("r", [1.80, .98, 1.02], .34, 1, DK), box("base", [1.80, .12, .79], [.40, .24, .58], DK, round=.08)], mirror="xz"), box("ends", [0, 2, 0], [4.12, 4, 4], ST, mode="intersect")]
    metal = [grp("Claws", [box("claw", [1.80, 1.62, .79], [.05, .20, .05], BZ, repeat=rad(4, .10)), cyl("seat", [1.80, 1.57, .79], .15, .08, BZ, round=.2)], mirror="xz")]
    glass = [grp("Post_crystals", [crystal("gem", [1.80, 1.56, .79], .09, .36, CY)], mirror="xz")]
    return "Mass: a disc segment for the hump, a larger one for the parapet, a smaller disc cut away for the arch. Joints and piercings repeat radially about the same centres. Quarter built, mirrored xz.", [L("Stone", stone, .9), L("Metal", metal, .35, 1), L("Glass", glass, .1)]

def column_crystal_vein():
    hx = lambda n, y, r, h, c, **k: S("polygon", n, [0, y, 0], [2*r, h, 2*r], c, points=6, rotate=[0, 30, 0], **k)   # flat faces to the front
    stone = [hx("Base", .11, .52, .22, DK, round=.06), hx("Base_2", .30, .44, .18, ST, round=.06), hx("Shaft", 1.55, .33, 2.4, ST), ring("Mid_joint", .78, .81, .6, .30, ST, mode="sub"),
             ring("Mid_joint_2", 2.28, 2.31, .6, .30, ST, mode="sub"), grp("Slot_frames", [almond_ring("f", [0, 1.55, 0], .10, .56, .04, .07, DR)], repeat=rad(6, .29)), grp("Slots", [almond("s", [0, 1.55, 0], .10, .56, .34, DK)], repeat=rad(6, .29), mode="sub"),
             lathe("Capital", [0, 2.80, 0], [[.31, -.20], [.34, -.06], [.57, .16]], DR), hx("Abacus", 3.04, .60, .20, DR, round=.08), hx("Abacus_top", 3.17, .50, .08, ST, round=.1)]
    glass = [hx("Core", 1.55, .21, 1.7, CY)]
    metal = [hx("Collar_low", .48, .385, .14, BZ, round=.15), hx("Collar_high", 2.60, .385, .14, BZ, round=.15), box("Collar_studs", [0, .48, 0], [.09, .09, .05], BZ2, round=.3, repeat=rad(6, .335)), box("Collar_studs_high", [0, 2.60, 0], [.09, .09, .05], BZ2, round=.3, repeat=rad(6, .335))]
    return "Mass: six-sided shaft. Cut: one almond slot repeated round it, opening on a crystal core. Turned capital, bronze collars.", [L("Stone", stone, .9), L("Glass", glass, .1), L("Metal", metal, .35, 1)]

IDS = {f.__name__: f for f in (wall_rune_ashlar, wall_timber_hall, gate_horned_arch, door_round_burrow, window_almond_tracery, tower_mage_crown, roof_crooked_spire, roof_horned_gable, stairs_rooted_steps, bridge_moon_span, column_crystal_vein)}
def write(ids, table):
    where = {t["id"]: ROOT/"fantasy"/t["category"]/t["id"]/"candidates/c01.json" for t in json.load(open(ROOT/"fantasy/types.json"))}
    for i in ids:
        if i in table:
            about, layers = table[i](); json.dump({"about": about, "layers": layers}, open(where[i], "w", newline="\n"), indent=1)
if __name__ == "__main__": write(sys.argv[1:] or IDS, IDS)
