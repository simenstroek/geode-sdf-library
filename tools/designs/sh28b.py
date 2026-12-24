# SH28 part 2 (run through sh28.py, which execs this file).

# ------------------------------------------------------------------ gourd
@design("containers/gourd_bottle")
def gourd_bottle():
    f = nspline([(0, .045), (.012, .064), (.045, .085), (.075, .088), (.11, .074), (.14, .046), (.155, .034), (.17, .042), (.195, .056), (.215, .054), (.24, .036), (.262, .020), (.285, .016)])
    C = "#d39a45"
    body = [ball("low", [0, .08, 0], [.176, .168, .176], C), ball("up", [0, .197, 0], [.114, .108, .114], C, blend=.022),
            sp("neck", [(0, .14, 0, .03), (0, .19, 0, .028), (0, .245, 0, .022), (0, .272, 0, .0165), (0, .278, 0, .016)], C, blend=.03),
            box("flat", [0, -.092, 0], [.3, .2, .3], C, mode="sub"), cyl("mouth", [0, .29, 0], .009, .05, "#6a451c", mode="sub")]
    stop = [cyl("plug", [0, .277, 0], .0085, .022, "#7a5428"), cyl("lip", [0, .29, 0], .017, .012, "#9a7430", round=.4),
            sp("stem", [(0, .29, 0, .011), (.003, .308, 0, .009), (.012, .324, 0, .0075), (.026, .334, 0, .007)], "#9a7430")]
    R = "#a82a22"
    cord = [grp("waist", [torus("a", (0, y, 0), (1, 0, 0), (0, 0, 1), .0445, .0048, R, k=18) for y in (.152, .163)]),
            torus("neck", (0, .262, 0), (1, 0, 0), (0, 0, 1), .022, .0048, R),
            ball("knot", [.053, .157, .01], [.026, .024, .024], "#86190f"),
            sp("run", [(.022, .262, .004, .0042), (.05, .235, .012, .0042), (.064, .19, .014, .0042), (.047, .157, .012, .0042)], R),
            grp("loop", [sp("l", [(.047, .155, .01, .0042), (.082, .14, .03, .0042), (.078, .108, .035, .0042), (.058, .13, .035, .0042), (.047, .155, .012, .0042)], R)]),
            sp("tail1", [(.048, .15, .012, .0042), (.085, .115, .02, .0042), (.098, .07, .025, .0042), (.108, .04, .03, .0042)], R),
            sp("tail2", [(.046, .15, .016, .0042), (.068, .10, .055, .0042), (.098, .05, .055, .0042), (.096, .02, .06, .0042)], R),
            grp("tips", [ball("t", [.109, .032, .031], [.018, .026, .018], "#86190f"), ball("t2", [.096, .016, .061], [.018, .024, .018], "#86190f")])]
    about = "Mass: one turned double-bulb calabash, neck opened. Added: a wooden stopper with the curled stem, red cord wound at the waist and neck with a knot, loop and two tails."
    return about, tags("gourd", ["calabash", "gourd bottle", "hulu", "wine gourd", "water flask"], "ground",
                       {"Gourd": M("wood", hollow=True), "Silk": M("silk"), "Wood_stopper": M("lumber")}, parts={"stopper": part(["Wood_stopper"])}, setting=["home", "town"]), \
        [L("Gourd", body, .3), L("Silk", cord, .7), L("Wood_stopper", stop, .5)]

# ------------------------------------------------------------------ oil lamp
@design("lighting/lamp_oil_glass")
def lamp_oil_glass():
    f = nspline([(0, .085), (.012, .086), (.026, .062), (.05, .03), (.08, .022), (.095, .028), (.11, .06), (.13, .083), (.15, .085), (.165, .07), (.18, .045), (.19, .04)])
    brass = [lathe("body", [0, 0, 0], [[r4(f(y)), r4(y)] for y in [0, .008, .014, .024, .036, .05, .066, .082, .095, .106, .118, .13, .142, .153, .165, .176, .19]], BR),
             grp("mouldings", [ring("m", y-.004, y+.004, f(y)+.006, f(y)-.012, BR_L, round=.6) for y in (.007, .026, .08, .142)]),
             cyl("collar", [0, .196, 0], .048, .016, BR_L, round=.3), cyl("burner", [0, .212, 0], .036, .022, BR, round=.2),
             grp("vents", [box("v", [0, .212, 0], [.008, .012, .02], BR_D, mode="sub", repeat=rad(14, .036))]),
             cyl("wick_tube", [0, .232, 0], .011, .026, BR_D), cyl("key_stem", [.045, .207, 0], .006, .045, BR_D, axis="x"), cyl("key", [.07, .207, 0], .016, .008, BR_L, axis="x", round=.3),
             grp("handle", [sp("s", [(.07, .158, 0, .007), (.11, .16, 0, .007), (.128, .185, 0, .007), (.118, .208, 0, .007), (.102, .204, 0, .0065), (.104, .192, 0, .006)], BR_L),
                            sp("s2", [(.11, .16, 0, .007), (.104, .132, 0, .007), (.08, .118, 0, .007)], BR_L)], mirror="x")]
    wick = [box("wick", [0, .249, 0], [.014, .018, .007], "#d9cfb4", round=.2)]
    g = nspline([(.20, .037), (.225, .045), (.255, .057), (.285, .05), (.32, .03), (.36, .027), (.40, .03)])
    ys = [.20, .212, .225, .24, .255, .27, .285, .30, .315, .33, .35, .375, .40]
    glass = [grp("chimney", [lathe("o", [0, 0, 0], [[r4(g(y)), y] for y in ys], "#cfe4e6"), lathe("i", [0, 0, 0], [[r4(g(y)-.0042), y] for y in ys], "#cfe4e6", mode="sub"),
                             cyl("top", [0, .4, 0], .0245, .08, "#cfe4e6", mode="sub"), cyl("bot", [0, .2, 0], .031, .03, "#cfe4e6", mode="sub")]), ring("lip", .394, .402, .032, .0245, "#e4f0f0")]
    about = "Mass: a turned brass foot, stem and oil font. Added: mouldings, two scrolled handles, burner with vent slots, wick key and wick, and a hollow glass chimney as a loose part; flame socket on the wick."
    return about, tags("lamp", ["oil lamp", "kerosene lamp", "brass lamp", "hurricane lamp"], "surface",
                       {"Brass": M("brass", "polished", hollow=True), "Cloth": M("cotton"), "Glass": M("glass")}, contents=["oil"], parts={"chimney": part(["Glass"])},
                       sockets={"flame": {"for": "fire", "at": [0, .258, 0], "size": .018}}, setting=["home"]), [L("Brass", brass, .28, 1), L("Cloth", wick, .9), L("Glass", glass, .08)]

