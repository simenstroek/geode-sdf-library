"""REDO 15: apple, lemon, orange, peach, cherries, watermelon, bell pepper, potato, coconut, egg, pie, cooked meat.
Usage: python tools/designs/redo15.py [name ...]   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer. Colour areas are inlaid skins: the body's own surface, a hair proud, where irregular blobs pass through it."""
import copy, json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L
from he01 import R, euler, curve, rot, Field as _Field
from people import basis, unit, V, spl

class Field(_Field):
    """he01's Field, with lathes, in cm."""
    def hit(s, o, d):
        t = 0
        for _ in range(600):
            e = s(o+d*t)
            if e < .004: break
            t += max(e*.6, .004)
            if t > 60: raise ValueError(f"ray misses: {o} {d}")
        p = o+d*t; g = np.array([s(p+v)-s(p-v) for v in np.eye(3)*.02]); return p, g/np.linalg.norm(g)
    def one(s, x, p):
        if x.get("brush") != "lathe": return super().one(x, p)
        q = p-np.array(x["at"])
        if "rotate" in x: q = rot(x["rotate"]).T @ q
        c = s.c.get(id(x))
        if c is None: c = s.c[id(x)] = curve([(r, h, 0) for r, h in x["profile"]], 16)[:, :2]
        P = np.array([math.hypot(q[0], q[2]), q[1]])
        a = np.vstack([[0, c[0, 1]], c]); b = np.vstack([c, [0, c[-1, 1]]]); d = b-a
        t = np.clip(((P-a)*d).sum(1)/np.maximum((d*d).sum(1), 1e-12), 0, 1)
        dist = float(np.linalg.norm(a+d*t[:, None]-P, axis=1).min())
        inside = c[0, 1] <= P[1] <= c[-1, 1] and P[0] <= np.interp(P[1], c[:, 1], c[:, 0])
        return -dist if inside else dist

OUT = {}
CAND = dict(apple="c02", lemon="c03", orange="c02", peach="c02", cherries="c02", watermelon="c03", bell_pepper="c02", potato="c02", coconut="c03", egg="c03", pie="c02", cooked_meat="c02")
def piece(f): OUT[f.__name__] = f; return f
def lay(n, shapes, rough, metal=0, y=0.0): return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough, metal)
def el(n, at, d, c, **k): return ball(n, R(at), R(d), c, **k)
def sub(x, **k): return {**x, "mode": "sub", **k}
def tube(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)

def inflate(shapes, d, c):
    """The same solid, d larger all round, in colour c."""
    out = []
    for x in shapes:
        y = copy.deepcopy(x); e = -d if y.get("mode") == "sub" else d
        y["color"] = c
        if "children" in y: y["children"] = inflate(y["children"], e, c); y.pop("color")
        elif "points" in y: y["points"] = [[*p[:3], round(max(.01, p[3]+e), 4)] for p in y["points"]]
        elif y.get("brush") == "lathe":
            pr = [[round(r+e if r > 0 else 0, 4), h] for r, h in y["profile"]]
            pr[0] = [pr[0][0], round(pr[0][1]-e, 4)]; pr[-1] = [pr[-1][0], round(pr[-1][1]+e, 4)]; y["profile"] = pr
        else: y["size"] = [round(max(.001, s+2*e), 4) for s in y["size"]]
        out.append(y)
    return out

def inlay(n, body, spots, c, rise, soft=.15):
    """Colour area: body's surface, `rise` proud, inside the union of `spots`."""
    sp = [{**s, "color": c, "blend": soft if i else 0} for i, s in enumerate(spots)]
    return grp(n, [grp("spots", sp), grp("skin", inflate(body, round(rise*.3, 4), c), mode="intersect")])

def pinterp(prof, h):
    """Radius of a lathe profile [(r, h)] at height h."""
    c = curve([(r, y, 0) for r, y in prof], 16)
    return float(np.interp(h, c[:, 1], c[:, 0]))

def lathe_y(n, prof, c, **k):
    """Lathe from [(r, y)] given in absolute heights."""
    mid = (prof[0][1]+prof[-1][1])/2
    return lathe(n, [0, round(mid, 4), 0], [[round(r, 4), round(y-mid, 4)] for r, y in prof], c, **k)

def cloud(rng, centre, n, spread, size, c="#000000"):
    """An irregular blot: n balls scattered round centre."""
    centre = V(centre)
    return [el(f"blot{i}", centre+V(*[rng.uniform(-s, s) for s in spread]), [size*rng.uniform(.6, 1.4) for _ in range(3)], c) for i in range(n)]

def feather(rng, prof, az, y, sa, sy, n, size, yc=0.0):
    """A soft-edged patch on a lathe fruit: a few blots at the middle, then ever smaller dots scattered outward (az, sa in degrees)."""
    out = []
    for i in range(n):
        core = i < n//5
        g = .35 if core else 1.0
        a = math.radians(az+rng.gauss(0, sa*g)); h = y+rng.gauss(0, sy*g); h = min(max(h, prof[0][1]+.25), prof[-1][1]-.2)
        r = pinterp(prof, h); d = size*(rng.uniform(1.7, 2.4) if core else rng.uniform(.3, .75))
        out.append(el(f"dot{i}", (r*math.sin(a), h, r*math.cos(a)), (d, d*rng.uniform(1.0, 1.7), d), "#000000"))
    return out

def leaf(n, at, yaw, pitch, roll, Ln, w, c, vein, sag=.08, fold=17, t=.24):
    """A leaf from `at` along +x (before yaw): two halves folded at a raised midrib, curled along its length, almond outline, side veins."""
    Rc = Ln*Ln/(8*sag*Ln)
    yy = lambda x: Rc-math.sqrt(Rc*Rc-(x-Ln/2)**2) - (Rc-math.sqrt(Rc*Rc-(Ln/2)**2))   # 0 at both ends, hollow up
    a = Ln*.47; R2 = (a*a+w*w)/(2*w); cx = Ln*.52
    shell = [cyl("o", [Ln/2, Rc+yy(Ln/2), 0], Rc+t/2, 4*w, c, axis="z"), cyl("i", [Ln/2, Rc+yy(Ln/2), 0], Rc-t/2, 5*w, c, axis="z", mode="sub"),
             box("low", [Ln/2, -1, 0], [Ln*1.4, 4, 4*w], c, mode="intersect")]
    outline = grp("outline", [cyl("arc_a", [cx, 0, -(R2-w)], R2, 9, c), cyl("arc_b", [cx, 0, R2-w], R2, 9, c, mode="intersect")], mode="intersect")
    half = [grp("blade", shell+[outline])]
    for i, (x0, l) in enumerate(((.16, .78), (.30, .88), (.45, .86), (.60, .7), (.74, .45))):
        x = Ln*x0; z1 = w*l*.82; x1 = x+Ln*.16
        half.append(tube(f"vein{i}", [(x, yy(x)+t*.42, .05, .06), ((x+x1)/2+.05, yy((x+x1)/2)+t*.42, z1*.55, .05), (x1+.05, yy(x1)+t*.38, z1, .035)], vein))
    body = grp("halves", [grp("half", half, rotate=[-fold, 0, 0])], mirror="z")
    rib = tube("midrib", [(x, yy(x)+t*.3, 0, r) for x, r in ((0, .17), (Ln*.25, .15), (Ln*.5, .12), (Ln*.75, .09), (Ln*.97, .045))], vein, .08)
    stem = tube("leaf_stalk", [(-.55, -.12, 0, .17), (0, yy(0)+.02, 0, .17), (Ln*.12, yy(Ln*.12), 0, .14)], vein)
    return grp(n, [grp("tilt", [body, rib, stem], rotate=[roll, 0, pitch])], at=R(at), rotate=[0, yaw, 0])

