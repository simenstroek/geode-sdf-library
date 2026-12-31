"""Sheet 40, rows 1-2: sixteen sea animals, and the chrysanthemum again. python tools/designs/gr_40a.py [id ...]
The four round-bodied fish use the Fish helper of gr_38d. The others are traced off their pictures: coordinates are
pixels of the picture shown 966 wide (head to the left), built in units of 10 pixels and scaled to life size."""
import math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
import grow_kit as G
from grow_kit import piece, layer, grp, lathe, ball, box, cyl, rod, run, sn, cs, P, poly
from gr_38d import Fish, shade, scatter, ln
from gr_35c import lobed, stem, mound, done as plant, G as GREEN, G2
G.OUT.clear()
EYE, WHITE = "#141414", "#f4f2ea"


# ================================================================== the four fish
@piece("sunfish")
def sunfish():
    # ocean sunfish: 1.8 m long, 2.4 m from fin tip to fin tip
    C, D, F = "#e4e9ee", "#94a0b2", "#9aa4b6"
    f = Fish(190, 772, 492, 1.8, .52, [(194, 484, 520), (212, 430, 556), (255, 385, 598), (320, 342, 646), (400, 310, 682), (480, 293, 698), (550, 296, 696), (610, 312, 674), (660, 338, 640), (690, 368, 610)], C, sway=0)
    f.s = 1.8/100
    f.under("back", [(180, 455), (300, 420), (420, 390), (560, 400), (700, 440)], "#b6c0ce", 1)
    f.under("top", [(180, 420), (300, 370), (420, 335), (560, 340), (700, 390)], D, 2)
    f.dots("spots", [(515, 380, 34), (575, 377, 28), (606, 398, 20), (540, 420, 16), (500, 345, 18), (624, 482, 24), (594, 455, 14), (570, 520, 16), (640, 540, 16), (600, 570, 18), (560, 470, 12), (655, 430, 14), (540, 590, 13), (625, 620, 13), (380, 365, 20), (440, 345, 14)], "#e8ebee", 3)
    f.groove("gill", [(420, 455), (408, 490), (425, 520)], "#59616e", 1.0, 1.2)
    f.eye(304, 453, 56, "#d9d4c4", "#8d939c")
    f.body.append(grp("lips", [ball("lip_top", P(0, f.y(490), f.z(200)), P(12, 4.6, 7), "#f2eae4", rotate=[20, 0, 0]),
                               ball("lip_low", P(0, f.y(522), f.z(204)), P(12, 4.6, 7), "#e8ddd8", rotate=[-20, 0, 0])], blend=.8))
    # clavus: the frilled rudder that stands for a tail
    f.fin("clavus", [(640, 325, 690, 330), (668, 365, 742, 380), (682, 440, 758, 455), (684, 520, 760, 520), (672, 590, 735, 610), (635, 660, 665, 650)], F, "#bcc6d4", rays=0, t=5.5)
    f.fins.append(grp("frill", [ball(f"s{i}", P(0, f.y(y), f.z(x)), P(5.5, 8.6, 6.4), F if i % 2 else "#aab4c4") for i, (x, y) in enumerate(((688, 335), (722, 360), (744, 392), (755, 430), (760, 470), (759, 510), (750, 550), (735, 590), (710, 620), (678, 645)))]))
    f.fin("dorsal", [(500, 305, 610, 95), (545, 300, 636, 92), (600, 315, 650, 190), (640, 335, 650, 300)], F, "#bac4d4", rays=6, t=3.6)
    f.fin("anal", [(525, 680, 625, 878), (570, 675, 640, 872), (610, 665, 648, 780), (648, 640, 652, 660)], F, "#bac4d4", rays=6, t=3.6)
    f.fin("pectoral", [(432, 488, 488, 430), (440, 505, 522, 455), (445, 520, 512, 505), (445, 528, 475, 530)], "#8a8f99", "#6b717d", rays=5, t=2.0, side=(455, 500), spread=14)
    return f.done("Ocean sunfish 1.8 m: tall flat disc of a body, long pointed fins above and below, frilled rudder for a tail, small open mouth")


@piece("lionfish")
def lionfish():
    # red lionfish 35 cm
    W, R, F, FR = "#efe3d6", "#a5442c", "#c3bcba", "#7f6a68"
    f = Fish(108, 878, 535, .35, .085, [(114, 590, 640), (140, 530, 662), (190, 470, 688), (260, 420, 702), (330, 390, 692), (420, 390, 668), (500, 420, 642), (580, 455, 606), (660, 480, 578), (730, 478, 572)], W)
    sh = []
    for i, (x, lean, w) in enumerate(((130, -28, 9), (162, -22, 11), (198, 22, 12), (248, 28, 14), (300, 26, 17), (358, 24, 22), (420, 16, 26), (485, 8, 24), (545, 4, 22), (600, 0, 22), (652, -3, 18), (705, -4, 20))):
        sh.append(f.strip(f"s{i}", (x+lean, 370), (x-lean, 710), w*f.f))
    f.patches("stripes", sh, R, 1)
    f.groove("mouth", [(104, 610), (150, 616), (172, 646)], "#7a3424", 1.2, 1.0)
    f.groove("gill", [(285, 505), (305, 565), (290, 620), (250, 662)], "#7a3424", .8, .8)
    f.eye(221, 527, 46, "#c9c2ae", "#8a3a28")
    f.body.append(grp("lips", [ball("lip", P(0, f.y(602), f.z(116)), P(5.5, 2.6, 3.4), "#d9a08a"), ball("lip2", P(0, f.y(642), f.z(124)), P(5.5, 2.6, 3.4), "#d9a08a")]))
    def banded(n, a, b, r, parts=5, mirror=None):
        """A spine in alternating brown and white, thinning to the tip; a, b: (x, picture x, picture y)."""
        out = []
        for i in range(parts):
            p, q = [[a[j]+(b[j]-a[j])*t for j in range(3)] for t in (i/parts, (i+1)/parts)]
            c = WHITE if i == parts-1 else (R if i % 2 == 0 else W)
            out.append(rod(f"{n}_{i}", P(p[0], f.y(p[2]), f.z(p[1])), P(q[0], f.y(q[2]), f.z(q[1])), r*(1-.45*i/parts), c, round_=1, **({"mirror": mirror} if mirror else {})))
        return out
    spines = []
    for i, (bx_, by_, tx, ty) in enumerate(((262, 430, 185, 325), (290, 410, 228, 258), (325, 396, 278, 216), (362, 390, 372, 188), (400, 390, 448, 180), (434, 396, 505, 198), (466, 408, 552, 222), (492, 422, 592, 262), (515, 440, 602, 312))):
        side = 5 if i % 2 else -5
        spines += banded(f"d{i}", (0, bx_, by_+14), (side, tx, ty), .95, 6)
    spines += banded("horn", (2, 196, 490), (6, 126, 398), 1.0, 4, "x") + banded("horn2", (2, 214, 480), (4, 160, 402), .9, 4, "x")
    spines += [rod("barb", P(1.5, f.y(645), f.z(140)), P(2, f.y(692), f.z(132)), .8, W, round_=1, mirror="x")]
    f.fins.append(grp("spines", spines))
    f.fin("dorsal2", [(505, 430, 522, 408), (540, 450, 590, 330), (580, 462, 662, 350), (625, 472, 672, 420), (640, 480, 640, 470)], F, FR, rays=10)
    f.fin("tail", [(718, 488, 785, 398), (724, 505, 838, 455), (726, 530, 846, 520), (724, 552, 826, 608), (716, 566, 782, 645)], F, FR, rays=11)
    f.fin("anal", [(545, 620, 552, 665), (580, 605, 645, 712), (620, 590, 700, 678), (645, 580, 670, 592)], F, FR, rays=8)
    # the great fans: long banded spines swept back from behind the gill, a web between their roots
    x0 = f.side(320, 610)
    fan = []
    tips = ((585, 470), (560, 555), (545, 690), (500, 790), (430, 815), (350, 800), (292, 752), (268, 700))
    for i, (tx, ty) in enumerate(tips):
        fan += banded(f"f{i}", (x0-1, 300+i*4, 588+i*7), (x0+5+9*sn(i*25.7), tx, ty), 1.15, 6, "x")
    f.fins.append(grp("fan", fan))
    web = [(300, 590)]+[(302+.68*(x-302), 610+.68*(y-610)) for x, y in tips[1:]]
    w = grp("webs", [], at=P(x0+1.6, 0, 0), mirror="x")
    for i, (a, b) in enumerate(zip(web[1:], web[2:])):
        g = poly(f"web{i}", [tuple(P(*f.p(*q))) for q in _ccw([(320, 610), a, b], f)], -.6, .6, "#b9664a" if i % 2 else "#e3c3b0"); g["rotate"] = [0, -90, 0]; w["children"].append(g)
    f.fins.append(w)
    f.low = min(f.low, f.y(822))
    f.fin("pelvic", [(270, 672, 300, 770), (300, 668, 385, 800), (335, 660, 372, 690)], "#a5533c", W, rays=6, side=(300, 660), spread=12)
    return f.done("Lionfish 35 cm: red and white stripes, a crest of long banded spines, wide feathered fans and horns over the eyes")


def _ccw(pts, f):
    """Picture points ordered so that they turn counter-clockwise in the fish's own (z, y) plane."""
    q = [f.p(*p) for p in pts]
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1]))
    return pts if area > 0 else pts[::-1]


def rings(f, n, base, tips, colors, cuts, t=1.1, rays=10, side=None, spread=0.0):
    """A fin in coloured bands from its root outwards. base: points under each tip; cuts: fraction where each band ends."""
    lo = 0
    for k, (c, hi) in enumerate(zip(colors, cuts)):
        quads = []
        for (bx_, by_), (tx, ty) in zip(base, tips):
            a = max(lo-.06, 0)
            quads.append((bx_+(tx-bx_)*a, by_+(ty-by_)*a, bx_+(tx-bx_)*hi, by_+(ty-by_)*hi))
        f.fin(f"{n}{k}", quads, c, shade(c, 1.22 if k < 1 else .8), rays=rays, t=t*(1.14-.14*k), side=side, spread=spread)
        lo = hi
    ragged = []
    pts = []
    for (b0, t0), (b1, t1) in zip(zip(base, tips), list(zip(base, tips))[1:]):
        for u in (0, .34, .67):
            pts.append(([b0[d]*(1-u)+b1[d]*u for d in (0, 1)], [t0[d]*(1-u)+t1[d]*u for d in (0, 1)]))
    pts.append((base[-1], tips[-1]))
    L_ = max(math.dist(b, tp) for b, tp in pts)*f.f
    for i, (b, tp) in enumerate(pts):
        (z0, y0), (z1, y1) = f.p(*b), f.p(*tp)
        d = math.hypot(z1-z0, y1-y0) or 1; ln_ = L_*(.22 if i % 2 else .16); e = 1.02 if i % 2 else .98
        cz, cy = z0+(z1-z0)*e-(z1-z0)/d*ln_*.3, y0+(y1-y0)*e-(y1-y0)/d*ln_*.3
        ragged.append(ball(f"{n}_tip{i}", P(f.bend(cz), cy, cz), P(t*.9, ln_*.36, ln_), shade(colors[-1], 1.0 if i % 2 else .82),
                           rotate=[round(-math.degrees(math.atan2(y1-y0, z1-z0)), 3), 0, 0]))
        f.low = min(f.low, cy-ln_*.5)
    f.fins.append(grp(f"{n}_edge", ragged))


