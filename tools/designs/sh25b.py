# ------------------------------------------------------------------ part 2 (run inside sh25.py)
def rotz(x, y, a): return (x*cs(a)-y*sn(a), x*sn(a)+y*cs(a))

@design("religious/bowl_incense")
def bowl_incense():
    W, WL, WD, SAND, ST = "#7c4a2e", "#93603b", "#45271a", "#b9b2a2", "#c59a55"
    f = nspline([(.03, .09), (.05, .128), (.08, .148), (.11, .142), (.135, .122), (.15, .126), (.175, .135)])
    body = [turned("bowl", f, .03, .175, W), ring("rim", .158, .182, .15, .108, WL, round=.45), ring("rim_line", .148, .154, .14, f(.151)-.004, WD, mode="sub"),
            ring("band_top", .118, .128, f(.123)+.006, .1, WL, round=.4), ring("band_low", .046, .056, f(.051)+.006, .08, WL, round=.4),
            grp("field", [shell("s", f, .058, .116, WD, .004, .004, 8)], mode="sub")]
    for i in range(8):
        k = []
        for h in (1, -1):
            pts = [(h*.006, .068), (h*.027, .066), (h*.04, .084), (h*.031, .105), (h*.014, .101), (h*.017, .087), (h*.027, .089)]
            k.append(fine(f"s{h}", [spl("t", [P(x, y, math.sqrt(f(y)**2-x*x)-.0015, .0045) for x, y in pts], WL)]))
        k.append(ball("boss", [0, .094, r4(f(.094)-.002)], [.008, .022, .01], WL))
        body.append(grp(f"scroll{i}", k, rotate=[0, 45*i+22.5, 0]))
    body.append(grp("feet", [grp(f"foot{i}", [ball("knee", [0, .046, .103], [.062, .05, .058], W, blend=.008), ball("paw", [0, .017, .114], [.044, .034, .05], WL, blend=.008)], rotate=[0, 120*i, 0]) for i in range(3)]))
    body.append(lathe("cavity", [0, 0, 0], [[0, .075], [.08, .08], [.112, .12], [.108, .17], [.11, .2]], WD, mode="sub"))
    sand = [lathe("sand", [0, 0, 0], [[0, .076], [.082, .084], [.115, .125], [.112, .156], [.06, .162], [0, .164]], SAND)]
    rn = random.Random(5)
    for i in range(26):
        a, r = rn.uniform(0, 360), .1*math.sqrt(rn.random())
        sand.append(ball(f"g{i}", P(r*sn(a), .162-r*.04, r*cs(a)), [.018, .008, .018], SAND))
    sticks, socks = [], {}
    for i, (x, z, lean, h) in enumerate(((-.056, .012, 15, .36), (-.025, -.022, 7, .385), (0, .02, 0, .405), (.028, -.015, -8, .38), (.057, .008, -16, .36))):
        x1 = x-math.tan(math.radians(lean))*(h-.15); z1 = z*1.6
        sticks += [rod(f"stick{i}", (x, .13, z), (x1, h, z1), .0046, ST), rod(f"tip{i}", (x1, h-.004, z1), (x1-(x-x1)*.09, h+.02, z1+(z1-z)*.09), .0062, "#6f4a32", .6)]
        socks[f"flame_{i+1}"] = sock("fire", [x1-(x-x1)*.09, h+.02, z1], .008)
    about = "Mass: a squat carved hardwood bowl on three ball feet. Cut: a sunk band round the belly, the inside. Added: eight pairs of curled scrolls in the band, a broad rim, grey sand filling the bowl and five unlit joss sticks standing in it."
    return about, tags("incense_bowl", ["incense burner", "joss sticks", "incense holder", "censer", "incense pot"], "surface", {"Wood": M("lumber", "carved", "varnished"), "Sand": M("sand"), "Bamboo_sticks": M("bamboo")},
                       parts={"sticks": {"layers": ["Bamboo_sticks"], "joint": "loose"}}, sockets=socks, setting=["temple", "home"]), [L("Wood", body, .45), L("Sand", sand, .95), L("Bamboo_sticks", sticks, .7)]

