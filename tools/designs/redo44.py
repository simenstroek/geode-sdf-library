"""REDO 44: princess, witch, giant, devil, monster, ghost, hand puppet.
Usage: python tools/designs/redo44.py [name ...]   (writes the candidate; no name: all)
People: people.py's posed body (giant: drawn at 1.9 m and enlarged by its group), a face each, garments as that body a little larger, hanging cloth from `skirt` and `cloak`."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, snap, lens, skirt, cloak, plait, oval_lathe
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from redo01 import dressed, torso_part, button, patch_on, shoes, swept, hs
from redo07 import child_head, child_brows, Kid, Env, flip, softfold, stitch, tier, soft
from redo10 import poly
from redo18 import over_, eye_pair
from redo22 import adult_head, adult_brows, spot
from redo37 import curls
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
    sc = (0, .018); U = skirt("Under", UN, (W[0], wy-.010, W[2]+.004, .104, .086), (sc[0], 0, sc[1], .445, .415), folds=7, r=(.014, .052), ease=.78, seed=3, depth=.018, arc=(-50, 50), under=UD, inner=.04, blend=.038, drift=5)
    O = skirt("Over", OV, (W[0], wy-.004, W[2]+.004, .112, .092), (sc[0], 0, sc[1]-.012, .470, .440), folds=15, r=(.016, .062), ease=.76, seed=11, depth=.026, arc=(32, 328), under=OD, inner=.04, blend=.042, drift=6)
    h = P.hand_["L"]; hp = h[0]+h[1]@V(0, .60, .30)*h[2]
    lift_ = spl("lifted_fold", [(W[0]+.085, wy-.03, .02, .026), (.215, wy-.060, .055, .034), (*(hp+V(-.004, -.004, 0)), .020), (hp[0]+.025, .52, .080, .044), (.425, .26, .070, .060), (.455, -.05, .060, .072)], OV, .050); O["children"].insert(-2, lift_)
    op = [(-.022, wy+.02), (.022, wy+.02), (.215, -.10), (-.215, -.10)]; over = grp("Overskirt", [O, poly("opening", op, 0, 1.2, OD, mode="sub", blend=.012)]); OF = SDF([O])
    trim = []
    for sg in (1, -1):
        pts = []
        for i, y in enumerate(np.linspace(wy-.055, .030, 17)):
            x = sg*(.030+(wy-y)*.2125+.004); q, n = ray(OF, (x, y, 1.2), (0, 0, -1)); pts.append((*(q+n*(.002 if i % 2 else -.004)+V(sg*(.007 if i % 2 else -.004), 0, 0)), .0135+.004*(i/16)))
        trim.append(spl(f"edge{sg}", pts, LA))
    UF = Coat([U], sc)
    trim += [over_("Ribbon", [x for x in U["children"]], [box("w", [0, y, .3], [.62, h_, .6], OV) for y, h_ in ((.150, .020), (.105, .009))], .0045, BO, .003)]
    for y in (.60, .455, .30): q, n = ray(SDF([U]), (0, y, 1.2), (0, 0, -1)); s_ = 1+(.6-y)*1.1; trim.append(put("Bow", basis((0, 1, 0), n), q+n*.004, [ball("knot", [0, 0, .004], [.017, .019, .016], BO), B.muscle("loop", (.006, 0, 0), (.040, .008, 0), .014, .028, BO, .003, out=(0, 0, 1), **m_), spl("tail", [(.004, -.004, 0, .0101), (.014, -.024, .001, .0101), (.022, -.046, .0, .0101)], BO, .002, **m_)], size=round(s_, 3)))
    # the bodice's point lies on the skirts
    pt = [(cx-.120, wy+.010), (cx+.120, wy+.010), (W[0]+.012, wy-.105), (W[0]-.012, wy-.105)]
    basque = over_("Basque", [U["children"][0], O["children"][0], *cb], [poly("w", pt, 0, .5, BO)], .013, BO, .006); BF = Coat(cb, (W[0], W[2]))
    bod = grp("Bodice", [*cb, top(), box("low", [0, wy-.52, 0], [1, 1, 1], BO, mode="sub"), *[stitch(BF, f"seam{a}", [(a*.62, wy+.012), (a*.8, wy+.06), (a*1.05, wy+.11), (a*1.25, wy+.15)], .0024, OD) for a in (32, -32)], stitch(BF, "back_seam", [(180, wy+y) for y in (.012, .06, .11, .16)], .0024, OD)])
    lace = grp("Neck_lace", [*bigger(cb, .0045, LA), top(.004), grp("inner", [*top(-.012)["children"]], mode="sub")])
    sash = over_("Sash", [*cb, O["children"][0]], [put("tilt", rot((0, 0, 0)), (W[0], wy-.002, W[2]), [box("w", [0, 0, -.25], [.6, .030, .5], OD)])], .012, OD, .005)
    # bow behind, its tails on the skirt
    bk, bn = ray(SDF([O]), (W[0], wy-.02, -1.2), (0, 0, 1)); OC = Coat([O], sc)
    bow = [put("Back_bow", rot((6, 180, 0)), bk+V(0, .010, -.012), [ball("knot", [0, 0, .010], [.036, .042, .034], OD), B.muscle("loop", (.012, 0, 0), (.110, .020, .004), .032, .078, OD, .006, out=(0, 0, 1), **m_), B.muscle("dent", (.030, .006, .022), (.095, .020, .024), .014, .030, shade(OD, .75), .008, out=(0, 0, 1), mode="sub", **m_)]),
           *[OC.lay(f"bow_tail{sg}", [(180-sg*3, wy-.045), (180-sg*6, wy-.16), (180-sg*7, wy-.29), (180-sg*9, wy-.40)], [.014, .024, .028, .030], OD, lift=[-.002, -.012, -.016, -.018]) for sg in (1, -1)]]
    # short puffed sleeves, gathered into a band
    slv = []
    for q in "LR":
        t0 = P.arm_tube(q, 0, AR); pts = [(*t0.at(u)[:3], r) for u, r in ((.045, .042), (.115, .062), (.205, .064), (.275, .043))]; t = Tube(pts, t0.ref); slv.append(grp("Puff"+q, [t.shape("puff", BO, 0), *[spl(f"gather{i}", [(*t.on(u, an, l)[0], w) for u, l, w in ((.36, .001, .0102), (.66, .0045, .0102), (.95, .002, .0115))], OD, .010, mode="sub") for i, an in enumerate(range(10, 370, 45))], t.band("band", .985, .016, .0045, LA, round=.5)]))
    # hair: combed back into a knot with a plait round it, a curl before each ear
    hc, he = V(0, .640, -.080), V(.412, .420, .478); g_ = unit(V(0, .62, -.80)); srf = lambda d, o=0: hc+d*(1/np.linalg.norm(d/he)+o)
    cap = [ball("cap", R(hc), R(2*he-.03), HA), ball("face_cut", [0, .330, .470], [.660, .860, .760], HA, mode="sub", blend=.02), box("low", [0, -.24, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.40, .40, .02], [.20, .26, .24], HA, mode="sub", blend=.02, **m_)]
    st = []
    for i, a in enumerate(((.075, .74, .68), (.30, .70, .66), (.55, .56, .62), (.76, .32, .56), (.93, .06, .28), (.93, -.16, -.16), (.74, -.42, -.48), (.44, -.62, -.62), (.12, -.68, -.70))):
        a = unit(V(a)); st.append(spl(f"strand{i}", [(*srf(slerp(a, g_, t), o), w) for t, o, w in ((0, -.040, .034), (.16, -.030, .062), (.42, -.034, .076), (.70, -.024, .066), (.95, -.02, .040))], HL if i % 2 else HA, .006, **m_))
    kc = srf(g_, .055); Mk = basis(g_, (0, 1, .6)); ring_ = [tuple(kc+Mk@V(.185*math.sin(w), -.035, .185*math.cos(w))) for w in np.linspace(0, 2*math.pi, 13)]
    knot = [put("Knot", Mk, kc, [ball("ball", [0, .050, 0], [.330, .270, .330], HA), *[spl(f"coil{i}", [(.150*math.sin(w+i*2.1)*(1-.8*s_), .035+.155*s_, .150*math.cos(w+i*2.1)*(1-.8*s_), .046*(1-.45*s_)) for s_, w in zip(np.linspace(0, 1, 6), np.linspace(0, 3.4, 6))], HL if i == 1 else HA, .004) for i in range(3)]]), plait("Plait", ring_, .060, 7, HL, per=4, ref=g_)]
    curl_ = spl("ringlet", [(.352+.012*i/11+.030*math.sin(i*1.75), .600-.052*i, .215-.004*i+.030*math.cos(i*1.75), r) for i, r in enumerate((.020, .030, .036, .039, .040, .040, .039, .037, .034, .029, .022, .012))], HL, .0, **m_)
    hair = [P.headgrp("Hair", [*cap, *st, *knot, curl_]), P.headgrp("Brows", [child_brows("#2f2220", z, .85, -.4)])]
    # tiara on the crown of the head, before the knot; necklace, ear drops
    HS = SDF([*cap[:1], *[x for x in st[:6]]]); sp = lambda az, el, l: (lambda d: (lambda q, n: q+n*l)(*ray(HS, hc+d*1.6, -d)))(V(math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el))))
    el = lambda a: 50-20*(abs(a)/80)**2; tia = [spl("band", [(*sp(a, el(a), .008), .020) for a in np.linspace(-84, 84, 13)], GO), spl("band2", [(*(sp(a, el(a), .012)+V(0, .050*math.cos(math.radians(a)), .004)), .013) for a in np.linspace(-62, 62, 11)], GO)]
    for a, h_ in ((0, .235), (24, .165), (-24, .165), (46, .115), (-46, .115)):
        p0 = sp(a, el(a), .006); d = unit(V(.35*math.sin(math.radians(a)), 1, .10)); o_ = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); Mt = basis(d, o_)
        tia.append(put(f"leaf{a}", Mt, p0, [box("leaf", [0, h_/2-.01, 0], [h_*.62, h_+.02, .034], GO, cone=.9, round=.1), ball("pearl", [0, h_+.004, 0], [.044 if a else .054]*3, LA), ball("gem", [0, h_*.36, .020], [.040+.02*(a == 0), .056+.03*(a == 0), .030], "#c23a56" if a in (0, 46, -46) else "#5b8fc4")]))
    nk = Coat([*P.neck(SK), *P.torso(SK, 0)[:1]], (P.J["neck"][0], P.J["neck"][2]-.02)); yn = P.on("chest", (0, .400, 0))[1]
    chain = [fine("Chain", [nk.lay("chain", [(a, yn-.030-.038*math.cos(math.radians(a))) for a in np.linspace(-100, 100, 11)], .0032, GO, .0012)], 4), ball("drop", R(nk.at(0, yn-.080, .005)[0][0]), [.018, .024, .013], "#c23a56"), ball("drop_rim", R(nk.at(0, yn-.080, .001)[0][0]), [.026, .032, .011], GO)]
    gold = [P.headgrp("Tiara", tia), *chain, P.headgrp("Ear_drops", [ball("drop", [.362, .272, .005], [.040, .062, .040], GO, **m_)]), *[ball(f"stud{i}", R(BF.at(math.degrees(math.atan2(cx-W[0], .1)), y, .003)[0][0]), [.0135, .0135, .010], GO) for i, y in enumerate(np.linspace(wy+.020, Y0-.055, 4))]]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_dress": [U, over, *trim, bod, basque, lace, sash, *bow, *slv], "Gold_tiara": gold}
    d = DE+"princess_figure"
    out(d, "c02", "Painted figure of a young princess who lifts her gown at one side and holds the other hand out: raspberry overskirt open over a pale pink skirt, both in deep folds to the floor, fitted bodice with a heart-shaped neckline and a point, short puffed sleeves, dark hair in a knot with a plait round it and a curl before each ear, gold tiara with pearls and stones. Mass: a posed body and two bell-shaped oval cones. Cut: the overskirt's opening, neckline, gathers, lids, mouth. Added: folds that widen to the hem, the lifted fold, ruffled edge, bows, sash. Not mirrored: the pose is not.",
        "princess", ["princess", "queen"], lay, {"Gold_tiara": {"material": "gold"}})
    head_at(P, d, "c02", (0, .625, -.075), .84)


FUN = {k: v for k, v in list(globals().items()) if k in ("princess", "witch", "giant", "devil", "monster", "ghost", "puppet")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