def tags(is_, aka, layers):
    return {"schema": 1, "is": is_, "aka": aka, "mount": "ground", "layers": layers, "setting": ["kitchen"]}


# ================================================================ apple
@piece
def apple():
    RED, RED2, DEEP, ORA, YEL, PALE = "#d51f2c", "#e2382e", "#b81628", "#ee6a36", "#eec34e", "#f7da78"
    prof = [(0, .2), (1.25, .24), (2.25, .42), (3.05, 1.2), (3.65, 2.4), (4.02, 3.7), (4.18, 4.9), (4.0, 6.0), (3.45, 6.95), (2.55, 7.6), (1.35, 7.85), (0, 7.95)]
    body = [lathe_y("body", prof, RED),
            el("cheek", (-.25, 4.8, .15), (8.2, 5.6, 7.9), RED, blend=.6), el("shoulder", (.85, 5.75, -.35), (5.7, 3.9, 5.9), RED, blend=.8)]
    for i in range(5):
        a = math.radians(72*i+20); r = 1.55
        body.append(el(f"bump{i}", (r*math.sin(a), 1.12+(i % 2)*.08, r*math.cos(a)), (2.3, 2.1, 2.3), RED, blend=.55))
    body += [sub(lathe_y("cavity", [(0, 6.5), (.35, 6.62), (.75, 7.05), (1.45, 7.65), (2.5, 8.25), (3.2, 9.4)], RED), blend=.75),
             sub(el("calyx_pit", (0, -.05, 0), (1.9, 1.5, 1.9), "#c9822f"), blend=.45)]
    rng = random.Random(4)
    deep = feather(rng, prof, 150, 3.6, 32, 1.1, 40, .9)+feather(rng, prof, -105, 3.0, 26, .9, 30, .85)
    light = feather(rng, prof, 40, 4.6, 24, 1.0, 34, .75)
    ora = feather(rng, prof, 55, 5.6, 16, .75, 36, .55)
    yel = feather(rng, prof, 60, 5.9, 8, .4, 20, .4)
    crown, streak = [], []
    for i in range(26):
        a = math.radians(i*13.85+rng.uniform(-5, 5)); ln = rng.uniform(.9, 3.6)
        pts = []
        for j in range(4):
            y = 7.75-j*ln/3; r = pinterp(prof, min(y, 7.8)) if j else 1.0
            aa = a+rng.uniform(-.04, .04)
            pts.append((r*math.sin(aa), y, r*math.cos(aa), (.2, .15, .09, .02)[j]))
        streak.append(tube(f"streak{i}", pts, ORA))
    for i in range(11):
        a = math.radians(i*32.7+rng.uniform(-8, 8))
        crown.append(el(f"crown{i}", (.95*math.sin(a), 7.55, .95*math.cos(a)), (.9*rng.uniform(.8, 1.3), 1.5, .9), YEL))
    freck = []
    for i in range(34):
        h = rng.uniform(1.6, 6.6); a = rng.uniform(0, 2*math.pi); r = pinterp(prof, h)
        freck.append(el(f"speck{i}", (r*math.sin(a), h, r*math.cos(a)), (rng.uniform(.13, .22),)*3, "#000000"))
    fruit = body+[inlay("deep", body, deep, DEEP, .008), inlay("light", body, light, RED2, .012), inlay("streaks", body, streak, "#e8603a", .018, 0),
                  inlay("orange", body, ora, ORA, .022, .1), inlay("yellow", body, yel, YEL, .028, .1), inlay("specks", body, freck, "#f29a55", .03, 0), inlay("crown", body, crown, "#e9bc52", .034, .12)]
    stalk = [tube("stalk", [(0, 6.3, 0, .24), (.03, 7.4, 0, .2), (.28, 8.55, .02, .2), (.72, 9.3, .05, .23)], "#6e4a22"),
             el("knob", (.76, 9.36, .05), (.55, .42, .55), "#8a6431", blend=.08)]
    lf = [leaf("leaf", (.06, 7.9, .02), 188, 20, 22, 4.3, 1.35, "#3d9a35", "#8fc75a")]
    return "Apple: broad shoulders, a deep stalk dimple, five soft bumps round the blossom end, red skin with a yellow and orange patch and streaks from the stalk, curved woody stalk and a folded leaf.", \
        tags("apple", ["red apple", "fruit"], {"Fruit": {"material": "fruit"}, "Wood_stem": {"material": "wood"}, "Leaf": {"material": "leaf"}}), \
        [lay("Fruit", fruit, .28), lay("Wood_stem", stalk, .8), lay("Leaf", lf, .55)]


# ================================================================ lemon
@piece
def lemon():
    Y, Y2 = "#ffe41f", "#ffdc14"
    prof = [(0, -4.35), (.8, -4.3), (1.65, -4.0), (2.45, -3.35), (2.98, -2.3), (3.22, -.8), (3.2, .5), (2.92, 1.75), (2.35, 2.8), (1.6, 3.55), (1.02, 3.95), (.66, 4.25), (.4, 4.4), (0, 4.48)]
    H = 3.22
    lying = lambda n, pr, c, **k: {**lathe(n, [0, H, round((pr[0][1]+pr[-1][1])/2, 4)], [[r, round(h-(pr[0][1]+pr[-1][1])/2, 4)] for r, h in pr], c, rotate=[90, 0, 0]), **k}
    body = [lying("body", prof, Y),
            el("belly", (.12, H-.1, -.55), (6.35, 6.2, 6.6), Y, blend=.5),
            tube("nipple", [(0, H, 3.55, 1.15), (0, H-.02, 4.2, .66), (.04, H-.08, 4.65, .52), (.08, H-.13, 4.92, .36)], Y, .4),
            tube("stem_neck", [(0, H, -3.6, 1.2), (0, H+.03, -4.4, .72)], Y, .45)]
    # a few broad shallow dents, no pits
    for i, (az, el_, z) in enumerate(((40, 30, .9), (-75, 5, -1.2), (150, 45, .3), (-20, -40, -.6), (100, -15, 1.6))):
        a, e = math.radians(az), math.radians(el_); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)*.0)
        d = unit(d); r = pinterp(prof, z)
        body.append(sub(el(f"dent{i}", V(0, H, z)+d*(r+2.93), (6, 6, 6), Y), blend=.45))
    rng = random.Random(9)
    warm = cloud(rng, (-2.2, H-1.4, -1.0), 7, (.8, .7, 1.6), 2.2)+cloud(rng, (1.6, H-2.3, 1.2), 5, (.8, .5, 1.0), 1.8)
    fruit = body+[inlay("warm", body, warm, Y2, .008), inlay("tip_brown", body, [el("t", (.09, H-.14, 5.22), (.62, .62, .5), "#000000")], "#a9852a", .02),
                  inlay("stem_green", body, cloud(rng, (0, H, -4.55), 6, (.55, .55, .12), 1.0), "#b7c420", .014)]
    stem = [cyl("button", [0, H+.03, -4.55], .42, .42, "#6f9a2a", axis="z", round=.35),
            tube("stub", [(0, H+.03, -4.5, .27), (.02, H+.12, -4.95, .23), (.1, H+.28, -5.3, .25)], "#5d8424", .1)]
    for i in range(5):
        a = math.radians(72*i+10)
        stem.append(tube(f"sepal{i}", [(0, H+.03, -4.5, .2), (.55*math.cos(a), H+.03+.55*math.sin(a), -4.34, .09)], "#7ea62e", .08))
    return "Lemon lying on its side: a full oval with a soft neck to a clear nipple, smooth bright skin with a few broad shallow dents, green stalk button with sepals at the other end.", \
        tags("lemon", ["citrus", "fruit"], {"Fruit": {"material": "fruit"}, "Wood_stem": {"material": "wood"}}), \
        [lay("Fruit", fruit, .34), lay("Wood_stem", stem, .7)]


