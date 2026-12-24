"""EX01 part 2: Korean food, African market stall, hive, termite mound, baobab, food, golden stool, royal umbrella. Loaded by ex01.py."""
import math, random
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl
from ex01 import tags, rod

def ell(n, at, size, c, rot=None, **k): return ball(n, at, size, c, **({"rotate": [round(v, 2) for v in rot]} if rot else {}), **k)
def pol(r, a, y): return (r*math.sin(a), y, r*math.cos(a))
def torus(n, y, ro, ri, h, c, **k): return grp(n, [cyl("o", [0, y, 0], ro, h, c, round=.6), cyl("i", [0, y, 0], ri, h*3, c, mode="sub")], **k)


def kimchi_dish():
    r = random.Random(3)
    bowl = [lathe("bowl", [0, 0, 0], [[.072, 0], [.080, .012], [.088, .018], [.128, .040], [.155, .068], [.170, .096], [.176, .112], [.170, .118]], "#8fb59d"),
            lathe("inside", [0, 0, 0], [[.001, .030], [.070, .034], [.115, .052], [.145, .080], [.160, .114], [.168, .140]], "#a9cbb4", mode="sub"),
            torus("foot_line", .020, .11, .086, .006, "#5f8b73", mode="sub")]
    PASTE, PASTE2, STEM, LEAF, LEAF2 = "#c9421f", "#e0692a", "#f1e6c4", "#a9ad4c", "#d8c465"
    leaves, stems, chili, green, seed = [], [], [], [], []
    H, A = .013, .040; Ro = (A*A+H*H)/(2*H); t = .019
    def wave(n, c, x0, x1, w):
        "S-curved sheet in x-y, its outline a long oval, kept between x0 and x1"
        def arc(nm, cx, cy, ylo, yhi): return grp(nm, [cyl("o", [cx, cy, 0], Ro+t/2, .2, c, axis="z"), cyl("i", [cx, cy, 0], Ro-t/2, .3, c, axis="z", mode="sub"), box("clip", [cx, (ylo+yhi)/2, 0], [2*A, yhi-ylo, .3], c, mode="intersect")])
        return grp(n, [arc("a", -A, H-Ro, -.02, .03), arc("b", A, Ro-H, -.03, .02),
                       S("cylinder", "outline", [0, 0, 0], [.164, .2, w], c, mode="intersect"),
                       box("range", [(x0+x1)/2, 0, 0], [x1-x0, .2, .3], c, mode="intersect")])
    def leaf_(i, x, y, z, yaw, pitch, roll, col):
        w = r.uniform(.108, .122)
        body = [wave("body", col, -.045, .052, w)]
        tip = [wave("tip", (LEAF, LEAF2)[i % 2], .050, .09, w)]
        tip += [ell(f"crinkle{k}", [.062, -.004, -.022+.044*k], [.044, .020, .040], (LEAF2, LEAF)[k], blend=.008) for k in range(2)]
        st = [wave("base", STEM, -.085, -.043, w*.9), spl("midrib", [(-.062, .003, 0, .010), (-.040, H+.001, 0, .0085), (.000, .002, .002, .006), (.030, -H+.006, -.002, .0045)], STEM)]
        fl = [ball(f"fl{k}", [u, v, q], [.011, .009, .011], "#8c1f12") for k, (u, v, q) in enumerate(((-.022, H+.004, .028), (-.050, H+.002, -.027), (.040, -H+.006, .022), (.012, -.001+.007, -.030)))]
        sd = [ball(f"se{k}", [u, v, q], [.0095, .008, .0095], "#f0dfae") for k, (u, v, q) in enumerate(((-.036, H+.006, .012), (.022, -H+.010, -.012)))]
        on = [rod("on", (-.040, H+.006, .022), (-.012, H+.004, .002), .0062, "#4f7d32", round=.3)] if i % 3 == 0 else []
        for out, kids, n in ((stems, st, "s"), (leaves, [*body, *tip], "p"), (chili, fl, "c"), (seed, sd, "d"), (green, on, "g")):
            if kids: out.append(grp(f"{n}{i}", kids, at=[x, y, z], rotate=[roll, yaw, pitch]))
    k = 0
    for m, rr, y, off, tilt in ((6, .054, .108, 0, 17), (5, .042, .134, 35, 10), (3, .026, .158, 80, 4)):
        for i in range(m):
            a = math.radians(i*360/m+off)
            leaf_(k, rr*math.sin(a), y+r.uniform(-.005, .006), rr*math.cos(a), math.degrees(a)-90+180*(k % 2)+r.uniform(-25, 25), tilt*(1-2*(k % 2))+r.uniform(-5, 5), r.uniform(-18, 18), (PASTE, PASTE2, PASTE)[k % 3]); k += 1
    leaf_(k, .0, .177, .0, 25, 4, 6, PASTE2)
    core = [ell("core", [0, .092, 0], [.23, .09, .23], "#a8341a"), ell("fill", [-.106, .128, -.038], [.046, .03, .046], "#a8341a"), ell("core2", [0, .132, 0], [.12, .09, .12], "#a8341a")]
    return ("Mass: a shallow celadon bowl on a low foot, hollow. Added: a heap of fifteen folded cabbage leaves, each an S-shaped sheet with a thick pale midrib and stem end, a red pepper-paste body and a crinkled yellow-green edge; pepper flakes, green onion slivers, sesame.",
            tags("kimchi", ["kimchi dish", "side dish", "banchan", "pickled cabbage", "fermented vegetables", "food bowl"], "surface", {"Ceramic": {"material": "porcelain", "finish": ["glazed"]}, "Food": "vegetable", "Food_leaf": "vegetable", "Food_chili": "herb", "Food_onion": "vegetable", "Food_seed": "herb"}, scale=2, setting=["home", "kitchen"]),
            [L("Ceramic", bowl, .25), L("Food", [*core, *stems], .5), L("Food_leaf", leaves, .4), L("Food_chili", chili, .5), L("Food_onion", green, .5), L("Food_seed", seed, .6)])


