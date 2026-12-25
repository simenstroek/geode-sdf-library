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
         ball("socket", [.158, .440, .455], [.260, .185, .130], c, mode="sub", blend=.06, **m_)]
    skull = list(m); F = SDF(skull); z = lambda x, y: float(F.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2])
    zt = z(0, .315)
    m += [spl("bridge", [(0, .470, z(0, .47)-.030, .030), (0, .395, z(0, .395)-.014, .030), (0, .335, zt+.012, .034)], c, .035), ball("tip", [0, .318, zt+.026], [.092+.008*b, .078, .080], c, blend=.022), ball("wing", [.036, .306, zt+.010], [.050, .046, .056], c, blend=.014, **m_),
          ball("nostril", [.020, .284, zt+.030], [.022, .016, .030], B.shade(c, .45), mode="sub", **m_)]
    # eye: a ball in its socket, a lid shell round it with an almond opening, a lash line on the upper edge
    ex, ey = .158, .432-.012*b; ez = z(ex, ey); A_, Bu, Bl = .083, .046, .045; D = V(.200, .170, .150)/2; zc = -.052
    zs = lambda x, y, g: zc+(D[2]+g)*math.sqrt(max(0, 1-(x/(D[0]+g))**2-(y/(D[1]+g))**2))
    up = lambda x: Bu*math.sqrt(max(0, 1-(abs(x)/A_)**2.2)); kids = [ball("lid", [0, 0, zc], R(2*(D+.011)), c, blend=.016),
        grp("opening", [grp("upper", [ball("o", [0, 0, .06], [2*A_, 2*Bu, .4], dark), box("half", [0, .5, 0], [1, 1, 1], dark, mode="intersect")]), grp("lower", [ball("o", [0, 0, .06], [2*A_, 2*Bl, .4], dark), box("half", [0, -.495, 0], [1, 1, 1], dark, mode="intersect")])], mode="sub"),
        ball("white", [0, 0, zc], R(2*D), "#f4efe6")]
    X = np.linspace(-1, 1.0, 9)*A_
    lashes = [fine("lash", [spl("line", [(x*1.03, up(x)+.001, zs(x, up(x), .012), r*(1+.45*lash*(x > -.03))) for x, r in zip(X, (.0045, .0055, .0065, .0072, .0078, .0080, .0080, .0070, .0050))]+([(A_*1.13, .010, zs(A_, 0, .011)-.012, .0050)] if lash > .5 else []), dark)], 3)]
    iris = lambda n, r, g, col, at=(0, 0), q=1.0: grp(n, [ball("shell", [0, 0, zc], R(2*(D+g)), col), S("cylinder", "disc", [at[0], at[1], 0], [2*r, .5, 2*r*q], col, axis="z", mode="intersect")])
    yaw = 15; E = lambda sg: put("eye_l" if sg > 0 else "eye_r", rot((0, sg*yaw, 0)), [sg*ex, ey, ez-.006], [*[({**k} if sg > 0 else flip(k)) for k in kids+lashes],
        *[iris(n, r, g, col, (look[0]-sg*.010+dx, look[1]+dy)) for n, r, g, col, dx, dy in (("iris_rim", .0530, .0020, B.shade(eye, .45), 0, 0), ("iris", .0455, .0032, eye, 0, 0), ("pupil", .0250, .0045, "#120c0a", 0, 0), ("light", .0115, .0062, "#ffffff", -.016, .018))]], blend=.004)
    m += [E(1), E(-1)]
    # mouth: a closed smile between soft lips
    F2 = SDF(skull); w = .092+.006*smile; u = .024*smile; y0 = .190
    y = lambda x: y0+u*(x/w)**2-.006*math.cos(math.pi*x/w)*.5; Z = lambda x, yy: float(F2.hits([[x, yy, 1.5]], [[0, 0, -1]])[0][0, 2])
    m += [spl("upper_lip", [(x, y(x)+h, Z(x, y(x)+h)-d, r) for x, h, d, r in ((0, .010, .008, .0150), (.028, .014, .008, .0160), (.060, .008, .009, .0135), (w-.004, .002, .008, .0100))], lip, .012, **m_), spl("lower_lip", [(x, y(x)-h, Z(x, y(x)-h)-d, r) for x, h, d, r in ((0, .017, .010, .0200), (.034, .015, .010, .0185), (.066, .008, .010, .0135), (w-.006, .001, .009, .0100))], lip, .012, **m_)]
    G = SDF(m[:len(skull)]+m[-2:]); m.append({**fine("mouth_line", [spl("line", [(x, y(x), float(G.hits([[x, y(x), 1.5]], [[0, 0, -1]])[0][0, 2])+.0005, .0062) for x in np.linspace(0, w+.006, 7)], B.shade(lip, .42), 0, **m_)], 3), "mode": "sub"})
    m += [ball("corner", [w+.016, y(w)+.004, Z(w+.014, y(w))+.006], [.024, .038, .020], c, mode="sub", blend=.022, **m_)]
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
        W = J["waist"] = Pp+Mp@V(0, .11, 0)*k; Mc = rot(chest); s.chest_ = (W, Mc); N = J["neck"] = W+Mc@V(0, .345, -.018)*k; Mh = rot(head); s.hs = hs; s.head_ = (N+Mc@V(0, .030, .006)*k+Mh@V(0, .055, .10)*hs, Mh); s.foot_, s.hand_ = {}, {}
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
def ground(n, r, h, c, c2, z=0): return grp(n, [lathe("disc", [0, h/2, 0], [[r*.985, -h/2], [r, -h*.32], [r, h*.16], [r*.970, h*.38], [r*.955, h*.5]], c), cyl("line", [0, h*.30, 0], r*2, h*.9, c2, mode="seam", blend=.0035)], at=[0, 0, z])
def stitch(C, n, pts, w, c):
    """A fine sewn line pressed into cloth: (azimuth, y) places on a Coat."""
    P, _ = C.at([p[0] for p in pts], [p[1] for p in pts], w*.35); return {**fine(n, [spl("line", np.column_stack([P, np.full(len(P), w)]), c)], 6), "mode": "sub"}
def softfold(C, n, pts, w, c, up=.22):
    """A broad low fold: only the top of a thick rope shows, blended wide, sinking away at both ends."""
    m = len(pts); f = [math.sin(math.pi*(i+.25)/(m-.5)) for i in range(m)]; return C.lay(n, pts, [w*(.7+.3*q) for q in f], c, lift=[-w*(.7+.3*q)+w*up*2*q-w*.12 for q in f], blend=w*1.1)
def lift(h, k, n): return [grp(n, k, at=[0, h, 0])]



SK, LIP = "#eab18f", "#d98f7c"
def sleeve(P, q, c, r, u1, w=.0075, flare=1, folds=(), hem=.020):
    """Short sleeve: a tube over the arm to u1, open at its end, with a sewn hem and folds. -> (tube, solid shapes, hem and bore)."""
    full = P.arm_tube(q, 0, r); t = Tube([full.at(u) for u in np.linspace(0, u1, 4)], full.ref); e = t.at(1); d = t.dir(1); bare = P.arm_tube(q, 0, [x*P.k*P.b for x in ARM])
    out = [t.shape("sleeve"+q, c, .018)]+[t.ring(f"fold{q}{i}", u, rr, c, a0, a1, lift=-rr*.6, slant=sl, m=5, fade=True, blend=rr) for i, (u, a0, a1, rr, sl) in enumerate(folds)]
    out.append(rod("end"+q, e[:3], e[:3]+d*.12, e[3]*1.5, c, mode="sub"))
    return t, out, [rod("hem"+q, e[:3]-d*hem, e[:3]+d*.001, e[3]+.0028, c, round=.35), rod("bore"+q, e[:3]-d*.030, e[:3]+d*.06, e[3]-w, B.shade(c, .55), mode="sub")]
