# SH31 part 2 (run inside sh31.py's namespace)
from sdfkit import almond_ring

@design("religious/kalasha")
def kalasha():
    f = nspline([(.022, .085), (.045, .122), (.09, .152), (.13, .150), (.17, .122), (.198, .082), (.215, .074), (.238, .080), (.255, .098)])
    pot = [turn("foot", [(.092, 0), (.096, .008), (.086, .02), (.08, .036)], BR), turned("body", f, .022, .255, BR, k=22), hoop("lip", .258, .10, .02, BR_L),
           hoop("neck_bead", .208, f(.208)+.001, .011, BR_L), hoop("shoulder", .175, f(.175), .007, BR_D), hoop("shoulder2", .163, f(.163), .007, BR_D), hoop("belly", .08, f(.08), .007, BR_D),
           cavity(f, .04, .255, .012, BR_IN, floor=.035, up=.05)]
    CO, COD = "#9c6a3c", "#73482a"
    nut = [lathe("husk", [0, 0, 0], [[.045, .20], [.082, .232], [.096, .275], [.092, .31], [.074, .35], [.05, .39], [.028, .425], [.015, .445]], CO)]
    nut += [rod(f"fibre{i}", at_(i*30, .097, .27), at_(i*30, .026, .435), .007, COD, 1, mode="sub") for i in range(12)]
    nut += [rod(f"fine{i}", at_(i*30+15, .095, .30), at_(i*30+15, .044, .40), .0045, COD, 1, mode="sub") for i in range(12)]
    nut += [rod(f"low{i}", at_(i*30, .097, .27), at_(i*30, .065, .215), .007, COD, 1, mode="sub") for i in range(12)]
    nut += [cyl("tuft_core", [0, .448, 0], .012, .03, COD, round=.4)]+[rod(f"tuft{i}", at_(i*40, .01, .43), at_(i*40, .02+.022*(i%2), .485-.02*(i%3)), .006, "#b58550" if i % 2 else "#c99a62", 1) for i in range(9)]
    leaves = [ring("collar", .236, .262, .082, .05, "#3f6a26")]
    for i in range(7):
        a = 360*i/7+13; up = 24 if i % 2 else 38; ln = .092 if i % 2 else .082
        blade = grp("flat", [grp("along", [almond("blade", [0, 0, 0], .034, ln*1.08, .012, "#4f8a2e"), box("rib", [0, 0, .007], [.008, ln*1.75, .008], "#8db45a")], rotate=[0, 0, -90])], rotate=[-90, 0, 0])
        leaves.append(grp(f"leaf{i}", [grp("pitch", [grp("set", [blade], at=[ln, 0, 0])], at=[.072, .248, 0], rotate=[0, 0, up])], rotate=[0, a, 0]))
    about = "Mass: a turned round brass pot (kalash) with rolled lip on a foot. Added: a collar of seven pointed mango leaves with midribs, a whole husked coconut point up with cut fibre grooves and a tuft. Leaves and coconut lift off."
    return about, tags("kalasha", ["kalash", "ritual pot", "coconut pot", "offering pot", "puja pot"], "surface", {"Brass": M("brass", "polished", hollow=True), "Leaf_leaves": M("leaf"), "Fruit_coconut": M("fruit")},
                       parts={"leaves": {"layers": ["Leaf_leaves"], "joint": "loose"}, "coconut": {"layers": ["Fruit_coconut"], "joint": "loose"}}, setting=["temple", "home", "festival", "shrine"]), [L("Brass", pot, .28, 1), L("Leaf_leaves", leaves, .65), L("Fruit_coconut", nut, .9)]

