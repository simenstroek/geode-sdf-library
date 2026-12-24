# SH30 part 2 (run inside sh30.py's namespace)
def rod(n, a, b, r, c, rd=.5, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}

@design("tableware/ewer_mughal")
def ewer_mughal():
    f = nspline([(.04, .03), (.055, .06), (.08, .074), (.105, .068), (.128, .045), (.145, .027), (.175, .022), (.215, .024), (.232, .034)])
    s = [turn("foot", [(.052, 0), (.055, .008), (.044, .016), (.028, .03), (.032, .046)], BR), hoop("foot_bead", .008, .053, .012, BR_L),
         turned("body", f, .04, .232, BR, k=22), hoop("waist", .044, .033, .012, BR_L), hoop("belly_band", .10, f(.10)-.001, .007, BR_L), hoop("shoulder", .132, f(.132), .009, BR_L),
         hoop("neck_ring", .185, f(.185), .012, BR_L), hoop("lip", .232, .033, .012, BR_L),
         ball("petal", [0, .072, 0], [.018, .034, .008], BR_L, repeat=rad(16, r4(f(.072)-.003))),
         cavity(f, .06, .232, .008, BR_IN, floor=.055)]
    spout = [spl("spout", [P(-.055, .068, 0, .02), P(-.09, .075, 0, .014), P(-.105, .11, 0, .0115), P(-.096, .17, 0, .0105), P(-.10, .215, 0, .01), P(-.128, .248, 0, .01)], BR, blend=.006),
             rod("tip", (-.122, .244, 0), (-.146, .25, 0), .010, BR_L)]
    handle = [spl("handle", [P(.022, .218, 0, .01), P(.055, .235, 0, .01), P(.095, .212, 0, .0105), P(.103, .16, 0, .01), P(.078, .11, 0, .01), P(.082, .083, 0, .01), P(.064, .082, 0, .01)], BR, blend=.004),
              ball("thumb", [.05, .245, 0], [.022, .022, .018], BR_L)]
    lid = [turn("lid", [(.037, .236), (.039, .244), (.031, .252), (.033, .265), (.028, .278), (.016, .288), (.006, .293)], BR), hoop("lid_rim", .241, .035, .009, BR_L),
           cyl("stem", [0, .298, 0], .007, .016, BR), ball("bead", [0, .310, 0], [.022, .019, .022], BR_L), turn("point", [(.008, .316), (.005, .328), (0, .345)], BR)]
    about = "Mass: a turned brass ewer: flared foot, round belly, long slim neck, hollow. Added: rim and neck rings, a band of raised lotus petals, a long S spout from low on the belly, an S handle with a thumb knob, a loose domed lid with a pointed finial."
    return about, tags("ewer", ["surahi", "brass jug", "aftaba", "water jug", "mughal ewer", "teapot"], "surface", {"Brass": M("brass", "polished", hollow=True), "Brass_lid": M("brass", "polished")},
                       parts={"lid": {"layers": ["Brass_lid"], "joint": "loose"}}, sockets={"water": sock("water", [-.146, .25, 0], .014, [-.95, .3, 0])}, setting=["palace", "home"]), [L("Brass", s+spout+handle, .3, 1), L("Brass_lid", lid, .3, 1)]

