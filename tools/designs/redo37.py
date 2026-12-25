"""REDO 37: wolf and rat again (c03), tiger, fox, sheep, police officer, king, lettuce, raisins.
Usage: python tools/designs/redo37.py [name ...]   (writes the candidate; no name: all)
Small things are drawn larger inside one group with `size` per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, snap
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, line, cuts, facing, locks, m_, side, front, back, over, look, wrap, tone, shade, FUR, AN


def inside(at, ro, ln, v):
    """A ray function of the head's own frame, for the surface of the whole body."""
    M = rot(ro)
    def f(*p): o, d = v(*p)[:2]; return V(at)+M@(o*ln), M@d
    return f


# ================================================================ wolf (redo30's, another head, more neck, fewer pieces)
def wolf():
    G, D, D2, W, WS, N, HN = "#aca59b", "#716a63", "#827b73", "#e2d8c6", "#cdc0aa", "#221c1b", "#3a332f"
    core = B.trunk([(.545, .255, .124), (.530, .13, .140), (.535, .0, .126), (.560, -.14, .110), (.580, -.26, .104), (.590, -.345, .080)], [(.692, .20, .050), (.680, .06, .050), (.672, -.10, .048), (.670, -.24, .050), (.635, -.365, .048)], G, [(.425, .24, .072), (.415, .10, .078), (.455, -.06, .066), (.510, -.20, .050)], G, .045)
    legs, claws, JJ = [], [], {}; paw = dict(w=.086, l=.118, h=.050, toes=4, claw=.010, turn=4, horn=HN)
    for n, sg, dz in (("fl", 1, .035), ("fr", -1, -.025)):
        JJ[n] = dict(top=(sg*.052, .690, .155), sho=(sg*.076, .535, .285), elb=(sg*.084, .415, .165), wri=(sg*.074, .195, .198+dz), foot=(sg*.076, 0, .222+dz)); a, b = B.foreleg(n, JJ[n], .0375, G, paw=paw, blend=.030); legs += a; claws += b
    for n, sg, dz in (("hl", 1, -.045), ("hr", -1, .035)):
        JJ[n] = dict(hip=(sg*.058, .635, -.225), but=(sg*.050, .575, -.375), sti=(sg*.090, .425, -.190+dz*.3), hock=(sg*.074, .205, -.400+dz), foot=(sg*.076, 0, -.352+dz)); a, b = B.hindleg(n, JJ[n], .0400, G, paw={**paw, "w": .080, "l": .110}, blend=.032); legs += a; claws += b
    at, ro, ln = (.012, .795, .415), (7, 14, -2), .315
    neck = [spl("neck", [(0, .590, .19, .142), (0, .675, .305, .140), (.006, .760, .405, .112)], G, .05), spl("throat", [(0, .470, .285, .104), (0, .565, .385, .112), (.006, .675, .440, .088)], G, .05)]
    h = B.Head(G)
    h.mass(ball("cranium", [0, .065, .23], [.60, .48, .58], G), ball("cheek", [.185, -.080, .20], [.36, .46, .42], G, blend=.07, **m_), ball("brow", [.110, .140, .425], [.21, .13, .22], G, blend=.06, **m_),
           spl("muzzle", [(0, -.030, .40, .165), (0, -.060, .56, .138), (0, -.066, .725, .114)], G, .05), spl("bridge", [(0, .085, .46, .080), (0, .032, .62, .070), (0, .012, .760, .062)], G, .04), ball("flew", [.064, -.115, .650], [.150, .165, .30], G, blend=.03, **m_),
           spl("jaw", [(0, -.150, .26, .125), (0, -.195, .46, .086), (0, -.190, .660, .062)], G, .025))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.135, .075, .50), 34, 6, .064, .046, .040, 9, "#dba43c", G, "#231a17", (.80, .92), .010, face=.40)
    # face: pale cheeks, muzzle sides and brow spots; the dark bridge and forehead stay
    pale = [patches("cheeks", mass, [ball("side", [.225, -.120, .36], [.36, .28, .40], W, **m_), ball("brow_spot", [.112, .182, .500], [.120, .060, .14], W, rotate=[0, 0, -12], **m_), ball("jowl", [.285, -.090, .20], [.26, .26, .32], W, rotate=[-18, 0, 0], **m_), ball("lip", [.135, -.135, .60], [.22, .160, .46], W, **m_), ball("under", [0, -.250, .48], [.38, .18, .80], W), ball("tip", [0, -.120, .765], [.26, .145, .20], W)], W, .010, blend=.012)]
    hF = B.Hide(mass)
    PF = B.Hide(bigger(mass, .010)); lip = [B.groove("lip", PF, side(), [(.47, -.140), (.53, -.158), (.60, -.166), (.70, -.160), (.755, -.150)], [.007, .010, .011, .010, .008], N, .016, **m_), B.groove("philtrum", PF, front, [(0, .03), (0, -.05), (0, -.10), (0, -.150)], [.009]*4, N, .014), B.groove("lip_front", PF, front, [(0, -.150), (.045, -.166), (.112, -.158)], [.009, .010, .009], N, .014, **m_)]
    pale += []; faceW = [grp("pale", [*pale, *lip])]
    ears = lambda c, i, **w: grp("ear", [spl("shell", [(0, -.07, 0, .130), (0, .05, 0, .138), (0, .145, -.008, .108), (0, .215, -.014, .062), (0, .245, -.016, .040)], c), spl("cup", [(0, .01, .138, .085), (0, .08, .134, .104), (0, .15, .108, .074), (0, .205, .072, .034)], i, .010, mode="sub"), box("back", [0, .2, -.250], [1, 1.4, .36], c, mode="sub", blend=.03)], at=[.222, .235, .150], rotate=[-6, 22, -24], blend=.035, **m_, **w)
    hF = B.Hide(mass); deep = cuts([B.groove("lip_deep", B.Hide(mass), side(), [(.48, -.143), (.53, -.158), (.60, -.166), (.70, -.160), (.755, -.150)], [.014, .017, .019, .018, .016], N, .030, **m_), B.groove("philtrum_deep", B.Hide(mass), front, [(0, .03), (0, -.05), (0, -.10), (0, -.150)], [.014]*4, N, .024), B.groove("lip_front_deep", B.Hide(mass), front, [(0, -.150), (.045, -.166), (.116, -.158)], [.014, .015, .014], N, .024, **m_)]); h.coat += [*ec, ears(G, "#cdbfae")]
    h.coat += [*[{**x, **m_} for x in soft("earlock", hF, side(), [(.16, .13, -.17, -.10)], .060, G, .5)]]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.146, .106, .100], N), ball("bridge", [0, .028, -.030], [.110, .065, .09], N, blend=.015), ball("nostril", [.040, .002, .038], [.038, .030, .04], "#080505", mode="sub", **m_), box("cleft", [0, -.03, .045], [.008, .06, .03], "#080505", mode="sub")], at=[0, .000, .815]), B.lay("under_nose", PF, front, [(0, .0), (0, -.045), (0, -.085), (0, -.120)], [.012]*4, -.003, N)]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .045
    tp = [(0, .640, -.375, .042), (0, .610, -.450, .056), (.006, .500, -.510, .068), (.012, .385, -.535, .066), (.018, .285, -.535, .046), (.022, .215, -.520, .016)]
    tail = [spl("tail", tp, G, .03)]
    bare = [x for x in legs if not x["name"].endswith(("_paw", "_shank", "_joint"))]       # the pale legs are solid of their own
    base = [*core, *neck, *bare]; coat = [*base, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    # dark saddle and tail end
    sad = patches("saddle", [*core, *neck, *[x for x in legs if any(k in x["name"] for k in ("thigh", "blade"))]], [spl("top", [(0, .84, .33, .080), (0, .775, .20, .118), (0, .755, .04, .118), (0, .745, -.12, .112), (0, .735, -.26, .104), (0, .69, -.40, .075)], D), *[{**x, **m_} for x in locks([(.098, .690, .215, (26, 0, 12)), (.108, .672, .115, (26, 0, 10)), (.106, .664, .010, (26, 0, 10)), (.100, .664, -.095, (26, 0, 10)), (.094, .660, -.200, (26, 0, 10))], .10, .145, .100, D)]], D, .007, blend=.030)
    tipd = [spl("tail_end", [(.012, .385, -.538, .040), (.016, .320, -.542, .058), (.020, .245, -.535, .046), (.024, .170, -.515, .014)], D, 0), *[spl(f"tail_lock{i}", [(.014+x*.6, .395, -.538+z*.6, .016), (.016+x, .345, -.540+z, .022), (.020+x*.9, .270, -.538+z*.9, .018), (.022+x*.5, .205, -.528+z*.5, .0101)], D, .010) for i, (x, z) in enumerate(((.045, .01), (-.045, .01), (0, -.05)))]]
    for sg in (1, -1):
        v = side(sg); j = .012*sg
        tf += soft(f"ruff{sg}", F, v, [(.385+j, .755, -.075, -.115), (.300+j, .760, -.085, -.120), (.410, .660, -.070, -.120), (.315-j, .650, -.080, -.125), (.220+j, .640, -.080, -.120)], .040, G, .55, .5)
        tf += soft(f"flank{sg}", F, v, [(.09+j, .56, -.085, -.10), (-.03-j, .58, -.085, -.09), (-.14+j, .60, -.085, -.09)], .036, G, .18, .7)
        tf += soft(f"ham{sg}", F, v, [(-.350, .585, -.035, -.105), (-.340, .490, -.030, -.095)], .032, G, .60)
        tf += soft(f"elbow{sg}", F, v, [(.125+(.012 if sg > 0 else -.008), .455, -.055, -.075)], .028, G, .7)
        tw += soft(f"belly{sg}", F, v, [(z+j, y, -.090, -.022) for z, y in ((.05, .392),)], .026, W, .5)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1))
    tf += soft("tailtuft", F, tt, [(.22, 0, .22, 5), (.30, 62, .22, -6), (.30, -62, .22, 6), (.36, 180, .20, 0)], .032, G, .35, .6)
    for sg in (1, -1):
        v = inside(at, ro, ln, side(sg)); j = .02*sg
        tw += soft(f"cheek_ruff{sg}", F, v, [(.27, -.02+j, -.33, -.20), (.30-j, -.17, -.31, -.26), (.36, -.29, -.22, -.26)], .032, W, .10, .6)
        tf += soft(f"neck_ruff{sg}", F, v, [(.06, .10-j, -.34, -.22)], .034, G, .15, .6)
    # pale: chest bib, belly, legs, all proud of the same skin with pointed borders
    low = lambda q: [x for x in legs if x["name"][:2] == q and not any(k in x["name"] for k in ("blade", "point", "thigh", "triceps"))]
    white = [patches("bib", [*core, *neck, *[x for x in legs if "point" in x["name"]]], [ball("throat", [.01, .66, .56], [.20, .30, .22], W), ball("chest", [0, .53, .42], [.20, .30, .20], W), spl("under", [(0, .40, .32, .075), (0, .335, .16, .080), (0, .365, -.02, .075), (0, .44, -.20, .070)], W), *locks([(.085, .52, .40, 14), (-.085, .52, .40, -14), (.065, .43, .38, 10), (-.065, .43, .38, -10), (.10, .62, .47, 10), (-.09, .62, .47, -10)], .060, .17, .16, W)], W, .007, blend=.012)]
    for q, sg, y, p0, p1 in (("fl", 1, .335, JJ["fl"]["elb"], JJ["fl"]["wri"]), ("fr", -1, .335, JJ["fr"]["elb"], JJ["fr"]["wri"]), ("hl", 1, .325, JJ["hl"]["sti"], JJ["hl"]["hock"]), ("hr", -1, .325, JJ["hr"]["sti"], JJ["hr"]["hock"])):
        p0, p1 = V(p0), V(p1); d = unit(p1-p0); c = p0+(p1-p0)*(p0[1]-y)/(p0[1]-p1[1]); M = basis(-d, (0, 0, 1)); rr = .034 if q[0] == "f" else .044
        cone = [box("s", R(c+d*.2), [.20, .40, .20], W, rotate=euler(M)), box("foot", [c[0], .10, p1[2]+.02], [.14, .24, .32], W), *[ball(f"lock{i}", R(c+M@V(rr*math.sin(a), .004*(-1)**i, rr*math.cos(a))), [.040, .115, .040], W, rotate=euler(M)) for i, a in enumerate(np.radians([25, 97, 169, 241, 313]))]]
        white.append(patches("leg_"+q, low(q), cone, W, .006, blend=.010))
    WF = B.Hide([*coat, *white[:1]]); white += soft("tuft", WF, front, [(-.075, .640, -.004, -.115), (.085, .640, .004, -.115), (.005, .620, .004, -.125), (.030, .510, -.002, -.110)], .040, W, .55, .45)
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", h.coat[len(mass):], blend=.004), *tf]), sad, *tipd], .85), ("Fur_white", [grp("white", [*white, *tw]), H("Face", faceW)], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"wolf", "c03", "Grey wolf standing, calm, the head carried just above the line of the back and a little turned. Mass: narrow deep chest, tucked belly, straight back; blended muscles over true joints on long legs (shoulder blade, elbow, wrist; thigh, stifle, hock); head a wedge with a flat brow, long muzzle and upright ears. Cut: ears, lids, lips, nostrils. Added: dark saddle, pale bib, belly, legs and cheeks as proud patches of the body's own surface with pointed borders; large tufts for ruff, flank, elbow and thigh; bushy hanging tail. Mirror: head; the legs stride.",
               "wolf", ["timber wolf", "grey wolf"], ["forest", "mountain"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"wolf", "c03", V(at)+rot(ro)@(V(0, .20, .30)*ln), .55*ln, 1, facing(ro))