@piece("betta_fish")
def betta_fish():
    # betta 6.5 cm, veil and half-moon fins much larger than the body
    BL, RD, LB, PUR = "#56a0e8", "#ee5055", "#a8d0f6", "#8a6cc8"
    f = Fish(102, 868, 1455, .065, .0095, [(108, 1450, 1478), (135, 1420, 1495), (180, 1385, 1520), (250, 1355, 1540), (340, 1342, 1545), (420, 1345, 1525), (500, 1362, 1505), (570, 1385, 1490), (630, 1388, 1500)], BL, sway=1.0)
    f.under("back", [(100, 1420), (250, 1385), (420, 1375), (640, 1420)], "#62a8dc", 1)
    f.below("belly", [(100, 1490), (250, 1490), (380, 1475), (500, 1455), (640, 1470)], PUR, 1)
    f.patches("face", [f.prism("p", [(90, 1380), (250, 1350), (280, 1420), (240, 1470), (190, 1520), (90, 1500)], "#b9486a")], "#b9486a", 2)
    f.groove("gill", [(240, 1385), (272, 1440), (262, 1495), (222, 1528)], "#38285a", 1.0, 1.1)
    f.groove("mouth", [(98, 1462), (130, 1482), (152, 1505)], "#5a2038", 1.2, 1.0)
    for i, x in enumerate((330, 400, 470, 540)):
        f.groove(f"scales{i}", [(x, 1368), (x+28, 1420), (x, 1478)], "#2f5f9c", .45, .35)
    f.eye(174, 1448, 44, "#d8cda8", "#8a3050")
    rings(f, "dorsal", [(385, 1350), (430, 1348), (480, 1362), (530, 1378), (575, 1388), (610, 1395)], [(392, 1292), (470, 1180), (560, 1152), (690, 1180), (660, 1260), (648, 1345)], (BL, RD), (.55, 1.0), rays=11)
    rings(f, "tail", [(600, 1385), (615, 1395), (622, 1410), (628, 1440), (626, 1465), (618, 1485), (605, 1495), (590, 1500)], [(660, 1248), (750, 1225), (835, 1300), (872, 1420), (868, 1535), (822, 1620), (745, 1678), (672, 1682)], (BL, RD, LB), (.34, .80, 1.0), t=1.15, rays=15)
    rings(f, "anal", [(352, 1525), (400, 1528), (450, 1520), (500, 1510), (550, 1498), (600, 1490)], [(372, 1650), (440, 1735), (560, 1768), (690, 1742), (652, 1650), (640, 1572)], (BL, RD), (.36, 1.0), rays=12)
    f.fin("pelvic", [(262, 1525, 252, 1600), (278, 1530, 300, 1728), (295, 1535, 392, 1752), (312, 1535, 330, 1560)], RD, "#8a2a38", rays=5, side=(285, 1525), spread=10)
    f.fin("pectoral", [(296, 1475, 330, 1432), (300, 1490, 386, 1440), (304, 1505, 382, 1520), (304, 1510, 330, 1545)], "#8a6fb8", LB, rays=6, side=(315, 1490), spread=18)
    return f.done("Betta fish 6.5 cm: blue body with a red face, huge flowing fins in blue and red")


@piece("guppy")
def guppy():
    # guppy 5 cm: small body, big fan tail
    GOLD, NAVY, OR, PB = "#e6d878", "#3f62a0", "#ff8c36", "#cfe6fa"
    X = lambda x: x-966
    f = Fish(89, 874, 1455, .05, .0075, [(X(1058), 1444, 1460), (130, 1420, 1490), (180, 1395, 1525), (240, 1378, 1548), (320, 1368, 1553), (400, 1372, 1535), (480, 1388, 1515), (560, 1402, 1508), (620, 1400, 1515)], GOLD, sway=1.0)
    f.below("belly", [(85, 1462), (200, 1490), (320, 1520), (460, 1500), (640, 1500)], "#e8e6da", 1)
    f.patches("navy", [f.prism("p", [(330, 1455), (380, 1405), (470, 1370), (640, 1380), (640, 1530), (480, 1525), (390, 1500)], NAVY)], NAVY, 2)
    f.patches("mid", [f.prism("p", [(290, 1430), (370, 1385), (420, 1400), (380, 1500), (300, 1510)], "#86b6b0")], "#86b6b0", 1)
    f.groove("gill", [(212, 1400), (240, 1445), (232, 1490), (200, 1520)], "#8a7a3c", .9, 1.0)
    f.groove("mouth", [(86, 1452), (112, 1462), (128, 1478)], "#6e5a2c", 1.0, .9)
    f.eye(165, 1452, 42, "#dcd6c0", "#a8a48c")
    base = [(590, 1405), (600, 1415), (608, 1430), (612, 1445), (612, 1465), (608, 1480), (600, 1495), (590, 1505)]
    tips = [(660, 1340), (755, 1252), (858, 1300), (874, 1400), (868, 1520), (825, 1615), (742, 1690), (652, 1625)]
    rings(f, "tail", base, tips, ("#e8d2a0", OR, PB), (.22, .88, 1.0), t=1.3, rays=0)
    dots = []
    for k, (frac, ph) in enumerate(((.24, .5), (.42, 0), (.60, .5), (.77, 0))):
        for i in range(2+k*2):
            u = (i+.5+ph*.3)/(2+k*2)*(len(tips)-1); j = min(int(u), len(tips)-2); w = u-j
            b = [base[j][d]*(1-w)+base[j+1][d]*w for d in (0, 1)]; t = [tips[j][d]*(1-w)+tips[j+1][d]*w for d in (0, 1)]
            px, py = [b[d]+(t[d]-b[d])*frac for d in (0, 1)]
            dots.append(ball(f"d{k}_{i}", P(0, f.y(py), f.z(px)), P(1.75, (13+4*k)*f.f, (16+4*k)*f.f), "#1c1a22"))
    f.fins.append(grp("tail_spots", dots))
    f.fin("dorsal", [(378, 1385, 392, 1330), (420, 1388, 448, 1265), (470, 1395, 545, 1268), (505, 1400, 612, 1290), (525, 1405, 560, 1380)], PB, "#d8b45a", rays=8, t=1.3)
    f.fins.append(grp("dorsal_spots", [ball(f"d{i}", P(0, f.y(y), f.z(x)), P(1.9, 14*f.f, 18*f.f), "#1c1a22") for i, (x, y) in enumerate(((410, 1345), (450, 1335), (492, 1340), (530, 1330), (445, 1375), (490, 1378)))]))
    f.fin("anal", [(385, 1540, 420, 1560), (425, 1528, 490, 1552), (450, 1520, 470, 1522)], PB, "#7a9ab8", rays=3)
    f.fin("pelvic", [(292, 1545, 300, 1580), (312, 1545, 395, 1642), (335, 1540, 360, 1555)], PB, "#7a9ab8", rays=4, side=(315, 1535), spread=10)
    f.fin("pectoral", [(230, 1470, 265, 1440), (234, 1482, 325, 1430), (238, 1495, 322, 1492), (238, 1500, 262, 1512)], "#d8e0c8", "#c8b86a", rays=5, side=(248, 1485), spread=16)
    return f.done("Guppy 5 cm: small golden and navy body, a great orange fan tail with black spots")


# ================================================================== the others
class Pic:
    """Picture pixels (shown 966 wide, quadrant offset ox, oy) -> units of 10 pixels, y up from picture line `ground`, z toward the viewer."""
    def __init__(s, ox, oy, cx, ground, metres_per_pixel):
        s.ox, s.oy, s.cx, s.g, s.k = ox, oy, cx, ground, metres_per_pixel*10
    def v(s, px, py, z=0): return P((px-s.ox-s.cx)*.1, (s.g-(py-s.oy))*.1, z*.1)
    def T(s, n, pts, c, blend=0.0, **k):
        """spline through (px, py, z, radius)"""
        return {"name": n, "points": [[*s.v(px, py, z), round(r*.1, 4)] for px, py, z, r in pts], "color": c, "blend": round(blend*.1, 4), "curvature": 1, **k}
    def E(s, n, px, py, z, w, h, d, c, rot=0, **k):
        """ellipsoid; rot: degrees counter-clockwise in the picture"""
        if rot: k["rotate"] = [0, 0, rot]
        if "blend" in k: k["blend"] *= .1
        return ball(n, s.v(px, py, z), P(w*.1, h*.1, d*.1), c, **k)
    def R(s, n, a, b, r, c, **k): return rod(n, s.v(*a), s.v(*b), r*.1, c, round_=k.pop("round_", 1), **k)
    def cone(s, n, at, way_, h, r, c, tip=.2, **k):
        """blunt point from `at` = (x, y, z) in units along the unit vector way_"""
        a, b, cc = way_
        return grp(n, [lathe("c", [0, 0, 0], [[r, 0], [r*.55, h*.55], [r*tip, h]], c)], at=P(*at), rotate=[round(math.degrees(math.asin(max(-1, min(1, cc)))), 2), 0, round(math.degrees(math.atan2(-a, b)), 2)], **k)
    def plate(s, n, pts, z, th, c, soft=2.0, **k):
        """convex plate in the picture plane"""
        q = [tuple(s.v(px, py)[:2]) for px, py in pts]
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        return poly(n, q, (z-th/2)*.1, (z+th/2)*.1, c, soft*.1, **k)
    def model(s, about, layers, head=None, mount="water", **tags):
        out = [dict(layer(n, m, sh, **kw), scale=P(s.k, s.k, s.k), position=[0, 0, 0]) for n, m, sh, kw in layers]
        if head:
            px, py, z, size = head; q = s.v(px, py, z)
            tags["sockets"] = {"head": {"takes": "head", "at": P(*[v*s.k for v in q]), "size": round(size*s.k*.1, 4)}}
        return about, out, {"mount": mount, **tags}


