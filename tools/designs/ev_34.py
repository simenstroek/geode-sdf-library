"""Heaps, plants, more animals, tale figures. python tools/designs/ev_34.py [id ...] [cNN]. Also writes each type.json (ev_35 uses run too)."""
import json, math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from ev_32 import *
from ev_33 import A_, tube, tor, heap, pol
from ev_02 import deer, equine, mane, fore, horse_tail
from ev_05 import bird
from ev_04 import cut
from beasts import side
from he04 import inflate
from animal_kit import animal
from ev_06 import fish_body, stand
from ev_15 import person, fig, belt, waist
from ev_23 import arm, noarms

GD, GR2, BARK, SOIL = "#2f8f3f", "#58b848", "#7a4e2c", "#8a5a34"

def run(table):
    """table: {id: (kind, size, function)}. As ev_32.emit, plus finished (about, tags, layers) results of any kind: their size is measured."""
    args = sys.argv[1:]; cand = next((a for a in args if a[0] == "c" and a[1:].isdigit()), "c01")
    for t in [a for a in args if a in table] or list(table):
        kind, dim, fn = table[t]; res = fn(t, dim)
        if len(res) == 4: emit({t: (kind, dim, lambda *_: res)}); continue
        about, tg, layers = res
        lo, hi = extent([s for l in layers for s in l["shapes"]]); size = float(max(hi-lo))
        if dim: tg["scale"] = dim
        d = save(kind, t, size, about, tg)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"candidates"/f"{cand}.json", "w"), indent=1, default=float)
        print(d.relative_to(ROOT).as_posix()+":"+cand, round(size, 3))

def F(aka, about, layers, **o): o.setdefault("setting", ("garden",)); return (aka, about, layers, o)

# ---------------------------------------------------------------- heaps and ground
def mound(c, r, h, n="mound"):
    return lathe(n, [0, h/2, 0], [[r, -h/2], [r*.82, -h*.22], [r*.48, h*.22], [r*.2, h*.44], [0, h/2]], c)
def on_mound(i, m, r, h):
    """A point on the skin of mound(r, h)."""
    a, q = i*137.5, math.sqrt((i+.5)/m); R_ = r*q
    y = float(np.interp(q, [0, .2, .48, .82, 1], [1, .94, .72, .28, 0]))*h
    return pol(R_, a, y)
def clods(n, m, r, h, d, cols, brush="sphere", seed=3):
    rnd = random.Random(seed); out = []
    for i in range(m):
        s = d*rnd.uniform(.7, 1.25); p = on_mound(i, m, r*.93, h*.96)
        out.append(S(brush, f"{n}{i}", [p[0], max(p[1], s*.3), p[2]], [s, s*.75, s*.9], cols[i % len(cols)], rotate=[rnd.uniform(-30, 30), rnd.uniform(0, 180), rnd.uniform(-30, 30)], round=.15 if brush == "cube" else 0))
    return out
def dirt_pile(t, d):
    return F(["pile of dirt", "soil pile", "heap of earth", "mound"], "Heap of brown earth with lumps on it and a few small stones.",
             [("Soil", "soil", [mound(SOIL, 1.0, .72)]+clods("c", 34, 1.0, .72, .2, ("#6e4426", "#9a683e", "#7c5030"))), ("Stone", "stone", clods("s", 6, 1.08, .6, .15, ("#a09a90",), seed=9))], setting=("garden", "farm"))
def blob(c, y, h, spots):
    return [cyl(f"b{i}", [x, y, z], r, h, c, blend=.08) for i, (x, z, r) in enumerate(spots)]
SPOTS = ((0, 0, .72), (.55, .2, .42), (-.5, -.22, .48), (-.3, .45, .34), (.3, -.48, .3))
def mud_puddle(t, d):
    mud = blob("#7a4c28", .035, .07, SPOTS)+[ball("dark", [.05, .06, .02], [1.0, .05, .8], "#5c361c"), ball("shine", [-.2, .083, .12], [.34, .02, .13], "#b08058"), ball("shine2", [.1, .083, .25], [.13, .02, .07], "#b08058")]
    mud += [ball(f"lump{i}", [x, .05, z], [s, s*.7, s], "#8a5a32") for i, (x, z, s) in enumerate(((.95, .2, .12), (-.92, -.3, .14), (-.5, .7, .1), (.5, -.68, .11), (.3, .2, .09)))]
    mud += [rod(f"j{i}", [x*.7, .03, z*.7], [x, .03, z], .03, "#7a4c28") for i, (x, z) in enumerate(((.95, .2), (-.92, -.3), (-.5, .7), (.5, -.68)))]
    return F(["mud", "muddy puddle", "mud pool"], "Flat brown puddle of mud with a wobbly edge and little lumps round it.", [("Mud", "mud", mud)], setting=("farm", "garden"))
def puddle(t, d):
    water = blob("#8fd0f4", .03, .06, SPOTS)+[ring("ripple", .055, .07, .34, .29, "#d8f2ff", at=(.08, 0, .05)), ring("ripple2", .055, .07, .16, .12, "#d8f2ff", at=(.08, 0, .05)),
             ball("gl", [-.42, .058, -.15], [.3, .02, .11], "#f4fdff", rotate=[0, 25, 0]), ball("drop", [.82, .03, -.45], [.17, .09, .17], "#8fd0f4"), rod("dj", [.5, .03, -.3], [.82, .03, -.45], .025, "#8fd0f4")]
    return F(["water puddle", "rain puddle", "pool of water"], "Flat clear ice-blue puddle with two ripple rings and a shine.", [("Clear_glass", "clear_glass", water)], setting=("garden", "town"))
def snow_pile(t, d):
    s = [mound("#f6faff", 1.0, .8)]+[ball(f"l{i}", on_mound(i, 14, .82, .74), [.36, .28, .36], ("#f6faff", "#e4f0fc")[i % 2], blend=.06) for i in range(14)]
    s += [ball(f"e{i}", [x, .1, z], [r, r*.7, r], "#eef5ff", blend=.05) for i, (x, z, r) in enumerate(((.9, .35, .36), (-.95, -.1, .4), (.1, -.95, .3)))]
    return F(["pile of snow", "snow heap", "snowdrift", "snow"], "Soft rounded heap of white snow with lumpy sides.", [("Snow", "snow", s+[box("flat", [0, -1, 0], [4, 2, 4], "#f6faff", mode="sub")])], setting=("mountain", "town"))
def sand_pile(t, d):
    c = "#ecc878"
    s = [mound(c, 1.0, .72), mound("#e0b862", .5, .34, "side")]
    s[1]["at"] = [.72, .17, .4]
    s += [ball(f"g{i}", on_mound(i, 24, .9, .7), .07, ("#f8dc9a", "#d0a452")[i % 2]) for i in range(24)]
    return F(["pile of sand", "sand heap", "sand"], "Smooth pointed heap of yellow sand with a smaller heap beside it.", [("Sand", "sand", s)], setting=("harbour", "desert"))
def coal(t, d):
    c = ("#24252b", "#33353e", "#1a1b20")
    def lump(n, at, s, i):
        return grp(n, [box("a", [0, 0, 0], [s, s*.72, s*.85], c[i % 3]), box("b", [0, 0, 0], [s*.8, s*.82, s*.7], c[i % 3], rotate=[35, 45, 20]), box("g", [s*.1, s*.28, s*.2], [s*.3, s*.12, s*.25], "#5a5e6c", rotate=[20, 30, 15])], at=at, rotate=[0, i*67, (i*29) % 30-15])
    ls = [lump("l0", [-.28, .25, .1], .55, 0), lump("l1", [.26, .24, .12], .52, 1), lump("l2", [0, .22, -.28], .5, 2), lump("top", [.0, .56, -.02], .46, 1), lump("s", [.55, .11, .38], .24, 0), lump("s2", [-.58, .1, -.25], .22, 2)]
    ls += [rod("j1", [.26, .2, .12], [.55, .11, .38], .06, c[0]), rod("j2", [-.28, .2, .0], [-.58, .1, -.25], .06, c[0])]
    return F(["coal lumps", "lump of coal", "charcoal lumps", "coals"], "Small heap of shiny black lumps of coal.", [("Coal", "coal", ls)], setting=("home", "town"), mount="surface")
