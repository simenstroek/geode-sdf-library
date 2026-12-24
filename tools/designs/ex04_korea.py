# Part 2 of ex04.py (executed inside it): Korean and Native American props.
from he01 import curve as _curve
from na02 import feather, poly
from na01 import spl as _spl

def cut_blade(n, left, right, t, c, z=0, **k):
    """A blade from two edge lines (equal y levels): convex quads; a level where both meet is the tip."""
    out = []
    for i in range(len(left)-1):
        pts = [left[i], right[i], right[i+1], left[i+1]]; q = []
        for p in pts:
            if not q or math.dist(p, q[-1]) > 1e-4: q.append(p)
        if len(q) > 2 and math.dist(q[0], q[-1]) < 1e-4: q.pop()
        out.append(prism(f"seg{i}", [(a, b) for a, b in q], t, c))
    return grp(n, out, at=[0, 0, z], **k)

# ================================================================ KOREA
@reg("korean/props/furniture")
def throne_folding_screen():
    RD, RD2, RDD, G, GD = "#a5352a", "#bd4a35", "#6e1f1a", "#d0a63f", "#95732a"
    SKY, PK, PK2, WAVE, PINE, TRUNK = "#2d4f8f", "#2f7a5c", "#4f9a70", "#e2d6b8", "#1f5a43", "#8a3f28"
    # stepped platform with rails at the sides and three steps in front
    plat = [box("tier1", [0, .10, 0], [2.60, .20, 1.50], RDD, round=.04), box("tier2", [0, .29, -.04], [2.36, .18, 1.30], RD, round=.04),
            box("steps", [0, .055, .83], [.80, .11, .22], RDD), box("step_b", [0, .155, .70], [.80, .11, .20], RD),
            box("panel", [0, .29, .61], [.34, .09, .03], RDD, mode="sub", repeat=lin(5, 1, 1, .42))]
    trim = [box("lip1", [0, .205, 0], [2.64, .025, 1.54], G), box("lip2", [0, .385, -.04], [2.40, .030, 1.34], G),
            box("boss", [0, .29, .612], [.16, .05, .025], G, round=.5, repeat=lin(5, 1, 1, .42)), box("step_lip", [0, .215, .70], [.82, .02, .21], G)]
    rails = [box("post", [1.13, .57, .55], [.07, .36, .07], RD, mirror="x"), box("post2", [1.13, .57, .05], [.07, .36, .07], RD, mirror="x"), box("post3", [1.13, .57, -.45], [.07, .36, .07], RD, mirror="x"),
             box("rail", [1.13, .70, .05], [.055, .055, 1.04], RD, mirror="x"), box("rail2", [1.13, .52, .05], [.045, .045, 1.04], RD, mirror="x")]
    trim += [ball("knob", [1.13, .785, z], [.09]*3, G, mirror="x") for z in (.55, .05, -.45)]
    # the throne
    Y = .40
    chair = [box("plinth", [0, Y+.05, -.05], [1.00, .10, .66], RDD, round=.1), box("waist", [0, Y+.17, -.05], [.84, .18, .52], RD),
             box("waist_cut", [0, Y+.17, .22], [.22, .10, .05], RDD, mode="sub", repeat=lin(3, 1, 1, .26)),
             box("seat", [0, Y+.30, -.05], [1.02, .09, .66], RD2, round=.1),
             box("leg", [.45, Y+.17, .21], [.10, .20, .10], RD, round=.2, mirror="x"),
             box("back", [0, Y+.62, -.35], [.86, .56, .07], RD), box("back_cut", [0, Y+.62, -.31], [.60, .36, .04], RDD, mode="sub"),
             cyl("crest", [0, Y+.90, -.35], .20, .07, RD, axis="z"),
             box("arm_post", [.46, Y+.46, .22], [.07, .26, .07], RD, mirror="x"), box("arm_back", [.46, Y+.55, -.34], [.08, .50, .08], RD, mirror="x"),
             box("arm", [.46, Y+.60, -.06], [.085, .07, .62], RD2, round=.3, mirror="x")]
    trim += [box("seat_lip", [0, Y+.35, -.05], [1.05, .022, .69], G), box("plinth_lip", [0, Y+.10, -.05], [1.02, .022, .68], G),
             box("toprail", [0, Y+.89, -.335], [.98, .065, .09], G, round=.4), ball("finial", [.52, Y+.90, -.335], [.11, .09, .11], G, mirror="x"),
             cyl("medal", [0, Y+.63, -.31], .135, .04, G, axis="z", round=.3), cyl("medal_cut", [0, Y+.63, -.28], .085, .04, GD, axis="z", mode="sub"),
             ball("pearl", [0, Y+.63, -.29], [.10, .10, .06], G), ball("corner", [.24, Y+.75, -.31], [.085, .085, .03], G, mirror="x"), ball("corner_b", [.24, Y+.50, -.31], [.085, .085, .03], G, mirror="x"),
             ball("top_pearl", [0, Y+1.11, -.35], [.11]*3, G)]
    for x in (1, -1):
        trim.append(grp(f"dragon{x}", [ball("head", [0, 0, 0], [.14, .13, .17], G), ball("snout", [0, -.012, .09], [.10, .08, .11], G, blend=.02), box("mouth", [0, -.03, .13], [.2, .016, .09], GD, mode="sub"),
                                       ball("eye", [.05, .03, .045], [.035]*3, GD, mirror="x"), sp("horn", [(.035, .06, -.01, .016), (.05, .11, -.07, .012)], G, mirror="x")], at=[x*.46, Y+.61, .30]))
    cush = [box("cushion", [0, Y+.40, -.02], [.74, .11, .50], "#2f4f7a", round=.7), box("cush_seam", [0, Y+.40, -.02], [1, .012, 1], "#d0a63f", mode="seam", blend=.010),
            box("stool_pad", [0, .50, .46], [.40, .07, .20], "#2f4f7a", round=.6)]
    plat += [box("carpet", [0, .403, -.04], [2.20, .012, 1.16], "#8e2a24"), box("carpet_line", [0, .411, -.04], [2.06, .008, 1.04], "#2f4f7a"), box("carpet_in", [0, .414, -.04], [1.96, .008, .94], "#a5352a")]
    chair += [box("footstool", [0, .43, .46], [.46, .08, .24], RD, round=.2)]
    # the screen of sun, moon and five peaks
    SZ, SW, S0, S1 = -.66, 2.36, .39, 2.12
    frame_ = [box("board", [0, (S0+S1)/2, SZ-.03], [SW, S1-S0, .06], RDD)]
    paint = [box("sky", [0, (S0+S1)/2, SZ], [SW-.10, S1-S0-.10, .03], SKY)]
    edge = [box("top", [0, S1-.01, SZ], [SW+.06, .075, .09], RD2), box("bot", [0, S0+.04, SZ], [SW+.04, .08, .09], RD2), box("stile", [SW/2, (S0+S1)/2, SZ], [.07, S1-S0+.05, .09], RD2, mirror="x")]
    joints = [box("joint", [0, (S0+S1)/2, SZ+.015], [.016, 1.66, .05], GD, repeat=lin(3, 1, 1, .59))]
    Z = SZ+.022
    def mound(n, x, yb, w, h, c, z):
        return quad(n, [(x-w/2, yb), (x+w/2, yb), (x+w*.30, yb+h*.55), (x+w*.13, yb+h*.90), (x, yb+h), (x-w*.13, yb+h*.90), (x-w*.30, yb+h*.55)], .022, c, z=z)
    peaks = [mound("p0", 0, .62, .72, 1.02, PK, Z+.008), mound("p1", .44, .62, .56, .76, PK2, Z+.002), mound("p2", -.44, .62, .56, .76, PK2, Z+.002), mound("p3", .78, .62, .52, .56, PK, Z+.008), mound("p4", -.78, .62, .52, .56, PK, Z+.008)]
    ridges = [sp(f"ridge{i}", [(x, y, Z+.02, .012), (x+.05, y-.18, Z+.02, .018), (x+.04, y-.34, Z+.02, .012)], "#8fc29a", mirror="x") for i, (x, y) in enumerate(((.0, 1.56), (.40, 1.30), (.76, 1.12)))]
    waves = []
    for row, (yy, off) in enumerate(((.56, 0), (.66, .095), (.76, 0))):
        for i in range(-6, 7):
            x = i*.19+off
            if abs(x) > 1.04 or (row == 2 and abs(x) < .25): continue
            waves += [grp(f"w{row}_{i}", [cyl("o", [0, 0, 0], .10, .022, WAVE, axis="z"), cyl("i", [0, 0, 0], .060, .1, SKY, axis="z", mode="sub"), box("cut", [0, -.1, 0], [.3, .2, .1], SKY, mode="sub")], at=[x, yy, Z+.026-row*.004])]
    sun = [cyl("sun", [.66, 1.80, Z+.006], .135, .022, "#cf3a2a", axis="z"), cyl("moon", [-.66, 1.80, Z+.006], .135, .022, "#f1ecda", axis="z")]
    pine = []
    for s in (1, -1):
        pine.append(sp(f"trunk{s}", [(s*1.02, .45, Z+.03, .034), (s*.96, .80, Z+.035, .028), (s*1.00, 1.10, Z+.03, .022), (s*.92, 1.34, Z+.03, .016)], TRUNK))
        for i, (x, y, w) in enumerate(((.94, 1.40, .28), (1.02, 1.17, .22), (.88, 1.02, .22))):
            pine.append(ball(f"crown{s}_{i}", [s*x, y, Z+.032], [w, .11, .045], PINE))
    mats = {"Wood": M("lumber", finish=["lacquered"], hollow=True), "Wood_gilt": M("lumber", finish=["gilded"]), "Silk": M("silk"), "Paper": M("paper", finish=["painted"])}
    return ("A royal Korean throne: a two-tier red platform with gilt lips, steps and side rails; a red and gold seat with dragon-headed arms, medallion back and blue cushion; behind it the painted screen with sun, moon, five peaks, pines and waves.",
            tags("throne", ["king's throne", "royal seat", "eojwa", "sun and moon screen", "korean throne"], mats, setting=["palace"]),
            [L("Wood", plat+rails+chair+frame_+edge, .3), L("Wood_gilt", trim+joints, .3, .7), L("Silk", cush, .7), L("Paper", paint+peaks+ridges+waves+sun+pine, .7)])

