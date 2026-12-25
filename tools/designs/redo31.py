"""REDO31: pineapple, broccoli, carrot, radish, lettuce, salad; mushroom, walnut, grapefruit, ice cream, poppy, clover.
Usage: python tools/designs/redo31.py [name ...]   (writes the candidate; no name: all)
Everything is drawn in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L
from he01 import R, euler, rot, curve
from people import unit, V
from redo15 import el, sub, tube, inlay, lathe_y, pinterp, leaf
from redo24 import lowest, basis, strip, put, turn, count
from redo10 import poly

FOOD = ("pineapple", "broccoli", "carrot", "radish", "lettuce", "salad", "mushroom", "walnut", "grapefruit", "ice_cream")
DIRS = {**{n: "food/props/food/"+n for n in FOOD}, **{n: "everyday/props/nature/"+n for n in ("poppy", "clover")}}
CAND = {n: "c02" for n in DIRS}
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
def lay(n, shapes, rough, y=0.0): return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough)

def Ry(a): return rot([0, a, 0])
def facing(d, hint=(0, 0, 1)):
    """Rotation with local y along d."""
    y = unit(V(d)); z = V(hint); z = z-y*(z@y)
    if np.linalg.norm(z) < 1e-4: z = V(1, 0, 0)-y*y[0]
    z = unit(z); return np.column_stack([np.cross(y, z), y, z])

def sheet(n, fn, strands, steps, r, col, blend=.25, rmin=.45, edge=None):
    """A leaf or petal as splines side by side: fn(q, t) is the point at q across (-1..1), t along (0..1)."""
    kids = []
    for k in range(strands):
        q = -1+2*k/(strands-1)
        pts = []
        for j in range(steps):
            t = j/(steps-1)
            f = rmin+(1-rmin)*math.sin(math.pi*min(.93, max(.07, t)))
            pts.append((*fn(q, t), r*f))
        kids.append(tube(f"strand{k}", pts, edge if edge and k in (0, strands-1) else col, blend if k else 0))
    return grp(n, kids)

# ================================================================ pineapple
@piece
def pineapple():
    GROOVE, GOLD, GOLD2, OLIVE, EYE, EYE2, TIP = "#6f5a1a", "#d8931a", "#e8a922", "#a98a22", "#c47a18", "#a4882a", "#9a7422"
    prof = [(0, 0), (3.0, .15), (4.55, 1.3), (5.45, 4.0), (5.75, 8.0), (5.45, 12.0), (4.5, 15.4), (3.0, 17.4), (1.6, 18.0), (0, 18.1)]
    body = [lathe_y("body", prof, GROOVE)]
    N = 12
    rows = [1.15, 2.4, 3.75, 5.2, 6.7, 8.25, 9.8, 11.35, 12.85, 14.3, 15.6, 16.75]
    for i, y in enumerate(rows):
        r = pinterp(prof, y)
        dr = (pinterp(prof, y+.25)-pinterp(prof, y-.25))/.5
        nr = unit(V(0, -dr, 1.0)); up = unit(np.cross(nr, V(1, 0, 0))); right = V(1, 0, 0)
        M = np.column_stack([right, up, nr])
        s = min(2.45, 2*math.pi*r/N*.86)
        p = V(0, y, r)+nr*.05
        green = i in (0, 1, 10, 11)
        diamond = euler(M @ rot([0, 0, 45]))
        eye = [box("pad", R(p), R((s*.82, s*.82, .75)), OLIVE if green else GOLD, rotate=diamond, round=.45),
               el("boss", p+nr*.22, (s*.82, s*.7, .72), GOLD if green else GOLD2, rotate=euler(M), blend=.18),
               sub(el("cup", p+nr*.72-up*.02, (s*.42, s*.3, .3), EYE2 if green else EYE, rotate=euler(M)), blend=.14),
               tube("bract", [(*(p+nr*.3-up*s*.2), .24), (*(p+nr*.66+up*s*.04), .15), (*(p+nr*.78+up*s*.34), .04)], TIP, .08)]
        body.append(turn(f"row{i}", eye, N, phase=i*(180/N)+i*1.5))
    # crown
    LF, LF2, LF3 = "#628657", "#7d9c62", "#4d6f48"
    def blade(n, base, ln, a0, a1, w, col):
        pts = [V(0, 0, base)]; k = 7
        for j in range(1, k):
            a = math.radians(a0+(a1-a0)*((j-.5)/(k-1))**1.7)
            pts.append(pts[-1]+V(0, math.cos(a), math.sin(a))*ln/(k-1))
        rows_ = []
        for side, rr in ((0, .48), (1, .34), (-1, .34)):
            q = []
            for j, p in enumerate(pts):
                t = j/(k-1); ww = w*(1-t**1.6)*(.75+.5*math.sin(math.pi*min(1, t*1.3)))
                a = math.radians(a0+(a1-a0)*t**1.7); inward = V(0, math.sin(a), -math.cos(a))
                q.append((*(p+V(side*ww*.62, 0, 0)+inward*abs(side)*ww*.3+V(0, 17.6, 0)), max(.05, rr*(1-t*.82))))
            rows_.append(tube(f"edge{side}", q, col, .3 if side else 0))
        return grp(n, rows_)
    crown = [el("heart", (0, 17.9, 0), (3.2, 2.2, 3.2), LF3)]
    rings = ((7, 7.2, 55, 118, 1.9, 1.45, LF3, 0), (7, 9.3, 38, 88, 1.85, 1.15, LF, 27), (6, 11.4, 23, 62, 1.7, .8, LF, 8),
             (5, 13.0, 12, 40, 1.45, .45, LF2, 45), (4, 13.6, 4, 20, 1.2, .2, LF2, 12))
    for i, (n, ln, a0, a1, w, base, col, ph) in enumerate(rings):
        crown.append(turn(f"rosette{i}", [blade("leaf", base, ln, a0, a1, w, col)], n, phase=ph))
    crown.append(tube("spike", [(0, 18, 0, .75), (.1, 25, .1, .4), (.35, 31.3, .25, .05)], LF2, .2))
    about = "Mass: a barrel of 19 cm with twelve rows of twelve eyes shifted half a step each row, so they run in crossing spirals: a diamond pad, a boss with a shallow cup and a pointed bract. Crown: five rosettes of stiff channelled leaves curling outward."
    return about, tags("pineapple"), [lay("Fruit", body, .6), lay("Leaf", crown, .65)]

# ================================================================ broccoli
@piece
def broccoli():
    STEM, STEM2, CUT, HEAD, HEAD2, GRAIN, GRAIN2 = "#9dbc5c", "#8aad4b", "#c6d690", "#447530", "#4c8034", "#528634", "#5a8e37"
    rng = random.Random(3)
    trunk = [lathe_y("trunk", [(0, 0), (1.75, .03), (2.0, .3), (1.82, 1.6), (1.78, 3.6), (2.05, 5.6), (2.45, 7.0), (1.6, 8.6), (0, 9.0)], STEM),
             sub(el("heart_pit", (.15, -.22, -.1), (1.3, .7, 1.1), CUT), blend=.2),
             cyl("cut_face", [0, .06, 0], 1.66, .14, CUT, round=.3)]
    for i, (a, h0, h1, r) in enumerate(((10, .7, 8.2, .36), (62, 2.2, 7.6, .28), (118, .6, 7.0, .4), (171, 1.6, 8.0, .3), (228, .9, 7.4, .38), (290, 2.6, 8.3, .3), (335, 1.2, 6.6, .26))):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        trunk.append(tube(f"rib{i}", [(1.55*s, h0, 1.55*c, .1), (1.62*s, (h0+h1)/2, 1.62*c, r), (2.2*s, h1, 2.2*c, r*.8)], STEM2 if i % 2 else STEM, .35))
    for i, (a, h, s_) in enumerate(((40, 3.4, 1.0), (205, 4.6, .8))):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        trunk.append(tube(f"nub{i}", [(1.5*s, h-.9, 1.5*c, .6*s_), (2.1*s, h+.2, 2.1*c, .35*s_), (2.55*s, h+1.3, 2.55*c, .1)], STEM2, .25))
    def lump(n, d, seed, col, gc):
        r = random.Random(seed)
        kids = [el("dome", (0, 0, 0), (d, d*.82, d), col)]
        for i in range(12):
            a = i*2.39996+r.uniform(-.5, .5); h = 1-(i+r.uniform(0, .8))/12.8; q = math.sqrt(max(0, 1-h*h))
            g = d*r.uniform(.15, .3); o = r.uniform(.43, .49)
            kids.append(el(f"grain{i}", (d*o*q*math.cos(a), d*o*.84*h, d*o*q*math.sin(a)), (g, g*r.uniform(.75, 1.0), g*r.uniform(.8, 1.15)), gc if i % 3 else col, blend=.13))
        return grp(n, kids)
    def floret(n, c, rr, seed, col, gc):
        c = V(c); axis = unit(c-V(0, 4.6, 0)); M = facing(axis); r = random.Random(seed)
        kids = [el("core", (0, -.1, 0), (rr*1.62, rr*1.3, rr*1.62), col),
                put("top", [lump("l", rr*.95, seed+1, col, gc)], (.1*rr, rr*.56, -.06*rr), (r.uniform(-12, 12), r.uniform(0, 180), r.uniform(-12, 12)))]
        for ring_, (m, polar, d) in enumerate(((5, 47, .86), (8, 86, .68))):
            p = math.radians(polar)
            one = put("tilted", [lump("l", rr*d, seed+2+ring_, col, gc)], (0, rr*.76*math.cos(p), rr*.76*math.sin(p)), (polar*.85, 0, 0))
            kids.append(turn(f"ring{ring_}", [one], m, phase=r.uniform(0, 60)))
        return grp(n, kids, at=R(c), rotate=euler(M))
    heads = [((.2, 13.0, -.2), 3.5), ((4.1, 11.0, 1.1), 2.9), ((.9, 10.8, 4.0), 2.75), ((-3.5, 11.3, 2.2), 3.0), ((-4.0, 10.2, -2.0), 2.55), ((.1, 10.9, -4.0), 2.95), ((3.5, 10.0, -2.7), 2.4)]
    out = []
    for i, (c, rr) in enumerate(heads):
        c = V(c); mid = V(c[0]*.45, 7.6, c[2]*.45)
        if i:
            trunk.append(tube(f"branch{i}", [(c[0]*.1, 4.6, c[2]*.1, 1.35), (*mid, 1.05), (*(c+V(0, -1.0, 0)), .95)], STEM, .5))
            for k, da in enumerate((-1.3, 1.3)):
                e = c+V(da*c[2]/4, -.4, -da*c[0]/4)
                trunk.append(tube(f"twig{i}_{k}", [(*mid, .7), (*e, .5)], STEM, .4))
        out.append(floret(f"floret{i}", c, rr, 40+i*7, HEAD if i % 2 else HEAD2, GRAIN if i % 2 else GRAIN2))
    trunk.append(tube("branch0", [(0, 6, 0, 1.6), (.2, 10.6, -.2, 1.4)], STEM, .5))
    about = "Mass: a pale ribbed trunk cut flat below, forking into six branches with twigs; seven unlike domed florets leaning outward, each a core with knobbly lumps of fine grain."
    return about, tags("broccoli"), [lay("Vegetable", trunk+out, .7)]

# ================================================================ carrot
@piece
def carrot():
    OR, OR2, ORD, ROOTC, CROWN, GS, GL, GL2 = "#f2791a", "#e66d12", "#d85e0c", "#e9a860", "#7c8c30", "#679a2e", "#3f8a2a", "#54a032"
    pts = [(-10.2, .2, .7, .1), (-8.8, .36, .42, .36), (-5.6, .82, .02, .82), (-1.0, 1.32, -.2, 1.32), (3.8, 1.68, -.08, 1.66), (7.2, 1.86, .05, 1.86), (8.5, 1.9, .06, 1.72)]
    pts = [(x, y*1.18, z, r*1.18) for x, y, z, r in pts]
    root = [tube("root", pts, OR), el("shoulder", (8.35, 2.24, .06), (2.9, 4.3, 4.3), OR, blend=.55),
            sub(el("crown_dip", (10.15, 2.55, .06), (1.0, 2.2, 2.2), ORD), blend=.35)]
    c = curve([p[:3] for p in pts], 12); rr = np.interp(np.linspace(0, len(pts)-1, len(c)), range(len(pts)), [p[3] for p in pts])
    rng = random.Random(5)
    for i, (x, th0, span) in enumerate(((6.7, -30, 90), (5.4, 60, 70), (3.6, -70, 80), (2.2, 10, 95), (.3, 50, 80), (-1.4, -40, 90), (-3.3, 20, 75), (-5.0, -15, 100), (-6.8, 40, 80))):
        k = int(np.argmin(np.abs(c[:, 0]-x))); p, r = c[k], rr[k]
        line = []
        for j in range(5):
            th = math.radians(th0+span*(j/4-.5)); xx = x+rng.uniform(-.14, .14)
            line.append((xx, p[1]+(r+.03)*math.cos(th), p[2]+(r+.03)*math.sin(th), (.02, .1, .13, .1, .02)[j]))
        root.append(sub(tube(f"crease{i}", line, ORD), blend=.16))
    root += [tube("whisker", [(-10.1, .22, .68, .11), (-11.0, .12, 1.15, .07), (-11.6, .1, 1.1, .05), (-12.2, .12, 1.5, .02)], ROOTC, .1)]
    for i, (x, y, z, dx, dz) in enumerate(((-6.4, .65, .85, -.9, .6), (-2.8, 1.45, 1.25, -.8, .5), (1.5, 2.0, -1.85, -.7, -.6))):
        root.append(tube(f"hair{i}", [(x, y, z, .08), (x+dx*.6, y-.25, z+dz*.5, .06), (x+dx, y-.45, z+dz*.9, .02)], ROOTC))
    def frond(n, ln, lift, col, seed):
        r = random.Random(seed)
        def at(t): return V(ln*t, ln*(math.sin(math.radians(lift))*t-.16*t*t), 0)
        kids = [tube("stalk", [(*at(t), .34-.24*t) for t in (0, .25, .5, .75, .98)], GS)]
        for j, (t, l) in enumerate(((.38, .34), (.55, .31), (.72, .24), (.86, .17))):
            for s in (1, -1):
                o = at(t+r.uniform(-.02, .02)); d = unit(V(.72, r.uniform(-.05, .22), .7*s)); e = o+d*ln*l
                m = o+d*ln*l*.5
                leafl = [tube("pinna", [(*o, .16), (*m, .32), (*e, .11)], col, 0)]
                for k, u in enumerate((.46,)):
                    q = o+d*ln*l*u
                    for s2 in (1, -1):
                        d2 = unit(d*.6+unit(np.cross(d, V(0, 1, 0)))*s2*.8)
                        leafl.append(tube(f"tooth{k}{s2}", [(*q, .2), (*(q+d2*ln*l*.3), .1)], col, .12))
                kids.append(grp(f"pair{j}{s}", leafl, blend=.05))
        e = at(1.08)
        kids.append(tube("end", [(*at(.86), .2), (*at(.97), .34), (*e, .12)], col))
        for s in (1, -1):
            kids.append(tube(f"end{s}", [(*at(.92), .22), (*(at(1.02)+V(0, .1, s*ln*.08)), .11)], col, .12))
        return grp(n, kids)
    base = V(9.4, 2.5, .06)
    top = [el("crown", base+V(.0, 0, 0), (1.3, 1.9, 1.9), CROWN)]
    for i, (yaw, lift, roll, ln, col, seed) in enumerate(((4, 46, 8, 9.6, GL, 1), (38, 26, -25, 8.4, GL2, 2), (-36, 30, 22, 8.8, GL2, 3), (-10, 66, -12, 7.8, GL, 4), (22, 58, 35, 7.0, GL2, 5), (-62, 8, -5, 6.4, GL, 6), (58, 6, 10, 6.0, GL, 7))):
        top.append(grp(f"frond{i}", [grp("rolled", [frond("f", ln, lift, col, seed)], rotate=[roll, 0, 0])], at=R(base+V(0, .15, 0)), rotate=[0, yaw, 0]))
    turned = lambda k: [grp("lie", k, rotate=[0, 24, 0])]
    low = min(lowest([put("t", root[:3], rotate=(0, 24, 0))], -11, 11, -5.5, 5.5, 40), .06)
    about = "Mass: a carrot 20 cm long lying down: round shoulders with a crown dip, a long taper with shallow cross creases, fine hairs and a whisker root; a top of seven toothed fronds."
    return about, tags("carrot"), [lay("Vegetable", turned(root), .5, -low), lay("Leaf", turned(top), .7, -low)]

# ================================================================ radish
@piece
def radish():
    RED, WHITE, ROOTC, STK, STK2, G, G2, RIB = "#d01f4a", "#f4ede4", "#e6cfc2", "#a9c060", "#b8667a", "#4a9a2c", "#3f8a26", "#b7d683"
    prof = [(0, -2.55), (.3, -2.45), (.85, -2.15), (1.65, -1.6), (2.25, -.7), (2.4, .3), (2.15, 1.25), (1.5, 1.95), (.75, 2.3), (0, 2.42)]
    body = [lathe_y("bulb", prof, RED), el("cheek", (.14, .05, .08), (4.55, 4.3, 4.45), RED, blend=.4)]
    fruit = body+[inlay("white_tip", body, [el("tipzone", (0, -2.8, 0), (3.8, 3.0, 3.8), WHITE), el("tz2", (.5, -1.9, .4), (1.4, 1.3, 1.4), WHITE)], WHITE, .012, .05),
                  tube("root", [(0, -2.4, 0, .3), (.1, -3.1, .05, .13), (-.05, -3.8, .1, .08), (.25, -4.6, .0, .06), (.2, -5.5, .2, .07)], ROOTC, .15),
                  sub(el("neck_dip", (0, 2.75, 0), (1.9, .9, 1.9), "#a0163a"), blend=.3)]
    for i, (y, a0, a1) in enumerate(((.7, 20, 75), (-.3, 190, 250), (1.3, 120, 160))):
        line = []
        for j, a in enumerate(np.linspace(a0, a1, 4)):
            r = pinterp(prof, y)+.04
            line.append((r*math.sin(math.radians(a)), y+.03*j, r*math.cos(math.radians(a)), (.015, .06, .06, .015)[j]))
        fruit.append(sub(tube(f"line{i}", line, "#a8143a"), blend=.09))
    TILT = [0, 0, -52]; M = rot(TILT)
    low = lowest([put("t", body[:1], rotate=TILT)], -3, 3, -3, 3)
    ctr = V(-1.6, -low, 0)
    neck = ctr+M@V(0, 2.15, 0)
    tail = ctr+M@V(0, -2.4, 0)
    fruit_put = [put("lie", fruit[:-4]+[x for x in fruit[-4:] if x["name"] != "root"], ctr, TILT),
                 tube("root", [(*(tail-M@V(0, -.25, 0)), .3), (*(tail+V(-.7, -.45, .1)), .13), (tail[0]-1.6, .16, .5, .09), (tail[0]-2.5, .12, .35, .06), (tail[0]-3.2, .14, .9, .07)], ROOTC, .15)]
    plant = []
    def blade(n, ln, wd, seed, col):
        r = random.Random(seed)
        def fn(q, t):
            w = wd*(math.sin(math.pi*min(1, t*.9+.07))**.7)*(.55+.55*t)
            if t > .9: w *= 1-((t-.9)/.1)**2*.55
            notch = 1+(.17*math.sin(t*19+seed) if abs(q) > .7 else 0)
            x = ln*t-(.45*wd*q*q if t > .7 else 0)+(.6*wd*(1-q*q) if t > .93 else 0)*.3
            return (x, .28*w*q*q-.06*ln*t*t+(.16*math.sin(t*13+q*3+seed) if abs(q) > .6 else 0), w*q*notch)
        kids = [sheet("blade", fn, 9, 7, .29, col, .3, .45),
                tube("midrib", [(*(V(fn(0, t))+V(0, .2, 0)), .24*(1-t*.8)) for t in (0, .2, .4, .6, .8, .93)], RIB, .08)]
        for k, t in enumerate((.25, .45, .63)):
            for s in (1, -1):
                kids.append(tube(f"vein{k}{s}", [(*(V(fn(0, t))+V(0, .2, 0)), .11), (*(V(fn(s*.45, t+.13))+V(0, .2, 0)), .08), (*(V(fn(s*.8, t+.21))+V(0, .16, 0)), .03)], RIB, .06))
        return grp(n, kids)
    up = M@V(0, 1, 0)
    for i, (end, yaw, pitch, roll, ln, wd, col) in enumerate((((4.6, 7.6, .2), 0, 22, 35, 6.4, 2.1, G), ((2.2, 8.6, -2.0), 55, 40, 60, 5.6, 1.8, G2), ((3.6, 5.2, 2.6), -45, 2, 25, 5.6, 1.9, G2),
                                                              ((1.0, 9.0, 1.0), -15, 60, 70, 4.6, 1.55, G), ((5.2, 4.0, -2.2), 35, -6, 12, 5.0, 1.7, G), ((.6, 7.0, -.9), 150, 52, 30, 3.6, 1.25, G2))):
        end = V(end)+ctr*V(1, 0, 0)*.0
        p1 = neck+up*1.6+(end-neck)*.2
        plant.append(tube(f"petiole{i}", [(*(neck-up*.2), .42), (*p1, .3), (*end, .22)], STK2 if i < 2 else STK, .12))
        plant.append(grp(f"leaf{i}", [grp("t", [grp("roll", [blade("b", ln, wd, i+2, col)], rotate=[roll, 0, 0])], rotate=[0, 0, pitch])], at=R(end-V(.1, .1, 0)), rotate=[0, yaw, 0]))
    plant.append(el("neck_tuft", neck+up*.15, (1.3, .9, 1.3), STK, rotate=TILT))
    turned = lambda k: [grp("face", k, rotate=[0, -20, 0])]
    about = "Mass: one radish lying on its side, 4.8 cm: a round bulb drawing to a white pointed tip and a long thin root; six notched leaves with pale ribs on their own stalks."
    return about, tags("radish"), [lay("Vegetable", [grp("small", turned(fruit_put), size=.91)], .35), lay("Leaf", [grp("small", turned(plant), size=.91)], .7)]

# ================================================================ lettuce
def bez(a, b, c, t): return tuple((1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c))

def frill_leaf(n, p0, p1, p2, half, amp, strands, r, col, rib=None, ph=0.0, wrap=True, steps=10, cup=.3, edge=None, frill=0.0):
    """A ruffled leaf growing along the curve p0-p1-p2 given as (out, up): half width `half`, waved edges and tip.
    wrap: it bends round the y axis (a leaf of a head); else it is cupped by `cup`."""
    def fn(q, t):
        tt = t*(1-.2*q*q*t**2)
        o, u = bez(p0, p1, p2, tt); o2, u2 = bez(p0, p1, p2, min(1, tt+.02)); o1, u1 = bez(p0, p1, p2, max(0, tt-.02))
        d = unit(V(u2-u1, -(o2-o1)))          # outward normal in (out, up)
        w = half*(.22+.78*math.sin(math.pi*min(1, t*.62+.04))**.8)
        wave = amp*(abs(q)**2.2*math.sin(t*11+ph+(1.9 if q > 0 else 0))*min(1, t*2) + .85*t**3*math.sin(q*5.5+ph*1.7) + .3*t*math.sin(q*3.5+t*11+ph))
        o_ = o+wave*d[0]; u_ = u+wave*d[1]
        if wrap:
            a = q*w/max(o, half*.85)
            return (o_*math.sin(a), u_, o_*math.cos(a))
        return (q*w, u_-cup*w*q*q*d[1], o_-cup*w*q*q*d[0])
    kids = [sheet("blade", fn, strands, steps, r, col, r*1.3, .92, edge)]
    if frill:
        walk = [(-1, t) for t in np.linspace(.25, .9, 5)]+[(q, 1.0) for q in np.linspace(-1, 1, 15)]+[(1, t) for t in np.linspace(.9, .25, 5)]
        pts = []
        for i, (q, t) in enumerate(walk):
            a = V(fn(q, t)); du = V(fn(q, min(1, t)))-V(fn(q, t-.08)); dv = V(fn(min(1, q+.08), t))-V(fn(max(-1, q-.08), t))
            nr = unit(np.cross(dv, du))
            k = (1, .15, -1, -.15)[i % 4]*(1+.35*math.sin(i*1.7+ph))
            pts.append((*(a+nr*frill*.85*k+unit(du)*frill*.35*((i % 2)-.3)), r*.62))
        kids.append(tube("frill", pts, edge or col, r*.7))
    if rib:
        def on(q, t, lift):
            x, y, z = fn(q, t); l = math.hypot(x, z) or 1
            return (x+x/l*lift, y, z+z/l*lift)
        kids.append(tube("midrib", [(*on(0, t, r*.85), v) for t, v in ((.02, 1.8), (.2, 1.45), (.42, .95), (.65, .5), (.85, .18))], rib, .3))
        for i, (t0, sg) in enumerate(((.18, 1), (.18, -1), (.45, 1), (.45, -1))):
            kids.append(tube(f"vein{i}", [(*on(0, t0, r*1.0), .42), (*on(sg*.34, t0+.19, r*.95), .28), (*on(sg*.66, t0+.32, r*.9), .09)], rib, .22))
    return grp(n, kids)

@piece
def lettuce():
    DARK, DARK2, MID, MID2, PALE, HEART, RIB, RIB2, CUTC = "#4f9a26", "#5da52c", "#74b232", "#84bd3a", "#a9ce56", "#d3e48a", "#cfe397", "#e6edb8", "#e3e4bc"
    kids = [lathe_y("stem", [(0, 0), (2.2, .05), (2.6, .5), (2.6, 2.0), (1.6, 4.0), (0, 4.6)], CUTC), sub(el("core_dip", (0, -.1, 0), (2.4, .55, 2.4), "#c9cd94"), blend=.2),
            el("core", (0, 7.5, 0), (7.0, 9.5, 7.0), HEART)]
    def leaf_at(n, yaw, *a, **k): return grp(n, [frill_leaf("f", *a, **k)], rotate=[0, yaw, 0])
    for i, yaw in enumerate((8, 82, 150, 224, 291)):
        h = (10.5, 13.0, 9.5, 12.0, 11.0)[i]
        kids.append(leaf_at(f"outer{i}", yaw, (1.4, 1.2), (12.5+.4*(i % 2), 1.2), (11.0+.6*(i % 3), h), 6.4, .95, 11, .8, DARK if i % 2 else DARK2, RIB, i*2.1, edge=MID2, frill=.7, steps=7))
    for i, yaw in enumerate((45, 137, 215, 320)):
        kids.append(leaf_at(f"mid{i}", yaw, (1.2, 2.0), (10.8, 3.5), (6.3+.7*(i % 2), 16.2+.8*(i % 3)), 5.6, .85, 10, .75, MID if i % 2 else MID2, RIB, i*1.3+1, edge=PALE, frill=.65, steps=7))
    for i, yaw in enumerate((5, 118, 250)):
        kids.append(leaf_at(f"inner{i}", yaw, (.8, 3.0), (8.2, 6.0), (2.2+.5*i, 17.0-.7*i), 4.4, .65, 8, .72, PALE, RIB2, i*2.7+2, edge=HEART, frill=.5, steps=7))
    for i, yaw in enumerate((70, 190, 305)):
        kids.append(leaf_at(f"heart{i}", yaw, (.6, 6.0), (4.6, 10), (.7, 15.2-.6*i), 3.0, .4, 7, .66, HEART, None, i*3.1, steps=6))
    about = "Mass: a round head of lettuce: a cut stem and fifteen leaves wrapping round a pale heart, the outer ones splaying open, each with waved edges and top, a broad pale mid rib and side veins."
    return about, tags("lettuce"), [lay("Vegetable", kids, .55)]

# ================================================================ salad
@piece
def salad():
    WH, WH2 = "#f2f0ea", "#e4e2da"
    bowl = [lathe_y("bowl", [(0, 0), (5.2, .03), (5.6, .5), (8.2, 1.9), (10.3, 4.3), (11.1, 6.6), (11.2, 8.3), (0, 8.35)], WH),
            sub(lathe_y("inside", [(0, 1.2), (4.8, 1.35), (7.8, 2.8), (9.7, 4.9), (10.4, 6.9), (10.55, 9.0), (0, 9.05)], WH), blend=.1),
            grp("lip", [cyl("o", [0, 8.2, 0], 11.32, .5, WH, round=.9), cyl("i", [0, 8.2, 0], 10.5, 1.5, WH, mode="sub")]),
            grp("foot", [cyl("o", [0, .3, 0], 5.6, .6, WH2, round=.3), cyl("i", [0, .0, 0], 4.6, .7, WH2, mode="sub")])]
    G1, E1, G2, E2, G3, E3, RB = "#4d9426", "#69ac30", "#73b032", "#8fc540", "#a3cc50", "#bbda68", "#cde48e"
    veg = [el("bed", (0, 4.8, 0), (18.4, 5.6, 18.4), "#4a8724")]
    rng = random.Random(21)
    cols = (G1, G2, G3, E2)
    for i in range(12):
        a = i*30+rng.uniform(-8, 8); o = rng.uniform(5.6, 6.4); top = rng.uniform(9.8, 12.2)
        f = frill_leaf("f", (0, 0), (rng.uniform(1.8, 3.2), 1.4), (rng.uniform(3.4, 5.4), top-6.4), rng.uniform(2.8, 3.4), .55, 8, .52, cols[i % 4], None, i*1.9, False, 6, .28, E3 if i % 2 else None)
        veg.append(grp(f"rim_leaf{i}", [f], at=R((o*math.sin(math.radians(a)), 6.4, o*math.cos(math.radians(a)))), rotate=[0, round(a+rng.uniform(-20, 20), 2), 0]))
    for i, (x, y, z, yaw, lift) in enumerate(((0, 7.9, -1, 20, 14), (3.0, 8.1, 1.0, 120, 22), (-3.0, 8.0, -1.5, 250, 18), (-1.0, 7.7, 3.0, 330, 10), (1.5, 8.0, -3.2, 190, 26))):
        f = frill_leaf("f", (-3.0, 0), (0, 1.6), (3.0, lift*.08), 2.7, .5, 7, .52, cols[(i+1) % 4], None, i*2.6, False, 6, .25)
        veg.append(put(f"leaf{i}", [f], (x, y, z), (0, yaw, 0)))
    # cucumber slices
    SKIN, FLESH, CORE, SEED = "#2f6a22", "#d6e8a6", "#c3dd8c", "#eef2c8"
    def cuke(n):
        k = [cyl("skin", [0, 0, 0], 2.25, .75, SKIN, round=.25), cyl("flesh", [0, .06, 0], 1.98, .74, FLESH, round=.15), cyl("heart", [0, .09, 0], 1.15, .74, CORE, round=.1)]
        seeds = [el("s1", (0, .47, .72), (.2, .14, .44), SEED), el("s2", (.22, .47, .52), (.17, .13, .34), SEED, rotate=[0, 30, 0]), el("s3", (-.2, .47, .55), (.16, .13, .3), SEED, rotate=[0, -35, 0])]
        k.append(turn("seeds", seeds, 6))
        return grp(n, k)
    for i, (x, y, z, rx, ry, rz) in enumerate(((-1.2, 10.1, 5.0, 26, 10, 6), (1.0, 9.9, 3.6, 14, 40, -18), (5.3, 9.8, .5, 8, 5, -28), (-5.6, 9.6, -1.6, -10, 70, 26), (2.0, 9.9, -5.0, -30, 20, -8), (-1.5, 10.3, -.8, 6, 0, 14))):
        veg.append(put(f"cucumber{i}", [cuke("c")], (x, y, z), (rx, ry, rz)))
    for i, (x, y, z, rx, ry, rz) in enumerate(((3.6, 10.1, 3.6, 6, 35, 8), (4.6, 10.5, 2.2, -4, 62, -10), (-4.4, 10.0, 3.0, 10, -48, -6), (-2.6, 10.6, -3.8, -6, 15, 12), (.8, 10.6, 1.2, 8, -20, -4), (4.0, 9.8, -3.0, -12, 105, 6), (-6.4, 9.6, 1.2, 4, 80, 24))):
        veg.append(put(f"stick{i}", [box("s", [0, 0, 0], [5.2, .62, .62], "#f5811c" if i % 2 else "#ee7410", round=.35), box("core", [0, .02, 0], [5.24, .24, .24], "#fba548", round=.3)], (x, y, z), (rx, ry, rz)))
    # tomato halves, cut face up
    TS, TF, TP, TG, TSD = "#d8221a", "#ee4a34", "#f68a6a", "#c01c16", "#f6d488"
    def half(n):
        k = [lathe("dome", [0, -1.0, 0], [[0, -1.3], [1.3, -1.05], [2.05, -.35], [2.25, .45], [2.18, .9], [0, .95]], TS), cyl("face", [0, -.08, 0], 1.98, .2, TF, round=.3)]
        cav = [el("pocket", (0, .06, 1.12), (1.3, .34, 1.0), TG), el("jelly", (-.2, .05, 1.1), (.28, .2, .34), TSD), el("seed2", (.24, .05, 1.28), (.24, .2, .28), TSD), el("seed3", (.14, .05, .82), (.22, .2, .28), TSD)]
        k += [turn("cavities", cav, 4), turn("walls", [box("w", [0, .02, .95], [.24, .2, 1.7], TP, round=.5)], 4, phase=45), el("heart", (0, .05, 0), (1.0, .28, 1.0), TP)]
        return grp(n, k)
    tom = []
    for i, (x, y, z, rx, ry, rz) in enumerate(((-4.3, 11.0, .9, 22, 12, 16), (3.3, 11.1, 5.2, 34, 50, -12), (3.0, 10.8, -1.6, 4, 27, -22), (-1.0, 10.6, -5.8, -30, 70, 8), (-3.6, 10.2, 5.4, 36, -20, 14))):
        tom.append(put(f"tomato{i}", [half("h")], (x, y, z), (rx, ry, rz)))
    about = "Mass: a white bowl with lip and foot heaped with ruffled leaves standing round the rim and lying in the middle, six cucumber slices with seeds, seven carrot sticks and five tomato halves showing their seed pockets."
    return about, tags("salad"), [lay("Ceramic_bowl", bowl, .25), lay("Vegetable", veg, .55), lay("Fruit_tomato", tom, .35)]


# ================================================================ mushroom
@piece
def mushroom():
    BR, BR2, RIM, FLECK, GILL, GILLD, CR, CR2 = "#a8703f", "#9c6434", "#c29461", "#eeddbc", "#d6b394", "#a87f66", "#f2e6cc", "#e6d5b2"
    dome = [(4.35, 5.55), (4.95, 5.95), (5.0, 6.5), (4.62, 7.75), (3.65, 9.15), (2.1, 10.2), (.9, 10.55), (0, 10.62)]
    inside = [(4.3, 4.6), (4.28, 5.75), (3.6, 6.7), (2.3, 7.45), (0, 7.75)]
    body = [lathe_y("dome", dome, BR), el("swell", (-.25, 8.0, .2), (7.9, 4.9, 7.7), BR, blend=.5)]
    cap = body+[sub(lathe_y("hollow", inside, GILLD), blend=.12)]
    rng = random.Random(8)
    spots = []
    for i in range(30):
        a = i*2.39996+rng.uniform(-.3, .3); h = 6.7+3.8*((i*11) % 30)/30
        r = pinterp(dome, h); d = rng.uniform(.3, .75)
        spots.append(el(f"fleck{i}", (r*math.sin(a), h, r*math.cos(a)), (d, d*rng.uniform(.5, .9), d*rng.uniform(.7, 1.2)), FLECK))
    cap.append(inlay("flecks", body, spots, FLECK, .035, 0))
    roll = [(*(4.55*math.sin(a), 5.75+.07*math.sin(a*3+1), 4.55*math.cos(a)), .34) for a in np.linspace(0, 2*math.pi, 25)]
    cap.append(tube("rim_roll", roll, RIM, .25))
    gill = [box("long", [0, 6.5, 2.85], [.14, 2.0, 3.0], GILL, round=.4), box("short", [0, 6.2, 3.45], [.12, 1.5, 1.7], GILL, round=.4)]
    g = [turn("long_g", gill[:1], 34), turn("short_g", gill[1:], 34, phase=180/34)]
    cap.append(grp("gills", g+[lathe_y("fit", [(4.3, 5.55), (4.36, 5.85), (3.7, 6.8), (2.35, 7.6), (0, 7.9)], GILL, mode="intersect")]))
    stem = [lathe_y("stalk", [(0, 0), (1.95, .04), (2.6, .55), (2.62, 1.5), (2.05, 3.2), (1.75, 4.8), (1.8, 6.3), (2.2, 7.5), (0, 7.9)], CR),
            lathe_y("skirt", [(2.6, 3.95), (2.68, 4.15), (2.2, 4.85), (1.72, 5.35), (0, 5.45)], CR2),
            tube("foot_crease", [(*(2.5*math.sin(a), .95+.12*math.sin(2*a), 2.5*math.cos(a)), .06) for a in np.linspace(-1.2, 1.6, 8)], CR2, .1)]
    for i, (a, h0, h1) in enumerate(((.3, 1.0, 3.3), (1.4, 1.8, 3.6), (2.7, .8, 2.8), (3.9, 1.4, 3.5), (5.2, .9, 3.2))):
        pr = [(0, 0), (1.95, .04), (2.6, .55), (2.62, 1.5), (2.05, 3.2), (1.75, 4.8)]
        stem.append(tube(f"fibre{i}", [(*((pinterp(pr, h)+.0)*math.sin(a), h, (pinterp(pr, h)+.0)*math.cos(a)), r) for h, r in ((h0, .02), ((h0+h1)/2, .055), (h1, .02))], CR2, .2))
    for i in range(14):
        a = 2*math.pi*i/14+rng.uniform(-.15, .15)
        stem.append(el(f"frill{i}", (2.5*math.sin(a), 4.0+rng.uniform(-.14, .1), 2.5*math.cos(a)), (rng.uniform(.5, .9), .36, rng.uniform(.5, .8)), CR2, blend=.2))
    capt = [put("tip_back", [grp("down", cap, at=[0, -7.2, 0])], (0, 7.2, 0), (-13, 0, 4))]
    about = "Mass: one chunky mushroom 10 cm tall: a fat bulging stalk with a frilled ring, a domed cap hanging over it with a rolled rim, two sets of thin gills in its hollow underside and small pale flecks on top, tipped back a little."
    return about, tags("mushroom"), [lay("Fungus_cap", capt, .55), lay("Fungus_stem", stem, .7)]

# ================================================================ walnut
@piece
def walnut():
    SH, SH2, SHD, EDGE, KN, KN2, SEPT = "#a96f3a", "#bb8347", "#8a5528", "#d3a56a", "#d9a354", "#cd9344", "#8c5a2e"
    rng = random.Random(4)
    A, B, C = 1.72, 1.7, 2.0          # half width, half height, half length
    def surf(az, e, k=1.0):
        return V(A*k*math.cos(e)*math.sin(az), B*k*math.sin(e), C*k*math.cos(e)*math.cos(az))
    def wrinkles(prefix, n, emin, emax, seed, col, lift=1.0):
        r = random.Random(seed); out = []
        for i in range(n):
            az = i*2.39996+r.uniform(-.3, .3); e = math.asin(math.sin(emin)+(math.sin(emax)-math.sin(emin))*(i+.5)/n)
            head = r.uniform(0, 6.28); pts = []
            for j in range(5):
                if abs(math.sin(az)) < .12: az += .22
                pts.append((*surf(az, e, lift), (.05, .12, .14, .12, .05)[j]))
                head += r.uniform(-1.4, 1.4); az += .25*math.cos(head)/max(.4, math.cos(e)); e = max(emin, min(emax, e+.25*math.sin(head)))
            out.append(tube(f"{prefix}{i}", pts, col, .1))
        return out
    whole = [el("shell", (0, 0, 0), (2*A, 2*B, 2*C), SH), el("point", (0, .05, C-.2), (.75, .7, .85), SH, blend=.3)]
    whole += wrinkles("ridge", 58, -1.35, 1.35, 3, SH2)
    for sx in (-.27, .27):
        ring = []
        for t in np.linspace(0, 2*math.pi, 26):
            p = V(sx*.8, (B+.01)*math.sin(t)*math.sqrt(1-(sx/A)**2), (C+.01)*math.cos(t)*math.sqrt(1-(sx/A)**2))
            ring.append((*p, .08))
        whole.append(sub(tube(f"furrow{sx}", ring, SHD), blend=.1))
    seam = [(0, (B-.01)*math.sin(t), (C+.01)*math.cos(t), .12) for t in np.linspace(0, 2*math.pi, 30)]
    whole.append(tube("seam", seam, "#c08c50", .1))
    # half shell: the same nut cut at its equator, open upwards
    half = [el("outer", (0, 0, 0), (2*A+.1, 2*B, 2*C+.1), SH), el("tip", (0, -.1, C-.2), (.75, .6, .85), SH, blend=.3)]
    half += wrinkles("ridge", 36, -1.35, -.12, 9, SH2)
    half += [sub(el("cavity", (0, .12, 0), (2*A-.55, 2*B-.55, 2*C-.55), EDGE), blend=.05), box("cut", [0, 3.05, 0], [6, 6, 7], EDGE, mode="sub")]
    ring = [((A-.1)*math.sin(t), -.02, (C-.1)*math.cos(t), .12) for t in np.linspace(0, 2*math.pi, 30)]
    half.append(tube("lip", ring, EDGE, .06))
    kern = []
    for side in (1, -1):
        col = KN if side > 0 else KN2
        lobe = [el("core", (side*.62, -.25, -.05), (1.0, 1.1, 3.0), KN2)]
        def K(u, v, up=0.0):      # u across the lobe 0 (middle) .. 1, v along -1..1
            w = math.sqrt(max(0, 1-v*v*.75))
            return (side*(.2+1.04*u*w), .42*math.sin(math.pi*(.14+.72*u))*w+up-.12, 1.55*v)
        paths = [[(.08, -.92), (.1, -.55), (.3, -.3), (.1, -.02), (.14, .3), (.32, .5), (.1, .75), (.15, .92)],
                 [(.45, -.82), (.75, -.66), (.48, -.5), (.62, -.25), (.95, -.2), (.7, .0)],
                 [(.92, -.55), (.75, -.4)],
                 [(.42, -.05), (.46, .2), (.8, .22), (.95, .4), (.68, .52)],
                 [(.62, .68), (.4, .72), (.4, .9)],
                 [(.92, .02), (.98, .2)]]
        for i, path in enumerate(paths):
            pts = [(*K(u+rng.uniform(-.03, .03), v+rng.uniform(-.03, .03)), .25 if 0 < j < len(path)-1 else .2) for j, (u, v) in enumerate(path)]
            lobe.append(tube(f"fold{i}", pts, col, .06))
        kern.append(grp(f"lobe{side}", lobe))
    kern.append(tube("bridge", [(-.35, -.25, -.1, .24), (.35, -.25, -.1, .24)], KN2, .15))
    low_w = lowest([put("t", whole[:2], rotate=(0, 0, 14))], -2, 2, -2.3, 2.5)
    low_h = min((V(rot([20, 0, -8])@V(x, y, z))[1]) for az in np.linspace(0, 6.28, 40) for e in np.linspace(-1.55, 0, 20) for x, y, z in [surf(az, e, 1.02)])
    W = put("whole", whole, (-1.85, -low_w, -.3), (0, -32, 14))
    H = put("half", [put("tilted", half+kern, rotate=(20, 0, -8))], (1.95, -low_h, .55), (0, 14, 0))
    about = "Mass: a whole walnut with a proud seam between two furrows and a skin of raised winding wrinkles, beside a half shell tipped to the front with a thick pale lip and the two-lobed folded kernel set in it."
    return about, tags("walnut"), [lay("Food", [W, H], .6)]

# ================================================================ grapefruit
@piece
def grapefruit():
    SKIN, SKIN2, RIND, PITH, SEG, SEG2, SAC, BTN = "#fba32c", "#f7931f", "#fca630", "#fde9cd", "#ee4f4f", "#e84246", "#f7726a", "#8a8a2a"
    prof = [(0, -4.75), (1.9, -4.55), (3.7, -3.55), (4.85, -1.9), (5.2, 0), (4.95, 1.9), (4.05, 3.5), (2.3, 4.55), (.8, 4.72), (0, 4.75)]
    whole = [lathe_y("skin", prof, SKIN), el("cheek", (.18, -.1, .1), (10.35, 9.2, 10.2), SKIN, blend=.7),
             sub(el("stem_dip", (0, 5.15, 0), (1.7, 1.2, 1.7), SKIN2), blend=.4),
             cyl("button", [0, 4.55, 0], .52, .35, BTN, round=.35)]
    for i in range(6):
        a = math.radians(60*i+12)
        whole.append(tube(f"sepal{i}", [(0, 4.68, 0, .2), (.45*math.sin(a), 4.72, .45*math.cos(a), .15), (.8*math.sin(a), 4.68, .8*math.cos(a), .05)], "#6d7f28", .08))
    whole.append(tube("stub", [(0, 4.6, 0, .24), (.04, 5.05, .02, .19), (.12, 5.25, .03, .2)], "#77641f", .08))
    half = [lathe_y("skin", [(0, -4.6), (1.9, -4.4), (3.7, -3.4), (4.8, -1.8), (5.08, -.4), (5.1, 0)], SKIN)]
    half += [cyl("zest", [0, -.2, 0], 4.93, .48, RIND, round=.2), cyl("pith", [0, -.14, 0], 4.68, .5, PITH, round=.2)]
    N = 11; step = 360/N
    def arc(r, a): return (r*math.sin(math.radians(a)), r*math.cos(math.radians(a)))
    h = step/2-1.5
    outline = [arc(.95, -h*.4), arc(2.3, -h*.82), arc(3.45, -h*.93), arc(3.98, -h*.66), arc(4.12, 0), arc(3.98, h*.66), arc(3.45, h*.93), arc(2.3, h*.82), arc(.95, h*.4)]
    wedge = [put("flat", [poly("outline", outline, -.2, .2, SEG)], (0, -.03, 0), (90, 0, 0))]
    for k, (r, a, ln) in enumerate(((2.0, -4.5, 1.1), (2.3, 4.5, 1.3), (3.25, -7.5, .95), (3.3, .5, 1.1), (3.2, 8, .9), (1.55, .5, .7))):
        x, z = arc(r, a)
        wedge.append(el(f"sac{k}", (x, .15, z), (.3, .16, ln), SAC, rotate=[0, a*1.25, 0], blend=.05))
    half.append(turn("segments", wedge, N))
    half.append(turn("skins", [box("wall", [0, .02, 2.35], [.13, .42, 3.5], PITH, round=.45)], N, phase=step/2))
    half += [cyl("core", [0, .04, 0], .72, .4, PITH, round=.4), turn("core_hole", [el("h", (0, .26, .3), (.14, .1, .26), "#e9c19a")], 5)]
    ht = [40, -16, 0]; wt = [8, 0, 10]
    lw = lowest([put("t", whole[:2], rotate=wt)], -5, 5, -5, 5, 24)
    lh = min((rot(ht)@V(x*math.sin(a), y, x*math.cos(a)))[1] for x, y in ((1.9, -4.4), (3.7, -3.4), (4.8, -1.8), (5.1, -.4), (5.1, 0), (0, -4.6)) for a in np.linspace(0, 6.28, 60))
    A_, B_ = V(-4.7, -lw, -2.4), V(4.9, -lh, 2.4)
    j = A_+rot(wt)@V(.08, 5.0, .02)
    lf = leaf("leaf", j, 196, 6, 24, 6.6, 2.05, "#3c8a2c", "#8dbc54")
    about = "Mass: a whole grapefruit with a stalk button and one folded leaf, and a half tipped to show its cut: zest, a thick white pith, eleven pink segments with juice sacs, their skins and a soft core."
    return about, tags("grapefruit"), [lay("Fruit", [put("whole", whole, A_, wt), put("half", half, B_, ht)], .38), lay("Leaf", [lf], .6)]

# ================================================================ ice cream
@piece
def ice_cream():
    CONE, RIB, RIBL, PINK, PINK2, VAN, VAN2 = "#c9812f", "#e2a44c", "#eab05a", "#f58fae", "#ee7a9e", "#fbedc0", "#f5e2a8"
    def cr(y): return .32+(y-.1)*(2.95/12.4)
    cone = [lathe_y("cone", [(0, 0), (.34, .12)]+[(cr(y), y) for y in (.9, 2.0, 3.6, 5.6, 7.6, 9.4, 10.8, 11.7, 12.5)]+[(0, 12.6)], CONE)]
    for sg in (1, -1):
        pts = []
        for j in range(12):
            y = 1.0+11.0*j/11
            a = sg*3.4*math.log(cr(y)/cr(1.0))
            r = cr(y)-.02
            pts.append(((r+.04)*math.sin(a), y, (r+.04)*math.cos(a), .09+.11*j/11))
        cone.append(turn(f"grid{sg}", [tube("rib", pts, RIB if sg > 0 else RIBL, .08)], 10, phase=0 if sg > 0 else 3))
    r0 = cr(12.5)
    cone.append(grp("lip", [cyl("o", [0, 12.55, 0], r0+.28, 1.15, RIBL, round=.4), cyl("i", [0, 12.55, 0], r0-.45, 3, RIBL, mode="sub")]))
    cone.append(grp("lip_line", [cyl("o", [0, 12.55, 0], r0+.5, .14, CONE), cyl("i", [0, 12.55, 0], r0+.14, 1, CONE, mode="sub")], mode="sub"))
    def scoop(n, at, d, col, col2, seed, skirt_y):
        r = random.Random(seed); R_ = d/2
        kids = [el("ball", (0, .15, 0), (d, d*.92, d), col)]
        for i in range(15):
            a = 2*math.pi*i/15+r.uniform(-.2, .2)
            s_ = r.uniform(1.1, 1.9)
            kids.append(el(f"skirt{i}", (R_*.88*math.sin(a), skirt_y+r.uniform(-.35, .3), R_*.88*math.cos(a)), (s_, s_*r.uniform(.55, .8), s_), col if i % 4 else col2, blend=.3))
        for i in range(9):
            a = r.uniform(0, 6.28); b = r.uniform(-.1, 1.2)
            p = V(math.cos(b)*math.sin(a), math.sin(b)*.92, math.cos(b)*math.cos(a))*R_*.9
            s_ = r.uniform(.8, 1.5)
            kids.append(el(f"lump{i}", p, (s_, s_*.7, s_), col, blend=.45, rotate=[r.uniform(-30, 30), r.uniform(0, 180), r.uniform(-30, 30)]))
        for i, (a0, b, span) in enumerate(((10, 30, 110), (150, 50, 90), (250, 18, 100), (60, 62, 120), (310, 40, 80), (190, 12, 70))):
            pts = []
            for j in range(5):
                a = math.radians(a0+span*j/4); bb = math.radians(b+8*math.sin(j*1.9+i))
                p = V(math.cos(bb)*math.sin(a), math.sin(bb)*.92, math.cos(bb)*math.cos(a))*(R_+.1)
                pts.append((p[0], p[1]+.15, p[2], (.06, .2, .26, .2, .06)[j]))
            kids.append(sub(tube(f"drag{i}", pts, col2), blend=.28))
        return grp(n, kids, at=R(at))
    low_s = scoop("pink", (0, 14.35, 0), 7.3, PINK, PINK2, 3, -1.25)
    top_s = scoop("vanilla", (.3, 19.2, -.1), 6.5, VAN, VAN2, 11, -1.7)
    def on(a, y, lift=.18):
        rr = max(cr(y), 0)+lift
        return (rr*math.sin(a), y, rr*math.cos(a))
    drips = [tube("drip", [(*on(.5, 13.6, .6), .6), (*on(.52, 12.4, .55), .34), (*on(.56, 10.8), .27), (*on(.54, 9.6, .2), .45)], PINK, .3),
             tube("drip2", [(*on(-2.2, 13.4, .6), .55), (*on(-2.22, 12.0, .5), .3), (*on(-2.2, 11.4, .25), .38)], PINK, .3)]
    about = "Mass: a waffle cone of 13 cm with a crossed grid of raised ribs and a rolled lip, a pink scoop with a ragged skirt and drag lines, a vanilla scoop on top of it and two drips running down."
    return about, tags("ice_cream"), [lay("Bread", cone, .7), lay("Food_scoops", [low_s, top_s]+drips, .45)]

# ================================================================ poppy
@piece
def poppy():
    RED, RED2, RED3, DARK, CAP, BLK, G, G2, G3, HAIR, SO, SO2 = "#e42d14", "#d9220f", "#ee3d1c", "#3a0d12", "#5d6b3c", "#1d1420", "#5f8a34", "#4d7a2b", "#739a44", "#a9bc86", "#6b4628", "#543419"
    head_at, lean = V(.4, 39.0, 1.0), (40, 8, 0)
    def petal(n, az, L_, W, lift, y0, col, seed):
        def fn(q, t):
            w = W*(math.sin(math.pi*min(.5, t*.62))**.75)*(1-(max(0, t-.75)/.25)**2*.28)
            rr = .5+L_*t*(1-.16*q*q*t)
            y = y0+lift*t**1.7+.2*W*q*q*t + (.34*math.sin(q*10+seed)+.14*math.sin(q*19+seed*2))*t**1.5 + .15*math.sin(t*11+q*4+seed)*t
            return (q*w, y, rr-(.35*math.sin(q*6+seed)*t**6))
        return grp(n, [sheet("sheet", fn, 17, 7, .37, col, .42, .75)], rotate=[0, az, 0])
    petals = [petal("front", 4, 6.6, 6.0, 2.0, 0, RED, 1), petal("back", 182, 6.6, 6.1, 4.0, 0, RED, 2.7),
              petal("right", 93, 5.9, 5.3, 4.1, .55, RED3, 4.1), petal("left", 272, 6.1, 5.5, 3.6, .55, RED3, 5.6)]
    heart = [el("base", (0, .1, 0), (3.4, 1.3, 3.4), DARK)]
    capsule = [el("pod", (0, 1.35, 0), (2.3, 2.1, 2.3), CAP), cyl("lid", [0, 2.35, 0], 1.08, .3, "#6f6a48", round=.6),
               turn("rays", [tube("ray", [(0, 2.58, 0, .15), (0, 2.55, .6, .14), (0, 2.38, 1.12, .08)], BLK)], 10),
               el("knob", (0, 2.58, 0), (.5, .35, .5), BLK)]
    st1 = [tube("filament", [(0, .4, .8, .11), (0, 1.5, 2.0, .09), (0, 2.5, 2.35, .09)], BLK), el("anther", (0, 2.62, 2.4), (.42, .42, .5), BLK)]
    st2 = [tube("filament", [(0, .4, .8, .11), (0, 1.5, 1.5, .09), (0, 2.7, 1.65, .09)], "#35223a"), el("anther", (0, 2.82, 1.7), (.36, .46, .36), "#35223a")]
    stamens = [turn("stamens_out", st1, 21), turn("stamens_in", st2, 14, phase=11)]
    flower = [put("bloom", [grp("large", petals+heart+capsule+stamens, size=1.34)], head_at, lean)]
    neck = head_at+rot(lean)@V(0, -.2, 0)
    stem_pts = [(0, 1.0, 0, .55), (.9, 10, -.3, .46), (.2, 20, -.8, .42), (-.6, 29, -.6, .38), (head_at[0]-.3, 34.5, .1, .38), (*neck, .55)]
    plant = [tube("stem", stem_pts, G)]
    sc = curve([p[:3] for p in stem_pts], 10)
    def hairs(n, p, r, phase, c=HAIR):
        return turn(n, [tube("hair", [(0, 0, r*.7, .07), (0, .25, r+.55, .02)], c)], 6, at=p, phase=phase)
    for i, k in enumerate((10, 15, 20, 25, 30, 35, 40)):
        if k < len(sc): plant.append(hairs(f"hairs{i}", sc[k], .45, i*27))
    bud_stalk = [(.5, 18, -.7, .36), (-3.5, 26, -.5, .32), (-6.5, 32, .2, .3), (-8.0, 35.5, .6, .3), (-9.8, 36.8, .9, .3), (-11.0, 35.4, 1.1, .3), (-11.1, 33.8, 1.1, .34)]
    plant.append(tube("bud_stalk", bud_stalk, G3))
    bc = curve([p[:3] for p in bud_stalk], 10)
    for i, k in enumerate((12, 19, 26, 33, 40)):
        if k < len(bc): plant.append(hairs(f"bud_hairs{i}", bc[k], .32, i*41))
    bud = [el("bud", (0, -1.7, 0), (2.7, 4.0, 2.7), G3), el("bud_tip", (0, -3.4, 0), (1.1, 1.6, 1.1), G3, blend=.6),
           sub(tube("split", [(.0, -.3, 1.45, .06), (.15, -1.8, 1.5, .2), (.0, -3.4, .9, .06)], "#c42a14"), blend=.12),
           el("petal_peek", (.02, -1.8, .75), (.6, 2.6, 1.0), RED2)]
    for i, (y, r, ph) in enumerate(((-.8, 1.05, 0), (-1.8, 1.3, 30), (-2.8, 1.05, 10), (-3.6, .5, 40))):
        bud.append(turn(f"fuzz{i}", [tube("h", [(0, y, r*.85, .08), (0, y+.3, r+.45, .05)], HAIR)], 9, phase=ph))
    plant.append(put("bud_head", bud, (-11.1, 34.0, 1.1), (-6, 0, -5)))
    def frond(n, base, yaw, rise, ln, col, seed):
        r = random.Random(seed)
        def at(t): return V(ln*t, ln*(math.sin(math.radians(rise))*t-.3*t*t), 0)
        kids = [tube("midrib", [(*at(t), .42-.3*t) for t in (0, .25, .5, .75, 1)], G3)]
        for j, (t, l, wd) in enumerate(((.24, .2, .55), (.4, .28, .68), (.57, .28, .7), (.73, .22, .6))):
            for s_ in (1, -1):
                o = at(t+r.uniform(-.03, .03)); d = unit(V(.75, r.uniform(.0, .25), .72*s_)); e = o+d*ln*l
                lobe = [tube("lobe", [(*o, wd*.7), (*(o+d*ln*l*.45), wd), (*e, .07)], col, 0)]
                q = o+d*ln*l*.42
                lobe.append(tube("tooth", [(*q, wd*.6), (*(q+unit(d*.2+V(1, 0, 0))*ln*l*.75), .05)], col, .3))
                kids.append(grp(f"pair{j}{s_}", lobe))
        kids.append(tube("end", [(*at(.82), .45), (*at(.93), .75), (*at(1.1), .06)], col, .2))
        for s_ in (1, -1):
            kids.append(tube(f"end{s_}", [(*at(.88), .5), (*(at(1.0)+V(0, .1, s_*ln*.1)), .05)], col, .25))
        return grp(n, kids, at=R(base), rotate=[0, yaw, 0])
    leaves = []
    for i, (base, yaw, rise, ln, col) in enumerate((((.3, 3.0, .2), 12, 68, 14, G2), ((.0, 2.6, .0), 168, 66, 13, G), ((.2, 2.4, .3), 285, 42, 10, G2),
                                                    ((.6, 9.0, -.2), 215, 55, 9, G), ((.8, 14.0, -.5), -20, 52, 9.5, G2), ((.2, 2.4, -.2), 95, 38, 11, G))):
        leaves.append(frond(f"leaf{i}", base, yaw, rise, ln, col, i))
    soil = [lathe_y("mound", [(7.0, 0), (7.3, .5), (6.0, 1.6), (3.4, 2.5), (0, 2.8)], SO)]
    rng = random.Random(7)
    for i in range(16):
        a = i*2.4; r = 1.5+4.8*((i*7) % 16)/16
        soil.append(box(f"crumb{i}", R((r*math.sin(a), max(.4, 2.8-.052*r*r-.1), r*math.cos(a))), R((rng.uniform(.6, 1.4), rng.uniform(.5, .9), rng.uniform(.6, 1.4))),
                        SO2 if i % 2 else SO, rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), rng.uniform(-30, 30)], round=.5, blend=.2))
    about = "Mass: a poppy 47 cm tall: four broad crumpled petals round a ribbed capsule with its rayed lid and two rings of black stamens; a hairy stem, a hanging split bud on a crooked stalk, deeply cut feathery leaves and a soil mound."
    return about, tags("poppy"), [lay("Flower", flower, .6), lay("Plant", plant, .7), lay("Leaf", leaves, .65), lay("Soil", soil, .95)]

# ================================================================ clover
@piece
def clover():
    G1, G2, VEIN, BAND, STEM, SO, SO2 = "#3f9a30", "#369028", "#66b546", "#83c25c", "#6fa53a", "#6b4628", "#543419"
    def leaflet(n, az, ln, wd, col, seed, droop=0.0):
        # outline of the tip half: (q, across, along): a notch, two round lobes, round shoulders
        Q, X, Y = zip((0, 0, .8), (.14, .12, .9), (.3, .31, .985), (.48, .55, 1.0), (.66, .79, .955), (.82, .94, .85), (.92, 1.0, .74), (1, 1.0, .62))
        def length(q): return ln*float(np.interp(abs(q), Q, Y))
        def fn(q, t):
            l = length(q)*t
            x = math.copysign(wd*float(np.interp(abs(q), Q, X)), q)*(t**.72)
            return (x, .14*abs(x)+.35*math.sin(t*1.9)-.06*l-droop*t*t+.03*math.sin(seed+q*5)*t, l+.3)
        def lift(q, t, h=.2): x, y, z = fn(q, t); return (x, y+h, z)
        kids = [sheet("blade", fn, 13, 6, .22, col, .26, .8),
                tube("band", [(*lift(q, min(.8, ln*(.56-.14*q*q)/length(q)), .21), r) for q, r in ((-.8, .07), (-.55, .17), (-.28, .21), (0, .17), (.28, .21), (.55, .17), (.8, .07))], BAND, .12),
                tube("rim", [(*fn(q, .985), .17) for q in np.linspace(-1, 1, 11)], col, .2),
                tube("midrib", [(*lift(0, t, .15), .12*(1-t*.7)) for t in (0, .2, .4, .65, .92)], VEIN, .08)]
        for k, t in enumerate((.3, .55)):
            for s_ in (1, -1):
                kids.append(tube(f"vein{k}{s_}", [(*lift(0, t, .13), .07), (*lift(s_*.35, t+.17, .13), .05), (*lift(s_*.66, t+.26, .12), .02)], VEIN, .05))
        return grp(n, kids, rotate=[0, az, 0])
    def head(n, count_, ln, wd, at, tilt, phase, seed):
        kids = [leaflet(f"leaflet{i}", phase+360*i/count_+(5, -4, 3, -5)[i], ln*(1, .95, 1.03, .97)[i], wd, G1 if i % 2 else G2, seed+i*1.7) for i in range(count_)]
        kids.append(el("heart", (0, .1, 0), (.75, .55, .75), STEM))
        return put(n, kids, at, tilt)
    top, top2 = V(.2, 9.6, .4), V(3.1, 5.0, 1.5)
    leaves = [head("lucky", 4, 3.6, 2.05, top, (46, 0, -4), 43, 1), head("small", 3, 2.0, 1.18, top2, (36, 0, -22), 15, 9)]
    stems = [tube("stem", [(-.3, .9, 0, .3), (-.9, 3.4, -.3, .25), (-.8, 6.2, -.3, .23), (-.2, 8.4, .1, .23), (*(top+V(0, -.1, 0)), .27)], STEM),
             tube("stem2", [(.3, .9, .2, .24), (1.5, 2.6, .7, .18), (2.6, 4.0, 1.2, .17), (*(top2+V(0, -.08, 0)), .2)], STEM),
             tube("shoot", [(.1, 1.0, -.4, .2), (-.1, 2.3, -1.2, .13), (.2, 3.0, -1.6, .2)], "#7fb446"),
             el("bract", (-.6, 2.4, -.2), (.5, .9, .5), "#9abc62", rotate=[0, 0, 20], blend=.1)]
    soil = [lathe_y("mound", [(2.8, 0), (2.95, .2), (2.4, .65), (1.3, 1.05), (0, 1.18)], SO)]
    rng = random.Random(3)
    for i in range(18):
        a = i*2.4; r = .5+2.0*((i*7) % 18)/18
        soil.append(box(f"crumb{i}", R((r*math.sin(a), max(.2, 1.18-.13*r*r-.03), r*math.cos(a))), R((rng.uniform(.3, .65), rng.uniform(.22, .4), rng.uniform(.3, .65))),
                        SO2 if i % 2 else SO, rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), rng.uniform(-30, 30)], round=.5, blend=.08))
    about = "Mass: a four-leaf clover at its true size, 11 cm: four heart-shaped leaves folded at the midrib with side veins and a pale chevron band, on a curved stem, a small three-leaf one beside it, in a little soil mound."
    return about, tags("clover"), [lay("Leaf", leaves, .6), lay("Plant", stems, .65), lay("Soil", soil, .95)]


if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIRS[name] / "candidates" / (CAND[name]+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, default=float), encoding="utf-8")
        print(name, path.stem, count(layers), "shapes")