def gravel_pile(t, d):
    cols = ("#a8a49c", "#8a867e", "#c4bfb4", "#958a7a")
    return F(["gravel", "pile of stones", "pebbles"], "Heap of small grey and tan stones.", [("Gravel", "gravel", [mound("#8a867e", .95, .6)]+clods("p", 90, 1.0, .62, .19, cols, "cube"))], setting=("town", "garden"))
def moss_rock(t, d):
    stone = [ball("a", [0, .42, 0], [1.4, 1.0, 1.1], "#96948c"), ball("b", [.5, .28, .2], [.8, .65, .75], "#86847c", blend=.08), ball("c", [-.55, .24, .15], [.6, .52, .6], "#a4a298", blend=.06), box("flat", [0, -.5, 0], [3, 1, 3], "#86847c", mode="sub")]
    moss = [ball("cap", [-.05, .83, -.02], [1.0, .28, .8], "#5aa82c")]+[ball(f"m{i}", [x, y, z], [w, w*.5, w], ("#6cbc34", "#4c9422")[i % 2]) for i, (x, y, z, w) in enumerate(
        ((-.42, .8, .2, .42), (.3, .82, .2, .4), (.1, .9, -.2, .38), (-.3, .84, -.25, .36), (.55, .56, .3, .3), (-.62, .46, .26, .3), (.05, .73, .44, .26), (.02, .58, .53, .15)))]
    return F(["mossy rock", "mossy stone", "moss"], "Grey boulder with a thick cap of green moss.", [("Stone", "stone", stone), ("Moss", "moss", moss)], setting=("forest",))
def iceberg(t, d):
    def peak(n, x, z, w, h, c, yaw):
        return grp(n, [box("s", [0, h/2, 0], [w, h, w*.85], c, cone=.75), box("c", [0, h/2, 0], [w*1.15, h, w*1.15], c, cone=.75, rotate=[0, 45, 0], mode="intersect")], at=[x, .3, z], rotate=[0, yaw, 0])
    ice = [peak("main", -.1, 0, 1.25, 1.9, "#e8f8ff", 10), peak("p2", .5, .1, .85, 1.25, "#c4eafc", 40), peak("p3", -.65, .15, .7, .85, "#d6f2ff", 70), peak("p4", .15, .45, .55, .6, "#f6fdff", 0)]
    def floe(n, at, w, h, d, c, yaw): return grp(n, [box("a", [0, 0, 0], [w, h, d*.7], c), box("b", [0, 0, 0], [w*.72, h*.99, d], c, rotate=[0, 12, 0])], at=at, rotate=[0, yaw, 0])
    base = [floe("shelf", [0, .2, .05], 2.4, .4, 1.6, "#8fd4f4", 0), floe("shelf2", [.3, .36, .1], 1.5, .16, 1.2, "#e8f8ff", 25)]
    return F(["ice berg", "floating ice", "ice mountain"], "White and pale blue iceberg with pointed peaks on a wide shelf of ice.", [("Ice", "ice", ice+base)], setting=("mountain",), mount="water")
def anthill(t, d):
    c = "#b87c46"
    hill = [mound(c, 1.0, .85), cyl("crater", [0, .80, 0], .2, .14, "#a06a38", round=.3), cyl("hole", [0, .88, 0], .11, .2, "#3a2010", mode="sub"), ball("door", [0, .2, .86], [.24, .26, .25], "#3a2010", mode="sub"),
            *clods("g", 30, 1.0, .72, .11, ("#cc9458", "#9a6434"))]
    def ant(n, at, yaw):
        k = "#2a1410"
        kids = [ball("h", [0, .05, .1], .09, k), ball("m", [0, .045, .02], .07, k), ball("a", [0, .055, -.085], [.11, .1, .14], k),
                *[rod(f"l{i}", [s*.02, .045, .02], [s*.1, .0, .02+dz], .014, k) for i, (s, dz) in enumerate([(s, z) for s in (-1, 1) for z in (.08, 0, -.09)])]]
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    ants = []
    for i, (a, q) in enumerate(((20, .6), (-55, .85), (100, .5), (45, .93), (-10, .35), (160, .7))):
        y = float(np.interp(q, [0, .2, .48, .82, 1], [1, .94, .72, .28, 0]))*.85; p = pol(q, a, y+.03)
        ants.append(ant(f"ant{i}", p, a+40*i))
    return F(["ant hill", "ant nest", "ants nest"], "Cone of brown crumbly earth with a hole on top and little black ants crawling on it.",
             [("Soil", "soil", hill), ("Shell_ants", "shell", ants)], setting=("forest", "garden"))
def spider_web(t, d):
    w = "#eef2f8"; cy = 1.05
    wood = [spl("tl", [(-.82, .03, 0, .07), (-.76, .7, 0, .055), (-.86, 1.4, 0, .045), (-.78, 1.92, 0, .03)], BARK, 0), spl("tr", [(.82, .03, 0, .07), (.86, .8, 0, .055), (.76, 1.45, 0, .045), (.84, 1.92, 0, .03)], "#8a5a32", 0),
            box("foot", [0, .04, 0], [1.9, .08, .3], "#6a4426", round=.4), rod("t1", [-.8, 1.1, 0], [-1.0, 1.45, 0], .028, BARK), rod("t2", [.82, 1.2, 0], [1.02, 1.55, 0], .028, BARK)]
    ang = [i*45+12 for i in range(8)]
    pt = lambda a, r: [r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a)), 0]
    silk = [ball("hub", [0, cy, 0], .11, w)]
    for i, a in enumerate(ang):
        c_ = math.cos(math.radians(a)); s_ = math.sin(math.radians(a)); r = min(.81/max(abs(c_), 1e-3), .86)
        silk.append(rod(f"sp{i}", [0, cy, 0], pt(a, r), .021, w))
    for j, r in enumerate((.22, .42, .62)):
        silk += [rod(f"r{j}_{i}", pt(a, r), pt(a+45, r), .018, w) for i, a in enumerate(ang)]
    silk += [rod("guy1", pt(102, .6), [-.82, 1.88, 0], .02, w), rod("guy2", pt(57, .6), [.82, 1.88, 0], .02, w), rod("guy3", pt(-78, .6), [0, .06, 0], .02, w)]
    return F(["web", "cobweb", "spiders web"], "Chunky round spider web of white threads stretched between two twigs.", [("Wood", "wood", wood), ("Silk", "silk", silk)], setting=("forest", "garden"))

# ---------------------------------------------------------------- flowers and trees
def petal(n, at, a, l, w, c, tilt=0, th=.035, yaw=0):
    """Petal facing +z from `at` toward angle a (0 = up), cupped forward by tilt."""
    return grp(n, [ball("p", [0, l*.5, 0], [w, l, th], c)], at=at, rotate=[tilt, yaw, a])
def pot_soil(): return [lathe("pot", [0, .2, 0], [[.2, -.2], [.28, .2]], "#d8703c"), ring("rim", .34, .44, .32, .24, "#c45a2c"), cyl("soil", [0, .38, 0], .26, .06, SOIL)]
def blade_leaf(n, a, b, w, c):
    m = [(x+y)/2 for x, y in zip(a, b)]
    return spl(n, [(*a, .025), (*m, w), (*b, .022)], c, 0)