# ------------------------------------------------------------------ firecrackers
@design("decor/firecrackers")
def firecrackers():
    R, G, RD = "#c22b1e", "#d9ad42", "#8a1a12"
    def cracker(x, y, z, ax, az, r=.019, ln=.092):
        d = (sn(ax), -cs(ax), sn(az)*.5); n = math.sqrt(sum(v*v for v in d)); d = [v/n for v in d]
        a = (x, y, z); at = lambda s: tuple(p+q*s for p, q in zip(a, d))
        return (rod("body", at(.006), at(ln), r, R, .25), [rod("c0", at(ln-.014), at(ln+.001), r+.002, G, .2), rod("c1", at(.012), at(.022), r+.002, G, .2)], rod("fuse", (x*.1, y+.012, z*.1), at(.012), .0065, "#b89c66"))
    reds, golds, fuses = [], [], []
    n = 9
    for i in range(n):
        y = .485-i*.043
        for s in (-1, 1):
            for dz, yy, zz, ang in ((0, 0, .004, 62), (1, -.021, -.004, 38)):
                c = cracker(s*.018, y+yy, (.02 if dz == 0 else -.022)*(1 if i % 2 else .6), s*ang, (18 if dz == 0 else -22), .018)
                reds.append(c[0]); golds += c[1]; fuses.append(c[2])
    c = cracker(0, .125, 0, 0, 0, .033, .12); reds.append(c[0]); golds += c[1]
    reds += [cyl("head", [0, .545, 0], .06, .026, R, axis="z", round=.3)]
    golds += [grp("roundel", [cyl("o", [0, 0, 0], .066, .016, G, axis="z", round=.2), cyl("i", [0, 0, 0], .052, .1, G, axis="z", mode="sub")], at=[0, .545, 0]),
              box("diamond", [0, .545, .014], [.036, .036, .008], G, rotate=[0, 0, 45]), box("diamond_b", [0, .545, -.014], [.036, .036, .008], G, rotate=[0, 0, 45])]
    fuses += [rod("core", (0, .12, 0), (0, .53, 0), .011, "#8a6a3a"), torus("loop", (0, .625, 0), (1, 0, 0), (0, 1, 0), .022, .0075, RD),
              rod("hang", (0, .565, 0), (0, .61, 0), .008, RD), rod("tail", (0, .012, 0), (0, .02, 0), .007, "#b89c66")]
    fuses.pop()
    end = [lathe("tassel", [0, 0, 0], [[.028, .0], [.024, .03], [.012, .06], [.008, .075]], "#d9ad42"), box("cuts", [0, .02, 0], [.005, .06, .02], RD, mode="sub", repeat=rad(8, .027))]
    end = [grp("tassel", [lathe("t", [0, 0, 0], [[.03, .0], [.026, .018], [.012, .036], [.009, .05]], G), box("cuts", [0, .012, 0], [.006, .036, .02], "#9a7526", mode="sub", repeat=rad(8, .029))])]
    golds += end; fuses.append(rod("tl", (0, .045, 0), (0, .075, 0), .008, RD))
    about = "Mass: a braided cord hung from a gilt roundel with a loop. Repeats: nine tiers of paired red paper crackers splayed on two planes, each with gilt bands and a fuse into the cord; one big cracker and a tassel at the bottom."
    return about, tags("firecracker", ["firecrackers", "fireworks", "new year decoration", "string of crackers"], "ceiling",
                       {"Paper": M("paper", "painted", hollow=True), "Gilt": M("paper", "gilded"), "Rope": M("rope")}, contents=["gunpowder"], setting=["town"]), [L("Paper", reds, .7), L("Gilt", golds, .45, .5), L("Rope", fuses, .85)]

