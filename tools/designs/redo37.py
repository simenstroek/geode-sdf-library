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
            a, c = f(n, J[n], r, C, paw=dict(toes=4, turn=4, horn=HN, **paw), blend=b); legs += a; c[0]["at"][1] += round(.04*r*2, 5); claws += c
    return legs, claws, J
def tiger():
    C, K, W, N, HN = "#e3954a", "#2c2523", "#f4ecdf", "#c98078", "#4a423c"; g = np.random.default_rng(5)
    core = B.trunk([(.695, .45, .172), (.675, .28, .208), (.680, .05, .200), (.700, -.20, .188), (.720, -.42, .182), (.725, -.58, .135)], [(.880, .38, .072), (.838, .20, .072), (.815, -.05, .075), (.838, -.32, .080), (.815, -.54, .072)], C, [(.545, .42, .120), (.515, .15, .128), (.540, -.10, .112), (.600, -.32, .090)], C, .07)
    legs, claws, J = gather(C, ((.095, .885, .26), (.150, .660, .46), (.148, .500, .275), (.128, .235, .330), (.132, 0, .372), (.075, -.055)), ((.105, .830, -.36), (.092, .760, -.57), (.160, .520, -.30), (.128, .255, -.590), (.132, 0, -.510), (-.085, .085)), .072, .074, dict(w=.172, l=.215, h=.098, claw=.007), dict(w=.158, l=.205, h=.092, claw=.007), HN, .050, .055)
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
    D = .115
    def low(sh):
        for x in sh:
            for q in x.get("points", []): q[1] -= D
            if "at" in x: x["at"][1] = round(x["at"][1]-D, 5)
        return sh
    core = B.trunk([(.680, .24, .106), (.670, .12, .120), (.675, 0, .116), (.695, -.14, .107), (.710, -.27, .102), (.712, -.36, .076)], [(.778, .20, .046), (.768, .05, .046), (.768, -.10, .046), (.778, -.25, .050), (.745, -.37, .045)], C, [(.585, .23, .066), (.575, .10, .068), (.602, -.06, .058), (.642, -.20, .048)], C, .042); low(core)
    legs, claws, J = gather(C, ((.045, .675, .150), (.068, .530, .265), (.072, .435, .155), (.062, .215, .180), (.062, 0, .204), (.045, -.030)), ((.052, .620, -.230), (.046, .565, -.370), (.082, .430, -.185), (.064, .225, -.380), (.064, 0, -.343), (-.060, .040)), .0315, .0340, dict(w=.076, l=.108, h=.046, claw=.008), dict(w=.070, l=.100, h=.044, claw=.008), HN, .028, .030)
    neck = [spl("neck", [(0, .705, .19, .112), (0, .800, .275, .106), (.006, .890, .345, .092)], C, .05), spl("throat", [(0, .610, .26, .084), (0, .700, .345, .090), (.006, .810, .385, .076)], C, .05)]; low(neck)
    at, ro, ln = (.012, .825, .325), (6, 16, -3), .315; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .23], [.58, .46, .54], C), ball("cheek", [.195, -.070, .200], [.36, .37, .40], C, blend=.07, **m_), ball("brow", [.105, .125, .415], [.19, .12, .20], C, blend=.06, **m_),
           spl("muzzle", [(0, -.040, .40, .140), (0, -.076, .60, .096), (0, -.084, .815, .070)], C, .05), spl("bridge", [(0, .072, .44, .078), (0, .000, .64, .052), (0, -.030, .850, .045)], C, .04), ball("flew", [.042, -.108, .730], [.095, .100, .28], C, blend=.03, **m_), spl("jaw", [(0, -.140, .26, .105), (0, -.166, .50, .064), (0, -.158, .735, .043)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.135, .062, .49), 34, 6, .062, .044, .038, 12, "#cf8a35", C, "#251a16", (.62, .95), .010, face=.38)
    pale = patches("cheeks", mass, [ball("side", [.250, -.135, .30], [.34, .24, .36], W, rotate=[0, 0, 20], **m_), ball("jowl", [.300, -.120, .17], [.24, .28, .26], W, **m_), ball("lip", [.105, -.128, .60], [.17, .120, .56], W, **m_), ball("under", [0, -.235, .48], [.34, .19, .86], W), ball("tip", [0, -.135, .84], [.17, .090, .20], W)], W, .010, blend=.012)
    PF = B.Hide(bigger(mass, .010)); gr = (("lip", side(), [(.48, -.122), (.55, -.142), (.64, -.146), (.76, -.140), (.83, -.128)], .009, m_), ("philtrum", front, [(0, -.02), (0, -.07), (0, -.115), (0, -.140)], .007, {}), ("lip_front", front, [(0, -.140), (.030, -.150), (.075, -.142)], .008, m_))
    face = [grp("pale", [pale, *[B.groove(n, PF, v, q, w, N, .013, **k) for n, v, q, w, k in gr]])]
    deep = cuts([B.groove(n, hF, v, q, w*1.7, N, .024, **k) for n, v, q, w, k in gr])
    E = dict(at=[.205, .215, .150], rotate=[-4, 24, -20], blend=.035, **m_)
    ear = grp("ear", [spl("shell", [(0, -.07, 0, .135), (0, .10, 0, .146), (0, .24, -.010, .106), (0, .355, -.016, .056), (0, .430, -.018, .024)], C), spl("cup", [(0, .02, .150, .085), (0, .13, .148, .122), (0, .24, .116, .086), (0, .36, .066, .030)], "#eadfd0", .010, mode="sub"), box("back", [0, .2, -.260], [1, 1.4, .36], C, mode="sub", blend=.03)], **E)
    back_ = grp("ear_back", [spl("shell", [(0, .200, -.022, .112), (0, .255, -.022, .096), (0, .355, -.028, .051), (0, .425, -.030, .022)], K), box("front", [0, .2, .42], [1, 1.4, .84], K, mode="sub"), box("flat", [0, .2, -.268], [1, 1.4, .36], K, mode="sub", blend=.03)], **{**E, "blend": 0})
    tear = B.mark("tear", hF, side(), [(.52, .030), (.60, -.020), (.68, -.050)], [0, .013, 0], K, .010, **m_)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.100, .078, .085], N), ball("bridge", [0, .020, -.030], [.074, .050, .08], N, blend=.015), ball("nostril", [.027, .002, .033], [.028, .024, .035], "#080505", mode="sub", **m_)], at=[0, -.036, .892]), B.lay("under_nose", PF, front, [(0, -.03), (0, -.07), (0, -.115)], [.010]*3, -.003, N)]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .042
    tp = [(0, .590, -.350, .048), (0, .560, -.450, .070), (.010, .465, -.600, .098), (.022, .345, -.760, .108), (.034, .250, -.900, .088), (.040, .195, -1.005, .050), (.040, .175, -1.070, .016)]
    tail = [spl("tail", tp, C, .04)]
    bare = [x for x in legs if not x["name"].endswith(("_paw", "_shank", "_joint"))]; coat = [*core, *neck, *bare, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    for sg in (1, -1):
        v = side(sg); u = inside(at, ro, ln, side(sg)); j = .012*sg
        tw += soft(f"cheek_ruff{sg}", F, u, [(.24, -.05+j, -.24, -.15), (.24-j, -.15, -.24, -.22), (.32, -.24, -.16, -.23)], .036, W, .05, .7)
        tf += soft(f"neck_ruff{sg}", F, v, [(.255+j, .685, -.070, -.095), (.275, .575, -.065, -.100), (.170-j, .585, -.070, -.095)], .034, C, .22, .6)
        tf += soft(f"flank{sg}", F, v, [(.02+j, .510, -.075, -.060), (-.12-j, .545, -.075, -.075)], .028, C, .2, .7)
        tf += soft(f"ham{sg}", F, v, [(-.330, .545, -.035, -.095)], .028, C, .4)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1)); tf += soft("brush", F, tt, [(.30, 95, .24, 0), (.34, -95, .24, 0), (.26, 175, .24, 0), (.42, 135, .22, 0), (.44, -140, .22, 0), (.40, 20, .22, 0)], .046, C, .18, .7)
    # white: bib, belly, tail end with pointed borders
    white = [patches("bib", [*core, *neck, *[x for x in legs if "point" in x["name"]]], low([ball("throat", [.01, .800, .46], [.20, .36, .26], W), ball("chest", [0, .640, .39], [.17, .28, .18], W), spl("under", [(0, .555, .29, .052), (0, .500, .14, .056), (0, .535, -.03, .052), (0, .585, -.17, .046)], W), *locks([(.072, .640, .370, 14), (-.072, .640, .370, -14), (.078, .745, .420, 12), (-.074, .745, .420, -12)], .050, .16, .14, W)]), W, .006, blend=.012),
             patches("tail_end", tail, [ball("end", [.040, .165, -1.050], [.34, .30, .34], W), *[ball(f"lock{i}", R(p), [.050, .050, .180], W, rotate=[38, 0, 0]) for i, p in enumerate([(.110, .260, -.905), (-.038, .270, -.905), (.035, .290, -.950), (.080, .175, -.900), (.000, .180, -.870)])]], W, .008, blend=.010)]
    WF = B.Hide([*coat, white[0]]); white += soft("tuft", WF, front, [(-.055, 0.685, -.004, -.115), (.065, 0.685, .004, -.115), (.005, 0.640, .004, -.125), (-.040, 0.550, .004, -.105), (.038, 0.540, -.004, -.105)], .032, W, .30, .5)
    # black stockings: the lower legs are solid of their own
    black = []
    for q, y, a, b, rr in (("fl", .325, "elb", "wri", .025), ("fr", .325, "elb", "wri", .025), ("hl", .270, "sti", "hock", .026), ("hr", .270, "sti", "hock", .026)):
        p0, p1 = V(J[q][a]), V(J[q][b]); d = unit(p1-p0); c = p0+(p1-p0)*(p0[1]-y)/(p0[1]-p1[1]); M = basis(-d, (0, 0, 1))
        spots = [box("s", R(c+d*.2), [.20, .40, .20], K, rotate=euler(M)), box("foot", [c[0], .10, p1[2]+.02], [.14, .24, .34], K), *[ball(f"lock{i}", R(c+M@V(rr*math.sin(e), .006*(-1)**i, rr*math.cos(e))), [.036, .115, .036], K, rotate=euler(M)) for i, e in enumerate(np.radians([10, 82, 154, 226, 298]))]]
        black.append(patches("stocking_"+q, [x for x in legs if x["name"][:2] == q and x["name"].split("_")[1] in ("forearm", "gaskin", "tendon", "joint", "shank", "paw")], spots, K, .005, blend=.010))
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_orange", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", [*ec, ear], blend=.004), *tf])], .85), ("Fur_white", [grp("white", [*white, *tw]), H("Face", face)], .85), ("Fur_black_legs", [grp("black", [*black, box("ground", [0, -2, 0], [9, 4, 9], K, mode="sub")]), H("Ear_backs", [back_, tear])], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"fox", "c02", "Red fox standing, alert and calm, the head turned a little. Drawn larger inside a shrunk group. Mass: slim trunk on long thin legs with true elbow, wrist, stifle and hock; head a flat wedge with a narrow muzzle and very large upright ears; a brush of a tail nearly as long as the body, thickest past its middle. Cut: ear cups, lids, lips, nostrils. Added: black stockings and ear backs, white bib, belly, cheeks and tail end, all proud of the coat with pointed borders; tufts at cheek, neck, flank and brush. Mirror: head; the legs stride.",
               "fox", ["vixen", "red fox"], ["forest"], Ls, {"Meat": "meat", "Fur_orange": FUR(), "Fur_white": FUR(), "Fur_black_legs": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, FOX)
    head_spot(AN+"fox", "c02", V(at)+rot(ro)@(V(0, .185, .28)*ln), .56*ln, FOX, facing(ro))


# ================================================================ sheep
def curls(n, F, v, items, c, seed, wave, blend=.014, sink=.42):
    """Lumpy locks of wool: (a, b, da, db, r) from root to tip in the ray function v; each swings to one side and hooks back, no two alike. c: tones."""
    g = np.random.default_rng(seed); out = []
    for i, (a, b, da, db, q) in enumerate(items):
        s = (1 if g.random() < .5 else -1)*g.uniform(.6, 1.2); l = g.uniform(.78, 1.25); q = q*g.uniform(.82, 1.22); T_ = (0, .27, .55, .82, 1.02); sw = (0, .8, .35, -.75, -.25)
        out.append(B.lay(f"{n}{i}", F, v, [(a+da*l*x+wave[0]*s*w, b+db*l*x+wave[1]*s*w) for x, w in zip(T_, sw)], [q*x for x in (.62, .98, 1.0, .82, .46)], [q*x for x in (-.62, -sink, -sink*.75, -.18, .05)], c[int(g.integers(len(c)))], blend))
    return out
def sheep():
    C, K, KS, HN, SK = ("#ebe1cc", "#e4d9c1"), "#4b4340", "#5a504c", "#2f2a27", "#8d6f67"; W = C[0]; g = np.random.default_rng(3)
    core = B.trunk([(.575, .36, .135), (.565, .18, .165), (.560, -.02, .172), (.570, -.21, .168), (.585, -.34, .135)], [(.680, .30, .070), (.680, .05, .075), (.685, -.20, .078), (.665, -.38, .065)], W, [(.480, .30, .100), (.460, .05, .112), (.475, -.20, .100)], W, .06)
    fleece = [*B.trunk([(.575, .345, .165), (.560, .18, .196), (.555, -.02, .206), (.565, -.21, .202), (.580, -.355, .162)], [(.690, .32, .092), (.690, .05, .094), (.700, -.20, .100), (.670, -.38, .084)], W, [(.470, .32, .110), (.450, .05, .125), (.465, -.20, .112)], W, .07),
              spl("neck", [(0, .640, .34, .160), (0, .740, .415, .134), (.008, .825, .465, .096)], W, .06), spl("bib", [(0, .520, .40, .112), (0, .630, .480, .098)], W, .06),
              *[B.muscle(f"sleeve{sg}", (sg*.105, .56, .30), (sg*.112, .365, .255), .125, .175, W, .05) for sg in (1, -1)], *[B.muscle(f"breech{sg}", (sg*.105, .57, -.32), (sg*.118, .355, -.315), .145, .215, W, .05) for sg in (1, -1)], spl("tail", [(0, .640, -.480, .040), (0, .565, -.530, .048), (.006, .465, -.540, .044), (.010, .405, -.530, .030)], W, .03)]
    legs, horn = [], []; hf = dict(r=.036, h=.046, horn=HN, cloven=True, turn=6)
    for q, sg, dz in (("fl", 1, .030), ("fr", -1, -.022)):
        a, b = B.foreleg(q, dict(top=(sg*.07, .66, .24), sho=(sg*.105, .52, .36), elb=(sg*.108, .40, .245), wri=(sg*.100, .225, .275+dz*.8), fet=(sg*.098, .088, .272+dz), foot=(sg*.100, 0, .300+dz)), .036, K, K, hf, None, .018); legs += [x for x in a if not x["name"].endswith(("blade", "triceps", "point"))]; horn += b
    for q, sg, dz in (("hl", 1, -.035), ("hr", -1, .030)):
        a, b = B.hindleg(q, dict(hip=(sg*.08, .64, -.28), but=(sg*.075, .58, -.42), sti=(sg*.115, .42, -.255), hock=(sg*.100, .235, -.405+dz*.8), fet=(sg*.098, .090, -.375+dz), foot=(sg*.100, 0, -.343+dz)), .038, K, K, hf, None, .018); legs += [x for x in a if not x["name"].endswith(("thigh", "ham"))]; horn += b
    # head: a long black face with a bent nose, ears out to the side, a cap of wool on the poll
    at, ro, ln = (.012, .858, .485), (24, 14, -2), .270; h = B.Head(K)
    h.mass(ball("cranium", [0, .050, .24], [.52, .50, .52], K), ball("cheek", [.140, -.090, .270], [.29, .36, .38], K, blend=.07, **m_), ball("brow", [.140, .105, .380], [.17, .13, .22], K, blend=.05, **m_),
           spl("muzzle", [(0, -.030, .38, .190), (0, -.055, .62, .142), (0, -.075, .845, .118)], K, .05), spl("bridge", [(0, .125, .40, .100), (0, .082, .62, .084), (0, .010, .850, .070)], K, .05), ball("lip", [.045, -.125, .870], [.130, .130, .150], K, blend=.03, **m_), spl("jaw", [(0, -.170, .26, .120), (0, -.205, .50, .080), (0, -.180, .790, .058)], K, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.190, .070, .440), 60, 8, .060, .046, .038, -2, "#c8963f", K, "#231d1b", (1.05, .52), .010, face=.16)
    ear = grp("ear", [spl("shell", [(0, -.04, 0, .070), (0, .10, 0, .092), (0, .27, -.012, .084), (0, .40, -.020, .044), (0, .455, -.022, .020)], K), spl("cup", [(0, .05, .096, .055), (0, .15, .098, .076), (0, .28, .078, .062), (0, .39, .044, .026)], SK, .010, mode="sub"), box("back", [0, .2, -.225], [1, 1.4, .36], K, mode="sub", blend=.025)], at=[.215, .130, .165], rotate=[6, 14, -99], blend=.03, **m_)
    cutsK = [B.groove("nostril", hF, front, [(.024, -.052), (.052, -.030), (.078, .000)], [.011, .015, .011], "#1f1a18", .020, **m_), B.groove("philtrum", hF, front, [(0, -.045), (0, -.085), (0, -.130)], .009, "#1f1a18", .014), line("mouth", hF, side(), [(.905, -.150), (.83, -.172), (.73, -.168), (.65, -.145)], .0100, "#1f1a18", .015, 8, **m_)]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w)
    M = rot(ro); poll = put("poll", M, V(at)+M@(V(0, .190, .060)*ln), [ball("mass", [0, 0, 0], R(V(.45, .33, .40)*ln), W)]); F = B.Hide(fleece); FH = B.Hide([poll])
    # wool: a parting along the back, locks that hang to both sides, each with its own swing
    body = wrap([(0, .600, .48), (0, .590, .0), (0, .600, -.51)]); wool = []
    items = []
    for j, (a, n_, q) in enumerate(((14, 9, .036), (44, 8, .041), (74, 9, .043), (103, 8, .041), (132, 8, .038))):
        for sg in (1, -1):
            for i in range(n_): items.append(((i+(.25 if (j+(sg > 0)) % 2 else .75)+g.uniform(-.16, .16))/n_*.97+.015, sg*(a+g.uniform(-6, 6)), g.uniform(-.030, .045), sg*g.uniform(40, 54), q))
    wool += curls("lock", F, body, items, C, 11, (.030, 3))
    nk = wrap([(0, .54, .32), (0, .70, .39), (.008, .84, .480)], up=(0, .6, -1)); wool += curls("neck", F, nk, [(u+g.uniform(-.03, .03), a+g.uniform(-6, 6), -.30, 4*np.sign(a or 1), .034) for u, As in ((.60, (0, 52, -50, 104, -100, 152, -150)), (.88, (24, -26, 78, -76, 128, -126, 180))) for a in As], C, 12, (.02, 7))
    wool += curls("belly", F, body, [(u, 172+g.uniform(-8, 8), -.09, 4, .042) for u in (.22, .40, .58, .76)], C, 13, (.01, 8))
    for sg in (1, -1): wool += curls(f"leg{sg}", F, side(sg), [(z, y, dz, -.085, .036) for z, y, dz in ((.300, .440, .010), (.220, .425, -.012), (-.260, .430, .014), (-.350, .440, -.006), (-.410, .500, -.012))], C, 14+sg, (.014, 0))
    wool += curls("tail", F, back, [(-.018, .60, -.012, -.12, .030), (.022, .57, .012, -.13, .032), (-.004, .49, .0, -.10, .030)], C, 17, (.012, 0))
    top = look(V(at)+M@(V(0, .19, .060)*ln), 12, 38); wool += curls("cap", FH, top, [(-.030, .030, -.020, -.045, .019), (.004, .034, .0, -.056, .021), (.034, .026, .020, -.045, .019), (-.012, .050, -.040, .010, .019), (.020, .052, .036, .012, .019), (-.040, .0, -.018, -.022, .017), (.044, -.002, .014, -.024, .017)], C, 18, (.007, .003), .006)
    Ls = [("Lamb", inflate(core, -.020, "#c2605a"), .6), ("Wool_fleece", [grp("fleece", [*fleece, *wool]), grp("Topknot", [poll])], .95), ("Fur_black_face", [grp("legs", [*legs, box("ground", [0, -2, 0], [9, 4, 9], K, mode="sub")]), H("Head", [*mass, ear, *ec, *cutsK])], .8), ("Horn_hooves", horn, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"sheep", "c02", "Black-faced sheep standing, calm, the head a little turned. Mass: a deep round fleece like a barrel on thin bony legs, wool on the neck, sleeves, breeches and tail; long black face with a bent nose, ears straight out to the side. Cut: ear cups, lids, nostril slits, mouth, cloven hooves. Added: some hundred lumpy locks from the parting on the back down, each a tapering hooked strand of its own length, thickness and swing, half sunk in the fleece; a cap of wool on the poll. Mirror: head; the fleece and legs are not.",
               "sheep", ["ewe", "ram", "woolly sheep"], ["farm"], Ls, {"Lamb": "lamb", "Wool_fleece": {"material": "wool", "hollow": True}, "Fur_black_face": "fur", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"sheep", "c02", V(at)+rot(ro)@(V(0, .200, .28)*ln), .50*ln, 1, facing(ro))


# ================================================================ people
from people import Person, oval_lathe
from redo01 import dressed, torso_part, button, patch_on, shoes, swept, hs
from redo07 import stitch, softfold, sleeve
from redo10 import poly
from redo18 import over_
from redo22 import adult_head, adult_brows, spot
PE = "everyday/props/people/"
def star(n, r, d, c, m=5, w=.36, **k):
    """A plain star, one point up, its rays one repeated wedge."""
    return grp(n, [grp("ray", [poly("wedge", [(-w*r, -.30*r), (w*r, -.30*r), (0, r)], -d/2, d/2, c)], repeat=rad(m, 0, "z")), ball("boss", [0, 0, d*.3], [.62*r, .62*r, d*1.3], c)], **k)
def police():
    SK, LIP, SH, SD, TR, TD, BK, BL, HA, GO, CAP, CB = "#c98f69", "#ad6d59", "#435c96", "#2f426f", "#35446e", "#253153", "#35323a", "#4a4650", "#3a2b26", "#e0bb5e", "#3f5388", "#293555"
    P = Person(1.73, "m", 1.06, head_size=1.04, pelvis=dict(at=(.008, 0), drop=.006, rot=(0, 5, -2)), chest=(-2, 3, 1), head=(1, 9, 2),
               feet=dict(L=dict(at=(.128, .030), yaw=20), R=dict(at=(-.112, -.010), yaw=-14)), knees=dict(L=(.22, 0, 1), R=(-.12, 0, 1)),
               hands=dict(R=dict(at=(-.330, 1.335, .215), fwd=(-.10, .97, .06), palm=(.16, -.02, 1), pose="flat"), L=dict(at=(.292, .900, .060), fwd=(.02, -.98, .14), palm=(-.95, 0, -.2), pose="rest")), elbows=dict(R=(-.50, -1, -.10), L=(.55, -.1, -1)))
    P.report(); k = P.k; head, HF, z = adult_head(SK, "#6a4a30", LIP, "m", nose=1.05, nose_w=1.10, wide=1.0, jaw=.98, smile=1.35, lash=.2, age=0, lips=.90)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("R", SK), *P.hand("L", SK), *[P.arm_tube(q, 0).shape("arm"+q, SK, .012) for q in "LR"]]
    N0 = P.on("chest", (0, .37, 0)); body = torso_part(P, SH, .014, ("Chest", "Waist", "Pelvis")); Fs = Coat(body, (0, 0)); cb = [x for x in body if x["name"] != "Pelvis"]
    # shirt: yoke seam, placket, pockets with flaps, collar, shoulder straps, short sleeves with a sewn hem
    tail_ = hs("tail", (0, .955, 0), (0, -1, 0), SD); folds = [softfold(Fs, "f1", [(52, 1.115), (72, 1.085), (100, 1.095)], .017, SH, .12), softfold(Fs, "f2", [(-50, 1.13), (-74, 1.09), (-104, 1.10)], .017, SH, .12), softfold(Fs, "f3", [(148, 1.10), (180, 1.075), (214, 1.105)], .018, SH, .12), softfold(Fs, "f4", [(-64, 1.30), (-50, 1.255), (-36, 1.24)], .013, SH)]
    shirt = [grp("Shirt", [*body, *folds, tail_, box("yoke", R(P.on("chest", (0, .270, -.19))), [.7, .002, .3], SD, mode="seam", blend=.003), *[stitch(Fs, f"placket{a}", [(a, y) for y in np.linspace(1.01, 1.33, 6)], .0022, SD) for a in (-11, 11)]])]
    tubes = {}
    for q in "LR":
        tb, out, hem = sleeve(P, q, SH, [x*k for x in (.072, .076, .066, .060, .052)], .335, .008, 1, [(.55, 60, 230, .014, .10), (.80, -60, 100, .012, -.05)], .026); tubes[q] = tb
        shirt.append(grp("Sleeve"+q, [*out, *hem], blend=.030))
    region = lambda n, F_, a, y, w, h, c=SH, rd=.2: (lambda f: grp(n, [box("where", [0, 0, .030], [w, h, .110], c, round=rd)], at=f[0], rotate=f[1]))(F_.frame(a, y, 0))
    shirt += [over_("Pockets", cb, [region(f"pocket{sg}", Fs, sg*37, 1.215, .098, .110) for sg in (1, -1)], .0065, SH, .005), over_("Pocket_flaps", cb, [region(f"flap{sg}", Fs, sg*37, 1.262, .106, .036) for sg in (1, -1)], .0115, SH, .005)]
    lf = [(.006, 1.440), (.052, 1.342), (.090, 1.372), (.080, 1.472), (.030, 1.462)]
    shirt.append(over_("Collar", [*cb, *P.neck(SH, .009)], [*[poly(f"leaf{sg}", [(N0[0]+sg*x_, y_) for x_, y_ in lf], -.02, .4, SH) for sg in (1, -1)], box("stand", [0, 1.472, -.06], [.19, .044, .24], SH, rotate=[8, 0, 0])], .0095, SH, .004))
    o, M = P.chest_; strap = [put(f"strap{sg}", M, P.on("chest", (sg*.152, .33, -.012)), [box("bar", [0, 0, 0], [.120, .3, .048], SH, round=.0)]) for sg in (1, -1)]; dl = [x for x in P.torso(SH, .014) if x["name"].startswith(("Chest", "deltoid"))]
    shirt.append(over_("Shoulder_straps", dl, [*strap], .0085, SD, .004, cuts=[hs("low", P.on("chest", (0, .262, 0)), (0, -1, 0), SH)]))
    brass = [button(Fs, sg*37, 1.254, GO, .0072, .012) for sg in (1, -1)]
    for sg in (1, -1):
        p_ = snap(SDF(dl), [P.on("chest", (sg*.108, .40, -.012))], .010)[0]; nn = unit(np.array([SDF(dl)([p_+v])[0]-SDF(dl)([p_-v])[0] for v in np.eye(3)*.004])); brass.append(put(f"strap_button{sg}", basis((0, 0, 1), nn), p_-nn*.002, [cyl("b", [0, 0, 0], .0085, .010, GO, axis="z", round=.4)]))
    # sleeve badge: a blank shield, gold rim
    tb = tubes["L"]; sh_ = lambda g, c: [poly("shield", [(-.030-g, .030+g), (.030+g, .030+g), (.030+g, -.008), (0, -.042-g*1.3), (-.030-g, -.008)], -.05, .05, c)]
    pt, nn = tb.on(.52, 90); nn = nn if nn[0] > 0 else -nn; pt = tb.at(.52)[:3]+nn*tb.at(.52)[3]; T1 = [tb.shape("s", SH)]; MM = basis(-tb.dir(.52), nn)
    shirt += [over_("Patch_rim", T1, [put("w", MM, pt, sh_(.005, GO))], .0045, GO, .002), over_("Patch", T1, [put("w", MM, pt, sh_(0, "#7d9ad0"))], .0065, "#7d9ad0", .002)]
    # black tie with a clip
    ty, tx = P.on("chest", (0, .366, 0))[1], P.on("chest", (0, .366, 0))[0]
    tie = [over_("Tie", cb, [poly("blade", [(tx-.016, ty-.012), (tx+.016, ty-.012), (.033, 1.075), (.002, 1.032), (-.029, 1.075)], -.05, .4, BL)], .012, BL, .006)]; kn = Fs.at(1, ty+.010, .009)[0][0]
    tie.append(grp("Knot", [box("knot", [0, 0, 0], [.040, .036, .028], BL, round=.45), box("s1", [.030, -.004, 0], [.030, .08, .08], BL, rotate=[0, 0, -16], mode="sub"), box("s2", [-.030, -.004, 0], [.030, .08, .08], BL, rotate=[0, 0, 16], mode="sub")], at=R(kn), rotate=[-14, 0, 0]))
    ca, cr = Fs.frame(0, 1.205, .014); brass.append(grp("Tie_clip", [box("bar", [0, 0, 0], [.050, .0075, .008], GO, round=.3)], at=ca, rotate=cr))
    ba, br_ = Fs.frame(36, 1.318, .008); badge = grp("Badge", [cyl("plate", [0, 0, 0], .0265, .008, GO, axis="z", round=.3), cyl("line", [0, 0, .004], .0225, .004, "#a98436", axis="z"), star("star", .031, .012, GO, at=[0, 0, .006])], at=ba, rotate=br_); brass.append(badge)
    # trousers with a stripe down the side
    legs = torso_part(P, TR, .012, ("Pelvis", "Waist")); lk = []; fl = [(.42, 100, 260, .013, .03), (.50, 110, 250, .014, -.03), (.56, -60, 70, .012, .03), (.89, -80, 90, .014, .02), (.93, 60, 250, .013, -.02)]
    for q in "LR":
        tl, a = dressed(P, q, TR, [x*k for x in (.100, .089, .072, .069, .066)], .002, "leg", fl); lk += a; lk += [tl.band("hem"+q, .968, .030, .0030, TR, round=.3), spl("crease"+q, [[*tl.on(u, 0, -.0030)[0], .0100] for u in np.linspace(.20, .92, 6)], TR, .008)]
        s_ = 90 if tl.on(.4, 90)[1][0]*(1 if q == "L" else -1) > 0 else -90; lk.append(spl("stripe"+q, [[*tl.on(u, s_, -.0070)[0], .0110] for u in np.linspace(.14, .955, 7)], "#7d9ad0"))
    trousers = [*legs, *lk, hs("waist", (0, 1.000, 0), (0, 1, 0), TR)]
    # duty belt with its cases: each a box that sits on the belt and leans with the hip
    ub = torso_part(P, BK, .016, ("Pelvis", "Waist")); by = .030; belt = [P.belt(ub, BK, by, .050, .009)]; Fb = Coat(bigger(ub, .009), (P.pelvis_[0][0], 0)); Y = P.pelvis_[0][1]+by
    def case(n, a, w, h, d, y=0, flap=.42, c=BK):
        at, ro = Fb.frame(a, Y+y, d/2-.004); ro = [0, a, 0]
        kids = [box("body", [0, 0, 0], [w, h, d], c, round=.22)]
        if flap: kids += [box("flap", [0, h*(.5-flap/2)+.003, .003], [w+.005, h*flap, d+.004], BL, round=.22), cyl("snap", [0, h*(.5-flap)+.012, d/2+.004], .0065, .006, "#c8ccd0", axis="z", round=.5)]
        return grp(n, kids, at=at, rotate=ro)
    belt += [case("case1", 42, .050, .085, .032, -.012), case("case2", 66, .044, .085, .032, -.012), case("case3", -44, .078, .072, .034, -.006), case("case4", 152, .092, .080, .036, -.010), case("case5", -150, .060, .085, .034, -.012)]
    ra, _ = Fb.frame(-98, Y, .018); radio = grp("Radio", [box("holder", [0, -.030, 0], [.066, .085, .044], BL, round=.2), box("body", [0, .020, 0], [.056, .120, .034], BK, round=.2), box("grille", [0, .018, .016], [.036, .0035, .010], "#6d6975", repeat=lin(1, 4, 1, 0, .010, 0)), rod("aerial", (-.018, .070, 0), (-.018, .165, 0), .0065, BK, round=.6), cyl("knob", [.014, .084, 0], .0085, .018, BL, round=.3)], at=ra, rotate=[0, -98, 0]); belt.append(radio)
    bz = Fb.frame(0, Y, .003); belt.append(grp("Buckle", [box("plate", [0, 0, 0], [.066, .046, .010], "#c8ccd0", round=.3), box("rim", [0, 0, .005], [.052, .033, .010], "#9ba1a8", mode="seam", blend=.003)], at=bz[0], rotate=bz[1]))
    # hand microphone on the shoulder, its cord over the chest to the radio
    ma, mr = Fs.frame(-43, 1.352, .016); belt.append(grp("Microphone", [box("body", [0, 0, 0], [.044, .060, .026], BK, round=.35), box("grille", [0, .008, .012], [.028, .003, .008], "#6d6975", repeat=lin(1, 4, 1, 0, .008, 0))], at=ma, rotate=mr))
    cord = Fs.at([-46, -56, -66, -76, -84, -91], [1.325, 1.24, 1.16, 1.09, 1.045, 1.00], [.012, .012, .008, .012, .018, .030])[0]; belt.append(spl("cord", [(*q, .0100) for q in cord], BK))
    up_, so = shoes(P, BK, "#1f1c20", BL, True)
    # hair cut short below the cap
    hair = [P.headgrp("Hair", [ball("cap", [0, .662, -.082], [.715, .740, .848], HA), ball("nape", [0, .40, -.215], [.575, .46, .48], HA, blend=.06), ball("face_cut", [0, .385, .440], [.640, .900, .700], HA, mode="sub", blend=.02), box("low", [0, -.29, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.36, .43, .01], [.20, .30, .26], HA, mode="sub", blend=.02, **m_), box("top", [0, 1.32, 0], [2, 1, 2], HA, mode="sub"), box("sideburn", [.300, .510, .062], [.034, .150, .060], HA, round=.5, blend=.01, **m_)]), P.headgrp("Brows", [adult_brows(HA, z, 1.35, -.3, .006)])]
    # peaked cap: an oval band, a crown that flares and rises to the front, a curved visor
    ov = lambda n, prof, c, d=.079, **kw: grp(n, [oval_lathe("o", prof, d, c)], rotate=[0, 90, 0], **kw); A_, C_ = .378, .457
    crown = grp("Crown", [ov("flare", [[.370, -.06], [.385, .03], [.440, .085], [.492, .125], [.503, .143], [.492, .158], [.40, .180], [.20, .196], [.02, .200]], CAP), ov("piping", [[.499, .134], [.512, .143], [.499, .152]], "#7d9ad0")], at=[0, .815, -.055], rotate=[-9, 0, 0])
    band = grp("Band", [ov("band", [[A_, .690], [A_+.004, .700], [A_+.004, .828], [A_-.004, .840]], CB), ov("inside", [[A_-.028, .60], [A_-.028, .735]], CB, mode="sub")], at=[0, 0, -.055])
    vis = grp("Visor", [grp("shell", [grp("tilt", [cyl("o", [0, -.62, 0], .62, 2, "#2c2930", axis="z"), cyl("i", [0, -.62, 0], .592, 3, "#2c2930", axis="z", mode="sub")], at=[0, .752, .37], rotate=[24, 0, 0])]), S("cylinder", "outline", [0, .6, .255], [.700, 2, .720], "#2c2930", mode="intersect", blend=.012), S("cylinder", "head", [0, .6, -.055], [2*A_-.03, 3, 2*C_-.03], "#2c2930", mode="sub"), box("front", [0, .6, 1.155], [3, 3, 2], "#2c2930", mode="intersect")])
    strap_ = grp("Strap", [ov("o", [[A_+.017, .700], [A_+.019, .714], [A_+.017, .728]], GO), box("front", [0, .7, 1.095], [3, 3, 2], GO, mode="intersect")], at=[0, 0, -.055])
    emb = grp("Emblem", [cyl("disc", [0, 0, 0], .058, .030, GO, axis="z", round=.3), star("star", .070, .040, GO, at=[0, 0, .010])], at=[0, .845, .428], rotate=[8, 0, 0])
    cap = [P.headgrp("Cap", [crown, band, vis]), ]; brass += [P.headgrp("Cap_metal", [strap_, emb, *[cyl("strap_button", [A_+.010, .714, .050], .020, .026, GO, axis="x", round=.4, **m_)]])]
    lay = {"Ceramic": [grp("Skin", skin), *up_, *so], "Ceramic_hair": hair, "Ceramic_uniform": [*shirt, grp("Trousers", trousers)], "Ceramic_tie": tie, "Ceramic_cap": cap, "Ceramic_belt": belt, "Ceramic_brass": brass}
    save(PE+"police_officer_figure", "c02", "Painted figurine of a friendly police officer who raises one open hand in greeting: dark blue short-sleeved shirt with shoulder straps, black tie, darker trousers with a side stripe, peaked cap, duty belt with cases and a radio whose microphone hangs on the shoulder; no weapon, no lettering, no real force. Mass: a posed body, every garment that body a little larger; the cap an oval band under a flaring crown, its visor a tilted cylinder shell. Cut: sleeve ends, seams, lids, mouth. Added: collar, pockets and straps as the shirt's own surface a little proud, folds, plain star badge. Not mirrored: the pose is not.",
         T("figurine", ["cop", "police officer", "policeman", "policewoman"], {n: {"material": "ceramic", "finish": ["painted"]} for n in lay}, setting=["home"], depicts="police_officer"), [L(n, [grp("Figure", q, at=[0, -.009, 0])], .25) for n, q in lay.items()])
    a = P.on("head", (0, .660, -.05))-V(0, .009, 0); f_ = P.head_[1][:, 2]; spot(PE+"police_officer_figure", "c02", a, .755*P.hs, [f_[0], 0, f_[2]])


def king():
    from people import cloak, skirt
    from redo07 import tier
    SK, LIP, RE, RD, FU, FT, TU, TD, HA, HD, GO, GD, BO, HO = "#e0a986", "#bf7a68", "#b8443f", "#8f302f", "#f3ede0", "#3d3532", "#5a5f9f", "#3f4377", "#cbc4b8", "#b1a99c", "#e2b64c", "#b98c34", "#80573a", "#8a8296"; DE = "everyday/props/decor/king_figure"
    P = Person(1.66, "m", 1.16, head_size=1.08, pelvis=dict(at=(0, 0), drop=.004, rot=(0, 3, 1)), chest=(-3, -2, 0), head=(2, 8, 1), feet=dict(L=dict(at=(.140, .040), yaw=24), R=dict(at=(-.130, -.005), yaw=-20)), knees=dict(L=(.25, 0, 1), R=(-.2, 0, 1)),
               hands=dict(R=dict(grip=(-.330, 1.010, .265), along=(-.10, 1, .06), r=.018, fwd=(.35, .05, 1)), L=dict(at=(.262, .985, .150), fwd=(-.86, -.10, .42), palm=(-.42, -.10, -.88), pose="fist")), elbows=dict(R=(-.7, -.6, -1), L=(1, -.2, -.6)))
    P.report(); k = P.k; head, HF, z = adult_head(SK, "#5d7f9a", LIP, "m", nose=1.18, nose_w=1.20, wide=1.02, jaw=1.0, smile=1.5, lash=.1, age=.8, lips=.85)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("R", SK), *P.hand("L", SK)]
    # beard: strands from the jaw that run together to one full point; moustache; wavy hair to the shoulders
    be = [ball("fill", [0, .045, .215], [.46, .42, .36], HA), ball("fill_low", [0, -.150, .310], [.32, .42, .26], HA, blend=.05)]
    for i, a in enumerate((-82, -62, -42, -22, 0, 22, 42, 62, 82)):
        w = math.radians(a); y = .345-.215*math.cos(w); d = V(math.sin(w), 0, math.cos(w)); q = HF.hits([V(0, y, .0)+d*1.4], [-d])[0][0]; e = 1+.10*(-1)**i; sx = math.sin(w); wv = .018*(-1)**i
        be.append(spl(f"beard{i}", [(*(q-d*.010), .040), (q[0]*1.05+wv, y-.17, q[2]+.022, .068*e), (sx*.185-wv, -.155-.05*math.cos(w), .315+.120*math.cos(w), .070*e), (sx*.095+wv, -.330-.05*math.cos(w)+.03*(-1)**i, .365+.080*math.cos(w), .046), (sx*.030+.01, -.440-.05*math.cos(w)+.05*(i % 3), .410+.03*math.cos(w), .014)], HD if i % 2 else HA, .012))
    be += [spl("moustache", [(.010, .268, z(.010, .268)+.012, .026), (.062, .262, z(.062, .262)+.014, .037), (.122, .222, z(.122, .222)+.016, .034), (.172, .158, z(.165, .17)+.022, .026), (.215, .120, z(.18, .15)+.030, .012)], HA, .004, **m_), ball("under_lip", [0, .125, z(0, .125)+.004], [.085, .075, .05], HA, blend=.012)]
    ha = [ball("cap", [0, .662, -.082], [.750, .755, .870], HA), ball("nape", [0, .30, -.215], [.66, .66, .50], HA, blend=.06), ball("face_cut", [0, .385, .440], [.640, .880, .700], HA, mode="sub", blend=.02), box("top", [0, 1.34, 0], [2, 1, 2], HA, mode="sub")]
    for i, az in enumerate((68, 88, 114, 146, 180, 214, 246, 272, 292)):
        w = math.radians(az); s_, c_ = math.sin(w), math.cos(w); e = 1+.10*(-1)**i; b_ = 6*(-1)**i; p = lambda y, rx, rz, da=0: (rx*math.sin(w+math.radians(da)), y, -.08+rz*math.cos(w+math.radians(da)))
        ha.append(spl(f"lock{i}", [(*p(.70, .318, .380), .050), (*p(.50, .366, .418, b_), .078*e), (*p(.28, .372, .390, -b_), .088*e), (*p(.05, .390, .385, b_*.8), .076), (*p(-.06+.03*(i % 3), .455, .440, -b_), .020)], HD if i % 2 else HA, .012))
    hair = [P.headgrp("Beard", be), P.headgrp("Hair", ha), P.headgrp("Brows", [adult_brows(HA, z, 1.75, -.8, .008)])]
    # crown: an oval band with rims, eight points with pearls, red velvet inside
    ov = lambda n, prof, c, d=.060, **kw: grp(n, [oval_lathe("o", prof, d, c)], rotate=[0, 90, 0], **kw); A_, D_ = .388, .060; pts, gems = [], []
    crown = [grp("Band", [ov("wall", [[A_, .715], [A_+.022, .885]], GO), ov("rim_low", [[A_+.012, .705], [A_+.026, .722], [A_+.014, .742]], GO), ov("rim_top", [[A_+.022, .868], [A_+.038, .884], [A_+.026, .902]], GO)])]
    for i in range(8):
        w = 2*math.pi*i/8; rx = A_+.028; o = V(rx*math.sin(w), 0, rx*math.cos(w)+D_*np.tanh(2.5*math.cos(w))); a = math.degrees(math.atan2(o[0], o[2])) if i % 4 else 45*i; h = .215 if i % 2 == 0 else .150
        crown.append(grp(f"point{i}", [box("leaf", [0, h/2-.02, 0], [.200 if i % 2 == 0 else .150, h+.04, .052], GO, cone=.97), ball("knob", [0, h+.012, 0], [.066]*3 if i % 2 == 0 else [.052]*3, GO)], at=R(o+V(0, .885, 0)), rotate=[0, round(a, 2), 0]))
        g_ = o*1.0; gems.append(ball(f"gem{i}", R(V(g_[0]*1.0, .805, g_[2]*1.0)), [.078, .078, .050] if i % 2 == 0 else [.060, .082, .046], "#c8453f" if i % 2 == 0 else "#4f86bf", rotate=[0, round(a, 2), 0]))
    crown.append(ov("bore", [[A_-.030, .60], [A_-.012, 1.2]], GD, mode="sub"))
    crown = [grp("Hollow", [crown[0], crown[-1]]), *crown[1:-1]]; tilt = lambda n, q: P.headgrp(n, [grp("place", [grp("down", q, at=[0, -.715, 0])], at=[0, .715, -.062], rotate=[-3, 0, 0])])
    velvet = tilt("Velvet", [ov("pad", [[A_-.020, .80], [A_-.020, .875], [.330, .960], [.200, 1.010], [.02, 1.025]], RE)])
    # tunic: the body a little larger, a gathered skirt to the knee with a gold hem, belt
    body = torso_part(P, TU, .016, ("Chest", "Waist", "Pelvis", "deltoid")); Fs = Coat(body, (0, 0)); cb = [x for x in body if x["name"] != "Pelvis"]; pc = P.pelvis_[0]; yb = pc[1]+.055; at = (pc[0], pc[2]+.004)
    sk = tier("Skirt", TU, at, (.205, .172), yb, yb-.430, 1.0, 1.32, 13, .024, 4, .30); arms = []; fd = [(.24, 60, 230, .015, .10), (.42, 95, 265, .016, .05), (.50, 105, 255, .017, -.04), (.80, 40, 200, .012, .03)]; trims = []
    for q in "LR":
        tb, a = dressed(P, q, TU, [x*k for x in (.074, .078, .066, .060, .050)], 0, "arm", fd); arms += a; trims.append(tb.band("cuff"+q, .945, .050, .0065, GO, round=.3)); trims.append(tb.band("cuff_line"+q, .945, .012, .0110, RE, round=.4))
    trims += [over_("Hem", sk["children"][:-1], [box("w", [at[0], yb-.405, at[1]], [2, .052, 2], GO)], .0065, GO, .004), over_("Front", cb, [box("w", [pc[0]*.5, 1.2, .3], [.066, .8, .6], GO)], .006, GO, .004)]
    trims += [ball(f"button{i}", R(Fs.at(.5, y, .007)[0][0]), [.026, .026, .014], RE) for i, y in enumerate((1.10, 1.165, 1.23))]
    belt = P.belt(torso_part(P, BO, .022, ("Pelvis", "Waist")), "#6d4a33", .062, .050, .008); bz = Coat([belt["children"][i] for i in range(len(belt["children"])-1)], (0, 0)).frame(0, pc[1]+.062, .003); buckle = grp("Buckle", [box("o", [0, 0, 0], [.086, .070, .016], GO, round=.3), box("i", [0, 0, .006], [.052, .038, .012], GD, round=.2), ball("stone", [0, 0, .012], [.034, .026, .016], "#c8453f")], at=bz[0], rotate=bz[1])
    lg = [P.leg_tube(q, .006).shape("leg"+q, HO, .02) for q in "LR"]; boots, soles = [], []
    for q in "LR":
        a, b = P.shoe(q, BO, "#4a3325", shaft=(.56, .016), wide=1.06); tl = P.leg_tube(q, .016); boots += [*a, tl.band("top"+q, .575, .060, .010, tone(BO, "#ffffff", .12), round=.35), *[tl.ring(f"wrinkle{q}{i}", u, .012, BO, a0, a1, lift=-.007, slant=.02, m=5, fade=True, blend=.012) for i, (u, a0, a1) in enumerate(((.86, 60, 280), (.92, -80, 120)))]]; soles += b
    # cloak: a hanging sheet of ridges behind the arms, fur along its edges and hem
    zc = -.055
    def path(s, t):
        w = math.radians(80+200*s); u = min(1, t*1.7)**.75; a_, b_ = .165+.220*u+.050*t, .095+.175*u+.070*t; return (a_*math.sin(w), 1.330-(1.330-.075)*t, zc+b_*math.cos(w))
    cl = cloak("Cloak", RE, path, 20, (.024, .043), 6, .026, .048); fur = []
    for sg, s in ((1, 0.0), (-1, 1.0)):
        fur.append(spl(f"edge{sg}", [(*(V(path(s, t_))+V(sg*.004, 0, .022)), rr) for t_, rr in ((.06, .030), (.22, .043), (.38, .038), (.55, .046), (.72, .041), (.88, .047), (.985, .044))], FU, .01))
    fur.append(spl("hem_fur", [(*(V(path(s, 1.0))*V(1.03, 1, 1.03)+V(0, -.008+.010*(i % 2), 0)), .043+.006*((i*5) % 3-1)) for i, s in enumerate(np.linspace(0, 1, 15))], FU, .02))
    # shoulder cape of pale fur with a ragged hem
    capp = [[.312, 1.135], [.310, 1.185], [.302, 1.262], [.268, 1.335], [.200, 1.382], [.118, 1.412]]; g = np.random.default_rng(8)
    cp = lambda dr, c: oval_lathe("cone", [[q[0]+dr, q[1]] for q in capp], .032, c, at=(0, 0, -.022)); FC = Coat([oval_lathe("cone", [[.310, 1.04], *capp], .032, FU, at=(0, 0, -.022))], (0, -.022)); az = np.linspace(24, 336, 17); tufts = [FC.lay(f"tuft{i}", [(a, 1.230), (a+g.uniform(-3, 3), 1.170), (a+g.uniform(-5, 5), 1.098+g.uniform(-.014, .014))], [.026, .032, .012], FU, lift=[-.012, -.012, -.010], blend=.016) for i, a in enumerate(az)]
    cape = grp("Fur_cape", [grp("shell", [cp(0, FU), *tufts, {**cp(-.030, FU), "mode": "sub"}]), poly("opening", [(-.066, 1.50), (.066, 1.50), (.112, 1.03), (-.112, 1.03)], 0, 1, FU, mode="sub", blend=.010)])
    collar_ = spl("collar_roll", [(*[.128*math.sin(w), 1.402-.028*math.cos(w), -.034+.118*math.cos(w)], .030) for w in np.radians(np.linspace(40, 320, 9))], FU, .012); fur += [cape, collar_]
    def tail_(n, p, nn, l=.046): nn = unit(nn); return ball(n, R(V(p)+nn*.001), [.017, l, .011], FT, rotate=euler(basis(V(0, 1, 0), nn)))
    spots = [(38, 1.215), (62, 1.285), (88, 1.205), (116, 1.29), (146, 1.21), (178, 1.30), (212, 1.215), (244, 1.285), (272, 1.205), (298, 1.285), (322, 1.215)]; FA = Coat([cp(0, FU), *tufts], (0, -.022)); Q, N = FA.at([a for a, _ in spots], [y for _, y in spots]); fur += [tail_(f"ermine{i}", q, n_) for i, (q, n_) in enumerate(zip(Q, N))]
    EF = SDF(fur[:2])
    for sg, s in ((1, 0.0), (-1, 1.0)):
        for i, t_ in enumerate((.36, .56, .76, .93)): o = V(path(s, t_))+V(sg*.004, 0, .5); q, n_ = EF.hits([o], [[0, 0, -1]]); fur.append(tail_(f"edge_ermine{sg}{i}", q[0], n_[0]))
    # clasp and chain across the chest; sceptre
    ca, cr = zip(*[FC.frame(a, 1.318, .006) for a in (27, -27)]); cl_ = [grp(f"clasp{i}", [cyl("disc", [0, 0, 0], .026, .014, GO, axis="z", round=.35), ball("stone", [0, 0, .008], [.026, .026, .014], "#4f86bf")], at=ca[i], rotate=cr[i]) for i in (0, 1)]; a, b = V(ca[0]), V(ca[1]); md = (a+b)/2+V(0, -.050, .020)
    cl_.append(spl("chain", [(*a, .0100), (*((a+md)/2+V(.006, -.016, .008)), .0100), (*md, .0100), (*((b+md)/2+V(-.006, -.016, .008)), .0100), (*b, .0100)], GO)); cl_.append(ball("pendant", R(md+V(0, -.016, .004)), [.034, .040, .020], GO))
    G = V(P.hand_["R"][3]["grip"]); D = unit(P.hand_["R"][3]["along"]); up = lambda u: G+D*u; M = basis(D, (0, 0, 1))
    sc = [rod("shaft", up(-.330), up(.330), .0150, GO, round=.2), put("Sceptre_head", M, up(.330), [lathe("stem", [0, 0, 0], [[.016, -.05], [.030, -.030], [.018, -.012], [.034, .010], [.040, .022], [.020, .040]], GO), ball("orb", [0, .080, 0], .094, GO), cyl("belt", [0, .080, 0], .049, .014, GD, round=.4), box("rib", [0, .080, 0], [.011, .070, .014], GD, repeat=rad(6, .042), round=.6), lathe("finial", [0, .150, 0], [[.030, -.034], [.018, -.020], [.026, -.006], [.012, .010], [.016, .022], [.001, .040]], GO)]),
          put("Sceptre_foot", M, up(-.330), [lathe("knob", [0, 0, 0], [[.001, -.048], [.020, -.034], [.026, -.016], [.018, .002], [.022, .012], [.015, .022]], GO)]), *[rod(f"ring{i}", up(u-.008), up(u+.008), .0205, GD, round=.5) for i, u in enumerate((-.24, .11, .25))]]
    lay = {"Stone": [grp("Skin", skin)], "Stone_hair": hair, "Stone_tunic": [grp("Tunic", [*body, *arms]), sk, *trims], "Stone_boots": [*lg, *boots, *soles, belt], "Stone_cloak": [cl, velvet], "Stone_fur": fur, "Stone_gems": [tilt("Gems", gems)], "Gold_crown": [tilt("Crown", crown), buckle, *cl_, *sc]}
    save(DE, "c02", "Painted figure of a kind old king, a sceptre in one hand, the other fist at his belt: gold crown with eight points over red velvet, full grey beard and wavy hair, violet tunic with a gold hem, boots, a long red cloak with pale fur along its edges and a fur shoulder cape. Mass: a posed body, every garment that body a little larger; the cloak a hanging sheet of twenty ridges that widen to the hem, the skirt an oval cone with soft pleats, the cape a hollow cone. Cut: crown and cape hollow, cape open in front, lids, mouth. Added: locks of beard and hair, fur tufts and ermine tails, clasp and chain, gems. Not mirrored: the pose is not.",
         T("figurine", ["king"], {n: ({"material": "gold"} if n == "Gold_crown" else {"material": "stone", "finish": ["painted"]}) for n in lay}, setting=["home"], depicts="king"), [L(n, [grp("Figure", q, at=[0, -.009, 0])], *((.3, .9) if n == "Gold_crown" else (.55,))) for n, q in lay.items()])
    a = P.on("head", (0, .715, -.062))-V(0, .009, 0); f_ = P.head_[1][:, 2]; spot(DE, "c02", a, .765*P.hs, [f_[0], 0, f_[2]])