def orchid(t, d):
    pink, pale, lip, yel = "#e85ab8", "#ffc4ea", "#a81c80", "#ffd42a"
    stem = [spl("stem", [(0, .4, 0, .028), (-.06, 1.0, 0, .026), (.06, 1.5, .02, .024), (.34, 1.72, .04, .022)], "#4a8a2a", 0)]
    fl = []
    for i, (x, y, z) in enumerate(((-.13, .95, .1), (.14, 1.33, .12), (.33, 1.72, .12))):
        kids = [petal("top", [0, 0, 0], 0, .2, .13, pink), petal("l", [0, 0, 0], 78, .22, .2, pale), petal("r", [0, 0, 0], -78, .22, .2, pale), petal("dl", [0, 0, -.01], 145, .19, .12, pink), petal("dr", [0, 0, -.01], -145, .19, .12, pink),
                ball("lip", [0, -.07, .045], [.11, .13, .09], lip), ball("eye", [0, 0, .045], .06, yel)]
        fl.append(grp(f"f{i}", kids, at=[x, y, z]))
        stem.append(rod(f"ped{i}", [x*.3, y, .0], [x, y, z], .022, "#4a8a2a"))
    leaves = [blade_leaf(f"lf{i}", (0, .4, 0), p, .1, c) for i, (p, c) in enumerate((((.55, .55, .1), GD), ((-.55, .52, .05), "#3a9a48"), ((.15, .5, .5), GD)))]
    return F(["orchid flower", "orchids"], "Pink orchid with three wide blooms on an arching stem, in a terracotta pot.",
             [("Terracotta", "terracotta", pot_soil()[:2]), ("Soil", "soil", pot_soil()[2:]), ("Leaf", "leaf", stem+leaves), ("Flower", "flower", fl)], mount="surface", setting=("home", "garden"))
def posy(kind):
    stems, fl, lv = [mound(SOIL, .34, .12)], [], []
    spots = ((-.3, .62, .08, -18), (.02, .82, -.02, 0), (.32, .66, .06, 16))
    for i, (x, y, z, a) in enumerate(spots):
        stems.append(spl(f"st{i}", [(x*.2, .05, z, .03), (x*.75, y*.6, z, .026), (x, y, z, .024)], "#3f8a30", 0))
        head = []
        if kind == "violet":
            v, v2 = "#7a3fd0", "#9a62e8"
            head = [petal("a", [0, 0, 0], 30, .16, .13, v), petal("b", [0, 0, 0], -30, .16, .13, v), petal("c", [0, 0, .008], 100, .15, .13, v2), petal("d", [0, 0, .008], -100, .15, .13, v2), petal("e", [0, 0, .016], 180, .18, .17, v2),
                    box("line", [0, -.07, .045], [.016, .09, .02], "#3a1880"), ball("eye", [0, 0, .035], .06, "#ffd42a")]
        else:
            yl, yl2 = "#ffd414", "#ffe44a"
            head = [petal(f"p{j}", [0, 0, .004*(j % 2)], j*72, .19, .19, yl if j % 2 else yl2, tilt=12) for j in range(5)]+[ball("mid", [0, 0, .04], .1, "#e8a010")]+[ball(f"s{j}", [.05*math.cos(j), .05*math.sin(j), .08], .034, "#c87a08") for j in range(5)]
        fl.append(grp(f"f{i}", [grp("h", head, size=1.25)], at=[x, y, z+.02], rotate=[-14, x*40, a*.6]))
    for i, (x, z, yaw) in enumerate(((.3, .16, 40), (-.3, .14, -40), (.16, -.22, 130), (-.2, -.18, -130), (0, .26, 0))):
        col = (GD, GR2)[i % 2]
        if kind == "violet": lv += [rod(f"ls{i}", [0, .06, 0], [x, .2, z], .022, "#3f8a30"), ball(f"l{i}", [x, .21, z], [.24, .05, .24], col, rotate=[20, yaw, 0]), ball(f"lt{i}", [x*1.35, .19, z*1.35], [.1, .045, .1], col)]
        else: lv += [blade_leaf(f"l{i}", (0, .06, 0), (x*1.4, .26, z*1.4), .06, col), blade_leaf(f"l2{i}", (x*.7, .17, z*.7), (x*1.2+z*.4, .3, z*1.2-x*.4), .045, col)]
    return [("Soil", "soil", stems[:1]), ("Leaf", "leaf", stems[1:]+lv), ("Flower", "flower", fl)]
def violet(t, d): return F(["violets", "purple flower"], "Little clump of violets: three purple five-petal flowers with yellow eyes over heart-shaped leaves.", posy("violet"), mount="surface")
def buttercup(t, d): return F(["buttercups", "yellow flower"], "Clump of buttercups: three glossy yellow five-petal flowers on thin stems with cut leaves.", posy("buttercup"), mount="surface")
def trunk_(c, h, r, limbs):
    out = [spl("trunk", [(0, .02, 0, r*1.5), (0, h*.25, 0, r), (.02, h*.7, 0, r*.85), (0, h, 0, r*.7)], c, 0)]
    out += [spl(f"root{i}", [(0, r*1.2, 0, r*.7), (r*2.6*math.cos(i*2.1+.4), r*.3, r*2.6*math.sin(i*2.1+.4), r*.3)], c, .03) for i in range(3)]
    out += [spl(f"limb{i}", [(0, h*.75, 0, r*.6), (x*.6, y-.05, z*.6, r*.45), (x, y, z, r*.3)], c, .02) for i, (x, y, z) in enumerate(limbs)]
    return out
def willow_tree(t, d):
    g = ("#8cc63c", "#74b02c", "#a4d850")
    wood = trunk_(BARK, 1.7, .16, ((.6, 2.2, .1), (-.6, 2.15, -.1), (.1, 2.3, .55), (-.1, 2.25, -.55)))
    leaf_ = [ball("crown", [0, 2.35, 0], [1.7, .85, 1.7], g[0]), *[ball(f"cl{i}", pol(.6, i*60, 2.3), [.8, .6, .8], g[i % 3], blend=.05) for i in range(6)], ball("top", [0, 2.65, 0], [1.0, .55, 1.0], g[2], blend=.08)]
    rnd = random.Random(4)
    for ring_, (R_, m, low) in enumerate(((1.02, 20, .65), (.78, 12, 1.15))):
        for i in range(m):
            a = i*360/m+ring_*14; lo = low+rnd.uniform(-.2, .35)
            p0, p1, p2 = pol(R_*.6, a, 2.5), pol(R_*1.05, a, 2.15), pol(R_*1.13, a+rnd.uniform(-5, 5), lo)
            leaf_.append(spl(f"w{ring_}_{i}", [(*p0, .09), (*p1, .085), (*p2, .035)], g[(i+ring_) % 3], 0))
    return F(["willow", "weeping willow"], "Weeping willow: short brown trunk and a round green crown with long strands hanging down almost to the ground.",
             [("Wood", "willow", wood), ("Leaf", "leaf", leaf_)], setting=("garden", "forest"))
def mleaf(n, at, s, c, yaw, pitch):
    kids = [ball("m", [0, 0, 0], [s*.42, s, s*.3], c)]+[ball(f"l{i}", [0, 0, 0], [s*.3, s*.9, s*.28], c, rotate=[0, 0, a]) for i, a in enumerate((58, -58))]+[ball(f"b{i}", [0, -s*.1, 0], [s*.25, s*.6, s*.26], c, rotate=[0, 0, a]) for i, a in enumerate((105, -105))]
    return grp(n, kids, at=at, rotate=[pitch, yaw, 0])
def maple_tree(t, d):
    c = ("#e8501c", "#f4801e", "#cc3418")
    wood = trunk_("#6e4a30", 1.5, .15, ((.55, 2.0, .15), (-.55, 1.95, -.1), (.1, 2.1, .5), (-.1, 2.05, -.5), (0, 2.5, 0)))
    blobs = ((0, 2.5, 0, 1.3), (.62, 2.05, .15, .9), (-.62, 2.05, -.1, .9), (.1, 2.1, .55, .85), (-.1, 2.15, -.55, .85), (0, 3.0, 0, .75))
    leaf_ = [ball(f"c{i}", [x, y, z], [s, s*.8, s], c[i % 3]) for i, (x, y, z, s) in enumerate(blobs)]
    for i, (x, y, z, s) in enumerate(blobs):
        for j, a in enumerate((0, 75, 150, 215, 290)):
            e = (-10, 25, 5, 35, -5)[(i+j) % 5]; ce = math.cos(math.radians(e)); a2 = a+i*31
            p = [x+s*.47*ce*math.sin(math.radians(a2)), y+s*.36*math.sin(math.radians(e)), z+s*.47*ce*math.cos(math.radians(a2))]
            leaf_.append(mleaf(f"m{i}_{j}", p, .3, c[(i+j+1) % 3], a2, -e))
    return F(["maple", "autumn tree", "fall tree"], "Maple tree in autumn: brown trunk and a big round crown of pointed red and orange leaves.",
             [("Wood", "wood", wood), ("Leaf", "leaf", leaf_)], setting=("garden", "forest"))
