"""HE37 First Nations pieces that live by Northwest Coast crest-style design: ring door, house front with two poles, lintel, bracket, eye frieze, bargeboards.
Usage: python tools/designs/he37.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
       python tools/designs/he37.py flat         (draws the flat designs in 2D to _scratch/he37/flat.png, no Geode)

Flat formline kit: a `Des` collects per colour what is added and what is cut out, as ovoids (`ov`) and swelling strokes (`st`); one black net with
holes, colours set in the holes with bare wood between. `layers` makes thin raised prisms of it, `ground` the sunk ground of an unpainted carving.
Pole kit: `Pole` places strokes and pads on the log, cut flat by a slightly larger log, so that figures keep its cylinder."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, L
from he01 import spl, R, frame
from he02 import smooth
from sh19 import boards, M as Mt, CD, GAP
FN = "first_nations/architecture/"
TYPES = {"door_ring_carved": "doors", "gable_posts_front": "gates", "lintel_formline": "doors", "bracket_formline": "brackets", "frieze_eyes": "carvings", "bargeboard_painted": "roofs"}
W, WL, WD, GR = "#a9713f", "#bd8650", "#6b3d22", "#4a2a17"
BLK, RED, TEAL = "#24211e", "#a8362a", "#3f8a80"
COL = {"black": BLK, "red": RED, "blue": TEAL}
sin = lambda a: math.sin(math.radians(a))
cos = lambda a: math.cos(math.radians(a))
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)


# ---------------------------------------------------------------- flat formline
class Des:
    """2D design. M maps (x, y) to (X, Y, turn in degrees); strokes are bent point by point, ovoids are placed and turned."""
    def __init__(s, M=None): s.M = M or (lambda x, y: (x, y, 0)); s.a = {k: [] for k in COL}; s.c = {k: [] for k in COL}; s.b = {k: [] for k in COL}
    def ov(s, k, x, y, w, h, ang=0, cut=False, bow=.30, rd=.8, late=False):
        X, Y, t = s.M(x, y); (s.b if late else s.c if cut else s.a)[k].append(("ov", X, Y, w, h, ang+t, bow, rd)); return s
    def st(s, k, pts, cut=False, m=1):
        p = [(*s.M(x, y)[:2], r) for x, y, r in smooth(pts, m)]; (s.c if cut else s.a)[k].append(("st", [(a, b, max(.004, r)) for a, b, r in p])); return s
    # --- compound forms
    def loc(s, x, y, ang):
        """Local frame at (x, y) turned by ang (still in the design's own coordinates)."""
        return lambda u, v: (x+u*cos(ang)-v*sin(ang), y+u*sin(ang)+v*cos(ang))
    def eye(s, x, y, w, h, ang=0, look=0, line=.115, k="black"):
        """Great eye: black ovoid ring heavy above, blue-green socket, bare pointed lids, black pupil ovoid with a red-free slit."""
        q = s.loc(x, y, ang); t = line*w*.62
        s.ov(k, x, y, w, h, ang); s.ov(k, *q(0, -t*.18), w-2*t, h-2.05*t, ang, cut=True)
        iw, ih, g = w-2*t, h-2.05*t, t*.30
        s.ov("blue", *q(0, -t*.18), iw-2*g, ih-2*g, ang)
        a, b = iw*.425, ih*.30; lens = [(-a, -b*.35, .006), (-a*.62, -b*.12, b*.52), (0, 0, b), (a*.62, -b*.12, b*.52), (a, -b*.35, .006)]
        s.st("blue", [(*q(u, v-t*.18), r) for u, v, r in lens], cut=True)
        s.ov(k, *q(look, -t*.10), b*2.3, b*1.7, ang, late=True)
        return s
    def joint(s, x, y, w, h, ang=0, line=.15, k="black", inner="blue"):
        """Joint ovoid: black ring, a coloured ring, a black heart with a bare slit above it."""
        q = s.loc(x, y, ang); t = line*h
        s.ov(k, x, y, w, h, ang); iw, ih = w-1.7*t, h-2*t
        s.ov(k, *q(0, -t*.2), iw, ih, ang, cut=True); g = t*.36
        s.ov(inner, *q(0, -t*.2), iw-2*g, ih-2*g, ang); s.ov(inner, *q(0, -t*.42), iw-2*g-1.7*t, ih-2*g-1.6*t, ang, cut=True)
        s.ov(k, *q(0, -t*.62), iw-2*g-2.5*t, (ih-2*g-1.6*t)*.62, ang, late=True)
        return s
    def u(s, x, y, l, w, ang=0, t=.17, k="black", fill="red", split=True, open_=1.0, lean=0):
        """U form: hairpin whose legs taper, round end at length l along `ang`; a coloured U inside, split by a bare wedge."""
        q = s.loc(x, y, ang); h = w/2; T = t*w
        p = [(0, h*open_, T*.22), (l*.38, h*.98, T*.55), (l*.76, h*.80, T*.85), (l*.985, h*.36, T*1.0), (l, 0, T*1.02), (l*.985, -h*.36, T*1.0), (l*.76, -h*.80, T*.85), (l*.38, -h*.98, T*.55), (0, -h*open_, T*.22)]
        s.st(k, [(*q(a, b+lean*(1-a/l)), r) for a, b, r in p])
        if fill:
            r = h-T*1.45; e = l-T*1.55-r*.9
            s.st(fill, [(*q(l*.10, lean*.9), r*.80), (*q(l*.45, lean*.5), r*.98), (*q(e, 0), r*.88)])
            if split: s.st(fill, [(*q(-l*.10, lean*1.1), r*.72), (*q(l*.18, lean*.7), r*.42), (*q(l*.42, lean*.3), r*.17), (*q(l*.56, lean*.2), .004)], cut=True)
        return s
    # --- output
    def count(s): return sum(len(v) for d in (s.a, s.c, s.b) for v in d.values())
    def prims(s, items, c, z, depth):
        out = []
        for i, it in enumerate(items):
            if it[0] == "st": out.append(spl(f"stroke{i}", [(x, y, z, max(.010, r)) for x, y, r in it[1]], c))
            else:
                _, x, y, w, h, a, bow, rd = it; r = w*w/(8*h*bow)+h*bow/2
                out.append(grp(f"ovoid{i}", [box("body", [0, 0, 0], R([w, depth, h]), c, bevel=rd, rotate=[90, 0, 0]), cyl("bow", R([0, h/2-r, 0]), round(r, 4), depth*2, c, axis="z", mode="intersect", blend=round(h*.12, 4))], at=R([x, y, z]), rotate=R([0, 0, a])))
        return out
    def field(s, k, c, z, rise, depth=.08, n=None):
        """One colour as a raised slab from z-.05 to z+rise."""
        kids = [grp("adds", s.prims(s.a[k], c, z, depth))]
        if s.c[k]: kids.append(grp("cuts", s.prims(s.c[k], c, z, depth*1.4), mode="sub"))
        if s.b[k]: kids += s.prims(s.b[k], c, z, depth)
        return grp(n or k, kids+[box("slab", [0, 0, z+rise/2-.025], [9, 9, rise+.05], c, mode="intersect")])
    def layers(s, z, rise=.014, wrap=lambda g: [g], names=None):
        return {k: wrap(s.field(k, COL[k], z, rise*f)) for k, f in (("black", 1), ("red", .72), ("blue", .5)) if s.a[k]}
    def raster(s, w, h, px=420, bg=(178, 122, 70), mirror=True):
        """The design as a picture: the same shapes in numpy."""
        n, m = int(w*px), int(h*px); X, Y = np.meshgrid((np.arange(n)+.5)/px-w/2, h/2-(np.arange(m)+.5)/px)
        if mirror: X = abs(X)
        def f(it):
            if it[0] == "st":
                d = np.full(X.shape, 9.); p = smooth(it[1], 5)
                for (x0, y0, r0), (x1, y1, r1) in zip(p, p[1:]):
                    ux, uy = x1-x0, y1-y0; t = np.clip(((X-x0)*ux+(Y-y0)*uy)/(ux*ux+uy*uy+1e-9), 0, 1); d = np.minimum(d, np.hypot(X-x0-t*ux, Y-y0-t*uy)-(r0+t*(r1-r0)))
                return d
            _, x, y, w_, h_, a, bow, rd = it; u = (X-x)*cos(a)+(Y-y)*sin(a); v = -(X-x)*sin(a)+(Y-y)*cos(a); r = rd*min(w_, h_)/2; R_ = w_*w_/(8*h_*bow)+h_*bow/2
            qx, qy = abs(u)-w_/2+r, abs(v)-h_/2+r
            return np.maximum(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r, np.hypot(u, v-h_/2+R_)-R_)
        im = np.zeros((*X.shape, 3), np.uint8); im[:] = bg
        for k in ("blue", "red", "black"):
            if not s.a[k]: continue
            on = np.min([f(i) for i in s.a[k]], 0) < 0
            if s.c[k]: on &= ~(np.min([f(i) for i in s.c[k]], 0) < 0)
            if s.b[k]: on |= np.min([f(i) for i in s.b[k]], 0) < 0
            im[on] = tuple(int(COL[k][i:i+2], 16) for i in (1, 3, 5))
        return im


# ---------------------------------------------------------------- the five flat designs
def d_frieze():
    """Right half; the board is 2.2 x .42, centre at 0."""
    d = Des()
    d.eye(.40, .010, .50, .315, -5)
    d.st("black", [(.27, .150, .010), (.18, .135, .022), (.105, .075, .030), (.055, -.02, .030), (.022, -.11, .026), (0, -.165, .022)])     # the line springs from the middle over the eye
    d.st("black", [(0, -.168, .022), (.16, -.176, .014), (.36, -.163, .018), (.58, -.170, .020), (.74, -.160, .022)])                       # and runs on under it to the U
    d.st("red", [(.105, -.115, .006), (.135, -.085, .020), (.165, -.105, .022), (.235, -.135, .006)])
    d.st("black", [(.60, .10, .012), (.68, .145, .024), (.80, .165, .022), (.92, .150, .026), (1.005, .08, .034), (1.02, -.02, .036), (.99, -.11, .033), (.90, -.160, .024), (.74, -.162, .020)])
    d.st("red", [(.72, .02, .050), (.80, .012, .078), (.90, .0, .078)]); d.st("red", [(.62, .02, .062), (.74, .008, .040), (.83, .0, .016), (.875, -.004, .005)], cut=True)
    d.st("blue", [(.665, -.115, .006), (.70, -.095, .020), (.735, -.108, .012), (.77, -.122, .005)])
    d.st("blue", [(.0, .03, .006), (.012, .085, .024), (.03, .14, .034), (.0, .155, .040)])                                               # forehead between the lines
    return d


def ring_map(a=.680, b=.912):
    def M(t, v):
        """t degrees from the top (to +x), v outwards from the middle of the ring."""
        x, y = a*sin(t), b*cos(t); nx, ny = sin(t)/a, cos(t)/b; l = math.hypot(nx, ny); nx, ny = nx/l, ny/l
        return x+nx*v, y+ny*v, math.degrees(math.atan2(-nx, ny))
    return M
def d_ring():
    M = ring_map(); d = Des(M)
    def at(t, v, f):
        """A form drawn in metres in the straight frame standing at t, v."""
        X, Y, a = M(t, v); e = Des(lambda x, y: (X+x*cos(a)-y*sin(a), Y+x*sin(a)+y*cos(a), a)); f(e)
        for k in COL: d.a[k] += e.a[k]; d.c[k] += e.c[k]; d.b[k] += e.b[k]
    at(27, .006, lambda e: e.eye(0, 0, .53, .315, -2, line=.12))
    d.st("black", [(13, .165, .012), (7, .150, .024), (3.0, .09, .030), (1.4, .0, .028), (0, -.09, .024)], m=2)
    d.st("black", [(0, -.115, .026), (12, -.150, .016), (28, -.158, .018), (46, -.150, .022), (58, -.12, .024)], m=2)
    d.st("blue", [(0, .165, .040), (1.0, .11, .026), (0, .05, .006)])
    d.st("red", [(3.6, -.070, .006), (7, -.062, .021), (10, -.090, .016), (15, -.120, .006)])
    at(65, .0, lambda e: e.u(.13, 0, .27, .325, 180, open_=.92))
    at(90, .0, lambda e: e.joint(0, 0, .42, .320, 0))
    at(114, .0, lambda e: e.u(-.13, 0, .27, .32, 0, open_=.92))
    at(141, .0, lambda e: e.joint(0, 0, .37, .290, 0))
    d.st("black", [(45, .145, .014), (56, .160, .022), (70, .158, .024), (84, .145, .018)], m=2); d.st("black", [(96, .145, .018), (108, .155, .024), (124, .145, .024), (134, .12, .018)], m=2)
    # tail: a fan of U forms at the foot
    d.st("black", [(146, -.115, .018), (158, -.135, .026), (168, -.140, .030), (180, -.135, .030)], m=2)
    at(166, .0, lambda e: e.u(.01, -.115, .27, .175, 97, t=.2))
    d.st("black", [(180, -.12, .040), (180, .02, .026), (180, .135, .022)])
    return d


def d_barge(L_=1.90):
    """Along one board: x from the apex end outwards, y up across it (+-.15)."""
    d = Des()
    d.eye(.40, .0, .44, .27, 0)
    d.st("black", [(.60, .10, .016), (.72, .128, .020), (.86, .128, .018), (1.0, .125, .012)])
    d.st("black", [(.60, -.10, .016), (.72, -.128, .018), (.86, -.128, .018), (1.0, -.125, .012)])
    d.u(.83, 0, .20, .235, 180, t=.15)
    d.joint(1.03, 0, .37, .265, 0)
    d.st("black", [(1.16, .115, .016), (1.30, .130, .018), (1.46, .120, .014)]); d.st("black", [(1.16, -.115, .016), (1.30, -.130, .018), (1.46, -.120, .014)])
    d.u(1.24, 0, .21, .235, 0, t=.15)
    d.u(1.46, .060, .33, .125, 0, t=.17, fill="blue"); d.u(1.46, -.066, .33, .125, 0, t=.17, fill="blue")
    d.u(.215, 0, .25, .235, 180, t=.15)                                    # the two boards' first U forms meet in the ridge joint
    d.st("black", [(.12, .118, .014), (.22, .130, .018), (.34, .118, .012)]); d.st("black", [(.12, -.118, .014), (.22, -.128, .018), (.34, -.115, .012)])
    return d


def d_lintel():
    """Right half of an unpainted beam face 2.4 x .42: everything is in 'black' = wood left standing."""
    d = Des()
    d.ov("black", .43, 0, .52, .30, 4); d.ov("black", .43, -.008, .425, .200, 4, cut=True); d.ov("black", .43, -.004, .30, .125, 4, late=True)
    d.st("black", [(0, .035, .036), (.045, .08, .030), (.10, .125, .022), (.20, .150, .014), (.30, .15, .010)]); d.st("black", [(0, -.15, .022), (.07, -.10, .030), (.14, -.125, .022), (.26, -.155, .014), (.38, -.15, .010)])
    d.st("black", [(0, -.045, .024), (.06, -.035, .016), (.13, -.045, .006)])
    d.st("black", [(.60, .125, .014), (.74, .150, .024), (.90, .145, .024), (1.03, .10, .030), (1.075, .01, .032), (1.05, -.08, .028), (.96, -.135, .024), (.85, -.12, .022), (.80, -.06, .020), (.85, -.01, .016), (.91, -.03, .010)])
    d.ov("black", .90, .060, .19, .105, -6); d.ov("black", .90, .056, .115, .050, -6, cut=True); d.ov("black", .90, .054, .06, .026, -6)
    d.st("black", [(.58, -.12, .012), (.66, -.150, .020), (.76, -.155, .014), (.84, -.15, .008)]); d.st("black", [(.715, .075, .008), (.735, .02, .020), (.70, -.05, .024), (.645, -.09, .010)])
    return d


def flat():
    from PIL import Image
    rg = d_ring().raster(1.8, 2.3, 330); yy, xx = np.mgrid[0:rg.shape[0], 0:rg.shape[1]]; xx = xx/330-.9; yy = yy/330-1.15
    out = ((xx/.865)**2+(yy/1.1)**2 > 1) | ((xx/.495)**2+(yy/.725)**2 < 1); rg[out] = 20
    ims = [d_frieze().raster(2.2, .42), d_lintel().raster(2.4, .42), rg]
    b = d_barge(); g = Des(lambda x, y: (x-.95, y, 0)); pass
    sh = lambda it: ("st", [(x-.95, y, r) for x, y, r in it[1]]) if it[0] == "st" else ("ov", it[1]-.95, *it[2:])
    g.a = {k: [sh(i) for i in v] for k, v in b.a.items()}; g.c = {k: [sh(i) for i in v] for k, v in b.c.items()}; g.b = {k: [sh(i) for i in v] for k, v in b.b.items()}; ims.append(g.raster(1.9, .34, mirror=False))
    w = max(ims[0].shape[1], ims[1].shape[1]); h = ims[0].shape[0]+ims[1].shape[0]+ims[3].shape[0]+30
    o = Image.new("RGB", (w+ims[2].shape[1]+10, max(h, ims[2].shape[0]))); y = 0
    for i in (0, 1, 3): o.paste(Image.fromarray(ims[i]), (0, y)); y += ims[i].shape[0]+15
    o.paste(Image.fromarray(ims[2]), (w+10, 0)); (ROOT/"_scratch/he37").mkdir(exist_ok=True); o.save(ROOT/"_scratch/he37/flat.png")
    print({n: f().count() for n, f in (("frieze", d_frieze), ("lintel", d_lintel), ("ring", d_ring), ("barge", d_barge))})



# ---------------------------------------------------------------- carved poles: the log keeps its cylinder
RL = .30
CRM = "#dcc08a"
class Pole:
    """One log, centre line x = z = 0, facing +z, radius RL. Layers w, k (black), r (red), b (blue), c (cream), everything in mirrored halves."""
    def __init__(s): s.l = {k: [] for k in "wkrbc"}
    def p(s, az, y, q=0): return ((RL+q)*sin(az), y, (RL+q)*cos(az))
    def bands(s, k, n, strokes, rise, c, blend=0):
        """Bold flat relief: swelling strokes (az, y, r) laid on the log and cut flat by a log `rise` larger."""
        kids = [spl(f"{n}{i}", [(*s.p(a, y, max(0, rise-.55*r)), r) for a, y, r in q], c, blend) for i, q in enumerate(strokes)]
        ys = [y for q in strokes for _, y, _ in q]; m = (min(ys)+max(ys))/2; h = max(ys)-min(ys)+.4
        s.l[k].append(grp(n, kids+[cyl("log_face", R([0, m, 0]), RL+rise, h, c, mode="intersect", blend=.006)], mirror="x"))
    def eye(s, az, y, a, b, tilt, q=-.055, look=0, turn=.8):
        """Ovoid-lidded eye: a round eyeball in its socket, clear black lid line, cream, black iris; stepped like terraces."""
        at = R(s.p(az, y, q)); nn = np.array([sin(az*turn), -.08, cos(az*turn)]); ro = frame(nn, (0, 1, 0)); D = .075
        ell = lambda d, c, **k: ball("ball", [0, 0, 0], [2*a*1.35+2*d, 2*b*1.62+2*d, 2*D+2*d], c, **k)
        def lens(g, d, c):
            R_ = (a*a+b*b)/(2*b); return grp("lids", [cyl("up", [0, b-R_, 0], R_+g, .4, c, axis="z"), cyl("low", [0, R_-b*.85, 0], R_+g, .4, c, axis="z", mode="intersect"), ell(d, c, mode="intersect")])
        put = lambda k, kids: s.l[k].append(grp("eye", [grp("tilt", kids, rotate=[0, 0, tilt])], at=at, rotate=ro, mirror="x"))
        put("w", [ell(0, WL)]); put("k", [lens(.016, .009, BLK), grp("iris", [box("ovoid", [look, b*.10, D-.02], [b*2.15, b*1.80, .10], BLK, round=.62), cyl("up", [0, b-(a*a+b*b)/(2*b), 0], (a*a+b*b)/(2*b)+.008, .4, BLK, axis="z", mode="intersect")])]); put("c", [lens(0, .017, CRM)])
    def head(s, y, eye=(33, .40, .088, .050, 6), socket=TEAL, brow=((3, .485, .030), (18, .535, .048), (40, .555, .052), (62, .510, .036), (80, .43, .014)), c=W):
        az, ey, a, b, tl = eye
        s.l["w"].append(ball("socket", R(s.p(az+2, y+ey-.005, .035)), [.265, .195, .20], socket, mode="sub", rotate=[0, az, 0], mirror="x"))
        s.bands("k", "brow", [[(q, y+v, r) for q, v, r in brow]], .034, BLK)
        s.late = (az, y+ey, a, b, tl)
    def limbs(s, y, arm, leg, c, k="w", fingers=4, claw=True, hand=(24, .30), hr=.027, joint=TEAL, knee=(63, .175)):
        s.bands(k, "arm", [[(a, y+v, r) for a, v, r in arm]], .030, c)
        s.bands(k, "leg", [[(a, y+v, r) for a, v, r in leg]], .042, c)
        az, v = hand
        s.bands("w", "fingers", [[(az+15-i*10, y+v+.05, hr), (az+13-i*10, y+v-.045, hr*.92)] for i in range(fingers)], .060, WL)
        if claw: s.bands("k", "claws", [[(az+13-i*10, y+v-.052, hr*.70), (az+12-i*10, y+v-.092, hr*.42)] for i in range(fingers)], .068, BLK)
        s.bands("w", "toes", [[(13+i*13, y+.070, .030), (12+i*13, y+.030, .032)] for i in range(3)], .075, WL)
        # joint ovoid on the knee: black, colour, black heart
        ka, kv = knee
        for kk, w, r_, q, cc in (("k", 8, .058, .052, BLK), ("b" if joint == TEAL else "r", 7, .038, .060, joint), ("k", 4, .019, .068, BLK)): s.bands(kk, "joint", [[(ka-w, y+kv, r_), (ka+w, y+kv, r_)]], q, cc)
    def body(s, y, h, c=WD): s.l["w"].append(grp("sunk", [cyl("o", R([0, y+h/2, 0]), RL+.2, h, c), cyl("core", R([0, y+h/2, 0]), RL-.045, h+.1, c, mode="sub"), box("front_half", [0, y+h/2, .5+RL*-.35], [2, h+.1, 1], c, mode="intersect")], mode="sub"))
    def done(s, y0): return s.l

ARM = ((78, .60, .050), (82, .47, .072), (72, .35, .068), (48, .33, .055), (32, .37, .050))
LEG = ((76, .07, .060), (74, .19, .080), (54, .27, .088), (36, .25, .078), (30, .13, .062), (28, .05, .056))
def bear(P, y):
    P.body(y+.02, .56); P.head(y+.60, eye=(35, .385, .088, .046, 7))
    P.limbs(y, ARM, LEG, RED, "r")
    P.bands("w", "chest", [[(0, y+.54, .10), (14, y+.50, .09), (12, y+.40, .06)]], .0, W); P.bands("k", "chest_u", [[(0, y+.41, .016), (12, y+.45, .017), (16, y+.55, .010)]], .012, BLK)
    h = y+.60
    # muzzle: a broad block from the brow down, hewn planes, black nose with comma nostrils at its corners
    P.l["w"] += [box("bridge", R([0, h+.345, .255]), [.19, .30, .16], W, round=.3, rotate=[-24, 0, 0]), box("snout", R([0, h+.235, .285]), [.290, .175, .27], W, round=.45, blend=.02, rotate=[6, 0, 0])]
    P.l["k"] += [grp("nose", [box("pad", R([0, h+.265, .395]), [.215, .100, .10], BLK, round=.55, rotate=[-12, 0, 0]), ball("nostril", R([.098, h+.248, .435]), [.075, .050, .10], RED, mode="sub", rotate=[0, 0, 25], mirror="x"), box("split", R([0, h+.235, .45]), [.012, .07, .05], RED, mode="sub")])]
    P.bands("r", "lips", [[(0, h+.133, .019), (24, h+.139, .021), (48, h+.160, .022), (61, h+.115, .022), (50, h+.052, .021), (24, h+.022, .021), (0, h+.018, .021)]], .042, RED)
    P.bands("k", "gape", [[(0, h+.078, .046), (28, h+.082, .046), (52, h+.105, .034)]], .010, BLK)
    P.bands("c", "teeth", [[(a, h+.104, .021), (a, h+.052, .021)] for a in (4.6, 14.2, 23.8, 33.4)], .026, CRM); P.bands("c", "fang", [[(44, h+.125, .024), (44, h+.050, .010)]], .034, CRM)
    P.bands("w", "ear", [[(50, h+.60, .062), (50, h+.72, .060)]], .050, W); P.bands("r", "ear_bowl", [[(50, h+.61, .024), (50, h+.72, .032)]], .062, RED)
def raven(P, y):
    P.body(y+.02, .60); P.head(y+.62, eye=(35, .38, .084, .050, 4), brow=((3, .47, .030), (18, .535, .050), (40, .56, .054), (62, .515, .040), (84, .42, .016)))
    h = y+.62
    P.l["k"].append(grp("beak", [box("upper", [0, .20, 0], [.215, .46, .25], BLK, cone=.80, round=.18), box("mouth", [0, .12, .055], [.4, .50, .022], RED, mode="sub", rotate=[3, 0, 0])], at=R([0, h+.285, .20]), rotate=[107, 0, 0]))
    P.bands("r", "gape", [[(20, h+.215, .020), (38, h+.200, .030), (56, h+.225, .030), (66, h+.285, .020), (62, h+.33, .008)]], .030, RED)
    # folded wing: ovoid shoulder, three long feathers
    P.bands("k", "wing", [[(62, y+.50, .080), (72, y+.52, .096), (84, y+.50, .080)], [(40, y+.44, .022), (33, y+.26, .034), (36, y+.06, .030)], [(58, y+.44, .040), (54, y+.24, .040), (56, y+.05, .030)], [(84, y+.44, .060), (78, y+.24, .044), (78, y+.05, .030)]], .040, BLK)
    P.bands("b", "wing_joint", [[(64, y+.505, .040), (72, y+.515, .056), (81, y+.505, .042)]], .050, TEAL); P.bands("k", "wing_heart", [[(69, y+.505, .022), (76, y+.505, .022)]], .058, BLK)
    P.bands("r", "feather_red", [[(45, y+.33, .014), (44, y+.20, .026), (46, y+.08, .010)], [(67, y+.33, .014), (66, y+.20, .028), (67, y+.08, .010)]], .022, RED)
    # breast and claws holding the bear's brow
    P.bands("w", "breast", [[(0, y+.52, .07), (10, y+.44, .09), (12, y+.32, .075), (4, y+.24, .04)]], .012, W)
    P.bands("r", "breast_u", [[(0, y+.30, .022), (10, y+.35, .020), (13, y+.45, .010)]], .022, RED)
    P.bands("k", "claws", [[(7+i*9, y+.17, .024), (6+i*9, y+.08, .026), (6+i*9, y+.0, .016)] for i in range(3)], .066, BLK)
def man(P, y):
    P.body(y+.02, .58); P.head(y+.60, eye=(33, .375, .080, .038, 2), brow=((8, .435, .020), (18, .468, .036), (38, .492, .042), (58, .470, .034), (76, .40, .012)))
    P.limbs(y, ARM, LEG, W, claw=False); h = y+.60
    P.bands("w", "chest", [[(0, y+.55, .10), (16, y+.51, .09), (14, y+.38, .06)]], .0, W); P.bands("r", "collar", [[(0, y+.43, .018), (14, y+.47, .018), (24, y+.55, .014)]], .012, RED)
    P.l["w"] += [grp("nose", [box("wedge", R([0, h+.310, .300]), [.150, .30, .17], W, round=.22, cone=.52, rotate=[-15, 0, 0]), ball("wing", R([.058, h+.198, .322]), [.080, .070, .090], W, blend=.012, mirror="x")]),
                 ball("nostril", R([.044, h+.168, .345]), [.044, .030, .06], GR, mode="sub", mirror="x")]
    # a firm closed mouth: two flat lips, the line between them a little lowered at the ends
    P.bands("w", "mouth_ground", [[(0, h+.085, .055), (24, h+.085, .052), (40, h+.075, .030)]], .016, W)
    P.bands("r", "lips", [[(0, h+.108, .016), (10, h+.112, .018), (26, h+.098, .015), (34, h+.076, .008)], [(0, h+.062, .018), (14, h+.062, .018), (27, h+.066, .013), (34, h+.074, .008)]], .034, RED)
    P.bands("k", "cheek_u", [[(50, h+.02, .010), (50, h+.12, .022), (60, h+.21, .028), (74, h+.20, .024), (82, h+.10, .010)]], .014, BLK); P.bands("r", "cheek_red", [[(64, h+.04, .012), (65, h+.10, .024), (66, h+.135, .022)]], .010, RED)
    P.bands("w", "ear", [[(90, h+.44, .030), (94, h+.36, .042), (92, h+.25, .028)]], .050, W)
def frog(P, y):
    P.body(y+.02, .50); P.head(y+.54, eye=(37, .425, .096, .052, 8), brow=((9, .47, .020), (20, .535, .034), (38, .575, .040), (58, .540, .032), (73, .45, .014)))
    h = y+.54
    P.limbs(y, ((80, .54, .050), (84, .40, .066), (74, .30, .062), (50, .33, .050), (30, .31, .045)), ((80, .07, .060), (82, .22, .075), (62, .24, .080), (46, .16, .066), (40, .06, .056)), TEAL, "b", claw=False, hand=(10, .28), fingers=3, hr=.030, joint=RED, knee=(66, .20))
    P.l["w"].append(ball("nostril", R([.050, h+.300, .335]), [.046, .034, .06], BLK, mode="sub", rotate=[0, 0, 20], mirror="x"))
    P.bands("w", "muzzle", [[(0, h+.27, .075), (30, h+.24, .085), (60, h+.17, .080)], [(0, h+.14, .11), (30, h+.14, .11), (55, h+.14, .09)]], .034, W)
    P.bands("r", "lips", [[(0, h+.178, .023), (30, h+.180, .024), (60, h+.200, .025), (80, h+.170, .025), (62, h+.112, .024), (30, h+.086, .024), (0, h+.084, .024)]], .058, RED)
    P.bands("k", "gape", [[(0, h+.131, .034), (40, h+.133, .034), (70, h+.160, .024)]], .040, BLK)
    P.bands("b", "cheek", [[(56, h+.27, .012), (68, h+.29, .030), (82, h+.34, .030), (86, h+.44, .014)]], .014, TEAL); P.bands("b", "crown", [[(0, h+.44, .030), (0, h+.52, .046), (0, h+.58, .030)]], .012, TEAL)
    P.bands("w", "belly", [[(0, y+.44, .08), (14, y+.42, .07)]], .0, W)
def pole(kind):
    """Two beings, 1.25 high each, foot .36 and top. Returns layers for a pole standing on y 0."""
    P = Pole(); f = .36; top = f+2.52
    P.l["w"] += [cyl("log", [0, top/2+.1, 0], RL, top+.2, W)]
    lateeyes = []
    for fn, y in ((bear, f), (raven, f+1.25)) if kind == 0 else ((frog, f), (man, f+1.20)):
        fn(P, y); lateeyes.append(P.late)
    for az, y, a, b, tl in lateeyes: P.eye(az, y, a, b, tl)
    P.l["w"] += [cyl("foot", [0, f/2, 0], RL+.075, f, "#94603a", round=.10), cyl("foot_ring", [0, f-.05, 0], RL+.095, .05, WD, round=.2)]
    if kind == 0: P.l["w"] += [cyl("cap", [0, top+.16, 0], RL+.035, .40, WL, round=.12), cyl("cap_line", [0, top+.06, 0], RL+.055, .045, WD, round=.2)]
    else:                                                       # a crest hat: wide brim, stacked rings
        t2 = f+1.20+1.17
        P.l["w"] += [S("cylinder", "brim", [0, t2+.05, 0], [.90, .13, .90], WL, cone=0, round=.35), cyl("crown", [0, t2+.18, 0], .26, .20, W, round=.10),
                     cyl("ring", [0, t2+.35, 0], .175, .092, WL, round=.45, repeat=lin(1, 3, 1, 0, .10, 0)), cyl("ring_core", [0, t2+.33, 0], .145, .30, WD)]
        P.l["r"].append(cyl("brim_line", [0, t2+.05, 0], .458, .035, RED, round=.2)); P.l["k"].append(cyl("crown_line", [0, t2+.20, 0], .268, .05, BLK, round=.2))
    return P.l


# ---------------------------------------------------------------- the assets
PAINT = {"black": "Wood_black", "red": "Wood_red", "blue": "Wood_blue"}
CEDAR = Mt("cedar", finish=["carved"]); PAINTED = Mt("cedar", finish=["carved", "painted"])
def tg(is_, aka, mount, extra=(), **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": ["town", "home"], "layers": {"Wood": CEDAR, **{x: PAINTED for x in extra}}, **k}
def painted(wood, pl): return [L("Wood", wood, .8)]+[L(PAINT[k], v, .6) for k, v in pl.items()]
def net(d, n, z, c, clip, mode="sub", raised=True, mirror="x"):
    """Unpainted carving. raised: `clip` (panel shapes) is sunk round the forms left standing; else the forms themselves are grooves, `clip` cuts their depth."""
    g = [grp("adds", d.prims(d.a["black"], c, z, .3))]
    if d.c["black"]: g.append(grp("cuts", d.prims(d.c["black"], c, z, .4), mode="sub"))
    g += d.prims(d.b["black"], c, z, .3)
    return grp(n, [*clip, grp("forms", g, mode="sub")] if raised else [grp("forms", g), *clip], mode=mode, **({"mirror": mirror} if mirror else {}))

def frieze_eyes():
    d = d_frieze(); y = .17+.21; Z = .26
    wood = [bx("beam", -1.1, 1.1, .17, .59, 0, Z, W), grp("chamfers", [box("c", R([0, y+s*.21, Z]), [3, .030, .030], WL, rotate=[45, 0, 0]) for s in (1, -1)], mode="sub"),
            box("bracket", [.70, .10, .125], [.32, .20, .25], W, round=.04, mirror="x")]
    e = Des(); e.ov("black", 0, 0, .150, .125); e.ov("black", 0, -.004, .098, .076, cut=True); e.ov("black", 0, -.004, .056, .036, late=True)
    for s in (1, -1): e.st("black", [(s*.095, .062, .007), (s*.118, .02, .013), (s*.115, -.03, .013), (s*.088, -.065, .007)])
    wood.append(grp("bracket_carving", [grp("one", [net(e, "g", 0, GR, [bx("depth", -.13, .13, -.08, .08, -.016, .1, GR, mode="intersect")], mode="add", raised=False, mirror=None)], at=[.70, .092, .25])], mirror="x", mode="sub"))
    pl = d.layers(0, .017, lambda g: [grp("both", [grp("on_board", [g], at=[0, y, Z])], mirror="x")])
    return ("Eye frieze. Mass: one squared cedar beam, back flat on the wall, ends cut flat and square so that boards run on in a row at a pitch of 2.2 m; two short bracket blocks under it. Cut: arrises, carved figures in the blocks. Added: one design of our own over the whole face, half and mirrored: a black line that springs from the middle, swells over two great ovoid eyes and closes round a red split U at each end; blue-green sockets, bare cedar between, each colour its own thin step.",
            tg("frieze", ["crest board", "painted board", "carved beam", "eye frieze", "house board", "northwest coast carving"], "wall", list(PAINT.values())), painted(wood, pl))

def bargeboard_painted():
    A, LN, hw, T = 37, 1.84, .19, .12; Y = LN*sin(A)+hw*cos(A)
    turn = lambda n, kids, **k: grp(n, [grp("turned", kids, at=R([0, Y, 0]), rotate=[0, 0, -A])], mirror="x", **k)
    d0 = d_barge(); M = lambda x, y: (x*.975, y, 0); d = Des(M); d.a, d.b, d.c = [{k: [("st", [(a*.965, b, r) for a, b, r in i[1]]) if i[0] == "st" else ("ov", i[1]*.965, *i[2:]) for i in v] for k, v in q.items()} for q in (d0.a, d0.b, d0.c)]
    wood = [turn("boards", [bx("board", -.4, LN, -hw+.012, hw-.012, -T/2, T/2, W)]), box("joint", [0, Y, T/2], [.014, .9, .02], GR, mode="sub"),
            bx("cleat", -.33, .33, Y-.30, Y-.12, -T/2-.075, -T/2+.01, WD, .1), grp("peg", [cyl("p", R([.20, Y-.21, -T/2-.08]), .028, .05, WL, axis="z")], mirror="x")]
    pl = d.layers(T/2, .016, lambda g: [turn("both", [g])])
    pl["red"] = pl["red"]+[turn("rims", [grp("rim", [bx("lip", -.4, LN+.0, hw-.040, hw+.004, -T/2-.012, T/2+.032, RED, .1), bx("lip2", -.4, LN, -hw-.004, -hw+.036, -T/2-.012, T/2+.032, RED, .1)])])]
    return ("Pair of bargeboards. Mass: two straight cedar boards meeting at the ridge at 37 degrees, lower ends cut square; built once and mirrored, the mirror cuts the joint. Added: a cleat with pegs behind the joint, red raised rims along both edges, and between them a chain of crest-style forms of our own: great eye, red split U, joint ovoid, U, two blue-green feathers, tied by black lines above and below, bare cedar between.",
            tg("bargeboard", ["gable board", "painted gable", "roof trim", "house front board", "crest board"], "roof", list(PAINT.values())), painted(wood, pl))

def door_ring_carved():
    cy = 1.10; ell = lambda n, w, h, c, D, **k: S("cylinder", n, [0, 0, 0], R([2*w, D, 2*h]), c, rotate=[90, 0, 0], **k)
    D, z = .46, .23
    ringg = [ell("outer", .865, 1.10, W, D, round=.05), ell("hole", .495, .725, WL, 2, mode="sub"),
             grp("edge_groove", [grp("g", [ell("o", .95, 1.2, WD, .05), ell("i", .853, 1.088, WD, .2, mode="sub")], at=[0, 0, .10])], mode="sub", mirror="z"),
             grp("reveal", [ell("step", .513, .743, WL, .06)], at=[0, 0, z], mode="sub") ]
    d = d_ring()
    clip = lambda c: [ell("inside_rim", .840, 1.075, c, 3, mode="intersect"), ell("clear_of_hole", .525, .755, c, 3, mode="sub")]
    pl = {k: [grp("both", [grp("face", [d.field(k, COL[k], z, .016*f, n=k)]+clip(COL[k]))], at=[0, cy, 0], mirror="xz")] for k, f in (("black", 1), ("red", .72), ("blue", .5))}
    wood = [grp("ring", ringg, at=[0, cy, 0])]
    return ("Oval entrance ring, set in a plank wall. Mass: one thick upright oval of cedar. Cut: the oval way through with a small step, a groove round the outer edge. Added: one crest-style design of our own laid round it, half and mirrored, on both faces: two great eyes that meet over the head, black line running down the outer edge through red U forms and ovoid joints to a fan of tail feathers at the foot; bare cedar rim and gaps.",
            tg("door", ["oval doorway", "carved door ring", "entrance ring", "longhouse entrance", "round door", "portal"], "opening", list(PAINT.values()), cut={"shape": "circle", "at": [0, round(cy-.80, 3), 0], "size": [1.60, 1.60]}), painted(wood, pl))

def lintel_formline():
    d = d_lintel(); D = .54; y0, h = 1.76, .42; y = y0+h/2
    wood = [bx("beam", -1.2, 1.2, y0, y0+h, -D/2, D/2, W, .05)]
    panel = [box("panel", [0, 0, 0], [2.27, .365, .044], GR, bevel=.0, round=.3)]
    wood.append(grp("carving", [grp("on_face", [net(d, "sunk", 0, GR, panel, mode="add")], at=[0, y, D/2])], mirror="z", mode="sub"))
    post = [box("post", [0, y0/2, 0], [.36, y0+.04, .48], "#9b6438", round=.02, bevel=.10), grp("adze", [ball("scoop", R([x, v, .250]), [.17, .34, .034], "#92603a", rotate=[0, 0, a]) for x, v, a in ((-.07, .36, 3), (.06, .74, -4), (-.05, 1.10, 2), (.07, 1.42, -2))], mode="sub", mirror="z"),
            grp("side_check", [bx("c", .15, .2, .22, .24, -.5, .5, GR)], mode="sub")]
    wood += [grp("posts", [grp("post", post, at=[.86, 0, 0])], mirror="x"), grp("shoulder", [bx("s", .66, 1.06, y0-.045, y0+.01, -.255, .255, WD, .15)], mirror="x"),
             grp("pegs", [cyl("peg", [.86, y0+h, .0], .045, .07, WL, round=.2)], mirror="x")]
    return ("Open doorway: a carved lintel on two square posts. Mass: a heavy cedar beam lying on two posts, pegged from above. Cut: on both faces a panel sunk round one crest-style design left standing at the old surface, so it is drawn by its own shadow and has no paint: two great ovoids, a frontal nose and lip in the middle, a curling profile head at each end. Adze scoops in the posts. Mirror x and z.",
            tg("door", ["doorway", "carved lintel", "door frame", "longhouse doorway", "carved beam", "portal"], "opening", cut={"shape": "rect", "at": [0, 0, 0], "size": [1.72, 1.97]}), [L("Wood", wood, .8)])

def bracket_formline():
    T = .22; C, R0 = (1.41, -.283), 1.40
    arc = lambda a, v: (C[0]+(R0+v)*cos(a), C[1]+(R0+v)*sin(a), a+90-180)
    wood = [grp("brace", [cyl("o", [*C, 0], R0+.105, T-.03, "#9b6438", axis="z"), cyl("i", [*C, 0], R0-.105, 1, "#9b6438", axis="z", mode="sub"), bx("span", .10, .86, .20, .95, -1, 1, "#9b6438", mode="intersect")]),
            bx("post", 0, .24, 0, 1.16, -.125, .125, W, .04), bx("arm", .10, .95, .86, 1.10, -T/2, T/2, W, .05),
            grp("ends", [box("foot", R([.24, 0, 0]), [.075, .075, 1], WL, rotate=[0, 0, 45]), box("foot_side", R([.12, 0, .125]), [1, .06, .06], WL, rotate=[45, 0, 0], mirror="z"), box("nose_low", R([.95, .86, 0]), [.075, .075, 1], WL, rotate=[0, 0, 45]), box("nose_top", R([.95, 1.10, 0]), [.045, .045, 1], WL, rotate=[0, 0, 45])], mode="sub"),
            cyl("peg", R([.60, 1.10, 0]), .035, .07, WL, round=.2), cyl("peg2", R([.12, .98, 0]), .035, .29, WL, axis="z", round=.15)]
    d = Des()
    d.ov("black", .800, .980, .215, .175, 90-90); d.ov("black", .800, .976, .160, .120, cut=True); d.ov("black", .800, .974, .095, .062, late=True)
    d.st("black", [(.665, .895, .007), (.62, .93, .013), (.61, .985, .016), (.63, 1.04, .012), (.68, 1.068, .006)])
    d.st("black", [(.60, .892, .006), (.545, .935, .012), (.53, .985, .014), (.55, 1.035, .011), (.60, 1.066, .006)])
    d.u(.285, .980, .225, .165, 0, t=.15, fill=None); d.st("black", [(.29, .980, .014), (.38, .980, .017), (.445, .980, .006)])
    d.st("black", [(.68, 1.068, .006), (.74, 1.078, .011), (.80, 1.075, .006)])
    b = Des(arc)
    b.ov("black", 142.0, .0, .165, .150, 0); b.ov("black", 142.0, -.003, .115, .100, cut=True); b.ov("black", 142.0, -.005, .062, .050, late=True)
    b.st("black", [(138.6, -.070, .006), (137.4, -.035, .013), (137.0, .0, .016), (137.4, .035, .013), (138.6, .070, .006)])
    b.st("black", [(136.0, -.060, .008), (134.2, -.062, .015), (131.5, -.040, .013), (129.5, -.005, .006)]); b.st("black", [(136.0, .060, .008), (134.2, .064, .015), (130.5, .058, .013), (127.8, .035, .006)]); b.st("black", [(135.3, .004, .013), (133.6, .008, .015), (131.4, .016, .006)])
    z = T/2
    wood += [grp("arm_carving", [net(d, "g", z, GR, [bx("depth", .25, .94, .5, 2, z-.016, z+.1, GR, mode="intersect")], mode="add", raised=False, mirror=None)], mirror="z", mode="sub"),
             grp("brace_carving", [net(b, "g", z-.015, GR, [bx("depth", .245, .9, .1, .858, z-.031, z-.001, GR, mode="intersect")], mode="add", raised=False, mirror=None)], mirror="z", mode="sub")]
    return ("Wall bracket. Mass: a square cedar post flat against the wall, an arm let into its head, a curved brace cut as one ring segment between them. Cut: bevelled foot and nose; swelling carved lines on both sides, unpainted: an ovoid eye at the nose of the arm with U forms and long feather lines behind it, an ovoid joint and split U on the brace, bent along its curve. Pegs through the joints. Mirror across the middle plane.",
            tg("bracket", ["wall bracket", "carved bracket", "beam support", "corbel", "knee brace", "shelf support"], "wall"), [L("Wood", [grp("turned", wood, rotate=[0, -90, 0])], .8)])

def gable_posts_front():
    X, H = 3.0, 2.96; dw, dh = .58, 1.95; k = 1.16; px, pz = 1.86, .50
    BM, LT = "#8a5130", "#a4653c"
    def boards_(*a, **k):                                       # the adze marks as round scoops
        g = boards(*a, **k)
        for x in g["children"]:
            if x.get("mode") == "sub": x.update(brush="sphere", color="#87522f", size=R([x["size"][0]*1.3, x["size"][1]*1.35, .033]))
        return g
    wood = [boards_("left", -X+.10, -dw-.02, .16, H, -.08, .08, 21, w=.38), boards_("right", dw+.02, X-.10, .16, H, -.08, .08, 33, w=.38), boards("over", -dw-.04, dw+.04, dh+.05, H, -.08, .08, 8, w=.4, adze=False),
            bx("sill", dw, X, 0, .24, -.20, .20, CD, 0, mirror="x"), bx("beam", -X, X, H-.06, 3.20, -.20, .20, BM), bx("jamb", dw-.07, dw+.12, 0, dh, -.17, .17, BM, .06, mirror="x"),
            bx("lintel", -dw-.27, dw+.27, dh, dh+.22, -.19, .21, LT, .08), bx("threshold", -dw, dw, 0, .09, -.17, .18, CD, .08), bx("end_post", X-.17, X, .0, H, -.20, .20, "#94603a", 0, mirror="x")]
    names = {"w": "Wood", "k": "Wood_black", "r": "Wood_red", "b": "Wood_blue", "c": "Wood_cream"}; lay = {n: [] for n in names.values()}
    lay["Wood"] = wood
    for i, x in ((0, -px), (1, px)):
        for q, v in pole(i).items():
            if v: lay[names[q]].append(grp(f"pole{i}", v, at=[x, 0, pz], size=k))
    lay["Wood"].append(grp("ties", [bx("tie", px-.12, px+.12, 2.98, 3.14, .0, .40, BM)], mirror="x"))
    return ("House front with two carved poles. Mass: wide cedar boards between sill, head beam and end posts, a square doorway with jambs and lintel; ends flat, wall sockets. Two round logs stand in front, tied to the beam. Each log is carved into two beings that keep its cylinder: bodies sunk into the wood, limbs, wings, brows and lips left standing as bold bands cut flat by a slightly larger log. Left a raven with folded wings, its claws on the brow of a bear; right a sitting man in a ringed hat on a frog. Generic figures of our own.",
            tg("gate", ["house front", "longhouse entrance", "totem gateway", "totem poles", "plank house front", "entrance posts"], "ground", [n for n in names.values() if n != "Wood"], sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}}),
            [L(n, v, .8 if n == "Wood" else .6) for n, v in lay.items()])


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    if args == ["flat"]: return flat()
    nf = ROOT/"_scratch/he37/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tag, layers = globals()[t](); d = ROOT/FN/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, indent=1, default=float))
        print(f"{FN}{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
