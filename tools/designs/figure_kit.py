"""Light standing figurines: well-proportioned people from a few measures, 150 to 400 points dressed.
Examples of every part: tools/designs/ev2_b10.py (ten dressed figures and a stone queen).

Metres, y up, the figure faces +z, so its LEFT side is +x (m = +1) and its right side -x (m = -1). Feet stand on y = 0; `save(base=...)`
lifts everything onto a round base by itself. A naked body is never built under clothes: trousers, shirt and sleeves ARE the body.

    from figure_kit import Fig
    f = Fig(H=1.75, kind="man", age="adult", build=1.0)         # kind man|woman, age young|adult|old, build <1 slim, >1 broad; heads = how many heads tall
    f.turn = (0, 12, 0)                                           # head turn: x nods, y looks to +x, z tilts
    f.head(skin=SKIN, eye="#3a2a1e", smile=1, grin=False)         # face, ears, neck -> layer "Ceramic"
    f.hair("side", "#3a2418"); f.beard("full", "#3a2418"); f.mustache("#3a2418")
    f.legs(TROUSERS, feet={"L": (.14, .03, 12), "R": (-.14, 0, -12)})     # (x, z, toe-out yaw)
    f.shoes(BROWN)            # or f.boots(BLACK, top=.22)
    f.shirt(BLUE, hem=.50)    # torso; then the arms, each posed by elbow and wrist:
    f.arm("L", BLUE, elbow=(.34, 1.05, -.02), wrist=(.30, .92, .14)); f.hand("L", SKIN, pose="rest")
    f.arm("R", BLUE, elbow=(-.36, 1.12, .02), wrist=(-.42, 1.38, .12)); f.hand("R", SKIN, pose="open", point=(0, 1, .2), palm=(0, 0, 1))
    f.belt(DARK, buckle=GOLD)
    f.save("everyday/props/people/man_figure", "c01", "about ...", ["man figure"], depicts="man", base=dict(r=.45, h=.07))

Poses: hand(pose="rest"|"open"|"wave"|"flat"|"fist") at the wrist of its arm. To hold a thing: wr = f.wrist_for("R", at, axis, r, knuckle, size),
f.arm("R", ..., wrist=wr), f.grip("R", skin, at, axis, r=r, knuckle=knuckle, size=size) = a fist round a handle through `at` along `axis`
(axis points to the thumb side, knuckle = the way the back of the fist points).
f.pt(x, y, z) takes heights and widths as parts of H. f.J has the joints: neck, shoulderL/R, hipL/R, waist_y, hip_y, chest_y.
Clothes: shirt, jacket (open front, lapels; a coat is hem=.30), skirt (a dress is shirt + skirt(hem=0)), apron, cape, collar, belt, boots,
buttons, strap; gloves are a hand in the glove colour. Hats: crown, tiara, tophat, cap, hardhat, cone_hat, brim_hat, hood, tricorn, helmet
(use hair("under_hat", c) below a hat).
Everything returns nothing and appends to f.L[layer]; add own shapes with f.add(layer, shape) (body coordinates, ground 0).
A "prism" is a triangle in its XY plane (apex +y) extruded along z: size [width, height, thickness].
Head units (f.hg(name, shapes)): chin y 0, crown y 1, eyes y .47, ears x +-.40; f.zf(x, y) = z of the face surface there."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import spl, basis, put, unit, V, SDF, save, T
from he01 import euler, rot, R

SKIN, SKIN_D = "#eab48c", "#d8976f"
WHITE, DARK, LIP = "#f6f1e8", "#33221a", "#b8605a"


def cap(n, a, b, r, c, **k):
    """A capsule from a to b."""
    return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(float(r), 5), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 1), **k}
def rod(n, a, b, r, c, **k): return cap(n, a, b, r, c, round=k.pop("round", .15), **k)
def ell(n, at, size, c, **k): return ball(n, R(at), R(size), c, **k)
def oval(n, at, a, b, h, c, **k):
    """An elliptic disc / drum: half axes a (x) and b (z), h high."""
    return S("cylinder", n, R(at), R([2*a, h, 2*b]), c, **k)
def limb(n, pts, radii, c, **k):
    """One bending limb through three points (shoulder-elbow-wrist, hip-knee-ankle)."""
    return spl(n, [[*R(p), round(float(r), 5)] for p, r in zip(pts, radii)], c, k.pop("blend", 0), curvature=k.pop("curvature", .45), **k)


class Fig:
    def __init__(s, H=1.75, kind="man", age="adult", build=1.0, heads=None, x=0.0, z=0.0):
        f = s.f = kind == "woman"; s.kind, s.age, s.b, s.H = kind, age, build, H
        s.heads = heads or {"young": 4.6, "adult": 4.8, "old": 4.8}[age]; s.h = H/s.heads*(.98 if f else 1)
        s.chin = H-s.h*.99; s.L = {}; s.turn = (0, 0, 0)
        n = s.chin-H*.012                                                         # top of the shoulders' slope
        sh = (.103 if f else .122)*H*(.55+.45*build)*(.92 if age == "young" else 1)
        hw = (.055 if f else .052)*H*(.6+.4*build)
        sy = n-.040*H; wy = H*(.555 if f else .540); hy = wy-(.090 if f else .082)*H
        if age == "young": wy, hy = H*.515, H*.430
        stoop = .012*H if age == "old" else 0
        s.J = {"neck": V(x, n, z+stoop), "shoulderL": V(x+sh, sy, z+stoop), "shoulderR": V(x-sh, sy, z+stoop), "hipL": V(x+hw, hy, z), "hipR": V(x-hw, hy, z),
               "waist_y": wy, "hip_y": hy, "chest_y": (sy+wy)/2+.015*H, "sh_y": sy}
        s.x, s.z, s.stoop = x, z, stoop
        k = H*(.45+.55*build)
        s.dim = dict(chest=((.092 if f else .108)*k, (.062 if f else .070)*k), waist=((.070 if f else .088)*k, (.052 if f else .062)*k),
                     hips=((.098 if f else .090)*k, (.070 if f else .064)*k))
        s.arm_r = [(.032 if f else .037)*H*(.6+.4*build), .030*H*(.6+.4*build), .024*H*(.7+.3*build)]
        s.leg_r = [.056*H*(.55+.45*build), .043*H*(.65+.35*build), .036*H]
        s.wr, s.feet_ = {}, {}
        s.hd = V(x, s.chin, z+stoop*1.6)                                          # the head's origin: under the chin, on the neck axis
        s._face()

    def pt(s, x, y, z): return V(s.x+x*s.H, y*s.H, s.z+z*s.H)
    def add(s, layer, *shapes): s.L.setdefault(layer, []).extend(shapes)

    # ------------------------------------------------------------ head
    def _face(s):
        f, y = s.f, s.age == "young"
        s.masses = [("skull", (0, .590, -.035), (.800 if not y else .84, .820, .860)), ("face", (0, .400, .060), (.680 if f or y else .710, .700, .660)),
                    ("jaw", (0, .235, .095), ((.470 if f or y else .540), .400, .520))]
        F = SDF([ell(n, a, b, "#000", blend=0 if i == 0 else .09) for i, (n, a, b) in enumerate(s.masses)])
        s.zf = lambda x, yy: float(F.hits([[x, yy, 1.5]], [[0, 0, -1]])[0][0, 2])

    def hg(s, n, kids, **k):
        """Shapes in head units, on the (turned) head."""
        M = rot(s.turn); piv = s.hd+V(0, .2*s.h, 0); at = piv+M@V(0, -.2*s.h, 0)
        return grp(n, kids, at=R(at), rotate=euler(M), size=round(float(s.h), 5), **k)

    def head_point(s, p):
        M = rot(s.turn); return s.hd+V(0, .2*s.h, 0)+M@((V(p)-V(0, .2, 0))*s.h)

    def head(s, skin=SKIN, eye="#46301f", smile=1.0, grin=False, shade=SKIN_D, lip=LIP, brow="#4a3222", nose=1.0, neck=True, ears=True, layer="Ceramic", eyes=True):
        zf = s.zf; s.skin = skin
        m = [ell(n, a, b, skin, blend=0 if i == 0 else .09) for i, (n, a, b) in enumerate(s.masses)]
        m.append(ell("nose", (0, .345, zf(0, .345)+.012*nose), (.120*nose, .125*nose, .135*nose), skin, blend=.035))
        s.add(layer, s.hg("Head", m))
        face = []
        if eyes:
            ex, ey = .160, .462; ez = zf(ex, ey)
            face += [ell("eye_white", (ex, ey, ez-.010), (.145, .120, .070), WHITE, rotate=[0, 14, 0], mirror="x"),
                     ell("iris", (ex-.006, ey-.004, ez+.020), (.082, .094, .040), eye, rotate=[0, 12, 0], mirror="x"),
                     ell("glint", (ex+.008, ey+.018, ez+.038), (.028, .030, .016), WHITE, mirror="x"),
                     cap("lid", (ex-.070, ey+.050, ez+.008), (ex+.004, ey+.070, ez+.022), .012, DARK, mirror="x"),
                     cap("lid_out", (ex+.004, ey+.070, ez+.022), (ex+.072, ey+.040, ez-.012), .012, DARK, mirror="x")]
        by = .612
        face += [cap("brow_in", (.070, by+.008, zf(.07, by)+.006), (.160, by+.022, zf(.16, by+.022)+.008), .020, brow, mirror="x"),
                 cap("brow_out", (.160, by+.022, zf(.16, by+.022)+.008), (.250, by-.008, zf(.25, by)+.004), .018, brow, mirror="x")]
        my = .212
        if grin:
            mz = zf(0, my)
            face += [grp("grin", [ell("open", (0, my+.005, mz-.008), (.220, .105, .060), "#6e2a28"), box("flat_top", [0, my+.085, mz], [.4, .1, .3], "#6e2a28", mode="sub")]),
                     ell("teeth", (0, my+.022, mz+.012), (.165, .032, .026), WHITE),
                     cap("cheek_fold", (.108, my+.030, zf(.108, my+.03)+.002), (.140, my+.068, zf(.14, my+.068)-.002), .012, lip, mirror="x")]
        else:
            a, b, c = (0, my-.004*smile), (.066, my+.004*smile), (.112, my+.036*smile)
            P = lambda q: (q[0], q[1], zf(*q)+.000)
            face += [cap("mouth", P(a), P(b), .021, lip, mirror="x"), cap("mouth_corner", P(b), P(c), .017, lip, mirror="x")]
        if s.age == "old":
            face += [cap("fold", (.085, .330, zf(.085, .33)-.006), (.150, .225, zf(.15, .225)-.006), .011, shade, mirror="x"),
                     cap("forehead", (.0, .690, zf(0, .69)-.006), (.17, .700, zf(.17, .7)-.008), .009, shade, mirror="x")]
        s.add(layer, s.hg("Face", face))
        if ears:
            s.add(layer, s.hg("Ears", [ell("ear", (.385, .415, -.035), (.110, .230, .150), skin, rotate=[0, -18, -6], mirror="x"),
                                        ell("ear_in", (.433, .420, -.018), (.050, .130, .075), shade, rotate=[0, -18, -6], mirror="x")]))
        if neck:
            r = (.150 if s.f else .180 if s.age != "young" else .150)*s.h*(.6+.4*s.b)
            s.add(layer, cap("neck", s.J["neck"]+V(0, -.035*s.H, -.004*s.H), s.head_point((0, .25, -.06)), r, skin, round=.3))

    def hair(s, style, c, dark=None, layer="Ceramic_hair"):
        """short | side | curly | bob | long | bun | fringe (bald crown, hair at the sides) | under_hat (nothing that pokes through a hat) | tuft"""
        W = (lambda *a, **k: ell(*a, c, **k))
        def shell(low=.24, line=.780, back_z=-.02):
            return [W("cap", (0, .612, -.060), (.870, .860, .900)), W("nape", (0, .430, -.180), (.760, .560, .560), blend=.08),
                    ell("face_window", (0, line-.45, .50), (.700, .900, .760), c, mode="sub", blend=.02),
                    box("under", [0, low-.5, 0], [2, 1, 2], c, mode="sub", blend=.12)]
        def under(): return shell(.28, .80)+[ell("sideburn", (.350, .485, .040), (.075, .230, .120), c, mirror="x", blend=.03)]
        def locks(rows): return [ell(f"lock{i}", a, b, c, rotate=list(r), blend=.025) for i, (a, b, r) in enumerate(rows)]
        if style == "under_hat":
            kids = under()
        elif style == "short":
            kids = shell(.30)+locks([((-.10, .910, .230), (.46, .200, .340), (20, -10, 10)), ((.16, .920, .200), (.40, .180, .320), (20, 15, -14)), ((0, 1.000, -.02), (.50, .140, .500), (6, 0, 0))])
            kids += [ell("sideburn", (.350, .490, .040), (.075, .220, .120), c, mirror="x", blend=.03)]
        elif style == "side":
            kids = shell(.28)+locks([((.10, .900, .250), (.58, .230, .340), (18, 12, -18)), ((-.24, .880, .220), (.30, .220, .320), (16, -20, 24)), ((.02, .990, -.02), (.62, .170, .600), (5, 0, -5))])
            kids += [ell("sideburn", (.350, .485, .040), (.075, .230, .120), c, mirror="x", blend=.03)]
        elif style == "curly":
            kids = shell(.24, .80)
            for i, (a, e) in enumerate([(0, 62), (48, 55), (-48, 55), (92, 30), (-92, 30), (128, 35), (-128, 35), (180, 40), (95, -8), (-95, -8), (140, -2), (-140, -2), (180, 0), (0, 92), (25, 66), (-25, 66)]):
                ra, re = math.radians(a), math.radians(e); p = (math.sin(ra)*math.cos(re)*.43, .600+math.sin(re)*.42, -.060+math.cos(ra)*math.cos(re)*.44)
                kids.append(W(f"curl{i}", p, (.25, .25, .25), blend=.012))
        elif style in ("bob", "long"):
            low = .08 if style == "bob" else -.08
            kids = [W("cap", (0, .618, -.055), (.900, .870, .920)), W("sides", (.335, .330, -.070), (.270, .640, .460), blend=.07, mirror="x", rotate=[0, 0, 8]),
                    W("back", (0, .340, -.220), (.780, .700, .500), blend=.09),
                    ell("face_window", (0, .300, .500), (.680, .920, .760), c, mode="sub", blend=.02),
                    box("under", [0, low-.5, 0], [2, 1, 2], c, mode="sub", blend=.03)]
            kids += locks([((.12, .870, .275), (.52, .200, .300), (18, 14, -24)), ((-.20, .865, .255), (.34, .200, .300), (16, -16, 28))])
            if style == "long":
                kids += [limb("tail", [(0, .45, -.33), (0, .02, -.40), (0, -.42, -.36)], [.30, .27, .10], c, blend=.08),
                         limb("strand", [(.34, .34, .0), (.40, -.02, .02), (.36, -.34, .10)], [.11, .10, .045], c, blend=.04, mirror="x")]
        elif style == "bun":
            kids = shell(.30, .80)+[W("bun", (0, .960, -.340), (.420, .380, .400), blend=.01), ell("tie", (0, .875, -.300), (.34, .07, .30), dark or c, rotate=[-32, 0, 0])]
            kids += locks([((.14, .900, .230), (.46, .160, .320), (20, 16, -20)), ((-.20, .890, .210), (.32, .160, .300), (18, -18, 24))])
        elif style == "fringe":
            kids = [W("band", (0, .470, -.075), (.860, .520, .850)), box("top_cut", [0, 1.18, 0], [2, 1, 2], c, mode="sub", blend=.05),
                    ell("face_window", (0, .360, .440), (.830, .900, .760), c, mode="sub", blend=.03), box("under", [0, -.22, 0], [2, 1, 2], c, mode="sub", blend=.03),
                    W("tuft", (.355, .620, -.060), (.200, .230, .380), blend=.04, mirror="x", rotate=[0, 0, 12])]
        else:  # tuft
            kids = shell(.34, .82)+locks([((0, 1.000, .120), (.20, .260, .240), (30, 0, 8))])
        s.add(layer, s.hg("Hair", kids))

    def mustache(s, c, curl=1.0, layer="Ceramic_hair"):
        z = s.zf(0, .262)
        s.add(layer, s.hg("Mustache", [ell("half", (.082, .262, z+.004), (.180, .082, .080), c, rotate=[0, 16, -14], mirror="x"),
                                        cap("tip", (.150, .244, z-.022), (.215, .244+.045*curl, s.zf(.215, .28)+.004), .022, c, mirror="x")]))

    def beard(s, style, c, layer="Ceramic_hair"):
        """full | goatee | long"""
        zf = s.zf
        if style == "goatee":
            kids = [ell("chin_tuft", (0, .070, zf(0, .1)-.005), (.200, .170, .120), c)]
        else:
            kids = [ell("chin_mass", (0, .100, .150), (.600, .360, .500), c), ell("jaw_mass", (.250, .230, .055), (.220, .380, .360), c, blend=.08, mirror="x", rotate=[0, 0, 14]),
                    ell("mouth_window", (0, .235, .470), (.330, .170, .340), c, mode="sub", blend=.03), box("top", [0, .80, .2], [1.2, 1.0, 1.0], c, mode="sub", blend=.03),
                    cap("sideburn", (.352, .22, .03), (.362, .46, .03), .045, c, mirror="x")]
            for i, (x, y, z) in enumerate([(0, .000, .290), (.150, .035, .260), (.270, .140, .180)]):
                kids.append(ell(f"clump{i}", (x, y, z), (.210, .200 if style == "full" else .300, .180), c, blend=.04, **({"mirror": "x"} if x else {})))
            if style == "long": kids.append(limb("flow", [(0, .06, .24), (0, -.24, .30), (0, -.52, .26)], [.22, .15, .04], c, blend=.06))
        s.add(layer, s.hg("Beard", kids))

    # ------------------------------------------------------------ legs and feet
    def legs(s, c, feet=None, layer="Ceramic_trousers", wide=1.0, seat=True, knees=None, cuffs=True):
        """Trousers (or bare legs / hose with wide < 1). feet: {"L": (x, z, yaw), "R": ...}; knees: {"L": point}."""
        H = s.H; feet = feet or {}
        for q, m in (("L", 1), ("R", -1)):
            x, z, yaw = feet.get(q, (m*.078*H, 0, m*10)); x += s.x; z += s.z; s.feet_[q] = (x, z, yaw)
            hip = s.J["hip"+q]; ank = V(x, .070*H, z); kn = V((knees or {}).get(q, (hip+ank)/2+V(m*.004*H, 0, .006*H))); s.J["knee"+q], s.J["ankle"+q] = kn, ank
            r = [v*wide for v in s.leg_r]; s.add(layer, limb("leg"+q, [hip, kn, ank], r, c))
            if cuffs and wide >= .95: s.add(layer, rod("hem"+q, ank+V(0, -.010*H, 0), ank+V(0, .022*H, 0), r[2]*1.14, c, round=.3))
        if seat:
            a, b = s.dim["hips"]
            s.add(layer, ell("seat", (s.x, s.J["hip_y"]+.012*H, s.z), (2*a*.99, .150*H, 2*b*.99), c),
                  cap("crease", (s.x, s.J["hip_y"]-.05*H, s.z+b*.98), (s.x, s.J["hip_y"]+.03*H, s.z+b*.98), .006*H, c, mode="sub"))

    def shoes(s, c, sole="#2c2220", layer="Ceramic_shoes", size=1.0, tip=0.0):
        H = s.H*size; w, l = .037*s.H*size*(.9 if s.f else 1), .080*H
        for q, m in (("L", 1), ("R", -1)):
            x, z, yaw = s.feet_.get(q) or (s.x+m*.078*s.H, s.z, m*10)
            kids = [ell("upper", (0, .026*H, .030*H), (2*w, .060*H, 2*l*.92), c), ell("heel", (0, .042*H, -.012*H), (2*w*.92, .075*H, .085*H), c, blend=.02),
                    ell("toe", (0, .030*H, .066*H), (2*w*1.02, .052*H, .078*H), c, blend=.02),
                    box("floor", [0, -.5+.012*H, 0], [1, 1, 1], c, mode="sub")]
            if tip: kids.insert(3, limb("tip", [(0, .030*H, .085*H), (0, .040*H, .130*H), (0, .085*H*tip+.04*H, .140*H)], [.022*H, .014*H, .010*H], c, blend=.01))
            s.add(layer, grp("shoe"+q, kids, at=[x, 0, z], rotate=[0, yaw, 0]), grp("sole"+q, [oval("sole", (0, .009*H, .028*H), w*1.08, l*1.02, .018*H, sole, round=.2)], at=[x, 0, z], rotate=[0, yaw, 0]))

    def boots(s, c, top=.20, sole="#2c2220", cuff=None, layer="Ceramic_boots", size=1.0):
        """Shoes with a shaft up to `top` (part of H), following the leg."""
        s.shoes(c, sole, layer, size)
        H = s.H
        for q in "LR":
            ank, kn = s.J.get("ankle"+q), s.J.get("knee"+q)
            t = min(1.0, max(0, (top*H-ank[1])/(kn[1]-ank[1]))); end = ank+(kn-ank)*t; r = s.leg_r[2]*1.22
            r2 = r+(s.leg_r[1]*1.14-r)*t
            s.add(layer, limb("shaft"+q, [ank+V(0, -.02*H, 0), (ank+end)/2, end], [r, (r+r2)/2*1.02, r2], c))
            u = unit(end-ank)
            s.add(layer, rod("cuff"+q, end-u*.022*H, end+u*.008*H, r2*1.13, cuff or c, round=.3))

    # ------------------------------------------------------------ torso and arms
    def torso(s, c, g=0.0, low=None, waist_in=1.0):
        """The chest and waist mass, g thicker than the body, cut level at `low`."""
        H, J = s.H, s.J; x, z = s.x, s.z; (ca, cb), (wa, wb) = s.dim["chest"], s.dim["waist"]; low = J["waist_y"]-.03*H if low is None else low
        sL, sR = J["shoulderL"], J["shoulderR"]; sy = J["sh_y"]; cy = J["chest_y"]; st = s.stoop
        kids = [ell("chest", (x, cy, z+st*.6), (2*ca+2*g, sy-cy+.115*H+2*g, 2*cb+2*g), c),
                cap("shoulders", (sR[0]+.012*H, sy-.004*H, z+st), (sL[0]-.012*H, sy-.004*H, z+st), .040*H+g, c, blend=.05),
                ell("slope", (x, J["neck"][1]-.040*H, z+st-.004*H), (abs(sL[0]-sR[0])*.66, .075*H+2*g, cb*1.6+2*g), c, blend=.04),
                oval("middle", (x, (J["waist_y"]+cy)/2-.012*H, z+st*.3), wa*waist_in+g, wb*waist_in+g, cy-J["waist_y"]+.07*H, c, round=.45, blend=.05)]
        if s.f: kids.append(ell("bust", (x+ca*.40, cy+.008*H, z+st*.6+cb*.66), (ca*.72+g, ca*.66+g, cb*.70+g), c, blend=.045, mirror=None if x else "x"))
        if s.f and x: kids.append(ell("bust2", (x-ca*.40, cy+.008*H, z+st*.6+cb*.66), (ca*.72+g, ca*.66+g, cb*.70+g), c, blend=.045))
        kids.append(box("cut", [x, low+2, z], [4, 4, 4], c, mode="intersect"))
        return kids

    def shirt(s, c, hem=None, layer="Ceramic_shirt", g=0.0, neckline=True, hips=True):
        """Shirt, tunic or bodice; hem (part of H) lets it hang over the hips as a short flare."""
        H, J = s.H, s.J; kids = s.torso(c, g)
        if hem is not None:
            a, b = s.dim["hips"]; y1, y0 = J["waist_y"]+.02*H, hem*H
            kids.append(grp("skirtlet", [lathe("flare", [s.x, (y0+y1)/2, s.z], R_([[a*1.10+g, y0-(y0+y1)/2], [a*1.02+g, 0], [s.dim["waist"][0]+g, (y1-y0)/2]]), c), box("cut", [s.x, (y0+y1)/2, s.z+b*1.12+g+1], [2, 2, 2], c, mode="sub"),
                                         box("cut2", [s.x, (y0+y1)/2, s.z-b*1.12-g-1], [2, 2, 2], c, mode="sub")]))
        if neckline:
            kids.append(ell("neck_hole", (s.x, J["neck"][1]+.004*H, s.z+s.stoop+.012*H), (.075*H, .045*H, .085*H), c, mode="sub", blend=.008))
        s.add(layer, grp("torso", kids))

    def arm(s, q, c, elbow, wrist, layer="Ceramic_shirt", wide=1.0, cuff=None, puff=None, shoulder=None):
        """A sleeve from the shoulder through `elbow` to `wrist` (metres). wide < .8 = a bare arm; puff = colour of a puffed shoulder."""
        H = s.H; a = V(s.J["shoulder"+q]+V((-1 if q == "L" else 1)*.004*H, -.010*H, 0) if shoulder is None else shoulder); e, w = V(elbow), V(wrist); r = [v*wide for v in s.arm_r]
        s.J["elbow"+q], s.J["wrist"+q] = e, w; s.wr[q] = (w, unit(w-e))
        s.add(layer, limb("sleeve"+q, [a, e, w], r, c))
        u = unit(w-e)
        if wide >= .9 and cuff is not False: s.add(layer, rod("cuff"+q, w-u*.030*H, w+u*.002*H, r[2]*1.22, cuff or c, round=.25))
        if puff: s.add(layer, ell("puff"+q, a+unit(e-a)*.035*H, (r[0]*2.7, r[0]*2.4, r[0]*2.6), puff))

    def hand(s, q, c, pose="rest", point=None, palm=None, layer="Ceramic", size=1.0):
        """A hand at the wrist of arm q. point = direction of the fingers (default: on along the forearm), palm = where the palm faces (default: inward).
        rest: relaxed, fingers slightly curled; open / wave: spread fingers; flat: together; fist."""
        m = 1 if q == "L" else -1; w, fa = s.wr[q]; y = unit(point) if point is not None else fa
        z = V(palm) if palm is not None else V(-m, 0, -.45); z = z-y*(z@y); z = unit(z); x = np.cross(y, z)
        th = 1.0 if x@V(0, 0, 1) >= 0 else -1.0                                   # which side of local x is the thumb: forwards when hanging
        if palm is not None: th = float(m)                                          # a turned palm: the thumb follows the hand's own side
        Lh = s.H*.108*size*(.9 if s.f else 1)*(1.06 if s.age == "young" else 1)
        M = np.column_stack([x, y, z])
        P = lambda a, b, d=0: R([a*th, b, d])
        kids = [box("palm", [0, .300, 0], [.54, .52, .30], c, round=.75), cap("wrist", (0, -.08, 0), (0, .18, 0), .185, c)]
        if pose == "fist":
            kids += [box("fingers", [0, .555, .060], [.56, .34, .44], c, round=.6),
                     box("gap", [0, .66, .16], [.035, .34, .40], c, mode="sub", repeat=lin(3, 1, 1, .135, 0, 0)),
                     cap("thumb", P(.25, .24, .10), P(.04, .49, .29), .105, c, blend=.03)]
        else:
            sp = {"open": .17, "wave": .17, "rest": .02, "flat": .0}[pose]; curl = {"open": .02, "wave": .03, "rest": .22, "flat": .0}[pose]
            for i, (fx, ln) in enumerate([(.190, .32), (.064, .37), (-.064, .35), (-.185, .28)]):
                d = V(fx*sp*5.0, 1, 0); d = d/np.linalg.norm(d); a = V(fx, .50, 0); e = a+d*ln+V(0, -curl*ln*.4, curl*ln*1.6)
                kids.append(cap(f"finger{i}", P(*a), P(*e), .078 if pose != "open" else .074, c, blend=.012))
            t = .28 if pose in ("open", "wave") else .10
            kids.append(cap("thumb", P(.21, .17, .04), P(.33+t, .50-t*.25, .12 if pose == "rest" else .03), .095, c, blend=.04))
        s.add(layer, grp("hand"+q, kids, at=R(w), rotate=euler(M), size=round(float(Lh), 5)))

    def grip(s, q, c, at, axis=(0, 1, 0), r=.022, knuckle=None, layer="Ceramic", size=1.0, arm=None):
        """A fist round a handle through `at` along `axis` (towards the thumb), handle radius r. knuckle = the way the back of the fist points.
        Returns the place where the wrist should end."""
        m = 1 if q == "L" else -1; at = V(at); x = unit(axis)
        k = V(knuckle) if knuckle is not None else V(-m*.0, 0, 1); k = k-x*(k@x); y = unit(k); z = np.cross(x, y)
        M = np.column_stack([x, y, z]); Lh = s.H*.108*size*(.9 if s.f else 1); rr = r/Lh
        wr = at-y*(rr+.36)*Lh
        kids = [ball("palm", [0, -rr-.10, 0], [.64, .40, .46], c), oval("roll", (0, 0, 0), rr+.20, rr+.20, .60, c, rotate=[0, 0, 90], round=.35, blend=.05),
                box("gap", [0, rr+.17, 0], [.030, .16, .9], c, mode="sub", repeat=lin(3, 1, 1, .145, 0, 0)),
                cap("thumb", (.26, -rr-.10, -.10), (.31, rr*.3, -rr-.17), .105, c, blend=.03), cap("thumb_tip", (.31, rr*.3, -rr-.17), (.20, rr+.14, -rr*.4-.10), .095, c),
                cap("wrist", (0, -rr-.16, 0), (0, -rr-.44, 0), .185, c, blend=.05)]
        s.add(layer, grp("grip"+q, kids, at=R(at), rotate=euler(M), size=round(float(Lh), 5)))
        return wr

    def wrist_for(s, q, at, axis=(0, 1, 0), r=.022, knuckle=None, size=1.0):
        """Where the wrist of a grip lies, to build the arm before the fist."""
        m = 1 if q == "L" else -1; x = unit(axis); k = V(knuckle) if knuckle is not None else V(0, 0, 1); k = k-x*(k@x); y = unit(k)
        Lh = s.H*.108*size*(.9 if s.f else 1); return V(at)-y*(r/Lh+.36)*Lh

    # ------------------------------------------------------------ clothes
    def belt(s, c, y=None, h=None, buckle=None, grow=.010, layer="Ceramic_belt"):
        H = s.H; y = s.J["waist_y"] if y is None else y*H; h = h or .032*H; a, b = s.dim["waist"]
        s.add(layer, oval("belt", (s.x, y, s.z+s.stoop*.2), a+grow*H*.8, b+grow*H*.8, h, c, round=.25))
        if buckle:
            z = s.z+s.stoop*.2+b+grow*H*.8
            s.add(layer, grp("buckle", [box("plate", [0, 0, 0], [.050*H, h*1.35, .014*H], buckle, round=.3), box("hole", [0, 0, .008*H], [.026*H, h*.7, .012*H], c, mode="sub")], at=R([s.x, y, z])))

    def front(s, y, g=0.0, x=0.0):
        """z of the front of the torso (grown by g) at height y (metres) and offset x from the middle."""
        F = s._tf.get(round(g, 4)) if hasattr(s, "_tf") else None
        if F is None:
            s._tf = getattr(s, "_tf", {}); F = s._tf[round(g, 4)] = SDF(s.torso("#000", g, low=0))
        P, _ = F.hits([[s.x+x, y, s.z+1.5]], [[0, 0, -1]]); return float(P[0, 2])

    def buttons(s, c, ys, x=0.0, g=0.0, r=.011, layer="Ceramic_trim", mirror=False):
        for i, y in enumerate(ys):
            yy = y*s.H; s.add(layer, ell(f"button{i}", (s.x+x, yy, s.front(yy, g, x)), (2*r*s.H, 2*r*s.H, r*s.H*1.2), c, **({"mirror": "x"} if mirror else {})))

    def strap(s, n, c, a, b, g=.012, w=.014, layer="Ceramic_trim", back=False, steps=4):
        """A strap across the chest from a = (x, y) to b = (x, y) (metres, x from the middle), lying on the torso grown by g."""
        pts = []
        for i in range(steps+1):
            t = i/steps; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; z = s.front(y, g, x)
            if back: z = 2*(s.z+s.stoop*.6)-z
            pts.append((s.x+x, y, z))
        s.add(layer, *[cap(f"{n}{i}", pts[i], pts[i+1], w*s.H, c) for i in range(steps)])

    def collar(s, c, layer="Ceramic_trim", size=1.0):
        H, J = s.H, s.J; y = J["neck"][1]; z = s.front(y-.04*H, .006*H)
        s.add(layer, grp("collar", [box("flap", [.034*H*size, -.004*H, 0], [.050*H*size, .022*H*size, .012*H], c, round=.8, rotate=[-20, 0, -30], mirror="x")], at=R([s.x, y-.022*H, z-.004*H])),
              oval("stand", (s.x, y-.004*H, s.z+s.stoop-.004*H), .037*H, .037*H, .030*H, c, round=.3))

    def jacket(s, c, hem=.46, inner=None, layer="Ceramic_jacket", g=None, gap=.030, lapel=None, trim=None, flare=1.10):
        """An open jacket or coat over the shirt: torso shell to the waist, flared skirt to `hem` (part of H; .30 = a long coat), a front opening
        `gap` wide (part of H, half width at the bottom) and lapels. Sleeves: f.arm(..., wide=1.15, layer=layer)."""
        H, J = s.H, s.J; g = .012*H if g is None else g; x, z = s.x, s.z; a, b = s.dim["hips"]; wa, wb = s.dim["waist"]
        y0, y1 = hem*H, J["waist_y"]+.02*H; ty = J["neck"][1]
        body = grp("body", s.torso(c, g))
        lo = [[a*flare+g, y0-y1], [(a*flare+wa)/2*1.02+g, (y0-y1)/2], [wa+g, 0], [wa+g*.5, .02*H]]
        k = (wb+g)/(wa+g)
        tail = grp("tail", [lathe("flare", [x, y1, z], R_(lo), c), box("front_flat", [x, (y0+y1)/2, z+b*1.05+g*1.3+1], [3, 3, 2], c, mode="sub"),
                            box("back_flat", [x, (y0+y1)/2, z-b*1.05-g*1.5-1], [3, 3, 2], c, mode="sub"),
                            lathe("inside", [x, y1, z], R_([[a*flare-.004*H, y0-y1-.05], [a*.96, (y0-y1)/2], [wa*.7, 0]]), c, mode="sub")])
        cut = grp("opening", [box("v", [x, (ty+y0)/2, z+.5], [2*gap*H, ty-y0+.2, 1], c, mode="sub"),
                              box("neck_v", [x, ty, z+.5], [.070*H, .070*H, 1], c, mode="sub", rotate=[0, 0, 45])], mode="sub") if gap else None
        kids = [body, grp("tailg", [tail])]
        if gap:
            kids += [box("open", [x, (ty+y0)/2, z+.5+.004], [2*gap*H, ty-y0+.2, 1], c, mode="sub"),
                     box("neck_v", [x, ty+.004*H, z+.5+.004], [.064*H, .064*H, 1], c, mode="sub", rotate=[0, 0, 45])]
        kids.append(ell("neck_hole", (x, ty+.004*H, z+s.stoop+.010*H), (.082*H, .050*H, .092*H), c, mode="sub", blend=.008))
        s.add(layer, grp("jacket", kids))
        if lapel:
            yy = J["chest_y"]+.035*H; zz = s.front(yy, g, gap*H+.020*H)
            s.add(layer, box("lapel", [x+gap*H+.018*H, yy, zz-.002*H], [.036*H, .110*H, .014*H], lapel, round=.4, rotate=[-8, 14, -20], mirror=None if x else "x"))
        if trim:
            for q in (1, -1):
                pts = [(x+q*(gap*H+.006*H), y, (s.front(y, g, gap*H+.006*H) if y > y1 else z+b*1.0+g)) for y in (J["sh_y"]-.01*H, J["chest_y"], y1-.01*H, y0+.01*H)]
                s.add("Ceramic_trim", *[cap(f"edge{i}", pts[i], pts[i+1], .009*H, trim) for i in range(3)])

    def skirt(s, c, hem, top=None, flare=1.0, folds=10, layer="Ceramic_skirt", r=None, seed=1, deep=1.0, depth=.80, clear=0):
        """A skirt or long dress part from the waist to `hem` (part of H, 0 = the floor): a turned bell with `folds` rounded ridges that fade in from the waist.
        r = radius at the hem (part of H); depth = front-to-back of the bell against its width."""
        H, J = s.H, s.J; x, z = s.x, s.z; wa, wb = s.dim["waist"]; a, _ = s.dim["hips"]; y1 = J["waist_y"] if top is None else top*H; y0 = hem*H
        Re = r*H if r else (a+(y1-y0)*.16)*flare; n = y1-y0
        prof = [(Re*1.01, 0), (Re*.93, n*.10), ((Re+a)/2*.96, n*.45), (a*1.01, n*.76), (wa*1.0, n*.99), (wa*.9, n+.01*H)]
        rng = np.random.default_rng(seed)
        def at(t): return float(np.interp(t*n, [p[1] for p in prof], [p[0] for p in prof]))
        kids = [lathe("bell", [0, y0, 0], R_([[p, q] for p, q in prof]), c)]
        for i in range(folds):
            th = 2*math.pi*(i+.5)/folds+rng.uniform(-.2, .2)*2*math.pi/folds; q = rng.uniform(.8, 1.15)*deep
            d = V(math.sin(th), 0, math.cos(th)); rb = .022*H*q
            if abs(math.degrees(math.atan2(d[0], d[2]))) < clear: continue                      # a calm front for a panel or apron
            p0 = d*(at(.72)-rb*1.0)+V(0, y0+.72*n, 0); p1 = d*(at(.30)-rb*.70)+V(0, y0+.30*n, 0); p2 = d*(Re-rb*.45)+V(0, y0+.004, 0)
            kids += [cap(f"fold_hi{i}", p0, p1, rb*.8, c, blend=.018*H), cap(f"fold_lo{i}", p1, p2, rb, c, blend=.018*H)]
        kids.append(box("floor", [0, y0-1, 0], [4, 2, 4], c, mode="sub"))
        # squeeze front to back with two flat cuts, so it is not a perfect cone
        kids += [box("flat", [0, y0+n/2, Re*depth+1], [4, n*2, 2], c, mode="sub", blend=.05*H), box("flat_b", [0, y0+n/2, -Re*(depth+.08)-1], [4, n*2, 2], c, mode="sub", blend=.05*H)]
        s.skirt_at = at; s.skirt_y = (y0, y1)
        s.add(layer, grp("skirt", kids, at=R([x, 0, z])))

    def apron(s, c, hem=.22, layer="Ceramic_apron", bib=True):
        H, J = s.H, s.J; a, b = s.dim["hips"]; y0, y1 = hem*H, J["waist_y"]; zf = s.z+b+.022*H
        s.add(layer, box("apron", [s.x, (y0+y1)/2, zf], [a*1.5, y1-y0, .016*H], c, round=.3, rotate=[-4, 0, 0]))
        if bib: s.add(layer, box("bib", [s.x, J["chest_y"], s.front(J["chest_y"], .014*H)], [a*.95, .12*H, .016*H], c, round=.3))
        s.add(layer, oval("tie", (s.x, y1, s.z), s.dim["waist"][0]+.012*H, s.dim["waist"][1]+.012*H, .022*H, c, round=.3))

    def cape(s, c, hem=.08, spread=1.0, lining=None, trim=None, layer="Ceramic_cape", folds=6, r=None):
        """A cape from the shoulders down the back to `hem`: a thick turned shell, open in front, with folds; trim = colour of its edges."""
        H, J = s.H, s.J; x, z = s.x, s.z+s.stoop*.6; sx = abs(J["shoulderL"][0]-x); cb = s.dim["chest"][1]
        y1, y0 = J["neck"][1]-.008*H, hem*H; n = y1-y0; Re = r*H if r else (sx*1.30+.05*H)*spread; t = .016*H
        prof = [(Re, 0), (Re*.86, n*.30), (sx*1.12+.02*H, n*.68), (sx+.040*H, n*.86), (sx*.82, n*.93), (.060*H, n)]
        def at(u): return float(np.interp(u*n, [p[1] for p in prof], [p[0] for p in prof]))
        k = lambda d: lathe("cone", [0, y0, 0], R_([[max(p-d, .001), q] for p, q in prof]), c)
        kids = [k(0), {**k(t), "mode": "sub", "color": lining or c},
                box("open_front", [0, y0+n*.45, cb*.30+1], [4, n*1.5, 2], lining or c, mode="sub", blend=.02*H),
                box("back_flat", [0, y0+n/2, -(cb+.13*H*spread)-1], [4, n*2, 2], c, mode="sub", blend=.035*H)]
        for i in range(folds):
            th = math.radians(115+130*i/(folds-1)); d = V(math.sin(th), 0, math.cos(th))
            def p(u, rb, o):
                q = d*(at(u)-rb*o)+V(0, y0+u*n, 0); q[2] = max(q[2], -(cb+.13*H*spread)+rb*.5); return q
            kids.append(cap(f"fold{i}", p(.70, .016*H, 1.0), p(.012, .022*H, .55), .018*H, c, blend=.02*H))
        kids.append(box("floor", [0, y0-1, 0], [4, 2, 4], c, mode="sub"))
        s.add(layer, grp("cape", kids, at=R([x, 0, z])))
        if trim:
            zc = cb*.30
            for q in (1, -1):
                pts = []
                for u in (.010, .30, .68, .86, .955):
                    rr = at(u)-t*.5; dz = min(zc, rr*.9)
                    pts.append(V(x+q*math.sqrt(max(rr*rr-dz*dz, .0001)), y0+u*n, z+dz))
                s.add(layer+"_trim", *[cap(f"edge{q}_{i}", pts[i], pts[i+1], .014*H, trim) for i in range(4)])
        s.cape_at = at; s.cape_y = (y0, y1)

    # ------------------------------------------------------------ hats (head units, on the turned head)
    def crown(s, c, gem="#b3202c", layer="Ceramic_gold", points=6, y=.87, size=1.0, high=1.0):
        r = .335*size
        kids = [grp("band", [cyl("o", [0, .060, 0], r, .15, c, round=.15), cyl("i", [0, .060, 0], r-.065, .5, c, mode="sub")]),
                cyl("rim", [0, -.005, 0], r+.018, .045, c, round=.5),
                grp("points", [S("prism", "tooth", [0, .185*high, 0], [.21*size, .18*high, .060], c)], at=[0, .03, 0], repeat=rad(points, r-.030)),
                grp("pearls", [ball("pearl", [0, .295*high, 0], [.085, .085, .085], c)], at=[0, .03, 0], repeat=rad(points, r-.030)),
                grp("gems", [ell("gem", (0, .065, 0), (.085, .100, .065), gem)], repeat=rad(points, r))]
        s.add(layer, s.hg("Crown", [grp("crown", kids, at=[0, y, -.045], rotate=[-9, 0, 0])]))

    def tiara(s, c, gem="#4a7fd0", layer="Ceramic_gold"):
        s.add(layer, s.hg("Tiara", [grp("tiara", [grp("band", [cyl("o", [0, 0, 0], .40, .06, c), cyl("i", [0, 0, 0], .34, .3, c, mode="sub"), box("back", [0, 0, -.55], [1, 1, 1], c, mode="sub")]),
                                                  S("prism", "peak", [0, .09, .375], [.24, .18, .05], c), ell("gem", (0, .07, .405), (.08, .10, .05), gem)], at=[0, .86, -.04], rotate=[-20, 0, 0])]))

    def tophat(s, c, band="#2a2a2e", layer="Ceramic_hat", high=.62):
        s.add(layer, s.hg("Hat", [grp("tophat", [cyl("brim", [0, 0, 0], .58, .050, c, round=.6), lathe("crown", [0, high/2, 0], [[.385, -high/2], [.360, -high*.1], [.390, high/2-.02], [.34, high/2+.01]], c),
                                                 cyl("band", [0, .09, 0], .398, .12, band)], at=[0, .84, -.05], rotate=[-7, 0, 0])]))

    def cap_hat(s, c, peak="#1e1e22", layer="Ceramic_hat", badge=None):
        kids = [grp("dome", [ell("top", (0, .0, 0), (.90, .48, .92), c), box("low", [0, -.5, 0], [2, 1, 2], c, mode="sub")], at=[0, .0, 0]), cyl("band", [0, .02, 0], .448, .11, peak, round=.15),
                grp("visor", [cyl("disc", [0, 0, .28], .32, .045, peak, round=.6), box("back", [0, 0, -.20], [1, .5, 1], peak, mode="sub")], at=[0, -.02, .24], rotate=[12, 0, 0])]
        if badge: kids.append(ell("badge", (0, .10, .435), (.13, .14, .06), badge))
        s.add(layer, s.hg("Hat", [grp("cap", kids, at=[0, .80, -.04], rotate=[-8, 0, 0])]))

    def hardhat(s, c, layer="Ceramic_hat", comb=None, badge=None):
        kids = [grp("dome", [ell("top", (0, 0, 0), (.95, .80, .99), c), box("low", [0, -.5, 0], [2, 1, 2], c, mode="sub")]), oval("brim", (0, .015, -.02), .545, .60, .055, c, round=.6),
                grp("ridge", [cyl("arc", [0, 0, 0], .50, .12, comb or c, axis="x", round=.4), box("low", [0, -.6, 0], [1, 1.2, 1.4], comb or c, mode="sub")], at=[0, -.0, 0], size=.95)]
        if badge: kids.append(ell("badge", (0, .20, .465), (.24, .26, .08), badge, rotate=[-22, 0, 0]))
        s.add(layer, s.hg("Hat", [grp("hardhat", kids, at=[0, .70, -.045], rotate=[-10, 0, 0])]))

    def cone_hat(s, c, tip="#f2c230", layer="Ceramic_hat", high=.55, lean=10):
        s.add(layer, s.hg("Hat", [grp("cone", [lathe("cone", [0, high/2, 0], [[.34, -high/2], [.21, 0], [.07, high/2]], c), cyl("brim", [0, .01, 0], .365, .075, tip, round=.8),
                                               ell("pom", (0, high+.04, 0), (.19, .19, .19), tip)], at=[0, .91, -.05], rotate=[-8, 0, lean])]))

    def brim_hat(s, c, band="#3a2a20", layer="Ceramic_hat", r=.68, high=.36):
        s.add(layer, s.hg("Hat", [grp("hat", [cyl("brim", [0, 0, 0], r, .050, c, round=.7), lathe("crown", [0, high/2, 0], [[.43, -high/2], [.40, high*.1], [.32, high/2-.03], [.0, high/2]], c),
                                              cyl("band", [0, .07, 0], .44, .09, band)], at=[0, .80, -.05], rotate=[-9, 0, 0])]))

    def hood(s, c, layer="Ceramic_hood", drape=True, g=0.0):
        """A hood or coif framing the face; drape hangs it onto the shoulders."""
        kids = [ell("shell", (0, .580, -.055), (.940+g, .980+g, .960+g), c), ell("window", (0, .385, .480), (.660, .840, .760), c, mode="sub", blend=.02),
                box("under", [0, -.62, 0], [2, 1, 2], c, mode="sub")]
        if drape: kids.insert(1, limb("fall", [(0, .45, -.20), (0, .05, -.24), (0, -.30, -.22)], [.40, .35, .26], c, blend=.10))
        s.add(layer, s.hg("Hood", kids))

    def tricorn(s, c, edge="#d8a93a", layer="Ceramic_hat"):
        flaps = [grp(f"flap{i}", [grp("tip", [box("wall", [0, .12, 0], [1.22, .30, .060], c, round=.45), oval("swell", (0, .20, 0), .36, .035, .24, c, round=1), cap("edge_l", (-.57, .265, 0), (-.20, .325, 0), .030, edge), cap("edge_m", (-.20, .325, 0), (.20, .325, 0), .030, edge), cap("edge_r", (.20, .325, 0), (.57, .265, 0), .030, edge)], at=[0, 0, .335], rotate=[16, 0, 0])], rotate=[0, a, 0]) for i, a in enumerate((60, 180, 300))]
        s.add(layer, s.hg("Hat", [grp("tricorn", [S("prism", "brim", [0, 0, .17], [1.20, 1.03, .060], c, rotate=[90, 0, 0]), ell("crown", (0, .06, 0), (.80, .58, .84), c), box("low", [0, -.53, 0], [2, 1, 2], c, mode="sub"), *flaps],
                                      at=[0, .84, -.05], rotate=[-10, 0, 0], size=1.08)]))

    def helmet(s, c, rim=None, layer="Ceramic_helm"):
        """A conical helmet with a nose guard."""
        s.add(layer, s.hg("Helmet", [grp("helmet", [lathe("cone", [0, .26, 0], [[.455, -.26], [.415, -.08], [.30, .11], [.13, .23], [.0, .30]], c), cyl("band", [0, .02, 0], .470, .10, rim or c, round=.3),
                                                  box("nasal", [0, -.16, .455], [.095, .34, .050], rim or c, round=.5), ell("finial", (0, .57, 0), (.10, .13, .10), rim or c)], at=[0, .71, -.045], rotate=[-4, 0, 0])]))

    # ------------------------------------------------------------ base and file
    def head_spot(s, base_h=0.0, y=.66, size=None):
        p = s.head_point((0, y, -.035)); d = {"takes": "head", "at": [round(float(p[0]), 3), round(float(p[1]+base_h), 3), round(float(p[2]), 3)], "size": round(float((size or .78)*s.h), 3)}
        if s.turn != (0, 0, 0):
            M = rot(s.turn); d["front"] = [round(float(v), 3) for v in M@V(0, 0, 1)]
            if s.turn[0] or s.turn[2]: d["up"] = [round(float(v), 3) for v in M@V(0, 1, 0)]
        return d

    def save(s, d, cand, about, aka, depicts=None, is_="figurine", base=None, material="ceramic", finish=("painted",), spot=None, sockets=None, rough=.35, metal=None, setting=("home",), extra_tags=None, mono=None, prefix=None):
        """base: dict(r=radius, h=height, c=colour, square=(w, d) optional); everything else is lifted onto it. metal: {layer: metallic}.
        mono = colour of a figure carved or cast in one stuff (eyes, brows and lips a shade darker by themselves); prefix = the material word of the
        layer names instead of "Ceramic" (Stone, Wax)."""
        bh = base["h"] if base else 0.0; layers = []
        for n, shapes in s.L.items():
            if not shapes: continue
            shapes = [grp("figure", shapes, at=[0, round(bh, 5), 0])] if bh else shapes
            if mono: shapes = [_mono(x, mono) for x in shapes]
            layers.append(L(n.replace("Ceramic", prefix) if prefix else n, shapes, rough, (metal or {}).get(n, 0)))
        if base:
            c = base.get("c", "#d9c4a0"); r = base.get("r", .25*s.H)
            if "square" in base:
                w, dp = base["square"]
                shapes = [box("slab", [0, bh*.42, 0], [w, bh*.84, dp], c, round=.06), box("top", [0, bh*.88, 0], [w*.9, bh*.24, dp*.9], c, round=.15)]
            else:
                shapes = [cyl("disc", [s.x*0, bh*.5, 0], r, bh, c, round=.28), cyl("step", [0, bh*.93, 0], r*.90, bh*.14, c, round=.3)]
            layers.append(L((prefix or "Ceramic")+"_base", shapes, rough, 0))
        mats = {l["name"]: ({"material": material, "finish": list(finish)} if finish else {"material": material}) for l in layers}
        kw = dict(setting=list(setting)) if setting else {}
        if depicts: kw["depicts"] = depicts
        kw["sockets"] = {"head": spot or s.head_spot(bh), **(sockets or {})}
        tags = T(is_, aka, mats, **kw); tags.update(extra_tags or {})
        save(d, cand, about, tags, layers)


def _mono(x, c):
    y = dict(x)
    if "color" in y:
        o = y["color"].lstrip("#"); lum = sum(int(o[i:i+2], 16)*w for i, w in ((0, .3), (2, .59), (4, .11)))
        k = .66 if lum < 110 else 1.0
        y["color"] = "#"+"".join(f"{int(int(c[i:i+2], 16)*k):02x}" for i in (1, 3, 5))
    if "children" in y: y["children"] = [_mono(z, c) for z in y["children"]]
    return y
def R_(prof): return [[round(float(a), 5), round(float(b), 5)] for a, b in prof]
