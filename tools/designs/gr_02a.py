"""Grow sheet 2, rows 1-2: money bag, jewellery, chest, barrel, crate, wall, stone, stick, conch, skull, cage, trap, cross, tickets."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


@piece("money_bag")
def money_bag():
    # cloth sack 26 cm wide, 30 cm high
    C, D, R_ = "#cdb48a", "#8a7350", "#a98a5a"
    sack = [lathe("body", [0, 0, 0], [[.085, 0], [.118, .012], [.128, .05], [.114, .105], [.082, .16], [.048, .20], [.033, .222], [.032, .235]], C),
            ball("sag_l", [-.082, .036, .02], [.11, .07, .10], C, blend=.035), ball("sag_r", [.085, .034, -.012], [.108, .066, .10], C, blend=.035),
            ball("belly", [.012, .07, .06], [.15, .12, .11], C, blend=.04), bx("flat", -.2, .2, -.1, .001, -.2, .2, C, mode="sub")]
    for k, a in enumerate((10, 55, 98, 150, 205, 262, 318)):
        sack.append(rod(f"crease{k}", [.036*sn(a), .222, .036*cs(a)], [(.085+.012*(k % 3))*sn(a+9), .125-.012*(k % 2), (.085+.012*(k % 3))*cs(a+9)], .006, "#b59b70", round_=1, mode="sub", blend=.012))
    mouth = [lathe("flare", [0, 0, 0], [[.031, .225], [.036, .245], [.056, .272], [.072, .297]], C),
             lathe("hollow", [0, 0, 0], [[.018, .24], [.044, .272], [.064, .299], [.07, .32]], D, mode="sub")]
    for k in range(5):
        a = k*72+15
        mouth.append(ball(f"dip{k}", [.074*sn(a), .312, .074*cs(a)], [.050, .040, .050], C, mode="sub", blend=.012))
        b = a+36
        mouth.append(rod(f"fold{k}", [.035*sn(b), .235, .035*cs(b)], [.060*sn(b), .278, .060*cs(b)], .0045, "#b59b70", round_=1, mode="sub", blend=.008))
    cord = [torus("turn1", [0, .223, 0], .0355, .0055, R_), torus("turn2", [0, .234, 0], .0345, .0052, R_),
            ball("knot", [.012, .228, .039], .019, R_), bent("end1", [[.012, .228, .040], [.034, .215, .058], [.042, .165, .086]], .0045, R_, f=.02),
            bent("end2", [[.012, .228, .040], [.02, .20, .058], [.016, .168, .082]], .0045, R_, f=.02),
            ball("tip1", [.042, .162, .087], [.014, .022, .014], R_), ball("tip2", [.016, .165, .083], [.014, .022, .014], R_)]
    return "Money bag 30 cm: slumped cloth sack, gathered ruffled neck, tied cord", [layer("Cloth", "canvas", sack + [grp("mouth", mouth)], rough=.9, hollow=True), layer("Rope", "rope", cord)], {"mount": "surface", "setting": ["home"]}


@piece("necklace")
def necklace():
    # chain necklace lying on a table, 15 x 23 cm, egg pendant at the front
    G = "#dcae4f"
    half = [(0, .070), (.020, .052), (.042, .022), (.062, -.015), (.073, -.055), (.070, -.092), (.050, -.118), (.022, -.130), (0, -.132)]
    loop = half + [(-x, z) for x, z in half[-2:0:-1]]
    pts = []
    n = len(loop)
    for i in range(n):
        p0, p1, p2, p3 = (loop[(i+d) % n] for d in (-1, 0, 1, 2))
        for s in range(20):
            t = s/20
            pts.append(tuple(.5*(2*p1[j]+(p2[j]-p0[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(3*p1[j]-p0[j]-3*p2[j]+p3[j])*t**3) for j in range(2)))
    pts.append(pts[0])
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); m = 2*round(total/.0126); step = total/m
    chain, run_, want, k = [], 0, 0, 0
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b)
        while l > 0 and want <= run_+l and k < m:
            t = (want-run_)/l; x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; h = math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))
            g = torus(f"link{k}", [0, 0, 0], .0042, .00155, G)
            chain.append(grp(f"at{k}", [g], at=P(x, .0028 if k % 2 == 0 else .0042, z), rotate=[0, round(h, 2), 8 if k % 2 == 0 else 78]))
            k += 1; want += step
        run_ += l
    egg = lathe("egg", [0, 0, 0], [[0, -.019], [.010, -.0165], [.0145, -.008], [.0135, .002], [.0085, .012], [.003, .019], [0, .020]], G)
    pendant = [grp("drop", [egg], at=[0, .0143, .108], rotate=[-90, 0, 0]),
               grp("bail", [bx("tab", -.0035, .0035, .004, .010, .074, .092, G, round=.3)]), torus("eye", [0, .0062, .0865], .0042, .0015, G, axis="x"),
               torus("top", [0, .0046, .0735], .0052, .0017, G)]
    return "Necklace: gold chain of interlocked links with an egg-shaped drop, lying flat", [layer("Gold", "gold", chain + pendant)], {"mount": "surface", "setting": ["home"]}


@piece("bracelet")
def bracelet():
    # plain silver bangle 70 mm across, band 11 mm high, lying flat
    S_ = "#cfd2d6"
    band = [lathe("band", [0, 0, 0], [[.0322, 0], [.0345, .0008], [.0360, .0035], [.0364, .0055], [.0360, .0075], [.0345, .0102], [.0322, .011]], S_),
            cyl("bore", [0, .0055, 0], .0318, .04, S_, mode="sub", round=0)]
    return "Bracelet: plain domed silver bangle", [layer("Silver", "silver", band)], {"mount": "surface", "setting": ["home"]}


@piece("earring")
def earring():
    # one gold hoop earring 37 mm high, standing, post and butterfly back at the top
    G = "#e0b252"
    at = lambda a: [.0125*cs(a), .0185+.0160*sn(a), 0]
    hoop = [bent("hoop", [at(a) for a in range(100, 401, 12)], .0025, G, f=.001, seg=1)]
    a, b = at(100), at(400)
    post = [bent("post", [a, [.001, .0368, 0], [.0145, .0368, 0]], .0007, G, f=.004),
            cyl("back", [.0128, .0368, 0], .0029, .0022, G, axis="x", round=.3), ball("wing", [.0128, .0368, 0], [.0024, .0044, .0090], G),
            torus("cap", b, .0019, .0009, G, axis="y")]
    return "Earring: one thick gold hoop with post and butterfly back", [layer("Gold", "gold", hoop + post)], {"mount": "surface", "setting": ["home"]}


@piece("treasure_chest")
def treasure_chest():
    # chest .66 wide, .40 deep, about .58 high with the lid open
    W, D, I, G = "#a36f43", "#6c462a", "#63686d", "#e8b542"
    body = [grp("box", [bx("shell", -.30, .30, .012, .25, -.18, .18, W, round=.02),
                        grp("planks", [bx("line", -.4, .4, .086, .092, -.25, .25, D), bx("line2", -.4, .4, .166, .172, -.25, .25, D)], mode="seam", blend=.005),
                        bx("inside", -.272, .272, .04, .4, -.152, .152, D, mode="sub")])]
    frame = lambda n, y0, y1: grp(n, [bx("o", -.308, .308, y0, y1, -.188, .188, I, round=.02), bx("i", -.29, .29, y0-.05, y1+.05, -.170, .170, I, mode="sub")])
    iron = [frame("rim_low", .012, .045), frame("rim_top", .222, .253),
            bx("strap", .150, .185, .012, .25, .176, .187, I, mirror="x"), bx("strap_b", .150, .185, .012, .25, -.187, -.176, I, mirror="x"),
            bx("corner", .268, .309, 0, .25, .148, .189, I, mirror="xz", round=.08), bx("corner_cut", -.296, .296, -.02, .3, -.176, .176, I, mode="sub"),
            bx("foot", .255, .312, 0, .03, .135, .192, I, mirror="xz", round=.15),
            ball("riv", [.1675, .135, .188], .013, "#9a9ea3", mirror="x", repeat=lin(1, 3, 1, 0, .07, 0)),
            bx("lockplate", -.038, .038, .150, .225, .176, .190, I, round=.1), cyl("keyhole", [0, .185, .19], .008, .008, "#1d1d1f", axis="z"), bx("slot", -.0035, .0035, .162, .184, .187, .1925, "#1d1d1f"),
            grp("handle", [torus("loop", [.312, .155, 0], .045, .0075, I, axis="x"), bx("half", .28, .34, .08, .158, -.07, .07, I, mode="intersect")], mirror="x"),
            bx("lug", .298, .319, .148, .172, .034, .056, I, mirror="xz")]
    lid_at = dict(at=[0, .252, -.18], rotate=[-108, 0, 0])
    lidw = [cyl("vault", [0, 0, .18], .18, .60, W, axis="x", round=.02), bx("lower", -.4, .4, -.3, 0, -.1, .5, W, mode="sub"),
            grp("planks", [box("p", [0, 0, .18], [.8, .006, .6], D, rotate=[a, 0, 0]) for a in (-35, -70, -110, -145)], mode="seam", blend=.005),
            cyl("under", [0, 0, .18], .150, .545, D, axis="x", mode="sub", round=0)]
    band = lambda n, x0, x1: grp(n, [cyl("o", [(x0+x1)/2, 0, .18], .188, x1-x0, I, axis="x"), cyl("i", [(x0+x1)/2, 0, .18], .172, .2, I, axis="x", mode="sub"), bx("low", -.4, .4, -.3, 0, -.1, .5, I, mode="sub")])
    lidi = [band("end_l", -.308, -.268), band("end_r", .268, .308), band("s_l", -.185, -.150), band("s_r", .150, .185),
            bx("lip", -.308, .308, -.004, .018, .352, .368, I), bx("lip_b", -.308, .308, -.004, .018, -.008, .008, I),
            bx("hasp", -.022, .022, -.045, .02, .362, .374, I, round=.2), torus("staple", [0, -.03, .376], .011, .004, "#9a9ea3", axis="z")]
    rnd = random.Random(4)
    heap = [ball("mound", [0, .19, 0], [.53, .17, .30], "#c8912c"), bx("floor", -.4, .4, -.1, .17, -.3, .3, "#c8912c", mode="sub")]
    coins = [grp("heap", heap)]
    k = 0
    for gz, z in enumerate((-.11, -.065, -.02, .025, .07, .115)):
        for gx in range(10):
            x = -.232+gx*.0515+(.02 if gz % 2 else 0)+rnd.uniform(-.006, .006)
            zz = z+rnd.uniform(-.008, .008); q = 1-(x/.265)**2-(zz/.15)**2
            if q <= 0: continue
            y = max(.205, .19+.085*math.sqrt(q)+rnd.uniform(-.001, .006))
            coins.append(cyl(f"coin{k}", P(x, y, zz), .027, .009, rnd.choice([G, "#f0c253", "#d99f30"]), round=.15, rotate=[round(rnd.uniform(-20, 20)+zz*80, 1), 0, round(rnd.uniform(-20, 20)-x*60, 1)])); k += 1
    layers = [layer("Wood", "oak", body, hollow=True), layer("Iron", "iron", iron), layer("Wood_lid", "oak", [grp("lidw", lidw, **lid_at)], hollow=True),
              layer("Iron_lid", "iron", [grp("lidi", lidi, **lid_at)]), layer("Gold", "gold", coins)]
    return "Treasure chest: iron-bound, vaulted lid open, heaped with gold coins", layers, {"parts": {"lid": part(["Wood_lid", "Iron_lid"], "hinge", [0, .252, -.18], [1, 0, 0])}, "setting": ["castle"]}


@piece("barrel")
def barrel():
    # wine barrel .90 high, .68 across the belly
    W, D, I, H = "#bd8550", "#80552f", "#71767c", "#cc9a62"
    prof = [[.268, 0], [.297, .11], [.320, .24], [.332, .36], [.336, .45], [.332, .54], [.320, .66], [.297, .79], [.268, .90]]
    def rad_at(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    body = [lathe("staves", [0, 0, 0], prof, W),
            grp("joints", [box(f"j{k}", [0, .45, 0], [.007, 1.2, .9], D, rotate=[0, k*18+9, 0]) for k in range(10)], mode="seam", blend=.006),
            cyl("top", [0, .90, 0], .240, .09, D, mode="sub", round=0), cyl("bottom", [0, 0, 0], .240, .05, D, mode="sub", round=0)]
    head = grp("head", [cyl("disc", [0, .848, 0], .244, .03, H, round=0),
                        grp("boards", [bx("a", -.085, -.079, .8, .9, -.3, .3, D), bx("b", .003, .009, .8, .9, -.3, .3, D), bx("c", .091, .097, .8, .9, -.3, .3, D)], mode="seam", blend=.004)])
    under = cyl("base", [0, .036, 0], .244, .025, H, round=0)
    hoops = []
    for k, (y, h) in enumerate(((.045, .055), (.225, .05), (.675, .05), (.855, .055))):
        y0, y1 = y-h/2, y+h/2
        hoops.append(grp(f"hoop{k}", [lathe("o", [0, 0, 0], [[rad_at(y0)+.008, y0], [rad_at(y)+.009, y], [rad_at(y1)+.008, y1]], I), cyl("i", [0, y, 0], min(rad_at(y0), rad_at(y1))-.012, .2, I, mode="sub", round=0)]))
        hoops.append(grp(f"rivets{k}", [ball("r", [0, y, rad_at(y)+.008], .016, "#8b9096")], repeat=rad(12, 0)) if False else
                     grp(f"rivets{k}", [ball(f"r{j}", [(rad_at(y)+.008)*sn(j*30+9), y, (rad_at(y)+.008)*cs(j*30+9)], .017, "#8b9096") for j in range(12)]))
    return "Barrel: bulged oak staves, recessed heads, four riveted iron hoops", [layer("Wood", "oak", body+[head, under], hollow=True), layer("Iron", "iron", hoops)], {"setting": ["tavern"]}


@piece("crate")
def crate():
    # plank crate 60 cm
    W, F, D = "#aa8250", "#d2a870", "#765232"
    core = [grp("core", [bx("c", -.275, .275, .02, .565, -.275, .275, W),
                         grp("planks", [bx("l", -.4, .4, y-.003, y+.003, -.4, .4, D) for y in (.166, .292, .418)], mode="seam", blend=.006),
                         grp("toplines", [bx("l", -.4, .4, .5, .7, z-.003, z+.003, D) for z in (-.135, -.045, .045, .135)], mode="seam", blend=.006)])]
    fr = [bx("post", .235, .300, .0, .575, .235, .300, F, mirror="xz", round=.06)]
    for n, y0, y1 in (("low", .012, .082), ("high", .505, .573)):
        fr += [bx(n+"f", -.245, .245, y0, y1, .262, .295, F, mirror="z", round=.06), bx(n+"s", .262, .295, y0, y1, -.245, .245, F, mirror="x", round=.06)]
    fr += [grp("brace", [box("b", [0, .294, 0], [.028, .062, .62], F, rotate=[-41, 0, 0], round=.04), bx("keep", -.1, .1, .08, .507, -.237, .237, F, mode="intersect")], at=[.270, 0, 0]),
           grp("brace2", [box("b", [0, .294, 0], [.028, .062, .62], F, rotate=[41, 0, 0], round=.04), bx("keep", -.1, .1, .08, .507, -.237, .237, F, mode="intersect")], at=[-.270, 0, 0])]
    lid = [bx("lid_side", .230, .305, .570, .600, -.305, .305, F, mirror="x", round=.08), bx("lid_end", -.233, .233, .570, .600, .230, .305, F, mirror="z", round=.08)]
    nails = []
    for y in (.047, .539):
        nails += [ball(f"nf{int(y*100)}{j}", [x, y, .297], .014, "#4a4c50", mirror="xz") for j, x in enumerate((.252, .282))]
        nails += [ball(f"ns{int(y*100)}{j}", [.297, y, z], .014, "#4a4c50", mirror="xz") for j, z in enumerate((.262,))]
    return "Crate: recessed plank panels, proud frame, braced sides, framed lid", [layer("Wood", "pine", core+fr+lid, hollow=True), layer("Iron", "iron", nails)], {"setting": ["factory"]}


@piece("brick_wall")
def brick_wall():
    # half-brick thick wall 1.01 m long, .83 m high, running bond
    rnd = random.Random(7); L_, bw, bh, j = 1.01, .215, .065, .01
    bricks = []
    for c in range(11):
        y = c*(bh+j); x = -L_/2; first = True
        while x < L_/2-.01:
            w = bw if not (first and c % 2) else (bw-j)/2
            w = min(w, L_/2-x); first = False
            bricks.append(bx(f"b{c}_{len(bricks)}", x, x+w, y, y+bh, -.0525, .0525, rnd.choice(["#a9533c", "#b25f44", "#9c4a37", "#b96a4b"]), round=.1))
            x += w+j
    H = 11*(bh+j)-j
    mortar = [bx("mortar", -L_/2+.007, L_/2-.007, 0, H-.008, -.0445, .0445, "#c4bcae")]
    return "Brick wall: a short running-bond piece with sunk mortar joints", [layer("Brick", "brick", bricks), layer("Concrete", "concrete", mortar)], {"setting": ["town"]}


@piece("stone")
def stone():
    # smooth grey field stone 22 cm
    C = "#a3a29b"
    s = [ball("a", [-.012, .058, 0], [.19, .125, .15], C), ball("b", [.045, .056, .005], [.13, .115, .13], C, blend=.035), ball("c", [-.052, .050, .006], [.12, .095, .13], C, blend=.045),
         box("cut_top", [.05, .165, 0], [.3, .11, .3], C, rotate=[0, 0, -16], mode="sub", blend=.02), box("cut_front", [.03, .1, .115], [.3, .25, .1], C, rotate=[-24, 18, 0], mode="sub", blend=.018),
         bx("flat", -.2, .2, -.1, .001, -.2, .2, C, mode="sub", blend=.012)]
    return "Stone: one smooth grey stone with two worn faces", [layer("Stone", "stone", s)], {"setting": ["mountain"]}


@piece("stick")
def stick():
    # dry stick .80 m lying on the ground, two forks, cut ends
    C, D, E = "#9c7a5c", "#73563f", "#d6b485"
    main = spl("main", [[-.42, .043, .014, .044], [-.14, .040, -.016, .038], [.12, .037, .010, .035], [.42, .040, -.010, .031]], C)
    s1 = spl("fork", [[.02, .037, .006, .030], [.15, .055, -.085, .022], [.20, .060, -.21, .017]], C, blend=.015)
    s2 = spl("stub", [[.13, .037, .006, .026], [.21, .045, .085, .020], [.30, .046, .120, .017]], C, blend=.012)
    wood = [main, s1, s2,
            bx("end_l", -.6, -.395, -.1, .3, -.3, .3, E, mode="sub"), bx("end_r", .398, .6, -.1, .3, -.06, .06, E, mode="sub"),
            box("end_f", [.215, .06, -.265], [.16, .16, .11], E, rotate=[0, -20, 0], mode="sub"),
            box("end_s", [.335, .046, .134], [.08, .16, .14], E, rotate=[0, -24, 0], mode="sub"),
            rod("groove", [-.33, .085, .012], [-.10, .080, -.014], .005, D, round_=1, mode="sub", blend=.006),
            rod("groove2", [.20, .073, .004], [.36, .072, -.007], .0045, D, round_=1, mode="sub", blend=.006),
            rod("groove3", [-.30, .050, .055], [-.02, .048, .034], .0045, D, round_=1, mode="sub", blend=.006),
            ball("knot", [-.19, .068, .008], [.055, .036, .045], D, blend=.015)]
    return "Stick: crooked dry branch with two forks and cut ends", [layer("Wood", "log", wood)], {"setting": ["forest"]}


@piece("shell")
def shell_():
    # conch 27 cm lying on its back, spire up to the right, the long mouth to the front
    C, O, K, Pk, Pd = "#ecdcc0", "#e0ad7c", "#f3e6cf", "#efb4a0", "#d48477"
    turn = [0, 0, -90]  # lathe height runs along +x
    body = lathe("body", [0, 0, 0], [[.011, -.136], [.024, -.116], [.029, -.084], [.044, -.052], [.058, -.016], [.064, .014], [.058, .034], [.040, .046], [.012, .052]], C, rotate=turn)
    spire = lathe("spire", [0, 0, 0], [[.044, .032], [.043, .050], [.031, .054], [.032, .069], [.022, .072], [.022, .085], [.013, .088], [.013, .099], [.007, .106], [.001, .134]], C, rotate=turn, blend=.004)
    s = [body, spire]
    for u, r in ((.051, .040), (.070, .029), (.086, .020), (.100, .012)):
        s.append(lathe(f"seam{int(u*1000)}", [0, 0, 0], [[r, u-.006], [r+.0035, u-.002], [r, u+.002]], O, rotate=turn, blend=.002))
    for n, u, r0, r1, du, num, r, a0 in (("k0", .022, .052, .082, .016, 8, .015, 10), ("k1", .050, .034, .050, .012, 7, .0085, 30), ("k2", .069, .024, .036, .010, 6, .0062, 5), ("k3", .086, .016, .025, .008, 5, .0046, 25)):
        for i in range(num):
            a = a0+i*360/num
            if n == "k0" and 40 < a % 360 < 140: continue
            s.append(fine(f"{n}_{i}", [spl("s", [[u, r0*cs(a), r0*sn(a), r*.95], [u+du*.6, (r0+r1)*.5*cs(a), (r0+r1)*.5*sn(a), r*.55], [u+du, (r1-.002)*cs(a), (r1-.002)*sn(a), .0012]], K)], 8))
            s[-1]["blend"] = .006
    s.append(grp("stripes", [lathe("skin", [0, 0, 0], [[.030, -.084], [.045, -.052], [.059, -.016], [.065, .014], [.059, .034]], O, rotate=turn),
                             bx("slab", -.0026, .0026, -.2, .2, -.2, .2, O, mode="intersect", repeat=lin(4, 1, 1, .024, 0, 0)),
                             bx("upper", -.3, .3, .012, .3, -.3, .3, O, mode="intersect")]))
    s.append(ball("lip", [-.022, -.022, .030], [.158, .098, .046], K, rotate=[0, 0, 13], blend=.010))
    s.append(ball("lip_wing", [.020, -.042, .030], [.080, .068, .028], K, blend=.012))
    for i, (x, y) in enumerate(((-.070, -.062), (-.046, -.073), (-.020, -.077), (.008, -.078), (.034, -.072))):
        s.append(ball(f"scallop{i}", [x, y+.004, .032], [.026, .022, .018], K, blend=.006))
    s.append(ball("mouth", [-.024, -.020, .066], [.136, .060, .076], Pk, rotate=[0, 0, 15], mode="sub", blend=.006))
    s.append(ball("throat", [-.008, -.008, .040], [.092, .028, .060], Pd, rotate=[0, 0, 24], mode="sub", blend=.008))
    return "Conch: stepped knobbed spire, banded body, flared lip round a long pink mouth", [layer("Shell", "shell", [grp("conch", s, at=[0, .091, -.008], rotate=[-14, -8, 30])])], {"mount": "surface", "setting": ["harbour"]}


@piece("skull")
def skull():
    # adult human skull with jaw, after the front and side plates of Gray's Anatomy (188, 190): 14.2 wide, 20 high, 18.5 cm deep
    C, J, D, T = "#e8dcc0", "#d9caa8", "#5d4a36", "#f3ecd8"
    X = dict(mirror="x")
    def pair(n, pts, c=C, bl=.006): return [spl(f"{n}_{s}", [[k*p[0], *p[1:]] for p in pts], c, blend=bl) for s, k in (("r", 1), ("l", -1))]
    head = [ball("vault", [0, .1325, -.010], [.137, .141, .150], C), ball("parietal", [0, .1345, -.036], [.142, .122, .116], C, blend=.035), ball("occiput", [0, .100, -.057], [.108, .086, .080], C, blend=.022),
            ball("forehead", [0, .152, .020], [.112, .092, .096], C, blend=.035), ball("frontal", [0, .132, .028], [.102, .052, .084], C, blend=.02),
            ball("face", [0, .088, .040], [.080, .080, .058], C, blend=.010),
            S("cylinder", "maxilla", [0, .0615, .047], [.0665, .034, .0835], C, round=.35, blend=.009)]
    # frame of the socket: brow, outer rim, cheekbone, lower rim, side of the nose
    head += pair("brow", [[.004, .133, .0665, .0070], [.028, .1365, .0620, .0058], [.0485, .127, .049, .0058], [.0540, .108, .043, .0060]], bl=.010)
    head += pair("cheek", [[.0540, .109, .043, .0060], [.0540, .0925, .043, .0100], [.0440, .0800, .054, .0098], [.0290, .0740, .064, .0085]], bl=.007)
    head += pair("rim", [[.045, .090, .054, .0065], [.028, .0880, .0655, .0060], [.0160, .0960, .0710, .0062], [.0105, .1200, .0670, .0062]], bl=.006)
    head += [spl("nasal", [[0, .1265, .0670, .0075], [0, .1170, .0735, .0062], [0, .1080, .0785, .0050]], C, blend=.007)]
    for s, k in (("r", 1), ("l", -1)):
        head += [box(f"orbit_{s}", [k*.0315, .1090, .058], [.0355, .0315, .066], D, round=.72, rotate=[0, k*17, -k*9], mode="sub", blend=.004),
                 ball(f"temple_{s}", [k*.0745, .116, .021], [.050, .072, .054], C, mode="sub", blend=.013),
                 ball(f"canine_fossa_{s}", [k*.0265, .0665, .090], [.017, .020, .020], C, mode="sub", blend=.008)]
    head += [ball("nose_low", [0, .0725, .088], [.0245, .025, .052], D, mode="sub", blend=.002), ball("nose_high", [0, .0820, .088], [.0190, .036, .052], D, mode="sub", blend=.012),
             bx("septum", -.0011, .0011, .060, .100, .050, .074, J), ball("spine", [0, .0615, .0860], [.005, .005, .009], C, blend=.004)]
    # cheek arch from the cheekbone back to the ear, clear of the temple; mastoid behind the ear hole
    head += pair("arch", [[.0545, .0885, .040, .0090], [.0590, .0868, .026, .0062], [.0605, .0858, .008, .0046], [.0560, .0848, -.012, .0062]], bl=.009)
    head += [ball("arch_root", [.0530, .0815, -.012], [.022, .018, .032], C, blend=.008, **X)]
    head += pair("mastoid", [[.0530, .080, -.032, .0145], [.0530, .061, -.028, .0115], [.0490, .046, -.022, .0062]], bl=.010)
    for s, k in (("r", 1), ("l", -1)): head.append(cyl(f"ear_{s}", [k*.0640, .0695, -.0150], .0042, .022, D, axis="x", mode="sub", blend=.002))
    # jaw: deep body under the teeth, broad upright branch with its two horns
    jaw = [spl("chin_edge", [[-.018, .0090, .0780, .0088], [0, .0090, .0825, .0090], [.018, .0090, .0780, .0088]], C)]
    jaw += pair("edge", [[.018, .0090, .0780, .0088], [.0345, .0130, .052, .0072], [.0470, .0215, .018, .0070]], bl=.009)
    jaw += pair("alveolar", [[0, .0178, .0790, .0070], [.019, .0178, .0715, .0070], [.0290, .0185, .0520, .0072], [.0370, .0230, .0280, .0072]], bl=.011)
    jaw += [ball("chin", [0, .0085, .0875], [.030, .016, .013], C, blend=.008)]
    for s, k in (("r", 1), ("l", -1)):
        jaw += [box(f"branch_{s}", [k*.0490, .0430, .0145], [.0100, .053, .0320], C, round=.45, rotate=[-13, 0, k*-2], blend=.008)]
    jaw += pair("condyle", [[.0500, .055, .002, .0070], [.0510, .068, -.002, .0052], [.0515, .0755, -.003, .0068]], bl=.005)
    jaw += pair("coronoid", [[.0490, .055, .0235, .0070], [.0490, .068, .0235, .0050], [.0490, .0790, .0205, .0032]], bl=.005)
    # teeth on a half ellipse, each as wide as the real one
    teeth = []
    for row, a, b, y0, y1 in (("u", .0308, .0390, .0335, .0475), ("l", .0290, .0368, .0215, .0333)):
        widths = [.0084, .0066, .0076, .0069, .0067, .0098, .0092] if row == "u" else [.0056, .0060, .0070, .0070, .0071, .0106, .0100]
        t, i = 0., 0
        for w in widths:
            step = lambda t_: w/2/math.hypot(a*cs(t_), b*sn(t_))*180/math.pi
            t += step(t); yaw = math.degrees(math.atan2(sn(t)/a, cs(t)/b)); tall = (y1-y0)*(1 if i < 3 else .86); deep = .0062 if i < 3 else .0092
            ym = (y0+tall/2) if row == "u" else (y1-tall/2)
            for k in (1, -1): teeth.append(box(f"{row}{i}{'r' if k > 0 else 'l'}", [k*a*sn(t), ym, .0460+b*cs(t)], [w*.95, tall, deep], T, round=.5, rotate=[0, round(k*yaw, 2), 0]))
            t += step(t); i += 1
    return "Human skull after Gray's plates: braincase, brow, framed sockets, nasal bones, cheekbones with free arches, mastoids and ear holes, deep jaw with two horns, 28 teeth", [
        layer("Bone", "bone", [*head, grp("jaw", jaw, blend=.002)], rough=.6), layer("Bone_teeth", "bone", teeth, rough=.35)], {"mount": "surface", "setting": ["tomb"], "sockets": {"head": {"takes": "head", "at": [0, .146, -.012], "size": .142}}}






@piece("cage")
def cage():
    # animal cage .62 x .62 x .56
    M, F, A = "#83878b", "#6f7276", "#9da1a5"
    W2, D2 = .30, .27
    frame = [bx("pan", -.31, .31, 0, .045, -.28, .28, F, round=.08), bx("tray", -.285, .285, .03, .08, -.255, .255, "#5c5f63", mode="sub"),
             cyl("post", [W2-.004, .32, D2-.004], .012, .60, M, mirror="xz")]
    for n, y in (("mid", .33), ("top", .61)):
        frame += [rod(n+"b", [-W2+.004, y, -D2+.004], [W2-.004, y, -D2+.004], .010, M),
                  *([rod(n+"f", [.15, y, D2-.004], [W2-.004, y, D2-.004], .010, M, mirror="x")] if n == "mid" else [rod(n+"f", [-W2+.004, y, D2-.004], [W2-.004, y, D2-.004], .010, M)]),
                  rod(n+"s", [W2-.004, y, -D2+.004], [W2-.004, y, D2-.004], .010, M, mirror="x")]
    bars = []
    for i, x in enumerate((-.247, -.19, -.133, -.076, -.019, .038, .095, .152, .209, .266)):
        x -= .0095
        bars.append(rod(f"back{i}", [x, .04, -D2+.004], [x, .61, -D2+.004], .0065, A))
        if abs(x) > .15: bars.append(rod(f"front{i}", [x, .04, D2-.004], [x, .61, D2-.004], .0065, A))
        bars.append(rod(f"roof{i}", [x, .61, -D2+.004], [x, .61, D2-.004], .0065, A))
    for i in range(7):
        z = -.198+i*.066
        bars.append(rod(f"side{i}", [W2-.004, .04, z], [W2-.004, .61, z], .0065, A, mirror="x"))
    frame += [rod("jamb", [.150, .04, D2-.004], [.150, .61, D2-.004], .009, M, mirror="x"), rod("lintel", [-.15, .43, D2-.004], [.15, .43, D2-.004], .009, M)]
    bars += [rod(f"over{i}", [x, .43, D2-.004], [x, .61, D2-.004], .0065, A) for i, x in enumerate((-.09, -.03, .03, .09))]
    zd = D2+.011
    door = [rod("d_side", [.138, .06, zd], [.138, .418, zd], .010, F, mirror="x", round_=.5), rod("d_low", [-.14, .065, zd], [.14, .065, zd], .010, F), rod("d_top", [-.14, .415, zd], [.14, .415, zd], .010, F),
            rod("d_mid", [-.14, .24, zd], [.14, .24, zd], .008, F)]
    door += [rod(f"d_bar{i}", [x, .065, zd], [x, .415, zd], .0065, A) for i, x in enumerate((-.082, -.027, .027, .082))]
    door += [bx("latch", .085, .165, .222, .262, zd, zd+.018, F, round=.15), ball("knob", [.105, .242, zd+.022], .024, A), cyl("hinge", [-.146, .11, D2+.006], .012, .05, F, mirror="x" if False else None),
             cyl("hinge2", [-.146, .37, D2+.006], .012, .05, F)]
    door = [{k: v for k, v in d.items() if v is not None} for d in door]
    return "Animal cage: barred box on a tray, hinged front door with latch", [layer("Steel", "steel", frame+bars), layer("Steel_door", "steel", door)], {"parts": {"door": part(["Steel_door"], "hinge", [-.146, .24, D2+.006], [0, 1, 0])}, "setting": ["farm"]}


@piece("trap")
def trap():
    # open bear trap .46 m across with its chain ring
    M, D, L_ = "#8b867f", "#6e6963", "#a7a199"
    R0, t = .175, .011
    def jaw(n, sg):
        half = bx("half", -.3, .3, -.1, .2, .006 if sg > 0 else -.3, .3 if sg > 0 else -.006, M, mode="intersect")
        out = [grp(n+"band", [cyl("o", [0, .032, 0], R0, .040, M, round=.05), cyl("i", [0, .032, 0], R0-t, .2, M, mode="sub"), half])]
        for i in range(9):
            a = sg*(14+i*19)
            out.append(grp(f"{n}tooth{i}", [poly("tri", [(-.022, 0), (.022, 0), (0, .046)], -t/2, t/2, L_)], at=P((R0-t/2)*cs(a), .049, (R0-t/2)*sn(a)), rotate=[0, round(90-a, 2), 0]))
        return out
    base = [bx("bar_x", -.205, .205, 0, .016, -.022, .022, D, round=.2), bx("bar_z", -.018, .018, .001, .013, -.150, .150, D, round=.2),
            bx("ear", .178, .192, 0, .058, -.026, .026, D, mirror="x", round=.25), cyl("pin", [.180, .030, 0], .010, .034, L_, axis="x", mirror="x"),
            cyl("stem", [0, .022, 0], .016, .034, D), cyl("pan", [0, .042, 0], .060, .012, L_, round=.3), torus("pan_rim", [0, .048, 0], .048, .0035, M),
            bent("spring_a", [[.196, .022, -.018], [.10, .020, -.050], [.075, .012, -.012]], .007, L_, f=.02),
            bent("spring_b", [[-.196, .022, .018], [-.10, .020, .050], [-.075, .012, .012]], .007, L_, f=.02),
            torus("eye", [.212, .012, 0], .017, .006, D), torus("link", [.238, .014, 0], .018, .006, D, axis="z"), torus("ring", [.274, .008, 0], .028, .007, D)]
    return "Bear trap: open, two toothed jaws on hinges, pan, springs and chain ring", [layer("Steel", "iron", base), layer("Steel_jaw_1", "iron", jaw("a", 1)), layer("Steel_jaw_2", "iron", jaw("b", -1))], \
        {"parts": {"jaw_1": part(["Steel_jaw_1"], "hinge", [0, .03, 0], [1, 0, 0]), "jaw_2": part(["Steel_jaw_2"], "hinge", [0, .03, 0], [-1, 0, 0])}, "setting": ["forest"]}


@piece("cross")
def cross():
    # plain wooden cross 1.2 m, lapped joint
    W, A, D = "#9c6f49", "#ab7c54", "#724c2f"
    post = grp("post", [bx("p", -.055, .055, 0, 1.20, -.032, .032, W, round=.1),
                        grp("grain", [bx("g1", -.022, -.018, .05, .62, .026, .05, D), bx("g2", .016, .020, .30, .74, .026, .05, D), bx("g3", -.004, 0, .94, 1.15, .026, .05, D)], mode="seam", blend=.004)])
    arm = grp("arm", [bx("a", -.36, .36, .765, .875, -.040, .040, A, round=.1),
                      grp("grain", [bx("g4", -.32, -.08, .798, .802, .03, .06, D), bx("g5", .07, .31, .835, .839, .03, .06, D)], mode="seam", blend=.004)])
    return "Cross: plain wooden cross, crossbar lapped over the post", [layer("Wood", "oak", [post, arm])], {"setting": ["graveyard"]}


@piece("ticket")
def ticket():
    # two paper tickets 14 x 7 cm, lying overlapped
    C1, C2, R_ = "#e2c592", "#ecd3a3", "#b5533f"
    def one(n, c, y, at, turn):
        card = [bx("card", -.070, .070, 0, .0018, -.035, .035, c),
                cyl("bites", [-.070, 0, 0], .0042, .02, c, mode="sub", repeat=lin(1, 1, 7, 0, 0, .0104), round=0), cyl("bites2", [.070, 0, 0], .0042, .02, c, mode="sub", repeat=lin(1, 1, 7, 0, 0, .0104), round=0)]
        ink = [bx("long", -.060, .060, .0012, .0024, .0255, .0275, R_, mirror="z"), bx("end", .059, .061, .0012, .0024, -.026, .026, R_, mirror="x"),
               bx("stub", .031, .0326, .0012, .0024, -.026, .026, R_)]
        return grp(n, card+ink, at=P(at[0], y, at[1]), rotate=[0, turn, 0])
    return "Two tickets: notched paper stubs with a ruled red border, one over the other", [layer("Paper", "paper", [one("under", C1, 0, (.012, -.022), 20), one("over", C2, .0017, (-.008, .018), -6)])], {"mount": "surface", "setting": ["festival"]}


run(__file__)