@design("kitchen/mortar_granite")
def mortar_granite():
    G, GL, GD = "#8b8e85", "#9a9d94", "#6c6f68"
    body = [turn("foot", [(.152, 0), (.158, .02), (.155, .055), (.14, .07)], G), hoop("foot_edge", .012, .149, .022, G),
            turn("bowl", [(.14, .06), (.175, .09), (.198, .135), (.205, .19), (.205, .205)], G), turn("band", [(.215, .20), (.222, .212), (.222, .285), (.212, .30)], GL),
            turn("cavity", [(0, .098), (.075, .108), (.125, .14), (.152, .20), (.160, .285), (.172, .305), (.19, .33)], GD, mode="sub")]
    rnd = random.Random(3); specks = []
    surf = lambda y: .157 if y < .055 else .175+(y-.09)*.6 if y < .135 else .2015 if y < .2 else .222
    for k in range(64):
        y = rnd.uniform(.015, .05) if k < 8 else rnd.uniform(.095, .285)
        a = rnd.uniform(0, 360)
        specks.append(ball(f"s{k}", at_(a, surf(y)-.0022, y), [rnd.uniform(.012, .022), rnd.uniform(.009, .016), .007], "#5a5d57" if k % 3 else "#babcb3", rotate=[0, r4(a), 0]))
    a, b = (-.055, .145, .02), (.235, .43, .02)
    d = [q-p for p, q in zip(a, b)]; n = math.sqrt(sum(v*v for v in d)); u = [v/n for v in d]
    at = lambda t: tuple(p+v*t for p, v in zip(a, u))
    pest = [rod("shaft", at(.02), at(n*.6), .046, GL, .5), rod("shaft2", at(n*.45), at(n-.02), .038, GL, .3, blend=.02),
            rod("head", at(n-.04), at(n+.012), .048, GL, .6, blend=.006), ball("tip", at(.03), .10, GL, blend=.02)]
    about = "Mass: a heavy granite mortar turned as one: a thick foot, a round bowl and a broad rim band, hollowed deep. Added: speckles of the stone, a loose pestle with a knob head leaning on the rim."
    return about, tags("mortar", ["mortar and pestle", "stone mortar", "grinder", "spice grinder", "kharal"], "surface", {"Granite": M("granite"), "Granite_pestle": M("granite", "polished")}, scale=2,
                       parts={"pestle": {"layers": ["Granite_pestle"], "joint": "loose"}}, setting=["kitchen", "home"]), [L("Granite", body+specks, .85), L("Granite_pestle", pest, .55)]

@design("kitchen/chakla_belan")
def chakla_belan():
    W, WL, WD = "#7a4a2c", "#94603a", "#5a3520"
    board = [turn("disc", [(.135, .03), (.145, .036), (.146, .054), (.14, .062)], W, round=.1), hoop("edge", .046, .1425, .010, WD),
             ring("groove", .059, .066, .126, .118, WD, mode="sub"),
             *[box(f"foot{i}", at_(a, .095, .018), [.06, .04, .034], WD, rotate=[0, a, 0], round=.12) for i, a in enumerate((60, 180, 300))]]
    q = 20; ax = (cs(q), 0, -sn(q)); y = .085
    at = lambda t: (ax[0]*t, y, ax[2]*t+.008)
    pin = [rod("roller", at(-.098), at(.098), .0245, WL, .2), rod("collar_l", at(-.112), at(-.092), .018, W, .5), rod("collar_r", at(.092), at(.112), .018, W, .5),
           rod("grip_l", at(-.168), at(-.10), .0125, WL, .6), rod("grip_r", at(.10), at(.168), .0125, WL, .6), ball("end_l", at(-.165), .03, W), ball("end_r", at(.165), .03, W)]
    about = "Mass: a thick round wooden board on three short block feet, an incised ring on top. Added: a loose rolling pin lying across it: a fat roller, collars, two turned grips with knobs."
    return about, tags("rolling_board", ["chakla belan", "rolling pin", "roti board", "pastry board", "dough roller"], "surface", {"Wood": M("teak", "polished"), "Wood_pin": M("teak", "polished")},
                       parts={"pin": {"layers": ["Wood_pin"], "joint": "loose"}}, setting=["kitchen", "home"]), [L("Wood", board, .5), L("Wood_pin", pin, .45)]