@design("religious/wheel_dharma")
def wheel_dharma():
    G, GL, GD = "#b3903f", "#cba954", "#80632a"
    cy, R = .44, .26
    def tor(n, ro, ri, d, c): return grp(n, [cyl("o", [0, cy, 0], ro, d, c, axis="z", round=.2), cyl("i", [0, cy, 0], ri, d+.1, c, axis="z", mode="sub")])
    pt = lambda a, r, z=0: (r*sn(a), cy+r*cs(a), z)
    s = [tor("rim", R, .205, .04, G), tor("bead_out", R+.008, R-.012, .056, GL), tor("bead_in", .22, .198, .056, GL)]
    for i in range(32):
        a = i*11.25+5.6
        s.append(box(f"stud{i}", list(pt(a, .2365)), [.024, .022, .056], GL, round=.2, rotate=[0, 0, -a]))
        s.append(box(f"stud_cut{i}", list(pt(a, .2365)), [.008, .009, .07], GD, mode="sub", rotate=[0, 0, -a]))
    s += [tor("hub", .082, .032, .066, G), tor("hub_bead", .082, .064, .08, GL), tor("eye_bead", .048, .032, .08, GL)]
    for i in range(8):
        a = 45*i
        s += [rod(f"spoke{i}", pt(a, .07), pt(a, .215), .014, G), rod(f"swell{i}", pt(a, .105), pt(a, .158), .025, G, 1), rod(f"collar_a{i}", pt(a, .093), pt(a, .103), .023, GL, .3),
              rod(f"collar_b{i}", pt(a, .164), pt(a, .174), .023, GL, .3), ball(f"boss{i}", list(pt(a, .133, 0)), [.038, .038, .058], GL), rod(f"socket{i}", pt(a, .192), pt(a, .207), .022, GL, .3)]
        if i == 4: continue
        s += [rod(f"fin_neck{i}", pt(a, R), pt(a, R+.025), .015, G), ball(f"fin{i}", list(pt(a, R+.042)), [.04, .04, .032], GL), ball(f"fin_l{i}", list(pt(a-6, R+.022)), [.032, .032, .028], G),
              ball(f"fin_r{i}", list(pt(a+6, R+.022)), [.032, .032, .028], G), rod(f"fin_tip{i}", pt(a, R+.055), pt(a, R+.074), .008, GL, 1)]
    foot = [turn("base", [(.152, 0), (.158, .018), (.145, .03), (.11, .04)], G), hoop("base_bead", .016, .155, .018, GL),
            turn("bulb", [(.115, .035), (.105, .055), (.07, .082), (.045, .10), (.036, .125), (.05, .14), (.045, .155), (.028, .17), (.03, .2)], G), hoop("neck_bead", .14, .05, .014, GL),
            box("saddle", [0, .19, 0], [.09, .03, .06], GL, round=.4)]
    for i in range(12):
        foot.append(grp(f"petal{i}", [grp("lean", [almond("p", [0, 0, 0], .032, .048, .022, GL, round=.2), box("rib", [0, 0, .012], [.007, .06, .01], GD, mode="sub")], at=[0, .056, .112], rotate=[-52, 0, 0])], rotate=[0, 30*i, 0]))
    about = "Mass: a cast wheel: broad rim between two beads, ringed hub with open eye, eight turned spokes with bosses, standing on a turned lotus foot. Added: square studs round the rim, seven trefoil finials, twelve foot petals."
    return about, tags("dharma_wheel", ["dharmachakra", "wheel of law", "buddhist wheel", "chakra", "ashoka wheel"], "surface", {"Bronze": M("bronze", "gilded", hollow=True)}, setting=["temple", "shrine"]), [L("Bronze", s+foot, .32, 1)]

@design("religious/singing_bowl")
def singing_bowl():
    BZ, BZL, BZD, BZI = "#9a7a36", "#b9964a", "#6e5626", "#7f652c"
    RED, GOLD = "#9a2f2a", "#d0a53e"
    cush = [turn("pad", [(.17, 0), (.225, .012), (.248, .038), (.245, .06), (.215, .082), (.17, .088), (.12, .09), (0, .091)], RED)]
    cush += [rod(f"tuck{i}", at_(i*30, .262, .0), at_(i*30, .235, .10), .011, "#6f1f1d", 1, mode="sub") for i in range(12)]
    gold = [hoop("piping", .047, .244, .020, GOLD)]+[ball("button", [0, .072, 0], [.024, .024, .024], GOLD, repeat=rad(12, .213))]
    f = nspline([(.082, .095), (.10, .135), (.13, .162), (.17, .176), (.215, .182), (.232, .183)])
    bowl = [turned("body", f, .082, .232, BZ, k=18), hoop("lip", .232, .178, .022, BZL), hoop("l1", .208, f(.208), .007, BZL), hoop("l2", .191, f(.191), .007, BZL), hoop("l3", .12, f(.12), .007, BZD),
            ball("tick", [0, .1995, 0], [.012, .012, .012], BZD, repeat=rad(48, r4(f(.1995)))),
            cavity(f, .10, .232, .016, BZI, floor=.095, up=.05)]
    a, b = (.232, .078, .075), (.165, .272, .02)
    wood = [rod("shaft", a, lerp(a, b, .72), .017, TK, .4), ball("butt", list(a), .042, TKD), rod("core", lerp(a, b, .68), b, .022, TK, .4)]
    wrap = [rod("leather", lerp(a, b, .70), lerp(a, b, 1.03), .030, "#7a4527", .5)]+[rod(f"stitch{i}", lerp(a, b, t), lerp(a, b, t+.028), .033, "#b98d5a", .4) for i, t in enumerate((.72, .985))]
    about = "Mass: a thick hammered bronze bowl with rolled rim, hollow. Added: incised bands and ticks, a plump round cushion with tucks, gold piping and buttons, and a loose mallet with a leather-wrapped head leaning on the rim."
    return about, tags("singing_bowl", ["sound bowl", "meditation bowl", "tibetan bowl", "gong bowl", "bowl"], "surface", {"Bronze": M("bronze", "polished", hollow=True), "Silk": M("silk"), "Silk_trim": M("silk"), "Wood_mallet": M("teak", "polished"), "Leather_mallet": M("leather")}, scale=2,
                       parts={"mallet": {"layers": ["Wood_mallet", "Leather_mallet"], "joint": "loose"}}, setting=["temple", "shrine", "home"]), [L("Bronze", bowl, .3, 1), L("Silk", cush, .8), L("Silk_trim", gold, .6), L("Wood_mallet", wood, .5), L("Leather_mallet", wrap, .7)]

