"""Grow sheet 26, rows 5-6 (whales, seals and small animals) and the repair of reindeer_with_red_nose. python tools/designs/gr_26c.py [id ...]
Design units are free per animal; K = metres per unit gives life size."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
from animal_kit import *
from beasts import euler
from ev2_b36 import B, T, M, eye, paw, pointed_ear, surface, body_rays, mouthline
from ev2_b36 import front as fray, side as sray
from gr_16b import done, fline, claws
from grow_kit import piece, run, layer, lathe, OUT
OUT.clear()

def both(f): return f(1, "r")+f(-1, "l")
def basis(nrm, up=(0, 1, 0)):
    "rotation that puts the third axis along nrm"
    z = unit(A(nrm)); y = A(up)-z*(z@A(up)); y = unit(y)
    return euler(np.column_stack([np.cross(y, z), y, z]))
def E(n, at, d, c, blend=0, rot=(0, 0, 0), **k): return ball(n, R(at), R(d), c, blend=blend, rotate=list(rot), **k)
def blade(n, pts, th, c, nrm, blend=.08, soft=.02, **k):
    "flat fin: outline from a tapering spline (x, y, z, r), cut to a slab th thick across nrm"
    mid = np.mean([p[:3] for p in pts], 0); big = 3*max(math.dist(pts[0][:3], p[:3])+p[3] for p in pts)
    return grp(n, [T("o", pts, c), E("lens", mid, (big, big, th), c, soft, basis(nrm, (1, 0, 0) if abs(unit(A(nrm))[1]) > .7 else (0, 1, 0)), mode="intersect")], blend=blend, **k)
def line(n, sh, rays, r, c, lift=.2, **k):
    "tube lying on the skin where the rays hit"
    q, nn = Hide(sh).hits(rays)
    return T(n, [(*(a+b*r*lift), r) for a, b in zip(q, nn)], c, **k)
def round_ear(at, rot, d, t, c, inner, blend=.08, n="head_ear"):
    "round dished ear pair: d across, t thick"
    return grp(n, [E("shell", (0, .38*d, 0), (d, d*1.05, t), c), E("cup", (0, .42*d, .55*t), (.68*d, .72*d, .75*t), inner, .03*d, mode="sub")], at=R(at), rotate=list(rot), blend=blend, mirror="x")
def toes(n, x, y, z, c, r, L, spread, sx, k=(-1, 0, 1), yb=None):
    "little fingers splayed forward from a wrist"
    yb = y if yb is None else yb
    return [T(f"{n}{i}", [(x, yb, z, r*1.15), (x+sx*.0+a*spread*.6, y*.8, z+L*.6, r), (x+a*spread, r, z+L-abs(a)*L*.18, r*.75)], c, r*.5) for i, a in enumerate(k)]

# ================================================================== whales: 10 units long, nose at +z
def fluke(y, z, span, chord, th, c, tilt=18, under=None, notch=.0):
    "two swept lobes at the end of the tail"
    up = (0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))
    d = math.tan(math.radians(tilt))
    P = lambda x, back, r: (x, y+back*d, z-back, r)
    out = [blade("fluke", [P(0, -.15, .38*chord), P(.30*span, .25*chord, .34*chord), P(.66*span, .62*chord, .20*chord), P(span, 1.08*chord, .04*chord)], th, c, up, blend=.14, mirror="x")]
    if under: out.append(blade("fluke_under", [(p[0], p[1]-th*.33, p[2], p[3]*.72) for p in (P(.12, .02*chord, .38*chord), P(.30*span, .28*chord, .34*chord), P(.66*span, .65*chord, .2*chord))], th*.55, under, up, blend=0, mirror="x"))
    return out

@piece("beluga_whale")
def beluga():   # 4.5 m
    w, sh, dk = "#eef0ee", "#d8dcdb", "#8d9598"
    core = [T("body_trunk", [(0, 2.05, 3.0, 1.02), (0, 2.1, 1.4, 1.30), (0, 2.05, -.2, 1.24), (0, 2.15, -1.7, .82), (0, 2.65, -3.0, .46), (0, 3.35, -4.0, .24), (0, 3.6, -4.45, .17)], w),
            E("head_base", (0, 2.02, 3.25), (1.85, 1.80, 2.0), w, .3)]
    head = [E("head_melon", (0, 2.50, 3.62), (1.55, 1.50, 1.45), w, .22),
            T("head_beak", [(0, 1.78, 3.85, .52), (0, 1.66, 4.62, .30), (0, 1.66, 4.88, .22)], w, .14),
            T("head_jaw", [(0, 1.38, 3.45, .50), (0, 1.40, 4.55, .22)], w, .14)]
    ridge = [blade("ridge", [(0, 3.1, -.2, .42), (0, 3.34, -.75, .24), (0, 3.02, -1.55, .12)], .34, w, (1, 0, 0), blend=.28)]
    flip = [blade("leg_flipper", [(.92, 1.35, 1.9, .34), (1.55, .92, 1.60, .46), (2.08, .55, 1.15, .36), (2.38, .42, .78, .18)], .24, w, (.45, .89, .1), blend=.16, mirror="x")]
    tail = fluke(3.62, -4.35, 1.55, .95, .22, w, 20)
    hb = core+head
    mouth = [mouthline(hb, [(4.93, 1.70), (4.45, 1.53), (3.95, 1.50), (3.55, 1.68)], r=.045, c="#6d7476")]
    crease = [line("crease", hb, [sray(1)(z, y) for z, y in ((2.30, 2.9), (2.15, 2.2), (2.25, 1.55), (2.45, 1.10))], .05, sh, -.2, mirror="x")]
    q, n = Hide(hb).hits([sray(1)(3.55, 2.05)])
    eyes = [E("eyering", q[0]-n[0]*.05, (.20, .34, .40), dk, mirror="x"), B("eye", q[0]+n[0]*.01, .20, "#121416", mirror="x"), B("glint", q[0]+n[0]*.10+A([0, .05, .03]), .05, "#ffffff", mirror="x")]
    blow = [E("blowhole", (0, 3.22, 3.45), (.26, .14, .12), "#7d8688", .02, mode="sub")]
    return done("Beluga whale swimming: all white, rounded bulging forehead, short smiling beak, small dark eyes, two paddle flippers, a low back ridge and notched flukes lifted behind.",
                hb, [*core, *head, *ridge, *flip, *tail, *crease, *mouth, *blow], (0, 3.25, 3.6), .45, eyes=eyes, hsize=1.6, coat_mat="skin", coat_name="Skin", thick=.2, setting=("harbour",))

def mottle(core, spots, c, n="mottle"):
    "a few pale blotches lying in the skin"
    H = Hide(core)
    q, _ = H.hits([sray(s)(z, y) for s, z, y, d in spots])
    return patches(n, core, [B(f"m{i}", p, sp[3], c) for i, (p, sp) in enumerate(zip(q, spots))], c, .008, blend=0, only=["body_"])

@piece("blue_whale")
def blue_whale():   # 25 m: long and slender, flat broad head, tiny fin far back
    bl, lt, pale, dk = "#5f7d99", "#d3dbe0", "#8aa3b9", "#2e4257"
    core = [T("body_trunk", [(0, 1.62, 3.0, .76), (0, 1.66, 1.6, .91), (0, 1.62, .0, .86), (0, 1.75, -1.6, .58), (0, 2.15, -2.9, .34), (0, 2.75, -3.95, .18), (0, 3.0, -4.45, .12)], bl)]
    head = [E("head_upper", (0, 1.76, 3.05), (1.68, .88, 3.9), bl, .25),
            E("head_splash", (0, 2.16, 3.05), (.62, .34, .9), bl, .25),
            E("head_throat", (0, 1.26, 2.7), (1.56, 1.12, 4.2), lt, .12)]
    fin = [blade("dorsal", [(0, 2.20, -2.20, .24), (0, 2.52, -2.52, .12), (0, 2.66, -2.82, .04)], .13, bl, (1, 0, 0), blend=.12)]
    flip = [blade("leg_flipper", [(.66, 1.22, 1.55, .27), (1.28, .80, 1.05, .28), (1.85, .42, .38, .17), (2.18, .24, -.12, .06)], .17, bl, (.55, .83, .05), blend=.12, mirror="x")]
    edge = [T("leg_edge", [(1.25, .88, 1.33, .07), (1.80, .50, .60, .065), (2.16, .27, -.08, .035)], lt, .03, mirror="x")]
    tail = fluke(3.03, -4.40, 1.40, .80, .14, bl, 22)
    hb = core+head
    H = Hide(hb)
    grooves = [line(f"groove{i}", hb, [sray(1)(z, y) for z, y in pts], .032, "#8495a4", .0, mirror="x") for i, pts in enumerate((
        ((4.6, 1.22), (3.5, 1.09), (2.2, 1.04), (.9, 1.04)), ((4.3, 1.03), (3.2, .87), (2.0, .84), (1.0, .93)), ((3.9, .86), (2.9, .72), (1.8, .72))))]
    grooves += [line("groove_mid", hb, [(A([x, -5, z]), A([0, 1., 0])) for x, z in ((0, 4.3), (0, 3.0), (0, 1.8), (0, .9))], .032, "#8495a4", .0)]
    mouth = [mouthline(hb, [(4.90, 1.62), (4.2, 1.52), (3.2, 1.45), (2.45, 1.40), (2.1, 1.20)], r=.05, c=dk)]
    q, n = H.hits([sray(1)(2.25, 1.55)])
    eyes = [E("eyering", q[0]-n[0]*.04, (.14, .22, .30), dk, mirror="x"), B("eye", q[0]+n[0]*.015, .15, "#10161c", mirror="x"), B("glint", q[0]+n[0]*.085+A([0, .035, .02]), .04, "#ffffff", mirror="x")]
    mot = mottle(core, [(1, .9, 2.0, .34), (1, .1, 1.75, .26), (1, -.5, 2.2, .30), (1, -1.2, 1.9, .24), (1, 1.5, 2.25, .22), (1, -1.9, 2.1, .2), (-1, .6, 2.1, .32), (-1, -.2, 1.8, .28), (-1, -1.0, 2.15, .26), (-1, 1.3, 1.95, .2), (-1, -1.8, 1.9, .2)], pale)
    blow = [E("blowhole", (0, 2.34, 2.9), (.10, .12, .34), dk, .01, mode="sub", mirror="x")]
    return done("Blue whale swimming: very long slender blue-grey body with pale blotches, broad flat head, grooved pale throat, long narrow flippers, a tiny fin far back and wide flukes lifted behind.",
                hb, [*core, *head, *fin, *flip, *edge, *tail, mot, *grooves, *mouth, *blow], (0, 2.2, 3.4), 2.5, eyes=eyes, hsize=1.6, coat_mat="skin", coat_name="Skin", thick=.18, setting=("harbour",))

@piece("humpback_whale")
def humpback():   # 14 m: stocky, knobbed head, very long white-edged flippers, ragged flukes
    g, wh, dk = "#3c4a5c", "#e4e7e6", "#1c242e"
    core = [T("body_trunk", [(0, 2.35, 2.8, .88), (0, 2.45, 1.4, 1.20), (0, 2.38, -.2, 1.10), (0, 2.45, -1.7, .72), (0, 2.80, -3.0, .40), (0, 3.40, -3.95, .21), (0, 3.65, -4.4, .15)], g)]
    head = [E("head_upper", (0, 2.40, 3.20), (1.50, .92, 3.5), g, .3),
            E("head_splash", (0, 2.82, 2.75), (.66, .42, .9), g, .25),
            E("head_throat", (0, 1.80, 2.45), (1.72, 1.40, 4.1), wh, .12)]
    hb = core+head
    H = Hide(hb)
    knobs = []
    q, n = H.hits([(A([x, 9, z]), A([0, -1., 0])) for x, z in ((0, 4.75), (0, 4.25), (0, 3.7), (.30, 4.55), (.42, 4.0), (.52, 3.4), (.26, 3.25))])
    for i, (p, v) in enumerate(zip(q, n)): knobs.append(B(f"knob{i}", p+v*.015, .19, g, .06, **({} if abs(p[0]) < .05 else {"mirror": "x"})))
    q, n = H.hits([sray(1)(z, y) for z, y in ((4.6, 2.2), (4.1, 2.08), (3.55, 2.04))])
    knobs += [B(f"jknob{i}", p+v*.01, .17, g, .05, mirror="x") for i, (p, v) in enumerate(zip(q, n))]
    fin = [E("hump", (0, 3.30, -1.55), (.62, .60, 1.5), g, .35), blade("dorsal", [(0, 3.15, -1.60, .30), (0, 3.66, -2.05, .13), (0, 3.66, -2.38, .05)], .17, g, (1, 0, 0), blend=.12)]
    fl = [(.82, 1.85, 1.45, .36), (1.70, 1.15, 1.05, .34), (2.55, .60, .25, .28), (3.05, .30, -.75, .12)]
    nrm = (.55, .83, .05)
    flip = [blade("leg_flipper", fl, .22, g, nrm, blend=.14, mirror="x"),
            blade("leg_flipper_under", [(p[0], p[1]-.08, p[2], p[3]*.82) for p in fl], .13, wh, nrm, blend=0, mirror="x")]
    lead = [(1.25, 1.62, 1.58), (1.85, 1.16, 1.34), (2.38, .80, .86), (2.80, .50, .14), (3.10, .30, -.52)]
    flip += [B(f"leg_bump{i}", p, .24-.018*i, wh, .03, mirror="x") for i, p in enumerate(lead)]
    tail = fluke(3.66, -4.32, 1.75, .95, .18, g, 22, under=wh)
    tail += [B(f"notch{i}", (x, 3.66+(b)*.40, -4.32-b), .19, g, .04, mirror="x") for i, (x, b) in enumerate(((.45, .66), (.80, .84), (1.15, 1.0)))]
    grooves = [line(f"groove{i}", hb, [sray(1)(z, y) for z, y in pts], .042, "#939ca2", .0, mirror="x") for i, pts in enumerate((
        ((4.5, 1.74), (3.5, 1.52), (2.2, 1.50), (.9, 1.55)), ((4.2, 1.52), (3.2, 1.25), (2.0, 1.22), (1.0, 1.35)), ((3.7, 1.28), (2.9, 1.04), (1.8, 1.02))))]
    grooves += [line("groove_mid", hb, [(A([0, -5, z]), A([0, 1., 0])) for z in (4.2, 3.0, 1.8, .8)], .042, "#939ca2", .0)]
    mouth = [mouthline(hb, [(4.95, 2.22), (4.2, 2.0), (3.2, 1.92), (2.35, 1.88), (1.95, 1.62)], r=.055, c=dk)]
    q, n = H.hits([sray(1)(2.15, 2.12)])
    eyes = [E("eyering", q[0]-n[0]*.04, (.18, .30, .40), "#27323f", mirror="x"), B("eye", q[0]+n[0]*.03, .17, "#0a0d10", mirror="x"), B("glint", q[0]+n[0]*.11+A([0, .04, .02]), .045, "#ffffff", mirror="x")]
    flank = patches("flank", core, [E("f", (.9, 1.55, -1.15), (.9, .75, 1.9), wh, mirror="x", rot=(-12, 0, 0))], wh, .01, only=["body_"], blend=0)
    blow = [E("blowhole", (0, 3.02, 2.72), (.10, .14, .30), dk, .01, mode="sub", mirror="x")]
    return done("Humpback whale swimming: dark slate back, white grooved throat, knobs on the head and jaw, very long flippers with white knobbed front edges, a small humped fin and broad ragged flukes.",
                hb, [*core, *head, *knobs, *fin, *flip, *tail, flank, *grooves, *mouth, *blow], (0, 2.9, 3.2), 1.4, eyes=eyes, hsize=1.6, coat_mat="skin", coat_name="Skin", thick=.2, setting=("harbour",))

@piece("sperm_whale")
def sperm_whale():   # 16 m: square head a third of the length, thin underslung jaw
    g, dk, pale, pk = "#6b6f73", "#3c4044", "#868a8d", "#c99c98"
    skull = grp("head_block", [E("case", (0, 2.55, 3.05), (2.0, 2.45, 4.9), g),
                               box("trim", [0, 2.58, 2.55], [1.72, 2.12, 4.6], g, mode="intersect", round=.55, blend=.25)], blend=.35)
    core = [T("body_trunk", [(0, 2.45, 2.2, .98), (0, 2.38, .6, 1.12), (0, 2.38, -.9, .94), (0, 2.55, -2.2, .60), (0, 2.95, -3.2, .34), (0, 3.45, -4.0, .20), (0, 3.66, -4.4, .15)], g),
            E("body_nape", (0, 2.45, 1.2), (2.0, 2.3, 2.9), g, .35)]
    head = [skull]
    jaw = [T("head_jaw", [(0, 1.42, 1.9, .40), (0, 1.14, 3.0, .19), (0, 1.12, 4.25, .13)], g, .10)]
    mouth = [T("head_gum", [(0, 1.38, 2.6, .17), (0, 1.29, 3.3, .13), (0, 1.27, 4.2, .10)], pk, .02)]
    teeth = [B(f"tooth{i}", (.11, 1.40-.012*i, 2.85+.23*i), (.09, .16, .10), "#efe9da", .01, mirror="x") for i in range(6)]
    hump = [E("hump", (0, 3.20, -1.15), (.60, .72, 1.4), g, .3), E("knuckle1", (0, 3.03, -2.15), (.34, .36, .55), g, .15), E("knuckle2", (0, 3.15, -2.75), (.26, .28, .45), g, .12)]
    flip = [blade("leg_flipper", [(.82, 1.65, 1.35, .30), (1.40, 1.15, 1.02, .44), (1.95, .80, .50, .28)], .24, g, (.45, .89, .05), blend=.14, mirror="x")]
    tail = fluke(3.68, -4.30, 1.60, 1.02, .19, g, 20)
    hb = core+[skull["children"][0], jaw[0]]
    H = Hide([E("case", (0, 2.55, 3.05), (2.0, 2.3, 4.8), g), core[0], core[1]])
    q, n = H.hits([sray(1)(2.35, 1.95)])
    eyes = [E("eyering", q[0]-n[0]*.04, (.18, .30, .38), dk, mirror="x"), B("eye", q[0]+n[0]*.02, .17, "#0c0e10", mirror="x"), B("glint", q[0]+n[0]*.10+A([0, .04, .02]), .045, "#ffffff", mirror="x")]
    wr = [line(f"wrinkle{i}", [core[0], core[1]], [sray(1)(z, y) for z, y in pts], .035, "#575b5f", -.15, mirror="x") for i, pts in enumerate((
        ((.7, 2.55), (-.3, 2.45), (-1.3, 2.50)), ((.5, 2.1), (-.4, 2.0), (-1.2, 2.12)), ((.6, 1.7), (-.3, 1.65))))]
    scuff = patches("scuff", [E("case", (0, 2.55, 3.05), (1.95, 2.3, 4.8), pale)], [E("s", (0, 2.7, 5.4), (1.5, 1.6, 1.0), pale)], pale, .012, blend=0)
    blow = [E("blowhole", (.28, 3.62, 4.6), (.14, .24, .36), dk, .02, mode="sub", rot=(0, 30, 0))]
    return done("Sperm whale swimming: huge square blunt head, narrow toothed lower jaw, small eye and short round flippers, a low hump with knuckles behind it and broad triangular flukes.",
                core+[E("head_core", (0, 2.55, 3.0), (1.75, 2.1, 4.4), g)], [*core, *head, *jaw, *mouth, *teeth, *hump, *flip, *tail, scuff, *wr, *blow], (0, 3.55, 3.4), 1.6, eyes=eyes, hsize=1.9, coat_mat="skin", coat_name="Skin", thick=.2, setting=("harbour",))

# ================================================================== elephant seal
@piece("elephant_seal")
def elephant_seal():   # male, 4.2 m long, head held 1.8 m up
    br, dk, lt, nose = "#8a7360", "#5d4b3e", "#a89380", "#937a68"
    core = [E("body_chest", (0, 1.62, .85), (2.6, 2.9, 2.5), br), T("body_barrel", [(0, 1.6, .8, 1.32), (0, 1.35, -.6, 1.30), (0, .90, -2.0, .88), (0, .48, -3.25, .42), (0, .34, -3.8, .28)], br, .4),
            T("body_neck", [(0, 2.1, 1.15, 1.12), (0, 2.9, 1.75, .82), (0, 3.55, 2.15, .66)], br, .45)]
    hc = A([0, 3.78, 2.35])
    head = [E("head_skull", hc, (1.45, 1.32, 1.50), br, .3), E("head_cheek", (.34, 3.50, 2.80), (.78, .80, .9), br, .2, mirror="x"),
            E("head_jaw", (0, 3.13, 2.75), (.85, .5, .9), br, .18)]
    trunk_ = [T("head_nose", [(0, 4.05, 2.75, .40), (0, 3.90, 3.25, .50), (0, 3.45, 3.52, .42), (0, 3.02, 3.48, .27)], nose, .16)]
    folds = [line(f"nfold{i}", head+trunk_, [fray(x, y) for x, y in ((-.34, y0-.06), (-.18, y0+.01), (0, y0+.03), (.18, y0+.01), (.34, y0-.06))], .045, dk, -.2) for i, y0 in enumerate((3.92, 3.62, 3.34))]
    mouth = [mouthline(head, [(3.12, 3.22), (2.90, 3.25), (2.65, 3.36)], r=.04, c="#3c2e26")]
    nost = [E("nostril", (.14, 3.0, 3.70), (.14, .10, .12), "#2e221c", .02, mirror="x")]
    nk = core
    rolls = [line(f"roll{i}", nk, [(A([4*math.sin(a), y0-.42*math.cos(a), 1.6+4*math.cos(a)]), -A([math.sin(a), 0, math.cos(a)])) for a in (math.radians(q) for q in (-105, -65, -30, 0, 30, 65, 105))], .045, "#735f4f", -.1) for i, y0 in enumerate((3.25, 2.78, 2.30))]
    arms, nails = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        arms += [T(f"leg_arm{n}", [(sx*1.0, 1.45, 1.2, .55), (sx*1.45, .68, 1.65, .36), (sx*1.55, .30, 1.90, .26)], br, .3),
                 blade(f"leg_hand{n}", [(sx*1.45, .24, 1.85, .34), (sx*2.0, .18, 2.15, .40), (sx*2.60, .14, 2.30, .24), (sx*2.95, .12, 2.34, .10)], .24, dk, (0, 1, 0), blend=.15),
                 blade(f"tail_{n}", [(sx*.12, .38, -3.55, .28), (sx*.45, .24, -4.15, .36), (sx*.85, .18, -4.80, .20)], .22, dk, (0, 1, 0), blend=.14)]
        nails += [T(f"rib{n}{i}", [(sx*1.6, .30, 1.95+dz*.4, .055), (sx*2.55, .22, 2.28+dz, .055)], "#6d5a4a", .02) for i, dz in enumerate((-.2, .04, .28))]
    belly = patches("belly", core, [E("b", (0, .3, .4), (2.6, 2.2, 5.2), lt)], lt, .012, blend=.2)
    eyes = eye(head, hc, 46, 16, .15, "#1c100a", pupil="#060403", rim="#4a382c", sink=.45)
    return done("Bull elephant seal: heavy wrinkled brown body with the chest and head raised, a thick drooping trunk-like nose, small dark eyes, two front flippers on the ground and hind flippers spread behind.",
                core+head, [*core, *head, *trunk_, *arms, belly, *rolls, *folds, *mouth, *nost, *nails], (0, 4.35, 2.35), .42, eyes=eyes, hsize=1.45, coat_mat="skin", coat_name="Skin", thick=.25, setting=("harbour",))

# ================================================================== sea otter
@piece("sea_otter")
def sea_otter():   # lying on its belly, head up: 1.15 m with tail
    br, mid, cr, dk = "#544034", "#8d765d", "#d9c9a6", "#2a201b"
    core = [E("body_chest", (0, 1.62, 1.05), (2.45, 2.55, 2.3), br), T("body_barrel", [(0, 1.55, 1.0, 1.20), (0, 1.45, -.7, 1.25), (0, 1.40, -2.0, 1.20)], br, .4),
            E("body_hip", (0, 1.45, -2.15), (2.55, 2.45, 2.4), br, .4), T("body_neck", [(0, 2.2, 1.4, 1.05), (0, 3.05, 1.85, .90)], br, .4)]
    hc = A([0, 3.60, 2.05])
    head = [E("head_skull", hc, (2.20, 1.90, 1.90), cr, .28), E("head_cheek", (.55, 3.22, 2.35), (1.20, 1.10, 1.20), cr, .3, mirror="x"),
            E("head_muzzle", (.30, 3.16, 2.90), (.82, .70, .72), cr, .16, mirror="x"), E("head_chin", (0, 2.82, 2.70), (.80, .45, .65), cr, .15)]
    nose = [T("nose", [(-.23, 3.55, 3.16, .14), (0, 3.55, 3.27, .18), (.23, 3.55, 3.16, .14)], "#171211", .05), E("nose_tip", (0, 3.40, 3.24), (.26, .26, .2), "#171211", .08),
            fline("split", head, ((0, 3.3), (0, 3.0)), .04, dk, False), fline("mouth", head, ((0, 3.0), (.2, 2.91), (.38, 2.98)), .04, dk)]
    dots = [fline(f"dot{i}", head, ((x, y), (x+.03, y-.01)), .045, "#8a7a62") for i, (x, y) in enumerate(((.34, 3.27), (.55, 3.25), (.48, 3.09)))]
    ears = [round_ear((.98, 4.02, 1.85), (-5, 25, -52), .50, .30, cr, "#7a6049", blend=.1)]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_arm{n}", [(sx*.90, 1.55, 1.55, .58), (sx*1.20, .55, 2.0, .38), (sx*.98, .30, 2.85, .30)], br, .22),
                  E(f"leg_thigh{n}", (sx*1.02, 1.05, -2.0), (1.15, 1.85, 2.2), br, .22),
                  T(f"leg_foot{n}", [(sx*1.25, .50, -2.0, .40), (sx*1.50, .24, -1.25, .28), (sx*1.62, .20, -.80, .24)], br, .15)]
        limbs += paw(f"paw_f{n}", sx*.96, 3.05, .78, dk) + paw(f"paw_h{n}", sx*1.64, -.65, .72, dk)
        horn += claws(f"claw_f{n}", sx*.96, 3.05, .78, "#cdbfa6")
    tail = [T("tail", [(0, 1.0, -3.0, .66), (0, .45, -3.9, .44), (.30, .25, -4.9, .28), (.75, .20, -5.6, .17)], br, .35)]
    bib = patches("bib", core, [E("b", (0, 2.45, 2.25), (1.75, 2.4, 1.5), mid)], mid, .014, blend=.2)
    crown = patches("crown", head, [E("t", (0, 4.6, 1.5), (1.7, .9, 1.5), "#b9a582")], "#b9a582", .012, blend=0, only=["head_skull"])
    eyes = eye(head, hc, 30, 10, .18, "#1c100a", pupil="#060403", rim="#4a3a2e", sink=.45)
    return done("Sea otter lying on its belly with its head up: round cream face with a broad black nose and tiny round ears, dark brown body, paws folded forward, big back feet and a thick tapering tail.",
                core+head, [*core, *limbs, *head, *ears, *tail, bib, crown], (0, 4.45, 2.05), .115, skin=[*nose, *dots], eyes=eyes, horn=horn, hsize=2.2, setting=("harbour",), thick=.2)

# ================================================================== wombat
@piece("wombat")
def wombat():   # 1 m long, 40 cm high: a barrel on short legs, broad flat head, big bare nose
    c, lt, dk, ft = "#8b7a68", "#ad9d89", "#5c4c3f", "#4c3e34"
    core = [E("body_chest", (0, 2.45, .75), (3.2, 3.0, 2.8), c), T("body_barrel", [(0, 2.45, .7, 1.45), (0, 2.6, -1.0, 1.75), (0, 2.4, -2.2, 1.55)], c, .6),
            E("body_hip", (0, 2.35, -2.3), (3.4, 3.2, 2.7), c, .5), T("body_neck", [(0, 2.6, 1.3, 1.30), (0, 2.75, 2.3, 1.05)], c, .5)]
    hc = A([0, 2.82, 2.55])
    head = [E("head_skull", hc, (2.55, 2.05, 2.05), c, .35), E("head_cheek", (.62, 2.40, 2.85), (1.25, 1.20, 1.35), c, .35, mirror="x"),
            T("head_muzzle", [(0, 2.60, 3.0, .85), (0, 2.28, 3.80, .58)], c, .3), E("head_jaw", (0, 1.83, 3.45), (1.0, .55, 1.1), c, .2)]
    nose = [E("nose", (0, 2.50, 4.30), (.92, .66, .40), dk, .12, rot=(-18, 0, 0)), E("nostril", (.22, 2.50, 4.50), (.18, .22, .14), "#211813", .02, mirror="x"),
            fline("split", head, ((0, 2.2), (0, 1.92)), .045, "#3a2c22", False), fline("mouth", head, ((0, 1.92), (.2, 1.84), (.42, 1.90)), .045, "#3a2c22")]
    ears = [pointed_ear((.88, 3.55, 2.30), (-6, 14, -30), .80, .74, c, "#a98f7d", blend=.12)]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .35*sx
        limbs += [T(f"leg_f{n}", [(sx*.98, 2.1, 1.25, .78), (sx*1.18, 1.0, 1.60+dz*.5, .52), (sx*1.18, .40, 1.80+dz, .46)], c, .25),
                  E(f"leg_thigh{n}", (sx*1.12, 1.9, -2.15), (1.35, 2.2, 2.0), c, .3),
                  T(f"leg_h{n}", [(sx*1.18, 1.5, -2.2, .66), (sx*1.30, .42, -1.95-dz, .46)], c, .2)]
        for m, x, z in (("f", sx*1.18, 2.0+dz), ("h", sx*1.32, -1.75-dz)):
            limbs += paw(f"paw_{m}{n}", x, z, .95, ft); horn += claws(f"claw_{m}{n}", x, z, .95, "#cbbba4")
    face = patches("muzzle", head, [E("m", (0, 2.15, 3.85), (1.6, 1.2, 1.3), lt)], lt, .014, blend=.1, only=["head_muzzle", "head_jaw", "head_cheek"])
    under = patches("chest", core, [E("u", (0, .9, .9), (2.4, 1.7, 2.6), lt)], lt, .014, blend=.2)
    eyes = eye(head, hc, 36, 6, .17, "#1c100a", pupil="#060403", rim="#4a382c", sink=.45)
    return done("Wombat standing: stout barrel-shaped grey-brown body on very short legs, broad head with small pointed ears, small dark eyes, a big bare nose and clawed paws.",
                core+head, [*core, *limbs, *head, *ears, face, under], (0, 3.85, 2.5), .092, skin=nose, eyes=eyes, horn=horn, hsize=2.5, setting=("forest", "desert"), thick=.2)

# ================================================================== wallaby
@piece("wallaby")
def wallaby():   # adult sitting up on its hind feet, 90 cm to the ear tips, long tail on the ground
    c, lt, dk = "#ab9074", "#e7ddca", "#4e3c2e"
    core = [E("body_hip", (0, 2.30, -.85), (2.05, 2.65, 2.45), c), T("body_torso", [(0, 2.35, -.75, 1.05), (0, 3.35, -.05, .76), (0, 4.20, .35, .55)], c, .55),
            T("body_neck", [(0, 4.05, .30, .52), (0, 4.75, .72, .36), (0, 5.25, .90, .34)], c, .3)]
    hc = A([0, 5.45, 1.05])
    head = [E("head_skull", hc, (1.30, 1.22, 1.32), c, .22), E("head_cheek", (.26, 5.22, 1.32), (.70, .72, .90), c, .2, mirror="x"),
            T("head_muzzle", [(0, 5.36, 1.40, .46), (0, 5.00, 2.22, .22)], c, .24)]
    limbs, horn, hands = [], [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_arm{n}", [(sx*.56, 3.75, .30, .30), (sx*.82, 2.95, .42, .19), (sx*.52, 2.55, 1.12, .13)], c, .18),
                  M(f"leg_th{n}", (sx*.70, 2.80, -1.15), (sx*1.02, 1.20, -.02), .92, 1.65, c, .25, long=1.35),
                  T(f"leg_shin{n}", [(sx*.98, 1.40, .10, .42), (sx*.98, .80, -.62, .20), (sx*.96, .33, -.80, .18)], c, .14),
                  T(f"leg_foot{n}", [(sx*.96, .30, -.80, .21), (sx*1.02, .18, .35, .15), (sx*1.08, .17, 1.25, .16)], c, .1)]
        for i, dx in enumerate((-.13, .09)):
            x0 = sx*(1.08+dx*.5); x1 = sx*(1.08+dx*1.7); z1 = 1.86-abs(dx)*1.0
            hands.append(T(f"paw_toe{n}{i}", [(x0, .19, 1.15, .14), (x1, .11, z1, .09)], dk, .05))
            horn.append(T(f"nail{n}{i}", [(x1, .11, z1, .06), (x1+sx*dx*.3, .05, z1+.24, .03)], "#33251c"))
        hands += [E(f"paw_hand{n}", (sx*.50, 2.48, 1.18), (.27, .36, .30), dk, .08)]
        hands += [T(f"paw_f{n}{i}", [(sx*(.50+dx), 2.42, 1.22, .08), (sx*(.48+dx*1.4), 2.08, 1.30, .05)], dk, .03) for i, dx in enumerate((-.1, .02, .14))]
    tailp = [(0, 1.55, -1.70, .48), (.20, .60, -2.60, .34), (.75, .24, -3.60, .24), (1.80, .22, -4.25, .16), (2.75, .20, -4.45, .09)]
    tail = [T("tail", tailp, c, .25)]
    ears = [grp("head_ear", [T("shell", [(0, -.12, 0, .19), (0, .50, 0, .36), (0, 1.10, 0, .26), (0, 1.55, 0, .08)], c),
                             E("cup", (0, .70, .26), (.44, 1.15, .32), "#76594c", .02)], at=[.38, 5.88, .82], rotate=[-4, 16, -21], blend=.1, mirror="x")]
    bib = patches("cream", core, [E("b", (0, 3.3, .95), (1.15, 2.9, 1.5), lt), E("belly", (0, 1.7, .55), (1.5, 1.9, 1.5), lt)], lt, .016, blend=.15, only=["body_"])
    cheek = patches("stripe", head, [E("m", (.40, 5.06, 1.80), (.40, .26, 1.0), lt, rot=(24, 0, 0), mirror="x"), E("chin", (0, 4.75, 1.85), (.55, .40, .8), lt)], lt, .012, blend=0)
    brow = patches("face", head, [E("f", (0, 5.55, 1.85), (.36, .42, 1.2), "#80674f", rot=(24, 0, 0))], "#80674f", .014, blend=0, only=["head_muzzle", "head_skull"])
    ends = patches("ends", limbs[2:4]+limbs[6:8]+tail, [E("s", (0, .1, 1.0), (4, .65, 2.0), "#8a725c"), B("tt", tailp[-1][:3], 1.5, "#8a725c")], "#8a725c", .012, blend=0, only=["leg_foot", "tail"])
    eyes = eye(head, hc, 44, 10, .17, "#22140c", rim="#3a2a1e", sink=.45)
    nose = [E("nose", (0, 5.04, 2.38), (.34, .25, .22), "#2e201a", .03), fline("mouth", head, ((0, 4.83), (.12, 4.80)), .03, "#4a3024")]
    return done("Wallaby sitting up: small fine head with tall ears, short arms held before a pale chest, powerful haunches, long hind feet and a long tail resting on the ground.",
                core+head, [*core, *limbs, *head, *ears, *tail, bib, cheek, brow, ends, *hands], (0, 6.05, 1.0), .14, skin=nose, eyes=eyes, horn=horn, hsize=1.3, setting=("desert", "forest"), thick=.15)

# ================================================================== tasmanian devil
@piece("tasmanian_devil")
def devil():   # 80 cm with tail, 30 cm at the shoulder: big head, black, white chest band
    c, wh, pk, mz = "#2b2829", "#eee6d6", "#b96a68", "#8a6058"
    core = [E("body_chest", (0, 2.70, .85), (2.25, 2.35, 2.2), c), T("body_barrel", [(0, 2.70, .8, 1.10), (0, 2.65, -.6, .92), (0, 2.60, -1.6, .95)], c, .45),
            E("body_hip", (0, 2.55, -1.65), (1.95, 2.0, 2.0), c, .35), T("body_neck", [(0, 2.95, 1.3, 1.02), (0, 3.40, 2.1, .84)], c, .4)]
    hc = A([0, 3.55, 2.35])
    head = [E("head_skull", hc, (2.10, 1.80, 1.80), c, .3), E("head_cheek", (.55, 3.15, 2.60), (1.20, 1.15, 1.30), c, .3, mirror="x"),
            T("head_muzzle", [(0, 3.40, 2.85, .72), (0, 3.08, 3.80, .40)], c, .28), E("head_jaw", (0, 2.66, 3.20), (.85, .46, 1.25), c, .15)]
    nose = [E("nose", (0, 3.20, 4.20), (.55, .42, .36), "#1a1416", .06), fline("split", head, ((0, 3.0), (0, 2.82)), .04, "#4a2a26", False),
            mouthline(head, [(3.95, 2.86), (3.40, 2.74), (2.95, 2.82)], r=.05, c="#a4524c")]
    ears = [round_ear((.82, 4.18, 2.05), (-8, 18, -36), 1.05, .36, c, pk, blend=.12)]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .32*sx
        limbs += [T(f"leg_f{n}", [(sx*.72, 2.45, 1.05, .56), (sx*.82, 1.30, 1.15+dz*.5, .32), (sx*.86, .34, 1.45+dz, .28)], c, .2),
                  E(f"leg_thigh{n}", (sx*.80, 2.2, -1.50), (.85, 1.85, 1.55), c, .25, rot=(18, 0, 0)),
                  T(f"leg_h{n}", [(sx*.86, 1.85, -1.25, .42), (sx*.90, 1.0, -2.05-dz*.5, .25), (sx*.90, .32, -1.80-dz, .24)], c, .15)]
        for m, x, z in (("f", sx*.86, 1.66+dz), ("h", sx*.90, -1.60-dz)):
            limbs += paw(f"paw_{m}{n}", x, z, .70, "#7d524c"); horn += claws(f"claw_{m}{n}", x, z, .70, "#d5c6b4")
    tail = [T("tail", [(0, 3.05, -2.35, .46), (0, 2.55, -3.25, .36), (.30, 1.95, -3.95, .30), (.85, 1.80, -4.50, .14)], c, .3)]
    band = patches("band", core, [T("s", [(-1.45, 3.20, 1.35, .14), (-.95, 2.60, 2.0, .27), (0, 2.28, 2.20, .34), (.95, 2.60, 2.0, .27), (1.45, 3.20, 1.35, .14)], wh)], wh, .016, blend=0, only=["body_chest", "body_neck"])
    rump = patches("rump", core, [B("r", (.9, 3.05, -2.1), .62, wh)], wh, .016, blend=0, only=["body_hip"])
    face = patches("muzzle", head, [E("m", (0, 3.0, 4.0), (1.05, .95, 1.05), mz)], mz, .014, blend=0, only=["head_muzzle", "head_jaw", "head_cheek"])
    eyes = eye(head, hc, 33, 10, .18, "#3a1c10", pupil="#060403", rim="#7a5048", sink=.45)
    return done("Tasmanian devil standing: stocky black animal with a large broad head, round pink-lined ears, brown muzzle, white band across the chest and a spot on the rump, clawed paws and a thick tail.",
                core+head, [*core, *limbs, *head, *ears, *tail, band, rump, face], (0, 4.4, 2.35), .092, skin=nose, eyes=eyes, horn=horn, hsize=2.1, setting=("forest",), thick=.18)

# ================================================================== echidna
@piece("echidna")
def echidna():   # 48 cm with snout: dome of spines, long beak, short clawed legs
    c, dk, face, sp1, sp2 = "#5b4130", "#3a2a20", "#76553c", "#e3cb92", "#c9a466"
    core = [E("body_dome", (0, 2.55, -.55), (3.9, 3.2, 4.8), c), E("body_front", (0, 2.20, .95), (2.7, 2.4, 2.6), c, .5)]
    hc = A([0, 2.10, 2.20])
    head = [E("head_skull", hc, (1.85, 1.65, 1.80), face, .4), T("head_beak", [(0, 2.05, 2.75, .56), (0, 1.62, 3.75, .25), (0, 1.22, 4.75, .17)], face, .3)]
    tip = [T("beak_tip", [(0, 1.38, 4.30, .23), (0, 1.20, 4.82, .20)], "#3b2c28", .03), E("nostril", (.07, 1.24, 4.98), (.09, .09, .08), "#0e0a08", mirror="x")]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*1.05, 1.8, 1.0, .65), (sx*1.55, .90, 1.45, .46), (sx*1.62, .34, 1.75, .38)], c, .25),
                  T(f"leg_h{n}", [(sx*1.20, 1.8, -1.55, .72), (sx*1.70, .90, -1.55, .46), (sx*1.82, .34, -1.45, .38)], c, .25)]
        for m, x, z, ang in (("f", sx*1.62, 1.95, sx*.25), ("h", sx*1.84, -1.35, sx*.75)):
            limbs.append(E(f"paw_{m}{n}", (x, .28, z), (.90, .48, .90), dk, .12))
            for i, a in enumerate((-.42, 0, .42)):
                d = A([math.sin(ang+a), 0, math.cos(ang+a)]); p = A([x, .28, z])+d*.30
                horn.append(T(f"claw{m}{n}{i}", [(*p, .12), (*(p+d*.42+A([0, -.06, 0])), .085), (*(p+d*.72+A([0, -.19, 0])), .04)], "#b4a48c"))
    shell_ = core
    rays = []
    cen = A([0, 2.3, -.5])
    for el in range(-12, 91, 13):
        m = max(1, int(30*math.cos(math.radians(el))))
        for j in range(m):
            az = 360*(j+.5*((el//13) % 2))/m
            d = A([math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el))])
            rays.append((cen+d*6, -d))
    P, N = Hide(shell_).hits(rays)
    spines, taken = [], []
    order = np.random.default_rng(3).permutation(len(P))
    for i in order:
        p, n = P[i], N[i]
        if p[1] < 1.55 or (p[2] > 1.15 and p[1] < 3.55) or p[2] > 1.75: continue
        if any(np.linalg.norm(p-q) < .52 for q in taken): continue
        taken.append(p)
    for i, p in enumerate(taken[:140]):
        n = Hide(shell_).normal(p[None])[0]
        d = unit(n*.75+A([0, .12, -.78])); z = unit(np.cross(d, A([1, 0, 0]))) if abs(d[0]) < .9 else unit(np.cross(d, A([0, 1, 0])))
        M_ = np.column_stack([np.cross(d, z), d, z])
        spines.append(lathe(f"spine{i}", R(p-n*.12), [[.16, 0], [.115, .48], [.035, 1.12]], sp1 if i % 3 else sp2, rotate=euler(M_)))
    ruff = patches("brown", head, [E("e", (.75, 2.2, 2.2), (.8, 1.0, 1.1), "#8c6644", mirror="x")], "#8c6644", .012, blend=0, only=["head_skull"])
    eyes = eye(head, hc, 44, 6, .16, "#1c100a", pupil="#060403", rim="#2a1c14", sink=.45)
    ls = done("Echidna walking: domed brown body covered in thick cream spines laid backward, small head with a long slender beak, dark eyes and short legs with long digging claws.",
              core+head, [*core, *limbs, *head, ruff], (0, 3.0, 2.2), .052, skin=tip, eyes=eyes, horn=horn, hsize=1.8, extra=[("Horn_spines", "horn", spines, .45)], setting=("forest", "desert"), thick=.18)
    return ls

# ================================================================== shrew
@piece("shrew")
def shrew():   # 12 cm with tail: long pointed pink snout, tiny eye, small low ears
    c, bel, pk, dk = "#826b59", "#b9a892", "#d79a93", "#5a3430"
    core = [E("body_hip", (0, 2.05, -1.15), (2.55, 2.70, 2.9), c), T("body_barrel", [(0, 2.0, -.9, 1.25), (0, 1.75, .35, .98), (0, 1.75, 1.0, .85)], c, .5)]
    hc = A([0, 1.95, 1.60])
    head = [E("head_skull", hc, (1.80, 1.65, 1.95), c, .35), T("head_muzzle", [(0, 1.95, 1.9, .70), (0, 1.62, 3.05, .33), (0, 1.56, 3.85, .15)], c, .25)]
    nose = [B("nose", (0, 1.58, 3.93), .36, pk, .05), fline("mouth", head, ((0, 1.36), (.14, 1.34)), .04, dk)]
    ears = [round_ear((.70, 2.45, 1.05), (-8, 42, -40), .72, .28, c, pk, blend=.08)]
    limbs, skin = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.62, 1.55, .85, .40), (sx*.85, .65, 1.15, .22)], c, .2),
                  E(f"leg_thigh{n}", (sx*.95, 1.35, -1.20), (.85, 1.55, 1.65), c, .25), T(f"leg_h{n}", [(sx*1.05, .95, -1.0, .30), (sx*1.15, .40, -.70, .19)], c, .12)]
        skin += toes(f"ftoe{n}", sx*.86, .34, 1.15, pk, .12, .80, .36, sx, yb=.66)
        skin += toes(f"htoe{n}", sx*1.16, .28, -.75, pk, .12, .95, .38, sx, yb=.45)
    tail = [T("tail", [(0, 1.45, -2.35, .28), (0, .55, -3.0, .18), (.55, .22, -3.75, .145), (1.50, .20, -3.85, .125), (2.15, .28, -3.25, .10)], pk, .05)]
    under = patches("cream", core+head[:1]+limbs, [E("u", (0, .25, -.2), (3.2, 2.1, 4.6), bel), E("t", (0, 1.05, 2.0), (1.4, .8, 1.8), bel)], bel, .012, blend=.15, only=["body_", "head_skull"])
    eyes = eye(head, hc, 50, 10, .15, "#140e0c", pupil="#060403", rim=None, sink=.4)
    return done("Shrew creeping: small rounded grey-brown body, long pointed snout with a pink tip, tiny dark eyes, small low ears, little pink feet and a long pink tail.",
                core+head, [*core, *limbs, *head, *ears, under], (0, 2.75, 1.6), .0135, skin=[*nose, *skin, *tail], eyes=eyes, hsize=1.8, setting=("forest", "home"), thick=.15)

# ================================================================== field mouse
@piece("field_mouse")
def field_mouse():   # 19 cm with tail: big round ears, big black eyes, blunt nose, hunched back
    c, bk, cr, pk, dk = "#a27e59", "#85654a", "#e8ddca", "#dca298", "#5a3430"
    core = [E("body_hip", (0, 2.30, -1.20), (2.85, 3.15, 3.1), c), T("body_barrel", [(0, 2.25, -.9, 1.35), (0, 1.95, .35, 1.10), (0, 2.05, 1.05, .95)], c, .55)]
    hc = A([0, 2.55, 1.55])
    head = [E("head_skull", hc, (2.15, 1.95, 2.05), c, .35), E("head_cheek", (.40, 2.12, 1.95), (1.05, .95, 1.2), c, .25, mirror="x"),
            T("head_muzzle", [(0, 2.40, 2.1, .72), (0, 1.95, 3.0, .34)], c, .3)]
    nose = [E("nose", (0, 2.02, 3.33), (.40, .32, .28), "#d4807c", .03), fline("split", head, ((0, 1.86), (0, 1.66)), .035, dk, False), fline("mouth", head, ((0, 1.66), (.14, 1.60), (.27, 1.66)), .035, dk)]
    ears = [round_ear((.68, 3.18, 1.10), (-6, 22, -26), 1.55, .30, c, pk, blend=.09)]
    limbs, skin = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        limbs += [T(f"leg_f{n}", [(sx*.68, 1.70, .80, .45), (sx*.80, .70, 1.25, .22)], c, .2),
                  E(f"leg_thigh{n}", (sx*1.10, 1.50, -1.20), (.95, 1.95, 2.05), c, .2), T(f"leg_h{n}", [(sx*1.20, .95, -.95, .34), (sx*1.28, .34, -.50, .19)], c, .12)]
        skin += toes(f"ftoe{n}", sx*.82, .34, 1.25, pk, .13, .80, .40, sx, yb=.68)
        skin += toes(f"htoe{n}", sx*1.30, .26, -.55, pk, .13, 1.15, .44, sx, yb=.40)
    tail = [T("tail", [(0, 1.55, -2.55, .32), (0, .55, -3.40, .22), (.75, .24, -4.40, .18), (2.10, .22, -4.35, .15), (2.75, .34, -3.30, .11)], pk, .05)]
    under = patches("cream", core+head+limbs, [E("u", (0, .35, -.1), (3.3, 2.4, 5.0), cr), E("chin", (0, 1.35, 2.35), (1.7, .95, 2.0), cr)], cr, .012, blend=.15, only=["body_", "head_cheek", "head_muzzle"])
    back = patches("back", core+head[:1], [E("b", (0, 4.2, -.9), (1.7, 1.9, 4.6), bk)], bk, .016, blend=.1, only=["body_", "head_skull"])
    eyes = eye(head, hc, 46, 4, .33, "#120c0a", pupil="#050403", rim="#6a4a36", sink=.55)
    return done("Field mouse crouching: warm brown body with a cream belly, large round pink ears, big black eyes, a short pink-tipped muzzle, tiny pink feet and a long curling tail.",
                core+head, [*core, *limbs, *head, *ears, under, back], (0, 3.5, 1.5), .02, skin=[*nose, *skin, *tail], eyes=eyes, hsize=2.1, setting=("farm", "home"), thick=.15)

# ================================================================== musk ox
@piece("musk_ox")
def musk_ox():   # 2.3 m long, 1.45 m at the shoulder hump
    c, sk, dk, pale, leg, horn_c = "#4f3a2e", "#3d2c24", "#2b201b", "#c9b69a", "#b7a48a", "#cfc0a0"
    core = [E("body_hump", (0, 4.10, .55), (3.05, 3.55, 3.0), c), T("body_barrel", [(0, 3.90, .6, 1.45), (0, 3.60, -1.0, 1.40), (0, 3.55, -2.3, 1.35)], c, .7),
            E("body_hip", (0, 3.55, -2.35), (2.8, 2.9, 2.3), c, .5), T("body_neck", [(0, 3.9, 1.5, 1.25), (0, 3.70, 2.55, .90)], c, .5)]
    hc = A([0, 3.80, 2.95])
    head = [E("head_skull", hc, (1.70, 1.80, 1.55), sk, .3), T("head_muzzle", [(0, 3.55, 3.25, .72), (0, 2.55, 3.90, .50)], sk, .28), E("head_jaw", (0, 2.55, 3.40), (.95, .90, .95), sk, .25)]
    face = patches("muzzle", head, [E("m", (0, 2.30, 4.05), (1.4, .80, 1.2), pale)], pale, .016, blend=0, only=["head_muzzle"])
    nose = [E("nostril", (.24, 2.55, 4.38), (.20, .16, .16), "#201713", .03, mirror="x"), fline("mouth", head, ((0, 2.18), (.2, 2.15), (.36, 2.25)), .045, "#2a1f19")]
    # the long skirt: broad hanging lobes, each a flat tongue with a rounded lower end
    skirt = []
    for sx, n in ((1, "r"), (-1, "l")):
        for i, (z, x, top, low, r, col) in enumerate(((1.35, 1.30, 3.9, 1.50, .66, sk), (.30, 1.42, 4.0, 1.75, .70, c), (-.75, 1.35, 3.8, 1.55, .68, sk), (-1.80, 1.30, 3.7, 1.80, .66, c), (-2.70, 1.00, 3.7, 1.70, .62, sk))):
            skirt.append(T(f"skirt{n}{i}", [(sx*x*.85, top, z, r*.95), (sx*x, (top+low)/2, z-.08, r*.78), (sx*x*.92, low, z-.16, r*.32)], col, .28))
    skirt += [T("skirt_chest", [(0, 3.3, 1.85, .95), (0, 2.4, 2.05, .72), (0, 1.55, 1.95, .28)], sk, .35),
              T("skirt_side", [(.62, 3.2, 1.90, .72), (.72, 2.3, 1.95, .55), (.70, 1.70, 1.90, .25)], c, .25, mirror="x"),
              T("skirt_rear", [(.55, 3.3, -3.0, .75), (.65, 2.5, -3.15, .55), (.62, 1.90, -3.05, .25)], c, .3, mirror="x")]
    legs, hoofs = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        for m, z in (("f", 1.15+.28*sx), ("h", -2.25-.28*sx)):
            legs += [T(f"leg_{m}{n}", [(sx*.82, 2.6, z, .52), (sx*.86, 1.45, z+.02, .36), (sx*.88, .45, z+.06, .27)], c, .2),
                     T(f"leg_sock_{m}{n}", [(sx*.87, 1.15, z+.04, .335), (sx*.88, .45, z+.06, .285)], leg, .02)]
            hoofs += [lathe(f"hoof_{m}{n}", R((sx*.88, 0, z+.12)), [[.38, 0], [.36, .20], [.27, .50]], "#2a211d"), E(f"cleft_{m}{n}", (sx*.88, .08, z+.52), (.09, .5, .35), "#140f0c", mode="sub")]
    mane = [E("mane_top", (0, 5.35, .85), (2.0, 1.55, 2.2), c, .55), E("mane_neck", (0, 4.75, 1.85), (1.9, 1.7, 1.6), sk, .45)]
    saddle = patches("saddle", core+mane[:1], [E("s", (0, 5.6, -.55), (2.2, 2.3, 1.7), "#bda486")], "#bda486", .018, blend=.1, only=["body_", "mane_top"])
    boss = [E("boss", (.50, 4.66, 3.22), (1.05, .46, .80), horn_c, .05, rot=(0, 0, -10), mirror="x"),
            T("horn", [(.70, 4.66, 3.22, .29), (1.22, 4.05, 3.20, .24), (1.45, 3.20, 3.28, .185), (1.85, 2.98, 3.45, .13), (2.18, 3.42, 3.55, .05)], horn_c, .08, mirror="x")]
    ridge = [E("boss_split", (0, 4.78, 3.35), (.10, .40, 1.2), "#8d7c60", mode="sub")]
    ears = [pointed_ear((.80, 4.15, 2.55), (-5, 10, -95), .70, .50, sk, "#7a6252", blend=.1)]
    tail = [T("tail", [(0, 4.2, -3.25, .40), (0, 3.3, -3.6, .26)], c, .25)]
    eyes = eye(head, hc, 42, 2, .17, "#3a2010", pupil="#060403", rim="#8a6f5a", sink=.4)
    return done("Musk ox standing: massive shoulder hump, long dark hair hanging in broad lobes almost to the knees, a pale saddle, broad horn boss across the brow with horns curving down and up, pale lower legs and dark hooves.",
                core+head, [*core, *mane, *skirt, *legs, *head, face, saddle, *ears, *tail], (0, 4.75, 3.0), .25, skin=nose, eyes=eyes, horn=[grp("horns", [*boss, *ridge]), *hoofs], hsize=1.7, setting=("forest",), thick=.25)

# ================================================================== polar bear cub
@piece("polar_bear_cub")
def polar_cub():   # standing, 75 cm long, 45 cm at the shoulder
    c, sh, nose_c = "#f4f1e8", "#e5ded0", "#1b1718"
    core = [E("body_chest", (0, 3.15, .65), (2.55, 2.75, 2.45), c), T("body_barrel", [(0, 3.15, .5, 1.28), (0, 3.20, -.8, 1.22), (0, 3.30, -1.75, 1.20)], c, .55),
            E("body_hip", (0, 3.30, -1.80), (2.55, 2.70, 2.35), c, .45), T("body_neck", [(0, 3.6, 1.2, 1.12), (0, 4.35, 2.05, .95)], c, .45)]
    hc = A([0, 4.65, 2.25])
    head = [E("head_skull", hc, (2.35, 2.05, 2.0), c, .3), E("head_cheek", (.55, 4.22, 2.55), (1.20, 1.10, 1.20), c, .35, mirror="x"),
            T("head_muzzle", [(0, 4.35, 2.90, .66), (0, 4.10, 3.65, .41)], c, .3), E("head_jaw", (0, 3.75, 3.15), (.80, .46, .95), c, .18)]
    nose = [E("nose", (0, 4.27, 3.99), (.60, .44, .34), nose_c, .1), fline("split", head, ((0, 4.05), (0, 3.86)), .04, "#3a2e2c", False),
            fline("mouth", head, ((0, 3.86), (.2, 3.78), (.40, 3.90)), .04, "#3a2e2c")]
    ears = [round_ear((.90, 5.33, 1.95), (-6, 16, -30), .82, .42, c, "#d9cdbc", blend=.14)]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .38*sx
        limbs += [T(f"leg_f{n}", [(sx*.82, 3.0, .85, .72), (sx*.92, 1.55, .95+dz*.5, .50), (sx*.95, .50, 1.15+dz, .50)], c, .25),
                  E(f"leg_thigh{n}", (sx*.85, 2.75, -1.75), (1.20, 2.3, 1.95), c, .3),
                  T(f"leg_h{n}", [(sx*.90, 2.4, -1.65, .66), (sx*.98, 1.35, -1.90-dz*.5, .47), (sx*.98, .48, -1.75-dz, .46)], c, .2)]
        for m, x, z in (("f", sx*.95, 1.40+dz), ("h", sx*.98, -1.50-dz)):
            limbs += paw(f"paw_{m}{n}", x, z, 1.10, c); horn += claws(f"claw_{m}{n}", x, z, 1.10, "#8d8276")
    tail = [T("tail", [(0, 3.7, -2.80, .34), (0, 3.45, -3.20, .20)], c, .2)]
    under = patches("shade", core, [E("u", (0, 1.7, -.4), (2.2, 1.3, 3.2), sh)], sh, .012, blend=.2, only=["body_"])
    eyes = eye(head, hc, 29, 8, .19, "#140c0a", pupil="#050403", rim="#4a423c", sink=.45)
    return done("Polar bear cub standing: thick white body on stout legs with broad paws, round head with small round ears, black eyes and a black nose on a short muzzle.",
                core+head, [*core, *limbs, *head, *ears, *tail, under], (0, 5.7, 2.25), .102, skin=nose, eyes=eyes, horn=horn, hsize=2.35, setting=("harbour",), thick=.22)

# ================================================================== hare
@piece("hare")
def hare():   # sitting on its haunches, 60 cm to the tips of the very long ears
    c, bk, cr, tip, pk = "#a9845a", "#8c6c4a", "#ece2cd", "#2e231c", "#b98a7c"
    core = [E("body_hip", (0, 2.20, -1.35), (2.25, 2.75, 2.85), c), T("body_back", [(0, 2.45, -1.25, 1.12), (0, 3.05, -.05, .95), (0, 3.20, .75, .82)], c, .55),
            E("body_chest", (0, 3.05, .75), (1.65, 2.15, 1.65), c, .45), T("body_neck", [(0, 3.5, .90, .72), (0, 4.60, 1.35, .52)], c, .35)]
    hc = A([0, 4.95, 1.55])
    head = [E("head_skull", hc, (1.40, 1.40, 1.55), c, .2), E("head_cheek", (.30, 4.66, 1.95), (.80, .82, 1.0), c, .22, mirror="x"),
            T("head_muzzle", [(0, 4.92, 1.95, .50), (0, 4.60, 2.60, .33)], c, .22)]
    nose = [fline("nose", head, ((0, 4.64), (.10, 4.70), (.18, 4.78)), .06, "#8a564a"), fline("split", head, ((0, 4.64), (0, 4.42)), .032, "#5a3a2c", False), fline("mouth", head, ((0, 4.42), (.12, 4.35), (.24, 4.40)), .032, "#5a3a2c")]
    ears = [grp("head_ear", [T("shell", [(0, -.2, 0, .24), (0, .65, 0, .42), (0, 1.60, -.03, .35), (0, 2.40, -.08, .12)], c),
                             E("cup", (0, 1.20, .36), (.48, 2.0, .38), pk, .02, mode="sub"),
                             grp("tip", [E("t", (0, 2.45, -.07), (.8, .85, .8), tip), T("s", [(0, 1.60, -.03, .357), (0, 2.40, -.08, .127)], tip, mode="intersect")])],
                at=[.36, 5.45, 1.20], rotate=[-10, 16, -15], blend=.12, mirror="x")]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .22*sx
        limbs += [T(f"leg_f{n}", [(sx*.52, 3.0, .90, .42), (sx*.54, 2.0, 1.05, .22), (sx*.55, 1.1, 1.20+dz*.5, .16), (sx*.56, .28, 1.45+dz, .15)], c, .15),
                  M(f"leg_thigh{n}", (sx*.82, 2.55, -1.75), (sx*1.05, 1.05, -.55), .80, 1.85, c, .12, long=1.3),
                  T(f"leg_shin{n}", [(sx*1.05, 1.05, -.60, .38), (sx*1.08, .48, -1.55, .24), (sx*1.10, .34, -1.60, .22)], c, .1),
                  T(f"leg_foot{n}", [(sx*1.10, .30, -1.60, .25), (sx*1.14, .24, -.45, .21), (sx*1.16, .22, .30, .21)], c, .08)]
        limbs += paw(f"paw_f{n}", sx*.56, 1.62+dz, .55, c) + paw(f"paw_h{n}", sx*1.16, .48, .60, c)
    tail = [T("tail", [(0, 1.70, -2.55, .42), (0, 2.05, -3.05, .36), (0, 2.45, -3.20, .20)], "#f4f0e6", .08)]
    cream = patches("cream", core+limbs, [E("bib", (0, 2.2, 1.6), (1.3, 2.0, 1.2), cr), E("under", (0, 1.0, -.7), (2.4, 1.0, 2.6), cr)], cr, .018, blend=.2, only=["body_", "leg_thigh"])
    back = patches("back", core+head, [E("b", (0, 4.15, -.9), (1.8, 1.9, 3.6), bk), E("cap", (0, 5.75, 1.45), (.8, .7, 1.4), bk)], bk, .014, blend=.2, only=["body_", "head_skull"])
    hH = Hide(head); q, n = hH.hits([look(hc, 56, 10)(0, 0)])
    ring_ = patches("eyering", head, [B("e", q[0], .82, cr, mirror="x")], cr, .014, blend=0, only=["head_skull", "head_cheek"])
    muz = patches("muzzle", head, [E("m", (0, 4.35, 2.45), (.9, .5, .9), cr)], cr, .012, blend=0, only=["head_muzzle", "head_cheek"])
    eyes = eye(head, hc, 56, 10, .25, "#4a260e", pupil="#0a0604", rim="#241812", sink=.5)
    return done("Hare sitting alert: lean brown body on long legs, big haunches and long hind feet, very long black-tipped ears, large eyes in pale rings, cream chest and a white tail.",
                core+head, [*core, *limbs, *head, *ears, cream, back, ring_, muz, *tail], (0, 5.6, 1.5), .08, skin=nose, eyes=eyes, hsize=1.4, setting=("forest", "farm"), thick=.14)

# ================================================================== honey badger
@piece("badger_honey")
def honey_badger():   # 95 cm with tail, 28 cm at the shoulder: low, broad, grey-white mantle over black
    c, mant, cap, dk, claw = "#27231f", "#bdb8ac", "#e6e1d3", "#171311", "#b9ae9e"
    core = [E("body_chest", (0, 2.35, .90), (2.30, 2.25, 2.3), c), T("body_barrel", [(0, 2.35, .8, 1.10), (0, 2.45, -.8, 1.15), (0, 2.45, -1.8, 1.08)], c, .5),
            E("body_hip", (0, 2.45, -1.9), (2.25, 2.2, 2.2), c, .4), T("body_neck", [(0, 2.6, 1.4, 1.05), (0, 2.95, 2.35, .85)], c, .45)]
    hc = A([0, 3.05, 2.65])
    head = [E("head_skull", hc, (1.90, 1.50, 1.85), c, .3), E("head_cheek", (.50, 2.72, 2.85), (1.0, .95, 1.2), c, .3, mirror="x"),
            T("head_muzzle", [(0, 2.92, 3.15, .62), (0, 2.62, 3.95, .36)], c, .28), E("head_jaw", (0, 2.30, 3.30), (.80, .42, 1.1), c, .15)]
    nose = [E("nose", (0, 2.74, 4.27), (.50, .36, .32), "#100c0c", .06), mouthline(head, [(4.05, 2.40), (3.6, 2.34), (3.2, 2.42)], r=.035, c="#6a4038")]
    ears = [round_ear((.84, 3.45, 2.30), (-6, 34, -52), .50, .30, c, "#4a3a34", blend=.1)]
    limbs, horn = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .34*sx
        limbs += [T(f"leg_f{n}", [(sx*.78, 2.20, 1.05, .66), (sx*1.00, 1.15, 1.20+dz*.5, .42), (sx*1.02, .36, 1.50+dz, .38)], c, .22),
                  E(f"leg_thigh{n}", (sx*.80, 1.95, -1.85), (1.0, 1.9, 1.7), c, .25),
                  T(f"leg_h{n}", [(sx*.90, 1.6, -1.8, .50), (sx*.98, .36, -1.85-dz, .34)], c, .15)]
        for m, x, z, w, L in (("f", sx*1.02, 1.72+dz, .85, .55), ("h", sx*.98, -1.65-dz, .78, .30)):
            limbs += paw(f"paw_{m}{n}", x, z, w, dk)
            horn += [T(f"claw{m}{n}{i}", [(x+d*w*.3, .30, z+.45*w-abs(d)*.12, .085), (x+d*w*.36, .20, z+.45*w+L*.6-abs(d)*.12, .065), (x+d*w*.40, .045, z+.45*w+L-abs(d)*.14, .032)], claw) for i, d in enumerate((-1, 0, 1))]
    tail = [T("tail", [(0, 2.85, -2.70, .48), (0, 2.45, -3.55, .40), (0, 1.90, -4.20, .15)], c, .3)]
    over_ = core+head
    mantle = patches("mantle", over_, [E("back", (0, 4.05, -1.0), (3.6, 2.15, 4.8), mant, rot=(2, 0, 0)), E("nape", (0, 4.20, 1.3), (2.9, 2.1, 3.0), mant)], mant, .02, blend=.25, only=["body_", "head_skull"])
    crown = patches("crown", head+core[3:], [E("top", (0, 4.15, 2.55), (2.5, 1.55, 3.1), cap, rot=(14, 0, 0))], cap, .04, blend=0, only=["head_skull", "head_muzzle", "body_neck"])
    rump = [E("tail_top", (0, 3.0, -3.0), (.7, .55, 1.3), mant, .12, rot=(-25, 0, 0))]
    eyes = eye(head, hc, 33, 6, .15, "#2a1408", pupil="#060403", rim="#4a3c36", sink=.4)
    return done("Honey badger walking: low broad black animal with a grey-white mantle from the crown to the tail, small flat head with tiny ears, short strong legs, long digging claws and a short thick tail.",
                core+head, [*core, *limbs, *head, *ears, *tail, mantle, crown, *rump], (0, 3.75, 2.65), .1, skin=nose, eyes=eyes, horn=horn, hsize=1.9, setting=("desert", "forest"), thick=.18)

# ================================================================== reindeer with a red nose (toy figure)
@piece("reindeer_with_red_nose")
def reindeer():   # young reindeer figure: back at 55 cm, 1.1 m to the antler tips
    c, dk, wh, hoof, au = "#cd8e52", "#a96c38", "#f3e8d4", "#3a2820", "#80502e"
    body_ = [E("body_chest", (0, 4.35, .75), (1.70, 2.05, 1.75), c), T("body_barrel", [(0, 4.40, .7, .86), (0, 4.50, -.4, .80), (0, 4.55, -1.15, .84)], c, .35),
             E("body_hip", (0, 4.55, -1.20), (1.70, 1.85, 1.65), c, .3), T("body_neck", [(0, 4.75, 1.05, .62), (0, 5.90, 1.55, .40), (0, 6.90, 1.75, .40)], c, .28)]
    legs, hoofs = [], []
    for sx, n in ((1, "r"), (-1, "l")):
        dz = .16*sx
        legs += [T(f"leg_f{n}", [(sx*.55, 4.2, .90, .42), (sx*.57, 2.95, .98+dz*.4, .215), (sx*.57, 1.85, 1.0+dz*.7, .215), (sx*.57, .45, 1.05+dz, .165)], c, .12),
                 T(f"leg_h{n}", [(sx*.55, 4.35, -1.30, .55), (sx*.60, 3.05, -.95-dz*.3, .29), (sx*.60, 1.95, -1.68-dz*.7, .20), (sx*.60, .45, -1.45-dz, .165)], c, .14),
                 B(f"knee{n}", (sx*.57, 1.95, 1.0+dz*.7), .46, c, .14)]
        for m, z in (("f", 1.10+dz), ("h", -1.40-dz)):
            hoofs += [lathe(f"hoof_{m}{n}", R((sx*(.57 if m == "f" else .60), 0, z)), [[.27, 0], [.25, .18], [.185, .55]], hoof), E(f"cleft_{m}{n}", (sx*(.57 if m == "f" else .60), .1, z+.28), (.06, .5, .25), "#1c120e", mode="sub")]
    hc = A([0, 7.55, 1.90])
    head = [E("head_skull", hc, (2.05, 1.95, 1.90), c, .25), E("head_cheek", (.42, 7.10, 2.35), (1.0, .95, 1.1), c, .25, mirror="x"),
            T("head_muzzle", [(0, 7.30, 2.45, .62), (0, 7.02, 3.20, .47)], c, .25), E("head_jaw", (0, 6.66, 2.80), (.80, .46, 1.0), c, .18)]
    muz = patches("muzzle_w", head, [E("m", (0, 6.60, 3.20), (1.5, .85, 1.45), wh)], wh, .012, blend=0, only=["head_muzzle", "head_jaw", "head_cheek"])
    mouth = [fline("mouth", head, ((0, 6.74), (.22, 6.76), (.44, 6.92)), .04, "#6a3226")]
    nose = [B("nose", (0, 7.22, 3.66), .74, "#d8231d", .02)]
    hH = Hide(head); q, n = hH.hits([look(hc, 34, 4)(0, 0)]); p, v = q[0], n[0]; T_ = basis(v); up = unit(A([0, 1, 0])-v*v[1])
    eyes = [E("white", p-v*.10, (.66, .74, .34), "#f8f4ec", rot=T_, mirror="x"), E("iris", p+v*.035, (.46, .54, .16), "#4a2410", rot=T_, mirror="x"), E("pupil", p+v*.095, (.29, .35, .09), "#120a06", rot=T_, mirror="x"),
            B("glint", p+v*.14+up*.11, .11, "#ffffff", mirror="x")]
    lid = [line("lid", head, [look(hc, 34+a, 4+e)(0, 0) for a, e in ((-17, 14), (0, 23), (17, 14))], .065, dk, .5, mirror="x")]
    ears = [grp("head_ear", [T("shell", [(0, -.15, 0, .22), (0, .45, 0, .38), (0, 1.05, -.02, .24), (0, 1.40, -.04, .06)], c), E("cup", (0, .62, .30), (.46, 1.05, .32), "#e7b49c", .02, mode="sub")],
                at=[.78, 8.02, 1.55], rotate=[-8, 22, -66], blend=.1, mirror="x")]
    ant = lambda nm, pts: T(nm, pts, au, .07, mirror="x")
    antl = [ant("beam", [(.42, 8.30, 1.75, .19), (.78, 9.25, 1.50, .16), (1.35, 9.85, 1.45, .145), (1.45, 10.85, 1.60, .115)]),
            ant("brow", [(.58, 8.75, 1.65, .14), (.45, 9.25, 2.05, .11), (.52, 9.70, 2.20, .09)]),
            ant("tine", [(.92, 9.45, 1.48, .13), (.72, 10.05, 1.25, .11), (.75, 10.50, 1.30, .085)]),
            ant("fork", [(1.35, 9.90, 1.46, .13), (1.95, 10.15, 1.50, .11), (2.20, 10.60, 1.55, .085)])]
    coat_base = body_+legs
    bib = patches("bib", body_, [E("b", (0, 4.90, 1.85), (1.05, 2.60, 1.20), wh), E("belly", (0, 3.45, -.2), (1.7, .95, 2.9), wh)], wh, .016, blend=.08)
    spots_ = []
    H = Hide(body_)
    q, n = H.hits([sray(1)(z, y) for z, y in ((.05, 4.95), (-.55, 4.70), (-.95, 5.05), (-1.40, 4.72), (.45, 4.55))])
    spots = patches("spots", body_, [B(f"sp{i}", p, d, wh, mirror="x") for i, (p, d) in enumerate(zip(q, (.30, .24, .26, .28, .20)))], wh, .018, blend=0)
    tail = [T("tail", [(0, 4.95, -1.85, .32), (0, 5.45, -2.20, .27), (0, 5.95, -2.20, .08)], c, .12), E("tail_w", (0, 5.35, -2.40), (.34, .80, .24), wh, .05, rot=(-18, 0, 0))]
    coat = [*coat_base, *head, muz, *ears, bib, spots, *tail, *lid, *mouth]
    ls = [("Plastic", coat, .45, True), ("Plastic_nose", nose, .08, False), ("Plastic_antlers", antl, .55, False), ("Plastic_hooves", hoofs, .3, False), ("Plastic_eyes", eyes, .1, False)]
    lo, hi = zip(*[bounds([x for x in s if x["name"] not in ("spots", "bib", "muzzle_w") and not x["name"].startswith("cleft")]) for _, s, _, _ in ls]); lo, hi = np.min(lo, 0), np.max(hi, 0)
    off = A([0, 0, -(lo[2]+hi[2])/2]); K = .1
    out = [layer(n_, "plastic", [grp(n_, [grp("m", s, at=R(off))], size=K)], rough=r, hollow=h, finish="painted") for n_, s, r, h in ls]
    return ("Reindeer with a red nose: friendly toy figure of a slender young deer on long thin legs with big eyes, a round red nose, small branched antlers, white bib and belly, spotted back and a short upturned tail.",
            out, {"depicts": "reindeer", "setting": ["home"], "sockets": {"head": {"takes": "head", "at": R((A((0, 8.1, 1.9))+off)*K), "size": .2}}})

run(__file__)