# ------------------------------------------------------------------ swallow kite
@design("toys/kite_swallow")
def kite_swallow():
    INK, CRE, RD, BL, YE = "#384a66", "#efe3c4", "#c4392b", "#2f79a8", "#e0ad34"
    cy = .56
    def mir(n, pts, c, t, z=0): return grp(n, [flat(n, pts, c, t, z)], mirror="x")
    def disc(n, x, y, r, c, z, t=.012, **k): return cyl(n, [x, y, z], r, t, c, axis="z", **k)
    base = [mir("wing", [(.0, cy+.05, .10), (.13, cy+.09, .10), (.27, cy+.11, .085), (.39, cy+.10, .065), (.47, cy+.075, .038), (.515, cy+.04, .012)], INK, .018),
            mir("tail", [(.02, cy-.10, .07), (.09, cy-.24, .065), (.17, cy-.38, .06), (.235, cy-.50, .034), (.262, cy-.56, .01)], INK, .016),
            flat("body", [(0, cy+.10, .075), (0, cy-.02, .085), (0, cy-.13, .075)], INK, .02),
            disc("head", 0, cy+.21, .105, INK, 0, .021)]
    Z = .012
    white = [mir("brow", [(.015, cy+.245, .022), (.05, cy+.262, .026), (.082, cy+.235, .014)], CRE, .012, Z),
             grp("eyes", [disc("e", .045, cy+.205, .036, CRE, Z, .014)], mirror="x"),
             mir("wing_tips", [(.36, cy+.095, .042), (.42, cy+.085, .03), (.475, cy+.065, .012)], CRE, .012, Z),
             disc("belly", 0, cy-.04, .065, CRE, Z),
             mir("tail_bar", [(.165, cy-.37, .036), (.20, cy-.43, .032)], CRE, .012, Z)]
    pup = [grp("pupil", [disc("p", .045, cy+.202, .019, "#14141a", .02, .012)], mirror="x"), mir("tail_line", [(.04, cy-.14, .014), (.09, cy-.235, .012), (.125, cy-.30, .01)], "#14141a", .012, Z)]
    red = [flat("beak", [(0, cy+.185, .022), (0, cy+.155, .016), (0, cy+.128, .01)], RD, .012, .016),
           mir("wing_band", [(.13, cy+.135, .030), (.21, cy+.15, .026), (.30, cy+.155, .012)], RD, .012, Z),
           grp("flower", [disc("f", 0, cy-.04, .028, RD, .018, .012), box("petal", [0, cy-.04, .018], [.024, .024, .01], RD, round=.9, repeat=rad(5, .045, "z"))]),
           mir("tail_flower", [(.13, cy-.305, .026), (.145, cy-.33, .026)], RD, .012, Z)]
    blue = [mir("feather", [(.14, cy+.065, .024), (.25, cy+.085, .022), (.35, cy+.085, .012)], BL, .012, Z),
            mir("feather2", [(.11, cy+.015, .022), (.21, cy+.035, .018), (.29, cy+.048, .01)], BL, .012, Z),
            grp("shoulder", [disc("s", .085, cy+.09, .048, BL, .011)], mirror="x"), mir("tail_tip", [(.215, cy-.47, .026), (.25, cy-.54, .012)], BL, .012, Z)]
    yel = [grp("shoulder_dot", [disc("d", .085, cy+.09, .027, YE, .016, .014)], mirror="x"), disc("flower_heart", 0, cy-.04, .016, YE, .025, .012),
           mir("neck", [(.0, cy+.095, .018), (.05, cy+.10, .018), (.08, cy+.12, .012)], YE, .012, Z)]
    frame = [rod("spine", (0, cy-.14, -.015), (0, cy+.30, -.015), .011, BAM), grp("half", [
                sp("spar", [(x, y, -.015, .011) for x, y in ((0, cy+.075), (.14, cy+.105), (.28, cy+.12), (.40, cy+.11), (.50, cy+.055))], BAM),
                sp("leg", [(x, y, -.014, .010) for x, y in ((0, cy-.03), (.07, cy-.20), (.16, cy-.37), (.255, cy-.545))], BAM),
                sp("face", [(x, y, -.015, .009) for x, y in ((0, cy+.305), (.075, cy+.28), (.095, cy+.21), (.06, cy+.14), (0, cy+.115))], BAM)], mirror="x")]
    low = cy-.57
    mv = lambda n, s: [grp(n, s, at=P(0, -low, 0))]
    about = "Mass: a flat swallow of stretched paper, broad swept wings, round head and a deeply forked tail. Added: raised colour fields (eyes, brows, beak, feathers, belly flower) in layers of their own and a split-bamboo frame behind."
    return about, tags("kite", ["swallow kite", "chinese kite", "paper kite"], "held",
                       {"Paper": M("paper", "painted"), "Paper_white": M("paper"), "Paper_black": M("paper", "painted"), "Paper_red": M("paper", "painted"), "Paper_blue": M("paper", "painted"), "Paper_yellow": M("paper", "painted"), "Bamboo": M("bamboo")},
                       setting=["town"]), [L("Paper", mv("paper", base), .7), L("Paper_white", mv("white", white), .7), L("Paper_black", mv("pupils", pup), .6), L("Paper_red", mv("red", red), .65),
                                           L("Paper_blue", mv("blue", blue), .65), L("Paper_yellow", mv("yellow", yel), .65), L("Bamboo", mv("frame", frame), .6)]

