"""REDO 55: zombie, vampire, mummy, troll, elf, dwarf, mermaid, astronaut.
Usage: python tools/designs/redo55.py [name ...]   (writes the candidate; no name: all)
People: people.py's posed body, a face each, garments as that body a little larger."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, snap, lens, ik, plait, oval_lathe, ribbon
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from redo01 import dressed, torso_part, button, shoes, hs
from redo07 import Kid, flip, softfold, stitch, tier
from redo10 import poly
from redo18 import over_
from redo22 import adult_head, adult_brows, spot
from redo44 import out, head_at, sewn, slerp, ov
m_ = dict(mirror="x"); shade, tone = B.shade, B.tone; DE = "everyday/props/decor/"
rad_ = math.radians


# ---------------------------------------------------------------- shared
def face(kids, big=(1, 1), mouth=True, drop=()):
    """adult_head's shapes with eyes enlarged (left, right) and, for an own mouth, its lips taken out."""
    o = []
    for x in kids:
        n = x["name"]
        if n.startswith(tuple(drop)) if drop else False: continue
        if not mouth and n in ("upper_lip", "lower_lip", "mouth_line", "corner"): continue
        if n in ("eye_l", "eye_r"): x = {**x, "size": big[n == "eye_r"]}
        o.append(x)
    return o
def grin(kids, pts, lip, dark, rim=.013, teeth=(), tooth="#f3ead2", tongue=None):
    """An open grin on the head `kids`: (x, y, half height) from corner to corner, soft lips round it, teeth (x, y, w, h[, turn]) set in it."""
    F = SDF(kids); z = lambda x, y: float(F.hits([[x, y, 1.6]], [[0, 0, -1]])[0][0, 2]); q = curve([(x, y, 0, r) for x, y, r in pts], 4)[:, [0, 1, 3]]
    k = [spl("lips", [(x, y, z(x, y)-.010, r+rim) for x, y, r in q], lip, .014), spl("mouth", [(x, y, z(x, y)+.004, r) for x, y, r in q], dark, .004, mode="sub")]
    if tongue: k.append(ball("tongue", [tongue[0], tongue[1], z(*tongue[:2])-.030], [.10, .050, .050], "#c96a72"))
    return k+[box(f"tooth{i}", [t[0], t[1], z(t[0], t[1])-.018], [t[2], t[3], .036], tooth, round=.45, rotate=[0, round(60*t[0]), (t[4] if len(t) > 4 else 0)]) for i, t in enumerate(teeth)]
def jags(n, M, at, r, count, depth, c, a0=0, wide=1.0, oval=1.0):
    """Cutter for a torn hem: wedges in a ring round local y of M, reaching `depth` up from `at`."""
    w = 2*math.pi*r/count*wide; h = depth
    return put(n, M, at, [grp("ring", [grp("wedge", [box("w", [0, 0, r], [w*.72, w*.72, r*1.6], c, rotate=[0, 0, 45])], size=1)], rotate=[0, a0, 0], repeat=rad(count, 0))], mode="sub")
def tufts(n, hc, he, part, rows, cs, blend=.010):
    """Locks of hair from a whorl `part` over the ellipsoid hc, he: (azimuth, end angle from the crown, width, swing, lift)."""
    srf = lambda d, o=0: hc+d*(1/np.linalg.norm(d/he)+o); k = []
    for i, (a, ed, w, b, up) in enumerate(rows):
        D_ = lambda q, tw: V(math.sin(q)*math.sin(rad_(a)+tw), math.cos(q), math.sin(q)*math.cos(rad_(a)+tw))
        k.append(spl(f"{n}{i}", [(*srf(slerp(part, unit(D_(ed*u, tw)), min(1, .25+u)), o), r*w) for u, tw, o, r in ((.08, 0, -.02, .055), (.38, b*.5, -.022, .092), (.68, -b*.4, -.010+up*.15, .088), (.90, b*.7, .015+up*.55, .058), (1.04, b*1.4, .030+up, .015))], cs[i % len(cs)], blend))
    return k
def big_hands(P, f, poles, arm=(.300, .262)):
    """Hands f times as large; wrist and elbow found again."""
    for q in "LR":
        wr, M, Lh, h = P.hand_[q]; Lh *= f
        if "grip" in h: wr = V(h["grip"])-M@V(0, .47, .082+h["r"]/Lh)*Lh
        P.hand_[q] = (wr, M, Lh, h); P.J["wrist"+q] = wr; P.J["elbow"+q], st = ik(P.J["shoulder"+q], wr, arm[0]*P.k, arm[1]*P.k, poles[q]); print("arm", q, round(st, 2))


