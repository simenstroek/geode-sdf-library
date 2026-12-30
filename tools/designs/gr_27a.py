"""Grow sheet 27, rows 1-2: reptiles, amphibians and snakes. python tools/designs/gr_27a.py [id ...]
Each is designed about ten units long (frogs: snout to rump near ten) and scaled to life size by K."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from beasts import Hide, A, bounds, curve, frame, unit, side, front, over, lay
from he04 import inflate
from he01 import R


def B(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple, np.ndarray)) else [d]*3), c, blend=blend, **k)
def T(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def paint(n, body, cutters, c, rise):
    """The body's own skin, `rise` proud, in colour c where the cutters pass through it."""
    skin = [x for x in body if x.get("mode", "add") == "add"]
    return grp(n, [grp("cut_"+n, [{**x, "color": c, "blend": x.get("blend", 0) if i else 0} for i, x in enumerate(cutters)]), grp("skin_"+n, inflate(skin, rise, c), mode="intersect")])

def done(about, K, skin, eyes, head_at, head_w, setting=("forest",), extra=()):
    ls = [("Skin", "skin", skin, .55), ("Eyes", "obsidian", eyes, .1), *extra]
    lo, hi = zip(*[bounds(l[2]) for l in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2])
    out = [layer(n, m, [grp(n, [grp("m", s, at=R(off))], size=K)], rough=r) for n, m, s, r in ls]
    return about, out, {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R((A(head_at)+off)*K), "size": round(head_w*K, 4)}}}

def place(n, shapes, at, rot=(0, 0, 0), size=1, **k): return grp(n, shapes, at=R(at), rotate=list(rot), size=size, **k)
def wpt(p, at, rot, size):
    "a point of a placed group in the world"
    from he01 import rot as M
    return A(at)+M(rot)@(A(p)*size)

def eyepair(pos, d, iris, out, pupil="#0b0806", pw=.5, ph=.5, glint=True):
    """pos: centre of the right eye, out: the way it looks. pw, ph: pupil width and height as a share of d."""
    n = unit(out); p = A(pos); rot = R(frame(n, (0, 1, 0))); up = unit(A([0, 1, 0])-n*n[1])
    e = [B("eye", p, d, iris, mirror="x"), B("pupil", p+n*d*.40, (d*pw, d*ph, d*.30), pupil, rotate=rot, mirror="x")]
    if glint: e.append(B("glint", p+n*d*.55+up*d*.20, d*.14, "#f6f6f0", mirror="x"))
    return e

# ------------------------------------------------------------------ snakes
class Path:
    def __init__(s, pts):
        s.pts = pts; c = curve(pts, 12); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]; s.c, s.l, s.len = c, l/l[-1], l[-1]
    def at(s, u):
        u = min(1, max(0, u)); q = A([np.interp(u, s.l, s.c[:, k]) for k in range(4)])
        g = lambda v: A([np.interp(min(1, max(0, v)), s.l, s.c[:, k]) for k in range(3)])
        d = unit(g(u+.006)-g(u-.006)); up = A([0, 1, 0]); up = up-d*(up@d)
        if np.linalg.norm(up) < .45: up = A([0, 0, -1.])-d*(-d[2])
        up = unit(up); return q[:3], q[3], d, up, unit(np.cross(up, d))
    def surf(s, u, ang, lift=0):
        p, r, d, up, sd = s.at(u); a = math.radians(ang); n = up*math.cos(a)+sd*math.sin(a); return p+n*r*(1+lift), n, d, r
    def patch(s, n, u, ang, across, along, c, deep=.9):
        "cutter: an oval on the skin, sizes as shares of the body radius there"
        p, nn, d, r = s.surf(u, ang)
        return B(n, p, (across*r, deep*r, along*r), c, rotate=R(frame(d, nn)))
    def line(s, n, ang, rr, sink, c, u0, u1, m=26):
        out = []
        for u in np.linspace(u0, u1, m):
            p, nn, d, r = s.surf(u, ang); q = p-nn*r*sink; out.append((*q, max(.012, r*rr)))
        return T(n, out, c)

def snake_head(path, c, w, long=1.0, snout=.62, flat=1.0, jaw=None, eye_iris="#c89030", eye_d=.17, lip="#2a1a10", tongue=None, pitch=0, yaw=None, lift=0):
    """Head at the end of the path, w wide. Local: nose +z, length about 1.25*long for width .72."""
    p, r, d, up, sd = path.at(1.0)
    yaw = math.degrees(math.atan2(d[0], d[2])) if yaw is None else yaw
    size = w/.72; at = p+A([0, lift, 0]); rot = [pitch, yaw, 0]
    L = long
    sh = [B("skull", (0, .02, .22*L), (.72, .40*flat, .72*L), c), B("cheek", (.17, -.03, .14*L), (.40, .32*flat, .60*L), c, .1, mirror="x"),
          B("snout", (0, -.01, .66*L), (snout*.72, .29*flat, .60*L), c, .16), B("jawl", (0, -.09, .46*L), (.60, .23*flat, .92*L), jaw or c, .05),
          B("brow", (.18, .11*flat, .50*L), (.18, .12, .30), c, .07, mirror="x")]
    F = Hide(sh)
    mouth = lay("mouth", F, side(), [(1.02*L, -.06), (.84*L, -.075*flat), (.62*L, -.08*flat), (.40*L, -.075*flat), (.16*L, -.035)], .017, .004, lip, mirror="x")
    nose = [B("nostril", (.085*snout/.62, .045*flat, .925*L), (.05, .045, .05), lip, mirror="x")]
    ex, ey, ez = .27, .065*flat, .50*L
    P, N = F.hits([(A([2, ey+(2-ex)*.18, ez+(2-ex)*.22]), unit([-1, -.18, -.22]))]); e = P[0]-N[0]*eye_d*.22
    out = unit(N[0]+A([0, 0, .3]))
    eyes = [B("rim", e-out*eye_d*.12, eye_d*1.22, lip, mirror="x")]
    eyes += eyepair(e, eye_d, eye_iris, out, pw=.42, ph=.62)
    extra = []
    if tongue:
        extra = [T("tongue", [(0, -.085, .95*L, .030), (0, -.11, 1.14*L, .028), (0, -.15, 1.30*L, .026)], tongue),
                 T("fork", [(0, -.15, 1.29*L, .024), (.05, -.165, 1.40*L, .021), (.11, -.15, 1.50*L, .017)], tongue, mirror="x")]
    H = lambda n, sh_: place(n, sh_, at, rot, size)
    return sh, mouth, nose, eyes, extra, H, wpt((0, .1, .3), at, rot, size)

def make_snake(about, K, pts, c, head, marks, width, setting=("forest",), under=None):
    path = Path(pts); body = [T("body", pts, c)]
    sh, mouth, nose, eyes, tongue, H, hp = head(path)
    skin = [*body, H("head", sh), H("face", [mouth, *nose, *tongue])]
    skin += marks(path, body, H, sh)
    return done(about, K, skin, [H("eyes", eyes)], hp, width, setting=setting)

def spiral(r_of, turns_from, turns_to, n, q0, q1, lift=None, cx=0, cz=0, sx=1, sz=1):
    out = []
    for i in range(n):
        t = i/(n-1); a = math.radians(turns_from+(turns_to-turns_from)*t); q = q0+(q1-q0)*t; r = r_of(t)
        out.append((cx+q*math.sin(a)*sx, r+(lift(t) if lift else 0), cz+q*math.cos(a)*sz, r))
    return out

def taper(t, keys): return float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys]))