def eye(q, n, px, py, z, d, iris, rim, look=1):
    """An eye on the flank that faces +z (look=1) or -z: rim, iris, pupil, glint. -> (skin shapes, eye shapes)"""
    skin = [q.E(f"{n}_rim", px, py, z, d*1.3, d*1.3, d*.55, rim), q.E(f"{n}_iris", px, py, z+look*d*.13, d, d, d*.5, iris)]
    dark = [q.E(f"{n}_pupil", px-d*.05, py, z+look*d*.3, d*.56, d*.56, d*.3, EYE), q.E(f"{n}_glint", px-d*.18, py-d*.16, z+look*d*.45, d*.16, d*.16, d*.1, WHITE)]
    return skin, dark


def banding(n, bases, cutters, color, add):
    """Colour lying on splines: copies `add` units fatter, kept only where the cutters are."""
    fat = [dict(b, name=f"skin{i}", color=color, blend=0, points=[[*p[:3], p[3]+add] for p in b["points"]]) for i, b in enumerate(bases)]
    return grp(n, [*fat, grp("where", cutters, mode="intersect")])


@piece("seadragon")
def seadragon():
    # leafy sea dragon 35 cm
    q = Pic(0, 0, 490, 802, .35/840)
    Y, YD, L1, L2 = "#f2ca48", "#c49a2a", "#c6d05a", "#aebc48"
    body = q.T("body", [(250, 425, 0, 40), (290, 462, 0, 36), (345, 505, 0, 55), (420, 520, 0, 80), (490, 495, 0, 68), (560, 490, 0, 45), (640, 505, 0, 28), (705, 545, 0, 19), (742, 610, 0, 12), (738, 690, 0, 9)], Y, blend=10)
    skin = [body,
            q.T("neck", [(215, 420, 0, 46), (250, 415, 0, 38), (285, 455, 0, 34)], Y, blend=14),
            q.T("snout", [(195, 432, 0, 27), (150, 485, 0, 16), (115, 545, 0, 13), (90, 572, 0, 16)], Y, blend=10),
            q.E("mouth", 85, 577, 0, 36, 24, 30, Y, rot=-35, blend=5),
            q.E("brow", 235, 388, 0, 50, 40, 60, Y, blend=15),
            q.T("nose_spike", [(195, 445, 0, 12), (170, 440, 0, 8), (140, 436, 0, 6)], Y, blend=4),
            q.T("chin_spike", [(150, 490, 0, 10), (135, 480, 0, 7), (120, 478, 0, 6)], Y, blend=3)]
    skin.append(banding("bands", [body], [q.E(f"b{i}", x, 500, 0, 13, 240, 240, "#f3dc8a", rot=r) for i, (x, r) in enumerate(((318, 35), (350, 20), (382, 10), (415, 4), (448, 0), (480, -8), (515, -15), (552, -12), (590, -8), (630, -20), (668, -35)))], "#f3dc8a", .25))
    leaves, rnd = [], random.Random(3)
    def frond(n, base, mid, tip, z, w, lobes=4, stalk=9.5, c=L1):
        cur = lambda t: tuple((1-t)**2*base[j]+2*t*(1-t)*mid[j]+t*t*tip[j] for j in (0, 1))
        out = [q.T(f"{n}_stalk", [(*base, 0, stalk*1.3), (*cur(.4), z*.6, stalk), (*cur(.75), z, stalk*.8), (*tip, z, 6)], c, blend=3)]
        def blade(m, p, ang, ln_, wd, zz):
            cx, cy = p[0]+math.cos(math.radians(ang))*ln_*.42, p[1]-math.sin(math.radians(ang))*ln_*.42
            return q.E(m, cx, cy, zz, ln_, wd, 9, c if rnd.random() < .6 else L2, rot=round(ang, 1))
        for i in range(lobes):
            t = .34+.56*i/max(lobes-1, 1); p = cur(t); p2 = cur(min(t+.05, 1))
            d = math.degrees(math.atan2(-(p2[1]-p[1]), p2[0]-p[0]))
            sign = 1 if i % 2 else -1
            out.append(blade(f"{n}_{i}", p, d+sign*48, w*(1.15-.4*i/lobes), w*.42, z*(.6+.4*t)))
        p = cur(.88); p2 = cur(1)
        out.append(blade(f"{n}_end", p, math.degrees(math.atan2(-(p2[1]-p[1]), p2[0]-p[0])), w*1.15, w*.5, z))
        leaves.extend(out)
    frond("crown_a", (215, 392), (170, 330), (135, 290), 30, 52, 3, 8)
    frond("crown_b", (228, 385), (175, 345), (115, 345), -35, 48, 2, 8)
    frond("crown_c", (240, 383), (225, 320), (300, 285), -20, 52, 3, 8)
    frond("chin", (195, 450), (215, 520), (195, 600), 15, 52, 3, 8)
    frond("top_a", (312, 440), (350, 290), (465, 232), -18, 80)
    frond("top_b", (450, 440), (500, 270), (692, 228), 22, 100)
    frond("top_c", (620, 490), (650, 420), (775, 405), -30, 82, 3)
    frond("top_d", (700, 540), (760, 490), (905, 535), 25, 88, 3)
    frond("low_a", (350, 550), (250, 620), (268, 728), 40, 85)
    frond("low_b", (440, 585), (420, 690), (470, 800), -15, 90)
    frond("low_c", (560, 505), (545, 640), (665, 712), 35, 90)
    frond("low_d", (722, 570), (800, 610), (885, 678), -25, 72, 3)
    frond("low_e", (744, 650), (760, 720), (830, 748), 20, 62, 2)
    frond("tail", (738, 685), (735, 740), (690, 780), -10, 62, 2, 8)
    skin.append(grp("back_fin", [q.T(f"h{i}", [(x, y, 0, 7), (x+dx, y-dy, 0, 5)], "#e9d890") for i, (x, y, dx, dy) in enumerate(((420, 448, -5, 40), (455, 430, 5, 45), (490, 428, 14, 40), (525, 445, 25, 32), (558, 450, 25, 28), (370, 562, -10, 30), (400, 578, 0, 30), (475, 575, 15, 28)))]))
    dark = []
    for n, look in (("eye", 1), ("eye2", -1)):
        a, b = eye(q, n, 238, 418, look*40, 27, "#c8862a", YD, look); skin += a; dark += b
    return q.model("Leafy sea dragon 35 cm: long snout, ringed golden body, curled tail, and leaf-shaped flaps all round", [("Fish", "fish", [grp("body", skin), grp("leaves", leaves)], {}), ("Obsidian_eye", "obsidian", dark, {})], head=(235, 385, 0, 80))


@piece("sea_cucumber")
def sea_cucumber():
    # 30 cm long, lying on the sea floor; nose lower left as in the picture
    C, K, B = "#b2603a", "#eaa266", "#8e492a"
    half = 395
    path = [(-half+75, 92, 0), (-half*.45, 110, 6), (0, 118, 4), (half*.45, 110, -6), (half-75, 94, 0)]
    pts = [[x*.1, y*.1, z*.1, r*.1] for (x, y, z), r in zip(path, (80, 110, 118, 108, 82))]
    body = {"name": "body", "points": pts, "color": C, "blend": 0, "curvature": 1}
    foot = {"name": "sole", "points": [[p[0], 2.4, p[2], p[3]*.55] for p in pts], "color": B, "blend": 4, "curvature": 1}
    skin = [body, foot]
    knobs = []
    def at(x):
        a = [p for p in pts]
        for p0, p1 in zip(a, a[1:]):
            if x <= p1[0]: break
        t = max(0, min(1, (x-p0[0])/(p1[0]-p0[0])))
        return [p0[j]+(p1[j]-p0[j])*t for j in range(4)]
    q = Pic(0, 0, 0, 0, .30/760)
    rnd = random.Random(8)
    for row, (ang, n, ph, size) in enumerate(((0, 8, .0, 1.0), (48, 9, .5, 1.1), (-48, 9, .5, 1.1), (93, 10, 0, .95), (-93, 10, 0, .95), (24, 7, .5, .5), (-24, 7, 0, .5))):
        for i in range(n):
            x = -33+(i+.3+ph*.6)*66/n+rnd.uniform(-.8, .8)
            cx, cy, cz, r = at(x)
            d = (0, cs(ang), sn(ang))
            base = (x, cy+d[1]*(r-.9), cz+d[2]*(r-.9))
            knobs.append(q.cone(f"k{row}_{i}", base, d, 3.9*size+.6, 2.7*size+.4, K if size > .8 else "#d0804e", tip=.18, blend=.6))
    for end, sx in (("a", -1), ("b", 1)):
        cx, cy, cz, r = at(sx*33)
        for i, ang in enumerate((-70, -20, 35, 90, 150, 215)):
            d = (sx*.8, .6*cs(ang), .6*sn(ang))
            knobs.append(q.cone(f"{end}{i}", (cx+sx*(r*.7), cy+cs(ang)*r*.55, sn(ang)*r*.55), d, 4.2, 2.3, K, blend=.5))
    skin.append(grp("seams", [rod(f"s{i}", [a[0], a[1]+a[3]*.02, a[2]+a[3]*.99], [b[0], b[1]+b[3]*.02, b[2]+b[3]*.99], .7, B, round_=1, mirror="z") for i, (a, b) in enumerate(zip(pts, pts[1:]))], mode="seam", blend=.09))
    k = .30/78
    about, out, tags = q.model("Sea cucumber 30 cm: a soft brown sausage of a body with rows of pointed knobs", [("Flesh", "flesh", [grp("body", skin), *knobs], {})], mount="ground")
    for l in out: l["scale"] = P(k, k, k); l["rotate"] = [0, 18, 0]
    return about, out, tags


