"""HE24: six people: haka warrior, woman in a feather cloak, Plains warrior, weaver at her loom, harpoon fisher, basket weaver.
Usage: python tools/designs/he24.py [id ...]   (writes candidates/c01.json; BARE=1 draws the bare pose). Body, hands, face and cloth come from people.py."""
import os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from people import *
from sdfkit import almond, ring
C = "c01"; BARE = os.environ.get("BARE")


def turn(az, at=(0, 0)):
    """Local (x, y, z) of a figure that faces azimuth az -> world; .d turns a direction only."""
    M = rot((0, az, 0)); f = lambda x, y, z: M@V(x, y, z)+V(at[0], 0, at[1]); f.d = lambda x, y, z: M@V(x, y, z); return f


# ---------------------------------------------------------------- poses
def pose_haka():
    along = unit((-.30, .93, .10)); G = V(-.50, 1.18, .27)
    return Person(1.80, "m", 1.16, pelvis=dict(at=(0, -.04), drop=.185, rot=(2, 6, 0)), chest=(5, 10, 3), head=(-4, 24, -3),
                  feet=dict(L=dict(at=(.37, .05), yaw=48), R=dict(at=(-.36, -.02), yaw=-44)), knees=dict(L=(1, .2, .75), R=(-1, .2, .75)),
                  hands=dict(R=dict(grip=G, along=along, r=.021, fwd=(-.1, .1, 1)), L=dict(at=(.52, 1.33, .33), fwd=(.35, .80, .45), palm=(-.2, -.35, .9), pose="open")),
                  elbows=dict(R=(-1, -.6, -.4), L=(.5, -1, -.2))), G, along
def pose_cloak():
    along = unit((.16, .95, .22)); G = V(-.135, 1.005, .285)
    return Person(1.68, "f", 1.0, pelvis=dict(at=(-.02, 0), drop=.015, rot=(0, 8, -3)), chest=(-2, 12, 3), head=(-2, 26, -3),
                  feet=dict(R=dict(at=(-.085, -.02), yaw=-8), L=dict(at=(.115, .10), yaw=26)),
                  hands=dict(R=dict(grip=G, along=along, r=.017, fwd=(.35, .15, 1)), L=dict(grip=V(.085, 1.175, .235), along=(.25, 1, -.1), r=.016, fwd=(-1, .35, .35))),
                  elbows=dict(R=(-1, -.8, -.3), L=(1, -.8, -.2))), G, along
def pose_plains():
    G = V(-.42, 1.26, .23); HB = V(.335, .80, .10); ab = unit((.0, .34, .94))
    return Person(1.80, "m", 1.02, pelvis=dict(at=(.03, 0), drop=.014, rot=(0, 10, 3)), chest=(-3, 14, -3), head=(-3, 26, 2),
                  feet=dict(L=dict(at=(.105, -.02), yaw=22), R=dict(at=(-.16, .10), yaw=-12)),
                  hands=dict(R=dict(grip=G, along=(0, 1, 0), r=.019, fwd=(-.15, .1, 1)), L=dict(grip=HB, along=ab, r=.019, fwd=(.1, -1, .25))),
                  elbows=dict(R=(-1, -.9, -.4), L=(1, -.1, -.8))), G, HB, ab
def pose_weaver():
    az = 122; W = turn(az, (-.40, .30)); hl = V(-.17, .72, -.165); g = V(.055, .60, .155); al = unit((.1, .9, -.45))
    P = Person(1.60, "f", 1.04, pelvis=dict(at=(-.40, .30), drop=.98-.272/.889, rot=(4, az, 0)), chest=(7, az-8, 2), head=(13, az-34, 0),
               feet={q: dict(ankle=W(m*.085, .066, -.045), yaw=az-m*6, heel=168) for q, m in (("L", 1), ("R", -1))}, knees={q: W.d(m*.16, -.2, 1) for q, m in (("L", 1), ("R", -1))},
               hands=dict(L=dict(at=hl+V(-.075, -.03, .13), fwd=(.55, .15, -.85), palm=(0, -.5, -1), pose="rest"), R=dict(grip=g, along=al, r=.016, fwd=(.45, .1, -.9))),
               elbows=dict(L=W.d(1, -1, -.2), R=W.d(-1, -.9, -.1)))
    return P, W, g, al
def pose_fisher():
    Y = 34; Q = turn(Y); a = turn(80+Y).d(0, 0, 1)*math.cos(math.radians(13))+V(0, -math.sin(math.radians(13)), 0); G = Q(-.33, 1.84, .10); xz = lambda x, z: tuple(Q(x, 0, z)[[0, 2]])
    return Person(1.76, "m", 1.0, pelvis=dict(at=xz(-.04, 0), drop=.075, rot=(0, 42+Y, 3)), chest=(2, 26+Y, 7), head=(0, 52+Y, 4),
                  feet=dict(L=dict(at=xz(.33, .06), yaw=74+Y), R=dict(at=xz(-.30, -.10), yaw=18+Y)), knees=dict(L=Q.d(1, .1, .5), R=Q.d(-.3, 0, 1)),
                  hands=dict(R=dict(grip=G, along=-a, r=.019, fwd=Q.d(-.15, 1, .1)), L=dict(grip=Q(.50, 1.27, .33), along=Q.d(-.1, .25, 1), r=.026, fwd=Q.d(1, .1, .1))),
                  elbows=dict(R=Q.d(-1, -.6, .35), L=Q.d(.1, -1, -.1))), Q, G, a
def pose_basket():
    B = V(-.06, .225, .285); w = .155
    P = Person(1.56, "f", 1.06, pelvis=dict(at=(.02, -.02), drop=.98-.150/.867, rot=(-6, 4, -4)), chest=(9, 6, 2), head=(20, 14, 3),
               feet=dict(R=dict(ankle=(.03, .082, .43), yaw=84, heel=-4, roll=-50), L=dict(ankle=(.41, .082, .03), yaw=132, heel=-4, roll=50)), knees=dict(R=(-1, .1, .5), L=(-.1, .2, 1)),
               hands=dict(R=dict(at=B+V(-.215, .175, -.05), fwd=(.35, -.10, .75), palm=(.95, -.15, -.2), pose="rest"), L=dict(at=B+V(.235, .215, -.03), fwd=(-.55, -.05, .75), palm=(-.8, -.35, -.5), pose="rest")),
               elbows=dict(R=(-1, -.7, -.3), L=(1, -.7, -.3)))
    return P, B


# ---------------------------------------------------------------- helpers
def clip(shapes, g, c, extra=()): return grp("clip", [*bigger(shapes, g, c), *extra], mode="intersect")
def slabs(n, ys, c, tilt=None, at=None):
    """Level bands (y0, y1) as one group."""
    return grp(n, [box(f"slab{i}", [0, (a+b)/2, 0], [3, b-a, 3], c) for i, (a, b) in enumerate(ys)])
def band_of(n, shapes, g, ys, c): return grp(n, [slabs("slabs", ys, c), clip(shapes, g, c)])
def diamonds(n, y, s_, step, m, c, o, half, clip_, w=1.0):
    """A row of diamonds round a body: prisms seen from the front and back within +-half, from the sides beyond; clipped by clip_."""
    row = lambda ax: grp("row"+ax, [grp("d", [grp("t", [box("diamond", [0, 0, 0], [s_, s_, 1.6], c, rotate=[0, 0, 45])])], repeat=lin(m, 1, 1, step, 0, 0))], rotate=[0, 0 if ax == "z" else 90, 0], at=R([o[0], y, o[1]]))
    lim = lambda mode: box("mid", [o[0], y, o[1]], [2*half, 1, 3], c, mode=mode)
    return grp(n, [grp("front", [row("z"), lim("intersect")]), grp("side", [row("x"), lim("sub")]), clip_])
def head_coat(skin): return Coat(skin[0]["children"], (0, -.02), out=1.6)
def moko(P, H, lines, c, r=.0125, mirror=True):
    """Curved lines cut in the face: each a list of (azimuth, height) in head units."""
    return [H.lay(f"moko{i}", l, r, c, lift=.003, dense=3 if len(l) < 7 else 0, mode="sub", **({"mirror": "x"} if mirror and min(p[0] for p in l) > 0 else {})) for i, l in enumerate(lines)]
def coil(az, y, r0, r1, turns, a0=0, hand=1, m=9, ratio=62):
    """A spiral as (azimuth, height) places: r in head units, ratio degrees of azimuth per unit."""
    return [(az+hand*ratio*2*(r0+(r1-r0)*i/(m-1))*math.cos(a0+turns*2*math.pi*i/(m-1)), y+(r0+(r1-r0)*i/(m-1))*math.sin(a0+turns*2*math.pi*i/(m-1))) for i in range(m)]
def mscl(P, tor, c, dark):
    """The modelling of a bare male torso: collarbones, breastbone, belly, spine, shoulder blades."""
    w = P.J["waist"]; yaw = math.degrees(math.atan2(P.chest_[1][0, 2], P.chest_[1][2, 2])); K = Coat(tor, (w[0], w[2])); y = w[1]; q = lambda l: [(yaw+a, y+h*P.k) for a, h in l]; ch = P.chest_
    out = [put("collarbones", ch[1], ch[0], [spl("collarbone", [(.022*P.k, .352*P.k, .062*P.k, .013), (.080*P.k, .362*P.k, .062*P.k, .012), (.150*P.k, .372*P.k, .020*P.k, .013)], c, .018, mirror="x")], blend=.015)]
    out += [K.press("breastbone", q([(0, .31), (0, .25), (0, .185)]), .016, c), K.press("belly_line", q([(0, .15), (0, .06), (0, -.03), (0, -.10)]), .014, c)]
    for sg in (1, -1): out += [K.press(f"pec_edge{sg}", q([(sg*8, .175), (sg*24, .170), (sg*42, .195), (sg*56, .24)]), .015, c), K.press(f"rib_edge{sg}", q([(sg*10, .125), (sg*24, .085), (sg*40, .02)]), .014, c), K.press(f"abs{sg}", q([(sg*3, .065), (sg*12, .068), (sg*22, .075)]), .012, c), K.press(f"abs_low{sg}", q([(sg*3, .0), (sg*12, .003), (sg*20, .010)]), .012, c)]
    out += [K.press("spine", q([(180, .32), (180, .2), (180, .08), (180, -.06)]), .020, c)]+[K.press(f"blade{sg}", q([(180+sg*16, .30), (180+sg*22, .22), (180+sg*36, .175)]), .016, c) for sg in (1, -1)]
    for sg in (1, -1): f, a = K.frame(yaw+sg*31, y+.225*P.k, -.004); out.append(ball("nipple", f, [.022, .022, .012], dark, rotate=a))
    f, a = K.frame(yaw, y-.045*P.k, .002); return out+[ball("navel", f, [.012, .020, .016], dark, rotate=a, mode="sub", blend=.006)]
def strands(K, n, y0, y1, c, r=(.011, .018), seed=1, arc=(0, 360), jit=.03, ts=(0, .3, .65, 1), drift=0, lift=.004, even=None):
    """Rolled flax strands or shredded bark hanging over a surface."""
    rng = np.random.default_rng(seed); out = []; full = arc[1]-arc[0] >= 360
    A = np.array([arc[0]+(arc[1]-arc[0])*i/(n if full else n-1) for i in range(n)])
    if even: t = np.linspace(*arc, 121); q, _ = K.at(t, even); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; A = np.interp((A-arc[0])/(arc[1]-arc[0])*l[-1], l, t)       # even spacing along the hem, not in angle
    for i, a in enumerate(A):
        e = y1+rng.uniform(-jit, jit); d = rng.uniform(-drift, drift)
        out.append(K.lay(f"strand{i}", [(a+d*t, y0+(e-y0)*t) for t in ts], list(r), c, lift=lift))
    return out