@design("kitchen/ladles_brass")
def ladles_brass():
    ry, rz = .375, .03
    railz = [rod("rail", (-.19, ry, rz), (.19, ry, rz), .0085, BR_D, .2), ball("finial", [.197, ry, rz], .027, BR_L, mirror="x"),
             grp("mount", [rod("arm", (0, ry, rz), (0, ry, -.008), .007, BR_D), cyl("plate", [0, ry, -.01], .022, .01, BR, axis="z", round=.3)], at=[.165, 0, 0], mirror="x")]
    def utensil(name, x, bowl_y, bw, bh, depth, kind):
        hz = rz+.004
        top = ry-.028
        s = [ring("hook_dummy", 0, .001, .002, .001, BR)] if False else []
        s += [grp("hook", [cyl("o", [0, 0, 0], .0175, .009, BR, axis="x", round=.3), cyl("i", [0, 0, 0], .0085, .03, BR, axis="x", mode="sub")], at=[x, ry-.006, rz]),
              grp("eye", [cyl("o", [0, 0, 0], .014, .009, BR, axis="z", round=.3), cyl("i", [0, 0, 0], .0055, .05, BR, axis="z", mode="sub")], at=[x, top, hz]),
              almond("plate", [x, top-.038, hz], .018, .036, .009, BR_L), ball("boss", [x, top-.038, hz+.004], [.014, .026, .008], BR),
              ball("knop", [x, top-.077, hz], [.02, .016, .014], BR_L),
              rod("handle", (x, top-.07, hz), (x, bowl_y+bh*.35, hz), .0062, BR, .2), rod("neck", (x, bowl_y+bh*.75, hz), (x, bowl_y+bh*.30, hz), .0085, BR, .5, blend=.012)]
        s.append(grp("bowl", [ball("o", [0, 0, 0], [bw, bh, depth*2], BR, blend=.008), ball("in", [0, -.001, depth*.55], [bw-.012, bh-.012, depth*2.1], BR_IN, mode="sub"),
                              box("front", [0, 0, depth*.35+.2], [.3, .3, .4], BR_IN, mode="sub")], at=[x, bowl_y, hz+.004], blend=.006))
        return L("Brass_"+name, s, .28, 1)
    U = [utensil("spoon", -.12, .075, .062, .092, .016, 0), utensil("serving_spoon", -.04, .056, .07, .112, .019, 0),
         utensil("small_spoon", .04, .13, .05, .07, .014, 0), utensil("ladle", .122, .052, .096, .096, .036, 1)]
    layers = [L("Brass", railz, .35, 1)]+U
    tg = {l["name"]: M("brass", "polished") for l in layers}
    parts = {l["name"][6:]: {"layers": [l["name"]], "joint": "loose"} for l in U}
    about = "Mass: a brass rail on two wall mounts with ball finials. Added: four loose utensils hung by ring hooks: spoon, serving spoon, small spoon and deep ladle, each with a shaped handle end, a knop, a slim stem and a hollow bowl facing out."
    return about, tags("ladles", ["brass spoons", "utensil rack", "kitchen utensils", "ladle", "hanging spoons"], "wall", tg, parts=parts, setting=["kitchen", "home"]), layers

@design("kitchen/tandoor")
def tandoor():
    C, CL, CD, SOOT = "#b0704a", "#bf825a", "#8c5436", "#2f2520"
    f = nspline([(.07, .365), (.22, .41), (.40, .405), (.56, .36), (.70, .285), (.80, .23), (.86, .225)])
    s = [turn("plinth", [(.44, 0), (.455, .025), (.44, .075), (.40, .095)], CD), turned("body", f, .07, .86, C, k=20),
         turn("rim", [(.235, .835), (.268, .855), (.272, .885), (.25, .905), (.215, .91)], CL),
         hoop("band1", .27, f(.27), .035, CL), hoop("band2", .645, f(.645), .035, CL),
         ball("press", [0, .27, 0], [.03, .022, .02], CD, mode="sub", repeat=rad(34, r4(f(.27)+.016))),
         ball("press2", [0, .645, 0], [.03, .022, .02], CD, mode="sub", repeat=rad(26, r4(f(.645)+.016))),
         turn("cavity", [(0, .13), (.28, .14), (.34, .24), (.335, .42), (.29, .56), (.215, .70), (.165, .82), (.17, .95)], SOOT, mode="sub"),
         grp("surround", [box("o", [0, .165, .40], [.23, .17, .10], CL, round=.15), cyl("oa", [0, .25, .40], .115, .10, CL, axis="z", round=.1)]),
         grp("vent", [box("i", [0, .175, .40], [.13, .11, .3], SOOT), cyl("ia", [0, .23, .40], .065, .3, SOOT, axis="z")], mode="sub")]
    rnd = random.Random(8)
    for i in range(9):
        a = rnd.uniform(35, 325); y = rnd.uniform(.36, .56)
        s.append(ball(f"daub{i}", at_(a, f(y)-.028, y), [.13, .09, .07], CD if i % 3 == 0 else CL, rotate=[0, r4(a), 0], blend=.02) if False else
                 grp(f"daub{i}", [ball("d", [0, 0, f(y)-.024], [rnd.uniform(.09, .15), rnd.uniform(.05, .09), .06], C)], at=[0, r4(y), 0], rotate=[0, r4(a), 0], blend=.015))
    about = "Mass: a tall thick-walled clay jar oven on a mud plinth, open mouth with a heavy rim. Added: two thumb-pressed clay bands, hand-patted daubs, an arched surround for the draught hole. Cut: the sooty inside and the draught hole."
    return about, tags("oven", ["tandoor", "clay oven", "tandoori oven", "naan oven", "bread oven"], "ground", {"Clay": M("clay", hollow=True)},
                       sockets={"fire": sock("fire", [0, .14, 0], .4), "smoke": sock("smoke", [0, .9, 0], .3)}, setting=["kitchen", "village", "street"]), [L("Clay", s, .95)]