BB, BBL, BBD, BBK = "#e3bd7e", "#f0d196", "#a87f47", "#73512a"
@design("kitchen/steamer_bamboo")
def steamer_bamboo():
    body = []
    H = .07
    for i in range(3):
        y = H*i
        body.append(grp(f"tier{i}", [ring("wall", y+.001, y+H, .147, .134, BB), ring("hoop_low", y+.001, y+.017, .153, .134, BBL, round=.25), ring("hoop_top", y+H-.015, y+H, .152, .134, BBL, round=.25),
                                     ring("join", y, y+.003, .17, .144, BBK, mode="sub"),
                                     box("nodes", [0, y+.040, 0], [.004, .03, .016], BBD, repeat=rad(7, .147)),
                                     grp("lash", [box("x1", [0, 0, 0], [.006, .046, .008], BBK, rotate=[0, 0, 35]), box("x2", [0, 0, 0], [.006, .046, .008], BBK, rotate=[0, 0, -35]), box("tie", [0, 0, .001], [.028, .007, .008], BBK)], at=[0, y+.036, .148]),
                                     box("lash_back", [0, y+.036, -.148], [.008, .044, .008], BBK)], rotate=[0, 0, 0]))
    body.append(grp("floor", [box("slat", [0, .146, 0], [.017, .012, .29], BBD, repeat=lin(11, 1, 1, .025, 0, 0)), box("cross", [0, .142, 0], [.29, .01, .02], BBK, repeat=lin(1, 1, 3, 0, 0, .09)),
                              cyl("clip", [0, .146, 0], .14, .06, BBD, mode="intersect")]))
    top = [cyl("disc", [0, .046, 0], .136, .012, BBL)]
    for h, x in enumerate((-.102, -.034, .034, .102)):
        for j in range(12):
            top.append(box(f"g{h}_{j}", P(x, .052, -.132+.024*j), [.088, .008, .006], BBK, mode="sub", rotate=[0, 40 if h % 2 else -40, 0]))
        if h: top.append(box(f"lane{h}", P(x-.034, .052, 0), [.006, .008, .28], BBK, mode="sub"))
    lid = [ring("wall", 0, .058, .148, .133, BB), ring("hoop_low", 0, .015, .154, .133, BBL, round=.25), ring("hoop_top", .044, .06, .154, .133, BBL, round=.25),
           cyl("sheet", [0, .037, 0], .14, .012, BBD), grp("weave", top),
           box("nodes", [0, .03, 0], [.004, .026, .016], BBD, repeat=rad(7, .148)),
           grp("handle", [grp("loop", [cyl("o", [0, 0, 0], .034, .018, BBD, axis="z", round=.3), cyl("i", [0, 0, 0], .022, .1, BBD, axis="z", mode="sub"), box("half", [0, .03, 0], [.1, .06, .1], BBD, mode="intersect")], at=[0, .048, 0])])]
    a = 16
    cx, cy = -.07+.15*cs(a), .150+.15*sn(a)
    lidg = grp("tilted", lid, at=P(cx, cy, 0), rotate=[0, 0, a])
    about = "Mass: three stacked bamboo rings, each with a hoop at top and bottom, nodes and a cross lashing. Added: slatted floor in the top basket; a loose lid with a herringbone woven top and loop handle, tipped open with one edge inside the basket and its weight on the rim."
    return about, tags("steamer", ["bamboo steamer", "dim sum basket", "steaming basket", "food steamer"], "surface", {"Bamboo": M("bamboo", hollow=True), "Bamboo_lid": M("bamboo", hollow=True)},
                       parts={"lid": {"layers": ["Bamboo_lid"], "joint": "loose"}}, sockets={"steam": sock("steam", [-.05, .2, 0], .22)}, setting=["home", "kitchen", "market"]), [L("Bamboo", body, .65), L("Bamboo_lid", [lidg], .65)]