def rice_cakes_plate():
    W, WD = "#9a5b30", "#6b3a1c"
    plate = [lathe("foot", [0, 0, 0], [[.130, 0], [.132, .012], [.105, .028], [.066, .045], [.058, .070], [.072, .088], [.120, .100]], W),
             lathe("tray", [0, 0, 0], [[.120, .095], [.215, .104], [.236, .120], [.240, .136], [.230, .140]], W),
             cyl("well", [0, .148, 0], .216, .036, "#a8693a", mode="sub", round=.2),
             torus("ring", .130, .170, .160, .008, WD, mode="sub"), torus("foot_band", .018, .15, .122, .008, WD, mode="sub")]
    cols = ["#f1ead6", "#8fa95c", "#e8a7a4", "#e9c767"]
    cakes = {c: [] for c in cols}
    def moon(n, x, y, z, yaw, c, tilt=0):
        kids = [ball("belly", [0, .006, 0], [.122, .058, .122], c), box("half", [0, 0, -.075], [.3, .3, .150], c, mode="sub", round=0),
                ell("fill", [0, .008, .016], [.098, .060, .070], c, blend=.012),
                spl("seam", [(-.056, .012, .002, .008), (-.030, .030, .004, .010), (0, .037, .005, .011), (.030, .030, .004, .010), (.056, .012, .002, .008)], c, .006)]
        cakes[c].append(grp(n, kids, at=[x, y, z], rotate=[tilt, yaw, 0]))
    for i in range(10):
        a = i*math.pi/5+.15
        moon(f"m{i}", .150*math.sin(a), .152, .150*math.cos(a), math.degrees(a)+4, cols[i % 4], 8)
    for i in range(5):
        a = i*2*math.pi/5+.5
        moon(f"n{i}", .128*math.sin(a), .192, .128*math.cos(a), math.degrees(a)-10, cols[(i+1) % 4], 16)
    layers_ = {c: [] for c in ("#f4efe0", "#e58f98", "#8fa95c")}
    def diamond(n, x, y, z, yaw):
        for i, c in enumerate(("#e58f98", "#f4efe0", "#8fa95c")):
            layers_[c].append(grp(f"{n}{i}", [box("d", [0, 0, 0], [.076, .0235, .076], c, round=.12)], at=[x, y+i*.022, z], rotate=[0, yaw, 0]))
    diamond("a", -.045, .142, .028, 12); diamond("b", .050, .142, .018, 50); diamond("c", .000, .142, -.052, 30); diamond("d", .002, .208, .000, 42)
    top = [ball(f"nut{i}", [.002+dx, .276, dz], [.022, .014, .032], "#f0dca0") for i, (dx, dz) in enumerate(((-.014, .008), (.016, -.006)))]
    top += [ell("date", [.0, .274, .0], [.020, .014, .020], "#8c2f1e"), ell("leaf", [-.022, .272, -.016], [.044, .010, .020], "#4f7d32", (0, 35, 0))]
    food = cakes["#f1ead6"]+layers_["#f4efe0"]
    return ("Mass: a turned wooden plate on a flared foot. Cut: the shallow well and two grooves. Added: two rings of half-moon songpyeon with plump backs and crimped seams in four colours, four diamond-cut three-layer tteok stacked in the middle, pine nuts, a jujube slice and a leaf.",
            tags("rice_cake", ["plate of rice cakes", "songpyeon", "tteok", "dumplings", "festival food", "sweets"], "surface", {"Wood": "lumber", "Food": "rice", "Food_green": "rice", "Food_pink": "rice", "Food_yellow": "rice", "Food_topping": "fruit"}, scale=2, setting=["home", "kitchen"]),
            [L("Wood", plate, .35), L("Food", food, .45), L("Food_green", cakes["#8fa95c"]+layers_["#8fa95c"], .45), L("Food_pink", cakes["#e8a7a4"]+layers_["#e58f98"], .45), L("Food_yellow", cakes["#e9c767"], .45), L("Food_topping", top, .5)])