# ================================================================ orange
@piece
def orange():
    O, O2, O3, OL = "#ff8c0a", "#fc8507", "#ff920f", "#ffaf34"
    prof = [(0, .06), (1.3, .2), (2.3, .6), (3.05, 1.27), (3.67, 2.2), (3.98, 3.0), (4.08, 3.85), (3.95, 4.85), (3.52, 5.82), (2.72, 6.7), (1.75, 7.32), (.8, 7.62), (0, 7.68)]
    body = [lathe_y("body", prof, O), el("side", (.3, 3.65, .2), (7.9, 6.9, 7.9), O, blend=.5), el("side2", (-.35, 4.1, -.3), (7.7, 6.4, 7.6), O, blend=.6)]
    rng = random.Random(12)
    for i in range(7):
        az, e = math.radians(i*51+17), math.radians((-5, 15, 40, -5, 25, 30, 5)[i]); d = V(math.sin(az)*math.cos(e), math.sin(e), math.cos(az)*math.cos(e))
        body.append(sub(el(f"soft{i}", V(0, 3.75, 0)+d*(4.07+3.42), (6.9, 6.9, 6.9), O), blend=.4))
    body.append(sub(el("scar_dip", (0, 8.3, 0), (2.4, 1.7, 2.4), O), blend=.5))
    for i in range(8):
        a = math.radians(45*i+rng.uniform(-9, 9)); r1 = rng.uniform(1.5, 2.2)
        body.append(sub(tube(f"pucker{i}", [(.45*math.sin(a), 7.55, .45*math.cos(a), .15), (1.0*math.sin(a), 7.75, 1.0*math.cos(a), .12), (r1*math.sin(a), 7.62-(r1-1)*.32, r1*math.cos(a), .03)], O2), blend=.22))
    deep = feather(rng, prof, 160, 2.6, 35, 1.0, 45, .8)+feather(rng, prof, -90, 4.4, 22, .9, 30, .7)
    light = feather(rng, prof, 20, 4.8, 28, .9, 45, .75)
    fruit = body+[inlay("deep", body, deep, O2, .008), inlay("light", body, light, O3, .014),
                  inlay("scar", body, cloud(rng, (0, 7.55, 0), 6, (.3, .1, .3), .85), OL, .02)]
    cap = [cyl("button", [0, 7.34, 0], .34, .34, "#8a8a2c", round=.3)]
    for i in range(5):
        a = math.radians(72*i+8)
        cap.append(tube(f"sepal{i}", [(0, 7.42, 0, .19), (.42*math.sin(a), 7.47, .42*math.cos(a), .15), (.85*math.sin(a), 7.55, .85*math.cos(a), .05)], "#567a22", .08))
    cap.append(tube("stub", [(0, 7.35, 0, .2), (.05, 7.85, .02, .17), (.2, 8.15, .05, .19)], "#6d7a2a", .08))
    cap.append(leaf("leaf", (.12, 7.95, .03), 25, 4, -24, 4.0, 1.3, "#2f8a30", "#86bd52"))
    return "Orange: nearly round, a little flattened, very soft unevenness, a puckered star-shaped stalk scar with sepals and one folded leaf.", \
        tags("orange", ["tangerine", "mandarin", "fruit"], {"Fruit": {"material": "fruit"}, "Leaf": {"material": "leaf"}}), \
        [lay("Fruit", fruit, .45), lay("Leaf", cap, .6)]


# ================================================================ peach
@piece
def peach():
    BASE, APR, ROSE, RED, DEEP, YEL = "#ffab4a", "#fb9248", "#f37745", "#e0483c", "#c93236", "#ffc253"
    prof = [(0, .2), (1.2, .34), (2.3, .85), (3.15, 1.7), (3.75, 2.75), (3.99, 3.75), (3.88, 4.85), (3.35, 5.95), (2.4, 6.8), (1.2, 7.18), (0, 7.28)]
    body = [lathe_y("body", prof, BASE),
            el("half_r", (.5, 3.85, .05), (7.55, 6.75, 7.55), BASE, blend=.35), el("half_l", (-.55, 3.65, -.1), (7.0, 6.4, 7.2), BASE, blend=.35),
            tube("point", [(0, 1.0, 1.1, 1.0), (.02, .55, 1.55, .5), (.04, .3, 1.9, .14)], BASE, .7)]
    # surface of the fruit, to lay the crease on
    F = Field(body)
    def on(az, e, lift=0.0, c=(0, 3.7, 0)):
        a, b = math.radians(az), math.radians(e); d = V(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b))
        p, nr = F.hit(V(c)+d*9, -d); return p+d*lift
    crease = [(*on(az, e, lift), r) for az, e, lift, r in ((0, 88, -.1, .25), (1, 68, .05, .5), (5, 46, .18, .62), (8, 22, .2, .66), (8, -4, .26, .62), (5, -30, .3, .55), (2, -55, .26, .4), (0, -70, .1, .1))]
    body += [sub(tube("crease", crease, BASE), blend=.6),
             sub(lathe_y("cavity", [(0, 6.05), (.4, 6.2), (.8, 6.6), (1.3, 7.1), (2.1, 7.8), (2.6, 8.8)], "#e58a3c"), blend=.6)]
    rng = random.Random(21)
    apr = feather(rng, prof, 50, 4.2, 38, 1.5, 55, 1.15)+feather(rng, prof, -68, 3.9, 24, 1.4, 35, 1.0)+feather(rng, prof, 170, 4.8, 30, 1.0, 30, .95)
    rose = feather(rng, prof, 52, 4.5, 24, 1.2, 55, .85)+feather(rng, prof, -76, 4.2, 15, .9, 24, .7)+feather(rng, prof, 172, 5.4, 20, .7, 20, .65)
    red = feather(rng, prof, 54, 4.7, 17, 1.1, 75, .75)+feather(rng, prof, -80, 4.6, 9, .8, 30, .55)
    deep = feather(rng, prof, 60, 5.1, 10, .8, 45, .55)
    strokes = []
    for i, az in enumerate((14, 25, 34, 43, 52, 63, 74, 86, -48, -62, -76, 140, 165, 188)):
        h0 = rng.uniform(5.8, 6.9); h1 = h0-rng.uniform(1.6, 3.8); a = math.radians(az)
        pts = []
        for t, r in ((0, .03), (.33, .13), (.66, .1), (1, .02)):
            h = h0+(h1-h0)*t; q = pinterp(prof, h); aa = a+rng.uniform(-.03, .03)
            pts.append((q*math.sin(aa), h, q*math.cos(aa), r))
        strokes.append(tube(f"stroke{i}", pts, RED))
    yel = [tube("glow", [(*on(-9, 70), .4), (*on(-13, 30), .55), (*on(-12, -20), .35), (*on(-6, -55), .1)], YEL)]+feather(rng, prof, -22, 5.2, 10, .8, 25, .5)+feather(rng, prof, 150, 2.4, 25, .7, 25, .7)
    fruit = body+[inlay("apricot", body, apr, APR, .006), inlay("rose", body, rose, ROSE, .012, .1), inlay("red", body, red, RED, .018, .1), inlay("deep", body, deep, DEEP, .024, .1),
                  inlay("strokes", body, strokes, "#e35041", .027, 0)]
    stalk = [tube("stalk", [(0, 5.7, 0, .28), (.0, 6.6, 0, .23), (-.2, 7.35, .02, .25)], "#6e4a22"), el("knob", (-.22, 7.4, .02), (.6, .45, .6), "#8d6a34", blend=.08)]
    lf = [leaf("leaf", (-.08, 7.05, .02), 8, 9, -26, 4.3, 1.3, "#3f9233", "#92c55c")]
    return "Peach: two unequal cheeks and a soft deep crease from the stalk to a small point, velvet skin shading from gold through rose to a red cheek, short stalk and a folded leaf.", \
        tags("peach", ["nectarine", "fruit"], {"Fruit": {"material": "fruit"}, "Wood_stem": {"material": "wood"}, "Leaf": {"material": "leaf"}}), \
        [lay("Fruit", fruit, .75), lay("Wood_stem", stalk, .8), lay("Leaf", lf, .55)]