@design("kitchen/wok_stove")
def wok_stove():
    BR, BRD, MO, PL, IR, IRL, IRD = "#8c8780", "#5e5a55", "#6b665f", "#b9a68a", "#3d3c3d", "#54524f", "#1e1d1d"
    W, D, H = 1.56, .82, .74
    XS = (-.39, .39)
    def holes(n, r, y, h, c): return grp(n, [cyl("hole", [0, y, .03], r, h, c, mirror=None)], at=[0, 0, 0])
    arches = lambda grow, z, d, c: [grp(f"arch{i}", [box("o", [0, .21, 0], [.30+grow, .22+grow*.5, d], c), cyl("t", [0, .32, 0], .15+grow/2, d, c, axis="z")], at=[x, 0, z]) for i, x in enumerate(XS)]
    brick = [box("body", [0, H/2, 0], [W, H, D], BR, round=.008)]
    ys = [H*i/8 for i in range(9)]
    brick.append(ashlar("front", W, ys, [4]*8, D/2, BRD, j=.014, d=.014))
    brick.append(grp("sides", [ashlar("s", D, ys, [2]*8, W/2, BRD, j=.014, d=.014)], rotate=[0, 90, 0], mode="sub"))
    for n, x in enumerate(XS):
        brick.append(cyl(f"fire_hole{n}", [x, H-.1, .03], .26, .4, "#2b211c", mode="sub"))
    brick.append(grp("mouths", arches(.0, D/2-.12, .34, "#2b211c"), mode="sub"))
    brick.append(grp("voussoirs", [grp(f"v{i}", [cyl("o", [0, 0, 0], .205, .03, BRD, axis="z"), cyl("i", [0, 0, 0], .152, .1, BRD, axis="z", mode="sub"), box("half", [0, .2, 0], [.6, .4, .2], BRD, mode="intersect"),
                                                 box("joint", [0, .18, 0], [.009, .09, .1], MO, mode="sub", repeat=rad(14, 0, "z")) if False else box("j0", [0, .18, 0], [.009, .09, .1], MO, mode="sub"),
                                                 grp("j1", [box("j", [0, .18, 0], [.009, .09, .1], MO)], rotate=[0, 0, 40], mode="sub"), grp("j2", [box("j", [0, .18, 0], [.009, .09, .1], MO)], rotate=[0, 0, -40], mode="sub")],
                                   at=[x, .32, D/2+.006]) for i, x in enumerate(XS)]))
    ch = [box("flue", [0, .9, -D/2+.09], [.24, 1.3, .2], BR, round=.006),
          box("courses", [0, .83, -D/2+.09], [.3, .012, .26], BRD, mode="seam", blend=.012, repeat=lin(1, 8, 1, 0, .094, 0)),
          box("cap1", [0, 1.56, -D/2+.09], [.31, .05, .27], BRD, round=.1), box("cap2", [0, 1.605, -D/2+.09], [.27, .04, .23], BR, round=.1),
          box("throat", [0, 1.6, -D/2+.09], [.12, .2, .09], "#1c1815", mode="sub")]
    top = [box("slab", [0, H+.035, .01], [W+.1, .07, D+.1], PL, round=.15),
           box("back_ledge", [0, H+.11, -D/2+.04], [W, .09, .08], PL, round=.2)]
    for n, x in enumerate(XS):
        top.append(ring(f"collar{n}", H+.06, H+.1, .31, .25, "#a5927a", round=.4) if False else grp(f"collar{n}", [ring("r", H+.06, H+.098, .315, .255, "#a5927a", round=.4)], at=[x, 0, .03]))
        top.append(cyl(f"hole{n}", [x, H+.05, .03], .262, .3, "#4a3d31", mode="sub"))
    top.append(box("flue_hole", [0, H+.05, -D/2+.09], [.23, .4, .19], PL, mode="sub"))
    def wok(x):
        y = H+.1
        return grp("wok", [lathe("bowl", [0, 0, 0], [[.03, y-.16], [.12, y-.145], [.2, y-.105], [.255, y-.05], [.29, y], [.305, y+.025]], IR),
                           lathe("inside", [0, 0, 0], [P(0, y-.135), P(.11, y-.12), P(.19, y-.082), P(.245, y-.03), P(.28, y+.03), P(.29, y+.06)], IRL, mode="sub"),
                           grp("ears", [cyl("o", [0, 0, 0], .05, .022, IR, round=.4), cyl("i", [0, 0, 0], .026, .1, IRD, mode="sub")], at=[0, y+.014, .325]),
                           grp("ears_b", [cyl("o", [0, 0, 0], .05, .022, IR, round=.4), cyl("i", [0, 0, 0], .026, .1, IRD, mode="sub")], at=[0, y+.014, -.325])], at=[x, 0, .03])
    def door(x, s):
        z = D/2+.028
        leaf = [box("o", [0, .21, 0], [.29, .215, .028], IR, round=.02), cyl("t", [0, .317, 0], .145, .028, IR, axis="z"), box("strap", [0, .17, .016], [.29, .03, .012], IRL), box("strap2", [0, .29, .016], [.29, .03, .012], IRL),
                box("rivets", [0, .17, .024], [.022, .022, .012], IRD, round=.6, repeat=lin(4, 1, 1, .075, 0, 0)), box("vent", [0, .23, 0], [.022, .05, .1], IRD, mode="sub", repeat=lin(3, 1, 1, .055, 0, 0)),
                cyl("knob", [-s*.09, .34, .028], .022, .03, IRL, axis="z", round=.4), cyl("hinge", [s*.15, .21, 0], .016, .07, IRD), cyl("hinge2", [s*.15, .33, 0], .016, .05, IRD)]
        return grp("leaf", leaf, at=[x, 0, z-.012])
    about = "Mass: a brick range with a thick clay top, a brick chimney flue at the back centre. Cut: two round fire holes in the top under the woks, two arched fire mouths in front, brick joints. Added: brick arches, collars, two loose iron woks with loop ears, two iron fire doors with straps and vent slots."
    pl = {"Brick": M("brick", hollow=True), "Brick_flue": None, "Clay": M("clay"), "Iron_wok_left": M("cast_iron", hollow=True), "Iron_wok_right": M("cast_iron", hollow=True), "Iron_door_left": M("cast_iron"), "Iron_door_right": M("cast_iron")}
    pl.pop("Brick_flue")
    socks = {"smoke": sock("smoke", [0, 1.62, -D/2+.09], .1), "fire_left": sock("fire", [XS[0], .12, .2], .2), "fire_right": sock("fire", [XS[1], .12, .2], .2)}
    parts = {"wok_left": {"layers": ["Iron_wok_left"], "joint": "loose"}, "wok_right": {"layers": ["Iron_wok_right"], "joint": "loose"},
             "door_left": {"layers": ["Iron_door_left"], "joint": "hinge", "pivot": [XS[0]-.15, .25, D/2+.016], "axis": [0, 1, 0]},
             "door_right": {"layers": ["Iron_door_right"], "joint": "hinge", "pivot": [XS[1]+.15, .25, D/2+.016], "axis": [0, 1, 0]}}
    ch = [grp("chimney", ch+[box("front_clear", [0, 1.0, 0], [2, 2, 2], BR, mode="intersect")])]
    return about, tags("stove", ["wok stove", "brick stove", "kitchen range", "cooking stove", "oven"], "ground", pl, parts=parts, sockets=socks, setting=["home", "kitchen"]), \
        [L("Brick", brick+ch, .9), L("Clay", top, .8), L("Iron_wok_left", [wok(XS[0])], .45, .8), L("Iron_wok_right", [wok(XS[1])], .45, .8), L("Iron_door_left", [door(XS[0], -1)], .5, .8), L("Iron_door_right", [door(XS[1], 1)], .5, .8)]

