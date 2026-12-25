"""REDO34: donut, croissant, hot_dog, burrito, cheesecake, popsicle; kiwi, mango, fig, nachos, ravioli, salami.
Usage: python tools/designs/redo34.py [name ...]   (writes the candidate; no name: all)
Everything is drawn in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L
from he01 import R, euler, rot, curve
from people import unit, V, rod
from redo15 import el, sub, tube, inlay, inflate, lathe_y, pinterp, leaf
from redo24 import lowest, basis, strip, put, turn, count

NAMES = ("donut", "croissant", "hot_dog", "burrito", "cheesecake", "popsicle", "kiwi", "mango", "fig", "nachos", "ravioli", "salami")
DIRS = {n: "food/props/food/"+n for n in NAMES}
CAND = {n: "c02" for n in NAMES}; CAND["mango"] = "c03"
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
def lay(n, shapes, rough, y=0.0, metal=0, yaw=0):
    return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01, rotate=[0, yaw, 0])], rough, metal)
def cubed(n, at, size, c, **k): return box(n, R(at), R(size), c, **k)

# ================================================================ donut
@piece
def donut():
    DOUGH, BAND, ICE, ICE2 = "#e59a3a", "#f8da98", "#f28da2", "#f49bae"
    MR, mr, yc = 3.85, 1.85, 1.8
    def var(th): return 1+.045*math.sin(2*th+1)+.03*math.sin(3*th+.4)
    def mrad(th): return MR+.1*math.sin(3*th+2)
    def on(th, ph, lift=0.0):
        rr = mr*var(th)+lift; rho = mrad(th)+rr*math.cos(ph)
        return V(rho*math.sin(th), yc+rr*math.sin(ph), rho*math.cos(th))
    def ring(n, c, radius, y=lambda t: yc, rho=mrad, m=14, **k):
        pts = []
        for i in range(-1, m+2):
            t = 2*math.pi*i/m
            pts.append((rho(t)*math.sin(t), y(t), rho(t)*math.cos(t), radius(t)))
        return tube(n, pts, c, **k)
    flat = lambda c: cubed("flat", (0, -5, 0), (20, 10.1, 20), c, mode="sub")
    body = [ring("dough", DOUGH, lambda t: mr*var(t)), flat(DOUGH)]
    wob = lambda t: yc-.3+.14*math.sin(5*t)+.1*math.sin(3*t+1)
    band = [ring("outer_band", BAND, lambda t: .55, y=wob, rho=lambda t: mrad(t)+mr*var(t), m=20),
            ring("inner_band", BAND, lambda t: .5, y=wob, rho=lambda t: mrad(t)-mr*var(t), m=20)]
    bread = body+[inlay("waist", body, band, BAND, .025, .1)]
    # icing: a shell over the dough, cut off along a wavy line with drips
    rng = random.Random(4)
    N = 36
    lows = [.55+.22*math.sin(i*2*math.pi/N*5)+.14*math.sin(i*2*math.pi/N*8+2) for i in range(N)]
    for i, d in ((3, -.65), (4, -.3), (10, -.4), (16, -.75), (22, -.3), (27, -.55), (28, -.25), (33, -.45)): lows[i] += d
    def h(t):
        f = (t/(2*math.pi)*N) % N; i = int(f); return lows[i]+(lows[(i+1) % N]-lows[i])*(f-i)
    ph_out = lambda t: math.asin(max(-.8, min(.8, h(t)/(mr*var(t)+.3))))
    def edge_out(t, lift): return on(t, ph_out(t), lift)
    def edge_in(t, lift): return on(t, math.pi-math.asin((1.02+.2*math.sin(5*t+1)+.12*math.sin(3*t))/(mr+.3)), lift)
    def wavy(n, f, r, lift, c, m=N, **k):
        pts = [(*f(2*math.pi*i/m, lift), r) for i in range(-1, m+2)]
        return tube(n, pts, c, **k)
    shell = ring("shell", ICE, lambda t: mr*var(t)+.3)
    def curtain(f, r, dy):
        return wavy("curtain", lambda t, l: f(t, .15)+V(0, dy, 0), r, 0, ICE)
    region = grp("region", [cyl("top", [0, yc+4.0+1.05, 0], 8, 8, ICE),
                            cyl("mid", [0, yc+4+.55, 0], MR+.3, 8, ICE),
                            curtain(edge_out, 1.0, 1.0), curtain(edge_in, .6, .6),
                            curtain(edge_out, .65, 1.75), curtain(edge_in, .55, 1.0)], mode="intersect")
    icing = [grp("sheet", [shell, region]),
             wavy("lip_out", edge_out, .27, .2, ICE2, blend=.2),
             wavy("lip_in", edge_in, .24, .2, ICE2, blend=.2)]
    cols = ("#fdf6ee", "#ffd23a", "#4aa8e0", "#7cc243", "#8a55c0", "#e0356a")
    placed = []
    k = 0
    while len(placed) < 85 and k < 4000:
        k += 1
        t = rng.uniform(0, 2*math.pi); ph = math.radians(rng.uniform(32, 148))
        p = on(t, ph, .33)
        if any(np.linalg.norm(p-q) < .58 for q in placed): continue
        placed.append(p)
        e1 = V(math.cos(t), 0, -math.sin(t)); e2 = V(-math.sin(ph)*math.sin(t), math.cos(ph), -math.sin(ph)*math.cos(t))
        a = rng.uniform(0, math.pi); d = e1*math.cos(a)+e2*math.sin(a)
        nr = V(math.cos(ph)*math.sin(t), math.sin(ph), math.cos(ph)*math.cos(t))
        a0 = p-d*.24; a1 = p+d*.24
        icing.append(rod(f"sprinkle{len(placed)}", a0, a1, .125, cols[len(placed) % len(cols)], round=1))
    about = "A fat uneven ring of fried dough flat below, a pale wavy band round its waist, a thick pink icing with drips and a rolled lip inside and out, and sprinkles lying every way on it."
    return about, tags("donut"), [lay("Bread", bread, .65), lay("Sugar_icing", icing, .3)]

# ================================================================ croissant
@piece
def croissant():
    BROWN, BROWN2, PALE, LINE = "#dd8420", "#ea982c", "#f8c46a", "#f0ac48"
    RC, TH = 6.3, math.radians(122)
    def thick(s): return 2.85*max(0, 1-abs(s)**1.75)+.5
    def pos(s):
        t = s*TH
        return V(RC*math.sin(t)*(1.02), thick(s)*.8+.05, -RC*math.cos(t)+2.6+(.12*s))
    def tan(s): return unit((pos(s+.01)-pos(s-.01))*V(1, 0, 1))
    def body_tube(n, s0, s1, fac, c, m=7, **k):
        pts = []
        for s in np.linspace(s0, s1, m):
            p = pos(s); f = fac(s)
            pts.append((p[0], p[1]*1.0, p[2], thick(s)*f))
        return tube(n, pts, c, **k)
    def Ry(a): return rot([0, a, 0])
    def half(n, s, sign, skew, col, blend=.3, gap=0.0):
        """Remove everything beyond the slanted plane at s, on the side sign."""
        nr = Ry(skew)@tan(s); p = pos(s)+nr*sign*gap
        M = basis(nr, V(0, 1, 0))
        return S("cube", n, R(p+nr*sign*7), [16, 16, 14], col, rotate=euler(M), mode="sub", blend=blend)
    bounds = [-1.12, -.76, -.52, -.25, .23, .5, .75, 1.12]
    skews = [0, -24, -32, -36, 36, 32, 24, 0]
    skews = [s*1.0 for s in skews]
    core = [body_tube("core", -.97, .97, lambda s: .84, PALE, 15)]
    out = [grp("core_g", core)]
    for i in range(7):
        a, b = bounds[i], bounds[i+1]
        mid = i == 3
        inner, outer = (b, a) if (a+b) < 0 else (a, b)
        def fac(s, a=a, b=b, inner=inner, outer=outer, mid=mid):
            v = min(1, max(0, (s-a)/(b-a)))
            if mid: return 1.02+.11*math.sin(math.pi*v)
            u = min(1, max(0, (s-inner)/(outer-inner)))
            return (.88+.16*u)*(1+.09*math.sin(math.pi*v))
        s0, s1 = max(-.99, a-.16), min(.99, b+.16)
        kids = [body_tube("roll", s0, s1, fac, BROWN if i % 2 else BROWN2, 11)]
        if a > -1: kids.append(half("cut_a", a, -1, skews[i], PALE, gap=.02 if mid else .1))
        if b < 1: kids.append(half("cut_b", b, 1, skews[i+1], PALE, gap=.02 if mid else .1))
        # fine layer lines, following the roll's edges
        for j, u in enumerate((.3, .55, .78) if i in (1, 2, 3, 4, 5) else (.5,)):
            s = a+(b-a)*u
            if not -.99 < s < .99: continue
            nr = Ry(skews[i]+(skews[i+1]-skews[i])*u)@tan(s)
            kids.append(S("cube", f"layer{j}", R(pos(s)), [13, 13, .05], LINE, rotate=euler(basis(nr, V(0, 1, 0))), mode="seam", blend=.13))
        out.append(grp(f"segment{i}", kids, blend=.08))
    for sg in (-1, 1):
        p0, p1 = pos(sg*.93), pos(sg*1.02)
        out.append(tube(f"tip{sg}", [(p0[0], p0[1], p0[2], .72), (p1[0]-sg*.15, p1[1]-.05, p1[2]+.3, .42)], BROWN, .25))
    out.append(cubed("flat", (0, -5, 0), (30, 10.1, 30), PALE, mode="sub"))
    about = "A crescent of seven rolled segments over a pale core, the fat middle one on top, each segment rising to a stepped slanted edge with fine layer lines, the pointed tips turned forward."
    return about, tags("croissant"), [lay("Bread", out, .5)]

# ================================================================ hot dog
@piece
def hot_dog():
    CRUST, CRUST2, CRUMB, SAUS, SAUSD, MUST = "#e49a3c", "#eaaa4e", "#fbe6b4", "#bc432a", "#94301f", "#f6c21a"
    def side(z, n, c):
        return tube(n, [(-7.0, 2.95, z*.84, 1.4), (-5.6, 3.2, z, 1.95), (-2.0, 3.35, z*1.05, 2.15), (2.4, 3.3, z*1.02, 2.1), (5.6, 3.2, z, 1.95), (7.0, 2.95, z*.84, 1.4)], c)
    bun = [side(2.45, "front", CRUST), {**side(-2.45, "back", CRUST), "blend": .15},
           tube("heel", [(-6.6, 1.75, 0, 1.6), (-2, 1.85, 0, 2.25), (2.5, 1.85, 0, 2.2), (6.6, 1.75, 0, 1.6)], CRUST2, .9),
           sub(tube("slot", [(-9.5, 6.4, 0, 2.4), (-5, 5.3, 0, 2.35), (0, 5.2, .05, 2.4), (5, 5.3, 0, 2.35), (9.5, 6.4, 0, 2.4)], CRUMB), blend=.6),
           sub(tube("split", [(-7.6, 7.8, 0, 1.0), (-4, 6.7, 0, 2.0), (4, 6.7, 0, 2.0), (7.6, 7.8, 0, 1.0)], CRUMB), blend=.5),
           cubed("flat", (0, -5, 0), (30, 10.3, 14), CRUST2, mode="sub")]
    sp = [(-8.6, 4.55, .2, 1.18), (-6.6, 4.25, .05, 1.34), (-3.0, 4.1, -.08, 1.38), (1.0, 4.07, -.05, 1.36), (4.8, 4.15, .05, 1.38), (7.2, 4.35, .15, 1.32), (9.0, 4.8, .3, 1.15)]
    c = curve([p[:3] for p in sp], 30); rr = np.interp(np.linspace(0, len(sp)-1, len(c)), range(len(sp)), [p[3] for p in sp])
    def axis(x):
        i = int(np.argmin(np.abs(c[:, 0]-x))); return c[i], rr[i]
    saus = [tube("sausage", sp, SAUS)]
    for i, (x, a0, a1) in enumerate(((-7.6, -20, 85), (-7.0, 15, 100), (7.5, -5, 95), (8.0, 40, 130), (8.2, -95, -25))):
        p, r = axis(x); line = []
        for j, a in enumerate(np.linspace(a0, a1, 4)):
            a = math.radians(a)
            line.append((x+.09*j, p[1]+(r+.02)*math.cos(a), p[2]+(r+.02)*math.sin(a), (.02, .1, .1, .02)[j]))
        saus.append(sub(tube(f"crease{i}", line, SAUSD), blend=.16))
    pts = []
    for i in range(33):
        x = -7.0+14.0*i/32; ph = i*math.pi/4
        p, r = axis(x); dz = .86*math.sin(ph)*min(1, .35+min(i, 32-i)/5)
        pts.append((x+.28*math.cos(ph)*math.sin(ph)*0, p[1]+math.sqrt(max(.1, r*r-dz*dz))+.13, p[2]+dz, .28 if 0 < i < 32 else .12))
    must = [tube("zigzag", pts, MUST)]
    about = "A soft split bun with two swelling sides and a pale crumb slot, a longer sausage lying in it with rounded ends and slight creases, and one even zigzag bead of mustard along the top."
    return about, tags("hot_dog"), [lay("Bread", bun+[inlay("pale", bun, [box("low", [0, -.1, 0], [30, 4.2, 14], CRUMB)], "#f3c97c", .03, 0)], .7), lay("Meat", saus, .4), lay("Food_mustard", must, .25)]

# ================================================================ burrito
@piece
def burrito():
    TOR, TOR2, TOAST, TOAST2, IN = "#efd398", "#f3dba6", "#c68840", "#d9a55c", "#e8c684"
    FOIL, FOIL2, FOILD = "#ccd2d8", "#e2e7ea", "#8e979f"
    CY = 3.4
    def tb(n, c, grow=0.0):
        return tube(n, [(-9.0, CY-.25, .1, 2.85+grow), (-6.8, CY, 0, 3.45+grow), (-2.5, CY+.1, -.15, 3.65+grow), (2.5, CY+.05, .1, 3.55+grow), (6.0, CY, 0, 3.6+grow), (9.6, CY-.05, -.05, 3.55+grow)], c)
    flat = lambda c, y=0.0: cubed("flat", (0, y-6, 0), (34, 12, 20), c, mode="sub")
    def cut(c, grow=0.0):
        M = rot([0, -12, 9]); d = M@V(1, 0, 0); return S("cube", "cut", R(V(8.2+grow, CY, 0)+d*6), [12, 14, 14], c, rotate=[0, -12, 9], mode="sub", blend=.25)
    core = [tb("roll", TOR)]
    # the flap: a second skin with a slanting edge running over the top
    flap = grp("flap", [tb("skin", TOR2, .34), S("cube", "region", [1.9, 6.0, 1.6], [10.5, 9, 10], TOR2, rotate=[12, 38, 14], mode="intersect", blend=.25)], blend=.1)
    fold = grp("fold_in", [tb("skin", TOR, .2), S("cube", "region", [8.2, 2.0, 3.6], [5.0, 6, 6], TOR, rotate=[0, -28, -24], mode="intersect", blend=.2)], blend=.1)
    body = [core[0], flap, fold]
    rng = random.Random(9)
    spots, spots2 = [], []
    F_pts = [(-1.6, 25, .7), (.6, -10, .45), (1.5, 48, .8), (2.8, 5, .35), (3.6, 70, .55), (4.8, 30, .6), (5.9, -20, .4), (6.6, 52, .45), (.0, 80, .35), (3.0, -45, .6), (-2.0, -30, .5),
             (4.6, 110, .6), (.8, 130, .7), (-1.8, 95, .4), (6.0, 160, .7), (1.2, 185, .55), (3.8, -80, .5), (7.0, 10, .3), (2.0, 20, .25)]
    for i, (x, a, d) in enumerate(F_pts):
        a = math.radians(a); r = 3.8
        p = V(x, CY+r*math.cos(a), r*math.sin(a))
        spots.append(el(f"spot{i}", p, (d*1.5, 1.6, d*1.1) if abs(math.cos(a)) > .7 else (d*1.5, d*1.1, 1.6), TOAST2))
        if i % 3 == 0: spots2.append(el(f"dark{i}", p+V(.2, 0, 0), (d*.7, 1.6, d*.6) if abs(math.cos(a)) > .7 else (d*.7, d*.6, 1.6), TOAST))
    bread = body+[inlay("toast", body, spots, TOAST2, .02, 0), inlay("toast_dark", body, spots2, TOAST, .032, 0),
                  cut(IN),
                  sub(tube("hollow", [(6.4, CY, 0, 2.2), (7.4, CY, 0, 2.85), (10.5, CY, -.1, 3.0)], IN), blend=.2), flat(TOR, .08)]
    # filling, seen in the open end
    def spot_in(x0=7.5, x1=8.7, rmax=2.75):
        a = rng.uniform(0, 2*math.pi); r = rmax*math.sqrt(rng.random())
        return V(rng.uniform(x0, x1), CY+r*math.cos(a), r*math.sin(a))
    def end_x(p): return 8.2-(p[1]-CY)*math.tan(math.radians(9))-p[2]*math.tan(math.radians(12))
    def grid(n, ri):
        pts = []; k = 0
        while len(pts) < n and k < 5000:
            k += 1; a = rng.uniform(0, 2*math.pi); r = ri*math.sqrt(rng.random())
            y, z = CY+r*math.cos(a), r*math.sin(a)
            if all((y-q[1])**2+(z-q[2])**2 > .5 for q in pts+taken): pts.append(V(0, y, z))
        return pts
    taken = []
    def place(n, ri, depth):
        pts = grid(n, ri)
        for p in pts: p[0] = end_x(p)+rng.uniform(*depth)
        taken.extend(pts); return pts
    rr = lambda: [rng.uniform(-35, 35), rng.uniform(-35, 35), rng.uniform(0, 90)]
    cream_at = [V(0, CY+1.3, .3), V(0, CY+.3, 1.3), V(0, CY+1.7, -.9)]
    taken.extend(cream_at)
    meat = [el("mass", (6.9, CY-.9, .5), (2.6, 3.6, 3.8), "#6e3219")]
    for i, p in enumerate(place(17, 2.6, (-.15, .35))):
        meat.append(box(f"mince{i}", R(p), R((rng.uniform(.7, 1.2), rng.uniform(.6, 1.1), rng.uniform(.6, 1.1))), "#8e4522" if i % 2 else "#a4562a", rotate=rr(), round=.7, blend=.08))
    veg = []
    for i, p in enumerate(place(5, 2.7, (.0, .45))):
        veg.append(box(f"tomato{i}", R(p), [1.0, .85, .9], "#d63a24", rotate=rr(), round=.3))
    for i, p in enumerate(place(5, 2.75, (.0, .4))):
        veg.append(box(f"pepper{i}", R(p), [.9, 1.05, .5], "#5f9e2c", rotate=rr(), round=.35))
    for i, p in enumerate(place(6, 2.75, (.05, .4))):
        veg.append(el(f"corn{i}", p, (.7, .6, .7), "#f2bc2a"))
    for i, p in enumerate(place(3, 2.4, (.1, .5))):
        veg.append(tube(f"lettuce{i}", [(*(p+V(0, -.6, -.3)), .18), (*(p+V(.35, 0, .15)), .3), (*(p+V(-.1, .55, .45)), .12)], "#8cc43c"))
    rice = [el("bed", (6.8, CY+.3, -.3), (2.6, 4.6, 4.6), "#f4eee0")]
    for i in range(55):
        a = i*2.39996; r = 2.75*math.sqrt((i+.5)/55)
        p = V(0, CY+r*math.cos(a), r*math.sin(a)); p[0] = end_x(p)-.3+rng.uniform(-.2, .3)
        d = unit(V(rng.uniform(-.6, .6), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        rice.append(rod(f"grain{i}", p-d*.3, p+d*.3, .22, "#fbf6e8" if i % 2 else "#f1e8d2", round=1))
    for i, p in enumerate(cream_at):
        p[0] = end_x(p)+.45
        rice.append(el(f"cream{i}", p, (1.0, 1.15, 1.35), "#fdfbf4"))
        rice.append(el(f"cream_b{i}", p+V(.15, .5, .3), (.7, .7, .8), "#fdfbf4", blend=.25))
    # foil: one thin sheet round the back end
    crumple = [tb("outer", FOIL, .62),
               S("polygon", "facets_a", [-6, CY, 0], [8.55, 16, 8.55], FOIL, points=11, axis="x", mode="intersect"),
               grp("turned", [S("polygon", "facets_b", [0, 0, 0], [8.45, 18, 8.45], FOIL, points=9, axis="x")], at=[-6.4, CY+.1, -.05], rotate=[23, 7, -5], mode="intersect"),
               grp("turned2", [S("polygon", "facets_c", [0, 0, 0], [8.5, 20, 8.5], FOIL, points=7, axis="x")], at=[-7.0, CY-.1, .1], rotate=[-31, -9, 8], mode="intersect"),
               S("cube", "end_face", [-1.55, CY, 0], [19.0, 14, 14], FOIL, rotate=[0, 9, -6], mode="intersect", blend=.5),
               grp("ragged_rim", [S("cube", "base", [-9.0, CY, 0], [8.2, 14, 14], FOIL),
                                  S("cube", "r1", [-5.2, 6.4, .3], [2.6, 4, 6], FOIL, rotate=[20, 10, -24]), S("cube", "r2", [-5.0, 2.6, 3.4], [2.8, 4, 4], FOIL, rotate=[-12, -20, 18]),
                                  S("cube", "r3", [-5.4, 2.4, -3.2], [3.0, 4, 4], FOIL, rotate=[25, 15, -10]), S("cube", "r4", [-5.3, 5.0, 3.3], [1.6, 2.2, 4], FOIL, rotate=[35, 0, 30])], mode="intersect")]
    foil = [grp("sheet", crumple)]
    for i in range(46):
        x = rng.uniform(-9.6, -4.9); a = rng.uniform(0, 2*math.pi)
        def pt(x, a): return V(x, CY+3.9*math.cos(a), 3.9*math.sin(a))
        dx, da = rng.uniform(-1.3, 1.3), rng.uniform(-.5, .5)
        p0, p1 = pt(x, a), pt(x+dx*.5+rng.uniform(-.3, .3), a+da*.5); p2 = pt(x+dx, a+da)
        if i % 2:
            foil.append(sub(tube(f"dent{i}", [(*(p0*1), .05), (*p1, .24), (*p2, .04)], FOILD), blend=.12))
        else:
            foil.append(S("cube", f"crease{i}", R(p1), [2.6, 2.6, .05], FOILD, rotate=[rng.uniform(-70, 70), rng.uniform(-70, 70), rng.uniform(0, 90)], mode="seam", blend=.14))
    for i in range(9):
        a = rng.uniform(0, 2*math.pi); r = rng.uniform(.3, 2.2)
        foil.append(S("cube", f"end_fold{i}", R((-11.05, CY-.25+r*math.cos(a), r*math.sin(a))), [.7, rng.uniform(1.2, 2.6), .06], FOILD, rotate=[rng.uniform(0, 180), rng.uniform(-30, 30), 0], mode="seam", blend=.13))
    hole = inflate([tb("hole", FOILD)], .14, FOILD)[0]
    foil += [sub(hole, blend=0), flat(FOIL)]
    about = "A tortilla roll with a slanting overlap flap and a folded end, low toasted spots, one crumpled foil sheet round the back end, and a slanted cut end full of rice, minced meat, tomato, pepper, corn, lettuce and sour cream."
    lays = [lay("Bread", bread, .8, yaw=-32), lay("Rice", rice, .6, yaw=-32), lay("Meat", meat, .6, yaw=-32), lay("Vegetable", veg, .5, yaw=-32), lay("Aluminium", foil, .35, metal=.45, yaw=-32)]
    return about, tags("burrito"), lays

def dish(c, k=1.0):
    """A shallow plate 22.4*k cm across, its well floor at .62."""
    return [lathe_y("plate", [(6.9*k, 0), (7.5*k, .1), (9.4*k, .5), (10.8*k, .95), (11.2*k, 1.18), (11.05*k, 1.34)], c),
            sub(lathe_y("well", [(0, .62), (7.4*k, .64), (8.4*k, .72), (9.6*k, .98), (10.55*k, 1.3), (10.8*k, 1.6)], c), blend=.15)]

# ================================================================ cheesecake
def heart_berry(n, at, rotate, k=1.0):
    RED, PINK, PALE = "#d61f2c", "#ee5a56", "#f9c9bd"
    skin = grp("skin", [tube("body", [(0, -1.55*k, 0, .28*k), (0, -.6*k, 0, .95*k), (0, .45*k, 0, 1.4*k), (0, .9*k, 0, 1.05*k)], RED),
                        cubed("halve", (0, 0, 5), (10, 10, 10), PINK, mode="sub")])
    face = [el("heart", (0, .15*k, .0), (1.5*k, 2.0*k, .2), PINK), el("core", (0, .35*k, .04), (.6*k, 1.3*k, .22), PALE, blend=.15)]
    for i in range(7):
        a = math.radians(45*i+45)
        face.append(tube(f"ray{i}", [(0, .2*k, .05, .1), (.65*k*math.sin(a), .1*k+.8*k*math.cos(a), .0, .06)], PALE, .05))
    return grp(n, [skin, *face], at=R(at), rotate=R(rotate))

@piece
def cheesecake():
    PL, PL2 = "#f4f2ee", "#e9e6e0"
    CRUMB, CRUMB2, CRUMB3 = "#b9772f", "#a5651f", "#d09548"
    CREAM, TOPC, GOLD, GOLD2 = "#fbe9ae", "#f8df98", "#dd9c3c", "#ca8226"
    RED, RED2 = "#c9172a", "#de2c36"
    plate = dish(PL)
    TIP, RAD, HALF, Y0 = 6.0, 11.6, 25, .6
    def wedge(n, y0, y1, c, grow=0.0, rnd=.02):
        def side(sg):
            a = math.radians(HALF*sg); d = V(math.sin(a), 0, -math.cos(a))
            out = V(sg*math.cos(math.radians(HALF)), 0, math.sin(math.radians(HALF)))
            p = V(0, (y0+y1)/2, TIP)+d*7
            return S("cube", f"side{sg}", R(p-out*(12-grow)), [24, 12, 40], c, rotate=[0, -sg*HALF, 0], mode="intersect", blend=.25)
        return [cyl("round", R((0, (y0+y1)/2, TIP)), RAD+grow, y1-y0, c, round=rnd), side(1), side(-1)]
    base_top = Y0+1.15
    base = wedge("base", Y0, base_top, CRUMB, .08)
    rng = random.Random(6)
    def face_pt(sg, u, y, lift=0.0):
        a = math.radians(HALF*sg); d = V(math.sin(a), 0, -math.cos(a)); out = V(sg*math.cos(math.radians(HALF)), 0, math.sin(math.radians(HALF)))
        return V(0, y, TIP)+d*u+out*lift
    bread = [grp("biscuit", base)]
    for i in range(70):
        sg = 1 if i % 2 else -1
        u = rng.uniform(.6, RAD-.2); y = rng.uniform(Y0+.2, base_top-.1)
        s = rng.uniform(.22, .5)
        bread.append(box(f"crumb{i}", R(face_pt(sg, u, y, .03)), R((s, s*.8, s)), CRUMB2 if i % 3 == 0 else CRUMB3 if i % 3 == 1 else CRUMB, rotate=[rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)], round=.3))
    for i in range(14):
        a = math.radians(-HALF+1.5+(2*HALF-3)*i/13); s = rng.uniform(.3, .55)
        bread.append(box(f"back_crumb{i}", R((RAD*math.sin(a), Y0+rng.uniform(.25, .8), TIP-RAD*math.cos(a))), [s, s, s], CRUMB2 if i % 2 else CRUMB3, rotate=[rng.uniform(0, 90), rng.uniform(0, 90), 0], round=.3))
    for i in range(7):
        bread.append(box(f"loose{i}", R((rng.uniform(3.4, 7), .72, rng.uniform(-1, 6.5)) if i % 2 else (rng.uniform(-7, -3.4), .72, rng.uniform(-1, 6))), [.35, .3, .32], CRUMB3, rotate=[0, rng.uniform(0, 90), rng.uniform(-20, 20)], round=.3))
    top = base_top+4.1
    cream = [grp("cake", wedge("cream", base_top-.05, top, CREAM, 0, .1))]
    for i, (sg, u, y, w, h) in enumerate(((1, 3.5, 3.2, 3.0, 2.0), (1, 8.0, 4.2, 3.6, 1.8), (-1, 5.0, 3.6, 3.4, 2.2), (-1, 9.0, 2.8, 2.6, 1.6), (1, 9.8, 2.4, 2.0, 1.4))):
        p = face_pt(sg, u, y, -.28)
        cream.append(grp(f"swell{i}", [el("bulge", (0, 0, 0), (.85, h, w), CREAM)], at=R(p), rotate=[0, -sg*HALF, 0], blend=.45))
    for i, (sg, u, y) in enumerate(((1, 2.6, 4.3), (1, 6.4, 2.6), (1, 9.4, 3.5), (-1, 3.4, 2.5), (-1, 7.6, 4.4))):
        cream.append(sub(el(f"pore{i}", face_pt(sg, u, y, .1), (.45, .35, .45), TOPC), blend=.15))
    # baked skin: golden top, and a browned outer edge at the back
    baked = grp("baked_top", wedge("skin", top-.35, top+.12, GOLD, .05, .2))
    cream.append(baked)
    cream.append(grp("back_crust", wedge("shell", base_top, top+.1, GOLD2, .14, .15)+[cyl("inner", [0, (base_top+top)/2, TIP], RAD-.45, 8, GOLD, mode="sub")]))
    # topping: glaze pooled on the front half of the top, running over both edges
    T = top+.12
    fruit = [tube("glaze", [(0, T-.22, 3.0, .45), (0, T-.3, .9, 1.15), (.3, T-.55, -1.4, 1.6), (-.2, T-.9, -2.9, 1.45)], RED2)]
    for i, (x, z, d) in enumerate(((1.4, -.2, 2.0), (-1.3, -1.0, 2.3), (1.7, -2.4, 1.8), (-.6, 1.4, 1.4), (.6, -3.8, 1.6), (-2.0, -2.8, 1.5))):
        fruit.append(el(f"pool{i}", (x, T+.0, z), (d, .5, d*1.2), RED2, blend=.3))
    def drip(n, sg, u, down, w, puddle=False):
        a = face_pt(sg, u, T+.1, -.45); b = face_pt(sg, u, T-.02, .12); c_ = face_pt(sg, u+.1, T-down*.55, .1); d = face_pt(sg, u+.15, T-down, .14)
        kids = [tube("run", [(*a, w), (*b, w*1.05), (*c_, w*.55), (*d, w*.9)], RED)]
        return grp(n, kids, blend=.25)
    fruit += [drip("drip0", 1, 4.6, 3.6, .48), drip("drip1", 1, 7.2, 1.7, .4), drip("drip2", 1, 2.4, 1.8, .34), drip("drip3", -1, 3.6, 2.6, .4), drip("drip4", -1, 6.6, 1.4, .36)]
    foot = face_pt(1, 4.75, 0, .14)
    fruit.append(tube("trail", [(*face_pt(1, 4.75, 2.7, .1), .28), (*face_pt(1, 4.8, 1.5, .28), .3), (foot[0]+.45, .75, foot[2], .38)], RED, .2))
    for i, (dx, dz, d) in enumerate(((.8, .1, 2.4), (1.6, .7, 1.7), (.4, -.8, 1.4), (2.6, 1.3, .7))):
        fruit.append(el(f"puddle{i}", (foot[0]+dx, .64, foot[2]+dz), (d, .28, d*.85), RED, blend=.35))
    fruit += [heart_berry("berry_a", (-.45, T+.85, -.2), (-50, -8, 14), 1.35), heart_berry("berry_b", (.8, T+.6, -2.3), (-64, 30, -38), 1.1)]
    mint = [leaf("mint_a", (.2, T+.55, -3.3), 40, 12, 6, 2.9, 1.0, "#3c8c2e", "#79b84c"), leaf("mint_b", (.0, T+.6, -3.3), 160, 18, -8, 2.5, .85, "#347c28", "#6fae44")]
    mint.append(el("bud", (.1, T+.5, -3.3), (.8, .7, .8), "#347c28"))
    tg = tags("cheesecake"); tg["layers"]["Leaf"] = {"material": "leaf"}
    def turned(n, sh, rough): return lay(n, sh, rough, yaw=38)
    about = "A wedge on a plate: a crumbly biscuit base, smooth cream with softly uneven sides and a golden baked top and back, red berry glaze running over both edges into a small pool, two halved strawberries and two mint leaves."
    return about, tg, [lay("Ceramic", plate, .25), turned("Bread", bread, .85), turned("Food", cream, .55), turned("Fruit", fruit, .22), turned("Leaf", mint, .6)]

# ================================================================ popsicle
@piece
def popsicle():
    REDC, ORA, YEL, WOOD, WOOD2 = "#f53c60", "#ff9222", "#ffd438", "#e6bd80", "#d3a566"
    B, TOP, W, TK = 5.6, 17.6, 6.4, 3.0
    def outline(c, grow=0.0, rtop=2.5, rbot=.7):
        x0 = W/2+grow
        return grp("outline", [box("mid", R((0, (B+TOP)/2, 0)), R((2*(x0-rtop), TOP-B+2*grow, 8)), c),
                               box("low", R((0, (B+TOP-rtop)/2, 0)), R((2*x0, TOP-B-rtop, 8)), c),
                               cyl("shoulder", R((x0-rtop, TOP-rtop+grow*0, 0)), rtop+grow, 8, c, axis="z", mirror="x")], mode="intersect", blend=.35)
    def slab(c, grow=0.0):
        return [box("slab", R((0, (B+TOP)/2, 0)), R((W+1.0, TOP-B+1, TK+2*grow)), c, round=.0),
                outline(c, grow)]
    body = [box("ice", R((0, (B+TOP)/2, 0)), R((W, TOP-B, TK)), REDC, round=.85), outline(REDC)]
    grooves = []
    for i, x in enumerate((-1.35, 1.35)):
        for sg in (1, -1):
            grooves.append(sub(rod(f"groove{i}{sg}", (x, B+1.9, sg*(TK/2+.27)), (x, TOP-1.5, sg*(TK/2+.27)), .62, REDC, round=1), blend=.3))
    def band(n, ys, col, rise):
        spots = [box("low", R((0, B-2, 0)), R((12, 2*(ys[0]-B+2), 8)), col)]
        for i, y in enumerate(ys[1:]):
            x = -3.2+6.4*i/(len(ys)-2)
            spots.append(el(f"tongue{i}", (x, ys[0]-.1, 0), (3.2, 2*(y-ys[0]), 8), col))
        return inlay(n, body, spots, col, rise, .5)
    ice = body+[band("orange", (11.1, 11.9, 11.5, 12.7, 11.8, 12.0), ORA, .03), band("yellow", (7.9, 8.7, 8.2, 8.3, 9.0, 8.4), YEL, .055)]+grooves
    for i, (x, y, r) in enumerate(((2.25, 17.75, 1.05), (3.3, 16.6, 1.0), (3.6, 15.45, .7), (1.15, 18.15, .75))):
        ice.append(sub(cyl(f"bite{i}", R((x, y, 0)), r, 6, "#f4607a", axis="z"), blend=.12))
    wood = [box("stick", R((0, (.55+9.5)/2, 0)), R((1.15, 9.5-.55, .42)), WOOD, round=.15),
            cyl("end", R((0, .575, 0)), .575, .42, WOOD, axis="z", round=.3)]
    for i, (x, y0, y1) in enumerate(((-.22, .9, 4.4), (.2, 1.8, 5.2))):
        wood.append(S("cube", f"fibre{i}", R((x, (y0+y1)/2, 0)), R((.04, y1-y0, .6)), WOOD2, mode="seam", blend=.05))
    about = "A three-colour ice lolly, red over orange over yellow with tongue-shaped borders, a rounded top with a bite out of one shoulder, two long grooves on both faces, on a flat wooden stick."
    return about, tags("popsicle"), [lay("Ice", ice, .22), lay("Wood", wood, .7)]

if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIRS[name] / "candidates" / (CAND[name]+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, default=float), encoding="utf-8")
        print(name, path.stem, count(layers), "shapes")