@piece("sea_anemone")
def sea_anemone():
    # 25 cm across, 23 cm high
    C, CD, TC, TT, M = "#e6a88c", "#d8957c", "#fccfb2", "#ffe6d0", "#c4786e"
    k = .25/66
    column = lathe("column", [0, 0, 0], [[19, 0], [19.8, 1.6], [16.2, 6], [14.8, 14], [15.4, 22], [18, 28], [16, 31.5]], C)
    ridges = grp("ridges", [rod(f"g{i}", [14.6*sn(a), 3, 14.6*cs(a)], [15.0*sn(a+3), 24, 15.0*cs(a+3)], 1.1, CD, round_=1) for i, a in enumerate(range(0, 360, 24))], blend=1.0)
    disc = [ball("cap", [0, 29.5, 0], [33, 9, 33], "#f0b49c", blend=1.5), ball("hollow", [0, 36, 0], [17, 9, 17], M, mode="sub", blend=1),
            ball("mouth", [0, 31, 0], [8, 3.5, 6], M)]
    rnd = random.Random(12)
    tent = []
    def tentacle(n, a, r0, y0, lean, L, r, c):
        """one S-curved finger: up from the disc and out, its tip curling"""
        side = rnd.uniform(-2.6, 2.6)
        def at(t, up_):
            out_, hi = L*t*cs(up_), L*t*sn(up_)
            return out_, hi
        pts = []
        for t, el, sw, rr in ((0, lean, 0, r*1.25), (.36, lean+rnd.uniform(-6, 10), side, r), (.70, lean-rnd.uniform(4, 18), -side*.5, r*.72), (1.0, lean+rnd.uniform(-8, 22), side*.6, r*.42)):
            o = r0+L*t*cs(lean-6*t); h = y0+L*t*sn(el)
            pts.append([round(o*sn(a)+sw*cs(a), 3), round(h, 3), round(o*cs(a)-sw*sn(a), 3), round(rr, 3)])
        return {"name": n, "points": pts, "color": c, "blend": .5, "curvature": 1}
    for ring_, (n, r0, y0, lean, L, r, c, ph) in enumerate(((17, 14.5, 29.5, 12, 19, 1.75, TC, 0), (14, 12.5, 31.5, 42, 20, 1.7, TT, 11), (11, 9.5, 32, 68, 18, 1.6, TC, 4))):
        for i in range(n):
            a = ph+i*360/n+rnd.uniform(-6, 6)
            tent.append(tentacle(f"t{ring_}_{i}", a, r0, y0, lean+rnd.uniform(-8, 8), L*rnd.uniform(.85, 1.12), r, c))
    q = Pic(0, 0, 0, 0, k/10)
    return q.model("Sea anemone 25 cm: a ribbed peach column with a flared foot, a crown of curling tentacles round the mouth", [("Flesh", "flesh", [grp("body", [column, ridges, *disc]), grp("tentacles", tent)], {})], mount="ground")


@piece("sand_dollar")
def sand_dollar():
    # test of a sand dollar, 9 cm, lying flat; the fifth slit toward the front
    C, D, E_ = "#e6d6b6", "#b9a583", "#d5c29d"
    k = .09/90
    body = [lathe("test", [0, 0, 0], [[41, 0], [44.6, 1.8], [45, 3.4], [40, 5.6], [24, 7.8], [8, 8.8]], C),
            cyl("notch", [0, 5, -47.6], 4, 16, C, mode="sub", round=0, blend=2)]
    for i, (a, rr, ln_) in enumerate(((0, 33, 13), (78, 35, 12), (-78, 35, 12), (38, 34, 12), (-38, 34, 12))):
        body.append(grp(f"slit{i}", [box("s", [0, 5, rr], [4.2, 22, ln_], D, round=1)], rotate=[0, a, 0], mode="sub", blend=.4))
    petals = []
    for i in range(5):
        a = 180+i*72
        L, W, z0 = 27, 10.6, 3.2
        def lens_(n, l, w, c, y, h, z, **kw):
            R_ = ((w/2)**2+(l/2)**2)/w
            return grp(n, [cyl("a", [R_-w/2, y, z+l/2], R_, h, c, round=0), cyl("b", [w/2-R_, y, z+l/2], R_, h, c, round=0, mode="intersect")], **kw)
        ringg = grp(f"p{i}", [lens_("out", L, W, D, 8.0, 3.0, z0), lens_("in", L-5, W-3.6, D, 8.0, 8, z0+2.5, mode="sub"),
                               box("spine", [0, 8.2, z0+L/2], [1.2, 3.0, L-3], E_)] +
                               [box(f"r{j}", [0, 7.8, z0+6+j*4.4], [W*(.62 if j in (1, 2, 3) else .5), 2.6, 1.0], E_) for j in range(4)], rotate=[0, a, 0])
        petals.append(ringg)
    # bend the petals down onto the dome: only what rises 0.7 above it stays
    dome = lathe("dome", [0, .75, 0], [[41, 0], [44.6, 1.8], [45, 3.4], [40, 5.6], [24, 7.8], [8, 8.8]], D, mode="intersect")
    deco = grp("petals", [grp("all", petals), dome, ball("hub", [0, 9.2, 0], [5, 2, 5], D)])
    q = Pic(0, 0, 0, 0, k/10)
    return q.model("Sand dollar 9 cm: a flat round shell with a five-petal flower on top and five slits near the rim", [("Shell", "shell", [grp("body", body), deco], {})], mount="ground")


def squid_like(q, C, C2, D, arms, clubs, mantle, fins, head, eyes, suckers):
    mant = q.T("mantle", mantle, C, blend=0)
    skin = [mant]
    skin += [q.plate(f"fin{i}", pts, 0, 14, c, soft=22, blend=2.5) for i, (pts, c) in enumerate(fins)]
    skin += head
    dark = []
    for n, px, py, z, d, look in eyes:
        a, b = eye(q, n, px, py, z, d, "#b8c6d6", D, look); skin += a; dark += b
    for i, pts in enumerate(arms):
        skin.append(q.T(f"arm{i}", pts, C if i % 2 else C2, blend=7))
    for i, (pts, club) in enumerate(clubs):
        skin.append(q.T(f"long{i}", pts, C, blend=4))
        px, py, z, w, h, ang = club
        skin.append(q.E(f"club{i}", px, py, z, w, h, h*.55, C2, rot=ang, blend=8))
    skin.append(grp("suckers", [q.E(f"s{i}", x, y, z, r*2, r*2, r*2, "#f1dcd2") for i, (x, y, z, r) in enumerate(suckers)]))
    return mant, skin, dark


@piece("squid")
def squid():
    # 45 cm with arms, drawn swimming: tail up right, arms down left
    q = Pic(0, 0, 440, 850, .45/820)
    C, C2, M, D = "#f6c4ba", "#eeb0a8", "#d8746e", "#c48a80"
    mantle = [(806, 128, 0, 10), (745, 200, 0, 58), (665, 285, 0, 80), (575, 378, 0, 82), (490, 468, 0, 70)]
    fins = [([(818, 116), (690, 146), (562, 170), (560, 235), (700, 260)], "#fbcdc2"), ([(818, 116), (850, 310), (840, 335), (720, 345), (640, 285)], "#fbcdc2")]
    head = [q.T("neck", [(515, 450, 0, 52), (465, 500, 0, 48), (425, 545, 0, 42)], C2, blend=8),
            q.T("collar", [(470, 444, 0, 74), (500, 476, 0, 74)], "#ffd8ce", blend=0)]
    arms = [
        [(430, 540, 20, 27), (340, 570, 40, 22), (250, 590, 50, 16), (165, 610, 45, 11), (135, 660, 40, 6)],
        [(425, 560, 45, 28), (355, 625, 70, 22), (280, 650, 80, 15), (195, 690, 75, 11), (150, 708, 60, 6)],
        [(440, 565, 30, 28), (375, 640, 40, 22), (290, 660, 40, 16), (215, 725, 40, 11), (180, 778, 30, 6)],
        [(450, 570, 10, 28), (400, 660, 20, 22), (325, 700, 15, 15), (270, 750, 10, 11), (265, 820, 5, 6)],
        [(460, 570, 30, 28), (425, 665, 55, 22), (375, 725, 60, 15), (325, 775, 60, 10), (362, 835, 55, 6)],
        [(465, 565, 5, 28), (445, 660, 0, 22), (400, 705, -10, 15), (390, 765, -10, 11), (470, 780, -5, 6)],
        [(420, 540, -40, 26), (340, 615, -60, 20), (285, 710, -60, 13), (210, 700, -60, 9), (145, 710, -50, 6)],
        [(440, 540, -30, 26), (380, 590, -55, 20), (300, 600, -65, 13), (210, 640, -70, 9), (140, 640, -60, 6)]]
    clubs = [([(430, 535, 35, 20), (320, 560, 50, 15), (245, 520, 45, 13), (248, 450, 40, 12), (300, 400, 30, 11), (335, 370, 25, 12)], (345, 345, 25, 100, 38, 62)),
             ([(468, 575, 35, 20), (448, 650, 60, 15), (490, 700, 70, 13), (560, 695, 70, 12), (610, 640, 60, 12), (640, 600, 55, 13)], (668, 580, 55, 112, 40, 30))]
    suckers = [(625, 622, 66, 9), (648, 603, 68, 10), (672, 590, 70, 8), (180, 614, 56, 6), (210, 602, 58, 7), (300, 680, 54, 7)]
    mant, skin, dark = squid_like(q, C, C2, D, arms, clubs, mantle, fins, head, [("eye", 492, 540, 52, 56, 1), ("eye2", 492, 540, -52, 56, -1)], suckers)
    stripe = [q.E(f"m{i}", x, y, 50, w, h, 110, M, rot=47) for i, (x, y, w, h) in enumerate(((620, 310, 130, 30), (690, 245, 70, 20), (545, 385, 80, 18), (655, 320, 40, 26), (590, 372, 36, 14)))]
    skin.insert(1, banding("mottle", [mant], stripe, "#e48a80", .25))
    skin.insert(2, banding("midline", [mant], [q.T("l", [(810, 122, 60, 5), (660, 250, 82, 5), (500, 420, 82, 5)], "#f3d9d0")], "#f3d9d0", .45))
    return q.model("Squid 45 cm: torpedo mantle with a broad arrow fin, big eyes, eight arms and two long clubbed ones", [("Flesh", "flesh", [grp("body", skin)], {}), ("Obsidian_eye", "obsidian", dark, {})], head=(462, 500, 0, 110))


