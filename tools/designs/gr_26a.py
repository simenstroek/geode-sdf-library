"""Grow sheet 26, rows 1-2: small mammals, a red panda, a black bear, four cats and four canids. python tools/designs/gr_26a.py [id ...]
Design units are free per animal; K (metres per unit) gives life size. The animal faces +z."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from animal_kit import patches
from beasts import Hide, A, curve, frame, unit, look, side, front
from he01 import R
from ev2_b36 import B, T, M, eye, paw, pointed_ear, legs, surface, body_rays
from gr_16a import done, dhead, cface, chead
OUT.clear()

WOODS = ("forest",)

# ------------------------------------------------------------------ helpers
def rear(n, at, rot, w, h, c, inner, deep=.34, blend=.1, cup=.72, mirror="x"):
    "round ear: a thin oval bowl standing on the head"
    k = [B("shell", (0, h*.42, 0), (w, h, w*deep), c), B("cup", (0, h*.47, w*deep*.52), (w*cup, h*cup, w*deep*.9), inner, .03, mode="sub")]
    return grp(n, k, at=R(at), rotate=list(rot), blend=blend, mirror=mirror)

def foot(n, x, z, L, w, c, spread=.30, y=0):
    "rodent hind or front foot lying on the ground: heel pad and four long toes"
    out = [M(n+"_pad", (x, y+w*.34, z-w*.2), (x, y+w*.28, z+L*.45), w, w*.62, c, .05, long=1.3)]
    for i, dx in enumerate((-1.5, -.5, .5, 1.5)):
        out.append(T(f"{n}_t{i}", [(x+dx*w*.18, y+w*.27, z+L*.3, w*.17), (x+dx*w*spread, y+w*.14, z+L-abs(dx)*L*.10, w*.13)], c, .04))
    return out

def hand(n, at, d, w, c, L=None):
    "small raised hand: a palm and three fingers hanging along d"
    at, d = A(at), unit(d); L = L or w*1.3
    out = [B(n+"_palm", at, (w, w*.85, w*.9), c, .05)]
    for i, dx in enumerate((-.3, 0, .3)):
        a = at+A([dx*w, 0, 0]); out.append(T(f"{n}_f{i}", [(*a, w*.2), (*(a+d*L+A([dx*w*.4, 0, 0])), w*.12)], c, .04))
    return out

def whisk(P, x, y, z, l, r, c="#f1ebdd", n=3):
    return [rod(f"wh{i}", tuple(P(x, y-.04*i, z)), tuple(P(x+l, y+.22*l-.24*l*i, z-.30*l)), r, c, mirror="x") for i in range(n)]

def claws(n, x, z, w, c, y=0, long=1.0):
    return [T(f"{n}_c{i}", [(x+dx*w, y+.24*w, z+.56*w-abs(dx)*.2*w, .12*w), (x+dx*w*1.1, y+.06*w, z+(.56+.30*long)*w-abs(dx)*.22*w, .075*w)], c) for i, dx in enumerate((-.31, 0, .31))]

def sp(pre, coat, shapes, c, only=None, rise=.02, blend=0):
    return patches(pre, coat, shapes, c, rise, only=only, blend=blend)

def lay_on(skin, pts, r, c, n, lift=.2, mir="x", rays=None):
    "stripe lying on the skin along the points that the rays (side views: z, y) hit"
    q, nn = Hide(skin).hits([(side(1) if rays is None else rays)(*p) for p in pts])
    w = r if isinstance(r, list) else [r]*len(pts)
    return T(n, [(*(a+b*ri*lift), ri) for a, b, ri in zip(q, nn, w)], c, mirror=mir)

def tailrings(n, pts, us, d, th, c, tail_shapes, rise=.03):
    pt = curve(pts, 30); out = []
    for i, u in enumerate(us):
        j = min(int(u*(len(pt)-1)), len(pt)-2); v = unit(pt[j+1][:3]-pt[j][:3])
        out.append(B(f"r{i}", pt[j][:3], (d, d, th[i] if isinstance(th, (list, tuple)) else th), c, rotate=R(frame(v, (1, 0, 0)))))
    return patches(n, tail_shapes, out, c, rise, blend=0)

# ------------------------------------------------------------------ porcupine
@piece("porcupine")
def porcupine():
    # 80 cm long with quills, 45 cm high; low heavy body, blunt nose, short legs
    br, dk, face_c, cream = "#7d6656", "#54423a", "#8b7263", "#efe5cc"
    core = [B("body_back", (0, 3.0, -.7), (3.4, 3.4, 5.4), dk), B("body_chest", (0, 2.6, 1.0), (2.8, 2.7, 3.0), br, .7), B("body_hip", (0, 2.6, -2.2), (3.1, 3.0, 2.8), dk, .6),
            T("body_neck", [(0, 2.9, 1.8, 1.05), (0, 2.75, 2.75, .85)], br, .5)]
    hc = A([0, 2.75, 3.15]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (1.95, 1.85, 2.1), face_c, .4), B("head_cheek", P(.42, -.35, .2), (1.05, 1.05, 1.3), face_c, .35, mirror="x"),
            T("head_muzzle", [(*P(0, -.12, .5), .72), (*P(0, -.50, 1.35), .46)], face_c, .3), B("head_chin", P(0, -.82, .9), (.75, .45, .9), face_c, .15)]
    limbs, paws, horn = [], [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .3*sx
        limbs += [T(f"leg_f{n}", [(sx*1.0, 2.3, 1.5, .70), (sx*1.15, 1.1, 1.6+dz*.5, .48), (sx*1.15, .38, 1.9+dz, .40)], dk, .3),
                  T(f"leg_h{n}", [(sx*1.05, 2.4, -2.0, .95), (sx*1.30, 1.2, -1.5-dz*.5, .58), (sx*1.30, .38, -1.6-dz, .40)], dk, .3)]
        for m, x, z in (("f", sx*1.17, 2.15+dz), ("h", sx*1.32, -1.35-dz)):
            paws += paw(f"paw_{m}{n}", x, z, .90, dk); horn += claws(f"{m}{n}", x, z, .90, "#c9b59a", long=1.2)
    ears = rear("head_ear", P(.70, .62, -.35), (-10, 30, -28), .62, .72, br, "#4a352c")
    eyes = eye(head, hc, 40, 12, .17, "#1c100a", rim="#3a2a22", sink=.45)
    nose = [B("nose", P(0, -.33, 1.76), (.58, .40, .34), "#2c1e1a", .03), B("nostril", P(.14, -.36, 1.92), (.13, .11, .08), "#0e0a08", mirror="x"),
            T("mouth", [(*P(0, -.60, 1.72), .045), (*P(.22, -.72, 1.52), .04)], "#2c1e1a", mirror="x")]
    wh = [rod(f"wh{i}", tuple(P(.30, -.52, 1.45)), tuple(P(1.35, -.45-.30*i, 1.1)), .035, "#d8ccb4", mirror="x") for i in range(2)]
    # quills: one tapered form, a dark shaft with a cream tip, laid back over the rump
    rng = np.random.default_rng(4); skin = core; rays = []
    for z in np.linspace(-3.6, 2.0, 16):
        for y in np.linspace(2.0, 4.6, 9): rays += [(A([5, y, z]), A([-1., 0, 0]), 0)]
        for x in np.linspace(0, 1.6, 6): rays.append((A([x, 9., z]), A([0, -1., 0])))
    for y in np.linspace(1.9, 4.2, 6):
        for x in np.linspace(0, 1.4, 4): rays.append((A([x, y, -9.]), A([0, 0, 1.])))
    pts = surface(skin, rays, lambda p: .46, [], lambda p: p[1] > 1.7 and p[0] > -.05 and not (p[2] > 1.4 and p[1] < 3.5), rng)
    quills, tips, forms = [], [], 0
    for i, (p, n) in enumerate(pts):
        forms += 2 if p[0] > .25 else 1
        if forms > 196: break
        back = A([0, .18, -1.]); d = unit(n*(.55 if p[2] < 1 else .35)+back*.85+rng.uniform(-.12, .12, 3))
        L = 1.55+rng.uniform(-.25, .45)+(.25 if p[2] < -.5 else 0)-(.55 if p[2] > .8 else 0)
        nn = unit(np.cross(d, (1, 0, 0))); rot_ = R(frame(nn, d)); b = p-n*.12; mir = "x" if p[0] > .25 else None
        col = ("#4a3a32", "#63503f", "#86705a")[i % 3]
        quills.append(lathe(f"q{i}", R(b), [[.15, 0], [.09, round(L*.66, 3)]], col, rotate=rot_, mirror=mir))
        tips.append(lathe(f"qt{i}", R(b+d*L*.63), [[.098, 0], [.045, round(L*.45, 3)]], cream if i % 4 else "#c9b594", rotate=rot_, mirror=mir))
    tail = [T("tail", [(0, 2.5, -3.0, .85), (0, 1.5, -3.9, .45), (0, .8, -4.3, .16)], dk, .3)]
    about, out, tg = done("Porcupine standing low on short legs: blunt brown face, small round ears, a thick coat of cream-tipped quills swept back over the body and tail.",
                .085, core+head, [*core, *limbs, *head, ears, *tail, *paws], P(0, .7, 0), 1.95, skin=nose, eyes=eyes, horn=horn, setting=WOODS,
                extra=[("Horn_quills", "horn", [*quills, *tips], .5)])
    for l in out: l["shapes"][0]["children"][0]["at"][2] = round(l["shapes"][0]["children"][0]["at"][2]+.7, 4)
    return about, out, tg

# ------------------------------------------------------------------ chinchilla
@piece("chinchilla")
def chinchilla():
    # 18 cm to the ear tips: a round grey ball, huge round ears, curled bushy tail
    g, dk, wh, pk = "#b4b5ba", "#7e7f88", "#efeeea", "#d5aaa6"
    core = [B("body_hip", (0, 2.55, -1.0), (4.0, 4.0, 4.1), g), B("body_chest", (0, 2.45, .5), (3.2, 3.1, 2.8), g, .8)]
    hc = A([0, 3.95, 1.55]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.9, 2.65, 2.6), g, .45), B("head_cheek", P(.62, -.42, .25), (1.65, 1.5, 1.7), g, .5, mirror="x"),
            T("head_muzzle", [(*P(0, -.25, .7), .80), (*P(0, -.55, 1.38), .43)], g, .35), B("head_lip", P(.2, -.72, 1.42), (.55, .46, .5), wh, .1, mirror="x")]
    limbs, paws = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.85, 2.0, 1.0, .60), (sx*.80, .95, 1.55+.15*sx, .34), (sx*.82, .30, 1.80+.2*sx, .26)], wh, .3),
                  M(f"leg_th{n}", (sx*1.25, 2.9, -1.45), (sx*1.65, 1.0, -.55), 1.5, 2.5, g, .4, long=1.2),
                  T(f"leg_h{n}", [(sx*1.55, .75, -1.3, .52), (sx*1.65, .35, -.55, .34)], g, .2)]
        paws += foot(f"paw_f{n}", sx*.82, 1.75+.2*sx, .80, .55, "#eadbd2")
        paws += foot(f"paw_h{n}", sx*1.68, -.65, 1.25, .62, "#eadbd2")
    ears = rear("head_ear", P(.90, .82, -.25), (-8, 20, -27), 1.85, 2.45, g, pk, deep=.26, blend=.14, cup=.80)
    tp = [(0, 1.5, -2.8, .55), (0, 1.3, -3.9, .80), (0, 2.6, -4.55, .95), (0, 4.0, -4.1, .80), (0, 4.4, -3.25, .30)]
    tail = [T("tail", tp, g, .2)]
    eyes = eye(head, hc, 40, 6, .36, "#140c0a", pupil="#060404", rim="#e8e6e0", sink=.5)
    face = cface(head, hc, 1.0, 1.3, -.50, nose_c="#c58a8a", line="#6a5052")
    belly = sp("belly", core+limbs+head, [B("b", (0, 1.0, 1.0), (3.4, 2.8, 3.8), wh), B("t", (0, 2.2, 2.6), (2.0, 2.4, 1.6), wh), B("j", P(0, -1.15, .9), (2.0, 1.1, 1.8), wh)], wh, only=["body_", "head_", "leg_f"], rise=.03, blend=.3)
    back = sp("back", core+head, [B("b", (0, 4.9, -1.3), (3.0, 1.6, 3.6), "#94959e"), B("c", P(0, 1.45, -.1), (1.5, .9, 1.8), "#94959e")], "#94959e", only=["body_", "head_sk"], rise=.012, blend=.3)
    stripe = sp("tailstripe", tail, [T("s", [(.82, 1.35, -3.85, .34), (.95, 2.6, -4.4, .40), (.80, 3.85, -4.05, .34), (.45, 4.35, -3.4, .14)], dk, mirror="x")], "#74757e", rise=.03)
    return done("Chinchilla standing: a round soft grey body with a white belly, very large round thin ears, big black eyes, small pale feet and a bushy tail curled up.",
                .026, core+head, [*core, *limbs, *head, ears, *tail, back, belly, stripe, *whisk(P, .3, -.55, 1.45, 1.55, .032)], P(0, 1.0, 0), 2.9, skin=[*face, *paws], eyes=eyes, setting=("home",), thick=.18)

# ------------------------------------------------------------------ gerbil
@piece("gerbil")
def gerbil():
    # 8 cm high, 18 cm with tail: slim sandy body tipped forward, hands raised, long thin tail
    s, cr, pk = "#d9b282", "#f4ead6", "#e3aa9c"
    core = [B("body_hip", (0, 1.85, -1.35), (2.75, 2.8, 3.0), s), T("body_barrel", [(0, 1.9, -1.2, 1.25), (0, 2.15, .1, 1.05), (0, 2.6, .85, .82)], s, .7)]
    hc = A([0, 3.35, 1.45]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.05, 1.9, 2.15), s, .35), B("head_cheek", P(.38, -.30, .25), (1.15, 1.1, 1.35), s, .35, mirror="x"),
            T("head_muzzle", [(*P(0, -.12, .55), .62), (*P(0, -.48, 1.45), .24)], s, .3), B("head_lip", P(.13, -.62, 1.30), (.38, .32, .45), cr, .08, mirror="x")]
    limbs, skin = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.62, 2.2, .75, .48), (sx*.78, 1.55, 1.05, .30), (sx*.48, 1.50, 1.75, .22)], s, .2),
                  M(f"leg_th{n}", (sx*.90, 2.2, -1.55), (sx*1.20, .85, -.70), 1.05, 1.85, s, .35, long=1.25),
                  T(f"leg_h{n}", [(sx*1.10, .75, -1.6, .42), (sx*1.15, .30, -.7, .24)], s, .2)]
        skin += hand(f"paw_f{n}", (sx*.46, 1.45, 1.90), (-sx*.1, -.8, .55), .40, pk, .5)
        skin += foot(f"paw_h{n}", sx*1.18, -.75, 1.55, .44, pk, spread=.42)
    ears = rear("head_ear", P(.62, .62, -.30), (-12, 26, -26), .85, 1.18, "#c59a6c", pk, deep=.30)
    tp = [(0, 1.2, -2.5, .34), (.15, .45, -3.5, .27), (1.0, .25, -4.3, .24), (2.3, .22, -3.9, .23), (2.9, .20, -2.6, .21), (3.2, .20, -1.5, .18)]
    skin += [T("tail", tp, "#d4a078", .15)]
    eyes = eye(head, hc, 46, 8, .27, "#160c08", pupil="#060404", rim="#f0e2c8", sink=.5)
    face = cface(head, hc, .72, 1.3, -.62, nose_c="#c87a74", line="#7a4a3e")
    belly = sp("belly", core+limbs+head, [B("b", (0, .9, .2), (2.3, 2.2, 3.6), cr), B("t", (0, 2.0, 1.4), (1.6, 2.0, 1.4), cr), B("j", P(0, -1.0, .75), (1.5, .8, 1.6), cr)], cr, only=["body_", "head_", "leg_th"], rise=.022, blend=.3)
    return done("Gerbil crouching on its big hind feet with its small hands raised: sandy coat, pale belly, small oval ears, black eyes and a long thin tail round its side.",
                .0165, core+head, [*core, *limbs, *head, ears, belly, *whisk(P, .2, -.5, 1.4, 1.25, .028)], P(0, .75, 0), 2.05, skin=[*face, *skin], eyes=eyes, setting=("home",), thick=.15)

# ------------------------------------------------------------------ chipmunk
@piece("chipmunk")
def chipmunk():
    # 14 cm sitting up: pouched cheeks, striped face and back, flat bushy tail held up
    c, cr, dk, lt, pk = "#dc9c58", "#f8f0dc", "#4a3020", "#f6e8c8", "#d99a72"
    core = [B("body_hip", (0, 1.85, -.75), (2.75, 2.9, 3.0), c), T("body_torso", [(0, 2.0, -.7, 1.35), (0, 3.2, -.05, 1.08), (0, 4.3, .45, .80)], c, .8)]
    hc = A([0, 5.25, .85]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.05, 1.9, 2.1), c, .35), B("head_cheek", P(.50, -.40, .25), (1.25, 1.1, 1.35), c, .3, mirror="x"),
            T("head_muzzle", [(*P(0, -.10, .55), .64), (*P(0, -.40, 1.45), .25)], c, .3), B("head_chin", P(0, -.70, .85), (.75, .46, .9), cr, .12)]
    limbs, skin = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.78, 3.9, .40, .46), (sx*1.02, 2.95, .55, .32), (sx*.50, 3.0, 1.40, .22)], c, .2),
                  M(f"leg_th{n}", (sx*.90, 2.6, -1.1), (sx*1.25, .85, -.10), 1.1, 1.95, c, .35, long=1.25),
                  T(f"leg_h{n}", [(sx*1.15, .75, -1.1, .45), (sx*1.20, .30, -.05, .26)], c, .2)]
        skin += hand(f"paw_f{n}", (sx*.42, 2.95, 1.55), (-sx*.1, -.9, .35), .42, pk, .52)
        skin += foot(f"paw_h{n}", sx*1.24, -.10, 1.55, .46, pk, spread=.42)
    ears = rear("head_ear", P(.60, .66, -.30), (-8, 24, -20), .72, 1.10, "#b9783e", "#e2b49a", deep=.34)
    tp = [(0, 1.1, -2.0, .32), (0, .75, -3.1, .40), (0, 1.9, -3.8, .55), (0, 3.5, -3.65, .62), (0, 4.9, -3.95, .52), (0, 5.5, -4.6, .14)]
    tail = [T("tail", tp, "#b4743c", .2)]
    trim = sp("tailedge", tail, [B("s", (0, 3.3, -3.8), (.55, 5.5, 3.6), "#5c3c26"), B("t", (0, 5.1, -4.4), (2.0, 1.2, 1.6), "#e6cfa4")], "#6a452a", rise=.02)
    belly = sp("belly", core+limbs+head, [B("b", (0, 2.3, 1.1), (1.9, 3.2, 1.9), cr), B("t", (0, 3.8, 1.3), (1.6, 1.8, 1.4), cr), B("u", (0, .9, .2), (2.0, 1.6, 2.6), cr)], cr, only=["body_", "leg_th"], rise=.02, blend=.3)
    # back stripes: dark, pale, dark along each flank
    skin_ = core+head
    def arc(n, x, w, col, lift):
        rays = [(A([x, 9., z]), A([0, -1., 0])) for z in (.0, -.35, -.75)]
        rays += [(A([x, 3.0+dy, -9.]), A([0, 0, 1.])) for dy in (.1, -.75, -1.45)]
        q, nn = Hide(core).hits(rays)
        order = [0, 1, 2, 3, 4, 5]
        return T(n, [(*(q[i]+nn[i]*w*lift), w*(.6 if i in (0, 5) else 1)) for i in order], col, mirror="x" if x else None)
    st = [arc("st_mid", 0, .17, dk, .0), arc("st_pale", .58, .20, lt, .0), arc("st_dk", .96, .18, dk, .0), arc("st_dk0", .28, .13, dk, -.1)]
    def onh(n, pts, r, col):
        q, nn = Hide(head).hits([front(*P(x, y, 0)[:2]) if f else (hc+A([4, y, z]), A([-1., 0, 0])) for f, x, y, z in pts])
        return T(n, [(*(a-b*r*.55), r) for a, b in zip(q, nn)], col, mirror="x")
    fc = [onh("eye_over", [(0, 0, .25, .95), (0, 0, .50, .50), (0, 0, .55, 0)], .12, lt), onh("eye_under", [(0, 0, -.22, 1.0), (0, 0, -.14, .50), (0, 0, -.05, -.05)], .12, lt),
          onh("eye_line", [(0, 0, -.45, 1.0), (0, 0, -.42, .40), (0, 0, -.30, -.2)], .10, dk)]
    crown = [lay_on(head, [(.2, .75), (.1, .2), (-.3, -.2)], .11, dk, "crown", lift=.0, rays=lambda z, y: (A([.35, 9, hc[2]+z]), A([0, -1., 0])))]
    eyes = eye(head, hc, 48, 9, .28, "#160c08", pupil="#060404", rim="#f6e8c8", sink=.5)
    face = cface(head, hc, .75, 1.3, -.48, nose_c="#a85a50", line="#5a3424")
    return done("Chipmunk sitting up with its hands at its chest: rusty brown coat, cream belly, dark and pale stripes over face and back and a bushy tail held up.",
                .02, core+head, [*core, *limbs, *head, ears, *tail, trim, belly, *st, *fc, *crown, *whisk(P, .2, -.4, 1.35, 1.2, .03)], P(0, .72, 0), 2.05, skin=[*face, *skin], eyes=eyes, setting=WOODS, thick=.15)

# ------------------------------------------------------------------ prairie dog
@piece("prairie_dog")
def prairie_dog():
    # standing upright, 32 cm: pear body on the haunches, small ears, hands hanging
    c, cr, dk = "#dfb67e", "#f6e6c2", "#4a3628"
    core = [B("body_hip", (0, 2.0, -.35), (3.5, 3.5, 3.1), c), T("body_torso", [(0, 2.2, -.3, 1.62), (0, 3.8, -.05, 1.25), (0, 5.2, .15, .98), (0, 6.1, .3, .80)], c, .8)]
    hc = A([0, 6.75, .55]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.15, 1.85, 2.0), c, .4), B("head_cheek", P(.48, -.35, .15), (1.2, 1.15, 1.35), c, .4, mirror="x"),
            T("head_muzzle", [(*P(0, -.10, .5), .72), (*P(0, -.28, 1.25), .45)], c, .3), B("head_chin", P(0, -.66, .80), (.80, .50, .90), cr, .14)]
    limbs, paws, horn = [], [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.90, 5.3, .15, .55), (sx*1.20, 4.05, .65, .40), (sx*.72, 3.65, 1.50, .28)], c, .2),
                  M(f"leg_th{n}", (sx*1.0, 3.0, -.55), (sx*1.55, .7, .10), 1.3, 2.2, c, .45, long=1.2)]
        paws += hand(f"paw_f{n}", (sx*.66, 3.55, 1.60), (-sx*.12, -.95, .3), .50, "#b98a5c", .50)
        horn += [T(f"cl{n}{i}", [(sx*.66+dx*.52, 3.05, 1.76, .075), (sx*.66+dx*.62, 2.72, 1.80, .04)], dk) for i, dx in enumerate((-.3, 0, .3))]
        paws += foot(f"paw_h{n}", sx*1.42, .05, 1.85, .62, "#c99a68", spread=.40)
    ears = rear("head_ear", P(.90, .45, -.35), (-6, 42, -40), .46, .56, "#c4935e", "#8a5c42", deep=.42)
    tp = [(0, .8, -1.6, .45), (.5, .42, -2.5, .40), (1.35, .45, -2.9, .34), (2.1, .65, -2.95, .12)]
    tail = [T("tail", tp, c, .25)]
    tip = sp("tailtip", tail, [B("t", (1.9, .6, -2.9), (1.4, 1.4, 1.4), "#5a4030")], "#5a4030", rise=.015)
    belly = sp("belly", core+limbs+head, [B("b", (0, 2.7, 1.5), (2.3, 4.4, 2.0), cr), B("t", (0, 5.3, 1.0), (1.5, 2.6, 1.6), cr), B("j", P(0, -.75, .85), (1.9, .9, 1.8), cr)], cr, only=["body_", "head_"], rise=.02, blend=.35)
    eyes = eye(head, hc, 42, 14, .23, "#1a0e08", pupil="#060404", rim="#f2ddb6", sink=.5)
    face = cface(head, hc, .88, 1.3, -.30, nose_c="#6a4236", line="#6a4030")
    return done("Prairie dog standing upright on its haunches: tan with a pale front, small round ears, black eyes, short arms with the hands hanging and a short dark-tipped tail.",
                .040, core+head, [*core, *limbs, *head, ears, *tail, tip, belly, *whisk(P, .3, -.35, 1.2, 1.1, .035, n=2)], P(0, .72, 0), 2.15, skin=[*face, *paws], eyes=eyes, horn=horn, setting=("farm",), thick=.2)

# ------------------------------------------------------------------ flying squirrel
@piece("flying_squirrel")
def flying_squirrel():
    # 27 cm head to tail: stretched low, legs splayed, skin flap from wrist to ankle, huge eyes, flat tail raised
    c, cr, dk, pk = "#c4aa90", "#f8f2e4", "#9c8470", "#e8a8a0"
    core = [B("body_hip", (0, 2.05, -1.9), (2.6, 2.05, 2.8), c), T("body_barrel", [(0, 2.05, -1.8, 1.05), (0, 1.95, -.2, 1.05), (0, 2.1, 1.3, .85)], c, .6)]
    hc = A([0, 2.55, 2.45]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.15, 1.85, 2.1), c, .4), B("head_cheek", P(.48, -.30, .2), (1.15, 1.0, 1.3), c, .35, mirror="x"),
            T("head_muzzle", [(*P(0, -.10, .55), .62), (*P(0, -.42, 1.35), .27)], c, .3), B("head_chin", P(0, -.66, .70), (.90, .46, 1.1), cr, .14)]
    limbs, skin = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.70, 1.9, 1.2, .55), (sx*1.75, 1.05, 1.85, .34), (sx*2.35, .30, 2.85, .22)], c, .25),
                  T(f"leg_h{n}", [(sx*.80, 1.95, -2.1, .80), (sx*1.95, 1.20, -2.45, .45), (sx*2.60, .32, -3.25, .24)], c, .3)]
        skin += foot(f"paw_f{n}", sx*2.38, 2.85, 1.05, .46, pk, spread=.55)
        skin += foot(f"paw_h{n}", sx*2.62, -3.25, 1.05, .48, pk, spread=.55)
    # the flap: two thin sheets from the flank out to a straight edge between wrist and ankle
    edge = [(1.2, 1.5, 1.6), (1.85, .98, 1.1), (2.17, .84, -.6), (2.05, .90, -1.9), (2.4, .62, -2.9)]
    flap_ = [T("flap_edge", [(x, y, z, .14) for x, y, z in edge], cr, .05, mirror="x")]
    web = [B("flap", (1.25, 1.52, -.65), (2.35, .44, 4.7), c, .35, rotate=[0, 0, -37], mirror="x")]
    ears = rear("head_ear", P(.72, .62, -.45), (-14, 30, -30), .80, 1.15, dk, pk, deep=.32)
    tp = [(0, 2.2, -3.0, .42), (0, 2.45, -4.0, .62), (0, 3.4, -4.6, .80), (0, 4.8, -4.8, .82), (0, 5.6, -5.45, .62), (0, 5.75, -6.3, .15)]
    tail = [T("tail", tp, "#c3a07c", .2)]
    under = sp("under", core+head, [B("u", (0, .65, -.1), (2.6, 1.7, 5.4), cr), B("t", (0, 1.5, 2.2), (1.6, 1.3, 1.6), cr), B("j", P(0, -.90, .8), (1.9, .9, 1.9), cr)], cr, only=["body_", "head_"], rise=.02, blend=.3)
    top = sp("top", core+head, [B("b", (0, 3.3, -.8), (1.7, 1.2, 4.2), dk)], dk, only=["body_"], rise=.012, blend=.3)
    eyes = eye(head, hc, 45, 6, .44, "#120a08", pupil="#050303", rim="#efe2cc", sink=.55)
    face = cface(head, hc, .75, 1.3, -.50, nose_c="#c0807a", line="#6a4a40")
    return done("Flying squirrel stretched out low: grey-brown back, white belly, the gliding skin with a pale edge between its splayed legs, huge black eyes and a flat bushy tail raised.",
                .023, core+head, [*core, *limbs, *web, *flap_, *head, ears, *tail, under, top, *whisk(P, .2, -.45, 1.3, 1.2, .035, n=2)], P(0, .72, 0), 2.15, skin=[*face, *skin], eyes=eyes, setting=WOODS, thick=.18)

# ------------------------------------------------------------------ red panda
@piece("red_panda")
def red_panda():
    # 30 cm at the shoulder, 90 cm with tail; rust back, black legs and belly, white face marks, ringed tail
    og, blk, wh, dk, ring_ = "#de7430", "#48322c", "#f6efe2", "#8a3a1c", "#f0b070"
    core = [B("body_chest", (0, 3.55, 1.0), (3.1, 3.1, 2.9), og), T("body_barrel", [(0, 3.6, 1.0, 1.45), (0, 3.85, -.8, 1.55), (0, 3.8, -2.3, 1.38)], og, .7), B("body_hip", (0, 3.8, -2.4), (2.8, 2.75, 2.4), og, .5),
            T("body_neck", [(0, 3.9, 1.6, 1.30), (0, 4.3, 2.7, 1.05)], og, .5)]
    hc = A([0, 4.6, 3.05]); P = lambda x, y, z: hc+A([x, y, z])*1.1
    head = [B("head_skull", hc, (3.2, 2.7, 2.5), og, .35), B("head_cheek", P(.80, -.42, .15), (1.76, 1.49, 1.65), og, .4, mirror="x"),
            T("head_muzzle", [(*P(0, -.35, .7), .66), (*P(0, -.52, 1.40), .42)], wh, .12), B("head_chin", P(0, -.95, .9), (.85, .45, .85), wh, .12)]
    cl, paws = legs(blk, 1.10, [(3.9, 1.3), (2.45, 1.0), (1.0, 1.35), (.4, 1.55)], [(4.0, -2.3), (2.6, -1.55), (1.25, -2.75), (.4, -2.25)], [.80, .60, .50, .50], [.95, .72, .50, .50], 1.12, step=(.9, 1.0), thigh=(1.35, 2.0))
    horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        horn += claws(f"f{n}", sx*1.10, 1.55+sx*.45+.20, 1.12, "#d8ccb8") + claws(f"h{n}", sx*1.10, -2.25-sx*.5+.20, 1.12, "#d8ccb8")
    ears = grp("head_ear", [B("shell", (0, .50, 0), (1.25, 1.50, .55), wh), T("peak", [(0, .8, 0, .40), (.08, 1.45, -.03, .09)], wh, .25), B("cup", (0, .45, .34), (.70, .90, .5), "#4a2c24", .04, mode="sub")],
               at=R(P(1.10, .70, -.25)), rotate=[-6, 18, -28], blend=.12, mirror="x")
    tp = [(0, 4.1, -3.1, .75), (0, 3.5, -4.3, .88), (0, 2.5, -5.3, .86), (0, 1.6, -6.2, .76), (0, 1.15, -7.1, .55), (0, 1.1, -7.7, .22)]
    tail = [T("tail", tp, og, .25)]
    rings = tailrings("rings", tp, (.18, .38, .57, .76), 2.4, .50, ring_, tail)
    tt = sp("tip", tail, [B("t", (0, 1.1, -7.5), (2.0, 2.0, 1.6), dk)], dk, rise=.035)
    under = sp("under", core, [B("u", (0, 2.1, -.3), (4.2, 2.4, 6.6), blk), B("f", (0, 2.7, 2.2), (3.2, 2.8, 2.2), blk)], blk, only=["body_c", "body_barrel", "body_neck"], rise=.02, blend=.35)
    shade_ = sp("shade", core+cl, [B("s", (0, 3.0, -.4), (4.4, 1.9, 6.4), dk), B("sh", (0, 3.6, 1.5), (4.0, 2.0, 1.8), dk)], dk, only=["body_c", "body_barrel", "body_hip", "leg_t"], rise=.012, blend=.3)
    marks = sp("facew", head, [B("muz", P(0, -.62, 1.2), (1.6, 1.0, 1.3), wh), B("chk", P(1.05, -.45, .65), (1.0, 1.05, 1.3), wh, mirror="x"),
                               B("brow", P(.48, .48, .95), (.52, .42, .7), wh, mirror="x", rotate=[0, 0, 22])], wh, only=["head_"], rise=.025)
    tears = sp("tears", head, [T("t", [(*P(.55, -.02, 1.10), .17), (*P(.72, -.50, 1.05), .17), (*P(.95, -.92, .72), .12)], dk, mirror="x")], dk, only=["head_"], rise=.05)
    eyes = eye(head, hc, 25, 3, .22, "#3a1c0c", rim="#3a1c10", sink=.45)
    nose = [B("nose", P(0, -.34, 1.80), (.56, .38, .34), "#1d1412", .03), T("ph", [(*P(0, -.50, 1.84), .045), (*P(0, -.72, 1.76), .045)], "#4a2a22"),
            T("mouth", [(*P(0, -.72, 1.74), .045), (*P(.30, -.82, 1.55), .04)], "#4a2a22", mirror="x")]
    wk = whisk(P, .5, -.55, 1.45, 1.4, .04)
    return done("Red panda standing: rust-orange back, black legs and belly, a round head with white muzzle, cheeks and brows, dark tear lines, white-rimmed pointed ears and a thick ringed tail.",
                .065, core+head, [*core, *cl, *head, ears, *tail, shade_, under, marks, tears, rings, tt, *paws, *wk], P(0, .7, 0), 2.9, skin=nose, eyes=eyes, horn=horn, setting=WOODS)

# ------------------------------------------------------------------ black bear
@piece("black_bear")
def black_bear():
    # 92 cm at the shoulder, 1.6 m long: heavy body, rump as high as the shoulder, thick legs, flat feet, tan muzzle
    blk, tan, dk = "#6a646e", "#d2a476", "#2a2428"
    core = [B("body_chest", (0, 4.3, 1.25), (3.6, 3.8, 3.6), blk), T("body_barrel", [(0, 4.35, 1.2, 1.75), (0, 4.3, -.7, 1.80), (0, 4.5, -2.3, 1.80)], blk, .8), B("body_hip", (0, 4.6, -2.5), (3.7, 3.9, 3.4), blk, .6),
            B("body_shoulder", (0, 5.0, 1.2), (2.9, 2.6, 2.6), blk, .7), T("body_neck", [(0, 4.8, 2.2, 1.50), (0, 5.0, 3.5, 1.12)], blk, .7)]
    hc = A([0, 5.1, 4.05]); P = lambda x, y, z: hc+A([x, y, z])
    head = [B("head_skull", hc, (2.55, 2.25, 2.3), blk, .4), B("head_cheek", P(.62, -.42, .1), (1.35, 1.3, 1.5), blk, .45, mirror="x"),
            T("head_muzzle", [(*P(0, -.35, .7), .72), (*P(0, -.62, 1.85), .47)], blk, .3), B("head_jaw", P(0, -.95, 1.25), (.85, .52, 1.25), tan, .14)]
    limbs, paws, horn = [], [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .5*sx
        limbs += [T(f"leg_f{n}", [(sx*1.15, 4.6, 1.55, 1.12), (sx*1.40, 2.7, 1.55+dz*.4, .80), (sx*1.35, .65, 1.95+dz, .68)], blk, .4),
                  M(f"leg_th{n}", (sx*1.05, 4.9, -2.5), (sx*1.35, 2.1, -2.2-dz*.3), 1.85, 2.9, blk, .55, long=1.2),
                  T(f"leg_h{n}", [(sx*1.35, 2.7, -2.2-dz*.3, 1.10), (sx*1.38, 1.5, -2.55-dz*.8, .85), (sx*1.38, .65, -2.45-dz, .75)], blk, .35)]
        for m, x, z in (("f", sx*1.36, 2.30+dz), ("h", sx*1.40, -2.10-dz)):
            paws += paw(f"paw_{m}{n}", x, z, 1.55, blk); horn += claws(f"{m}{n}", x, z, 1.55, "#cbb89a", long=.9)
    ears = rear("head_ear", P(.90, .72, -.40), (-6, 16, -25), 1.05, 1.15, blk, "#6a5250", deep=.45, blend=.2, cup=.62)
    tail = [T("tail", [(0, 5.2, -3.9, .45), (0, 4.5, -4.45, .26)], blk, .4)]
    muz = sp("muzzle", head, [B("m", P(0, -.55, 1.9), (2.0, 1.5, 1.7), tan), T("br", [(*P(0, -.05, 1.35), .30), (*P(0, -.3, 1.9), .42)], tan)], tan, only=["head_muzzle"], rise=.02, blend=.25)
    brow = sp("brow", head, [B("b", P(.42, .25, 1.0), (.40, .26, .5), tan, mirror="x")], "#8a6a50", only=["head_sk"], rise=.015)
    eyes = eye(head, hc, 24, 6, .17, "#3a2010", rim="#1a1214", sink=.45)
    nose = [B("nose", P(0, -.44, 2.27), (.68, .46, .42), "#151012", .05), B("nostril", P(.17, -.47, 2.47), (.15, .13, .09), "#050304", mirror="x"),
            T("ph", [(*P(0, -.65, 2.33), .05), (*P(0, -.86, 2.22), .05)], "#3a2418"), T("mouth", [(*P(0, -.88, 2.18), .05), (*P(.32, -.95, 1.90), .045), (*P(.45, -.90, 1.55), .03)], "#3a2418", mirror="x")]
    return done("Black bear standing on all fours: heavy black body with a high rump, thick legs, flat feet with pale claws, round ears, a tan muzzle and a short tail.",
                .15, core+head, [*core, *limbs, *head, ears, *tail, muz, brow, *paws], P(0, .65, 0), 2.55, skin=nose, eyes=eyes, horn=horn, setting=WOODS, thick=.3)

# ------------------------------------------------------------------ the cats
def cat_base(c, zf, zr, yf, yr, rf, rr, rm, neck, hc):
    core = [B("body_chest", (0, yf-.05, zf), (2*rf*.95, 2*rf*1.18, 2*rf*1.15), c), T("body_barrel", [(0, yf, zf, rf), (0, (yf+yr)/2, (zf+zr)/2, rm), (0, yr, zr, rr)], c, .6),
            B("body_hip", (0, yr, zr-.15), (2*rr*.98, 2*rr*1.08, 2*rr*1.1), c, .45), T("body_neck", [(0, yf+.35, zf+.4, neck), (0, hc[1]-.55, hc[2]-.55, neck*.68)], c, .55)]
    return core

def catpaws(x, front_, hind_, pw, step, c="#e8dcc8"):
    horn = []
    for sx, n in ((1, "r"), (-1, "l")):
        horn += [T(f"gap{n}{m}{i}", [(sx*x+dx*pw, .50*pw, z+.60*pw, .045*pw), (sx*x+dx*pw, .16*pw, z+.66*pw, .045*pw)], "#5a4030")
                 for m, z in (("f", front_+sx*step[0]/2+.18*pw), ("h", hind_-sx*step[1]/2+.18*pw)) for i, dx in enumerate((-.16, .16))]
    return horn

def cat_face(head, hc, s, iris, rim, pale, line, nose_c, P):
    eyes = eye(head, hc, 27, 8, .23*s, iris, rim=rim, pr=.55, sink=.62, rs=.95)
    face = cface(head, hc, s, 1.3, -.56, nose_c=nose_c, line=line)
    wk = [rod(f"wh{i}", tuple(P(.36, -.66-.03*i, 1.22)), tuple(P(1.65, -.52-i*.30, .95)), .05, "#f4efe4", mirror="x") for i in range(3)]
    return eyes, face, wk

def spotfield(skin, zr, yr, xr, spacing, seed, keep, size, col, prefix, stretch=1.0, centre=None, cc=None):
    rng = np.random.default_rng(seed); taken = []
    rays = body_rays(skin, zr, yr, xr, 26, 18); out, cen = [], []
    for i, (p, n) in enumerate(surface(skin, rays, lambda p: spacing, taken, keep, rng)):
        d = size*rng.uniform(.8, 1.2); out.append(B(f"{prefix}{i}", p, (d, d, d*stretch), col))
        if centre: cen.append(B(f"c{i}", p+A([0, rng.uniform(-.05, .05), rng.uniform(-.05, .05)]), (d*centre, d*centre, d*centre*stretch), cc))
    return out, cen

def legspots(cl, spacing, seed, size, col, ymax=3.6):
    rng = np.random.default_rng(seed); rays = []
    for z in np.linspace(-4.6, 4.2, 40):
        for y in np.linspace(.9, ymax, 12): rays += [side(1)(z, y), side(-1)(z, y)]
    for x in np.linspace(-1.6, 1.6, 15):
        for y in np.linspace(.9, ymax, 12): rays.append(front(x, y))
    return [B(f"l{i}", p, size*rng.uniform(.8, 1.2), col) for i, (p, n) in enumerate(surface(cl, rays, lambda p: spacing, [], lambda p: .85 < p[1] < ymax, rng))]

def bob(t):
    lynx = t == "lynx"
    if lynx: c, pale, dk, sc = "#cdb59a", "#f4ecdc", "#2a201c", "#8a6c54"
    else:    c, pale, dk, sc = "#cf9862", "#f6ecd8", "#2e1e16", "#62402a"
    if lynx:   # 63 cm at the shoulder: short back, very long legs, hips higher than the shoulders, huge paws
        hc = A([0, 7.25, 3.15]); core = cat_base(c, 1.35, -1.75, 5.2, 5.35, 1.38, 1.30, 1.18, 1.15, hc)
        x, pw, step = .95, 1.42, (1.0, 1.2)
        cl, paws = legs(c, x, [(5.0, 1.75), (3.35, 1.4), (1.25, 1.8), (.45, 2.0)], [(5.45, -1.9), (3.75, -1.05), (2.1, -2.7), (.45, -2.05)], [.80, .55, .46, .50], [1.0, .68, .42, .46], pw, step=step, thigh=(1.2, 2.5))
        fz, hz = 2.0, -2.05
    else:      # 52 cm: lower, longer, stockier, smaller paws
        hc = A([0, 6.45, 3.55]); core = cat_base(c, 1.55, -2.15, 4.45, 4.6, 1.38, 1.32, 1.18, 1.10, hc)
        x, pw, step = .92, 1.02, (1.1, 1.3)
        cl, paws = legs(c, x, [(4.3, 1.95), (2.8, 1.6), (1.05, 1.95), (.40, 2.15)], [(4.7, -2.3), (3.1, -1.45), (1.65, -3.05), (.40, -2.45)], [.78, .54, .40, .42], [.98, .68, .38, .40], pw, step=step, thigh=(1.2, 2.2))
        fz, hz = 2.15, -2.45
    s = 1.0 if lynx else .98
    head, P = chead(c, hc, s*1.08)
    if lynx:
        ears = pointed_ear(P(.82, .72, -.2), [-4, 14, -20], 1.45, 1.15, "#a88c70", "#e8d4c0", blend=.12)
        tufts = [T("head_tuft", [(*P(1.27, 1.95, -.34), .12), (*P(1.52, 2.55, -.40), .085), (*P(1.62, 3.0, -.45), .045)], dk, .04, mirror="x")]
        ruff = [T(f"head_ruff{i}", [(*P(a, b, cz), r), (*P(d, e, f), .07)], pale, .25, mirror="x") for i, (a, b, cz, r, d, e, f) in enumerate(
                ((.85, -.45, .1, .52, 1.75, -1.45, .25), (.6, -.8, .35, .45, 1.05, -1.95, .45), (1.0, -.1, -.1, .45, 1.95, -.75, -.15)))]
    else:
        ears = pointed_ear(P(.84, .72, -.2), [-4, 14, -26], 1.30, 1.22, "#a8764a", "#ecc8b4", blend=.12)
        tufts = [T("head_tuft", [(*P(1.30, 1.75, -.32), .09), (*P(1.52, 2.20, -.36), .04)], dk, .04, mirror="x")]
        ruff = [T(f"head_ruff{i}", [(*P(a, b, cz), r), (*P(d, e, f), .06)], pale if i else c, .2, mirror="x") for i, (a, b, cz, r, d, e, f) in enumerate(
                ((.95, -.25, .1, .46, 1.75, -.85, .1), (.75, -.7, .35, .40, 1.25, -1.35, .4)))]
    if lynx: tp = [(0, 5.9, -2.75, .46), (0, 5.8, -3.45, .42), (0, 5.3, -3.85, .38)]
    else:    tp = [(0, 4.9, -3.25, .38), (0, 5.15, -4.05, .34), (0, 5.75, -4.45, .28)]
    tail = [T("tail", tp, c, .25)]
    if lynx: ttip = [sp("tailtip", tail, [B("t", tp[-1][:3], (1.3, 1.1, 1.3), dk)], dk, rise=.03)]
    else: ttip = [sp("tailtip", tail, [B("t", (0, 6.05, -4.45), (1.2, .65, 1.2), dk), B("b", (0, 5.40, -4.25), (1.1, .22, 1.1), dk)], dk, rise=.03),
                  sp("tailunder", tail, [B("u", (0, 4.75, -3.9), (1.1, .7, 1.6), pale)], pale, rise=.02)]
    belly = sp("belly", core+cl+head, [B("u", (0, 3.55 if lynx else 2.95, -.2), (2.6, 1.8, 5.8), pale), B("bib", (0, hc[1]-2.3, hc[2]-.2), (1.8, 3.2, 1.8), pale),
                  B("muz", P(0, -.82, 1.2), (1.5, .95, 1.1), pale), B("brow", P(.48, .34, 1.0), (.62, .34, .8), pale, mirror="x")], pale, only=["body_", "head_", "leg_t"], rise=.018, blend=.25)
    far = lambda p: np.linalg.norm(p-hc) > 1.9 and p[1] > (3.9 if lynx else 3.2)
    if lynx:
        spots, _ = spotfield(core+cl, (-3.2, 2.6), (3.9, 6.8), 1.1, .78, 7, far, .26, sc, "s", 1.2)
        spots += legspots(cl, .72, 8, .24, sc, 3.8)
    else:
        spots, _ = spotfield(core+cl, (-3.6, 2.8), (3.2, 5.9), 1.1, .72, 11, far, .38, sc, "s", 1.35)
        spots += legspots(cl, .66, 12, .28, sc, 3.2)
        spots += [B(f"bar{i}", (1.0, y, z), (1.5, .17, 1.3), dk, mirror="x", rotate=[14, 0, 0]) for i, (y, z) in enumerate(((2.5, 1.75), (1.9, 1.9), (2.7, -2.0), (2.1, -2.6)))]
    dots = patches("dots", core+cl, spots, sc, .03, blend=0, only=["body", "leg"])
    spine = [sp("spine", core, [T("sp", [(0, 7.0 if lynx else 6.0, 1.0, .3), (0, 7.3 if lynx else 6.1, -2.4, .28)], "#9a7858" if lynx else "#6e4628")], "#9a7858" if lynx else "#7a4e2e", rise=.016)]
    hp = Hide(head)
    def fs(n, pts, r):
        q, nn = hp.hits([front(*P(a, b, 0)[:2]) for a, b in pts]); return T(n, [(*(u+v*r*.1), r) for u, v in zip(q, nn)], dk, mirror="x")
    stripes = [fs("fore0", ((.14, 1.05), (.12, .62)), .065), fs("fore1", ((.42, 1.0), (.33, .66)), .055), fs("cheek0", ((.66, .06), (1.0, -.22), (1.35, -.55)), .07), fs("cheek1", ((.80, -.32), (1.05, -.55), (1.18, -.82)), .055)]
    eyes, face, wk = cat_face(head, hc, s*1.08, "#d0a838" if lynx else "#b8a848", "#2e2018", pale, "#4a2a20", "#b4685c", P)
    horn = catpaws(x, fz, hz, pw, step)
    about = ("Lynx standing: grey-tan cat with very long legs, huge paws, a pale pointed ruff, tall ears with long black tufts, faint spots and a short black-tipped tail." if lynx else
             "Bobcat standing: compact reddish-brown cat, clearly spotted and barred, short pointed ears with small tufts, a modest cheek ruff and a short tail banded black above and pale below.")
    return done(about, .089 if lynx else .087, core+head, [*core, *cl, *head, ears, *tufts, *ruff, *tail, belly, *spine, dots, *ttip, *stripes, *paws, *wk], P(0, .72, 0), 2.6, skin=face, eyes=eyes, horn=horn, setting=WOODS)

@piece("lynx")
def lynx(): return bob("lynx")
@piece("bobcat")
def bobcat(): return bob("bobcat")

@piece("black_panther")
def black_panther():
    # 70 cm at the shoulder, 2 m with tail: long sleek muscular cat, small round ears, amber eyes
    c, c2 = "#6c687a", "#837f92"
    hc = A([0, 6.55, 4.6]); core = cat_base(c, 1.95, -2.5, 4.9, 4.95, 1.45, 1.35, 1.12, 1.18, hc)
    core += [B("body_shoulder", (.62, 5.4, 1.9), (1.3, 2.2, 1.7), c, .35, mirror="x")]
    x, pw, step = 1.0, 1.28, (1.5, 1.7)
    cl, paws = legs(c, x, [(5.0, 2.35), (3.15, 1.95), (1.2, 2.4), (.45, 2.6)], [(5.2, -2.7), (3.4, -1.75), (1.75, -3.55), (.45, -2.9)], [.92, .66, .46, .50], [1.12, .78, .44, .46], pw, step=step, thigh=(1.35, 2.5))
    head, P = chead(c, hc, 1.02)
    head += [B("head_nosebridge", P(0, -.22, .95), (.95, .80, 1.2), c, .3), B("head_jawm", P(0, -.82, .72), (1.2, .7, 1.1), c, .25)]
    ears = rear("head_ear", P(.90, .68, -.28), (-6, 16, -30), 1.08, 1.2, c, "#6e5860", deep=.40, blend=.14, cup=.64)
    tp = [(0, 5.3, -3.4, .46), (0, 3.9, -4.5, .34), (0, 2.3, -5.3, .29), (0, 1.55, -6.6, .27), (0, 2.1, -7.6, .27), (0, 3.0, -7.55, .25)]
    tail = [T("tail", tp, c, .25)]
    eyes = eye(head, hc, 26, 10, .23, "#f0b428", rim="#18141a", pr=.6, sink=.55, rs=.92)
    face = cface(head, hc, 1.02, 1.4, -.50, nose_c="#211b20", line="#141014")
    pads = [B("head_pad", P(.28, -.60, 1.24), (.62, .46, .46), c2, .06, mirror="x"), B("head_chin2", P(0, -.93, 1.05), (.62, .36, .55), c2, .08)]
    wk = [rod(f"wh{i}", tuple(P(.36, -.62, 1.32)), tuple(P(1.55, -.52-i*.30, 1.05)), .05, "#c8c4d0", mirror="x") for i in range(3)]
    horn = [{**h, "color": "#1c181e"} for h in catpaws(x, 2.6, -2.9, pw, step)]
    return done("Black panther standing: long sleek black cat with a muscular chest, broad head, small round ears, amber eyes and a long tail curved up at the tip.",
                .105, core+head, [*core, *cl, *head, *pads, ears, *tail, *paws, *wk], P(0, .7, 0), 2.5, skin=face, eyes=eyes, horn=horn, setting=WOODS)

@piece("ocelot")
def ocelot():
    # 45 cm at the shoulder: level back, rounded ears, long ringed tail, dark-rimmed rosettes in chains, striped face
    c, pale, dk, mid = "#e6b86c", "#f8f2e2", "#2a1c14", "#b8742c"
    hc = A([0, 6.15, 3.55]); core = cat_base(c, 1.55, -2.2, 4.35, 4.45, 1.28, 1.22, 1.08, 1.0, hc)
    x, pw, step = .88, 1.05, (1.2, 1.4)
    cl, paws = legs(c, x, [(4.3, 1.9), (2.75, 1.6), (1.05, 1.95), (.40, 2.12)], [(4.55, -2.3), (3.0, -1.45), (1.55, -3.05), (.40, -2.45)], [.72, .50, .38, .41], [.90, .62, .36, .39], pw, step=step, thigh=(1.1, 2.1))
    head, P = chead(c, hc, 1.0)
    ears = rear("head_ear", P(.86, .68, -.22), (-4, 18, -26), 1.05, 1.22, "#b4844a", "#eccab8", deep=.36, blend=.12, cup=.70)
    tp = [(0, 4.6, -3.15, .40), (0, 3.4, -4.35, .33), (0, 2.25, -5.35, .33), (0, 1.85, -6.4, .33), (0, 2.25, -7.15, .30)]
    tail = [T("tail", tp, c, .25)]
    belly = sp("belly", core+cl+head, [B("u", (0, 2.95, -.2), (2.3, 1.9, 5.8), pale), B("bib", (0, 4.0, 3.35), (1.7, 3.2, 1.8), pale), B("muz", P(0, -.80, 1.15), (1.5, 1.0, 1.1), pale),
                  B("brow", P(.46, .34, 1.0), (.60, .34, .8), pale, mirror="x")], pale, only=["body_", "head_", "leg_t"], rise=.016, blend=.25)
    far = lambda p: np.linalg.norm(p-hc) > 1.8 and p[1] > 3.15
    rims, cen = spotfield(core+cl, (-3.6, 2.8), (3.2, 5.8), 1.1, .86, 2, far, .60, dk, "r", 1.55, centre=.56, cc=mid)
    legd = legspots(cl, .60, 4, .30, dk, 3.1)
    dots = patches("dots", core+cl, rims+legd, dk, .03, blend=0, only=["body", "leg"])
    cents = patches("centres", core+cl, cen, mid, .045, blend=0, only=["body"])
    rings = tailrings("rings", tp, (.30, .48, .66, .82, .97), 1.3, [.30, .34, .34, .34, .55], dk, tail)
    tailw = tailrings("tailpale", tp, (.39, .57, .74, .90), 1.15, .28, pale, tail, rise=.02)
    bib = sp("necklace", core, [B("b0", (0, 4.75, 3.2), (2.6, .2, 2.4), dk, rotate=[14, 0, 0]), B("b1", (0, 3.95, 3.0), (2.4, .18, 2.2), dk, rotate=[10, 0, 0])], dk, only=["body_ch", "body_ne"], rise=.04)
    hp = Hide(head)
    def fs(n, pts, r, col=dk):
        q, nn = hp.hits([front(*P(a, b, 0)[:2]) for a, b in pts]); return T(n, [(*(u+v*r*.1), r) for u, v in zip(q, nn)], col, mirror="x")
    stripes = [fs("fore0", ((.12, 1.02), (.14, .70), (.20, .38)), .075), fs("fore1", ((.44, 1.0), (.38, .72), (.34, .50)), .065), fs("inner", ((.20, .30), (.22, .0), (.30, -.26)), .055),
               fs("cheek0", ((.66, .06), (.95, -.18), (1.30, -.45)), .08), fs("cheek1", ((.72, -.36), (.98, -.55), (1.15, -.80)), .06), fs("white", ((.26, .46), (.46, .50), (.66, .36)), .085, pale)]
    eyes, face, wk = cat_face(head, hc, 1.0, "#a87820", "#1e120a", pale, "#4a2418", "#c4706a", P)
    horn = catpaws(x, 2.12, -2.45, pw, step)
    return done("Ocelot standing: tawny cat with chains of dark-rimmed rosettes, spotted legs, black face stripes, white chest, rounded ears and a long ringed tail.",
                .082, core+head, [*core, *cl, *head, ears, *tail, belly, dots, cents, bib, rings, tailw, *stripes, *paws, *wk], P(0, .72, 0), 2.45, skin=face, eyes=eyes, horn=horn, setting=WOODS)

# ------------------------------------------------------------------ foxes and jackal
def canid(c, hc, zf, zr, yf, yr, rf, rr, rm, nk, x, fj, hj, fr, hr, pw, step=(.9, 1.1), thigh=(1.0, 2.0)):
    core = cat_base(c, zf, zr, yf, yr, rf, rr, rm, nk, hc)
    cl, paws = legs(c, x, fj, hj, fr, hr, pw, step=step, thigh=thigh)
    return core, cl, paws

@piece("arctic_fox")
def arctic_fox():
    # 30 cm at the shoulder: compact white winter coat, short muzzle, small round ears, very thick tail
    wh, sh = "#f7f6f2", "#e4e4e6"
    hc = A([0, 6.3, 3.0])
    core, cl, paws = canid(wh, hc, 1.15, -1.75, 4.35, 4.4, 1.48, 1.45, 1.38, 1.30, .85, [(4.0, 1.45), (2.7, 1.2), (1.1, 1.5), (.42, 1.65)], [(4.4, -1.9), (3.0, -1.1), (1.55, -2.5), (.42, -1.95)],
                           [.80, .55, .44, .46], [1.0, .68, .42, .46], 1.08, thigh=(1.25, 2.1))
    core.append(B("body_ruff", (0, 4.75, 1.9), (3.0, 3.0, 2.2), wh, .55))
    head, face, eyes, P = dhead(wh, hc, s=1.16, m=.62, mr=(.55, .31), cheek=1.28, ez=28, el=10, er=.14, iris="#7a5020", mouth_c="#3a2a28")
    head += [T(f"head_ruff{i}", [(*P(a, b, d), r), (*P(e, f, g), .07)], wh, .35, mirror="x") for i, (a, b, d, r, e, f, g) in enumerate(((.7, -.5, 0, .55, 1.6, -.95, -.05), (.55, -.75, .2, .45, 1.0, -1.45, .2)))]
    ears = pointed_ear(P(.70, .66, -.2), [-4, 14, -26], .92, 1.12, wh, "#c8b0ae", blend=.18)
    tp = [(0, 4.5, -2.8, .60), (0, 3.9, -3.9, 1.05), (0, 2.8, -4.9, 1.22), (0, 1.9, -6.0, .88), (0, 1.5, -6.85, .22)]
    tail = [T("tail", tp, wh, .3)]
    shade_ = sp("shade", core+tail, [B("s", (0, 6.2, -1.0), (2.4, 1.1, 4.4), sh), B("t", (0, 1.5, -6.6), (2.2, 2.0, 1.8), sh)], sh, only=["body_b", "body_h", "tail"], rise=.015, blend=.3)
    return done("Arctic fox standing: compact fluffy white fox with a full cheek and chest ruff, small furry ears, a short black nose and a huge soft tail.",
                .055, core+head, [*core, *cl, *head, ears, *tail, shade_, *paws], P(0, .66, 0), 2.3, skin=face, eyes=eyes, setting=WOODS)

@piece("fennec_fox")
def fennec_fox():
    # 20 cm at the shoulder: tiny slim sandy fox with enormous ears, big dark eyes, black-tipped tail
    c, cr, pk = "#f4d49e", "#fcf6e6", "#e9b4a6"
    hc = A([0, 7.0, 2.7])
    core, cl, paws = canid(c, hc, 1.05, -1.75, 4.55, 4.6, 1.02, 1.0, .88, .80, .62, [(4.3, 1.35), (2.85, 1.1), (1.1, 1.35), (.34, 1.5)], [(4.6, -1.85), (3.1, -1.05), (1.6, -2.45), (.34, -1.9)],
                           [.52, .34, .25, .27], [.74, .48, .24, .27], .72, thigh=(.82, 1.7))
    head, face, eyes, P = dhead(c, hc, s=1.20, m=.62, mr=(.47, .23), cheek=.98, ez=30, el=4, er=.185, iris="#2a1408", mouth_c="#3a2418")
    ears = pointed_ear(P(.62, .52, -.20), [-4, 12, -33], 3.1, 2.05, c, pk, blend=.18)
    tp = [(0, 4.7, -2.4, .32), (0, 3.9, -3.3, .62), (0, 2.8, -4.2, .70), (0, 1.9, -5.0, .48), (0, 1.4, -5.6, .12)]
    tail = [T("tail", tp, "#dfb072", .25)]
    tip = sp("tip", tail, [B("t", (0, 1.5, -5.4), (1.7, 1.7, 1.6), "#4a3024")], "#4a3024", rise=.025)
    pale = sp("pale", core+cl+head, [B("bib", (0, 4.3, 2.3), (1.6, 2.6, 1.6), cr), B("belly", (0, 3.6, -.3), (1.8, 1.0, 3.6), cr), B("socks", (0, .6, -.2), (3.0, 2.6, 6), cr),
                  B("muz", P(0, -.66, .9), (1.3, .9, 1.4), cr), B("chk", P(.6, -.52, .6), (.9, .8, 1.0), cr, mirror="x"), B("brow", P(.40, .24, .85), (.55, .34, .7), cr, mirror="x")],
                  cr, only=["body_c", "body_b", "body_n", "leg_f", "leg_h", "head_"], rise=.025, blend=.15)
    hp = Hide(head)
    q, nn = hp.hits([front(*P(a, b, 0)[:2]) for a, b in ((.36, .02), (.30, -.22), (.16, -.42))])
    tear = [T("tear", [(*(u+v*.01), r) for u, v, r in zip(q, nn, (.07, .06, .035))], "#9a6c40", mirror="x")]
    wk = whisk(P, .22, -.55, 1.15, 1.1, .025, n=2)
    return done("Fennec fox standing: tiny slim sandy fox with enormous pink-lined ears, big dark eyes, a small pointed muzzle and a bushy tail with a dark tip.",
                .037, core+head, [*core, *cl, *head, ears, *tail, tip, pale, *tear, *paws], P(0, .66, 0), 2.1, skin=face, eyes=eyes, setting=("desert",), thick=.16)

@piece("red_fox_pup")
def red_fox_pup():
    # cub 22 cm at the shoulder: big head, big ears, thick short legs with dark stockings, fluffy chest, white tail tip
    c, cr, dk, fz = "#eea056", "#faf2e0", "#54362a", "#bca892"
    hc = A([0, 6.15, 2.45])
    core, cl, paws = canid(c, hc, .85, -1.55, 3.85, 3.85, 1.25, 1.20, 1.10, 1.12, .78, [(3.6, 1.15), (2.4, .95), (1.0, 1.2), (.42, 1.35)], [(3.8, -1.65), (2.6, -.95), (1.4, -2.2), (.42, -1.75)],
                           [.72, .54, .44, .46], [.90, .64, .44, .46], 1.08, thigh=(1.05, 1.8))
    head, face, eyes, P = dhead(c, hc, s=1.28, m=.58, mr=(.52, .28), cheek=1.14, ez=29, el=7, er=.17, iris="#6a4418", mouth_c="#3a2218")
    ears = pointed_ear(P(.68, .60, -.2), [-4, 14, -27], 1.75, 1.55, c, "#e8d4c0", blend=.14)
    back_ = [B("head_eartip", P(.68, .60, -.2)+A([.66, 1.48, -.40]), (.36, .42, .24), dk, .15, mirror="x")]
    tp = [(0, 4.0, -2.3, .42), (0, 3.2, -3.3, .70), (0, 2.25, -4.2, .76), (0, 1.55, -5.0, .48), (0, 1.3, -5.55, .12)]
    tail = [T("tail", tp, "#c8804a", .25)]
    tip = sp("tip", tail, [B("t", (0, 1.35, -5.35), (1.8, 1.8, 1.5), cr)], cr, rise=.025)
    legs_dk = sp("socks", cl+paws, [B("s", (0, .6, -.2), (4.0, 3.2, 7), dk)], dk, only=["leg_f", "leg_h", "paw_"], rise=.02)
    pale = sp("pale", core+head, [B("belly", (0, 2.7, -.3), (2.0, .9, 3.4), cr), B("muz", P(0, -.68, .92), (1.45, .95, 1.45), cr), B("chk", P(.72, -.52, .52), (1.05, .85, 1.1), cr, mirror="x")],
                  cr, only=["body_b", "body_c", "head_"], rise=.025, blend=.12)
    bib = [T("body_bib", [(0, 4.7, 2.05, .55), (0, 3.85, 2.05, .62), (0, 3.0, 1.75, .18)], fz, .3), T("body_bibs", [(.35, 4.5, 2.0, .42), (.75, 3.6, 1.8, .10)], fz, .25, mirror="x")]
    bridge = sp("bridge", head, [T("b", [(*P(0, .15, .9), .22), (*P(0, -.2, 1.35), .16)], "#c8763c")], "#c8763c", only=["head_sk", "head_muzzle"], rise=.015)
    return done("Red fox cub standing: fluffy orange puppy with a big head, large dark-tipped ears, white muzzle, pale chest fluff, short legs with dark stockings and a white-tipped brush.",
                .048, core+head, [*core, *cl, *head, ears, *back_, *tail, tip, pale, *bib, bridge, *paws, legs_dk], P(0, .66, 0), 2.4, skin=face, eyes=eyes, setting=WOODS, thick=.18)

@piece("jackal")
def jackal():
    # black-backed jackal, 42 cm at the shoulder: tall thin legs, long pointed muzzle and ears, grizzled black saddle
    c, cr, dk, gr, tan = "#e4a866", "#f6ead0", "#4a4442", "#b4a894", "#d68e48"
    hc = A([0, 8.0, 3.45])
    core, cl, paws = canid(c, hc, 1.25, -2.0, 5.35, 5.35, 1.12, 1.0, .88, .85, .70, [(5.1, 1.55), (3.45, 1.35), (1.25, 1.55), (.36, 1.68)], [(5.4, -2.05), (3.75, -1.2), (2.0, -2.85), (.36, -2.3)],
                           [.60, .38, .25, .27], [.82, .54, .23, .27], .78, step=(1.0, 1.2), thigh=(.90, 2.2))
    head, face, eyes, P = dhead(c, hc, s=1.06, m=1.18, mr=(.52, .24), cheek=.90, ez=29, el=11, er=.145, iris="#b07a20", mouth_c="#2a1810")
    ears = pointed_ear(P(.58, .62, -.25), [-4, 12, -20], 2.1, 1.20, tan, "#e8d4b8", blend=.14)
    tp = [(0, 5.3, -2.7, .28), (0, 4.3, -3.55, .46), (0, 3.0, -3.95, .52), (0, 1.9, -4.1, .34), (0, 1.35, -4.2, .10)]
    tail = [T("tail", tp, c, .22)]
    tip = sp("tip", tail, [B("t", (0, 1.9, -4.1), (1.6, 2.0, 1.6), dk)], dk, rise=.025)
    saddle = sp("saddle", core, [B("s", (0, 6.6, -.7), (3.6, 2.2, 5.4), dk), B("n", (0, 7.0, 1.6), (1.5, 1.6, 1.7), dk)], dk, only=["body_c", "body_b", "body_h", "body_n"], rise=.03, blend=.3)
    rng = np.random.default_rng(9)
    pts = surface(core, body_rays(core, (-2.6, 1.8), (5.4, 6.6), .8, 18, 8), lambda p: .55, [], lambda p: p[1] > 5.75, rng)
    flecks = patches("flecks", core, [B(f"f{i}", p, (.10, .10, .62), gr) for i, (p, n) in enumerate(pts[:44])], gr, .045, blend=0, only=["body_c", "body_b", "body_h"])
    edge = [sp("edge", core, [T("e", [(1.2, 5.55, 1.5, .09), (1.15, 5.85, -.4, .09), (1.05, 5.7, -2.4, .06)], "#d8ccb4", mirror="x")], "#d8ccb4", only=["body_c", "body_b", "body_h"], rise=.05)]
    pale = sp("pale", core+cl+head, [B("bib", (0, 4.9, 2.6), (1.5, 2.4, 1.6), cr), B("belly", (0, 4.3, -.4), (1.9, .9, 4.0), cr), B("muz", P(0, -.72, 1.2), (1.1, .75, 2.0), cr), B("chk", P(.55, -.58, .55), (.85, .8, 1.0), cr, mirror="x")],
                  cr, only=["body_c", "body_b", "body_n", "head_"], rise=.022, blend=.12)
    grizz = sp("crown", head, [B("c", P(0, .78, -.1), (1.5, .8, 1.8), "#9a806a"), T("br", [(*P(0, .45, .8), .26), (*P(0, -.1, 1.6), .16)], "#a8784c")], "#9a7a60", only=["head_sk", "head_muzzle"], rise=.015, blend=.2)
    wk = whisk(P, .2, -.55, 1.5, 1.0, .025, n=2)
    return done("Black-backed jackal standing: lean tan canine on long thin legs, tall pointed ears, a long narrow muzzle, a black grizzled saddle and a bushy black-tipped tail.",
                .065, core+head, [*core, *cl, *head, ears, *tail, tip, saddle, flecks, *edge, pale, grizz, *paws], P(0, .66, 0), 1.95, skin=face, eyes=eyes, setting=("desert",), thick=.16)

run(__file__)