def feather_flat(l, w, c, tip, d=.012, t0=.62, quill=None):
    """A feather along +y from the origin, face to z."""
    k = [almond("vane", [0, l*.52, 0], w/2, l*.48, d, c), grp("tip", [almond("t", [0, l*.52, 0], w/2, l*.48, d*1.25, tip), box("upper", [0, l*(t0+.5), 0], [w*3, l, 1], tip, mode="intersect")])]
    return k+([rod("quill", (0, 0, 0), (0, l*.85, 0), d*.75, quill)] if quill else [])
BLK, RED, FLX, FLX_L, FLX_D, WHT, POU = "#2a2523", "#a63a2b", "#c9ab66", "#dcc78d", "#8d7440", "#e6ddc8", "#3f7a55"
MWOOD, MWOOD_D, BONE = "#7a4a2c", "#4a2a1a", "#dccfae"


# ---------------------------------------------------------------- Maori: haka
def warrior_haka():
    SK, HAIR, HD, INK = "#a86d49", "#1d1817", "#0c0a0a", "#33423f"
    P, G, al = pose_haka(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    fc = P.face(SK, eye_h=1.35, brow=1.7, jaw=1.12, nose_w=1.35, nose=.95, wide=1.03, cheeks=1.1, mouth=False, age=.35, eye="#2c1c14"); zm = P.zf(0, .17); H = head_coat(fc)
    lip = [(.108*math.cos(a), .158+.078*math.sin(a), P.zf(.108*math.cos(a)*.95, .158+.07*math.sin(a))+.006-.010*abs(math.cos(a)), .021) for a in np.linspace(0, 2*math.pi, 13)]
    ink = moko(P, H, [[(5, .655), (16, .690), (30, .700), (46, .675)], [(5, .705), (17, .745), (32, .755), (47, .725)], [(6, .760), (18, .800), (32, .808)],
                      coil(48, .385, .014, .066, 1.6, a0=.6), [(24, .345), (30, .290), (32, .215), (27, .130), (17, .070)], [(33, .300), (40, .220), (36, .125), (24, .045)], [(50, .265), (52, .190), (45, .110)]], INK, .0130)
    fc[0]["children"] += [ball("mouth", [0, .158, zm], [.200, .140, .20], "#3a1210", mode="sub"), spl("lips", lip, "#8d4f40", .008), *ink,
                          box("teeth", [0, .212, zm-.030], [.135, .034, .04], "#e8dfcc", round=.5), spl("tongue", [(0, .150, zm-.06, .050), (0, .142, zm+.030, .054), (0, .060, zm+.075, .054), (0, -.035, zm+.060, .046), (0, -.095, zm+.030, .026)], "#b4524c"), spl("tongue_line", [(0, .110, zm+.110, .010), (0, .040, zm+.133, .012), (0, -.040, zm+.108, .010)], "#8c3734", .006, mode="sub")]
    tor = P.torso(SK); skin = fc+P.neck(SK)+tor+mscl(P, tor, SK, "#7f4b33")
    for q in "LR":
        a = P.arm_tube(q); s0, e, wr = (P.J[j+q] for j in ("shoulder", "elbow", "wrist")); cr = -a.ref
        skin += [a.shape("arm"+q, SK, .03), ball("biceps"+q, R(s0+(e-s0)*.55+cr*.020), [.092, .100, .092], SK, blend=.05), ball("forearm"+q, R(e+(wr-e)*.24-cr*.004), [.098, .110, .098], SK, blend=.05), *P.leg(q, SK), *P.hand(q, SK), *P.foot(q, SK)]
        n, an = P.J["knee"+q], P.J["ankle"+q]; b = P.leg_tube(q).ref; skin += [ball("calf"+q, R(n+(an-n)*.32-b*.030), [.112, .19, .112], SK, blend=.05), ball("kneecap"+q, R(n+b*.030), [.080, .095, .070], SK, blend=.03)]
    # piupiu: every strand laid over a core that the thighs press out
    yb = o[1]+.085; core = lambda y, g: skirt("Core", FLX_D, (o[0], yb+.02, o[2], .165, .138), (o[0], y, o[2]+.03, .335+g, .250+g), folds=0, press=[P.leg_tube(q, .026).shape("thigh"+q, FLX_D) for q in "LR"], press_blend=.08)
    sk = core(.46, 0); K = Coat([core(.34, .02), *P.torso(FLX_D, .004, arms=False)], (o[0], o[2])); st = strands(K, 42, yb-.005, .405, FLX_L, r=(.0125, .0255), seed=3, jit=.022, even=.46)
    for i, s_ in enumerate(st): s_["points"] = [[*p] for p in s_["points"]]; s_["color"] = (FLX_L, FLX)[i % 2]
    bands = band_of("dyed_bands", st, .0035, [(.735, .800), (.600, .655), (.480, .530)], BLK)
    tb = [x for x in P.torso(BLK, .008, arms=False)]; belt = P.belt(tb, BLK, .095, .080, .014)
    dd = lambda c, dx: grp("f", [grp("t", [box("d", [dx, 0, 0], [.044, .044, 1.6], c, rotate=[0, 0, 45])])], repeat=lin(5, 1, 1, .122, 0, 0), at=R([o[0], o[1]+.095, o[2]]), rotate=[0, 6, 0])
    dia_ = [grp("diamonds"+n_, [dd(c, x), P.belt(tb, c, .095, .066, .019) | {"mode": "intersect"}]) for n_, c, x in (("_white", WHT, 0), ("_red", RED, .061))]
    # hair in a topknot, bone comb, huia feathers
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.040, line=.86, temple=.32, back=.20, part=None, strands=7)+[ball("topknot", [0, 1.075, -.20], [.27, .24, .27], HAIR, blend=.03), spl("wind", [(.135*math.sin(t), 1.045+.014*t, -.20+.135*math.cos(t), .012) for t in np.linspace(0, 6.6, 12)], HD, .006, mode="sub")]), P.brows(HAIR, 1.5, -1.2)]
    tie = P.headgrp("Topknot_tie", [cyl("tie", [0, .985, -.19], .115, .05, RED, round=.5, rotate=[-8, 0, 0])])
    comb = P.headgrp("Comb", [grp("comb", [box("head", [0, .17, 0], [.20, .16, .035], BONE, round=.3), box("teeth", [0, 0, 0], [.026, .26, .030], BONE, repeat=lin(4, 1, 1, .050)), cyl("eye", [0, .18, 0], .032, .2, BONE, axis="z", mode="sub")], at=[.10, 1.12, -.10], rotate=[10, 0, -28])])
    fe = [P.headgrp(f"Huia{i}", [grp("feather", feather_flat(1.02, .185, BLK, WHT, .030, .80, BLK), at=R([x, 1.05, -.27]), rotate=[-20, 0, z_])]) for i, (x, z_) in enumerate(((-.05, 14), (.03, -9)))]
    # taiaha: flat blade below, carved head with a tongue above, collar of feathers
    M = basis(al, V(.30, 0, 1)); lo = -.86
    wood = [put("Taiaha", M, G, [grp("blade", [lathe("blade", [0, lo+.3, 0], [[0, -.30], [.034, -.292], [.048, -.26], [.050, -.19], [.040, -.06], [.028, .10], [.0215, .26], [.021, .30]], MWOOD), box("flat", [0, lo+.3, 0], [.2, .7, .034], MWOOD, mode="intersect", round=.4)]), rod("shaft", (0, lo+.55, 0), (0, .66, 0), .0205, MWOOD),
             rod("collar", (0, .60, 0), (0, .635, 0), .032, MWOOD, round=.3), ball("upoko", [0, .69, 0], [.082, .110, .070], MWOOD, blend=.01), *[grp("eye", [cyl("ring", [0, 0, 0], .017, .012, MWOOD_D, axis="z"), cyl("pupil", [0, 0, .002], .010, .016, "#8fc0bd", axis="z")], at=[.019, .705, .031], mirror="x")],
             grp("arero", [almond("tongue", [0, .815, 0], .046, .105, .030, MWOOD), box("midrib", [0, .82, .016], [.009, .15, .010], MWOOD_D, mode="sub", mirror="z"), *[box(f"chev{i}", [.022, .795+.032*i, .016], [.05, .008, .010], MWOOD_D, mode="sub", rotate=[0, 0, 35], mirror="x") for i in range(3)]])])]
    tuft = [put("Tuft", M, G, [cyl("lash", [0, .575, 0], .028, .055, RED, round=.3), grp("white", [spl("hair", [(0, .585, .024, .013), (0, .540, .052, .015), (0, .470, .062, .010)], WHT)], repeat=rad(11, 0)), grp("under", [spl("hair", [(0, .565, .022, .013), (0, .50, .044, .014), (0, .425, .046, .010)], BLK)], repeat=rad(9, 0))])]
    # greenstone pendant on a cord, ear drop
    KT = Coat(tor+P.neck(SK), (w[0], w[2])); yw = 10; nb = P.on("chest", (0, .412, -.085)); pt = KT.at(yw, w[1]+.215, .012)[0][0]
    cord = [spl("neck_cord", [(*p, .010) for p in snap(SDF(tor+P.neck(SK)), [P.on("chest", v) for v in ((.0, .240, .13), (.040, .310, .10), (.075, .375, .04), (.066, .425, -.03), (0, .440, -.08), (-.066, .425, -.03), (-.075, .375, .04), (-.040, .310, .10), (-.0, .240, .13))], .005)], BLK)]
    f, a = KT.frame(yw, w[1]+.195, .012); pend = [grp("Pendant", [ball("drop", [0, -.012, 0], [.048, .085, .022], POU), ball("top", [0, .030, 0], [.024, .040, .020], POU, blend=.01), cyl("hollow", [.004, -.014, 0], .010, .1, POU, axis="z", mode="sub")], at=f, rotate=a), P.headgrp("Ear_drop", [ball("drop", [.325, .255, -.01], [.05, .17, .045], POU)])]
    save("maori/props/people/warrior_haka", C, "Mass: broad posed body in a deep stance, knees out, taiaha in the right fist, left hand raised and quivering, eyes wide, tongue out. Bare torso modelled with soft presses; face lines are grooves draped on the head. Piupiu: a core pressed out by the thighs, 42 strands laid over it, dyed bands = the strands a little bigger, clipped to three slabs. Added: woven waistband, topknot with comb and feathers, greenstone pendant. Not symmetric.",
         T("warrior", ["haka dancer", "maori warrior", "toa", "haka", "man with taiaha"], {"Skin": "skin", "Hair": "hair", "Flax": "flax", "Flax_dyed": {"material": "flax", "finish": ["painted"]}, "Wood": {"material": "lumber", "finish": ["carved"]}, "Feather": "feather", "Jade": "jade", "Bone": "bone"}, setting=["village", "battlefield"]),
         [L("Skin", skin, .55), L("Hair", hair, .7), L("Flax", [sk, *st], .8), L("Flax_dyed", [bands, belt, *dia_, tie, *cord], .85), L("Wood", wood, .5), L("Feather", [*fe, *tuft], .8), L("Jade", pend, .25), L("Bone", [comb], .5)])