# ================================================================ lettuce (drawn in decimetres)
FO = "food/props/food/"
def lettuce():
    PA, PB = "#dfe8bd", "#c9dba0"; TH = .054; g = np.random.default_rng(12); out = []
    def leaf(n, prof, c, ci, half, top, wav, y0, seed, veins=3, tilt=(0, 0, 0), k=3, turn=0, low=-.9, reach=.60, TH=TH):
        """One leaf as a thin sheet: a turned body whose skin runs in and out in waves that grow to the rim, less the same body TH smaller, cut to the leaf's outline.
        Set k times round the stem. half: half width, top: height of the tip, wav: depth of the waves, y0: where they begin."""
        q = np.random.default_rng(seed); lo, hi = prof[0][1], prof[-1][1]; m = (lo+hi)/2; F = Coat([lathe("b", [0, m, 0], [[r, y-m] for r, y in prof], c)], (0, 0), 2.6); w = math.degrees(math.atan2(half, prof[len(prof)//2][0]))*1.02
        az = np.linspace(-w, w, 11)+q.uniform(-2.2, 2.2, 11); W = []; yt = hi-.02
        for i, a in enumerate(az):
            f = wav*q.uniform(.75, 1.25)*(1.15 if abs(a) > .6*w else .9); ys = [y0+(.12 if i % 3 else -.06)-(.30 if abs(a) > .75*w else 0), 0, 0, yt]; ys[1], ys[2] = ys[0]+(yt-ys[0])*.42, ys[0]+(yt-ys[0])*.75; d = q.uniform(-4, 4)
            rr = [.05, .075, .095, .105]; add = i % 2 == 0
            P, _ = F.at([a, a+d*.4, a-d*.3, a+d*.5], ys, [(-1 if add else 1)*(r_-f*s*(1 if add else 1)) for r_, s in zip(rr, (-.35, .35, .9, 1.35))]); W.append((P, rr, add))
        for i in range(5):      # soft pillows between the veins
            a, y = q.uniform(-.6, .6)*w, y0+q.uniform(-.25, .20); P, _ = F.at(a, y, -.135); W.append((P, [.155], True))
        def solid(e, cc):
            d_ = np.gradient(V(prof), axis=0); nn = np.column_stack([d_[:, 1], -d_[:, 0]]); nn /= np.linalg.norm(nn, axis=1)[:, None]; pr = V(prof)-nn*e; pr[-1, 1] += 3*e; pr[0, 1] = prof[0][1]+e
            s = [lathe("body", [0, m, 0], [R([max(.01, r), y-m]) for r, y in pr], cc)]
            for i, (P, rr, add) in enumerate(W):
                r_ = [x-e if add else x+e for x in rr]; md = {} if add else dict(mode="sub")
                s.append(ball(f"pillow{i}", R(P[0]), round(2*r_[0], 4), cc, blend=.09) if len(rr) == 1 else spl(f"wave{i}", np.column_stack([P, r_]), cc, .085, **md))
            return s
        inner = grp("inner", solid(TH, ci), mode="sub")
        cy = (top+low)/2; outline = grp("outline", [S("cylinder", "oval", [0, cy, 1.5], [2*half, 3.0, top-low], c, axis="z")], mode="intersect", blend=.012)
        nicks = [cyl(f"nick{i}", [half*1.045*math.sin(e_), cy+(top-low)/2*1.045*math.cos(e_), 1.5], .110*q.uniform(.6, 1.3), 3.2, c, axis="z", mode="sub", blend=.02) for i, e_ in enumerate(np.radians([-58, -38, -17, 9, 30, 52])+q.uniform(-.09, .09, 6))]
        # ribs run through the sheet and show on both faces: a broad pale midrib, side veins that leave it one after the other
        S0 = Coat(solid(min(TH*.5, .040), c), (0, 0), 2.6); ys = np.linspace(prof[0][1]+.045, top-.22, 6); b = q.uniform(-2, 2); rib = [S0.lay("midrib", [(b*math.sin(3*u), y) for u, y in zip(np.linspace(0, 1, 6), ys)], [.125, .098, .072, .052, .038, .028], PA, lift=[-.02, -.010, .006, .010, .012, .010])]
        for i in range(veins):
            for sg in (1, -1):
                u = .16+.62*(i+(.35 if sg > 0 else 0))/veins; ya = ys[0]+(ys[-1]-ys[0])*u; e_ = sg*w*(reach-.12*i)*q.uniform(.92, 1.06); rise = (top-ya)*.46
                rib.append(S0.lay(f"vein{i}{sg}", [(b*math.sin(3*u), ya), (e_*.36, ya+rise*.30), (e_*.55, ya+rise*.52), (e_*.74, ya+rise*.68), (e_*.84, min(top-.16, ya+rise*.80))], [.042, .038, .035, .031, .024], tone(PB, c, .30), lift=.012))
        one = grp("leaf", [grp("sheet", [*solid(0, c), inner, box("side", [0, 0, -5], [20, 20, 10.1], c, mode="sub"), outline, *nicks]), grp("ribs", rib, blend=.012)], rotate=[tilt[0], 0, tilt[2]])
        return grp(n, [grp("ring", [one], repeat=rad(k, 0, "y"))], rotate=[0, turn, 0])
    A = leaf("Outer_low", [[.10, .02], [.55, .10], [.93, .34], [1.10, .68], [1.16, 1.00], [1.22, 1.24], [1.36, 1.44]], "#5f9e3e", "#76b04c", .98, 1.28, .080, .62, 1, 3, (4, 0, 3), 3, 14, reach=.50)
    B_ = leaf("Outer_high", [[.10, .05], [.48, .14], [.80, .43], [.955, .82], [.99, 1.14], [.96, 1.40], [.93, 1.60], [1.00, 1.76]], "#74b04a", "#8cc25c", .90, 1.60, .075, .80, 2, 3, (-1, 0, -3), 3, 76, reach=.42)
    C = leaf("Middle", [[.10, .08], [.46, .19], [.74, .50], [.84, .90], [.80, 1.24], [.66, 1.50], [.50, 1.70], [.44, 1.88]], "#93c661", "#a9d277", .72, 1.72, .060, .95, 3, 2, (1, 0, 4), 3, 32, TH=.066)
    D = leaf("Inner", [[.10, .11], [.40, .25], [.62, .55], [.69, .92], [.62, 1.22], [.46, 1.44], [.28, 1.58], [.16, 1.68]], "#b9d983", "#cbe39a", .56, 1.60, .045, 1.00, 4, 2, (2, 0, -4), 3, 88, TH=.096)
    heart = grp("Heart", [lathe("core", [0, .72, 0], [[.12, -.60], [.36, -.42], [.50, -.05], [.49, .36], [.32, .56], [.12, .70], [.01, .73]], "#dfe9ab"), *[spl(f"fold{i}", [(.46*math.sin(a), .55, .46*math.cos(a), .05), (.44*math.sin(a+.5), .98, .44*math.cos(a+.5), .07), (.25*math.sin(a+1.1), 1.27, .25*math.cos(a+1.1), .07), (.04*math.sin(a+1.8), 1.36, .04*math.cos(a+1.8), .04)], "#e8efbd", .05) for i, a in enumerate((0, 1.35, 2.5, 3.9, 5.2))]])
    stem = grp("Stem", [lathe("stump", [0, .06, 0], [[.21, -.06], [.225, -.03], [.20, .05], [.30, .14]], PA), cyl("ring", [0, .0, 0], .12, .02, "#c8c596", mode="seam", blend=.02)])
    save(FO+"lettuce", "c03", "Round head of lettuce, drawn in decimetres. Mass: every leaf is a sheet of half a centimetre, a turned body with waves that grow to its rim less the same body a little smaller, cut to an oval with nicks. Four unlike leaves, each set three times round the stem: two dark outer rings that open out, a lighter ring, a pale one that closes over the heart. Added: broad pale midribs and side veins that run through the sheet and show on both faces; folded heart, cut stump. Repeats: radial, one definition per ring.",
         {"schema": 1, "is": "lettuce", "aka": ["salad leaves", "cabbage", "greens"], "mount": "ground", "setting": ["kitchen"], "layers": {"Vegetable": {"material": "vegetable"}}}, [L("Vegetable", [grp("Lettuce", [grp("all", [heart, D, C, B_, A, stem]), box("floor", [0, -1, 0], [9, 2, 9], PA, mode="sub")], size=.092)], .55)])


# ================================================================ raisins (drawn in centimetres)
def raisins():
    TONES = ("#5e362c", "#4f2f2c", "#693e30", "#583431")
    def form(j, L_, H_, W_, m, seed, c):
        """A dried grape: ridges that wander from end to end over a shrunken core and meet at both tips."""
        q = np.random.default_rng(seed); a, b, w = L_/2, H_/2, W_/2; k = [ball("core", [0, 0, 0], [L_*.94, H_*.84, W_*.86], c)]; th0 = q.uniform(0, 6.28); ths = th0+2*math.pi*(np.arange(m)+q.uniform(-.30, .30, m))/m; bend = q.uniform(-.10, .10)
        def run(th, s1, s2, ph, us, rr, off):
            """From tip to tip over the skin; off: how far the middle of the strand lies inside it, in its own radii."""
            return [(a*u*.93, (b-g_*off)*(s_ := math.sqrt(1-min(.985, abs(u))**2.3))*math.cos(x := th+s1*u+s2*math.sin(4.2*u+ph))+bend*(u*u-.4), (w-g_*off)*s_*math.sin(x), g_) for u, g_ in zip(us, rr)]
        us = (-.985, -.70, -.34, .02, .38, .72, .985)
        for i, th in enumerate(ths):
            r_ = q.uniform(.070, .135); k.append(spl(f"ridge{i}", run(th, q.uniform(-.30, .30), q.uniform(.10, .26)*(-1)**i, i, us, [r_*f*q.uniform(.75, 1.2) for f in (.55, .95, 1.1, 1.0, 1.1, .9, .5)], .62), c, .055))
        for i in range(4):      # sharp creases between and along the folds, each of its own length
            o = (i*2+.5)%m; th = th0+2*math.pi*(o+q.uniform(-.2, .2))/m; u0, u1 = q.uniform(-.95, -.35), q.uniform(.30, .95); vs = np.linspace(u0, u1, 6)
            k.append(spl(f"crease{i}", run(th, q.uniform(-.35, .35), q.uniform(.12, .30), 2*i, vs, [x*q.uniform(.85, 1.15) for x in (.020, .040, .048, .046, .038, .020)], .9), shade(c, .74), .030, mode="sub"))
        k.append(ball("scar", [a*.96, bend*.6, 0], [.12, .13, .13], shade(c, .62), mode="sub", blend=.05))
        return grp(f"form{j}", k)
    dims = [(1.52, .78, 1.02, 7, 21), (1.38, .84, .96, 6, 22), (1.55, .72, .94, 8, 23), (1.32, .86, 1.04, 6, 24)]; F_ = [form(i, *d, TONES[i]) for i, d in enumerate(dims)]
    # each raisin slides in towards the middle, or down on the heap, until it presses on one that lies already
    g = np.random.default_rng(2); u_ = g.normal(size=(260, 3)); u_ /= np.linalg.norm(u_, axis=1)[:, None]; lying, heap = [], []
    def place(f, n_, az, tn, pt, rl, rad_=None, y=None):
        L_, H_, W_ = dims[f][:3]; ro = [pt, az+tn, rl]; M = rot(ro); w = math.radians(az); at_ = lambda r_, y_: V(r_*math.sin(w), y_, r_*math.cos(w)); pts = (u_*V(L_, H_, W_)*.49)@M.T
        low = -pts[:, 1].min()-.03; hit = lambda c_: SDF(lying)(pts+c_).min() < -.028 if lying else True   # the first one lies in the middle
        if rad_ is None:        # on the table: from outside inwards
            r_ = 6. if lying else 0
            while r_ > .02 and not hit(at_(r_, low)): r_ -= .02
            c_ = at_(max(0, r_), low)
        else:                   # from above downwards
            y = 4.
            while y > low and not hit(at_(rad_, y)): y -= .02
            c_ = at_(rad_, y)
        for q in range(n_): Q = rot((0, 360*q/n_, 0)); lying.append(ball("r", R(Q@c_), R([L_*.98, H_*.98, W_*.98]), "#000000", rotate=euler(Q@M)))
        i = len(heap); one = {**F_[f], "name": f"raisin{i}", "at": R(c_), "rotate": ro}; heap.append(one if n_ == 1 else grp(f"three{i}", [one], repeat=rad(n_, 0, "y")))
    for q in ((3, 1, 0, 20, 3, 4), (0, 3, 10, 70, 0, 6), (2, 3, 68, 105, -4, -5), (1, 3, 30, 78, 5, -4), (3, 3, 62, 35, 0, 8), (0, 3, 95, 98, 4, 0), (2, 3, 122, 60, -3, 6), (1, 1, 78, -78, 4, 3), (2, 1, 262, -100, 0, 5)): place(*q)
    for q in ((1, 3, 42, 62, 12, 14, 1.75), (0, 3, 98, 118, -8, 12, 1.70), (3, 3, 70, 30, 10, -12, .72)): place(*q)
    save(FO+"raisins", "c04", "Little heap of 30 raisins, 1.3 to 1.6 cm long, drawn in centimetres. Mass: a flattened oval core; six to eight uneven ridges wander over it from tip to tip and meet at both ends, so that the furrows between them are the wrinkles, with a few joining wrinkles and a stem scar. Four unlike forms, turned every way: two rings on the table, two more on top, two raisins a little apart. Repeats: each lying three times round the middle.",
         {"schema": 1, "is": "raisins", "aka": ["raisin", "dried grapes"], "mount": "surface", "setting": ["kitchen"], "layers": {"Fruit": {"material": "fruit"}}}, [L("Fruit", [grp("Raisins", [*heap, box("floor", [0, -2, 0], [30, 4, 30], TONES[1], mode="sub")], size=.0103)], .55)])


FUN = {k: v for k, v in list(globals().items()) if k in ("wolf", "rat", "tiger", "fox", "sheep", "police", "king", "lettuce", "raisins")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
