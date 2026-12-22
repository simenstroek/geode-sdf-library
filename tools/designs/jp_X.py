"""Japanese set, batch X (board fence, ishigaki, koshi lattice, mushiko window).
python tools/designs/jp_X.py [id ...]  writes the next free candidate."""
import json, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jp_P import face, fans, span, H, TOPY, ZB
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45"
PLASTER, TRIM = "#e6dfcd", "#f0ebdd"


def wall_board_fence():
    BL, BL2, GRAIN, NEW, W, W2 = "#57504a", "#4c4640", "#90867a", "#8d7c66", AGW, "#73512f"
    nail = lambda n, x, y, z: ball(n, [x, y, z], .038, IRON)
    # front boards of three widths (x, width, lower end), back boards cover the gaps
    front = [(-.746, .19, .17), (-.5, .15, .215), (-.245, .21, .18), (.005, .13, .23), (.245, .19, .165), (.49, .15, .205), (.735, .21, .19)]
    boards = [span(f"board{i}", (x-w/2, x+w/2), (y, 1.73), (.0, .04), NEW if i == 4 else BL, round=.08) for i, (x, w, y) in enumerate(front)]
    for i, ((a, wa, _), (b, wb, _)) in enumerate(zip(front, front[1:])):
        boards.append(span(f"under{i}", (a+wa/2-.03, b-wb/2+.03), ((.21, .17, .2, .16, .22, .18)[i], 1.73), (-.025, .005), BL2))
    grain = [box(f"grain{i}", [x, y, .04], [.008, h, .03], GRAIN, mode="seam", blend=.012, rotate=[0, 0, a])
             for i, (x, y, h, a) in enumerate([(-.775, 1.0, .7, .8), (-.215, .75, .9, -.6), (.215, 1.15, .6, .5), (.77, .9, .8, -.7)])]
    post = grp("Posts", [span("post", (.82, .91), (.18, 1.8), (-.095, .075), W),
                         box("notch", [.87, 1.62, .075], [.14, .045, .04], W2, mode="sub"),
                         box("notch_low", [.87, .34, .075], [.14, .045, .04], W2, mode="sub"),
                         cyl("peg", [.865, 1.53, .085], .022, .045, PALE, axis="z"),
                         cyl("peg_low", [.865, .43, .085], .022, .045, PALE, axis="z")], mirror="x")
    frame = [post,
             span("sill", (-.84, .84), (.1, .18), (-.06, .06), W2),
             # rear rails run through the posts and are wedged there
             span("rail", (-.91, .91), (.5, .61), (-.11, -.022), W),
             span("rail_top", (-.91, .91), (1.33, 1.44), (-.11, -.022), W),
             box("brace", [0, .965, -.055], [1.82, .085, .055], W2, rotate=[0, 0, 25.5]),
             box("wedge", [.79, .635, -.125], [.045, .14, .04], PALE, rotate=[0, 0, 10], mirror="x"),
             box("wedge_top", [.79, 1.465, -.125], [.045, .14, .04], PALE, rotate=[0, 0, 10], mirror="x"),
             span("batten", (-.82, .82), (.525, .59), (.035, .07), "#6b625a", round=.15),
             span("batten_top", (-.82, .82), (1.355, 1.42), (.035, .07), "#6b625a", round=.15),
             grp("nails", [nail("n", 0, .557, .072)], repeat=lin(7, 1, 1, .245)),
             grp("nails_top", [nail("n", 0, 1.387, .072)], repeat=lin(7, 1, 1, .245)),
             span("head", (-.91, .91), (1.72, 1.8), (-.08, .065), W2),
             span("arm", (.82, .89), (1.74, 1.82), (-.27, .27), W, mirror="x"),
             span("purlin", (-.91, .91), (1.8, 1.86), (.19, .255), W, mirror="z"),
             span("king", (.83, .89), (1.78, 1.97), (-.04, .04), W, mirror="x")]
    half = [box("upper_boards", [0, .032, .1], [1.8, .045, .22], "#64594e"),
            box("lower_boards", [0, 0, .25], [1.82, .05, .22], "#70604f"),
            box("plank_joint", [0, 0, .25], [.008, .09, .3], "#453e37", mode="seam", blend=.012, repeat=lin(8, 1, 1, .2275)),
            box("cover_batten", [0, .056, .18], [.06, .04, .37], W2, round=.15, repeat=lin(5, 1, 1, .4)),
            box("barge", [.885, .025, .185], [.05, .1, .375], W, mirror="x")]
    roof = [grp("Slopes", [grp("slope", half, at=[0, 1.995, 0], rotate=[24, 0, 0])], mirror="z"),
            span("ridge", (-.89, .89), (2.0, 2.08), (-.07, .07), W2, round=.2),
            cyl("ridge_roll", [0, 2.095, 0], .04, 1.76, "#57504a", axis="x", round=.1),
            span("ridge_end", (.85, .91), (1.98, 2.15), (-.085, .085), W, round=.15, mirror="x")]
    stone = [grp("base", [box("block", [.83, .1, -.005], [.26, .2, .32], "#9a9c94", round=.15),
                          box("bevel", [.83, .2, .155], [.4, .07, .07], "#9a9c94", rotate=[45, 0, 0], mode="sub"),
                          box("bevel_side", [.7, .2, 0], [.07, .07, .5], "#9a9c94", rotate=[0, 0, 45], mode="sub"),
                          box("end", [1.11, .2, 0], [.4, .6, .6], "#9a9c94", mode="sub")], mirror="x"),
             span("curb", (-.72, .72), (0, .105), (-.08, .08), "#7d8079", round=.15),
             box("curb_joint", [0, .05, 0], [.008, .14, .3], "#5f635f", mode="seam", blend=.012, repeat=lin(2, 1, 1, .5))]
    about = ("Itabei bay, 1.82 m. Mass: half posts (notched, pegged) on stone feet, sill, head beam. Charred boards of three widths with uneven ends over back boards, "
             "one replaced, grain seams, nailed battens. Rear: rails wedged through the posts, diagonal brace. Roof: arms and purlins, two courses of thick boards, battens, barges, ridge with end pieces.")
    return about, [L("Wood", boards+grain+frame+roof, .8), L("Stone", stone, .92)]

