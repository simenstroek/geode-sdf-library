# SH35 part 2 (exec'd by sh35.py)

# ================================================================= desert well
@design("african/props/garden/well_desert")
def well():
    S1, S2, S3, SD = "#b79a72", "#c6ab82", "#a58862", "#6f5a40"; W, WD = "#8a5c36", "#5e3d22"
    rng = random.Random(3)
    stone = [turn("core", [(.78, 0), (.76, .5), (.74, .56)], SD), turn("apron", [(1.02, 0), (.98, .06), (.90, .09)], S3)]
    for c, (y, n, h) in enumerate(((.19, 13, .23), (.41, 12, .22))):
        for i in range(n):
            a = 360*(i+.5*c)/n
            stone.append(grp(f"st{c}_{i}", [box("b", [0, 0, .76], [r4(2*math.pi*.76/n-.025), h+rng.uniform(-.02, .025), r4(rng.uniform(.25, .31))], (S1, S2, S3)[(i+c) % 3], round=.3)], at=[0, y, 0], rotate=[0, r4(a+rng.uniform(-2, 2)), 0]))
    for i in range(10):
        a = 36*i+10
        stone.append(grp(f"cap{i}", [box("b", [0, 0, .73], [.47, .13+rng.uniform(-.015, .02), .36], (S2, S1)[i % 2], round=.3)], at=[0, .585, 0], rotate=[0, a, 0]))
    stone.append(cyl("shaft", [0, .5, 0], .55, .9, "#3a2c1e", mode="sub"))
    wood = []
    for s in (1, -1):
        x = s*.98
        wood += [spl("post", [(x, 0, 0, .10), (x+s*.02, .9, .01, .085), (x, 1.78, 0, .078)], W),
                 spl("fork_a", [(x, 1.68, 0, .07), (x, 1.92, .11, .055), (x, 2.10, .13, .042)], W),
                 spl("fork_b", [(x, 1.68, 0, .07), (x, 1.92, -.11, .055), (x, 2.08, -.13, .042)], W)]
    wood.append(rod("beam", (-1.2, 1.88, 0), (1.2, 1.90, 0), .068, WD, .15))
    py = 1.62
    pulley = [ring_z("wheel", 0, py, 0, .17, .05, .09, W), ring_z("groove", 0, py, 0, .18, .14, .025, W), cyl("hub", [0, py, 0], .06, .12, WD, axis="z", round=.3)]
    pulley[1] = grp("groove", [cyl("g", [0, py, 0], .20, .035, WD, axis="z"), cyl("gi", [0, py, 0], .13, .3, WD, axis="z", mode="sub")], mode="sub")
    pulley = [pulley[0], pulley[1], pulley[2], box("spoke", [0, py, 0], [.27, .045, .05], W, repeat=None)]
    pulley.pop()
    hang = [box("strap", [0, 1.72, s*.075], [.07, .34, .032], WD, round=.3) for s in (1, -1)]
    wood += hang+[rod("pin", (0, py, -.10), (0, py, .10), .028, "#4a2f1c")]
    bx_, by = -.15, .95
    rope = [spl("rope_b", [(-.14, py, 0, .025), (-.15, 1.3, 0, .025), (bx_, by+.28, 0, .025)], "#c4a66a"),
            spl("rope_top", [(-.14, py, 0, .025), (-.10, py+.11, 0, .025), (0, py+.155, 0, .025), (.10, py+.11, 0, .025), (.14, py, 0, .025)], "#c4a66a"),
            spl("rope_d", [(.14, py, 0, .025), (.45, 1.15, .28, .025), (.74, .66, .45, .025)], "#c4a66a"),
            spl("coil", [(.74+.02*math.sin(i*.6), .665+.0022*i, .45+.0, .026) for i in range(2)], "#c4a66a")]
    rope += [tor(f"coil{i}", (.60, .665+.038*i, .46), .13-.01*i, .025, "#c4a66a", rot=(90, 0, 0), m=16) for i in range(3)]
    bucket = [turn("skin", [(.09, 0), (.15, .03), (.17, .11), (.135, .22), (.15, .28)], "#8a5530", at=(bx_, by-.14, 0)),
              cyl("mouth", [bx_, by+.15, 0], .125, .22, "#4a2a18", mode="sub"), tor("hoop", (bx_, by+.135, 0), .148, .022, "#5a3520", rot=(90, 0, 0), m=16),
              tor("bail", (bx_, by+.135, 0), .14, .018, "#5a3520", a0=0, a1=180, m=10),
              ball("knot", [bx_, by+.28, 0], .07, "#5a3520")]
    bucket += [spl(f"stitch{i}", [(bx_+.168*sn(a), by-.11, .168*cs(a), .011), (bx_+.178*sn(a), by-.03, .178*cs(a), .011), (bx_+.145*sn(a), by+.07, .145*cs(a), .011)], "#5a3520") for i, a in enumerate((20, 140, 260))]
    about = "Mass: a desert well: a ring of two courses of rough sandstone blocks with flat cap stones on a low apron, two forked timber posts carrying a beam, a hanging pulley with a rope, a stitched leather bucket over the mouth and the free end coiled on the rim. Water socket down the shaft."
    return about, tags("well", ["desert well", "water well", "draw well", "pulley well", "oasis well"], "ground",
                       {"Stone": M("sandstone"), "Wood": M("log"), "Wood_pulley": M("lumber"), "Rope": M("rope"), "Leather_bucket": M("leather", hollow=True)},
                       parts={"pulley": {"layers": ["Wood_pulley"], "joint": "spin", "pivot": [0, py, 0], "axis": [0, 0, 1]},
                              "bucket": {"layers": ["Leather_bucket"], "joint": "slide", "pivot": [bx_, by, 0], "axis": [0, 1, 0]}},
                       sockets={"water": sock("water", [0, .15, 0], 1.0)}, setting=["desert", "village"]), \
        [L("Stone", stone, .95), L("Wood", wood, .75), L("Wood_pulley", pulley, .6), L("Rope", rope, .9), L("Leather_bucket", bucket, .6)]

# ================================================================= umbrella acacia
def mix(a, b, t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))