# ---------------------------------------------------------------- Maori: feather cloak
def woman_cloak():
    from na02 import poly
    SK, HAIR, HD, INK, K1, K2, K3 = "#b57c57", "#1f1a19", "#0d0b0b", "#33423f", "#6b4128", "#3a2317", "#8a5c38"
    P, G, al = pose_cloak(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    fc = P.face(SK, eye_h=.95, brow=.7, nose_w=1.2, nose=.85, lips=1.15, lip="#6e4440", jaw=1.03, smile=.25, cheeks=1.05, eye="#2c1c14"); H = head_coat(fc)
    fc[0]["children"] += moko(P, H, [[(4, .135), (9, .112), (10, .080), (5, .050)], [(12, .140), (19, .112), (19, .070), (11, .030)], [(22, .150), (29, .125), (29, .085)]], INK, .0120)
    tor0 = P.torso(BLK, .008); skin = fc+P.neck(SK)+[P.arm_tube(q).shape("arm"+q, SK, .01) for q in "LR"]+P.hand("R", SK)+P.hand("L", SK)+P.foot("L", SK)+P.foot("R", SK)+[P.leg_tube(q).shape("leg"+q, SK, .02) for q in "LR"]
    chest = put("skin_neck", P.chest_[1], P.chest_[0], [ball("yoke", [0, .325*P.k, .012*P.k], [.250*P.k, .15*P.k, .155*P.k], SK)]); skin.append(chest | {"blend": .03})
    dress = [grp("Bodice", [*tor0, put("neckline", P.chest_[1], P.on("chest", (0, .400, .05)), [S("cylinder", "neckline", [0, 0, 0], [.25, .30, .27], BLK, axis="z", round=0)], mode="sub")])]
    # piupiu, only the front and the hem are seen
    core_ = lambda y, g: skirt("Core", FLX_D, (o[0], o[1]+.13, o[2], .150, .125), (o[0], y, o[2]+.03, .255+g, .215+g), folds=0); core = core_(.37, 0); KD = Coat([core_(.27, .02)], (o[0], o[2]))
    st = strands(KD, 14, o[1]+.10, .315, FLX_L, r=(.012, .021), seed=5, arc=(-48, 50), jit=.016); bands = band_of("dyed_bands", st, .0035, [(.80, .845), (.66, .705), (.52, .565), (.40, .44)], BLK)
    belt = P.belt(P.torso(BLK, .012, arms=False), RED, .105, .060, .012)
    # the cloak: shoulders and arms under one bell, cut open in front along a slanting line, hollow below
    sh = [x for x in P.torso(K2, .034, hips=False, bust=0) if x["name"] != "Waist"]; ar = [Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((0, .075), (.25, .086), (.5, .092), (.62, .080))]).shape("over_arm"+q, K2, .07) for q in "LR"]
    sk = skirt("Cloak", K2, (w[0], 1.36, w[2]-.015, .150, .120), (o[0], .20, o[2]-.02, .385, .315), folds=9, r=(.016, .064), ease=.75, seed=8, depth=.020, drift=4, blend=.035); sk["blend"] = .05
    op = [(.075, 1.250), (-.215, .900), (-.235, .05), (.20, .05)]
    cut = [poly("opening", op, 1.0, K2, at=[o[0], 0, .52+.0], mode="sub"), grp("inside", [oval_lathe("inside", [[.245, -.12], [.225, .2], [.185, .5], [.12, .8], [.07, .95]], .05, K2)], at=R([o[0], .19, o[2]-.02]), mode="sub"),
           put("neck_hole", P.chest_[1], P.on("chest", (0, .44, .035)), [ball("neck", [0, 0, 0], [.175, .22, .20], K2)], mode="sub")]
    solid = sh+ar+[sk]; cloak_ = solid+cut
    pin = lambda n, sz, c, nx, ny, px, py, ax, dx=0, dy=0: field_of_pins(n, "cylinder", sz, c, nx, ny, px, py, ax, at=(o[0]+(dx if ax == "z" else 0), .80+dy, o[2]+(dx if ax == "x" else 0)))
    lim = lambda m, c: box("mid", [o[0], .8, 0], [.50, 3, 3], c, mode=m)
    fe = lambda n, c, sz, dx, dy, g: grp(n, [grp("front", [pin("f", sz, c, 17, 9, .056, .124, "z", dx, dy), lim("intersect", c)]), grp("side", [pin("s", sz, c, 17, 9, .056, .124, "x", dx, dy), lim("sub", c)]), clip(solid, g, c), *cut])
    feathers = [fe("Feathers", K1, (.048, .165), 0, 0, .006), fe("Feathers_light", K3, (.036, .128), .028, .062, .0105)]
    C_ = Coat(solid, (o[0], o[2])); tufts = [C_.lay(f"tuft{i}", [(a, y+.05), (a+1, y), (a+2, y-.055)], [.010, .014, .010], WHT, lift=.007) for i, (a, y) in enumerate(((56, .98), (62, .62), (84, .84), (108, .50), (128, .92), (152, .60), (180, .80), (206, .52), (232, .86), (262, .60), (296, .92), (304, .50)))]
    hemc = lambda c, g: grp("clip", [grp("c", [*bigger([sk], g, c), *cut])], mode="intersect")
    border = [grp("border", [slabs("s", [(.19, .345)], BLK), hemc(BLK, .012)])]
    lm = lambda m, c: box("mid", [o[0], .268, 0], [.54, 1, 3], c, mode=m)
    dd = lambda ax, c, dx: grp("f", [grp("t", [box("d", [dx, 0, 0], [.060, .060, 1.6], c, rotate=[0, 0, 45])])], repeat=lin(7, 1, 1, .105, 0, 0), at=R([o[0], .268, o[2]]), rotate=[0, 0 if ax == "z" else 90, 0])
    pat = [grp("hem_"+n_, [grp("front", [dd("z", c, x), lm("intersect", c)]), grp("side", [dd("x", c, x), lm("sub", c)]), hemc(c, .0175)]) for n_, c, x in (("red", RED, 0),)]
    pat += [C_.lay(f"white_line{i}", [(a, y) for a in np.linspace(39, 314, 34)], .0105, WHT, lift=.010) for i, y in enumerate((.333, .212))]
    KE = SDF(solid)
    def edge(n, pts, r_, c, dx, lift=.004):
        q = []
        for x, y in pts: p, _ = KE.hits([[o[0]+x+dx, y, 1.2]], [[0, 0, -1]]); q.append((*(p[0]+V(0, 0, lift)), r_))
        return spl(n, q, c)
    lft = [(.080, 1.235), (.110, 1.02), (.140, .78), (.170, .52), (.196, .24)]; rgt = [(.055, 1.235), (-.075, 1.075), (-.205, .915), (-.225, .70), (-.23, .47), (-.238, .24)]
    border += [edge("edge_l", lft, .017, BLK, .012), edge("edge_r", rgt, .017, BLK, -.012)]; pat += [edge("line_l", lft, .0100, RED, .024, .013), edge("line_r", rgt, .0100, RED, -.024, .013)]
    collar = [spl("collar", [(*P.on("chest", (.088*math.sin(t), .372-.050*math.cos(t), -.020+.094*math.cos(t))), .020) for t in np.linspace(0, 2*math.pi, 13)], BLK)]
    tie = [spl(f"tie{i}", [(*P.on("chest", (.006, .325, .088)), .014), (*P.on("chest", (.006+x, .285, .112)), .012), (*P.on("chest", (.006+1.6*x, .215, .135)), .013)], FLX_L) for i, x in enumerate((.016, -.018))]
    # hair: long, over the back and one shoulder; woven headband; two huia feathers
    CB = Coat(solid, (o[0], o[2])); hl = []
    for i, (x, zz, az, y1) in enumerate(((-.27, -.08, 238, 1.06), (-.19, -.29, 214, 1.0), (-.065, -.38, 194, .97), (.065, -.38, 174, .96), (.19, -.29, 154, 1.0), (.27, -.08, 130, 1.06))):
        a = P.on("head", (x, .62, zz)); b = P.on("head", (x*1.16, .24, zz*1.06)); f = [CB.at(az, y, .012)[0][0] for y in (1.30, (1.30+y1)/2, y1)]
        hl.append(spl(f"fall{i}", [(*a, .030), (*b, .040), (*f[0], .042), (*f[1], .038), (*f[2], .014)], HAIR, .035))
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.045, line=.85, temple=.30, back=.02, part=.02, strands=7)), *hl, P.brows(HAIR, .8)]
    hb = [P.headgrp("Headband", [grp("band", [x for x in bigger(hair_cap(BLK, BLK, grow=.045, strands=0, part=None)[:1], .022)]+[box("slab", [0, .785, 0], [2, .085, 2], BLK, mode="intersect", rotate=[8, 0, 0])])])]
    hb2 = [P.headgrp("Headband_red", [grp("d", [grp("f", [grp("t", [box("d", [0, 0, .5], [.060, .060, .9], RED, rotate=[0, 0, 45])])], at=[0, .785, -.08], repeat=rad(16, 0), rotate=[8, 0, 0]), grp("clip", bigger(hair_cap(RED, RED, grow=.045, strands=0, part=None)[:1], .032), mode="intersect")])])]
    huia = [P.headgrp(f"Huia{i}", [grp("feather", feather_flat(.98, .19, BLK, WHT, .030, .80, BLK), at=R([x, .82, -.36]), rotate=[-14, yy, z_])]) for i, (x, z_, yy) in enumerate(((.10, -9, 10), (.0, 13, 10)))]
    # greenstone: mere, ear drops, pendant
    M = basis(al, V(.75, 0, 1)); mere = [put("Mere", M, G, [grp("blade", [lathe("blade", [0, .17, 0], [[.0165, -.24], [.017, -.12], [.021, -.06], [.040, .02], [.051, .10], [.048, .16], [.030, .205], [0, .222]], POU), box("flat", [0, .17, 0], [.2, .6, .030], POU, mode="intersect", round=.5)]), cyl("knob", [0, -.072, 0], .023, .030, POU, round=.4), cyl("ring", [0, -.050, 0], .019, .008, "#2c5a3d", mode="seam", blend=.004)])]
    KT = Coat([dress[0], chest], (w[0], w[2])); f, a = KT.frame(12, w[1]+.235, .012); mere += [grp("Pendant", [ball("drop", [0, -.005, 0], [.040, .078, .020], POU)], at=f, rotate=a), P.headgrp("Ear_drops", [ball("drop", [.320, .235, .0], [.05, .19, .045], POU, mirror="x")])]
    cord = [spl("neck_cord", [(*p, .010) for p in snap(SDF([dress[0], chest]+P.neck(SK)), [P.on("chest", v) for v in ((.004, .262, .12), (.045, .325, .09), (.072, .385, .02), (0, .415, -.07), (-.072, .385, .02), (-.045, .325, .09), (-.004, .262, .12))], .004)], BLK)]
    save("maori/props/people/woman_cloak", C, "Mass: posed body, weight on the right leg, head turned, left hand holding the cloak together, greenstone mere in the right. Cloak: shoulders, arms and one bell with 9 folds, cut open along a slanting front and hollow inside; feathers = offset grids of pins clipped to its skin, seen from the front and the sides. Patterned border = bands and diamonds clipped to the same bell. Added: strand skirt, headband, feathers, ear drops, chin lines. Not symmetric.",
         T("woman", ["maori woman", "feather cloak", "wahine", "chieftainess", "kahu huruhuru"], {"Skin": "skin", "Hair": "hair", "Feather_cloak": {"material": "feather", "hollow": True}, "Feather_huia": "feather", "Flax": "flax", "Flax_dyed": {"material": "flax", "finish": ["painted"]}, "Flax_pattern": {"material": "flax", "finish": ["painted"]}, "Jade": "jade"}, setting=["village"]),
         [L("Skin", skin, .55), L("Hair", hair, .6), L("Feather_cloak", [*cloak_, *feathers, *tufts], .85), L("Feather_huia", huia, .8), L("Flax", [core, *st, *tie], .8), L("Flax_dyed", [*dress, bands, *border, *collar, *hb, *cord], .85), L("Flax_pattern", [*pat, *hb2, belt], .85), L("Jade", mere, .25)])