def tier(n, c, at, ab, y0, y1, r0, r1, folds, rr, seed, wave=.35):
    """One gathered tier of a skirt: an oval cone with soft pleats that swell to the hem; at = middle, ab = half axes at the waist, r0 r1 = widths in ab."""
    g = np.random.default_rng(seed); (a, b), m = ab, (y0+y1)/2; d = a-b; y = lambda t: y0+(y1-y0)*t; q = lambda t: r0+(r1-r0)*(t*.55+.45*t*t)
    core = grp("core", [lathe("half", [d, 0, 0], [R([b*q(t)*1.0, y(t)-m]) for t in (1.12, 1, .75, .5, .25, 0)], c, **m_)], at=R([at[0], m, at[1]])); k = [core]
    for i in range(folds):
        a0 = 360*(i+g.uniform(-.22, .22))/folds; f = g.uniform(.75, 1.2); t0 = g.uniform(.12, .3); pts = []
        for t in (t0, .45, .75, 1.08):
            w = math.radians(a0+g.uniform(-1, 1)*3*t); r = max(.0100, rr*f*(.62+.38*t)); o = -r*(1-wave*(.35+.9*t)); u = b*q(t)+o; pts.append((at[0]+(d*np.tanh(3*math.sin(w))+u*math.sin(w)), y(t), at[1]+u*math.cos(w), r))
        k.append(spl(f"pleat{i}", pts, c, rr*.75))
    return grp(n, [*k, box("hem", [at[0], y1+1, at[1]], [3, 2, 3], B.shade(c, .75), mode="intersect")])