@piece("python")
def python_():
    # ball python coiled, 50 cm across, body 8 cm thick at the middle
    dk, tan, mid = "#50382a", "#e0b468", "#96683c"
    R_ = .25
    pts = spiral(lambda t: taper(t, ((0, .05), (.2, .15), (.45, .25), (1, .26))), 600, 0, 19, .38, 1.08)
    pts += [(-.62, .27, .98, .22), (-1.02, .33, .93, .175), (-1.20, .36, 1.18, .125), (-1.22, .34, 1.40, .125)]
    def head(p): return snake_head(p, mid, .44, long=1.0, snout=.66, jaw="#d9c49a", eye_iris="#b07828", eye_d=.16, pitch=8)
    def marks(p, body, H, sh):
        n = int(p.len/.50); big, dots = [], []
        for i in range(n):
            u = .05+.86*i/(n-1); h = .34/n
            for sg in (1, -1):
                v = u+(0 if sg > 0 else .3/n)
                big += [p.patch(f"s{i}{sg}", v, 66*sg, 1.75, 1.35, tan), p.patch(f"o{i}{sg}", v+h*.6, 36*sg, .95, 1.05, tan)]
                dots.append(p.patch(f"d{i}{sg}", v-h*.15, 74*sg, .55, .42, dk))
        spine = [p.line("spine", 0, .24, .20, dk, .03, .93)]
        stripe = lay("eyestripe", Hide(sh), side(), [(1.0, .0), (.60, .03), (.25, .06), (.02, .06)], [.03, .045, .05, .045], -.012, tan, mirror="x")
        return [paint("blotch", body, big, tan, .007), paint("eyes_dk", body, dots, "#5a3c26", .015), *spine, H("stripe", [stripe])]
    return make_snake("Ball python resting coiled: thick dark brown body with rows of large tan blotches with dark centres, small distinct head with a tan eye stripe.",
                      .50/2.75, pts, dk, head, marks, .44)

@piece("boa_constrictor")
def boa():
    # 80 cm across the coils, 10 cm thick
    base, dk, red, pale = "#dcbc92", "#54301e", "#9c4a30", "#f0e0c0"
    k = lambda t: t
    pts = [(.20, .03, -1.95, .035), (-.28, .05, -2.00, .06), (-.62, .08, -1.68, .09), (-.30, .12, -1.30, .12), (.45, .16, -1.22, .15), (1.20, .19, -.82, .18),
           (1.52, .21, -.02, .20), (1.15, .22, .62, .22), (.35, .22, .70, .22), (-.45, .22, .45, .22), (-1.20, .22, .50, .22), (-1.52, .22, -.10, .22),
           (-1.12, .22, -.66, .22), (-.35, .22, -.58, .22), (.35, .24, -.20, .22), (.55, .42, .45, .21), (.20, .46, 1.00, .19), (-.40, .24, 1.22, .165), (-.85, .20, 1.48, .13), (-1.03, .20, 1.70, .125)]
    def head(p): return snake_head(p, base, .47, long=1.12, snout=.60, jaw=pale, eye_iris="#8a6a40", eye_d=.15)
    def marks(p, body, H, sh):
        n = int(p.len/.48); edge, core, flank = [], [], []
        for i in range(n):
            u = .035+.90*i/(n-1)
            edge.append(p.patch(f"s{i}", u, 0, 2.7, 1.55, dk, 1.1)); core.append(p.patch(f"c{i}", u, 0, 2.15, 1.05, red, 1.1))
            v = u+.45/n
            for sg in (1, -1): flank.append(p.patch(f"f{i}{sg}", v, 82*sg, 1.1, .9, dk))
        line = lay("headline", Hide(sh), over, [(0, .02), (0, .35), (0, .70), (0, .98)], [.035, .035, .03, .025], -.008, dk)
        stripe = lay("eyestripe", Hide(sh), side(), [(.98, .0), (.62, .035), (.25, .045), (.0, .03)], [.025, .045, .06, .05], -.016, dk, mirror="x")
        return [paint("saddle", body, edge+flank, dk, .007), paint("saddle_in", body, core, red, .015), H("stripe", [line, stripe])]
    return make_snake("Boa constrictor in loose loops: tan body with dark-edged red-brown saddles and side spots, broad wedge head with a dark line along the crown and through each eye.",
                      .80/3.5, pts, base, head, marks, .47)

@piece("anaconda")
def anaconda():
    # 1.1 m across, 18 cm thick
    ol, bk, ye = "#84823a", "#242214", "#d8c45c"
    pts = [(1.12, .05, -.50, .05), (.65, .10, -.90, .10), (-.05, .17, -.88, .17), (-.70, .23, -.56, .23), (-.90, .27, .10, .27), (-.45, .30, .62, .30), (.35, .30, .70, .30),
           (1.08, .30, .32, .30), (1.38, .30, -.38, .30), (1.05, .31, -1.12, .31), (.22, .31, -1.45, .31), (-.68, .31, -1.30, .31), (-1.42, .31, -.68, .31), (-1.62, .31, .15, .31),
           (-1.25, .34, .82, .30), (-.55, .66, .70, .29), (.20, .74, .30, .27), (.55, .66, .55, .25), (.52, .32, 1.22, .22), (.20, .23, 1.62, .18), (.02, .21, 1.86, .16)]
    def head(p): return snake_head(p, ol, .50, long=1.05, snout=.70, flat=.88, jaw=ye, eye_iris="#8a7a2a", eye_d=.14, yaw=-22)
    def marks(p, body, H, sh):
        n = int(p.len/.42); spots = []
        for i in range(n):
            u = .04+.89*i/(n-1); s = 1 if i % 2 else -1
            spots.append(p.patch(f"a{i}", u, 25*s, 1.00, 1.05, bk)); spots.append(p.patch(f"b{i}", u+.5/n, -55*s, .72, .80, bk))
        stripe = lay("eyestripe", Hide(sh), side(), [(.80, .06), (.50, .06), (.25, .05), (.0, .04)], [.02, .04, .05, .04], -.014, bk, mirror="x")
        under = lay("underline", Hide(sh), side(), [(.75, .0), (.45, -.01), (.20, -.005), (.0, -.01)], [.015, .028, .032, .028], -.012, ye, mirror="x")
        return [paint("spots", body, spots, bk, .008), H("stripe", [stripe, under])]
    return make_snake("Green anaconda heaped in heavy coils: very thick olive body with two rows of large black ovals, flat head with a dark eye stripe and yellow jaw.",
                      1.10/3.7, pts, ol, head, marks, .50, setting=("forest",))

@piece("mamba")
def mamba():
    # slim, 50 cm across, head raised 30 cm; green like the picture
    g, pale = "#6cc63e", "#dcee8a"
    pts = [(.55, .03, 1.85, .025), (1.05, .045, 1.55, .045), (.62, .06, 1.20, .062), (.72, .08, .85, .08), (1.30, .10, .30, .10), (1.30, .11, -.55, .11), (.55, .12, -1.15, .12),
           (-.55, .12, -1.10, .12), (-1.28, .12, -.42, .12), (-1.18, .12, .48, .12), (-.35, .13, .92, .125), (.55, .15, .62, .125), (.90, .30, -.10, .125), (.40, .34, -.62, .125),
           (-.45, .30, -.55, .125), (-.68, .28, .05, .125), (-.28, .42, .34, .125), (.02, .75, .25, .12), (-.02, 1.10, .10, .11), (-.04, 1.42, .18, .10), (-.05, 1.55, .38, .095)]
    def head(p): return snake_head(p, g, .37, long=1.22, snout=.64, jaw=pale, eye_iris="#d8a028", eye_d=.19, lip="#24380f", tongue="#3a2a34", yaw=14)
    def marks(p, body, H, sh):
        belly = [p.line("belly", 180, .80, .28, pale, .74, .998, 16)]
        return belly
    return make_snake("Green mamba: very slim plain bright green snake in loose loops with its neck raised, long narrow head, pale throat and dark forked tongue.",
                      .50/2.9, pts, g, head, marks, .30)