# ------------------------------------------------------------------ penjing
@design("garden/bonsai_penjing")
def bonsai_penjing():
    PT, PD = "#2f5c78", "#1f3f55"
    pot = [grp("tray", [box("o", [0, .065, 0], [.52, .07, .32], PT, round=.12), box("i", [0, .095, 0], [.465, .07, .265], PD, mode="sub", round=.08),
                        box("panel", [0, .062, .165], [.40, .032, .016], PD, mode="sub", mirror="z"), box("panel_s", [.265, .062, 0], [.016, .032, .21], PD, mode="sub", mirror="x")]),
           box("rim", [0, .1, .147], [.545, .018, .042], PT, round=.4, mirror="z"), box("rim_s", [.252, .1, 0], [.042, .018, .336], PT, round=.4, mirror="x"),
           grp("feet", [box("f", [.19, .016, .10], [.075, .034, .06], PD, round=.25)], mirror="xz")]
    soil = [box("bed", [0, .072, 0], [.47, .03, .27], "#57402a", round=.3), ball("mound", [-.08, .085, 0], [.24, .065, .18], "#57402a", blend=.02)]
    rock = [grp("rock", [ball("a", [.14, .125, .02], [.12, .13, .10], "#8b877c"), ball("b", [.18, .10, .05], [.08, .07, .08], "#8b877c", blend=.01),
                         box("c1", [.20, .20, .02], [.12, .09, .2], "#6f6c63", mode="sub", rotate=[0, 0, -32]), box("c2", [.07, .19, .06], [.1, .08, .2], "#6f6c63", mode="sub", rotate=[20, 0, 40]),
                         box("c3", [.14, .13, .11], [.2, .2, .08], "#6f6c63", mode="sub", rotate=[-18, 25, 0])])]
    B_ = "#6b4a33"
    tr = [sp("trunk", [(-.09, .075, 0, .045), (-.10, .13, .005, .033), (-.045, .19, .012, .028), (-.075, .26, 0, .024), (-.03, .33, -.008, .02), (.02, .37, 0, .016), (.035, .42, .005, .012)], B_, blend=.008),
          grp("roots", [sp("r1", [(-.095, .11, 0, .022), (-.15, .082, .03, .013), (-.19, .074, .05, .008)], B_), sp("r2", [(-.09, .11, 0, .022), (-.05, .082, .045, .013), (-.01, .072, .08, .008)], B_),
                         sp("r3", [(-.095, .11, 0, .022), (-.11, .08, -.05, .012), (-.14, .074, -.08, .008)], B_)]),
          sp("br1", [(-.055, .20, .01, .02), (-.13, .235, .01, .014), (-.20, .225, .02, .01)], B_), sp("br2", [(-.065, .28, 0, .017), (.035, .275, .01, .012), (.14, .30, .02, .009)], B_),
          sp("br3", [(-.04, .325, 0, .014), (-.11, .37, -.03, .01)], B_), sp("br4", [(-.05, .24, -.005, .014), (-.02, .29, -.07, .009)], B_)]
    G1, G2, G3 = "#3f6b35", "#568342", "#6d9a4c"
    def pad(n, x, y, z, a, b, c, col, hi):
        kids = [ball("core", [0, 0, 0], [a, b, c], col)]
        for i in range(8):
            t = i*45+12; kids.append(ball(f"l{i}", P(.40*a*cs(t), .06*b*(i % 2), .40*c*sn(t)), P(.38*a, .72*b, .40*c), col if i % 2 else hi, blend=.008))
        for i in range(4):
            t = i*90+40; kids.append(ball(f"t{i}", P(.20*a*cs(t), .36*b, .20*c*sn(t)), P(.34*a, .56*b, .36*c), hi, blend=.008))
        kids.append(box("flat", [0, -b*.5-.004, 0], [a*1.4, b*.55, c*1.4], "#33552c", mode="sub"))
        return grp(n, kids, at=P(x, y, z))
    leaves = [pad("p_low", -.21, .245, .02, .18, .075, .15, G1, G2), pad("p_right", .15, .32, .02, .20, .08, .16, G1, G2), pad("p_top", .035, .445, 0, .23, .10, .18, G2, G3),
              pad("p_left", -.13, .39, -.035, .15, .07, .13, G1, G2), pad("p_back", -.015, .31, -.085, .13, .065, .11, G1, G2)]
    about = "Mass: a shallow glazed tray on four feet with soil. Added: a faceted rock, a twisting trunk with surface roots and four branches, five flat lumpy foliage pads."
    return about, tags("bonsai", ["penjing", "miniature tree", "potted tree", "pine tree", "plant"], "surface",
                       {"Ceramic": M("porcelain", "glazed", hollow=True) , "Soil": M("soil"), "Stone": M("stone"), "Wood": M("wood"), "Leaf": M("leaf")}, setting=["home", "garden"] if False else ["home"]), \
        [L("Ceramic", pot, .25), L("Soil", soil, .95), L("Stone", rock, .9), L("Wood", tr, .85), L("Leaf", leaves, .85)]

