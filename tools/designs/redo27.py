"""REDO27: cave, cinnamon, chili, raisins (repairs); diaper, tornado, meteor, bird nest; olives, blueberries, meatballs, sundae.
Usage: python tools/designs/redo27.py [name ...]   (writes the candidate; no name: all)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L, lin
from he01 import R, euler, rot, curve
from people import unit, V, spl
from redo15 import Field, el, sub, tube, inlay, lathe_y, pinterp, leaf, cloud
from redo10 import poly, plane
from redo24 import lowest

DIRS = dict(cave="everyday/props/nature/cave", tornado="everyday/props/nature/tornado", meteor="everyday/props/nature/meteor",
            bird_nest="everyday/props/nature/bird_nest", diaper="everyday/props/household/diaper",
            **{n: "food/props/food/"+n for n in ("cinnamon", "chili_pepper", "raisins", "olives", "blueberries", "meatballs", "sundae")})
CAND = {n: "c02" for n in DIRS}; CAND.update(cave="c03", cinnamon="c03", chili_pepper="c03", raisins="c03")
OUT = {}
def piece(f): OUT[f.__name__] = f; return f

def tags(n, layers=None):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None)
    if layers: t["layers"] = layers
    return t
def lay(n, shapes, rough, y=0.0, metal=0):
    """Shapes in cm, lifted by y cm."""
    return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough, metal)
def basis_y(y):
    y = unit(V(*y)); x = unit(np.cross(y, V(0, 0, 1) if abs(y[2]) < .9 else V(1, 0, 0))); return np.column_stack([x, y, np.cross(x, y)])
def put(n, kids, at=(0, 0, 0), rotate=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=R(rotate), **k)

def rock(n, at, dims, col, seed, turn=(0, 0, 0), faces=13, jit=.35, **k):
    """A faceted boulder: a box clipped by tilted planes."""
    r = random.Random(seed); h = V(*dims)/2
    kids = [box("block", [0, 0, 0], R(h*2), col)]
    for i in range(faces):
        y = 1-2*(i+.5)/faces; a = 2.39996*i+r.uniform(-jit, jit); q = math.sqrt(1-y*y)
        nv = unit(V(q*math.cos(a), y+r.uniform(-jit, jit)*.6, q*math.sin(a)))
        d = float(np.linalg.norm(nv*h))*r.uniform(.9, 1.04)
        kids.append(plane(f"face{i}", [float(v) for v in nv], [float(v) for v in nv*d], col, float(max(h))*6))
    return put(n, kids, at, turn, **k)

# ================================================================ cave
@piece
def cave():
    A, B, C, DARK, DEEP = "#918a7c", "#807a6e", "#a19a8b", "#575147", "#2f2b25"
    r = random.Random(3)
    mound = [ball("mound", [0, .1, -.55], [4.3, 5.3, 3.5], B)]
    stones = [  # x, y, z, w, h, d, turn z, colour
        (-1.82, .55, 1.0, 1.35, 1.35, 1.3, 6, B), (-1.72, 1.6, .9, 1.12, 1.15, 1.2, 14, A), (-1.1, 2.4, .85, 1.3, 1.05, 1.3, 36, C),
        (.06, 2.74, .82, 1.45, 1.02, 1.35, -3, A), (1.18, 2.36, .86, 1.3, 1.02, 1.25, -38, B), (1.78, 1.5, .92, 1.1, 1.2, 1.2, -12, C), (1.88, .55, 1.05, 1.35, 1.3, 1.35, -7, A),
        (-2.12, .85, -.3, 1.5, 2.1, 1.8, -8, C), (2.2, .75, -.4, 1.45, 1.9, 1.9, 10, B),
        (-1.55, .75, -1.7, 1.9, 1.9, 1.5, 4, A), (1.6, .8, -1.65, 1.95, 2.0, 1.5, -5, C), (.05, .85, -2.02, 2.3, 2.1, 1.25, 3, B),
        (-.95, 2.55, -.45, 1.95, 1.25, 1.8, 17, B), (.95, 2.6, -.6, 1.9, 1.3, 1.85, -19, A), (.05, 2.25, -1.55, 2.2, 1.35, 1.55, 4, C),
        (-2.42, .28, 1.78, .9, .72, .8, 12, A), (2.38, .25, 1.95, .75, .62, .7, -15, C), (1.82, .13, 2.34, .42, .34, .36, 8, B)]
    kids = mound+[rock(f"boulder{i}", (x, y, z), (w*1.08, h*1.08, d*1.08), col, 100+i, (r.uniform(-12, 12), r.uniform(-30, 30), tz), faces=11 if i < 15 else 9) for i, (x, y, z, w, h, d, tz, col) in enumerate(stones)]
    hole = [cyl("vault", [0, .98, .9], 1.1, 4.2, DARK, axis="z"), box("shaft", [0, .39, .9], [2.2, 1.22, 4.2], DARK), ball("end", [0, .9, -1.2], [2.2, 2.3, 1.7], DEEP)]
    kids.append(grp("tunnel", hole, mode="sub"))
    for i, (x, y, z, s) in enumerate(((-1.08, .75, .2, .55), (1.1, 1.25, -.2, .6), (-.8, 1.8, -.6, .55), (.75, 1.85, .55, .45), (1.05, .45, -.95, .6), (-.95, .5, -1.2, .65), (-.05, 1.0, -1.95, .9), (-1.15, .4, 1.25, .42), (1.14, .7, 1.2, .38))):
        kids.append(rock(f"bite{i}", (x, y, z), (s, s*1.1, s*1.25), DARK if i != 6 else DEEP, 300+i, faces=9, mode="sub"))
    kids.append(box("ground", [0, 5, 0], [14, 10, 14], B, mode="intersect"))
    n_cut = len(kids)
    for i, (x, z, ln, rr) in enumerate(((-.74, 1.0, .42, .14), (-.36, 1.12, .72, .18), (.06, .92, .26, .11), (.42, 1.15, .55, .16), (.78, .98, .33, .12), (-.5, -.1, .34, .11), (.3, -.45, .48, .13))):
        top = .98+math.sqrt(1.1**2-x*x); z -= .14
        kids.append(lathe_y(f"tooth{i}", [(0, top-ln), (rr*.2, top-ln*.75), (rr*.48, top-ln*.45), (rr*.72, top-ln*.18), (rr, top+.02), (rr*.9, top+.14), (0, top+.15)], C))
        kids[-1]["at"] = [x, kids[-1]["at"][1], z]
    for i, (x, z, h, rr) in enumerate(((-.86, .75, .42, .17), (.9, .2, .3, .14), (.72, -.6, .46, .16))):
        kids.append(tube(f"stump{i}", [(x, rr*.55, z, rr), (x, h*.55+rr*.4, z, rr*.6), (x+.02, h+rr*.4, z, .035)], B))
    for i, (x, z, s) in enumerate(((-.95, 1.75, .3), (.95, 1.55, .22), (-1.5, 2.1, .2), (-.6, .1, .18), (1.3, 1.9, .16))):
        kids.append(rock(f"pebble{i}", (x, s*.25, z), (s*1.3, s*.8, s), A if i % 2 else C, 400+i, (0, r.uniform(0, 180), 0), faces=8))
    S1, S2 = "#83705a", "#6f5f4c"
    floor = [cyl("inner", [0, .025, -.2], 1.3, .07, S2), cyl("apron", [.05, .025, 1.35], 1.55, .07, S1, round=.3), cyl("apron_l", [-1.2, .02, 1.5], .9, .056, S1), cyl("apron_r", [1.25, .019, 1.55], .8, .052, S1),
             cyl("tongue", [.15, .021, 2.2], .75, .058, S1)]
    about = "Mass: eighteen big faceted boulders leaning round a wide arched mouth over a rounded core, a walk-in tunnel with a dark rounded end, stone teeth of different length, boulders outside on a trodden earth apron."
    return about, tags("cave"), [L("Stone", [grp("all", [grp("cave", kids[:n_cut])]+kids[n_cut:], size=.965)], .95), L("Soil", [grp("all", floor, size=.965)], 1.0)]

# ================================================================ cinnamon
@piece
def cinnamon():
    BARK, BARK2, IN, IN2 = "#a14e1e", "#97461a", "#b9672d", "#cb8243"
    TH = .15
    def arc(n, zc, yc, r, side, ln, x, col):
        """Half ring about the x axis at (yc, zc), on the side `side` (+1: z above zc)."""
        return grp(n, [cyl("o", [x, yc, zc], r+TH/2, ln, col, axis="x"), cyl("i", [x, yc, zc], r-TH/2, ln+1, col, axis="x", mode="sub"),
                       box("half", [x, yc, zc+side*2], [ln+1, 5, 4], col, mode="intersect")])
    def quill(n, ln, seed, bark):
        r = random.Random(seed); kids = [box("back", [0, -.72, 0], [ln, TH, .92], bark)]
        for sg in (1, -1):
            zc = .44*sg; e = r.uniform(-.12, .12)
            kids += [arc(f"a{sg}", zc, 0, .72, sg, ln+e, r.uniform(-.04, .04), bark),
                     arc(f"b{sg}", zc, .2, .52, -sg, ln+e+r.uniform(-.25, .12), r.uniform(-.08, .08), bark),
                     arc(f"c{sg}", zc, .0, .32, sg, ln+e+r.uniform(-.3, .25), r.uniform(-.12, .12), IN),
                     arc(f"d{sg}", zc, .14, .17, -sg, ln+e+r.uniform(-.15, .35), r.uniform(-.12, .12), IN2)]
        for k in range(5):
            a = math.radians(r.uniform(-20, 160)); sg = 1 if k % 2 else -1
            kids.append(sub(tube(f"grain{k}", [(x, .8*math.sin(a+r.uniform(-.04, .04)), .44*sg+sg*.8*math.cos(a), .035) for x in (-ln*r.uniform(.2, .55), 0, ln*r.uniform(.2, .55))], "#7f3a14"), blend=.03))
        return grp(n, kids)
    H = .8
    Z = 1.17
    sticks = [put("right", [quill("s", 11.0, 1, BARK)], (.3, H, Z), (0, .7, 0)), put("left", [quill("s", 10.6, 2, BARK2)], (-.25, H, -Z), (0, -.6, 0)),
              put("top", [quill("s", 11.4, 3, BARK)], (.05, H+1.36, .03), (0, 1.6, 0))]
    RED, RED2 = "#c8141f", "#ad0e19"
    def hull2(pts):
        pts = sorted(set(pts))
        def half(p):
            h = []
            for q in p:
                while len(h) > 1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(q[0]-h[-2][0]) <= 0: h.pop()
                h.append(q)
            return h[:-1]
        return half(pts)+half(pts[::-1])
    def outline(g):
        pts = []
        for z, y, rr in ((Z+.44, H, .79), (Z-.44, H, .79), (-Z+.44, H, .79), (-Z-.44, H, .79), (.47, H+1.36, .79), (-.41, H+1.36, .79)):
            for a in range(0, 360, 30): pts.append((round(z+(rr+g)*math.cos(math.radians(a)), 3), round(y+(rr+g)*math.sin(math.radians(a)), 3)))
        return hull2(pts)
    band = grp("band", [grp("turn", [poly("outer", outline(.17), -.6, .6, RED), poly("inner", outline(-.04), -1, 1, RED2, mode="sub")], rotate=[0, 90, 0])])
    TOP = H+1.36+.79+.1
    def loop(sg):
        z = 1.3*sg
        ringy = [cyl("o", [0, 0, z], 1, 1.3, RED, rotate=[0, 0, 90]), cyl("i", [0, 0, z], 1, 2, RED2, rotate=[0, 0, 90], mode="sub")]
        ringy[0]["size"] = [1.25, 1.3, 2.7]; ringy[1]["size"] = [.86, 2, 2.3]
        waist = grp("taper", [box("all", [0, 0, z], [1.3, 3, 3], RED),
                              box("side_a", [1.56, 0, 1.0*sg], [2, 3, 6], RED, rotate=[0, 17*sg, 0], mode="sub"), box("side_b", [-1.56, 0, 1.0*sg], [2, 3, 6], RED, rotate=[0, -17*sg, 0], mode="sub")], mode="intersect")
        return put(f"loop{sg}", [grp("l", ringy+[waist])], (0, TOP+.25, 0), (-13*sg, 9, 0))
    def tail(sg, ang, ln):
        kids = [box("strip", [sg*ln/2, 0, 0], [ln, .18, .92], RED2, round=.2),
                box("notch_a", [sg*(ln+.12), 0, 0], [.6, 1, .6], RED2, rotate=[0, 45, 0], mode="sub")]
        return put(f"tail{sg}", kids, (0, TOP+(.02 if sg > 0 else .03), 0), (0, ang, -1.2*sg))
    cloth = [band, loop(1), loop(-1), tail(1, -24, 3.0), tail(-1, -30, 2.6),
             el("knot", (0, TOP+.2, 0), (1.05, .72, .82), RED), sub(tube("crease", [(-.6, TOP+.5, .22, .1), (0, TOP+.6, 0, .1), (.6, TOP+.5, -.2, .1)], RED2), blend=.08)]
    about = "Mass: three quills of cinnamon 11 cm long, two below and one on top, each one sheet curled in from both sides into a double scroll; a flat red ribbon drawn round all three with a knot, two loops and two notched tails."
    turned = lambda k: [grp("bundle", k, rotate=[0, 118, 0])]
    low = H-.72-TH/2-.02
    return about, tags("cinnamon"), [lay("Spice", turned(sticks), .8, -low+.08), lay("Cloth", turned(cloth), .5, -low+.08)]

# ================================================================ chili
@piece
def chili_pepper():
    RED, G, G2 = "#d8150f", "#549026", "#41751c"
    # one long bow in the ground plane, thick shoulder at +x, the tip a little lifted
    spine = [(-6.3, .55, 2.55, .07), (-5.2, .52, 1.55, .3), (-3.8, .66, .62, .57), (-2.1, .88, -.08, .85), (-.2, 1.1, -.45, 1.08), (1.8, 1.24, -.42, 1.24), (3.4, 1.3, -.05, 1.25), (4.15, 1.3, .2, 1.08)]
    body = [tube("pod", spine, RED)]
    for i, pts in enumerate((((-2.6, 1.95, -.05), (.2, 2.34, -.45), (2.6, 2.5, -.3)), ((-1.0, 1.55, .72), (1.4, 1.75, .86), (3.0, 1.8, 1.04)), ((-1.8, 1.45, -1.08), (.6, 1.7, -1.62), (2.8, 1.9, -1.4)))):
        body.append(sub(tube(f"furrow{i}", [(*p, r) for p, r in zip(pts, (.04, .13, .05))], RED), blend=.35))
    axis = unit(V(.75, 0, .25))
    end = V(4.15, 1.3, .2); side = unit(np.cross(V(0, 1, 0), axis)); up = np.cross(axis, side)
    def skin(t, a, rr):
        """A point on the shoulder: t cm back from the end centre, a round the axis."""
        c = end-axis*t; rad_ = 1.16 if t < .6 else 1.24
        return (*(c+(side*math.cos(a)+up*math.sin(a))*rad_), rr)
    cap_field = [el("crown", end+axis*.95, (2.3, 2.9, 2.9), G, blend=0)]
    tips = []
    for i in range(6):
        a = math.radians(60*i+15); ln = 1.25+.18*(i % 2)
        cap_field.append(tube(f"lobe{i}", [skin(-.25, a, .5), skin(.42, a, .36), skin(ln-.3, a, .2), skin(ln, a, .1)], G, .08))
    cap = [grp("cap", [grp("field", cap_field), tube("shell", [(*p[:3], p[3]+.16) for p in spine[-3:]], G, mode="intersect")])]
    s0 = end+axis*1.05
    stalk_pts = [(*s0, .5), (*(s0+axis*.55+V(0, .15, 0)), .3), (*(s0+axis*1.3+V(0, .65, -.05)), .25), (*(s0+axis*1.65+V(0, 1.5, -.3)), .23), (*(s0+axis*1.5+V(0, 2.25, -.65)), .27)]
    cap.append(tube("stalk", stalk_pts, G2, .22))
    tip_ = stalk_pts[-1]
    cap.append(el("stalk_cut", V(*tip_[:3])+V(-.02, .1, -.05), (.46, .24, .46), "#a9a957", rotate=[-20, 0, 12], blend=.06))
    low = lowest(body, -7, 5.5, -2.5, 3.6, 44)
    about = "Mass: one chili lying on the table, a single long bowed pod swelling to a full shoulder and running out to a fine point, with shallow furrows; a green cap hugging the shoulder with a six-pointed scalloped edge and a bent stalk."
    return about, tags("chili_pepper"), [lay("Vegetable", body, .16, -low), lay("Vegetable_stalk", cap, .55, -low)]

# ================================================================ raisins
@piece
def raisins():
    C1, C2 = "#6b2c1f", "#813824"
    rng = random.Random(6)
    def form(k, col):
        r = random.Random(40+k)
        lx, ly, lz = ((1.46, .76, .94), (1.3, .84, .9), (1.52, .7, 1.02), (1.36, .8, .98))[k]
        def on(u, a, g=1.0):
            f = math.sqrt(max(0, 1-(u*2)**2*.9))
            return (u*lx, ly*.5*f*math.sin(a)*g, lz*.5*f*math.cos(a)*g)
        kids = [el("body", (0, 0, 0), (lx*.95, ly*.92, lz*.92), col),
                el("lump", (lx*r.uniform(.14, .24), r.uniform(-.05, .08), r.uniform(-.1, .1)), (lx*.55, ly*.98, lz*.86), col, blend=.14)]
        for i in range(4):   # raised folds, wandering
            a = 2*math.pi*i/4+r.uniform(-.3, .3); u0 = r.uniform(-.48, -.22); u1 = r.uniform(.18, .48)
            pts = [(*on(u0+(u1-u0)*j/4, a+(.32 if j % 2 else -.32)*r.uniform(.3, 1), .94), (.03, .09, .1, .085, .03)[j]) for j in range(5)]
            kids.append(tube(f"fold{i}", pts, col, .07))
        for i in range(2):
            a = 2*math.pi*i/2+.6+r.uniform(-.2, .2)
            pts = [(*on(u, a+r.uniform(-.3, .3), 1.12), rr) for u, rr in ((-.32, .02), (-.02, .06), (.3, .02))]
            kids.append(sub(tube(f"crease{i}", pts, col), blend=.1))
        return kids
    spots = []
    for n, rr, y in ((12, 3.65, .36), (7, 2.4, .46), (3, 1.0, .55)):
        for i in range(n):
            a = 2*math.pi*(i+rng.uniform(-.15, .15))/n+rr
            spots.append((rr*math.sin(a), y, rr*math.cos(a), math.degrees(a)+90+rng.uniform(-45, 45), 14))
    for n, rr, y in ((7, 2.2, .98), (2, .7, 1.18), (2, .6, 1.72)):
        for i in range(n):
            a = 2*math.pi*(i+rng.uniform(-.15, .15))/n+1.3*rr
            spots.append((rr*math.sin(a), y, rr*math.cos(a), math.degrees(a)+90+rng.uniform(-60, 60), 26))
    kids = []
    placed = []
    def gap(a, b):
        t = np.linspace(-.3, .3, 7)
        pa = V(*a[:3])+np.outer(t, V(math.cos(math.radians(a[3])), 0, -math.sin(math.radians(a[3]))))
        pb = V(*b[:3])+np.outer(t, V(math.cos(math.radians(b[3])), 0, -math.sin(math.radians(b[3]))))
        return float(np.linalg.norm(pa[:, None]-pb[None], axis=2).min())
    for x, y, z, yaw, tilt in sorted(spots, key=lambda q: (q[1] > .7, math.hypot(q[0], q[2]))):
        while placed and min(gap((x, y, z, yaw), q) for q in placed) > .74:
            q = min(placed, key=lambda q: gap((x, y, z, yaw), q))
            x, y, z = x+(q[0]-x)*.04, y+(q[1]-y)*.04*(y > q[1]), z+(q[2]-z)*.04
        placed.append((x, y, z, yaw, tilt))
    spots = placed
    for i, (x, y, z, yaw, tilt) in enumerate(spots):
        kids.append(put(f"raisin{i}", form(i % 4, C2 if i % 3 == 1 else C1), (x, y, z), (rng.uniform(-90, 90), yaw, rng.uniform(-tilt, tilt))))
    low = -.08
    about = "Mass: a low heap of 33 raisins at true size (1.2 to 1.5 cm), four unlike wrinkled forms turned every way, each covered in fine wandering folds and creases."
    return about, tags("raisins"), [lay("Fruit", [grp("heap", kids)], .42, -low)]


# ================================================================ diaper
@piece
def diaper():
    W, W2, BLUE, TAB, YEL = "#f6f6f2", "#e9ecec", "#4f9fe0", "#a9d6f4", "#ffd21a"
    A, B, H = 14.6, 6.8, 21.0          # half width and half depth at the waist, height
    LX, LY, LR = 15.6, 1.2, 9.3         # the leg holes: circles in the front view
    zs = lambda x, g=0.0: (B+g)*math.sqrt(max(0.02, 1-(x/(A+g))**2))
    def oval(n, g, y0, y1, col, **k): return S("cylinder", n, [0, (y0+y1)/2, 0], [2*(A+g), y1-y0, 2*(B+g)], col, **k)
    legs = lambda nm, g, col: cyl(nm, [LX, LY, 0], LR+g, 30, col, axis="z", mode="sub", mirror="x", blend=.5)
    body = grp("shell", [oval("outer", 0, 0, H, W, round=.12),
                         el("padding", (0, 6.2, 0), (13.5, 12.4, 2*B+2.2), W, blend=1.6),
                         legs("legs", 0, W2),
                         S("cylinder", "hollow", [0, 13.6, 0], [2*(A-1.1), 22, 2*(B-1.1)], W2, mode="sub", round=.25, blend=.4)])
    cloth = [body]
    ang = [math.radians(a) for a in range(92, 182, 11)]
    for sg in (1, -1):
        for side in (1, -1):
            pts = []
            for i, a in enumerate(ang):
                x = LX+(LR+.35)*math.cos(a); y = LY+(LR+.35)*math.sin(a)
                if y < .7 or x > A-.3: continue
                pts.append((sg*x, y, side*(max(zs(x), 0)+.05), .55))
            cloth.append(tube(f"cuff{sg}{side}", pts, W))
            for j, (p, q) in enumerate(zip(pts, pts[1:])):
                for h, f in enumerate((.15, .65)):
                    m = V(*p[:3])*(1-f)+V(*q[:3])*f
                    d = unit((m-V(sg*LX, LY, m[2]))*V(1, 1, 0))
                    e = m+d*(1.7 if h else 1.2)
                    e[2] = side*(zs(min(abs(e[0]), A-.2))-.02); m[2] = side*(zs(min(abs(m[0]), A-.2))+.08)
                    cloth.append(tube(f"pucker{sg}{side}{j}{h}", [(*m, .3), (*e, .05)], W, .35))
    for i, x in enumerate((-5.2, -2.6, 2.7, 5.0)):
        cloth.append(sub(tube(f"fold{i}", [(x*.55, 1.8, zs(x*.5)+1.15, .05), (x*.85, 4.6, zs(x*.8)+1.05, .17), (x, 8.2, zs(x)+.45, .03)], W2), blend=.45))
    for i, x in enumerate((-6.0, -3.0, 0.4, 3.4, 6.2)):
        cloth.append(sub(tube(f"back_fold{i}", [(x*.7, 2.2, -zs(x*.6)-1.0, .05), (x*.9, 6.0, -zs(x*.9)-.7, .16), (x, 11.0+(i % 2)*3, -zs(x)-.35, .03)], W2), blend=.4))
    cloth.append(grp("panel", [oval("p", .22, 10.6, 15.6, W), oval("p_in", -.3, 9, 17, W, mode="sub"), box("p_x", [0, 13, B], [16.5, 7, B*2], W, round=.25, mode="intersect")]))
    band = grp("band", [oval("o", .35, H-2.4, H+.35, BLUE, round=.1), oval("i", -1.15, H-6, H+3, BLUE, mode="sub"),
                        grp("g", [tube("gather", [(0, H-2.7, -B-.7, .12), (0, H-1.0, -B-.55, .16), (0, H+.7, -B-.7, .12)], "#3f86c8")], mode="sub", blend=.3, repeat=lin(9, 1, 1, 1.5, 0, 0))])
    def tab(sg):
        return grp(f"tab{sg}", [grp("t", [oval("o", .75, H-6.6, H-2.0, TAB, round=.05), oval("i", -.1, H-9, H, TAB, mode="sub"),
                                          box("cut", [sg*11.2, H-4.3, B], [6.6, 3.7, B*2], TAB, round=.4, mode="intersect")]),
                                box("grip", [sg*8.6, H-4.3, zs(8.6, .75)-.05], [1.3, 2.8, .45], "#d8eefb", round=.5, rotate=[0, sg*24, 0])])
    dot = [el("dot", (0, 13.1, zs(0, .22)+.02), (3.2, 3.2, .7), YEL)]
    about = "Mass: a soft thick pants shape, oval at the waist, hollow, with two round leg openings edged by gathered cuffs, a blue waistband, two tabs wrapping from the sides to a front panel and a yellow dot."
    return about, tags("diaper"), [lay("Cotton", cloth, .85), lay("Plastic", [band, tab(1), tab(-1)]+dot, .45)]

# ================================================================ tornado
@piece
def tornado():
    G1, G2, G3 = "#b3b9bd", "#cdd1d4", "#969da3"
    r = random.Random(5)
    H = 2.02
    def axis(t): return V(.30*math.sin(t*3.6+.3)*(1-t*.55)-.09, .06+H*t, .17*math.sin(t*4.6)*(1-t*.6))
    def rad_(t): return .075+.78*t**1.7
    funnel = [tube("core", [(*axis(t), rad_(t)*.7) for t in (0, .08, .17, .27, .38, .5, .6, .7, .76)], G3)]
    for i in range(7):
        ph = 2*math.pi*i/7; pts = []
        end = 1.0+r.uniform(-.03, .09)
        for j in range(17):
            t = end*j/16
            a = ph+7.6*t**.72+r.uniform(-.05, .05)
            tt = min(t, 1.0)
            rr = rad_(tt)*(1+max(0, t-.9)*1.6)
            thick = max(.035, rad_(tt)*(.33 if i % 2 else .25))*(1 if j < 14 else (.72, .42, .14)[j-14])
            pts.append((*(axis(t)+V(math.cos(a)*rr*.73, 0, -math.sin(a)*rr*.73)), thick))
        funnel.append(tube(f"band{i}", pts, (G1, G2, G1, G3, G2, G1, G2)[i], .015))
    for i, (t0, span, out, lift) in enumerate(((.99, 2.6, .34, .08), (.94, 2.2, .26, -.02), (.88, 2.0, .2, .06), (1.02, 1.8, .22, .1), (.74, 1.7, .17, .05), (.55, 1.6, .12, .07))):
        a0 = i*2.3; pts = []
        for j in range(7):
            u = j/6; a = a0+span*u; t = t0+lift*u
            rr = rad_(min(t0, 1))*.78+out*u**1.5
            pts.append((*(axis(t)+V(math.cos(a)*rr, 0, -math.sin(a)*rr)), (.06, .075, .066, .052, .038, .024, .012)[j]*(1+t0*.3)))
        funnel.append(tube(f"torn{i}", pts, G2 if i % 2 else G1, .02))
    top = axis(1.0)
    wood = []
    for i in range(13):
        t = (.06, .13, .2, .3, .38, .46, .55, .62, .7, .78, .84, .25, .5)[i]; a = i*2.4+.5
        rr = rad_(t)*.99+.015
        p = axis(t)+V(math.cos(a)*rr, 0, -math.sin(a)*rr)
        ln = r.uniform(.2, .38)
        wood.append(box(f"plank{i}", R(p), [ln, r.uniform(.035, .05), r.uniform(.07, .1)], "#9a6a3a" if i % 3 else "#7c5029", round=.15,
                        rotate=[round(r.uniform(-35, 35), 1), round(math.degrees(a)+90+r.uniform(-30, 30), 1), round(r.uniform(-30, 30), 1)]))
    base = axis(0)
    dust = [cyl("floor", [float(base[0]), .03, float(base[2])], .42, .06, "#b39d78", round=.4)]
    for i in range(14):
        a = r.uniform(0, 6.28); rr = r.uniform(.46, .62); d = r.uniform(.07, .13)
        dust.append(ball(f"clump{i}", R(base*V(1, 0, 1)+V(math.cos(a)*rr, d*.22, -math.sin(a)*rr)), [round(d*1.2, 3), round(d*.8, 3), round(d, 3)], "#b39d78", blend=.03))
    for i in range(30):
        inner = i >= 19
        a = i*(2*math.pi/(11 if inner else 19))+(.3 if inner else 0)
        rr = r.uniform(.2, .26) if inner else r.uniform(.38, .5)
        d = r.uniform(.15, .25) if inner else r.uniform(.14, .27)
        p = base+V(math.cos(a)*rr, 0, -math.sin(a)*rr); p[1] = d*.2
        dust.append(ball(f"puff{i}", R(p), [round(d*1.3, 3), round(d*.75, 3), round(d, 3)], ("#c2ad88", "#b39d78", "#a8926c")[i % 3], blend=.04, rotate=[0, round(math.degrees(a)+90, 1), round(r.uniform(-20, 20), 1)]))
    dust += [box("ground", [0, 5, 0], [10, 10, 10], "#b39d78", mode="intersect")]
    about = "Mass: a funnel of seven thick bands winding round one bent axis in the same sense, thin and crooked at the foot, wide and torn at the top, loose ragged strips flying off, planks caught in it and a ring of thrown-up dust."
    return about, tags("tornado"), [L("Ceramic", funnel, .85), L("Wood", wood, .8), L("Sand", dust, 1.0)]

# ================================================================ meteor
@piece
def meteor():
    ROCK, ROCK2, IN, IN2 = "#8e705b", "#816552", "#66503f", "#5a4538"
    r = random.Random(8)
    C = V(0, .56, 0)
    body = [el("core", C, (1.36, 1.05, 1.22), ROCK),
            el("knee", C+V(.33, -.06, .16), (.9, .78, .86), ROCK, blend=.14), el("brow", C+V(-.3, .17, -.08), (.86, .76, .9), ROCK2, blend=.12),
            el("heel", C+V(.02, -.1, -.34), (.95, .7, .8), ROCK, blend=.13), el("chin", C+V(-.25, -.12, .3), (.72, .6, .7), ROCK2, blend=.11)]
    for i in range(14):
        y = 1-2*(i+.5)/14; a = 2.39996*i; q = math.sqrt(1-y*y)
        n = unit(V(q*math.cos(a)+r.uniform(-.2, .2), y, q*math.sin(a)+r.uniform(-.2, .2)))
        d = float(np.linalg.norm(n*V(.71, .55, .64)))*r.uniform(.84, 1.02)
        body.append(plane(f"facet{i}", [float(v) for v in n], [float(v) for v in C+n*d], ROCK if i % 3 else ROCK2, 4.0, blend=.035))
    F = Field([x for x in body if x.get("brush") != "cube"])
    Fp = [(unit(V(q*math.cos(2.39996*i), 1-2*(i+.5)/14, q*math.sin(2.39996*i))), 0) for i in range(14) for q in [0]]
    planes = []
    for x in body:
        if x.get("mode") == "intersect":
            M = rot(x["rotate"]); n = M @ V(0, 0, 1); planes.append((n, float(n @ (V(*x["at"])+n*2.0))))
    def surf(d):
        d = unit(V(*d)); lo, hi = 0.0, 1.4
        for _ in range(24):
            m = (lo+hi)/2; p = C+d*m
            v = max([F(p)]+[float(n @ p)-o for n, o in planes])
            lo, hi = (m, hi) if v < 0 else (lo, m)
        return C+d*lo
    def normal(d):
        d = unit(V(*d)); u = unit(np.cross(d, V(.3, 1, .2))); v = np.cross(d, u); e = .13
        a, b, c, q = surf(d+u*e), surf(d-u*e), surf(d+v*e), surf(d-v*e)
        n = unit(np.cross(a-b, c-q))
        return n if n @ d > 0 else -n
    craters = []
    for i, (d, rr, dp) in enumerate((((.3, .5, 1.0), .24, .12), ((-.75, .7, .45), .17, .085), ((.5, 1.0, -.25), .15, .06), ((1.0, .25, .1), .15, .07), ((-.55, .12, 1.0), .1, .055), ((-.15, 1.0, .35), .08, .04),
                                     ((1.0, .75, .65), .065, .04), ((-1.0, .2, -.4), .22, .1), ((.15, .55, -1.0), .2, .09), ((.9, .1, -.75), .11, .05), ((-.5, .85, -.7), .095, .045))):
        p = surf(d); n = normal(d); M = basis_y(n)
        craters.append(put(f"rim{i}", [el("swell", (0, 0, 0), (rr*2.9, rr*.55, rr*2.9), ROCK2 if i % 2 else ROCK)], p-n*.02, euler(M), mode="add", blend=.07))
        dp *= .62
        sr = (rr*rr+dp*dp)/(2*dp)
        craters.append(ball(f"bowl{i}", R(p+n*(rr*.14+sr-dp)), [round(2*sr, 4)]*3, IN if i % 3 else IN2, mode="sub", blend=.022))
    lumps = []
    for i in range(16):
        y = r.uniform(-.2, 1); a = r.uniform(0, 6.28); d = V(math.cos(a), y, math.sin(a)); p = surf(d); s = r.uniform(.07, .15)
        lumps.append(el(f"knob{i}", p-unit(d)*s*.2, (s*1.3, s*.8, s), ROCK if i % 2 else ROCK2, blend=.03, rotate=[r.uniform(-40, 40), r.uniform(0, 180), 0]))
    stone = [grp("rock", body+lumps+craters)]
    E1, E2, E3 = "#8a6844", "#77583a", "#9b7a53"
    earth = [cyl("floor", [0, .03, 0], .9, .06, E2),
             grp("lip", [lathe("cone", [0, .1, 0], [[1.0, -.1], [.94, -.02], [.82, .1]], E1), el("dish", (0, .27, 0), (1.55, .42, 1.55), E2, mode="sub", blend=.03)])]
    for i in range(34):
        a = i*2*math.pi/22+r.uniform(-.08, .08) if i < 22 else r.uniform(0, 6.28)
        rr = r.uniform(.82, .93) if i < 22 else r.uniform(.96, 1.04)
        s = r.uniform(.15, .3) if i < 22 else r.uniform(.07, .13)
        y = s*(.45 if i < 22 else .24)
        earth.append(rock(f"clod{i}", (math.cos(a)*rr, y, math.sin(a)*rr), (s*1.25, s*.8, s), (E1, E2, E3)[i % 3], 500+i, (r.uniform(-25, 25), -math.degrees(a)+90, r.uniform(-25, 25)), faces=7))
    earth.append(box("ground", [0, 5, 0], [10, 10, 10], E2, mode="intersect"))
    about = "Mass: one uneven rock with broad facets and knobs, thirteen craters of different width and depth, each bowl inside a raised rim, resting in a thrown-up lip of earth clods."
    return about, tags("meteor"), [L("Stone", stone, .9), L("Soil", earth, 1.0)]

# ================================================================ bird nest
@piece
def bird_nest():
    BR = ("#7a5530", "#8f683c", "#66462a", "#a07c4a")
    r = random.Random(11)
    def R_(y): return float(np.interp(y, [0, 1, 2.5, 4.5, 6, 7], [4.0, 6.6, 9.1, 10.2, 9.4, 8.5]))
    core = [grp("bowl", [lathe_y("out", [(0, .25), (3.2, .4), (6.0, 1.2), (8.3, 2.7), (9.3, 4.4), (8.6, 5.6), (7.6, 5.9)], "#5c4027"),
                         sub(el("hollow", (0, 7.0, 0), (14.4, 10.6, 14.4), "#66462a"), blend=.4)])]
    twigs = []
    for i in range(132):
        y = .5+6.0*((i*.618) % 1)+r.uniform(-.2, .2); a0 = r.uniform(0, 6.28); span = r.uniform(1.1, 2.3)
        r0 = R_(y); d0 = r.uniform(-1.1, .1); d1 = r.uniform(-.5, .75)
        if i % 7 == 0: d1 = r.uniform(1.2, 2.4)
        if i % 3 == 0: span *= .6; d0 = r.uniform(-2.0, -1.0); d1 = r.uniform(.3, 1.1)
        dy = r.uniform(3.0, 5.0)*(1 if i % 2 else -1) if i % 3 == 0 else r.uniform(-1.8, 1.8); th = r.uniform(.17, .3); pts = []
        for j in range(5):
            u = j/4; a = a0+span*u
            yy = max(th*.8, min(7.0, y+dy*(u-.5)+r.uniform(-.2, .2)))
            rr = R_(yy)+d0+(d1-d0)*u+r.uniform(-.15, .15)-.25
            if yy > 5.9: rr = max(rr, 7.6)
            pts.append((rr*math.cos(a), yy, rr*math.sin(a), th*(1-.45*u)))
        twigs.append(tube(f"twig{i}", pts, BR[i % 4]))
    for i in range(34):    # rim: tight round weave
        a0 = i*.62; y = 5.6+.8*((i*.37) % 1); pts = []
        for j in range(5):
            a = a0+j*.34; rr = 8.0+1.0*((i*.73) % 1)+math.sin(j*1.9+i)*.45
            pts.append((rr*math.cos(a), y+math.sin(j*2.4+i*1.7)*.45, rr*math.sin(a), .26-.03*j))
        twigs.append(tube(f"rim{i}", pts, BR[(i+1) % 4]))
    lining = []
    for i in range(84):
        a0 = r.uniform(0, 6.28); e = r.uniform(.05, 1.0) if i < 60 else r.uniform(.8, 1.12); rr = 6.9*e**.5; pts = []
        for j in range(4):
            a = a0+j*.5; q = min(7.05, rr+r.uniform(-.35, .35))
            y = 7.0-5.3*math.sqrt(max(0, 1-(q/7.2)**2))+.12
            pts.append((q*math.cos(a), y, q*math.sin(a), .1))
        lining.append(tube(f"straw{i}", pts, ("#c3a46c", "#b08f5a", "#d4ba86")[i % 3]))
    pad = [sub_ for sub_ in [el("pad", (0, 2.6, 0), (9.6, 1.4, 9.6), "#b7995f")]]
    prof = [(0, -1.95), (.55, -1.86), (1.05, -1.52), (1.38, -.95), (1.5, -.25), (1.38, .55), (1.05, 1.25), (.64, 1.75), (.28, 1.93), (0, 1.97)]
    eggs = []
    for i, (x, y, z, yaw, tip) in enumerate(((-2.15, 4.75, .85, 35, 82), (2.15, 4.75, 1.1, -42, 84), (.05, 4.8, -2.3, 178, 80))):
        eggs.append(put(f"egg{i}", [lathe("shell", [0, 0, 0], [[a*1.3, b*1.3] for a, b in prof], ("#a9d9e6", "#b4dfea", "#a2d3e2")[i], rotate=[tip, 0, 0])], (x, y, z), (0, yaw, 0)))
    about = "Mass: a round cup of woven twigs, 140 strands running round, across and out in many directions over a dense core, a soft straw lining in the cup and three pale blue eggs of true egg form."
    return about, tags("bird_nest"), [lay("Wood", core+twigs+lining+pad, .9), lay("Food_eggs", eggs, .4)]

# ================================================================ olives
@piece
def olives():
    def olive(n, at, ln, w, col, yaw, pitch, stuffed, dimple):
        kids = [el("body", (0, 0, 0), (w, w*.97, ln), col), el("fat", (0, 0, -ln*.06), (w*1.02, w, ln*.78), col, blend=.12)]
        if stuffed:
            kids += [sub(el("hole", (0, 0, ln*.5), (w*.5, w*.5, ln*.3), dimple or "#66741a"), blend=.07)]
        else:
            kids += [sub(el("navel", (0, 0, ln*.515), (w*.24, w*.24, ln*.09), dimple), blend=.1)]
        out = [grp("fruit", kids)]
        if stuffed:
            out += [el("pimento", (0, 0, ln*.355), (w*.44, w*.42, ln*.14), "#d22a18"),
                    el("pim_fold", (w*.06, w*.05, ln*.41), (w*.2, w*.15, ln*.07), "#e4432a", blend=.05)]
        return put(n, out, at, (pitch, yaw, 0))
    G1, G2, G3, K1, K2 = "#8c9a1f", "#9aa328", "#7e8c1c", "#3a1c2c", "#2a1723"
    fruit = [olive("o1", (-1.55, .93, 1.0), 2.55, 1.86, G1, -32, -6, True, None),
             olive("o2", (.75, .88, 1.3), 2.3, 1.76, K1, 62, 4, True, "#2a1420"),
             olive("o3", (1.45, .98, -.65), 2.65, 1.96, G2, 118, -10, True, None),
             olive("o4", (-.95, .9, -.95), 2.4, 1.8, K2, -118, 8, True, "#1c0e15"),
             olive("o5", (.0, 2.24, .08), 2.45, 1.78, G3, 14, -18, True, None)]
    stem = [tube("twig", [(-4.2, .2, -1.2, .17), (-2.9, .3, -2.15, .19), (-1.1, .55, -2.3, .17), (.5, 1.15, -1.75, .13), (1.0, 1.55, -1.15, .08)], "#6b5a2c"),
            tube("twig_side", [(-2.9, .3, -2.15, .15), (-3.3, .35, -3.0, .1)], "#6b5a2c", .05)]
    lv = [("a", (-3.3, .36, -3.0), 158, 3, 8), ("b", (-4.15, .24, -1.25), 196, 2, -6), ("c", (-2.6, .33, -2.2), 60, 3, 12), ("d", (-1.1, .58, -2.3), 22, 6, -10)]
    leaves = [leaf("leaf_"+n, at, yaw, p, roll, 2.7, .52, "#5c7a34" if i % 2 else "#4f6e2e", "#9db572", sag=.05, fold=14, t=.16) for i, (n, at, yaw, p, roll) in enumerate(lv)]
    stem = [grp("sprig", stem, at=[.14, 0, 0], size=.93)]; leaves = [grp("sprig_leaves", leaves, at=[.14, 0, 0], size=.93)]
    low = .03
    about = "Mass: five olives of unlike size at true scale, three green and two black, each with a red pimento set in the hole,, heaped beside a small olive twig with narrow folded leaves."
    return about, tags("olives"), [lay("Vegetable", fruit, .22, low), lay("Leaf", stem+leaves, .6, low)]

# ================================================================ blueberries
@piece
def blueberries():
    r = random.Random(17)
    def berry(n, at, d, col, tilt, yaw):
        h = d*.9
        kids = [el("body", (0, 0, 0), (d, h, d), col),
                sub(el("eye", (0, h*.55, 0), (d*.4, h*.3, d*.4), "#1d2440"), blend=.04)]
        ph = r.uniform(0, 72)
        for i in range(5):
            a = math.radians(72*i+ph); s, c = math.sin(a), math.cos(a)
            kids.append(tube(f"sepal{i}", [(s*d*.14, h*.44, c*d*.14, d*.062), (s*d*.215, h*.485, c*d*.215, d*.04), (s*d*.29, h*.52, c*d*.29, .012)], "#27314f", .02))
        return put(n, kids, at, (tilt, yaw, r.uniform(-12, 12)))
    COL = ("#415486", "#384a7a", "#4a5e90")
    spots = [(-2.45, -.7), (-1.5, 1.35), (.05, 2.1), (1.6, 1.45), (2.55, -.2), (1.55, -1.7), (-.05, -2.1), (-1.55, -1.95), (-.85, -.35), (.75, -.25), (.05, .75), (-3.0, .9), (3.05, 1.55)]
    fruit = []
    for i, (x, z) in enumerate(spots):
        d = r.uniform(1.42, 1.7)
        fruit.append(berry(f"b{i}", (x*1.02, d*.44, z*1.02), d, COL[i % 3], r.uniform(10, 70), math.degrees(math.atan2(x, z))+r.uniform(-50, 50)))
    for i, (x, y, z) in enumerate(((-1.6, 1.8, -.2), (-.75, 1.85, 1.0), (.8, 1.8, .95), (1.6, 1.75, -.35), (.45, 1.85, -1.2), (-.8, 1.8, -1.15), (.0, 2.02, -.1), (-.55, 2.95, -.1), (.65, 2.9, .2))):
        d = r.uniform(1.38, 1.64)
        fruit.append(berry(f"t{i}", (x, y, z), d, COL[(i+1) % 3], r.uniform(5, 55) if y > 2 else r.uniform(30, 65), math.degrees(math.atan2(x, z+.01))+r.uniform(-60, 60)))
    leaves = [leaf("leaf_a", (-2.3, .22, .25), 200, 5, 8, 3.1, 1.05, "#4c8a32", "#9cc668", sag=.06, fold=13, t=.2),
              leaf("leaf_b", (2.15, .24, .65), -40, 6, -9, 2.7, .92, "#3f7a2b", "#8fbb5e", sag=.07, fold=14, t=.2)]
    low = 0
    about = "Mass: a little heap of 22 blueberries of slightly unlike size, each a squat sphere with a sunken eye ringed by a five-pointed star crown, with two leaves on a short twig."
    return about, tags("blueberries"), [lay("Fruit", fruit, .55, -low), lay("Leaf", leaves, .6, .05)]

# ================================================================ meatballs
@piece
def meatballs():
    M1, M2, M3 = "#7c4020", "#6c351a", "#8c4b26"
    SA, SA2 = "#c22d14", "#d2421c"
    CH, CH2 = "#f1ece2", "#4a7ab0"
    plate = [grp("dish", [lathe_y("out", [(0, 0), (7.4, .02), (8.6, .5), (11.4, 2.0), (12.9, 2.75), (13.0, 3.05), (12.7, 3.2)], CH),
                          sub(lathe_y("well", [(0, 1.0), (7.6, 1.08), (8.9, 1.55), (10.6, 2.55), (11.6, 3.0), (12.0, 3.6)], CH), blend=.25)]),
             S("cylinder", "foot_gap", [0, 0, 0], [12, .5, 12], "#ded8cc", mode="sub")]
    r = random.Random(23)
    balls, sauce = [], []
    spots = [(4.7*math.sin(a), 3.4, 4.7*math.cos(a)) for a in (math.radians(60*i+12) for i in range(6))]+[(0, 3.6, 0), (-2.3, 7.0, -.9), (2.2, 6.9, -1.2), (.2, 6.9, 2.2)]
    for i, p in enumerate(spots):
        d = r.uniform(4.45, 5.0); col = (M1, M2, M3)[i % 3]; P = V(*p)
        body = [el("ball", P, (d, d*.94, d*.98), col, rotate=[0, r.uniform(0, 180), 0])]
        for k in range(22):
            y = 1-2*(k+.5)/22; a = 2.39996*k+r.uniform(-.3, .3); q = math.sqrt(1-y*y)
            n = V(q*math.cos(a), y, q*math.sin(a))
            s = r.uniform(.9, 1.6)
            body.append(el(f"crumb{k}", P+n*(d/2-s*.38), (s, s*.82, s*.92), col, blend=.16, rotate=[r.uniform(-50, 50), r.uniform(0, 180), r.uniform(-50, 50)]))
        balls.append(grp(f"meatball{i}", body))
        top = P+V(r.uniform(-.5, .5), d*.5, r.uniform(-.5, .5))
        spot = [el("cap", top, (d*r.uniform(.66, .84), d*.44, d*r.uniform(.6, .8)), SA, rotate=[0, r.uniform(0, 180), 0])]
        out = math.atan2(P[0], P[2]) if abs(P[0])+abs(P[2]) > .5 else r.uniform(0, 6.28)
        for k in range(3):
            a = out+(k-1)*1.6+r.uniform(-.4, .4); ln = r.uniform(.55, .95)
            q = lambda e: P+V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*d*.5
            spot.append(tube(f"run{k}", [(*q(1.25), .8), (*q(1.0-ln*.6), .5), (*q(.75-ln), .42)], SA))
        sauce.append(inlay(f"glaze{i}", [body[0]], spot, SA if i % 3 else SA2, 1.05, .25))
    pool = [cyl("pool", [0, 1.45, 0], 8.0, 1.1, SA, round=.35)]
    for i in range(13):
        a = i*2*math.pi/13+r.uniform(-.2, .2); rr = r.uniform(6.8, 7.9); s = r.uniform(2.6, 4.4)
        pool.append(el(f"edge{i}", (rr*math.sin(a), 1.55, rr*math.cos(a)), (s, 1.25, s*.85), SA, blend=.5, rotate=[0, math.degrees(a), 0]))
    for i in range(6):
        a = math.radians(60*i+42)
        pool.append(el(f"heap{i}", (3.4*math.sin(a), 2.5, 3.4*math.cos(a)), (3.6, 2.6, 3.6), SA2 if i % 2 else SA, blend=.8))
    basil = [leaf("basil_a", (-.2, 9.5, .3), 25, 8, 14, 3.9, 1.3, "#2f7d2a", "#80b957", sag=.09, fold=15, t=.24),
             leaf("basil_b", (.0, 9.55, .2), 168, 14, -12, 3.3, 1.15, "#3b8c32", "#8cc262", sag=.1, fold=16, t=.24),
             tube("basil_stem", [(0, 8.6, .1, .24), (0, 9.6, .25, .2)], "#4c8a32")]
    about = "Mass: ten meatballs of minced meat, each rough with many small blended crumbs, heaped on a shallow plate in thick tomato sauce that pools between them and runs down from a spoonful on each, with two basil leaves."
    return about, tags("meatballs"), [lay("Ceramic", plate, .2), lay("Meat", balls, .7), lay("Food", pool+sauce, .25), lay("Leaf", basil, .55)]

# ================================================================ sundae
@piece
def sundae():
    GL = "#cfe8ee"
    VAN, PINK, CHOC_ICE = "#fbe9ae", "#f59bb0", "#a8693c"
    SAUCE = "#3f1c0c"
    r = random.Random(31)
    bowl_out = [(1.3, 7.0), (2.9, 7.8), (4.5, 9.6), (5.4, 12.0), (5.9, 14.4), (6.6, 15.8), (7.4, 16.6)]
    glass = [lathe_y("foot", [(5.0, 0), (5.1, .35), (4.4, .75), (2.2, 1.2), (1.1, 2.0), (.85, 4.0), (1.55, 5.0), (.85, 5.9), (1.2, 7.0), (2.4, 7.7)], GL),
             grp("bowl", [lathe_y("out", bowl_out, GL), lathe_y("in", [(0, 7.9), (2.4, 8.3), (3.95, 9.9), (4.85, 12.1), (5.35, 14.3), (6.05, 15.8), (7.0, 17.0)], GL, mode="sub"),
                          grp("scallops", [el("bite", (0, 17.15, 7.4), (3.1, 1.6, 3.0), GL)], mode="sub", blend=.2, repeat=rad(10, 0, "y")),
                          grp("flutes", [tube("flute", [(0, 8.6, 4.15, .1), (0, 12.0, 5.8, .24), (0, 15.0, 6.55, .26), (0, 16.3, 7.45, .2)], GL)], mode="sub", blend=.3, repeat=rad(10, 0, "y"))])]
    fill = [lathe_y("layer_low", [(0, 7.9), (2.4, 8.3), (3.9, 9.9), (4.4, 11.0)], VAN), lathe_y("layer_mid", [(4.35, 10.9), (4.95, 12.3), (5.1, 13.1)], PINK), lathe_y("layer_top", [(5.1, 13.0), (5.35, 14.3), (5.3, 15.0), (0, 15.4)], VAN)]
    def scoop(n, p, rad__, col, seed, turn):
        rr = random.Random(seed); P = V(*p)
        kids = [grp("dome", [el("ball", P, (rad__*2, rad__*1.9, rad__*2), col),
                             box("flat", P+V(0, rad__*.75, 0), (rad__*3, rad__*2.55, rad__*3), col, mode="intersect", rotate=[turn[0], 0, turn[1]])])]
        for i in range(16):
            a = 2*math.pi*i/16+rr.uniform(-.14, .14); s = rr.uniform(1.0, 1.75)
            q = P+V(math.sin(a)*rad__*.84, -rad__*.46+rr.uniform(-.25, .3), math.cos(a)*rad__*.9)
            kids.append(el(f"skirt{i}", q, (s*1.15, s*.66, s), col, blend=.14, rotate=[rr.uniform(-30, 30), math.degrees(a), rr.uniform(-35, 35)]))
        for i in range(5):
            a = rr.uniform(0, 6.28); e = rr.uniform(.05, .9)
            nv = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))
            q = P+nv*rad__*.93
            kids.append(el(f"curl{i}", q, (2.3, .8, 1.5), col, blend=.3, rotate=[rr.uniform(-60, 60), rr.uniform(0, 180), rr.uniform(-60, 60)]))
        return grp(n, kids)
    S1 = ((-2.75, 16.9, 1.1), 3.3, VAN); S2 = ((2.75, 16.9, .9), 3.3, PINK); S3 = ((.1, 19.4, -1.4), 3.5, CHOC_ICE)
    scoops = [scoop("vanilla", *S1, 1, (8, 10)), scoop("strawberry", *S2, 2, (6, -10)), scoop("cocoa", *S3, 3, (-8, 0))]
    choc = []
    for i, (p, rr_, _) in enumerate((S1, S2, S3)):
        P = V(*p)
        top = P+V(0, rr_*.93, 0)
        spot = [el("pour", top+V(0, .1, 0), (rr_*1.45, rr_*.85, rr_*1.35), SAUCE)]
        for k in range(5 if i == 2 else 4):
            a = math.radians((72 if i == 2 else 90)*k+(20, -25, 0)[i]+r.uniform(-15, 15)); e = r.uniform(-.1, .35)
            q = lambda e_, g=1.0: P+V(math.sin(a)*math.cos(e_), math.sin(e_)*.95, math.cos(a)*math.cos(e_))*rr_*g
            spot.append(tube(f"run{k}", [(*q(1.3), .95), (*q(.75), .55), (*q(e+.2), .44), (*q(e), .62)], SAUCE))
        choc.append(inlay(f"sauce{i}", [el("ball", P, (rr_*2, rr_*1.9, rr_*2), SAUCE)], spot, SAUCE, .34, .2))
        for k in range(4 if i == 2 else 3):
            a = math.radians((20, -25, 0)[i]+(72 if i == 2 else 90)*k)
            e = .2
            q = P+V(math.sin(a)*math.cos(e), math.sin(e)*.95, math.cos(a)*math.cos(e))*(rr_+.2)
            choc.append(el(f"drop{i}_{k}", q, (.85, 1.25, .85), SAUCE, blend=.2))
    WF, WF2 = "#e2a94e", "#c0852f"
    wafer = put("wafer", [box("sheet", [0, 0, 0], [4.6, 9.0, .8], WF, round=.12),
                          box("g1", [0, 0, .42], [.3, 10, .3], WF2)], (2.0, 21.8, -2.7), (-12, -18, 24))
    grid = []
    for ang in (45, -45):
        for k in range(-4, 5):
            for sg in (1, -1):
                grid.append(box(f"cut{ang}_{k}_{sg}", [R([k*1.35*math.cos(math.radians(ang))])[0], R([k*1.35*math.sin(math.radians(ang))])[0], sg*.42], [.24, 12, .26], WF2, mode="sub", rotate=[0, 0, ang]))
    wafer["children"] = [wafer["children"][0]]+grid
    C = V(-.2, 23.55, -1.35)
    cherry = [el("cherry", C, (2.8, 2.6, 2.8), "#cc1426"), sub(el("dip", C+V(0, 1.45, 0), (1.1, .8, 1.1), "#9c0e1c"), blend=.15),
              tube("stalk", [(*(C+V(0, .8, 0)), .15), (*(C+V(.1, 2.1, .1)), .12), (*(C+V(.75, 3.2, .35)), .13)], "#5f7a22")]
    about = "Mass: a footed fluted glass with a scalloped rim, layered ice cream inside, three scoops with rough skirts on top, thick chocolate sauce poured over and running down in drops, a waffle wafer and a cherry."
    def inside(n, kids, g):
        clip = lathe_y("within", [(0, 7.0), (2.5+g, 8.3), (4.05+g, 9.9), (4.95+g, 12.1), (5.45+g, 14.3), (6.15+g, 15.8), (7.1+g, 17.0), (8.6, 19.0), (8.6, 30), (0, 30.5)], VAN, mode="intersect")
        return [grp(n, [grp("all", kids), clip])]
    return about, tags("sundae"), [lay("Glass", glass, .08), lay("Food_ice_cream", inside("ice", fill+scoops, 0), .7), lay("Chocolate", inside("sauce", choc, .12), .2), lay("Bread_wafer", [wafer], .75), lay("Fruit", cherry, .2)]


def count(x):
    if isinstance(x, list): return sum(count(q) for q in x)
    if "shapes" in x: return count(x["shapes"])
    if "children" in x: return count(x["children"])
    return 1

if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        path = ROOT / DIRS[name] / "candidates" / (CAND[name]+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, default=float), encoding="utf-8")
        print(name, path.stem, count(layers), "shapes")
