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
        if k < 0: return None
        return [RED, RED, None, WHT, WHT, None, YEL, YEL, None][(k//1) % 9]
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
