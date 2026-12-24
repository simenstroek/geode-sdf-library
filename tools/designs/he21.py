"""HE21: the first full human figures: Joseon guard, woman in hanbok, Viking, shield-maiden, djembe drummer.
Usage: python tools/designs/he21.py [id ...]   (writes candidates/c01.json). The body, hands, face and cloth come from people.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from people import *
from sdfkit import almond, ring
C = "c01"
IRON, IRON_L, IRON_D, STEEL = "#656a70", "#8b9096", "#43464b", "#b4b9be"
BRASS, BRASS_D, LEA, LEA_D, WOOD, WOOD_D = "#c09a42", "#8d6c2a", "#7a4527", "#4e2d1b", "#96643c", "#5c3b26"


# ---------------------------------------------------------------- Joseon guard
def warrior_armoured():
    RED, NAVY, FUR, SK, WHITE, BLK, HAIR = "#96302a", "#2c3f63", "#2a2523", "#c08a64", "#d8cfba", "#232325", "#1d1a1a"
    SX, SZ = -.42, .20
    A = unit((.02, .42, .90)); HG = V(.265, .955, .155)
    P = Person(1.78, "m", 1.05, pelvis=dict(at=(-.035, 0), drop=.014, rot=(0, 8, -3)), chest=(0, 3, 3), head=(-4, 20, -1),
               feet=dict(R=dict(at=(-.095, -.02), yaw=-14), L=dict(at=(.175, .085), yaw=28)),
               hands=dict(R=dict(grip=(SX, 1.20, SZ), along=(0, 1, 0), r=.018, fwd=(-.15, 0, 1)), L=dict(grip=HG, along=A, r=.021, fwd=(-.15, -.85, .35))),
               elbows=dict(R=(-1, -.9, -.5), L=(1, .1, -.8)))
    P.report(); o, _ = P.pelvis_
    skin = P.face(SK, eye_h=.72, age=.55, nose=.92, nose_w=1.1, cheeks=1.1, lip="#a8674c", brow=1.1)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    # coat: torso, short sleeves, a stiff skirt to below the knee
    torso = P.torso(RED, .024); arms = [Tube([P.arm_tube(q, .026).at(u) for u in (0, .18, .36, .52)], P.arm_tube(q).ref) for q in "LR"]
    sk = skirt("Skirt", RED, (o[0], 1.10, 0, .178, .142), (.01, .42, .02, .285, .225), folds=9, r=(.020, .055), depth=.012, seed=4, drift=3, press=[P.leg_tube(q, .030).shape("thigh"+q, RED) for q in "LR"], press_blend=.07, flat=((345, 360), (0, 15)))
    sk["blend"] = .03; coat = torso+[a.shape("sleeve", RED, .03) for a in arms]+[sk]
    S_ = Coat(coat, (o[0], 0)); front = [(2, 1.36), (2, 1.25), (2, 1.10), (2, .95), (2, .75), (2, .58), (2, .44)]
    split = S_.lay("front_split", front[3:], .010, "#3c1512", lift=.002, mode="sub")
    coat2 = coat+[split]
    grid = [field_of_pins("front_studs", "cylinder", (.024, .024), BRASS, 5, 12, .076, .080, at=(o[0], .94, 0)), grp("side_studs", [field_of_pins("s", "cylinder", (.024, .024), BRASS, 3, 8, .076, .080, "x", at=(0, .78, 0)), box("only_sides", [o[0], .92, 0], [.42, 2, 1], BRASS, mode="sub")])]
    studs = grp("Coat_studs", [grp("grid", grid), grp("clip", bigger(P.torso(BRASS, .024, arms=False)+[sk], .008, BRASS), mode="intersect")])
    for a in arms: pass
    arm_studs = [x for q, a in zip("LR", arms) for u in (.45, .78) for x in a.studs(f"arm_stud{q}{int(u*100)}_", u, 8, .024, BRASS)]
    trims = [a.cuff("sleeve_trim", 1.0, .045, .012, FUR, bore=a.p[-1][3]-.014) for a in arms]
    hem = grp("hem_trim", [bigger([sk], .009, FUR)[0], box("band", [0, .435, 0], [2, .10, 2], FUR, mode="intersect")])
    edges = [S_.lay("front_edge"+str(sg), [(sg*7+1, 1.30), (sg*7+1, 1.17), (sg*7+1, 1.0), (sg*6+1, .85), (sg*6+1, .65), (sg*6+1, .45)], .0135, FUR, lift=-.002) for sg in (1, -1)]
    collar = [spl("collar", [(*P.on("chest", (.10*math.sin(a), .385+.018*math.cos(a+math.pi), -.012+.088*math.cos(a))), .022) for a in np.linspace(.35, 2*math.pi-.35, 11)], FUR)]
    # under the coat: quilted forearms, trousers, boots
    lower = [Tube([P.arm_tube(q, .010).at(u) for u in (.42, .60, .80, .97)], P.arm_tube(q).ref) for q in "LR"]
    under = [a.shape("undersleeve", WHITE) for a in lower]+[P.leg_tube(q, .018).shape("trouser"+q, WHITE) for q in "LR"]
    guard = [x for q, a in zip("LR", lower) for x in (spl("arm_guard"+q, [[*a.at(u)[:3], a.at(u)[3]+.009] for u in (.42, .65, .90)], LEA_D),)]
    boots = []; soles = []
    for q in "LR": a, b = P.shoe(q, BLK, "#e0d8c4", toe=.018, shaft=(.60, .034)); boots += a; soles += b
    sash = P.belt(torso, NAVY, .095, .075, .013, tilt=(0, 8, -2)); kn = Coat(torso+[sk], (o[0], 0)); f0, a0 = kn.frame(-9, 1.085, .022)
    knot = [grp("knot", [ball("knot", [0, 0, 0], [.075, .060, .045], NAVY)], at=f0, rotate=a0)]+[ribbon("sash_end"+str(i), [kn.at(az+d, y, .016)[0][0] for y, d in ((1.07, 0), (.98, 1), (.88, 0), (y1, 2))], .050, NAVY, r=.012) for i, (az, y1) in enumerate(((-14, .74), (-5, .80)))]
    # helmet (head units): lacquered bowl, brass ribs and brow band, peak, stem with a red horsehair plume, studded neck guard
    bowl = [[.440, .60], [.442, .70], [.420, .82], [.365, .95], [.285, 1.07], [.190, 1.17], [.100, 1.25], [.050, 1.30]]; zc = -.055
    at = lambda *s_: dict(at=[0, 0, zc], **dict(s_))
    helm = P.headgrp("Helmet", [grp("bowl", [lathe("bowl", [0, .9, 0], [R([r, y-.9]) for r, y in bowl], BLK), lathe("inside", [0, .80, 0], [[.405, -.30], [.405, -.05], [.33, .14], [.1, .26]], BLK, mode="sub")], at=[0, 0, zc]),
        grp("peak", [S("cylinder", "peak", [0, .665, .36], [.60, .035, .34], BLK, round=.4), box("back", [0, .665, .06], [1, .3, .5], BLK, mode="sub")], rotate=[7, 0, 0])])
    ribs = grp("ribs", [grp("rib", [lathe("skin", [0, .9, 0], [R([r+.018, y-.9]) for r, y in bowl], BRASS), box("bar", [0, .9, .5], [.055, 1, 1], BRASS, mode="intersect")], repeat=rad(4, 0))], at=[0, 0, zc], rotate=[0, 0, 0])
    band = grp("brow_band", [cyl("o", [0, .665, 0], .466, .085, BRASS, round=.1), cyl("i", [0, .665, 0], .42, .3, BRASS, mode="sub"), grp("rivets", [ball("rivet", [0, 0, .468], .032, BRASS_D, repeat=None)], at=[0, .665, 0], repeat=rad(12, 0))], at=[0, 0, zc])
    boss = grp("front_plate", [almond("plate", [0, .80, .425], .085, .125, .06, BRASS), ball("jewel", [0, .80, .455], [.06, .08, .05], RED)], rotate=[-10, 0, 0], at=[0, .06, zc-.12+.1])
    stem = lathe("finial", [0, 1.46, zc], [[.105, -.22], [.095, -.16], [.045, -.12], [.034, -.04], [.034, .12], [.080, .16], [.100, .20], [.060, .23], [.040, .27]], BRASS)
    helm_b = P.headgrp("Helmet_brass", [ribs, band, boss, stem])
    ptop = 1.86; plume = P.headgrp("Plume", [lathe("plume", [0, ptop, zc], [[.030, -.27], [.13, -.235], [.165, -.12], [.150, 0], [.105, .10], [.045, .16], [0, .19]], "#b0282a"), grp("strands", [spl("strand", [(0, ptop+.12, .095, .014), (0, ptop+.02, .152, .018), (0, ptop-.13, .172, .018), (0, ptop-.26, .14, .016)], "#7d181b", .008)], at=[0, 0, zc], repeat=rad(11, 0), mode="sub")])
    flap = [[.60, -.10], [.555, .10], [.50, .30], [.465, .50], [.455, .66]]
    def guard_(c, g, lo, hi):
        w = .60 if g == 0 else .60
        return grp("neck_guard", [lathe("skirt", [0, .28, 0], [R([r+g, y-.28+(lo if i == 0 else 0)]) for i, (r, y) in enumerate(flap)], c), lathe("hollow", [0, .28, 0], [R([r-.045, y-.28+(-.1 if i == 0 else .1 if i == 4 else 0)]) for i, (r, y) in enumerate(flap)], c, mode="sub"),
                                  box("face", [0, .2, .62], [.64+hi, 1.4, .9], c, mode="sub", round=.0)], at=[0, 0, zc])
    neckg = P.headgrp("Neck_guard", [guard_(RED, 0, 0, 0)])
    ntrim = P.headgrp("Neck_trim", [grp("edge", [guard_(FUR, .012, 0, -.03), grp("inner", [lathe("in", [0, .33, 0], [[.72, -.37], [.72, .5]], FUR), box("face", [0, .3, .62], [.74, 2, .9], FUR, mode="sub")], at=[0, 0, zc], mode="sub")])])
    nstud = P.headgrp("Neck_studs", [grp("studs", [ball("a", [0, .10, .560], .052, BRASS), ball("b", [0, .30, .505], .052, BRASS), ball("c", [0, .48, .472], .052, BRASS)], at=[0, 0, zc], repeat=rad(13, 0)), box("face", [0, .3, .42], [1.4, 1, .80], BRASS, mode="sub")])
    TF = SDF(coat); plates = []
    for sg in (1, -1):
        p = snap(TF, [P.on("chest", (sg*.150, .400, -.015))], .002); g = np.array([(TF(p+v)-TF(p-v))[0] for v in np.eye(3)*.004]); plates.append(put("shoulder_plate", basis(P.chest_[1][:, 2], g), p[0], [ball("plate", [0, 0, 0], [.085, .19, .034], BRASS), ball("ridge", [0, 0, .012], [.026, .165, .030], BRASS_D), ball("boss", [0, 0, .016], [.050, .050, .036], BRASS)]))
    # beard and brows
    z = P.zf; hair = [P.brows(HAIR, .95, .4), P.headgrp("Beard", [spl("moustache", [(.012, .262, z(.012, .262)+.012, .014), (.06, .254, z(.06, .254)+.012, .018), (.115, .215, z(.115, .215)+.008, .015), (.145, .13, z(.13, .15)+.004, .010)], HAIR, 0, mirror="x"),
        spl("goatee", [(0, .125, z(0, .12)+.0, .034), (0, .03, z(0, .06)+.022, .050), (0, -.07, .355, .036), (0, -.17, .345, .012)], HAIR), spl("jaw_beard", [(.05, .085, z(.05, .09)-.002, .026), (.05, -.01, .32, .030), (.02, -.09, .34, .014)], HAIR, .02, mirror="x")])]
    # spear with a red tassel, sword at the hip
    sp = lambda y: (SX, y-(.085 if y > .5 else 0), SZ)
    shaft = [rod("shaft", sp(.03), sp(2.10), .0175, "#7c3326")]
    blade = [grp("Spearhead", [box("leaf", [0, 0, 0], [.074, .30, .016], STEEL, mode="add"), *[box(f"cut{i}", [s_*.0, 0, 0], [.2, .6, .2], STEEL, mode="sub") for i, s_ in enumerate(())]])] if 0 else \
        [grp("Spearhead", [almond("leaf", [0, 0, 0], .040, .165, .020, STEEL), box("ridge", [0, 0, .006], [.010, .26, .012], "#d8dce0", mirror="z", round=.3)], at=R(sp(2.31)), rotate=[0, 25, 0]), rod("socket", sp(2.08), sp(2.19), .022, STEEL, round=.2)]
    spb = [rod("spear_collar", sp(2.065), sp(2.095), .028, BRASS, round=.3), rod("butt", sp(0), sp(.09), .022, BRASS, round=.2)]
    tass = [grp("Tassel", [lathe("tassel", [0, 0, 0], [[.050, -.09], [.055, -.05], [.040, .03], [.022, .07]], "#b0282a"), grp("strands", [spl("strand", [(0, .05, .032, .010), (0, -.02, .053, .010), (0, -.10, .056, .010)], "#7d181b", .004)], repeat=rad(9, 0), mode="sub")], at=R(sp(2.0)))]
    q = lambda d, off=(0, 0, 0): HG+A*d+V(off)
    scab = [rod("scabbard", q(-.66), q(.055), .0215, BLK, round=.3)]
    swb = [rod(f"fitting{i}", q(a), q(b), r_, BRASS, round=.25) for i, (a, b, r_) in enumerate(((-.68, -.61, .0245), (-.34, -.31, .0255), (-.12, -.09, .0255), (.062, .074, .046), (.232, .262, .026)))]
    hilt = [rod("hilt", q(.07), q(.24), .0185, LEA_D)]; cord = [spl("hanger"+str(i), [q(d), q(d)+V(-.05, .06, .0), V(kn.at(az, 1.08, .012)[0][0])], RED and "#2c3f63") for i, (d, az) in enumerate(((-.105, 78), (-.325, 110)))]
    for x in cord: x["points"] = [[*p, .010] for p in x["points"]]
    save("korean/props/people/warrior_armoured", C, "Mass: posed body (people.py), weight on the right leg, spear planted, left hand on the scabbard. Coat: one torso, short sleeves and stiff skirt, studs = one grid of pins clipped by the coat itself. Cut: front split, helmet bowl, neck guard open at the face. Repeats: studs, ribs, plume strands. Added: helmet with stem and plume, sash, sword, boots.",
         T("warrior", ["guard", "korean soldier", "joseon soldier", "armoured guard", "spearman"], {"Skin": "flesh", "Cloth_coat": "wool", "Cloth_under": "cotton", "Cloth_sash": "silk", "Fur": "fur", "Brass": {"material": "brass", "hollow": True}, "Lacquer": {"material": "leather", "finish": ["lacquered"], "hollow": True}, "Leather": "leather", "Steel": "steel", "Wood": "lumber", "Hair": "fur"}, setting=["castle", "battlefield"]),
         [L("Skin", skin, .6), L("Cloth_coat", coat2+[neckg], .85), L("Cloth_under", under+soles, .9), L("Cloth_sash", [sash, *knot, *cord], .6), L("Fur", trims+[hem, *edges, *collar, ntrim], .95), L("Brass", [studs, *plates, *arm_studs, helm_b, nstud, *spb, *swb], .35, 1), L("Lacquer", [helm, *scab], .3), L("Leather", guard+boots+hilt, .6), L("Steel", blade, .3, 1), L("Wood", shaft, .6), L("Hair", hair+[plume]+tass, .85)])
    return P


# ---------------------------------------------------------------- woman in hanbok
def woman_hanbok():
    SK, RED, JAC, WHITE, PURP, GOLD, JADE, HAIR, HD = "#d9a98a", "#a5303f", "#e8d592", "#f0eadb", "#6c3a68", "#c8a045", "#5fa383", "#2a2425", "#0f0c0d"
    k = 1.62/1.8
    P = Person(1.62, "f", 1.0, pelvis=dict(at=(.01, .0), drop=.02, rot=(0, 10, 2)), chest=(-1, 6, -3), head=(6, 16, 5), shrug=dict(L=(-.016, -.006, 0), R=(.016, -.006, 0)),
               feet=dict(R=dict(at=(-.07, .02), yaw=-4), L=dict(at=(.10, .285), yaw=14)),
               hands=dict(L=dict(at=(.125, 1.000, .245), fwd=(-1, -.10, .16), palm=(-.1, -.15, -1), pose="rest"), R=dict(at=(-.105, 1.030, .285), fwd=(1, -.20, .10), palm=(0, -.15, -1), pose="rest")),
               elbows=dict(R=(-1, -.6, -.25), L=(1, -.6, -.35)))
    P.report(); w = P.on("chest", (0, .10, 0)); yt = 1.165
    skin = P.face(SK, lip="#bd6257", eye_h=.78, nose=.72, nose_w=.95, jaw=.98, wide=1.02, cheeks=.95, smile=.55, lips=.82, brow=.4)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    sk = skirt("Skirt", RED, (w[0], yt+.03, w[2], .142, .118), (.015, .020, .02, .445, .410), folds=22, r=(.012, .050), ease=.50, depth=.030, seed=7, drift=5, blend=.028, mids=(.12, .32, .65))
    waist = grp("waistband", [S("cylinder", "band", R([w[0], yt+.015, w[2]]), [.305, .06, .258], WHITE, round=.2)])
    pet = grp("petticoat", [oval_lathe("petticoat", [[.338, -.03], [.330, .035], [.20, .10]], .035, WHITE, at=(.015, .055, .02)), box("floor", [0, 1.022, 0], [3, 2, 3], WHITE, mode="intersect")])
    tor = P.torso(JAC, .013, hips=False); sl = {q: P.arm_tube(q, 0, r=[.046, .056, .076, .092, .056], sag=.030) for q in "LR"}
    jac = grp("Jacket", [*tor, *[sl[q].shape("sleeve"+q, JAC, .03) for q in "LR"], grp("below", [S("cylinder", "low_edge", [0, 0, 0], [.9, .40, .9], JAC, axis="z", round=0), box("low", [0, -.24, 0], [1.2, .4, 1.2], JAC)], at=R([w[0], yt-.030, w[2]]), mode="sub")]) if 0 else None
    body = grp("Body", [*tor, put("hem_line", rot((3, 6, -3)), V(w[0], yt-.530, w[2]), [box("low", [0, 0, 0], [1, 1, 1], JAC)], mode="sub")])
    creases = [sl[q].ring(f"crease{q}{i}", u, .013, JAC, a0=95, a1=265, slant=s_, fade=True) for q in "LR" for i, (u, s_) in enumerate(((.40, .05), (.50, -.05), (.60, -.10)))]
    droop = [spl("droop"+q, [(*(P.J["elbow"+q]*(1-t)+P.J["wrist"+q]*t-V(0, d, 0)), r_) for t, d, r_ in ((.05, .055, .050), (.4, .085, .060), (.72, .075, .052), (.95, .03, .035))], JAC, .04) for q in "LR"]
    jac = [body, *[sl[q].shape("sleeve"+q, JAC, .025) for q in "LR"], *droop, *creases]
    S_ = Coat(tor, (w[0], w[2])); up = lambda n, pts, w_, c, **kw: ribbon(n, [S_.at(a, y, .006)[0][0] for a, y in pts], w_, c, **kw)
    # crossed collar with its white edge, cuffs, ribbon tied at the breast
    NF = SDF(tor+P.neck(SK)); N = 0; ca = lambda y, r_, a: (N[0]+r_*math.sin(a), N[1]+y, N[2]+r_*math.cos(a))
    nk = lambda n, r_, dr, c, y0: spl(n, [(*p, r_) for p in ([S_.at(a, y, dr)[0][0] for a, y in ((-16, 1.215), (2, 1.262), (17, 1.300))]+[ca(y+y0, .066+dr, a) for a, y in ((1.05, -.012), (1.75, .010), (2.6, .020), (3.6, .020), (4.5, .010), (5.2, -.012))]+[S_.at(a, y, dr)[0][0] for a, y in ((-17, 1.300), (-4, 1.262), (8, 1.232))])], c)
    cp = [(-.052, .215, .13), (-.020, .255, .13), (.022, .300, .11), (.060, .345, .06), (.070, .385, -.02), (.045, .415, -.085), (0, .425, -.105), (-.045, .415, -.085), (-.070, .385, -.02), (-.060, .345, .06), (-.034, .312, .10), (-.016, .285, .12)]
    line = lambda n, d_, lift, r_, c, a=0, b=99: spl(n, [(*p, r_) for p in snap(NF, [P.on("chest", (x*(1-d_*6), y+d_*(.9 if z_ > 0 else .5), z_)) for x, y, z_ in cp[a:b]], lift)], c)
    collar = [line("collar", 0, .001, .0155, PURP)]; white = [line("collar_edge", .017, .007, .0105, WHITE, 1, 11)]
    cuffs = [grp("cuff"+q, [spl("cuff", [[*sl[q].at(u)[:3], sl[q].at(u)[3]+.006] for u in (.90, .95, 1.0)], PURP), rod("open", sl[q].at(1)[:3]+sl[q].dir(1)*.012, sl[q].at(1)[:3]+sl[q].dir(1)*.2, .2, PURP, mode="sub")]) for q in "LR"]
    bk, ba = S_.frame(-3, 1.200, .012); K = Coat([sk, *tor], (w[0], w[2]))
    fall = lambda az, ys, l=.012: [K.at(a_, y, l)[0][0] for a_, y in zip(az, ys)]
    HB = SDF(P.hand("R", SK)+P.hand("L", SK)+[sl[q].shape("s", JAC) for q in "LR"]); 
    def over(pts, m):                                       # lift ribbons over the hands
        out = []
        for p in pts:
            p = V(p)
            for _ in range(60):
                if HB([p])[0] > m: break
                p = p+V(0, 0, .006)
            out.append(p)
        return out
    rib = [grp("bow", [grp("loop", [cyl("o", [0, 0, 0], .036, .024, RED, axis="z", round=.3), cyl("i", [0, 0, 0], .013, .1, RED, axis="z", mode="sub")], at=[.040, .004, .004], rotate=[0, 0, 0]), ball("knot", [0, 0, .008], [.036, .034, .030], RED)], at=bk, rotate=ba),
           ribbon("ribbon_long", fall((-4, -5, -6, -7, -6, -4), (1.195, 1.13, 1.05, .97, .86, .62)), .042, RED), ribbon("ribbon_short", fall((1, 3, 4, 4, 5), (1.195, 1.13, 1.05, .96, .74)), .042, "#bb4350")]
    # pendant: cord, jade ring, tassel
    ap = fall((10, 18, 24, 25, 25), (1.17, 1.10, 1.0, .90, .80), .008); pt = K.at(25, .83, .020)[0][0]
    nori = [spl("cord", [(*p, .010) for p in ap], GOLD)]; jade = [grp("jade", [S("cylinder", "ring", [0, 0, 0], [.058, .020, .058], JADE, axis="z", round=.4), cyl("hole", [0, 0, 0], .010, .1, JADE, axis="z", mode="sub")], at=R(pt), rotate=[-14, 24, 0])]
    tass = [spl("tassel", [(*(pt+V(.0, -.035, .003)), .012), (*(K.at(25, .72, .012)[0][0]), .021), (*(K.at(25, .60, .010)[0][0]), .024)], PURP)]
    hz = P.zf
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.040, line=.86, temple=.34, back=.16, part=0, strands=8)+[ball("bun", [0, .235, -.505], [.36, .27, .25], HAIR, blend=.03), *[spl(f"coil{i}", [(.205*math.cos(a)*r_, .235+.150*math.sin(a)*r_, -.565-.05*(1-r_), .036) for a in np.linspace(0, 2*math.pi, 9)], HAIR, .008) for i, r_ in enumerate((1, .5))]]), P.brows(HAIR, .62)]
    pin = [P.headgrp("Hairpin", [rod("pin", (-.36, .27, -.52), (.34, .22, -.52), .026, GOLD, round=1), ball("phoenix", [-.37, .27, -.52], [.13, .095, .095], GOLD), ball("jewel", [-.43, .275, -.52], .060, "#b0282a")]), P.headgrp("Earring", [ball("drop", [.0, 0, 0], [.04, .06, .04], GOLD)], ) if 0 else P.headgrp("Clip", [ball("clip", [0, .985, .235], [.075, .045, .075], GOLD)])]
    shoes = []; so = []
    for q in "LR": a, b = P.shoe(q, "#3f7f86", WHITE, toe=.030); shoes += a; so += b
    stock = [P.leg_tube(q, .006).shape("stocking"+q, WHITE) for q in "LR"]
    save("korean/props/people/woman_hanbok", C, "Mass: posed body, weight back, left foot forward under the skirt, hands folded, head bowed a little. Skirt: one bell core with 22 ridges of uneven depth, clipped level, hollow below over a petticoat. Jacket clipped short under the bust, sleeves with the hanging curve. Added: crossed collar, tied ribbon, pendant, chignon with a long pin. Not symmetric.",
         T("woman", ["hanbok", "korean woman", "lady", "noblewoman", "korean dress"], {"Skin": "flesh", "Silk_skirt": "silk", "Silk_jacket": "silk", "Silk_trim": "silk", "Cotton": "cotton", "Hair": "fur", "Gold": "gold", "Jade": "jade"}, setting=["home", "palace"]),
         [L("Skin", skin, .55), L("Silk_skirt", [sk, *rib], .55), L("Silk_jacket", jac, .55), L("Silk_trim", collar+cuffs+tass+shoes, .55), L("Cotton", [*white, *stock, *so], .85), L("Hair", hair, .5), L("Gold", pin+nori, .3, 1), L("Jade", jade, .3)])
    return P


# ---------------------------------------------------------------- Norse gear
def shield(RS, tones, M, at, paint=None, straps=False):
    """Round shield facing local z, centre on `at`: (wood, iron, paint) shapes. After no01.py."""
    d = lambda n, r, t, c, z=0, **k: cyl(n, [0, 0, z], r, t, c, axis="z", **k); n = 7; p = 2*(RS-.02)/n
    wood = [grp("planks", [*[box(f"plank{i}", [-(RS-.02)+p*(i+.5), 0, 0], [p-.009, 2*RS, .030], tones[i % len(tones)]) for i in range(n)], d("round", RS-.02, .2, tones[0], mode="intersect")]), d("backing", RS-.024, .018, WOOD_D), box("grip", [0, 0, -.052], [.036, .34, .034], WOOD_D, round=.6), box("grip_end", [0, .165, -.030], [.05, .07, .034], WOOD_D, mirror="y") if 0 else box("grip_foot", [0, 0, -.030], [.05, .38, .020], WOOD_D)]
    wood[2:] = [box("grip", [0, 0, -.058], [.034, .30, .034], WOOD_D, round=.6), box("grip_top", [0, .15, -.034], [.055, .07, .060], WOOD_D, round=.2), box("grip_low", [0, -.15, -.034], [.055, .07, .060], WOOD_D, round=.2)]
    iron = [grp("rim", [d("o", RS, .050, IRON, round=.25), d("i", RS-.034, .2, IRON, mode="sub")]), grp("rim_rivets", [ball("rivet", [0, 0, .025], .024, STEEL, repeat=rad(14, RS-.018, "z"))]),
            d("flange", .125, .020, IRON_D, z=.022, round=.2), grp("boss", [lathe("dome", [0, .04, 0], [[.092, -.04], [.087, -.01], [.066, .02], [.036, .038], [0, .046]], IRON_L)], at=[0, 0, .028], rotate=[90, 0, 0]), grp("boss_rivets", [ball("rivet", [0, 0, .034], .022, STEEL, repeat=rad(6, .108, "z"))])]
    if straps: iron += [box("strap_h", [0, 0, .018], [2*RS-.04, .042, .016], IRON_D), box("strap_v", [0, 0, .0185], [.042, 2*RS-.04, .016], IRON_D), *[grp("nails"+a, [ball("nail", [0, 0, .027], .021, STEEL, repeat=lin(*((7, 1, 1, .115, 0, 0) if a == "h" else (1, 7, 1, 0, .115, 0))))]) for a in "hv"]]
    P_ = [paint] if paint else []
    return [[put("Shield", M, at, x)] if x else [] for x in (wood, iron, P_)]


def mail(coat, c, y0, y1, half, x0=0):
    """Rows of rings over some cloth: two offset grids of long tubes, seen end on from the front and from the sides, clipped to a skin of the coat."""
    p, q = .040, .034; 
    ny = int((y1-y0)/(2*q))+1; nx = int(half/p)*2+1; ym = (y0+y1)/2
    rows = lambda ax, off, i: field_of_pins(f"rows{ax}{i}", "cube", (.037, .037), c, nx if ax == "z" else 11, ny, p, 2*q, ax, at=(x0+(off*p/2 if ax == "z" else 0), ym+off*q, off*p/2 if ax == "x" else 0), bevel=1, thickness=.45)
    return grp("Rings", [grp("front", [rows("z", 0, 0), rows("z", 1, 1), box("span", [x0, ym, 0], [.40, 3, 3], c, mode="intersect")]), grp("sides", [rows("x", 0, 0), rows("x", 1, 1), box("span", [x0, ym, 0], [.40, 3, 3], c, mode="sub")]), grp("clip", bigger(coat, .0065, c), mode="intersect")])


# ---------------------------------------------------------------- Viking warrior
def warrior_viking():
    SK, HAIR, HD, TUN, TRO, WRAP, GOLD = "#c98f6c", "#a65a2a", "#6e3517", "#5b6b3a", "#5a4a3c", "#a58f68", "#c09a42"
    d = unit((.02, .60, -.80)); G = V(-.245, 1.265, .285); RS = .43
    n = unit((.42, .10, .90)); SM = basis(V(0, 1, 0)-n*n[1], n); SC = V(.475, RS*.995, .215)
    P = Person(1.86, "m", 1.17, pelvis=dict(at=(-.03, 0), drop=.020, rot=(0, 10, -3)), chest=(-1, 4, 4), head=(3, 16, -3), head_size=.98,
               feet=dict(R=dict(at=(-.15, -.05), yaw=-22), L=dict(at=(.20, .09), yaw=26)),
               hands=dict(R=dict(grip=G, along=d, r=.020, fwd=(0, .8, .6)), L=dict(at=SC+V(-.012, RS+.032, -.105), fwd=(.25, -.22, .95), palm=(0, -1, -.25), pose="hold")), elbows=dict(R=(-.7, -1, .1), L=(1, .1, -.7)))
    P.report(); o = P.pelvis_[0]
    skin = P.face(SK, age=.7, nose=1.12, nose_w=1.15, brow=1.6, jaw=1.08, wide=1.03, lip="#a5624c", eye="#4a6a78", eye_h=.85)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    # mail shirt over a tunic
    tor = P.torso(IRON_D, .020); full = {q: P.arm_tube(q, .020) for q in "LR"}
    short = [Tube([[*full[q].at(u)[:3], r_] for u, r_ in ((0, .072), (.20, .079), (.38, .076), (.52, .078))], full[q].ref) for q in "LR"]
    sk = skirt("Mail_skirt", IRON_D, (o[0], 1.12, 0, .195, .158), (0, .70, .015, .262, .212), folds=9, r=(.018, .050), depth=.010, seed=3, press=[P.leg_tube(q, .030).shape("thigh"+q, IRON_D) for q in "LR"], press_blend=.06); sk["blend"] = .03
    coat = tor+[a.shape("sleeve", IRON_D, .03) for a in short]+[sk]; openings = [rod("sleeve_end"+str(i), a.at(1)[:3]-a.dir(1)*.012, a.at(1)[:3]+a.dir(1)*.09, .10, IRON_D, mode="sub") for i, a in enumerate(short)] if 0 else []
    rings = mail(coat, IRON_L, .69, 1.52, .44, o[0])
    tsk = skirt("Tunic", TUN, (o[0], .82, 0, .180, .140), (0, .545, .02, .275, .228), folds=15, r=(.016, .040), depth=.022, seed=9, press=[P.leg_tube(q, .024).shape("thigh"+q, TUN) for q in "LR"], press_blend=.05)
    tsl = [Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((.42, .062), (.60, .062), (.80, .054), (.955, .043))], P.arm_tube(q).ref) for q in "LR"]
    tunic = [tsk]+[a.shape("sleeve"+str(i), TUN) for i, a in enumerate(tsl)]+[a.ring(f"crease{i}{j}", u, .013, TUN, a0=60+40*j, a1=250+40*j, slant=(.06, -.06)[j % 2], fade=True) for i, a in enumerate(tsl) for j, u in enumerate((.30, .52, .72))]
    hemt = grp("tunic_band", [bigger([tsk], .007, "#b98a3a")[0], box("band", [0, .572, 0], [2, .030, 2], "#b98a3a", mode="intersect")]); cufft = [a.band("cuff_band", .93, .035, .007, "#b98a3a") for a in tsl]
    tro = [P.leg_tube(q, .018).shape("trouser"+q, TRO) for q in "LR"]; wraps = [Tube([P.leg_tube(q, .016).at(u) for u in np.linspace(.52, .99, 6)], P.leg_tube(q).ref).wrap("leg_wrap"+q, 0, 1, 7, .0145, WRAP, a0=40) for q in "LR"]
    shoes = []
    for q in "LR": a, b = P.shoe(q, LEA, LEA_D, shaft=(.90, .024)); shoes += a+b
    belt = P.belt(tor, LEA_D, .100, .055, .017, tilt=(0, 10, -2)); K = Coat(tor+[sk], (o[0], 0)); f, a = K.frame(2, 1.075, .020)
    buckle = grp("buckle", [box("frame", [0, 0, 0], [.075, .085, .022], GOLD, round=.35), box("hole", [.004, 0, 0], [.040, .050, .1], GOLD, mode="sub", round=.2), box("tongue", [.004, 0, .006], [.060, .014, .016], GOLD, round=.4)], at=f, rotate=a)
    end = ribbon("belt_end", [K.at(z_, y, .012)[0][0] for z_, y in ((9, 1.07), (12, 1.0), (12, .90), (13, .80))], .038, LEA_D); f, a = K.frame(44, 1.00, .034); pouch = grp("pouch", [ball("bag", [0, -.02, 0], [.135, .145, .080], LEA), box("flap", [0, .022, .010], [.130, .085, .070], LEA_D, round=.6), ball("toggle", [0, -.020, .046], .026, "#dccfae")], at=f, rotate=a)
    f, a = K.frame(-38, 1.03, .030); seax = [grp("Seax", [box("sheath", [0, 0, 0], [.30, .052, .030], LEA, round=.4), box("handle", [-.205, .002, 0], [.12, .034, .030], WOOD, round=.6)], at=f, rotate=a)]
    strap = [spl("shoulder_strap", [(*K.at(z_, y, .004)[0][0], .016) for z_, y in ((-62, 1.44), (-36, 1.36), (-12, 1.27), (14, 1.18), (40, 1.10))], LEA)]
    # axe over the shoulder
    b = unit(V(-1, .0, .02)-d*(V(-1, 0, .02)@d)); AM = np.column_stack([b, d, np.cross(b, d)]); hx = .56
    haft = put("Haft", AM, G, [spl("haft", [(0, -.20, 0, .025), (0, -.10, 0, .021), (0, .2, 0, .0195), (0, .45, 0, .021), (0, hx+.075, 0, .022)], WOOD)])
    web = lambda c, r0, r1: grp("web", [box("slab", [.12, hx-.045, 0], [.25, .34, .022], c), cyl("edge", [-.08, hx-.02, 0], r1, .2, c, axis="z", mode="intersect"), cyl("beard", [.075, hx-.205, 0], .150, .2, c, axis="z", mode="sub"), cyl("toe", [.045, hx+.185, 0], .150, .2, c, axis="z", mode="sub"), *([cyl("inner", [-.08, hx-.02, 0], r0, .3, c, axis="z", mode="sub")] if r0 else [])])
    axe_i = [put("Axe", AM, G, [web(IRON, 0, .275), cyl("eye", [0, hx, 0], .034, .085, IRON_L, round=.15), box("poll", [-.034, hx, 0], [.03, .06, .044], IRON_L, round=.2)])]; axe_s = [put("Axe_edge", AM, G, [grp("e", web(STEEL, .245, .312)["children"])])]
    # helmet: bowl of four plates, bands, brow ring, nose guard
    zc = -.065; prof = [[.430, .62], [.432, .72], [.405, .85], [.335, .98], [.215, 1.08], [.085, 1.135], [0, 1.15]]; lt = lambda n, g, c, **k_: lathe(n, [0, .88, 0], [R([max(0, r+g if i < 6 else 0), y-.88+(g if i == 6 else 0)]) for i, (r, y) in enumerate(prof)], c, **k_)
    helm = [P.headgrp("Helmet", [grp("bowl", [lt("bowl", 0, IRON), lathe("inside", [0, .7, 0], [[.395, -.2], [.395, .05], [.3, .20], [.05, .30]], IRON_D, mode="sub")], at=[0, 0, zc]), grp("bands", [grp("band", [lt("skin", .020, IRON_L), box("bar", [0, .9, .5], [.085, 1, 1], IRON_L, mode="intersect")], repeat=rad(4, 0))], at=[0, 0, zc]),
        grp("brow_ring", [cyl("o", [0, .665, 0], .460, .105, IRON_L, round=.12), cyl("i", [0, .665, 0], .40, .3, IRON_L, mode="sub")], at=[0, 0, zc]), box("nose_guard", [0, .52, .445], [.075, .30, .045], IRON_L, round=.25, rotate=[-7, 0, 0]), ball("knob", [0, 1.17, zc], [.11, .10, .11], IRON_L)])]
    helm_b = [P.headgrp("Helmet_rivets", [grp("rivets", [ball("rivet", [0, 0, .462], .040, GOLD)], at=[0, .665, zc], repeat=rad(12, 0)), *[spl("spectacle", [(.035, .585, .425, .026), (.13, .612, .405, .026), (.235, .59, .335, .026)], GOLD, mirror="x")]])]
    # hair behind, beard in locks with one thick plait
    z = P.zf; bl = []
    for i, x in enumerate((.055, .125, .185)): bl.append(spl(f"beard_lock{i}", [(x, .155+.05*i, z(x, .155+.05*i)+.002, .042), (x*1.08, .03+.03*i, .315-.07*i, .062-.006*i), (x*.9, -.11+.05*i, .32-.07*i, .046), (x*.5, -.24+.08*i, .335-.08*i, .015)], HAIR, .02, mirror="x"))
    beard = P.headgrp("Beard", [spl("chin", [(0, .125, z(0, .12)+.004, .040), (0, 0, .345, .080), (0, -.13, .355, .070)], HAIR), *bl, spl("sideburn", [(.262, .46, .06, .030), (.255, .33, .13, .040), (.215, .20, .20, .048)], HAIR, .02, mirror="x"),
        spl("moustache", [(.010, .268, z(.01, .268)+.018, .026), (.065, .250, z(.065, .25)+.022, .034), (.130, .180, z(.13, .19)+.022, .028), (.150, .07, .315, .013)], HAIR, .008, mirror="x"), *[spl(f"part{i}", [(x, .10+.04*i, .372-.05*i, .012), (x*1.05, -.02+.03*i, .405-.075*i, .013), (x*.8, -.14+.04*i, .385-.075*i, .012)], HD, .006, mirror="x", mode="sub") for i, x in enumerate((.035, .10, .165))], plait("plait", [(0, -.13, .36), (0, -.26, .385), (0, -.40, .385), (0, -.50, .375)], .058, 1.8, HAIR, tail=[(0, -.50, .375, .034), (0, -.57, .372, .046), (0, -.65, .368, .014)])])
    rng = P.headgrp("Beard_ring", [cyl("ring", [0, -.505, .375], .058, .055, GOLD, round=.3)])
    mane = P.headgrp("Mane", [spl("back", [(0, .50, -.36, .16), (0, .25, -.37, .17), (0, .02, -.36, .13)], HAIR), *[spl(f"mane{i}", [(x, .55, -.30+.35*x, .085), (x*1.12, .28, -.34+.45*x, .085), (x*1.05, .02, -.37+.45*x, .070), (x*1.15, -.17+.05*(i % 2), -.38+.45*x, .018)], HAIR, .02, mirror="x") for i, x in enumerate((.075, .20, .30))], *[spl(f"cut{i}", [(x, .48, -.46+.55*x*x*3, .014), (x*1.1, .22, -.49+.55*x*x*3, .016), (x*1.05, -.02, -.48+.55*x*x*3, .014)], HD, .008, mirror="x", mode="sub") for i, x in enumerate((.02, .13, .24))]])
    wood, iron, _ = shield(RS, ["#a8743f", "#97653a", "#b4824c", "#8c5c34"], SM, SC, straps=True)
    save("norse/props/people/warrior_viking", C, "Mass: broad posed body, weight on the right leg, bearded axe over the right shoulder, left hand on the rim of a round shield that stands on the ground. Mail = the coat with two offset ring grids clipped to its skin. Repeats: rings, planks, rivets, leg wraps as one winding strip. Cut: axe beard and toe, helmet bowl. Added: tunic below the mail, belt with pouch and seax, helmet, plaited beard. Not symmetric.",
         T("warrior", ["viking", "norseman", "viking warrior", "axeman", "raider"], {"Skin": "flesh", "Hair": "fur", "Mail": {"material": "wrought_iron", "hollow": True}, "Cloth_tunic": "wool", "Cloth_wraps": "wool", "Leather": "leather", "Iron": {"material": "iron", "hollow": True}, "Steel": "steel", "Bronze": "bronze", "Wood": "lumber"}, setting=["battlefield", "camp"]),
         [L("Skin", skin, .6), L("Hair", [beard, mane, P.brows(HAIR, 1.35, .5)], .85), L("Mail", coat+[rings], .5, .9), L("Cloth_tunic", tunic+tro, .9), L("Cloth_wraps", wraps+cufft, .9), L("Leather", [belt, end, pouch, *strap, *shoes], .7), L("Iron", helm+axe_i+iron, .45, 1), L("Steel", axe_s, .3, 1), L("Bronze", [buckle, rng, *helm_b], .35, 1), L("Wood", [haft, *wood, *seax], .75)])
    return P


# ---------------------------------------------------------------- shield-maiden
def shieldmaiden():
    SK, HAIR, HD, TUN, TRO, CLK, FUR, GOLD = "#d6a184", "#c79a55", "#8a6430", "#33606c", "#4b4038", "#6b2f3a", "#9d8b74", "#c09a42"
    d = unit((-.24, .88, -.40)); G = V(-.43, 1.475, .235); RS = .37
    n = unit((.50, .06, .86)); SM = basis(V(0, 1, 0)-n*n[1], n)@rot((0, 0, 14)); SC = V(.33, 1.04, .40)
    P = Person(1.72, "f", 1.04, pelvis=dict(at=(0, .02), drop=.075, rot=(4, -6, 3)), chest=(3, 12, 7), head=(-6, 14, 3),
               feet=dict(L=dict(at=(.115, .27), yaw=12), R=dict(at=(-.13, -.36), yaw=-34, heel=24)), knees=dict(L=(.25, 0, 1), R=(-.35, 0, 1)),
               hands=dict(R=dict(grip=G, along=d, r=.0185, fwd=(-.05, .42, .9)), L=dict(grip=SC-n*.058, along=SM[:, 1], r=.0175, fwd=n)), elbows=dict(R=(-.8, -1, -.2), L=(1, -.8, -.3)))
    P.report(); o = P.pelvis_[0]; w = P.J["waist"]
    skin = P.face(SK, lip="#b06050", eye="#3d6f7e", nose=.92, brow=1.2, smile=0, eye_h=.95, jaw=1.03)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    tor = P.torso(TUN, .012); sl = {q: P.arm_tube(q, 0, r=[.052, .054, .050, .046, .036]) for q in "LR"}
    sk = skirt("Skirt", TUN, (w[0], w[1]+.02, w[2], .150, .125), (o[0]-.02, .50, -.035, .290, .310), folds=13, r=(.012, .054), depth=.030, seed=12, ease=1.05, press=[P.leg_tube(q, .024).shape("thigh"+q, TUN) for q in "LR"], press_blend=.05); sk["blend"] = .02
    tunic = tor+[sl[q].shape("sleeve"+q, TUN, .025) for q in "LR"]+[sk]+[sl[q].ring(f"crease{q}{i}", u, .012, TUN, a0=80+30*i, a1=270+30*i, slant=(.05, -.05)[i % 2], fade=True) for q in "LR" for i, u in enumerate((.36, .48, .60))]
    band = grp("hem_band", [bigger([sk], .007, "#d3b06a")[0], box("band", [0, .535, 0], [2, .032, 2], "#d3b06a", mode="intersect")])
    # leather vest of overlapping scales rows, belt, bracers
    vt = P.torso(LEA_D, .026, arms=False); cutv = [put("arm"+q, np.eye(3), P.J["shoulder"+q]+V(0, .0, 0), [ball("arm_hole", [0, 0, 0], [.17, .25, .30], LEA)], mode="sub") for q in "LR"]+[put("low", P.pelvis_[1], o+P.pelvis_[1]@V(0, -.50, 0), [box("low", [0, 0, 0], [2, 1, 2], LEA)], mode="sub"), put("neck_cut", P.chest_[1], P.on("chest", (0, .43, .06)), [ball("neck", [0, 0, 0], [.21, .24, .24], LEA)], mode="sub")]
    rows = put("rows", P.chest_[1], P.J["waist"], [grp("g", [box("line", [0, .13, 0], [1, .011, 1], LEA_D)], repeat=None)]) if 0 else None
    vc = Coat(vt, (w[0], w[2])); lines = []
    vest = [grp("Vest", vt+cutv)]
    seams = [put(f"row{i}", P.chest_[1], P.on("chest", (0, y, 0)), [box("row", [0, 0, 0], [1, .30, 1], LEA)], mode="seam", blend=.007) for i, y in enumerate(())]
    lam = grp("Plates", [grp("grid", [field_of_pins("a", "cylinder", (.050, .092), "#9c6238", 9, 4, .056, .112), field_of_pins("b", "cylinder", (.050, .092), "#9c6238", 9, 4, .056, .112, at=(.028, .056, 0))], at=R(P.on("chest", (0, .085, 0))), rotate=euler(P.chest_[1])), grp("clip", bigger(vt, .0065, "#9c6238")+cutv, mode="intersect")])
    belt = P.belt(vt, LEA_D, .085, .050, .012); K = Coat(vt+[sk], (w[0], w[2])); f, a = K.frame(4, w[1]-.020, .020)
    buckle = grp("buckle", [cyl("o", [0, 0, 0], .042, .022, GOLD, axis="z", round=.3), cyl("i", [0, 0, 0], .024, .1, GOLD, axis="z", mode="sub"), box("tongue", [0, 0, .006], [.072, .014, .016], GOLD, round=.4)], at=f, rotate=a)
    end = ribbon("belt_end", [K.at(z_, y, .012)[0][0] for z_, y in ((11, w[1]-.03), (14, w[1]-.11), (16, w[1]-.22), (17, w[1]-.32))], .034, LEA_D)
    hp = K.at(72, w[1]-.06, .030)[0][0]; sd = unit((.10, -.80, -.55)); scab = [rod("scabbard", hp-sd*.06, hp+sd*.58, .024, LEA, round=.4)]; scb = [rod("chape", hp+sd*.52, hp+sd*.60, .028, GOLD, round=.5), rod("throat", hp-sd*.07, hp-sd*.03, .028, GOLD, round=.2)]
    brac = []
    for q in "LR":
        T_ = Tube([[*sl[q].at(u)[:3], sl[q].at(u)[3]+.008] for u in (.60, .76, .93)], sl[q].ref); brac += [T_.shape("bracer"+q, LEA), T_.band("strap_a"+q, .25, .018, .007, LEA_D), T_.band("strap_b"+q, .75, .018, .007, LEA_D)]
    tro = [P.leg_tube(q, .014).shape("trouser"+q, TRO) for q in "LR"]; boots, bf = [], []
    for q in "LR":
        a, b = P.shoe(q, LEA, LEA_D, shaft=(.60, .022)); boots += a+b; T_ = P.leg_tube(q, .024)
        bf.append(spl("boot_fur"+q, [(*T_.at(u)[:3], T_.at(u)[3]+g_) for u, g_ in ((.585, .006), (.615, .018), (.655, .013))], FUR))
    # short cloak thrown back, fur collar
    sl_, sr_ = P.on("chest", (.17, .37, -.03)), P.on("chest", (-.17, .37, -.03))
    def path(s, t):
        a = math.pi*(s-.5); top = P.on("chest", (.185*math.sin(a), .375+.02*math.cos(a), -.035-.085*math.cos(a))); wide = .185+.22*t**1.1
        return (top[0]*(1-t*.3)+(math.sin(a)*(wide-.13)-.05)*t, top[1]+(.62-top[1])*t+.03*math.sin(s*7)*t, top[2]-(.16+.20*math.cos(a))*t**1.25)
    clo = cloak("Cloak", CLK, path, folds=15, r=(.024, .038), seed=5, blend=.024)
    fur = []
    for ring_, (r0, y0, r1, y1, m) in enumerate(((.088, .400, .185, .325, 16), (.070, .425, .135, .390, 13))):
        for i in range(m):
            a = 2*math.pi*(i+.5*ring_)/m; e = 1.28; g = lambda r_, y: P.on("chest", (r_*e*math.sin(a), y-(.045 if math.cos(a) > .3 else 0)*(r_/r1), -.018+r_*math.cos(a)*(.92 if math.cos(a) > 0 else .80))); fur.append((g(r0, y0), g((r0+r1)/2, (y0+y1)/2+.022), g(r1, y1), .030, .010))
    furs = [locks("Fur_collar", fur, FUR, blend=.005)]; f, a = Coat([furs[0]], (P.J["neck"][0], P.J["neck"][2])).frame(16, P.J["neck"][1]-.060, .006)
    brooch = grp("brooch", [cyl("disc", [0, 0, 0], .036, .020, GOLD, axis="z", round=.3), cyl("sunk", [0, 0, .010], .022, .012, BRASS_D, axis="z", mode="sub"), ball("stone", [0, 0, .006], [.026, .026, .022], "#9c2f33")], at=f, rotate=a)
    # hair: parted, two plaits over the front
    pl = []
    CH = Coat(vt+furs+tor, (w[0], w[2]))
    for sg in (1, -1):
        a = P.on("head", (sg*.33, .30, .02)); b = P.on("head", (sg*.40, .04, .10)); az = [sg*x+6 for x in (30, 27, 24)]; q = [a, b]+[CH.at(z_, y, .024)[0][0] for z_, y in zip(az, (w[1]+.315, w[1]+.235, w[1]+.15))]
        e = q[-1]; t_ = CH.at(az[-1]-1, w[1]+.075, .020)[0][0]; pl.append(plait("plait"+("L" if sg > 0 else "R"), q, .024, 4.2, HAIR, tail=[(*e, .013), (*((e+t_)/2), .017), (*t_, .010)]))
        pl.append(("tie", e))
    ties = [spl("tie", [(*(e+V(0, .010, 0)), .021), (*(e-V(0, .010, 0)), .021)], "#9c2f33") for _, e in pl[1::2]]; pl = pl[0::2]
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.050, line=.85, temple=.30, back=.12, part=.03, strands=8)+[spl("side", [(.27, .60, .16, .050), (.335, .43, .06, .060), (.335, .28, .02, .055)], HAIR, .03, mirror="x")]), *pl, P.brows(HD, .85, .5)]
    circ = P.headgrp("Circlet", [*[x for x in bigger(hair_cap(GOLD, GOLD, grow=.050, strands=0, part=None)[:2], .020)], box("slab", [0, .800, 0], [2, .045, 2], GOLD, mode="intersect", rotate=[7, 0, 0])])
    # sword
    WM_ = basis(d, (.35, 0, 1)); L0 = .085; B = .66
    half = lambda c: grp("half", [box("bar", [.0, L0+B/2, 0], [.120, B, .020], c), box("edge", [.079, L0+B/2, 0], [.06, B*1.2, .1], c, mode="sub", rotate=[0, 0, 1.6]), box("tip", [.052, L0+B+.005, 0], [.06, .26, .1], c, mode="sub", rotate=[0, 0, 24]), *[box(f"bevel{i}", [.050, L0+B/2, s_*.0150], [.05, B*1.2, .02], "#d0d4d8", mode="sub", rotate=[0, s_*17, 1.6]) for i, s_ in enumerate((1, -1))]], mirror="x")
    sword_s = [put("Blade", WM_, G, [half(STEEL), box("fuller", [0, L0+.26, .012], [.020, .50, .010], "#7c8288", mode="sub", round=.4, mirror="z")])]
    sword_i = [put("Hilt", WM_, G, [box("guard", [0, .078, 0], [.175, .026, .038], GOLD, round=.35), box("upper", [0, -.072, 0], [.088, .022, .036], GOLD, round=.35), S("cylinder", "pommel", [0, -.092, 0], [.078, .034, .052], GOLD, axis="z", round=.35)])]; sword_l = [put("Grip", WM_, G, [rod("grip", (0, -.07, 0), (0, .07, 0), .0175, LEA_D)])]
    # shield with a painted wheel
    fr, Rr = .024, RS-.034
    petal = grp("wheel", [grp("petal", [cyl("a", [Rr*.52, 0, .014], Rr*.50, .012, "#e2d3a4", axis="z"), cyl("b", [Rr*.42, -Rr*.26, .014], Rr*.47, .1, "#e2d3a4", axis="z", mode="sub")], repeat=rad(6, 0, "z")), cyl("in", [0, 0, 0], Rr, 1, "#e2d3a4", axis="z", mode="intersect")])
    wood, iron, paint = shield(RS, ["#9c3a2e", "#8f3228", "#a64234"], SM, SC, paint=petal)
    save("norse/props/people/shieldmaiden", C, "Mass: posed body in a long stride, weight on the bent front leg, heel lifted behind, sword raised, shield on the left fist. Tunic skirt: core and ridges pressed by both thighs. Vest: torso shell with arm and neck holes, plates = two offset grids clipped to it. Cloak: ridges side by side blended to one sheet. Added: fur collar of tapered tufts, two plaits, painted shield, bracers, boots. Not symmetric.",
         T("warrior", ["shield-maiden", "viking woman", "valkyrie", "norse warrior", "swordswoman"], {"Skin": "flesh", "Hair": "fur", "Cloth_tunic": "wool", "Cloth_cloak": "wool", "Cloth_band": "wool", "Fur": "fur", "Leather": {"material": "leather"}, "Iron": {"material": "iron", "hollow": True}, "Steel": "steel", "Bronze": "bronze", "Wood": {"material": "lumber", "finish": ["painted"]}, "Paint": {"material": "lumber", "finish": ["painted"]}}, setting=["battlefield", "camp"]),
         [L("Skin", skin, .55), L("Hair", hair, .75), L("Cloth_tunic", tunic+tro, .9), L("Cloth_cloak", [clo], .9), L("Cloth_band", [band, *ties], .85), L("Fur", furs+bf, .95), L("Leather", vest+[lam, belt, end]+brac+boots+scab+sword_l, .65), L("Iron", iron, .45, 1), L("Steel", sword_s, .3, 1), L("Bronze", [buckle, brooch, circ, *sword_i, *scb], .35, 1), L("Wood", wood, .75), L("Paint", paint, .8)])
    return P


# ---------------------------------------------------------------- djembe drummer
def drummer_djembe():
    SK, ROBE, GOLD, CREAM, TRO, HAIR, DW, DL, HIDE, CORD, RUST = "#5f3a27", "#2b4680", "#dba636", "#efe3c4", "#d9c9a3", "#1c1614", "#8a4f2c", "#b57a45", "#e0cda4", "#d8c28c", "#b5482c"
    u = unit((0, .945, .32)); HC = V(.0, .955, .415); DM = basis(u, (0, 0, 1)); LD = .66; DO = HC-u*LD      # drum: head centre, foot
    P = Person(1.74, "m", .97, pelvis=dict(at=(0, -.06), drop=.075, rot=(8, 6, 2)), chest=(13, 10, -4), head=(4, 14, 8),
               feet=dict(L=dict(at=(.235, .10), yaw=30), R=dict(at=(-.23, .0), yaw=-32)), knees=dict(L=(.6, 0, 1), R=(-.6, 0, 1)),
               hands=dict(R=dict(at=HC+DM@V(-.165, .030, -.085), fwd=DM@V(.72, -.05, .69), palm=-u, pose="flat"), L=dict(at=HC+DM@V(.225, .230, -.075), fwd=(-.40, .42, .82), palm=(-.15, -.90, .45), pose="open")), elbows=dict(R=(-1, -.3, -.6), L=(1, -.2, -.6)))
    P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    skin = P.face(SK, lip="#7d4538", eye="#21140e", white="#ece4d6", nose=.95, nose_w=1.45, lips=1.3, smile=1, jaw=1.0, brow=.8, cheeks=1.15, eye_h=.85)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)+P.foot("L", SK)+P.foot("R", SK)+[P.arm_tube(q).shape("arm"+q, SK, .012) for q in "LR"]
    Pd = [[.142, 0], [.145, .025], [.118, .09], [.090, .17], [.076, .25], [.080, .30], [.108, .34], [.150, .40], [.172, .48], [.179, .56], [.182, .64]]; rp = lambda y: float(np.interp(y, [p[1] for p in Pd], [p[0] for p in Pd]))
    # robe: loose body, wide half sleeves, knee-length skirt pushed back by the drum
    tor = P.torso(ROBE, .022, waist=1.12); s0 = {q: P.arm_tube(q) for q in "LR"}
    sl = {q: Tube([[*(s0[q].at(t)[:3]+V(0, -dy, 0)), r_] for t, r_, dy in ((0, .060, 0), (.18, .078, .008), (.36, .094, .020), (.52, .108, .030))], s0[q].ref) for q in "LR"}
    press = grp("drum_press", [lathe("press", [0, .33, 0], [R([r+.014, y-.33]) for r, y in Pd], ROBE)], at=R(DO), rotate=euler(DM), mode="sub", blend=.02)
    sk = skirt("Skirt", ROBE, (w[0], w[1]+.02, w[2]+.005, .185, .150), (o[0], .47, o[2]+.045, .335, .205), folds=13, r=(.016, .054), depth=.028, seed=21, press=[P.leg_tube(q, .026).shape("thigh"+q, ROBE) for q in "LR"], press_blend=.05); sk["blend"] = .04
    solid = tor+[sl[q].shape("sleeve"+q, ROBE, .03) for q in "LR"]+[sk]
    ends = []
    for q in "LR":
        e, dd = sl[q].at(1), sl[q].dir(1); ends += [rod("sleeve_end"+q, e[:3]-dd*.005, e[:3]+dd*.12, .16, ROBE, mode="sub"), rod("sleeve_bore"+q, e[:3]-dd*.065, e[:3]+dd*.05, .084, "#1b2d54", mode="sub")]
    S_ = Coat(solid, (w[0], w[2])); fold = [S_.fold(f"pull{i}", pts, .017, ROBE) for i, pts in enumerate(([(-30, 1.27), (-20, 1.17), (-16, 1.06)], [(34, 1.26), (24, 1.16), (18, 1.05)], [(150, 1.26), (165, 1.13), (175, 1.0)], [(212, 1.26), (200, 1.14), (192, 1.02)]))]
    robe = [*solid, *fold, press]+[grp("cut_"+e["name"], [{**e, "mode": "add"}], mode="sub") for e in ends]
    # pattern: hem and cuff bands, a row of triangles, yoke round the neck: each colour one group clipped by the robe's skin
    skin_ = lambda c, g: grp("clip", [bigger([sk], g, c)[0], press], mode="intersect")
    hem1 = grp("hem_gold", [grp("bands", [box("band_a", [0, .492, 0], [2, .044, 2], GOLD), box("band_b", [0, .625, 0], [2, .024, 2], GOLD)]), skin_(GOLD, .008)])
    tri = lambda ax: grp("tri"+ax, [grp("t", [box("diamond", [0, 0, 0], [.056, .056, 1.4], CREAM, rotate=[0, 0, 45])], repeat=lin(9, 1, 1, .088, 0, 0))], rotate=[0, 0 if ax == "z" else 90, 0], at=[0, .565, 0])
    hem2 = grp("hem_cream", [grp("front", [tri("z"), box("mid", [o[0], .565, 0], [.58, 1, 3], CREAM, mode="intersect")]), grp("side", [tri("x"), box("mid", [o[0], .565, 0], [.58, 1, 3], CREAM, mode="sub")]), skin_(CREAM, .0075)])
    cuff = [spl("cuff_gold"+q, [[*sl[q].at(t)[:3], sl[q].at(t)[3]+.007] for t in (.86, .92, .98)], GOLD) for q in "LR"]
    cuff = [grp("cuff"+q, [rod("band", sl[q].at(.86)[:3], sl[q].at(.985)[:3], sl[q].at(.93)[3]+.009, GOLD, round=.1), rod("bore", sl[q].at(.8)[:3], sl[q].at(.99)[:3]+sl[q].dir(1)*.05, .083, GOLD, mode="sub")]) for q in "LR"]
    ch = P.frame("chest")
    yoke = lambda c, g, sc: grp("yoke", [grp("form", [grp("y", [cyl("round", [0, .400, 0], .122*sc, 1, c, axis="z"), box("placket", [0, .255, .5], [.105*sc, .26, 1], c, round=.0), box("point", [0, .125, .5], [.0742*sc, .0742*sc, 1], c, rotate=[0, 0, 45])], **ch)]), grp("clip", bigger(tor, g, c), mode="intersect")])
    yk = [yoke(GOLD, .008, 1.0)]; yk2 = [yoke(RUST, .0125, .70)]
    # drum
    lt = lambda n, pr, c, **k_: lathe(n, [0, .33, 0], [R([r, y-.33]) for r, y in pr], c, **k_); hoop = lambda n, y, r_, t_, c, **k_: {"name": n, "preset": "torus", "at": [0, y, 0], "major": r_, "minor": t_, "color": c, **k_}
    zz = [rod(f"zig{i}", (rp(a)*math.sin(s_*h), a, rp(a)*math.cos(s_*h)), (0, b, rp(b)), .009, DL, mode="sub") for i, (a, b, s_, h) in enumerate(((.060, .130, 1, math.pi/8), (.060, .130, -1, math.pi/8)))]
    drum = [put("Drum", DM, DO, [lt("shell", Pd, DW), lt("foot_bore", [[.112, -.02], [.085, .09], [.05, .22], [0, .27]], "#4a2a18", mode="sub"), *[ring(f"line{i}", y-.005, y+.005, .2, rp(y)-.007, DL, mode="sub") for i, y in enumerate((.040, .155, .190))], *[grp("zigs"+str(i), [{**z_, "mode": "add"}], repeat=rad(8, 0), mode="sub") for i, z_ in enumerate(zz)]])]
    head = [put("Drum_head", DM, DO, [lathe("skin", [0, .645, 0], [[.184, -.025], [.194, -.010], [.194, .006], [.184, .013], [0, .015]], HIDE)])]
    ys = (.395, .48, .56, .618); cords = [grp(f"cords{s_}{i}", [rod("cord", (( rp(ys[i])+.010)*math.sin(s_*a0), ys[i], (rp(ys[i])+.010)*math.cos(a0)), ((rp(ys[i+1])+.010)*math.sin(s_*a1), ys[i+1], (rp(ys[i+1])+.010)*math.cos(a1)), .0085, CORD, round=1)], repeat=rad(12, 0)) for s_ in (1, -1) for i in range(3) for a0, a1 in [[(1-t_)*math.pi/12*.9+.02 for t_ in ((ys[j]-ys[0])/(ys[3]-ys[0]) for j in (i, i+1))]]]
    rope = [put("Drum_ropes", DM, DO, [hoop("hoop_top", .618, .192, .013, CORD), hoop("hoop_low", .392, rp(.392)+.006, .013, CORD), hoop("hoop_waist", .345, rp(.345)+.004, .011, CORD), *cords])]
    sp = lambda sg: V(DO+DM@V(sg*.192, .60, -.045)); C2 = Coat(tor, (w[0], w[2])); nb = P.on("chest", (0, .425, -.070))
    side = lambda sg: [sp(sg), *[C2.at(a_, y, .008)[0][0] for a_, y in ((sg*30+6, w[1]+.12), (sg*31+6, w[1]+.24))], P.on("chest", (sg*.090, .425, -.010))]
    strap = [spl("strap", [(*p, .0135) for p in side(1)+[nb]+side(-1)[::-1]], RUST)]
    # trousers, cap, bracelets, beads
    tro = [Tube([[*P.leg_tube(q).at(t)[:3], r_] for t, r_ in ((0, .10), (.25, .098), (.5, .085), (.72, .078), (.90, .070))], P.leg_tube(q).ref) for q in "LR"]
    trs = [t.shape("trouser"+q, TRO, .02) for q, t in zip("LR", tro)]+[t.ring(f"tr_crease{i}{j}", a_, .013, TRO, a0=30+60*j, a1=230+60*j, slant=.03, fade=True) for i, t in enumerate(tro) for j, a_ in enumerate((.70, .80, .90))]
    zc = -.045; cp = [[.425, .67], [.436, .72], [.430, .95], [.410, 1.03], [.35, 1.075], [0, 1.09]]; T0 = dict(at=[0, 0, 0], rotate=[-2, 0, 5]); cl = lambda n, g, c, **k_: lathe(n, [0, .88, zc], [R([max(0, r+g) if r else 0, y-.88+(g if not r else 0)]) for r, y in cp], c, **k_)
    cap = [P.headgrp("Cap", [grp("cap", [cl("cap", 0, ROBE)], **T0)])]
    capg = [P.headgrp("Cap_gold", [grp("bands", [cyl("low", [0, .705, zc], .447, .052, GOLD, round=.2), cyl("high", [0, .985, zc], .436, .040, GOLD, round=.2)], **T0)])]
    capc = [P.headgrp("Cap_cream", [grp("tris", [grp("tri", [box("diamond", [0, 0, .408], [.115, .115, .070], CREAM, rotate=[0, 0, 45])], at=[0, .845, zc], repeat=rad(12, 0))], **T0)])]
    hair = [P.headgrp("Hair", [ball("cap_hair", [0, .60, -.085], [.665, .60, .825], HAIR), ball("face_cut", [0, .40, .42], [.68, .85, .66], HAIR, mode="sub"), box("low", [0, -.17, 0], [2, 1, 2], HAIR, mode="sub", blend=.03)]), P.brows(HAIR, .95, -.3), P.headgrp("Beard", [spl("goatee", [(0, .118, P.zf(0, .118)-.012, .036), (0, .040, P.zf(0, .05)-.008, .052)], HAIR), spl("jawline", [(.05, .050, P.zf(.05, .06)-.022, .040), (.15, .085, .225, .034), (.225, .20, .115, .030), (.265, .36, .03, .024)], HAIR, .02, mirror="x")])]
    brace = [s0["R"].band("bracelet", .90, .024, .011, "#b08d3f", round=.5), s0["L"].band("bracelet2", .90, .018, .011, "#b08d3f", round=.5), s0["L"].band("bracelet3", .84, .018, .011, "#b08d3f", round=.5)]
    save("african/props/people/drummer_djembe", C, "Mass: posed body leaning over the drum, knees bent and apart, one hand flat on the skin, the other lifted. Drum: goblet lathe, hung on a strap round the neck, its foot clear of the ground between the shins. Robe: loose body, wide sleeves with a bore, skirt with ridges pressed back by the drum (cut with the drum's own form). Pattern: each colour one group of prisms clipped by the robe's skin. Repeats: cords, zigzag, cap triangles.",
         T("drummer", ["djembe player", "musician", "african drummer", "man with drum", "percussionist"], {"Skin": "flesh", "Hair": "fur", "Cloth_robe": "cotton", "Cloth_gold": "cotton", "Cloth_cream": "cotton", "Cloth_rust": "cotton", "Wood": {"material": "lumber", "hollow": True}, "Leather": "rawhide", "Rope": "rope", "Brass": "brass"}, setting=["town", "market"]),
         [L("Skin", skin, .5), L("Hair", hair, .9), L("Cloth_robe", robe+cap, .85), L("Cloth_gold", [hem1, *cuff, *yk, *capg], .8), L("Cloth_cream", [hem2, *trs, *capc], .9), L("Cloth_rust", [*yk2, *strap], .85), L("Wood", drum, .55), L("Leather", head, .7), L("Rope", rope, .85), L("Brass", brace, .35, 1)])
    return P


DIRS = {"warrior_armoured": "korean", "woman_hanbok": "korean", "warrior_viking": "norse", "shieldmaiden": "norse", "drummer_djembe": "african"}
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS: globals()[i]()