# ------------------------------------------------------------------ mahjong
@design("games/mahjong_tiles")
def mahjong_tiles():
    IV, GR = "#ede3c8", "#2e7d55"; RD, GN, BU = "#b8322a", "#22744a", "#24558f"
    w, h, t = .06, .082, .044
    ivory, back, red, green, blue = [], [], [], [], []
    col = {"r": red, "g": green, "b": blue}; hexc = {"r": RD, "g": GN, "b": BU}
    def tile(n, at, rot, face=None):
        # local frame: face towards +z, back towards -z
        ivory.append(grp(n, [box("i", [0, 0, t*.17], [w, h, t*.66], IV, round=.12)], at=P(*at), rotate=rot))
        back.append(grp(n+"b", [box("g", [0, 0, -t*.31], [w, h, t*.38], GR, round=.2)], at=P(*at), rotate=rot))
        if face:
            kind, c, spots = face
            for q, (x, y, cc) in enumerate(spots):
                sh = [cyl("o", [x, y, t/2+.001], .0095 if len(spots) > 1 else .022, .005, hexc[cc], axis="z")] if kind == "dot" else [box("s", [x, y, t/2+.001], [.0095, .027, .005], hexc[cc], round=.6), box("k", [x, y, t/2+.001], [.015, .006, .005], hexc[cc], round=.5)]
                if kind == "dot" and len(spots) == 1: sh = [grp("ringdot", [cyl("o", [0, 0, 0], .023, .005, hexc[cc], axis="z"), cyl("i", [0, 0, 0], .015, .1, hexc[cc], axis="z", mode="sub")], at=[x, y, t/2+.001]), cyl("m", [x, y, t/2+.001], .008, .005, hexc[cc], axis="z")]
                col[cc].append(grp(f"{n}s{q}", sh, at=P(*at), rotate=rot))
    for i in range(7):
        x = (i-3)*(w+.0005)
        for j in range(2):
            tile(f"wall{i}{j}", (x, t/2+j*(t-.0005), -.05), [90, 0, 0])
    d5 = ("dot", 0, [(-.015, .022, "b"), (.015, .022, "g"), (0, 0, "r"), (-.015, -.022, "g"), (.015, -.022, "b")])
    d1 = ("dot", 0, [(0, 0, "r")])
    d3 = ("dot", 0, [(.015, .023, "b"), (0, 0, "r"), (-.015, -.023, "g")])
    b3 = ("bar", 0, [(0, .019, "g"), (-.015, -.019, "b"), (.015, -.019, "g")])
    b5 = ("bar", 0, [(-.016, .019, "g"), (.016, .019, "b"), (0, 0, "r"), (-.016, -.019, "b"), (.016, -.019, "g")])
    # standing loose tiles leaning against the front of the wall, and two lying face up
    tile("s1", (-.155, h/2, -.012+.022), [-4, 8, 0], d5)
    tile("s2", (-.088, h/2, .016), [-3, -5, 0], b3)
    tile("f1", (-.008, t/2, .03), [-90, 0, 14], d1)
    tile("f2", (.055, t/2, .034), [-90, 0, -12], b5)
    tile("f3", (.118, t/2, .022), [-90, 0, 6], d3)
    about = "Mass: a wall of fourteen tiles face down, two high. Added: five loose tiles touching it, two standing and three face up, ivory faces on green bamboo backs with raised dots and bars."
    return about, tags("mahjong", ["mahjong tiles", "mah jong", "tiles", "gambling game"], "surface",
                       {"Ivory": M("bone"), "Bamboo": M("bamboo", "painted"), "Paint_red": M("bone", "painted"), "Paint_green": M("bone", "painted"), "Paint_blue": M("bone", "painted")}, scale=2, setting=["home", "tavern"]), \
        [L("Ivory", ivory, .3), L("Bamboo", back, .4), L("Paint_red", red, .4), L("Paint_green", green, .4), L("Paint_blue", blue, .4)]