# ------------------------------------------------------------------ food
def plate(r, c=BR):
    return [turn("plate", [(r*.82, 0), (r*.86, .008), (r*.97, .028), (r, .038)], c), turn("well", [(0, .016), (r*.80, .017), (r*.89, .024), (r*.96, .06)], BR_L, mode="sub"),
            hoop("rim", .037, r-.006, .013, BR_L)]
def samosa(n, at, rot, c, cd, R=.112):
    th, B = 27, 1.0
    d = R/2*cs(th); h = d/sn(th)
    cut = lambda i, a: grp(f"f{i}", [box("p", [0, sn(th)*(d-B/2), cs(th)*(d-B/2)], [2, B, B], c, rotate=[-th, 0, 0])], rotate=[0, a, 0], mode="intersect", blend=.022)
    body = grp("body", [box("base", [0, h/2, 0], [R*2.6, h, R*2.6], c), cut(0, 0), cut(1, 120), cut(2, 240)])
    kids = [body]
    top = (0, h*.93, 0); cor = (R*.93*sn(60), .006, R*.93*cs(60))
    for i in range(1, 6):
        t = i/6
        kids.append(ball(f"crimp{i}", [top[0]+(cor[0]-top[0])*t, top[1]+(cor[1]-top[1])*t, top[2]+(cor[2]-top[2])*t], [.023, .023, .023], cd))
    for i, (a, t) in enumerate(((0, .35), (130, .28))):
        rr = (d-h*t*sn(th))/cs(th)
        kids.append(ball(f"blister{i}", at_(a, rr-.004, h*t), [.03, .022, .014], cd, rotate=[0, a, 0]))
    return grp(n, kids, at=at, rotate=rot)

@design("food/samosas")
def samosas():
    C, CD, C2 = "#e8ae50", "#b36c24", "#dc9a3e"
    ring_ = [samosa(f"s{i}", P(.142*sn(a), .016, .142*cs(a)), [0, a+180+j, 0], C if i % 2 else C2, CD) for i, (a, j) in enumerate(((15, 10), (87, -15), (160, 5), (232, 20), (305, -8)))]
    top = [samosa("t0", [-.03, .072, .015], [8, 40, 10], C, CD), samosa("t1", [.06, .07, -.035], [-10, 160, -14], C2, CD), samosa("c", [0, .016, 0], [0, 90, 0], C2, CD)]
    about = "Mass: a wide brass plate with a rolled rim. Added: a heap of eight plump samosas, five round and three in the middle: rounded three-cornered pastries with a crimped seam of beads and browned blisters."
    return about, tags("samosas", ["samosa", "plate of food", "snacks", "indian food", "pastries"], "surface", {"Brass": M("brass", "polished", hollow=True), "Pastry": M("bread")}, scale=2,
                       setting=["kitchen", "market", "home"]), [L("Brass", plate(.28), .3, 1), L("Pastry", ring_+top, .65)]