# ================================================================ cherries
@piece
def cherries():
    C1, C2, G, G2 = "#b80a24", "#960620", "#7a9a32", "#5f7f26"
    def cherry(n, at, s, tilt, c, hi, seed):
        prof = [(0, -1.05), (.4, -.99), (.73, -.84), (.98, -.56), (1.15, -.18), (1.19, .22), (1.06, .65), (.78, .94), (.38, 1.05), (0, 1.07)]
        body = [lathe_y("body", [(r*s, y*s) for r, y in prof], c), el("cheek", (.1*s, .05*s, .06*s), (2.34*s, 2.02*s, 2.22*s), c, blend=.2),
                sub(el("dimple", (0, 1.27*s, 0), (.95*s, .85*s, .95*s), c), blend=.28),
                sub(tube("suture", [(0, 1.0*s, .55*s, .07*s), (.03*s, .45*s, 1.32*s, .08*s), (.02*s, -.45*s, 1.32*s, .07*s), (0, -1.0*s, .62*s, .03*s)], c), blend=.2)]
        rng = random.Random(seed)
        dk = cloud(rng, (-.7*s, -.6*s, -.5*s), 9, (.55*s, .55*s, .7*s), .75*s)
        lt = cloud(rng, (.78*s, .05*s, .78*s), 7, (.3*s, .4*s, .3*s), .38*s)
        body += [inlay("dark", body, dk, "#850620", .006, .1), inlay("bright", body, lt, hi, .01, .1)]
        return grp(n, body, at=R(at), rotate=tilt)
    a, sa, ta = V(-1.45, 1.25, .25), 1.14, [6, -20, 9]
    b, sb, tb = V(1.3, 1.55, -.25), 1.02, [-5, 40, -13]
    pa = a+rot(ta) @ V(0, .72*sa, 0); pb = b+rot(tb) @ V(0, .72*sb, 0)
    fruit = [cherry("left", a, sa, ta, C1, "#c80f28", 3), cherry("right", b, sb, tb, C2, "#a70a24", 5)]
    J = V(.18, 6.3, 0)
    stalk = [tube("stalk_l", [(*pa, .2), (-1.55, 2.95, .25, .17), (-1.1, 4.7, .15, .17), (-.25, 5.95, .03, .19), (*J, .25)], G),
             tube("stalk_r", [(*pb, .2), (1.02, 3.3, -.3, .17), (.95, 4.75, -.2, .17), (.55, 5.8, -.05, .2), (*J, .25)], G2),
             tube("joint", [(*J, .34), (.17, 6.72, -.02, .27), (.1, 7.05, -.03, .3)], "#8a6a30", .15),
             el("cap", (.1, 7.1, -.03), (.66, .34, .66), "#a9873f", blend=.06),
             el("seat_l", pa, (.6, .34, .6), G2, rotate=ta), el("seat_r", pb, (.56, .32, .56), G2, rotate=tb)]
    lf = [leaf("leaf", (.35, 6.4, -.05), -8, -14, 42, 3.9, 1.25, "#3b8c30", "#8abf54", sag=.1)]
    return "A pair of cherries, unlike in size and lean, each with a stalk dimple and a faint seam, on two bowed stalks joined at a woody knot with one leaf.", \
        tags("cherries", ["cherry", "pair of cherries", "fruit"], {"Fruit": {"material": "fruit"}, "Wood_stem": {"material": "wood"}, "Leaf": {"material": "leaf"}}), \
        [lay("Fruit", fruit, .12), lay("Wood_stem", stalk, .65), lay("Leaf", lf, .55)]


# ================================================================ watermelon
@piece
def watermelon():
    G, G2, DK, DK2, PALE = "#74b843", "#4f9433", "#1d5522", "#2b6a2b", "#e9d97c"
    prof = [(0, -18.4), (3.6, -18.15), (7.6, -16.7), (10.9, -13.6), (13.0, -8.5), (13.75, -2), (13.65, 3), (12.8, 9), (10.6, 13.9), (7.3, 16.9), (3.5, 18.25), (0, 18.5)]
    H = 13.45
    def body_of(c):
        mid = .05
        return [{**lathe("body", [0, H, mid], [[r, round(h-mid, 4)] for r, h in prof], c, rotate=[90, 0, 0])},
                el("full", (.25, H-.05, -2.5), (27.3, 26.9, 29), c, blend=1.5), box("seat", [0, -6, 0], [60, 12.5, 80], c, mode="sub", blend=1.6)]
    body = body_of(G)
    rng = random.Random(31)
    def P(phi, z, r=None):
        r = pinterp(prof, z) if r is None else r
        return (r*math.cos(phi), H+r*math.sin(phi), z)
    stripes, thin = [], []
    n = 10
    for i in range(n):
        phi0 = 2*math.pi*(i+.3)/n+rng.uniform(-.08, .08)
        zs = np.linspace(-18.0, 18.1, 17); pts = []; prev = 0
        for j, z in enumerate(zs):
            t = z/18.3; w = max(.12, (1-t*t)**.8)
            prev = (1 if j % 2 else -1)*rng.uniform(.3, 1.0)
            phi = phi0+prev*.055
            pts.append((*P(phi, z), 1.28*w*rng.uniform(.72, 1.28)))
        stripes.append(tube(f"stripe{i}", pts, DK))
        for j in range(3, 14, 2):
            if rng.random() < .8:
                p = pts[j]; phi = math.atan2(p[1]-H, p[0]); s = rng.choice((-1, 1))*rng.uniform(.09, .14); z = p[2]+rng.uniform(-1.2, 1.2)
                stripes.append(tube(f"spur{i}_{j}", [(*P(phi+s*.4, p[2]), p[3]*.5), (*P(phi+s, z), p[3]*.28)], DK))
        phi1 = phi0+math.pi/n; q = []
        for j, z in enumerate(np.linspace(-16.5, 16.5, 14)):
            q.append((*P(phi1+(1 if j % 2 else -1)*rng.uniform(.01, .05), z), rng.uniform(.12, .46)*(1-(z/19)**2)))
        thin.append(tube(f"thin{i}", q, DK2))
    spot = cloud(rng, (1.5, .4, 2.0), 9, (2.6, .2, 4.0), 5.2)
    cap = cloud(rng, (0, H, 18.4), 6, (.9, .9, .2), 2.2)
    rind = body+[inlay("thin_lines", body, thin, G2, .03, .2), inlay("stripes", body, stripes, DK, .05, .5), inlay("pale_spot", body, spot, PALE, .075, .8),
                 inlay("stem_end", body, cap, DK2, .09, .4),
                 sub(el("flesh_room", (0, H, 0), (23.6, 23.4, 33), G))]
    flesh = [el("flesh", (0, H, 0), (23.8, 23.6, 33.2), "#f2435a")]
    zc = 18.5
    stem = [cyl("pad", [0, H, zc-.05], 1.25, .6, "#9a8a45", axis="z", round=.45),
            tube("curl", [(0, H, zc, .75), (.1, H+.45, zc+1.1, .48), (.8, H+1.7, zc+1.55, .4), (2.0, H+2.2, zc+1.0, .36), (2.6, H+1.3, zc+.8, .3),
                          (2.0, H+.65, zc+1.35, .25), (1.45, H+1.1, zc+1.75, .17)], "#a8884a", .2)]
    return "Whole watermelon: a long oval resting on its pale belly spot, ten dark ragged stripes narrowing to both ends with thin lines between, a curled dry stalk.", \
        tags("watermelon", ["water melon", "melon", "fruit"], {"Fruit_rind": {"material": "fruit"}, "Fruit_flesh": {"material": "fruit"}, "Wood_stem": {"material": "wood"}}), \
        [lay("Fruit_rind", rind, .32), lay("Fruit_flesh", flesh, .5), lay("Wood_stem", stem, .8)]