def girl():
    HA, HL, DR, SA, PK, YE, TE, SHO, BASE = "#74452f", "#85523a", "#5b97b5", "#dc6b62", "#ef9a96", "#f0c75a", "#6bb3b8", "#c93f3c", "#b39a7c"; k = .640; hb = .040
    P = Kid(k, .226, pelvis=dict(at=(-.018, 0), drop=.006, rot=(0, 6, -5)), chest=(-3, -4, 5), head=(-3, 9, -5), feet=dict(L=dict(at=(.066, .042), yaw=30), R=dict(at=(-.056, -.010), yaw=-6)),
            hands=dict(L=dict(at=(.235, .520, .075), fwd=(.60, -.50, .35), palm=(-.35, -.9, 0), pose="flat"), R=dict(at=(-.232, .480, .025), fwd=(-.40, -.80, .25), palm=(.35, -.9, 0), pose="flat")), elbows=dict(L=(.5, -.2, -1), R=(-.5, -.2, -1)))
    head, F, z = child_head(SK, "#4f7f86", LIP, lash=1)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK)]
    skin += [x for x in P.torso(SK, 0) if x["name"][:4] in ("Ches", "delt")]
    for q in "LR": skin += [P.arm_tube(q, 0, [x*k for x in ARM]).shape("arm"+q, SK, .02), *P.hand(q, SK), P.leg_tube(q, 0, [x*k for x in LEG]).shape("leg"+q, SK, 0)]
    shoe = []
    for q, m in (("L", 1), ("R", -1)):
        t = P.leg_tube(q, 0, [x*k for x in LEG]); o, M = P.foot_[q]
        shoe += [spl("sock"+q, [[*t.at(u)[:3], t.at(u)[3]+.0035] for u in (.86, .93, 1.0)], "#f6f1ea", 0), t.band("sock_cuff"+q, .865, .017, .0065, "#f6f1ea", round=.7), spl("sock_foot"+q, [(*(o+M@(V(p)*k)), r*k) for p, r in (((0, .085, 0), .042), ((0, .060, .060), .037), ((0, .045, .10), .032))], "#f6f1ea", .01)]
        body = lambda g, c: [ball("heel", [0, .040, -.028], [.092+2*g, .088, .100+2*g], c), spl("vamp", [(0, .040, .02, .040+g), (m*.002, .042, .075, .043+g), (m*-.002, .040, .125, .040+g), (m*-.006, .034, .155, .033+g)], c, .02), ball("tread", [m*.003, .030, .115], [.104+2*g, .066, .140+2*g], c, blend=.02)]
        cut = box("ground", [0, .508, .05], [1, 1, 1], SHO, mode="intersect")
        shoe.append(put("Shoe"+q, M, o, [grp("upper", [*body(0, SHO), ball("mouth", [0, .096, .030], [.082, .062, .155], B.shade(SHO, .6), mode="sub"), cut]),
            grp("strap", [S("cylinder", "o", [0, .052, 0], [.112, .026, .112], SHO, axis="z", round=.3), S("cylinder", "i", [0, .052, 0], [.088, .2, .088], SHO, axis="z", mode="sub"), box("low", [0, .552, 0], [1, 1, 1], SHO, mode="intersect")], at=[0, .010, .052], rotate=[-14, 0, 0]),
            ball("button", [m*.052, .072, .058], [.016, .022, .022], "#f2d27a"), grp("sole", [*body(.006, "#7c2a2a"), box("slab", [0, .007, .05], [1, .014, 1], "#7c2a2a", mode="intersect")])], size=round(k, 5)))
    # dress
    body = [x for x in P.torso(DR, .0060) if x["name"][:4] != "delt"]; W = P.J["waist"]; pc = P.pelvis_[0]; Cc = Coat(body, (W[0], W[2])); wy = W[1]+.012
    neck = lambda c, g=0: put("neck", P.chest_[1], P.on("chest", (0, .352, .020)), [ball("scoop", [0, 0, 0], [.118+2*g, .112+2*g, .17+2*g], c), box("shoulder_l", [.112*1.0, -.045, -.02], [.030-2*g, .16, .4], c, round=.9, mirror="x")][:1])
    arm_holes = [ball("armhole"+q, R(P.J["shoulder"+q]+V((1 if q == "L" else -1)*.018, -.004, 0)), [.076, .110, .130], DR, mode="sub", blend=.004) for q in "LR"]
    bod = grp("Bodice", [*body, {**neck(DR), "mode": "sub"}, *arm_holes, box("waist_cut", [W[0], wy-.5, 0], [1, 1, 1], DR, mode="sub"),
                         *[stitch(Cc, f"princess{a}", [(a*.72, wy+.016), (a*.9, wy+.05), (a*1.1, wy+.09), (a*1.5, wy+.125)], .0024, B.shade(DR, .6)) for a in (30, -30)], stitch(Cc, "zip", [(180, wy+y) for y in (.016, .06, .11, .16)], .0024, B.shade(DR, .6))])
    trim = grp("Neck_trim", [*bigger(body, .0030, "#f4ead8"), {**neck("#f4ead8", .009), "mode": "intersect"}, {**neck("#f4ead8"), "mode": "sub"}])
    a, b = .101, .083; at = (W[0], W[2]+.004)
    tiers = [tier("Tier1", PK, at, (a, b), wy+.006, wy-.080, .90, 1.30, 15, .0150, 3), tier("Tier2", YE, at, (a, b), wy-.050, wy-.150, 1.00, 1.55, 17, .0165, 5), tier("Tier3", "#e98387", at, (a, b), wy-.125, wy-.215, 1.26, 1.80, 19, .0175, 8),
             grp("Ruffle", [tier("ruffle", TE, at, (a, b), wy-.195, wy-.262, 1.50, 2.00, 25, .0165, 11, .6), S("cylinder", "open", [at[0], wy-.262, at[1]], [2*a*1.45, .040, 2*b*1.42], B.shade(TE, .45), mode="sub")])]
    sash = grp("Sash", [S("cylinder", "band", [W[0], wy, W[2]+.004], [2*a*1.06, .032, 2*b*1.06], SA, round=.5), box("crease", [W[0], wy+.002, 0], [1, .002, 1], B.shade(SA, .7), mode="seam", blend=.003)])
    zb = W[2]+.002-b*1.06; bow = put("Bow", rot((8, 180, 0)), [W[0], wy, zb], [grp("loop", [spl("loop", [(.004, 0, .004, .010), (.030, .016, .014, .014), (.056, .016, .014, .015), (.060, -.004, .013, .014), (.030, -.010, .012, .012), (.004, 0, .004, .010)], SA, 0), ball("eye", [.040, .003, .024], [.034, .016, .030], B.shade(SA, .6), mode="sub", blend=.003)], **m_),
        spl("tail", [(.004, -.004, .006, .010), (.016, -.050, .016, .013), (.026, -.100, .034, .014)], SA, .004, **m_), ball("knot", [0, 0, .012], [.026, .028, .026], SA, blend=.002)])
    # hair: a bob from a side parting, ends turned out
    E = Env(ax=.420, az=.480, flare=.20); hp = .115
    cap = [ball("cap", [0, .630, -.075], [.815, .815, .930], HA), ball("nape", [0, .36, -.20], [.70, .60, .56], HA, blend=.08), ball("face_cut", [.02, .345, .44], [.66, .86, .74], HA, mode="sub", blend=.02), box("low", [0, -.38, 0], [2, 1, 2], HA, mode="sub", blend=.02)]
    lk = []; g = np.random.default_rng(4)
    for i, az in enumerate((78, 106, 134, 160, 186, 212, 238, 262, 288)):
        c = HL if i % 2 else HA; w = 1+.10*(-1)**i; tip = (.0, .055, .02, .07, .01)[i % 5]; rx = hp*(1-abs(i-4)*.0)
        p0 = V(hp, 1.035, .10-.30*min(1, i/4 if i < 5 else (8-i)/4)); pts = [(*p0, .050), (*E(az, .90, .0), .085), (*E(az+2, .66, .005), .102*w), (*E(az-2, .40, .0), .110*w), (*E(az+1, .21+tip, .008), .092*w), (*E(az+6, .095+tip, .055), .058), (*E(az+10, .075+tip, .130), .014)]
        lk.append(spl(f"lock{i}", pts, c, .010))
    front = [spl("sweep1", [(hp, 1.02, .16, .050), (-.06, .985, .280, .075), (-.235, .845, .300, .080), (-.355, .640, .200, .080), (-.400, .420, .120, .076), (-.400, .230, .110, .070), (-.440, .100, .125, .050), (-.520, .070, .140, .018)], HL, .006),
             spl("sweep2", [(hp, 1.045, .06, .050), (-.12, 1.02, .160, .080), (-.310, .850, .170, .085), (-.405, .640, .090, .085), (-.430, .420, .020, .082), (-.430, .220, .010, .078), (-.480, .090, .020, .054), (-.565, .075, .025, .018)], HA, .006),
             spl("fringe", [(hp-.01, 1.00, .22, .042), (-.02, .930, .345, .058), (-.160, .800, .370, .058), (-.275, .660, .300, .050), (-.335, .540, .240, .022)], HA, .006),
             spl("side1", [(hp+.01, 1.02, .16, .046), (.225, .930, .260, .070), (.335, .740, .250, .076), (.385, .520, .160, .076), (.395, .300, .115, .072), (.425, .130, .120, .054), (.505, .080, .135, .018)], HA, .006),
             spl("side2", [(hp+.01, 1.03, .06, .046), (.290, .930, .130, .078), (.400, .700, .110, .084), (.430, .440, .040, .084), (.435, .230, .020, .078), (.485, .110, .030, .054), (.570, .095, .035, .018)], HL, .006)]
    clip = grp("clip", [spl("bar", [(-.330, .735, .345, .024), (-.385, .665, .275, .026), (-.415, .590, .215, .022)], "#f0c75a", 0), ball("bead", [-.385, .670, .305], [.06, .06, .05], "#dc6b62")])
    hair = [P.headgrp("Hair", [*cap, *lk, *front, clip]), P.headgrp("Brows", [child_brows("#5f3826", z, .9, -.6)])]
    lay = {"Ceramic": [ground("Base", .180, hb, BASE, "#8a745a", .030), *lift(hb, skin+shoe, "Skin")], "Ceramic_hair": lift(hb, hair, "Hair"), "Ceramic_dress": lift(hb, [bod, trim, *tiers, sash, bow], "Dress")}
    return "everyday/props/people/girl_figure", "c02", "Painted figurine of a girl of about seven on a round base: blue bodice, coral sash with a bow, a skirt of four gathered tiers, white socks, red strap shoes, chin-length hair from a side parting with a clip. Mass: a posed child body; every garment is that body a little larger. Cut: neck and arm holes, seams, lids, mouth, shoe openings. Added: big overlapping locks whose ends turn out, pleats, bow. Not mirrored: the weight is on one leg.", "girl", ["girl", "daughter", "sister", "kid", "child"], lay