@piece("garter_snake")
def garter():
    # small, 28 cm across the loops, 2.4 cm thick
    dk, ye = "#3a3424", "#f0d46c"
    pts = [(1.60, .022, 1.55, .020), (1.00, .035, 1.75, .035), (.55, .05, 1.40, .052), (.95, .07, .95, .072), (1.45, .09, .30, .09), (1.25, .10, -.55, .10), (.40, .105, -.90, .105),
           (-.55, .11, -.62, .11), (-1.30, .11, -.85, .11), (-1.75, .11, -.20, .11), (-1.40, .11, .52, .11), (-.55, .11, .55, .11), (.20, .11, .12, .11), (.72, .12, -.25, .11),
           (.55, .26, -.82, .108), (-.05, .26, -.40, .105), (-.30, .24, .35, .10), (-.55, .38, .85, .095), (-.70, .50, 1.12, .088), (-.80, .50, 1.35, .086)]
    pts = [(x*.90, y*1.25+.004, z*.90, r*1.42) for x, y, z, r in pts]
    def head(p): return snake_head(p, "#5a5030", .35, long=1.1, snout=.62, jaw=ye, eye_iris="#7a3a1c", eye_d=.19, lip="#1a140a", tongue="#c22a30", yaw=-35, pitch=4)
    def marks(p, body, H, sh):
        st = [p.line("back", 0, .34, .25, ye, .05, .995, 44)]
        for sg in (1, -1): st.append(p.line(f"flank{sg}", 72*sg, .30, .21, ye, .05, .995, 44))
        crown = lay("crown", Hide(sh), over, [(0, .0), (0, .2), (0, .42)], [.04, .035, .02], -.008, ye)
        return st+[H("crown", [crown])]
    return make_snake("Garter snake in small loops: slim dark snake with three yellow stripes running from head to tail, red forked tongue.",
                      .28/3.3, pts, dk, head, marks, .35, setting=("garden",))

# ------------------------------------------------------------------ lizards
def digits(n, at, heading, L, r, c, angs, pad=None, claw=None, lift=0):
    "toes of a foot lying flat: heading in degrees from +z, angles round it"
    out = []; x, y, z = at
    for i, (a, ln) in enumerate(angs):
        h = math.radians(heading+a); l = L*ln
        m = (x+math.sin(h)*l*.55, r*1.25+lift, z+math.cos(h)*l*.55); e = (x+math.sin(h)*l, r*.8, z+math.cos(h)*l)
        out.append(T(f"{n}{i}", [(x, y, z, r*1.25), (*m, r), (*e, r*.75)], c))
        if pad: out.append(B(f"{n}p{i}", (e[0], pad*.36, e[2]), (pad, pad*.72, pad), c))
        if claw: out.append(T(f"{n}c{i}", [(*e, r*.6), (e[0]+math.sin(h)*r*1.6, r*.35, e[2]+math.cos(h)*r*1.6, r*.30)], claw))
    return out
FIVE = ((-68, .72), (-32, .95), (0, 1.1), (32, .95), (70, .72))

def sleg(n, sx, root, elbow, wrist, r, c, heading, L, tr, claw=None, pad=None, toe_c=None, angs=FIVE):
    "sprawling leg: root in the body, elbow or knee out and up, wrist near the ground, then the foot"
    m = lambda p: (p[0]*sx, p[1], p[2])
    root, elbow, wrist = m(root), m(elbow), m(wrist)
    out = [T(n+"_up", [(*root, r*1.3), (*((A(root)+A(elbow))/2+A([0, r*.15, 0])), r*1.08), (*elbow, r*.80)], c, r*.3),
           T(n+"_lo", [(*elbow, r*.82), (*((A(elbow)+A(wrist))/2), r*.66), (*wrist, r*.52)], c, r*.25)]
    a = math.radians(heading*sx)
    palm = (wrist[0]+math.sin(a)*r*.45, max(tr*1.3, wrist[1]*.55), wrist[2]+math.cos(a)*r*.45)
    out.append(B(n+"_palm", palm, (r*1.25, max(tr*2.2, r*.8), r*1.35), toe_c or c, r*.35))
    out += digits(n+"_toe", palm, heading*sx, L, tr, toe_c or c, [(a_*sx, l) for a_, l in angs], pad, claw)
    return out

def croc(cai):
    # alligator 3 m, caiman 1.6 m
    c, dk, belly, band = ("#9c855c", "#54422a", "#e4d29c", "#46362a") if cai else ("#5e645c", "#343a34", "#d8cc9c", "#d0c28a")
    W = .92 if cai else 1.0
    trunk_ = [B("hip", (0, 1.02, -1.35), (1.75*W, 1.12, 2.0), c), B("belly_", (0, 1.00, -.1), (2.15*W, 1.20, 2.6), c, .5), B("chest", (0, 1.06, 1.15), (1.85*W, 1.12, 2.0), c, .5),
              T("neck", [(0, 1.10, 1.6, .62*W), (0, 1.22, 2.45, .50*W), (0, 1.28, 3.05, .42*W)], c, .4)]
    tailp = [(0, 1.02, -1.9, .66*W), (0, .82, -3.2, .50*W), (.25, .66, -4.5, .37*W), (.95, .58, -5.45, .27), (1.95, .62, -5.75, .19), (2.80, .72, -5.35, .11), (3.2, .80, -4.85, .055)]
    tail = [T("tail", tailp, c, .35)]
    legs = []
    for sx in (1, -1):
        dz = sx*.12
        legs += sleg(f"leg_f{sx}", sx, (.55, 1.05, 1.35), (1.55, .80, 1.05+dz), (1.66, .24, 1.75+dz), .34*W, c, 25, .66, .095, "#cfc4a0")
        legs += sleg(f"leg_h{sx}", sx, (.55, 1.05, -1.45), (1.66, .94, -.85+dz), (1.62, .24, -1.45+dz), .43*W, c, 35, .72, .10, "#cfc4a0")
    # head, nose to +z, origin at the back of the skull
    sn_w, sl = (.62, 1.70) if cai else (.82, 1.82)
    skull = [B("skull", (0, .06, .42), (1.26, .72, 1.25), c), B("jawm", (.34, -.12, .30), (.66, .52, .90), c, .2, mirror="x"),
             T("snout", [(0, -.03, .7, .42 if cai else .47), (0, -.10, sl*.72, sn_w*.40), (0, -.10, sl, sn_w*.38)], c, .28),
             B("sides", (sn_w*.22, -.10, sl*.66), (sn_w*.62, .42, sl*.82), c, .18, mirror="x"),
             B("tip", (0, -.08, sl+.14), (sn_w*1.04, .40, .60), c, .16),
             B("socket", (.37, .38, .62), (.50, .44, .62), c, .12, mirror="x"),
             B("nose_bump", (.11, .15 if cai else .13, sl+.20), (.24, .22, .28), c, .08, mirror="x")]
    lower = [B("jaw_under", (0, -.30, .50), (1.10, .34, 1.20), belly), T("jaw_low", [(0, -.30, .6, .34), (0, -.30, sl*.75, sn_w*.33), (0, -.29, sl+.08, sn_w*.32)], belly, .12),
             B("jaw_tip", (0, -.29, sl+.05), (sn_w*.90, .26, .55), belly, .1)]
    F = Hide(skull)
    mouth = lay("mouth", F, side(), [(sl+.36, -.16), (sl*.85, -.20), (sl*.62, -.17), (sl*.40, -.22), (.45, -.20), (.15, -.06)], .045, .0, "#241a10", mirror="x")
    teeth = []
    for i, z in enumerate(np.linspace(.66, sl+.20, 8)):
        P, N = F.hits([side(1)(z, -.20 if i % 2 else -.23)]); q = P[0]+N[0]*.025
        teeth.append(T(f"tooth{i}", [(q[0], q[1]+.04, q[2], .045), (q[0]+.012, q[1]-(.09 if i % 3 else .13), q[2], .018)], "#efe6c4", mirror="x"))
    nostril = [B("nostril", (.11, .255 if cai else .235, sl+.25), (.09, .06, .12), "#17120c", mirror="x")]
    lid = [T("lid", [(.24, .55, .92, .07), (.48, .68, .72, .10), (.55, .58, .34, .07)], dk, .03, mirror="x")]
    at, rot, size = (0, 1.36, 2.88), [3, 0, 0], 1.16
    H = lambda n, s: place(n, s, at, rot, size)
    eyes = eyepair((.50, .47, .72), .31, "#c8a030", (.82, .22, .50), pw=.16, ph=.70)
    body = trunk_+tail
    F2 = Hide(trunk_+tail+legs)
    # scutes: rows of low keels down the back, a double then single crest on the tail
    scutes = []
    pts = curve(tailp, 12)
    for i, z in enumerate(np.linspace(-1.9, 2.55, 12)):
        for j, x in enumerate((.20, .56)):
            if x > .3 and z > 1.9: continue
            P, N = F2.hits([over(x*W, z)]); p = P[0]+N[0]*.03
            scutes.append(B(f"sc{i}_{j}", p, (.20, .25-.05*j, .32), dk, rotate=[-16, 0, 0], mirror="x"))
    path = Path(tailp)
    for i, u in enumerate(np.linspace(.03, .95, 17)):
        p, r, d, up, sd = path.at(u); h = .19+.24*min(1, r/.5); o = .34*r if u < .42 else 0
        for sg in ((1, -1) if o else (0,)):
            q = p+up*(r*.90+h*.22)+sd*sg*o
            scutes.append(T(f"cr{i}{sg}", [(*(q-up*h*.35+d*h*.2), h*.34), (*(q+up*h*.55-d*h*.25), .035)], dk))
    cut = [box("under", [0, 0, -.2], [4.2, 1.45, 6.6], belly, round=.3)]
    bands = []
    for i, u in enumerate((.16, .34, .52, .70, .86)):
        p, r, d, up, sd = path.at(u)
        bands.append(B(f"band{i}", p+up*r*.25, (r*3.2, r*3.2, path.len*.072), band, rotate=R(frame(d, up))))
    flank = [B(f"fl{i}", (1.02*W, 1.05+.08*(i % 2), z), (.6, .72, .24), band, mirror="x", rotate=[18, 0, 0]) for i, z in enumerate((-1.2, -.45, .3, 1.05))]
    skin = [*body, *legs, H("head", skull), H("lower", lower), H("face", [mouth, *teeth, *nostril, *lid]), *scutes,
            paint("belly", trunk_+tail, cut, belly, .012), paint("bands", tail+trunk_[:3], bands+flank, band, .018)]
    name = ("Spectacled caiman walking: small olive-brown crocodilian with a narrow short snout, pale throat and belly, dark banded tail, rows of back scutes."
            if cai else "American alligator walking low: dark grey-black body, broad rounded snout with teeth along the jaw, eyes high on the head, rows of scutes and a long banded tail.")
    return done(name, (1.6 if cai else 3.0)/10.4, skin, [H("eyes", eyes)], wpt((0, .45, .45), at, rot, size), 1.3, setting=("forest",))

