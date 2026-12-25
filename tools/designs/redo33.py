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

def ribbon(name, ctrl, n, width, thick, face, col, fold=0.0, ruffle=0.0, waves=5, blend=.25, phase=0.0, over=3.2, skip=0):
    """A leaf-like blade along a path: flattened ellipsoids, two halves folded at the middle.
    width(t), face = the side the blade looks to, fold in degrees, ruffle = edge wave height."""
    pts, ln = samples(ctrl, n); out = []; step = ln/(n-1)
    for i, p in enumerate(pts[:n-skip]):
        t = i/(n-1); T = unit(pts[min(i+1, n-1)]-pts[max(i-1, 0)])
        F = V(*face); N = unit(F-T*(F @ T)); A = unit(np.cross(T, N)); w = width(t)
        for s in (-1, 1):
            f = math.radians(fold)
            a = unit(A*s*math.cos(f)+N*math.sin(f)); m = unit(N*math.cos(f)-A*s*math.sin(f))
            wave = ruffle*math.sin(2*math.pi*waves*t+phase+(0 if s > 0 else 2.2))
            a2 = unit(a*(w/2)+m*wave*.45); m2 = unit(m-a2*(m @ a2))
            M = np.column_stack([a2, np.cross(m2, a2), m2])
            out.append(el(f"{name}_{i}_{'a' if s > 0 else 'b'}", p+a2*w*.22+m*wave*.55, (w*.6, step*over, thick), col, rotate=turn(M), blend=blend))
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
    core = [tube("core", [(*axis(t), rr(t)*.73) for t in (0, .09, .2, .32, .45, .58, .7, .8, .88)], G3)]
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
            th = max(2.6, min(7.5, rr(t)*.115))*(.45+.55*math.sin(math.pi*(.08+.84*u)))
            pts.append((*(axis(t)+V(math.cos(a)*R1, 0, -math.sin(a)*R1)), th))
        lips.append(tube(f"lip{i}", pts, (G2, G1, G3)[i % 3], 2.6))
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
        a = i*2.4; q = r.uniform(33, 38); d = r.uniform(4, 8)
        dust.append(el(f"grit{i}", (bx+math.cos(a)*q*.92, d*.2, bz-math.sin(a)*q*.92), (d*1.5, d*.8, d), SAND[i % 2], rotate=[0, r.randrange(180), r.randrange(-20, 20)]))
    dust.append(box("ground", [bx, 100, bz], [200, 200, 200], SAND[1], mode="intersect"))
    about = "Tornado: fourteen nearly level, uneven rounded bands stacked on a narrow bent foot and widening to a flat brim, a spiral lip winding from each into the next, a swirled eye on top, splintered boards set into the bands and a low irregular ring of dust."
    return about, tags("tornado"), [lay("Ceramic", [grp("funnel", core+bands+lips+eye)], .8), lay("Wood", wood, .8), lay("Sand", dust, .95)]

# ================================================================ snowflake
@piece
def snowflake():
    ICE, ICE2, ICE3, ST, ST2 = "#c6eaff", "#dcf4ff", "#7fc2ee", "#8d9197", "#70747b"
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
                out.append(bar(f"twig{i}{'r' if s > 0 else 'l'}", (0, y), end, w, 5.0, (ICE, ICE2, ICE)[i]))
                if i == 1:
                    mid = (s*ln*.866*.55, y+ln*.5*.55)
                    out.append(bar(f"twiglet{'r' if s > 0 else 'l'}", mid, (mid[0], mid[1]+7), 3.2, 4.0, ICE))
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
             lathe("collar", [0, 12.5, 0], [[0, -3], [7.5, -2.9], [7, -.5], [5.4, .4], [5.6, 2.2], [4.6, 3], [0, 3.1]], ST)]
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
           ]
    def plate(n, sx, sz, y, c):
        return grp(n, [box("a", [0, y, 0], [sx, .012, sz], c), box("corners", [0, y, 0], [(sx+sz)*.56, .05, (sx+sz)*.56], c, rotate=[0, 45, 0], mode="intersect")])
    # the table mirrors the steps below it: nested panes
    top_y = .76+.42
    cut += [plate("pane1", .78, .46, top_y+.000, "#26c77c"), plate("pane2", .60, .31, top_y+.005, "#0c8a4e"), plate("pane3", .40, .16, top_y+.010, "#4ee6a0")]
    about = "Step-cut emerald, 1.8 cm long with cut corners: a flat table with a bright inner step, three rows of crown facets, girdle and four rows of long pavilion facets down to a small flat culet, greens facet by facet."
    return about, tags("emerald"), [L("Emerald", [grp("gem", cut, size=.01)], .05, .2)]