@design("african/props/plants/tree_acacia_umbrella")
def acacia():
    BK, BK2 = "#7a5a40", "#8d6b4c"; G1, G2, G3 = "#57772b", "#6f9036", "#43601f"
    rng = random.Random(21)
    wood = [spl("bole", [(0, 0, 0, .25), (.04, .5, 0, .18), (-.06, 1.3, .03, .155), (.02, 1.9, 0, .15)], BK, .08)]
    for i in range(5):
        a = i*1.26+.3
        wood.append(spl(f"root{i}", [(.05*math.sin(a), .32, .05*math.cos(a), .12), (.28*math.sin(a), .08, .28*math.cos(a), .08), (.52*math.sin(a), .02, .52*math.cos(a), .035)], BK, .08))
    limbs = [((-1.0, 2.9, .2), (-1.95, 3.85, .45)), ((.9, 2.95, -.15), (1.9, 3.95, -.4)), ((.25, 2.8, .7), (.55, 3.9, 1.55)), ((-.2, 3.0, -.7), (-.45, 4.05, -1.6))]
    tips = []
    for i, (m, e) in enumerate(limbs):
        st = (-.02, 1.75+.1*(i > 1), 0)
        wood.append(spl(f"limb{i}", [(*st, .13), (*m, .095), (*e, .045)], BK2 if i % 2 else BK, .05))
        tips.append(e)
        for j, s in enumerate((-1, 1)):
            end = (e[0]*(1.0+.18*j)+s*.45*(e[2]/(abs(e[0])+abs(e[2]))), e[1]+.12*j, e[2]*(1.0+.18*j)-s*.45*(e[0]/(abs(e[0])+abs(e[2]))))
            wood.append(spl(f"twig{i}_{j}", [(*m, .06), (*mix(m, end, .6), .042), (*end, .028)], BK, .03))
            tips.append(end)
    wood += [spl("lead", [(.02, 1.85, 0, .11), (.12, 2.8, .05, .08), (0, 3.55, -.05, .055), (.1, 4.25, 0, .03)], BK, .05)]
    pads = [(t, .66 if i % 3 == 0 else .55) for i, t in enumerate(tips)]+[((.1, 4.35, 0), .95), ((-.85, 4.25, .25), .8), ((.9, 4.3, .1), .78), ((0, 4.2, .85), .75), ((.05, 4.25, -.85), .75), ((-1.35, 4.05, -.7), .6), ((1.35, 4.05, .8), .6)]
    leaf = []
    for i, ((x, y, z), r) in enumerate(pads):
        y = max(y, 3.95)+.05
        g = [ball("core", [0, 0, 0], [r*1.65, r*.42, r*1.65], G3)]
        for j in range(11):
            t = (j+.5)/11; rr = r*math.sqrt(t)*.93; az = j*2.39996+i
            col = (G1, G2, G1)[j % 3]
            g.append(ball(f"t{j}", [r4(rr*math.sin(az)), r4(r*.17*(1-t)+rng.uniform(-.03, .05)), r4(rr*math.cos(az))], [r*.62, r*.23, r*.46], col, rotate=[rng.uniform(-14, 14), r4(math.degrees(az)), rng.uniform(-14, 14)]))
        for j in range(6):
            az = j*1.05+i
            g.append(ball(f"under{j}", [r4(r*.78*math.sin(az)), r4(-r*.07), r4(r*.78*math.cos(az))], [r*.54, r*.2, r*.4], G3, rotate=[0, r4(math.degrees(az)), 0]))
        leaf.append(grp(f"pad{i}", g, at=P(x, y, z)))
    about = "Mass: an umbrella thorn acacia: a slim leaning trunk on short roots forking into five rising limbs with side twigs, carrying a wide flat crown of overlapping flattened leaf pads built of many small leaf lobes, ragged at the edge."
    return about, tags("tree", ["acacia", "umbrella thorn", "savanna tree", "african tree", "thorn tree"], "ground", {"Wood": M("log"), "Leaf": M("leaf", hollow=True)}, setting=["desert", "garden"]), \
        [L("Wood", wood, .9), L("Leaf", leaf, .85)]

# ================================================================= banana
@design("african/props/plants/tree_banana")
def banana():
    ST1, ST2, STD = "#8d9a45", "#a3aa55", "#6b6a32"; LF, LF2, LF3, RIB = "#4f8a2c", "#66a036", "#3c7124", "#b5c464"
    rng = random.Random(6)
    stem = [turn("stem", [(.21, 0), (.185, .25), (.14, .9), (.115, 1.5), (.095, 1.95), (.06, 2.2)], ST1)]
    for i, (y, a) in enumerate(((.55, 20), (.95, 150), (1.35, 270), (1.7, 70))):
        r = .185-.05*y
        stem.append(spl(f"sheath{i}", [(r*sn(a), .02, r*cs(a), .06), (r*sn(a+25), y*.6, r*cs(a+25), .045), ((r+.05)*sn(a+50), y, (r+.05)*cs(a+50), .02)], ST2 if i % 2 else STD))
    stem.append(spl("sucker", [(.24, 0, .12, .085), (.32, .35, .18, .05), (.34, .62, .2, .025)], ST2))
    leaves, ribs = [], []
    def leaf(n, yaw, y0, el0, droop, length, width, col, splits):
        k = 9; pts = [(0.0, y0)]; els = []
        x, y = 0.0, y0
        for i in range(k):
            el = el0-droop*((i+.5)/k)**1.4; els.append(el)
            x += length/k*cs(el); y += length/k*sn(el); pts.append((x, y))
        def at(t):
            i = min(k-1, int(t*k)); u = t*k-i
            return (pts[i][0]*(1-u)+pts[i+1][0]*u, pts[i][1]*(1-u)+pts[i+1][1]*u, els[i])
        g = []
        for j in range(7):
            t = .24+.76*(j+.5)/7; px, py, el = at(t)
            w = width*max(.28, math.sin(math.pi*min(.97, (t-.12)/.9))**.6)
            for s in (1, -1):
                g.append(ball(f"b{j}{s}", [r4(px), r4(py+.035), r4(s*w*.22)], [length*.26, .055, w*.62], col, rotate=[r4(-s*14), 0, r4(el)], blend=.012))
        for j, (t, s) in enumerate(splits):
            px, py, el = at(t); w = width*.55
            g.append(box(f"split{j}", [r4(px), r4(py), r4(s*(w*.72))], [.045, .5, w], LF3, mode="sub", rotate=[0, r4(-s*28), r4(el)]))
        leaves.append(grp(n, g, rotate=[0, yaw, 0]))
        mid = [(px, py+.045, 0, .042-.032*i/k) for i, (px, py) in enumerate(pts)]
        ribs.append(grp(n+"_rib", [spl("rib", mid, RIB)], rotate=[0, yaw, 0]))
    for i, (yaw, y0, el0, droop, ln, w, col, sp) in enumerate((
            (10, 1.85, 58, 100, 1.55, .58, LF, ((.55, 1), (.75, -1))), (80, 2.0, 68, 80, 1.45, .55, LF2, ((.62, -1),)), (150, 1.7, 40, 100, 1.45, .55, LF3, ((.5, 1), (.68, 1), (.6, -1))),
            (222, 2.05, 72, 75, 1.35, .52, LF, ((.7, 1),)), (292, 1.9, 50, 108, 1.55, .56, LF2, ((.45, -1), (.72, 1))), (335, 2.12, 82, 40, 1.05, .34, LF2, ()),
            (115, 1.55, 15, 100, 1.2, .46, "#8a8a34", ((.5, -1), (.7, -1), (.55, 1))))):
        leaf(f"leaf{i}", yaw, y0, el0, droop, ln, w, col, sp)
    # hanging bunch and bud
    a = 40; d = (sn(a), cs(a))
    stalk = [spl("stalk", [(0, 2.05, 0, .05), (.28*d[0], 2.18, .28*d[1], .038), (.50*d[0], 1.90, .50*d[1], .032), (.52*d[0], 1.40, .52*d[1], .028), (.52*d[0], .98, .52*d[1], .022)], STD)]
    fruit = []
    for i, y in enumerate((1.74, 1.57, 1.40, 1.25)):
        cx, cz = .515*d[0], .515*d[1]; n = 8-i//2
        for j in range(n):
            b = 360*j/n+i*23; r = .12-.008*i
            fruit.append(spl(f"f{i}_{j}", [(cx+.02*sn(b), y, cz+.02*cs(b), .024), (cx+r*sn(b), y-.015, cz+r*cs(b), .035), (cx+(r+.035)*sn(b), y+.11, cz+(r+.035)*cs(b), .017)], "#c9b83a" if i < 2 else "#a9b53a"))
    bud = [turn("bud", [(.001, -.20), (.055, -.14), (.095, -.04), (.09, .04), (.05, .10), (.02, .12)], "#6e2447", at=(.52*d[0], 1.0, .52*d[1])),
           spl("bract", [(.52*d[0]+.07, 1.04, .52*d[1], .04), (.52*d[0]+.13, .96, .52*d[1], .028), (.52*d[0]+.14, .86, .52*d[1], .012)], "#8c2f58")]
    about = "Mass: a banana plant: a thick layered false stem with a young sucker, seven broad arching leaves folded along pale midribs and torn into the edges, and a hanging bunch of upturned fingers on a bent stalk ending in a purple bud."
    return about, tags("banana_plant", ["banana tree", "banana", "plantain", "tropical plant", "jungle plant"], "ground",
                       {"Stem": M("herb"), "Leaf": M("leaf", hollow=True), "Leaf_rib": M("leaf"), "Fruit": M("fruit"), "Flower": M("flower")}, setting=["garden", "farm"]), \
        [L("Stem", stem+stalk, .75), L("Leaf", leaves, .65), L("Leaf_rib", ribs, .65), L("Fruit", fruit, .55), L("Flower", bud, .5)]

