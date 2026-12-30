"""Grow sheet 26, rows 7-8: sixteen dog breeds. python tools/designs/gr_26d.py [id ...]
Designed in decimetres (scaled by .1 to life size), +z forward, standing. Each breed has its own build: see the table in its piece."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from animal_kit import patches
from beasts import A, Hide
from he01 import R
from ev2_b36 import B, T, M, eye, pointed_ear, mouthline, legs
from gr_16a import done, flap, locks
OUT.clear()

class Dog:
    """H height at the withers, L chest front to rump, D chest depth, W chest width, belly: height of the belly at the loin, lr wrist radius, pw paw width.
    hc skull centre (y, z beyond the chest front), S skull width, ml muzzle length (in S), r0/r1 muzzle radius at root and tip (in S)."""
    def __init__(s, c, H, L, D, W, belly, lr, pw, hc, S, ml, r0, r1, neck=(.0, .0), drop=0., open_=False, leg=None, paw_c=None, stance=1.0, flew=0., cheek=1.0, thigh=1.0, jaw=1.0):
        s.c, s.H, s.L, s.D, s.W, s.belly, s.S, s.ml, s.r0, s.r1 = c, H, L, D, W, belly, S, ml, r0, r1
        W, lr = W*1.10, lr*1.10; s.W = W
        zf = s.zf = L/2; s.elbow = e = H-D; s.hc = A([0, hc[0], zf+hc[1]])
        hr = s.hr = min(D*.42, W*.62); s.hy = hy = H*.95-drop-hr; s.zh = zh = -L/2+hr
        lm = (H*.95-drop*.6+belly)/2; rl = (H*.95-drop*.6-belly)/2
        nr = neck[0] or S*.40
        s.core = [B("body_chest", (0, H-D/2, zf-D*.50), (W, D, D*1.05), c),
                  T("body_barrel", [(0, H-D*.50, zf-D*.55, min(W*.49, D*.47)), (0, lm, -L*.10, rl), (0, hy, zh, hr)], c, S*.3),
                  B("body_hip", (0, hy, zh), (hr*2.05, hr*2.05, hr*2.05), c, S*.2),
                  T("body_neck", [(0, H-D*.30, zf-D*.45, nr*1.45), (0, (H-D*.2+s.hc[1])/2, (zf-D*.25+s.hc[2])/2-S*.08, nr*1.05+neck[1]), (0, s.hc[1]-S*.12, s.hc[2]-S*.14, nr*.95)], c, S*.3)]
        x = max(W*.34, lr*1.7)*stance; zfl = zf-D*.50; zhl = zh-hr*.1
        front = [(H-D*.50, zfl+H*.03), (e+D*.02, zfl-H*.04), (e*.30, zfl+H*.02), (pw*.33, zfl+H*.035)]
        hind = [(hy+hr*.1, zhl), (e*.98, zhl+H*.10), (e*.46, zhl-H*.11), (pw*.33, zhl-H*.08)]
        s.cl, s.paws = legs(leg or c, x, front, hind, [lr*2.1, lr*1.45, lr, lr*1.05], [lr*2.4, lr*1.6, lr*.98, lr*1.02], pw, step=(H*.05, H*.07),
                            thigh=(W*.30*thigh, hr*1.35*thigh), pc=paw_c or leg or c)
        s.x, s.zfl, s.zhl = x, zfl, zhl; s.rump = A([0, hy+hr*.45, -L/2+hr*.25])
        s.head(open_, flew, cheek, jaw)

    def P(s, x, y, z): return s.hc+A([x, y, z])*s.S
    def Pt(s, x, y, z): return tuple(float(q) for q in s.P(x, y, z))

    def head(s, open_, flew, cheek, jaw):
        S, c, ml, r0, r1, P = s.S, s.c, s.ml, s.r0, s.r1, s.P
        zt = s.zt = .40+ml; ym = s.ym = -.17
        h = [B("head_skull", s.hc, (S*1.02, S*.94, S*.98), c, S*.12), B("head_cheek", P(.23*cheek, -.17, .15), S*.55*cheek, c, S*.16, mirror="x"),
             T("head_muzzle", [(*P(0, ym+.02, .22), r0*S), (*P(0, ym-.02, zt), r1*S)], c, S*.14),
             T("head_jaw", [(*P(0, -.38, .16), .19*S*jaw), (*P(0, ym-r1*.55-(.21 if open_ else 0), zt-.08), r1*S*.56*jaw)], c, S*.08)]
        if flew: h.append(B("head_flew", P(r1*.62, ym-r1*.55, zt-.08), (S*r1*1.05, S*r1*(1.0+flew), S*r1*1.6), c, S*.07, mirror="x"))
        s.hd = h
        s.nose = [B("nose", P(0, ym+r1*.55, zt+r1*.74), (r1*1.12*S, r1*.82*S, r1*.72*S), "#1d1715", S*.015)]
        yl = ym-r1*(.42 if not flew else .7)
        m = [mouthline(h, [(P(0, 0, zt+r1*.55)[2], P(0, yl, 0)[1]), (P(0, 0, (zt+.4)/2)[2], P(0, yl-.03, 0)[1]), (P(0, 0, .42)[2], P(0, yl+.02, 0)[1])], r=.022*S, c="#2a1a14"),
             T("philtrum", [(*P(0, ym+r1*.3, zt+r1*.96), .018*S), (*P(0, ym-r1*.34, zt+r1*.90), .018*S)], "#2a1a14")]
        if open_:
            m = m[1:]+[B("maw", P(0, ym-r1*.78, zt-ml*.45), (r1*1.5*S, .28*S, max(ml*.85, .30)*S), "#5a2424"),
                       M("tongue", P(0, ym-r1*.75-.07, zt-.22), P(0, ym-r1*.75-.20, zt+r1*.18), r1*1.3*S, .095*S, "#e8737f", long=1.2)]
        if ml < .35 and not open_:
            F = Hide(h)
            def on(x, y):
                q, n = F.hits([(A([x*S, s.hc[1]+y*S, 30.]), A([0, 0, -1.]))]); return tuple(float(v) for v in q[0]+n[0]*.008*S)
            a, b = on(0, ym+r1*.10), on(0, ym-r1*.42)
            m = [T("philtrum", [(*a, .018*S), (*b, .018*S)], "#2a1a14"), T("mouth", [(*b, .019*S), (*on(r1*.40, ym-r1*.66), .019*S), (*on(r1*.72, ym-r1*.52), .015*S)], "#2a1a14", mirror="x")]
        s.mouth = m

    def eyes(s, az=30, el=10, r=.095, iris="#4a2a12", **k): return eye(s.hd, s.hc, az, el, r*s.S, iris, **k)
    def prick(s, c, inner, l=.75, w=.62, at=(.33, .34, -.06), rot=(-4, 10, -18)):
        return pointed_ear(s.Pt(*at), list(rot), l*s.S, w*s.S, c, inner, blend=.04*s.S)
    def hang(s, c, base, tip, w, t=.13, mid=None, out=(1, 0, .35)):
        return flap("head_ear", s.P(*base), s.P(*tip), w*s.S, t*s.S, c, mid=None if mid is None else s.P(*mid), out=out)
    def tail(s, pts, c, blend=.15):
        "points (dy, dz, r) from the rump"
        q = s.rump
        return [T("tail", [(0, q[1]+y, q[2]+z, r) for y, z, r in pts], c, blend)]
    def lobes(s, prefix, specs, c, blend=None): return locks(prefix, specs, c, s.S*.22 if blend is None else blend)
    def paint(s, n, parts_, spots, c, only=None, blend=.04, rise=.016):
        return patches(n, parts_, spots, c, rise, only=only, blend=blend)
    def socks(s, top, c, which=("leg_f", "leg_h")):
        return patches("socks_"+c[1:], s.cl, [box("low", [0, top/2-.1, 0], [8, top+.2, s.L+4], c, round=.25)], c, .014, only=list(which), blend=0)

    def soft(s, n, at, d, c, blend=None, **k): return B(n, at, d, c, s.S*.22 if blend is None else blend, **k)
    def fringe(s, n, a, b, w, d, c, blend=None, mir=False):
        "a flat soft sheet of long hair from a to b: w thick (x), d deep"
        return M(n, a, b, w, d, c, s.S*.16 if blend is None else blend, long=1.18, **({"mirror": "x"} if mir else {}))
    def make(s, about, coat, eyes, extra_coat=(), thick=None):
        return done(about, .1, s.core+s.hd, [*s.core, *s.cl, *s.hd, *coat, *s.paws, *extra_coat], s.hc+A([0, s.S*.28, 0]), s.S*1.02,
                    skin=s.nose+s.mouth, eyes=eyes, thick=thick or max(.09, s.S*.09), setting=("home",))

# ------------------------------------------------------------------ smooth and medium coats
@piece("german_shepherd")
def gsd():
    # 62 cm at the withers, back slopes to low hips, long bushy tail hanging, tall pricked ears, long muzzle
    tan, dk, pale = "#cf944c", "#35292a", "#e8bd80"
    d = Dog(tan, H=6.2, L=6.9, D=2.85, W=2.0, belly=3.35, lr=.30, pw=.92, hc=(7.55, .50), S=1.72, ml=.66, r0=.31, r1=.19, drop=.65, open_=True, thigh=1.05, neck=(.70, .05))
    ears = d.prick(dk, "#b98268", l=.86, w=.62, at=(.30, .34, -.08), rot=(-3, 12, -14))
    tail = d.tail([(0, 0, .42), (-1.5, -.75, .52), (-2.9, -1.0, .45), (-3.8, -1.55, .16)], tan)
    ruff = [T("body_lk_ruff", [(0, 5.6, 2.45, .72), (0, 4.6, 2.80, .92), (0, 3.6, 2.6, .50)], tan, .45)]
    sad = d.paint("saddle", d.core, [B("s", (0, 6.05, -.55), (4, 2.9, 5.0), dk), B("sh", (0, 6.3, 1.4), (3, 2.6, 2.8), dk)], dk, only=["body_ch", "body_ba", "body_h", "body_n"], blend=.3)
    mask = d.paint("mask", d.hd, [B("muz", d.P(0, -.16, .95), (d.S*.8, d.S*.75, d.S*1.15), dk), B("e", d.P(.23, .08, .42), (d.S*.33, d.S*.28, d.S*.4), dk, mirror="x"),
                                  T("brow", [(*d.P(0, .0, .55), .14*d.S), (*d.P(0, .50, .30), .09*d.S)], dk)], dk, blend=.12)
    tip = d.paint("tip", tail, [B("t", (0, d.rump[1]-3.4, d.rump[2]-1.45), (2, 1.9, 2), dk), B("top", (0, d.rump[1]-1.2, d.rump[2]-1.25), (1.2, 2.6, 1.0), dk)], dk, blend=.1)
    bib = d.paint("bib", d.core+ruff, [T("b", [(0, 5.6, 3.1, .18), (0, 4.4, 3.5, .70), (0, 3.2, 3.2, .35)], pale)], pale, only=["body_ch", "body_lk", "body_n"], blend=0)
    return d.make("German shepherd standing: tan dog with a black saddle and muzzle, tall pointed ears, sloping back, bushy low tail, open mouth.",
                  [ears, *ruff, *tail, sad, mask, tip, bib], d.eyes(az=28, el=9, r=.088, iris="#5a3414"))

@piece("beagle")
def beagle():
    # 37 cm, compact, deep chest, long hanging rounded ears, tail held upright with a white tip
    tan, dk, wh, ear = "#c8823c", "#2f2724", "#f5f0e6", "#a8602a"
    d = Dog(tan, H=3.7, L=4.1, D=1.75, W=1.45, belly=1.85, lr=.24, pw=.66, hc=(4.75, .25), S=1.42, ml=.50, r0=.30, r1=.23, flew=.15, neck=(.55, .0), leg=wh, stance=1.05)
    ears = d.hang(ear, (.46, .16, -.06), (.62, -.70, .14), .58, t=.12, mid=(.66, -.14, 0))
    tail = d.tail([(0, .1, .25), (.95, -.40, .19), (2.0, -.30, .14)], tan)
    tip = d.paint("tip", tail, [B("t", (0, d.rump[1]+2.0, d.rump[2]-.3), 1.25, wh)], wh, blend=0)
    sad = d.paint("saddle", d.core+tail, [B("s", (0, 3.55, -.75), (3, 2.2, 3.0), dk), B("t", (0, d.rump[1]+.5, d.rump[2]-.3), (1.2, 1.4, 1.2), dk)], dk, only=["body_ch", "body_ba", "body_h", "tail"], blend=0)
    white = d.paint("white", d.core+d.hd, [T("bib", [(0, 3.7, 2.25, .35), (0, 2.85, 2.3, .72), (0, 1.9, 1.9, .70)], wh), B("belly", (0, 1.7, .1), (1.5, .75, 3.0), wh),
                    B("muz", d.P(0, -.25, .80), (d.S*.72, d.S*.55, d.S*.72), wh), T("blaze", [(*d.P(0, -.05, .65), .19*d.S), (*d.P(0, .30, .45), .075*d.S), (*d.P(0, .55, .05), .05*d.S)], wh),
                    B("throat", d.P(0, -.55, .22), d.S*.65, wh)], wh, blend=.05, rise=.024)
    return d.make("Beagle standing: tan head with long hanging ears, white blaze, muzzle, chest and legs, black saddle and an upright tail with a white tip.",
                  [ears, *tail, sad, white, tip], d.eyes(az=31, el=9, r=.10, iris="#5a3216"))

@piece("dachshund")
def dachshund():
    # 23 cm at the withers, very long (2x height), chest almost to the ground, crooked short legs, long muzzle, long flat ears
    br, tan, ear = "#56403a", "#dc8a3a", "#48342e"
    d = Dog(br, H=2.55, L=5.3, D=1.75, W=1.45, belly=.95, lr=.21, pw=.62, hc=(3.95, .15), S=1.24, ml=.72, r0=.27, r1=.16, neck=(.46, .02), stance=1.05, paw_c="#dc8a3a")
    ears = d.hang(ear, (.46, .18, -.10), (.62, -.82, .06), .66, t=.11, mid=(.68, -.14, -.06))
    tail = d.tail([(0, .1, .20), (-.35, -.80, .13), (-.40, -1.55, .07)], br)
    low = d.socks(.62, tan)
    chest = d.paint("chest", d.core, [B("c", (.40, 1.45, 2.65), (.75, .85, .9), tan, mirror="x"), B("n", (0, 2.35, 2.95), (.55, 1.0, .9), tan)], tan, only=["body_ch", "body_ne"], blend=0)
    face = d.paint("face", d.hd, [B("muz", d.P(0, -.34, .80), (d.S*.8, d.S*.34, d.S*1.1), tan), B("ck", d.P(.30, -.26, .38), d.S*.34, tan, mirror="x"), B("brow", d.P(.22, .30, .40), d.S*.17, tan, mirror="x")], tan, blend=.04)
    return d.make("Dachshund standing: very long low black and tan dog on short legs, long muzzle, long hanging ears, tan brow dots, thin tail.",
                  [ears, *tail, low, chest, face], d.eyes(az=33, el=9, r=.10, iris="#6a3812"))

@piece("husky")
def husky():
    # 56 cm, medium, thick coat, erect triangle ears, tail curled over the back, face mask, pale blue eyes
    gr, dk, wh = "#8d9097", "#3a3c44", "#f3f1ec"
    d = Dog(gr, H=5.6, L=6.0, D=2.55, W=1.95, belly=3.05, lr=.30, pw=.90, hc=(7.0, .40), S=1.78, ml=.52, r0=.31, r1=.20, open_=True, neck=(.78, .08), leg=wh, cheek=1.12)
    ears = d.prick(dk, "#d9a8a2", l=.62, w=.58, at=(.31, .34, -.05), rot=(-5, 12, -18))
    tail = d.tail([(0, .2, .45), (1.2, -.75, .72), (2.25, .05, .68), (1.7, 1.15, .28)], gr)
    ruff = [T("body_lk_ruff", [(0, 5.5, 2.4, .80), (0, 4.4, 2.75, 1.0), (0, 3.25, 2.55, .55)], gr, .45),
            d.soft("head_lk", d.P(.34, -.30, -.02), d.S*.46, wh, mirror="x")]
    back = d.paint("back", d.core, [B("saddle", (0, 5.55, -.6), (3, 1.9, 4.4), dk), B("nape", (0, 6.2, 1.6), (2.6, 2.6, 2.4), dk)], dk, only=["body_ch", "body_ba", "body_h", "body_n"], blend=.2)
    cap = d.paint("cap", d.hd, [B("cap", d.P(0, .40, -.05), (d.S*1.4, d.S*.72, d.S*1.3), dk)], dk, blend=0)
    white = d.paint("white", d.core+d.hd+tail+ruff, [T("chest", [(0, 5.4, 2.9, .30), (0, 4.0, 3.2, 1.05), (0, 2.7, 2.6, .85)], wh), B("belly", (0, 2.6, 0), (2.0, 1.2, 4.8), wh),
                    B("muz", d.P(0, -.28, .75), (d.S*.85, d.S*.66, d.S*1.0), wh), B("ck", d.P(.33, -.20, .36), d.S*.55, wh, mirror="x"),
                    B("brow", d.P(.21, .26, .43), (d.S*.20, d.S*.17, d.S*.3), wh, mirror="x", rotate=[0, 0, 20]),
                    T("blaze", [(*d.P(0, -.05, .72), .12*d.S), (*d.P(0, .30, .48), .06*d.S), (*d.P(0, .46, .34), .03*d.S)], wh),
                    B("plume", (0, d.rump[1]+2.2, d.rump[2]+.3), (2.6, 2.2, 3.2), wh)], wh, only=["body", "head_", "tail"], rise=.028)
    return d.make("Siberian husky standing: grey and black coat, white face mask with a dark cap, pale blue eyes, erect ears, white chest and legs, bushy tail curled over the back.",
                  [ears, *ruff, *tail, back, cap, white], d.eyes(az=29, el=8, r=.09, iris="#7fbce0", rim="#1c1a1c"))

@piece("corgi")
def corgi():
    # Pembroke, 29 cm, long low sturdy body, very short legs, fox face, very big upright ears, no visible tail
    og, wh = "#dd954a", "#f6f1e6"
    d = Dog(og, H=3.05, L=4.7, D=1.85, W=1.70, belly=1.15, lr=.27, pw=.68, hc=(4.15, .20), S=1.55, ml=.48, r0=.29, r1=.17, open_=True, neck=(.66, .06), leg=wh, stance=1.02, cheek=1.12)
    ears = d.prick(og, "#e8b0a0", l=.84, w=.70, at=(.32, .32, -.08), rot=(-4, 14, -24))
    rump = [B("body_rump", (0, 2.15, -1.55), (1.85, 1.6, 1.75), og, .35), T("tail", [(0, d.rump[1], d.rump[2]+.1, .36), (0, d.rump[1]-.25, d.rump[2]-.35, .20)], og, .2)]
    ruff = [T("body_lk_ruff", [(0, 3.0, 1.9, .55), (0, 2.25, 2.1, .80), (0, 1.55, 1.85, .50)], og, .35)]
    white = d.paint("white", d.core+ruff+d.hd, [T("bib", [(0, 3.2, 2.5, .30), (0, 2.3, 2.6, .80), (0, 1.3, 2.2, .75)], wh), B("belly", (0, 1.05, .1), (1.6, .9, 3.4), wh),
                    B("muz", d.P(0, -.29, .72), (d.S*.78, d.S*.56, d.S*.88), wh), B("ck", d.P(.30, -.30, .34), d.S*.42, wh, mirror="x"),
                    T("blaze", [(*d.P(0, -.06, .70), .13*d.S), (*d.P(0, .30, .47), .055*d.S), (*d.P(0, .52, .16), .04*d.S)], wh), B("throat", d.P(0, -.55, .15), d.S*.75, wh)], wh, rise=.024)
    pale = d.paint("thigh", d.core+rump, [B("p", (0, 1.4, -1.9), (2.6, 1.1, 2.0), "#efc78a")], "#efc78a", only=["body_h", "body_ru"], blend=0)
    return d.make("Corgi standing: long low orange dog on very short white legs, big upright ears, white blaze, muzzle and chest, open smiling mouth, fluffy rump.",
                  [ears, *ruff, *rump, white, pale], d.eyes(az=28, el=9, r=.095, iris="#4a2a12"))

def tanpoints(d, tan, legtop):
    low = d.socks(legtop*.62, tan)
    front_ = patches("points_front", d.cl, [box("f", [0, legtop/2, d.zfl+d.H*.02+1.0], [8, legtop, 2.0], tan, round=.3), box("h", [0, legtop*.4, d.zhl-d.H*.10+1.0], [8, legtop*.8, 2.0], tan, round=.3)], tan, .02, only=["leg_f", "leg_h"], blend=0)
    chest = d.paint("chest", d.core, [T("c", [(d.W*.19, d.H-d.D*.58, d.zf-d.D*.02, d.D*.085), (d.W*.38, d.H-d.D*.46, d.zf-d.D*.10, d.D*.12)], tan, mirror="x")], tan, only=["body_ch"], blend=0)
    face = d.paint("face", d.hd, [B("muz", d.P(0, -.36, d.zt-.18), (d.S*.9, d.S*.36, d.S*(d.ml+.35)), tan), B("ck", d.P(.31, -.26, .34), d.S*.33, tan, mirror="x"),
                                  B("brow", d.P(.23, .31, .40), d.S*.17, tan, mirror="x")], tan, blend=.04)
    return [low, front_, chest, face]

@piece("rottweiler")
def rottweiler():
    # 65 cm, heavy: broad deep chest, thick neck, big broad head, short deep muzzle, small triangle drop ears, short low tail
    bk, tan = "#474140", "#cc7a2e"
    d = Dog(bk, H=6.4, L=6.8, D=3.15, W=2.55, belly=3.3, lr=.40, pw=1.15, hc=(7.5, .55), S=2.15, ml=.40, r0=.34, r1=.25, flew=.25, neck=(1.0, .10), cheek=1.15, open_=True, thigh=1.05, paw_c="#cc7a2e")
    ears = d.hang(bk, (.40, .30, -.06), (.62, -.20, .28), .46, t=.11, mid=(.66, .24, .04))
    tail = d.tail([(0, .1, .42), (-.9, -.55, .34), (-1.9, -.75, .15)], bk)
    return d.make("Rottweiler standing: heavy black dog with tan points on brow, muzzle, chest and legs, broad head, small folded ears, deep chest.",
                  [ears, *tail, *tanpoints(d, tan, 2.35)], d.eyes(az=29, el=11, r=.078, iris="#5a3010"))

@piece("doberman")
def doberman():
    # 68 cm, lean square athlete: deep narrow chest, strongly tucked waist, long neck, long wedge muzzle, tall cropped ears, docked tail up
    bk, tan = "#453f40", "#c8722a"
    d = Dog(bk, H=6.8, L=6.5, D=3.05, W=1.85, belly=4.35, lr=.29, pw=.90, hc=(8.95, .30), S=1.62, ml=.74, r0=.29, r1=.18, neck=(.64, .02), thigh=1.1, paw_c="#c8722a")
    ears = d.prick(bk, "#8a5a4a", l=.98, w=.46, at=(.33, .36, -.10), rot=(-3, 10, -12))
    tail = d.tail([(0, .15, .28), (.55, -.45, .17), (.95, -.60, .10)], bk)
    return d.make("Doberman standing: lean black and tan dog with a deep chest, tucked waist, long neck and muzzle, tall pointed cropped ears and a short tail.",
                  [ears, *tail, *tanpoints(d, tan, 2.7)], d.eyes(az=31, el=9, r=.082, iris="#5a3010"))

@piece("boxer_dog")
def boxer():
    # 60 cm, square muscular, deep chest, tucked waist, very short broad blunt muzzle with deep flews, folded ears high, docked tail up
    fw, dk, wh = "#cc8244", "#3a2a24", "#f5f0e8"
    d = Dog(fw, H=6.0, L=5.8, D=2.75, W=2.15, belly=3.6, lr=.32, pw=.95, hc=(7.65, .35), S=1.95, ml=.14, r0=.36, r1=.29, flew=.45, neck=(.80, .03), cheek=1.05, jaw=1.15, thigh=1.1, paw_c="#f5f0e8")
    ears = d.hang(fw if False else "#8e5028", (.38, .38, -.06), (.70, -.14, .26), .42, t=.11, mid=(.68, .36, .02))
    tail = d.tail([(0, .15, .28), (.60, -.35, .20), (.95, -.40, .15)], fw)
    mask = d.paint("mask", d.hd, [B("muz", d.P(0, -.26, .66), (d.S*.95, d.S*.7, d.S*.55), dk), B("e", d.P(.22, .07, .42), (d.S*.28, d.S*.22, d.S*.34), dk, mirror="x")], dk, blend=.1)
    white = d.paint("white", d.core+d.hd, [T("bib", [(0, 5.9, 2.85, .22), (0, 4.7, 3.15, .72), (0, 3.3, 2.7, .55)], wh), B("throat", d.P(0, -.72, .05), d.S*.62, wh),
                    T("blaze", [(*d.P(0, .02, .66), .075*d.S), (*d.P(0, .28, .48), .045*d.S), (*d.P(0, .46, .32), .03*d.S)], wh), B("chin", d.P(0, -.50, .55), (d.S*.34, d.S*.2, d.S*.3), wh)], wh, blend=.05, rise=.026)
    socks = d.socks(.75, wh)
    return d.make("Boxer standing: muscular fawn dog with a short broad black muzzle, drooping flews, small folded ears, white chest and feet, short upright tail.",
                  [ears, *tail, mask, white, socks], d.eyes(az=29, el=10, r=.085, iris="#4a2410"))

@piece("great_dane")
def great_dane():
    # 80 cm, tall and square: long legs, long arched neck, long blocky muzzle with flews, tall cropped ears, long thin tail
    fw, dk = "#d8a266", "#4a3a34"
    d = Dog(fw, H=8.0, L=7.9, D=3.6, W=2.4, belly=4.8, lr=.37, pw=1.12, hc=(10.7, .35), S=1.98, ml=.54, r0=.31, r1=.25, flew=.4, neck=(.82, .0), jaw=1.05, thigh=1.05)
    ears = d.prick(fw, "#7a5044", l=.86, w=.40, at=(.34, .36, -.10), rot=(-3, 10, -13))
    tail = d.tail([(0, .1, .36), (-1.8, -.85, .24), (-3.6, -.90, .15), (-4.4, -1.55, .09)], fw)
    mask = d.paint("mask", d.hd, [B("muz", d.P(0, -.25, .86), (d.S*.9, d.S*.82, d.S*.75), dk), B("e", d.P(.23, .08, .43), (d.S*.30, d.S*.24, d.S*.36), dk, mirror="x"), B("ear", d.P(.42, .80, -.1), d.S*.5, dk, mirror="x")], dk, blend=.12)
    return d.make("Great Dane standing: very tall fawn dog with long legs, long neck, black mask and square muzzle, tall pointed ears and a long thin tail.",
                  [ears, *tail, mask], d.eyes(az=30, el=10, r=.078, iris="#4a2a12"))

@piece("greyhound")
def greyhound():
    # 72 cm, very deep narrow chest, extreme tuck, thin long legs, long thin neck, long pointed muzzle, small folded-back rose ears, whip tail
    gr, wh = "#c0bcb6", "#f6f3ec"
    d = Dog(gr, H=7.2, L=6.9, D=3.3, W=1.55, belly=5.05, lr=.21, pw=.68, hc=(9.85, .35), S=1.30, ml=.92, r0=.27, r1=.13, neck=(.46, .0), stance=1.15, cheek=.85, thigh=1.35, jaw=.8)
    ears = d.hang("#a39d98", (.34, .36, -.16), (.72, .40, -.66), .30, t=.10, mid=(.58, .60, -.36), out=(.4, 1, 0))
    tail = d.tail([(0, .1, .25), (-1.9, -.75, .15), (-3.7, -.55, .11), (-4.3, -1.35, .08)], gr)
    bib = d.paint("bib", d.core, [B("b", (0, 4.7, 3.35), (1.0, 1.7, 1.1), wh), B("n", (0, 7.4, 3.5), (.55, 2.2, 1.0), wh)], wh, only=["body_ch", "body_ne"], blend=.3)
    toes = d.socks(.30, "#e8e4dc")
    return d.make("Greyhound standing: slim grey dog with a very deep chest, tightly tucked waist, long thin legs and neck, long pointed muzzle, small folded ears and whip tail.",
                  [ears, *tail, bib, toes], d.eyes(az=38, el=10, r=.10, iris="#4a2a12"), thick=.1)

# ------------------------------------------------------------------ long coats
@piece("golden_retriever")
def golden():
    # 57 cm, sturdy, long golden coat: feathered chest, belly, legs and tail, soft hanging ears
    g, pale, ear = "#ecbc72", "#f6d69c", "#dca258"
    d = Dog(g, H=5.7, L=6.2, D=2.65, W=2.15, belly=2.95, lr=.33, pw=.98, hc=(7.05, .45), S=1.85, ml=.50, r0=.32, r1=.23, open_=True, neck=(.80, .08), flew=.1)
    ears = d.hang(ear, (.46, .20, -.08), (.60, -.56, .10), .60, t=.14, mid=(.68, -.06, -.02))
    tail = d.tail([(0, .1, .45), (-.55, -1.1, .50), (-1.15, -2.05, .34), (-1.3, -2.6, .10)], g)
    fur = [T("body_lk_bib", [(0, 4.8, 2.5, .55), (0, 3.9, 2.85, .85), (0, 3.0, 2.75, .50)], g, .4),
           d.fringe("body_lk_belly", (0, 3.0, 1.9), (0, 3.15, -1.6), 1.5, 1.15, g),
           d.fringe("leg_lk_f", (.78, 3.2, 1.45), (.76, 1.5, 1.35), .30, .60, pale, mir=True),
           d.fringe("leg_lk_h", (.85, 3.9, -2.75), (.80, 2.1, -3.45), .50, 1.0, pale, mir=True)]
    plume = [d.fringe("tail_plume", (0, d.rump[1]-.55, d.rump[2]-.55), (0, d.rump[1]-1.75, d.rump[2]-2.45), .55, 1.15, pale, .25)]
    light = d.paint("light", d.core+d.hd+fur, [T("b", [(0, 5.2, 3.0, .18), (0, 3.9, 3.5, .80), (0, 2.6, 3.0, .35)], pale), B("muz", d.P(0, -.34, .72), (d.S*.7, d.S*.4, d.S*.8), pale)], pale, only=["body_ch", "body_lk", "head_m", "head_j"], blend=.2)
    return d.make("Golden retriever standing: sturdy golden dog with a long soft coat feathering at chest, belly, legs and tail, hanging ears and a friendly open mouth.",
                  [ears, *fur, *tail, *plume, light], d.eyes(az=29, el=10, r=.085, iris="#3c2010"))

@piece("border_collie")
def collie():
    # 53 cm, light agile build, black and white: blaze, ruff, chest, legs and tail tip white; ears half-pricked with folded tips
    bk, wh = "#474247", "#f5f2ea"
    d = Dog(bk, H=5.3, L=5.9, D=2.4, W=1.75, belly=2.95, lr=.27, pw=.82, hc=(6.7, .40), S=1.60, ml=.60, r0=.29, r1=.18, open_=True, neck=(.68, .06), leg=wh)
    ears = d.prick(bk, "#9a6a62", l=.62, w=.56, at=(.33, .33, -.06), rot=(2, 10, -30))
    tips = [M("head_tip", d.P(.64, .82, -.04), d.P(.74, .66, .28), d.S*.24, d.S*.10, bk, .03, mirror="x")]
    tail = d.tail([(0, .1, .40), (-1.3, -.85, .55), (-2.3, -1.45, .45), (-2.45, -2.25, .14)], bk)
    fur = [T("body_lk_ruff", [(0, 5.3, 1.95, .75), (0, 4.3, 2.45, 1.0), (0, 3.2, 2.45, .55)], wh, .45),
           d.soft("body_lk_mane", (.45, 5.2, 1.95), (1.2, 2.3, 1.5), wh, .4, mirror="x"),
           d.fringe("body_lb", (0, 2.85, 1.3), (0, 3.0, -1.2), 1.35, 1.0, bk),
           d.fringe("leg_lk_f", (.64, 2.7, 1.55), (.62, 1.35, 1.45), .24, .48, wh, mir=True),
           d.fringe("leg_lk_h", (.70, 3.6, -2.55), (.68, 2.0, -3.25), .48, .90, bk, mir=True)]
    white = d.paint("white", d.core+d.hd+fur+tail, [B("front", (0, 4.3, 3.25), (3.2, 3.6, 2.2), wh), B("collar", (0, 5.55, 2.35), (3.4, 1.5, 1.4), wh, rotate=[35, 0, 0]),
                    B("muz", d.P(0, -.25, .82), (d.S*.72, d.S*.65, d.S*.85), wh), B("chin", d.P(0, -.50, .35), d.S*.55, wh),
                    T("blaze", [(*d.P(0, -.03, .76), .15*d.S), (*d.P(0, .30, .48), .07*d.S), (*d.P(0, .55, .05), .05*d.S)], wh),
                    B("tip", (0, d.rump[1]-2.55, d.rump[2]-2.25), 1.5, wh)], wh, only=["body_ch", "body_ne", "body_lk", "head_", "tail"], rise=.028)
    return d.make("Border collie standing: black and white dog with a white blaze, muzzle, ruff, chest and legs, half-folded ears, feathered coat and a white-tipped tail.",
                  [ears, *tips, *fur, *tail, white], d.eyes(az=30, el=10, r=.092, iris="#8a5418"))

@piece("saint_bernard")
def bernard():
    # 75 cm, massive: huge broad head, short deep muzzle with flews, hanging ears, thick legs, big paws, heavy tail; white with red-brown
    wh, br, dk = "#f3efe6", "#a5592a", "#4a3026"
    d = Dog(wh, H=7.4, L=8.0, D=3.6, W=3.0, belly=3.65, lr=.50, pw=1.45, hc=(8.85, .65), S=2.55, ml=.34, r0=.34, r1=.27, flew=.35, open_=True, neck=(1.25, .12), cheek=1.12)
    ears = d.hang(dk, (.46, .20, -.08), (.64, -.48, .12), .55, t=.15, mid=(.70, -.02, 0))
    tail = d.tail([(0, .1, .60), (-1.8, -.95, .66), (-3.2, -1.15, .55), (-3.9, -1.9, .18)], wh)
    fur = [T("body_lk_bib", [(0, 7.2, 3.3, 1.0), (0, 5.6, 3.8, 1.35), (0, 3.9, 3.5, .80)], wh, .6),
           d.fringe("body_lk_belly", (0, 3.9, 2.4), (0, 4.1, -2.0), 2.3, 1.4, wh),
           d.fringe("leg_lk_f", (1.1, 4.0, 1.9), (1.07, 2.0, 1.75), .45, .85, wh, mir=True),
           d.fringe("leg_lk_h", (1.15, 5.0, -3.4), (1.1, 2.8, -4.3), .70, 1.3, wh, mir=True)]
    saddle = d.paint("saddle", d.core+tail, [B("s", (0, 7.0, -1.3), (5, 4.2, 5.6), br), B("h", (0, 5.6, -3.3), (4.5, 3.6, 2.6), br), B("sh", (1.5, 6.2, .9), (1.8, 3.0, 2.4), br, mirror="x"), B("t", (0, d.rump[1]-1.0, d.rump[2]-.8), (2.0, 2.6, 1.8), br)],
                     br, only=["body_ch", "body_ba", "body_h", "tail"], blend=.4, rise=.03)
    cap = d.paint("cap", d.hd, [B("side", d.P(.36, .14, .06), (d.S*.62, d.S*.82, d.S*.95), br, mirror="x")], br, blend=.1, rise=.022)
    mask = d.paint("mask", d.hd, [B("e", d.P(.23, .09, .42), (d.S*.34, d.S*.30, d.S*.36), dk, mirror="x")], dk, blend=0, rise=.034)
    blaze = d.paint("blaze", d.hd, [T("b", [(*d.P(0, .0, .66), .16*d.S), (*d.P(0, .30, .48), .085*d.S), (*d.P(0, .50, .10), .06*d.S)], wh)], wh, blend=0, rise=.05)
    return d.make("Saint Bernard standing: massive white and red-brown dog with a big head, white blaze and muzzle, dark hanging ears, deep flews, thick coat and heavy tail.",
                  [ears, *fur, *tail, saddle, cap, mask, blaze], d.eyes(az=28, el=10, r=.072, iris="#4a2410"), thick=.3)

@piece("shih_tzu")
def shih_tzu():
    # 26 cm, small long-coated: round head, flat face, big round eyes, long ears and moustache, skirt to the ground, plumed tail over the back
    wh, tan, br = "#f4f0e8", "#cda87c", "#8a6a50"
    d = Dog(wh, H=2.55, L=3.3, D=1.55, W=1.55, belly=.90, lr=.27, pw=.66, hc=(3.15, .12), S=1.55, ml=.06, r0=.27, r1=.17, neck=(.66, .14), cheek=1.05, stance=1.0)
    ears = d.hang(br, (.40, .20, -.06), (.56, -.62, .10), .62, t=.22, mid=(.66, -.10, 0))
    ear2 = d.paint("eartip", [ears], [B("t", d.P(.62, .12, 0), d.S*.6, tan, mirror="x")], tan, blend=0)
    tail = d.tail([(0, .15, .25), (.95, -.25, .34), (1.25, .45, .40), (.75, 1.05, .16)], wh)
    fur = [B("body_lk_skirt", (0, 1.35, -.15), (1.9, 1.75, 2.9), wh, .3), T("body_lk_bib", [(0, 2.6, .85, .55), (0, 1.75, 1.25, .78), (0, .80, 1.20, .45)], wh, .3),
           d.fringe("leg_lk_f", (.55, 1.4, 1.15), (.56, .34, 1.35), .55, .66, wh, .14, mir=True), d.fringe("leg_lk_h", (.62, 1.45, -1.25), (.62, .34, -1.40), .60, .85, wh, .14, mir=True)]
    st = [M("head_st", d.P(.07, -.17, .46), d.P(.34, -.52, .34), d.S*.24, d.S*.22, wh, .08, long=1.2, mirror="x")]
    top = [M("head_top", d.P(.02, .54, .16), d.P(.42, .28, .14), d.S*.24, d.S*.44, wh, .1, long=1.15, nrm=(0, 1, 0), mirror="x")]
    coat_t = d.paint("tan", d.core+tail, [B("back", (0, 2.6, -1.0), (2.6, 1.3, 1.9), tan), B("t", (0, d.rump[1]+.3, d.rump[2]), (1.2, 1.3, 1.0), tan)], tan, only=["body_ch", "body_ba", "body_h", "tail"], blend=.15)
    face = d.paint("face", d.hd, [B("e", d.P(.30, .14, .30), (d.S*.42, d.S*.50, d.S*.5), tan, mirror="x")], tan, blend=0)
    return d.make("Shih tzu standing: small long-coated white and tan dog with a round head, flat face, big dark eyes, moustache, long ears, coat to the ground and a plumed tail.",
                  [ears, ear2, *fur, *st, *top, *tail, coat_t, face], d.eyes(az=27, el=4, r=.115, iris="#2a180e"))

@piece("yorkshire_terrier")
def yorkie():
    # 23 cm, tiny: tan head and legs, steel-grey silky body coat, V-shaped pricked ears, short muzzle with long beard
    tan, st, tl = "#d29a58", "#7c808a", "#dfa862"
    d = Dog(tan, H=2.3, L=2.8, D=1.12, W=1.0, belly=1.05, lr=.16, pw=.42, hc=(3.0, .14), S=1.24, ml=.22, r0=.27, r1=.16, neck=(.40, .03))
    ears = d.prick(tan, "#a8705a", l=.56, w=.56, at=(.33, .33, -.06), rot=(-3, 12, -24))
    body = d.paint("steel", d.core, [B("s", (0, 2.15, -.35), (2.2, 1.7, 3.0), st)], st, only=["body_ch", "body_ba", "body_h"], blend=0, rise=.02)
    fur = [d.fringe("body_lk", (.36, 1.12, .75), (.38, .98, -1.05), .50, 1.25, st, .14, mir=True),
           T("body_lt_bib", [(0, 2.05, .80, .28), (0, 1.55, 1.05, .40), (0, .95, .95, .22)], tl, .18),
           d.fringe("leg_lk_f", (.36, 1.1, .80), (.36, .30, .86), .34, .40, tl, .08, mir=True), d.fringe("leg_lk_h", (.40, 1.2, -1.0), (.40, .34, -1.15), .36, .48, tl, .08, mir=True)]
    beard = [B("head_st", d.P(.12, -.34, .43), (d.S*.40, d.S*.38, d.S*.38), tl, .1*d.S, mirror="x"),
             M("head_side", d.P(.34, -.02, .10), d.P(.50, -.62, .06), d.S*.26, d.S*.44, tl, .1*d.S, long=1.2, mirror="x"),
             M("head_chin", d.P(.06, -.34, .34), d.P(.10, -.80, .24), d.S*.30, d.S*.32, tl, .1*d.S, long=1.2, mirror="x")]
    top = [B("head_top", d.P(0, .36, .14), (d.S*.46, d.S*.32, d.S*.50), tl, .1)]
    tail = d.tail([(0, .1, .20), (.75, -.40, .17), (1.35, -.35, .06)], st)
    face = d.paint("face", d.hd, [B("muz", d.P(0, -.25, .62), (d.S*.62, d.S*.42, d.S*.55), "#b87a3a")], "#b87a3a", blend=0)
    return d.make("Yorkshire terrier standing: tiny dog with a tan head and legs, long steel-grey back coat, pointed ears, short muzzle with a beard and a raised tail.",
                  [ears, body, *fur, *beard, *top, *tail, face], d.eyes(az=27, el=6, r=.105, iris="#2a180e"), thick=.09)

@piece("pomeranian")
def pomeranian():
    # 22 cm, a ball of fur: huge ruff, small fox face, tiny pricked ears, slim short legs, big plume curled over the back
    og, cr, pl = "#f2a852", "#fad498", "#fbe8c2"
    d = Dog(og, H=2.35, L=2.5, D=1.5, W=1.6, belly=.90, lr=.19, pw=.46, hc=(3.15, .08), S=1.28, ml=.22, r0=.24, r1=.13, open_=True, neck=(.62, .12), cheek=1.08, stance=1.0)
    ears = d.prick(og, "#c87a50", l=.46, w=.46, at=(.34, .34, -.04), rot=(-3, 12, -24))
    ruff = [B("body_ruff", (0, 2.05, .65), (2.15, 1.95, 1.6), og, .3), B("body_back", (0, 1.95, -.5), (1.85, 1.65, 1.8), og, .35), B("head_mane", d.P(0, -.22, -.18), (d.S*1.40, d.S*1.12, d.S*.95), og, .22)]
    fur = [B("body_lk_bib", (0, 1.55, .95), (1.75, 1.55, 1.25), og, .25), B("body_lk_side", (.55, 1.75, .25), (1.25, 1.55, 1.5), og, .18, mirror="x"),
           B("body_lk_hip", (.45, 1.45, -.75), (1.15, 1.45, 1.25), og, .15, mirror="x"), B("head_lk", d.P(.45, -.30, -.12), d.S*.62, og, .12, mirror="x")]
    for i, (a, b) in enumerate((((.55, -.34, -.10), (.93, -.62, -.12)), ((.48, -.10, -.14), (.86, -.14, -.20)))):
        fur.append(T(f"head_lk{i}", [(*d.P(*a), .25), (*(d.P(*a)*.3+d.P(*b)*.7), .15)], og, .2, mirror="x"))
    for i, (x, y, z, x1, y1, z1) in enumerate(((.25, 1.35, 1.35, .30, .66, 1.62), (.72, 1.45, .95, .98, .85, 1.15), (.90, 1.75, .25, 1.36, 1.30, .20), (.80, 1.40, -.70, 1.10, .80, -.95), (.40, 2.1, -1.15, .55, 1.75, -1.75), (.35, 1.2, -1.0, .45, .70, -1.40))):
        fur.append(T(f"body_lk{i}", [(x, y, z, .38), (x*.25+x1*.75, y*.25+y1*.75, z*.25+z1*.75, .20)], og, .3, mirror="x"))
    tail = [T("tail", [(0, 2.3, -1.15, .34), (0, 3.35, -1.55, .66), (0, 3.80, -.70, .62), (0, 3.25, -.05, .24)], pl, .25)]
    pale = d.paint("cream", d.core+d.hd+ruff+fur, [T("bib", [(0, 2.6, 1.45, .20), (0, 1.8, 1.75, .62), (0, .95, 1.45, .40)], cr), B("muz", d.P(0, -.28, .55), (d.S*.62, d.S*.45, d.S*.6), pl),
                    B("brow", d.P(.21, .25, .42), d.S*.16, pl, mirror="x")], cr, only=["body_ru", "body_lk_b", "head_m", "head_j"], blend=.15, rise=.022)
    return d.make("Pomeranian standing: tiny round orange dog with a huge fluffy ruff, small pointed ears, fox face, smiling mouth and a pale plume curled over its back.",
                  [*ruff, ears, *fur, *tail, pale], d.eyes(az=26, el=6, r=.092, iris="#22140c"), thick=.09)

run(__file__)