# ------------------------------------------------------------------ go
@design("games/go_board")
def go_board():
    W, WD_, WL = "#c99a55", "#5a371f", "#d8ae6a"
    S_, top, sp_ = .40, .125, .042
    wood = [box("slab", [0, .09, 0], [S_, .07, S_], W, round=.06),
            box("band", [0, .068, S_/2], [S_-.05, .012, .012], "#a87c40", mode="sub", mirror="z"), box("band_s", [S_/2, .068, 0], [.012, .012, S_-.05], "#a87c40", mode="sub", mirror="x"),
            grp("foot", [lathe("f", [.14, 0, .14], [[.03, 0], [.038, .012], [.024, .028], [.034, .045], [.038, .06]], WD_)], mirror="xz")]
    lines = [box("x", [0, top, 0], [sp_*8+.006, .003, .0055], "#33200f", repeat=lin(1, 1, 9, 0, 0, sp_)),
             box("z", [0, top, 0], [.0055, .003, sp_*8+.006], "#33200f", repeat=lin(9, 1, 1, sp_, 0, 0)),
             grp("star", [cyl("s", [sp_*2, top, sp_*2], .0085, .004, "#33200f")], mirror="xz"), cyl("tengen", [0, top, 0], .0085, .004, "#33200f")]
    bowls, stones = [], {"b": [], "w": []}
    def bowl(s, z, k, c):
        x = s*.254
        bowls.append(grp(k, [lathe("o", [0, 0, 0], [[.042, 0], [.062, .012], [.072, .038], [.070, .062], [.058, .082], [.056, .086]], "#7a4426"),
                             cyl("in", [0, .085, 0], .048, .08, "#4a2815", round=.5, mode="sub"), ring("lip", .078, .09, .06, .047, "#93562f", round=.6)], at=P(x, 0, z)))
        col = "#1d1d22" if k == "black" else "#ece7da"
        heap = [ball("m", [x, .056, z], [.092, .032, .092], col)]
        for i, (dx, dz) in enumerate(((0, 0), (.025, .006), (-.022, .014), (.004, -.026), (-.02, -.016), (.02, -.02), (.008, .027))):
            heap.append(ball(f"s{i}", P(x+dx, .070+(.006 if i == 0 else 0), z+dz), [.028, .016, .028], col))
        stones[c] += heap
    bowl(-1, .09, "black", "b"); bowl(1, -.09, "white", "w")
    for c, pts in (("b", ((1, 1), (2, -1), (-1, -2), (0, 1), (-2, 2), (3, 0))), ("w", ((-1, 1), (1, -1), (0, -2), (2, 2), (-2, -1), (1, 2)))):
        for i, (a, b) in enumerate(pts):
            stones[c].append(ball(f"p{i}", P(a*sp_, top+.007, b*sp_), [.038, .019, .038], "#1d1d22" if c == "b" else "#ece7da"))
    about = "Mass: a thick square board on four turned feet. Added: raised grid lines with star points, stones in play, and a turned bowl heaped with black stones on one side and white on the other, touching the board."
    pl = {"Wood": M("lumber", "polished"), "Paint": M("lumber", "painted"), "Wood_bowls": M("lumber", "polished"), "Slate": M("stone", "polished"), "Shell": M("bone", "polished")}
    return about, tags("go_board", ["go game", "weiqi", "board game", "go stones"], "surface", pl, parts={"bowls": part(["Wood_bowls", "Slate", "Shell"])}, setting=["home"]), \
        [L("Wood", wood, .35), L("Paint", lines, .5), L("Wood_bowls", bowls, .3), L("Slate", stones["b"], .25), L("Shell", stones["w"], .25)]

# ------------------------------------------------------------------ knocker
@design("hardware/knocker_beast")
def knocker_beast():
    C, CL, CD = "#8a7038", "#ac9050", "#4f3f1d"
    cy = .215
    plate = [cyl("plate", [0, cy, .012], .128, .024, CD, axis="z", round=.25),
             grp("rim", [cyl("o", [0, 0, 0], .13, .03, C, axis="z", round=.4), cyl("i", [0, 0, 0], .108, .2, C, axis="z", mode="sub")], at=[0, cy, .016]),
             box("stud", [0, cy, .032], [.017, .017, .016], CL, round=.95, repeat=rad(14, .119, "z"))]
    mane = [grp("mane", [curl(f"c{i}", .087*cs(a), cy+.087*sn(a), .033, .024, a-90, 1, .0105, C, 1.0) for i, a in enumerate((-8, 28, 62, 118, 152, 188))])]
    face = [grp("head", [ball("skull", [0, cy+.012, .025], [.165, .155, .085], C),
                         ball("cheek", [.05, cy-.015, .048], [.074, .062, .062], C, blend=.012, mirror="x"),
                         ball("chin", [0, cy-.072, .038], [.09, .044, .056], C, blend=.012),
                         ball("eye_socket", [.035, cy+.022, .074], [.048, .038, .03], CD, mode="sub", mirror="x", blend=.006),
                         box("mouth", [0, cy-.043, .085], [.10, .038, .06], CD, mode="sub", round=.4)]),
            grp("brows", [sp("b", [(.006, cy+.032, .068, .012), (.028, cy+.052, .075, .016), (.058, cy+.058, .066, .013), (.08, cy+.04, .05, .008)], CL, blend=.008)], mirror="x"),
            grp("eyes", [ball("e", [.035, cy+.022, .061], [.034, .03, .028], CL), ball("pupil", [.035, cy+.022, .075], [.012, .014, .008], CD)], mirror="x"),
            sp("bridge", [(0, cy+.045, .062, .012), (0, cy+.01, .075, .014), (0, cy-.008, .088, .016)], C, blend=.012),
            grp("nose", [ball("tip", [0, cy-.008, .09], [.046, .032, .034], CL), ball("wing", [.022, cy-.014, .085], [.03, .026, .03], CL, blend=.006, mirror="x"),
                         ball("nostril", [.02, cy-.02, .1], [.012, .009, .012], CD, mode="sub", mirror="x")]),
            grp("lips", [sp("u", [(0, cy-.027, .086, .009), (.028, cy-.028, .084, .009), (.052, cy-.04, .07, .008)], C),
                         sp("l", [(0, cy-.066, .07, .009), (.03, cy-.064, .07, .009), (.052, cy-.048, .068, .008)], C)], mirror="x"),
            grp("teeth", [box("t", [.012, cy-.035, .071], [.015, .014, .012], CL, round=.3), box("t2", [.012, cy-.055, .064], [.015, .012, .012], CL, round=.3),
                          sp("fang", [(.036, cy-.03, .074, .008), (.036, cy-.048, .08, .0065), (.033, cy-.058, .08, .0035)], CL)], mirror="x"),
            grp("horns", [sp("h", [(.038, cy+.068, .045, .016), (.055, cy+.10, .048, .012), (.078, cy+.112, .042, .0075)], CL)], mirror="x"),
            grp("ears", [ball("e", [.092, cy+.052, .032], [.038, .056, .026], C, rotate=[0, 0, -35]), ball("in", [.095, cy+.055, .047], [.018, .032, .016], CD, mode="sub", rotate=[0, 0, -35])], mirror="x"),
            ball("forehead", [0, cy+.068, .056], [.026, .032, .022], CL)]
    ry = .10
    ringl = [torus("ring", (0, ry, .082), (1, 0, 0), (0, 1, 0), .09, .0105, CL, k=22)]
    about = "Mass: a round studded boss plate flat on the wall with a bold beast head on it: deep eye sockets, brows, snout, open jaws with teeth, horns, ears and mane curls. Added: a heavy ring hanging from the jaws as a swinging part."
    return about, tags("door_knocker", ["knocker", "beast mask", "door ring", "pushou", "lion head knocker"], "wall",
                       {"Bronze": M("bronze", hollow=True), "Bronze_ring": M("bronze")}, parts={"ring": part(["Bronze_ring"], "hinge", [0, cy-.045, .08], [1, 0, 0])}, setting=["town", "palace"]), \
        [L("Bronze", plate+mane+face, .35, 1), L("Bronze_ring", ringl, .3, 1)]

