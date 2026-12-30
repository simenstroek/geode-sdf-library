"""Grow list, sheet 6, rows 1-3: trees, bushes, cacti, small plants, leaves and a nest (30 Dec 2026)."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from trees01 import Tree, sphere, UP
from people import V, unit
from he01 import curve
import numpy as np

GA = 2.399963
def flat(a): return V(math.sin(a), 0, math.cos(a))
def line(n, pts, c, blend=0): return spl(n, [P(*p) for p in pts], c, blend=blend)


# ------------------------------------------------------------ trees: wood here, leaves are the game's
def twig(t, to, r, end, low, sag=.05, blend=.03):
    """Three point branch to `to` from the limb point that lies best for it; later ones may fork off it."""
    to = V(*to); _, k, j = min((np.linalg.norm(q[:3]-(to-UP*low)), k, j) for k, l in enumerate(t.limbs) for j, q in enumerate(l) if j > 2)
    q = t.limbs[k][j]; long = np.linalg.norm(to-q[:3]); j3 = V(t.r.uniform(-1, 1), t.r.uniform(-.4, 1), t.r.uniform(-1, 1))*long*.10
    w = max(min(r, q[3]*.75), end); p = [(*q[:3], w), (*((q[:3]+to)/2+j3+UP*long*sag), max(w*.75, end)), (*to, end)]
    t.wood.append(line(f"branch{len(t.wood)}", p, t.c[len(t.wood) % 2], blend)); l = curve(p, 9); t.limbs.append(l); return l

def sockets(t):
    return {("leaves" if len(t.leaves) == 1 else f"leaves_{i+1}"): {"leafy": k, "land": l, "places": p} for i, ((k, l), p) in enumerate(t.leaves.items())}

def done(t, about, fruit=(), wide=20, mat="log", cond=None, fmat="fruit"):
    cut = bx("ground", -wide/2, wide/2, -10, 0, -wide/2, wide/2, t.c[2], mode="sub")
    layers = [layer("Wood", mat, t.wood+[cut], condition=cond)]
    if fruit: layers.append(layer("Fruit", fmat, list(fruit)))
    return about, layers, ({"sockets": sockets(t), "setting": ["forest"]} if t.leaves else {"setting": ["forest"]})

def orchard(seed, kind, land, size, fruit_at):
    """Short flared trunk, five limbs forking low, a round crown 2.8 m across. fruit_at(point under a twig, i) -> shapes."""
    t = Tree(seed, "#7a5a40", "#86654a", "#553d2c")
    t.trunk([(0, -.08, 0, .23), (0, .13, 0, .145), (.03, .45, .01, .115), (-.02, .75, 0, .11), (0, 1.0, 0, .12)])
    for i, (h, o, u) in enumerate(((.85, .85, .9), (.92, .75, 1.0), (.88, .9, .85), (.95, .7, 1.05), (.9, .8, .95))):
        t.limb(h, i*math.tau/5+t.r.uniform(-.25, .25), o*t.r.uniform(.9, 1.1), u, .085, 0, .09)
    t.limb(.95, 1.0, .2, 1.55, .085, 0, .08)
    M = V(0, 2.05, 0); fruit = []
    for i, p in enumerate(sphere(24, (0, 2.1, 0), (1.3, .95, 1.3), -.62, seed)):
        p = p+V(t.r.uniform(-.12, .12), t.r.uniform(-.1, .1), t.r.uniform(-.12, .12))
        l = twig(t, p, .042, .016, .4); o = unit(l[-1][:3]-M)
        t.leaf(kind, land, l[-1][:3], o+UP*.3, size); t.leaf(kind, land, l[-5][:3], np.cross(o, UP)*(1 if i % 2 else -1)+o*.6+UP*.3, size*.85)
        fruit += fruit_at(l, i, o)
    return t, fruit


@piece("lemon_tree")
def lemon_tree():
    # 3.2 m
    def fr(l, i, o):
        out = []
        for k, j in enumerate((-2, -7) if i % 3 == 0 else (-3,)):
            q = l[j]; out.append(ball(f"lemon{i}_{k}", P(*(q[:3]-UP*(q[3]+.045)+o*.02)), [.09, .125, .09], ("#f2cc22", "#f7da3c")[(i+k) % 2]))
        return out
    t, f = orchard(21, "oaktwig", "meadow", .62, fr)
    return done(t, "Lemon tree 3.2 m: short flared trunk, limbs forking low, lemons hanging under the twigs; leaves oaktwig", f)

@piece("cherry_tree")
def cherry_tree():
    # 3.3 m
    def fr(l, i, o):
        if i % 2: return []
        q = l[-3]; c = q[:3]-UP*(q[3]+.03)
        return [ball(f"cherry{i}_{k}", P(*(c+V(*d))), .072, ("#b3172f", "#c9243a", "#9c1029")[k]) for k, d in enumerate(((-.03, 0, 0), (.034, -.02, .01), (0, -.035, -.028)))]
    t, f = orchard(34, "blossom", "meadow", .55, fr)
    return done(t, "Cherry tree 3.3 m in blossom with clusters of cherries; leaves blossom (pink, meadow)", f)

@piece("peach_tree")
def peach_tree():
    # 3.2 m
    def fr(l, i, o):
        out = []
        for k, j in enumerate((-2, -7) if i % 4 == 0 else (-3,)):
            q = l[j]; c = q[:3]-UP*(q[3]+.038)+o*.03
            out.append(grp(f"peach{i}_{k}", [ball("body", [0, 0, 0], [.115, .108, .11], ("#f08a5c", "#ee7a56", "#f6a066")[i % 3]),
                                             box("crease", [0, 0, .062], [.008, .1, .022], "#d9603f", mode="sub", blend=.012)], at=P(*c), rotate=[0, round(math.degrees(math.atan2(o[0], o[2]))), 0]))
        return out
    t, f = orchard(55, "oaktwig", "meadow", .64, fr)
    return done(t, "Peach tree 3.2 m: peaches hanging under the twigs; leaves oaktwig", f)


@piece("date_palm")
def date_palm():
    # 8 m: straight trunk in diamond leaf bases, 34 fronds, six bunches of dates
    t = Tree(13, "#8d6a44", "#a27e52", "#5c4329")
    t.trunk([(0, -.2, 0, .46), (0, .35, 0, .33), (0, 2.5, 0, .28), (0, 4.6, 0, .27), (0, 5.5, 0, .31)])
    for k in range(19):
        y = .22+.28*k; r = float(t.at(y)[3])
        t.wood.append(grp(f"bases{k}", [grp("one", [box("b", [0, y, r], [.15, .15, .11], t.c[k % 2], rotate=[0, 0, 45], round=.25)], repeat=rad(9, 0))], rotate=[0, 20*(k % 2), 0]))
    top = V(0, 5.65, 0); t.wood.append(ball("heart", P(*top), [.8, 1.0, .8], "#86783f", blend=.08))
    for i in range(34):
        a = GA*i; e = -.25+1.6*i/33; d = flat(a)*math.cos(e)+UP*math.sin(e)
        base = top+d*.62+UP*.1
        if i % 2 == 0: t.wood.append(line(f"stalk{i}", [(*(top+d*.15), .07), (*base, .05)], "#8f8a3e"))
        else: base = top+d*.32+UP*.12
        t.leaf("frond", "meadow", base, d, 1.55-.012*i)
    fruit = []
    for i in range(6):
        d = flat(math.tau*i/6+.3); end = top+d*.95-UP*.55
        fruit.append(line(f"bunch_stalk{i}", [(*(top+d*.25-UP*.15), .05), (*(top+d*.82-UP*.02), .045), (*end, .04)], "#d9a12e"))
        c = end-UP*.28; fruit.append(ball(f"core{i}", P(*c), [.26, .56, .26], "#b96f1c"))
        for k in range(14):
            y = .24-.48*(k+.5)/14; a = GA*k; rr = .13*math.sqrt(max(1-(y/.28)**2, .2))
            fruit.append(ball(f"date{i}_{k}", P(*(c+flat(a)*rr+UP*y)), [.11, .16, .11], ("#d98a22", "#eaa531", "#c4721a")[k % 3]))
    return done(t, "Date palm 8 m: trunk covered in old leaf bases, crown of 34 fronds (frond), six bunches of dates", fruit)


@piece("birch_tree")
def birch_tree():
    # 9 m: two slender white stems from one foot, drooping twigs
    W, W2, K = "#e8e3d6", "#d9d3c4", "#3f3833"
    t = Tree(6, W, W2, K)
    t.trunk([(0, -.1, 0, .30), (.02, .3, 0, .19), (.14, 2.2, .02, .15), (.08, 4.4, -.03, .12), (.2, 6.4, .02, .08), (.12, 8.5, 0, .045)])
    second = [(-.05, .05, 0, .15), (-.38, 1.4, .05, .12), (-.62, 3.4, .02, .095), (-1.0, 5.2, .1, .06), (-1.15, 6.6, .05, .045)]
    t.wood.append(line("stem2", second, W2, .04))
    stems = [t.stem, curve(second, 24)]; t.limbs += stems
    for n, st in enumerate(stems):
        for i in range(13 if n == 0 else 9):
            q = st[int(5+i*(len(st)*.55)/13)+i % 3]; d = flat(GA*i+n*1.5); r = float(q[3])
            t.wood.append(ball(f"scar{n}_{i}", P(*(q[:3]+d*r*.72)), [max(r*1.15, .08), .07+.04*(i % 2), max(r*1.15, .08)], K))
    for h, a, o, u in ((3.6, 1.2, 1.2, 1.3), (4.3, 3.9, 1.3, 1.2), (5.0, 5.6, 1.2, 1.2), (5.7, 2.6, 1.1, 1.2), (6.5, .3, .9, 1.1), (7.2, 4.4, .7, 1.0)):
        t.limb(h, a, o, u, .11, 0, .08)
    M = V(-.1, 5.8, 0)
    for i, p in enumerate(sphere(30, (-.15, 6.0, 0), (1.9, 2.7, 1.9), -.85, 2)):
        l = twig(t, p+V(t.r.uniform(-.2, .2), t.r.uniform(-.2, .2), t.r.uniform(-.2, .2)), .07, .045, .9, .16); o = unit(l[-1][:3]-M)
        t.leaf("oaktwig", "meadow", l[-1][:3], unit(V(o[0], 0, o[2]))-UP*.5, .8); t.leaf("oaktwig", "meadow", l[-5][:3], o+UP*.2, .72)
        if i % 2: t.leaf("curtain", "meadow", l[-2][:3], unit(V(o[0], 0, o[2])), .55)
    t.leaf("oaktwig", "meadow", t.stem[-1][:3], UP, .8)
    return done(t, "Silver birch 9 m: two white stems with dark scars, drooping twigs; leaves oaktwig and curtain (meadow)")


@piece("fir_tree")
def fir_tree():
    # 10 m: straight trunk, storeys of boughs, upright cones near the top
    t = Tree(9, "#6a4c38", "#775742", "#47342a")
    t.trunk([(0, -.1, 0, .42), (0, .4, 0, .28), (0, 3, 0, .22), (0, 6.5, 0, .13), (0, 9.7, 0, .05)])
    cones = []
    for k in range(10):
        y = 1.25+.84*k; u = k/10; long = 2.7*(1-u)**.8+.55; n = 6 if k < 5 else 5 if k < 8 else 4
        for i in range(n):
            a = math.tau*(i+.5*(k % 2))/n+.23*k+t.r.uniform(-.12, .12); d = flat(a); q = t.at(y)[:3]; s = long*t.r.uniform(.9, 1.07); f = lambda x: q+d*x*s+UP*(.22*x*x-.2*x)*s
            w = .085*(1-.45*u)
            t.wood.append(line(f"bough{k}_{i}", [(*f(0), w), (*f(.45), w*.75), (*f(.82), .05)], t.c[i % 2], .02))
            t.leaf("bough", "forest", f(.1)+UP*.03, d+UP*.06, s*.95)
            if k < 4: t.leaf("bough", "forest", f(.45), flat(a+.75), s*.55)
            if k >= 5 and i % 2 == 0: cones.append(ball(f"cone{k}_{i}", P(*(f(.45)+UP*(w*.6+.09))), [.13, .27, .13], "#9a6b3c"))
    for a in (0, 2.1, 4.2): t.leaf("bough", "forest", (0, 9.45, 0), UP+flat(a)*.35, .6)
    return done(t, "Fir 10 m: ten storeys of boughs (bough, forest), upright cones near the top", cones)


@piece("cypress_tree")
def cypress_tree():
    # 9 m: narrow column 1.6 m wide, short steep boughs hugging the stem
    t = Tree(15, "#6e5340", "#7b5e48", "#4a382b")
    t.trunk([(0, -.1, 0, .33), (0, .35, 0, .21), (0, 2.5, 0, .17), (0, 5.5, 0, .11), (0, 8.7, 0, .045)])
    W = lambda y: np.interp(y, [.8, 1.6, 3.2, 5.5, 7.5, 9], [.3, .62, .75, .55, .3, .08])
    for i in range(34):
        y = .85+i*.215; d = flat(GA*i); w = float(W(y+.6)); q = t.at(y)[:3]; e = q+d*w*.62+UP*.75
        m = q+d*w*.5+UP*.3
        t.wood.append(line(f"bough{i}", [(*q, .06), (*m, .048), (*e, .046)], t.c[i % 2], .03))
        s = .75+1.3*w
        t.leaf("tuft", "forest", e, d*.3+UP, s); t.leaf("tuft", "forest", m, d+UP*.6, s*.9)
    for y in (8.2, 8.55, 8.75): t.leaf("tuft", "forest", t.at(y)[:3], UP, .65)
    return done(t, "Cypress 9 m: narrow column of short steep boughs; leaves tuft (forest)")


@piece("redwood")
def redwood():
    # 40 m: great fluted red trunk bare to 17 m, short boughs high up
    t = Tree(19, "#a4583a", "#b06644", "#6e3826")
    t.trunk([(0, -1.2, 0, 3.0), (0, 1.0, 0, 2.2), (0, 4.5, 0, 1.75), (0, 16, 0, 1.4), (0, 28, 0, .9), (0, 38.6, 0, .24)])
    for i in range(7):
        d = flat(math.tau*i/7+.3); t.wood.append(line(f"buttress{i}", [(*(d*3.1), .35), (*(d*1.95+UP*1.5), .5), (*(d*1.2+UP*4.4), .35)], t.c[i % 2], .35))
    t.grooves(11, .5, 22, .2)
    for i in range(40):
        u = i/39; y = 17+21*u; a = GA*i; d = flat(a); q = t.at(y)[:3]; long = (6.2*(1-u)**.7+1.4)*t.r.uniform(.8, 1.15)
        m = q+d*long*.55-UP*long*.05; e = q+d*long+UP*long*.08
        t.wood.append(line(f"bough{i}", [(*q, .45-.2*u), (*m, .3-.08*u), (*e, .2)], t.c[i % 2], .15))
        s = 1.6+long*.42
        t.leaf("pinepad", "forest", e, d, s*1.15); t.leaf("pinepad", "forest", m+UP*.15, flat(a+1.3), s)
    for y in (37.2, 38.2, 38.8): t.leaf("pinepad", "forest", t.at(y)[:3], flat(y*3), 2.2)
    return done(t, "Redwood 40 m: fluted red trunk with buttressed foot, short boughs from 17 m up; leaves pinepad (forest)", wide=80)


@piece("baobab_tree_small")
def baobab():
    # 7 m: swollen bottle trunk, stubby branches in a flat crown
    t = Tree(23, "#b59a78", "#a98e6e", "#80694f")
    t.wood.append(lathe("trunk", [0, 0, 0], [[1.12, 0], [1.02, .35], [1.3, 1.3], [1.34, 2.1], [1.15, 3.0], [.78, 3.75], [.6, 4.2], [.52, 4.6], [.3, 4.85]], t.c[0]))
    for i in range(8):
        d = flat(math.tau*i/8+t.r.uniform(-.2, .2)); t.wood.append(line(f"foot{i}", [(*(d*1.33), .16), (*(d*1.02+UP*.25), .24), (*(d*.95+UP*1.0), .18)], t.c[0], .3))
    ends = []
    for i in range(7):
        d = flat(math.tau*i/7+t.r.uniform(-.2, .2)); o = 2.1*t.r.uniform(.85, 1.15); y = 5.5+t.r.uniform(-.2, .3)
        p = [(*(d*.2+UP*4.2), .36), (*(d*o*.5+UP*(y-.15)), .24), (*(d*o+UP*y), .16)]
        t.wood.append(line(f"limb{i}", p, t.c[i % 2], .15)); ends.append(curve(p, 9))
    p = [(0, 4.4, 0, .4), (.1, 5.4, 0, .26), (-.05, 6.2, .1, .16)]; t.wood.append(line("leader", p, t.c[0], .15)); ends.append(curve(p, 9))
    t.limbs += ends
    for i, l in enumerate(ends):
        e = l[-1][:3]; o = unit(V(e[0], 0, e[2])) if i < 7 else flat(1)
        for k, (turn, up_) in enumerate(((-1.0, .45), (.1, .75), (1.1, .35))):
            to = e+(o*math.cos(turn)+np.cross(UP, o)*math.sin(turn))*.85+UP*up_
            b = twig(t, to, .13, .07, .5, .02, .05)
            t.leaf("oaktwig", "meadow", b[-1][:3], unit(to-e)+UP*.3, 1.05); t.leaf("oaktwig", "meadow", b[-4][:3], flat(i*3+k*2)+UP*.5, .9)
    return done(t, "Small baobab 7 m: swollen bottle trunk, stubby forking branches, flat crown; leaves oaktwig", mat="log")


@piece("autumn_tree")
def autumn_tree():
    # 8 m: broad crown, gold with red on one side
    t = Tree(31, "#6e503a", "#7c5c44", "#4b372a")
    t.trunk([(0, -.1, 0, .58), (0, .35, 0, .36), (.06, 1.3, 0, .27), (0, 2.4, .03, .26), (0, 3.2, 0, .25)])
    for i, (h, o, u) in enumerate(((2.2, 2.1, 2.1), (2.5, 1.8, 2.4), (2.4, 2.0, 2.0), (2.7, 1.6, 2.6), (2.6, 1.9, 2.2))):
        t.limb(h, i*math.tau/5+.4, o, u, .2, 0, .15)
    t.limb(2.9, 2.0, .3, 3.6, .2, 0, .12)
    M = V(0, 4.9, 0)
    for i, p in enumerate(sphere(34, (0, 5.1, 0), (2.85, 2.3, 2.85), -.65, 4)):
        p = p+V(t.r.uniform(-.25, .25), t.r.uniform(-.2, .2), t.r.uniform(-.25, .25)); l = twig(t, p, .09, .042, .9); o = unit(l[-1][:3]-M)
        land = "tundra" if p[0]+p[1]*.3 > 2.3 else "forest"
        t.leaf("mapletwig", land, l[-1][:3], o+UP*.3, 1.35); t.leaf("mapletwig", land, l[-5][:3], np.cross(o, UP)*(1 if i % 2 else -1)+o*.6+UP*.3, 1.15)
    return done(t, "Autumn tree 8 m: broad forked crown; leaves mapletwig, gold (forest) and red (tundra)")


# ------------------------------------------------------------ bare trees
def fork(t, p0, d, long, r, depth, end):
    d = unit(d); j = lambda k: V(t.r.uniform(-1, 1), t.r.uniform(-.6, 1), t.r.uniform(-1, 1))*long*k
    mid = p0+d*long*.5+j(.16); p1 = p0+d*long+j(.1); tip = max(r*(.68 if depth else .3), end)
    t.wood.append(line(f"b{len(t.wood)}", [(*p0, r), (*mid, max(r*.82, end)), (*p1, tip)], t.c[len(t.wood) % 2], min(r*.5, .08)))
    if not depth: return
    u = unit(np.cross(d, V(t.r.uniform(-1, 1), t.r.uniform(-1, 1), t.r.uniform(-1, 1))))
    for k, (spread_, l, w) in enumerate(((.55, .78, .66), (-.75, .68, .55))):
        fork(t, p1 if k == 0 else (mid+p1)/2, d*math.cos(spread_)+u*math.sin(spread_)+UP*.18, long*l*t.r.uniform(.85, 1.15), max(r*w, end), depth-1, end)

def bole(t, trunk, buttresses, reach):
    t.trunk(trunk)
    for i in range(buttresses):
        d = flat(math.tau*i/buttresses+t.r.uniform(-.25, .25)); r = trunk[1][3]; l = reach*t.r.uniform(.85, 1.15)
        t.wood.append(line(f"foot{i}", [(*(d*(r+l)), .05), (*(d*(r+l*.35)+UP*.09), .1), (*(d*r*.55+UP*.75), .13)], t.c[i % 2], .09))


@piece("hollow_tree")
def hollow_tree():
    # 5 m: dead old tree, great twisted trunk with a hole facing front
    t = Tree(41, "#8a6e52", "#7a604a", "#33261d")
    bole(t, [(0, -.1, 0, .9), (0, .3, 0, .66), (.04, 1.1, 0, .55), (-.02, 1.9, 0, .48), (0, 2.5, 0, .42)], 7, .45)
    for k in range(6):  # cords twisting up the trunk
        a0 = math.tau*k/6+.55; p = []
        for j in range(5):
            u = j/4; y = .2+2.0*u; q = t.at(y); a = a0+u*.9
            if .6 < y < 1.9 and abs((a+math.pi) % math.tau-math.pi) < .75: a = .8 if (a+math.pi) % math.tau > math.pi else -.8
            p.append((*(q[:3]+flat(a)*q[3]*.86), q[3]*(.27-.05*u)))
        t.wood.append(line(f"cord{k}", p, t.c[(k+1) % 2], .09))
    for p0, d, long, r in (((-.15, 2.1, 0), (-1, .75, .15), 1.1, .25), ((.15, 2.2, 0), (1, .9, -.1), 1.05, .24), ((0, 2.35, -.05), (.15, 1, -.25), 1.1, .25), ((.05, 1.95, .1), (.7, .25, .8), .8, .14)):
        fork(t, V(*p0), V(*d), long, r, 3 if r > .2 else 2, .028)
    DK = "#2a1d15"
    t.wood.append(ball("hollow", [0, 1.22, .55], [.46, .98, .85], DK, mode="sub", blend=.04))
    rim = [(0, .68, .59, .08), (-.25, .95, .53, .085), (-.27, 1.35, .49, .08), (-.1, 1.72, .46, .075), (0, 1.84, .47, .07)]
    t.wood.append(line("lip_l", rim, t.c[1], .06)); t.wood.append(line("lip_r", [(-x, y, z, r) for x, y, z, r in rim], t.c[1], .06))
    return done(t, "Hollow dead tree 5 m: thick twisted trunk with a dark hole in front, bare forking limbs")


@piece("burnt_tree")
def burnt_tree():
    # 5 m: charred bare tree
    t = Tree(47, "#5a504a", "#6e625a", "#302925")
    bole(t, [(0, -.1, 0, .58), (0, .3, 0, .38), (.08, 1.0, 0, .28), (-.04, 1.8, .03, .23), (.02, 2.6, 0, .19)], 5, .75)
    for h, d, long, r, dep in ((1.55, (-1, .65, .2), 1.15, .13, 2), (2.1, (1, .75, .1), 1.05, .13, 2), (2.5, (-.5, 1, -.4), 1.05, .13, 3), (2.55, (.35, 1, .2), 1.1, .15, 3), (1.1, (.8, .5, -.7), .65, .085, 1)):
        fork(t, t.at(h)[:3], V(*d), long, r, dep, .028)
    q = t.at(1.3)[:3]; t.wood.append(line("broken", [(*q, .09), (*(q+V(.12, .08, .42)), .055)], t.c[1], .03))
    t.grooves(8, .15, 2.3, .045)
    return done(t, "Burnt tree 5 m: charred black trunk split with cracks, bare jagged limbs", cond="charred")


# ------------------------------------------------------------ bushes
def bush(seed, H, leaf_size, land, per, berry, colors, n_clusters, R):
    t = Tree(seed, "#7b5a3c", "#8a6844", "#54402c"); fruit = []; k = H/1.2
    t.wood.append(ball("stool", [0, .02*k, 0], [.22*k, .1*k, .22*k], t.c[0]))
    tips = []
    for i, p in enumerate(sphere(17, (0, .55*k, 0), (R, .6*k, R), -.35, seed)):
        p = p+V(t.r.uniform(-.06, .06), t.r.uniform(-.04, .04), t.r.uniform(-.06, .06))*k
        a = V(p[0]*.12, 0, p[2]*.12); m = V(p[0]*.45, p[1]*.55, p[2]*.45)
        pts = [(*a, .024*k), (*m, .017*k), (*p, .009*k)]
        t.wood.append(line(f"cane{i}", pts, t.c[i % 2], .006)); l = curve(pts, 9); o = unit(p-V(0, .45*k, 0))
        tips.append((l, o))
        side = l[11][:3]+np.cross(o, UP)*.2*k*(1 if i % 2 else -1)+o*.08*k+UP*.1*k
        t.wood.append(line(f"side{i}", [(*l[11][:3], .014*k), (*side, .008*k)], t.c[1], .004))
        t.leaf("oaktwig", land, p, o+UP*.3, leaf_size); t.leaf("oaktwig", land, side, unit(side-l[11][:3])+UP*.3, leaf_size*.9); t.leaf("oaktwig", land, l[9][:3], o+UP, leaf_size*.85)
    order = sorted(range(17), key=lambda i: (i*7) % 17)[:n_clusters]
    for n, i in enumerate(order):
        l, o = tips[i]; c = l[-2][:3]+o*.03*k
        for j in range(per):
            y = -(j+.5)/per*berry*1.9; a = GA*j+n
            fruit.append(ball(f"berry{n}_{j}", P(*(c+flat(a)*berry*.55*(0 if j == 0 else 1)+UP*y)), berry, colors[(n+j) % len(colors)]))
    return t, fruit

@piece("berry_bush")
def berry_bush():
    # 1.2 m high, 1.4 m wide
    t, f = bush(51, 1.2, .34, "forest", 5, .05, ("#c11f2c", "#a81526", "#d6323a"), 7, .62)
    return done(t, "Berry bush 1.2 m: many canes from one foot, clusters of red berries; leaves oaktwig (forest)", f, wide=4)

@piece("blueberry_bush")
def blueberry_bush():
    # 1 m high
    t, f = bush(62, 1.0, .28, "meadow", 5, .042, ("#3d4f94", "#53669f", "#2f3a78"), 8, .5)
    return done(t, "Blueberry bush 1 m: canes from one foot, clusters of blueberries; leaves oaktwig (meadow)", f, wide=4)


# ------------------------------------------------------------ small plants, modelled whole
@piece("moss_patch")
def moss_patch():
    # 60 cm across, 13 cm high
    G, G2, G3 = "#6f9a2c", "#88ae38", "#57801f"
    soil = [ball("earth", [0, 0, 0], [.6, .075, .46], "#6b5136"), ball("earth2", [.15, 0, .1], [.3, .065, .28], "#5f472f", blend=.02), bx("under", -.5, .5, -.2, 0, -.5, .5, "#5f472f", mode="sub")]
    moss = []
    for i, (x, z, w, h) in enumerate(((0, -.02, .25, .2), (-.17, .02, .2, .13), (.17, -.04, .2, .15), (-.07, .13, .17, .11), (.09, .12, .19, .12), (-.09, -.13, .19, .14), (.1, -.14, .16, .11), (.24, .08, .11, .07), (-.25, -.08, .1, .065), (.0, .19, .09, .05))):
        moss.append(ball(f"cushion{i}", [x, .015, z], [w, h, w*.92], (G, G2, G3)[i % 3], blend=.004))
    moss.append(bx("under", -.5, .5, -.2, 0, -.5, .5, G3, mode="sub"))
    stalks = []
    for i, (x, z, y) in enumerate(((-.04, .0, .165), (.02, -.05, .17), (-.16, .03, .125), (.19, -.03, .135), (.06, .13, .125), (-.09, -.13, .135), (.04, .02, .18))):
        tip = [x+.012*(i % 3-1), y, z+.008*(i % 2)]
        stalks += [rod(f"stalk{i}", [x, .03, z], tip, .0038, "#a8862f"), ball(f"cap{i}", tip, [.016, .022, .016], "#b2651f")]
    return "Moss patch 60 cm: low cushions of moss on a skin of earth, spore stalks", [layer("Soil", "soil", soil), layer("Moss", "moss", moss), layer("Herb", "herb", stalks)], {"setting": ["forest"]}


def blades(n, seed, H, spread_, foot, colors, r=.0065, lean=1.0):
    q = random.Random(seed); out = []
    for i in range(n):
        a = GA*i; u = math.sqrt((i+.5)/n); d = flat(a+q.uniform(-.3, .3)); b = flat(a)*foot*u
        h = H*q.uniform(.6, 1.0)*(1-.22*u); o = spread_*(.25+.75*u)*q.uniform(.7, 1.2)*lean
        m = b+d*o*.3+UP*h*.66; e = b+d*o+UP*h*(1-.22*u*q.random())
        out.append(line(f"blade{i}", [(*(b+UP*.004), r), (*m, r*.85), (*e, .005)], colors[i % len(colors)]))
    return out

def mound(c, w):
    return [ball("tuft", [0, 0, 0], [w, .06, w], c), bx("under", -w, w, -.1, 0, -w, w, c, mode="sub")]

@piece("tall_grass")
def tall_grass():
    # 1 m high clump
    g = blades(50, 3, .82, .42, .14, ("#7f9a3a", "#96ad45", "#6c8732", "#aab558"))
    seeds = []
    q = random.Random(8)
    for i in range(9):
        d = flat(GA*i+1); b = d*.05; h = q.uniform(.85, 1.0); o = .12+.22*q.random()
        m = b+d*o*.35+UP*h*.62; e = b+d*o*.85+UP*h*.93; tip = e+d*o*.28+UP*h*.1
        seeds += [line(f"stem{i}", [(*b, .0065), (*m, .0055), (*e, .005)], "#b9a060"), line(f"plume{i}", [(*e, .007), (*((e+tip)/2), .017), (*tip, .005)], "#d2b878")]
    return "Tall grass 1 m: clump of arching blades with feathery seed heads", [layer("Grass", "grass", g+mound("#6c7a32", .34)), layer("Straw", "straw", seeds)], {"setting": ["meadow"]}


@piece("reeds")
def reeds():
    # 1.6 m: cattails among long leaves
    g = blades(34, 5, 1.2, .34, .2, ("#6f8c3c", "#849c44", "#5c7a34", "#9a9a48"), .0095, .9)
    stems, heads = [], []
    q = random.Random(12)
    for i, (x, z, h) in enumerate(((-.19, .02, 1.33), (-.08, -.08, 1.12), (.0, .06, 1.55), (.1, -.03, 1.43), (.17, .09, 1.02), (.22, -.06, 1.24), (-.02, -.14, 1.3))):
        b = V(x*.55, .0, z*.55); e = V(x, h, z); d = unit(e-b)
        stems.append(rod(f"stem{i}", P(*b), P(*(e+d*.06)), .008, "#8a9446"))
        heads.append(rod(f"head{i}", P(*(e-d*.23)), P(*e), .027, ("#7d4a24", "#8e5a2e")[i % 2], round_=.9))
        stems.append(line(f"spike{i}", [(*(e+d*.04), .008), (*(e+d*.16), .005)], "#b59a58"))
    return "Reeds with cattails 1.6 m: long narrow leaves, seven brown seed heads", [layer("Grass", "grass", g+stems+mound("#5c6a30", .46)), layer("Herb", "herb", heads)], {"setting": ["swamp"]}


@piece("aloe_vera")
def aloe_vera():
    # 65 cm across, 50 cm high: thick channelled leaves with teeth
    cols = ("#5f9a4c", "#6ca856", "#538c46")
    leaves = []
    rows = [(7, .32, .36, .040, 0.0), (6, .2, .45, .036, .45), (4, .1, .49, .030, .2), (2, .035, .40, .024, 1.3)]
    n = 0
    for count, out, h, r, a0 in rows:
        for i in range(count):
            d = flat(a0+math.tau*i/count); s = np.cross(UP, d); inward = unit(-d*h+UP*out)
            p = [d*.025+UP*.03, d*(out*.55+.02)+UP*h*.38, d*out*1.0+UP*h*.72, d*out*1.13+UP*h]
            rr = [r*1.15, r, r*.6, .005]
            leaf = line("leaf", [(*p[k], rr[k]) for k in range(4)], cols[n % 3])
            groove = line("channel", [(*(p[k]+inward*rr[k]*1.35), rr[k]*.85) for k in (1, 2, 3)], "#83b866"); groove["mode"] = "sub"; groove["blend"] = .006
            teeth = []
            c = curve([(*p[k], rr[k]) for k in range(4)], 9)
            for j in (6, 11, 16, 21):
                q, w = c[j][:3], float(c[j][3])
                for side in (1, -1):
                    a = q+s*side*w*.6+inward*w*.35; teeth.append(rod(f"tooth{j}_{side}", P(*a), P(*(a+s*side*(w*.4+.014)+UP*.009)), .0038, "#d6dc9a"))
            leaves.append(grp(f"leaf{n}", [leaf, groove]+teeth)); n += 1
    leaves.append(ball("heart", [0, .035, 0], [.11, .07, .11], cols[2], blend=.01))
    return "Aloe vera 50 cm: rosette of thick channelled leaves with pale teeth", [layer("Herb", "herb", leaves)], {"setting": ["desert", "home"]}


@piece("succulent")
def succulent():
    # echeveria rosette 16 cm across
    B, B2, B3, PK = "#8cc4b4", "#9fd0c0", "#b4ddc8", "#d78e96"
    out = [ball("base", [0, .012, 0], [.05, .024, .05], B)]
    n = 0
    for count, length, width, pitch, y, col, a0 in ((9, .08, .042, 8, .012, B, 0), (8, .068, .038, 24, .019, B2, .35), (6, .052, .031, 42, .026, B, .1), (5, .038, .022, 60, .03, B3, .7), (3, .024, .014, 74, .032, B3, .2)):
        for i in range(count):
            w, L_ = width, length
            body = ball("blade", [0, 0, L_*.52], [w, w*.36, L_*.8], col)
            neck = ball("neck", [0, -.001, L_*.22], [w*.55, w*.34, L_*.5], col, blend=.006)
            tip = line("tip", [(0, 0, L_*.6, w*.27), (0, .002, L_*.86, w*.13), (0, .004, L_, .001)], col, .004)
            dip = ball("dip", [0, w*.36, L_*.55], [w*.8, w*.45, L_*.7], col, mode="sub", blend=.004)
            point = line("point", [(0, .0028, L_*.9, .0028), (0, .0045, L_*1.02, .001)], PK)
            out.append(grp(f"leaf{n}", [fine("f", [body, neck, tip, dip, point], 10)], at=[0, y, 0], rotate=[-pitch, round(math.degrees(a0+math.tau*i/count), 2), 0])); n += 1
    return "Echeveria succulent 16 cm: rosette of plump blue green leaves with pink points", [layer("Herb", "herb", out, rough=.55)], {"mount": "surface", "setting": ["home", "desert"]}


@piece("prickly_pear_cactus")
def prickly_pear():
    # 1 m: flat oval pads stacked and branching
    G, G2, S_, F = "#6e9a45", "#7eaa50", "#e3d6a4", "#c9b24a"
    q = random.Random(4); pads, spines = [], []
    def pad(n, base, tilt, yaw, w, h, th):
        """tilt: lean of the pad's long axis in its own plane (degrees), yaw: which way its face looks."""
        cz, sz_, cy, sy = cs(tilt), sn(tilt), cs(yaw), sn(yaw)
        ax = lambda u, v, d: V(base[0]+(u*cz-v*sz_)*cy+d*sy, base[1]+u*sz_+v*cz, base[2]-(u*cz-v*sz_)*sy+d*cy)
        pads.append(grp(n, [ball("blade", [0, h*.54, 0], [w, h*1.06, th], (G, G2)[len(pads) % 2]), ball("neck", [0, h*.2, 0], [w*.5, h*.45, th*.85], (G, G2)[len(pads) % 2], blend=.03)],
                        at=P(*base), rotate=[0, yaw, tilt]))
        for u, v in ((0, .78), (-.25, .62), (.25, .62), (0, .48), (-.27, .34), (.27, .34), (0, .2)):
            half = th/2*math.sqrt(max(1-(u/.5)**2-((v-.54)/.53)**2, .15))
            spines.append(rod(f"{n}s{len(spines)}", P(*ax(u*w, v*h, -half-.022)), P(*ax(u*w, v*h, half+.022)), .0048, S_))
        for a in (20, 55, 90, 125, 160):
            u, v = math.cos(math.radians(a))*w*.47, h*.54+math.sin(math.radians(a))*h*.5
            spines.append(rod(f"{n}e{a}", P(*ax(u, v, 0)), P(*ax(u*1.13, h*.54+(v-h*.54)*1.13, 0)), .0048, S_))
        return lambda u, v: ax(u*w, v*h, 0)
    a = pad("p0", (0, -.03, 0), 0, 5, .34, .44, .11)
    b = pad("p1", a(-.3, .83), 38, -15, .25, .34, .08)
    c = pad("p2", a(.28, .86), -28, 25, .27, .37, .085)
    d = pad("p3", b(-.12, .93), 6, 40, .14, .2, .055)
    pad("p4", b(-.43, .62), 68, -30, .12, .17, .05)
    e = pad("p5", c(.0, .95), -6, -25, .16, .23, .06)
    pad("p6", c(.42, .7), -62, 35, .17, .22, .06)
    pad("p7", e(.3, .85), -45, 15, .1, .14, .045)
    g = pad("p8", a(.45, .4), -70, -35, .16, .22, .065)
    fruit = [ball(f"fig{i}", P(*p), [.075, .1, .075], "#b8456a") for i, p in enumerate((d(.0, 1.02), e(-.3, .9)))]
    cut = bx("under", -1, 1, -.3, 0, -1, 1, G, mode="sub")
    return "Prickly pear cactus 1 m: flat oval pads branching, spine tufts, two red figs", [layer("Herb", "herb", pads+[cut], rough=.6), layer("Horn", "horn", spines), layer("Fruit", "fruit", fruit)], {"setting": ["desert"]}