@piece("giant_squid")
def giant_squid():
    # 12 m from tail to the arm ends
    q = Pic(966, 0, 440, 852, 12/1030)
    C, C2, D, L = "#e26a58", "#d45e50", "#a8463e", "#ffc0b4"
    X = 966
    mantle = [(X+848, 100, 0, 8), (X+775, 185, 0, 46), (X+690, 265, 0, 60), (X+615, 345, 0, 66), (X+548, 425, 0, 60)]
    fins = [([(X+850, 96), (X+720, 130), (X+650, 150), (X+645, 190), (X+730, 195)], "#ee8270"), ([(X+850, 96), (X+850, 245), (X+815, 270), (X+730, 270), (X+700, 215)], "#ee8270")]
    head = [q.T("neck", [(X+560, 420, 0, 48), (X+500, 450, 0, 60), (X+450, 500, 0, 42)], C, blend=8),
            q.T("collar", [(X+532, 398, 0, 64), (X+560, 432, 0, 64)], "#f08474", blend=0)]
    def a(*p): return [(X+x, y, z, r) for x, y, z, r in p]
    arms = [
        a((440, 500, 20, 26), (340, 545, 40, 21), (230, 545, 55, 16), (130, 545, 50, 12), (92, 610, 45, 8), (65, 630, 40, 6)),
        a((440, 510, 40, 26), (360, 580, 65, 21), (260, 590, 75, 16), (190, 650, 70, 12), (170, 725, 60, 9), (100, 762, 55, 6)),
        a((455, 515, 20, 27), (400, 600, 30, 22), (320, 650, 35, 16), (275, 740, 35, 12), (230, 800, 30, 9), (175, 845, 25, 6)),
        a((470, 520, 35, 27), (445, 620, 55, 21), (420, 710, 60, 15), (350, 740, 60, 11), (325, 800, 55, 8), (375, 830, 50, 6)),
        a((478, 515, 5, 27), (480, 630, 0, 21), (505, 720, 0, 15), (490, 795, 0, 11), (420, 790, 0, 8), (390, 745, 0, 6)),
        a((440, 495, -35, 24), (330, 570, -60, 19), (290, 650, -65, 14), (210, 690, -65, 10), (195, 748, -55, 6)),
        a((455, 500, -20, 24), (390, 590, -35, 19), (365, 690, -40, 14), (290, 720, -40, 10), (245, 700, -30, 6)),
        a((465, 500, -40, 22), (420, 600, -60, 17), (400, 690, -70, 12), (380, 760, -60, 8), (310, 770, -50, 6))]
    clubs = [(a((450, 505, 40, 17), (340, 515, 50, 13), (245, 480, 45, 11), (250, 410, 40, 11), (330, 350, 35, 11), (400, 310, 30, 10), (362, 250, 25, 10), (310, 262, 20, 10)), (X+278, 278, 18, 92, 34, 28)),
             (a((485, 510, 35, 17), (490, 610, 55, 13), (530, 675, 65, 11), (610, 655, 70, 11), (645, 560, 65, 11), (690, 505, 60, 11), (745, 520, 55, 11), (765, 560, 55, 11)), (X+768, 600, 55, 104, 44, 77))]
    suckers = [(X+x, y, z, r) for x, y, z, r in ((758, 590, 68, 9), (762, 615, 68, 8), (100, 590, 56, 7), (115, 565, 58, 8), (145, 553, 60, 9), (200, 645, 80, 8), (235, 620, 84, 9), (420, 790, 12, 8), (462, 806, 14, 9), (245, 790, 42, 7))]
    mant, skin, dark = squid_like(q, C, C2, D, arms, clubs, mantle, fins, head, [("eye", X+536, 473, 52, 68, 1), ("eye2", X+536, 473, -52, 68, -1)], suckers)
    skin.insert(1, banding("midline", [mant], [q.T("l", [(X+850, 96, 45, 5), (X+690, 232, 64, 5), (X+560, 392, 64, 5)], L)], L, .45))
    return q.model("Giant squid 12 m: long red mantle with a small arrow fin, huge eyes, eight thick arms and two very long hunting arms", [("Flesh", "flesh", [grp("body", skin)], {}), ("Obsidian_eye", "obsidian", dark, {})], head=(X+505, 410, 0, 110))


@piece("cuttlefish")
def cuttlefish():
    # 40 cm
    Y = 966
    q = Pic(0, Y, 480, 790, .40/800)
    C, CD, ST, F, A = "#d49c58", "#aa7036", "#fbe6b8", "#f0e6e4", "#e6b272"
    def a(*p): return [(x, y+Y, z, r) for x, y, z, r in p]
    mant = q.T("mantle", a((415, 428, 0, 92), (500, 408, 0, 132), (610, 375, 0, 130), (715, 340, 0, 95), (800, 305, 0, 40)), C)
    skin = [mant, q.T("belly", a((430, 470, 0, 65), (560, 455, 0, 88), (690, 400, 0, 55)), "#d9b88a", blend=20)]
    # frill: a thin wavy skirt all round the mantle
    frill = [(345, 312), (420, 290), (510, 262), (575, 228), (640, 245), (712, 222), (778, 250), (800, 285), (862, 268), (868, 330), (845, 378), (862, 420), (795, 445), (745, 448), (700, 515), (630, 500), (560, 555), (478, 532), (420, 500)]
    edge = []
    for i, ((x, y), (x2, y2)) in enumerate(zip(frill, frill[1:]+frill[:1])):
        l = math.hypot(x2-x, y2-y) or 1; o = 15 if i % 2 else -9
        edge += [(x, y+Y, 0, 12), ((x+x2)/2+(y2-y)/l*o, (y+y2)/2-(x2-x)/l*o+Y, 8 if i % 2 else -8, 14)]
    skin.append(q.T("frill", edge+[edge[0]], F, blend=2))
    hullp = sorted(set(frill)); lo_, up_ = [], []
    for seq, h in ((hullp, lo_), (hullp[::-1], up_)):
        for p_ in seq:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p_[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p_[0]-h[-2][0]) <= 0: h.pop()
            h.append(p_)
    skin.append(q.plate("fin_web", [(x, y+Y) for x, y in lo_[:-1]+up_[:-1]], 0, 12, F, soft=5))
    web = [(400, 420), (540, 250), (700, 245), (835, 300), (830, 365), (720, 455), (560, 535), (440, 500)]
    skin.append(q.plate("skirt", [(x, y+Y) for x, y in web], 0, 16, "#ecd8c4", soft=8))
    # zebra stripes over the upper half
    sl = []
    rnd = random.Random(4)
    for i, x in enumerate(range(445, 815, 37)):
        yt = 455-.5*(x-445)
        pts = a((x-48, yt-175, 0, 0), (x-20, yt-105, 0, 0), (x-12, yt-45, 0, 0), (x+18, yt+20, 0, 0))
        sl.append(q.T(f"z{i}", [(px+rnd.uniform(-9, 9), py, 0, 8) for px, py, _, _ in pts], ST))
    cut = [dict(s_, name=f"{s_['name']}c", points=[[p[0], p[1], 0, p[3]] for p in s_["points"]]) for s_ in sl]
    bars = []
    for s_ in cut:
        for j, (p0, p1) in enumerate(zip(s_["points"], s_["points"][1:])):
            ang = math.degrees(math.atan2(p1[1]-p0[1], p1[0]-p0[0]))
            bars.append(box(f"{s_['name']}_{j}", [(p0[0]+p1[0])/2, (p0[1]+p1[1])/2, 0], [math.dist(p0[:2], p1[:2])+1.2, 1.5, 40], ST, rotate=[0, 0, round(ang, 1)], round=.2))
    skin.append(banding("saddle", [mant], [q.plate("p", [(x, y+Y) for x, y in ((380, 330), (560, 200), (820, 240), (830, 320), (700, 420), (520, 500), (430, 420))], 0, 500, CD, soft=1)], CD, .2))
    skin.append(banding("zebra", [mant], bars, ST, .5))
    skin.append(q.T("lip", a((420, 325, 70, 11), (470, 390, 122, 11), (485, 470, 108, 11), (520, 500, 70, 11)), F, blend=2, mirror="z"))
    skin += [q.T("head", a((440, 420, 0, 80), (360, 430, 0, 88), (300, 450, 0, 66)), A, blend=14),
             q.E("eye_bump", 385, 400+Y, 55, 110, 100, 70, A, blend=12), q.E("eye_bump2", 385, 400+Y, -55, 110, 100, 70, A, blend=12),
             q.E("crown", 290, 385+Y, 0, 90, 80, 110, A, blend=18)]
    arms = [a((300, 420, 40, 36), (220, 470, 65, 28), (150, 535, 75, 20), (100, 610, 70, 13), (110, 680, 65, 8)),
            a((305, 450, 55, 37), (250, 520, 80, 29), (190, 585, 90, 20), (160, 660, 85, 13), (175, 720, 75, 8)),
            a((330, 470, 40, 38), (290, 550, 55, 30), (230, 620, 60, 21), (205, 700, 55, 13), (240, 750, 50, 8)),
            a((365, 470, 30, 37), (340, 555, 40, 29), (285, 625, 40, 20), (260, 710, 35, 13), (270, 765, 30, 9), (315, 750, 25, 7)),
            a((390, 470, 10, 36), (385, 560, 10, 28), (335, 615, 5, 19), (310, 690, 0, 11)),
            a((290, 430, -30, 32), (220, 500, -55, 24), (170, 590, -60, 16), (130, 640, -55, 8)),
            a((320, 450, -40, 32), (270, 540, -60, 24), (250, 630, -65, 15), (220, 660, -55, 8)),
            a((350, 460, -35, 32), (320, 550, -50, 22), (300, 640, -45, 13), (330, 690, -40, 8))]
    for i, p in enumerate(arms):
        arm = q.T(f"arm{i}", p, A if i % 2 else "#dca060", blend=6)
        skin.append(arm)
        if i < 4:
            marks = [box(f"m{j}", q.v(x, y, z), [9, 1.3, 9], ST, rotate=[0, 0, 45], round=.3) for j, (x, y, z, r) in enumerate(p[1:4])]
            skin.append(banding(f"arm_band{i}", [arm], marks, ST, .3))
    dark = []
    for n, look in (("eye", 1), ("eye2", -1)):
        s_, d_ = eye(q, n, 400, 424+Y, look*96, 52, "#cfd8d0", "#e3c494", look); skin += s_; dark += d_
    return q.model("Cuttlefish 40 cm: broad striped mantle with a wavy pale frill, big eyes and a bunch of short arms", [("Flesh", "flesh", [grp("body", skin)], {}), ("Obsidian_eye", "obsidian", dark, {})], head=(360, 355+Y, 0, 150))