@design("decor/finial_lotus_wood")
def finial_lotus_wood():
    W, WL, WD = "#a67449", "#bd8a59", "#77502e"
    s = [turn("base", [(.118, 0), (.122, .012), (.122, .038), (.108, .05), (.09, .056), (.064, .075), (.052, .095), (.058, .115), (.082, .13)], W),
         hoop("base_bead", .04, .117, .016, WL), ball("dot", [0, .02, 0], [.014, .014, .014], WD, mode="sub", repeat=rad(30, .122)), hoop("neck", .096, .055, .012, WL),
         turn("core", [(.06, .125), (.08, .17), (.086, .23), (.076, .30), (.052, .37), (.026, .41)], WD),
         turn("tip", [(.03, .40), (.022, .428), (.009, .448), (0, .462)], WL)]
    def petal(n, a, y0, r0, tilt, w, h, c, t=.036):
        inner = [ball("body", [0, 0, 0], [2.3*w, h*1.04, t], c), almond("outline", [0, 0, 0], w, h/2, .1, c, mode="intersect"),
                 almond_ring("line", [0, -h*.02, t*.52], w*.56, h*.34, w*.14, t*.42, WD, mode="sub"),
                 ball("rib", [0, -h*.05, t*.38], [w*.28, h*.5, t*.4], WL)]
        return grp(n, [grp("lean", [grp("set", inner, at=[0, h/2, 0])], at=[0, y0, r0], rotate=[tilt, 0, 0])], rotate=[0, a, 0])
    for i in range(8):
        a = 45*i
        s.append(petal(f"skirt{i}", a, .15, .062, 112, .042, .082, WL, .03))
        s.append(petal(f"low{i}", a+22.5, .128, .086, 8, .052, .135, W))
        s.append(petal(f"mid{i}", a, .19, .100, -11, .047, .155, WL))
        if i < 6: s.append(petal(f"top{i}", i*60+15, .272, .083, -26, .045, .15, W, .032))
    about = "Mass: a turned wooden base with beads, and a bud-shaped core. Added: a drooping skirt of petals and three tiers of carved lotus petals, each pointed, with a cut inner line and raised midrib, closing to a point."
    return about, tags("finial", ["lotus bud", "lotus carving", "newel cap", "lotus", "ornament"], "surface", {"Wood": M("teak", "polished")}, scale=2, setting=["temple", "home", "palace"]), [L("Wood", s, .45)]

@design("decor/garland_marigold")
def garland_marigold():
    OR, ORL, YE, YEL = "#e2700f", "#f68a17", "#eeac0c", "#ffc41e"
    def pos(t): return (.215*sn(t)*(.66+.34*(1+cs(t))/2)*1.12, .075+.335*(1-cs(t)))
    pts = [pos(i*.5) for i in range(721)]
    ln = [0]
    for p, q in zip(pts, pts[1:]): ln.append(ln[-1]+math.dist(p, q))
    n = int(round(ln[-1]/.066))
    heads = {"o": [], "y": []}
    def head(nm, at, d, c, c2, rz):
        return grp(nm, [ball("core", [0, 0, 0], [d*.8, d*.8, d*.7], c),
                        ball("outer", [0, 0, d*.17], [d*.33, d*.33, d*.3], c, mirror="z", repeat=rad(10, r4(d*.37), "z")),
                        ball("inner", [0, 0, d*.33], [d*.26, d*.26, d*.24], c2, mirror="z", repeat=rad(6, r4(d*.18), "z")),
                        ball("eye", [0, 0, d*.36], [d*.22, d*.22, d*.24], c2, mirror="z")], at=P(*at), rotate=[0, 0, rz])
    for i in range(n):
        target = ln[-1]*i/n
        k = next(j for j, v in enumerate(ln) if v >= target)
        x, y = pts[k]
        key = "y" if i % 4 >= 2 else "o"
        heads[key].append(head(f"head{i}", (x, y, .008 if i % 2 else -.008), .078, *((YE, YEL) if key == "y" else (OR, ORL)), (i*37) % 60))
    heads["o"].append(head("pendant", (0, .052, .018), .104, OR, ORL, 0))
    C = "#e9ddb8"
    cord = [path("loop", [(-.02, .745, 0, .012), (-.035, .79, 0, .012), (0, .825, 0, .012), (.035, .79, 0, .012), (.02, .745, 0, .012)], C)]
    leaf = []
    for i, (x, y, a) in enumerate(((-.055, .72, 55), (.055, .72, -55), (-.07, .09, 112), (.07, .09, -112))):
        leaf.append(grp(f"leaf{i}", [almond("blade", [0, 0, 0], .034, .068, .018, "#4c7a28", round=.1), box("rib", [0, 0, .01], [.007, .11, .008], "#7fa348")], at=[x, y, 0], rotate=[0, 0, a]))
    about = "Mass: a closed hanging loop of dense round marigold heads, orange and yellow in pairs, a larger head at the bottom. Each head is a ball with two rings of petals on both faces. Added: leaves at top and bottom, a thread loop for the nail."
    return about, tags("garland", ["marigold garland", "flower garland", "mala", "toran", "wreath"], "wall", {"Flower": M("flower"), "Flower_yellow": M("flower"), "Leaf": M("leaf"), "Cotton": M("cotton")},
                       setting=["festival", "temple", "home"]), [L("Flower", heads["o"], .9), L("Flower_yellow", heads["y"], .9), L("Leaf", leaf, .7), L("Cotton", cord, .9)]