@design("food/dumplings_plate")
def dumplings_plate():
    PO, DG, DGD, DGL = "#e9ebe6", "#ead9b0", "#c9ab78", "#f2e5c2"
    plate = [lathe("dish", [0, 0, 0], [[.17, 0], [.19, .012], [.25, .03], [.283, .052], [.286, .062]], PO), ring("foot", 0, .014, .185, .155, PO, round=.3),
             lathe("well", [0, 0, 0], [[0, .03], [.2, .033], [.245, .046], [.27, .07], [.29, .09]], PO, mode="sub")]
    blue = [ring("rim", .058, .0665, .2885, .272, BLUE, round=.4), ring("in_line", .0295, .036, .212, .203, BLUE)]
    def dumpling(n, x, y, z, turn, tilt=0):
        k = [ball("belly", [0, .034, .004], [.158, .085, .082], DG), box("flat", [0, -.05, 0], [.3, .1, .3], DGD, mode="sub"),
             spl("seam", [P(-.07, .02, -.008, .012), P(-.045, .058, -.01, .014), P(0, .074, -.01, .015), P(.045, .058, -.01, .014), P(.07, .02, -.008, .012)], DGL, blend=.01)]
        for i, px in enumerate((-.042, -.021, 0, .021, .042)):
            yy = .074-px*px*7.5
            k.append(ball(f"pleat{i}", P(px, yy, -.006), [.02, .028, .038], DGL, rotate=[0, -px*500, -px*520], blend=.003))
            k.append(box(f"crease{i}", P(px+.0105, yy-.014, .016), [.0055, .034, .05], DGD, mode="sub", rotate=[-35, 0, -px*520]))
        return grp(n, k, at=P(x, y, z), rotate=[tilt, turn, 0])
    d = []
    for i in range(6):
        a = 60*i+10
        d.append(dumpling(f"d{i}", .148*sn(a), .029, .148*cs(a), a))
    d += [dumpling("mid_a", -.035, .03, .022, 25), dumpling("mid_b", .046, .03, -.032, 205), dumpling("top", .004, .087, -.002, -50, 6)]
    about = "Mass: a shallow porcelain plate on a foot ring with a blue rim line. Added: nine crescent dumplings, six in a ring, two in the middle and one on top, each with a pleated seam. Cut: the plate well, creases between pleats, flat undersides."
    return about, tags("dumplings", ["jiaozi", "plate of dumplings", "potstickers", "gyoza", "dim sum"], "surface", {"Porcelain": M("porcelain", "glazed"), "Porcelain_blue": M("porcelain", "glazed"), "Dough": M("food")}, scale=2, setting=["home", "kitchen", "market"]), \
        [L("Porcelain", plate, .2), L("Porcelain_blue", blue, .2), L("Dough", d, .6)]

