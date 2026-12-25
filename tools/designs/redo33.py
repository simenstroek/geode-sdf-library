"""REDO33: tornado, snowflake, emerald, tulip, holly, seaweed; easel, clipboard, paperclip, corkscrew, spatula, pitchfork.
Usage: python tools/designs/redo33.py [name ...]   (writes the candidate; no name: all). Designed in cm, groups of size .01."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L, lin
from he01 import R, euler, curve
from people import unit, V, basis
from redo12 import hull

P = "everyday/props/"
DIRS = dict(tornado=P+"nature/tornado", snowflake=P+"nature/snowflake", emerald=P+"nature/emerald", tulip=P+"nature/tulip",
            holly=P+"nature/holly", seaweed=P+"nature/seaweed", easel=P+"furniture/easel", clipboard=P+"household/clipboard",
            paperclip=P+"household/paperclip", corkscrew=P+"kitchen/corkscrew", spatula=P+"kitchen/spatula", pitchfork=P+"tools/pitchfork")
CAND = {n: "c02" for n in DIRS}; CAND["tornado"] = "c03"
OUT = {}
def piece(f): OUT[f.__name__] = f; return f

def tags(n):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None)
    return t
def lay(n, shapes, rough, metal=0, y=0.0):
    return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough, metal)
def el(n, at, d, c, **k): return ball(n, R(at), R(d), c, **k)
def sub(x, **k): return {**x, "mode": "sub", **k}
def tube(n, pts, c, blend=0, curv=1, **k):
    return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": curv, **k}
def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 4), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def turn(M): return euler(M)
def samples(ctrl, n):
    """n points evenly spaced by length along a smooth path through ctrl."""
    c = curve(ctrl, 30); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, c[:, i]) for i in range(3)], 1), d[-1]

def ribbon(name, ctrl, n, width, thick, face, col, fold=0.0, ruffle=0.0, waves=5, blend=.25, phase=0.0, over=3.2):
    """A leaf-like blade along a path: flattened ellipsoids, two halves folded at the middle.
    width(t), face = the side the blade looks to, fold in degrees, ruffle = edge wave height."""
    pts, ln = samples(ctrl, n); out = []; step = ln/(n-1)
    for i, p in enumerate(pts):
        t = i/(n-1); T = unit(pts[min(i+1, n-1)]-pts[max(i-1, 0)])
        F = V(*face); N = unit(F-T*(F @ T)); A = unit(np.cross(T, N)); w = width(t)
        for s in (-1, 1):
            f = math.radians(fold)
            a = unit(A*s*math.cos(f)+N*math.sin(f)); m = unit(N*math.cos(f)-A*s*math.sin(f))
            wave = ruffle*math.sin(2*math.pi*waves*t+phase+(0 if s > 0 else 2.2))
            a2 = unit(a*(w/2)+m*wave); m2 = unit(m-a2*(m @ a2))
            M = np.column_stack([a2, np.cross(m2, a2), m2])
            out.append(el(f"{name}_{i}_{'a' if s > 0 else 'b'}", p+a2*w*.22, (w*.6, step*over, thick), col, rotate=turn(M), blend=blend))
    return out

# ================================================================ tornado
@piece
def tornado():
    G1, G2, G3 = "#aab1b7", "#bfc5ca", "#8f969d"
    r = random.Random(7); H = 222
    def axis(t):
        foot = max(0, 1-t/.36)
        return V(-6+30*foot**2+5*math.sin(t*5.2), 10+(H-10)*t, 5*math.sin(t*7.1)*(1-t*.4)-10*foot**2)
    def rr(t): return 7+52*t**1.45+27*max(0, (t-.82)/.18)**2
    n = 14
    ts = [0.0]
    for i in range(1, n): ts.append((i/(n-1))**.86*.985)
    core = [tube("core", [(*axis(t), rr(t)*.6) for t in (0, .09, .2, .32, .45, .58, .7, .8, .88)], G3)]
    bands = []
    for i, t in enumerate(ts):
        R0 = rr(t); c = axis(t)
        gap = (axis(ts[min(i+1, n-1)])[1]-axis(ts[max(i-1, 0)])[1])/(1 if i in (0, n-1) else 2)
        h = max(7.0, gap*.78)*(1 if i < n-1 else .8)
        tx, tz = r.uniform(-4.5, 4.5), r.uniform(-4.5, 4.5)
        if i < 2: tx, tz = -9, 10
        prof = [(0, -h/2), (R0*.72, -h*.485), (R0*.93, -h*.3), (R0, 0), (R0*.95, h*.3), (R0*.76, h*.485), (0, h/2)]
        off = V(r.uniform(-.06, .06)*R0, 0, r.uniform(-.06, .06)*R0)
        bands.append(lathe(f"band{i}", R(c+off), [[round(x, 2), round(y, 2)] for x, y in prof], (G1, G2)[i % 2], rotate=[round(tx, 1), 0, round(tz, 1)]))
    # the spiral: one turn of a lip winding from each band into the next
    lips = []
    for i in range(n-1):
        a0 = i*2.25+r.uniform(-.3, .3); pts = []
        for j in range(12):
            u = j/11; t = ts[i]+(ts[i+1]-ts[i])*u; a = a0+u*5.6
            R1 = rr(t)*(.93+.05*math.sin(u*math.pi)+.025*math.sin(a*2.3+i))
            th = max(2.0, min(6.0, rr(t)*.085))*(.45+.55*math.sin(math.pi*(.08+.84*u)))
            pts.append((*(axis(t)+V(math.cos(a)*R1, 0, -math.sin(a)*R1)), th))
        lips.append(tube(f"lip{i}", pts, (G2, G1, G3)[i % 3], .8))
    # brim: a wide flat lip at the top, its top hollowed a little
    top = axis(ts[-1]); Rt = rr(ts[-1])
    pts = []
    for j in range(22):
        a = j*.42; R1 = Rt*(.93+.06*math.sin(a*1.7)+.025*math.sin(a*4.1))
        pts.append((*(top+V(math.cos(a)*R1, 2.5+1.8*math.sin(a*1.3), -math.sin(a)*R1)), 1.6+4.6*math.sin(math.pi*(j+.6)/22.2)))
    lips.append(tube("brim_lip", pts, G2, .8))
    eye = [sub(el("eye", top+V(2, 12, 0), (Rt*1.25, 20, Rt*1.25), G3), blend=2)]
    for i, rad_ in enumerate((Rt*.42, Rt*.2)):
        pts = []
        for j in range(12):
            a = j*.55+i*2.5; R1 = rad_*(1-.035*j)
            pts.append((*(top+V(2+math.cos(a)*R1, 3.3+i*-.8, -math.sin(a)*R1)), 1.2+2.2*math.sin(math.pi*(j+.5)/12)))
        eye.append(tube(f"swirl{i}", pts, G2 if i else G1, 1.2))
    wood = []
    for i, t in enumerate((.1, .2, .29, .4, .5, .57, .66, .73, .8, .87, .93, .34, .62)):
        a = i*2.4+.5; p = axis(t)+V(math.cos(a), 0, -math.sin(a))*(rr(t)*1.02+1.2)
        ln = r.uniform(17, 30)*min(1, .55+t); w = r.uniform(7, 9)
        rot = [round(r.uniform(-25, 25), 1), round(math.degrees(a)+90+r.uniform(-25, 25), 1), round(r.uniform(-28, 28), 1)]
        wood.append(grp(f"plank{i}", [box("board", [0, 0, 0], [round(ln, 1), 3.4, round(w, 1)], "#9a6a3a" if i % 3 else "#7c5029", round=.2),
                                     box("split", [round(ln*.45, 1), 0, 0], [round(ln*.3, 1), 4, 2.2], "#7c5029", rotate=[0, 12, 0], mode="sub")], at=R(p), rotate=rot))
    base = axis(0); bx, bz = float(base[0]), float(base[2])
    SAND = ("#c0aa84", "#ad966f")
    dust = [lathe("floor", [bx, 3.6, bz], [[0, -3.6], [37, -3.5], [34, -.6], [24, 1], [14, 2.6], [10, 5], [7, 8.4], [0, 8.6]], SAND[1])]
    for k, (R1, th, hgt) in enumerate(((27, 5.5, 3.0), (14, 4.6, 6.0))):
        pts = []
        for j in range(17):
            a = j*.37+k*2.4; q = R1*(1+.1*math.sin(a*3.1)+.06*math.sin(a*5.3))*(1.12-.014*j)
            pts.append((bx+math.cos(a)*q, hgt+1.2*math.sin(a*2.2), bz-math.sin(a)*q, th*(.25+.75*math.sin(math.pi*(j+.7)/17.4))))
        dust.append(tube(f"dust_swirl{k}", pts, SAND[0], 4.5))
    for i in range(16):
        a = i*2.4; q = r.uniform(36, 48); d = r.uniform(4, 8)
        dust.append(el(f"grit{i}", (bx+math.cos(a)*q*.92, d*.2, bz-math.sin(a)*q*.92), (d*1.5, d*.8, d), SAND[i % 2], rotate=[0, r.randrange(180), r.randrange(-20, 20)]))
        dust.append(rod(f"trail{i}", (bx+math.cos(a)*26, 2.6, bz-math.sin(a)*26), (bx+math.cos(a)*q*.92, 1.6, bz-math.sin(a)*q*.92), 1.5, SAND[1]))
    dust.append(box("ground", [bx, 100, bz], [200, 200, 200], SAND[1], mode="intersect"))
    about = "Tornado: fourteen nearly level, uneven rounded bands stacked on a narrow bent foot and widening to a flat brim, a spiral lip winding from each into the next, a swirled eye on top, splintered boards set into the bands and a low irregular ring of dust."
    return about, tags("tornado"), [lay("Ceramic", [grp("funnel", core+bands+lips+eye)], .8), lay("Wood", wood, .8), lay("Sand", dust, .95)]

# ================================================================ snowflake
@piece
def snowflake():
    ICE, ICE2, ICE3, ST, ST2 = "#c6eaff", "#e6f6ff", "#7fc2ee", "#8d9197", "#70747b"
    def bar(n, a, b, w, d, c, tip=True):
        """A bevelled bar in the x-y plane from a to b, ridged front and back, pointed end."""
        a, b = np.array(a, float), np.array(b, float); v = b-a; ln = float(np.linalg.norm(v)); ang = math.degrees(math.atan2(-v[0], v[1]))
        s = max(w, d*.85)*1.02
        kids = [box("flat", [0, ln/2, 0], [w, ln, d], c), box("ridge", [0, ln/2, 0], [s, ln+.2, s], c, rotate=[0, 45, 0], mode="intersect")]
        if tip: kids.append(grp("point", [box("p", [0, ln-w*1.05, 0], [w*1.42, w*1.42, d*3], c, rotate=[0, 0, 45]), box("back", [0, (ln-w*1.05)/2, 0], [w*3, ln-w*1.05, d*3], c)], mode="intersect"))
        return grp(n, kids, at=[round(float(a[0]), 3), round(float(a[1]), 3), 0], rotate=[0, 0, round(ang, 2)])
    def arm():
        out = [bar("spine", (0, 6), (0, 52), 6.4, 6.6, ICE)]
        for i, (y, ln, w) in enumerate(((21, 13, 4.6), (31.5, 16, 4.8), (42, 10, 4.2))):
            for s in (-1, 1):
                end = (s*ln*.866, y+ln*.5)
                out.append(bar(f"twig{i}{'r' if s > 0 else 'l'}", (0, y), end, w, 5.0, (ICE2, ICE, ICE2)[i]))
                if i == 1:
                    mid = (s*ln*.866*.55, y+ln*.5*.55)
                    out.append(bar(f"twiglet{'r' if s > 0 else 'l'}", mid, (mid[0], mid[1]+7), 3.2, 4.0, ICE))
        out.append(grp("bead", [box("gem", [0, 0, 0], [4.4, 4.4, 8], ICE3, rotate=[0, 0, 45]), box("cap", [0, 0, 0], [6, 6, 6], ICE3, rotate=[45, 45, 0], mode="intersect")], at=[0, 16, 0]))
        return out
    CY = 62
    flake = []
    for k in range(6):
        flake.append(grp(f"arm{k}", arm(), rotate=[0, 0, 60*k]))
    heart = [S("polygon", "hex", [0, 0, 0], [27, 7.2, 27], ICE, points=6, axis="z"),
             grp("groove", [S("polygon", "o", [0, 0, 0], [21, 10, 21], ICE3, points=6, axis="z"), S("polygon", "i", [0, 0, 0], [17, 12, 17], ICE3, points=6, axis="z", mode="sub"),
                            box("faces", [0, 0, 8], [30, 30, 10], ICE3, mode="intersect", mirror="z")], mode="sub"),
             S("polygon", "boss", [0, 0, 0], [13, 10, 13], ICE2, points=6, axis="z"),
             S("polygon", "pip", [0, 0, 0], [6, 12.4, 6], ICE3, points=6, axis="z")]
    ice = [grp("flake", flake+heart, at=[0, CY, 0])]
    stone = [lathe("foot", [0, 4, 0], [[0, -4], [24, -3.9], [24.5, -3], [24, 1], [22, 2], [18, 2.6], [17.5, 3.9], [0, 4]], ST),
             lathe("step", [0, 9, 0], [[0, -2], [14, -1.9], [13.5, 0], [9, 1.9], [0, 2]], ST2),
             sub(box("slot", [0, 12, 0], [6.6, 4, 6.8], ST2))]
    stone.append(grp("chips", [box("c", [23.5, 1.5, 6], [3, 3, 3], ST2, rotate=[30, 30, 40], mode="sub"), box("c2", [-8, 6.6, -22], [3.4, 2.4, 3], ST2, rotate=[20, 50, 30], mode="sub")], mode="sub") if False else
                 box("seam", [0, 2.5, 0], [60, .7, 60], ST2, mode="seam", blend=.7))
    about = "Snowflake ornament: six equal arms with ridged, bevelled section and pointed side twigs, a raised hexagonal heart with a groove ring, faceted beads, its lowest arm set into a turned stone foot."
    return about, tags("snowflake"), [lay("Ice", ice, .15), lay("Stone", stone, .8)]

# ================================================================ emerald
@piece
def emerald():
    # step cut, drawn in cm: 1.8 long, 1.4 wide, table up, on a small flat culet
    A, B = .90, .65
    def oct_(f, y, long=1.0):
        a, b = A*(1-(1-f)*.86), B*(1-(1-f)*1.0); c = .40*b
        return [(x, y, z) for x, z in ((a-c, b), (a, b-c), (a, -b+c), (a-c, -b), (-a+c, -b), (-a, -b+c), (-a, b-c), (-a+c, b))]
    rows = [(.55, .420), (.73, .355), (.89, .240), (1.0, .085), (1.0, .020), (.90, -.165), (.71, -.400), (.47, -.610), (.21, -.760)]
    pts = [p for f, y in rows for p in oct_(f, y)]
    G = {0: "#10b064", 1: "#087a44", 2: "#2fe08c", 3: "#04532d", 4: "#7df5ba", 5: "#0d9153"}
    def shade(m, i):
        if m[1] > .99: return "#1db56b"
        if m[1] < -.99: return "#0b7c46"
        a = int((math.degrees(math.atan2(m[2], m[0]))+382)/45) % 8
        row = sum(m[1] < v for v in (.93, .72, .45, .1, -.2, -.45, -.68, -.88))
        return G[(a*2+row*3+(a//4)) % 6]
    stone = hull("stone", pts, "#0b7c46", shade)
    cut = [grp("cut", stone["children"], at=[0, .76, 0]),
           grp("table_step", [box("o", [0, 1.18, 0], [.58, .016, .36], "#9dffd0"), box("i", [0, 1.18, 0], [.51, .05, .29], "#1db56b", mode="sub")])]
    about = "Step-cut emerald, 1.8 cm long with cut corners: a flat table with a bright inner step, three rows of crown facets, girdle and four rows of long pavilion facets down to a small flat culet, greens facet by facet."
    return about, tags("emerald"), [L("Emerald", [grp("gem", cut, size=.01)], .05, .2)]

# ================================================================ tulip
@piece
def tulip():
    RED, RED2, RED3, STEM, LEAF, LEAF2, SOIL, SOIL2 = "#fa4a42", "#ea2c33", "#ff7a68", "#77b23e", "#66a838", "#8cc254", "#5a3d28", "#47301f"
    Y0 = 34.0
    prof = [(0, 0), (2.6, .5), (4.9, 2.4), (6.0, 5.4), (5.9, 8.8), (5.1, 12), (4.3, 14.6), (4.0, 16.4), (3.9, 17.8)]
    def petal(n, yaw, grow, col, top, lean):
        outer = lathe("o", [0, 8.2, 0], [[round(max(0, r+grow) if r else 0, 2), round(y-8.2, 2)] for r, y in prof], col)
        inner = lathe("i", [0, 8.8, 0], [[0, -7.4], [2.0, -6.8], [4.2, -5], [5.2, -2.6], [5.1, .2], [4.3, 3.4], [3.4, 6], [3.3, 12]], col, mode="sub")
        if grow: inner["profile"] = [[r+grow if r else 0, y] for r, y in inner["profile"]]
        a, b = 5.6, top/2
        r2 = (a*a+b*b)/(2*a)
        outline = grp("outline", [cyl("arc_a", [a-r2, b, 0], r2, 30, col, axis="z"), cyl("arc_b", [r2-a, b, 0], r2, 30, col, axis="z", mode="intersect"),
                                  box("front", [0, b, 10], [20, 30, 20], col, mode="intersect")], mode="intersect")
        kids = [outer, inner, outline]
        rib = tube("rib", [(0, y, r+grow-.22, t) for (r, y), t in zip(prof[2:7], (.3, .42, .42, .34, .22))], RED3, .5)
        return grp(n, [grp("shell", kids), rib], rotate=[0, yaw, 0])
    flower = [petal(f"inner{i}", 60+120*i, -.35, RED2, 18.2, 0) for i in range(3)] + [petal(f"outer{i}", 120*i, .42, RED, 17.4, 0) for i in range(3)]
    flower.append(el("heart", (0, 2.6, 0), (7.4, 5, 7.4), RED2))
    flower = [grp("head", flower, at=[0, Y0-.3, 0], size=1.3)]
    plant = [tube("stem", [(.3, 2, 0, 1.15), (0, 12, 0, 1.0), (-.15, 24, 0, .9), (0, Y0+.6, 0, .95)], STEM, 0),
             el("neck", (0, Y0+.4, 0), (3.2, 2.4, 3.2), STEM, blend=.5)]
    w = lambda wmax: (lambda t: max(.9, wmax*(math.sin(math.pi*min(1, .2+.8*t))**.75)*(1 if t > .12 else .55+3.5*t)))
    plant += ribbon("leafr", [(.3, 3, .5), (3.2, 9, .9), (6.0, 18, .6), (8.2, 27, .2), (12.6, 32.5, .4)], 24, w(7.4), .85, (-.9, .35, .35), LEAF, fold=24, blend=.35)
    plant += ribbon("leafl", [(-.2, 4, -.4), (-3.4, 9, -1.0), (-6.4, 16, -.6), (-8.0, 23, .4), (-11.4, 27, 1.6)], 22, w(6.8), .85, (.9, .35, .35), LEAF2, fold=24, blend=.35)
    plant += [tube("sheath_r", [(0, 2, .3, 1.5), (.8, 5, .6, 1.2), (3.0, 9, .8, .5)], LEAF, .5),
              tube("sheath_l", [(0, 2, -.3, 1.5), (-1.0, 6, -.7, 1.1), (-3.2, 9.5, -.9, .5)], LEAF2, .5)]
    r = random.Random(3)
    soil = [lathe("mound", [0, 2.1, 0], [[0, -2.1], [11.5, -2.0], [11, -1.2], [8.6, .2], [5.4, 1.3], [2.4, 2], [0, 2.1]], SOIL)]
    for i in range(22):
        a = i*2.4; q = 2.6+8*((i*.618) % 1); y = max(.5, 3.9-q*.32); d = r.uniform(1.3, 2.6)
        soil.append(box(f"crumb{i}", R((math.cos(a)*q, y, math.sin(a)*q)), R((d*1.2, d*.8, d)), SOIL2 if i % 2 else SOIL, round=.6, blend=.3, rotate=[r.randrange(-30, 30), r.randrange(180), r.randrange(-30, 30)]))
    about = "Tulip: a cup of six pointed, thick petals, three outer overlapping three inner, each with a soft mid rib; a straight stem with two long folded leaves that clasp it and curl outward; a crumbly soil mound."
    return about, tags("tulip"), [lay("Flower", flower, .5), lay("Plant", plant, .65), lay("Soil", soil, .95)]

# ================================================================ holly
@piece
def holly():
    GR, GR2, VEIN, RED, RED2, DOT, WOOD, WOOD2 = "#27763a", "#338744", "#9cc364", "#cf1420", "#e32a2c", "#35100c", "#6b4a2c", "#553a22"
    def leaf(n, yaw, ln, wd, col, lift, pitch):
        a, b = ln/2, wd/2; Rr = (a*a+b*b)/(2*b)          # pointed oval along x
        edge = lambda x, s: s*(math.sqrt(max(0, Rr*Rr-x*x))-(Rr-b))
        Rd = ln*1.55; t = .36
        shell = [ball("dish_o", [a, Rd+t/2, 0], 2*Rd+t, col), ball("dish_i", [a, Rd+t/2, 0], 2*Rd-t, col, mode="sub")]
        outline = [cyl("arc_a", [a, 0, -(Rr-b)], Rr, 9, col), cyl("arc_b", [a, 0, Rr-b], Rr, 9, col, mode="intersect")]
        for s in (-1, 1):
            xs = [-a*.98, -a*.62, -a*.18, a*.28, a*.66, a*.99]
            for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
                p0, p1 = np.array([x0, edge(x0, s)]), np.array([x1, edge(x1, s)])
                # spines: push the cusps a little out
                if i: p0 = p0+np.array([.12, s*.28])
                if i < 4: p1 = p1+np.array([.12, s*.28])
                d = p1-p0; l = float(np.linalg.norm(d)); nv = np.array([-d[1], d[0]])/l
                if nv[1]*s < 0: nv = -nv
                h = l*.42; c = (p0+p1)/2+nv*h; rr_ = math.hypot(l/2, h)
                outline.append(cyl(f"bite{i}{'r' if s > 0 else 'l'}", [round(a+float(c[0]), 3), 0, round(float(c[1]), 3)], rr_, 10, col, mode="sub"))
        # spine bases widen the oval so that the bites leave sharp points
        outline.insert(2, grp("spines", [box(f"sp{i}{j}", [round(a+x, 3), 0, round(s*(abs(edge(x, s))-.05), 3)], [.62, 9, .62], col, rotate=[0, 45, 0])
                                         for i, x in enumerate((-a*.62, -a*.18, a*.28, a*.66)) for j, s in enumerate((-1, 1))], mode="add"))
        blade = [grp("shape", [grp("outline", outline)] + [{**shell[0], "mode": "intersect"}, shell[1]])]
        yy = lambda x: Rd+t/2-math.sqrt((Rd)**2-(x-a)**2)
        veins = [tube("midrib", [(x, yy(x)+.14, 0, r) for x, r in ((-.3, .3), (ln*.25, .24), (ln*.5, .2), (ln*.75, .15), (ln*.95, .07))], VEIN, .1)]
        for i, x in enumerate((ln*.2, ln*.38, ln*.56, ln*.72)):
            for s in (-1, 1):
                x1 = x+ln*.11; z = s*wd*.3*(1 if i < 3 else .6)
                veins.append(tube(f"vein{i}{'r' if s > 0 else 'l'}", [(x, yy(x)+.14, 0, .12), ((x+x1)/2+.1, yy((x+x1)/2)+.12, z*.55, .1), (x1, yy(x1)+.1, z, .06)], VEIN, .08))
        stalk = tube("petiole", [(-.4, 1.1-lift, 0, .3), (1.3, yy(.1)+.1, 0, .28), (2.0, yy(.8)+.1, 0, .22)], VEIN)
        return grp(n, [grp("leaf", blade+veins, at=[1.2, 0, 0]), stalk], at=[0, lift, 0], rotate=[0, yaw, pitch])
    leaves = [leaf("leaf0", 38, 9.8, 6.8, GR, .5, 4), leaf("leaf1", 142, 9.2, 6.5, GR2, .7, 3),
              leaf("leaf2", 222, 9.6, 6.6, GR, .45, 4), leaf("leaf3", 318, 9.0, 6.3, GR2, .75, 3)]
    fruit = []
    for i, (p, d) in enumerate((((-.9, 2.35, -.75), 2.3), ((1.15, 2.3, -.5), 2.2), ((-.75, 2.25, 1.25), 2.2), ((1.0, 2.45, 1.1), 2.35), ((.15, 3.6, .2), 2.2))):
        p = V(*p); out = unit(p-V(0, 1.0, .1))
        fruit.append(ball(f"berry{i}", R(p), d, RED2 if i % 2 else RED))
        fruit.append(el(f"eye{i}", p+out*d*.475, (.55, .55, .55), DOT))
    wood = [tube("twig", [(-6.6, .45, 1.2, .45), (-3.6, .75, .5, .52), (0, 1.1, 0, .6), (.6, 2.0, .2, .4)], WOOD),
            tube("twig2", [(-4.2, .7, .65, .32), (-5.3, .5, -.6, .26)], WOOD2, .2),
            ball("cut_end", [-6.6, .45, 1.2], .95, WOOD2),
            tube("fork", [(0, 1.1, 0, .5), (.3, 1.5, 1.0, .25)], WOOD, .2)]
    for i, b in enumerate(((-.9, 2.35, -.75), (1.15, 2.3, -.5), (-.75, 2.25, 1.25), (1.0, 2.45, 1.1), (.15, 3.6, .2))):
        wood.append(tube(f"stalk{i}", [(0, 1.1, 0, .3), (b[0]*.6, b[1]*.62, b[2]*.6, .22), (b[0], b[1]-.4, b[2], .2)], WOOD))
    about = "Holly sprig: four dished leaves with scalloped edges and sharp curved spines, raised mid rib and side veins, a cluster of five berries with dark eyes on short stalks, and a woody forked twig."
    return about, tags("holly"), [lay("Leaf", leaves, .35), lay("Fruit", fruit, .3), lay("Wood", wood, .8)]

# ================================================================ seaweed
@piece
def seaweed():
    C = ["#7fa62c", "#97b236", "#668f28", "#a9bd3c"]
    RIB, ST, ST2 = "#c3d25a", "#6f7069", "#85857c"
    r = random.Random(9); weed = []
    fronds = [  # root x, z, height, lean x, lean z, sway, width
        (0, -2, 128, 4, -6, 9, 13), (-7, 1, 104, -26, -3, 7.5, 11.5), (8, 0, 112, 26, 0, 8, 11.5), (-3, 7, 70, -15, 17, 6, 10),
        (6, 7, 82, 14, 16, 6.5, 10), (-12, -3, 66, -42, -2, 5.5, 9), (12, -5, 54, 40, -10, 5, 8.5), (2, -9, 88, 8, -24, 6.5, 10)]
    for i, (x, z, h, lx, lz, sw, wd) in enumerate(fronds):
        ph = r.uniform(0, 6.3); ctrl = []
        for j in range(9):
            u = j/8; s = math.sin(u*math.pi*3.1+ph)*sw*min(1, u*2.2)
            ctrl.append((x+lx*u**1.5+s, 8+(h-8)*u, z+lz*u**1.4+math.cos(u*math.pi*2.3+ph)*sw*.35*u))
        width = lambda t, wd=wd: max(3.0, wd*1.18*min(1, .25+2.6*t)*(1-max(0, t-.55)/.45*.82))
        face = (math.sin(lx*.025+(i-3)*.12), 0, 1)
        n = max(20, int(h/3.7))
        weed += ribbon(f"frond{i}", ctrl, n, width, 1.9, face, C[i % 4], fold=10, ruffle=3.6, waves=h/21, blend=.8, phase=ph, over=2.8)
        pts, _ = samples(ctrl, 11)
        weed.append(tube(f"rib{i}", [(*p, 1.55*(1-k/14)) for k, p in enumerate(pts[:-1])], RIB if i % 3 else "#b4c64c", .4))
        weed.append(tube(f"root{i}", [(x*1.4, 6.5, z*1.4+2, 1.5), (x, 11, z, 1.7), (*pts[2], 1.3)], C[2], .8))
    for i in range(9):
        a = i*.7; weed.append(tube(f"hold{i}", [(0, 12, -1, 2.0), (math.cos(a)*9, 9.5, math.sin(a)*8, 1.5), (math.cos(a)*16, 7, math.sin(a)*13, 1.0)], C[2], .8))
    def rock(n, at, d, col, seed, faces=14):
        q = random.Random(seed); h = V(*d)/2
        kids = [el("lump", (0, 0, 0), h*2.15, col)]
        for i in range(faces):
            y = 1-2*(i+.5)/faces; a = 2.39996*i+q.uniform(-.3, .3); c = math.sqrt(1-y*y)
            nv = unit(V(c*math.cos(a), y, c*math.sin(a))); dist = float(np.linalg.norm(nv*h))*q.uniform(.86, 1.0)
            y_ = unit(np.cross(nv, V(0, 0, 1) if abs(nv[2]) < .9 else V(1, 0, 0))); M = np.column_stack([nv, y_, np.cross(nv, y_)])
            kids.append(box(f"f{i}", R(nv*dist-nv*80), [160, 160, 160], col, rotate=turn(M), mode="intersect"))
        return grp(n, kids, at=R(at))
    stone = [rock("slab", (0, 4.6, 0), (54, 12, 42), ST, 4, 18), rock("ledge", (17, 3, 11), (24, 8, 19), ST2, 11), rock("stone", (-22, 2.6, 8), (15, 7, 13), ST2, 21),
             rock("pebble", (12, 2.2, -20), (11, 6, 9), ST2, 31, 10)]
    stone.append(grp("flat", [box("under", [0, -30, 0], [200, 60, 200], ST2)], mode="sub"))
    about = "Seaweed: eight wavy fronds of different heights with ruffled edges, folded blades and a pale mid rib, gathered in a holdfast of roots on a flat faceted rock with smaller stones beside it."
    return about, tags("seaweed"), [lay("Seaweed", weed, .45), lay("Stone", stone, .9)]

# ================================================================
def write(n):
    about, t, layers = OUT[n]()
    d = ROOT/DIRS[n]/"candidates"
    c = CAND[n]
    (d/f"{c}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, default=float), encoding="utf-8")
    def count(x):
        if isinstance(x, list): return sum(count(q) for q in x)
        for k in ("shapes", "children"):
            if k in x: return count(x[k])
        return 1
    print(n, c, count(layers), "shapes")

if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: write(n)