# ================================================================ tulip
@piece
def tulip():
    RED, RED2, RED3, STEM, LEAF, LEAF2, SOIL, SOIL2 = "#fa4a42", "#ea2c33", "#ff7a68", "#77b23e", "#66a838", "#8cc254", "#5a3d28", "#47301f"
    Y0 = 34.0
    prof = [(0, 0), (2.6, .5), (4.9, 2.4), (6.0, 5.4), (5.9, 8.8), (5.1, 12), (4.3, 14.6), (4.2, 16.4), (4.5, 17.8)]
    def petal(n, yaw, grow, col, top, lean):
        outer = lathe("o", [0, 8.2, 0], [[round(max(0, r+grow) if r else 0, 2), round(y-8.2, 2)] for r, y in prof], col)
        inner = lathe("i", [0, 8.8, 0], [[0, -7.4], [2.0, -6.8], [4.2, -5], [5.2, -2.6], [5.1, .2], [4.3, 3.4], [3.4, 6], [3.3, 12]], col, mode="sub")
        if grow: inner["profile"] = [[r+grow if r else 0, y] for r, y in inner["profile"]]
        a, b = 4.95, top/2
        r2 = (a*a+b*b)/(2*a)
        outline = grp("outline", [cyl("arc_a", [a-r2, b, 0], r2, 30, col, axis="z"), cyl("arc_b", [r2-a, b, 0], r2, 30, col, axis="z", mode="intersect"),
                                  box("front", [0, b, 10], [20, 30, 20], col, mode="intersect"), box("tip", [0, (top-.45)/2-1, 0], [30, top-.45+2, 30], col, mode="intersect")], mode="intersect")
        kids = [outer, inner, outline]
        rib = tube("rib", [(0, y, r+grow-.22, t) for (r, y), t in zip(prof[2:7], (.3, .42, .42, .34, .22))], RED3, .5)
        return grp(n, [grp("shell", kids), rib], rotate=[0, yaw, 0])
    flower = [petal(f"inner{i}", 60+120*i, -.35, RED2, 18.2, 0) for i in range(3)] + [petal(f"outer{i}", 120*i, .42, RED, 17.4, 0) for i in range(3)]
    flower.append(el("heart", (0, 2.6, 0), (7.4, 5, 7.4), RED2))
    flower = [grp("head", flower, at=[0, Y0-.3, 0], size=1.3)]
    plant = [tube("stem", [(.3, 2, 0, 1.15), (0, 12, 0, 1.0), (-.15, 24, 0, .9), (0, Y0+.6, 0, .95)], STEM, 0),
             el("neck", (0, Y0+.4, 0), (3.2, 2.4, 3.2), STEM, blend=.5)]
    w = lambda wmax: (lambda t: max(1.7, wmax*(math.sin(math.pi*min(1, .2+.8*t))**.75)*(1 if t > .12 else .55+3.5*t)))
    plant += ribbon("leafr", [(.3, 3, .5), (3.2, 9, .9), (6.0, 18, .6), (8.2, 27, .2), (12.6, 32.5, .4)], 24, w(7.4), 1.0, (-.9, .35, .35), LEAF, fold=24, blend=.45)
    plant += ribbon("leafl", [(-.2, 4, -.4), (-3.4, 9, -1.0), (-6.4, 16, -.6), (-8.0, 23, .4), (-11.4, 27, 1.6)], 22, w(6.8), 1.0, (.9, .35, .35), LEAF2, fold=24, blend=.45)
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
        Rd = ln*1.55; t = .46
        shell = [ball("dish_o", [a, Rd+t/2, 0], 2*Rd+t, col), ball("dish_i", [a, Rd+t/2, 0], 2*Rd-t, col, mode="sub")]
        outline = [cyl("arc_a", [a, 0, -(Rr-b)], Rr-.08, 9, col), cyl("arc_b", [a, 0, Rr-b], Rr-.08, 9, col, mode="intersect")]
        for s in (-1, 1):
            xs = [-a*.98, -a*.62, -a*.18, a*.28, a*.66, a*.99]
            for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
                p0, p1 = np.array([x0, edge(x0, s)]), np.array([x1, edge(x1, s)])
                # spines: push the cusps a little out
                d = p1-p0; l = float(np.linalg.norm(d)); nv = np.array([-d[1], d[0]])/l
                if nv[1]*s < 0: nv = -nv
                h = l*.38; c = (p0+p1)/2+nv*h; rr_ = math.hypot(l/2, h)-.16
                outline.append(cyl(f"bite{i}{'r' if s > 0 else 'l'}", [round(a+float(c[0]), 3), 0, round(float(c[1]), 3)], rr_, 10, col, mode="sub"))
        spines = []
        for s in (-1, 1):
            for i, x in enumerate((-a*.62, -a*.18, a*.28, a*.66)):
                z = edge(x, s); gx = x/max(.1, math.sqrt(Rr*Rr-x*x))
                nx, nz = unit(V(gx, s, 0))[0], unit(V(gx, s, 0))[1]
                pt = lambda d, f: (a+x+nx*d+f, Rd+t/2-math.sqrt(Rd*Rd-(x+nx*d+f)**2)+(z+nz*d)**2/(2*Rd)+max(0, d)*.25, z+nz*d)
                spines.append(tube(f"spine{i}{'r' if s > 0 else 'l'}", [(*pt(-.7, -.15), .26), (*pt(-.05, .12), .2), (*pt(.55, .6), .075)], col, .12))
        spines.append(tube("tip", [(ln-1.2, Rd+t/2-math.sqrt(Rd*Rd-(a-1.2)**2), 0, .26), (ln-.1, Rd+t/2-math.sqrt(Rd*Rd-(a-.1)**2)+.1, 0, .075)], col, .12))
        outline.append(box("ends", [a, 0, 0], [ln-.9, 10, wd*3], col, mode="intersect"))
        blade = [grp("shape", [grp("outline", outline)] + [{**shell[0], "mode": "intersect"}, shell[1]])]
        yy = lambda x: Rd+t/2-math.sqrt((Rd)**2-(x-a)**2)
        veins = [tube("midrib", [(x, yy(x)+.14, 0, r) for x, r in ((-.3, .3), (ln*.25, .24), (ln*.5, .2), (ln*.72, .18), (ln*.88, .15))], VEIN, .1)]
        for i, x in enumerate((ln*.2, ln*.38, ln*.56, ln*.72)):
            for s in (-1, 1):
                x1 = x+ln*.11; z = s*wd*.3*(1 if i < 3 else .6)
                veins.append(tube(f"vein{i}{'r' if s > 0 else 'l'}", [(x, yy(x)+.14, 0, .12), ((x+x1)/2+.1, yy((x+x1)/2)+.12, z*.55, .1), (x1, yy(x1)+.08, z, .11)], VEIN, .08))
        stalk = tube("petiole", [(-.4, 1.1-lift, 0, .3), (1.3, yy(.1)+.1, 0, .28), (2.0, yy(.8)+.1, 0, .22)], VEIN)
        return grp(n, [grp("leaf", blade+spines+veins, at=[1.2, 0, 0]), stalk], at=[0, lift, 0], rotate=[0, yaw, pitch])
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
            ctrl.append((x+lx*u**1.5+s, 12+(h*.95-12)*u, z+lz*u**1.4+math.cos(u*math.pi*2.3+ph)*sw*.35*u))
        width = lambda t, wd=wd: max(3.0, wd*.95*min(1, .25+2.6*t)*(1-max(0, t-.55)/.45*.82))
        face = (math.sin(lx*.025+(i-3)*.12), 0, 1)
        n = max(18, int(h/4.5))
        blade = ribbon(f"frond{i}", ctrl, n, width, 2.0, face, C[i % 4], fold=6, blend=1.3, over=3.0, skip=2)
        m = max(14, int(h/3.6)); mid, ln_ = samples(ctrl, m)
        for s_ in (-1, 1):
            edge = []
            for k, p in enumerate(mid[:-1]):
                t = k/(m-1); T = unit(mid[min(k+1, m-1)]-mid[max(k-1, 0)]); F = V(*face); N = unit(F-T*(F @ T)); A = unit(np.cross(T, N))
                wv = math.sin(2*math.pi*t*h/27+ph+(0 if s_ > 0 else 2.0)); e = min(1, 3*t, 2.6*(1-t))
                edge.append((*(p+A*s_*(width(t)*.44+1.1*wv*e)+N*(2.1*wv*e+width(t)*.05)), max(.95, 1.1*(1-.3*t))))
            blade.append(tube(f"edge{i}_{'a' if s_ > 0 else 'b'}", edge+[(*mid[-1], 1.05)], C[i % 4], 1.6))
        weed.append(grp(f"blade{i}", blade))
        pts, _ = samples(ctrl, 11)
        weed.append(tube(f"rib{i}", [(*(p+V(0, 0, 1.25)*(1-k/12)), max(.95, 1.4*(1-k/14))) for k, p in enumerate(pts[:-2])], RIB if i % 3 else "#b4c64c", .4))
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