# ================================================================ bell pepper
@piece
def bell_pepper():
    RED, HI, DK = "#e1151b", "#ee2a22", "#b80c18"
    prof = [(0, .1), (.9, .3), (1.6, 1.05), (2.05, 2.3), (2.4, 4.0), (2.75, 6.0), (2.85, 7.5), (2.6, 8.75), (1.95, 9.6), (1.0, 10.05), (0, 10.15)]
    body = [el("heart", (0, 5.6, 0), (4.6, 7.6, 4.6), RED)]
    # four unlike lobes: (azimuth, distance, width scale, height scale, lean)
    for i, (az, d, sw, sh, lean) in enumerate(((4, 2.25, 1.02, 1.0, 6), (92, 2.35, .93, .96, 5), (186, 2.15, 1.0, 1.02, 7), (273, 2.3, .96, .93, 4))):
        a = math.radians(az)
        pr = [(r*sw, y*sh) for r, y in prof]
        body.append(grp(f"lobe{i}", [grp("lean", [lathe_y("flesh", pr, RED)], rotate=[lean, 0, 0])], at=R((d*math.sin(a), (1-sh)*4, d*math.cos(a))), rotate=[0, az, 0], blend=.28))
    body += [sub(el("crown", (0, 11.2, 0), (4.0, 3.2, 4.0), RED), blend=.9), sub(el("foot", (0, -.45, 0), (2.2, 2.4, 2.2), RED), blend=.5)]
    rng = random.Random(8)
    dk = cloud(rng, (-2.6, 2.4, -2.2), 8, (1.4, 1.2, 1.4), 2.4)
    hi = cloud(rng, (1.8, 7.8, 4.2), 5, (.9, .8, .6), 1.7)+cloud(rng, (4.4, 7.0, -1.0), 4, (.5, .9, .8), 1.5)
    fruit = body+[inlay("deep", body, dk, DK, .008, .3), inlay("bright", body, hi, HI, .012, .3)]
    G, G2, G3 = "#4f9a24", "#3d7f1c", "#a9c25a"
    stem = [el("cushion", (0, 9.3, 0), (3.2, 1.3, 3.2), G2),
            tube("stalk", [(0, 9.0, 0, 1.0), (0, 9.9, 0, .68), (.1, 11.1, 0, .53), (.55, 12.15, .05, .5), (1.35, 12.7, .12, .55)], G, .35),
            sub(box("cut", [2.23, 13.0, .15], [1.2, 2.2, 2.2], G3, rotate=[0, 0, 24]))]
    for i in range(6):
        a = math.radians(60*i+14); s, c = math.sin(a), math.cos(a); r = (2.45, 2.2, 2.55)[i % 3]
        stem.append(tube(f"star{i}", [(.5*s, 9.8, .5*c, .52), (1.35*s, 9.55, 1.35*c, .34), (r*s, 9.62, r*c, .12)], G2, .3))
        stem.append(tube(f"ridge{i}", [(.9*s, 9.8, .9*c, .2), (.55*s+.0, 10.5, .55*c, .11), (.46*s+.15, 11.3, .46*c, .08)], G, .15))
    return "Bell pepper: four unlike lobes with deep soft valleys, shoulders puckered round a sunken crown, a thick bent stalk with a star-shaped calyx.", \
        tags("bell_pepper", ["pepper", "capsicum", "sweet pepper", "paprika"], {"Vegetable": {"material": "vegetable"}, "Vegetable_stalk": {"material": "vegetable"}}), \
        [lay("Vegetable", fruit, .18), lay("Vegetable_stalk", stem, .55)]


# ================================================================ potato
@piece
def potato():
    SK, SK2, SK3, EYE, EYE2 = "#d2a45c", "#c4954f", "#d6aa62", "#8a6030", "#80592c"
    body = [el("main", (0, 3.55, 0), (11.4, 6.9, 7.2), SK),
            el("fat_end", (-2.2, 3.7, .25), (7.4, 7.2, 7.4), SK, blend=.9),
            el("thin_end", (3.3, 3.45, -.45), (5.8, 5.4, 5.8), SK, blend=.9),
            el("hump", (1.0, 4.9, -.5), (4.6, 3.6, 4.6), SK, blend=1.2),
            el("jaw", (-.6, 2.7, 1.5), (5.4, 3.9, 4.6), SK, blend=1.0),
            el("nose", (5.1, 3.65, -.2), (2.5, 2.6, 2.8), SK, blend=.9),
            el("knee", (-3.9, 4.9, -1.0), (3.2, 2.8, 3.2), SK, blend=1.1),
            sub(el("waist", (1.7, 7.9, 1.5), (4.5, 2.2, 4.5), SK), blend=1.0),
            sub(el("flat", (-1.0, -2.2, -.5), (11, 4.8, 9), SK), blend=.7)]
    F = Field(body)
    def on(x, az, e, out=0.0):
        a, b = math.radians(az), math.radians(e); d = V(math.sin(b)*0+0, 0, 0)
        d = V(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b))
        p, nr = F.hit(V(x, 3.6, 0)+d*11, -d); return p+nr*out, nr
    eyes, hollows, marks = [], [], []
    spots = ((-3.6, 15, 25, .9, 20), (-1.2, -20, 40, .75, -15), (1.5, 25, 8, .8, 35), (3.6, -5, 38, .65, -30), (-2.0, 75, 10, .7, 60),
             (2.4, 160, 30, .8, -10), (-3.0, 200, 5, .7, 25), (.3, 10, 68, .7, 80), (4.4, 80, 5, .55, 0), (-4.6, -70, 20, .6, -50))
    for i, (x, az, e, w, spin) in enumerate(spots):
        p, nr = on(x, az, e)
        u = unit(np.cross(nr, (0, 1, 0))); v = np.cross(nr, u); s = math.radians(spin); u, v = u*math.cos(s)+v*math.sin(s), v*math.cos(s)-u*math.sin(s)
        arc = []
        w *= .7
        for t, r in ((-1, .06), (-.5, .22), (0, .29), (.5, .22), (1, .06)):
            q = p+u*(t*w)-v*(t*t*w*.45)
            d = unit(q-V(x, 3.6, 0)); hit, n2 = F.hit(V(x, 3.6, 0)+d*11, -d)
            arc.append((*(hit+n2*(r*.8-.1)), r*.8))
        hollows.append(sub(tube(f"eye{i}", arc, EYE2), blend=.35))
        eyes.append(el(f"bud{i}", p-nr*.02-v*.05, (.34, .34, .34), EYE2))
    body += hollows
    rng = random.Random(17)
    def around(x, az, e, n, sp, size): return cloud(rng, on(x, az, e)[0], n, sp, size)
    dk = around(2.8, 20, 20, 8, (1.2, .9, .9), 1.5)+around(-3.2, 190, 25, 8, (1.3, 1.0, .9), 1.7)+around(-1.0, 40, -20, 6, (1.4, .6, .9), 1.4)
    lt = around(-2.2, -5, 45, 7, (1.6, .8, 1.0), 2.0)+around(1.5, 140, 45, 6, (1.3, .8, .9), 1.8)
    freck = []
    for i in range(46):
        p, _ = on(rng.uniform(-4.6, 4.6), rng.uniform(0, 360), rng.uniform(-25, 75))
        freck.append(el(f"freckle{i}", p, (rng.uniform(.18, .42),)*3, "#000000"))
    fruit = body+[inlay("dark", body, dk, SK2, .008, .2), inlay("light", body, lt, SK3, .012, .2), inlay("freckles", body, freck, "#94682f", .016, 0),
                  inlay("eye_buds", body, eyes, EYE2, .022, 0)]
    return "Potato: a long lumpy tuber, fat at one end, with humps, a hollow and a flat side to lie on, shallow crescent eyes, mottled and freckled skin.", \
        tags("potato", ["potatoes", "spud"], {"Vegetable": {"material": "vegetable"}}), [lay("Vegetable", fruit, .85)]


