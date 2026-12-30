"""Sheet 16, rows 7 and 8: sixteen birds. python tools/designs/gr_16d.py [id ...]
Every bird is measured off its picture: pixels of the picture shown 966 wide, head to the left; z = (500-px)/100 (front +z), y = (ground-py)/100.
Family of puffin, quail, toucan and woodpecker in ev2_b35.py, whose helpers are used."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
import grow_kit as G
from ev2_b35 import B, T, F, patches, Hide, mark, side, meat, solid, bounds, grp, R, A

class Bird:
    def __init__(s, gy): s.gy = gy; s.core = []; s.coat = []; s.over = []; s.marks = []; s.horn = []; s.eyes = []
    def p(s, px, py, x=0): return (x, (s.gy-py)/100, (500-px)/100)
    def ell(s, n, c, at, length, thick, ang, wide=.82, blend=0, x=0, w=None):
        "ellipsoid seen from the side: centre in pixels, length along its axis, thickness, angle of the axis (front end up)"
        return B(n, s.p(*at, x=x), (w if w is not None else thick*wide/100, thick/100, length/100), c, blend, rotate=[-ang, 0, 0])
    def base(s, c, head, body, chest, neck, rear):
        "head (px, py, len, height), body (px, py, len, thick, angle), chest (px, py, d), neck (px, py, d), rear (px, py, len, thick, angle)"
        s.c = c; hx, hy, hl, hh = head; bx, by, bl, bt, ba = body; rx, ry, rl, rt, ra = rear
        s.body = [s.ell("body", c, (bx, by), bl, bt, ba), s.ell("chest", c, chest[:2], chest[2], chest[2], 0, .86, .45),
                  s.ell("neck", c, neck[:2], neck[2], neck[2], 0, .84, .40), s.ell("rear", c, (rx, ry), rl, rt, ra, .75, .40)]
        s.head = [s.ell("head", c, (hx, hy), hl, hh, 0, .93, .30)]
        s.core = s.body+s.head; s.hd = head
    def patch(s, n, c, spots, rise=.012, head=False, body=True):
        "spots: (px, py, len, height, angle[, width[, x]]) in pixels: the skin inside them takes colour c"
        sh = []
        for i, q in enumerate(spots):
            px, py, l, h, a = q[:5]; w = (q[5]/100) if len(q) > 5 else 6; x = q[6]/100 if len(q) > 6 else 0
            sh.append(s.ell(f"{n}{i}", c, (px, py), l, h, a, x=x, w=w, **({"mirror": "x"} if x else {})) if x else s.ell(f"{n}{i}", c, (px, py), l, h, a, w=w))
        coat = (s.body if body else [])+(s.head if head else [])
        s.over.append(patches(n, coat, sh, c, rise, blend=0))
    def surf(s, px, py, least=.10):
        P, N = Hide(s.core).hits([side(1)((500-px)/100, (s.gy-py)/100)])
        return max(least, float(P[0][0]))
    def wing(s, n, a, b, w, c, th=.20, x=None, out=.015, long=1.10, lift=.2):
        "flat wing step from pixel a to pixel b, w pixels wide, lying on the flank"
        xa = x[0] if x else s.surf(*a); xb = x[1] if x else s.surf(*b)
        lift_ = max(0, s.surf((a[0]+b[0])/2, (a[1]+b[1])/2)-.05-(xa+xb)/2)      # the flank bulges between the ends
        xa += lift_*.55; xb += lift_
        for sg, m in ((1, "r"), (-1, "l")):
            pa = s.p(*a, x=sg*(xa+out)); pb = s.p(*b, x=sg*(xb+out*.6))
            s.coat.append(F(f"{m}_{n}", pa, pb, w/100, th*1.12, c, nrm=(sg, lift, 0), long=long))
    def tail(s, n, a, b, w, c, th=.16, xa=0, xb=0, long=1.08):
        "tail feather from pixel a to pixel b; xa, xb: how far off the middle (then it is one of a pair)"
        d = A(s.p(*b))-A(s.p(*a)); up = (0, abs(d[2]), -abs(d[1]) if d[1] < 0 else abs(d[1]))
        up = (0, -d[2], d[1]) if -d[2] > 0 else (0, d[2], -d[1])
        L = math.dist(a, b); a = (a[0]-(b[0]-a[0])*55/L, a[1]-(b[1]-a[1])*55/L)
        for sg in ((1, -1) if (xa or xb) else (1,)):
            s.coat.append(F(f"{n}{sg}", s.p(*a, x=sg*xa/100), s.p(*b, x=sg*xb/100), w/100, th*1.3, c, nrm=up, long=long))
    def mk(s, n, c, pts, w, rise=.014, both=True):
        "stripe or spot lying on whatever is outermost: points in pixels, half width in pixels (one or per point)"
        H = Hide(s.core+s.coat+s.over)
        w = [max(q, 6) for q in (w if isinstance(w, list) else [w]*len(pts))]
        if len(pts) == 3:       # two more points, so that it follows the skin
            mid = lambda a, b: tuple((p+q)/2 for p, q in zip(a, b))
            pts = [pts[0], mid(pts[0], pts[1]), pts[1], mid(pts[1], pts[2]), pts[2]]
            w = [w[0], (w[0]+w[1])/2, w[1], (w[1]+w[2])/2, w[2]]
        rise = min(rise, max((max(w)/100)**2/.44, .008))      # a fat tube sunk deep does not lose touch with the skin
        for sg in ((1, -1) if both else (1,)):
            s.marks.append(mark(f"mk_{n}{sg}", H, side(sg), [((500-px)/100, (s.gy-py)/100) for px, py in pts], [q/100 for q in w], c, rise))
    def dots(s, n, c, pts, r, ry=None, sink=.5):
        "small oval spots lying on the skin, pts in pixels"
        H = Hide(s.core+s.coat+s.over)
        P, N = H.hits([side(1)((500-px)/100, (s.gy-py)/100) for px, py in pts])
        for i, (p, q) in enumerate(zip(P, N)):
            r_ = r/100; h = (ry or r)/100
            s.marks.append(B(f"mk_{n}{i}", p-q*r_*sink, (2*r_*1.1, 2*h, 2*r_*1.1) if ry else 2*r_*1.1, c, mirror="x"))
    def eye(s, at, r, ring=None, iris="#171010", pupil=None, ringw=1.32):
        H = Hide(s.head+[o for o in s.over])
        for sg in (1, -1):
            P, N = H.hits([side(sg)((500-at[0])/100, (s.gy-at[1])/100)]); p, n = P[0], N[0]; rr = r/100
            n = A(n)+A((0, 0, .25)); n = n/np.linalg.norm(n); q = p-n*rr*.55
            if ring: s.eyes.append(B(f"ring{sg}", q-n*rr*.42, 2*rr*ringw, ring))
            s.eyes.append(B(f"eye{sg}", q+n*rr*.05, 2*rr, iris))
            if pupil: s.eyes.append(B(f"pupil{sg}", q+n*rr*.62, rr*1.05, pupil))
            s.eyes.append(B(f"glint{sg}", q+n*rr*1.02+A((0, rr*.36, rr*.1)), rr*.46, "#f6f6f0"))
    def beak(s, n, pts, c, blend=0, x=0):
        "tapered tube through (px, py, radius in pixels)"
        s.horn.append(T(n, [(*s.p(px, py, x=x), r*1.12/100) for px, py, r in pts], c, blend))
    def legs(s, c, hip, feet, r=9, thigh=None, toe=62, x=None, claw="#3a3234", thighc=None, tr=34):
        "hip (px, py); feet: two (px, py of the toes' underside); r: leg radius in pixels; x: half stance in pixels"
        x = (x or s.surf(*hip)*100*.52)/100; (fx0, fy0), (fx1, fy1) = feet
        mid = (fx0+fx1)/2; k = r/100
        for sg, dz in ((1, (mid-max(fx0, fx1))/100*.45), (-1, (mid-min(fx0, fx1))/100*.45)):
            fz = (500-mid)/100+dz; X = sg*x; h = s.p(*hip, x=sg*x*.9)
            knee = (X, h[1]*.62+.05, fz+(h[2]-fz)*.55-.04)
            ank = (X, k*1.75, fz)
            s.horn.append(T(f"leg{sg}", [(*h, k*1.15), (*knee, k), (*ank, k*1.05)], c, .03))
            L = toe/100
            for j, (dx, dzz) in enumerate(((-.62, .78), (.03, 1.0), (.68, .72), (-.06, -.80))):
                tip = (X+dx*L, k*.55, fz+dzz*L)
                s.horn.append(T(f"toe{sg}{j}", [(*ank, k*.95), (X+dx*L*.62, k*1.15, fz+dzz*L*.62, k*.85), (*tip, k*.55)], c, .02))
            if thighc:
                s.coat.append(T(f"thigh{sg}", [(sg*x*.9, h[1]+.45, h[2], tr/100), (h[0], h[1]-.02, h[2], tr/100*.5)], thighc, .15))
    def done(s, length, about, aka, is_=None, head_at=None):
        coat = [*s.core, *s.over, *s.coat, *s.marks]
        layers = [("Meat", "poultry", meat(s.core, .12), .6, False), ("Feather", "feather", coat, .72, True), ("Horn", "horn", s.horn, .4, False), ("Eyes", "obsidian", s.eyes, .1, False)]
        rough = [x for l in layers for x in l[2] if not x["name"].startswith(("mk_", "Meat"))]
        lo, hi = bounds(solid(rough)); k = length/(hi[2]-lo[2])
        off = A((-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2))
        out = [G.layer(n, m, [grp(n, [grp("m", sh, at=R(off))], size=round(float(k), 6))], rough=ro, hollow=h) for n, m, sh, ro, h in layers]
        hx, hy, hl, hh = s.hd
        at = A(s.p(hx, hy-10))+off
        tags = {"aka": aka, "setting": ["forest"], "sockets": {"head": {"takes": "head", "at": R(at*k), "size": round(float(hh*.9/100*k), 4)}}}
        if is_: tags["is"] = is_
        return about, out, tags


# ------------------------------------------------------------------ swallow: barn swallow, 18 cm with the forked tail
@G.piece("swallow")
def swallow():
    blue, blue2, dk, cr, rust, leg = "#3c5ca4", "#334a80", "#3a3444", "#efd8b2", "#b4561f", "#5c4c4e"
    b = Bird(820)
    b.base(blue, (322, 272, 220, 188), (400, 535, 470, 262, 36), (322, 495, 255), (322, 390, 195), (555, 645, 300, 140, 30))
    b.patch("belly", cr, [(345, 615, 470, 255, 34), (590, 668, 250, 110, 28)], .014)
    b.patch("throat", rust, [(275, 345, 190, 120, 15)], .024, head=True)
    b.patch("band", blue2, [(290, 428, 300, 62, -8)], .034)
    b.patch("front", rust, [(228, 232, 110, 66, 0)], .030, head=True, body=False)
    b.mk("mask", "#1c1c2c", [(235, 270), (270, 262), (325, 258)], [9, 15, 9], .035)
    b.wing("cov", (385, 405), (600, 590), 165, blue, th=.24)
    b.wing("sec", (470, 505), (745, 680), 100, blue2, th=.19)
    b.wing("pri", (560, 590), (860, 748), 62, dk, th=.17, x=(.95, .22), out=-.07)
    b.tail("fork", (640, 660), (885, 828), 46, dk, xa=12, xb=50, long=1.12)
    b.tail("mid", (610, 655), (765, 752), 105, blue2, th=.18)
    b.tail("under", (600, 690), (730, 765), 70, "#e8ddc8", th=.16)
    b.mk("step", "#1e2440", [(430, 470), (540, 540), (660, 640)], [1, 9, 1], .02)
    b.mk("step2", "#4a68a8", [(410, 420), (500, 455), (580, 535)], [2, 9, 2], .018)
    b.beak("upper", [(243, 268, 19), (205, 273, 11), (168, 282, 3)], "#33323a")
    b.beak("lower", [(245, 286, 11), (212, 288, 6), (188, 289, 3)], "#44414a")
    b.eye((308, 259), 21)
    b.legs(leg, (440, 660), [(335, 790), (450, 820)], r=8, toe=66)
    return b.done(.18, "Barn swallow standing: deep blue back, rufous face and throat, blue breast band, cream belly, long pointed wings and a forked tail.", ["barn swallow", "bird"], "swallow", )


# ------------------------------------------------------------------ finch: zebra finch, 11 cm
@G.piece("finch")
def finch():
    grey, taupe, br, wh, bk, og, chest = "#a9abb0", "#9b8d7c", "#7c6c5c", "#f4f1ea", "#242022", "#f0672a", "#9c4a20"
    b = Bird(835)
    b.base(grey, (332, 272, 240, 212), (430, 535, 500, 285, 30), (330, 505, 280), (335, 390, 220), (640, 632, 270, 135, 20))
    b.patch("belly", wh, [(375, 618, 500, 220, 22), (620, 650, 230, 100, 14)], .014)
    b.patch("flank", chest, [(505, 580, 300, 92, 20)], .026)
    b.patch("zebra", "#dcdee0", [(268, 450, 260, 120, -6)], .020)
    b.patch("band", bk, [(262, 498, 270, 52, -6)], .034)
    b.patch("tear_k", bk, [(236, 305, 80, 150, 0)], .016, head=True, body=False)
    b.patch("tear_w", wh, [(240, 300, 46, 150, 0)], .024, head=True, body=False)
    b.patch("tear_k2", bk, [(274, 320, 16, 110, 0)], .032, head=True, body=False)
    b.patch("cheek", "#e8922c", [(328, 310, 108, 105, 0)], .040, head=True, body=False)
    b.wing("cov", (420, 418), (615, 560), 170, taupe, th=.24)
    b.wing("sec", (500, 505), (720, 612), 92, br, th=.19)
    b.wing("pri", (580, 555), (770, 622), 56, "#5c5048", th=.16, x=(1.0, .3), out=-.07)
    b.tail("tail", (650, 628), (855, 690), 100, bk, th=.18)
    for i, (px, py) in enumerate(((700, 640), (745, 655), (790, 668), (832, 682))): b.dots(f"tdot{i}", wh, [(px, py)], 13)
    b.dots("fdot", "#f6ecdc", [(385, 545), (425, 560), (465, 572), (505, 586), (545, 598), (585, 606), (420, 530), (460, 545), (500, 558), (540, 568)], 9, sink=.55)
    b.mk("z1", "#4a4a50", [(205, 432), (260, 448), (330, 432)], [3, 4.5, 3])
    b.mk("z2", "#4a4a50", [(196, 404), (250, 416), (310, 405)], [3, 4.5, 3])
    b.mk("step", "#6c5e50", [(455, 470), (540, 510), (650, 575)], [1, 8, 1], .02)
    b.mk("step2", "#c4b8a6", [(440, 430), (530, 455), (600, 520)], [1, 7, 1], .018)
    b.beak("upper", [(240, 250, 33), (196, 270, 22), (153, 289, 4)], og)
    b.beak("lower", [(238, 290, 22), (200, 298, 14), (168, 296, 4)], "#e2521e")
    b.eye((307, 250), 20, ring="#8a2a1c")
    b.legs(og, (455, 672), [(325, 808), (455, 835)], r=11, toe=70)
    return b.done(.11, "Zebra finch standing: grey head, thick orange seed-cracker beak, orange cheek, black breast band, dotted chestnut flank and barred black tail.", ["zebra finch", "bird"], "finch")


# ------------------------------------------------------------------ cardinal: 21 cm, tall crest
@G.piece("cardinal")
def cardinal():
    red, red2, wr, bk, beak, leg = "#ee3426", "#c42a24", "#b84844", "#1d1516", "#f56a4a", "#8a6466"
    b = Bird(848)
    b.base(red, (316, 320, 208, 205), (400, 552, 500, 300, 42), (322, 522, 270), (318, 425, 215), (580, 640, 260, 140, 27))
    b.core += []
    for n, pts in (("crest", [(318, 262, 76), (345, 180, 40), (368, 92, 4)]), ("crest2", [(350, 275, 62), (385, 215, 30), (400, 150, 4)])):
        sh = T(n, [(*b.p(px, py), r/100) for px, py, r in pts], red, .12); b.coat.append(sh)
    b.patch("mask", bk, [(232, 325, 92, 92, -20), (250, 385, 78, 100, 0)], .016, head=True)
    b.wing("cov", (412, 420), (610, 575), 178, wr, th=.25)
    b.wing("sec", (490, 500), (725, 610), 98, red2, th=.20)
    b.wing("pri", (580, 565), (770, 660), 56, "#8c1c1c", th=.17, x=(1.0, .32))
    b.tail("tail", (630, 640), (925, 755), 85, red2, th=.18)
    b.tail("tail_s", (625, 660), (850, 750), 60, red, th=.16, xa=14, xb=22)
    b.mk("step", "#7c1e1e", [(470, 490), (540, 540), (660, 588)], [1, 8, 1], .02)
    b.mk("step2", "#cc6660", [(445, 450), (530, 475), (600, 545)], [1, 7, 1], .018)
    b.beak("upper", [(248, 303, 38), (198, 325, 25), (155, 342, 4)], beak)
    b.beak("lower", [(250, 352, 25), (205, 352, 17), (175, 347, 4)], "#e4503a")
    b.eye((297, 290), 22)
    b.legs(leg, (480, 690), [(335, 815), (470, 848)], r=10, toe=70)
    return b.done(.21, "Northern cardinal standing: bright red with a tall pointed crest, black mask round a thick orange-red beak, darker red wings and a long tail.", ["red cardinal", "red bird", "cardinal bird"], "cardinal")


# ------------------------------------------------------------------ bluebird: 17 cm
@G.piece("bluebird")
def bluebird():
    blue, blue2, dk, rf, wh, leg = "#4a7ccc", "#2e62b4", "#2c3c60", "#cc7c42", "#f0ebe2", "#4e4a4e"
    b = Bird(830)
    b.base(blue, (308, 265, 232, 205), (420, 508, 505, 300, 40), (330, 478, 270), (322, 368, 215), (580, 612, 240, 150, 30))
    b.patch("breast", rf, [(300, 455, 200, 330, -10), (420, 600, 340, 165, 28)], .016)
    b.patch("belly", wh, [(345, 640, 340, 160, 30), (590, 655, 220, 110, 24)], .028)
    b.patch("chin", rf, [(248, 355, 100, 90, 0)], .034, head=True, body=False)
    b.wing("cov", (400, 385), (595, 545), 172, blue, th=.25)
    b.wing("sec", (475, 485), (712, 632), 96, blue2, th=.20)
    b.wing("pri", (560, 550), (765, 680), 54, dk, th=.17, x=(1.0, .28))
    b.tail("tail", (640, 620), (870, 778), 92, blue2, th=.18)
    b.tail("tail_u", (625, 650), (815, 768), 66, "#66728c", th=.16)
    b.mk("step", "#24488c", [(450, 470), (540, 520), (650, 600)], [1, 8, 1], .02)
    b.mk("step2", "#7ea4e0", [(420, 420), (510, 445), (575, 525)], [1, 7, 1], .018)
    b.beak("upper", [(215, 250, 22), (172, 256, 13), (133, 264, 3)], "#34363e")
    b.beak("lower", [(215, 270, 12), (180, 270, 7), (155, 268, 3)], "#4a4a52")
    b.eye((299, 241), 21)
    b.legs(leg, (480, 660), [(348, 800), (460, 830)], r=8.5, toe=68)
    return b.done(.17, "Eastern bluebird standing: bright blue head, back, wings and tail, rusty orange breast and white belly, slender dark beak.", ["blue bird", "bird"], "bluebird")


# ------------------------------------------------------------------ blackbird: 25 cm
@G.piece("blackbird")
def blackbird():
    bk, bk2, br, yl, leg = "#42414d", "#5a5564", "#574842", "#f4bc26", "#6a5244"
    b = Bird(832)
    b.base(bk, (272, 250, 228, 186), (392, 505, 530, 298, 31), (302, 470, 270), (290, 362, 205), (580, 608, 280, 140, 22))
    b.wing("cov", (380, 385), (615, 530), 170, bk2, th=.24)
    b.wing("sec", (455, 478), (725, 590), 92, br, th=.19)
    b.wing("pri", (545, 535), (765, 615), 56, "#2a2422", th=.16, x=(1.0, .3))
    b.tail("tail", (615, 605), (915, 695), 105, "#40342f", th=.19)
    b.tail("tail_u", (610, 630), (840, 690), 75, bk, th=.16)
    b.mk("step", "#17161a", [(410, 440), (520, 500), (650, 568)], [1, 9, 1], .02)
    b.mk("step2", "#4a4854", [(385, 390), (500, 420), (590, 500)], [1, 8, 1], .018)
    b.beak("upper", [(184, 224, 24), (135, 229, 15), (84, 240, 3)], yl)
    b.beak("lower", [(205, 244, 13), (150, 246, 8), (115, 244, 3)], "#dc9c1c")
    b.eye((256, 220), 20, ring="#f0b428", ringw=1.45)
    b.legs(leg, (462, 660), [(322, 800), (445, 832)], r=10, toe=70, thighc=bk, tr=30)
    return b.done(.25, "Blackbird standing: all black with browner wings and tail, yellow beak and yellow eye ring, brown legs.", ["common blackbird", "black bird"], "blackbird")


# ------------------------------------------------------------------ magpie: 46 cm, very long tail
@G.piece("magpie")
def magpie():
    bk, blue, teal, wh, leg = "#252e50", "#2c64a0", "#2a7c88", "#f3f3ef", "#4c4c54"
    b = Bird(832)
    b.base(bk, (290, 240, 222, 170), (412, 498, 450, 278, 33), (312, 440, 250), (292, 338, 195), (525, 575, 220, 140, 22))
    b.patch("belly", wh, [(375, 568, 352, 200, 34)], .018)
    b.patch("vent", wh, [(590, 645, 100, 50, 10)], .026)
    b.wing("cov", (375, 392), (590, 525), 158, blue, th=.24)
    b.wing("sec", (440, 465), (665, 570), 84, "#141c34", th=.19)
    b.wing("pri", (520, 520), (690, 590), 50, teal, th=.16, x=(.95, .3))
    b.tail("tail", (570, 575), (955, 733), 80, teal, th=.19, long=1.08)
    b.tail("tail_s", (560, 605), (880, 728), 62, "#141c2c", th=.17, xa=6, xb=8)
    b.wing("shoulder", (345, 362), (515, 440), 70, wh, th=.20, out=.11)
    b.mk("tip", wh, [(468, 500), (495, 510)], [6, 9], .03)
    b.mk("step", "#2c6a9c", [(420, 440), (520, 480), (640, 560)], [1, 7, 1], .02)
    b.beak("upper", [(190, 216, 29), (145, 224, 19), (105, 244, 4)], "#3c4048")
    b.beak("lower", [(200, 242, 15), (155, 244, 9), (125, 245, 3)], "#4a4e56")
    b.eye((272, 213), 20, ring="#3a3a44")
    b.legs(leg, (476, 645), [(322, 802), (438, 832)], r=9, toe=70, thighc=bk, tr=31)
    return b.done(.46, "Magpie standing: black head and breast, white belly and shoulder patch, deep blue wings and a very long blue-green tail.", ["eurasian magpie", "bird"], "magpie")


# ------------------------------------------------------------------ jay: grey (Canada) jay, 28 cm
@G.piece("jay")
def jay():
    wh, pale, grey, grey2, dk, leg = "#eceae6", "#c6c7ca", "#8c9098", "#70747d", "#3c3c44", "#55565e"
    b = Bird(832)
    b.base(pale, (318, 285, 252, 218), (392, 536, 505, 316, 34), (318, 505, 295), (318, 395, 235), (570, 640, 250, 150, 30))
    b.patch("face", wh, [(270, 300, 190, 190, 0), (270, 420, 210, 150, 0)], .014, head=True)
    b.patch("back", grey, [(510, 420, 400, 190, -40)], .022)
    b.patch("cap", dk, [(398, 230, 140, 80, -28), (428, 274, 48, 104, 25)], .030, head=True, body=False)
    b.patch("eyeline", dk, [(328, 230, 120, 40, 12)], .036, head=True, body=False)
    b.patch("crownw", wh, [(266, 205, 130, 80, 10)], .042, head=True, body=False)
    b.wing("cov", (420, 390), (610, 535), 170, grey, th=.24)
    b.wing("sec", (478, 492), (700, 612), 92, grey2, th=.19)
    b.wing("pri", (560, 548), (750, 648), 54, "#5c6068", th=.16, x=(1.05, .32), out=-.07)
    b.tail("tail", (615, 642), (850, 780), 100, "#a8abb0", th=.19)
    b.tail("tail_s", (605, 668), (790, 762), 70, "#90939a", th=.16, xa=16, xb=24)
    b.mk("bar", "#e4e4e2", [(455, 470), (520, 488), (585, 470)], [3, 9, 3], .02)
    b.mk("step", "#50545c", [(470, 500), (560, 540), (690, 615)], [1, 8, 1], .024)
    b.beak("upper", [(228, 286, 23), (185, 291, 15), (143, 300, 4)], "#3a3c44")
    b.beak("lower", [(228, 306, 13), (192, 305, 8), (166, 303, 3)], "#4c4e56")
    b.eye((297, 256), 22)
    b.legs(leg, (455, 680), [(315, 802), (445, 832)], r=9, toe=70)
    return b.done(.28, "Grey jay standing: fluffy pale grey body, white face, dark nape and eye line, darker grey wings and tail, short dark beak.", ["grey jay", "canada jay", "gray jay", "bird"], "jay")


# ------------------------------------------------------------------ kingfisher: 17 cm, big head, long beak, short legs and tail
@G.piece("kingfisher")
def kingfisher():
    teal, teal2, blue, og, wh, cyan, leg = "#14707c", "#178896", "#1f7cc4", "#e2761f", "#f4f1e8", "#34c4d4", "#d4513a"
    b = Bird(832)
    b.base(teal, (398, 276, 296, 232), (480, 538, 515, 300, 54), (385, 488, 272), (400, 390, 235), (630, 685, 230, 135, 46))
    b.patch("breast", og, [(352, 545, 470, 250, 56), (520, 720, 300, 130, 30)], .016)
    b.patch("cheek", og, [(330, 278, 280, 62, 4)], .022, head=True, body=False)
    b.patch("must", teal2, [(345, 320, 230, 52, -10)], .030, head=True, body=False)
    b.patch("throat", wh, [(292, 364, 190, 76, -18)], .036, head=True)
    b.patch("neck", wh, [(493, 315, 118, 62, -22)], .042, head=True)
    b.wing("cov", (430, 405), (630, 610), 190, teal, th=.25)
    b.wing("sec", (505, 530), (712, 700), 100, teal2, th=.20)
    b.wing("pri", (570, 600), (720, 735), 58, blue, th=.17, x=(1.0, .35))
    b.tail("tail", (640, 690), (788, 825), 88, blue, th=.19)
    b.dots("crown", cyan, [(268, 222), (298, 190), (335, 168), (378, 155), (420, 160), (455, 185), (320, 215), (362, 195), (405, 200), (445, 222), (478, 222), (490, 255), (385, 228), (430, 245)], 10, sink=.45)
    b.dots("back", cyan, [(445, 440), (490, 465), (530, 500), (575, 520), (615, 535), (465, 495), (510, 530), (560, 560), (610, 575), (655, 580)], 10, sink=.5)
    b.mk("step", cyan, [(520, 560), (600, 610), (690, 700)], [2, 8, 2], .022)
    b.mk("step2", "#0e525c", [(440, 470), (530, 540), (640, 640)], [1, 8, 1], .02)
    b.beak("upper", [(245, 264, 30), (150, 311, 18), (42, 362, 4)], "#3e4452")
    b.beak("lower", [(250, 297, 18), (160, 325, 11), (75, 350, 3)], "#94482a")
    b.eye((352, 272), 22)
    b.legs(leg, (480, 735), [(380, 800), (455, 832)], r=12, toe=64)
    return b.done(.17, "Kingfisher standing: teal crown, back and wings speckled with bright blue, orange cheek and breast, white throat and neck patch, long dagger beak, short red feet.", ["river kingfisher", "bird"], "kingfisher")


# ------------------------------------------------------------------ cuckoo: 33 cm, slim, long tail, short yellow legs
@G.piece("cuckoo")
def cuckoo():
    g, g2, g3, wh, dk, yl, leg = "#9aa2ac", "#727882", "#595e68", "#eeece4", "#33333c", "#e9b830", "#e8a626"
    b = Bird(808)
    b.base(g, (312, 265, 232, 184), (400, 522, 540, 300, 38), (322, 478, 280), (318, 352, 200), (585, 648, 270, 140, 25))
    b.patch("belly", wh, [(378, 608, 430, 245, 30), (590, 685, 240, 90, 18)], .016)
    b.patch("bars", "#4a4a54", [(330, 515, 250, 15, -6), (345, 553, 290, 15, -8), (370, 592, 310, 15, -10), (400, 630, 300, 15, -12), (430, 667, 260, 15, -14)], .028)
    b.wing("cov", (432, 392), (640, 558), 178, g2, th=.25)
    b.wing("sec", (500, 510), (750, 632), 94, g3, th=.20)
    b.wing("pri", (600, 580), (850, 695), 56, "#44404c", th=.17, x=(1.0, .26))
    b.tail("tail", (630, 650), (905, 785), 122, dk, th=.19)
    b.tail("tail_u", (610, 682), (790, 748), 75, wh, th=.16)
    for i, (px, py) in enumerate(((700, 700), (765, 728), (830, 755), (888, 778))): b.dots(f"tdot{i}", wh, [(px, py)], 12, sink=.75)
    b.dots("wdot", "#e0e2e4", [(415, 440), (422, 470), (530, 545), (580, 575), (622, 568), (645, 535)], 9, sink=.55)
    b.mk("step", "#454a54", [(440, 470), (540, 530), (690, 610)], [1, 8, 1], .02)
    b.beak("upper", [(240, 246, 22), (190, 250, 13), (143, 260, 4)], "#55565e")
    b.beak("lower", [(258, 266, 13), (210, 264, 8), (168, 262, 3)], yl)
    b.eye((307, 240), 17, ring="#f0c840", iris="#c88a18", pupil="#100c08", ringw=1.5)
    b.legs(leg, (440, 690), [(340, 775), (455, 806)], r=13, toe=66, thighc=wh, tr=40)
    return b.done(.33, "Cuckoo standing: slim grey bird with a barred white belly, darker pointed wings, long white-tipped tail, yellow eye ring and short yellow feet.", ["common cuckoo", "bird"], "cuckoo")


# ------------------------------------------------------------------ starling: 21 cm, pointed yellow beak, short tail
@G.piece("starling")
def starling():
    dk, green, purple, br, edge, leg, yl = "#2a3e46", "#2a7c60", "#70488e", "#5e4a3e", "#c2a678", "#a4605a", "#f2c22c"
    b = Bird(830)
    b.base(dk, (334, 236, 232, 188), (452, 505, 540, 292, 42), (362, 455, 265), (345, 345, 205), (605, 630, 250, 128, 32))
    b.patch("back", green, [(500, 370, 360, 170, -42), (330, 175, 250, 75, 0)], .014, head=True)
    b.patch("breast", purple, [(310, 385, 190, 200, 0), (385, 250, 120, 90, -30)], .024, head=True)
    b.patch("face", "#232450", [(285, 225, 150, 110, 0)], .032, head=True, body=False)
    b.patch("shoulder", green, [(420, 370, 130, 150, -40)], .034)
    b.wing("cov", (452, 418), (650, 558), 168, br, th=.24)
    b.wing("sec", (525, 515), (745, 648), 90, "#554438", th=.19, out=-.05)
    b.wing("pri", (600, 580), (785, 668), 54, "#3c302c", th=.16, x=(.95, .28))
    b.tail("tail", (640, 632), (860, 728), 92, "#3a2e2a", th=.19)
    b.tail("tail_u", (625, 660), (780, 705), 65, "#8c7c60", th=.16)
    b.mk("e1", edge, [(428, 448), (500, 455), (580, 440)], [3, 7, 3], .02)
    b.mk("e2", edge, [(475, 505), (570, 515), (650, 545)], [3, 7, 3], .022)
    b.mk("e3", edge, [(540, 540), (640, 600), (720, 640)], [2, 6, 2], .026)
    b.dots("fleck", "#d8d2b8", [(300, 500), (330, 545), (375, 520), (360, 585), (420, 570), (405, 625), (470, 615), (455, 660), (520, 650), (560, 625), (300, 455), (385, 650)], 6.5, sink=.45)
    b.beak("upper", [(232, 205, 22), (170, 210, 13), (100, 217, 3)], yl)
    b.beak("lower", [(245, 228, 13), (195, 227, 8), (140, 222, 3)], "#dca41c")
    b.eye((321, 209), 16, ring="#141418", iris="#4a2a18", pupil="#120c0a")
    b.legs(leg, (492, 672), [(335, 798), (450, 830)], r=11, toe=72, thighc=dk, tr=28)
    return b.done(.21, "Starling standing: glossy green and purple black plumage with pale flecks, brown wings with buff edges, pointed yellow beak, short tail.", ["common starling", "bird"], "starling")


# ------------------------------------------------------------------ wren: 10 cm, round, tail cocked up, long legs
@G.piece("wren")
def wren():
    br, br2, br3, tan, cr, dk, leg = "#94603a", "#80502c", "#6c4224", "#c4a478", "#ecdcbc", "#4a2e1c", "#c0847a"
    b = Bird(834)
    b.base(br, (340, 298, 268, 205), (440, 515, 470, 338, 26), (362, 505, 320), (350, 392, 250), (580, 480, 250, 180, -22))
    b.patch("belly", tan, [(348, 545, 400, 300, 20)], .016)
    b.patch("throat", cr, [(268, 385, 160, 140, -20)], .026, head=True)
    b.wing("cov", (440, 418), (630, 505), 150, br2, th=.25)
    b.wing("sec", (505, 488), (740, 540), 78, br3, th=.20, x=(1.3, .7))
    b.tail("tail", (610, 420), (782, 196), 100, br2, th=.45)
    for i, (px, py) in enumerate(((660, 355), (695, 308), (730, 262), (760, 222))):
        b.mk(f"tbar{i}", dk, [(px-28, py-16), (px, py), (px+22, py+14)], [2, 7, 2], .02)
    b.mk("brow", cr, [(252, 250), (300, 232), (370, 226), (430, 245)], [4, 11, 11, 3], .022)
    b.mk("eyeline", dk, [(250, 268), (290, 268), (380, 265), (420, 280)], [3, 6, 7, 3], .012)
    b.mk("edge", tan, [(575, 415), (600, 450), (560, 495)], [2, 7, 2], .022)
    b.mk("w1", dk, [(520, 505), (610, 500), (690, 515)], [2, 6, 2], .022)
    b.mk("w2", dk, [(500, 460), (560, 462), (640, 480)], [2, 6, 2], .022)
    b.dots("fleck", "#dcc8a0", [(505, 560), (545, 565), (585, 562), (525, 590), (565, 595)], 9, sink=.6)
    b.beak("upper", [(248, 288, 17), (200, 292, 9), (148, 297, 3)], "#6a5850")
    b.beak("lower", [(248, 302, 10), (210, 302, 6), (175, 301, 3)], "#c0987c")
    b.eye((322, 287), 22, ring="#e4d2b0")
    b.legs(leg, (505, 640), [(360, 805), (480, 834)], r=11, toe=76, x=62)
    return b.done(.095, "Wren standing: small round brown bird with a pale eyebrow, thin beak, barred short tail cocked straight up and long pink legs.", ["jenny wren", "bird"], "wren")


# ------------------------------------------------------------------ chickadee: 13 cm, big round head
@G.piece("chickadee")
def chickadee():
    wh, grey, grey2, bk, buff, leg = "#eeeae2", "#9a9ea8", "#5c626e", "#1c1a1e", "#d6b68e", "#5c5e66"
    b = Bird(808)
    b.base(wh, (322, 292, 270, 232), (425, 532, 480, 300, 27), (335, 505, 270), (332, 400, 230), (582, 578, 240, 130, 20))
    b.patch("flank", buff, [(470, 590, 320, 120, 18)], .014)
    b.patch("back", grey, [(530, 438, 380, 165, -32)], .022)
    b.patch("bib", bk, [(265, 388, 210, 88, -6)], .030, head=True)
    b.patch("cap", bk, [(320, 208, 320, 118, -4), (400, 250, 100, 90, 0)], .038, head=True, body=False)
    b.wing("cov", (412, 405), (590, 502), 148, grey, th=.23)
    b.wing("sec", (452, 478), (700, 540), 82, grey2, th=.19, out=-.03)
    b.wing("pri", (545, 505), (750, 558), 46, "#484c56", th=.16, x=(1.0, .3), out=-.07)
    b.tail("tail", (640, 570), (892, 645), 82, "#6c727e", th=.18)
    b.tail("tail_u", (628, 592), (835, 645), 62, "#a4a8b0", th=.16)
    b.mk("bar", "#e8e8e4", [(470, 462), (530, 440), (575, 418)], [3, 9, 3], .02)
    b.mk("bar2", "#d4d6da", [(530, 478), (610, 495), (690, 530)], [2, 6, 2], .022)
    b.beak("upper", [(214, 298, 22), (180, 306, 13), (143, 318, 3)], "#2e2e34")
    b.beak("lower", [(214, 322, 13), (188, 322, 8), (166, 320, 3)], "#44444c")
    b.eye((292, 284), 20, ring="#3c3a40")
    b.legs(leg, (452, 640), [(345, 775), (450, 808)], r=9, toe=68)
    return b.done(.125, "Chickadee standing: black cap and bib, white cheek and breast, buff flanks, grey back, wings and tail, tiny black beak.", ["black-capped chickadee", "bird"], "chickadee")


# ------------------------------------------------------------------ goldfinch: 13 cm, pointed seed cracker
@G.piece("goldfinch")
def goldfinch():
    tan, br, wh, red, bk, yl, leg = "#bc8c5a", "#a07c54", "#f2eee4", "#d42c1e", "#1d1a1c", "#f7cf14", "#c08880"
    b = Bird(810)
    b.base(tan, (300, 262, 240, 205), (398, 508, 510, 298, 35), (318, 470, 262), (308, 370, 205), (575, 618, 270, 132, 22))
    b.patch("belly", wh, [(358, 578, 420, 190, 28), (600, 650, 210, 92, 18)], .014)
    b.patch("chest", wh, [(248, 438, 90, 110, -20)], .020)
    b.patch("collar", wh, [(265, 342, 200, 78, 5)], .026, head=True)
    b.patch("white", wh, [(300, 260, 120, 230, -8)], .030, head=True, body=False)
    b.patch("black", bk, [(385, 255, 68, 230, 14), (340, 180, 150, 46, -15)], .034, head=True, body=False)
    b.patch("face", red, [(230, 235, 130, 150, 0), (245, 312, 115, 90, 30)], .040, head=True, body=False)
    b.patch("lore", bk, [(243, 252, 110, 46, -20)], .046, head=True, body=False)
    b.wing("mantle", (398, 390), (585, 490), 140, br, th=.23)
    b.wing("black", (425, 470), (700, 592), 118, bk, th=.22, out=.05)
    b.wing("pri", (560, 545), (795, 650), 66, "#242024", th=.17, x=(1.0, .26))
    b.tail("tail", (650, 625), (890, 738), 88, bk, th=.18)
    b.tail("tail_u", (625, 645), (740, 668), 70, wh, th=.17)
    b.mk("gold", yl, [(505, 484), (562, 470), (560, 528), (610, 558), (668, 590)], [19, 25, 22, 20, 8], .045)
    b.dots("wdot", wh, [(660, 540), (702, 575), (735, 606), (835, 710), (868, 726)], 10, sink=.45)
    b.beak("upper", [(228, 250, 30), (185, 270, 19), (141, 285, 3)], "#e8c4a4")
    b.beak("lower", [(235, 284, 18), (195, 287, 11), (162, 287, 3)], "#d4a478")
    b.eye((280, 238), 19, ring="#3a2a28")
    b.legs(leg, (492, 668), [(340, 778), (455, 810)], r=9.5, toe=70)
    return b.done(.125, "Goldfinch standing: red face, white cheek and black crown, tan back and breast, black wings with a broad yellow bar, black tail with white spots.", ["european goldfinch", "bird"], "goldfinch")


# ------------------------------------------------------------------ lark: skylark, 17 cm, small crest
@G.piece("lark")
def lark():
    br, br2, br3, cr, dk, leg = "#b09064", "#947450", "#6e5436", "#e9dfca", "#55402a", "#d4906c"
    b = Bird(815)
    b.base(br, (306, 265, 232, 190), (452, 520, 530, 288, 31), (345, 478, 262), (322, 362, 200), (600, 610, 270, 128, 25))
    b.patch("belly", cr, [(372, 560, 420, 215, 28), (600, 640, 230, 95, 18)], .014)
    b.patch("throat", cr, [(255, 335, 140, 100, -20)], .024, head=True)
    b.patch("cheek", "#9c7c54", [(345, 280, 100, 72, -10)], .020, head=True, body=False)
    for n, pts in (("crest", [(300, 205, 46), (325, 165, 24), (348, 128, 4)]), ("crest2", [(280, 205, 38), (290, 170, 18), (298, 148, 4)]), ("crest3", [(330, 215, 36), (355, 190, 18), (378, 170, 4)])):
        b.coat.append(T(n, [(*b.p(px, py), r/100) for px, py, r in pts], br2 if n == "crest" else br, .08))
    b.wing("cov", (385, 392), (612, 525), 172, br, th=.24)
    b.wing("sec", (452, 492), (712, 595), 92, br2, th=.19)
    b.wing("pri", (560, 550), (750, 608), 50, br3, th=.16, x=(1.0, .28))
    b.tail("tail", (640, 620), (892, 708), 90, "#9c7e52", th=.18)
    b.tail("tail_s", (630, 640), (840, 710), 56, cr, th=.16, xa=10, xb=13)
    for i, q in enumerate((((385, 420), (440, 440), (480, 470)), ((420, 470), (500, 490), (560, 520)), ((470, 505), (560, 540), (640, 570)), ((440, 390), (510, 415), (560, 455)))):
        b.mk(f"st{i}", dk, list(q), [2, 9, 2], .022)
    b.mk("edge", "#dcc498", [(430, 505), (530, 520), (610, 500)], [2, 6, 2], .024)
    b.mk("brow", cr, [(252, 240), (300, 222), (360, 232)], [3, 9, 3], .02)
    b.dots("breast", "#6a5034", [(235, 405), (265, 430), (300, 418), (232, 455), (268, 480), (305, 462), (335, 440), (250, 510), (300, 515), (345, 495)], 7, ry=15, sink=.5)
    b.beak("upper", [(233, 256, 20), (190, 262, 12), (147, 271, 3)], "#a88468")
    b.beak("lower", [(235, 276, 12), (200, 277, 7), (172, 276, 3)], "#cca888")
    b.eye((296, 253), 20, ring="#e9dfca")
    b.legs(leg, (492, 668), [(335, 785), (450, 815)], r=10, toe=74)
    return b.done(.17, "Skylark standing: streaked sandy brown with a raised little crest, pale eyebrow, dark breast streaks and cream belly, pink legs.", ["skylark", "bird"], "lark")


# ------------------------------------------------------------------ falcon: peregrine, 42 cm, upright
@G.piece("falcon")
def falcon():
    slate, slate2, slate3, cr, dk, yl, wh = "#687080", "#565d6c", "#464a57", "#eadfc8", "#2a2830", "#f2bc1c", "#f0ebe0"
    b = Bird(848)
    b.base(slate, (320, 205, 218, 205), (405, 485, 580, 345, 60), (335, 420, 315), (332, 300, 250), (540, 640, 330, 190, 48))
    b.patch("breast", cr, [(322, 450, 520, 270, 60), (300, 350, 240, 210, 0), (285, 480, 230, 300, 0)], .016)
    b.patch("face", wh, [(262, 275, 185, 135, -20), (370, 222, 80, 100, 0)], .026, head=True)
    b.patch("moust", dk, [(322, 225, 66, 130, -12)], .034, head=True, body=False)
    b.patch("hood", dk, [(300, 135, 260, 100, -5)], .040, head=True, body=False)
    b.patch("bars", "#4a4038", [(340, 500, 260, 15, -8), (350, 540, 290, 15, -10), (370, 580, 290, 15, -12), (390, 620, 270, 15, -14), (415, 660, 250, 15, -16)], .026)
    b.dots("streak", "#5a4a3c", [(262, 370), (300, 390), (335, 372), (275, 420), (315, 440), (355, 415)], 7, ry=15, sink=.5)
    b.wing("cov", (435, 305), (620, 540), 215, slate, th=.34, out=.06)
    b.wing("sec", (500, 470), (710, 665), 125, slate2, th=.28)
    b.wing("pri", (580, 565), (790, 722), 74, slate3, th=.22, x=(1.25, .35))
    b.tail("tail", (560, 660), (785, 815), 160, "#5c564e", th=.24)
    b.tail("tail_u", (540, 690), (690, 775), 120, "#cfc6b4", th=.22)
    b.mk("band", "#34302c", [(690, 725), (715, 775)], 13, .02)
    b.mk("step", "#282b34", [(450, 420), (540, 500), (650, 610)], [2, 11, 2], .022)
    b.mk("step2", "#6c7484", [(440, 350), (530, 390), (590, 480)], [2, 10, 2], .02)
    b.mk("step3", "#6c7484", [(470, 440), (560, 530), (660, 600)], [2, 8, 2], .022)
    b.beak("cere", [(245, 180, 36), (222, 185, 32)], yl)
    b.beak("upper", [(232, 186, 35), (202, 188, 28), (193, 212, 14), (200, 234, 3)], "#565c6c")
    b.beak("lower", [(250, 214, 17), (218, 216, 9)], yl)
    b.eye((305, 173), 22, ring=yl, ringw=1.4)
    b.legs(yl, (430, 680), [(318, 815), (452, 846)], r=21, toe=85, x=82, thighc=cr, tr=68)
    return b.done(.42, "Peregrine falcon standing upright: slate blue back and hood, black moustache, cream barred breast, hooked beak with yellow cere and strong yellow feet.", ["peregrine falcon", "bird of prey", "hawk"], "falcon")


# ------------------------------------------------------------------ osprey: 56 cm
@G.piece("osprey")
def osprey():
    wh, br, br2, br3, buff, grey, yl = "#f2efe8", "#46342a", "#3a2a22", "#2c201a", "#a89070", "#c6c2ba", "#e8a61c"
    b = Bird(848)
    b.base(wh, (300, 198, 214, 188), (432, 484, 600, 345, 54), (345, 428, 305), (305, 302, 232), (560, 640, 340, 185, 36))
    b.patch("back", br, [(535, 390, 520, 215, -48)], .018)
    b.patch("eyeline", br2, [(318, 190, 190, 52, -16), (362, 260, 76, 140, -18)], .028, head=True, body=False)
    b.patch("crown", "#6a564a", [(222, 118, 90, 44, 12)], .034, head=True, body=False)
    b.wing("cov", (385, 345), (600, 540), 238, br, th=.34, out=.07)
    b.wing("sec", (478, 480), (712, 655), 140, br2, th=.28)
    b.wing("pri", (575, 575), (785, 712), 80, br3, th=.22, x=(1.25, .35))
    b.tail("tail", (585, 655), (762, 790), 150, "#6c584a", th=.24)
    b.tail("tail_u", (550, 672), (700, 745), 120, wh, th=.22)
    b.mk("tband", br3, [(670, 755), (705, 735)], 11, .02)
    b.mk("step", "#1e1612", [(420, 420), (520, 510), (660, 620)], [2, 11, 2], .024)
    for i, (x, y) in enumerate(((430, 445), (515, 468), (480, 515), (565, 540), (625, 565))):
        b.mk(f"sc{i}", buff, [(x-18, y-8), (x, y+10), (x+18, y)], [2, 8, 2], .022)
    b.dots("streak", "#6a5040", [(262, 345), (300, 365), (340, 342), (272, 395), (312, 415), (352, 392), (295, 452), (335, 448)], 7, ry=17, sink=.5)
    b.beak("cere", [(215, 188, 34), (188, 196, 30)], "#6a7080")
    b.beak("upper", [(195, 194, 35), (160, 192, 28), (142, 215, 14), (148, 240, 3)], "#454b5a")
    b.beak("lower", [(212, 228, 16), (176, 228, 7)], "#565c6c")
    b.eye((266, 174), 22, ring="#2a1c16", iris=yl, pupil="#140e08", ringw=1.3)
    b.legs(grey, (430, 670), [(318, 815), (450, 846)], r=22, toe=88, x=84, thighc=wh, tr=66)
    return b.done(.56, "Osprey standing: dark brown back and wings with pale scaled edges, white head and belly, dark eye stripe, hooked beak, yellow eye and grey feet.", ["fish hawk", "sea hawk", "bird of prey"], "osprey")

G.run(__file__)