# ================================================================= tagine
@design("african/props/food/couscous_tagine")
def tagine():
    TC, TCD, BAND, CR = "#b25a32", "#7f3a22", "#2f5f86", "#e8d9b0"
    bx0 = -.085
    pot = [turn("dish", [(.085, 0), (.095, .018), (.13, .028), (.158, .058), (.164, .078), (.156, .082)], TC),
           turn("well", [(.001, .042), (.11, .046), (.142, .072), (.15, .10)], TCD, mode="sub"),
           tor("rim", (0, .08, 0), .155, .009, TCD, rot=(90, 0, 0), m=22), tor("band", (0, .052, 0), .151, .006, BAND, rot=(90, 0, 0), m=22)]
    pot += [box(f"tooth{i}", [r4(.147*sn(a)), .066, r4(.147*cs(a))], [.017, .017, .012], CR, rotate=[0, a, 45]) for i, a in enumerate(range(0, 360, 24))]
    rng = random.Random(12)
    grain = [turn("mound", [(.146, .045), (.14, .072), (.11, .092), (.06, .108), (.001, .114)], "#dcb45e")]
    for i in range(46):
        t = (i+.5)/46; r = .132*math.sqrt(t); a = i*2.39996
        grain.append(ball(f"g{i}", [r4(r*math.sin(a)), r4(.11-.035*t), r4(r*math.cos(a))], .02, "#e6c676" if i % 2 else "#d3a94f", blend=.006))
    veg, meat = [], [ball("meat", [0, .132, 0], [.10, .07, .085], "#8a4522"), ball("meat2", [.028, .152, .016], [.055, .045, .055], "#75381b", blend=.01),
                     rod("bone", (-.02, .14, -.01), (-.075, .182, -.034), .009, "#e8ddc4"), ball("knob", [-.078, .185, -.036], .025, "#e8ddc4")]
    for i in range(6):
        a = 60*i+15; x, z = .085*sn(a), .085*cs(a)
        veg.append(spl(f"carrot{i}", [(x*.72, .128, z*.72, .019), (x*1.05, .11, z*1.05, .015), (x*1.4, .088, z*1.4, .007)], "#d8661f"))
        a2 = a+30; x2, z2 = .09*sn(a2), .09*cs(a2)
        veg.append(spl(f"courgette{i}", [(x2*.45, .122, z2*.45, .016), (x2*1.2, .098, z2*1.2, .015)], "#5f7f2c") if i % 2 else ball(f"chick{i}", [r4(x2), .11, r4(z2)], .032, "#c99a3c"))
        veg.append(ball(f"olive{i}", [r4(.052*sn(a+40)), .122, r4(.052*cs(a+40))], [.026, .022, .022], "#56651f" if i % 2 else "#3a2a3a"))
    food = [grp("g", q, at=[0, 0, 0]) for q in (grain, veg, meat)]
    # the cone lid, leaning against the dish on the right
    lid = [turn("cone", [(.122, 0), (.126, .012), (.11, .03), (.078, .085), (.048, .14), (.026, .175), (.022, .19), (.036, .205), (.035, .218), (.018, .228), (.001, .23)], TC),
           turn("in", [(.108, -.01), (.09, .035), (.05, .11), (.001, .16)], TCD, mode="sub"),
           turn("lip_band", [(.123, .014), (.115, .028), (.106, .044)], BAND)]
    lid[2] = tor("lip_band", (0, .03, 0), .108, .006, BAND, rot=(90, 0, 0), m=22)
    lid += [tor("mid_band", (0, .10, 0), .070, .005, CR, rot=(90, 0, 0), m=20), tor("neck_band", (0, .178, 0), .025, .005, BAND, rot=(90, 0, 0), m=14)]
    lg = grp("lid", lid, at=[.238, .0, -.01])
    shift = lambda kids, n: [grp(n, kids, at=[bx0, 0, 0])]
    lg = grp("lid_pos", [lg], at=[bx0, 0, 0])
    about = "Mass: a round terracotta tagine base with a painted band, filled with one mound of couscous, a piece of lamb on the bone in the middle, carrots, courgettes, chickpeas and olives around it; the tall cone lid with a knob stands beside it, touching. Unlit, no steam."
    return about, tags("tagine", ["couscous", "tajine", "moroccan food", "stew pot", "clay pot"], "surface",
                       {"Terracotta": M("terracotta", "glazed", hollow=True), "Terracotta_lid": M("terracotta", "glazed", hollow=True), "Food_grain": M("food"), "Food_veg": M("vegetable"), "Food_meat": M("lamb")},
                       parts={"lid": {"layers": ["Terracotta_lid"], "joint": "loose"}}, setting=["home", "kitchen"]), \
        [L("Terracotta", shift(pot, "p"), .45), L("Terracotta_lid", [lg], .45), L("Food_grain", shift(grain, "gr"), .9), L("Food_veg", shift(veg, "v"), .55), L("Food_meat", shift(meat, "m"), .65)]