# ================================================================ coconut
@piece
def coconut():
    HUSK, F1, F2, F3, EYE = "#94592a", "#b07336", "#74431c", "#c99250", "#2e1808"
    # local frame: +y is the end with the three eyes, -y the slightly pointed end
    prof = [(0, -9.5), (.9, -9.25), (2.6, -8.3), (4.7, -6.6), (6.3, -4.1), (7.05, -1.2), (7.0, 1.6), (6.3, 4.3), (4.9, 6.4), (2.9, 7.75), (0, 8.35)]
    body = [lathe_y("shell", prof, HUSK), el("swell", (.3, .2, -.25), (14.1, 14.6, 13.8), HUSK, blend=.8), tube("tip", [(0, -8.0, 0, 1.7), (.1, -9.6, .05, .45)], HUSK, .9)]
    rng = random.Random(41)
    def P(phi, y, lift): r = pinterp(prof, y)+lift; return (r*math.sin(phi), y, r*math.cos(phi))
    ridges = []
    for i in range(46):
        phi = 2*math.pi*i/46+rng.uniform(-.06, .06); c = (F1, F2, F1, F3)[i % 4]
        y0 = rng.uniform(-8.6, -4.5) if i % 3 else -8.8; y1 = rng.uniform(3.0, 7.0) if i % 2 else 6.9
        ys = np.linspace(y0, y1, 6); tw = rng.uniform(-.12, .12); rr = rng.uniform(.24, .4)
        pts = [(*P(phi+tw*(j/5-.5)+rng.uniform(-.035, .035), y, -.14), rr*(.25, .8, 1, .95, .75, .2)[j]) for j, y in enumerate(ys)]
        ridges.append(tube(f"fibre{i}", pts, c, .3))
    body += ridges
    for i in range(90):
        phi = rng.uniform(0, 2*math.pi); y = rng.uniform(-7.5, 6.2); ln = rng.uniform(1.2, 2.8)
        body.append(tube(f"hair{i}", [(*P(phi, y, .02), .09), (*P(phi+rng.uniform(-.06, .06), min(y+ln/2, 7), .12), .13), (*P(phi+rng.uniform(-.1, .1), min(y+ln, 7.4), .0), .05)],
                         (F2, F3, "#c2955a", F2)[i % 4]))
    # the eye end: a bare ring and three eyes set in a triangle
    face = [el(f"pad{i}", (0, 0, 0), (1, 1, 1), HUSK) for i in range(0)]
    eyes3 = []
    for i, (az, r, sz) in enumerate(((0, 2.0, 1.5), (128, 2.05, 1.35), (236, 1.95, 1.3))):
        a = math.radians(az); x, z = r*math.sin(a), r*math.cos(a); yy = 8.35-(r/2.9)**2*.62
        body.append(el(f"eye_rim{i}", (x, yy-.55, z), (sz*1.45, 1.5, sz*1.45), F1, blend=.3))
        body.append(sub(el(f"eye{i}", (x*1.02, yy+.45, z*1.02), (sz, 1.35, sz), EYE), blend=.18))
        eyes3.append(el(f"eye_dark{i}", (x*1.02, yy-.15, z*1.02), (sz*.95, 1.2, sz*.95), EYE))
    for i in range(3):
        a = math.radians(64+120*i)
        body.append(tube(f"suture{i}", [(0, 8.45, 0, .2), (2.6*math.sin(a), 8.0, 2.6*math.cos(a), .3), (*P(a, 6.0, -.02), .26), (*P(a, 2.5, -.12), .1)], F2, .25))
    for i in range(16):
        a = 2*math.pi*(i+rng.uniform(-.3, .3))/16; ln = rng.uniform(1.0, 2.1)
        body.append(tube(f"tuft{i}", [(.7*math.sin(a), -8.8, .7*math.cos(a), .24), (1.3*math.sin(a), -9.3-ln*.35, 1.3*math.cos(a), .14),
                                      ((1.5+ln*.5)*math.sin(a+.2), -9.5-ln*.5, (1.5+ln*.5)*math.cos(a+.2), .08)], (F3, "#c2955a", F1)[i % 3], .1))
    tilt = 64
    t = math.radians(tilt)
    low = min(y*math.cos(t)-(r+.2)*math.sin(t) for r, y in prof)
    fruit = [grp("nut", body+eyes3, at=R((0, -low-.15, 0)), rotate=[tilt, 0, 0])]
    return "Coconut in its brown shell, lying with the three dark eyes up and forward: long soft fibre ridges and loose hairs from pole to pole, three seams, a slightly pointed end with a tuft.", \
        tags("coconut", ["cocoanut", "fruit"], {"Fruit_husk": {"material": "fruit"}}), [lay("Fruit_husk", fruit, .92)]


# ================================================================ egg
@piece
def egg():
    # 4.4 wide, 5.8 high, blunt end down: a short lower half-ellipsoid and a tall upper one, meeting with upright tangents
    c, y0 = "#e2a975", 2.6
    half = lambda n_, h, up: grp(n_, [el("oval", (0, y0, 0), (4.4, 2*h, 4.4), c), box("half", [0, round(y0+(3 if up else -3), 4), 0], [6, 6.02, 6], c, mode="intersect")])
    shell = [half("lower", y0, False), half("upper", 5.8-y0, True)]
    return "A hen's egg standing on its blunt end: a true egg curve, fuller below, warm light brown.", \
        tags("egg", ["eggs", "hen egg", "chicken egg"], {"Food": {"material": "food"}}), [lay("Food", shell, .38)]


