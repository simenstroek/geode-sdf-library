"""REDO 42: oak tree, popcorn, cloud, cookie; cow, goat, duck, snake.
Usage: python tools/designs/redo42.py [name ...]   (writes the candidate; no name: all)
Small things are drawn larger (cm) inside one group with `size` per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, T, bigger
from he01 import rot, euler, R, curve
from redo15 import el, sub, tube, lathe_y, pinterp
from redo24 import put, turn, count
from redo31 import facing
DIRS = dict(oak_tree="everyday/props/nature/oak_tree", cloud="everyday/props/nature/cloud", popcorn="food/props/food/popcorn", cookie="food/props/food/cookie")
def tags(n):
    t = json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
def plain(n, about, layers):
    (ROOT/DIRS[n]/"candidates/c03.json").write_text(json.dumps({"about": about, "tags": tags(n), "layers": layers}, default=float), encoding="utf-8"); print(n, count(layers), "shapes")
def cm(n, shapes, rough, y=0.): return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough)


# ================================================================ oak
def smaller(x, f=.97):
    """The same shape at f times its size about the origin."""
    if "points" in x: return {**x, "points": [R(V(p)*f) for p in x["points"]]}
    if "children" in x: return {**x, "at": R(V(x["at"])*f), "size": f}
    return {**x, "at": R(V(x["at"])*f), "size": R(V(x["size"])*f)}
def oak_tree():
    BK, BK2, BD, G1, G2 = "#6b5039", "#7a5d44", "#4d3a2a", "#38692b", "#528a38"
    rng = random.Random(11)
    # ---- wood: flared trunk, roots, five limbs that fork
    wood = [spl("trunk", [(0, -.05, 0, .47), (0, .25, 0, .385), (.02, .75, .01, .325), (.0, 1.25, 0, .325), (-.02, 1.62, 0, .36)], BK)]
    for i, (a, l, r) in enumerate(((8, 1.0, .17), (66, .80, .15), (118, 1.02, .18), (176, .82, .15), (232, 1.05, .175), (298, .88, .16))):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); s2, c2 = math.sin(math.radians(a+14)), math.cos(math.radians(a+14))
        wood.append(spl(f"root{i}", [(.20*s, .62, .20*c, r*.75), (.36*s, .24, .36*c, r), (.62*s2, .06, .62*c2, r*.72), (l*s2, -.03, l*c2, r*.36)], BK2 if i % 2 else BK, .10))
    limbs = [("l0", [(.05, 1.35, .05, .26), (.62, 1.95, .30, .205), (1.20, 2.55, .52, .155), (1.55, 3.15, .62, .10)]), ("l1", [(-.05, 1.30, .05, .26), (-.70, 1.85, .38, .20), (-1.32, 2.30, .62, .15), (-1.75, 2.85, .70, .095)]),
             ("l2", [(.03, 1.40, -.08, .25), (.40, 2.00, -.62, .195), (.72, 2.55, -1.12, .145), (.85, 3.20, -1.45, .09)]), ("l3", [(-.06, 1.42, -.06, .24), (-.55, 2.10, -.52, .18), (-1.02, 2.75, -.92, .13), (-1.22, 3.40, -1.10, .085)]),
             ("l4", [(0, 1.45, .0, .30), (.05, 2.25, .06, .225), (-.08, 3.10, .10, .165), (.05, 4.10, .05, .09)])]
    wood += [spl(n, p, BK if i % 2 else BK2, .10) for i, (n, p) in enumerate(limbs)]
    # ---- crown: (centre, radius of the leaf mass); each hangs on a branch from the nearest limb
    cl = [((0.10, 5.05, .05), 1.02), ((1.22, 4.66, .36), .90), ((-1.16, 4.74, .26), .92), ((.32, 4.70, -1.16), .90), ((.10, 4.62, 1.26), .88), ((-.95, 4.50, -1.05), .78),
          ((1.90, 3.72, .72), .88), ((1.70, 3.98, -.62), .82), ((-1.95, 3.78, .45), .86), ((-1.72, 3.75, -.92), .80), ((1.05, 3.62, 1.62), .80), ((-.82, 3.55, 1.72), .86), ((.72, 3.80, -1.92), .82), ((-.62, 3.60, -1.92), .74),
          ((2.38, 2.88, .20), .70), ((-2.42, 2.82, .92), .72), ((1.62, 2.72, 1.42), .66), ((-1.42, 2.66, 1.62), .60), ((1.62, 2.78, -1.62), .72), ((-1.86, 2.78, -1.45), .66), ((-.30, 3.00, 2.05), .58), ((-2.35, 2.98, -.38), .58)]
    lc = [curve(p, 8) for _, p in limbs]
    for i, (c, r) in enumerate(cl):
        c = V(*c); e = c-V(0, .10*r, 0); best = min((np.linalg.norm(q[:3]-(e-V(0, .55, 0))), k, j) for k, l in enumerate(lc) for j, q in enumerate(l) if j > len(l)//3 and (i != 20 or k == 4)); l = lc[best[1]]; q = l[max(5, best[2]-4)]; f = l[min(len(l)-1, best[2]+1)]
        a_ = unit(f[:3]-q[:3]); m = q[:3]+a_*.22+(e-q[:3])*.30; m2 = (m+e)/2+V(rng.uniform(-.05, .05), -.05, rng.uniform(-.05, .05)); wood.append(spl(f"branch{i}", [(*q[:3], q[3]*.60), (*m, q[3]*.56), (*m2, q[3]*.42), (*e, .035)], BK2 if i % 3 else BK, .06))
    # bark: long proud ridges between furrows that follow the trunk and run on into roots and limbs
    F = SDF(wood[:12])
    for i in range(9):
        a = 360/9*i+rng.uniform(-6, 6); y0, y1 = rng.uniform(.28, .5), rng.uniform(1.15, 1.6); pts = []
        for k in range(5):
            t = k/4; y = y0+(y1-y0)*t; b = math.radians(a+7*math.sin(3*t+i)); d = V(math.sin(b), 0, math.cos(b)); p = F.hits([V(0, y, 0)+d*3], [-d])[0][0]; pts.append((*(p+d*.012), .045*(.3, 1, 1.15, .9, .3)[k]))
        wood.append(spl(f"furrow{i}", pts, BD, .02, mode="sub"))
    d = unit(V(.35, 0, 1)); p = F.hits([V(0, 1.02, 0)+d*3], [-d])[0][0]; M = facing(d)
    wood += [grp("knot", [cyl("lip", [0, 0, 0], .115, .10, BK2, round=.5), cyl("eye", [0, .05, 0], .062, .08, BD, mode="sub", round=.3)], at=R(p), rotate=euler(M), blend=.03)]
    # ---- one leaf mass: a lobed low core under leafy tufts, each tuft thick at its root and pointed at the end, tips out and down; three unlike kinds
    def tufts(n, seed, m, lo, hi, l, w, c):
        """One zigzag spline: out along each tuft to its point, back to the root of the next."""
        g = random.Random(seed); P = []
        for i in range(m):
            h = hi-(hi-lo)*(i+.5)/m; a = i*2.39996+g.uniform(-.3, .3); q = math.sqrt(max(0, 1-h*h)); u = V(q*math.cos(a), h*.74, q*math.sin(a)); o = unit(V(u[0], 0, u[2])+V(g.uniform(-.35, .35), 0, g.uniform(-.35, .35))); f = g.uniform(.82, 1.18)
            t = unit(o*.75+u*.6+V(0, .25-.85*(1-max(0, h)), 0)); P += [(*(u*.76), w*f), (*(u*.90+t*l*f), w*.26)]
        return spl(n, P, c, 0, curvature=0)
    def mass(v, c, c2):
        core = [el("core", ((0, .06, -.05)[v], 0, 0), ((1.46, 1.30, 1.40)[v], .96, (1.36, 1.46, 1.24)[v]), c), el("lobe", ((.30, -.28, .12)[v], -.02, (.16, .22, -.32)[v]), (.88, .80, .84), c, blend=.12)]
        return core+[tufts("low", 5+v, (12, 13, 12)[v], -.45, .20, .27, .165, c), tufts("high", 15+v, (13, 12, 13)[v], .16, 1.0, .25, .165, c2)]
    leaf = []
    for i, (c, r) in enumerate(cl):
        out = V(c[0], 0, c[2]); q = np.linalg.norm(out); ax = unit(V(0, 1, 0)+out*(.20 if q > .3 else 0)); M = facing(ax) @ rot([0, rng.uniform(0, 360), 0])
        leaf.append(grp(f"mass{i}", mass(i % 3, G1, G2), at=R(c), rotate=euler(M), size=round(r*.99, 3)))
    plain("oak_tree", "Mass: stout flared trunk with spreading roots; five strong limbs fork into branches, each carrying one leaf mass. Crown: 22 leaf masses of three unlike kinds, a low domed core under thick pointed tufts that reach out and down, turned and sized differently, with gaps where the branches show. Cut: bark furrows, knot.", [L("Wood", [*[smaller(x) for x in wood], box("ground", [0, -2, 0], [9, 4, 9], BD, mode="sub")], .9), L("Leaf", [{**x, "at": R(V(x["at"])*.97), "size": round(x["size"]*.97, 3)} for x in leaf], .8)])


# ================================================================ cloud (metres)
def cloud():
    W = "#f7f9fb"; rng = np.random.default_rng(5); out = []
    big = [((-.02, .27, .0), .245), ((.06, .43, -.01), .175), ((-.245, .215, .035), .185), ((.255, .215, -.03), .200), ((.44, .135, .01), .125), ((-.44, .125, -.01), .115), ((.08, .165, .165), .165), ((-.10, .18, -.165), .165), ((-.13, .37, .02), .135), ((.19, .175, -.18), .135), ((-.27, .14, .16), .115)]
    for i, (c, r) in enumerate(big): out.append(ball(f"big{i}", R(c), 2*r, W, blend=.035 if i else 0))
    C = [V(*c) for c, _ in big]; Q = [r for _, r in big]
    pts = []; g = np.random.default_rng(3)
    for lo, hi, tries, gap, need in ((.48, .64, 120, .66, 0), (.32, .46, 300, .62, 1), (.22, .30, 400, .66, 3)):
        # billows packed over the masses, the large first, the smaller ones in the creases left between them; each sits deep, so that only its brow swells out
        for i, (c, r) in enumerate(zip(C, Q)):
            for _ in range(tries):
                v = unit(g.normal(size=3)); q = r*g.uniform(lo, hi); p = c+v*(r-q*(.42 if need < 3 else .75))
                if v[1] < -.30 or p[1] < q*.62: continue
                if min(np.linalg.norm(p-a)-b for j, (a, b) in enumerate(zip(C, Q)) if j != i) < -.10*q: continue
                if any(np.linalg.norm(p-a) < (q+b)*gap for a, b in pts): continue
                if sum(np.linalg.norm(p-a) < (q+b)*.92 for a, b in pts) < need: continue
                pts.append((p, q))
    for j, (p, q) in enumerate(pts): out.append(ball(f"billow{j}", R(p), R([2*q*g.uniform(.98, 1.14), 2*q*g.uniform(.84, .96), 2*q]), W, blend=round(.006+q*.17, 4), rotate=[0, float(g.uniform(0, 180)), 0]))
    under = [ball(f"under{i}", R(p), R(d), W, blend=.05) for i, (p, d) in enumerate((((-.22, .085, .02), (.50, .15, .32)), ((.20, .080, -.02), (.56, .15, .32)), ((.0, .075, .06), (.46, .14, .30))))]
    base = box("flat", [0, -.985, 0], [4, 2, 4], W, mode="sub", blend=.045)
    plain("cloud", "Cumulus: eleven big masses piled to one off-centre tower, billows of about half their size swelling out of them and small puffs out of those, each blended by its own size so that the creases stay soft but clear; the underside cut nearly flat with a rounded border.", [L("Cloth", [grp("cloud", [*out, *under, base], at=[0, -.015, 0])], .95)])


# ================================================================ popcorn (cm)
def popcorn():
    WH, RED, IN, P1, P2, HU = "#f4f0e6", "#c4262b", "#e3dccb", "#f6ebcb", "#efdca6", "#c08a3a"
    H, rb, rt = 16.5, 5.5, 7.75; r = lambda y: rb+(rt-rb)*y/H; sl = math.degrees(math.atan((rt-rb)/H))
    def sector(n, half, c):
        return grp(n, [box("a", [0, 9, 0], [40, 30, 40], c), *[grp(f"cut{s}", [box("half", [s*20, 9, 0], [40, 31, 80], c)], rotate=[0, s*half, 0], mode="sub") for s in (1, -1)], box("front", [0, 9, -20], [60, 31, 40], c, mode="sub")])
    cup = [lathe("wall", [0, H/2, 0], [[rb, -H/2], [rt, H/2]], WH), lathe("hollow", [0, H/2+.6, 0], [[rb-.18, -H/2], [rt-.05, H/2]], IN, mode="sub"), lathe("foot_recess", [0, .35, 0], [[rb-.30, -.5], [rb-.22, .5]], IN, mode="sub")]
    red = grp("stripes", [lathe("skin", [0, H/2, 0], [[rb+.045, -H/2+.02], [rt+.045, H/2-.02]], RED), {**sector("wedge", 9, RED), "repeat": rad(10, 0), "rotate": [0, 18, 0], "mode": "intersect"}, lathe("hollow", [0, H/2+.6, 0], [[rb-.10, -H/2-.3], [rt+.02, H/2]], RED, mode="sub")])
    ring_ = [(math.sin(a)*(rt+.18), H-.05, math.cos(a)*(rt+.18), .36) for a in np.linspace(0, 2*math.pi*(1+1/24), 26)]
    rim = [spl("rolled_rim", ring_, WH), cyl("foot_roll", [0, .12, 0], rb+.07, .24, WH, round=.4)]
    rim[1] = grp("foot_roll", [rim[1], cyl("in", [0, .1, 0], rb-.28, 1, IN, mode="sub")])
    sm = V(0, H/2, -r(H/2)); seam = grp("overlap", [box("flap", [0, 0, 0], [.9, H-.7, .16], WH, round=.2), box("edge", [.47, 0, .0], [.05, H, .3], "#d5cdbb", mode="sub")], at=R(sm+V(0, 0, .02)), rotate=[-sl, 0, 0])
    # ---- three unlike burst kernels: a small tan hull in the fold, unlike puffs folded round it, run together with creases between
    B_ = .16
    def k0(c, d): return [el("wing_a", (.55, .20, .05), (1.70, 1.35, 1.50), c, rotate=[0, 20, 24]), el("wing_b", (-.62, .30, .25), (1.55, 1.20, 1.60), c, rotate=[15, 0, -30], blend=B_), el("back", (.02, .55, -.60), (1.60, 1.35, 1.15), c, rotate=[-25, 0, 8], blend=B_), el("lobe_a", (1.18, .62, -.30), (.95, .86, .98), c, blend=B_), el("lobe_b", (-1.15, .02, -.32), (1.0, .90, .86), c, blend=B_), el("fold", (.02, .10, .66), (.95, .70, .56), d, blend=.10), el("hull", (.08, .10, .86), (.56, .40, .34), HU, rotate=[0, 0, 30], blend=.05)]
    def k1(c, d): return [el("cap", (.06, .62, .0), (2.10, 1.30, 1.75), c, rotate=[8, 0, -14]), el("lip", (-.72, .12, .38), (1.25, 1.10, 1.20), c, blend=B_), el("curl", (.88, .20, .30), (1.05, 1.25, 1.05), c, rotate=[0, 0, 35], blend=B_), el("knob", (.30, 1.18, -.25), (1.05, .80, .95), c, blend=B_), el("skirt", (.0, -.12, -.52), (1.50, 1.05, 1.10), c, blend=B_), el("fold", (.10, .0, .58), (.80, .80, .50), d, blend=.10), el("hull", (.12, -.04, .76), (.60, .42, .34), HU, rotate=[20, 0, -18], blend=.05)]
    def k2(c, d): return [el("petal_a", (.62, .42, .18), (1.35, 1.70, 1.15), c, rotate=[0, 30, -38]), el("petal_b", (-.60, .46, .12), (1.30, 1.55, 1.20), c, rotate=[0, -35, 34], blend=B_), el("petal_c", (.05, .30, -.62), (1.85, 1.35, 1.10), c, rotate=[-20, 0, 0], blend=B_), el("tip", (-.98, 1.05, -.10), (.86, .80, .78), c, blend=B_), el("under", (0, -.30, .32), (1.20, .85, 1.05), c, blend=B_), el("fold", (.0, .46, .44), (.62, .90, .60), d, blend=.08), el("hull", (.02, .52, .70), (.44, .50, .36), HU, blend=.04)]
    K = (k0, k1, k2); rng = random.Random(4); n_ = [0]
    dome = lambda q: H-1.4+6.6*max(0, 1-(q/8.6)**2)**.85
    def kern(q, az, s, lift=0):
        i = n_[0]; n_[0] += 1; a = math.radians(az); y = dome(q)+lift-(1.0 if 6.2 < q < 7 and lift < 1 else 0); sl_ = (dome(q+.1)-dome(q-.1))/.2; up = unit(V(-sl_*math.sin(a), 1, -sl_*math.cos(a))); M = facing(up) @ rot([rng.uniform(-40, 40), rng.uniform(0, 360), rng.uniform(-40, 40)])
        return grp(f"kernel{i}", K[i % 3](P1 if i % 5 else "#f3e2b4", P2), at=R([q*math.sin(a), y, q*math.cos(a)]), rotate=euler(M), size=round(s, 3))
    heap = [lathe("bed", [0, H-2.2, 0], [[6.9, -1.2], [7.2, .1], [6.0, 1.3], [4.2, 3.4], [2.2, 4.7], [.0, 5.1]], "#d9bd80")]
    heap += [turn("edge", [kern(6.65, 0, 1.42, .0), kern(6.35, 24, 1.52, .45), kern(6.75, 49, 1.36, .1)], 5), turn("low", [kern(5.0, 0, 1.45, .1), kern(5.3, 30, 1.32, .6), kern(4.7, 61, 1.5, .1)], 4, phase=17), turn("mid", [kern(3.2, 0, 1.26, .15), kern(3.0, 41, 1.38, .4), kern(3.4, 82, 1.2, 0)], 3, phase=40)]
    heap += [kern(1.5, 20, 1.35, .2), kern(1.6, 140, 1.25, .4), kern(1.5, 255, 1.4, .1), kern(.2, 50, 1.25, 1.35), kern(5.9, 118, 1.25, 1.2), kern(4.2, 285, 1.3, 1.2), kern(7.5, 20, 1.08, .75), kern(7.45, 205, 1.1, .75), kern(3.6, 45, 1.2, 1.2)]
    plain("popcorn", "Mass: a flared paper bucket as one hollow cone, ten red stripes as proud sectors of its own wall, a rolled rim, a rolled foot and the glued overlap down the back. Heap: three unlike burst kernels, each unlike puffs folded round a small tan hull with creases between, repeated in rings of odd phase and turned every way, some hanging over the rim.", [cm("Cardboard", [*cup, red, *rim, seam], .7), cm("Food_popcorn", heap, .85)])


# ================================================================ cookie (cm)
def cookie():
    D1, D2, ED, CR, CH, CH2 = "#d79a4e", "#c98a40", "#b06f2c", "#a8692b", "#4a2a1a", "#3b2014"
    rng = random.Random(8); R0 = lambda a: 4.32+.13*math.sin(2*a+.6)+.09*math.sin(3*a+2)+.06*math.sin(5*a)
    top = lambda x, z: .62+.52*max(0, 1-(math.hypot(x, z)/4.5)**2)**.6
    body = [S("cylinder", "slab", [0, .42, 0], [8.0, .84, 7.9], CR, round=.5)]
    N = 17
    for i in range(N):      # browned edge: unlike lobes run into each other
        a = 2*math.pi*(i+rng.uniform(-.22, .22))/N; q = R0(a)-.72; w = rng.uniform(1.5, 2.3); body.append(el(f"edge{i}", (q*math.sin(a), .47+rng.uniform(-.04, .05), q*math.cos(a)), (w, rng.uniform(.92, 1.08), 1.5), ED, rotate=[0, math.degrees(a), 0], blend=.28))
    plates = [(-.3, .2, 2.7, 2.1, 20), (1.7, .9, 2.2, 1.7, -35), (-1.9, 1.3, 2.2, 1.6, 40), (.3, 2.1, 2.4, 1.4, 8), (1.5, -1.1, 2.3, 1.8, 30), (-.6, -1.6, 2.2, 1.7, -20), (-2.4, -.5, 1.9, 2.3, 12), (2.95, -.2, 1.5, 2.2, 5), (-1.9, -2.2, 2.0, 1.5, 35), (.6, -2.9, 2.5, 1.3, -6), (2.5, -2.1, 1.7, 1.5, 48), (2.4, 2.3, 1.8, 1.4, -42), (.9, 3.3, 2.0, 1.0, -14), (-1.2, 3.0, 1.9, 1.2, 18), (-3.1, 1.2, 1.2, 1.7, 14), (-3.2, -1.4, 1.1, 1.4, -20), (.75, -.15, 1.2, 1.0, 60)]
    for i, (x, z, a, b, t) in enumerate(plates):     # the risen top, broken into unlike plates: the cracks are what is left between them
        h = rng.uniform(-.05, .10); body.append(S("sphere", f"plate{i}", R([x, top(x, z)-.27+h, z]), R([a*1.08, .78, b*1.08]), D1, rotate=[rng.uniform(-9, 9), t, rng.uniform(-9, 9)], blend=.06))
        if i % 2 == 0: u = rng.uniform(0, 6.3); body.append(el(f"swell{i}", (x+a*.22*math.sin(u), top(x, z)-.16+h, z+b*.22*math.cos(u)), (a*.55, .62, b*.6), D1, rotate=[rng.uniform(-12, 12), t+40, rng.uniform(-12, 12)], blend=.09))
    F = SDF(body); hit = lambda x, z: F.hits([(x, 2.6, z)], [(0, -1, 0)])[0][0]
    # crumbs: a rough rim in one repeat of unlike lumps, a few larger ones on the top
    body.append(turn("rough_rim", [el(f"lump{i}", (q*math.sin(a), y, q*math.cos(a)), (w, h, w*.7), ED, rotate=[12*i, 47*i, 8], blend=.14) for i, (q, a, y, w, h) in enumerate(((3.90, .00, .70, 1.05, .50), (3.62, .21, .88, .80, .34), (3.98, .36, .46, .74, .56), (3.55, .50, .90, .95, .30), (3.94, .62, .76, .56, .42)))], 9, blend=.12))
    for i in range(14):
        a, q = i*2.4+.3, rng.uniform(1.0, 3.9); p = hit(q*math.sin(a), q*math.cos(a)); s = rng.uniform(.18, .38); body.append(el(f"crumb{i}", p-V(0, s*.16, 0), (s*1.5, s*.8, s), D1 if q < 3 else ED, rotate=[10, i*50, 14], blend=.09))
    body.append(box("table", [0, -2, 0], [20, 4, 20], ED, mode="sub"))
    chips = []; F = SDF(body[:-1])
    for i, (x, z, s, up, t) in enumerate(((-1.35, 2.15, .98, .10, 15), (1.95, 2.0, .86, .02, 50), (.35, .55, 1.12, .0, 80), (2.15, -.1, .92, .05, 20), (-1.55, .0, 1.05, .06, 120), (-3.0, -.3, .74, .0, 60), (.55, -1.75, 1.0, .12, 35), (2.6, -1.75, .80, .02, 95), (-1.35, -2.7, .92, .10, 10), (.6, 3.35, .66, -.02, 70), (3.55, 1.0, .64, .0, 25), (-2.7, 2.35, .60, -.03, 40), (1.1, -3.45, .58, .02, 5))):
        p = hit(x, z); k = [ball("drop", [0, 0, 0], [s, s*.56, s*.80], CH), el("peak", (s*.08, s*.16, 0), (s*.46, s*.40, s*.40), CH, blend=s*.20)] if i % 3 else [box("chunk", [0, 0, 0], [s*.98, s*.62, s*.76], CH2, round=.42), box("bite", [s*.5, s*.34, s*.1], [s*.5, s*.3, s*.9], CH, rotate=[0, 25, 24], mode="sub", blend=.05)]
        n = F.normal(np.array([p]))[0] if hasattr(F, "normal") else V(0, 1, 0); chips.append(grp(f"chip{i}", k, at=R(p+V(0, up*s-.02, 0)), rotate=euler(facing(unit(V(n[0]*.5, 1, n[2]*.5))) @ rot([rng.uniform(-9, 9), t, rng.uniform(-9, 9)]))))
        body.insert(-1, sub(el(f"nest{i}", (p[0], p[1]+.10, p[2]), (s*1.22, .34, s*1.10), CR, rotate=[0, t, 0]), blend=.10))
    plain("cookie", "Mass: a flat-bottomed round of dough with an uneven browned edge of lobes run together. Its risen top is broken into unlike plates, so that the cracks are the gaps left between them. Cut: a shallow nest round each chip, small holes. Added: thirteen chocolate chips of different size, some drops with a peak, some chunks, sunken and proud; crumbs.", [cm("Bread", body, .9), cm("Chocolate_chips", chips, .45)])



# ================================================================ the animals
import beasts as B
from he04 import inflate
from he16 import fine
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, soft
from redo18 import eye_pair
from redo30 import line, head_spot, facing as gaze, cuts, locks
from he22 import leg, hleg, gather
m_ = dict(mirror="x"); side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"; FUR = lambda m="fur": {"material": m, "hollow": True}


def cow():
    W, K, KI, P, P2, HF, N = "#f0ece2", "#26241f", "#6a4d45", "#dfa79a", "#cf9083", "#4a4038", "#231a17"
    body = B.trunk([(1.03, .58, .215), (1.005, .34, .285), (.985, .04, .325), (.985, -.26, .335), (1.03, -.54, .290), (1.10, -.80, .170)], [(1.315, .50, .105), (1.332, .20, .080), (1.330, -.14, .075), (1.345, -.48, .078), (1.325, -.84, .072)], W, [(.85, .50, .160), (.780, .16, .180), (.745, -.20, .185), (.86, -.54, .130)], blend=.07)
    neck = [spl("neck", [(0, 1.10, .50, .225), (.01, 1.22, .76, .170), (.025, 1.34, .98, .128)], W, .08), spl("crest", [(0, 1.325, .32, .080), (0, 1.385, .60, .078), (.012, 1.44, .84, .075), (.025, 1.475, .98, .070)], W, .07), ball("brisket", [0, .82, .62], [.24, .28, .32], W, blend=.07), spl("dewlap", [(0, .74, .66, .034), (0, .83, .80, .034), (.008, .98, .90, .032), (.016, 1.14, 1.01, .030)], W, .10)]
    bones = [B.muscle("hook", (.175, 1.325, -.44), (.215, 1.270, -.60), .10, .11, W, .055, **m_), ball("pin", [.105, 1.255, -.905], [.105, .115, .120], W, blend=.05, **m_), ball("rump", [.150, 1.13, -.70], [.27, .40, .42], W, blend=.07, **m_)]
    hf = dict(r=.072, h=.085, horn=HF, cloven=True, turn=6)
    fl, fr = (B.foreleg("f"+q, leg((sg*.14, 1.28, .33), (sg*.215, .98, .60), (sg*.215, .80, .39), (sg*.175, .47, .435+dz), (sg*.170, .175, .435+dz), (sg*.175, 0, .500+dz)), .090, W, W, hf) for q, sg, dz in (("l", 1, .06), ("r", -1, -.05)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.165, 1.24, -.50), (sg*.130, 1.06, -.86), (sg*.225, .82, -.43+dz*.3), (sg*.180, .52, -.80+dz), (sg*.172, .195, -.765+dz), (sg*.178, 0, -.695+dz)), .094, W, W, hf) for q, sg, dz in (("l", 1, -.07), ("r", -1, .09)))
    legs, horn = gather(fl, fr, hl, hr)
    for x in legs:
        if "dewclaws" in x["name"]: x["at"][2] += .024; x["blend"] = .008
    legs += [ball(f"knee{sg}", [sg*.175, .475, .455+dz], [.088, .130, .092], W, blend=.035) for sg, dz in ((1, .05), (-1, -.06))]
    at, ro, ln = (.035, 1.385, .985), (27, 15, -2), .60
    h = B.Head(W)
    h.mass(ball("skull", [0, .060, .14], [.42, .40, .50], W), spl("topline", [(0, .115, .00, .140), (0, .120, .26, .125), (0, .060, .54, .100), (0, .010, .80, .095)], W, .06), spl("poll", [(0, .235, -.02, .075), (.07, .220, -.03, .060)], W, .05, **m_),
           ball("jowl", [.095, -.120, .170], [.155, .34, .38], W, blend=.05, **m_), spl("jawbone", [(.095, -.215, .22, .048), (.070, -.200, .45, .048), (.045, -.170, .72, .050)], W, .05, **m_), spl("middle", [(0, -.05, .20, .145), (0, -.055, .50, .118), (0, -.060, .80, .115)], W, .06),
           spl("orbit", [(.135, .160, .14, .036), (.158, .178, .24, .036), (.150, .160, .35, .024)], W, .035, **m_), spl("cheekbone", [(.155, .010, .32, .036), (.122, -.020, .50, .028), (.095, -.035, .64, .022)], W, .03, **m_),
           ball("muzzle", [0, -.030, .880], [.350, .245, .270], W, blend=.05), ball("nose_wing", [.088, .012, .910], [.140, .150, .180], W, blend=.04, **m_), ball("lip", [.070, -.100, .905], [.180, .145, .185], W, blend=.03, **m_), ball("chin", [0, -.180, .840], [.215, .110, .240], W, blend=.02))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.18, .080, .30), 62, 0, .070, .060, .054, 0, "#7d4d2b", K, "#6d574b", (.72, .78), .014, face=.35)
    nost = lambda c: ball("nostril", [.090, .020, 1.005], [.062, .080, .140], c, mode="sub", blend=.014, rotate=[0, 28, -28], **m_)
    pad = [patches("nose_pad", mass, [ball("p", [0, .020, 1.030], [.42, .30, .36], P), ball("p2", [0, -.090, 1.05], [.36, .24, .24], P, **{})], P, .012), nost("#4a2a26"), spl("philtrum", [(0, .0, 1.050, .013), (0, -.05, 1.040, .013), (0, -.105, 1.02, .011)], P2, .008, mode="sub")]
    mouth = B.groove("mouth", B.Hide(bigger(mass, .012)), side(), [(1.03, -.150), (.95, -.158), (.85, -.155), (.75, -.128)], [.010, .014, .014, .009], N, .022, **m_); hc = [nost("#4a2a26"), mouth]; pad.append(mouth)
    # face: two black cheeks with a white blaze between them that runs down to the muzzle
    fm = [patches("mask", mass, [ball("a", [.215, .070, .20], [.330, .62, .62], K, rotate=[0, 6, 0], **m_), ball("b", [.200, -.060, .42], [.240, .34, .50], K, rotate=[14, 4, 0], **m_), ball("c", [.17, .27, -.04], [.20, .22, .26], K, **m_), ball("d", [0, .04, -.20], [.70, .80, .40], K)], K, .010, blend=.03)]
    ear = lambda rt: grp("ear", [spl("shell", [(0, -.05, 0, .050), (0, .08, 0, .088), (0, .21, -.012, .092), (0, .33, -.004, .056), (0, .400, 0, .016)], K), spl("cup", [(0, .03, .082, .032), (0, .11, .088, .066), (0, .22, .080, .066), (0, .325, .048, .030), (0, .370, .026, .011)], KI, .008, mode="sub"), *[spl(f"tuft{i}", [(x, .02, .016, .018), (x*1.4, .10+.03*i, .050, .021), (x*1.8, .20+.02*i, .056, .011)], K, .004) for i, x in enumerate((-.024, .012, .034))]], at=[.165, .150, -.02], rotate=rt, blend=.03)
    fm += [*ec, ear([12, 18, -100]), flip(ear([20, 10, -93]))]
    G = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    coat = [*body, *bones, *neck, *legs, *sk]; F = B.Hide(coat); fold = []
    for n, sg, d in (("l", 1, .0), ("r", -1, .015)):
        v = side(sg); g = lambda nm, pts, w, dp: line(n+nm, F, v, pts, w, W, dp, 7, blend=w*1.4)
        fold += [g("_shoulder", [(.40, 1.28), (.54, 1.16), (.63, 1.02), (.62, .88)], .022, .014), g("_blade", [(.13, 1.13), (.13, 1.04), (.18, .93), (.29, .82)], .026, .017), g("_flank", [(-.29, 1.09), (-.31, 1.00), (-.27, .92), (-.36, .78)], .026, .016), g("_thigh", [(-.60, 1.18), (-.66, 1.02), (-.62, .84)], .022, .013), g("_neck", [(.86, 1.34), (.84, 1.20), (.78, 1.06)], .018, .011)]
    # ---- black islands: one group on the body's own surface, left and right unlike
    sp = lambda n, sg, y, z, h_, l, t=0, x=.34, d=.52: ball(n, [sg*x, y, z], [d, h_, l], K, rotate=[t, 0, 0])
    lk = lambda sg, q, w=.075, l=.20: [ball(f"edge{sg}{i}", [sg*.34, y, z], [.52, l*f, w*f], K, rotate=[t, 0, 0]) for i, (y, z, t, f) in enumerate(q)]
    isl = [ball("neck", [0, 1.24, .80], [.66, .64, .36], K, rotate=[-32, 0, 0]), ball("throat", [0, 1.04, .72], [.64, .44, .30], K, rotate=[-30, 0, 0]), ball("nape", [0, 1.46, .90], [.56, .40, .40], K),
           sp("shoulder_l", 1, 1.12, .57, .62, .32, -14), sp("shoulder_l2", 1, .95, .47, .34, .20, 14), sp("shoulder_l3", 1, 1.28, .46, .26, .26, 30), sp("shoulder_r", -1, 1.18, .60, .44, .28, -20), sp("shoulder_r2", -1, 1.02, .66, .34, .20, 0),
           sp("saddle_l", 1, 1.24, -.18, .40, .40, 24), sp("saddle_l2", 1, 1.02, -.06, .34, .22, 30), sp("saddle_l3", 1, .93, -.22, .24, .30, -14), sp("saddle_l4", 1, 1.36, .02, .20, .34, 14), sp("saddle_l5", 1, 1.12, -.38, .20, .24, 38), ball("back", [.10, 1.40, -.16], [.50, .30, .50], K, rotate=[0, 14, 0]),
           sp("hip_l", 1, 1.13, -.76, .28, .17, 18), sp("hip_l2", 1, .99, -.70, .18, .10, -8),
           sp("side_r", -1, 1.20, .08, .36, .34, -12), sp("side_r2", -1, 1.02, .14, .26, .22, 24), sp("side_r3", -1, .96, -.30, .18, .24, 10), sp("rump_r", -1, 1.24, -.62, .42, .44, 12), sp("rump_r2", -1, 1.02, -.62, .28, .26, -16), sp("rump_r3", -1, 1.32, -.38, .18, .26, -10),
           *lk(1, [(.86, .60, -8, 1), (.79, .47, 6, .9), (.90, .39, 14, .8), (.83, -.12, 10, 1), (.80, -.30, -8, .8), (1.16, -.44, 30, .8), (.95, -.80, 14, .7)]),
           *lk(-1, [(.92, .58, -8, 1), (.84, .68, 6, .8), (.86, .20, 12, .9), (1.05, .30, 40, .8), (1.40, .02, 30, .9), (.86, -.58, -8, 1), (.90, -.70, 12, .8), (1.10, -.36, 50, .9), (.86, -.26, 10, .7)])]
    white_in = [ball(f"inlet{i}", [sg*.34, y, z], [.5, h_, l], K, rotate=[t, 0, 0], mode="sub", blend=.02) for i, (sg, y, z, h_, l, t) in enumerate(((1, 1.13, .10, .16, .09, 40), (-1, 1.10, -.10, .20, .10, 20), (-1, 1.13, -.52, .06, .17, 25)))]
    hide = [x for x in [*body, *bones, *neck, *legs] if not any(k in x["name"] for k in ("cannon", "sinew", "pastern", "dewclaws", "joint", "knee", "gaskin", "tendon"))]+[x for x in sk if x["name"].startswith(("skull", "jowl", "poll", "middle"))]
    black = [(lambda g: (g["children"][0]["children"].extend(white_in), g)[1])(patches("islands", hide, isl, K, .009, blend=.012))]
    # tail
    tl = [spl("dock", [(0, 1.325, -.86, .050), (0, 1.300, -.965, .040), (.005, 1.12, -1.015, .030), (.015, .86, -1.000, .024), (.02, .66, -.990, .022)], K, .02)]
    tuft = [spl(f"tuft{i}", [(.02+x*.2, .70, -.990, .022), (.022+x, .57, -.990+z, q), (.026+x*1.5, l+.08, -.980+z*1.3, q*.85), (.03+x*.8, l, -.97+z, q*.25)], (W, shade(W, .90))[i % 2], .004) for i, (x, z, l, q) in enumerate(((0, .018, .31, .042), (.030, -.01, .37, .036), (-.028, .0, .35, .037), (.010, -.030, .27, .035), (-.015, .029, .41, .030)))]
    ud = [ball("bag", [0, .665, -.50], [.34, .30, .42], P), ball("quarter", [.085, .625, -.42], [.20, .24, .22], P, blend=.035, **m_), ball("quarter2", [.085, .630, -.58], [.20, .24, .22], P, blend=.035, **m_), *[spl(f"teat{i}", [(.090, .54, z, .030), (.098, .485, z+.004, .023), (.100, .440, z+.006, .019)], P2, .014, **m_) for i, z in enumerate((-.40, -.585))]]
    animal_out(AN+"cow", "c02", "Black and white dairy cow standing square, the head carried at the height of the back and turned a little. Mass: deep barrel under a straight back, hanging belly, hook and pin bones, lean thighs on real joints; head a long wedge with a broad muzzle. Cut: lids, ears, nostrils, mouth, soft folds between the big muscles, cloven hooves. Added: black islands as one proud patch of the body's own surface, unlike left and right; black cheeks with a white blaze; ears straight out to the side; pink nose pad; udder with four teats; thin tail with a white tuft. Mirror: head, udder, hip bones; legs and patches differ.",
               "cow", ["heifer", "moo cow", "cattle", "dairy cow", "calf"], ["farm"], [("Beef", inflate(body, -.05, "#a8443c"), .6), ("Fur_white", [*coat, *fold, G("Cuts", cuts(hc), mode="sub"), *tuft], .8), ("Fur_black", [*black, G("Face", fm), *tl], .8), ("Horn", horn, .5), ("Skin_muzzle_udder", [G("Muzzle", pad), *ud], .5), ("Obsidian_eyes", [G("Eyes", ey)], .10)],
               {"Beef": "beef", "Fur_white": FUR(), "Fur_black": FUR(), "Horn": "horn", "Skin_muzzle_udder": "skin", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"cow", "c02", V(at)+rot(ro)@(V(0, .17, .20)*ln), .45*ln, 1, gaze(ro))


def goat():
    W, T_, T2, IN, P, HC, HD, HF, N = "#efe8d9", "#c39a68", "#b5895a", "#d9a898", "#c98f84", "#a08a6c", "#7d6a50", "#4b4037", "#3a2a24"
    body = B.trunk([(.530, .245, .098), (.515, .13, .125), (.505, -.02, .140), (.512, -.15, .134), (.545, -.27, .108), (.565, -.335, .075)], [(.660, .23, .036), (.645, .09, .034), (.632, -.07, .036), (.650, -.21, .038), (.622, -.335, .036)], W, [(.440, .21, .070), (.412, .05, .092), (.408, -.09, .092), (.468, -.22, .060)], blend=.035)
    neck = [spl("neck", [(0, .570, .225, .102), (.002, .670, .310, .076), (.008, .770, .365, .058)], W, .04), spl("crest", [(0, .665, .19, .036), (.002, .735, .270, .036), (.008, .815, .330, .034)], W, .03), ball("brisket", [0, .455, .275], [.115, .15, .13], W, blend=.035)]
    bones = [ball("hook", [.080, .632, -.205], [.055, .050, .085], W, blend=.025, **m_), ball("pin", [.045, .590, -.372], [.050, .055, .055], W, blend=.022, **m_), ball("rump", [.062, .555, -.285], [.115, .18, .18], W, blend=.03, **m_)]
    hf = dict(r=.031, h=.042, horn=HF, cloven=True, turn=6)
    fl, fr = (B.foreleg("f"+q, leg((sg*.060, .640, .135), (sg*.092, .505, .265), (sg*.094, .410, .165), (sg*.080, .245, .195+dz), (sg*.078, .088, .193+dz), (sg*.080, 0, .220+dz)), .0375, W, W, hf) for q, sg, dz in (("l", 1, .030), ("r", -1, -.025)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.070, .610, -.20), (sg*.056, .530, -.350), (sg*.100, .420, -.165+dz*.3), (sg*.080, .275, -.340+dz), (sg*.076, .098, -.322+dz), (sg*.079, 0, -.290+dz)), .0400, W, W, hf) for q, sg, dz in (("l", 1, -.030), ("r", -1, .040)))
    legs, horn = gather(fl, fr, hl, hr)
    for x in legs:
        if "dewclaws" in x["name"]: x["at"][2] += .010; x["blend"] = .004
    legs += [ball(f"knee{sg}", [sg*.080, .250, .206+dz], [.044, .064, .046], W, blend=.014) for sg, dz in ((1, .026), (-1, -.029))]
    at, ro, ln = (.010, .820, .362), (30, 16, -2), .262
    h = B.Head(W)
    h.mass(ball("skull", [0, .060, .13], [.42, .42, .46], W), spl("topline", [(0, .130, .02, .130), (0, .125, .26, .120), (0, .055, .54, .088), (0, .000, .82, .074)], W, .06), ball("jowl", [.085, -.105, .170], [.15, .32, .36], W, blend=.05, **m_), spl("jawbone", [(.080, -.185, .22, .044), (.055, -.180, .45, .042), (.030, -.160, .74, .040)], W, .04, **m_),
           spl("middle", [(0, -.04, .20, .140), (0, -.060, .52, .104), (0, -.070, .82, .086)], W, .06), spl("orbit", [(.118, .150, .12, .036), (.146, .166, .22, .035), (.132, .140, .34, .018)], W, .07, **m_), spl("cheekbone", [(.138, .020, .28, .030), (.100, -.018, .48, .022), (.072, -.035, .62, .016)], W, .06, **m_),
           ball("muzzle", [0, -.045, .890], [.230, .180, .210], W, blend=.05), ball("lip", [.040, -.095, .915], [.120, .105, .150], W, blend=.03, **m_), ball("chin", [0, -.165, .850], [.140, .085, .190], W, blend=.02))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.17, .075, .28), 62, 2, .066, .056, .050, 2, "#dba540", W, "#3a2a22", (.86, .34), .014, face=.36)
    F_ = B.Hide(bigger(mass, .008)); nz = [patches("nose", mass, [ball("p", [0, .010, 1.02], [.17, .14, .16], P)], P, .010), spl("philtrum", [(0, -.01, 1.000, .010), (0, -.05, 1.005, .010), (0, -.09, .990, .010)], N, .006, mode="sub")]
    nost = grp("nostrils", [spl("slit", [(.022, -.030, .990, .010), (.050, -.006, .975, .016), (.066, .020, .945, .011)], N, 0, **m_)], mode="sub")
    smile = line("smile", F_, side(), [(.99, -.122), (.90, -.134), (.80, -.132), (.70, -.108)], .012, N, .018, 7, **m_)
    ear = lambda rt: grp("ear", [spl("shell", [(0, -.05, 0, .044), (0, .09, 0, .078), (0, .23, -.010, .080), (0, .36, -.004, .044), (0, .43, 0, .012)], W), spl("cup", [(0, .03, .074, .028), (0, .12, .078, .058), (0, .24, .070, .056), (0, .345, .040, .024)], IN, .008, mode="sub")], at=[.165, .130, .01], rotate=rt, blend=.03)
    hc = [grp("nost", nost["children"]), smile]; nz.append(nost); h.coat += [*ec, ear([4, 24, -88]), flip(ear([12, 18, -80]))]
    # beard: long pointed locks that hang down from the chin
    bd = [spl(f"beard{i}", [(x*.6, -.170, z, .034), (x, -.27, z+.01+dz*.4, w), (x*1.1, -.27-l*.55, z+dz, w*.78), (x*.7+.01, -.27-l, z+dz*1.7, .012)], (W, shade(W, .93))[i % 2], .010) for i, (x, z, l, w, dz) in enumerate(((0, .80, .36, .046, -.03), (.040, .76, .29, .040, -.04), (-.042, .77, .31, .040, -.02), (.018, .69, .25, .040, -.05), (-.020, .67, .20, .038, -.06)))]
    # horns: up, then swept back and out, a little flattened, with ridges all the way
    hp = [(.075, .185, .110, .066), (.092, .355, .100, .062), (.120, .520, .020, .054), (.158, .610, -.140, .045), (.205, .600, -.330, .034), (.255, .500, -.500, .014)]
    cv = curve(hp, 12); n_ = len(cv); hr_ = [spl("horn", hp, HC, **m_)]
    for i in range(12):
        j = int(3+i*(n_-16)/11); p, d = cv[j], unit(cv[j+1][:3]-cv[j-1][:3]); hr_.append(S("cylinder", f"ridge{i}", R(p[:3]), R([2*p[3]+.020, .024, 2*p[3]+.020]), HD if i % 2 else shade(HC, .92), round=.9, rotate=euler(facing(d)), **m_))
    G = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .025
    coat = [*body, *bones, *neck, *legs, *sk]; F = B.Hide(coat); fold = []
    for n, sg in (("l", 1), ("r", -1)):
        v = side(sg); g = lambda nm, pts, w, dp: line(n+nm, F, v, pts, w, W, dp, 7, blend=w*1.4)
        fold += [g("_blade", [(.050, .565), (.050, .52), (.070, .47), (.130, .415)], .013, .009), g("_flank", [(-.125, .555), (-.13, .51), (-.115, .46), (-.155, .40)], .013, .009), g("_shoulder", [(.185, .625), (.245, .565), (.275, .49)], .012, .008)]
    tail = [spl("tail", [(0, .618, -.350, .028), (0, .650, -.392, .024), (0, .690, -.412, .020)], W, .02), fine("tail_locks", [spl(f"tail_lock{i}", [(x*.3, .645, -.392, .014), (x*.9, .690, -.424+z, .017), (x*1.5, .728+dy*.6, -.436+z*1.6, .011), (x*1.7, .762+dy, -.430+z*2, .003)], (W, shade(W, .94))[i % 2], .004) for i, (x, z, dy) in enumerate(((0, -.010, .020), (.014, .002, .004), (-.014, .0, .0), (.007, .014, .012), (-.007, .012, .008)))], 8)]
    # tan: a saddle on the loin, a shoulder on one side, a haunch on the other, the crown and two cheeks
    hide = [x for x in [*body, *bones, *neck, *legs] if not any(k in x["name"] for k in ("cannon", "sinew", "pastern", "dewclaws", "joint", "knee", "tendon", "gaskin", "forearm"))]
    tl_ = lambda sg, q: [ball(f"lock{sg}{i}", [sg*.13, y, z], [.18, .085*f, .034*f], T_, rotate=[t, 0, 0]) for i, (y, z, t, f) in enumerate(q)]
    tan = [patches("areas", hide, [ball("nape", [0, .79, .27], [.20, .20, .13], T_, rotate=[-40, 0, 0]), ball("neck_l", [.09, .69, .27], [.17, .22, .13], T_, rotate=[-34, 0, 0]), ball("neck_l2", [.12, .60, .215], [.14, .17, .12], T_, rotate=[-20, 0, 0]), ball("withers", [0, .69, .17], [.22, .12, .15], T_), ball("neck_r", [-.09, .73, .27], [.16, .15, .11], T_, rotate=[-34, 0, 0]),
                                   ball("croup", [0, .66, -.27], [.26, .13, .20], T_, rotate=[-10, 0, 0]), ball("haunch_l", [.12, .57, -.26], [.17, .19, .13], T_, rotate=[-16, 0, 0]), ball("haunch_r", [-.12, .55, -.27], [.17, .24, .15], T_, rotate=[-20, 0, 0]), ball("haunch_r2", [-.155, .46, -.24], [.10, .13, .10], T_), ball("flank_r", [-.15, .53, .02], [.14, .13, .14], T_, rotate=[25, 0, 0]), ball("flank_r2", [-.15, .47, .07], [.14, .11, .09], T_, rotate=[-10, 0, 0]),
                                   *tl_(1, [(.52, .20, -8, 1), (.54, .255, 4, .9), (.60, .15, -30, .8), (.48, -.23, -4, .9), (.50, -.29, 10, .9), (.60, -.18, -40, .8)]), *tl_(-1, [(.65, .23, -10, .9), (.65, .28, 0, .8), (.375, -.215, 0, .8), (.39, -.27, 12, .8), (.41, .04, 6, .9), (.45, -.02, -12, .8), (.58, -.17, -30, .8)])], T_, .005, blend=.008)]
    tanh = [patches("crown", mass, [ball("c", [0, .21, .14], [.24, .26, .44], T_), ball("c2", [0, .13, .40], [.12, .18, .30], T_)], T_, .010, blend=.03)]
    animal_out(AN+"goat", "c02", "White goat with tan patches, standing alert, the head high and a little turned. Mass: slim deep-bellied trunk with a lightly sagging back, sharp hip bones, thin legs with knobbly knees on real joints; head a narrow wedge. Cut: lids round amber eyes with a flat pupil, ears, slit nostrils, smile, folds behind shoulder and flank, cloven hooves. Added: horns that rise and sweep back with ridges all along, a beard of pointed locks, a short upturned tail, tan neck, croup and flank as proud patches of the body's own surface, unlike left and right. Mirror: head, horns, hip bones.",
               "goat", ["billy goat", "nanny goat", "kid goat", "kid"], ["farm"], [("Meat", inflate(body, -.022, "#a8443c"), .6), ("Fur_white", [*coat, *fold, G("Cuts", cuts(hc), mode="sub"), G("Head", [*h.coat[len(mass):], *bd]), *tail], .85), ("Fur_tan", [*tan, G("Crown", tanh)], .85), ("Horn_horns_hooves", [G("Horns", hr_), *horn], .5), ("Skin_nose", [G("Nose", nz)], .5), ("Obsidian_eyes", [G("Eyes", ey)], .10)],
               {"Meat": "meat", "Fur_white": FUR(), "Fur_tan": FUR(), "Horn_horns_hooves": "horn", "Skin_nose": "skin", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"goat", "c02", V(at)+rot(ro)@(V(0, .17, .20)*ln), .40*ln, 1, gaze(ro))



# ================================================================ duck (drawn four times life size)
def duck():
    from redo13 import plate, plume, leg_bird
    W, W2, OR, OR2, OD = "#f4f1e8", "#e7e2d5", "#ee8a1f", "#dd7716", "#8a4210"
    core = [ball("body", [0, .700, -.10], [.72, .64, 1.28], W, rotate=[-9, 0, 0]), ball("breast", [0, .730, .30], [.64, .62, .66], W, blend=.14)]
    neck = [spl("neck", [(0, .80, .34, .250), (0, .985, .50, .172), (0, 1.16, .520, .126), (.004, 1.31, .500, .114), (.012, 1.42, .515, .118)], W, .13)]
    rear = [spl("stern", [(0, .74, -.42, .270), (0, .83, -.68, .165), (0, .895, -.86, .075)], W, .12), ball("rump", [0, .88, -.42], [.46, .30, .60], W, blend=.12)]
    thighs = [spl(f"thigh{q}", [(sg*.17, .58, .01+dz*.4, .165), (sg*.165, .43, .0+dz*.7, .100), (sg*.16, .345, -.015+dz, .058)], W, .06) for q, sg, dz in (("L", 1, .05), ("R", -1, -.05))]
    at, ro = (.018, 1.475, .555), (5, 14, 0)
    skull = [ball("skull", [0, .010, -.010], [.255, .265, .315], W), ball("cheek", [0, -.045, .040], [.235, .190, .250], W, blend=.05), ball("brow", [0, .045, .070], [.180, .150, .190], W, blend=.05)]
    body = [*core, *neck, *rear, *thighs]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .06; F = B.Hide([*body, *sk])
    # wing: a folded limb laid along the side, its large feathers reaching back over the stern
    wing = [ball("wing", [.305, .775, -.12], [.17, .42, .88], W, rotate=[7, 7, 15], blend=.03, **m_)]; Fw = B.Hide([*body, *wing]); s1 = side(1); fl = lambda u_: V(-.20, u_, -1); fw = []
    fw += plume("flight", Fw, [s1(-.30, y) for y in (.660, .725, .790, .850)], [fl(.30), fl(.25), fl(.20), fl(.15)], [.125]*4, [.50, .52, .53, .50], .034, [W2, W, W2, W], 1.5, .1)
    fw += plume("tertial", Fw, [s1(-.26, y) for y in (.905, .955)], [fl(.10), fl(.04)], .135, [.44, .38], .034, [W2, W], 2, .15)
    fw += plume("greater", Fw, [s1(-.09, y) for y in (.640, .720, .800, .880, .950)], [fl(.26), fl(.20), fl(.14), fl(.08), fl(.02)], .130, [.27, .29, .30, .30, .27], .032, [W, W2]*3, 6, .5)
    fw += plume("median", Fw, [s1(.075, y) for y in (.670, .755, .840, .920)], fl(.12), .135, .23, .032, [W2, W]*2, 8, .55)
    fw += plume("lesser", Fw, [s1(.195, y) for y in (.715, .800, .880)], fl(.08), .135, .20, .032, [W, W2, W], 8, .6)
    fw = [{**x, **m_} for x in fw]
    # tail: a low fan, and two feathers on top that curl up and forward
    tl = [plate(f"tail{i}", (x, y, z), V(math.sin(math.radians(a)), .24-.03*i, -math.cos(math.radians(a))), (.10+.12*i, 1, .22), .150, l, .036, (W, W2)[i % 2], **m_) for i, (x, y, z, a, l) in enumerate(((.035, .925, -.66, 4, .42), (.085, .900, -.66, 13, .39), (.130, .870, -.64, 23, .35), (.165, .835, -.61, 34, .30)))]
    tl += [plate(f"under{i}", (x, .765, -.62), V(.25*x/.06, .34, -1), (.1, -1, -.2), .150, .30, .034, W2, **m_) for i, x in enumerate((.050, .125))]
    curl = [spl(f"curl{i}", [(x, .935, -.70, .030), (x, .985, -.86, .036), (x*1.1, 1.075, -.955, .033), (x*1.2, 1.165, -.925, .027), (x*1.2, 1.175, -.840, .021), (x*1.1, 1.120, -.815, .013)], (W, W2)[i], .006) for i, x in enumerate((.022, -.040))]
    # breast and flank: a few broad soft folds of down, no single feathers
    pl = []
    for sg in (1, -1): pl += soft(f"down{sg}", F, side(sg), [(.30, .70, -.11, -.10), (.17, .60, -.13, -.07), (-.36, .60, -.14, .02), (-.46, .70, -.13, .05)], .055, W, .10, 1.0)
    # head: broad flat bill, a little hollow on top, that ends in a rounded nail; lids; a friendly gape
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.10, .038, .055), 72, 4, .040, .036, .034, 0, "#3a5673", W, "#6d4a2c", (.74, .76), .005); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    bill = [ball("base", [0, .000, .150], [.165, .150, .200], OR), ball("upper", [0, -.030, .270], [.168, .090, .300], OR, blend=.05), ball("tip", [0, -.050, .375], [.196, .064, .180], OR, blend=.04), ball("nail", [0, -.046, .452], [.060, .036, .050], OR2, blend=.006),
            ball("nostril", [.036, .022, .245], [.020, .018, .055], OD, mode="sub", rotate=[12, -8, 0], **m_), ball("lower", [0, -.082, .270], [.140, .052, .330], OR2, blend=.004),
            spl("gape", [(.112, -.040, .095, .010), (.092, -.056, .170, .010), (.088, -.064, .270, .010), (.099, -.062, .360, .010), (.070, -.062, .440, .010)], OD, .004, mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz, tw in (("L", 1, .05, 8), ("R", -1, -.05, -10)):
        an = [-27+tw, tw, 27+tw]; k, h_ = leg_bird("leg"+q, (sg*.160, .330, -.015+dz), (sg*.165, .050, .005+dz), .040, [(.30, an[0]), (.33, an[1]), (.30, an[2])], OR, OD, rings=6, back=.36, hind=.8); legs += k; claws += h_
        web = grp("web"+q, [cyl("sheet", [0, .026, 0], .335, .030, OR2, round=.3), *[grp(f"side{e}", [box("half", [e*.2, .026, 0], [.4, .06, .8], OR2)], rotate=[0, e*29, 0], mode="sub") for e in (1, -1)], box("back", [0, .026, -.2], [.7, .06, .4], OR2, mode="sub"), cyl("scallop", [.128, .026, .365], .092, .06, OR2, mode="sub", **m_)], at=R([sg*.165, 0, .005+dz]), rotate=[0, tw, 0]); legs.append(web)
    animal_out(AN+"duck", "c02", "White farm duck standing. Mass: a boat-shaped body with a full breast and rising stern, S-shaped neck, round head. Cut: eyelids, nostrils and gape of the bill, webs hollowed between the toes. Added: folded wings of large layered feathers that lie on the body's own surface, soft folds of down, a tail fan with two feathers curled up on top, a flat spreading bill with its nail, scaled shanks and three-toed feet with webs. Mirror: head, wings, tail; the legs stand apart.",
               "duck", ["duckling", "drake"], ["farm"], [("Poultry", inflate(core, -.05, "#e2a894"), .6), ("Feather_white", [*body, *sk, *wing, *fw, *tl, *curl, *pl, H("Head", ec)], .8), ("Horn_beak_feet", [H("Bill", bill), *legs, *claws], .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_white": FUR("feather"), "Horn_beak_feet": "horn", "Obsidian_eyes": "obsidian"}, size=.25)
    head_spot(AN+"duck", "c02", V(at)+rot(ro)@V(0, .085, .0), .23, .25, gaze(ro))


# ================================================================ snake (drawn in decimetres)
def snake():
    G, G2, GD, Y, C, CD, TG, N = "#5f9a3c", "#4f8632", "#2f5524", "#e8c545", "#ecdfa6", "#c9b672", "#c23a46", "#23301a"
    # the path, tail tip to neck: two flat coils that lean on each other, the neck rising from the middle in an S
    P = []; T0, T1 = -205, 560
    for i in range(38):
        t = i/37; a = math.radians(T0+(T1-T0)*t); q = 1.90-1.17*t**.92; r = float(np.interp(t, (0, .06, .16, .32, .55, 1), (.013, .075, .150, .235, .290, .290))); P.append((q*math.sin(a), r+.50*max(0, (t-.34)/.66)**1.15, q*math.cos(a), r))
    P += [(-.36, .98, .30, .285), (-.02, 1.16, .44, .275), (.13, 1.42, .28, .262), (.12, 1.74, .08, .245), (.05, 2.06, .00, .225), (.01, 2.36, .10, .205), (.0, 2.54, .34, .190)]
    c = curve(P, 6); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]; l /= l[-1]; s_ = lambda u: V([np.interp(u, l, c[:, k]) for k in range(4)]); un = l[37*6]      # un: where the neck begins
    def dorsal(u):
        d = unit(s_(min(1, u+.004))[:3]-s_(max(0, u-.004))[:3]); w = min(1, max(0, (u-un)/(.45*(1-un)))); p = s_(u); o = unit(V(p[0], 0, p[2])+1e-6); up = (V(0, 1, 0)+o*.22)*(1-w)+V(0, .15, -1)*w; return unit(up-d*(up@d))
    body = [spl("body", P, G)]
    bl = [(*(s_(u)[:3]-dorsal(u)*s_(u)[3]*.115), s_(u)[3]*.985) for u in np.r_[np.linspace(.03, un, 34), np.linspace(un, 1, 12)[1:]]]
    belly = [spl("belly", bl, C)]
    # saddles across the back, each with a dark border, wide on top and running out down the sides
    band, edge = [], []
    for i, u in enumerate(np.linspace(.028, .972, 28)):
        w = .0092*min(1, .45+u*2.2); r = s_(u)[3]
        for lst, n, ww, off, g, col in ((edge, "edge", w*.72, .035, .004, GD), (band, "band", w*.18, .050, .008, Y)): lst.append(spl(f"{n}{i}", [(*(s_(q)[:3]+dorsal(q)*r*off), s_(q)[3]*(1-off*.35)+g*min(1, r/.2)) for q in (u-ww, u, u+ww)], col))
    # belly plates: fine grooves across the front of the neck and along the coil below it
    gr = []
    for i, u in enumerate(np.linspace(un-.09, .985, 25)):
        p = s_(u); D = -dorsal(u); d = unit(s_(min(1, u+.004))[:3]-s_(max(0, u-.004))[:3]); X = np.cross(d, D); r = p[3]*.985; o = p[:3]+D*p[3]*.115
        gr.append(spl(f"plate{i}", [(*(o+(D*math.cos(a)+X*math.sin(a))*(r+.009)-d*.035*(1-abs(a)/1.2)), q) for a, q in ((-1.25, .010), (-.75, .015), (0, .018), (.75, .015), (1.25, .010))], CD, .010, mode="sub"))
    # head: a smooth wedge, widest behind the eyes
    at, ro, ln = (.0, 2.585, .335), (12, 12, 0), .78; h = B.Head(G)
    h.mass(ball("skull", [0, .020, .28], [.56, .40, .74], G), ball("cheek", [.150, -.045, .20], [.32, .32, .50], G, blend=.08, **m_), ball("snout", [0, -.015, .66], [.42, .30, .56], G, blend=.10), ball("brow", [.145, .105, .44], [.15, .12, .32], G, blend=.06, **m_), ball("jaw", [0, -.130, .45], [.42, .17, .84], G, blend=.03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(h.F, (.19, .055, .50), 60, 6, .078, .074, .068, 0, "#e6b32e", G, GD, (.54, .60), .016, face=.42)
    chin = [patches("chin", mass, [ball("c", [0, -.225, .45], [.90, .27, 1.30], C)], C, .008)]; mF = B.Hide(bigger(mass, .010))
    mouth = [line("smile", mF, side(), [(.93, -.075), (.78, -.098), (.58, -.104), (.38, -.086), (.24, -.030)], .012, N, .018, 9, **m_), line("lip", mF, front, [(-.13, -.072), (0, -.066), (.13, -.072)], .011, N, .018, 5)]
    nost = [ball("nostril", [.070, .055, .888], [.034, .026, .060], N, **m_)]; plates = [line("crown_line", h.F, over, [(-.10, .13), (-.105, .30), (-.085, .46)], .010, G2, .008, 6, **{}), line("crown_line2", h.F, over, [(.10, .13), (.105, .30), (.085, .46)], .010, G2, .008, 6), line("brow_line", h.F, over, [(-.10, .47), (0, .52), (.10, .47)], .010, G2, .008, 5)]
    tongue = [spl("tongue", [(0, -.085, .84, .020), (0, -.080, 1.00, .018), (0, -.100, 1.12, .017)], TG), *[spl(f"fork{e}", [(0, -.098, 1.11, .015), (e*.030, -.105, 1.18, .013), (e*.065, -.090, 1.25, .010)], TG) for e in (1, -1)]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .09
    floor = box("floor", [0, -2, 0], [12, 4, 12], C, mode="sub")
    animal_out(AN+"snake", "c02", "Friendly green snake, coiled, the head raised. Mass: one long tube on a computed path that tapers evenly from neck to tail tip, two coils leaning on each other, the neck rising from the middle in an S. Its belly is the same path moved down, so that the pale side line runs along the whole body. Added: yellow saddles with dark borders that follow the coils and run out down the sides; wide eyes with round pupils under soft brows, forked tongue. Cut: belly plates, smile, nostrils, plates on the crown.",
               "snake", ["serpent", "cobra"], ["forest"], [("Meat", [spl("flesh", [(*p[:3], max(.02, p[3]*.62)) for p in P[7:]], "#c98a86")], .6), ("Skin_green", [*body, *sk, *edge, H("Cuts", [{k: v for k, v in x.items() if k != "mode"} for x in [*mouth, *nost, *plates]], mode="sub"), H("Head", ec)], .5), ("Skin_yellow_bands", [*belly, grp("plates", cuts(gr), mode="sub", blend=.006), *band, H("Chin", [*chin, *mouth])], .5), ("Skin_tongue", [H("Tongue", tongue)], .4), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_yellow_bands": FUR("skin"), "Skin_tongue": "skin", "Obsidian_eyes": "obsidian"}, size=.1)
    head_spot(AN+"snake", "c02", V(at)+rot(ro)@(V(0, .13, .33)*ln), .55*ln, .1, gaze(ro))


ALL = dict(oak_tree=oak_tree, popcorn=popcorn, cloud=cloud, cookie=cookie, cow=cow, goat=goat, duck=duck, snake=snake)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL): ALL[n]()
