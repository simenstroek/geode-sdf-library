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
               hands=dict(L=dict(grip=G, along=(.05, 1, -.10), r=.022, fwd=(.80, .10, .60)), R=dict(at=(-.100, 1.075, .195), fwd=(1, .20, .02), palm=(.05, -.08, -1), pose="flat")), elbows=dict(L=(.2, -1, -.4), R=(-1, -.35, -.35)), shrug=dict(L=(0, .020, 0)))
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
    waist = [grp("Waistcoat", [*chest(WA, .014), *torso_part(P, WA, .014, ("Pelvis",)), poly("vee", [(cx-.085, 1.50), (cx+.085, 1.50), (cx+.002, 1.225), (cx-.002, 1.225)], 0, 1, WA, mode="sub"), box("back", [0, 1.2, -.62], [2, 2, 1.2], WA, mode="sub"), hs("low", (0, 1.00, 0), (0, -1, 0), WA), stitch(F1, "front", [(0, y) for y in np.linspace(1.02, 1.21, 5)], .0028, shade(WA, .55))])]
    waist += [button(F1, 5, y, "#c9ccd8", .0085, .002) for y in (1.06, 1.115, 1.17)]
    jb = [*torso_part(P, SU, .024, ("Chest", "Waist", "Pelvis", "deltoid"))]; FJ = Coat(jb, (W[0], W[2])); jy = pc[1]-.115; arms, cf = [], []
    front = poly("front", [(cx-.105, 1.50), (cx+.105, 1.50), (cx+.072, 1.16), (cx+.062, 1.02), (cx+.125, .80), (cx-.125, .80), (cx-.062, 1.02), (cx-.072, 1.16)], 0, 1, SL)
    up_, lo_ = poly("front_top", [(cx-.118, 1.52), (cx+.118, 1.52), (cx+.060, 1.06), (cx-.060, 1.06)], 0, 1, SL), poly("front_low", [(cx-.060, 1.07), (cx+.060, 1.07), (cx+.150, .78), (cx-.150, .78)], 0, 1, SL)
    fl = [(.24, 60, 230, .013, .10), (.42, 95, 265, .014, .05), (.50, 105, 255, .015, -.04), (.62, 60, 220, .012, .05)]
    for q in "LR":
        t, a = dressed(P, q, SU, [x*k for x in (.070, .070, .058, .052, .046)], 0, "arm", fl); arms += a; cf += [t.band("cuff"+q, .992, .030, -.003, WS, round=.3), *[(lambda p: ball(f"stud{q}{i}", R(p), .0135, "#c9ccd8"))(t.on(u, 65, .0)[0]) for i, u in enumerate((.86, .90))]]
    folds = [softfold(FJ, f"f{i}", p, w, SU, .12) for i, (p, w) in enumerate((([(60, 1.13), (82, 1.09), (108, 1.10)], .016), ([(-60, 1.13), (-82, 1.09), (-106, 1.10)], .016), ([(150, 1.11), (182, 1.08), (214, 1.10)], .017)))]
    nb = put("neck", Mc@rot((12, 0, 0)), P.on("chest", (0, .400, .012)), [ball("scoop", [0, 0, 0], [.140, .130, .150], SL)], mode="sub")
    tail = tier("Tail", SU, (pc[0], pc[2]+.002), (.192, .162), pc[1]+.070, jy-.02, .93, 1.13, 7, .012, 3, .2); tail["children"][-1] = hs("hem", (0, jy, 0), (0, -1, 0), SL); tail["children"] += [oval_lathe("inside", [[.158, jy-.1], [.148, jy+.02], [.10, jy+.06]], .030, SL, at=(pc[0], 0, pc[2]+.002), mode="sub"), {**lo_, "mode": "sub"}, box("vent", [pc[0], jy, -.3], [.010, .22, .4], SL, mode="sub")]
    jacket = [grp("Jacket", [*jb[:-3], *[x for x in jb[-3:] if x["name"] != "Pelvis"], *arms, *folds, {**up_, "mode": "sub"}, {**lo_, "mode": "sub"}, nb]), tail]
    jc = [x for x in jb if x["name"] in ("Chest", "Waist")]
    lap = [grp(f"Lapel{sg}", [poly("p", [(cx+sg*x, y) for x, y in ((.062, 1.075), (.150, 1.300), (.112, 1.325), (.118, 1.345), (.110, 1.44), (.040, 1.44))], 0, .5, SL)]) for sg in (1, -1)]
    jacket.append(over_("Lapels", jc, lap, .008, SL, .004, cuts=[{**up_, "mode": "sub"}, nb])); jacket += [button(FJ, sg*(29), 1.045, "#15141a", .011, .002) for sg in (1, -1)]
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
            p, n = path(s, t), nrm(s, max(.10, t)); w = (.013+.043*t**.65)*(1, .94)[i % 2]; fo = (-1)**i*.015*t*amp[i]
            po.append((*(p+n*fo), w)); pi_.append((*(p+n*(fo+.017+.005*t)), max(.010, w*.93)))
        outer.append(spl(f"fall{i}", po, CO, .026 if i else 0)); 
        if 0 < i < n_-1: inner.append(spl(f"fall{i}", pi_, CI, .024 if len(inner) else 0))
    hc_ = lambda c: [hs("hem", (0, .075, 0), (0, -1, 0), c, mode="intersect"), hs("hem_up", (.300, .165, 0), (.62, -1, 0), c, mode="intersect")]
    # stand-up collar with two points
    def shellc(g0, c, rise): return [lathe("o", [0, 0, 0], [[.088+g0, -.05], [.096+g0, .0], [.124+g0, .07], [.166+g0, .15], [.184+g0, .185]], c), lathe("i", [0, 0, 0], [[.088+g0-.013, -.06], [.096+g0-.013, .0], [.124+g0-.013, .07], [.166+g0-.013, .15], [.186+g0-.013, .195]], c, mode="sub"),
        poly("front", [(-.074, -.10), (.074, -.10), (.150, .20), (-.150, .20)], 0, 1, c, mode="sub"), grp("dip", [S("cylinder", "d", [0, .315, -.13], [.70, 1, .44], c, rotate=[0, 0, 0])], mode="sub") if 0 else ball("dip", [0, .245, -.190], [.60, .250, .50], c, mode="sub", blend=.006)]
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


FNS = dict(zombie=zombie, vampire=vampire, mummy=mummy)
if __name__ == "__main__":
    for n in sys.argv[1:] or FNS: FNS[n]()