# ------------------------------------------------------------------ latch
@design("hardware/latch_brass_chinese")
def latch_brass_chinese():
    C, CL, CD = "#a88a44", "#caa95c", "#6a5424"
    cy = .10
    outline = lambda c, g, z, t: [box("mid", [0, cy, z], [.245+g, .15+g, t], c), grp("lobe_end", [cyl("e", [.128, cy, z], .048+g/2, t, c, axis="z")], mirror="x"),
                                  grp("corner", [cyl("c", [.105, cy+.064, z], .033+g/2, t, c, axis="z"), cyl("c2", [.105, cy-.064, z], .033+g/2, t, c, axis="z")], mirror="x"),
                                  grp("crest", [cyl("k", [0, cy+.068, z], .034+g/2, t, c, axis="z"), cyl("k2", [0, cy-.068, z], .034+g/2, t, c, axis="z")])]
    plate = [grp("plate", outline(C, 0, .008, .016)), grp("field", outline(CD, -.028, .019, .012), mode="sub") if False else
             grp("line", [grp("o", outline(CD, -.016, .016, .008)), grp("i", outline(CD, -.028, .016, .03), mode="sub")], mode="sub"),
             grp("rivets", [ball("r", [x, cy+y, .016], [.019, .019, .016], CL) for x, y in ((.15, 0), (.108, .064), (.108, -.064), (0, .078), (0, -.078), (.055, .062), (.055, -.062))] , mirror="x"),
             box("split", [0, cy, .016], [.006, .17, .006], CD, mode="sub"),
             grp("guides", [box("g", [x, cy+.008, .03], [.024, .062, .038], CL, round=.2) for x in (-.085, .018)]),
             grp("slot", [box("s", [-.03, cy+.008, .03], [.2, .033, .024], CD)], mode="sub"),
             cyl("boss_base", [.085, cy+.012, .022], .033, .014, CL, axis="z", round=.3), ball("boss", [.085, cy+.012, .03], [.044, .044, .036], C),
             torus("eye", (.085, cy+.004, .052), (0, 0, 1), (0, 1, 0), .012, .0065, CL)]
    bolt = [box("bar", [-.028, cy+.008, .03], [.17, .03, .022], CL, round=.15), box("tongue", [.048, cy+.008, .03], [.03, .022, .022], CL, round=.3),
            box("knob", [-.05, cy+.008, .048], [.018, .045, .02], C, round=.35), box("end", [-.118, cy+.008, .03], [.014, .042, .026], C, round=.3)]
    pull = [torus("ring", (.085, cy-.048, .056), (1, 0, 0), (0, 1, 0), .05, .0085, CL, k=20)]
    about = "Mass: a lobed cloud-outline brass back plate with an engraved border and rivets, split where the door leaves meet. Added: two staples holding a sliding bolt with a knob, a domed boss with an eye and a hanging ring pull."
    return about, tags("latch", ["door latch", "bolt", "door bolt", "lock plate", "door hardware"], "wall",
                       {"Brass": M("brass"), "Brass_bolt": M("brass"), "Brass_ring": M("brass")},
                       parts={"bolt": part(["Brass_bolt"], "slide", [-.028, cy+.008, .03], [1, 0, 0]), "ring": part(["Brass_ring"], "hinge", [.085, cy, .056], [1, 0, 0])}, setting=["home", "town"]), \
        [L("Brass", plate, .35, 1), L("Brass_bolt", bolt, .3, 1), L("Brass_ring", pull, .3, 1)]