@piece("nautilus")
def nautilus():
    # 24 cm with the tentacles
    X, Y = 966, 966
    q = Pic(X, Y, 455, 748, .24/735)
    W, O, H, HS, TC = "#ece2d2", "#cc6432", "#d68a48", "#f0e0c8", "#cfae94"
    def a(*p): return [(x+X, y+Y, z, r) for x, y, z, r in p]
    shellbody = [q.E("coil", 585+X, 425+Y, 0, 500, 525, 260, W),
                 q.E("chamber", 500+X, 520+Y, 0, 330, 330, 245, W, blend=60)]
    navel = [q.E("navel", 600+X, 385+Y, s*150, 120, 120, 130, "#d8b48c", mode="sub", blend=26) for s in (1, -1)]
    mouth = [q.E("mouth", 370+X, 540+Y, 0, 250, 280, 190, "#8a5a44", mode="sub", blend=8)]
    coil = grp("coil_", shellbody+navel+mouth)
    # flame stripes running from the navel outwards, on both faces
    bars = []
    def bar(n, p0, p1, w):
        x0, y0 = q.v(*p0)[:2]; x1, y1 = q.v(*p1)[:2]
        return box(n, [(x0+x1)/2, (y0+y1)/2, 0], [math.hypot(x1-x0, y1-y0)+w*.06, w*.1, 40], O, rotate=[0, 0, round(math.degrees(math.atan2(y1-y0, x1-x0)), 1)], round=.45)
    cx, cy = 600, 390
    for i, (ang, w, reach) in enumerate(((122, 30, 260), (102, 36, 270), (82, 30, 270), (60, 38, 270), (38, 32, 270), (17, 36, 270), (-5, 30, 265), (-27, 34, 260), (-49, 28, 255), (-70, 20, 215), (-92, 14, 170))):
        pt = lambda r, da: (cx+X+r*cs(ang+da), cy+Y-r*sn(ang+da))
        bars += [bar(f"a{i}", pt(62, 14), pt(150, 2), w*.6), bar(f"b{i}", pt(150, 2), pt(215, -6), w), bar(f"c{i}", pt(215, -6), pt(reach+40, -4), w*.85)]
    fat = [dict(s_) for s_ in shellbody]
    for s_ in fat:
        s_["size"] = [v+.6 for v in s_["size"]]; s_["color"] = O
    stripes = grp("stripes", [grp("skin", fat+[dict(n_) for n_ in navel+mouth]), grp("where", bars, mode="intersect")])
    seam_ = q.T("spiral", a((600, 385, 118, 8), (560, 330, 122, 9), (490, 300, 108, 10), (430, 310, 80, 9)), "#c9a080", blend=3, mirror="z")
    hood = [q.plate("hood", [(x+X, y+Y) for x, y in ((262, 488), (290, 440), (385, 330), (440, 300), (556, 392), (548, 425), (420, 468))], 0, 205, H, soft=38),
            q.T("hood_rim", a((262, 490, 70, 13), (350, 482, 108, 13), (470, 448, 112, 13), (558, 402, 105, 12)), HS, blend=2, mirror="z"),
            q.T("hood_edge", a((262, 488, 0, 14), (262, 490, 70, 13)), HS, blend=2, mirror="z")]
    rnd = random.Random(9)
    spots = [q.E(f"d{i}", x+X+rnd.uniform(-8, 8), y+Y+rnd.uniform(-6, 6), 108, d, d, 15, HS) for i, (x, y, d) in enumerate(((320, 448, 20), (355, 420, 16), (395, 385, 22), (430, 345, 16), (385, 450, 15), (425, 420, 20), (465, 395, 15), (460, 355, 14), (495, 425, 18), (510, 385, 13), (350, 462, 12), (300, 468, 14)))]
    flesh = [q.E("head", 440+X, 540+Y, 0, 180, 190, 170, TC, blend=8),
             q.E("eye_stalk", 482+X, 482+Y, 70, 110, 105, 90, "#ded0c0", blend=10)]
    tent = []
    ends = ((100, 478), (118, 525), (108, 580), (140, 612), (135, 668), (185, 690), (225, 742), (275, 712), (330, 748), (380, 720), (95, 640), (200, 560))
    for i, (ex, ey) in enumerate(ends):
        z = (-70, 55, -35, 75, 10, 45, -55, 65, 5, -20, 30, -5)[i]
        sx, sy = 430-(i % 3)*12, 490+min(i, 9)*12
        wig = 22 if i % 2 else -22
        m1 = (sx+(ex-sx)*.35, sy+(ey-sy)*.35-wig*.6); m2 = (sx+(ex-sx)*.7, sy+(ey-sy)*.7+wig)
        tent.append(q.T(f"t{i}", a((sx, sy, z*.4, 23), (*m1, z, 16), (*m2, z*1.1, 11), (ex, ey, z, 7)), TC if i % 3 else "#b98a6c", blend=3))
    skin, dark = [], []
    for n, look in (("eye", 1), ("eye2", -1)):
        s_, d_ = eye(q, n, 484+X, 486+Y, look*122, 56, "#cfc8ba", "#f0e8da", look); skin += s_; dark += d_
    return q.model("Nautilus 24 cm: coiled white shell with rust flame stripes, a leathery hood, one big eye each side and many thin tentacles", [("Shell", "shell", [coil, stripes, seam_], {}), ("Flesh", "flesh", [grp("body", flesh+hood+spots+skin), grp("tentacles", tent)], {}), ("Obsidian_eye", "obsidian", dark, {})], head=(440+X, 300+Y, 0, 170))


