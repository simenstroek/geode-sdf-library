"""REDO40: mango, bagel, fried_egg, omelet, avocado, corn_cob, yogurt; eggplant, garlic, zucchini, celery, spinach, cauliflower.
Usage: python tools/designs/redo40.py [name ...]   (writes the candidate; no name: all)
Everything is drawn in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L
from he01 import R, euler, rot, curve
from people import unit, V, rod
from redo15 import el, sub, tube, inlay, inflate, lathe_y, pinterp, leaf, Field
from redo24 import lowest, basis, put, turn, count
from redo31 import sheet, facing

NAMES = ("mango", "bagel", "fried_egg", "omelet", "avocado", "corn_cob", "yogurt",
         "eggplant", "garlic", "zucchini", "celery", "spinach", "cauliflower")
DIRS = {n: "food/props/food/"+n for n in NAMES}
CAND = {n: "c02" for n in NAMES}; CAND["mango"] = "c04"
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
def lay(n, shapes, rough, y=0.0, metal=0, yaw=0):
    return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01, rotate=[0, yaw, 0])], rough, metal)
def cubed(n, at, size, c, **k): return box(n, R(at), R(size), c, **k)

# ================================================================ mango
@piece
def mango():
    GOLD, ORA, PIT, STK = "#ffa81c", "#fe9e1b", "#e08c14", "#7a5a24"
    def half(n, dy, c):
        return tube(n, [(.25, 3.75+dy*.5, -4.9, 1.45), (.1, 3.9+dy, -3.3, 3.05), (0, 4.25+dy, -.9, 3.95), (0, 4.6+dy, 1.4, 3.9), (.05, 5.0+dy, 3.1, 3.0), (.1, 5.3+dy*.5, 4.1, 1.85)], c)
    body = [half("low", -.35, GOLD), {**half("high", .4, GOLD), "blend": .8},
            el("beak", (.3, 3.0, -5.2), (1.5, 1.3, 1.8), GOLD, blend=.9),
            sub(el("kidney", (0, -2.0, -3.6), (10, 5.0, 3.4), GOLD), blend=1.4),
            sub(el("pit", (.1, 6.0, 6.05), (1.9, 1.9, 1.9), PIT), blend=.5)]
    zone = [cubed("shoulder_zone", (0, 6, 5.5), (16, 16, 10), ORA, rotate=[14, -8, 0])]
    low = lowest(body, -4.5, 4.5, -6.5, 6, 30)
    fruit = body+[inlay("shoulder", body, zone, ORA, .012, 0)]
    F = Field(body)
    top, nr = F.hit(V(.1, 9.5, 7.9), unit(V(0, -.75, -.66)))
    stalk = [tube("stalk", [(*(top-V(0, .25, .25)), .42), (*(top+V(0, .5, .35)), .34), (*(top+V(.15, .95, .55)), .4)], STK)]
    lf = stalk+[leaf("leaf", R(top+V(.0, .6, .25)), 158, 30, 34, 4.6, 1.65, "#3b8f2e", "#80b950")]
    about = "A plump kidney-shaped mango lying with its stalk end forward: fuller above, a shallow hollow and a small beak below, one warm golden orange skin a touch deeper round the shoulder, stalk and one folded leaf."
    return about, tags("mango"), [lay("Fruit", fruit, .4, y=-low), lay("Leaf", lf, .55, y=-low)]

# ================================================================ bagel
@piece
def bagel():
    GOLD, TOP, PALE, CREASE, SEED, SEED2 = "#d18a32", "#c87c27", "#e8b765", "#b9702a", "#fbedc4", "#f1dca6"
    MR, mr, yc = 4.3, 2.28, 1.9
    var = lambda t: 1+.055*math.sin(2*t+.7)+.035*math.sin(3*t+2.1)+.015*math.sin(7*t)
    mrad = lambda t: MR+.16*math.sin(3*t+1.1)+.1*math.sin(5*t)
    lift = lambda t: yc+.14*math.sin(2*t+2)+.07*math.sin(5*t+1)
    def on(t, ph, up=0.0):
        rr = mr*var(t)+up; rho = mrad(t)+rr*math.cos(ph)
        return V(rho*math.sin(t), lift(t)+rr*math.sin(ph), rho*math.cos(t))
    def ringtube(n, c, radius, y, rho, m=18, **k):
        pts = [(rho(t)*math.sin(t), y(t), rho(t)*math.cos(t), radius(t)) for t in (2*math.pi*i/m for i in range(-1, m+2))]
        return tube(n, pts, c, **k)
    body = [ringtube("dough", GOLD, lambda t: mr*var(t), lift, mrad),
            cubed("flat", (0, -5, 0), (20, 10.3, 20), PALE, mode="sub")]
    top = [cubed("crown_zone", (0, 8.9, 0), (20, 11, 20), TOP)]
    bread = body+[inlay("crown", body, top, TOP, .005, 0)]
    # the slight crease where the ends of the dough roll were joined
    bread.append(sub(tube("join", [(*on(.95+.06*i, ph, .06), r) for i, (ph, r) in enumerate(((.8, .01), (1.2, .035), (1.7, .04), (2.2, .03), (2.6, .01)))], CREASE), blend=.35))
    rng = random.Random(5)
    seeds, placed, k = [], [], 0
    while len(placed) < 105 and k < 6000:
        k += 1
        t = rng.uniform(0, 2*math.pi); ph = math.radians(rng.uniform(28, 158))
        p = on(t, ph, .035)
        if any(np.linalg.norm(p-q) < .6 for q in placed): continue
        placed.append(p)
        nr = unit(p-V(mrad(t)*math.sin(t), lift(t), mrad(t)*math.cos(t)))
        x = unit(np.cross(nr, V(math.cos(t), 0, -math.sin(t)))); a = rng.uniform(0, math.pi)
        d = x*math.cos(a)+np.cross(nr, x)*math.sin(a)
        M = basis(d, np.cross(nr, d))
        seeds.append(el(f"seed{len(placed)}", p, (.29, .17, .52), SEED if len(placed) % 3 else SEED2, rotate=euler(M)))
    about = "A plump uneven ring of boiled and baked dough, flat below, with a small uneven hole, a slight crease where the roll was joined, golden with a deeper crown, sesame seeds lying flat every way over the top."
    return about, tags("bagel"), [lay("Bread", bread, .42), lay("Food_seeds", seeds, .5)]

# ================================================================ fried egg
@piece
def fried_egg():
    WHITE, WHITE2, BROWN, TAN, YOLK = "#fbf8ee", "#f7f2e2", "#bd7a2a", "#e2ab52", "#ffab0f"
    rout = lambda t: 6.35*(1+.075*math.sin(2*t+.5)+.07*math.sin(3*t+2.4)+.035*math.sin(5*t+1)+.018*math.sin(9*t))
    def loop(n, f, y, r, c, m=44, **k):
        pts = []
        for i in range(-1, m+2):
            t = 2*math.pi*i/m; q = f(t)
            pts.append((q*math.sin(t), y(t), q*math.cos(t), r(t)))
        return tube(n, pts, c, **k)
    white = [loop("outer_band", lambda t: rout(t)-1.25, lambda t: -.55+.05*math.sin(4*t), lambda t: 1.12, WHITE, 30, blend=.3),
             loop("mid_band", lambda t: rout(t)*.56, lambda t: -.62+.07*math.sin(3*t+1), lambda t: 1.35, WHITE, 24, blend=.9),
             loop("core_band", lambda t: rout(t)*.28, lambda t: -.6, lambda t: 1.4, WHITE, 16, blend=.9),
             el("centre", (0, 0, 0), (3.4, 1.5, 3.4), WHITE, blend=.45),
             el("moat_swell", (.8, .12, -.5), (6.6, 1.35, 6.3), WHITE, blend=.7)]
    rng = random.Random(8)
    for i in range(15):
        a = i*2.39996+rng.uniform(-.4, .4); q = rng.uniform(.58, .84)*rout(a); d = rng.uniform(.35, .95)
        white.append(el(f"blister{i}", (q*math.sin(a), .42, q*math.cos(a)), (d, d*.5, d*rng.uniform(.75, 1.0)), WHITE2, blend=.14))
    white.append(cubed("pan_side", (0, -3, 0), (20, 6, 20), WHITE, mode="sub"))
    frill = [loop("frill", lambda t: rout(t)-.26+.09*math.sin(23*t)+.05*math.sin(37*t+1), lambda t: .12+.1*math.sin(19*t+.6)+.05*math.sin(31*t),
                  lambda t: .17+.05*math.sin(17*t+2), BROWN, 76),
             cubed("pan_side2", (0, -3, 0), (20, 6, 20), BROWN, mode="sub")]
    lace = loop("lace", lambda t: rout(t)-.72+.12*math.sin(13*t), lambda t: .2+.06*math.sin(11*t), lambda t: .22+.08*math.sin(7*t), TAN, 56, blend=.12)
    white = [grp("sheet", white), grp("brown_edge", frill, blend=.14), lace]
    yolk = [el("dome", (.8, .72, -.5), (4.5, 2.7, 4.4), YOLK),
            el("skirt", (.8, .55, -.5), (4.85, 1.1, 4.75), YOLK, blend=.25),
            cubed("under", (0, -3, 0), (20, 6.5, 20), YOLK, mode="sub")]
    about = "A sunny side up egg: a wobbly thin white, thicker round the yolk, small blisters, a browned frilled edge, and a glossy domed yolk off centre."
    return about, tags("fried_egg"), [lay("Food_white", white, .35), lay("Food_yolk", yolk, .14)]

def dish(c, k=1.0):
    """A shallow plate 22.4*k cm across, its well floor at .62."""
    return [lathe_y("plate", [(6.9*k, 0), (7.5*k, .1), (9.4*k, .5), (10.8*k, .95), (11.2*k, 1.18), (11.05*k, 1.34)], c),
            sub(lathe_y("well", [(0, .62), (7.4*k, .64), (8.4*k, .72), (9.6*k, .98), (10.55*k, 1.3), (10.8*k, 1.6)], c), blend=.15)]

# ================================================================ omelet
@piece
def omelet():
    PL, EGG, EGG2, GOLD, RED, GREEN, GREEN2 = "#f4f2ee", "#ffd43a", "#fbc72c", "#eaa424", "#d63422", "#4e9a2a", "#397d20"
    FOLD, Y0, A, D = -3.9, 1.95, 8.6, 8.3
    rng = random.Random(3)
    def rim(t, k=1.0):
        """Curved edge of the half moon, t in -90..90 degrees."""
        a = math.radians(t); w = 1+.028*math.sin(7*a+1)+.018*math.sin(13*a)
        return V(A*k*w*math.sin(a), 0, FOLD+D*k*w*math.cos(a))
    half = lambda c: cubed("fold_side", (0, 4, FOLD+8), (24, 14, 16), c, mode="intersect")
    low = [cyl("base", [0, .98, FOLD], 1, .72, EGG2, round=.55) | {"size": [2*A*.985, .74, 2*D*1.02]}, half(EGG2)]
    lip_low = tube("low_lip", [(*(rim(t, .99)+V(0, 1.02+.08*math.sin(t*.17), 0)), .42) for t in range(-90, 91, 12)], EGG2, .3)
    top = [el("dome", (0, Y0, FOLD), (2*A, 5.0, 2*D), EGG), el("swell", (-1.6, Y0+.2, FOLD+1.6), (10, 5.0, 8.6), EGG, blend=.9),
           el("swell2", (3.4, Y0, FOLD+2.2), (7.6, 4.2, 7.6), EGG, blend=.9),
           sub(el("under", (0, Y0-.35, FOLD), (2*A-1.5, 3.3, 2*D-1.5), EGG2), blend=.1),
           grp("round_back", [cyl("fold_round", [0, Y0+.2, FOLD+2.4], 2.9, 26, EGG, axis="x"), cubed("rest", (0, 4, FOLD+10.4), (26, 14, 16), EGG)], mode="intersect"),
           cubed("above", (0, Y0+5, FOLD), (24, 10, 24), EGG, mode="intersect")]
    F = Field(top)
    def surf(x, z, up=0.0):
        p, nr = F.hit(V(x, 12, z), V(0, -1, 0)); return p+nr*up
    wr = []
    for i, pts in enumerate((((-6.2, -1.6), (-4.4, .2), (-2.6, .5), (-1.2, 1.8)), ((-3.4, -2.7), (-.8, -1.6), (1.4, -1.9), (3.6, -.7)),
                             ((1.0, .9), (2.6, 1.8), (4.6, 1.2), (5.9, -.6)), ((-1.8, 3.0), (.6, 2.8), (2.2, 3.4)), ((4.4, -2.7), (6.0, -2.0), (6.9, -2.3)))):
        line = [(*surf(x, z, -.08), .1 if j in (0, len(pts)-1) else .25) for j, (x, z) in enumerate(pts)]
        wr.append(tube(f"wrinkle{i}", line, EGG, .55) if i % 2 == 0 else sub(tube(f"crease{i}", [(p[0], p[1]+.22, p[2], p[3]*.8) for p in line], EGG2), blend=.4))
    edge = tube("top_lip", [(*(rim(t, .975)+V(0, Y0+.12+.14*math.sin(t*.11), 0)), .36 if abs(t) < 90 else .25) for t in range(-90, 91, 10)], GOLD, .28)
    roll = tube("fold", [(-A+.75, 1.25, FOLD+.55, .45), (-6.0, 1.75, FOLD+.6, .9), (-2, 2.3, FOLD+.55, 1.15), (2.5, 2.2, FOLD+.7, 1.15), (6.0, 1.75, FOLD+.6, .9), (A-.75, 1.25, FOLD+.55, .45)], EGG, .45)
    brown = [el("brown_a", (-1.2, Y0+2.6, FOLD+2.6), (8.0, 2.6, 3.4), GOLD, rotate=[0, 18, 0]), el("brown_b", (3.8, Y0+1.9, FOLD+3.8), (4.8, 2.6, 2.4), GOLD, rotate=[0, -35, 0])]
    food = [grp("bottom", low), lip_low, grp("top", top+wr), inlay("browned", top, brown, "#f8bd2a", .012, .3), edge, roll]
    food.append(tube("inner_core", [(-6, 1.5, -1.6, .5), (-2, 1.7, .6, .7), (2, 1.7, .5, .7), (6, 1.5, -1.6, .5)], EGG2, .2))
    for i, (t, kind) in enumerate(((-68, 1), (-52, 0), (-45, 1), (-27, 1), (-14, 0), (-7, 0), (9, 1), (18, 1), (34, 0), (49, 1), (57, 0), (70, 1))):
        p = rim(t+rng.uniform(-3, 3), .965+rng.uniform(-.025, .02))+V(0, 1.55+rng.uniform(-.1, .12), 0)
        if kind == 0:
            food.append(box(f"pepper{i}", R(p), R((rng.uniform(1.0, 1.7), rng.uniform(.6, .9), rng.uniform(.9, 1.4))), RED, round=.3, rotate=[rng.uniform(-15, 15), rng.uniform(0, 90), rng.uniform(-15, 15)]))
        else:
            food.append(grp(f"herb{i}", [el("a", (0, 0, 0), (2.3, .34, 1.2), GREEN, rotate=[14, 0, 8]), el("b", (.5, .22, .5), (1.5, .3, .8), GREEN2, rotate=[-10, -40, -12]),
                                         el("c", (-.7, -.15, .3), (1.1, .32, .8), GREEN, rotate=[0, 35, 0])], at=R(p), rotate=[0, t+rng.uniform(-20, 20), 0]))
    for i, (x, z, yaw) in enumerate(((-4.1, -.6, 20), (-2.9, .9, -50), (.6, -.5, 70), (2.9, .4, 10), (-.6, 2.0, -15), (4.9, -1.9, 45))):
        p = surf(x, z, .02); n2 = surf(x+.3, z); n3 = surf(x, z+.3)
        nr = unit(np.cross(n3-surf(x, z), n2-surf(x, z)))
        M = facing(nr, (math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))))
        col = RED if i in (2, 5) else GREEN if i % 2 else GREEN2
        bits = [el("a", (0, 0, 0), (.6, .3, 1.3*rng.uniform(.7, 1.2)), col), el("b", (.33, 0, rng.uniform(-.2, .4)), (.5, .28, .85), col, rotate=[0, rng.uniform(25, 75), 0])]
        if i % 3 == 0: bits.append(el("c", (-.55, 0, rng.uniform(-.5, .3)), (.45, .26, .6), col, rotate=[0, rng.uniform(-70, 10), 0]))
        food.append(put(f"sprig{i}", bits, p, euler(M)))
    about = "A folded half moon omelet on a plate: a rolled fold at the back, a soft domed wrinkled top with a browned patch, a thin lower leaf, and red pepper and green herb peeping out of the open curved edge, a few bits strewn on top."
    return about, tags("omelet"), [lay("Ceramic", dish(PL), .22), lay("Food", food, .45)]

# ================================================================ avocado
@piece
def avocado():
    SKIN, SKIN2, EDGE, RIM, FLESH, STONE, STONE2 = "#3a5a1f", "#4a6b27", "#3f5f20", "#b5cc45", "#f0e68c", "#8c4c25", "#a86534"
    H = 4.0
    def body(c, d=0.0):
        return tube("pear", [(.1, H, -4.7, 1.55-d), (.05, H, -3.0, 2.15-d), (0, H, -.8, 3.1-d), (0, H, 1.4, 3.95-d), (0, H, 2.6, 3.6-d), (0, H, 3.5, 2.7-d)], c)
    above = lambda y, c: cubed("cut", (0, y+6, 0), (20, 12, 20), c, mode="sub")
    stone_at = V(.05, H-.15, 1.25)
    skin = [body(SKIN), above(H, EDGE), sub(body(EDGE, .5))]
    rng = random.Random(6)
    c = curve([(.1, -4.7, 1.55), (.05, -3.0, 2.15), (0, -.8, 3.1), (0, 1.4, 3.95), (0, 2.6, 3.6), (0, 3.5, 2.7)], 16)
    bumps, placed, k = [], [], 0
    while len(placed) < 120 and k < 8000:
        k += 1
        i = rng.randrange(len(c)); x, z, r = c[i]; a = rng.uniform(math.pi*.53, math.pi*1.47)
        p = V(x+r*math.sin(a), H+r*math.cos(a), z+rng.uniform(-.15, .15))
        q = np.hypot(np.hypot(c[:, 0]-p[0], H-p[1]), c[:, 1]-p[2])-c[:, 2]
        if q.min() < -.12 or p[1] > H-.25: continue
        if any(np.linalg.norm(p-o) < .55 for o in placed): continue
        placed.append(p); d = rng.uniform(.55, .85)
        nr = unit(p-V(x, H, z))
        bumps.append(el(f"bump{len(placed)}", p+nr*.0, (d, d*.6, d*rng.uniform(.8, 1.2)), SKIN2 if len(placed) % 3 == 0 else SKIN, rotate=euler(facing(nr)), blend=.12))
    skin += bumps
    skin.append(el("stalk_scar", (.1, H-.7, -6.0), (.8, .8, .6), "#6e5228", blend=.1))
    hollow = lambda c: sub(el("hollow", stone_at, (4.25, 4.1, 4.35), c), blend=.2)
    flesh = [body(RIM, .42), above(H+.04, RIM), hollow(RIM)]
    inner_body = [body(FLESH, 1.0), above(H+.1, FLESH)]
    flesh += [grp("pale", inner_body+[hollow(FLESH)])]
    stone = [el("stone", stone_at, (3.95, 3.9, 4.1), STONE), el("point", stone_at+V(0, .2, -1.75), (1.2, 1.2, 1.2), STONE, blend=.6),
             S("cube", "line", R(stone_at), [.05, 6, 6], STONE2, rotate=[0, 8, 6], mode="seam", blend=.08),
             el("eye", stone_at+V(0, .75, -1.75), (.5, .5, .5), STONE2, blend=.1)]
    tilt = [9, 0, 0]
    lean = lambda k: [grp("lean", k, rotate=tilt)]
    low = lowest(lean(skin[:3]), -4.5, 4.5, -7, 7, 30)-.15
    about = "Half a pear-shaped avocado cut face up: a thick dark bumpy skin edge, a greener rim and pale flesh, and a big brown stone sitting in its hollow."
    return about, tags("avocado"), [lay("Fruit_skin", lean(skin), .7, -low, yaw=-25), lay("Fruit_flesh", lean(flesh), .4, -low, yaw=-25), lay("Wood_stone", lean(stone), .3, -low, yaw=-25)]

# ================================================================ corn
@piece
def corn_cob():
    Y, Y2, CORE, H1, H2, RIB, STALK, CUT, SILK = "#ffc816", "#ffd32e", "#e2a414", "#8fbc45", "#a3c957", "#cfe08c", "#b9cc66", "#e6e2a8", "#e9cf86"
    prof = [(0, -8.6), (1.7, -8.4), (2.35, -7.0), (2.55, -3.0), (2.5, 1.0), (2.2, 4.5), (1.65, 7.3), (.9, 9.2), (0, 9.8)]
    cob = [lathe_y("core", [(max(0, r-.35), y) for r, y in prof], CORE)]
    N, y, i = 16, -7.9, 0
    while y < 9.0:
        r = pinterp(prof, y); w = 2*math.pi*r/N
        h = max(.38, min(.82, w*.92))
        dr = (pinterp(prof, y+.3)-pinterp(prof, y-.3))/.6
        k = box("kernel", [0, 0, R([r-.3])[0]], R((w*1.02, h*1.03, .72)), Y if i % 4 else Y2, round=.78, rotate=[R([-math.degrees(math.atan(dr))])[0], 0, 0])
        cob.append(turn(f"ring{i}", [k], N, at=(0, y, 0), phase=5.5*math.sin(i*.42)+1.8*math.sin(i*1.3)))
        y += h*.95; i += 1
    cob.append(el("tip", (0, 9.25, 0), (1.3, 1.3, 1.3), Y2, blend=.2))
    husk = []
    def cr(y): return pinterp(prof, min(max(y, -8.3), 9.5))
    def blade(n, phi, y0, ln, w, peel, col, twist=0.0, curl=0.0):
        def at(q, t, lift=0.0):
            yy = y0+ln*t
            rho = cr(yy)*(1 if t < .6 else 1-(t-.6)*.4)+.42+peel*max(0, t-.3)**2/.49+lift
            if t < .12: rho = 1.3+(rho-1.3)*t/.12
            hw = w*math.sin(math.pi*min(1, .16+.84*t**.85))**.8*(1-t**4*.6)
            if t >= .999: hw = .05
            ang = phi+twist*t+math.degrees(q*hw/max(rho, 1.6))
            a = math.radians(ang)
            rho += .1*abs(q)+.1*q*q*math.sin(t*14+phi)
            return V(rho*math.sin(a), yy-curl*max(0, t-.8), rho*math.cos(a))
        kids = [sheet("blade", at, 9, 11, .34, col, .28, .5)]
        for j, q in enumerate((-.55, 0, .55)):
            kids.append(tube(f"rib{j}", [(*at(q, t, .22), .14 if t < .7 else .08) for t in (.04, .18, .34, .5, .66, .82, .94)], RIB, .1))
        return grp(n, kids)
    # phi 90 is underneath once the cob is laid down, 270 on top
    husk += [blade("under", 92, -9.2, 17.0, 3.6, .9, H1), blade("front", 20, -9.1, 18.0, 2.5, 2.3, H2, -8), blade("back", 163, -9.1, 19.0, 2.4, 2.5, H2, 6),
             blade("low_front", 52, -9.3, 11.5, 2.3, 1.3, H1), blade("low_back", 133, -9.3, 13.0, 2.3, 1.5, H1),
             blade("top_back", 225, -9.2, 8.5, 1.8, 2.0, H2, 8)]
    husk += [tube("stalk", [(0, -11.6, 0, 1.05), (0, -10.4, 0, 1.0), (0, -9.2, 0, 1.45), (0, -8.2, 0, 1.9)], STALK),
             cyl("stalk_cut", [0, -12.55, 0], 1.0, .2, CUT, round=.3),
             turn("stalk_rib", [tube("r", [(0, -12.4, .98, .15), (0, -10.4, 1.0, .17), (0, -8.8, 1.7, .12)], RIB, .1)], 8)]
    silk = []
    rng = random.Random(2)
    for j in range(9):
        a = math.radians(40*j+rng.uniform(-12, 12)); s, c = math.sin(a), math.cos(a); ln = rng.uniform(1.4, 2.4)
        silk.append(tube(f"silk{j}", [(.25*s, 9.2, .25*c, .19), (.75*s, 9.9+ln*.2, .75*c, .16), (.8*s+.2*c, 9.9+ln*.6, .8*c-.2*s, .14), (1.25*s, 9.8+ln, 1.25*c, .11)], SILK))
    lie = lambda k: [put("lie", [grp("axis", k, rotate=[0, 0, -90])], (0, 0, 0), (0, -28, 0))]
    low = lowest(lie(husk[:1]), -12, 12, -12, 12, 30)
    about = "A corn cob lying down: rows of plump kernels running slightly wavy and shrinking to the tip, ribbed husk leaves peeled back round it, a cut stalk end and a few silk strands."
    return about, tags("corn_cob"), [lay("Vegetable", lie(cob+silk), .4, -low), lay("Corn_husk", lie(husk), .7, -low)]

# ================================================================ yogurt
@piece
def yogurt():
    POT, LABEL, WHITE, PINK, PINK2, RED, GREEN, SEED, FOIL, FOIL2, STEEL = "#f3f0ea", "#ee7896", "#fdf5ee", "#f9b9c6", "#f6a9ba", "#d8202e", "#3f8a2a", "#ffd966", "#cfd4da", "#e6eaee", "#c6ccd2"
    prof = [(2.75, 0), (3.0, .2), (3.75, 6.6)]
    def rp(y): return float(np.interp(y, [0, .2, 6.6], [2.75, 3.0, 3.75]))
    pot = [lathe_y("cup", prof, POT),
           sub(lathe_y("inside", [(0, .4), (2.55, .45), (2.75, .8), (3.52, 6.9)], POT)),
           grp("lip", [cyl("o", [0, 6.55, 0], 3.98, .34, POT, round=.6), cyl("i", [0, 6.55, 0], 3.5, 1, POT, mode="sub")]),
           grp("foot", [cyl("o", [0, .1, 0], 2.6, .5, POT, mode="sub")], mode="sub")]
    band = [lathe_y("band", [(rp(1.4)+.07, 1.4), (rp(5.3)+.07, 5.3)], LABEL), sub(lathe_y("bore", [(rp(1.0)-.1, 1.0), (rp(5.8)-.1, 5.8)], LABEL))]
    pot.append(grp("label", band))
    for i, y in enumerate((1.42, 5.28)):
        pot.append(grp(f"label_edge{i}", [cyl("o", [0, y, 0], rp(y)+.17, .2, WHITE, round=.5), cyl("i", [0, y, 0], rp(y)-.05, 1, WHITE, mode="sub")]))
    # strawberry on the front: a white oval, the berry, its leaves and seeds
    z = rp(3.35)+.03
    tilt = [R([math.degrees(math.atan(.75/6.4))])[0], 0, 0]
    berry = [el("plate", (0, 0, -.12), (3.5, 3.7, .5), WHITE),
             tube("berry", [(0, -1.2, .1, .18), (0, -.5, .12, .68), (0, .2, .1, 1.0), (0, .55, .08, .78)], RED),
             cubed("back", (0, 0, -3), (6, 6, 6.02), RED, mode="sub")]
    face = [grp("oval", [el("plate", (0, 0, -.12), (3.5, 3.7, .5), WHITE)]),
            grp("fruit", [tube("berry", [(0, -1.2, .02, .18), (0, -.5, .02, .7), (0, .2, .02, 1.0), (0, .55, .02, .75)], RED),
                          cubed("back", (0, 0, -3.1), (6, 6, 6.0), RED, mode="sub")], at=[0, 0, .05])]
    for i, (x, y) in enumerate(((-.45, .45), (.4, .5), (-.05, .05), (.55, -.1), (-.55, -.15), (.15, -.55), (-.2, -.75))):
        dz = math.sqrt(max(.05, (float(np.interp(y, [-1.2, -.5, .2, .55], [.18, .7, 1.0, .75])))**2-x*x))+.05
        face.append(el(f"seed{i}", (x, y, dz), (.17, .24, .16), SEED))
    for i, a in enumerate((-105, -55, 0, 55, 105)):
        r = math.radians(a)
        face.append(tube(f"sepal{i}", [(0, 1.05, .78, .24), (.55*math.sin(r), 1.05+.35*math.cos(r)-.12, .8, .2), (1.0*math.sin(r), 1.05+.6*math.cos(r)-.25, .55, .08)], GREEN, .1))
    face.append(tube("stem", [(0, 1.1, .75, .2), (.15, 1.6, .6, .14)], GREEN, .1))
    pot.append(grp("strawberry", face, at=[0, 3.3, R([z])[0]], rotate=tilt))
    # yogurt
    food = [lathe_y("fill", [(0, .5), (2.5, .53), (2.75, .9), (3.45, 5.95), (3.4, 6.02), (0, 6.05)], PINK)]
    pts = []
    for i in range(34):
        t = i/33; a = t*4.4*math.pi+1.2; r = 2.55*(1-t)+.12
        pts.append((r*math.sin(a), 5.93+.1+.75*t**1.6, r*math.cos(a), .2+.36*math.sin(math.pi*min(.9, t+.1))))
    food.append(tube("swirl", pts, PINK, .45))
    food.append(tube("swirl_tip", [(*pts[-1][:3], .3), (.3, 7.35, .1, .14)], PINK, .2))
    food.append(sub(tube("trough", [(2.6*math.sin(a), 6.45, 2.6*math.cos(a), .2) for a in np.linspace(2.6, 5.6, 9)], PINK2), blend=.4))
    # spoon, its bowl sunk in the yogurt
    spoon = [el("bowl", (1.0, 5.6, .6), (1.9, .7, 2.9), STEEL, rotate=[-38, 58, 0]),
             tube("neck", [(1.45, 5.95, .7, .3), (2.5, 7.3, .5, .23), (3.9, 9.3, .1, .26), (4.9, 10.8, -.2, .36)], STEEL, .2)]
    d = unit(V(1.0, 1.5, -.3))
    M = basis(unit(np.cross(d, V(-d[2], 0, d[0]))), np.cross(d, unit(np.cross(d, V(0, 1, 0)))))
    X = unit(np.cross(d, V(0, 1, 0))); M = np.column_stack([X, d, np.cross(X, d)])
    spoon.append(el("end", V(5.15, 11.15, -.27), (1.05, 2.3, .5), STEEL, rotate=euler(M), blend=.25))
    # foil lid: the back third still sealed on the rim, the rest peeled up and folded back
    FZ, Y = -1.5, 6.76
    disc = lambda: [cyl("disc", [0, 0, 0], 3.96, .16, FOIL, round=.4),
                    grp("ring", [cyl("o", [0, .08, 0], 3.7, .18, FOIL2), cyl("i", [0, .08, 0], 3.35, 1, FOIL2, mode="sub")])]
    seams = lambda pts: [S("cube", f"crinkle{i}", [x, .1, zz], [1.7, .5, .04], "#b5bcc4", rotate=[0, yaw, 0], mode="seam", blend=.07) for i, (x, zz, yaw) in enumerate(pts)]
    sealed = grp("sealed", disc()+[cubed("clip", (0, 0, FZ-6), (12, 4, 12), FOIL, mode="intersect")]+seams(((-1.6, -2.3, 25), (1.7, -2.8, -40))), at=[0, Y, 0])
    part = grp("flap", disc()+[cubed("clip", (0, 0, FZ+6), (12, 4, 12), FOIL, mode="intersect")]+seams(((-1.8, .2, 30), (1.4, 1.1, -35), (-.3, 2.1, 72), (1.9, -.6, 12), (-1.2, -.7, -70))), at=[0, 0, -FZ])
    tab = [box("tab", [0, 0, 4.3-FZ], [1.5, .16, 1.0], FOIL, round=.2), cyl("tab_end", [0, 0, 4.75-FZ], .72, .16, FOIL)]
    flap = put("peeled", [part]+tab, (0, Y+.1, FZ), (-122, 0, 0))
    hw = math.sqrt(3.96**2-FZ**2)-.2
    foil = [sealed, flap, tube("fold", [(-hw, Y+.04, FZ, .1), (0, Y+.1, FZ, .22), (hw, Y+.04, FZ, .1)], FOIL, .1)]
    t = tags("yogurt"); t["layers"]["Aluminium"] = {"material": "aluminium"}
    about = "A tapered pot with a rolled lip and a label band with a strawberry, pink yogurt with a raised swirl, a spoon standing in it, and the foil lid peeled back, still joined at the back of the rim."
    return about, t, [lay("Plastic", pot, .35), lay("Food", food, .25), lay("Steel", spoon, .25, metal=.8), lay("Aluminium", foil, .3, metal=.55)]


# ================================================================ eggplant
@piece
def eggplant():
    PUR, CAP, CAP2, CUT, SCAR = "#541860", "#6e8a30", "#5c7a28", "#c5cc8a", "#9a6a3c"
    pts = [(-9.6, 2.7, .55, 2.45), (-7.4, 3.75, .3, 3.75), (-4.6, 4.0, 0, 4.0), (-1.2, 3.55, -.25, 3.5), (2.2, 3.0, -.2, 2.75), (5.2, 2.75, .15, 2.4), (7.6, 2.8, .7, 2.1), (9.0, 2.9, 1.1, 1.55)]
    c = curve([p[:3] for p in pts], 24); rr = np.interp(np.linspace(0, len(pts)-1, len(c)), range(len(pts)), [p[3] for p in pts])
    def at(x, a, lift=0.0):
        """A point on the skin at x, angle a round the long axis (0 = up)."""
        y = float(np.interp(x, c[:, 0], c[:, 1])); z = float(np.interp(x, c[:, 0], c[:, 2])); r = float(np.interp(x, c[:, 0], rr))+lift
        a = math.radians(a); return V(x, y+r*math.cos(a), z+r*math.sin(a))
    body = [tube("body", pts, PUR), sub(el("scar_dip", (-12.1, 2.7, .6), (.6, 1.1, 1.1), SCAR), blend=.15)]
    cap = [tube("cup", [(6.9, 2.78, .52, 2.34), (8.0, 2.83, .82, 2.12), (9.1, 2.92, 1.12, 1.68)], CAP, .3)]
    for i, (a, reach) in enumerate(((-5, 4.0), (62, 3.0), (128, 3.9), (188, 3.0), (250, 3.6), (308, 2.8))):
        line = []
        for j, (u, r) in enumerate(((0, 1.0), (.3, .78), (.58, .5), (.82, .27), (1.0, .07))):
            x = 8.3-reach*u
            line.append((*at(x, a+6*math.sin(u*3+i), .12 if j < 4 else .22), r))
        cap.append(tube(f"lobe{i}", line, CAP if i % 2 else CAP2, .22))
        cap.append(tube(f"vein{i}", [(*at(8.6-reach*u*.7, a+6*math.sin(u*2.1+i), .12+r*.82), .12) for u, r in ((0, .75), (.5, .55), (.9, .28))], "#86a23e", .08))
    cap += [el("crown", (9.3, 2.95, 1.15), (2.0, 3.0, 3.0), CAP, blend=.5),
            tube("stalk", [(9.4, 3.0, 1.15, 1.2), (10.8, 3.45, 1.5, .78), (11.9, 4.3, 1.75, .68), (12.6, 5.35, 1.85, .72)], CAP2, .45),
            el("stalk_cut", (12.75, 5.6, 1.88), (1.25, .55, 1.25), CUT, rotate=[0, 0, -36], blend=.08)]
    for i in range(5):
        a = math.radians(72*i+20); d = (.62*math.cos(a), .62*math.sin(a))
        cap.append(tube(f"ridge{i}", [(9.7+d[0]*.3, 3.15+d[0]*.9, 1.2+d[1]*1.1, .14), (11.0-d[0]*.4, 3.6+d[0]*.55, 1.55+d[1]*.72, .12), (12.3-d[0]*.55, 4.9+d[0]*.3, 1.82+d[1]*.7, .1)], CAP, .2))
    turned = lambda k: [put("lie", [put("centre", k, (-1.5, 0, -.5))], (0, 0, 0), (0, 28, 0))]
    low = lowest(turned(body[:1]), -13, 12, -10, 10, 40)
    about = "A heavy glossy drop-shaped eggplant lying down, slightly bent, fat at the round blossom end, with a green cap whose pointed lobes hug the shoulder and a curved ribbed stalk."
    return about, tags("eggplant"), [lay("Vegetable", turned(body), .18, -low), lay("Leaf_cap", turned(cap), .6, -low)]

# ================================================================ garlic
@piece
def garlic():
    WHITE, WHITE2, CREAM, PUR, PUR2, NECK, NECK2, CUT, ROOTC, ROOT2 = "#f1ece4", "#e9e0da", "#ece2cc", "#b4809f", "#c7a0b8", "#ded0ac", "#cbb98e", "#b99c66", "#c2a472", "#a8875a"
    rng = random.Random(7)
    bulb = [el("heart", (0, 2.7, 0), (4.2, 4.6, 4.2), WHITE2), el("plate", (0, .8, 0), (3.0, 1.1, 3.0), CREAM, blend=.4)]
    streaks = []
    az = 0.0
    for i, (w, k) in enumerate(((1.1, 1.0), (.9, .94), (1.15, 1.04), (.85, .9), (1.05, .99), (.95, .96), (1.0, 1.02))):
        az += w*360/14
        a = math.radians(az); s, cs = math.sin(a), math.cos(a); az += w*360/14
        prof = [(.55, .95, .7), (1.5*k, 1.75, 1.3*w**.5), (1.82*k, 2.85*k, 1.42*w**.5), (1.3*k, 4.0*k, 1.05), (.62, 4.95, .62), (.24, 5.8, .34)]
        pts = [(q*s, y, q*cs, r) for q, y, r in prof]
        bulb.append(tube(f"clove{i}", pts, WHITE if i % 3 else WHITE2, .08))
        # purple streaks: fine proud lines over the clove's outer face
        cu = curve([p[:3] for p in pts], 8); ru = np.interp(np.linspace(0, len(pts)-1, len(cu)), range(len(pts)), [p[3] for p in pts])
        for j, (side, j0, j1) in enumerate(((-36, .06, .9), (-10, .08, .98), (16, .04, .84), (42, .2, .95))):
            line = []
            for m, u in enumerate(np.linspace(j0, j1, 9)):
                n_ = int(u*(len(cu)-1)); p = cu[n_]; r = ru[n_]
                out = unit(V(s, 0, cs)); tg = unit(cu[min(n_+1, len(cu)-1)]-cu[max(n_-1, 0)])
                nr = unit(out-tg*(out@tg)); bi = np.cross(tg, nr)
                th = math.radians(side*w+rng.uniform(-3, 3))
                line.append((*(p+(nr*math.cos(th)+bi*math.sin(th))*(r+.028)), .02 if m in (0, 8) else .065 if j % 2 else .05))
            streaks.append(tube(f"streak{i}_{j}", line, PUR if (i+j) % 3 else PUR2, .03))
    bulb += streaks
    dry = [tube("neck", [(0, 4.7, 0, 1.0), (.02, 5.7, 0, .66), (.1, 6.8, .02, .56), (.2, 7.7, .05, .62)], NECK, .3),
           el("neck_cut", (.21, 7.95, .05), (1.2, .55, 1.2), "#efe4c6", blend=.15)]
    for i in range(7):
        a = math.radians(51*i+10); s, cs = math.sin(a), math.cos(a)
        dry.append(tube(f"neck_fibre{i}", [(.85*s, 5.1, .85*cs, .09), (.6*s+.04, 6.1, .6*cs, .09), (.55*s+.12, 7.1, .55*cs+.03, .09), (.6*s+.2, 7.95+rng.uniform(-.2, .25), .6*cs+.05, .05)], NECK2 if i % 2 else NECK, .08))
    dry.append(cyl("root_plate", [0, .45, 0], 1.0, .45, NECK2, round=.6))
    for i in range(22):
        a = i*2.39996; s, cs = math.sin(a), math.cos(a); ln = rng.uniform(.7, 1.6)
        q0 = .25+.65*((i*5) % 11)/11
        dry.append(tube(f"root{i}", [(q0*s, .45, q0*cs, .12), ((q0+ln*.5)*s+rng.uniform(-.2, .2)*cs, .16, (q0+ln*.5)*cs, .09), ((q0+ln)*s+rng.uniform(-.35, .35)*cs, .08, (q0+ln)*cs-rng.uniform(-.35, .35)*s, .05)], ROOTC if i % 3 else ROOT2))
    about = "A garlic bulb of seven plump unlike cloves under a papery white skin with fine purple streaks, drawn up into a dry ridged neck, with a tuft of roots below."
    return about, tags("garlic"), [lay("Vegetable", bulb, .5), lay("Vegetable_dry", dry, .85)]

# ================================================================ zucchini
@piece
def zucchini():
    G, G2, PALE, STK, STK2, CUT, SCAR = "#22501a", "#2a5c1f", "#6d9a37", "#7a9a36", "#668a2c", "#c9d08c", "#a58a4a"
    pts = [(-10.6, 2.35, -.55, 1.95), (-8.6, 2.75, -.2, 2.62), (-4.5, 2.8, .4, 2.78), (0, 2.6, .55, 2.55), (4.5, 2.4, .3, 2.3), (8.0, 2.3, -.25, 2.12), (9.9, 2.35, -.65, 1.7)]
    c = curve([p[:3] for p in pts], 24); rr = np.interp(np.linspace(0, len(pts)-1, len(c)), range(len(pts)), [p[3] for p in pts])
    def at(x, a, lift=0.0):
        y = float(np.interp(x, c[:, 0], c[:, 1])); z = float(np.interp(x, c[:, 0], c[:, 2])); r = float(np.interp(x, c[:, 0], rr))+lift
        a = math.radians(a); return V(x, y+r*math.cos(a), z+r*math.sin(a))
    core = tube("body", pts, G)
    ridges = [tube(f"facet{k}", [(*at(x, 72*k+8, -.55), .62) for x in (-9.6, -7.0, -3.5, 0, 3.5, 7.0, 9.2)], G, .7) for k in range(5)]
    body = [core, *ridges]
    rng = random.Random(4)
    stripes = []
    for k in range(10):
        a = 36*k+26+rng.uniform(-5, 5)
        x = -10.4+rng.uniform(0, 1.2)
        while x < 8.6:
            ln = rng.uniform(2.6, 6.5); x1 = min(9.8, x+ln)
            wd = rng.uniform(.13, .24)
            line = [(*at(xx, a+rng.uniform(-2, 2), .02), wd*(1 if 0 < m < 4 else .35)) for m, xx in enumerate(np.linspace(x, x1, 5))]
            stripes.append(tube(f"stripe{k}_{len(stripes)}", line, PALE))
            x = x1+rng.uniform(.5, 1.4)
    fleck = []
    for i in range(46):
        x = rng.uniform(-10, 9); a = i*137.5
        fleck.append(el(f"fleck{i}", at(x, a, 0), (rng.uniform(.3, .55), .28, .28), PALE))
    veg = [grp("skin", body), inlay("stripes", body, stripes, "#4d7e2a", .012, 0), inlay("flecks", body, fleck, PALE, .02, 0),
           el("blossom_scar", (-12.55, 2.35, -.58), (.45, 1.05, 1.05), SCAR, blend=.12)]
    veg += [tube("collar", [(9.9, 2.35, -.65, 1.72), (10.9, 2.45, -.9, 1.05)], STK, .4),
            S("polygon", "stalk", R((11.7, 2.6, -1.05)), [1.7, 2.1, 1.7], STK, points=5, rotate=[0, 13, -80], blend=.35, round=.25),
            S("polygon", "stalk_end", R((12.6, 2.78, -1.27)), [1.95, .65, 1.95], STK2, points=5, rotate=[0, 13, -77], blend=.2, round=.3),
            el("cut", (13.0, 2.86, -1.37), (.4, 1.15, 1.15), CUT, rotate=[0, 13, 12], blend=.08)]
    turned = lambda k: [put("lie", [put("centre", k, (-1.0, 0, .3))], (0, 0, 0), (0, 28, 0))]
    low = lowest(turned([core]), -13, 12, -10, 10, 40)
    about = "A long dark green zucchini lying down, slightly bent and softly five-sided, with flush pale broken stripes and flecks, a blossom scar and a stubby five-sided stalk."
    return about, tags("zucchini"), [lay("Vegetable", turned(veg), .3, -low)]

# ================================================================ celery
@piece
def celery():
    ST, ST2, RIB, BASE, BASE2, LF, LF2, LF3 = "#a3c75c", "#b2d26c", "#cadf8e", "#e3ebb4", "#cdbf84", "#4c9428", "#5dab34", "#3f8022"
    rng = random.Random(9)
    veg, leaves = [], []
    # angle round the bunch (0 = up), spread at the base, spread at the top, length
    stalks = ((0, 1.45, 3.6, 1.02), (68, 1.6, 4.8, .96), (142, 1.55, 3.5, .9), (218, 1.6, 3.6, .94), (292, 1.6, 4.9, 1.0), (30, .5, 1.6, 1.08), (255, .4, 1.9, .84), (108, .55, 2.2, .86))
    ends = []
    for i, (a, r0, r1, k) in enumerate(stalks):
        a_ = math.radians(a); d = V(0, math.cos(a_), math.sin(a_))
        L_ = 25*k
        def at(t, d=d, r0=r0, r1=r1, L_=L_):
            spread = r0+(r1-r0)*t**1.7+.45*math.sin(math.pi*min(1, t*1.6))*(r0/1.6)
            return V(-17+L_*t, 0, 0)+d*spread*V(1, .7, 1.15)
        w = [(0, 1.15), (.16, 1.45), (.38, 1.15), (.62, .92), (.82, .74), (1.0, .55)]
        outer = tube("outer", [(*at(t), r) for t, r in w], ST if i % 2 else ST2)
        inner = sub(tube("channel", [(*(at(t)-d*r*1.05), r*.66) for t, r in w[1:]], "#c4da86"), blend=.3)
        parts = [outer, inner]
        side = np.cross(V(1, 0, 0), d)
        for j, sg in enumerate((-.42, .42)):
            parts.append(tube(f"rib{j}", [(*(at(t)+(d*math.cos(sg)+side*math.sin(sg))*r*.93), .17 if t < .8 else .12) for t, r in w], RIB, .15))
        veg.append(grp(f"stalk{i}", parts))
        ends.append((at, d))
    veg += [el("root_base", (-16.6, 0, 0), (3.2, 4.3, 5.0), BASE, blend=.8), cubed("trim", (-23.8, 0, 0), (12, 14, 14), BASE, mode="sub"),
            el("root_cut", (-17.75, 0, 0), (.5, 2.6, 3.0), BASE2, blend=.1)]
    def leaflet(n, p, M, size, col):
        """Three pointed lobes, each with a tooth on either side."""
        def lobe(nm, yaw, ln, w):
            a = math.radians(yaw); u = V(math.cos(a), 0, -math.sin(a)); v = V(math.sin(a), 0, math.cos(a))
            return grp(nm, [el("mid", u*ln*.52, (ln*1.05, .5, w*.8), col, rotate=[0, yaw, 0]),
                            tube("teeth", [(*(u*ln*.9+v*w*.5), .26), (*(u*ln*.45), .4), (*(u*ln*.9-v*w*.5), .26)], col, .2)], blend=.12)
        return put(n, [lobe("a", 0, 2.4*size, 1.4*size), lobe("b", 55, 1.8*size, 1.1*size), lobe("c", -55, 1.8*size, 1.1*size)], p, euler(M))
    for i, (at, d) in enumerate(ends):
        g = unit(at(1.0)-at(.85))
        side = unit(np.cross(g, V(0, 1, 0)))
        for j, (yaw, lift, ln) in enumerate(((0, .3, 6.0), (.8 if i % 2 else -.8, .55, 4.2))):
            dv = unit(g+side*yaw*.8+V(0, lift+rng.uniform(-.15, .15), 0))
            start = at(.96 if j == 0 else .86)
            mid = start+unit(g+dv)*ln*.5; end = start+dv*ln*rng.uniform(.85, 1.1)
            end[1] = max(end[1], -1.6); mid[1] = max(mid[1], -1.2)
            veg.append(tube(f"sprig{i}_{j}", [(*start, .4), (*mid, .3), (*end, .2)], ST, .1))
            col = (LF, LF2, LF3)[(i+j) % 3]
            roll = rng.uniform(-.7, .7)
            def flat(dd, roll=roll):
                up = unit(V(0, 1, .0)+np.cross(V(0, 1, 0), dd)*roll+V(-.25, 0, 0)); d_ = unit(dd)
                up = unit(up-d_*(up@d_)); return np.column_stack([d_, up, np.cross(d_, up)])
            leaves.append(leaflet(f"leaf{i}_{j}", end-dv*.5, flat(dv), rng.uniform(1.05, 1.3), col))
            if j == 0 and i < 5:
                dd = unit(dv*.55+side*(1 if i % 2 else -1)*.8+V(0, .2, 0))
                leaves.append(leaflet(f"leaf{i}_{j}_s", mid-dd*.3, flat(dd), rng.uniform(.85, 1.0), col))
    turned = lambda k: [put("lie", k, (0, 0, 0), (0, 30, 0))]
    low = lowest(turned([x["children"][0] for x in veg[:8]]+leaves), -17, 14, -14, 14, 44)
    about = "A bunch of celery lying down: eight ribbed stalks, hollow on the inner side, fanning from one trimmed white base, each ending in sprigs of toothed leaves."
    return about, tags("celery"), [lay("Vegetable", turned(veg), .55, -low), lay("Leaf", turned(leaves), .65, -low)]

# ================================================================ spinach
@piece
def spinach():
    STEM, STEM2, VEIN, G1, G2, G3 = "#a4c862", "#b6d476", "#5c9638", "#35761f", "#41862a", "#2e661c"
    rng = random.Random(5)
    stems, leaves = [], []
    # yaw of the leaf (degrees from +x), where the blade starts (distance), length, half width, height, colour
    specs = ((-58, 6.6, 8.6, 3.6, .9, G3), (57, 6.8, 8.6, 3.5, .9, G1), (-33, 10.4, 9.6, 3.9, 1.5, G2), (31, 10.8, 9.4, 3.8, 1.6, G3),
             (-2, 13.0, 9.8, 4.0, 1.9, G1), (-42, 4.6, 7.6, 3.2, 2.8, G1), (42, 4.8, 7.4, 3.1, 2.9, G2), (-13, 7.2, 10.0, 4.1, 3.4, G2), (17, 6.4, 9.4, 3.9, 4.2, G1))
    knot = V(-11.0, 0, 0)
    for i, (yaw, d0, ln, w, h, col) in enumerate(specs):
        a = math.radians(yaw); u = V(math.cos(a), 0, math.sin(a)); v = V(-math.sin(a), 0, math.cos(a))
        base = knot+u*d0+V(0, .6+h, 0)
        phase = rng.uniform(0, 6)
        sag, t_, fold = .1, .42, 17
        Rc = ln*ln/(8*sag*ln)
        yy = lambda x, Rc=Rc, ln=ln: Rc-math.sqrt(Rc*Rc-(x-ln/2)**2)-(Rc-math.sqrt(Rc*Rc-(ln/2)**2))
        # outline: a broad ellipse and a narrower one toward the stalk
        e1 = (.6*ln, .48*ln, w*.88); e2 = (.34*ln, .36*ln, w*.55)
        def half_wide(x, e1=e1, e2=e2):
            return max(e[2]*math.sqrt(max(0, 1-((x-e[0])/e[1])**2)) for e in (e1, e2))
        shell = [cyl("o", [ln/2, Rc+yy(ln/2), 0], Rc+t_/2, 4*w, col, axis="z"), cyl("i", [ln/2, Rc+yy(ln/2), 0], Rc-t_/2, 5*w, col, axis="z", mode="sub"),
                 box("low", [ln/2, -1, 0], [ln*1.6, 4.5, 4*w], col, mode="intersect")]
        outline = grp("outline", [cyl(f"oval{j}", [e[0], 0, 0], 1, 12, col) | {"size": [2*e[1], 12, 2*e[2]]} for j, e in enumerate((e1, e2))], mode="intersect")
        half = [grp("blade", shell+[outline])]
        rim = []
        for m, x in enumerate(np.linspace(.05*ln, 1.07*ln, 13)):
            z = half_wide(x)*.97
            rim.append((float(x), yy(x)+.28*math.sin(m*1.9+phase)*min(1, z/2), float(z), .23 if m < 12 else .2))
        half.append(tube("wavy_edge", rim, col, .3))
        for j, x0 in enumerate((.2, .4, .6)):
            x0 *= ln; x1 = x0+ln*.2; zw = half_wide(x1)
            half.append(tube(f"vein{j}", [(x0, yy(x0)+t_*.45, .05, .13), ((x0+x1)/2+.1, yy((x0+x1)/2)+t_*.45, zw*.45, .1), (x1+.2, yy(x1)+t_*.42, zw*.78, .05)], VEIN))
        blade = [grp("halves", [grp("half", half, rotate=[-fold, 0, 0])], mirror="z"),
                 tube("midrib", [(x*ln, yy(x*ln)+t_*.4, 0, r) for x, r in ((0, .34), (.22, .27), (.45, .2), (.68, .14), (.9, .07))], VEIN, .12)]
        pitch = 4+3*(i % 4); roll = rng.uniform(-12, 12)
        leaves.append(put(f"leaf{i}", [grp("tilt", blade, rotate=[roll, 0, pitch])], base, (0, -yaw, 0)))
        foot = knot+V(-4.8+rng.uniform(-1.0, 1.0), .38+.16*h, -u[2]*3.6+rng.uniform(-.3, .3))
        tie = knot+V(0, .45+.33*h, u[2]*1.0+rng.uniform(-.2, .2))
        mid = (tie+base)*.5+V(0, .15, 0)
        stems.append(tube(f"stem{i}", [(*foot, .34), (*tie, .38), (*mid, .36), (*(base+V(0, .05, 0)), .34), (*(base+u*1.2), .26)], STEM if i % 2 else STEM2))
    for i, x in enumerate((-.35, .15)):
        pts = []
        for m in range(13):
            a = 2*math.pi*m/12
            pts.append((knot[0]+x+.06*math.sin(a*2), 1.3+1.15*math.cos(a), 1.45*math.sin(a), .19))
        stems.append(tube(f"tie{i}", pts, "#d9cba0"))
    turned = lambda k: [put("lie", [put("centre", k, (-.5, 0, 0))], (0, 0, 0), (0, -24, 0))]
    low = lowest(turned(stems[:len(specs)]+leaves[:4]), -18, 16, -16, 16, 40)
    about = "A bunch of spinach lying tied: nine broad rounded leaves, each a thin cupped sheet with a raised pale mid rib, side veins and a wavy edge, on pale stems drawn together by a string."
    return about, tags("spinach"), [lay("Vegetable", turned(stems), .6, -low), lay("Leaf", turned(leaves), .5, -low)]

# ================================================================ cauliflower
@piece
def cauliflower():
    CREAM, CREAM2, GRAIN, STALK, L1, L2, L3, RIB = "#f6ebcb", "#efe0b6", "#f9efd2", "#dbe3ad", "#6ea737", "#7fb83f", "#5d9430", "#c8de8c"
    rng = random.Random(12)
    C0 = V(0, 6.0, 0)
    head = [el("core", (0, 6.6, 0), (11.6, 8.0, 11.2), CREAM2), tube("stalk", [(0, 3.0, 0, 2.3), (0, 5.0, 0, 3.6)], STALK, .6),
            cyl("stub", [0, 1.55, 0], 1.9, 3.1, STALK, round=.12, blend=.4), cyl("cut", [0, .06, 0], 1.6, .12, "#c9d096")]
    def lump(i, at_, r, col):
        axis = unit(at_-V(0, 4.4, 0)); M = facing(axis)
        q = random.Random(100+i)
        kids = [el("dome", (0, 0, 0), (2*r, 1.75*r, 2*r), col)]
        for j in range(8):
            a = j*2.39996+q.uniform(-.3, .3); h = .93-(j+q.uniform(0, .5))/9.6; s = math.sqrt(max(0, 1-h*h))
            g = r*q.uniform(.56, .76)
            kids.append(el(f"grain{j}", (r*.76*s*math.cos(a), r*.69*h, r*.76*s*math.sin(a)), (g, g*.92, g), GRAIN if j % 3 == 0 else col, blend=.14))
        return grp(f"floret{i}", kids, at=R(at_), rotate=euler(M))
    rings = ((1, 0, 3.0), (5, 35, 2.85), (8, 63, 2.45), (7, 86, 1.75))
    n = 0
    for m, polar, r in rings:
        off = rng.uniform(0, 360)
        for k in range(m):
            az = math.radians(off+360*k/m+rng.uniform(-9, 9)); p = math.radians(polar+rng.uniform(-6, 6))
            at_ = C0+V(math.sin(p)*math.sin(az)*5.9, math.cos(p)*5.0, math.sin(p)*math.cos(az)*5.8)
            head.append(lump(n, at_, r*rng.uniform(.86, 1.14), CREAM if n % 3 else CREAM2)); n += 1
    leaves = [el("butt", (0, 2.1, 0), (6.0, 2.2, 6.0), STALK)]
    def blade(n_, az, top, w, out, col, phase):
        a0 = math.radians(az)
        def at(q, t, lift=0.0):
            y = .7+top*(1-math.cos(t*math.pi/2))**.9
            rho = 2.3+(out+.5)*math.sin(t*math.pi/2)**.75+lift
            if t > .8: rho += (t-.8)**2*12
            hw = w*math.sin(math.pi*min(1, .13+.84*t**.9))**.7
            if t >= .999: hw = .3
            wave = math.sin(t*13+phase+q*2.5)
            rho += .75*abs(q)**3*wave+.3*q*q
            y += .75*abs(q)**2*math.cos(t*15+phase)*t
            ang = a0+q*hw/max(rho, 3.6)
            return V(rho*math.sin(ang), y, rho*math.cos(ang))
        kids = [sheet("blade", at, 9, 8, .52, col, .7, .6)]
        kids.append(tube("midrib", [(*at(0, t, .42), r) for t, r in ((0, .7), (.2, .55), (.42, .38), (.62, .26), (.8, .17), (.94, .09))], RIB, .2))
        for j, t in enumerate((.32, .58)):
            for sg in (-1, 1):
                kids.append(tube(f"vein{j}{sg}", [(*at(0, t, .42), .22), (*at(sg*.34, t+.1, .42), .15), (*at(sg*.7, t+.19, .4), .07)], RIB, .12))
        return grp(n_, kids)
    for i, (az, top, w, out, col) in enumerate(((15, 7.8, 5.2, 6.7, L2), (88, 10.0, 5.0, 6.3, L1), (160, 11.2, 5.4, 6.2, L3), (232, 9.0, 5.0, 6.5, L2), (305, 9.4, 5.1, 6.4, L1))):
        leaves.append(blade(f"leaf{i}", az, top, w, out, col, i*1.7))
    for i, (az, top, w, out, col) in enumerate(((52, 4.8, 3.8, 8.4, L3), (196, 5.4, 3.8, 8.2, L1), (268, 4.2, 3.6, 8.5, L3))):
        leaves.append(blade(f"low{i}", az, top, w, out, col, i*2.3+1))
    about = "A cauliflower: a domed creamy head of unlike knobbly florets with fine grain on a pale stalk, cupped in ribbed, wavy green leaves."
    return about, tags("cauliflower"), [lay("Vegetable", head, .75), lay("Leaf", leaves, .6)]


def write(n):
    about, t, layers = OUT[n]()
    d = ROOT / DIRS[n] / "candidates"; d.mkdir(exist_ok=True)
    (d / f"{CAND[n]}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
    print(n, CAND[n], sum(count(l["shapes"]) for l in layers))

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(OUT)): write(n)
