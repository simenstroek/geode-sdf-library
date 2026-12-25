"""REDO 44: princess, witch, giant, devil, monster, ghost, hand puppet.
Usage: python tools/designs/redo44.py [name ...]   (writes the candidate; no name: all)
People: people.py's posed body (giant: drawn at 1.9 m and enlarged by its group), a face each, garments as that body a little larger, hanging cloth from `skirt` and `cloak`."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, snap, lens, ik as ik44, skirt, cloak, plait, oval_lathe
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from redo01 import dressed, torso_part, button, patch_on, shoes, swept, hs
from redo07 import child_head, child_brows, Kid, Env, flip, softfold, stitch, tier, soft
from redo10 import poly
from redo18 import over_, eye_pair
from redo22 import adult_head, adult_brows, spot
from redo37 import curls
from animal_kit import patches as patch44
m_ = dict(mirror="x")
front, back, over, look, wrap, tone, shade = B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
DE = "everyday/props/decor/"
CER = {"material": "ceramic", "finish": ["painted"]}
def out(d, cand, about, what, aka, lay, mats=None, up=0, size=1, rough=.25):
    """One group a layer, lifted by `up`, enlarged by `size`; nothing below the floor."""
    mats = mats or {}; Ls = []
    for n, k in lay.items():
        g = grp("Figure", k, at=[0, up, 0]); Ls.append(L(n, [grp("Life_size", [g], size=size)] if size != 1 else [g], *((.3, .9) if n.startswith("Gold") else (rough,))))
    save(d, cand, about, T("figurine", aka, {n: mats.get(n, CER) for n in lay}, setting=["home"], depicts=what), Ls)
def ray(F, o, d): P, N = F.hits([o], [d]); return P[0], N[0]
def slerp(a, b, t): w = math.acos(np.clip(a@b, -1, 1)); return (a*math.sin((1-t)*w)+b*math.sin(t*w))/math.sin(w)
def head_at(P, d, c, p, w, up=0, size=1):
    a = (P.on("head", p)+V(0, up, 0))*size; f = P.head_[1][:, 2]; spot(d, c, a, w*P.hs*size, [f[0], 0, f[2]])


# ================================================================ princess
def princess():
    SK, LIP, HA, HL, OV, OD, UN, UD, BO, GO, GD, LA = "#c98d68", "#b8565a", "#2f2220", "#43302b", "#a93f68", "#7c2b4c", "#f0c3cb", "#d495a3", "#b94873", "#e2b64c", "#b98c34", "#f6ece2"
    P = Person(1.46, "f", .94, head_size=1.16, pelvis=dict(at=(0, 0), drop=0, rot=(0, 4, 2)), chest=(-3, -3, -2), head=(-1, -9, -5),
               hands=dict(L=dict(at=(.318, .770, .085), fwd=(.50, -.80, .30), palm=(-.45, -.35, -.80), pose="hold"), R=dict(at=(-.352, .905, .120), fwd=(-.72, .02, .62), palm=(.10, -1, .12), pose="flat")), elbows=dict(L=(.7, .1, -.8), R=(-.45, -.5, -1)))
    P.report(); k = P.k; W = P.J["waist"]; wy = W[1]; hs_ = P.hs
    head, HF, z = child_head(SK, "#5a7a4a", LIP, lash=1, smile=1.15, look=(-.004, 0))
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *[x for x in P.torso(SK, 0) if x["name"][:4] in ("Ches", "delt")]]
    AR = [x*k*.92 for x in (.050, .049, .040, .041, .029)]
    for q in "LR": skin += [P.arm_tube(q, 0, AR).shape("arm"+q, SK, .02), *P.hand(q, SK)]
    # bodice: heart-shaped neckline, a point over the skirt, seams, lacing of small gold studs
    body = [x for x in P.torso(BO, .008, waist=.93) if x["name"][:4] != "delt"]; cb = [x for x in body if x["name"] != "Pelvis"]; Y0 = P.on("chest", (0, .232, 0))[1]; cx = P.on("chest", (0, .23, 0))[0]
    top = lambda g=0: grp("neckline", [box("below", [cx, Y0-1+g, 0], [2, 2, 2], BO), cyl("heart", [cx+.050, Y0-.026, .25], .052+g, .5, BO, axis="z"), cyl("heart2", [cx-.050, Y0-.026, .25], .052+g, .5, BO, axis="z")], mode="intersect")
    # skirts
    sc = (0, .018); U = skirt("Under", UN, (W[0], wy-.060, W[2]+.006, .128, .108), (sc[0], 0, sc[1], .435, .405), folds=5, r=(.014, .046), ease=.80, seed=3, depth=.014, arc=(-26, 26), under=UD, inner=.04, blend=.038, drift=5)
    O = skirt("Over", OV, (W[0], wy-.004, W[2]+.004, .112, .092), (sc[0], 0, sc[1]-.012, .470, .440), folds=14, r=(.016, .072), ease=.74, seed=11, depth=.034, arc=(31, 329), under=OD, inner=.04, blend=.030, drift=6)
    h = P.hand_["L"]; hp = h[0]+h[1]@V(0, .60, .30)*h[2]
    lift_ = spl("lifted_fold", [(W[0]+.085, wy-.03, .02, .026), (.215, wy-.060, .055, .034), (*(hp+V(-.004, -.004, 0)), .020), (hp[0]+.025, .52, .080, .044), (.425, .26, .070, .060), (.455, -.05, .060, .072)], OV, .050); O["children"][-2:-2] = [lift_, spl("lifted_web", [(W[0]+.090, wy-.07, .010, .034), (.205, .735, .030, .042), (.290, .610, .050, .042), (.350, .42, .050, .050), (.40, .20, .04, .05)], OV, .050)]
    op = [(-.022, wy+.02), (.022, wy+.02), (.215, -.10), (-.215, -.10)]; over = grp("Overskirt", [O, poly("opening", op, 0, 1.2, OD, mode="sub", blend=.012)]); OF = SDF([O])
    trim = []
    for sg in (1, -1):
        pts = []
        for i, y in enumerate(np.linspace(wy-.055, .030, 17)):
            x = sg*(.030+(wy-y)*.2125+.004); q, n = ray(OF, (x, y, 1.2), (0, 0, -1)); pts.append((*(q+n*(.002 if i % 2 else -.004)+V(sg*(.007 if i % 2 else -.004), 0, 0)), .0135+.004*(i/16)))
        trim.append(spl(f"edge{sg}", pts, LA))
    UF = Coat([U], sc)
    trim += [over_("Ribbon", [x for x in U["children"]], [box("w", [0, y, .3], [.62, h_, .6], OV) for y, h_ in ((.150, .020), (.105, .009))], .0045, BO, .003)]
    for y in (.60, .455, .30): q, n = ray(SDF([U]), (0, y, 1.2), (0, 0, -1)); s_ = 1+(.6-y)*1.1; trim.append(put("Bow", basis((0, 1, 0), unit(n*V(.25, 1, 1))), q+n*.011, [ball("knot", [0, 0, .004], [.017, .019, .018], BO), ball("loop", [.027, .005, .001], [.048, .030, .016], BO, rotate=[0, 0, 14], **m_), ball("dent", [.032, .006, .009], [.026, .012, .008], OD, rotate=[0, 0, 14], mode="sub", **m_), spl("tail", [(.004, -.004, 0, .0101), (.014, -.024, .001, .0101), (.022, -.046, .0, .0101)], BO, .002, **m_)], size=round(s_, 3)))
    # the bodice's point lies on the skirts
    pt = [(cx-.120, wy+.010), (cx+.120, wy+.010), (W[0]+.012, wy-.105), (W[0]-.012, wy-.105)]
    UO = SDF([U, O]); xs = np.linspace(-.10, .10, 9); ys = np.linspace(wy-.13, wy-.004, 7); prof = [[max(float(np.hypot(x-W[0], ray(UO, (x, y, 1.2), (0, 0, -1))[0][2]-W[2])) for x in xs if abs(x) < .012+(y-wy+.12))+.004, y] for y in ys]
    basque = grp("Basque", [poly("w", pt, 0, .35, BO), lathe("shell", [W[0], wy, W[2]], [R([q, y-wy]) for q, y in [*prof, [.094, wy+.012]]], BO, mode="intersect", blend=.008)]); BF = Coat(cb, (W[0], W[2]))
    bod = grp("Bodice", [*cb, top(), box("low", [0, wy-.52, 0], [1, 1, 1], BO, mode="sub"), *[stitch(BF, f"seam{a}", [(a*.62, wy+.012), (a*.8, wy+.06), (a*1.05, wy+.11), (a*1.25, wy+.15)], .0024, OD) for a in (32, -32)], stitch(BF, "back_seam", [(180, wy+y) for y in (.012, .06, .11, .16)], .0024, OD)])
    lace = grp("Neck_lace", [*bigger(cb, .0045, LA), top(.004), grp("inner", [*top(-.012)["children"]], mode="sub"), box("low", [0, wy-.45, 0], [1, 1, 1], LA, mode="sub")])
    sash = over_("Sash", [*cb, O["children"][0]], [put("tilt", rot((0, 0, 0)), (W[0], wy-.002, W[2]), [box("w", [0, 0, -.25], [.6, .030, .5], OD)])], .012, OD, .005)
    # bow behind, its tails on the skirt
    bk, bn = ray(SDF([O]), (W[0], wy-.02, -1.2), (0, 0, 1)); OC = Coat([O], sc)
    bow = [put("Back_bow", rot((6, 180, 0)), bk+V(0, .010, -.012), [ball("knot", [0, 0, .010], [.036, .042, .034], OD), B.muscle("loop", (.012, 0, 0), (.110, .020, .004), .032, .078, OD, .006, out=(0, 0, 1), **m_), B.muscle("dent", (.030, .006, .022), (.095, .020, .024), .014, .030, shade(OD, .75), .008, out=(0, 0, 1), mode="sub", **m_)]),
           *[OC.lay(f"bow_tail{sg}", [(180-sg*3, wy-.045), (180-sg*6, wy-.16), (180-sg*7, wy-.29), (180-sg*9, wy-.40)], [.014, .024, .028, .030], OD, lift=[-.002, -.012, -.016, -.018]) for sg in (1, -1)]]
    # short puffed sleeves, gathered into a band
    slv = []
    for q in "LR":
        t0 = P.arm_tube(q, 0, AR); pts = [(*t0.at(u)[:3], r) for u, r in ((.045, .042), (.115, .062), (.205, .064), (.275, .043))]; t = Tube(pts, t0.ref); slv.append(grp("Puff"+q, [t.shape("puff", BO, 0), *[spl(f"gather{i}", [(*t.on(u, an, l)[0], w) for u, l, w in ((.36, .004, .0102), (.62, .0070, .0102), (.84, .0045, .0102))], shade(BO, .82), .010, mode="sub") for i, an in enumerate(range(10, 370, 45))], t.band("band", .985, .016, .0045, LA, round=.5)]))
    # hair: combed back into a knot with a plait round it, a curl before each ear
    hc, he = V(0, .640, -.080), V(.412, .420, .478); g_ = unit(V(0, .62, -.80)); srf = lambda d, o=0: hc+d*(1/np.linalg.norm(d/he)+o)
    cap = [ball("cap", R(hc), R(2*he-.03), HA), ball("face_cut", [0, .330, .470], [.660, .860, .760], HA, mode="sub", blend=.02), box("low", [0, -.24, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.40, .40, .02], [.20, .26, .24], HA, mode="sub", blend=.02, **m_)]
    st = []
    for i, a in enumerate(((.085, .42, .90), (.30, .38, .87), (.52, .27, .80), (.72, .10, .64), (.92, -.02, .30), (.93, -.16, -.16), (.74, -.42, -.48), (.44, -.62, -.62), (.12, -.68, -.70))):
        a = unit(V(a)); st.append(spl(f"strand{i}", [(*srf(slerp(a, g_, t), o), w) for t, o, w in ((0, -.040, .034), (.16, -.030, .062), (.42, -.034, .076), (.70, -.024, .066), (.95, -.02, .040))], HL if i % 2 else HA, .006, **m_))
    kc = srf(g_, .055); Mk = basis(g_, (0, 1, .6)); ring_ = [tuple(kc+Mk@V(.185*math.sin(w), -.035, .185*math.cos(w))) for w in np.linspace(0, 2*math.pi, 13)]
    knot = [put("Knot", Mk, kc, [ball("ball", [0, .050, 0], [.330, .270, .330], HA), *[spl(f"coil{i}", [(.150*math.sin(w+i*2.1)*(1-.8*s_), .035+.155*s_, .150*math.cos(w+i*2.1)*(1-.8*s_), .046*(1-.45*s_)) for s_, w in zip(np.linspace(0, 1, 6), np.linspace(0, 3.4, 6))], HL if i == 1 else HA, .004) for i in range(3)]]), plait("Plait", ring_, .060, 7, HL, per=4, ref=g_)]
    curl_ = spl("ringlet", [(.352+.012*i/11+.030*math.sin(i*1.75), .600-.052*i, .215-.004*i+.030*math.cos(i*1.75), r) for i, r in enumerate((.020, .030, .036, .039, .040, .040, .039, .037, .034, .029, .022, .012))], HL, .0, **m_)
    hair = [P.headgrp("Hair", [*cap, *st, *knot, curl_]), P.headgrp("Brows", [child_brows("#2f2220", z, .85, -.4)])]
    # tiara on the crown of the head, before the knot; necklace, ear drops
    HS = SDF([*cap[:1], *[x for x in st[:6]]]); sp = lambda az, el, l: (lambda d: (lambda q, n: q+n*l)(*ray(HS, hc+d*1.6, -d)))(V(math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el))))
    el = lambda a: 50-20*(abs(a)/80)**2; tia = [spl("band", [(*sp(a, el(a), .012), .020) for a in np.linspace(-68, 68, 13)], GO), spl("band2", [(*(sp(a, el(a), .012)+V(0, .050*math.cos(math.radians(a)), .004)), .013) for a in np.linspace(-62, 62, 11)], GO)]
    for a, h_ in ((0, .235), (24, .165), (-24, .165), (46, .115), (-46, .115)):
        p0 = sp(a, el(a), .006); d = unit(V(.35*math.sin(math.radians(a)), 1, .10)); o_ = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); Mt = basis(d, o_)
        tia.append(put(f"leaf{a}", Mt, p0, [S("cylinder", "leaf", [0, h_*.42, 0], [h_*.56, .036, h_*1.12], GO, axis="z", round=.3), *[ball(f"side{e}", [e*h_*.26, h_*.16, 0], [h_*.34, h_*.46, .036], GO, rotate=[0, 0, -e*32]) for e in (1, -1)], ball("pearl", [0, h_+.004, 0], [.044 if a else .054]*3, LA), ball("gem", [0, h_*.36, .020], [.040+.02*(a == 0), .056+.03*(a == 0), .030], "#c23a56" if a in (0, 46, -46) else "#5b8fc4")]))
    nk = Coat([*P.neck(SK), *P.torso(SK, 0)[:1]], (P.J["neck"][0], P.J["neck"][2]-.02)); yn = P.on("chest", (0, .400, 0))[1]
    Q = snap(nk.F, [(P.J["neck"][0]+.070*math.sin(a), yn-.030-.040*math.cos(a), P.J["neck"][2]+.004+.062*math.cos(a)) for a in np.linspace(-math.pi, math.pi, 33)[:-1]], .003)
    for _ in range(7): Q = (np.roll(Q, 1, 0)+2*Q+np.roll(Q, -1, 0))/4; Q = np.where((nk.F(Q) < .0015)[:, None], snap(nk.F, Q, .0025), Q)
    chain = [fine("Chain", [spl("chain", [(*q, .0032) for q in [*Q[::2], Q[0]]], GO)], 4), ball("drop", R(nk.at(0, float(Q[:, 1].min())-.013, .005)[0][0]), [.018, .024, .013], "#c23a56"), ball("drop_rim", R(nk.at(0, float(Q[:, 1].min())-.013, .001)[0][0]), [.026, .032, .011], GO)]
    gold = [P.headgrp("Tiara", tia), *chain, P.headgrp("Ear_drops", [ball("drop", [.362, .272, .005], [.040, .062, .040], GO, **m_)]), *[ball(f"stud{i}", R(BF.at(math.degrees(math.atan2(cx-W[0], .1)), y, .003)[0][0]), [.0135, .0135, .010], GO) for i, y in enumerate(np.linspace(wy+.020, Y0-.055, 4))]]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_dress": [U, over, *trim, bod, basque, lace, sash, *bow, *slv], "Gold_tiara": gold}
    d = DE+"princess_figure"
    out(d, "c02", "Painted figure of a young princess who lifts her gown at one side and holds the other hand out: raspberry overskirt open over a pale pink skirt, both in deep folds to the floor, fitted bodice with a heart-shaped neckline and a point, short puffed sleeves, dark hair in a knot with a plait round it and a curl before each ear, gold tiara with pearls and stones. Mass: a posed body and two bell-shaped oval cones. Cut: the overskirt's opening, neckline, gathers, lids, mouth. Added: folds that widen to the hem, the lifted fold, ruffled edge, bows, sash. Not mirrored: the pose is not.",
        "princess", ["princess", "queen"], lay, {"Gold_tiara": {"material": "gold"}})
    head_at(P, d, "c02", (0, .625, -.075), .84)


# ================================================================ witch
def ov(n, prof, c, d=.060, **kw): return grp(n, [oval_lathe("o", prof, d, c)], rotate=[0, 90, 0], **kw)
def witch():
    SK, LIP, HA, HL, DR, DD, CL, CI, HT, BA, BO, GO, GD, WO, ST, SD, RO = "#e6b293", "#c06a5e", "#d5d0c8", "#bcb6ae", "#6a4c84", "#4a335f", "#56735a", "#c98a45", "#46436b", "#c8703a", "#4b3a34", "#dcb150", "#a8812f", "#9a6a42", "#d6a75a", "#b98a42", "#8a4f38"
    A, Bg = V(-.165, 1.080, .262), V(.150, .850, .285); u = unit(Bg-A)
    P = Person(1.58, "f", 1.16, head_size=1.12, pelvis=dict(at=(.010, 0), drop=.010, rot=(0, -4, -2)), chest=(4, 5, 3), head=(2, 7, -7), feet=dict(L=dict(at=(.120, .055), yaw=22), R=dict(at=(-.110, -.010), yaw=-16)), knees=dict(L=(.2, 0, 1), R=(-.1, 0, 1)),
               hands=dict(R=dict(grip=A, along=-u, r=.017, fwd=(.60, .30, .70)), L=dict(grip=Bg, along=-u, r=.017, fwd=(-.70, .05, .70))), elbows=dict(R=(-.8, -.8, -.3), L=(.8, -.7, -.3)))
    P.report(); k = P.k; W = P.J["waist"]; wy = W[1]; pc = P.pelvis_[0]
    head, HF, z = adult_head(SK, "#5b7fa0", LIP, "f", nose=1.45, nose_w=1.12, wide=1.06, jaw=1.06, chin=1.25, smile=1.9, lash=.6, age=.55, look_=(-.002, .002), lips=.95)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("R", SK), *P.hand("L", SK)]
    # dress: bodice, sleeves that widen to the wrist, a full skirt above the boots
    body = [x for x in P.torso(DR, .014) if x["name"][:4] != "delt"]; arms = []
    F_ = [(.22, 60, 240, .014, .10), (.42, 95, 265, .015, .05), (.52, 100, 260, .017, -.05), (.72, 60, 250, .016, .08)]
    for q in "LR":
        full = P.arm_tube(q, 0, [x*k for x in (.074, .076, .070, .080, .098)]); t = Tube([full.at(u_) for u_ in (0, .2, .45, .70, .93)], full.ref); e = t.at(1); d = t.dir(1)
        arms.append(grp("Sleeve"+q, [t.shape("sleeve", DR), *[t.ring(f"fold{i}", u_, w, DR, a0, a1, lift=-w*.62, slant=sl, m=5, fade=True, blend=w*1.1) for i, (u_, a0, a1, w, sl) in enumerate(F_)], rod("end", e[:3], e[:3]+d*.16, e[3]*1.6, DR, mode="sub"), rod("hem", e[:3]-d*.018, e[:3]+d*.001, e[3]+.005, BA, round=.4), rod("bore", e[:3]-d*.075, e[:3]+d*.06, e[3]-.012, DD, mode="sub")], blend=.03)); skin.append(P.arm_tube(q, 0, [x*k for x in (.045, .045, .040, .040, .030)]).shape("arm"+q, SK))
    sk = skirt("Skirt", DR, (W[0], wy+.004, W[2]+.004, .150, .124), (pc[0]+.006, .135, pc[2]+.030, .325, .300), folds=14, r=(.016, .056), ease=.66, seed=6, depth=.028, under=DD, inner=.040, blend=.034, drift=8, press=[ball("knee", R(P.J["kneeL"]+V(0, .06, .03)), [.17, .30, .16], DR)], press_blend=.06)
    hem = over_("Hem", [x for x in sk["children"][:-1]], [box("w", [pc[0], .170, 0], [2, .024, 2], BA)], .0055, BA, .004)
    F = Coat(body, (W[0], W[2])); front_ = [*[softfold(F, f"f{i}", p, .016, DR, .12) for i, p in enumerate(([(24, wy+.03), (38, wy+.09), (58, wy+.13)], [(-22, wy+.03), (-40, wy+.08), (-60, wy+.11)], [(150, wy+.03), (170, wy+.10), (186, wy+.16)]))]]
    belt = grp("Belt", [*bigger([x for x in body if x["name"] in ("Chest", "Waist")], .024, BO), box("slab", [W[0], wy+.026, 0], [1, .044, 1], BO, mode="intersect")]); FB = Coat([belt["children"][0], belt["children"][1]], (W[0], W[2])); a_, r_ = FB.frame(0, wy+.026, .003)
    buckle = lambda w, h, t_, d_: [box("o", [0, 0, 0], [w, h, d_], GO, round=.25), box("i", [0, 0, 0], [w-2*t_, h-2*t_, .2], GD, mode="sub", round=.1), box("pin", [t_, 0, d_*.2], [w-3*t_, t_*.62, d_*.7], GO, round=.4)]
    brass = [grp("Belt_buckle", buckle(.066, .066, .012, .013), at=a_, rotate=r_)]; pa, pr = FB.frame(-62, wy-.030, .034)
    pouch = grp("Pouch", [ball("bag", [0, -.035, 0], [.105, .120, .066], RO), box("flap", [0, .006, .010], [.092, .056, .060], shade(RO, .8), round=.5), rod("loop", (0, .02, -.02), (0, .065, -.022), .016, RO, round=.4)], at=pa, rotate=[0, -62, 0]); brass.append(grp("Pouch_stud", [ball("s", [0, -.012, .042], [.016, .016, .010], GO)], at=pa, rotate=[0, -62, 0]))
    # cloak from the neck over the shoulders, hanging behind the arms, tied with a brooch
    N = P.J["neck"]
    def path(s_, t_):
        w = math.radians(180+(s_*2-1)*(112-22*min(1, t_*2.6))); g = np.interp(t_, (0, .07, .19, .42, .7, 1), (0, .42, .76, .80, .90, 1)); a, b = .080+.285*g, .070+.225*g+.02*t_; y = np.interp(t_, (0, .07, .19, .42, .7, 1), (N[1]+.030, N[1]-.018, N[1]-.120, .90, .50, .055)); return V(N[0]*(1-t_)+a*math.sin(w), y, N[2]+.010-.012*t_*4*(1-t_)+b*math.cos(w))
    g_ = np.random.default_rng(4); cl = []; T_ = (0, .07, .19, .42, .70, 1)
    for i in range(16):
        q = g_.uniform(.84, 1.14); j = g_.uniform(-.2, .2)/16; cl.append(spl(f"fall{i}", [(*path(min(1, max(0, i/15+j*t_)), t_), (.022+.034*t_**.7)*q) for t_ in T_], CL, .012+.004 if i else 0))
    cl.append(box("hem", [0, .045-1, 0], [4, 2, 4], CL, mode="sub")); cloak_ = [grp("Cloak", cl)]
    for sg, s_ in ((1, 0.), (-1, 1.)): cloak_.append(spl(f"edge{sg}", [(*(path(s_, t_)+V(sg*.006, .006, .026+.010*t_)), .021+.010*t_) for t_ in (.01, .07, .19, .32, .42, .56, .70, .85, .985)], CI, .004))
    cloak_.append(spl("collar", [(*(N+V(.098*math.sin(w), .038-.030*math.cos(w), .012+.092*math.cos(w))), .024) for w in np.radians(np.linspace(28, 332, 11))], CI, .01)); bp = [N+V(sg*.050, .008, .096) for sg in (1, -1)]
    q_ = SDF(body); br = snap(q_, [(N[0], N[1]-.042, N[2]+.13)], .010)[0]; cloak_ += [spl(f"tie{sg}", [(*b_, .0115), (*(b_*.5+br*.5+V(0, -.004, .012)), .0110), (*br, .0115)], CI) for sg, b_ in zip((1, -1), bp)]; brass.append(put("Brooch", rot((-22, 5, 0)), br+V(0, 0, .010), [cyl("disc", [0, 0, 0], .026, .012, GO, axis="z", round=.4), ball("stone", [0, 0, .006], [.030, .030, .018], "#4f9a74")]))
    # boots with turned-up toes
    boots, soles = [], []
    for q in "LR":
        a, b = P.shoe(q, BO, "#2b211e", toe=.045, shaft=(.56, .014), wide=1.05); t = P.leg_tube(q, .014); boots += a; soles += b; o, M = P.foot_[q]; boots.append(put("strap"+q, M, o, [spl("strap", [(-.050, .050, .070, .0110), (-.030, .098, .058, .0120), (0, .114, .054, .0120), (.030, .098, .058, .0120), (.050, .050, .070, .0110)], RO)], size=round(k, 5))); brass.append(put("Shoe_buckle"+q, M, o, [grp("b", buckle(.044, .040, .009, .012), at=[0, .114, .064], rotate=[-52, 0, 0])], size=round(k, 5)))
    # hair: long silver waves from under the hat
    ha = [ball("cap", [0, .655, -.080], [.740, .780, .885], HA), ball("nape", [0, .30, -.215], [.64, .66, .50], HA, blend=.06), ball("face_cut", [0, .390, .440], [.640, .900, .720], HA, mode="sub", blend=.02), box("low", [0, -.42, 0], [2, 1, 2], HA, mode="sub", blend=.02)]
    E = lambda a, y, off=0: V((.350+off)*math.sin(math.radians(a)), y, -.080+(.400+off)*math.cos(math.radians(a)))
    for i, az in enumerate((56, 78, 102, 130, 160, 192, 224, 256, 282, 304)):
        b_ = 7*(-1)**i; e = 1+.08*(-1)**i; tp = (.02, -.05, .03, -.04, 0, .03, -.03, .02, -.06, .03)[i]; fr = 1 if az in (56, 304) else 0
        ha.append(spl(f"lock{i}", [(*E(az, .74), .050), (*E(az+b_*.5, .54, .024), .076*e), (*E(az-b_, .32, .030), .084*e), (*E(az+b_, .08, .060), .086*e), (*E(az-b_, -.16+tp, .070), .078), (*E(az+b_*.8, -.36+tp, .085), .052), (*E(az-b_*.5, -.50+tp, .060), .014)], HL if i % 2 else HA, .010))
    hair = [P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows("#a9a29a", z, 1.25, -1.0, .010)])]
    # hat: a drooping brim, a tall cone with creases, its tip bent over
    ht = Tube([(0, .76, -.075, .398), (0, .98, -.085, .318), (-.010, 1.22, -.110, .236), (-.045, 1.45, -.150, .160), (-.130, 1.62, -.175, .104), (-.265, 1.675, -.150, .064), (-.365, 1.585, -.105, .036), (-.395, 1.50, -.080, .018)])
    cone = grp("Cone", [ht.shape("cone", HT), *[ht.ring(f"crease{i}", u_, w, HT, a0, a1, lift=-w*.55, slant=sl, m=6, fade=True, blend=w*.8) for i, (u_, a0, a1, w, sl) in enumerate(((.24, -70, 100, .034, .02), (.36, 60, 260, .036, -.02), (.46, -110, 50, .032, .02), (.55, 90, 300, .030, .01), (.64, -90, 90, .024, .0)))], box("low", [0, .735-1, 0], [3, 2, 3], HT, mode="sub")])
    pr_ = [[.875, -.075], [.890, -.055], [.875, -.032], [.78, .000], [.62, .026], [.42, .052], [.30, .064]]
    brim = grp("Brim", [ov("top", pr_, HT, .05), *[ball(f"wave{i}", [.80*math.sin(w), -.050+.030*(-1)**i, .80*math.cos(w)], [.42, .070, .42], HT, blend=.05) for i, w in enumerate(np.radians((25, 85, 150, 205, 270, 325)))], ov("under", [[.87, -.160], [.86, -.100], [.78, -.045], [.62, -.014], [.42, .008], [.30, .018]], shade(HT, .8), .05, mode="sub")], at=[0, .745, -.075])
    band = ov("Band", [[.408, -.055], [.418, -.045], [.392, .070], [.380, .080]], BA, .004, at=[0, .825, -.078])
    pl = lambda n, q: P.headgrp(n, [grp("place", [grp("down", q, at=[0, -.72, .07])], at=[0, .745, -.07], rotate=[-15, 0, 4])])
    hat = [pl("Hat", [cone, brim, band])]; brass.append(pl("Hat_buckle", [grp("b", buckle(.205, .205, .038, .040), at=[0, .886, .328], rotate=[-15, 0, 0])]))
    # broom: a slightly bent stick, twigs bound twice
    s0, s1 = A-u*.36, Bg+u*.30; Mb = basis(u, (0, 0, 1)); tw = lambda n, r0, r1, l, c, m, w=.0135: grp(n, [spl("twig", [(0, -.10, r0*.5, w*.8), (0, .015, r0, w), (0, .14, r1, w*1.25), (0, .27, r1*1.10, w*1.15), (.012, l, r1*1.02, w*.72)], c)], repeat=rad(m, 0))
    broom = [spl("stick", [(*s0, .0165), (*(s0*.68+s1*.32), .0170), (*(s0*.35+s1*.65), .0170), (*(s1+u*.05), .0165)], WO), ball("knob", R(s0), [.040, .040, .040], WO, blend=.01),
             put("Brush", Mb, s1, [lathe("core", [0, .13, 0], [[.020, -.24], [.036, -.16], [.034, -.115], [.074, .02], [.082, .13], [.070, .225]], SD), tw("outer", .034, .074, .345, ST, 13), tw("inner", .018, .040, .375, ST, 6, .016), *[lathe(f"tie{i}", [0, y, 0], [[r_-.006, -.013], [r_, -.004], [r_, .004], [r_-.006, .013]], RO) for i, (y, r_) in enumerate(((-.030, .052), (.014, .053), (.036, .058)))]])]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_dress": [grp("Bodice", [*body, *front_, box("low", [0, wy-.52, 0], [1.2, 1, 1.2], DR, mode="sub")]), *arms, sk, hem], "Ceramic_cloak": cloak_, "Ceramic_boots": [*boots, *soles, belt, pouch], "Ceramic_hat": hat, "Ceramic_broom": broom, "Ceramic_brass": brass}
    d = DE+"witch_figure"
    out(d, "c02", "Painted figure of a kind old witch who holds her broom across her with both hands: tall dark hat with a wide drooping brim, a bent tip and a buckle, long silver hair, violet dress with wide sleeves and deep folds, green cloak with an ochre edge and a brooch, belt with a pouch, boots with turned-up toes. Mass: a posed body, garments that body a little larger, the skirt an oval cone, the cloak a sheet of 16 ridges, the hat one tapering bent tube over a hollow cone for a brim. Cut: sleeves and brim hollow, lids, mouth. Added: folds, creases, locks, twigs bound to the stick. Repeats: twigs. Not mirrored: the pose is not.",
        "witch", ["witch"], lay, up=0)
    head_at(P, d, "c02", (0, .690, -.075), .78)


# ================================================================ giant (drawn 1.8 m tall, enlarged by its group)
def sewn(n, F, az, y, w, h, tilt, c, th, rise=.009, m=(2, 2)):
    """A patch on cloth: a plate cut from an ellipsoid that bends as the cloth does there, and a stitch across its edge every so often."""
    at, ro = F.frame(az, y, 0); M = rot(ro)@rot((0, 0, tilt)); o = V(at); st = []; k = .22
    q = lambda x, y_: (lambda p, nn: p+nn*0)(*ray(F.F, o+M@V(x, y_, .2), -M[:, 2])); sag = lambda x, y_: float(np.clip(-np.mean([(M.T@(q(e*x, e*y_)-o))[2] for e in (1, -1)]), .0008, .05))
    ax = lambda l, d: l/2/math.sqrt(1-(1-d/k)**2); a_, b_ = ax(w, sag(w/2, 0)), ax(h, sag(0, h/2))
    out = [put(n, M, o, [box("sheet", [0, 0, 0], [w, h, .070], c, round=.12), ball("bend", [0, 0, rise-k], R([2*a_, 2*b_, 2*k]), c, mode="intersect", blend=.004)])]
    for e, (a, b) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        l, cnt = (h, m[1]) if a else (w, m[0])
        for i in range(cnt):
            t = ((i+.5)/cnt-.5)*l; p = V(a*w/2, b*h/2, 0)+(V(0, t, 0) if a else V(t, 0, 0)); d = V(a, b, 0)*.015; st.append(rod(f"stitch{e}{i}", *[q(*(p+d*g)[:2])+M[:, 2]*(rise+.001 if g < 0 else .002) for g in (-1, 1)], .0052, th, round=1))
    return out+[grp(n+"_thread", st)]
def giant():
    SK, LIP, HA, HL, SH, SD, TR, TD, BE, GO, WO, WD, YE, BL, RE, TH = "#dfa27c", "#b9695a", "#c0602a", "#d5793a", "#d9803a", "#a95c26", "#5b7f48", "#41602f", "#6b442c", "#d0a64e", "#8a6241", "#6d4a30", "#e3bd62", "#5f86a8", "#a8503f", "#f0e2c4"
    Z = 2.48; GR = V(-.435, .945, .205); ax_ = unit(V(.035, 1, -.075))
    P = Person(1.80, "m", 1.36, head_size=.92, shrug=dict(L=(.060, -.005, 0), R=(-.060, -.005, 0)), pelvis=dict(at=(0, 0), drop=.035, rot=(-2, -3, 1)), chest=(5, 3, 1), head=(-1, -6, 4), feet=dict(L=dict(at=(.205, .040), yaw=22), R=dict(at=(-.195, -.015), yaw=-20)), knees=dict(L=(.3, 0, 1), R=(-.3, 0, 1)),
               hands=dict(R=dict(grip=GR, along=ax_, r=.036, fwd=(.30, -.20, 1)), L=dict(at=(.285, 1.000, .262), fwd=(-.95, -.12, .22), palm=(-.10, -.12, -1), pose="flat")), elbows=dict(R=(-1, -.3, -.5), L=(1, -.35, -.35)))
    for q in "LR":      # hands a third larger, wrist and elbow found again
        wr, M, Lh, h = P.hand_[q]; Lh *= 1.32
        if q == "R": wr = GR-M@V(0, .47, .082+.036/Lh)*Lh
        P.hand_[q] = (wr, M, Lh, h); P.J["wrist"+q] = wr; P.J["elbow"+q], st_ = ik44(P.J["shoulder"+q], wr, .300, .262, dict(R=(-1, -.3, -.5), L=(1, -.35, -.35))[q]); print(q, round(st_, 2))
    head, HF, z = adult_head(SK, "#5f8a5c", LIP, "m", nose=1.55, nose_w=1.65, wide=1.06, jaw=1.12, smile=2.5, lash=.1, age=.35, look_=(-.002, 0), lips=.95)
    W, pc = P.J["waist"], P.pelvis_[0]; AR, LG = (.082, .086, .072, .078, .053), (.11, .11, .092, .094, .062)
    skin = [P.headgrp("Head", head, blend=.004), {**P.neck(SK, .016)[0]}, *P.hand("R", SK), *P.hand("L", SK), *[x for x in P.torso(SK, 0) if x["name"] == "Chest"]]
    for q in "LR": skin += [P.arm_tube(q, 0, AR).shape("arm"+q, SK, .02), P.leg_tube(q, 0, LG).shape("leg"+q, SK, .0)]
    P.k = 1.36; feet = [x for q in "LR" for x in P.foot(q, SK)]; P.k = 1.0
    skin += feet
    # shirt: a wide body with a belly, sleeves rolled above the elbow, tail over the trousers
    belly = [ball("belly", [W[0]+.004, 1.045, .070], [.560, .500, .490], SH, blend=.09), ball("back", [W[0], 1.20, -.055], [.56, .50, .30], SH, blend=.08)]; tr_ = [x for x in P.torso(SH, .020)]; body = [*tr_, *belly]; arms, ends = [], []
    for q in "LR":
        full = P.arm_tube(q, 0, (.112, .120, .108, .10, .09)); t = Tube([full.at(u) for u in (0, .15, .30, .46)], full.ref); e = t.at(1); d = t.dir(1)
        arms += [t.shape("sleeve"+q, SH, .035), *[t.ring(f"fold{q}{i}", u, w, SH, a0, a1, lift=-w*.60, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(((.35, 60, 250, .020, .10), (.62, 90, 280, .020, -.06), (.80, -70, 110, .018, .08)))]]
        ends += [rod("end"+q, e[:3], e[:3]+d*.16, e[3]*1.6, SH, mode="sub"), rod("roll"+q, e[:3]-d*.052, e[:3]+d*.002, e[3]+.012, SH, round=.55), rod("roll2"+q, e[:3]-d*.030, e[:3]+d*.012, e[3]+.004, SD, round=.4), rod("bore"+q, e[:3]-d*.030, e[:3]+d*.07, e[3]-.014, SD, mode="sub")]
    yb = pc[1]-.005; tail = tier("Tail", SH, (pc[0], pc[2]+.018), (.262, .232), yb+.050, yb-.155, .94, 1.16, 13, .034, 5, .30)
    NK = P.on("chest", (0, .395, .040)); scoop = lambda g, c, **w: put("neck", P.chest_[1]@rot((16, 0, 0)), NK, [ball("scoop", [0, 0, 0], [.250+2*g, .150+2*g, .250+2*g], c)], **w)
    C_ = Coat(body, (W[0], W[2])); xn = NK[0]; slit = poly("slit", [(xn-.030, 1.45), (xn+.030, 1.45), (xn+.003, 1.255), (xn-.003, 1.255)], .05, .5, SD, mode="sub", blend=.004)
    folds = [softfold(C_, f"f{i}", p, w, SH, .14) for i, (p, w) in enumerate((([(62, 1.10), (80, 1.05), (104, 1.07)], .022), ([(-60, 1.12), (-82, 1.06), (-106, 1.09)], .022), ([(140, 1.03), (180, 1.00), (220, 1.04)], .024), ([(150, 1.33), (164, 1.23), (170, 1.12)], .022)))]
    shirt = [grp("Shirt", [*body, *arms, *folds, scoop(0, SD, mode="sub"), slit, *ends]), tail]
    shirt.append(grp("Neckband", [*bigger([x for x in body if x["name"] in ("Chest", "Waist", "back", "belly")], .007, SD), scoop(.018, SD, mode="intersect"), scoop(-.001, SD, mode="sub"), slit]))
    fr_ = SDF(body); lp = lambda x, y, l=.004: (lambda p, n: p+n*l)(*ray(fr_, (xn+x, y, 1.5), (0, 0, -1))); shirt.append(fine("Laces", [spl(f"lace{i}{sg}", [(*lp(-sg*.036, y), .0062), (*lp(-sg*.018, y+.010, .006+.003*sg), .0062), (*lp(sg*.018, y+.030, .006+.003*sg), .0062), (*lp(sg*.036, y+.040), .0062)], TH) for i, y in enumerate((1.268, 1.312)) for sg in (1, -1)], 3))
    shirt += sewn("Patch_chest", C_, 34, 1.215, .135, .125, -9, YE, TH)
    shirt += sewn("Patch_back", C_, 205, 1.21, .150, .140, 8, BL, TH)
    # belt under the belly
    blt = [*[x for x in body if x["name"] in ("Pelvis", "Waist", "belly")], *tail["children"][:1]]; belt = over_("Belt", blt, [put("slab", rot((3, 0, 0)), (0, yb+.045, 0), [box("slab", [0, 0, 0], [1.4, .070, 1.4], BE)])], .016, BE, .006); ba, br_ = Coat(bigger(blt, .016), (W[0], 0)).frame(-2, yb+.046, .002)
    buckle = grp("Buckle", [box("o", [0, 0, 0], [.120, .104, .022], GO, round=.25), box("i", [0, 0, 0], [.080, .064, .3], GO, mode="sub", round=.1), box("pin", [.012, 0, .008], [.094, .014, .014], GO, round=.4)], at=ba, rotate=br_)
    # trousers, turned up above the ankle
    legs = [x for x in P.torso(TR, .030, arms=False) if x["name"] != "Chest"]; lk = []; fl = [(.36, 100, 260, .020, .03), (.47, 110, 250, .022, -.03), (.55, -70, 80, .020, .03), (.70, 60, 260, .018, .03)]; turn = []; tubes = {}; cutoff = []
    for q in "LR":
        full = P.leg_tube(q, 0, (.140, .136, .118, .118, .118)); t = Tube([full.at(u) for u in (0, .22, .45, .62, .80)], full.ref); tubes[q] = t; e = t.at(1); d = t.dir(1); lk.append(t.shape("leg"+q, TR, .04)); cutoff.append(rod("end"+q, e[:3]-d*.004, e[:3]+d*.2, .2, TD, mode="sub"))
        lk += [t.ring(f"fold{q}{i}", u/.80, w, TR, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(fl)]
        turn += [grp("Turnup"+q, [rod("cuff", e[:3]-d*.075, e[:3]+d*.004, e[3]+.014, TR, round=.35), rod("line", e[:3]-d*.018, e[:3]-d*.012, .3, TD, mode="seam", blend=.005), rod("bore", e[:3]-d*.030, e[:3]+d*.08, e[3]-.016, TD, mode="sub")])]
    FT = SDF(lk[:1]); kp, kn = tubes["L"].on(.585, 0); 
    class One:      # a patch on the knee: rays along its own normal
        F = FT
        @staticmethod
        def frame(a, y, l): N_ = unit(kn); u_ = V(0, 1, 0); u_ = unit(u_-N_*(u_@N_)); return R(kp), euler(np.column_stack([np.cross(u_, N_), u_, N_]))
    trousers = [grp("Trousers", [*legs, *lk, *cutoff]), *turn, *sewn("Patch_knee", One, 0, 0, .125, .135, 6, "#8c7a4a", TH)]
    # beard, moustache, hair in thick wavy tufts
    be = [ball("fill", [0, .035, .190], [.56, .46, .42], HA), ball("fill_low", [0, -.200, .300], [.46, .52, .32], HA, blend=.06), spl("whiskers", [(.322, .545, .050, .022), (.318, .420, .066, .040), (.292, .270, .120, .064), (.215, .130, .205, .085)], HA, .04, **m_)]
    for i, a in enumerate((-92, -70, -46, -23, 0, 23, 46, 70, 92)):
        w = math.radians(a); y = .385-.230*math.cos(w); d = V(math.sin(w), 0, math.cos(w)); q = HF.hits([V(0, y, 0)+d*1.4], [-d])[0][0]; e = (1+.13*(-1)**i)*(.62 if abs(a) > 80 else 1); sx = math.sin(w); wv = .030*(-1)**i; c = math.cos(w)
        be.append(spl(f"beard{i}", [(*(q-d*.012), .050*min(1, e)), (q[0]*(1.14 if abs(a) < 80 else 1.0)+wv*.6, y-.17, q[2]+.030, .085*e), (sx*(.315 if abs(a) < 80 else .275)-wv, -.150-.05*c, .270+.150*c, .096*e), (sx*.250+wv, -.350-.06*c, .300+.150*c, .080*e), (sx*.170-wv, -.500-.08*c+.05*(i % 3), .345+.110*c, .050), (sx*.150+wv, -.570-.08*c+.05*(i % 3), .385+.110*c, .014)], HL if i % 2 else HA, .010))
    for i, (x, y0) in enumerate(((-.115, .02), (.130, .015))): be.append(spl(f"over{i}", [(x*.8, .100, .335, .040), (x, y0-.06, .430, .070), (x*1.15+.02, y0-.20, .465, .074), (x*.95-.02, y0-.34, .470, .052), (x*1.1+.01, y0-.42, .490, .014)], HL if i != 1 else tone(HL, "#ffffff", .08), .010))
    be += [spl(f"moustache{sg}", [(sg*.008, .280, z(.01, .280)+.012, .024), (sg*.070, .276, z(.07, .276)+.018, .035), (sg*.145, .240, z(.14, .240)+.022, .040), (sg*.225, .190, z(.20, .19)+.030, .032), (sg*.268, .160, z(.20, .19)+.020, .012)], HL, .006) for sg in (1, -1)]; be.append(ball("under_lip", [0, .108, z(0, .115)+.010], [.105, .070, .06], HL, blend=.012))
    hc, he = V(0, .640, -.080), V(.385, .405, .455); srf = lambda d, o=0: hc+d*(1/np.linalg.norm(d/he)+o)
    ha = [ball("cap", R(hc), R(2*he), HA), ball("nape", [0, .32, -.215], [.68, .64, .50], HA, blend=.06), ball("face_cut", [0, .380, .450], [.640, .880, .720], HA, mode="sub", blend=.02), box("low", [0, -.42, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.40, .43, .02], [.22, .26, .20], HA, mode="sub", blend=.02, **m_)]
    g = np.random.default_rng(12); part_ = unit(V(.20, .90, .30)); m = 15
    for i in range(m):
        a = 360*(i+g.uniform(-.2, .2))/m; ed = 1.27 if min(a, 360-a) < 62 else 1.62 if min(a, 360-a) < 105 else 2.35; e = g.uniform(.88, 1.15); b_ = g.uniform(-.25, .25); D_ = lambda q, tw: V(math.sin(q)*math.sin(math.radians(a)+tw), math.cos(q), math.sin(q)*math.cos(math.radians(a)+tw))
        ha.append(spl(f"tuft{i}", [(*srf(slerp(part_, unit(D_(ed*u, tw)), min(1, .25+u)), o), r*e) for u, tw, o, r in ((.08, 0, -.02, .055), (.38, b_*.5, -.022, .092), (.68, -b_*.4, -.012, .092), (.90, b_*.7, .022, .062), (1.04, b_*1.4, .052, .016))], (HA, HL)[i % 2], .010))
    hair = [P.headgrp("Beard", be), P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HA, z, 2.1, -.2, .012)])]
    # club: a young tree with its root end down, knots and a bark ring
    foot_ = GR-ax_*((GR[1]-.0)/ax_[1]); q_ = lambda u, dx=0, dz=0: GR+(foot_-GR)*u+V(dx, 0, dz)
    club = [grp("Club", [spl("trunk", [(*(GR+ax_*.215), .038), (*(GR+ax_*.09), .036), (*q_(0), .0355), (*q_(.22, -.006, .004), .044), (*q_(.45, .010, -.004), .060), (*q_(.68, -.008, .006), .086), (*q_(.88, .004, .002), .108), (*q_(1.06), .100)], WO), ball("top", R(GR+ax_*.232), [.094, .082, .094], WO, blend=.02),
        *[grp(f"knot{i}", [ball("bump", [0, 0, 0], [s_, s_*.9, s_*.7], WO), ball("eye", [0, 0, s_*.33], [s_*.46, s_*.40, s_*.20], WD, mode="sub", blend=.008)], at=R(q_(u)+V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))*rr), rotate=[0, a, 0], blend=.022) for i, (u, a, rr, s_) in enumerate(((.42, 20, .048, .075), (.63, -95, .072, .095), (.80, 55, .092, .110), (.74, 170, .080, .090), (.90, -30, .102, .080)))],
        *[spl(f"groove{i}", [(*(q_(u)+V(math.sin(math.radians(a+15*math.sin(9*u))), 0, math.cos(math.radians(a+15*math.sin(9*u))))*np.interp(u, (.2, .45, .68, .88, 1), (.047, .064, .091, .113, .111))), w) for u, w in ((u0, .0101), (u0+.10, .0125), (u0+.21, .0125), (u0+.32, .0101))], WD, .008, mode="sub") for i, (a, u0) in enumerate(((-5, .50), (85, .30), (130, .58), (-60, .33), (-140, .55), (40, .24)))],
        box("ground", [GR[0], -.5+.009, .3], [1, 1, 1], WD, mode="sub")]), *[lathe(f"band{i}", R(q_(u)), [[.058, -.012], [.064, -.004], [.064, .004], [.058, .012]], BE, rotate=euler(basis(ax_, (0, 0, 1)))) for i, u in enumerate((.30, .345))]]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_shirt": shirt, "Ceramic_trousers": trousers, "Ceramic_belt": [belt, buckle], "Ceramic_club": club}
    d = DE+"giant_figure"
    out(d, "c02", "Painted figure of a friendly giant, 4.6 m tall: huge shoulders and belly, small head, big hands and bare feet, full ginger beard and tousled hair, patched orange shirt with rolled sleeves, belt, green trousers turned up above the ankle, one hand on his belly, the other on a club that he uses as a walking stick. Drawn at 1.8 m and enlarged by one group. Mass: a posed body with a belly, garments that body a little larger. Cut: neck slit, sleeve and trouser ends, lids, mouth, bark grooves. Added: sewn patches as the cloth's own surface a little proud with stitches over their edges, folds, locks, knots. Not mirrored: the pose is not.",
        "giant", ["giant"], lay, up=-.009, size=Z)
    head_at(P, d, "c02", (0, .665, -.080), .90, -.009, Z)


# ================================================================ devil: a child in a costume
def devil():
    SK, LIP, HA, RE, RD, OR, YE, YD, SO, ST, WO = "#efbb98", "#d08574", "#6b4229", "#cf3b34", "#9c2826", "#ee8f4c", "#f2c64e", "#cc9a33", "#5a2a2c", "#7a2f33", "#8b5a3c"; k = .720
    G, ax_, r_ = V(.345, 1.075, .150), unit(V(.24, 1, .05)), .0135; Lh = .172*k; F_ = V(-.25, .25, 1); F_ = unit(F_-ax_*(F_@ax_)); X_ = -ax_; Z_ = np.cross(X_, F_); M_ = np.column_stack([X_, F_, Z_]); wr = G-M_@V(0, .47, .082+r_/Lh)*Lh
    P = Kid(k, .246, pelvis=dict(at=(.010, 0), drop=.012, rot=(0, 6, 5)), chest=(-4, -5, -6), head=(-5, 5, -8), feet=dict(L=dict(at=(.080, -.010), yaw=14), R=dict(at=(-.105, .050), yaw=-34)), knees=dict(L=(.1, 0, 1), R=(-.5, 0, 1)),
            hands=dict(L=dict(at=wr, fwd=F_, palm=Z_, grip=G, along=ax_, r=r_), R=dict(at=(-.158, .640, .035), fwd=(.62, -.42, .66), palm=(.75, .10, -.62), pose="flat")), elbows=dict(L=(.9, -.7, -.2), R=(-1, .15, -.55)))
    head, HF, z = child_head(SK, "#6a4a2c", LIP, lash=.2, smile=1.75, look=(.004, 0), ears=False); W, pc = P.J["waist"], P.pelvis_[0]
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("L", SK), *P.hand("R", SK), *[P.arm_tube(q, 0, [x*k for x in (.044, .044, .036, .037, .0265)]).shape("arm"+q, SK) for q in "LR"]]
    # suit in one piece, roomy, gathered at wrists and ankles
    body = [*P.torso(RE, .014), ball("tummy", R(V(W[0], W[1]-.025, W[2]+.026)), [.215, .235, .180], RE, blend=.05)]; limb, cuffs = [], []
    for q in "LR":
        a = P.arm_tube(q, 0, [x*k for x in (.066, .068, .062, .060, .050)]); t = Tube([a.at(u) for u in (0, .25, .5, .75, .93)], a.ref); limb += [t.shape("arm"+q, RE, .022), *[t.ring(f"afold{q}{i}", u, w, RE, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(((.46, 90, 270, .0130, .05), (.58, 100, 260, .0125, -.05), (.86, -40, 170, .0115, .03), (.22, 60, 230, .0120, .10)))]]
        cuffs.append(a.band("cuff"+q, .935, .026, .0050, RD, round=.55))
        l = P.leg_tube(q, 0, [x*k for x in (.098, .092, .078, .076, .064)]); t = Tube([l.at(u) for u in (0, .22, .48, .72, .93)], l.ref); limb += [t.shape("leg"+q, RE, .028), *[t.ring(f"lfold{q}{i}", u, w, RE, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(((.47, 100, 260, .0145, .03), (.58, 110, 250, .0140, -.03), (.86, -90, 90, .0140, .02), (.93, 60, 250, .0130, -.02), (.16, -70, 60, .0140, .05)))]]
        cuffs.append(l.band("anklet"+q, .925, .026, .0050, RD, round=.55))
    C_ = Coat(body, (W[0], W[2])); folds = [softfold(C_, f"f{i}", [(a_, W[1]+y) for a_, y in p], w, RE, .14) for i, (p, w) in enumerate((([(66, .050), (84, .015), (108, .025)], .016), ([(-60, .070), (-82, .030), (-108, .045)], .017), ([(146, .03), (180, .005), (214, .035)], .017), ([(-40, .175), (-52, .130), (-56, .085)], .013)))]
    zip_ = stitch(C_, "zip", [(180, W[1]+y) for y in (-.06, 0, .06, .12, .19)], .0026, RD)
    suit = [grp("Suit", [*body, *limb, *folds, zip_]), *cuffs, over_("Tummy_patch", [body[0], body[1], body[2], body[-1]], [ball("w", R(V(W[0]+.004, W[1]+.020, W[2]+.13)), [.172, .275, .22], OR)], .0060, OR, .005)]
    CP = Coat(bigger([body[0], body[1], body[2], body[-1]], .006), (W[0], W[2])); suit += [grp(f"button{i}", [cyl("b", [0, 0, 0], .0155, .013, YE, axis="z", round=.6), ball("dish", [0, 0, .010], [.016, .016, .010], YD, mode="sub")], at=a_, rotate=r__) for i, (a_, r__) in enumerate(CP.frame(1, W[1]+y, .003) for y in (.095, .030, -.035))]
    # soft boots of the same cloth
    for q in "LR":
        o, M = P.foot_[q]; m = 1 if q == "L" else -1; bd = lambda g, c: [ball("heel", [0, .050, -.026], [.104+2*g, .116, .116+2*g], c), spl("vamp", [(0, .098, .004, .052+g), (m*.002, .074, .060, .050+g), (m*-.001, .052, .118, .046+g), (m*-.004, .044, .152, .040+g)], c, .03), ball("tread", [m*.003, .034, .112], [.118+2*g, .080, .160+2*g], c, blend=.03)]
        suit.append(put("Boot"+q, M, o, [grp("upper", [*bd(0, RD), box("seam", [0, .1, .02], [.004, .3, .5], shade(RD, .7), mode="seam", blend=.003), box("ground", [0, .508, .05], [1, 1, 1], RD, mode="intersect")]), grp("sole", [*bd(.006, SO), box("slab", [0, .010, .05], [1, .020, 1], SO, mode="intersect")])], size=round(k, 5)))
    # tail with a stuffed arrow point
    tl = Tube([(pc[0]+.005, pc[1]-.020, pc[2]-.080, .026), (-.035, pc[1]-.090, -.165, .023), (-.130, .300, -.245, .021), (-.270, .235, -.265, .020), (-.390, .300, -.225, .0195), (-.425, .430, -.190, .019), (-.395, .530, -.175, .018)]); e, ed = tl.at(1), tl.dir(1); Mt = basis(ed, (0, 0, 1))
    suit += [grp("Tail", [tl.shape("tail", RE), *[tl.ring(f"crease{i}", u, .0100, RD, a0, a1, lift=.0060, m=6, mode="sub", blend=.006) for i, (u, a0, a1) in enumerate(((.16, 100, 260), (.30, -60, 120), (.44, 70, 250), (.60, -90, 80), (.76, 60, 240)))]]),
             put("Tail_point", Mt, e[:3], [spl("spine", [(0, -.010, 0, .020), (0, .050, 0, .026), (0, .105, 0, .012)], RD), *[spl(f"barb{sg}", [(sg*.066, -.016, 0, .0110), (sg*.045, .018, 0, .021), (sg*.016, .070, 0, .020), (0, .108, 0, .010)], RD, .012) for sg in (1, -1)]])]
    # hood: a shell round the head with a rolled edge, two stuffed horns
    sh = [ball("crown", [0, .620, -.085], [.900, .905, 1.010], RE), ball("sides", [0, .330, -.060], [.850, .700, .860], RE, blend=.08), ball("nape", [0, .080, -.130], [.600, .460, .600], RE, blend=.08)]; HD = SDF(sh); th = np.linspace(0, 2*math.pi, 17); rim = []
    for w in th: q = (.318*math.sin(w), .425+.392*math.cos(w)-.02*math.cos(w)**2); p_, n_ = ray(HD, (*q, 1.5), (0, 0, -1)); rim.append((*(p_+V(0, 0, -.012)), .030))
    hood = [grp("Hood_shell", [*sh, S("cylinder", "face", [0, .425, .60], [.640, 1.2, .790], RD, axis="z", mode="sub"), ball("inside", [0, .440, .020], [.72, .86, .98], RD, mode="sub"), box("middle_seam", [0, .5, 0], [.004, 2, 2], RD, mode="seam", blend=.008)]), spl("roll", rim, RD)]
    for sg in (1, -1):
        hn = Tube([(sg*.215, .955, .035, .118), (sg*.275, 1.115, .045, .096), (sg*.345, 1.245, .045, .070), (sg*.368, 1.365, .030, .042), (sg*.338, 1.460, .010, .016)]); hood.append(grp(f"Horn{sg}", [hn.shape("horn", YE), *[hn.ring(f"groove{i}", u, .012, YD, lift=.005, m=11, mode="sub", blend=.008) for i, u in enumerate((.30, .50, .68))]])); hood.append(hn.ring(f"Horn_foot{sg}", .035, .022, RD, lift=.002, m=11))
    fr = [P.headgrp("Fringe", [spl(f"lock{i}", [(x0, .830, z(x0, .80)-.050, .040), (x0*1.0+dx*.5, .765, z(x0+dx*.5, .765)+.004, .044), (x0+dx, .690+dy, z(x0+dx, .69+dy)+.020, .014)], c, .006) for i, (x0, dx, dy, c) in enumerate(((-.185, -.055, -.02, HA), (-.105, -.070, .00, shade(HA, 1.18)), (-.015, -.060, -.015, HA), (.075, .050, .005, shade(HA, 1.18)), (.160, .060, -.02, HA)))]), P.headgrp("Brows", [child_brows(HA, z, 1.1, .5)])]
    # toy pitchfork: a round stick, three blunt prongs
    up_ = lambda u: G+ax_*u; Mf = basis(ax_, (0, 0, 1)); prong = lambda n, x, y0, h: grp(n, [ball("tip", [x, y0+h, 0], [.030, .052, .030], YE), *[spl(f"barb{sg}", [(x+sg*.026, y0+h-.034, 0, .0101), (x+sg*.010, y0+h-.010, 0, .0115), (x, y0+h+.018, 0, .0101)], YE, .006) for sg in (1, -1)]])
    fork = [rod("stick", up_(-.500), up_(.250), .0125, WO, round=.3), ball("foot", R(up_(-.500)), [.034]*3, YD), put("Prongs", Mf, up_(.235), [lathe("socket", [0, 0, 0], [[.013, -.030], [.020, -.024], [.020, .012], [.013, .022]], YD), spl("bow", [(-.086, .150, 0, .0110), (-.085, .085, 0, .0120), (-.055, .040, 0, .0130), (0, .024, 0, .0140), (.055, .040, 0, .0130), (.085, .085, 0, .0120), (.086, .150, 0, .0110)], YE), spl("middle", [(0, .010, 0, .0130), (0, .180, 0, .0110)], YE), prong("left", -.086, .02, .150), prong("mid", 0, .03, .180), prong("right", .086, .02, .150)])]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": fr, "Ceramic_suit": suit, "Ceramic_hood": [P.headgrp("Hood", hood)], "Ceramic_fork": fork}
    d = DE+"devil_figure"
    out(d, "c02", "Painted figure of a grinning child dressed up as a little devil: a roomy red costume in one piece with an orange tummy and yellow buttons, soft boots, a hood with two stuffed yellow horns, a tail with an arrow point, and a toy pitchfork with blunt prongs held up high; the other hand on the hip. Mass: a posed child's body and the suit as that body a little larger. Cut: the hood's face opening, seams, horn grooves, lids, mouth. Added: folds at the joints, cuffs, rolled hood edge, fringe. Not mirrored: the pose is not.",
        "devil", ["devil", "imp"], lay)
    head_at(P, d, "c02", (0, .640, -.085), .89)


# ================================================================ ghost
def ghost():
    PO, PS, OB = "#f2f0ea", "#cfd0d2", "#15161c"; g = np.random.default_rng(5); d = DE+"ghost_figure"
    cx = lambda y: .075*max(0, 1-y/.62)**2; cz = lambda y: -.050*max(0, 1-y/.62)**2; rad_ = lambda y: float(np.interp(y, (0, .10, .22, .36, .50, .60), (.225, .188, .152, .128, .122, .118)))
    head = [ball("head", [0, .800, .010], [.262, .300, .268], PO), spl("neck", [(0, .74, .005, .123), (0, .65, .0, .116), (0, .56, 0, .114)], PO, .05)]
    body = [*head, spl("body", [(cx(y), y, cz(y), rad_(y)*.88) for y in (.58, .44, .30, .16, .0)], PO, .05)]
    arms = {1: Tube([(.055, .580, .005, .078), (.150, .602, .040, .064), (.232, .672, .072, .054), (.272, .748, .092, .043)]), -1: Tube([(-.055, .575, .010, .078), (-.155, .562, .062, .064), (-.248, .585, .118, .054), (-.318, .640, .150, .043)])}; cloth = []
    for sg, t in arms.items():
        body.append(t.shape(f"arm{sg}", PO, .045)); body.append(spl(f"thumb{sg}", [(*t.at(.84)[:3], .030), (*(t.at(.97)[:3]+V(-sg*.040, .012, .012)), .018)], PO, .016))
        for i, (u, dn, rr, sw) in enumerate(((.22, .205, .036, .004), (.38, .222, .034, .010), (.53, .212, .032, .012), (.68, .232, .031, .018), (.83, .226, .029, .022), (.97, .262, .025, .032))):   # the sheet hangs from the arm in soft pleats
            p = t.at(u); q = V(p[:3])+V(sg*(.012 if u > .9 else 0), -.010, -.012*(i % 2)); cloth.append(spl(f"hang{sg}{i}", [(*q, rr*.9), (*(q+V(sg*sw*.3, -dn*.40, -.004)), rr), (*(q+V(sg*sw*.8, -dn*.78, .004)), rr*.95), (*(q+V(sg*sw*1.3, -dn, .008)), rr*(.92 if u < .9 else .70))], PO, .042))
    folds = []; n = 15
    for i in range(n):
        a = 360*(i+g.uniform(-.22, .22))/n; dr = g.uniform(-7, 7); q = g.uniform(.80, 1.20); y0 = g.uniform(.44, .64); pts = []
        for t in (0, .3, .58, .82, 1.04):
            y = y0*(1-t); w = math.radians(a+dr*t); r = (.013+.034*t**.8)*q; trail = 1+.16*max(0, math.sin(w)*.85-math.cos(w)*.45)*t**2; o = rad_(max(0, y))*trail-r*(1.25 if t == 0 else .62-.25*t); pts.append((cx(y)+o*math.sin(w), y, cz(y)+o*math.cos(w), max(r, .0101)))
        folds.append(spl(f"fold{i}", pts, PO, .030))
    cut_ = []; m = 9
    for i in range(m):
        w = 2*math.pi*(i+g.uniform(-.25, .25))/m; h = g.uniform(.055, .095); cut_.append(ball(f"scallop{i}", R([cx(0)+.225*math.sin(w), -.004, cz(0)+.225*math.cos(w)]), [.105*g.uniform(.85, 1.25), h, .190], PS, rotate=[0, round(math.degrees(w), 2), 0], mode="sub", blend=.014))
    F = SDF([*body, *cloth]); C_ = Coat([*body], (0, 0))
    soft_ = [softfold(C_, f"drape{i}", p, w, PO, .13) for i, (p, w) in enumerate((([(52, .735), (40, .660), (27, .570), (19, .46), (14, .35)], .026), ([(-54, .720), (-42, .650), (-30, .56), (-21, .45), (-16, .34)], .027), ([(3, .655), (1, .590), (-2, .50), (-3, .40)], .024), ([(128, .74), (146, .66), (158, .56), (165, .44)], .028), ([(-130, .75), (-150, .66), (-166, .56), (-173, .44)], .027), ([(180, .70), (178, .60), (181, .48)], .024)))]
    sheet = grp("Sheet", [*body, *cloth, *folds, *soft_, *cut_, S("cylinder", "inside", [cx(0), 0, cz(0)], [.365, .170, .355], PS, mode="sub", round=.5, blend=.015), box("ground", [0, -1, 0], [4, 2, 4], PS, mode="sub")])
    # face: oval eyes with a glint, a laughing mouth, all lying on the cloth
    eyes = []; por = []
    for sg in (1, -1):
        p, nn = ray(F, (sg*.050, .826, 1), (0, 0, -1)); M = basis((0, 1, 0), nn); M = np.column_stack([np.cross(unit(V(0, 1, 0)-nn*nn[1]), nn), unit(V(0, 1, 0)-nn*nn[1]), nn]); eyes.append(put(f"eye{sg}", M@rot((0, 0, sg*-5)), p-nn*.004, [ball("oval", [0, 0, 0], [.042, .070, .028], OB)])); por.append(put(f"glint{sg}", M, p-nn*.004, [ball("a", [-.007, .015, .0115], [.0130, .0170, .0060], "#ffffff"), ball("b", [.007, -.013, .0120], [.0070, .0080, .0050], "#ffffff")]))
    eyes.append(over_("Mouth", head, [grp("smile", [cyl("round", [0, .764, .25], .050, .5, OB, axis="z"), cyl("top", [0, .858, .25], .108, .6, OB, axis="z", mode="sub", blend=.006)])], .0030, OB, .004))
    por += [ball("tongue", R(ray(F, (.004, .727, 1), (0, 0, -1))[0]+V(0, 0, .0005)), [.034, .017, .011], "#d98a86")]
    sheet["children"] += []
    lay = {"Porcelain": [sheet, *por], "Obsidian_eyes": eyes}; mats = {"Porcelain": {"material": "porcelain"}, "Obsidian_eyes": {"material": "obsidian"}}
    save(d, "c02", "Friendly little ghost of white porcelain under a sheet: round head, both arms lifted under the cloth, the sheet hanging from them in soft pleats and falling to a wavy hem that trails to one side; big oval eyes, a laughing mouth. Mass: head, body and arms as one blended form. Added: hanging pleats, fifteen body folds that widen to the hem, all blended. Cut: scallops in the hem and a shallow hollow under it, so that the edge reads as cloth. Not mirrored: the arms and the hem differ.",
         T("figurine", ["ghost", "spook"], mats, setting=["home"], depicts="ghost"), [L("Porcelain", [grp("Figure", lay["Porcelain"])], .15), L("Obsidian_eyes", [grp("Figure", eyes)], .1)])
    spot(d, "c02", (0, .874, .010), .232)


# ================================================================ monster
def monster():
    FU, FL, FD, SM, CR, DK, TO, HO, HD, CL, LI = "#8662b5", "#9b79c8", "#7450a3", "#a88bd0", "#f3e6cf", "#47203a", "#e07a80", "#f0a83e", "#c27a2a", "#f1dfbd", "#7a55a8"; d = DE+"monster_figure"; g = np.random.default_rng(7)
    core = [ball("belly", [0, .420, 0], [.700, .680, .600], FU), ball("head", [0, .640, .010], [.610, .560, .540], FU, blend=.10)]; C_ = Coat(core, (0, 0)); F = SDF(core)
    def clump(n, az, y, l, r, c, sw): return C_.lay(n, [(az, y), (az+sw*.30, y-l*.30), (az+sw*.8, y-l*.66), (az+sw*1.35, max(.085, y-l))], [r*.62, r, r*.86, r*.27], c, lift=[-.85*r, -.42*r, -.12*r, .42*r], blend=r*.22)
    fur = []; tones = (FU, FL, FU, FD)
    for j, (y, n) in enumerate(((.215, 13), (.325, 14), (.435, 14), (.545, 13), (.655, 12), (.765, 10))):
        for i in range(n):
            az = 360*(i+.5*(j % 2)+g.uniform(-.16, .16))/n; a = min(az % 360, 360-az % 360); belly_ = a < 40 and y < .40
            if (a < 47 and .40 < y < .79) or (a < 36 and y > .7) or belly_: continue
            fur.append(clump(f"fur{j}_{i}", az, y, .165*g.uniform(.88, 1.16), .058*g.uniform(.88, 1.14), tones[(i*3+j) % 4], g.uniform(5, 12)*(-1)**i))
    belly = [patch44("Belly", core[:1], [ball("b", [0, .265, .25], [.440, .400, .34], CR)], CR, .006)]
    belly += [clump(f"belly{i}", az, y, l, q, CR, sw) for i, (az, y, l, q, sw) in enumerate(((-29, .225, .120, .052, -6), (-10, .215, .125, .055, 5), (9, .220, .120, .053, -5), (28, .225, .115, .052, 6), (-36, .345, .150, .055, 7), (-18, .365, .160, .058, -6), (1, .355, .150, .056, 6), (19, .368, .165, .058, 5), (37, .345, .150, .054, -7)))]
    v = look((0, .70, 0), 0, 90)            # crown: locks from the middle outwards
    fur += [B.lay(f"crown{i}", B.Hide(core), v, [(.030*math.sin(w), -.030*math.cos(w)), (.105*math.sin(w+.15), -.105*math.cos(w+.15)), (.185*math.sin(w+.05), -.185*math.cos(w+.05)), (.240*math.sin(w+.25), -.240*math.cos(w+.25))], [.036, .054, .046, .014], [-.028, -.022, -.008, .022], tones[i % 4], .012) for i, w in enumerate(np.linspace(0, 2*math.pi, 9)[:-1]+.35)]
    # grin: a wide crescent cut in, rounded unlike teeth, a tongue
    cres = lambda c, g_=0: grp("grin", [cyl("low", [0, .612, .35], .205+g_, .36, c, axis="z"), cyl("high", [0, .905, .35], .355-g_, .8, c, axis="z", mode="sub")]); fz = lambda x, y: ray(F, (x, y, 1.5), (0, 0, -1))[0]
    hi = lambda x: .905-math.sqrt(.355**2-x*x); lo = lambda x: .612-math.sqrt(max(0, .205**2-x*x)); mouth = {**cres(DK), "mode": "sub", "blend": .008}
    xe = .1935; lips = [spl("lower_lip", [(*(fz(x, lo(x)-.006)+V(0, 0, -.004)), .015+.007*(1-abs(x)/xe)) for x in np.linspace(-xe, xe, 11)], SM, .012), spl("upper_lip", [(*(fz(x, hi(x)+.008)+V(0, 0, -.004)), .016) for x in np.linspace(-xe, xe, 9)], SM, .012), *[ball(f"dimple{sg}", R(fz(sg*.212, .585)+V(0, 0, .004)), [.030, .060, .030], SM, blend=.02) for sg in (1, -1)]]
    teeth = [box(f"tooth{i}", R(fz(x, hi(x))+V(0, -h_*.24, -.028)), [w_, h_*1.15, .036], CL, round=.85, rotate=[0, round(x*70, 1), round(-x*50, 1)]) for i, (x, w_, h_) in enumerate(((-.128, .036, .042), (-.076, .044, .058), (.022, .052, .046), (.080, .040, .062), (.126, .032, .036)))]+[box(f"tooth_low{i}", R(fz(x, lo(x)+.02)+V(0, .008, -.034)), [w_, h_, .034], CL, round=.85, rotate=[0, round(x*70, 1), 0]) for i, (x, w_, h_) in enumerate(((-.092, .040, .050), (.062, .034, .038)))]
    tongue = grp("Tongue", [ball("t", R(fz(-.010, .445)+V(0, -.012, -.050)), [.175, .070, .110], TO), ball("line", R(fz(-.010, .445)+V(0, .028, -.040)), [.014, .030, .120], shade(TO, .75), mode="sub", blend=.01)])
    nose = grp("Nose", [ball("n", R(fz(0, .608)+V(0, 0, .010)), [.078, .056, .056], "#5a3a78"), *[ball(f"hole{sg}", R(fz(0, .608)+V(sg*.018, -.012, .034)), [.014, .012, .020], "#33203f", mode="sub") for sg in (1, -1)]])
    # eyes of two sizes
    lids, eyes = [], []
    for n, x, y, r, iris in (("big", .112, .742, .098, "#3f9d8c"), ("small", -.118, .728, .066, "#e08a3a")):
        c = fz(x, y)+V(0, 0, -r*.28); Me = rot((-2, x*110, 0)); disc = lambda m_n, q, gg, col, dx=0, dy=0: grp(m_n, [ball("shell", [0, 0, 0], 2*r*(1+gg), col), cyl("disc", [dx, dy, r*.8], q, r*1.4, col, axis="z", mode="intersect")])
        eyes.append(put("Eye_"+n, Me, c, [ball("white", [0, 0, 0], 2*r, "#f8f4ea"), disc("rim", r*.56, .012, shade(iris, .5)), disc("iris", r*.49, .022, iris), disc("pupil", r*.27, .034, "#141015"), disc("light", r*.115, .050, "#ffffff", -r*.17, r*.20)]))
        lids.append(put("Lid_"+n, Me, c, [ball("shell", [0, 0, 0], 2*r*1.13, SM), box("upper", [0, r*1.60, 0], [4*r, 2*r, 4*r], SM, rotate=[3, 0, -x*70], mode="intersect", blend=.008)])); lids.append(put("Bag_"+n, Me, c, [ball("shell", [0, 0, 0], 2*r*1.12, SM), box("lower", [0, -r*1.60, 0], [4*r, 2*r, 4*r], SM, rotate=[-3, 0, 0], mode="intersect", blend=.008)]))
    # arms: one waves, the other rests on the belly; three fingers and a thumb with claws
    limbs, claws = [], []
    A = {"R": (Tube([(-.250, .520, .020, .085), (-.375, .505, .060, .074), (-.462, .590, .100, .064), (-.478, .690, .125, .054)]), V(-.482, .728, .130), V(-.08, 1, .10), V(.12, 0, 1)), "L": (Tube([(.250, .520, .020, .085), (.392, .430, .080, .076), (.405, .330, .190, .064), (.330, .305, .285, .054)]), V(.300, .305, .305), V(-.90, .10, .28), V(-.35, .05, -1))}
    for q, (t, wp, fd, pn) in A.items():
        sg = 1 if q == "L" else -1; limbs.append(t.shape("arm"+q, FU, .02)); M = basis(fd, pn); k = []
        for j, u in enumerate((.72, .46, .22)):
            for i, a in enumerate(range(0, 360, 72)):
                a = a+36*(j % 2)+g.uniform(-9, 9); r = .043*g.uniform(.9, 1.12); limbs.append(spl(f"arm_fur{q}{j}{i}", [(*t.on(max(0, u-.14), a, -.035)[0], r*.6), (*t.on(u, a+4, -.018)[0], r), (*t.on(min(1, u+.13), a-6, -.004)[0], r*.8), (*t.on(min(1, u+.24), a+5, .016)[0], r*.28)], tones[(i+j) % 4], .008))
        k = [box("palm", [0, .030, 0], [.112, .105, .058], SM, round=.9)]
        for i, (x, an, ln) in enumerate(((-.040, -.24*1, .078), (0, .0, .092), (.040, .24, .078))):
            e = V(x, .070, 0); dr = V(math.sin(an), math.cos(an), .16); k.append(spl(f"finger{i}", [(*(e-dr*.02), .027), (*(e+dr*ln*.5+V(0, 0, -.004)), .026), (*(e+dr*ln), .024)], SM, .012)); tip = e+dr*(ln+.012); claws.append(put(f"claw{q}{i}", M, wp, [spl("claw", [(*(tip-dr*.012+V(0, 0, -.006)), .0165), (*(tip+dr*.012+V(0, 0, -.002)), .0135), (*(tip+dr*.022+V(0, 0, .006)), .0112)], CL)]))
        th_ = 1 if q == "R" else -1; k.append(spl("thumb", [(th_*.040, .010, .010, .027), (th_*.078, .038, .024, .025), (th_*.096, .072, .034, .022)], SM, .014)); claws.append(put(f"claw{q}t", M, wp, [spl("claw", [(th_*.099, .076, .034, .0150), (th_*.107, .099, .042, .0103)], CL)])); limbs.append(put("Paw"+q, M, wp, k))
        if q == "R": limbs.append(put("Pads", M, wp, [ball("pad", [0, .024, .026], [.062, .054, .018], TO), *[ball(f"pad{i}", [x, .128+.012*(i == 1), .024+.006], [.026, .030, .016], TO) for i, x in enumerate((-.055, 0, .055))]]))
    # broad feet with three toes, a tuft of a tail
    feet = []
    for sg, yw, zz in ((1, 20, .105), (-1, -26, .125)):
        M = rot((0, yw, 0)); o = V(sg*.170, 0, zz); feet.append(put(f"Foot{sg}", M, o, [ball("sole", [0, .052, 0], [.205, .125, .270], SM), *[spl(f"toe{i}", [(x*.75, .050, .070, .046), (x*1.05, .043, .128+.010*(i == 1), .042)], SM, .018) for i, x in enumerate((-.066, 0, .066))], box("ground", [0, -.5, 0], [1, 1, 1], SM, mode="sub")])); claws += [put(f"toe_claw{sg}{i}", M, o, [spl("claw", [(x*1.08, .048, .152+.010*(i == 1), .020), (x*1.12, .036, .182+.010*(i == 1), .015), (x*1.14, .019, .200+.010*(i == 1), .0105)], CL)]) for i, x in enumerate((-.066, 0, .066))]
        feet += [clump(f"cuff{sg}{i}", sg*a, .150, .105, .044, tones[i % 4], 5) for i, a in enumerate((14, 34, 54))]
    tl = [spl(f"tail{i}", [(0, .25, -.27, .045), (dx*.5, .27+dy*.4, -.345, .056), (dx, .28+dy, -.395-.02*(i == 1), .045), (dx*1.5, .29+dy*1.7, -.425, .014)], tones[i % 4], .010) for i, (dx, dy) in enumerate(((-.05, .0), (.0, .055), (.055, -.01), (.0, -.055)))]
    # horns: one tall and curled, one short and blunt
    horns = []
    for n, pts, us in (("tall", [(.150, .830, -.010, .062), (.215, .935, -.015, .054), (.290, 1.005, -.010, .044), (.355, .985, .010, .034), (.362, .915, .030, .024), (.318, .895, .040, .0125)], (.16, .30, .44, .58, .72)), ("short", [(-.150, .835, -.010, .060), (-.200, .925, -.012, .053), (-.232, .995, -.008, .038), (-.238, 1.030, -.002, .020)], (.34, .56, .76))):
        t = Tube(pts); horns.append(grp("Horn_"+n, [t.shape("horn", HO), *[t.ring(f"groove{i}", u, .0115, HD, lift=.005, m=11, mode="sub", blend=.008) for i, u in enumerate(us)]])); fur += [spl(f"root_{n}{i}", [(*(V(pts[0][:3])+V(.070*math.sin(w), .012, .070*math.cos(w))), .030), (*(V(pts[0][:3])+V(.105*math.sin(w), -.020, .105*math.cos(w))), .034), (*(V(pts[0][:3])+V(.150*math.sin(w), -.066, .140*math.cos(w))), .012)], tones[i % 4], .010) for i, w in enumerate(np.linspace(0, 2*math.pi, 7)[:-1])]
    lay = {"Ceramic": [grp("Body", [*core, *lips, mouth]), grp("Belly_fur", [*belly, mouth]), *fur, *teeth, tongue, nose, *lids, *limbs, *feet, *tl], "Ceramic_horns": [*horns, *claws], "Ceramic_eyes": eyes}
    out(d, "c02", "Painted figure of a round shaggy monster friend who waves: violet fur in big soft clumps, cream belly, one wide grin with unlike teeth, one big and one small eye, one tall curled horn and one short blunt one, paws and feet with round claws. Mass: two blended balls; the fur in shingled rows of thick tapering locks, no two alike, that leave the face free. Cut: the grin as a crescent, horn grooves. Added: lips, lids, teeth, tongue, paws. Not mirrored: eyes, horns and arms differ on purpose.",
        "monster", ["monster", "creature"], lay)
    spot(d, "c02", (0, .840, .005), .44)


# ================================================================ hand puppet (drawn ten times life size)
def puppet():
    SK, SD, RE, RD, TE, TD, MU, MD, WH, WO, WD, HA, HL, DK = "#efc39c", "#d9a37c", "#c8473f", "#97302d", "#3f8f8c", "#2c6a69", "#e8b548", "#bd8a2c", "#f5efe2", "#a9713f", "#7d4f2a", "#b4562a", "#cc6d38", "#2c1f1c"; d = "everyday/props/toys/puppet"
    # stand: turned foot and post, a cross pin through it under the cloth
    stand = [lathe("foot", [0, .20, 0], [[1.02, -.20], [1.06, -.14], [1.06, -.03], [.98, .03], [.93, .06], [.90, .13], [.55, .20], [.30, .25]], WO), lathe("post", [0, 2.2, 0], [[.26, -1.80], [.17, -1.70], [.15, -1.55], [.20, -1.46], [.20, -1.40], [.14, -1.32], [.13, .0], [.13, 1.75]], WO), cyl("ring_line", [0, .125, 0], 2, .05, WD, mode="seam", blend=.022)]
    # body: an open cloth bell in two colours that meet in the middle
    prof = [(1.18, .92, .74), (1.55, .83, .67), (2.05, .70, .57), (2.55, .60, .49), (2.95, .55, .44), (3.22, .42, .35), (3.42, .26, .24)]; dx = .10
    bell = lambda q, c, ext=0: oval_lathe("bell", [[b+q, y-(ext if i == 0 else 0)+(ext if i == len(prof)-1 else 0)] for i, (y, a, b) in enumerate(prof)], dx, c)
    g = np.random.default_rng(3); BC = Coat([bell(0, TE)], (0, 0), out=2.5); arms = {1: Tube([(.34, 3.02, .0, .30), (.72, 3.02, .10, .300), (1.12, 3.24, .26, .285), (1.36, 3.58, .38, .330)]), -1: Tube([(-.34, 3.00, .0, .30), (-.74, 2.86, .16, .300), (-1.13, 2.80, .46, .285), (-1.38, 2.90, .80, .330)])}
    halves, frills, hands = [], [], []
    for sg, c, cd in ((1, TE, TD), (-1, RE, RD)):
        fo = []
        for i, a in enumerate((16, 44, 74, 104, 134, 163)):
            a = sg*(a+g.uniform(-5, 5)); w = g.uniform(.085, .125); y0 = g.uniform(2.3, 2.75); fo.append(BC.lay(f"fold{i}", [(a, y0), (a+sg*g.uniform(-3, 3), 1.95), (a+sg*g.uniform(-5, 5), 1.55), (a+sg*g.uniform(-6, 6), 1.20)], [w*.40, w*.8, w, w*1.12], c, lift=[-w*.40, -w*.42, -w*.40, -w*.35], blend=w*.85))
        t = arms[sg]; oc, od = (MU, MD); e = t.at(1); dr = t.dir(1)
        halves.append(grp(f"Half{sg}", [bell(0, c), *fo, box("half", [sg*2, 2.3, 0], [4, 6, 6], c, mode="intersect"), box("hem", [0, 1.22-2, 0], [6, 4, 6], cd, mode="sub"), {**bell(-.085, cd, .12), "mode": "sub"}]))
        halves.append(grp(f"Sleeve{sg}", [t.shape("sleeve", oc), *[t.ring(f"fold{i}", u, w, oc, a0, a1, lift=-w*.55, slant=sl, m=5, fade=True, blend=w*.8) for i, (u, a0, a1, w, sl) in enumerate(((.30, 40, 240, .075, .06), (.50, 90, 290, .080, -.05), (.66, -60, 130, .070, .05), (.82, 100, 300, .065, -.04)))], rod("end", e[:3], e[:3]+dr*.8, .8, oc, mode="sub"), rod("bore", e[:3]-dr*.16, e[:3]+dr*.3, e[3]-.075, od, mode="sub")]))
        x_ = unit(np.cross(dr, (0, 0, 1))); y_ = np.cross(dr, x_); frills.append(spl(f"frill{sg}", [(*(e[:3]+(x_*math.cos(a)+y_*math.sin(a))*(e[3]-.022+.026*math.sin(8*a+1.6))+dr*(.030*math.sin(8*a)-.01)), .062) for a in np.linspace(0, 2*math.pi, 33)], WH))
        # stuffed felt hand: four fingers and a thumb, stitched between
        pn = V(-.15*sg, .05, 1) if sg > 0 else V(.55, .75, .35); M = basis(dr, pn); th_ = -sg; k = [spl("wrist", [(0, -.34, 0, .150), (0, .02, 0, .155)], SK), box("palm", [0, .20, 0], [.44, .44, .23], SK, round=.95, blend=.06)]
        for i, (x, an, ln) in enumerate(((-.165, -.30, .27), (-.058, -.09, .33), (.058, .10, .33), (.165, .31, .26))): k.append(spl(f"finger{i}", [(x, .33, 0, .078), (x+math.sin(an)*ln*.55, .37+math.cos(an)*ln*.55, .015, .080), (x+math.sin(an)*ln, .37+math.cos(an)*ln, .045, .070)], SK, .025))
        k.append(spl("thumb", [(th_*.14, .10, .03, .085), (th_*.29, .23, .07, .084), (th_*.37, .37, .09, .072)], SK, .04)); hands.append(put(f"Hand{sg}", M, e[:3]+dr*.10, k))
    HB = SDF([halves[0], halves[2]]); band = grp("Hem_band", [bell(.020, WH), *[{**x, "points": [[*p[:3], round(p[3]+.022, 4)] for p in x["points"]], "color": WH} for h_ in (halves[0], halves[2]) for x in h_["children"] if x["name"].startswith("fold")], box("slab", [0, 1.325, 0], [6, .13, 6], WH, mode="intersect"), {**bell(-.06, WH, .12), "mode": "sub"}])
    FC = Coat([halves[0], halves[2]], (0, 0), out=2.5); pom = []
    for i, y in enumerate((2.80, 2.40, 2.00)): p, n_ = FC.at(0, y, .05); pom.append(ball(f"pompom{i}", R(p[0]), [.23, .23, .19], WH))
    # collar: two rings of felt petals with a bead of wool on each tip
    pet = lambda n, m, r, l, c, tilt, y: grp(n, [grp("petal", [ball("leaf", [0, 0, 0], [l*.74, .105, l], c)], rotate=[tilt, 0, 0])], at=[0, y, 0], repeat=rad(m, r))
    collar_ = [pet("Petals_low", 9, .43, .62, WH, 24, 3.33), pet("Petals_top", 9, .36, .50, MU, 14, 3.45)]; collar_[1] = grp("Turned", [collar_[1]], rotate=[0, 20, 0])
    # head: stuffed felt, round cheeks and nose, sewn-on eyes, an open smile
    hc = V(0, 4.12, .04); mass = [ball("skull", R(hc), [1.28, 1.30, 1.22], SK), ball("jaw", [0, 3.86, .10], [1.06, .78, 1.00], SK, blend=.14), *[ball(f"cheek{sg}", [sg*.31, 3.93, .40], [.46, .40, .36], SK, blend=.10) for sg in (1, -1)], ball("chin", [0, 3.62, .42], [.40, .28, .30], SK, blend=.10), spl("neck", [(0, 3.20, 0, .20), (0, 3.62, .02, .23)], SK, .06)]; HF = SDF(mass); fz = lambda x, y, l=0: (lambda p, n: p+n*l)(*ray(HF, (x, y, 3), (0, 0, -1)))
    smile = grp("smile", [cyl("round", [0, 3.925, .6], .270, 1.0, DK, axis="z"), cyl("top", [0, 4.38, .6], .530, 1.2, DK, axis="z", mode="sub", blend=.02)])
    face = [grp("Head", [*mass, {**grp("mouth", [smile, box("deep", [0, 3.8, .87], [2, 2, 1.0], DK, mode="intersect")]), "mode": "sub", "blend": .015}, spl("seam", [(0, 4.80, .30, .018), (0, 4.86, -.10, .018), (0, 4.60, -.50, .018), (0, 4.10, -.60, .018), (0, 3.70, -.45, .018)], SD, .02, mode="sub")]), ball("tongue", [0, 3.700, .455], [.30, .13, .22], "#dd7f78"), ball("nose", R(fz(0, 4.085, .055)), [.27, .25, .25], "#d8584c"),
            *[grp(f"ear{sg}", [ball("shell", [0, 0, 0], [.15, .36, .28], SK), ball("bowl", [sg*.065, .01, .03], [.10, .21, .16], SD, mode="sub", blend=.02)], at=[sg*.655, 4.06, -.02], rotate=[0, -sg*20, -sg*8]) for sg in (1, -1)], patch44("blush", mass[:4], [ball("b", [sg*.375, 3.965, .60], [.22, .20, .40], "#e7917c") for sg in (1, -1)], "#e7917c", .012)]
    for sg in (1, -1):
        p, n_ = ray(HF, (sg*.215, 4.275, 3), (0, 0, -1)); u_ = unit(V(0, 1, 0)-n_*n_[1]); M = np.column_stack([np.cross(u_, n_), u_, n_]); face.append(put(f"eye{sg}", M@rot((0, 0, -sg*5)), p-n_*.030, [ball("white", [0, 0, 0], [.235, .310, .150], WH), ball("iris", [-sg*.012, -.018, .046], [.150, .190, .090], "#4a7f95"), ball("pupil", [-sg*.012, -.020, .066], [.088, .115, .070], "#17130f"), ball("light", [-.034, .022, .094], [.036, .042, .020], "#ffffff")]))
    # cap in two colours with two drooping points, a rolled brim
    cap = []; tips = []
    for sg, c, cd in ((1, RE, RD), (-1, TE, TD)):
        cap.append(grp(f"Dome{sg}", [ball("dome", R(hc+V(0, .03, -.03)), [1.42, 1.46, 1.38], c), *[]  , spl("point", [(sg*.24, 4.60, -.04, .42), (sg*.58, 4.93, -.05, .31), (sg*.93, 5.03, -.02, .215), (sg*1.17, 4.83, .03, .140), (sg*1.24, 4.56, .06, .075)], c, .10), *[spl(f"tuck{i}", [(sg*x0, y0, z0, .05), (sg*x1, y1, z1, .06), (sg*x2, y2, z2, .04)], cd, .06, mode="sub") for i, (x0, y0, z0, x1, y1, z1, x2, y2, z2) in enumerate(((.60, 4.62, .32, .74, 4.72, .24, .86, 4.76, .16), (.60, 4.60, -.42, .74, 4.71, -.34, .86, 4.76, -.24)))],
            box("half", [sg*2, 4.6, 0], [4, 4, 4], c, mode="intersect"), put("low", rot((-10, 0, 0)), (0, 4.47, 0), [box("cut", [0, -2, 0], [6, 4, 6], cd)], mode="sub")])); tips.append(ball(f"tip{sg}", [sg*1.245, 4.44, .065], [.25, .25, .25], MU))
    DF = SDF([ball("dome", R(hc+V(0, .03, -.03)), [1.42, 1.46, 1.38], RE)]); br = []
    for a in np.linspace(0, 2*math.pi, 17): y = 4.47+.60*math.cos(a)*math.sin(math.radians(10)); p, n_ = ray(DF, (3*math.sin(a), y, 3*math.cos(a)), (-math.sin(a), 0, -math.cos(a))); br.append((*(p-n_*.010), .072))
    cap.append(spl("brim", br, MU))
    # wool: curls at temples and nape, brows
    wool = []; r2 = np.random.default_rng(8)
    for i, a in enumerate((50, 72, 96, 122, 148, 173, 198, 224, 250, 276, 300)):
        w = math.radians(a if a < 180 else a); y0 = 4.44+.09*math.cos(w); side_ = 70 < min(a, 360-a) < 100; ln = .34 if min(a, 360-a) < 100 else .56; p = lambda y, o: V((.66+o)*math.sin(w), y, .02+(.63+o)*math.cos(w)); b_ = V(math.cos(w), 0, -math.sin(w))*.075*(-1)**i
        wool.append(spl(f"curl{i}", [(*p(y0, -.05), .085), (*(p(y0-ln*.35, .015)+b_), .110), (*(p(y0-ln*.72, .02)-b_), .105), (*(p(y0-ln, .07)-b_*.2), .080), (*(p(y0-ln*.90, .15)+b_*.6), .048)], HL if i % 2 else HA))
    wool.insert(0, grp("Wig", [ball("wig", R(hc+V(0, .06, -.05)), [1.38, 1.40, 1.32], HA), ball("face_cut", [0, 3.98, .62], [1.36, 1.60, 1.34], HA, mode="sub", blend=.03), box("low", [0, 3.80-2, 0], [6, 4, 6], HA, mode="sub", blend=.05), *[ball(f"ear_cut{sg}", [sg*.70, 4.04, .02], [.40, .44, .38], HA, mode="sub", blend=.03) for sg in (1, -1)]]))
    wool += [spl(f"brow{sg}", [(*fz(sg*.110, 4.452, .012), .026), (*fz(sg*.210, 4.500, .018), .036), (*fz(sg*.325, 4.462, .012), .024)], HA) for sg in (1, -1)]
    Z = .1; up_ = lambda n, k: [grp(n, k, size=Z)]
    save(d, "c02", "Hand puppet on its wooden stand, a jester with a laughing face and open arms, drawn at ten times life size inside a shrunk group. Mass: a stuffed felt head, a cloth bell in two colours that meet in the middle, sleeves as bent tapering tubes. Cut: the body is open below and hollow, so that the turned post shows; sleeve ends, mouth, cap seam. Added: stuffed hands with four fingers and a thumb, frilled cuffs, felt petals round the neck, wool curls, pompoms, a cap with two drooping points. Repeats: petals. Not mirrored: the arms differ.",
         T("puppet", ["hand puppet", "glove puppet"], {"Wood": "wood", "Cotton": "cotton", "Felt": "felt", "Wool": "wool", "Felt_cap": "felt"}, setting=["home"]),
         [L("Wood", up_("Stand", stand), .5), L("Cotton", up_("Body", [*halves, band, *frills]), .9), L("Felt", up_("Head_hands", [*face, *hands, *collar_]), .95), L("Wool", up_("Hair", [*wool, *pom, *tips]), .95), L("Felt_cap", up_("Cap", cap), .95)])
    spot(d, "c02", (0, .446, .003), .138)


FUN = {k: v for k, v in list(globals().items()) if k in ("princess", "witch", "giant", "devil", "monster", "ghost", "puppet")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