# ------------------------------------------------------------------ furniture
def medallion(n, r, c, cl, cd, d=.02, petals=8):
    k = [grp("ring", [cyl("o", [0, 0, 0], r, d, cl, axis="z"), cyl("i", [0, 0, 0], r*.83, d+.1, cl, axis="z", mode="sub")])]
    for i in range(petals):
        a = 360*i/petals
        k.append(grp(f"p{i}", [almond("p", [0, r*.5, 0], r*.17, r*.34, d, cl)], rotate=[0, 0, a]))
        k.append(ball(f"b{i}", [r*.62*sn(a+180/petals), r*.62*cs(a+180/petals), 0], [r*.18, r*.18, d*1.1], c))
    k += [cyl("boss", [0, 0, 0], r*.2, d*1.4, cl, axis="z", round=.3), ball("eye", [0, 0, d*.75], r*.14, cd, mode="sub")]
    return k
def scroll(n, at, r, c, a, d=.018):
    pts = []
    for i in range(12):
        t = i/11; q = a+300*t; rr = r*(1-.7*t)
        pts.append((rr*cs(q), rr*sn(q)))
    return grp(n, [rod(f"s{i}", (*p, 0), (*q, 0), d*.55, c, 1) for i, (p, q) in enumerate(zip(pts, pts[1:]))], at=at)