# ================================================================= Zimbabwe bird
@design("african/props/statues/statue_zimbabwe_bird")
def bird():
    C, CL_, D = "#a3aa95", "#b4bba6", "#666d5c"
    col = [bx("base", -.24, .24, 0, .09, -.21, .21, D, .12)]
    col.append(grp("shaft", [turn("s", [(.155, .06), (.135, .55), (.112, 1.02), (.115, 1.06)], C),
                             box("flat_f", [0, .6, .20], [.5, 1.3, .15], C, mode="sub", rotate=[-2.2, 0, 0], mirror="z"),
                             box("flat_s", [.20, .6, 0], [.15, 1.3, .5], C, mode="sub", rotate=[0, 0, 2.2], mirror="x")]))
    for i, y in enumerate((.64, .80)):
        for k, rot in enumerate((0, 90, 180, 270)):
            d = .128-.026*(y-.3)
            pts = [(-.09+.045*j, y+(.04 if j % 2 else -.04), d-.006, .016) for j in range(5)]
            col.append(grp(f"zz{i}_{k}", [{**spl("z", pts, CL_), "curvature": 0}], rotate=[0, rot, 0]))
    col.append(bx("abacus", -.15, .15, 1.04, 1.11, -.14, .14, CL_, .15))
    # the bird: upright, faces +z
    b = [spl("body", [(0, 1.24, -.035, .068), (0, 1.33, .0, .105), (0, 1.43, .018, .092), (0, 1.51, .022, .058), (0, 1.56, .03, .048)], C, blend=.03),
         ball("head", [0, 1.60, .045], [.108, .11, .13], C, blend=.015),
         spl("beak", [(0, 1.605, .085, .036), (0, 1.59, .135, .026), (0, 1.553, .15, .011)], CL_),
         box("mouth", [0, 1.572, .13], [.1, .008, .08], D, mode="sub", rotate=[18, 0, 0]),
         ball("eye", [.048, 1.618, .065], [.028, .03, .03], D, mirror="x"),
         tor("eyering", (.05, 1.618, .066), .022, .006, CL_, rot=(0, 90, 0), m=12), tor("eyering2", (-.05, 1.618, .066), .022, .006, CL_, rot=(0, 90, 0), m=12)]
    b.append(grp("wing", [spl("w", [(.072, 1.46, .02, .045), (.098, 1.35, -.01, .05), (.082, 1.23, -.065, .034), (.04, 1.13, -.10, .016)], CL_),
                          spl("f1", [(.142, 1.40, -.005, .009), (.128, 1.27, -.045, .009), (.075, 1.16, -.09, .007)], D, mode="sub"),
                          spl("f2", [(.14, 1.42, .03, .009), (.135, 1.30, .002, .009), (.11, 1.21, -.04, .007)], D, mode="sub")], mirror="x"))
    b.append(box("tail", [0, 1.14, -.11], [.10, .24, .04], C, round=.2, rotate=[18, 0, 0]))
    b.append(box("tail_cut", [0, 1.11, -.135], [.012, .18, .06], D, mode="sub", rotate=[18, 0, 0]))
    b.append(grp("leg", [spl("shin", [(.048, 1.24, .02, .045), (.052, 1.17, .06, .030), (.052, 1.12, .065, .025)], C),
                         *[spl(f"toe{j}", [(.052, 1.128, .062, .022), (.052+dx, 1.12, .13, .017), (.052+dx*1.3, 1.085, .148, .012)], C) for j, dx in enumerate((-.028, .004, .034))]], mirror="x"))
    zz = [(.075*sn(a), 1.515+(.022 if i % 2 else -.022), .024+.072*cs(a), .010) for i, a in enumerate(range(0, 361, 30))]
    b.append({**spl("collar", zz, D), "curvature": 0})
    about = "Mass: a soapstone bird of plain planes standing upright on a squat cap on a tapering eight-sided pillar with a plinth. Cut: beak line, feather grooves, tail split, pillar flats. Added: ringed eyes, zigzag collar, two zigzag bands on the pillar, gripping toes."
    return about, tags("statue", ["zimbabwe bird", "soapstone bird", "bird statue", "stone bird", "totem"], "ground", {"Stone": M("stone", "carved", "polished")}, depicts="bird", setting=["ruins", "temple"]), [L("Stone", col+[grp("bird", up(b, 1.3), at=[0, -.30, 0])], .6)]