# ================================================================ part 2
def beam(n, a, b, w, d, c, face=(0, 0, 1), **k):
    """A squared stick from a to b, w wide and d deep."""
    a, b = V(*a), V(*b); v = b-a
    return box(n, R((a+b)/2), [round(w, 3), round(float(np.linalg.norm(v)), 3), round(d, 3)], c, rotate=turn(basis(v, face)), round=k.pop("round", .2), **k)
def rrect(n, w, d, r, y0, y1, c, **k):
    """A slab with rounded plan corners."""
    h = y1-y0; y = (y0+y1)/2
    return grp(n, [box("a", [0, y, 0], [w-2*r, h, d], c), box("b", [0, y, 0], [w, h, d-2*r], c),
                   grp("corner", [cyl("c", [w/2-r, y, d/2-r], r, h, c, mirror="xz")])], **k)

@piece
def easel():
    W, W2, W3 = "#c68a48", "#b4783a", "#98602c"
    CV, SKY, GRASS, RED, RED2, YEL, GRN, GRN2 = "#f4f1e8", "#a9d3ea", "#86b657", "#e0454a", "#c22c3c", "#f5bf2c", "#3f8a3a", "#5aa646"
    ST = "#8d949c"
    lean = math.radians(7)
    def front(x, y, z=0.0): return R((x, y*math.cos(lean)+z*math.sin(lean), 17-y*math.sin(lean)+z*math.cos(lean)))
    wood, steel = [], []
    for s in (-1, 1):
        n = "r" if s > 0 else "l"
        wood.append(beam(f"leg{n}", front(s*42, 0), front(s*7, 163), 4.6, 3.2, W))
        wood.append(box(f"shoe{n}", front(s*41.6, 2), [5.4, 4, 3.9], W3, rotate=[-7, 0, s*12.1], round=.2))
    wood.append(box("cross", front(0, 40, 2), [72, 5, 2.4], W2, rotate=[-7, 0, 0], round=.15))
    wood.append(box("top_bar", front(0, 162), [22, 8, 4.6], W2, rotate=[-7, 0, 0], round=.25))
    wood.append(beam("mast", front(0, 36, 3.2), front(0, 172, 3.2), 4.4, 2.2, W))
    # ledge
    wood += [box("ledge", front(0, 72.5, 6.6), [78, 3.6, 9.4], W, rotate=[-7, 0, 0], round=.15),
             box("lip", front(0, 75.2, 10.4), [78, 3, 1.8], W2, rotate=[-7, 0, 0], round=.3),
             box("apron", front(0, 68.5, 3.6), [64, 5, 2.4], W3, rotate=[-7, 0, 0], round=.15)]
    # canvas on its stretcher, and the clamp on the mast
    CW, CH, Y0, ZC = 56.0, 70.0, 74.3, 7.2
    yc = Y0+CH/2
    wood += [box(f"str_side{i}", front(s*(CW/2-3), yc, ZC-1.2), [4, CH-1.4, 2], W2, rotate=[-7, 0, 0]) for i, s in enumerate((-1, 1))]
    wood += [box(f"str_end{i}", front(0, y, ZC-1.2), [CW-1.4, 4, 2], W3, rotate=[-7, 0, 0]) for i, y in enumerate((Y0+2.7, yc, Y0+CH-2.7))]
    wood += [beam(f"wedge{i}", front(sx*(CW/2-9), yc+sy*(CH/2-4.6), ZC-1.4), front(sx*(CW/2-4.6), yc+sy*(CH/2-10), ZC-1.4), 2.2, 1.8, W) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    wood += [box("clamp", front(0, Y0+CH+2.6, 6.2), [13, 5.2, 7.4], W2, rotate=[-7, 0, 0], round=.3),
             box("clamp_jaw", front(0, Y0+CH-.6, ZC+2.2), [13, 3.4, 2], W3, rotate=[-7, 0, 0], round=.3)]
    canvas = [box("face", front(0, yc, ZC+.7), [CW, CH, 1.8], CV, rotate=[-7, 0, 0], round=.06),
              box("edge_l", front(-CW/2+.6, yc, ZC-.9), [1.2, CH, 2.6], "#e6e1d3", rotate=[-7, 0, 0]),
              box("edge_r", front(CW/2-.6, yc, ZC-.9), [1.2, CH, 2.6], "#e6e1d3", rotate=[-7, 0, 0]),
              box("edge_t", front(0, Y0+CH-.6, ZC-.9), [CW, 1.2, 2.6], "#e6e1d3", rotate=[-7, 0, 0]),
              box("edge_b", front(0, Y0+.6, ZC-.9), [CW, 1.2, 2.6], "#e6e1d3", rotate=[-7, 0, 0])]
    # the painting, a little proud: drawn flat in the canvas plane (x, y from the canvas middle)
    def dab(n, x, y, w, h, c, lift, ang=0):
        return cyl(n, [0, 0, 0], .5, 1, c) if False else grp(n, [ball("d", [0, 0, 0], [w, h, 1.0], c)], at=[x, y, lift], rotate=[0, 0, ang])
    paint = [box("sky", [0, 6, 0], [CW-7, CH-19, .5], SKY, round=.1), box("ground", [0, -26, .05], [CW-7, 11, .7], GRASS, round=.3),
             dab("hill", -9, -22, 28, 9, GRASS, .0), dab("hill2", 11.5, -23, 23, 7, "#74a84a", .1),
             dab("cloud1", -14, 23, 13, 5, "#ffffff", .2), dab("cloud2", -9, 25, 9, 6, "#ffffff", .25),
             rod("stem", (1, -27, .5), (0, -2, .5), .9, GRN, round=.5),
             dab("leafl", -5, -15, 11, 4.4, GRN2, .5, -28), dab("leafr", 6.4, -11, 11, 4.4, GRN, .5, 30)]
    for i in range(7):
        a = math.radians(90+i*360/7)
        paint.append(dab(f"petal{i}", round(9*math.cos(a), 2), round(6+9*math.sin(a), 2), 12.6, 8.4, RED if i % 2 else RED2, .45+i*.02, round(math.degrees(a), 1)))
    paint += [dab("heart", 0, 6, 9.6, 9.6, YEL, .9)]+[dab(f"seed{i}", round(2.4*math.cos(i*1.26), 2), round(6+2.4*math.sin(i*1.26), 2), 1.6, 1.6, "#c77d12", 1.3) for i in range(5)]
    canvas.append(grp("painting", paint, at=front(0, yc, ZC+1.65), rotate=[-7, 0, 0]))
    canvas.append(grp("tacks", [cyl("tack", [CW/2+.05, 0, 0], .7, .5, "#9aa0a6", axis="x")], at=front(0, yc, ZC-.9), rotate=[-7, 0, 0], mirror="x") if False else
                  grp("tacks", [ball("tack", [s*CW/2, y, 0], [.9, 1.2, 1.2], "#9aa0a6") for s in (-1, 1) for y in (-28, -14, 0, 14, 28)], at=front(0, yc, ZC-.9), rotate=[-7, 0, 0]))
    # back leg, hinge and stay
    top = V(*front(0, 160, -3.6))
    wood.append(beam("back_leg", (0, 0, -58), R(top), 4.4, 3, W2))
    wood.append(box("hinge_block", front(0, 158, -3.0), [11, 8, 3], W3, rotate=[-7, 0, 0], round=.25))
    steel += [cyl("barrel", R(top+V(0, .5, -.6)), 1.25, 10, ST, axis="x", round=.2), cyl("pin", R(top+V(0, .5, -.6)), .6, 12, "#6c737b", axis="x", round=.3),
              box("leaf_a", front(0, 154, -2.0), [6, 7, .7], ST, rotate=[-7, 0, 0])]
    steel += [ball(f"screw{i}", front(s*(42-35*y/163), y, 1.6+.2), 1.7, ST) for i, (s, y) in enumerate(((-1, 40), (1, 40), (-1, 72), (1, 72), (-1, 160), (1, 160)))]
    bz = -58+(float(top[2])+58)*55/float(top[1])
    steel.append(rod("stay", (0, 55, bz), front(0, 40, -.5), .8, ST))
    about = "Easel: two splayed front legs with a mast, cross bar and top block, a lipped ledge, a sliding top clamp, a hinged back leg with a stay; on it a canvas wrapped over a braced wooden stretcher, tacked at the sides, with a flower in proud paint."
    t = tags("easel"); t["layers"]["Steel"] = {"material": "steel"}
    return about, t, [lay("Lumber", wood, .65), lay("Canvas", canvas, .8), lay("Steel", steel, .35, .6)]

@piece
def clipboard():
    BR, BR2 = "#b07a46", "#96643a"
    PAP, INK, INK2, TICK = "#f7f5ee", "#8b9097", "#555b64", "#2f9a52"
    ST, ST2, ST3 = "#c3c9d0", "#9ba3ac", "#6f7780"
    board = [rrect("plate", 23, 33, 1.6, 0, .6, BR), rrect("bevel", 22.5, 32.5, 1.4, .55, .85, BR2),
             rrect("face", 22.1, 32.1, 1.3, .8, .95, BR)]
    PW, PD, PZ, top = 19.6, 27.6, 1.4, 1.2
    fold = 4.2
    cx, cz = PW/2, PZ+PD/2
    mid = (cx-fold/2, cz-fold/2)
    sheet = [grp("sheet", [box("page", [0, 1.04, PZ], [PW, .24, PD], PAP),
                           box("corner_off", [cx, 1.04, cz], [fold*1.414, 1, fold*1.414], PAP, rotate=[0, 45, 0], mode="sub")])]
    h = fold/1.414
    def tri(n, c, half, apex, y, z0, rot, col):
        return grp(n, [grp("tri", [box("sq", [0, 0, 0], [half*1.414, .24, half*1.414], col, rotate=[0, 45, 0]),
                                  box("keep", [0, 0, half], [half*3, 1, half*2], col, mode="intersect")])], at=c, rotate=[0, 45, 0])
    flap = [box("root", [0, 0, .4], [h*2-1.5, .24, 1.1], PAP),
            grp("tip", [grp("tri", [box("sq", [0, 0, 0], [(h-.7)*1.414*1.0+.0, .24, (h-.7)*1.414], "#e9e6dc", rotate=[0, 45, 0]),
                                    box("keep", [0, 0, 5], [20, 2, 10], "#e9e6dc", mode="intersect")])], at=[0, 0, .9], rotate=[-24, 0, 0])]
    sheet.append(grp("lift", [grp("flap", flap, rotate=[-10, 0, 0])], at=[round(mid[0], 3), 1.06, round(mid[1], 3)], rotate=[0, 45, 0]))
    ink = [box("title", [-2.6, top, -8.2], [10, .16, 1.0], INK2, round=.3)]
    for i, (w, done) in enumerate(((11.5, 1), (9.4, 1), (12, 1), (8, 0), (10.6, 0), (9, 0), (7, 0))):
        z = -5 + i*2.55
        ink.append(grp(f"box{i}", [box("o", [-7, top, z], [1.4, .16, 1.4], INK2, round=.2), box("i", [-7, top, z], [.9, 1, .9], PAP, mode="sub")]))
        ink.append(box(f"line{i}", [-5.2+w/2, top, z+.1], [w, .15, .55], INK, round=.4))
        if done:
            ink += [rod(f"tick_a{i}", (-7.55, 1.34, z-.05), (-7.05, 1.34, z+.45), .2, TICK, round=.6), rod(f"tick_b{i}", (-7.05, 1.34, z+.45), (-5.95, 1.34, z-.85), .2, TICK, round=.6)]
    Z = -13.2
    steel = [rrect("base", 11, 3.4, .9, .9, 1.55, ST2, at=[0, 0, Z-1.0]),
             grp("rivet", [cyl("head", [4.2, 1.6, Z-1.4], .6, .5, ST, round=.5), cyl("dent", [4.2, 1.95, Z-1.4], .25, .3, ST3, mode="sub")], mirror="x"),
             cyl("barrel", [0, 2.1, Z-.2], .72, 10.4, ST, axis="x", round=.2),
             grp("cheek", [box("c", [5.1, 1.75, Z-.2], [.6, 1.6, 1.9], ST2, round=.3), cyl("pin", [5.5, 2.1, Z-.2], .42, .4, ST3, axis="x", round=.4)], mirror="x"),
             box("jaw_top", [0, 2.15, Z+1.1], [9.6, .5, 2.8], ST, rotate=[20, 0, 0], round=.2),
             cyl("jaw_lip", [0, 1.55, Z+2.55], .38, 10, ST, axis="x", round=.4),
             box("jaw_slot", [0, 2.2, Z+1.1], [6, 1.2, .35], ST3, rotate=[20, 0, 0], mode="seam", blend=.14),
             box("lever", [0, 2.75, Z-1.35], [5.4, .5, 2.6], ST, rotate=[20, 0, 0], round=.25),
             cyl("grip", [0, 3.2, Z-2.55], .55, 6.2, ST, axis="x", round=.5),
             grp("eye", [cyl("o", [0, 1.85, Z-3.1], 1.3, .6, ST2, round=.3), box("stem", [0, 1.85, Z-2.3], [2.6, .6, 1.6], ST2, round=.2), cyl("i", [0, 1.85, Z-3.2], .6, 2, ST2, mode="sub")])]
    steel.append(box("web", [0, 1.55, Z-.6], [4, .9, 2.4], ST2, round=.2))
    about = "Clipboard: bevelled wooden board with rounded corners, a sheet with a title bar, check boxes, ticks and lines and one corner curled up, held by a sprung steel clip with barrel, cheeks and pins, rolled grip, hanging eye and two rivets."
    return about, tags("clipboard"), [lay("Wood", board, .55), lay("Paper", sheet+ink, .85), lay("Steel", steel, .3, .7)]

@piece
def paperclip():
    ST = "#c9ced4"
    def arc(cx, cz, r, a0, a1, n=13): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/(n-1))), cz+r*math.sin(math.radians(a0+(a1-a0)*i/(n-1)))) for i in range(n)]
    def line(p, q, step=2.2):
        n = max(2, int(math.dist(p, q)/step)+1)
        return [(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n) for i in range(1, n)]
    path = [(7.5, 1.9)]
    path += line((7.5, 1.9), (-10, 1.9)) + arc(-10, -.45, 2.35, 90, 270)
    path += line((-10, -2.8), (12.2, -2.8)) + arc(12.2, .7, 3.5, -90, 90)
    path += line((12.2, 4.2), (-11.7, 4.2)) + arc(-11.7, -.1, 4.3, 90, 270)
    path += line((-11.7, -4.4), (6.5, -4.4)) + [(6.5, -4.4)]
    def lift(x, z):
        u = min(1, max(0, (-x-3)/13))
        return 1.9*u*u*(3-2*u) if z < -.9 or x < -12.6 else 0
    # the big left loop and the last leg rise a little off the desk
    start = next(i for i, p in enumerate(path) if p == (12.2, 4.2)) if (12.2, 4.2) in path else None
    k0 = max(i for i, p in enumerate(path) if abs(p[0]-12.2) < .01 and abs(p[1]-4.2) < .01)
    pts = []
    for i, (x, z) in enumerate(path):
        u = min(1, max(0, (2-x)/18)) if i > k0 else 0
        pts.append((x, .62+2.0*u*u*(3-2*u), z, .6))
    steel = [tube("wire", pts, ST, 0, curv=1)]
    about = "Paper clip at true size, 3.3 cm: one 1.2 mm wire in three nested loops with round bends, the outer loop lifting a little off the desk."
    return about, tags("paperclip"), [L("Steel", [grp("clip", steel, size=.001)], .25, .85)]

