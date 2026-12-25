"""REDO 23: apple, peach, strawberry, tomato, pear, grapes, bacon, muffin, lasagna, pudding, peanut, pretzel.
Usage: python tools/designs/redo23.py [name ...]   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer. Colour is form first: at most one large inlaid area."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, grp, lathe
from he01 import R, euler, rot, curve
from people import basis, V, unit
from redo15 import Field, el, sub, tube, lay, leaf, inlay, pinterp, lathe_y

OUT = {}
CAND = dict(apple="c03", peach="c03", strawberry="c02", tomato="c02", pear="c02", grapes="c02", bacon="c02", muffin="c02", lasagna="c02", pudding="c02", peanut="c02", pretzel="c02")
def piece(f): OUT[f.__name__] = f; return f

def tags(n, layers, mount="ground", hollow=()):
    m = json.loads((ROOT/f"food/props/food/{n}/meta.json").read_text(encoding="utf-8"))["tags"]
    t = {k: m[k] for k in ("schema", "is", "aka", "setting")}
    t["mount"] = mount
    t["layers"] = {k: {"material": v, **({"hollow": True} if k in hollow else {})} for k, v in layers.items()}
    return t

def blade(n, at, yaw, pitch, Ln, w, c, sag=.12, t=.22, roll=0):
    """A pointed almond leaf from `at` along +x, curled hollow side up along its length."""
    Rc = Ln*Ln/(8*sag*Ln)
    yy = lambda x: Rc-math.sqrt(Rc*Rc-(x-Ln/2)**2) - (Rc-math.sqrt(Rc*Rc-(Ln/2)**2))
    a = Ln*.5; R2 = (a*a+w*w)/(2*w)
    shell = [cyl("o", [Ln/2, Rc+yy(Ln/2), 0], Rc+t/2, 2*w+.4, c, axis="z"), cyl("i", [Ln/2, Rc+yy(Ln/2), 0], Rc-t/2, 2*w+1, c, axis="z", mode="sub"),
             box("low", [Ln/2, -Ln, 0], [Ln*1.3, 2.9*Ln, 4*w], c, mode="intersect")]
    outline = grp("outline", [cyl("arc_a", [Ln/2, 0, -(R2-w)], R2, 6*Ln, c), cyl("arc_b", [Ln/2, 0, R2-w], R2, 6*Ln, c, mode="intersect")], mode="intersect")
    return grp(n, [grp("tilt", [grp("blade", shell+[outline])], rotate=[roll, 0, pitch])], at=R(at), rotate=[0, yaw, 0])

def surf(F, c, az, e, lift=0.0, far=12):
    a, b = math.radians(az), math.radians(e); d = V(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b))
    p, nr = F.hit(V(c)+d*far, -d); return p+nr*lift, nr


# ================================================================ apple
@piece
def apple():
    RED, STREAK = "#cf1c2a", "#e25234"
    prof = [(0, .24), (1.25, .3), (2.25, .45), (3.05, 1.2), (3.65, 2.4), (4.02, 3.7), (4.18, 4.9), (4.0, 6.0), (3.45, 6.95), (2.55, 7.6), (1.35, 7.85), (0, 7.95)]
    body = [lathe_y("body", prof, RED),
            el("cheek", (-.2, 4.8, .12), (8.2, 5.6, 7.9), RED, blend=.6), el("shoulder", (.7, 5.75, -.3), (5.8, 3.9, 6.0), RED, blend=.8)]
    for i in range(5):
        a = math.radians(72*i+36); body.append(el(f"bump{i}", (1.6*math.sin(a), .98, 1.6*math.cos(a)), (2.25, 1.95, 2.25), RED, blend=.38))
    body += [sub(lathe_y("cavity", [(0, 6.5), (.35, 6.62), (.75, 7.05), (1.45, 7.65), (2.5, 8.25), (3.2, 9.4)], RED), blend=.75),
             sub(el("calyx_pit", (0, -.05, 0), (2.2, 1.9, 2.2), "#8e1420"), blend=.4)]
    F = Field(body)
    rng = random.Random(4)
    streak = []
    for i in range(30):
        az = i*12+rng.uniform(-3.5, 3.5); e0 = rng.uniform(52, 62); e1 = e0-rng.uniform(14, 40)
        pts = []
        for t, r in ((0, .07), (.35, .12), (.7, .07), (1, .015)):
            p, _ = surf(F, (0, 4.3, 0), az+rng.uniform(-1, 1), e0+(e1-e0)*t); pts.append((*p, r))
        streak.append(tube(f"streak{i}", pts, STREAK))
    fruit = body+[inlay("streaks", body, streak, STREAK, .014, 0)]
    stalk = [tube("stalk", [(0, 6.3, 0, .24), (.03, 7.4, 0, .2), (.28, 8.55, .02, .2), (.72, 9.3, .05, .23)], "#6e4a22"),
             el("knob", (.76, 9.36, .05), (.55, .42, .55), "#8a6431", blend=.08)]
    for i in range(5):
        a = math.radians(72*i)
        stalk.append(tube(f"calyx{i}", [(0, 1.0, 0, .2), (.55*math.sin(a), .55, .55*math.cos(a), .12), (.95*math.sin(a), .3, .95*math.cos(a), .05)], "#5a3a1c"))
    lf = [leaf("leaf", (.06, 7.9, .02), 188, 20, 22, 4.3, 1.35, "#3d9a35", "#8fc75a")]
    return "Apple: broad shoulders, deep stalk dimple, five soft bumps round the blossom end with a dried calyx, deep red skin with fine streaks falling from the stalk, curved stalk and a folded leaf.", \
        tags("apple", {"Fruit": "fruit", "Wood_stem": "wood", "Leaf": "leaf"}), \
        [lay("Fruit", fruit, .28), lay("Wood_stem", stalk, .8), lay("Leaf", lf, .55)]


# ================================================================ peach
@piece
def peach():
    BASE, RED = "#ffa93f", "#e8583a"
    prof = [(0, .2), (1.2, .34), (2.3, .85), (3.15, 1.7), (3.75, 2.75), (3.99, 3.75), (3.88, 4.85), (3.35, 5.95), (2.4, 6.8), (1.2, 7.18), (0, 7.28)]
    body = [lathe_y("body", prof, BASE),
            el("half_r", (.55, 3.9, .1), (7.7, 6.85, 7.7), BASE, blend=.35), el("half_l", (-.5, 3.65, -.1), (7.0, 6.4, 7.2), BASE, blend=.35),
            tube("point", [(0, 1.0, 1.1, 1.0), (.02, .55, 1.55, .5), (.04, .3, 1.85, .14)], BASE, .7)]
    F = Field(body)
    crease = [(*surf(F, (0, 3.7, 0), az, e, lift)[0], r) for az, e, lift, r in ((180, 72, .35, .3), (0, 88, .1, .4), (0, 68, .05, .55), (3, 46, .05, .65), (6, 22, .08, .68), (6, -4, .1, .66), (4, -30, .12, .58), (1, -55, .14, .45), (0, -75, .1, .2))]
    body += [sub(tube("crease", crease, "#f08a36"), blend=.85),
             sub(lathe_y("cavity", [(0, 6.05), (.4, 6.2), (.8, 6.6), (1.3, 7.1), (2.1, 7.8), (2.6, 8.8)], "#ee9a3a"), blend=.6)]
    # one large cheek on the fuller side: a single ellipsoid gives it a calm edge
    cheek = [el("cheek", (4.85, 4.8, .9), (9.6, 8.8, 10.8), RED)]
    fruit = body+[inlay("red_cheek", body, cheek, RED, .012, 0)]
    stalk = [tube("stalk", [(0, 5.7, 0, .28), (0, 6.6, 0, .23), (-.2, 7.35, .02, .25)], "#6e4a22"), el("knob", (-.22, 7.4, .02), (.6, .45, .6), "#8d6a34", blend=.08)]
    lf = [leaf("leaf", (-.08, 7.05, .02), 172, 14, 26, 4.3, 1.3, "#3f9233", "#92c55c")]
    return "Peach: two unequal cheeks and one deep crease from the stalk pit to a small point, gold skin with one large red cheek on the fuller side, short stalk and a folded leaf.", \
        tags("peach", {"Fruit": "fruit", "Wood_stem": "wood", "Leaf": "leaf"}), \
        [lay("Fruit", fruit, .75), lay("Wood_stem", stalk, .8), lay("Leaf", lf, .55)]


# ================================================================ strawberry
@piece
def strawberry():
    RED, PIT, SEED = "#e01526", "#b90e1e", "#f4c542"
    prof = [(0, .02), (.55, .12), (1.15, .6), (1.75, 1.45), (2.25, 2.55), (2.45, 3.55), (2.28, 4.35), (1.75, 4.88), (.9, 5.03), (0, 5.06)]
    body = [lathe_y("body", prof, RED), el("shoulder", (.3, 3.8, .1), (4.7, 2.6, 4.5), RED, blend=.6), el("shoulder2", (-.45, 4.0, -.2), (4.0, 2.1, 4.1), RED, blend=.6),
            sub(el("top_dip", (0, 5.35, 0), (1.9, 1.0, 1.9), PIT), blend=.3)]
    F = Field(body)
    dents, seeds = [], []
    rng = random.Random(8)
    y, row = .62, 0
    while y < 4.6:
        r = pinterp(prof, y); n = max(4, int(round(2*math.pi*r/.92)))
        for i in range(n):
            a = 2*math.pi*(i+.5*(row % 2)+.13*row)/n+rng.uniform(-.04, .04); d = V(math.sin(a), 0, math.cos(a))
            yy = y+rng.uniform(-.06, .06)
            p, nr = F.hit(V(0, yy, 0)+d*8, -d)
            up = V(0, 1, 0); tan = unit(up-nr*(up@nr)); M = euler(basis(tan, nr))
            dents.append(sub(el(f"dent{len(dents)}", p+nr*.13, (.46, .58, .46), PIT, rotate=M), blend=.09))
            seeds.append(el(f"seed{len(seeds)}", p-nr*.055, (.2, .3, .19), SEED, rotate=M))
        y += .6; row += 1
    fruit = body+dents+seeds
    G, G2 = "#3f9a30", "#347f2a"
    cap = [el("hub", (0, 5.05, 0), (1.7, 1.25, 1.7), G2)]
    for i in range(8):
        az = 45*i+rng.uniform(-9, 9); ln = rng.uniform(2.35, 3.0) if i % 2 == 0 else rng.uniform(1.8, 2.3)
        cap.append(blade(f"sepal{i}", (0, 5.5+.06*(i % 2), 0), az, rng.uniform(-12, -5) if i % 2 == 0 else rng.uniform(0, 12), ln, .52, G if i % 2 else G2, sag=rng.uniform(.12, .17), t=.24))
    cap += [tube("stalk", [(0, 4.85, 0, .3), (.05, 5.55, 0, .2), (.28, 6.15, .03, .18), (.62, 6.5, .05, .21)], "#5d8a2c", .12)]
    return "Strawberry: heart form with broad shoulders and a blunt tip, rows of seeds that shift, each in its own shallow dent, a cap of curled pointed sepals and a bent stalk.", \
        tags("strawberry", {"Fruit": "fruit", "Leaf": "leaf"}), [lay("Fruit", fruit, .3), lay("Leaf", cap, .6)]


# ================================================================ tomato
@piece
def tomato():
    RED = "#e8321a"
    prof = [(0, .08), (1.3, .14), (2.35, .5), (3.15, 1.25), (3.7, 2.5), (3.7, 3.7), (3.25, 4.8), (2.4, 5.5), (1.3, 5.8), (0, 5.82)]
    body = [lathe_y("body", prof, RED)]
    rng = random.Random(3)
    for i in range(6):
        a = math.radians(60*i+12+rng.uniform(-6, 6))
        body.append(el(f"lobe{i}", (1.28*math.sin(a), 3.2+rng.uniform(-.1, .15), 1.28*math.cos(a)), (5.0, 5.0+rng.uniform(-.2, .2), 5.0), RED, blend=.2))
    body += [sub(el("dimple", (0, 6.35, 0), (2.3, 1.7, 2.3), RED), blend=.55), sub(el("foot_scar", (0, -.1, 0), (.9, .6, .9), "#b7301c"), blend=.2)]
    G, G2 = "#47902c", "#3a7b26"
    cap = [el("hub", (0, 5.9, 0), (1.4, 1.0, 1.4), G2)]
    for i in range(6):
        az = 60*i+5+rng.uniform(-12, 12)
        cap.append(blade(f"sepal{i}", (0, 6.2+.03*(i % 2), 0), az, rng.uniform(-6, 6), rng.uniform(2.7, 3.5), .36, G if i % 2 else G2, sag=rng.uniform(.11, .17), t=.22, roll=rng.uniform(-18, 18)))
    cap.append(tube("stalk", [(0, 5.4, 0, .36), (0, 6.1, 0, .24), (.16, 6.75, .02, .23), (.34, 7.05, .04, .3)], "#5d8a2c", .15))
    return "Tomato: slightly flattened, six soft ribs round a sunken top, a star of thin curling sepals and a short knuckled stalk.", \
        tags("tomato", {"Fruit": "fruit", "Leaf": "leaf"}), [lay("Fruit", body, .18), lay("Leaf", cap, .6)]


# ================================================================ pear
@piece
def pear():
    G = "#bccb36"
    prof = [(0, .14), (1.3, .2), (2.45, .55), (3.22, 1.5), (3.48, 2.7), (3.3, 3.85), (2.83, 4.9), (2.32, 5.85), (1.97, 6.85), (1.7, 7.85), (1.3, 8.7), (.65, 9.15), (0, 9.28)]
    body = [lathe_y("body", prof, G),
            el("side", (-.3, 2.7, .1), (6.6, 4.9, 6.5), G, blend=.7),
            sub(el("stalk_pit", (.05, 9.6, 0), (1.0, .8, 1.0), G), blend=.3), sub(el("calyx_pit", (0, -.05, 0), (1.9, 1.5, 1.9), "#8f8a2a"), blend=.4)]
    wood = [tube("stalk", [(.02, 8.8, 0, .25), (.12, 9.9, 0, .2), (.45, 10.7, .03, .2), (.95, 11.3, .06, .24)], "#6e4a22")]
    for i in range(5):
        a = math.radians(72*i+20)
        wood.append(tube(f"calyx{i}", [(0, .95, 0, .2), (.6*math.sin(a), .45, .6*math.cos(a), .13), (1.05*math.sin(a), .16, 1.05*math.cos(a), .06)], "#5a3a1c"))
    lf = [leaf("leaf", (.14, 10.0, .02), 190, 14, 30, 4.4, 1.35, "#3d8f30", "#8fc75a")]
    return "Pear: wide low belly, long waist and a rounded neck that leans a little, dried calyx at the foot, curved stalk and a folded leaf.", \
        tags("pear", {"Fruit": "fruit", "Wood_stem": "wood", "Leaf": "leaf"}), \
        [lay("Fruit", [grp("lean", body, rotate=[0, 0, -6])], .35), lay("Wood_stem", [grp("lean", wood, rotate=[0, 0, -6])], .8), lay("Leaf", [grp("lean", lf, rotate=[0, 0, -6])], .55)]


# ================================================================ grapes
@piece
def grapes():
    C1, C2 = "#b0467e", "#9c3a70"
    rng = random.Random(17)
    # tapering bunch lying along x: thick end (stalk) at +x
    P = []
    def row(x, y, zs): P.extend([V(x+rng.uniform(-.25, .25), y+rng.uniform(-.1, .15), z+rng.uniform(-.15, .15)) for z in zs])
    row(4.4, 1.15, (-3.2, -1.1, 1.1, 3.3)); row(2.3, 1.15, (-3.9, -1.75, .35, 2.5, 4.4)); row(.1, 1.15, (-2.9, -.8, 1.35, 3.4)); row(-2.0, 1.15, (-1.9, .25, 2.3)); row(-4.1, 1.15, (-1.0, 1.1)); row(-6.1, 1.15, (.1,))
    row(3.5, 2.9, (-2.2, 0, 2.2)); row(1.3, 3.0, (-2.6, -.4, 1.7, 3.2)); row(-.9, 2.9, (-1.4, .8)); row(-3.0, 2.75, (-.3, 1.5))
    row(2.6, 4.45, (-1.2, 1.2)); row(.6, 4.5, (-.1,))
    P = np.array(P)
    for it in range(60):
        for i in range(len(P)):
            for j in range(i+1, len(P)):
                d = P[i]-P[j]; l = np.linalg.norm(d)
                if l < 2.12: s = d/(l+1e-9)*(2.12-l)*.5; P[i] += s; P[j] -= s
        P[:, 1] = np.maximum(P[:, 1], 1.13)
    main = [(7.4, 3.1, -.3), (6.0, 2.7, 0), (3.6, 2.5, .1), (.8, 2.2, .15), (-2.0, 1.85, .25), (-4.6, 1.5, .4), (-6.0, 1.25, .2)]
    ml = curve(main, 16)
    fruit, ped = [], []
    for i, p in enumerate(P):
        k = int(np.argmin(np.linalg.norm(ml-p-V(1.0, 0, 0), axis=1))); q = ml[k]
        ax = unit(p-q+V(-.6, 0, 0)); M = euler(basis(ax, V(0, 1, 0) if abs(ax[1]) < .9 else V(0, 0, 1)))
        s = rng.uniform(.92, 1.08)
        fruit.append(el(f"berry{i}", p, (2.12*s, 2.55*s, 2.12*s), C1 if i % 3 else C2, rotate=M))
        ped.append(tube(f"pedicel{i}", [(*q, .2), (*((q+p)/2+V(0, .25, 0)), .14), (*(p-ax*.8), .14)], "#7d8a36"))
    G = "#77862f"
    wood = [tube("main", [(*v, r) for v, r in zip(main, (.42, .38, .3, .26, .22, .18, .13))], G),
            tube("woody", [(6.3, 2.75, 0, .42), (7.4, 3.1, -.3, .38), (8.4, 3.8, -.55, .34), (9.2, 4.0, -.8, .4)], "#8a7230", .15),
            tube("side_a", [(5.4, 2.9, 0, .25), (4.6, 4.2, -1.4, .18), (3.0, 4.6, -2.3, .15)], G), tube("side_b", [(3.9, 2.55, .1, .22), (2.8, 3.9, 2.0, .16), (1.2, 4.3, 2.6, .14)], G),
            tube("leaf_stalk", [(6.6, 2.85, -.1, .28), (7.2, 1.6, -1.4, .22), (6.6, .35, -2.2, .2)], G)]
    wood += ped
    # the vine leaf: five pointed lobes on the ground behind the thick end
    LG, VEIN = "#3f8a2e", "#93bd55"
    base = V(6.6, .25, -2.2)
    lobes = ((95, 6.2, 2.0), (48, 5.2, 1.7), (142, 5.2, 1.7), (2, 3.8, 1.35), (188, 3.8, 1.35))
    kids = []
    for i, (yaw, ln, w) in enumerate(lobes):
        a = ln*.56; R2 = (a*a+w*w)/(2*w)
        kids.append(grp(f"lobe{i}", [cyl("a", [ln*.48, 0, -(R2-w)], R2, .32, LG), cyl("b", [ln*.48, 0, R2-w], R2, .32, LG, mode="intersect")], at=R(base), rotate=[0, yaw, 0], blend=.15 if i else 0))
    kids.append(el("web", base+V(0, 0, -1.6), (5.4, .32, 4.2), LG, blend=.4))
    lf = [grp("blade", kids)]
    for i, (yaw, ln, w) in enumerate(lobes):
        a = math.radians(yaw); d = V(math.cos(a), 0, -math.sin(a)); s = V(-d[2], 0, d[0])
        lf.append(tube(f"vein{i}", [(*(base+V(0, .14, 0)), .17), (*(base+d*ln*.5+V(0, .13, 0)), .12), (*(base+d*ln*.9+V(0, .1, 0)), .05)], VEIN, .06))
        for j, t in enumerate((.35, .58)):
            for h in (-1, 1):
                p0 = base+d*ln*t+V(0, .13, 0); p1 = base+d*ln*(t+.17)+s*h*w*.6+V(0, .1, 0)
                lf.append(tube(f"side{i}_{j}_{h}", [(*p0, .08), (*p1, .045)], VEIN, .05))
    return "Grapes: about thirty unlike oval berries packed in a tapering bunch lying down, a branching stalk seen between them and a five-lobed vine leaf with veins.", \
        tags("grapes", {"Fruit": "fruit", "Wood_stem": "wood", "Leaf": "leaf"}), \
        [lay("Fruit", fruit, .2), lay("Wood_stem", wood, .75), lay("Leaf", lf, .6)]


# ================================================================ bacon
@piece
def bacon():
    MEAT, MEAT2, FAT, EDGE = "#a8331f", "#8f2a1a", "#f2c99a", "#6e2012"
    shapes = []
    rng = random.Random(5)
    for k, (z0, x0, yaw, phase) in enumerate(((-3.55, .3, 2.5, .4), (0, -.4, -1, 2.3), (3.5, .2, -3.5, 4.4))):
        xs = np.linspace(-10.4, 10.4, 25)
        amp = [rng.uniform(.5, .85) for _ in range(9)]
        def wave(x): return .85+np.interp(x, np.linspace(-10.4, 10.4, 9), amp)*math.sin(x*1.62+phase+.35*math.sin(x*.5+k))+(-.0)
        def neck(x): return 1+.09*math.sin(x*.8+phase*2)+.05*math.sin(x*2.1+k)
        def strand(n, off, r, c, a=0, b=24, curl=0, lift=0.0, wander=.0, skew=0.0):
            ph = rng.uniform(0, 6.3); pts = []
            for i in range(a, b+1):
                x = xs[i]; z = off*neck(x)+wander*math.sin(x*.95+ph)
                y = wave(x+skew*off)+lift+curl*(.6+.4*math.sin(x*2.3+ph))
                t = 1.0 if a == 0 and b == 24 else min(1, .35+min(i-a, b-i)*.3)
                X, Z = rot([0, yaw, 0]) @ V(x, 0, z) @ np.eye(3) if False else (rot([0, yaw, 0]) @ V(x, 0, z))[[0, 2]]
                pts.append((X+x0, y, Z+z0, r*t*rng.uniform(.93, 1.07)))
            shapes.append(tube(f"r{k}_{n}", pts, c, .12))
        for j, off in enumerate((-1.3, -.87, -.43, 0, .43, .87, 1.3)):
            strand(f"meat{j}", off, .34, MEAT if j % 3 else MEAT2, skew=.12)
        strand("edge_a", -1.68, .24, EDGE, curl=.28, skew=.12, wander=.07)
        strand("edge_b", 1.68, .24, EDGE, curl=.28, skew=.12, wander=.07)
        strand("fat_long", -.62+.2*(k-1), .3, FAT, lift=.07, wander=.16, skew=.12)
        strand("fat_two", .72-.12*k, .26, FAT, a=1 if k != 1 else 6, b=19 if k != 2 else 24, lift=.11, wander=.2, skew=.12)
        strand("fat_short", .08+.1*k, .2, FAT, a=(3, 12, 7)[k], b=(12, 22, 16)[k], lift=.15, wander=.14, skew=.12)
    return "Bacon: three fried rashers with real waves and thickness, edges curled up and crisp dark, long uneven pale fat stripes set into the lean.", \
        tags("bacon", {"Meat": "pork"}), [lay("Meat", shapes, .35)]


# ================================================================ muffin
@piece
def muffin():
    GOLD, TOAST, PAPER, PAPER2, CHOC = "#dc9a3e", "#bd7526", "#b9824a", "#cd9a60", "#46220f"
    case = [lathe_y("cup", [(0, 0), (2.85, 0), (3.55, 4.05), (0, 4.05)], PAPER)]
    case[0]["profile"] = [[0, -2.03], [2.85, -2.02], [3.55, 2.02], [0, 2.03]]
    for i in range(34):
        a = 2*math.pi*i/34; s, c = math.sin(a), math.cos(a)
        case.append(tube(f"pleat{i}", [(2.82*s, .24, 2.82*c, .22), (3.2*s, 2.3, 3.2*c, .25), (3.56*s, 4.3, 3.56*c, .24)], PAPER2, .04))
    case.append(sub(cyl("inner", [0, 4.2, 0], 3.25, 1.2, PAPER)))
    crumb = [el("core", (0, 3.6, 0), (6.2, 3.4, 6.2), GOLD),
             el("dome", (0, 4.9, 0), (8.9, 5.0, 8.9), GOLD, blend=.5),
             el("lump_a", (1.15, 6.25, .9), (5.0, 2.9, 4.6), GOLD, blend=.22), el("lump_b", (-1.7, 6.0, .2), (4.3, 2.8, 5.0), GOLD, blend=.22),
             el("lump_c", (.1, 6.15, -1.65), (5.2, 2.7, 4.2), GOLD, blend=.22),
             el("edge_a", (2.9, 4.9, 1.4), (3.6, 2.1, 3.8), GOLD, blend=.35), el("edge_b", (-2.6, 4.75, 2.0), (3.8, 1.9, 3.4), GOLD, blend=.35),
             el("edge_c", (-2.2, 4.85, -2.3), (3.9, 2.0, 3.6), GOLD, blend=.35), el("edge_d", (2.0, 4.7, -2.6), (3.6, 1.8, 3.6), GOLD, blend=.35),
             sub(box("flat", [0, 1.9, 0], [14, 3.8, 14], TOAST), blend=.6),
             el("plug", (0, 3.3, 0), (6.1, 3.0, 6.1), GOLD, blend=.2)]
    F = Field(crumb)
    rng = random.Random(6)
    band = [box("band", [0, 4.0, 0], [14, 1.5, 14], TOAST)]
    bread = crumb+[inlay("browned_rim", crumb, band, TOAST, .012, 0)]
    chips = []
    for i, (az, e) in enumerate(((5, 80), (30, 42), (-40, 52), (80, 30), (-95, 28), (125, 55), (175, 36), (-145, 50), (62, 62), (-8, 24), (-70, 70), (145, 22), (215, 68))):
        p, nr = surf(F, (0, 4.6, 0), az, e)
        sz = rng.uniform(.95, 1.3)
        chips.append(box(f"chip{i}", R(p-nr*.12), [sz, sz*.75, sz*.85], CHOC, round=.45, rotate=euler(basis(nr, V(rng.uniform(-1, 1), .2, rng.uniform(-1, 1))))))
    return "Muffin: a big domed top of unlike lumps that hangs over the case, browned at the rim, chocolate chunks half sunk in it, a pleated paper case.", \
        tags("muffin", {"Paper_case": "paper", "Bread": "bread", "Chocolate": "chocolate"}, hollow=("Paper_case",)), \
        [lay("Paper_case", case, .85), lay("Bread", bread, .65), lay("Chocolate", chips, .3)]


# ================================================================ lasagna
def plate(r, top, c="#f4f2ec", rim="#4f8fc4"):
    """Round plate, foot on y = 0, inner floor at `top`, raised rim."""
    k = r
    prof = [(0, 0), (k*.66, 0), (k*.72, top*.55), (k*.97, top+.75), (k, top+1.0), (k*.965, top+1.15), (k*.9, top+.85), (k*.76, top+.05), (k*.68, top), (0, top)]
    outer = [(0, 0), (k*.66, 0), (k*.74, top*.45), (k*.97, top+.7), (k, top+1.0), (k*.96, top+1.15), (0, top+1.15)]
    dish = [(0, top), (k*.7, top), (k*.78, top+.15), (k*.93, top+1.05), (k*.95, top+1.6), (0, top+1.6)]
    return [lathe_y("plate", outer, c), sub(lathe_y("well", dish, c), blend=.1),
            grp("rim_line", [cyl("o", [0, top+1.1, 0], k*.985, .2, rim), cyl("i", [0, top+1.1, 0], k*.945, 1, rim, mode="sub")])]

@piece
def lasagna():
    PASTA, SAUCE, MEAT, CHEESE, BROWN = "#f2c455", "#c4321b", "#9d2f16", "#ffd45a", "#c9761f"
    rng = random.Random(11)
    top = .9
    food, cheese = [], []
    W, D = 13.0, 10.2
    def sheet(shapes, name, y0, c, k, w, d, r=.34, amp=.2):
        zs = np.linspace(-d/2, d/2, int(d/.62)+1)
        for j, z in enumerate(zs):
            pts = []
            ex0 = -w/2+.3*math.sin(z*1.4+k)+rng.uniform(-.15, .15); ex1 = w/2+.3*math.sin(z*1.1+2*k)+rng.uniform(-.15, .15)
            for x in np.linspace(ex0, ex1, 11):
                edge = 1.0+.9*(j in (0, len(zs)-1))
                y = y0+amp*edge*math.sin(x*1.25+k*1.9+.4*math.sin(z*.8))+.1*math.sin(z*1.5+x*.4+k)
                pts.append((x, y, z+(.22*math.sin(x*1.7+k) if j in (0, len(zs)-1) else 0), r))
            shapes.append(tube(f"{name}{j}", pts, c, .28))
    levels = (1.35, 2.85, 4.35)
    for k, y in enumerate(levels):
        sheet(food, f"sheet{k}_", y, PASTA, k, W, D)
        food.append(box(f"fill{k}", [0, y+.72, 0], [W-1.3, 1.05, D-1.1], SAUCE, round=.5))
        # uneven filling that bulges between the sheets, all four sides
        for side in range(4):
            along = W if side % 2 == 0 else D
            u = -along/2+1.0
            while u < along/2-.8:
                ln = rng.uniform(1.4, 2.7); out = rng.uniform(-.45, .05)
                pos = (u, D/2+out) if side == 0 else (W/2+out, u) if side == 1 else (u, -D/2-out) if side == 2 else (-W/2-out, u)
                size = (ln, rng.uniform(.8, 1.15), 1.3) if side % 2 == 0 else (1.3, rng.uniform(.8, 1.15), ln)
                food.append(el(f"bulge{k}_{side}_{len(food)}", (pos[0], y+.74+rng.uniform(-.08, .08), pos[1]), size, MEAT if rng.random() < .35 else SAUCE, blend=.25))
                u += ln*rng.uniform(.7, .95)
    sheet(food, "sheet_top_", 5.8, PASTA, 3, W, D, .32, .16)
    cheese.append(box("melt", [0, 6.3, 0], [W-.3, .75, D-.3], CHEESE, round=.7))
    for i in range(12):
        cheese.append(el(f"mound{i}", (-W/2+1.7+(i % 4)*3.2+rng.uniform(-.6, .6), 6.45, -D/2+1.8+(i//4)*3.3+rng.uniform(-.6, .6)), (rng.uniform(2.6, 4.2), rng.uniform(.8, 1.15), rng.uniform(2.4, 3.8)), CHEESE, blend=.5))
    for i, (x, z, ln) in enumerate(((-3.6, 1, 2.6), (.8, 1, 1.5), (4.4, 1, 3.4), (-1.6, -1, 2.0), (3.0, -1, 2.8))):
        zz = z*D/2
        cheese.append(tube(f"drip_z{i}", [(x, 6.4, zz-z*.9, .7), (x, 6.3, zz+z*.15, .55), (x+.15, 6.3-ln*.55, zz+z*.45, .34), (x+.1, 6.3-ln, zz+z*.4, .42)], CHEESE, .45))
    for i, (z, x, ln) in enumerate(((-2.4, 1, 1.7), (2.1, 1, 3.0), (-.4, -1, 2.3), (3.3, -1, 1.4))):
        xx = x*W/2
        cheese.append(tube(f"drip_x{i}", [(xx-x*.9, 6.4, z, .7), (xx+x*.2, 6.3, z, .55), (xx+x*.5, 6.3-ln*.55, z+.15, .34), (xx+x*.45, 6.3-ln, z+.1, .42)], CHEESE, .45))
    F = Field(cheese)
    for i, (x, z, s) in enumerate(((-4.2, -2.4, 2.1), (-1.0, .8, 1.3), (2.8, -2.0, 1.8), (4.6, 2.3, 1.5), (-3.4, 2.9, 1.2), (1.5, 3.2, 1.9), (.4, -3.3, 1.0), (5.0, -.6, .9))):
        p, nr = F.hit(V(x, 15, z), V(0, -1, 0))
        cheese.append(el(f"browned{i}", p-V(0, .1, 0), (s, .42, s*rng.uniform(.65, .9)), BROWN, blend=.14, rotate=[0, rng.uniform(0, 180), 0]))
    p, _ = F.hit(V(-.6, 15, -.8), V(0, -1, 0))
    lf = [leaf("basil_a", (-.6, p[1]+.1, -.8), 20, 7, 0, 3.0, 1.0, "#3a9a3c", "#8fcb6a", sag=.12, t=.3),
          leaf("basil_b", (-.6, p[1]+.1, -.8), 165, 9, 0, 2.6, .9, "#2f8a34", "#8fcb6a", sag=.12, t=.3),
          el("bud", (-.6, p[1]+.15, -.8), (.7, .6, .7), "#3a9a3c")]
    food_g = [grp("slice", food, at=[0, .25, 0], rotate=[0, -14, 0])]
    cheese_g = [grp("slice", cheese, at=[0, .25, 0], rotate=[0, -14, 0])]
    leaf_g = [grp("slice", lf, at=[0, .25, 0], rotate=[0, -14, 0])]
    return "Lasagne: a square slice with rippled pasta sheets, uneven meat sauce bulging between them, melted cheese with browned blisters running over the edges, basil, on a plate.", \
        tags("lasagna", {"Ceramic": "ceramic", "Food": "food", "Cheese": "cheese", "Leaf": "leaf"}, mount="surface"), \
        [lay("Ceramic", plate(12.0, top), .2), lay("Food", food_g, .5), lay("Cheese", cheese_g, .4), lay("Leaf", leaf_g, .6)]


# ================================================================ pudding
@piece
def pudding():
    CUST, CAR, CAR2, CHERRY = "#ffdc7a", "#a9520f", "#8c420b", "#cf1030"
    top = .9
    prof = [(0, top-.05), (5.3, top-.05), (5.55, top+.35), (5.3, top+1.3), (4.75, top+3.6), (4.25, top+5.4), (3.9, top+6.0), (0, top+6.1)]
    cust = [lathe_y("custard", prof, CUST)]
    H = top+6.0
    sugar = [lathe_y("cap", [(0, H-.45), (3.75, H-.5), (4.18, H-.2), (4.22, H+.15), (3.85, H+.45), (2.5, H+.5), (0, H+.42)], CAR)]
    rng = random.Random(9)
    for i, (az, ln) in enumerate(((8, 3.6), (52, 1.7), (98, 2.7), (150, 4.0), (196, 1.5), (238, 3.0), (292, 2.2), (330, 1.2))):
        a = math.radians(az); s, c = math.sin(a), math.cos(a)
        pts = []
        for t, r in ((0, .62), (.3, .42), (.68, .3), (1.0, .42)):
            y = H-.15-ln*t; q = pinterp(prof, min(y, H-.3))+(.04 if t else -.35)
            aa = a+rng.uniform(-.04, .04)
            pts.append((q*math.sin(aa), y, q*math.cos(aa), r))
        sugar.append(tube(f"tongue{i}", pts, CAR, .45))
        sugar.append(el(f"shoulder{i}", (3.75*s, H+.0, 3.75*c), (1.5, .85, 1.5), CAR, blend=.5))
    fruit = [el("cherry", (0, H+1.55, 0), (2.5, 2.3, 2.5), CHERRY), sub(el("pit", (.12, H+2.85, 0), (.9, .8, .9), "#a00c24"), blend=.2),
             tube("stalk", [(.05, H+2.2, 0, .15), (.35, H+3.6, 0, .13), (1.1, H+4.7, .05, .13), (2.1, H+5.2, .1, .15)], "#7d2a18", .08)]
    return "Pudding: a turned-out custard with plain tapered sides, a caramel cap running down in tongues of unlike length, a cherry with a long stalk, on a plate.", \
        tags("pudding", {"Ceramic": "ceramic", "Food": "food", "Sugar": "sugar", "Fruit": "fruit"}), \
        [lay("Ceramic", plate(10.8, top), .2), lay("Food", cust, .25), lay("Sugar", sugar, .1), lay("Fruit", fruit, .15)]


# ================================================================ peanut
@piece
def peanut():
    SHELL, RIDGE, SKIN, GERM = "#c99a58", "#e0b874", "#9c3a22", "#e5c492"
    core = [tube("shell", [(-1.75, .98, 0, .62), (-1.3, 1.0, 0, .93), (-.85, 1.0, 0, .98), (-.3, .98, 0, .76), (.0, .98, 0, .7), (.35, .99, 0, .76), (.95, 1.03, 0, 1.0), (1.45, 1.06, 0, .94), (1.9, 1.13, 0, .62), (2.2, 1.24, 0, .27)], SHELL, .3),
            el("tip", (2.33, 1.34, 0), (.5, .4, .42), SHELL, blend=.2)]
    F = Field(core)
    ridges = []
    rng = random.Random(2)
    n = 9
    xs = np.linspace(-2.05, 2.05, 17)
    ax = lambda x: V(float(np.clip(x, -1.75, 2.0)), float(np.interp(x, [-1.75, 0, 1.45, 2.2], [.98, .98, 1.06, 1.24])), 0)
    for i in range(n):
        pts = []
        for j, x in enumerate(xs):
            th = 2*math.pi/n*(i+(.42 if (j//2+i) % 2 else -.42)*(1 if j % 2 == 0 else .55))+rng.uniform(-.05, .05)
            o = ax(x); tgt = V(x, o[1], 0)
            d = unit(tgt-o+V(0, math.cos(th), math.sin(th))*(1.0 if abs(x) < 1.6 else .7))
            p, nr = F.hit(o+d*6, -d)
            pts.append((*(p+nr*.005), .075 if 0 < j < 16 else .03))
        ridges.append(tube(f"rib{i}", pts, RIDGE, .1))
    shell = [grp("shell_all", core+ridges)]
    nut = [grp("nut", [el("kernel", (0, 0, 0), (1.55, 1.05, 1.1), SKIN), el("end", (.45, .03, 0), (.85, .8, .85), SKIN, blend=.25),
                       el("germ", (-.72, .03, 0), (.28, .34, .34), GERM, blend=.06),
                       sub(tube("split", [(-.7, .5, 0, .05), (0, .56, 0, .06), (.7, .46, 0, .04)], "#7c2a18"), blend=.08)], at=[.85, .52, 1.3], rotate=[0, 24, 0])]
    t = [0, 22, 0]
    return "Peanut: a waisted shell with a raised net of ridges and a small beak at one end, the red-skinned kernel beside it.", \
        tags("peanut", {"Food_shell": "food", "Food_nut": "food"}), \
        [lay("Food_shell", [grp("turn", shell, rotate=t)], .8), lay("Food_nut", nut, .4)]


# ================================================================ pretzel
@piece
def pretzel():
    CRUST, DOUGH, SALT = "#b4621a", "#eab668", "#f7f4ea"
    # one rope, lying flat: end - twist - upper left loop - thick belly in front - upper right loop - twist - end
    half = [  # x, z, y, r for the arm that starts in the middle of the belly and ends on the other side of it
        (0, 4.9, 1.4, 1.4), (2.6, 4.55, 1.38, 1.36), (4.9, 3.0, 1.18, 1.14), (6.2, .5, 1.0, .98), (6.1, -2.4, .95, .93), (4.6, -4.4, .93, .9), (2.4, -4.6, .93, .9), (.8, -3.2, .95, .9)]
    tail_r = [(-.35, -1.75, 1.9, .88), (-.65, -.5, 1.0, .84), (.0, .65, .85, .8), (.9, 1.55, 1.35, .76), (2.0, 2.5, 1.55, .7), (3.0, 3.55, 2.45, .66), (3.55, 4.55, 2.55, .58)]   # from upper right to lower right
    tail_l = [(-x, z, y, r) for x, z, y, r in tail_r]
    # at the two crossings one strand is over and the other under
    tail_r = [(x, z, y, r) for (x, z, y, r), y in zip(tail_r, (2.35, .9, .85, 1.3, 1.55, 2.45, 2.55)) for y in [y]]
    tail_l = [(x, z, y2, r) for (x, z, y, r), y2 in zip(tail_l, (.85, .95, 2.35, 1.6, 1.55, 2.45, 2.55))]
    tail_r = [(x, z, y2, r) for (x, z, y, r), y2 in zip(tail_r, (2.35, 1.0, .85, 1.5, 1.55, 2.45, 2.55))]
    right = half+tail_r
    left = [(-x, z, y, r) for x, z, y, r in half]+tail_l
    path = list(reversed(left))+right[1:]
    rope = [tube("rope", [(x, y, z, r) for x, z, y, r in path], CRUST, 0),
            el("end_l", (path[0][0], path[0][2], path[0][1]), (1.3, 1.1, 1.3), CRUST, blend=.35), el("end_r", (path[-1][0], path[-1][2], path[-1][1]), (1.3, 1.1, 1.3), CRUST, blend=.35)]
    slit = tube("slit", [(-2.7, 2.72, 4.66, .1), (-1.3, 2.85, 4.92, .34), (0, 2.88, 4.98, .42), (1.3, 2.85, 4.92, .34), (2.7, 2.72, 4.66, .1)], DOUGH)
    bread = rope+[sub(slit, blend=.3)]
    F = Field(bread)
    rng = random.Random(14)
    salt = []
    c = curve([(x, y, z) for x, z, y, r in path], 12)
    step = len(c)//46
    for i, k in enumerate(range(step, len(c)-step, step)):
        p = c[k]
        if 2.6 > abs(p[0]) and p[2] > 4.0: side = (1 if i % 2 else -1)*rng.uniform(.75, 1.0)
        else: side = rng.uniform(-.45, .45)
        t = unit(c[k+1]-c[k-1]); s = unit(np.cross(t, V(0, 1, 0)))
        q = p+s*side
        hit, nr = F.hit(V(q[0], 12, q[2]), V(0, -1, 0))
        sz = rng.uniform(.26, .55)
        salt.append(box(f"salt{i}", R(hit+nr*sz*.12), [sz, sz*.6, sz*rng.uniform(.7, 1.0)], SALT, round=.15, rotate=[rng.uniform(-25, 25), rng.uniform(0, 90), rng.uniform(-25, 25)]))
    return "Soft pretzel lying flat: one rope, thick in the middle and thin at the ends, twisted over and under itself, a split in the thick belly and coarse salt.", \
        tags("pretzel", {"Bread": "bread", "Food_salt": "food"}), [lay("Bread", bread, .3), lay("Food_salt", salt, .25)]


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(OUT)):
        about, t, layers = OUT[n]()
        p = ROOT/f"food/props/food/{n}/candidates/{CAND[n]}.json"
        p.write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
        print(n, CAND[n], sum(json.dumps(layers).count(k) for k in ('"brush"', '"points"')))