def boy():
    HA, HL, SH, JE, JD, SO, BASE = "#5d3a28", "#704832", "#4f9a55", "#4a6f9c", "#33527a", "#f3efe8", "#b39a7c"; k = .640; hb = .040; wh = "#f4f1ea"; RU = "#d9573f"
    P = Kid(k, .222, pelvis=dict(at=(.012, 0), drop=.008, rot=(0, -5, 4)), chest=(-2, 4, -4), head=(-3, -9, 3), feet=dict(R=dict(at=(-.082, .026), yaw=-22), L=dict(at=(.062, -.004), yaw=9)),
            hands=dict(L=dict(at=(.200, .535, .095), fwd=(.06, -1, .40), palm=(-1, 0, -.30), pose="rest"), R=dict(at=(-.215, .520, .050), fwd=(-.14, -1, .20), palm=(1, 0, -.30), pose="rest")), elbows=dict(L=(.6, -.2, -1), R=(-.6, -.2, -1)))
    head, F, z = child_head(SK, "#6a4526", "#d0907a", lash=0, smile=1.25)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *[x for x in P.torso(SK, 0) if x["name"] == "Chest"]]
    for q in "LR": skin += [P.arm_tube(q, 0, [x*k for x in ARM]).shape("arm"+q, SK, .02), *P.hand(q, SK), P.leg_tube(q, 0, [x*k for x in LEG]).shape("leg"+q, SK, 0), grp("knee"+q, [ball("cap", R(P.leg_tube(q, 0, [x*k for x in LEG]).on(.50, 0, -.012)[0]), [.040, .050, .040], SK)], blend=.015)]
    shoe = []
    for q, m in (("L", 1), ("R", -1)):
        t = P.leg_tube(q, 0, [x*k for x in LEG]); o, M = P.foot_[q]
        shoe += [spl("sock"+q, [[*t.at(u)[:3], t.at(u)[3]+.0045] for u in (.80, .90, 1.0)], SO, 0), t.band("sock_top"+q, .80, .020, .0065, SO, round=.5), t.ring("stripe"+q, .845, .0100, RU, lift=-.0068, m=9)]
        body = lambda g, c: [ball("heel", [0, .046, -.030], [.098+2*g, .110, .108+2*g], c), spl("vamp", [(0, .092, .004, .045+g), (m*.002, .072, .060, .044+g), (m*-.001, .048, .120, .042+g), (m*-.005, .038, .158, .036+g)], c, .03), ball("tread", [m*.003, .030, .115], [.112+2*g, .070, .150+2*g], c, blend=.03)]
        G = SDF(body(0, RU)); lz = [(.052+.017*i) for i in range(4)]; ly = [float(G.hits([[0, .4, zz]], [[0, -1, 0]])[0][0, 1]) for zz in lz]
        shoe.append(put("Shoe"+q, M, o, [grp("upper", [*body(0, RU), box("tongue_line", [0, .1, .070], [.050, .3, .110], B.shade(RU, .55), mode="seam", round=.3, blend=.0035), box("heel_line", [0, .05, -.030], [.3, .3, .040], B.shade(RU, .55), mode="seam", blend=.003), ball("mouth", [0, .124, -.006], [.078, .040, .086], B.shade(RU, .4), mode="sub"), box("ground", [0, .508, .05], [1, 1, 1], RU, mode="intersect")]),
            *[rod(f"lace{i}", (-.027, y-.002, zz-.004*(-1)**i), (.027, y-.002, zz+.004*(-1)**i), .0058, wh, round=1) for i, (y, zz) in enumerate(zip(ly, lz))], *[ball("bow", [sx*.018, ly[0]+.008, lz[0]-.006], [.034, .012, .020], wh, rotate=[0, 0, sx*-18]) for sx in (1, -1)],
            grp("toe_cap", [*body(.005, wh), box("front", [0, 0, .195], [1, .100, .070], wh, mode="intersect")]), grp("sole", [*body(.0075, wh), box("slab", [0, .012, .05], [1, .024, 1], wh, mode="intersect"), box("line", [0, .015, .05], [1, .002, 1], RU, mode="seam", blend=.003)])], size=round(k, 5)))
    # shorts: denim, to the knee, with turn-ups
    legs = [x for x in P.torso(JE, .010) if x["name"] in ("Pelvis", "Waist")]; lo, tu, ce = [], [], []
    for q in "LR":
        full = P.leg_tube(q, 0, [x*k for x in (.092, .092, .086, .080, .07)]); t = Tube([full.at(u) for u in (0, .14, .28, .415)], full.ref); e = t.at(1); d = t.dir(1); lo += [t.shape("leg"+q, JE, .045), t.ring("foldA"+q, .22, .014, JE, 100, 250, lift=-.008, slant=.05, m=5, fade=True, blend=.012), t.ring("foldB"+q, .55, .013, JE, -70, 60, lift=-.008, slant=-.05, m=5, fade=True, blend=.012)]
        tu += [rod("turnup"+q, e[:3]-d*.030, e[:3]+d*.002, e[3]+.0055, "#6d92bd", round=.35), rod("bore"+q, e[:3]-d*.05, e[:3]+d*.05, e[3]-.006, JD, mode="sub")]
        side_ = 90 if q == "L" else 270; ce.append(rod("end"+q, e[:3], e[:3]+d*.10, e[3]+.010, JD, mode="sub")); lo.append({**fine("side_seam"+q, [spl("line", [[*t.on(u, side_, .0008)[0], .0024] for u in np.linspace(.10, .85, 6)], JD)], 6), "mode": "sub"})
    G = Coat(legs+[lo[0]], (0, 0)); pc = P.pelvis_[0]
    at = [G.frame(az, pc[1]-.044, -.0058) for az in (150, 210)]; pockets = [grp("back_pocket", [box("pocket", [0, 0, 0], [.050, .056, .015], JE, round=.2), box("stitch", [0, .017, 0], [.2, .002, .2], JD, mode="seam", blend=.0022)], at=x, rotate=r) for x, r in at]
    shorts = [grp("Shorts", [*legs, *lo, *ce]), *pockets, *tu]
    # shirt: hangs from the shoulders, open at the hem
    W = P.J["waist"]; hy = pc[1]-.012; big = P.torso(SH, .0115); hem = [spl("drape", [(W[0], W[1]+.10, W[2]+.002, .080), (W[0], W[1]+.01, W[2]+.004, .083), (pc[0], hy-.02, pc[2]+.004, .087)], SH, .03)]
    drape = [ball("drape", [pc[0]*.5+W[0]*.5, W[1]-.020, pc[2]+.002], [.215, .30, .160], SH, blend=.035)]
    C1 = Coat([x for x in big if x["name"][:4] != "delt"]+drape, (W[0], W[2])); arms, ends = [], []
    for q in "LR":
        t, a, b = sleeve(P, q, SH, [x*k for x in (.064, .070, .070, .070, .070)], .43, folds=[(.42, 150, 300, .0125, .10), (.68, 60, 230, .0120, -.08)]); arms.append(grp("sleeve"+q, a, blend=.018)); ends += b
    nk = lambda g, c, n: put(n, P.chest_[1]@rot((14, 0, 0)), P.on("chest", (0, .335, .000)), [S("cylinder", "o", [0, .06, 0], [.100+2*g, .16, .094+2*g], c)])
    F_ = lambda n, pts, w, up=.16: softfold(C1, n, [(a, W[1]+y) for a, y in pts], w, SH, up)
    shirt = [grp("Shirt", [*big, *drape, *arms, F_("fold1", [(82, .100), (62, .060), (46, .015), (38, -.030)], .018), F_("fold2", [(-86, .085), (-64, .040), (-44, .005), (-26, -.015)], .019), F_("fold3", [(76, .000), (56, -.030), (40, -.045)], .015), F_("fold4", [(130, .050), (155, .020), (185, .015), (222, .045)], .024), F_("fold5", [(236, -.010), (205, -.028), (170, -.020)], .022),
        box("hem_cut", [0, hy-1, 0], [2, 2, 2], SH, mode="sub"), grp("inside", [ball("i", [pc[0]*.5+W[0]*.5, W[1]-.020, pc[2]+.002], [.203, .28, .148], JD), box("only_low", [0, hy, 0], [1, .030, 1], JD, mode="intersect")], mode="sub"), {**nk(0, SH, "neck_hole"), "mode": "sub"}, {**grp("hem_line", [box("s", [0, hy+.013, 0], [1, .0015, 1], B.shade(SH, .7))]), "mode": "seam", "blend": .0024}]), *ends,
        grp("Neckband", [*bigger([x for x in big if x["name"] == "Chest"], .0035, "#3f8347"), {**nk(.0085, "#3f8347", "band_out"), "mode": "intersect"}, {**nk(-.0005, "#3f8347", "band_in"), "mode": "sub"}])]
    # hair: short, combed over from a parting on his left, tuft at the crown
    E = Env(ax=.392, az=.450, zc=-.070, yc=.61, top=.415, flare=-.25); hp = .165
    cap = [ball("cap", [0, .635, -.075], [.800, .800, .910], HA), ball("nape", [0, .40, -.200], [.660, .50, .56], HA, blend=.08), ball("face_cut", [.02, .330, .43], [.675, .900, .74], HA, mode="sub", blend=.02), grp("ear_cut", [ball("e", [.40, .365, .02], [.30, .30, .30], HA, **m_)], mode="sub", blend=.02), box("low", [0, -.25, 0], [2, 1, 2], HA, mode="sub", blend=.03)]
    lk = []
    for i, az in enumerate((104, 132, 158, 182, 206, 232, 258)):       # sides and back, two staggered layers
        w = 1+.08*(-1)**i; y1 = .29+.05*(i % 2)-(.05 if 140 < az < 220 else 0)
        lk.append(spl(f"low{i}", [(*E(az-3, .74), .060), (*E(az, .56, -.012), .078*w), (*E(az+2, .40, -.012), .066), (*E(az+6, y1-.07, .012), .018)], HL if i % 2 else HA, .012))
    for i, az in enumerate((88, 118, 146, 172, 200, 228, 254)):
        r0 = V(hp*(.6 if 1 < i < 5 else 1)*(1 if i < 5 else .4), 1.00, -.12-.16*math.sin(math.pi*i/6)); lk.append(spl(f"up{i}", [(*r0, .055), (*E(az, .90, .0), .086), (*E(az+3, .71, .004), .084), (*E(az+7, .565, .018), .050), (*E(az+10, .485, .042), .014)], HA if i % 2 else HL, .010))
    lk += [spl("over1", [(hp, .985, .230, .045), (.02, .990, .325, .070), (-.160, .920, .350, .080), (-.300, .785, .290, .074), (-.375, .655, .200, .050), (-.425, .565, .165, .014)], HL, .010), spl("over2", [(hp, 1.02, .120, .050), (-.02, 1.045, .210, .080), (-.220, .960, .240, .090), (-.350, .790, .170, .080), (-.405, .640, .080, .055), (-.450, .550, .050, .014)], HA, .010),
           spl("over3", [(hp-.02, 1.03, -.02, .050), (-.08, 1.045, .060, .085), (-.270, .930, .080, .090), (-.375, .740, .020, .078), (-.415, .580, -.040, .045), (-.445, .510, -.060, .014)], HL, .010), spl("fringe", [(hp-.02, .955, .300, .036), (.03, .945, .372, .052), (-.100, .880, .405, .056), (-.215, .775, .385, .044), (-.285, .690, .345, .014)], HA, .008),
           spl("side1", [(hp+.02, .985, .200, .040), (.265, .900, .230, .064), (.345, .760, .200, .064), (.375, .640, .150, .044), (.385, .560, .120, .014)], HL, .010), spl("side2", [(hp+.02, .995, .060, .045), (.315, .890, .080, .074), (.390, .720, .050, .070), (.400, .590, .010, .045), (.405, .510, -.010, .014)], HA, .010),
           spl("tuft1", [(.04, 1.00, -.22, .050), (.02, 1.075, -.27, .044), (-.03, 1.115, -.33, .014)], HL, .010), spl("tuft2", [(-.03, 1.00, -.24, .050), (-.08, 1.060, -.29, .040), (-.15, 1.080, -.34, .014)], HA, .010)]
    side = [spl("sideburn", [(.352, .60, .090, .040), (.352, .49, .090, .030), (.345, .43, .100, .014)], HA, .012, **m_)]
    hair = [P.headgrp("Hair", [*cap, *side, *lk]), P.headgrp("Brows", [child_brows("#4a2d20", z, 1.25, -.5)])]
    lay = {"Ceramic": [ground("Base", .180, hb, BASE, "#8a745a", .030), *lift(hb, skin+shoe, "Skin")], "Ceramic_hair": lift(hb, hair, "Hair"), "Ceramic_shirt": lift(hb, shirt, "Shirt"), "Ceramic_shorts": lift(hb, shorts, "Shorts")}
    return "everyday/props/people/boy_figure", "c02", "Painted figurine of a boy of about seven on a round base: green T-shirt, denim shorts with turn-ups, striped socks, red canvas shoes with laces, short hair combed over from a side parting. Mass: a posed child body; every garment is that body a little larger. Cut: neck, hem and sleeve openings, seams, lids, mouth. Added: big tapering locks in two layers, neckband, folds from armpit to hip, pockets, toe caps. Not mirrored: the pose is not.", "boy", ["boy", "son", "brother", "kid", "child"], lay