# ================================================================= colon figure
@design("latin_american/props/religious/cross_roadside")
def shrine():
    PL, PLD = "#e9ddc0", "#c6b592"; TB, TY, TW, TG = "#2a5c9a", "#d99a26", "#efe8d6", "#3f7a55"; RT, RTD = "#b45632", "#8a3d24"
    W, WD, IR = "#7a4a2c", "#4a2f20", "#45474a"
    stone = [bx("base", -.30, .30, 0, .13, -.26, .26, "#9a917f", .15)]
    rng = random.Random(14)
    for i in range(9):
        a = 40*i
        stone.append(box(f"rock{i}", [r4(.27*sn(a)), .08+rng.uniform(-.01, .03), r4(.24*cs(a))], [rng.uniform(.17, .23), rng.uniform(.13, .19), rng.uniform(.15, .2)], ("#a69d8a", "#8d8472", "#b0a794")[i % 3], round=.55, rotate=[rng.uniform(-10, 10), a+rng.uniform(-15, 15), rng.uniform(-10, 10)]))
    wood = [bx("post", -.065, .065, .1, .87, -.065, .065, W, .15), bx("shelf", -.29, .29, .84, .90, -.17, .24, WD, .15),
            spl("brace_r", [(.055, .62, 0, .028), (.21, .85, 0, .028)], WD), spl("brace_l", [(-.055, .62, 0, .028), (-.21, .85, 0, .028)], WD), spl("brace_f", [(0, .62, .055, .028), (0, .85, .19, .028)], WD)]
    house = [bx("body", -.25, .25, .89, 1.36, -.15, .15, PL, .05),
             grp("gable", [bx("g", -.25, .25, 1.34, 1.54, -.15, .15, PL), box("cut", [.20, 1.56, 0], [.2, .6, .5], PL, mode="sub", rotate=[0, 0, 55], mirror="x")]),
             grp("niche", [bx("o", -.14, .14, .945, 1.23, -.07, .3, "#3f6f9e"), cyl("a", [0, 1.23, .115], .14, .37, "#3f6f9e", axis="z")], mode="sub"),
             bx("sill", -.17, .17, .92, .955, .10, .19, PLD, .2)]
    tiles = []
    def tile(n, x, y, col): tiles.extend([box(n, P(x, y, .152), [.062, .062, .022], col, round=.08), box(n+"d", P(x, y, .163), [.026, .026, .012], TW if col != TW else TB, rotate=[0, 0, 45])])
    for i, y in enumerate((.955, 1.022, 1.089, 1.156, 1.223)):
        for s in (1, -1): tile(f"j{i}{s}", s*.188, y, TB if i % 2 == 0 else TY)
    for i, a in enumerate(range(0, 181, 30)):
        tile(f"v{i}", .188*cs(a), 1.232+.188*sn(a) if 0 < a < 180 else 1.29, TG if i % 2 else TB) if 0 < a < 180 else None
    cross_in = [bx("v", -.019, .019, .99, 1.29, -.07, -.045, WD), bx("h", -.075, .075, 1.17, 1.21, -.07, -.045, WD)]
    roof = []
    for s in (1, -1):
        sl = [box("deck", [0, 0, 0], [.37, .045, .40], RTD)]
        for i in range(6):
            sl.append(rod(f"roll{i}", (-.175, .028, -.165+i*.066), (.19, .022, -.165+i*.066), .028, RT, .4))
        roof.append(grp(f"slope{s}", [grp("s", sl, at=[.162, 0, 0])], at=[0, 1.60, 0], rotate=[0, 0, -35]) if s > 0 else
                    grp(f"slope{s}", [grp("t", [grp("s", sl, at=[.162, 0, 0])], rotate=[0, 0, -35])], at=[0, 1.60, 0], rotate=[0, 180, 0]))
    roof.append(rod("ridge", (0, 1.615, -.21), (0, 1.615, .21), .035, RT, .4))
    cross = [bx("v", -.024, .024, 1.60, 1.94, -.022, .022, IR, .2), bx("h", -.11, .11, 1.80, 1.848, -.022, .022, IR, .2)]
    cross += [ball(f"tip{i}", [x, y, 0], .055, IR) for i, (x, y) in enumerate(((-.11, 1.824), (.11, 1.824), (0, 1.945)))]
    wax, cups, sk = [], [], {}
    for i, (x, h) in enumerate(((-.21, .10), (.21, .075))):
        cups += [cyl(f"cup{i}", [x, .908, .195], .042, .022, IR, round=.2)]
        wax += [cyl(f"wax{i}", [x, .915+h/2, .195], .024, h, "#efe3c2", round=.3), ball(f"drip{i}", [x+.018, .915+h*.7, .20], [.018, .035, .018], "#efe3c2")]
        sk[f"flame_{i+1}"] = sock("fire", [x, .915+h, .195], .03)
    about = "Mass: a wayside shrine: a timber post braced under a shelf, set in a cairn of stones; a small gabled plaster house with an arched niche and a wooden cross inside, framed by glazed tiles, a two-slope clay tile roof and an iron cross on the ridge; two melted-on candle stubs in iron cups. Unlit, no flowers."
    return about, tags("shrine", ["roadside shrine", "wayside cross", "nicho", "altar", "memorial"], "ground",
                       {"Stone": M("stone"), "Wood": M("lumber", "weathered") if False else M("lumber"), "Plaster": M("plaster", hollow=True), "Tile": M("porcelain", "glazed"), "Terracotta": M("roof_tile", hollow=True), "Metal": M("wrought_iron"), "Wax": M("wax")},
                       sockets=sk, setting=["road", "village"]), \
        [L("Stone", stone, .95), L("Wood", wood+cross_in, .75), L("Plaster", house, .9), L("Tile", tiles, .25), L("Terracotta", roof, .7), L("Metal", cross+cups, .5, 1), L("Wax", wax, .5)]