@piece("alligator")
def alligator(): return croc(False)
@piece("caiman")
def caiman(): return croc(True)

def lizard_head(c, w=1.0, h=.62, l=1.4, snout=(.52, .36), brow=.0, jaw=None):
    """Wedge head, nose +z from the neck joint: width w, height h, length l."""
    sw, sh = snout
    return [B("skull", (0, .02, l*.32), (w, h, l*.66), c), B("cheek", (w*.22, -h*.10, l*.26), (w*.56, h*.72, l*.54), c, .12, mirror="x"),
            T("snout", [(0, 0, l*.40, h*.42), (0, -h*.06, l*.90-sh*.3, sh*.5)], c, .2), B("tip", (0, -h*.07, l*.84), (sw, sh, l*.34), c, .16),
            B("jaw", (0, -h*.27, l*.47), (w*.70, h*.40, l*.78), jaw or c, .08), B("brow", (w*.33, h*.27, l*.47), (w*.26, h*.26, l*.26), c, .1, mirror="x")]

def mouth_line(shapes, zs, c="#2a1a12", r=.028):
    F = Hide(shapes); return lay("mouth", F, side(), zs, r, .003, c, mirror="x")

@piece("komodo_dragon")
def komodo():
    # 2.5 m
    c, dk, pale, band = "#a8967a", "#6a5844", "#c6b598", "#b88c60"
    trunk_ = [B("hip", (0, 1.45, -1.3), (1.75, 1.50, 2.0), c), B("belly_", (0, 1.38, -.1), (2.05, 1.55, 2.6), c, .5), B("chest", (0, 1.58, 1.15), (1.85, 1.55, 1.95), c, .5),
              T("neck", [(0, 1.75, 1.5, .70), (0, 2.25, 2.35, .50), (0, 2.58, 2.95, .40)], c, .4)]
    tailp = [(0, 1.40, -1.8, .66), (0, .98, -3.0, .50), (.20, .62, -4.1, .38), (.85, .40, -5.0, .29), (1.85, .30, -5.25, .21), (2.75, .34, -4.80, .14), (3.20, .50, -4.15, .065)]
    tail = [T("tail", tailp, c, .35)]
    legs = []
    for sx in (1, -1):
        dz = sx*.2
        legs += sleg(f"leg_f{sx}", sx, (.55, 1.55, 1.35), (1.62, 1.20, 1.0+dz), (1.55, .36, 1.80+dz), .46, c, 22, .80, .12, "#2e261e", toe_c="#6e604e")
        legs += sleg(f"leg_h{sx}", sx, (.55, 1.45, -1.35), (1.68, 1.20, -.80+dz), (1.62, .34, -1.45+dz), .52, c, 35, .82, .125, "#2e261e", toe_c="#6e604e")
    head = lizard_head(c, 1.02, .70, 1.62, snout=(.60, .42), jaw=pale)
    mouth = mouth_line(head, [(1.66, -.14), (1.30, -.17), (.90, -.14), (.55, -.17), (.22, -.10)])
    nose = [B("nostril", (.19, .03, 1.50), (.10, .08, .12), "#2a2018", mirror="x")]
    tongue = [T("tongue", [(0, -.17, 1.52, .065), (0, -.30, 1.90, .06), (0, -.52, 2.10, .055)], "#d8b860"),
              T("fork", [(0, -.52, 2.09, .052), (.09, -.66, 2.20, .045), (.20, -.72, 2.32, .035)], "#d8b860", mirror="x")]
    lid = [T("lid", [(.33, .26, 1.03, .05), (.48, .33, .80, .075), (.50, .22, .55, .05)], dk, .02, mirror="x")]
    ear = [B("ear", (.50, -.05, .16), (.10, .24, .18), "#3a2e24", mirror="x")]
    at, rot = (0, 2.62, 2.88), [7, 0, 0]
    H = lambda n, s: place(n, s, at, rot)
    eyes = eyepair((.43, .17, .80), .24, "#b08030", (.85, .12, .45))
    body = trunk_+tail
    folds = [T(f"fold{i}", [(x, y, z, .10) for x, y, z in ((.0, 1.75+.0, 0), (0, 0, 0))][:0] or [(.66, 2.00, z, .07), (.86, 1.55, z+.05, .085), (.70, 1.0, z+.08, .06)], c, .09, mirror="x") for i, z in enumerate(())]
    dewlap = [T("throat", [(0, 2.20, 3.2, .26), (0, 1.90, 2.55, .34), (0, 1.45, 1.95, .40)], pale, .3)]
    side_fold = [T("side_fold", [(.86, 1.40, 1.1, .09), (1.02, 1.22, .1, .11), (.80, 1.30, -1.0, .08)], c, .07, mirror="x")]
    neck_fold = [T(f"nf{i}", [(0, y+r*.96, z, .045), (r*.93, y+r*.2, z+.04, .055), (r*.62, y-r*.75, z+.08, .04)], dk, .04, mirror="x") for i, (y, z, r) in enumerate(((2.02, 1.98, .56), (2.34, 2.50, .47)))]
    path = Path(tailp)
    bands = []
    for i, u in enumerate((.34, .50, .66, .82)):
        p, r, d, up, sd = path.at(u)
        bands.append(B(f"band{i}", p, (r*3, r*3, path.len*.07), band, rotate=R(frame(d, up))))
    belly = [box("under", [0, .25, .4], [4, 1.5, 4.4], pale, round=.4)]
    skin = [*body, *legs, *dewlap, *side_fold, *neck_fold, H("head", head), H("face", [mouth, *nose, *lid, *ear, *tongue]),
            paint("belly", trunk_+dewlap, belly, pale, .012), paint("bands", tail, bands, band, .014)]
    return done("Komodo dragon standing: heavy grey-brown monitor lizard with a long neck, blunt head, forked yellow tongue, loose skin folds, thick clawed legs and a long tail.",
                2.5/10.3, skin, [H("eyes", eyes)], wpt((0, .35, .55), at, rot, 1), 1.0, setting=("forest",))