# ================================================================ zombie
def zombie():
    SK, S2, LIP, HA, HL, SH, SD, TI, TR, TD, BO, SO, S3 = "#8fbf6a", "#7aa957", "#6f9a50", "#4b3a3f", "#64505a", "#e6e2d3", "#b9b4a2", "#c8503f", "#6b5a78", "#4d4058", "#5b3f30", "#e4a63e", "#c8503f"
    P = Person(1.74, "m", 1.0, head_size=1.12, pelvis=dict(at=(0, 0), drop=.030, rot=(0, 7, 4)), chest=(3, -4, -5), head=(4, -5, 11), shrug=dict(L=(0, .022, .02), R=(0, .002, .02)), feet=dict(L=dict(at=(.120, .085), yaw=26), R=dict(at=(-.120, -.050), yaw=-20)), knees=dict(L=(.25, 0, 1), R=(-.1, 0, 1)),
               hands=dict(L=dict(at=(.225, 1.425, .455), fwd=(.10, -.42, 1), palm=(-.10, -1, -.42), pose="rest"), R=dict(at=(-.215, 1.255, .455), fwd=(-.14, -.62, 1), palm=(.10, -1, -.62), pose="rest")), elbows=dict(L=(.5, -1, 0), R=(-.6, -1, 0)))
    P.report(); k = P.k; big_hands(P, 1.10, dict(L=(.5, -1, 0), R=(-.6, -1, 0)))
    head, HF, z = adult_head(SK, "#c79a2b", LIP, "m", nose=1.15, nose_w=1.35, wide=1.04, jaw=1.08, smile=1.5, lash=.1, look_=(0, -.002))
    head = face(head, (1.34, 1.10), False); head += grin(head, [(-.128, .232, .013), (-.060, .186, .032), (.036, .168, .046), (.118, .200, .042), (.176, .268, .015)], LIP, "#5a2f3a", rim=.0085, teeth=[(-.048, .208, .046, .044, 4), (.040, .204, .058, .056, -3), (.122, .232, .046, .044, 16), (.080, .140, .050, .040, 8)], tongue=(-.005, .140))
    head += [ball("bag", [.142, .428, z(.142, .428)-.016], [.150, .052, .050], S2, blend=.020, **m_)]
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.torso(SK, 0, hips=False), *[P.arm_tube(q, 0).shape("arm"+q, SK, .02) for q in "LR"], *P.hand("L", SK), *P.hand("R", SK), *[P.leg_tube(q, 0).shape("leg"+q, SK) for q in "LR"]]
    # shirt: torn sleeves, one long, one short, a tear at the side and a ragged tail over the trousers
    body = torso_part(P, SH, .014, ("Chest", "Waist", "Pelvis", "deltoid")); cb = [x for x in body if x["name"] in ("Chest", "Waist")]; F = Coat(body, (0, 0)); pc = P.pelvis_[0]; arms, bores = [], []
    for q, u1, rr in (("L", .80, (.070, .070, .062, .058, .056)), ("R", .40, (.072, .076, .074, .062, .052))):
        full = P.arm_tube(q, 0, [x*k for x in rr]); t = Tube([full.at(u) for u in np.linspace(0, u1, 5)], full.ref); e = t.at(1); d = t.dir(1)
        fl = ((.42, 70, 250, .014, .08), (.52, 95, 265, .015, -.06), (.62, 60, 240, .013, .05)) if q == "L" else ((.55, 60, 240, .014, .12), (.78, -80, 90, .012, -.06))
        arms += [t.shape("sleeve"+q, SH, .025), *[t.ring(f"fold{q}{i}", u, w, SH, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(fl)]]
        bores += [rod("bore"+q, e[:3]-d*.050, e[:3]+d*.12, e[3]-.011, SD, mode="sub"), rod("end"+q, e[:3], e[:3]+d*.12, e[3]*1.6, SD, mode="sub"), jags("torn"+q, basis(d, (0, 0, 1)), e[:3]+d*.004, e[3], 6 if q == "L" else 7, .03, SD, 20)]
    tail_y = pc[1]-.115; folds = [softfold(F, f"f{i}", p, w, SH, .14) for i, (p, w) in enumerate((([(48, 1.10), (70, 1.06), (100, 1.08)], .018), ([(-46, 1.12), (-72, 1.07), (-104, 1.09)], .018), ([(150, 1.09), (182, 1.05), (216, 1.08)], .019), ([(-60, 1.28), (-44, 1.22), (-30, 1.20)], .013), ([(150, 1.30), (166, 1.21), (170, 1.12)], .017)))]
    ta, tr_ = F.frame(-52, 1.075, 0); tear = grp("Tear", [box("a", [0, 0, 0], [.030, .115, .12], SD, rotate=[0, 0, 22]), box("b", [.016, -.016, 0], [.052, .052, .12], SD, rotate=[0, 0, 50])], at=ta, rotate=tr_, mode="sub")
    fr_ = lambda a, c: stitch(F, f"placket{a}", [(a, y) for y in np.linspace(1.02, 1.30, 6)], .0026, c)
    NK = P.on("chest", (.004, .392, .030)); nb = put("neck", P.chest_[1]@rot((14, 0, 0)), NK, [ball("scoop", [0, 0, 0], [.150, .120, .165], SD)], mode="sub")
    shirt = [grp("Shirt", [*[x for x in body if x["name"] != "Pelvis"], *arms, *folds, fr_(-9, SD), nb, *bores, tear])]; tl_s = tier("Shirt_tail", SH, (pc[0], pc[2]-.008), (.202, .174), pc[1]+.150, tail_y-.02, .76, 1.16, 12, .020, 3, .30)
    tl_s["children"][-1] = hs("tail", (0, tail_y, 0), (.10, -1, 0), SD); tl_s["children"] += [jags("tail_torn", rot((0, 0, 3)), V(pc[0], tail_y-.002, pc[2]), .185, 12, .04, SD, 8), oval_lathe("inside", [[.172, tail_y-.1], [.166, tail_y+.012], [.12, tail_y+.05]], .028, SD, at=(pc[0], 0, pc[2]-.008), mode="sub")]; shirt.append(tl_s)
    ty = P.on("chest", (0, .358, 0)); cx = ty[0]; o_, M = P.chest_; lf = [(.004, .352), (.052, .262), (.098, .292), (.086, .384), (.030, .384)]
    shirt.append(over_("Collar", [*cb, *P.neck(SH, .010)], [put(f"leaf{sg}", M@rot((0, 0, 7 if sg > 0 else 0)), o_, [poly("p", [(sg*x*k, y*k) for x, y in lf], -.02, .4, SH)]) for sg in (1, -1)]+[put("stand", M, P.on("chest", (0, .400, -.070)), [box("s", [0, 0, 0], [.20, .050, .19], SH)])], .0095, SH, .004, cuts=[nb]))
    shirt += [button(F, -1, y, "#8d8878", .0085, .001) for y in (1.045, 1.12)]
    # tie: pulled loose, swung to one side, its tip torn off
    kn = F.at(5, 1.292, .010)[0][0]; tm = rot((0, 0, 13)); tl = lambda pts: [V(kn)[:2]+(tm@V(x, y, 0))[:2] for x, y in pts]
    tie = [over_("Tie", bigger([x for x in body if not x["name"].startswith("delt")], .002, TI), [poly("blade", tl([(-.015, 0), (.015, 0), (.038, -.235), (.000, -.285), (-.038, -.215)]), -.05, .4, TI)], .010, TI, .006, cuts=[box(f"stripe{i}", R([*(V(kn)[:2]+(tm@V(0, -y, 0))[:2]), .2]), [.2, .006, .5], shade(TI, .62), rotate=[0, 0, 45], mode="seam", blend=.004) for i, y in enumerate((.07, .13, .19))]),
           grp("Knot", [box("knot", [0, 0, 0], [.044, .040, .030], TI, round=.45), box("s1", [.033, -.004, 0], [.030, .09, .09], TI, rotate=[0, 0, -16], mode="sub"), box("s2", [-.033, -.004, 0], [.030, .09, .09], TI, rotate=[0, 0, 16], mode="sub")], at=R(kn), rotate=[-14, 0, 13]),
           spl("loop", [(*p, .0110) for p in [kn, *snap(SDF([*cb, *P.neck(SH, .010)]), [P.on("chest", q) for q in ((.050, .340, .085), (.078, .410, -.005), (.052, .428, -.075), (0, .434, -.100), (-.052, .424, -.075), (-.074, .398, -.005), (-.042, .325, .085))], .006), kn]], TI)]
    # trousers: ragged at the hem, one torn at the knee, a patch on the other
    legs = torso_part(P, TR, .012, ("Pelvis", "Waist")); lk, cut, tubes = [], [], {}; fl = [(.42, 100, 260, .014, .03), (.52, 110, 250, .016, -.03), (.60, -70, 80, .014, .03), (.80, 60, 260, .014, .03)]
    for q, u1 in (("L", .86), ("R", .78)):
        full = P.leg_tube(q, 0, [x*k for x in (.100, .092, .078, .080, .082)]); t = Tube([full.at(u) for u in np.linspace(0, u1, 6)], full.ref); tubes[q] = t; e = t.at(1); d = t.dir(1); lk.append(t.shape("leg"+q, TR, .03)); lk += [t.ring(f"fold{q}{i}", u/u1, w, TR, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w) for i, (u, a0, a1, w, sl) in enumerate(fl) if u/u1 < .95]
        cut += [rod("bore"+q, e[:3]-d*.050, e[:3]+d*.1, e[3]-.013, TD, mode="sub"), rod("end"+q, e[:3], e[:3]+d*.2, .15, TD, mode="sub"), jags("torn"+q, basis(d, (0, 0, 1)), e[:3]+d*.004, e[3], 7, .04, TD, 10 if q == "L" else 35)]
    kp, kn_ = tubes["R"].on(.56/.78, 0); Mk = basis(V(0, 1, 0), kn_); cut.append(put("Knee_hole", Mk, kp, [box("a", [0, 0, 0], [.095, .030, .10], TD, rotate=[0, 0, 8]), box("b", [.006, -.006, 0], [.050, .050, .10], TD, rotate=[0, 0, 45])], mode="sub"))
    FT = SDF([tubes["L"].shape("l", TR)]); lp, ln = tubes["L"].on(.42, 20)
    class One:
        F = FT
        @staticmethod
        def frame(a, y, l): N_ = unit(ln); u_ = V(0, 1, 0); u_ = unit(u_-N_*(u_@N_)); return R(lp), euler(np.column_stack([np.cross(u_, N_), u_, N_]))
    trousers = [grp("Trousers", [*legs, *lk, hs("top", (0, pc[1]+.05, 0), (0, 1, 0), TR), *cut]), *sewn("Patch", One, 0, 0, .085, .090, 9, "#7f9a5c", "#e8dcb8")]
    # one shoe; the other foot in a sock with a hole, its big toe peeping out
    a, b = P.shoe("L", BO, "#35271f", wide=1.08); Ls = [("throat", 0)]; a[0]["children"] += [grp("throat", [box("line", [.001, .1, .075], [.044, .3, .085], shade(BO, .6), round=.3)], mode="seam", blend=.004), box("cap", [0, .05, .245], [.3, .3, .14], shade(BO, .6), mode="seam", blend=.004), ball("opening", [0, .118, -.012], [.070, .03, .085], shade(BO, .45), mode="sub"), *[rod(f"lace{i}", (-.020, .101-.0135*i-.002*i*i, .040+.019*i), (.022, .101-.0135*i-.002*i*i, .043+.019*i), .0052, "#e6e2d3", round=1) for i in range(3)], spl("lace_end", [(.020, .100, .046, .010), (.052, .070, .075, .010), (.070, .022, .090, .010), (.088, .011, .125, .010)], "#e6e2d3")]
    boots = [*a, *b, P.leg_tube("L", .006).shape("ankle", SO, 0)]; boots[-1]["points"] = [R(P.leg_tube("L", .008).at(u)) for u in (.80, .9, .99)]
    o, MF = P.foot_["R"]; mr = -1; tl_ = P.leg_tube("R", .008); sock = grp("Sock", [ball("heel", [0, .044, -.032], [.086, .098, .100], SO), spl("instep", [(0, .100, -.004, .045), (mr*.002, .068, .055, .042), (mr*.004, .042, .115, .036)], SO, .03), ball("ball_of_foot", [mr*.004, .030, .125], [.112, .062, .110], SO, blend=.03), spl("toe_end", [(-.022, .028, .150, .024), (.026, .028, .160, .026)], SO, .02), spl("loose_toe", [(mr*-.040, .028, .150, .020), (mr*-.045, .028, .178, .019)], SO, .012), box("ground", [0, .509, .05], [1, 1, 1], SO, mode="intersect")])
    toe = spl("big_toe", [(mr*-.042, .028, .165, .0155), (mr*-.048, .029, .200, .0165), (mr*-.049, .030, .214, .0155)], SK); boots.append(put("Sock_foot", MF, o, [sock], size=round(k, 5))); skin.append(put("Toe", MF, o, [toe, box("nail", [mr*-.050, .043, .216], [.018, .006, .018], tone(SK, "#ffffff", .45), round=.6)], size=round(k, 5)))
    boots += [spl("sock_leg", [R(tl_.at(u)) for u in (.80, .88, .99)], SO), *[tl_.band(f"sock_stripe{i}", u, .022, .003, S3, round=.4) for i, u in enumerate((.86, .925))]]
    # hair: a dull mop that stands up on one side
    hc, he = V(0, .640, -.080), V(.360, .395, .440); g = np.random.default_rng(5); ha = [ball("cap", R(hc), R(2*he), HA), ball("nape", [0, .36, -.215], [.58, .50, .46], HA, blend=.06), ball("face_cut", [0, .370, .450], [.640, .880, .720], HA, mode="sub", blend=.02), box("low", [0, -.32, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.40, .43, .02], [.22, .28, .22], HA, mode="sub", blend=.02, **m_)]
    ha += tufts("tuft", hc, he, unit(V(-.25, .92, -.20)), [(360*(i+g.uniform(-.2, .2))/14, (1.18, 1.05, 1.30, 1.55, 1.75, 2.0, 2.0, 1.9, 2.05, 1.8, 1.6, 1.45, 1.10, 1.25)[i], g.uniform(.82, 1.05), g.uniform(-.35, .35), (.05, .10, .06, .05, .04, .03, .03, .04, .03, .05, .10, .16, .13, .09)[i]) for i in range(14)], (HA, HL))
    ha += [spl(f"spike{i}", [(x*.7, .96, zz-.03, .060), (x, 1.05, zz-.02, .045), (x*1.25+dx, 1.13+h, zz+dz, .013)], (HL, HA)[i % 2], .02) for i, (x, zz, dx, h, dz) in enumerate(((-.10, .02, -.05, .05, .02), (.04, -.04, .06, .07, -.05), (.15, .05, .08, .01, .03), (-.02, -.20, -.02, .02, -.10)))]
    br = fine("Brows", [spl("l", [(.060, .640, z(.06, .60)+.006, .010), (.130, .690, z(.13, .64)-.002, .015), (.215, .672, z(.215, .62)-.004, .009)], HA), spl("r", [(-.055, .604, z(.055, .604)+.008, .011), (-.130, .612, z(.13, .612)+.006, .015), (-.215, .584, z(.215, .584)+.004, .009)], HA)], 3)
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": [P.headgrp("Hair", ha), P.headgrp("Brows", [br])], "Ceramic_shirt": [*shirt, *tie], "Ceramic_trousers": trousers, "Ceramic_shoe": boots}
    out(DE+"zombie_figure", "c02", "Painted figure of a funny green zombie who shuffles along with both arms held out: one eye larger than the other, a lopsided grin with gaps, a mop that stands up at one side, a torn pale shirt with one long and one short sleeve, a tie pulled loose, patched trousers ragged at the hem, one shoe, the other foot in a striped sock with the big toe peeping out. Mass: a posed body, garments that body a little larger. Cut: torn hems by rings of wedges, tears down to the skin, sleeve ends, mouth, lids. Added: folds, collar, tie, patch with stitches, teeth, locks. Repeats: the wedges. Not mirrored: the pose is not.",
        "zombie", ["zombie"], lay, up=-.009)
    head_at(P, DE+"zombie_figure", "c02", (0, .690, -.080), .73, -.009)


# ================================================================ vampire
def vampire():
    SK, S2, LIP, HA, HD, SU, SL, WS, WA, BT, CO, CI, SO = "#e4d9d8", "#c9b7bd", "#a8505a", "#2a2630", "#46404f", "#444352", "#2b2a35", "#f2eee6", "#6d6f86", "#c3323b", "#2c2a36", "#b52b36", "#1b1a20"
    G = V(.640, 1.515, .120)
    P = Person(1.80, "m", .98, head_size=1.07, pelvis=dict(at=(0, 0), drop=.008, rot=(0, -6, 3)), chest=(-2, 4, -3), head=(1, 10, -4), feet=dict(L=dict(at=(.120, .050), yaw=26), R=dict(at=(-.100, -.010), yaw=-14)), knees=dict(L=(.2, 0, 1), R=(-.1, 0, 1)),
               hands=dict(L=dict(grip=G, along=(.05, 1, -.10), r=.022, fwd=(.80, .10, .60)), R=dict(at=(-.100, 1.075, .195), fwd=(1, .20, .02), palm=(.05, -.08, -1), pose="flat")), elbows=dict(L=(.05, -1, .55), R=(-1, -.35, -.35)), shrug=dict(L=(0, .020, 0)))
    P.report(); k = P.k; W, pc, NK = P.J["waist"], P.pelvis_[0], P.J["neck"]
    head, HF, z = adult_head(SK, "#a8662c", LIP, "m", nose=1.12, nose_w=.95, wide=.98, jaw=.96, chin=1.3, smile=2.6, lash=.6, look_=(0, .001), lips=.95)
    skull = head[:9]; head = face(head, (1.10, 1.10))
    head += [spl("ear_tip", [(.312, .500, -.045, .036), (.338, .575, -.075, .026), (.352, .632, -.105, .0105)], SK, .025, **m_)]
    fangs = [fine("Fangs", [lathe("fang", [.052, .176, z(.052, .190)+.014], [[.0015, -.036], [.0075, -.018], [.0125, .004], [.0125, .020]], "#fbf6ea", **m_)], 4)]
    skin = [P.headgrp("Head", head, blend=.004), P.headgrp("Teeth", fangs), *P.neck(SK), *P.hand("L", SK), *P.hand("R", SK)]
    # hair: the skull a little larger, its edge a point in the forehead, combed back in fine grooves
    ha = [ball("cap", [0, .668, -.085], [.725, .745, .862], HA), ball("nape", [0, .38, -.215], [.590, .50, .48], HA, blend=.06), box("low", [0, -.30, 0], [2, 1, 2], HA, mode="sub", blend=.02),
          *[grp(f"temple{sg}", [ball("t", [0, 0, 0], [.400, .94, .74], HA)], at=[sg*.175, .395, .440], rotate=[0, 0, sg*-10], mode="sub", blend=.012) for sg in (1, -1)], ball("ear_cut", [.37, .47, .0], [.20, .36, .22], HA, mode="sub", blend=.015, **m_), box("sideburn", [.292, .505, .070], [.034, .200, .050], HA, round=.6, blend=.01, **m_)]
    FH = SDF(ha[:2]); C0 = V(0, .60, -.10)
    for i, x0 in enumerate((.030, .085, .140, .195, .250)):
        pts = []
        for a in np.linspace(60-6*i, 205-6*i, 8): d = unit(V(x0*1.9*math.sin(rad_(min(150, max(30, a))))+.02, math.sin(rad_(a)), math.cos(rad_(a)))); q, n = FH.hits([C0+d*1.5], [-d]); pts.append((*(q[0]+n[0]*.004), .0125))
        ha.append(spl(f"comb{i}", pts, HD, .010, mode="sub", **m_))
    hair = [P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HA, z, 1.35, .9, .022)])]
    # shirt, waistcoat, jacket: the body three times, each a little larger
    chest = lambda c, g: torso_part(P, c, g, ("Chest", "Waist")); N0 = P.on("chest", (0, .372, 0)); cx = N0[0]; o_, Mc = P.chest_
    collar = over_("Shirt_collar", [*chest(WS, .008), *P.neck(WS, .010)], [*[poly(f"wing{sg}", [(cx+sg*x, y) for x, y in ((.004, N0[1]+.004), (.034, N0[1]-.030), (.066, N0[1]+.022), (.060, N0[1]+.066), (.018, N0[1]+.050))], -.02, .4, WS) for sg in (1, -1)], put("stand", Mc, P.on("chest", (0, .425, -.060)), [box("s", [0, 0, 0], [.18, .040, .17], WS)])], .006, WS, .004)
    shirt = [grp("Shirt", [*chest(WS, .008), hs("low", (0, 1.16, 0), (0, -1, 0), WS)]), collar]
    F1 = Coat(chest(WA, .014), (W[0], W[2])); vv = lambda y0, y1, w0, w1, n, c, z0=0: poly(n, [(cx-w0, y0), (cx+w0, y0), (cx+w1, y1), (cx-w1, y1)], z0, 1, c)
    waist = [grp("Waistcoat", [*chest(WA, .014), put("neck", Mc@rot((12, 0, 0)), P.on("chest", (0, .400, .012)), [ball("scoop", [0, 0, 0], [.190, .200, .20], WA)], mode="sub"), poly("vee", [(cx-.085, 1.50), (cx+.085, 1.50), (cx+.002, 1.225), (cx-.002, 1.225)], 0, 1, WA, mode="sub"), box("back", [0, 1.2, -.62], [2, 2, 1.2], WA, mode="sub"), hs("low", (0, 1.00, 0), (0, -1, 0), WA), stitch(F1, "front", [(0, y) for y in np.linspace(1.02, 1.21, 5)], .0028, shade(WA, .55))])]
    waist += [button(F1, 5, y, "#c9ccd8", .0085, .002) for y in (1.06, 1.115, 1.17)]
    jb = [*torso_part(P, SU, .024, ("Chest", "Waist", "Pelvis", "deltoid"))]; FJ = Coat(jb, (W[0], W[2])); jy = pc[1]-.115; arms, cf = [], []
    front = poly("front", [(cx-.105, 1.50), (cx+.105, 1.50), (cx+.072, 1.16), (cx+.062, 1.02), (cx+.125, .80), (cx-.125, .80), (cx-.062, 1.02), (cx-.072, 1.16)], 0, 1, SL)
    up_, lo_ = poly("front_top", [(cx-.118, 1.52), (cx+.118, 1.52), (cx+.060, 1.06), (cx-.060, 1.06)], 0, 1, SL), poly("front_low", [(cx-.060, 1.07), (cx+.060, 1.07), (cx+.150, .78), (cx-.150, .78)], 0, 1, SL)
    fl = [(.24, 60, 230, .013, .10), (.42, 95, 265, .014, .05), (.50, 105, 255, .015, -.04), (.62, 60, 220, .012, .05)]
    for q in "LR":
        t, a = dressed(P, q, SU, [x*k for x in (.070, .070, .058, .052, .046)], 0, "arm", fl); arms += a; cf += [t.band("cuff"+q, .992, .030, -.003, WS, round=.3), *[(lambda p: ball(f"stud{q}{i}", R(p), .0135, "#c9ccd8"))(t.on(u, 65, .0)[0]) for i, u in enumerate((.86, .90))]]
    folds = [softfold(FJ, f"f{i}", p, w, SU, .12) for i, (p, w) in enumerate((([(60, 1.13), (82, 1.09), (108, 1.10)], .016), ([(-60, 1.13), (-82, 1.09), (-106, 1.10)], .016), ([(150, 1.11), (182, 1.08), (214, 1.10)], .017)))]
    nb = put("neck", Mc@rot((12, 0, 0)), P.on("chest", (0, .400, .012)), [ball("scoop", [0, 0, 0], [.140, .130, .150], SL)], mode="sub")
    tail = tier("Tail", SU, (pc[0], pc[2]+.002), (.192, .162), pc[1]+.085, jy-.02, .88, 1.13, 0, .012, 3, .2); tail["children"][-1] = hs("hem", (0, jy, 0), (0, -1, 0), SL); tail["children"] += [oval_lathe("inside", [[.158, jy-.1], [.148, jy+.02], [.10, jy+.06]], .030, SL, at=(pc[0], 0, pc[2]+.002), mode="sub"), {**lo_, "mode": "sub"}, box("vent", [pc[0], jy, -.3], [.010, .22, .4], SL, mode="sub")]
    jacket = [grp("Jacket", [*jb[:-3], *[x for x in jb[-3:] if x["name"] != "Pelvis"], *arms, {**up_, "mode": "sub"}, {**lo_, "mode": "sub"}, nb]), tail]
    jc = [x for x in jb if x["name"] in ("Chest", "Waist")]
    lap = [poly(f"lapel{sg}", [(cx+sg*x, y) for x, y in ((.052, 1.075), (.066, 1.07), (.158, 1.318), (.085, 1.345), (.070, 1.33))], 0, .5, SL) for sg in (1, -1)]+[poly(f"collar{sg}", [(cx+sg*x, y) for x, y in ((.080, 1.350), (.128, 1.338), (.140, 1.440), (.060, 1.46))], 0, .5, SL) for sg in (1, -1)]
    jacket.append(over_("Lapels", jc, lap, .010, "#5d5b70", .004, cuts=[{**up_, "mode": "sub"}, nb])); jacket += [button(FJ, sg*(29), 1.045, "#15141a", .011, .002) for sg in (1, -1)]
    pk = FJ.frame(38, 1.265, .002); jacket.append(grp("Pocket_cloth", [poly("a", [(-.026, -.012), (.026, -.012), (.022, .012), (.004, .004), (-.010, .026), (-.022, .010)], -.004, .012, BT)], at=pk[0], rotate=[pk[1][0], pk[1][1], pk[1][2]]))
    # bow tie
    bz = V(F1.F.hits([[cx, N0[1]-.012, 1]], [[0, 0, -1]])[0][0])+V(0, 0, .020); bow = put("Bow", Mc@rot((-8, 0, 0)), bz, [grp("wing", [grp("w", [box("b", [.034, 0, 0], [.072, .074, .032], BT, round=.45), hs("t", (0, .012, 0), (-.36, 1, 0), BT), hs("u", (0, -.012, 0), (-.36, -1, 0), BT)]), ball("dent", [.026, 0, .017], [.044, .010, .014], shade(BT, .7), mode="sub", blend=.005)], **m_), box("knot", [0, 0, .004], [.022, .030, .030], shade(BT, .85), round=.5)])
    # trousers with a crease, shoes
    legs = torso_part(P, SU, .010, ("Pelvis", "Waist")); lk = []
    for q in "LR":
        t, a = dressed(P, q, SU, [x*k for x in (.096, .084, .066, .062, .060)], .002, "leg", [(.40, 100, 260, .012, .03), (.52, 110, 250, .013, -.03), (.92, -80, 90, .013, .02)]); lk += a; lk += [t.band("hem"+q, .968, .028, .003, SU, round=.3), spl("crease"+q, [[*t.on(u, 0, -.003)[0], .0100] for u in np.linspace(.20, .92, 6)], SU, .008)]
    trousers = [grp("Trousers", [*legs, *lk, hs("top", (0, 1.02, 0), (0, 1, 0), SU)])]; bo, so = shoes(P, SO, "#0f0f13", "#3a3946", True)
    # cape: two sheets of falls, black outside, red inside, from the collar over the shoulders; the left edge drawn out to the raised hand
    Sk = (0, .10, .20, .32, .45, .58, .72, .86, 1); keys = lambda P_: (lambda s: V([np.interp(s, Sk, [p[i] for p in P_]) for i in range(3)]))
    sup = keys([(.640, 1.530, .120), (.520, 1.470, .010), (.385, 1.440, -.095), (.245, 1.420, -.150), (.090, 1.370, -.195), (-.090, 1.355, -.200), (-.235, 1.375, -.150), (-.315, 1.330, -.045), (-.300, 1.320, .070)])
    hem = keys([(.800, .420, .170), (.740, .360, -.080), (.610, .260, -.270), (.420, .140, -.390), (.170, .055, -.470), (-.080, .050, -.480), (-.310, .050, -.400), (-.465, .050, -.210), (-.470, .050, .060)])
    def path(s, t):
        a = rad_(52+256*s); n0 = V(NK[0]+.088*math.sin(a), NK[1]+.030-.020*math.cos(a), NK[2]+.012+.088*math.cos(a)); s0, h = sup(s), hem(s); m = s0*.52+h*.48+V(-.02*(s < .3), 0, .02)
        return V([np.interp(t, (0, .14, .28, .62, 1), v) for v in zip(n0, n0*.45+s0*.55+V(0, .012, 0), s0, m, h)])
    def nrm(s, t): e = .02; a = path(min(1, s+e), t)-path(max(0, s-e), t); b = path(s, min(1, t+e))-path(s, max(0, t-e)); n = np.cross(a, b); n = unit(n) if np.linalg.norm(n) > 1e-8 else V(0, 0, 1); return n if n@(V(.08, path(s, t)[1], .12)-path(s, t)) > 0 else -n
    n_ = 23; g = np.random.default_rng(3); ss = np.linspace(0, 1, 200); hl = np.r_[0, np.cumsum([np.linalg.norm(path(b, .9)-path(a, .9)) for a, b in zip(ss, ss[1:])])]; even = lambda u: float(np.interp(u*hl[-1], hl, ss)); print("hem", round(hl[-1], 2)); TT = (0, .14, .28, .62, 1.0); jit = g.uniform(-.14, .14, n_)/n_; amp = g.uniform(.7, 1.25, n_); outer, inner = [], []
    for i in range(n_):
        s = even(min(1, max(0, i/(n_-1)+(jit[i] if 0 < i < n_-1 else 0)))); po, pi_ = [], []
        for t in TT:
            p, n = path(s, t), nrm(s, max(.10, t)); w = (.013+.043*t**.65)*(1, .94)[i % 2]; fo = (-1)**i*.021*t*amp[i]
            po.append((*(p+n*fo), w)); pi_.append((*(p+n*(fo+.018+.006*t)), max(.010, w*.92)))
        outer.append(spl(f"fall{i}", po, CO, .020 if i else 0)); 
        if 0 < i < n_-1: inner.append(spl(f"fall{i}", pi_, CI, .024 if len(inner) else 0))
    hc_ = lambda c: [hs("hem", (0, .075, 0), (0, -1, 0), c, mode="intersect"), hs("hem_up", (.300, .165, 0), (.62, -1, 0), c, mode="intersect")]
    # stand-up collar with two points
    def shellc(g0, c, rise): return [lathe("o", [0, 0, 0], [[.088+g0, -.05], [.096+g0, .0], [.124+g0, .07], [.166+g0, .15], [.184+g0, .185]], c), lathe("i", [0, 0, 0], [[.088+g0-.013, -.06], [.096+g0-.013, .0], [.124+g0-.013, .07], [.166+g0-.013, .15], [.186+g0-.013, .195]], c, mode="sub"),
        poly("front", [(-.074, -.10), (.074, -.10), (.136, .20), (-.136, .20)], 0, 1, c, mode="sub"), grp("dip", [S("cylinder", "d", [0, .315, -.13], [.70, 1, .44], c, rotate=[0, 0, 0])], mode="sub") if 0 else ball("dip", [0, .245, -.190], [.60, .250, .50], c, mode="sub", blend=.006)]
    cb = NK+V(0, .012, .010); Mk = rot((-6, 4, 0)); col = lambda n, g0, c: put(n, Mk, cb, shellc(g0, c, 0))
    cape = [grp("Outside", [*outer, *hc_(CO)]), grp("Lining", [*inner, *hc_(CI)]), col("Collar", .012, CO), col("Collar_lining", .0, CI)]
    cape += [ball("clasp", R(p), [.036, .036, .024], "#d8b45a") for p in snap(SDF(jc), [P.on("chest", (sg*.098, .352, .070)) for sg in (1, -1)], .008)]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_shirt": [*shirt, bow, *[c for c in cf if c["name"].startswith("cuff")]], "Ceramic_suit": [*waist, *jacket, *trousers, *[c for c in cf if not c["name"].startswith("cuff")]], "Ceramic_shoes": [*bo, *so], "Ceramic_cape": cape}
    out(DE+"vampire_figure", "c02", "Painted figure of a friendly vampire who draws his cape aside with one raised hand and lays the other on his waistcoat as for a bow: pale, black hair combed back from a point in the forehead, pointed ears, two small fangs in a smile, black suit, red bow tie, black cape lined red with a high collar. Mass: a posed body, shirt, waistcoat and jacket that body a little larger each; the cape two sheets of tapering falls side by side, black and red. Cut: jacket front, collar shells open in front, level hem, combed lines, lids, mouth. Added: lapels as the jacket's own surface a little proud, folds, bow, clasps. Not mirrored: the pose is not.",
        "vampire", ["vampire", "dracula"], lay, up=-.009)
    head_at(P, DE+"vampire_figure", "c02", (0, .680, -.080), .735, -.009)


