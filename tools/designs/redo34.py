"""REDO34: donut, croissant, hot_dog, burrito, cheesecake, popsicle; kiwi, mango, fig, nachos, ravioli, salami.
Usage: python tools/designs/redo34.py [name ...]   (writes the candidate; no name: all)
Everything is drawn in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L, ring, lin
from he01 import R, euler, rot, curve
from people import unit, V, rod
from redo15 import el, sub, tube, inlay, inflate, lathe_y, pinterp, leaf, Field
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
def facing(d, hint=(0, 0, 1)):
    """Rotation with local y along d."""
    y = unit(V(d)); z = V(hint); z = z-y*(z@y)
    if np.linalg.norm(z) < 1e-4: z = V(1, 0, 0)-y*y[0]
    z = unit(z); return np.column_stack([np.cross(y, z), y, z])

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
            if mid: return .97+.18*math.sin(math.pi*v)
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
                  cubed("back_end", (-16.6, CY, 0), (12, 14, 14), TOR, mode="sub"), cut(IN),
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
    crumple = [tb("outer", FOIL, .72),
               S("polygon", "facets_a", [-6, CY, 0], [8.75, 16, 8.75], FOIL, points=11, axis="x", mode="intersect"),
               grp("turned", [S("polygon", "facets_b", [0, 0, 0], [8.65, 18, 8.65], FOIL, points=9, axis="x")], at=[-6.4, CY+.1, -.05], rotate=[23, 7, -5], mode="intersect"),
               grp("turned2", [S("polygon", "facets_c", [0, 0, 0], [8.7, 20, 8.7], FOIL, points=7, axis="x")], at=[-7.0, CY-.1, .1], rotate=[-31, -9, 8], mode="intersect"),
               S("cube", "end_face", [-1.4, CY, 0], [19.0, 14, 14], FOIL, rotate=[0, 9, -6], mode="intersect", blend=.5),
               grp("ragged_rim", [S("cube", "base", [-9.0, CY, 0], [8.2, 14, 14], FOIL),
                                  S("cube", "r1", [-5.2, 6.4, .3], [2.6, 4, 6], FOIL, rotate=[20, 10, -24]), S("cube", "r2", [-5.0, 2.6, 3.4], [2.8, 4, 4], FOIL, rotate=[-12, -20, 18]),
                                  S("cube", "r3", [-5.4, 2.4, -3.2], [3.0, 4, 4], FOIL, rotate=[25, 15, -10]), S("cube", "r4", [-5.3, 5.0, 3.3], [1.6, 2.2, 4], FOIL, rotate=[35, 0, 30])], mode="intersect")]
    foil = [grp("sheet", crumple)]
    for i in range(12):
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
    for i in range(56):
        x = rng.uniform(-10.9, -5.0); a = (i*2.39996) % (2*math.pi); ro = 4.22 if x > -8.5 else 3.95
        nr = V(0, math.cos(a), math.sin(a)); d = rng.uniform(.12, .42)
        M = basis(nr, V(1, 0, 0)) @ rot([rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 90)])
        foil.append(S("cube", f"facet{i}", R(V(x, CY, 0)+nr*(ro+.55-d)), [rng.uniform(1.6, 2.8), rng.uniform(1.2, 2.2), 1.1], (FOIL, FOIL2, FOIL)[i % 3], rotate=euler(M), mode="sub", blend=0))
    hole = grp("hole", [inflate([tb("hole", FOILD)], .14, FOILD)[0], cubed("inner_end", (0, CY, 0), (21.2, 14, 14), FOILD, mode="intersect")], mode="sub")
    foil += [hole, flat(FOIL)]
    about = "A tortilla roll with a slanting overlap flap and a folded end, low toasted spots, one crumpled foil sheet round the back end, and a slanted cut end full of rice, minced meat, tomato, pepper, corn, lettuce and sour cream."
    lays = [lay("Bread", bread, .8, yaw=-32), lay("Rice", rice, .6, yaw=-32), lay("Meat", meat, .6, yaw=-32), lay("Vegetable", veg, .5, yaw=-32), lay("Aluminium", foil, .35, metal=.45, yaw=-32)]
    return about, tags("burrito"), lays

def dish(c, k=1.0):
    """A shallow plate 22.4*k cm across, its well floor at .62."""
    return [lathe_y("plate", [(6.9*k, 0), (7.5*k, .1), (9.4*k, .5), (10.8*k, .95), (11.2*k, 1.18), (11.05*k, 1.34)], c),
            sub(lathe_y("well", [(0, .62), (7.4*k, .64), (8.4*k, .72), (9.6*k, .98), (10.55*k, 1.3), (10.8*k, 1.6)], c), blend=.15)]

# ================================================================ cheesecake
def heart_berry(n, at, rotate, k=1.0):
    RED, PINK, PALE = "#d61f2c", "#ee5a56", "#f7a89c"
    skin = grp("skin", [tube("body", [(0, -1.55*k, 0, .28*k), (0, -.6*k, 0, .95*k), (0, .45*k, 0, 1.4*k), (0, .8*k, 0, 1.12*k)], RED),
                        cubed("halve", (0, 0, 5), (10, 10, 10), PINK, mode="sub")])
    face = [el("heart", (0, .15*k, .0), (1.5*k, 2.0*k, .5), PINK), el("core", (0, .35*k, .04), (.6*k, 1.3*k, .6), PALE, blend=.15)]
    for i in range(7):
        a = math.radians(45*i+45)
        face.append(tube(f"ray{i}", [(0, .2*k, .25, .1), (.5*k*math.sin(a), .15*k+.65*k*math.cos(a), .18, .05)], PALE, .05))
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

# ================================================================ kiwi
@piece
def kiwi():
    SKIN, SKIN2, BUTTON, NAVEL = "#b38742", "#bc924e", "#5e4020", "#7a5528"
    FLESH, FLESH2, HEART, RAY, SEED = "#86bd32", "#a2cf4a", "#f3f3d2", "#d8ea9c", "#1f1c10"
    rng = random.Random(11)
    AB = V(3.35, 2.55, 2.5)
    body = [el("fruit", (0, 0, 0), AB*2, SKIN), el("shoulder", (-.5, .05, 0), (5.4, 5.15, 5.05), SKIN, blend=.6),
            sub(el("dimple", (3.55, 0, 0), (.9, 1.3, 1.3), NAVEL), blend=.3)]
    whole = list(body)
    for i in range(130):
        h = 1-2*(i+.5)/130; q = math.sqrt(1-h*h); a = i*2.39996+rng.uniform(-.3, .3)
        u = V(h, q*math.cos(a), q*math.sin(a))
        if u[0] > .94: continue
        p = AB*u; nr = unit(u/AB)
        M = facing(nr, (1, 0, 0))
        whole.append(el(f"fuzz{i}", p-nr*.03, (rng.uniform(.13, .2), .15, rng.uniform(.3, .5)), SKIN2 if i % 3 else SKIN, rotate=euler(M), blend=.1))
    whole.append(el("button", (3.13, 0, 0), (.35, .72, .72), BUTTON, blend=.08))
    whole += [el(f"button_crumb{i}", (3.27, .25*math.cos(a), .25*math.sin(a)), (.22, .26, .26), BUTTON) for i, a in enumerate((0, 1.4, 2.6, 3.9, 5.1))]
    wpos = V(-2.3, 2.52, -1.0)
    wg = grp("whole", whole, at=R(wpos), rotate=[0, -122, 4])
    # the half: cut face at z = 0 looking +z, tipped back
    RX, RY, D = 2.55, 2.7, 3.2
    cutter = cubed("cut", (0, 0, 5), (12, 12, 10), SKIN, mode="sub")
    shell = [el("half", (0, 0, 0), (2*RX, 2*RY, 2*D), SKIN), cutter]
    skin = list(shell)
    for i in range(55):
        h = -(i+.5)/55; q = math.sqrt(1-h*h); a = i*2.39996+rng.uniform(-.3, .3)
        u = V(q*math.cos(a), q*math.sin(a), h)
        if u[2] > -.1: continue
        p = V(RX, RY, D)*u; nr = unit(u/V(RX, RY, D))
        skin.append(el(f"fuzz{i}", p-nr*.03, (rng.uniform(.13, .2), .15, rng.uniform(.3, .5)), SKIN2, rotate=euler(facing(nr)), blend=.1))
    disc = lambda n, rx, ry, z, c, t=.2, **k: cyl(n, [0, 0, z], 1, 1, c, **k) | {"size": [2*rx, t, 2*ry], "axis": "z"}
    flesh = [disc("flesh", RX-.17, RY-.17, -.02, FLESH), disc("inner", 1.55, 1.68, .02, FLESH2), disc("heart", .72, .9, .06, HEART)]
    seeds = []
    for i in range(34):
        a = 2*math.pi*i/34+rng.uniform(-.04, .04)
        d = V(math.cos(a), math.sin(a), 0); l = rng.uniform(1.3, 1.75) if i % 2 else rng.uniform(1.7, 2.05)
        flesh.append(tube(f"ray{i}", [(*(d*V(.62, .78, 1)+V(0, 0, .13)), .1), (*(d*V(l*.96, l*1.02, 1)+V(0, 0, .11)), .035)], RAY, 0))
        r = rng.uniform(1.18, 1.45)
        p = d*V(r*.95, r*1.05, 1)+V(0, 0, .2)
        seeds.append(el(f"seed{i}", p, (.34, .17, .16), SEED, rotate=[0, 0, round(math.degrees(a), 1)]))
    tilt = [-24, -18, 0]; M = rot(tilt)
    low = lowest([grp("h", shell, rotate=tilt)], -3, 3, -3.5, 2.5, 30)
    hpos = V(2.2, -low-.02, 1.7)
    at = lambda n, k: grp(n, k, at=R(hpos), rotate=tilt)
    about = "A whole brown kiwi with a fine rough skin and its end button, and a half tipped back showing a skin rim, green flesh, fine pale rays, a pale heart and a ring of black seeds."
    return about, tags("kiwi"), [lay("Fruit_skin", [wg, at("half_skin", skin)], .85), lay("Fruit_flesh", [at("face", flesh)], .4), lay("Fruit_seeds", [at("seed_ring", seeds)], .3)]

# ================================================================ mango
@piece
def mango():
    GOLD, ORA, REDM, PIT, STK = "#ffbe26", "#fb8c20", "#ec5030", "#c99a1c", "#7a5a24"
    def half(n, dy, c):
        return tube(n, [(.25, 3.75+dy*.5, -4.9, 1.45), (.1, 3.9+dy, -3.3, 3.05), (0, 4.25+dy, -.9, 3.95), (0, 4.6+dy, 1.4, 3.9), (.05, 5.0+dy, 3.1, 3.0), (.1, 5.3+dy*.5, 4.1, 1.85)], c)
    body = [half("low", -.35, GOLD), {**half("high", .4, GOLD), "blend": .8},
            el("beak", (.3, 3.0, -5.2), (1.5, 1.3, 1.8), GOLD, blend=.9),
            sub(el("kidney", (0, -2.0, -3.6), (10, 5.0, 3.4), GOLD), blend=1.4),
            sub(el("pit", (.1, 6.0, 6.05), (1.9, 1.9, 1.9), PIT), blend=.5)]
    orange = [el("orange_zone", (1.2, 8.6, -.4), (13, 10.4, 12.6), ORA)]
    red = [el("red_zone", (2.6, 9.0, 3.4), (8.0, 6.8, 8.6), REDM, rotate=[20, -25, 0])]
    low = lowest(body, -4.5, 4.5, -6.5, 6, 30)
    fruit = body+[inlay("orange", body, orange, ORA, .015, 0), inlay("red", body, red, REDM, .03, 0)]
    F = Field(body)
    top, nr = F.hit(V(.1, 9.5, 7.9), unit(V(0, -.75, -.66)))
    stalk = [tube("stalk", [(*(top-V(0, .25, .25)), .42), (*(top+V(0, .5, .35)), .34), (*(top+V(.15, .95, .55)), .4)], STK)]
    lf = stalk+[leaf("leaf", R(top+V(.0, .6, .25)), 158, 30, 34, 4.6, 1.65, "#3b8f2e", "#80b950")]
    about = "A plump kidney-shaped mango lying with its stalk end forward: fuller above, a shallow hollow and a small beak below, a stalk pit, golden skin with a calm orange and red blush, one folded leaf."
    return about, tags("mango"), [lay("Fruit", fruit, .4, y=-low), lay("Leaf", lf, .55, y=-low)]

# ================================================================ fig
@piece
def fig():
    PUR, PUR2, PUR3, NECK, STK = "#744078", "#8d568c", "#62336a", "#7d6a48", "#8c9440"
    CREAM, PINK, DEEP, SEED, FIB = "#f3e6bf", "#d6475a", "#9c1f36", "#f2b85e", "#ec7f80"
    prof = [(0, 0), (1.5, .12), (2.45, .75), (2.85, 1.85), (2.65, 2.95), (1.95, 3.9), (1.15, 4.65), (.72, 5.3), (.55, 5.9), (0, 6.05)]
    def bend(y): return .5*max(0, y-3.4)**2/4
    def body(c):
        return [lathe_y("low", prof[:7]+[(0, 5.1)], c), tube("neck", [(0, 3.9, 0, 1.55), (bend(4.7), 4.7, 0, .95), (bend(5.4), 5.4, 0, .66), (bend(5.95), 5.95, 0, .52)], c, .4)]
    whole = body(PUR)
    rng = random.Random(8)
    for i in range(17):
        a = 2*math.pi*i/17+rng.uniform(-.1, .1); pts = []
        for y, r in ((.45, .05), (1.4, .13), (2.6, .14), (3.7, .12), (4.5, .09), (5.0, .04)):
            q = pinterp(prof, y)+.02-r*.45
            aa = a+rng.uniform(-.04, .04)
            pts.append((q*math.sin(aa)+(bend(y) if y > 3.9 else 0), y, q*math.cos(aa), r))
        whole.append(tube(f"rib{i}", pts, PUR2 if i % 3 else PUR3, .08))
    whole += [tube("stalk", [(bend(5.8), 5.8, 0, .55), (bend(6.2)+.08, 6.3, 0, .34), (bend(6.4)+.2, 6.65, 0, .4)], STK, .15),
              el("eye", (0, .02, 0), (.9, .25, .9), NECK)]
    wg = grp("whole", whole, at=[-2.35, .03, -.7], rotate=[0, 25, 3])
    # the half: cut face at z = 0, lying back
    hb = body(PUR)+[cubed("cut", (0, 3, 5), (12, 12, 10), CREAM, mode="sub")]
    def face(n, pts, c, z):
        kids = [el("belly", (0, 2.05, 0), (pts[0]*2, pts[1]*2, .24), c), tube("up", [(0, 2.6, 0, pts[2]), (bend(4.3)*.7, 4.3, 0, pts[3])], c, .5)]
        return grp(n, [cubed("slab", (0, 3, z), (10, 10, .12), c), grp("shape", kids, at=[0, 0, z], mode="intersect")])
    heart = [grp("flesh", [el("belly", (0, 2.05, .0), (4.45, 3.5, .3), PINK), tube("up", [(0, 2.6, 0, 1.3), (.1, 4.25, 0, .22)], PINK, .5),
                           cubed("slab", (0, 3, 0), (10, 10, .3), PINK, mode="intersect")]),
             el("core", (0, 2.05, .1), (1.7, 1.9, .14), DEEP, blend=.04),
             sub(el("hole", (.05, 2.05, .4), (.55, 1.0, .5), "#741328"), blend=.15)]
    for i in range(22):
        a = 2*math.pi*i/22+rng.uniform(-.1, .1); d = V(math.sin(a), math.cos(a), 0); l = rng.uniform(1.45, 1.95)
        heart.append(tube(f"fibre{i}", [(*(V(0, 2.05, .16)+d*.4), .11), (*(V(0, 2.05, .12)+d*V(l, l*.82, 1)), .035)], FIB, 0))
    for i in range(48):
        a = i*2.39996; r = math.sqrt((i+4)/52)
        p = V(1.9*r*math.sin(a), 2.05+1.52*r*math.cos(a), .17)
        heart.append(el(f"seed{i}", p, (.17, .3, .12), SEED if i % 3 else CREAM, rotate=[0, 0, round(-math.degrees(a), 1)]))
    stk = tube("stalk", [(bend(5.8), 5.8, -.15, .5), (bend(6.3), 6.35, -.2, .32), (bend(6.5)+.15, 6.65, -.2, .36)], STK, .1)
    tilt = [-32, -16, -7]
    low = lowest([grp("h", hb, rotate=tilt)], -4, 4, -5, 3, 30)
    hg = grp("half", hb+heart+[stk], at=[2.5, R([-low])[0]-.02, 1.1], rotate=tilt)
    about = "A whole purple fig, a drop with fine ribs, a bent neck and a stalk, and a half lying back with a pale rim round a red heart full of fibres and small seeds."
    return about, tags("fig"), [lay("Fruit", [wg, hg], .55)]

# ================================================================ nachos
@piece
def nachos():
    CHIP, CHIP2, CHIP3, CHEESE, CHEESE2 = "#f2b94a", "#e8a232", "#f9c95e", "#ffbf12", "#ffd23c"
    TOM, TOM2, PEP, PEPIN, SEED = "#d92f1c", "#e84a2a", "#3f8a22", "#a9cc55", "#f3edb8"
    rng = random.Random(14)
    SR, TH = 13.0, .55
    chips = []
    def chip(n, at, rotate, side, c):
        h = side*.866
        g = grp(n, [ball("outer", [0, -SR+.4, 0], 2*SR, c), ball("inner", [0, -SR+.4, 0], 2*(SR-TH), c, mode="sub"),
                    S("polygon", "cut", [0, 0, 0], [round(side, 3), 6, round(side, 3)], c, points=3, mode="intersect", blend=.15)], at=R(at), rotate=R(rotate))
        chips.append((g, V(at), rot(rotate), side))
        return g
    base, upper = [], []
    def ringof(lst, count_, rho, y, pitch, side, phase):
        for i in range(count_):
            a = phase+2*math.pi*i/count_+rng.uniform(-.13, .13); r = rho+rng.uniform(-.3, .3)
            # one corner outward, the outer edge resting low
            M = rot([0, math.degrees(a), 0]) @ rot([pitch+rng.uniform(-5, 6), 0, rng.uniform(-9, 9)]) @ rot([0, rng.uniform(-22, 22), 0])
            lst.append(chip(f"chip{len(chips)}", (r*math.sin(a), y+rng.uniform(-.12, .2), r*math.cos(a)), euler(M), side+rng.uniform(-.4, .5), (CHIP, CHIP2, CHIP3)[len(chips) % 3]))
    ringof(base, 10, 7.3, 1.75, -7, 7.4, 0)
    ringof(base, 9, 5.2, 2.2, 11, 7.0, .33)
    ringof(upper, 8, 4.0, 2.9, 19, 6.4, .05)
    ringof(upper, 5, 2.0, 3.6, 17, 6.0, .7)
    ringof(upper, 2, .7, 4.0, -10, 5.6, 1.9)
    heap = [lathe_y("heap", [(6.8, .55), (6.0, 1.2), (4.0, 2.4), (1.8, 3.4), (0, 3.6)], CHIP2)]
    def apex(side):
        h = side*.866; return [(0, h/2), (-side/2, -h/2), (side/2, -h/2)]
    def height(x, z):
        best = .6
        for g, c, M, side in chips:
            for y in np.arange(8.0, best, -.08):
                q = M.T @ (V(x, y, z)-c)
                if abs(q[2]) > side or abs(q[0]) > side: continue
                d = np.linalg.norm(q-V(0, -SR+.4, 0))
                h = side*.866
                if SR-TH <= d <= SR and -h/2 <= q[2] <= h/2 and abs(q[0]) <= side/2*(h/2-q[2])/h+0:
                    best = y; break
        return best
    # cheese: the skin of the upper chips inside irregular patches seen from above
    region = []
    def blob(n, x, z, d, e=None):
        region.append(cyl(n, [x, 6, z], d/2, 14, CHEESE, blend=.5))
    blob("c0", 0, 0, 7.0)
    for i, (a, l) in enumerate(((.2, 7.6), (1.15, 6.0), (2.0, 8.2), (2.95, 5.6), (3.8, 7.9), (4.6, 6.3), (5.5, 7.2))):
        for j, t in enumerate((.45, .65, .82, 1.0)):
            blob(f"run{i}_{j}", l*t*math.sin(a+.08*j), l*t*math.cos(a+.08*j), 3.1-t*1.7+(.7 if j == 3 else 0))
    all_chips = [c[0] for c in chips]
    def swap(l, old, new):
        out = []
        for x in l:
            x = dict(x)
            if "children" in x: x["children"] = swap(x["children"], old, new)
            if old in x and (old == "_sides" or isinstance(x[old], int)): x[new] = x.pop(old)
            out.append(x)
        return out
    top_of = base[12:]+upper
    skin = grp("skin", [grp("coat", swap(inflate(swap(top_of, "points", "_sides")+heap, .36, CHEESE), "_sides", "points")), grp("patches", region, mode="intersect", blend=.2),
                        sub(cubed("under", (0, -4.4, 0), (30, 10.4, 30), CHEESE))])
    cheese = [skin]
    lumps = [(0, 0, 2.6), (1.6, -1.0, 1.9), (-1.5, .8, 2.0), (.3, 1.9, 1.6), (-.8, -1.7, 1.7)]
    for i, (x, z, d) in enumerate(lumps):
        cheese.append(el(f"melt{i}", (x, height(x, z), z), (d*1.25, d*.55, d*1.1), CHEESE2 if i % 2 else CHEESE, blend=.5))
    cheese.append(sub(cubed("under", (0, -4.4, 0), (30, 10.0, 30), CHEESE)))
    veg = []
    spots = [(.2, .3), (2.2, 1.4), (-2.3, -.6), (-.4, -2.6), (-1.6, 2.6), (3.2, -1.5)]
    for i, (x, z) in enumerate(spots):
        y = height(x, z)+(.95 if i == 0 else .55)
        e = .3
        tilt = [round((height(x, z+e+.5)-height(x, z-e-.5))*-14, 1), rng.uniform(0, 90), round((height(x+e+.5, z)-height(x-e-.5, z))*14, 1)]
        tilt = [max(-24, min(24, tilt[0])), tilt[1], max(-24, min(24, tilt[2]))]
        ringg = [cyl("ring", [0, 0, 0], 1.25, .55, PEP, round=.45), sub(cyl("hole", [0, .2, 0], .8, .5, PEPIN)),
                 cyl("pith", [0, -.05, 0], .86, .3, PEPIN), box("web_a", [0, .12, 0], [1.5, .16, .22], SEED, round=.5), box("web_b", [0, .12, 0], [.22, .16, 1.4], SEED, round=.5)]
        ringg += [el(f"pip{j}", (.45*math.sin(j*1.57+.8), .16, .45*math.cos(j*1.57+.8)), (.3, .16, .26), SEED) for j in range(4)]
        veg.append(grp(f"jalapeno{i}", ringg, at=R((x, y, z)), rotate=R(tilt)))
    for i in range(34):
        a = i*2.39996; r = 5.4*math.sqrt((i+.5)/34)
        x, z = r*math.sin(a)+rng.uniform(-.3, .3), r*math.cos(a)+rng.uniform(-.3, .3)
        if any((x-u)**2+(z-v)**2 < 1.9 for u, v in spots): continue
        d = rng.uniform(.6, .95)
        veg.append(box(f"tomato{i}", R((x, height(x, z)+d*.42, z)), R((d, d*.75, d*rng.uniform(.8, 1.2))), TOM if i % 3 else TOM2, rotate=[rng.uniform(-18, 18), rng.uniform(0, 90), rng.uniform(-18, 18)], round=.45))
    about = "A plate heaped with curved tortilla triangles lying criss-cross in rings, melted cheese running over the upper ones and pooled on top, rings of green pepper with their seeds and diced tomato."
    return about, tags("nachos"), [lay("Ceramic", dish("#f4f2ee", 1.18), .25), lay("Food", heap+all_chips, .7), lay("Cheese", cheese, .3), lay("Vegetable", veg, .35)]

# ================================================================ ravioli
@piece
def ravioli():
    PASTA, PASTA2, EDGE, SAUCE, SAUCE2, CHUNK, PARM = "#f4c552", "#f7cf66", "#f8d980", "#c92c16", "#dc4220", "#e65a2c", "#fbf0c8"
    rng = random.Random(17)
    def pillow(n, at, rotate, s, c):
        h = s/2; t = .42; m = 6; p = s/m
        flange = [box("sheet", [0, 0, 0], [s, t, s], EDGE, round=.12),
                  grp("crimp_z", [cyl("tooth", [0, 0, 0], p*.52, t*.9, EDGE, round=.2)], at=[0, 0, h], repeat=lin(m, 1, 1, p, 0, 0), mirror="z"),
                  grp("crimp_x", [cyl("tooth", [0, 0, 0], p*.52, t*.9, EDGE, round=.2)], at=[h, 0, 0], repeat=lin(1, 1, m, 0, 0, p), mirror="x")]
        press = [cyl("press", [0, t*.55, h-.28], .13, p*.5, EDGE, axis="z", round=1)]
        dome = [el("dome", (0, .1, 0), (s*.74, 1.95, s*.74), c, blend=.45), box("shoulder", [0, .2, 0], [s*.6, .85, s*.6], c, round=.9, blend=.6),
                el("lump", (rng.uniform(-.4, .4), .7, rng.uniform(-.4, .4)), (s*.42, .65, s*.38), c, blend=.5),
                grp("ridges_z", [box("ridge", [0, t/2, 0], [.16, .13, .62], PASTA, round=.7)], at=[0, 0, h-.12], repeat=lin(m, 1, 1, p, 0, 0), mirror="z"),
                grp("ridges_x", [box("ridge", [0, t/2, 0], [.62, .13, .16], PASTA, round=.7)], at=[h-.12, 0, 0], repeat=lin(1, 1, m, 0, 0, p), mirror="x")]
        return grp(n, flange+dome+[sub(cubed("under", (0, -3.2, 0), (9, 6, 9), c))], at=R(at), rotate=R(rotate))
    S_ = 4.9
    places = [((.4, -7.0), (4, 8, 2), .86), ((5.9, -4.2), (7, 52, -5), .86), ((7.3, 1.7), (-3, 99, 8), .86), ((3.6, 6.4), (-8, 27, 4), .86), ((-2.8, 6.8), (-7, 68, -3), .86),
              ((-7.1, 2.4), (2, 11, -8), .86), ((-5.8, -4.0), (6, 36, -6), .86), ((-1.3, -1.6), (-4, 20, 5), 1.75), ((2.3, 1.3), (5, 63, -9), 1.85)]
    food = []
    pos = []
    for i, ((x, z), r_, y) in enumerate(places):
        if i < 7: x, z, y, r_ = x*.89, z*.89, .9, (r_[0]*.45, r_[1], r_[2]*.45)
        food.append(pillow(f"ravioli{i}", (x, y, z), r_, S_+rng.uniform(-.2, .25), PASTA if i % 2 else PASTA2)); pos.append(V(x, y, z))
    pool = [el("pool", (0, .66, 0), (12.5, 1.5, 11.5), SAUCE)]
    for i, (x, z, d) in enumerate(((4.6, -1.6, 4.6), (-4.0, 2.8, 4.4), (.8, 4.3, 4.0), (-3.0, -3.9, 4.2), (2.8, -3.8, 3.8), (-5.0, -.6, 3.4))):
        pool.append(el(f"spread{i}", (x, .7, z), (d, 1.0, d*.85), SAUCE, blend=.7))
    food += pool
    def spoon(n, cx, cy, cz, k, seed):
        r = random.Random(seed)
        kids = [el("blob", (0, 0, 0), (3.6*k, .9*k, 3.0*k), SAUCE)]
        for i in range(5):
            a = i*1.26+r.uniform(-.4, .4); l = r.uniform(1.3, 2.1)*k
            kids.append(tube(f"run{i}", [(0, .05, 0, .48*k), (l*.65*math.sin(a), -.05, l*.65*math.cos(a), .4*k), (l*math.sin(a), -.45, l*math.cos(a), .28*k)], SAUCE, .3))
        return grp(n, kids, at=R((cx, cy, cz)))
    food += [spoon("top_sauce", .5, 3.15, -.2, 1.15, 1), spoon("side_a", -1.6, 2.85, -1.6, .7, 2), spoon("side_b", 2.4, 2.9, 1.2, .72, 3)]
    for i in range(16):
        a = i*2.39996; r = 3.4*math.sqrt((i+.5)/16)
        x, z = .3+r*math.sin(a), r*math.cos(a)-.1
        y = max(3.45-.1*r*r, 2.6)
        food.append(box(f"chunk{i}", R((x, y, z)), R((rng.uniform(.55, .9), .5, rng.uniform(.5, .8))), CHUNK if i % 3 else SAUCE2, rotate=[rng.uniform(-20, 20), rng.uniform(0, 90), rng.uniform(-20, 20)], round=.6, blend=.12))
    for i in range(46):
        a = i*2.39996+.7; r = 3.2*math.sqrt((i+.5)/46)
        x, z = -.2+r*math.sin(a), r*math.cos(a)+.3
        y = max(3.7-.11*r*r, 2.75)+rng.uniform(-.05, .1)
        d = unit(V(rng.uniform(-1, 1), rng.uniform(-.2, .2), rng.uniform(-1, 1)))*rng.uniform(.2, .38)
        food.append(rod(f"parmesan{i}", V(x, y, z)-d, V(x, y, z)+d, .11, PARM, round=1))
    basil = [leaf("basil_a", (.0, 3.75, .1), 195, 14, 14, 4.6, 1.55, "#2f8426", "#72b14a"), leaf("basil_b", (.0, 3.8, .1), -20, 10, -10, 4.2, 1.45, "#3a922c", "#7cba52"),
             tube("basil_stem", [(0, 3.1, .1, .3), (0, 3.95, .1, .24)], "#4d8a2e")]
    about = "A plate of nine plump square ravioli with crimped edges, seven round the rim and two on top of a thick tomato sauce, spoonfuls of sauce with chunks and shaved cheese, two basil leaves."
    return about, tags("ravioli"), [lay("Ceramic", dish("#f4f2ee", 1.2), .25), lay("Food", food, .4), lay("Leaf", basil, .55)]

# ================================================================ salami
@piece
def salami():
    BOARD, BOARD2, GRAIN = "#b9793a", "#a5672c", "#9c5e26"
    CASE, CASE2, CREASE, MEAT, MEAT2, FAT, FAT2, STRING = "#a44632", "#ae503a", "#7c2c1c", "#d2525a", "#da5e60", "#f5d3c8", "#eca79e", "#e8d8b0"
    rng = random.Random(23)
    BR, BT = 15.6, 1.9
    board = [lathe_y("board", [(BR-.5, 0), (BR, .4), (BR, BT-.4), (BR-.35, BT)], BOARD), sub(cyl("well", [0, BT, 0], BR-1.5, .7, BOARD2, round=.3))]
    for i, (x, w) in enumerate(((-10.5, .5), (-6, .12), (-1.5, .35), (3, .1), (7.5, .45), (11.5, .2))):
        board.append(S("cube", f"grain{i}", [x, BT-.35, 0], [w, .8, 40], GRAIN, mode="seam", blend=.06, rotate=[0, rng.uniform(-3, 3), 0]))
    floor = BT-.35
    def speckle(n, centre, M, radius, count_, size):
        """Fat pieces flush in a cut face whose normal is M's y."""
        kids, placed, k = [], [], 0
        while len(placed) < count_ and k < 3000:
            k += 1
            a = rng.uniform(0, 2*math.pi); r = (radius-.45)*math.sqrt(rng.random())
            x, z = r*math.cos(a), r*math.sin(a)
            w = rng.uniform(*size); d = w*rng.uniform(.34, .7)
            if any((x-u)**2+(z-v)**2 < (.4*(w+q))**2 for u, v, q in placed): continue
            placed.append((x, z, w))
            spin = rng.uniform(0, 180)
            kids.append(S("polygon", f"fat{len(placed)}", [x, 0, z], [w, .06, d], FAT if len(placed) % 3 else FAT2, points=3+len(placed) % 3, rotate=[0, round(spin, 1), 0], round=.1))
            if len(placed) % 5 == 0:
                kids.append(S("polygon", f"fat_side{len(placed)}", [x+w*.3, 0, z+d*.3], [w*.6, .06, d*.8], FAT, points=4, rotate=[0, round(spin+50, 1), 0]))
        return grp(n, kids, at=R(centre), rotate=euler(M))
    # the log: axis along x, cut end at x = 0, tied end at x = -L
    LR, LL = 3.9, 15.0
    log = [tube("log", [(-LL+.6, 0, 0, 2.2), (-LL+2.4, 0, 0, 3.6), (-LL*.6, .05, 0, LR+.05), (-LL*.3, 0, 0, LR-.06), (.5, 0, 0, LR), (2.5, 0, 0, LR)], CASE)]
    for i in range(16):
        a = rng.uniform(0, 2*math.pi); x0 = rng.uniform(-LL+1.5, -4); l = rng.uniform(1.6, 5.0); line = []
        for j in range(4):
            x = x0+l*j/3; aa = a+rng.uniform(-.09, .09); r = LR+.03 if x > -LL+3 else 3.3
            line.append((x, r*math.cos(aa), r*math.sin(aa), (.03, .16, .14, .02)[j]))
        log.append(sub(tube(f"wrinkle{i}", line, CREASE), blend=.3))
    log += [sub(cubed("end", (5, 0, 0), (10, 14, 14), MEAT, mode="sub")),
            cyl("face", [-.02, 0, 0], LR-.32, .14, MEAT, axis="x", round=.1)]
    log.append(speckle("log_fat", (.05, 0, 0), rot([0, 0, -90]), LR-.3, 46, (.3, .95)))
    tie = [tube("neck", [(-LL+.9, 0, 0, 1.5), (-LL, 0, 0, .75)], CASE2, .4), tube("tuft", [(-LL, 0, 0, .7), (-LL-.75, .1, .05, 1.05), (-LL-1.05, .15, .1, .75)], CASE2, .2),
           ring("knot_ring", -.22, .22, 1.08, .6, STRING) | {"at": [-LL-.05, 0, 0], "rotate": [0, 0, 90]},
           tube("loose_end", [(-LL, .9, .2, .2), (-LL-.7, 1.6, .5, .18), (-LL-1.5, 1.3, 1.1, .15)], STRING)]
    for i in range(6):
        a = math.radians(60*i+15)
        tie.append(sub(tube(f"gather{i}", [(-LL+1.6, 2.5*math.cos(a), 2.5*math.sin(a), .03), (-LL+.3, 1.15*math.cos(a), 1.15*math.sin(a), .2)], CREASE), blend=.2))
    yaw = -52
    lg = grp("log_lie", log+tie, at=R((5.0, floor+LR-.08, -.6)), rotate=[0, yaw, 0])
    # slices fanned in an arc, each resting on the one before
    slices = []
    path = [(-9.6, -5.0), (-9.9, -.9), (-8.2, 3.0), (-5.2, 6.0), (-1.3, 7.8), (2.9, 8.2), (6.8, 6.9)]
    SR_ = 3.6
    for i, (x, z) in enumerate(path):
        nx, nz = path[min(i+1, len(path)-1)] if i < len(path)-1 else path[i]
        px, pz = path[max(0, i-1)]
        d = unit(V(nx-px, 0, nz-pz))
        lift = 0 if i == 0 else 7.2
        axis_ = np.cross(V(0, 1, 0), d)
        # tipped so the later edge is raised over the earlier slice
        a = math.radians(lift); M0 = basis(d, axis_)
        up = unit(V(0, 1, 0)*math.cos(a)+d*math.sin(a)); fw = unit(np.cross(axis_, up))
        M = np.column_stack([np.cross(up, fw), up, fw])
        y = floor+.28+(SR_*math.sin(a) if i else 0)
        c = V(x, y, z)
        sl = grp(f"slice{i}", [cyl("rim", [0, 0, 0], SR_, .55, CASE, round=.25), cyl("cut", [0, .02, 0], SR_-.28, .56, MEAT if i % 2 else MEAT2, round=.1)], at=R(c), rotate=euler(M))
        slices.append(sl)
        slices.append(speckle(f"slice_fat{i}", c+up*.3, M, SR_-.28, 23, (.3, .8)))
    about = "A round grooved wooden board with a thick salami log, wrinkled casing, gathered and tied at the far end, its cut face flecked with irregular pieces of fat, and seven slices fanned round the front."
    return about, tags("salami"), [lay("Meat", [lg]+slices, .5), lay("Wood", board, .65)]

if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIRS[name] / "candidates" / (CAND[name]+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, default=float), encoding="utf-8")
        print(name, path.stem, count(layers), "shapes")