@piece
def corkscrew():
    W, W2, ST, ST2, BR = "#a9672f", "#85491f", "#c8ced4", "#8f969e", "#caa24a"
    # turned crossbar along x, drawn upright and laid over
    prof = [(0, -5), (.75, -4.95), (1.25, -4.55), (1.3, -4.2), (.95, -3.75), (.82, -3.35), (1.05, -2.6), (1.3, -1.6), (1.45, 0), (1.3, 1.6), (1.05, 2.6), (.82, 3.35), (.95, 3.75), (1.3, 4.2), (1.25, 4.55), (.75, 4.95), (0, 5)]
    HY = 12.6
    wood = [grp("bar", [lathe("turned", [0, 0, 0], prof, W),
                       grp("groove", [cyl("o", [0, 3.55, 0], 2, .16, W2), cyl("i", [0, 3.55, 0], .72, .5, W2, mode="sub")], mode="sub"),
                       grp("groove2", [cyl("o", [0, -3.55, 0], 2, .16, W2), cyl("i", [0, -3.55, 0], .72, .5, W2, mode="sub")], mode="sub"),
                       grp("band", [cyl("o", [0, 1.75, 0], 2, .12, W2), cyl("i", [0, 1.75, 0], 1.2, .4, W2, mode="sub")], mode="sub"),
                       grp("band2", [cyl("o", [0, -1.75, 0], 2, .12, W2), cyl("i", [0, -1.75, 0], 1.2, .4, W2, mode="sub")], mode="sub")], at=[0, HY, 0], rotate=[0, 0, 90])]
    steel = [cyl("shank", [0, 9.4, 0], .42, 4.4, ST, round=.1),
             lathe("collar", [0, 10.95, 0], [[0, -.75], [.55, -.74], [.6, -.35], [1.0, -.2], [1.0, .15], [.72, .35], [.7, .75], [0, .76]], ST),
             cyl("bead", [0, 7.7, 0], .68, .55, ST2, round=.4),
             cyl("cap_l", [-5.05, HY, 0], .5, .3, ST, axis="x", round=.4), cyl("cap_r", [5.05, HY, 0], .5, .3, ST, axis="x", round=.4)]
    turns, pitch, rh, y_top = 5.0, 1.32, .82, 6.9
    pts = [(0, 7.8, 0, .34), (0, 7.35, 0, .34), (rh*.6, y_top+.12, 0, .33)]
    n = int(turns*14)
    for i in range(1, n+1):
        u = i/n; a = 2*math.pi*turns*u; y = y_top-pitch*turns*u
        taper = max(0, (u-.82)/.18)
        pts.append((rh*(1-.15*taper)*math.cos(a), y, -rh*(1-.15*taper)*math.sin(a), .32*(1-.82*taper)))
    low = min(p[1]-p[3] for p in pts)
    steel.append(tube("worm", pts, ST, 0, curv=1))
    lift = -low
    about = "Corkscrew: a turned wooden crossbar with grooves and steel end caps, a moulded collar and shank, and an open even spiral of five turns ending in a sharp point."
    return about, tags("corkscrew"), [lay("Wood", wood, .5, y=lift), lay("Steel", steel, .25, .8, y=lift)]