def small_hand(n, at, M, c, l, side, pose="soft"):
    """Chubby hand of length l: y along the fingers, z out of the palm; side 1 = left."""
    m = -side; cu = dict(soft=(.10, .20, .30), open=(-.01, .02, .06), rest=(.05, .13, .24))[pose]; k = [ball("palm", [0, .27, 0], [.60, .62, .36], c), ball("heel", [m*.10, .16, .04], [.36, .38, .32], c, blend=.08), ball("heel2", [-m*.12, .16, .03], [.34, .36, .30], c, blend=.08)]
    for i, (x, l_, r) in enumerate(((.20, .40, .092), (.065, .45, .094), (-.070, .42, .092), (-.195, .34, .084))): k.append(spl(f"finger{i}", [(m*x*.95, .40, 0, r), (m*x*1.08, .55, cu[0]*.35, r), (m*x*1.20, .55+l_*.45, cu[1], r*.95), (m*x*1.22, .55+l_*(.80 if pose != "open" else .95), cu[2], r*.80)], c, .022))
    k.append(spl("thumb", [(m*.18, .16, .06, .11), (m*.33, .30, .10, .098), (m*.40, .44, .12+cu[0]*.3, .085), (m*.41, .54, .14+cu[0]*.5, .070)], c, .05))
    k += [ball(f"dimple{i}", [m*x, .47, -.145], [.05, .05, .05], c, mode="sub", blend=.03) for i, x in enumerate((.17, .06, -.06, -.17))]
    return put(n, M, at, k, size=l, blend=.006)
def small_foot(n, at, M, c, l, side):
    """Chubby bare foot: y from heel to toes, z out of the instep (the sole faces -z)."""
    m = -side; k = [ball("heel", [0, .16, .06], [.44, .40, .44], c), spl("middle", [(0, .20, .06, .20), (-m*.02, .45, .05, .185), (0, .66, .02, .19)], c, .06), ball("ball_l", [m*.10, .68, -.02], [.32, .32, .28], c, blend=.05), ball("ball_r", [-m*.10, .64, -.02], [.30, .32, .26], c, blend=.05), ball("arch", [m*.17, .42, -.17], [.22, .36, .20], c, mode="sub", blend=.08)]
    for i, (x, y, r) in enumerate(((.17, .93, .100), (.035, .93, .074), (-.075, .89, .068), (-.165, .84, .062), (-.235, .775, .056))): k.append(spl(f"toe{i}", [(m*x*.9, y-.20, .02, r), (m*x, y-.03, .035, r*1.02), (m*x, y, .03, r*.96)], c, .016))
    return put(n, M, at, k, size=l, blend=.010)