def stall_market():
    r = random.Random(6); P1, P2, ROPE = "#7d5636", "#9a7048", "#b0905c"
    X, Z, HF, HB = 1.15, .72, 1.92, 2.16
    poles, ties = [], []
    for i, (x, z, h) in enumerate(((-X, Z, HF), (X, Z, HF), (-X, -Z, HB), (X, -Z, HB))):
        poles += [spl(f"pole{i}", [(x, 0, z, .062), (x+r.uniform(-.03, .03), h*.5, z, .052), (x, h-.02, z, .05)], P1),
                  spl(f"fork{i}a", [(x, h-.14, z, .045), (x, h+.035, z+.07, .030)], P1), spl(f"fork{i}b", [(x, h-.14, z, .045), (x, h+.035, z-.07, .030)], P1)]
        ties.append(torus(f"tie{i}", h-.11, .082, .042, .08, ROPE, at=[x, 0, z]))
    poles += [rod("beam_f", (-X-.18, HF, Z), (X+.18, HF, Z), .042, P2, round=.3), rod("beam_b", (-X-.18, HB, -Z), (X+.18, HB, -Z), .042, P2, round=.3),
              rod("side", (X, HF-.02, Z+.12), (X, HB-.02, -Z-.12), .036, P2, round=.3), rod("side2", (-X, HF-.02, Z+.12), (-X, HB-.02, -Z-.12), .036, P2, round=.3)]
    # cloth roof: stripes sagging from back beam to front beam
    ang = math.degrees(math.atan2(HB-HF, 2*Z)); length = math.hypot(2*Z, HB-HF)+.16; ym = (HF+HB)/2+.052
    cols = ["#2f4670", "#c98f2e", "#a5342a", "#e2d6b8", "#2f4670", "#a5342a", "#c98f2e", "#2f4670", "#e2d6b8"]
    cloth = []; W = 2.52; p = W/len(cols)
    for i, c in enumerate(cols):
        x = -W/2+p*(i+.5); sag = .07+.015*(i % 2)
        for k in range(6):
            t0, t1 = k/6, (k+1)/6
            pt = lambda t: (-length/2+length*t, -sag*math.sin(math.pi*t))
            (z0, y0), (z1, y1) = pt(t0), pt(t1)
            cloth.append(grp(f"c{i}_{k}", [box("s", [0, 0, 0], [p+.008, .045, math.hypot(z1-z0, y1-y0)+.02], c, round=.15, rotate=[round(-math.degrees(math.atan2(y1-y0, z1-z0)), 2), 0, 0])], at=[x, (y0+y1)/2, (z0+z1)/2]))
        yf = HF+.045
        cloth.append(grp(f"flap{i}", [box("f", [0, -.065, 0], [p-.012, .13, .04], c, round=.1), cyl("tip", [0, -.13, 0], (p-.012)/2, .04, c, axis="z")], at=[x, yf, Z+.085]))
    roof = [grp("Canopy", [g for g in cloth if g["name"].startswith("c")], at=[0, ym, 0], rotate=[round(ang, 2), 0, 0]), *[g for g in cloth if g["name"].startswith("flap")]]
    # table
    table = [grp("legs", [cyl("leg", [1.0, .34, .28], .05, .68, P1, round=.2)], mirror="xz") , rod("rail", (-1.05, .66, .28), (1.05, .66, .28), .038, P1), rod("rail_b", (-1.05, .66, -.28), (1.05, .66, -.28), .038, P1),
             grp("top", [box("plank", [0, .725, 0], [2.20, .06, .165], P2, round=.2)], repeat=lin(1, 1, 4, 0, 0, .175))]
    baskets, pepper, grain, yam, gourd = [], [], [], [], []
    def basket(n, x, y, z, rr, h):
        kids = [lathe("body", [0, 0, 0], [[rr*.62, 0], [rr*.84, h*.25], [rr*.97, h*.65], [rr, h]], "#b08347"),
                cyl("bore", [0, h, 0], rr*.87, h*1.2, "#7a5a30", mode="sub")]
        kids += [torus(f"band{i}", h*f, rr*(.78+.22*f)+.014, rr*.7, .034, "#8a6232") for i, f in enumerate((.28, .60))]
        kids += [torus("rim", h, rr+.022, rr-.04, .052, "#caa164"), grp("staves", [cyl("s", [0, h*.5, 0], .012, h*.75, "#caa164", round=.6)], repeat=rad(12, rr*.89))]
        baskets.append(grp(n, kids, at=[x, y, z]))
    # peppers
    basket("bk_pep", -.72, .75, .02, .29, .22)
    pepper.append(ell("pbed", [-.72, .90, .02], [.46, .14, .46], "#9d2416"))
    for k in range(34):
        a, d = r.uniform(0, 6.28), math.sqrt(r.random())*.21; x, z = -.72+d*math.sin(a), .02+d*math.cos(a); y = .99-d*.28+r.uniform(-.015, .025); b = r.uniform(0, 6.28)
        pepper.append(spl(f"pp{k}", [(x-.065*math.cos(b), y, z-.065*math.sin(b), .030), (x, y+.022, z, .028), (x+.07*math.cos(b+.3), y+r.uniform(-.02, .03), z+.07*math.sin(b+.3), .012)], ("#c8321c", "#b02a18", "#de4a22")[k % 3]))
    # grain
    basket("bk_grain", -.04, .75, -.04, .26, .26)
    grain.append(lathe("mound", [-.04, .92, -.04], [[.228, 0], [.228, .07], [.19, .11], [.12, .165], [.05, .20], [.001, .215]], "#e0bd5c"))
    grain += [ball(f"gr{k}", [-.04+d*math.sin(a), 1.13-d*.55, -.04+d*math.cos(a)], [.035, .028, .035], "#eccc70") for k, (a, d) in enumerate((r.uniform(0, 6.28), r.uniform(0, .18)) for _ in range(26))]
    baskets.append(grp("scoop", [ell("bowl", [0, 0, 0], [.17, .09, .15], "#8a5a30"), box("cut", [0, .07, 0], [.3, .12, .3], "#8a5a30", mode="sub"), rod("handle", (.05, .0, 0), (.20, .08, 0), .022, "#8a5a30")], at=[.05, 1.10, .06], rotate=[0, 30, 14]))
    def tuber(n, a, b, rr, c):
        m = [(a[i]+b[i])/2+r.uniform(-.015, .015) for i in range(3)]
        yam.append(spl(n, [(*a, rr*.55), (*[a[i]*.7+m[i]*.3 for i in range(3)], rr), (*m, rr*.92), (*[b[i]*.7+m[i]*.3 for i in range(3)], rr*.85), (*b, rr*.4)], c))
    Y = ("#8a5a38", "#7a4c2e", "#9a6a44")
    for k, (z, y) in enumerate(((-.18, .815), (-.01, .815), (.17, .815), (-.09, .93), (.08, .93), (.0, 1.035))):
        tuber(f"y{k}", (.40+r.uniform(-.04, .04), y, z+r.uniform(-.03, .03)), (1.02+r.uniform(-.06, .03), y+r.uniform(-.01, .02), z+r.uniform(-.04, .04)), .085, Y[k % 3])
    for k, (x, z, s) in enumerate(((.55, .62, 1.0), (.84, .55, .8), (.30, .50, .65))):
        gourd.append(lathe(f"g{k}", [x, 0, z], [[.05*s, 0], [.14*s, .04*s], [.175*s, .13*s], [.15*s, .22*s], [.07*s, .28*s], [.050*s, .34*s], [.062*s, .38*s], [.001, .40*s]], ("#c98f3c", "#d7a54c", "#b87d30")[k]))
    basket("bk_low", -.66, 0, .10, .30, .34)
    pepper.append(ell("pbed2", [-.66, .29, .10], [.50, .12, .50], "#3f6b2c"))
    for k in range(16):
        a, d = r.uniform(0, 6.28), math.sqrt(r.random())*.2
        pepper.append(ball(f"ok{k}", [-.66+d*math.sin(a), .37-d*.22, .10+d*math.cos(a)], [.105, .085, .105], ("#4f7d32", "#6b9a3c")[k % 2]))
    mat = [box("mat", [0, .012, .08], [2.5, .024, 1.5], "#cdb06a", round=.2), grp("weave", [box("l", [0, .03, .08], [.02, .02, 1.6], "#9d7c40")], repeat=lin(13, 1, 1, .19, 0, 0), mode="sub")]
    return ("Mass: a pole frame of four forked posts, two beams and side rails, under a sagging cloth roof of striped panels with a scalloped front edge. Added: a plank table, baskets with bands and staves heaped with red peppers and grain, stacked yams, green vegetables, gourds, a scoop, a floor mat.",
            tags("stall", ["market stall", "vendor stall", "shop stand", "booth", "bazaar stall", "vegetable stand"], "ground", {"Wood": "log", "Rope": "rope", "Cloth": "cotton", "Wicker": "wicker", "Food_pepper": "vegetable", "Food_grain": "vegetable", "Food_yam": "vegetable", "Gourd": {"material": "gourd", "hollow": True}, "Straw": "straw"}, setting=["market", "town"]),
            [L("Wood", [*poles, *table], .85), L("Rope", ties, .95), L("Cloth", roof, .9), L("Wicker", baskets, .85), L("Food_pepper", pepper, .45), L("Food_grain", grain, .8), L("Food_yam", yam, .9), L("Gourd", gourd, .5), L("Straw", mat, .95)])