@piece
def spatula():
    ST, ST2, ST3 = "#c6ccd2", "#a7aeb6", "#7d858e"
    RED, RED2 = "#cf2f2a", "#a8201e"
    def plan(n, w0, w1, z0, z1, r, col):
        """Blade outline: width w0 at z0 (front), w1 at z1, rounded corners, 8 cm tall prism."""
        pts = [(-w0/2+r, z0), (w0/2-r, z0), (w0/2, z0+r), (w1/2, z1-r*1.6), (w1/2-r*2, z1), (-w1/2+r*2, z1), (-w1/2, z1-r*1.6), (-w0/2, z0+r)]
        return pts
    pts = plan("o", 10.6, 8.4, -16.5, -5.6, .9, ST)
    blade_pts = [(x, y, z) for x, z in pts for y in (0, .62)]
    blade_pts = [(x, (.2 if z < -15.9 else y) if y else 0, z) for x, y, z in blade_pts]+[(x, .62, -14.3) for x in (-5.15, 5.15)]
    blade = hull("blade", blade_pts, ST, lambda m, i: ST2 if m[1] < .9 else ST)
    slots = [grp(f"slot{i}", [box("s", [x, .4, -10.9], [.95, 3, 6], ST3), grp("ends", [cyl("e", [x, .4, -10.9+3], .475, 3, ST3), cyl("f", [x, .4, -10.9-3], .475, 3, ST3)])], mode="sub")
             for i, x in enumerate((-2.85, -.95, .95, 2.85))]
    steel = [grp("head", blade["children"]+slots) if False else blade]+slots
    # bent neck: a flat strap rising to the handle
    path = [(.31, -6.4), (.32, -4.8), (.9, -3.5), (2.3, -1.8), (3.15, -.3), (3.3, 1.2), (3.15, 3.0)]
    strap = [beam(f"neck{i}", (0, y0, z0), (0, y1, z1), 7, .65, ST, face=(0, 1, 0), round=.15, blend=.2) for i, ((y0, z0), (y1, z1)) in enumerate(zip(path, path[1:]))]
    taper = hull("flare", [(x, y, z) for x, z in ((-3.1, -6.6), (3.1, -6.6), (.85, -3.8), (-.85, -3.8)) for y in (-1, 5)], ST)
    steel.append(grp("neck", [grp("strap", strap), grp("plan", [taper, box("bar", [0, 2, -.3], [1.7, 7, 7.6], ST)], mode="intersect")]))
    # handle from z 3 to 16.5, sloping down to rest its end on the table
    a, b = V(0, 3.15, 2.6), V(0, 1.15, 16.4)
    T = unit(b-a); U = unit(V(0, 1, 0)-T*T[1]); ln = float(np.linalg.norm(b-a))
    M = basis(T, U)    # local y along the handle, z up
    def along(s, up=0.0): return R(a+T*s+U*up)
    prof = [(0, 0), (1.0, .05), (1.12, .6), (1.05, 2.2), (.98, 3.6), (1.12, 6), (1.35, 9), (1.45, 11.4), (1.35, 12.8), (.95, 13.6), (0, 13.95)]
    half = lathe("g", [0, 0, 0], [[r, y] for r, y in prof], RED)
    handle = [grp("grip", [grp("round", [dict(half, mirror="x", at=[.35, 0, 0])]), box("flat", [0, 7, 0], [4, 15, 1.9], RED, mode="intersect", round=.45)], at=R(a), rotate=turn(M)),
              cyl("hole", along(11.9), .55, 5, RED2, rotate=turn(basis(U, T)), mode="sub")]
    handle.append(box("inlay", along(6.6), [.25, 9, 3], RED2, rotate=turn(M), mode="seam", blend=.001) if False else
                  box("part_line", along(6.8), [6, 15, .12], RED2, rotate=turn(M), mode="seam", blend=.18))
    for i, s in enumerate((2.0, 6.0)):
        steel.append(cyl(f"rivet{i}", along(s, .9), .52, .42, ST, rotate=turn(basis(U, T)), round=.45))
    steel.append(cyl("ferrule", along(.35), 1.22, 1.0, ST2, rotate=turn(M), round=.2))
    steel.append(grp("eyelet", [cyl("o", along(11.9, .02), .8, 1.95, ST2, rotate=turn(basis(U, T)), round=.15), cyl("i", along(11.9), .55, 5, ST3, rotate=turn(basis(U, T)), mode="sub")]))
    about = "Turner: a thin steel blade with a bevelled front edge and four long slots, a flat bent neck, a ferrule, and a shaped red handle with two rivets and a lined hanging hole, resting on blade and handle end."
    return about, tags("spatula"), [lay("Steel", steel, .28, .8), lay("Plastic", handle, .35)]

