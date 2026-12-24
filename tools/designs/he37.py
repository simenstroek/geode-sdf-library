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
    d.st("black", [(.02, .115, .022), (.10, .125, .016), (.24, .120, .012)]); d.st("black", [(.02, -.115, .022), (.10, -.125, .016), (.24, -.115, .012)])
    d.st("red", [(.055, .03, .050), (.115, .0, .032), (.16, -.01, .006)])
    return d


def d_lintel():
    """Right half of an unpainted beam face 2.4 x .42: everything is in 'black' = wood left standing."""
    d = Des()
    d.joint(.43, 0, .50, .285, 4, line=.17, inner="black")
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


FUN = {}
def main(args):
    if args == ["flat"]: return flat()
if __name__ == "__main__": main(sys.argv[1:])