@design("food/flatbreads")
def flatbreads():
    C, C2, CH = "#e3bd7a", "#d8ab66", "#8d5526"
    rnd = random.Random(11); s = []; y = .009
    spots = []
    for i in range(7):
        x, z = rnd.uniform(-.008, .008), rnd.uniform(-.008, .008); r = rnd.uniform(.136, .146)
        c = C if i % 2 == 0 else C2
        s.append(grp(f"roti{i}", [cyl("disc", [0, 0, 0], r, .0165, c, round=.85), cyl("lobe", [r*.14*cs(i*97), 0, r*.14*sn(i*97)], r*.9, .0155, c, round=.85, blend=.012)], at=P(x, y, z), rotate=[r4(rnd.uniform(-1.2, 1.2)), r4(i*47), r4(rnd.uniform(-1.2, 1.2))]))
        for k in range(5):
            a = rnd.uniform(0, 360)
            spots.append(ball(f"rim{i}_{k}", at_(a, r*.955, y+.001), [rnd.uniform(.018, .034), .011, rnd.uniform(.014, .024)], CH, rotate=[0, r4(a), 0]))
        y += .0138
    ytop = y-.0138+.0095
    def onfold(n, y0, pts, cc):
        out = []
        for k, (px, pz, w) in enumerate(pts):
            out.append(ball(f"{n}{k}", [px, y0, pz], [w, .006, w*.75], cc, rotate=[0, r4(k*53), 0]))
        return out
    spots += onfold("top", ytop-.0015, [(-.105, .045, .03), (-.085, -.075, .024), (.0, -.115, .032), (.095, -.07, .022), (-.12, -.015, .018), (.11, .02, .02), (-.04, .10, .022)], CH)
    fold = grp("fold", [grp("quarter", [cyl("d", [0, 0, 0], .15, .02, "#e8c687", round=.8), box("keep", [.2, 0, .2], [.4, .2, .4], C, mode="intersect", round=.03)]),
                        grp("flap", [cyl("d", [0, 0, 0], .135, .016, "#ecce92", round=.8), box("keep", [.2, 0, .2], [.4, .2, .4], C, mode="intersect", round=.03)], at=[.004, .013, .004], rotate=[0, -3, 0])],
                 at=P(-.035, ytop+.009, -.03), rotate=[0, 8, 0])
    s.append(fold)
    spots += onfold("f", ytop+.009+.0205, [(.02, .0, .028), (.045, .04, .02), (-.005, .07, .022), (.075, -.008, .018), (.012, .032, .014)], CH)
    about = "Mass: a stack of seven thin round flatbreads, each a little irregular and askew. Added: one folded in quarters on top, browned blisters on the edges and faces."
    return about, tags("flatbread", ["roti", "chapati", "naan", "bread stack", "paratha"], "surface", {"Bread": M("bread"), "Bread_char": M("bread")}, setting=["kitchen", "home", "market"]), [L("Bread", s, .85), L("Bread_char", spots, .85)]

@design("food/sweets_ladoo")
def sweets_ladoo():
    C, C2, G = "#e8981c", "#f0aa2c", "#7c9a3a"
    d = .094; st = d*.93; y = .016+d/2-.004
    balls, nuts, crumbs = [], [], []
    for i, n in enumerate((4, 3, 2, 1)):
        yy = y+i*d*.68
        rep = {"repeat": lin(n, 1, n, st, 0, st)} if n > 1 else {}
        balls.append(ball(f"tier{i}", [0, yy, 0], d, C if i % 2 == 0 else C2, **rep))
        rep = {"repeat": lin(n, 1, n, st, 0, st)} if n > 1 else {}
        nuts.append(ball(f"nut{i}", [.008, yy+d*.47, .006], [.026, .012, .019], G, **rep))
        for k, (ox, oy, oz) in enumerate(((.55, .45, .70), (-.60, .25, .76), (.05, -.05, 1.0), (.80, .60, -.05), (-.25, .80, .55), (-.9, .42, .05))):
            m = math.sqrt(ox*ox+oy*oy+oz*oz); q = d*.485/m
            crumbs.append(ball(f"crumb{i}_{k}", [ox*q, yy+oy*q, oz*q], .016, C2 if i % 2 == 0 else C, **({"repeat": lin(n, 1, n, st, 0, st)} if n > 1 else {})))
    about = "Mass: a footed brass plate. Added: a square pyramid of thirty round laddu in four tiers, grainy with crumbs, a sliver of pistachio on each."
    return about, tags("sweets", ["ladoo", "laddu", "indian sweets", "mithai", "prasad"], "surface", {"Brass": M("brass", "polished", hollow=True), "Food": M("food"), "Food_pistachio": M("food")}, scale=2,
                       setting=["temple", "festival", "market", "home"]), [L("Brass", plate(.245), .3, 1), L("Food", balls+crumbs, .9), L("Food_pistachio", nuts, .8)]

# ------------------------------------------------------------------ baskets
def basket(R0, R1, H, n, rows, c, cl, cd, t=.016, ties=16):
    """Flared woven basket: floor radius R0, mouth radius R1, height H: a thin turned wall with staggered weft lumps inside and out, a bound rim."""
    f = nspline([(0, R0), (H*.3, R0+(R1-R0)*.52), (H*.65, R0+(R1-R0)*.84), (H, R1)])
    s = [turned("wall", f, 0, H, cd, k=14), turn("hollow", [(0, t)]+[(f(y)-t, y) for y in [t+.004+(H-t-.004)*i/8 for i in range(9)]]+[(R1-t+.004, H+.05)], cd, mode="sub"),
         hoop("foot", .007, R0, .016, c)]
    rh = (H-.02)/rows
    for i in range(rows):
        y = .01+rh*(i+.5); w = 2*math.pi*f(y)/n
        for side, r in (("o", f(y)-.001), ("i", f(y)-t+.001)):
            if side == "i" and y < t+.01: continue
            s.append(grp(f"weft{side}{i}", [ball("w", [0, y, 0], [r4(w*.98), r4(rh*1.02), r4(w*.98)] if False else [r4(w*.92), r4(rh*1.0), .011], cl if i % 2 else c, repeat=rad(n, r4(r)))], rotate=[0, r4((i % 2)*180/n), 0]))
    for i in range(3):
        rr = R0*(.28+.27*i)
        s.append(hoop(f"floor{i}", t, rr, .009, c))
    s += [hoop("rim", H, R1-t*.4, t*1.5, cl, round=1), hoop("rim2", H-.014, R1-t*.3-.002, t*.9, c, round=1),
          box("tie", [0, H-.006, 0], [.014, t*1.9, t*1.75], cd, round=.5, repeat=rad(ties, r4(R1-t*.4)))]
    return s

