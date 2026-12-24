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
               feet=dict(R=dict(ankle=(.02, .062, .43), yaw=84, heel=2, roll=-50), L=dict(ankle=(.40, .062, .02), yaw=140, heel=4, roll=50)), knees=dict(R=(-1, .1, .5), L=(-.1, .2, 1)),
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
def strands(K, n, y0, y1, c, r=(.011, .018), seed=1, arc=(0, 360), jit=.03, ts=(0, .3, .65, 1), drift=0, lift=.004):
    """Rolled flax strands or shredded bark hanging over a surface."""
    rng = np.random.default_rng(seed); out = []; full = arc[1]-arc[0] >= 360
    for i in range(n):
        a = arc[0]+(arc[1]-arc[0])*i/(n if full else n-1); e = y1+rng.uniform(-jit, jit); d = rng.uniform(-drift, drift)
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
    sk = core(.46, 0); K = Coat([core(.34, .02), *P.torso(FLX_D, .004, arms=False)], (o[0], o[2])); st = strands(K, 42, yb-.005, .405, FLX_L, r=(.0135, .0235), seed=3, jit=.022)
    for i, s_ in enumerate(st): s_["points"] = [[*p] for p in s_["points"]]; s_["color"] = (FLX_L, FLX)[i % 2]
    bands = band_of("dyed_bands", st, .0035, [(.735, .800), (.600, .655), (.480, .530)], BLK)
    tb = [x for x in P.torso(BLK, .008, arms=False)]; belt = P.belt(tb, BLK, .095, .080, .014); bt = P.belt(tb, WHT, .095, .080, .019)
    di = lambda n, s_, c, g: grp(n, [grp("f", [grp("t", [box("d", [0, 0, 0], [s_, s_, 1.6], c, rotate=[0, 0, 45])])], repeat=lin(7, 1, 1, .074, 0, 0), at=R([o[0], o[1]+.095, o[2]]), rotate=[0, 6, 0]), P.belt(tb, c, .095, .066, g) | {"mode": "intersect"}])
    dia_ = [di("diamonds_white", .046, WHT, .018), di("diamonds_red", .026, RED, .022)]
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
    cord = [spl("neck_cord", [(*p, .0100) for p in [pt+V(0, .03, 0), *[KT.at(yw+sg_*a_, w[1]+h, .006)[0][0] for sg_ in (1,) for a_, h in ((14, .30), (34, .375))], P.on("chest", (.078, .400, -.030)), nb, P.on("chest", (-.078, .400, -.030)), *[KT.at(yw-a_, w[1]+h, .006)[0][0] for a_, h in ((34, .375), (14, .30))], pt+V(0, .03, 0)]], BLK)]
    f, a = KT.frame(yw, w[1]+.195, .012); pend = [grp("Pendant", [ball("drop", [0, -.012, 0], [.048, .085, .022], POU), ball("top", [0, .030, 0], [.024, .040, .020], POU, blend=.01), cyl("hollow", [.004, -.014, 0], .010, .1, POU, axis="z", mode="sub")], at=f, rotate=a), P.headgrp("Ear_drop", [ball("drop", [.325, .255, -.01], [.05, .17, .045], POU)])]
    save("maori/props/people/warrior_haka", C, "Mass: broad posed body in a deep stance, knees out, taiaha in the right fist, left hand raised and quivering, eyes wide, tongue out. Bare torso modelled with soft presses; face lines are grooves draped on the head. Piupiu: a core pressed out by the thighs, 42 strands laid over it, dyed bands = the strands a little bigger, clipped to three slabs. Added: woven waistband, topknot with comb and feathers, greenstone pendant. Not symmetric.",
         T("warrior", ["haka dancer", "maori warrior", "toa", "haka", "man with taiaha"], {"Skin": "skin", "Hair": "hair", "Flax": "flax", "Flax_dyed": {"material": "flax", "finish": ["painted"]}, "Wood": {"material": "lumber", "finish": ["carved"]}, "Feather": "feather", "Jade": "jade", "Bone": "bone"}, setting=["village", "battlefield"]),
         [L("Skin", skin, .55), L("Hair", hair, .7), L("Flax", [sk, *st], .8), L("Flax_dyed", [bands, belt, *dia_, tie, *cord], .85), L("Wood", wood, .5), L("Feather", [*fe, *tuft], .8), L("Jade", pend, .25), L("Bone", [comb], .5)])


