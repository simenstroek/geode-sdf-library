"""SH06: Celtic architecture from the reference sheets (carved stone, timber doors and posts).
Usage: python tools/designs/sh06.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from ar01 import spl, M, tags, R, wall_ends
from ar03 import courses, spiral, path, STONES, ST_D
from ce04 import ext, seg
from he03 import weave

C, CL, CD, FL, MOSS = "#918f86", "#a3a095", "#77756d", "#6c6a62", "#707a40"
CW, CWL, CWD = "#7a4a2c", "#9c673d", "#4a2f20"
CEL = {"setting": ["home", "town", "castle"]}
STONE = {"material": "stone", "finish": ["carved"], "condition": ["weathered"]}
TYPES, FUN = {}, {}
def design(p):
    def f(fn): TYPES[fn.__name__] = "celtic/architecture/"+p; FUN[fn.__name__] = fn; return fn
    return f
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
def r4(v): return round(float(v), 4)


def chips(n, cx, cy, cz, sx, sy, sz, k, seed, s=.05, c=CD, faces=2):
    """Bites on the edges of a block and a few shallow facets on its front and back."""
    r = random.Random(seed); out = []
    for i in range(k):
        p = [cx+r.choice((-1, 1))*sx/2, cy+r.choice((-1, 1))*sy/2, cz+r.choice((-1, 1))*sz/2]
        ax = r.randrange(3); p[ax] = [cx, cy, cz][ax]+r.uniform(-.42, .42)*[sx, sy, sz][ax]
        d = s*r.uniform(.55, 1.25)
        out.append(box(f"{n}{i}", R(p), R([d, d*r.uniform(.8, 1.6), d]), c, mode="sub", rotate=[r4(r.uniform(25, 65)), r4(r.uniform(25, 65)), r4(r.uniform(25, 65))]))
    return out
def facets(n, pts, size, seed, c=C):
    """Big flat slivers off a face: thin boxes barely dipping in, tilted."""
    r = random.Random(seed)
    return [box(f"{n}{i}", R([x+nx*size*.11, y+ny*size*.11, z+nz*size*.11]), R([size*r.uniform(.8, 1.4), size*r.uniform(.6, 1.1), size*r.uniform(.8, 1.4)] if False else [size if not nx else size*.25, size*.7 if not ny else size*.25, size if not nz else size*.25]),
                c, mode="sub", rotate=[r4(r.uniform(-9, 9)), r4(r.uniform(-9, 9)), r4(r.uniform(-30, 30))]) for i, (x, y, z, nx, ny, nz) in enumerate(pts)]
def moss(spots, seed=1):
    """Low ragged cushions: a few small blended lumps on each spot."""
    r = random.Random(seed); out = []
    for i, (x, y, z, a, b, c) in enumerate(spots):
        dims = [a, b, c]; thin = dims.index(min(dims))
        base = max(.022, min(max(dims)*.32, .06))
        for k in range(6):
            p = [x, y, z]; q = [base*r.uniform(.5, 1.15) for _ in range(3)]; q[thin] = max(.016, min(dims[thin], .035)*r.uniform(.6, .9))
            for ax in range(3):
                if ax != thin: p[ax] += r.uniform(-.38, .38)*dims[ax]
            out.append(ball(f"m{i}_{k}", R(p), R(q), r.choice((MOSS, "#656b3c", "#7c8250")), blend=.008))
    return L("Moss", out, 1.0)
def raised(n, strands, floor, top, c=CL, q=(0, 0), sink=.004):
    """Flat-topped bands standing on a sunk floor facing +z. strands: [[(x, y, r), ...]]; clipped at z = top."""
    kids = [spl(f"{n}{i}", [(x, y, floor+sink, r) for x, y, r in p], c) for i, p in enumerate(strands)]
    xs = [p[0] for s in strands for p in s]; ys = [p[1] for s in strands for p in s]
    kids.append(box("top", R([(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, top-.1]), R([max(xs)-min(xs)+.2, max(ys)-min(ys)+.2, .2]), c, mode="intersect"))
    return grp(n, kids)
def sp(cx, cy, r0, turns, a0, hand, t, lead=(), t1=None, per=14, core=.14):
    p = spiral(cx, cy, r0, r0*core, turns, a0, hand, per); n = len(p)-1; t1 = t1 or t*.85
    return [*[(x, y, t) for x, y in lead], *[(x, y, t+(t1-t)*i/n) for i, (x, y) in enumerate(p)]]
def circle(cx, cy, r, t, n=36): return [(cx+r*cos(360*i/n), cy+r*sin(360*i/n), t) for i in range(n+1)]
def line(a, b, t, n=5): return [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, t) for i in range(n+1)]


def plait(n, NI, NJ, d, cx, cy, floor, dep=.030, dark=CD, light=CL, wd=None, turn=False):
    """Broad flat ribbons, each unbroken, over and under in turn (ce04's construction). NI x NJ half-cells of size d on a floor facing +z."""
    x0, y0 = -NI*d/2, -NJ*d/2; seen, loops = set(), []
    for si in range(1, NI, 2):
        if (si, 0) in seen: continue
        i, j, di, dj, pa = si, 0, 1, 1, []
        while True:
            pa.append((i, j)); seen.add((i, j))
            if (i == 0 and di < 0) or (i == NI and di > 0): di = -di
            if (j == 0 and dj < 0) or (j == NJ and dj > 0): dj = -dj
            i, j = i+di, j+dj
            if (i, j) == (si, 0) and len(pa) > 2: break
        loops.append(pa)
    wd = wd or d*.60; th = dep*.55
    hi, lo, mid = floor+dep*.75, floor+dep*.12, floor+dep*.44
    pos = lambda i, j: np.array([x0+i*d, y0+j*d])
    edge = lambda i, j: i in (0, NI) or j in (0, NJ)
    out = []
    for li, pa in enumerate(loops):
        m_ = len(pa); pts = []
        def level(k):
            i, j = pa[k % m_]; pi, pj = pa[(k-1) % m_]
            return hi if ((i-pi)*(j-pj) > 0) == (i % 2 == 0) else lo
        for k in range(m_):
            i, j = pa[k]
            if not edge(i, j): pts.append((*pos(i, j), level(k))); continue
            a, b, m = pos(*pa[k-1]), pos(*pa[(k+1) % m_]), pos(i, j)
            za = level(k-1) if not edge(*pa[k-1]) else mid
            zb = level(k+1) if not edge(*pa[(k+1) % m_]) else mid
            p0, p1 = (a+m)/2, (b+m)/2
            for u in np.linspace(0, 1, 4):
                p = (1-u)**2*p0+2*u*(1-u)*(m+(m-(p0+p1)/2)*.25)+u*u*p1
                pts.append((*p, (za+zb)/2))
        for k, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
            if np.linalg.norm(np.array(p[:2])-q[:2]) < 1e-4: continue
            out.append(seg(f"r{li}_{k}", p, q, r4(wd), r4(th), dark, over=r4(wd*.30)))
            out.append(seg(f"f{li}_{k}", np.add(p, (0, 0, dep*.16)), np.add(q, (0, 0, dep*.16)), r4(wd*.64), r4(th), light, over=r4(wd*.34)))
    return grp(n, out, at=[cx, cy, 0], **({"rotate": [0, 0, 90]} if turn else {}))


# ================================================================ PART 1
@design("carvings/frieze_spiral")
def frieze_spiral():
    D, zf, fl = .24, .12, .075
    slab = [box("block", [0, .22, 0], [1.60, .44, D], C, round=.02),
            S("cylinder", "crest", [0, .36, 0], [.90, D, .40], C, axis="z", blend=.07),
            box("foot", [0, -.5, 0], [2, 1, 1], C, mode="sub"),
            grp("field", [box("f", [0, .22, zf], [1.48, .33, 2*(zf-fl)], FL), S("cylinder", "fc", [0, .32, zf], [.56, 2*(zf-fl), .36], FL, axis="z", blend=.04)], mode="sub"),
            grp("field_back", [box("f", [0, .22, -zf], [1.40, .28, .04], FL, round=.02)], mode="sub"),
            *chips("c", 0, .22, 0, 1.60, .44, D, 12, 3, .045), *facets("fc", [(-.5, .44, 0, 0, 1, 0), (.62, .44, .02, 0, 1, 0)], .3, 4)]
    r = .026
    half = [sp(-.535, .220, .142, 1.75, 90, 1, r, lead=[(-.345, .220), (-.385, .300), (-.455, .352)]),
            [(x, y, r*.9) for x, y in ((-.345, .220), (-.270, .345), (-.150, .440), (0, .468))],
            [(x, y, r*.9) for x, y in ((-.345, .220), (-.270, .115), (-.150, .078), (0, .072))],
            [(x, y, r*.6) for x, y in ((-.715, .345), (-.65, .378), (-.55, .383), (-.45, .375), (-.34, .34), (-.285, .39))],
            [(x, y, r*.6) for x, y in ((-.72, .10), (-.65, .068), (-.55, .060), (-.45, .068), (-.34, .10), (-.285, .068))]]
    mirrored = [[(-x, y, t) for x, y, t in p] for p in half]
    tri = [sp(0, .355, .072, 1.6, -90, 1, .019), sp(-.082, .215, .072, 1.6, 30, 1, .019), sp(.082, .215, .072, 1.6, 150, 1, .019)]
    carve = [raised("spirals", half+mirrored+tri, fl, zf-.008),
             grp("buds", [ball("b", [.71, .22, fl], [.04, .09, .06], CL)], mirror="x"), ball("mid", [0, .262, fl], [.05, .05, .055], CL)]
    return ("Mass: one long stone with a swelling crest, flat square ends. Cut: a sunk field following the crest, chipped edges. Left standing: two big spirals joined by sweeps to a triskele of three small spirals in the middle. Repeats end to end at 1.6 m.",
            tags("frieze", ["spiral frieze", "carved stone", "stone carving", "triskele stone", "relief"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", slab+carve, .92), moss([(-.74, .012, .11, .13, .05, .05), (.63, .015, .11, .09, .04, .045), (.30, .452, .0, .12, .025, .14)])])


@design("carvings/frieze_interlace")
def frieze_interlace():
    W, H, D, fl = 1.60, .46, .24, .078
    slab = [box("block", [0, H/2, 0], [W, H, D], C, round=.02),
            box("field", [0, H/2, D/2], [1.46, .34, 2*(D/2-fl)], FL, mode="sub"),
            box("field_back", [0, H/2, -D/2], [1.42, .30, .04], FL, mode="sub", round=.02),
            *chips("c", 0, H/2, 0, W, H, D, 14, 7, .045), *facets("fc", [(-.4, H, .0, 0, 1, 0), (.55, H, -.02, 0, 1, 0)], .3, 4)]
    rim = [box("fr_t", [0, H/2+.155, fl+.016], [1.45, .022, .036], CL, bevel=.006), box("fr_b", [0, H/2-.155, fl+.016], [1.45, .022, .036], CL, bevel=.006),
           box("fr_s", [.713, H/2, fl+.016], [.024, .32, .036], CL, bevel=.006, mirror="x")]
    return ("Mass: one long stone block with flat square ends. Cut: a sunk field, chips on the arrises. Left standing: a thin fillet round the field and a plait of broad ribbons, each unbroken, over and under in turn. Repeats end to end.",
            tags("frieze", ["interlace frieze", "knotwork stone", "carved stone", "celtic knot", "relief"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", slab+rim+[plait("knot", 20, 4, .069, 0, H/2, fl, dep=.046, wd=.045)], .92), moss([(-.66, .012, .115, .14, .05, .045), (.70, .014, .11, .08, .045, .045), (-.2, .458, -.02, .16, .022, .12)])])


@design("brackets/bracket_scroll")
def bracket_scroll():
    prof = [(.05, .12), (.12, .17), (.22, .165), (.30, .18), (.38, .23), (.46, .31), (.54, .385), (.62, .42), (.69, .415), (.74, .39), (.76, .38)]
    f = lambda y: float(np.interp(y, [p[0] for p in prof], [p[1] for p in prof]))
    body = grp("body", [ext("s", prof, C, axis="x"), box("clip", [0, .40, .30], [.40, .74, .60], C, mode="intersect")])
    stone = [box("back", [0, .39, .035], [.50, .78, .07], C, round=.008), body,
             box("neck", [0, .765, .225], [.50, .045, .45], C, round=.008), box("abacus", [0, .84, .26], [.58, .12, .52], CL, round=.015),
             cyl("roll", [0, .13, .175], .105, .46, C, axis="x", round=.012),
             box("roll_g", [.085, .13, .175], [.026, .3, .3], CD, mode="seam", blend=.016, mirror="x"), box("roll_g2", [.175, .13, .175], [.016, .3, .3], CD, mode="seam", blend=.014, mirror="x"),
             *chips("c", 0, .84, .26, .58, .12, .52, 7, 5, .04), *chips("d", 0, .39, .035, .50, .78, .07, 5, 6, .03)]
    carve = []
    onf = lambda x, y, r: (x, y, f(y)+.001, r)
    def on(n, pts, c=CL): return spl(n, [onf(x, y, r) for x, y, r in pts], c)
    for x in (.0, .183):
        carve.append({**on(f"rib{int(x*100)}", [(x, y, .016) for y in np.linspace(.21, .72, 12)]), **({"mirror": "x"} if x else {})})
    carve += [{**on("sp_hi", sp(.092, .625, .072, 1.7, -90, 1, .0145)), "mirror": "x"},
              {**on("sp_mid", sp(.092, .44, .058, 1.5, 100, -1, .0125, lead=[(.04, .56), (.035, .50)])), "mirror": "x"},
              {**on("leaf", [(.152, .34, .008), (.12, .37, .013), (.06, .34, .013), (.045, .27, .010), (.06, .23, .008)]), "mirror": "x"},
              {**on("leaf2", [(.155, .22, .008), (.152, .29, .012), (.11, .30, .010), (.095, .27, .008)]), "mirror": "x"}]
    # the sides: a big scroll on the bulge and a small one on the end of the roll
    def side(n, cz, cy, r0, hand, a0, t, x, lead=()):
        return spl(n, [(x, v, u, rr) for u, v, rr in sp(cz, cy, r0, 1.8, a0, hand, t, lead=lead)], CL, mirror="x")
    carve += [side("side_hi", .24, .60, .115, 1, -90, .017, .200), side("side_roll", .175, .13, .072, -1, 90, .012, .232)]
    return ("Mass: a back slab, an S-shaped console ending below in a ribbed roll, a neck and a square abacus on top. Cut: roll grooves, chips. Raised: ribs following the curve, paired spirals and leaves down the front, a scroll on each side and roll end. Mirror x.",
            tags("bracket", ["corbel", "scroll bracket", "stone bracket", "console", "spiral bracket"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", [grp("all", stone+carve, at=[0, 0, -.26])], .92), moss([(.18, .018, -.13, .10, .05, .10), (-.19, .895, .21, .11, .025, .09)])])


@design("carvings/panel_triskele")
def panel_triskele():
    W, D, fl, cy = 1.02, .18, .045, .51
    slab = [box("block", [0, cy, 0], [W, W, D], C, round=.018),
            box("field", [0, cy, D/2], [.91, .91, 2*(D/2-fl)], FL, mode="sub"),
            *chips("c", 0, cy, 0, W, W, D, 16, 9, .055), *facets("fc", [(-.3, W+.001, 0, 0, 1, 0), (-.51, .7, 0, -1, 0, 0)], .26, 4)]
    zf = D/2-.008
    ring = [circle(0, cy, .418, .027, 48)]
    arms = []
    for i in range(3):
        th = 90+120*i; Cx, Cy = .212*cos(th), cy+.212*sin(th)
        arms.append(sp(Cx, Cy, .148, 2.0, th+215, 1, .031, lead=[(0, cy), (.052*cos(th+255), cy+.052*sin(th+255))], t1=.025))
        a = th+60
        arms.append(sp(.318*cos(a), cy+.318*sin(a), .074, 1.6, a+180, -1, .022))
    tri = []
    for sx in (1, -1):
        for sy in (1, -1):
            a, b, c = (sx*.425, cy+sy*.425), (sx*.245, cy+sy*.425), (sx*.425, cy+sy*.245)
            tri += [line(a, b, .020), line(b, c, .020), line(c, a, .020)]
    carve = [raised("ring", ring, fl, zf), raised("arms", arms, fl, zf), raised("corners", tri, fl, zf-.004), ball("hub", [0, cy, fl+.006], [.085, .085, .075], CL)]
    return ("Mass: a square slab with chipped edges. Cut: a sunk square field. Left standing: a broad ring, a triskele of three great spirals flowing out of one centre, three small spirals between them, a triangle in each corner.",
            tags("panel", ["triskele", "triple spiral", "spiral stone", "carved panel", "celtic symbol"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", slab+carve, .92), moss([(-.44, .016, .082, .14, .055, .04), (.47, .02, .08, .09, .06, .045), (.2, 1.016, 0, .14, .022, .10)])])


@design("doors/lintel_beast")
def lintel_beast():
    D, fl, cy = .30, .095, .60
    slab = [box("block", [0, cy, 0], [1.80, .60, D], C, round=.02),
            box("field", [0, cy, D/2], [1.62, .43, 2*(D/2-fl)], FL, mode="sub"),
            box("foot", [.74, .157, 0], [.31, .312, D-.012], C, round=.025, mirror="x"),
            box("joint", [.74, .31, 0], [.4, .022, .4], CD, mode="seam", blend=.016, mirror="x"),
            *chips("c", 0, cy, 0, 1.80, .60, D, 12, 13, .05), *chips("l", -.74, .157, 0, .31, .312, D-.012, 5, 14, .045), *chips("r", .74, .157, 0, .31, .312, D-.012, 5, 15, .045)]
    r = .029; zf = D/2
    rim = [box("fr_t", [0, cy+.196, fl+.018], [1.61, .024, .04], CL, bevel=.006), box("fr_b", [0, cy-.196, fl+.018], [1.61, .024, .04], CL, bevel=.006),
           box("fr_s", [.792, cy, fl+.018], [.026, .41, .04], CL, bevel=.006, mirror="x")]
    wave = lambda s: [(x, cy+s*.112*math.sin(math.pi*(x+.48)/.32), r) for x in np.linspace(-.52, .52, 45)]
    A, B = wave(1), wave(-1)
    B = [(x, y, t) for x, y, t in B]
    rings = [[(x0+.10*cos(a), cy+.145*sin(a), r*.74) for a in np.linspace(0, 360, 33)] for x0 in (-.16, .16)]
    put = lambda u, v, h: (u, v, fl+h)
    body = weave("b", [A, B, *rings], put, CL, amp=.55, lift=.30, step=.026)
    heads = []
    for s, nm in ((-1, "hl"), (1, "hr")):
        k = 1.0
        P = lambda u, v, t: (s*(.575+u), cy+v, t)
        # head turned outwards: a big round skull, open curling jaws with a tongue, an eye and a lappet
        jaws = [[P(*q) for q in ((-.01, .055, .050), (.07, .122, .040), (.150, .120, .030), (.180, .070, .024), (.148, .048, .018))],
                [P(*q) for q in ((-.01, -.055, .044), (.07, -.128, .034), (.150, -.126, .026), (.182, -.080, .021), (.150, -.058, .016))],
                [P(*q) for q in ((.05, .0, .018), (.115, .012, .016), (.16, -.012, .012))],
                [P(*q) for q in ((-.03, .07, .024), (-.09, .15, .022), (-.035, .178, .017), (.01, .155, .013))]]
        heads.append(grp(nm, [raised(nm+"jaws", jaws, fl, fl+.056),
                              cyl("skull", [s*.575, cy, fl+.025], .098, .065, CL, axis="z", round=.3),
                              cyl("socket", [s*.600, cy+.022, fl+.062], .040, .035, CD, axis="z", mode="sub"), ball("eye", [s*.600, cy+.022, fl+.048], [.048, .048, .044], CL)]))
    return ("Mass: a deep lintel block on two short square feet. Cut: a sunk field, joints over the feet, chips. Left standing: a fillet, two beast bodies waving through two rings and passing over and under, two beast heads with open curling jaws looking outwards.",
            tags("lintel", ["beast lintel", "interlace lintel", "door lintel", "carved lintel", "celtic beasts"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", slab+rim+body+heads, .92), moss([(-.80, .012, .13, .12, .04, .05), (.68, .012, .13, .09, .04, .05), (.45, .898, -.02, .2, .022, .13), (-.6, .315, .143, .10, .035, .03)])])


@design("carvings/cornice_scroll")
def cornice_scroll():
    W, fl = 1.50, .055
    def slab(n, y0, y1, zfront, c=C, bev=.012): return box(n, [0, (y0+y1)/2, (zfront-.16)/2], [W, y1-y0, zfront+.16], c, bevel=bev)
    stone = [slab("base", 0, .06, .135, CL), slab("frieze", .05, .35, .105), slab("f1", .34, .395, .145, CL), slab("f2", .385, .44, .185), slab("cap", .43, .575, .235, CL, .022),
             box("field", [0, .202, .11], [W+.1, .25, 2*(.11-fl)], FL, mode="sub")]
    r = random.Random(2)
    stone += [box(f"chip{i}", [x, y, z], [s, s*1.3, s], CD, mode="sub", rotate=[r.uniform(25, 65), r.uniform(25, 65), r.uniform(25, 65)]) for i, (x, y, z, s) in enumerate(
        ((-.45, .575, .235, .055), (.30, .43, .235, .04), (.62, .575, .23, .035), (-.62, 0, .135, .05), (.12, 0, .135, .035), (.5, .575, -.16, .06), (-.2, .575, -.16, .045)))]
    strands = []
    for i in range(6):
        x = -.625+.25*i
        strands.append(sp(x+.01, .202, .100, 1.75, 165, -1, .0175, lead=[(x-.150, .100), (x-.115, .115), (x-.092, .165)], t1=.013))
        strands.append([(x+.03, .092, .010), (x+.085, .112, .012), (x+.11, .155, .010)])
        strands.append([(x+.07, .318, .012), (x+.108, .292, .011), (x+.125, .245, .009)])
    carve = grp("scrolls", [raised("s", strands, fl, .100), box("ends", [0, .2, 0], [W, .6, .6], CL, mode="intersect")])
    return ("Mass: a stepped cornice, a deep cap over two fillets, a frieze band and a base fillet, all cut straight through at flat ends. Cut: the sunk band, chips. Raised: a running row of six scrolls, each flowing into the next. Repeats at 1.5 m.",
            tags("cornice", ["scroll cornice", "stone moulding", "carved ledge", "wall cornice", "spiral moulding"], "wall", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone+[carve], .92), moss([(-.55, .578, .05, .2, .022, .16), (.35, .578, -.06, .14, .02, .12), (.66, .012, .115, .1, .035, .05)])])


@design("roofs/gable_stone")
def gable_stone():
    ax, ay, ex, ey = 0, .98, .90, .20
    ang = math.degrees(math.atan2(ay-ey, ex)); ln = math.hypot(ex, ay-ey)
    nx, ny = sin(ang), cos(ang)                           # outward normal of the right slope
    def rake(n, off, w, d, c, l=ln, over=.02, bev=.012):
        mx, my = ex/2-nx*off, (ay+ey)/2-ny*off
        return grp(n, [box("bar", R([mx, my, 0]), R([l+.5, w, d]), c, rotate=[0, 0, -ang], bevel=bev),
                       box("half", [1.0, .6, 0], [2.0, 3, 1], c, mode="intersect"), box("upfrom", [0, ey-.10+1.5, 0], [2*ex+over, 3, 1], c, mode="intersect")], mirror="x")
    tri = grp("tympanum", [box("t", [0, .5, 0], [1.62, 1.0, .18], C),
                           box("cutr", R([ex/2+nx*.5, (ay+ey)/2+ny*.5-.03, 0]), [3, 1.0, .5], C, mode="sub", rotate=[0, 0, -ang]),
                           box("cutl", R([-ex/2-nx*.5, (ay+ey)/2+ny*.5-.03, 0]), [3, 1.0, .5], C, mode="sub", rotate=[0, 0, ang])])
    stone = [tri, box("base", [0, .055, 0], [1.60, .11, .27], CD, bevel=.012),
             rake("coping", .065, .13, .36, CL), rake("fillet", .165, .075, .29, C), rake("inner", .28, .065, .25, CL),
             box("kneeler", [.90, .175, 0], [.24, .13, .38], CL, round=.015, mirror="x"),
             box("joint", R([.45, .59, 0]), [.018, .5, .5], CD, mode="seam", blend=.012, rotate=[0, 0, -ang], mirror="x")]
    stone += chips("c", .9, .175, 0, .24, .13, .38, 4, 21, .045)+chips("d", -.9, .175, 0, .24, .13, .38, 4, 22, .045)+chips("e", 0, .055, 0, 1.6, .11, .27, 5, 23, .04)
    r = random.Random(3)
    stone += [box(f"nick{i}", R([s*(x+nx*.0), y, .18*z]), [.05, .07, .05], CD, mode="sub", rotate=[r.uniform(25, 65), r.uniform(25, 65), r.uniform(25, 65)]) for i, (s, x, y, z) in enumerate(((1, .55, .50, 1), (-1, .28, .735, 1), (-1, .7, .375, -1), (1, .25, .76, -1)))]
    motif = [sp(s*.12, .245, .072, 1.5, 90-s*90, s, .016, lead=[(0, .15), (s*.02, .25)]) for s in (1, -1)]
    motif += [[(0, .26, .012), (.045, .34, .016), (0, .43, .010)], [(0, .26, .012), (-.045, .34, .016), (0, .43, .010)]]
    motif += [[(s*.22, .17, .012), (s*.31, .175, .015), (s*.37, .15, .010)] for s in (1, -1)]
    carve = [grp("motif", [raised("m", motif, .09, .125), grp("back", [raised("m", motif, .09, .125)], rotate=[0, 180, 0])])]
    # finial: a lily of three, the side petals curling over
    fin = [box("seat", [0, 1.03, 0], [.24, .14, .30], C, round=.02),
           almond("mid", [0, 1.335, 0], .115, .215, .17, CL, round=.012),
           almond("vein", [0, 1.35, .09], .030, .125, .05, FL, mode="sub"),
           almond("vein_b", [0, 1.35, -.09], .030, .125, .05, FL, mode="sub"),
           box("stem", [0, 1.12, 0], [.11, .16, .17], CL, round=.02),
           box("band", [0, 1.12, 0], [.27, .065, .22], C, round=.02)]
    curl = [(.02, 1.14, .050), (.085, 1.24, .055), (.175, 1.29, .052), (.245, 1.25, .045), (.255, 1.175, .038), (.205, 1.135, .032), (.155, 1.165, .028), (.165, 1.21, .024)]
    petals = grp("petals", [spl("petal", [(x, y, 0, t) for x, y, t in curl], CL), box("flat", [.2, 1.2, 0], [.6, .5, .15], CL, mode="intersect"),
                            spl("vein", [(x, y, .078, .011) for x, y, t in curl[:6]], FL, mode="sub"), spl("vein_b", [(x, y, -.078, .011) for x, y, t in curl[:6]], FL, mode="sub")], mirror="x")
    fin = [grp("lily", fin+[petals], at=[0, -.50, 0], size=1.45)]
    return ("Mass: a triangular gable stone on a base course with two sloping copings and kneelers at the feet, a lily finial on the apex. Cut: joints, chips, a vein in each petal. Raised: two inner mouldings following the slopes and a spiral-and-leaf motif in the field, both faces.",
            tags("gable", ["stone gable", "roof finial", "gable end", "pediment", "church gable"], "roof", M(Stone=STONE, Moss="moss"), setting=["church", "home", "castle"]),
            [L("Stone", stone+carve+fin, .92), moss([(.86, .242, .1, .12, .022, .12), (-.88, .242, -.08, .12, .022, .12), (-.45, .115, .125, .16, .03, .035)])])


@design("walls/quoin_interlace")
def quoin_interlace():
    X, Z = -.48, .30
    kids = []
    def L_(n, y0, y1, xe, ze, seed, c):
        a = box("front", R([(X+xe)/2, (y0+y1)/2, Z-.17]), R([xe-X, y1-y0, .34]), c, round=.035)
        b = box("side", R([X+.17, (y0+y1)/2, (Z+ze)/2]), R([.34, y1-y0, Z-ze]), c, round=.035)
        return grp(n, [a, b]+chips("f", (X+xe)/2, (y0+y1)/2, Z-.17, xe-X, y1-y0, .34, 6, seed, .065)+chips("s", X+.17, (y0+y1)/2, (Z+ze)/2, .34, y1-y0, Z-ze, 5, seed+1, .065))
    kids += [L_("c0", 0, .40, .50, -.52, 31, C), L_("c1", .415, .775, .14, -.34, 41, "#8a887f"), L_("c2", .79, 1.17, .50, -.56, 51, "#98958a")]
    kids += [box("core", [X+.17, .59, .13], [.26, 1.1, .26], ST_D)]
    kids += [box("j_top", [.02, .98, -.02], [.018, .40, .8], CD, mode="seam", blend=.012),
             box("j_side", [X+.17, .20, -.20], [.6, .42, .018], CD, mode="seam", blend=.012)]
    kids += facets("fa", [(X, .2, -.15, -1, 0, 0), (X, .98, -.2, -1, 0, 0), (.2, 1.17, .1, 0, 1, 0)], .26, 8)
    # the carved strip: down the corner and along the top course, one sunk channel with a raised fillet
    fl = Z-.035
    chan = grp("channel", [box("v", [-.31, .595, Z], [.22, 1.04, .07], FL), box("h", [.02, 1.005, Z], [.88, .22, .07], FL)], mode="sub")
    fil = lambda n, x0, x1, y0, y1: box(n, R([(x0+x1)/2, (y0+y1)/2, fl+.016]), R([x1-x0, y1-y0, .04]), CL, bevel=.005)
    rim = [fil("r1", -.425, -.405, .07, 1.12), fil("r2", -.425, .465, 1.10, 1.12), fil("r3", .445, .465, .89, 1.12), fil("r4", -.215, .465, .89, .91),
           fil("r5", -.215, -.195, .07, .91), fil("r6", -.425, -.195, .07, .09)]
    knots = [plait("v", 12, 2, .079, -.31, .565, fl, dep=.038, wd=.042, turn=True), plait("h", 8, 2, .078, .123, 1.005, fl, dep=.038, wd=.040)]
    return ("Mass: three L-shaped corner stones, long and short in turn, of uneven tone with chipped edges and flat facets. Cut: a channel down the corner and along the top stone. Left standing: a fillet round it and a two-strand interlace, over and under.",
            tags("quoin", ["corner stones", "cornerstone", "carved corner", "interlace stone", "wall corner"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", kids[:4]+kids[4:]+[chan]+rim+knots, .93), moss([(.36, .012, .29, .18, .07, .045), (X+.01, .015, -.3, .05, .08, .16), (.3, .40, .285, .14, .035, .04), (X+.02, .775, -.05, .05, .035, .14)])])


@design("walls/battlement")
def battlement():
    ys = [0, .34, .63, .90, 1.16, 1.41, 1.66]
    body = [box("core", [0, .84, 0], [3.0, 1.66, .36], ST_D)]+courses("s", 1.5, ys, .52, 6, wmin=.34, wmax=.66, gap=.022, tilt=1.2)
    body += [box("ends", [0, 2, 0], [3.0, 6, 2], ST_D, mode="intersect")]
    r = random.Random(17); top = []
    def q(n, x, y, w, h, d, c=None, round_=.14):
        return box(n, R([x, y, 0]), R([w, h, d]), c or r.choice(STONES), round=round_, rotate=[0, r4(r.uniform(-1.5, 1.5)), r4(r.uniform(-1, 1))])
    for i, x in enumerate((-1.0, 0, 1.0)):
        top.append(box(f"mcore{i}", [x, 1.90, 0], [.44, .52, .34], ST_D))
        for j, (y, sp_) in enumerate(((1.775, -.05), (2.045, .07))):
            top += [q(f"m{i}{j}a", x+(-.275+(sp_+.275))/2-.004, y, sp_+.275-.02, .262, .50-r.uniform(0, .05)), q(f"m{i}{j}b", x+(sp_+.275)/2+.004, y, .275-sp_-.02, .262, .50-r.uniform(0, .05))]
        top.append(q(f"cap{i}", x, 2.235, .66, .14, .64, CL, .22))
    for i, x in enumerate((-.5, .5)): top.append(q(f"sill{i}", x, 1.71, .46, .11, .60, CL, .2))
    top.append(box("sill_end", [1.3875, 1.71, 0], [.225, .11, .60], CL, mirror="x", bevel=.012))
    top += chips("c", -1.0, 2.235, 0, .66, .14, .64, 3, 61, .05)+chips("d", 0, 2.235, 0, .66, .14, .64, 3, 62, .05)+chips("e", 1.0, 2.235, 0, .66, .14, .64, 3, 63, .05)
    mz = lambda x, y, a, b: [(x, y, s*.235, a, b, .06) for s in (1, -1)]
    return ("Mass: a 3 m stretch of coursed stone with three merlons under projecting cap stones and flat sill stones in the gaps; half a gap at each end, so copies continue the rhythm at 1 m. Courses run over the flat square ends. Sockets at the ends.",
            tags("wall", ["battlement", "castle wall", "parapet", "crenellated wall", "rampart"], "ground", M(Stone={"material": "stone", "condition": ["weathered", "mossy"]}, Moss="moss"), sockets=wall_ends(), setting=["castle"]),
            [L("Stone", body+top, .95), moss(mz(-1.1, .03, .3, .09)+mz(.35, .34, .24, .045)+mz(1.05, .90, .2, .04)+mz(-.45, 1.16, .2, .04)+mz(.8, .02, .18, .08))])


@design("roofs/roof_slab")
def roof_slab():
    ang = 27; zr, yr = -.62, 1.50                                  # ridge edge (top of the slabs)
    def on(s, lift=0): return (yr-s*sin(ang)+lift*cos(ang), zr+s*cos(ang)+lift*sin(ang))
    r = random.Random(8); slabs = []
    for row, s in enumerate((.22, .66, 1.11)):
        cuts = [-1.2, -.42+[0, .1, -.05][row], .40+[-.04, .12, .02][row], 1.2]
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            y, z = on(s, .02+row*.014)
            w = b-a-.028; h = r.uniform(.105, .13); l = .53+r.uniform(-.015, .03); x = (a+b)/2
            rot = [ang-2.5, r4(r.uniform(-1.6, 1.6)), 0]
            slabs.append(grp(f"s{row}{i}", [box("slab", [0, 0, 0], [r4(w), r4(h), r4(l)], r.choice([C, CL, "#989589", "#86847b"]), round=.12),
                                           *chips("c", 0, 0, 0, w, h, l, 4, 70+row*3+i, .065)], at=R([x, y, z]), rotate=rot))
    dy, dz = on(.68, -.065)
    deck = box("deck", R([0, dy, dz]), [2.16, .09, 1.34], ST_D, rotate=[ang, 0, 0])
    def pier(sx):
        x = sx*.90; q = lambda n, y, z, sy, szz, w, c: box(n, R([x, y, z]), R([w, sy, szz]), c, round=.1)
        top = grp("upper", [box("w", R([x, .80, -.12]), [.36, .9, .84], "#8a887f", round=.02), box("slope", R([x, *[on(.68, -.02)[0]+.5*cos(ang)], on(.68, -.02)[1]+.5*sin(ang)]), [.6, 1.0, 3], CD, mode="sub", rotate=[ang, 0, 0]),
                            box("jb", [x, .80, -.30], [.5, .9, .02], CD, mode="seam", blend=.016), box("jf", [x, .74, -.05], [.5, .02, .9], CD, mode="seam", blend=.016)])
        return grp(f"pier{sx}", [q("base", .19, -.16, .38, .80, .40, C), top,
                                 q("corbel", .76, .42, .20, .40, .32, CL), cyl("corbel_nose", R([x, .665, .42]), .115, .318, C, axis="x", round=.1),
                                 *chips("p", x, .19, -.16, .40, .38, .80, 5, 81+sx, .07)])
    lintel = box("lintel", [0, 1.10, -.34], [1.6, .2, .24], C, round=.08)
    return ("Mass: a pitched section of stone slab roof on two short stone end walls with a rounded corbel under the eave on each. Three overlapping courses of thick uneven slabs, broken joints, a dark bed under them, a lintel across the back.",
            tags("roof", ["slate roof", "stone roof", "slab roof", "flagstone roof", "cottage roof"], "roof", M(Stone={"material": "stone", "condition": ["weathered", "mossy"]}, Moss="moss"), setting=["home", "town", "church"]),
            [L("Stone", [pier(-1), pier(1), lintel, deck, *slabs], .95),
             moss([(x, on(s, .09+rw*.014)[0], on(s, .09+rw*.014)[1], a, .035, b) for x, s, rw, a, b in ((-.75, .2, 0, .3, .16), (.15, .72, 1, .26, .13), (.85, 1.0, 2, .2, .14), (-.35, 1.2, 2, .18, .10), (.7, .3, 0, .18, .12))]+[(-1.0, .015, .2, .1, .07, .09), (1.02, .015, .15, .09, .06, .1)])])


# ================================================================ PART 2
W1, W2, W3, WDK = "#7a4f30", "#966640", "#5a3822", "#3e2616"
IR, IRD = "#5c5f62", "#414447"
OAKC = {"material": "oak", "finish": ["carved"], "condition": ["weathered"]}
def block(n, y0, y1, w, d, c=C, rd_=.022, z=0, x=0): return box(n, R([x, (y0+y1)/2, z]), R([w, y1-y0, d]), c, round=rd_)
def around(n, kids, angles=(0, 90, 180, 270), **k): return [grp(f"{n}{a}", kids, rotate=[0, a, 0], **k) for a in angles]
def torus(n, y, major, minor, c, **k): return {"name": n, "preset": "torus", "at": R([0, y, 0]), "major": major, "minor": minor, "axis": "y", "color": c, "blend": 0, **k}


@design("brackets/corbel_stepped")
def corbel_stepped():
    Wd, back = .40, -.39; kids = []
    for i, (y0, y1, dp, c) in enumerate(((0, .205, .26, "#8a887f"), (.213, .42, .43, C), (.428, .635, .60, "#98958a"), (.643, .90, .80, CL))):
        w = Wd+(.03 if i == 3 else 0); front = back+dp
        st = [block("s", y0, y1, w, dp, c, .018, z=back+dp/2)]
        if i < 3: st.append(S("cylinder", "cove", [0, y0-.005, front+.005], [.25, w+.2, .25], CD, axis="x", mode="sub"))
        else: st.append(S("cylinder", "cove", [0, y0-.02, front], [.30, w+.2, .22], CD, axis="x", mode="sub"))
        st += chips("c", 0, (y0+y1)/2, back+dp/2, w, y1-y0, dp, 9, 90+i, .055)
        kids.append(grp(f"course{i}", st))
    kids.append(block("tie", .02, .66, .30, .14, ST_D, 0, z=back+.085))
    return ("Mass: four stones stepping out from the wall, each longer than the one below and scooped under its nose, a thick slab on top. Cut: coves, chipped arrises, open bed joints.",
            tags("corbel", ["stepped corbel", "stone bracket", "wall support", "corbel stones", "ledge support"], "wall", M(Stone={"material": "stone", "condition": ["weathered", "mossy"]}, Moss="moss"), **CEL),
            [L("Stone", kids, .95), moss([(.19, .645, -.12, .04, .05, .2), (-.19, .42, -.22, .04, .06, .16), (.08, .9, -.2, .2, .025, .16), (.195, .22, -.3, .03, .1, .1)])])


@design("columns/column_interlace")
def column_interlace():
    y0, y1, R0, amp, N = .40, 2.10, .246, .019, 6
    k = 3.9; stone = [block("plinth", 0, .17, .78, .78, C, .025), cyl("b_drum", [0, .22, 0], .325, .11, C, round=.02), torus("b_t1", .265, .322, .052, CL), torus("b_t2", .355, .292, .04, CL),
             cyl("core", [0, 1.24, 0], .236, 1.90, FL), cyl("collar_lo", [0, .385, 0], .276, .06, C, round=.01), cyl("collar_hi", [0, 2.115, 0], .276, .06, C, round=.01),
             torus("t_t1", 2.14, .288, .038, CL), cyl("neck", [0, 2.19, 0], .276, .07, C), torus("t_t2", 2.23, .312, .046, CL),
             block("abacus", 2.26, 2.42, .86, .86, CL, .022), *chips("c", 0, 2.34, 0, .86, .16, .86, 8, 101, .065), *chips("d", 0, .085, 0, .78, .17, .78, 8, 102, .065)]
    strands = []
    ys = np.linspace(y0, y1, 49)
    for d in (1, -1):
        for i in range(N):
            a0 = 360*i/N
            pts = []
            for y in ys:
                a = math.radians(a0)+d*k*(y-y0); rr = R0+d*amp*math.cos(N*k*(y-y0))
                pts.append((rr*math.sin(a), y, rr*math.cos(a), .036))
            strands.append(spl(f"h{d}_{i}", pts, CL))
    stone.append(grp("weave", strands+[box("zone", [0, (y0+y1)/2, 0], [.9, y1-y0, .9], CL, mode="intersect")]))
    return ("Mass: a round column on a square plinth with two base rolls, rings and a square abacus. Carved: twelve ribbons winding round the shaft both ways, each passing over and under in turn on a sunk ground. Chipped arrises.",
            tags("column", ["celtic column", "interlace column", "knotwork pillar", "stone column", "carved column"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone, .92), moss([(.33, .172, .24, .1, .03, .1), (-.38, .02, .35, .08, .06, .08), (.1, .27, .322, .14, .03, .03)])])


@design("columns/pillar_spiral")
def pillar_spiral():
    hw, fl, zf = .275, .240, .272
    stone = [block("plinth", 0, .22, .76, .76, C, .025), block("step", .21, .32, .65, .65, CL, .014), block("shaft", .31, 1.52, 2*hw, 2*hw, C, .008),
             block("n1", 1.51, 1.575, .62, .62, CL, .01), block("n2", 1.57, 1.64, .69, .69, C, .01), block("cap", 1.635, 1.81, .78, .78, CL, .022)]
    stone += around("field", [box("f", [0, .915, hw], [.43, 1.11, 2*(hw-fl)], FL)], mode="sub")
    t = .030
    two = [sp(0, 1.245, .178, 1.65, 180, -1, t, lead=[(0, .915), (-.115, 1.01), (-.172, 1.13)], core=.12),
           sp(0, .590, .178, 1.65, 0, -1, t, lead=[(0, .915), (.115, .82), (.172, .70)], core=.12),
           [(x, y, .018) for x, y in ((.18, 1.06), (.11, 1.01), (.04, .925))], [(x, y, .018) for x, y in ((-.18, .77), (-.11, .82), (-.04, .905))]]
    stone += around("carve", [raised("s", two, fl, zf)])
    stone += chips("c", 0, 1.72, 0, .78, .17, .78, 9, 111, .065)+chips("d", 0, .11, 0, .76, .22, .76, 9, 112, .07)
    return ("Mass: a square pillar on a two step plinth with a three part cap. Cut: a sunk panel on each face, chips. Left standing on each face: two great spirals joined by one S-shaped band, with small leaves between.",
            tags("pillar", ["spiral pillar", "square column", "carved pillar", "stone post", "celtic pillar"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone, .92), moss([(.33, .222, .25, .08, .03, .14), (-.38, .015, .34, .08, .06, .08), (-.1, .325, .31, .16, .025, .03), (.38, .03, -.2, .03, .08, .14)])])


@design("columns/plinth_knot")
def plinth_knot():
    y0, y1, wb, wt = .31, .97, .80, .62
    bat = math.degrees(math.atan((wb-wt)/2/(y1-y0))); ym = (y0+y1)/2; wm = (wb+wt)/2
    body = grp("body", [block("b", y0-.02, y1+.02, wb+.02, wb+.02, C, 0),
                        *around("batter", [box("cut", R([0, ym, wm/2+.3*cos(bat)]), [1.2, 1.2, .6], C, rotate=[r4(-bat), 0, 0])], mode="sub")])
    face = [box("field", [0, 0, 0], [.47, .47, .070], FL, mode="sub")]
    rim = [box("t", [0, .245, -.004], [.515, .030, .030], CL, bevel=.006), box("b", [0, -.245, -.004], [.515, .030, .030], CL, bevel=.006),
           box("s", [.245, 0, -.004], [.030, .515, .030], CL, bevel=.006, mirror="x")]
    put = lambda n, kids: grp(n, kids, at=[0, ym, wm/2], rotate=[r4(-bat), 0, 0])
    stone = [block("base", 0, .21, 1.06, 1.06, C, .028), block("m1", .20, .265, .94, .94, CL, .02), block("m2", .26, .315, .87, .87, C, .012), body,
             block("n1", .965, 1.02, .68, .68, C, .008), block("n2", 1.015, 1.065, .76, .76, CL, .01), block("cap", 1.06, 1.22, .84, .84, CL, .022)]
    stone += around("sink", [put("f", [face[0] | {"mode": "add"}])], mode="sub")
    stone += around("knot", [put("k", rim+[plait("p", 6, 6, .074, 0, 0, -.035, dep=.034, wd=.044)])])
    stone += chips("c", 0, 1.14, 0, .84, .16, .84, 9, 121, .07)+chips("d", 0, .105, 0, 1.06, .21, 1.06, 10, 122, .08)
    return ("Mass: a heavy base block, rolls, a body battered on four sides and a square cap on two fillets. Cut: a sunk square on each face, chips. Left standing: a raised frame and a closed knot of crossing ribbons on every face.",
            tags("plinth", ["knot plinth", "pedestal", "statue base", "carved base", "column base"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone, .92), moss([(.48, .215, .4, .1, .03, .16), (-.52, .02, .5, .1, .07, .1), (.2, .318, .43, .2, .025, .03), (.52, .03, -.3, .04, .1, .18)])])


@design("columns/pilaster_scroll")
def pilaster_scroll():
    zb = -.12                                                   # front of the backing wall
    stone = []
    r = random.Random(4)
    for i, (a, b) in enumerate(zip((0, .46, .93, 1.38, 1.85), (.46, .93, 1.38, 1.85, 2.30))):
        stone.append(block(f"wall{i}", a+.004, b-.004, .74, .20, r.choice(("#8a887f", C, "#86847b")), .016, z=zb-.10))
    stone += [block("tie", .02, 2.28, .62, .14, ST_D, 0, z=zb-.10)]
    cz = .06
    col = [block("plinth", 0, .17, .62, .50, C, .022, z=cz-.04), block("die", .16, .27, .50, .42, CL, .012, z=cz-.06),
           torus("t1", .315, .225, .058, CL), torus("t2", .405, .200, .040, C), cyl("drum", [0, .36, 0], .21, .14, C),
           lathe("shaft", [0, 0, 0], [[0, .40], [.198, .405], [.188, .9], [.176, 1.45], [.165, 1.86], [0, 1.865]], C),
           torus("ast", 1.84, .172, .028, CL), cyl("neck", [0, 1.93, 0], .166, .16, C)]
    stone.append(grp("column", col, at=[0, 0, cz]))
    cap = [block("echinus", 1.99, 2.20, .42, .30, C, .03, z=.02), block("ab1", 2.195, 2.27, .66, .46, C, .008, z=.02), block("abacus", 2.265, 2.40, .76, .54, CL, .018, z=.0)]
    vol = [cyl("disc", [.225, 2.05, .02], .175, .32, C, axis="z", round=.012),
           raised("v", [sp(.225, 2.05, .150, 2.1, 90, -1, .025, core=.10)], .18, .205),
           S("cylinder", "waist", [.225, 2.05, -.04], [.36, .03, .36], CD, axis="z", mode="seam", blend=.012)]
    stone += cap+[grp("volutes", vol, mirror="x"),
                  raised("band", [[(-.215, 2.190, .024), (-.09, 2.15, .022), (0, 2.095, .02), (.09, 2.15, .022), (.215, 2.190, .024)], [(-.06, 2.11, .014), (-.035, 2.02, .014), (0, 1.94, .012)], [(.06, 2.11, .014), (.035, 2.02, .014), (0, 1.94, .012)]], .17, .205)]
    stone += chips("c", 0, 2.33, 0, .76, .135, .54, 8, 131, .055)+chips("d", 0, .085, .02, .62, .17, .50, 7, 132, .055)+chips("e", 0, 1.15, zb-.10, .74, 2.3, .20, 12, 133, .06)
    return ("Mass: a strip of coursed wall with a half column standing before it: plinth, two base rolls, tapering shaft, a capital of two great scrolls and a square abacus. Cut: joints, chips. Raised: spiral volutes and the hanging leaf between them.",
            tags("pilaster", ["half column", "scroll column", "ionic pilaster", "wall column", "carved pilaster"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone, .92), moss([(.26, .172, .1, .08, .03, .14), (-.3, .015, .2, .08, .06, .06), (.1, .275, .15, .14, .025, .04), (-.36, .47, zb, .03, .14, .04)])])


def checks(n, rng, k, x0, x1, y0, y1, z, c=WDK, w=.009):
    """Drying splits along the grain on a face at z."""
    out = []
    for i in range(k):
        l = rng.uniform(.14, .45); x = rng.uniform(x0, x1); y = rng.uniform(y0+l/2, max(y0+l/2, y1-l/2))
        out.append(box(f"{n}{i}", R([x, y, z]), R([w, l, .026]), c, mode="sub", rotate=[0, 0, r4(rng.uniform(-3, 3))]))
    return out


@design("posts/post_brace_t")
def post_brace_t():
    rng = random.Random(6)
    post = grp("post", [box("shaft", [0, .80, 0], [.34, 1.60, .32], W1, round=.3), *checks("k", rng, 5, -.09, .09, .05, 1.4, .160), *checks("kb", rng, 3, -.09, .09, .05, 1.4, -.160)])
    head = [box("block", [0, 2.02, 0], [.40, 1.00, .36], W2, round=.05), box("cap", [0, 2.54, 0], [.43, .08, .39], W1, round=.3)]
    head += [box("field", [0, 2.07, z], [.26, .84, .05], WDK, mode="sub") for z in (.180, -.180)]
    for s, nm in ((1, "f"), (-1, "b")):
        knot = grp(nm, [plait("p", 2, 10, .075, 0, 0, 0, dep=.032, dark=W1, light=CWL, wd=.036) if False else plait("p", 10, 2, .078, 0, 0, 0, dep=.034, dark=W1, light=CWL, wd=.036, turn=True)], at=[0, 2.07, .153], )
        head.append(knot if s > 0 else grp("back", [knot], rotate=[0, 180, 0]))
    beam = [box("beam", [0, 2.37, 0], [1.96, .29, .29], W1, round=.12),
            *[box(f"sp{i}", R([x, y, z]), R([l, .009, .03]), WDK, mode="sub") for i, (x, y, z, l) in enumerate(((-.55, 2.40, .145, .35), (.52, 2.33, .145, .42), (.62, 2.41, -.145, .3), (-.48, 2.34, -.145, .38), (-.4, 2.515, .03, .5)))]]
    for x in (-.98, .98):
        s = 1 if x > 0 else -1
        beam.append(spl(f"ring{s}", [(x, v, -u, .012) for u, v in spiral(0, 2.37, .10, .012, 1.8, 90, s, 14)], WDK, mode="sub"))
    br = grp("braces", [spl("brace", [(.18, 1.50, 0, .070), (.23, 1.78, 0, .068), (.36, 2.01, 0, .066), (.54, 2.16, 0, .068), (.74, 2.28, 0, .072)], W2),
                        box("flat", [.4, 1.9, 0], [1.0, 1.0, .19], W2, mode="intersect"),
                        spl("g", [(.19, 1.57, .096, .011), (.24, 1.80, .096, .011), (.37, 2.02, .096, .011), (.55, 2.17, .096, .011), (.68, 2.24, .096, .011)], WDK, mode="sub")], mirror="x")
    return ("Mass: a stout squared post, a thicker carved head, a crossbeam let into it and two curved braces: a T. Cut: a sunk field front and back, splits along the grain, spirals on the beam ends. Carved in the field: a two-strand knot, over and under.",
            tags("post", ["t post", "braced post", "timber post", "carved post", "roof post"], "ground", M(Wood=OAKC), setting=["home", "town"]),
            [L("Wood", [post, br, grp("head", head), grp("beam", beam)], .75)])


@design("posts/post_carved_spiral")
def post_carved_spiral():
    hw, fl, zf, rng = .250, .215, .247, random.Random(9)
    wood = [box("core", [0, 1.20, 0], [2*hw-.03, 2.36, 2*hw-.03], W1),
            box("foot", [0, .24, 0], [.55, .48, .55], W1, bevel=.022), box("top", [0, 2.19, 0], [.55, .42, .55], W2, bevel=.05),
            box("mid", [0, 1.24, 0], [2*hw, 1.06, 2*hw], W2, bevel=.016)]
    for i, y in enumerate((.52, .61, .70, 1.80, 1.89, 1.96)):
        wood.append(box(f"band{i}", [0, y, 0], [.55, .058, .55], W2 if i % 3 != 1 else W1, bevel=.014))
    wood += around("notch", [box("n", [-.135, 0, .275], [.045, .030, .04], WDK, repeat=lin(4, 1, 1, .09, 0, 0))], at=[0, .61, 0], mode="sub")
    wood += around("notch2", [box("n", [-.135, 0, .275], [.045, .030, .04], WDK, repeat=lin(4, 1, 1, .09, 0, 0))], at=[0, 1.89, 0], mode="sub")
    wood += around("field", [box("f", [0, 1.24, hw], [.40, .96, 2*(hw-fl)], W3)], mode="sub")
    t = .025
    two = [sp(0, 1.49, .148, 1.65, 180, -1, t, lead=[(0, 1.24), (-.095, 1.32), (-.143, 1.41)], core=.14),
           sp(0, .99, .148, 1.65, 0, -1, t, lead=[(0, 1.24), (.095, 1.16), (.143, 1.07)], core=.14),
           [(x, y, .014) for x, y in ((.15, 1.34), (.09, 1.31), (.035, 1.25))], [(x, y, .014) for x, y in ((-.15, 1.14), (-.09, 1.17), (-.035, 1.23))]]
    wood += around("carve", [raised("s", two, fl, zf, c=CWL)])
    ringc = [spl("c", [(x, y, .276, .011) for x, y in spiral(0, 2.21, .10, .098, 1.0, 90, 1, 24)], WDK, mode="sub"),
             spl("v", [(0, 2.36, .276, .011), (0, 2.21, .276, .011), (0, 2.08, .276, .011)], WDK, mode="sub"),
             ball("dot", [0, 2.21, .272], [.05, .05, .03], W1)]
    wood += around("top_mark", ringc)
    for a, (x0, x1) in zip((0, 90, 180, 270), (((-.15, .15),)*4)):
        wood.append(grp(f"split{a}", checks("k", rng, 3, x0, x1, .03, .46, .276), rotate=[0, a, 0], mode="sub"))
    wood += [box(f"end{i}", [0, 2.40, 0], [.012, .03, l], WDK, mode="sub", rotate=[0, a, 0]) for i, (a, l) in enumerate(((20, .34), (95, .22)))]
    return ("Mass: a square oak post, thicker at foot and head, ringed by three bands above and below the carved middle. Cut: notched chains in the bands, sunk panels, a ring and stroke on each face of the head, splits in the foot. Raised in each panel: two spirals joined by an S.",
            tags("post", ["carved post", "spiral post", "wooden pillar", "totem post", "roundhouse post"], "ground", M(Wood=OAKC), setting=["home", "town"]),
            [L("Wood", wood, .75)])


@design("doors/doorframe_timber")
def doorframe_timber():
    rng = random.Random(12)
    wood = [grp("posts", [box("post", [.82, 1.09, 0], [.21, 2.18, .53], W1, round=.08), *checks("k", rng, 4, .76, .88, .3, 1.9, .265), *checks("kb", rng, 3, .76, .88, .3, 1.9, -.265),
                          ], mirror="x"),
            grp("lintel", [box("beam", [0, 2.27, 0], [2.16, .29, .56], W2, round=.06),
                           *[box(f"sp{i}", R([x, y, z]), R([l, .010, .034]), WDK, mode="sub") for i, (x, y, z, l) in enumerate(((-.3, 2.30, .28, .7), (.35, 2.22, .28, .5), (.1, 2.33, -.28, .8), (-.45, 2.23, -.28, .4), (-1.0, 2.29, .28, .2), (.98, 2.24, .28, .24)))],
                           box("seam", [0, 2.40, .08], [2.2, .06, .009], WDK, mode="sub")])]
    def rivet(x, y): return [ball(f"r{x}{y}", [x, y, s*.295], [.058, .058, .040], IRD) for s in (1, -1)]
    iron = [box("over", [.82, 2.42, 0], [.16, .035, .60], IR, round=.2),
            *[box(f"tongue{s}", [.82, 2.19, s*.285], [.15, .47, .030], IR, round=.02) for s in (1, -1)],
            *[cyl(f"tip{s}", [.82, 1.955, s*.288], .075, .030, IR, axis="z", round=.2) for s in (1, -1)],
            *rivet(.82, 2.29), *rivet(.82, 1.98),
            box("band", [.82, 1.17, 0], [.245, .13, .555], IR, bevel=.008), *rivet(.765, 1.17), *rivet(.875, 1.17),
            box("shoe", [.82, .14, 0], [.255, .28, .565], IR, bevel=.012), *rivet(.82, .15),
            *[ball(f"side{y}", [.952, y, z], [.04, .055, .055], IRD) for y in (.15, 1.17) for z in (-.14, .14)]]
    return ("Mass: two squared oak posts and a long oak lintel over them, open. Cut: splits along the grain. Added: iron straps folded over the lintel and down the posts, riveted bands halfway and iron shoes at the feet. Cut through the wall behind the frame.",
            tags("doorway", ["door frame", "timber doorway", "wooden archway", "open door", "gate frame"], "opening", M(Wood={"material": "oak", "condition": ["weathered"]}, Metal="wrought_iron"),
                 cut={"shape": "rect", "at": [0, 0, 0], "size": [1.66, 2.24]}, setting=["home", "town", "castle"]),
            [L("Wood", wood, .78), L("Metal", [grp("irons", iron, mirror="x")], .45, .8)])


@design("doors/door_round_top")
def door_round_top():
    rng = random.Random(14); ys, Z = 1.52, .06
    def arch(n, rr, depth, c, z=0, y0=0): return [box(n+"_leg", [0, (y0+ys)/2, z], [2*rr, ys-y0, depth], c), cyl(n+"_top", [0, ys, z], rr, depth, c, axis="z")]
    frame = [grp("stock", arch("o", .645, .54, W2)+[grp("in", arch("i", .545, .9, WDK, y0=-.1), mode="sub"),
                                                   grp("groove", [cyl("go", [0, ys, .27], .595, .032, WDK, axis="z"), cyl("gi", [0, ys, .27], .575, .2, WDK, axis="z", mode="sub"), box("up", [0, ys+.4, .2], [1.5, .8, .1], WDK, mode="intersect")], mode="sub"),
                                                   box("gj", [.586, ys/2, .27], [.022, ys, .045], WDK, mode="sub", mirror="x"), box("gjb", [.586, ys/2, -.27], [.022, ys, .045], WDK, mode="sub", mirror="x"),
                                                   box("impost", [.595, ys, 0], [.13, .03, .6], WDK, mode="seam", blend=.012, mirror="x")]),
             grp("shoes", [box("shoe", [.595, .08, 0], [.13, .16, .58], W1, bevel=.012)], mirror="x")]
    planks = arch("leaf", .537, .085, W1, z=Z, y0=.015)
    planks += [box("j", [-.358, 1.1, Z+.045], [.014, 2.3, .03], WDK, mode="sub", repeat=lin(5, 1, 1, .179, 0, 0)), box("jb", [-.358, 1.1, Z-.045], [.014, 2.3, .03], WDK, mode="sub", repeat=lin(5, 1, 1, .179, 0, 0))]
    planks += checks("k", rng, 9, -.48, .48, .1, 1.75, Z+.043, w=.007)
    planks += [box(f"gnaw{i}", [x, .015, Z], [.03, h, .12], WDK, mode="sub", rotate=[0, 0, a]) for i, (x, h, a) in enumerate(((-.40, .10, 8), (-.14, .06, -10), (.21, .12, -5), (.43, .07, 12)))]
    planks += [box("ledge", [0, y, Z-.058], [.98, .12, .04], W3, round=.12) for y in (.42, 1.45)]
    zi = Z+.052; iron = []
    for n, y in (("lo", .45), ("hi", 1.50)):
        iron += [box(n+"strap", [-.07, y, zi], [.88, .068, .024], IR, round=.1), almond(n+"leaf", [.38, y, zi], .072, .062, .024, IR),
                 ball(n+"tip", [.455, y, zi], [.05, .05, .024], IR), cyl(n+"eye", [-.47, y, zi], .065, .026, IR, axis="z"),
                 cyl(n+"knuckle", [-.552, y, zi+.002], .032, .19, IRD, round=.2), box(n+"k1", [-.552, y+.045, zi+.002], [.075, .012, .075], IR), box(n+"k2", [-.552, y-.045, zi+.002], [.075, .012, .075], IR)]
        iron += [ball(f"{n}r{i}", [x, y, zi+.013], [.046, .046, .030], "#787c80") for i, x in enumerate((-.47, -.22, .02, .25))]
    iron += [cyl("rose", [.34, 1.07, zi-.004], .060, .024, IRD, axis="z", round=.2), ball("boss", [.34, 1.085, zi+.014], [.055, .055, .05], IR),
             {"name": "ring", "preset": "torus", "at": [.34, .985, zi+.030], "major": .092, "minor": .020, "axis": "z", "color": IR, "blend": 0},
             box("hasp", [.34, 1.10, zi+.012], [.05, .085, .045], IR, round=.3)]
    return ("Mass: one round-topped leaf of six oak planks in a slim arched oak frame. Cut: plank joints, splits and a gnawed foot, a groove round the frame. Added: two long iron strap hinges with leaf tips and rivets, pin barrels on the left, a heavy ring on the right, ledges behind. The leaf hinges on the left.",
            tags("door", ["round top door", "arched door", "plank door", "wooden door", "cottage door"], "opening",
                 M(Wood={"material": "oak"}, Wood_leaf={"material": "oak", "condition": ["weathered"]}, Metal_leaf="wrought_iron"), setting=["home", "town", "church"],
                 cut={"shape": "arch", "at": [0, 0, 0], "size": [1.18, 2.11]},
                 parts={"door": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.552, 1.0, zi], "axis": [0, 1, 0]}}),
            [L("Wood", frame, .75), L("Wood_leaf", planks, .78), L("Metal_leaf", iron, .45, .8)])


@design("doors/step_spiral")
def step_spiral():
    W, H, D = 1.42, .17, .80
    stone = [box("slab", [0, H/2, 0], [W, H, D], C, round=.14),
             *chips("c", 0, H/2, 0, W, H, D, 18, 141, .06, faces=2),
             *[box(f"f{i}", R([x, y, z]), R(s), C, mode="sub", rotate=R(rt)) for i, (x, y, z, s, rt) in enumerate((
                 (-.71, .17, .40, [.16, .09, .2], [20, 40, 30]), (.72, .17, -.38, [.2, .1, .18], [30, 30, -35]), (.3, -.02, .41, [.4, .08, .08], [40, 3, 2])))]]
    def groove(n, pts, r=.017, c=CD): return spl(n, [(x, H+r*.25, -y, r) for x, y in pts], c, mode="sub")
    g = [groove("spiral", spiral(0, 0, .285, .025, 3.0, 0, 1, 16))]
    g[0]["points"] = [[round(p[0]*1.12, 4), p[1], p[2], p[3]] for p in g[0]["points"]]
    for s in (1, -1):
        g += [groove(f"arc{s}", [(s*x, y) for x, y in ((.16, .32), (.34, .26), (.45, .12), (.46, -.04), (.39, -.19), (.24, -.30), (.08, -.33))]),
              groove(f"curl{s}", [(s*x, y) for x, y in [(.40, .26), (.50, .28), *spiral(.56, .13, .12, .03, 1.3, 75, -1, 14)]], .015),
              groove(f"low{s}", [(s*x, y) for x, y in [(.36, -.27), (.48, -.30), *spiral(.565, -.165, .10, .028, 1.2, -100, 1, 14)]], .015),
              groove(f"leaf{s}", [(s*x, y) for x, y in ((.475, .0), (.55, .04), (.645, -.005), (.55, -.045), (.475, .0))], .012)]
    return ("Mass: one thick worn slab with rounded, chipped edges. Cut into the top: a great spiral of three turns, an arc each side of it and small curls and a leaf at the ends.",
            tags("step", ["doorstep", "threshold stone", "spiral stone", "stone slab", "stepping stone"], "ground", M(Stone=STONE, Moss="moss"), **CEL),
            [L("Stone", stone+g, .92), moss([(-.66, .03, .36, .12, .08, .08), (-.4, .02, .395, .2, .06, .03), (.68, .025, .3, .08, .06, .14), (.55, .02, -.39, .18, .05, .04)])])


# ================================================================
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh06/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        layers = [l for l in layers if l["shapes"]]
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