@design("food/mooncakes")
def mooncakes():
    C, CT, CD, CL = "#bd7a2e", "#d29238", "#85501d", "#e0a94c"
    def cake(n, x, y, z, turn, tilt=(0, 0)):
        R, h = .09, .082
        k = [cyl("core", [0, h/2, 0], R-.008, h, C, round=.2),
             cyl("lobes", [0, h/2, 0], .0165, h-.004, C, round=.45, repeat=rad(14, R-.012)),
             cyl("top", [0, h, 0], R-.009, .012, CT, round=.6),
             ring("top_groove", h+.001, h+.02, R-.017, R-.025, CD, mode="sub")]
        k.append(grp("flower", [almond("p", [0, 0, 0], .012, .024, .011, CL, rotate=[0, 0, 0])], at=[0, h+.005, -.033], rotate=[90, 0, 0]) if False else grp("flower", [ball(f"p{i}", P(.031*sn(60*i), h+.006, .031*cs(60*i)), [.027, .012, .042], CL, rotate=[0, 60*i, 0]) for i in range(6)]))
        k += [ball("heart", [0, h+.008, 0], [.024, .012, .024], CL), box("veins", [0, h+.013, 0], [.0045, .008, .024], CD, mode="sub", repeat=rad(6, .033))]
        for i in range(12):
            a = 30*i+15
            k.append(ball(f"dot{i}", P(.056*sn(a), h+.006, .056*cs(a)), [.012, .009, .012], CL))
        return grp(n, k, at=P(x, y, z), rotate=[tilt[0], turn, tilt[1]])
    k = [cake("a", -.094, 0, -.035, 0), cake("b", .094, 0, -.03, 25), cake("c", .006, 0, .12, 10), cake("d", 0, .083, .018, 40)]
    about = "Mass: four round moon cakes, three on the table and one stacked on them. Added: fluted sides, a domed top with a six-petal flower, a ring of dots. Cut: a groove round the top inside the fluted edge, petal veins."
    return about, tags("mooncakes", ["moon cakes", "moon cake", "mooncake", "festival cake", "pastry"], "surface", {"Pastry": M("bread")}, scale=2, setting=["home", "market"]), [L("Pastry", k, .5)]

@design("tools/abacus")
def abacus():
    W, WL, WD, BD, BDL, BR = "#99593a", "#b5714a", "#4a2a1c", "#6e4a35", "#4d372b", "#c9a24c"
    w, h = .47, .27
    frame = [box("outer", [0, h/2, 0], [w, h, .052], W, round=.06), box("lower", [0, .086, 0], [w-.05, .128, .2], WD, mode="sub"), box("upper", [0, .208, 0], [w-.05, .076, .2], WD, mode="sub"),
             box("bar_face", [0, .160, 0], [w-.02, .012, .058], WL, round=.2), box("edge_line", [0, h/2, .026], [w-.02, h-.02, .005], WD, mode="seam", blend=.004, mirror="z"),
             grp("plates", [box("p", [w/2-.02, .022, 0], [.044, .048, .056], BR, round=.08), box("q", [w/2-.02, h-.022, 0], [.044, .048, .056], BR, round=.08)], mirror="x"),
             *[cyl(f"rod{i}", [r4(.037*(i-5)), h/2, 0], .0055, h-.03, BR) for i in range(11)]]
    beads = []
    rows = [(.031+.0172*i, f"low{i}") for i in range(5)]+[(.179+.0172*i, f"up{i}") for i in range(2)]
    for y, n in rows:
        beads += [ball(f"{n}_{i}", [r4(.037*(i-5)), r4(y), 0], [.035, .019, .035], BD) for i in range(11)]
    about = "Mass: a narrow upright hardwood frame with a crossbar into two decks. Added: eleven brass rods, two beads above and five below on each, brass corner plates. Cut: the two openings, a line round the face."
    return about, tags("abacus", ["counting frame", "suanpan", "calculator", "counting beads"], "surface", {"Wood": M("lumber", "varnished"), "Wood_beads": M("lumber", "polished")},
                       parts={"beads": {"layers": ["Wood_beads"], "joint": "slide", "pivot": [0, .086, 0], "axis": [0, 1, 0]}}, setting=["home", "market", "town"]), [L("Wood", frame, .4), L("Wood_beads", beads, .3)]