# ---------------------------------------------------------------- Maori: feather cloak
def woman_cloak():
    from na02 import poly
    SK, HAIR, HD, INK, K1, K2, K3 = "#b57c57", "#1f1a19", "#0d0b0b", "#33423f", "#74492e", "#54331f", "#976a42"
    P, G, al = pose_cloak(); P.report(); w = P.J["waist"]; o = P.pelvis_[0]
    fc = P.face(SK, eye_h=.95, brow=.7, nose_w=1.2, nose=.85, lips=1.15, lip="#6e4440", jaw=1.03, smile=.25, cheeks=1.05, eye="#2c1c14"); H = head_coat(fc)
    fc[0]["children"] += moko(P, H, [[(4, .135), (9, .112), (10, .080), (5, .050)], [(12, .140), (19, .112), (19, .070), (11, .030)], [(22, .150), (29, .125), (29, .085)]], INK, .0120)
    tor0 = P.torso(BLK, .008); skin = fc+P.neck(SK)+[P.arm_tube(q).shape("arm"+q, SK, .01) for q in "LR"]+P.hand("R", SK)+P.hand("L", SK)+P.foot("L", SK)+P.foot("R", SK)+[P.leg_tube(q).shape("leg"+q, SK, .02) for q in "LR"]
    chest = put("skin_neck", P.chest_[1], P.chest_[0], [ball("yoke", [0, .325*P.k, .012*P.k], [.250*P.k, .15*P.k, .155*P.k], SK)]); skin.append(chest | {"blend": .03})
    dress = [grp("Bodice", [*tor0, put("neckline", P.chest_[1], P.on("chest", (0, .400, .05)), [S("cylinder", "neckline", [0, 0, 0], [.25, .30, .27], BLK, axis="z", round=0)], mode="sub")])]
    # piupiu, only the front and the hem are seen
    core_ = lambda y, g: skirt("Core", FLX_D, (o[0], o[1]+.13, o[2], .150, .125), (o[0], y, o[2]+.03, .255+g, .215+g), folds=0); core = core_(.37, 0); KD = Coat([core_(.27, .02)], (o[0], o[2]))
    st = strands(KD, 17, o[1]+.10, .315, FLX_L, r=(.012, .021), seed=5, arc=(-62, 66), jit=.016); bands = band_of("dyed_bands", st, .0035, [(.80, .845), (.66, .705), (.52, .565), (.40, .44)], BLK)
    belt = P.belt(P.torso(BLK, .012, arms=False), RED, .105, .060, .012)
    # the cloak: shoulders and arms under one bell, cut open in front along a slanting line, hollow below
    sh = [x for x in P.torso(K2, .034, hips=False, bust=0) if x["name"] != "Waist"]; ar = [Tube([[*P.arm_tube(q).at(u)[:3], r_] for u, r_ in ((0, .075), (.25, .086), (.5, .092), (.62, .080))]).shape("over_arm"+q, K2, .07) for q in "LR"]
    sk = skirt("Cloak", K2, (w[0], 1.36, w[2]-.015, .150, .120), (o[0], .20, o[2]-.02, .385, .315), folds=11, r=(.016, .060), ease=.75, seed=8, depth=.020, drift=4, blend=.035); sk["blend"] = .05
    op = [(.075, 1.250), (-.215, .900), (-.235, .05), (.20, .05)]
    cut = [poly("opening", op, 1.0, K2, at=[o[0], 0, .52+.0], mode="sub"), grp("inside", [oval_lathe("inside", [[.275, -.12], [.262, .2], [.225, .55], [.15, .85], [.10, .95]], .06, K2)], at=R([o[0], .19, o[2]-.02]), mode="sub"),
           put("neck_hole", P.chest_[1], P.on("chest", (0, .44, .035)), [ball("neck", [0, 0, 0], [.175, .22, .20], K2)], mode="sub")]
    solid = sh+ar+[sk]; cloak_ = solid+cut
    pin = lambda n, sz, c, nx, ny, px, py, ax, dx=0, dy=0: field_of_pins(n, "cylinder", sz, c, nx, ny, px, py, ax, at=(o[0]+(dx if ax == "z" else 0), .80+dy, o[2]+(dx if ax == "x" else 0)))
    fe = lambda ax: [pin("brown"+ax, (.050, .125), K1, 17, 9, .058, .116, ax), pin("light"+ax, (.046, .120), K3, 17, 9, .058, .116, ax, .029, .058), pin("tuft"+ax, (.021, .105), WHT, 7, 4, .174, .232, ax, .029, .0)]
    lim = lambda m: box("mid", [o[0], .8, 0], [.50, 3, 3], K1, mode=m)
    feathers = [grp("Feathers", [grp("front", [*fe("z"), lim("intersect")]), grp("side", [*fe("x"), lim("sub")]), clip(solid, .0065, K1), *cut])]
    C_ = Coat(solid, (o[0], o[2]))
    hemc = lambda c, g: grp("clip", [grp("c", [*bigger([sk], g, c), *cut])], mode="intersect")
    border = [grp("border", [slabs("s", [(.19, .345)], BLK), hemc(BLK, .012)])]
    pat = [diamonds("red_diamonds", .268, .062, .092, 9, RED, (o[0], o[2]), .25, hemc(RED, .0175)), grp("white_lines", [slabs("s", [(.325, .340), (.200, .214)], WHT), hemc(WHT, .0175)])]
    pat += [grp("white_diamonds", [diamonds("d", .268, .030, .092, 9, WHT, (o[0], o[2]), .25, hemc(WHT, .021))])]
    KE = SDF(solid)
    def edge(n, pts, r_, c, dx, lift=.004):
        q = []
        for x, y in pts: p, _ = KE.hits([[o[0]+x+dx, y, 1.2]], [[0, 0, -1]]); q.append((*(p[0]+V(0, 0, lift)), r_))
        return spl(n, q, c)
    lft = [(.080, 1.235), (.110, 1.02), (.140, .78), (.170, .52), (.196, .24)]; rgt = [(.055, 1.235), (-.075, 1.075), (-.205, .915), (-.225, .70), (-.23, .47), (-.238, .24)]
    border += [edge("edge_l", lft, .017, BLK, .012), edge("edge_r", rgt, .017, BLK, -.012)]; pat += [edge("line_l", lft, .0100, RED, .024, .013), edge("line_r", rgt, .0100, RED, -.024, .013)]
    NK = SDF(solid); cp = [P.on("chest", (.098*math.sin(t), .385-.055*max(0, math.cos(t)), -.022+.105*math.cos(t))) for t in np.linspace(.25, 2*math.pi-.25, 11)]; col = [(*p, .021) for p in snap(NK, cp, .006)]
    collar = [spl("collar", col, BLK)]; tie = [spl("tie", [(*(V(col[0][:3])), .014), (*((V(col[0][:3])+V(col[-1][:3]))/2+V(0, -.008, .016)), .015), (*V(col[-1][:3]), .014)], FLX_L)]
    # hair: long, over the back and one shoulder; woven headband; two huia feathers
    CB = Coat(solid, (o[0], o[2])); hl = []
    for i, (x, zz) in enumerate(((-.27, -.10), (-.20, -.30), (-.07, -.39), (.07, -.39), (.20, -.30), (.27, -.10))):
        a = P.on("head", (x, .62, zz)); b = P.on("head", (x*1.22, .22, zz*1.10)); az = math.degrees(math.atan2(b[0]-o[0], b[2]-o[2])); f = [CB.at(az*(1 if abs(az) > 120 else 1), y, .016)[0][0] for y in ((1.24, 1.14, 1.05) if i < 5 else (1.24, 1.16, 1.06))]
        hl.append(spl(f"fall{i}", [(*a, .030), (*b, .036), (*f[0], .036), (*f[1], .032), (*f[2], .012)], HAIR, .022))
    hair = [P.headgrp("Hair", hair_cap(HAIR, HD, grow=.045, line=.85, temple=.30, back=.02, part=.02, strands=7)), *hl, P.brows(HAIR, .8)]
    hb = [P.headgrp("Headband", [grp("band", [x for x in bigger(hair_cap(BLK, BLK, grow=.045, strands=0, part=None)[:1], .022)]+[box("slab", [0, .785, 0], [2, .085, 2], BLK, mode="intersect", rotate=[8, 0, 0])])])]
    hb2 = [P.headgrp("Headband_red", [grp("d", [grp("f", [grp("t", [box("d", [0, 0, .5], [.060, .060, .9], RED, rotate=[0, 0, 45])])], at=[0, .785, -.08], repeat=rad(16, 0), rotate=[8, 0, 0]), grp("clip", bigger(hair_cap(RED, RED, grow=.045, strands=0, part=None)[:1], .032), mode="intersect")])])]
    huia = [P.headgrp(f"Huia{i}", [grp("feather", feather_flat(.98, .19, BLK, WHT, .030, .80, BLK), at=R([x, .82, -.36]), rotate=[-14, yy, z_])]) for i, (x, z_, yy) in enumerate(((.10, -9, 10), (.0, 13, 10)))]
    # greenstone: mere, ear drops, pendant
    M = basis(al, V(.75, 0, 1)); mere = [put("Mere", M, G, [grp("blade", [lathe("blade", [0, .17, 0], [[.0165, -.24], [.017, -.12], [.021, -.06], [.040, .02], [.051, .10], [.048, .16], [.030, .205], [0, .222]], POU), box("flat", [0, .17, 0], [.2, .6, .030], POU, mode="intersect", round=.5)]), cyl("knob", [0, -.072, 0], .023, .030, POU, round=.4), cyl("ring", [0, -.050, 0], .019, .008, "#2c5a3d", mode="seam", blend=.004)])]
    KT = Coat([dress[0], chest], (w[0], w[2])); f, a = KT.frame(12, w[1]+.235, .012); mere += [grp("Pendant", [ball("drop", [0, -.005, 0], [.040, .078, .020], POU)], at=f, rotate=a), P.headgrp("Ear_drops", [ball("drop", [.320, .235, .0], [.05, .19, .045], POU, mirror="x")])]
    cord = [spl("neck_cord", [(*p, .010) for p in snap(SDF([dress[0], chest]+P.neck(SK)), [P.on("chest", v) for v in ((.004, .262, .12), (.045, .325, .09), (.072, .385, .02), (0, .415, -.07), (-.072, .385, .02), (-.045, .325, .09), (-.004, .262, .12))], .004)], BLK)]
    save("maori/props/people/woman_cloak", C, "Mass: posed body, weight on the right leg, head turned, left hand holding the cloak together, greenstone mere in the right. Cloak: shoulders, arms and one bell with 11 folds, cut open along a slanting front and hollow inside; feathers = offset grids of pins clipped to its skin, seen from the front and the sides. Patterned border = bands and diamonds clipped to the same bell. Added: strand skirt, headband, feathers, ear drops, chin lines. Not symmetric.",
         T("woman", ["maori woman", "feather cloak", "wahine", "chieftainess", "kahu huruhuru"], {"Skin": "skin", "Hair": "hair", "Feather_cloak": {"material": "feather", "hollow": True}, "Feather_huia": "feather", "Flax": "flax", "Flax_dyed": {"material": "flax", "finish": ["painted"]}, "Flax_pattern": {"material": "flax", "finish": ["painted"]}, "Jade": "jade"}, setting=["village"]),
         [L("Skin", skin, .55), L("Hair", hair, .6), L("Feather_cloak", [*cloak_, *feathers], .85), L("Feather_huia", huia, .8), L("Flax", [core, *st, *tie], .8), L("Flax_dyed", [*dress, bands, *border, *collar, *hb, *cord], .85), L("Flax_pattern", [*pat, *hb2, belt], .85), L("Jade", mere, .25)])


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