# ================================================================ mummy
def bands(n, base, levels, blend=.006):
    """Bandages: the surface of `base` a little proud, where tilted slabs pass through it. levels: (rise, colour, [(at, normal, width, reach)]); slabs of one level must not touch."""
    o = []
    for i, (rise, c, sl) in enumerate(levels):
        o.append(grp(f"{n}{i}", [grp("where", [put(f"s{j}", basis(nr, (0, 0, 1) if abs(unit(nr)[2]) < .8 else (0, 1, 0)), at, [box("slab", [0, 0, 0], [re, w, re], c)]) for j, (at, nr, w, re) in enumerate(sl)]), {**grp("skin", bigger(base, rise, c)), "mode": "intersect", "blend": blend}]))
    return o
def mummy():
    C0, C1, C2, C3, EB, IN = "#c9b48c", "#efe3c4", "#e4d4ad", "#f5ecd4", "#8a6f55", "#6b5540"
    P = Person(1.66, "m", 1.08, head_size=1.20, pelvis=dict(at=(0, .02), drop=.035, rot=(0, -10, 0)), chest=(2, 6, 3), head=(2, 6, -10), feet=dict(L=dict(at=(.115, .200), yaw=14), R=dict(at=(-.120, -.160), yaw=-18, heel=14)), knees=dict(L=(.15, 0, 1), R=(-.1, 0, 1)),
               hands=dict(L=dict(at=(.200, 1.180, .470), fwd=(.05, .62, 1), palm=(-.05, -1, .62), pose="open"), R=dict(at=(-.270, 1.345, .400), fwd=(-.10, 1, .55), palm=(.10, -.50, 1), pose="open")), elbows=dict(L=(.7, -1, -.1), R=(-.9, -1, 0)))
    P.report(); big_hands(P, 1.12, dict(L=(.7, -1, -.1), R=(-.9, -1, 0))); k = P.k; g = np.random.default_rng(7); W, pc = P.J["waist"], P.pelvis_[0]
    # head: a plain skull under the bandages, big eyes in the gap
    full, HF, z = adult_head(EB, "#3f7f86", EB, "m", nose=1.0, nose_w=1.2, wide=1.08, jaw=1.10, smile=1.0, lash=.9, look_=(0, .001)); skull = [x for x in full if x["name"] in ("cranium", "face", "jaw", "chin", "jaw_corner", "muzzle", "cheekbone")]
    head = face(full, (1.50, 1.50), False, ("Ear", "nostril", "wing", "bridge", "tip", "brow_ridge")); FS = SDF(skull); B1 = [*recol(skull, C1), ball("nose", [0, .345, z(0, .345)+.010], [.105, .130, .110], C1, blend=.045), ball("ear", [.318, .450, -.030], [.050, .190, .130], C1, blend=.03, **m_)]
    s_ = lambda y, zz, ax, az, w: ((0, y, zz), unit((az, 1, ax)), w, 2.0)
    hb = bands("Head", B1, [(.012, C2, [s_(.90, 0, .10, .22, .17), s_(.265, 0, .12, .10, .165), s_(.675, -.40, -.75, .10, .16)]),
                            (.026, C1, [((0, .27, -.46), unit((-.25, 1, .05)), .15, .80), s_(.735, 0, .16, -.10, .150), s_(.345, .1, -.10, -.20, .090), s_(.110, 0, .26, -.16, .15), s_(1.02, -.05, .20, -.50, .10)]),
                            (.040, C3, [s_(.655, .30, .50, .12, .070), s_(.205, 0, -.30, .16, .080), ((0, .46, -.46), unit((.22, 1, .12)), .15, .80)])], .010)
    cut_ = lambda c: [ball(f"eye_gap{sg}", [sg*.140, .500, .45], [.262, .185, .55], IN, mode="sub", blend=.012) for sg in (1, -1)]
    hb = [{**x, "children": [*x["children"], *cut_(C1)]} for x in hb]
    q = SDF([bb for bb in bigger(B1, .040, C3)]); zq = lambda x, y: float(q.hits([[x, y, 1.6]], [[0, 0, -1]])[0][0, 2])
    hb.append(fine("Smile", [spl("smile", [(x, .150+.055*(x/.12)**2, zq(x, .150+.055*(x/.12)**2)-.012, w) for x, w in ((-.125, .010), (-.08, .016), (0, .018), (.08, .016), (.125, .010))], IN)], 2))
    base = [*P.torso(C0, .0), *[P.arm_tube(q_, .004).shape("arm"+q_, C0, .03) for q_ in "LR"], *[P.leg_tube(q_, .006).shape("leg"+q_, C0, .03) for q_ in "LR"]]
    body = [P.headgrp("Head", head, blend=.004), *P.neck(C0, .004), *base, *P.hand("L", C2), *P.hand("R", C2), *P.foot("L", C2, toes=False), *P.foot("R", C2, toes=False)]
    # trunk: three levels of wide bands, the last a sash over one shoulder
    tb = P.torso(C1, .002); c_ = lambda y: V(W[0]*(y > 1)+pc[0]*(y <= 1), y, W[2]-.01); wrap = [*bands("Trunk", tb, [
        (.007, C2, [(c_(.835), (.10, 1, .05), .125, 1.2), (c_(1.02), (-.22, 1, .10), .095, 1.2), (c_(1.185), (.16, 1, -.06), .110, 1.2), (c_(1.335), (-.20, 1, .12), .085, 1.2)]),
        (.014, C1, [(c_(.925), (-.20, 1, -.10), .095, 1.2), (c_(.755), (.24, 1, .12), .080, 1.2), (c_(1.10), (.34, 1, .05), .088, 1.2), (c_(1.275), (.28, 1, .10), .070, 1.2), (c_(1.395), (.05, 1, .30), .050, 1.2)]),
        (.021, C3, [(V(W[0], 1.17, 0), (.95, 1, .06), .085, 1.5)])])]
    # limbs: each its own order, slabs across the limb, tilted this way and that
    def limb(n, t, us, w, tilt, seed):
        h = np.random.default_rng(seed); lv = [(.006, C2, []), (.012, C1, []), (.018, C3, [])]
        for i, u in enumerate(us):
            p = t.at(u); d = t.dir(u); x = unit(np.cross(d, V(0, .2, 1))); y = np.cross(d, x); a = h.uniform(0, 2*math.pi) if i % 3 else rad_(90*(-1)**i); m = tilt*(.55+.45*h.random()); nr = unit(d+(x*math.cos(a)+y*math.sin(a))*m)
            lv[(0, 1, 0, 2, 1)[i % 5]][2].append((p[:3], nr, w*h.uniform(.85, 1.25), 4.2*p[3]))
        return bands(n, [t.shape("limb", C1)], [x for x in lv if x[2]], .004)
    for q_ in "LR":
        wrap += limb("Arm"+q_, P.arm_tube(q_, .004), np.linspace(.13, .965, 8), .078, .50, 3 if q_ == "L" else 11); wrap += limb("Leg"+q_, P.leg_tube(q_, .006), np.linspace(.09, .965, 9), .108, .42, 21 if q_ == "L" else 5)
    # hands and feet: a band over the palm, one round the thumb root; two over the instep
    for q_ in "LR":
        wr, M, Lh, _ = P.hand_[q_]; m = -1 if q_ == "L" else 1; palm = [box("palm", [0, .285, 0], [.445*1.03, .47, .185*1.03], C1, round=.85), ball("thumb_ball", [m*.125, .22, .055], [.22, .36, .21], C1, blend=.05), ball("little_ball", [m*-.13, .20, .040], [.18, .34, .18], C1, blend=.05), spl("wrist", [(0, -.16, 0, .153), (0, .02, 0, .143), (0, .16, 0, .130)], C1, .06)]
        wrap.append(put("Hand_wrap"+q_, M, wr, bands("palm", palm, [(.020, C2, [((0, .36, 0), (.30, 1, .1), .19, 1.0)]), (.042, C1, [((0, .16, 0), (-.55, 1, 0), .17, 1.0)])], .02), size=round(Lh, 5)))
        o, MF = P.foot_[q_]; fk = [x for x in P.foot(q_, C1, toes=False)[0]["children"][0]["children"] if x["name"] != "ground"]; fk = [*fk, spl("toes", [(-.026 if q_ == "L" else .026, .028, .150, .024), (.026 if q_ == "L" else -.026, .024, .146, .021)], C1, .03)]; body.append(put("Toes"+q_, MF, o, [grp("cut", [recol(fk, C2)[-1], box("ground", [0, .5, .05], [1, 1, 1], C2, mode="intersect")])], size=round(k, 5)))
        fb = bands("foot", fk, [(.004, C1, [((0, .05, .050), (.20, .35, 1), .050, .5), ((0, .05, .165), (-.2, 0, 1), .048, .5)]), (.009, C3, [((0, .05, .112), (-.35, .10, 1), .046, .5), ((0, .07, -.01), (.1, 1, .75), .045, .5)])], .004)
        wrap.append(put("Foot_wrap"+q_, MF, o, [grp("cut", [*fb, box("ground", [0, .5, .05], [1, 1, 1], C1, mode="intersect")])], size=round(k, 5)))
    # two loose ends: one hangs from the raised wrist, one from the hip behind
    p0 = P.J["wristR"]*.86+P.J["elbowR"]*.14+V(-.004, -.030, .0); ends = [ribbon("End_wrist", [p0+V(0, .012, 0), p0+V(-.006, -.05, -.010), p0+V(-.022, -.14, .010), p0+V(-.004, -.23, .030), p0+V(-.034, -.30, .012), p0+V(-.052, -.345, .035)], .056, C3, across=(.45, 0, 1), r=.0105, blend=.010)]
    Ft = Coat(bigger(tb, .014), (pc[0], pc[2])); h0, hn = Ft.at(152, .975, -.004); h0, hn = h0[0], hn[0]; ac = unit(np.cross((0, 1, 0), hn)); q_ = lambda y, o, s=0: h0+hn*o+ac*s+V(0, y, 0)
    ends.append(ribbon("End_back", [q_(.02, -.004), q_(-.045, .016, .004), q_(-.13, .050, .030), q_(-.22, .070, .004), q_(-.31, .120, -.022), q_(-.39, .125, .012), q_(-.46, .165, .030)], .066, C3, across=ac, r=.0110, blend=.010))
    lay = {"Ceramic": [grp("Body", body)], "Ceramic_bandage": [P.headgrp("Head_wrap", hb), *wrap, *ends]}
    out(DE+"mummy_figure", "c02", "Painted figure of a friendly mummy in mid-step, arms held out in front, palms open: wide cream bandages that cross each other in every direction, big blue-green eyes peeping out of the gap, a smile that shows through the cloth, one loose end at the wrist and one behind the hip. Mass: a posed body and a plain skull. Bandages: the body's own surface in two or three levels, each a little prouder, where tilted slabs pass through it, so they lie flat and overlap. Cut: eye gap, lids, smile. Not mirrored: the pose is not.",
        "mummy", ["mummy"], lay, up=-.009, rough=.6)
    head_at(P, DE+"mummy_figure", "c02", (0, .690, -.080), .82, -.009)
def recol(sh, c): return bigger(sh, 0, c)


