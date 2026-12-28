"""Lighter models of four that were slow to mesh in the game: gopher, broccoli, dandelion, hay bale (28 Dec 2026).
python tools/designs/ga_17.py [name ...]   writes the candidate; no name: all.
Same sizes, layers and tags as before, after the same Gemini pictures; what was fine texture made of shapes is now few and large."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L

OUT = {}
def piece(path, cand):
    def f(fn): OUT[fn.__name__] = (fn, path, cand); return fn
    return f


@piece("everyday/props/animals/gopher", "c04")
def gopher():
    import ga_06
    from ga_03 import settle, scatter, A, R
    from he01 import euler
    def pelt(n, F, fl, tone, seed=1, cover=.5, skip=None, **_):
        """Soft colour on a smooth coat, and slim tufts that lie in the skin and break the outline; the face stays smooth."""
        if n == "facefur": return []
        big = lambda P: (lambda d, l, r, s: (d, l*1.5, r*1.5, s))(*fl(P))
        soft = lambda n, at, size, c, b: ball(n, at, size, c, mode="paint", blend=b)
        out = [soft("chest", [0, .95, .42], [.62, 1.35, .62], "#cda978", .16), soft("belly_pale", [0, .45, .42], [.74, .85, .60], "#cda978", .16),
               soft("back", [0, 1.02, -.86], [.95, 1.75, .80], "#96703f", .22), soft("tail_dark", [.06, .12, -1.35], [.4, .35, 1.0], "#8d6840", .12)]
        near_ = {"#d3b384": "#d0ad7c", "#dabd91": "#d3b384", "#c9a673": "#c8a572", "#946c42": "#94703f", "#845e39": "#8b663b", "#a67c4e": "#9f7647"}
        g = np.random.default_rng(seed); P = scatter(F, big, seed, 1.0, lambda P: skip(P) | ((P[:, 2] > .20) & (P[:, 1] > .70) & (P[:, 1] < 1.22)))
        D, l, r, _ = big(P); N = F.normal(P)
        for i in range(len(P)):
            c = tone(P[i], N[i], g); d = D[i]-N[i]*(D[i]@N[i]); d /= max(np.linalg.norm(d), 1e-6); k = l[i]*g.uniform(.85, 1.15)
            at = settle(F, (P[i]+d*k*.35)[None], 4)[0]; m = F.normal(at[None])[0]; e = d-m*(d@m); e /= np.linalg.norm(e)
            lift = euler(np.column_stack([np.cross(m, e), m, e]) @ np.array([[1, 0, 0], [0, math.cos(.14), math.sin(.14)], [0, -math.sin(.14), math.cos(.14)]]))
            out.append(ball(f"{n}{i}", R(at-m*r[i]*.10), R([r[i]*1.5, r[i]*.9, k]), near_.get(c, c), rotate=lift, blend=.03))
        return out
    old, ga_06.pelt = ga_06.pelt, pelt
    try: about, tags, layers = ga_06.gopher("a")
    finally: ga_06.pelt = old
    return about.split(" Coat:")[0]+" Coat: smooth, with slim tufts along the flow of the fur, pale in front, darker on the back.", tags, layers


@piece("food/props/food/broccoli", "c03")
def broccoli():
    from redo31 import el, tube, put, lay, tags, lathe_y, sub, V, R, unit, euler, facing
    STEM, STEM2, CUT, HEAD, HEAD2, GRAIN, GRAIN2 = "#9dbc5c", "#8aad4b", "#c6d690", "#447530", "#4c8034", "#528634", "#5a8e37"
    trunk = [lathe_y("trunk", [(0, 0), (1.75, .03), (2.0, .3), (1.82, 1.6), (1.78, 3.6), (2.05, 5.6), (2.45, 7.0), (1.6, 8.6), (0, 9.0)], STEM),
             sub(el("heart_pit", (.15, -.22, -.1), (1.3, .7, 1.1), CUT), blend=.2), cyl("cut_face", [0, .06, 0], 1.66, .14, CUT, round=.3)]
    for i, (a, h0, h1, r) in enumerate(((10, .7, 8.2, .36), (62, 2.2, 7.6, .28), (118, .6, 7.0, .4), (171, 1.6, 8.0, .3), (228, .9, 7.4, .38), (290, 2.6, 8.3, .3), (335, 1.2, 6.6, .26))):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        trunk.append(el(f"rib{i}", (1.62*s, (h0+h1)/2, 1.62*c), (2*r+.5, h1-h0, 2*r+.5), STEM2 if i % 2 else STEM, blend=.25))
    def floret(n, c, rr, seed, col, gc):
        """A core with a crown of round lumps, each with three grains that break its outline."""
        r = random.Random(seed); kids = [el("core", (0, -.1, 0), (rr*1.62, rr*1.3, rr*1.62), col)]
        for i in range(17):
            h = 1-(i+.35)/17*1.12; q = math.sqrt(max(0, 1-h*h)); a = i*2.39996+r.uniform(-.2, .2); d = rr*r.uniform(.56, .74); o = rr*.80
            p = V(o*q*math.cos(a), o*.86*h+.05, o*q*math.sin(a)); kids.append(el(f"lump{i}", p, (d, d*.88, d), gc if i % 3 else col))
            u = unit(p)
            for k in range(3):
                w = unit(u+V(*(r.uniform(-.75, .75) for _ in range(3)))); g = d*r.uniform(.30, .44)
                kids.append(el(f"grain{i}_{k}", p+w*d*.40, (g, g, g), gc))
        return put(n, kids, c, euler(facing(unit(c-V(0, 4.6, 0)))))
    heads = [((.2, 13.0, -.2), 3.5), ((4.1, 11.0, 1.1), 2.9), ((.9, 10.8, 4.0), 2.75), ((-3.5, 11.3, 2.2), 3.0), ((-4.0, 10.2, -2.0), 2.55), ((.1, 10.9, -4.0), 2.95), ((3.5, 10.0, -2.7), 2.4)]
    out = []
    for i, (c, rr) in enumerate(heads):
        c = V(*c)
        if i: trunk.append(tube(f"branch{i}", [(c[0]*.1, 4.6, c[2]*.1, 1.35), (c[0]*.95, c[1]-1.2, c[2]*.95, .95)], STEM, .5))
        out.append(floret(f"floret{i}", c, rr, 40+i*7, HEAD if i % 2 else HEAD2, GRAIN if i % 2 else GRAIN2))
    return "Mass: a pale ribbed trunk cut flat below, forking into six branches; seven unlike domed florets leaning outward, each a core with round lumps.", tags("broccoli"), [lay("Vegetable", trunk+out, .7)]


@piece("everyday/props/nature/dandelion", "c03")
def dandelion():
    from redo24 import el, tube, put, turn, lay, tags, lathe_y, sub, V, R
    YE, YE2, YE3, GR, GR2, STEM, SEED, SEED_C, SO, SO2 = "#ffcf0a", "#f6b400", "#ffde35", "#4c8c2c", "#3f7a25", "#8aa854", "#f1f0e8", "#8f7650", "#6b4628", "#543419"
    rng = random.Random(7)
    soil = [lathe_y("mound", [(5.2, 0), (5.35, .3), (4.4, 1.0), (2.6, 1.55), (0, 1.75)], SO)]
    for i in range(10):
        a = i*2.4; r = 1.6+3.0*((i*7) % 10)/10
        soil.append(box(f"crumb{i}", R((r*math.sin(a), max(.25, 1.75-.055*r*r-.08), r*math.cos(a))), R((rng.uniform(.5, .9), rng.uniform(.3, .6), rng.uniform(.5, .9))), SO2 if i % 2 else SO, rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), 0], round=.55))
    def leaf(n, ln, col):
        """Along +z: a flat blade, a pale rib and four pairs of teeth swept back to the base, each one flat prism."""
        kids = [el("blade", (0, 0, ln*.45), (ln*.18, .46, ln*.90), col), S("cylinder", "tip", R((0, 0, ln*.84)), R((ln*.25, .42, ln*.32)), col, round=.3), el("rib", (0, .16, ln*.45), (.32, .36, ln*.86), "#a9c46a")]
        for j, (u, w) in enumerate(((.22, .15), (.38, .20), (.54, .25), (.70, .26))):
            kids.append(S("prism", f"tooth{j}", R((ln*w*.36, 0, ln*u)), R((ln*w*.72, .44, ln*w*1.05)), col, rotate=[0, 62, 0], mirror="x"))
        return grp(n, kids)
    plant = [put(f"leaf{i}", [put("up", [leaf("blade", ln, col)], rotate=(-lift, 0, 0))], (.3*math.sin(math.radians(yaw)), 1.5, .3*math.cos(math.radians(yaw))), (0, yaw, 0))
             for i, (yaw, ln, lift, col) in enumerate(((12, 12, 8, GR), (68, 10.5, 24, GR2), (118, 11.5, 10, GR), (178, 10, 28, GR2), (232, 12, 9, GR), (298, 11, 20, GR2)))]
    fh, sh = V(-4.4, 15.5, 1.2), V(5.0, 19.8, -1.2)
    plant += [tube("stem_flower", [(-.3, 1.3, .2, .34), (-2.4, 7.5, .9, .33), (*(fh+V(.05, -1.0, -.2)), .29)], STEM), tube("stem_seed", [(.4, 1.3, -.2, .33), (3.0, 9, -.9, .31), (*(sh+V(0, -.5, 0)), .25)], STEM)]
    head = [el("heart", (0, .1, 0), (2.6, 1.3, 2.6), YE2)]
    for i, (n, ln, lift, col) in enumerate(((16, 3.0, 4, YE), (15, 2.8, 17, YE3), (13, 2.45, 31, YE), (11, 2.0, 46, YE3), (8, 1.5, 63, YE2))):
        head.append(turn(f"ring{i}", [put("up", [box("petal", [0, 0, .3+ln/2], [.62-.05*i, .13, ln], col, round=.6)], (0, .10*i, 0), (-lift, 0, 0))], n, phase=i*23))
    cup = [el("receptacle", (0, -.45, 0), (1.7, 1.5, 1.7), GR2), turn("bracts", [el("bract", (1.0, -.35, 0), (1.3, .22, .5), GR, rotate=[0, 0, 28])], 9)]
    flower = [put("flower", [grp("big", head, size=1.42)], fh, (22, 0, -8))]
    plant.append(put("flower_cup", [grp("big", cup, size=1.35)], fh, (22, 0, -8)))
    # the clock: each parachute is a stalk and three crossed rays
    seeds = [el("core", (0, 0, 0), (1.7, 1.6, 1.7), SEED_C)]
    for i, (lat, n) in enumerate(((90, 1), (58, 6), (27, 10), (-4, 11), (-35, 9), (-64, 5))):
        kids = [cyl("stalk", [0, 1.4, 0], .10, 2.0, "#d8d3bf"), *[box(f"ray{k}", [0, 2.42, 0], [1.42, .17, .19], SEED, round=.5, rotate=[0, 60*k, 0]) for k in range(3)]]
        seeds.append(turn(f"lat{i}", [put("out", kids, rotate=(0, 0, lat-90))], n, phase=i*19))
    seed = [put("clock", [grp("big", seeds, size=1.12)], sh)]
    plant.append(el("seed_cup", sh+V(0, -.6, 0), (1.1, .8, 1.1), GR2))
    small = lambda k: [grp("whole", k, size=.87)]
    return "Mass: a dandelion 25 cm tall: six toothed leaves flat on a crumbly mound, a yellow head of five layers of petals, a seed clock of parachutes on a core.", tags("dandelion"), [lay("Flower", small(flower), .6), lay("Plant_seeds", small(seed), .8), lay("Plant", small(plant), .7), lay("Soil", small(soil), .95)]


@piece("everyday/props/nature/hay_bale", "c03")
def hay_bale():
    from redo20 import meta, DIRS, P, oval, rod, bx, r5
    rnd = random.Random(7); C = ["#f0d176", "#e3bd5a", "#f8e097", "#cfa748", "#fdeaae"]; BASE, DEEP = "#e6c263", "#cda648"
    W, H, D = 1.12, .50, .58
    # five flakes of unlike size, the cords pull in between them
    xs, straw = [-.57, -.29, -.09, .10, .27, .57], []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        dy, dz, ry = rnd.uniform(-.018, .012), rnd.uniform(-.014, .014), rnd.uniform(-1.6, 1.6)
        straw.append(box(f"flake{i}", P((a+b)/2, (H+dy)/2, 0), P(b-a+.012, H+dy, D+dz), BASE, round=.24, rotate=[0, ry, ry*.4]))
    straw.append(bx("heart", -.5, .5, .03, H-.05, -D/2+.04, D/2-.04, DEEP, round=.05))
    free = lambda x: min(abs(x-.27), abs(x+.29)) > .045
    # wisps lying in the faces, and straws that stand off them, spread evenly: one in each cell of a grid
    def face(nu, nv, at, um, vm, wisp):
        for i in range(nu):
            for j in range(nv):
                u, v = um*(2*(i+rnd.random())/nu-1), vm*(2*(j+rnd.random())/nv-1); p, d, q = at(u, v, rnd)
                l = math.sqrt(sum(x*x for x in d)); d = [x/l for x in d]; m = rnd.uniform(.8, 1.3); h = (.085 if wisp else .060)*m; lift = .004 if wisp else rnd.uniform(.012, .035)
                a, b = [p[k]-d[k]*h for k in range(3)], [p[k]+d[k]*h+q[k]*lift for k in range(3)]
                if not (free(a[0]) and free(b[0])) or (a[0] < -.29) != (b[0] < -.29) or (a[0] < .27) != (b[0] < .27): continue
                straw.append(rod(f"w{len(straw)}", a, b, .0125*m if wisp else .0062, C[rnd.randrange(5)] if not wisp else [BASE, C[1], C[0], DEEP][rnd.randrange(4)]))
    top = lambda u, v, r: ((u, H-.006, v), (r.uniform(-.6, .6), 0, 1), (0, 1, 0))
    sides = [lambda u, v, r, s=s: ((u, H/2+v, s*(D/2-.006)), (r.uniform(-.45, .45), 1, 0), (0, 0, s)) for s in (1, -1)]
    ends = [lambda u, v, r, s=s: ((s*(W/2+.008), H/2+v, u), (0, r.uniform(-1, 1), r.uniform(-1, 1)), (s, 0, 0)) for s in (1, -1)]
    face(16, 4, top, .55, .21, True); face(11, 3, top, .53, .22, False)
    for f in sides: face(15, 3, f, .55, .125, True); face(9, 3, f, .53, .155, False)
    for f in ends: face(5, 4, f, .22, .135, True); face(4, 3, f, .22, .18, False)
    # loose straws along the edges
    for sz in (1, -1):
        for k in range(9):
            x = -.5+k*.125+rnd.uniform(-.03, .03)
            if free(x): straw.append(rod(f"edge{sz}{k}", P(x, H-.03, sz*(D/2-.03)), P(x+rnd.uniform(-.06, .06), H+rnd.uniform(-.02, .06), sz*(D/2+rnd.uniform(.02, .06))), .0072, C[k % 5]))
    for sx in (1, -1):
        for k in range(7):
            z = -.24+k*.08; straw.append(rod(f"end{sx}{k}", P(sx*.53, H-.03, z), P(sx*(.57+rnd.uniform(.02, .06)), H+rnd.uniform(-.03, .05), z+rnd.uniform(-.05, .05)), .0072, C[k % 5]))
            straw.append(rod(f"low{sx}{k}", P(sx*.53, .04, z), P(sx*(.57+rnd.uniform(.02, .07)), rnd.uniform(.012, .06), z+rnd.uniform(-.05, .05)), .0072, C[(k+2) % 5]))
    cords = []
    for i, sx in enumerate((-.29, .27)):
        cords += [grp(f"cord{i}", [bx("o", sx-.011, sx+.011, .003, H+.004, -D/2-.004, D/2+.004, "#8a6236", round=.5), bx("i", sx-.1, sx+.1, .022, H-.015, -D/2+.015, D/2-.015, "#8a6236", mode="sub")]),
                  oval(f"knot{i}", (sx, H+.008, .08), .036, .028, .036, "#6c4c2b"), rod(f"tail{i}", (sx, H+.008, .08), (sx+.045, H+.022, .13), .007, "#7c5a35"), rod(f"tail_{i}", (sx, H+.008, .08), (sx-.03, H+.020, .14), .007, "#7c5a35")]
    return "Rectangular hay bale: five uneven flakes held by two knotted cords, broad wisps lying in every face and loose straws along the edges.", meta(DIRS["hay_bale"]), [L("Straw", straw, .9), L("Rope", cords, .9)]


if __name__ == "__main__":
    from animal_kit import clean
    from lib import points
    for name in sys.argv[1:] or OUT:
        fn, path, cand = OUT[name]; about, tags, layers = fn(); d = ROOT/path/"candidates"/(cand+".json")
        tags.pop("scale", None); d.write_text(json.dumps(clean({"about": about, "tags": tags, "layers": layers}), indent=1, default=float), encoding="utf-8")
        print(name, cand, sum(points(s) for l in layers for s in l["shapes"]), "points")