@reg("korean/props/weapons")
def bow_horn():
    RED_, BLK_, HORN, GOLD_ = "#9c3426", "#2b2422", "#d9c79c", "#c39a3c"
    H = .60; Yc = .60; X = -.14
    half = [(0, 0, .036), (.035, .10, .030), (.135, .24, .036), (.165, .36, .032), (.095, .47, .027), (.015, .525, .030), (-.045, .565, .024), (-.075, .60, .016)]
    limb = lambda s: [(X-x, Yc+s*y, 0, r) for x, y, r in half]
    wood = [sp("up", limb(1), RED_), sp("down", limb(-1), RED_)]
    deco, horn = [], []
    for s in (1, -1):
        for i, (t, c) in enumerate(((1, GOLD_), (3, BLK_), (4, GOLD_), (5, BLK_))):
            x, y, r = half[t]; nx, ny = half[t+1][0]-half[t-1][0], half[t+1][1]-half[t-1][1]
            d = V(-nx, s*ny, 0); d /= np.linalg.norm(d)
            p = V(X-x, Yc+s*y, 0); deco.append(rod(f"band{i}{s}", p-d*.014, p+d*.014, r+.006, c, round=.2))
        horn.append(sp(f"belly{s}", [(X-x+.022, Yc+s*y, 0, .017) for x, y, r in half[1:5]], HORN))
    grip = [cyl("grip", [X, Yc, 0], .048, .15, "#6a3a24", round=.3), box("grip_line", [X, Yc, 0], [.2, .012, .2], BLK_, mode="seam", blend=.008, repeat=lin(1, 4, 1, 0, .032, 0))]
    string = [rod("string", (X+.064, Yc-.575, 0), (X+.064, Yc+.575, 0), .010, "#e8ddc0")]
    nocks = [sp("loop", [(X+.075, Yc+s*.585, 0, .016), (X+.060, Yc+s*.565, 0, .012)], "#e8ddc0") for s in (1, -1)]
    # quiver with arrows
    LE, LED, BR = "#7a4527", "#4e2b17", "#c09a45"
    q0, q1 = V(.20, .03, .0), V(.11, .72, .0); d = (q1-q0)/np.linalg.norm(q1-q0)
    quiver = [rod("tube", q0, q1, .085, LE, round=.2), rod("mouth", q1-d*.06, q1+d*.08, .060, LED, mode="sub"),
              rod("band", q0+d*.20, q0+d*.215, .12, LED, mode="seam", blend=.010)]
    metal = [rod(f"ring{i}", q0+d*t-d*.02, q0+d*t+d*.02, .093, BR, round=.2) for i, t in enumerate((.03, .40, .66))]
    metal[-1] = grp("mouth_ring", [rod("o", q1-d*.035, q1+d*.005, .095, BR, round=.2), rod("i", q1-d*.1, q1+d*.1, .062, BR, mode="sub")])
    metal += [rod(f"disc{i}", q0+d*t+V(0, 0, .07), q0+d*t+V(0, 0, .10), .038, BR, round=.3) for i, t in enumerate((.25, .53))]
    leather = [sp("strap", [tuple(q0+d*.62+V(.085, 0, 0))+(.018,), (.30, .48, 0, .018), (.31, .28, 0, .018), tuple(q0+d*.15+V(.085, 0, 0))+(.018,)], LED),
               sp("tie", [tuple(q0+d*.42+V(-.07, 0, .02))+(.018,), (.02, .36, .03, .016), (X+.064, .34, 0, .018)], LED)]
    shafts, fl = [], []
    for i, (dx, dz, ln, c) in enumerate(((-.035, .02, .36, "#a63a2b"), (.0, -.025, .43, "#e8e0cb"), (.035, .025, .39, "#2f4f7a"), (.012, .01, .31, "#e8e0cb"), (-.02, -.02, .34, "#a63a2b"))):
        a = q1-d*.10+V(dx*.7, 0, dz); tip = a+d*(ln+.10)+V(dx*.9, 0, dz*.3); u = (tip-a)/np.linalg.norm(tip-a)
        shafts.append(rod(f"shaft{i}", a, tip, .012, "#c29a5c"))
        ang = math.degrees(math.atan2(-u[0], u[1]))
        fl.append(grp(f"fletch{i}", [ball("vane", [0, 0, 0], [.055, .15, .014], c), box("notch", [0, -.085, 0], [.03, .05, .1], c, mode="sub", rotate=[0, 0, 45])], at=R(tip-u*.085), rotate=[0, 25*(i-2), ang]))
        shafts.append(ball(f"nock{i}", R(tip), [.032]*3, "#2b2422"))
    return ("A Korean horn bow standing strung, its strongly recurved limbs painted red with gilt and black bands and pale horn bellies, a wrapped grip; a leather quiver with brass rings and discs and five fletched arrows tied to it.",
            tags("bow", ["gakgung", "horn bow", "recurve bow", "quiver", "arrows"], {"Wood": M("lumber", finish=["lacquered"]), "Horn": M("horn"), "Leather_grip": M("leather"), "Sinew": M("sinew"), "Leather": M("leather", hollow=True), "Brass": M("brass"), "Wood_arrows": M("bamboo"), "Feather": M("feather"), "Leather_strap": M("leather")}, mount="held", setting=["battlefield", "camp"]),
            [L("Wood", wood+deco, .35), L("Horn", horn, .3), L("Leather_grip", grip, .7), L("Sinew", string+nocks, .7), L("Leather", quiver, .7), L("Brass", metal, .3, .9), L("Wood_arrows", shafts, .6), L("Feather", fl, .8), L("Leather_strap", leather, .7)])

@reg("korean/props/weapons")
def sword_ring_pommel():
    GO, GOD, ST, STD, LQ, LQ2 = "#d3a93e", "#8f7028", "#b4b9be", "#70767b", "#2b2422", "#8e2f26"
    X = -.09
    # hilt at the bottom: the dragon ring stands on the ground, blade up
    gold = [grp("ring", [cyl("o", [0, 0, 0], .095, .040, GO, axis="z", round=.3), cyl("i", [0, 0, 0], .063, .2, GO, axis="z", mode="sub"),
                         cyl("g", [0, 0, 0], .079, .2, GOD, axis="z", mode="seam", blend=.006)], at=[X, .095, 0]),
            grp("dragon", [sp("neck", [(0, -.07, 0, .018), (-.022, -.035, 0, .022), (.0, -.008, 0, .024)], GO), ball("head", [.004, .006, 0], [.064, .060, .056], GO),
                           sp("upper", [(.01, .012, 0, .022), (.052, .004, 0, .015)], GO), sp("lower", [(.006, -.018, 0, .015), (.040, -.036, 0, .010)], GO),
                           sp("horn", [(-.008, .030, 0, .012), (-.035, .052, 0, .010), (-.052, .040, 0, .008)], GO),
                           ball("eye", [.012, .018, .028], [.022]*3, "#3a2a14")], at=[X, .095, 0]),
            cyl("collar", [X, .205, 0], .038, .045, GO, round=.3), cyl("collar2", [X, .41, 0], .040, .045, GO, round=.3),
            box("guard", [X, .445, 0], [.11, .028, .062], GO, round=.4)]
    grip = [cyl("grip", [X, .31, 0], .028, .18, LQ2), ball("wire", [X, .31, 0], [.066, .014, .066], LQ2, repeat=lin(1, 7, 1, 0, .024, 0))]
    wire = [ball(f"wire{i}", [X, .238+.024*i, 0], [.064, .013, .064], GO) for i in range(0, 7, 2)]
    tip = 1.36
    ys = []
    blade = [cut_blade("blade", [(X-.033, .455), (X-.032, .70), (X-.029, 1.16), (X-.020, 1.26), (X+.029, tip)], [(X+.033, .455), (X+.032, .70), (X+.031, 1.16), (X+.031, 1.25), (X+.029, tip)], .016, ST),
             box("fuller", [X+.006, .87, .012], [.012, .74, .014], STD, mode="sub", mirror=None) if False else box("fuller", [X+.006, .85, 0], [.010, .72, .0185], STD)]
    # scabbard beside it, its mouth on the guard
    sx = .075
    def sc(y): return X+.075+(y-.44)*.055
    a, b = V(sc(.44), .44, 0), V(sc(1.35), 1.35, 0); d = (b-a)/np.linalg.norm(b-a)
    ang = math.degrees(math.atan2(-d[0], d[1])); mid = (a+b)/2; ln = float(np.linalg.norm(b-a))
    scab = [grp("body", [box("s", [0, 0, 0], [.074, ln, .040], LQ, round=.55)], at=R(mid), rotate=[0, 0, ang])]
    def bandat(n, t, h): return grp(n, [box("s", [0, 0, 0], [.090, h, .056], GO, round=.3), box("l", [0, 0, 0], [.2, .006, .2], GOD, mode="seam", blend=.005)], at=R(a+d*t), rotate=[0, 0, ang])
    gold += [bandat("throat", .03, .07), bandat("band1", .24, .045), bandat("band2", .46, .045), bandat("chape", ln-.045, .09)]
    for i, t in enumerate((.24, .46)):
        p = a+d*t+V(.062, 0, 0)
        gold.append(grp(f"loop{i}", [cyl("o", [0, 0, 0], .030, .022, GO, axis="z"), cyl("i", [0, 0, 0], .014, .1, GO, axis="z", mode="sub")], at=R(p)))
    cord = [sp("cord", [tuple(a+d*.24+V(.075, 0, 0))+(.012,), (sx+.135, .80, 0, .012), tuple(a+d*.46+V(.075, 0, 0))+(.012,)], "#a63a2b"),
            sp("tassel_cord", [tuple(a+d*.24+V(.07, -.01, .01))+(.012,), (sx+.11, .60, .02, .012)], "#a63a2b"), ball("tassel", [sx+.115, .53, .02], [.045, .13, .045], "#a63a2b")]
    low = 0
    return ("A ring-pommel sword standing on its gilt ring with a dragon head inside, wire-bound red grip and a long straight blade with a sharp point; beside it the black lacquered scabbard with gilt bands, hanging loops, cord and tassel.",
            tags("sword", ["hwandudaedo", "ring pommel sword", "dragon sword", "scabbard", "korean sword"], {"Metal_gilt": M("bronze", finish=["gilded"]), "Silk": M("silk"), "Metal": M("steel"), "Wood": M("lumber", finish=["lacquered"], hollow=True), "Silk_cord": M("silk")}, mount="held", setting=["battlefield", "palace"]),
            [L("Metal_gilt", gold+wire, .25, .85), L("Silk", grip[:1], .7), L("Metal", blade, .25, .9), L("Wood", scab, .25), L("Silk_cord", cord, .7)])