# ================================================================ troll (drawn 1.75 m tall, enlarged by its group)
def troll():
    SK, S2, SD, LIP, HA, HL, HM, VE, VD, VT, TR, TD, RD, WH, FL, YE = "#97a883", "#aebc97", "#7a8b69", "#87906f", "#5f7a35", "#7c9845", "#465f2b", "#8a5a38", "#5f3c25", "#c79a5e", "#6f6552", "#4c4538", "#d4463a", "#f6f0e0", "#f4f1e6", "#eebd45"
    Z = 1.24; k = 1.0; GR = V(.315, 1.130, .385); AU, AL = .345, .330
    P = Person(1.80, "m", 1.30, head_size=1.50, shrug=dict(L=(.070, -.03, .03), R=(-.070, -.05, .03)), pelvis=dict(at=(0, -.05), drop=.235, rot=(6, 0, -2)), chest=(17, 4, 4), head=(-3, 7, -7), feet=dict(L=dict(at=(.225, .050), yaw=28), R=dict(at=(-.215, -.040), yaw=-26)), knees=dict(L=(.7, 0, 1), R=(-.7, 0, 1)),
               hands=dict(R=dict(at=(-.505, .560, .200), fwd=(-.06, -1, .26), palm=(.95, 0, .15), pose="rest"), L=dict(grip=GR, along=(.10, 1, .12), r=.013, fwd=(-.45, .25, 1))))
    # head sits forward of the shoulders
    o, M = P.head_; P.head_ = (o+V(0, -.060, .075), M); big_hands(P, 1.42, dict(R=(-1, .1, -.5), L=(1, -.55, -.30)), (AU, AL))
    W, pc = P.J["waist"], P.pelvis_[0]; AR, LG = (.092, .094, .074, .088, .058), (.125, .125, .100, .098, .074)
    head, HF, z = adult_head(SK, "#c08a2e", LIP, "m", nose=1.0, nose_w=1.0, wide=1.12, jaw=1.34, chin=1.1, smile=1.5, lash=.1, look_=(0, -.001))
    head = face(head, (1.28, 1.28), False, ("Ear", "bridge", "tip", "wing", "nostril")); z0 = z(0, .40)
    head += [ball("chin_big", [0, .060, .270], [.400, .200, .240], SK, blend=.08), spl("brow", [(-.255, .570, z(.235, .57)-.020, .036), (-.130, .612, z(.13, .60)-.004, .050), (0, .592, z(0, .58)+.004, .046), (.130, .612, z(.13, .60)-.004, .050), (.255, .570, z(.235, .57)-.020, .036)], SK, .035),
             spl("nose", [(0, .555, z(0, .55)-.010, .048), (0, .460, z0+.060, .070), (.004, .372, z0+.135, .108), (.004, .322, z0+.135, .098)], SK, .030), ball("wing", [.090, .325, z0+.060], [.110, .105, .130], SK, blend=.022, **m_), ball("nostril", [.050, .268, z0+.105], [.048, .040, .070], SD, mode="sub", blend=.008, **m_), ball("wart", [.078, .418, z0+.190], [.046, .046, .040], S2, blend=.008),
             ball("cheek", [.205, .295, .225], [.200, .190, .200], SK, blend=.05, **m_)]
    head = head+grin(head, [(-.205, .190, .012), (-.120, .140, .020), (0, .124, .025), (.120, .140, .020), (.205, .192, .012)], LIP, "#4c3038", rim=.013)
    zz = z; FH = SDF([x for x in head if x.get("mode", "add") == "add" and "children" not in x]); zm = lambda x, y: float(FH.hits([[x, y, 1.6]], [[0, 0, -1]])[0][0, 2])
    head += [fine("Tusks", [lathe(f"tusk{sg}", [sg*.105, .150, zm(sg*.105, .150)+.002], [[.021, -.040], [.023, -.010], [.017, .022], [.0035, .050]], WH, rotate=[-8, 0, -sg*7]) for sg in (1, -1)], 2)]
    ear = grp("Ear", [spl("blade", [(0, 0, 0, .080), (.090, .045, -.030, .086), (.200, .105, -.060, .056), (.310, .160, -.085, .016)], SK, .02), ball("cup", [.110, .062, .062], [.240, .096, .080], SD, mode="sub", rotate=[0, 12, 27], blend=.016), ball("lobe", [.018, -.060, .010], [.090, .110, .070], SK, blend=.03)], at=[.335, .440, -.030], blend=.02, **m_); head.append(ear)
    base = P.torso(SK, 0); belly = [ball("belly", [W[0]+.004, W[1]-.055, W[2]+.105], [.540, .480, .420], SK, blend=.09), ball("back", [W[0], W[1]+.145, W[2]-.060], [.56, .50, .32], SK, blend=.08)]; body = [*base, *belly]
    skin = [P.headgrp("Head", head, blend=.004), {**P.neck(SK, .040)[0], "blend": .05}, *body, ball("navel", [W[0]+.004, W[1]-.115, W[2]+.330], [.030, .036, .070], SD, mode="sub", blend=.010), *P.hand("R", SK), *P.hand("L", SK)]
    for q in "LR": skin += [P.arm_tube(q, 0, AR).shape("arm"+q, SK, .04), P.leg_tube(q, 0, LG).shape("leg"+q, SK, .02)]
    P.k = 1.62; feet = [x for q in "LR" for x in P.foot(q, SK)]
    nails = []
    for q in "LR":
        o_, MF = P.foot_[q]; m = 1 if q == "L" else -1; nails.append(put("Nails"+q, MF, o_, [ball(f"nail{i}", [m*x, .026, zz_], [w, .014, .018], S2, blend=0) for i, (x, zz_, w) in enumerate(((-.0350, .200, .022), (-.0086, .197, .015), (.0118, .189, .014), (.0300, .178, .013), (.0450, .164, .012)))], size=1.62))
    P.k = 1.0; skin += [*feet, *nails]
    # vest of hide, open over the belly, laced with one thong, stitched along its edges
    vb = [x for x in bigger(body, .016, VE) if not x["name"].startswith(("Pelvis", "deltoid"))]; o0, Mc = P.chest_; cx = W[0]; low = W[1]-.040
    op = lambda g, c: grp("open", [put("neck", Mc, P.on("chest", (0, .400, .030)), [ball("n", [0, 0, 0], [.330+2*g, .240+2*g, .330+2*g], c)]), poly("opening", [(cx-.130-g, 1.60), (cx+.130+g, 1.60), (cx+.175+g, low-.1), (cx-.175-g, low-.1)], 0, 1, c)])
    hole = lambda g, c: [put("arm"+q, basis(P.J["elbow"+q]-P.J["shoulder"+q], (0, 0, 1)), P.J["shoulder"+q]+V((.060 if q == "L" else -.060), -.050, .0), [ball("o", [0, 0, 0], [.240+2*g, .340+2*g, .250+2*g], c)]) for q in "LR"]
    cl_ = [hs("low", (0, low, 0), (0, -1, .10), VD), jags("rag", rot((-6, 0, 0)), V(W[0], low-.004, W[2]+.02), .27, 13, .045, VD, 17)]
    vest = [grp("Vest", [*vb, {**op(0, VD), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, VD)], *cl_])]
    vest.append(grp("Edge", [*bigger(vb, .007, VT), grp("where", [op(.020, VT), *hole(.016, VT)], mode="intersect"), {**op(0, VT), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, VT)], *cl_]))
    F = Coat(vb, (W[0], W[2])); FB = SDF(vb); pin = lambda x, y, l: (lambda p, n: p[0]+n[0]*l)(*FB.hits([[x, y, 1.5]], [[0, 0, -1]])); yv = W[1]+.165
    a_, b_ = pin(cx+.172, yv, .010), pin(cx-.172, yv+.004, .010); FS = SDF([*body, *P.neck(SK, .040)]); vest += [spl("thong", [(*p, .0120) for p in (a_, *[(lambda p, n: p[0]+n[0]*.013)(*FS.hits([[cx+x, yv-.012*(1-(x/.17)**2), 1.5]], [[0, 0, -1]])) for x in (.11, .04, -.04, -.11)], b_)], VT), *[ball(f"toggle{i}", R(p), [.050, .032, .030], WH, rotate=[0, s*30, 20*s]) for i, (p, s) in enumerate(((a_, 1), (b_, -1)))]]
    vest += sewn("Patch_vest", F, 176, W[1]+.185, .150, .140, -8, VT, WH)
    # short trousers, ragged above the knee, held by a rope
    legs = [x for x in bigger([*body], .012, TR) if x["name"].startswith(("Pelvis", "Waist", "belly"))]; lk, cut = [], []
    for q in "LR":
        full = P.leg_tube(q, .020, LG); t = Tube([full.at(u) for u in (0, .15, .30, .47)], full.ref); e = t.at(1); d = t.dir(1); lk += [t.shape("leg"+q, TR, .04), *[t.ring(f"fold{q}{i}", u, .020, TR, a0, a1, lift=-.012, slant=sl, m=5, fade=True, blend=.02) for i, (u, a0, a1, sl) in enumerate(((.45, 80, 270, .08), (.72, -70, 90, -.05)))]]
        cut += [rod("bore"+q, e[:3]-d*.045, e[:3]+d*.1, e[3]-.014, TD, mode="sub"), rod("end"+q, e[:3], e[:3]+d*.16, .19, TD, mode="sub"), jags("torn"+q, basis(d, (0, 0, 1)), e[:3]+d*.004, e[3], 8, .04, TD, 10)]
    wy = pc[1]+.045; trousers = [grp("Trousers", [*legs, *lk, hs("top", (0, wy, 0), (0, 1, .30), TR), *cut])]; tw = Coat(bigger([x for x in legs], .002, TR), (pc[0], pc[2])); az = np.linspace(0, 360, 15); yr = lambda a: wy-.022-.040*math.cos(rad_(a))
    trousers += [tw.lay(f"rope{j}", [(a, yr(a)+.010*math.cos(rad_(a*7)+math.pi*j)) for a in np.linspace(0, 360, 29)], .0135, VT if j else shade(VT, .86), lift=[.006+.008*math.sin(rad_(a*7)+math.pi*j) for a in np.linspace(0, 360, 29)]) for j in (0, 1)]
    k0 = tw.at(12, yr(12), .016)[0][0]; trousers += [ball("knot", R(k0), [.060, .050, .048], VT), spl("rope_end1", [(*k0, .014), (*(k0+V(.018, -.06, .012)), .014), (*(k0+V(.012, -.15, .004)), .0155), (*(k0+V(.016, -.175, .004)), .019)], VT), spl("rope_end2", [(*k0, .014), (*(k0+V(-.030, -.045, .014)), .014), (*(k0+V(-.040, -.105, .010)), .0155), (*(k0+V(-.042, -.128, .010)), .019)], VT)]
    # tail with a mossy tuft
    t0 = pc+V(0, -.030, -.155); tail = [(*t0, .046), (*(t0+V(.050, -.110, -.100)), .036), (*(t0+V(.140, -.200, -.150)), .031), (*(t0+V(.250, -.200, -.150)), .028), (*(t0+V(.310, -.115, -.140)), .026)]; skin.append(spl("tail", tail, SK, .02)); te = V(tail[-1][:3])
    tuft = [spl(f"tail_tuft{i}", [(*(te+V(-.012, -.028, 0)), .024), (*(te+V(dx*.6, .050, dz*.7)), .036), (*(te+V(dx, .115+h, dz)), .012)], (HA, HL, HM)[i % 3], .010) for i, (dx, dz, h) in enumerate(((.035, .02, .03), (-.030, .025, .01), (.0, -.04, .04), (.055, -.025, -.01)))]
    # mossy hair: thick uneven locks with rounded cushions among them
    hc, he = V(0, .640, -.090), V(.430, .420, .480); g = np.random.default_rng(9); ha = [ball("cap", R(hc), R(2*he), HA), ball("nape", [0, .28, -.240], [.74, .70, .54], HA, blend=.06), ball("face_cut", [0, .380, .470], [.800, .900, .760], HA, mode="sub", blend=.02), box("low", [0, -.52, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.44, .42, .02], [.26, .28, .24], HA, mode="sub", blend=.02, **m_)]
    ha += tufts("lock", hc, he, unit(V(-.10, .95, -.12)), [(360*(i+g.uniform(-.2, .2))/15, (1.12, 1.25, 1.18, 1.75, 2.35, 2.5, 2.45, 2.6, 2.4, 2.55, 2.4, 1.95, 1.45, 1.05, 1.22)[i], g.uniform(1.0, 1.35), g.uniform(-.5, .5), g.uniform(.02, .13)) for i in range(15)], (HA, HL, HM), .014)
    for i, (a, e_, s) in enumerate(((78, 40, .20), (150, 48, .25), (205, 22, .24), (285, 42, .23), (165, -4, .21), (235, 55, .19), (120, 8, .20), (330, 74, .19), (215, -24, .20))):
        d = V(math.sin(rad_(a))*math.cos(rad_(e_)), math.sin(rad_(e_)), math.cos(rad_(a))*math.cos(rad_(e_))); q = hc+d/np.linalg.norm(d/he); ha.append(put(f"cushion{i}", basis(V(0, 1, .01)-d*d[1], d), q+d*.050, [ball("c", [0, 0, 0], [s, s*.84, .130], (HL, HA)[i % 2]), ball("c2", [s*.42*(-1)**i, -s*.30, -.004], [s*.62, s*.56, .105], (HL, HA)[i % 2], blend=.02)], blend=.014))
    # toadstools growing in it
    def stool(n, a, e_, s, tilt):
        d = V(math.sin(rad_(a))*math.cos(rad_(e_)), math.sin(rad_(e_)), math.cos(rad_(a))*math.cos(rad_(e_))); q = hc+d/np.linalg.norm(d/he); up_ = unit(d*.5+V(tilt, 1, 0)); dots = [(0, 0, .058), (55, 0, .046), (48, 95, .040), (58, 180, .050), (50, 262, .042)]
        dt = [(lambda v: put(f"dot{i}", basis(V(0, 1, 0)-v*v[1] if v[1] < .95 else V(0, 0, 1), v), V(0, .150, 0)+v*V(.148, .108, .148), [ball("d", [0, 0, 0], [w*1.15, w*1.15, .016], WH)]))(V(math.sin(rad_(p))*math.sin(rad_(b)), math.cos(rad_(p)), math.sin(rad_(p))*math.cos(rad_(b)))) for i, (p, b, w) in enumerate(dots)]
        return put(n, basis(up_, (0, 0, 1)), q-up_*.02, [lathe("stem", [0, 0, 0], [[.062, -.05], [.052, .03], [.043, .10], [.046, .17]], WH), lathe("skirt", [0, .105, 0], [[.070, -.010], [.074, .0], [.045, .022]], WH), grp("cap", [ball("dome", [0, .150, 0], [.300, .220, .300], RD), box("under", [0, .138-.5, 0], [1, 1, 1], shade(WH, .86), mode="sub", round=0)]), *dt], size=s)
    st = [stool("Toadstool", 48, 62, 1.35, .18), stool("Toadstool_small", 14, 48, .85, -.05)]
    brows = P.headgrp("Brows", [spl("eyebrow", [(.050, .640, z(.05, .60)+.018, .020), (.130, .672, z(.13, .61)+.024, .030), (.215, .650, z(.215, .60)+.018, .025), (.285, .600, z(.24, .58)-.010, .012)], HM, **m_)])
    # a daisy in the raised hand
    u = unit(V(.10, 1, .12)); q_ = lambda t: GR+u*t; stem = spl("stem", [(*q_(-.075), .0125), (*q_(.02), .0125), (*(q_(.13)+V(.006, 0, .006)), .0120), (*(q_(.215)+V(.0, 0, .020)), .0125)], HL); fc = q_(.225)+V(0, .004, .030); Mf = basis(unit(V(0, 1, -.35)), unit(V(-.12, .35, 1)))
    daisy = [stem, put("Daisy", Mf, fc, [grp("petals", [ball("p", [0, .052, .002], [.036, .078, .016], FL)], repeat=rad(9, 0, "z")), ball("eye", [0, 0, .006], [.050, .050, .030], YE)]), put("Leaf", basis(V(.8, .5, .2), (0, 0, 1)), q_(.10), [lens("l", (0, .045, 0), .020, .050, .016, HL)] if 0 else [ball("l", [0, .045, 0], [.040, .100, .016], HL)])]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": [P.headgrp("Hair", ha), brows, *tuft], "Ceramic_toadstool": [P.headgrp("Stools", st)], "Ceramic_vest": vest, "Ceramic_trousers": trousers, "Ceramic_flower": daisy}
    out(DE+"troll_figure", "c02", "Painted figure of a friendly troll, 2.1 m tall, stooping with arms that reach below his knees: grey-green, a big round nose with a wart, long pointed ears, two small teeth that stand up from the lower jaw, mossy hair with two toadstools, a brown hide vest open over his belly, ragged short trousers tied with rope, huge bare feet, a tufted tail and a daisy in one hand. Drawn at 1.75 m and enlarged by one group. Mass: a posed body with short legs and a belly; vest and trousers that body a little larger. Cut: vest opening and arm holes, torn hems, ear cups, mouth, nostrils. Added: vest edge as its own surface a little proud, patch, locks and moss cushions, rope of two strands. Not mirrored: the pose is not.",
        "troll", ["troll", "ogre"], lay, up=-.013, size=Z)
    head_at(P, DE+"troll_figure", "c02", (0, .690, -.080), .90, -.013, Z)


# ================================================================ elf
def leaf(n, a, b, c, vein, t=.016, Rr=.60, veins=5, curl=0):
    """A broad leaf in the x-y plane, tip up, its foot at 0: a bent sheet cut to a pointed oval, midrib and side veins on both faces."""
    zz = lambda x: math.sqrt(Rr*Rr-x*x)-Rr; k = [grp("blade", [grp("sheet", [cyl("o", [0, b, -Rr], Rr+t/2, 2*b+.1, c), cyl("i", [0, b, -Rr], Rr-t/2, 3*b, c, mode="sub"), box("front", [0, b, Rr-Rr*.6], [2, 3, 2*Rr], c, mode="intersect")]), grp("outline", [cyl("arc", [a-(a*a+b*b)/(2*a), b*.94, 0], (a*a+b*b)/(2*a), 2, c, axis="z", mirror="x")], mode="intersect")])]
    k.append(spl("midrib", [(0, -.01, 0, .0150), (0, b*.6, 0, .0135), (0, b*1.3, 0, .0115), (0, b*1.86, 0, .0100)], vein, .004))
    for i in range(veins):
        y = b*(.28+1.10*i/veins); x1 = a*(.80, .92, .90, .74, .50, .3)[i]; y1 = y+x1*.72; k += [spl(f"vein{i}", [(0, y, zz(0), .0102), (x1*.5, y+x1*.30, zz(x1*.5), .0102), (x1, y1, zz(x1), .0100)], vein, .003, **m_)]
    return grp(n, k)