def hive_beekeeper():
    r = random.Random(2); TR, BK, BK2, END, ROPE = "#7a5436", "#6b4a30", "#8a6842", "#c09362", "#b0905c"
    post = [spl("trunk", [(0, -.02, 0, .125), (.015, .35, .005, .100), (-.01, .66, 0, .092), (0, .78, 0, .098)], TR),
            spl("arm_f", [(0, .70, 0, .090), (0, .87, .13, .070), (.01, 1.04, .245, .056), (.0, 1.24, .29, .046), (.02, 1.36, .30, .040)], TR, .04),
            spl("arm_b", [(0, .70, 0, .090), (0, .87, -.13, .070), (-.01, 1.04, -.245, .056), (.0, 1.20, -.30, .046), (-.03, 1.33, -.34, .038)], TR, .04),
            spl("snag", [(0, .42, 0, .050), (-.17, .53, .04, .030)], TR, .03),
            box("floor", [0, -.5, 0], [2, 1, 2], TR, mode="sub")]
    y = 1.08
    log = [cyl("log", [0, y, 0], .205, 1.10, "#8a6238", axis="x", round=.08),
           cyl("hollow", [.55, y, 0], .165, .14, "#4a2f1c", axis="x", mode="sub"), cyl("hollow_b", [-.55, y, 0], .165, .14, "#4a2f1c", axis="x", mode="sub")]
    plug = []
    for s in (-1, 1):
        plug += [grp(f"plug{s}", [cyl("p", [0, 0, 0], .170, .07, END, axis="x", round=.15),
                                  grp("rings", [cyl("o", [s*.04, 0, 0], .11, .03, "#8a6238", axis="x"), cyl("i", [s*.04, 0, 0], .095, .2, "#8a6238", axis="x", mode="sub")], mode="sub"),
                                  cyl("hole", [s*.04, -.075, .0], .028, .08, "#2c1b10", axis="x", mode="sub"), cyl("hole2", [s*.04, -.06, .075], .022, .08, "#2c1b10", axis="x", mode="sub"), cyl("hole3", [s*.04, -.06, -.075], .022, .08, "#2c1b10", axis="x", mode="sub")], at=[s*.50, y, 0])]
    strips = []
    for k in range(17):
        a = k*2*math.pi/17+r.uniform(-.08, .08); x0, x1 = -r.uniform(.36, .50), r.uniform(.36, .50); R_ = .205
        strips.append(spl(f"strip{k}", [(x, y+(R_+r.uniform(-.006, .014))*math.cos(a+w), (R_+r.uniform(-.006, .014))*math.sin(a+w), rr) for x, w, rr in ((x0, r.uniform(-.1, .1), .022), (x0*.5, r.uniform(-.09, .09), .043), (0, 0, .040), (x1*.5, r.uniform(-.09, .09), .044), (x1, r.uniform(-.1, .1), .020))], (BK, BK2, "#59402a")[k % 3]))
    sheet = [grp("cap", [cyl("o", [0, y+.01, 0], .285, .72, BK2, axis="x", round=.04), cyl("i", [0, y+.01, 0], .238, .9, BK2, axis="x", mode="sub"), box("lower", [0, y-.29, 0], [1.4, .7, .8], BK2, mode="sub"),
                         *[box(f"split{i}", [r.uniform(-.2, .2), y+.29*math.cos(a), .29*math.sin(a)], [r.uniform(.4, .8), .05, .016], "#4a2f1c", mode="sub", rotate=[round(math.degrees(a), 1), 0, 0]) for i, a in enumerate((-.8, -.45, -.1, .25, .6, .9))],
                         *[box(f"torn{i}", [s*.37, y+.27*math.cos(a), .27*math.sin(a)], [r.uniform(.10, .18), .12, .09], BK2, mode="sub", rotate=[round(math.degrees(a), 1), 40*s, 0]) for i, (s, a) in enumerate((s, q) for s in (-1, 1) for q in (-.9, -.25, .5))]])]
    bark = [*strips, *sheet]
    rope = [grp(f"tie{s}", [cyl("o", [s*.24, y+.012, 0], .300, .040, ROPE, axis="x", round=.6), cyl("i", [s*.24, y+.012, 0], .265, .2, ROPE, axis="x", mode="sub")]) for s in (-1, 1)]
    rope += [spl("sling", [(.24, y+.26, .08, .022), (.06, 1.36, .27, .022), (.02, 1.30, .33, .022), (-.04, 1.27, .28, .022), (-.24, y+.25, .11, .022)], ROPE),
             torus("lash", .73, .125, .08, .07, ROPE)]
    stones = [ell(f"s{i}", [x, .05, z], [w, .15, w*.8], "#8f8d84", (r.uniform(-10, 10), r.uniform(0, 180), r.uniform(-10, 10))) for i, (x, z, w) in enumerate(((.14, .09, .24), (-.12, .12, .20), (-.08, -.14, .26), (.15, -.09, .18)))]
    return ("Mass: a forked trunk carrying a hollow log across its V. Cut: both ends hollowed, furrows and torn edges in the bark, entrance holes in the end plugs. Added: a bark sleeve, a second sheet of bark laid on top as a rain cover, rope bands, a sling to the fork, wedging stones.",
            tags("beehive", ["log hive", "bee hive", "honey log", "apiary", "beekeeping", "hive in a tree fork"], "ground", {"Wood": "log", "Wood_log": {"material": "log", "hollow": True}, "Bark": "bark", "Rope": "rope", "Stone": "stone"}, setting=["farm", "forest"]),
            [L("Wood", post, .9), L("Wood_log", [*log, *plug], .85), L("Bark", bark, .97), L("Rope", rope, .95), L("Stone", stones, .9)])


def termite_mound():
    r = random.Random(7); E1, E2, ED = "#a9552f", "#b9663a", "#6e3018"
    kids = [lathe("skirt", [0, 0, 0], [[.86, 0], [.80, .10], [.60, .30], [.42, .52], [.20, .75]], E1)]
    spires = [(0, 0, 2.55, .42, .04, -.02), (.46, .14, 1.62, .27, .10, .05), (-.42, .22, 1.30, .26, -.12, .08), (-.28, -.36, 1.92, .28, -.06, -.09), (.30, -.38, 1.10, .24, .10, -.10), (.10, .50, .82, .22, .02, .10)]
    for i, (x, z, h, rr, lx, lz) in enumerate(spires):
        P = lambda t: (x*(1-t*.25)+lx*t+.035*math.sin(t*7+i), h*t, z*(1-t*.25)+lz*t+.03*math.cos(t*5+i))
        kids.append(spl(f"spire{i}", [(*P(0), rr*1.15), (*P(.3), rr*.82), (*P(.55), rr*.66), (*P(.78), rr*.42), (*P(1), rr*.16)], E1 if i % 2 == 0 else E2, .10))
        n = 6 if h > 1.5 else 5
        for k in range(n):
            a = k*2*math.pi/n+i*.7+r.uniform(-.2, .2); top = r.uniform(.62, .86)
            def q(t, ri):
                px, py, pz = P(t); return (px+ri*math.sin(a+.25*t), py, pz+ri*math.cos(a+.25*t))
            kids.append(spl(f"rib{i}_{k}", [(*q(.02, rr*1.22), rr*.36), (*q(.3*top/.75, rr*.78), rr*.27), (*q(.6*top/.75, rr*.56), rr*.21), (*q(top, rr*.33), rr*.11)], E2 if i % 2 == 0 else E1, .045))
        if h > 1.2: kids.append(spl(f"knob{i}", [(*P(.72), rr*.3), (P(.9)[0]+rr*.5, h*.86, P(.9)[2]+rr*.2, rr*.14)], E1, .06))
    holes = [ball(f"hole{i}", [x, y, z], [.13, .17, .13], ED, mode="sub", blend=.02) for i, (x, y, z) in enumerate(((.33, .66, .42), (-.55, .42, .38), (.06, 1.55, .25), (.62, .35, -.12), (-.30, 1.10, -.60)))]
    clods = [ell(f"clod{i}", [x, .05, z], [w, w*.6, w*.8], E2, (r.uniform(-20, 20), r.uniform(0, 180), 0), blend=.04) for i, (x, z, w) in enumerate(((.82, .28, .26), (-.72, .50, .20), (-.80, -.22, .30), (.40, .78, .18), (.55, -.68, .24)))]
    whole = [grp("mound", [*kids, *clods, *holes, box("floor", [0, -.6, 0], [4, 1.2, 4], E1, mode="sub")])]
    return ("Mass: a broad skirt of earth with six leaning spires of different height, all one body. Added: ribs running up every spire, side knobs, fallen clods. Cut: vent holes; the foot is cut flat. Not symmetric.",
            tags("termite_mound", ["ant hill", "termite hill", "termite nest", "earth mound", "red mound", "savanna mound"], "ground", {"Earth": {"material": "soil", "hollow": True}}, setting=["farm"]),
            [L("Earth", whole, .98)])