@reg("korean/props/weapons")
def polearm_woldo():
    ST, STD, GO, GOD, RS, RSD = "#aeb4ba", "#666d74", "#c39a3c", "#8d6c2a", "#8e3324", "#5c1f16"
    Y0 = 1.62
    shaft = [cyl("shaft", [0, .86, 0], .037, 1.60, RS), box("ringline", [0, 1.0, 0], [.2, .016, .2], RSD, mode="seam", blend=.012, repeat=lin(1, 5, 1, 0, .13, 0))]
    wrap = [cyl("wrap", [0, .72, 0], .044, .36, "#2b2422"), box("turns", [0, .72, 0], [.2, .012, .2], "#6a5a50", mode="seam", blend=.008, repeat=lin(1, 8, 1, 0, .042, 0))]
    iron = [cyl("butt", [0, .12, 0], .050, .10, "#565a5f", round=.3), lathe("spike", [0, .04, 0], [[.001, -.04], [.040, .035]], "#565a5f")]
    gold = [cyl("ferrule", [0, .90, 0], .048, .04, GO), cyl("ferrule2", [0, .54, 0], .048, .04, GO), cyl("socket", [0, 1.60, 0], .056, .12, GO, round=.2)]
    # dragon mouth gripping the blade root
    gold += [ball("head", [0, 1.71, 0], [.17, .14, .11], GO),
             sp("jaw_l", [(-.04, 1.73, 0, .046), (-.09, 1.81, 0, .030), (-.14, 1.83, 0, .022)], GO), sp("jaw_r", [(.04, 1.73, 0, .046), (.085, 1.80, 0, .030), (.075, 1.87, 0, .020)], GO),
             sp("horn_l", [(-.07, 1.71, 0, .026), (-.14, 1.68, 0, .020), (-.17, 1.61, 0, .012)], GO), sp("horn_r", [(.07, 1.71, 0, .026), (.14, 1.68, 0, .020), (.17, 1.61, 0, .012)], GO),
             ball("eye_hole", [.047, 1.73, .052], [.05, .044, .04], GOD, mode="sub", mirror="x"), ball("eye", [.045, 1.73, .046], [.032]*3, "#2b1a10", mirror="x"),
             box("nose", [0, 1.665, .05], [.05, .02, .03], GOD, mode="sub")]
    # the crescent blade: belly to the right, the point curling back, a hooked notch and spike on the back
    Lx = [(-.035, 1.75), (-.050, 1.90), (-.060, 2.02), (-.045, 2.10), (-.070, 2.16), (-.060, 2.26), (-.055, 2.34), (-.075, 2.39), (-.175, 2.42)]
    Rx = [(.040, 1.75), (.085, 1.90), (.150, 2.02), (.175, 2.10), (.195, 2.16), (.185, 2.26), (.130, 2.34), (.050, 2.39), (-.175, 2.42)]
    Lx = [(x*1.3, y) for x, y in Lx]; Rx = [(x*1.3, y) for x, y in Rx]
    blade = [cut_blade("blade", Lx, Rx, .030, ST),
             quad("back_spike", [(-.065, 2.11), (-.22, 2.18), (-.245, 2.23), (-.075, 2.19)], .026, ST),
             sp("spine", [(x+.035, y, 0, .020) for x, y in Lx[1:7]], STD)]
    ring_ = [grp("ring", [cyl("o", [-.26, 2.20, 0], .036, .022, GO, axis="z"), cyl("i", [-.26, 2.20, 0], .016, .1, GO, axis="z", mode="sub")])]
    tass = [sp(f"tas{i}", [(x*.06, 1.56, z*.06, .022), (x*.12, 1.46, z*.12, .030), (x*.13, 1.33, z*.13, .016)], "#b3362a") for i, (x, z) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, -.7), (-.7, .7), (.7, -.7)))]
    tass.append(cyl("knot", [0, 1.56, 0], .068, .05, "#8e2a20", round=.6))
    return ("A tall crescent polearm: a red lacquered shaft with a wrapped grip and iron butt, a red tassel, a gilt dragon head whose open jaws hold the broad curved blade with a back hook, ring and spine ridge.",
            tags("polearm", ["woldo", "glaive", "guandao", "halberd", "moon blade"], {"Wood": M("lumber", finish=["lacquered"]), "Cloth": M("cloth"), "Iron": M("iron"), "Brass": M("brass"), "Steel": M("steel"), "Silk": M("silk")}, mount="held", setting=["battlefield", "palace"]),
            [L("Wood", shaft, .3), L("Cloth", wrap, .85), L("Iron", iron, .5, .8), L("Brass", gold+ring_, .3, .9), L("Steel", blade, .25, .9), L("Silk", tass, .7)])

@reg("korean/props/food")
def table_feast():
    W1, W1L, W1D = "#7a3f24", "#96522e", "#4a2416"
    BR, BRD, WH, CE = "#c9a24e", "#8d6c2a", "#efe9da", "#9ec4aa"
    H = .26
    wood = [box("top", [0, H, 0], [.90, .045, .62], W1L, round=.15), box("rim", [0, H+.03, 0], [.90, .03, .62], W1, round=.15), box("tray", [0, H+.045, 0], [.84, .04, .56], W1D, mode="sub"),
            box("apron", [0, H-.05, 0], [.76, .07, .50], W1), box("apron_cut", [0, H-.09, 0], [.54, .08, .7], W1D, mode="sub", round=.6), box("apron_cut2", [0, H-.09, 0], [1.0, .08, .30], W1D, mode="sub", round=.6)]
    for s in (1, -1):
        for t in (1, -1):
            wood.append(sp(f"leg{s}{t}", [(s*.36, H-.02, t*.23, .040), (s*.40, H-.11, t*.26, .032), (s*.35, .08, t*.22, .028), (s*.40, .026, t*.26, .034)], W1))
    wood += [box("runner", [.38, .075, 0], [.04, .035, .48], W1, mirror="x")]
    Y = H+.026
    def bowl(n, x, z, r, h, c, rim=None): return grp(n, [lathe("o", [0, 0, 0], [[r*.55, 0], [r*.62, h*.12], [r*.90, h*.45], [r, h]], c), ball("in", [0, h*1.05, 0], [1.78*r, 1.5*h, 1.78*r], rim or c, mode="sub")], at=[x, Y, z])
    brass = [bowl("rice_bowl", -.17, .12, .095, .09, BR), bowl("soup_bowl", .08, .13, .11, .085, BR),
             grp("lid", [lathe("l", [0, 0, 0], [[.085, 0], [.075, .018], [.04, .032], [.001, .036]], BR), ball("knob", [0, .045, 0], [.035, .028, .035], BR)], at=[-.34, Y, .17])]
    brass += [grp("spoon", [ball("bowl", [0, .008, .14], [.058, .018, .080], BR), ball("hollow", [0, .020, .14], [.040, .016, .060], BRD, mode="sub"), rod("handle", (0, .012, .11), (0, .012, -.09), .010, BR)], at=[.245, Y, .08]),
              rod("chop1", (.305, Y+.012, -.02), (.305, Y+.012, .24), .009, BR), rod("chop2", (.335, Y+.012, -.02), (.335, Y+.012, .24), .009, BR)]
    rice = [ball("mound", [-.17, Y+.075, .12], [.165, .105, .165], WH)]+[ball(f"grain{i}", [-.17+.052*math.cos(i*1.26), Y+.112, .12+.052*math.sin(i*1.26)], [.04, .03, .03], WH) for i in range(5)]
    dishes, food = [], []
    pos = [(-.30, -.09), (-.10, -.14), (.11, -.14), (.31, -.09)]
    for i, (x, z) in enumerate(pos): dishes.append(bowl(f"dish{i}", x, z, .085, .045, CE))
    rn = random.Random(5)
    for i in range(7):                                             # kimchi
        a = i*.9; rr = .0 if i == 0 else .038
        food.append(box(f"kimchi{i}", [-.30+rr*math.cos(a), Y+.040+(.022 if i < 3 else 0), -.09+rr*math.sin(a)], [.052, .030, .034], "#c23c22" if i % 3 else "#e3d9a0", round=.6, rotate=[rn.uniform(-20, 20), rn.uniform(0, 180), 0]))
    for i in range(9):                                             # greens
        a = i*.75; food.append(sp(f"green{i}", [(-.10+.045*math.cos(a), Y+.035, -.14+.045*math.sin(a), .012), (-.10, Y+.075+.004*(i % 3), -.14, .013), (-.10-.035*math.cos(a+.6), Y+.040, -.14-.035*math.sin(a+.6), .011)], "#4f7d36" if i % 2 else "#6f9a44"))
    food += [box(f"tofu{i}", [.11+dx, Y+.048, -.14], [.034, .040, .082], "#eee4c4", round=.2, rotate=[0, 12, 14]) for i, dx in enumerate((-.042, 0, .042))]
    food += [box(f"sear{i}", [.11+dx, Y+.072, -.14], [.028, .010, .076], "#c8842f", round=.3, rotate=[0, 12, 14]) for i, dx in enumerate((-.047, -.005, .037))]
    food += [ball(f"root{i}", [.31+x, Y+y, -.09+z], [.045, .032, .045], "#7a4522") for i, (x, y, z) in enumerate(((-.03, .04, 0), (.025, .04, .025), (.025, .04, -.028), (0, .065, 0)))]
    plate = bowl("fish_plate", .0, .0, .001, .001, CE)
    dishes.append(box("fishdish", [-.0, Y+.008, .005], [.30, .018, .115], CE, round=.5))
    fish = [ball("body", [-.015, Y+.040, .005], [.21, .048, .072], "#b8813c"), poly("tail", [(.07, .0), (.13, -.038), (.115, 0), (.13, .038)], .016, "#8a5a28"),
            ball("eye", [-.085, Y+.058, .02], [.022]*3, DARK), box("score", [-.02, Y+.065, .005], [.010, .02, .1], "#7a4a1e", mode="sub", rotate=[0, 30, 0], repeat=lin(3, 1, 1, .035))]
    fish[1] = grp("tail", [box("t", [.11, Y+.040, .005], [.07, .022, .08], "#8a5a28"), box("v", [.155, Y+.04, .005], [.05, .1, .05], "#8a5a28", mode="sub", rotate=[0, 45, 0])])
    return ("A low set table with curved tiger legs and a raised rim: a heaped brass rice bowl with its lid beside it, a soup bowl, four celadon side dishes of kimchi, greens, fried tofu and roots, a fish, a spoon and chopsticks.",
            tags("table", ["meal table", "soban", "korean food", "dinner", "banchan"], {"Wood": M("lumber", finish=["lacquered"]), "Brass": M("brass", hollow=True), "Porcelain": M("porcelain", hollow=True), "Rice": M("rice"), "Vegetable": M("vegetable"), "Fish": M("fish_flesh")}, setting=["home", "kitchen"], sockets={"soup": {"for": "stew", "at": [.08, round(Y+.065, 3), .13], "size": .17}}),
            [L("Wood", wood, .3), L("Brass", brass, .25, .9), L("Porcelain", dishes, .25), L("Rice", rice, .9), L("Vegetable", food, .6), L("Fish", fish, .4)])

