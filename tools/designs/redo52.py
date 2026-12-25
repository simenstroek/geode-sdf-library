"""REDO 52: mouse, hamster, guinea_pig, hedgehog; otter, weasel, skunk, raccoon.
Usage: python tools/designs/redo52.py [name ...]   (writes the candidate; no name: all)"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, save, T, bigger, put
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line, locks
from redo37 import gather, inside
from redo46 import head_group, solid, eye_at
from redo49 import out, along, strand, FUR, AN
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
MEAT = "#a8443c"


def recolour(x, a, b):
    """The same shape with colour a turned into b."""
    y = dict(x)
    if y.get("color") == a: y["color"] = b
    if "children" in y: y["children"] = [recolour(k, a, b) for k in y["children"]]
    return y
def digits(n, o, yaw, fan, r0, l, palm, c, cc, claw=.26, up=1.0):
    """Hand or foot flat on the ground: palm (at, size), spread fingers (angle, share of the length, x of the root) with a knuckle, small claws."""
    k = [ball("palm", R(palm[0]), R(palm[1]), c)]
    for i, (a, f, x) in enumerate(fan):
        d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); b = V(x, 0, palm[0][2]+palm[1][2]*.26); q = lambda t, y: b+d*l*f*t+V(0, y, 0)
        k.append(spl(f"finger{i}", [(*q(0, r0*1.65), r0), (*q(.42, r0*2.2*up), r0*.95), (*q(.78, r0*1.4), r0*.88), (*q(1, r0*.92), r0*.74)], c, r0*.5))
        if claw: k.append(spl(f"claw{i}", [(*q(.96, r0*1.05), r0*.52), (*q(1+claw*.55, r0*.80), r0*.42), (*q(1+claw, r0*.36), max(.0101, r0*.2))], cc, .003))
    return grp(n, k, at=R(o), rotate=[0, yaw, 0])
def grasp(n, at, y, z, fan, r, l, palm, c, cc, curl=.5, claw=.3, thumb=None):
    """Hand in the air: fingers along z, its back towards y; fan: (x, share of the length, sideways)."""
    k = [ball("palm", [0, 0, 0], R(palm), c)]; w = palm[2]*.34
    for i, (x, f, s) in enumerate(fan):
        a, m, e = V(x, .1*r, w), V(x+s*l*.5, r*.9, w+l*f*.52), V(x+s*l, -curl*l*f, w+l*f*.92); k.append(spl(f"finger{i}", [(*a, r), (*m, r*.95), (*e, r*.74)], c, r*.5))
        if claw: d = unit(e-m); k.append(spl(f"nail{i}", [(*e, r*.50), (*(e+d*l*claw*.55), r*.40), (*(e+d*l*claw+V(0, -.1*r, 0)), max(.0101, r*.2))], cc, .003))
    if thumb: a, b = thumb; k.append(spl("thumb", [(*a, r), (*((V(a)+V(b))/2+V(0, 0, r*.3)), r*.9), (*b, r*.75)], c, r*.5))
    return put(n, basis(y, z), at, k)
def dish(n, d, t, c, ci, at, ro, fold=True, blend=.02, narrow=1.0, **w):
    """Thin round ear: a shell of thickness t, hollow to +z, on a short stalk."""
    W_, H_ = d*narrow, d*1.06; k = [ball("shell", [0, H_*.51, 0], R([W_, H_, d*.42]), c), ball("root", [0, -.02*d, -.115*d], R([d*.38, d*.52, d*.20]), c, blend=d*.10), ball("bowl", [0, H_*.515, t*1.25+d*.045], R([W_-1.7*t, H_-1.7*t, d*.42]), ci, mode="sub", blend=t*.35)]
    if fold: k.append(ball("fold", R([W_*.13, H_*.20, d*.02]), R([d*.11, d*.42, d*.13]), c, blend=d*.05, rotate=[0, 0, -12]))
    return grp(n, k, at=R(at), rotate=list(ro), blend=blend, **m_, **w)


# ================================================================ mouse (1 unit = 4 cm)
def mouse():
    C, PA, SK, SK2, SD, CL = "#aa9a8a", "#e6ddd0", "#eab6aa", "#dfa295", "#c47f78", "#f1e5d6"
    core = [spl("trunk", [(0, .325, -.300, .300), (0, .430, -.270, .360), (0, .680, -.130, .325), (0, .890, .040, .245)], C), ball("belly", [0, .370, .010], [.60, .60, .50], C, blend=.10), spl("spine", [(0, .640, -.420, .120), (0, .860, -.260, .130), (0, 1.020, -.050, .120)], C, .10)]
    neck = [spl("neck", [(0, .860, .040, .225), (.005, .980, .160, .205), (.01, 1.030, .260, .190)], C, .10), ball("throat", [0, .860, .240], [.30, .30, .26], C, blend=.08)]
    legs, skin = [], []
    for sg, dz in ((1, .04), (-1, -.03)):
        legs += [B.muscle(f"haunch{sg}", (sg*.185, .560, -.260+dz*.5), (sg*.330, .200, .110+dz), .28, .60, C, .08, long=1.18), spl(f"shin{sg}", [(sg*.330, .190, .080+dz, .098), (sg*.325, .110, -.030+dz, .070)], C, .05)]
        o = V(sg*.320, 0, -.06+dz); a = sg*13; d = rot([0, a, 0])@V(0, 0, 1)
        skin += [spl(f"sole{sg}", [(*(o+V(0, .062, -.02)), .050), (*(o+d*.16+V(0, .052, 0)), .046), (*(o+d*.27+V(0, .050, 0)), .050)], SK, .02), digits(f"foot{sg}", o+d*.30, a, [(-26, .72, -.048), (-10, .97, -.025), (2, 1.05, 0), (14, .97, .025), (32, .72, .048)], .022, .180, ((0, .045, 0), (.150, .064, .150)), SK, CL)]
    # small hands: one held higher, both limp, the fingers a little spread
    for sg, dy, dz in ((1, .025, .02), (-1, -.060, -.01)):
        E_, W_ = V(sg*.270, .590+dy*.3, .150), V(sg*.120, .660+dy, .390+dz)
        legs += [B.muscle(f"arm{sg}", (sg*.170, .880, .090), E_, .150, .230, C, .06, long=1.22), spl(f"fore{sg}", [(*E_, .090), (*(E_*.5+W_*.5+V(sg*.015, -.02, 0)), .072), (*W_, .046)], C, .05)]
        skin.append(spl(f"wrist{sg}", [(*(W_+V(sg*.012, 0, -.03)), .037), (*(W_+V(-sg*.004, .006, .045)), .031)], SK, .01))
        skin.append(grasp(f"hand{sg}", W_+V(-sg*.012, .004, .075), (sg*.10, .75, .55), (-sg*.12, -.62, .80), [(-.034, .82, -.16), (-.012, 1, -.05), (.012, 1, .05), (.034, .82, .16)], .0185, .125, (.088, .050, .098), SK, CL, .22, .26))
    at, ro, ln = (.012, 1.030, .130), (13, 15, -4), .720; h = B.Head(C)
    h.mass(ball("cranium", [0, .055, .27], [.620, .580, .640], C), ball("cheek", [.160, -.075, .36], [.360, .380, .460], C, blend=.08, **m_), ball("brow", [.120, .115, .47], [.20, .14, .26], C, blend=.07, **m_),
           spl("snout", [(0, -.010, .46, .215), (0, -.050, .63, .160), (0, -.082, .78, .108), (0, -.092, .860, .078)], C, .06), ball("lip", [.050, -.128, .765], [.125, .120, .200], C, blend=.03, **m_), spl("jaw", [(0, -.175, .36, .120), (0, -.200, .54, .080), (0, -.198, .680, .052)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.185, .065, .50), 60, 12, .080, .074, .070, 0, "#1d1210", C, "#5b463c", (.98, .98), .024, face=.08)
    ear = dish("ear", .640, .042, SK2, SK, (.222, .240, .150), (-14, 34, -30), False)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.095, .074, .070], SD), ball("nostril", [.028, -.004, .024], [.024, .022, .030], "#7a4440", mode="sub", **m_), box("cleft", [0, -.024, .03], [.007, .05, .03], "#7a4440", mode="sub")], at=[0, -.082, .938])]
    pale = [patches("muzzle", mass, [ball("under", [0, -.265, .46], [.42, .28, .80], PA), ball("lip", [.105, -.168, .640], [.28, .165, .68], PA, rotate=[6, 0, 0], **m_)], PA, .010, blend=.05)]
    PF = B.Hide(bigger(mass, .010)); deep = [line("smile", PF, side(), [(.845, -.172), (.78, -.190), (.70, -.190), (.62, -.166)], .0105, "#6b4a3c", .014, 7, **m_), B.groove("philtrum", PF, front, [(0, -.105), (0, -.140), (0, -.172)], [.008, .010, .010], "#6b4a3c", .014)]
    dots = [ball(f"whisker{i}", R(hF.hits([side()(z, y)])[0][0]), [.018]*3, "#6b4a3c", **m_) for i, (z, y) in enumerate(((.70, -.085), (.76, -.095), (.67, -.125), (.735, -.130)))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .10
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg
        fd += [line(f"thigh{sg}", F, v, [(-.330+j, .725), (-.150+j, .720), (.030+j, .600), (.170+j, .420)], .030, C, .022, 9, blend=.045), line(f"arm{sg}", F, v, [(-.050, .930), (-.010, .760), (.050, .620), (.150, .545)], .024, C, .018, 7, blend=.034)]
        tf += soft(f"ham{sg}", F, v, [(-.500+j, .420, -.075, -.165), (-.380-j, .330, -.070, -.150)], .058, C, .24, .8)
    bib = [patches("bib", [*core, *neck], [spl("run", [(.01, 1.00, .42, .130), (0, .80, .34, .150), (0, .56, .32, .190), (0, .30, .28, .200), (0, .10, .16, .150)], PA), *[ball(f"lock{i}", R([sg*x, y, z]), [.075, .20, .22], PA, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.150, .74, .26, 14), (.195, .50, .24, 14)))]], PA, .012, blend=.03)]
    # tail: longer than the body, laid in an open S behind it, ringed all the way
    tp = [(0, .130, -.560, .095), (-.010, .088, -.760, .075), (-.080, .066, -1.000, .065), (-.110, .058, -1.250, .057), (.020, .051, -1.500, .050), (.260, .045, -1.600, .044), (.460, .038, -1.480, .037), (.540, .031, -1.230, .030), (.660, .025, -1.020, .023), (.840, .020, -.960, .0175)]
    cv = curve(tp, 20); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); tail = [spl("tail", tp, SK2, .02)]; u, i = .10, 0
    while u < sl[-1]-.05: q, d = at_(u), unit(at_(u+.01)[:3]-at_(u-.01)[:3]); g = q[3]*.55; tail.append(rod(f"ring{i}", q[:3]-d*g*.5, q[:3]+d*g*.5, q[3]*1.12, SK2, round=.55)); u += q[3]*.95+.016; i += 1
    Ls = [("Meat", inflate(core, -.06, MEAT), .6), ("Fur_grey", [grp("coat", [*coat, *tf, *fd, H("Head", [*ec, *dots], blend=.012), H("Lines", solid(deep), mode="sub")])], .85), ("Fur_pale", [grp("pale", bib), H("Face", [grp("muzzle", [*pale, *deep])])], .85), ("Skin_ears_tail", [H("Ears", [ear, *nose]), grp("limbs", [*skin, *tail])], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("mouse", "c02", "House mouse sitting up on its haunches, back arched, small hands held loosely before the chest, one a little higher, the head turned. Drawn in units of 4 cm inside a shrunk group. Mass: egg of a body on folded haunches, no visible neck, head a short wedge to a pointed pink nose. Bare skin is a layer of its own: two very large thin dished ears, hands with four fingers, long hind feet with five toes, a ringed tail longer than the body laid in an S. Cut: ear bowls, lids, mouth, nostrils, soft lines of thigh and arm. Added: pale bib and muzzle, beady eyes. Mirror: face; limbs differ.",
        "mouse", ["mice"], ["garden"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_pale": FUR(), "Skin_ears_tail": "skin", "Obsidian_eyes": "obsidian"}, .04, ("Fur_grey", "Fur_pale", "Skin_ears_tail"))
    head_spot(AN+"mouse", "c02", V(at)+rot(ro)@(V(0, .205, .32)*ln), .56*ln, .04, facing(ro))


# ================================================================ hamster (1 unit = 5 cm)
def hamster():
    C, C2, W, SK, SK2, SD, CL, D = "#e3a55c", "#c98743", "#f7f0e4", "#efb9a8", "#b98d84", "#d98c84", "#f3e8da", "#7a4c2c"
    core = [spl("trunk", [(0, .400, -.260, .400), (0, .560, -.220, .500), (0, .840, -.090, .455), (0, 1.080, .040, .350)], C), ball("belly", [0, .480, .100], [.92, .86, .74], C, blend=.14), ball("rump", [0, .330, -.300], [.92, .62, .74], C, blend=.10)]
    neck = [spl("neck", [(0, 1.060, .060, .345), (.01, 1.200, .170, .325), (.01, 1.260, .260, .310)], C, .12)]
    legs, skin = [], []
    for sg, dz in ((1, .03), (-1, -.03)):
        legs += [B.muscle(f"haunch{sg}", (sg*.300, .560, -.250), (sg*.430, .200, .200+dz), .34, .66, C, .12, long=1.12)]
        o = V(sg*.400, 0, .300+dz); a = sg*15
        skin += [spl(f"sole{sg}", [(*(o+V(0, .070, -.14)), .064), (*(o+V(0, .066, .06)), .068)], SK), digits(f"foot{sg}", o+V(sg*.02, 0, .08), a, [(-34, .74, -.066), (-14, .96, -.034), (2, 1.04, 0), (18, .96, .034), (38, .74, .066)], .031, .190, ((0, .058, 0), (.205, .092, .200)), SK, CL, .24)]
    # both hands round one seed, the left a little higher
    for sg, dy in ((1, .020), (-1, -.020)):
        E_, W_ = V(sg*.470, .800, .250), V(sg*.190, .845+dy, .610)
        legs += [B.muscle(f"arm{sg}", (sg*.330, 1.110, .110), E_, .24, .34, C, .10, long=1.18), spl(f"fore{sg}", [(*E_, .140), (sg*.390, .790, .440, .118), (*W_, .076)], C, .08)]
        k = [ball("palm", R(W_+V(-sg*.026, .004, .080)), [.105, .150, .150], SK)]
        for i, (y, l) in enumerate(((.058, .92), (.020, 1.), (-.020, 1.), (-.058, .88))):
            p = W_+V(-sg*.030, .004+y, .130); e = V(sg*.060, .845+dy+y*1.15, .905+.012*(1.5-abs(i-1.5))); m = (p+e)/2+V(sg*.038, .006, .012); k.append(spl(f"finger{i}", [(*p, .031), (*m, .030), (*(m*.35+e*.65+V(sg*.010, 0, .016)), .027), (*e, .022)], SK, .012)); k.append(spl(f"nail{i}", [(*(e+V(0, 0, 0)), .015), (*(e+V(-sg*.030, -.006, -.012)), .0105)], CL, .003))
        skin.append(grp(f"hand{sg}", k, blend=.03))
    husk = [lathe("husk", [0, 0, 0], [[0, -.190], [.050, -.165], [.092, -.095], [.104, -.030], [.090, .050], [.050, .130], [.018, .178], [0, .190]], "#4a4038")]
    seed = [grp("Seed", [*husk, *[grp(f"stripe{i}", [box("s", [0, 0, .104], [.026, .5, .10], "#efe4cd"), {**husk[0], "color": "#efe4cd", "profile": [[a and a+.004, b*1.01] for a, b in husk[0]["profile"]], "mode": "intersect"}], rotate=[0, a, 0]) for i, a in enumerate((-72, -36, 0, 36, 72, 180))]], at=[0, .860, .800], rotate=[-14, 0, 9])]
    at, ro, ln = (.012, 1.250, .110), (4, 13, -4), .920; h = B.Head(C)
    h.mass(ball("cranium", [0, .055, .30], [.800, .660, .700], C), ball("cheek", [.245, -.165, .390], [.490, .450, .540], C, blend=.07, **m_), ball("brow", [.140, .120, .50], [.26, .18, .28], C, blend=.08, **m_),
           spl("snout", [(0, -.005, .50, .245), (0, -.045, .66, .190), (0, -.066, .760, .140)], C, .09), ball("lip", [.066, -.132, .745], [.165, .150, .210], C, blend=.04, **m_), spl("jaw", [(0, -.210, .42, .150), (0, -.230, .60, .105), (0, -.222, .690, .074)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.205, .085, .52), 46, 8, .068, .072, .068, 0, "#1d1210", C, "#5a3423", (.98, .98), .020, face=.12)
    ear = dish("ear", .400, .030, SK2, "#dba79c", (.275, .290, .200), (-10, 34, -36), False, narrow=.94)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.120, .085, .075], SD), ball("point", [0, -.028, .004], [.060, .060, .060], SD, blend=.02), ball("nostril", [.034, -.006, .026], [.028, .022, .030], "#7a4440", mode="sub", **m_), box("cleft", [0, -.030, .03], [.007, .06, .03], "#7a4440", mode="sub")], at=[0, -.052, .888])]
    pale = [patches("muzzle", mass, [ball("lip", [.085, -.150, .790], [.225, .200, .300], W, **m_), ball("under", [0, -.330, .50], [.62, .36, .80], W), ball("mid", [.200, -.200, .640], [.24, .20, .36], W, **m_), ball("cheek", [.330, -.215, .46], [.42, .32, .56], W, rotate=[0, 0, 8], **m_)], W, .010, blend=.09)]
    PF = B.Hide(bigger(mass, .010)); deep = [B.groove("smile", PF, front, [(0, -.170), (.040, -.196), (.095, -.196), (.140, -.170)], [.010, .012, .012, .009], D, .015, **m_), B.groove("philtrum", PF, front, [(0, -.085), (0, -.125), (0, -.172)], [.009, .010, .010], D, .015)]
    dots = [ball(f"whisker{i}", R(PF.hits([look((.08, -.14, .78), 26)(x, y)])[0][0]), [.017]*3, "#a98674", mode="sub", **m_) for i, (x, y) in enumerate(((.020, .030), (.060, .028), (.035, -.006), (.078, -.008)))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .16
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = inside(at, ro, ln, side(sg))
        fd += [line(f"thigh{sg}", F, v, [(-.300+j, .700), (-.080+j, .690), (.120+j, .590), (.260+j, .420)], .034, C, .024, 9, blend=.06)]; tf += soft(f"flank{sg}", F, v, [(-.260+j, .960, -.110, -.210), (-.440-j, .700, -.090, -.220), (-.420+j, .400, -.090, -.200)], .085, C, .16, .8)
        tf += soft(f"ruff{sg}", F, u, [(.24, -.13, -.17, -.20), (.28, -.27, -.13, -.20)], .070, C, .10, .8)
    tail = [spl("tail", [(0, .200, -.600, .070), (0, .185, -.690, .052), (0, .180, -.735, .034)], SK, 0)]
    bib = [patches("bib", [*core, *neck], [spl("run", [(.01, 1.20, .50, .240), (0, .96, .50, .270), (0, .64, .52, .330), (0, .34, .46, .330), (0, .10, .30, .260)], W), *[ball(f"lock{i}", R([sg*x, y, z]), [.13, .30, .34], W, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.270, 1.04, .34, 18), (.350, .66, .30, 16), (.340, .42, .34, 10)))]], W, .014, blend=.09)]
    mk, wk = [], []
    for sg in (1, -1):
        u = inside(at, ro, ln, side(sg)); mk.append(B.mark(f"cheek{sg}", F, u, [(.40, -.030), (.27, -.050), (.17, -.130), (.12, -.260)], [0, .042, .046, 0], C2, .014)); wk.append(B.mark(f"flash{sg}", F, u, [(.24, .075), (.12, .010), (.045, -.110), (.020, -.260)], [0, .042, .050, 0], W, .014))
    Ls = [("Meat", inflate(core, -.085, MEAT), .6), ("Fur_golden", [grp("coat", [*coat, *tf, *fd, H("Head", ec, blend=.012), H("Lines", solid(deep), mode="sub")]), *mk], .85), ("Fur_white", [grp("white", bib), *wk, H("Face", [grp("muzzle", [*pale, *deep, *dots])])], .85), ("Skin_paws", [H("Ears", [ear, *nose]), grp("limbs", [*skin, *tail])], .5), ("Seed", seed, .6), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("hamster", "c02", "Golden hamster sitting up, round as a pear, its cheeks full, a striped sunflower seed held in both hands; the head turned a little. Drawn in units of 5.5 cm inside a shrunk group. Mass: a broad egg of a body on folded haunches, a wide short head without a neck. Cut: ear bowls, lids, mouth, nostrils, soft lines of thigh and arm. Added: white bib, cheek pouches and muzzle as proud patches, a white and a darker flash behind the cheek, pink hands with four fingers round the seed, short feet with five toes, a stub of a tail. Mirror: face; limbs differ a little.",
        "hamster", ["hammy"], ["home"], Ls, {"Meat": "meat", "Fur_golden": FUR(), "Fur_white": FUR(), "Skin_paws": "skin", "Seed": "plant", "Obsidian_eyes": "obsidian"}, .055, ("Fur_golden", "Fur_white", "Skin_paws"))
    head_spot(AN+"hamster", "c02", V(at)+rot(ro)@(V(0, .235, .33)*ln), .68*ln, .055, facing(ro))


# ================================================================ guinea pig (1 unit = 10 cm)
def guinea_pig():
    W, G, G2, K, SK, SD, CL, D, IN = "#f5eee2", "#cf8748", "#b87338", "#4f443e", "#eeb6a6", "#d98c84", "#efe2d0", "#7a4c3a", "#9c6e60"
    core = [spl("trunk", [(0, .540, .500, .400), (0, .590, .170, .505), (0, .620, -.300, .565), (0, .590, -.700, .520), (0, .500, -.960, .390)], W), spl("belly", [(0, .390, .420, .310), (0, .390, -.050, .370), (0, .400, -.700, .370)], W, .10)]
    neck = [spl("neck", [(0, .690, .330, .410), (.01, .730, .560, .380)], W, .12)]
    legs, skin = [], []
    for sg, dz in ((1, .05), (-1, -.04)):
        legs += [B.muscle(f"shoulder{sg}", (sg*.270, .720, .430), (sg*.400, .300, .600+dz), .26, .46, W, .10, long=1.15), spl(f"fore{sg}", [(sg*.395, .330, .600+dz, .150), (sg*.400, .150, .680+dz, .098)], W, .06),
                 B.muscle(f"haunch{sg}", (sg*.330, .760, -.640), (sg*.520, .260, -.300+dz), .34, .72, W, .12, long=1.15), ball(f"heel{sg}", [sg*.490, .170, -.400+dz], [.26, .28, .42], W, blend=.08)]
        skin += [spl(f"wrist{sg}", [(sg*.400, .140, .690+dz, .066), (sg*.405, .075, .760+dz, .060)], SK), digits(f"hand{sg}", (sg*.408, 0, .790+dz), sg*12, [(-30, .82, -.062), (-10, 1, -.024), (10, 1, .024), (30, .82, .062)], .030, .135, ((0, .056, 0), (.165, .092, .150)), SK, CL, .34),
                 spl(f"sole{sg}", [(sg*.500, .070, -.360+dz, .064), (sg*.520, .066, -.160+dz, .066)], SK), digits(f"foot{sg}", (sg*.525, 0, -.110+dz), sg*14, [(-20, .92, -.052), (0, 1.02, 0), (20, .92, .052)], .034, .160, ((0, .060, 0), (.165, .094, .170)), SK, CL, .32)]
    at, ro, ln = (.015, .735, .340), (5, 12, -3), 1.060; h = B.Head(W)
    h.mass(ball("cranium", [0, .070, .30], [.800, .680, .780], W), ball("cheek", [.205, -.120, .42], [.460, .480, .560], W, blend=.10, **m_), ball("brow", [.150, .150, .50], [.28, .20, .32], W, blend=.08, **m_),
           spl("snout", [(0, -.010, .50, .290), (0, -.040, .70, .255), (0, -.066, .825, .205)], W, .09), spl("bridge", [(0, .185, .46, .130), (0, .125, .68, .115), (0, .040, .855, .095)], W, .08), ball("lip", [.076, -.150, .850], [.185, .180, .210], W, blend=.05, **m_), spl("jaw", [(0, -.240, .44, .170), (0, -.270, .64, .130), (0, -.260, .770, .095)], W, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.215, .110, .53), 62, 10, .070, .070, .064, 0, "#24150f", G, "#4a2c20", (.98, .98), .018, face=.10)
    ears = {}
    for sg, c in ((1, G), (-1, K)):
        a = grp("ear", [spl("petal", [(0, -.04, 0, .070), (0, .070, .010, .130), (0, .190, .006, .150), (0, .300, -.020, .105), (0, .370, -.045, .050)], c), box("front", [0, .15, .190], [.8, 1, .30], IN, mode="sub", rotate=[4, 0, 0], blend=.02), ball("bowl", [.012, .150, .075], [.200, .300, .130], IN, mode="sub", blend=.02), box("back", [0, .15, -.205], [.8, 1, .30], c, mode="sub", rotate=[-8, 0, 0], blend=.05), ball("notch", [-.165, .270, 0], [.12, .15, .4], c, mode="sub", blend=.03)], at=[.300, .345, .270], rotate=[34, 6, -112], blend=.03)
        ears[sg] = a if sg > 0 else flip(a)
    # colours: one side of the head ginger, the other black, a white blaze between; white collar; ginger rear with a black saddle
    sk0 = flat(mass, at, ro, ln); sk0[0]["blend"] = .10; whole = [*core, *neck, *sk0]
    def cheek(sg, c):
        spots = [ball("eye", [sg*.345, .090, .470], [.44, .46, .54], c), ball("crown", [sg*.290, .330, .230], [.40, .40, .46], c), ball("low", [sg*.420, -.140, .330], [.42, .42, .44], c)]
        spots += [ball(f"lock{i}", [sg*x, y, z], [.20, .16, l], c, rotate=[rx, 0, 0]) for i, (x, y, z, l, rx) in enumerate(((.36, .300, .010, .34, 16), (.42, .150, .000, .40, 4), (.46, .000, .010, .36, -6), (.46, -.150, .030, .40, -14), (.40, -.300, .080, .36, -30)))]
        return patches(f"side{sg}", whole, flat(spots, at, ro, ln), c, .013, blend=.02)
    B0 = [*core, *legs]; rear = B0
    gin = [patches("rear", rear, [box("half", [0, .8, -1.15], [2, 2.4, 1.60], G), *[ball(f"lock{i}", R([.55*math.sin(a), .60+.55*math.cos(a), -.330]), [.24, .24, (.50, .34, .60, .40)[i % 4]], G, rotate=[0, 0, -math.degrees(a)]) for i, a in enumerate(np.radians(np.arange(-150, 151, 21)))]], G, .014, blend=.02)]
    blk = [patches("saddle", [*core, *[x for x in legs if x["name"] == "haunch1"]], [ball("a", [.24, 1.05, -.640], [1.00, .80, .56], K, rotate=[0, 16, 0]), ball("b", [.60, .70, -.720], [.50, .74, .46], K), *[ball(f"lock{i}", R(p), [.17, l, .17], K, rotate=[rx, 0, 0]) for i, (p, l, rx) in enumerate((((.60, .40, -.80), .44, 14), ((.60, .42, -.66), .54, 6), ((.58, .52, -.54), .44, -4), ((.50, .56, -.93), .40, 24)))]], K, .026, blend=.03)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.150, .092, .070], SD), ball("point", [0, -.036, .004], [.070, .075, .060], SD, blend=.02), ball("nostril", [.042, .000, .026], [.040, .026, .036], D, mode="sub", rotate=[0, 0, 24], **m_), box("cleft", [0, -.040, .03], [.008, .08, .03], D, mode="sub")], at=[0, -.010, .968], rotate=[-8, 0, 0])]
    deep = [B.groove("smile", hF, front, [(0, -.225), (.040, -.255), (.100, -.262), (.150, -.236)], [.010, .012, .012, .009], D, .016, **m_), B.groove("philtrum", hF, front, [(0, -.075), (0, -.150), (0, -.228)], [.009, .010, .010], D, .016)]
    dots = [ball(f"whisker{i}", R(hF.hits([look((.09, -.14, .84), 30)(x, y)])[0][0]), [.020]*3, "#b59a86", **m_) for i, (x, y) in enumerate(((.010, .034), (.060, .030), (.030, -.010), (.080, -.012)))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .10
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); GF = B.Hide([*coat, *inflate(rear, .014, G)]); fd, tf, tg = [], [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = inside(at, ro, ln, side(sg))
        tg += soft(f"flank{sg}", GF, v, [(-.500+j, .560, -.170, -.180), (-.760-j, .620, -.130, -.210), (-.830+j, .360, -.100, -.170)], .090, G, .14, .8)
    tg += soft("rump", GF, back, [(-.16, .640, -.01, -.24), (.14, .560, .01, -.24)], .095, G, .12, .8)
    Ls = [("Meat", inflate(core, -.10, MEAT), .6), ("Fur_white", [grp("coat", [*coat, *tf, H("Lines", solid([*deep, *dots]), mode="sub")])], .85), ("Fur_ginger", [grp("rear", [*gin, *tg]), cheek(1, G), H("Head_ginger", [ec[0], ears[1]])], .85), ("Fur_black", [grp("saddle", blk), cheek(-1, K), H("Head_black", [recolour(ec[1], G, K), ears[-1]])], .85), ("Skin_paws", [H("Nose", nose), grp("limbs", skin)], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("guinea_pig", "c02", "Guinea pig at rest on its short legs, a long loaf of a body without a tail, the head blunt and high, turned a little. Drawn in units of 10 cm inside a shrunk group. Mass: one thick trunk that runs into the neck and head without a break, low haunches. Cut: petal ears, lids, mouth, nostrils. Added: colours as proud patches with pointed borders: a white blaze and collar, one side of the face ginger and the other black, ginger rear with a black saddle on one side; tiny pink feet, four toes in front and three behind. Mirror: face; colours and legs are not symmetric.",
        "guinea_pig", ["guinea pig", "cavy", "cuy"], ["home"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Fur_ginger": FUR(), "Fur_black": FUR(), "Skin_paws": "skin", "Obsidian_eyes": "obsidian"}, .1, ("Fur_white", "Fur_ginger", "Fur_black", "Skin_paws"))
    head_spot(AN+"guinea_pig", "c02", V(at)+rot(ro)@(V(0, .265, .33)*ln), .66*ln, .1, facing(ro))


# ================================================================ hedgehog (1 unit = 10 cm)
def hedgehog():
    F1, F2, Q0, Q1, Q2, SK, N, CL, D = "#eadcc6", "#b7967a", "#5d4a3c", "#e2cfad", "#a98a68", "#c99a88", "#2a2220", "#d9c7ae", "#5a4236"
    core = [spl("trunk", [(0, .500, .420, .330), (0, .560, .050, .440), (0, .560, -.420, .460), (0, .480, -.760, .330)], F1), ball("skirt", [0, .400, -.240], [1.18, .52, 1.66], F1, blend=.10)]
    neck = [spl("neck", [(0, .520, .300, .350), (.01, .520, .560, .300)], F1, .10)]
    legs, skin = [], []
    for sg, dz in ((1, .05), (-1, -.05)):
        legs += [B.muscle(f"arm{sg}", (sg*.240, .460, .330), (sg*.330, .190, .390+dz), .22, .30, F1, .08), B.muscle(f"ham{sg}", (sg*.270, .440, -.560), (sg*.360, .180, -.420+dz), .28, .42, F1, .08)]
        skin += [spl(f"wrist{sg}", [(sg*.330, .200, .400+dz, .078), (sg*.340, .085, .470+dz, .064)], SK), digits(f"hand{sg}", (sg*.345, 0, .500+dz), sg*12, [(-38, .74, -.064), (-16, .96, -.034), (2, 1.02, 0), (20, .96, .034), (42, .74, .064)], .032, .165, ((0, .060, 0), (.185, .098, .170)), SK, CL, .36),
                 spl(f"ankle{sg}", [(sg*.360, .190, -.440+dz, .084), (sg*.375, .075, -.360+dz, .068), (sg*.385, .066, -.250+dz, .066)], SK), digits(f"foot{sg}", (sg*.390, 0, -.210+dz), sg*14, [(-36, .72, -.064), (-15, .96, -.034), (2, 1.04, 0), (19, .96, .034), (38, .72, .064)], .033, .180, ((0, .062, 0), (.190, .100, .185)), SK, CL, .36)]
    at, ro, ln = (.012, .520, .470), (4, 14, -3), .760; h = B.Head(F1)
    h.mass(ball("cranium", [0, .060, .24], [.740, .640, .660], F1), ball("cheek", [.180, -.110, .34], [.400, .400, .480], F1, blend=.09, **m_), ball("brow", [.115, .115, .44], [.22, .15, .26], F1, blend=.07, **m_),
           spl("snout", [(0, -.030, .46, .215), (0, -.080, .64, .145), (0, -.090, .80, .092), (0, -.075, .900, .066)], F1, .06), ball("lip", [.046, -.130, .800], [.110, .100, .200], F1, blend=.03, **m_), spl("jaw", [(0, -.200, .38, .125), (0, -.205, .56, .078), (0, -.190, .700, .050)], F1, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.155, .050, .50), 46, 10, .066, .064, .058, 4, "#1d1210", F2, "#4a3428", (.98, .98), .014, face=.18)
    mask = [patches("mask", mass, [spl("bridge", [(0, .090, .52, .090), (0, .020, .66, .100), (0, -.030, .84, .085)], F2), ball("round_eye", [.165, .045, .520], [.230, .200, .24], F2, **m_), ball("tear", [.110, -.030, .640], [.13, .11, .28], F2, **m_)], F2, .009, blend=.05)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.130, .108, .100], N), ball("nostril", [.038, -.006, .034], [.030, .026, .036], "#0c0908", mode="sub", **m_), box("cleft", [0, -.03, .045], [.008, .07, .03], "#0c0908", mode="sub")], at=[0, -.058, .965])]
    ear = grp("ear", [ball("shell", [0, .080, 0], [.230, .260, .090], F2), ball("bowl", [0, .085, .055], [.165, .195, .100], "#7d5b4c", mode="sub", blend=.012)], at=[.265, .235, .215], rotate=[-8, 40, -34], blend=.02, **m_)
    deep = [line("smile", hF, side(), [(.860, -.140), (.79, -.168), (.70, -.170), (.62, -.140)], .0100, D, .015, 9, **m_), B.groove("philtrum", hF, front, [(0, -.10), (0, -.13), (0, -.160)], [.008, .009, .009], D, .014)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .10
    coat = [*core, *neck, *legs, *sk]
    # the coat of spines: a dome with stout overlapping cones in staggered rows, all lying back
    c0, rd = V(0, .560, -.260), V(.640, .720, .860); quill = [grp("hide", [ball("dome", R(c0), R(2*rd), Q0), box("below", [0, -.22, -.3], [3, 1.2, 4], Q0, mode="sub", rotate=[-5, 0, 0], blend=.10)])]
    g = np.random.default_rng(3); n = 0
    for j, th in enumerate(np.radians([31, 42, 54, 66, 78, 90, 102, 114, 127, 141, 156, 171])):
        ring = math.sin(th); m = max(3, round(2*math.pi*.68*ring/.200)); 
        for i in range(m):
            ph = 2*math.pi*(i+(j % 2)*.5)/m+g.uniform(-.03, .03); a = V(math.sin(th)*math.sin(ph), math.sin(th)*math.cos(ph), math.cos(th)); p = c0+a*rd
            if p[1] < .400+.05*(p[2] > .2): continue
            nn = unit(a/rd); t = V(math.cos(th)*math.sin(ph), math.cos(th)*math.cos(ph), -math.sin(th))*rd; t = unit(t-nn*(t@nn)); d = unit(nn*(.50 if j > 1 else .62)+t*.86+V(g.uniform(-.07, .07), g.uniform(-.05, .05), 0)); l = g.uniform(.33, .41)*(.80 if j < 2 else 1); q = p-d*.06
            w = .086 if j > 1 else .072; quill.append(lathe(f"spine{n}", R(q+d*l/2), [R(v) for v in ([w*.62, -l/2], [w, -l*.22], [w*.82, l*.08], [w*.42, l*.34], [0, l/2])], (Q1, Q1, Q2)[(i+j) % 3], rotate=euler(basis(d, nn)))); n += 1
    F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg)
        for i, z in enumerate((.36, .20, .04, -.12, -.28, -.44, -.60, -.74)): tf.append(soft(f"skirt{sg}{i}", F, v, [(z+.012*sg, .400-.02*(i % 2), -.085, -.190-.03*(i % 3))], .072, F1, .14, .9)[0])
        u = inside(at, ro, ln, side(sg)); tf += soft(f"cheek{sg}", F, u, [(.40, .00, -.16, -.20), (.44, -.12, -.17, -.19)], .056, F1, .10, .8)
    Ls = [("Meat", inflate(core, -.09, MEAT), .6), ("Fur_cream", [grp("coat", [*coat, *tf, H("Lines", solid(deep), mode="sub")]), H("Mask", [*mask, *ec, ear])], .85), ("Quill", quill, .6), ("Skin_feet", [grp("limbs", skin)], .5), ("Skin_nose", [H("Nose", nose)], .3), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("hedgehog", "c02", "Hedgehog standing on short legs, the pointed face forward and turned a little. Drawn in units of 10 cm inside a shrunk group. Mass: low body, head a cone that ends in a dark round nose; over it a dome of spines with a clear edge above the brow and along the flanks. The spines are stout cones in staggered rows that lie back over one another, pale with darker ones between, on a dark hide. Cut: ear bowls, lids, mouth, nostrils. Added: darker mask from the eyes to the nose, a skirt of soft cream locks under the spines, feet with five toes and claws. Mirror: face; legs in stride.",
        "hedgehog", ["porcupine"], ["garden"], Ls, {"Meat": "meat", "Fur_cream": FUR(), "Quill": {"material": "quill", "hollow": True}, "Skin_feet": "skin", "Skin_nose": "skin", "Obsidian_eyes": "obsidian"}, .1, ("Fur_cream", "Skin_feet"))
    head_spot(AN+"hedgehog", "c02", V(at)+rot(ro)@(V(0, .230, .30)*ln), .62*ln, .1, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("mouse", "hamster", "guinea_pig", "hedgehog", "otter", "weasel", "skunk", "raccoon")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