def leaf_ring(n, m, a0, c, top, hem, y0, y1, a, dz=.035, th=.020, vein=None):
    """A round of pointed leaves for a hem: an oval bell cut into leaves that touch near the top. top, hem: half width across (z) and the extra half width in x is dz."""
    h = y0-y1; vein = vein or shade(c, .74); U = np.linspace(1.04, 0, 7); pr = lambda g: [[top+(hem-top)*u**.85-g, y0-h*u] for u in U]; w = (a*a+h*h)/(2*a); inn = pr(th); inn[0][1] -= .04; inn[-1][1] += .01
    return grp(n, [oval_lathe("out", pr(0), dz, c), grp("leaves", [grp("p", [cyl("arc", [a-w, 0, 0], w, .6, c, axis="z", **m_)], at=[0, y0-.03*h, .32])], rotate=[0, a0, 0], repeat=rad(m, 0), mode="intersect", blend=.005), oval_lathe("in", inn, dz, shade(c, .6), mode="sub"),
        grp("veins", [grp("v", [box("b", [0, y0-.50*h, .3], [.0022, .74*h, .6], vein), *[box(f"s{sg}", [sg*.020, y0-.55*h, .3], [.0022, .26*h, .6], vein, rotate=[0, 0, sg*24]) for sg in (1, -1)]])], rotate=[0, a0, 0], repeat=rad(m, 0), mode="seam", blend=.0042)])
def elf():
    SK, LIP, HA, HL, OR, O2, SL, SD, LG, BO, BD, GO, LE, LV, BE = "#ecc3a0", "#c4756a", "#4a332c", "#66483a", "#e08a3a", "#c96a2c", "#7d8f55", "#596a3b", "#8a7358", "#7a5236", "#553822", "#e3b954", "#6fae45", "#a5d06a", "#6b4a30"
    A, Bg = V(.120, .775, .235), V(-.060, .945, .250); u = unit(Bg-A)
    P = Person(1.47, "f", .90, head_size=1.16, pelvis=dict(at=(.010, 0), drop=.006, rot=(0, -8, -4)), chest=(-3, 4, 5), head=(1, -12, -8), feet=dict(L=dict(at=(.100, .080), yaw=24), R=dict(at=(-.070, -.030), yaw=-12)), knees=dict(L=(.25, 0, 1), R=(-.05, 0, 1)),
               hands=dict(L=dict(grip=A, along=u, r=.0135, fwd=(-.75, -.25, .55)), R=dict(grip=Bg, along=u, r=.0135, fwd=(.62, .45, .60))), elbows=dict(L=(1, -.4, -.5), R=(-.9, -.8, -.4)))
    P.report(); k = P.k; W, pc = P.J["waist"], P.pelvis_[0]
    head, HF, z = adult_head(SK, "#5a8a4a", LIP, "f", nose=.92, nose_w=.92, wide=1.0, jaw=.90, smile=1.9, lash=1.1, look_=(.004, .001)); head = face(head, (1.24, 1.24), True, ("Ear",))
    head.append(grp("Ear", [spl("blade", [(0, -.060, .010, .050), (.030, .015, .0, .066), (.110, .100, -.045, .050), (.205, .200, -.095, .030), (.285, .290, -.130, .0110)], SK), ball("cup", [.085, .060, .038], [.200, .075, .080], shade(SK, .84), mode="sub", rotate=[0, 14, 42], blend=.012)], at=[.290, .440, -.020], blend=.02, **m_))
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("L", SK), *P.hand("R", SK), *[x for x in P.torso(SK, 0, hips=False) if x["name"] == "Chest"]]
    # olive shirt sleeves, orange tunic with a leaf collar and two rounds of leaves
    body = [x for x in P.torso(OR, .012) if x["name"][:4] != "delt"]; F = Coat(body, (W[0], W[2])); arms = []; fl = [(.25, 60, 240, .012, .08), (.42, 95, 265, .013, .05), (.52, 100, 260, .014, -.05), (.74, 60, 250, .011, .06)]
    for q in "LR":
        t, a = dressed(P, q, SL, [x*k for x in (.062, .062, .054, .054, .042)], 0, "arm", fl); arms += a; arms += [t.band("cuff"+q, .955, .040, .007, BO, round=.4), t.band("cuff_line"+q, .955, .010, .011, GO, round=.5)]
    wy = W[1]-.010; nk = put("neck", P.chest_[1]@rot((16, 0, 0)), P.on("chest", (0, .398, .036)), [ball("scoop", [0, 0, 0], [.150, .130, .160], O2)], mode="sub")
    top = [grp("Bodice", [*body, *[softfold(F, f"f{i}", p, .013, OR, .12) for i, p in enumerate(([(30, wy+.03), (44, wy+.08), (60, wy+.12)], [(-28, wy+.03), (-46, wy+.07), (-62, wy+.10)], [(155, wy+.03), (172, wy+.09), (188, wy+.15)]))], nk, hs("low", (0, wy-.03, 0), (0, -1, 0), OR), stitch(F, "front", [(0, y) for y in np.linspace(wy+.03, wy+.25, 6)], .0026, shade(OR, .55))])]
    cp = [(sg*a_, y, l) for a_, y, l in ((24, 1.128, .105), (62, 1.130, .10), (104, 1.140, .10), (150, 1.145, .10)) for sg in (1, -1)]
    FC = Coat([*body, *[x for x in P.torso(OR, .012) if x["name"][:4] == "delt"]], (P.J["neck"][0], P.J["neck"][2])); coll = []
    for i, (a_, y, l) in enumerate(cp):
        y = P.J["neck"][1]-.052+(.018 if abs(a_) > 90 else -.012); (p0, p1), _ = FC.at([a_, a_], [y+.012, y-.068], [.004, .010]); d = unit(p1-p0); _, nn = FC.at(a_, y-.03); nn = unit(nn[0]-d*(nn[0]@d)); m0 = p0+d*l*.36
        coll.append(put(f"collar{i}", np.column_stack([np.cross(d, nn), d, nn]), m0, [lens("l", (0, 0, 0), .060, .037, .020, LE if i % 4 < 2 else shade(LE, .86), rotate=[0, 0, 90]), rod("rib", (0, -.045, .007), (0, .045, .007), .0045, LV, round=1)]))
    at = (pc[0], pc[2]-.004); rings = [grp("Leaf_hem", [leaf_ring("low", 9, 0, O2, .112, .212, wy+.005, wy-.330, .092), leaf_ring("mid", 9, 20, OR, .121, .216, wy+.012, wy-.250, .090), leaf_ring("top", 9, 0, tone(OR, "#ffe0a0", .28), .127, .196, wy+.018, wy-.150, .078)], at=[at[0], 0, at[1]], rotate=[0, 0, -2])]
    bl = [ov_belt(P, W, wy+.012, .040, BE)]; ba = V(pc[0], wy+.012, at[1]+.146); belt = [*bl, grp("Buckle", [ball("leaf", [0, 0, 0], [.052, .060, .022], GO), box("vein", [0, 0, .010], [.004, .044, .010], shade(GO, .7), mode="sub"), *[ball(f"l{sg}", [sg*.034, .006, -.002], [.046, .030, .018], GO, rotate=[0, 0, sg*20]) for sg in (1, -1)]], at=R(ba))]
    # leggings, soft boots with a turned-down leaf cuff and a curled toe
    legs = [P.leg_tube(q, .007).shape("leg"+q, LG, .01) for q in "LR"]; boots, soles = [], []
    for q in "LR":
        a, b = P.shoe(q, BO, BD, toe=.040, shaft=(.66, .014)); t = P.leg_tube(q, .014); e = t.at(.655); d = t.dir(.655); boots += [*a, *[t.ring(f"wr{q}{i}", u_, .0110, BO, a0, a1, lift=-.006, slant=.03, m=5, fade=True, blend=.011) for i, (u_, a0, a1) in enumerate(((.88, 60, 280), (.94, -80, 120)))]]; soles += b
        boots.append(grp("Cuff"+q, [rod("band", e[:3]-d*.012, e[:3]+d*.075, e[3]+.012, shade(BO, 1.22), round=.2), jags("points", basis(d, (0, 0, 1)), e[:3]+d*.080, e[3]+.010, 6, .05, shade(BO, .7), 10), rod("bore", e[:3]-d*.05, e[:3]+d*.004, e[3]-.002, BD, mode="sub")]))
    # hair: dark, combed from a middle parting, long at the back, two thin plaits in front of the ears
    hc, he = V(0, .640, -.080), V(.372, .400, .450); ha = [ball("cap", R(hc), R(2*he), HA), ball("nape", [0, .34, -.225], [.62, .60, .50], HA, blend=.06), ball("face_cut", [0, .370, .440], [.610, .940, .720], HA, mode="sub", blend=.02), box("low", [0, -.40, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.385, .45, .05], [.20, .20, .26], HA, mode="sub", blend=.02, **m_)]
    FH = SDF(ha[:2])
    for i, a in enumerate((30, 48, 68, 92, 118, 146)):
        pts = []; r0 = unit(V(.03, math.sin(rad_(a)), math.cos(rad_(a)))); r1 = unit(V(.90, -.15+.05*i, -.10-.16*i))
        for u_ in np.linspace(.03, 1, 7): d = unit(r0*(1-u_)+r1*u_+V(0, .16, 0)*math.sin(math.pi*u_)); q, n = FH.hits([hc+d*1.5], [-d]); pts.append((*(q[0]+n[0]*.004), .0130))
        ha.append(spl(f"comb{i}", pts, shade(HA, .62), .010, mode="sub", **m_))
    ha.append(spl("parting", [(0, *q) for q in ((.92, .29, .012), (1.02, .12, .012), (1.045, -.10, .012), (.98, -.33, .012), (.86, -.47, .012))], shade(HA, .62), .006, mode="sub"))
    for i, az in enumerate((104, 126, 150, 172, 194, 218, 242, 260)):
        b_ = 8*(-1)**i; e = 1+.08*(-1)**i; tp = (.06, -.02, -.07, -.12, -.10, -.05, .0, .08)[i]; E = lambda a, y, o=0: ((.330+o)*math.sin(rad_(a)), y, -.080+(.395+o)*math.cos(rad_(a)))
        ha.append(spl(f"lock{i}", [(*E(az, .62), .050), (*E(az+b_*.5, .42, .020), .078*e), (*E(az-b_, .18, .028), .086*e), (*E(az+b_, -.06, .030), .084*e), (*E(az-b_, -.28+tp, .040), .064), (*E(az+b_*.8, -.46+tp, .050), .016)], HL if i % 2 else HA, .010))
    hair = [P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HA, z, 1.0, .1, .010)])]
    for sg in (1, -1):
        pts = [P.on("head", (sg*x, y, zz)) for x, y, zz in ((.315, .600, .110), (.345, .400, .120), (.335, .180, .130))]; Fb = SDF([*body, *P.neck(SK)]); e_ = snap(Fb, [P.on("chest", (sg*.088, .275, .10))], .020)[0]; hair.append(plait(f"plait{sg}", [*pts, (pts[-1]*.35+e_*.65)+V(0, 0, .012), e_], .0155, 3.5, HL, per=4, tail=[(*e_, .0120), (*(e_+V(0, -.030, .006)), .0150), (*(e_+V(0, -.062, .004)), .0100)])); hair.append(ball(f"bead{sg}", R(e_), [.034, .026, .034], GO))
    # circlet: a thin gold band with leaves that rise from the middle
    zc = -.070; cir = [ov("band", [[.392, .698], [.402, .706], [.402, .728], [.392, .736]], GO, .072, at=[0, 0, zc])]; E = lambda a: (lambda s_, c_: V(.400*s_, 0, zc+.400*c_+.072*np.tanh(3*c_)))(math.sin(rad_(a)), math.cos(rad_(a)))
    for i, (a, h, w, tl) in enumerate(((0, .240, .115, 0), (21, .180, .090, 26), (-21, .180, .090, -26), (45, .150, .080, 38), (-45, .150, .080, -38), (72, .130, .070, 46), (-72, .130, .070, -46))):
        o = E(a); cir.append(grp(f"leaf{i}", [grp("t", [lens("l", (0, h*.46, 0), h*.56, w*.5, .050, GO, rotate=[0, 0, 90]), box("rib", [0, h*.42, .020], [.010, h*.7, .018], shade(GO, .72), mode="sub")], rotate=[-8, 0, -tl])], at=R(o+V(0, .705, 0)), rotate=[0, a*1.0, 0]))
    cir.append(ball("drop", R(E(0)+V(0, .700, .022)), [.052, .066, .036], "#4f9a74")); crown = [P.headgrp("Circlet", [grp("tip", [grp("d", cir, at=[0, -.715, 0])], at=[0, .715, 0], rotate=[-6, 0, 0])])]
    # the big leaf on its stem, held slantwise in both hands
    fo = Bg+u*.120; Ml = basis(u, unit(V(.10, .10, 1))); lf = [spl("stem", [(*(A-u*.115), .0170), (*(A-u*.05), .0135), (*Bg, .0132), (*fo, .0140), (*(fo+u*.05), .0150)], LV), put("Leaf", Ml, fo, [grp("bend", [leaf("leaf", .185, .285, LE, LV)], rotate=[-10, 0, 0])])]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_crown": crown, "Ceramic_tunic": [*top, *arms, *coll, *rings, *belt], "Ceramic_trousers": [*legs, *boots, *soles], "Ceramic_leaf": lf}
    out(DE+"elf_figure", "c02", "Painted figure of a slender young elf who holds a leaf as long as an arm on its stem in both hands: long pointed ears, long dark hair with a middle parting and two thin plaits, a golden circlet of leaves with a green stone, an orange tunic whose hem is three rounds of pointed leaves, a collar of green leaves, olive sleeves, soft boots with jagged cuffs. Mass: a posed body, tunic and sleeves that body a little larger. Cut: leaves of the hem out of oval bells, the big leaf out of a bent sheet, ear cups, combed lines, lids, mouth. Added: veins on both faces, collar leaves, belt with a leaf clasp. Repeats: the leaves of each round. Not mirrored: the pose is not.",
        "elf", ["elf"], lay, up=-.008)
    head_at(P, DE+"elf_figure", "c02", (0, .690, -.075), .76, -.008)
def ov_belt(P, W, y, h, c, g=.030):
    b = [x for x in P.torso(c, g) if x["name"] in ("Pelvis", "Waist")]; return grp("Belt", [*b, box("slab", [W[0], y, 0], [1, h, 1], c, mode="intersect")])