# ================================================================ rat (redo30's, a shorter, blunter head)
def rat():
    C, C2, PA, SK, SK2, SD, CL = "#a3835f", "#8b6d4d", "#d3c1a6", "#e6ac9f", "#d99a8e", "#b9756d", "#efe2d2"
    core = [spl("trunk", [(0, .800, .85, .470), (0, .845, .30, .585), (0, .855, -.45, .690), (0, .800, -1.20, .690), (0, .660, -1.80, .470)], C), spl("topline", [(0, 1.080, .55, .330), (0, 1.265, -.15, .380), (0, 1.300, -.80, .390), (0, 1.090, -1.45, .380)], C, .20)]
    neck = [spl("neck", [(0, .900, .60, .500), (.01, .985, 1.05, .440), (.02, 1.020, 1.35, .380)], C, .16)]
    legs, skin = [], []
    def digits(n, o, yaw, fan, r0, l, palm):
        """Thin hand or foot: palm, spread fingers with a knuckle, small pale claws."""
        k = [ball("palm", R(palm[0]), R(palm[1]), SK)]
        for i, (a, f, x) in enumerate(fan):
            d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); b = V(x, 0, palm[0][2]+palm[1][2]*.30); q = lambda t, y: b+d*l*f*t+V(0, y, 0)
            k.append(spl(f"finger{i}", [(*q(0, .075), r0), (*q(.42, .105), r0*.92), (*q(.78, .062), r0*.82), (*q(1, .045), r0*.62)], SK, .025)); k.append(spl(f"claw{i}", [(*q(.97, .050), r0*.50), (*q(1.22, .022), .0125)], CL, .004))
        return grp(n, k, at=R(o), rotate=[0, yaw, 0])
    for q, sg, dz in (("L", 1, .10), ("R", -1, -.10)):
        w = V(sg*.440, .205, 1.02+dz); e = V(sg*.560, .430, .55+dz*.4)
        legs += [B.muscle("shoulder"+q, (sg*.33, .98, .55), (sg*.53, .48, .60+dz*.3), .34, .62, C, .14, long=1.20), spl("fore"+q, [(*e, .185), (*(e*.55+w*.45), .150), (*w, .098)], C, .08)]
        skin += [spl("wrist"+q, [(*(w-V(0, -.03, .05)), .080), (*(w+V(0, -.10, .06)), .068)], SK, .02), digits("hand"+q, w+V(0, -.195, .10), sg*8, [(-34, .82, -.075), (-11, 1.0, -.030), (11, 1.0, .030), (34, .82, .075)], .043, .30, ((0, .085, 0), (.215, .115, .235)))]
        h = V(sg*.610, .110, -1.02-dz)
        legs += [B.muscle("haunch"+q, (sg*.36, 1.00, -1.30-dz*.5), (sg*.66, .46, -.72-dz*.7), .60, 1.10, C, .16, long=1.25), spl("shin"+q, [(sg*.64, .40, -.78-dz, .24), (sg*.63, .26, -1.00-dz, .155), (*h, .110)], C, .10)]
        skin += [spl("sole"+q, [(*(h+V(0, -.015, -.04)), .090), (*(h+V(sg*.03, -.030, .30)), .078), (*(h+V(sg*.07, -.030, .55)), .085)], SK, .02), digits("foot"+q, h+V(sg*.08, -.110, .62), sg*10, [(-30, .70, -.085), (-13, .98, -.045), (2, 1.05, 0), (17, .98, .045), (36, .72, .085)], .046, .36, ((0, .085, 0), (.250, .120, .270)))]
    at, ro, ln = (.022, 1.030, .985), (11, 12, -4), 1.62; h = B.Head(C)
    h.mass(ball("cranium", [0, .040, .27], [.56, .52, .66], C), ball("cheek", [.155, -.080, .33], [.36, .40, .48], C, blend=.07, **m_), ball("brow", [.118, .105, .46], [.18, .12, .24], C, blend=.06, **m_),
           spl("snout", [(0, -.005, .44, .218), (0, -.034, .58, .182), (0, -.050, .70, .146), (0, -.058, .755, .116)], C, .06), ball("lip", [.056, -.105, .710], [.142, .145, .190], C, blend=.03, **m_), spl("jaw", [(0, -.175, .36, .130), (0, -.192, .52, .092), (0, -.182, .640, .062)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.17, .070, .515), 58, 10, .062, .056, .052, 0, "#2c1912", C, "#57392a", (.98, .98), .008, face=.10)
    ear = lambda c, i, **w: grp("ear", [ball("shell", [0, .170, 0], [.330, .400, .095], c), ball("root", [0, -.010, -.01], [.150, .170, .110], c, blend=.05), ball("bowl", [0, .180, .062], [.262, .330, .125], i, mode="sub", blend=.012), ball("fold", [.030, .060, .030], [.055, .150, .050], c, blend=.02)], at=[.205, .215, .185], rotate=[-12, 38, -24], blend=.02, **m_, **w)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.112, .086, .080], SD), ball("nostril", [.032, -.004, .028], [.028, .025, .034], "#7a4440", mode="sub", **m_), box("cleft", [0, -.026, .03], [.008, .05, .03], "#7a4440", mode="sub")], at=[0, -.030, .860])]
    deep = [line("smile", hF, side(), [(.795, -.140), (.73, -.172), (.64, -.178), (.56, -.150)], .0095, "#6b4a3c", .014, 9, **m_), B.groove("philtrum", hF, front, [(0, -.055), (0, -.11), (0, -.165)], [.008, .009, .008], "#6b4a3c", .012), *[ball(f"whisker{i}", R(hF.hits([side()(z, y)])[0][0]), [.018]*3, "#6b4a3c", **m_) for i, (z, y) in enumerate(((.67, -.060), (.725, -.075), (.64, -.100), (.70, -.115)))]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .14
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg); j = .04*sg
        o = .10*sg; tf += [line(f"thigh{sg}", F, v, [(-1.18-o, 1.30), (-.66-o, 1.14), (-.36-o, .84), (-.40-o, .52)], .060, C, .052, 9, blend=.11), line(f"arm{sg}", F, v, [(.30+o*.5, 1.12), (.17+o*.5, .88), (.22+o*.5, .64), (.38+o*.5, .47)], .046, C, .040, 9, blend=.09)]
        tf += soft(f"haunch{sg}", F, v, [(-1.62, .66, -.12, -.30), (-1.40+j, .56, -.12, -.28)], .100, C, .30, .8)
    tf += soft("rump", F, back, [(-.16, .98, -.02, -.28), (.17, .96, .02, -.28)], .095, C, .22, .8)
    pale = [patches("belly", [*core, *neck], [ball("a", [0, .20, -.35], [1.10, .74, 2.6], PA), ball("chest", [0, .45, 1.20], [.70, .66, .90], PA), *[ball(f"lock{i}", [sg*x, y, z], [.18, .42, .24], PA, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.30, .66, 1.16, 16), (.40, .52, .30, 30), (.44, .50, -.05, 30), (.44, .50, -.42, 30)))]], PA, .022, blend=.05),
            H("Throat", [patches("chin", mass, [ball("under", [0, -.290, .42], [.36, .20, .74], PA)], PA, .009, blend=.02)])]
    # tail: thick at the root, once round the right side of the body, ringed all the way
    tp = [(0, .600, -1.95, .195), (.04, .400, -2.42, .165), (.24, .205, -2.90, .148), (.64, .142, -3.08, .138), (1.02, .124, -2.62, .122), (1.24, .110, -2.12, .106), (1.31, .098, -1.52, .092), (1.29, .086, -.92, .078), (1.20, .074, -.36, .064), (1.06, .062, .12, .050), (.95, .052, .42, .034)]
    cv = curve(tp, 20); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); tail = [spl("tail", tp, SK2, .02)]; u, i = .34, 0
    while u < sl[-1]-.12:
        q, d = at_(u), unit(at_(u+.02)[:3]-at_(u-.02)[:3]); g = q[3]*.52; tail.append(rod(f"ring{i}", q[:3]-d*g*.5, q[:3]+d*g*.5, q[3]+.020-.008*u/sl[-1], SK2, round=.55)); u += q[3]*.98+.030; i += 1
    fl = box("ground", [0, -2, 0], [16, 4, 16], SK, mode="sub")
    Ls = [("Meat", inflate(core, -.11, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, H("Lines", cuts(deep), mode="sub"), H("Eyelids", ec, blend=.02), *tf])], .85), ("Fur_pale", pale, .85), ("Skin_ears_tail", [H("Face", [ear(SK, SK2), *nose]), grp("limbs", [*skin, *tail, fl])], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    animal_out(AN+"rat", "c03", "Brown rat on all fours, the back arched, the head forward and a little turned, its long tail laid close round the body. Drawn in units of 5 cm inside a shrunk group. Mass: pear-shaped trunk, heavy haunches, folded thin limbs, head a long wedge that ends in a pink nose. Bare skin is a layer of its own: large thin cupped ears, hands with four fingers, long feet with five toes, a tail of overlapping rings. Cut: ear bowls, lids, mouth, nostrils. Added: pale belly and throat with a tufted border, a few large tufts. Mirror: head; the legs stride.",
               "rat", ["pet rat"], ["garden"], Ls, {"Meat": "meat", "Fur_brown": FUR(), "Fur_pale": FUR(), "Skin_ears_tail": "skin", "Obsidian_eyes": "obsidian"}, .05)
    head_spot(AN+"rat", "c03", V(at)+rot(ro)@(V(0, .155, .33)*ln), .54*ln, .05, facing(ro))


# ================================================================ tiger
def gather(C, fore, hind, t, th, pf, ph, HN, b1, b2):
    """Four legs from joints given for the +x side: fore = (top, sho, elb, wri, foot), hind = (hip, but, sti, hock, foot), then the stride (l, r) of each pair."""
    legs, claws, J = [], [], {}
    for q, src, names, f, r, paw, b in (("f", fore, ("top", "sho", "elb", "wri", "foot"), B.foreleg, t, pf, b1), ("h", hind, ("hip", "but", "sti", "hock", "foot"), B.hindleg, th, ph, b2)):
        for n, sg, dz in ((q+"l", 1, src[-1][0]), (q+"r", -1, src[-1][1])):
            J[n] = {k: (sg*x, y, z+dz*(0, 0, .25, .8, 1)[i]) for i, (k, (x, y, z)) in enumerate(zip(names, src[:-1]))}
            a, c = f(n, J[n], r, C, paw=dict(toes=4, turn=4, horn=HN, **paw), blend=b); legs += a; claws += c
    return legs, claws, J
def tiger():
    C, K, W, N, HN = "#e3954a", "#2c2523", "#f4ecdf", "#c98078", "#4a423c"; g = np.random.default_rng(5)
    core = B.trunk([(.695, .45, .172), (.675, .28, .208), (.680, .05, .200), (.700, -.20, .188), (.720, -.42, .182), (.725, -.58, .135)], [(.880, .38, .072), (.838, .20, .072), (.815, -.05, .075), (.838, -.32, .080), (.815, -.54, .072)], C, [(.545, .42, .120), (.515, .15, .128), (.540, -.10, .112), (.600, -.32, .090)], C, .07)
    legs, claws, J = gather(C, ((.095, .885, .26), (.150, .660, .46), (.148, .500, .275), (.128, .235, .330), (.132, 0, .372), (.075, -.055)), ((.105, .830, -.36), (.092, .760, -.57), (.160, .520, -.30), (.128, .255, -.590), (.132, 0, -.510), (-.085, .085)), .072, .074, dict(w=.172, l=.215, h=.098, claw=.004), dict(w=.158, l=.205, h=.092, claw=.004), HN, .050, .055)
    neck = [spl("neck", [(0, .720, .40, .195), (0, .785, .55, .180), (.008, .850, .69, .160)], C, .07), spl("throat", [(0, .600, .47, .150), (0, .690, .60, .138), (.008, .790, .72, .120)], C, .07)]
    at, ro, ln = (.012, .905, .690), (7, 13, -2), .375; h = B.Head(C)
    h.mass(ball("cranium", [0, .085, .28], [.68, .58, .66], C), ball("cheek", [.215, -.075, .30], [.44, .50, .46], C, blend=.08, **m_), ball("brow", [.140, .180, .490], [.24, .17, .26], C, blend=.07, **m_),
           spl("muzzle", [(0, -.050, .46, .215), (0, -.070, .74, .165)], C, .06), spl("bridge", [(0, .165, .54, .115), (0, .095, .72, .098), (0, .045, .850, .080)], C, .05), spl("jaw", [(0, -.180, .30, .165), (0, -.225, .60, .112)], C, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.165, .085, .60), 30, 6, .072, .048, .042, 12, "#d8b04a", C, "#201917", (.70, .78), .010, face=.42)
    ear = lambda sg: grp("ear", [ball("shell", [0, .080, 0], [.270, .330, .120], C), ball("back", [0, .088, -.022], [.258, .320, .110], K), ball("root", [0, -.030, .01], [.240, .170, .150], C, blend=.03), ball("bowl", [0, .100, .072], [.190, .240, .120], "#e9d9c4", mode="sub", blend=.012)], at=[.262, .305, .215], rotate=[-8, 22, -28], blend=.03, **m_)
    # white of the face: pads, chin, cheeks, the patch over each eye
    pads = [ball("pad", [.092, -.105, .800], [.250, .225, .270], W, **m_), ball("between", [0, -.090, .845], [.13, .14, .17], W, blend=.03), ball("chin", [0, -.262, .690], [.330, .170, .280], W, blend=.025), ball("lip_side", [.185, -.150, .640], [.18, .19, .30], W, blend=.05, **m_)]
    PF = B.Hide([*mass, *pads]); cut = [("philtrum", front, [(0, .02), (0, -.06), (0, -.120), (0, -.172)], .010, {}), ("smile", front, [(0, -.170), (.050, -.208), (.120, -.222), (.190, -.205), (.245, -.170)], .012, m_)]
    pads += [B.groove(n, PF, v, q, [w*x for x in np.interp(np.linspace(0, 1, len(q)), (0, .7, 1), (1, 1, .7))], "#4a2f2a", .016, **k) for n, v, q, w, k in cut]
    pads += [ball(f"whisker{i}", R(PF.hits([look((.09, -.10, .80), 24)(x, y)])[0][0]), [.018]*3, "#6b5348", mode="sub", **m_) for i, (x, y) in enumerate(((.005, .030), (.055, .036), (.020, -.010), (.072, -.006), (.045, -.046)))]
    face = [patches("cheeks", mass, [ball("side", [.330, -.150, .36], [.32, .40, .46], W, rotate=[0, 0, 10], **m_), ball("under", [0, -.330, .40], [.50, .26, .70], W), ball("over_eye", [.150, .190, .57], [.21, .125, .24], W, rotate=[0, 0, 14], **m_)], W, .010, blend=.03)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.170, .100, .090], N), ball("point", [0, -.030, .004], [.080, .080, .076], N, blend=.025), ball("nostril", [.050, -.014, .034], [.042, .028, .036], "#5a302c", mode="sub", **m_)], at=[0, .022, .915], rotate=[-12, 0, 0])]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07
    tp = [(0, .790, -.600, .064), (0, .720, -.760, .056), (.008, .530, -.880, .050), (.020, .330, -.960, .047), (.035, .215, -1.085, .045), (.045, .225, -1.240, .044), (.045, .330, -1.340, .043), (.040, .430, -1.360, .026)]
    tail = [spl("tail", tp, C, .05)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); tf, wt, st = [], [], []
    for sg in (1, -1):
        v = inside(at, ro, ln, side(sg)); j = .02*sg
        wt += soft(f"ruff{sg}", F, v, [(.33, -.10+j, -.24, -.24), (.38, -.22-j, -.20, -.26), (.42, -.33, -.13, -.24)], .036, W, .12, .6)
        tf += soft(f"cheek{sg}", F, v, [(.24, .06-j, -.26, -.20)], .036, C, .12, .6)
        tf += soft(f"elbow{sg}", F, side(sg), [(.215+j, .500, -.050, -.070)], .032, C, .3, .6)
    # white under the body and on the inside of the legs
    white = [patches("under", [*core, *neck, *[x for x in legs if x["name"][3:] in ("point", "triceps")]], [spl("belly", [(0, .47, .52, .115), (0, .395, .30, .125), (0, .365, .05, .125), (0, .400, -.16, .115), (0, .47, -.31, .078)], W), ball("chest", [0, .60, .66], [.24, .34, .30], W), ball("throat", [.01, .74, .82], [.24, .26, .26], W)], W, .008, blend=.03)]
    for q, sg in (("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1)):
        f = q[0] == "f"; a, b = (V(J[q][k]) for k in (("elb", "wri") if f else ("sti", "hock"))); d = V(-sg*.062, 0, .012 if f else .035)
        white.append(patches("inner_"+q, [x for x in legs if x["name"] in ((q+"_forearm", q+"_joint", q+"_shank") if f else (q+"_gaskin", q+"_joint", q+"_shank"))], [spl("s", [(*(a*.9+b*.1+d*1.35), .062), (*(b*.8+a*.2+d*1.05), .048), (*(b*V(1, .55, 1)+d), .040)], W)], W, .007))
    # stripes: from the spine down the flank, each its own width and length, the two sides unlike
    zt = lambda z: (.56-z)/1.20; body = wrap([(0, .69, .56), (0, .69, 0), (0, .70, -.64)])
    ST = lambda n, v, pts, w, F_=F, rise=.013: st.append(B.mark(n, F_, v, pts, w, K, rise))
    for sg in (1, -1):
        rows = ((.235, -4, 92, .02, .016), (.145, 10, 126, .03, .022), (.050, -8, 100, .01, .018), (-.035, 12, 136, .05, .024), (-.120, -8, 112, .04, .020), (-.205, 10, 134, .07, .025), (-.290, -8, 104, .07, .021), (-.375, 9, 122, .10, .026), (-.455, -7, 100, .10, .021), (-.530, 8, 108, .11, .022))
        for i, (z, a0, a1, lean, w) in enumerate(rows):
            z += .016*sg+g.uniform(-.014, .014); a1 += g.uniform(-16, 10); u = [0, .30, .62, 1]; b = g.uniform(-.014, .014)
            ST(f"flank{sg}{i}", body, [(zt(z+lean*x*x+b*math.sin(math.pi*x)), sg*(a0+(a1-a0)*x)) for x in u], [w*.6 if a0 < 0 else 0, w, w*.9, 0])
            if i in ((2, 5, 7) if sg > 0 else (1, 4, 8)):      # a split stripe
                ST(f"split{sg}{i}", body, [(zt(z-.004+lean*.12), sg*(a0+(a1-a0)*.34)), (zt(z-.036+lean*.30), sg*(a0+(a1-a0)*.62)), (zt(z-.044+lean*.7), sg*(a0+(a1-a0)*1.02))], [w*.7, w*.75, 0])
        for i, (z, a0, a1, w) in enumerate(((.095, 140, 88, .017), (-.080, 146, 98, .018), (-.165, 136, 88, .015))): ST(f"rise{sg}{i}", body, [(zt(z+.012*sg), sg*a0), (zt(z-.012), sg*(a0+a1)/2), (zt(z-.006), sg*a1)], [0, w, 0])
        for i, (z, y0, y1, w) in enumerate(((.400, .830, .600, .018), (.310, .760, .560, .015))): z += .02*sg; ST(f"shoulder{sg}{i}", side(sg), [(z, y0), (z+.012, (y0+y1)/2), (z-.008, y1)], [0, w, 0])
        # legs: bars that come round from the outside
        q = "l" if sg > 0 else "r"
        for nm, ks, bars in (("arm", ("elb", "wri"), ((.18, 20, 138, .015), (.52, 40, 160, .014))), ("leg", ("sti", "hock"), ((-.12, 15, 150, .021), (.18, 5, 140, .020), (.46, 20, 165, .017), (.74, 10, 160, .014)))):
            jj = J[("f" if nm == "arm" else "h")+q]; a, b = (V(jj[k]) for k in ks); lw = wrap([a+(a-b)*.25, (a+b)/2, b], up=(0, 0, 1))
            for i, (u, a0, a1, w) in enumerate(bars): u = (u+.25)/1.25+.02*sg; ST(f"{nm}{sg}{i}", lw, [(u, sg*a0), (u+.030, sg*(a0*.6+a1*.4)), (u+.022, sg*(a0*.25+a1*.75)), (u-.030, sg*a1)], [0, w, w*.9, 0])
    nk = wrap([(0, .75, .40), (0, .80, .55), (.008, .85, .69)]); st += [B.mark(f"neck{i}{sg}", F, nk, [(u, sg*a0), (u+.03, sg*(a0+a1)/2), (u-.05, sg*a1)], [0, .015, 0], K, .013) for i, (u, a0, a1) in enumerate(((.18, 8, 96), (.50, 20, 118))) for sg in (1, -1)]
    TF = B.Hide(tail); ta = wrap([p[:3] for p in tp], up=(0, 0, -1)); st += [B.lay(f"tail_ring{i}", TF, ta, [(u, a) for a in range(0, 400, 40)], .036, -.026, K) for i, u in enumerate((.17, .28, .39, .50, .60, .70, .80))]
    st.append(spl("tail_tip", [(*tp[-2][:3], .036), (.043, .375, -1.354, .050), (.040, .420, -1.360, .044), (.036, .470, -1.352, .014)], K))
    # face: bars over the brow and round the cheek; left and right a little different
    top = look((0, .16, .32), 0, 50); hs = []
    HM = lambda n, v, pts, w: hs.append(B.mark(n, hF, v, pts, w, K, .019))
    HM("mid", top, [(0, -.080), (.006, .00), (-.004, .075)], [0, .015, 0])
    for sg in (1, -1):
        j = .008*sg; ck = look((sg*.2, -.05, .34), sg*64, 0)
        for i, (x0, y0, x1, y1, x2, y2, w) in enumerate(((.040, -.015, .095, .020, .150, -.030, .022), (.030, .065, .105, .092, .190, .040, .024), (.040, .150, .115, .170, .200, .120, .024), (.040, .235, .105, .250, .175, .215, .021))): HM(f"brow{sg}{i}", top, [(sg*x0, y0+j), (sg*x1, y1-j), (sg*x2, y2+j)], [w*.5, w, 0])
        for i, (a, w) in enumerate((([(.16, .150), (.10, .040), (.09, -.080), (.14, -.180)], .018), ([(.04, .120), (-.03, .000), (-.03, -.120), (.02, -.230)], .020), ([(-.26, -.045), (-.17, -.070), (-.09, -.055)], .012))): HM(f"cheek{sg}{i}", ck, [(-sg*x, y+j) for x, y in a], [0, w, w*.9, 0][:len(a)-1]+[0])
    Ls = [("Meat", inflate(core, -.035, "#a8443c"), .6), ("Fur_orange", [grp("coat", [*coat, H("Head", [*ec, ear(1)], blend=.006), *tail, *tf])], .85), ("Fur_white", [grp("white", [*white, *wt]), H("Face", face), H("Muzzle", pads)], .85), ("Fur_black_stripes", [grp("stripes", st), H("Face_stripes", hs)], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"tiger", "c02", "Tiger standing in stride, calm, the heavy head level with its back and a little turned. Mass: long deep trunk with a hanging belly, shoulder blades above the back, thick forelegs, big round paws, true elbow, wrist, stifle and hock; broad head with cheek ruff, short deep muzzle and small round ears. Cut: ear bowls, lids, mouth, nostrils, whisker beds. Added: stripes as flat raised lenses that follow the body from the spine down, thick to thin, some split, left and right unlike; white belly, throat, inner legs, cheeks, brows and muzzle proud of the coat; ringed tail. Mirror: head; the legs stride.",
               "tiger", ["big cat"], ["forest"], Ls, {"Meat": "meat", "Fur_orange": FUR(), "Fur_white": FUR(), "Fur_black_stripes": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"tiger", "c02", V(at)+rot(ro)@(V(0, .23, .30)*ln), .66*ln, 1, facing(ro))


# ================================================================ fox (drawn at 1 / FOX of life, legs up to the belly like a cat's)
FOX = .45
def fox():
    C, C2, K, W, N, HN = "#dc7d42", "#c96f39", "#39312e", "#f3ebdf", "#211b1a", "#2c2522"
    core = B.trunk([(.680, .24, .098), (.670, .12, .112), (.675, 0, .106), (.695, -.14, .098), (.710, -.27, .096), (.712, -.36, .072)], [(.778, .20, .046), (.768, .05, .046), (.768, -.10, .046), (.778, -.25, .050), (.745, -.37, .045)], C, [(.585, .23, .066), (.575, .10, .068), (.602, -.06, .058), (.642, -.20, .048)], C, .042)
    legs, claws, J = gather(C, ((.045, .790, .150), (.066, .645, .265), (.070, .545, .155), (.060, .270, .180), (.062, 0, .204), (.045, -.030)), ((.052, .735, -.230), (.046, .680, -.370), (.080, .540, -.190), (.062, .275, -.385), (.064, 0, -.343), (-.060, .040)), .0315, .0340, dict(w=.076, l=.108, h=.046, claw=.008), dict(w=.070, l=.100, h=.044, claw=.008), HN, .028, .030)
    neck = [spl("neck", [(0, .705, .19, .112), (0, .800, .275, .106), (.006, .890, .345, .092)], C, .05), spl("throat", [(0, .610, .26, .084), (0, .700, .345, .090), (.006, .810, .385, .076)], C, .05)]
    at, ro, ln = (.012, .940, .325), (6, 16, -3), .315; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .23], [.58, .46, .54], C), ball("cheek", [.195, -.070, .200], [.36, .37, .40], C, blend=.07, **m_), ball("brow", [.105, .125, .415], [.19, .12, .20], C, blend=.06, **m_),
           spl("muzzle", [(0, -.040, .40, .140), (0, -.076, .60, .096), (0, -.084, .815, .070)], C, .05), spl("bridge", [(0, .072, .44, .078), (0, .000, .64, .052), (0, -.030, .850, .045)], C, .04), ball("flew", [.042, -.108, .730], [.095, .100, .28], C, blend=.03, **m_), spl("jaw", [(0, -.140, .26, .105), (0, -.166, .50, .064), (0, -.158, .735, .043)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.135, .062, .49), 34, 6, .062, .044, .038, 12, "#cf8a35", C, "#251a16", (.62, .95), .010, face=.38)
    pale = patches("cheeks", mass, [ball("side", [.250, -.135, .30], [.34, .24, .36], W, rotate=[0, 0, 20], **m_), ball("jowl", [.300, -.120, .17], [.24, .28, .26], W, **m_), ball("lip", [.105, -.128, .60], [.17, .120, .56], W, **m_), ball("under", [0, -.235, .48], [.34, .19, .86], W), ball("tip", [0, -.135, .84], [.17, .090, .20], W)], W, .010, blend=.012)
    PF = B.Hide(bigger(mass, .010)); gr = (("lip", side(), [(.48, -.122), (.55, -.142), (.64, -.146), (.76, -.140), (.83, -.128)], .009, m_), ("philtrum", front, [(0, -.02), (0, -.07), (0, -.115), (0, -.140)], .007, {}), ("lip_front", front, [(0, -.140), (.030, -.150), (.075, -.142)], .008, m_))
    face = [grp("pale", [pale, *[B.groove(n, PF, v, q, w, N, .013, **k) for n, v, q, w, k in gr]])]
    deep = cuts([B.groove(n, hF, v, q, w*1.7, N, .024, **k) for n, v, q, w, k in gr])
    E = dict(at=[.205, .215, .150], rotate=[-4, 22, -17], blend=.035, **m_)
    ear = grp("ear", [spl("shell", [(0, -.07, 0, .135), (0, .10, 0, .146), (0, .27, -.010, .104), (0, .40, -.016, .052), (0, .475, -.018, .020)], C), spl("cup", [(0, .02, .150, .085), (0, .13, .148, .122), (0, .27, .116, .084), (0, .40, .062, .028)], "#eadfd0", .010, mode="sub"), box("back", [0, .2, -.260], [1, 1.4, .36], C, mode="sub", blend=.03)], **E)
    back_ = grp("ear_back", [spl("shell", [(0, .13, -.012, .138), (0, .27, -.022, .098), (0, .40, -.028, .047), (0, .470, -.030, .018)], K), box("front", [0, .2, .42], [1, 1.4, .84], K, mode="sub"), box("flat", [0, .2, -.268], [1, 1.4, .36], K, mode="sub", blend=.03), box("low", [0, -.10, 0], [1, .40, 1], K, mode="sub", rotate=[0, 0, 12])], **{**E, "blend": 0})
    tear = B.mark("tear", hF, side(), [(.52, .030), (.60, -.020), (.68, -.050)], [0, .013, 0], K, .010, **m_)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.100, .078, .085], N), ball("bridge", [0, .020, -.030], [.074, .050, .08], N, blend=.015), ball("nostril", [.027, .002, .033], [.028, .024, .035], "#080505", mode="sub", **m_)], at=[0, -.036, .892]), B.lay("under_nose", PF, front, [(0, -.03), (0, -.07), (0, -.115)], [.010]*3, -.003, N)]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .042
    tp = [(0, .705, -.350, .048), (0, .672, -.450, .072), (.010, .570, -.610, .106), (.022, .440, -.780, .120), (.034, .330, -.930, .098), (.040, .262, -1.050, .052), (.040, .235, -1.115, .016)]
    tail = [spl("tail", tp, C, .04)]
    bare = [x for x in legs if not x["name"].endswith(("_paw", "_shank", "_joint"))]; coat = [*core, *neck, *bare, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    for sg in (1, -1):
        v = side(sg); u = inside(at, ro, ln, side(sg)); j = .012*sg
        tw += soft(f"cheek_ruff{sg}", F, u, [(.25, -.06+j, -.30, -.14), (.27-j, -.17, -.26, -.22), (.33, -.26, -.18, -.24)], .028, W, .12, .6)
        tf += soft(f"neck_ruff{sg}", F, v, [(.255+j, .800, -.070, -.095), (.275, .690, -.065, -.100), (.170-j, .700, -.070, -.095)], .034, C, .22, .6)
        tf += soft(f"flank{sg}", F, v, [(.02+j, .625, -.075, -.060), (-.12-j, .660, -.075, -.075)], .028, C, .2, .7)
        tf += soft(f"ham{sg}", F, v, [(-.330, .660, -.035, -.095)], .028, C, .4)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1)); tf += soft("brush", F, tt, [(.30, 95, .24, 8), (.34, -95, .24, -8), (.26, 175, .24, 6), (.42, 135, .22, 6), (.44, -140, .22, -8), (.40, 20, .22, 8)], .046, C, .18, .7)
    # white: bib, belly, tail end with pointed borders
    white = [patches("bib", [*core, *neck, *[x for x in legs if "point" in x["name"]]], [ball("throat", [.01, .77, .47], [.17, .30, .20], W), ball("chest", [0, .640, .39], [.17, .28, .18], W), spl("under", [(0, .555, .29, .052), (0, .500, .14, .056), (0, .535, -.03, .052), (0, .585, -.17, .046)], W), *locks([(.072, .640, .370, 14), (-.072, .640, .370, -14), (.078, .745, .420, 12), (-.074, .745, .420, -12)], .050, .16, .14, W)], W, .006, blend=.012),
             patches("tail_end", tail, [ball("end", [.040, .230, -1.110], [.34, .30, .34], W), *[ball(f"lock{i}", R(p), [.050, .050, .180], W, rotate=[38, 0, 0]) for i, p in enumerate([(.115, .315, -.965), (-.045, .330, -.970), (.035, .405, -.975), (.080, .255, -.930), (.000, .250, -.925)])]], W, .008, blend=.010)]
    WF = B.Hide([*coat, white[0]]); white += soft("tuft", WF, front, [(-.055, .800, -.004, -.115), (.065, .800, .004, -.115), (.005, .755, .004, -.125), (-.040, .665, .004, -.105), (.038, .655, -.004, -.105)], .032, W, .30, .5)
    # black stockings: the lower legs are solid of their own
    black = []
    for q, y, a, b, rr in (("fl", .400, "elb", "wri", .025), ("fr", .400, "elb", "wri", .025), ("hl", .330, "sti", "hock", .026), ("hr", .330, "sti", "hock", .026)):
        p0, p1 = V(J[q][a]), V(J[q][b]); d = unit(p1-p0); c = p0+(p1-p0)*(p0[1]-y)/(p0[1]-p1[1]); M = basis(-d, (0, 0, 1))
        spots = [box("s", R(c+d*.2), [.20, .40, .20], K, rotate=euler(M)), box("foot", [c[0], .10, p1[2]+.02], [.14, .24, .34], K), *[ball(f"lock{i}", R(c+M@V(rr*math.sin(e), .006*(-1)**i, rr*math.cos(e))), [.036, .115, .036], K, rotate=euler(M)) for i, e in enumerate(np.radians([10, 82, 154, 226, 298]))]]
        black.append(patches("stocking_"+q, [x for x in legs if x["name"][:2] == q and x["name"].split("_")[1] in ("forearm", "gaskin", "tendon", "joint", "shank", "paw")], spots, K, .005, blend=.010))
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_orange", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", [*ec, ear], blend=.004), *tf])], .85), ("Fur_white", [grp("white", [*white, *tw]), H("Face", face)], .85), ("Fur_black_legs", [grp("black", black), H("Ear_backs", [back_, tear])], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"fox", "c02", "Red fox standing, alert and calm, the head turned a little. Drawn larger inside a shrunk group. Mass: slim trunk on long thin legs with true elbow, wrist, stifle and hock; head a flat wedge with a narrow muzzle and very large upright ears; a brush of a tail nearly as long as the body, thickest past its middle. Cut: ear cups, lids, lips, nostrils. Added: black stockings and ear backs, white bib, belly, cheeks and tail end, all proud of the coat with pointed borders; tufts at cheek, neck, flank and brush. Mirror: head; the legs stride.",
               "fox", ["vixen", "red fox"], ["forest"], Ls, {"Meat": "meat", "Fur_orange": FUR(), "Fur_white": FUR(), "Fur_black_legs": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, FOX)
    head_spot(AN+"fox", "c02", V(at)+rot(ro)@(V(0, .185, .28)*ln), .56*ln, FOX, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("wolf", "rat", "tiger", "fox", "sheep", "police", "king", "lettuce", "raisins")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
