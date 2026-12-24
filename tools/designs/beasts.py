"""Four-legged animals from joint positions. The animal faces +z, stands on y 0, x is its width; every point is (x, y, z[, radius]) in metres.

How to build one (see horse_painted in he22.py):
  coat = [*trunk(...), *neck splines, *foreleg(J, t, c), *hindleg(J, t, c)]     blended masses, one list, in one layer
  head = Head(c); head.mass(...); head.eye(...); head.ear(...); head.mouth(...)   built in its own frame, nose at z ~ 1, then head.place(at, rotate, length)
  F = Hide(coat+...)        the surface, on the CPU
  lock / groove / mark / hand / ring lie on that surface: they take F, a ray function (side, front, over, wrap) and its 2D points
  shag: a whole pelt of long hanging locks at once; plait: a braid; a raised leg: `lean` on the leg, `pitch` in its hoof.
  finish(...) centres the animal and returns the layers.
Joints: front leg top (of the shoulder blade), sho(ulder point), elb, wri; hind leg hip, sti(fle), hock, but(tock); then fet(lock) and foot for hooves, foot for paws.
The wrist and the hock are the joints half way up: the hock points BACK, elbow and stifle sit against the belly line."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lathe, lin, rad, L
from he01 import R, spl, rot, euler, curve, frame

A = lambda v: np.asarray(v, float)
def mix(a, b, t): return A(a)*(1-t)+A(b)*t
def unit(v): v = A(v); return v/np.linalg.norm(v)
def shade(c, f): return "#"+"".join(f"{max(0, min(255, round(int(c[i:i+2], 16)*f))):02x}" for i in (1, 3, 5))
def tone(a, b, t): return "#"+"".join(f"{round(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t):02x}" for i in (1, 3, 5))


# ---------------------------------------------------------------- the surface on the CPU, many points at once
class Hide:
    """Distance to balls, splines, boxes, cylinders and groups (mirror, scalar size), as Geode combines them. hits(rays) -> points, normals."""
    def __init__(s, shapes): s.sh = list(shapes); s.c = {}
    def __call__(s, P): return s.many(s.sh, np.atleast_2d(A(P)))
    def many(s, sh, P):
        d = None
        for x in sh:
            m = x.get("mode", "add")
            if m in ("seam", "paint"): continue
            e = s.one(x, P); k = x.get("blend", 0) or 1e-9
            if d is None: d = e
            elif m == "add": h = np.clip(.5+.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h-k*h*(1-h)
            else: e = -e if m == "sub" else e; h = np.clip(.5-.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h+k*h*(1-h)
        return d
    def one(s, x, P):
        if x.get("mirror"): P = P.copy(); P[:, 0] = abs(P[:, 0])
        if "points" in x:
            c = s.c.get(id(x))
            if c is None: c = s.c[id(x)] = curve(x["points"], 10)
            return (np.linalg.norm(P[:, None]-c[None, :, :3], axis=2)-np.maximum(c[:, 3], .01)).min(1)
        q = P-A(x["at"])
        if "rotate" in x: q = q @ rot(x["rotate"])
        if "children" in x: f = x.get("size", 1); return s.many(x["children"], q/f)*f
        if x["brush"] == "lathe": pr = A(x["profile"]); return np.maximum((np.hypot(q[:, 0], q[:, 2])-np.interp(q[:, 1], pr[:, 1], pr[:, 0]))*.9, np.maximum(pr[0, 1]-q[:, 1], q[:, 1]-pr[-1, 1]))
        h = A(x["size"])/2
        if x["brush"] == "sphere": return (np.linalg.norm(q/h, axis=1)-1)*h.min()
        if x["brush"] == "cylinder":
            q = q[:, [1, 0, 2]] if x.get("axis") == "x" else q[:, [0, 2, 1]] if x.get("axis") == "z" else q
            return np.maximum(np.hypot(q[:, 0], q[:, 2])-h[0], abs(q[:, 1])-h[1])
        r = x.get("round", 0)*h.min(); w = abs(q)-h+r
        return np.linalg.norm(np.maximum(w, 0), axis=1)+np.minimum(w.max(1), 0)-r
    def normal(s, P, e=.003):
        g = np.stack([s(P+v)-s(P-v) for v in np.eye(3)*e], 1); return g/np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
    def hits(s, rays):
        """A ray (o, d) marches in from outside, (o, d, 1) from inside out. A ray that misses lands on the nearest skin."""
        o = A([r[0] for r in rays]); d = A([r[1] for r in rays]); inn = np.array([-1. if len(r) > 2 and r[2] else 1. for r in rays]); t = np.zeros(len(o)); best = np.full(len(o), 9.); at = o.copy(); go = np.ones(len(o), bool)
        for _ in range(160):
            P = o+d*t[:, None]; e = s(P)*inn; new = go & (e < best); best[new] = e[new]; at[new] = P[new]; go &= (e > .0005) & (t < 6)
            if not go.any(): break
            t += np.where(go, np.maximum(e*.85, .0005), 0)
        for _ in range(8):
            e = s(at)
            if abs(e).max() < .0005: break
            at = at-s.normal(at)*(e*.85)[:, None]
        return at, s.normal(at)


# ---------------------------------------------------------------- ray functions: 2D -> ray
def side(sg=1): return lambda z, y: (A([4*sg, y, z]), A([-sg, 0, 0]))
def front(x, y): return A([x, y, 4.]), A([0, 0, -1.])
def back(x, y): return A([x, y, -4.]), A([0, 0, 1.])
def over(x, z): return A([x, 5., z]), A([0, -1., 0])
def look(centre, az=0, el=0):
    """From azimuth az (0 front, 90 the +x side) and elevation el towards `centre`: (right, up) -> ray."""
    a, e = math.radians(az), math.radians(el); d = A([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)]); u = A([math.cos(a), 0, -math.sin(a)]); v = np.cross(d, u); c = A(centre)
    return lambda x, y: (c+u*x+v*y+d*2.5, -d)
def wrap(axis, up=(0, 1, 0)):
    """Rays from inside out round a path of (x, y, z): (t 0..1 along it, angle in degrees: 0 up, 90 the +x side, 180 below)."""
    c = curve([[*p[:3]] for p in axis], 14); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s /= s[-1]
    def f(t, ang):
        g = lambda t: A([np.interp(t, s, c[:, i]) for i in range(3)]); t = min(1, max(0, t)); p = g(t); k = unit(g(min(1, t+.03))-g(max(0, t-.03))); u = unit(A(up)-k*(A(up)@k)); r = np.cross(u, k); r = -r if r[0] < 0 else r; a = math.radians(ang)
        return p, u*math.cos(a)+r*math.sin(a), 1
    return f


# ---------------------------------------------------------------- things that lie on the surface
def each(q, m): return list(q) if isinstance(q, (list, tuple, np.ndarray)) else [q]*m
def lay(n, F, v, pts, r, off, c, blend=0, **k):
    """Tube through surface points, its centre `off` above the skin; r and off may be lists."""
    P, N = F.hits([v(*p) for p in pts]); m = len(pts)
    return spl(n, [(*(p+q*o), ri) for p, q, o, ri in zip(P, N, each(off, m), each(r, m))], c, blend, **k)
def groove(n, F, v, pts, w, c, deep=None, **k):
    """Cut of half width w and depth `deep` that runs out at both ends."""
    m = len(pts); w = each(w, m); d = [deep or x*.9 for x in w]
    return lay(n, F, v, pts, w, [(x*.75 if i in (0, m-1) else x-e) for i, (x, e) in enumerate(zip(w, d))], c, k.pop("blend", .002), mode="sub", **k)
def lock(n, F, v, pts, r, c, lift=.35, tip=.0, blend=.004, **k):
    """Tuft of fur or hair: a strand that grows out of the skin and lies on it. tip: how far its end stands off, so that the next row slips under it.
    r a number: a leaf profile that ends in a point, half sunk in the skin (give 3 or 4 points, root to tip). r a list: one radius per point, a rounder strand for manes and tails."""
    if isinstance(r, (list, tuple)): return lay(n, F, v, pts, r, [-.55*r[0]]+[x*lift for x in r[1:-1]]+[r[-1]*lift+tip], c, blend, **k)
    q, o = leaf(pts, r, lift, tip); return lay(n, F, v, q, [r*x for x in LEAF], o, c, blend, **k)
LEAF = (.72, 1, .90, .56, .13)
def leaf(pts, r, lift, tip):
    P = A(pts); t = np.linspace(0, 1, len(P)); q = [tuple(np.interp(x, t, P[:, i]) for i in (0, 1)) for x in (0, .28, .55, .80, 1)]
    return q, [-.75*r, (lift-.5)*r, (lift-.42)*r, (lift-.25)*r+tip*.5, tip]
def part(n, F, v, pts, r, c, lift=.35, tip=0, w=.011, **k):
    """The line down the middle of a lock made with the same numbers."""
    q, o = leaf(pts, r, lift, tip); return lay(n, F, v, q[1:4], w, [o[1]+r+w*.1, o[2]+.90*r-w*.1, o[3]+.56*r+w*.2], c, .002, mode="sub", **k)
def mark(n, F, v, pts, w, c, rise=.004, **k):
    """Coat stripe or paint: a flat lens on the skin, half width w (a number or one per point, 0 = pointed end), `rise` thick."""
    m = len(pts); w = each(w, m); W = max(w); q = (W*W+rise*rise)/(2*rise)
    return lay(n, F, v, pts, q, [-math.sqrt(max(0, q*q-x*x))-(.0015 if x == 0 else 0) for x in w], c, k.pop("blend", 0), **k)
def spot(n, F, v, p, size, c, rise=.004, turn=0, up=(0, 1, 0), **k):
    """Flat oval patch of (width, height) lying on the skin."""
    P, N = F.hits([v(*p)]); t = max(size)*.35; f = 1/math.sqrt(1-(1-2*rise/t)**2)      # a deeper ellipsoid, sunk until only its cap shows
    M = rot(frame(N[0], up)) @ rot([0, 0, turn]); return ball(n, R(P[0]-N[0]*(t/2-rise)), R([size[0]*f, size[1]*f, t]), c, rotate=euler(M), **k)
def hand(n, F, v, p, s, c, turn=0, rise=.004, thumb=1):
    """Painted hand print of height s, fingers up (turned by `turn`)."""
    a = math.radians(turn); T = lambda x, y: (p[0]+s*(x*math.cos(a)-y*math.sin(a)), p[1]+s*(x*math.sin(a)+y*math.cos(a))); W = s*.068
    out = [mark(n+"_palm", F, v, [T(-.13, -.14), T(.13, -.14)], [s*.19]*2, c, rise)]
    for i, (x0, x1, y1) in enumerate(((-.21, -.31, .30), (-.075, -.10, .43), (.065, .09, .44), (.20, .28, .34))): out.append(mark(f"{n}_finger{i}", F, v, [T(x0, .0), T((x0+x1)/2, y1/2), T(x1, y1)], W, c, rise))
    return out+[mark(n+"_thumb", F, v, [T(.18*thumb, -.20), T(.36*thumb, -.10), T(.47*thumb, .05)], W*1.1, c, rise)]
def ring(n, F, v, p, r, w, c, rise=.004, m=10, sq=1, **k):
    """Painted ring of radius r and half width w."""
    return mark(n, F, v, [(p[0]+r*math.cos(2*math.pi*i/m), p[1]+r*sq*math.sin(2*math.pi*i/m)) for i in range(m+2)], w, c, rise, **k)


def rows(n, F, v, table, r, tones, lift=.35, tip=.012, bend=6, **k):
    """Shaggy fur: rows of slender locks. table: (t, [angles], length in t, slant in degrees) per row, from the row that lies on top; v from wrap()."""
    out = []
    for j, (t, As, l, sl) in enumerate(table):
        for i, a in enumerate(As):
            q = l*(1, .84, 1.12)[(i+j) % 3]; b = bend*(1 if i % 2 else -1); col = tones(a, i+j) if callable(tones) else tones[(i+j) % len(tones)]
            out.append(lock(f"{n}{j}_{i}", F, v, [(t, a), (t+q*.34, a+sl*.3-b*.5), (t+q*.7, a+sl*.7), (t+q, a+sl+b)], r, col, lift, tip, .003, **k))
    return out
def shag(n, F, v, roots, flow, r, tones, lift=.4, tip=.016, wave=(0, 0), seed=1, vary=(.78, 1.22), blend=.003, **k):
    """Long slender hanging locks, a pelt of them: roots (a, b) in the ray function v; flow(a, b) -> the (da, db) from root to tip of a lock of normal length.
    Lengths vary at random, wave is how far a lock swings sideways in (a, b). tones: a list, or f(a, b, i) -> colour. Rays go out in one batch, so 100 locks are cheap."""
    g = np.random.default_rng(seed); rays, off, col = [], [], []
    for i, (a, b) in enumerate(roots):
        d = A(flow(a, b))*g.uniform(*vary); w = A(wave)*g.uniform(.4, 1)*(1 if g.random() < .5 else -1); p = A([a, b])
        q, o = leaf([p, p+d*.33+w, p+d*.68-w*.3, p+d+w*g.uniform(-1.2, .6)], r, lift, tip*g.uniform(.6, 1.5))
        rays += [v(*x) for x in q]; off.append(o); col.append(tones(a, b, i) if callable(tones) else tones[int(g.integers(len(tones)))])
    P, N = F.hits(rays); out = []
    for i, o in enumerate(off): out.append(spl(f"{n}{i}", [(*(P[5*i+j]+N[5*i+j]*o[j]), r*LEAF[j]) for j in range(5)], col[i], blend, **k))
    return out
def staggered(rows_, a0, a1):
    """Roots for shag: (b, count[, a0, a1]) per row, every other row moved half a step."""
    out = []
    for j, (b, m, *e) in enumerate(rows_):
        s, f = e or (a0, a1); h = (f-s)/m; out += [(s+h*(i+(.25 if j % 2 else .75)), b) for i in range(m)]
    return out
def plait(n, pts, r, m, c, c2=None, blend=.002):
    """Plait along world points: m plump strands that cross left and right in turn; r one half width or one per point."""
    q = curve([(*p[:3], w) for p, w in zip(pts, each(r, len(pts)))], 12); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; out = []
    f = lambda t: A([np.interp(t*s[-1], s, q[:, i]) for i in range(4)])
    for i in range(m):
        p, a, b = f((i+.5)/m), f(max(0, (i-.1)/m)), f(min(1, (i+1.1)/m)); k = unit(b[:3]-a[:3]); u = A([0, 0, 1.])-k*k[2]; u = unit(u); g = 1 if i % 2 else -1
        d = unit(k-u*g*.55); w = p[3]; l = s[-1]/m; C_ = p[:3]+u*g*w*.32; out.append(muscle(f"{n}{i}", C_-d*l*.85, C_+d*l*.85, 1.5*w, 1.25*w, (c, c2 or c)[i % 2], blend, out=np.cross(k, u), long=1.15))
    return out
def hairs(n, F, v, pts, l, sl, w, c, **k):
    """Partings in short fur: grooves of length l from each (a, b) of pts, slanting by sl."""
    return [groove(f"{n}{i}", F, v, [(a, b), (a+l*.5, b+sl*.4), (a+l, b+sl)], [w*.7, w, w*.5], c, w*.75, **k) for i, (a, b) in enumerate(pts)]


# ---------------------------------------------------------------- body masses
def muscle(n, a, b, w, d, c, blend=.04, out=(1, 0, 0), long=1.25, **k):
    """Ellipsoid from joint a to joint b: w thick along `out` (the animal's side), d deep, `long` times the distance long."""
    a, b = A(a)[:3], A(b)[:3]; y = unit(b-a); z = A(out); z = unit(z-y*(z@y)); M = np.column_stack([np.cross(y, z), y, z])
    return ball(n, R((a+b)/2), R([d, np.linalg.norm(b-a)*long, w]), c, blend=blend, rotate=euler(M), **k)
def trunk(barrel, topline=None, c="#888888", belly=None, cb=None, blend=.06):
    """barrel: (y, z, radius) from chest to buttock; topline: withers, back, croup; belly: sternum to flank, in colour cb."""
    out = [spl("barrel", [(0, *p) for p in barrel], c)]
    if topline: out.append(spl("topline", [(0, *p) for p in topline], c, blend))
    if belly: out.append(spl("belly", [(0, *p) for p in belly], cb or c, blend))
    return out
def foreleg(n, J, t, c, c2=None, hoof=None, paw=None, blend=.035, lean=0):
    """J: top, sho, elb, wri and for hooves fet, foot. t: radius of the forearm at the elbow. c2: colour below the wrist.
    lean: x rotation of the part of the body it hangs on (-50 for a rearing horse), so that muscles bulge the right way. Returns (coat, horn)."""
    J = {k: A(v) for k, v in J.items()}; c2 = c2 or c; cm = c2; top, sho, elb, wri = (J[k] for k in ("top", "sho", "elb", "wri")); bk = rot([lean, 0, 0]) @ A([0, 0, -1.])
    s = [muscle(n+"_blade", top, sho, 2.0*t, 3.1*t, c, blend, long=1.15), muscle(n+"_triceps", mix(top, sho, .42)+bk*1.3*t, elb+A([0, .2*t, 0]), 1.9*t, 2.7*t, c, blend, long=1.35),
         ball(n+"_point", R(sho-A([0, .3*t, .5*t])), R([2.0*t, 2.8*t, 2.4*t]), c, blend=blend),
         spl(n+"_forearm", [(*mix(elb, sho, .25), 1.05*t), (*(mix(elb, wri, .22)+A([0, 0, .10*t])), .98*t), (*mix(elb, wri, .62), .62*t), (*mix(elb, wri, .95), .52*t)], c, blend*.8)]
    return below(s, n, wri, J, t, c2, cm, hoof, paw, .56)
def hindleg(n, J, t, c, c2=None, hoof=None, paw=None, blend=.04, lean=0):
    """J: hip, but, sti, hock and for hooves fet, foot. t: radius of the leg just below the stifle. Returns (coat, horn)."""
    J = {k: A(v) for k, v in J.items()}; c2 = c2 or c; cm = c2; hip, but, sti, hock = (J[k] for k in ("hip", "but", "sti", "hock")); bk = rot([lean, 0, 0]) @ A([0, 0, -1.]); ax = unit(sti-hock); heel = hock+bk*.42*t+A([0, .30*t, 0])
    s = [muscle(n+"_thigh", hip, sti, 2.4*t, 3.7*t, c, blend, long=1.22), muscle(n+"_ham", but, mix(sti, hock, .28)+bk*.2*t, 1.9*t, 2.7*t, c, blend, long=1.20),
         spl(n+"_gaskin", [(*sti, 1.05*t), (*(mix(sti, hock, .30)+bk*.12*t), .92*t), (*mix(sti, hock, .68), .55*t), (*hock, .48*t)], c, blend*.8),
         spl(n+"_tendon", [(*(mix(sti, hock, .45)+bk*.65*t), .30*t), (*(mix(sti, hock, .75)+bk*.52*t+A([0, .1*t, 0])), .20*t), (*heel, .27*t)], c, blend*.35)]
    return below(s, n, hock, J, t, c2, cm, hoof, paw, .54)
def below(s, n, j, J, t, c, cm, hoof, paw, k):
    """The part below wrist or hock. hoof: dict(r, h, cloven, horn, turn, pitch: x rotation of a lifted hoof, whose `foot` is then the middle of its sole in the air) or paw: dict(w, l, h, toes, claw, turn, horn)."""
    if hoof:
        fet, foot = J["fet"], J["foot"]; h = hoof["h"]; M = rot([hoof.get("pitch", 0), 0, 0]); cor = foot+M @ A([0, h, -hoof["r"]*.42]); m = lambda q: mix(j, fet, q)
        s += [ball(n+"_joint", R(j+A([0, 0, .05*t])), R([k*2.1*t, k*2.7*t, k*2.2*t]), cm, blend=.25*t), spl(n+"_cannon", [(*j, k*.80*t), (*m(.35), k*.66*t), (*m(.75), k*.64*t), (*fet, k*.86*t)], c, .25*t),
              spl(n+"_sinew", [(*(m(.08)-M @ A([0, 0, .50*t])), .20*t), (*(m(.5)-M @ A([0, 0, .42*t])), .20*t), (*(fet-M @ A([0, 0, .22*t])), k*.80*t)], c, .12*t), spl(n+"_pastern", [(*fet, k*.84*t), (*mix(fet, cor, .55), k*.72*t), (*cor, hoof["r"]*.72)], c, .2*t)]
        if hoof.get("cloven"): s.append(grp(n+"_dewclaws", [ball("dew", [.30*t, 0, 0], [.34*t, .55*t, .40*t], hoof["horn"], mirror="x", rotate=[25, 0, 0])], at=R(fet-A([0, .35*t, .72*t])), blend=.003))
        return s, [hoof_(n+"_hoof", foot, hoof["r"], h, hoof["horn"], hoof.get("cloven"), hoof.get("turn", 0)*np.sign(foot[0]), hoof.get("pitch", 0))]
    p = dict(w=2.6*t, l=3.2*t, h=1.3*t, toes=4, claw=.5*t, turn=0, horn="#2b2624"); p.update(paw); foot = J["foot"]; ankle = foot+A([0, p["h"]*.62, -p["l"]*.18])
    s += [ball(n+"_joint", R(j), R([k*2.1*t, k*2.4*t, k*2.2*t]), cm, blend=.35*t), spl(n+"_shank", [(*j, k*.95*t), (*mix(j, ankle, .5), k*.90*t), (*ankle, k*.98*t)], c, .35*t)]
    a, b = paw_(n, foot, p, c); return s+a, b
def hoof_(n, foot, r, h, c, cloven=False, turn=0, pitch=0):
    """Truncated cone whose front wall slopes, flat on the ground, with a rim below the hair; cloven: split in two toes."""
    k = [lathe("wall", [0, h*.45, 0], [[r*1.06, -h*.75], [r*.98, -h*.2], [r*.80, h*.52], [r*.72, h*.62]], c, rotate=[-20, 0, 0]), box("ground", [0, -.5, 0], [2, 1, 2], c, mode="sub")]
    if cloven: k += [box("cleft", [0, h*.4, r*.25], [r*.20, h*3, r*2.6], shade(c, .5), mode="sub"), box("toe", [0, h*.3, r*1.30], [r*.75, h*3, r*.75], c, mode="sub", rotate=[0, 45, 0], blend=.004)]
    return grp(n, k, at=R([foot[0], foot[1] if pitch else 0, foot[2]]), rotate=[pitch, turn, 0])
def paw_(n, foot, p, c):
    """Broad pad with arched toes that touch the ground, and claws in the horn layer."""
    w, l, h, m = p["w"], p["l"], p["h"], p["toes"]; q = w/m*.58; coat = [ball("pad", [0, h*.44, -l*.04], [w*.98, h*1.02, l*.80], c)]; horn = []; ct = p.get("toe", c)
    for i in range(m):
        u = (i-(m-1)/2)/((m-1)/2); x = u*w*.39; z = l*(.36-.11*u*u); X = x*1.06
        coat.append(spl(f"toe{i}", [(x*.92, h*.50, z*.45, q*.95), (x, h*.52, z*.80, q*1.05), (X, max(q*.92, h*.30), z, q*.95)], ct, q*.22))
        if p["claw"]: horn.append(muscle(f"claw{i}", (X, q*1.05, z+q*.55), (X*1.05, q*.30, z+q*.8+p["claw"]), q*.55, q*.75, p["horn"], 0, long=1.25))
    k = dict(at=R([foot[0], foot[1], foot[2]]), rotate=R([p.get("pitch", 0), p["turn"]*(np.sign(foot[0]) or 1), 0]))
    return [grp(n+"_paw", coat, blend=q*.8, **k)], [grp(n+"_claws", horn, **k)] if horn else []


# ---------------------------------------------------------------- head: its own frame, back of the skull at z 0, nose at z ~ 1, y up
class Head:
    """All sizes in head lengths. Lists: coat (skin and what is cut from it), eyes, horn, bone (teeth). `mass` first, then the features in any order."""
    def __init__(s, c): s.c, s.coat, s.eyes, s.horn, s.bone = c, [], [], [], []; s.F = Hide([])
    def mass(s, *shapes): s.coat += shapes; s.F = Hide(s.coat)
    def line(s, n, pts, w, c, view=None, deep=None, mirror="x"): s.coat.append(groove(n, s.F, view or side(), pts, w, c, deep, **({"mirror": mirror} if mirror else {})))
    def ridge(s, n, pts, r, c, view=None, lift=.1, blend=.02, mirror="x"): s.coat.append(lay(n, s.F, view or side(), pts, r, [x*lift for x in each(r, len(pts))], c, blend, **({"mirror": mirror} if mirror else {})))
    def eye(s, at, az, a, b, tilt=0, iris="#6b3f1c", lid=None, el=0, pupil=(.5, .5), white=None, look_=(0, 0), bulge=.42, brow=0, rim="#1c1613", sink=.05, iris_r=.92):
        """Lidded eye where the ray from azimuth az meets `at`: a, b half length and half height of the opening. brow: thickness of a ridge above it. iris_r in b."""
        lid = lid or s.c; v = look(at, az, el); P, N = s.F.hits([v(0, 0)]); P, N = P[0], N[0]; f = frame(N, (0, 1, 0)); D = a*1.05
        T = rot(f) @ rot([0, 0, tilt]); g = lambda n, k: grp(n, k, at=R(P-N*(D-a*bulge+a*sink)), rotate=euler(T), mirror="x")
        s.coat.append(ball("socket", R(P+N*b*.35), R([a*2.25, b*2.6, a*1.1]), lid, mode="sub", blend=b*.6, rotate=euler(T), mirror="x"))
        dot = lambda n, r, d, c, q=(1, 1): grp(n, [ball("ball", [0, 0, 0], [2*(D+d)]*3, c), S_oval("disc", [look_[0]*a, look_[1]*b, D], 2*r*q[0], 2*r*q[1], D, c)])
        e = [ball("eyeball", [0, 0, 0], [2*D]*3, white or iris)]
        if white: e.append(dot("iris", b*iris_r, D*.02, iris))
        e.append(dot("pupil", b*iris_r, D*.04, "#0d0a09", pupil)); s.eyes.append(g("eye", e))
        t = max(b*(.17 if white else .27), .0145); z = lambda x: math.sqrt(max(0, (D*1.03)**2-x*x)); X = [-1.22, -.72, 0, .72, 1.22]
        up = [(x*a, y*b+t*.55, z(math.hypot(x*a, y*b))+t*(.4 if white else .1), t*q) for x, y, q in zip(X, (-.25, .72, 1.18, .80, -.05), (.62, 1, 1.2, 1, .62))]; lo = [(x*a, y*b-t*.55, z(math.hypot(x*a, y*b))-t*.1, t*q) for x, y, q in zip(X, (-.25, -.86, -1.12, -.80, -.05), (.62, .8, .85, .8, .62))]
        s.coat.append(g("lids", [spl("upper", up, rim or lid), spl("lower", lo, rim or lid)]))
        if brow: s.coat[-1]["children"].append(spl("fold", [(x, y+t*1.25, zz-t*.05, r*brow) for x, y, zz, r in up], lid, t*.5))
    def nostril(s, at, az, size, tilt=0, c="#1c1412", el=0, rim=0):
        """Hole of (width, height), with a raised rim if rim > 0."""
        P, N = s.F.hits([look(at, az, el)(0, 0)]); T = euler(rot(frame(N[0], (0, 1, 0))) @ rot([0, 0, tilt]))
        if rim: s.coat.append(ball("nostril_rim", R(P[0]-N[0]*size[1]*.2), R([size[0]*1.9, size[1]*1.9, size[1]*1.2]), rim if isinstance(rim, str) else s.c, blend=size[1]*.5, rotate=T, mirror="x"))
        s.coat.append(ball("nostril", R(P[0]+N[0]*size[1]*.1), R([*size, size[1]*1.7]), c, mode="sub", blend=size[1]*.15, rotate=T, mirror="x"))
    def ear(s, at, rotate, l, w, c=None, inner="#5a4438", kind="leaf", mirror="x", tuft=None, blend=.03):
        """leaf: long pointed cup (horse, deer, wolf); round: a low disc (bear, cat). Opens to local +z, grows along +y."""
        c = c or s.c
        if kind == "leaf": k = [spl("shell", [(0, -.05*l, 0, w*.34), (0, .22*l, 0, w*.48), (0, .60*l, -.02*l, w*.40), (0, l, 0, w*.07)], c), spl("cup", [(0, .10*l, w*.42, w*.20), (0, .35*l, w*.40, w*.37), (0, .66*l, w*.34, w*.27), (0, .92*l, w*.20, w*.05)], inner, w*.05, mode="sub")]
        else: k = [ball("shell", [0, l*.38, 0], [w, l*1.25, w*.50], c), ball("cup", [0, l*.42, w*.26], [w*.66, l*.86, w*.46], inner, mode="sub", blend=w*.04)]
        if tuft: k.append(muscle("tuft", (0, 0, w*.12), (0, l*.55, w*.10), w*.18, w*.34, tuft, 0))
        s.coat.append(grp("ear", k, at=R(at), rotate=list(rotate), blend=blend, **({"mirror": mirror} if mirror else {})))
    def world(s, p, at, rotate, length): return A(at)+rot(rotate) @ (A(p)*length)
    def place(s, at, rotate, length, blend=.05):
        """-> dict coat/eyes/horn/bone of groups in the animal's frame. The coat group blends into the neck before it."""
        k = dict(at=R(at), rotate=list(rotate), size=length); return {n: [grp("Head", q, **k, **({"blend": blend} if n == "coat" else {}))] if q else [] for n, q in (("coat", s.coat), ("eyes", s.eyes), ("horn", s.horn), ("bone", s.bone))}
def S_oval(n, at, w, h, d, c): return {"name": n, "brush": "cylinder", "at": R(at), "size": R([w, d, h]), "color": c, "round": 0, "blend": 0, "rotate": [90, 0, 0], "mode": "intersect"}
def fangs(pts, l, r, c="#e9dfc6", down=True):
    """Curved teeth at (x, y, z) in the head's frame, mirrored in x."""
    g = -1 if down else 1; return [spl(f"fang{i}", [(x, y-g*l*f*.3, z, r*f), (x, y+g*l*f*.45, z+.1*l, r*f*.8), (x, y+g*l*f, z-.02*l, r*f*.45)], c, mirror="x") for i, (x, y, z, f) in enumerate(pts)]


# ---------------------------------------------------------------- all together
def boulder(n, at, size, c, cuts=13, seed=1, top=None, soft=.02, c2=None):
    """Rough stone: a block cut by tilted planes all round, flat on the ground. top: height of a level place to stand on."""
    g = np.random.default_rng(seed); h = A(size)/2; k = [box("mass", [0, h[1], 0], size, c)]
    for i in range(cuts):
        a = 2*math.pi*(i*.618+g.uniform(-.04, .04)); e = (.22, .60, 1.0, .36)[i % 4]+g.uniform(-.10, .10); v = A([math.cos(a)*math.cos(e), math.sin(e), math.sin(a)*math.cos(e)]); q = 1/np.linalg.norm(v/(h*1.0)); q = q*(g.uniform(.86, .99))
        k.append(box(f"facet{i}", R(A([0, h[1], 0])+v*(q+2)), [4, 4, 4], c if i % 3 or not c2 else c2, mode="sub", blend=soft, rotate=frame(v, (0, 1, 0) if abs(v[1]) < .9 else (0, 0, 1))))
    if top: k.append(box("stand", R([0, top+1/math.cos(.05), 0]), [4, 2, 4], c2 or c, mode="sub", blend=soft, rotate=[2, 0, -2]))
    return grp(n, [*k, box("ground", [0, -1, 0], [9, 2, 9], c, mode="sub")], at=R(at))
def bounds(shapes, M=np.eye(3), o=np.zeros(3), f=1.):
    lo, hi = np.full(3, 9.), np.full(3, -9.)
    for x in shapes:
        if x.get("mode", "add") != "add": continue
        if "points" in x: c = curve(x["points"], 6); q = (c[:, :3]*f) @ M.T+o; r = c[:, 3:]*f; a, b = (q-r).min(0), (q+r).max(0)
        else:
            at = M @ (A(x.get("at", (0, 0, 0)))*f)+o; T = M @ rot(x["rotate"]) if "rotate" in x else M
            if "children" in x: a, b = bounds(x["children"], T, at, f*x.get("size", 1))
            elif x["brush"] == "lathe" or "from" in x: continue
            else: e = np.linalg.norm(T*(A(x["size"])/2*f), axis=1); a, b = at-e, at+e
        if x.get("mirror") == "x": a, b = np.minimum(a, b*[-1, 1, 1]), np.maximum(b, a*[-1, 1, 1])
        lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi
def finish(layers, y=0):
    """Centres the animal in x and z (all layers by the same step)."""
    lo, hi = zip(*[bounds(l["shapes"]) for l in layers]); m = (np.min(lo, 0)+np.max(hi, 0))/2; at = R([-m[0], y, -m[2]])
    return [{**l, "shapes": [grp(l["name"], l["shapes"], at=at)]} for l in layers]