def bamboo(t, d):
    culm, node, lf = [], [], []
    for i, (x, z, h, tilt) in enumerate(((-.3, .05, 2.5, 3), (0, -.12, 3.1, -1), (.3, .08, 2.1, -4), (.08, .22, 1.3, 2))):
        top = [x+math.sin(math.radians(-tilt))*h, h, z]; c = ("#8cc43c", "#a4d24c", "#7ab030", "#98cc44")[i]
        culm.append(rod(f"c{i}", [x, 0, z], top, .085, c, round=.1))
        n = int(h/.42)
        for j in range(1, n+1):
            u = j*.42/h; p = [x+(top[0]-x)*u, h*u, z]
            node.append(cyl(f"n{i}_{j}", p, .105, .055, "#5f8f24", round=.3, rotate=[0, 0, tilt]))
            if j >= n-2:
                s = 1 if (i+j) % 2 else -1; q = [p[0]+s*.24, p[1]+.12, p[2]+.08*s]
                culm.append(rod(f"tw{i}_{j}", p, q, .022, "#6a9a28"))
                lf += [blade_leaf(f"lf{i}_{j}_{k}", tuple(q), (q[0]+s*(.3-.08*k), q[1]+(.14, -.12, .0)[k], q[2]+(0, .12, -.22)[k]), .055, (GD, GR2, "#48a838")[k]) for k in range(3)]
    base = [mound(SOIL, .62, .14)]
    return F(["bamboo plant", "bamboo stalks"], "Clump of green bamboo canes with ringed joints and long pointed leaves.", [("Bamboo", "bamboo", culm+node), ("Leaf", "leaf", lf), ("Soil", "soil", base)])
def vine(t, d):
    g = "#3a8a2c"
    post = [cyl("post", [0, 1.0, 0], .1, 2.0, "#a8743c", round=.08), ball("cap", [0, 2.02, 0], .25, "#8a5a2c"), mound(SOIL, .45, .14)]
    pts = [(.15*math.cos(u*math.tau*3.4), .05+u*1.9, .15*math.sin(u*math.tau*3.4), .042) for u in np.linspace(0, 1, 50)]
    vine_ = [spl("v", pts, g, 0)]
    lv = []
    for i in range(3, 50, 3):
        x, y, z, _ = pts[i]; a = math.degrees(math.atan2(x, z)); c = (GR2, GD, "#70c43c")[i % 3]
        lv.append(grp(f"l{i}", [ball("a", [-.05, 0, .1], [.17, .2, .055], c, rotate=[0, 0, 35]), ball("b", [.05, 0, .1], [.17, .2, .055], c, rotate=[0, 0, -35]), ball("tip", [0, -.07, .1], [.1, .17, .05], c), rod("s", [0, 0, -.02], [0, .02, .1], .025, g)], at=[x, y, z], rotate=[-25, a, 0]))
    tip = [spl("tend", [(*pts[-1][:3], .04), (.3, 2.05, .05, .026), (.34, 2.18, .02, .022)], g, 0)]
    return F(["climbing vine", "creeper", "vines"], "Green leafy vine winding up a wooden post.", [("Wood", "wood", post[:2]), ("Vine", "vine", vine_+tip), ("Leaf", "leaf", lv), ("Soil", "soil", post[2:])])
def thorn_branch(t, d):
    c, tc = "#6e4a2a", "#e8d0a0"
    main = [(-1.0, .09, 0, .1), (-.5, .2, .1, .085), (0, .12, -.04, .07), (.5, .28, .05, .055), (1.0, .22, -.05, .036)]
    br = [spl("main", main, c, 0), spl("side", [(-.4, .2, .08, .06), (-.15, .5, .2, .045), (.2, .66, .2, .028)], c, .02), spl("side2", [(.2, .18, 0, .05), (.45, .1, -.35, .04), (.72, .16, -.5, .025)], c, .02)]
    th = []
    for i, (p, dv) in enumerate((((-.8, .14, .04), (0, 1, .5)), ((-.55, .2, .09), (-.4, .1, 1)), ((-.25, .17, .04), (.3, -.1, -1)), ((0, .12, -.04), (-.2, 1, -.2)), ((.27, .2, .0), (.2, 1, .5)), ((.55, .27, .05), (.3, -.3, 1)),
                                 ((.75, .25, 0), (-.1, 1, -.4)), ((-.25, .42, .17), (-.8, .6, 0)), ((0, .58, .2), (.1, 1, .3)), ((.5, .1, -.38), (.4, 1, -.2)), ((-.9, .1, .0), (0, .3, -1)), ((.9, .23, -.03), (.2, -.2, 1)))):
        v = np.array(dv, float); v /= np.linalg.norm(v); a = np.array(p)
        th.append(spl(f"th{i}", [(*a, .048), (*(a+v*.13), .032), (*(a+v*.23+[.05, 0, 0]), .02)], tc if i % 2 else "#c8a870", 0))
    return F(["thorns", "thorny branch", "bramble", "thorn"], "Crooked brown branch covered in sharp pale thorns.", [("Wood", "wood", br+th)], setting=("forest",), mount="surface")
def seeds(t, d):
    c = ("#c8964c", "#a8743a", "#e0b468")
    def one(i, at, r): return grp(f"s{i}", [ball("b", [0, 0, 0], [.14, .085, .22], c[i % 3]), ball("tip", [0, 0, .1], [.06, .05, .08], c[i % 3]), box("line", [0, .037, -.01], [.018, .02, .15], "#f4dca0")], at=at, rotate=[r.uniform(-25, 25), r.uniform(0, 360), r.uniform(-25, 25)])
    return F(["seed", "bird seed", "seed pile"], "Small heap of striped tan seeds.", [("Plant", "plant", [ball("core", [0, .04, 0], [.62, .13, .62], "#a8743a")]+heap("h", 34, .44, .055, .17, one))], mount="surface", scale=4)
def jade(t, d):
    g, g2 = "#2fa86c", "#8ce0ac"
    disc = [cyl("disc", [0, .72, 0], .5, .16, g, axis="z", round=.3), cyl("hole", [0, .72, 0], .11, .5, g, axis="z", mode="sub"), tor("rim", [0, .72, .075], .42, .04, g2, "z"), tor("in", [0, .72, .075], .17, .035, g2, "z")]
    disc += [tor(f"sw{i}", [*pol_z(.29, i*60, .72), .075], .075, .024, g2, "z", i*60-60, i*60+200, 12) for i in range(6)]
    base = [box("base", [0, .09, 0], [.8, .18, .42], "#6a3a22", round=.15), box("saddle", [0, .21, 0], [.46, .14, .3], "#8a4c2c", round=.2)]
    return F(["jade stone", "green stone", "jade carving"], "Round carved green jade disc with swirls and a hole, standing on a dark wooden base.", [("Jade", "jade", disc), ("Wood", "wood", base)], setting=("home",), mount="surface")
def pol_z(r, a, y): return [r*math.cos(math.radians(a)), y+r*math.sin(math.radians(a))]
def amber(t, d):
    a_, hi = "#f4a41c", "#ffd46a"; k = "#3a1c08"
    lump = [ball("lump", [0, .5, -.05], [1.25, 1.0, .7], a_), ball("lu2", [.3, .3, -.05], [.75, .6, .6], "#e48e10", blend=.12), box("face", [0, .5, .72], [2, 2, 1.0], hi, mode="sub"), box("flat", [0, -.45, 0], [3, 1, 3], a_, mode="sub"),
            ball("shine", [-.36, .72, .21], [.16, .09, .08], "#fff0c0", rotate=[0, 0, 35])]
    bug = [ball("abd", [.02, .42, .23], [.16, .22, .09], k), ball("tho", [.02, .56, .23], [.1, .1, .08], k), ball("head", [.02, .64, .23], [.11, .09, .08], k)]
    for s in (-1, 1):
        bug += [spl(f"leg{s}{i}", [(.02+s*.04, y, .22, .024), (.02+s*.15, y+dy*.4, .23, .022), (.02+s*.22, y+dy, .22, .022)], k, 0) for i, (y, dy) in enumerate(((.55, .1), (.5, 0), (.45, -.14)))]
        bug += [spl(f"ant{s}", [(.02+s*.03, .66, .22, .022), (.02+s*.12, .76, .22, .022)], k, 0), ball(f"w{s}", [.02+s*.07, .4, .25], [.09, .24, .045], "#c87810", rotate=[0, 0, s*22])]
    return F(["amber stone", "fossil", "bug in amber"], "Polished orange lump of amber with a little insect showing in its flat face.", [("Amber", "amber", lump), ("Shell_insect", "shell", bug)], setting=("home", "forest"), mount="surface", scale=2)

