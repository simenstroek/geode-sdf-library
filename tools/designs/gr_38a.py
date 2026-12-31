"""Sheet 38, rows 1 and 2: raptors, owls, waders and parrots. python tools/designs/gr_38a.py [id ...]
Every bird is measured off its picture shown 500 px wide, head to the left: z = (250-px)/100 (front +z), y = (ground-py)/100;
the whole is then scaled to life size. Bodies are blended ellipsoids, wings lie on the flank, colours are the skin itself raised a little."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
from grow_kit import *
from ev2_b03 import B, T, F, eyes, A, R, Hide
from he04 import inflate
from beasts import look


def lite(x, g=.78):
    "the render is dim: every colour a step lighter"
    if isinstance(x, list): return [lite(q, g) for q in x]
    if not isinstance(x, dict): return x
    y = {k: lite(v, g) if isinstance(v, (list, dict)) else v for k, v in x.items()}
    if "color" in y: y["color"] = "#"+"".join(f"{round(255*(int(y['color'][i:i+2], 16)/255)**g):02x}" for i in (1, 3, 5))
    return y


def recolour(x, c):
    y = {**x, "color": c}
    if "children" in y: y["children"] = [recolour(q, c) for q in y["children"]]
    return y


class Bird:
    def __init__(s, gy, off=250):
        s.gy, s.off = gy, off
        s.body, s.wings, s.feather, s.horn, s.eyes = [], [], [], [], []

    def p(s, px, py, x=0): return (x, (s.gy-py)/100, (s.off-px)/100)

    def E(s, n, c, px, py, l, h, ang=0, w=None, x=0, blend=0, **k):
        "ellipsoid seen from the side: length, height (pixels), front end up by ang; w wide, x off the middle"
        w = w if w is not None else h*.82
        return B(n, s.p(px, py, x/100), (w/100, h/100, l/100), c, blend, rotate=[-ang, 0, 0], **k)

    def side(s, n, pts, c="#888888"):
        "cutter: a convex outline in the side view, right through the bird"
        q = [((px-s.off)/100, (s.gy-py)/100) for px, py in pts]
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        return poly(n, q, -3.5, 3.5, c, rotate=[0, 90, 0])

    def paint(s, n, skin, cutters, c, rise=.02, to=None):
        "the skin, `rise` proud, in colour c where the cutters pass through it"
        cut = [{**recolour(x, c), "blend": x.get("blend", 0) if i else 0} for i, x in enumerate(cutters)]
        g = grp(n, [grp("cut_"+n, cut), grp("skin_"+n, inflate(skin, rise, c), mode="intersect")])
        (s.feather if to is None else to).append(g)

    def spots(s, n, skin, pts, l, h, c, rise=.045, ang=20):
        s.paint(n, skin, [s.E(f"{n}{i}", c, px, py, l, h, ang, w=700) for i, (px, py) in enumerate(pts)], c, rise)

    def neck(s, pts, c, blend=.14, n="neck"):
        return T(n, [(*s.p(px, py), r/100) for px, py, r in pts], c, blend)

    def wing(s, c, px, py, l, h, ang, x, w):
        "one folded wing on each flank; x: its middle off the centre line, w: its thickness (pixels)"
        sh = s.E("wing", c, px, py, l, h, ang, w=w, x=x, mirror="x")
        s.wings.append(sh); s.feather.append(sh)

    def blade(s, n, a, b, wid, th, c, xa, xb, to=None):
        "flat pointed feather group from pixel a (xa off the middle) to pixel b; mirrored"
        (s.feather if to is None else to).append(F(n, s.p(*a, xa/100), s.p(*b, xb/100), wid/100, th/100, c, nrm=(1, 0, 0), long=1.06, mirror="x"))

    def mid(s, n, a, b, wid, th, c, long=1.06):
        "flat feather group in the middle (tail)"
        d = A(s.p(*b))-A(s.p(*a))
        s.feather.append(F(n, s.p(*a), s.p(*b), wid/100, th/100, c, nrm=(0, -d[2], d[1]) if d[2] < 0 else (0, d[2], -d[1]), long=long))

    def head(s, px, py, shapes, yaw=0, pitch=0, n="head"):
        "a group at the head's middle: local +z forward, units of 100 px"
        return grp(n, shapes, at=R(s.p(px, py)), rotate=[pitch, yaw, 0])

    def layers(s, H, px0, px1, pale=None, extra=()):
        "H: life height in m of one design unit; px0, px1: the picture's extent, for centring"
        z = -(s.off-(px0+px1)/2)/100
        out = []
        for n, m, sh, ro, hol in (("Feather", "feather", s.feather, .75, True), ("Horn", "horn", s.horn, .45, False), ("Eyes", "obsidian", s.eyes, .1, False)):
            if sh: out.append(layer(n, m, [grp(n, [grp("m", sh if n == "Eyes" else lite(sh), at=P(0, 0, z))], size=round(H, 6))], rough=ro, hollow=hol))
        return out

    def tags(s, H, px0, px1, hx, hy, hw, setting=("forest",)):
        z = -(s.off-(px0+px1)/2)/100
        at = A(s.p(hx, hy))+A((0, 0, z))
        return {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": R(at*H), "size": round(hw/100*H, 4)}}}


def eyeset(head, az, el, r, iris, pupil="#100b08", ring_=None, sink=.45, ringw=1.35):
    e = eyes(head, (0, 0, 0), az, el, r, iris, pupil, sink)
    if ring_:
        q = A(e[0]["at"]); o = q/np.linalg.norm(q)
        e.insert(0, B("lid", q-o*r*.42, 2*r*ringw, ring_, mirror="x"))
    return e


def toes(b, x, px, z_py, L, r, c, claw, dirs, y=None, n="toe"):
    "toes on the ground from the foot under pixel px; dirs: (angle off forward in degrees, length share)"
    foot = A(((x)/100, r/100, (b.off-px)/100))
    b.horn.append(B(f"{n}_pad", foot+A((0, r*.004, 0)), (r*.028, r*.02, r*.028), c))
    for i, (a, k) in enumerate(dirs):
        d = A((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        m = foot+d*L*k*.55/100+A((0, r*.45/100, 0)); tip = foot+d*L*k/100+A((0, -r*.25/100, 0))
        b.horn.append(rod(f"{n}{i}a", foot, m, r*.85/100, c, round_=1))
        b.horn.append(rod(f"{n}{i}b", m, tip, r*.70/100, c, round_=1))
        if claw:
            end = tip+d*r*1.5/100; end[1] = r*.35/100
            b.horn.append(T(f"{n}{i}c", [(*tip, r*.48/100), (*((tip+end)/2+A((0, r*.3/100, 0))), r*.40/100), (*end, r*.20/100)], claw, .01))


FRONT3 = ((-38, .9), (2, 1.0), (40, .85), (178, .65))
ZYGO = ((-20, .95), (20, 1.0), (158, .8), (-162, .75))


def wader(b, hip, ankle, foot, x, r, c, toe=62, lift=False, n="leg"):
    "long leg: hip (px, py), ankle joint that points back, foot on the ground; x: half stance"
    for sg, h, a, f in zip((1, -1), hip, ankle, foot):
        X = sg*x
        H, K, E = b.p(*h, X*.8/100), b.p(*a, X/100), b.p(f[0], f[1], X/100)
        E = (E[0], r*.0082, E[2])
        up = tuple(np.array(H)*1+(np.array(H)-np.array(K))*.45)
        b.horn += [rod(f"{n}a{sg}", up, K, r*1.05/100, c, round_=1), rod(f"{n}b{sg}", K, E, r*.9/100, c, round_=1),
                   B(f"{n}k{sg}", K, (r*.026, r*.036, r*.030), c, r*.006)]
        toes(b, X, f[0], None, toe, r*.82, c, None, FRONT3, n=f"{n}t{sg}")


def raptor_feet(b, feet, x, r, L, yl="#f0b928", claw="#33292a"):
    for sg, (px, hipx, hipy) in zip((1, -1), feet):
        X = sg*x
        b.horn.append(rod(f"tarsus{sg}", b.p(hipx, hipy, X/100), ((X)/100, r/100, (b.off-px)/100), r*1.15/100, yl, round_=1))
        toes(b, X, px, None, L, r, yl, claw, FRONT3, n=f"t{sg}")


# ------------------------------------------------------------------ birds of prey
def hooked(c_up, c_tip, cere, z, s, deep=1.0):
    "hooked bill from the face at depth z, s: scale (design units)"
    return [B("cere", (0, -.02*s, z), (.34*s, .30*s*deep, .34*s), cere),
            T("upper", [(0, .01*s, z, .15*s*deep), (0, -.01*s, z+.24*s, .115*s*deep), (0, -.09*s, z+.36*s, .075*s), (0, -.25*s*deep, z+.35*s, .022*s)], c_up, .02),
            T("hook", [(0, -.07*s, z+.35*s, .070*s), (0, -.24*s*deep, z+.355*s, .026*s)], c_tip, .02),
            T("lower", [(0, -.14*s, z-.02*s, .10*s), (0, -.16*s, z+.20*s, .04*s)], cere, .02)]


def raptor(b, c, c_head, dk, w_c, w_dk, head, neck, body, chest, rear, wing, prim, tail, yaw, bill_s, iris):
    hx, hy, hl, hh = head
    bx_, by, bl, bt, ba = body
    b.body = [b.E("body", c, bx_, by, bl, bt, ba, w=bt*.86), b.E("chest", c, *chest, chest[2], w=chest[2]*.95, blend=.3) if False else b.E("chest", c, chest[0], chest[1], chest[2], chest[2], 0, w=chest[2]*.95, blend=.3),
              b.neck(neck, c, .22), b.E("rear", c, *rear, blend=.22)]
    b.feather += b.body
    hd = [B("skull", (0, 0, 0), (hl*.0085, hh/100, hl/100), c_head), B("face", (0, -hh*.0006, hl*.0028), (hl*.0060, hh*.0068, hl*.0068), c_head, .12),
          B("brow", (hl*.0028, hh*.0022, hl*.0026), (hl*.0030, hh*.0017, hl*.0048), c_head, .07, mirror="x")]
    bill = hooked("#77757c", "#33303a", "#f0c02c", hl*.0046, bill_s)
    e = eyeset(hd, 52, 6, .078 if bill_s < 1 else .085, iris, ring_="#3a2618", sink=.5, ringw=1.3)
    b.feather.append(b.head(hx, hy, hd, yaw=yaw)); b.horn.append(b.head(hx, hy, bill, yaw=yaw, n="bill")); b.eyes.append(b.head(hx, hy, e, yaw=yaw, n="eyes"))


@piece("buzzard")
def buzzard():
    # common buzzard standing, 42 cm high
    c, dk, dk2, cr, br, rust = "#8d6544", "#563a28", "#6c4a32", "#f0e2c4", "#76503a", "#a86f42"
    b = Bird(462)
    raptor(b, c, "#8a6648", dk, dk2, dk, (176, 100, 122, 98), [(215, 190, 54), (182, 112, 40)], (232, 262, 240, 158, 50), (185, 222, 135),
           (300, 335, 130, 90, 30), None, None, None, 38, .88, "#e8a828")
    # pale breast with streaks, barred trousers
    b.paint("breast", b.body, [b.E("br1", cr, 165, 245, 190, 130, 62, w=600), b.E("br2", cr, 162, 170, 80, 90, 0, w=600)], cr, .025)
    b.spots("streak", b.body, [(150, 215), (185, 205), (168, 240), (130, 245), (205, 248), (148, 272), (188, 272), (218, 285), (165, 300), (200, 312), (125, 210)], 34, 13, br, ang=72)
    b.paint("cheek", [b.body[2]], [b.E("th", cr, 190, 135, 70, 30, 30, w=600)], cr, .035)
    b.wing(dk2, 298, 270, 225, 112, 43, 54, 48)
    b.paint("shoulder", b.wings, [b.E("sh", c, 260, 222, 130, 62, 35, w=600)], c, .02)
    for j, (y0, x0) in enumerate(((262, 262), (290, 295))):
        b.paint(f"cov{j}", b.wings, [b.E(f"f{j}{i}", "#9a7452", x0+i*27-12, y0+i*16-6, 34, 15, -30, w=600) for i in range(4)], "#9a7452", .035+j*.004)
    b.paint("sec", b.wings, [b.side("s", [(280, 312), (385, 330), (400, 385), (330, 370)])], dk, .048)
    b.blade("prim", (320, 310), (422, 395), 46, 22, dk, 55, 16)
    b.blade("prim2", (330, 335), (402, 404), 34, 18, "#3d2a1f", 46, 12)
    b.mid("tail", (285, 330), (418, 438), 74, 22, "#b59a7c")
    for i, (px, py) in enumerate(((345, 381), (372, 402), (398, 423))):
        b.paint(f"tbar{i}", [b.feather[-1-i]], [b.E("tb", br, px, py, 14, 110, 45, w=600)], br, .006)
    for sg, (a, z) in zip((1, -1), (((200, 330), (192, 405)), ((262, 340), (250, 418)))):
        t = T(f"thigh{sg}", [(*b.p(*a, sg*.38), .37), (*b.p(*z, sg*.40), .17)], rust, .14); b.feather.append(t)
    raptor_feet(b, ((180, 192, 400), (248, 250, 410)), 40, 12, 56)
    b.feather.append(b.neck([(235, 300, 40), (215, 345, 35)], c, .2, "hipf"))
    H = .42/4.2
    return ("Common buzzard standing: compact brown bird of prey with a short neck, streaked cream breast, barred tail, hooked beak and yellow feet.",
            b.layers(H, 105, 430), b.tags(H, 105, 430, 176, 80, 84))


@piece("golden_eagle")
def golden_eagle():
    # golden eagle standing, 72 cm high
    c, dk, gold_, cov, rust = "#8a5a32", "#54331f", "#d09a4c", "#b07c48", "#754a2a"
    b = Bird(466)
    raptor(b, c, "#a8723a", dk, c, dk, (160, 88, 128, 98), [(212, 195, 66), (178, 112, 44)], (232, 255, 265, 172, 52), (180, 210, 135),
           (305, 335, 150, 100, 30), None, None, None, 6, 1.18, "#e09a24")
    b.paint("nape", [b.body[2]], [b.E("np", gold_, 235, 135, 110, 190, 30, w=600)], gold_, .02)
    b.wing(c, 302, 268, 255, 130, 40, 58, 52)
    b.paint("shoulder", b.wings, [b.E("sh", cov, 258, 215, 150, 70, 32, w=600)], cov, .02)
    for j, (x0, y0, col) in enumerate(((250, 255, "#c08c52"), (285, 290, "#754a2a"))):
        b.paint(f"cov{j}", b.wings, [b.E(f"f{j}{i}", col, x0+i*29, y0+i*17, 38, 17, -30, w=600) for i in range(4)], col, .034+j*.005)
    b.paint("sec", b.wings, [b.side("s", [(280, 318), (400, 335), (420, 400), (335, 375)])], dk, .05)
    b.blade("prim", (330, 310), (455, 395), 52, 24, dk, 60, 18)
    b.blade("prim2", (335, 340), (430, 412), 40, 20, "#32201a", 50, 14)
    b.mid("tail", (295, 340), (440, 432), 96, 28, "#4e3220")
    b.mid("tail_u", (290, 355), (385, 415), 90, 34, "#96714a")
    for sg, (a, z) in zip((1, -1), (((195, 310), (188, 405)), ((268, 330), (258, 420)))):
        b.feather.append(T(f"thigh{sg}", [(*b.p(*a, sg*.42), .45), (*b.p(*z, sg*.45), .20)], rust, .14))
    b.feather.append(b.neck([(240, 300, 46), (220, 345, 38)], c, .2, "hipf"))
    raptor_feet(b, ((170, 188, 400), (245, 258, 415)), 46, 15, 68)
    H = .72/4.3
    return ("Golden eagle standing: large dark brown eagle with a golden nape, big hooked beak, feathered legs and strong yellow talons.",
            b.layers(H, 70, 462), b.tags(H, 70, 462, 160, 68, 90))


# ------------------------------------------------------------------ owls
def owl_beak(hd, y, z, s, c="#c9b79a"):
    return [T("beak", [(0, y+.08*s, z-.06*s, .11*s), (0, y-.04*s, z+.08*s, .085*s), (0, y-.19*s, z+.05*s, .022*s)], c, .02)]


def on_face(b, hd, n, spots, c, rise):
    "paint on the head, spots: (x, y, width, height, turn) in head units"
    cut = [B(f"{n}{i}", (x, y, 1.0), (w, h, 2.0), c, rotate=[0, 0, t]) for i, (x, y, w, h, t) in enumerate(spots)]
    return grp(n, [grp("cut_"+n, cut), grp("skin_"+n, inflate(hd, rise, c), mode="intersect")])


@piece("barn_owl")
def barn_owl():
    # barn owl 35 cm: heart face, black eyes, long pale legs
    wh, gold_, grey, rim, pink = "#f5f0e4", "#dba45e", "#8d8b92", "#a9692f", "#b9978c"
    b = Bird(465)
    b.body = [b.E("body", wh, 222, 270, 250, 150, 62, w=138), b.E("chest", wh, 185, 235, 135, 135, 0, w=138, blend=.3),
              b.neck([(200, 210, 68), (182, 150, 64)], wh, .3), b.E("rear", wh, 290, 340, 130, 80, 42, blend=.25)]
    b.feather += b.body
    b.paint("back", b.body, [b.side("bk", [(228, 150), (420, 330), (390, 390), (250, 240)])], gold_, .022)
    b.wing(gold_, 292, 295, 240, 108, 55, 47, 42)
    b.paint("grey", b.wings, [b.E("g1", grey, 252, 225, 90, 40, 45, w=600), b.E("g2", grey, 288, 262, 40, 30, 50, w=600), b.E("g3", grey, 268, 280, 34, 26, 50, w=600),
                             b.E("g4", grey, 312, 295, 44, 28, 55, w=600), b.E("g5", grey, 292, 320, 34, 24, 55, w=600), b.E("g6", grey, 332, 334, 40, 26, 55, w=600)], grey, .025)
    b.paint("edge", b.wings, [b.side("e", [(214, 225), (232, 225), (330, 395), (305, 400)])], wh, .035)
    b.spots("dot", b.wings, [(265, 222), (298, 250), (322, 280), (345, 318), (300, 285), (275, 250)], 11, 11, "#f5f0e4", .048)
    for i, (a, z) in enumerate((((300, 335), (385, 420)), ((322, 320), (388, 398)))):
        b.blade(f"prim{i}", a, z, 40-i*8, 20-i*3, ("#c98d4c", "#b57b40")[i], 46-i*4, 14)
    for i, t in enumerate((.35, .62, .88)):
        for k in (0, 1):
            px, py = (300+85*t, 335+85*t) if k == 0 else (322+66*t, 320+78*t)
            b.spots(f"bar{k}{i}", [b.feather[-2+k-0]] if False else [x for x in b.feather if x["name"] == f"prim{k}"], [(px, py)], 14, 70, "#77737a", .008, ang=45)
    b.mid("tail", (290, 350), (415, 402), 80, 24, "#e8dcc6")
    hd = [B("skull", (0, 0, 0), (1.56, 1.50, 1.20), gold_), B("back", (0, -.10, -.15), (1.30, 1.30, 1.00), gold_, .2),
          box("flat", [0, 0, 1.52], [3, 3, 2], gold_, mode="sub", blend=.14)]
    disc = [(.33, .12, .86, 1.06, 24), (-.33, .12, .86, 1.06, -24), (0, -.14, .92, 1.00, 0), (0, -.52, .40, .52, 0)]
    face = [on_face(b, hd, "rim", [(x, y, w+.13, h+.13, t) for x, y, w, h, t in disc], rim, .025), on_face(b, hd, "disc", disc, "#fbf8f0", .048),
            T("ridge", [(0, .12, .57, .025), (0, -.22, .585, .05)], "#f0e2cc", .08)]
    E = [B("socket", (.29, .07, .55), (.31, .28, .14), "#c08a60", mirror="x"), B("eye", (.29, .06, .575), .23, "#150e0c", mirror="x"),
         B("glint", (.33, .11, .69), .06, "#f6f6f0", mirror="x")]
    b.feather.append(b.head(180, 122, [*hd, *face], yaw=18))
    b.horn.append(b.head(180, 122, owl_beak(hd, -.29, .59, .85, "#d8bfa0"), yaw=18, n="bill"))
    b.eyes.append(b.head(180, 122, E, yaw=18, n="eyes"))
    for sg, (a, k, f) in zip((1, -1), (((200, 350), (178, 405), (170, 445)), ((258, 362), (240, 415), (232, 458)))):
        b.feather.append(T(f"leg{sg}", [(*b.p(*a, sg*.34), .33), (*b.p(*k, sg*.36), .17), (*b.p(f[0]+2, 440, sg*.36), .12)], wh, .1))
        b.horn.append(rod(f"ankle{sg}", b.p(f[0]+3, 430, sg*.36), (sg*.36, .09, (250-f[0])/100), .085, pink, round_=1))
        toes(b, sg*36, f[0], None, 46, 8.5, pink, "#5a4540", FRONT3, n=f"t{sg}")
    H = .35/4.2
    return ("Barn owl standing: white heart-shaped face with a tan rim and black eyes, golden back with grey patches, white underside and long pale legs.",
            b.layers(H, 105, 420), b.tags(H, 105, 420, 180, 95, 145, ("farm", "forest")))


def round_owl(b, base, head_c, yaw, hw, hh, hx, hy):
    hd = [B("skull", (0, 0, 0), (hw/100, hh/100, hw*.0082), head_c), B("back", (0, -.15, -.10), (hw*.0090, hh*.0095, hw*.0072), head_c, .2),
          box("flat", [0, 0, hw*.0038+1.0], [3, 3, 2], head_c, mode="sub", blend=.2)]
    return hd


@piece("snowy_owl")
def snowy_owl():
    # snowy owl 55 cm: round head, white with dark bars, feathered feet
    wh, bar, yl = "#f4f3ef", "#4f4640", "#f6c21c"
    b = Bird(465)
    b.body = [b.E("body", wh, 232, 285, 270, 200, 62, w=188), b.E("chest", wh, 200, 245, 180, 180, 0, w=180, blend=.35),
              b.neck([(200, 225, 78), (188, 160, 72)], wh, .3), b.E("rear", wh, 305, 365, 140, 100, 35, blend=.3)]
    b.feather += b.body
    bars = []
    for r_, (y, x0, x1) in enumerate(((252, 130, 215), (277, 122, 235), (302, 140, 250), (327, 132, 262), (352, 150, 278), (377, 172, 270))):
        for i, x in enumerate(range(x0+(r_ % 2)*13, x1, 34)):
            bars += [(x, y+(3 if i % 2 else 0))]
    b.spots("bar", b.body, bars, 22, 7, bar, .02, ang=12)
    b.wing(wh, 308, 305, 232, 124, 52, 66, 44)
    ws = [(292, 225), (320, 240), (278, 250), (308, 268), (340, 270), (295, 295), (328, 300), (360, 303), (315, 325), (348, 332), (380, 340), (338, 355), (372, 368), (398, 372)]
    b.paint("wspot", b.wings, [b.E(f"ws{i}", bar, x, y, 17, 9, -35, w=700) for i, (x, y) in enumerate(ws)], bar, .022)
    b.blade("prim", (340, 340), (432, 428), 52, 26, "#e9e8e4", 62, 18)
    b.blade("prim2", (335, 372), (410, 438), 36, 20, "#dedcd6", 50, 14)
    b.mid("tail", (300, 370), (408, 440), 90, 30, wh)
    for i, (px, py) in enumerate(((383, 394), (405, 418))):
        b.paint(f"pb{i}", [x for x in b.feather if x["name"] in ("prim", "prim2", "tail")], [b.E("p", "#8b837c", px, py, 9, 80, 42, w=600)], "#8b837c", .006)
    hd = round_owl(b, wh, wh, 15, 170, 152, 190, 135)
    b.spots_head = None
    crown = on_top = grp("crown", [grp("cut_cr", [B(f"c{i}", (x, 1.0, z), (.09, 2.0, .09), "#6a615a") for i, (x, z) in enumerate(((0, .30), (.22, .18), (-.22, .18), (.11, 0), (-.11, 0), (.36, -.02), (-.36, -.02), (0, -.2), (.25, -.2), (-.25, -.2)))]),
                                   grp("skin_cr", inflate(hd, .016, "#6a615a"), mode="intersect")])
    disc = on_face(b, hd, "disc", [(.34, .02, .66, .62, 0), (-.34, .02, .66, .62, 0)], "#fbfaf7", .022)
    lids = on_face(b, hd, "lids", [(.34, .23, .36, .07, 6), (-.34, .23, .36, .07, -6)], "#8a827c", .032)
    E = []
    for sg in (1, -1):
        E += [B(f"eye{sg}", (sg*.33, .07, .62), (.31, .25, .18), yl), B(f"pupil{sg}", (sg*.325, .07, .70), (.14, .14, .07), "#120c08"), B(f"glint{sg}", (sg*.30, .11, .735), .045, "#f8f8f4")]
    b.feather.append(b.head(hx := 190, 135, [*hd, crown, disc, lids], yaw=15))
    b.horn.append(b.head(190, 135, owl_beak(hd, -.22, .70, 1.15, "#3d3836"), yaw=15, n="bill"))
    b.eyes.append(b.head(190, 135, E, yaw=15, n="eyes"))
    for sg, (a, f) in zip((1, -1), (((195, 370), (165, 447)), ((275, 385), (250, 458)))):
        X = sg*.50
        b.feather += [T(f"leg{sg}", [(*b.p(*a, sg*.44), .42), (X, .24, (250-f[0]-12)/100, ), ] if False else [(*b.p(*a, sg*.44), .42), (X, .24, (250-f[0]-14)/100, .25)], wh, .15),
                      B(f"foot{sg}", (X, .17, (250-f[0])/100), (.52, .34, .62), wh, .1)]
        for j, dx in enumerate((-.19, .02, .22)):
            z = (250-f[0])/100+.30-abs(dx)*.25
            b.feather.append(B(f"toe{sg}{j}", (X+dx, .12, z), (.21, .23, .40), wh, .05))
            b.horn.append(T(f"claw{sg}{j}", [(X+dx, .13, z+.18, .045), (X+dx*1.15, .11, z+.29, .035), (X+dx*1.2, .02, z+.31, .016)], "#38302c", .01))
    H = .55/4.3
    return ("Snowy owl standing: white all over with dark bars and spots, round head without tufts, yellow eyes, black bill and thickly feathered feet.",
            b.layers(H, 92, 430), b.tags(H, 92, 430, 190, 105, 170, ("mountain",)))


@piece("horned_owl")
def horned_owl():
    # great horned owl 52 cm: ear tufts, orange eyes, barred belly
    br, dk, tan, pale, cr, yl = "#8c6c4e", "#46342a", "#c69d6c", "#d8c29c", "#f2ead8", "#f5b515"
    b = Bird(470)
    b.body = [b.E("body", pale, 222, 290, 265, 188, 68, w=182), b.E("chest", pale, 195, 250, 170, 170, 0, w=178, blend=.35),
              b.neck([(200, 230, 76), (186, 165, 70)], br, .3), b.E("rear", br, 290, 368, 135, 100, 38, blend=.3)]
    b.feather += b.body
    bars = [(x+(r_ % 2)*14, y+(4 if (x//32) % 2 else 0)) for r_, (y, x0, x1) in enumerate(((292, 122, 260), (314, 126, 262), (336, 130, 262), (358, 140, 266), (380, 160, 268))) for x in range(x0, x1, 40)]
    b.spots("bar", b.body, bars, 30, 7, "#6b4c36", .02, ang=8)
    b.paint("mottle", b.body, [b.E(f"m{i}", dk, x, y, w_, h, 70, w=600) for i, (x, y, w_, h) in enumerate(((122, 240, 46, 18), (158, 250, 52, 20), (205, 245, 56, 22), (240, 252, 44, 20), (140, 275, 36, 14), (222, 278, 40, 16), (182, 224, 34, 15)))], dk, .03)
    b.paint("bib", b.body, [b.E("bi", cr, 185, 205, 70, 130, 90, w=600), b.E("bi2", cr, 172, 250, 110, 34, 85, w=600)], cr, .042)
    b.paint("back", b.body, [b.side("bk", [(238, 165), (400, 340), (380, 400), (268, 250)])], br, .032)
    b.wing(br, 305, 305, 240, 120, 55, 66, 44)
    ws = [(272, 232), (298, 258), (270, 272), (325, 285), (296, 300), (350, 318), (318, 332), (368, 355), (340, 362), (300, 345)]
    b.paint("wdk", b.wings, [b.E(f"wd{i}", dk, x, y, 34, 17, -40, w=700) for i, (x, y) in enumerate(ws)], dk, .022)
    b.paint("wpale", b.wings, [b.E(f"wp{i}", pale, x+9, y+11, 16, 9, -30, w=700) for i, (x, y) in enumerate(ws)], pale, .032)
    b.blade("prim", (330, 350), (398, 420), 50, 26, dk, 62, 18)
    b.blade("prim2", (318, 374), (382, 428), 36, 20, br, 50, 14)
    b.mid("tail", (285, 380), (382, 446), 92, 30, tan)
    for i, (px, py) in enumerate(((345, 420), (366, 434))):
        b.paint(f"tb{i}", [x for x in b.feather if x["name"] == "tail"], [b.E("t", dk, px, py, 9, 90, 45, w=600)], dk, .008)
    hd = round_owl(b, br, br, 12, 172, 148, 186, 140)
    rim = on_face(b, hd, "rim", [(.36, -.02, .76, .76, 0), (-.36, -.02, .76, .76, 0)], dk, .018)
    disc = on_face(b, hd, "disc", [(.34, -.02, .64, .66, 0), (-.34, -.02, .64, .66, 0)], tan, .030)
    brow = on_face(b, hd, "brow", [(.30, .28, .56, .11, 30), (-.30, .28, .56, .11, -30)], "#cdb48c", .042)
    fore = on_face(b, hd, "fore", [(0, .46, .34, .52, 0)], "#6a5240", .036)
    chin = on_face(b, hd, "chin", [(.20, -.42, .46, .24, -12), (-.20, -.42, .46, .24, 12)], cr, .050)
    E = []
    for sg in (1, -1):
        E += [B(f"ring{sg}", (sg*.34, .04, .60), (.38, .36, .12), "#2c1e16"), B(f"eye{sg}", (sg*.34, .04, .64), (.31, .30, .14), yl),
              B(f"pupil{sg}", (sg*.335, .04, .705), (.15, .15, .05), "#120c08"), B(f"glint{sg}", (sg*.31, .085, .73), .05, "#f8f8f4")]
    tufts = [T("tuft", [(.46, .42, .18, .17), (.68, .76, .08, .09), (.82, .98, .0, .025)], dk, .06, mirror="x"),
             T("tuftin", [(.45, .48, .28, .07), (.64, .76, .17, .045), (.74, .90, .09, .02)], tan, .02, mirror="x")]
    b.feather.append(b.head(186, 142, [*hd, rim, disc, brow, fore, chin, *tufts], yaw=12))
    b.horn.append(b.head(186, 142, owl_beak(hd, -.18, .69, 1.25, "#4a4448"), yaw=12, n="bill"))
    b.eyes.append(b.head(186, 142, E, yaw=12, n="eyes"))
    for sg, (a, f) in zip((1, -1), (((188, 375), (165, 450)), ((268, 390), (238, 462)))):
        X = sg*.48
        b.feather += [T(f"leg{sg}", [(*b.p(*a, sg*.42), .40), (X, .25, (250-f[0]-14)/100, .23)], tan, .15), B(f"foot{sg}", (X, .16, (250-f[0])/100), (.48, .32, .58), tan, .1)]
        for j, dx in enumerate((-.19, .02, .22)):
            z = (250-f[0])/100+.30-abs(dx)*.25
            b.feather.append(B(f"toe{sg}{j}", (X+dx, .11, z), (.19, .21, .38), tan, .04))
            b.horn.append(T(f"claw{sg}{j}", [(X+dx, .12, z+.17, .048), (X+dx*1.15, .11, z+.29, .038), (X+dx*1.2, .02, z+.32, .016)], "#33292a", .01))
    H = .52/4.3
    return ("Great horned owl standing: tall ear tufts, orange yellow eyes in a tan face, white throat, barred belly and mottled brown wings.",
            b.layers(H, 98, 400), b.tags(H, 98, 400, 186, 112, 170))


# ------------------------------------------------------------------ waders
def small_head(b, px, py, l, h, c, yaw, bill, iris="#e8b820", er=.055, az=68, el=14, paint=()):
    hd = [B("skull", (0, 0, 0), (h*.0084, h/100, l/100), c), B("fore", (0, -.04, l*.0024), (h*.0062, h*.0068, l*.0062), c, .1)]
    e = eyeset(hd, az, el, er, iris, sink=.4)
    b.feather.append(b.head(px, py, [*hd, *[f(hd) for f in paint]], yaw=yaw))
    b.horn.append(b.head(px, py, bill, yaw=yaw, n="bill")); b.eyes.append(b.head(px, py, e, yaw=yaw, n="eyes"))


@piece("stork")
def stork():
    # white stork 1.05 m: red bill and legs, black flight feathers
    wh, bk, red = "#f6f4ee", "#2b2a32", "#dd4a38"
    b = Bird(468)
    b.body = [b.E("body", wh, 290, 248, 235, 130, 24, w=122), b.E("chest", wh, 232, 228, 110, 100, 0, w=100, blend=.25),
              b.E("rear", wh, 355, 295, 110, 62, 30, blend=.2)]
    neck = b.neck([(238, 232, 44), (188, 180, 25), (182, 125, 21), (188, 82, 23)], wh, .16)
    b.body.append(neck); b.feather += b.body
    for i, (x, y) in enumerate(((160, 215), (173, 238), (190, 255))):
        b.feather.append(T(f"ruff{i}", [(*b.p(x+18, y-45), .17), (*b.p(x+4, y+2), .085), (*b.p(x+3, y+24), .03)], wh, .12))
    b.wing(wh, 312, 250, 215, 108, 27, 46, 40)
    b.paint("flight", b.wings, [b.side("fl", [(236, 262), (300, 268), (345, 240), (318, 190), (440, 250), (440, 380), (290, 340)])], bk, .024)
    b.paint("scal", b.wings, [b.E(f"s{i}", wh, 262+i*25, 262-i*5, 30, 24, 0, w=600) for i in range(4)], wh, .036)
    b.blade("prim", (345, 260), (418, 355), 46, 20, bk, 36, 10)
    b.blade("prim2", (340, 290), (400, 360), 30, 16, "#3a3944", 30, 9)
    b.blade("prim3", (330, 235), (395, 300), 36, 18, bk, 40, 18)
    b.mid("tail", (340, 300), (402, 355), 54, 24, wh)
    bill = [T("upper", [(0, .02, .24, .135), (0, -.33, .62, .085), (0, -.78, 1.08, .022)], red, .03),
            T("lower", [(0, -.08, .22, .09), (0, -.40, .60, .055), (0, -.77, 1.06, .02)], "#c63e30", .01)]
    mask = lambda hd: grp("lore", [grp("c", [B("l", (0, -.03, .34), (2, .13, .28), bk, rotate=[35, 0, 0])]), grp("s", inflate(hd, .014, bk), mode="intersect")])
    small_head(b, 180, 75, 76, 58, wh, 8, bill, iris="#241a14", er=.05, paint=[mask])
    wader(b, ((248, 305), (274, 310)), ((244, 378), (272, 382)), ((236, 445), (262, 462)), 30, 7.2, red, toe=56)
    H = 1.05/4.3
    return ("White stork standing on long red legs: long neck, long pointed red bill, white body with black flight feathers.",
            b.layers(H, 85, 420), b.tags(H, 85, 420, 180, 60, 50, ("farm", "village")))


@piece("heron")
def heron():
    # grey heron 95 cm: S neck, black crown stripe and plume, blue grey wings
    pale, grey, blue, dk, bill_c, leg, wh = "#e4e4e8", "#8f9db2", "#4a5874", "#262c44", "#e0a04c", "#c59c7c", "#f5f4f0"
    b = Bird(468)
    b.body = [b.E("body", pale, 295, 258, 220, 122, 33, w=104), b.E("chest", pale, 250, 240, 108, 92, 0, w=84, blend=.25),
              b.E("rear", grey, 350, 320, 108, 56, 38, blend=.2)]
    b.body.append(b.neck([(256, 248, 38), (204, 205, 24), (204, 160, 18), (232, 112, 18), (210, 76, 19)], pale, .12))
    b.feather += b.body
    for i, (x, y) in enumerate(((195, 222), (207, 245), (222, 262))):
        b.feather.append(T(f"ruff{i}", [(*b.p(x+16, y-36), .13), (*b.p(x+2, y+2), .07), (*b.p(x+6, y+26), .028)], wh, .1))
    b.paint("throat", [b.body[3]], [b.E(f"d{i}", dk, x, y, 30, 12, 70, w=9) for i, (x, y) in enumerate(((180, 138), (175, 158), (173, 178), (178, 198)))], dk, .03)
    b.wing(grey, 318, 268, 210, 98, 38, 39, 36)
    b.paint("flight", b.wings, [b.side("fl", [(255, 282), (300, 295), (420, 365), (395, 400), (300, 340)])], blue, .022)
    b.paint("shoulder", b.wings, [b.E("sh", dk, 252, 232, 26, 46, 20, w=600)], dk, .034)
    b.blade("prim", (345, 300), (415, 368), 40, 18, blue, 30, 9)
    b.blade("prim2", (340, 325), (398, 378), 28, 15, dk, 24, 8)
    b.blade("sec", (320, 250), (398, 340), 40, 20, grey, 34, 12)
    bill = [T("upper", [(0, .0, .22, .10), (0, -.05, .65, .058), (0, -.13, 1.16, .016)], bill_c, .03),
            T("lower", [(0, -.08, .20, .065), (0, -.12, .62, .035), (0, -.14, 1.06, .012)], "#c9883c", .01)]
    stripe = lambda hd: grp("stripe", [grp("c", [B("l", (0, .19, -.10), (2, .16, .82), dk, rotate=[8, 0, 0])]), grp("s", inflate(hd, .016, dk), mode="intersect")])
    small_head(b, 204, 75, 80, 50, wh, 6, bill, iris="#e8b820", er=.052, el=10, paint=[stripe])
    b.feather.append(T("plume", [(*b.p(224, 66), .06), (*b.p(248, 82), .038), (*b.p(266, 102), .018)], dk, .03))
    wader(b, ((268, 320), (296, 330)), ((266, 378), (303, 384)), ((250, 448), (293, 462)), 27, 6.8, leg, toe=62)
    H = .95/4.3
    return ("Grey heron standing: long S-shaped neck, yellow dagger bill, black stripe and plume on a white head, blue grey wings, long legs.",
            b.layers(H, 75, 418), b.tags(H, 75, 418, 204, 62, 44, ("garden",)))


@piece("egret")
def egret():
    # great egret 90 cm: slender, all white, yellow bill, black legs
    wh, wh2, yl, leg = "#f8f7f3", "#e9e8e4", "#f0b12a", "#3a3a3c"
    b = Bird(468)
    b.body = [b.E("body", wh, 322, 266, 200, 105, 34, w=88), b.E("chest", wh, 282, 250, 96, 80, 0, w=68, blend=.25),
              b.E("rear", wh, 362, 318, 100, 52, 36, blend=.2)]
    b.body.append(b.neck([(284, 252, 30), (223, 207, 17), (207, 163, 14), (231, 116, 14), (222, 82, 14), (195, 64, 18)], wh, .09))
    b.feather += b.body
    for i, (x, y) in enumerate(((232, 232), (247, 254))):
        b.feather.append(T(f"ruff{i}", [(*b.p(x+14, y-20), .11), (*b.p(x, y+4), .05), (*b.p(x+2, y+22), .022)], wh, .1))
    b.wing(wh2, 338, 272, 190, 86, 40, 32, 30)
    b.blade("prim", (350, 290), (400, 358), 42, 16, wh, 26, 8)
    b.blade("prim2", (330, 305), (384, 362), 30, 14, wh2, 20, 7)
    b.blade("sec", (345, 250), (392, 325), 34, 16, wh, 30, 12)
    bill = [T("upper", [(0, .0, .17, .085), (0, -.05, .60, .048), (0, -.14, 1.14, .014)], yl, .03),
            T("lower", [(0, -.07, .16, .055), (0, -.11, .55, .03), (0, -.15, 1.02, .011)], "#dc981c", .01)]
    lore = lambda hd: grp("lore", [grp("c", [B("l", (0, .02, .24), (2, .09, .26), "#b9bc4a")]), grp("s", inflate(hd, .010, "#b9bc4a"), mode="intersect")])
    small_head(b, 192, 63, 66, 40, wh, 6, bill, iris="#e8bc20", er=.045, az=66, el=12, paint=[lore])
    wader(b, ((298, 325), (318, 332)), ((292, 378), (308, 384)), ((268, 448), (300, 462)), 22, 5.8, leg, toe=58)
    H = .92/4.35
    return ("Great egret standing: slender all white bird with a long S-shaped neck, yellow dagger bill and long black legs.",
            b.layers(H, 75, 402), b.tags(H, 75, 402, 192, 52, 36, ("garden",)))


@piece("crane_bird")
def crane_bird():
    # grey crowned crane 1.05 m: black cap, white cheek, golden crown, white wing with gold
    grey, dk, wh, gold_, maroon, bk, red = "#9aa3b4", "#667086", "#f4f2ec", "#e2b45c", "#7c362c", "#25232a", "#c4332a"
    b = Bird(468)
    b.body = [b.E("body", dk, 285, 262, 225, 122, 24, w=108), b.E("chest", grey, 232, 242, 110, 100, 0, w=88, blend=.25),
              b.E("rear", dk, 345, 305, 110, 62, 32, blend=.2)]
    neck = b.neck([(236, 245, 36), (182, 195, 21), (168, 148, 17), (166, 108, 18)], grey, .15)
    b.body.append(neck); b.feather += b.body
    for i, (x, y) in enumerate(((180, 236), (196, 262))):
        b.feather.append(T(f"hackle{i}", [(*b.p(x+10, y-26), .085), (*b.p(x-3, y+4), .045), (*b.p(x+2, y+26), .02)], grey, .1))
    b.wing(dk, 305, 260, 215, 100, 24, 40, 38)
    b.paint("white", b.wings, [b.side("w", [(232, 208), (250, 204), (345, 245), (385, 330), (290, 300), (245, 250)])], wh, .024)
    b.paint("gold", b.wings, [b.side("g", [(335, 243), (368, 252), (400, 330), (345, 322)])], gold_, .036)
    b.blade("prim", (355, 285), (405, 345), 44, 20, maroon, 30, 10)
    b.blade("prim2", (330, 300), (385, 352), 32, 16, bk, 24, 8)
    b.blade("sec", (325, 275), (378, 320), 38, 18, gold_, 36, 16)
    bill = [T("upper", [(0, -.03, .20, .105), (0, -.11, .40, .062), (0, -.19, .60, .018)], "#3a3a44", .03),
            T("lower", [(0, -.11, .19, .07), (0, -.19, .50, .02)], "#4a4a54", .01)]
    cheek = lambda hd: grp("cheek", [grp("c", [B("l", (0, .02, -.02), (2, .36, .42), wh)]), grp("s", inflate(hd, .016, wh), mode="intersect")])
    small_head(b, 165, 102, 70, 56, bk, 14, bill, iris="#8fc0e0", er=.055, az=70, el=10, paint=[cheek])
    b.feather.append(B("cap", b.p(150, 88), (.34, .34, .40), bk, .02))
    b.feather.append(B("wattle", b.p(160, 130), (.13, .24, .15), red, .03))
    c0 = np.array(b.p(178, 82))
    for j, (xx, rad_, n, a0, a1) in enumerate(((0, .62, 11, -42, 112), (.20, .52, 7, -30, 100), (-.20, .52, 7, -30, 100))):
        for i in range(n):
            a = math.radians(a0+(a1-a0)*i/(n-1))     # from up, over to the back
            tip = c0+np.array((xx, rad_*math.cos(a), -rad_*math.sin(a)))
            b.feather.append(rod(f"crown{j}{i}", tuple(c0+np.array((xx*.2, 0, 0))), tuple(tip), .025, "#e8c06a" if (i+j) % 2 else "#d4a44c", round_=1))
    b.feather.append(B("crownbase", tuple(c0), (.34, .30, .30), "#c99a48", .03))
    wader(b, ((258, 318), (286, 322)), ((254, 376), (291, 380)), ((238, 446), (282, 462)), 26, 6.8, "#57545a", toe=55)
    H = 1.05/4.45
    return ("Grey crowned crane standing: golden crown, black cap, white cheek and red wattle, grey neck, slate body with white and gold wing patches and drooping tail plumes.",
            b.layers(H, 108, 415), b.tags(H, 108, 415, 165, 90, 50, ("garden",)))


@piece("ibis")
def ibis():
    # scarlet ibis 62 cm high: long down-curved bill, black wing tips
    red, red2, red3, leg = "#e0341f", "#c42a1c", "#f04a2c", "#e0705c"
    b = Bird(462)
    b.body = [b.E("body", red, 295, 250, 225, 128, 25, w=112), b.E("chest", red, 245, 232, 112, 100, 0, w=92, blend=.25),
              b.E("rear", red, 355, 292, 100, 58, 25, blend=.2)]
    b.body.append(b.neck([(248, 236, 40), (188, 188, 25), (202, 130, 24), (188, 90, 27)], red, .15))
    b.feather += b.body
    b.wing(red3, 318, 252, 205, 100, 26, 42, 36)
    b.paint("cov", b.wings, [b.E(f"c{i}", red2, 268+i*28, 250+i*10, 34, 22, -15, w=600) for i in range(5)], red2, .022)
    b.paint("sec", b.wings, [b.side("s", [(280, 280), (360, 275), (420, 300), (400, 330), (320, 310)])], red2, .034)
    b.blade("prim", (345, 265), (432, 303), 40, 18, red, 34, 10)
    b.blade("prim2", (345, 290), (420, 320), 26, 14, red2, 26, 9)
    b.blade("black", (395, 280), (442, 290), 16, 12, "#2a2428", 26, 8)
    bill = [T("upper", [(0, -.04, .28, .12), (0, -.24, .78, .058), (0, -.60, 1.12, .042), (0, -1.16, 1.30, .026)], "#a8786c", .03)]
    small_head(b, 188, 83, 78, 66, red, 6, bill, iris="#1c1210", er=.06, az=65, el=10)
    wader(b, ((268, 315), (310, 320)), ((270, 352), (314, 358)), ((250, 432), (303, 456)), 25, 7.6, leg, toe=62)
    H = .60/4.15
    return ("Scarlet ibis standing: bright red all over with black wing tips, long thin bill curved down, long pink legs.",
            b.layers(H, 62, 444), b.tags(H, 62, 444, 188, 68, 56, ("forest", "garden")))


@piece("spoonbill")
def spoonbill():
    # roseate spoonbill 80 cm: flat spoon bill, white neck, pink wings
    wh, pink, deep, leg, bill_c = "#f8f1ec", "#f3a6b8", "#d8456a", "#b8707c", "#bcb4b4"
    b = Bird(465)
    b.body = [b.E("body", wh, 298, 250, 238, 128, 24, w=114), b.E("chest", wh, 245, 228, 112, 100, 0, w=92, blend=.25),
              b.E("rear", pink, 362, 295, 105, 60, 30, blend=.2)]
    b.body.append(b.neck([(248, 232, 40), (188, 182, 23), (196, 122, 20), (184, 82, 24)], wh, .15))
    b.feather += b.body
    for i, (x, y) in enumerate(((182, 220), (200, 244))):
        b.feather.append(T(f"ruff{i}", [(*b.p(x+14, y-30), .13), (*b.p(x, y+2), .06), (*b.p(x+2, y+22), .022)], wh, .1))
    b.paint("blush", b.body, [b.E("bl", "#f7c4cc", 320, 290, 150, 60, 20, w=600)], "#f7c4cc", .012)
    b.wing(pink, 322, 252, 205, 105, 27, 42, 38)
    b.paint("band", b.wings, [b.E(f"c{i}", deep, x, y, 30, 24, 0, w=600) for i, (x, y) in enumerate(((258, 212), (281, 217), (304, 221), (327, 230), (345, 244)))]+[b.E("c5", deep, 295, 207, 110, 28, -14, w=600)], deep, .022)
    b.paint("shoulder", b.wings, [b.E("sh", wh, 272, 184, 140, 36, -8, w=600)], "#f8e4e4", .033)
    b.blade("prim", (345, 265), (428, 312), 46, 18, pink, 34, 10)
    b.blade("prim2", (340, 295), (412, 325), 30, 15, "#ea8ca2", 26, 9)
    b.blade("sec", (330, 240), (398, 270), 34, 16, "#f6bac6", 38, 20)
    tail = b.blade
    bill = [T("upper", [(0, -.03, .26, .125), (0, -.28, .60, .07), (0, -.66, .90, .055)], bill_c, .03),
            B("spoon", (0, -.84, 1.02), (.46, .15, .62), bill_c, .08, rotate=[44, 0, 0]),
            T("ridge", [(0, .03, .33, .045), (0, -.23, .63, .03), (0, -.62, .94, .025)], "#8a8084", .02)]
    face = lambda hd: grp("face", [grp("c", [B("l", (0, -.02, .26), (2, .46, .40), "#e0d4a0")]), grp("s", inflate(hd, .012, "#e0d4a0"), mode="intersect")])
    small_head(b, 184, 77, 74, 62, wh, 10, bill, iris="#b0301c", er=.058, az=62, el=14, paint=[face])
    wader(b, ((275, 315), (308, 320)), ((272, 365), (312, 370)), ((252, 432), (305, 458)), 26, 7.4, leg, toe=62)
    H = .80/4.2
    return ("Roseate spoonbill standing: long flat bill with a spoon shaped end, white neck, pink wings with a deep rose band, long legs.",
            b.layers(H, 62, 432), b.tags(H, 62, 432, 184, 62, 52, ("forest", "garden")))


# ------------------------------------------------------------------ flamingo flock
def flamingo(i, pose):
    pink, deep, pale, leg, bk = "#f58a82", "#e2504a", "#f8aaa0", "#e2868e", "#2a2428"
    b = Bird(465, 320)
    b.body = [b.E("body", pink, 318, 200, 195, 115, 16, w=100), b.E("chest", pink, 280, 205, 105, 96, 0, w=82, blend=.25),
              b.E("rear", pink, 375, 222, 95, 52, -12, blend=.2)]
    necks = {"S": ([(285, 212, 30), (228, 185, 16), (242, 128, 14), (268, 85, 14), (252, 48, 15), (232, 47, 18)], (232, 48), 40),
             "feed": ([(285, 212, 30), (225, 215, 17), (188, 262, 14), (180, 330, 13), (192, 382, 16)], (192, 385), 100),
             "tall": ([(285, 212, 30), (242, 170, 17), (232, 115, 14), (242, 62, 14), (232, 32, 15), (212, 32, 18)], (212, 33), 16),
             "curl": ([(285, 212, 30), (228, 190, 16), (232, 135, 14), (282, 118, 14), (268, 90, 15), (236, 95, 18)], (236, 96), 42)}
    pts, (hx, hy), pitch = necks[pose]
    b.body.append(b.neck(pts, pink, .08)); b.feather += b.body
    b.wing(pale, 340, 196, 190, 88, 12, 36, 34)
    b.paint("cov", b.wings, [b.E(f"c{k}", deep, 318+k*22, 188+k*9, 62, 9, -24, w=600) for k in range(2)], deep, .012)
    b.blade("prim", (370, 205), (428, 262), 34, 16, deep, 24, 8)
    b.blade("prim2", (350, 215), (408, 250), 34, 18, pink, 30, 12)
    hd = [B("skull", (0, 0, 0), (.36, .40, .50), pink), B("fore", (0, -.02, .12), (.28, .30, .34), pink, .08)]
    bill = [T("base", [(0, -.01, .22, .125), (0, -.07, .42, .10), (0, -.21, .52, .085)], "#f2dcd4", .03),
            T("tip", [(0, -.21, .52, .084), (0, -.36, .53, .058), (0, -.48, .46, .018)], bk, .02)]
    e = eyeset(hd, 68, 14, .042, "#f0c838", sink=.4)
    b.feather.append(b.head(hx, hy, hd, pitch=pitch-20)); b.horn.append(b.head(hx, hy, bill, pitch=pitch-20, n="bill")); b.eyes.append(b.head(hx, hy, e, pitch=pitch-20, n="eyes"))
    if pose in ("S", "curl"):
        r = 6.4; X = .24
        wader(b, ((310, 250),), ((322, 338),), ((292, 458),), 22, r, leg, toe=56)
        H_, K, E_ = b.p(345, 245, -.18), b.p(412, 278, -.22), b.p(358, 350, -.20)
        b.horn += [rod("up", H_, K, r*.0105, leg, round_=1), rod("fold", K, E_, r*.009, leg, round_=1), B("knee", K, (.17, .23, .19), leg),
                   *[T(f"hang{k}", [(*E_, .06), (-.20+dx, E_[1]-.26, E_[2]+.04, .045), (-.20+dx*1.4, E_[1]-.45, E_[2]-.02, .026)], leg, .02) for k, dx in enumerate((-.08, 0, .08))]]
    else:
        wader(b, ((298, 248), (338, 248)), ((302, 340), (356, 340)), ((278, 458), (340, 458)), 24, 6.4, leg, toe=56)
    return b


@piece("flamingo_flock")
def flamingo_flock():
    # four flamingos about 1.25 m high on a low patch of sand
    H = .285
    spots_ = (("S", (-.25, .75), -40, 1.0), ("feed", (-1.7, 1.15), -65, .95), ("tall", (.35, -.75), -30, 1.04), ("curl", (1.65, -.85), 130, .9))
    feather, horn_, eyes_ = [], [], []
    for i, (pose, (x, z), turn, k) in enumerate(spots_):
        b = flamingo(i, pose)
        for src, dst, n in ((b.feather, feather, "f"), (b.horn, horn_, "h"), (b.eyes, eyes_, "e")):
            dst.append(grp(f"{n}{i}", src, at=P(x, .10, z), rotate=[0, turn, 0], size=k))
    sand = [grp("ground", [ball("g0", [0, -.02, .05], [4.6, .34, 3.2], "#c9ad82"), ball("g1", [-1.7, -.02, 1.1], [2.4, .30, 2.2], "#c9ad82", blend=.2), ball("g2", [1.7, -.02, -.6], [2.4, .30, 2.2], "#c9ad82", blend=.2),
                           box("cut", [0, -1, 0], [12, 2, 12], "#c9ad82", mode="sub")])]
    out = [layer(n, m, [grp(n, sh if n in ("Eyes", "Sand") else lite(sh, .85), size=H)], rough=r, hollow=h) for n, m, sh, r, h in (("Feather", "feather", feather, .75, True), ("Horn", "horn", horn_, .45, False), ("Eyes", "obsidian", eyes_, .1, False), ("Sand", "sand", sand, .9, False))]
    return ("Flock of four flamingos in different poses on low sand: two on one leg, one feeding with its head down, one standing tall.", out, {"setting": ["garden"]})


# ------------------------------------------------------------------ parrots
def parrot_bill(z, s, up, low, edge=None, deep=1.0):
    "deep, strongly curved upper mandible over a short lower one; z: depth of the face, s: size"
    return [T("upper", [(0, .06*s, z-.10*s, .25*s*deep), (0, .03*s, z+.20*s, .20*s*deep), (0, -.20*s, z+.33*s, .13*s), (0, -.46*s, z+.20*s, .030*s)], up, .03),
            T("lower", [(0, -.24*s, z-.08*s, .17*s), (0, -.34*s, z+.08*s, .11*s), (0, -.33*s, z+.17*s, .055*s)], low, .02),
            B("nostril", (.10*s, .19*s, z+.06*s), .07*s, edge or low, mirror="x")]


def parrot(b, c, head_c, body, chest, neck, head, wing):
    bx_, by, bl, bt, ba = body
    b.body = [b.E("body", c, bx_, by, bl, bt, ba, w=bt*.85), b.E("chest", c, chest[0], chest[1], chest[2], chest[2], 0, w=chest[2]*.92, blend=.3),
              b.neck(neck, c, .3), b.E("rear", c, bx_+bl*.30, by+bl*.30, bl*.46, bt*.52, ba*.8, blend=.2)]
    b.feather += b.body
    hx, hy, hl, hh = head
    return [B("skull", (0, 0, 0), (hh*.0086, hh/100, hl/100), head_c), B("cheek", (0, -hh*.0012, hl*.0016), (hh*.0078, hh*.0074, hl*.0072), head_c, .15)]


def parrot_feet(b, feet, x, r, L, c, claw, thigh=None):
    for sg, (px, hx, hy) in zip((1, -1), feet):
        b.horn.append(rod(f"tarsus{sg}", b.p(hx, hy, sg*x/100), (sg*x/100, r/100, (b.off-px)/100), r*1.25/100, c, round_=1))
        toes(b, sg*x, px, None, L, r, c, claw, ZYGO, n=f"t{sg}")
        if thigh: b.feather.append(T(f"thigh{sg}", [(*b.p(hx+14, hy-55, sg*x*.008), r*3.0/100), (*b.p(hx, hy-2, sg*x*.01), r*1.6/100)], thigh, .12))


def face_patch(hd, n, spots, c, rise):
    "spots: (z, y, length, height) on both sides of the head"
    return grp(n, [grp("c", [B(f"{n}{i}", (0, y, z), (2.4, h, l), c) for i, (z, y, l, h) in enumerate(spots)]), grp("s", inflate(hd, rise, c), mode="intersect")])


def put_head(b, head, hd, bill, e, yaw, extra=()):
    hx, hy = head[:2]
    b.feather.append(b.head(hx, hy, [*hd, *extra], yaw=yaw)); b.horn.append(b.head(hx, hy, bill, yaw=yaw, n="bill")); b.eyes.append(b.head(hx, hy, e, yaw=yaw, n="eyes"))


@piece("macaw")
def macaw():
    # scarlet macaw standing, 55 cm from crown to tail tip
    red, red2, yl, blue, blue2, wh = "#dc2a1e", "#f0462c", "#f6c51e", "#1f74c8", "#1b4f9c", "#f3ece0"
    b = Bird(455)
    head = (140, 108, 130, 112)
    hd = parrot(b, red, red, (205, 278, 250, 145, 58), (170, 240, 130), [(185, 215, 60), (150, 135, 48)], head, None)
    b.wing(red2, 280, 292, 235, 110, 47, 50, 40)
    b.paint("yellow", b.wings, [b.side("y", [(180, 240), (270, 262), (350, 300), (380, 360), (240, 300)])]+[b.E(f"ys{i}", yl, 215+i*30, 258+i*14, 24, 36, 35, w=600) for i in range(5)], yl, .022)
    b.paint("blue", b.wings, [b.side("bl", [(175, 262), (245, 300), (370, 335), (420, 430), (240, 370)])]+[b.E(f"bs{i}", blue, 205+i*31, 280+i*16, 24, 36, 35, w=600) for i in range(5)], blue, .034)
    b.blade("prim", (310, 330), (412, 418), 46, 20, blue2, 46, 14)
    b.blade("prim2", (330, 320), (392, 376), 30, 18, blue, 50, 26)
    b.mid("tail", (285, 340), (440, 450), 52, 24, red)
    b.mid("tail2", (280, 355), (415, 453), 36, 22, blue2)
    b.blade("tail3", (300, 335), (448, 398), 20, 16, red, 14, 16)
    face = [face_patch(hd, "face", [(.38, .08, .70, .66), (.30, -.20, .56, .52)], wh, .024),
            face_patch(hd, "orange", [(-.02, -.30, .44, .50)], "#f6861e", .010)]
    e = [B("ring", (.45, .15, .30), .17, "#d8c088", mirror="x"), B("eye", (.485, .15, .31), .13, "#20160f", mirror="x"), B("glint", (.548, .18, .33), .04, "#f8f8f4", mirror="x")]
    e = eyeset(hd, 58, 14, .068, "#1c140e", pupil=None, ring_="#e8c860", sink=.35, ringw=1.45)
    bill = parrot_bill(.58, 1.18, "#f0e2c8", "#2a2628", "#4a4244", deep=1.05)
    put_head(b, head, hd, bill, e, 16, face)
    parrot_feet(b, ((150, 178, 385), (235, 258, 395)), 40, 11, 52, "#77706e", "#322c2c", thigh=red)
    H = .55/4.3
    return ("Scarlet macaw standing: red head and body, white bare face, big pale hooked beak, yellow and blue wings and a long red and blue tail.",
            b.layers(H, 55, 452), b.tags(H, 55, 452, 140, 86, 100, ("forest", "home")))


@piece("cockatiel")
def cockatiel():
    # cockatiel 26 cm with crest and long tail
    grey, dk, yl, og, wh, leg = "#aaa7a6", "#77757a", "#f8e66a", "#f4802c", "#f7f5f0", "#d8a4a0"
    b = Bird(448)
    head = (142, 178, 112, 100)
    hd = parrot(b, grey, "#f4e47c", (215, 298, 232, 122, 40), (175, 270, 118), [(190, 255, 52), (148, 190, 44)], head, None)
    b.wing(dk, 270, 300, 200, 88, 35, 42, 32)
    b.paint("white", b.wings, [b.side("w", [(188, 262), (212, 270), (255, 312), (322, 345), (300, 368), (232, 352), (196, 308)])]+[b.E(f"ws{i}", wh, x, y, 36, 15, 15, w=600) for i, (x, y) in enumerate(((222, 290), (240, 307), (262, 320)))], wh, .022)
    b.blade("prim", (290, 320), (390, 372), 32, 14, "#66646a", 32, 7)
    b.blade("prim2", (290, 340), (372, 378), 24, 13, dk, 26, 7)
    b.mid("tail", (285, 355), (466, 412), 30, 16, "#d8d490", long=1.04)
    b.mid("tail2", (290, 366), (415, 402), 46, 18, "#8c8a8e")
    face = [face_patch(hd, "cheek", [(.04, -.04, .40, .40)], og, .016), face_patch(hd, "backh", [(-.60, -.20, .50, .90)], "#c6c2bc", .008)]
    e = eyeset(hd, 62, 14, .062, "#150f0c", pupil=None, sink=.4)
    bill = parrot_bill(.50, .62, "#cbbfb4", "#a89c94", "#8a7c74")
    crest = []
    for i, (p0, p1, p2, r) in enumerate((((128, 142), (120, 92), (134, 36), 12), ((142, 140), (146, 96), (166, 56), 11), ((152, 144), (166, 112), (188, 90), 10), ((118, 145), (105, 105), (108, 66), 9))):
        crest.append(T(f"crest{i}", [(*b.p(*p0, (i % 2)*.05), r/100), (*b.p(*p1, (i % 2)*.05), r*.7/100), (*b.p(*p2, (i % 2)*.05), .022)], yl, .04))
    put_head(b, head, hd, bill, e, 14, face)
    b.feather += crest
    parrot_feet(b, ((140, 165, 390), (205, 232, 400)), 27, 7.5, 40, leg, "#8a6a68", thigh=grey)
    H = .25/4.2
    return ("Cockatiel standing: grey body with a white wing patch, yellow head with a tall crest and round orange cheeks, long pointed tail.",
            b.layers(H, 92, 468), b.tags(H, 92, 468, 142, 158, 88, ("home",)))


@piece("lovebird")
def lovebird():
    # peach-faced lovebird 15 cm: stubby, big head, short tail
    green, dk, peach, rose, teal, leg = "#79bc38", "#4f9430", "#f59a74", "#ec6248", "#24aab0", "#b7a49c"
    b = Bird(448)
    head = (164, 150, 150, 138)
    hd = parrot(b, green, green, (222, 285, 235, 150, 50), (190, 250, 140), [(200, 235, 66), (168, 170, 62)], head, None)
    b.paint("belly", b.body, [b.E("be", "#94cc3c", 200, 330, 180, 100, 40, w=600)], "#98cc40", .008)
    b.wing("#5aa434", 292, 298, 215, 104, 42, 52, 36)
    b.paint("cov", b.wings, [b.E(f"c{i}", dk, 262+i*26, 278+i*19, 40, 16, -35, w=600) for i in range(4)], dk, .022)
    b.paint("sec", b.wings, [b.side("s", [(262, 312), (330, 315), (400, 385), (340, 380)])], "#47802e", .034)
    b.blade("prim", (320, 335), (420, 386), 34, 16, "#3c6a30", 40, 10)
    b.mid("tail", (310, 345), (440, 428), 46, 20, teal)
    b.mid("tail2", (300, 360), (405, 420), 56, 22, "#57a838")
    face = [face_patch(hd, "peach", [(.30, -.34, 1.00, .96), (.55, .05, .60, .80), (.20, -.62, .80, .60)], peach, .016), face_patch(hd, "rose", [(.62, .36, .66, .52)], rose, .028)]
    e = eyeset(hd, 55, 14, .085, "#140e0c", pupil=None, ring_="#f4efe6", sink=.4, ringw=1.4)
    bill = parrot_bill(.68, .86, "#efc88c", "#cfa46c", "#a98456")
    put_head(b, head, hd, bill, e, 16, face)
    parrot_feet(b, ((152, 182, 388), (225, 250, 398)), 36, 10, 46, leg, "#6a5650", thigh=green)
    H = .14/3.8
    return ("Peach-faced lovebird: stubby green parrot with a rosy face, white ringed dark eyes, pale horn beak and a short teal tail.",
            b.layers(H, 87, 445), b.tags(H, 87, 445, 164, 122, 120, ("home",)))


@piece("african_grey_parrot")
def african_grey():
    # african grey parrot 28 cm: grey, white face, black beak, short red tail
    grey, pale, mid_, dk, red, leg = "#9da0a6", "#c9cbcf", "#8e9198", "#565860", "#d8262a", "#8d8988"
    b = Bird(450)
    head = (148, 135, 140, 128)
    hd = parrot(b, grey, "#adb0b6", (222, 290, 250, 150, 52), (188, 248, 140), [(200, 230, 68), (155, 155, 58)], head, None)
    b.paint("belly", b.body, [b.E("be", pale, 215, 360, 180, 110, 35, w=600)], pale, .012)
    for j, (y, x0, col) in enumerate(((190, 118, "#8a8d94"), (232, 126, "#a6a9af"), (274, 140, "#8a8d94"))):
        b.paint(f"scal{j}", b.body, [b.E(f"s{j}{i}", col, x0+i*27+(j % 2)*12, y+i*5, 32, 30, 0, w=600) for i in range(5)], col, .010+j*.004)
    b.wing(mid_, 295, 300, 225, 112, 45, 52, 38)
    b.paint("cov", b.wings, [b.E("co", grey, 265, 255, 140, 75, 35, w=600)]+[b.E(f"c{i}", grey, 250+i*28, 275+i*19, 30, 32, 0, w=600) for i in range(4)], grey, .022)
    b.paint("sec", b.wings, [b.side("s", [(285, 325), (360, 325), (430, 390), (370, 385)])], "#6c6f78", .034)
    b.blade("prim", (320, 332), (425, 385), 38, 18, dk, 42, 10)
    b.mid("tail", (320, 355), (440, 420), 66, 24, red)
    b.mid("tail2", (300, 375), (400, 418), 70, 26, "#b81e24")
    face = [face_patch(hd, "face", [(.42, .08, .66, .50), (.56, -.08, .46, .48)], "#f1efec", .018)]
    e = eyeset(hd, 56, 12, .07, "#e8dc9c", pupil="#181210", sink=.35)
    bill = parrot_bill(.62, 1.02, "#3a383e", "#2a282e", "#8a878c")
    put_head(b, head, hd, bill, e, 16, face)
    parrot_feet(b, ((158, 185, 388), (238, 262, 400)), 40, 11, 50, leg, "#34302f", thigh=pale)
    H = .28/4.0
    return ("African grey parrot standing: grey body with scalloped breast, white face, pale eyes, black hooked beak and a short red tail.",
            b.layers(H, 58, 450), b.tags(H, 58, 450, 148, 110, 115, ("home", "forest")))


run(__file__)