# ================================================================= sugar mill
@design("latin_american/props/workshop/trapiche_mill")
def trapiche():
    W, WL, WD, END = "#8a5a33", "#a87745", "#5c3a20", "#bd9060"; IR = "#4f5357"
    frame = [bx("sill", -.95, .95, 0, .17, -.32, .32, WD, .08), bx("foot", .74, .92, 0, .12, -.55, .55, W, .1, mirror="x"),
             bx("bed", -.90, .90, .50, .70, -.24, .24, W, .08), bx("cap", -.95, .95, 1.62, 1.83, -.24, .24, W, .08),
             bx("post", .66, .84, .1, 2.0, -.14, .14, WD, .1, mirror="x"), bx("tenon", .84, .93, 1.67, 1.77, -.06, .06, END, .1, mirror="x"),
             bx("wedge", .86, .91, 1.62, 1.83, -.03, .03, WD, .15, mirror="x"),
             spl("brace", [(.72, .15, .46, .05), (.75, .68, .12, .05)], W, mirror="xz")]
    for x in (-.4, 0, .4):
        frame.append(cyl("hole_bed", [x, .70, 0], .10, .06, "#2e1c10", mode="sub"))
    frame += [ball(f"peg{i}", [sx*.75, y, .15], .055, END) for i, (sx, y) in enumerate(((1, .6), (-1, .6), (1, 1.72), (-1, 1.72)))]
    # juice tray under the rollers, with a spout to the front
    frame += [grp("tray", [bx("t", -.62, .62, .68, .80, -.30, .36, WL, .08), bx("in", -.57, .57, .715, .9, -.25, .31, "#4a2e18", mode="sub"),
                           cyl("clear", [-.40, .76, 0], .02, .2, "#4a2e18", mode="sub")]),
              grp("spout", [bx("s", -.07, .07, .685, .755, .34, .60, WL, .1), bx("sin", -.035, .035, .715, .8, .28, .65, "#4a2e18", mode="sub")])]
    layers, parts, tl = [], {}, {"Wood": M("lumber", hollow=False) if False else M("lumber"), "Metal": M("wrought_iron")}
    iron = []
    for k, x in enumerate((-.385, 0, .385)):
        top = 2.22 if k == 1 else 1.60
        g = [cyl("drum", [x, 1.20, 0], .175, .66, WL, round=.04), rod("axle", (x, .62, 0), (x, top, 0), .07, W, .1),
             cyl("hoop_a", [x, .89, 0], .185, .045, WD, round=.3), cyl("hoop_b", [x, 1.28, 0], .185, .045, WD, round=.3)]
        g.append(grp("teeth", [box("tooth", [0, 0, 0], [.062, .10, .06], WD, round=.15)], at=[x, 1.46, 0], repeat=None) if False else
                 box("tooth", [x, 1.45, 0], [.07, .11, .055], END, round=.2, repeat=rad(12, .185)))
        g.append(box("flute", [x, 1.085, 0], [.022, .34, .022], WD, mode="sub", repeat=rad(14, .176)))
        layers.append(L(f"Wood_roller{k+1}", g, .65))
        tl[f"Wood_roller{k+1}"] = M("lumber")
        parts[f"roller{k+1}"] = {"layers": [f"Wood_roller{k+1}"], "joint": "spin", "pivot": [x, 1.2, 0], "axis": [0, 1, 0]}
    beam = [spl("sweep", [(0, 2.17, 0, .085), (.55, 2.30, .12, .08), (1.10, 2.20, .34, .07), (1.62, 1.72, .60, .055), (1.85, 1.25, .72, .045)], W),
            spl("tail", [(.02, 2.17, 0, .08), (-.5, 2.19, -.09, .05)], W),
            bx("collar", -.12, .12, 2.07, 2.27, -.12, .12, WD, .2),
            rod("yoke", (1.71, 1.29, .98), (1.95, 1.29, .46), .04, WD, .3)]
    layers.append(L("Wood_beam", beam, .7)); tl["Wood_beam"] = M("log")
    parts["beam"] = {"layers": ["Wood_beam"], "joint": "spin", "pivot": [0, 2.17, 0], "axis": [0, 1, 0], "on": "roller2"}
    iron = [bx(f"strap", .655, .845, 1.55, 1.59, -.15, .15, IR, 0, mirror="x"), bx("strap2", .655, .845, .73, .77, -.15, .15, IR, mirror="x"),
            bx("cap_band", -.56, -.50, 1.615, 1.835, -.245, .245, IR, mirror="x")]
    about = "Mass: an ox-driven trapiche: a timber frame of two posts, a sill on feet, a bed beam and a wedged cap; three upright fluted wooden rollers with cog teeth meshing above them; a long curved sweep on the middle roller's head ending in a yoke bar; a juice tray with a spout below. No cane, no juice."
    return about, tags("sugar_mill", ["trapiche", "cane press", "sugar cane mill", "roller mill", "press"], "ground", tl, parts=parts,
                       sockets={"juice": sock("water", [0, .74, .05], .5)}, setting=["farm", "workshop"]), \
        [L("Wood", frame, .75), L("Metal", iron, .5, 1)]+layers

# ================================================================= mezcal still
@design("latin_american/props/workshop/still_mezcal")
def still():
    BR1, BR2, BR3, MO = "#a9522f", "#bd6238", "#8f4327", "#c4ad8c"; CU, CUL, CUD = "#c06f40", "#d98a55", "#8a4a2a"
    W, WD, IR = "#8a5c36", "#5c3b22", "#4a4e52"
    sx = -.45
    brick = [cyl("core", [sx, .34, 0], .545, .68, MO)]
    for c in range(6):
        y = .058+c*.112
        brick.append(grp(f"course{c}", [box("b", [0, 0, 0], [.205, .098, .14], (BR1, BR2, BR3)[c % 3], round=.1, repeat=rad(16, .50))], at=[sx, y, 0], rotate=[0, (c % 2)*11.25, 0]))
    brick.append(ring("topring", .665, .745, .60, .40, BR3, at=[sx, 0, 0], round=.1))
    brick.append(grp("mouth", [bx("o", -.17, .17, .03, .28, .2, .8, "#241309"), cyl("h", [0, .28, .50], .17, .60, "#241309", axis="z")], at=[sx, 0, 0], mode="sub"))
    brick += [grp("arch", [box("v", [0, .28, .565], [.085, .075, .10], BR2, round=.1, repeat=None)], at=[sx, 0, 0]) if False else
              box(f"vous{i}", [r4(sx+.205*cs(a)), r4(.28+.205*sn(a)), .555], [.085, .095, .10], BR2 if i % 2 else BR1, round=.1, rotate=[0, 0, r4(a)]) for i, a in enumerate((0, 30, 60, 90, 120, 150, 180))]
    pot = [turn("pot", [(.38, .60), (.46, .74), (.49, .90), (.45, 1.06), (.33, 1.17), (.20, 1.22), (.19, 1.28)], CU, at=(sx, 0, 0)),
           tor("lip", (sx, 1.27, 0), .20, .028, CUL, rot=(90, 0, 0), m=20), tor("waist", (sx, .93, 0), .488, .018, CUD, rot=(90, 0, 0), m=24)]
    pot += [ball(f"rivet{i}", [r4(sx+.492*sn(a)), .875, r4(.492*cs(a))], .032, CUL) for i, a in enumerate(range(0, 360, 24))]
    head = [turn("dome", [(.195, 1.25), (.205, 1.30), (.27, 1.39), (.285, 1.48), (.23, 1.58), (.11, 1.64), (.05, 1.66)], CUL, at=(sx, 0, 0)),
            tor("seam", (sx, 1.30, 0), .205, .026, CUD, rot=(90, 0, 0), m=20), ball("knob", [sx, 1.67, 0], [.09, .075, .09], CUD)]
    tx = .72
    neck = [spl("neck", [(sx+.18, 1.55, 0, .085), (sx+.48, 1.66, 0, .065), (sx+.82, 1.50, 0, .052), (tx-.19, 1.19, 0, .045), (tx-.19, 1.00, 0, .042)], CU)]
    coil = []
    for i in range(73):
        t = i/72; a = math.pi+t*2*math.pi*3.5
        coil.append((tx+.19*math.cos(a), 1.04-.56*t, .19*math.sin(a), .040))
    neck.append(spl("coil", coil, CU))
    neck.append(spl("out", [(*coil[-1][:3], .04), (tx+.24, .43, .15, .038), (tx+.28, .42, .40, .034), (tx+.28, .38, .50, .028)], CU))
    tub = [turn("tub", [(.29, .12), (.335, .40), (.34, .70), (.315, .96)], W, at=(tx, 0, 0)), cyl("in", [tx, .80, 0], .275, 1.2, WD, mode="sub"),
           box("stave", [tx, .54, 0], [.014, .9, .03], WD, mode="seam", blend=.012, repeat=rad(20, .325)),
           bx("foot", tx-.36, tx+.36, 0, .13, .12, .22, WD, .15), bx("foot2", tx-.36, tx+.36, 0, .13, -.22, -.12, WD, .15)]
    hoops = [ring(f"hoop{i}", y, y+.05, r+.016, r-.02, IR, at=[tx, 0, 0]) for i, (y, r) in enumerate(((.20, .305), (.58, .34), (.86, .327)))]
    about = "Mass: a mezcal pot still: a round brick stove with an arched fire mouth, a bellied riveted copper pot set in it, a domed head with a swan neck pipe falling into an open staved cooling tub, where it coils down and leaves as a spout at the front. No jars. Unlit and empty; fire, water and outlet sockets."
    return about, tags("still", ["mezcal still", "alembic", "distillery", "copper still", "moonshine still"], "ground",
                       {"Brick": M("brick", hollow=True), "Copper": M("copper", "polished", hollow=True), "Copper_head": M("copper", "polished", hollow=True), "Wood": M("lumber", hollow=True), "Metal": M("iron", hollow=True)},
                       parts={"head": {"layers": ["Copper_head"], "joint": "loose"}},
                       sockets={"fire": sock("fire", [sx, .05, .35], .3), "water": sock("water", [tx, .90, 0], .54), "spirit": sock("water", [tx+.28, .37, .50], .05, [0, -1, 0])}, setting=["workshop", "farm"]), \
        [L("Brick", brick, .9), L("Copper", pot+neck, .3, 1), L("Copper_head", head, .3, 1), L("Wood", tub, .7), L("Metal", hoops, .5, 1)]