# ================================================================ dwarf
def dwarf():
    SK, LIP, HA, HL, RE, RD, TR, TD, BO, BD, IR, ID, GO, WO, GL = "#dd9f7c", "#b9695a", "#c4602a", "#de7f3c", "#a8403a", "#7a2c2c", "#5a5a6e", "#40404f", "#6b4630", "#46301f", "#8b929c", "#5f6670", "#dcb150", "#9a6c42", "#8a6a45"
    k = .92; GR = V(-.455, .690, .235); ax_ = unit(V(-.10, 1, .03)); AU, AL = .245, .225
    P = Kid(k, .345, pelvis=dict(at=(.0, 0), drop=0, rot=(0, 4, 0)), chest=(-3, -3, 1), head=(3, -5, 2), feet=dict(L=dict(at=(.150, .045), yaw=24), R=dict(at=(-.150, -.010), yaw=-24)), knees=dict(L=(.3, 0, 1), R=(-.3, 0, 1)), leg=(.250, .240), hip_y=.585, sh=.235, hip=.110, arm=(AU, AL), lh=.225,
            hands=dict(R=dict(at=(-.42, .69, .10), fwd=(0, 0, 1), palm=(1, 0, 0), pose="fist"), L=dict(at=(.355, .615, .165), fwd=(-.80, -.05, .55), palm=(-.50, -.10, -.80), pose="fist")), elbows=dict(R=(-1, -.7, -.5), L=(1, -.1, -.7)))
    from redo47 import regrip
    P.b = 1.25; regrip(P, "R", GR, ax_, .0185, (.35, .05, 1), (AU*k, AL*k), (-1, -.7, -.5)); W, pc = P.J["waist"], P.pelvis_[0]
    head, HF, z = adult_head(SK, "#4f7fa0", LIP, "m", nose=1.55, nose_w=1.75, wide=1.14, jaw=1.10, smile=2.2, lash=.1, age=.35, look_=(0, .001)); head = face(head, (1.12, 1.12)); head.append(ball("nose_ball", [0, .345, z(0, .345)+.085], [.170, .150, .150], tone(SK, "#d8705a", .30), blend=.03)); head.append(ball("cheek", [.185, .335, .235], [.180, .150, .160], tone(SK, "#d8705a", .22), blend=.05, **m_))
    AR, LG = [x*k for x in (.088, .092, .078, .080, .058)], [x*k for x in (.128, .125, .105, .100, .095)]
    skin = [P.headgrp("Head", head, blend=.004), {**P.neck(SK, .030)[0]}, *P.hand("R", SK), *P.hand("L", SK), *[P.arm_tube(q, 0, [x*k for x in (.062, .062, .058, .066, .050)]).shape("arm"+q, SK, .02) for q in "LR"]]
    # tunic: a barrel of a body, rolled sleeves, a short skirt; leather jerkin over it
    fat = [ball("barrel", [W[0], W[1]+.075, W[2]+.030], [.480, .500, .400], RE, blend=.09), ball("shoulders", [W[0], W[1]+.215, W[2]-.015], [.500, .230, .290], RE, blend=.06)]; body = [*P.torso(RE, .020), *fat]; arms, ends = [], []
    for q in "LR":
        full = P.arm_tube(q, 0, [x*k for x in (.098, .108, .098, .092, .080)]); t = Tube([full.at(u) for u in (0, .2, .4, .60)], full.ref); e = t.at(1); d = t.dir(1); arms += [t.shape("sleeve"+q, RE, .035), *[t.ring(f"fold{q}{i}", u, .017, RE, a0, a1, lift=-.010, slant=sl, m=5, fade=True, blend=.017) for i, (u, a0, a1, sl) in enumerate(((.42, 60, 250, .10), (.70, 90, 280, -.06)))]]
        ends += [rod("end"+q, e[:3], e[:3]+d*.12, e[3]*1.5, RE, mode="sub"), rod("roll"+q, e[:3]-d*.040, e[:3]+d*.004, e[3]+.011, tone(RE, "#ffffff", .10), round=.55), rod("bore"+q, e[:3]-d*.02, e[:3]+d*.06, e[3]-.010, RD, mode="sub")]
    by = W[1]-.045; sk = tier("Skirt", RE, (pc[0], pc[2]+.018), (.228, .200), by+.045, by-.165, .92, 1.16, 12, .026, 5, .30); hem = over_("Hem", sk["children"][:-1], [box("w", [pc[0], by-.148, pc[2]], [2, .030, 2], GO)], .006, GO, .004); tunic = [grp("Tunic", [*body, *arms, *ends, hs("low", (0, by-.10, 0), (0, -1, 0), RD)]), sk, hem]
    jb = [x for x in bigger(body, .012, GL) if not x["name"].startswith(("Pelvis", "deltoid"))]; NK = P.on("chest", (0, .345, .030)); cx = W[0]
    op = lambda g, c: grp("open", [put("neck", P.chest_[1], NK, [ball("n", [0, 0, 0], [.250+2*g, .20+2*g, .26+2*g], c)]), poly("opening", [(cx-.060-g, 1.3), (cx+.060+g, 1.3), (cx+.045+g, by-.1), (cx-.045-g, by-.1)], 0, 1, c)])
    hole = lambda g, c: [put("arm"+q, basis(P.J["elbow"+q]-P.J["shoulder"+q], (0, 0, 1)), P.J["shoulder"+q]+V((.050 if q == "L" else -.050), -.030, 0), [ball("o", [0, 0, 0], [.235+2*g, .32+2*g, .235+2*g], c)]) for q in "LR"]; cl_ = hs("low", (0, by-.02, 0), (0, -1, 0), GL)
    jerkin = [grp("Jerkin", [*jb, {**op(0, BD), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, BD)], cl_]), grp("Jerkin_edge", [*bigger(jb, .006, BD), grp("where", [op(.016, BD), *hole(.013, BD)], mode="intersect"), {**op(0, BD), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, BD)], cl_])]
    bs = [x for x in body if x["name"] in ("Pelvis", "Waist", "barrel")]+sk["children"][:1]; belt = over_("Belt", bs, [box("slab", [0, by, 0], [1.4, .066, 1.4], BO)], .022, BO, .006); FB = Coat(bigger(bs, .022), (W[0], W[2])); ba, br = FB.frame(0, by, .003)
    pa, _ = FB.frame(-48, by-.035, .030); pouch = grp("Pouch", [ball("bag", [0, -.015, 0], [.110, .115, .075], BO), box("flap", [0, .022, .010], [.098, .050, .066], BD, round=.5), ball("stud", [0, .004, .044], [.018, .018, .012], GO)], at=pa, rotate=[0, -48, 0])
    # trousers tucked in heavy boots with iron toecaps
    legs = [P.leg_tube(q, 0, LG).shape("leg"+q, TR, .03) for q in "LR"]+[x for x in P.torso(TR, .020, arms=False) if x["name"] == "Pelvis"]; boots, iron = [], []
    for q in "LR":
        o, M = P.foot_[q]; m = 1 if q == "L" else -1; t = P.leg_tube(q, 0, LG); S_ = 1.30
        def upper(g, c): return [ball("heel", [0, .062, -.026], [.122+2*g, .140, .134+2*g], c), spl("vamp", [(0, .105, .0, .060+g), (0, .078, .065, .058+g), (0, .056, .130, .054+g)], c, .03), ball("tread", [0, .044, .125], [.136+2*g, .092, .150+2*g], c, blend=.03), ball("waist", [0, .046, .045], [.112+2*g, .090, .170], c, blend=.03)]
        gr = lambda c, y=0: box("ground", [0, .5+y, .05], [1, 1, 1], c, mode="intersect")
        boots.append(put("Boot"+q, M, o, [grp("upper", [*upper(0, BO), gr(BO, .010)]), grp("sole", [*upper(.009, BD), box("slab", [0, .017, .05], [1, .034, 1], BD, mode="intersect")]), box("heel_block", [0, .017, -.040], [.118, .034, .090], BD, round=.2)], size=round(k*S_, 5)))
        iron.append(put("Toecap"+q, M, o, [grp("cap", [*upper(.006, IR), box("front", [0, .30, .155+.5], [1, .54, 1], IR, mode="intersect", blend=.006)])], size=round(k*S_, 5)))
        boots += [spl("shaft"+q, [(*t.at(u)[:3], t.at(u)[3]+.010) for u in (.60, .78, .95)], BO, .02), t.band("top"+q, .60, .060, .022, tone(BO, "#ffffff", .14), round=.4), t.band("strap"+q, .80, .026, .018, BD, round=.4)]; a_, _ = t.on(.80, 0, .019); iron.append(put("strap_buckle"+q, basis((0, 1, 0), t.on(.80, 0)[1]), a_, [box("o", [0, 0, 0], [.040, .040, .012], GO, round=.3), box("i", [0, 0, .004], [.020, .020, .012], BD, round=.2)]))
    # beard: a full root, three thick plaits with gold rings, moustache that curls up
    be = [ball("fill", [0, .055, .190], [.62, .46, .46], HA), ball("fill_low", [0, -.150, .290], [.52, .40, .34], HA, blend=.07), spl("whiskers", [(.352, .560, .040, .034), (.350, .420, .070, .056), (.310, .260, .130, .080), (.230, .110, .215, .095)], HA, .04, **m_)]
    for i, a in enumerate((-80, -56, -34, -12, 12, 34, 56, 80)):
        w = rad_(a); y = .375-.215*math.cos(w); d = V(math.sin(w), 0, math.cos(w)); q = HF.hits([V(0, y, 0)+d*1.4], [-d])[0][0]; e = 1+.10*(-1)**i; sx = math.sin(w); tx = (-.215, -.215, -.03, 0, 0, .03, .215, .215)[i]
        be.append(spl(f"strand{i}", [(*(q-d*.012), .044), (q[0]*1.10, y-.14, q[2]+.034, .080*e), (sx*.30, -.080-.04*math.cos(w), .270+.170*math.cos(w), .086*e), (tx*.96, -.215, .425-.030*(tx != 0), .046)], HL if i % 2 else HA, .010))
    pl, rings_ = [], []; FT = SDF([*jb, belt["children"][1]["children"][-1], *bigger(bs, .022)] if 0 else [*jb, *bigger(bs, .022)])
    for i, (x, y1, w_) in enumerate(((0, .435, .062), (.215, .560, .050), (-.215, .580, .050))):
        a_ = P.on("head", (x, -.190, .400-.02*(i > 0))); X = [a_]; b_ = V(W[0]+x*P.hs*(1.12 if i else 1), y1, 0)
        for u in (.35, .7, 1.0): p = a_*(1-u)+b_*u; h_ = FT.hits([[p[0], p[1], 1.2]], [[0, 0, -1]])[0][0]; X.append(V(p[0], p[1], h_[2]+w_*.22))
        e_ = X[-1]; pl.append(plait(f"plait{i}", [(*X[0], 1.0), (*X[1], 1.05), (*X[2], .95), (*X[3], .72)], w_, 2.6 if i == 0 else 1.7, HL if i == 0 else HA, per=5, tail=[(*(e_+V(0, .006, 0)), w_*.52), (*(e_+V(0, -.045, .008)), w_*.72), (*(e_+V(.004, -.090, .006)), w_*.50), (*(e_+V(.008, -.120, .010)), .0110)])); rings_.append(lathe(f"ring{i}", R(e_+V(0, -.004, 0)), [[w_*.62, -.018], [w_*.76, -.010], [w_*.76, .010], [w_*.62, .018]], GO))
    be += [spl("moustache", [(.012, .272, z(.012, .272)+.030, .036), (.090, .262, z(.09, .262)+.034, .054), (.190, .205, z(.18, .205)+.040, .054), (.290, .175, z(.20, .19)+.0, .042), (.365, .225, z(.20, .19)-.030, .028), (.385, .290, z(.20, .19)-.030, .012)], HL, .006, **m_)]
    ha = [ball("cap", [0, .640, -.090], [.80, .80, .90], HA), ball("nape", [0, .22, -.230], [.74, .66, .54], HA, blend=.06), ball("face_cut", [0, .400, .450], [.680, .86, .74], HA, mode="sub", blend=.02), box("top", [0, 1.24, 0], [2, 1, 2], HA, mode="sub"), ball("ear_cut", [.42, .43, .03], [.24, .26, .20], HA, mode="sub", blend=.02, **m_)]
    for i, az in enumerate((104, 126, 150, 174, 198, 222, 244, 258)):
        b_ = 8*(-1)**i; e = 1+.08*(-1)**i; E = lambda a, y, o=0: ((.352+o)*math.sin(rad_(a)), y, -.085+(.400+o)*math.cos(rad_(a))); ha.append(spl(f"lock{i}", [(*E(az, .60), .050), (*E(az+b_*.5, .40, .016), .086*e), (*E(az-b_, .18, .022), .092*e), (*E(az+b_, -.02+.03*(i % 3), .040), .070), (*E(az-b_*.6, -.14+.03*(i % 3), .070), .018)], HL if i % 2 else HA, .010))
    hair = [P.headgrp("Beard", be), *pl, P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HL, z, 2.6, -.4, .020)])]
    # helmet: a round iron bowl, rim band, two crossing ribs, rivets, a short nose guard
    H = lambda n, q: P.headgrp(n, [grp("place", [grp("down", q, at=[0, -.70, 0])], at=[0, .70, -.080], rotate=[-5, 0, 0])]); D_ = V(.420, .420, .480); hy = .700
    bowl = grp("Bowl", [ball("o", [0, hy, 0], R(2*D_), IR), ball("i", [0, hy, 0], R(2*D_-.07), ID, mode="sub"), box("low", [0, hy-.03-1, 0], [3, 2, 3], ID, mode="sub")])
    ribs = grp("Ribs", [ball("o", [0, hy, 0], R(2*D_+.052), GO), ball("i", [0, hy, 0], R(2*D_-.01), GO, mode="sub"), grp("where", [box("a", [0, hy+.5, 0], [.105, 1, 3], GO), box("b", [0, hy+.5, 0], [3, 1, .105], GO)], mode="intersect")])
    rim = ov("Rim", [[.424, hy-.045], [.444, hy-.036], [.444, hy+.052], [.424, hy+.062]], ID, .060); bore = ov("Bore", [[.385, hy-.1], [.385, hy+.02]], ID, .060, mode="sub")
    riv = []
    for i in range(16):
        a = 2*math.pi*(i+.5)/16; riv.append(ball(f"rivet{i}", R([.446*math.sin(a), hy+.008, .446*math.cos(a)+.060*np.tanh(3*math.cos(a))]), [.036, .036, .036], "#c3c9d0"))
    for i, (ax, a) in enumerate([(ax, a) for ax in (0, 1) for a in (34, 62, 118, 146)]): r_ = V(0 if ax else math.cos(rad_(a)), math.sin(rad_(a)), math.cos(rad_(a)) if ax else 0); riv.append(ball(f"rib_rivet{i}", R(V(0, hy, 0)+r_*(D_+.026)), [.034, .034, .034], "#c3c9d0"))
    knob = lathe("Knob", [0, hy+.420, 0], [[.075, -.01], [.080, .02], [.040, .035], [.044, .060], [.030, .085], [.002, .098]], GO); guard = grp("Nose_guard", [box("g", [0, .640, .515], [.080, .190, .034], ID, round=.35), ball("r", [0, .580, .534], [.030, .030, .020], "#c3c9d0")], rotate=[2, 0, 0])
    helmet = [H("Helmet", [grp("Shell", [bowl, rim, bore]), ribs, *riv, knob, guard])]
    # pickaxe: ash shaft, forged head curved like a bow, bound with an iron collar
    top_ = GR+ax_*.505; Mp = basis(ax_, V(.18, 0, 1)); pick = [spl("shaft", [(*(GR-ax_*.36), .0230), (*(GR-ax_*.20), .0195), (*GR, .0185), (*(GR+ax_*.30), .0190), (*(top_+ax_*.045), .0230)], WO), ball("butt", R(GR-ax_*.362), [.056, .040, .056], WO, blend=.01)]
    Rr = .46; arm = grp("arms", [cyl("o", [0, -Rr+.024, 0], Rr, .060, IR, axis="z"), S("cylinder", "i", [0, -Rr-.024, 0], [2*Rr*.985, .2, 2*Rr], IR, axis="z", mode="sub"), box("up", [0, .2, 0], [.560, .66, 1], IR, mode="intersect")])
    head_ = put("Pick_head", Mp, top_, [grp("arms", [spl("a", [(0, .004, 0, .034), (.105, .000, 0, .030), (.205, -.034, 0, .022), (.290, -.092, 0, .0105)], IR, **m_), box("flat", [0, 0, 0], [1, .5, .050], IR, mode="intersect", round=.1)]), box("eye", [0, -.004, 0], [.082, .092, .074], ID, round=.25), box("wedge", [0, .052, 0], [.030, .030, .022], WO, round=.2), cyl("collar", [0, -.066, 0], .029, .030, ID, round=.3), *[ball(f"r{sg}", [0, -.004, sg*.037], [.026, .026, .016], "#c3c9d0") for sg in (1, -1)]]); pick.append(head_)
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_beard": hair, "Ceramic_helmet": helmet, "Ceramic_tunic": [*tunic, *jerkin, belt, pouch, *rings_], "Ceramic_trousers": [*legs, *boots, *iron], "Ceramic_pick": pick}
    out(DE+"dwarf_figure", "c02", "Painted figure of a cheerful dwarf miner, short and as broad as a barrel, pickaxe held up in one fist, the other fist at his belt: round riveted iron helmet with crossing ribs and a nose guard, big red nose, ginger beard in three thick plaits with gold rings, red tunic with rolled sleeves under a leather jerkin, wide belt, heavy boots with iron toecaps. Mass: a posed body with short legs and a barrel for a trunk, garments that body a little larger. Cut: jerkin opening and arm holes, helmet hollow, sleeve ends, lids, mouth. Added: plaits of three strands, locks, rivets, pouch. Mirror: pick, moustache; the pose is not.",
        "dwarf", ["dwarf"], lay, up=0)
    head_at(P, DE+"dwarf_figure", "c02", (0, .690, -.080), .86, 0)