# ---------------------------------------------------------------- animals
def tick(t, d):
    c, dk = "#a83c24", "#3a1a12"
    body = [B_("body", (0, .34, -.18), (.92, .34, 1.08), c, 0), B_("shield", (0, .42, .18), (.52, .28, .44), dk, .02)]
    head = [B_("head", (0, .34, .48), (.24, .18, .24), dk, .02), spl("palp", [(.07, .33, .58, .05), (.09, .32, .76, .035)], dk, 0, **M)]
    lg = [spl(f"leg{i}", [(.25, .34, z, .07), (.62, .42, z+dz*.5, .05), (.86, .05, z+dz, .038)], dk, 0, **M) for i, (z, dz) in enumerate(((.3, .42), (.13, .12), (-.05, -.18), (-.22, -.46)))]
    E = eyes(head[:1], (0, .34, .48), 40, 30, .045, .3)
    return beast(t, d, ["ticks", "bug"], "Tick: round flat red-brown body with a dark shield, a tiny head and eight jointed legs.", body+head+lg, E, body, mat="shell", name="Shell", thick=.02, setting="forest")
def gopher(t, d):
    c, lt, pk = "#b07c46", "#e8cc9c", "#e89890"
    body = [spl("body", [(0, .46, .26, .27), (0, .50, -.08, .34), (0, .42, -.42, .27)], c, 0)]
    head = [B_("head", (0, .70, .50), (.50, .44, .46), c, .08), B_("cheek", (.17, .62, .62), (.26, .24, .24), lt, .03, **M), B_("muzzle", (0, .66, .74), (.24, .18, .14), lt, .02), B_("nose", (0, .71, .82), (.11, .08, .07), "#5a2a22", .004),
            box("teeth", [0, .53, .77], [.14, .14, .07], "#fffaf0", round=.2), box("gap", [0, .52, .815], [.022, .15, .05], "#d8b878", mode="sub"), B_("ear", (.21, .90, .42), (.11, .12, .07), "#7a4c2a", .01, **M)]
    paws = [spl("arm", [(.2, .40, .30, .12), (.28, .10, .52, .085)], c, .03, **M), B_("paw", (.29, .07, .60), (.19, .11, .2), pk, .01, **M), *[spl(f"claw{i}", [(.23+i*.06, .06, .66, .028), (.23+i*.07, .035, .80, .022)], "#fff2dc", 0, **M) for i in range(3)]]
    feet = [B_("thigh", (.27, .28, -.3), (.26, .36, .4), c, .05, **M), B_("foot", (.29, .06, -.2), (.17, .11, .3), pk, .02, **M)]
    tl = [spl("tail", [(0, .36, -.62, .07), (0, .28, -.9, .045)], pk, .01)]
    E = eyes(head[:1], (0, .70, .50), 40, 16, .055, .3)
    hill = [lathe("hill", [.82, .11, -.12], [[.34, -.11], [.22, .04], [.11, .12]], SOIL), box("dirt", [0, .02, .05], [1.3, .05, 1.3], "#9a6a40", round=.5)]
    return beast(t, d, ["gophers", "pocket gopher"], "Gopher: chubby tan digger with puffy cheeks, two big front teeth, pink clawed paws and a little bare tail, beside its dirt mound.",
                 body+head+paws+feet+tl, E, body, extra=[("Soil", "soil", hill, .95)], setting="garden")
def doe(t, d):
    about, tg, layers = deer()
    tg["is"] = "doe"; tg["aka"] = ["female deer", "mother deer", "hind"]; tg["layers"].pop("Antler")
    return ("Doe, a female deer: light tan body on long slim legs, long neck, big ears, no antlers, white rump patch.", tg, [l for l in layers if l["name"] != "Antler"])
def leech(t, d):
    c, dk, st = "#4a5a34", "#2c341c", "#c89838"
    pts = [(0, .09, -.95, .09), (.22, .12, -.6, .13), (.02, .14, -.22, .17), (-.24, .14, .14, .16), (-.04, .18, .48, .12), (.1, .36, .7, .095), (.06, .50, .88, .085)]
    body = [spl("body", pts, c, 0), B_("sucker", (0, .065, -1.0), (.34, .13, .32), dk, .03), B_("mouth", (.06, .52, .93), (.23, .23, .14), c, .04), B_("hole", (.06, .50, 1.0), (.10, .10, .06), "#c86a6a", 0)]
    rings = patches("stripe", body[:1], [spl("s", [(x+.1, y+r*.7, z, r*.3) for x, y, z, r in pts[:5]], st, 0), spl("s2", [(x-.1, y+r*.7, z, r*.3) for x, y, z, r in pts[:5]], st, 0)], st, .012, blend=0)
    E = eyes(body[2:3], (.06, .52, .93), 34, 40, .05, .25, c="#f4f4ee")+[B_("pupil", (.13, .605, .985), .042, "#140c06", 0), B_("pupil2", (-.01, .605, .985), .042, "#140c06", 0)]
    return beast(t, d, ["leeches", "bloodsucker"], "Leech: smooth olive-brown stretchy worm with two yellow stripes, a sucker disc behind and its head lifted.", body+[rings], E, body[:1], mat="skin", name="Skin", thick=.015, setting="forest")
def ferret(t, d):
    c, w, dk = "#e8d0a4", "#fbf4e4", "#4a3020"
    body = [spl("body", [(0, .42, .34, .17), (0, .55, -.04, .19), (0, .43, -.44, .19)], c, 0)]
    head = [spl("neck", [(0, .46, .38, .15), (0, .70, .60, .12)], c, .05), B_("head", (0, .77, .66), (.32, .28, .32), w, .03), spl("snout", [(0, .74, .76, .095), (0, .71, .93, .05)], w, .02),
            B_("nose", (0, .725, .975), (.075, .06, .06), "#d8707c", .004), B_("ear", (.13, .92, .60), (.13, .13, .07), w, .008, **M), B_("earin", (.13, .92, .635), (.07, .075, .03), "#e8a890", 0, **M)]
    mask = patches("mask", head[1:3], [spl("m", [(.22, .80, .66, .06), (.09, .80, .84, .075), (0, .79, .90, .03)], dk, 0, **M)], dk, .006, blend=0)
    saddle = patches("back", body, [B_("u", (0, .72, -.2), (.5, .3, .75), "#8a6640", 0)], "#8a6640", .006)
    lg = legs("fl", dk, [(.11, .40, .32, .085), (.14, .07, .40, .052)], dk, .05)+legs("hl", dk, [(.12, .42, -.42, .10), (.16, .22, -.36, .065), (.15, .07, -.44, .052)], dk, .06)
    tl = [spl("tail", [(0, .46, -.58, .09), (0, .40, -.90, .085), (0, .48, -1.14, .06)], dk, .02)]
    E = eyes(head[1:2], (0, .77, .66), 34, 14, .048, .2)
    return beast(t, d, ["ferrets", "polecat"], "Ferret: long cream body with a brown back, dark mask across its eyes, dark legs and tail, small round ears.", body+head+[mask, saddle]+lg+tl, E, body, setting="garden")
