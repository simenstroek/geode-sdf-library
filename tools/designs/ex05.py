"""EX05: kimchi redo, six Native American props, ten First Nations props. No reference pictures; generic crest-style forms.
Usage: python tools/designs/ex05.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import R, spl, frame
from he04 import ovoid, BLACK, RED, GREEN, CREAM
from fn01 import uform, eye_, eye_unit, mouth, nose, oring, frame_, inflate
from ex03 import M, tags, V, rod, aim, chunk, prism

OUT = {}
def design(path):
    def f(fn): OUT[path] = fn; return fn
    return f
def sp(n, pts, r, c, **k): return spl(n, [(*p, r) for p in pts] if len(pts[0]) == 3 else pts, c, k.pop("blend", 0), **k)
def turn(n, kids, yaw, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, yaw, 0], **k)
NA, FN = "native_american/props/", "first_nations/props/"


# ======================================================== Part 1
@design("korean/props/food/kimchi_dish")
def kimchi():
    CEL, CELD, RIB, PALE, CH, CHD, GR, GRD, ON = "#8fb59d", "#6f9a83", "#f1ead0", "#c9cf86", "#b4321f", "#8a2318", "#72862c", "#46691f", "#e9efd8"
    bowl = [lathe("bowl", [0, 0, 0], [[0, 0], [.074, .001], [.077, .018], [.098, .028], [.128, .050], [.146, .080], [.156, .116], [.152, .122]], CEL),
            lathe("inside", [0, 0, 0], [[0, .030], [.055, .032], [.098, .048], [.126, .078], [.140, .112], [.146, .15]], CEL, mode="sub"),
            cyl("foot_line", [0, .016, 0], .2, .006, CELD, mode="seam", blend=.004)]
    def leaf(i, at, yaw, pitch, roll, ln, wd):
        a = ln/2; b = wd/2
        blade = [ball("blade", [.012, 0, 0], [ln*.92, .040, wd], CH), ball("fold", [a*.40, .014, 0], [ln*.50, .044, wd*.72], "#c8421f", blend=.018),
                 ball("wrinkle", [a*.05, .040, b*.46], [ln*.62, .018, .024], CHD, mode="sub", blend=.006, mirror="z"),
                 ball("base", [-a*.70, 0, 0], [ln*.34, .042, wd*.60], PALE, blend=.016)]
        edge = [ball("sheet", [.020, .004, 0], [ln*1.06, .024, wd*1.17], GR), box("tip_half", [a*.55+.02, 0, 0], [ln*.75, .2, wd*1.5], GR, mode="intersect", blend=.012)]
        def side(n, t, r, k, y, d, c, **q): return ball(n, [(.020 if k > 1 else .012)+a*k*math.cos(t), y, b*(1.20 if k > 1 else 1.0)*math.sin(t)], d, c, **q)
        for j, t in enumerate((.32, .80, 1.35, 1.88)):
            edge.append(side(f"bite{j}", t, 0, 1.09, .004, [.022, .06, .022], GR, mode="sub", blend=.004, mirror="z"))
        edge.append(side("tip_bite", 0, 0, 1.09, .004, [.018, .06, .018], GR, mode="sub", blend=.004))
        edge += [side(f"ruffle{j}", t, 0, .95, .010, [.032, .024, .032], "#8a9a34", blend=.012, mirror="z") for j, t in enumerate((.55, 1.15))]
        edge.append(side("ruffle_tip", .0, 0, .95, .010, [.030, .024, .030], "#8a9a34", blend=.012))
        frill = [grp("frill", edge)]
        rib = [ball("rib_base", [-a*.56, .015, 0], [ln*.55, .030, wd*.36], RIB), ball("rib_mid", [-a*.02, .027, 0], [ln*.58, .022, wd*.17], RIB, blend=.02),
               spl("rib_tip", [(a*.1, .030, 0, .0085), (a*.6, .032, -.006, .0062)], RIB, .006)]
        g = lambda n, kids: grp(n, [grp("p", kids, rotate=[roll, 0, pitch])], at=R(at), rotate=[0, yaw, 0])
        return g(f"chili{i}", blade), g(f"rib{i}", rib), g(f"frill{i}", frill)
    ls = [leaf(0, (-.028, .110, -.048), 20, 8, -20, .235, .140), leaf(1, (.024, .114, .048), 200, 10, 24, .230, .135),
          leaf(2, (.036, .140, -.028), 128, 18, 14, .195, .120), leaf(3, (-.022, .162, .012), -38, 13, 10, .220, .128)]
    heart = [ball("bed", [0, .086, 0], [.255, .085, .255], CHD)]
    flakes = [ball(f"flake{i}", [x, y, z], [.015, .010, .015], "#e8d9a8") for i, (x, y, z) in enumerate(((-.040, .198, .020), (.012, .196, -.006), (-.010, .192, .046)))]
    onions = []
    for i, p in enumerate(([(-.150, .158, .040), (-.07, .176, .058), (.03, .172, .062), (.085, .152, .062)], [(-.118, .138, .092), (-.05, .158, .085), (.04, .154, .088), (.090, .134, .082)])):
        onions += [spl(f"green{i}", [(*p[0], .0075), (*p[1], .0095), (*p[2], .0095)], "#4f7f2a", 0), spl(f"white{i}", [(*p[2], .0098), (*p[3], .0105)], ON, .006),
                   ]
    t = tags("kimchi", ["kimchi dish", "side dish", "banchan", "pickled cabbage", "fermented vegetables", "food bowl"],
             {"Ceramic": M("porcelain", finish=["glazed"]), "Food": M("vegetable"), "Food_rib": M("vegetable"), "Food_frill": M("vegetable"), "Food_onion": M("vegetable"), "Food_chili": M("herb")}, "surface", scale=2, setting=["home", "kitchen"])
    return ("Mass: a thick turned celadon bowl. Food: four big folded cabbage leaves lying across each other, each a flat red chilli coated blade with a raised fold, a white midrib with two veins and a frilled green edge; two spring onions laid across the top and a few pepper flakes.", t,
            [L("Ceramic", bowl, .22), L("Food", heart+[x[0] for x in ls], .45), L("Food_rib", [x[1] for x in ls], .5), L("Food_frill", [x[2] for x in ls], .55), L("Food_onion", onions, .5), L("Food_chili", flakes, .5)])


@design(NA+"camp/fire_camp_ring")
def fire_ring():
    rn = random.Random(7); stones, ash = [], [cyl("ash_bed", [0, .025, 0], .43, .05, "#6d675f", round=.4), ball("ash_heap", [0, .04, 0], [.40, .08, .40], "#8a847b", blend=.04)]
    for i in range(10):
        a = math.radians(36*i+rn.uniform(-6, 6)); w = rn.uniform(.22, .28); h = rn.uniform(.15, .22)
        stones.append(chunk(f"stone{i}", (.46*math.sin(a), h*.40, .46*math.cos(a)), (w, h, rn.uniform(.18, .23)), rn.choice(["#8f8d84", "#7d7a70", "#9c968a", "#6f6c66"]), rn, cuts=7, rot=math.degrees(a)+rn.uniform(-12, 12)))
    logs, ends, char = [], [], []
    for i in range(5):
        a = math.radians(72*i+20); r = rn.uniform(.042, .052)
        p0 = V(.36*math.sin(a), r+.02, .36*math.cos(a)); p1 = V(-.05*math.sin(a)+.04*math.cos(a), .34+rn.uniform(-.03, .03), -.05*math.cos(a)-.04*math.sin(a)); d = (p1-p0)/np.linalg.norm(p1-p0)
        logs.append(rod(f"log{i}", p0, p0+d*.34, r, "#6b4a30", round=.15))
        char.append(rod(f"char{i}", p0+d*.33, p1, r*.93, "#2f2a26", round=.3))
        ends.append(rod(f"end{i}", p0-d*.008, p0+d*.02, r*.76, "#c29a66"))
    forked = [spl("stick", [(.53, .0, .05, .030), (.47, .24, .045, .027), (.40, .43, .03, .024)], "#8a5a34", 0), spl("tine", [(.41, .42, .03, .022), (.31, .47, .08, .015)], "#8a5a34", .008),
              spl("tine2", [(.41, .42, .03, .022), (.34, .56, -.02, .015)], "#8a5a34", .008), spl("spit", [(.44, .05, -.33, .019), (.40, .455, .03, .018), (.10, .56, .30, .014)], "#a77443", 0),
              rod("prop", (.47, .0, -.36), (.43, .07, -.32), .024, "#8a5a34")]
    t = tags("campfire", ["fire ring", "fire pit", "camp fire", "stone circle", "cooking fire"],
             {"Stone": M("stone"), "Wood": M("log"), "Wood_charred": M("charcoal"), "Wood_stick": M("wood"), "Ash": M("ash")}, "ground", sockets={"flame": {"for": "fire", "at": [0, .10, 0], "size": .36}}, setting=["camp", "forest"])
    return ("A ring of ten rough tilted stones round a bed of ash, five logs leaning together in a cone with charred tips and pale sawn ends, and a forked stick planted outside holding a spit. Unlit: a fire socket.", t,
            [L("Stone", stones, .9), L("Wood", logs+ends, .85), L("Wood_charred", char, .9), L("Wood_stick", forked, .75), L("Ash", ash, .95)])


@design(NA+"furniture/backrest_willow")
def backrest():
    W1, W2, CORD, HIDE, HD = "#b98d5a", "#8a5a34", "#7a3d27", "#c9a876", "#a8865a"
    y0, z0, y1, z1 = .06, .34, 1.17, -.13      # foot and head of the mat
    d = V(0, y1-y0, z1-z0); ln = float(np.linalg.norm(d)); d /= ln; nn = V(0, -d[2], d[1])
    at = lambda s, x=0, o=0: V(x, y0, z0)+d*s+nn*o
    half = lambda s: .42-.22*(s/ln)
    rods = []
    for i in range(22):
        s = .02+i*(ln-.04)/21; h = half(s)
        rods.append(rod(f"rod{i}", at(s, -h-.012), at(s, h+.012), .0215, W1 if i % 3 else "#a5743f", round=.5))
    for i, s in enumerate((-.0,)):
        pass
    foot = [rod(f"flat{i}", (-.43, .022, .385+i*.05), (.43, .022, .385+i*.05), .022, W1 if i % 2 else "#a5743f", round=.5) for i in range(4)]
    stitch = [sp(f"cord{i}", [R(at(.0, f*.42, .020)), R(at(ln/2, f*.31, .021)), R(at(ln, f*.20, .020))], .014, CORD) for i, f in enumerate((-.6, 0, .6))]
    edge = [sp("edge", [R(at(0, .432, .004)), R(at(ln*.5, .322, .006)), R(at(ln, .215, .004))], .026, CORD, mirror="x")]
    stitch.append(sp("cord_floor", [(0, .040, .37), (0, .040, .545)], .014, CORD) if False else sp("cord_floor", [(0, .040, .37), (0, .040, .545)], .014, CORD))
    pole = lambda n, a, b: rod(n, a, b, .030, W2, round=.3)
    apex = at(ln+.03, 0, -.065)
    def through(n, foot_p, extra):
        f = V(*foot_p); u = (apex-f)/np.linalg.norm(apex-f); return pole(n, f, apex+u*extra)
    poles = [through("front_r", (.40, .0, -.02), .22), through("front_l", (-.40, .0, -.02), .22), through("back", (0, .0, -.66), .20)]
    lash = [grp("lash", [cyl("turn", [0, 0, 0], .062, .022, CORD, round=.5)], at=R(apex), repeat=lin(1, 3, 1, 0, .03, 0))]
    # hide thrown over the top: a front flap with an uneven lower edge and a rounded fold
    T = aim(d, (0, 0, 1))
    def sheet(n, s, x, o, w, h, c, th=.034, **k): return box(n, R(at(s, x, o)), [w, h, th], c, rotate=T, **k)
    def lobe(n, s0, x, w, l, c, o=.038, ang=0): return box(n, R(at(s0, x, o)), [w, l, .030], c, rotate=aim(rot_in(ang), (0, 0, 1)), round=.9)
    def rot_in(a): a = math.radians(a); return d*math.cos(a)+V(1, 0, 0)*math.sin(a)
    flap = grp("front_flap", [sheet("sheet", ln-.11, 0, .037, .48, .32, HIDE, round=.35, th=.032),
                              *[dict(lobe(n, s0, x, w, l, HIDE, ang=a), blend=.035) for n, s0, x, w, l, a in (("tongue", ln-.34, -.03, .25, .34, 4), ("legr", ln-.30, .19, .09, .36, -20), ("legl", ln-.26, -.20, .085, .30, 26),
                                                                                                         ("neck", ln-.54, -.015, .09, .16, 0), ("shoulder_r", ln-.07, .25, .14, .09, -70), ("shoulder_l", ln-.09, -.25, .13, .08, 75))],
                              *[ball(f"bite{i}", R(at(s0, x, .037)), [r, r, r], HIDE, mode="sub") for i, (s0, x, r) in enumerate(((ln-.30, .125, .10), (ln-.30, -.165, .09), (ln-.17, .28, .085), (ln-.18, -.285, .085)))]])
    fold = [rod("fold", at(ln+.040, -.235, -.004), at(ln+.040, .235, -.004), .052, HIDE, round=.9), sheet("back_flap", ln-.09, .02, -.05, .42, .27, HD, round=.5)]
    ctr = ln-.19
    paint = [rod(f"disc{i}", at(ctr, 0, .040+.004*i), at(ctr, 0, .058+.004*i), r, c) for i, (r, c) in enumerate(((.105, "#a63a2b"), (.074, "#e2d6b8"), (.042, "#2b2b2b")))]
    paint += [sheet(f"point{i}", ctr+dy, dx, .057, .034, .085, "#2b2b2b", th=.008, round=.6) for i, (dx, dy) in enumerate(((0, .145), (0, -.145)))]
    paint += [sheet(f"wing{i}", ctr, dx, .057, .085, .034, "#2b2b2b", th=.008, round=.6) for i, dx in enumerate((.165, -.165))]
    t = tags("backrest", ["willow backrest", "back rest", "lazy back", "camp chair", "tipi furniture"],
             {"Wood": M("wood"), "Wood_frame": M("wood"), "Rope": M("sinew"), "Leather": M("rawhide"), "Leather_paint": M("rawhide", finish=["painted"])}, "ground", setting=["camp", "home"])
    return ("A tapering mat of willow rods strung on three cords with bound edges, its foot lying flat on the ground, leaning on a lashed tripod; a painted hide thrown over the top with an uneven lower edge.", t,
            [L("Wood", rods+foot, .65), L("Wood_frame", poles, .75), L("Rope", stitch+edge+lash, .85), L("Leather", [flap]+fold, .85), L("Leather_paint", paint, .8)])


@design(NA+"toys/doll_corn_husk")
def doll():
    H, H2, H3, TIE, HAIR, BK, BKD, RD = "#e0cc90", "#cdb473", "#efe0b0", "#8a5a34", "#5a3a22", "#b08347", "#7a5428", "#a63a2b"
    prof = [[0, -.101], [.108, -.100], [.112, -.088], [.096, -.045], [.074, .010], [.054, .055], [.040, .090], [0, .10]]
    skirt = [lathe("skirt", [0, .10, 0], prof, H),
             grp("folds", [ball("fold", [0, -.04, 0], [.014, .22, .030], H2, mode="sub", blend=.004)], at=[0, .085, 0], repeat=rad(13, .110), mode="sub"),
             grp("tears", [box("tear", [0, 0, 0], [.040, .050, .012], H2, mode="sub", rotate=[45, 0, 0])], at=[0, .0, 0], repeat=rad(11, .108), mode="sub")]
    apron = [grp("apron", [lathe("over", [0, .128, 0], [[0, -.056], [.085, -.055], [.070, -.018], [.050, .025], [.036, .055], [0, .060]], H3), box("front", [0, .12, .09], [.085, .2, .12], H3, mode="intersect", blend=.006)])]
    body = [ball("chest", [0, .228, 0], [.092, .10, .070], H, blend=.01), ball("head", [0, .325, .004], [.092, .100, .088], H3), spl("neck", [(0, .262, 0, .022), (0, .29, .002, .018)], H, .006),
            grp("head_creases", [spl("crease", [(.014, .372, .0, .006), (.030, .355, .030, .006), (.040, .310, .040, .006), (.022, .285, .030, .006)], H2, mode="sub")], mirror="x")]
    arms = [spl("arm_r", [(.030, .252, 0, .022), (.082, .222, .012, .019), (.105, .178, .050, .016)], H2, .006), spl("arm_l", [(-.030, .252, 0, .022), (-.082, .218, .008, .019), (-.092, .158, .030, .016)], H2, .006),
            ball("hand_l", [-.093, .150, .033], [.032, .034, .030], H3)]
    shawl = [grp("shawl", [sp("band", [(-.050, .262, .020), (0, .215, .050), (.040, .185, .046)], .014, H3), sp("band2", [(.050, .262, .020), (0, .215, .052), (-.040, .185, .046)], .013, H3)])]
    ties = [cyl("neck_tie", [0, .276, 0], .026, .016, TIE, round=.5), cyl("waist_tie", [0, .188, 0], .046, .018, RD, round=.5), cyl("wrist", [-.090, .166, .028], .020, .010, TIE, round=.5)]
    hair = [grp("cap", [ball("hair", [0, .334, -.006], [.102, .104, .098], HAIR), ball("face_open", [0, .316, .056], [.084, .100, .08], HAIR, mode="sub", blend=.004), box("parting", [0, .40, 0], [.005, .05, .2], HAIR, mode="sub")]),
            spl("braid", [(.046, .320, .000, .016), (.056, .285, .018, .014), (.052, .250, .036, .012), (.050, .222, .040, .009)], HAIR, mirror="x"), ball("braid_tie", [.052, .238, .039], [.026, .012, .026], RD, mirror="x")]
    bx, by, bz = .112, .150, .068
    basket = [grp("basket", [lathe("cup", [0, 0, 0], [[0, -.033], [.028, -.032], [.040, -.010], [.046, .030]], BK), lathe("cup_in", [0, 0, 0], [[0, -.010], [.028, -.004], [.038, .040]], BK, mode="sub"),
                             cyl("band", [0, -.012, 0], .1, .007, BKD, mode="seam", blend=.004), cyl("band2", [0, .008, 0], .1, .007, BKD, mode="seam", blend=.004),
                             cyl("rim", [0, .028, 0], .048, .010, BKD, round=.6), cyl("rim_in", [0, .028, 0], .037, .03, BKD, mode="sub"),
                             spl("handle", [(-.040, .030, 0, .007), (-.026, .066, 0, .007), (0, .078, 0, .007), (.026, .066, 0, .007), (.040, .030, 0, .007)], BKD)], at=[bx, by, bz])]
    corn = [ball(f"cob{i}", [bx+x, by+.012, bz+z], [.024, .048, .024], c, rotate=[rz, 0, rx]) for i, (x, z, rx, rz, c) in enumerate(((-.014, .006, 22, 0, "#d99a2b"), (.013, .008, -20, 10, "#a63a2b"), (.000, -.014, 6, -20, "#e3b23c")))]
    t = tags("doll", ["corn husk doll", "husk doll", "toy", "native american doll", "figurine"],
             {"Plant": M("leaf", condition=["dried"] if False else []), "Rope": M("sinew"), "Hair": M("straw"), "Wicker": M("wicker"), "Food": M("vegetable")}, "surface", scale=2, setting=["home"])
    t["layers"]["Plant"].pop("condition")
    return ("A faceless doll of folded husk: ragged pleated skirt and apron, tied waist and neck, crossed shawl, rolled husk arms, braided hair of dark husk and a little basket of corn on the arm.", t,
            [L("Plant", skirt+apron+body+arms+shawl, .8), L("Rope", ties, .85), L("Hair", hair, .75), L("Wicker", basket, .75), L("Food", corn, .6)])


@design(NA+"toys/lacrosse_stick")
def lacrosse():
    WD, WL, NET, LTH, BALL = "#9a6436", "#b98d5a", "#e2d6b8", "#7a4527", "#c9a876"
    # the hoop: shaft bends over to +x and comes back down; a gut wall closes it to the shaft
    hoop = [(0, .66), (0, .80), (.008, .92), (.050, 1.02), (.135, 1.075), (.225, 1.055), (.272, .975), (.262, .885)]
    wall = [(.262, .885), (.200, .825), (.110, .755), (.012, .665)]
    stick = [sp("shaft", [(0, .02, 0), (0, .35, 0), (0, .68, 0)], .024, WD), spl("crook", [(x, y, 0, .024 if i < 4 else .020) for i, (x, y) in enumerate(hoop[0:])], WD, .004),
             ball("knob", [0, .030, 0], [.066, .060, .058], WD, blend=.008), cyl("collar", [0, .655, 0], .030, .028, WL, round=.4)]
    poly = hoop[1:]+wall[1:]
    def chords(ang, gap):
        d = V(math.cos(ang), math.sin(ang)); n = V(-d[1], d[0]); out = []
        lo = min(n@V(*p) for p in poly); hi = max(n@V(*p) for p in poly); k = lo+gap*.7
        while k < hi-gap*.3:
            ts = []
            for i, a in enumerate(poly):
                b = poly[(i+1) % len(poly)]; sa, sb = n@V(*a)-k, n@V(*b)-k
                if (sa < 0) != (sb < 0): q = V(*a)+(V(*b)-V(*a))*(sa/(sa-sb)); ts.append(float(d@q))
            ts.sort()
            if len(ts) >= 2: out.append((n*k+d*ts[0], n*k+d*ts[-1]))
            k += gap
        return out
    net = [rod(f"net{j}_{i}", (a[0], a[1], z), (b[0], b[1], z), .0085, NET, round=.5) for j, (ang, z) in enumerate(((math.radians(42), .006), (math.radians(-48), -.006))) for i, (a, b) in enumerate(chords(ang, .056))]
    gut = [sp("wall", [(x, y, 0) for x, y in wall], .013, NET), sp("wall2", [(x-.016, y+.016, 0) for x, y in wall[:-1]]+[(0, .69, 0)], .011, NET)]
    grip = [grp("wraps", [cyl("wrap", [0, 0, 0], .032, .026, LTH, round=.5)], at=[0, .15, 0], repeat=lin(1, 7, 1, 0, .030, 0)), sp("tail", [(.020, .060, .022), (.050, .036, .035), (.060, .012, .040)], .010, LTH),
            grp("top_wrap", [cyl("wrap", [0, 0, 0], .031, .020, LTH, round=.5)], at=[0, .60, 0], repeat=lin(1, 3, 1, 0, .024, 0))]
    bc = (.128, .885, .040)
    ball_ = [ball("ball", list(bc), [.090, .090, .090], BALL), cyl("seam1", list(bc), .06, .006, LTH, axis="x", mode="seam", blend=.005), cyl("seam2", list(bc), .06, .006, LTH, mode="seam", blend=.005)]
    t = tags("lacrosse_stick", ["lacrosse", "stickball stick", "ball game", "racket", "sports equipment"],
             {"Wood": M("wood", finish=["polished"]), "Sinew": M("sinew"), "Leather": M("leather"), "Leather_ball": M("rawhide")}, "held", setting=["village"])
    return ("A hickory stick whose top is bent over into a hoop, closed to the shaft by a twisted gut wall, a diagonal gut net inside, leather wraps at the grip and a stitched hide ball resting in the net.", t,
            [L("Wood", stick, .45), L("Sinew", net+gut, .8), L("Leather", grip, .75), L("Leather_ball", ball_, .7)])


@design(NA+"monuments/trail_marker_cairn")
def cairn():
    rn = random.Random(11); C = ["#a09c90", "#b0a48c", "#77746b", "#a89878", "#8a8780"]
    def flat(n, at, w, h, d, c, rot, tilt):
        kids = [box("core", [0, 0, 0], [w, h, d], c, round=.75)]
        for i, (sx, sz) in enumerate(((1, .3), (-1, -.2), (.2, 1), (-.3, -1), (.8, -.8))):
            v = V(sx+rn.uniform(-.3, .3), rn.uniform(-.25, .25), sz+rn.uniform(-.3, .3)); v /= np.linalg.norm(v)
            dist = float(np.linalg.norm(V(w/2*v[0], h/2*v[1], d/2*v[2])))*rn.uniform(.86, .96)
            kids.append(box(f"cut{i}", R(v*(dist+.2)), [1.2, 1.2, .4], c, mode="sub", rotate=frame(v, (0, 1, 0)), blend=.012))
        kids.append(box("top", [0, h*.5+.2-h*.05, 0], [2, .4, 2], c, mode="sub", rotate=[rn.uniform(-4, 4), 0, rn.uniform(-4, 4)], blend=.012))
        return grp(n, kids, at=R(at), rotate=[0, rot, tilt])
    rows = [(.66, .20, .54, 0, 0, 3), (.46, .15, .42, .05, -.01, -5), (.54, .12, .40, -.05, .01, 4), (.34, .19, .32, .03, 0, -3), (.42, .10, .30, -.04, -.01, 5), (.26, .13, .22, .025, .005, -6), (.16, .17, .15, -.01, 0, 4)]
    st, y = [], 0
    for i, (w, h, d, x, z, tl) in enumerate(rows):
        st.append(flat(f"stone{i}", (x, y+h*.47-.006, z), w, h, d, C[i % 5], rn.uniform(-40, 40), tl)); y += h*.90
    for i, (x, z, w, h) in enumerate(((.35, .18, .22, .12), (-.34, .10, .20, .14), (.10, -.29, .26, .11), (-.20, .27, .15, .08))):
        st.append(flat(f"base{i}", (x*.95, h*.42, z*.95), w, h, w*.8, C[(i+2) % 5], rn.uniform(-60, 60), 0))
    lich = []
    t = tags("cairn", ["stone cairn", "trail marker", "rock stack", "stacked stones", "waymarker"], {"Stone": M("stone", condition=["mossy"] if False else [])}, "ground", setting=["mountain", "road"])
    t["layers"]["Stone"].pop("condition")
    return ("Seven rough flat stones balanced on each other, each smaller and turned, with four wedge stones round the foot.", t, [L("Stone", st, .92)])


@design(NA+"monuments/petroglyph_rock")
def petroglyph():
    RK, PK, RD = "#7a4f38", "#dcc4a0", "#6a4330"
    a = 9; u = V(0, math.cos(math.radians(a)), -math.sin(math.radians(a))); nn = V(0, math.sin(math.radians(a)), math.cos(math.radians(a)))
    org = V(0, .68, .28)
    core = [box("core", [0, .60, -.02], [1.60, 1.34, .84], RK, round=.55), ball("shoulder", [.42, .42, -.05], [.95, .9, .8], RK, blend=.12), ball("crest", [-.22, 1.05, -.08], [.85, .62, .6], RK, blend=.12)]
    cut = lambda n, at, size, rot: box(n, at, size, RD, mode="sub", rotate=rot)
    cuts = [box("face", R(org+nn*.5), [3, 3, 1.0], RK, mode="sub", rotate=[-a, 0, 0]),
            cut("top_r", [.62, 1.43, 0], [1.2, .5, 2], [0, 8, -27]), cut("top_l", [-.78, 1.33, 0], [1.1, .5, 2], [6, -6, 36]), cut("top", [.0, 1.63, -.1], [2, .4, 2], [-9, 0, 4]),
            cut("side_r", [1.01, .5, 0], [.4, 2, 2], [0, 18, 9]), cut("side_l", [-.99, .55, 0], [.4, 2, 2], [0, -16, -7]), cut("back", [0, .7, -.66], [3, 3, .5], [12, 9, 0]),
            cut("back_r", [.62, .8, -.62], [1.0, 3, .5], [0, -38, 6]), cut("back_l", [-.66, .7, -.60], [1.0, 3, .5], [0, 35, -4]), cut("back_top", [.1, 1.36, -.50], [2, .5, .5], [42, 8, -12]), cut("back_low", [-.2, .2, -.66], [1.2, .8, .4], [-22, -14, 20]), cut("back_mid", [.3, .7, -.66], [.7, 2, .4], [6, -18, 34]), cut("bottom", [0, -.25, 0], [4, .5, 4], [0, 0, 0]),
            cut("chip", [.77, .08, .34], [.3, .3, .3], [35, 30, 20]), cut("chip2", [-.72, 1.02, .24], [.24, .3, .3], [20, -30, 45])]
    # carvings, drawn in the face's own plane
    def ln(n, pts, r=.019): return spl(n, [(x, y, 0, r) for x, y in pts], PK)
    spiral = [(-.42+(.015+.135*i/34)*math.cos(i*.55), .20+(.015+.135*i/34)*math.sin(i*.55)) for i in range(35)]
    g = [spl("spiral", [(x, y, 0, .017) for x, y in spiral[::2]], PK)]
    def sheep(n, cx, cy, s, face=1):
        P = lambda x, y: (cx+face*x*s, cy+y*s)
        k = [box("body", [*P(0, 0), 0], [.26*s, .11*s, .05], PK, round=.8), ln("neck", [P(.10, .02), P(.16, .10)], .030*s), ln("head", [P(.16, .10), P(.22, .085)], .028*s),
             ln("horn", [P(.17, .12), P(.12, .19), P(.05, .18), P(.04, .12)], .017*s), ln("horn2", [P(.19, .12), P(.21, .18), P(.17, .22)], .014*s), ln("tail", [P(-.12, .03), P(-.17, .08)], .016*s)]
        k += [ln(f"leg{i}", [P(x, -.03), P(x+dx, -.14)], .017*s) for i, (x, dx) in enumerate(((-.09, -.02), (-.04, .0), (.05, .0), (.10, .025)))]
        return grp(n, k)
    g += [sheep("sheep1", .10, .24, 1.05), sheep("sheep2", .34, -.06, .80), sheep("sheep3", -.06, -.07, .60)]
    def hand(n, cx, cy, tilt):
        k = [box("palm", [0, 0, 0], [.095, .10, .05], PK, round=.7)]
        for i, (x, l, ang) in enumerate(((-.036, .075, 9), (-.012, .095, 3), (.013, .092, -3), (.037, .070, -10))):
            k.append(ln(f"f{i}", [(x, .035), (x-math.sin(math.radians(ang))*l, .035+l*math.cos(math.radians(ang)))], .0125))
        k.append(ln("thumb", [(.035, -.01), (.093, .035)], .0140))
        return grp(n, k, at=[cx, cy, 0], rotate=[0, 0, tilt])
    g += [hand("hand1", -.45, -.23, 8), hand("hand2", -.22, -.27, -12),
          ln("zigzag", [(.02, -.29), (.10, -.23), (.17, -.30), (.25, -.23), (.32, -.30), (.40, -.24)], .016),
          grp("sun", [cyl("o", [0, 0, 0], .085, .05, PK, axis="z"), cyl("i", [0, 0, 0], .055, .2, PK, axis="z", mode="sub"), cyl("dot", [0, 0, 0], .022, .05, PK, axis="z"),
                      grp("rays", [box("ray", [0, 0, 0], [.022, .055, .05], PK)], repeat=rad(8, .12, "z"))], at=[.47, .30, 0])]
    carve = grp("carvings", [grp("glyphs", g), box("depth", [0, 0, 0], [3, 3, .040], PK, mode="intersect")], at=R(org), rotate=[-a, 0, 0], mode="sub")
    rn = random.Random(3)
    rubble = [chunk(f"rubble{i}", p, s, "#6e4734", rn, cuts=6, rot=rn.uniform(-50, 50)) for i, (p, s) in enumerate((((.70, .08, .37), (.28, .18, .24)), ((-.68, .06, .33), (.22, .15, .2)), ((-.46, .04, .42), (.13, .09, .12))))]
    t = tags("boulder", ["petroglyph", "rock carving", "rock art", "carved rock", "ancient drawings", "stone"], {"Stone": M("sandstone", finish=["carved"])}, "ground", setting=["mountain", "ruins"])
    return ("A boulder of dark desert-varnished sandstone split to one flat leaning face; pecked into it, showing the pale stone: a spiral, three bighorn sheep, two hands, a rayed sun and a zigzag. Rubble at the foot.", t,
            [L("Stone", [grp("boulder", core+cuts+[carve])]+rubble, .93)])


# ======================================================== Part 2
CED, CEDL, CEDD, CEDP = "#8a4e2e", "#b4764a", "#5a2f1c", "#c9a06a"
def layers_paint(): return {"Wood": M("cedar", finish=["carved"]), "Wood_painted": M("cedar", finish=["painted", "carved"])}


@design(FN+"furniture/chest_carved_chief")
def chief_seat():
    u = .016
    wood = [box("plinth", [0, .045, .02], [1.50, .09, .74], CEDD, round=.12), box("base", [0, .265, 0], [1.38, .36, .66], CED, round=.06),
            box("seat", [0, .465, .03], [1.34, .055, .66], CEDL, round=.25)]
    back = grp("back", [box("board", [0, .99, -.29], [1.34, 1.06, .09], CEDL, round=.04),
                        cyl("crest", [0, .98, -.29], .66, .09, CEDL, axis="z"), box("crest_clip", [0, 1.45, -.29], [1.0, .5, .2], CEDL, mode="intersect") if False else box("keep", [0, 1.06, -.29], [1.34, 1.4, .09], CEDL, mode="intersect"),
                        box("step", [.60, 1.66, -.29], [.34, .36, .3], CEDL, mode="sub", round=.35, mirror="x")])
    cap = [spl("top_rail", [(-.66, 1.49, -.29, .045), (-.44, 1.50, -.29, .045), (-.32, 1.60, -.29, .048), (0, 1.66, -.29, .050), (.32, 1.60, -.29, .048), (.44, 1.50, -.29, .045), (.66, 1.49, -.29, .045)], CEDD)]
    side = grp("side", [box("slab", [.715, .55, .01], [.09, .94, .70], CED, round=.08), cyl("scoop", [.715, 1.20, .28], .34, .3, CED, axis="x", mode="sub"),
                        box("arm", [.715, .80, .10], [.12, .055, .34], CEDD, round=.5) if False else spl("arm_cap", [(.715, 1.01, -.30, .048), (.715, .93, -.14, .048), (.715, .865, .04, .048), (.715, .93, .26, .046), (.715, .975, .335, .044)], CEDD)], mirror="x")
    # the crest: a great face in real relief
    zf = -.245
    def P(n, kids, z=zf, **k): return grp(n, kids, at=[0, 0, z], **k)
    crest = [P("boss", [ovoid("face_field", [0, 1.14, 0], 1.00, .88, CEDP, depth=.04)]),
             P("brows", [spl("brow", [(.045, 1.385, .030, .022), (.14, 1.485, .034, .048), (.30, 1.50, .034, .052), (.44, 1.425, .030, .034), (.47, 1.34, .022, .016)], BLACK, mirror="x")]),
             P("eyes", [eye_unit("eye_r", .245, 1.265, .40, .34, .030), eye_unit("eye_l", -.245, 1.265, .40, .34, .030)], z=zf+.012),
             P("nose", [spl("bridge", [(0, 1.36, .025, .028), (0, 1.22, .045, .040), (0, 1.10, .065, .056)], CEDL, .02), ball("wing", [.064, 1.085, .045], [.10, .085, .10], CEDL, blend=.02, mirror="x"),
                        ball("nostril", [.066, 1.070, .094], [.052, .040, .04], BLACK, mirror="x")]),
             P("mouth", [ovoid("line", [0, .885, 0], .62, .27, BLACK, depth=.10), ovoid("lips", [0, .885, 0], .56, .22, RED, depth=.14), ovoid("open", [0, .885, 0], .45, .115, BLACK, depth=.155),
                         box("teeth", [0, .920, .055], [.39, .040, .05], CREAM, round=.3), box("teeth_low", [0, .850, .055], [.34, .034, .05], CREAM, round=.3),
                         box("gaps", [0, .885, .082], [.010, .12, .03], BLACK, repeat=lin(5, 1, 1, .066, 0, 0))]),
             P("cheeks", [uform("u_r", .40, 1.00, .13, .24, u, RED, k=2.2), uform("u_l", -.40, 1.00, .13, .24, u, RED, k=2.2)]),
             P("forehead", [uform("u_mid", 0, 1.545, .15, .15, u, RED, k=2), uform("u_r", .185, 1.565, .10, .10, u, GREEN, k=1.6), uform("u_l", -.185, 1.565, .10, .10, u, GREEN, k=1.6)]),
             P("wings", [uform("w0", .555, 1.33, .17, .17, u, BLACK, ang=-90, k=2), uform("w1", .555, 1.14, .17, .17, u, RED, ang=-90, k=2), uform("w2", .555, .95, .17, .17, u, BLACK, ang=-90, k=2)], mirror="x"),
             P("claws", [oring("hand", .515, .66, .24, .22, .17, .15, BLACK, u), ovoid("palm", [.515, .66, 0], .10, .09, GREEN, depth=.06),
                         *[uform(f"finger{i}", .515+dx, .555, .065, .13, u, RED, k=2) for i, dx in enumerate((-.072, 0, .072))]], mirror="x"),
             P("chin", [oring("small", 0, .63, .46, .24, .38, .165, BLACK, u), eye_("e_r", .085, .640, .058, .040, u), eye_("e_l", -.085, .640, .058, .040, u)])]
    base_paint = [grp("front", [frame_(1.28, .28, .026, .010), eye_unit("e_r", .42, 0, .30, .21, .016), eye_unit("e_l", -.42, 0, .30, .21, .016),
                                mouth("m", 0, -.015, .40, .15, .014, teeth=6), uform("a", .215, .02, .065, .15, .012, GREEN), uform("b", -.215, .02, .065, .15, .012, GREEN)], at=[0, .265, .33])]
    flank = [oring("joint", 0, .52, .40, .36, .31, .27, BLACK, u), ovoid("field", [0, .52, 0], .25, .21, GREEN, depth=.035), eye_("eye", 0, .515, .095, .058, u),
             uform("low", -.09, .23, .17, .22, u, RED, k=2), uform("low2", .12, .23, .17, .22, u, BLACK, k=2)]
    sides = [grp("flank_r", flank, at=[.762, 0, .02], rotate=[0, 90, 0]), grp("flank_l", flank, at=[-.762, 0, .02], rotate=[0, -90, 0])]
    rear = grp("rear", [oring("o", 0, 1.14, .60, .50, .47, .38, BLACK, u), ovoid("f", [0, 1.11, 0], .40, .30, GREEN, depth=.035), eye_("eye", 0, 1.11, .15, .09, u),
                        uform("top", 0, 1.50, .20, .16, u, RED, k=2), uform("r", .46, 1.20, .17, .40, u, RED, k=2), uform("l", -.46, 1.20, .17, .40, u, RED, k=2),
                        uform("b1", -.22, .73, .18, .22, u, BLACK, k=2), uform("b2", 0, .73, .18, .22, u, RED, k=2), uform("b3", .22, .73, .18, .22, u, BLACK, k=2)], at=[0, 0, -.338], rotate=[0, 180, 0])
    copper = [cyl("boss", [.715, .975, .378], .038, .03, "#b0683e", axis="z", round=.3, mirror="x")]
    lay = layers_paint(); lay["Metal"] = M("copper")
    return ("A chief's bentwood settle: a stepped base, plank seat, scooped side boards with rounded arm rails and a tall back with a rising top rail. The back carries a great crest face in deep relief: heavy brows, great eyes, a modelled nose, toothed mouth, wing U forms, clawed hands and a small face below; painted joint ovoids on the sides and a face on the base.",
            tags("throne", ["chief's seat", "bentwood settle", "carved chair", "bench", "chief chair", "seat of honour"], lay, "ground", setting=["village", "home"]),
            [L("Wood", wood+[back]+cap+[side], .55), L("Wood_painted", crest+base_paint+sides+[rear], .5), L("Metal", copper, .3, 1)])


@design(FN+"kitchen/bowl_feast_large")
def feast_bowl():
    W, WL, WD, IN = "#8c5230", "#b4764a", "#5a2f1c", "#a96a40"
    hull = [ball("belly", [-.03, .40, 0], [1.42, .56, .66], W), ball("chest", [.33, .41, 0], [.62, .55, .62], W, blend=.12), ball("haunch", [-.45, .39, 0], [.55, .52, .66], W, blend=.12)]
    trough = grp("trough", hull+[box("rim_cut", [0, .80, 0], [3, .52, 3], W, mode="sub"), ball("hollow", [-.06, .55, 0], [1.02, .52, .46], IN, mode="sub", blend=.02)])
    rim = [spl("rim", [(.52, .535, 0, .040), (.36, .540, .24, .040), (0, .542, .29, .040), (-.40, .540, .27, .040), (-.66, .535, .12, .040), (-.70, .535, 0, .040)], WL, mirror="z")]
    # the wolf's head
    head = [spl("neck", [(.48, .36, 0, .20), (.68, .48, 0, .17)], W, .09), ball("skull", [.77, .58, 0], [.40, .34, .37], W, blend=.06),
            spl("snout", [(.82, .545, 0, .125), (.99, .50, 0, .092), (1.13, .485, 0, .074)], W, .05), spl("jaw", [(.74, .42, 0, .11), (.94, .37, 0, .070), (1.07, .355, 0, .050)], W, .035),
            box("gape", [1.05, .418, 0], [.50, .050, .5], WD, mode="sub", rotate=[0, 0, 3], round=.6),
            spl("brow", [(.80, .715, .075, .030), (.90, .672, .135, .034), (.945, .615, .140, .022)], W, .025, mirror="z"),
            ball("socket", [.905, .622, .165], [.13, .085, .09], WD, mode="sub", blend=.012, mirror="z"),
            ball("jowl", [.72, .47, .13], [.22, .22, .15], W, blend=.04, mirror="z")]
    ear = grp("ear", [prism("shell", [(-.11, 0), (.11, 0), (.025, .24), (-.035, .24)], .075, W), prism("bowl", [(-.045, .035), (.045, .035), (.008, .17), (-.018, .17)], .06, WD, mode="sub") if False else
                      grp("cup", [prism("c", [(-.062, .035), (.062, .035), (.010, .185), (-.022, .185)], .06, WD)], at=[0, 0, .04], mode="sub")], at=[.70, .70, .125], rotate=[-10, 74, 14], mirror="z")
    eyes = [grp("eye", [ball("white", [0, 0, 0], [.092, .056, .040], CREAM), ball("iris", [.008, 0, .016], [.040, .042, .026], BLACK)], at=[.905, .622, .135], rotate=[0, 14, -12], mirror="z"),
            spl("brow_paint", [(.775, .722, .100, .018), (.87, .692, .150, .022), (.955, .628, .148, .015)], BLACK, mirror="z"),
            spl("lip", [(.80, .455, .165, .017), (.93, .452, .112, .017), (1.08, .458, .078, .016), (1.19, .462, .024, .016)], RED, mirror="z"),
            spl("lip_low", [(.80, .395, .150, .015), (.95, .388, .085, .015), (1.10, .374, .042, .014)], RED, mirror="z"),
            ball("nose", [1.195, .520, 0], [.085, .075, .11], BLACK), ball("nostril_ring", [1.19, .520, .048], [.040, .040, .030], RED, mirror="z"),
            spl("cheek", [(.82, .545, .178, .012), (.73, .53, .195, .019), (.70, .46, .198, .017), (.76, .41, .166, .010)], GREEN, mirror="z")]
    teeth = [grp("teeth", [box("tooth", [0, 0, 0], [.028, .050, .030], CREAM, bevel=.5)], at=[.985, .422, .072], repeat=lin(4, 1, 1, .048, 0, 0), mirror="z"),
             spl("fang", [(1.135, .458, .040, .020), (1.140, .400, .045, .010)], CREAM, mirror="z")]
    paws = []
    for n, x in (("fore", .42), ("hind", -.48)):
        paws.append(grp(n, [ball("thigh", [x, .27, .245], [.30, .34, .20], W), spl("leg", [(x, .25, .27, .085), (x+.04, .11, .29, .070)], W, .04), box("paw", [x+.10, .055, .29], [.26, .11, .17], W, round=.55, blend=.03),
                            box("toes", [x+.23, .06, .29], [.10, .09, .016], WD, mode="sub", repeat=lin(1, 1, 3, 0, 0, .048))], mirror="z"))
    tail = [spl("tail", [(-.66, .45, 0, .095), (-.86, .50, 0, .085), (-.98, .40, 0, .075), (-.96, .25, 0, .060), (-.84, .21, 0, .040)], W, .05),
            grp("tail_lines", [spl("groove", [(-.70, .49, .09, .012), (-.88, .49, .082, .012), (-.95, .38, .074, .012), (-.91, .27, .055, .010)], WD, mode="sub")], mirror="z")]
    body = grp("wolf", [trough]+rim+head+paws+tail+[ear])
    # formline on the flanks: shoulder and haunch joints, ribs as U forms
    def joint(n, x, y, z, ang, s): return grp(n, [oring("o", 0, 0, .25*s, .21*s, .19*s, .15*s, BLACK, .013), ovoid("f", [0, -.008, 0], .15*s, .11*s, GREEN, depth=.028),
                                                 eye_("e", 0, -.01, .058*s, .036*s, .012)], at=[x, y, z], rotate=[0, ang, 0])
    ink = []
    for sgn in (1, -1):
        yaw = 0 if sgn > 0 else 180
        ink += [joint(f"shoulder{sgn}", .38, .36, sgn*.318, yaw+sgn*6, 1), joint(f"hip{sgn}", -.46, .37, sgn*.336, yaw-sgn*7, 1.05)]
        ink += [grp(f"ribs{sgn}", [uform("a", sgn*-.155, .00, .13, .19, .012, RED, k=1.6), uform("b", sgn*.015, .00, .13, .19, .012, BLACK, k=1.6), uform("c", sgn*.185, .00, .13, .19, .012, RED, k=1.6)], at=[0, .36, sgn*.318], rotate=[0, yaw, 0])]
        ink += [spl(f"line{sgn}", [(.52, .475, sgn*.285, .017), (.2, .485, sgn*.33, .020), (-.2, .488, sgn*.33, .020), (-.62, .478, sgn*.235, .016)], BLACK)]
    def ladle(n, a, c, yaw, tip):
        a, c = V(*a), V(*c); d = (c-a)/np.linalg.norm(c-a)
        return [spl(f"{n}_handle", [(*R(a), .030), (*R((a+c)/2+V(0, .022, 0)), .026), (*R(c-d*.09), .036)], WL),
                grp(f"{n}_cup", [ball("o", [0, 0, 0], [.30, .16, .23], WL), ball("i", [0, .050, 0], [.24, .15, .175], IN, mode="sub"), box("lid", [0, .11, 0], [.4, .14, .3], IN, mode="sub")], at=R(c), rotate=[tip, yaw, 0]),
                ball(f"{n}_knob", R(a), [.085, .085, .085], WL)]
    lad = ladle("ladle1", (.10, .600, -.34), (-.22, .625, .33), 62, 24)+ladle("ladle2", (-.50, .600, .30), (-.40, .625, -.34), -82, -18)
    lay = layers_paint(); lay["Wood_ladles"] = M("cedar", finish=["carved"]); lay["Ivory"] = M("bone")
    return ("A great feast trough carved as a wolf: a deep hollowed belly with a rounded rim, head with pricked ears, socketed eyes, long jaws with teeth, four crouched legs with paws, a curled tail; shoulder and hip joint ovoids, rib U forms and a form line painted on the flanks. Two long ladles rest in it.",
            tags("trough", ["feast dish", "wolf bowl", "serving trough", "feast bowl", "potlatch dish", "carved wolf"], lay, "ground", depicts="wolf", setting=["village", "home"]),
            [L("Wood", [body], .5), L("Wood_painted", ink+eyes, .45), L("Ivory", teeth, .4), L("Wood_ladles", lad, .45)])


@design(FN+"kitchen/box_cooking_stones")
def cooking_box():
    rn = random.Random(5); IN = "#3f281a"
    walls = [grp("box", [box("walls", [0, .225, 0], [.52, .39, .46], CEDL, round=.09), box("hollow", [0, .29, 0], [.41, .40, .35], IN, mode="sub", round=.06)]),
             box("foot", [0, .025, 0], [.56, .05, .50], CEDD, round=.15),
             box("rim_line", [0, .385, 0], [.6, .010, .6], CEDD, mode="seam", blend=.008)]
    pegs = [grp("pegs", [cyl("peg", [0, 0, 0], .012, .016, CEDD, axis="z", round=.3)], at=[.232, .22, .228], repeat=lin(1, 5, 1, 0, .070, 0))]
    u = .006
    front = [grp("front", [eye_unit("er", .105, .045, .19, .17, u), eye_unit("el", -.105, .045, .19, .17, u), mouth("m", 0, -.085, .27, .09, u, teeth=5),
                           uform("top", 0, .135, .10, .055, u, RED, k=1.4), uform("cr", .185, -.085, .05, .10, u), uform("cl", -.185, -.085, .05, .10, u)], at=[0, .21, .230])]
    side = [eye_unit("e", 0, .03, .25, .21, u, field=CREAM), uform("a", -.09, -.11, .11, .09, u, RED), uform("b", .09, -.11, .11, .09, u, RED)]
    sides = [grp("sr", side, at=[.260, .21, 0], rotate=[0, 90, 0]), grp("sl", side, at=[-.260, .21, 0], rotate=[0, -90, 0])]
    ST = ["#5f635f", "#4c4a46", "#6f6a62", "#55524d"]
    st = [chunk("bed", (0, .17, 0), (.34, .11, .29), ST[1], rn, cuts=5)]
    for i, (x, y, z, s) in enumerate(((-.11, .345, .075, .17), (.11, .34, .07, .16), (.02, .40, -.065, .18), (-.11, .33, -.08, .15), (.12, .37, -.07, .14), (.00, .31, .03, .18))):
        st.append(chunk(f"s{i}", (x, y, z), (s, s*.75, s*.85), ST[i % 4], rn, cuts=7, rot=rn.uniform(-60, 60)))
    st += [chunk("out1", (.34, .055, .24), (.17, .12, .14), ST[0], rn, cuts=7, rot=20), chunk("out2", (.28, .045, .33), (.12, .09, .11), ST[2], rn, cuts=6, rot=-35)]
    # split-stick tongs gripping a stone at the rim
    tongs = [spl("tong_a", [(.035, .315, .035, .017), (-.12, .42, .13, .019), (-.30, .53, .22, .020), (-.43, .60, .27, .023)], "#b98d5a"),
             spl("tong_b", [(.050, .310, -.065, .017), (-.11, .42, .03, .018), (-.29, .52, .20, .019), (-.43, .60, .27, .023)], "#b98d5a")]
    wrap = [rod("wrap", (-.335, .548, .234), (-.385, .575, .253), .036, "#cdb06a", round=.3)]
    lay = layers_paint(); lay.update({"Stone": M("basalt"), "Wood_tongs": M("wood"), "Rope": M("rope")})
    return ("A bentwood cooking box, kerfed round corners and a pegged seam, painted with a face; rough dark cooking stones heaped inside, two lying outside, and split-stick tongs resting on a stone over the rim. Steam socket, no water.",
            tags("box", ["cooking box", "bentwood box", "boiling box", "cooking stones", "hot stones", "cooking pot"], lay, "ground", sockets={"steam": {"for": "steam", "at": [0, .39, 0], "size": .32}}, setting=["village", "kitchen"]),
            [L("Wood", walls+pegs, .55), L("Wood_painted", front+sides, .5), L("Stone", st, .85), L("Wood_tongs", tongs, .7), L("Rope", wrap, .85)])


@design(FN+"food/salmon_smoked_bundle")
def salmon():
    FL, FL2, SK, SKD, BELLY, BARK = "#d0643a", "#a8421f", "#5b6468", "#3b4348", "#e8a878", "#b08347"
    flesh, skin = [], []
    def fillet(i, y, z, yaw, x=0):
        outline = [(-.19, 0, 0, .017), (-.12, 0, 0, .034), (.02, 0, 0, .058), (.13, 0, .004, .056), (.19, 0, .006, .036)]
        def shape(n, grow, c, t, dy): return grp(n, [spl("outline", [(a, b, d, e+grow) for a, b, d, e in outline], c, .008), box("slab", [0, 0, 0], [.6, t, .3], c, mode="intersect", blend=.008)], at=[0, dy, 0])
        f = [shape("meat", 0, FL, .036, .008)]
        f += [grp(f"score{j}", [box("a", [0, .030, .024], [.008, .022, .075], FL2, rotate=[0, 38, 0], mode="sub"), box("b", [0, .030, -.024], [.008, .022, .075], FL2, rotate=[0, -38, 0], mode="sub")], at=[-.09+.052*j, 0, 0], mode="sub") if False else
              box(f"score{j}", [-.085+.052*j, .030, 0], [.010, .020, .2], FL2, mode="sub", rotate=[0, 30, 0]) for j in range(5)]
        k = [shape("hide", .007, SK, .022, -.012), prism("fin", [(-.185, -.012), (-.275, -.062), (-.250, .0), (-.275, .062), (-.185, .012)], .02, SKD) if False else
             grp("tailfin", [spl("up", [(-.178, -.008, .0, .018), (-.225, -.008, .030, .020), (-.272, -.008, .062, .010)], SKD), spl("dn", [(-.178, -.008, .0, .018), (-.225, -.008, -.030, .020), (-.272, -.008, -.062, .010)], SKD)])]
        flesh.append(grp(f"fillet{i}", [grp("meat", f)], at=[x, y, z], rotate=[0, yaw, 0])); skin.append(grp(f"skin{i}", k, at=[x, y, z], rotate=[0, yaw, 0]))
    for i, (y, a) in enumerate(((.026, -25), (.040, 25), (.064, -9), (.090, 10))):
        fillet(i, y, -.20*math.sin(math.radians(a)), a, -.20+.20*math.cos(math.radians(a)))
    cord = []
    for i, (x, w, top) in enumerate(((-.150, .048, .112), (-.098, .082, .112))):
        pts = [(x, .016, -w, .012), (x, .080, -w*.85, .012), (x, top, -w*.35, .012), (x, top, w*.35, .012), (x, .080, w*.85, .012), (x, .016, w, .012), (x, .012, 0, .012), (x, .016, -w, .012)]
        cord += [spl(f"cord{i}", pts, BARK), spl(f"cord{i}b", [(a+.018, b, c, d) for a, b, c, d in pts], BARK)]
    cord += [ball("knot", [-.14, .118, 0], [.046, .034, .046], BARK), spl("loop", [(-.14, .12, 0, .010), (-.17, .155, .045, .009), (-.20, .135, .06, .009), (-.15, .115, .01, .009)], BARK),
             spl("loop2", [(-.14, .12, 0, .010), (-.165, .150, -.050, .009), (-.195, .128, -.065, .009), (-.15, .113, -.012, .009)], BARK)]
    t = tags("salmon", ["smoked salmon", "dried fish", "smoked fish", "fish bundle", "fish fillets", "salmon"], {"Food": M("fish_flesh"), "Food_skin": M("fish_flesh"), "Rope": M("rope")}, "surface", setting=["kitchen", "market"])
    return ("Four split salmon sides stacked and fanned a little: deep orange flesh with slanting score cuts on a silver-dark skin, the tails kept, tied twice round with flat cedar-bark cord and knotted.", t,
            [L("Food", flesh, .45), L("Food_skin", skin, .4), L("Rope", cord, .85)])


@design(FN+"food/berries_basket")
def berries():
    A, B, D = "#b07f4b", "#8a5a34", "#5c3a20"
    prof = [[0, -.066], [.085, -.065], [.093, -.055], [.107, -.020], [.120, .025], [.128, .064]]
    bask = [lathe("body", [0, .068, 0], prof, A), lathe("inside", [0, .068, 0], [[0, -.040], [.085, -.035], [.103, .010], [.118, .08]], D, mode="sub"), grp("staves", [spl("stave", [(0, .006, -.001, .010), (.0, .050, .019, .010), (0, .122, .033, .010)], B)], at=[0, 0, 0], repeat=rad(16, .094)),
            grp("band", [lathe("o", [0, .040, 0], [[.107, -.010], [.117, .010]], D), cyl("i", [0, .040, 0], .100, .05, D, mode="sub")]),
            grp("band2", [lathe("o", [0, .090, 0], [[.125, -.010], [.133, .010]], D), cyl("i", [0, .090, 0], .110, .05, D, mode="sub")])]
    rim = [grp("rimk", [ball("knot", [0, 0, 0], [.032, .024, .022], A, rotate=[0, 35, 30])], at=[0, .136, 0], repeat=rad(34, .122))]
    bed = [ball("heap", [0, .112, 0], [.225, .095, .225], "#3a2140")]
    rn = random.Random(9); salal, salmon, pts = [], [], []
    top = lambda x, z: .112+.0475*math.sqrt(max(0, 1-(x*x+z*z)/.1125**2))+.008
    ga = 2.39996
    for i in range(44):
        r = .100*math.sqrt((i+.5)/44); a = i*ga; pts.append((r*math.cos(a), r*math.sin(a)))
    for i, (x, z) in enumerate(pts):
        y = top(x, z)
        if (x-.04)**2+(z-.025)**2 < .048**2 or (x+.055)**2+(z+.02)**2 < .034**2:
            if i % 2 == 0 or len(salmon) < 7:
                c = rn.choice(["#e0661f", "#c9372b", "#ef8a2a"]); g = [ball("core", [0, 0, 0], [.026]*3, c)]
                g += [grp("drupes", [ball("d", [0, 0, 0], [.018]*3, c)], at=[0, .004, 0], repeat=rad(6, .013)), ball("tip", [0, .014, 0], [.019]*3, c)]
                salmon.append(grp(f"salmonberry{len(salmon)}", g, at=R([x, y+.006, z]), rotate=[rn.uniform(-25, 25), rn.uniform(0, 60), rn.uniform(-25, 25)]))
        else:
            d = rn.uniform(.027, .032)
            salal.append(ball(f"salal{i}", [x, y+rn.uniform(-.003, .006), z], [d]*3, rn.choice(["#34264f", "#452c5e", "#2b2a55"])))
    leaves = []
    for i, (ang, tl) in enumerate(((-55, 8), (65, 10), (195, 14))):
        a = math.radians(ang)
        leaves.append(grp(f"leaf{i}", [grp("b", [almond("a", [0, 0, 0], .045, .062, .012, "#4f7a32", rotate=[0, 0, 90])], rotate=[90, 0, 0]),
                                       box("vein", [-.006, .005, 0], [.11, .004, .006], "#8fb04e"), box("vein2", [.008, .005, .013], [.038, .004, .005], "#8fb04e", rotate=[0, -42, 0], mirror="z")],
                           at=R([.118*math.sin(a), .150, .118*math.cos(a)]), rotate=[0, ang-90, tl]))
    t = tags("berries", ["basket of berries", "berry basket", "salmonberries", "salal berries", "fruit basket", "foraged food"], {"Wood": M("cedar"), "Food": M("fruit"), "Food_red": M("fruit"), "Plant": M("leaf")}, "surface", setting=["kitchen", "market", "forest"])
    return ("A flared cedar basket with staves, two dark woven bands and a braided rim, heaped with separate dark salal berries and clusters of orange and red salmonberries, three salal leaves.", t,
            [L("Wood", bask+rim, .75), L("Food", bed+salal, .3), L("Food_red", salmon, .3), L("Plant", leaves, .55)])


@design(FN+"clothing/cloak_cedar")
def cape():
    C, CD, CL, FUR, ST = "#a9784a", "#6f4728", "#c4955f", "#4b3324", "#6b4a30"
    stand = [box("foot_x", [0, .03, 0], [.62, .06, .10], ST, round=.2), box("foot_z", [0, .03, 0], [.10, .06, .50], ST, round=.2), cyl("post", [0, .50, 0], .036, .92, ST, round=.1),
             box("yoke", [0, .89, 0], [.46, .055, .07], ST, round=.4), lathe("knob", [0, 0, 0], [[.036, .93], [.040, .985], [.062, 1.005], [.055, 1.03], [0, 1.045]], ST)]
    out = [(.385, .345), (.45, .330), (.55, .300), (.66, .270), (.76, .250), (.84, .232), (.90, .185), (.945, .105), (.965, .078)]
    r_at = lambda y: float(np.interp(y, [p[0] for p in out], [p[1] for p in out]))
    def shell(n, grow, inner, c, y0=.385, y1=.965):
        ys = [y0+(y1-y0)*i/8 for i in range(9)]
        return grp(n, [lathe("o", [0, 0, 0], [[r_at(y)+grow, y] for y in ys], c), lathe("i", [0, 0, 0], [[max(.02, r_at(y)-inner), y+(-.02 if i == 0 else .02 if i == 8 else 0)] for i, y in enumerate(ys)], c, mode="sub")])
    fringe = grp("fringe_cuts", [box("slot", [0, 0, 0], [.012, .17, .16], CD, mode="sub")], at=[0, .40, 0], repeat=rad(46, .33), mode="sub")
    ragged = grp("ragged", [box("notch", [0, 0, 0], [.055, .055, .16], CD, mode="sub", rotate=[0, 0, 45])], at=[0, .375, 0], repeat=rad(13, .34), mode="sub")
    def vee(c): return grp("v", [prism("opening", [(-.072, .36), (.072, .36), (.018, .95), (-.018, .95)], .5, c, at=[0, 0, .30]), box("front_only", [0, .65, .50], [1, 1.2, .80], c, mode="intersect")], mode="sub")
    cloth = [grp("cape", [shell("shell", 0, .034, C), fringe, ragged, vee(CD)])]
    rows = [grp(f"row{i}", [shell("band", .007, .02, CD if i % 2 == 0 else CL, y-.013, y+.013), vee(CD)]) for i, y in enumerate((.56, .65, .74, .82))]
    twine = [grp(f"warp{i}", [grp("ring", [box("w", [0, 0, 0], [.011, .030, .03], CD)], at=[0, y, 0], repeat=rad(34, r_at(y)+.003)), vee(CD)]) for i, y in enumerate((.605, .695, .78))]
    rn = random.Random(2); fur = []
    for i in range(20):
        a = 2*math.pi*(i+.5)/20; y = .925; rr = r_at(y)+.012
        fur.append(ball(f"collar{i}", R((rr*math.sin(a), y+rn.uniform(-.012, .012), rr*math.cos(a))), [rn.uniform(.085, .105), .065, rn.uniform(.085, .105)], FUR if i % 3 else "#634330", blend=.014))
    def zf(x, y): return math.sqrt(max(0, r_at(y)**2-x*x))
    edge = [(x, y, zf(x, y)) for x, y in ((.028, .90), (.038, .80), (.050, .68), (.062, .55), (.074, .42))]
    fur.append(spl("trim", [(x, y, z, .023) for x, y, z in edge], FUR, mirror="x"))
    fur.append(grp("trim_tufts", [ball(f"t{i}", [x+.012, y, z], [.052, .060, .040], "#634330") for i, (x, y, z) in enumerate(edge)], mirror="x"))
    ties = [spl("tie", [(.042, .80, zf(.042, .80), .012), (0, .77, .262, .012)], ST, mirror="x"), ball("knot", [0, .77, .260], [.04, .036, .034], ST),
            spl("tail", [(0, .77, .260, .011), (.030, .70, .285, .010), (.028, .63, .300, .009)], ST), ball("bead", [.028, .625, .299], [.034, .046, .034], ST),
            spl("neckbar", [(-.05, .80, .236, .011), (-.04, .88, .15, .011), (0, .935, .03, .012)], ST, mirror=None) if False else box("strap", [0, .80, .240], [.10, .022, .022], ST, round=.5)]
    t = tags("cloak", ["cedar bark cape", "cape", "cloak", "bark clothing", "woven cape", "mannequin"], {"Wood": M("wood"), "Cloth": M("bark"), "Fur": M("fur"), "Rope": M("rope")}, "ground", setting=["village", "home"])
    return ("A flared cape of twined cedar bark on a cross-footed wooden stand: raised twined rows with warp stitches between, a slit front, a long cut fringe at the hem, a fur collar and fur-edged opening, tied with two cords.", t,
            [L("Wood", stand, .7), L("Cloth", cloth+rows+twine, .9), L("Fur", fur, .95), L("Rope", ties, .85)])


@design(FN+"ceremonial/staff_talking")
def staff():
    W, WL, WD, CU = "#7e4526", "#a96a3e", "#4f2a18", "#c4773f"
    wood = [cyl("ferrule", [0, .035, 0], .048, .07, WD, round=.4), cyl("shaft", [0, .56, 0], .048, 1.02, W, round=.1),
            grp("flutes", [box("flute", [0, 0, 0], [.013, .50, .016], WD, mode="sub", round=.8)], at=[0, .66, 0], repeat=rad(8, .050), mode="sub"),
            cyl("grip", [0, .34, 0], .056, .07, WL, round=.5)]
    ink, cu, teeth = [], [], []
    def eyes(n, y, x, z, hw, hh, yaw=18):
        ink.append(grp(n, [grp("eye", [almond("lid", [0, 0, 0], hh*1.3, hw*1.2, .030, BLACK, rotate=[0, 0, 90]), almond("white", [0, 0, .006], hh*.85, hw*.85, .030, CREAM, rotate=[0, 0, 90]),
                                       cyl("iris", [0, 0, .012], hh*.62, .028, BLACK, axis="z")], rotate=[0, 0, 6])], at=[x, y, z], rotate=[0, yaw, 0], mirror="x"))
    def brows(n, y, z, w, c=BLACK): ink.append(spl(n, [(.010, y, z, .014), (w*.55, y+.020, z-.008, .017), (w, y-.004, z-.045, .010)], c, mirror="x"))
    # 1: a frog crouched round the shaft (bottom figure)
    wood += [ball("frog_body", [0, 1.075, .0], [.180, .175, .165], W), ball("frog_head", [0, 1.155, .030], [.205, .100, .160], W, blend=.02),
             spl("frog_leg", [(.075, 1.09, .04, .040), (.115, 1.045, .06, .032), (.080, 1.005, .085, .022)], W, .01, mirror="x"),
             ball("frog_foot", [.070, 1.000, .095], [.055, .032, .050], WL, mirror="x"), ball("frog_eye_boss", [.062, 1.195, .060], [.070, .065, .070], W, blend=.01, mirror="x")]
    eyes("frog_eyes", 1.198, .064, .090, .028, .019, 24)
    ink += [spl("frog_mouth", [(-0.0, 1.132, .112, .012), (.055, 1.137, .098, .012), (.092, 1.158, .060, .010)], RED, mirror="x"),
            ovoid("frog_belly", [0, 1.072, .080], .085, .075, GREEN, depth=.012), ovoid("frog_belly_in", [0, 1.072, .085], .050, .040, BLACK, depth=.012)]
    cu += [cyl("band_low", [0, .975, 0], .066, .040, CU, round=.25), cyl("band", [0, 1.245, 0], .094, .065, CU, round=.15),
           grp("studs", [ball("stud", [0, 0, 0], [.022, .022, .022], CU)], at=[0, 1.245, 0], repeat=rad(10, .093))]
    # 2: a man's face
    wood += [ball("man_head", [0, 1.385, 0], [.185, .235, .170], W), ball("man_nose", [0, 1.368, .088], [.042, .062, .048], WL, blend=.006), spl("man_bridge", [(0, 1.43, .072, .013), (0, 1.375, .095, .016)], WL, .008),
             ball("socket", [.042, 1.408, .085], [.070, .046, .040], WD, mode="sub", blend=.008, mirror="x"), ball("ear", [.096, 1.385, .0], [.036, .070, .046], WL, mirror="x")]
    eyes("man_eyes", 1.405, .040, .064, .024, .014, 16); brows("man_brow", 1.437, .083, .080)
    ink += [spl("man_lip", [(0, 1.326, .086, .011), (.026, 1.325, .082, .012), (.046, 1.316, .068, .008)], RED, mirror="x"), spl("man_lip_low", [(0, 1.299, .083, .012), (.028, 1.303, .076, .011), (.044, 1.313, .066, .008)], RED, mirror="x"),
            spl("cheek", [(.050, 1.372, .078, .007), (.076, 1.362, .058, .009), (.068, 1.322, .058, .007)], GREEN, mirror="x")]
    wood.append(cyl("neck2", [0, 1.51, 0], .074, .045, WD, round=.3))
    # 3: raven at the top, beak forward, wings folded down the sides
    wood += [ball("raven_body", [0, 1.590, -.008], [.150, .165, .150], W), ball("raven_head", [0, 1.690, .010], [.170, .160, .165], W, blend=.015),
             spl("wing", [(.068, 1.645, -.01, .030), (.095, 1.585, .0, .030), (.080, 1.520, .020, .014)], WL, .006, mirror="x")]
    beak = [grp("beak", [spl("upper", [(0, 1.690, .070, .052), (0, 1.678, .150, .038), (0, 1.645, .212, .017)], BLACK), spl("lower", [(0, 1.632, .070, .028), (0, 1.625, .135, .019), (0, 1.622, .165, .012)], RED)])]
    ink += beak
    eyes("raven_eyes", 1.718, .050, .080, .030, .019, 34); brows("raven_brow", 1.750, .082, .092)
    ink += [uform("chest_u", 0, 1.575, .070, .085, .006, RED, k=1.6)] if False else [grp("chest", [uform("u", 0, 0, .070, .085, .008, RED), uform("u2", 0, .004, .032, .050, .012, BLACK)], at=[0, 1.570, .068])]
    ink += [spl("wing_line", [(.092, 1.655, .012, .011), (.112, 1.590, .012, .011), (.092, 1.525, .032, .008)], BLACK, mirror="x")]
    wood += [ball("tuft", [0, 1.775, -.012], [.070, .060, .085], W, blend=.01), spl("crest_fin", [(0, 1.752, -.03, .024), (0, 1.815, -.055, .018), (0, 1.842, -.092, .011)], W, .006)]
    def big(o, y0=.96, k=1.32):
        o = dict(o)
        if o.get("name") in ("ferrule", "shaft", "flutes", "grip"): return o
        if "points" in o: o["points"] = [[round(p[0]*k, 4), round(y0+(p[1]-y0)*k, 4), round(p[2]*k, 4), round(p[3]*k, 4)] for p in o["points"]]
        if "at" in o and "points" not in o: o["at"] = [round(o["at"][0]*k, 4), round(y0+(o["at"][1]-y0)*k, 4), round(o["at"][2]*k, 4)]
        if "size" in o and not isinstance(o["size"], (int, float)): o["size"] = [round(v*k, 4) for v in o["size"]]
        if "children" in o: o["children"] = [local(c, k) for c in o["children"]]
        if "repeat" in o and "radius" in o["repeat"]: o["repeat"] = dict(o["repeat"], radius=round(o["repeat"]["radius"]*k, 4))
        return o
    def local(o, k):
        o = dict(o)
        if "points" in o: o["points"] = [[round(v*k, 4) for v in p] for p in o["points"]]
        if "at" in o: o["at"] = [round(v*k, 4) for v in o["at"]]
        if "size" in o: o["size"] = [round(v*k, 4) for v in o["size"]]
        if "children" in o: o["children"] = [local(c, k) for c in o["children"]]
        return o
    wood, ink, cu = [big(o) for o in wood], [big(o) for o in ink], [big(o) for o in cu]
    lay = layers_paint(); lay["Metal"] = M("copper")
    return ("A speaker's staff: a fluted cedar shaft with a grip, then three carved figures, a crouching frog, a man's face with a straight nose and lips, and a raven with a hooked beak and folded wings, divided by riveted copper bands.",
            tags("staff", ["speaker's staff", "talking stick", "talking staff", "carved staff", "chief's staff", "rod"], lay, "held", setting=["village"]),
            [L("Wood", wood, .45), L("Wood_painted", ink, .45), L("Metal", cu, .28, 1)])


@design(FN+"workshop/canoe_adzing")
def canoe_log():
    BARK, BD, PALE, PALE2, END, CH = "#6b4632", "#4a2e20", "#d09a62", "#b87f4a", "#c9915a", "#d8a870"
    r = .46; yc = .50
    # rough bark-covered half (-x)
    bark = [grp("log", [cyl("trunk", [-1.02, yc, 0], r, 1.76, BARK, axis="x", round=.04), ball("swell", [-1.55, yc, 0], [.75, 2*r+.05, 2*r+.05], BARK, blend=.08),
                        box("butt", [-2.40, yc, 0], [1.0, 2, 2], BARK, mode="sub"), box("join", [.36, yc, 0], [1.0, 2, 2], BARK, mode="sub", rotate=[0, 0, -16]),
                        grp("furrows", [box("f", [0, 0, 0], [1.9, .026, .060], BD, mode="sub", round=.6)], at=[-1.05, yc, 0], repeat=rad(19, r+.008, "x"), mode="sub"),
                        ball("knot_a", [-.55, yc+.20, r-.06], [.26, .20, .18], BARK, blend=.05), ball("knot_b", [-1.60, yc+.30, -.30], [.30, .24, .26], BARK, blend=.06), spl("stub", [(-1.20, yc+.18, .34, .09), (-1.30, yc+.34, .55, .065)], BARK, .03), ball("sag", [-.75, yc-.05, -.06], [.8, 2*r+.02, 2*r+.02], BARK, blend=.08), box("crack", [-1.15, yc+r-.05, .03], [1.1, .26, .030], BD, mode="sub", rotate=[8, 4, 0])])]
    endg = [cyl("end", [-1.93, yc, 0], r-.045, .07, END, axis="x"),
            grp("rings", [grp(f"ring{i}", [cyl("o", [-1.97, yc+.03, .02], ro, .03, PALE2, axis="x"), cyl("i", [-1.97, yc+.03, .02], ro-.022, .1, PALE2, axis="x", mode="sub")]) for i, ro in enumerate((.10, .20, .31))], mode="seam", blend=.008)]
    # the shaped bow (+x): a hull that narrows and sweeps up to a high prow
    hull = [ball("hull", [.20, .53, 0], [3.3, .96, .90], PALE), ball("fore", [.55, .60, 0], [2.3, .80, .74], PALE, blend=.1),
            spl("stem", [(1.45, .55, 0, .17), (1.80, .76, 0, .11), (2.05, 1.02, 0, .070), (2.14, 1.18, 0, .050)], PALE, .09)]
    shaped = grp("shaped", [grp("hull", hull), box("aft", [-1.10, .6, 0], [1.9, 3, 3], PALE, mode="sub", rotate=[0, 0, -16]),
                            box("sheer", [.55, 1.40, 0], [2.0, 1.06, 2], PALE, mode="sub", rotate=[0, 0, 4]),
                            ball("hollow", [.40, .93, 0], [1.75, .78, .62], PALE2, mode="sub", blend=.015),
                            box("flat_keel", [0, -.40, 0], [6, .96, 3], PALE2, mode="sub"),
                            # adze facets on both flanks and inside
                            *[ball(f"facet{i}_{j}", [x, y, z], [.24, .085, .07], PALE2, mode="sub", mirror="z", rotate=[0, 0, 22]) for i, (x, y, z) in enumerate(
                                ((-.05, .42, .485), (.22, .55, .495), (.48, .40, .480), (.74, .56, .455), (1.00, .43, .425), (1.24, .60, .385), (.10, .72, .485), (.62, .73, .455), (1.0, .74, .39))) for j in (0,)]])
    gunwale = [spl("gunwale", [(-.15, .855, .385, .030), (.45, .885, .385, .030), (1.05, .915, .30, .030), (1.55, .93, .16, .030), (1.82, .95, .05, .030)], CH, mirror="z")]
    chocks = []
    for i, x in enumerate((-1.45, .55)):
        chocks.append(grp(f"chock{i}", [box("block", [x, .11, 0], [.30, .22, 1.06], BD, round=.12), cyl("saddle", [x, yc+.03, 0], r+.03, .5, BD, axis="x", mode="sub")]))
    def wedge(n, x, z, tilt, roll): return grp(n, [box("w", [0, 0, 0], [.095, .30, .19], CEDP, round=.08), box("taper", [.115, -.04, 0], [.13, .50, .3], CEDP, mode="sub", rotate=[0, 0, 15]), box("taper2", [-.115, -.04, 0], [.13, .50, .3], CEDP, mode="sub", rotate=[0, 0, -15]),
                                                  box("mushroom", [0, .155, 0], [.115, .04, .205], CED, round=.5)], at=[x, yc+r+.035, z], rotate=[roll, 6, tilt])
    wedges = [wedge("wedge1", -1.45, .035, 9, 8), wedge("wedge2", -.90, .00, -7, 8)]
    # D adze leaning against the hull, maul lying by it
    ax = .80
    handle = [spl("handle", [(ax, .09, .86, .038), (ax-.03, .40, .73, .036), (ax-.07, .72, .585, .042)], "#8a5a34"), spl("neck", [(ax-.07, .72, .585, .048), (ax+.16, .745, .575, .040)], "#8a5a34", .02),
              rod("maul_grip", (-.20, .075, .93), (.12, .075, .80), .034, "#8a5a34", round=.4), rod("maul_head", (.07, .085, .82), (.29, .085, .73), .085, "#8a5a34", round=.35)]
    blade = [prism("blade", [(0, 0), (.20, -.025), (.25, -.19), (.17, -.20), (.0, -.075)], .075, "#565a5f", at=[ax+.08, .775, .575])]
    lash = [rod("lash", (ax+.085, .742, .578), (ax+.17, .748, .575), .056, "#cdb06a", round=.25)]
    rn = random.Random(4); chips = []
    for i, (x, z) in enumerate(((.35, .74), (.55, .93), (1.05, .72), (1.25, .90), (1.45, .55), (.15, .68), (1.65, .72), (.95, .88), (-.35, .70), (1.30, -.66), (.55, -.72), (1.60, -.34), (.0, -.66))):
        chips.append(box(f"chip{i}", [x, .022, z], [rn.uniform(.13, .22), .042, rn.uniform(.07, .12)], CH if i % 3 else PALE, round=.3, rotate=[0, rn.uniform(-80, 80), 0]))
        if i % 3 == 0: chips.append(box(f"curl{i}", [x+.04, .052, z+.01], [.12, .035, .07], PALE, round=.4, rotate=[0, rn.uniform(-80, 80), 12]))
    soil = [box("ground", [-.05, .012, .10], [3.7, .024, 1.75], "#4a3a2a", round=.3),
            *[cyl(f"bite{i}", [x, .012, z], rr, .2, "#4a3a2a", mode="sub") for i, (x, z, rr) in enumerate(((-1.95, .95, .42), (-.55, 1.30, .34), (1.75, 1.20, .36), (2.05, -.80, .42), (-1.25, -.90, .40), (.25, -1.05, .26)))]]
    t = tags("canoe", ["half-carved canoe", "canoe log", "dugout in progress", "carving workshop", "log", "unfinished boat"],
             {"Bark": M("bark"), "Wood": M("cedar"), "Wood_supports": M("log"), "Wood_tools": M("wood"), "Metal": M("iron"), "Rope": M("sinew"), "Wood_chips": M("cedar"), "Soil": M("soil")}, "ground", setting=["workshop", "forest", "village"])
    return ("A cedar log on two saddle chocks being made into a canoe: the butt half still in furrowed bark with a split opened by two wooden wedges and ringed end grain; the bow half already shaped to a swept high prow, hollowed, faceted by the adze, with a finished gunwale. An elbow adze leans on it, a maul lies by it, chips all round.", t,
            [L("Bark", bark, .95), L("Wood", [shaped]+gunwale+endg+wedges, .65), L("Wood_supports", chocks, .85), L("Wood_tools", handle, .6), L("Metal", blade, .45, 1), L("Rope", lash, .85), L("Wood_chips", chips, .8), L("Soil", soil, .95)])


@design(FN+"workshop/loom_chilkat")
def loom():
    WD, WD2, CRM, YE, BG, BK = "#7a4a2c", "#4f321f", "#e6dcc0", "#d2a12e", "#4f9a84", "#262626"
    frame_w = [grp("upright", [box("foot", [.74, .05, 0], [.20, .10, .56], WD2, round=.2), box("post", [.74, .80, 0], [.11, 1.50, .11], WD, round=.15),
                               ball("finial", [.74, 1.57, 0], [.15, .13, .15], WD2), box("brace", [.74, .20, .12], [.075, .34, .07], WD2, rotate=[-38, 0, 0]), box("brace2", [.74, .20, -.12], [.075, .34, .07], WD2, rotate=[38, 0, 0])], mirror="x"),
               cyl("beam", [0, 1.43, -.01], .055, 1.72, WD, axis="x", round=.2), cyl("low_bar", [0, 1.44, .06], .022, 1.40, WD2, axis="x", round=.3)]
    lash = [grp("lash", [cyl("turn", [0, 0, 0], .075, .028, "#b0905c", axis="x", round=.5)], at=[.74, 1.43, -.01], repeat=lin(2, 1, 1, .145, 0, 0), mirror="x"),
            grp("heading", [cyl("loop", [0, 1.435, .03], .052, .032, "#b0905c", axis="x", round=.5)], repeat=lin(9, 1, 1, .145, 0, 0))]
    top, z = 1.42, .075
    outline = [(-.66, .93), (-.33, .84), (0, .78), (.33, .84), (.66, .93), (.66, top), (-.66, top)]
    cloth = [prism("web", outline, .030, CRM, at=[0, 0, z])]
    def band(n, pts, r, c, dz=.016): return spl(n, [(x, y, z+dz, r) for x, y in pts], c)
    border = [band("edge_top", [(-.64, 1.385), (.64, 1.385)], .021, BK), band("edge_y", [(-.635, 1.34), (.635, 1.34)], .017, YE),
              band("low", [(-.645, .945), (-.33, .862), (0, .805), (.33, .862), (.645, .945)], .024, BK), band("low_y", [(-.625, .988), (-.32, .905), (0, .850), (.32, .905), (.625, .988)], .019, YE),
              band("side", [(-.64, .95), (-.64, 1.37)], .019, BK), band("side_r", [(.64, .95), (.64, 1.37)], .019, BK),
              band("split", [(.245, .93), (.245, 1.32)], .013, BK), band("split_l", [(-.245, .93), (-.245, 1.32)], .013, BK)]
    u = .010
    art = [grp("face", [eye_unit("er", .105, .075, .19, .17, u, field=BG), eye_unit("el", -.105, .075, .19, .17, u, field=BG), mouth("m", 0, -.085, .32, .115, u, teeth=5),
                        uform("nose", 0, .0, .07, .085, u, BK, ang=180, k=2), uform("top", 0, .178, .09, .06, u, YE, k=1.6)], at=[0, 1.105, z+.020]),
           grp("wing", [oring("o", 0, .085, .21, .19, .16, .135, BK, u), ovoid("f", [0, .08, 0], .12, .10, YE, depth=.030), eye_("e", 0, .075, .045, .030, u),
                        uform("u1", -.055, -.085, .095, .15, u, BG, k=1.6), uform("u2", .062, -.075, .095, .15, u, BK, k=1.6)], at=[.445, 1.135, z+.020], mirror="x")]
    warp, wraps = [], []
    for i in range(17):
        x = -.62+i*1.24/16; y_top = float(np.interp(x, [-.66, -.33, 0, .33, .66], [.93, .84, .78, .84, .93]))+.02; y_bot = .30+.035*(i % 2)
        warp.append(spl(f"warp{i}", [(x, y_top, z, .017), (x+.006*(-1)**i, (y_top+y_bot)/2, z+.004, .016), (x, y_bot, z, .016)], CRM))
        wraps.append(ball(f"bundle{i}", [x, y_bot-.005, z], [.056, .10, .056], "#b0905c"))
    tassels = [grp("side_fringe", [spl("t", [(.665, 0, 0, .014), (.69, -.10, .01, .013), (.695, -.19, .0, .012)], CRM)], at=[0, 1.30, z], repeat=lin(1, 4, 1, 0, .10, 0), mirror="x")]
    t = tags("loom", ["blanket loom", "chilkat loom", "weaving frame", "upright loom", "half-woven blanket", "weaving"],
             {"Wood": M("cedar"), "Rope": M("rope"), "Cloth": M("wool"), "Cloth_pattern": M("wool")}, "ground", setting=["workshop", "home", "village"])
    return ("A free standing loom: two braced posts and a lashed beam; a half-woven dancing blanket hangs from a heading cord, its pointed lower edge and yellow and black borders around a central face and two side eye forms, the unwoven warp hanging free below in bundled strands.", t,
            [L("Wood", frame_w, .65), L("Rope", lash+wraps, .85), L("Cloth", cloth+warp+tassels, .9), L("Cloth_pattern", border+art, .85)])


@design(FN+"plants/cedar_tree_stump")
def stump():
    B, BD, W, WD, MOSS, LEAF, LEAF2 = "#7d4a30", "#54301f", "#b87b4c", "#6a3d22", "#6f8a35", "#3f6b33", "#55823c"
    rn = random.Random(8)
    trunk = [lathe("trunk", [0, 0, 0], [[.78, 0], [.66, .18], [.585, .45], [.555, .80], [.545, 1.20], [.56, 1.65], [.50, 1.72]], B)]
    roots = []
    for i, (a, reach, rr) in enumerate(((10, 1.28, .23), (68, 1.08, .19), (128, 1.22, .22), (192, 1.05, .20), (248, 1.26, .23), (312, 1.10, .20))):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); p = lambda d, y, r: (d*s, y, d*c, r)
        roots.append(spl(f"root{i}", [p(.36, .95, rr*.62), p(.58, .46, rr*.85), p(.82, .17, rr*.72), p(reach, .05, rr*.40)], B, .12))
    grooves = [grp("furrows", [spl("f", [(0, .12, .10, .030), (.015, .60, -.02, .036), (-.01, 1.15, -.045, .036), (.01, 1.75, -.025, .032)], BD)], repeat=rad(17, .585), mode="sub")]
    notches = []
    for n, a, y in (("n1", 28, .92), ("n2", -52, 1.10), ("n3", 150, .95)):
        notches.append(grp(n, [box("slot", [0, y, .555], [.34, .125, .28], WD, mode="sub", round=.12)], rotate=[0, a, 0], mode="sub"))
    top = [grp("jagged", [box("cut", [0, 1.98, 0], [2, .62, 2], W, mode="sub", rotate=[0, 0, 7]),
                          *[box(f"split{i}", [x, 1.70, z], [w, .34, w*.8], W, mode="sub", rotate=[rx, ry, 45]) for i, (x, z, w, rx, ry) in enumerate(((.38, .20, .24, 0, 20), (-.30, .34, .18, 12, -30), (-.42, -.18, .26, 0, 40), (.18, -.42, .2, -10, 70), (.05, .50, .15, 0, 0)))]], mode="sub")]
    hollow = [ball("rot", [-.14, 1.70, -.08], [.55, .42, .50], WD, mode="sub", blend=.03)]
    board = [grp("springboard", [box("plank", [0, .925, .76], [.24, .070, .50], W, round=.2), box("tip", [0, .925, .99], [.30, .10, .10], W, mode="sub", rotate=[0, 30, 0])], rotate=[0, 28, 0])]
    heart = [cyl("heart", [0, 1.61, 0], .42, .08, W, round=.2), ball("rot", [-.14, 1.70, -.08], [.55, .36, .50], WD, mode="sub", blend=.03),
             grp("rings", [grp(f"ring{i}", [cyl("o", [.02, 1.65, .0], ro, .06, WD), cyl("i", [.02, 1.65, .0], ro-.028, .2, WD, mode="sub")]) for i, ro in enumerate((.17, .30))], mode="seam", blend=.012)]
    shards = [box(f"shard{i}", [x, y, z], [w, h, w*.6], W, rotate=[rx, ry, rz], cone=.75) for i, (x, y, z, w, h, rx, ry, rz) in enumerate(((-.40, 1.76, .14, .17, .34, 6, 20, 8), (-.28, 1.74, -.36, .15, .42, -8, 45, 5), (.34, 1.66, -.30, .15, .24, -6, -40, -8)))]
    # the young hemlock growing from the top
    tx, tz = .20, .10
    young = [spl("stem", [(tx, 1.55, tz, .075), (tx+.04, 2.05, tz, .058), (tx+.02, 2.55, tz+.02, .040), (tx+.03, 2.95, tz+.02, .022)], B),
             spl("young_root", [(tx, 1.72, tz, .055), (tx+.22, 1.66, tz+.22, .040), (.46, 1.50, .38, .032), (.53, 1.18, .29, .022)], B, .02)]
    leaves = []
    for i, (y, r, h) in enumerate(((2.02, .50, .36), (2.30, .41, .34), (2.56, .32, .32), (2.80, .23, .30))):
        leaves.append(grp(f"tier{i}", [lathe("cone", [tx+.03, y, tz+.01], [[0, -h*.37], [r*.72, -h*.36], [r, -h*.34], [r*.62, -h*.02], [r*.26, h*.34], [0, h*.72]], LEAF if i % 2 else LEAF2),
                                       grp("cuts", [box("v", [0, 0, 0], [r*.20, h*.8, r*.34], LEAF, mode="sub", rotate=[0, 45, 0])], at=[tx+.03, y-h*.30, tz+.01], repeat=rad(9, r*.98), mode="sub")]))
    leaves.append(ball("tip", [tx+.03, 3.04, tz+.02], [.11, .22, .11], LEAF2))
    moss = [ball(f"moss{i}", p, s, MOSS if i % 2 else "#86a042", blend=.05) for i, (p, s) in enumerate((((.42, .30, .50), (.40, .18, .30)), ((.62, .20, .58), (.30, .14, .26)), ((-.72, .22, .24), (.40, .17, .32)), ((-.20, 1.66, .46), (.36, .10, .20)),
                                                                                                        ((-.02, 1.63, .50), (.24, .09, .16)), ((-.46, .62, -.34), (.20, .34, .24)), ((.30, .14, -.78), (.34, .16, .30))))]
    t = tags("stump", ["tree stump", "cedar stump", "giant stump", "nurse stump", "old growth stump", "dead tree"], {"Bark": M("bark"), "Wood": M("cedar"), "Wood_young": M("wood"), "Plant": M("leaf"), "Moss": M("moss")}, "ground", setting=["forest"])
    return ("The stump of a giant cedar: a flaring furrowed trunk on six buttress roots, springboard notches cut in it with one board still in place, a jagged splintered top with growth rings and a rotten hollow, a young tree growing out of the top with a root down the side, and moss.", t,
            [L("Bark", [grp("stump", trunk+roots+grooves+top+hollow+notches)], .95), L("Wood", heart+shards+board, .75), L("Wood_young", young, .85), L("Plant", leaves, .85), L("Moss", moss, .98)])


def main(names):
    made = ROOT / "_scratch/ex05/made.json"; got = json.loads(made.read_text()) if made.exists() else {}
    items = []
    for path, fn in OUT.items():
        short = path.split("/")[-1]
        if names and short not in names: continue
        d = ROOT / path; (d / "candidates").mkdir(exist_ok=True)
        n = got.get(short)
        if not n:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            n = got[short] = f"c{i:02d}"
        about, t, layers = fn()
        t = json.loads(json.dumps(t))
        used = {l["name"] for l in layers}; t["layers"] = {k: v for k, v in t["layers"].items() if k in used}
        (d / "candidates" / f"{n}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, default=float), encoding="utf-8")
        items.append(f"{path}:{n}")
    made.write_text(json.dumps(got))
    print(" ".join(items))


if __name__ == "__main__":
    main(sys.argv[1:])