@reg("korean/props/toys")
def kite_shield():
    PA, RD_, BU, YE, BA, WD, TW = "#efe6cf", "#c0392b", "#2f5f9a", "#dfae33", "#a8894a", "#8a5a36", "#d9cda8"
    X, W2, H2, CY = -.10, .20, .275, .29
    paper = [box("sheet", [X, CY, 0], [2*W2, 2*H2, .016], PA), cyl("hole", [X, CY-.005, 0], .098, .1, PA, axis="z", mode="sub")]
    def patch(n, pts, c): return quad(n, [(X+a, CY+b) for a, b in pts], .008, c, z=.011)
    paint = [cyl("sun", [X, CY+.175, .011], .058, .008, RD_, axis="z"),
             patch("tri_b", [(-.20, -.275), (-.012, -.275), (-.20, -.085)], BU), patch("tri_r", [(.20, -.275), (.012, -.275), (.20, -.085)], RD_),
             patch("tri_y", [(-.11, -.275), (.11, -.275), (0, -.155)], YE),
             patch("sh_l", [(-.20, .275), (-.09, .275), (-.20, .16)], BU), patch("sh_r", [(.20, .275), (.09, .275), (.20, .16)], RD_),
             grp("hole_ring", [cyl("o", [X, CY-.005, .011], .122, .008, BU, axis="z"), cyl("i", [X, CY-.005, .011], .100, .1, BU, axis="z", mode="sub")])]
    spars = [rod("top", (X-W2-.012, CY+H2-.006, .014), (X+W2+.012, CY+H2-.006, .014), .012, BA),
             rod("d1", (X-W2, CY-H2, -.012), (X+W2, CY+H2, -.012), .009, BA), rod("d2", (X+W2, CY-H2, -.012), (X-W2, CY+H2, -.012), .009, BA),
             rod("v", (X, CY+.093, -.014), (X, CY+H2, -.014), .009, BA), rod("v2", (X, CY-H2, -.014), (X, CY-.103, -.014), .009, BA),
             rod("vf", (X, CY+.095, .018), (X, CY+H2, .018), .008, BA), rod("h", (X-W2, CY-.005, -.014), (X-.10, CY-.005, -.014), .009, BA), rod("h2", (X+.10, CY-.005, -.014), (X+W2, CY-.005, -.014), .009, BA)]
    # square frame reel on its handle, standing beside the kite
    rx, ry, rz = .255, .20, .03
    reel = []
    for s in (1, -1):
        for t in (1, -1): reel.append(box(f"bar{s}{t}", [rx+s*.062, ry, rz+t*.062], [.022, .19, .022], WD, round=.2))
        reel.append(grp(f"end{s}", [box("a", [0, 0, 0], [.17, .022, .030], WD, rotate=[0, 45, 0]), box("b", [0, 0, 0], [.17, .022, .030], WD, rotate=[0, -45, 0])], at=[rx, ry+s*.095, rz]))
    reel += [cyl("axle", [rx, ry, rz], .016, .36, WD), cyl("grip", [rx, .045, rz], .026, .09, "#5a3822", round=.3)]
    thread = [cyl("wound", [rx, ry, rz], .072, .12, TW, round=.35), box("lines", [rx, ry, rz], [.3, .007, .3], "#b8a878", mode="seam", blend=.006, repeat=lin(1, 7, 1, 0, .017, 0))]
    knot_ = (X+.03, CY+.03, .10)
    string = [rod(n, p, knot_, .006, TW) for n, p in (("bridle_a", (X-.19, CY+.26, .015)), ("bridle_b", (X+.19, CY+.26, .015)), ("bridle_c", (X, CY-.12, .012)))]
    string += [rod("line_a", knot_, (.12, .17, .14), .006, TW), rod("line_b", (.12, .17, .14), (rx-.03, ry-.02, rz+.07), .006, TW), ball("knot", list(knot_), [.02]*3, TW), ball("bend", [.12, .17, .14], [.014]*3, TW)]
    return ("A rectangular shield kite with its round hole, painted with a red sun, blue and red corners and a blue ring, on bamboo spars with a bridle; the line runs to a square wooden reel standing on its handle.",
            tags("kite", ["shield kite", "bangpae yeon", "kite reel", "toy kite", "flying kite"], {"Paper": M("paper"), "Paper_painted": M("paper", finish=["painted"]), "Bamboo": M("bamboo"), "Wood": M("lumber"), "Silk": M("silk")}, setting=["home", "village"], scale=1),
            [L("Paper", paper, .9), L("Paper_painted", paint, .85), L("Bamboo", spars, .6), L("Wood", reel, .6), L("Silk", thread+string, .6)])

@reg("korean/props/monuments")
def pole_village_guardian():
    W1, W1L, W1D, IN = "#8a5c34", "#a8763f", "#4a2c18", "#2b1c12"
    EW, TE, RD_, BK = "#eee3c4", "#eee3c4", "#a63a2b", "#2b2b2b"
    def pole(n, x, H, r, hat, female, yaw):
        hy = H-.62
        body = [lathe("trunk", [0, H/2, 0], [[r*1.16, -H/2], [r*1.02, -H/2+.25], [r*.92, -H*.1], [r, H*.12], [r*1.12, H*.22], [r*1.14, H*.36], [r*.92, H*.42], [r*.72, H*.455]], W1),
                box("face_flat", [0, hy-.03, r*1.75], [1, .90, 2*r], W1L, mode="sub"),
                box("chin_band", [0, hy-.53, 0], [1, .035, 1], W1D, mode="sub") if False else box("band", [0, hy-.55, 0], [1, .025, 1], W1D, mode="seam", blend=.022, repeat=lin(1, 2, 1, 0, .09, 0))]
        zf = r*.78
        face = [sp("brow", [(.02, hy+.17, zf+.02, .040), (.09, hy+.24, zf+.035, .046), (.17, hy+.20, zf-.04, .022)], W1D, mirror="x"),
                ball("socket", [.085, hy+.115, zf+.03], [.15, .14, .09], IN, mode="sub", mirror="x"),
                sp("nose", [(0, hy+.17, zf+.01, .030), (0, hy+.02, zf+.075, .052), (0, hy-.035, zf+.09, .060)], W1L),
                ball("wing", [.050, hy-.04, zf+.055], [.085, .075, .09], W1L, mirror="x"), ball("nostril", [.042, hy-.07, zf+.10], [.040]*3, IN, mode="sub", mirror="x"),
                box("mouth", [0, hy-.175, zf+.04], [.28, .11, .13], IN, mode="sub", round=.35),
                sp("lip_t", [(-.16, hy-.10, zf-.01, .022), (-.07, hy-.11, zf+.04, .028), (0, hy-.10, zf+.045, .024), (.07, hy-.11, zf+.04, .028), (.16, hy-.10, zf-.01, .022)], W1L if not female else RD_),
                sp("lip_b", [(-.16, hy-.11, zf-.01, .022), (-.07, hy-.245, zf+.035, .030), (.07, hy-.245, zf+.035, .030), (.16, hy-.11, zf-.01, .022)], W1L if not female else RD_),
                ball("cheek", [.13, hy-.02, zf-.02], [.11, .12, .09], W1L, mirror="x", blend=.03)]
        eyes = [ball("eye", [.085, hy+.115, zf+.012], [.12, .115, .09], EW, mirror="x")]
        pupils = [ball("pupil", [.080, hy+.11, zf+.052], [.05, .05, .030], BK, mirror="x")]
        teeth = [box("t_up", [0, hy-.140, zf+.008], [.044, .050, .04], TE, round=.25, repeat=lin(4, 1, 1, .052)), box("t_dn", [0, hy-.208, zf+.002], [.044, .046, .04], TE, round=.25, repeat=lin(3, 1, 1, .058))]
        extra = []
        if female: extra += [cyl("dot", [.14, hy-.03, zf+.02], .030, .03, RD_, axis="z", mirror="x"), cyl("dot_f", [0, hy+.245, zf+.03], .028, .04, RD_, axis="z")]
        else: extra += [sp("beard", [(x, hy-.27, zf-.005, .024), (x*1.15, hy-.37, zf-.01, .020), (x*1.1, hy-.46, zf-.04, .010)], W1D) for x in (-.07, 0, .07)]
        # carved hats
        yt = H-.165
        if hat == "official":
            cap = [cyl("rim", [0, yt, 0], r*1.18, .075, BK, round=.3), box("crown", [0, yt+.13, 0], [r*1.35, .20, r*1.25], BK, round=.5), box("wing", [r*1.22, yt+.09, -.03], [.20, .06, .035], BK, round=.5, mirror="x"), cyl("hb", [0, yt+.05, 0], r*.75, .03, RD_)]
        else:
            cap = [cyl("rim", [0, yt, 0], r*1.45, .055, W1D, round=.3), lathe("cone", [0, yt+.11, 0], [[r*1.1, -.09], [r*.75, .02], [r*.35, .09], [.001, .11]], W1D), ball("bead", [0, yt+.235, 0], [.09]*3, RD_)]
        out = [body+face, eyes, pupils+[], teeth, extra, cap]
        return [grp(f"{n}{i}", g, at=[x, 0, 0], rotate=[0, yaw, 0]) for i, g in enumerate(out)]
    a = pole("m", -.36, 2.55, .215, "official", False, 9); b = pole("f", .36, 2.30, .195, "cone", True, -11)
    stones = []
    rn = random.Random(8)
    for i, (x, z, s) in enumerate(((-.36, .24, .24), (-.60, .06, .26), (-.14, .14, .19), (.36, .23, .22), (.60, .02, .24), (.10, -.05, .26), (-.45, -.22, .25), (.40, -.22, .26))):
        stones.append(chunk(f"stone{i}", (x, s*.30, z), (s*1.15, s*.68, s), "#8f8d84", rn, cuts=7, rot=rn.uniform(0, 90)))
    mats = {"Wood": M("log", finish=["carved"]), "Wood_eyes": M("lumber", finish=["painted"]), "Wood_pupils": M("lumber", finish=["painted"]), "Wood_teeth": M("lumber", finish=["painted"]), "Wood_paint": M("lumber", finish=["painted"]), "Wood_hats": M("lumber", finish=["carved", "painted"]), "Stone": M("granite")}
    return ("A pair of jangseung village guardians: tapered logs carved with heavy brows, bulging white eyes, broad noses and wide toothy grins, one with an official's winged hat and beard, one with a pointed hat and red dots, stones heaped at their feet.",
            tags("totem", ["jangseung", "village guardian", "guardian pole", "carved post", "spirit post"], mats, setting=["village", "road"]),
            [L("Wood", [a[0], b[0]], .75), L("Wood_eyes", [a[1], b[1]], .5), L("Wood_pupils", [a[2], b[2]], .4), L("Wood_teeth", [a[3], b[3]], .5), L("Wood_paint", [a[4], b[4]], .6), L("Wood_hats", [a[5], b[5]], .55), L("Stone", stones, .9)])

