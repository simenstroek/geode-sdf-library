"""AR06: Maori house kit; Native American architecture.  python tools/designs/ar06.py [type ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he02 import W, WD, WM, spl, rod, scaled, spiral
from he05 import WL, coil, ridge, boss
from ma02 import S2, head
from he18 import (THA, THD, REED, REEDD, KRED, KCREAM, KBLACK, CARVED, TAG_EYE, tags, small_face, post_v, beam_h, frame, thatch, lashes)

MK, NA = "maori/architecture/", "native_american/architecture/"
TYPES = {"wall_tukutuku": MK+"walls", "wall_reed": MK+"walls", "post_corner_carved": MK+"posts", "door_sliding": MK+"doors",
         "roof_thatch_section": MK+"roofs", "rafter_painted": MK+"roofs", "post_ridge_carved": MK+"posts", "palisade_carved": MK+"fences",
         "platform_lookout": MK+"buildings", "canoe_shelter": MK+"buildings", "ladder_kiva": NA+"stairs", "oven_horno": NA+"buildings",
         "longhouse_bark": NA+"buildings", "wigwam": NA+"buildings", "palisade_log": NA+"fences", "kiva_ring": NA+"buildings"}
WOOD = {"material": "lumber"}; ROPEC = "#b0905c"; RP = {"material": "rope"}
WALL_SOCKETS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}
def both(n, kids): return grp(n, kids, mirror="z")
def clip_x(n, kids, half=1.5): return grp(n, [*kids, box("ends", [0, 2, 0], [2*half, 6, 3], W, mode="intersect")])


# ---------------------------------------------------------------- walls
def cells(pattern, ncol, nrow):
    """Runs of equal colour along each row of a half panel: (col0, col1, row, colour)."""
    out = []
    for j in range(nrow):
        i = 0
        while i < ncol:
            c = pattern(i, j); k = i
            while k+1 < ncol and pattern(k+1, j) == c: k += 1
            if c: out.append((i, k, j, c))
            i = k+1
    return out
def wall_tukutuku():
    Y0, Y1, T = .27, 2.03, .30
    RED, WHT, YEL, BLK = "#a63a2b", "#eadfc2", "#d2a23c", "#241c1a"
    ncol, nrow = 7, 22; PW = 1.06; cw = PW/2/ncol; rh = (Y1-Y0)/nrow
    def diamonds(i, j):           # patikitiki: nested stepped diamonds, i from the panel's middle
        d = i+abs((j % 11)-5)
        return WHT if d in (0, 1) else RED if d == 3 else YEL if d == 5 else WHT if d == 7 else None
    def steps(i, j):              # poutama: stairs rising to the middle
        k = j-(ncol-1-i)*2
        return [RED, RED, None, WHT, WHT, None, YEL, YEL, None][k % 9]
    def panel(n, x, pat):
        half = [box(f"c{m}", [(a+b+1)/2*cw, Y0+(j+.5)*rh, .085], [(b-a+1)*cw-.008, rh-.010, .034], c, round=.12) for m, (a, b, j, c) in enumerate(cells(pat, ncol, nrow))]
        return grp(n, [box("ground", [0, (Y0+Y1)/2, 0], [PW+.04, Y1-Y0+.04, .15], BLK),
                       grp("laths", [box("l", [0, 0, .08], [PW+.1, .016, .03], "#6b5634")], at=[0, (Y0+Y1)/2, 0], repeat=lin(1, nrow-1, 1, 0, rh, 0), mode="sub"),
                       grp("stitch", half, mirror="x")], at=[x, 0, 0])
    reed = [both("Panels", [panel("Panel_l", -.75, diamonds), panel("Panel_r", .75, steps)])]
    fw, fe = small_face("Face", .46, [0, 1.56, .135])
    posts = [post_v("end", -1.5, Y0-.02, Y1+.02, .44, .27, 0, 2), post_v("end2", 1.5, Y0-.02, Y1+.02, .44, .27, 0, 2),
             post_v("mid", 0, Y0-.02, Y1+.02, .46, .27, 0, 1, top=.50), fw]
    rails = [beam_h("Skirting", .135, 1.56, .27, T, 0, [(.34, .60), (.90, 1.18)], mid=.06, line=False),
             beam_h("Plate", 2.165, 1.56, .27, T, 0, [(.34, .60), (.90, 1.18)], mid=.06, line=False)]
    wood = [clip_x("Frame", [both("Front_back", posts+rails)])]
    shell = [both("Eyes", [fe])]
    about = ("Mass: a 3 m timber frame (skirting board, wall plate, a carved upright at the middle and half an upright at each end) holding two tukutuku panels. Cut: sunk carving fields, lath lines across the panels, flat square ends. "
             "Repeats: stitch blocks on a grid, in nested diamonds on one panel and rising steps on the other. Added: double spirals, a face on the middle upright. Both faces alike (mirror z); half uprights meet at a joint as one.")
    tg = tags("wall", ["tukutuku panel wall", "lattice wall", "meeting house wall", "maori wall", "woven wall"], "ground", {"Wood": CARVED, "Reed": {"material": "reed", "finish": ["painted"]}, "Shell": TAG_EYE}, setting=["town"], sockets=WALL_SOCKETS)
    return about, tg, [L("Wood", wood, .62), L("Reed", reed, .85), L("Shell", shell, .25)]

def wall_reed():
    rn = random.Random(11); H = 2.3
    cols = [REED, "#c2a263", "#a9884e", "#bd9c60"]
    bundles = []
    n = 17; st = 2.76/n
    for i in range(n):
        x = -1.38+st*(i+.5)+rn.uniform(-.012, .012); d = st*1.10+rn.uniform(-.012, .016); top = 2.22+rn.uniform(-.02, .0); c = cols[rn.randrange(4)]
        bundles.append(cyl(f"b{i}", [x, (.08+top)/2, rn.uniform(-.012, .012)], d/2, top-.08, c, round=.06, rotate=[0, 0, rn.uniform(-.5, .5)]))
    stalks = grp("stalks", [box("l", [0, 0, 0], [.009, 3, 1], REEDD)], at=[0, 1.15, 0], repeat=lin(48, 1, 1, .0575, 0, 0), mode="seam", blend=.010)
    reed = [clip_x("Reed", [box("core", [0, 1.15, 0], [2.9, 2.14, .08], REEDD), *bundles, stalks])]
    rails, ties = [], []
    for k, y in enumerate((.50, 1.18, 1.86)):
        rails.append(box(f"rail{k}", [0, y, .095], [3.0, .085, .07], "#7a4a2c", round=.2, mirror="z"))
        ties.append(grp(f"ties{k}", [box("a", [0, 0, .133], [.035, .19, .035], ROPEC, round=.45, rotate=[0, 0, 38]), box("b", [0, 0, .137], [.035, .19, .035], ROPEC, round=.45, rotate=[0, 0, -38])],
                       at=[st*.5*(k % 2), y, 0], repeat=lin(8, 1, 1, st*2, 0, 0)))
    wood = [clip_x("Frame", [box("sill", [0, .07, 0], [3.0, .14, .30], W, round=.05), box("plate", [0, 2.23, 0], [3.0, .14, .30], W, round=.05),
                             grp("plate_line", [box("l", [0, 2.23, .15], [3.2, .028, .03], WD, mirror="z")], mode="sub"),
                             box("end_post", [1.44, 1.15, 0], [.12, 2.1, .28], W, round=.05, mirror="x"), *rails])]
    rope = [clip_x("Ties", [both("fb", ties)])]
    about = ("Mass: a sill, a wall plate and two end posts round a wall of upright raupo bundles. Cut: stalk lines down the bundles, flat square ends. Repeats: crossed lashings along three rails. Uneven bundle widths, leans and tones; rails and ties on both faces.")
    tg = tags("wall", ["reed wall", "raupo wall", "thatch wall", "bundled reed wall", "maori wall"], "ground", {"Wood": WOOD, "Reed": {"material": "reed"}, "Rope": RP}, setting=["town"], sockets=WALL_SOCKETS)
    return about, tg, [L("Wood", wood, .65), L("Reed", reed, .92), L("Rope", rope, .9)]


# ---------------------------------------------------------------- posts, door
def post_corner_carved():
    sides, eyes = [], []
    for i in range(4):
        fw, fe = small_face("Face", .42, [0, 1.99, .235])
        rel = post_v("band", 0, .24, 1.93, .40, .09, .195, 2, bold=.105)
        sides.append(grp(f"side{i}", [rel, fw], rotate=[0, 90*i, 0])); eyes.append(grp(f"eyes{i}", [fe], rotate=[0, 90*i, 0]))
    core = [box("core", [0, 1.25, 0], [.42, 2.40, .42], W, round=.02),
            box("foot", [0, .10, 0], [.52, .20, .52], W, round=.06),
            *[box(f"collar{i}", [0, y, 0], [.505, .075, .505], WL, round=.2) for i, y in enumerate((.225, 1.95, 2.385))],
            box("cap", [0, 2.45, 0], [.46, .10, .46], W, round=.25),
            box("cap_line", [0, 2.50, 0], [.6, .05, .035], WD, mode="sub"), box("cap_line2", [0, 2.50, 0], [.035, .05, .6], WD, mode="sub")]
    wood = [grp("Post", core), *sides]
    about = ("Mass: a square post on a foot block with three collars and a cap. Cut: sunk carving fields on all four sides, a cross cut in the cap. Repeats: the carved side four times round. Added: two tiers of double spirals and a face on every side. Turns the same from every side.")
    tg = tags("post", ["corner post", "carved post", "maori post", "carved pillar", "pou"], "ground", {"Wood": CARVED, "Shell": TAG_EYE}, setting=["town"], sockets={"post": {"joins": "wall", "at": [0, 0, 0]}})
    return about, tg, [L("Wood", wood, .62), L("Shell", eyes, .25)]

def door_sliding():
    ow, oh, jw, lh, d = .72, 1.24, .31, .36, .30
    fr, fe = frame("Frame", ow, oh, jw, lh, d-.04, [0, 0, 0], over=.10)
    wood = [fr, box("sill", [0, .045, 0], [1.60, .09, .30], W, round=.1),
            grp("sill_line", [box("l", [0, .09, .11], [1.3, .03, .03], WD, mirror="z")], mode="sub")]
    z = -.035
    rel = S2("leaf_s", -.02, .93, .02, .42, .185, .042, z+.04+.006-.028, hand=1, a0=80, notch=True, mid=[(.19, .77, z+.02, .048), (0, .675, z+.02, .05), (-.19, .58, z+.02, .048)])
    leaf = [box("leaf", [0, oh/2+.04, z], [ow+.05, oh-.02, .08], "#7a4527", round=.03),
            box("field", [0, oh/2+.04, z+.055], [ow-.10, oh-.20, .07], "#5a2f19", mode="sub"), *rel,
            boss("b0", -.20, 1.05, z+.015, .07, .06), boss("b1", .20, .30, z+.015, .07, .06),
            box("pull", [.29, .66, z+.05], [.065, .24, .07], WL, round=.45)]
    about = ("Mass: a carved surround (two jambs, a deep lintel, a threshold) and one solid slab for a leaf, which slides sideways behind it. Cut: sunk carving fields, the track in the sill, the sunk field of the leaf. "
             "Added: spirals on the jambs, a face over the doorway, a great double spiral and pull on the leaf. The cut's edge runs behind the middle of the frame.")
    tg = tags("door", ["sliding door", "carved door", "low door", "maori door", "tatau"], "opening", {"Wood": CARVED, "Shell": TAG_EYE, "Wood_door": CARVED}, setting=["town"],
              parts={"door": {"layers": ["Wood_door"], "joint": "slide", "pivot": [0, 0, z], "axis": [1, 0, 0]}}, cut={"shape": "rect", "at": [0, 0, 0], "size": [ow+jw, oh+lh/2]})
    return about, tg, [L("Wood", wood, .62), L("Shell", [fe], .25), L("Wood_door", leaf, .65)]


# ---------------------------------------------------------------- roof parts
def roof_thatch_section():
    A = 33.0; a = math.radians(A); run = 1.74; th = .30; lz = 3.0
    y = run*math.sin(a)+.07
    roof, top = thatch("Thatch", y, A, run, -lz/2, lz/2, th, 5, ridge=.19)
    poles, ties = lashes("Poles", top, A, run, -lz/2, lz/2, th, [run*.28, run*.58, run*.88], ridge=.19, count=6)
    raft = grp("Rafters", [grp("turned", [box("rafter", [run*.47, -.05, 0], [run*.94, .11, .13], KRED, round=.1, repeat=lin(1, 1, 4, 0, 0, .92))], rotate=[0, 0, -A])], at=[0, y, 0], mirror="x")
    wood = [raft, cyl("ridge_beam", [0, y-.12, 0], .09, lz+.0, W, axis="z", round=.1),
            box("tie_beam", [0, .14, 0], [2*run*math.cos(a)-.22, .10, .12], W, round=.1, repeat=lin(1, 1, 2, 0, 0, 2.76)),
            box("king", [0, (y+.1)/2, 0], [.12, y-.18, .11], W, round=.1, repeat=lin(1, 1, 2, 0, 0, 2.76)), poles]
    turn = lambda k: [grp("turned90", k, rotate=[0, 90, 0])]
    about = ("Mass: two slopes of layered raupo thatch at 33 degrees with a rolled ridge, over painted rafters, a ridge beam and two tie beams. Cut: combed lines and a ragged eave. Repeats: courses, rafters, ridge ties. Added: poles that hold the thatch down. Sits on walls; 3 m long.")
    tg = tags("roof", ["thatched roof", "thatch roof section", "raupo roof", "straw roof", "maori roof"], "roof", {"Wood": WOOD, "Thatch": {"material": "thatch"}, "Rope": RP}, setting=["town"])
    return about, tg, [L("Wood", turn(wood), .65), L("Thatch", turn(roof), .95), L("Rope", turn([ties]), .9)]

def rafter_painted():
    half, rise, bw, d = 1.5, .34, .44, .14
    R = (half*half+rise*rise)/(2*rise); a0 = math.asin(half/R)
    # lowest points are the inner corners at the ends: put them on y = 0
    cy = -(R-bw/2)*math.cos(a0)
    ringz = lambda n, ro, ri, t, c, z=0: grp(n, [cyl("o", [0, cy, z], ro, t, c, axis="z"), cyl("i", [0, cy, z], ri, t+.3, c, axis="z", mode="sub")])
    clip = box("ends", [0, 1, 0], [2*half, 3, 1], W, mode="intersect")
    body = grp("Beam", [ringz("body", R+bw/2, R-bw/2, d, KRED), ringz("groove_t", R+bw/2-.045, R+bw/2-.062, .03, "#4a1c14", d/2) | {"mode": "sub"}, clip])
    f = d/2; m = 6; step = 2*a0/m
    white, black = [], []
    for i in range(m):
        ang = -a0+step*(i+.5); up = i % 2 == 0; q = 1 if up else -1
        hx, hy = .07, q*.02
        pts = coil(hx, hy, .120, .016, 1.25, 90*q+90, -q, .030, .026, f-.016, lead=[(-.21, -q*.185, .022), (-.15, -q*.075, .027), (-.08, q*.055, .030)], per=10)
        end = pts[-1]
        k = [ridge("koru", pts, f-.016, c=KCREAM if up else KBLACK)[0],
             cyl("bulb", [end[0], end[1], f-.012], .048, .036, KCREAM if up else KBLACK, axis="z", round=.3),
             *[cyl(f"dot{j}", [x, y, f-.004], .024, .022, KBLACK if up else KCREAM, axis="z", round=.3) for j, (x, y) in enumerate(((.20, -q*.13), (.14, -q*.155), (.075, -q*.165)))]]
        (white if up else black).append(grp(f"motif{i}", k, at=[R*math.sin(ang), cy+R*math.cos(ang), 0], rotate=[0, 0, -math.degrees(ang)]))
    edges = [ringz(f"edge{j}", ro, ro-.036, .036, KBLACK, f-.008) for j, ro in enumerate((R+bw/2-.004, R-bw/2+.040))]
    paint = grp("Paint", [grp("edges", edges+[clip]), grp("motifs", white+black+[dict(clip)])], mirror="z")
    about = ("Mass: one arched plank, the ends cut square so that it rests on its two lower corners. Cut: a groove under the top edge. Repeats: six kowhaiwhai koru, alternately cream from below and black from above, with rows of dots, between two black edge bands. Both faces painted (mirror z).")
    tg = tags("rafter", ["heke", "painted rafter", "painted beam", "kowhaiwhai", "maori rafter", "roof beam"], "roof", {"Wood": {"material": "lumber", "finish": ["painted"]}}, setting=["town"])
    return about, tg, [L("Wood", [body, paint], .5)]

def post_ridge_carved():
    from he05 import Skin, view
    H = 3.60; Z = -.20
    post = [cyl("shaft", [0, H/2, Z], .21, H, W, round=.03),
            *[cyl(f"collar{i}", [0, y, Z], .245, .09, WL, round=.35) for i, y in enumerate((1.78, 3.22))],
            box("saddle", [0, H+.04, Z], [.20, .34, .7], WD, mode="sub"),
            cyl("lines", [0, 1.90, Z], .5, .035, WD, mode="seam", blend=.022), cyl("lines2", [0, 3.10, Z], .5, .035, WD, mode="seam", blend=.022)]
    carved = post_v("band", 0, 1.86, 3.14, .30, .12, Z+.19, 2, bold=.11)
    B = [ball("torso", [0, .66, 0], [.80, 1.00, .52], W), ball("belly", [0, .47, .08], [.74, .62, .56], W, blend=.05), ball("chest", [.20, .84, .04], [.46, .40, .50], W, blend=.05, mirror="x"),
         spl("arm", [(.36, .96, .0, .14), (.62, .84, .02, .135), (.74, .60, .06, .115), (.62, .42, .16, .10), (.40, .44, .27, .09), (.26, .52, .325, .075)], W, .02, mirror="x"),
         spl("leg", [(.20, .28, .04, .18), (.48, .40, .12, .175), (.68, .34, .16, .15), (.70, .16, .14, .125), (.60, .03, .14, .115)], W, .02, mirror="x"), ball("foot", [.56, .02, .22], [.32, .20, .40], W, blend=.03, mirror="x")]
    fing = [spl(f"finger{i}", [(.27, .55-.055*i, .33, .040), (.17, .56-.065*i, .36, .038), (.09, .53-.055*i, .355, .030)], WL, mirror="x") for i in range(3)]
    toes = [box("toe", [.56, .02, .36], [.035, .22, .16], WD, mode="sub", mirror="x")]
    k = Skin(B, view([0, 0, 0])); ks = Skin(B, view([.50, .84, 0], 30, 8)); kk = Skin(B, view([.62, .32, .14], 24, 4))
    cuts = [ks.cut("shoulder_scroll", spiral(0, 0, .115, .016, 2.1, 200, -1), .017), kk.cut("knee_scroll", spiral(0, 0, .125, .016, 2.1, 160, 1), .017), k.cut("rib", [(0, .84), (.12, .86), (.24, .94)], .017)]
    maro = [box("apron", [0, .13, .25], [.30, .40, .16], WL, round=.15), grp("apron_lines", [box("l", [.055, 0, 0], [.02, .17, .05], WD, rotate=[0, 0, -55], mirror="x")], at=[0, .14, .33], repeat=lin(1, 3, 1, 0, .10, 0), mode="sub")]
    Hd, He = head("Head", 1.0, .021, [0, .98, .06], pitch=.075, tongue=(.25, .36), wide=1.3)
    f = .78; base = .30
    fig = grp("Figure", scaled([grp("Body", B+cuts+toes), *fing, *maro, box("neck", [0, 1.12, -.04], [.56, .46, .30], W, round=.3), Hd], f), at=[0, base, .08])
    eyes = grp("Eyes", scaled([He], f), at=[0, base, .08])
    plinth = [box("plinth", [0, .12, .02], [1.30, .24, .74], W, round=.05),
              grp("notches", [box("n", [0, .12, .39], [.045, .15, .05], WD, rotate=[0, 0, 30])], repeat=lin(9, 1, 1, .135, 0, 0), mode="sub")]
    wood = [grp("Post", post), carved, grp("Plinth", plinth), fig]
    about = ("Mass: a tall round ridge post with a saddle cut for the ridge beam, and at its foot a squatting ancestor on a low block. Cut: saddle, collar lines, notches on the block, scrolls on shoulders and knees, face. Added: two tiers of double spirals above the head, arms folded to three-fingered hands, apron. Figure mirror x.")
    tg = tags("post", ["ridge post", "poutokomanawa", "ancestor post", "carved pillar", "house post", "totara post"], "ground", {"Wood": CARVED, "Shell": TAG_EYE}, setting=["town"], depicts="ancestor")
    return about, tg, [L("Wood", wood, .6), L("Shell", [eyes], .25)]


# ---------------------------------------------------------------- palisade
def palisade_carved():
    rn = random.Random(4); wood, eyes = [], []
    mains = [(-1.36, 1.98), (0.0, 2.12), (1.36, 1.98)]
    for i, (x, h) in enumerate(mains):
        fw, fe = small_face("Face", .46, [x, h-.50, .15])
        wood += [grp(f"main{i}", [cyl("log", [x, h/2, 0], .135, h, W, round=.04), cyl("neck", [x, h-.55, 0], .3, .04, WD, mode="seam", blend=.025),
                                  ball("crown", [x, h+.01, 0], [.30, .30, .30], W), cyl("band", [x, h-.02, 0], .16, .07, WL, round=.3), ball("knot", [x, h+.19, 0], [.14, .14, .14], W)]), fw]
        eyes.append(fe)
    xs = [-1.11, -.89, -.67, -.45, -.23]; xs = xs+[-x for x in xs]
    for i, x in enumerate(xs):
        h = rn.uniform(1.42, 1.70); r = rn.uniform(.062, .078)
        wood.append(grp(f"stake{i}", [cyl("shaft", [0, h/2, 0], r, h, ["#7a4a2c", "#86502e", "#6e4128"][i % 3], round=.1), lathe("point", [0, h+.09, 0], [[r, -.12], [r*.7, .02], [0, .14]], WL)], at=[x, 0, rn.uniform(-.015, .015)], rotate=[0, 0, rn.uniform(-1.6, 1.6)]))
    ties = []
    for k, y in enumerate((.50, 1.12)):
        wood.append(cyl(f"rail{k}", [0, y, -.11], .055, 2.98, "#6e4a2c", axis="x", round=.2))
        for i, x in enumerate(xs):
            if (i+k) % 2 == 0:
                ties.append(grp(f"tie{k}_{i}", [box("a", [0, 0, .075], [.035, .18, .035], ROPEC, round=.45, rotate=[0, 0, 40]), box("b", [0, 0, .08], [.035, .18, .035], ROPEC, round=.45, rotate=[0, 0, -40])], at=[x, y, 0]))
        for x, _ in mains: ties.append(cyl(f"wrap{k}_{x}", [x, y, 0], .152, .11, ROPEC, round=.4))
    wood = [grp("Palisade", wood+[box("ground", [0, -1, 0], [9, 2, 9], W, mode="sub")])]
    rope = [grp("Ties", ties, )]
    about = ("Mass: three thick main posts with carved heads, pointed stakes of uneven height between them, two rails behind. Cut: neck grooves. Added: faces on the posts, rope lashings crossing the stakes and wrapped round the main posts. 3 m long.")
    tg = tags("fence", ["palisade", "carved fence", "pa fence", "stockade", "maori fence"], "ground", {"Wood": CARVED, "Rope": RP, "Shell": TAG_EYE}, setting=["town"])
    return about, tg, [L("Wood", wood, .65), L("Rope", rope, .9), L("Shell", eyes, .25)]


# ---------------------------------------------------------------- lookout, canoe shelter
POLE, POLE2, POLE3 = "#7d5030", "#8f5e38", "#6a4028"
def lash(n, at, r, h=.12, c=ROPEC, **k): return cyl(n, at, r, h, c, round=.45, **k)
def cross(n, at, l=.3, t=.045, c=ROPEC, **k):
    return grp(n, [box("a", [0, 0, 0], [t, l, t], c, round=.45, rotate=[0, 0, 45]), box("b", [0, 0, .008], [t, l, t], c, round=.45, rotate=[0, 0, -45])], at=at, **k)
def platform_lookout():
    rn = random.Random(5); D = 2.95; wood, rope = [], []
    feet = [(sx*1.15, sz*.95) for sx in (1, -1) for sz in (1, -1)]
    for i, (x, z) in enumerate(feet):
        top = (x*.84, 4.05+rn.uniform(-.05, .15), z*.84)
        wood.append(rod(f"pole{i}", [x, -.05, z], top, .11, POLE, round=.2))
        wood.append(ball(f"head{i}", top, [.25, .30, .25], WL))
        u = (D-.14)/top[1]; rope.append(lash(f"deck_lash{i}", [x+(top[0]-x)*u, D-.14, z+(top[2]-z)*u], .155, .20))
    k = lambda y: 1-.16*y/4.1
    for i, z in enumerate((.95, -.95)):
        wood.append(cyl(f"bearer{i}", [0, D-.14, z*k(D)+.07*(1 if z > 0 else -1)], .085, 2.55, POLE3, axis="x", round=.2))
    n = 9; st = 2.34/n
    for i in range(n):
        wood.append(box(f"plank{i}", [-1.17+st*(i+.5), D+rn.uniform(-.012, .012), 0], [st-.018, .11, 2.02+rn.uniform(-.08, .12)], [POLE2, "#9b6c42", "#86552f"][i % 3], round=.14))
    wood.append(box("deck_core", [0, D-.02, 0], [2.25, .05, 1.85], WD))
    y = 3.68; hx, hz = 1.15*k(y), .95*k(y)
    wood += [cyl("rail_back", [0, y, -hz], .055, 2*hx+.3, POLE2, axis="x", round=.3), cyl("rail_side", [hx, y+.05, 0], .055, 2*hz+.3, POLE2, axis="z", round=.3, mirror="x"),
             cyl("rail_front", [(hx+.42)/2+.05, y, hz], .055, hx-.42+.2, POLE2, axis="x", round=.3, mirror="x"),
             cyl("mid_back", [0, 3.34, -(.95*k(3.34))], .042, 2*1.15*k(3.34), POLE3, axis="x"), cyl("mid_side", [1.15*k(3.34), 3.38, 0], .042, 1.9*k(3.34), POLE3, axis="z", mirror="x"),
             cyl("stave_back", [0, 3.33, -hz], .04, .72, POLE3, repeat=lin(3, 1, 1, .48, 0, 0)), cyl("stave_side", [hx, 3.35, 0], .04, .72, POLE3, repeat=lin(1, 1, 3, 0, 0, .42), mirror="x"),
             cyl("gate_post", [.42, 3.33, hz], .055, .80, POLE2, mirror="x")]
    for sx in (1, -1):
        for sz in (1, -1): rope.append(lash(f"rail_lash{sx}{sz}", [sx*hx, y+.02, sz*hz], .15, .18))
    # braces
    def brace(n, a, b): return rod(n, a, b, .05, POLE3, round=.3)
    for sz in (1, -1):
        z = sz*.95
        wood += [brace(f"xa{sz}", [-1.15, .45, z*k(.45)+sz*.06], [1.15*k(2.45), 2.45, z*k(2.45)+sz*.06])]
        if sz < 0: wood += [brace("xb", [1.15, .45, z*k(.45)-.05], [-1.15*k(2.45), 2.45, z*k(2.45)-.05])]
        rope.append(cross(f"xl{sz}", [0, 1.45, z*k(1.45)+sz*.11], .26) if sz < 0 else lash("xl_f", [-1.14, .50, z*k(.5)], .15, .15))
    for sx in (1, -1):
        x = sx*1.15
        wood += [brace(f"sa{sx}", [x*k(.45)+sx*.06, .45, .95*k(.45)], [x*k(2.45)+sx*.06, 2.45, -.95*k(2.45)]), brace(f"sb{sx}", [x*k(.45)+sx*.12, .45, -.95*k(.45)], [x*k(2.45)+sx*.12, 2.45, .95*k(2.45)])]
        rope.append(cyl(f"sl{sx}", [x*k(1.45)+sx*.09, 1.45, 0], .11, .16, ROPEC, axis="x", round=.4))
    # notched log ladder up to the gate
    p, q = np.array([0, .0, 2.05]), np.array([0, D+.45, .88]); ln = float(np.linalg.norm(q-p)); an = math.degrees(math.atan2(p[2]-q[2], q[1]-p[1]))
    lad = grp("Ladder", [cyl("log", [0, ln/2, 0], .17, ln, "#8a5a36", round=.2), grp("notches", [grp("notch", [box("tread", [0, .08, .20], [.6, .22, .26], WM, rotate=[an-30, 0, 0])], repeat=lin(1, 9, 1, 0, .33, 0))], at=[0, ln/2-.2, 0], mode="sub")], at=list(map(float, p)), rotate=[-an, 0, 0])
    fw, fe = small_face("Face", .46, [0, 0, 0])
    wood += [grp("Mark", [fw], at=[1.15*k(3.5), 3.55, .95*k(3.5)+.10])]
    wood = [grp("All", wood+[lad, box("ground", [0, -1, 0], [9, 2, 9], W, mode="sub")])]
    about = ("Mass: four leaning poles carrying a plank deck with a pole rail. Cut: notches in the ladder log. Repeats: planks, rail staves. Added: cross braces, rope lashings, a notched log ladder to a gap in the front rail, a carved face on a corner pole. A lookout above the pa.")
    tg = tags("watchtower", ["lookout platform", "lookout", "guard tower", "lookout tower", "puwhara", "fighting stage"], "ground", {"Wood": {"material": "log"}, "Rope": RP, "Shell": TAG_EYE}, setting=["camp"])
    return about, tg, [L("Wood", wood, .7), L("Rope", rope, .9), L("Shell", [grp("Eyes", [fe], at=[1.15*k(3.5), 3.55, .95*k(3.5)+.10])], .25)]

def canoe_shelter():
    A = 30.0; a = math.radians(A); tn = math.tan(a); wx = 1.45; wy = 2.0; yr = wy+wx*tn; run = (wx+.45)/math.cos(a); th = .30; zb, zf = -3.0, 3.0
    roof, top = thatch("Thatch", yr+.06, A, run, zb, zf, th, 5)
    poles, ties = lashes("Roof_poles", top, A, run, zb, zf, th, [run*.30, run*.60, run*.88], count=8)
    wood, rope = [poles], [ties]
    for i, z in enumerate((-2.6, 0, 2.6)):
        for sx in (1, -1):
            wood.append(cyl(f"post{i}{sx}", [sx*wx, wy/2, z], .12, wy, W, round=.06)); rope.append(lash(f"l{i}{sx}", [sx*wx, wy-.14, z], .155, .15))
        wood += [cyl(f"tie{i}", [0, wy-.02, z], .085, 2*wx+.30, POLE, axis="x", round=.2), cyl(f"king{i}", [0, (wy+yr)/2, z], .075, yr-wy, W, round=.1)]
    wood += [cyl("plate", [wx, wy+.08, 0], .09, 5.8, POLE, axis="z", round=.2, mirror="x"), cyl("ridge_beam", [0, yr-.04, 0], .12, 5.85, W, axis="z", round=.1),
             grp("Rafters", [grp("turned", [box("rafter", [run*.46, -.03, 0], [run*.93, .11, .13], KRED, round=.1, repeat=lin(1, 1, 7, 0, 0, .93))], rotate=[0, 0, -A])], at=[0, yr+.05, 0], mirror="x"),
             cyl("skid", [0, .11, 0], .11, 2*wx+.5, POLE3, axis="x", round=.2, repeat=lin(1, 1, 3, 0, 0, 2.55))]
    rope.append(box("skid_wrap", [wx-.19, .11, 0], [.14, .25, .25], ROPEC, round=.5, mirror="x", repeat=lin(1, 1, 3, 0, 0, 2.55)))
    # carved gable front: a post head on each front post and a figure head on the king post
    hd, he = small_face("Head", .62, [0, yr-.55, 2.66]); af, ae = small_face("Post_face", .44, [wx, 1.25, 2.70])
    wood += [hd, grp("Post_faces", [af], mirror="x")]
    about = ("Mass: a long two-slope thatched roof on six posts, open on all sides. Cut: combed lines and a ragged eave. Repeats: thatch courses, rafters, ridge ties, skid logs. Added: tie beams, king posts, roof poles, lashings, carved faces at the front. Empty: the canoe is a separate piece, set on the skids.")
    tg = tags("boathouse", ["canoe shelter", "canoe shed", "waka shelter", "open shelter", "thatched shelter", "pavilion"], "ground", {"Wood": CARVED, "Thatch": {"material": "thatch"}, "Rope": RP, "Shell": TAG_EYE}, setting=["harbour"])
    return about, tg, [L("Wood", wood, .65), L("Thatch", roof, .95), L("Rope", rope, .9), L("Shell", [he, grp("pe", [ae], mirror="x")], .25)]


# ---------------------------------------------------------------- kiva ladder, oven
AD, AD2, ADR, ADD = "#c0946a", "#b3875c", "#a87e57", "#38281d"
LOG, LOGD, LOGL = "#8a5f3c", "#63432a", "#a67c52"
def ladder_kiva():
    rn = random.Random(9); H = 3.6; wood, rope = [], []
    xat = lambda y: .40-.13*y/H
    for s in (1, -1):
        hh = H if s > 0 else H-.22
        pts = [(s*(xat(y)+rn.uniform(-.015, .015)), y, rn.uniform(-.015, .015), r) for y, r in ((0, .085), (hh*.3, .078), (hh*.62, .072), (hh*.86, .066), (hh, .055))]
        wood += [spl(f"pole{s}", pts, LOG if s > 0 else LOGD)]
        wood += [cyl(f"foot{s}", [s*.40, .06, 0], .09, .12, LOGD, round=.2)]
    ys = [.36+.335*i for i in range(8)]+[3.12]
    for i, y in enumerate(ys):
        x = xat(y); t = rn.uniform(-1.2, 1.2)
        wood.append(cyl(f"rung{i}", [0, y, .055], .047 if i < 8 else .06, 2*x+.24, [LOGL, LOG][i % 2], axis="x", round=.3) if i % 3 else
                    rod(f"rung{i}", [-x-.13, y-.012, .055], [x+.13, y+.012, .055], .048, LOGL, round=.3))
        for s in (1, -1):
            rope += [lash(f"band{i}{s}", [s*x, y+.005, .005], .098, .09), cross(f"x{i}{s}", [s*x, y, .10], .20, .038)]
    about = ("Mass: two tall tapering poles, a little crooked and closer at the top, one longer than the other. Repeats: eight rungs and a top crossbar. Added: a rope band and crossed lashing at every joint. Symmetric enough; stands through a kiva hatch.")
    tg = tags("ladder", ["kiva ladder", "wooden ladder", "pole ladder", "pueblo ladder"], "ground", {"Wood": {"material": "log"}, "Rope": RP}, setting=["town"])
    return about, tg, [L("Wood", wood, .75), L("Rope", rope, .9)]

def arch_shape(n, w, h, z, d, c, **k):
    return grp(n, [box("stem", [0, (h-w/2)/2-.02, 0], [w, h-w/2+.04, d], c), cyl("top", [0, h-w/2, 0], w/2, d, c, axis="z")], at=[0, 0, z], **k)
def oven_horno():
    prof = lambda R, H, y0: [[R*math.cos(math.radians(t)*1.0)**.62 if t < 90 else 0.0, y0+H*math.sin(math.radians(t))] for t in (0, 10, 20, 30, 40, 50, 60, 70, 78, 85, 90)]
    dome = [lathe("dome", [0, 0, 0], prof(.68, 1.22, .14), AD),
            ball("lump1", [-.42, .50, .24], [.50, .62, .48], AD, blend=.14), ball("lump2", [.40, .42, -.30], [.55, .55, .55], AD, blend=.14), ball("lump3", [.18, 1.02, -.20], [.55, .42, .52], AD, blend=.14),
            ball("lump4", [-.34, .80, -.28], [.42, .44, .42], AD, blend=.12), ball("lump5", [.44, .62, .20], [.36, .50, .42], AD, blend=.14)]
    collar = [arch_shape("collar", .66, .72, .58, .34, AD2, blend=0)]
    hole_dir = np.array([.0, .80, -.60]); hp = np.array([0, 1.17, -.31])
    vent = rod("vent_lip", hp-hole_dir*.10, hp+hole_dir*.07, .15, AD2, round=.35)
    plinth = [box("plinth", [0, .08, .06], [1.56, .18, 1.62], ADR, round=.45), box("hearth", [0, .09, .80], [.74, .16, .34], AD2, round=.4)]
    cuts = [lathe("cavity", [0, 0, 0], prof(.50, .94, .17), ADD, mode="sub"), arch_shape("mouth", .42, .52, .50, .60, ADD, mode="sub"),
            rod("vent", hp-hole_dir*.42, hp+hole_dir*.30, .082, ADD, round=0, mode="sub")]
    cuts[1]["at"] = [0, .195, .50]
    soot = []
    body = grp("Oven", plinth+dome+collar+[vent]+cuts+[box("ground", [0, -1, 0], [5, 2, 5], AD, mode="sub")])
    cracks = grp("courses", [box("l", [0, 0, 0], [3, .012, 3], ADR, rotate=[3, 0, 2])], at=[0, .66, 0], mode="seam", blend=.012)
    door = grp("Slab", [arch_shape("slab", .46, .60, 0, .09, "#9a7a5c"), box("handle", [0, .34, .06], [.20, .07, .06], "#86684e", round=.4)], at=[.56, .16, .78], rotate=[-13, 22, 0])
    about = ("Mass: a beehive of adobe on a low round-edged plinth, lumpy with repeated plastering. Cut: hollow inside, an arched mouth, a slanting soot hole at the back. Added: a raised collar round the mouth, a lip round the vent, a hearth ledge, the stone door slab leaning by the mouth. Empty: fire and smoke sockets.")
    tg = tags("oven", ["horno", "beehive oven", "adobe oven", "clay oven", "bread oven", "outdoor oven"], "ground", {"Adobe": {"material": "adobe", "hollow": True}, "Stone": {"material": "sandstone"}}, setting=["town", "kitchen"],
              sockets={"fire": {"for": "fire", "at": [0, .19, 0], "size": .40}, "smoke": {"for": "smoke", "at": [round(float(v), 3) for v in hp+hole_dir*.09], "dir": [0, .8, -.6], "size": .16}})
    return about, tg, [L("Adobe", [body], .95), L("Stone", [door], .85)]


# ---------------------------------------------------------------- longhouse
BK1, BK2, BK3 = "#8a6a4c", "#77583e", "#9b7a58"
def longhouse_bark():
    rn = random.Random(13); W2, WH, TOP = 1.65, 1.45, 3.0; Lz = 6.8
    def solid(n, dx, z, lz, c, y0=0.0):
        return grp(n, [box("wall", [0, (y0+WH)/2, z], [2*(W2+dx), WH-y0, lz], c), S("cylinder", "arch", [0, WH, z], [2*(W2+dx), lz, 2*(TOP-WH+dx)], c, axis="z")])
    m = 6; st = Lz/m; sheets = []
    for i in range(m):
        z = -Lz/2+st*(i+.5); dx = rn.uniform(-.015, .035) if i % 2 else rn.uniform(.03, .065)
        sheets.append(solid(f"sheet{i}", dx, z, st+.02, [BK1, BK2, BK3, BK1, BK3, BK2][i]))
    inner = solid("inner", -.14, 0, Lz-.26, ADD, .0); inner["mode"] = "sub"
    def seam_at(n, deg, off):
        t = math.radians(deg); p = [W2*math.cos(t), WH+(TOP-WH)*math.sin(t), off]
        return box(n, p, [.5, .022, st*.96], "#4f3826", rotate=[0, 0, deg], repeat=lin(1, 1, 1, 0, 0, 0))
    seams = [grp(f"seam{j}", [box("l", [0, 0, 0], [.6, .03, st-.1], "#4f3826", rotate=[0, 0, deg])], at=[W2*math.cos(math.radians(deg)), WH+(TOP-WH)*math.sin(math.radians(deg)), (.5*st if j % 2 else 0)*0], repeat=lin(1, 1, 3, 0, 0, 2*st), mirror="x", mode="seam", blend=.035)
             for j, deg in enumerate((28, 62))]
    seams += [box("wall_seam", [W2, .80, 0], [.5, .03, Lz+.4], "#4f3826", mirror="x", mode="seam", blend=.035),
              grp("end_lines", [box("l", [0, 0, 0], [.024, 7, .4], "#4f3826")], at=[0, 1, Lz/2], repeat=lin(5, 1, 1, .66, 0, 0), mode="seam", blend=.03),
              grp("end_lines_b", [box("l", [0, 0, 0], [.024, 7, .4], "#4f3826")], at=[0, 1, -Lz/2], repeat=lin(5, 1, 1, .66, 0, 0), mode="seam", blend=.03),
              box("end_rail", [0, WH, 0], [3.6, .03, Lz+.3], "#4f3826", mode="seam", blend=.035)]
    holes = [box("smoke_hole", [0, TOP, z], [.55, .8, .62], ADD, round=.15, mode="sub") for z in (-1.55, 1.55)]
    door = arch_shape("door", .98, 1.82, Lz/2, .6, ADD, mode="sub")
    bark = [grp("Shell_", sheets+[inner]+seams+holes+[door, box("ground", [0, -1, 0], [8, 2, 10], BK1, mode="sub")])]
    collars = [grp(f"collar{i}", [box("side", [.33, TOP+.01, z], [.11, .16, .80], BK2, round=.2, mirror="x"), box("end", [0, TOP+.03, z+.37], [.72, .15, .09], BK2, round=.2),
                                  box("flap", [0, TOP+.24, z-.42], [.76, .46, .07], BK3, round=.2, rotate=[-24, 0, 0])]) for i, z in enumerate((-1.55, 1.55))]
    bark += collars
    # outer poles: hoops and runners, lashed
    zs = [-3.34, -2.27, -.75, .75, 2.27, 3.34]; wood, rope = [], []
    hoop_pts = [(W2+.09, 0.0), (W2+.09, WH*.5), (W2+.09, WH)]+[((W2+.09)*math.cos(math.radians(t)), WH+(TOP-WH+.09)*math.sin(math.radians(t))) for t in (18, 36, 54, 72, 90)]
    for i, z in enumerate(zs):
        wood.append(spl(f"hoop{i}", [(x, y, z, .055) for x, y in hoop_pts]+[(-x, y, z, .055) for x, y in hoop_pts[::-1][1:]], LOGL))
    for j, deg in enumerate((0, 42, 74)):
        t = math.radians(deg); x, y = (W2+.14)*math.cos(t), WH+(TOP-WH+.14)*math.sin(t)
        wood.append(cyl(f"runner{j}", [x, y, 0], .05, Lz+.12, LOG, axis="z", round=.3, mirror="x"))
        rope.append(ball(f"knot{j}", [x-.015, y-.012, zs[0]], [.17, .17, .13], ROPEC, mirror="x"))
        rope += [ball(f"knot{j}_{i}", [x-.015, y-.012, z], [.17, .17, .13], ROPEC, mirror="x") for i, z in enumerate(zs[1:])]
    # door frame and hide flap rolled above
    wood += [cyl("jamb", [.55, .80, Lz/2+.06], .075, 1.60, LOG, mirror="x", round=.2), cyl("lintel", [0, 1.90, Lz/2+.08], .08, 1.45, LOG, axis="x", round=.2),
             cyl("end_beam", [0, WH+.55, Lz/2+.05], .06, 2.8, LOGD, axis="x", round=.3, repeat=lin(1, 1, 1, 0, 0, 0))]
    hide = [cyl("roll", [0, 1.79, Lz/2+.16], .11, 1.12, "#c9a876", axis="x", round=.45), box("tail", [.30, 1.50, Lz/2+.13], [.42, .62, .08], "#bd9a68", round=.3, rotate=[0, 0, 5])]
    rope += [cyl("tie", [0, 1.83, Lz/2+.15], .135, .07, ROPEC, axis="x", round=.4, repeat=lin(2, 1, 1, .62, 0, 0))]
    about = ("Mass: a long barrel-roofed house of elm bark sheets on a pole frame. Cut: hollow inside, an arched door in the front end, two smoke holes in the ridge, joints between sheets. Repeats: sheets of uneven thickness and tone, outer pole hoops and runners, lashings. Added: bark collars and lifted flaps at the smoke holes, door posts, rolled hide door.")
    tg = tags("longhouse", ["bark longhouse", "long house", "iroquois house", "haudenosaunee longhouse", "bark house", "lodge"], "ground", {"Bark": {"material": "bark", "hollow": True}, "Wood": {"material": "log"}, "Rope": RP, "Hide": {"material": "leather"}}, setting=["town", "forest"],
              sockets={"smoke_1": {"for": "smoke", "at": [0, 3.06, -1.55], "size": .45}, "smoke_2": {"for": "smoke", "at": [0, 3.06, 1.55], "size": .45}})
    return about, tg, [L("Bark", bark, .92), L("Wood", wood, .75), L("Rope", rope, .9), L("Hide", hide, .85)]


# ---------------------------------------------------------------- wigwam
def wigwam():
    R0, H = 2.0, 2.45; rn = random.Random(21)
    rr = lambda y: R0*max(0.0, 1-(max(0.0, y)/H)**2.3)**.55
    def shell(n, y0, y1, off0, off1, c, inset=0):
        ys = [y0+(y1-y0)*i/7 for i in range(8)]
        prof = [[max(0.0, rr(y)+off0+(off1-off0)*(y-y0)/(y1-y0)-inset), y] for y in ys]
        return lathe(n, [0, 0, 0], prof, c)
    BIR, BIR2, BIR3, MARK = "#d9c9a3", "#c9b186", "#b8925f", "#5a4330"
    courses = [(0.0, .72, BIR2), (.62, 1.30, BIR), (1.20, 1.82, BIR2), (1.72, H-.02, BIR)]
    bark = []
    for i, (y0, y1, c) in enumerate(courses):
        k = [shell("sheet", y0, y1, .075, .0, c)]
        if y1 > H-.1: k = [lathe("sheet", [0, 0, 0], [[rr(y1a)+.05, y1a] for y1a in (1.72, 1.95, 2.12, 2.27, 2.37)]+[[.30, 2.45], [0.0, 2.47]], c)]
        n = (9, 8, 7, 5)[i]; rmid = rr((y0+min(y1, 2.2))/2)
        k.append(grp("joints", [box("l", [0, 0, 0], [.028, y1-y0, .7], MARK)], at=[0, (y0+y1)/2, 0], rotate=[0, 17*i+9, 0], repeat=rad(n, rmid, "y"), mode="seam", blend=.03))
        bark.append(grp(f"course{i}", k))
    marks = []
    for j, (y, n, ln) in enumerate(((.24, 17, .17), (.46, 13, .11), (.86, 15, .15), (1.05, 11, .20), (1.44, 13, .12), (1.62, 9, .17), (1.96, 8, .12))):
        y0, y1, _ = [c for c in courses if c[0] <= y < c[1]][-1]
        r = rr(y)+.075*(1-(y-y0)/(y1-y0))
        marks.append(grp(f"marks{j}", [box("m", [0, 0, 0], [ln, .042, .06], MARK, round=.4)], at=[0, y, 0], rotate=[0, 23*j+4, 0], repeat=rad(n, r-.022, "y")))
    inner = shell("inner", -.1, 2.25, -.10, -.10, ADD); inner["mode"] = "sub"
    door = arch_shape("door", .96, 1.45, 1.9, 1.3, ADD, mode="sub")
    vent = cyl("smoke_hole", [0, 2.45, 0], .19, .7, ADD, mode="sub")
    body = [grp("Dome", bark+marks+[inner, door, vent, box("ground", [0, -1, 0], [8, 2, 8], BIR, mode="sub")])]
    body.append(grp("collar", [cyl("o", [0, 2.45, 0], .30, .12, BIR3, round=.3), cyl("i", [0, 2.45, 0], .19, .5, ADD, mode="sub")]))
    # saplings tied over the bark
    wood, rope = [], []
    for i, az in enumerate((28, 68, 112, 152)):
        t = math.radians(az); ux, uz = math.cos(t), math.sin(t)
        ys = [0.0, .5, 1.0, 1.5, 1.9, 2.2, 2.40]
        side = [(rr(y)+(.10 if y < 2.3 else .06), y) for y in ys]
        pts = [(r*ux, y, r*uz, .042) for r, y in side]+[(0, 2.56+.012*i, 0, .040)]+[(-r*ux, y, -r*uz, .042) for r, y in side[::-1]]
        wood.append(spl(f"sapling{i}", pts, LOGL if i % 2 else LOG))
    for j, y in enumerate((.66, 1.26)):
        wood.append(grp(f"hoop{j}", [cyl("o", [0, y, 0], rr(y)+.13, .065, LOGD, round=.3), cyl("i", [0, y, 0], rr(y)+.05, .3, LOGD, mode="sub"), arch_shape("gap", 1.0, 1.50, 1.9, 1.4, LOGD, mode="sub")]))
        for i, az in enumerate((28, 68, 112, 152, 208, 248, 292, 332)):
            t = math.radians(az); r = rr(y)+.11
            rope.append(ball(f"knot{j}_{i}", [r*math.cos(t), y, r*math.sin(t)], .14, ROPEC))
    zf = rr(.7)+.02
    wood.append(spl("door_arch", [(-.56, 0, rr(0)-.12, .065), (-.57, .6, rr(.6)+.03, .065), (-.47, 1.22, rr(1.2)+.08, .065), (0, 1.55, rr(1.55)+.09, .065), (.47, 1.22, rr(1.2)+.08, .065), (.57, .6, rr(.6)+.03, .065), (.56, 0, rr(0)-.12, .065)], LOG))
    # mat door: woven slats hanging from a rod, drawn a little aside
    mz = rr(.55)-.12
    mat = [grp("Mat", [box("mat", [-.09, .74, 0], [.74, 1.30, .08], "#b8965a", round=.12),
                       grp("weave", [box("l", [0, 0, .04], [1, .022, .03], "#7d6136")], at=[0, .74, 0], repeat=lin(1, 9, 1, 0, .135, 0), mode="sub"),
                       box("stripe", [-.09, 1.02, .035], [.73, .10, .03], "#8a3a28"), box("stripe2", [-.09, .46, .035], [.73, .10, .03], "#8a3a28")], at=[0, 0, mz]),
           cyl("rod", [0, 1.36, mz], .045, 1.12, LOGD, axis="x", round=.3)]
    about = ("Mass: a dome of birch bark over bent saplings. Cut: hollow inside, an arched doorway, a smoke hole, joints between sheets. Repeats: four overlapping courses of bark, dark lenticel dashes, lashing knots. Added: saplings and two hoops tied over the bark, a bent door frame, a woven mat hung in the doorway.")
    tg = tags("wigwam", ["birchbark wigwam", "wickiup", "bark lodge", "dome hut", "wetu"], "ground", {"Bark": {"material": "birchbark", "hollow": True}, "Wood": {"material": "log"}, "Rope": RP, "Reed": {"material": "reed"}}, setting=["camp", "forest"],
              sockets={"smoke": {"for": "smoke", "at": [0, 2.52, 0], "size": .36}})
    return about, tg, [L("Bark", body, .85), L("Wood", wood, .75), L("Rope", rope, .9), L("Reed", mat, .9)]


# ---------------------------------------------------------------- palisade, kiva
def palisade_log():
    rn = random.Random(17); wood, tips, rope = [], [], []
    n = 11; st = 3.0/n
    for i in range(n):
        x = -1.5+st*(i+.5); r = st*.52+rn.uniform(-.006, .006); h = rn.uniform(2.35, 2.72); c = ["#77543a", "#83603f", "#6b4a33"][rn.randrange(3)]
        wood.append(grp(f"stake{i}", [cyl("log", [0, h/2, 0], r, h, c, round=.04), lathe("point", [0, h, 0], [[r, -.01], [r*.82, .10], [r*.40, .25], [.012, .36]], "#b98d5a"),
                                      grp("bark", [box("l", [0, 0, 0], [.014, h, 1], LOGD)], at=[rn.uniform(-.04, .04), h/2, 0], mode="seam", blend=.016),
                                      ball("knot", [rn.uniform(-.05, .05), rn.uniform(.4, 2.0), r*.9], [.08, .11, .07], c)], at=[x, 0, rn.uniform(-.02, .02)], rotate=[0, 0, rn.uniform(-.5, .5)]))
    for k, y in enumerate((.62, 1.86)):
        wood.append(cyl(f"rail{k}", [0, y, .20], .075, 3.0, LOGL, axis="x", round=.15))
        for i in range(k % 2, n, 2):
            x = -1.5+st*(i+.5)
            rope.append(cross(f"tie{k}_{i}", [x, y, .275], .27, .045))
            rope.append(box(f"wrap{k}_{i}", [x, y, .19], [.07, .19, .19], ROPEC, round=.5))
    wood = [grp("All", wood+[box("ends", [0, 2, 0], [3.0, 6, 2], LOG, mode="intersect")])]
    about = ("Mass: eleven thick logs side by side, their tops cut to points at uneven heights. Cut: bark splits, flat ends of the 3 m run. Added: two split rails lashed across the front with crossed rope, a few knots.")
    tg = tags("fence", ["palisade", "log palisade", "stockade", "log wall", "wooden wall", "sharpened stakes"], "ground", {"Wood": {"material": "log"}, "Rope": RP}, setting=["camp"])
    return about, tg, [L("Wood", wood, .8), L("Rope", rope, .9)]

SS = ["#c49a6c", "#b98c60", "#cca577", "#ad8258"]; SSD = "#6b4c34"
def kiva_ring():
    rn = random.Random(31); RO, RI = 2.95, 2.45; F = .14; CH = .135; NC = 10; top = F+NC*CH
    def tube(n, ro, ri, y0, y1, c, **k): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.2, c, mode="sub")], **k)
    courses = []
    for i in range(NC):
        y0 = F+i*CH if i else 0; y1 = F+(i+1)*CH; d = rn.uniform(-.018, .018)
        n = (34, 29, 37, 31)[i % 4]
        courses.append(grp(f"course{i}", [tube("ring", RO+d, RI-d*.6, y0, y1-.020, SS[(i*3) % 4]), tube("mortar", RO-.06, RI+.05, y1-.04, y1+.01, SSD),
                                          grp("heads", [box("h", [0, 0, 0], [.028, CH-.02, .9], SSD)], at=[0, (y0+y1)/2+.005, 0], rotate=[0, 7.3*i, 0], repeat=rad(n, (RO+RI)/2, "y"), mode="sub")]))
    stones = []
    n = 30
    for i in range(n):
        a = 360*i/n+rn.uniform(-1.5, 1.5); t = math.radians(a); r = (RO+RI)/2+rn.uniform(-.02, .02)
        stones.append(box(f"cope{i}", [r*math.sin(t), top+rn.uniform(.015, .045), r*math.cos(t)], [2*math.pi*r/n-.025+rn.uniform(-.03, .02), rn.uniform(.11, .17), .56+rn.uniform(-.04, .07)], SS[rn.randrange(4)], round=.22, rotate=[0, a+rn.uniform(-3, 3), 0]))
    niches = []
    for i, a in enumerate((35, 125, 232, 318)):
        t = math.radians(a); niches.append(box(f"niche{i}", [RI*math.sin(t), .92, RI*math.cos(t)], [.34, .30, .36], ADD, rotate=[0, a, 0], mode="sub"))
    vent = box("vent", [0, F+.18, RI], [.44, .40, .5], ADD, mode="sub")
    wall = grp("Wall", courses+niches+[vent])
    # bench, pilasters, floor
    bench = [tube("bench", RI+.04, RI-.40, F-.04, F+.42, "#b58660"), tube("bench_cap", RI+.04, RI-.45, F+.40, F+.50, "#c99d72")]
    bench.append(box("gap", [0, F+.3, RI-.2], [.66, .9, .8], "#b58660", mode="sub"))
    pil = []
    for i in range(6):
        a = 30+60*i; t = math.radians(a); r = RI-.17
        pil.append(grp(f"pilaster{i}", [box("shaft", [0, F+.82, 0], [.52, .74, .44], "#b98c60", round=.08), box("cap", [0, F+1.21, 0], [.58, .09, .50], "#cca577", round=.2),
                                          grp("j", [box("l", [0, 0, 0], [.7, .02, .7], SSD)], at=[0, F+.73, 0], repeat=lin(1, 4, 1, 0, .135, 0), mode="seam", blend=.016)], at=[r*math.sin(t), 0, r*math.cos(t)], rotate=[0, a, 0]))
    floor = [cyl("floor", [0, F/2, 0], RI+.05, F, "#a9764f")]
    pit = [tube("pit_rim", .46, .30, F-.02, F+.13, "#a87c56", at=[0, 0, .45]), cyl("ash", [0, F+.005, .45], .31, .04, "#4a4038"),
           box("deflector", [0, F+.25, 1.20], [.82, .54, .13], "#c49a6c", round=.12), cyl("sipapu_rim", [0, F+.01, -.85], .17, .05, "#8a6648", round=.3), cyl("sipapu", [0, F+.03, -.85], .085, .09, ADD, mode="sub")]
    for i in range(9):
        t = math.radians(40*i+10); pit.append(box(f"pit_stone{i}", [.39*math.sin(t), F+.11, .45+.39*math.cos(t)], [.22, .10, .14], SS[(i+1) % 4], round=.3, rotate=[0, 40*i+10, 0]))
    foot, head_ = np.array([.55, F, -.55]), np.array([1.55, top+1.25, -2.40])
    u = (head_-foot)/np.linalg.norm(head_-foot); side = np.cross(u, [0, 1, 0]); side /= np.linalg.norm(side)
    lad = [rod(f"rail{s}", foot+side*.27*s-u*.02, head_+side*.22*s+u*(.12 if s > 0 else -.1), .065, LOG, round=.4) for s in (1, -1)]
    Ln = float(np.linalg.norm(head_-foot))
    for i in range(int(Ln/.34)):
        c = foot+u*(.34*(i+1)); lad.append(rod(f"rung{i}", c-side*.36, c+side*.36, .045, LOGL, round=.4))
    about = ("Mass: a ring wall of thin sandstone courses round a sunk-looking room, open to the sky. Cut: mortar beds and staggered head joints, wall niches, the air vent. Repeats: courses, coping stones, six pilasters. Added: bench, floor, fire pit with its stones and ash, deflector slab, sipapu hole, a pole ladder out over the rim. Empty: fire socket.")
    tg = tags("kiva", ["round stone kiva", "pueblo ceremonial room", "ring wall", "stone ruin", "round room", "ruins"], "ground", {"Stone": {"material": "sandstone"}, "Adobe": {"material": "adobe"}, "Wood": {"material": "log"}}, setting=["ruins", "town"],
              sockets={"fire": {"for": "fire", "at": [0, F+.03, .45], "size": .50}})
    return about, tg, [L("Stone", [wall, *stones, *pil, box("deflector_slab", [0, F+.25, 1.20], [.82, .54, .13], "#c49a6c", round=.12)], .9), L("Adobe", bench+floor+[p for p in pit if p["name"] != "deflector"], .95), L("Wood", lad, .75)]


# ---------------------------------------------------------------- run
def write(types, table, funcs):
    TMP = ROOT / "_scratch/ar06"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in types:
        d = ROOT / table[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = funcs[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
        json.dump(nums, open(memo, "w"))

if __name__ == "__main__":
    write([t for t in (sys.argv[1:] or TYPES) if t in globals()], TYPES, globals())