# ---------------------------------------------------------------- Plains warrior
HIDE, HIDE_L, HIDE_D, BLUE, CRM = "#c99a62", "#dcb983", "#8f6238", "#2f6f9f", "#ece2cc"
def warrior_plains():
    SK, HAIR, HD, STEEL = "#a4633f", "#1c1816", "#0c0a0a", "#a9afb5"
    P, G, HB, ab = pose_plains(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    skin = P.face(SK, age=.65, nose=1.25, nose_w=1.05, brow=1.2, jaw=1.06, cheeks=1.25, lip="#8a4f3c", eye="#2a1a12", eye_h=.78)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    H = head_coat(skin); skin[0]["children"] += [H.lay(f"paint{i}", [(a, y) for a, y in l], .020, "#a5342a", lift=-.006, mirror="x") for i, l in enumerate(([(36, .375), (54, .355), (70, .345)], [(38, .305), (54, .285), (68, .275)]))]
    # hide shirt to mid thigh, leggings, breechclout
    tor = P.torso(HIDE, .020); sl = {q: P.arm_tube(q, 0, r=[.064, .070, .064, .060, .050]) for q in "LR"}
    sk = skirt("Shirt_skirt", HIDE, (o[0], 1.12, o[2], .185, .150), (o[0], .70, o[2]+.01, .255, .205), folds=8, r=(.016, .044), depth=.012, seed=6, press=[P.leg_tube(q, .030).shape("thigh"+q, HIDE) for q in "LR"], press_blend=.06); sk["blend"] = .03
    shirt = tor+[sl[q].shape("sleeve"+q, HIDE, .03) for q in "LR"]+[sk]+[sl[q].ring(f"crease{q}{i}", u, .012, HIDE, a0=90+30*i, a1=270+30*i, slant=(.05, -.05)[i % 2], fade=True) for q in "LR" for i, u in enumerate((.42, .56))]
    fr = []; rng = np.random.default_rng(4)
    for q in "LR":
        for i, u in enumerate(np.linspace(.32, .93, 8)): p, n = sl[q].on(u, 0, -.006); m = 1 if q == "L" else -1; d = V(n[0]*.5, -.6, n[2]*.5); L_ = rng.uniform(.10, .135); fr.append(spl(f"fringe{q}{i}", [(*p, .010), (*(p+n*.022+V(0, -.25*L_, 0)), .010), (*(p+n*.026+V(0, -L_, 0)), .010)], HIDE_L))
    KS = Coat([*tor, sk], (o[0], o[2])); KS2 = Coat([{**sk, "children": [x for x in sk["children"] if x["name"] not in ("hem", "inside")]}], (o[0], o[2]))
    for i in range(18): a = 20*i+9; p = KS.at(a, .715, -.004)[0][0]; e = p+V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))*.012; fr.append(spl(f"hem_fringe{i}", [(*p, .011), (*(e-V(0, .06, 0)), .011), (*(e-V(0, .105+.02*(i % 3), 0)), .010)], HIDE_L))
    lg = {q: Tube([P.leg_tube(q, .024).at(u) for u in (.10, .30, .50, .72, .95)], P.leg_tube(q).ref) for q in "LR"}; legs = [lg[q].shape("legging"+q, HIDE_D) for q in "LR"]
    for q, m in (("L", 1), ("R", -1)):
        for i, u in enumerate(np.linspace(.54, .93, 5)): p, n = lg[q].on(u, 90, -.004); n2 = n if n[0]*m > 0 else lg[q].on(u, -90)[1]; p = lg[q].on(u, 90 if n[0]*m > 0 else -90, -.004)[0]; fr.append(spl(f"leg_fringe{q}{i}", [(*p, .011), (*(p+n2*.030+V(0, -.03, 0)), .010), (*(p+n2*.036+V(0, -.09, 0)), .010)], HIDE_D))
    # beadwork: strips over the shoulders and down the sleeves, neck flap
    ch = P.frame("chest"); T1 = P.torso(CRM, .020, arms=False, hips=False)
    strip = lambda c, kids, g: grp("beads", [grp("form", kids, **ch), clip(T1, g, c)])
    bead = [strip(CRM, [box("strip", [.140, .22, 0], [.062, .50, 2], CRM, mirror="x"), box("flap", [0, .29, .5], [.085, .085, 1], CRM, rotate=[0, 0, 45])], .007)]
    bead2 = [strip(BLUE, [grp("blocks", [box("b", [.140, 0, 0], [.063, .034, 2], BLUE, mirror="x")], at=[0, .20, 0], repeat=lin(1, 4, 1, 0, .105, 0)), grp("reds", [box("b", [.140, 0, 0], [.063, .018, 2], RED, mirror="x")], at=[0, .20, 0], repeat=lin(1, 5, 1, 0, .105, 0)), box("flap2", [0, .29, .5], [.048, .048, 1], RED, rotate=[0, 0, 45])], .011)]
    for q in "LR":
        m = 1 if q == "L" else -1; az = max(range(0, 360, 6), key=lambda z_: sl[q].on(.5, z_)[1]@V(m*.8, .15, .55)); s_ = lambda n, u0, u1, r_, c, l: spl(n, [(*sl[q].on(u, az, l)[0], r_) for u in np.linspace(u0, u1, 5 if u1-u0 > .3 else 3)], c)
        bead += [s_("sleeve_strip"+q, .10, .95, .026, CRM, -.017)]; bead2 += [s_(f"block{q}{i}", u, u+.05, .025, (BLUE, RED)[i % 2], -.012) for i, u in enumerate((.18, .34, .50, .66, .82))]
    # belt, knife, breechclout
    belt = [P.belt(P.torso("#5c3a20", .022, arms=False), "#5c3a20", .100, .050, .016)]; KB = Coat([*tor, sk], (o[0], o[2]))
    cl = []
    for nm, az in (("front", 6), ("back", 186)):
        a = math.radians(az); n = V(math.sin(a), 0, math.cos(a)); x = V(math.cos(a), 0, -math.sin(a)); p = [KB.at(az, .74, -.03)[0][0], KB.at(az, .71, .0)[0][0]+V(0, -.10, 0), KB.at(az, .71, .004)[0][0]+V(0, -.27, 0)]
        u = unit(p[0]-p[2]); M_ = np.column_stack([np.cross(u, n), u, np.cross(np.cross(u, n), u)]); mid = (p[1]+p[2])/2
        cl += [put("clout_"+nm, M_, mid, [box("panel", [0, .06, 0], [.205, .33, .026], "#9d352b", round=.6), box("edge", [0, -.085, 0], [.209, .024, .034], BLUE, round=.4), box("line", [0, -.050, 0], [.207, .012, .032], CRM, round=.4), spl("pull", [(.03, .15, .016, .011), (.035, .05, .017, .015), (.04, -.04, .016, .011)], "#9d352b", .012), spl("pull2", [(-.045, .13, .016, .011), (-.05, .02, .017, .014), (-.05, -.04, .016, .010)], "#9d352b", .012)])]
    f, a = KB.frame(-40, 1.00, .024); kn = [grp("Knife", [box("sheath", [0, -.09, 0], [.060, .23, .030], HIDE_D, round=.5), box("handle", [0, .075, 0], [.030, .12, .028], "#6d4427", round=.6)], at=f, rotate=a)]; bead2 += [grp("Sheath_beads", [box("b", [0, -.02, .012], [.064, .045, .022], BLUE, round=.2), box("b2", [0, -.065, .012], [.062, .022, .022], CRM, round=.2)], at=f, rotate=a)]
    shoes = []
    for q in "LR":
        a, b = P.shoe(q, HIDE, HIDE_D, shaft=(.90, .026)); shoes += a+b; of, Mf = P.foot_[q]; bead += [put("moc"+q, Mf, of, [grp("vamp", [cyl("disc", [0, .1, .105], .036, .3, CRM), cyl("dot", [0, .1, .105], .018, .31, RED), grp("c", [ball("b", [0, .070, .060], [.100, .094, .150], CRM), ball("b2", [0, .046, .125], [.100, .088, .150], CRM)], mode="intersect")])])]
    # choker, braids wrapped in red cloth
    NK = SDF(tor+P.neck(SK)); neck = [spl("choker", [(*p, .016) for p in snap(NK, [P.on("chest", (.075*math.sin(t), .402-.030*math.cos(t), -.018+.080*math.cos(t))) for t in np.linspace(0, 2*math.pi, 13)], .004)], BONE)]
    f, a = KB.frame(14, w[1]+.262, .010); neck += [grp("disc", [cyl("shell", [0, 0, 0], .036, .016, BONE, axis="z", round=.3), cyl("dot", [0, 0, .006], .012, .012, BLUE, axis="z")], at=f, rotate=a)]
    br, wrapc = [], []
    for sg in (1, -1):
        a = P.on("head", (sg*.300, .34, .02)); b = P.on("head", (sg*.355, .10, .12)); q = [a, b]+[KB.at(14+sg*x, y, .022)[0][0] for x, y in ((36, 1.36), (25, 1.24), (20, 1.10))]
        br.append(plait(f"braid{sg}", [(*p, 1) for p in q[:4]], .025, 2.4, HAIR)); e = q[3]*.55+q[4]*.45; wrapc.append(Tube([(*(q[2]*.4+q[3]*.6), .026), (*q[3], .025), (*q[4], .021)]).shape(f"braid_wrap{sg}", "#a5342a")); br.append(spl("tip", [(*q[4], .017), (*(KB.at(14+sg*19, 1.03, .018)[0][0]), .010)], HAIR))
    hair = [P.headgrp("Hair", [ball("cap", [0, .60, -.10], [.70, .72, .84], HAIR), ball("face_cut", [0, .40, .43], [.66, .82, .60], HAIR, mode="sub"), box("low", [0, -.30, 0], [2, 1, 2], HAIR, mode="sub", blend=.03), spl("side", [(.27, .60, .10, .050), (.315, .44, .04, .058), (.31, .32, .02, .050)], HAIR, .03, mirror="x")]), *br, P.brows(HAIR, .9)]
    # feather bonnet: a ring that runs from brow to nape, 22 feathers standing out of it
    Z = dict(at=[0, .575, -.06], rotate=[-30, 0, 0]); n = 13; R0 = .455
    fan = lambda nm, kids: P.headgrp(nm, [grp("ring", [grp("one"+str(i), [grp("lean", kids(l), at=[0, .02, R0], rotate=[le, 0, 0])], repeat=rad(n, 0), rotate=[0, i*180/n, 0]) for i, (l, le) in enumerate(((1.0, 33), (.93, 41)))], **Z)])
    vane = lambda l: [grp("v", [almond("vane", [0, .76*l, 0], .150, .68*l, .052, CRM), box("upper", [0, .26*l, 0], [1, 2.1*l, 1], CRM, mode="intersect")]), ball("down", [0, .20, .02], [.15, .22, .12], "#f3ecdc")]
    tip = lambda l: [grp("tip", [almond("t", [0, .76*l, 0], .150, .68*l, .064, "#2b2422"), box("upper", [0, 1.21*l, 0], [1, .27*l, 1], "#2b2422", mode="intersect")]), rod("quill", (0, .1, 0), (0, 1.2*l, 0), .031, "#8a6b45")]
    bon = [fan("Bonnet", vane)]; bont = [fan("Bonnet_tips", tip)]; bonr = [fan("Bonnet_wraps", lambda l: [rod("wrap", (0, -.02, 0), (0, .14, 0), .050, RED, round=.3)])]
    cap = [P.headgrp("Bonnet_cap", [grp("cap", [ball("c", [0, .665, -.08], [.76, .80, .90], HIDE), grp("above", [box("a", [0, 1, 0], [3, 2, 3], HIDE)], mode="intersect", **Z)])])]
    zig = lambda c, dx, s_: grp("dia", [grp("t", [box("d", [0, 0, R0+.02], [s_, s_, .06], c, rotate=[0, 0, 45])])], repeat=rad(14, 0), rotate=[0, dx, 0])
    bead += [P.headgrp("Brow_band", [grp("band", [cyl("o", [0, 0, 0], R0+.030, .125, CRM, round=.15), cyl("i", [0, 0, 0], R0-.05, 1, CRM, mode="sub")], **Z)])]; bead2 += [P.headgrp("Brow_beads", [grp("band", [zig(BLUE, 0, .070), zig(RED, 180/14, .044)], **Z)]), P.headgrp("Rosettes", [grp("ros", [cyl("a", [0, 0, 0], .085, .05, BLUE, axis="x", round=.2), cyl("b", [.012, 0, 0], .052, .05, CRM, axis="x", round=.2), cyl("c", [.024, 0, 0], .024, .05, RED, axis="x", round=.2)], at=[.475, .515, .10], rotate=[0, -14, 0], mirror="x")])]
    erm = [P.headgrp("Ermine", [spl(f"tail{i}", [(.465, .47, .10+.05*i, .030), (.475, .25, .11+.06*i, .042), (.46+.02*i, .0-.05*i, .13+.06*i, .038), (.455+.02*i, -.14-.05*i, .14+.06*i, .016)], "#f0e8d8", mirror="x") for i in range(2)])]
    # lance
    sp = lambda y: (G[0], y, G[2]); lance = [rod("shaft", sp(0), sp(2.02), .0185, "#7d5230", round=.2)]
    head = [grp("Lance_head", [almond("leaf", [0, .02, 0], .042, .17, .022, STEEL), box("ridge", [0, .02, .008], [.010, .27, .010], "#d4d9dd", mirror="z")], at=R(sp(2.15)), rotate=[0, 25, 0])]
    wr = [rod(f"wrap{i}", sp(a), sp(b), r_, c, round=.25) for i, (a, b, r_, c) in enumerate(((1.88, 2.05, .026, RED), (1.42, 1.48, .024, RED), (.82, 1.04, .0225, HIDE_D)))]; wr += [rod("bead_ring", sp(1.86), sp(1.885), .031, BLUE, round=.4)]
    lf, lt_ = [], []
    for i, (x, y, r_) in enumerate(((-.030, 1.87, 172), (-.018, 1.76, 188), (-.030, 1.64, 172))):
        ff = feather_flat(.30, .062, CRM, "#2b2422", .015, .60); M_ = dict(at=R([G[0]+x, y, G[2]+.010]), rotate=[0, 30, r_]); lf.append(grp(f"Lance_feather{i}", ff[:1], **M_)); lt_.append(grp(f"Lance_tip{i}", ff[1:], **M_)); wr.append(ball(f"knot{i}", R([G[0]+x*.6, y+.004, G[2]+.006]), [.040, .030, .036], RED))
    # bow and two arrows in the left hand
    BM = basis(ab, V(0, 1, 0)); by = lambda y, z: HB+BM@V(0, y, z)
    bow = [spl("bow", [(*by(y, z), r_) for y, z, r_ in ((-.56, -.070, .010), (-.50, -.118, .012), (-.36, -.085, .0155), (-.18, -.018, .0185), (0, .0, .0195), (.18, -.018, .0185), (.36, -.085, .0155), (.50, -.118, .012), (.56, -.070, .010))], "#6d3f22")]
    string = [spl("string", [(*by(-.505, -.118), .010), (*by(0, -.120), .010), (*by(.505, -.118), .010)], "#d8c69c")]; string += [spl(f"bind{i}", [(*by(y-.03, z), .0215), (*by(y+.03, z), .0215)], "#d8c69c") for i, (y, z) in enumerate(((.30, -.058), (-.30, -.058)))]
    save("native_american/props/people/warrior_plains", C, "Mass: upright posed body, weight on the left leg, lance planted in the right hand, bow lowered in the left. Bonnet: two feathers, each repeated 13 times round a tilted ring from brow to nape, so it stands in front and sweeps back. Shirt: torso, sleeves and a short skirt; beaded strips are blocks clipped to the shirt's own skin. Added: fringe, leggings, breechclout, wrapped braids, ermine drops, moccasins. Not symmetric.",
         T("warrior", ["plains warrior", "native american chief", "war bonnet", "lakota warrior", "man with lance"], {"Skin": "skin", "Hair": "hair", "Hide": "leather", "Beads": "glass", "Beads_color": "glass", "Cloth": "wool", "Feather": "feather", "Feather_tips": "feather", "Fur": "fur", "Bone": "bone", "Wood": "lumber", "Steel": "steel", "Sinew": "sinew"}, setting=["village", "battlefield"]),
         [L("Skin", skin, .55), L("Hair", hair, .6), L("Hide", [*shirt, *fr, *legs, *belt, *kn, *shoes, *cap], .85), L("Beads", bead, .45), L("Beads_color", bead2, .45), L("Cloth", [*cl, *wrapc, *wr, *bonr], .85), L("Feather", [*bon, *lf], .8), L("Feather_tips", [*bont, *lt_], .8), L("Fur", erm, .95), L("Bone", neck, .5), L("Wood", [*lance, *bow], .55), L("Steel", head, .3, 1), L("Sinew", string, .8)])