@reg("korean/props/garden")
def well_stone():
    ST = ["#98958b", "#8b887e", "#a3a095"]; W1, W1D, RP = "#7a4a2c", "#4a2f20", "#c2a36a"
    rn = random.Random(3); stones = []
    H, Ri = .56, .36
    for j in range(2):
        y = .14+j*.245
        for i, (x, z, w, d) in enumerate(((0, .45, .72 if j else 1.06, .17), (0, -.45, .72 if j else 1.06, .17), (.45, 0, .17, 1.06 if j else .72), (-.45, 0, .17, 1.06 if j else .72))):
            stones.append(box(f"block{j}{i}", [x, y, z], [w, .235, d], ST[(i+j) % 3], round=.16))
            if (w > .9 or d > .9): pass
    stones += [box(f"cap{i}", [x, .60, z], [w, .095, d], "#aeaba0", round=.2) for i, (x, z, w, d) in enumerate(((0, .45, .78, .23), (0, -.45, .78, .23), (.45, 0, .23, 1.12), (-.45, 0, .23, 1.12)))]
    stones += [box("chip", [.56, .655, .50], [.10, .07, .10], ST[1], mode="sub", rotate=[30, 30, 20])]
    stones += [chunk(f"flag{i}", (x, .025, z), (w, .06, d), ST[i % 3], rn, cuts=5, round_=.4) for i, (x, z, w, d) in enumerate(((.0, .66, .50, .28), (.55, .55, .34, .30), (-.58, .50, .36, .32)))]
    wood = [box("post", [.63, .80, 0], [.11, 1.60, .11], W1, bevel=.1, mirror="x"), box("beam", [0, 1.52, 0], [1.56, .11, .12], W1, bevel=.1),
            box("brace", [.50, 1.38, 0], [.30, .065, .065], W1D, rotate=[0, 0, 45], mirror="x"), box("foot", [.63, .045, 0], [.17, .09, .46], W1D, bevel=.2, mirror="x"),
            box("roof_a", [0, 1.70, .13], [1.72, .045, .34], W1D, rotate=[28, 0, 0]), box("roof_b", [0, 1.70, -.13], [1.72, .045, .34], W1D, rotate=[-28, 0, 0]),
            box("ridge", [0, 1.79, 0], [1.76, .07, .09], W1, round=.3), box("gable", [.63, 1.66, 0], [.08, .18, .10], W1, mirror="x")]
    wheel = [grp("wheel", [cyl("o", [0, 0, 0], .115, .06, W1D, axis="z", round=.2), cyl("g", [0, 0, 0], .2, .028, W1D, axis="z", mode="sub") if False else grp("groove", [cyl("o", [0, 0, 0], .2, .026, W1D, axis="z"), cyl("i", [0, 0, 0], .09, .1, W1D, axis="z", mode="sub")], mode="sub"),
                           cyl("axle", [0, 0, 0], .022, .13, "#565a5f", axis="z")], at=[0, 1.35, 0]),
             box("hanger", [0, 1.42, .052], [.035, .17, .02], "#565a5f", mirror="z")]
    rope = [sp("rope_l", [(-.098, 1.35, 0, .016), (-.10, 1.12, 0, .016), (-.10, .96, 0, .016)], RP), sp("rope_over", arc_pts(0, 1.35, .098, 180, 0, .016), RP),
            sp("rope_r", [(.098, 1.35, 0, .016), (.30, 1.0, .10, .016), (.55, .70, .30, .016), (.60, .66, .40, .016)], RP),
            grp("coil", [cyl("o", [0, 0, 0], .095, .032, RP, round=.7), cyl("i", [0, 0, 0], .045, .1, RP, mode="sub")], at=[.52, .665, .42], repeat=lin(1, 2, 1, 0, .028, 0))]
    bx, by = -.10, .72
    bucket = [grp("bucket", [lathe("o", [0, 0, 0], [[.10, 0], [.125, .20]], "#9c6c44"), lathe("i", [0, .02, 0], [[.082, 0], [.108, .20]], W1D, mode="sub"),
                             box("stave", [0, .1, 0], [.010, .3, .4], W1D, mode="seam", blend=.008), box("stave2", [0, .1, 0], [.4, .3, .010], W1D, mode="seam", blend=.008)], at=[bx, by, 0])]
    iron = [grp(f"hoop{i}", [cyl("o", [0, 0, 0], r+.008, .025, "#565a5f"), cyl("i", [0, 0, 0], r-.012, .1, "#565a5f", mode="sub")], at=[bx, by+y, 0]) for i, (y, r) in enumerate(((.04, .105), (.16, .12)))]
    iron.append(sp("bail", [(bx-.12, by+.18, 0, .012), (bx-.09, by+.25, 0, .012), (bx, by+.27, 0, .012), (bx+.09, by+.25, 0, .012), (bx+.12, by+.18, 0, .012)], "#565a5f"))
    rope.append(ball("knot", [bx, by+.28, 0], [.055, .065, .055], RP))
    return ("A square village well of two courses of granite blocks with a capped curb and flagstones, a timber frame with a small plank roof, a pulley wheel, a rope coiled on the curb and an empty hooped bucket hanging over the shaft.",
            tags("well", ["water well", "village well", "stone well", "wishing well"], {"Stone": M("granite"), "Wood": M("lumber"), "Wood_wheel": M("lumber"), "Rope": M("rope"), "Wood_bucket": M("lumber"), "Iron": M("iron")}, setting=["village", "garden"],
                 sockets={"water": {"for": "water", "at": [0, .30, 0], "size": .70}},
                 parts={"wheel": {"layers": ["Wood_wheel"], "joint": "spin", "pivot": [0, 1.35, 0], "axis": [0, 0, 1]}, "bucket": {"layers": ["Wood_bucket", "Iron"], "joint": "loose"}}),
            [L("Stone", stones, .9), L("Wood", wood, .75), L("Wood_wheel", wheel, .6), L("Rope", rope, .9), L("Wood_bucket", bucket, .7), L("Iron", iron, .45, .8)])

def arc_pts(cx, cy, r, a0, a1, tr, n=7): return [(cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a)), 0, tr) for a in np.linspace(a0, a1, n)]

@reg("korean/props/travel")
def carrier_jige():
    W1, W1D, STR, STD, LOG, END = "#9a6c3e", "#6a4526", "#cdb06a", "#a2823f", "#6e4b32", "#d0a970"
    frame_ = []
    for s in (1, -1):
        frame_.append(sp(f"pole{s}", [(s*.29, .02, 0, .042), (s*.23, .45, 0, .038), (s*.16, .90, 0, .032), (s*.09, 1.30, 0, .026)], W1))
        frame_.append(sp(f"prong{s}", [(s*.24, .36, .0, .036), (s*.24, .47, .14, .032), (s*.25, .55, .34, .028), (s*.26, .66, .44, .022)], W1))
    frame_ += [rod(f"cross{i}", (-w, y, 0), (w, y, 0), .024, W1D) for i, (w, y) in enumerate(((.27, .20), (.21, .60), (.16, .90), (.12, 1.12)))]
    frame_ += [sp("prop", [(0, .02, .58, .030), (0, .40, .30, .028), (0, .60, .15, .026)], W1D), sp("fork_l", [(0, .59, .155, .024), (-.06, .67, .12, .018)], W1D), sp("fork_r", [(0, .59, .155, .024), (.06, .67, .12, .018)], W1D),
               rod("seat_bar", (-.25, .50, .22), (.25, .50, .22), .024, W1D), rod("low_bar", (-.22, .64, .13), (.22, .64, .13), .022, W1D)]
    straw = [box("pad", [0, .72, -.045], [.34, .30, .07], STR, round=.6), box("weave", [0, .72, -.045], [.5, .012, .2], STD, mode="seam", blend=.011, repeat=lin(1, 6, 1, 0, .048, 0))]
    for s in (1, -1):
        straw.append(sp(f"strap{s}", [(s*.11, 1.10, -.02, .022), (s*.15, .96, -.15, .024), (s*.19, .66, -.17, .024), (s*.22, .42, -.10, .022), (s*.245, .24, -.01, .022)], STR))
    logs, ends = [], []
    for i, (y, z, r) in enumerate(((.585, .12, .062), (.615, .245, .066), (.64, .365, .058), (.695, .14, .064), (.73, .27, .070), (.755, .385, .052), (.81, .08, .058), (.84, .19, .066), (.855, .31, .058), (.95, .10, .060), (.965, .22, .056), (1.055, .12, .050))):
        dx = ((i*37) % 7-3)*.012; tilt = ((i*53) % 5-2)*.012; ln = .70+((i*29) % 5)*.028
        a, b = V(-ln/2+dx, y-tilt, z), V(ln/2+dx, y+tilt, z); d = (b-a)/np.linalg.norm(b-a)
        logs.append(rod(f"log{i}", a, b, r, LOG if i % 3 else "#80593a", round=.1))
        for s, p in ((1, b), (-1, a)):
            ends.append(rod(f"end{i}_{s}", p-d*s*.012, p+d*s*.008, r*.78, END))
    for x in (-.20, .20):
        for t in (0,):
            straw.append(sp(f"tie{int(x*10)}", [(x, .56, .03, .016), (x, .57, .22, .016), (x, .62, .43, .016), (x, .76, .45, .016), (x, .90, .36, .016), (x, 1.03, .24, .016), (x, 1.115, .12, .016), (x, 1.04, .0, .016), (x*.9, .95, -.02, .016)], STD))
    return ("A Korean A-frame carrier: two tapering forked poles with crossbars and two long prongs, a plaited straw back pad and shoulder straps, a heavy stack of split firewood tied on, propped by a forked stick.",
            tags("backpack", ["jige", "a-frame carrier", "firewood carrier", "porter frame", "pack frame"], {"Wood": M("lumber"), "Straw": M("straw"), "Log": M("log"), "Wood_ends": M("lumber")}, setting=["village", "forest"]),
            [L("Wood", frame_, .75), L("Straw", straw, .95), L("Log", logs, .9), L("Wood_ends", ends, .8)])

