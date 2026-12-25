"""REDO 07: girl, boy, baby, baseball cap, cat, bear, wrist watch.
Usage: python tools/designs/redo07.py [name ...]   (writes the candidate; no name: all)
Children: `child_head` (head units: chin y 0, crown y 1, nose along z) with lidded eyes, `Kid` = the posed body of people.py with a child's proportions,
hair = a cap that follows the skull and big tapering locks laid on an envelope round it (`Hair`)."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, lens, skirt, ik
from he01 import rot, euler, R
import beasts as B
from he16 import fine
m_ = dict(mirror="x")


# ================================================================ children
def child_head(c, eye, lip, dark="#3b251d", baby=0, lash=1, smile=1.0, look=(0, 0), ears=True):
    """The bald head as one list of shapes in head units -> (shapes, SDF of the plain skull, z(x, y))."""
    b = baby
    m = [ball("cranium", [0, .625, -.070], [.755+.05*b, .75, .86], c), ball("face", [0, .420, .075], [.680+.05*b, .74, .660], c, blend=.08), ball("jaw", [0, .205, .095], [.540+.06*b, .360, .480], c, blend=.08),
         ball("cheek", [.158, .262-.01*b, .205], [.285+.05*b, .270+.02*b, .260], c, blend=.07, **m_), ball("chin", [0, .072+.01*b, .262], [.200, .130, .150], c, blend=.055), ball("muzzle", [0, .205, .310], [.240, .180, .150], c, blend=.06),
         ball("socket", [.158, .440, .455], [.250, .165, .150], c, mode="sub", blend=.05, **m_)]
    skull = list(m); F = SDF(skull); z = lambda x, y: float(F.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2])
    zt = z(0, .315)
    m += [spl("bridge", [(0, .470, z(0, .47)-.030, .030), (0, .395, z(0, .395)-.014, .030), (0, .335, zt+.012, .034)], c, .035), ball("tip", [0, .318, zt+.026], [.092+.008*b, .078, .080], c, blend=.022), ball("wing", [.036, .306, zt+.010], [.050, .046, .056], c, blend=.014, **m_),
          ball("nostril", [.020, .284, zt+.030], [.022, .016, .030], B.shade(c, .45), mode="sub", **m_)]
    # eye: a ball in its socket, a lid shell round it with an almond opening, a lash line on the upper edge
    ex, ey = .158, .432-.012*b; ez = z(ex, ey); A_, Bu, Bl = .083, .050, .046; D = V(.200, .170, .150)/2; zc = -.052
    zs = lambda x, y, g: zc+(D[2]+g)*math.sqrt(max(0, 1-(x/(D[0]+g))**2-(y/(D[1]+g))**2))
    up = lambda x: Bu*math.sqrt(max(0, 1-(abs(x)/A_)**2.2)); kids = [ball("lid", [0, 0, zc], R(2*(D+.011)), c, blend=.016),
        grp("opening", [grp("upper", [ball("o", [0, 0, .06], [2*A_, 2*Bu, .4], dark), box("half", [0, .5, 0], [1, 1, 1], dark, mode="intersect")]), grp("lower", [ball("o", [0, 0, .06], [2*A_, 2*Bl, .4], dark), box("half", [0, -.495, 0], [1, 1, 1], dark, mode="intersect")])], mode="sub"),
        ball("white", [0, 0, zc], R(2*D), "#f4efe6")]
    X = np.linspace(-1, 1.0, 9)*A_
    lashes = [fine("lash", [spl("line", [(x*1.03, up(x)+.001, zs(x, up(x), .012), r*(1+.45*lash*(x > -.03))) for x, r in zip(X, (.0045, .0055, .0065, .0072, .0078, .0080, .0080, .0070, .0050))]+([(A_*1.17, .016, zs(A_, 0, .011)-.014, .0050)] if lash > .5 else []), dark)], 3)]
    iris = lambda n, r, g, col, at=(0, 0), q=1.0: grp(n, [ball("shell", [0, 0, zc], R(2*(D+g)), col), S("cylinder", "disc", [at[0], at[1], 0], [2*r, .5, 2*r*q], col, axis="z", mode="intersect")])
    yaw = 15; E = lambda sg: put("eye_l" if sg > 0 else "eye_r", rot((0, sg*yaw, 0)), [sg*ex, ey, ez-.006], [*[({**k} if sg > 0 else flip(k)) for k in kids+lashes],
        *[iris(n, r, g, col, (look[0]-sg*.010+dx, look[1]+dy)) for n, r, g, col, dx, dy in (("iris_rim", .0530, .0020, B.shade(eye, .45), 0, 0), ("iris", .0455, .0032, eye, 0, 0), ("pupil", .0250, .0045, "#120c0a", 0, 0), ("light", .0115, .0062, "#ffffff", -.016, .018))]], blend=.004)
    m += [E(1), E(-1)]
    # mouth: a closed smile between soft lips
    F2 = SDF(skull); w = .092+.006*smile; u = .024*smile; y0 = .190
    y = lambda x: y0+u*(x/w)**2-.006*math.cos(math.pi*x/w)*.5; Z = lambda x, yy: float(F2.hits([[x, yy, 1.5]], [[0, 0, -1]])[0][0, 2])
    m += [spl("upper_lip", [(x, y(x)+h, Z(x, y(x)+h)-d, r) for x, h, d, r in ((0, .010, .008, .0150), (.028, .014, .008, .0160), (.060, .008, .009, .0135), (w-.004, .002, .008, .0100))], lip, .012, **m_), spl("lower_lip", [(x, y(x)-h, Z(x, y(x)-h)-d, r) for x, h, d, r in ((0, .017, .010, .0200), (.034, .015, .010, .0185), (.066, .008, .010, .0135), (w-.006, .001, .009, .0100))], lip, .012, **m_)]
    G = SDF(m[:len(skull)]+m[-2:]); m.append({**fine("mouth_line", [spl("line", [(x, y(x), float(G.hits([[x, y(x), 1.5]], [[0, 0, -1]])[0][0, 2])+.0005, .0062) for x in np.linspace(0, w+.006, 7)], B.shade(lip, .42), 0, **m_)], 3), "mode": "sub"})
    m += [ball("corner", [w+.016, y(w)+.004, Z(w+.014, y(w))+.006], [.030, .044, .030], c, mode="sub", blend=.020, **m_)]
    if ears: m.append(grp("Ear", [ball("shell", [0, 0, 0], [.080, .215, .150], c), ball("bowl", [.036, .014, .016], [.050, .125, .080], B.shade(c, .82), mode="sub", blend=.014), ball("tragus", [.018, -.010, .062], [.036, .050, .034], c, blend=.012), ball("lobe", [-.002, -.085, .022], [.050, .066, .064], c, blend=.015)], at=R([.348+.02*b, .400, -.030]), rotate=[0, -24, -8], blend=.018, **m_))
    return m, F, z
def flip(x):
    """The mirror image in x of a shape (spline, ball, box, group without turn)."""
    y = dict(x)
    if "points" in y: y["points"] = [[-p[0], *p[1:]] for p in y["points"]]
    if "at" in y: y["at"] = [-y["at"][0], *y["at"][1:]]
    if "rotate" in y: a, b, c = y["rotate"]; y["rotate"] = [a, -b, -c]
    if "children" in y: y["children"] = [flip(k) for k in y["children"]]
    return y
def child_brows(c, z, th=1.0, tilt=0, y=0):
    return fine("Brows", [spl("eyebrow", [(x, .545+y+h+q*tilt*.01, z(x, .545+y+h)+.001, r*th) for x, h, q, r in ((.075, .000, -2, .0075), (.118, .020, -1, .0120), (.175, .026, 0, .0120), (.222, .014, 1, .0085), (.252, -.004, 1, .0040))], c, 0, **m_)], 3)

class Env:
    """Envelope of hair in head units: place(azimuth 0 front 90 +x, height, off). ax, az: half axes; flare: how much it widens below the ear."""
    def __init__(s, ax=.405, az=.475, zc=-.065, yc=.60, top=.455, flare=.14): s.ax, s.az, s.zc, s.yc, s.top, s.flare = ax, az, zc, yc, top, flare
    def __call__(s, a, y, off=0):
        t = (y-s.yc)/s.top if y > s.yc else 0; f = math.sqrt(max(0, 1-t*t)) if y > s.yc else 1+s.flare*max(0, (.45-y)/.45)**2
        a = math.radians(a); return V((s.ax*f+off)*math.sin(a), y, s.zc+(s.az*f+off)*math.cos(a))

class Kid(Person):
    """People's posed body with a child's lengths: the trunk long, legs and arms short, shoulders narrow, soft belly. k = 1 would be 1.8 m."""
    def __init__(s, k, hs, pelvis=None, chest=(0, 0, 0), head=(0, 0, 0), feet=None, knees=None, hands=None, elbows=None, build=1.0, leg=(.385, .365), hip_y=.875, sh=.150, hip=.080, arm=(.262, .235), lh=.172):
        s.k, s.b, s.f, s.H = k, build, False, None; J = s.J = {}; s.note = []; pelvis = pelvis or {}; Mp = rot(pelvis.get("rot", (0, 0, 0))); px, pz = pelvis.get("at", (0, 0)); Pp = V(px, (hip_y-pelvis.get("drop", 0))*k, pz); s.pelvis_ = (Pp, Mp)
        W = J["waist"] = Pp+Mp@V(0, .11, 0)*k; Mc = rot(chest); s.chest_ = (W, Mc); N = J["neck"] = W+Mc@V(0, .345, -.018)*k; Mh = rot(head); s.hs = hs; s.head_ = (N+Mc@V(0, .030, .006)*k+Mh@V(0, .10, .10)*hs, Mh); s.foot_, s.hand_ = {}, {}
        for q, m in (("L", 1), ("R", -1)):
            J["hip"+q] = Pp+Mp@V(m*hip, -.045, 0)*k; ft = feet[q]; x, z = ft["at"]; p = ft.get("heel", 0); M = rot((0, ft.get("yaw", 0), 0))@rot((p, 0, 0)); t = V(0, 0, .125)*k; o = V(x, 0, z)+rot((0, ft.get("yaw", 0), 0))@t-M@t
            s.foot_[q] = (o, M); J["ankle"+q] = o+M@V(0, .085, 0)*k; J["knee"+q], st = ik(J["hip"+q], J["ankle"+q], leg[0]*k, leg[1]*k, (knees or {}).get(q, M[:, 2])); s.note.append(f"leg{q} {st:.2f}")
            J["shoulder"+q] = S0 = W+Mc@V(m*sh, .285, -.012)*k; h = hands[q]; F = unit(h["fwd"]); wr = V(h["at"]); far = np.linalg.norm(wr-S0); wr = S0+(wr-S0)*min(1, .985*sum(arm)*k/far)
            s.hand_[q] = (wr, basis(F, h["palm"]), lh*k, h); J["wrist"+q] = wr; J["elbow"+q], st = ik(S0, wr, arm[0]*k, arm[1]*k, (elbows or {}).get(q, (m*.4, -.4, -1))); s.note.append(f"arm{q} {st:.2f}")
        s.arm_len = sum(arm); print(" | ".join(s.note), "chin", round(s.head_[0][1], 3))
    def torso(s, c, g=0, arms=True, belly=1):
        k = s.k; q = lambda *v: [x*k for x in v]; d = lambda *v: [x*k+2*g for x in v]; o, M = s.chest_; pc, Mp = s.pelvis_
        out = [put("Chest", M, o, [ball("ribcage", q(0, .160, 0), d(.272, .38, .205), c), ball("upper_chest", q(0, .255, -.002), d(.300, .17, .168), c, blend=.03),
                                   spl("trapezius", [(0, .345*k, -.030*k, .042*k+g), (.075*k, .322*k, -.026*k, .036*k+g), (.135*k, .284*k, -.014*k, .040*k+g)], c, .02, **m_)]),
               put("Pelvis", Mp, pc, [ball("hips", q(0, -.015, 0), d(.292, .26, .225), c), ball("seat", q(.066, -.060, -.045), d(.160, .18, .160), c, blend=.025, **m_)], blend=.035),
               put("Waist", rot(euler((M+Mp)/2)), s.J["waist"], [ball("waist", q(0, .02, .010), d(.258, .34, .215*belly), c)], blend=.04)]
        if arms: out += [ball("deltoid"+m, R(s.J["shoulder"+m]+(s.J["elbow"+m]-s.J["shoulder"+m])*.10), d(.098, .115, .100), c, blend=.025) for m in "LR"]
        return out
    def neck(s, c, grow=0):
        r = .046*s.k+grow; a = s.on("chest", (0, .320, -.022)); b = s.head_[0]+s.head_[1]@V(0, .24, -.10)*s.hs; return [spl("neck", [(*a, r*1.15), (*(a+b)/2, r), (*b, r*1.05)], c, .015)]
ARM, LEG = (.044, .044, .036, .037, .0265), (.078, .070, .053, .052, .034)
def cutring(t, q, u, w, c, d=.5, **k): return t.ring(q, u, w, c, 0, 360, lift=w*(1-d), m=9, mode="sub", blend=w*.8, **k)
def ground(n, r, h, c, c2): return grp(n, [lathe("disc", [0, h/2, 0], [[r*.985, -h/2], [r, -h*.32], [r, h*.16], [r*.970, h*.38], [r*.955, h*.5]], c), cyl("line", [0, h*.30, 0], r*2, h*.9, c2, mode="seam", blend=.0035)])
def lift(h, k, n): return [grp(n, k, at=[0, h, 0])]



SK, LIP = "#eab18f", "#d98f7c"
def sleeve(P, q, c, r, u1, w=.0075, flare=1, folds=(), hem=.020):
    """Short sleeve: a tube over the arm to u1, open at its end, with a sewn hem and folds. -> (tube, solid shapes, hem and bore)."""
    full = P.arm_tube(q, 0, r); t = Tube([full.at(u) for u in np.linspace(0, u1, 4)], full.ref); e = t.at(1); d = t.dir(1); bare = P.arm_tube(q, 0, [x*P.k*P.b for x in ARM])
    out = [t.shape("sleeve"+q, c, .018)]+[t.ring(f"fold{q}{i}", u, rr, c, a0, a1, lift=-rr*.6, slant=sl, m=5, fade=True, blend=rr) for i, (u, a0, a1, rr, sl) in enumerate(folds)]
    return t, out, [rod("hem"+q, e[:3]-d*hem, e[:3]+d*.001, e[3]+.0028, c, round=.35), rod("bore"+q, e[:3]-d*.030, e[:3]+d*.06, e[3]-w, B.shade(c, .55), mode="sub")]
def girl():
    HA, HL, DR, SA, PK, YE, TE, SHO, BASE = "#74452f", "#85523a", "#5b97b5", "#dc6b62", "#ef9a96", "#f0c75a", "#6bb3b8", "#c93f3c", "#b39a7c"; k = .640; hb = .040
    P = Kid(k, .226, pelvis=dict(at=(-.008, 0), drop=.006, rot=(0, 4, -3)), chest=(-3, -3, 3), head=(-3, 8, -4), feet=dict(L=dict(at=(.066, .020), yaw=20), R=dict(at=(-.056, -.004), yaw=-10)),
            hands=dict(L=dict(at=(.245, .505, .055), fwd=(.55, -.62, .30), palm=(-.35, -.9, 0), pose="flat"), R=dict(at=(-.235, .490, .050), fwd=(-.50, -.70, .30), palm=(.35, -.9, 0), pose="flat")), elbows=dict(L=(.5, -.2, -1), R=(-.5, -.2, -1)))
    head, F, z = child_head(SK, "#4f7f86", LIP, lash=1)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK)]
    skin += [x for x in P.torso(SK, 0) if x["name"][:4] in ("Ches", "delt")]
    for q in "LR": skin += [P.arm_tube(q, 0, [x*k for x in ARM]).shape("arm"+q, SK, .02), *P.hand(q, SK), P.leg_tube(q, 0, [x*k for x in LEG]).shape("leg"+q, SK, 0)]
    shoe = []
    for q, m in (("L", 1), ("R", -1)):
        t = P.leg_tube(q, 0, [x*k for x in LEG]); o, M = P.foot_[q]
        shoe += [spl("sock"+q, [[*t.at(u)[:3], t.at(u)[3]+.0035] for u in (.80, .90, 1.0)], "#f6f1ea", 0), t.band("sock_cuff"+q, .80, .017, .0065, "#f6f1ea", round=.7), spl("sock_foot"+q, [(*(o+M@(V(p)*k)), r*k) for p, r in (((0, .085, 0), .042), ((0, .060, .060), .037), ((0, .045, .10), .032))], "#f6f1ea", .01)]
        body = lambda g, c: [ball("heel", [0, .040, -.028], [.092+2*g, .088, .100+2*g], c), spl("vamp", [(0, .040, .02, .040+g), (m*.002, .042, .075, .043+g), (m*-.002, .040, .125, .040+g), (m*-.006, .034, .155, .033+g)], c, .02), ball("tread", [m*.003, .030, .115], [.104+2*g, .066, .140+2*g], c, blend=.02)]
        cut = box("ground", [0, .508, .05], [1, 1, 1], SHO, mode="intersect")
        shoe.append(put("Shoe"+q, M, o, [grp("upper", [*body(0, SHO), ball("mouth", [0, .096, .030], [.082, .062, .155], B.shade(SHO, .6), mode="sub"), cut]),
            grp("strap", [S("cylinder", "o", [0, .052, 0], [.112, .026, .112], SHO, axis="z", round=.3), S("cylinder", "i", [0, .052, 0], [.088, .2, .088], SHO, axis="z", mode="sub"), box("low", [0, .552, 0], [1, 1, 1], SHO, mode="intersect")], at=[0, .010, .052], rotate=[-14, 0, 0]),
            ball("button", [m*.052, .072, .058], [.016, .022, .022], "#f2d27a"), grp("sole", [*body(.006, "#7c2a2a"), box("slab", [0, .007, .05], [1, .014, 1], "#7c2a2a", mode="intersect")])], size=round(k, 5)))
    # dress
    body = [x for x in P.torso(DR, .0085) if x["name"][:4] != "delt"]; W = P.J["waist"]; pc = P.pelvis_[0]; Cc = Coat(body, (W[0], W[2])); wy = W[1]+.012
    neck = lambda c, g=0: put("neck", P.chest_[1], P.on("chest", (0, .345, .030)), [ball("scoop", [0, 0, .010], [.125+2*g, .155+2*g, .20], c), box("shoulder_l", [.112*1.0, -.045, -.02], [.030-2*g, .16, .4], c, round=.9, mirror="x")][:1])
    arm_holes = [ball("armhole"+q, R(P.J["shoulder"+q]+V((1 if q == "L" else -1)*.018, -.004, 0)), [.076, .110, .130], DR, mode="sub", blend=.004) for q in "LR"]
    bod = grp("Bodice", [*body, {**neck(DR), "mode": "sub"}, *arm_holes, box("waist_cut", [W[0], wy-.5, 0], [1, 1, 1], DR, mode="sub"),
                         *[Cc.lay(f"princess{a}", [(a*.75, wy+.02), (a, wy+.07), (a*.9, wy+.13)], .0100, B.shade(DR, .7), .0082, mode="sub") for a in (30, -30, 150, 210)]])
    trim = grp("Neck_trim", [*bigger(body, .0035, "#f4ead8"), {**neck("#f4ead8", .009), "mode": "intersect"}, {**neck("#f4ead8"), "mode": "sub"}])
    a, b = .101, .083
    def tier(n, c, y0, y1, r0, r1, folds, rr, seed): return skirt(n, c, (W[0], y0, W[2]+.004, a*r0, b*r0), (W[0], y1, W[2]+.004, a*r1, b*r1), folds, rr, ease=.95, seed=seed, depth=.006, inner=.010, blend=.010, drift=3, under=B.shade(c, .5))
    tiers = [tier("Tier1", PK, wy+.010, wy-.078, .96, 1.36, 15, (.010, .0145), 3), tier("Tier2", YE, wy-.050, wy-.150, 1.17, 1.60, 17, (.010, .0155), 5), tier("Tier3", PK, wy-.125, wy-.215, 1.42, 1.84, 19, (.010, .0165), 8), tier("Ruffle", TE, wy-.195, wy-.262, 1.68, 2.06, 24, (.011, .0165), 11)]
    sash = grp("Sash", [S("cylinder", "band", [W[0], wy, W[2]+.004], [2*a*1.02, .030, 2*b*1.02], SA, round=.5), box("crease", [W[0], wy+.002, 0], [1, .002, 1], B.shade(SA, .7), mode="seam", blend=.003)])
    zb = W[2]+.004-b*1.02; bow = put("Bow", rot((8, 180, 0)), [W[0], wy, zb], [grp("loop", [spl("loop", [(.004, 0, .004, .010), (.030, .016, .014, .014), (.056, .016, .014, .015), (.060, -.004, .013, .014), (.030, -.010, .012, .012), (.004, 0, .004, .010)], SA, 0), ball("eye", [.040, .003, .024], [.034, .016, .030], B.shade(SA, .6), mode="sub", blend=.003)], **m_),
        spl("tail", [(.004, -.004, .006, .010), (.016, -.050, .016, .013), (.026, -.100, .034, .014)], SA, .004, **m_), ball("knot", [0, 0, .012], [.026, .028, .026], SA, blend=.002)])
    # hair: a bob from a side parting, ends turned out
    E = Env(ax=.420, az=.480, flare=.20); hp = .115
    cap = [ball("cap", [0, .630, -.075], [.815, .815, .930], HA), ball("nape", [0, .36, -.20], [.70, .60, .56], HA, blend=.08), ball("face_cut", [.02, .345, .44], [.66, .86, .74], HA, mode="sub", blend=.02), box("low", [0, -.38, 0], [2, 1, 2], HA, mode="sub", blend=.02)]
    lk = []; g = np.random.default_rng(4)
    for i, az in enumerate((78, 106, 134, 160, 186, 212, 238, 262, 288)):
        c = HL if i % 2 else HA; w = 1+.10*(-1)**i; tip = -.005+.03*(i % 3); rx = hp*(1-abs(i-4)*.0)
        p0 = V(hp, 1.035, .10-.30*min(1, i/4 if i < 5 else (8-i)/4)); pts = [(*p0, .050), (*E(az, .90, .0), .085), (*E(az+2, .66, .005), .102*w), (*E(az-1, .40, .0), .108*w), (*E(az+2, .20, .010), .098*w), (*E(az+5, .085+tip, .055), .066), (*E(az+7, .070+tip, .125), .020)]
        lk.append(spl(f"lock{i}", pts, c, .006))
    front = [spl("sweep1", [(hp, 1.02, .16, .050), (-.06, .985, .280, .075), (-.235, .845, .300, .080), (-.355, .640, .200, .080), (-.400, .420, .120, .076), (-.400, .230, .110, .070), (-.440, .100, .125, .050), (-.520, .070, .140, .018)], HL, .006),
             spl("sweep2", [(hp, 1.045, .06, .050), (-.12, 1.02, .160, .080), (-.310, .850, .170, .085), (-.405, .640, .090, .085), (-.430, .420, .020, .082), (-.430, .220, .010, .078), (-.480, .090, .020, .054), (-.565, .075, .025, .018)], HA, .006),
             spl("fringe", [(hp-.01, 1.00, .22, .042), (-.02, .930, .345, .058), (-.160, .800, .370, .058), (-.275, .660, .300, .050), (-.335, .540, .240, .022)], HA, .006),
             spl("side1", [(hp+.01, 1.02, .16, .046), (.225, .930, .260, .070), (.335, .740, .250, .076), (.385, .520, .160, .076), (.395, .300, .115, .072), (.425, .130, .120, .054), (.505, .080, .135, .018)], HA, .006),
             spl("side2", [(hp+.01, 1.03, .06, .046), (.290, .930, .130, .078), (.400, .700, .110, .084), (.430, .440, .040, .084), (.435, .230, .020, .078), (.485, .110, .030, .054), (.570, .095, .035, .018)], HL, .006)]
    clip = grp("clip", [spl("bar", [(-.330, .735, .345, .024), (-.385, .665, .275, .026), (-.415, .590, .215, .022)], "#f0c75a", 0), ball("bead", [-.385, .670, .305], [.06, .06, .05], "#dc6b62")])
    hair = [P.headgrp("Hair", [*cap, *lk, *front, clip]), P.headgrp("Brows", [child_brows("#5f3826", z, .9)])]
    lay = {"Ceramic": [ground("Base", .165, hb, BASE, "#8a745a"), *lift(hb, skin+shoe, "Skin")], "Ceramic_hair": lift(hb, hair, "Hair"), "Ceramic_dress": lift(hb, [bod, trim, *tiers, sash, bow], "Dress")}
    return "everyday/props/people/girl_figure", "c02", "", "girl", ["girl", "daughter", "sister", "kid", "child"], lay

def figurine(d, cand, about, what, aka, lay):
    save(d, cand, about, T("figurine", aka, {n: {"material": "ceramic", "finish": ["painted"]} for n in lay}, setting=["home"], depicts=what), [L(n, k, .25) for n, k in lay.items()])
FIG = dict(girl=girl)

def main(names):
    for n in names or [*FIG]:
        if n in FIG: figurine(*FIG[n]())
if __name__ == "__main__": main(sys.argv[1:])