# ---------------------------------------------------------------- weaver at her loom
def seat_skirt(P, c, r, fills, grow=.03, floor=.0, end=1):
    """Cloth over folded legs: hips, both legs as wide tubes and a few filling masses, one blended whole, flat on the ground."""
    hips = [x for x in P.torso(c, grow, arms=False) if x["name"] in ("Pelvis", "Waist")]
    return [grp("Skirt", [*hips, *[Tube([P.leg_tube(q, 0, r=r).at(u) for u in (0, .22, .5, .68, .85*end, end)] if end < 1 else P.leg_tube(q, 0, r=r).p).shape("over_leg"+q, c, .06) for q in "LR"], *[{**f, "blend": f["blend"] or .08} for f in fills], box("floor", [0, floor+1, 0], [4, 2, 4], c, mode="intersect")])]
def woman_weaver():
    SK, HAIR, HD, BL, SKT, WARP, SILV, TURQ, YARN, LW, LW_D = "#a9704b", "#4a4442", "#2b2726", "#6b2745", "#2f4668", "#e4dac2", "#c3c8cc", "#3fa7a0", "#efe6d2", "#8a6240", "#5f4029"
    P, W, g, al = pose_weaver(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    skin = P.face(SK, age=.55, nose=1.05, nose_w=1.1, cheeks=1.2, lip="#94584a", eye="#2a1a12", smile=.35, eye_h=.85)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)
    # velvet blouse
    tor = P.torso(BL, .014); sl = {q: P.arm_tube(q, 0, r=[.052, .058, .058, .056, .040], sag=.012) for q in "LR"}
    blouse = tor+[sl[q].shape("sleeve"+q, BL, .03) for q in "LR"]+[sl[q].ring(f"crease{q}{i}", u, .012, BL, a0=80+30*i, a1=270+30*i, slant=(.05, -.05)[i % 2], fade=True) for q in "LR" for i, u in enumerate((.40, .52, .64))]
    KT = Coat(tor, (w[0], w[2])); az = 114; blouse += [KT.fold(f"back_fold{i}", [(az+a, w[1]+.22), (az+b, w[1]+.10), (az+c_, w[1]+.0)], .016, BL) for i, (a, b, c_) in enumerate(((168, 172, 176), (196, 190, 186), (72, 66, 58), (-70, -64, -58)))]
    # skirt spread over the folded legs
    b = lambda n, x, y, z, s, **k: ball(n, R(W(x, y, z)), s, SKT, rotate=[0, 122, 0], blend=k.pop("blend", .08))
    sk = seat_skirt(P, SKT, [.115, .110, .090, .080, .070], [b("lap", 0, .13, .17, [.34, .22, .44]), b("back", 0, .08, -.10, [.46, .24, .36]), b("spread", 0, .02, .06, [.62, .12, .76])])
    KS = Coat(sk, tuple(W(0, 0, .06)[[0, 2]])); rng = np.random.default_rng(3); fo = []
    for i in range(17):
        a = 122+360*(i+.5)/17+rng.uniform(-5, 5); fo.append(KS.lay(f"fold{i}", [(a, .012), (a+rng.uniform(-4, 4), .075), (a+rng.uniform(-6, 6), rng.uniform(.13, .19))], [.030, .024, .010], SKT, lift=[-.006, -.012, -.008], blend=.022))
    skirt_ = [grp("Skirt", [*sk[0]["children"][:-1], *fo, sk[0]["children"][-1]])]
    rib = [band_of("ribbons", skirt_, .006, [(.030, .046), (.068, .080)], "#d9a53f")]
    # silver and turquoise
    belt = [P.belt(P.torso(LW_D, .030, arms=False), LW_D, .105, .048, .010)]; KB = Coat(P.torso(LW_D, .030, arms=False), (o[0], o[2])); sil, tq = [], []
    for i, a in enumerate(range(0, 360, 45)):
        f, r_ = KB.frame(122+a, o[1]+.100, .014); sil.append(grp(f"concho{i}", [S("cylinder", "disc", [0, 0, 0], [.066, .016, .052], SILV, axis="z", round=.4), S("cylinder", "rim", [0, 0, .006], [.044, .012, .034], SILV, axis="z", round=.4)], at=f, rotate=r_)); tq.append(ball(f"stone{i}", f, [.020, .017, .040], TURQ, rotate=r_))
    NK = SDF(tor+P.neck(SK)); np_ = snap(NK, [P.on("chest", (.088*math.sin(t), .300-.060*math.cos(t)+.045*max(0, -math.cos(t))-.050*max(0, math.cos(t))**2, -.022+.125*math.cos(t))) for t in np.linspace(0, 2*math.pi, 49)], .009)
    nl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np_, axis=0), axis=1))]; nl = np.column_stack([np.interp(np.linspace(0, nl[-1], 25)[:-1], nl, np_[:, i]) for i in range(3)]); tq += [ball(f"bead{i}", R(p), .029, TURQ) for i, p in enumerate(nl)]
    pf = basis(V(0, 1, 0), P.chest_[1][:, 2]); sil += [put("naja", pf, nl[0]+V(0, -.038, 0)+P.chest_[1][:, 2]*.006, [cyl("o", [0, 0, 0], .034, .018, SILV, axis="z", round=.3), cyl("i", [0, -.008, 0], .020, .1, SILV, axis="z", mode="sub"), box("gap", [0, -.034, 0], [.022, .03, .1], SILV, mode="sub")])]
    for q in "LR": t_ = P.arm_tube(q); sil.append(t_.band("cuff"+q, .945, .032, .012, SILV, round=.3)); p, n = t_.on(.945, 0, .010); tq.append(ball("cuff_stone"+q, R(p), .030, TURQ))
    tq += [P.headgrp("Ear_drops", [ball("drop", [.320, .275, .0], [.05, .13, .05], TURQ, mirror="x")])]
    # hair in the wrapped knot at the nape
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.042, line=.86, temple=.33, back=.16, part=None, strands=8)+[ball("bun_top", [0, .50, -.52], [.30, .24, .20], HAIR, blend=.02), ball("bun_low", [0, .20, -.50], [.28, .24, .20], HAIR, blend=.02), rod("bun_core", (0, .25, -.51), (0, .45, -.52), .070, HAIR)]), P.brows(HAIR, .7)]
    wrapw = [P.headgrp("Bun_yarn", [S("cylinder", "yarn", [0, .355, -.515], [.200, .105, .180], YARN, round=.4), S("cylinder", "groove", [0, .355, -.515], [.3, .012, .3], "#b9ac90", mode="seam", blend=.008), *[spl(f"end{i}", [(x, .33, -.61, .022), (x*1.7, .24, -.635, .020), (x*2.1, .13, -.62, .022)], YARN) for i, x in enumerate((.03, -.03))]])]
    # loom: two posts on feet, beams, warp, half a rug
    zc = -.255; X = .575; cx = .06; at = lambda x, y, z=0: (cx+x, y, zc+z)
    loom = [spl(f"post{i}", [(*at(sg*X, -.0), .038), (*at(sg*(X+.008), .55), .036), (*at(sg*(X-.006), 1.05), .034), (*at(sg*X, 1.52), .031)], LW) for i, sg in enumerate((1, -1))]
    loom = [grp("posts", loom+[box("ground", [0, 1, 0], [4, 2, 4], LW, mode="intersect")]), rod("top_beam", at(-X-.09, 1.40), at(X+.09, 1.41), .032, LW, round=.25), rod("low_beam", at(-X-.07, .095, .0), at(X+.07, .095, .0), .032, LW, round=.25), *[grp(f"foot{i}", [box("foot", list(at(sg*X, .030)), [.085, .060, .46], LW_D, round=.25)]) for i, sg in enumerate((1, -1))]]
    loom += [rod("warp_beam", at(-.45, 1.255), at(.45, 1.255), .022, LW_D, round=.3), rod("heddle", at(-.47, .935, .050), at(.47, .935, .050), .0155, LW_D, round=.4), rod("shed", at(-.45, 1.03, .012), at(.45, 1.03, .012), .018, LW, round=.4)]
    rope = [grp(f"lash{i}", [rod("a", at(sg*X-.052, y-.030, .0), at(sg*X+.052, y+.030, .0), .048, "#b0905c", round=.5), rod("b", at(sg*X-.052, y+.030, .0), at(sg*X+.052, y-.030, .0), .0475, "#a08150", round=.5)]) for i, (sg, y) in enumerate(((1, 1.405), (-1, 1.405), (1, .095), (-1, .095)))]
    rope += [spl("beam_cord", [(*at(-.45+.9*i/12, 1.255+.026 if i % 2 else 1.40-.012, .030 if i % 2 else .036), .011) for i in range(13)], "#c4a873", curvature=0)]
    ny = 15; warp = [grp("warp", [cyl("string", [0, .69, 0], .0078, 1.16, WARP, repeat=lin(ny, 1, 1, .058, 0, 0))], at=[cx, 0, zc])]
    warp += [grp("heddle_loops", [cyl("loop", [0, 0, 0], .021, .012, YARN, axis="x", repeat=lin(ny//2+1, 1, 1, .116, 0, 0))], at=list(at(0, .935, .046)))]
    # rug: stripes and stepped diamonds, the edge still climbing on one side
    B0, B1, RD, GR = "#241f1f", "#ece2cc", "#a3352b", "#8b857c"; T0 = .13; WR = .84; rug = []
    y = T0
    for i, (h, c) in enumerate(((.035, B0), (.030, B1), (.035, RD), (.022, B0), (.022, B1), (.235, RD), (.022, B1), (.022, B0), (.035, GR), (.030, B1), (.030, B0))): rug.append(box(f"stripe{i}", [0, y+h/2, 0], [WR, h+.001, .030], c)); y += h
    top = y; rug += [box("step_a", [-.26, top+.020, 0], [.32, .042, .030], RD), box("step_b", [-.31, top+.055, 0], [.22, .032, .030], RD), box("step_c", [-.35, top+.083, 0], [.14, .028, .030], B1)]
    ym = T0+.144+.1175
    for j, (c, ws) in enumerate(((B1, (.05, .11, .17, .11, .05)), (B0, (.0, .05, .10, .05, .0)))): rug += [grp(f"steps{j}{k}", [box("s", [0, ym+(k-2)*.038, 0], [wd, .0385, .036+.004*j], c, repeat=lin(3, 1, 1, .27, 0, 0))]) for k, wd in enumerate(ws) if wd]
    rug += [grp("half", [box("s", [WR/2-.02, ym, 0], [.04, .11, .036], B1, mirror="x")])]
    rug = [grp("Rug", rug, at=[cx, 0, zc]), grp("selvedge", [spl("cord", [(WR/2, T0, 0, .017), (WR/2, .4, 0, .017), (WR/2, top-.005, 0, .017)], RD, mirror="x")], at=[cx, 0, zc])]
    # yarn: a strand from the fell to her hand, three balls beside her
    hl = V(P.hand_["L"][0])+P.hand_["L"][1]@V(0, .85, .14)*P.hand_["L"][2]
    balls = [(V(.20, .062, .10), .062, RD, 20), (V(.335, .052, .03), .052, YARN, -40), (V(.265, .050, .215), .050, "#3b3433", 70)]
    yarn = [grp(f"ball{i}", [ball("b", [0, 0, 0], 2*r_, c), *[grp(f"turns{k}", [cyl("groove", [0, 0, 0], r_*1.2, .005, c, repeat=lin(1, 5, 1, 0, r_*.30, 0))], rotate=[a+70*k, 0, a*1.3+40*k], mode="seam", blend=.005) for k in range(1)]], at=R(p), rotate=[a, 0, a]) for i, (p, r_, c, a) in enumerate(balls)]
    yarn += [spl("strand", [(*at(-.13, top+.02, .022), .010), (*(hl+V(.0, -.012, .0)), .010), (*(hl+V(.09, -.12, .06)), .010), (.12, .30, .02, .010), (.17, .13, .06, .010), (.20, .115, .10, .010)], RD), spl("tail", [(.335, .02, .07, .010), (.40, .010, .12, .010), (.36, .010, .19, .010), (.27, .012, .20, .010)], YARN), spl("tail2", [(.20, .02, .15, .010), (.13, .010, .20, .010), (.02, .012, .20, .010)], RD)]
    # weaving comb in the right hand
    M = basis(al, V(1, 0, .8)); comb = [put("Comb", M, g, [box("handle", [0, 0, 0], [.032, .17, .030], "#a0703f", round=.7), box("head", [0, .115, 0], [.090, .075, .024], "#a0703f", round=.3), box("tines", [0, .175, 0], [.0125, .085, .020], "#a0703f", round=.3, repeat=lin(4, 1, 1, .0245, 0, 0))])]
    save("native_american/props/people/woman_weaver", C, "Mass: a kneeling posed body, seated on her heels at one end of an upright loom, one hand at the edge of the cloth, the comb in the other. Skirt: hips, legs and three masses blended to one spread cloth cut flat by the ground, with folds laid over it. Loom: posts on feet, lashed beams, one warp string repeated, rug = stripes with stepped diamonds, its working edge stepped. Added: wrapped hair knot, concho belt, turquoise, yarn balls. Not symmetric.",
         T("weaver", ["navajo weaver", "woman weaving", "loom", "rug weaver", "native american woman"], {"Skin": "skin", "Hair": "hair", "Cloth_blouse": "cotton", "Cloth_skirt": "cotton", "Cloth_ribbon": "cotton", "Leather": "leather", "Silver": "silver", "Turquoise": "turquoise", "Wood": "lumber", "Rope": "rope", "Wool_warp": "wool", "Wool_rug": "wool", "Wool_yarn": "wool"}, setting=["village", "workshop"]),
         [L("Skin", skin, .55), L("Hair", hair, .6), L("Cloth_blouse", blouse, .7), L("Cloth_skirt", skirt_, .85), L("Cloth_ribbon", rib, .7), L("Leather", belt, .75), L("Silver", sil, .3, 1), L("Turquoise", tq, .35), L("Wood", loom+comb, .65), L("Rope", rope, .9), L("Wool_warp", warp, .9), L("Wool_rug", rug, .95), L("Wool_yarn", yarn+wrapw, .95)])


# ---------------------------------------------------------------- harpoon fisher
CED, CED_L, CED_D, BARK = "#a8703f", "#c38a50", "#6d4426", "#93603a"
def warp_rings(K, ys, r, c, lift=.012, m=16): return [K.lay(f"twine{i}", [(360*j/m, y) for j in range(m+1)], r, c, lift=lift) for i, y in enumerate(ys)]
def fisher_harpoon():
    SK, HAIR, HD, ROPE, SLATE = "#bd8359", "#1f1a18", "#0d0b0b", "#c4a474", "#98a0a6"
    P, Q, G, a = pose_fisher(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    skin = P.face(SK, age=.12, nose=.95, nose_w=1.12, brow=1.15, jaw=1.02, cheeks=1.15, lip="#9a5d47", eye="#2a1a12", eye_h=.85)+P.neck(SK)
    tor = P.torso(SK); skin += tor
    for q in "LR": skin += [P.arm_tube(q).shape("arm"+q, SK, .03), *P.leg(q, SK), *P.hand(q, SK), *P.foot(q, SK)]
    for q in "LR": n, an = P.J["knee"+q], P.J["ankle"+q]; b = P.leg_tube(q).ref; skin += [ball("calf"+q, R(n+(an-n)*.32-b*.026), [.100, .18, .100], SK, blend=.05), ball("kneecap"+q, R(n+b*.026), [.075, .09, .065], SK, blend=.03)]
    # cedar bark cape and kilt: smooth cores with strands laid over them, twined across
    sh = [x for x in P.torso(CED_D, .026, hips=False) if x["name"] != "Waist"]; ar = [Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((0, .072), (.16, .080), (.32, .078))]).shape("over_arm"+q, CED_D, .05) for q in "LR"]
    cp = lambda y, g: skirt("Cape", CED_D, (w[0], w[1]+.34, w[2], .150, .125), (w[0], y, w[2], .262+g, .215+g), folds=0, ease=.7)
    cape = [*sh, *ar, cp(w[1]+.085, 0) | {"blend": .05}]; KC = Coat([*sh, *ar, cp(w[1]-.03, .03) | {"blend": .05}], (w[0], w[2]))
    st = strands(KC, 32, w[1]+.270, w[1]+.045, BARK, r=(.0115, .0225), seed=2, jit=.022, ts=(0, .35, .7, 1), lift=.002, even=w[1]+.10)
    SF = SDF([*sh, *ar])
    for i, x in enumerate(st):                          # carry every strand up over the shoulder to the collar
        x["color"] = (BARK, CED)[i % 2]; p1 = V(x["points"][0][:3]); d = P.chest_[1].T@(p1-P.chest_[0]); t = math.atan2(d[0], d[2]+.02); c0 = P.on("chest", (.085*math.sin(t), .385-.030*math.cos(t), -.018+.090*math.cos(t))); m_ = snap(SF, [c0*(1-f_)+p1*f_ for f_ in (0, .33, .66)], .003); x["points"] = [[*R(q_), .0115] for q_ in m_]+x["points"]
    kc = lambda y, g: skirt("Kilt", CED_D, (o[0], o[1]+.12, o[2], .165, .138), (o[0], y, o[2]+.0, .290+g, .240+g), folds=0, press=[P.leg_tube(q, .024).shape("thigh"+q, CED_D) for q in "LR"], press_blend=.07)
    kilt = kc(.56, 0); KK = Coat([kc(.44, .02)], (o[0], o[2])); st2 = strands(KK, 32, o[1]+.10, .505, CED, r=(.0125, .0245), seed=9, jit=.022, even=.56, lift=.002)
    for i, x in enumerate(st2): x["color"] = (CED_L, CED)[i % 2]
    tw = warp_rings(KC, (w[1]+.170, w[1]+.115), .0125, "#e0cfa6", lift=.016)+warp_rings(KK, (.665, .615), .0125, "#7e2f24", lift=.018)
    NK = SDF([*sh, *P.neck(SK)]); col = [spl("collar", [(*P.on("chest", (.094*math.sin(t), .402-.046*math.cos(t), -.018+.102*math.cos(t))), .027) for t in np.linspace(0, 2*math.pi, 13)], "#5a4634")]
    tb = P.torso(ROPE, .020, arms=False); KB = Coat([*tb, kc(.5, 0)], (o[0], o[2])); belt = [KB.lay(f"belt{i}", [(360*j/14, o[1]+h) for j in range(15)], .017, ROPE, lift=.008) for i, h in enumerate((.092, .122))]
    yaw = 76; belt += [KB.lay("belt_end"+str(i), [(yaw+x, o[1]+.10), (yaw+x*2, o[1]+.03), (yaw+x*2.4, o[1]-y)], [.016, .013, .015], ROPE, lift=.018) for i, (x, y) in enumerate(((5, .15), (-3, .19)))]+[ball("belt_knot", R(KB.at(yaw, o[1]+.105, .018)[0][0]), [.05, .055, .05], ROPE)]
    # woven hat with a painted band, tilted back
    pr = [[.80, .0], [.70, .035], [.59, .10], [.495, .19], [.435, .30], [.390, .44], [.350, .60], [.325, .74], [.315, .80]]; Z = dict(at=[0, .665, -.10], rotate=[-19, 0, 4])
    lt = lambda n, g, c, rng_=None, **k_: lathe(n, [0, .4, 0], [R([r_+g, y-.4]) for r_, y in pr], c, **k_)
    slit = lambda i, y, r_, m, t_, ti: grp(f"slits{i}", [grp("one", [box("s", [0, 0, r_], [.012, .075, .030], CED_D, rotate=[ti, 0, t_])], repeat=rad(m, 0))], at=[0, y, 0], mode="sub")
    hat = [P.headgrp("Hat", [grp("hat", [lt("body", 0, CED_L), cyl("top", [0, .80, 0], .305, .04, CED_L, round=.4), lathe("inside", [0, .3, 0], [[.765, -.34], [.66, -.27], [.46, -.12], [.40, .0], [.33, .22], [0, .30]], CED_D, mode="sub"),
        *[cyl(f"course{i}", [0, y, 0], 1, .012, CED_D, mode="seam", blend=.012) for i, y in enumerate((.055, .115, .19, .66, .74))], slit(0, .085, .655, 30, 35, -58), slit(1, .150, .575, 26, -35, -48)], **Z)])]
    lip = lambda c, y0, y1, g: grp("ring", [lt("skin", g, c), box("slab", [0, (y0+y1)/2, 0], [3, y1-y0, 3], c, mode="intersect")])
    ov = lambda c, w_, h_, d_: grp("ovals", [grp("one", [S("cylinder", "oval", [0, .425, .40], [w_, d_, h_], c, axis="z")], repeat=rad(6, 0)), lt("skin", .020, c, mode="intersect")])
    hatb = [P.headgrp("Hat_black", [grp("hat", [lip("#262423", .225, .265, .016), lip("#262423", .585, .625, .016), ov("#262423", .235, .240, .3)], **Z)])]
    hatr = [P.headgrp("Hat_red", [grp("hat", [lip("#a5342a", .275, .300, .014), lip("#a5342a", .550, .575, .014), grp("ovals", [grp("one", [S("cylinder", "oval", [0, .425, .40], [.120, .3, .110], "#a5342a", axis="z")], repeat=rad(6, 0)), lt("skin", .030, "#a5342a", mode="intersect")])], **Z)])]
    hl = []
    CB = Coat([*cape], (w[0], w[2])); hy = 60
    for i, (x, zz, az) in enumerate(((-.26, -.10, 238), (-.17, -.32, 210), (0, -.38, 184), (.17, -.32, 156), (.26, -.10, 128))):
        a_ = P.on("head", (x, .60, zz)); b_ = P.on("head", (x*1.15, .22, zz*1.06)); f = [CB.at(hy+az, y, .010)[0][0] for y in (w[1]+.33, w[1]+.22-.02*(i % 2))]; hl.append(spl(f"fall{i}", [(*a_, .030), (*b_, .040), (*f[0], .040), (*f[1], .013)], HAIR, .035))
    z = P.zf; hair = [P.headgrp("Hair", [ball("cap", [0, .60, -.10], [.70, .74, .84], HAIR), ball("face_cut", [0, .40, .43], [.66, .84, .62], HAIR, mode="sub"), box("low", [0, -.32, 0], [2, 1, 2], HAIR, mode="sub", blend=.03)]), *hl, P.brows(HAIR, 1.05), P.headgrp("Moustache", [spl("m", [(.014, .262, z(.014, .262)+.006, .0125), (.06, .254, z(.06, .254)+.006, .0145), (.115, .215, z(.115, .215)+.004, .0115)], HAIR, 0, mirror="x")])]
    # harpoon: cedar shaft, bone foreshaft, barbed head, line to the coil in the left hand
    q = lambda t: G+a*t; HM = basis(a, V(.7, .3, .7)); hw = [rod("shaft", q(-.92), q(.80), .0185, CED, round=.25), rod("butt", q(-.945), q(-.88), .023, CED_D, round=.5)]
    from na02 import poly
    bn = [rod("foreshaft", q(.74), q(1.0), .0145, BONE, round=.3), put("Head", HM, q(.96), [grp("body", [almond("core", [0, .085, 0], .034, .115, .032, BONE)]), *[poly(f"barb{i}", ps, .024, BONE) for i, ps in enumerate(([(.010, .055), (.062, -.030), (.044, .050), (.012, .100)], [(-.010, .100), (-.044, .050), (-.062, -.030), (-.010, .055)]))]])]
    sl_ = [put("Point", HM, q(.96), [almond("blade", [0, .185, 0], .030, .075, .018, SLATE), box("ridge", [0, .185, 0], [.010, .11, .024], "#b4bbc0", round=.5)])]
    lash = [spl("whipping", [(*(q(.735+.075*t/ (5*2*math.pi))+HM@V(.0205*math.cos(t), 0, .0205*math.sin(t))), .0100) for t in np.linspace(0, 5*2*math.pi, 36)], ROPE), rod("grip_wrap", q(-.10), q(-.055), .0225, ROPE, round=.4), rod("grip_wrap2", q(.055), q(.10), .0225, ROPE, round=.4)]
    LH = V(P.hand_["L"][3]["grip"]); ax = unit(P.hand_["L"][3]["along"]); dn = V(0, -1, 0); dn = unit(dn-ax*(dn@ax)); sd = np.cross(ax, dn)
    for i, (r_, dx, tw_) in enumerate(((.120, .0, 0), (.135, .016, 8), (.112, -.016, -8))):
        c0 = LH+dn*(r_-.004)+sd*dx; e = math.radians(tw_); lash.append(spl(f"coil{i}", [(*(c0+(ax*math.cos(e)+sd*math.sin(e))*r_*1.0*math.sin(t)-dn*r_*1.12*math.cos(t)+dn*r_*.12), .0125) for t in np.linspace(0, 2*math.pi, 13)], ROPE))
    h0 = q(.965)+HM@V(0, 0, .018); lash.append(spl("line", [(*(q(.985)+HM@V(-.012, 0, .012)), .0105), (*(q(.86)+V(.0, -.045, 0)), .0105), (*((q(.80)+LH)/2+V(.02, -.10, .02)), .0105), (*(LH+dn*.05+sd*.02), .0105), (*(LH+dn*.02), .0105)], ROPE))
    save("first_nations/props/people/fisher_harpoon", C, "Mass: posed body braced in a long step, harpoon raised over the shoulder and pointing down at the water, the coiled line in the forward hand. Cape and kilt of cedar bark: smooth cores with strands of uneven length laid over them and rows of twining across. Hat: one hollow lathe, courses as seams, slanted weaving cuts, painted rings and ovals clipped to it. Harpoon: shaft, bone foreshaft, barbed head with a slate point. Not symmetric.",
         T("fisherman", ["harpoon fisher", "harpooner", "first nations man", "whaler", "hunter"], {"Skin": "skin", "Hair": "hair", "Bark": "bark", "Bark_twine": "bark", "Fur": "fur", "Rope": "rope", "Cedar_hat": {"material": "bark", "hollow": True}, "Paint_black": {"material": "bark", "finish": ["painted"], "hollow": True}, "Paint_red": {"material": "bark", "finish": ["painted"], "hollow": True}, "Wood": "cedar", "Bone": "bone", "Stone": "slate"}, setting=["village", "harbour"]),
         [L("Skin", skin, .55), L("Hair", hair, .6), L("Bark", [*cape, *st, kilt, *st2], .9), L("Bark_twine", tw, .85), L("Fur", col, .95), L("Rope", belt+lash, .9), L("Cedar_hat", hat, .85), L("Paint_black", hatb, .7), L("Paint_red", hatr, .7), L("Wood", hw, .6), L("Bone", bn, .5), L("Stone", sl_, .45)])


# ---------------------------------------------------------------- basket weaver
def woman_basket():
    from na02 import poly
    SK, HAIR, HD, DR, SKT, WOOL, YEL, BLK2, CU = "#b87f58", "#a6a19a", "#7b766f", "#8c332b", "#8c332b", "#e6dcc4", "#c99a35", "#2a2725", "#b0683e"
    P, B = pose_basket(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]; MT = .016
    skin = P.face(SK, age=1, nose=1.0, nose_w=1.15, cheeks=1.2, lip="#9c6350", eye="#2a1a12", smile=.75, eye_h=.75)+P.neck(SK)+P.hand("R", SK)+P.hand("L", SK)+[P.arm_tube(q).shape("arm"+q, SK, .012) for q in "LR"]+P.foot("L", SK)+P.foot("R", SK)
    H = head_coat(skin); skin[0]["children"] += [H.lay(f"line{i}", l, .0110, "#93603f", lift=.004, mode="sub", mirror="x") for i, l in enumerate(([(50, .515), (57, .530), (64, .548)], [(50, .490), (57, .485), (64, .480)], [(3, .690), (14, .702), (26, .690)]))]
    skin += [P.leg_tube(q).shape("shin"+q, SK, .02) for q in "LR"]
    tor = P.torso(DR, .014); dress = tor+[Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((0, .056), (.30, .062), (.60, .064))]).shape("sleeve"+q, DR, .03) for q in "LR"]
    # skirt over the folded legs
    b = lambda n, at, s: ball(n, at, s, SKT, blend=.08)
    sk = seat_skirt(P, SKT, [.108, .104, .084, .080, .078], [b("lap", [-.03, .085, .22], [.40, .19, .32]), b("back", [.02, .07, -.08], [.46, .22, .36]), b("spread", [.0, .02, .13], [.80, .075, .62])], floor=MT*.5, end=.90)
    KS = Coat(sk, (0, .14)); rng = np.random.default_rng(5); fo = []
    for i in range(15):
        a = 24*i+9+rng.uniform(-6, 6); fo.append(KS.lay(f"fold{i}", [(a, .014), (a+rng.uniform(-4, 4), .060), (a+rng.uniform(-6, 6), rng.uniform(.10, .15))], [.028, .022, .010], SKT, lift=[-.006, -.011, -.008], blend=.018))
    skirt_ = [grp("Skirt", [*sk[0]["children"][:-1], *fo, sk[0]["children"][-1]])]; KH = Coat(skirt_, (0, .14)); hem_ = [KH.lay(f"hem{i}", [(a, y) for a in np.linspace(0, 360, 61)], r_, c, lift=.002) for i, (y, r_, c) in enumerate(((.034, .0125, BLK2), (.064, .0100, YEL)))]
    # woven wool robe round the shoulders
    sh = [x for x in P.torso(WOOL, .034, hips=False, bust=0) if x["name"] != "Waist"]; at_ = {q: Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((0, .074), (.22, .084), (.42, .090))]) for q in "LR"}
    rk = skirt("Robe", WOOL, (w[0], w[1]+.33, w[2]-.01, .150, .125), (w[0], .125, w[2]-.055, .262, .205), folds=10, r=(.012, .040), ease=.8, seed=4, depth=.012, drift=4, blend=.03); rk["blend"] = .05
    cut = [poly("opening", [(.080, w[1]+.330), (-.050, w[1]+.330), (-.165, w[1]+.09), (-.200, -.05), (.225, -.05), (.190, w[1]+.09)], 1.0, WOOL, at=[w[0], 0, w[2]+.50], mode="sub"), put("neck_hole", P.chest_[1], P.on("chest", (0, .44, .03)), [ball("neck", [0, 0, 0], [.17, .21, .20], WOOL)], mode="sub")]
    robe = [*sh, *[at_[q].shape("over_arm"+q, WOOL, .05) for q in "LR"], rk]
    KQ = Coat([rk], (w[0], w[2]-.03)); row = lambda i, y, r_, c: KQ.lay(f"woven_row{i}", [(a_, y) for a_ in np.linspace(70, 290, 26)], r_, c, lift=-.003)
    rb = [row(i, y, r_, BLK2) for i, (y, r_) in enumerate(((.142, .0125), (.162, .0125), (.250, .0110)))]+[at_[q].band("arm_band"+q, .93, .036, .010, BLK2, round=.2) for q in "LR"]; ry = [row(i+3, y, .0125, YEL) for i, y in enumerate((.190, .210))]+[at_[q].band("arm_band2"+q, .80, .026, .009, YEL, round=.2) for q in "LR"]
    KR = Coat([rk], (w[0], w[2]-.03)); fringe = [KR.lay(f"fringe{i}", [(a, .135), (a, .085), (a, .035+.01*(i % 2))], .0120, WOOL, lift=-.004) for i, a in enumerate(np.linspace(78, 282, 17))] if 0 else []
    for i, a in enumerate(np.linspace(75, 285, 17)): p, n = KR.at(a, .140, -.006); p, n = p[0], n[0]*V(1, 0, 1); fringe.append(spl(f"fringe{i}", [(*p, .012), (*(p+n*.010+V(0, -.055, 0)), .012), (*(p+n*.022+V(0, -.105, 0)), .012)], WOOL))
    # grey hair in two braids, cedar headband, copper and shell
    br, ties = [], []; KB = Coat([*robe, *cut], (w[0], w[2]))
    for sg in (1, -1):
        a = P.on("head", (sg*.295, .34, .0)); b_ = P.on("head", (sg*.350, .06, .06)); q = [a, b_]+[KB.at(6+sg*x, w[1]+y, l_)[0][0] for x, y, l_ in ((46, .27, .020), (40, .18, .024), (37, .09, .030))]; br.append(plait(f"braid{sg}", q, .024, 3.6, HAIR, tail=[(*q[-1], .014), (*(q[-1]+V(0, -.030, .016)), .019), (*(q[-1]+V(0, -.068, .024)), .010)])); ties.append(spl(f"tie{sg}", [(*(q[-1]+V(0, .012, 0)), .025), (*(q[-1]+V(0, -.010, .003)), .025)], "#9d352b"))
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.045, line=.85, temple=.31, back=.12, part=.0, strands=8)), *br, P.brows(HAIR, .8)]
    hz = lambda c, g: bigger(hair_cap(c, c, grow=.045, strands=0, part=None)[:1], g)
    hb = [P.headgrp("Headband", [grp("band", [*hz(CED, .030), box("slab", [0, .775, 0], [2, .115, 2], CED, mode="intersect", rotate=[8, 0, 0])]), grp("weave", [grp("f", [grp("t", [box("d", [0, 0, .5], [.075, .075, .9], CED_L, rotate=[0, 0, 45])])], at=[0, .775, -.08], repeat=rad(18, 0), rotate=[8, 0, 0]), grp("clip", hz(CED_L, .044), mode="intersect")])])]
    cu = [t_.band(f"bracelet{q}{i}", u, .018, .010, CU, round=.5) for q in "LR" for t_ in (P.arm_tube(q),) for i, u in enumerate((.90, .82))]
    sh_ = [P.headgrp("Ear_shell", [ball("shell", [.325, .285, .01], [.04, .13, .11], "#9cc4bd", mirror="x")])]
    # the basket in her lap: woven part finished to half, bare staves standing out of it
    bx, bz = B[0], B[2]; y0 = .178; H1 = .155; n = 15; rr = lambda y: .098+.036*(y-y0)/H1
    core = [lathe("body", [0, 0, 0], [R([rr(y0)-.02, y0-.004]), R([rr(y0), y0+.012]), R([rr(y0+H1), y0+H1])], CED_D), lathe("hollow", [0, 0, 0], [R([rr(y0)-.022, y0+.018]), R([rr(y0+H1)-.014, y0+H1+.03])], "#4e3019", mode="sub")]
    rows = []
    for i in range(6):
        y = y0+.018+.0245*i; c = "#4a2c1b" if i in (3,) else (CED_L, "#cf9a5d")[i % 2]; rows.append(grp(f"row{i}", [box("tile", [0, y, 0], [2*math.pi*rr(y)/n*1.12, .0225, .014], c, round=.4, repeat=rad(n, rr(y)))], rotate=[0, 180/n*(i % 2), 0]))
    stv = [grp("staves", [spl("stave", [(0, y0+H1-.05, rr(y0+H1)-.004, .0115), (0, y0+H1+.03, rr(y0+H1)+.012, .0115), (0, y0+H1+.10, rr(y0+H1)+.040, .0110), (0, y0+H1+.155, rr(y0+H1)+.080, .0100)], CED_L)], repeat=rad(n, 0))]
    rim = [spl("working_strand", [(*(V(rr(y0+H1)*1.03*math.sin(t), y0+H1+.004+.010*math.sin(n/2*t), rr(y0+H1)*1.03*math.cos(t))), .0125) for t in np.linspace(math.radians(-60), math.radians(235), 26)], "#dcae72")]
    basket = [grp("Basket", core+rows+stv+rim, at=R([bx, 0, bz]))]
    Lh = P.hand_["L"]; hp = Lh[0]+Lh[1]@V(.02, .74, .13)*Lh[2]; t0 = math.radians(60); p0 = V(bx+.138*math.sin(t0), y0+H1+.004, bz+.138*math.cos(t0))
    basket += [ribbon("weft", [p0, hp, hp+V(.075, -.055, .055), V(.36, .10, .40), V(.43, .030, .50), V(.52, .027, .47)], .026, "#dcae72", across=(0, .6, .5), r=.010)]
    # mat, bark strips, coils, a finished basket with its lid
    mat_ = [box("mat", [.02, MT/2, .17], [1.26, MT, .98], CED_D, round=.5), *[box(f"plait{i}", [.02+dx, MT/2+.004, .17+dz], [.142, MT, .142], c, round=.35, repeat=lin(4, 1, 3, .300, 0, .300)) for i, (dx, dz, c) in enumerate(((-.075, -.075, BARK), (.075, .075, BARK), (-.075, .075, "#a87647"), (.075, -.075, "#a87647")))]]
    def strip_(n_, cx, cz, r_, a0, a1, c, h=.012, wd=.046, y=0):          # a flat strip of bark lying in a bend: part of a wide ring
        m = math.radians((a0+a1)/2); ln = 2*r_*math.sin(math.radians(a1-a0)/2)
        return grp(n_, [cyl("o", [0, 0, 0], r_+wd/2, h, c), cyl("i", [0, 0, 0], r_-wd/2, 1, c, mode="sub"), box("piece", R([r_*math.cos(m), 0, r_*math.sin(m)]), R([.10, .04, ln]), c, rotate=R([0, -math.degrees(m), 0]), mode="intersect")], at=[cx, MT+.004+h/2+y, cz])
    strips = [strip_("strip0", -.40, .06, .50, 62, 112, CED_L), strip_("strip1", -.10, 1.05, .62, 218, 252, "#cf9a5d", y=.007), strip_("strip2", .30, -.05, .66, 60, 96, CED, y=.002), strip_("strip3", -.05, .10, .52, 150, 200, CED_L, y=.002)]
    roll = lambda n_, x, z, r_, h, c: grp(n_, [cyl("roll", [0, h/2, 0], r_, h, c, round=.12), *[grp(f"turn{i}", [cyl("o", [0, h/2, 0], r_*f, 1, CED_D)], mode="seam", blend=.005) for i, f in enumerate((.78, .56, .34))], spl("end", [(r_*.55, h/2, r_*.80, .015), (r_*1.15, h/2, r_*.75, .014), (r_*1.75, h*.36, r_*.35, .013)], c)], at=[x, MT, z])
    strips += [roll("coil0", .47, .20, .074, .050, CED_L), roll("coil1", -.50, -.23, .066, .046, CED)]
    fb = (.50, -.10); fin = [grp("Finished", [lathe("pot", [0, 0, 0], [[.070, 0], [.084, .012], [.092, .06], [.088, .115], [.080, .135]], "#d0a064"), *[cyl(f"line{i}", [0, y, 0], .2, .006, CED_D, mode="seam", blend=.004) for i, y in enumerate((.026, .112))], lathe("lid", [0, 0, 0], [[.086, .137], [.088, .150], [.050, .166], [0, .170]], "#d0a064"), ball("knob", [0, .176, 0], [.032, .028, .032], CED_D),
        grp("pattern", [grp("one", [box("d", [0, .069, .085], [.036, .036, .03], "#4a2c1b", rotate=[0, 0, 45])], repeat=rad(9, 0)), lathe("skin", [0, 0, 0], [[.089, .012], [.0965, .06], [.0925, .115], [.085, .135]], "#4a2c1b", mode="intersect")])], at=[fb[0], MT-.002, fb[1]])]
    save("first_nations/props/people/woman_basket", C, "Mass: an old woman seated on a plaited mat with her legs folded to both sides, bent over the basket in her lap. Skirt: hips, legs and three masses blended to one cloth with folds laid over it. Wool robe: shoulders, upper arms and a short bell cut open in front, woven rows laid round it, fringe. Basket: hollow lathe with six rows of tiles, each one shape repeated, bare staves repeated above. Added: bark strips, coils, a finished basket. Not symmetric.",
         T("weaver", ["basket weaver", "woman weaving a basket", "first nations woman", "elder", "basket maker"], {"Skin": "skin", "Hair": "hair", "Cloth_dress": "cloth", "Wool_robe": "wool", "Wool_black": "wool", "Wool_yellow": "wool", "Cedar_basket": {"material": "bark", "hollow": True}, "Cedar_strips": "bark", "Cedar_mat": "bark", "Copper": "copper", "Shell": "shell"}, setting=["village", "home"]),
         [L("Skin", skin, .55), L("Hair", hair, .7), L("Cloth_dress", dress+skirt_+ties, .9), L("Wool_robe", [*robe, *cut, *fringe], .95), L("Wool_black", rb+hem_[:1], .95), L("Wool_yellow", ry+hem_[1:], .95), L("Cedar_basket", basket+fin, .8), L("Cedar_strips", strips+hb, .8), L("Cedar_mat", mat_, .85), L("Copper", cu, .35, 1), L("Shell", sh_, .3)])