# ================================================================ pie
@piece
def pie():
    CR, CR2, CR3, DOUGH, INNER = "#e3a748", "#c9822f", "#f0bf62", "#f4d596", "#edc77e"
    FIL, FIL2, CH, CH2 = "#9c0f23", "#7a0a1c", "#c11a2c", "#8d0b20"
    CER, CER2 = "#eee6d4", "#c9b796"
    # dish
    dish = [lathe_y("bowl", [(0, 0), (9.0, .02), (9.9, .35), (10.8, 1.3), (12.1, 3.1), (12.75, 3.75), (13.0, 4.05)], CER),
            cyl("lip", [0, 4.05, 0], 13.05, .5, CER, round=.9, blend=.15),
            sub(lathe_y("hollow", [(0, .8), (8.6, .82), (9.6, 1.3), (11.3, 3.4), (11.9, 4.4), (12.0, 5.2)], CER)),
            cyl("band", [0, 3.15, 0], 13.4, .14, CER2, mode="seam", blend=.14)]
    def wedge(c, grow=0.0):
        a0, a1 = -27, 25   # the missing slice, about +z
        def half(n, az, sgn):
            a = math.radians(az); nr = V(math.cos(a), 0, -math.sin(a))*sgn
            return box(n, R(nr*(15-grow)+V(math.sin(a), 0, math.cos(a))*10+V(0, 6, 0)), [30, 12, 30], c, rotate=[0, az, 0], mode="add" if n == "a" else "intersect")
        return grp("slice_cut", [half("a", a0, 1), half("b", a1, -1), box("floor", [0, 8.0, 0], [60, 13.6, 60], c, mode="intersect")], mode="sub")
    # crust: bottom and wall of pastry, a thick fluted rim
    crust = [lathe_y("wall", [(0, .8), (8.6, .82), (9.6, 1.3), (11.25, 3.4), (11.75, 4.2)], CR2),
             cyl("well", [0, 5.3, 0], 10.55, 7.4, INNER, mode="sub", round=.12)]
    crust.append(grp("rim", [cyl("o", [0, 4.65, 0], 12.6, 1.5, CR, round=.9), cyl("i", [0, 4.65, 0], 10.5, 3, CR, mode="sub", round=.0)], blend=.15))
    n = 28
    crust.append(grp("flutes", [el("flute", (0, 0, 0), (1.9, 1.75, 2.4), CR, rotate=[0, 36, 0])], at=[0, 4.8, 0], repeat=rad(n, 11.75), blend=.3))
    crust.append(grp("thumbs", [el("thumb", (0, 0, 0), (1.2, 1.1, 1.05), CR2)], at=[0, 5.85, 0], rotate=[0, 180/n, 0], repeat=rad(n, 11.45), mode="sub", blend=.35))
    # lattice: flat strips going over and under, turned 45 degrees
    lat = []
    xs = [-8.5, -5.1, -1.7, 1.7, 5.1, 8.5]
    up, down = 4.82, 4.24
    for turn in (0, 1):
        for i, x in enumerate(xs):
            lim = math.sqrt(max(1, 11.3**2-x*x))
            zs = [-lim]+[z for z in xs if abs(z) < lim-1.0]+[lim]
            pts = [(z, 4.55 if z not in xs else (up if ((i+xs.index(z)) % 2 == 0 if turn == 0 else (xs.index(z)+5-i) % 2 == 1) else down)) for z in zs]
            segs = []
            for k, ((z0, y0), (z1, y1)) in enumerate(zip(pts, pts[1:])):
                ln = math.hypot(z1-z0, y1-y0); ang = math.degrees(math.atan2(y1-y0, z1-z0))
                segs.append(box(f"s{k}", R((x, (y0+y1)/2, (z0+z1)/2)), [1.8, .55, round(ln+.35, 4)], (CR, CR3)[(i+turn) % 2], rotate=[round(-ang, 3), 0, 0], round=.5, blend=.12))
            lat.append(grp(f"strip{turn}_{i}", segs, rotate=[0, 90*turn, 0]))
    crust.append(grp("lattice", [grp("turn", lat, rotate=[0, 45, 0]), cyl("clip", [0, 5, 0], 11.2, 6, CR, mode="intersect")]))
    # sugar-browned spots on the crust
    rng = random.Random(23)
    brown = []
    for i in range(26):
        a = rng.uniform(0, 2*math.pi); r = rng.choice((12.4, 12.1, 11.6, 11.9, 12.6))
        brown.append(el(f"toast{i}", (r*math.sin(a), 5.5 if r > 10 else 4.95, r*math.cos(a)), (rng.uniform(1.0, 2.4), 1.0, rng.uniform(1.0, 2.4)), "#000000"))
    crust.append(inlay("toasted", [x for x in crust if x["name"] in ("rim", "flutes")], brown, "#c07a28", .015, .2))
    crust.append(wedge(DOUGH))
    crust += [box("never", [0, -5, 0], [1, 1, 1], CR, mode="sub")]
    # filling with whole cherries showing between the strips
    fill = [cyl("jam", [0, 2.45, 0], 10.65, 3.0, FIL, round=.2)]
    rng = random.Random(5)
    k = 0
    for gx in range(-5, 6):
        for gz in range(-5, 6):
            x, z = gx*1.95+(gz % 2)*.9, gz*1.8
            if math.hypot(x, z) > 9.6: continue
            fill.append(el(f"cherry{k}", (x+rng.uniform(-.3, .3), 3.3+rng.uniform(-.25, .2), z+rng.uniform(-.3, .3)), (1.9, 1.75, 1.9), (CH, FIL, CH, CH2)[k % 4], blend=.1)); k += 1
    fill.append(wedge(FIL, .0))
    # cherries cut through on the slice faces
    for side, az in enumerate((-27, 25)):
        a = math.radians(az); d = V(math.sin(a), 0, math.cos(a))
        for i, (r, y, w) in enumerate(((2.2, 2.2, 1.7), (4.0, 3.0, 1.5), (5.6, 1.9, 1.8), (7.5, 2.9, 1.6), (9.1, 2.1, 1.5))):
            fill.append(el(f"face_cherry{side}{i}", d*r+V(0, y+(.2 if side else 0), 0), (.3, w*.8, w), CH if i % 2 else "#d3283a", rotate=[0, az, 0], blend=.03))
    top = 0
    return "Cherry pie in a cream dish: pastry wall, fluted rim with thumb marks, a woven lattice over and under, glossy cherries, one slice gone showing crust and filling in section.", \
        tags("pie", ["cherry pie", "fruit pie", "tart"], {"Ceramic": {"material": "ceramic"}, "Bread": {"material": "bread"}, "Fruit_filling": {"material": "fruit"}}), \
        [lay("Ceramic", dish, .2), lay("Bread", crust, .6), lay("Fruit_filling", fill, .15)]