# ================================================================ mermaid
def mermaid():
    SK, LIP, HA, HL, T1, T2, T3, FI, FR, TOP, SH, S2, RO, R2, R3, WE, PE = "#d9a47e", "#b9615a", "#8a5a34", "#b98148", "#e0755a", "#ef9468", "#c85c56", "#f4bb62", "#dc9244", "#3f8f98", "#f6e3cf", "#e3b7a0", "#8f949c", "#7c828c", "#a4a9b0", "#5f9a5a", "#f7f3ea"
    P = Person(1.62, "f", .98, head_size=1.12, pelvis=dict(at=(0, -.06), drop=.375, rot=(-4, 12, -4)), chest=(3, 8, 5), head=(3, 4, -10), hands=dict(R=dict(at=(-.262, .482, .005), fwd=(-.52, -.10, .80), palm=(-.04, -1, -.12), pose="flat"), L=dict(at=(.262, .800, .215), fwd=(-.45, .10, 1), palm=(-.15, 1, .10), pose="hold")), elbows=dict(R=(-.9, .1, -.7), L=(1, -.7, -.5)))
    P.report(); k = P.k; W, pc = P.J["waist"], P.pelvis_[0]; print("pelvis", pc, "waist", W)
    head, HF, z = adult_head(SK, "#3f8a8a", LIP, "f", nose=.95, nose_w=.98, wide=1.0, jaw=.94, smile=1.7, lash=1.2, look_=(.002, .001)); head = face(head, (1.18, 1.18))
    body = P.torso(SK, 0, hips=True); hips = [x for x in body if x["name"] == "Pelvis"]; skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *body, *[P.arm_tube(q, 0).shape("arm"+q, SK, .02) for q in "LR"], *P.hand("L", SK), *P.hand("R", SK), ball("navel", R(SDF(body).hits([[W[0]+.012, W[1]-.045, 1]], [[0, 0, -1]])[0][0]), [.012, .016, .020], shade(SK, .7), mode="sub", blend=.005)]
    # tail: from the hips over the edge of the rock, down and round to the side, its end lifted
    pt = [(pc[0], pc[1]+.030, pc[2]+.000, .150), (pc[0]+.020, pc[1]-.035, pc[2]+.120, .158), (.065, .500, .195, .146), (.125, .405, .345, .124), (.135, .270, .435, .100), (.070, .155, .475, .080), (-.055, .100, .490, .062), (-.175, .130, .485, .047), (-.245, .205, .475, .038)]
    tb = Tube(pt, (0, 1, .2)); tail = [tb.shape("core", T3), *[{**x, "blend": .03} for x in bigger(hips, .010, T3)]]; us, u = [], .085
    while u < .975: us.append(u); u += .43*tb.at(u)[3]/tb.len+.004
    for i, u in enumerate(us):      # rows of overlapping scales: one tilted disc repeated round the tail, every other row half a step on
        q, d = tb.at(u), tb.dir(u); ref = unit(tb.ref-d*(tb.ref@d)); m = max(7, 2*round(math.pi*q[3]/.052/2+1)); w = 2*math.pi*q[3]/m; l = max(.040, .98*q[3]*.72); a = 180/m*(i % 2)
        tail.append(put(f"scales{i}", basis(d, ref), q[:3], [grp("turn", [grp("scale", [S("cylinder", "s", [0, 0, 0], [w*1.16, .017, l*1.35], (T1, T2, T1, T3)[i % 4] if i % 4 != 3 else tone(T1, T3, .5), round=.5, rotate=[90, 0, 0])], at=[0, l*.10, q[3]+.001], rotate=[7, 0, 0])], rotate=[0, a, 0], repeat=rad(m, 0))]))
    # waistband: a scalloped edge of small golden scales
    F0 = SDF([*[x for x in body if x["name"] == "Waist"], *tail[:2]])
    for j, (y, m, o) in enumerate(((.022, 8, 0), (-.030, 8, .5), (-.082, 7, 0))):
        for i in range(m):
            a = rad_(78+(i+o)*204/(m-.5)); d = V(math.sin(a), 0, math.cos(a)); h_, n_ = F0.hits([V(pc[0], pc[1]+y, pc[2])+d*.6], [-d]); n_ = n_[0]; M_ = basis(V(0, 1, 0)-n_*n_[1], n_)@rot((9, 0, 0)); tail.append(put(f"hip{j}{i}", M_, h_[0]-n_*.001, [S("cylinder", "s", [0, 0, 0], [.088, .017, .100], (T1, T2, T3)[(i+2*j) % 3] if (i+2*j) % 3 < 2 else tone(T1, T3, .5), round=.5, rotate=[90, 0, 0])]))
    for j in range(12):
        a = 2*math.pi*j/12; d = V(math.sin(a), 0, math.cos(a)); h_, n_ = F0.hits([V(W[0], pc[1]+.074+.012*math.cos(a), W[2])+d*.6], [-d]); n_ = n_[0]; tail.append(put(f"edge{j}", basis(V(0, 1, 0)-n_*n_[1], n_), h_[0]-n_*.002, [ball("s", [0, 0, 0], [.092, .098, .026], FI if j % 2 else tone(FI, T2, .35))]))
    # fin: two broad lobes with rays, a soft sheet each
    e, d = tb.at(.985)[:3], tb.dir(.99); nf = unit(V(.12, .10, 1)); d = unit(d-nf*(d@nf)); Mf = basis(d, nf)
    def lobe(sg):
        ed = [(-.010, .0), (.030, .10), (.095, .205), (.185, .290), (.250, .310)]; R_ = [spl("mass", [(0, -.02, 0, .034), (sg*.030, .070, 0, .056), (sg*.085, .160, .004, .072), (sg*.150, .235, .012, .060), (sg*.215, .300, .026, .026), (sg*.238, .335, .034, .0105)], FI), spl("mass2", [(0, .02, 0, .040), (sg*.030, .120, 0, .046), (sg*.052, .200, .006, .036), (sg*.085, .262, .014, .012)], FI, .02)]
        rays = [spl(f"ray{i}", [(sg*x0, y0, 0, .012), (sg*x1, y1, .004, .0105), (sg*x2, y2, .014, .0100)], FR, .004) for i, (x0, y0, x1, y1, x2, y2) in enumerate(((.004, .03, .072, .110, .188, .238), (.004, .04, .062, .145, .140, .262), (.002, .05, .042, .150, .088, .236), (.004, .02, .090, .090, .196, .200)))]
        rf = [spl(r_["name"]+s_, [(*p[:2], p[2]+o, p[3]) for p in r_["points"]], FR, .004) for r_ in rays for s_, o in (("f", .0135), ("b", -.0135))]
        return grp(f"Lobe{sg}", [grp("sheet", [*R_, grp("flat", [box("flat2", [0, .16, .006], [1, 1, .034], FI)], mode="intersect", blend=.006)]), *rf])
    fin = [put("Fin", Mf, e, [lobe(1), lobe(-1), ball("root", [0, -.005, 0], [.090, .080, .070], T2, blend=.01)])]
    # side fins at the hips
    for sg in (1, -1):
        p_, n_ = F0.hits([V(pc[0]+sg*.6, pc[1]-.015, pc[2]+.02)], [[-sg, 0, 0]]); fin.append(put(f"Hip_fin{sg}", basis(V(sg*.55, -.55, -.35), V(0, .35, 1)), p_[0]-V(sg*.02, 0, 0), [grp("s", [spl("a", [(0, 0, 0, .034), (0, .06, 0, .036), (.004, .115, 0, .012)], FI), spl("b", [(0, 0, 0, .030), (-.034, .055, 0, .028), (-.048, .092, 0, .011)], FI, .006), box("flat", [0, .05, 0], [1, 1, .026], FI, mode="intersect", blend=.006)])]))
    # top: a sea-green band that ties at the neck, two scallop shells on it
    cb = [x for x in P.torso(TOP, 0, arms=False, hips=False) if x["name"] == "Chest"]; o_, Mc = P.chest_; y0 = .196
    top = [over_("Band", cb, [put("slab", Mc, P.on("chest", (0, y0-.004, 0)), [box("back", [0, -.012, 0], [1, .058, 1], TOP), ball("cup", [.068*k, .002, .11], [.150, .148, .26], TOP, **m_)])], .0075, TOP, .006)]; FT = SDF(top[0]["children"][1]["children"])
    for sg in (1, -1):
        c0 = P.on("chest", (sg*.074, .200, .10)); f_ = unit(Mc@V(sg*.30, .05, 1)); h_, _ = FT.hits([c0+V(0, 0, .3)], [[0, 0, -1]]); up_ = unit(Mc@V(sg*-.10, 1, 0)); Ms = basis(up_-f_*(up_@f_), f_)
        ribs = [spl(f"rib{i}", [(math.sin(rad_(a))*.012, -.046, .004, .0100), (math.sin(rad_(a))*.040, -.046+math.cos(rad_(a))*.050, .016, .0125), (math.sin(rad_(a))*.068, -.046+math.cos(rad_(a))*.094, .002, .0135)], SH if i % 2 else S2, .004) for i, a in enumerate((-58, -39, -20, 0, 20, 39, 58))]
        top.append(put(f"Shell{sg}", Ms, h_[0]-f_*.012, [ball("bowl", [0, .000, 0], [.126, .112, .040], SH), *ribs, box("hinge", [0, -.050, .004], [.050, .020, .024], S2, round=.5)]))
        st = snap(SDF([*body, *P.neck(SK)]), [P.on("chest", (sg*x, y, zz)) for x, y, zz in ((.082, .262, .110), (.080, .315, .080), (.064, .372, .030), (.044, .408, -.045), (.0, .405, -.090))], .003); top.append(spl(f"strap{sg}", [(*p, .0100) for p in st], TOP))
    # hair: long loose waves, most of them falling over one shoulder; a starfish in it
    hc, he = V(0, .640, -.080), V(.376, .404, .455); ha = [ball("cap", R(hc), R(2*he), HA), ball("nape", [0, .32, -.225], [.66, .64, .52], HA, blend=.06), ball("face_cut", [0, .365, .445], [.610, .950, .720], HA, mode="sub", blend=.02), box("low", [0, -.42, 0], [2, 1, 2], HA, mode="sub", blend=.02)]
    pa_ = unit(V(-.28, .92, .26))
    ha += tufts("top", hc, he, pa_, [(a, ed, 1.05, b, up) for a, ed, b, up in ((20, .95, .5, .0), (62, 1.30, .3, .01), (95, 1.55, -.2, .01), (130, 1.65, .2, .01), (168, 1.65, -.2, .01), (205, 1.6, .2, .01), (240, 1.35, -.2, .01), (275, 1.15, .2, .01), (318, .78, -.5, .0))], (HA, HL, HA), .012)
    E = lambda a, y, o=0: V((.330+o)*math.sin(rad_(a)), y, -.080+(.390+o)*math.cos(rad_(a)))
    for i, (az, ln) in enumerate(((66, -.62), (84, -.86), (104, -1.02), (126, -1.10), (148, -1.12), (170, -1.05), (192, -1.12), (214, -1.02), (236, -.92), (258, -.74), (284, -.46))):
        b_ = 15*(-1)**i; e_ = 1+.09*(-1)**i; fr = max(0, math.cos(rad_(az)))*.30+(.10 if az < 110 else 0); n_ = 7; pts = []
        for j in range(n_):
            t_ = j/(n_-1); y = .66+(ln-.66)*t_; o = E(az+b_*math.sin(2.6*math.pi*t_+.5*i)*(.3+t_), y, .010+.035*min(1, t_*2)); 
            if t_ > .4 and fr: o = o+V(-.10*(t_-.4), 0, fr*(t_-.35))
            pts.append((*o, (.056, .092, .112, .116, .108, .080, .018)[j]*e_))
        ha.append(spl(f"wave{i}", pts, (HL, HA, tone(HA, HL, .5))[i % 3], .012))
    hair = [P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HA, z, 1.0, .2, .012)])]
    sd = unit(V(-.78, .52, .42)); sp = hc+sd*(1/np.linalg.norm(sd/he)+.055); star = P.headgrp("Starfish", [put("star", basis(V(0, 1, 0)-sd*sd[1], sd), sp, [spl(f"arm{i}", [(0, 0, 0, .044), (.075*math.sin(a), .075*math.cos(a), 0, .036), (.135*math.sin(a), .135*math.cos(a), -.010, .018)], FI, .012) for i, a in enumerate(np.linspace(0, 2*math.pi, 6)[:-1]+.3)]+[ball(f"dot{i}", [.055*math.sin(a), .055*math.cos(a), .034], .022, PE) for i, a in enumerate(np.linspace(0, 2*math.pi, 6)[:-1]+.3)])])
    # an open shell with a pearl on her palm
    wr, Mh, Lh, _ = P.hand_["L"]; pal = wr+Mh@V(0, .42, .175)*Lh; Mp = basis(unit(Mh[:, 2]*1.0+V(0, .6, 0)), V(-.2, 0, 1)); pearl = [put("Pearl_shell", Mp, pal, [grp("low", [ball("o", [0, .012, .010], [.128, .062, .118], S2), ball("i", [0, .034, .010], [.104, .056, .096], SH, mode="sub")]), grp("lid", [ball("o", [0, 0, 0], [.128, .030, .118], S2), *[box(f"g{i}", [0, .012, .05], [.005, .012, .13], shade(S2, .72), mode="sub", rotate=[0, a, 0]) for i, a in enumerate((-36, -12, 12, 36))]], at=[0, .068, -.055], rotate=[-72, 0, 0]), ball("pearl", [0, .032, .012], .044, PE)])]
    # rock: big blocks cut by slanting planes, a flat seat, weed and a small shell at the foot
    def block(n, at, sz, c, cuts_, ry=0): return grp(n, [box("b", [0, 0, 0], sz, c, round=.10), *[hs(f"p{i}", V(d_)*V(sz)*.5*f, d_, c, mode="intersect", blend=.012) for i, (d_, f) in enumerate(cuts_)]], at=R(at), rotate=[0, ry, 0])
    yS = pc[1]-.105; rock = [block("main", (.0, yS/2-.01, -.075), (.700, yS+.02, .540), RO, [((.8, .55, .5), .80), ((-.75, .4, .65), .82), ((-.6, .55, -.6), .84), ((.6, .5, -.7), .82), ((.2, .25, 1), .80), ((1, -.1, .2), .92)], 8),
        block("left", (-.300, .205, .060), (.420, .430, .420), R2, [((-.8, .5, .3), .82), ((.1, .5, .9), .84), ((-.6, .3, -.8), .76), ((.7, .7, .1), .92)], -22), block("right", (.330, .165, .015), (.340, .340, .420), R3, [((.75, .6, .3), .76), ((.3, .5, .9), .74), ((.6, .6, -.7), .78)], 18), block("back", (.080, .130, -.350), (.480, .270, .280), R2, [((.4, .7, -.8), .74), ((-.7, .6, -.4), .78), ((.9, .3, -.2), .84)], -8), block("front", (.110, .050, .300), (.420, .110, .330), R2, [((.6, .6, .6), .74), ((-.5, .7, .6), .80), ((.1, 1, .3), .90)], 12), box("floor", [0, -1, 0], [4, 2, 4], RO, mode="sub")]
    rock_g = [grp("Rock", rock)]
    fr_ = SDF([x for x in rock if x["name"] != "floor"]); weed = []
    for i, (x, z_, h, s) in enumerate(((-.420, .235, .26, 1), (-.365, .285, .19, -1), (-.470, .170, .17, -1), (.420, .190, .20, 1))): weed.append(spl(f"weed{i}", [(x, .0, z_, .020), (x+.018*s, h*.35, z_+.010, .024), (x-.014*s, h*.70, z_-.004, .021), (x+.022*s, h, z_+.004, .0105)], WE, .008))
    weed.append(box("floor", [0, -1, 0], [4, 2, 4], WE, mode="sub"))
    lay = {"Stone": rock_g, "Ceramic": [grp("Skin", skin)], "Ceramic_tail": [grp("Tail", tail), *fin], "Ceramic_hair": hair, "Ceramic_top": [*top, star, *pearl], "Ceramic_weed": [grp("Weed", weed)]}
    out(DE+"mermaid_figure", "c03", "Painted figure of a mermaid who sits on a grey rock, one hand on the stone, on the other palm an open shell with a pearl: long golden-brown waves with a starfish, a sea-green top with two scallop shells, a coral tail with large overlapping scales that bends over the edge of the rock and ends in a wide golden fin. Mass: a posed upper body on a tapering bent tail; the rock five blocks. Cut: rock by slanting planes, shell bowl, lids, mouth. Repeats: each row of scales is one tilted disc repeated round the tail, every other row half a step on. Added: fin lobes with rays on both faces, hair in waves, shell ribs, weed. Not mirrored: the pose is not.",
        "mermaid", ["mermaid"], lay, mats={"Stone": {"material": "stone", "finish": ["painted"]}})
    head_at(P, DE+"mermaid_figure", "c03", (0, .690, -.080), .80)


