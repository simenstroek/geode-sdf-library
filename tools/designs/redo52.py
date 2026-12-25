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
    head_spot(AN+"mouse", "c02", V(at)+rot(ro)@(V(0, .205, .32)*ln), .62*ln, .04, facing(ro))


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
    head_spot(AN+"hamster", "c02", V(at)+rot(ro)@(V(0, .235, .33)*ln), .80*ln, .055, facing(ro))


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
           spl("snout", [(0, -.010, .48, .300), (0, -.040, .64, .275), (0, -.062, .750, .232)], W, .09), spl("bridge", [(0, .185, .44, .135), (0, .140, .62, .125), (0, .070, .800, .110)], W, .08), ball("lip", [.080, -.150, .800], [.200, .195, .220], W, blend=.05, **m_), spl("jaw", [(0, -.240, .42, .175), (0, -.275, .60, .140), (0, -.265, .710, .108)], W, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.215, .110, .53), 62, 10, .070, .070, .064, 0, "#24150f", G, "#4a2c20", (.98, .98), .018, face=.10)
    ears = {}
    for sg, c in ((1, G), (-1, K)):
        a = grp("ear", [spl("petal", [(0, -.04, 0, .070), (0, .070, .010, .130), (0, .190, .006, .150), (0, .300, -.020, .105), (0, .370, -.045, .050)], c), box("front", [0, .15, .190], [.8, 1, .30], IN, mode="sub", rotate=[4, 0, 0], blend=.02), ball("bowl", [.012, .150, .075], [.200, .300, .130], IN, mode="sub", blend=.02), box("back", [0, .15, -.205], [.8, 1, .30], c, mode="sub", rotate=[-8, 0, 0], blend=.05), ball("notch", [-.165, .270, 0], [.12, .15, .4], c, mode="sub", blend=.03)], at=[.300, .345, .270], rotate=[34, 6, -112], blend=.03)
        ears[sg] = a if sg > 0 else flip(a)
    # colours: one side of the head ginger, the other black, a white blaze between; white collar; ginger rear with a black saddle
    sk0 = flat(mass, at, ro, ln); sk0[0]["blend"] = .10; whole = [*core, *neck, *sk0]
    def cheek(sg, c):
        spots = [ball("eye", [sg*.345, .110, .470], [.44, .46, .54], c), ball("crown", [sg*.290, .330, .230], [.40, .40, .50], c), ball("low", [sg*.440, .000, .260], [.50, .50, .56], c)]
        spots += [ball(f"lock{i}", [sg*x, y, z], [.30, .19, l], c, rotate=[rx, 0, 0]) for i, (x, y, z, l, rx) in enumerate(((.38, .290, .010, .40, 14), (.46, .130, -.010, .46, 2), (.46, -.040, .020, .44, -10)))]
        return patches(f"side{sg}", whole, flat(spots, at, ro, ln), c, .013, blend=.02)
    B0 = [*core, *legs]; rear = B0
    gin = [patches("rear", rear, [box("half", [0, .8, -1.15], [2, 2.4, 1.60], G), *[ball(f"lock{i}", R([.55*math.sin(a), .60+.55*math.cos(a), -.330]), [.24, .24, (.50, .34, .60, .40)[i % 4]], G, rotate=[0, 0, -math.degrees(a)]) for i, a in enumerate(np.radians(np.arange(-105, 106, 21)))], *[ball(f"lock_leg{i}", [x, y, -.330], [.40, .20, l], G) for i, (y, l) in enumerate(((.33, .42), (.16, .54), (.02, .40))) for x in (.56, -.56)]], G, .014, blend=.02)]
    blk = [patches("saddle", [*core, *[x for x in legs if x["name"] == "haunch1"]], [ball("a", [.24, 1.05, -.640], [1.00, .80, .56], K, rotate=[0, 16, 0]), ball("b", [.60, .74, -.720], [.50, .66, .48], K), *[ball(f"lock{i}", R(p), [.40, l, .20], K, rotate=[rx, 0, 0]) for i, (p, l, rx) in enumerate((((.60, .50, -.86), .44, 16), ((.60, .47, -.70), .54, 6), ((.58, .56, -.55), .40, -4)))]], K, .026, blend=.03)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.150, .092, .070], SD), ball("point", [0, -.036, .004], [.070, .075, .060], SD, blend=.02), ball("nostril", [.042, .000, .030], [.040, .026, .036], D, mode="sub", rotate=[0, 0, 24], **m_), box("cleft", [0, -.040, .03], [.008, .08, .03], D, mode="sub")], at=R(hF.hits([front(0, -.015)])[0][0]+V(0, 0, .004)), rotate=[-14, 0, 0])]
    deep = [B.groove("smile", hF, front, [(0, -.225), (.040, -.255), (.100, -.262), (.150, -.236)], [.010, .012, .012, .009], D, .016, **m_), B.groove("philtrum", hF, front, [(0, -.075), (0, -.150), (0, -.228)], [.009, .010, .010], D, .016)]
    dots = [ball(f"whisker{i}", R(hF.hits([look((.09, -.14, .79), 30)(x, y)])[0][0]), [.020]*3, "#b59a86", **m_) for i, (x, y) in enumerate(((.010, .034), (.060, .030), (.030, -.010), (.080, -.012)))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .10
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); GF = B.Hide([*coat, *inflate(rear, .014, G)]); fd, tf, tg = [], [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = inside(at, ro, ln, side(sg))
        if sg < 0: tg += soft(f"flank{sg}", GF, v, [(-.500+j, .560, -.170, -.180), (-.760-j, .620, -.130, -.210), (-.830+j, .360, -.100, -.170)], .090, G, .14, .8)
    tg += soft("rump", GF, back, [(-.16, .640, -.01, -.24), (.14, .560, .01, -.24)], .095, G, .12, .8)
    Ls = [("Meat", inflate(core, -.10, MEAT), .6), ("Fur_white", [grp("coat", [*coat, *tf, H("Lines", solid([*deep, *dots]), mode="sub")])], .85), ("Fur_ginger", [grp("rear", [*gin, *tg]), cheek(1, G), H("Head_ginger", [ec[0], ears[1]])], .85), ("Fur_black", [grp("saddle", blk), cheek(-1, K), H("Head_black", [recolour(ec[1], G, K), ears[-1]])], .85), ("Skin_paws", [H("Nose", nose), grp("limbs", skin)], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("guinea_pig", "c02", "Guinea pig at rest on its short legs, a long loaf of a body without a tail, the head blunt and high, turned a little. Drawn in units of 10 cm inside a shrunk group. Mass: one thick trunk that runs into the neck and head without a break, low haunches. Cut: petal ears, lids, mouth, nostrils. Added: colours as proud patches with pointed borders: a white blaze and collar, one side of the face ginger and the other black, ginger rear with a black saddle on one side; tiny pink feet, four toes in front and three behind. Mirror: face; colours and legs are not symmetric.",
        "guinea_pig", ["guinea pig", "cavy", "cuy"], ["home"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Fur_ginger": FUR(), "Fur_black": FUR(), "Skin_paws": "skin", "Obsidian_eyes": "obsidian"}, .1, ("Fur_white", "Fur_ginger", "Fur_black", "Skin_paws"))
    head_spot(AN+"guinea_pig", "c02", V(at)+rot(ro)@(V(0, .265, .33)*ln), .82*ln, .1, facing(ro))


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
            nn = unit(a/rd); t = V(math.cos(th)*math.sin(ph), math.cos(th)*math.cos(ph), -math.sin(th))*rd; t = unit(t-nn*(t@nn)); d = unit(nn*(.50 if j > 1 else .62)+t*.86+V(g.uniform(-.07, .07), g.uniform(-.05, .05), 0)); l = g.uniform(.38, .47)*(.78 if j < 2 else 1); q = p-d*.06
            w = .082 if j > 1 else .066; quill.append(lathe(f"spine{n}", R(q+d*l/2), [R(v) for v in ([w*.70, -l/2], [w, -l*.30], [w*.80, -l*.06], [w*.44, l*.22], [.008, l*.49], [0, l/2])], (Q1, Q1, Q2)[(i+j) % 3], rotate=euler(basis(d, nn)))); n += 1
    F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg)
        for i, z in enumerate((.36, .20, .04, -.12, -.28, -.44, -.60, -.74)): tf.append(soft(f"skirt{sg}{i}", F, v, [(z+.012*sg, .400-.02*(i % 2), -.095, -.230-.03*(i % 3))], .080, F1, .24, .8)[0])
        u = inside(at, ro, ln, side(sg)); tf += soft(f"cheek{sg}", F, u, [(.40, .00, -.16, -.20), (.44, -.12, -.17, -.19)], .056, F1, .10, .8)
    Ls = [("Meat", inflate(core, -.09, MEAT), .6), ("Fur_cream", [grp("coat", [*coat, *tf, H("Lines", solid(deep), mode="sub")]), H("Mask", [*mask, *ec, ear])], .85), ("Quill", quill, .6), ("Skin_feet", [grp("limbs", skin)], .5), ("Skin_nose", [H("Nose", nose)], .3), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("hedgehog", "c02", "Hedgehog standing on short legs, the pointed face forward and turned a little. Drawn in units of 10 cm inside a shrunk group. Mass: low body, head a cone that ends in a dark round nose; over it a dome of spines with a clear edge above the brow and along the flanks. The spines are stout cones in staggered rows that lie back over one another, pale with darker ones between, on a dark hide. Cut: ear bowls, lids, mouth, nostrils. Added: darker mask from the eyes to the nose, a skirt of soft cream locks under the spines, feet with five toes and claws. Mirror: face; legs in stride.",
        "hedgehog", ["porcupine"], ["garden"], Ls, {"Meat": "meat", "Fur_cream": FUR(), "Quill": {"material": "quill", "hollow": True}, "Skin_feet": "skin", "Skin_nose": "skin", "Obsidian_eyes": "obsidian"}, .1, ("Fur_cream", "Skin_feet"))
    head_spot(AN+"hedgehog", "c02", V(at)+rot(ro)@(V(0, .230, .30)*ln), .80*ln, .1, facing(ro))


# ================================================================ otter (1 unit = 40 cm)
def webbed(n, o, a0, ln_, toes, r, SK, SKD, HN):
    """Broad hind foot: arched toes with a sheet of skin between them, claws. -> (skin, claws)"""
    w = max(abs(t[0]) for t in toes)+1; c_, s_ = math.cos(math.radians(w)), math.sin(math.radians(w)); q = ln_*.9
    web = [cyl("sheet", [0, r*.62, 0], ln_*.86, r*1.05, SKD, round=.3), box("fan", [0, 0, ln_*.6], [ln_*1.6, .2, ln_*1.3], SKD, mode="intersect"), *[box(f"side{k}", R([k*q*c_, 0, -q*s_]), [2*q, .3, 5*ln_], SKD, mode="sub", rotate=[0, k*w, 0]) for k in (1, -1)]]
    k, cl = [], []; o = V(o)
    for i, (a, l) in enumerate(toes):
        t = math.radians(a0+a); d = V(math.sin(t), 0, math.cos(t)); p = lambda u, y: o+d*ln_*l*u+V(0, y*r, 0)
        k.append(spl(f"toe{i}", [(*p(.10, 1.6), r*1.15), (*p(.50, 1.45), r*.95), (*p(.80, 1.35), r*.95), (*p(1, .85), r*.80)], SK, r*.5)); cl.append(spl(f"claw{n}{i}", [(*p(.98, 1.0), max(.0104, r*.48)), (*p(1.09, .80), max(.0102, r*.40)), (*p(1.17, .35), .0101)], HN))
    return [grp(f"web{n}", web, at=R(o), rotate=[0, a0, 0]), grp(f"foot{n}", k, blend=r*.6)], cl
def otter():
    C, C2, W, SK, SKD, N, HN, SH, SHD = "#9d7553", "#87623f", "#ecdcc2", "#7d6050", "#66503f", "#2f2624", "#d9c9b0", "#e9c3a0", "#a8714f"
    core = [spl("trunk", [(0, .420, -.170, .225), (0, .660, -.130, .252), (0, .960, -.050, .222), (0, 1.220, .030, .188), (0, 1.400, .070, .172)], C), ball("belly", [0, .560, -.010], [.44, .60, .38], C, blend=.08)]
    neck = [spl("neck", [(0, 1.360, .060, .176), (.004, 1.480, .085, .170), (.006, 1.560, .110, .160)], C, .06)]
    legs, skin, claws = [], [], []
    for sg, dz in ((1, .03), (-1, -.03)):
        legs += [B.muscle(f"thigh{sg}", (sg*.130, .560, -.140), (sg*.215, .260, .060+dz), .22, .36, C, .07, long=1.18), spl(f"shin{sg}", [(sg*.215, .250, .045+dz, .092), (sg*.215, .150, -.020+dz, .070), (sg*.215, .080, .010+dz, .058)], C, .04)]
        a, b = webbed(f"h{sg}", (sg*.220, 0, .020+dz), sg*16, .270, ((-30, .82), (-15, .97), (0, 1.0), (15, .95), (30, .80)), .026, SK, SKD, HN); skin += a; claws += b
        skin.append(spl(f"heel{sg}", [(sg*.215, .060, -.040+dz, .050), (sg*.225, .046, .070+dz, .046)], SK))
    # both hands hold the shell before the chest
    for sg, dy in ((1, .010), (-1, -.010)):
        E_, W_ = V(sg*.245, .960, .120), V(sg*.150, 1.020+dy, .330)
        legs += [B.muscle(f"arm{sg}", (sg*.130, 1.260, .050), E_, .130, .170, C, .05, long=1.22), spl(f"fore{sg}", [(*E_, .072), (sg*.222, .970, .235, .066), (*W_, .050)], C, .04)]
        k = [ball("palm", R(W_+V(-sg*.010, .006, .055)), [.070, .098, .100], SK)]
        for i, (y, l) in enumerate(((.045, .90), (.016, 1.), (-.014, 1.), (-.044, .88))):
            p = W_+V(-sg*.012, .006+y*.9, .085); e = V(sg*.066, 1.022+dy+y*1.15, .500+.012*l); m = (p+e)/2+V(sg*.026, .004, .012); k.append(spl(f"finger{i}", [(*p, .0215), (*m, .0205), (*e, .0165)], SK, .008)); claws.append(spl(f"nail{sg}{i}", [(*e, .0125), (*(e+V(-sg*.024, -.004, .004)), .0101)], HN))
        skin.append(grp(f"hand{sg}", k, blend=.018))
    val = [ball("valves", [0, 0, 0], [.270, .240, .150], SH), ball("hinge", [0, -.108, 0], [.120, .070, .100], SH, blend=.03)]; VF = B.Hide(val)
    ribs = [B.groove(f"rib{k}{i}", VF, v, [(math.sin(a)*q*1.06, -.100+math.cos(a)*q*(1-.10*abs(math.sin(a)))) for q in (.055, .10, .15, .195, .225)], [.0085, .010, .011, .011, .010], SHD, .010, blend=.004) for k, v in (("f", front), ("b", back)) for i, a in enumerate(np.radians([-54, -36, -18, 0, 18, 36, 54]))]
    shell = [grp("Shell", [*val, *ribs, cyl("lip", [0, 0, 0], .5, .008, SHD, axis="z", mode="seam", blend=.004)], at=[0, 1.030, .455], rotate=[-16, 0, 6])]; shell[0]["children"].pop()
    at, ro, ln = (.006, 1.550, .020), (2, 16, -3), .520; h = B.Head(C)
    h.mass(ball("cranium", [0, .050, .27], [.800, .500, .720], C), ball("cheek", [.195, -.090, .38], [.440, .380, .500], C, blend=.08, **m_), ball("brow", [.155, .125, .47], [.24, .13, .24], C, blend=.06, **m_),
           spl("snout", [(0, -.010, .48, .240), (0, -.040, .64, .200), (0, -.050, .750, .165)], C, .07), ball("lip", [.086, -.105, .720], [.230, .200, .270], C, blend=.04, **m_), spl("jaw", [(0, -.190, .36, .140), (0, -.210, .56, .108), (0, -.205, .680, .080)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.190, .105, .54), 36, 8, .062, .058, .052, 6, "#2a1a13", C, "#3a261c", (.95, .95), .012, face=.28)
    ear = grp("ear", [ball("shell", [0, .040, 0], [.150, .160, .085], C2), ball("bowl", [0, .044, .045], [.098, .106, .080], "#5a3b2a", mode="sub", blend=.010)], at=[.345, .130, .190], rotate=[-6, 44, -58], blend=.02, **m_)
    pale = [patches("muzzle", mass, [ball("lip", [.110, -.120, .760], [.280, .230, .360], W, **m_), ball("under", [0, -.250, .44], [.78, .34, .80], W), ball("cheek", [.270, -.150, .46], [.36, .26, .52], W, rotate=[0, 0, 6], **m_)], W, .010, blend=.05)]
    PF = B.Hide(bigger(mass, .010)); deep = [B.groove("smile", PF, front, [(0, -.190), (.045, -.215), (.110, -.218), (.180, -.180)], [.010, .012, .012, .009], N, .016, **m_), B.groove("philtrum", PF, front, [(0, -.060), (0, -.120), (0, -.192)], [.010]*3, N, .016)]
    wp = PF.hits([look((.12, -.12, .74), 34)(x, y) for x, y in ((.000, .030), (.050, .036), (.020, -.004), (.072, .000), (.040, -.040))]); hair = [spl(f"whisker{i}", [(*(p-n*.02), .0165), (*(p+unit(V(.85, .12-.13*i/2, .34))*.16+V(0, -.004, 0)), .0135), (*(p+unit(V(.90, .02-.16*i/2, .12))*(.34-.02*(i % 2))+V(0, -.024, 0)), .0102)], "#f2e8d6", **m_) for i, (p, n) in enumerate(zip(*wp))]
    z0 = hF.hits([front(0, .000)])[0][0]; nose = [grp("nose", [ball("pad", [0, 0, 0], [.220, .120, .100], N), ball("point", [0, -.044, .004], [.105, .080, .085], N, blend=.03), ball("top", [0, .036, -.024], [.150, .070, .09], N, blend=.02), ball("nostril", [.060, -.006, .036], [.050, .034, .045], "#0c0908", mode="sub", rotate=[0, 0, 24], **m_)], at=R(z0+V(0, .004, .008)))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07
    tp = [(0, .440, -.260, .180), (0, .270, -.420, .150), (.004, .140, -.640, .116), (.022, .080, -.880, .082), (.070, .050, -1.110, .052), (.130, .032, -1.290, .028), (.165, .024, -1.380, .016)]
    tail = [spl("tail", tp, C, .10)]
    body = [*core, *neck, *legs]; coat = [*body, *sk, *tail]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .015*sg; u = inside(at, ro, ln, side(sg))
        fd += [line(f"thigh{sg}", F, v, [(-.260+j, .640), (-.110+j, .660), (.030+j, .540), (.110+j, .380)], .022, C, .017, 9, blend=.032), line(f"arm{sg}", F, v, [(-.060, 1.270), (-.040, 1.120), (.020, .980), (.100, .890)], .018, C, .014, 9, blend=.028)]
        tf += soft(f"flank{sg}", F, v, [(-.200+j, .900, -.040, -.170), (-.270-j, .560, -.060, -.160)], .040, C, .10, .8)
        tf += soft(f"nape{sg}", F, u, [(.16, -.16, -.10, -.34), (.06, -.05, -.12, -.36)], .034, C, .08, .8)
    tf += soft("back", F, back, [(-.07, 1.300, -.01, -.190), (.07, 1.140, .01, -.190), (-.09, .960, -.01, -.190), (.09, .760, .01, -.180), (-.02, .600, 0, -.180)], .042, C, .08, .8)
    bib = [patches("bib", [*core, *neck], [spl("run", [(.012, 1.500, .300, .150), (.01, 1.400, .300, .150), (0, 1.200, .270, .145), (0, .900, .240, .150), (0, .600, .230, .150), (0, .360, .130, .110)], W), *[ball(f"lock{i}", R([sg*x, y, z]), [.075, .24, .20], W, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.150, 1.360, .180, 14), (.150, .860, .160, 10), (.150, .640, .140, 10)))]], W, .010, blend=.03)]
    Ls = [("Meat", inflate(core, -.035, MEAT), .6), ("Fur_brown", [grp("coat", [*coat, *tf, *fd, H("Head", [*ec, ear], blend=.006), H("Lines", solid(deep), mode="sub")])], .6), ("Fur_cream", [grp("cream", bib), H("Face", [grp("muzzle", [*pale, *deep])])], .7), ("Skin", [grp("limbs", skin), H("Nose", nose)], .45), ("Shell", shell, .35), ("Hair_whiskers", [H("Whiskers", hair)], .6), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("otter", "c02", "River otter standing up on its hind legs, a ribbed shell held in both hands, the thick tail laid behind as a third leg, the head turned a little. Drawn in units of 40 cm inside a shrunk group. Mass: one long sleek tube from the hips to a neck as wide as the broad flat head; short legs, a tail that tapers from the hips to a point. Cut: lids, mouth, nostrils, ear bowls, ribs of the shell, soft lines of thigh and arm. Added: cream bib and lower face, a wide black nose, stout whiskers, webbed hind feet with five toes, hands with four fingers. Mirror: face; limbs differ a little.",
        "otter", ["river otter", "sea otter"], ["forest"], Ls, {"Meat": "meat", "Fur_brown": FUR(), "Fur_cream": FUR(), "Skin": "skin", "Shell": "shell", "Hair_whiskers": "hair", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, .4, ("Fur_brown", "Skin", "Horn_claws"))
    head_spot(AN+"otter", "c02", V(at)+rot(ro)@(V(0, .195, .28)*ln), .74*ln, .4, facing(ro))


# ================================================================ weasel (1 unit = 16.5 cm)
def weasel():
    C, C2, W, K, N, HN = "#c47a45", "#a9653a", "#f5ecdc", "#3f3733", "#5b3a33", "#5a463a"
    core = [spl("trunk", [(.060, .365, -.760, .106), (.074, .425, -.580, .134), (.048, .490, -.300, .124), (-.012, .455, .020, .120), (-.030, .400, .240, .128)], C)]
    neck = [spl("neck", [(-.030, .420, .230, .124), (-.020, .560, .350, .114), (0, .720, .410, .106), (.012, .850, .420, .098)], C, .05), spl("chest", [(-.030, .345, .240, .085), (-.028, .430, .335, .085), (-.010, .580, .405, .078), (.004, .740, .440, .070)], C, .05)]
    legs, claws = [], []
    pw = dict(w=.110, l=.150, h=.058, toes=4, claw=.020, horn=HN, turn=0)
    # left foot stands, the right one is lifted
    legs += [B.muscle("shoulderL", (.050, .480, .150), (.090, .280, .190), .120, .200, C, .04, long=1.25), spl("foreL", [(.090, .290, .165, .062), (.092, .180, .185, .046), (.090, .080, .215, .038)], C, .03)]
    legs += [B.muscle("shoulderR", (-.110, .480, .160), (-.150, .300, .230), .120, .200, C, .04, long=1.25), spl("foreR", [(-.150, .305, .215, .062), (-.146, .270, .330, .048), (-.138, .262, .420, .037)], C, .03)]
    a, b = B.paw_("foreL", (.090, 0, .245), pw, C); legs += a; claws += b
    a, b = B.paw_("foreR", (-.136, .215, .462), {**pw, "pitch": 42}, C); legs += a; claws += b
    for sg, dz in ((1, -.050), (-1, .070)):
        x = .064+sg*.095; legs += [B.muscle(f"thigh{sg}", (.064+sg*.050, .440, -.640), (x+sg*.015, .230, -.540+dz), .130, .260, C, .05, long=1.22), spl(f"gaskin{sg}", [(x+sg*.010, .235, -.540+dz, .070), (x, .165, -.640+dz, .048), (x, .110, -.715+dz, .034)], C, .03), spl(f"hock{sg}", [(x, .115, -.718+dz, .033), (x, .055, -.670+dz, .031), (x, .040, -.590+dz, .036)], C, .02)]
        a, b = B.paw_(f"hind{sg}", (x, 0, -.565+dz), {**pw, "l": .160, "turn": 6}, C); legs += a; claws += b
    at, ro, ln = (.014, .845, .315), (4, 20, -4), .440; h = B.Head(C)
    h.mass(ball("cranium", [0, .050, .27], [.640, .460, .700], C), ball("cheek", [.155, -.070, .33], [.340, .350, .460], C, blend=.07, **m_), ball("brow", [.120, .105, .470], [.19, .12, .22], C, blend=.05, **m_),
           spl("snout", [(0, -.010, .46, .190), (0, -.040, .62, .142), (0, -.055, .740, .105)], C, .06), ball("lip", [.052, -.095, .720], [.140, .130, .200], C, blend=.03, **m_), spl("jaw", [(0, -.150, .34, .110), (0, -.165, .52, .078), (0, -.160, .650, .055)], C, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.170, .070, .52), 42, 8, .064, .060, .056, 4, "#1d1210", C, "#4a2a1c", (.98, .98), .014, face=.20)
    ear = dish("ear", .245, .038, C2, "#dfae93", (.225, .140, .150), (-8, 34, -34), False, narrow=1.02)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.112, .078, .070], N), ball("nostril", [.032, -.004, .026], [.028, .022, .030], "#2a1714", mode="sub", **m_), box("cleft", [0, -.024, .03], [.008, .05, .03], "#2a1714", mode="sub")], at=[0, -.034, .838])]
    pale = [patches("chin", mass, [ball("lip", [.055, -.155, .740], [.180, .130, .260], W, **m_), ball("under", [0, -.270, .42], [.54, .30, .90], W), ball("cheek", [.180, -.200, .42], [.26, .20, .50], W, **m_)], W, .010, blend=.04)]
    PF = B.Hide(bigger(mass, .010)); deep = [line("smile", PF, side(), [(.790, -.120), (.73, -.142), (.65, -.146), (.57, -.120)], .0100, N, .014, 9, **m_), B.groove("philtrum", PF, front, [(0, -.070), (0, -.100), (0, -.130)], [.009]*3, N, .014)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    tp = [(.055, .400, -.830, .068), (.030, .380, -.970, .056), (-.030, .300, -1.140, .058), (-.085, .245, -1.300, .064), (-.100, .275, -1.450, .062), (-.080, .350, -1.560, .040), (-.066, .400, -1.610, .015)]
    tail = [spl("tail", tp, C, .05)]
    body = [*core, *neck, *legs]; coat = [*body, *sk, *tail]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg
        fd += [line(f"thigh{sg}", F, v, [(-.700+(.0 if sg > 0 else .04), .500), (-.560+(.0 if sg > 0 else .04), .470), (-.470+(-.03 if sg > 0 else .05), .360), (-.460+(-.03 if sg > 0 else .05), .260)], .016, C, .013, 9, blend=.024)]
        tf += soft(f"neck{sg}", F, v, [(.300+j, .740, -.040, -.140), (.250-j, .600, -.060, -.120)], .026, C, .12, .7)
    run = lambda x: [(.02+x, .800, .600, .100), (.005+x, .660, .580, .095), (-.020+x, .500, .500, .095), (-.030+x, .345, .400, .085), (-.028+x, .270, .240, .080)]
    bib = [patches("bib", [*core, *neck, *[q for q in legs if "shoulder" in q["name"]]], [spl("run", run(0), W), spl("belly", [(-.028, .270, .240, .080), (-.010, .315, .020, .072), (.044, .355, -.300, .070), (.070, .290, -.540, .062)], W), *[spl(f"lock{i}", [(x-sg*.075, y+.07, .520, .055), (x-sg*.02, y, .455, .045), (x, y-.075, .405, .014)], W) for i, (x, y, sg) in enumerate(((.092, .640, 1), (-.118, .620, -1), (.080, .500, 1), (-.136, .480, -1)))]], W, .008, blend=.03)]
    TF = B.Hide(tail); tt = along(tp); tip = [patches("tail_end", tail, [box("end", [-.09, .30, -1.560], [.6, .6, .46], K)], K, .007)]
    for i in range(6): a = i*60; tip.append(strand(f"end_lock{i}", TF, tt, [(.700, a), (.655, a+10), (.605, a+4), (.560-.03*(i % 2), a-8)], .024, K, .72, .15, .2))
    for i in range(5): a = 72*i+20; tip.append(strand(f"tuft{i}", TF, tt, [(.74, a), (.84, a+8), (.92, a+4), (.985, a-6)], .026, K, .55, .45, .25))
    Ls = [("Meat", inflate(core, -.020, MEAT), .6), ("Fur_russet", [grp("coat", [*coat, *tf, *fd, H("Head", [*ec, ear], blend=.006), H("Lines", solid(deep), mode="sub")])], .85), ("Fur_cream", [grp("cream", bib), H("Face", [grp("chin", [*pale, *deep])])], .85), ("Fur_black_tail", tip, .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("weasel", "c02", "Weasel standing alert, one forepaw lifted, the long neck drawn up and the head turned. Drawn in units of 16.5 cm inside a shrunk group. Mass: one very long slim tube that swings in an S from the hips over an arched back to an upright neck as thick as the flat head; short legs with true hocks. Cut: ear bowls, lids, mouth, nostrils, soft lines of the thigh. Added: cream chin, throat and belly with pointed borders, a black brush at the end of the tail, large round ears, paws with claws. Mirror: face; the stance is not symmetric.",
        "weasel", ["stoat", "ermine"], ["forest"], Ls, {"Meat": "meat", "Fur_russet": FUR(), "Fur_cream": FUR(), "Fur_black_tail": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, .165, ("Fur_russet", "Horn_claws"))
    head_spot(AN+"weasel", "c02", V(at)+rot(ro)@(V(0, .185, .28)*ln), .60*ln, .165, facing(ro))


# ================================================================ skunk (1 unit = 32 cm)
def skunk():
    K, K2, W, W2, SK, HN, IN = "#5c5558", "#4e484b", "#f6f1e6", "#e6dfd0", "#8d6660", "#d8cbb6", "#7a625e"
    core = [spl("trunk", [(0, .420, .330, .155), (0, .455, .130, .195), (0, .500, -.140, .235), (0, .480, -.380, .215), (0, .450, -.500, .160)], K), spl("topline", [(0, .560, .250, .085), (0, .650, -.020, .095), (0, .680, -.260, .100), (0, .610, -.470, .095)], K, .09)]
    neck = [spl("neck", [(0, .455, .270, .165), (.004, .480, .400, .142), (.008, .485, .480, .125)], K, .06)]
    legs, claws = [], []
    for sg, dz in ((1, .050), (-1, -.055)):
        legs += [B.muscle(f"shoulder{sg}", (sg*.105, .540, .230), (sg*.160, .260, .230+dz*.4), .16, .25, K, .06, long=1.18), spl(f"fore{sg}", [(sg*.160, .290, .215+dz*.4, .088), (sg*.158, .170, .240+dz, .070), (sg*.155, .085, .265+dz, .058)], K, .04),
                 B.muscle(f"thigh{sg}", (sg*.115, .540, -.330), (sg*.185, .220, -.250-dz*.6), .19, .34, K, .07, long=1.18), spl(f"shin{sg}", [(sg*.182, .240, -.270-dz*.6, .092), (sg*.180, .140, -.385-dz, .064), (sg*.178, .070, -.390-dz, .054)], K, .04)]
        a, b = B.paw_(f"fore{sg}", (sg*.158, 0, .310+dz), dict(w=.140, l=.170, h=.066, toes=5, claw=.052, horn=HN, turn=5), K2); legs += a; claws += b
        a, b = B.paw_(f"hind{sg}", (sg*.182, 0, -.340-dz), dict(w=.140, l=.205, h=.062, toes=5, claw=.026, horn=HN, turn=8), K2); legs += a; claws += b
    at, ro, ln = (.012, .500, .400), (9, 18, -4), .500; h = B.Head(K)
    h.mass(ball("cranium", [0, .050, .25], [.600, .520, .640], K), ball("cheek", [.150, -.070, .31], [.340, .370, .440], K, blend=.08, **m_), ball("brow", [.105, .100, .43], [.18, .13, .24], K, blend=.06, **m_),
           spl("snout", [(0, -.010, .42, .190), (0, -.048, .62, .132), (0, -.068, .780, .092)], K, .06), ball("lip", [.044, -.106, .745], [.120, .115, .200], K, blend=.03, **m_), spl("jaw", [(0, -.160, .34, .115), (0, -.180, .54, .076), (0, -.175, .680, .050)], K, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.150, .050, .50), 48, 8, .058, .054, .050, 2, "#3a2219", K, "#7c655c", (.80, .85), .012, face=.18)
    ear = grp("ear", [ball("shell", [0, .060, 0], [.200, .210, .100], K), ball("bowl", [0, .066, .055], [.134, .146, .096], IN, mode="sub", blend=.012)], at=[.225, .195, .150], rotate=[-10, 40, -42], blend=.02, **m_)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.126, .098, .090], SK), ball("nostril", [.036, -.004, .032], [.032, .026, .036], "#33211f", mode="sub", **m_), box("cleft", [0, -.028, .04], [.008, .06, .03], "#33211f", mode="sub")], at=[0, -.050, .868])]
    deep = [line("smile", hF, side(), [(.815, -.145), (.74, -.170), (.65, -.172), (.57, -.145)], .0105, "#211c1c", .016, 9, **m_), B.groove("philtrum", hF, front, [(0, -.095), (0, -.125), (0, -.160)], [.009]*3, "#211c1c", .014)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat)
    # white: a blaze down the face, a cap on the nape that parts into two stripes, which join again on the tail
    blaze = flat([spl("run", [(0, .06, .700, .022), (0, .16, .580, .036), (0, .30, .420, .050), (0, .37, .270, .058)], W)], at, ro, ln)
    whole = [*core, *neck, *sk]; wh = [patches("cap", whole, [*flat([spl("cap", [(0, .360, .230, .110), (0, .340, .080, .240), (0, .300, -.100, .290)], W)], at, ro, ln), *blaze], W, .010, blend=.02)]
    st = [patches("stripes", [*core, *neck], [spl(f"s{sg}", [(sg*.050, .680, .400, .090), (sg*.110, .680, .270, .085), (sg*.190, .700, .080, .090), (sg*.228, .720, -.140, .100), (sg*.195, .710, -.340, .100), (sg*.095, .670, -.530, .100)], W) for sg in (1, -1)], W, .013, blend=.02)]
    # tail: straight up, wide, falling over backwards at the top
    tp = [(0, .560, -.440, .135), (0, .740, -.620, .150), (.005, 1.020, -.700, .195), (.012, 1.320, -.680, .245), (.020, 1.590, -.710, .260), (.026, 1.740, -.910, .225), (.030, 1.640, -1.140, .160), (.030, 1.440, -1.210, .075)]
    tail = [spl("tail", tp, K, .06)]; TF = B.Hide(tail); tv = along(tp); hk, hw = [], []; g = np.random.default_rng(7)
    for j, t in enumerate(np.linspace(.040, .86, 7)):
        rr = float(np.interp(t, (0, .25, .7, .95), (.082, .104, .122, .096))); m = 7
        for i in range(m):
            a = 360/m*(i+(j % 2)*.5)+g.uniform(-7, 7); l = .185*(1, .88, 1.12)[(i+j) % 3]; w = g.uniform(4, 11)*(1 if (i+j) % 2 else -1)
            q = abs((a-270+180) % 360-180); white = q < 50 or (j < 2 and q < 100) or abs((a-90+180) % 360-180) < 24
            (hw if white else hk).append(strand(f"tail{j}_{i}", TF, tv, [(t, a), (t+l*.34, a+w), (t+l*.68, a+w*.5), (min(.985, t+l), a-w*.7)], rr*g.uniform(.90, 1.12), (W, W2)[(i+j) % 2] if white else (K, K2)[(i+j) % 2], .62, .40, .22))
    e = V(tp[-1][:3]); hk += [spl(f"end{i}", [(*(e+V(x*.5, .12, .02)), .055), (*(e+V(x, -.01, z*.6)), .062), (*(e+V(x*1.2, -.12, z)), .042), (*(e+V(x*1.4, -.22-.03*(i % 2), z*1.3+.03)), .011)], (K, K2)[i % 2], .02) for i, (x, z) in enumerate(((.060, .02), (-.060, .02), (.02, -.06)))]; hw.append(spl("end_w", [(*(e+V(0, .12, .05)), .050), (*(e+V(0, -.01, .055)), .058), (*(e+V(0, -.13, .06)), .036), (*(e+V(0, -.24, .08)), .011)], W, .02))
    fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = inside(at, ro, ln, side(sg))
        tf += soft(f"flank{sg}", F, v, [(.130+j, .440, -.100, -.120), (-.040-j, .420, -.100, -.130), (-.200+j, .470, -.110, -.120), (-.420+j, .420, -.070, -.150), (-.400-j, .290, -.060, -.120)], .044, K, .22, .7)
        tf += soft(f"ruff{sg}", F, u, [(.20, -.08, -.24, -.18), (.24, -.22, -.24, -.20)], .038, K, .16, .7)
        tf += soft(f"elbow{sg}", F, v, [(.180+j, .300, -.080, -.090)], .032, K, .30, .7)
    tf += soft("chest", F, front, [(-.060, .400, -.01, -.120), (.060, .380, .01, -.120)], .040, K, .16, .7)
    Ls = [("Meat", inflate(core, -.035, MEAT), .6), ("Fur_black", [grp("coat", [*coat, *tf, H("Head", [*ec, ear], blend=.006), H("Lines", solid(deep), mode="sub")]), grp("tail", [*tail, *hk])], .85), ("Fur_white", [grp("white", [*wh, *st]), grp("tail_white", hw)], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("skunk", "c02", "Striped skunk standing, the pointed head low and turned a little, the huge tail raised over its back. Drawn in units of 32 cm inside a shrunk group. Mass: a pear of a body, highest at the rump, on short sturdy legs; a small wedge of a head; a tail as tall as the body is long, a widening tube that falls over backwards at the top, laid with staggered rows of broad pointed locks. Cut: ear bowls, lids, mouth, nostrils. Added: white blaze on the face, a white cap on the nape that parts into two stripes with pointed borders and joins again in the white locks of the tail; long digging claws in front. Mirror: face; the legs stride.",
        "skunk", ["polecat"], ["forest"], Ls, {"Meat": "meat", "Fur_black": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, .32, ("Fur_black", "Horn_claws"))
    head_spot(AN+"skunk", "c02", V(at)+rot(ro)@(V(0, .175, .27)*ln), .58*ln, .32, facing(ro))


# ================================================================ raccoon (1 unit = 40 cm)
def raccoon():
    C, C2, K, K2, W, T_, SK, SK2, HN, N = "#aa9c8b", "#8f8272", "#4b4442", "#5d5450", "#f1ebdf", "#cdb795", "#544a47", "#463d3b", "#b9ab98", "#262120"
    core = [spl("trunk", [(0, .300, -.330, .270), (0, .470, -.290, .325), (0, .700, -.110, .290), (0, .850, .070, .220)], C), ball("belly", [0, .340, -.040], [.54, .52, .52], C, blend=.08), spl("hump", [(0, .600, -.470, .130), (0, .820, -.300, .140), (0, .950, -.080, .130)], C, .10)]
    neck = [spl("neck", [(0, .820, .060, .215), (.005, .890, .170, .200), (.01, .920, .240, .180)], C, .08)]
    legs, skin, claws = [], [], []
    for sg, dz in ((1, .03), (-1, -.03)):
        legs += [B.muscle(f"haunch{sg}", (sg*.170, .480, -.330), (sg*.300, .170, .060+dz), .28, .52, C, .08, long=1.18), spl(f"shin{sg}", [(sg*.300, .160, .030+dz, .100), (sg*.300, .100, -.070+dz, .072)], C, .05)]
        o = V(sg*.310, 0, -.080+dz); a = sg*20; d = rot([0, a, 0])@V(0, 0, 1)
        skin += [spl(f"sole{sg}", [(*(o+V(0, .062, -.03)), .056), (*(o+d*.13+V(0, .055, 0)), .052), (*(o+d*.24+V(0, .052, 0)), .056)], SK), digits(f"foot{sg}", o+d*.27, a, [(-28, .74, -.056), (-12, .96, -.030), (2, 1.04, 0), (16, .96, .030), (32, .74, .056)], .026, .180, ((0, .050, 0), (.170, .076, .160)), SK, HN, .26)]
    # the left arm stands on the ground, the right hand is raised
    legs += [B.muscle("shoulderL", (.150, .830, .070), (.215, .430, .160), .19, .27, C, .06, long=1.15), spl("foreL", [(.212, .460, .165, .108), (.200, .300, .260, .086), (.182, .150, .350, .062)], C, .05)]
    skin += [spl("wristL", [(.182, .160, .347, .050), (.180, .080, .390, .046)], SK), digits("handL", (.180, 0, .420), 2, [(-40, .74, -.052), (-17, .98, -.028), (2, 1.06, 0), (21, .98, .028), (44, .74, .052)], .0215, .165, ((0, .044, 0), (.138, .068, .125)), SK, HN, .24)]
    E_, W_ = V(-.325, .540, .140), V(-.330, .680, .370)
    legs += [B.muscle("shoulderR", (-.150, .830, .080), E_, .19, .27, C, .06, long=1.18), spl("foreR", [(*E_, .108), (-.340, .585, .270, .088), (*W_, .060)], C, .05)]
    dn = unit(V(.05, .78, .62)); skin += [spl("wristR", [(*(W_-dn*.03), .050), (*(W_+dn*.05), .043)], SK), grasp("handR", W_+dn*.085, (-.10, .60, -.78), dn, [(-.050, .74, -.46), (-.026, .98, -.18), (0, 1.05, .02), (.026, .98, .22), (.050, .74, .48)], .0205, .145, (.125, .062, .125), SK, HN, -.10, .24)]
    at, ro, ln = (.012, .930, .150), (8, 15, -4), .560; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .25], [.720, .580, .620], C), ball("cheek", [.230, -.110, .270], [.420, .400, .440], C, blend=.08, **m_), ball("brow", [.120, .125, .420], [.24, .15, .24], C, blend=.06, **m_),
           spl("snout", [(0, -.030, .42, .190), (0, -.090, .60, .128), (0, -.112, .770, .092)], C, .06), ball("lip", [.048, -.150, .725], [.135, .130, .220], C, blend=.03, **m_), spl("jaw", [(0, -.190, .32, .130), (0, -.220, .52, .084), (0, -.215, .660, .056)], C, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.145, .045, .50), 36, 6, .064, .058, .052, 5, "#3a2219", K, "#8c7a70", (.80, .88), .016, face=.28)
    # face: pale brow, cheek ends and muzzle first, the black mask a step higher, a dark line from the nose to the forehead
    pale = [patches("brow", mass, [spl("band", [(.050, .200, .560, .062), (.170, .185, .470, .066), (.310, .100, .340, .070), (.420, -.030, .230, .085), (.430, -.200, .200, .085)], W, **m_)], W, .010, blend=.02), patches("muzzle", mass, [ball("lip", [.070, -.150, .720], [.180, .190, .300], W, **m_), ball("tip", [0, -.130, .800], [.20, .20, .16], W), ball("chin", [0, -.290, .560], [.26, .20, .42], W)], W, .010, blend=.03)]
    mask = [patches("mask", mass, [spl("band", [(.080, .025, .590, .080), (.160, .035, .510, .104), (.255, -.055, .420, .112), (.320, -.165, .350, .080), (.340, -.225, .310, .035)], K, **m_)], K, .017, blend=.02), patches("line", mass, [spl("run", [(0, .010, .720, .040), (0, .100, .580, .056), (0, .240, .470, .066), (0, .345, .330, .070), (0, .370, .200, .030)], K2)], K2, .014)]
    ear = lambda c, ci, w_: grp("ear", [spl("shell", [(0, -.05, 0, .115), (0, .080, 0, .128), (0, .190, -.008, .092), (0, .265, -.012, .046)], c), spl("cup", [(0, .02, .124, .078), (0, .095, .118, .102), (0, .190, .090, .068), (0, .250, .056, .030)], ci, .010, mode="sub"), box("back", [0, .2, -.225], [1, 1.4, .32], c, mode="sub", blend=.03)], at=[.245, .245, .170], rotate=[-8, 26, -28], blend=.03, **m_)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.130, .098, .090], N), ball("bridge", [0, .026, -.034], [.095, .060, .09], N, blend=.02), ball("nostril", [.038, -.002, .032], [.034, .028, .038], "#090706", mode="sub", **m_), box("cleft", [0, -.028, .04], [.008, .06, .03], "#090706", mode="sub")], at=[0, -.075, .860])]
    PF = B.Hide(bigger(mass, .010)); deep = [line("smile", PF, side(), [(.805, -.185), (.73, -.212), (.64, -.212), (.56, -.185)], .0105, N, .015, 9, **m_), B.groove("philtrum", PF, front, [(0, -.125), (0, -.160), (0, -.200)], [.009]*3, N, .014)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .08
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = inside(at, ro, ln, side(sg))
        fd += [line(f"thigh{sg}", F, v, [(-.360+j, .640), (-.150+j, .620), (.020+j, .500), (.120+j, .330)], .026, C, .020, 9, blend=.040)]
        tf += soft(f"ruff{sg}", F, u, [(.16, .06, -.24, -.20), (.16, -.12, -.24, -.24), (.26, -.28, -.18, -.24)], .046, C, .16, .8)
        tf += soft(f"flank{sg}", F, v, [(-.360-j, .640, -.080, -.160), (-.470+j, .420, -.060, -.160), (-.400-j, .260, -.060, -.130)], .056, C, .20, .8)
    tf += soft("back", F, back, [(-.10, .900, -.01, -.170), (.09, .800, .01, -.170), (-.06, .660, .0, -.170), (.13, .560, .01, -.160), (-.15, .480, -.01, -.150)], .056, C, .18, .8)
    # tail: thick, laid round to the left; five dark rings and a dark end, each a step proud with a pointed rear edge
    tp = [(0, .230, -.560, .090), (.020, .185, -.740, .132), (.110, .165, -.940, .152), (.290, .158, -1.070, .152), (.490, .145, -1.040, .134), (.630, .125, -.920, .098), (.690, .112, -.820, .045)]
    tail = [spl("tail", tp, T_, .02)]; tv = along(tp, (0, 1, 0)); rings = []
    for j, t in enumerate((.10, .27, .44, .61, .78, .97)):
        p, y, _ = tv(t, 0); q = tv(min(1, t+.02), 0)[0]-tv(t-.02, 0)[0]; M = basis(unit(q), (0, 1, 0)); w = .30 if j == 5 else .082; c = R(p+unit(q)*(.10 if j == 5 else 0))
        e = V(c)-M[:, 1]*w/2; rr = float(np.interp(t, (0, .2, .45, .7, .9, 1), (.10, .135, .152, .142, .110, .08)))
        rings.append(patches(f"ring{j}", tail, [put(f"band{j}", M, c, [cyl("disc", [0, 0, 0], .21, w, K)]), *[ball(f"point{i}", R(V(e)+M@V(rr*math.sin(a), 0, rr*math.cos(a))), [.075, .11+.03*(i % 2), .075], K, rotate=euler(M)) for i, a in enumerate(np.radians(np.arange(0, 360, 45)))]], (K, K2)[j % 2], .011, blend=.004))
    Ls = [("Meat", inflate(core, -.045, MEAT), .6), ("Fur_grey", [grp("coat", [*coat, *tf, *fd, H("Head", [ear(C2, "#d8cfc0", 0)], blend=.012), H("Lines", solid(deep), mode="sub")]), grp("tail", tail)], .85), ("Fur_white", [H("Face", [grp("pale", [*pale, *deep])])], .85), ("Fur_black", [H("Mask", [*mask, *ec]), grp("rings", rings)], .85), ("Skin_black", [grp("limbs", skin), H("Nose", nose)], .45), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    out("raccoon", "c02", "Raccoon sitting with a humped back, one hand on the ground, the other raised with its fingers spread, the head turned a little. Drawn in units of 40 cm inside a shrunk group. Mass: a pear of a body on folded haunches, a broad head with a narrow pointed muzzle, a thick tail laid round to one side. Cut: ear bowls, lids, mouth, nostrils, soft line of the thigh. Added: black mask that slants down over the cheeks between a pale brow and a pale muzzle, each a step proud of the other; five dark rings and a dark end round the tail with pointed edges; bare black hands and long feet with five fingers and claws; tufts on ruff, back and flanks. Mirror: face; arms and tail are not symmetric.",
        "raccoon", ["racoon", "trash panda"], ["forest"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white": FUR(), "Fur_black": FUR(), "Skin_black": "skin", "Obsidian_eyes": "obsidian"}, .4, ("Fur_grey", "Fur_black", "Skin_black"))
    head_spot(AN+"raccoon", "c02", V(at)+rot(ro)@(V(0, .200, .28)*ln), .82*ln, .4, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("mouse", "hamster", "guinea_pig", "hedgehog", "otter", "weasel", "skunk", "raccoon")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
