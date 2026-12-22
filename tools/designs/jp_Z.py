"""Japanese set, batch Z (tsubo, rice bales, komodaru, usu).  python tools/designs/jp_Z.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2] / "japanese" / "props"


def cuts(n, shapes, **k): return grp(n, shapes, mode="sub", **k)


def pot_tsubo():
    CLAY, CLAY2, ASH, ASH2, WD, WD2, CORD = "#8a4f33", "#6b3a27", "#9aa070", "#838c58", "#9a7040", "#6e4c2a", "#c8a866"
    prof = [[.135, 0], [.16, .035], [.22, .13], [.265, .26], [.272, .34], [.245, .41], [.175, .46], [.122, .48], [.115, .51]]
    at = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    wave = [box(f"w{i}{j}", [x, y, 0], [.046, .005, .034], CLAY2, rotate=[0, 0, a]) for i, (x, a) in enumerate(((-.019, 30), (.019, -30))) for j, y in enumerate((0, .022))]
    body = [lathe("body", [0, 0, 0], prof, CLAY),
            ring("foot_ring", 0, .027, .158, .12, CLAY, round=.4),
            ring("lip", .495, .535, .15, .09, CLAY, round=.5),
            cyl("foot_cut", [0, 0, 0], .085, .03, CLAY2, mode="sub"),
            cyl("throwing", [0, .085, 0], .4, .004, CLAY2, mode="seam", blend=.007, repeat=lin(1, 3, 1, 0, .027)),
            cuts("wave_band", [grp("wave", wave, repeat=rad(20, .243))], at=[0, .166, 0]),
            grp("Lugs", [grp("lug", [cyl("loop", [0, .433, .232], .030, .044, CLAY2, axis="x", round=.6),
                                     cyl("eye", [0, .437, .241], .013, .2, "#3f241a", axis="x", mode="sub")], rotate=[0, 45, 0])], mirror="xz")]
    skin = [[r + .009, y] for r, y in prof[2:8]]
    runs = [(8, .056, .235), (-33, .074, .325), (60, .036, .285), (140, .048, .215), (210, .066, .30), (300, .04, .25)]
    edge = [box("above", [0, .50, 0], [.8, .22, .8], ASH)]
    beads = []
    for i, (a, w, y) in enumerate(runs):
        sn, cs, yb = math.sin(math.radians(a)), math.cos(math.radians(a)), y + w * .45
        edge.append(box(f"run{i}", [.25 * sn, (y + .42) / 2, .25 * cs], [w, .42 - y, .18], ASH, round=1, rotate=[0, a, 0]))
        beads.append(ball(f"bead{i}", [(at(yb) + .006) * sn, yb, (at(yb) + .006) * cs], [w * 1.12, w * .9, .03], ASH, rotate=[0, a, 0]))
    for i, (a, w, y) in enumerate(((-9, .12, .375), (33, .08, .36), (105, .14, .385), (255, .12, .365))):
        edge.append(box(f"sag{i}", [.25 * math.sin(math.radians(a)), .41, .25 * math.cos(math.radians(a))], [w, 2 * (.41 - y), .18], ASH, round=1, rotate=[0, a, 0]))
    glaze = [grp("Glaze", [lathe("skin", [0, 0, 0], skin, ASH), grp("edge", edge, mode="intersect")]), *beads]
    wood = [cyl("lid", [0, .553, 0], .172, .038, WD, round=.2),
            cuts("boards", [box("joint", [0, .575, 0], [.006, .02, .5], WD2, repeat=lin(3, 1, 1, .09))])]
    def cord_(n, a, b, r=.0075): return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": CORD, "round": 1, "blend": 0}
    def strap(n, turn):
        side = grp("side", [cord_("edge", [.175, .575, 0], [.175, .538, 0]), cord_("drop", [.175, .538, 0], [.134, .486, 0])], mirror="x")
        return grp(n, [cord_("over", [-.175, .575, 0], [.175, .575, 0]), side], rotate=[0, turn, 0])
    bow = grp("Bow", [grp("loops", [ring("loop", .576, .59, .03, .017, CORD, round=.5)], at=[.034, 0, 0], mirror="x"),
                      ball("knot", [0, .584, 0], [.03, .022, .032], "#a8884c"),
                      grp("tails", [cord_("tail", [.008, .581, .01], [.04, .578, .075])], mirror="x")], rotate=[0, 45, 0])
    cord = [strap("strap_a", 0), strap("strap_b", 90), ring("neck_cord", .474, .496, .146, .10, CORD, round=1), bow]
    about = ("Shigaraki-style tsubo, 0.6 m. Mass: turned body with heavy shoulder, rolled lip and foot ring. Cut: foot hollow, three throwing lines, combed wave band, lug eyes, board joints. "
             "Added: ash glaze skin with an irregular edge running down in beaded drips; four small pierced lugs; wooden lid tied by two thin crossed cords to a neck cord, flat bow.")
    return about, [L("Terracotta", body, .55), L("Wood", wood, .7), L("Accent", glaze + cord, .35)]


def rice_bales():
    STRAW, STRAW2, END, ROPE, ROPE2, W, W2 = "#d9bf7a", "#a98b4c", "#cdb06a", "#8a6638", "#5e4426", "#7a5636", "#5b3b28"
    FLAT = .345

    def bale(n, at, straw, **k):
        half = [[.350, 0], [.374, .09], [.374, .17], [.336, .29], [.362, .37], [.340, .44], [.292, .498], [.19, .545], [.075, .562], [0, .564]]
        prof = [[r, -y] for r, y in half[:0:-1]] + half
        def band(nm, z, r):
            return grp(nm, [ring_z("hoop", z, .046, r + .018, r - .04, ROPE),
                            cuts("twist", [grp("t", [box("cut", [0, 0, z], [.009, .09, .085], ROPE2, rotate=[0, 40, 0])])], repeat=rad(36, r + .018, "z"))])
        def straw_(nm, a, b): return {"name": nm, "brush": "cylinder", "from": a, "to": b, "radius": .007, "color": STRAW, "round": 1, "blend": 0}
        kids = [grp("shell", [lathe("belly", [0, 0, 0], prof, straw)], rotate=[90, 0, 0]),
                grp("straw_lines", [box("line", [0, 0, 0], [.004, .13, .93], STRAW2)], mode="seam", blend=.007, repeat=rad(30, .355, "z")),
                grp("gathered", [box("cut", [0, 0, .54], [.008, .2, .09], STRAW2)], mode="sub", mirror="z", repeat=rad(26, .175, "z")),
                grp("Twist_knot", [ball("core", [0, 0, .562], [.085, .085, .055], ROPE),
                                   grp("petals", [ball("petal", [0, 0, .558], [.032, .09, .04], END, rotate=[0, 0, 48])], repeat=rad(7, .052, "z"))], mirror="z"),
                grp("Loose_ends", [grp("tuft", [straw_("a", [0, -.02, .485], [.035, .045, .545]), straw_("b", [.02, -.02, .49], [-.015, .025, .575]), straw_("c", [-.04, -.02, .48], [-.06, .062, .50])])],
                                   mirror="z", repeat=rad(13, .305, "z")),
                band("band_mid", 0, .350), grp("band_ends", [band("band", .29, .336)], mirror="z"),
                ball("knot", [0, .362, 0], [.075, .05, .062], ROPE, repeat=lin(1, 1, 3, 0, 0, .29)),
                grp("knot_tails", [ball("tail", [.045, .354, .022], [.075, .026, .028], ROPE, rotate=[0, -30, -12])], mirror="x", repeat=lin(1, 1, 3, 0, 0, .29)),
                box("sag_flat", [0, .5 - FLAT, 0], [1.2, 1.0, 1.4], STRAW2, mode="intersect", round=.02)]
        return grp(n, kids, at=at, **k)
    y0 = .11 + FLAT
    bales = [bale("Bottom_bales", [0, y0, 0], STRAW, repeat=lin(2, 1, 1, .725)), bale("Top_bale", [0, y0 + .595, -.02], "#e0c988")]
    wood = [grp("Sleepers", [box("beam", [0, .06, .28], [1.64, .12, .15], W, round=.08),
                             grp("chock", [box("wedge", [.77, .18, .28], [.12, .14, .15], W2, round=.08),
                                           box("slant", [.68, .24, .28], [.14, .2, .2], W2, mode="sub", rotate=[0, 0, 40])], mirror="x"),
                             cyl("peg", [.77, .06, .355], .022, .025, "#b58a5c", axis="z", mirror="x")], mirror="z")]
    about = ("Three tawara in a pyramid on two sleepers with end chocks, sagging flat where they bear. One bale built once: turned body pinched at the ropes with rounded straw caps gathered "
             "to a twisted knot (radial cuts), straw direction as seam lines, three twisted rope rings knotted on top, lengthwise ties, uneven loose ends at the rims. Bottom pair is one repeat.")
    return about, [L("Accent", bales, .95), L("Wood", wood, .8)]


def ring_z(n, z, w, ro, ri, c, **k):
    return grp(n, [cyl("o", [0, 0, z], ro, w, c, axis="z", round=.3), cyl("i", [0, 0, z], ri, w + .2, c, axis="z", mode="sub")], **k)


def sake_komodaru():
    KOMO, KOMO2, ROPE, ROPE2, CORD, W, W2, PAPER, RED, INK = "#d3b56c", "#a98b48", "#8a6638", "#64472a", "#e3cf98", "#c29a66", "#8a6242", "#eee5cc", "#b8432f", "#22201e"
    prof = [[.262, 0], [.285, .05], [.302, .2], [.305, .34], [.294, .50], [.275, .59], [.268, .665]]
    at = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    nick = lambda n, y, w, a, count: cuts(n, [grp("t", [box("nick", [0, y, 0], [w, .06, .09], KOMO2, rotate=[0, 0, a])])], repeat=rad(count, .252))
    mat = [lathe("komo", [0, 0, 0], prof, KOMO),
           cyl("open_top", [0, .67, 0], .232, .18, KOMO2, mode="sub"),
           box("tilted_top", [0, .712, 0], [.8, .12, .8], KOMO2, mode="sub", rotate=[2, 0, 3.5]),
           cuts("straw_lines", [box("line", [0, .32, 0], [.008, .8, .02], KOMO2)], repeat=rad(44, .303)),
           nick("fine_ends", .652, .008, 8, 41), nick("low_gaps", .632, .016, -18, 11)]
    ropes = []
    for nm, ys in (("foot", (.075, .125)), ("head", (.50, .55))):
        ym = sum(ys) / 2
        hoops = [ring(f"hoop{i}", y - .024, y + .024, at(y) + .018, at(y) - .04, ROPE, round=.8) for i, y in enumerate(ys)]
        ropes.append(grp(nm, hoops + [cuts("twist", [grp("t", [box("cut", [0, ym, 0], [.008, .12, .03], ROPE2, rotate=[0, 0, 40])])], repeat=rad(34, at(ym) + .02))]))
    ropes.append(ring("collar_tie", .588, .61, .29, .25, ROPE2, round=1))
    ties = grp("Upright_cords", [lathe("skin", [0, 0, 0], [[.296, .05], [.327, .09], [.325, .2], [.328, .34], [.318, .50], [.304, .575]], CORD),
                                 grp("strips", [box("a", [0, .34, 0], [.8, .5, .02], CORD, rotate=[0, 25, 0]), box("b", [0, .34, 0], [.8, .5, .02], CORD, rotate=[0, -25, 0])], mode="intersect")])
    r, sa, ca = at(.525) + .028, math.sin(math.radians(65)), math.cos(math.radians(65))
    knots = [ball(f"cord_knot{i}", [r * sa, .525, s * r * ca], [.058, .05, .058], CORD, mirror="x") for i, s in enumerate((1, -1))]
    def patch(n, grow, y, h, w, c):
        return grp(n, [lathe("skin", [0, 0, 0], [[r + grow, yy] for r, yy in prof], c), box("window", [0, y, .3], [w, h, .3], c, mode="intersect", round=.04)])
    skin = lambda grow, c: lathe("skin", [0, 0, 0], [[r + grow, yy] for r, yy in prof], c)
    label = [patch("Label", .014, .3125, .285, .31, PAPER), patch("Stripe_top", .019, .438, .022, .31, RED), patch("Stripe_foot", .019, .187, .022, .31, RED),
             grp("Crest", [skin(.018, RED), grp("shape", [cyl("disc", [0, .312, .3], .109, .3, RED, axis="z"), cyl("hole", [0, .312, .3], .096, .4, RED, axis="z", mode="sub")], mode="intersect")]),
             grp("Character", [skin(.023, INK), brush_char("yama", 1, .19, [0, .312, .3], INK, d=.3, mode="intersect")])]
    knot = [ball("knot", [0, .525, -.325], [.09, .07, .05], ROPE), grp("tails", [ball("tail", [.025, .46, -.317], [.028, .11, .03], ROPE, rotate=[0, 0, 14])], mirror="x")]
    wood = [cyl("lid", [0, .575, 0], .238, .05, W, round=.05),
            cuts("boards", [box("joint", [0, .601, 0], [.007, .022, .6], W2, repeat=lin(4, 1, 1, .11))]),
            ring("lid_hoop", .594, .614, .235, .205, W2),
            cyl("bung", [.09, .605, .07], .032, .03, W2, round=.2),
            grp("Ladle", [cyl("cup", [-.085, .64, .045], .058, .082, "#d9b57e", round=.15), cyl("cup_bore", [-.085, .67, .045], .045, .07, W2, mode="sub"),
                          ring("cup_hoop", .622, .634, .061, .05, W2),
                          {"name": "handle", "brush": "cylinder", "from": [-.04, .645, .025], "to": [.30, .672, -.125], "radius": .013, "color": "#d9b57e", "round": .2, "blend": 0}])]
    about = ("Komodaru, 0.65 m. Mass: turned bulging barrel in straw matting. Cut: matting grooves repeated round, open top with uneven tilted frayed rim, rope twist. "
             "Added: two pairs of thick rope hoops, pale upright cords knotted over the upper band, paper label with red stripes, crest ring and brush character, back knot, board lid with a ladle.")
    return about, [L("Accent", mat + ropes + [ties] + knots + label + knot, .9), L("Wood", wood, .7)]


def usu_mortar():
    W, W2, IN, END, KINE, KEND, MOCHI = "#8f643f", "#543624", "#b08558", "#b58a5c", "#cfab78", "#dcbc8a", "#ece6d6"
    prof = [[.305, 0], [.318, .06], [.296, .14], [.248, .28], [.244, .36], [.28, .47], [.335, .58], [.348, .70]]
    bowl = [[0, .34], [.12, .36], [.21, .45], [.255, .58], [.262, .71]]
    facet = lambda n, y, z, h, a, count, turn: grp(n, [grp("turn", [grp("f", [box("flat", [0, 0, 0], [.17, h, .06], W, rotate=[a, 0, 0])], repeat=rad(count, z))], rotate=[0, turn, 0])], at=[0, y, 0], mode="sub")
    usu = [lathe("trunk", [0, 0, 0], prof, W),
           facet("adze_upper", .60, .347, .19, 16, 11, 16), facet("adze_lower", .135, .321, .2, -17, 10, 0),
           lathe("bowl", [0, 0, 0], bowl, IN, mode="sub"),
           cyl("mouth", [0, .72, 0], .262, .08, IN, mode="sub"),
           *[cyl(f"growth{i}", [x, .70, z], r, .03, W2, mode="seam", blend=.006) for i, (r, x, z) in enumerate(((.278, .004, 0), (.30, .007, -.005), (.322, -.004, .004)))],
           cyl("lip_groove", [0, .634, 0], .5, .012, W2, mode="seam", blend=.012),
           cyl("foot_groove", [0, .05, 0], .5, .01, W2, mode="seam", blend=.01),
           grp("hand_holds", [box("hold", [0, .525, .325], [.21, .075, .13], W2, mode="sub", round=.35)], mode="sub", mirror="z"),
           grp("grip_ledges", [box("ledge", [0, .578, .31], [.23, .034, .07], W, round=.5)], mirror="z"),
           grp("Split", [cuts("crack", [box("upper", [.004, .66, .315], [.008, .12, .13], W2, rotate=[0, 0, 7]), box("lower", [-.008, .55, .315], [.005, .13, .09], W2, rotate=[0, 0, -9])]),
                         grp("Butterfly_key", [box("key", [0, .698, .305], [.084, .012, .046], W2),
                                               grp("waist", [box("nip", [0, .698, .345], [.05, .04, .05], W2, rotate=[0, 45, 0]), box("nip2", [0, .698, .265], [.05, .04, .05], W2, rotate=[0, 45, 0])], mode="sub")])], rotate=[0, 38, 0]),
           cuts("check", [box("check_foot", [-.02, .04, .31], [.008, .13, .09], W2, rotate=[0, -4, -6])])]
    hx, hy, r = -.262, .783, .085
    slope_ = .098
    p = lambda x: [x, hy - slope_ * (x - hx), 0]
    bar = lambda n, x0, x1, rr, c, **k: {"name": n, "brush": "cylinder", "from": p(x0), "to": p(x1), "radius": rr, "color": c, "round": .1, "blend": 0, **k}
    kine = [grp("Head", [cyl("block", [hx, hy, 0], r, .34, KINE, axis="z", round=.12),
                         cyl("mushroom", [hx, hy, .166], .099, .04, KEND, axis="z", round=.85, mirror="z"),
                         cuts("end_rings", [ring_z("r1", .186, .014, .062, .054, END), ring_z("r2", .186, .014, .032, .025, END)], at=[hx, hy, 0], mirror="z"),
                         grp("bands", [ring_z("band", .118, .014, .12, .079, W2)], at=[hx, hy, 0], mode="sub", mirror="z")]),
            bar("handle", hx, .665, .034, KINE), bar("collar", hx + .07, hx + .11, .047, KEND),
            bar("grip_end", .625, .675, .040, KEND),
            cyl("tenon", [hx - r, hy, 0], .032, .025, KEND, axis="x"), box("wedge", [hx - r - .014, hy, 0], [.008, .066, .012], W2)]
    mochi = [ball("mound", [.01, .43, 0], [.40, .24, .39], MOCHI), ball("fold_a", [.07, .515, .05], [.2, .11, .18], MOCHI, blend=.04),
             ball("fold_b", [-.05, .525, -.02], [.17, .12, .19], MOCHI, blend=.035),
             ball("thumb_dent", [.02, .60, .03], [.07, .045, .07], MOCHI, mode="sub", blend=.02)]
    about = ("Usu and hammer kine, about 1 m overall. Mass: one waisted turned trunk. Cut: deep bowl, broad adze facets on both flares, growth rings on the rim, lip and foot grooves, "
             "deep hand holds under ledges (mirrored), a split held by a butterfly key. Added: mochi mound; pale mallet with mushroomed faces and wedged tenon, resting on both sides of the rim.")
    return about, [L("Wood", usu + kine, .7), L("Accent", mochi, .5)]


ALL = {"containers/pot_tsubo": pot_tsubo, "containers/rice_bales": rice_bales, "containers/sake_komodaru": sake_komodaru, "workshop/usu_mortar": usu_mortar}

if __name__ == "__main__":
    for d, f in ALL.items():
        if sys.argv[1:] and d.split("/")[1] not in sys.argv[1:]:
            continue
        p = ROOT / d / "candidates"
        n = max([int(x.stem[1:]) for x in p.glob("c*.json")] + [0]) + 1
        about, layers = f()
        json.dump({"about": about, "layers": layers}, open(p / f"c{n:02d}.json", "w"), indent=1)
        print(d, f"c{n:02d}")