def wall_ishigaki():
    COLS = ["#9d988c", "#aba596", "#8e8a80", "#a39b8a"]
    DARK, Q, DKST = "#605d56", "#bcb9aa", "#5f635f"
    rng = random.Random(7)
    def rock(n, x, y, w, h, spin, proud, c, sides=0, yaw=0, lean=0):
        tilt = math.degrees(math.atan((face(y)-face(y+.05))/.05)); D = .6
        b = S("polygon" if sides else "cube", n, [x, y, face(y)+proud-D/2*math.cos(math.radians(tilt))], [w, D, h], COLS[c],
              points=sides or 4, rotate=[round(90-tilt+lean, 2), yaw, spin], cone=.2, round=.22)
        if not sides: del b["points"]
        return b
    # courses from the bottom up: (centre y, height, stone widths summing to 4 m, phase). The stone crossing an end is built at both ends.
    courses = [(.55, 1.14, [1.45, 1.2, 1.35], .1), (1.58, .98, [1.05, .9, 1.2, .85], .55), (2.49, .9, [.9, 1.1, .85, 1.15], .05),
               (3.33, .82, [.95, .7, .85, .7, .8], .45), (4.09, .72, [.8, .95, .65, .9, .7], .15)]
    stones, wedges, i = [], [], 0
    for r, (y, h, ws, phase) in enumerate(courses):
        x = -2+phase
        for k, w in enumerate(ws):
            args = (y+rng.uniform(-.05, .05), w*1.08, h*rng.uniform(1.04, 1.13), rng.uniform(-6, 6), rng.uniform(.035, .115), (r+k*3+r//2) % 4)
            tip = dict(sides=7 if (r+k) % 3 == 1 else 0, yaw=rng.uniform(-6, 6), lean=rng.uniform(-4, 4))
            if tip["sides"]: args = (args[0], args[1]*1.07, args[2]*1.07, *args[3:])
            cx = x+w/2
            for xx in [cx]+([cx-4] if cx+args[1]/2 > 2 else [])+([cx+4] if cx-args[1]/2 < -2 else []):
                stones.append(rock(f"rock{i}", xx, *args, **tip)); i += 1
            if r < 4 and (r+k) % 2 == 0:  # a wedge where two stones meet the course above
                wedges.append(rock(f"wedge{len(wedges)}", max(-1.85, min(1.85, x+.02)), y+h/2, .3, .24, rng.uniform(-30, 30), -.01, (r+k) % 4, sides=5))
            x += w
    marks = grp("Mason_mark", [box("mark", [0, 0, 0], [.022, .15, .16], "#6f6b62", rotate=[0, 0, -35])],
                at=[-1.55, .24, face(.24)+.1], mode="sub", repeat=lin(4, 1, 1, .075))
    infill = grp("Boulders", stones+wedges+[marks, span("ground", (-4, 4), (-1, 0), (-4, 4), DARK, mode="sub"),
                                          span("ends", (2, 5), (-1, 6), (-4, 4), DARK, mode="sub", mirror="x")])
    core = grp("Core", [span("mass", (-1.9, 1.9), (0, TOPY), (-ZB, 1.6), DARK), fans("fan", -.19, DARK)[0],
                        # rough-cut ends: broad shallow facets
                        box("facet_low", [1.98, 1.1, -.7], [.22, 1.5, 1.1], DARK, mode="sub", rotate=[38, 0, 6], mirror="x"),
                        box("facet_high", [1.98, 3.1, -.85], [.2, 1.3, .9], DARK, mode="sub", rotate=[-28, 0, -5], mirror="x")])
    # end blocks: the corner stones of each course, seen from the side, alternately long and short
    ends = [span(f"end{r}", (1.72, 2.0), (y-h/2+.03, y+h/2-.03), (face(y)-(1.25 if r % 2 == 0 else .75), 1.6), COLS[(r+1) % 4], round=.16, mirror="x")
            for r, (y, h, _, _) in enumerate(courses)]
    end_blocks = grp("End_blocks", ends+[fans("trim", -.05, DARK)[0]])
    top_o = face(H)+.15
    cap = grp("Capping", [span("slab", (-2, 2), (TOPY+.03, H), (-ZB, top_o), Q, round=.03),
                          box("joint_x", [0, 4.75, 0], [.006, .8, 4], DKST, mode="seam", blend=.035, chamfer=True, repeat=lin(3, 1, 1, 1.05)),
                          box("joint_z", [0, 4.75, -.55], [5, .8, .006], DKST, mode="seam", blend=.035, chamfer=True),
                          box("lip_bevel", [0, TOPY+.03, top_o], [6, .14, .14], Q, rotate=[45, 0, 0], mode="sub")])
    about = ("Ishigaki straight bay, 4 m x 5 m, back at z -1.25, same fan curve and tones as wall_ishigaki_corner. Mass: dark core. Thick domed boulders, big at the foot, "
             "smaller upward, each tilted its own way, touching with narrow dark joints; wedges in the gaps. Stones cut at the ends pair up when tiled; end blocks wrap the edge, "
             "the rest of each end rough-cut. Capping course with joints.")
    return about, [L("Stone", [core, end_blocks, infill, cap], .95)]

def wall_koshi():
    D1, D2, A, P, PAPER = "#4a3022", DKW, AGW, "#c29a68", "#d8cbaa"
    BAMBOO = "#a8a35a"
    wall = [span("post", (1.22, 1.35), (.16, 2.8), (-.175, -.01), D2, round=.1, mirror="x"),
            box("post_joint", [1.285, .6, -.01], [.2, .012, .06], D1, mode="seam", blend=.014, mirror="x"),
            span("post_wedge", (1.265, 1.305), (2.56, 2.64), (-.02, .025), P, mirror="x"),
            span("backing", (-1.26, 1.26), (.16, 2.6), (-.13, -.1), PAPER),
            box("shoji_up", [0, 1.35, -.098], [.025, 1.5, .012], P, repeat=lin(7, 1, 1, .34)),
            box("shoji_across", [0, 1.35, -.098], [2.5, .022, .012], P, repeat=lin(1, 4, 1, 0, .36)),
            # rear: frame and boards
            span("rear_rail", (-1.26, 1.26), (.16, .28), (-.175, -.125), D2),
            span("rear_mid", (-1.26, 1.26), (1.28, 1.4), (-.175, -.125), D2),
            span("rear_boards", (-1.26, 1.26), (.26, 1.3), (-.16, -.12), A),
            span("rear_batten", (-.022, .022), (.28, 1.28), (-.175, -.15), D2, round=.3, repeat=lin(8, 1, 1, .29)),
            # two sliding shutters over the shoji, with ledges and finger pulls
            grp("Shutters", [span("leaf", (.01, 1.22), (1.4, 2.24), (-.158, -.128), A, round=.1),
                             span("ledge", (.01, 1.22), (1.5, 1.57), (-.175, -.15), D2, round=.3),
                             span("ledge_top", (.01, 1.22), (2.08, 2.15), (-.175, -.15), D2, round=.3),
                             box("board_joint", [.6, 1.82, -.158], [.008, .9, .03], D1, mode="seam", blend=.012, repeat=lin(5, 1, 1, .2)),
                             cyl("pull", [.13, 1.82, -.16], .045, .03, D1, axis="z", mode="sub")], mirror="x"),
            span("rear_stud", (-.045, .045), (.16, 2.3), (-.175, -.13), D2, round=.2),
            span("lintel", (-1.35, 1.35), (2.24, 2.48), (-.175, .08), D2, round=.04),
            span("top_panel", (-1.26, 1.26), (2.46, 2.68), (-.15, -.06), P),
            box("vent", [0, 2.57, -.06], [.05, .15, .08], D1, mode="sub", repeat=lin(17, 1, 1, .14)),
            span("head", (-1.35, 1.35), (2.67, 2.8), (-.175, .02), D2),
            cyl("peg", [1.3, 2.36, .08], .032, .05, IRON, axis="z", round=.2, mirror="x")]
    # the projecting lattice bay
    lattice = [span("skirt", (-1.25, 1.25), (.16, .56), (-.04, .03), A),
               box("skirt_joint", [0, .36, .03], [.008, .5, .03], D1, mode="seam", blend=.014, repeat=lin(12, 1, 1, .2)),
               # inuyarai: curved bamboo slats guarding the foot
               grp("Dog_guard", [grp("slat", [S("cylinder", "o", [0, .16, .035], [.68, .032, .27], BAMBOO, axis="x"),
                                              S("cylinder", "i", [0, .16, .035], [.63, .2, .22], BAMBOO, axis="x", mode="sub"),
                                              span("quarter", (-.1, .1), (.16, .6), (.035, .2), BAMBOO, mode="intersect")], repeat=lin(21, 1, 1, .115)),
                                 cyl("tie", [0, .395, .134], .015, 2.4, "#6b5338", axis="x"),
                                 cyl("tie_low", [0, .235, .163], .012, 2.4, "#6b5338", axis="x")]),
               span("sill", (-1.3, 1.3), (.53, .64), (-.04, .175), D1, round=.08),
               span("head_rail", (-1.3, 1.3), (1.98, 2.08), (-.04, .175), D1, round=.08),
               span("end_stile", (1.16, 1.28), (.57, 2.05), (.06, .175), D1, round=.12, mirror="x"),
               cyl("tenon_peg", [1.22, .585, .17], .025, .03, P, axis="z", mirror="x"),
               cyl("tenon_peg_top", [1.22, 2.03, .17], .025, .03, P, axis="z", mirror="x"),
               span("side_bar", (1.2, 1.25), (.6, 2.02), (-.01, .04), D2, mirror="x"),
               span("mid_stile", (-.04, .04), (.6, 2.02), (.07, .165), D1),
               # parent bars reach the head; the two shorter child bars between them leave a light band
               grp("parents", [box("bar", [.595, 1.31, .112], [.085, 1.38, .065], D1, repeat=lin(3, 1, 1, .297))], mirror="x"),
               grp("children", [box("bar", [.595, 1.17, .112], [.028, 1.1, .04], P, repeat=lin(4, 1, 1, .297)),
                                box("bar2", [.694, 1.17, .112], [.028, 1.1, .04], P, repeat=lin(4, 1, 1, .297))], mirror="x"),
               span("rail_low", (-1.25, 1.25), (.84, .885), (.085, .15), D1),
               span("rail_high", (-1.25, 1.25), (1.67, 1.715), (.085, .15), D1),
               ]
    hood = [grp("Hood", [box("deck", [0, 0, .09], [2.7, .035, .2], A),
                         box("strip", [0, .025, .095], [.05, .025, .2], D1, repeat=lin(9, 1, 1, .3)),
                         box("edge", [0, -.01, .19], [2.7, .055, .03], D2)], at=[0, 2.24, -.01], rotate=[24, 0, 0])]
    stone = [span("sill_stone", (-1.35, 1.35), (0, .16), (-.175, .175), "#9a9c94", round=.06),
             box("joint", [0, .1, 0], [.008, .3, .6], "#5f635f", mode="seam", blend=.018, repeat=lin(2, 1, 1, .84))]
    about = ("Degoshi bay 2.7 x 2.8 m. Mass: half posts, big lintel, shoji backing. Projecting lattice box on a plank skirt: sill and head rail, parent bars with two "
             "short child bars between, two through rails, side returns. Board hood under the lintel, vented transom, boarded rear; stone sill.")
    return about, [L("Wood", wall+lattice+hood, .75), L("Stone", stone, .92)]


def wall_mushikomado():
    SH, DEEP = "#cfc7b2", "#b9b19d"
    Y = .93
    def rrect(n, w, h, r, z0, z1, c, **k):
        z, d = (z0+z1)/2, z1-z0
        return grp(n, [box("wide", [0, Y, z], [w, h-2*r, d], c), box("tall", [0, Y, z], [w-2*r, h, d], c),
                       grp("corners", [cyl("corner", [w/2-r, 0, 0], r, d, c, axis="z")], at=[0, Y, z], repeat=lin(1, 2, 1, 0, h-2*r), mirror="x")], **k)
    plaster = [span("wall", (-1.35, 1.35), (.18, 1.66), (-.15, .11), PLASTER),
               rrect("swelling", 2.52, 1.3, .5, .02, .122, PLASTER, blend=.04),
               rrect("moulding_outer", 2.3, 1.14, .42, .05, .148, TRIM),
               rrect("moulding_step", 2.14, .98, .34, .05, .17, SH),
               rrect("hole", 1.9, .74, .23, -.4, .4, DEEP, mode="sub"),
               # heavy plastered bars, set back in the reveal
               grp("bars", [box("bar", [0, Y, -.005], [.128, .8, .14], PLASTER, round=.5)], repeat=lin(8, 1, 1, .218)),
               span("cornice", (-1.35, 1.35), (1.6, 1.68), (-.16, .16), TRIM, round=.2),
               span("sill_ledge", (-1.35, 1.35), (.18, .27), (-.16, .15), TRIM, round=.2)]
    wood = [span("base_beam", (-1.35, 1.35), (0, .19), (-.15, .15), DKW, round=.05),
            grp("Joist_ends", [span("end", (-.06, .06), (.045, .15), (.1, .2), AGW),
                               cyl("carve", [0, .045, .185], .04, .2, DKW, axis="x", mode="sub"),
                               span("white_tip", (-.05, .05), (.075, .14), (.19, .212), TRIM)], repeat=lin(5, 1, 1, .54)),
            span("plate", (-1.35, 1.35), (1.67, 1.8), (-.15, .15), DKW, round=.05),
            grp("Rafter_ends", [span("end", (-.045, .045), (1.68, 1.77), (.05, .23), AGW),
                                cyl("carve", [0, 1.68, .21], .038, .2, DKW, axis="x", mode="sub"),
                                span("white_tip", (-.037, .037), (1.715, 1.762), (.22, .242), TRIM)], repeat=lin(9, 1, 1, .3)),
            # inside: a plank shutter on two runners behind the bars
            span("shutter", (-1.05, 1.05), (.48, 1.38), (-.17, -.145), "#4a3022"),
            box("shutter_joint", [0, Y, -.17], [.008, 1.0, .03], DKW, mode="seam", blend=.012, repeat=lin(9, 1, 1, .22)),
            span("runner", (-1.2, 1.2), (.42, .5), (-.19, -.14), DKW),
            span("runner_top", (-1.2, 1.2), (1.36, 1.44), (-.19, -.14), DKW),
            span("stile", (1.0, 1.08), (.46, 1.4), (-.18, -.14), DKW, mirror="x"),
            span("meeting_stile", (-.05, .05), (.46, 1.4), (-.185, -.14), DKW),
            grp("Ring_pull", [cyl("plate", [0, Y, -.172], .035, .02, IRON, axis="z"),
                              cyl("ring", [0, Y-.06, -.182], .055, .018, IRON, axis="z"),
                              cyl("eye", [0, Y-.06, -.182], .036, .06, IRON, axis="z", mode="sub")], at=[.16, 0, 0], mirror="x"),
            box("rail_wedge", [1.15, .52, -.17], [.11, .05, .035], PALE, rotate=[0, 0, -12], mirror="x"),
            box("rail_wedge_top", [1.15, 1.34, -.17], [.11, .05, .035], PALE, rotate=[0, 0, 12], mirror="x")]
    about = ("Mushiko-mado upper wall 2.7 x 1.8 m. Mass: one plaster slab between a timber base beam and wall plate. Cut: rounded-corner window through a two-step "
             "plaster moulding with a splayed reveal. Repeats: heavy plaster bars, rafter ends, joist ends. Rear: plank shutter on runners.")
    return about, [L("Plaster", plaster, .9), L("Wood", wood, .75)]


TYPES = ["wall_board_fence", "wall_ishigaki", "wall_koshi", "wall_mushikomado"]

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "japanese/architecture/walls" / t / "candidates"
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[t]()
        (d / f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(t, f"c{n:02}")