@piece("gecko")
def gecko():
    # leopard gecko, 22 cm
    ye, pale, pink, dk = "#fcd460", "#fbf4ea", "#f4beb0", "#44301e"
    trunk_ = [B("hip", (0, 1.22, -1.2), (1.45, 1.10, 1.7), ye), B("belly_", (0, 1.22, -.15), (1.75, 1.20, 2.3), ye, .45), B("chest", (0, 1.30, .9), (1.45, 1.10, 1.6), ye, .45),
              T("neck", [(0, 1.38, 1.3, .52), (0, 1.66, 2.0, .48), (0, 1.84, 2.45, .46)], ye, .35)]
    tailp = [(0, 1.15, -1.8, .36), (0, 1.00, -2.5, .62), (.20, .80, -3.4, .66), (.65, .66, -4.2, .46), (1.25, .55, -4.8, .25), (1.80, .48, -5.05, .08)]
    tail = [T("tail", tailp, ye, .2)]
    legs = []
    for sx in (1, -1):
        dz = sx*.25
        legs += sleg(f"leg_f{sx}", sx, (.45, 1.20, 1.05), (1.45, .80, .85+dz), (1.60, .28, 1.55+dz), .26, ye, 25, .68, .095, pad=.24, toe_c=pink)
        legs += sleg(f"leg_h{sx}", sx, (.45, 1.15, -1.25), (1.55, .90, -.70+dz), (1.65, .28, -1.40+dz), .30, ye, 45, .70, .10, pad=.25, toe_c=pink)
    head = lizard_head(ye, 1.55, .95, 1.75, snout=(.72, .48), jaw=pale)
    mouth = mouth_line(head, [(1.72, -.16), (1.40, -.23), (1.0, -.20), (.62, -.23), (.30, -.13)], c="#9a5a48", r=.032)
    nose = [B("nostril", (.19, .03, 1.69), (.09, .08, .09), dk, mirror="x")]
    ear = [B("ear", (.74, -.04, .20), (.10, .22, .15), dk, mirror="x")]
    at, rot = (0, 1.94, 2.25), [4, 0, 0]
    H = lambda n, s: place(n, s, at, rot, 1.14)
    eyes = [B("rim", (.57, .25, .86), .62, "#f0d060", mirror="x")]+eyepair((.62, .26, .90), .56, "#8c7430", (.80, .18, .55), pw=.34, ph=.82)
    body = trunk_+tail
    belly = [box("under", [0, .30, 0], [3.6, 1.45, 8], pale, round=.4)]
    end = [B("end", (1.3, .6, -4.85), (2.3, 2, 1.9), "#d8c4d0")]
    path = Path(tailp)
    F = Hide(trunk_+tail)
    spots = []
    for i, (x, z, d) in enumerate(((0, -1.6, .36), (.42, -1.1, .30), (-.40, -.75, .38), (.15, -.45, .28), (.55, -.05, .34), (-.55, .10, .28), (-.10, .25, .36), (.30, .75, .30), (-.42, .95, .32), (.05, 1.35, .28), (.42, 1.6, .22), (-.30, 1.95, .24),
                                   (.76, -.60, .24), (-.74, -1.35, .26), (.72, .65, .24), (-.80, -.35, .22))):
        P, N = F.hits([over(x, z)]); spots.append(B(f"s{i}", P[0], d, dk))
    for i, u in enumerate(np.linspace(.20, .92, 14)):
        p, r, d, up, sd = path.at(u)
        for j, a in enumerate((-48, 30) if i % 2 else (-10, 66)):
            q, nn, _, _ = path.surf(u, a); spots.append(B(f"t{i}_{j}", q, r*.52, dk))
    hsp = []
    Fh = Hide(head)
    for i, (x, z, d) in enumerate(((0, .25, .22), (.32, .45, .17), (-.36, .18, .19), (.12, .82, .17), (-.18, 1.12, .15), (.16, 1.38, .13), (-.40, .62, .15), (.50, .15, .16))):
        P, N = Fh.hits([over(x, z)]); hsp.append(B(f"h{i}", P[0], d, dk))
    skin = [*body, *legs, H("head", head), H("face", [mouth, *nose, *ear]), paint("belly", trunk_, belly, pale, .012),
            paint("tail_end", tail, end, "#d8c4d0", .010), paint("spots", trunk_+tail, spots, dk, .022),
            H("headpaint", [paint("hbelly", head[:5], [box("u", [0, -.55, .9], [2.4, .65, 2.4], pale, round=.4)], pale, .008), paint("hspots", head, hsp, dk, .016)])]
    return done("Leopard gecko standing: yellow lizard with black spots, white belly, big head with large eyes, pink padded toes and a fat carrot-shaped tail.",
                .22/9.0, skin, [H("eyes", eyes)], wpt((0, .5, .7), at, rot, 1.14), 1.75, setting=("home",))

@piece("bearded_dragon")
def bearded():
    # 50 cm
    c, dk, pale, spine = "#e2b87e", "#a87c4a", "#f8e8c4", "#fbeccc"
    trunk_ = [B("hip", (0, 1.15, -1.2), (1.80, 1.05, 1.8), c), B("belly_", (0, 1.25, -.15), (2.55, 1.15, 2.6), c, .45), B("chest", (0, 1.72, 1.0), (1.95, 1.35, 1.8), c, .5),
              T("neck", [(0, 1.75, 1.35, .68), (0, 2.55, 2.00, .57), (0, 3.15, 2.25, .52)], c, .4)]
    tailp = [(0, 1.08, -1.8, .55), (0, .70, -2.9, .38), (.35, .42, -3.9, .28), (1.20, .28, -4.55, .20), (2.20, .30, -4.55, .14), (3.0, .55, -4.05, .08), (3.35, .95, -3.55, .045)]
    tail = [T("tail", tailp, c, .3)]
    legs = []
    for sx in (1, -1):
        dz = sx*.22
        legs += sleg(f"leg_f{sx}", sx, (.55, 1.50, 1.20), (1.70, 1.00, .85+dz), (1.75, .28, 1.75+dz), .34, c, 25, .82, .09, "#6a4a2c", toe_c=pale)
        legs += sleg(f"leg_h{sx}", sx, (.60, 1.10, -1.20), (1.95, .95, -.65+dz), (1.85, .26, -1.45+dz), .38, c, 45, .90, .09, "#6a4a2c", toe_c=pale)
    head = lizard_head(c, 1.40, .86, 1.62, snout=(.56, .40), jaw=pale)+[B("jowl", (.42, -.16, .22), (.66, .66, .80), c, .12, mirror="x")]
    beard = [B("beard", (0, -.40, .55), (1.30, .60, 1.25), pale, .15)]
    mouth = mouth_line(head, [(1.60, -.15), (1.28, -.19), (.92, -.15), (.58, -.18), (.28, -.08)])
    nose = [B("nostril", (.17, .05, 1.52), (.09, .08, .1), "#3a2414", mirror="x")]
    ear = [B("ear", (.69, -.02, .25), (.10, .26, .20), "#4a2e1a", mirror="x")]
    Fh = Hide(head+beard)
    spikes = []
    def cone(n, p, q, r, col): spikes.append(T(n, [(*p, r), (*q, .03)], col, mirror="x"))
    for i, (z, y) in enumerate(((.08, .18), (.04, -.06), (.14, -.30), (.36, -.46), (.60, -.54), (.84, -.55), (1.07, -.50))):
        P, N = Fh.hits([side(1)(z, y)]); p, n = P[0], N[0]; d = unit(n+A([0, -.15, -.45]))
        cone(f"bs{i}", p-n*.06, p+d*(.34-.02*i), .10, spine)
    for i, (x, z) in enumerate(((.55, .15), (.62, .45))):
        P, N = Fh.hits([over(x, z)]); cone(f"ts{i}", P[0]-N[0]*.05, P[0]+unit(N[0]+A([.2, 0, -.5]))*.25, .085, dk)
    at, rot = (0, 3.28, 2.05), [3, 0, 0]
    H = lambda n, s: place(n, s, at, rot)
    eyes = [B("rim", (.54, .18, .78), .40, "#e8c880", mirror="x")]+eyepair((.57, .19, .80), .35, "#a86818", (.84, .15, .48))
    lid = [T("lid", [(.45, .30, 1.04, .05), (.62, .42, .80, .08), (.62, .32, .54, .05)], c, .03, mirror="x")]
    fringe = []
    for i, z in enumerate(np.linspace(-1.55, .95, 8)):
        P, N = Hide(trunk_).hits([side(1)(z, 1.30)]); p, n = P[0], N[0]
        fringe.append(T(f"fr{i}", [(*(p-n*.08), .14), (*(p+unit(n+A([0, -.05, -.4]))*.30), .03)], spine, mirror="x"))
    path = Path(tailp)
    bands = []
    for i, u in enumerate((.14, .29, .44, .59, .74, .88)):
        p, r, d, up, sd = path.at(u); bands.append(B(f"band{i}", p, (r*3, r*3, path.len*.055), dk, rotate=R(frame(d, up))))
    sad = [B(f"sad{i}", (.45, 2.0, z), (.62, 1.3, .48), dk, mirror="x") for i, z in enumerate((-1.25, -.40, .45))]
    belly = [box("under", [0, .35, 0], [4, 1.35, 7], pale, round=.4)]
    skin = [*trunk_, *tail, *legs, H("head", head), H("beard", beard), H("spikes", spikes), H("face", [mouth, *nose, *ear, *lid]), *fringe,
            paint("belly", trunk_, belly, pale, .012), paint("bands", tail+trunk_[:3], bands+sad, dk, .016)]
    return done("Bearded dragon with head raised: sandy tan lizard with a flat wide body, triangular head ringed by a spiny beard, a fringe of spines down each side and a banded tail.",
                .50/9.4, skin, [H("eyes", eyes)], wpt((0, .45, .6), at, rot, 1), 1.4, setting=("home",))

