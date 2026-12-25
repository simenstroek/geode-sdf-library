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
def oak_tree():
    BK, BK2, BD, G1, G2 = "#6b5039", "#7a5d44", "#4d3a2a", "#3f7230", "#528a38"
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
    cl = [((0.10, 5.05, .05), 1.02), ((1.02, 4.62, .42), .86), ((-.98, 4.70, .30), .90), ((.25, 4.62, -1.05), .88), ((.12, 4.45, 1.18), .84), ((-.85, 4.40, -.95), .74),
          ((1.90, 3.72, .72), .88), ((1.70, 3.98, -.62), .82), ((-1.95, 3.78, .45), .86), ((-1.72, 3.75, -.92), .80), ((1.05, 3.62, 1.62), .80), ((-.82, 3.55, 1.72), .86), ((.72, 3.80, -1.92), .82), ((-.62, 3.60, -1.92), .74),
          ((2.38, 2.88, .20), .70), ((-2.42, 2.82, .92), .72), ((1.62, 2.72, 1.42), .66), ((-1.42, 2.66, 1.62), .60), ((1.62, 2.78, -1.62), .72), ((-1.86, 2.78, -1.45), .66), ((.12, 2.98, 2.12), .58), ((-2.35, 2.98, -.38), .58)]
    lc = [curve(p, 8) for _, p in limbs]; allp = np.vstack([c[len(c)//4:] for c in lc])
    for i, (c, r) in enumerate(cl):
        c = V(*c); e = c-V(0, .10*r, 0); d = np.linalg.norm(allp[:, :3]-(e-V(0, .55, 0)), axis=1); q = allp[int(d.argmin())]; m = (q[:3]+e)/2+V(rng.uniform(-.06, .06), -.10, rng.uniform(-.06, .06))
        wood.append(spl(f"branch{i}", [(*q[:3], q[3]*.72), (*m, q[3]*.52), (*e, .035)], BK2 if i % 3 else BK, .04))
    # bark: long proud ridges between furrows that follow the trunk and run on into roots and limbs
    F = SDF(wood[:12])
    for i in range(11):
        a = 360/11*i+rng.uniform(-6, 6); y0, y1 = rng.uniform(.28, .5), rng.uniform(1.15, 1.6); pts = []
        for k in range(5):
            t = k/4; y = y0+(y1-y0)*t; b = math.radians(a+7*math.sin(3*t+i)); d = V(math.sin(b), 0, math.cos(b)); p = F.hits([V(0, y, 0)+d*3], [-d])[0][0]; pts.append((*(p+d*.012), .045*(.3, 1, 1.15, .9, .3)[k]))
        wood.append(spl(f"furrow{i}", pts, BD, .02, mode="sub"))
    d = unit(V(.35, 0, 1)); p = F.hits([V(0, 1.02, 0)+d*3], [-d])[0][0]; M = facing(d)
    wood += [grp("knot", [cyl("lip", [0, 0, 0], .115, .10, BK2, round=.5), cyl("eye", [0, .05, 0], .062, .08, BD, mode="sub", round=.3)], at=R(p), rotate=euler(M), blend=.03)]
    # ---- one leaf mass: a low domed core and pointed sprays that overlap like shingles, tips out and down; three unlike ones
    def spray(n, az, pol, l, w, c, dr=0, o=.80):
        """A flat pointed spray lying on the core at polar angle pol, its tip turned outward."""
        p, a = math.radians(pol), math.radians(az); u = V(math.sin(p)*math.sin(a), math.cos(p)*.66, math.sin(p)*math.cos(a)); out = V(math.sin(a), 0, math.cos(a))
        y = unit(out*math.cos(math.radians(pol*.75+dr))+V(0, -math.sin(math.radians(pol*.75+dr)), 0)); z = unit(unit(u*V(1, 2.2, 1))-y*(unit(u*V(1, 2.2, 1))@y)); M = np.column_stack([np.cross(y, z), y, z]); at = u*o
        return grp(n, [el("a", (0, l*.10, 0), (w, l, w*.42), c), el("b", (w*.34, -l*.04, -.01), (w*.50, l*.62, w*.36), c, rotate=[0, 0, -30]), el("c", (-w*.34, -l*.08, -.01), (w*.50, l*.62, w*.36), c, rotate=[0, 0, 32])], at=R(at), rotate=euler(M))
    def mass(v, c, c2):
        core = [el("core", (0, -.02, 0), (1.62, 1.02, 1.54), c)]
        if v == 0: return core+[turn("low", [spray("s", 0, 92, .66, .46, c, 8, .78), spray("t", 34, 74, .60, .42, c2, 0, .80)], 6), turn("top", [spray("s", 0, 42, .64, .46, c2, 0, .84)], 5, phase=20), spray("cap", 40, 12, .62, .46, c2, 0, .84)]
        if v == 1: return core+[el("side", (.42, .10, .18), (.95, .90, .90), c, blend=.1), turn("low", [spray("s", 0, 96, .74, .48, c, 0, .80), spray("t", 41, 78, .56, .40, c2, 10, .82)], 5), turn("top", [spray("s", 0, 48, .60, .44, c2, 4, .88)], 6, phase=9), spray("cap", 200, 16, .66, .44, c2, 0, .86)]
        return core+[el("side", (-.36, .08, -.30), (1.0, .86, .84), c, blend=.1), turn("low", [spray("s", 0, 88, .62, .44, c2, 14, .84), spray("t", 24, 104, .60, .42, c, 0, .74)], 7), turn("top", [spray("s", 0, 50, .70, .46, c2, 0, .86)], 5, phase=50), spray("cap", 310, 8, .60, .48, c2, 0, .84)]
    leaf = []
    for i, (c, r) in enumerate(cl):
        out = V(c[0], 0, c[2]); q = min(1, np.linalg.norm(out)/2.4); ax = unit(V(0, 1, 0)+out*(.24 if np.linalg.norm(out) > .3 else 0)); M = facing(ax) @ rot([0, rng.uniform(0, 360), 0])
        leaf.append(grp(f"mass{i}", mass(i % 3, G1, G2), at=R(c), rotate=euler(M), size=round(r, 3)))
    plain("oak_tree", "Mass: stout flared trunk with spreading roots; five strong limbs fork into branches, each carrying one leaf mass. Crown: 22 leaf masses of three unlike kinds, a low domed core with flat pointed sprays laid over it like shingles, turned and sized differently, with gaps where the branches show. Repeats: the sprays round each mass. Cut: bark furrows, knot.", [L("Wood", [*wood, box("ground", [0, -2, 0], [9, 4, 9], BD, mode="sub")], .9), L("Leaf", leaf, .8)])


# ================================================================ cloud (metres)
def cloud():
    W = "#f7f9fb"; rng = np.random.default_rng(5); out = []
    big = [((-.02, .27, .0), .245), ((.06, .43, -.01), .175), ((-.245, .215, .035), .185), ((.255, .215, -.03), .200), ((.44, .135, .01), .125), ((-.44, .125, -.01), .115), ((.08, .165, .165), .165), ((-.10, .18, -.165), .165), ((-.13, .37, .02), .135), ((.19, .175, -.18), .135), ((-.27, .14, .16), .115)]
    for i, (c, r) in enumerate(big): out.append(ball(f"big{i}", R(c), 2*r, W, blend=.035 if i else 0))
    C = [V(*c) for c, _ in big]; Q = [r for _, r in big]
    pts = []; g = np.random.default_rng(3)
    for lo, hi, tries, gap in ((.46, .58, 60, .74), (.32, .44, 160, .74), (.20, .29, 260, .80)):
        # billows packed over the masses, the large first, the smaller ones in the creases left between them; each sits deep, so that only its brow swells out
        for i, (c, r) in enumerate(zip(C, Q)):
            for _ in range(tries):
                v = unit(g.normal(size=3)); q = r*g.uniform(lo, hi); p = c+v*(r-q*.42)
                if v[1] < -.30 or p[1] < q*.62: continue
                if min(np.linalg.norm(p-a)-b for j, (a, b) in enumerate(zip(C, Q)) if j != i) < -.10*q: continue
                if any(np.linalg.norm(p-a) < (q+b)*gap for a, b in pts): continue
                pts.append((p, q))
    for j, (p, q) in enumerate(pts): out.append(ball(f"billow{j}", R(p), R([2*q*g.uniform(.98, 1.14), 2*q*g.uniform(.84, .96), 2*q]), W, blend=round(.006+q*.16, 4), rotate=[0, float(g.uniform(0, 180)), 0]))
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
    red = grp("stripes", [lathe("skin", [0, H/2, 0], [[rb+.045, -H/2+.02], [rt+.045, H/2-.02]], RED), {**sector("wedge", 9, RED), "repeat": rad(10, 0), "mode": "intersect"}, lathe("hollow", [0, H/2+.6, 0], [[rb-.10, -H/2-.3], [rt+.02, H/2]], RED, mode="sub")])
    ring_ = [(math.sin(a)*(rt+.18), H-.05, math.cos(a)*(rt+.18), .36) for a in np.linspace(0, 2*math.pi*(1+1/24), 26)]
    rim = [spl("rolled_rim", ring_, WH), cyl("foot_roll", [0, .12, 0], rb+.07, .24, WH, round=.4)]
    rim[1] = grp("foot_roll", [rim[1], cyl("in", [0, .1, 0], rb-.28, 1, IN, mode="sub")])
    sm = V(0, H/2, -r(H/2)); seam = grp("overlap", [box("flap", [0, 0, 0], [.9, H-.7, .16], WH, round=.2), box("edge", [.47, 0, .0], [.05, H, .3], "#d5cdbb", mode="sub")], at=R(sm+V(0, 0, .02)), rotate=[-sl, 0, 0])
    # ---- three unlike burst kernels: a small tan hull in the fold, unlike puffs folded round it with deep creases
    def k0(c, d): return [el("heart", (0, 0, 0), (1.5, 1.2, 1.4), c), el("wing_a", (.72, .22, .10), (1.35, 1.05, 1.15), c, rotate=[0, 20, 24], blend=.12), el("lobe_a", (1.05, .62, -.25), (.80, .74, .84), c, blend=.10), el("wing_b", (-.62, .34, .38), (1.25, .95, 1.30), d, rotate=[15, 0, -30], blend=.10), el("lobe_b", (-1.12, .12, -.12), (.86, .78, .72), c, blend=.10), el("back", (.02, .42, -.72), (1.20, 1.10, .92), c, rotate=[-25, 0, 8], blend=.10), el("crest", (.06, .82, -.10), (.72, .62, .92), d, rotate=[0, 35, 0], blend=.08), el("hull", (.14, .16, .74), (.62, .44, .40), HU, rotate=[0, 0, 30], blend=.05)]
    def k1(c, d): return [el("heart", (0, 0, 0), (1.3, 1.3, 1.2), c), el("cap", (.12, .72, .05), (1.72, .95, 1.45), c, rotate=[8, 0, -14], blend=.10), el("lip", (-.70, .42, .35), (.92, .80, .95), d, blend=.09), el("curl", (.88, .60, .38), (.78, .92, .72), c, rotate=[0, 0, 35], blend=.08), el("knob", (.20, 1.12, -.30), (.88, .70, .80), d, blend=.09), el("skirt", (-.18, -.30, -.52), (1.15, .85, .88), c, blend=.09), el("hull", (.24, .02, .62), (.72, .46, .36), HU, rotate=[20, 0, -18], blend=.05)]
    def k2(c, d): return [el("heart", (0, 0, 0), (1.1, 1.1, 1.1), c), el("petal_a", (.58, .45, .28), (1.05, 1.30, .78), c, rotate=[0, 30, -38], blend=.09), el("petal_b", (-.55, .52, .24), (1.02, 1.22, .82), d, rotate=[0, -35, 34], blend=.09), el("petal_c", (.05, .48, -.62), (1.42, .98, .80), c, rotate=[-20, 0, 0], blend=.09), el("tip_a", (1.02, .92, .16), (.66, .58, .70), d, blend=.08), el("tip_b", (-.98, .98, -.05), (.72, .66, .62), c, blend=.08), el("under", (0, -.42, .30), (.95, .60, .85), c, blend=.08), el("hull", (.02, .34, .42), (.50, .56, .50), HU, blend=.04)]
    K = (k0, k1, k2); rng = random.Random(4); n_ = [0]
    dome = lambda q: H-1.0+6.2*max(0, 1-(q/8.2)**2)**.85
    def kern(q, az, s, lift=0, tilt=None):
        i = n_[0]; n_[0] += 1; a = math.radians(az); y = dome(q)+lift; sl_ = (dome(q+.1)-dome(q-.1))/.2; up = unit(V(-sl_*math.sin(a), 1, -sl_*math.cos(a))); M = facing(up) @ rot([rng.uniform(-38, 38), rng.uniform(0, 360), rng.uniform(-38, 38)])
        return grp(f"kernel{i}", K[i % 3](*((P1, P2) if i % 4 else (P2, P1))), at=R([q*math.sin(a), y, q*math.cos(a)]), rotate=euler(M), size=round(s, 3))
    heap = [lathe("bed", [0, H-1.2, 0], [[7.0, -1.6], [7.25, .2], [6.6, 1.8], [4.6, 3.9], [2.4, 5.0], [.0, 5.5]], P2)]
    heap += [turn("edge", [kern(6.95, 0, 1.05, .25), kern(6.75, 25, 1.18, .5), kern(7.15, 49, .98, .0)], 5), turn("low", [kern(5.5, 0, 1.15, .1), kern(5.7, 31, 1.05, .35), kern(5.2, 62, 1.22, .0)], 4, phase=17), turn("mid", [kern(3.9, 0, 1.12, .15), kern(3.6, 41, 1.24, .3), kern(4.1, 82, 1.05, 0)], 3, phase=40)]
    heap += [kern(1.9, 20, 1.25, .2), kern(2.2, 95, 1.1, .1), kern(2.0, 165, 1.2, .3), kern(2.1, 240, 1.05, .0), kern(2.3, 305, 1.2, .25), kern(.3, 50, 1.2, .85), kern(6.6, 118, 1.15, 1.1), kern(5.0, 285, 1.2, 1.15), kern(7.55, 20, .95, .45), kern(7.6, 205, 1.0, .35)]
    plain("popcorn", "Mass: a flared paper bucket as one hollow cone, ten red stripes as proud sectors of its own wall, a rolled rim, a rolled foot and the glued overlap down the back. Heap: three unlike burst kernels, each unlike puffs folded round a small tan hull with creases between, repeated in rings of odd phase and turned every way, some hanging over the rim.", [cm("Cardboard", [*cup, red, *rim, seam], .7), cm("Food_popcorn", heap, .85)])


# ================================================================ cookie (cm)
def cookie():
    D1, D2, ED, CR, CH, CH2 = "#d79a4e", "#c98a40", "#b06f2c", "#a8692b", "#4a2a1a", "#3b2014"
    rng = random.Random(8); R0 = lambda a: 4.32+.13*math.sin(2*a+.6)+.09*math.sin(3*a+2)+.06*math.sin(5*a)
    top = lambda x, z: .62+.52*max(0, 1-(math.hypot(x, z)/4.5)**2)**.6
    body = [S("cylinder", "slab", [0, .42, 0], [8.0, .84, 7.9], CR, round=.5)]
    N = 17
    for i in range(N):      # browned edge: unlike lobes run into each other
        a = 2*math.pi*(i+rng.uniform(-.22, .22))/N; q = R0(a)-.72; w = rng.uniform(1.5, 2.3); body.append(el(f"edge{i}", (q*math.sin(a), .47+rng.uniform(-.04, .05), q*math.cos(a)), (w, rng.uniform(.92, 1.08), 1.5), ED if i % 3 else D2, rotate=[0, math.degrees(a), 0], blend=.28))
    plates = [(-.3, .2, 2.7, 2.1, 20), (1.7, .9, 2.2, 1.7, -35), (-1.9, 1.3, 2.2, 1.6, 40), (.3, 2.1, 2.4, 1.4, 8), (1.5, -1.1, 2.3, 1.8, 30), (-.6, -1.6, 2.2, 1.7, -20), (-2.4, -.5, 1.9, 2.3, 12), (2.95, -.2, 1.5, 2.2, 5), (-1.9, -2.2, 2.0, 1.5, 35), (.6, -2.9, 2.5, 1.3, -6), (2.5, -2.1, 1.7, 1.5, 48), (2.4, 2.3, 1.8, 1.4, -42), (.9, 3.3, 2.0, 1.0, -14), (-1.2, 3.0, 1.9, 1.2, 18), (-3.1, 1.2, 1.2, 1.7, 14), (-3.2, -1.4, 1.1, 1.4, -20), (.75, -.15, 1.2, 1.0, 60)]
    for i, (x, z, a, b, t) in enumerate(plates):     # the risen top, broken into unlike plates: the cracks are what is left between them
        h = rng.uniform(-.05, .10); body.append(S("sphere", f"plate{i}", R([x, top(x, z)-.27+h, z]), R([a*1.08, .78, b*1.08]), D1 if i % 3 else "#dda458", rotate=[rng.uniform(-6, 6), t, rng.uniform(-6, 6)], blend=.07))
        if i % 2 == 0: u = rng.uniform(0, 6.3); body.append(el(f"swell{i}", (x+a*.22*math.sin(u), top(x, z)-.16+h, z+b*.22*math.cos(u)), (a*.55, .62, b*.6), D1, rotate=[0, t+30, 0], blend=.16))
    F = SDF(body); hit = lambda x, z: F.hits([(x, 2.6, z)], [(0, -1, 0)])[0][0]
    for i in range(16):     # crumbs and small holes
        a, q = i*2.4+.3, rng.uniform(1.2, 4.2); p = hit(q*math.sin(a), q*math.cos(a)); s = rng.uniform(.16, .34)
        body.append(el(f"crumb{i}", p-V(0, s*.12, 0), (s*1.3, s*.8, s), (D1, D2, ED)[i % 3], rotate=[10, i*50, 0], blend=.04) if i % 3 else sub(el(f"pit{i}", p+V(0, .03, 0), (s*1.5, s*.9, s), CR, rotate=[0, i*50, 0]), blend=.05))
    body.append(box("table", [0, -2, 0], [20, 4, 20], ED, mode="sub"))
    chips = []; F = SDF(body[:-1])
    for i, (x, z, s, up, t) in enumerate(((-1.35, 2.15, .98, .10, 15), (1.95, 2.0, .86, .02, 50), (.35, .55, 1.12, .16, 80), (2.15, -.1, .92, .05, 20), (-1.55, .0, 1.05, .06, 120), (-3.0, -.3, .74, .0, 60), (.55, -1.75, 1.0, .12, 35), (2.6, -1.75, .80, .02, 95), (-1.35, -2.7, .92, .10, 10), (.6, 3.35, .66, -.02, 70), (3.55, 1.0, .64, .0, 25), (-2.7, 2.35, .60, -.03, 40), (1.1, -3.45, .58, .02, 5))):
        p = hit(x, z); k = [ball("drop", [0, 0, 0], [s, s*.74, s*.84], CH), el("peak", (s*.10, s*.24, 0), (s*.46, s*.46, s*.42), CH, blend=s*.24)] if i % 3 else [box("chunk", [0, 0, 0], [s*.98, s*.62, s*.76], CH2, round=.42), box("bite", [s*.5, s*.34, s*.1], [s*.5, s*.3, s*.9], CH, rotate=[0, 25, 24], mode="sub", blend=.05)]
        n = F.normal(np.array([p]))[0] if hasattr(F, "normal") else V(0, 1, 0); chips.append(grp(f"chip{i}", k, at=R(p+V(0, up*s-.02, 0)), rotate=euler(facing(unit(V(n[0]*.5, 1, n[2]*.5))) @ rot([rng.uniform(-9, 9), t, rng.uniform(-9, 9)]))))
        body.insert(-1, sub(el(f"nest{i}", (p[0], p[1]+.10, p[2]), (s*1.22, .34, s*1.10), CR, rotate=[0, t, 0]), blend=.10))
    plain("cookie", "Mass: a flat-bottomed round of dough with an uneven browned edge of lobes run together. Its risen top is broken into unlike plates, so that the cracks are the gaps left between them. Cut: a shallow nest round each chip, small holes. Added: thirteen chocolate chips of different size, some drops with a peak, some chunks, sunken and proud; crumbs.", [cm("Bread", body, .9), cm("Chocolate_chips", chips, .45)])


ALL = dict(oak_tree=oak_tree, popcorn=popcorn, cloud=cloud, cookie=cookie)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL): ALL[n]()
