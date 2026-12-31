"""Grow sheet 38, rows 5 and 6 (birds, sharks, ray, fish) and the repair of park_table. python tools/designs/gr_38c.py [id ...]
Birds use Bird of gr_16d (pixels of the picture shown 966 wide, head to the left). Fish use the same pixel measures through Fish below."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import numpy as np
from grow_kit import *
from gr_16d import Bird
from ev2_b35 import B, T, F, patches, Hide, side, solid, bounds, grp, R, A
from beasts import groove, frame
from he04 import inflate
OUT.clear()

def unit(v): v = A(v); return v/np.linalg.norm(v)
def flat(n, at, t, h, l, c, rx=0, rnd=.6, **k):
    "oval disc in the x plane: thickness t (x), height h, length l; rx tips it in the y-z plane"
    d = {"name": n, "brush": "cylinder", "at": R(at), "size": R([h, t, l]), "axis": "x", "color": c, "round": rnd, "blend": k.pop("blend", 0), **k}
    if rx: return grp(n, [{**d, "at": [0, 0, 0]}], at=R(at), rotate=[rx, 0, 0])
    return d

# ================================================================ birds
class Bird2(Bird):
    def done2(s, length, about, aka, extra=(), span=2, head_at=None):
        coat = [*s.core, *s.over, *s.coat, *s.marks]
        layers = [("Meat", "poultry", inflate(s.core, -.12, "#a8443c"), .6, False), ("Feather", "feather", coat, .72, True), ("Horn", "horn", s.horn, .4, False), ("Eyes", "obsidian", s.eyes, .1, False), *extra]
        rough = [x for l in layers for x in l[2] if not x["name"].startswith(("mk_", "Meat"))]
        lo, hi = bounds(solid(rough)); k = length/(hi[span]-lo[span])
        off = A((-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2))
        out = [layer(n, m, [grp(n, [grp("m", sh, at=R(off))], size=round(float(k), 6))], rough=ro, hollow=h) for n, m, sh, ro, h in layers]
        hx, hy, hl, hh = s.hd
        at = A(s.p(hx, hy-10))+off
        return about, out, {**({"aka": aka} if aka else {}), "setting": ["forest"], "sockets": {"head": {"takes": "head", "at": R(at*k), "size": round(float(hh*.9/100*k), 4)}}}
    def tube(s, n, pts, c, blend=0, to="coat"):
        "spline through (px, py, radius px[, x px])"
        sh = T(n, [(*s.p(q[0], q[1], x=(q[3]/100 if len(q) > 3 else 0)), q[2]/100) for q in pts], c, blend)
        getattr(s, to).append(sh); return sh

@piece("hoopoe")
def hoopoe():
    # 29 cm from bill tip to tail: fan crest with black tips, long thin down-curved bill, barred wings
    tan, crest, bk, wh, leg = "#e8ad7a", "#ee9a4c", "#2b2628", "#f0e9da", "#7d7478"
    b = Bird2(866)
    b.base(tan, (360, 325, 180, 175), (470, 590, 420, 225, 40), (385, 505, 215), (375, 415, 160), (580, 690, 250, 120, 30))
    b.patch("belly", wh, [(520, 740, 300, 120, 20)], .016)
    # crest: a fan of nine feathers, pale band and black tip
    for i, (tx, ty, x) in enumerate(((272, 190, 8), (292, 130, -8), (322, 100, 10), (388, 82, -4), (452, 105, 9), (488, 122, -10), (518, 162, 7), (532, 212, -7), (530, 248, 6))):
        base = (335+i*9, 275+i*3)
        mid = (base[0]*.45+tx*.55-4, base[1]*.45+ty*.55-4)
        end = (base[0]*.12+tx*.88, base[1]*.12+ty*.88)
        b.tube(f"crest{i}", [(*base, 26, x*.3), (*mid, 21, x*.8), (*end, 15, x)], crest, .03)
        band = (base[0]*.17+tx*.83, base[1]*.17+ty*.83)
        b.tube(f"pale{i}", [(*end, 15, x), (band[0]*.3+tx*.7, band[1]*.3+ty*.7, 13, x)], wh)
        b.tube(f"tip{i}", [(band[0]*.35+tx*.65, band[1]*.35+ty*.65, 13.5, x), (tx+(tx-base[0])*.04, ty+(ty-base[1])*.04, 8, x)], bk)
    # wing: black with slanting white bars
    start = len(b.coat)
    b.wing("cov", (370, 535), (640, 650), 175, bk, th=.24)
    b.wing("sec", (470, 600), (760, 720), 115, bk, th=.20)
    b.wing("pri", (600, 660), (835, 775), 70, bk, th=.17, x=(.9, .3))
    wing = b.coat[start:]
    b.patch("shoulder", "#b98a66", [(415, 515, 150, 70, 8)], .0, head=False, body=False) if False else None
    bars = []
    for i, (px, py, a, t) in enumerate(((465, 545, 30, 30), (505, 615, -40, 42), (590, 655, -45, 36), (660, 695, -50, 30), (728, 720, -55, 24))):
        bars.append(box(f"bar{i}", R(b.p(px, py)), [5, t/100*1.05, 2.3 if i < 2 else 1.5], wh, rotate=[-18 if i < 2 else a-4, 0, 0]))
    b.over.append(patches("bars", wing, bars, wh, .02, blend=0))
    b.over.append(patches("shoulder", wing[:2], [box("sh", R(b.p(420, 500)), [5, .62, 1.5], tan, rotate=[-12, 0, 0])], "#bd8c68", .028, blend=0))
    b.tail("tail", (665, 720), (905, 848), 90, bk, th=.18, long=1.02)
    b.over.append(patches("tailband", b.coat[-1:], [box("tb", R(b.p(792, 800)), [5, 1.2, .34], wh, rotate=[-35, 0, 0])], wh, .03, blend=0))
    b.mk("cheek", "#b87445", [(345, 345), (375, 370), (405, 372)], [5, 9, 4], .012)
    b.beak("upper", [(312, 322, 17), (225, 335, 11), (155, 360, 7), (100, 386, 4.5)], "#6c6a70")
    b.beak("lower", [(312, 337, 11), (228, 346, 7), (160, 366, 5), (104, 386, 4)], "#4c484e")
    b.eye((348, 303), 17, ring="#b86c3c")
    b.legs(leg, (500, 705), [(405, 862), (485, 836)], r=10, toe=72)
    return b.done2(.29, "Hoopoe standing: cinnamon head and breast, a raised fan crest with black-tipped feathers, long thin down-curved bill, black wings and tail with white bars.", [])

@piece("bird_of_paradise")
def bird_of_paradise():
    # 45 cm with the plumes: yellow crown, green throat, maroon breast, cascading side plumes, on a perch on a short post
    ma, rust, ye, gold, gr, cream, leg, wood = "#6e2734", "#8e3c30", "#e6c64e", "#c29b3e", "#14604a", "#f2e6c0", "#8a7a76", "#8a6c4e"
    b = Bird2(915)
    b.base(ma, (268, 150, 175, 140), (405, 345, 420, 215, 38), (310, 295, 190), (290, 215, 135), (530, 450, 210, 125, 30))
    b.patch("belly", rust, [(480, 440, 320, 170, 35)], .014)
    b.patch("nape", ye, [(345, 205, 200, 120, 40)], .022, head=True)
    b.patch("back", gold, [(440, 265, 320, 100, 32)], .030)
    b.patch("crown", ye, [(280, 110, 210, 90, 12)], .040, head=True, body=False)
    b.patch("throat", gr, [(232, 172, 122, 112, 30)], .048, head=True)
    b.mk("mask", "#10241c", [(185, 122), (215, 122), (250, 122)], [10, 16, 10], .03)
    b.mk("collar", ye, [(228, 243), (258, 235), (288, 212)], [4, 8, 4], .045)
    b.wing("cov", (340, 250), (610, 345), 135, gold, th=.24)
    b.wing("sec", (430, 330), (700, 430), 92, rust, th=.20)
    b.wing("pri", (520, 370), (752, 468), 58, ma, th=.17, x=(.95, .35))
    b.mk("bar1", "#f0d878", [(360, 300), (450, 325), (580, 285)], [4, 11, 4], .025)
    b.mk("quill", "#5a2028", [(520, 372), (630, 420), (720, 455)], [3, 7, 3], .02)
    for sg, s in ((1, "r"), (-1, "l")):
        x = sg*55
        for i, (c, pts) in enumerate(((ye, [(545, 455, 36), (650, 530, 46), (705, 650, 34), (690, 770, 17), (655, 885, 6)]),
                                      (ye, [(560, 440, 32), (700, 500, 40), (785, 630, 30), (780, 790, 15), (728, 905, 6)]),
                                      (cream, [(575, 425, 26), (740, 475, 32), (845, 600, 25), (868, 730, 12), (835, 830, 6)]),
                                      (cream, [(540, 470, 30), (600, 560, 34), (645, 660, 20), (640, 750, 9), (605, 818, 5)]),
                                      (cream, [(640, 580, 30), (745, 690, 30), (760, 800, 15), (725, 890, 5)]))):
            b.tube(f"{s}_plume{i}", [(px, py, r*.9, x*(.55+.22*i) + sg*12*(j > 1)) for j, (px, py, r) in enumerate(pts)], c, .03)
        b.tube(f"{s}_wire", [(620, 430, 9, x*.6), (795, 390, 6.5, x*1.2), (880, 500, 5.5, x*1.6), (905, 640, 5, x*1.6)], "#b48648")
        b.tube(f"{s}_wire2", [(640, 450, 9, x*.8), (855, 560, 6, x*1.5), (892, 700, 5.5, x*1.7), (883, 835, 5, x*1.6)], "#b48648")
    b.beak("upper", [(205, 128, 24), (160, 133, 15), (112, 150, 4)], "#c3ccd8")
    b.beak("lower", [(208, 147, 14), (165, 150, 9), (125, 153, 4)], "#9aa6b6")
    b.eye((238, 121), 16)
    branch = [T("limb", [(*b.p(232, 515), .26), (*b.p(345, 556), .25), (*b.p(455, 603), .25), (*b.p(578, 668), .21)], wood, .05),
              T("post", [(*b.p(452, 605), .22), (*b.p(440, 760), .24), (*b.p(448, 905), .30)], wood, .06),
              cyl("foot", R(b.p(448, 905)), 1.05, .2, wood, round=.3)]
    for sg, hip, grip in ((1, (420, 470), (335, 548)), (-1, (505, 490), (438, 593))):
        x = sg*42
        b.tube(f"leg{sg}", [(*hip, 21, x), (hip[0]-30, hip[1]+38, 13, x), (grip[0]+4, grip[1]-26, 12, x*.6)], leg, .03, "horn")
        for j, dx in enumerate((-24, 4, 30)):
            b.tube(f"toe{sg}{j}", [(grip[0]+4, grip[1]-28, 11, x*.6), (grip[0]+dx-6, grip[1]-12, 10, x*.35+22), (grip[0]+dx-12, grip[1]+22, 7, x*.25+12)], leg, .02, "horn")
            b.tube(f"back{sg}{j}", [(grip[0]+4, grip[1]-28, 11, x*.6), (grip[0]+dx-6, grip[1]-12, 10, x*.35-22), (grip[0]+dx-12, grip[1]+22, 7, x*.25-12)], leg, .02, "horn")
    return b.done2(.45, "Bird of paradise on a perch: yellow crown, deep green throat, maroon breast, gold and rust wings and a long cascade of yellow and cream side plumes with two wire feathers.", [], extra=[("Wood", "lumber", branch, .8, False)])

@piece("lyrebird")
def lyrebird():
    # 90 cm from bill to tail: grey-brown bird on long legs, the two outer tail feathers form a lyre with pale notches
    gy_, br, rust, pale, leg, dk, og, bar = "#6e6a72", "#968978", "#7e4c2c", "#c9c4bc", "#7a6a5a", "#2a2422", "#8a5c34", "#eccb8c"
    b = Bird2(893)
    b.base(gy_, (218, 362, 130, 108), (385, 565, 390, 225, 12), (300, 548, 205), (248, 462, 125), (495, 570, 230, 135, 22))
    b.tube("neck2", [(228, 385, 46), (252, 455, 55), (295, 535, 80)], gy_, .12)
    b.patch("belly", br, [(380, 640, 360, 130, 10)], .014)
    b.patch("chest", "#737d8e", [(270, 500, 190, 130, -55)], .024)
    b.wing("cov", (305, 505), (520, 570), 150, rust, th=.22)
    b.wing("sec", (380, 565), (598, 632), 80, "#6c4028", th=.17)
    b.mk("quill", "#53301e", [(430, 590), (500, 610), (575, 628)], [3, 8, 3], .02)
    # lyre: two S-curved feathers, one to each side of the middle, pale notches along them, dark curled tips
    for s, x, pts in (("far", -68, [(480, 545, 36), (495, 430, 25), (548, 320, 22), (602, 225, 22), (606, 160, 22), (568, 115, 21), (532, 128, 24), (527, 168, 22)]),
                      ("near", 68, [(505, 560, 40), (640, 520, 30), (718, 438, 30), (740, 330, 27), (750, 235, 27), (788, 170, 26), (850, 140, 26), (900, 172, 27), (888, 212, 26)])):
        sweep = lambda px, py: x*min(1, max(0, (560-py)/220))+x*.12
        b.tube(f"lyre_{s}", [(px, py, r, sweep(px, py)) for px, py, r in pts[:-1]], og, .02)
        b.tube(f"curl_{s}", [(px, py, r*1.15, sweep(px, py)) for px, py, r in pts[-3:]], dk, .02)
        c = np.array([p[:2] for p in pts[1:-2]], float)
        steps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        for i, l in enumerate(np.linspace(30, steps[-1], 9)):
            px, py = np.interp(l, steps, c[:, 0]), np.interp(l, steps, c[:, 1])
            for q in (1, -1):
                b.coat.append(B(f"mk_{s}{i}{q}", b.p(px-4, py, x=(sweep(px, py)+q*19)/100), (.14, .30, .21), bar))
    # the filmy middle feathers: a few smooth grey plumes with side barbs
    for i, (x, pts) in enumerate(((-25, [(478, 540, 34), (545, 370, 22), (560, 215, 12), (600, 82, 5.5)]), (0, [(490, 545, 36), (590, 380, 25), (650, 220, 13), (725, 76, 5.5)]),
                                  (20, [(495, 560, 34), (615, 440, 24), (685, 300, 14), (740, 140, 8), (848, 90, 5.5)]), (-12, [(485, 550, 30), (570, 450, 22), (635, 350, 14), (662, 170, 6)]),
                                  (10, [(510, 565, 30), (635, 475, 20), (690, 380, 12), (715, 270, 6)]))):
        b.tube(f"film{i}", [(px, py, r, x) for px, py, r in pts], gy_ if i % 2 else "#8d8991", .04)
        for j, (px, py, r) in enumerate(pts[1:-1]):
            b.tube(f"barb{i}{j}", [(px, py, 7, x), (px+8, py-48, 6, x*1.5), (px+38, py-82, 5, x*1.9)], "#a7a3a8")
    b.tube("plume_far", [(755, 300, 12, 70), (815, 252, 8, 75), (868, 262, 6, 78), (885, 320, 5, 80)], "#a7a3a8")
    b.tube("root", [(455, 555, 70), (510, 540, 50), (560, 505, 30)], gy_, .1)
    b.beak("upper", [(172, 358, 15), (135, 368, 9), (96, 382, 4.5)], "#8c8a92")
    b.beak("lower", [(172, 374, 9), (140, 378, 6), (102, 383, 4)], "#514c52")
    b.eye((208, 354), 14, ring="#4a4248")
    b.legs(leg, (430, 640), [(318, 858), (430, 888)], r=10.5, toe=72, thighc=br, tr=40)
    return b.done2(.9, "Lyrebird standing on long legs: grey head and neck, brown wings, and a raised lyre of two curved tail feathers with pale notches round filmy grey plumes.", [])

@piece("baby_bird")
def baby_bird():
    # nestling, nest 13 cm wide: big head, bill wide open, bare pink round belly, downy back, in a twig nest
    down, back, cream, pink, beak, mouth, st, st2 = "#e6d9b4", "#b09670", "#efe4c6", "#e8a594", "#e59a58", "#c8503c", "#a5825a", "#7e6042"
    b = Bird2(880)
    b.base(down, (405, 305, 300, 270), (495, 545, 370, 300, 25), (430, 530, 290), (430, 420, 220), (610, 590, 220, 170, -10))
    b.patch("back", back, [(580, 440, 330, 180, 30), (450, 190, 260, 120, 5)], .014, head=True)
    b.patch("belly", pink, [(350, 590, 250, 250, 0, 230)], .028)
    b.patch("face", cream, [(345, 340, 190, 150, 0)], .036, head=True, body=False)
    for sg in (1, -1):
        b.tube(f"wing{sg}", [(495, 470, 62, sg*112), (600, 520, 56, sg*142), (665, 590, 24, sg*125)], back, .05)
        b.tube(f"wtip{sg}", [(520, 535, 26, sg*135), (610, 565, 22, sg*152), (680, 610, 10, sg*125)], "#8a714f", .02)
    b.tube("tail", [(640, 580, 60), (730, 540, 35), (770, 500, 14)], back, .08)
    b.mk("eyestripe", "#6e553c", [(420, 280), (460, 285), (505, 300)], [8, 14, 6], .02)
    # open bill: two wedges apart, a red throat between
    b.horn += [T("upper", [(*b.p(312, 300), .50), (*b.p(235, 262), .24), (*b.p(185, 245), .07)], beak, 0),
               T("lower", [(*b.p(318, 380), .40), (*b.p(250, 400), .20), (*b.p(205, 415), .06)], "#d8854a", 0),
               B("gape", b.p(290, 340), (.84, .80, .86), mouth)]
    b.horn += [T("corner", [(*b.p(230, 268, x=.14), .07), (*b.p(290, 318, x=.44), .12), (*b.p(245, 395, x=.12), .07)], "#f2c45a", .03, mirror="x")]
    b.eye((390, 262), 34, ring="#c9b38c")
    # the nest
    nest = [lathe("bowl", R(b.p(495, 705)), [[.9, -1.75], [1.9, -1.55], [2.6, -1.05], [2.95, -.4], [2.98, .1], [2.75, .4]], st2),
            lathe("hollow", R(b.p(495, 705)), [[.6, -1.05], [1.9, -.55], [2.45, .2], [2.6, .8]], st2, mode="sub")]
    nest.append(B("bedding", b.p(495, 752), (4.7, 1.6, 4.7), "#c2a26e", .1))
    rng = np.random.default_rng(4)
    c = A(b.p(495, 705))
    for i in range(22):
        a0 = i*math.tau/16*3+rng.uniform(-.3, .3); y0 = [-1.5, -1.05, -.55, -.1, .25][i % 5]; rr = [2.15, 2.7, 2.95, 3.0, 2.85][i % 5]
        pts = []
        for j in range(4):
            a = a0+j*.55; q = rr+(.22 if j == 3 else .06)
            pts.append((*(c+A((q*math.sin(a), y0+rng.uniform(-.2, .2)+j*.11, q*math.cos(a)))), .14 if j < 3 else .08))
        nest.append(T(f"twig{i}", pts, st if i % 3 else "#c2a26e", .02))
    about, out, tags = b.done2(.14, "Nestling in a twig nest: big downy head with the yellow-edged bill wide open, a bare pink round belly, small wing stubs and a short tuft of tail.", ["nestling", "chick in nest"], extra=[("Straw", "straw", nest, .9, False)])
    return about, out, tags

@piece("crested_parakeet")
def crested_parakeet():
    # 30 cm: green, yellow face with an orange cheek, tall crest of pointed feathers, hooked bill, long tail
    gr, pg, dg, ye, og, teal, bk, leg = "#86b84e", "#b4cc88", "#5c9a40", "#f0e066", "#e8793a", "#3f9a80", "#4a5458", "#b09a98"
    b = Bird2(852)
    b.base(gr, (255, 345, 215, 200), (375, 580, 410, 250, 45), (300, 520, 240), (290, 430, 200), (490, 700, 240, 130, 30))
    b.patch("breast", pg, [(270, 500, 250, 220, -20)], .014, head=True)
    b.patch("face", ye, [(215, 345, 220, 180, 25)], .028, head=True)
    b.patch("cheek", og, [(290, 360, 68, 66, 0)], .045, head=True, body=False)
    for i, (tx, ty, x) in enumerate(((193, 72, 0), (240, 95, 12), (278, 140, -12), (288, 190, 16), (292, 235, -16), (210, 120, -6), (255, 150, 4))):
        base = (185+i*11 if i < 5 else 200+(i-5)*30, 285)
        b.tube(f"crest{i}", [(*base, 27, x*.4), (base[0]*.4+tx*.6-12, base[1]*.4+ty*.6, 15, x*.8), (tx, ty, 5.5, x)], ye if i % 2 == 0 else "#d8dc62", .03)
    b.wing("cov", (340, 480), (600, 645), 165, dg, th=.24)
    b.wing("sec", (440, 590), (665, 695), 88, "#77ac48", th=.19)
    b.wing("pri", (520, 670), (755, 730), 56, bk, th=.17, x=(.95, .3))
    b.mk("edge", "#eef2e4", [(328, 545), (362, 610), (425, 668)], [4, 10, 3], .03)
    b.mk("quill", "#8cbcb4", [(530, 690), (620, 700), (720, 726)], [2, 6, 2], .02)
    b.tail("tail", (540, 705), (915, 822), 76, teal, th=.17, long=1.06)
    b.tail("tail2", (540, 730), (800, 800), 62, dg, th=.15)
    b.horn += [T("upper", [(*b.p(180, 330), .34), (*b.p(146, 355), .25), (*b.p(148, 392), .13), (*b.p(166, 418), .05)], "#a9a6a8", 0),
               T("lower", [(*b.p(185, 372), .20), (*b.p(170, 395), .13), (*b.p(178, 408), .06)], "#86838a", 0),
               B("cere", b.p(170, 322), (.42, .28, .34), "#cfcbc8", .03),
               B("nostril", b.p(163, 325, x=.20), .10, "#6a666a", mirror="x")]
    b.eye((243, 319), 17, ring="#8a8a7a")
    b.legs(leg, (380, 720), [(290, 815), (400, 850)], r=14, toe=76, thighc=gr, tr=44)
    return b.done2(.30, "Crested parakeet standing: green body, yellow face with a round orange cheek, raised pointed crest, grey hooked bill, grey flight feathers and a long teal tail.", ["budgie"])

@piece("hummingbird_at_flower")
def hummingbird_at_flower():
    # bill tip to tail 9 cm; the bird hovers, its bill in the bloom, the stem and a small foot carry both
    gr, teal, mag, wh, wing, dk, red, red2, leaf, stem = "#3c9a52", "#1f8c8c", "#a82068", "#eae6da", "#9a878c", "#4a4650", "#e2463a", "#c2302c", "#6f9a3c", "#5e8434"
    b = Bird2(850)
    b.base(gr, (395, 335, 180, 135), (540, 535, 390, 190, -48), (480, 485, 185), (435, 405, 135), (620, 630, 240, 115, -48))
    b.patch("belly", wh, [(465, 535, 300, 140, -55), (625, 670, 210, 80, -38)], .014)
    b.patch("flank", "#7ea044", [(550, 545, 200, 120, -55)], .024)
    b.patch("rump", teal, [(640, 575, 220, 110, -55)], .034)
    b.patch("throat", mag, [(390, 392, 185, 100, -38)], .044, head=True)
    b.mk("cheek", "#bfe0d0", [(405, 318), (430, 322), (455, 345)], [3, 7, 3], .02)
    for sg, s, root, mid, tip, w in ((1, "r", (540, 430), (720, 330), (915, 208), 150), (-1, "l", (510, 390), (590, 290), (685, 180), 115)):
        x = sg*.82
        b.coat += [F(f"{s}_arm", b.p(*root, x=x*.8), b.p(*mid, x=x*1.5), w/100, .17, wing, nrm=(sg, 0, 0), long=1.3),
                   F(f"{s}_hand", b.p((root[0]+mid[0])/2+20, (root[1]+mid[1])/2+20, x=x*1.25), b.p(*tip, x=x*2.0), w*.55/100, .15, wing, nrm=(sg, 0, 0), long=1.12),
                   T(f"{s}_edge", [(*b.p(root[0]-10, root[1]-25, x=x*.7), .24), (*b.p(mid[0]-25, mid[1]-35, x=x*1.5), .13), (*b.p(*tip, x=x*2.0), .06)], "#6c7a4c", .05)]
    for i, (tx, ty, x) in enumerate(((785, 778, .12), (720, 790, -.18), (690, 780, .34), (772, 745, -.34))):
        b.coat.append(T(f"tail{i}", [(*b.p(630, 640), .34), (*b.p((630+tx)/2+8, (640+ty)/2, x=x*.7), .22), (*b.p(tx, ty, x=x), .09)], dk if i % 3 else teal, .04))
    b.beak("upper", [(325, 312, 15), (240, 303, 8), (135, 318, 5.5)], "#2c282c")
    b.eye((386, 315), 17, ring="#1c3c2c")
    for sg in (1, -1):
        b.tube(f"foot{sg}", [(555, 620, 13, sg*30), (548, 650, 12, sg*34), (522, 652, 9, sg*34)], "#38302e", .02, "horn")
    # flower: the throat of the bloom takes the bill tip
    c = A(b.p(135, 318)); axis = unit((0, .50, -.87)); u = A((1, 0, 0)); v = np.cross(axis, u)
    fl = [T("tube", [(*(c-axis*1.25), .20), (*(c-axis*.55), .33), (*c, .48)], red2, .05)]
    for i in range(6):
        a = i*math.tau/6+.35; d = u*math.cos(a)+v*math.sin(a)
        nrm = unit(axis-d*.45)
        fl.append(T(f"petal{i}", [(*(c+d*.28), .24), (*(c+d*.68+axis*.30), .34), (*(c+d*1.06+axis*.33), .19)], red if i % 2 else "#ee5a48", .08))
    fl.append(B("throat", c+axis*.20, .42, red2, .05, mode="sub"))
    green = [T("stem", [(*(c-axis*1.2), .14), (*b.p(108, 620), .12), (*b.p(80, 720), .12), (*b.p(74, 838), .14)], stem, .03),
             T("leaf0", [(*b.p(94, 650), .09), (*b.p(62, 580, x=.25), .27), (*b.p(52, 512, x=.35), .07)], leaf, .02),
             T("leaf1", [(*b.p(80, 765), .09), (*b.p(135, 715, x=-.3), .30), (*b.p(188, 665, x=-.4), .07)], leaf, .02),
             T("sepal", [(*b.p(105, 640), .09), (*(c-axis*1.15+A((.2, 0, 0))), .22), (*(c-axis*.7+A((.32, 0, 0))), .08)], leaf, .03),
             cyl("foot", R(b.p(74, 838)), .95, .22, stem, round=.4)]
    pist = [T("style", [(*c, .07), (*(c+axis*1.2+A((.35, .1, 0))), .06), (*(c+axis*1.75+A((.45, .2, 0))), .07)], "#e8c048", 0)]
    return b.done2(.115, "Hummingbird hovering at a red trumpet flower, its long bill in the bloom: green back, magenta throat, white breast, raised mauve wings and a dark fanned tail.", [], extra=[("Flower", "flower", fl+pist, .6, False), ("Leaf", "leaf", green, .65, False)])

# ================================================================ fish
class Fish:
    """rows: (px, top py, bottom py, half width px) from nose to tail root. bend: how far (units) the tail swings to -x."""
    def __init__(s, gy, rows, c, bend=0, blend=.10, levels=3, b0=260, b1=880, wide=False):
        s.gy, s.rows, s.c, s.amp, s.b0, s.b1, s.wide = gy, rows, c, bend, b0, b1, False
        s.fins, s.over, s.teeth, s.eyes, s.cuts = [], [], [], [], []
        lv = lambda k: [0] if k == 1 else list(np.linspace(-1, 1, k))
        s.core = []
        for i, f in enumerate(lv(levels)):
            s.wide = False
            for j, g in enumerate((-1, 1) if wide else (0,)):
                pts = []
                for px, tp, bt, w in rows:
                    h, w_ = (bt-tp)/200, w/100; r = min(h, w_)
                    pts.append((s.bend(px)+g*max(0, w_-r), (s.gy-(tp+bt)/2)/100+f*(h-r), (483-px)/100, r*(1 if f == 0 else .94)))
                s.core.append(spl(f"body{i}{j}", pts, c, blend if (i or j) else 0))
    def bend(s, px):
        t = min(1.15, max(0, (px-s.b0)/(s.b1-s.b0))); return -s.amp*t*t
    def p(s, px, py, x=0): return (x+s.bend(px), (s.gy-py)/100, (483-px)/100)
    def zy(s, px, py): return ((483-px)/100, (s.gy-py)/100)
    def hit(s, px, py, sg=1):
        P, N = Hide(s.core).hits([side(sg)(*s.zy(px, py))]); return A(P[0]), A(N[0])
    def slab(s, n, px, py, h, l, a=0, c="#000000", x=8):
        "cutter seen from the side: box of height h and length l (pixels), front end raised by a degrees"
        return box(n, R(s.p(px, py)), R([x, h/100, l/100]), c, rotate=[-a, 0, 0])
    def oval(s, n, px, py, h, l, a=0, c="#000000", x=8):
        return ball(n, R(s.p(px, py)), R([x, h/100, l/100]), c, rotate=[-a, 0, 0])
    def patch(s, n, c, cutters, rise, blend=0): s.over.append(patches(n, s.core, cutters, c, rise, blend=blend))
    def under(s, c, line, rise=.012):
        "everything below the wavy line of (px, py) takes colour c"
        R_ = 3.0
        s.patch("under", c, [spl("wave", [(*s.p(px, py+R_*100), R_) for px, py in line], c)], rise)
    def fin(s, n, a, tip, b, t, c, bulge=.07, sag=.09, out=None):
        "fin in the middle plane: front root a, tip, rear root b in pixels"
        mid = (a[0]+b[0])/2
        slope = (s.bend(mid+10)-s.bend(mid-10))/.2
        V = lambda p: np.array([-(p[0]-mid)/100, (s.gy-p[1])/100])
        sh = blade(n, V(a), V(tip), V(b), t, c, bulge, sag)
        g = grp(n, [sh], at=R((s.bend(mid), 0, (483-mid)/100)), rotate=[0, round(-math.degrees(math.atan(slope)), 3), 0])
        (s.fins if out is None else out).append(g); return g
    def pair(s, n, root_px, root_py, x, ax, tip, rear, splay, t, c, bulge=.07, sag=.08):
        "paired fin: root point, half distance from the middle x (units), tip and rear root relative to the front root in pixels (back, down), splay in degrees out from the flank"
        cs_ = math.cos(math.radians(splay))
        P_ = np.array([-tip[0]/100, tip[1]/100/max(.35, cs_)]); Bq = np.array([-rear[0]/100, rear[1]/100])
        sh = blade(n+"_b", np.array([0., 0]), P_, Bq, t, c, bulge, sag)
        g = grp(n+"_at", [sh], at=R((x, (s.gy-root_py)/100, (483-root_px)/100)), rotate=[0, 0, -(180-splay)])
        s.fins.append(grp(n+"_bent", [grp(n, [g], mirror="x")], at=R((s.bend(root_px+20), 0, 0))))
    def eye(s, px, py, r, iris="#14171a", white=None, rim=None):
        P, N = s.hit(px, py); r_ = r/100; n = unit(N+A((0, 0, .15))); q = P-n*r_*.35
        k = dict(mirror="x")
        if rim: s.eyes_rim = [B("rim", q-n*r_*.30, 2*r_*1.45, rim, **k)]; s.over += s.eyes_rim
        if white: s.eyes += [B("ball", q, 2*r_, white, **k), B("pupil", q+n*r_*.66, r_*1.15, iris, **k)]
        else: s.eyes.append(B("ball", q, 2*r_, iris, **k))
        s.eyes.append(B("glint", q+n*r_*1.14+A((0, r_*.34, 0)), r_*.34, "#f2f5f4", **k))
    def line(s, n, pts, w, c, deep=None, to="cuts"):
        "groove through pixel points, on both flanks"
        getattr(s, to).append(groove(n, Hide(s.core), side(1), [s.zy(*p) for p in pts], w/100, c, deep=deep, mirror="x"))
    def tooth(s, n, px, py, h, up=False, c="#f4f0e4", out=.02):
        P, N = s.hit(px, py)
        s.teeth.append(box(n, R(P+N*out), R([h*.62/100, h/100, h*.55/100]), c, cone=.85, rotate=[0 if up else 180, 0, 0], mirror="x"))
    def mouth_teeth(s, pts, h, m=6):
        "teeth along both edges of a mouth line"
        pts = np.array(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        for i, q in enumerate(np.linspace(l[-1]*.08, l[-1]*.82, m)):
            px, py = np.interp(q, l, pts[:, 0]), np.interp(q, l, pts[:, 1])
            s.tooth(f"tu{i}", px, py-h*.25, h); s.tooth(f"tl{i}", px+h*.5, py+h*.55, h*.75, up=True)
    def spots(s, n, c, pts, r):
        "small dark or pale dots lying in the skin (pixels)"
        H = Hide(s.core)
        for sg, m in ((1, "r"), (-1, "l")):
            P, N = H.hits([side(sg)(*s.zy(*p)) for p in pts])
            for i, (p, q) in enumerate(zip(P, N)):
                rr = r[i % len(r)] if isinstance(r, (list, tuple)) else r
                s.over.append(ball(f"{n}{m}{i}", R(p-q*(rr/100*.55-.015)), R([rr*2/100]*3), c))
    def done(s, length, about, aka, head=(150, 420, 120), span=2, setting=("harbour",), flesh=.10):
        coat = [*s.core, *s.over, *s.fins, *s.cuts]
        layers = [("Fish", "fish", inflate(s.core if s.wide else [s.core[len(s.core)//2]], -flesh, "#d98c80"), .6, False), ("Skin", "skin", coat, .42, True), ("Eyes", "obsidian", s.eyes, .1, False)]
        if s.teeth: layers.append(("Bone_teeth", "bone", s.teeth, .35, False))
        lo, hi = bounds(solid([*s.core, *[x for x in s.over if x["name"].startswith(("film", "lyre"))], *s.fins])); k = length/(hi[span]-lo[span])
        off = A((-(lo[0]+hi[0])/2, -lo[1], -(lo[2]+hi[2])/2))
        out = [layer(n, m, [grp(n, [grp("m", sh, at=R(off))], size=round(float(k), 6))], rough=ro, hollow=h) for n, m, sh, ro, h in layers]
        at = A(s.p(head[0], head[1]))+off
        return about, out, {**({"aka": aka} if aka else {}), "setting": list(setting), "sockets": {"head": {"takes": "head", "at": R(at*k), "size": round(float(head[2]/100*k), 4)}}}

def blade(n, A_, P_, B_, t, c, bulge=.05, sag=.06):
    "fin in the plane x = 0: front root, tip, rear root as (z, y); t thick to each side, bulging front edge, hollow rear edge"
    A_, P_, B_ = np.array(A_, float), np.array(P_, float), np.array(B_, float); m = (A_+B_)/2; ln = np.linalg.norm(P_-m)
    def out(a, b, other):
        e = b-a; nr = np.array([-e[1], e[0]])/np.linalg.norm(e); return nr if nr@(other-(a+b)/2) < 0 else -nr
    nf = out(A_, P_, B_); inward = (m-P_)/ln
    q_ = np.array([-inward[1], inward[0]])*t*.8
    pts = [A_, P_+q_+inward*t*.6, P_-q_+inward*t*.6, B_, A_+inward*.14*ln, B_+inward*.14*ln]+[A_+(P_-A_)*u+nf*bulge*ln*4*u*(1-u) for u in (.25, .5, .75)]
    pts = sorted(set((round(float(q[0]), 4), round(float(q[1]), 4)) for q in pts))
    cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def chain(ps):
        h = []
        for q in ps:
            while len(h) > 1 and cr(h[-2], h[-1], q) <= 0: h.pop()
            h.append(q)
        return h[:-1]
    hull = chain(pts)+chain(pts[::-1])
    kids = [grp("web", [poly("p", hull, -t, t, c, soft=t*.5)], rotate=[0, -90, 0])]
    if sag > .005:
        nr = out(P_, B_, A_); l = np.linalg.norm(B_-P_); s_ = sag*ln; r_ = (l*l/4+s_*s_)/(2*s_); ce = (P_+B_)/2+nr*(r_-s_)
        kids.append({"name": "hollow_edge", "brush": "cylinder", "at": R([0, ce[1], ce[0]]), "size": R([2*r_, 8*t, 2*r_]), "axis": "x", "color": c, "round": 0, "mode": "sub", "blend": t*.25})
    return grp(n, kids)

# ---------------------------------------------------------------- sharks
def shark_fins(f, c, c2, dorsal, pect, pelvic, d2, anal, up, low, t=.10, x=.55, splay=42):
    f.fin("dorsal", *dorsal, t, c, .08, .12)
    (rx, ry), tip, rear = pect
    f.pair("pect", rx, ry, x, 0, (tip[0]-rx, tip[1]-ry), (rear[0]-rx, rear[1]-ry), splay, t*.85, c2, .08, .08)
    (rx, ry), tip, rear = pelvic
    f.pair("pelv", rx, ry, x*.45, 0, (tip[0]-rx, tip[1]-ry), (rear[0]-rx, rear[1]-ry), 30, t*.65, c2)
    f.fin("dorsal2", *d2, t*.6, c); f.fin("anal", *anal, t*.6, c)
    f.fin("tail_up", *up, t*.9, c, .08, .05); f.fin("tail_low", *low, t*.85, c, .07, .05)

def gills(f, x0, y0, y1, c, step=19, m=5, w=4.5):
    for i in range(m):
        x = x0+i*step
        f.line(f"gill{i}", [(x-8, y0+i*3), (x+8, (y0+y1)/2), (x-6, y1-i*2)], w, c, deep=.075)

@piece("great_white_shark")
def great_white_shark():
    # 4.5 m: heavy spindle, pointed snout, tail lobes nearly equal, white belly with a ragged line
    g, g2, wh, dk = "#8aa2b8", "#7e96ac", "#eeeee8", "#3c4a58"
    f = Fish(690, [(68, 460, 478, 9), (110, 437, 510, 34), (165, 414, 548, 62), (240, 390, 576, 84), (340, 365, 604, 94), (440, 360, 607, 90), (540, 376, 590, 78), (640, 414, 562, 52), (730, 444, 520, 30), (805, 458, 496, 16), (840, 464, 492, 12)], g, bend=.55, levels=2)
    f.under(wh, [(40, 470), (120, 478), (190, 498), (270, 505), (350, 535), (430, 562), (520, 545), (620, 515), (710, 505), (800, 492), (880, 480)])
    shark_fins(f, g, g2, ((432, 372), (548, 238), (570, 384)), ((410, 540), (665, 690), (505, 548)), ((655, 558), (714, 590), (708, 545)),
               ((722, 446), (757, 408), (766, 452)), ((728, 516), (763, 545), (767, 508)), ((790, 466), (940, 305), (866, 488)), ((792, 488), (894, 610), (866, 476)), t=.11, x=.66)
    gills(f, 352, 430, 545, dk)
    mouth = [(148, 528), (185, 535), (220, 524), (258, 512)]
    f.line("mouth", mouth, 10, "#7c3038", deep=.16)
    f.mouth_teeth(mouth, 17, 7)
    f.line("nostril", [(118, 478), (128, 486), (138, 488)], 4.5, dk)
    f.eye(198, 463, 13, rim=g2)
    return f.done(4.5, "Great white shark swimming: heavy spindle body, pointed snout, grey back and white belly, tall triangular back fin, long pectorals, crescent tail, five gill slits and a toothed mouth.", [], head=(190, 430, 130), flesh=.12)

@piece("hammerhead_shark")
def hammerhead_shark():
    # 3.8 m: flat wide hammer with the eyes at its ends, very tall back fin
    g, g2, wh, dk = "#a6a2aa", "#96929c", "#e8e6e1", "#47444c"
    f = Fish(690, [(130, 444, 484, 28), (190, 425, 515, 46), (260, 405, 565, 66), (340, 380, 595, 82), (440, 362, 605, 85), (540, 385, 590, 72), (630, 420, 560, 50), (720, 455, 530, 28), (790, 476, 512, 15), (830, 484, 506, 11)], g, bend=.55, levels=2)
    f.under(wh, [(60, 488), (180, 484), (280, 500), (360, 540), (450, 565), (540, 545), (640, 530), (730, 515), (850, 500)])
    y = (690-462)/100; z = (483-135)/100
    hw = [(1.65, z-.30, .10), (1.40, z-.08, .19), (.80, z+.02, .22), (0, z+.08, .30)]
    pts = [(x, y, zz, r) for x, zz, r in hw]+[(-x, y, zz, r) for x, zz, r in hw[::-1][1:]]
    back = [(x, y, zz-.36, r*.85) for x, y, zz, r in pts]
    ham = grp("hammer", [spl("front", pts, g), spl("rear", [(x*.82, yy, zz, r) for x, yy, zz, r in back], g, .18), box("thin", [0, y, z-.2], [4.2, .34, 1.8], g, mode="intersect", blend=.14, round=.5)], blend=.22)
    f.over.append(ham)
    f.over.append(grp("chin", [spl("chin_w", [(x*.94, y-.19, zz-.16, r*.55) for x, yy, zz, r in pts], wh)], blend=0))
    shark_fins(f, g, g2, ((448, 372), (558, 222), (580, 390)), ((462, 560), (672, 688), (535, 550)), ((648, 562), (700, 596), (695, 550)),
               ((712, 456), (744, 420), (750, 466)), ((702, 512), (746, 562), (752, 508)), ((778, 482), (924, 318), (858, 506)), ((780, 506), (850, 630), (856, 494)), t=.11, x=.62)
    gills(f, 392, 455, 560, dk, step=17, w=4)
    f.line("mouth", [(205, 522), (245, 512), (280, 514), (312, 528)], 7, "#5a3438", deep=.10)
    for sg in (1,):
        e = A((1.66, y, z-.28))
        f.over.append(B("eyebase", e, (.34, .36, .40), g, .06, mirror="x"))
        f.eyes += [B("eye", e+A((.11, 0, .02)), (.20, .25, .25), "#d8d6c8", mirror="x"), B("pupil", e+A((.19, 0, .03)), (.09, .15, .15), "#121214", mirror="x"),
                   B("glint", e+A((.23, .05, .05)), .045, "#f4f6f4", mirror="x")]
    f.over.append(B("nare", (1.05, y, z+.21), (.16, .07, .07), dk, mirror="x"))
    return f.done(3.8, "Hammerhead shark swimming: wide flat hammer-shaped head with an eye and nostril at each end, grey back and white belly, very tall curved back fin and a long upper tail lobe.", ["hammerhead"], head=(180, 430, 130), flesh=.12)

@piece("tiger_shark")
def tiger_shark():
    # 4 m: blunt square snout, dark upright stripes on the back
    g, g2, wh, dk, st = "#a6a4a2", "#989694", "#f0efe9", "#50525a", "#60626a"
    f = Fish(640, [(84, 440, 476, 38), (103, 430, 494, 58), (150, 413, 522, 70), (240, 375, 553, 74), (340, 350, 570, 80), (440, 338, 572, 78), (540, 358, 555, 66), (640, 385, 525, 45), (730, 412, 485, 24), (795, 430, 466, 14), (820, 434, 462, 11)], g, bend=.55, levels=2)
    f.under(wh, [(40, 462), (130, 470), (220, 476), (300, 492), (370, 516), (450, 525), (540, 505), (640, 482), (730, 468), (870, 455)])
    bars = []
    for i, (px, top, bot, w) in enumerate(((330, 355, 420, 12), (368, 350, 440, 17), (405, 345, 455, 13), (440, 340, 472, 19), (478, 345, 450, 13), (512, 352, 482, 20), (548, 362, 470, 13),
                                           (580, 370, 478, 18), (612, 378, 458, 12), (645, 388, 466, 15), (680, 398, 450, 10), (710, 408, 450, 11), (738, 415, 445, 8))):
        bars.append(f.oval(f"bar{i}", px+(i % 2)*3, (top+bot)/2-22, (bot-top)+55, w*1.25, 8 if i % 2 else 12))
    f.patch("stripes", st, bars, .022)
    shark_fins(f, g, g2, ((420, 348), (525, 232), (550, 364)), ((398, 515), (624, 634), (482, 522)), ((630, 526), (686, 540), (678, 508)),
               ((690, 402), (727, 375), (732, 412)), ((706, 488), (738, 504), (740, 478)), ((766, 434), (906, 286), (842, 460)), ((768, 458), (858, 560), (842, 446)), t=.10, x=.58)
    gills(f, 352, 425, 525, dk, step=18, w=4)
    mouth = [(154, 503), (185, 498), (222, 496), (258, 512)]
    f.line("mouth", mouth, 8, "#7c3038", deep=.12)
    f.mouth_teeth(mouth, 13, 6)
    f.line("nostril", [(112, 462), (122, 468), (134, 468)], 4, dk)
    f.eye(208, 449, 13, rim=g2)
    return f.done(4.0, "Tiger shark swimming: blunt square snout, grey back marked with upright dark stripes, white belly, small toothed mouth and a long upper tail lobe.", [], head=(195, 418, 130), flesh=.12)

@piece("bull_shark")
def bull_shark():
    # 2.6 m: stout, short round snout, small eyes, plain grey
    g, g2, wh, dk = "#a6b0b6", "#96a0a8", "#eceae4", "#454d55"
    f = Fish(640, [(76, 446, 472, 20), (96, 430, 500, 52), (140, 407, 530, 78), (220, 372, 562, 98), (320, 340, 580, 110), (420, 325, 580, 110), (520, 348, 560, 90), (620, 385, 530, 60), (720, 418, 492, 28), (800, 431, 466, 15), (822, 435, 462, 12)], g, bend=.5, levels=2)
    f.under(wh, [(30, 462), (130, 470), (220, 480), (300, 502), (380, 532), (460, 535), (560, 505), (650, 490), (740, 470), (870, 455)])
    shark_fins(f, g, g2, ((420, 335), (526, 212), (550, 352)), ((398, 520), (624, 636), (486, 528)), ((630, 530), (690, 544), (680, 508)),
               ((690, 402), (727, 372), (732, 412)), ((706, 492), (738, 504), (740, 478)), ((766, 434), (912, 278), (844, 462)), ((768, 460), (850, 562), (842, 446)), t=.11, x=.75)
    gills(f, 350, 425, 528, dk, step=19, w=4.5)
    mouth = [(150, 512), (185, 502), (220, 500), (254, 516)]
    f.line("mouth", mouth, 8, "#7c3038", deep=.12)
    f.mouth_teeth(mouth, 13, 5)
    f.line("nostril", [(112, 462), (122, 470), (136, 470)], 4, dk)
    f.eye(202, 449, 10, rim=g2)
    return f.done(2.6, "Bull shark swimming: stout deep body, short round snout, small eyes, plain grey back and white belly with a broad first back fin.", [], head=(190, 418, 140), flesh=.12)

@piece("whale_shark")
def whale_shark():
    # 9.5 m: huge, flat wide head with the mouth across the front, ridges along the back, white spots in rows
    g, g2, wh, dk, sp = "#5a7896", "#516e8c", "#d3dade", "#1d2730", "#e4ecf0"
    f = Fish(645, [(88, 465, 522, 100), (115, 450, 540, 118), (175, 418, 572, 122), (260, 377, 595, 116), (350, 342, 598, 108), (450, 336, 586, 96), (550, 356, 552, 76), (650, 376, 512, 52), (750, 400, 458, 28), (800, 410, 442, 17), (822, 414, 438, 12)], g, bend=.6, blend=.14, levels=2, wide=True)
    f.under(wh, [(30, 505), (150, 516), (250, 528), (330, 552), (420, 556), (500, 540), (600, 500), (700, 470), (870, 440)])
    shark_fins(f, g, g2, ((530, 344), (628, 250), (648, 368)), ((455, 535), (690, 642), (530, 524)), ((612, 518), (670, 540), (668, 494)),
               ((704, 390), (735, 354), (738, 398)), ((708, 465), (744, 494), (742, 452)), ((766, 412), (902, 242), (846, 436)), ((768, 434), (856, 548), (846, 420)), t=.13, x=.92)
    # spots: rods through the body in staggered rows, only where they pass the skin above the belly
    def grid(n, px0, px1, py0, py1, dx, dy, r, shift):
        ny, nz = int((py1-py0)/dy)+1, int((px1-px0)/dx)+1
        return grp(n, [box("dot", [0, 0, 0], R([8, r*2/100, r*2.3/100]), sp, round=1)], at=R((0, (645-(py0+py1)/2-shift*dy/2)/100, (483-(px0+px1)/2-shift*dx/2)/100)), repeat=lin(1, ny, nz, 0, dy/100, dx/100))
    top = [box("rod", [0, 0, 0], [.13, 3.2, .15], sp, round=1)]
    f.patch("spots", sp, [grid("a", 290, 760, 356, 500, 50, 40, 8, 0), grid("b", 290, 760, 356, 500, 50, 40, 6, 1), grp("t", top, at=R((0, (645-300)/100, (483-280)/100)), repeat=lin(5, 1, 9, .40, 0, .40))], .025)
    for i, pts in enumerate((((300, 375), (430, 362), (560, 388), (680, 420), (790, 428)), ((330, 418), (450, 408), (580, 424), (700, 436), (790, 432)), ((250, 385), (350, 350), (450, 338), (560, 362), (680, 388)))):
        for sg, m in ((1, "r"), (-1, "l")):
            P, N = Hide(f.core).hits([side(sg)(*f.zy(*p)) for p in pts])
            f.over.append(spl(f"ridge{i}{m}", [(*(p+q*.01), r) for p, q, r in zip(P, N, (.02, .055, .06, .055, .02))], g2, .04))
    for j, (px, py) in enumerate(((600, 285), (615, 315), (580, 320), (625, 345), (868, 290), (848, 325), (820, 370), (835, 495))):
        f.over += [B(f"findot{j}{m}", f.p(px, py, x=sg*.085), (.09, .11, .11), sp) for sg, m in ((1, "r"), (-1, "l"))]
    # the mouth: a wide flat slot across the front, with a pale lower lip
    zf = (483-88)/100; ym = (645-508)/100
    f.cuts.append(ball("mouth", R((0, ym, zf+.55)), [2.55, .34, 2.3], dk, mode="sub", blend=.04))
    f.cuts.append(spl("lip", [(.98, ym-.19, zf-.42, .06), (.72, ym-.22, zf+.02, .085), (0, ym-.23, zf+.20, .10), (-.72, ym-.22, zf+.02, .085), (-.98, ym-.19, zf-.42, .06)], wh, .05))
    gills(f, 392, 430, 545, "#22303e", step=20, w=4.5)
    f.eye(283, 515, 14, rim="#a9b6c0")
    return f.done(9.5, "Whale shark swimming: huge blue-grey body with a flat wide head and a broad mouth across the front, rows of white spots, ridges along the back, white belly.", [], head=(200, 440, 200), flesh=.16)

# ---------------------------------------------------------------- manta
@piece("manta_ray")
def manta_ray():
    # 4.5 m across: wide curved wings with up-swept pointed tips, two head lobes round a wide mouth, long thin tail
    bk, bk2, wh, dk = "#4d6084", "#3f5070", "#eef1f4", "#171d28"
    Y = 1.0
    def wing(c, up=0, cut=0):
        r = 4.2; x0 = .25; y0 = Y-.13+r
        def disc(n, cx, cz, rr, mode="intersect", bl=.08): return cyl(n, R([cx, Y, cz]), rr-cut if mode == "intersect" else rr+cut, 4, c, mode=mode, blend=bl, round=0)
        def arc(p, q, sag, toward):
            p, q = np.array(p, float), np.array(q, float); e = q-p; l = np.linalg.norm(e); R_ = (l*l/4+sag*sag)/(2*sag); nr = np.array([e[1], -e[0]])/l
            nr = nr if nr@(np.array(toward)-(p+q)/2) > 0 else -nr; m = (p+q)/2+nr*(R_-sag); return m, R_
        tip = (2.40, -.55)
        m1, r1 = arc((0, 1.05), tip, .26, (0, -.4))                    # front edge, bulging forward
        m2, r2 = arc((.05, -1.05), tip, .36, (4.0, -3.0))              # rear edge, hollow
        return [cyl("under", R([x0, y0+up*.0, 0]), r+up*0, 6, c, axis="z", round=0),
                cyl("upper", R([x0+.075, y0+.06-up, 0]), r-.27, 7, c, axis="z", mode="sub", round=0, blend=.02),
                disc("front", m1[0], m1[1], r1), disc("rear", m2[0], m2[1], r2, "sub", .05),
                box("tipcut", [3.2+2.36, Y, 0], [6.4, 8, 8], c, mode="sub"), box("inner", [2.0, Y, -.0], [4.0, 3, 2.2], c, mode="intersect", blend=.03)]
    wings = [grp("wing", wing(bk), mirror="x", blend=.14)]
    hump = [ball("body", [0, Y+.04, -.05], [1.30, .56, 2.05], bk), ball("head", [0, Y+.02, .60], [1.12, .44, 1.05], bk, blend=.16), ball("rear", [0, Y+.03, -.75], [.55, .34, 1.0], bk, blend=.14)]
    lobes = [spl("lobe", [(.45, Y, .80, .17), (.56, Y-.04, 1.20, .13), (.54, Y-.20, 1.52, .095), (.40, Y-.36, 1.60, .065)], bk, .08, mirror="x")]
    body = [*hump, *wings, *lobes]
    mouth = [ball("mouth", [0, Y-.03, 1.13], [.78, .20, .55], dk, mode="sub", blend=.03)]
    tail = [spl("tail", [(0, Y+.08, -1.05, .085), (0, Y+.12, -1.55, .052), (.08, Y+.26, -2.20, .040), (.20, Y+.45, -2.85, .030)], bk2, .05),
            grp("dorsal", [blade("d", (-.62, Y+.14), (-1.08, Y+.58), (-1.02, Y+.12), .045, bk2, .10, .12)])]
    # pale shoulder marks lying in the back, pale belly
    shoulder = patches("shoulder", hump[:2], [ball("s", [.38, Y+.40, .25], [.56, .8, 1.05], wh, rotate=[0, 35, 0], mirror="x"), ball("s2", [.68, Y+.40, -.10], [.80, .8, .40], wh, rotate=[0, -12, 0], mirror="x")], wh, .012, blend=0)
    belly = patches("belly", hump, [box("low", [0, Y-.55, 0], [6, .96, 6], wh)], wh, .010, blend=0)
    wing_belly = grp("wing_belly", [grp("w", wing(wh, up=.0), mirror="x"), grp("lowhalf", [cyl("o", R([.25, Y-.13+4.2, 0]), 4.22, 6, wh, axis="z", round=0), cyl("i", R([.25, Y-.13+4.2, 0]), 4.14, 7, wh, axis="z", mode="sub", round=0)], mode="intersect")]) if False else None
    gill = [spl(f"gill{i}", [(.16, Y-.215, .42-.17*i, .022), (.30, Y-.215, .39-.17*i, .030), (.44, Y-.185, .40-.17*i, .022)], "#8e98a4", 0, mode="sub", mirror="x") for i in range(5)]
    eyes = [B("eyebase", (.55, Y+.02, .82), (.22, .20, .24), bk, .05, mirror="x")]
    ball_ = [B("eye", (.66, Y+.02, .84), .13, "#e6e8e6", mirror="x"), B("pupil", (.705, Y+.02, .86), .09, "#10131a", mirror="x"), B("glint", (.745, Y+.055, .88), .030, "#f4f6f4", mirror="x")]
    coat = [*body, shoulder, belly, *tail, *eyes, *mouth, *gill]
    layers = [("Fish", "fish", inflate(hump, -.10, "#d98c80"), .6, False), ("Skin", "skin", coat, .38, True), ("Eyes", "obsidian", ball_, .1, False)]
    k = 4.5/4.72; off = A((0, -(Y-.45), .5))
    out = [layer(n, m, [grp(n, [grp("m", sh, at=R(off))], size=round(k, 5))], rough=ro, hollow=h) for n, m, sh, ro, h in layers]
    return "Manta ray gliding: very wide curved wings with up-swept pointed tips, two curled head lobes round a broad mouth, pale shoulder marks, small back fin and a long thin tail.", out, {"setting": ["harbour"], "sockets": {"head": {"takes": "head", "at": R((A((0, Y+.28, .75))+off)*k), "size": .8}}}

# ---------------------------------------------------------------- reef and river fish
def rays(f, n, centre, tips, c, x, r=3.5):
    "a few ray grooves on a flat fin: from centre to each tip (pixels), on the faces x units out"
    for i, tp in enumerate(tips):
        f.fins += [rod(f"{n}{i}{m}", f.p(*centre, x=sg*x), f.p(*tp, x=sg*x), r/100, c, round_=1, mode="sub") for sg, m in ((1, "r"), (-1, "l"))]

@piece("clownfish")
def clownfish():
    # 10 cm: deep orange body, three white bands edged black, rounded fins with black and pale rims
    og, og2, wh, bk, rim = "#f0801e", "#e06a14", "#f4f3ee", "#1d1a1c", "#c4c6c8"
    f = Fish(692, [(112, 446, 478, 18), (130, 405, 505, 42), (165, 362, 535, 62), (225, 322, 562, 82), (320, 284, 588, 95), (420, 280, 590, 94), (520, 298, 586, 80), (610, 350, 560, 58), (670, 395, 515, 34), (730, 402, 508, 26)], og, bend=.30, levels=4, b0=450, b1=860)
    bands = [[(195, 295), (275, 385), (285, 460), (232, 575)], [(522, 260), (480, 370), (487, 470), (500, 610)], [(695, 370), (690, 450), (698, 540)]]
    widths = (70, 82, 48)
    for n, c, extra, rise in (("k", bk, 24, .016), ("w", wh, 0, .032)):
        cut = []
        for j, (pts, w) in enumerate(zip(bands, widths)):
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
                L = math.hypot(x1-x0, y1-y0); a = math.degrees(math.atan2(x1-x0, y1-y0))
                cut.append(box(f"{n}{j}{i}", R(f.p((x0+x1)/2, (y0+y1)/2)), R([8, L/100+.14, (w+extra)/100]), c, rotate=[a, 0, 0], round=0))
        f.patch("band_"+n, c, cut, rise)
    def fin3(n, px, py, h, l, a, t, x=0, out=(8, 0), ray=None):
        "three nested ovals: pale rim, black rim, orange face"
        for i, (c, grow, th, shift) in enumerate(((rim, 1.0, .60, 1.0), (bk, .90, .82, .62), (og, .74, 1.0, 0))):
            f.fins.append(flat(f"{n}{i}", f.p(px+out[0]*shift, py+out[1]*shift, x=x), t*th, h*grow/100, l*grow/100, c, rx=-a, rnd=.55, **({"mirror": "x"} if x else {})))
    fin3("tail", 782, 450, 210, 170, 0, .17, out=(14, 0))
    fin3("soft_d", 598, 340, 125, 190, -28, .17, out=(8, -16))
    fin3("anal", 590, 555, 105, 180, 22, .17, out=(8, 14))
    for i, a in enumerate((-58, -20, 18, 52)):
        f.fins += [rod(f"ray{i}{sg+1}", f.p(712, 450, x=sg*.09), f.p(712+125*math.cos(math.radians(a)), 450+105*math.sin(math.radians(a)), x=sg*.09), .045, og2, round_=1, mode="sub") for sg in (1, -1)]
    f.fins.append(flat("spiny", f.p(400, 285), .15, .95, 1.55, og, rx=10, rnd=.3))
    for i, (px, py) in enumerate(((350, 232), (380, 220), (410, 222), (440, 236), (464, 255))):
        f.fins.append(rod(f"spine{i}", f.p(px+18, py+55), f.p(px, py), .075, og2, round_=1))
    for sg in (1, -1):
        x = sg*1.02
        for i, (c, grow, th, dx) in enumerate(((bk, 1.0, .12, 14), (og, .80, .17, -4))):
            f.fins.append(flat(f"pec{sg}{i}", f.p(410+dx, 488, x=x), th, 1.38*grow, 1.38*grow, c, rx=8, rnd=.5))
        f.fins.append(T(f"pec_root{sg}", [(sg*.72, (692-495)/100, (483-345)/100, .22), (x, (692-490)/100, (483-385)/100, .10)], og, .05))
        for i, a in enumerate((-35, 0, 35)):
            f.fins.append(rod(f"pray{sg}{i}", f.p(350, 490, x=x+sg*.10), f.p(350+105*math.cos(math.radians(a)), 490+105*math.sin(math.radians(a)), x=x+sg*.10), .035, og2, round_=1, mode="sub"))
        for i, (c, grow, th, dx) in enumerate(((bk, 1.0, .12, 16), (og, .80, .17, -3))):
            f.fins.append(flat(f"pel{sg}{i}", f.p(382+dx, 622+dx*.9, x=sg*.32), th, .78*grow, 1.55*grow, c, rx=38, rnd=.6))
    f.line("mouth", [(106, 462), (135, 464), (158, 478), (172, 486)], 5, "#8a3410", deep=.08)
    f.line("gillline", [(318, 470), (350, 505), (330, 545)], 3.5, og2, deep=.04)
    f.eye(204, 405, 22, rim="#e2561a")
    return f.done(.10, "Clownfish swimming: bright orange with three white bands edged in black, rounded fins rimmed black and pale, small mouth.", ["nemo"], head=(190, 360, 130), flesh=.10)

@piece("angelfish")
def angelfish():
    # 13.5 cm tall: flat diamond body, very tall pointed back and anal fins, long thread feelers, dark upright bands
    si, si2, ye, dk, fin, fin2 = "#cfd3d1", "#aab4bc", "#d9c478", "#4e4038", "#b8bfc4", "#8f9cab"
    f = Fish(830, [(180, 424, 440, 9), (215, 388, 472, 22), (260, 345, 522, 34), (320, 292, 578, 42), (390, 263, 598, 46), (460, 268, 610, 44), (530, 312, 578, 36), (575, 378, 488, 22), (625, 395, 468, 13)], si, bend=.20, levels=5, blend=.20, b0=420, b1=800)
    f.patch("yellow", ye, [f.oval("top", 390, 250, 190, 440, 0)], .012)
    f.patch("bands", dk, [f.slab("b0", 268, 420, 420, 30, c=dk), f.slab("b1", 392, 420, 420, 30), f.slab("b3", 512, 420, 420, 40), f.slab("b4", 622, 430, 300, 25), f.slab("b2", 446, 420, 420, 12)], .026)
    f.fin("dorsal", (325, 305), (668, 62), (592, 390), .10, fin, .05, .16)
    f.fin("dorsal_front", (330, 298), (600, 112), (500, 305), .12, "#b9a878", .05, .04)
    f.fin("anal", (440, 590), (730, 805), (590, 455), .10, fin2, .10, .13)
    f.fin("anal_front", (440, 585), (540, 715), (545, 540), .12, fin, .05, .05)
    f.fin("tail_up", (605, 402), (806, 306), (708, 455), .09, fin, .06, .09)
    f.fin("tail_low", (605, 462), (798, 566), (708, 415), .09, fin, .06, .09)
    f.fins.append(flat("tail_mid", f.p(668, 433, x=0), .16, 1.15, 1.35, fin, rnd=.4))
    for i, (tp, a) in enumerate((((800, 345), 0), ((735, 390), 0), ((745, 460), 0), ((790, 540), 0))):
        rays(f, f"tray{i}", (625, 435), [tp], "#8c959e", .10)
    rays(f, "dray", (500, 340), [(655, 75), (598, 170), (590, 260)], "#77818c", .12)
    rays(f, "aray", (525, 530), [(715, 795), (610, 700), (590, 610)], "#68727f", .12)
    for sg, pts in ((1, [(318, 570), (338, 660), (395, 750), (488, 825)]), (-1, [(345, 578), (385, 665), (450, 745), (548, 788)])):
        f.fins.append(T(f"thread{sg}", [(*f.p(px, py, x=sg*x), r) for (px, py), x, r in zip(pts, (.26, .38, .46, .50), (.13, .095, .07, .055))], "#c6ccd2", .02))
        f.fins.append(flat(f"pect{sg}", f.p(400, 500, x=sg*.55), .09, .50, 1.05, "#d9c26a", rx=20, rnd=.6))
        f.fins.append(T(f"proot{sg}", [(sg*.34, (830-480)/100, (483-352)/100, .10), (sg*.55, (830-497)/100, (483-385)/100, .07)], "#d9c26a", .03))
    f.line("mouth", [(178, 432), (200, 442), (225, 462)], 4, dk, deep=.07)
    f.line("gillline", [(318, 402), (346, 455), (318, 505), (262, 515)], 4, "#6a7480", deep=.05)
    f.eye(261, 418, 21, rim="#c9a838", white="#8a6a20")
    return f.done(.11, "Angelfish: flat diamond-shaped silver body with dark upright bands, very tall pointed back and belly fins, forked trailing tail and two long thread feelers.", [], head=(262, 385, 120), flesh=.08)

def river_fish(f, fin, fin_dk, tail, tail_low, dorsal):
    f.fin("dorsal", *dorsal, .09, fin_dk, .05, .03)
    f.fin("adipose", (682, 388), (722, 366), (724, 396), .08, fin_dk, .15, .02)
    f.fin("tail_up", *tail, .09, fin_dk, .06, .03); f.fin("tail_low", *tail_low, .09, fin_dk, .06, .03)
    rays(f, "dray", (545, 355), [(525, 284), (490, 298), (458, 325)], "#4e4e48", .09, 3)
    rays(f, "tray", (805, 440), [(878, 335), (872, 390), (868, 440), (872, 495), (874, 540)], "#4e4e48", .09, 3)

@piece("salmon")
def salmon():
    # 80 cm: silver fish, blue-grey back, hooked lower jaw, small black spots above, shallow forked tail
    si, back, wh, fin, dk = "#bccad6", "#566e86", "#eeefea", "#77828c", "#20262c"
    f = Fish(620, [(103, 424, 448, 10), (130, 416, 476, 26), (180, 394, 506, 43), (250, 364, 538, 56), (350, 340, 555, 63), (450, 334, 558, 62), (560, 350, 545, 54), (650, 374, 516, 40), (730, 395, 486, 26), (790, 398, 482, 17), (820, 398, 485, 13)], si, bend=.40)
    f.patch("back", back, [spl("w", [(*f.p(px, py-300), 3.0) for px, py in ((60, 405), (200, 402), (350, 380), (500, 384), (650, 405), (780, 420), (880, 425))], back)], .012)
    f.patch("belly", wh, [spl("w", [(*f.p(px, py+300), 3.0) for px, py in ((60, 500), (200, 490), (350, 505), (500, 510), (650, 482), (780, 468), (880, 470))], wh)], .020)
    river_fish(f, fin, fin, ((786, 404), (892, 320), (840, 444)), ((786, 478), (890, 558), (840, 436)), ((440, 340), (536, 272), (576, 346)))
    f.pair("pect", 292, 500, .56, 0, (100, 30), (22, 24), 48, .07, "#8a8c8c", .08, .04)
    f.pair("pelv", 486, 550, .30, 0, (76, 56), (52, -4), 30, .07, "#c0bcb4", .08, .04)
    f.fin("anal", (625, 525), (698, 572), (722, 488), .08, "#9aa4ac", .05, .06)
    # hooked jaw: the upper lip droops a little, the lower one curls up at the chin
    f.over.append(spl("upper_lip", [(*f.p(102, 436), .09), (*f.p(120, 446), .08), (*f.p(150, 452, x=.16), .055)], back, .03))
    f.over.append(spl("kype", [(*f.p(190, 500), .17), (*f.p(130, 488), .11), (*f.p(99, 470), .085), (*f.p(98, 452), .055)], "#c9ced2", .05))
    f.line("mouth", [(110, 458), (145, 462), (172, 476), (196, 486)], 7, "#3a3038", deep=.12)
    f.line("gill", [(232, 398), (284, 440), (288, 485), (252, 520)], 5, "#4c5a68", deep=.07)
    f.line("cheek", [(232, 420), (246, 462), (226, 495)], 3.5, "#8a98a6", deep=.04)
    rng = np.random.default_rng(3)
    pts = [(x+rng.uniform(-9, 9), y+rng.uniform(-7, 7)) for x, y in ((300, 372), (325, 400), (350, 364), (372, 388), (398, 356), (415, 385), (445, 362), (468, 390), (490, 366), (515, 388), (540, 372), (566, 396),
                                                                  (590, 378), (620, 400), (648, 390), (690, 408), (290, 410), (350, 420), (525, 415), (440, 408))]
    f.spots("spot", dk, pts, [5.5, 4.2, 6.5])
    f.eye(174, 432, 16, white="#d8d8cc", rim="#8a98a4")
    return f.done(.80, "Salmon: long silver body with a blue-grey back, pale belly and small black spots, hooked lower jaw, one back fin and a small rear fin, broad shallow-forked tail.", [], head=(170, 395, 110), flesh=.08, setting=("harbour",))

@piece("trout")
def trout():
    # 45 cm: slimmer, olive back, pink side stripe and cheek, many spots over back, back fin and square tail
    si, back, wh, pink, dk, fin, fin2 = "#c6ccb4", "#81804e", "#ebe9dc", "#dc8098", "#2e2a22", "#ab8f66", "#d08468"
    f = Fish(635, [(92, 428, 446, 9), (125, 411, 482, 25), (180, 388, 510, 40), (250, 365, 536, 52), (350, 342, 554, 57), (450, 336, 560, 57), (560, 353, 546, 49), (650, 375, 518, 36), (730, 395, 490, 25), (785, 400, 486, 20), (815, 398, 490, 16)], si, bend=.40)
    f.patch("back", back, [spl("w", [(*f.p(px, py-300), 3.0) for px, py in ((60, 410), (200, 405), (350, 392), (500, 394), (650, 410), (780, 422), (880, 420))], back)], .012)
    f.patch("belly", wh, [spl("w", [(*f.p(px, py+300), 3.0) for px, py in ((60, 495), (200, 490), (350, 510), (500, 515), (650, 488), (780, 476), (880, 475))], wh)], .018)
    f.patch("stripe", pink, [spl("s", [(*f.p(px, py), r) for px, py, r in ((285, 432, .10), (400, 440, .30), (550, 444, .27), (700, 442, .20), (810, 442, .08))], pink)] if False else
            [f.oval("st", 545, 440, 62, 560, -1), f.oval("st2", 700, 440, 48, 250, 0)], .024)
    f.patch("cheek", pink, [f.oval("c", 236, 452, 88, 92, 0)], .030)
    river_fish(f, fin, fin, ((782, 406), (884, 322), (862, 444)), ((782, 480), (882, 558), (862, 436)), ((440, 342), (538, 264), (586, 356)))
    f.pair("pect", 282, 512, .48, 0, (78, 72), (58, 8), 42, .07, fin2, .08, .03)
    f.pair("pelv", 478, 550, .28, 0, (72, 66), (52, -4), 30, .07, fin2, .08, .03)
    f.fin("anal", (615, 530), (694, 590), (718, 492), .08, fin2, .06, .03)
    f.over.append(spl("lower_lip", [(*f.p(180, 498), .12), (*f.p(130, 484), .085), (*f.p(97, 466), .06)], "#d9d6cc", .04))
    f.line("mouth", [(96, 452), (140, 456), (168, 476), (192, 488)], 6.5, "#4a2c30", deep=.11)
    f.line("gill", [(232, 398), (282, 440), (288, 482), (250, 520)], 4.5, "#6e6450", deep=.07)
    rng = np.random.default_rng(8)
    pts = [(x+rng.uniform(-7, 7), y+rng.uniform(-5, 5)) for x, y in ((268, 385), (300, 405), (322, 368), (345, 395), (370, 372), (392, 408), (405, 362), (430, 390), (455, 368), (478, 402), (492, 372), (520, 395), (540, 370), (565, 405),
                                                                  (585, 385), (610, 408), (632, 390), (660, 412), (690, 405), (725, 418), (750, 440), (770, 415), (340, 475), (420, 468), (510, 478), (600, 470), (680, 465), (300, 455))]
    f.spots("spot", dk, pts, [5, 4, 5.5])
    for j, (px, py) in enumerate(((505, 300), (525, 322), (482, 322), (548, 336), (825, 410), (850, 385), (852, 440), (850, 500), (828, 470), (868, 355), (866, 520))):
        f.over += [B(f"findot{j}{m}", f.p(px, py, x=sg*.075), (.06, .085, .085), dk) for sg, m in ((1, "r"), (-1, "l"))]
    f.eye(165, 430, 16, white="#c8b060", rim="#6c6a48")
    return f.done(.45, "Rainbow trout: slim body with an olive back, pink side stripe and cheek, many small dark spots on back, back fin and square-cut tail, orange lower fins.", [], head=(165, 395, 110), flesh=.08)

# ================================================================ park table (repair)
@piece("park_table")
def park_table():
    # six-sided plank top 1.2 m across the flats' corners, 76 cm high, six benches at 45 cm on curved steel tubes; 1.95 m over all
    W1, W2, W3, ST = "#a47c52", "#93694a", "#b08a60", "#5c6268"
    Rt = .62
    def hexplanks(n, y, th):
        "five planks across a regular hexagon of corner radius Rt"
        a = Rt*math.sqrt(3)/2; out = []; w = 2*a/5
        for i in range(5):
            z0, z1 = -a+i*w+.004, -a+(i+1)*w-.004
            g = [bx("p", -Rt, Rt, y, y+th, z0, z1, (W1, W2, W3, W1, W2)[i], round=.12)]
            for j, sg in enumerate((1, -1)):
                for k, q in enumerate((30, -30)):
                    nx, nz = sg*math.cos(math.radians(q)), math.sin(math.radians(q))
                    g.append(box(f"cut{j}{k}", R((nx*(a+.5), y+th/2, nz*(a+.5))), [1.0, th*3, 2.0], W2, rotate=[0, round(-math.degrees(math.atan2(nz, nx)), 3), 0], mode="sub"))
            out.append(grp(f"{n}{i}", g))
        return out
    top = hexplanks("plank", .72, .04)
    seats, frame_ = [], [torus("hub_top", [0, .705, 0], .34, .019, ST), torus("hub_low", [0, .20, 0], .24, .019, ST), cyl("column", [0, .46, 0], .045, .52, ST, round=.1),
                         cyl("column_bore", [0, .48, 0], .032, .7, ST, mode="sub", round=0)]
    frame_ = [frame_[0], frame_[1], grp("post", frame_[2:])]
    for i in range(6):
        ang = i*60+30
        seat = [bx(f"seat{k}", -.27-.035*k, .27+.035*k, .42, .455, .775+k*.098, .868+k*.098, (W1, W3)[k], round=.14) for k in (0, 1)]
        seats.append(grp(f"bench{i}", seat, rotate=[0, ang, 0]))
        leg = [bent("arm", [(0, .70, .04), (0, .70, .36), (0, .55, .44), (0, .28, .52), (0, .02, .60)], .019, ST, f=.09),
               bent("carry", [(0, .205, .04), (0, .25, .40), (0, .40, .62), (0, .41, .74), (0, .41, .93)], .019, ST, f=.11),
               rod("rail", (-.21, .408, .83), (.21, .408, .83), .017, ST, round_=1),
               cyl("shoe", [0, .010, .60], .036, .02, ST, round=.3)]
        frame_.append(grp(f"leg{i}", leg, rotate=[0, ang, 0]))
    frame_.append(grp("spokes", [rod("a", (-.34, .708, 0), (.34, .708, 0), .017, ST), rod("b", (0, .708, -.34), (0, .708, .34), .017, ST)]))
    return "Six-sided park table: plank top on a round steel tube frame, six short plank benches joined by curved tubes, one piece, empty.", [layer("Wood", "lumber", top+seats), layer("Steel", "steel", frame_, finish="painted")], {"setting": ["garden", "street"]}

run(__file__)