def baby():
    S1, NA, ND, TE, TD, HA, BASE = "#f0bd9d", "#f3f1ec", "#cfd6da", "#8fcfc4", "#5fa79b", "#b98a58", "#cdb393"; hb = .026; TB = "#7fb4dc"
    # trunk leaning a little forward over the nappy, legs out in front with the knees apart
    trunk = [spl("trunk", [(0, .060, -.020, .062), (0, .110, -.022, .064), (0, .160, -.018, .055), (0, .196, -.014, .040)], S1), ball("belly", [0, .098, .022], [.112, .112, .100], S1, blend=.03), spl("shoulders", [(0, .192, -.016, .034), (.030, .186, -.016, .032), (.052, .174, -.012, .027)], S1, .02, **m_)]
    legs = dict(L=[(.038, .046, .004, .046), (.078, .056, .050, .043), (.110, .054, .086, .035), (.104, .042, .122, .033), (.080, .032, .154, .0235)], R=[(-.038, .046, .004, .046), (-.082, .054, .046, .043), (-.118, .050, .078, .035), (-.114, .040, .116, .033), (-.092, .031, .150, .0235)])
    arms = dict(L=[(.052, .174, -.012, .0285), (.080, .146, .000, .0275), (.108, .121, .022, .0245), (.108, .111, .050, .0235), (.101, .106, .073, .0165)], R=[(-.052, .174, -.012, .0285), (-.084, .152, -.004, .0275), (-.106, .134, .022, .0245), (-.112, .150, .050, .0235), (-.112, .172, .068, .0165)])
    skin = [*trunk]; TL, TA = {}, {}
    for q, m in (("L", 1), ("R", -1)):
        t = TL[q] = Tube(legs[q], ref=(0, 1, 0)); u = TA[q] = Tube(arms[q], ref=(0, 1, 0))
    for q in "LR":
        skin += [grp("Limb"+q, [spl("leg"+q, legs[q], S1), TL[q].ring("thigh_crease"+q, .36, .0100, S1, lift=.0050, m=10, mode="sub", blend=.008), TL[q].ring("ankle_crease"+q, .955, .0100, S1, lift=.0045, m=9, mode="sub", blend=.006)], blend=.012), grp("Arm"+q, [spl("arm"+q, arms[q], S1), TA[q].ring("arm_crease"+q, .56, .0100, S1, lift=.0055, m=9, mode="sub", blend=.007), TA[q].ring("wrist_crease"+q, .965, .0100, S1, lift=.0055, m=9, mode="sub", blend=.005)], blend=.010)]
    footL = basis((.30, .88, .36), (-.05, -.38, 1)); footR = basis((-.42, .84, .34), (.05, -.38, 1)); fl = .074
    foot = lambda q, M, side: small_foot("Foot"+q, V(legs[q][-1][:3])-M@V(0, .16, -.02)*fl+V(0, 0, .012), np.column_stack([-M[:, 0], M[:, 1], -M[:, 2]]), S1, fl, side)
    skin += [foot("L", footL, 1), foot("R", footR, -1)]
    dl = TA["L"].dir(1); hl = basis(unit(V(-.06, -.40, .9)), (.10, -1, -.3)); hr = basis(unit(V(.06, 1, .28)), (.15, -.2, 1))
    skin += [small_hand("HandL", V(arms["L"][-1][:3]), hl, S1, .046, 1, "rest"), small_hand("HandR", V(arms["R"][-1][:3]), hr, S1, .046, -1, "open")]
    hs_ = .182; HM = rot((-4, -7, 5)); hat = V(.002, .200, .016); hg = lambda n, k, **w: put(n, HM, hat-HM@V(0, 0, .02), k, size=hs_, **w)
    head, F, z = child_head(S1, "#4f7ea3", "#dc8d7e", baby=1, lash=0, smile=1.25); skin += [spl("neck", [(0, .180, -.014, .032), (0, .225, -.008, .032)], S1, .012), hg("Head", head, blend=.004)]
    # nappy: thick and soft, a front flap held by two tabs, gathered round the legs
    pel = [ball("seat", [0, .050, -.022], [.166, .100, .146], NA), ball("front", [0, .060, .026], [.134, .094, .096], NA, blend=.03), ball("top", [0, .078, -.012], [.140, .070, .130], NA, blend=.03)]
    legsN = [spl("cuff"+q, [(m*.030, .048, -.002, .050), (m*.058, .052, .026, .0525)], NA, .014) for q, m in (("L", 1), ("R", -1))]
    CN = Coat(pel+legsN, (0, -.01)); g = []
    for q, m in (("L", 1), ("R", -1)):
        t = Tube([(m*.030, .048, -.002, .050), (m*.058, .052, .026, .0525), (m*.075, .055, .044, .0500)], ref=(0, 1, 0))
        g += [t.ring("frill"+q, .72, .0100, NA, m=11, lift=-.0010, blend=.004), t.ring("frill2"+q, .50, .0100, NA, m=11, lift=-.0030, blend=.005)]
    fr = lambda az, y, l=0: CN.frame(az, y, l); fold = lambda n, pts, w=.0125: softfold(CN, n, pts, w, NA, .26)
    nappy = [grp("Nappy", [*pel, *legsN, *g, fold("fold1", [(-24, .046), (0, .036), (24, .046)]), fold("fold2", [(-20, .066), (2, .058), (20, .068)], .011), fold("back1", [(140, .050), (180, .042), (220, .050)], .014), fold("back2", [(146, .074), (180, .068), (214, .074)], .012),
        box("waist_cut", [0, 1.099, 0], [2, 2, 2], ND, mode="sub", blend=.004), box("ground", [0, -.5, 0], [2, 1, 2], NA, mode="sub")])]
    nappy.append(grp("Waistband", [*bigger(pel+legsN, .0036, TB), box("slab", [0, .0935, 0], [1, .011, 1], TB, mode="intersect", round=.2)]))
    for m in (1, -1):
        at, ro = fr(m*40, .0800, .0030); nappy.append(grp("tab", [box("tab", [0, 0, 0], [.046, .020, .014], TB, round=.45), box("line", [-m*.011, 0, 0], [.0008, .1, .1], "#4f86b4", mode="seam", blend=.0014)], at=at, rotate=ro))
    # little shirt with short sleeves
    big = [spl("trunk", [(0, .118, -.022, .0680), (0, .160, -.018, .0590), (0, .196, -.014, .0440)], TE), ball("belly", [0, .108, .020], [.120, .110, .106], TE, blend=.03), spl("shoulders", [(0, .192, -.016, .0385), (.030, .186, -.016, .0365), (.052, .174, -.012, .0320)], TE, .02, **m_)]
    sl, ends = [], []
    for q in "LR":
        t = Tube([TA[q].at(u)*V(1, 1, 1, 0)+V(0, 0, 0, r) for u, r in ((0, .0325), (.14, .0335), (.28, .0340))], ref=(0, 1, 0)); e = t.at(1); d = t.dir(1); sl.append(grp("sleeve"+q, [t.shape("tube", TE), rod("end", e[:3], e[:3]+d*.06, .046, TE, mode="sub")], blend=.010))
        ends += [rod("sleeve_hem"+q, e[:3]-d*.009, e[:3]+d*.001, e[3]+.0022, TD, round=.4), rod("bore"+q, e[:3]-d*.012, e[:3]+d*.04, e[3]-.0040, B.shade(TD, .6), mode="sub")]
    CS = Coat(big, (0, -.012)); hy = .101; nk = lambda n, r: put(n, rot((16, 0, 0)), [0, .222, -.010], [S("cylinder", "o", [0, 0, 0], [2*r, .080, 2*r], TD)])
    shirt = [grp("Shirt", [*big, *sl, softfold(CS, "f1", [(70, .142), (40, .128), (12, .130)], .011, TE), softfold(CS, "f2", [(-72, .150), (-44, .133), (-18, .128)], .011, TE), softfold(CS, "f3", [(135, .140), (180, .128), (225, .142)], .012, TE), box("hem_cut", [0, hy-.5, 0], [1, 1, 1], TD, mode="sub"), {**nk("neck", .040), "mode": "sub"}]), *ends,
        grp("Hem", [*bigger(big[:2], .0022, TD), box("slab", [0, hy+.005, 0], [1, .010, 1], TD, mode="intersect", round=.2)]), grp("Neckband", [*bigger(big, .0024, TD), {**nk("out", .0465), "mode": "intersect"}, {**nk("in", .0395), "mode": "sub"}]),
        *[grp("button", [cyl("b", [0, 0, 0], .0052, .0050, "#f6efe2", axis="z", round=.4)], at=x, rotate=r) for x, r in [CS.frame(0, y, .0008) for y in (.120, .139, .157)]]]
    E = Env(ax=.411, az=.450, zc=-.085, yc=.640, top=.3875, flare=0); combed = [spl(f"comb{i}", [(.0, .985, -.20, .040), *[(*E(az+t, y, -.030), r) for t, y, r in ((-14, .93, .055), (-4, .78, .058), (5, .64, .052), (10, .52, .036), (14, .45, .014))]], HA if i % 2 else "#c08f5c", .030) for i, az in enumerate((72, 104, 136, 168, 200, 232, 264, 292))]
    hair = [hg("Hair", [grp("down", [ball("cap", [0, .640, -.085], [.822, .775, .900], HA), ball("face_cut", [0, .430, .34], [.80, .98, .86], HA, mode="sub", blend=.03), grp("ear_cut", [ball("e", [.42, .36, .02], [.34, .46, .50], HA, **m_)], mode="sub", blend=.03), box("low", [0, -.20, 0], [2, 1, 2], HA, mode="sub", blend=.05)]), *combed,
        spl("curl1", [(-.05, .985, -.14, .050), (-.03, 1.015, .040, .058), (.030, .985, .200, .054), (.110, .905, .315, .042), (.165, .850, .345, .014)], "#c79a66", .010), spl("curl2", [(.03, .990, -.13, .046), (.08, 1.010, .030, .054), (.150, .960, .160, .046), (.225, .890, .230, .014)], HA, .010),
        spl("curl3", [(-.04, .985, -.12, .046), (-.11, 1.000, .030, .052), (-.145, .950, .180, .042), (-.130, .880, .285, .014)], HA, .010), spl("tuft", [(0, .98, -.16, .050), (.02, 1.050, -.21, .040), (.06, 1.085, -.28, .014)], "#c79a66", .010)]), hg("Brows", [child_brows("#a87a4c", z, .8, -1.1, -.004)])]
    lay = {"Ceramic": [ground("Base", .168, hb, BASE, "#a3896a", .050), *lift(hb, skin, "Skin")], "Ceramic_diaper": lift(hb, nappy, "Nappy"), "Ceramic_shirt": lift(hb, shirt, "Shirt"), "Ceramic_hair": lift(hb, hair, "Hair")}
    return "everyday/props/people/baby_figure", "c02", "Painted figurine of a baby sitting on a round base, one hand on its knee, the other waving: short mint shirt with three buttons, a soft nappy with blue waistband and two tabs, bare chubby feet. Mass: trunk, blended limbs, big head. Cut: soft creases at wrist, elbow, thigh and ankle, lids, mouth, neck. Added: nappy frills and folds, a wisp of hair. Not mirrored: the arms differ.", "baby", ["baby", "infant", "toddler"], lay