@piece("salamander")
def salamander():
    # spotted salamander, 20 cm
    c, ye, bl = "#403c4c", "#fccc30", "#625c6c"
    trunk_ = [B("hip", (0, .92, -1.3), (1.40, .98, 1.8), c), B("belly_", (0, .95, -.1), (1.55, 1.05, 2.5), c, .5), B("chest", (0, .98, 1.1), (1.38, 1.00, 1.8), c, .5),
              T("neck", [(0, 1.00, 1.5, .52), (0, 1.08, 2.2, .50), (0, 1.12, 2.6, .50)], c, .3)]
    tailp = [(0, .90, -1.9, .56), (-.20, .70, -3.0, .46), (-.20, .52, -4.1, .36), (.45, .40, -4.95, .29), (1.45, .32, -5.1, .22), (2.20, .28, -4.5, .15), (2.40, .26, -3.8, .08)]
    tail = [T("tail", tailp, c, .35)]
    legs = []
    for sx in (1, -1):
        dz = sx*.25
        legs += sleg(f"leg_f{sx}", sx, (.45, .95, 1.20), (1.35, .72, .95+dz), (1.50, .25, 1.55+dz), .28, c, 30, .55, .11, angs=((-55, .8), (-18, 1), (20, 1.05), (58, .8)))
        legs += sleg(f"leg_h{sx}", sx, (.45, .92, -1.35), (1.42, .75, -1.00+dz), (1.52, .25, -1.55+dz), .30, c, 50, .58, .11, angs=((-68, .7), (-34, .95), (0, 1.1), (34, .95), (66, .7)))
    head = [B("skull", (0, .02, .42), (1.40, .68, 1.30), c), B("cheek", (.30, -.05, .32), (.80, .58, .90), c, .15, mirror="x"), B("tip", (0, -.04, .92), (1.02, .50, .72), c, .25),
            B("jaw", (0, -.20, .60), (1.10, .30, 1.25), bl, .08), B("socket", (.42, .24, .74), (.44, .36, .46), c, .12, mirror="x")]
    mouth = mouth_line(head, [(1.28, -.12), (1.05, -.16), (.75, -.14), (.45, -.15), (.18, -.07)], c="#0e0c10")
    nose = [B("nostril", (.17, .07, 1.25), (.08, .07, .08), "#0e0c10", mirror="x")]
    at, rot = (0, 1.14, 2.45), [2, 0, 0]
    H = lambda n, s: place(n, s, at, rot)
    eyes = eyepair((.50, .30, .80), .34, "#1c140e", (.75, .50, .45), pw=.55, ph=.55)
    F = Hide(trunk_+tail+legs)
    spots = []
    for i, z in enumerate(np.linspace(-1.75, 2.25, 9)):
        for sx in (1, -1):
            x = sx*(.34+.14*((i+(sx > 0)) % 2)); P, N = F.hits([over(x, z+.14*sx)]); spots.append(B(f"s{i}_{sx}", P[0], (.30, .34, .40), ye))
    path = Path(tailp)
    for i, u in enumerate(np.linspace(.16, .84, 8)):
        q, nn, d, r = path.surf(u, 34 if i % 2 else -34); spots.append(B(f"t{i}", q, r*.70, ye))
    for i, (x, z) in enumerate(((1.0, 1.05), (-1.0, 1.05), (1.05, -1.2), (-1.05, -1.2), (1.40, 1.05), (-1.45, -.95))):
        P, N = F.hits([over(x, z)]); spots.append(B(f"l{i}", P[0], .24, ye))
    Fh = Hide(head)
    hsp = []
    for i, (x, z) in enumerate(((.20, .20), (-.28, .45), (-.46, .18), (.48, .28))):
        P, N = Fh.hits([over(x, z)]); hsp.append(B(f"h{i}", P[0], .22, ye))
    under = [box("under", [0, .20, 0], [3.4, .95, 6], bl, round=.4)]
    skin = [*trunk_, *tail, *legs, H("head", head), H("face", [mouth, *nose]), paint("under", trunk_, under, bl, .008),
            paint("spots", trunk_+tail+legs, spots, ye, .02), H("hsp", [paint("hspots", head, hsp, ye, .018)])]
    return done("Spotted salamander walking: smooth blue-black body with two rows of yellow spots, broad rounded head, short splayed legs and a long curled tail.",
                .20/9.4, skin, [H("eyes", eyes)], wpt((0, .4, .6), at, rot, 1), 1.4)