# ================================================================= stele
@design("latin_american/props/monuments/calendar_stele")
def stele():
    C, CL_, CD, CDD = "#a9a288", "#bbb499", "#857f68", "#5f5a49"
    zf = .17
    b = [bx("plinth", -.82, .82, 0, .18, -.34, .34, CD, .06), bx("plinth2", -.72, .72, .16, .30, -.28, .28, C, .06),
         bx("slab", -.62, .62, .28, 2.72, -.17, zf, C, .02),
         grp("crown", [cyl("c", [0, 2.62, 0], .66, .34, C, axis="z", round=.05), bx("low", -.7, .7, 1.9, 2.62, -.3, .3, C, mode="sub")]),
         bx("field", -.39, .39, .46, 2.60, zf-.055, zf+.1, CD, mode="sub"),
         bx("frame_b", -.62, .62, .30, .44, zf-.01, zf+.05, CL_, .1)]
    rng = random.Random(17)
    def glyph(n, x, y, s, kind, z=zf):
        g = [box("block", [0, 0, 0], [s, s*.82, .07], CL_, round=.28)]
        if kind == 0: g += [cyl("r", [-s*.14, s*.06, .04], s*.17, .06, CDD, axis="z", mode="sub"), ball("d", [-s*.14, s*.06, .025], s*.15, CL_), box("bar", [s*.2, 0, .04], [s*.09, s*.55, .05], CDD, mode="sub"), box("l", [-s*.12, -s*.24, .04], [s*.4, s*.07, .05], CDD, mode="sub")]
        elif kind == 1: g += [box("a", [0, s*.14, .04], [s*.66, s*.08, .05], CDD, mode="sub"), box("e", [s*.17, -s*.11, .04], [s*.22, s*.22, .05], CDD, mode="sub"), cyl("e2", [-s*.17, -s*.11, .04], s*.11, .06, CDD, axis="z", mode="sub")]
        elif kind == 2: g += [cyl("o", [0, 0, .04], s*.27, .06, CDD, axis="z", mode="sub"), cyl("i", [0, 0, .015], s*.15, .06, CL_, axis="z"), box("cross", [0, 0, .05], [s*.07, s*.34, .04], CDD, mode="sub"), box("cross2", [0, 0, .05], [s*.34, s*.07, .04], CDD, mode="sub")]
        else: g += [box("v", [-s*.2, 0, .04], [s*.08, s*.56, .05], CDD, mode="sub"), box("v2", [0, -s*.06, .04], [s*.08, s*.42, .05], CDD, mode="sub"), box("h", [s*.19, s*.13, .04], [s*.24, s*.08, .05], CDD, mode="sub"), ball("dot", [s*.19, -s*.12, .042], s*.2, CDD, mode="sub")]
        return grp(n, g, at=P(x, y, z+.008))
    for i in range(9):
        y = .62+i*.233
        for s in (-1, 1):
            b.append(glyph(f"gl{i}{s}", s*.505, y, .19, (i*3+(s > 0)*2) % 4))
    for i, x in enumerate((-.22, 0, .22)):
        b.append(glyph(f"top{i}", x, 2.86-(.05 if x else 0), .19, (i+1) % 4))
    # the ruler, in high relief on the sunk field
    z = zf-.055
    fig = [bx("ground", -.37, .37, .46, .58, z-.02, z+.13, CL_, .1)]
    for s in (-1, 1):
        fig += [spl(f"leg{s}", [(s*.09, 1.12, z+.02, .085), (s*.125, .88, z+.035, .062), (s*.135, .66, z+.03, .045)], C),
                bx(f"foot{s}", min(s*.09, s*.27), max(s*.09, s*.27), .57, .645, z-.02, z+.115, C, .35),
                tor(f"anklet{s}", (s*.134, .70, z+.03), .052, .022, CL_, rot=(90, 0, 0), m=12),
                tor(f"knee{s}", (s*.122, .90, z+.035), .065, .020, CL_, rot=(90, 0, 0), m=12)]
    fig += [spl("torso", [(0, 1.10, z, .15), (0, 1.32, z+.01, .14), (0, 1.52, z+.01, .17)], C, .03),
            bx("belt", -.19, .19, 1.11, 1.21, z-.02, z+.18, CL_, .25), ball("mask", [0, 1.15, z+.18], [.13, .11, .07], C),
            box("mask_eye", [.028, 1.165, z+.215], [.026, .018, .03], CDD, mode="sub", mirror="x"), box("mask_mouth", [0, 1.128, z+.21], [.07, .012, .04], CDD, mode="sub"),
            bx("loin", -.075, .075, .72, 1.13, z-.02, z+.14, CL_, .15), box("loin_cut", [0, .76, z+.14], [.04, .04, .05], CDD, mode="sub", rotate=[0, 0, 45]),
            box("loin_band", [0, .88, z+.14], [.17, .018, .04], CDD, mode="sub"), box("loin_band2", [0, .99, z+.14], [.17, .018, .04], CDD, mode="sub"),
            tor("collar", (0, 1.56, z+.09), .135, .036, CL_, rot=(18, 0, 0), sq=.62, m=20), ball("pendant", [0, 1.44, z+.17], [.085, .10, .05], CL_),
            bx("neck", -.07, .07, 1.56, 1.70, z-.02, z+.11, C, .3)]
    for s in (-1, 1):
        fig += [spl(f"arm{s}", [(s*.17, 1.52, z+.03, .065), (s*.29, 1.31, z+.06, .048), (s*.14, 1.36, z+.16, .038)], C),
                ball(f"hand{s}", [s*.11, 1.365, z+.17], [.085, .075, .07], C),
                tor(f"cuff{s}", (s*.20, 1.34, z+.12), .040, .017, CL_, rot=(0, s*62, 0), m=12),
                ball(f"pad{s}", [s*.18, 1.54, z+.05], [.11, .09, .10], CL_)]
    # the ceremonial bar across the chest
    fig += [rod("bar", (-.33, 1.385, z+.175), (.33, 1.385, z+.175), .037, CL_, .3)]
    fig += [ball(f"barend{s}", [s*.335, 1.385, z+.14], [.075, .12, .10], C) for s in (-1, 1)]
    fig += [ball("face", [0, 1.80, z+.085], [.215, .245, .18], C),
            box("socket", [.045, 1.825, z+.175], [.06, .03, .04], CDD, mode="sub", mirror="x"), ball("eye", [.045, 1.824, z+.156], [.05, .022, .02], CL_, mirror="x"),
            spl("brow", [(.01, 1.852, z+.163, .013), (.05, 1.86, z+.162, .012), (.09, 1.845, z+.14, .009)], C, mirror="x"),
            spl("nose", [(0, 1.85, z+.165, .012), (0, 1.775, z+.195, .025)], CL_), spl("lips", [(-.042, 1.738, z+.157, .009), (0, 1.742, z+.172, .013), (.042, 1.738, z+.157, .009)], CL_),
            box("mouthline", [0, 1.737, z+.175], [.075, .007, .03], CDD, mode="sub"),
            cyl("spool", [.125, 1.78, z+.075], .048, .09, CL_, axis="z", round=.3, mirror="x"), cyl("spool_hole", [.125, 1.78, z+.13], .018, .05, CDD, axis="z", mode="sub", mirror="x"),
            bx("band", -.14, .14, 1.90, 1.98, z-.02, z+.17, CL_, .2), bx("lapp", -.165, -.115, 1.70, 1.92, z-.02, z+.08, CD, .2), bx("lapp2", .115, .165, 1.70, 1.92, z-.02, z+.08, CD, .2),
            ball("beast", [0, 2.07, z+.06], [.24, .19, .17], C), ball("snout", [0, 2.04, z+.14], [.13, .09, .09], CL_),
            ball("beye", [.06, 2.10, z+.13], .055, CL_, mirror="x"), ball("bpupil", [.062, 2.10, z+.16], .024, CDD, mode="sub", mirror="x"),
            box("fang", [.04, 1.995, z+.16], [.024, .045, .03], CL_, round=.3, mirror="x")]
    fig += [ball(f"jewel{i}", [x, 1.94, z+.17], [.038, .038, .03], C) for i, x in enumerate((-.09, -.03, .03, .09))]
    for i, a in enumerate((18, 42, 66, 90, 114, 138, 162)):
        r0, r1 = .14, .37 if i % 2 else .40
        fig.append(spl(f"plume{i}", [(r0*cs(a), 2.10+r0*sn(a), z+.03, .022), ((r0+r1)/2*cs(a)*1.02, 2.11+(r0+r1)/2*sn(a)*.95, z+.04, .042), (r1*cs(a)*1.02, 2.09+r1*sn(a)*.95, z+.02, .024)], CL_ if i % 2 else C))
    b += fig
    b.append(grp("back", [bx("panel", -.40, .40, .62, 2.40, zf-.035, zf+.1, CD, mode="sub")], rotate=[0, 180, 0])) if False else None
    b.append(grp("back", [glyph(f"bk{i}_{j}", x, .72+i*.233, .19, (i+j*3+1) % 4) for i in range(8) for j, x in enumerate((-.16, .16))], rotate=[0, 180, 0]))
    altar = [turn("drum", [(.36, 0), (.37, .06), (.33, .09), (.33, .30), (.39, .33), (.39, .43), (.37, .45)], C, at=(0, 0, .60)),
             ring("top_groove", .435, .47, .30, .275, CDD, at=[0, 0, .60], mode="sub"),
             ball("boss", [0, .45, .60], [.20, .07, .20], CL_)]
    altar += [grp("panels", [box("g", [0, 0, 0], [.105, .14, .05], CL_, round=.25)], at=[0, .195, .60], repeat=None) if False else
              box("panel", [0, .195, .60], [.11, .145, .05], CL_, round=.3, repeat=rad(12, .335)),
              box("panel_cut", [0, .195, .60], [.045, .065, .06], CDD, round=.2, mode="sub", repeat=rad(12, .352)),
              box("rimcut", [0, .38, .60], [.016, .065, .05], CDD, mode="sub", repeat=rad(24, .39))]
    altar.append(bx("tie", -.2, .2, 0, .07, .22, .45, CD, .1))
    about = "Mass: a tall round-headed stele on a stepped plinth with a sunk field, a ruler in high relief (beast headdress with plumes, ear spools, broad collar, ceremonial bar held in both hands, belt mask, loincloth, sandalled feet out to the sides), columns of invented sign blocks, and a low round altar drum with carved panels in front."
    return about, tags("stele", ["maya stele", "carved stone", "monument", "stela", "altar stone", "calendar stone"], "ground", {"Stone": M("limestone", "carved", condition=["weathered"])}, depicts="man", setting=["ruins", "temple", "forest"]), \
        [L("Stone", b+altar, .9)]