# ================================================================ cooked meat
@piece
def cooked_meat():
    CRUST, CR2, CR3, SEAR, GOLD = "#96481a", "#b05c22", "#7a3612", "#4a1f08", "#d08a34"
    FACE, PINK, FAT, EDGE = "#d08a6c", "#da6a64", "#eec484", "#8a3f18"
    body = [el("loin", (-.6, 3.9, 0), (11.2, 7.6, 8.8), CRUST),
            el("shoulder", (-3.0, 3.8, -.6), (7.4, 7.4, 7.8), CRUST, blend=1.0),
            el("front", (2.0, 3.6, .6), (8.0, 6.8, 7.8), CRUST, blend=.9),
            el("hump", (-1.2, 5.7, -1.3), (7.0, 3.9, 5.0), CRUST, blend=1.0),
            el("tail", (-5.4, 2.9, .5), (4.0, 3.8, 4.6), CRUST, blend=1.2),
            sub(el("under", (0, -2.9, 0), (20, 6.3, 16), CRUST), blend=.7)]
    # soft folds between the muscles
    body += [sub(tube("fold1", [(-3.6, 2.0, 4.5, .12), (-2.7, 5.4, 3.9, .45), (-1.8, 8.1, .6, .5), (-2.0, 7.5, -3.1, .3), (-2.6, 4.2, -4.5, .1)], CR3), blend=.8),
             sub(tube("fold2", [(-6.7, 3.2, 2.0, .1), (-4.0, 3.6, 4.35, .3), (-.5, 2.7, 4.75, .34), (2.8, 2.3, 4.7, .1)], CR3), blend=.6)]
    # the carved face, leaning, turned to the front
    M = basis((math.cos(math.radians(14))*math.cos(math.radians(-42)), math.sin(math.radians(14)), -math.cos(math.radians(14))*math.sin(math.radians(-42))), (0, 0, 1))
    n = M[:, 1]; u = M[:, 2]; v = np.cross(n, u)
    if v[1] < 0: v = -v
    c0 = V(1.6, 3.7, .5)+n*2.55
    body.append(sub(box("carve", R(c0+n*6), [16, 12, 16], FACE, rotate=euler(M), round=.0), blend=.3))
    F = Field(body)
    def on_face(a, b): return c0+u*a+v*b
    def around(p): d = unit(V(p)); q, nr = F.hit(V(-.5, 3.6, 0)+d*14, -d); return q
    rng = random.Random(51)
    def scatter(d, k, spread, size):
        """Soft mottling: dots on the surface round direction d."""
        out = []
        for i in range(k):
            g = .35 if i < k//6 else 1.0
            q = around(V(d)+V(*[rng.gauss(0, spread*g) for _ in range(3)]))
            out.append(el(f"dot{i}", q, (size*(rng.uniform(1.6, 2.3) if i < k//6 else rng.uniform(.3, .8)),)*3, "#000000"))
        return out
    dark = scatter((-1, .5, .3), 36, .28, 1.2)+scatter((0, .2, 1), 30, .3, 1.0)+scatter((-.2, .5, -1), 36, .32, 1.3)+scatter((-.8, -.1, -.4), 20, .2, 1.1)
    lite = scatter((0, 1, .35), 45, .3, 1.2)+scatter((-.7, .35, 1), 25, .2, .9)
    gold = scatter((.05, 1, .1), 30, .22, .75)+scatter((-.45, .9, .55), 14, .12, .6)
    sear = []
    for i, x in enumerate((-4.7, -2.65, -.5, 1.35)):
        pts = []
        for j, z in enumerate((-2.9, -1.4, .1, 1.6, 2.9)):
            q, nr = F.hit(V(x+z*.34, 16, z), V(0, -1, 0)); pts.append((*q, (.06, .26, .3, .24, .05)[j]))
        sear.append(tube(f"sear{i}", pts, SEAR))
    # pinched where the string held it
    for i, x in enumerate((-3.7, -1.55, .55)):
        ring_pts = []
        for j in range(9):
            a = math.radians(-20+j*27.5); d = V(0, math.sin(a), math.cos(a))
            q, nr = F.hit(V(x+.25*math.sin(a*2), 3.6, 0)+d*14, -d); ring_pts.append((*(q+nr*.12), .06 if j in (0, 8) else .3))
        body.append(sub(tube(f"tie{i}", ring_pts, CR3), blend=.65))
    carve = next(x for x in body if x["name"] == "carve"); body.remove(carve); body.append(carve)
    meat = body+[inlay("dark", body, dark, CR3, .008, .15), inlay("light", body, lite, CR2, .012, .15), inlay("gold", body, gold, GOLD, .016, .15), inlay("sear", body, sear, SEAR, .03, 0)]
    # the cut face: crust, a ring of fat under it, browned meat, a pink heart, thin marbling; thin inlays on the face only
    skin = [x for x in body if x.get("brush") in ("sphere", "cube")]
    def facein(nm, spots, c, rise):
        slab = grp("slab", [box("plane", R(c0), [13, .7, 13], c, rotate=euler(M))], mode="intersect")
        return grp(nm, [grp("spots", [{**s, "color": c, "blend": .2 if i and "points" not in s else 0} for i, s in enumerate(spots)]), grp("skin", inflate(skin, rise*.3, c), mode="intersect"), slab])
    def ragged(n_, a, b, ra, rb, k, size):
        """An uneven area on the face: a filled middle and a wavering edge."""
        out = [el(f"{n_}_mid", on_face(a, b), (3, 2*rb*.8, 2*ra*.8) if False else (2*rb*.78, 3, 2*ra*.78), "#000000", rotate=euler(M))]
        for i in range(k):
            t = i*6.283/k
            out.append(el(f"{n_}{i}", on_face(a+(ra-size*.4)*math.cos(t)*rng.uniform(.93, 1.04), b+(rb-size*.4)*math.sin(t)*rng.uniform(.93, 1.04)), (size*rng.uniform(.85, 1.1),)*3, "#000000"))
        return out
    def oval(n_, a, b, ra, rb, c): return el(n_, on_face(a, b), (2*rb, 3, 2*ra), c, rotate=euler(M))
    def specks(n_, a, b, sa, sb, k, size):
        return [el(f"{n_}{i}", on_face(a+rng.gauss(0, sa), b+rng.gauss(0, sb)), (size*rng.uniform(.5, 1.5),)*3, "#000000") for i in range(k)]
    marb = []
    for i, pts in enumerate((((-2.4, -.7), (-1.5, -.3), (-1.0, .35), (-.3, .45), (.1, 1.3)), ((.3, -1.9), (.6, -1.0), (1.4, -.75), (2.3, -.9)), ((.6, .5), (1.1, 1.1), (1.9, 1.0)))):
        marb.append(tube(f"marble{i}", [(*on_face(a, b), (.02, .07, .04, .05, .02)[j % 5] if j < len(pts)-1 else .02) for j, (a, b) in enumerate(pts)], "#e29a8a"))
    meat += [facein("face_crust", [box("all", R(c0), [13, .7, 13], EDGE, rotate=euler(M))], EDGE, .04),
             facein("face_fat", [oval("f0", 0, .12, 3.3, 2.55, FAT), oval("f1", .7, .3, 2.5, 2.35, FAT), oval("f2", -1.0, .25, 2.2, 2.2, FAT)], FAT, .05),
             facein("face_meat", [oval("m0", -.05, -.08, 3.15, 2.4, FACE), oval("m1", .7, .08, 2.4, 2.2, FACE), oval("m2", -.95, .0, 2.15, 2.05, FACE)], FACE, .06),
             facein("face_blush", [oval("b0", -.1, -.15, 2.5, 1.85, "#d67668"), oval("b1", .9, .1, 1.7, 1.55, "#d67668")]+specks("blush", .1, -.1, 1.4, .9, 22, .45), "#d67668", .065),
             facein("face_pink", [oval("p0", -.3, -.22, 1.85, 1.35, PINK), oval("p1", .6, .05, 1.4, 1.15, PINK)]+specks("pinks", .1, -.1, 1.0, .7, 16, .45), PINK, .07),
             facein("face_red", [oval("r0", -.4, -.3, .95, .7, "#cc5456")]+specks("red", -.2, -.2, .7, .45, 16, .4), "#cc5456", .075),
             facein("face_marbling", marb, "#e29a8a", .08)]
    t = tags("meat", ["cooked meat", "roast meat", "grilled meat"], {"Meat": {"material": "meat", "condition": ["cooked"]}})
    return "A browned tied roast: rounded muscle pinched by the string, dark seared bars and golden patches, one end carved to show crust, a ring of fat, browned meat, a pink heart and marbling.", t, [lay("Meat", meat, .42)]


if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        d = ROOT / "food/props/food" / name / "candidates"
        path = d / (CAND[name]+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float), encoding="utf-8")
        print(name, path.stem)
