"""Grow sheet 36, rows 5 and 6: art toys and outdoor toys."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

RED, YEL, BLU, GRN, PUR, PNK, ORA, TEA = "#d6423a", "#f2c53d", "#3d8fd1", "#4aa85a", "#8a5cb0", "#ee7fae", "#ee8a35", "#4fb8a8"


@piece("modelling_dough")
def modelling_dough():
    # tubs 6 cm across, 6.5 cm high; the group about 21 x 9 x 17 cm
    tubs, dough = [], []
    def tub(n, x, z, c, d, lid):
        tubs.append(shell(n, [[.026, 0], [.029, .004], [.0315, .058], [.0335, .060], [.0335, .065]], .0028, c, at=[x, 0, z]))
        tubs.append(torus(n+"_band", [x, .010, z], .0292, .0016, c))
        if lid:
            tubs.append(lathe(n+"_lid", [x, 0, z], [[.0345, .062], [.0355, .065], [.0355, .072], [.031, .075]], c))
            tubs.append(torus(n+"_lidring", [x, .0752, z], .019, .0018, c))
        else:
            dough.append(grp(n+"_dough", [cyl("core", [0, .030, 0], .0278, .056, d, round=.2), ball("heap", [0, .062, 0], [.051, .028, .051], d, blend=.006),
                                          ball("knob", [.008, .072, .004], [.026, .016, .024], d, blend=.008), ball("thumb", [-.009, .081, .006], .018, d, mode="sub", blend=.004)], at=[x, 0, z]))
    tub("purple", -.038, -.045, PUR, "#9d6cc4", True); tub("green", .029, -.047, GRN, "#5cbc6a", True)
    tub("yellow", -.069, .008, YEL, "#f6cf4a", False); tub("red", -.003, .004, RED, "#e4584a", False); tub("blue", .063, .001, BLU, "#4fa0df", False)
    # a stamped round of yellow dough and a red dough dog, both pressed against the tubs
    cake = grp("cake", [cyl("disc", [0, .010, 0], .027, .020, "#f6cf4a", round=.5), torus("edge", [0, .019, 0], .018, .003, "#f6cf4a", blend=.002),
                        ball("dot", [0, .020, 0], [.012, .008, .012], "#f6cf4a", blend=.002),
                        ball("pip", [.0095, .020, 0], .0065, "#f6cf4a", blend=.001, repeat=None)], at=[-.050, 0, .061])
    pips = grp("pips", [ball(f"p{k}", [-.050+.011*cs(60*k), .0205, .061+.011*sn(60*k)], .0075, "#f6cf4a") for k in range(6)])
    R_ = "#e4584a"
    dog = grp("dog", [spl("back", [[-.022, .008, 0, .0085], [0, .009, 0, .0095], [.022, .008, 0, .0085]], R_),
                      *[spl(f"leg{k}", [[sx*.018, .008, 0, .0068], [sx*.024, .007, sz*.019, .0064]], R_, blend=.005) for k, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))],
                      ball("head", [.032, .012, -.004], [.022, .019, .020], R_, blend=.005), ball("ear", [.033, .020, -.012], .010, R_, blend=.003),
                      ball("snout", [.043, .010, .002], .012, R_, blend=.004), spl("tail", [[-.022, .010, 0, .005], [-.035, .014, -.006, .004]], R_, blend=.003)], at=[.022, 0, .060], rotate=[0, -14, 0])
    link = [ball("crumb_a", [-.063, .010, .038], [.016, .018, .022], "#f6cf4a"), ball("crumb_b", [.010, .009, .039], [.016, .017, .026], R_)]
    cake["children"] = cake["children"][:3]
    return "Modelling dough: five plastic tubs, three open with soft dough, a stamped round and a dough dog", [layer("Plastic", "plastic", tubs, hollow=True), layer("Dough", "dough", dough+[cake, pips, dog]+link, rough=.65)], {"mount": "surface", "setting": ["home"]}


@piece("putty_egg")
def putty_egg():
    # plastic egg halves 4.8 cm across, built 10 times larger inside fine(); putty pooling from one half
    def half(n, base, c, patches, at, rot):
        prof = [[.08, 0], [.15, .03], [.205, .10], [.235, .20], [.24, .27]]
        kids = [shell("cup", prof, .03, c)]
        for k, (col, p, d) in enumerate(patches):
            kids.append(grp(f"patch{k}", [shell("skin", [[r+.004, h] for r, h in prof], .032, col), ball("mask", p, d, col, mode="intersect")]))
        kids.append(torus("lip", [0, .265, 0], .228, .014, base))
        return grp(n, kids, at=at, rotate=rot)
    left = half("left", "#ee8fc0", "#ee8fc0", [("#5fc6c4", [.17, .1, .17], [.3, .2, .3]), ("#f4d25a", [-.02, .2, .24], [.2, .18, .2]), ("#b48ad8", [-.2, .08, .08], [.26, .24, .26]), ("#5fc6c4", [-.05, .2, -.23], .22)], [-.33, .235, .09], [0, -32, -76])
    right = half("right", "#f4d25a", "#f4d25a", [("#ee8fc0", [.2, .17, .1], [.3, .24, .3]), ("#f29a5c", [-.05, .1, .2], [.24, .2, .24]), ("#ee8fc0", [-.2, .2, -.1], .24), ("#5fc6c4", [.1, .05, -.2], .2)], [.29, .31, -.10], [52, 0, 34])
    G = "#c4d8de"
    putty = [ball("belly", [.225, .25, .02], [.24, .20, .22], G), spl("pour", [[.22, .27, .03, .10], [.11, .17, .12, .085], [.05, .06, .20, .075]], G, blend=.06),
             ball("pool", [.02, .02, .25], [.46, .09, .34], G, blend=.07), ball("lobe_a", [-.14, .018, .29], [.24, .07, .22], G, blend=.07),
             ball("lobe_b", [.19, .018, .31], [.22, .07, .18], G, blend=.07), ball("lobe_c", [-.02, .018, .41], [.20, .065, .16], G, blend=.06),
             bx("flat", -1, 1, -.5, 0, -1, 1, G, mode="sub")]
    reach = [ball("touch", [-.19, .03, .18], [.20, .065, .14], G, blend=.06), spl("to_left", [[-.14, .03, .24, .04], [-.22, .03, .12, .032], [-.27, .04, .03, .03]], G, blend=.05)]
    putty[-1:-1] = reach
    return "Putty egg: two swirled plastic egg halves, pale putty flowing out into a pool", [layer("Plastic", "plastic", [fine("eggs", [left, right], 1) | {"size": .1}], hollow=True), layer("Rubber", "rubber", [fine("putty", putty, 1) | {"size": .1}], rough=.22)], {"mount": "surface", "setting": ["home"]}


@piece("drawing_toy_with_knobs")
def drawing_toy():
    # 25 cm wide, 21 cm high, 4 cm deep, standing on its flat lower edge
    R_, W = "#cf2e2c", "#f4f2ec"
    frame = [bx("case", -.125, .125, 0, .21, -.02, .016, R_, round=.12), bx("window", -.092, .092, .058, .182, .006, .05, R_, mode="sub", round=.06),
             grp("lip", [bx("out", -.099, .099, .051, .189, .014, .019, R_, round=.1), bx("in", -.092, .092, .058, .182, 0, .05, R_, mode="sub", round=.06)]),
             grp("seam", [bx("line", -.14, .14, -.02, .24, -.004, -.001, R_)], mode="seam", blend=.0015)]
    screen = [bx("screen", -.095, .095, .055, .185, .002, .0085, "#b9bdbb", round=.02)]
    knob = lambda x: [cyl("skirt", [x, .029, .018], .019, .006, W, axis="z", round=.3), cyl("knob", [x, .029, .027], .0165, .016, W, axis="z", round=.35),
                      cyl("cap", [x, .029, .036], .009, .004, W, axis="z", round=.3),
                      grp("grip", [box("g", [x, .029, .032], [.003, .006, .016], W, mode="sub", repeat=rad(16, .0172, "z"))]) if False else cyl("back", [x, .029, .014], .008, .01, W, axis="z")]
    return "Drawing toy: red frame, blank grey screen, two white knobs", [layer("Plastic", "plastic", frame, hollow=True), layer("Plastic_screen", "plastic", screen, rough=.2),
            layer("Plastic_knob_1", "plastic", knob(-.095)), layer("Plastic_knob_2", "plastic", knob(.095))], {"mount": "surface", "setting": ["home"],
            "parts": {"knob_1": part(["Plastic_knob_1"], "spin", [-.095, .029, .016], [0, 0, 1]), "knob_2": part(["Plastic_knob_2"], "spin", [.095, .029, .016], [0, 0, 1])}}


@piece("coloring_book")
def coloring_book():
    # open book 42 x 28 cm, 2 cm thick; raised line drawings, three crayons on the right page
    P_, INK, T = "#f6f4ee", "#4a4a50", .0175
    cover = [bx("board", .001, .212, 0, .005, -.145, .145, "#5b86b8", round=.2, mirror="x")]
    pages = [bx("block", .0005, .205, .004, T, -.138, .138, P_, round=.12, mirror="x"),
             box("gutter", [0, T+.004, 0], [.016, .016, .4], P_, rotate=[0, 0, 45], mode="sub"),
             grp("leaves", [bx("cut", .2035, .21, .0095, .011, -.2, .2, P_, mirror="x")], mode="seam", blend=.001)]
    y = T+.0004; w = .0022
    line = lambda n, pts: bent(n, [(x, y, z) for x, z in pts], w, INK, f=.02, seg=3)
    ink = []
    def flower(n, x, z, R, petals):
        ink.append(torus(n+"c", [x, y, z], R*.34, w, INK))
        for k in range(petals):
            a = 360*k/petals
            ink.append(torus(f"{n}p{k}", [x+R*.82*cs(a), y, z+R*.82*sn(a)], R*.36, w, INK))
    flower("f1", -.145, -.070, .030, 6); flower("f2", -.075, -.090, .024, 6); flower("f3", -.082, -.010, .030, 7)
    ink += [line("s1", [(-.142, -.035), (-.125, .03), (-.100, .11)]), line("s2", [(-.080, .025), (-.092, .07), (-.100, .11)]), line("s3", [(-.076, -.062), (-.055, -.03), (-.070, .05), (-.100, .11)]),
            line("leaf1", [(-.103, .10), (-.140, .085), (-.175, .045), (-.135, .050), (-.103, .10)]), line("leaf2", [(-.097, .10), (-.070, .060), (-.028, .040), (-.045, .085), (-.097, .10)])]
    # butterfly on the right page
    bxc, bz = .102, -.055
    for s, n in ((-1, "l"), (1, "r")):
        ink += [line("up"+n, [(bxc+s*.006, bz-.018), (bxc+s*.040, bz-.055), (bxc+s*.072, bz-.048), (bxc+s*.062, bz-.008), (bxc+s*.006, bz)]),
                line("low"+n, [(bxc+s*.006, bz+.002), (bxc+s*.050, bz+.008), (bxc+s*.048, bz+.040), (bxc+s*.020, bz+.042), (bxc+s*.006, bz+.012)]),
                torus("spot"+n, [bxc+s*.043, y, bz-.030], .010, w, INK), line("ant"+n, [(bxc+s*.003, bz-.030), (bxc+s*.014, bz-.055), (bxc+s*.028, bz-.064)])]
    ink.append(line("body", [(bxc, bz-.030), (bxc, bz+.030)])); ink.append(rod("thorax", [bxc, y, bz-.022], [bxc, y, bz+.022], .0045, INK, round_=1))
    flower("f4", .050, .060, .020, 5)
    wax, paper = [], []
    for k, (c, c2, x, z, a) in enumerate((("#7a52b8", "#a488d4", .158, .093, 40), (YEL, "#f8dd85", .143, .080, 40), (RED, "#ec8078", .128, .067, 40))):
        h = T+.0065
        wax.append(grp(f"crayon{k}", [cyl("stick", [0, 0, 0], .0068, .082, c, axis="x", round=.1), lathe("tip", [0, 0, 0], [[.0058, .040], [.0018, .056]], c, axis="x") if False else
                                      grp("tipg", [lathe("tip", [0, 0, 0], [[.0056, 0], [.0018, .015]], c)], at=[.0405, 0, 0], rotate=[0, 0, -90])], at=[x, h, z], rotate=[0, -a-90, 0]))
        paper.append(grp(f"wrap{k}", [cyl("band", [-.008, 0, 0], .0073, .05, c2, axis="x"), cyl("stripe", [.010, 0, 0], .0076, .004, c, axis="x"), cyl("stripe2", [-.026, 0, 0], .0076, .004, c, axis="x")], at=[x, h, z], rotate=[0, -a-90, 0]))
    return "Colouring book lying open: flowers and a butterfly in raised lines, three crayons", [layer("Cardboard", "cardboard", cover), layer("Paper", "paper", pages),
            layer("Paper_ink", "paper", ink, rough=.7), layer("Wax", "wax", wax, rough=.5), layer("Paper_wrap", "paper", paper)], {"mount": "surface", "setting": ["home"]}


@piece("paint_set")
def paint_set():
    # watercolour box 26 x 10 cm, 2 cm high, lid open and leaning back, brush in front
    B, W = "#3d5cab", "#f1f0ea"
    tray = [bx("tray", -.130, .130, 0, .020, -.052, .052, B, round=.22), bx("dish", -.123, .123, .013, .05, -.045, .045, B, mode="sub", round=.1),
            bx("latch", -.018, .018, .004, .014, .050, .056, B, round=.3)]
    plate = [bx("plate", -.1235, .1235, .010, .0165, -.0455, .0455, W)]
    cols = (["#f0e0a0", "#f0c830", "#e8603c", "#d23c34", "#9c2f36", "#2b3560"], ["#23506e", "#2c8a58", "#88a03c", "#b0622c", "#5c3a28", "#262428"])
    pans = []
    for j, row in enumerate(cols):
        for i, c in enumerate(row):
            x, z = -.100+.040*i, -.022+.043*j
            plate.append(torus(f"cup{j}{i}", [x, .0167, z], .0158, .0018, W))
            pans.append(cyl(f"pan{j}{i}", [x, .0174, z], .0144, .004, c, round=.4))
    lid_in = [bx("shell", -.130, .130, 0, .100, -.010, 0, W, round=.18), *[bx(f"well{j}{i}", -.119+.0405*i, -.119+.0405*i+.034, .010+.043*j, .048+.043*j, -.0045, .02, W, mode="sub", round=.15) for i in range(6) for j in range(2)]]
    lid = [grp("lid", lid_in, at=[0, .019, -.050], rotate=[-28, 0, 0])]
    z = .066
    handle = [rod("tail", [-.095, .0045, z+.004], [-.045, .005, z+.0015], .0024, "#a8402f", round_=1), rod("handle", [-.047, .005, z+.0016], [.053, .0062, z-.006], .0036, "#a8402f", round_=1)]
    ferrule = [rod("ferrule", [.050, .0065, z-.0057], [.082, .0065, z-.0085], .0039, "#c9ccd0", round_=.2)]
    hair = [fine("tuft", [spl("hair", [[.080, .0065, z-.0083, .0038], [.093, .0062, z-.0095, .0044], [.110, .005, z-.011, .0012]], "#5a3a28")], 10)]
    touch = [rod("rest", [.020, .006, .050], [.020, .0055, z], .0032, "#a8402f", round_=1)]
    return "Paint set: tray of twelve pans, open lid with mixing wells, a brush", [layer("Plastic", "plastic", tray, hollow=True), layer("Plastic_white", "plastic", plate),
            layer("Plastic_lid", "plastic", lid), layer("Clay", "clay", pans, rough=.6), layer("Wood", "lumber", handle+touch, finish="painted", rough=.35),
            layer("Steel", "steel", ferrule), layer("Hair", "hair", hair)], {"mount": "surface", "setting": ["home"], "parts": {"lid": part(["Plastic_lid"], "hinge", [0, .019, -.050], [1, 0, 0])}}


@piece("finger_paint")
def finger_paint():
    # sheet of paper 32 x 24 cm, four pots 6 cm across and 6.5 cm high, a handprint and two spatulas
    y = .0032
    paper = [bx("sheet", -.160, .160, 0, y, -.095, .145, "#f5f3ec")]
    jars, paint = [], []
    for k, (x, z, c, c2) in enumerate(((-.120, -.055, "#c9342e", "#e04a40"), (-.043, -.095, "#e9b92c", "#f7cf45"), (.043, -.095, "#2f9a4c", "#44b561"), (.120, -.055, "#3c55b4", "#5470d2"))):
        jars.append(shell(f"pot{k}", [[.027, 0], [.031, .005], [.032, .050], [.029, .056]], .003, c, at=[x, y-.001, z]))
        jars.append(grp(f"neck{k}", [shell("neck", [[.029, .053], [.029, .068]], .0032, "#dfe8ea", floor=-1), torus("thread", [0, .059, 0], .0292, .0016, "#dfe8ea"), torus("thread2", [0, .0655, 0], .029, .0014, "#dfe8ea")], at=[x, y-.001, z]))
        paint.append(grp(f"paint{k}", [cyl("fill", [0, .033, 0], .0280, .058, c2), ball("dip", [.004, .066, .004], [.024, .014, .024], c2, mode="sub", blend=.004), ball("peak", [-.008, .061, -.006], .012, c2, blend=.006)], at=[x, y, z]))
    R_, U = "#dc4038", "#3f7fd0"
    def flat(n, at, d, c, **k): return ball(n, [at[0], y, at[1]], [d[0], .0042, d[1]], c, **k)
    def stripe(n, a, b, r, c): return rod(n, [a[0], y-.001, a[1]], [b[0], y-.001, b[1]], r, c, round_=1)
    hx, hz = -.035, .050
    hand = [flat("palm", (hx, hz+.012), (.056, .056), R_)]
    for k, (a, l) in enumerate(((-78, .050), (-34, .058), (-10, .064), (13, .060), (36, .048))):
        dx, dz = sn(a), -cs(a)
        hand.append(stripe(f"finger{k}", (hx+dx*.016, hz+.012+dz*.016), (hx+dx*l, hz+.012+dz*l), .0075 if k == 0 else .0062, R_))
    splat = [flat("splat", (.075, .045), (.052, .046), U)] + [flat(f"drop{k}", (.075+.030*cs(a), .045+.028*sn(a)), (d, d), U) for k, (a, d) in enumerate(((10, .020), (75, .015), (140, .022), (215, .016), (300, .019)))]
    dots = [flat("dot1", (.015, .105), (.020, .018), "#e9b92c"), flat("dot2", (.035, .010), (.016, .016), "#2f9a4c"), flat("dot3", (.045, .112), (.012, .012), "#8a5cb0")]
    sticks = []
    for n, c, a, b in (("red", R_, (-.143, .120), (-.110, .042)), ("blue", U, (.138, .112), (.082, .052))):
        sticks += [rod(n+"stem", [a[0], .0075, a[1]], [b[0], .0065, b[1]], .0045, c, round_=1),
                   grp(n+"blade", [ball("b", [0, 0, 0], [.020, .008, .030], c)], at=[b[0], .0065, b[1]], rotate=[0, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])), 0]),
                   ball(n+"end", [a[0], .0065, a[1]], [.016, .008, .016], c)]
    return "Finger paint: four open pots of thick paint on a sheet with a handprint, splats and two spatulas", [layer("Paper", "paper", paper), layer("Plastic", "plastic", jars, hollow=True),
            layer("Wax", "wax", paint+hand+splat+dots, rough=.3), layer("Plastic_stick", "plastic", sticks)], {"mount": "surface", "setting": ["home"]}


@piece("chalk")
def chalk():
    # sidewalk chalk: sticks 2.6 cm thick, 11 cm long, two rows stacked
    r = .013; lay = []
    def stick(n, x, y, dz, c, l=.108):
        lay.append(grp(n, [cyl("stick", [0, 0, 0], r, l, c, axis="z", round=.22), cyl("dimple", [0, 0, l/2], r*.62, .004, c, axis="z", mode="sub", round=.6)], at=[x, y, dz]))
    low = ["#b08ad0", "#f0a270", "#f2dc7c", "#8fd0c4", "#a6d69c", "#8fbce8"]
    for k, c in enumerate(low): stick(f"low{k}", (k-2.5)*.0257, r, (0, .010, -.006, .005, -.009, .003)[k], c)
    for k, c in enumerate(["#8fbce8", "#f0a2b4", "#a6d69c", "#f2dc7c", "#b08ad0"]): stick(f"top{k}", (k-2)*.0257, r+.0222, (-.008, -.002, .006, .000, .012)[k], c, .114)
    return "Chalk: eleven thick pastel sticks stacked in two rows", [layer("Plaster", "plaster", [grp("pile", lay, rotate=[0, -28, 0])], rough=.9)], {"mount": "surface", "setting": ["home", "school"]}


@piece("stamp_set")
def stamp_set():
    # stamps 6 cm wide with turned knob 8 cm high, ink pad box 11 x 8 cm with its lid open, a printed card
    Wd, Wd2, RB, K = "#c99a62", "#b8854e", "#a83832", "#2c2c30"
    y = .0025
    paper = [bx("card", -.075, .070, 0, y, -.010, .090, "#f4f1e8")]
    def flower(n, x, z, c, h=y, R=.0105):
        return [torus(n+"c", [x, h, z], .0042, .0015, c)] + [torus(f"{n}{k}", [x+R*cs(60*k), h, z+R*sn(60*k)], .0048, .0015, c) for k in range(6)]
    prints = flower("a", -.020, .020, RB) + flower("b", .020, .022, "#3b56a8") + flower("c", -.040, .062, RB) + flower("d", .000, .058, "#3b56a8")
    # the standing stamp
    wood = [grp("stamp1", [bx("block", -.030, .030, .008, .036, -.030, .030, Wd, round=.14),
                           lathe("handle", [0, 0, 0], [[.016, .035], [.0165, .040], [.009, .048], [.0085, .058], [.0145, .070], [.0165, .080], [.013, .089], [.001, .093]], Wd2)], at=[-.082, 0, -.002], rotate=[0, 14, 0])]
    rubber = [grp("base1", [bx("pad", -.029, .029, 0, .009, -.029, .029, RB, round=.08)], at=[-.082, 0, -.002], rotate=[0, 14, 0])]
    # the second stamp lies on its back and shows its flower
    wood.append(grp("stamp2", [bx("block", -.030, .030, 0, .028, -.030, .030, Wd, round=.14)], at=[.078, 0, .058], rotate=[0, -24, 0]))
    rubber.append(grp("face2", [bx("pad", -.028, .028, .027, .033, -.028, .028, "#d9b48a", round=.08)], at=[.078, 0, .058], rotate=[0, -24, 0]))
    rubber += flower("e", .078, .058, RB, .0335, .017) + [torus("e_ring", [.078, .0335, .058], .008, .0017, RB)]
    # ink pad box with open lid
    box_ = [bx("tin", .004, .116, 0, .022, -.085, -.010, K, round=.14), bx("well", .011, .109, .010, .05, -.078, -.017, K, mode="sub", round=.06)]
    pad = [bx("pad", .0115, .1085, .008, .0205, -.0775, -.0175, "#2c3c88", round=.18)]
    lid = [grp("lid", [bx("plate", -.056, .056, 0, .075, -.012, 0, Wd, round=.1), bx("hollow", -.049, .049, .007, .068, -.005, .02, Wd, mode="sub")], at=[.060, .020, -.082], rotate=[-22, 0, 0])]
    link = [bx("tie", -.056, -.030, 0, y, -.006, .006, "#f4f1e8"), bx("tie2", .040, .060, 0, y, -.020, -.002, "#f4f1e8"), bx("tie3", .050, .066, 0, y, .040, .065, "#f4f1e8")]
    return "Stamp set: a knob stamp, a block stamp showing its flower, an open ink pad and a printed card", [layer("Paper", "paper", paper+link), layer("Paper_ink", "paper", prints),
            layer("Wood", "lumber", wood, rough=.5), layer("Rubber", "rubber", rubber, rough=.6), layer("Plastic", "plastic", box_, hollow=True), layer("Felt", "felt", pad), layer("Wood_lid", "lumber", lid, rough=.5)], {
            "mount": "surface", "setting": ["home"], "parts": {"lid": part(["Wood_lid"], "hinge", [.060, .020, -.082], [1, 0, 0])}}


@piece("soap_bubble")
def soap_bubble():
    # bubble 11 cm across on the ring of a 19 cm wand that leans on an open bottle 13 cm high
    B, G = "#3c9ad8", "#d5ecf4"
    bottle = [shell("bottle", [[.022, 0], [.027, .006], [.027, .090], [.024, .099], [.015, .108], [.015, .128]], .0028, G, at=[.055, 0, 0]),
              torus("thread", [.055, .114, 0], .0152, .0018, G), torus("thread2", [.055, .121, 0], .0152, .0018, G), torus("lip", [.055, .128, 0], .0137, .002, G)]
    label = [ring("label", .025, .070, .0282, .0262, B) | {"at": [.055, 0, 0]}]
    lx, ly = .0105, .0185
    top = [-.022, .150, 0]
    d = (top[0]-lx, top[1]-ly); l = math.hypot(*d); u = (d[0]/l, d[1]/l)
    a = (lx+u[0]*.015, ly+u[1]*.015); c = (top[0], top[1]); R_ = .024
    wand = [torus("grip", [lx, ly, .012], .0152, .0036, B, axis="z"), rod("stem", [a[0], a[1], .012], [c[0], c[1], .012], .0042, B, round_=1),
            torus("hoop", [c[0]+u[0]*R_, c[1]+u[1]*R_, .012], R_, .0042, B, axis="z")]
    hc = (c[0]+u[0]*R_, c[1]+u[1]*R_)
    centre = [hc[0]-.030, hc[1]+.058, .004]; D = .112
    def skin(col, extra=0): return [ball("out", [0, 0, 0], D+extra, col), ball("in", [0, 0, 0], D-.005, col, mode="sub")]
    bub = [grp("bubble", skin("#e3dcf2"), at=centre)]
    for k, (col, p, s) in enumerate((("#f0b4d8", [-.045, .028, .022], .050), ("#a8e4cc", [.042, -.030, .022], .048), ("#b4d4f6", [.020, .046, .030], .040), ("#f6e6a8", [-.028, -.046, .020], .030))):
        bub.append(grp(f"tint{k}", [*skin(col, .0008), ball("mask", p, s, col, mode="intersect")], at=centre))
    return "Soap bubble: a big clear bubble over a blue wand that leans on an open bubble bottle", [layer("Plastic_bottle", "plastic", bottle, rough=.12, hollow=True),
            layer("Plastic_label", "plastic", label), layer("Plastic_wand", "plastic", wand), layer("Glass", "clear_glass", bub, hollow=True)], {"mount": "surface", "setting": ["home"]}


@piece("hopscotch_board")
def hopscotch_board():
    # play mat 2.45 m long: foam tiles .28 m, 2.5 cm thick, each marked with one raised shape
    S_, H, W = .281, .025, "#f7f2e4"
    rows = [[("#f2c53d", "circle")], [("#48b0a0", "triangle")], [("#e0605a", "square"), ("#8a6cc0", "ring")], [("#f2c53d", "star")],
            [("#8a6cc0", "bar"), ("#48b0a0", "cross")], [("#e0605a", "circle")], [("#48b0a0", "triangle"), ("#f2c53d", "square")]]
    tiles, marks = [], []
    def mark(n, x, z, kind):
        y0, y1 = H-.004, H+.006
        if kind == "circle": return [cyl(n, [x, (y0+y1)/2, z], .062, y1-y0, W, round=.3)]
        if kind == "ring": return [torus(n, [x, H, z], .060, .014, W)]
        if kind == "square": return [box(n, [x, (y0+y1)/2, z], [.10, y1-y0, .10], W, round=.15)]
        if kind == "bar": return [box(n, [x, (y0+y1)/2, z], [.05, y1-y0, .14], W, round=.2)]
        if kind == "cross": return [box(n+"a", [x, (y0+y1)/2, z], [.14, y1-y0, .042], W), box(n+"b", [x, (y0+y1)/2+.0002, z], [.042, y1-y0, .14], W)]
        if kind == "triangle":
            return [grp(n, [poly("t", [(-.075, -.050), (.075, -.050), (0, .075)], y0, y1, W)], at=[x, 0, z], rotate=[-90, 0, 0]) | {"at": [x, 0, z]}] if False else \
                   [grp(n, [grp("flat", [poly("t", [(-.075, -.050), (.075, -.050), (0, .075)], y0, y1, W)], rotate=[-90, 0, 0])], at=[x, 0, z])]
        arms = [grp(f"arm{k}", [grp("flat", [poly("a", [(-.034, .0), (.034, .0), (0, .092)], y0, y1-.0001*k, W)], rotate=[-90, 0, 0])], rotate=[0, 72*k, 0]) for k in range(5)]
        return [grp(n, [cyl("hub", [0, (y0+y1)/2, 0], .036, y1-y0, W), *arms], at=[x, 0, z])]
    z = 1.12
    for i, row in enumerate(rows):
        for j, (c, kind) in enumerate(row):
            x = 0 if len(row) == 1 else (-.139 if j == 0 else .139)
            tiles.append(bx(f"tile{i}{j}", x-S_/2, x+S_/2, 0, H, z-S_/2, z+S_/2, c, round=.12))
            marks += mark(f"mark{i}{j}", x, z, kind)
        z -= .278
    zz = z+.14
    tiles.append(grp("home", [cyl("disc", [0, H/2, zz], .27, H, "#8a6cc0", round=.12), bx("front", -.4, .4, -.05, .1, zz, zz+.4, "#8a6cc0", mode="sub")]))
    marks.append(torus("sun", [0, H, zz-.11], .055, .016, W))
    return "Hopscotch mat: foam tiles in singles and pairs with a half round at the end, each with one shape", [layer("Foam", "foam", tiles, rough=.85), layer("Foam_marks", "foam", marks, rough=.85)], {"setting": ["school", "garden"]}


@piece("ball_pit")
def ball_pit():
    # round padded pit 1.24 m across, 33 cm high, about 110 balls of 9 cm
    cols = ["#e24a48", "#f2c53d", "#38a8d8", "#f2c53d"]
    cols = ["#e24a48", "#38a8d8", "#f2c53d"]
    wall = [ring("foot", 0, .06, .585, .50, "#38a8d8")]
    for k in range(24):
        a = 15*k
        wall.append(box(f"pad{k}", [.565*cs(a), .17, .565*sn(a)], [.105, .33, .152], cols[k % 3], rotate=[0, -a, 0], round=.3))
    floor = [cyl("floor", [0, .09, 0], .525, .18, "#2f6f9a")]
    balls, pal = [], ["#e24a48", "#f2c53d", "#3890d8", "#52b060", "#ee8a35"]
    d, n = .092, 0
    for j in range(-6, 7):
        for i in range(-7, 8):
            x, z = i*d+(j % 2)*d/2, j*d*.875
            if math.hypot(x, z) > .485: continue
            h = .212+.017*math.sin(i*2.3+j*1.7)+.012*math.sin(i*.9-j*2.9)
            balls.append(ball(f"b{n}", [x, h, z], d, pal[(i*2+j*3+(i*j) % 2) % 5])); n += 1
    for k, (x, z) in enumerate(((-.18, -.25), (-.09, -.23), (-.135, -.17), (.22, -.12), (.19, -.03), (-.30, .08), (.08, -.33), (.02, .12))):
        if n < 116: balls.append(ball(f"h{k}", [x, .272, z], d, pal[(k*2+1) % 5])); n += 1
    return f"Ball pit: round wall of padded segments filled with {n} plastic balls", [layer("Plastic", "plastic", wall, rough=.45, hollow=True), layer("Foam", "foam", floor), layer("Plastic_balls", "plastic", balls, hollow=True, rough=.25)], {"setting": ["home", "playground"]}


@piece("inflatable_castle_toy")
def inflatable_castle():
    # bouncy castle 1.9 m over the slides, 1.7 m high; square with a corner to the front-right, slides on +z and +x
    B, R_, Y = "#2f86d4", "#df3f38", "#f4c534"
    a = .62
    base = [bx("deck", -a-.08, a+.08, 0, .27, -a-.08, a+.08, B, round=.3), bx("sunk", -a+.11, a-.11, .21, .5, -a+.11, a-.11, B, mode="sub", round=.1)]
    floor = [bx("floor", -a+.10, a-.10, .18, .235, -a+.10, a-.10, R_, round=.2)] + [rod(f"rib{k}", [-a+.14, .228, x], [a-.14, .228, x], .032, R_, round_=1) for k, x in enumerate((-.34, -.17, 0, .17, .34))]
    posts, trim, roofs, rails = [], [], [], []
    for k, (x, z) in enumerate(((-a, -a), (a, -a), (-a, a), (a, a))):
        posts += [lathe(f"post{k}", [x, 0, z], [[.14, .02], [.165, .10], [.14, .28], [.125, .50], [.14, .72], [.125, .98], [.13, 1.08]], B)]
        trim += [torus(f"c{k}", [x, 1.11, z], .105, .060, Y), lathe(f"neck{k}", [x, 0, z], [[.13, 1.12], [.11, 1.24]], Y), torus(f"f{k}", [x, .30, z], .115, .050, Y)]
        roofs += [torus(f"brim{k}", [x, 1.25, z], .120, .055, R_), lathe(f"roof{k}", [x, 0, z], [[.165, 1.24], [.125, 1.38], [.06, 1.56], [.022, 1.66]], R_), ball(f"tip{k}", [x, 1.655, z], .07, R_)]
    for k, (p, q) in enumerate((((-a, -a), (a, -a)), ((-a, a), (a, a)), ((-a, -a), (-a, a)), ((a, -a), (a, a)))):
        m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        rails.append(spl(f"top{k}", [[p[0], 1.04, p[1], .080], [m[0], 1.10, m[1], .080], [q[0], 1.04, q[1], .080]], Y))
        if k in (0, 2): rails.append(spl(f"mid{k}", [[p[0], .62, p[1], .055], [m[0], .60, m[1], .055], [q[0], .62, q[1], .055]], Y))
    slides, stripes = [], []
    for n, yaw in (("front", 0), ("side", 90)):
        ramp = [grp("bed", [box("slope", [0, .13, a+.26], [.50, .12, .50], R_, rotate=[22, 0, 0], round=.4)]),
                box("block", [0, .06, a+.26], [.50, .12, .46], B, round=.4)]
        sides = [spl(f"side{s}", [[s*.25, .29, a+.04, .062], [s*.26, .20, a+.27, .058], [s*.26, .10, a+.49, .062]], R_) for s in (-1, 1)]
        lanes = [box(f"lane{s}", [s*.085, .185, a+.265], [.075, .03, .46], Y, rotate=[22, 0, 0], round=.5) for s in (-1, 1)]
        slides.append(grp(n, ramp[1:]+ramp[:1]+sides, rotate=[0, yaw, 0])); stripes.append(grp(n+"_s", lanes, rotate=[0, yaw, 0]))
    return "Inflatable castle: fat blue base and posts, yellow rails, red pointed roofs, two slides", [layer("Plastic", "plastic", base+posts, hollow=True, rough=.3),
            layer("Plastic_red", "plastic", floor+roofs+slides, hollow=True, rough=.3), layer("Plastic_yellow", "plastic", trim+rails+stripes, hollow=True, rough=.3)], {"setting": ["garden", "playground"]}


@piece("kiddie_pool")
def kiddie_pool():
    # inflatable pool 1.22 m across, 31 cm high, three rings, dry
    rings = [torus(n, [0, y, 0], .552, .058, c) for n, y, c in (("low", .058, "#48a8e0"), ("mid", .155, "#f6cc3c"), ("top", .252, "#ee78ac"))]
    floor = [cyl("floor", [0, .022, 0], .55, .036, "#6cc4e8", round=.4)]
    for k, R in enumerate((.14, .30)): floor.append(torus(f"wave{k}", [0, .040, 0], R, .008, "#a4dcf2"))
    floor.append(cyl("seamring", [0, .040, 0], .05, .012, "#a4dcf2", round=.5))
    valve = [cyl("valve", [0, .252, -.608], .016, .022, "#f4f2ea", axis="z", round=.3)]
    return "Paddling pool: three fat inflated rings and a printed floor, dry", [layer("Plastic", "plastic", rings+valve, hollow=True, rough=.25), layer("Plastic_floor", "plastic", floor, rough=.3)], {
        "setting": ["garden"], "sockets": {"water": {"for": "water", "at": [0, .21, 0], "size": .99}}}


@piece("sand_toys")
def sand_toys():
    # bucket 18 cm across and 18 cm high, spade standing in it, rake and two star moulds in front; about 36 x 30 x 30 cm
    O, G, B, Y = "#ee8426", "#7cbc3c", "#2f8cd4", "#f4c230"
    bx0, bz0 = 0, -.05
    bucket = [shell("pail", [[.062, 0], [.068, .008], [.090, .172]], .006, O, at=[bx0, 0, bz0]), torus("lip", [bx0, .172, bz0], .090, .0062, O), torus("foot", [bx0, .012, bz0], .0690, .004, O),
              ball("ear_r", [.090, .155, bz0], [.020, .03, .034], O), ball("ear_l", [-.090, .155, bz0], [.020, .03, .034], O)]
    bail = [bent("bail", [(-.096, .155, bz0), (-.105, .12, -.01), (-.075, .075, .034), (0, .062, .040), (.075, .075, .034), (.105, .12, -.01), (.096, .155, bz0)], .0055, G, f=.03)]
    spade = [rod("shaft", [.012, .035, -.06], [.075, .235, -.07], .0095, B, round_=1),
             grp("blade", [box("b", [0, 0, 0], [.065, .082, .010], B, round=.4)], at=[.012, .046, -.06], rotate=[0, 0, -18]),
             grp("grip", [rod("l", [0, -.004, 0], [-.030, .046, 0], .0085, B, round_=1), rod("r", [0, -.004, 0], [.030, .046, 0], .0085, B, round_=1), rod("t", [-.030, .046, 0], [.030, .046, 0], .0095, B, round_=1)], at=[.075, .235, -.07], rotate=[0, 0, -18])]
    rake = [grp("rake", [torus("loop", [0, .008, -.092], .022, .0075, Y), rod("shaft", [0, .008, -.070], [0, .009, .020], .0085, Y, round_=1),
                         bx("head", -.048, .048, .002, .018, .012, .038, Y, round=.4),
                         *[rod(f"tine{k}", [x, .008, .032], [x*1.08, .007, .072], .0075, Y, round_=1) for k, x in enumerate((-.039, -.013, .013, .039))]], at=[-.095, 0, .085], rotate=[0, -12, 0])]
    def star(n, at, c, R, yaw, h=.034):
        def body(m, r, y0, y1, mode="add"):
            kids = [cyl("hub", [0, (y0+y1)/2, 0], r*.50, y1-y0, c)]
            kids += [grp(f"arm{k}", [grp("flat", [poly("a", [(-r*.46, r*.12), (r*.46, r*.12), (0, r)], y0, y1, c)], rotate=[-90, 0, 0])], rotate=[0, 72*k, 0]) for k in range(5)]
            return grp(m, kids, mode=mode)
        return grp(n, [body("out", R, 0, h), body("in", R*.66, h*.45, h+.02, "sub")], at=at, rotate=[0, yaw, 0])
    moulds_b = [star("blue_star", [.090, 0, .012], B, .060, 20)]
    moulds_o = [star("orange_star", [.048, 0, .095], "#f29a38", .068, -8)]
    return "Sand toys: empty bucket with a spade in it, a rake and two star moulds", [layer("Plastic", "plastic", bucket, hollow=True), layer("Plastic_bail", "plastic", bail),
            layer("Plastic_spade", "plastic", spade), layer("Plastic_rake", "plastic", rake), layer("Plastic_blue", "plastic", moulds_b, hollow=True), layer("Plastic_orange", "plastic", moulds_o, hollow=True)], {"setting": ["garden", "playground"]}


@piece("frisbee_disc_glow")
def frisbee():
    # 27 cm disc, 3.6 cm high, pale glow-in-the-dark plastic, hollow below a rounded rim; unlit
    G, L = "#b6f4c8", "#effff0"
    disc = [lathe("disc", [0, 0, 0], [[.127, 0], [.135, .007], [.134, .018], [.124, .027], [.100, .032], [.060, .036], [.001, .038]], G),
            lathe("under", [0, 0, 0], [[.121, -.01], [.123, .008], [.114, .019], [.095, .025], [.001, .030]], G, mode="sub")]
    marks = [torus("ring", [0, .0342, 0], .077, .0032, L), cyl("centre", [0, .0366, 0], .034, .003, L, round=.5)]
    return "Glow frisbee: pale green disc with a rounded rim and light rings", [layer("Plastic", "plastic", disc, rough=.3), layer("Plastic_ring", "plastic", marks, rough=.25)], {"mount": "surface", "setting": ["garden", "playground"]}


@piece("tricycle")
def tricycle():
    # child's tricycle 64 cm high, 67 cm long; front wheel 30 cm, rear wheels 20 cm
    R_, CH, BL, CR = "#b8242c", "#cfd3d6", "#232326", "#efe6cc"
    fz, fy, rz, ry, rx = .21, .150, -.21, .100, .185
    def wheel(x, y, z, R, t):
        tyre = [torus("tyre", [x, y, z], R-t, t, BL, axis="x")]
        disc = [cyl("disc", [x, y, z], R-t*1.75, t*1.1, CR, axis="x", round=.2), torus("rim", [x, y, z], R-t*2.1, t*.34, CR, axis="x") | {}]
        hub = [cyl("hub", [x, y, z], R*.20, t*2.3, R_, axis="x", round=.35)]
        return tyre, disc, hub
    t1, d1, h1 = wheel(0, fy, fz, .150, .022)
    # cranks and pedals turn with the front wheel
    cranks, pedals = [], []
    for s, dy, dz in ((1, -.055, .030), (-1, .055, -.030)):
        cranks += [rod(f"axle{s}", [0, fy, fz], [s*.060, fy, fz], .008, CH), rod(f"crank{s}", [s*.058, fy, fz], [s*.058, fy+dy, fz+dz], .008, CH, round_=1),
                   rod(f"pin{s}", [s*.056, fy+dy, fz+dz], [s*.11, fy+dy, fz+dz], .0065, CH)]
        pedals.append(bx(f"pedal{s}", s*.095-.030, s*.095+.030, fy+dy-.011, fy+dy+.011, fz+dz-.020, fz+dz+.020, R_, round=.3))
    W1 = [layer("Rubber_wheel_1", "rubber", t1), layer("Plastic_wheel_1", "plastic", d1+pedals), layer("Steel_wheel_1", "steel", h1+cranks, finish="painted")]
    rear = []
    for n, x in ((2, -rx), (3, rx)):
        t, d, h = wheel(x, ry, rz, .100, .020)
        h.append(cyl("cap", [x+(.024 if x > 0 else -.024), ry, rz], .010, .012, CH, axis="x", round=.4))
        rear += [layer(f"Rubber_wheel_{n}", "rubber", t), layer(f"Plastic_wheel_{n}", "plastic", d), layer(f"Steel_wheel_{n}", "steel", h, finish="painted")]
    # steering axis from the front hub up and back
    on = lambda y: (0, y, fz-(y-fy)*.30)
    fork = [rod(f"blade{s}", [s*.036, fy, fz], [s*.036, .318, on(.318)[2]], .010, R_, round_=1) for s in (-1, 1)]
    fork += [rod("crown", [-.042, .322, on(.322)[2]], [.042, .322, on(.322)[2]], .014, R_, round_=1), rod("steerer", on(.32), on(.455), .012, R_)]
    fender = grp("fender", [cyl("out", [0, fy, fz], .170, .056, R_, axis="x"), cyl("in", [0, fy, fz], .157, .2, R_, axis="x", mode="sub"),
                            box("keep", [0, fy+.20, fz-.015], [.1, .12, .22], R_, rotate=[-16, 0, 0], mode="intersect")])
    fork.append(fender)
    top = on(.50)
    bar = [rod("stem", on(.44), top, .0095, CH, round_=1),
           bent("bars", [(-.215, .615, .060), (-.125, .605, .085), (-.070, .505, top[2]), (.070, .505, top[2]), (.125, .605, .085), (.215, .615, .060)], .0095, CH, f=.035),
           rod("clamp", [-.022, .505, top[2]], [.022, .505, top[2]], .016, CH, round_=.4)]
    grips = []
    for s in (-1, 1):
        grips += [rod(f"grip{s}", [s*.165, .6095, .0738], [s*.230, .617, .0565], .0155, R_, round_=.6), ball(f"flange{s}", [s*.168, .610, .073], [.014, .042, .042], R_)]
    frame = [rod("head", on(.335), on(.435), .022, R_, round_=.3),
             bent("spine", [on(.385), (0, .285, .075), (0, .215, -.02), (0, .200, -.09), (0, .105, rz)], .018, R_, f=.06),
             rod("axle", [-rx, ry, rz], [rx, ry, rz], .011, R_),
             bx("deck", -.135, .135, ry+.004, ry+.022, rz-.055, rz+.018, R_, round=.35),
             rod("brace", [0, .11, rz+.01], [0, .215, -.02], .011, R_, round_=1),
             rod("seatpost", [0, .205, -.055], [0, .335, -.075], .012, R_, round_=1)]
    seat = [spl("saddle", [[0, .350, -.145, .040], [0, .352, -.085, .034], [0, .352, .005, .016]], R_),
            box("pan", [0, .336, -.09], [.05, .02, .09], R_, round=.6)]
    pad = [ball("top", [0, .378, -.100], [.058, .030, .11], "#f2ede0")]
    steer = ["Steel_fork", "Steel_bar", "Rubber_grip"]
    layers = [layer("Steel", "steel", frame, finish="painted", rough=.3), layer("Plastic_seat", "plastic", seat), layer("Plastic_pad", "plastic", pad),
              layer("Steel_fork", "steel", fork, finish="painted", rough=.3), layer("Steel_bar", "stainless_steel", bar), layer("Rubber_grip", "rubber", grips, rough=.5), *W1, *rear]
    parts = {"steer": part(steer, "hinge", on(.385), [0, .9578, -.2873]),
             "wheel_1": part(["Rubber_wheel_1", "Plastic_wheel_1", "Steel_wheel_1"], "spin", [0, fy, fz], [1, 0, 0], on="steer")}
    for n, x in ((2, -rx), (3, rx)): parts[f"wheel_{n}"] = part([f"Rubber_wheel_{n}", f"Plastic_wheel_{n}", f"Steel_wheel_{n}"], "spin", [x, ry, rz], [1, 0, 0])
    return "Tricycle: red frame, big front wheel with pedals and fender, chrome handlebar, saddle and step deck", layers, {"setting": ["home", "garden"], "parts": parts}


run(__file__)