# ================================================================ baseball cap (drawn in centimetres)
class Far(SDF):
    """For shapes drawn in centimetres."""
    def hits(s, O, D, far=90): return super().hits(O, D, far)
def cap():
    N, ND, NL, IN, TH, BR = "#2f4a86", "#223766", "#3c5a9c", "#a9b0bd", "#93a5d0", "#c9a45c"
    a, b, h = 9.0, 10.2, 11.6; t = .42                    # half width, half length, height of the crown; cloth
    def dome(g, c):                                       # the crown at offset g: a low back and an upright front
        return [ball("dome", [0, 0, 0], [2*(a+g), 2*(h+g), 2*(b+g)], c), ball("front", [0, 3.0, 2.2], [2*(7.35+g), 2*(8.0+g), 2*(7.9+g)], c, blend=1.2), ball("back", [0, 2.6, -2.4], [2*(7.4+g), 2*(7.4+g), 2*(7.7+g)], c, blend=1.2)]
    low = lambda c, y=0: box("rim_cut", [0, y-10, 0], [60, 20, 60], c, mode="sub")
    hole = lambda r, c: grp("opening", [cyl("arch", [0, 1.2, -9], r, 12, c, axis="z"), box("foot", [0, -1.4, -9], [2*r, 5.2, 12], c)], mode="sub")
    D = Far(dome(0, N)); on = lambda az, el: D.hits([V(math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el)))*30], [-V(math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el)))])
    def meridian(n, az, off, r, c, e0=3, e1=86, m=12, dash=0, **k):
        """Line up the crown at azimuth az, `off` cm beside it."""
        P = []
        for e in np.linspace(e0, e1, m):
            p, nn = on(az, e); q = np.cross(unit(V(math.sin(math.radians(az)), 0, math.cos(math.radians(az)))), (0, 1, 0)); p2, n2 = D.hits([p[0]+nn[0]*2+q*off*min(1, (90-e)/25)], [-nn[0]]); P.append((*(p2[0]+n2[0]*k.get("lift", 0)), r))
        k.pop("lift", None); return spl(n, P, c, k.pop("blend", 0), **k)
    crown = [*dome(0, N)]
    for i in range(6):                                    # felled seams: a flat raised band with a sunk line and a row of stitches on both sides
        az = 60*i; e0 = 38 if i == 3 else 1
        crown += [meridian(f"welt{i}", az, 0, .62, N, e0-4, 88, lift=-.50, blend=.10)]
    crown += [meridian(f"seam{i}", 60*i, 0, .085, ND, 30 if i == 3 else -4, 88, lift=.13, mode="sub") for i in range(6)]
    holes, eyes = [], []
    for i in range(6):
        p, n = on(30+60*i, 56); M = basis(n[0], (0, 1, 0)); at = p[0]
        eyes.append(put(f"eyelet{i}", M, at, [cyl("ring", [0, .03, 0], .46, .26, NL, round=.6), cyl("hole", [0, 0, 0], .17, 3, ND, mode="sub"), S("cylinder", "stitches", [0, .16, 0], [.05, .10, .16], ND, mode="sub", repeat=rad(12, .33))]))
        holes.append(put(f"eye_hole{i}", M, at, [cyl("hole", [0, 0, 0], .17, 3, ND)], mode="sub"))
    inside = [*dome(-t, IN)]
    body = grp("Crown", [*crown, {**grp("inside", [*inside, box("keep", [0, 20.001, 0], [60, 40.4, 60], IN, mode="intersect")]), "mode": "sub"}, low(N), hole(3.3, ND), *holes, *[]])
    sts = []
    for i in range(6):
        for sg in (1, -1): sts.append(meridian(f"stitch{i}{'ab'[sg < 0]}", 60*i, sg*.50, .055, TH, 34 if i == 3 else 5, 80, lift=.005))
    # taped seams and the sweatband inside
    band = grp("Sweatband", [*dome(-t+.06, "#d8d3c6"), grp("in", dome(-t-.22, "#d8d3c6"), mode="sub"), box("slab", [0, 1.75, 0], [60, 3.1, 60], "#d8d3c6", mode="intersect"), hole(3.55, "#d8d3c6"), box("line", [0, 2.95, 0], [60, .06, 60], "#a39d8d", mode="seam", blend=.10)])
    # hem of the crown, trimmed opening, strap with buckle
    hemline = grp("Hem", [*dome(.07, N), grp("in", dome(-t*.5, N), mode="sub"), box("slab", [0, .55, 0], [60, 1.1, 60], N, mode="intersect"), hole(3.3, ND)])
    piping = grp("Piping", [*dome(.12, NL), grp("in", dome(-t-.08, NL), mode="sub"), grp("arch", [cyl("o", [0, 1.2, -9], 3.85, 12, NL, axis="z"), box("o_foot", [0, -1.4, -9], [7.7, 5.2, 12], NL)], mode="intersect"), hole(3.30, NL), low(NL)])
    strap = grp("Strap", [*dome(-.02, N), grp("in", dome(-t-.05, N), mode="sub"), box("slab", [0, .95, -9], [8.6, 1.7, 8], N, mode="intersect", round=.02), box("edge", [0, .95, -9], [30, 1.35, 30], ND, mode="seam", blend=.05)])
    end = grp("Strap_end", [*dome(.30, NL), grp("in", dome(-.06, NL), mode="sub"), box("slab", [1.75, .95, -9], [4.6, 1.5, 8], NL, mode="intersect", round=.3)])
    p, n = D.hits([[-.35, .95, -30]], [[0, 0, 1]]); buckle = put("Buckle", basis((0, 1, 0), n[0]), p[0]+n[0]*.18, [box("frame", [0, 0, 0], [1.6, 2.05, .42], BR, round=.35), box("slot", [0, 0, 0], [1.0, 1.45, 2], BR, mode="sub", round=.2), box("bar", [0, 0, .06], [.28, 1.9, .30], BR, round=.6)])
    # visor: a tilted cylinder shell whose upper edge meets the oval rim of the crown exactly, cut to its outline
    RC = 15.0; th = math.atan(a*a/(b*RC)); T_ = .52; L_ = 7.4
    def visor(n, g, inset, c):
        yc = -RC; Z = b
        shell = grp("shell", [grp("tilt", [cyl("o", [0, yc, 0], RC+g, 60, c, axis="z"), cyl("i", [0, yc, 0], RC-T_-g, 70, c, axis="z", mode="sub")], at=[0, 0, Z], rotate=[math.degrees(th), 0, 0])])
        return grp(n, [shell, S("cylinder", "outline", [0, 0, 6.2], [2*(9.3-inset), 60, 2*(b+L_-6.2-inset)], c, mode="intersect"), box("front", [0, -2, 22.8], [60, 14, 40], c, mode="intersect"), S("cylinder", "head", [0, 0, 0], [2*(a-t*.7), 60, 2*(b-t*.7)], c, mode="sub")])
    row = lambda i: S("cylinder", f"row{i}", [0, 0, 6.2], [2*(9.3-.75-.72*i), 60, 2*(b+L_-6.2-.75-.72*i)], ND, mode="seam", blend=.075)
    v = visor("Visor", 0, 0, N); v["children"][0]["children"][0]["children"] = v["children"][0]["children"][0]["children"]; v["children"] += [row(i) for i in range(7)]
    edge = visor("Visor_edge", .07, 0, NL); edge["children"].insert(2, S("cylinder", "inner", [0, 0, 6.2], [2*(9.3-.42), 60, 2*(b+L_-6.2-.42)], NL, mode="sub"))
    top = D.hits([[0, 30, 0]], [[0, -1, 0]])[0][0]
    button = put("Button", np.eye(3), top, [ball("dome", [0, .12, 0], [1.75, 1.05, 1.75], NL), cyl("line", [0, .16, 0], 3, .02, ND, mode="seam", blend=.05), box("under", [0, -.9, 0], [4, 1.4, 4], NL, mode="sub")])
    drop = L_*math.tan(th)+T_; tip = math.degrees(math.atan2(drop+.05, b+L_+b*.75)); place = lambda k: [grp("Cap", k, at=[0, .0, 0], rotate=[-tip, 0, 0], size=.01)]
    Ls = [L("Cotton", place([body, *sts, *eyes, hemline, piping, band, strap, end, v, edge]), .85), L("Plastic_button", place([button]), .45), L("Brass_buckle", place([buckle]), .3, 1)]
    return Ls
