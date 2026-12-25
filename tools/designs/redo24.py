"""REDO24: acorn, dandelion, lily, raspberry, lime, plum; chili, raisins, cinnamon, brownie, marshmallow, raw steak; rice bowl and mountain repairs.
Usage: python tools/designs/redo24.py [name ...]   (writes the candidate; no name: all)
All but the mountain are drawn in cm inside one group of size .01 per layer."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L, almond
from he01 import R, euler, rot, curve
from people import unit, V, spl
from redo15 import Field, el, sub, tube, inlay, lathe_y, pinterp, leaf, cloud
from redo10 import poly, plane
from redo12 import hull

DIRS = dict(acorn="everyday/props/nature/acorn", dandelion="everyday/props/nature/dandelion", lily="everyday/props/nature/lily",
            mountain="everyday/props/nature/mountain", **{n: "food/props/food/"+n for n in
            ("raspberry", "lime", "plum", "chili_pepper", "raisins", "cinnamon", "brownie", "marshmallow", "raw_steak", "rice_bowl")})
CAND = {n: "c02" for n in DIRS}; CAND.update(mountain="c03", rice_bowl="c03")
OUT = {}
def piece(f): OUT[f.__name__] = f; return f

def tags(n):
    t = json.loads((ROOT / DIRS[n] / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t
def lay(n, shapes, rough, y=0.0, metal=0):
    return L(n, [grp(n+"_g", shapes, at=[0, round(y*.01, 5), 0], size=.01)], rough, metal)
def put(n, kids, at=(0, 0, 0), rotate=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=R(rotate), **k)
def turn(n, kids, count, at=(0, 0, 0), phase=0, **k):
    """`count` copies of kids round the vertical axis."""
    return grp(n, kids, at=R(at), rotate=[0, round(phase, 3), 0], repeat=rad(count, 0, "y"), **k)

def lowest(shapes, x0, x1, z0, z1, n=36):
    """Lowest point of a set of shapes, by rays from below."""
    F = Field(shapes); best = 99.0
    for x in np.linspace(x0, x1, n):
        for z in np.linspace(z0, z1, n):
            y = -12.0
            while y < min(best, 14):
                e = F(np.array([x, y, z]))
                if e < .004: best = min(best, y); break
                y += max(e*.7, .004)
    return best

def basis(z, x):
    z = unit(V(z)); x = V(x); x = unit(x-z*(x@z)); return np.column_stack([x, np.cross(z, x), z])

def strip(n, pts, wide, widths, th, c, brush="cube", over=.12, rnd=.5, blend=.03, **k):
    """A band along pts: one flat box (or ellipsoid) per step, its width along `wide`."""
    kids = []
    if not isinstance(widths, (list, tuple)): widths = [widths]*(len(pts)-1)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); d = b-a; l = float(np.linalg.norm(d))
        kw = dict(rotate=euler(basis(d, wide)), blend=blend)
        if brush == "cube": kw["round"] = rnd
        kids.append(S(brush, f"{n}{i}", R((a+b)/2), R((widths[i], th, l*(1+over)+th*.6)), c, **kw))
    return grp(n, kids, **k)

# ================================================================ acorn
@piece
def acorn():
    NUT, LINE, TIP, CUP, SC, SC2, STK = "#b4722e", "#94591f", "#5a3818", "#8a6234", "#a97f48", "#98703d", "#6b4a26"
    prof = [(0, 0), (.3, .06), (.58, .26), (.8, .62), (.88, 1.1), (.87, 1.6), (.74, 2.0), (.4, 2.25), (0, 2.3)]
    nut = [lathe_y("nut", prof, NUT),
           tube("point", [(0, .18, 0, .17), (0, 0, 0, .09), (.01, -.13, 0, .035)], TIP, .05)]
    for v, (a0, y0, y1) in enumerate(((0, .2, 1.75), (13, .45, 1.6), (26, .3, 1.7))):
        a = math.radians(a0)
        pts = []
        for j, y in enumerate(np.linspace(y0, y1, 6)):
            r = pinterp(prof, y)-.004
            pts.append((r*math.sin(a), y, r*math.cos(a), (.004, .012, .016, .016, .012, .004)[j]))
        nut.append(turn(f"lines{v}", [tube("line", pts, LINE)], 9))
    cprof = [(.9, 1.66), (1.03, 1.85), (1.02, 2.15), (.86, 2.5), (.55, 2.76), (.2, 2.9), (0, 2.92)]
    cup = [lathe_y("cup", cprof, CUP),
           grp("rim", [cyl("o", [0, 1.71, 0], 1.08, .24, SC2, round=.9), cyl("i", [0, 1.71, 0], .8, 1, SC2, mode="sub")])]
    rows = ((1.84, 17, .42, .36), (2.05, 17, .42, .36), (2.26, 15, .42, .35), (2.46, 13, .40, .34), (2.64, 10, .38, .31), (2.79, 7, .34, .27))
    for i, (y, n, w, h) in enumerate(rows):
        r = pinterp(cprof, y)
        dr = (pinterp(cprof, y+.06)-pinterp(cprof, y-.06))/.12
        nr = unit(V(0, -dr, 1.0)); up = unit(np.cross(nr, V(1, 0, 0)))
        M = np.column_stack([V(1, 0, 0), up, nr])
        p = V(0, y, r)+nr*.0
        cup.append(turn(f"row{i}", [el("scale", p, (w*1.04, h*1.06, .14), SC if i % 2 else SC2, rotate=euler(M)),
                                    el("keel", p+nr*.055-up*.02, (w*.42, h*.62, .11), SC, rotate=euler(M), blend=.04)], n, phase=i*360/n*.55+i*7))
    cup.append(tube("stalk", [(0, 2.8, 0, .24), (.02, 3.05, 0, .18), (.14, 3.28, .02, .17), (.36, 3.42, .04, .2)], STK, .06))
    cup.append(el("stalk_end", (.38, 3.43, .04), (.36, .24, .36), "#a5814c", rotate=[0, 0, -55], blend=.02))
    tilt = [8, 20, -60]
    test = [put("t", [lathe_y("nut", prof, NUT), lathe_y("cup", [(.9, 1.66), (1.15, 1.85), (1.14, 2.15), (.98, 2.5), (.66, 2.8), (0, 3.0)], CUP)], rotate=tilt)]
    low = lowest(test, -1, 3.5, -1.5, 1.5)
    at = (-1.1, -low-.02, 0)
    about = "Mass: a lathed nut and a lathed cup, lying tipped. Cup: six rows of keeled scales, each a radial repeat shifted against the row below, a thick rim and a bent stalk. Nut: fine lengthwise lines and a small pointed tip."
    return about, tags("acorn"), [lay("Fruit", [put("turned", [put("tipped", nut, at, tilt)], rotate=(0, 68, 0))], .32), lay("Wood", [put("turned_cup", [put("tipped_cup", cup, at, tilt)], rotate=(0, 68, 0))], .85)]

# ================================================================ dandelion
@piece
def dandelion():
    YE, YE2, YE3, GR, GR2, STEM, SEED, SEED_C, SO, SO2 = "#ffcf0a", "#f6b400", "#ffde35", "#4c8c2c", "#3f7a25", "#8aa854", "#f1f0e8", "#8f7650", "#6b4628", "#543419"
    soil = [lathe_y("mound", [(5.2, 0), (5.35, .3), (4.4, 1.0), (2.6, 1.55), (0, 1.75)], SO)]
    rng = random.Random(7)
    for i in range(18):
        a = i*2.4; r = 1.2+3.6*((i*7) % 18)/18
        soil.append(box(f"crumb{i}", R((r*math.sin(a), max(.25, 1.75-.055*r*r-.08), r*math.cos(a))), R([rng.uniform(.4, .9)]*1+[rng.uniform(.3, .6), rng.uniform(.4, .9)]),
                        SO2 if i % 2 else SO, rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), rng.uniform(-30, 30)], round=.55, blend=.12))
    plant = []
    def jagged(n, ln, col):
        """A leaf in the x-y plane along +y: narrow blade, pointed teeth swept back toward the base, broad end tip."""
        kids = [almond("blade", [0, ln*.52, 0], ln*.055, ln*.5, .34, col),
                poly("tip", [(0, ln*.66), (ln*.15, ln*.79), (0, ln*1.02)], -.16, .16, col, mirror="x"),
                tube("rib", [(0, 0, .05, .17), (0, ln*.45, .09, .11), (0, ln*.93, .07, .04)], "#a9c46a")]
        for j, (u, reach, back, half) in enumerate(((.24, .12, .10, .075), (.40, .16, .12, .085), (.57, .20, .13, .095), (.73, .22, .12, .095))):
            y = ln*(u+rng.uniform(-.025, .025)); x = ln*reach*rng.uniform(.85, 1.1)
            kids.append(poly(f"tooth{j}", [(0, y-ln*half), (x, y-ln*back), (0, y+ln*half)], -.15, .15, col, mirror="x"))
        return grp(n, kids)
    for i, (yaw, ln, lift, col) in enumerate(((12, 12, 8, GR), (68, 10.5, 22, GR2), (118, 11.5, 10, GR), (178, 10, 26, GR2), (232, 12, 9, GR), (298, 11, 18, GR2))):
        a = math.radians(yaw); r0 = .4
        plant.append(put(f"leaf{i}", [put("flat", [jagged("blade", ln, col)], rotate=(-90+lift, 0, 0))], (r0*math.sin(a+math.pi), 1.72-(0 if lift > 6 else .05), r0*math.cos(a+math.pi)), (0, yaw, 0)))
        plant.append(tube(f"root{i}", [(0, 1.4, 0, .35), (-.9*math.sin(a), 1.75, -.9*math.cos(a), .2)], STEM, .1))
    fh, sh = V(-4.4, 15.5, 1.2), V(5.0, 19.8, -1.2)
    plant += [tube("stem_flower", [(-.3, 1.3, .2, .34), (-1.6, 5, .8, .34), (-3.5, 10, 1.0, .32), (*(fh+V(.05, -1.4, -.25)), .29)], STEM),
              tube("stem_seed", [(.4, 1.3, -.2, .33), (2.0, 6, -.5, .32), (4.3, 12, -1.3, .3), (*(sh+V(0, -.5, 0)), .25)], STEM),
              grp("broken", [tube("stem_broken", [(.2, 1.3, .6, .42), (1.3, 4.0, 2.2, .4), (1.7, 6.2, 2.6, .4)], STEM),
                             box("cut", [1.75, 7.2, 2.62], [2, 2, 2], "#b9cf86", mode="sub", rotate=[0, 0, -10]),
                             tube("bore", [(1.62, 5.3, 2.5, .2), (1.75, 6.5, 2.65, .22)], "#3d5a22", mode="sub")])]
    # flower: green cup, then layers of narrow petals
    cup = [el("receptacle", (0, -.45, 0), (1.7, 1.5, 1.7), GR2),
           turn("bracts", [tube("bract", [(.55, -.55, 0, .26), (1.2, -.05, 0, .14), (1.55, .55, 0, .03)], GR)], 12),
           turn("bracts_low", [tube("bract", [(.45, -.85, 0, .2), (1.1, -1.1, 0, .12), (1.45, -1.55, 0, .03)], GR2)], 9, phase=15)]
    head = [el("heart", (0, .05, 0), (2.2, 1.1, 2.2), YE2)]
    rings = ((26, 2.75, .35, 2, YE), (24, 2.55, .55, 13, YE3), (22, 2.2, .65, 25, YE), (19, 1.9, .55, 40, YE3), (15, 1.55, .45, 55, YE), (11, 1.2, .35, 68, YE2), (7, .95, .15, 80, YE2))
    for i, (n, ln, r0, lift, col) in enumerate(rings):
        kids = []
        for k, (da, f) in enumerate(((0, 1.0), (.47, .87))):
            petal = [box("strap", [0, 0, r0+ln*f/2], [.24, .12, round(ln*f, 3)], col, round=.9),
                     box("end", [0, .03, r0+ln*f*.82], [.30, .11, round(ln*f*.36, 3)], col, round=.9, blend=.08)]
            kids.append(put(f"petal{k}", [put("up", petal, rotate=(-lift-k*4, 0, 0))], (0, .09*i+.03*k, 0), (0, da*360/n, 0)))
        head.append(turn(f"ring{i}", kids, max(4, n//2+2), phase=i*23))
    flower = [put("flower", [grp("big", head, size=1.42)], fh, (22, 0, -8))]
    plant.append(put("flower_cup", [grp("big", cup, size=1.35)], fh, (22, 0, -8)))
    # seed head: parachutes on a core, ring by ring
    seeds = [el("core", (0, 0, 0), (1.5, 1.4, 1.5), SEED_C)]
    for i, (lat, n) in enumerate(((88, 1), (62, 8), (36, 13), (10, 16), (-16, 15), (-42, 11), (-66, 6))):
        kids = [box("achene", [0, .95, 0], [.17, .55, .17], SEED_C, round=.8),
                tube("beak", [(0, .5, 0, .07), (0, 2.25, 0, .11)], "#d8d3bf"),
                el("hub", (0, 2.28, 0), (.3, .2, .3), SEED),
                turn("rays", [tube("ray", [(0, 2.27, 0, .12), (.33, 2.4, 0, .11), (.66, 2.63, 0, .1)], SEED)], 6)]
        seeds.append(turn(f"lat{i}", [put("out", kids, rotate=(0, 0, lat-90))], n, phase=i*19))
    seed = [put("clock", [grp("big", seeds, size=1.12)], sh)]
    plant.append(el("seed_cup", sh+V(0, -.6, 0), (1.1, .8, 1.1), GR2))
    plant.append(turn("seed_bracts", [tube("bract", [(.3, -.6, 0, .18), (.8, -1.2, 0, .1), (.85, -1.95, 0, .03)], GR)], 8, at=sh))
    t = tags("dandelion")
    about = "Mass: a dandelion 25 cm tall: six jagged leaves flat on a crumbly mound, a yellow head of seven layers of narrow petals, a seed clock of parachutes (stalk, seven rays) on a core, and a broken hollow stem showing its bore."
    small = lambda k: [grp("whole", k, size=.87)]
    return about, t, [lay("Flower", small(flower), .6), lay("Plant_seeds", small(seed), .8), lay("Plant", small(plant), .7), lay("Soil", small(soil), .95)]

# ================================================================ lily
@piece
def lily():
    W, W2, RIB, PINK, PINK2, GR, GR2, STEM, FIL, ANTH, SO, SO2 = "#f8f5ee", "#efece2", "#dfe8b8", "#e6628c", "#d94f7c", "#3f8a30", "#316f26", "#5e8f38", "#d8e6a0", "#b2501c", "#6b4628", "#543419"
    soil = [lathe_y("mound", [(10.5, 0), (10.9, .7), (9.0, 2.4), (5, 3.6), (0, 4.1)], SO)]
    rng = random.Random(5)
    for i in range(16):
        a = i*2.4; r = 2.5+7*((i*7) % 16)/16
        soil.append(box(f"crumb{i}", R((r*math.sin(a), max(.6, 4.1-.031*r*r-.2), r*math.cos(a))), R((rng.uniform(.9, 2), rng.uniform(.7, 1.3), rng.uniform(.9, 2))),
                        SO2 if i % 2 else SO, rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), rng.uniform(-30, 30)], round=.55, blend=.25))
    # one petal in the (z out, y along the flower's axis) plane: trumpet that curls back
    path = [(.8, 0), (1.6, 2.6), (2.7, 4.9), (4.3, 6.8), (6.3, 8.1), (8.5, 8.4), (10.3, 7.6), (11.4, 6.1)]
    def blade(n, path, wide, halfw, strands, r, cup, col):
        """A smooth broad leaf or petal: splines side by side along `path`, meeting at both ends."""
        path = np.array(path, float)
        m = len(path); wide = unit(V(wide)); kids = []; frame_ = []
        for i, p in enumerate(path):
            d = unit(path[min(i+1, m-1)]-path[max(i-1, 0)]); nr = np.cross(d, wide)
            if nr[1] < 0: nr = -nr
            t = i/(m-1); frame_.append((p, nr, max(.0, math.sin(math.pi*min(1, t*.93+.035)**.95))**.9))
        for k in range(strands):
            q = -1+2*k/(strands-1)
            kids.append(tube(f"strand{k}", [(*(p+wide*q*halfw*w+nr*cup*q*q*halfw*w), r*(.35+.65*w)) for p, nr, w in frame_], col, .8 if k else 0))
        return grp(n, kids), frame_
    def petal(n, fw, col, reach):
        g, fr = blade("surface", [(0, y*reach, z*reach) for z, y in path], (1, 0, 0), 2.5*fw, 7, .55, .22, col)
        def line(nm, c, r, lift):
            m = len(fr)
            return tube(nm, [(*(p+nr*lift), r*(.45+.55*w)) for p, nr, w in fr[1:m-1]], c, .12)
        return grp(n, [g, line("rib", RIB, .34, .2), line("stripe", PINK, .28, .42)])
    bloom = [turn("outer", [petal("petal", .82, W2, 1.0)], 3),
             turn("inner", [put("lift", [petal("petal", 1.06, W, .96)], (0, .35, 0), (3, 0, 0))], 3, phase=60),
             el("throat", (0, 1.0, 0), (2.3, 3.2, 2.3), RIB, blend=.5)]
    stamens = []
    for i in range(6):
        a = math.radians(60*i+22); s, c = math.sin(a), math.cos(a); r = 3.3+rng.uniform(-.4, .5); h = 9.6+rng.uniform(-.8, .9)
        stamens.append(tube(f"filament{i}", [(.3*s, 1.5, .3*c, .3), (.9*s, 6, .9*c, .27), (r*s, h, r*c, .26)], FIL))
        stamens.append(el(f"anther{i}", (r*s, h+.1, r*c), (1.7, .55, .6), ANTH, rotate=[0, 60*i+22+rng.uniform(-30, 30), 0]))
    stamens.append(tube("style", [(0, 1.5, 0, .3), (.3, 7, .4, .24), (.9, 11.2, 1.1, .2)], "#c5d880"))
    for i in range(3):
        a = math.radians(120*i)
        stamens.append(el(f"stigma{i}", (.9+.35*math.sin(a), 11.35, 1.1+.35*math.cos(a)), (.6, .5, .6), "#a8c255", blend=.2))
    head_at, lean = V(.5, 46, 1.0), (52, 14, 0)
    Mh = rot(lean)
    flower = [put("bloom", [grp("big", bloom+stamens, size=1.22)], head_at, lean)]
    # bud on its own stalk
    bud_at = V(-7.0, 49.5, -.5)
    bud = [lathe_y("bud", [(0, 0), (.8, .3), (1.35, 2.0), (1.9, 5.0), (1.75, 7.2), (.9, 9.0), (.25, 9.9), (0, 10.0)], "#e9eccb"),
           turn("folds", [tube("fold", [(.75, .6, 0, .12), (1.35, 2.2, 0, .22), (1.86, 5.0, 0, .24), (1.7, 7.2, 0, .2), (.85, 9.0, 0, .12), (0, 10.05, 0, .1)], "#cfdc9c")], 3),
           turn("bud_stripes", [tube("stripe", [(1.3, 2.4, 0, .06), (1.9, 5.0, 0, .2), (1.72, 7.2, 0, .18), (.9, 8.95, 0, .05)], "#e98aa8")], 3, phase=60)]
    flower.append(put("bud_head", bud, bud_at, (0, 0, 17)))
    neck = head_at+Mh@V(0, .4, 0)
    plant = [tube("stem", [(0, 3.0, 0, .85), (.6, 14, -.4, .72), (.4, 28, -1.6, .66), (-.1, 39, -1.8, .62), (*(head_at-Mh@V(0, 3.0, 0)), .62), (*neck, .75)], STEM),
             el("ovary", head_at-Mh@V(0, .6, 0), (2.0, 3.0, 2.0), STEM, rotate=list(lean), blend=.4),
             tube("bud_stalk", [(.0, 34, -1.6, .55), (-3.6, 41, -1.2, .45), (-6.4, 46.5, -.7, .4), (*(bud_at+V(-.02, .3, 0)), .42)], STEM)]
    for i, (y, x, z, yaw, pitch, ln, w, col) in enumerate(((5.0, .2, 0, 20, 58, 25, 2.5, GR), (6.0, .1, 0, 165, 52, 23, 2.4, GR2), (4.5, 0, 0, 262, 40, 20, 2.3, GR),
                                                             (14, .6, -.4, 318, 46, 19, 2.1, GR2), (20, .6, -.9, 120, 48, 18, 2.0, GR), (28, .4, -1.6, 0, 34, 16, 1.8, GR2),
                                                             (35, .1, -1.7, 200, 40, 13, 1.5, GR))):
        a, e = math.radians(yaw), math.radians(pitch)
        d = V(math.cos(a)*math.cos(e), math.sin(e), -math.sin(a)*math.cos(e)); side = V(math.sin(a), 0, math.cos(a))
        o = V(x, y, z)
        pts = [o+d*ln*t-V(0, ln*.30*t*t, 0) for t in (0, .2, .4, .6, .8, 1.0)]
        g, fr = blade("leaf_blade", pts, side, w*.8, 5, .55, .3, col)
        plant.append(grp(f"leaf{i}", [g, tube("midrib", [(*(p+nr*.3), .24*(.4+.6*q)) for p, nr, q in fr[:-2]], "#6fa54a", .1)]))
    about = "Mass: a lily 60 cm tall. A trumpet of three outer and three wider inner petals curling back, each with a raised mid rib, a pink stripe and freckles; six long stamens with anthers and a three-lobed stigma, a closed bud, slender folded leaves on the stem and a soil mound."
    return about, tags("lily"), [lay("Flower", flower, .55), lay("Plant", plant, .65), lay("Soil", soil, .95)]

# ================================================================ raspberry
@piece
def raspberry():
    C1, C2, DK, G, G2 = "#e22c58", "#d0244e", "#ab163c", "#5d8a2e", "#476f22"
    prof = [(0, .2), (.5, .28), (.86, .68), (1.0, 1.3), (.96, 1.85), (.72, 2.22), (0, 2.34)]
    rng = random.Random(14)
    body = [lathe_y("core", [(r*.85, y) for r, y in prof], DK), el("drupe_tip", (.04, .24, .02), (.56, .5, .56), C1, blend=.03)]
    for i, (y, n) in enumerate(((.38, 6), (.68, 10), (1.04, 12), (1.42, 13), (1.8, 12), (2.14, 10))):
        for j in range(n):
            a = 2*math.pi*(j+.5*(i % 2)+rng.uniform(-.13, .13))/n
            yy = y+rng.uniform(-.06, .06); r = pinterp(prof, yy)-.07+rng.uniform(-.03, .04); d = rng.uniform(.47, .57)*(.92 if i in (0, 5) else 1)
            body.append(el(f"drupe{i}_{j}", (r*math.sin(a), yy, r*math.cos(a)), (d, d*rng.uniform(.9, 1.05), d), C1 if (j*3+i) % 4 else C2, blend=.025))
    cap = [el("disc", (0, 2.4, 0), (1.05, .34, 1.05), G2)]
    for i in range(7):
        a = math.radians(360/7*i+rng.uniform(-12, 12)); s, c = math.sin(a), math.cos(a); l = rng.uniform(.85, 1.15)
        pts = [(.25*s, 2.45, .25*c, .17), (.85*l*s, 2.5, .85*l*c, .12), (1.22*l*s, 2.36+.1*(i % 2), 1.22*l*c, .07), (1.4*l*s, 2.55+.18*(i % 3), 1.4*l*c, .025)]
        cap.append(tube(f"sepal{i}", pts, G if i % 2 else G2, .04))
    cap.append(tube("stalk", [(0, 2.4, 0, .2), (.02, 2.85, 0, .12), (.2, 3.25, .05, .1), (.5, 3.45, .08, .12)], G, .08))
    tilt = [14, 0, 62]
    low = lowest([put("t", body, rotate=tilt)], -3, 1, -1.3, 1.3)
    at = (1.0, -low, 0)
    about = "Mass: one raspberry, 2.8 cm: a thimble of some sixty unlike drupelets in shifted rows over a core, lying tipped, with a green cap of curled sepals and a bent stalk."
    return about, tags("raspberry"), [lay("Fruit", [put("tipped", body, at, tilt)], .3), lay("Leaf", [put("tipped_cap", [grp("small", cap, at=[0, .84, 0], size=.66)], at, tilt)], .65)]

# ================================================================ lime
@piece
def lime():
    G, G2, RIND, PITH, SEG, SEG2 = "#62ae1e", "#4c9416", "#bfd86e", "#eef2c6", "#b4d24a", "#a6c73c"
    prof = [(0, -3.25), (.3, -3.17), (.55, -2.88), (1.45, -2.62), (2.2, -1.75), (2.52, -.4), (2.45, .8), (1.95, 1.95), (1.15, 2.65), (.55, 2.85), (.36, 3.05), (0, 3.13)]
    whole = [lathe_y("skin", prof, G), el("cheek", (.12, -.15, .08), (5.05, 4.6, 4.95), G, blend=.5),
             el("button", (0, -3.25, 0), (.55, .22, .55), "#8a8a32", blend=.04), el("button_c", (0, -3.34, 0), (.24, .14, .24), "#6b5a22")]
    half = [lathe_y("skin", [(0, -2.85), (.38, -2.78), (.6, -2.52), (1.55, -2.18), (2.2, -1.4), (2.46, -.4), (2.48, 0)], G)]
    half.append(cyl("albedo", [0, -.12, 0], 2.36, .36, RIND, round=.25))
    half.append(cyl("pith", [0, -.08, 0], 2.14, .36, PITH, round=.25))
    wedge = []
    for k, (da, col) in enumerate(((0, SEG), (36, SEG2))):
        pts = [(.28, .06), (.28, -.06), (.9, -.28), (1.6, -.5), (1.95, -.36), (2.04, 0), (1.95, .36), (1.6, .5), (.9, .28)]
        wedge.append(put(f"seg{k}", [put("flat", [poly("outline", pts, -.2, .2, col)], rotate=(-90, 0, 0))], (0, -.01, 0), (0, da, 0)))
    half.append(turn("segments", wedge, 5))
    half.append(cyl("core", [0, .08, 0], .24, .32, PITH, round=.3))
    wt = [0, -28, -90]; ht = [36, -14, 0]
    lw = lowest([put("t", whole, rotate=wt)], -3.4, 3.4, -3, 3)
    lh = lowest([put("t", half[:1], rotate=ht)], -3, 3, -3, 3)
    about = "Mass: a whole lime lying, with its nipple ends and stalk button, and a half tilted to show the cut: skin, pale rind, pith, ten segments with fine juice sacs round a core."
    return about, tags("lime"), [lay("Fruit", [put("whole", whole, (-1.9, -lw, -1.1), wt), put("half", half, (1.95, -lh, .9), ht)], .34)]

# ================================================================ plum
@piece
def plum():
    P1, P2, DK = "#5d2364", "#6c2a68", "#2f0f36"
    prof = [(0, -2.5), (.95, -2.38), (1.75, -1.85), (2.24, -.8), (2.32, .25), (2.08, 1.35), (1.5, 2.12), (.7, 2.44), (0, 2.5)]
    def one(n, col):
        body = [lathe_y("body", prof, col), el("cheek", (.22, .0, .02), (4.6, 4.85, 4.6), col, blend=.3), el("cheek2", (-.28, -.08, -.05), (4.3, 4.7, 4.4), col, blend=.3)]
        F = Field(body)
        def on(az, e, lift):
            a, b = math.radians(az), math.radians(e); d = V(math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b))
            p, nr = F.hit(d*7, -d); return p+d*lift
        crease = [(*on(az, e, lf), r) for az, e, lf, r in ((0, 88, .04, .12), (1, 62, .12, .26), (3, 30, .16, .34), (3, -5, .18, .32), (1, -40, .17, .22), (0, -68, .08, .05))]
        body.append(sub(tube("crease", crease, col), blend=.85))
        body.append(sub(el("pit", (0, 2.75, 0), (1.3, 1.0, 1.3), DK), blend=.35))
        body.append(el("blossom", (0, -2.5, .05), (.18, .1, .18), "#8a6a4a"))
        return grp(n, body)
    a_t, b_t = [4, 14, -8], [-52, 38, 24]
    la = lowest([put("t", [lathe_y("body", prof, P1)], rotate=a_t)], -2.6, 2.6, -2.6, 2.6)
    lb = lowest([put("t", [lathe_y("body", prof, P1)], rotate=b_t)], -2.6, 2.6, -2.6, 2.6)
    A, B = V(-2.0, -la, -.5), V(2.3, -lb, .65)
    fruit = [put("standing", [one("plum", P1)], A, a_t), put("lying", [one("plum", P2)], B, b_t)]
    seat = A+rot(a_t)@V(0, 2.15, 0)
    stalk = [put("stalk", [tube("stalk", [(0, -.15, 0, .2), (.02, .65, 0, .14), (.3, 1.25, .03, .14), (.55, 1.5, .05, .18)], "#6e5024")], seat, a_t)]
    jp = seat+rot(a_t)@V(.08, .82, 0)
    lf = leaf("leaf", jp, 168, 12, 30, 4.0, 1.25, "#3f8a2e", "#8cbc58", sag=.1, t=.2)
    stone = el("pit_stub", B+rot(b_t)@V(0, 2.08, 0), (.4, .5, .4), "#7a5428", rotate=b_t)
    about = "Mass: two plums, one standing and one tipped over against it, each with a soft crease from the stalk pit and two unequal cheeks; a bent stalk and one folded leaf on the first."
    return about, tags("plum"), [lay("Fruit", fruit+[], .2), lay("Leaf", stalk+[lf, stone], .55)]

# ================================================================ chili
@piece
def chili_pepper():
    RED, G, G2 = "#d9130f", "#4f8f22", "#3c7318"
    pts = [(-6.5, 1.9, 3.0, .08), (-5.8, .85, 2.3, .3), (-4.3, .65, .95, .62), (-2.3, .9, -.15, .94), (-.2, 1.12, -.7, 1.18), (1.8, 1.3, -.65, 1.32), (3.4, 1.36, -.1, 1.25), (4.1, 1.38, .25, .95)]
    body = [tube("pod", pts, RED),
            tube("belly", [(1.0, 1.12, -.25, .98), (2.6, 1.25, -.35, 1.2), (3.6, 1.22, .05, .9)], RED, .45)]
    for i, (p, d, yaw) in enumerate((((.4, 2.35, -.1), (2.6, .45, .55), 8), ((-2.6, 1.82, .0), (1.9, .32, .4), 22), ((2.3, 1.2, 1.12), (2.2, .6, .4), -12), ((1.2, 1.5, -1.8), (2.4, .5, .5), 0))):
        body.append(sub(el(f"dent{i}", p, d, RED, rotate=[0, yaw, 9]), blend=.45))
    cap = [el("cushion", (4.22, 1.3, .25), (.85, 1.85, 1.85), G2, rotate=[0, -20, 6])]
    for i in range(6):
        a = math.radians(60*i+20); s, c = math.sin(a), math.cos(a)
        cap.append(tube(f"sepal{i}", [(4.3, 1.3+.55*s, .25+.55*c, .3), (3.95, 1.3+.92*s, .2+.92*c, .17), (3.35+.2*(i % 2), 1.25+1.12*s, .08+1.12*c, .05)], G2, .12))
    cap.append(tube("stalk", [(4.2, 1.3, .25, .55), (5.05, 1.55, .35, .34), (5.9, 2.15, .3, .27), (6.3, 3.05, .1, .25), (6.2, 3.75, -.15, .29)], G, .25))
    cap.append(el("stalk_end", (6.19, 3.82, -.17), (.5, .3, .5), "#a4a352", rotate=[0, 0, 8], blend=.05))
    low = lowest(body, -7, 4.5, -2.5, 3.6, 44)
    about = "Mass: one chili, a single bowed pod that swells and tapers unevenly to a fine point, with a few soft dents, a green six-pointed cap and a bent stalk."
    return about, tags("chili_pepper"), [lay("Vegetable", body, .18, -low), lay("Vegetable_stalk", cap, .55, -low)]

# ================================================================ raisins
@piece
def raisins():
    C1, C2, DEEP = "#5c2719", "#70331c", "#3f190f"
    rng = random.Random(6)
    def form(k, col):
        r = random.Random(20+k)
        lx, ly, lz = ((1.95, .9, 1.15), (1.7, .95, 1.0), (2.15, .82, 1.05))[k]
        kids = [el("body", (0, 0, 0), (lx, ly, lz), col),
                el("lump", (lx*.22, .05, r.uniform(-.1, .1)), (lx*.5, ly*1.05, lz*.9), col, blend=.25)]
        for i in range(5):
            a = math.radians(72*i+r.uniform(-12, 12)); pts = []
            for j, u in enumerate((-.46, -.2, .08, .32, .47)):
                f = math.sqrt(max(0, 1-(u*2)**2*.82))
                aa = a+(.13 if j % 2 else -.13)+r.uniform(-.12, .12)
                pts.append((u*lx, ly*.5*f*math.sin(aa)*1.04, lz*.5*f*math.cos(aa)*1.04, (.02, .052, .06, .048, .02)[j]))
            kids.append(sub(tube(f"fold{i}", pts, DEEP), blend=.09))
        return kids
    spots = []
    for n, r, y in ((9, 2.5, .45), (4, 1.15, .55), (1, 0, .9)):
        for i in range(n):
            a = 2*math.pi*(i+rng.uniform(-.2, .2))/n+r
            spots.append((r*math.sin(a)*1.06, y, r*math.cos(a)*.94, math.degrees(a)+rng.uniform(-30, 30)))
    for n, r, y in ((4, 1.6, 1.15), (1, .1, 1.3), (2, .75, 1.85)):
        for i in range(n):
            a = 2*math.pi*(i+rng.uniform(-.2, .2))/n+1.3*r
            spots.append((r*math.sin(a), y, r*math.cos(a), rng.uniform(0, 180)))
    kids = []
    for i, (x, y, z, yaw) in enumerate(spots):
        k = i % 3
        kids.append(put(f"raisin{i}", form(k, C2 if i % 4 == 1 else C1), (x, y, z), (rng.uniform(-40, 40) if y < 1 else rng.uniform(-90, 90), yaw, rng.uniform(-18, 18))))
    low = lowest(kids[:9], -4.5, 4.5, -4, 4, 30)
    about = "Mass: a low heap of 21 raisins, three unlike forms turned every way, each flattened and drawn into deep lengthwise folds."
    return about, tags("raisins"), [lay("Fruit", [grp("heap", kids, size=1.2)], .45, -low*1.2)]

# ================================================================ cinnamon
@piece
def cinnamon():
    BARK, IN, END = "#8e421a", "#a95a26", "#c4813f"
    rng = random.Random(9)
    def stick(n, ln):
        kids = [box("back", [0, -.58, 0], [ln, .17, 1.0], BARK, round=.5)]
        for sg in (1, -1):
            N = 17; pts = []
            for i in range(N+1):
                t = i/N; th = math.radians(-90+560*t); r = .56-.44*t
                cz = .5+.02*math.sin(th)
                pts.append((0, r*math.sin(th)*1.2, sg*(cz+r*math.cos(th)-.0)))
            for i in range(N):
                a, b = V(pts[i]), V(pts[i+1]); d = b-a; l = float(np.linalg.norm(d))
                turn_ = i/N
                x0 = -ln/2+(rng.uniform(-.08, .1)-turn_*.35 if turn_ > .35 else rng.uniform(-.03, .03))
                x1 = ln/2+(rng.uniform(-.1, .08)+turn_*.3*sg if turn_ > .35 else rng.uniform(-.07, .07))
                ang = math.degrees(math.atan2(d[1], d[2]))
                th_ = .17 if turn_ < .5 else .145
                kids.append(box(f"coil{sg}_{i}", R(((x0+x1)/2, (a[1]+b[1])/2, (a[2]+b[2])/2)), R((x1-x0, th_, l+th_*.75)), BARK if turn_ < .45 else IN,
                                rotate=[round(-ang, 2), 0, 0], round=.35, blend=.05))
        for k in range(3):
            a = math.radians(rng.uniform(20, 160))
            kids.append(box(f"grain{k}", [rng.uniform(-ln*.2, ln*.2), .02+.6*math.sin(a), .5+.6*math.cos(a) if k % 2 else -.5-.6*math.cos(a)], [rng.uniform(3, 6), .045, .06], "#7a3512", round=.5))
        return grp(n, kids)
    H = .72
    sticks = [put("left", [stick("s", 11.2)], (.25, H, 1.12), (0, 1.2, 0)), put("right", [stick("s", 10.8)], (-.3, H, -1.12), (0, -1.0, 0)),
              put("top", [stick("s", 11.5)], (.05, H+1.3, .02), (4, 3.5, 0))]
    RD, RD2 = "#c4151f", "#a80f18"
    def band(n, pts, w, c, wide=(1, 0, 0), t=.13):
        return strip(n, pts, wide, w, t, c, over=.18, rnd=.35, blend=.02)
    loop_ = [(0, -.02, z) for z in ()]
    ring_pts = [(0, y*1.16, z) for _, y, z in [(0, -.01, 1.75), (0, .12, 2.1), (0, .62, 2.3), (0, 1.14, 2.12), (0, 1.36, 1.7), (0, 1.45, 1.25), (0, 1.9, .7), (0, 2.34, .25), (0, 2.36, -.3), (0, 1.9, -.75), (0, 1.45, -1.25), (0, 1.36, -1.7), (0, 1.14, -2.12), (0, .62, -2.3), (0, .12, -2.1), (0, -.01, -1.75), (0, -.01, 0), (0, -.01, 1.75)]]
    cloth = [band("wrap", ring_pts, 1.3, RD), el("knot", (0, 2.86, 0), (.95, .6, .75), RD2)]
    for sg in (1, -1):
        lp = [(x, y+.34, z) for x, y, z in ((0, 2.52, .15*sg), (sg*.5, 3.1, .35*sg), (sg*1.35, 3.42, .55*sg), (sg*2.1, 3.18, .7*sg), (sg*2.25, 2.72, .72*sg), (sg*1.65, 2.48, .55*sg), (sg*.85, 2.45, .3*sg), (0, 2.48, .05*sg))]
        fine = [lp[0]]
        for q in curve(lp, 3):
            if np.linalg.norm(q-V(*fine[-1])) > .05: fine.append(tuple(q))
        w = np.interp(np.linspace(0, 1, len(fine)-1), [0, .2, .45, .75, 1], [.7, 1.15, 1.35, 1.15, .7])
        cloth.append(strip(f"loop{sg}", fine, (0, .7, 1), [float(v) for v in w], .2, RD, over=.3, rnd=.5, blend=.12))
    for sg, ex in ((1, 1.9), (-1, -1.1)):
        tl = [(.1*sg, 2.8, .2*sg), (ex*.45, 2.8, 1.1*sg), (ex*.75, 2.25, 1.85*sg), (ex*.95, 1.35, 2.45*sg), (ex*1.15, .3, 2.62*sg)]
        cloth.append(band(f"tail{sg}", tl, [.5, .65, .78, .88], RD2, wide=(1, 0, -.25*sg)))
    about = "Mass: three quills of bark 11 cm long, two below and one on top, each curled in from both sides into a double scroll with uneven ends; a red ribbon round all three with a knot, two loops and two tails."
    turned = lambda k: [grp("bundle", k, rotate=[0, 112, 0])]
    return about, tags("cinnamon"), [lay("Spice", turned(sticks), .85, .08), lay("Cloth", turned(cloth), .55, .08)]

# ================================================================ brownie
@piece
def brownie():
    MOIST, MOIST2, TOP, TOP2, PIT, NUT, NUT2 = "#4c2413", "#603019", "#8c502c", "#a06035", "#2a1006", "#d09a52", "#b67c38"
    rng = random.Random(11)
    U = lambda a, b: rng.uniform(a, b)
    def one(n, w, d, h):
        core = [box("crumb_block", [0, h/2-.15, 0], [w, h-.3, d], MOIST, round=.14)]
        for s, (ax, sg) in enumerate(((0, 1), (0, -1), (2, 1), (2, -1))):
            half_, other = (w/2, d) if ax == 0 else (d/2, w)
            for k in range(3):
                p = [0, U(.5, h-.8), 0]; p[ax] = sg*(half_+.62); p[2-ax] = U(-.38, .38)*other
                core.append(box(f"gouge{s}_{k}", R(p), R((U(1.5, 2.0), U(.7, 1.5), U(1.5, 2.0))), MOIST2, rotate=[U(-30, 30), U(-30, 30), U(-30, 30)], round=.5, mode="sub", blend=.35))
            for k in range(9):
                p = [0, U(.2, h-.5), 0]; p[ax] = sg*(half_+U(-.12, .1)); p[2-ax] = U(-.43, .43)*other
                core.append(box(f"crumb{s}_{k}", R(p), R((U(.45, 1.0), U(.35, .8), U(.45, 1.0))), MOIST2 if k % 3 else (TOP if k == 0 else MOIST),
                                rotate=[U(-40, 40), U(0, 90), U(-40, 40)], round=.35, blend=.1))
        crust = [box("crust", [0, h-.27, 0], [w+.1, .5, d+.1], TOP, round=.45),
                 el("swell", (U(-1, 1), h-.33, U(-1, 1)), (w*.7, .85, d*.65), TOP, blend=.5),
                 box("flake1", [-w*.23, h-.02, d*.2], [w*.42, .2, d*.4], TOP2, rotate=[U(-3, 3), U(0, 60), 4], round=.6, blend=.12),
                 box("flake2", [w*.26, h-.03, -d*.18], [w*.38, .2, d*.45], TOP2, rotate=[-3, U(0, 60), -4], round=.6, blend=.12)]
        for c, (a, b) in enumerate((((-.55, -.12), (.55, .1)), ((-.08, -.55), (.14, .55)), ((.06, .03), (.55, .42)), ((-.55, .3), (-.04, .0)), ((.05, -.2), (.55, -.34)))):
            pts = []
            for j in range(7):
                t = j/6
                x = (a[0]+(b[0]-a[0])*t)*w+(U(-.45, .45) if 0 < j < 6 else 0); z = (a[1]+(b[1]-a[1])*t)*d+(U(-.45, .45) if 0 < j < 6 else 0)
                pts.append((x, h+.14, z, (.13, .17, .23, .2, .23, .17, .13)[j]*(1 if c < 2 else .75)))
            crust.append(sub(tube(f"crack{c}", pts, PIT), blend=.1))
        return grp(n, core+[grp("top", crust)])
    def nuts(n, w, d, h, top):
        out = []
        for k in range(top+5):
            if k < top: p = (U(-.36, .36)*w, h-.02, U(-.36, .36)*d)
            else:
                side = k % 4; u = U(-.36, .36); y = U(.6, h-.8)
                p = ((w/2-.08)*(1 if side == 0 else -1), y, u*d) if side < 2 else (u*w, y, (d/2-.08)*(1 if side == 2 else -1))
            out.append(box(f"nut{k}", R(p), R((U(.7, 1.25), U(.45, .75), U(.55, .95))), NUT if k % 2 else NUT2, rotate=[U(-25, 25), U(0, 180), U(-25, 25)], round=.6))
        return grp(n, out)
    spec = (((11.4, 10.6, 3.6), (0, 0, 0), (0, 6, 0), 0), ((10.6, 10.0, 3.4), (.55, 3.6, -.35), (0, -19, 0), 0), ((9.6, 9.3, 3.3), (-.35, 7.0, .15), (0, 15, 0), 6))
    choc, nut = [], []
    for i, ((w, d, h), at, turn_, top) in enumerate(spec):
        choc.append(put(f"square{i}", [one("brownie", w, d, h)], at, turn_))
        nut.append(put(f"nuts{i}", [nuts("pieces", w, d, h, top)], at, turn_))
    for k, (x, z) in enumerate(((7.0, 4.3), (-6.6, 5.2), (4.6, 7.0))):
        choc.append(box(f"fallen{k}", [x*.85, .25, z*.85], [U(.7, 1.1), .55, U(.6, .9)], MOIST2, rotate=[0, U(0, 90), 0], round=.5))
        choc.append(tube(f"trail{k}", [(x*.62, .15, z*.62, .18), (x*.85, .15, z*.85, .16)], MOIST))
    about = "Mass: three uneven squares of brownie stacked askew: moist dark crumb with gouged, crumbly sides, a thin paler cracked crust with lifted flakes, nut pieces on top and in the sides, a few fallen crumbs."
    return about, tags("brownie"), [lay("Chocolate", choc, .65, .02), lay("Food_nuts", nut, .55, .02)]

# ================================================================ marshmallow
@piece
def marshmallow():
    def one(n, c, r, h, seed):
        rng = random.Random(seed)
        kids = [lathe(n+"_body", [0, 0, 0], [[0, -h/2], [r*.76, -h/2+.02], [r*.95, -h/2+.16], [r*1.0, -h/2+.45], [r*.985, 0], [r*1.0, h/2-.45], [r*.95, h/2-.16], [r*.76, h/2-.02], [0, h/2-.01]], c),
                sub(el("dent", (r*rng.uniform(1.2, 1.3), rng.uniform(.1, .5), r*.6), (1.0, 1.1, 1.0), c), blend=.5),
                sub(el("press", (rng.uniform(-.3, .3), h/2+.68, rng.uniform(-.3, .3)), (2.2, 1.3, 2.0), c), blend=.3)]
        return grp(n, kids)
    W, W2, PK = "#fbf8f1", "#f5f0e6", "#ffb3c6"
    a_t, b_t, c_t = [0, 20, 3], [0, 66, 90], [-8, 30, 19]
    a = put("standing", [one("white1", W, 1.55, 2.75, 1)], (-1.55, 1.36, -.1), a_t)
    b = put("lying", [one("white2", W2, 1.45, 2.95, 2)], (1.55, 1.44, .35), b_t)
    c = put("top", [one("pink", PK, 1.48, 2.6, 3)], (.0, 3.9, .1), c_t)
    low = lowest([a, b], -3.6, 3.6, -2.4, 2.6)
    about = "Mass: three soft cylinders, each a little squashed and dented in its own way: two white ones below, one standing and one on its side, and a pink one resting tilted across them."
    return about, tags("marshmallow"), [lay("Sugar", [a, b, c], .8, -low)]

# ================================================================ raw steak
@piece
def raw_steak():
    RED, RED2, FAT, FAT2, BONE, MARROW = "#c01f30", "#a91727", "#f3ddcb", "#f7e7d6", "#ead7a6", "#c87c66"
    T = 3.3
    circles = ((-4.2, 1.0, 4.85), (.6, .4, 5.25), (4.6, 1.6, 3.75), (-6.3, 2.3, 2.75), (2.8, 2.6, 3.7), (-2.2, -1.2, 4.4), (2.6, -1.5, 4.0))
    def disc(n, x, z, r, c, h=T, y=T/2, **k):
        return cyl(n, [x, y, z], r, h, c, round=.32, **k)
    plan = [cyl(f"cut{i}", [x, T/2, z], r, T+3, FAT, blend=1.3 if i else 0) for i, (x, z, r) in enumerate(circles)]
    plan.append(sub(el("notch", (-2.2, T/2, 6.9), (4.2, 12, 3.0), FAT), blend=1.0))
    body = [grp("slab", plan+[box("faces", [0, T/2, 0], [30, T, 30], FAT, mode="intersect", blend=.55)])]
    # red muscle: the same outline drawn in from the fat side
    inner = [cyl("m0", [-4.3, T/2, 1.9], 4.5, 9, RED), cyl("m1", [.3, T/2, 1.35], 4.6, 9, RED), cyl("m2", [4.7, T/2, 2.3], 3.05, 9, RED),
             cyl("m3", [-6.6, T/2, 3.0], 2.4, 9, RED), cyl("m4", [2.6, T/2, 3.5], 3.6, 9, RED), cyl("m5", [-2.2, T/2, -.3], 3.7, 9, RED), cyl("m6", [2.6, T/2, -.6], 3.3, 9, RED)]
    red = inlay("muscle", body, inner, RED, .1, .9)
    rng = random.Random(8)
    y = T
    def vein(n, pts, c=FAT2):
        return tube(n, [(x, y, z, r) for x, z, r in pts], c)
    veins = [vein("v0", ((-7.6, 2.4, .08), (-6.0, 1.7, .2), (-4.9, 2.6, .12), (-3.6, 2.3, .17), (-2.6, 3.2, .05))), vein("v0b", ((-6.0, 1.7, .14), (-5.4, .2, .1), (-4.3, -.3, .04))),
             vein("v1", ((-3.6, 2.3, .12), (-3.1, .9, .09), (-1.9, .5, .03))), vein("v2", ((1.2, -3.6, .2), (1.9, -1.9, .13), (1.4, -.3, .18), (2.5, 1.2, .1), (2.2, 2.4, .04))),
             vein("v2b", ((1.9, -1.9, .1), (3.4, -1.4, .07), (4.0, -.3, .03))), vein("v3", ((2.5, 1.2, .1), (4.1, 1.9, .17), (5.2, 1.2, .1), (6.7, 1.7, .04))),
             vein("v3b", ((4.1, 1.9, .09), (4.5, 3.4, .12), (3.8, 4.5, .04))), vein("v4", ((-1.7, 3.9, .04), (-.2, 3.5, .14), (1.0, 4.3, .08), (2.0, 4.0, .03))),
             vein("v5", ((-4.6, 4.3, .04), (-3.9, 3.9, .11), (-3.0, 4.6, .04)))]
    for i in range(46):
        x, z = rng.uniform(-7.6, 6.6), rng.uniform(-2.4, 5.0)
        if rng.random() < .9:
            a = rng.uniform(0, 3.14); l = rng.uniform(.15, .5)
            veins.append(tube(f"fleck{i}", [(x, y, z, .03), (x+l*math.cos(a)/2, y, z+l*math.sin(a)/2, rng.uniform(.06, .11)), (x+l*math.cos(a), y, z+l*math.sin(a)+.1, .025)], FAT2))
    marb = inlay("marbling", body, veins, FAT2, .22, 0)
    streaks = [tube(f"side{i}", [(x, .25, z, .12), (x+.4, 1.7, z, .26), (x+.2, 3.05, z, .1)], FAT2) for i, (x, z) in enumerate(((-6.4, 4.7), (-3.9, 5.6), (1.3, 5.5), (4.0, 5.9), (6.2, 4.3)))]
    side = inlay("side_streaks", body, streaks, FAT2, .3, 0)
    meat = body+[red, marb, side]
    by = T-.24
    bone = [tube("bar", [(-6.0, by, -.9, 0.671), (-3.6, by, -2.85, 0.586), (-.2, by, -3.45, 0.61), (2.8, by, -3.3, 0.61), (4.9, by, -2.0, 0.805)], BONE),
            tube("stem", [(-.2, by, -3.3, 0.732), (-.5, by, -1.0, 0.561), (-.8, by, 1.2, 0.464), (-1.3, by, 3.0, 0.268)], BONE, .3),
            tube("bar_low", [(-6.0, .5, -.9, .5), (-.2, .5, -3.45, .5), (4.9, .5, -2.0, .6)], BONE),
            tube("marrow1", [(-3.4, by+.42, -2.86, .16), (-.4, by+.44, -3.4, .24), (2.6, by+.43, -3.28, .2)], MARROW),
            tube("marrow2", [(-.3, by+.36, -2.6, .2), (-.6, by+.32, -.5, .15), (-.85, by+.26, 1.2, .08)], MARROW)]
    t = tags("raw_steak")
    about = "Mass: one thick T-bone, the raw twin of the cooked one: a true outline with a notch, a thick pale fat rim on the back, red muscle, a flush T of bone and thin branching marbling."
    return about, t, [lay("Beef", meat, .42), lay("Bone", bone, .45)]

# ================================================================ rice bowl
@piece
def rice_bowl():
    base = json.loads((ROOT / DIRS["rice_bowl"] / "candidates/c02.json").read_text(encoding="utf-8"))
    bowl_l = next(l for l in base["layers"] if l["name"] == "Porcelain_bowl")
    shapes = bowl_l["shapes"][0]["children"][0]["children"]
    shapes[:] = [s for s in shapes if s["name"] not in ("line_a", "line_b", "foot_line")]
    wall = next(s for s in shapes if s["name"] == "wall")
    BLUE = "#2d4f8c"
    for n, y0, y1 in (("band_wide", 5.45, 5.95), ("band_thin", 4.9, 5.12), ("band_foot", 1.12, 1.34)):
        skin = dict(wall, name="skin", color=BLUE, profile=[[r+.05 if r > 0 else 0, h] for r, h in wall["profile"]])
        hollow = dict(next(s for s in shapes if s["name"] == "inside"), name="hollow", color=BLUE)
        shapes.append(grp(n, [skin, hollow, box("slab", [0, round((y0+y1)/2, 3), 0], [16, round(y1-y0, 3), 16], BLUE, mode="intersect")]))
    RI = ("#f8f5ea", "#fffdf6", "#efeadb")
    bed = [lathe("bed", [0, 0, 0], [[0, 2.0], [4.0, 3.0], [5.45, 4.3], [5.98, 5.9], [5.75, 6.9], [4.6, 7.85], [3.0, 8.65], [1.4, 9.1], [0, 9.25]], "#eae5d3")]
    rng = random.Random(19)
    def cluster(k):
        r = random.Random(100+k); out = []
        for i in range(11):
            a = i*2.39996+k; q = .92*math.sqrt((i+.5)/11)
            c = V(q*math.cos(a), .34*(1-q*q)+r.uniform(-.06, .12), q*math.sin(a))
            d = unit(V(r.uniform(-1, 1), r.uniform(-.45, .45), r.uniform(-1, 1)))*.19
            p0, p1 = c-d, c+d
            out.append({"name": f"grain{i}", "brush": "cylinder", "from": R(p0), "to": R(p1), "radius": round(r.uniform(.21, .25), 3), "color": RI[i % 3], "round": 1.0, "blend": .03})
        return out
    heap = list(bed)
    # rings over the mound: (radius, height, slope outward in degrees, copies)
    rings = ((5.45, 6.75, 52, 11), (4.85, 7.55, 42, 10), (3.95, 8.2, 31, 9), (2.85, 8.7, 22, 7), (1.6, 9.05, 12, 4), (5.75, 6.0, 68, 12))
    for i, (r0, y, lean, n) in enumerate(rings):
        kids = []
        for j in range(2):
            az = j*180/n
            rr = r0+(j-.5)*.22; yy = y-(j-.5)*.2
            kids.append(put(f"clump{j}", [put("lie", cluster(i*2+j), rotate=(lean+rng.uniform(-6, 6), rng.uniform(-40, 40), 0))],
                            (rr*math.sin(math.radians(az)), yy, rr*math.cos(math.radians(az))), (0, az, 0)))
        if i == 5: kids = kids[:1]
        heap.append(turn(f"ring{i}", kids, n, phase=i*17))
    heap.append(put("crown", cluster(20), (0, 9.2, 0), (4, 30, -5)))
    heap.append(put("crown2", cluster(21), (.7, 9.1, -.5), (-14, 120, -12)))
    bowl_g = lambda nm, k: L(nm, [grp(nm, [grp("at_size", k, size=.01)])], .7)
    about = "Mass: the thin porcelain bowl with foot ring, blue lip and clean blue bands of their own, heaped with rice: clumps of plump short grains over a soft mound, repeated round it ring by ring."
    return about, base["tags"], [bowl_g("Rice", heap), {**bowl_l}]

# ================================================================ mountain
@piece
def mountain():
    ROCK = ("#79736c", "#6a655f", "#878078", "#5d5955", "#8d857b")
    SNOW = ("#eef3f8", "#f9fbff", "#dbe5f1")
    rng = random.Random(8)
    U = rng.uniform
    def peak(cx, cz, H, Rb, n, phase):
        """Base points round the foot, broken shoulders that stand out at mid height and a small blunt summit."""
        pts = [(cx, H, cz), (cx+H*U(.11, .14), H*.94, cz-H*U(.03, .06)), (cx-H*U(.06, .09), H*.93, cz+H*.03)]
        for i in range(n):
            a = phase+2*math.pi*(i+U(-.2, .2))/n; r = Rb*U(.84, 1.08)
            pts.append((cx+r*math.sin(a), 0, cz+r*math.cos(a)))
            a2 = a+math.pi/n; q = Rb*U(.40, .52); y = H*U(.42, .60)
            pts.append((cx+q*math.sin(a2), y, cz+q*math.cos(a2)))
        return pts
    def ridge(cx, cz, H, az, ln, w, top):
        """A sharp crest running from high on a summit down to the foot."""
        a = math.radians(az); d = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a)); c = V(cx, 0, cz)
        return [tuple(c+V(0, H*top, 0)), tuple(c+d*ln*.5+V(0, H*top*.66, 0)+s*U(-.35, .35)), tuple(c+d*ln+V(0, .05, 0)),
                tuple(c+d*ln*.5+s*w), tuple(c+d*ln*.5-s*w), tuple(c+V(0, 0, 0))]
    summits = [(0.0, -.3, 6.4, 3.7, 5, .2), (-2.45, .7, 4.3, 2.4, 5, .7), (2.4, -.7, 4.7, 2.45, 5, 1.4), (1.3, 1.75, 3.0, 1.9, 4, .1)]
    bodies = [peak(*s) for s in summits]
    ridges = []
    for (cx, cz, H, az, ln, w, top) in ((0, -.3, 6.4, 12, 4.5, .85, .86), (0, -.3, 6.4, 178, 3.7, .9, .84), (0, -.3, 6.4, 250, 4.2, .85, .82),
                                        (0, -.3, 6.4, 322, 4.1, .75, .74), (-2.45, .7, 4.3, 335, 2.9, .55, .84), (2.4, -.7, 4.7, 82, 2.9, .6, .84)):
        ridges.append(ridge(cx, cz, H, az, ln, w, top))
    def saddle(i, j, w):
        a, b = summits[i], summits[j]
        p, q = V(a[0], 0, a[1]), V(b[0], 0, b[1]); d = unit(q-p); side = V(d[2], 0, -d[0])*w
        m = p+(q-p)*.58
        return [tuple(p+V(0, a[2]*.74, 0)), tuple(m+V(0, b[2]*.64, 0)), tuple(q+V(0, b[2]*.88, 0)), tuple(m+side), tuple(m-side), tuple(p+side*1.2), tuple(p-side*1.2), tuple(q)]
    for i, j, w in ((0, 1, 1.0), (0, 2, 1.0), (0, 3, .9)):
        ridges.append(saddle(i, j, w))
    stone = [hull(f"peak{i}", p, ROCK[i % 3], lambda m, j, i=i: ROCK[(j*2+i+(j//5)) % 5]) for i, p in enumerate(bodies)]
    stone += [hull(f"ridge{i}", p, ROCK[(i+1) % 5], lambda m, j, i=i: ROCK[(j+i*2) % 5]) for i, p in enumerate(ridges)]
    for i in range(7):
        a = i*137.5+10; rr = U(.9, 1.04)
        cx, cz = 3.9*rr*math.sin(math.radians(a)), 3.3*rr*math.cos(math.radians(a))
        d = U(.25, .55)
        kids = [box("lump", [cx, d*.45, cz], [2*d, 1.3*d, 1.6*d], ROCK[i % 5], rotate=[U(-14, 14), U(0, 180), U(-14, 14)]),
                box("chip", [cx+d*.25, d*.55, cz-d*.1], [1.7*d, 1.7*d, 1.7*d], ROCK[(i+2) % 5], rotate=[45, U(0, 90), 35], mode="intersect")]
        stone.append(grp(f"boulder{i}", kids))
    # snow: the upper faces again, a little proud, cut below by a ragged line
    def shell(n, pts, d):
        g = hull(n, pts, SNOW[0], lambda m, j: SNOW[j % 3])
        for k in g["children"]:
            if k["name"].startswith("face"):
                r = [math.radians(a) for a in k["rotate"]]
                m = V(math.sin(r[1])*math.cos(r[0]), -math.sin(r[0]), math.cos(r[1])*math.cos(r[0]))
                k["at"] = R(V(k["at"])+m*d)
            else: k["size"] = R(V(k["size"])+2*d)
        return g
    def ragged(n, cx, cz, H, line, reach, teeth, phase):
        kids = [box("cap", [cx, round(line+4, 3), cz], [9, 8, 9], SNOW[0])]
        for i in range(teeth):
            a = phase+360*i/teeth+U(-12, 12); l = U(.8, 1.9)*(1 if i % 2 else .6); w = U(.45, .8)
            ar = math.radians(a)
            r = reach*U(.8, 1.1)
            kids.append(put(f"tongue{i}", [box("t", [0, 0, 0], R((w, w, 2.4)), SNOW[0], rotate=[0, 0, 45])], (cx+r*math.sin(ar), line-l*.35+.15, cz+r*math.cos(ar)), (U(-8, 8), a, 0)))
            kids[-1]["children"][0].update(size=R((l*1.2, l*1.2, 2.6)))
        return grp(n, kids, mode="intersect")
    snow = []
    for i, (line, teeth) in enumerate(((3.85, 9), (2.7, 5), (3.0, 5))):
        cx, cz, H = summits[i][:3]
        parts = [shell("cap_peak", bodies[i], .07)]
        parts += [shell(f"cap_ridge{j}", ridges[j], .06) for j in ((0, 6, 7) if i == 0 else (4,) if i == 1 else (5,))]
        reach = summits[i][3]*(1-line/H)
        snow.append(grp(f"snow{i}", [grp("shells", parts), ragged("edge", cx, cz, H, line, reach, teeth, i*23)]))
    about = "Mass: a main summit and three side peaks as large facets (one convex solid each), crests running down from the summits with gullies between, boulders round the foot, snow lying on the upper faces with a ragged tongued lower edge."
    return about, tags("mountain"), [L("Stone", [grp("m", [grp("rock", stone)], size=.86)], .95), L("Snow", [grp("m", [grp("white", snow)], size=.86)], .8)]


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