def jay(n, aka, about, dim, c, wc, tc, head_c, more_, extra=(), eye=(58, 8, .19), t_=()):
    perch = [cyl("perch", [0, .1, 0], .09, .9, BARK, axis="x", round=.2), cyl("post", [0, .03, -.02], .12, .08, BARK)]
    tail = [spl(f"tail{i}", [(x, .62, -.30, .10), (x*1.6, .50, -.62, .075), (x*2.2, .42, -.92, .035)], tc, 0) for i, x in enumerate((0, .05, -.05))]+list(t_)
    return bird(n, aka, about, dim, c, [(.60, .18, .25), (.58, -.05, .26), (.60, -.3, .15)], (.98, .22, .21), neck=[(.64, .16, .2), (.92, .22, .17)], beak=("cone", .2, .075, "#2a2a30"),
                wing=(.25, .66, -.1, .085, .28, .55, 14, wc), legs=dict(x=.12, z=.02, r=.035, c="#4a3c34", top=.45), tail=tail, more=more_, eye=eye,
                extra=[("Wood", "wood", perch, .8), *extra], setting=("forest",))
def blue_jay(t, d):
    blue, dk, w, k = "#2f7ad8", "#1c4a9a", "#f4f6fa", "#1c2030"
    more_ = [spl("crest", [(0, 1.12, .24, .11), (0, 1.30, .10, .06), (0, 1.40, -.02, .025)], blue, .03),
             patches("belly", [B_("h", (0, .60, .1), (.56, .56, .66), w, 0)], [B_("u", (0, .46, .22), (.6, .4, .6), w, 0)], w, .014),
             patches("cheek", [B_("h", (0, .98, .22), .47, w, 0)], [B_("u", (0, .91, .38), (.5, .18, .3), w, 0)], w, .008),
             tor("collar", [0, .86, .2], .19, .033, k, "y"),
             *[box(f"bar{i}", [.305, .66-.07*i, -.14-.1*i], [.04, .045, .24], w, rotate=[14, 0, 0], mirror="x") for i in range(2)],
             box("tbar", [0, .46, -.76], [.24, .14, .06], k, rotate=[-20, 0, 0])]
    return jay("jay", ["blue jay", "bluejay", "bird"], "Blue jay on a perch: bright blue back and pointed crest, white face and belly, black collar and barred wings and tail.", .3, blue, dk, blue, w, more_, eye=(52, 14, .2))
def nightingale(t, d):
    br, dk, buff, red = "#a8703c", "#7a4a26", "#e4cfa8", "#c2602c"
    more_ = [patches("belly", [B_("h", (0, .60, .1), (.56, .56, .66), buff, 0)], [B_("u", (0, .46, .22), (.6, .4, .6), buff, 0)], buff, .014),
             patches("bib", [B_("h", (0, .98, .22), .47, buff, 0)], [B_("u", (0, .86, .40), (.34, .2, .3), buff, 0)], buff, .008)]
    return jay("nightingale", ["songbird", "bird", "singing bird"], "Nightingale on a perch: plain warm brown bird with a pale buff throat and belly, big dark eye and reddish tail.", .26, br, dk, red, br, more_, eye=(55, 12, .22))
def viper(t, d):
    c, dk, y_ = "#b8a890", "#3c3028", "#e8b820"
    pts = []
    for i in range(37):
        u = i/36; a = u*4*math.pi+math.pi*1.1; R_ = .78-.34*u
        pts.append((R_*math.cos(a), .12+.30*u, R_*math.sin(a), .055+.085*min(1, u*3)))
    ex, ey, ez, _ = pts[-1]
    body = [spl("coil", pts, c, 0), spl("neck", [(ex, ey, ez, .14), (ex*.5, .70, ez*.5, .11), (0, .92, .22, .09), (0, .94, .40, .09)], c, .04),
            B_("head", (0, .96, .52), (.42, .22, .36), c, .05), B_("snout", (0, .94, .66), (.22, .16, .2), c, .05)]
    zig = [spl("zig", [(p[0]*(1+(.09 if i % 2 else -.09)), p[1]+p[3]*.93, p[2]*(1+(.09 if i % 2 else -.09)), .042) for i, p in enumerate(pts[4:])], dk, 0)]
    face_ = [spl("tongue", [(0, .91, .74, .025), (0, .87, .90, .022)], "#d8303a", 0), spl("fork", [(0, .87, .89, .022), (.07, .86, 1.0, .02)], "#d8303a", 0, **M), spl("vee", [(.13, 1.06, .44, .032), (0, 1.075, .58, .032)], dk, 0, **M)]
    E = [B_("eye", (.135, 1.0, .64), .11, y_, 0, **M), B_("pupil", (.165, 1.01, .685), (.03, .09, .04), "#140c06", 0, **M)]
    return beast(t, d, ["adder", "snake", "poisonous snake"], "Viper coiled with its head raised: wide triangular head, forked tongue and a dark zigzag down its back.", body+zig+face_, E, body, mat="skin", name="Skin", setting="forest", thick=.02)
def sardine(t, d):
    silver, blue, pale = "#c0d4e0", "#2c6a8c", "#f0f6f8"; y, w, h, l = .5, .2, .34, 1.30
    b, fins = fish_body(silver, y, w, h, l, stem=.3, tail=((.30, .2), (.30, .2)), dorsal=(.14, .24), pec=(.2, .09))
    back_ = patches("back", b, [B_("t", (0, y+h*.55, -.2), (.6, h*.62, l*1.6), blue, 0)], blue, .004, blend=0)
    belly = patches("belly", b, [B_("u", (0, y-h*.55, .1), (.6, h*.60, l*1.1), pale, 0)], pale, .006, blend=0)
    dots = [B_(f"spot{i}", (w*.47*math.sqrt(1-(z/(l/2))**2), y+.02, z), .04, "#24506a", 0, **M) for i, z in enumerate((.18, .04, -.1, -.24))]
    gill = cut("gill", b, side(), [(.3, y+.12), (.24, y), (.3, y-.12)], .013, "#4a6a80")
    mouth = cut("mouth", b, side(), [(.68, y-.01), (.56, y-.04), (.49, y-.07)], .013, "#35506a")
    E = eyes(b, (0, y+.03, .44), 64, 4, .055, .35)
    return make("sardine", ["pilchard", "little fish", "fish"], "Sardine on a small wooden stand: very slim silver fish with a blue back, small spots and a forked tail.", .2, b+[back_, belly]+fins+dots+[gill, mouth], E, b, meat="fish", extra=[("Wood", "wood", stand(-.02, y-h*.45, r=.3), .8)], thick=.02)
def anteater(t, d):
    c, k, w, lt = "#8a8078", "#24201e", "#f0ece4", "#b4aaa0"
    body = [spl("body", [(0, .76, .30, .29), (0, .80, -.04, .30), (0, .70, -.40, .24)], c, 0)]
    head = [spl("neck", [(0, .80, .38, .22), (0, .84, .66, .13)], c, .06), spl("snout", [(0, .85, .66, .14), (0, .72, .96, .075), (0, .52, 1.20, .045), (0, .40, 1.30, .038)], c, .03),
            B_("nose", (0, .39, 1.31), (.10, .09, .09), k, .004), B_("ear", (.11, .99, .62), (.10, .13, .06), c, .008, **M), spl("tongue", [(0, .38, 1.31, .024), (0, .24, 1.42, .022)], "#e8707c", 0)]
    band = patches("band", body, [spl("s", [(.3, .50, .55, .12), (.3, .74, .24, .11), (.28, .98, -.16, .05)], k, 0, **M), spl("s2", [(0, .52, .56, .14), (.3, .50, .5, .12)], k, 0, **M)], k, .007, blend=0)
    edge = patches("edge", body, [spl("e", [(.31, .66, .52, .035), (.31, .87, .22, .035), (.28, 1.05, -.14, .025)], w, 0, **M)], w, .014, blend=0)
    lg = legs("fl", w, [(.17, .70, .32, .12), (.19, .36, .36, .085), (.19, .09, .40, .075)], k, .06)+legs("hl", c, [(.17, .66, -.38, .15), (.19, .34, -.42, .09), (.19, .09, -.38, .07)], k, .05)
    tl = [spl("tail", [(0, .74, -.52, .11), (0, .82, -.84, .19), (0, .72, -1.20, .21), (0, .46, -1.46, .13)], "#5e544c", .03)]
    tl += [spl(f"fr{i}", [(x, .74-.04*i, -.8-.2*i, .09), (x*1.6, .42-.05*i, -.96-.2*i, .04)], "#5e544c", .02, **M) for i, x in enumerate((.08, .09, .07))]
    E = eyes(head[:2], (0, .84, .70), 62, 18, .04, .2)
    return beast(t, d, ["ant eater", "ant bear"], "Giant anteater: very long thin snout and tongue, grey body with a black white-edged shoulder stripe and a huge bushy tail.", body+head+[band, edge]+lg+tl, E, body, setting="forest")