@design("containers/basket_open")
def basket_open():
    s = basket(.125, .225, .135, 34, 6, "#b98f4a", "#d3ad66", "#977238")
    about = "Mass: a wide shallow flared bamboo basket with a thin wall. Added: six rows of staggered weave lumps inside and out, floor rings, a thick double rim with bindings."
    return about, tags("basket", ["bamboo basket", "woven basket", "tokri", "fruit basket", "wicker bowl"], "surface", {"Bamboo": M("bamboo", hollow=True)}, setting=["home", "market", "village"]), [L("Bamboo", s, .7)]

@design("food/mangoes")
def mangoes():
    b = basket(.095, .155, .105, 28, 5, "#a87c3e", "#c49a55", "#7e5c2c", t=.014, ties=14)
    b.append(cyl("bed", [0, .03, 0], .10, .03, "#7e5c2c"))
    cols = {"y": "#eeb022", "r": "#dc6a24", "g": "#9aaa30"}
    fr = {k: [] for k in cols}; stems, leaves = [], []
    spec = [(0, .09, .072, -5, "y"), (58, .092, .07, 8, "r"), (122, .088, .074, -10, "g"), (180, .09, .07, 6, "y"), (238, .09, .072, -4, "r"), (302, .088, .073, 9, "y"),
            (30, .042, .13, 14, "r"), (150, .045, .128, -12, "y"), (270, .045, .13, 10, "g"), (80, .002, .165, 6, "y")]
    for i, (a, rr, y, tilt, k) in enumerate(spec):
        x, _, z = at_(a, rr, y); yaw = a+90+tilt*2
        c = cols[k]
        fr[k].append(grp(f"m{i}", [ball("big", [-.006, 0, 0], [.084, .07, .064], c), ball("tip", [.022, -.006, 0], [.064, .048, .048], c, blend=.022)], at=[x, y, z], rotate=[0, r4(yaw), tilt]))
        stems.append(grp(f"stem{i}", [cyl("s", [-.046, .006, 0], .0055, .016, "#5b4a22", axis="x", round=.3)], at=[x, y, z], rotate=[0, r4(yaw), tilt]))
    for i, (p, yaw, tilt) in enumerate((((.045, .185, .02), -25, 12), ((-.035, .18, -.025), 150, 16), ((.012, .182, -.045), 80, 14))):
        leaves.append(grp(f"leaf{i}", [ball("blade", [0, 0, 0], [.096, .012, .062], "#4d7a2c"), box("rib", [0, .008, 0], [.085, .006, .007], "#6f9a3c")], at=P(*p), rotate=[0, yaw, tilt]))
    stems.append(cyl("twig", [.004, .192, 0], .006, .036, "#5b4a22", round=.3))
    about = "Mass: a small flared woven basket. Added: ten mangoes heaped in three tiers, yellow, orange-red and green, each a fat lopsided oval with a stalk, and three leaves on a twig on top."
    layers = [L("Bamboo", b, .75), L("Fruit", fr["y"], .45), L("Fruit_red", fr["r"], .45), L("Fruit_green", fr["g"], .45), L("Wood", stems, .8), L("Leaf", leaves, .7)]
    return about, tags("mangoes", ["basket of mangoes", "mango", "fruit basket", "fruit", "aam"], "surface", {"Bamboo": M("bamboo", hollow=True), "Fruit": M("fruit"), "Fruit_red": M("fruit"), "Fruit_green": M("fruit"), "Wood": M("wood"), "Leaf": M("leaf")},
                       setting=["market", "kitchen", "home"]), layers