# ------------------------------------------------------------------ paper burning tower
@design("religious/incense_pagoda")
def incense_pagoda():
    I, IL, ID = "#69645e", "#8a8074", "#36312d"
    def hexa(n, y0, y1, r, c, **k): return S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=6, **k)
    def six(n, kids, turn=0): return grp(n, [grp(f"a{i}", kids, rotate=[0, i*60+turn, 0]) for i in range(6)])
    body, roofs, holes = [], [], []
    body += [hexa("plinth", .24, .36, .50, I), hexa("plinth_lip", .34, .40, .54, IL, round=.1),
             six("legs", [sp("leg", [(0, .30, .38, .07), (0, .17, .46, .055), (0, .07, .44, .05), (0, .045, .50, .045)], I)], 0) if False else
             grp("legs", [grp(f"l{i}", [sp("leg", [(0, .30, .36, .07), (0, .18, .45, .055), (0, .08, .43, .048), (0, .045, .50, .045)], I)], rotate=[0, i*120, 0]) for i in range(3)])]
    tiers = ((.40, 1.00, .40), (1.16, 1.52, .31), (1.66, 1.96, .235))
    for j, (a, b, r) in enumerate(tiers):
        h = b-a
        wall = [hexa("wall", a, b, r, I), hexa("in", a+.05, b+.02, r-.06, ID, mode="sub"), hexa("sill", a, a+.05, r+.035, IL), hexa("head", b-.05, b, r+.025, IL)]
        for i in range(6):
            big = j == 0 and i == 0
            w = r*(.56 if big else .40); wh = h*(.50 if big else .40); yy = a+h*(.20 if big else .28)
            wall.append(grp(f"win{i}", [grp("hole", [box("r", [0, yy+wh/2, r*.87], [w, wh, .2], ID), cyl("top", [0, yy+wh, r*.87], w/2, .2, ID, axis="z")])], rotate=[0, i*60, 0], mode="sub"))
        body.append(grp(f"tier{j}", wall))
        frames = [grp(f"f{i}", [grp("frame", [box("r", [0, a+h*.28+h*.2, r*.87], [r*.40+.06, h*.40, .024], IL), cyl("top", [0, a+h*.28+h*.4, r*.87], r*.2+.03, .024, IL, axis="z"),
                                             box("ri", [0, a+h*.28+h*.2, r*.87], [r*.40, h*.40, .1], IL, mode="sub"), cyl("ti", [0, a+h*.28+h*.4, r*.87], r*.2, .1, IL, axis="z", mode="sub")])], rotate=[0, i*60, 0]) for i in range(6) if not (j == 0 and i == 0)]
        body += frames
        R = r+.19
        roofs.append(grp(f"roof{j}", [hexa("eave", b, b+.045, R, I), hexa("cap", b+.04, b+.17, R-.01, I, cone=.55)]))
        roofs.append(grp(f"ribs{j}", [grp(f"h{i}", [sp("rib", [(0, b+.17, R*.40, .026), (0, b+.085, R*.70, .026), (0, b+.045, R*.98, .030), (0, b+.065, R+.05, .025), (0, b+.125, R+.075, .017)], IL)], rotate=[0, i*60+30, 0]) for i in range(6)]))
    d = tiers[0]
    body += [grp("door_frame", [box("l", [.135, .66, .355], [.035, .26, .04], IL, mirror="x"), ring("x", 0, 0, 0, 0, IL) if False else box("sill", [0, .515, .37], [.31, .035, .07], IL)]),
             cyl("neck0", [0, 1.17, 0], .25, .06, I), cyl("neck1", [0, 1.675, 0], .18, .06, I)]
    top = [cyl("neck", [0, 2.14, 0], .11, .09, I), lathe("gourd", [0, 2.17, 0], [[.06, 0], [.11, .045], [.105, .085], [.045, .125], [.07, .16], [.062, .19], [.025, .22], [.02, .24]], IL),
           cyl("spike", [0, 2.45, 0], .025, .09, I), ball("tip", [0, 2.50, 0], [.07, .07, .07], IL), cyl("vent", [0, 2.14, 0], .05, .1, ID, mode="sub") if False else ring("vent_ring", 2.15, 2.18, .13, .06, ID)]
    about = "Mass: a hexagonal cast-iron tower on three curved legs: three hollow tiers shrinking upward, each under a flared hex roof with upturned ridge ribs. Added: arched openings with frames (a large fire mouth below), sill bands, gourd and ball finial. Empty; fire in the lower chamber, smoke from the top openings."
    return about, tags("incense_burner", ["paper burner", "joss paper furnace", "incense tower", "pagoda burner", "temple furnace"], "ground",
                       {"Iron": M("iron", hollow=True)}, sockets={"flame": {"for": "fire", "at": [0, .47, 0], "size": .30}, "smoke": {"for": "smoke", "at": [0, 1.80, .24], "dir": [0, .5, .8], "size": .09}}, setting=["temple"]), \
        [L("Iron", body+roofs+top, .5, 1)]