@piece
def pitchfork():
    W, W2, W3 = "#c99656", "#b07e42", "#8e5f2e"
    IR, IR2, IR3 = "#848d97", "#a3abb4", "#545b63"
    def sx(y): return .9*math.sin(y/34+.4)
    def sz(y): return .6*math.sin(y/26)
    wood = [tube("shaft", [(sx(y), y, sz(y), r) for y, r in ((2.6, 2.4), (6, 2.55), (20, 2.2), (38, 2.35), (56, 2.1), (74, 2.28), (90, 2.08), (104, 2.2), (116, 2.0))], W, 0),
            ball("butt", [sx(2.6), 2.6, sz(2.6)], 5.2, W),
            grp("grain", [rod("g1", (sx(20)+1.9, 22, sz(20)+.4), (sx(46)+1.85, 47, sz(46)+.5), .16, W3, round=.5), rod("g2", (sx(60)-.4, 62, sz(60)+1.85), (sx(80)-.3, 80, sz(80)+1.85), .15, W3, round=.5)], mode="sub")]
    wood.append(el("knot", (sx(70)+1.45, 70, sz(70)+.9), (.9, 1.8, 1.2), W3))
    cx, cz = sx(116), sz(116)
    iron = [lathe("socket", [cx, 118, cz], [[0, -9], [2.6, -8.9], [2.85, -8], [2.65, -6], [2.8, 2], [2.2, 7], [1.75, 10.5], [1.55, 14], [0, 14.1]], IR),
            grp("band", [cyl("b", [cx, 110.6, cz], 3.1, 1.6, IR2, round=.25), cyl("c", [cx, 118.5, cz], 3.05, 1.4, IR2, round=.25)]),
            box("split", [cx, 113, cz+2.8], [.4, 9, .9], IR3, mode="sub")]
    iron += [ball(f"rivet{i}", [cx+s*2.75, y, cz], 1.8, IR2) for i, (s, y) in enumerate(((1, 114), (-1, 114), (1, 121), (-1, 121)))]
    # the head: a forged bow carrying curved tapering tines
    iron.append(tube("bow", [(cx+x, y, cz+z, r) for x, y, z, r in ((-13, 139, .8, 1.5), (-10.6, 133.5, .2, 1.7), (-5.3, 130.6, 0, 1.85), (0, 130, 0, 2.1), (5.3, 130.6, 0, 1.85), (10.6, 133.5, .2, 1.7), (13, 139, .8, 1.5))], IR, .6))
    for s, n in ((-1, "l"), (1, "r")):
        iron.append(tube(f"tine_{n}", [(cx+s*x, y, cz+z, r) for x, y, z, r in ((12.6, 137, .6, 1.55), (13.4, 143, 1.3, 1.5), (13.5, 150, 2.6, 1.35), (13.1, 156, 4.8, 1.15), (12.4, 161, 8, .85), (12.0, 164, 10.8, .55))], IR, .5))
    iron.append(tube("tine_m", [(cx, y, cz+z, r) for y, z, r in ((129, 0, 1.8), (137, .4, 1.6), (144, 1.3, 1.5), (151, 2.8, 1.35), (157, 5.1, 1.15), (162, 8.3, .85), (165, 11, .55))], IR, .5))
    about = "Pitchfork: a long, slightly uneven ash shaft with a rounded butt and a knot, a split iron socket with collars and rivets, and a forged bow carrying three curved tines that taper to points."
    return about, tags("pitchfork"), [lay("Wood", wood, .65), lay("Iron", iron, .45, .7)]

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