def mutt(t, d):
    c, w, br = "#c89460", "#f4ead6", "#6e4428"
    body = [spl("body", [(0, .76, .30, .26), (0, .76, -.04, .23), (0, .78, -.38, .21)], c, 0)]
    head = [spl("neck", [(0, .82, .34, .2), (0, 1.12, .52, .15)], c, .06), B_("head", (0, 1.22, .58), (.46, .42, .42), c, .04), spl("snout", [(0, 1.15, .72, .14), (0, 1.11, .93, .10)], w, .04), B_("nose", (0, 1.16, 1.03), (.13, .10, .09), "#1c1414", .005),
            spl("tongue", [(.03, 1.04, .90, .05), (.05, .93, .95, .035)], "#e86a78", .005), B_("chest", (0, .72, .45), (.30, .38, .24), w, .05)]
    ears_ = [spl("ear_up", [(.14, 1.36, .54, .10), (.22, 1.54, .52, .08), (.27, 1.70, .50, .025)], br, .02), spl("ear_flop", [(-.14, 1.38, .54, .09), (-.30, 1.42, .55, .09), (-.37, 1.16, .60, .07)], br, .02)]
    scruff = [spl(f"tuft{i}", [(x, y, z, .065), (x*1.5, y+dy, z+dz, .022)], col, .02) for i, (x, y, z, dy, dz, col) in enumerate(((.02, 1.40, .58, .13, .06, c), (-.04, 1.40, .52, .11, -.02, c), (.15, 1.10, .76, -.12, .02, w), (-.15, 1.10, .76, -.12, .02, w)))]
    patch_ = patches("patch", body+head[1:2], [B_("a", (.14, 1.29, .76), (.22, .22, .24), br, 0), B_("b", (.2, .92, -.08), (.34, .36, .5), br, 0), B_("c", (-.2, .74, -.42), (.3, .3, .3), br, 0)], br, .007, blend=0)
    lg = legs("fl", c, [(.15, .72, .32, .11), (.16, .40, .35, .07), (.16, .09, .38, .065)], w, .06)+legs("hl", c, [(.14, .74, -.36, .14), (.18, .44, -.28, .08), (.17, .26, -.46, .065), (.17, .09, -.40, .065)], w, .07)
    tl = [spl("tail", [(0, .86, -.54, .07), (0, 1.10, -.74, .08), (0, 1.34, -.70, .06)], c, .02), spl("tip", [(0, 1.30, -.71, .07), (0, 1.48, -.60, .03)], w, .02)]
    E = bigeyes(head[1:2], (0, 1.22, .58), 30, 16, .055)
    return beast(t, d, ["dog", "mongrel", "doggy", "stray dog"], "Scruffy mixed-breed dog: tan with brown patches, one ear up and one flopped, white muzzle, chest and paws, tongue out and a curly tail.",
                 body+head+ears_+scruff+[patch_]+lg+tl, E, body, setting="home")
def racehorse(t, d):
    C, BL, MZ, H2 = "#7a3c1e", "#1e1614", "#3c2a24", "#2a1e1a"
    H, L = 1.55, 1.50
    b, nk, hd, under, F_, ax = equine(H, L, .25, .085, C, BL, MZ, .62)
    hair = [*mane(F_, ax, 1.07, BL, H2), *fore(BL, 1.07), *horse_tail(H, L, 1.07, BL, H2)]
    wrap_ = lambda n, grow, col, z, ln, lo: grp(n, [grp("skin", inflate(b.core, grow, col)), box("cut", [0, H, z], [1.2, H*2-2*lo, ln], col, mode="intersect", round=.04)])
    cloth = [wrap_("cloth", .025, "#2f6ad8", -.02, .66, H*.72)]
    saddle = [wrap_("seat", .06, "#8a4a22", -.02, .40, H*.86), ball("pommel", [0, H*.99, .16], [.2, .13, .14], "#6e3818"), ball("cantle", [0, H*.99, -.2], [.26, .15, .14], "#6e3818"),
              grp("girth", [grp("skin", inflate(b.core, .04, "#4a2814")), box("cut", [0, H*.6, .03], [1.2, H, .09], "#4a2814", mode="intersect")]),
              grp("stirrup", [rod("strap", [.27, H*.85, .06], [.31, H*.62, .06], .022, "#4a2814"), box("iron", [.31, H*.60, .06], [.05, .03, .13], "#c8ccd2")], mirror="x")]
    return animal("racehorse", ["race horse", "horse", "thoroughbred"], "Racehorse: lean chestnut horse on long legs with black mane and tail, wearing a plain blue saddle cloth and a brown saddle with stirrups.",
                  "meat", b.core, [*under, *hd["coat"]], hd, b.horn, extra=[("Hair", "hair", [grp("hair", hair)], .75), ("Cotton", "cotton", cloth, .8), ("Leather", "leather", saddle, .6)])

# ---------------------------------------------------------------- tale figures (painted, as the dwarf and elf)
def werewolf_figure(t, d):
    fur, dk, muz, shirt, pants = "#8a7460", "#4a3a2e", "#d8c4a4", "#c83c34", "#3c5a8a"
    m, sk, tp, lg, shoes = person(1.5, .5, fur, shirt, pants, dk, hw=.2)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] in ("head", "neck", "eye", "glint")]
    a1, h1 = arm("arm_r", (.19, sy-.04, 0), (.42, .80, .12), .07, shirt, fur, .075); a2, h2 = arm("arm_l", (-.19, sy-.04, 0), (-.42, .80, .12), .07, shirt, fur, .075)
    sk += [h1, h2, ball("muzzle", [0, hy-.34*r, .98*r], [1.0*r, .7*r, .8*r], muz), ball("nose", [0, hy-.16*r, 1.38*r], [.42*r, .3*r, .28*r], "#1c1414"),
           box("fang", [.22*r, hy-.66*r, 1.12*r], [.13*r, .24*r, .13*r], "#ffffff", mirror="x", round=.3), box("mouth", [0, hy-.52*r, 1.36*r], [.5*r, .06*r, .2*r], "#5a2420"),
           spl("ear", [(.60*r, hy+.66*r, 0, .34*r), (.90*r, hy+1.20*r, -.02, .2*r), (1.08*r, hy+1.62*r, -.04, .06*r)], fur, 0, mirror="x"),
           spl("cheek", [(.80*r, hy-.2*r, .2*r, .36*r), (1.45*r, hy-.55*r, .1*r, .07*r)], fur, 0, mirror="x"), spl("tuft", [(0, hy+.85*r, .25*r, .3*r), (0, hy+1.35*r, .45*r, .07*r)], dk, 0),
           box("brow", [.34*r, hy+.24*r, .96*r], [.4*r, .11*r, .12*r], dk, mirror="x", rotate=[0, 0, 14], round=.4),
           *[rod(f"claw{i}", [s*.44+dx, .77, .15], [s*.45+dx*1.3, .70, .18], .017, "#f4ead6") for i, (s, dx) in enumerate([(s, dx) for s in (-1, 1) for dx in (-.035, 0, .035)])],
           ball("foot", [m["lx"], .08, .10], [.2, .16, .34], fur, mirror="x"), *[ball(f"toe{i}", [m["lx"]+dx, .06, .26], .08, fur, mirror="x") for i, dx in enumerate((-.06, 0, .06))],
           spl("tail", [(0, hip, -.12, .07), (.12, hip-.15, -.35, .11), (.22, hip-.02, -.5, .05)], fur, 0)]
    tp += a1+a2+[belt(m, hip+.05, "#4a2c1a")]
    lg += [waist(m, pants)]
    return fig(None, ["werewolf", "wolf man"], "Painted friendly werewolf: furry wolf head with pointed ears and two little fangs, torn red shirt, blue trousers, clawed paws and a bushy tail.",
               [("Ceramic", sk), ("Ceramic_shirt", tp), ("Ceramic_trousers", lg)], depicts="werewolf")