# ================================================================ NATIVE AMERICAN
@reg("native_american/props/workshop")
def loom_upright():
    WD, WDD, WDL = "#9a6236", "#5c3b22", "#bd8a52"
    R_, K, C, GY = "#a63a2b", "#2b2b2b", "#e8dcc0", "#8a857c"
    X = .74
    wood = []
    for s in (1, -1):
        wood += [sp(f"post{s}", [(s*X, .02, 0, .060), (s*(X+.012), .9, 0, .052), (s*(X-.006), 1.96, 0, .048)], WD),
                 box(f"foot{s}", [s*X, .05, 0], [.16, .10, .66], WDD, bevel=.3), sp(f"brace{s}", [(s*X, .36, .02, .030), (s*X, .08, .27, .030)], WDD), sp(f"brace_b{s}", [(s*X, .36, -.02, .030), (s*X, .08, -.27, .030)], WDD)]
    wood += [rod("top", (-.90, 1.90, 0), (.90, 1.90, 0), .048, WD, round=.3), rod("bottom", (-.84, .20, 0), (.84, .20, 0), .042, WD, round=.3),
             rod("bar_up", (-.60, 1.73, .035), (.60, 1.73, .035), .028, WDL, round=.3), rod("bar_low", (-.60, .31, .035), (.60, .31, .035), .028, WDL, round=.3),
             rod("heddle", (-.64, 1.20, .075), (.64, 1.20, .075), .022, WDL, round=.3), rod("shed", (-.62, 1.40, .06), (.62, 1.40, .06), .026, WDL, round=.3)]
    lash = [sp("lace_top", [(-.57+i*.095, 1.89 if i % 2 == 0 else 1.73, .048 if i % 2 == 0 else .05, .011) for i in range(13)], "#c9ab74"),
            sp("lace_bot", [(-.57+i*.095, .20 if i % 2 == 0 else .31, .048 if i % 2 == 0 else .05, .011) for i in range(13)], "#c9ab74")]
    lash += [grp(f"wrap{s}", [cyl("w", [0, 0, 0], .070, .030, "#c9ab74", round=.6, repeat=lin(1, 3, 1, 0, .033, 0))], at=[s*(X-.004), 1.90, 0]) for s in (1, -1)]
    warp = [rod(f"warp{i}", (x, .31, .035), (x, 1.73, .035), .010, "#e2d6b8") for i, x in enumerate(np.linspace(-.55, .55, 19))]
    # half-woven rug with stepped diamonds
    y0, y1 = .31, 1.06
    rug = [box("ground", [0, (y0+y1)/2, .040], [1.16, y1-y0, .040], R_)]
    zf = .062
    def bar(n, x, y, w, h, c, d=0): return box(n, [x, y, zf+d], [w, h, .010], c)
    k, c_, g = [], [], []
    k += [bar("b0", 0, .335, 1.16, .045, K), bar("b1", 0, 1.035, 1.16, .045, K)]
    c_ += [bar("c0", 0, .385, 1.16, .040, C), bar("c1", 0, .985, 1.16, .040, C)]
    def diamond(n, x, y, levels, w, h, c, out, d):
        for i in range(levels):
            ww = w*(levels-i)/levels
            for s in ((1,) if i == 0 else (1, -1)): out.append(bar(f"{n}{i}{s}", x, y+s*i*h, ww, h+.002, c, d))
    diamond("big_k", 0, .685, 5, .50, .055, K, k, 0); diamond("big_c", 0, .685, 3, .28, .052, C, c_, .006)
    g.append(bar("core", 0, .685, .08, .09, GY, .012))
    for s in (1, -1):
        diamond(f"side_c{s}", s*.405, .685, 4, .25, .050, C, c_, 0); diamond(f"side_k{s}", s*.405, .685, 2, .10, .048, K, k, .006)
        for i in range(6): g.append(bar(f"tooth{s}{i}", s*(.215+.028*(i % 2)), .465+i*.085, .05, .06, GY))
    comb = [grp("comb", [box("back", [0, .085, 0], [.085, .14, .032], WDL, round=.2), box("tooth", [0, -.02, 0], [.014, .10, .026], WDL, repeat=lin(4, 1, 1, .024)), cyl("hole", [0, .11, 0], .020, .1, WDD, axis="z", mode="sub")], at=[.24, 1.11, .09], rotate=[0, 0, -12])]
    batten = [box("batten", [-.06, 1.135, .075], [1.34, .065, .022], WDD, round=.45, rotate=[0, 0, 1.5])]
    shuttle = [box("stick", [-.28, 1.085, .082], [.36, .030, .024], WDL, round=.3), ball("yarn", [-.28, 1.085, .09], [.19, .075, .055], K), rod("tail", (-.28, 1.08, .09), (-.18, .99, .07), .012, K)]
    yarn = [ball(f"ball{i}", [x, .075, z], [.17, .15, .17], c) for i, (x, z, c) in enumerate(((.40, .22, R_), (.24, .26, C)))]+[sp("strand", [(.40, .09, .22, .016), (.32, .03, .26, .014), (.24, .08, .26, .016)], R_), sp("lead", [(.40, .09, .22, .016), (.58, .035, .12, .014), (X, .05, .10, .016)], R_)]
    mats = {"Wood": M("lumber"), "Rope": M("sinew"), "Wool_red": M("wool"), "Wool_black": M("wool"), "Wool_cream": M("wool"), "Wool_grey": M("wool"), "Wood_tools": M("lumber"), "Wool_balls": M("wool")}
    return ("An upright rug loom: two braced posts and two beams, lashed inner bars, cream warps, a half-woven red rug with stepped black, cream and grey diamonds, batten, comb, shuttle and yarn balls.",
            tags("loom", ["rug loom", "weaving loom", "navajo loom", "weaving frame", "blanket loom"], mats, setting=["home", "workshop", "village"]),
            [L("Wood", wood, .75), L("Rope", lash+warp, .85), L("Wool_red", rug, .95), L("Wool_black", k+shuttle[1:], .95), L("Wool_cream", c_, .95), L("Wool_grey", g, .95), L("Wood_tools", comb+batten+shuttle[:1], .6), L("Wool_balls", yarn, .95)][0:])

@reg("native_american/props/clothing")
def bonnet_feather():
    WH, TIP, RD_, BL, YE, LE, WD = "#f1ead9", "#3a2a1e", "#b23a2c", "#2f6f96", "#d9a532", "#c9a05e", "#8a5a36"
    cy = .93
    fw, ft, qu, tu = [], [], [], []
    def place(n, root, direction, ln, w, turn=0):
        d = V(*direction); d /= np.linalg.norm(d)
        rotm = aim(d)
        outline = lambda c, y0, y1, wd, th: grp("b", [ball("v", [0, (y0+y1)/2, 0], [wd, y1-y0, th], c)])
        fw.append(grp(n, [ball("vane", [0, ln*.52, 0], [w, ln*.96, .024], WH), box("cut", [0, ln*.90, 0], [w*2, ln*.28, .2], WH, mode="sub"),
                          box("notch", [w*.45, ln*.55, 0], [w*.45, .012, .2], WH, mode="sub", rotate=[0, 0, 35])], at=R(root), rotate=rotm))
        ft.append(grp("t"+n, [ball("vane", [0, ln*.52, 0], [w, ln*.96, .025], TIP), box("keep", [0, ln*.885, 0], [w*2, ln*.25, .2], TIP, mode="intersect")], at=R(root), rotate=rotm))
        qu.append(rod("q"+n, V(*root), V(*root)+d*ln*.86+V(0, 0, 0), .0095, LE))
        tu.append(grp("u"+n, [ball("tuft", [0, ln*.16, 0], [w*.62, ln*.22, .045], RD_)], at=R(root), rotate=rotm))
    # halo of feathers round the brow, raked back
    n = 17
    for i in range(n):
        a = math.radians(-112+224*i/(n-1))
        root = (.135*math.sin(a), cy+.02+.125*math.cos(a), .03-.02*math.cos(a))
        place(f"f{i}", root, (math.sin(a)*1.0, math.cos(a)*1.0+.10, -.22+(.012 if i % 2 else 0)), .34-.03*abs(math.sin(a)), .082)
    # the trail down the back
    for j in range(8):
        y = .90-.092*j
        for s in (1, -1):
            place(f"tr{j}{s}", (s*.028, y, -.135-.012*j), (s*(.95), -.42, -.16), .26-.004*j, .078)
    trail = [sp("strip", [(0, 1.02, -.11, .035), (0, .80, -.165, .040), (0, .50, -.20, .038), (0, .22, -.232, .032)], RD_)]
    trail += [sp("strip_end", [(0, .24, -.23, .032), (.0, .10, -.25, .018)], RD_)]
    cap = [ball("cap", [0, cy+.04, 0], [.27, .22, .27], LE), box("cut", [0, cy-.10, 0], [.5, .18, .5], LE, mode="sub")]
    brow = [ring_("brow", cy-.008, cy+.058, .146, .12, BL)]
    beads = [grp(f"bd{i}", [box("b", [0, 0, .146], [.032, .032, .016], RD_ if i % 2 else WH, rotate=[0, 0, 45])], at=[0, cy+.025, 0], rotate=[0, -90+18*i, 0]) for i in range(11)]
    yel = [grp(f"yb{i}", [box("b", [0, 0, .146], [.014, .050, .014], YE)], at=[0, cy+.025, 0], rotate=[0, -81+18*i, 0]) for i in range(10)]
    ros, drops = [], []
    for s in (1, -1):
        ros += [cyl(f"ros{s}", [s*.150, cy+.015, .035], .050, .030, YE, axis="x", round=.3), cyl(f"rosc{s}", [s*.165, cy+.015, .035], .024, .030, RD_, axis="x", round=.3)]
        drops += [sp(f"drop{s}{k}", [(s*.152, cy-.01, .035+k*.02, .018), (s*(.17+k*.005), cy-.17, .05+k*.028, .022), (s*(.17+k*.012), cy-.31, .055+k*.035, .012)], WH if k == 0 else LE) for k in (-1, 0, 1)]
    head = [ball("head", [0, cy-.015, .0], [.22, .26, .23], WD), sp("nose", [(0, cy-.02, .112, .014), (0, cy-.065, .122, .020)], WD), ball("socket", [.042, cy-.035, .112], [.05, .026, .04], "#5c3b22", mode="sub", mirror="x"),
            box("mouth", [0, cy-.098, .11], [.07, .010, .04], "#5c3b22", mode="sub"), cyl("neck", [0, cy-.16, 0], .055, .12, WD),
            rod("post", (0, .03, 0), (0, cy-.18, 0), .030, WD), lathe("base", [0, .030, -.02], [[.22, -.030], [.22, .0], [.19, .030]], WD),
            cyl("collar", [0, cy-.215, 0], .085, .035, WD, round=.3), rod("back_arm", (0, .55, 0), (0, .55, -.20), .020, WD)]
    mats = {"Wood": M("lumber", finish=["carved"]), "Feather": M("feather"), "Feather_tips": M("feather"), "Feather_red": M("feather"), "Leather": M("leather"), "Leather_quills": M("leather"), "Cloth": M("cloth"), "Leather_beads": M("leather"), "Leather_rosettes": M("leather")}
    return ("A feather bonnet on a carved head stand: a fan of white, dark-tipped eagle feathers with red down, a beaded brow band, rosettes with drops and a long trail of paired feathers down the back.",
            tags("headdress", ["war bonnet", "feather bonnet", "feather headdress", "chief's headdress", "eagle feathers"], mats, setting=["home", "camp"]),
            [L("Wood", head, .65), L("Feather", fw, .8), L("Feather_tips", ft, .8), L("Feather_red", tu, .85), L("Leather_quills", qu, .7), L("Cloth", trail, .9), L("Leather", cap, .85), L("Leather_beads", brow+beads+yel, .5), L("Leather_rosettes", ros+drops, .7)])
def ring_(n, y0, y1, ro, ri, c): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.1), cyl("i", [0, (y0+y1)/2, 0], ri, 1, c, mode="sub")])