def tree_baobab():
    r = random.Random(11); BK, BK2, BKD = "#9a7b66", "#ab8d76", "#6e5546"
    prof = [[1.62, 0], [1.34, .30], [1.36, .80], [1.52, 1.45], [1.50, 2.10], [1.32, 2.85], [1.02, 3.45], [.86, 3.85], [.62, 4.15]]
    def rad_at(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[-1][0]
    kids = [lathe("trunk", [0, 0, 0], prof, BK)]
    n = 10
    for k in range(n):
        a = k*2*math.pi/n+r.uniform(-.15, .15); w = r.uniform(.26, .40); tw = r.uniform(-.2, .2)
        pts = [(*pol(rad_at(y)-w*.55+(.30 if y < .1 else 0), a+tw*y/4, y), w*f) for y, f in ((0, .9), (.55, .8), (1.5, 1.0), (2.5, .85), (3.35, .7), (3.95, .5))]
        kids.append(spl(f"fold{k}", pts, BK if k % 2 else BK2, .10))
        a2 = a+math.pi/n
        kids.append(spl(f"crease{k}", [(*pol(rad_at(y)+.055, a2+tw*y/4, y), rr) for y, rr in ((.25, .02), (1.0, .075), (2.0, .085), (2.9, .06), (3.5, .02))], BKD, .10, mode="sub"))
    for k in range(6):
        a = k*1.05+.4
        kids.append(spl(f"root{k}", [(*pol(1.2, a, .55), .28), (*pol(1.75, a+.08, .14), .17), (*pol(2.15, a+.2, .04), .08)], BK, .15))
    tips = []
    br = [(0.2, 2.45, 5.35, .40), (1.35, 2.15, 5.75, .36), (2.35, 2.55, 5.05, .34), (3.30, 2.10, 5.65, .38), (4.35, 2.50, 5.20, .36), (5.35, 1.95, 5.90, .33), (2.0, .45, 6.25, .42)]
    for i, (a, R_, y, w) in enumerate(br):
        base = pol(.45, a, 3.7); elbow = pol(R_*.55, a+.12, 4.45+(y-5)*.55); end = pol(R_, a-.04, y)
        kids.append(spl(f"branch{i}", [(*base, w*1.15), (*elbow, w*.68), (*end, w*.30)], BK if i % 2 else BK2, .14))
        fork = pol(R_*.95, a+.42, y-.12)
        kids.append(spl(f"twig{i}", [(*elbow, w*.45), (*pol(R_*.75, a+.33, (elbow[1]+y)/2+.15), w*.28), (*fork, w*.15)], BK, .06))
        tips += [(end, 1.0), (fork, .68)]
    kids.append(box("floor", [0, -1, 0], [8, 2, 8], BK, mode="sub"))
    leaves = {0: [], 1: []}
    for j, (p, s) in enumerate(tips):
        g = []; core = (p[0], p[1]+.14*s, p[2])
        g.append(ell("heart", list(core), [.62*s, .36*s, .62*s], "#3f5c28", (r.uniform(-15, 15), r.uniform(0, 180), r.uniform(-15, 15))))
        m = int(17*s)+4
        for k in range(m):
            t = (k+.5)/m; el = math.asin(-.55+1.55*t); az = k*2.39996+j
            d = (math.cos(el)*math.sin(az), math.sin(el), math.cos(el)*math.cos(az))
            rr = .39*s*r.uniform(.85, 1.12); at = [core[0]+d[0]*rr*1.15, core[1]+d[1]*rr*.75, core[2]+d[2]*rr*1.15]
            g.append(ell(f"leaf{k}", at, [.54, .11, .26], ("#5c8434", "#74973c", "#4a702d")[k % 3], (r.uniform(-30, 30), math.degrees(az)-90+r.uniform(-35, 35), -math.degrees(el)*.5+r.uniform(-15, 15))))
        if j == 10: g.append(spl("stalk", [(-1.84, 6.59, .90, .05), (-1.68, 6.45, 1.0, .045), (-1.50, 6.28, 1.11, .05)], "#4a702d"))   # holds the outermost leaf tip
        leaves[j % 2].append(grp(f"tuft{j}", g))
    return ("Mass: a huge bottle-shaped trunk turned on a profile, swollen low and pinched under the crown. Added: ten thick bark folds running up it, spreading roots, seven stubby branches each with a fork. Cut: deep creases between the folds. Crown: tufts of many small overlapping leaves at every branch end.",
            tags("tree", ["baobab", "african tree", "savanna tree", "upside down tree", "tree of life"], "ground", {"Wood": "log", "Leaf": "leaf"}, setting=["forest"]),
            [L("Wood", [grp("trunk", kids)], .95), L("Leaf", leaves[0]+leaves[1], .8)])


def bowl_injera():
    r = random.Random(5); ST, STD, RED_, GRN, CRM = "#cfa858", "#8a6232", "#a5342a", "#3e6b45", "#e2d6b8"
    table = [lathe("stand", [0, 0, 0], [[.205, 0], [.212, .018], [.170, .065], [.125, .135], [.135, .175], [.205, .225], [.285, .262]], ST),
             lathe("top", [0, 0, 0], [[.280, .255], [.335, .268], [.350, .300], [.340, .312]], ST),
             cyl("well", [0, .325, 0], .322, .040, "#dcbb72", mode="sub", round=.15),
             torus("coil_a", .100, .20, .132, .009, STD, mode="sub"),
             torus("rim", .308, .352, .320, .028, RED_)]
    paintk = []
    for n, c, y, rr, m, s in (("base", RED_, .040, .187, 14, .038), ("waist", GRN, .152, .126, 12, .030), ("flare", RED_, .236, .228, 18, .036), ("rimz", GRN, .285, .340, 24, .030)):
        paintk.append(grp(n, [box("d", [0, 0, 0], [s, s, .030], c, rotate=[0, 0, 45])], at=[0, y, 0], repeat=rad(m, rr)))
    paintk += [torus("band_low", .013, .216, .19, .016, CRM), torus("band_mid", .183, .150, .12, .016, CRM)]
    bread = [cyl("injera", [0, .312, 0], .305, .020, "#c9a878", round=.4)]
    for i, (rr, m) in enumerate(((.075, 8), (.14, 15), (.215, 22), (.272, 30))):
        bread.append(ball(f"eye{i}", [0, .325, 0], [.017, .012, .017], "#9d7c54", mode="sub", repeat=rad(m, rr)))
    rolls = []
    for i, (x, z, yaw) in enumerate(((-.19, .10, 40), (-.135, .175, 52), (-.215, .02, 20))):
        rolls.append(grp(f"roll{i}", [cyl("o", [0, 0, 0], .034, .135, "#d8bc8c", axis="x", round=.15), cyl("g", [0, 0, 0], .022, .2, "#8c6c44", axis="x", mode="sub"), cyl("core", [0, 0, 0], .014, .13, "#d8bc8c", axis="x", round=.2)], at=[x, .354, z], rotate=[0, yaw, 0]))
    def heap(n, x, z, rr, h, c, c2, s, m, base=None):
        out = [ell(f"{n}b", [x, .322, z], [rr*2.0, h*1.5, rr*1.8], base or c)]
        for k in range(m):
            a, d = k*2.39996, math.sqrt((k+.5)/m)*rr*.88
            yy = .322+h*.75*math.sqrt(max(0, 1-(d/rr)**2))+r.uniform(-.004, .006)
            out.append(ell(f"{n}{k}", [x+d*math.sin(a), yy, z+d*math.cos(a)], [s*r.uniform(.85, 1.2), s*.75, s], (c, c2)[k % 2], (r.uniform(-25, 25), r.uniform(0, 180), r.uniform(-25, 25)), blend=.004))
        return out
    wat = heap("doro", .0, -.02, .092, .062, "#8c2a14", "#a53a18", .048, 18)
    wat += [cyl("drum", [-.02, .395, .02], .024, .08, "#7a2410", axis="x", round=.8)]
    eggw = [grp("egg", [ball("white", [0, 0, 0], [.064, .072, .082], "#f4ecd8"), box("half", [0, .05, 0], [.2, .1, .2], "#f4ecd8", mode="sub")], at=[x, y, z], rotate=[tx, ty, 0]) for x, y, z, tx, ty in ((.038, .385, .048, 12, 20), (-.052, .378, -.052, -14, -30))]
    yolk = [ell(f"yolk{i}", [x, y+.001, z], [.032, .016, .036], "#e8a824", (tx, ty, 0)) for i, (x, y, z, tx, ty) in enumerate(((.038, .385, .048, 12, 20), (-.052, .378, -.052, -14, -30)))]
    misir = heap("misir", .165, .055, .070, .042, "#d8641e", "#ea7c28", .027, 26)
    kik = heap("kik", .085, -.178, .068, .038, "#d9a92c", "#ecc247", .027, 24)
    gomen = heap("gomen", -.105, -.160, .072, .040, "#2f5a26", "#46752f", .042, 20)
    cabbage = heap("tik", .045, .185, .068, .034, "#c8c47a", "#dc8a3c", .034, 18)
    cheese = heap("ayib", .185, -.085, .045, .028, "#f2ead6", "#fbf6e8", .023, 14)
    return ("Mass: a woven stand flaring from a narrow waist to a wide tray, with raised bands and diamonds. Cut: the tray well, the spongy eyes of the bread. Added: one round flatbread, three rolled ones, separate heaps of chicken stew with halved eggs, red and yellow lentils, greens, cabbage and fresh cheese.",
            tags("injera", ["injera platter", "ethiopian food", "mesob", "feast platter", "flatbread with stew", "shared meal"], "surface", {"Wicker": {"material": "wicker", "hollow": True}, "Wicker_paint": "straw", "Food_bread": "bread", "Food_meat": "meat", "Food_egg": "food", "Food_veg": "vegetable", "Food_cheese": "cheese"}, setting=["home", "kitchen"]),
            [L("Wicker", table, .85), L("Wicker_paint", paintk, .8), L("Food_bread", bread+rolls, .7), L("Food_meat", wat, .35), L("Food_egg", eggw+yolk, .35), L("Food_veg", misir+kik+gomen+cabbage, .5), L("Food_cheese", cheese, .6)])


def yams_bundle():
    r = random.Random(14); C = ("#8a5a38", "#75482b", "#9b6b45"); DK = "#4f2f1a"
    yams, roots = [], []
    spots = ((-.135, .070, 0), (.0, .075, 3), (.138, .068, -4), (-.066, .185, 5), (.070, .182, -2), (.002, .285, 8))
    for i, (z, y, yaw) in enumerate(spots):
        ln = r.uniform(.23, .29); xo = r.uniform(-.035, .035); w = r.uniform(.070, .080); bend = r.uniform(.022, .040)*r.choice([-1, 1]); f = 1 if i % 2 else -1
        pts = [(-ln*f, .0, bend, w*.30), (-ln*.72*f, 0, bend*.2, w*.62), (-ln*.3*f, .008, -bend, w*.76), (ln*.2*f, -.006, -bend*.3, w*1.08), (ln*.65*f, .006, bend*.6, w*1.14), (ln*.95*f, 0, bend*.2, w*.66)]
        g = [spl("tuber", pts, C[i % 3])]
        g += [ball(f"lump{k}", [r.uniform(-ln*.3, ln*.8)*f, r.uniform(-.035, .045), r.choice([-1, 1])*w*r.uniform(.55, .9)], [r.uniform(.05, .10), r.uniform(.045, .07), .055], C[i % 3], blend=.025) for k in range(6)]
        g += [ball(f"pit{k}", [r.uniform(-ln*.6, ln*.7), w*r.uniform(.8, 1.05)*math.cos(a), w*r.uniform(.8, 1.05)*math.sin(a)], [r.uniform(.018, .034), .016, .020], DK, mode="sub") for k, a in enumerate([r.uniform(-1.9, 1.9) for _ in range(16)])]
        g += [box(f"crack{k}", [r.uniform(-ln*.5, ln*.6), w*math.cos(a), w*math.sin(a)], [.007, .05, .05], DK, mode="sub", rotate=[round(math.degrees(a), 1), r.uniform(-35, 35), 0]) for k, a in enumerate((-.6, .2, 1.0, 1.6))]
        if i in (1, 5): g += [box("sliced", [f*(ln*.80+.2), 0, 0], [.4, .3, .3], "#f0e2b8", mode="sub")]
        yams.append(grp(f"yam{i}", g, at=[xo, y, z], rotate=[0, yaw*1.8, 0]))
        a_ = math.radians(yaw*1.8)
        def W3(lx, ly, lz): return (xo+lx*math.cos(a_)+lz*math.sin(a_), y+ly, z-lx*math.sin(a_)+lz*math.cos(a_))
        roots += [spl(f"hair{i}_{k}", [(*W3(-ln*f*.97, 0, bend), .009), (*W3(-ln*f-f*r.uniform(.035, .065), r.uniform(-.015, .035), bend+r.uniform(-.04, .04)), .005)], "#c9a876") for k in range(4)]
    loop = [(-.222, .060), (-.190, .150), (-.115, .255), (-.045, .345), (.055, .348), (.125, .255), (.196, .148), (.222, .060), (.150, .006), (0, .002), (-.150, .006), (-.222, .060)]
    rope = [spl(f"band{j}{i}", [(x+dx, y, z, .011), (x+dx, y2, z2, .011)], "#c9a45c") for j, x in enumerate((-.085, .095)) for dx in (-.012, .012) for i, ((z, y), (z2, y2)) in enumerate(zip(loop, loop[1:]))]
    rope += [ball(f"knot{j}", [x, .362, .006], [.055, .040, .05], "#c9a45c") for j, x in enumerate((-.085, .095))]
    rope += [spl(f"tail{j}{k}", [(x, .362, .006, .010), (x+.03*k, .395, .03*k, .008), (x+.07*k, .385, .07*k, .007)], "#c9a45c") for j, x in enumerate((-.085, .095)) for k in (-1, 1)]
    return ("Mass: six long tubers stacked three, two, one. Added: knobby swellings, fine root hairs, two bands of raffia tied round the pile with knots and tails. Cut: skin pits and ring cracks; two tubers sliced through to show the pale flesh.",
            tags("yam", ["yams", "bundle of yams", "tubers", "root vegetables", "cassava", "harvest"], "surface", {"Food": "vegetable", "Food_root": "vegetable", "Raffia": "raffia"}, setting=["farm", "market"]),
            [L("Food", yams, .95), L("Food_root", roots, .95), L("Raffia", rope, .9)])


def stool_king_golden():
    G, GL, GD = "#c39a3c", "#d9b556", "#8f6a22"
    W_, H_ = .33, .11; R_ = (W_*W_+H_*H_)/(2*H_); y0 = .355
    seat = grp("seat", [cyl("o", [0, y0+R_, 0], R_, .27, G, axis="z", round=.04), cyl("i", [0, y0+R_, 0], R_-.055, .5, G, axis="z", mode="sub"),
                        box("clip", [0, y0+H_-.20, 0], [2*W_, .50, .5], G, mode="intersect"),
                        box("centre_line", [0, y0, 0], [.018, .2, .4], GD, mode="seam", blend=.008)])
    x_end = W_; y_end = y0+R_-math.sqrt(R_*R_-W_*W_)+.02
    ends = [cyl("end_roll", [x_end-.004, y_end+.008, 0], .040, .295, GL, axis="z", round=.3, mirror="x"),
            cyl("end_cap", [x_end-.004, y_end+.008, .148], .022, .02, GD, axis="z", round=.3, mirror="xz")]
    studs = [ball("bead", [x, y0+R_-math.sqrt((R_-.027)**2-x*x), .134], [.026, .026, .018], GL, mirror="xz") for x in (.04, .10, .16, .22, .275)]
    mid = [lathe("drum", [0, 0, 0], [[.105, .070], [.092, .090], [.080, .150], [.082, .240], [.096, .320], [.112, .352]], G),
           cyl("core", [0, .21, 0], .050, .40, GD, mode="sub"),
           box("win", [0, .205, 0], [.052, .115, .4], GD, mode="sub", round=.9), box("win2", [0, .205, 0], [.4, .115, .052], GD, mode="sub", round=.9),
           cyl("axle", [0, .21, 0], .030, .34, GL, round=.2), ball("orb", [0, .205, 0], [.060, .060, .060], GL),
           torus("ring_a", .105, .108, .06, .022, GL), torus("ring_b", .308, .105, .06, .022, GL)]
    legs = [spl("strut", [(.235, .075, .085, .030), (.185, .15, .09, .024), (.190, .25, .09, .024), (.250, .385, .085, .030)], G, mirror="xz")]
    base = [box("plinth", [0, .060, 0], [.56, .040, .28], G, round=.15), box("plinth_top", [0, .085, 0], [.48, .020, .23], GL, round=.2),
            box("foot", [.235, .022, .098], [.080, .045, .070], GD, round=.4, mirror="xz"),
            grp("teeth", [box("t", [0, .060, .140], [.020, .020, .02], GD, rotate=[0, 0, 45], mirror="z")], repeat=lin(11, 1, 1, .046, 0, 0))]
    bells, chains = [], []
    for i, (x, z, drop) in enumerate(((-.325, .09, .145), (-.325, -.09, .185), (.325, .09, .185), (.325, -.09, .145))):
        y = y_end-.02
        for k in range(int(drop/.030)+1):
            c = [x, y-.030*k-.01, z]
            chains.append(grp(f"link{i}{k}", [cyl("o", c, .019, .010, G, axis="z" if k % 2 else "x", round=.4), cyl("i", c, .006, .1, G, axis="z" if k % 2 else "x", mode="sub")]))
        yb = y-drop-.062
        bells.append(grp(f"bell{i}", [lathe("b", [x, yb, z], [[.040, 0], [.042, .010], [.031, .026], [.027, .052], [.012, .070], [.001, .074]], GL), cyl("mouth", [x, yb, z], .028, .04, GD, mode="sub"),
                                      ball("clap", [x, yb+.006, z], [.022, .022, .022], GD), rod("stem", (x, yb+.006, z), (x, yb+.03, z), .006, GD), torus("lip", yb+.014, .046, .034, .012, G, at=[x, 0, z])]))
    return ("Mass: a crescent seat with rolled ends over a waisted central drum on a flat plinth with feet. Cut: the drum pierced by two crossing windows around an orb, a centre line and base notches. Added: four bowed corner struts, bead rows, bells hanging on chains from both ends. Mirror x and z but for the chain lengths.",
            tags("stool", ["golden stool", "royal stool", "king's stool", "throne stool", "gilded seat", "ashanti stool"], "ground", {"Wood": {"material": "lumber", "finish": ["carved", "gilded"]}, "Metal": "brass"}, setting=["palace"]),
            [L("Wood", [seat, *ends, *studs, *mid, *legs, *base], .3, .75), L("Metal", [*chains, *bells], .28, .85)])


def umbrella_royal():
    V, V2, G, GD, W_ = "#8e1f2c", "#2f3f7a", "#c9a23e", "#8f6a22", "#5a3520"
    R_, y0, y1 = 1.06, 2.05, 2.52
    prof = [(R_*math.cos(t), y0+(y1-y0)*math.sin(t)) for t in [math.pi/2*i/11 for i in range(12)]]
    outer = [[round(max(a, .001), 4), round(b, 4)] for a, b in prof]
    inner = [[round(max(a-.06, .001), 4), round(b-.05, 4)] for a, b in prof]; inner = [[inner[0][0], inner[0][1]-.05], *inner[1:]]
    dome = [lathe("dome", [0, 0, 0], outer, V), lathe("under", [0, 0, 0], inner, V, mode="sub")]
    panels = [grp("alt", [grp("wedge", [lathe("skin", [0, 0, 0], [[a+.008, b+.008] for a, b in outer], V2), lathe("in", [0, 0, 0], inner, V2, mode="sub"),
                                        box("half_a", [0, 2.3, .8], [1.6, 1, 1.6], V2, mode="intersect", rotate=[0, 0, 0]),
                                        box("side_a", [1.0*math.cos(math.radians(22.5)), 2.3, -1.0*math.sin(math.radians(22.5))+0], [2, 1, 2], V2, mode="sub", rotate=[0, 22.5, 0]),
                                        box("side_b", [-1.0*math.cos(math.radians(22.5)), 2.3, -1.0*math.sin(math.radians(22.5))], [2, 1, 2], V2, mode="sub", rotate=[0, -22.5, 0])], rotate=[0, k*90, 0]) for k in range(4)])]
    ribs = []
    for k in range(8):
        a = k*math.pi/4+math.pi/8
        ribs.append(spl(f"rib{k}", [(*[(prof[i][0]+.008)*math.sin(a), prof[i][1]+.006, (prof[i][0]+.008)*math.cos(a)], .024) for i in (0, 3, 6, 9, 11)], G))
    ribs += [torus("rim", y0+.01, R_+.03, R_-.07, .06, G)]
    ribs += [grp("motif", [box("d", [0, 0, 0], [.13, .13, .05], G, rotate=[0, 0, 45]), ball("s", [0, 0, .03], [.06, .06, .04], GD)], at=[0, y0+(y1-y0)*.45, 0], repeat=rad(8, R_*.885))]
    skirt = [grp("valance", [cyl("o", [0, y0-.13, 0], R_+.005, .28, V), cyl("i", [0, y0-.13, 0], R_-.045, .6, V, mode="sub"),
                             grp("bites", [cyl("b", [0, 0, 0], .175, .30, V, axis="z")], at=[0, y0-.30, 0], repeat=rad(16, R_), mode="sub")])]
    trim = [torus("braid", y0-.055, R_+.022, R_-.03, .04, G),
            grp("emb", [box("d", [0, 0, 0], [.085, .085, .04], G, rotate=[0, 0, 45])], at=[0, y0-.13, 0], repeat=rad(16, R_)),
            grp("fringe", [cyl("cord", [0, 0, 0], .024, .10, G, round=.5), ball("tassel", [0, -.075, 0], [.075, .10, .075], G)], at=[0, y0-.20, 0], repeat=rad(48, R_-.018))]
    pole = [cyl("pole", [0, 1.27, 0], .042, 2.50, W_, round=.1),
            lathe("foot", [0, 0, 0], [[.075, 0], [.08, .03], [.05, .09], [.046, .16]], GD),
            torus("g1", .90, .066, .02, .06, G), torus("g2", 1.20, .066, .02, .06, G), cyl("grip", [0, 1.05, 0], .052, .28, V),
            lathe("socket", [0, 0, 0], [[.05, 1.86], [.085, 1.93], [.06, 1.98]], G)]
    stretch = [grp("spoke", [rod("s", (0, 1.90, .02), (0, 2.14, .90), .022, W_)], repeat=rad(8, 0)), ]
    fin = [lathe("neck", [0, 0, 0], [[.15, 2.50], [.165, 2.535], [.09, 2.56], [.055, 2.60], [.095, 2.65], [.10, 2.68], [.06, 2.72], [.04, 2.74]], G),
           ball("body", [0, 2.87, -.01], [.20, .20, .30], G), spl("breast", [(0, 2.74, 0, .032), (0, 2.82, 0, .05)], G),
           spl("neck_bird", [(0, 2.90, .08, .070), (0, 3.02, .14, .045), (0, 3.09, .12, .048)], G, .02), ball("head", [0, 3.10, .13], [.11, .11, .12], G),
           spl("beak", [(0, 3.10, .17, .032), (0, 3.08, .26, .012)], GD),
           spl("tail", [(0, 2.87, -.12, .065), (0, 2.96, -.24, .045), (0, 3.08, -.28, .028)], G, .03),
           ball("wing", [.095, 2.89, -.04], [.07, .14, .24], GD, rotate=[20, 0, 0], mirror="x"),
           ball("eye", [.048, 3.12, .15], [.025, .025, .025], "#2b2b2b", mirror="x")]
    return ("Mass: a wide domed velvet canopy, a thin shell, on a tall pole. Cut: the underside hollowed, the hanging valance bitten into sixteen scallops. Added: alternating panels, gold ribs and rim, diamond appliqués, a braid and tassel fringe, inner spokes, a grip and foot cap, a gilded bird on a turned knop as finial.",
            tags("umbrella", ["royal umbrella", "parasol", "state umbrella", "chief's umbrella", "ceremonial canopy", "sunshade"], "held", {"Velvet": {"material": "velvet", "hollow": True}, "Gold": {"material": "brass", "finish": ["gilded"], "hollow": True}, "Wood": "lumber", "Gold_finial": {"material": "lumber", "finish": ["carved", "gilded"]}}, setting=["palace"]),
            [L("Velvet", [*dome, *panels, *skirt], .85), L("Gold", [*ribs, *trim], .3, .8), L("Wood", [*pole, *stretch], .6), L("Gold_finial", fin, .3, .75)])


K, A = "korean/props/food", "african/props/"
TYPES = {"kimchi_dish": K, "rice_cakes_plate": K, "stall_market": A+"trade", "hive_beekeeper": A+"farming", "termite_mound": A+"nature", "tree_baobab": A+"plants",
         "bowl_injera": A+"food", "yams_bundle": A+"food", "stool_king_golden": A+"furniture", "umbrella_royal": A+"ceremonial"}