def goblin_figure(t, d):
    skin, vest, pants, sack = "#7cbc3c", "#8a5a2c", "#5a4478", "#c8a468"
    m, sk, tp, lg, shoes = person(1.0, .46, skin, vest, pants, skin, hw=.15)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if x["name"] not in ("ear", "nose", "cheek")]
    a1, h1 = arm("arm_r", (.12, sy-.02, 0), (.32, .36, .10), .045, skin, skin, .05); a2, h2 = arm("arm_l", (-.12, sy-.02, 0), (-.27, .34, .08), .045, skin, skin, .05)
    sk += a1+a2+[h1, h2, spl("ear", [(.90*r, hy-.05*r, 0, .3*r), (1.60*r, hy+.22*r, -.02, .2*r), (2.15*r, hy+.55*r, -.05, .05*r)], skin, 0, mirror="x"),
                 spl("nose", [(0, hy-.12*r, .92*r, .24*r), (0, hy-.24*r, 1.42*r, .11*r)], "#6aa830", 0), box("tooth", [.2*r, hy-.56*r, .90*r], [.11*r, .18*r, .09*r], "#ffffff", mirror="x", round=.3),
                 ball("foot", [m["lx"], .045, .07], [.15, .09, .24], skin, mirror="x")]
    hat_ = [lathe("cap", [0, hy+1.0*r, -.06*r], [[1.02*r, -.45*r], [.8*r, .05*r], [.35*r, .45*r], [.06, .7*r]], "#c8502c")]
    bag = [ball("sack", [.34, .17, .12], [.28, .3, .28], sack), rod("neck", (.33, .26, .12), (.32, .38, .11), .045, sack), ball("coin", [.34, .32, .17], [.09, .09, .05], "#ffcc2c")]
    tp += [lathe("skirt", [0, hip+.01, 0], [[.19, -.08], [.155, .08]], vest), box("open", [0, sy-.12, .68*w], [.07, .22, .05], skin, round=.3), belt(m, hip+.06, "#3a2414"), box("buckle", [0, hip+.06, .72*w], [.07, .06, .04], "#ffc62b")]
    lg += [waist(m, pants)]
    return fig(None, ["goblin", "gremlin"], "Painted little goblin: green with very long pointed ears, a long nose, two teeth, a red cap, brown tunic and a sack with a gold coin.",
               [("Ceramic", sk), ("Ceramic_tunic", tp), ("Ceramic_trousers", lg), ("Ceramic_hat", hat_), ("Ceramic_sack", bag)], depicts="goblin")
def leprechaun_figure(t, d):
    skin, green, dg, be, gold = "#f0b890", "#2ca448", "#1a7030", "#e0661c", "#ffc62b"
    m, sk, tp, lg, shoes = person(1.05, .42, skin, green, dg, "#24201e", hw=.15)
    H, hip, w, sy, hy, r = (m[k] for k in ("H", "hip", "w", "sy", "hy", "r"))
    sk, tp = noarms(sk, tp); sk = [x for x in sk if not x["name"].startswith("smile")]
    a1, h1 = arm("arm_r", (.13, sy-.02, 0), (.34, .44, .12), .05, green, skin, .048); a2, h2 = arm("arm_l", (-.13, sy-.02, 0), (-.27, .36, .08), .05, green, skin, .048)
    beard = [ball("beard", [0, hy-.82*r, .55*r], [1.6*r, 1.05*r, .85*r], be), ball("moustache", [.28*r, hy-.36*r, .99*r], [.6*r, .24*r, .26*r], be, rotate=[0, 0, -16], mirror="x"), ball("side", [.85*r, hy-.35*r, .15*r], [.5*r, .9*r, .8*r], be, mirror="x"), ball("back", [0, hy-.3*r, -.45*r], [2.1*r, 1.5*r, 1.3*r], be)]
    hat_ = [cyl("brim", [0, hy+.68*r, 0], 1.45*r, .045, green, round=.3), lathe("crown", [0, hy+1.45*r, 0], [[.93*r, -.75*r], [1.05*r, .75*r]], green), cyl("band", [0, hy+.93*r, 0], 1.02*r, .35*r, "#24201e"), box("buckle", [0, hy+.93*r, 1.0*r], [.45*r, .38*r, .14*r], gold)]
    pot = [lathe("pot", [.23, .13, .14], [[.08, -.13], [.14, -.05], [.14, .04], [.11, .09]], "#2c2c34"), ring("rim", .20, .24, .135, .10, "#3c3c46", at=(.23, 0, .14))]
    coins = [ball(f"c{i}", [.23+x, .235+y, .14+z], [.1, .05, .1], gold) for i, (x, y, z) in enumerate(((0, .015, 0), (.055, -.01, .03), (-.055, -.005, .02), (0, -.01, -.06), (.01, -.01, .065)))]
    clover = [rod("stalk", (.34, .44, .12), (.36, .60, .14), .016, "#4a8a2a"), *[ball(f"cl{i}", [.36+.05*math.cos(a), .63+.05*math.sin(a), .14], [.085, .085, .035], "#58c83c") for i, a in enumerate((math.pi/2, math.pi*7/6, -math.pi/6))]]
    tp += a1+a2+[lathe("skirt", [0, hip+.0, 0], [[.2, -.09], [.155, .08]], green), belt(m, hip+.06, "#24201e"), box("bb", [0, hip+.06, .72*w], [.085, .07, .04], gold), *[ball(f"btn{i}", [0, sy-.07-.07*i, .70*w], .038, gold) for i in range(2)]]
    lg += [waist(m, dg), shoes, box("sb", [m["lx"], .085, .11], [.07, .05, .03], gold, mirror="x")]
    return fig(None, ["leprechaun", "little green man", "lucky elf"], "Painted leprechaun: green coat and tall buckled hat, ginger beard, a clover in one hand and a little pot of gold beside him.",
               [("Ceramic", sk+[h1, h2]), ("Ceramic_beard", beard), ("Ceramic_hat", hat_), ("Ceramic_coat", tp), ("Ceramic_trousers", lg), ("Ceramic_pot", pot), ("Ceramic_coins", coins), ("Ceramic_clover", clover)], depicts="leprechaun")

N, A, D = "nature", "animal", "decor"
TABLE = dict(dirt_pile=(N, 1.4), mud_puddle=(N, 1.6), puddle=(N, 1.4), snow_pile=(N, 1.5), sand_pile=(N, 1.4), coal=(N, .35), gravel_pile=(N, 1.3), moss_rock=(N, 1.3), iceberg=(N, 5.0), anthill=(N, .6), spider_web=(N, .9),
             orchid=(N, .55), violet=(N, .22), buttercup=(N, .3), willow_tree=(N, 5.0), maple_tree=(N, 5.0), bamboo=(N, 3.0), vine=(N, 2.0), thorn_branch=(N, 1.0), seeds=(N, .2), jade=(N, .2), amber=(N, .14))
TABLE = {n: (k, d, globals()[n]) for n, (k, d) in TABLE.items()}
# animals: the number is how many times life size (0 = life size); their size is what the model measures
for n, k in dict(tick=0, gopher=0, doe=0, leech=0, ferret=0, blue_jay=0, nightingale=0, viper=0, sardine=0, anteater=0, mutt=0, racehorse=0).items(): TABLE[n] = (A, k, globals()[n])
def sized_(fn, dim, k=0):
    def f(t, _):
        res = fn(t, dim)
        if k: res[1]["scale"] = k
        return res
    return f
for n, dim, k in (("tick", .25, 40), ("gopher", .35, 0), ("leech", .3, 3), ("ferret", .5, 0), ("viper", .7, 0), ("anteater", 1.8, 0), ("mutt", .8, 0)):
    TABLE[n] = (A, 0, sized_(globals()[n], dim, k))
for n, d in dict(werewolf_figure=1.6, goblin_figure=1.0, leprechaun_figure=1.1).items(): TABLE[n] = (D, 0, globals()[n])

if __name__ == "__main__": run(TABLE)