@design("writing/rack_brushes")
def rack_brushes():
    W, WL, WD, BR = "#713d29", "#8b5136", "#3f2015", "#a8863c"
    X = .128
    def post(n):
        return grp(n, [box("foot", [X, .016, 0], [.04, .032, .13], W, round=.2), box("toe", [X, .014, .066], [.046, .028, .022], WD, round=.35, mirror="z"),
                       grp("brace", [spl("s", [P(X, .028, .052, .011), P(X, .045, .028, .012), P(X, .075, .035, .009), P(X, .095, .016, .012), P(X, .12, .01, .008)], WL)], mirror="z"),
                       box("square", [X, .09, 0], [.026, .13, .026], W, round=.15), cyl("shaft", [X, .235, 0], .0115, .18, W),
                       cyl("bead", [X, .165, 0], .016, .016, WL, round=.7, repeat=lin(1, 2, 1, 0, .02, 0)), cyl("bead2", [X, .285, 0], .016, .014, WL, round=.7, repeat=lin(1, 2, 1, 0, .018, 0))])
    frame = [grp("posts", [post("post")], mirror="x"),
             box("top_bar", [0, .333, 0], [.33, .022, .024], W, round=.25),
             box("rail_low", [0, .045, 0], [2*X, .02, .02], W, round=.2), box("rail_mid", [0, .105, 0], [2*X, .016, .018], W, round=.2),
             grp("panel", [box("p", [0, .075, 0], [.074, .052, .016], WL, round=.1), box("field", [0, .075, .01], [.056, .036, .01], WD, mode="sub", mirror="z"),
                           ring("unused", 0, .001, .002, .001, WL) if False else cyl("flower", [0, .075, .003], .011, .01, WL, axis="z", round=.4, mirror="z"),
                           grp("petals", [ball("p", [.017, 0, .003], [.014, .014, .01], WL)], at=[0, .075, 0], repeat=rad(6, 0, "z"))])]
    head = [spl("neck", [P(.15, .333, 0, .013), P(.172, .340, 0, .014), P(.186, .356, 0, .013)], WL), ball("skull", [.186, .360, 0], [.036, .032, .028], WL),
            spl("snout", [P(.19, .358, 0, .0105), P(.210, .355, 0, .0095), P(.216, .366, 0, .008)], WL), spl("jaw", [P(.186, .348, 0, .0085), P(.205, .338, 0, .0065)], W),
            spl("horn", [P(.182, .37, 0, .008), P(.170, .386, 0, .007), P(.150, .388, 0, .0055)], W), spl("mane", [P(.172, .35, 0, .008), P(.155, .357, 0, .007), P(.150, .372, 0, .0055)], W),
            ball("eye", [.190, .366, .0135], [.009, .009, .007], WD, mirror="z")]
    frame.append(grp("heads", [grp("head", head)], mirror="x"))
    hooks = []
    for i in range(5):
        x = -.088+.044*i
        hooks += [ring(f"loop{i}", -.004, .004, .013, .0068, BR), ]
        hooks[-1] = grp(f"loop{i}", [cyl("o", [0, 0, 0], .0145, .009, BR, axis="z", round=.3), cyl("i", [0, 0, 0], .0078, .1, BR, axis="z", mode="sub")], at=[x, .312, 0])
        hooks.append(cyl(f"collar{i}", [x, .333, 0], .0155, .01, BR, axis="x", round=.3))
    about = "Mass: an upright hardwood brush stand on two braced feet. Added: turned posts, a top bar ending in dragon heads, two low rails with a carved flower panel, five brass hanging loops for brushes. The brushes themselves are separate assets and are not built in."
    return about, tags("brush_stand", ["brush rack", "brush holder", "calligraphy stand", "brush hanger"], "surface", {"Wood": M("lumber", "carved", "varnished"), "Brass": M("brass")}, setting=["home", "palace"]), [L("Wood", frame, .4), L("Brass", hooks, .3, 1)]