@piece("barrel_cactus")
def barrel_cactus():
    # golden barrel 55 cm high: 18 ribs, spine clusters on their crests
    G, S_ = "#5d8c3e", "#efdc9a"
    body = [ball("core", [0, .23, 0], [.465, .54, .465], "#4a7432")]
    body += [ball(f"rib{i}", [0, .235, 0], [.56, .575, .115], G, rotate=[0, 30*i, 0], blend=.012) for i in range(6)]
    body.append(bx("under", -.5, .5, -.4, 0, -.5, .5, G, mode="sub"))
    spines = []
    for i in range(12):
        d0 = flat(math.pi/2+math.radians(30*i)); one = []; side = np.cross(UP, d0)
        for k, t_ in enumerate((-36, -10, 16, 42, 66)):
            t_ = t_+4*(i % 2); o = d0*cs(t_)*.277+UP*(.235+sn(t_)*.285); nz = unit(d0*cs(t_)/.28+UP*sn(t_)/.29); up_ = np.cross(nz, side)
            if up_[1] < 0: up_ = -up_
            for j, (sx, sy) in enumerate(((1, .45), (-1, .45), (.15, -1))):
                d = unit(nz*.75+side*sx*.7+up_*sy*.6)
                one.append(rod(f"s{i}_{k}_{j}", P(*(o-nz*.012)), P(*(o-nz*.012+d*.062)), .0042, S_))
        spines.append(grp(f"rib_spines{i}", one))
    crown = [ball("wool", [0, .502, 0], [.13, .055, .13], "#e2d3a0")]+[rod(f"c{i}", [0, .49, 0], P(*(flat(GA*i)*(.03+.004*i)+UP*(.575-.002*i))), .0038, S_) for i in range(16)]
    return "Golden barrel cactus 55 cm: dome of twelve ribs, clusters of pale spines, woolly crown", [layer("Herb", "herb", body, rough=.6), layer("Horn", "horn", spines+crown)], {"setting": ["desert"]}