@piece("axolotl")
def axolotl():
    # 25 cm
    c, fin, gill, red = "#fcd2d2", "#f6c0c6", "#ee7286", "#d8546e"
    trunk_ = [B("hip", (0, .95, -1.0), (1.35, 1.10, 1.8), c), B("belly_", (0, 1.00, .1), (1.75, 1.20, 2.6), c, .5), B("chest", (0, 1.05, 1.25), (1.55, 1.10, 1.6), c, .5),
              T("neck", [(0, 1.08, 1.5, .60), (0, 1.14, 2.3, .66)], c, .35)]
    tailp = [(0, .95, -1.5, .55), (0, .88, -2.6, .42), (.15, .84, -3.7, .28), (.45, .82, -4.6, .16), (.80, .80, -5.2, .07)]
    tail = [T("tail", tailp, c, .35)]
    fins = [T("fin_top", [(0, 1.45, -.4, .09), (0, 1.60, -1.7, .12), (0, 1.55, -2.8, .12), (.15, 1.38, -3.8, .11), (.45, 1.14, -4.65, .09), (.80, .86, -5.2, .05)], fin, .06)]
    web = [B("web0", (0, 1.25, -2.0), (.20, .85, 1.5), fin, .2), B("web1", (.06, 1.14, -3.05), (.18, .70, 1.4), fin, .2, rotate=[0, -7, 0]), B("web2", (.25, 1.02, -4.0), (.17, .50, 1.3), fin, .15, rotate=[0, -18, 0]),
           B("web3", (.55, .90, -4.75), (.15, .30, .95), fin, .1, rotate=[0, -28, 0]), B("web_b0", (0, .55, -2.4), (.18, .50, 1.6), fin, .15), B("web_b1", (.15, .60, -3.6), (.16, .40, 1.3), fin, .12, rotate=[0, -12, 0])]
    legs = []
    for sx in (1, -1):
        dz = sx*.2
        legs += sleg(f"leg_f{sx}", sx, (.50, .95, 1.35), (1.30, .68, 1.30+dz), (1.55, .24, 1.90+dz), .23, c, 30, .62, .09, angs=((-55, .8), (-18, 1), (22, 1.05), (62, .75)))
        legs += sleg(f"leg_h{sx}", sx, (.50, .90, -1.05), (1.35, .70, -.85+dz), (1.55, .24, -1.30+dz), .25, c, 60, .64, .09)
    head = [B("skull", (0, .02, .55), (2.10, 1.00, 1.55), c), B("cheek", (.50, -.04, .42), (1.15, .86, 1.15), c, .2, mirror="x"), B("tip", (0, -.08, 1.05), (1.60, .72, .95), c, .3),
            B("socket", (.62, .20, 1.10), (.34, .34, .34), c, .15, mirror="x")]
    Fh = Hide(head)
    mouth = lay("mouth", Fh, front, [(-.62, -.16), (-.40, -.26), (0, -.30), (.40, -.26), (.62, -.16)], [.024, .032, .032, .032, .024], .004, "#9a4a58")
    nose = [B("nostril", (.17, .05, 1.52), (.07, .06, .07), "#9a4a58", mirror="x")]
    at, rot = (0, 1.16, 2.0), [0, 0, 0]
    H = lambda n, s: place(n, s, at, rot)
    P, N = Fh.hits([front(.66, .10)]); eyes = eyepair(P[0]-N[0]*.05, .24, "#20161a", unit(N[0]+A([0, 0, .5])), pw=.5, ph=.5)
    gills = []
    for k, (root, mid, tip) in enumerate((((.82, .28, .34), (1.35, .86, .18), (1.55, 1.50, -.02)), ((.92, .12, .20), (1.66, .42, -.06), (2.15, .72, -.42)), ((.90, -.10, .12), (1.55, -.10, -.22), (2.05, -.08, -.72)))):
        gills.append(T(f"stalk{k}", [(*root, .19), (*mid, .12), (*tip, .06)], gill, .06, mirror="x"))
        path = Path([(*root, .19), (*mid, .12), (*tip, .06)])
        for i, u in enumerate((.34, .50, .66, .82, .94)):
            p, r, d, up, sd = path.at(u)
            v = unit(A([0, -1, -.5]) if k else A([1, -.3, -.5])); v = unit(v-d*(v@d))
            for j, s in enumerate((1, -.55)):
                e = p+v*s*(.36-.12*u)+d*.16
                gills.append(T(f"frond{k}_{i}_{j}", [(*p, .10), (*e, .068)], red, mirror="x"))
    stripe = [T("back_line", [(0, 1.60, .9, .03), (0, 1.62, -.3, .03)], fin, .05)]
    skin = [*trunk_, *tail, *fins, *web, *legs, H("head", head), H("gills", gills), H("face", [mouth, *nose])]
    return done("Axolotl: pale pink salamander with a broad flat smiling head, three feathery red gills on each side, small eyes, little legs with slim toes and a finned tail.",
                .25/8.8, skin, [H("eyes", eyes)], wpt((0, .5, .7), at, rot, 1), 2.1, setting=("home",))

# ------------------------------------------------------------------ frogs and toads
def frog(c, belly, o):
    """Sitting frog, snout to rump about 9. o: girth, head height and width, leg thickness, toe colour and pads."""
    g = o.get("girth", 1.0); lr = o.get("leg", 1.0); hw = o.get("hw", 1.0); hy = o.get("hy", 0); toe = o.get("toe", c); limb = o.get("limb", c); thigh = o.get("thigh", limb)
    trunk_ = [B("rump", (0, 2.3+hy*.3, -2.2), (3.9*g, 3.3*g, 4.4), c, rotate=[-28, 0, 0]), B("mid", (0, 3.25+hy*.6, -.5), (5.2*g, 3.9*g, 4.8), c, .9, rotate=[-26, 0, 0]),
              B("chest", (0, 3.55+hy, 1.2), (4.8*g, 3.6*g, 3.4), c, .9)]
    head = [B("head_back", (0, 4.55+hy, 2.0), (5.5*hw, 3.05, 3.8), c, .5), B("head_front", (0, 4.50+hy, 3.35), (4.7*hw, 2.45, 3.2), c, .5),
            B("snout", (0, 4.55+hy, 4.35), (3.0*hw, 1.75, 1.9), c, .45), B("jaw", (0, 3.85+hy, 2.9), (4.7*hw, 1.65, 3.6), c, .25)]
    ed = o.get("eye", 1.7); ex, ey, ez = 1.75*hw, 5.75+hy+o.get("eup", 0), 2.55
    sockets_ = [B("socket", (ex*.95, ey-.15, ez-.12), ed*1.28, c, .45, mirror="x")]
    out = unit(o.get("look", (.78, .20, .58)))
    E = A([ex, ey, ez])+out*ed*.30
    eyes = eyepair(E, ed, o["iris"], out, pw=o.get("pw", .62), ph=o.get("ph", .40))
    lid = [torus("lid", R(E+out*ed*.20), ed*.45, ed*.09, o.get("lid", c), mirror="x", rotate=R(frame(out, (0, 1, 0))))] if False else []
    body = trunk_+head+sockets_
    Fh = Hide(body)
    mouth = lay("mouth", Fh, side(), [(5.3, 4.12+hy), (4.6, 3.96+hy), (3.6, 3.95+hy), (2.6, 3.98+hy), (1.55, 4.12+hy)], [.085, .095, .095, .095, .075], .015, o.get("lip", "#2a2414"), mirror="x")
    lipf = lay("mouthfront", Fh, front, [(-1.0, 4.08+hy), (0, 4.14+hy), (1.0, 4.08+hy)], .085, .012, o.get("lip", "#2a2414"))
    nose = [B("nostril", (.55*hw, 5.02+hy, 5.0), (.26, .20, .24), o.get("lip", "#2a2414"), mirror="x")]
    Fn = Fh.hits([front(.55*hw, 4.95+hy)])[0][0]; nose[0]["at"] = R(Fn)
    legs = []
    for sx in (1, -1):
        m = lambda x, y, z: (x*sx, y, z)
        n = f"{'r' if sx > 0 else 'l'}"
        hip, knee, heel, ball_ = m(1.5*g, 2.1, -2.7), m(4.0*g+.2, 2.55, -.55), m(2.85*g+.3, 1.0, -3.35), m(3.9*g+.3, .50, -1.35)
        legs += [T("thigh"+n, [(*hip, 1.25*lr), (*m((1.5*g+4.0*g+.2)/2, 2.55, -1.5), 1.28*lr), (*knee, .82*lr)], thigh, .35),
                 T("shin"+n, [(*knee, .80*lr), (*m(3.75*g+.2, 1.65, -2.1), .86*lr), (*heel, .52*lr)], limb, .15),
                 T("tarsus"+n, [(*heel, .55*lr), (*m(3.5*g+.35, .60, -2.3), .50*lr), (*ball_, .40*lr)], limb, .15)]
        legs += digits("htoe"+n, ball_, 25*sx, 2.5, o.get("tr", .22), toe, [(a*sx, l) for a, l in ((-40, .72), (-12, .95), (16, 1.1), (50, .8))], o.get("pad"))
        sh, el, wr = m(1.9*g, 3.3+hy, 1.2), m(2.85*g+.25, 1.95+hy*.5, 1.0), m(2.55*g+.25, .55, 2.55)
        legs += [T("arm"+n, [(*sh, .95*lr), (*m((1.9*g+2.85*g+.25)/2+.1, 2.6+hy*.7, 1.05), .80*lr), (*el, .60*lr)], limb, .35),
                 T("fore"+n, [(*el, .62*lr), (*m(2.85*g+.2, 1.15+hy*.2, 1.75), .56*lr), (*wr, .40*lr)], limb, .15)]
        legs += digits("ftoe"+n, wr, 10*sx, 1.75, o.get("tr", .22), toe, [(a*sx, l) for a, l in ((-58, .75), (-20, 1), (20, 1.05), (62, .85))], o.get("pad"))
    cut = [B("bib", (0, 2.7+hy, 3.4), (4.6*hw, 3.0, 4.6), belly), B("under", (0, .9+hy, .2), (3.9*g, 3.2, 6.0), belly)]
    under = paint("belly", trunk_+head, cut, belly, .025) if belly else None
    return body, legs, [mouth, lipf, *nose], eyes, under, (0, 6.0+hy, 2.6)

def surface_balls(body, pts, d, c, sink=0):
    F = Hide(body); out = []
    for i, (x, z, k) in enumerate(pts):
        P, N = F.hits([over(x, z)]); out.append(B(f"w{i}", P[0]-N[0]*d*k*sink, d*k, c, mirror="x" if x else None))
    return out