# ================================================================ astronaut (life size)
def astronaut():
    WH, W2, GY, G2, DK, OR, AL, A2, GD, BL, RE, GL = "#eef0f0", "#d9dcdf", "#a7adb5", "#7d848d", "#4a4f57", "#e8833a", "#c5cad0", "#969da6", "#e0a53a", "#4f86bf", "#d4574a", "#c9ced4"
    P = Person(1.80, "m", 1.0, head_size=1.0, shrug=dict(L=(.040, .012, .010), R=(.0-.040, -.010, .010)), pelvis=dict(at=(0, 0), drop=.018, rot=(0, -5, 2)), chest=(-1, 4, -2), head=(0, 6, 3), feet=dict(L=dict(at=(.175, .070), yaw=18), R=dict(at=(-.165, -.030), yaw=-16)), knees=dict(L=(.2, 0, 1), R=(-.2, 0, 1)),
               hands=dict(L=dict(at=(.455, 1.560, .170), fwd=(.10, 1, .06), palm=(-.16, -.04, 1), pose="open"), R=dict(at=(-.400, .905, .170), fwd=(.02, -1, .35), palm=(.95, 0, .10), pose="rest")), elbows=dict(L=(.8, -1, -.15), R=(-1, -.1, -.8)))
    P.report(); big_hands(P, 1.16, dict(L=(.8, -1, -.15), R=(-1, -.1, -.8))); W, pc = P.J["waist"], P.pelvis_[0]; o_, Mc = P.chest_
    AR, LG = (.098, .092, .080, .082, .072), (.128, .122, .105, .108, .100)
    def bellows(t, u0, u1, n, amp, u_end=1.0, m=5):
        """The limb as one spline whose radius swells and shrinks between u0 and u1: a soft pleated joint."""
        us = sorted({*np.round(np.linspace(0, u_end, m), 4), *np.round(np.linspace(u0, u1, 2*n+1), 4)}); us = [u for u in us if not (u0 < u < u1) or any(abs(u-q) < 1e-3 for q in np.linspace(u0, u1, 2*n+1))]
        out_ = []
        for u in us:
            q = t.at(u); j = round((u-u0)/(u1-u0)*2*n) if u0-1e-3 <= u <= u1+1e-3 else 0; out_.append((*q[:3], q[3]+(amp if j % 2 else -amp*.35 if u0-1e-3 <= u <= u1+1e-3 else 0)))
        return out_
    # suit: soft limbs with pleated joints, a rigid upper body, pleated waist and full hips
    chest = put("Upper", Mc, o_, [box("vest", [0, .195, .000], [.440, .440, .310], WH, round=.62), ball("chest", [0, .230, .050], [.420, .360, .270], WH, blend=.05), box("shoulders", [0, .320, -.010], [.500, .150, .230], WH, round=.8, blend=.05)])
    hips = put("Hips", P.pelvis_[1], pc, [ball("hips", [0, -.010, 0], [.430, .320, .330], WH), ball("seat", [.085, -.070, -.045], [.200, .230, .220], WH, blend=.04, **m_)])
    ws = [oval_lathe("waist", [[.150+(.016 if i % 2 else 0), y] for i, y in enumerate(np.linspace(pc[1]+.040, W[1]+.060, 9))], .045, WH, at=(W[0], 0, W[2]))]
    suit = [chest, hips, *[{**x, "blend": .02} for x in ws]]; tubes = {}; rings, cloth, gloves, boots, soles = [], [], [], [], []
    for q in "LR":
        ta, tl = P.arm_tube(q, 0, AR), P.leg_tube(q, 0, LG); tubes[q] = ta, tl; suit += [spl("arm"+q, bellows(ta, .36, .62, 4, .0115, .97), WH, .025), spl("leg"+q, bellows(tl, .40, .60, 4, .0135, .92), WH, .035)]
        for i, (t, u, a0, a1, w, sl) in enumerate(((ta, .22, 70, 260, .016, .06), (ta, .76, 60, 250, .013, .04), (tl, .28, 90, 270, .018, .05), (tl, .33, -80, 100, .017, -.05), (tl, .74, 60, 260, .017, .05), (tl, .82, -90, 90, .016, -.04))): suit.append(t.ring(f"fold{q}{i}", u, w, WH, a0, a1, lift=-w*.6, slant=sl, m=5, fade=True, blend=w))
        rings += [ta.band("shoulder_ring"+q, .150, .024, .012, AL, round=.4), ta.band("wrist_ring"+q, .930, .030, .011, AL, round=.4), ta.band("wrist_lock"+q, .960, .016, .016, BL if q == "L" else RE, round=.5)]
        cloth += [ta.band("arm_stripe"+q, .285, .030, .0055, OR, round=.3), tl.band("leg_stripe"+q, .355, .036, .0055, OR, round=.3)]
        # a pocket on the thigh with a flap
        s_ = 90 if tl.on(.24, 90)[1][0]*(1 if q == "L" else -1) > 0 else -90; pp, pn = tl.on(.255, s_*.62, -.002); up_ = -tl.dir(.255); cloth.append(put("Pocket"+q, basis(up_, pn), pp, [box("bag", [0, 0, .004], [.120, .150, .044], W2, round=.35), box("flap", [0, .052, .010], [.128, .052, .044], WH, round=.35), ball("snap", [0, .036, .033], [.018, .018, .010], G2)]))
    # gloves: the hand made thick, grey palms, a wide cuff
    P.b = 1.75
    for q in "LR":
        h = P.hand(q, W2, blend=.0); gloves += bigger(h, .0065, W2); wr, M, Lh, _ = P.hand_[q]; m = -1 if q == "L" else 1; gloves.append(put("Glove_pads"+q, M, wr, [ball("palm", [0, .270, .150], [.420, .340, .190], G2), rod("cuff", (0, -.10, 0), (0, .075, 0), .285, W2, round=.35), rod("strap", (0, .075, 0), (0, .115, 0), .255, G2, round=.4), box("back_pad", [0, .330, -.180], [.340, .200, .080], G2, round=.6)], size=round(Lh, 5)))
    P.b = 1.0
    for q in "LR":
        o, M = P.foot_[q]; tl = tubes[q][1]; S_ = 1.22
        def upper(g, c): return [ball("heel", [0, .068, -.028], [.136+2*g, .150, .150+2*g], c), spl("vamp", [(0, .115, .0, .066+g), (0, .085, .065, .062+g), (0, .062, .130, .056+g)], c, .03), ball("tread", [0, .048, .125], [.138+2*g, .096, .150+2*g], c, blend=.03), ball("waist", [0, .048, .045], [.120+2*g, .096, .180], c, blend=.03)]
        cut_ = lambda c, y0, y1: box("slab", [0, (y0+y1)/2, .05], [1, y1-y0, 1], c, mode="intersect")
        boots += [put("Boot"+q, M, o, [grp("upper", [*upper(0, WH), cut_(WH, .010, .5)]), grp("strap", [*upper(.006, G2), box("where", [0, .1, .078], [1, 1, .030], G2, mode="intersect", rotate=[-16, 0, 0])])], size=S_), spl("shaft"+q, [(*tl.at(u)[:3], tl.at(u)[3]+.006) for u in (.86, .90, .935)], WH, .02)]
        soles += [put("Sole"+q, M, o, [grp("sole", [*upper(.010, G2), cut_(G2, 0, .036), grp("tread", [box("t", [0, 0, 0], [.4, .018, .014], DK)], at=[0, 0, .045], repeat=lin(1, 1, 7, 0, 0, .036), mode="sub")])], size=S_)]; rings.append(tl.band("ankle_ring"+q, .865, .026, .013, AL, round=.4))
    # seams on the suit
    Fc = Coat([chest], (W[0], W[2])); suit += [stitch(Fc, "front_seam", [(0, W[1]+y) for y in (.05, .10, .16, .22, .28, .33)], .0034, GY), *[stitch(Fc, f"side_seam{a}", [(a, W[1]+y) for y in (.05, .11, .17, .24)], .0032, GY) for a in (58, -58)]]
    # neck ring and helmet
    N = P.on("chest", (0, .425, .006)); Mr = Mc@rot((8, 0, 0)); rings.append(put("Neck_ring", Mr, N, [lathe("ring", [0, 0, 0], [[.128, -.030], [.146, -.022], [.148, -.004], [.140, .002], [.148, .008], [.146, .024], [.130, .030]], AL), *[grp("locks", [box("lock", [0, .0, .150], [.032, .040, .018], BL, round=.4)], rotate=[0, 45, 0], repeat=rad(4, 0))]]))
    Mh = Mc@rot((-2, 5, 3)); C = N+Mh@V(0, .172, .012); hel = lambda n, k: put(n, Mh, C, k); D = V(.372, .390, .392)
    op = lambda g, c, **w: grp("opening", [S("cylinder", "o", [0, .012, .30], [.292+2*g, .60, .250+2*g], c, axis="z", round=0)], **w)
    shell_ = [ball("o", [0, 0, 0], R(D), WH), ball("i", [0, 0, 0], R(D-.030), W2, mode="sub"), {**op(0, W2), "mode": "sub"}, box("low", [0, -.168-.5, 0], [1, 1, 1], WH, mode="sub")]
    helmet = [hel("Helmet", [grp("Shell", shell_), grp("Collar", [lathe("c", [0, -.150, 0], [[.120, -.030], [.136, -.020], [.140, .006], [.128, .024]], W2)]), grp("Rim", [ball("o", [0, 0, 0], R(D+.024), GL), ball("i", [0, 0, 0], R(D-.020), GL, mode="sub"), op(.015, GL, mode="intersect"), {**op(-.004, GL), "mode": "sub"}]),
        grp("Hood", [ball("o", [0, 0, 0], R(D+.030), WH), ball("i", [0, 0, 0], R(D-.010), WH, mode="sub"), box("up", [0, .5+.060, 0], [1, 1, 1], WH, mode="intersect", rotate=[-24, 0, 0]), {**op(.010, W2), "mode": "sub"}, box("back", [0, 0, .5-.070], [1, 1, 1], WH, mode="intersect")])])]
    pods = hel("Pods", [grp("pod", [cyl("base", [.188, .020, -.010], .058, .040, W2, axis="x", round=.4), cyl("ring", [.206, .020, -.010], .040, .024, GY, axis="x", round=.4), grp("lamp", [box("case", [.196, .105, .040], [.050, .052, .100], W2, round=.45), cyl("lens", [.196, .105, .090], .018, .014, "#f6efcf", axis="z", round=.3), cyl("bezel", [.196, .105, .086], .022, .012, DK, axis="z", round=.3)])], **m_)])
    visor = [hel("Visor", [grp("glass", [ball("o", [0, 0, 0], R(D-.012), GD), box("front", [0, 0, .5+.020], [1, 1, 1], GD, mode="intersect"), op(.012, GD, mode="intersect")])])]
    # life-support pack
    B0 = P.on("chest", (0, .150, -.255)); pack = [put("Pack", Mc, B0, [grp("Case", [box("body", [0, .020, 0], [.500, .660, .220], WH, round=.34), box("top", [0, .330, .020], [.400, .110, .180], WH, round=.5, blend=.02), box("lid_line", [0, .020, -.090], [.400, .520, .300], GY, mode="seam", blend=.007, round=.15), box("mid_line", [0, .090, -.200], [.400, .004, .22], GY, mode="seam", blend=.006), box("vent_bed", [0, .205, -.116], [.260, .110, .030], W2, mode="sub", round=.15)]),
        grp("Vents", [box("slat", [0, 0, 0], [.250, .012, .016], GY, rotate=[24, 0, 0])], at=[0, .205, -.103], repeat=lin(1, 5, 1, 0, .021, 0)), grp("Side_tank", [cyl("tank", [.258, -.070, .0], .052, .340, W2, round=.8), *[cyl(f"band{i}", [.258, y, 0], .055, .020, AL, round=.3) for i, y in enumerate((-.160, .020))]], **m_),
        box("low_box", [0, -.140, -.118], [.240, .170, .040], W2, round=.3), *[ball(f"catch{i}", [x, -.055, -.112], [.030, .020, .018], GY) for i, x in enumerate((-.15, .15))]])]; dark = [put("Pack_parts", Mc, B0, [cyl("port", [-.060, -.140, -.140], .034, .020, DK, axis="z", round=.3), cyl("port2", [.060, -.140, -.140], .034, .020, DK, axis="z", round=.3), box("handle", [0, .392, .020], [.130, .022, .026], DK, round=.6), *[rod(f"leg{s}", (s*.055, .392, .020), (s*.055, .345, .020), .010, DK) for s in (1, -1)]])]
    # chest unit with knobs, two hoses from the pack, harness
    zc = Fc.at(0, W[1]+.170)[0][0]; Mu = Mc@rot((-3, 0, 0)); cu = zc+V(0, 0, .016); unit_ = [put("Chest_unit", Mu, cu, [box("case", [0, 0, 0], [.225, .150, .075], WH, round=.28), box("face", [0, .012, .030], [.180, .085, .030], W2, round=.2), box("slot", [0, -.052, .038], [.120, .010, .012], G2, mode="sub")])]
    dark += [put("Chest_controls", Mu, cu, [cyl("dial", [-.055, .016, .048], .024, .014, DK, axis="z", round=.3), cyl("dial_face", [-.055, .016, .054], .018, .008, "#e9f0ea", axis="z"), box("needle", [-.051, .021, .058], [.003, .020, .004], RE, rotate=[0, 0, -38]), *[cyl(f"knob{i}", [x, y, .050], .0125, .022, c_, axis="z", round=.4) for i, (x, y, c_) in enumerate(((.012, .034, RE), (.052, .034, GD), (.012, -.004, BL), (.052, -.004, G2)))]])]
    FB = SDF([*suit[:3]]); hoses = []
    for s, c_ in ((1, BL), (-1, RE)):
        a = P.on("chest", (s*.120, .075, .4)); h_, n_ = FB.hits([a], [[0, 0, -1]]); h_, n_ = h_[0], n_[0]; rings += [rod(f"port{s}", h_-n_*.010, h_+n_*.026, .030, AL, round=.3), rod(f"port_lock{s}", h_+n_*.016, h_+n_*.034, .034, c_, round=.4)]
        pts = [h_+n_*.030, h_+n_*.075+V(s*.010, -.010, 0), P.on("chest", (s*.215, .030, .170)), P.on("chest", (s*.285, .010, .020)), P.on("chest", (s*.270, .010, -.150)), P.on("chest", (s*.205, .020, -.215))]; cv = Tube([(*p, .017) for p in pts]); hoses.append(spl(f"hose{s}", [(*cv.at(u)[:3], .0165+(.0045 if i % 2 else 0)) for i, u in enumerate(np.linspace(0, 1, 53))], G2))
    straps = [over_("Harness", [chest], [put("s", Mc, o_, [box(f"strap{s}", [s*.135, .30, .0], [.044, .50, 1], G2) for s in (1, -1)])], .006, G2, .004)]; bz = Fc.at(0, W[1]+.3)[0]
    for s in (1, -1): h_, n_ = SDF([chest]).hits([P.on("chest", (s*.135, .290, .5))], [[0, 0, -1]]); rings.append(put(f"Buckle{s}", basis(V(0, 1, 0)-n_[0]*n_[0][1], n_[0]), h_[0]+n_[0]*.008, [box("o", [0, 0, 0], [.062, .044, .014], AL, round=.3), box("i", [0, 0, .006], [.040, .010, .010], G2, round=.2)]))
    lay = {"Cotton": [grp("Suit", suit), *cloth, *gloves, *[b for b in boots]], "Enamel": [*helmet, pods, *pack, *unit_], "Plastic": [*soles, *hoses, *straps, *dark], "Metal": rings, "Glass_visor": visor}; up = .0
    d = "everyday/props/people/astronaut"; mt = {"Cotton": {"material": "cotton"}, "Enamel": {"material": "enamel", "hollow": True}, "Plastic": {"material": "plastic"}, "Metal": {"material": "aluminium", "hollow": True}, "Glass_visor": {"material": "glass", "finish": ["gilded"], "hollow": True}}
    save(d, "c02", "Astronaut in a white space suit at life size, 1.9 m tall, one thick-gloved hand raised in greeting. Mass: a posed body in a suit: rigid upper part, full hips, limbs as single splines whose radius swells and shrinks at elbow and knee for the pleated soft joints. Helmet a round shell with an oval opening, rim and sun hood, behind it a curved gold visor. Cut: helmet opening, lines and vents of the pack, treads, seams. Added: metal rings at neck, shoulders, wrists and ankles, chest unit with knobs, two ribbed hoses round the sides to the pack, harness, thigh pockets, boots. Repeats: treads, vents, neck locks. Mirror: helmet lamps, tanks. No flags, lettering or signs.",
         T("astronaut", ["spaceman", "cosmonaut"], {n: mt[n] for n in lay}, setting=["space_station"]), [L(n, [grp("Figure", q)], *dict(Cotton=(.85,), Enamel=(.3,), Plastic=(.5,), Metal=(.35, .85), Glass_visor=(.08, .6))[n]) for n, q in lay.items()])
    a = C+Mh@V(0, .080, 0); f_ = Mh[:, 2]; spot(d, "c02", a, .372, [f_[0], 0, f_[2]])


FNS = dict(zombie=zombie, vampire=vampire, mummy=mummy, troll=troll, elf=elf, dwarf=dwarf, mermaid=mermaid, astronaut=astronaut)
if __name__ == "__main__":
    for n in sys.argv[1:] or FNS: FNS[n]()