def jointed(q, n, pts, C, TIP=None, gap=.86, blend=0.0):
    """A leg of joints: each piece swells and ends a little thinner than the next one begins. pts: (px, py, z, r)."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        last = i == len(pts)-2
        mid = tuple((a[j]+b[j])/2 for j in range(3))
        r1 = b[3] if last else b[3]*gap
        out.append(q.T(f"{n}{i}", [a, (*mid, (a[3]+r1)/2*(1.06 if not last else 1)), (*b[:3], r1)], (TIP or C) if last else C, blend=blend))
    return out


def claw(q, n, base, tip, r, C, TC, lower=1, z=None):
    """A pincer from `base` to `tip` (px, py, z): a swollen palm with two curved fingers that meet at the tips."""
    bx_, by_, bz = base; tx, ty, tz = tip
    dx, dy, dz = tx-bx_, ty-by_, tz-bz; l = math.hypot(dx, dy); nx, ny = -dy/l*lower, dx/l*lower
    at = lambda t, off, rr: (bx_+dx*t+nx*off, by_+dy*t+ny*off, bz+dz*t, rr)
    return [q.T(f"{n}_palm", [at(0, 0, r*.55), at(.3, 0, r), at(.55, 0, r*.82)], C),
            q.T(f"{n}_fix", [at(.45, r*.42, r*.5), at(.74, r*.66, r*.34), at(1.0, r*.14, r*.11)], TC, blend=3),
            q.T(f"{n}_mov", [at(.42, -r*.45, r*.46), at(.74, -r*.62, r*.30), at(.98, -r*.06, r*.11)], TC, blend=3)]


@piece("hermit_crab")
def hermit_crab():
    # 14 cm over the shell and legs
    q = Pic(0, 0, 450, 770, .14/800)
    S1, S2, S3, C, CD, TC = "#f4e4c8", "#d8a878", "#e8d2ae", "#e0663a", "#b04824", "#fac8a0"
    whorls = [("w0", 495, 345, 0, 390, 300, 330, -22), ("w1", 318, 425, -20, 200, 275, 235, -28), ("w2", 222, 440, -25, 140, 190, 170, -22),
              ("w3", 165, 422, -25, 90, 128, 115, -18), ("w4", 128, 408, -25, 56, 80, 72, -15), ("w5", 102, 400, -25, 34, 40, 38, -15)]
    shl = [q.E(n, x, y, z, w, h, d, S1 if i % 2 == 0 else S3, rot=r) for i, (n, x, y, z, w, h, d, r) in enumerate(whorls)]
    opening = q.E("aperture", 615, 500, 40, 380, 190, 330, "#a8744c", rot=22, mode="sub", blend=4)
    shell_ = [grp("whorls", shl[1:]+[grp("last", [shl[0], opening])])]
    # bands along the spiral and across it
    fat = [dict(s_, color=S2, size=[v+.5 for v in s_["size"]], name=s_["name"]+"f") for s_ in shl]
    bars = [q.E(f"b{i}", x, y, 0, w, 500, 700, S2, rot=r) for i, (x, y, w, r) in enumerate(((565, 300, 24, 35), (500, 300, 20, 25), (432, 320, 24, 16), (372, 340, 18, 8), (262, 420, 18, -14), (195, 430, 13, -18), (146, 415, 10, -18)))]
    bars += [q.E(f"c{i}", 400, y, 0, 800, 22, 700, S2, rot=r) for i, (y, r) in enumerate(((290, -18), (430, -8)))]
    shell_.append(grp("bands", [grp("skin", [grp("rest", fat[1:]), grp("last", [fat[0], dict(opening)])]), grp("where", bars, mode="intersect")]))
    body = [q.T("thorax", [(520, 450, 10, 75), (585, 445, 60, 68), (640, 420, 80, 44)], C),
            q.T("face", [(625, 400, 80, 30), (640, 445, 105, 24), (645, 480, 110, 16)], C, blend=6),
            q.T("under", [(430, 440, 20, 60), (540, 480, 40, 55)], CD, blend=8)]
    for i, (ex, ey, z) in enumerate(((598, 390, 118), (668, 380, 100))):
        body.append(q.T(f"stalk{i}", [(ex+8, ey+40, z-35, 15), (ex, ey, z, 13)], CD))
    dark = [q.E("eye_l", 598, 388, 122, 34, 34, 34, EYE), q.E("eye_r", 668, 378, 104, 34, 34, 34, EYE),
            q.E("glint_l", 590, 379, 138, 9, 9, 9, WHITE), q.E("glint_r", 660, 369, 120, 9, 9, 9, WHITE)]
    body += [q.T("ant_r", [(650, 440, 110, 9), (740, 400, 130, 7), (820, 365, 125, 6), (890, 357, 110, 5)], C),
             q.T("ant_r2", [(660, 440, 105, 8), (770, 430, 80, 7), (830, 480, 60, 6), (872, 530, 40, 5)], C),
             q.T("ant_l", [(625, 445, 115, 8), (600, 500, 150, 6), (615, 545, 160, 5)], CD)]
    legs = []
    legs += jointed(q, "l1", [(505, 470, 60, 36), (445, 480, 120, 33), (400, 565, 150, 29), (290, 630, 165, 24), (182, 688, 160, 5)], C)
    legs += jointed(q, "l2", [(525, 490, 70, 34), (490, 500, 135, 32), (440, 590, 165, 27), (380, 690, 180, 22), (310, 768, 175, 5)], C)
    legs += jointed(q, "r1", [(650, 470, 30, 34), (740, 440, -10, 30), (805, 500, -30, 27), (835, 610, -20, 20), (800, 692, -10, 5)], C)
    legs += jointed(q, "r2", [(600, 480, -40, 32), (680, 470, -90, 28), (745, 540, -105, 23), (740, 640, -95, 17), (700, 700, -90, 5)], C)
    legs += jointed(q, "a1", [(570, 480, 80, 40), (560, 505, 150, 42), (575, 565, 190, 46)], C)
    legs += claw(q, "cl1", (580, 560, 195), (525, 755, 185), 68, C, TC)
    legs += jointed(q, "a2", [(640, 455, 90, 36), (695, 475, 135, 38), (735, 545, 150, 42)], C)
    legs += claw(q, "cl2", (738, 535, 155), (672, 735, 140), 55, C, TC)
    return q.model("Hermit crab 14 cm: red crab peering out of a banded spiral shell, two stout pincers and jointed walking legs", [("Shell", "shell", shell_, {}), ("Flesh", "flesh", [grp("body", body), grp("legs", legs)], {}), ("Obsidian_eye", "obsidian", dark, {})], mount="ground", head=(500, 215, 0, 200))


@piece("king_crab")
def king_crab():
    # 1.2 m leg span
    X = 966
    q = Pic(X, 0, 479, 742, 1.2/815)
    C, C2, TC, BL = "#ea5c36", "#d24a28", "#ffdcae", "#f8cca2"
    def a(*p): return [(x+X, y, z, r) for x, y, z, r in p]
    cx = 479+X
    cara = [q.E("dome", cx, 378, 0, 292, 172, 250, C), q.E("underside", cx, 425, 10, 250, 110, 200, BL, blend=16),
            q.E("front", cx, 392, 75, 150, 100, 130, C, blend=18), q.E("hump", cx, 335, -20, 160, 110, 150, C, blend=30)]
    groove = grp("grooves", [q.T("g0", [(cx-95, 330, 80, 8), (cx-55, 385, 120, 8), (cx-15, 405, 135, 8)], C2, mirror="x"),
                             q.T("g1", [(cx-50, 300, 80, 7), (cx-25, 345, 120, 7), (cx-30, 385, 135, 7)], C2, mirror="x")], mode="seam", blend=.5)
    spines = []
    rnd = random.Random(6)
    for i, (dx, py, z) in enumerate(((0, 290, -10), (45, 298, 10), (90, 315, 15), (125, 345, 25), (142, 385, 30), (40, 300, -75), (95, 325, -70), (130, 370, -55), (25, 320, 85), (80, 345, 85), (0, 355, 112), (55, 390, 118), (25, 455, 110))):
        for s in ((1,) if dx == 0 else (1, -1)):
            base = q.v(cx+s*dx*.97, py+6, z*.95)
            v = (s*dx/146, max(.2, (400-py)/90), z/125); l = math.hypot(*v)
            spines.append(q.cone(f"sp{i}_{s}", base, [c/l for c in v], 2.6, 1.3, TC if i % 2 else C, tip=.2, blend=.5))
    legs, knobs = [], []
    def both(n, pts, TIP):
        for s, side in ((-1, "l"), (1, "r")):
            p = [(cx+s*(479-x), y, z, r) for x, y, z, r in pts]
            legs.extend(jointed(q, f"{side}{n}", p, C, TIP, gap=.82))
            for j in (1, 2, 3):
                if j < len(p)-1:
                    x, y, z, r = p[j]
                    knobs.append(q.cone(f"{side}{n}_k{j}", q.v(x, y-r*.6, z), [s*.35, .94, 0], 2.2, 1.0, TC, tip=.3))
    both("back", ((360, 340, -70, 27), (300, 300, -135, 25), (245, 287, -170, 22), (200, 310, -185, 17), (178, 355, -180, 5)), C2)
    both("mid1", ((350, 375, -40, 33), (255, 345, -75, 31), (175, 342, -90, 27), (110, 410, -95, 22), (70, 462, -90, 19), (88, 515, -80, 5)), "#cc4426")
    both("mid2", ((350, 400, 10, 34), (245, 400, 25, 32), (165, 420, 35, 28), (112, 500, 40, 24), (82, 590, 45, 20), (138, 665, 45, 5)), "#cc4426")
    both("front", ((375, 430, 55, 36), (290, 455, 105, 33), (215, 470, 130, 30), (212, 570, 145, 25), (222, 680, 150, 20), (298, 740, 145, 5)), "#cc4426")
    for s, side in ((-1, "l"), (1, "r")):
        p = [(cx+s*(479-x), y, z, r) for x, y, z, r in ((405, 450, 75, 34), (325, 495, 160, 36), (295, 555, 195, 40))]
        legs += jointed(q, f"{side}arm", p, C, C, gap=.84)
        m = (lambda x: cx+s*(479-x))
        legs += claw(q, f"{side}claw", (m(302), 560, 198), (m(460), 662, 190), 54, C, TC, lower=1 if s < 0 else -1)
    face = [q.T(f"jaw{i}", [(cx+s*18, 430, 112, 15), (cx+s*26, 468, 125, 11), (cx+s*14, 500, 122, 6)], C2) for i, s in enumerate((-1, 1))]
    face += [q.T(f"stalk{i}", [(cx+s*30, 420, 100, 17), (cx+s*31, 413, 132, 15)], TC) for i, s in enumerate((-1, 1))]
    face += [q.T("rostrum", [(cx, 385, 115, 14), (cx, 372, 150, 9), (cx, 350, 165, 5)], TC)]
    dark = [q.E(f"eye{i}", cx+s*31, 413, 140, 25, 25, 20, EYE) for i, s in enumerate((-1, 1))] + [q.E(f"glint{i}", cx+s*31-5, 408, 150, 7, 7, 6, WHITE) for i, s in enumerate((-1, 1))]
    return q.model("King crab 1.2 m across: a spiny red domed shell, long jointed spiny legs and two pale-tipped pincers", [("Shell", "shell", [grp("body", cara+[groove]+spines+face), grp("legs", legs), grp("knobs", knobs)], {}), ("Obsidian_eye", "obsidian", dark, {})], mount="ground", head=(cx, 285, 0, 250))


@piece("horseshoe_crab")
def horseshoe_crab():
    # 55 cm with the tail spike; head to the front left
    C, C2, RIM, D, SP = "#a89862", "#948452", "#e0a45e", "#705c38", "#9a6840"
    k = .55/100
    def dome(n, x, z, w, h, d, c, y=0, **kw): return ball(n, [x, y, z], [w, h, d], c, **kw)
    floor = lambda: box("floor", [0, -20, 0], [200, 40, 200], D, mode="sub")
    # prosoma: horseshoe seen from above, +x toward the tail
    head = grp("prosoma", [
        dome("rim", -24, 0, 50, 7, 56, RIM, y=1.6),
        dome("shield", -23, 0, 47.5, 27, 53, C, y=1.0),
        dome("bay", 4.5, 0, 24, 60, 32, C, y=0, mode="sub", blend=1),
        floor()])
    horns = [{"name": "horn", "points": [[-12, 2.6, 24.5, 3.4], [-1, 2.2, 24, 2.2], [5.5, 2.0, 22, .8]], "color": C, "blend": 1.5, "curvature": 1, "mirror": "z"}]
    crests = [{"name": "crest", "points": [[-38, 10.4, 0, 1.1], [-24, 13.8, 0, 1.4], [-8, 10.4, 0, 1.2]], "color": C2, "blend": 1.2, "curvature": 1},
              {"name": "ridge", "points": [[-31, 9.2, 11, .9], [-20, 12.3, 13.5, 1.1], [-7, 9.2, 17, .9]], "color": C2, "blend": 1.0, "curvature": 1, "mirror": "z"},
              rod("thorn", [-30, 9, 11], [-25, 13.3, 12.5], .9, SP, round_=1, mirror="z"), rod("thorn2", [-17, 12.1, 13.8], [-12, 14.4, 15], .9, SP, round_=1, mirror="z"),
              ball("eye", [-22, 10.4, 17], [5, 3, 3], D, mirror="z")]
    belly = [grp("opisthosoma", [
        dome("plate", 4, 0, 34, 17, 37, C, y=.8),
        dome("edge", 4, 0, 36, 4.4, 39, C2, y=1.3),
        floor()])]
    spines = [rod(f"sp{i}", [x, 1.8, z], [x+4.4, 1.8, z+2.6], 1.0, SP, round_=1, mirror="z") for i, (x, z) in enumerate(((2, 18.6), (6.5, 17.6), (10.5, 15.8), (14, 13.2), (17, 10)))]
    seams = grp("seams", [rod("hinge0", [-9, 11.6, 0], [-3.5, 9, 19], .55, D, round_=1, mirror="z"),
                          rod("mid0", [-6, 10.2, 6.5], [15, 6.6, 4], .5, D, round_=1, mirror="z")], mode="seam", blend=.8)
    lines = grp("lines", [{"name": "hinge", "points": [[-3, 6.2, 20.5, .7], [-9, 12.2, 11, .7], [-7.5, 12.2, 0, .7], [-9, 12.2, -11, .7], [-3, 6.2, -20.5, .7]], "color": RIM, "blend": 0, "curvature": 1}])
    tail = [{"name": "telson", "points": [[18, 3.6, 0, 3.0], [34, 2.6, 0, 1.9], [50, 1.6, 0, 1.0], [62, .9, 0, .65]], "color": SP, "blend": 1.0, "curvature": 1},
            ball("joint", [18, 3.4, 0], [9, 6, 8], C2, blend=1.5)]
    legs = [rod(f"leg{i}", [x, 2.2, 14], [x-3, 1.2, 22], 1.3, D, round_=1, mirror="z") for i, x in enumerate((-30, -22, -14))]
    shapes = [head, grp("abdomen", belly+spines), *horns, *crests, *tail, *legs, lines]
    q = Pic(0, 0, 0, 0, k/10)
    about, out, tags = q.model("Horseshoe crab 55 cm: a smooth olive horseshoe shield, spined hind plate and a long spike of a tail", [("Shell", "shell", [grp("body", shapes), seams], {})], mount="ground")
    for l in out: l["rotate"] = [0, 22, 0]
    return about, out, tags


@piece("crayfish")
def crayfish():
    # 18 cm from claws to tail fan; built head toward +z, then turned to look front left
    C, C2, D, L = "#cc4e2a", "#b04022", "#842c18", "#ee8656"
    k = .18/112
    def T(n, pts, c, blend=0.0, **kw): return {"name": n, "points": [list(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **kw}
    body = [T("carapace", [(0, 17, 30, 4.2), (0, 17.5, 22, 9), (0, 18, 10, 10.8), (0, 18, -2, 9.8)], C),
            T("rostrum", [(0, 20, 27, 2.6), (0, 21, 34, 1.4), (0, 22.5, 39, .7)], D, blend=1.5),
            T("cheeks", [(0, 14, 24, 4), (0, 13.5, 10, 6.5), (0, 14, 0, 5)], C2, blend=3),
            grp("neck_groove", [box("g", [0, 24, 11], [30, 14, .9], D, rotate=[-35, 0, 0])], mode="seam", blend=.8)]
    tail = []
    for i, (z, y, r) in enumerate(((-6, 18, 8.6), (-11.5, 18.6, 8.0), (-17, 18.6, 7.3), (-22.5, 17.8, 6.5), (-27.5, 16.4, 5.7), (-32, 14.6, 4.9))):
        tail.append(ball(f"seg{i}", [0, y, z], [r*2.25, r*2.0, 7.8], C if i % 2 == 0 else "#da5c34"))
        tail.append(ball(f"rim{i}", [0, y, z-2.4], [r*2.36, r*2.1, 2.2], D))
        tail.append(rod(f"flap{i}", [r*.6, y-r*.5, z], [r*1.0, y-r*1.2, z-1.2], 1.3, C2, round_=1, mirror="x"))
    fan = [ball("telson", [0, 12.6, -40], [8, 2.6, 13], C, rotate=[-18, 0, 0]),
           grp("uro", [ball("u1", [0, 0, -6.5], [6, 2.2, 14], L)], at=[2.5, 13, -34], rotate=[-18, -24, 0], mirror="x"),
           grp("uro2", [ball("u2", [0, 0, -6], [5.4, 2.0, 13], C2)], at=[4, 13.6, -33], rotate=[-14, -52, 0], mirror="x")]
    arms = [T("shoulder", [(5, 15, 24, 3.3), (13, 16, 31, 2.9)], C2, mirror="x"), T("elbow", [(13, 16, 31, 3.0), (19, 15, 36, 3.9), (21, 13, 42, 3.4)], C, mirror="x"),
            T("palm", [(21, 13, 42, 4.0), (22, 11.5, 50, 8.4), (20, 10.5, 58, 6.2)], C, mirror="x"),
            T("finger_out", [(23.5, 10.5, 57, 4.4), (25, 8.5, 66, 2.9), (19.4, 7, 76, 1.1)], "#dc4c24", blend=1.2, mirror="x"),
            T("finger_in", [(17, 10.5, 56, 3.6), (13, 9, 65, 2.4), (17.6, 7, 75, 1.0)], "#dc4c24", blend=1.2, mirror="x")]
    legs = []
    for i, (z0, zk, zf, xk, xf) in enumerate(((17, 24, 31, 17, 20), (11, 14, 17, 21, 26), (5, 2, -1, 22, 28), (-1, -9, -17, 19, 24))):
        legs += [T(f"femur{i}", [(5, 13, z0, 2.3), (xk*.62, 17.5, (z0+zk)/2, 1.9), (xk, 16, zk, 1.6)], C2, mirror="x"),
                 T(f"shin{i}", [(xk, 16, zk, 1.9), ((xk+xf)/2+2, 9, (zk+zf)/2, 1.4), (xf, 4.5, zf, 1.2)], C, mirror="x"),
                 T(f"foot{i}", [(xf, 4.5, zf, 1.4), (xf+1, 2, zf+.5, 1.0), (xf+2.4, .7, zf+1.5, .7)], D, mirror="x")]
    feelers = [T("antenna", [(3, 18, 30, 1.0), (13, 26, 46, .8), (27, 22, 60, .7), (38, 12, 68, .62)], L, mirror="x"),
               T("antennule", [(1.5, 19, 31, .9), (4, 24, 40, .7), (6, 24, 49, .6)], D, mirror="x"),
               T("maxilliped", [(2.5, 12, 24, 1.8), (4, 9, 31, 1.3), (2.5, 8, 35, .9)], C2, mirror="x")]
    stalks = [T("stalk", [(4, 19.5, 25, 2.2), (6.6, 21, 28.5, 1.7)], C2, mirror="x")]
    dark = [ball("eye", [7, 21.3, 29.2], [3.8, 3.8, 3.8], EYE, mirror="x"), ball("glint", [8, 22.4, 30.6], [.9, .9, .9], WHITE, mirror="x")]
    q = Pic(0, 0, 0, 0, k/10)
    about, out, tags = q.model("Crayfish 18 cm: red-brown with a domed head shield, ringed tail ending in a fan, two big pincers, eight walking legs and long feelers",
                               [("Shell", "shell", [grp("body", body+tail+fan+stalks), grp("limbs", arms+legs+feelers)], {}), ("Obsidian_eye", "obsidian", dark, {})], mount="ground")
    for l in out: l["rotate"] = [0, -58, 0]
    return about, out, tags


# ================================================================== chrysanthemum: bush 52 cm, heads 12 cm of pointed curving petals
def mum_head(n, at, rot, s, turn):
    """Four stacked shallow bowls, each notched into pointed petals; the upper ones smaller, steeper and curving inward."""
    bowls = []
    for i, (y0, R, H, num, c) in enumerate(((0, .063, .018, 16, "#f4ae16"), (.005, .054, .032, 15, "#ffc222"), (.011, .042, .040, 14, "#ffd232"), (.017, .029, .038, 12, "#ffe04c"))):
        t = .0075
        prof = [[R*.22, 0], [R*.72, H*.34], [R, H*.80], [R*.97 if i else R*1.02, H]]
        kids = [lathe("out", [0, 0, 0], [[r*s, y*s] for r, y in prof], c),
                lathe("in", [0, 0, 0], [[r*s, (y+t)*s] for r, y in prof]+[[prof[-1][0]*s, (H+t*3)*s]], c, mode="sub")]
        for j in range(num):
            a = j*360/num
            kids.append(ball(f"cut{j}", [R*1.05*s*sn(a), H*.6*s, R*1.05*s*cs(a)], [2*math.pi*R/num*.62*s, (H+.05)*2*s, R*.95*s], c, rotate=[0, round(a, 2), 0], mode="sub"))
        bowls.append(grp(f"bowl{i}", kids, at=[0, y0*s, 0], rotate=[0, turn+i*11.5, 0]))
    bowls.append(ball("button", [0, .023*s, 0], [.032*s, .034*s, .032*s], "#e79a10"))
    bowls.append(ball("heart", [0, .006*s, 0], [.036*s, .022*s, .036*s], "#eea416"))
    return grp(n, bowls, at=P(*at), rotate=P(*rot))


@piece("chrysanthemum")
def chrysanthemum():
    # life size: bush 52 cm wide, 47 cm high; heads 12 cm
    heads = [((-.085, .360, -.075), (26, -18, 0), 1.12), ((.095, .368, -.085), (24, 22, 0), 1.08), ((-.180, .260, .000), (46, -48, 0), 1.10), ((.182, .268, -.008), (44, 46, 0), 1.10),
             ((.002, .292, .045), (48, 4, 0), 1.24), ((-.085, .178, .120), (58, -22, 0), 1.12), ((.100, .172, .115), (56, 30, 0), 1.12)]
    fl, lf = [], []
    for i, (at, rot, s) in enumerate(heads):
        fl.append(mum_head(f"head{i}", at, rot, s, i*7))
        lf.append(stem(f"stem{i}", [(at[0]*.15, .02, at[2]*.15), (at[0]*.6, at[1]*.6, at[2]*.6-.015), (at[0], at[1]+.006, at[2]-.004)], .007, .007, m=1))
        lf.append(ball(f"calyx{i}", [at[0], at[1]+.003, at[2]-.002], [.040, .030, .040], G2))
    for i, p in enumerate(((-.245, .325, -.02), (.190, .385, -.03))):
        lf.append(stem(f"bstem{i}", [(p[0]*.2, .06, p[2]*.2), (p[0]*.7, p[1]*.75, p[2]*.7), p], .006, .005, m=1))
        fl.append(ball(f"bud{i}", [p[0], p[1]+.008, p[2]], [.040, .036, .040], "#f2ae1c"))
        fl.append(ball(f"budtip{i}", [p[0], p[1]+.024, p[2]], [.022, .018, .022], "#ffd040"))
        lf.append(ball(f"budcup{i}", [p[0], p[1]-.004, p[2]], [.032, .024, .032], G2))
    for i in range(6):
        yaw = i*60+12; base = [.05*sn(yaw), .07+.03*(i % 2), .05*cs(yaw)]
        lf.append(lobed(f"low{i}", base, yaw, 8+16*(i % 2), .21, [G2, "#56943a"][i % 2]))
        lf.append(rod(f"ls{i}", [0, .02, 0], base, .006, G2, round_=1))
    for i, yaw in enumerate((-30, 34, 100, -104)):
        base = [.07*sn(yaw), .17, .07*cs(yaw)]
        lf.append(lobed(f"high{i}", base, yaw, -4, .17, ["#4c8c36", GREEN][i % 2]))
        lf.append(rod(f"hs{i}", [0, .02, 0], base, .006, G2, round_=1))
    for i, (x, y, z, yaw) in enumerate(((0, .29, -.06, 0), (-.08, .24, -.02, -70), (.09, .24, -.02, 70), (.0, .20, .05, 10), (-.02, .26, -.08, 180), (.02, .13, .09, -20))):
        lf.append(lobed(f"fill{i}", [x, y, z], yaw, 14, .15, [GREEN, G2, "#56943a"][i % 3]))
        lf.append(rod(f"fs{i}", [0, .02, 0], [x, y, z], .006, G2, round_=1))
    return plant("Chrysanthemum bush: seven golden heads of pointed petals curving up in layers round a tight button, two buds, lobed leaves, on a patch of soil.",
                 soil=mound(.19, .04, 7, 3), leaf=lf, flower=fl)


run(__file__)