@design("furniture/chest_carved_indian")
def chest_carved_indian():
    W, WL, WD, BG = "#7a4a2c", "#9b643c", "#4f2f1d", "#4a2a19"
    body = [box("box", [0, .265, 0], [.84, .34, .44], W, round=.02), box("foot_mould", [0, .105, 0], [.90, .045, .50], WL, round=.2), box("top_mould", [0, .425, 0], [.87, .028, .47], WL, round=.2)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            body += [box(f"leg{sx}{sz}", [sx*.39, .05, sz*.19], [.11, .10, .11], W, round=.15), box(f"toe{sx}{sz}", [sx*.40, .014, sz*.20], [.11, .028, .11], WD, round=.2),
                     cyl(f"curve{sx}{sz}", [sx*.33, .025, sz*.19], .042, .2, W, axis="z", mode="sub")]
    body += [box("front_panel", [0, .265, .22], [.72, .25, .03], BG, mode="sub", mirror="z"), box("side_panel", [.42, .265, 0], [.03, .25, .34], BG, mode="sub", mirror="x")]
    for i, x in enumerate((-.21, .21)):
        body.append(grp(f"med{i}", medallion("m", .112, W, WL, WD, .022), at=[x, .265, .208]))
        body.append(grp(f"med_back{i}", medallion("m", .112, W, WL, WD, .022), at=[x, .265, -.208], rotate=[0, 180, 0]))
        for j, (dx, dy, a) in enumerate(((-.115, .082, 0), (.115, .082, 180), (-.115, -.082, 90), (.115, -.082, 270))):
            body.append(scroll(f"scr{i}{j}", [x+dx, .265+dy, .212], .034, WL, a))
    body += [box("mid_stile", [0, .265, .208], [.075, .25, .022], W, round=.1)]+[ball(f"mid_dot{i}", [0, .18+.042*i, .22], [.034, .034, .016], WL) for i in range(5)]
    for i, x in enumerate((.42,)):
        body.append(grp("side_med", [grp("turned", medallion("m", .10, W, WL, WD, .02), rotate=[0, 90, 0])], at=[x-.012, .265, 0], mirror="x"))
    body += [box("dentil", [0, .425, .236], [.022, .014, .02], WD, mode="sub", repeat=lin(19, 1, 1, .043, 0, 0))]
    lid = [box("slab", [0, .482, 0], [.87, .09, .47], W, round=.03), box("lid_rim", [0, .532, 0], [.90, .024, .50], WL, round=.2),
           box("band", [0, .475, .235], [.78, .044, .02], BG, mode="sub", mirror="z"), box("side_band", [.435, .475, 0], [.02, .044, .38], BG, mode="sub", mirror="x")]
    lid += [ball("bead", [0, .475, .226], [.032, .032, .022], WL, mirror="z", repeat=lin(17, 1, 1, .045, 0, 0))]
    lid += [box("top_panel", [0, .545, 0], [.76, .022, .36], BG, mode="sub"),
            grp("top_med", [grp("flat", medallion("m", .145, W, WL, WD, .018, 10), rotate=[-90, 0, 0])], at=[0, .538, 0])]
    for i, (x, z, a) in enumerate(((-.29, -.09, 90), (.29, -.09, 0), (-.29, .09, 180), (.29, .09, 270))):
        lid += [grp(f"top_scr{i}", [scroll("s", [0, 0, 0], .068, WL, a)], at=[x, .537, z], rotate=[-90, 0, 0])]
    lid += [box("top_bar", [0, .537, .12], [.045, .016, .05], WL, round=.2, mirror="z")]
    brass = [box("lock_plate", [0, .375, .232], [.09, .08, .022], BR, round=.15), ball("staple", [0, .357, .244], [.026, .034, .024], BR_D)]
    for sx in (-1, 1):
        brass += [grp(f"handle{sx}", [cyl("rose", [0, .05, 0], .022, .022, BR_L, axis="x"), grp("bail", [cyl("o", [0, .012, 0], .055, .014, BR, axis="x"), cyl("i", [0, .012, 0], .040, .1, BR, axis="x", mode="sub"),
                  box("half", [0, .07, 0], [.1, .10, .2], BR, mode="sub")])], at=[sx*.436, .26, 0])]
        brass += [ball(f"stud{sx}", [sx*.385, .265+.09*k, .222], [.03, .03, .018], BR_L) for k in (-1, 0, 1)]
    hasp = [box("strap", [0, .452, .246], [.052, .11, .016], BR_L, round=.2), cyl("end", [0, .398, .246], .036, .016, BR_L, axis="z", round=.2), ball("hole", [0, .392, .256], [.022, .032, .03], BR_D, mode="sub"),
            box("top_leaf", [0, .50, .243], [.09, .03, .014], BR, round=.3)]
    about = "Mass: a teak box on four curved bracket feet with foot and top mouldings and an overhanging lid. Cut: sunk fields on front, sides and lid. Added: deep carved rosettes with scrolls, bead bands, brass lock plate, hasp, drop handles and studs. The lid is hinged."
    return about, tags("chest", ["carved chest", "wooden trunk", "treasure chest", "sandook", "storage box"], "ground", {"Wood": M("teak", "polished", hollow=True), "Brass": M("brass"), "Wood_lid": M("teak", "polished"), "Brass_lid": M("brass")},
                       parts={"lid": {"layers": ["Wood_lid", "Brass_lid"], "joint": "hinge", "pivot": [0, .44, -.235], "axis": [1, 0, 0]}}, setting=["home", "palace"]), [L("Wood", body, .5), L("Brass", brass, .35, 1), L("Wood_lid", lid, .5), L("Brass_lid", hasp, .35, 1)]

@design("furniture/stool_mooda")
def stool_mooda():
    CA, CAL, CAD, RO = "#c6a064", "#dabb80", "#7a5c32", "#9d7a48"
    def sq(t, R, y):
        c, s = cs(t), sn(t)
        return (R*math.copysign(abs(c)**.6, c), y, R*math.copysign(abs(s)**.6, s))
    def loop(n, R, y, r, col, m=24, **k): return [rod(f"{n}{i}", sq(360*i/m, R, y), sq(360*(i+1)/m, R, y), r, col, 1, **k) for i in range(m)]
    core = []
    for i, (y, R) in enumerate(((.07, .166), (.115, .156), (.16, .148), (.205, .144), (.25, .146), (.295, .153), (.34, .163), (.375, .17))):
        core.append(box(f"core{i}", [0, y, 0], [2*(R-.008), .05, 2*(R-.008)], "#8d6c3c", round=.3))
    canes = []
    n = 36
    for i in range(n):
        t = 360*i/n
        canes.append(rod(f"back{i}", sq(t+30, .180, .06), sq(t-30, .180, .39), .009, "#9c7c48", .3))
        canes.append(rod(f"cane{i}", sq(t-34, .192, .06), sq(t+34, .192, .39), .0105, CA if i % 3 else CAL, .3))
    rims = []
    for n_, y, R in (("foot", .032, .185), ("top", .418, .185)):
        rims += loop(n_+"_o", R, y, .033, CA)+loop(n_+"_i", R-.038, y+(.006 if y > .2 else 0), .026, CAL)
        rims += [rod(f"{n_}_wrap{i}", sq(360*i/24-2.5, R+.002, y), sq(360*i/24+2.5, R+.002, y), .037, CAD if i % 8 == 4 else CAL, .5) for i in range(24)]
    band = []
    m = 20
    for i in range(m):
        a, b = 360*i/m, 360*(i+1)/m
        band += [rod(f"za{i}", sq(a, .168, .205), sq(b, .168, .243), .0095, RO, 1), rod(f"zb{i}", sq(a, .168, .243), sq(b, .168, .205), .0095, "#b99a66", 1)]
    band += loop("edge_lo", .165, .201, .011, RO, 20)+loop("edge_hi", .165, .247, .011, RO, 20)
    top = [box("deck", [0, .40, 0], [.27, .03, .27], CAD, round=.05)]
    for i in range(7):
        for j in range(7):
            x, z = (i-3)*.042, (j-3)*.042
            sz = [.046, .02, .026] if (i+j) % 2 else [.026, .02, .046]
            top.append(box(f"w{i}{j}", [x, .42, z], sz, CA if (i+j) % 2 else CAL, round=.5))
    about = "Mass: a rounded-square waisted cane stool. Added: 36 slanting canes that draw in at the waist round a dark core, thick wrapped rims at foot and seat, a braided rope band at the waist, a basket-woven seat."
    return about, tags("stool", ["mooda", "cane stool", "wicker stool", "muda", "seat"], "ground", {"Wicker": M("wicker", hollow=True), "Rope": M("rope")}, setting=["home", "village"]), [L("Wicker", core+canes+rims+top, .75), L("Rope", band, .9)]

@design("furniture/pouf_embroidered")
def pouf_embroidered():
    RED, GOLD, GRN, BLU, WH = "#a12f24", "#d3a233", "#2f7d55", "#2d4f92", "#eee2c4"
    prof = [(.19, 0), (.248, .018), (.274, .06), (.278, .11), (.268, .16), (.238, .20), (.17, .224), (.09, .234), (0, .238)]
    def top(r): return .238 if r <= 0 else .234 if r < .09 else .234-(r-.09)/.08*.01 if r < .17 else .224-(r-.17)/.068*.024
    body = [turn("cushion", prof, RED), hoop("seam_top", .199, .24, .012, "#7c211b", mode="sub")]
    gold = [hoop("piping_top", .200, .240, .022, GOLD), hoop("piping_low", .03, .262, .020, GOLD), hoop("centre_ring", .237, .068, .018, GOLD),
            hoop("ring_mid", top(.125)-.001, .125, .011, GOLD), hoop("ring_out", top(.212)-.001, .212, .011, GOLD)]
    grn, blu, glass, white = [], [], [cyl("mirror", [0, .239, 0], .058, .012, "#cfdbe0", round=.2)], []
    for i in range(8):
        a = 45*i
        r = .096
        gold.append(grp(f"dia{i}", [box("d", [0, 0, 0], [.038, .014, .038], GOLD, rotate=[0, 45, 0])], at=at_(a+22.5, r, top(r))))
        r = .168
        lst = grn if i % 2 == 0 else blu; col = GRN if i % 2 == 0 else BLU
        lst.append(grp(f"loz{i}", [box("d", [0, 0, 0], [.056, .016, .056], col, rotate=[0, 45, 0]), ball("a", [0, 0, .034], [.028, .017, .028], col), ball("b", [0, 0, -.034], [.028, .017, .028], col)], at=at_(a, r, top(r)+.001), rotate=[0, a, 0]))
        white.append(ball(f"halo{i}", at_(a, r, top(r)+.007), [.046, .009, .046], WH))
        glass.append(cyl(f"mir{i}", at_(a, r, top(r)+.012), .017, .008, "#cfdbe0", round=.3))
        white.append(ball(f"tear{i}", at_(a+22.5, r+.008, top(r+.008)), [.026, .016, .026], WH))
    for i in range(32):
        a = 11.25*i
        col, lst = ((GOLD, gold), (GRN, grn), (GOLD, gold), (BLU, blu))[i % 4]
        w = .0105 if i % 2 == 0 else .016
        ps = [(.262, .045), (.276, .09), (.273, .14), (.254, .183)]
        lst += [rod(f"stripe{i}_{k}", at_(a, p[0], p[1]), at_(a, q[0], q[1]), w, col, 1) for k, (p, q) in enumerate(zip(ps, ps[1:]))]
        if i % 2: white.append(ball(f"side_dot{i}", at_(a, .282, .11), [.022, .032, .022], WH))
    about = "Mass: a round fat floor cushion, flat crowned top and bulging side, piped at both edges. Added: a centre mirror, eight wedges of raised embroidery with small mirrors, gold rings, coloured stripes down the sides."
    return about, tags("cushion", ["pouf", "floor cushion", "ottoman", "pillow", "seat cushion"], "ground", {"Cloth": M("cotton"), "Cloth_gold": M("silk"), "Cloth_green": M("silk"), "Cloth_blue": M("silk"), "Cloth_white": M("silk"), "Glass": M("mirror_glass")},
                       setting=["home", "palace"]), [L("Cloth", body, .85), L("Cloth_gold", gold, .6), L("Cloth_green", grn, .7), L("Cloth_blue", blu, .7), L("Cloth_white", white, .7), L("Glass", glass, .1, .6)]

@design("furniture/screen_carved_indian")
def screen_carved_indian():
    W, WL, WD = "#7a4a2c", "#93603a", "#5a3420"
    hw = .285
    def field(n, y0, y1, p=.118):
        h = y1-y0; yc = (y0+y1)/2; x = 2*hw-.09
        bars = lambda nm, a: grp(nm, [box("bar", [0, 0, 0], [.022, 1.5, .022], W, repeat=lin(11, 1, 1, p*.7071, 0, 0))], rotate=[0, 0, a])
        out = [grp(n, [bars("l", 45), bars("r", -45), box("clip", [0, 0, 0], [x, h, .1], W, mode="intersect")], at=[0, yc, 0])]
        ny = max(1, int(round(h/p))); nx = 4
        out.append(grp(f"{n}_ros", [box("d", [0, 0, 0], [.056, .056, .028], WL, round=.9, repeat=lin(nx, ny, 1, p, p, 0)),
                                    box("e", [0, 0, .018], [.022, .022, .026], WD, round=1, mode="sub", repeat=lin(nx, ny, 1, p, p, 0)),
                                    box("e2", [0, 0, -.018], [.022, .022, .026], WD, round=1, mode="sub", repeat=lin(nx, ny, 1, p, p, 0))], at=[0, yc, 0]))
        return out
    def panel():
        s = [box("stile", [hw-.026, .80, 0], [.05, 1.60, .046], W, round=.1, mirror="x"), ball("knob", [hw-.026, 1.615, 0], [.058, .075, .052], WL, mirror="x")]
        for i, (y, h) in enumerate(((.125, .065), (.55, .045), (.66, .045), (1.29, .045), (1.53, .06))):
            s += [box(f"rail{i}", [0, y, 0], [2*hw-.06, h, .04], W, round=.1), box(f"rail_bead{i}", [0, y, .02], [2*hw-.09, .014, .012], WL, round=.3, mirror="z")]
        s += field("low", .14, .535)+field("mid", .675, 1.275)+field("up", 1.305, 1.505, .10)
        s += [box("band_bar", [0, .605, 0], [2*hw-.08, .02, .022], W)]+[cyl(f"band{i}", [-.18+.09*i, .605, 0], .04, .028, WL, axis="z", round=.3) for i in range(5)]
        s += [ball(f"band_hole{i}", [-.18+.09*i, .605, .016], .03, WD, mode="sub", mirror="z") for i in range(5)]
        crest = [box("base", [0, 1.59, 0], [2*hw-.08, .09, .034], WL), cyl("lobe", [.13, 1.625, 0], .085, .034, WL, axis="z", mirror="x"), cyl("crown", [0, 1.665, 0], .11, .034, WL, axis="z"),
                 S("polygon", "point", [0, 1.775, 0], [.10, .034, .10], WL, points=3, axis="z", rotate=None) if False else grp("point", [box("d", [0, 0, 0], [.07, .07, .034], WL, rotate=[0, 0, 45])], at=[0, 1.765, 0]),
                 ball("tip", [0, 1.815, 0], [.034, .05, .034], WL),
                 cyl("h0", [0, 1.69, 0], .034, .2, WD, axis="z", mode="sub"), cyl("h1", [.13, 1.625, 0], .036, .2, WD, axis="z", mode="sub", mirror="x")]
        for i, (x, y, a) in enumerate(((0, 1.748, 0), (.058, 1.67, -60), (-.058, 1.67, 60), (.065, 1.595, -90), (-.065, 1.595, 90), (.19, 1.59, -55), (-.19, 1.59, 55), (0, 1.615, 0))):
            crest.append(grp(f"leaf{i}", [almond("a", [0, 0, 0], .016, .033, .2, WD)], at=[x, y, 0], rotate=[0, 0, a], mode="sub"))
        s.append(grp("crest", crest))
        return s
    mid = panel()
    right = [grp("panel", panel(), at=[hw+.004, 0, 0])]
    left = [grp("panel", panel(), at=[-hw-.004, 0, 0])]
    wr = [grp("turn", right, at=[hw, 0, 0], rotate=[0, -28, 0])]
    wl = [grp("turn", left, at=[-hw, 0, 0], rotate=[0, 28, 0])]
    hinge = lambda x: [cyl(f"barrel{i}", [x, y, 0], .016, .09, BR, axis="y", round=.2) for i, y in enumerate((.30, .95, 1.45))]
    about = "Mass: three framed wooden panels set in a zigzag, stiles running down as feet. Each: a really pierced diagonal lattice with drilled rosettes below and above, a band of discs, a pierced cusped arch crest with point and finials. The side panels fold on brass hinges."
    return about, tags("screen", ["folding screen", "room divider", "partition", "jali screen", "lattice screen"], "ground", {"Wood": M("teak", "polished"), "Wood_left": M("teak", "polished"), "Brass_left": M("brass"), "Wood_right": M("teak", "polished"), "Brass_right": M("brass")},
                       parts={"left": {"layers": ["Wood_left", "Brass_left"], "joint": "hinge", "pivot": [-hw, 0, 0], "axis": [0, 1, 0]}, "right": {"layers": ["Wood_right", "Brass_right"], "joint": "hinge", "pivot": [hw, 0, 0], "axis": [0, 1, 0]}},
                       setting=["home", "palace"]), [L("Wood", mid, .5), L("Wood_left", wl, .5), L("Brass_left", hinge(-hw-.002), .35, 1), L("Wood_right", wr, .5), L("Brass_right", hinge(hw+.002), .35, 1)]

@design("furniture/charpoy")
def charpoy():
    W, WL, RED = "#7a4a2c", "#94603a", "#8e2f22"
    X, Z, y = .90, .44, .40
    prof = [(.038, 0), (.052, .025), (.036, .06), (.048, .085), (.062, .15), (.055, .23), (.034, .285), (.05, .31), (.036, .33)]
    s, lac = [], []
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        at = [sx*X, 0, sz*Z]
        s.append(grp(f"leg{i}", [lathe("turned", [0, 0, 0], [list(p) for p in prof], W), box("block", [0, .40, 0], [.11, .15, .11], W, round=.15),
                                  lathe("top", [0, 0, 0], [[.035, .47], [.058, .50], [.05, .53], [.024, .555], [.028, .57], [0, .59]], W),
                                  hoop("bead1", .06, .037, .018, WL), hoop("bead2", .285, .036, .02, WL)], at=at))
        lac += [grp(f"lac{i}", [hoop("a", .158, .061, .03, RED), hoop("b", .50, .058, .022, RED)], at=at)]
    s += [rod("side", (-X, y, Z), (X, y, Z), .036, W, .1), rod("side2", (-X, y, -Z), (X, y, -Z), .036, W, .1), rod("end", (X, y, -Z), (X, y, Z), .036, W, .1), rod("end2", (-X, y, -Z), (-X, y, Z), .036, W, .1)]
    R1, R2, RD = "#d8bd84", "#c4a266", "#a08050"
    x0, x1 = -X, .60
    a_, b_ = [], []
    p = .15
    k = 0
    c = x0-Z+p*.6
    while c < x1+Z-.02:
        lo, hi = max(x0, c-Z), min(x1, c+Z)
        if hi-lo > .05:
            # along direction +1: x - z = c ; direction -1: x + z = c
            a_.append(rod(f"a{k}", (lo, y+.022, lo-c), (hi, y+.022, hi-c), .017, R1, 1))
            b_.append(rod(f"b{k}", (lo, y+.006, c-lo), (hi, y+.006, c-hi), .017, R2, 1))
        c += p; k += 1
    ends = [rod("cross", (x1, y+.014, -Z), (x1, y+.014, Z), .026, R1, 1)]
    zs = [-.36+.12*i for i in range(7)]
    for i, z in enumerate(zs):
        ends += [rod(f"ten{i}", (x1, y+.014, z), (X, y+.014, z+.06), .016, R2, 1), rod(f"tenb{i}", (X, y+.014, z+.06), (x1, y+.014, min(z+.12, Z)), .016, R2, 1)]
    wraps = [rod(f"wrap{i}", (-X+.12+.09*i, y, sz*Z), (-X+.155+.09*i, y, sz*Z), .044, RD, .4) for i in range(18) for sz in (-1, 1) if i % 3 != 2]
    about = "Mass: a low rope bed: four fat turned legs with knob tops joined by four round rails. Added: red lacquer rings, a diamond weave of thick rope, a cross rope with zigzag tension lashings at the foot, rope wraps on the side rails."
    return about, tags("bed", ["charpoy", "rope bed", "cot", "khat", "manji"], "ground", {"Wood": M("teak", "polished"), "Wood_lacquer": M("teak", "lacquered"), "Rope": M("rope")}, setting=["home", "village"]), [L("Wood", s, .5), L("Wood_lacquer", lac, .3), L("Rope", a_+b_+ends+wraps, .9)]