def rays(body, lst, c, prefix="m"):
    "cutter balls where rays from over (x, z) or side (z, y) meet the body"
    F = Hide(body); out = []
    for i, (kind, a, b, d) in enumerate(lst):
        v = over if kind == "o" else side(1); P, N = F.hits([v(a, b)]); out.append(B(f"{prefix}{i}", P[0], d, c, mirror="x" if (kind == "s" or a) else None))
    return out

@piece("toad")
def toad():
    # common toad 10 cm
    c, dk, pale, wart = "#b48c5c", "#6e4e2e", "#eed9ac", "#c49c6c"
    body, legs, face, eyes, under, hp = frog(c, pale, dict(girth=1.10, hw=1.02, hy=-.15, leg=1.02, eye=1.55, iris="#c87a20", pw=.66, ph=.34, tr=.25, eup=-.15))
    gl = [B("gland", (1.95, 5.15, .85), (1.25, .95, 2.4), wart, .2, rotate=[-18, 12, 0], mirror="x")]
    ridge = [T("ridge", [(1.55, 6.2, 2.1, .25), (1.35, 6.1, 3.4, .22), (.9, 5.55, 4.5, .15)], wart, .2, mirror="x")]
    bl = rays(body, [("o", .9, .2, 1.3), ("o", 1.7, -1.3, 1.1), ("o", .5, -2.2, 1.2), ("o", 0, -.9, .9), ("o", 2.2, .1, 1.0), ("s", -.4, 3.7, 1.2), ("s", -2.4, 2.9, 1.0)], dk)
    for sx in (1, -1):
        bl += [B(f"lg{sx}{i}", (sx*x, y, z), (2.6, 2.6, .75), dk, rotate=[0, sx*38, 0]) for i, (x, y, z) in enumerate(((3.0, 2.6, -1.3), (3.9, 1.8, -2.1), (3.0, 1.9, 1.6)))]
    warts = surface_balls(body+gl, [(.55, .9, 1.0), (1.45, .35, 1.25), (.75, -.55, 1.15), (1.85, -.55, .9), (.35, -1.5, 1.0), (1.35, -1.75, 1.2), (.7, -2.8, .9), (1.6, -2.6, .8), (2.3, -1.2, .75), (0, -3.1, .9), (.3, 1.7, .7), (2.35, .55, .7)], .66, wart, sink=.22)
    skin = [*body, *gl, *ridge, *legs, *face, under, paint("blotch", body+legs, bl, dk, .02), grp("warts", warts)]
    return done("Common toad sitting: squat warty brown toad with big copper eyes, ridged brows, swollen glands behind the head, pale belly and dark blotches.",
                .10/10.2, skin, eyes, hp, 5.3, setting=("garden",))

@piece("tree_frog")
def tree_frog():
    # red-eyed tree frog 6 cm
    g, pale, og, blue, ye = "#86da34", "#fbf6dc", "#fc9a28", "#3878dc", "#e8e870"
    body, legs, face, eyes, under, hp = frog(g, pale, dict(girth=.80, hw=.96, hy=.25, leg=.70, toe=og, pad=.82, tr=.20, eye=2.15, iris="#e02818", pw=.26, ph=.68, lip="#3c6414", look=(.74, .22, .64), eup=.05))
    flank = rays(body, [("s", -.3, 3.0, 2.3), ("s", -1.7, 2.7, 1.9), ("s", .9, 2.9, 1.7)], blue)
    Fb = Hide(body)
    bars = [lay(f"bar{i}", Fb, side(), [(z+.25, 3.55), (z, 2.9), (z-.15, 2.25)], [.11, .15, .09], .05, "#f2e8b0", mirror="x") for i, z in enumerate((-1.5, -.65, .2))]
    line = lay("flankline", Fb, side(), [(1.5, 3.85), (.3, 3.95), (-1.0, 3.55), (-2.4, 3.0)], [.14, .17, .17, .12], .03, ye, mirror="x")
    thighs = [B(f"bt{sx}", (sx*2.6, 1.7, -1.7), (2.6, 2.0, 2.4), blue) for sx in (1, -1)]
    skin = [*body, *legs, *face, under, paint("flank", body, flank, blue, .045), *bars, line, paint("inner", [x for x in legs if x["name"].startswith("thigh")], thighs, blue, .02)]
    return done("Red-eyed tree frog sitting: slim bright green frog with huge red eyes and slit pupils, blue flanks with pale bars, orange feet with round toe pads.",
                .06/10.2, skin, eyes, hp, 5.0, setting=("forest",))

@piece("poison_dart_frog")
def dart():
    # blue poison dart frog 4 cm
    bl, dk, leg = "#3286f8", "#121830", "#3a6ce0"
    body, legs, face, eyes, under, hp = frog(bl, None, dict(girth=.82, hw=.80, hy=.45, leg=.68, limb=leg, toe=leg, pad=.62, tr=.18, eye=1.45, iris="#15121a", pw=.6, ph=.6, lip="#0c1030"))
    spots = rays(body, [("o", .85, 3.0, .85), ("o", 0, 1.6, 1.15), ("o", 1.35, .6, 1.0), ("o", .35, -.3, .95), ("o", 1.2, -1.3, 1.15), ("o", 0, -2.1, .8), ("o", .9, -2.9, .7), ("s", .7, 4.6, .85), ("s", -.7, 3.4, .75), ("s", -2.1, 3.1, .65)], dk)
    spots += [B(f"lg{i}", p, d, dk, mirror="x") for i, (p, d) in enumerate((((3.3, 3.5, -1.1), .95), ((3.8, 2.7, -2.0), .7), ((2.8, 3.4, -1.9), .65), ((2.9, 2.6, 1.3), .5)))]
    skin = [*body, *legs, *face, paint("spots", body+legs, spots, dk, .03)]
    return done("Blue poison dart frog sitting: tiny slim vivid blue frog with round black spots, black eyes, darker blue legs and round toe tips.",
                .04/10.2, skin, eyes, hp, 4.4, setting=("forest",))

@piece("bullfrog")
def bullfrog():
    # American bullfrog, 18 cm sitting
    g, dk, pale, ol = "#94a440", "#566428", "#f4e8aa", "#a8a248"
    body, legs, face, eyes, under, hp = frog(g, pale, dict(girth=1.14, hw=1.10, hy=-.1, leg=1.08, limb=ol, toe="#b0a058", tr=.27, eye=1.65, iris="#d8b428", pw=.70, ph=.34, lip="#2c3010", eup=-.1))
    Fb = Hide(body)
    P, N = Fb.hits([side(1)(1.35, 5.0)]); n = N[0]; rot = R(frame(n, (0, 1, 0)))
    drum = [B("drum_rim", P[0]-n*.14, (1.55, 1.55, .50), dk, rotate=rot, mirror="x"), B("drum", P[0]-n*.04, (1.10, 1.10, .50), "#a08c48", rotate=rot, mirror="x")]
    ridge = [T("ridge", [(1.9, 6.05, 1.8, .20), (2.25, 5.95, .7, .24), (2.15, 4.9, -.7, .17)], ol, .2, mirror="x")]
    bl = rays(body, [("o", .7, -.6, 1.25), ("o", 1.5, -1.9, 1.1), ("o", .3, -2.6, .9), ("o", 1.4, .2, 1.0), ("s", -.6, 3.9, 1.1), ("s", -2.6, 3.0, .9)], dk)
    bl += [B(f"lg{sx}{i}", (sx*x, y, z), (3.0, 3.0, .62), dk, rotate=[0, sx*40, 0]) for sx in (1, -1) for i, (x, y, z) in enumerate(((3.2, 2.6, -1.4), (3.9, 2.4, -.6), (3.9, 1.6, -2.6), (3.1, 1.8, 1.6)))]
    skin = [*body, *ridge, *legs, *face, under, paint("blotch", body+legs, bl, dk, .02), *drum]
    return done("American bullfrog sitting: large heavy olive-green frog with a very wide mouth, golden eyes, round ear drums behind them, pale throat and banded legs.",
                .18/10.6, skin, eyes, hp, 6.0, setting=("garden",))

run(__file__)