@reg("native_american/props/instruments")
def drum_powwow():
    HD, SK, SKD, LA, WD, WDD, RD_, BK, YE, WH = "#e2cd9c", "#a9523a", "#7a3524", "#d9bd85", "#8a5630", "#54331d", "#a63a2b", "#2b2b2b", "#d9a532", "#efe6d0"
    R0, y0, y1 = .42, .16, .48
    shell = [cyl("shell", [0, (y0+y1)/2, 0], R0, y1-y0, "#7a4a2c", round=.12)]
    skirt = [ring_("skirt", y0+.055, y1-.055, R0+.012, R0-.05, SK)]
    paint = [ring_("line_t", y1-.090, y1-.065, R0+.020, R0-.05, YE), ring_("line_b", y0+.065, y0+.090, R0+.020, R0-.05, YE)]
    paint += [grp(f"tri{i}", [box("d", [0, 0, R0+.012], [.085, .085, .016], WH if i % 2 else BK, rotate=[0, 0, 45])], at=[0, (y0+y1)/2, 0], rotate=[0, 22.5*i, 0]) for i in range(16)]
    heads = [cyl("head", [0, y1+.006, 0], R0+.008, .032, HD, round=.4), cyl("bottom", [0, y0-.004, 0], R0+.008, .03, HD, round=.4),
             ring_("fold_t", y1-.045, y1+.012, R0+.022, R0-.03, HD), ring_("fold_b", y0-.012, y0+.042, R0+.022, R0-.03, HD)]
    design = [ring_("circle", y1+.012, y1+.028, .30, .265, RD_)]+[box(f"arm{i}", [0, y1+.020, 0], [.11 if i == 0 else .52, .014, .52 if i == 0 else .11], c) for i, c in enumerate((RD_, BK))]+[cyl("dot", [0, y1+.028, 0], .085, .014, YE)]
    lace = []
    for i in range(16):
        a0, a1, a2 = math.radians(22.5*i), math.radians(22.5*i+11.25), math.radians(22.5*(i+1)); r = R0+.028
        P = lambda a, y: (r*math.sin(a), y, r*math.cos(a))
        lace += [rod(f"l{i}a", P(a0, y1-.035), P(a1, y0+.03), .010, LA), rod(f"l{i}b", P(a1, y0+.03), P(a2, y1-.035), .010, LA)]
    wood, ties, tass = [], [], []
    for i in range(4):
        a = 45+90*i
        q = [sp("post", [(0, .02, .60, .044), (0, .34, .56, .040), (0, .60, .57, .034), (0, .70, .64, .028), (0, .68, .71, .022)], WD),
             box("brace", [0, .12, .50], [.05, .05, .20], WDD)]
        wood.append(grp(f"p{i}", q, rotate=[0, a, 0]))
        ties.append(grp(f"t{i}", [sp("strap", [(0, .44, R0+.01, .022), (0, .52, .50, .022), (0, .56, .565, .022)], LA), cyl("wrap", [0, .56, .57], .050, .07, LA, round=.4)], rotate=[0, a, 0]))
        tass.append(grp(f"r{i}", [sp("rib", [(0, .58, .59, .020), (.03, .44, .63, .030), (.02, .30, .64, .014)], [RD_, YE, WH, BK][i])], rotate=[0, a, 0]))
    wood.append(grp("base", [cyl("o", [0, .035, 0], .62, .05, WDD), cyl("i", [0, .035, 0], .555, .2, WDD, mode="sub")]))
    beat, pads = [], []
    for i, (x0, z0, x1, z1) in enumerate(((-.30, .10, .08, -.14), (.26, .22, .02, -.10), (-.14, -.22, .28, -.04))):
        y = y1+.045
        beat.append(rod(f"stick{i}", (x0, y, z0), (x1, y+.006, z1), .015, "#c29a5c", round=.3))
        pads.append(ball(f"pad{i}", [x1, y+.012, z1], [.10, .075, .10], "#efe6d0"))
    mats = {"Wood": M("lumber", hollow=True), "Cloth": M("cloth"), "Cloth_paint": M("cloth"), "Rawhide": M("rawhide", hollow=True), "Rawhide_paint": M("rawhide", finish=["painted"]), "Rawhide_lacing": M("rawhide"), "Wood_frame": M("lumber"), "Leather": M("leather"), "Cloth_ribbons": M("cloth"), "Wood_beaters": M("lumber"), "Leather_pads": M("leather")}
    return ("A large powwow drum: a low shell with a red painted skirt and geometric band, rawhide heads laced in zigzags and painted with a circle and cross, hung by straps from four curved posts on a ring base, three padded beaters on top.",
            tags("drum", ["powwow drum", "big drum", "ceremonial drum", "rawhide drum", "war drum"], mats, setting=["village", "camp"]),
            [L("Wood", shell, .6), L("Cloth", skirt, .9), L("Cloth_paint", paint, .8), L("Rawhide", heads, .75), L("Rawhide_paint", design, .7), L("Rawhide_lacing", lace, .8), L("Wood_frame", wood, .65), L("Leather", ties, .8), L("Cloth_ribbons", tass, .8), L("Wood_beaters", beat, .6), L("Leather_pads", pads, .85)])

@reg("native_american/props/vehicles")
def travois():
    WD, WDD, NET, HIDE, HD, FUR, RD_, BL, CR = "#9a6c3e", "#6e4a2a", "#d9bd85", "#c9a876", "#8f6d42", "#6b4a32", "#a63a2b", "#2f6f96", "#e8dcc0"
    # the poles cross at the front, raised on a forked prop; the ends trail on the ground at the back (+x is the front)
    A = lambda s, t: V(-1.75+3.30*t, .045+.97*t, s*(.82-.98*t))
    poles = [rod(f"pole{s}", A(s, 0), A(s, 1.0), .068, WD, round=.4) for s in (1, -1)]
    poles += [rod(f"bar{i}", A(1, t)+V(0, .02, .05), A(-1, t)+V(0, .02, -.05), .034, WDD, round=.4) for i, t in enumerate((.13, .58))]
    cx = A(1, .85)
    poles += [rod("prop", (cx[0]+.02, .02, 0), (cx[0]+.02, cx[1]-.02, 0), .045, WDD), sp("fork_a", [(cx[0]+.02, cx[1]-.08, 0, .035), (cx[0]+.02, cx[1]+.05, .09, .025)], WDD), sp("fork_b", [(cx[0]+.02, cx[1]-.08, 0, .035), (cx[0]+.02, cx[1]+.05, -.09, .025)], WDD)]
    net = []
    ts = np.linspace(.16, .58, 7)
    for i, t in enumerate(ts): net.append(rod(f"cr{i}", A(1, t), A(-1, t), .028, NET))
    for i, f in enumerate((.2, .4, .6, .8)):
        P = lambda t: A(1, t)*(1-f)+A(-1, t)*f
        net.append(rod(f"ln{i}", P(.13), P(.58), .028, NET))
    lash = [ball("tie_front", R(A(1, .83)*.5+A(-1, .83)*.5), [.20, .16, .22], NET)]
    lash += [grp(f"wrap{s}{i}", [cyl("w", [0, 0, 0], .086, .09, NET, round=.5)], at=R(A(s, t)), rotate=aim(A(s, 1)-A(s, 0))) for s in (1, -1) for i, t in enumerate((.13, .58))]
    def on(t, h=0): p = (A(1, t)+A(-1, t))/2; return p+V(-.28*h, .957*h, 0)
    pitch = math.degrees(math.atan2(.97, 3.30))
    hide = [grp("roll", [cyl("r", [0, 0, 0], .23, 1.18, HIDE, axis="z", round=.45), cyl("swirl", [0, 0, 0], .14, 1.2, HD, axis="z", mode="seam", blend=.022), cyl("swirl2", [0, 0, 0], .065, 1.2, HD, axis="z", mode="seam", blend=.018)], at=R(on(.23, .25)))]
    case = [grp("case", [box("c", [0, 0, 0], [.58, .34, .66], CR, round=.5), box("flap", [0, .10, 0], [.38, .08, .70], "#dcc392", round=.5)], at=R(on(.40, .20)), rotate=[0, 0, pitch])]
    paint = [grp("paint", [box("d", [0, .19, 0], [.17, .012, .17], RD_, rotate=[0, 45, 0]), box("tl", [0, .19, .22], [.22, .012, .06], BL, mirror="z"), box("fr", [0, 0, .333], [.13, .13, .012], RD_, rotate=[0, 0, 45]), box("fr2", [.19, 0, .333], [.05, .19, .012], BL, mirror="x")], at=R(on(.40, .20)), rotate=[0, 0, pitch])]
    fur = [grp("bundle", [ball("b", [0, 0, 0], [.54, .46, .74], FUR), ball("b2", [.05, .06, .12], [.42, .38, .40], FUR, blend=.06), box("g", [0, .19, -.1], [.3, .03, .012], "#4a3020", mode="sub", rotate=[0, 30, 0], repeat=lin(3, 1, 1, .09))], at=R(on(.57, .23)), rotate=[0, 0, pitch])]
    straps = []
    for i, (t, h, ow, oh) in enumerate(((.23, .25, .47, .49), (.40, .20, .62, .37), (.57, .23, .52, .47))):
        for z in ((-.29, .29) if i < 2 else (-.15, .15)):
            straps.append(grp(f"strap{i}{int(z*100)}", [box("o", [0, 0, 0], [ow, oh, .04], HD, round=.7), box("in", [0, 0, 0], [ow-.09, oh-.09, .1], HD, mode="sub", round=.7)], at=R(on(t, h)+V(0, 0, z)), rotate=[0, 0, pitch]))
    mats = {"Wood": M("lumber"), "Rawhide_lashing": M("rawhide"), "Leather": M("leather", hollow=True), "Rawhide_case": M("rawhide", hollow=True), "Rawhide_paint": M("rawhide", finish=["painted"]), "Fur": M("fur", hollow=True), "Leather_straps": M("leather")}
    return ("A travois: two long poles crossed and lashed at the front and propped on a forked stick, their ends trailing on the ground; a netted platform carries a rolled hide, a painted parfleche case and a fur bundle, strapped down.",
            tags("travois", ["drag sled", "pole sled", "pack frame", "dog travois", "horse sledge"], mats, setting=["camp", "road"]),
            [L("Wood", poles, .75), L("Rawhide_lashing", net+lash, .85), L("Leather", hide, .85), L("Rawhide_case", case, .8), L("Rawhide_paint", paint, .8), L("Fur", fur, .97), L("Leather_straps", straps, .7)])

def corn_ear(n, ln, r, c, c2, rings=8, m=9):
    """An ear along +y from its stalk end at the origin: a core with rings of plump kernels."""
    out = [sp("core", [(0, .015, 0, r*.72), (0, ln*.45, 0, r*.82), (0, ln*.80, 0, r*.56), (0, ln, 0, r*.20)], c)]
    for j in range(rings):
        t = (j+.6)/(rings+.4); rr = r*(1.0 if t < .55 else 1.0-1.3*(t-.55)); kr = r*.52*(1 if t < .7 else .85)
        col = c2 if (j*5+3) % 7 < 2 else c
        out.append(grp(f"row{j}", [S("sphere", "kernel", [0, 0, 0], [kr*1.05, ln/rings*1.12, kr*1.05], col, repeat=rad(m, rr-kr*.30))], at=[0, ln*t, 0], rotate=[0, (j % 2)*180/m, 0]))
    return grp(n, out)