@design("writing/inkstone")
def inkstone():
    ST, STL, STD, INK = "#5c6063", "#7b7f83", "#3c3f42", "#27292b"
    slab = [box("long", [0, .033, 0], [.25, .066, .27], ST, round=.04), box("wide", [0, .033, 0], [.142, .066, .38], ST, round=.04),
            cyl("corner", [.063, .033, .126], .064, .066, ST, mirror="xz", round=.12),
            box("line", [0, .02, 0], [.3, .006, .4], STD, mode="seam", blend=.006),
            box("field", [0, .072, .045], [.19, .028, .225], STL, mode="sub", round=.2),
            grp("pool", [cyl("o", [0, .072, -.06], .082, .058, INK), box("half", [0, .072, -.016], [.3, .2, .09], INK, mode="sub")], mode="sub"),
            ring("pool_lip", .062, .07, .097, .084, STL, round=.4) if False else grp("lip", [ring("r", .058, .068, .094, .082, STL, round=.4), box("back", [0, .063, .05], [.3, .1, .1], STL, mode="sub")], at=[0, 0, -.062])]
    def cloud(n, x, z, s, h):
        pts = [(x+h*s*1.5, z+s*.55)]
        for i in range(8):
            a = 90-h*0+h*i*48; r = s*(1-.09*i)
            pts.append((x+r*cs(a), z+r*sn(a)))
        return spl(n, [P(px, .064, pz, .0105) for px, pz in pts], STL)
    carve = [cloud("c0", -.062, -.147, .024, 1), cloud("c1", .002, -.157, .022, -1), cloud("c2", .064, -.147, .024, 1),
             cloud("c3", -.092, -.112, .016, -1), cloud("c4", .092, -.112, .016, 1)]
    about = "Mass: one thick stone slab with a rounded plan. Cut: the shallow grinding field, a deeper half-round ink well behind it, a parting line round the sides. Added: a raised lip round the well and carved cloud scrolls across the head."
    return about, tags("inkstone", ["ink stone", "ink slab", "calligraphy stone", "ink tray"], "surface", {"Stone": M("slate", "carved", "polished")}, scale=2, sockets={"ink": sock("ink", [0, .05, -.09], .09)}, setting=["home", "palace"]), [L("Stone", slab+carve, .35)]

@design("writing/slips_bamboo")
def slips_bamboo():
    A, B, C, CD, CO = "#cf9c56", "#ddae68", "#b9854a", "#6f4a27", "#4a3121"
    Ls = .26; xr, R = -.10, .058
    wood, cord = [], []
    for i in range(10):
        x = -.05+.0235*i
        wood.append(box(f"slip{i}", [r4(x), .006, 0], [.0222, .012, Ls-.004*(i % 3)], [A, B, A, C][i % 4], round=.15))
    n = 18
    for i in range(n):
        a = 360*i/n
        wood.append(box(f"roll{i}", P(xr+(R-.006)*sn(a), R+(R-.006)*cs(a), 0), [.0205, .012, Ls-.004*(i % 3)], [A, B, A, C][i % 4], round=.15, rotate=[0, 0, -a]))
    wood += [cyl("core_bed", [xr, R, 0], R-.012, Ls-.03, CD, axis="z"), cyl("core_bore", [xr, R, 0], R-.021, .4, CO, axis="z", mode="sub"),
             grp("coil", [cyl("o", [xr+.004, R-.003, 0], .027, Ls-.006, B, axis="z"), cyl("i", [xr+.004, R-.003, 0], .017, .4, CD, axis="z", mode="sub"), box("gap", [xr+.03, R-.01, 0], [.03, .006, .4], CD, mode="sub")]),
             box("tongue", [xr+.022, .012, 0], [.06, .012, Ls-.01], C, rotate=[0, 0, -8])]
    for j, z in enumerate((-.085, .085)):
        cord += [rod(f"cord{j}", (-.085, .012, z), (.172, .012, z), .0042, CO),
                 grp(f"band{j}", [cyl("o", [0, 0, 0], R+.003, .0085, CO, axis="z"), cyl("i", [0, 0, 0], R-.004, .1, CO, axis="z", mode="sub")], at=[xr, R, z])]
        cord.append(box(f"knots{j}", [.0187, .0125, z], [.006, .007, .012], CO, round=.6, repeat=lin(8, 1, 1, .0235, 0, 0)))
    cord.append(spl("tie", [P(.166, .012, -.03, .01), P(.195, .01, -.024, .01), P(.207, .01, 0, .01), P(.195, .01, .024, .01), P(.166, .012, .03, .01)], "#8c6a3f"))
    about = "Mass: a bamboo book half unrolled: ten flat slips joined side by side and the rest wound into a roll of slats with a coil inside. Added: two binding cords over every slip and round the roll, knots between slips, a tie loop at the free end. No writing."
    return about, tags("book", ["bamboo slips", "bamboo scroll", "ancient book", "bamboo book", "scroll"], "surface", {"Bamboo": M("bamboo"), "Cord": M("cotton")}, setting=["home", "palace", "library"]), [L("Bamboo", wood, .6), L("Cord", cord, .85)]