# ------------------------------------------------------------ leaves
def lens(n, a, b, wide, th, c):
    """Pointed flat blade from a to b (x, z), at y 0, th thick."""
    a, b = V(a[0], 0, a[1]), V(b[0], 0, b[1]); l = np.linalg.norm(b-a); R_ = (l*l/4+wide*wide/4)/wide; off = R_-wide/2
    m = (a+b)/2; d = (b-a)/l; s = V(d[2], 0, -d[0])
    return grp(n, [cyl("one", P(*(m+s*off)), R_, th, c), cyl("two", P(*(m-s*off)), R_, th, c, mode="intersect")])

def maple(n, c, size, th=.009):
    s = size/.15; q = lambda x, z: (x*s, z*s)
    return [lens("mid", q(0, -.035), q(0, .085), .052*s, th, c),
            lens("l", q(.01, -.022), q(-.075, .042), .042*s, th, c), lens("r", q(-.01, -.022), q(.075, .042), .042*s, th, c),
            lens("bl", q(.012, -.014), q(-.055, -.038), .028*s, th, c), lens("br", q(-.012, -.014), q(.055, -.038), .028*s, th, c),
            rod("stalk", [0, 0, -.02*s], [.008*s, 0, -.075*s], .0042, "#8a4a22")]

@piece("autumn_leaves")
def autumn_leaves():
    # heap 75 cm across, 15 cm high
    cols = ("#d9552b", "#e8a524", "#c23a2e", "#e87a22", "#f0bd34", "#b8622a")
    q = random.Random(17); W, H = .29, .11
    out = [ball("heap", [0, 0, 0], [2*W, 2*H, 2*W*.85], "#a85f2a"), bx("under", -.6, .6, -.3, 0, -.6, .6, "#a85f2a", mode="sub")]
    n = 40
    for i in range(n):
        u = math.sqrt((i+.5)/n); a = GA*i; x, z = math.sin(a)*u*W*1.08, math.cos(a)*u*W*.9
        rho = min(math.hypot(x/W, z/(W*.85)), .96); y = max(H*math.sqrt(1-rho*rho), .006)+q.uniform(0, .012)
        nrm = unit(V(x/W**2, max(y, .02)/H**2, z/(W*.85)**2))
        rx = math.degrees(math.asin(max(-1, min(1, nrm[2]))))*.85+q.uniform(-12, 12); rz = -math.degrees(math.asin(max(-1, min(1, nrm[0]))))*.85+q.uniform(-12, 12)
        out.append(grp(f"leaf{i}", [grp("turn", maple("m", cols[(i*5+i//7) % 6], .14*q.uniform(.85, 1.15)), rotate=[0, round(q.uniform(0, 360)), 0])], at=P(x, y, z), rotate=[round(rx, 1), 0, round(rz, 1)]))
    return "Heap of autumn maple leaves 75 cm across, red, orange and yellow", [layer("Leaf", "leaf", out)], {"setting": ["forest", "park"]}


@piece("oak_leaf")
def oak_leaf():
    # one oak leaf 16 cm long, lying flat, halves slightly raised from the midrib
    G, V_, T = "#7d8f30", "#c2b35a", "#7a5a2e"
    th = .0028
    def half(side):
        sh = [lens("spine", (0, -.052), (0, .088), .044, th, G)]
        for i, (z0, x, z1, w) in enumerate(((-.036, .027, -.026, .019), (-.014, .05, .01, .027), (.019, .049, .047, .026), (.05, .031, .074, .02))):
            a, b = V(0, 0, z0), V(x, 0, z1); d = b-a; l = float(np.linalg.norm(d)); yaw = round(math.degrees(math.atan2(d[0], d[2])), 2)
            sh.append(grp(f"lobe{i}", [ball("blade", [0, 0, l*.6], [w, th*2.2, l*.85], G), cyl("root", [0, 0, l*.3], w*.34, th, G)], at=P(*a), rotate=[0, yaw, 0], blend=.003))
        sh.append(cyl("tip", [0, 0, .082], .013, th, G, blend=.006))
        sh.append(bx("keep", -.001, .2, -.05, .05, -.12, .2, G, mode="intersect"))
        veins = [rod(f"vein{i}", [0, th*.45, z0], [x*.8, th*.45, z1], .0011, V_) for i, (z0, x, z1) in enumerate(((-.036, .027, -.026), (-.014, .05, .01), (.019, .049, .047), (.05, .031, .074)))]
        return sh, veins
    s, v = half(1)
    one = grp("half", [grp("blade", s)]+v, rotate=[0, 0, 9])
    other = grp("half2", [grp("blade", [*half(-1)[0]])]+half(-1)[1], rotate=[0, 180, -9])
    # the second half is the first turned about its own midrib
    mir = grp("sides", [one], mirror="x")
    rib = [line("midrib", [(0, .002, -.05, .0026), (0, .002, .02, .0018), (0, .002, .082, .0009)], V_), line("stalk", [(0, .0015, -.045, .0028), (.002, .0025, -.065, .0024), (.008, .003, -.082, .0028)], T)]
    shapes = [fine("f", [mir]+rib, 10)]
    return "Oak leaf 17 cm: lobed blade folded a little along its midrib, veins and stalk", [layer("Leaf", "leaf", [grp("lift", shapes, at=[0, .0028, 0])])], {"mount": "surface", "setting": ["forest"]}


@piece("bird_nest_eggs")
def bird_nest_eggs():
    # nest 24 cm across, 9 cm high, three eggs
    T, T2, T3, IN = "#a98253", "#c49d66", "#8a653f", "#7d5c3b"
    bowl = shell("bowl", [[.045, .004], [.07, .012], [.09, .038], [.093, .062], [.087, .072]], .024, T3, floor=.02, inside=IN)
    q = random.Random(2); sticks = [bowl]
    R_ = lambda y: float(np.interp(y, [0, .012, .038, .062, .085], [.055, .078, .1, .103, .09]))
    for i in range(52):
        y = .014+.064*((i*.618) % 1); a0 = GA*i; span = q.uniform(1.1, 1.9); dy = q.uniform(.018, .042)*(1 if i % 2 else -1); pts = []
        for k in (0, .5, 1):
            a = a0+span*k; h = min(max(y+dy*(k-.5), .006), .084); r = R_(h)+(.012 if k != .5 else -.002)+q.uniform(-.004, .004)
            pts.append((math.sin(a)*r, h, math.cos(a)*r, .0028))
        sticks.append(line(f"t{i}", pts, (T, T2, T, T3)[i % 4]))
    for i in range(10):
        a0 = math.tau*i/10; y = .072+.004*(i % 3)
        sticks.append(line(f"rim{i}", [(math.sin(a0+k*.55)*r, y+dy, math.cos(a0+k*.55)*r, .0028) for k, r, dy in ((0, .098, -.006), (1, .082+.006*(i % 2), .005), (2, .096, .002*(i % 3)))], (T2, T)[i % 2]))
    for i in range(12):
        a = GA*i+.4; y = .022+.055*((i*.618) % 1)
        sticks.append(rod(f"poke{i}", P(math.sin(a)*.085, y, math.cos(a)*.085), P(math.sin(a+.55)*.13, y+q.uniform(-.008, .024), math.cos(a+.55)*.13), .0022, (T2, T)[i % 2]))
    sticks = [fine("f", [grp("all", sticks)], 10)]
    egg = [[.004, -.033], [.016, -.029], [.0235, -.016], [.0245, -.002], [.021, .015], [.013, .028], [.004, .033]]
    eggs = []
    for i, (x, z, yaw) in enumerate(((-.025, .012, -35), (.026, .016, 30), (.004, -.026, 100))):
        eggs.append(fine(f"egg{i}", [grp("e", [lathe("shape", [0, 0, 0], egg, ("#efe6cf", "#e6ddc4", "#f2ead6")[i])], at=[x, .049, z], rotate=[78, yaw, 0])], 10))
    return "Bird nest 25 cm woven of twigs with three speckle free eggs", [layer("Straw", "straw", sticks), layer("Shell_eggs", "shell", eggs, rough=.45)], {"mount": "surface", "setting": ["forest"], "parts": {"eggs": part(["Shell_eggs"], "loose")}}


run(__file__)