DIRS = {"warrior_haka": "maori", "woman_cloak": "maori", "warrior_plains": "native_american", "woman_weaver": "native_american", "fisher_harpoon": "first_nations", "woman_basket": "first_nations"}
POSE = dict(zip(DIRS, (pose_haka, pose_cloak, pose_plains, pose_weaver, pose_fisher, pose_basket)))
def bare(i):
    P, *x = POSE[i](); P.report(); c = "#b98560"; sh = P.torso(c)+P.neck(c)+P.face(c)
    for q in "LR": sh += P.arm(q, c)+P.leg(q, c)+P.hand(q, c)+P.foot(q, c)
    rods = [rod("shaft", x[k]-V(x[k+1])*.6, x[k]+V(x[k+1])*.6, .018, "#7a4a2c") for k in range(len(x)-1) if len(x) > 1 and not callable(x[k]) and not callable(x[k+1]) and abs(np.linalg.norm(x[k+1])-1) < .01]
    if i == "woman_weaver": rods = [box("loom", [.05, .75, -.24], [1.1, 1.5, .03], "#ddd0b0")]
    if i == "woman_basket": rods = [cyl("b", R(x[0]+V(0, .09, 0)), .13, .2, "#d8975a")]
    rods.append(box("ground", [0, -.005, 0], [1, .02, .7], "#555555"))
    save(f"{DIRS[i]}/props/people/{i}", C, "pose", T("person", [], {"Skin": "skin", "Wood": "lumber"}), [L("Skin", sh, .6), L("Wood", rods, .8)])
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS: bare(i) if BARE else globals()[i]()
