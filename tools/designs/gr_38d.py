"""Grow sheet 38, rows 7-8: sixteen fish, and the deck chair again.

A fish is drawn in the pixels of its own reference picture (side view, head left). It is built in units of 1/100 of its
length, the nose toward local +z. The body is a round spline with the picture's own side outline, cut to thickness by a
long flat ellipsoid; the layer is scaled evenly to life size and turned so the flank faces +z."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

EYE, WHITE = "#141414", "#f4f2ea"


def hull(pts):
    """Convex hull, counter-clockwise."""
    pts = sorted(set(pts))
    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 1e-9: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts)+half(pts[::-1])


class Fish:
    def __init__(s, x0, x1, mid, length, width, stations, color, sway=2.5):
        """x0, x1: picture x of nose and tail tip; mid: picture y of the midline; length and width of the body in metres;
        stations: (picture x, top y, bottom y)."""
        s.x0, s.f, s.mid, s.s, s.color = x0, 100/(x1-x0), mid, length/100, color
        s.st = []
        for px, top, bot in stations:
            z, t, b = s.z(px), s.y(top), s.y(bot)
            s.st.append((z, (t+b)/2, (t-b)/2))
        s.w = width/s.s/2   # half thickness of the thickest part
        s.zw, s.a = s.z(x0+.40*(x1-x0)), 58   # where it is thickest, and how fast it thins to both ends
        s.sway = sway*.5
        s.low = min(yc-r for _, yc, r in s.st)
        s.body, s.cuts, s.fins, s.eyes = [grp("flesh", [s.tube("skin", color), s.hull(color)])], [], [], []
        s.extra = {}
    def z(s, px): return 50-(px-s.x0)*s.f
    def y(s, py): return (s.mid-py)*s.f
    def p(s, px, py): return (s.z(px), s.y(py))
    def bend(s, z): return s.sway*max(0, (-z-5)/45)**2
    def at(s, px):
        """(centre height, radius) of the body at picture x."""
        z = s.z(px); st = s.st
        if z >= st[0][0]: return st[0][1], st[0][2]
        for a, b in zip(st, st[1:]):
            if b[0] <= z <= a[0]:
                t = (a[0]-z)/(a[0]-b[0]); return a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t
        return st[-1][1], st[-1][2]
    def side(s, px, py):
        """Half width of the body (local) at a picture point."""
        yc, r = s.at(px); w = s.w*math.sqrt(max(1-((s.z(px)-s.zw)/s.a)**2, .05))
        return min(math.sqrt(max(r*r-(s.y(py)-yc)**2, (.25*r)**2)), w)+s.bend(s.z(px))*.5
    def hull(s, c, level=0):
        """The thickness: what of the round body lies inside this long flat ellipsoid stays."""
        g = 2*(s.w+.1*level)
        return ball("thickness", P(0, 0, s.zw), P(g, 400, 2*s.a+.2*level), c, mode="intersect", blend=s.w*.85)
    def tube(s, n, c, k=1.0, add=0.0):
        return {"name": n, "points": [P(s.bend(z), yc, z, r*k+add) for z, yc, r in s.st], "color": c, "blend": 0, "curvature": 1}

    # ---- colours lying in the skin
    def under(s, n, line, c, level=1, R=45):
        """Colour everything above the picture line `line`."""
        pts = [(s.x0-90, line[0][1]), *line, (s.x0+100/s.f+90, line[-1][1])]
        cut = {"name": "below", "points": [P(0, s.y(py)-R, s.z(px), R) for px, py in pts], "color": c, "blend": 0, "curvature": 1, "mode": "sub"}
        s.body.append(grp(n, [s.tube("skin", c, 1+.008*level, .1*level), s.hull(c, level), cut]))
    def below(s, n, line, c, level=1, R=45):
        pts = [(s.x0-90, line[0][1]), *line, (s.x0+100/s.f+90, line[-1][1])]
        cut = {"name": "above", "points": [P(0, s.y(py)+R, s.z(px), R) for px, py in pts], "color": c, "blend": 0, "curvature": 1, "mode": "sub"}
        s.body.append(grp(n, [s.tube("skin", c, 1+.008*level, .1*level), s.hull(c, level), cut]))
    def prism(s, n, pts, c, half=45, **k):
        """Convex outline in picture points, drawn through the whole width."""
        g = poly(n, hull([tuple(P(*s.p(*q))) for q in pts]), -half, half, c, **k); g["rotate"] = [0, -90, 0]; return g
    def patches(s, n, shapes, c, level=2):
        s.body.append(grp(n, [s.tube("skin", c, 1+.008*level, .1*level), s.hull(c, level), grp("where", shapes, mode="intersect")]))
    def dots(s, n, pts, c, level=2):
        """pts: (picture x, y, diameter in picture pixels[, stretch along the fish])."""
        sh = []
        for i, (px, py, d, *w) in enumerate(pts):
            sh.append(cyl(f"dot{i}", P(0, s.y(py), s.z(px)), d*s.f/2, 90, c, axis="x"))
            if w: sh[-1] = ball(f"dot{i}", P(0, s.y(py), s.z(px)), P(90, d*s.f, d*w[0]*s.f), c)
        s.patches(n, sh, c, level)
    def strip(s, n, a, b, th, half=45):
        (z0, y0), (z1, y1) = s.p(*a), s.p(*b)
        return box(n, P(0, (y0+y1)/2, (z0+z1)/2), P(2*half, th, math.hypot(z1-z0, y1-y0)+th*.7), s.color,
                   rotate=[round(-math.degrees(math.atan2(y1-y0, z1-z0)), 3), 0, 0])

    # ---- grooves and cuts
    def groove(s, n, pts, c, th=.7, depth=.7):
        """A line cut into both flanks along picture points (gill cover, mouth, scale rows)."""
        sh = [dict(s.strip(f"{n}{i}", a, b, th), color=c) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
        s.cuts.append(grp(n, sh, mode="seam", blend=depth))
    def bite(s, pts, c):
        """An open mouth: the outline is cut right through."""
        s.cuts.append(dict(s.prism("bite", pts, c), mode="sub"))

    # ---- fins, eyes and the rest
    def fin(s, n, quads, c, rc=None, rays=7, t=1.1, side=None, spread=0.0, yaw=0.0, layer=None):
        """quads: (base x, base y, tip x, tip y) from the front of the fin to the back, in picture pixels.
        side=(x, y): a paired fin, standing on the flank there (mirrored); spread: how far its free end stands out, degrees."""
        h = t/2
        pts = [(s.p(q[0], q[1]), s.p(q[2], q[3])) for q in quads]
        s.low = min([s.low, *(p[1] for q in pts for p in q)])
        zc = sum(a[0]+b[0] for a, b in pts)/(2*len(pts))
        if side: zc = s.z(side[0])
        kids = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            h4 = hull([tuple(P(z-zc, y)) for z, y in (a[0], a[1], b[1], b[0])])
            g = poly(f"web{i}", h4, -h, h, c); g["rotate"] = [0, -90, 0]; kids.append(g)
        for j in range(rays):
            u = (j+.5)/rays*(len(pts)-1); i = min(int(u), len(pts)-2); w = u-i
            (z0, y0), (z1, y1) = [tuple(pts[i][e][d]*(1-w)+pts[i+1][e][d]*w for d in (0, 1)) for e in (0, 1)]
            l = math.hypot(z1-z0, y1-y0)
            if l > 2: kids.append(box(f"ray{j}", P(0, y0+(y1-y0)*.52, z0+(z1-z0)*.52-zc), P(2*h*1.5, .55, l*.86), rc or shade(c, .82),
                                      rotate=[round(-math.degrees(math.atan2(y1-y0, z1-z0)), 3), 0, 0]))
        if side:
            x = s.side(*side)+h*.5
            g = grp(n, kids, at=P(x, 0, zc), mirror="x")
            if spread: g["rotate"] = [0, round(-spread, 3), 0]
        else:
            slope = (s.bend(zc-2)-s.bend(zc+2))/4
            g = grp(n, kids, at=P(s.bend(zc), 0, zc), rotate=[0, round(-math.degrees(math.atan(slope))+yaw, 3), 0])
        (s.fins if layer is None else s.extra.setdefault(layer, [])).append(g)
    def eye(s, px, py, d, iris, rim=None, mirror="x"):
        d = d*s.f*1.12; x = s.side(px, py); z, y = s.p(px, py); k = 1
        def disc(n, out, dia, thick, c): return ball(n, P(x+out/k, y, z), P(thick/k, dia, dia), c, mirror=mirror)
        if rim: s.body.append(disc("socket", -.15*d, 1.3*d, .55*d, rim))
        s.body.append(disc("iris", 0, d, .55*d, iris))
        s.eyes.append(disc("pupil", .2*d, .58*d, .3*d, EYE))
        s.eyes.append(ball("glint", P(x+.34*d/k, y+.13*d, z+.12*d), P(.1*d/k, .15*d, .15*d), WHITE, mirror=mirror))
        s.head = (px, py)
    def line3(s, n, pts, c, mirror="x"):
        """A barbel or rod: (x local, picture x, picture y, radius)."""
        s.low = min([s.low, *(s.y(py)-r for _, _, py, r in pts)])
        return {"name": n, "points": [P(x, s.y(py), s.z(px), r) for x, px, py, r in pts], "color": c, "blend": 0, "curvature": 1, **({"mirror": mirror} if mirror else {})}

    def done(s, about, flat=False, layers=()):
        L = s.s
        groups = [("Fish", "fish", [grp("body", s.body+s.cuts), *s.fins], None), ("Obsidian_eye", "obsidian", s.eyes, None)]
        groups += [(n, m, sh, None) for n, m, sh in layers]
        if flat:   # lies on its blind side, the eyes up
            w = s.w+.45
            mid = sum(yc for _, yc, _ in s.st)/len(s.st)
            place = {"position": P(0, w*L, mid*L), "rotate": [-90, 0, 90]}
        else:
            place = {"position": P(0, -(s.low-.05)*L, 0), "rotate": [0, -90, 0]}
        out = [dict(layer(n, m, sh), scale=P(L, L, L), **place) for n, m, sh, _ in groups if sh]
        px, py = s.head; yc, r = s.at(px); wid = 2*s.side(px, s.mid-yc/s.f)*L
        head = [-s.z(px)*L, place["position"][1]+(yc+r)*L*.8 if not flat else 2*place["position"][1], 0 if not flat else place["position"][2]-s.y(py)*L]
        return about, out, {"mount": "water", "sockets": {"head": {"takes": "head", "at": P(*head), "size": round(wid, 4)}}}


def shade(c, f): return "#"+"".join(f"{max(0, min(255, round(int(c[i:i+2], 16)*f))):02x}" for i in (1, 3, 5))
def scatter(seed, x0, x1, top, bot, nx, ny, d, stretch=None):
    """A loose grid of markings between two picture lines (functions of x)."""
    r = random.Random(seed); out = []
    for i in range(nx):
        for j in range(ny):
            x = x0+(x1-x0)*(i+.5*(j % 2)+r.uniform(-.2, .2))/nx
            y = top(x)+(bot(x)-top(x))*(j+.5+r.uniform(-.25, .25))/ny
            out.append((x, y, d*r.uniform(.7, 1.3)) if stretch is None else (x, y, d*r.uniform(.7, 1.3), stretch))
    return out
def ln(*pts):
    """Picture line as a function of x."""
    def f(x):
        if x <= pts[0][0]: return pts[0][1]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            if x <= c: return b+(d-b)*(x-a)/(c-a)
        return pts[-1][1]
    return f


@piece("cod")
def cod():
    # 90 cm long, 12 cm thick
    C, B, F, D = "#a8956a", "#e8e4d6", "#a99568", "#6d5c3e"
    f = Fish(75, 948, 270, .90, .12, [(84, 256, 290), (120, 232, 322), (180, 196, 356), (250, 162, 380), (330, 141, 395), (420, 143, 400), (500, 152, 393), (600, 176, 366), (700, 207, 335), (780, 230, 303), (840, 236, 291), (875, 240, 287)], C)
    f.below("belly", [(80, 292), (130, 305), (200, 340), (290, 315), (420, 322), (600, 318), (760, 292), (880, 275)], B)
    f.dots("spots", scatter(1, 370, 720, ln((370, 190), (600, 215), (720, 235)), ln((370, 290), (720, 285)), 10, 4, 9), "#e9dfbc")
    q = [(315, 188), (480, 188), (580, 222), (660, 255), (870, 262)]
    f.patches("lateral", [f.strip(f"l{i}", a, b, .8) for i, (a, b) in enumerate(zip(q, q[1:]))], "#e9dfbc", 3)
    f.groove("gill", [(300, 188), (345, 232), (362, 262), (340, 308), (295, 352), (245, 370)], D, .7, .9)
    f.groove("mouth", [(70, 279), (130, 292), (175, 315), (195, 340)], D, 1.1, 1.0)
    f.groove("cheek", [(215, 232), (262, 262), (262, 320), (222, 348)], "#8a7850", .5, .4)
    f.eye(197, 240, 44, "#d8c48a", "#8a7850")
    f.body.append(f.line3("barbel", [(0, 112, 318, 1.3), (0, 100, 345, 1.0), (0, 96, 368, .6)], "#dccfa6", None))
    f.fin("tail", [(850, 244, 942, 168), (868, 256, 950, 232), (868, 272, 946, 300), (850, 284, 928, 364)], F, rays=9)
    f.fin("dorsal1", [(365, 152, 420, 70), (410, 150, 468, 42), (455, 152, 490, 118), (480, 156, 482, 140)], F, rays=6)
    f.fin("dorsal2", [(505, 160, 525, 140), (530, 162, 592, 98), (600, 180, 650, 145), (665, 200, 674, 188)], F, rays=7)
    f.fin("dorsal3", [(672, 205, 690, 188), (700, 212, 752, 157), (750, 225, 795, 205), (795, 235, 803, 224)], F, rays=5)
    f.fin("anal1", [(512, 385, 525, 400), (560, 378, 605, 432), (620, 358, 662, 388), (662, 345, 678, 335)], "#c3b48c", rays=7)
    f.fin("anal2", [(690, 335, 700, 345), (730, 322, 758, 358), (775, 308, 792, 328), (790, 298, 800, 298)], "#c3b48c", rays=4)
    f.fin("pelvic", [(298, 370, 325, 462), (318, 372, 334, 420), (345, 375, 398, 478), (370, 376, 380, 420)], "#d6c9a0", rays=3, side=(320, 372))
    f.fin("pectoral", [(352, 288, 420, 262), (356, 300, 488, 263), (362, 316, 462, 312), (368, 322, 410, 336)], "#8f7d52", rays=5, side=(395, 297), spread=7)
    return f.done("Cod 90 cm: three back fins, two below, chin barbel, pale spots and a curved side line over a white belly")


@piece("carp")
def carp():
    # 60 cm long, 11 cm thick, deep body
    C, B, F, D = "#b2944e", "#e6c977", "#b08a4c", "#6e5626"
    f = Fish(68, 948, 265, .60, .11, [(76, 290, 336), (110, 265, 362), (180, 218, 386), (250, 166, 406), (350, 132, 418), (450, 122, 420), (550, 140, 416), (650, 175, 385), (750, 212, 348), (800, 216, 335), (830, 214, 340)], C)
    f.below("belly", [(75, 340), (200, 345), (350, 335), (550, 330), (700, 320), (830, 300)], B)
    f.under("head_top", [(75, 280), (180, 262), (260, 200), (300, 120), (400, 80), (500, 40), (900, 20)], "#8a7838", 2)
    f.under("back", [(75, 240), (250, 195), (400, 170), (600, 195), (800, 240), (850, 250)], "#8f7a3c", 3)
    for j, (a, b) in enumerate(((1, .9), (-1, .9))):
        sh = []
        for i in range(9):
            x = 330+i*55
            sh.append(f.strip(f"s{i}", (x-a*55, 180), (x+a*55, 380), .5))
        f.cuts.append(grp(f"scales{j}", [grp("lines", sh), f.prism("keep", [(315, 215), (450, 170), (600, 185), (790, 250), (790, 310), (600, 370), (420, 385), (315, 350)], D, mode="intersect")], mode="seam", blend=.45))
    for c_ in f.cuts:
        for q in c_["children"][0]["children"]: q["color"] = D
    f.groove("gill", [(255, 205), (293, 262), (301, 308), (283, 360), (235, 388)], D, .8, 1.0)
    f.groove("mouth", [(66, 312), (112, 320), (126, 347)], D, 1.2, 1.0)
    f.groove("cheek", [(200, 248), (230, 285), (228, 345), (190, 372)], "#93762f", .5, .4)
    f.eye(155, 273, 36, "#d9c27a", "#8a7030")
    f.body.append(grp("lips", [ball("lip", P(0, f.y(322), f.z(78)), P(5, 2.2, 2.6), "#d9b46a"), ball("lip2", P(0, f.y(340), f.z(84)), P(5, 2.0, 2.6), "#d9b46a")]))
    f.body.append(f.line3("barbel", [(f.side(105, 340)*.7, 102, 340, 1.0), (f.side(105, 340), 95, 358, .9), (f.side(105, 340), 98, 376, .6)], "#d9b46a"))
    f.fin("tail", [(800, 225, 945, 126), (820, 245, 912, 208), (826, 275, 892, 270), (822, 300, 920, 345), (800, 325, 945, 410)], "#b9804a", rays=12)
    f.fin("dorsal", [(410, 140, 425, 112), (440, 140, 505, 28), (510, 140, 560, 82), (600, 165, 660, 130), (690, 195, 730, 178), (710, 215, 735, 195)], F, rays=13)
    f.fin("anal", [(635, 370, 660, 420), (670, 355, 730, 450), (700, 340, 742, 352)], "#c0804a", rays=5)
    f.fin("pelvic", [(455, 400, 478, 478), (478, 398, 545, 505), (510, 396, 555, 448)], "#c28c4a", rays=5, side=(485, 395), spread=5)
    f.fin("pectoral", [(288, 355, 330, 430), (300, 350, 382, 482), (322, 345, 386, 420), (330, 345, 345, 370)], "#b89050", rays=6, side=(305, 358), spread=10)
    return f.done("Carp 60 cm: deep golden body with a scale net, long back fin, blunt lipped mouth with barbels, forked tail")


@piece("koi")
def koi():
    # 60 cm long, 10 cm thick; white with orange patches, flowing fins
    W, O, F, FR = "#f2ede4", "#e8561f", "#e9e6e6", "#e3b7ad"
    f = Fish(88, 925, 275, .60, .10, [(96, 352, 396), (130, 306, 414), (200, 232, 428), (300, 168, 432), (400, 138, 418), (500, 132, 394), (600, 144, 354), (700, 164, 298), (745, 172, 270), (775, 165, 268)], W)
    for i, pts in enumerate(([(95, 345), (130, 285), (230, 205), (330, 150), (318, 225), (260, 285), (150, 345)], [(290, 150), (420, 110), (458, 160), (462, 215), (330, 225)],
                             [(360, 215), (462, 205), (468, 300), (425, 362), (385, 315)], [(490, 100), (600, 120), (612, 220), (520, 215)], [(540, 210), (612, 205), (592, 320), (562, 300)],
                             [(630, 120), (720, 150), (712, 200), (668, 248), (630, 200)], [(718, 185), (760, 140), (805, 175), (796, 265), (762, 250)])):
        f.patches(f"patch{i}", [f.prism("p", pts, O)], O, 1+i % 2)
    f.groove("gill", [(300, 265), (340, 320), (345, 370), (305, 420)], "#c98d7e", .7, .9)
    f.groove("mouth", [(86, 368), (128, 378), (150, 402)], "#b96a5c", 1.1, 1.0)
    f.eye(214, 326, 42, "#9fb0bd", "#d8cfc6")
    f.body.append(grp("lips", [ball("lip", P(0, f.y(370), f.z(97)), P(5.5, 2.2, 2.8), "#f0cfc4"), ball("lip2", P(0, f.y(392), f.z(103)), P(5.5, 2.2, 2.8), "#f0cfc4")]))
    x = f.side(130, 395)
    f.body.append(f.line3("barbel", [(x*.6, 140, 395, 1.1), (x*1.1, 158, 425, .9), (x*1.1, 172, 458, .6)], "#f0d6cc"))
    f.fin("tail", [(752, 180, 910, 40), (765, 195, 865, 135), (772, 215, 840, 208), (770, 235, 862, 260), (752, 260, 928, 332)], F, FR, rays=13)
    f.fin("dorsal", [(405, 142, 415, 108), (440, 140, 485, 33), (500, 138, 532, 90), (570, 142, 640, 108), (640, 152, 697, 147)], F, "#c9cdd4", rays=13)
    f.fin("anal", [(635, 335, 650, 350), (670, 318, 722, 378), (700, 295, 718, 295)], F, FR, rays=5)
    f.fin("pelvic", [(488, 395, 505, 448), (505, 392, 590, 478), (540, 385, 605, 428), (545, 378, 560, 385)], F, FR, rays=7, side=(515, 385), spread=12)
    f.fin("pectoral", [(322, 390, 350, 440), (330, 385, 448, 502), (350, 378, 462, 468), (365, 385, 385, 400)], F, FR, rays=8, side=(345, 390), spread=16)
    return f.done("Koi 60 cm: white with orange patches, barbels, long flowing white fins with pink rays")


@piece("bass")
def bass():
    # European sea bass 60 cm, 9 cm thick
    C, B, F, D = "#b9c1c5", "#eaecea", "#97a1a6", "#5d676e"
    f = Fish(55, 945, 275, .60, .09, [(62, 264, 296), (100, 242, 326), (180, 202, 360), (270, 164, 394), (360, 143, 402), (450, 137, 400), (550, 150, 388), (650, 182, 354), (750, 214, 320), (800, 218, 315), (835, 216, 318)], C)
    f.under("back", [(60, 262), (200, 225), (320, 190), (500, 190), (650, 215), (850, 245)], "#6f7f8a")
    f.below("belly", [(60, 305), (200, 325), (400, 320), (650, 310), (850, 290)], B)
    f.groove("lateral", [(310, 205), (450, 215), (600, 235), (720, 255), (840, 258)], "#7b868d", .5, .45)
    f.groove("gill", [(255, 192), (322, 272), (290, 298), (262, 345), (215, 378), (180, 382)], D, .7, 1.0)
    f.groove("cheek", [(215, 222), (245, 270), (235, 335), (195, 360)], "#8a949a", .5, .4)
    f.groove("mouth", [(52, 284), (120, 298), (165, 340)], D, 1.3, 1.1)
    f.eye(150, 255, 44, "#c9d0d0", "#69757c")
    f.fin("tail", [(820, 224, 944, 135), (840, 248, 920, 215), (845, 268, 900, 265), (840, 290, 920, 318), (820, 310, 942, 388)], F, rays=12)
    f.fin("dorsal1", [(355, 150, 358, 95), (375, 150, 381, 112), (392, 150, 405, 66), (412, 150, 415, 98), (428, 150, 437, 58), (448, 150, 448, 95), (462, 150, 472, 72), (478, 150, 478, 108), (492, 152, 500, 95), (505, 155, 508, 125), (522, 158, 530, 135)], "#8d979c", rays=8)
    f.fin("dorsal2", [(540, 158, 545, 145), (570, 160, 650, 90), (620, 175, 690, 135), (690, 200, 724, 190)], F, rays=8)
    f.fin("anal", [(590, 372, 600, 390), (630, 360, 700, 428), (670, 345, 718, 345), (690, 335, 728, 335)], "#b9c0c2", rays=6)
    f.fin("pelvic", [(332, 385, 350, 440), (350, 385, 420, 488), (375, 385, 428, 435)], "#dfe0dc", rays=4, side=(355, 380), spread=5)
    f.fin("pectoral", [(312, 312, 380, 286), (315, 325, 452, 290), (320, 340, 418, 345), (325, 342, 360, 348)], "#868f93", rays=5, side=(345, 325), spread=8)
    return f.done("Sea bass 60 cm: silver with a dark back, spiny back fin in two parts, side line, big gill plate")


@piece("pike")
def pike():
    # 90 cm long, 10 cm thick
    C, B, F, D = "#7f8a4e", "#e4e0c2", "#b8853c", "#4c5230"
    f = Fish(40, 946, 265, .90, .095, [(48, 278, 298), (100, 266, 316), (170, 234, 338), (250, 205, 350), (330, 188, 356), (450, 176, 359), (560, 176, 354), (640, 184, 343), (720, 206, 318), (790, 230, 300), (845, 230, 306)], C)
    f.below("belly", [(45, 292), (150, 305), (250, 325), (350, 328), (600, 335), (720, 310), (850, 295)], B)
    f.under("back", [(45, 270), (200, 235), (320, 215), (600, 205), (760, 240), (850, 245)], "#5f6b38", 2)
    f.dots("spots", scatter(5, 345, 815, ln((345, 215), (600, 208), (815, 245)), ln((345, 325), (600, 325), (815, 290)), 11, 4, 16, 1.9), "#d9cf86", 3)
    f.groove("gill", [(288, 208), (336, 262), (322, 300), (280, 345)], D, .7, .9)
    f.groove("cheek", [(235, 230), (268, 275), (252, 325)], D, .5, .5)
    f.groove("mouth", [(36, 288), (110, 292), (180, 300), (215, 318)], D, 1.0, 1.0)
    f.groove("chin", [(60, 303), (150, 318), (210, 330)], "#8d8f68", .5, .4)
    f.body.append(ball("duckbill", P(0, f.y(288), f.z(72)), P(5.5, 2.6, 8), "#7f8a4e"))
    f.eye(186, 248, 36, "#e8c13c", "#5f6b38")
    for n, q, ry in (("tail", [(825, 240, 944, 155), (850, 258, 915, 215), (852, 268, 905, 268), (850, 282, 918, 320), (825, 300, 942, 372)], 12),
                     ("dorsal", [(635, 192, 655, 165), (665, 195, 722, 112), (715, 205, 782, 128), (745, 215, 790, 185), (752, 222, 762, 210)], 8),
                     ("anal", [(665, 335, 675, 350), (700, 330, 735, 398), (740, 318, 784, 372), (755, 305, 785, 325)], 6)):
        f.fin(n, q, F, "#6f4a22", rays=ry)
    f.fin("pelvic", [(505, 345, 532, 405), (520, 345, 590, 422), (545, 345, 592, 375)], "#c29450", "#8a6030", rays=4, side=(525, 345), spread=6)
    f.fin("pectoral", [(295, 335, 320, 385), (305, 332, 378, 428), (325, 330, 372, 372)], "#c29450", "#8a6030", rays=4, side=(318, 338), spread=9)
    f.fin("throat", [(265, 335, 278, 385), (272, 335, 308, 412), (295, 335, 312, 370)], "#b08444", rays=2, side=(280, 338))
    return f.done("Pike 90 cm: long olive body with pale dashes, flat duck-bill snout, back fin far behind")


@piece("perch")
def perch():
    # 35 cm long, 6 cm thick
    C, B, K, F, O = "#c3b344", "#ece5c6", "#3f4d28", "#a99c4a", "#e8792a"
    f = Fish(55, 940, 275, .35, .058, [(62, 264, 290), (100, 242, 324), (180, 202, 364), (250, 161, 385), (320, 139, 401), (400, 136, 408), (500, 151, 398), (600, 191, 369), (700, 226, 330), (780, 233, 316), (825, 224, 320)], C)
    f.below("belly", [(60, 300), (200, 350), (350, 370), (500, 368), (700, 318), (830, 305)], B)
    f.under("back", [(60, 270), (160, 232), (260, 188), (400, 178), (600, 222), (830, 250)], "#7f8434", 2)
    f.patches("bars", [f.prism(f"bar{i}", [(x-24, 100), (x+22, 100), (x+28, y-60), (x+12, y), (x+2, y-50)], K) for i, (x, y) in enumerate(((298, 330), (408, 372), (508, 380), (603, 356), (682, 335), (748, 322), (806, 310)))], K, 3)
    f.groove("gill", [(225, 212), (303, 262), (300, 292), (262, 345), (222, 372)], "#5f5c24", .7, 1.0)
    f.groove("cheek", [(195, 235), (232, 290), (222, 345)], "#8a8430", .5, .4)
    f.groove("mouth", [(52, 282), (110, 298), (146, 335)], "#5a3c20", 1.2, 1.1)
    f.eye(147, 256, 42, "#c8803a", "#6a6428")
    f.fin("tail", [(815, 235, 935, 152), (838, 255, 915, 225), (840, 272, 905, 272), (838, 290, 915, 325), (815, 310, 935, 395)], F, rays=11)
    f.fin("spiny", [(300, 160, 302, 92), (318, 155, 322, 100), (335, 152, 340, 45), (355, 150, 362, 80), (375, 150, 376, 36), (392, 150, 394, 66), (408, 150, 410, 33), (425, 150, 428, 68), (442, 152, 442, 40), (458, 152, 460, 80), (475, 155, 478, 58), (490, 158, 494, 98), (505, 160, 515, 92), (520, 165, 528, 125), (545, 170, 550, 145)], "#9a9460", "#5c5a30", rays=11)
    f.fin("dorsal2", [(560, 180, 562, 165), (585, 185, 650, 102), (630, 200, 700, 145), (700, 225, 735, 202)], F, rays=7)
    f.fin("anal", [(588, 365, 600, 385), (625, 358, 680, 442), (665, 345, 718, 390), (685, 335, 718, 340)], O, "#c4551c", rays=6)
    f.fin("pelvic", [(322, 385, 345, 445), (335, 385, 415, 495), (375, 385, 432, 430)], O, "#c4551c", rays=5, side=(355, 380), spread=7)
    f.fin("pectoral", [(303, 302, 355, 292), (306, 316, 440, 295), (312, 335, 405, 352), (318, 340, 340, 345)], "#d89a30", rays=5, side=(335, 315), spread=8)
    return f.done("Perch 35 cm: humped yellow-green body with dark upright bars, spiny fin, orange belly fins")


@piece("herring")
def herring():
    # 30 cm long, 3.6 cm thick
    C, B, F, D = "#b4c6d6", "#eef1f3", "#a9b0b4", "#66788a"
    f = Fish(70, 958, 268, .30, .036, [(78, 260, 286), (130, 224, 320), (220, 191, 350), (320, 171, 374), (450, 167, 384), (550, 176, 370), (650, 193, 345), (750, 216, 306), (810, 224, 288), (842, 222, 290)], C)
    f.under("back", [(75, 252), (200, 222), (350, 225), (550, 228), (750, 248), (850, 250)], "#4d6f96")
    f.below("belly", [(75, 300), (250, 310), (450, 315), (650, 300), (850, 272)], B)
    f.groove("gill", [(212, 212), (260, 240), (270, 298), (238, 338)], D, .6, .9)
    f.groove("cheek", [(188, 235), (218, 270), (210, 315)], "#8b9aa6", .45, .4)
    f.groove("mouth", [(66, 268), (105, 284), (148, 305)], D, 1.0, 1.0)
    f.groove("keel", [(280, 362), (450, 372), (600, 348)], "#aeb8c0", .45, .35)
    f.eye(152, 248, 42, "#c87848", "#dfe4e6")
    f.fin("tail", [(828, 228, 956, 146), (845, 248, 900, 232), (848, 258, 882, 256), (845, 268, 902, 282), (828, 285, 956, 368)], F, rays=10)
    f.fin("dorsal", [(448, 180, 462, 162), (470, 180, 538, 92), (515, 182, 562, 145), (560, 188, 592, 172)], F, rays=6)
    f.fin("anal", [(630, 340, 645, 355), (660, 335, 690, 370), (720, 315, 750, 306)], "#c4c9ca", rays=6)
    f.fin("pelvic", [(462, 370, 500, 400), (475, 370, 532, 432), (505, 368, 532, 385)], "#c4c9ca", rays=3, side=(480, 368), spread=5)
    f.fin("pectoral", [(265, 315, 290, 318), (268, 325, 378, 334), (278, 345, 340, 358)], "#989ea4", rays=4, side=(290, 328), spread=7)
    return f.done("Herring 30 cm: slim blue-backed silver fish with one small back fin, a keeled belly and a forked tail")


@piece("mackerel")
def mackerel():
    # 40 cm long, 5.5 cm thick
    C, B, F, D, K = "#cfdadd", "#f0f2ef", "#8f9994", "#55686e", "#163f40"
    f = Fish(65, 950, 270, .40, .054, [(72, 262, 285), (130, 231, 324), (220, 190, 354), (320, 171, 370), (440, 164, 376), (550, 174, 366), (650, 197, 340), (750, 233, 305), (820, 252, 285), (850, 255, 283), (870, 246, 290)], C)
    f.below("belly", [(70, 300), (250, 322), (450, 320), (650, 305), (870, 275)], B)
    f.under("back", [(70, 255), (180, 232), (300, 245), (500, 262), (650, 265), (870, 264)], "#2f8f94", 2)
    bars = []
    for i in range(17):
        x = 270+i*33; a, b, c = (x+8, 150), (x-4, 212), (x+12, 250 if i > 1 else 225)
        bars += [f.strip(f"a{i}", a, b, 1.3), f.strip(f"b{i}", b, c, 1.0)]
    f.patches("waves", bars, K, 3)
    f.groove("gill", [(226, 208), (282, 262), (282, 318), (232, 350)], D, .65, .9)
    f.groove("cheek", [(195, 232), (232, 275), (222, 330)], "#93a6aa", .45, .4)
    f.groove("mouth", [(60, 268), (110, 284), (155, 310)], D, 1.0, 1.0)
    f.eye(153, 258, 44, "#e8d27a", "#3d6a6c")
    f.fin("tail", [(858, 250, 948, 148), (870, 260, 908, 232), (872, 268, 890, 268), (870, 278, 908, 310), (858, 287, 942, 388)], F, rays=9)
    f.fin("dorsal1", [(348, 180, 358, 162), (375, 180, 422, 78), (420, 178, 450, 138), (460, 178, 477, 160)], "#7d8f8c", rays=6)
    f.fin("dorsal2", [(605, 195, 615, 185), (630, 200, 656, 155), (665, 212, 692, 192)], "#7d8f8c", rays=4)
    for i, (x, y) in enumerate(((705, 213), (730, 222), (755, 232), (780, 242), (805, 249))):
        f.fin(f"finlet_top{i}", [(x-10, y+10, x+6, y-13), (x+10, y+14, x+16, y)], "#7d8f8c", rays=0, t=1.0)
    for i, (x, y) in enumerate(((733, 318), (758, 307), (783, 298), (808, 290))):
        f.fin(f"finlet_low{i}", [(x-10, y-10, x+4, y+13), (x+10, y-12, x+16, y)], "#c6ccca", rays=0, t=1.0)
    f.fin("anal", [(615, 348, 625, 355), (640, 342, 668, 386), (685, 328, 706, 326)], "#c6ccca", rays=4)
    f.fin("pelvic", [(308, 362, 345, 410), (325, 362, 377, 446), (355, 362, 382, 395)], "#c6ccca", rays=3, side=(330, 362), spread=5)
    f.fin("pectoral", [(292, 255, 345, 240), (295, 268, 412, 240), (300, 285, 350, 292)], "#54625f", rays=4, side=(318, 270), spread=9)
    return f.done("Mackerel 40 cm: spindle body, wavy dark bars on a green-blue back, finlets and a deeply forked tail on a thin root")


@piece("anchovy")
def anchovy():
    # 14 cm long, 1.7 cm thick
    C, B, F, D = "#c3d1dc", "#eef0f2", "#a5abb0", "#5f6e7a"
    f = Fish(85, 950, 320, .14, .0165, [(93, 300, 322), (140, 276, 354), (220, 255, 386), (300, 243, 401), (420, 237, 406), (520, 242, 398), (620, 256, 375), (720, 274, 347), (790, 283, 338), (825, 283, 340)], C)
    f.under("back", [(90, 295), (200, 280), (400, 282), (600, 290), (830, 305)], "#3c6490")
    f.below("belly", [(90, 345), (250, 362), (450, 365), (650, 350), (830, 325)], B)
    f.patches("stripe", [f.strip("s0", (245, 296), (500, 298), 2.0), f.strip("s1", (500, 298), (830, 310), 1.8)], "#eef4f8", 3)
    f.groove("gill", [(232, 265), (278, 315), (270, 360), (232, 386)], D, .65, .9)
    f.groove("mouth", [(82, 318), (140, 345), (222, 368)], "#4f5a64", 1.1, 1.1)
    f.eye(156, 306, 50, "#ece6c8", "#8d9ba6")
    f.fin("tail", [(815, 290, 945, 222), (835, 302, 885, 292), (838, 312, 868, 312), (835, 322, 887, 335), (815, 335, 950, 405)], F, rays=9)
    f.fin("dorsal", [(440, 250, 450, 232), (465, 250, 522, 155), (515, 250, 548, 215), (550, 255, 572, 235)], F, rays=6)
    f.fin("anal", [(595, 375, 610, 388), (625, 370, 648, 418), (700, 350, 735, 350)], "#bfc4c8", rays=6)
    f.fin("pelvic", [(438, 396, 470, 430), (450, 396, 496, 462), (478, 395, 500, 420)], "#bfc4c8", rays=3, side=(455, 395), spread=5)
    f.fin("pectoral", [(280, 358, 310, 357), (283, 368, 390, 370), (292, 385, 340, 392)], "#98a0a6", rays=4, side=(305, 372), spread=7)
    return f.done("Anchovy 14 cm: small slender silver fish, blue back, big eye and a big low mouth reaching past it")


@piece("halibut")
def halibut():
    # 1.5 m long, lies flat on its blind side, 16 cm thick
    C, F, D, M = "#766445", "#9c8458", "#3f3322", "#a8946c"
    f = Fish(85, 942, 305, 1.5, .16, [(96, 292, 338), (150, 246, 384), (230, 187, 428), (320, 157, 468), (420, 146, 489), (520, 156, 484), (620, 194, 440), (700, 240, 392), (760, 272, 358), (800, 274, 345), (835, 262, 352)], C, sway=0)
    f.dots("mottle", scatter(8, 300, 800, ln((300, 190), (420, 170), (620, 215), (800, 290)), ln((300, 440), (420, 465), (620, 420), (800, 335)), 8, 5, 27), M, 2)
    f.groove("gill", [(262, 236), (312, 300), (305, 356), (232, 420)], D, .8, 1.3)
    f.groove("cheek", [(215, 255), (248, 310), (232, 370)], "#57482f", .6, .8)
    f.groove("mouth", [(82, 322), (140, 345), (178, 395)], D, 1.4, 1.6)
    f.groove("lateral", [(330, 330), (380, 298), (500, 312), (830, 312)], "#54452c", .7, 1.0)
    f.eye(166, 272, 36, "#b59a60", "#5a4a30", mirror=None)
    f.eye(164, 316, 38, "#b59a60", "#5a4a30", mirror=None)
    f.body.append(grp("lips", [ball("lip", P(0, f.y(328), f.z(98)), P(5, 2.4, 3.4), "#8b7650"), ball("lip2", P(0, f.y(348), f.z(106)), P(5, 2.4, 3.6), "#8b7650")]))
    f.fin("dorsal", [(160, 252, 146, 232), (190, 225, 175, 188), (260, 185, 250, 122), (330, 165, 340, 105), (420, 155, 440, 88), (530, 165, 545, 79), (610, 195, 640, 140), (690, 240, 712, 205), (740, 270, 745, 248)], F, rays=30, t=1.3)
    f.fin("anal", [(205, 410, 205, 432), (270, 440, 278, 475), (350, 470, 370, 508), (450, 485, 490, 545), (545, 475, 570, 550), (610, 450, 650, 500), (690, 400, 720, 420), (740, 355, 745, 362)], F, rays=28, t=1.3)
    f.fin("tail", [(815, 272, 930, 194), (828, 290, 938, 250), (832, 308, 942, 310), (828, 325, 934, 375), (815, 340, 928, 436)], F, rays=13, t=1.3)
    f.fin("pelvic", [(270, 430, 285, 505), (285, 435, 318, 520), (300, 435, 315, 470)], F, rays=2)
    w = f.side(380, 340)
    f.body.append(grp("pectoral", [dict(f.prism("flap", [(325, 340), (440, 268), (425, 372), (335, 368)], "#8f7950", half=.8), at=[0, 0, 0])], at=P(w, 0, 0)))
    return f.done("Halibut 1.5 m: flat diamond lying on its side, both eyes on top, fin fringes along both edges, mottled brown", flat=True)


@piece("sturgeon")
def sturgeon():
    # 2 m long, 24 cm thick
    C, B, F, D, S_ = "#9a958c", "#e2ddd2", "#8d877d", "#57524a", "#e8e3d4"
    f = Fish(68, 970, 320, 2.0, .22, [(76, 336, 356), (130, 318, 378), (190, 268, 392), (260, 232, 398), (340, 210, 394), (460, 208, 384), (560, 225, 368), (660, 242, 346), (750, 264, 324), (795, 274, 312), (830, 266, 308)], C)
    f.below("belly", [(75, 350), (200, 352), (320, 362), (500, 345), (700, 325), (830, 300)], B)
    f.groove("gill", [(300, 268), (355, 322), (345, 368), (298, 392)], D, .7, 1.0)
    f.groove("mouth", [(120, 372), (170, 380), (205, 372)], D, 1.1, 1.0)
    f.eye(188, 320, 30, "#c9bd90", "#6a645a")
    for i, x in enumerate(range(305, 640, 37)):
        yc, r = f.at(x); z = f.z(x); h = 3.2 if i < 7 else 2.6
        f.body.append(box(f"ridge{i}", P(f.bend(z), yc+r-.3, z), P(1.6, h, h), S_, rotate=[45, 0, 0], round=.1))
    for i in range(16):
        x = 310+i*31; py = 262+i*2.2+max(0, x-520)*.02
        d = 2.5-i*.07
        f.body.append(ball(f"scute{i}", P(f.side(x, py)-.25*d, f.y(py), f.z(x)), P(d*.8, d*.85, d*1.3), S_, mirror="x"))
    for i, x in enumerate((105, 135)):
        for j, side in enumerate((1.0, 2.8)):
            px = x+j*12; w = side
            f.body.append(f.line3(f"barbel{i}{j}", [(w, px, 362, 1.0), (w*1.1, px+6, 392, .85), (w*1.1, px+22, 410, .65)], "#cfc8b8"))
    f.fin("tail", [(760, 275, 800, 262), (800, 278, 898, 214), (822, 290, 972, 172), (826, 298, 880, 290), (818, 305, 882, 330), (790, 308, 886, 362), (770, 312, 800, 325)], F, rays=13)
    f.fin("dorsal", [(632, 245, 650, 232), (665, 250, 715, 180), (705, 260, 735, 235), (715, 270, 752, 258)], F, rays=6)
    f.fin("anal", [(690, 330, 705, 358), (715, 325, 775, 392), (745, 315, 770, 335)], F, rays=5)
    f.fin("pelvic", [(590, 355, 610, 378), (615, 352, 668, 405), (640, 350, 662, 362)], F, rays=4, side=(625, 352), spread=8)
    f.fin("pectoral", [(348, 368, 410, 420), (355, 362, 512, 452), (372, 355, 478, 432), (395, 355, 420, 370)], "#a39d92", S_, rays=6, side=(370, 366), spread=20)
    return f.done("Sturgeon 2 m: long flat snout with four barbels, rows of pale bony plates, shark-like tail")


@piece("marlin")
def marlin():
    # 3 m long, 30 cm thick
    C, B, U, F, D = "#c6d2da", "#eef0f0", "#1f5c94", "#3c3f9a", "#2c4660"
    f = Fish(18, 973, 318, 3.0, .29, [(235, 302, 348), (290, 266, 368), (370, 222, 402), (450, 221, 416), (550, 233, 418), (650, 256, 404), (750, 282, 368), (820, 297, 342), (850, 302, 334), (870, 298, 336)], C, sway=2)
    f.under("back", [(200, 318), (300, 305), (450, 302), (600, 315), (870, 318)], U)
    f.below("belly", [(200, 345), (300, 368), (450, 375), (650, 365), (870, 325)], B)
    f.patches("bars", [f.strip(f"bar{i}", (x+8, 235), (x-4, 362-max(0, x-600)*.12), 1.2) for i, x in enumerate(range(385, 800, 46))], "#8fb4cf", 3)
    bill = {"name": "bill", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((20, 312, .55), (110, 312, .8), (190, 311, 1.15), (235, 312, 2.0), (285, 318, 4.0))], "color": "#2a5a86", "blend": 0, "curvature": 1}
    jaw = {"name": "jaw", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((190, 350, .7), (235, 352, 1.5), (300, 358, 3.0), (345, 362, 4.0))], "color": B, "blend": 0, "curvature": 1}
    f.body += [bill, jaw]
    f.groove("gill", [(350, 288), (398, 332), (392, 388), (345, 410)], D, .65, 1.2)
    f.groove("mouth", [(235, 337), (280, 343), (325, 347)], D, .8, 1.0)
    f.eye(292, 318, 34, "#d8d29a", "#3a5570")
    f.fin("dorsal", [(300, 275, 312, 262), (335, 262, 395, 180), (368, 240, 456, 76), (408, 232, 466, 162), (450, 232, 492, 194), (540, 240, 570, 214), (640, 262, 660, 238), (730, 290, 738, 270)], F, "#6a5ac0", rays=18)
    f.fin("tail_top", [(848, 306, 880, 260), (866, 312, 926, 192), (878, 318, 962, 142)], "#2c4f8e", rays=0, t=1.6)
    f.fin("tail_top2", [(840, 305, 862, 325), (848, 298, 888, 322), (880, 262, 897, 285), (962, 142, 944, 196)], "#2c4f8e", rays=0, t=1.4)
    f.fin("tail_low", [(848, 328, 880, 378), (866, 322, 918, 440), (878, 318, 950, 476)], "#2c4f8e", rays=0, t=1.6)
    f.fin("tail_low2", [(840, 330, 862, 310), (848, 336, 888, 314), (878, 376, 896, 350), (950, 476, 926, 430)], "#2c4f8e", rays=0, t=1.4)
    f.fin("dorsal2", [(745, 282, 765, 254), (762, 290, 782, 278)], F, rays=0)
    f.fin("anal", [(618, 398, 630, 420), (652, 395, 686, 480), (685, 385, 700, 395)], F, rays=4)
    f.fin("anal2", [(738, 368, 762, 398), (760, 355, 785, 362)], F, rays=0)
    f.fin("pelvic", [(392, 405, 400, 425), (412, 406, 446, 462), (428, 408, 478, 476), (440, 408, 456, 420)], "#2c4f8e", rays=2, side=(410, 405), spread=5)
    f.fin("pectoral", [(405, 350, 440, 340), (410, 362, 505, 330), (415, 370, 568, 332), (418, 380, 470, 378)], "#2c4f8e", rays=3, side=(430, 362), spread=7)
    return f.done("Marlin 3 m: long spear bill, tall pointed back fin, blue back with pale bars, crescent tail")


def teeth(f, pts, h, down, x, c="#f3efe2", r=.8):
    """Pointed teeth at picture points (x, y), on the cheek side x (local) and mirrored."""
    return [lathe(f"tooth{'d' if down else 'u'}{i}", P(x(px, py) if callable(x) else x, f.y(py), f.z(px)), [P(r, -.3), P(r*.6, h*.45), P(.12, h)], c,
                  rotate=[180, 0, 0] if down else [0, 0, 0], mirror="x") for i, (px, py) in enumerate(pts)]


@piece("barracuda")
def barracuda():
    # 1.2 m long, 12 cm thick
    C, B, F, D = "#aab8c2", "#e9ecee", "#8a959c", "#4a565e"
    f = Fish(48, 962, 320, 1.2, .115, [(62, 305, 354), (130, 279, 382), (200, 259, 399), (300, 233, 410), (420, 229, 411), (520, 233, 404), (620, 243, 387), (700, 262, 369), (790, 278, 352), (825, 278, 352), (855, 270, 360)], C)
    f.under("back", [(60, 305), (200, 295), (300, 288), (500, 290), (700, 305), (860, 312)], "#5d7488")
    f.below("belly", [(60, 350), (200, 368), (400, 370), (650, 355), (860, 325)], B)
    f.patches("bars", [f.strip(f"bar{i}", (x, 215), (x+12, 308+min(i, 6)*0), 1.1) for i, x in enumerate(range(350, 800, 41))], "#dfe6ea", 3)
    f.body.append({"name": "upperjaw", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((68, 309, .8), (105, 303, 1.8), (170, 298, 3.5))], "color": "#8496a4", "blend": 0, "curvature": 1})
    f.bite([(30, 313), (30, 336), (100, 341), (212, 350), (150, 325)], "#5a2f30")
    f.cuts.append({"name": "jaw", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((52, 346, 1.2), (110, 356, 2.6), (190, 366, 5), (240, 368, 7))], "color": B, "blend": 0, "curvature": 1})
    f.groove("gill", [(308, 250), (345, 312), (322, 368), (280, 397)], D, .65, .9)
    f.groove("cheek", [(268, 265), (292, 318), (268, 375)], "#8b979f", .45, .4)
    f.eye(202, 297, 40, "#e6dfa6", "#56656f")
    jx = lambda px, py: min(max(.5, (px-48)*.013), f.side(px, py)*.9)
    bone = teeth(f, [(62, 311), (84, 314), (106, 317), (130, 322), (156, 328)], 2.0, True, jx) + teeth(f, [(66, 339), (90, 342), (116, 343), (142, 346), (170, 348)], 2.0, False, jx)
    f.fin("tail", [(835, 275, 950, 180), (862, 295, 918, 265), (868, 310, 895, 312), (862, 328, 915, 355), (835, 348, 944, 436)], F, rays=12, t=1.3)
    f.fin("dorsal1", [(400, 240, 408, 225), (420, 238, 470, 148), (442, 238, 474, 195), (460, 238, 492, 178), (505, 240, 512, 226)], "#78848c", rays=6)
    f.fin("dorsal2", [(618, 250, 625, 240), (645, 252, 715, 164), (680, 260, 715, 225), (700, 268, 742, 252)], F, rays=6)
    f.fin("anal", [(625, 378, 632, 392), (655, 375, 720, 460), (690, 366, 715, 395), (705, 360, 744, 368)], F, rays=5)
    f.fin("pelvic", [(355, 400, 378, 470), (375, 400, 392, 438), (390, 400, 440, 486), (415, 400, 420, 430)], "#a9b2b6", rays=3, side=(385, 400), spread=5)
    f.fin("pectoral", [(355, 335, 395, 320), (358, 345, 495, 323), (368, 365, 420, 382)], "#848f96", rays=4, side=(385, 348), spread=8)
    return f.done("Barracuda 1.2 m: long silver body, pointed head with a jutting toothed jaw, pale bars, two separate back fins", layers=[("Bone_teeth", "bone", bone)])


@piece("piranha")
def piranha():
    # 30 cm long, 6.5 cm thick
    C, R_, U, F, D = "#aab0ac", "#e0602a", "#4f6066", "#59646a", "#3a3f40"
    f = Fish(78, 918, 320, .30, .065, [(100, 325, 395), (150, 238, 448), (230, 166, 490), (320, 122, 520), (420, 106, 530), (520, 127, 518), (620, 188, 470), (700, 237, 412), (760, 255, 372), (785, 255, 365), (815, 252, 366)], C, sway=2)
    f.under("back", [(80, 345), (170, 300), (260, 215), (350, 190), (500, 195), (650, 250), (800, 290)], U)
    f.below("belly", [(80, 320), (170, 335), (260, 350), (330, 380), (400, 445), (600, 470), (800, 380)], R_, 2)
    f.below("chin", [(80, 370), (220, 400), (330, 470), (500, 520), (800, 420)], "#c9401f", 3)
    f.dots("speckle", scatter(11, 340, 700, ln((340, 200), (500, 190), (700, 270)), ln((340, 370), (500, 400), (700, 370)), 8, 4, 10), "#d8d4ae", 4)
    f.bite([(55, 340), (55, 366), (140, 376), (180, 374), (115, 345)], "#4a1d1a")
    f.cuts.append({"name": "jaw", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((95, 385, 3.0), (130, 398, 4.6), (200, 405, 7))], "color": "#d8783a", "blend": 0, "curvature": 1})
    f.body.append(ball("lip", P(0, f.y(336), f.z(108)), P(5, 3.4, 5), "#6a7478"))
    f.groove("gill", [(270, 218), (338, 300), (356, 372), (325, 445), (255, 465)], D, .7, 1.0)
    f.groove("cheek", [(232, 262), (282, 332), (286, 400), (245, 432)], "#8a4a2c", .55, .5)
    f.eye(198, 312, 52, "#e0a040", "#6a5038")
    jx = lambda px, py: min(max(1.0, (px-78)*.045), f.side(px, py)*.85)
    bone = teeth(f, [(93, 340), (112, 343), (131, 348), (150, 358)], 4.4, True, jx, r=1.35) + teeth(f, [(90, 369), (109, 372), (128, 374), (147, 376)], 5.0, False, jx, r=1.45)
    f.fin("tail", [(790, 260, 912, 122), (810, 278, 882, 215), (815, 310, 862, 310), (810, 345, 888, 400), (788, 362, 918, 474)], F, "#394246", rays=12)
    f.fin("dorsal", [(455, 130, 468, 108), (490, 130, 598, 45), (545, 150, 650, 115), (610, 190, 682, 180), (625, 205, 665, 205)], F, rays=10)
    f.fin("adipose", [(695, 245, 718, 215), (730, 255, 745, 222)], F, rays=0)
    f.fin("anal", [(555, 488, 575, 515), (595, 485, 670, 566), (640, 455, 708, 500), (690, 415, 740, 430), (715, 385, 755, 362)], "#c43a22", "#8f2818", rays=12)
    f.fin("pelvic", [(440, 500, 460, 530), (462, 505, 525, 562), (500, 505, 505, 525)], "#cf4a24", rays=3, side=(470, 500), spread=5)
    f.fin("pectoral", [(340, 430, 385, 415), (345, 438, 488, 418), (365, 455, 420, 468)], "#c04a24", "#8f2818", rays=4, side=(375, 440), spread=8)
    return f.done("Piranha 30 cm: deep round body, grey back and speckled flank, red belly, blunt jaw full of pointed teeth", layers=[("Bone_teeth", "bone", bone)])


@piece("anglerfish")
def anglerfish():
    # deep-sea angler 45 cm long with its lure, 22 cm wide
    C, U, L_, F, I = "#7a4c36", "#4a3038", "#96654a", "#8fa3ad", "#2c1416"
    f = Fish(95, 945, 360, .45, .22, [(165, 320, 470), (210, 255, 520), (270, 185, 560), (340, 140, 578), (420, 130, 582), (500, 145, 556), (580, 180, 515), (650, 240, 450), (720, 290, 400), (760, 292, 385), (790, 285, 385)], C, sway=0)
    f.below("underside", [(150, 560), (300, 545), (420, 530), (500, 470), (560, 380), (650, 340), (800, 350)], U)
    f.bite([(60, 215), (205, 268), (300, 355), (388, 455), (330, 468), (140, 405), (60, 395)], I)
    up = [(195, 280), (245, 285), (300, 340), (350, 400), (390, 462)]
    lo = [(140, 408), (190, 435), (260, 462), (330, 480), (390, 468)]
    w = lambda px, py: f.side(px, py)*.93
    for n, q in (("lip_up", up), ("lip_low", lo)):
        f.cuts.append(f.line3(n, [(w(px, py), px, py, 2.6) for px, py in q], L_))
        px, py = q[0]; f.cuts.append({"name": n+"_front", "points": [P(x, f.y(py), f.z(px), 2.4) for x in (-w(px, py), 0, w(px, py))], "color": L_, "blend": 0, "curvature": .4})
    jaw = [(w(px, py)*.8, px, py) for px, py in ((390, 478), (290, 486), (205, 456))]
    f.cuts.append({"name": "jawbone", "points": [P(x, f.y(py), f.z(px), 4.6) for x, px, py in [*jaw, (0, 158, 428), *[(-x, px, py) for x, px, py in jaw[::-1]]]], "color": C, "blend": 1.5, "curvature": .7})
    tx = lambda px, py: w(px, py)*.97
    bone = []
    for i, (px, py, h) in enumerate(((200, 284, 8), (222, 283, 5), (248, 292, 9), (272, 312, 6), (298, 340, 8), (325, 370, 5), (350, 402, 6))):
        bone += [dict(t, name=f"u{i}") for t in teeth(f, [(px, py+6)], h, True, tx, r=1.1)]
    for i, (px, py, h) in enumerate(((150, 408, 10), (172, 424, 7), (198, 434, 9), (228, 448, 6), (260, 458, 8), (295, 468, 5), (335, 474, 6))):
        bone += [dict(t, name=f"l{i}") for t in teeth(f, [(px, py-6)], h, False, tx, r=1.1)]
    for i, (x, h) in enumerate(((-.55, 6), (0, 8), (.55, 6))):
        for n, (px, py), down in (("fu", up[0], True), ("fl", lo[0], False)):
            bone.append(lathe(f"{n}{i}", P(x*w(px, py), f.y(py+(5 if down else -5)), f.z(px)), [[1.1, -.3], [.65, h*.45], [.12, h]], "#f3efe2", rotate=[180, 0, 0] if down else [0, 0, 0]))
    f.groove("gill", [(440, 165), (515, 280), (540, 380), (490, 500), (420, 540)], "#3a2018", .8, 1.6)
    f.groove("fold", [(390, 210), (455, 300), (480, 400), (440, 480)], "#4a2a1c", .7, 1.0)
    f.eye(376, 262, 54, "#cfc3b0", "#96654a")
    f.body.append({"name": "rod", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((318, 195, 3.0), (290, 112, 1.6), (222, 45, 1.2), (148, 58, 1.0), (115, 140, .8))], "color": L_, "blend": 0, "curvature": 1})
    f.body.append(ball("lure", P(0, f.y(156), f.z(113)), P(5.5, 6, 5), "#f0e2b4"))
    f.body.append({"name": "horn", "points": [P(0, f.y(y), f.z(x), r) for x, y, r in ((462, 150, 3.0), (478, 118, 1.6), (494, 95, .5))], "color": L_, "blend": 0, "curvature": 1})
    f.fin("tail", [(760, 295, 868, 215), (770, 305, 930, 250), (775, 325, 946, 320), (770, 345, 928, 392), (755, 365, 878, 430)], F, rays=10, t=1.3)
    f.fin("dorsal", [(590, 215, 622, 155), (630, 230, 690, 165), (660, 260, 758, 225), (690, 290, 760, 278)], F, rays=8, t=1.3)
    f.fin("anal", [(620, 440, 672, 500), (640, 430, 752, 478), (660, 420, 748, 420)], F, rays=6, t=1.3)
    f.fin("pectoral", [(560, 318, 600, 240), (565, 330, 672, 260), (565, 345, 688, 325), (560, 358, 655, 378)], F, rays=8, t=1.3, side=(572, 345), spread=16)
    f.low = min(f.low, f.y(590))
    return f.done("Anglerfish 45 cm: round brown body, huge toothed mouth, a lure on its bent rod, fan fins", layers=[("Bone_teeth", "bone", bone)])


@piece("blobfish")
def blobfish():
    # 30 cm long, 22 cm wide, 18 cm high; a soft sagging pink head on the ground
    C, L_, F, E, D = "#eac4c0", "#e3a6a6", "#e4a3a4", "#f0d2cd", "#b9767c"
    def sp(n, at, size, b=0, **k): return ball(n, at, size, C, blend=b, **k)
    body = [sp("dome", [0, 34, 6], [66, 58, 58]), sp("crown", [0, 46, 0], [44, 38, 42], 9), sp("jowl", [17, 18, 14], [36, 34, 40], 8, mirror="x"), sp("chin", [0, 14, 20], [50, 26, 36], 8),
            {"name": "back", "points": [[0, 33, 0, 29], [0, 27, -20, 20], [0, 25, -34, 11], [0, 25, -42, 8]], "color": C, "blend": 8, "curvature": 1},
            sp("puddle", [0, 6, 6], [78, 16, 66], 8), sp("brow", [14, 47, 28], [20, 12, 14], 6, mirror="x"),
            box("floor", [0, -30, 0], [200, 60, 200], C, mode="sub"),
            {"name": "upperlip", "points": [[-25, 9, 30, 2.6], [-18, 19, 35.5, 4.2], [0, 26, 37.5, 4.6], [18, 19, 35.5, 4.2], [25, 9, 30, 2.6]], "color": L_, "blend": 2.5, "curvature": 1},
            {"name": "lowerlip", "points": [[-22, 7, 31, 2.2], [-12, 14, 37, 3.4], [0, 18, 39, 3.6], [12, 14, 37, 3.4], [22, 7, 31, 2.2]], "color": L_, "blend": 2, "curvature": 1},
            {"name": "nose", "points": [[0, 47, 30, 4], [0, 40, 36, 6], [0, 34, 39, 7.5]], "color": C, "blend": 6, "curvature": 1},
            sp("nosetip", [0, 33, 38], [19, 15, 15], 4),
            {"name": "mouthline", "points": [[-27, 7, 32, 1.1], [-15, 18, 39.5, 1.1], [0, 22, 42.5, 1.1], [15, 18, 39.5, 1.1], [27, 7, 32, 1.1]], "color": D, "blend": .6, "curvature": 1, "mode": "sub"},
            ball("socket", [15, 43, 29.5], [12, 12, 10], E, blend=2.5, mirror="x"), ball("eyeball", [15.5, 43, 33], [8, 8, 6], "#d9d4cc", mirror="x")]
    fins = []
    def flap(n, at, yaw, L, W, T, b=.8):
        kids = [ball("blade", [0, 0, L*.45], [W, T, L], F)]
        kids += [grp("grooves", [box(f"g{i}", [0, T/2, L*.62], [.7, 1.6, L*.55], D, rotate=[0, a, 0]) for i, a in enumerate((-16, -5, 6, 17))], mode="seam", blend=.8)]
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    fins += [flap("fin_r", [27, 4.8, 14], 66, 37, 22, 7), flap("fin_l", [-27, 4.8, 14], -66, 37, 22, 7)]
    tail = [grp("tail", [poly("fan", [(-1, -5), (14, -13), (17, 0), (14, 13), (-1, 5)], -2.2, 2.2, F, soft=1.5),
                         grp("rays", [box(f"r{i}", [9, 0, 0], [14, .7, 6], D, rotate=[0, 0, a]) for i, a in enumerate((-30, -10, 10, 30))], mode="seam", blend=.8)],
                at=[0, 25, -45], rotate=[0, 90, 0])]
    eyes = [ball("pupil", [15.8, 42.7, 35.4], [4.6, 4.6, 2.6], EYE, mirror="x"), ball("glint", [16.8, 43.7, 36.8], [1.1, 1.1, .8], WHITE, mirror="x")]
    s = .0033; place = {"scale": [s, s, s], "rotate": [0, -40, 0], "position": [0, 0, 0]}
    layers = [dict(layer("Fish", "fish", [grp("body", body), *fins, *tail], rough=.45), **place), dict(layer("Obsidian_eye", "obsidian", eyes), **place)]
    return "Blobfish 30 cm: sagging pink head with a drooping nose, wide frowning lips, small eyes, flopped side fins and a little fan tail", layers, \
        {"mount": "water", "sockets": {"head": {"takes": "head", "at": [0, round(55*s, 4), 0], "size": round(62*s, 4)}}}


@piece("deck_chair")
def deck_chair():
    # folding deck chair .66 wide, 1.0 high, .96 deep: two crossed wooden frames, a notched prop, one canvas sling
    W, W2, C, CE, B = "#a96d3c", "#8f5a30", "#e9e1cd", "#d5cab0", "#7d7a74"
    def bar(n, x, a, b, w, t, c, r=.25):
        dy, dz = b[0]-a[0], b[1]-a[1]
        return box(n, P(x, (a[0]+b[0])/2, (a[1]+b[1])/2), P(w, t, math.hypot(dy, dz)), c, rotate=[round(-math.degrees(math.atan2(dy, dz)), 3), 0, 0], round=r, mirror="x")
    top, foot, front, rear = (.99, -.40), (.025, .30), (.34, .47), (.03, -.44)   # (y, z)
    wood = [bar("back_frame", .298, top, foot, .036, .042, W), bar("seat_frame", .26, front, rear, .036, .046, W), bar("prop", .332, (.62, -.135), (.05, -.335), .028, .036, W2)]
    def rail(n, p, half, r=.018, c=W): return rod(n, [-half, p[0], p[1]], [half, p[0], p[1]], r, c, round_=.2)
    wood += [rail("top_rail", (.972, -.387), .325, .02), rail("foot_rail", (.04, .29), .315), rail("front_rail", (.338, .46), .28, .02),
             rail("rear_rail", (.042, -.425), .27), rail("prop_rail", (.062, -.331), .345, .016, W2)]
    for i, (y, z) in enumerate(((.078, -.37), (.092, -.30), (.108, -.23))):   # the notches the prop rests in
        wood.append(box(f"notch{i}", [.26, y, z], [.03, .028, .025], W2, rotate=[-18, 0, 0], round=.2, mirror="x"))
    pins = [rod("pin", [.24, .232, .15], [.325, .232, .15], .011, B, mirror="x"), rod("pin2", [.29, .62, -.135], [.355, .62, -.135], .011, B, mirror="x")]
    # the sling: from over the top rail down in one soft curve to the front rail (y, z)
    path = [(.975, -.365), (.76, -.255), (.55, -.165), (.39, -.075), (.29, .04), (.258, .17), (.275, .31), (.357, .46)]
    def cr(i, t):
        p = [path[max(i-1, 0)], path[i], path[i+1], path[min(i+2, len(path)-1)]]
        return tuple(.5*(2*p[1][d]+(p[2][d]-p[0][d])*t+(2*p[0][d]-5*p[1][d]+4*p[2][d]-p[3][d])*t*t+(3*p[1][d]-p[0][d]-3*p[2][d]+p[3][d])*t**3) for d in (0, 1))
    q = [cr(i, j/3) for i in range(len(path)-1) for j in range(3)]+[path[-1]]
    cloth, hems = [], []
    for i, (a, b) in enumerate(zip(q, q[1:])):
        dy, dz = b[0]-a[0], b[1]-a[1]; rx = round(-math.degrees(math.atan2(dy, dz)), 3); l = math.hypot(dy, dz)+.008
        mid = [0, (a[0]+b[0])/2, (a[1]+b[1])/2]
        cloth.append(box(f"c{i}", P(*mid), P(.466, .011, l), C, rotate=[rx, 0, 0], round=.3))
        hems.append(box(f"h{i}", P(.222, mid[1], mid[2]), P(.024, .016, l), CE, rotate=[rx, 0, 0], round=.3, mirror="x"))
    wraps = [rod("wrap_top", [-.233, .972, -.387], [.233, .972, -.387], .027, C, round_=.15), rod("wrap_front", [-.233, .338, .46], [.233, .338, .46], .027, C, round_=.15)]
    return "Deck chair: two crossed wooden frames with a notched prop, one plain canvas sling hanging from the top rail to the front rail", \
        [layer("Wood", "lumber", wood, finish="varnished"), layer("Cloth_canvas", "canvas", cloth+hems+wraps), layer("Steel", "steel", pins)], {"setting": ["garden"]}


run(__file__)