@design("decor/fan_folding")
def fan_folding():
    PA, PB, PT, W, WL, WD, BR = "#e8d193", "#cdb06c", "#8a6330", "#6d2b22", "#873a2c", "#3f1712", "#c3a04a"
    cy, r0, r1, half, n = .068, .098, .225, 70, 20
    step = 2*half/n
    pleats = []
    for i in range(n):
        a = -half+step*(i+.5)
        c = PA if i % 2 == 0 else PB
        yaw = 27 if i % 2 == 0 else -27
        wd = r4(math.radians(step)*r1*1.14)
        pleats.append(grp(f"pleat{i}", [grp("p", [box("leaf", [0, 0, 0], [wd, r1-r0+.02, .006], c)], at=[0, (r0+r1)/2, 0], rotate=[0, yaw, 0])], at=[0, cy, 0], rotate=[0, 0, r4(-a)]))
    def sector(nm, ro, ri, c, d=.2):
        cut = lambda n, side, ang: grp(n, [box("h", [side*r1, 0, 0], [2*r1, 4*r1, 1], c)], at=[0, cy, 0], rotate=[0, 0, ang], mode="sub")
        return grp(nm, [cyl("o", [0, cy, 0], ro, d, c, axis="z"), cyl("i", [0, cy, 0], ri, d+.1, c, axis="z", mode="sub"), cut("cut_r", 1, -half), cut("cut_l", -1, half)])
    leaf = [grp("sheet", pleats+[grp("clip", [sector("s", r1, r0, PA)], mode="intersect")]),
            grp("edge", [sector("s", r1+.002, r1-.008, PT, .016)])]
    ribs = []
    for i in range(11):
        a = -half+2*half*(i+.5)/11
        ribs.append(grp(f"rib{i}", [box("r", [0, (r0+.01)/2-.008, 0], [.0085, r0+.03, .006], WL if i % 2 else W)], at=[0, cy, -.010], rotate=[0, 0, r4(-a)]))
    ribs.append(cyl("butt", [0, cy-.014, -.006], .017, .02, W, axis="z", round=.3))
    def guard(a, z): return grp("g", [box("r", [0, r1/2-.01, 0], [.017, r1+.03, .012], W, round=.3)], at=[0, cy, z], rotate=[0, 0, r4(-a)])
    ribs.append(guard(-half-.5, -.004))
    g2 = [guard(half+.5, .002)]
    rivet = [cyl("pin", [0, cy, -.002], .011, .046, BR, axis="z", round=.3)]
    stand = [box("base", [0, .012, -.008], [.17, .024, .09], W, round=.25), box("step", [0, .028, -.008], [.11, .014, .062], WL, round=.25),
             grp("cradle", [box("cheek", [0, .054, .011], [.056, .05, .012], W, round=.3), box("cheek_b", [0, .054, -.026], [.056, .05, .012], W, round=.3),
                            cyl("notch", [0, .084, 0], .016, .2, WD, axis="z", mode="sub")]),
             box("tongue", [0, .042, -.008], [.03, .02, .04], WD)]
    about = "Mass: an open folding fan standing upright on its rivet in a small wooden stand. Repeats: twenty pleats tilted alternately into a zigzag leaf, clipped to a ring sector with a darker top edge; eleven slim ribs between two thicker guards. Added: brass rivet, stepped stand with two cheeks."
    return about, tags("fan", ["folding fan", "chinese fan", "hand fan", "paper fan"], "surface", {"Wood": M("lumber", "lacquered"), "Paper": M("paper", "painted"), "Wood_ribs": M("lumber", "lacquered"), "Wood_guard": M("lumber", "lacquered"), "Brass": M("brass")},
                       parts={"fan": {"layers": ["Paper", "Wood_ribs", "Brass"], "joint": "loose"}, "guard": {"layers": ["Wood_guard"], "joint": "hinge", "pivot": [0, cy, 0], "axis": [0, 0, 1], "on": "fan"}},
                       setting=["home", "palace"]), [L("Wood", stand, .35), L("Paper", leaf, .75), L("Wood_ribs", ribs, .35), L("Wood_guard", g2, .35), L("Brass", rivet, .3, 1)]