def cap_out():
    Ls = cap(); lo = CAPY; Ls = [{**l, "shapes": [{**x, "at": [0, lo, -.030]} for x in l["shapes"]]} for l in Ls]
    save("everyday/props/clothing/baseball_cap", "c02", "Baseball cap lying on its rim, drawn in centimetres. Mass: a hollow dome of three blended balls; the visor is a tilted cylinder shell whose edge meets the oval rim exactly. Cut: hollow, back opening, eyelets, seams, stitched rows on the visor. Repeats: six panels. Added: raised seams with stitches, eyelet rings, sweatband, piping, strap with buckle, button.", T("baseball_cap", ["hat", "cap", "ball cap"], {"Cotton": "cotton", "Plastic_button": "plastic", "Brass_buckle": "brass"}, mount="surface", setting=["home"]), Ls)
CAPY = .03

def figurine(d, cand, about, what, aka, lay):
    save(d, cand, about, T("figurine", aka, {n: {"material": "ceramic", "finish": ["painted"]} for n in lay}, setting=["home"], depicts=what), [L(n, k, .25) for n, k in lay.items()])
FIG = dict(girl=girl, boy=boy, baby=baby)
ONE = dict(cap=cap_out)

def main(names):
    for n in names or [*FIG, *ONE]:
        if n in FIG: figurine(*FIG[n]())
        if n in ONE: ONE[n]()
if __name__ == "__main__": main(sys.argv[1:])