@reg("native_american/props/food")
def corn_ears_braided():
    BL, RD_, WH, YE, HU, HU2, TW = "#3f5a8f", "#a5362a", "#ece2c4", "#e0ab2e", "#cdb06a", "#b08f4e", "#8a6a3a"
    cols = [(BL, "#2b3a62"), (RD_, "#6e1f1c"), (WH, "#c9a86a"), (YE, "#b4602a")]
    ears, husk = [], []
    spec = [(.14, .0, 1, 0, .012), (.21, 0, -1, 1, .0), (.29, 0, 1, 3, .016), (.36, 0, -1, 2, .004), (.44, 0, 1, 1, .02), (.51, 0, -1, 0, .01), (.58, 0, 1, 2, .024), (.62, 0, -1, 3, .018), (.22, 0, 0, 2, .075), (.38, 0, 0, 0, .08), (.53, 0, 0, 3, .082)]
    for i, (y, _, side, ci, z) in enumerate(spec):
        root = V(side*.030, y+.08, z*.45)
        d = V(side*(.55 if y > .2 else .28), -.83, z*1.2) if side else V(.08*(1 if i % 2 else -1), -.97, .20); d /= np.linalg.norm(d)
        ln = .215
        g = corn_ear(f"ear{i}", ln, .045, *cols[ci]); g["at"] = R(root+d*.012); g["rotate"] = aim(d); ears.append(g)
        for j, a in enumerate((-1, 1)):
            off = V(a*(.9 if side == 0 else .6), a*side*.5 if side else 0, -.3); off -= d*(off@d); off /= np.linalg.norm(off)
            husk.append(sp(f"husk{i}{j}", [(*(root-d*.01), .022), (*(root+d*.07+off*.048), .019), (*(root+d*.16+off*.075), .008)], HU if j else HU2))
    braid_ = []
    for i in range(11):
        y = .22+i*.052
        for s in (1, -1):
            braid_.append(ball(f"knot{i}{s}", [s*.020, y+(.013 if s > 0 else -.013), -.005], [.075, .055, .060], HU if (i+(s > 0)) % 2 else HU2, rotate=[0, 0, s*38]))
    braid_ += [sp("top", [(0, .76, -.005, .032), (0, .82, -.005, .024)], HU2), grp("loop", [cyl("o", [0, 0, 0], .048, .028, HU2, axis="z", round=.3), cyl("i", [0, 0, 0], .026, .1, HU2, axis="z", mode="sub")], at=[0, .85, -.005])]
    braid_ += [sp(f"tail{i}", [(0, .79, -.005, .020), (x, .86, .0, .017), (x*2.0, .875, .005, .008)], HU) for i, x in enumerate((-.05, .05))]
    tie = [cyl("tie", [0, .755, -.005], .052, .04, TW, round=.6)]
    low = .0
    return ("A hanging braid of coloured corn: ears with rows of plump kernels in blue, red, white and yellow set left and right of a plaited husk rope with a loop at the top, dry husks curling back from each.",
            tags("corn", ["indian corn", "braided corn", "flint corn", "maize", "corn braid"], {"Corn": M("vegetable"), "Straw": M("straw"), "Rope": M("rope")}, mount="wall", setting=["home", "village"]),
            [L("Corn", [grp("all", ears, at=[0, .02, 0])], .4), L("Straw", [grp("all", husk+braid_, at=[0, .02, 0])], .9), L("Rope", [grp("all", tie, at=[0, .02, 0])], .9)])

@reg("native_american/props/food")
def corn_bean_squash():
    W1, W2, WD = "#c29a5c", "#9a7440", "#6e4a26"
    basket = [lathe("body", [0, 0, 0], [[.17, 0], [.215, .012], [.255, .045], [.285, .095], [.290, .105]], W2),
              ball("hollow", [0, .165, 0], [.55, .26, .55], WD, mode="sub")]
    weave_ = [ring_("rim", .092, .122, .306, .268, W1), ring_("mid", .050, .066, .278, .20, W1), ring_("low", .018, .032, .247, .18, W1)]
    weave_ += [grp(f"stave{i}", [sp("s", [(0, .012, .210, .010), (0, .045, .256, .010), (0, .10, .292, .010)], W1)], rotate=[0, 15*i, 0]) for i in range(24)]
    def squash(n, at, r, hr, c, cg, ribs=10, tilt=0):
        g = [ball("body", [0, 0, 0], [2*r*.93, 2*hr, 2*r*.93], c)]
        g += [grp(f"rib{i}", [ball("r", [0, 0, r*.42], [r*.70, 2*hr*.98, r*1.14], c)], rotate=[0, 360/ribs*i, 0]) for i in range(ribs)]
        g += [ball("dimple", [0, hr, 0], [r*.55, hr*.35, r*.55], cg, mode="sub")]
        return grp(n, g, at=at, rotate=[tilt, 0, 0]), grp(n+"s", [sp("stem", [(0, hr*.75, 0, .024), (.006, hr*1.15, 0, .019), (.034, hr*1.34, 0, .016)], "#7a7a3a")], at=at, rotate=[tilt, 0, 0])
    sq, st = [], []
    for args in (("pumpkin", [-.085, .185, -.075], .135, .095, "#d9782a", "#a5541c", 10, -8), ("acorn", [.135, .16, .05], .082, .072, "#3f6035", "#24381e", 9, 14)):
        a, b = squash(*args); sq.append(a); st.append(b)
    sq += [grp("butternut", [sp("neck", [(0, 0, 0, .070), (.08, .012, 0, .046), (.155, .025, 0, .042)], "#e0b96a"), ball("bulb", [-.01, 0, 0], [.17, .15, .15], "#e0b96a", blend=.04)], at=[-.165, .16, .11], rotate=[0, 25, 0])]
    st += [sp("bstem", [(-.025, .19, .045, .020), (-.01, .215, .03, .015)], "#7a7a3a")]
    ears, husk = [], []
    for i, (p, d, c, c2) in enumerate((((.03, .15, .13), (.90, .42, .18), "#e0ab2e", "#b4602a"), ((.02, .17, -.09), (.82, .48, -.30), "#a5362a", "#6e1f1c"), ((.09, .21, -.01), (.55, .80, .05), "#ece2c4", "#c9a86a"))):
        d = V(*d); d /= np.linalg.norm(d); g = corn_ear(f"ear{i}", .24, .046, c, c2); g["at"] = R(p); g["rotate"] = aim(d); ears.append(g)
        for j, a in enumerate((-1, 1, 2)):
            off = V(-d[2], .1, d[0]) if a != 2 else V(-d[1], d[0], 0)
            off = off/np.linalg.norm(off)*(1 if a != -1 else -1); b = V(*p)
            husk.append(sp(f"husk{i}{j}", [(*(b-d*.015), .026), (*(b+d*.08+off*.052), .021), (*(b+d*.17+off*.070), .007)], "#cdb06a" if j % 2 else "#a8b060"))
    pods, beans = [], []
    for i, pts in enumerate(([(-.02, .14, .17), (.04, .17, .22), (.12, .13, .235)], [(-.06, .13, .19), (.0, .15, .25), (.07, .11, .275)], [(.06, .14, .18), (.14, .17, .17), (.20, .12, .14)])):
        pods.append(sp(f"pod{i}", [(*pts[0], .012), (*pts[1], .024), (*pts[2], .010)], "#7d9a3c" if i % 2 else "#98a844"))
    rn = random.Random(11)
    bc = ["#8a2f28", "#3a2b33", "#e8dcc0", "#8a2f28", "#6e4426"]
    for i in range(60):
        a = rn.uniform(0, 6.3); r = math.sqrt(rn.random())*.095
        x, z = .14+r*math.cos(a), .14+r*.8*math.sin(a)
        beans.append(ball(f"bean{i}", [x, .135+.050*(1-(r/.095)**2)+rn.uniform(0, .006), z], [.040, .028, .028], bc[i % 5], rotate=[rn.uniform(-25, 25), rn.uniform(0, 180), rn.uniform(-25, 25)]))
    beans.append(ball("heap", [.14, .10, .14], [.22, .10, .18], "#5e2a26"))
    fill = [ball("bed", [0, .055, 0], [.40, .09, .40], WD)]
    mats = {"Wicker": M("wicker", hollow=True), "Wicker_weave": M("wicker"), "Vegetable_squash": M("vegetable"), "Wood_stems": M("plant"), "Corn": M("vegetable"), "Straw": M("straw"), "Vegetable_pods": M("vegetable"), "Vegetable_beans": M("vegetable")}
    return ("A harvest in a shallow woven basket: a ribbed orange pumpkin, a butternut and a green acorn squash, three ears of yellow, red and white corn with husks turned back, bean pods and a heap of mottled beans.",
            tags("basket", ["harvest basket", "three sisters", "corn beans and squash", "vegetable basket", "pumpkin"], mats, setting=["home", "village", "kitchen"]),
            [L("Wicker", basket+fill, .9), L("Wicker_weave", weave_, .85), L("Vegetable_squash", sq, .45), L("Wood_stems", st, .8), L("Corn", ears, .4), L("Straw", husk, .9), L("Vegetable_pods", pods, .6), L("Vegetable_beans", beans, .35)])

@reg("native_american/props/camp")
def rack_meat_drying():
    WD, WDD, TH, M1, M2, FAT = "#9a6c3e", "#6e4a2a", "#d9bd85", "#8e2f24", "#6e2219", "#d8b08a"
    X, Zs = .95, .42
    wood, lash = [], []
    rn = random.Random(4)
    for s in (1, -1):
        for t in (1, -1):
            wood.append(sp(f"leg{s}{t}", [(s*X, .025, t*Zs, .048), (s*(X+.015*t), .85, t*(Zs-.01), .042), (s*X, 1.66, t*Zs, .036)], WD))
            wood += [sp(f"fork{s}{t}{a}", [(s*X, 1.60, t*Zs, .033), (s*X+a*.075, 1.76, t*Zs, .022)], WD) for a in (1, -1)]
            lash.append(cyl(f"tie{s}{t}", [s*X, 1.585, t*Zs], .058, .075, TH, round=.6))
        wood.append(rod(f"side{s}", (s*X, .95, -Zs-.06), (s*X, .95, Zs+.06), .030, WDD, round=.4))
        wood.append(rod(f"brace{s}", (s*X, .20, -Zs), (s*X, .93, Zs), .026, WDD))
    for t in (1, -1): wood.append(rod(f"top{t}", (-X-.16, 1.665, t*Zs), (X+.16, 1.665, t*Zs), .032, WDD, round=.4))
    wood.append(rod("mid", (-X-.08, .975, 0), (X+.08, .975, 0), .028, WDD, round=.4))
    meat, meat2, fat = [], [], []
    def strip(n, x, y, z, ln, w, k):
        g = []
        sway = rn.uniform(-.018, .018); c = M1 if k % 2 else M2
        h = ln/4
        for j in range(4):
            ww = w*(1.0, .92, 1.08, .72)[j]; dx = sway*math.sin(j*1.9+k); dz = .016*math.sin(j*1.5+k)
            g.append(box(f"s{j}", [dx, -h*(j+.45), dz], [ww, h*1.22, .030], c, round=.55, rotate=[0, rn.uniform(-12, 12), rn.uniform(-7, 7)]))
        g.append(box("loop", [0, .006, 0], [w*.92, .045, .085], c, round=.7))
        (meat if k % 2 else meat2).append(grp(n, g, at=[x, y, z]))
        fat.append(sp(n+"fat", [(x+.012, y-ln*.15, z+.022, .009), (x-.008, y-ln*.40, z+.026, .010), (x+.006, y-ln*.62, z+.022, .007)], FAT))
    for t, z in enumerate((Zs, -Zs)):
        for i in range(9):
            strip(f"m{t}{i}", -.80+i*.20+rn.uniform(-.02, .02), 1.672, z, rn.uniform(.42, .60), rn.uniform(.085, .12), i+t)
    for i in range(8):
        strip(f"mm{i}", -.72+i*.205+rn.uniform(-.02, .02), .985, 0, rn.uniform(.36, .50), rn.uniform(.085, .115), i)
    return ("A meat drying rack: four forked poles lashed to two top rails and a lower middle rail with cross braces, rows of wavy dark red strips of meat with pale streaks of fat hanging over the rails.",
            tags("rack", ["drying rack", "meat rack", "jerky rack", "meat drying", "smoking rack"], {"Wood": M("lumber"), "Rawhide": M("rawhide"), "Meat": M("meat"), "Meat_dark": M("meat"), "Meat_fat": M("meat")}, setting=["camp", "village"]),
            [L("Wood", wood, .8), L("Rawhide", lash, .85), L("Meat", meat, .5), L("Meat_dark", meat2, .5), L("Meat_fat", fat, .6)])
