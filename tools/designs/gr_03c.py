"""Sheet 3 rows 5-6: works, mills, bridges, pier, harbour and three landmarks. Front +z, metres. Bridges and pier run along x."""
import pathlib, sys, math, random
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
import grow_kit
_run, grow_kit.run = grow_kit.run, lambda *a, **k: None   # gr_03a ends in run(); only its helpers are wanted
from gr_03a import H, turned, walls, face, window, door, attic
from gr_03b import gable, near
grow_kit.run = _run; grow_kit.OUT.clear()
from grow_kit import *
from human_kit import head

STONE, STONE2, OAK, OAK2, RAIL, IRON, CONC = "#b4aa9a", "#a59c8e", "#9a6f48", "#855c3a", "#77736e", "#55585e", "#c3bfb6"


def rr(n, a, b, r, c, **k):
    return rod(n, a, b, r, c, round_=.3, **k)


def panels(out, xs, y0, y1, z, r, c, cross=True, posts=True, pre="w"):
    """Truss in the plane z: posts at xs, two chords, a diagonal or cross in every bay."""
    out += [rr(f"{pre}b", (xs[0], y0, z), (xs[-1], y0, z), r, c), rr(f"{pre}t", (xs[0], y1, z), (xs[-1], y1, z), r, c)]
    if posts: out += [rr(f"{pre}p", (x, y0, z), (x, y1, z), r, c) for x in xs]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        up_ = i < (len(xs)-1)/2
        out.append(rr(f"{pre}d", (a, y0 if up_ else y1, z), (b, y1 if up_ else y0, z), r*.8, c))
        if cross: out.append(rr(f"{pre}e", (a, y1 if up_ else y0, z), (b, y0 if up_ else y1, z), r*.8, c))


def track(x0, x1, y, z, gauge, ax="x", sleeper=.6, pre="s"):
    """(sleepers, rails) along x or z, sleepers' tops at y+.18."""
    n = int((x1-x0)/sleeper)+1; step = (x1-x0-.3)/(n-1); W = gauge+.9
    if ax == "x":
        sl = [grp(pre, [bx("sl", (x0+x1)/2-.14, (x0+x1)/2+.14, y, y+.18, z-W/2, z+W/2, OAK2)], repeat=lin(n, 1, 1, step, 0, 0))]
        rails = [bx("rail", x0, x1, y+.16, y+.36, z+s*gauge/2-.08, z+s*gauge/2+.08, RAIL) for s in (-1, 1)]
    else:
        sl = [grp(pre, [bx("sl", z-W/2, z+W/2, y, y+.18, (x0+x1)/2-.14, (x0+x1)/2+.14, OAK2)], repeat=lin(1, 1, n, 0, 0, step))]
        rails = [bx("rail", z+s*gauge/2-.08, z+s*gauge/2+.08, y+.16, y+.36, x0, x1, RAIL) for s in (-1, 1)]
    return sl, rails


def masonry(out, x0, x1, y0, y1, z0, z1, course=.75, c=STONE, c2=STONE2, block=1.5, proud=.07):
    """A stone pier: core and courses of separate blocks, offset row by row."""
    out.append(bx("core", x0+proud, x1-proud, y0, y1-.05, z0+proud, z1-proud, "#8b8377"))
    n = max(1, round((y1-y0)/course)); h = (y1-y0)/n
    for j in range(n):
        for axis in (0, 1):
            a, b = (x0, x1) if axis == 0 else (z0+.3, z1-.3)
            m = max(1, round((b-a)/block)); edges = [a] + [a+(b-a)*(i+(.5 if j % 2 else 0))/m for i in range(0 if j % 2 else 1, m)] + [b]
            for i, (p, q) in enumerate(zip(edges, edges[1:])):
                if q-p < .2: continue
                col = c if (i+j) % 3 else c2
                for s in (0, 1):
                    if axis == 0: out.append(bx("st", p+.025, q-.025, y0+j*h+.02, y0+(j+1)*h-.02, z0 if not s else z1-.3, z0+.3 if not s else z1, col, round=.08))
                    else: out.append(bx("st", x0 if not s else x1-.3, x0+.3 if not s else x1, y0+j*h+.02, y0+(j+1)*h-.02, p+.025, q-.025, col, round=.08))


# ------------------------------------------------------------ bridges and pier
@piece("suspension_bridge")
def suspension_bridge():
    # footbridge-to-road suspension bridge 64 m long, towers 20 m, deck 8 m wide at 5 m
    ST, DK, CB, AS = "#93a0ad", "#7d8a98", "#c3c9d0", "#6d6c6b"
    TX, TOP, Z = 16.0, 20.0, 4.3
    def cable(x):
        if abs(x) <= TX: return 7.2+(TOP-7.2)*(x/TX)**2
        t = (abs(x)-TX)/(30.5-TX); return TOP+(6.2-TOP)*t - 1.6*math.sin(math.pi*t)*.7
    steel, cab, stone, deck = [], [], [], []
    xs = [-30.5, -27, -23.5, -19.8, -16, -12.8, -9.6, -6.4, -3.2, 0, 3.2, 6.4, 9.6, 12.8, 16, 19.8, 23.5, 27, 30.5]
    for z in (-Z, Z):
        cab += [rr("cable", (a, cable(a), z), (b, cable(b), z), .3, CB) for a, b in zip(xs, xs[1:])]
        cab += [rr("hanger", (x, 4.8, z), (x, cable(x), z), .17, CB) for x in [i*1.6 for i in range(-17, 18)] if abs(abs(x)-TX) > .9]
    for sx in (-TX, TX):
        for z in (-Z-.1, Z+.1):
            steel.append(bx("leg", sx-.6, sx+.6, 1.8, TOP+.1, z-.5, z+.5, ST, round=.1))
            steel.append(bx("saddle", sx-.85, sx+.85, TOP-.1, TOP+.6, z-.65, z+.65, DK, round=.3))
        for y, h in ((TOP-1.6, 1.1), (13.2, .9), (3.4, .8)):
            steel.append(bx("cross", sx-.4, sx+.4, y, y+h, -Z, Z, ST))
        steel += [rr("brace", (sx, 14.1, s*Z), (sx, TOP-1.6, -s*Z), .2, ST) for s in (-1, 1)]
        masonry(stone, sx-2.0, sx+2.0, 0, 2.0, -Z-1.6, Z+1.6, course=.66, block=2.0)
    for sx in (-1, 1):
        a, b = sorted((sx*29, sx*32))
        masonry(stone, a, b, 0, 4.6, -Z-1.1, Z+1.1, course=.75, block=1.8)
        for z in (-Z, Z):
            stone.append(bx("block", a, b, 4.5, 6.2, z-.7, z+.7, STONE2, round=.08))
            stone.append(bx("cap", a-.2, b+.2, 6.15, 6.6, z-.85, z+.85, "#c2b9a9", round=.1))
        deck.append(bx("approach", a-.1, b, 4.55, 5.0, -Z+.6, Z-.6, AS))
    deck.append(bx("road", -29.2, 29.2, 4.55, 5.0, -Z+.45, Z-.45, AS))
    deck += [bx("line", -29, 29, 4.95, 5.04, -.09, .09, "#d9d3c0")]
    for z in (-Z+.3, Z-.3):
        panels(steel, [i*3.2 for i in range(-9, 10)], 3.7, 4.8, z, .14, DK, cross=False, pre="g")
        steel.append(rr("rail", (-29.2, 6.0, z), (29.2, 6.0, z), .14, ST))
        steel += [rr("post", (x, 4.9, z), (x, 6.0, z), .11, ST) for x in [i*2.6 for i in range(-11, 12)]]
    steel += [bx("floorbeam", x-.15, x+.15, 3.9, 4.6, -Z+.3, Z-.3, DK) for x in [i*3.2 for i in range(-9, 10)]]
    return "Suspension bridge 64 m: two braced steel towers on stone piers, hanging main cables with hangers, stiffened deck, stone anchorages", [
        layer("Steel", "steel", steel, finish="painted"), layer("Steel_cable", "steel", cab), layer("Stone", "stone", stone), layer("Concrete", "concrete", deck)]


@piece("covered_bridge")
def covered_bridge():
    # timber covered bridge 28 m long, 6.5 m wide, ridge 10 m
    W1, W2, W3 = "#8f6744", "#7d5838", "#a87f58"
    wood, deck, stone = [], [], []
    xs = [-13+i*3.25 for i in range(9)]
    for s in (-1, 1):
        z = s*3.0
        wood += [bx("post", x-.2, x+.2, 2.6, 7.4, z-.2, z+.2, W1) for x in xs]
        wood += [bx("sill", -13.6, 13.6, 2.6, 3.05, z-.26, z+.26, W2), bx("plate", -13.4, 13.4, 7.0, 7.45, z-.24, z+.24, W2),
                 bx("girt", -13.2, 13.2, 4.55, 4.85, z-.14, z+.14, W1)]
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            wood += [rr("x1", (a, 3.0, z), (b, 4.6, z), .1, W3), rr("x2", (a, 4.6, z), (b, 3.0, z), .1, W3)]
            lo, hi = (a, b) if i < 4 else (b, a)
            wood.append(rr("strut", (lo, 4.8, z), (hi, 7.1, z), .16, W1))
        # boarding under the floor line hides nothing: the bridge stays open as in the picture
    wood += [bx("tie", x-.15, x+.15, 7.05, 7.4, -3.0, 3.0, W2) for x in xs]
    for x in (-13, 13):
        wood += [bx("king", x-.16, x+.16, 7.3, 9.5, -.16, .16, W1)]
        wood += [rr("brace", (x, 7.4, s*1.9), (x, 8.7, 0), .13, W1) for s in (-1, 1)]
        wood += [rr("knee", (x, 6.0, s*3.0), (x, 7.2, s*1.9), .14, W1) for s in (-1, 1)]
    deck += [grp("planks", [bx("plank", -.27, .27, 2.95, 3.2, -2.9, 2.9, W3)], repeat=lin(50, 1, 1, .56, 0, 0))]
    deck += [bx("beam", -14, 14, 2.35, 2.98, z-.3, z+.3, W2) for z in (-2.3, 0, 2.3)]
    for sx in (-1, 1):
        masonry(stone, min(sx*10.8, sx*15), max(sx*10.8, sx*15), 0, 2.6, -3.9, 3.9, course=.52, block=1.3)
    h = H()
    gable(h, 0, 0, 27.0, 3.25, 7.35, 2.7, "x", ("#8a684c", "#765640"), ov=.7, vo=.8, tv=.18, n=8, mat="lumber", rl="Wood_roof", barge=W2)
    roof = [layer(n, m, sh, **kw) for n, (m, kw, sh) in h.L.items()]
    return "Covered bridge 28 m: open timber truss walls with braces, plank floor, shingled gable roof, two stone abutments", [
        layer("Wood", "lumber", wood), layer("Wood_deck", "oak", deck), layer("Stone", "stone", stone), *roof]


@piece("railroad_bridge")
def railroad_bridge():
    # steel through truss 40 m span on stone abutments, 52 m with approaches, truss 8 m high
    ST, DK = "#868c94", "#6f757d"
    steel, stone = [], []
    bot = [-20+i*5 for i in range(9)]; top = bot[1:-1]
    for z in (-3.0, 3.0):
        steel.append(bx("bottom", -20.4, 20.4, 3.1, 3.65, z-.25, z+.25, ST))
        steel.append(bx("top", top[0]-.2, top[-1]+.2, 10.6, 11.15, z-.25, z+.25, ST))
        steel += [rr("end", (s*20, 3.4, z), (s*15, 10.9, z), .3, ST) for s in (-1, 1)]
        steel += [bx("vert", x-.18, x+.18, 3.4, 10.9, z-.18, z+.18, ST) for x in top]
        for i, (a, b) in enumerate(zip(top, top[1:])):
            lo, hi = (a, b) if i >= 3 else (b, a)
            steel.append(rr("diag", (a, 10.8 if i < 3 else 3.5, z), (b, 3.5 if i < 3 else 10.8, z), .2, ST))
            if i in (2, 3): steel.append(rr("counter", (a, 3.5 if i < 3 else 10.8, z), (b, 10.8 if i < 3 else 3.5, z), .13, ST))
        steel += [bx("gusset", x-.55, x+.55, y-.4, y+.4, z-.28, z+.28, DK) for x in top for y in (3.5, 10.75)]
    for i, x in enumerate(top):
        steel.append(rr("strut", (x, 10.85, -3), (x, 10.85, 3), .18, DK))
    for a, b in zip(top, top[1:]):
        steel += [rr("lat", (a, 10.9, -3), (b, 10.9, 3), .2, DK), rr("lat", (a, 10.9, 3), (b, 10.9, -3), .2, DK)]
    for s in (-1, 1):   # portal frames leaning with the end posts
        for t in (.72, .97):
            steel.append(rr("portal", (s*(20-5*t), 3.4+7.5*t, -3), (s*(20-5*t), 3.4+7.5*t, 3), .2, DK))
        p, q = (s*(20-5*.72), 8.8), (s*(20-5*.97), 10.7)
        steel += [rr("px", (p[0], p[1], -3), (q[0], q[1], 0), .2, DK), rr("px", (p[0], p[1], 3), (q[0], q[1], 0), .2, DK)]
    steel += [bx("floorbeam", x-.2, x+.2, 2.9, 3.5, -3.0, 3.0, DK) for x in bot]
    steel += [bx("stringer", -26, 26, 3.35, 3.75, z-.15, z+.15, DK) for z in (-.8, .8)]
    sl, rails = track(-26, 26, 3.7, 0, 1.6, sleeper=.75)
    for sx in (-1, 1):
        masonry(stone, min(sx*18.2, sx*22), max(sx*18.2, sx*22), 0, 3.1, -4.2, 4.2, course=.62, block=1.4)
        masonry(stone, min(sx*24.5, sx*26), max(sx*24.5, sx*26), 0, 3.4, -2.2, 2.2, course=.68, block=1.4)
    return "Railway bridge 52 m: Pratt through truss with inclined end posts, portals and top bracing, sleepers and rails, stone abutments", [
        layer("Steel", "steel", steel, finish="painted"), layer("Oak_sleepers", "oak", sl), layer("Iron_rails", "iron", rails), layer("Stone", "stone", stone)]


@piece("pier")
def pier():
    # wooden pier 30 m long, 5 m wide, deck 3 m over the ground
    D1, D2, P1, P2 = "#b48a60", "#a67d55", "#7b5a40", "#6c4e38"
    deck = [grp("planks", [bx("plank", -.215, .215, 2.86, 3.08, -2.5, 2.5, D1 if k == 0 else D2)], at=[k*.5-.25, 0, 0], repeat=lin(30, 1, 1, 1.0, 0, 0)) for k in (0, 1)]
    deck += [bx("stringer", -15, 15, 2.6, 2.9, z-.15, z+.15, P2) for z in (-1.9, 0, 1.9)]
    piles, braces, iron, lamp = [], [], [], []
    xs = [-14.3+i*4.766 for i in range(7)]
    for i, x in enumerate(xs):
        for s in (-1, 1):
            piles.append(cyl("pile", [x, 2.1, s*2.55], .27, 4.2, P1, round=.1))
            piles.append(cyl("cap", [x, 4.2, s*2.55], .31, .16, P2, round=.2))
        braces += [bx("capbeam", x-.18, x+.18, 2.3, 2.66, -2.6, 2.6, P2),
                   rr("x", (x+.05, .4, -2.55), (x+.05, 2.4, 2.55), .1, P2), rr("x", (x-.05, .4, 2.55), (x-.05, 2.4, -2.55), .1, P2)]
    for a, b in zip(xs, xs[1:]):
        for s in (-1, 1):
            braces += [rr("y", (a, .4, s*2.62), (b, 2.3, s*2.62), .09, P2), rr("y", (a, 2.3, s*2.5), (b, .4, s*2.5), .09, P2)]
    for x in (xs[1], xs[3], xs[5]):
        iron += [cyl("foot", [x+.7, 3.2, -2.15], .26, .25, IRON), cyl("lpost", [x+.7, 5.1, -2.15], .16, 4.0, IRON),
                 rr("arm", (x+.7, 7.0, -2.15), (x+.7, 7.0, -1.3), .15, IRON), cyl("hood", [x+.7, 6.95, -1.3], .34, .2, IRON, round=.4)]
        lamp.append(ball("glass", [x+.7, 6.75, -1.3], .4, "#fff3cf"))
    return "Wooden pier 30 m: plank deck on stringers and cap beams, fourteen piles with cross bracing, three lamp posts", [
        layer("Wood_deck", "oak", deck), layer("Log", "log", piles), layer("Wood", "lumber", braces), layer("Iron", "iron", iron, finish="painted"), layer("Lamp", "lamp", lamp)]


# ------------------------------------------------------------ mine, tunnel, mills
ROCKS = ("#9d968a", "#8b857b", "#aaa294")


def boulders(seed, spots, size, squash=.8):
    """Faceted rocks: rounded boxes turned at random about the given places."""
    rnd = random.Random(seed); out = []
    for i, (x, y, z, *k) in enumerate(spots):
        d = size*(k[0] if k else 1)
        dim = P(d*rnd.uniform(.85, 1.2), d*rnd.uniform(.7, 1.0)*squash/.8, d*rnd.uniform(.8, 1.15))
        out.append(box("rock", P(x, max(y, max(dim)*.7), z), dim, ROCKS[i % 3], rotate=[rnd.randint(-32, 32), rnd.randint(-45, 45), rnd.randint(-32, 32)], round=.35, blend=.08))
    return out


def facets(seed, c, radii, n, color, lo=-.15, depth=(.84, .98), turn=.22):
    """Cuts that shave a rounded mass of half sizes radii into flat rock faces: big boxes just outside n tangent planes."""
    rnd = random.Random(seed); out = []; L = 3*max(radii)
    for i in range(n):
        y = lo+(1-lo)*(i+.5)/n; q = math.sqrt(max(0, 1-y*y)); f = i*2.39996
        d = (q*math.sin(f)+rnd.uniform(-turn, turn), y+rnd.uniform(-turn, turn)*.6, q*math.cos(f)+rnd.uniform(-turn, turn))
        l = math.hypot(*d); d = [v/l for v in d]; k = rnd.uniform(*depth)
        p = [radii[j]*d[j]*k for j in range(3)]
        g = [d[j]/radii[j] for j in range(3)]; l = math.hypot(*g); g = [v/l for v in g]
        size = .9*min(radii)
        out.append(box("facet", P(*[c[j]+p[j]+g[j]*size for j in range(3)]), [2*size]*3, color[i % len(color)], mode="sub", blend=.05,
                       rotate=[round(math.degrees(math.acos(max(-1, min(1, g[1])))), 2), round(math.degrees(math.atan2(g[0], g[2])), 2), 0]))
    return out


def crag(n, seed, c, radii, cuts=40, **k):
    return grp(n, [ball("mass", list(c), [2*r for r in radii], ROCKS[0]), *facets(seed, c, radii, cuts, ROCKS, **k)])


@piece("mine_entrance")
def mine_entrance():
    # rocky mouth of a mine 11 m wide, 7 m high, timber frames, rails running out
    T1, T2, DARK_ = "#8d6038", "#7a502f", "#2f2a26"
    lumps = [crag("main", 4, (0, .8, -.6), (5.6, 6.2, 4.4), 46), crag("left", 8, (-3.9, .6, 1.5), (2.3, 3.6, 2.2), 22), crag("right", 9, (3.9, .5, 1.4), (2.4, 3.1, 2.3), 22),
             crag("brow", 12, (-.3, 4.6, 1.3), (3.0, 1.7, 2.0), 20, lo=-.8), crag("peak", 13, (-1.5, 5.4, -1.0), (2.2, 1.8, 2.0), 18)]
    for g in lumps: g["blend"] = .12
    hill = grp("hill", lumps+[bx("drift", -1.75, 1.75, -1, 3.45, -1.9, 7, DARK_, mode="sub", blend=.06), bx("floorcut", -12, 12, -9, 0, -12, 12, DARK_, mode="sub")])
    timber = []
    for k, z in enumerate((3.05, 1.2, -.6)):
        timber += [bx("post", s*1.5-.22, s*1.5+.22, 0, 3.25, z-.22, z+.22, T1) for s in (-1, 1)]
        timber.append(bx("cap", -2.35 if k == 0 else -1.8, 2.35 if k == 0 else 1.8, 3.15, 3.65, z-.27, z+.27, T2, round=.06))
        timber += [rr("knee", (s*1.4, 2.25, z), (s*.65, 3.2, z), .14, T2) for s in (-1, 1)]
    timber += [bx("lag", -1.8, 1.8, 3.42, 3.55, z, z+.3, T2) for z in (2.3, 1.7, .4, -.1)]
    sl, rails = track(-1.8, 7.2, .08, 0, 1.0, ax="z", sleeper=.55)
    soil = [box("floor", [0, .06, 2.0], [6.4, .14, 7.0], "#8c7459", round=.06), cyl("apron", [0, .055, 4.4], 3.3, .13, "#8c7459", round=.3, blend=.2)]
    rubble = boulders(11, [(-2.6, .2, 4.0), (-3.2, .2, 4.4, .7), (-2.4, .15, 4.7, .55), (2.5, .2, 4.3, .8), (2.9, .15, 5.0, .6), (2.2, .15, 4.9, .45), (-3.5, .3, 3.5, 1.3), (3.6, .3, 3.5, 1.2)], .75)
    return "Mine entrance 11 m: heaped rock around a dark drift with three timber frames, ore track running out, fallen stones", [
        layer("Stone", "stone", [hill, grp("rubble", rubble)]), layer("Wood", "lumber", timber), layer("Oak_sleepers", "oak", sl), layer("Iron", "iron", rails), layer("Soil", "soil", soil)]


def arch_cut(n, a, sp, z0, z1, c, bottom=-1.0, **k):
    return grp(n, [bx("low", -a, a, bottom, sp, z0, z1, c), cyl("round", [0, sp, (z0+z1)/2], a, z1-z0, c, axis="z")], **k)


@piece("tunnel")
def tunnel():
    # single track rail tunnel: hill 14 x 10 x 10 m, opening 5.4 m wide and 6.2 m high, portals on both ends
    A, SP = 2.7, 3.5
    W, W2, V1, V2, IN = "#b3a998", "#a0968a", "#c4baa8", "#aea391", "#4a443e"
    lumps = [crag("main", 21, (0, 0, 0), (6.9, 8.6, 7.4), 56, depth=(.82, .97)), crag("l", 22, (-4.6, 1.0, 1.6), (2.6, 5.0, 3.4), 24), crag("r", 23, (4.6, .8, -1.4), (2.7, 4.6, 3.6), 24),
             crag("top", 24, (-1.6, 6.8, -.8), (3.2, 2.2, 3.2), 22), crag("top2", 25, (2.4, 6.4, 1.6), (2.4, 2.0, 2.6), 20)]
    for g in lumps: g["blend"] = .12
    hill = grp("hill", [grp("heart", [bx("core", -4.6, 4.6, 0, 7.0, -4.5, 4.5, ROCKS[1], round=.35), *facets(31, (0, 0, 0), (5.7, 8.3, 7.0), 34, ROCKS, depth=(.92, .99))]), bx("saddle", -3.5, 3.5, 4.5, 6.9, -4.5, 4.5, ROCKS[1], round=.25), *lumps, bx("clip", -9, 9, 0, 12, -4.55, 4.55, ROCKS[1], mode="intersect"), arch_cut("way", A+.25, SP, -8, 8, IN, mode="sub")])
    stone = []
    for s in (-1, 1):
        z0, z1 = sorted((s*4.2, s*5.0))
        face_ = [bx("wall", -4.6, 4.6, 0, 7.6, z0, z1, W)]
        face_ += [bx("joint", -5, 5, y-.03, y+.03, s*5.0-.07, s*5.0+.07, W2, mode="sub") for y in [i*.75 for i in range(1, 10)]]
        face_ += [bx("vj", x-.03, x+.03, j*.75, (j+1)*.75, s*5.0-.07, s*5.0+.07, W2, mode="sub") for j in range(10) for x in ([-3.9, 3.9] if j % 2 else [-3.3, 3.3]) if j < 8]
        face_ += [bx("vj", x-.03, x+.03, 6.75, 7.5, s*5.0-.07, s*5.0+.07, W2, mode="sub") for x in (-2.4, -.8, .8, 2.4)]
        face_.append(arch_cut("hole", A+.55, SP, -8, 8, IN, mode="sub"))
        stone.append(grp("face", face_))
        za, zb = sorted((s*4.75, s*5.2))
        for i in range(13):
            t = math.radians(-90+180*(i+.5)/13)
            stone.append(box("voussoir", P((A+.36)*math.sin(t), SP+(A+.36)*math.cos(t), (za+zb)/2), [.62 if i != 6 else .72, .8 if i != 6 else 1.05, zb-za], V1 if i % 2 else V2, rotate=[0, 0, round(-math.degrees(t), 3)], round=.05))
        for x in (-1, 1):
            stone += [bx("jamb", x*(A+.36)-.41, x*(A+.36)+.41, j*.7+.02, (j+1)*.7-.02, za, zb, V1 if j % 2 else V2, round=.05) for j in range(5)]
            stone.append(bx("pilaster", x*4.6-.55, x*4.6+.55, 0, 7.7, *sorted((s*4.1, s*5.35)), W2, round=.04))
            stone.append(bx("pcap", x*4.6-.7, x*4.6+.7, 7.65, 8.05, *sorted((s*3.95, s*5.5)), V1, round=.08))
        stone += [bx("cornice", -4.2, 4.2, 6.95, 7.25, *sorted((s*4.5, s*5.3)), V1, round=.08), bx("coping", -4.2, 4.2, 7.55, 7.85, *sorted((s*4.1, s*5.2)), V1, round=.08)]
    lining = [grp("lining", [arch_cut("out", A+.3, SP, -4.3, 4.3, IN, bottom=0), arch_cut("in", A, SP, -9, 9, IN, mode="sub")])]
    sl, rails = track(-7.0, 7.0, .06, 0, 1.5, ax="z", sleeper=.6)
    gravel = [bx("bed", -2.75, 2.75, 0, .1, -7.0, 7.0, "#8d877d")]
    cap = crag("turf", 21, (0, .14, 0), (6.9, 8.6, 7.4), 56, depth=(.82, .97))
    grass = [grp("cap", [cap, bx("keep", -9, 9, 6.3, 12, -4.3, 4.3, "#7d8f4a", mode="intersect")])]
    for q in [cap["children"][0]]+cap["children"][1:]: q["color"] = "#7d8f4a"
    return "Rail tunnel through a rocky hill: dressed stone portals with voussoir arches, pilasters and coping at both ends, lined bore, track", [
        layer("Stone", "stone", [hill]), layer("Stone_portal", "stone", stone+lining), layer("Gravel", "gravel", gravel), layer("Oak_sleepers", "oak", sl), layer("Iron", "iron", rails), layer("Grass", "grass", grass)]


def battens(h, W, f, u0, u1, y0, y1, c, every=1.3, layer_="Wood_battens"):
    """Upright cover strips on one wall face."""
    n = max(1, round((u1-u0)/every))
    for i in range(n+1):
        x, z, ry = face(W, f, u0+(u1-u0)*i/n)
        h.put(layer_, "lumber", turned("batten", [bx("b", -.06, .06, 0, y1-y0, -.02, .05, c)], x, y0, z, ry))


@piece("watermill")
def watermill():
    # timber mill 7 x 8 m on a stone ground course, ridge 10.4 m, undershot wheel 6.6 m across on the right
    W_, B, TR, RF, WH, WH2 = "#a88360", "#93704f", "#6e5038", ("#957a62", "#866c56"), "#8c5d3e", "#774d34"
    h = H()
    X0, X1, Z = -4.0, 2.6, 3.6
    base = walls(h, "Stone_base", "stone", X0, X1, -Z, Z, 0, 1.4, STONE, t=.4)
    wl = walls(h, "Wood", "lumber", X0+.05, X1-.05, -Z+.05, Z-.05, 1.4, 7.0, W_)
    for u, y in ((-2.9, 4.6), (1.4, 4.6)): window(h, wl, "f", u, y, .85, 1.25)
    for u in (-2.9, 1.4): window(h, wl, "b", u, 4.6, .85, 1.25)
    for u in (-1.6, 1.6): window(h, wl, "l", u, 4.6, .85, 1.25)
    window(h, wl, "l", 0, 2.0, .85, 1.25)
    window(h, wl, "f", 1.4, 2.0, .9, 1.3)
    door(h, wl, "f", -1.4, 1.4, 1.3, 2.4, TR, tc=B)
    gable(h, (X0+X1)/2, 0, 2*Z, (X1-X0)/2, 7.0, 3.2, "z", RF, wall=("Wood_gable", "lumber", W_), ov=.55, vo=.55, n=7, mat="lumber", rl="Wood_roof", barge=TR)
    cx = (X0+X1)/2
    for zz, ry in ((Z, 0), (-Z, 180)): attic(h, cx, 7.6, zz, ry, .7, .9, TR)
    for f, a, b, y0, y1 in (("f", -3.4, 2.0, 6.0, 6.95), ("f", -.2, .5, 1.4, 6.9), ("b", -1.5, 0.3, 1.4, 6.9), ("r", -3.0, 3.0, 1.4, 6.9)):
        battens(h, wl, f, a, b, y0, y1, B)
    for x in (X0+.05, X1-.05):
        for zz in (-Z+.05, Z-.05): h.put("Wood_battens", "lumber", bx("corner", x-.14, x+.14, 1.4, 7.0, zz-.14, zz+.14, TR))
    # porch along the front
    h.put("Wood_porch", "lumber", bx("floor", X0, 1.0, 1.15, 1.4, Z-.05, Z+2.1, B))
    for x in (X0+.2, -1.9, .8):
        h.put("Wood_porch", "lumber", bx("post", x-.12, x+.12, 1.3, 3.95, Z+1.75, Z+1.99, TR))
        h.put("Stone_base", "stone", bx("foot", x-.3, x+.3, 0, 1.2, Z+1.65, Z+2.1, STONE2, round=.08))
    h.put("Wood_porch", "lumber", bx("beam", X0, 1.0, 3.9, 4.08, Z+1.75, Z+2.0, TR))
    for k in range(5):
        a = k/5; h.put("Wood_roof", "lumber", box("porchroof", P((X0+1.0)/2, 4.55-.55*(k+.5)/5+.0, Z+2.4*(k+.5)/5), [5.5, .14, .56], RF[k % 2], rotate=[14, 0, 0]))
    steps = [bx("step", -2.1, -.7, 0, 1.15*(3-k)/3, Z+2.05+.32*k, Z+2.4+.32*k, STONE) for k in range(3)]
    h.put("Stone_base", "stone", *steps)
    # race and wheel
    cy, R, wx = 3.55, 3.2, 3.75
    race = [bx("bed", X1-.1, 5.2, 0, .2, -4.6, 4.6, STONE2)]
    race += [bx("wall", 5.0, 5.7, 0, 1.45, -4.6, 4.6, STONE2, round=.03), bx("pier", 4.95, 5.75, 0, cy-.2, -.65, .65, STONE, round=.06)]
    race += [bx("cope", 4.92, 5.78, 1.4, 1.65, -4.6+i*1.53, -4.6+i*1.53+1.47, STONE if i % 2 else STONE2, round=.1) for i in range(6)]
    race += [bx("end", 3.0, 5.7, 0, .9, z-.25, z+.25, STONE, round=.08) for z in (-4.5, 4.5)]
    race.append(bx("bearing", 5.0, 5.55, cy-.25, cy+.35, -.35, .35, TR, round=.2))
    h.put("Stone_race", "stone", *race)
    wheel = [cyl("axle", [3.85, cy, 0], .22, 2.9, WH2, axis="x"), cyl("hub", [wx, cy, 0], .55, 1.2, WH2, axis="x", round=.2), cyl("band", [wx+.62, cy, 0], .35, .12, IRON, axis="x")]
    for dx in (-.46, .46):
        wheel.append(grp("rim", [cyl("o", [0, 0, 0], R-.3, .2, WH, axis="x"), cyl("i", [0, 0, 0], R-.72, .6, WH, axis="x", mode="sub")], at=[wx+dx, cy, 0]))
        wheel += [box("spoke", [wx+dx, cy, 0], [.18, 2*R-1.0, .22], WH2, rotate=[a, 0, 0]) for a in (0, 45, 90, 135)]
    for i in range(20):
        a = i*18; r = R-.28
        wheel.append(box("paddle", P(wx, cy+r*cs(a), r*sn(a)), [1.12, .58, .12], WH if i % 2 else WH2, rotate=[a, 0, 0]))
    h.put("Wood_wheel", "oak", *wheel)
    h.parts["wheel"] = part(["Wood_wheel"], "spin", [wx, cy, 0], [1, 0, 0])
    about, layers, tags = h.done("Watermill: board-sided mill house on a stone course, shingled gable roof, porch, big paddle wheel on its axle over a dry stone race", sockets={"water": {"for": "water", "at": [3.8, .9, 2.8], "size": 2.0}})
    for l in layers:
        if l["name"] in ("Wood_wheel", "Stone_race"): l["_tag"].pop("hollow", None)
    return about, layers, tags


@piece("sawmill")
def sawmill():
    # open timber sawmill 14 x 8 m, ridge 8.6 m, saw deck 1.4 m up, circular blade 2.2 m
    FR, FR2, DK, PL, NEW, LOG, END = "#8a6240", "#7a5537", "#9d7a56", "#b08b62", "#d4a86c", "#80593c", "#cfa672"
    h = H()
    put = lambda *s, l="Wood": h.put(l, "lumber", *s)
    xs = [-5.5, -2.0, 1.8, 5.5]
    for x in xs:
        for z in (-3.0, 3.0):
            put(bx("post", x-.18, x+.18, 0, 5.0, z-.18, z+.18, FR))
            h.put("Stone_base", "stone", bx("pad", x-.34, x+.34, 0, .25, z-.34, z+.34, STONE, round=.1))
        put(bx("tie", x-.15, x+.15, 4.7, 5.0, -3.1, 3.1, FR2), bx("joist", x-.14, x+.14, 1.05, 1.35, -3.0, 3.0, FR2))
    for z in (-3.0, 3.0):
        put(bx("plate", -5.8, 5.8, 4.95, 5.25, z-.18, z+.18, FR2), bx("rail", -5.6, 5.6, 1.1, 1.4, z-.13, z+.13, FR2))
        for a, b in zip(xs, xs[1:]):
            put(rr("kl", (a, 3.9, z), (a+1.0, 4.95, z), .11, FR), rr("kr", (b, 3.9, z), (b-1.0, 4.95, z), .11, FR))
        put(rr("x1", (xs[0], .2, z), (xs[1], 1.2, z), .09, FR), rr("x2", (xs[2], 1.2, z), (xs[3], .2, z), .09, FR))
    put(grp("floor", [bx("board", -.24, .24, 1.33, 1.48, -3.05, 3.05, PL)], repeat=lin(22, 1, 1, .52, 0, 0)))
    gable(h, 0, 0, 11.6, 3.15, 5.2, 3.0, "x", ("#8f6c4b", "#7f5e40"), wall=("Wood_gable", "lumber", DK), ov=.6, vo=.5, tv=.16, n=6, mat="lumber", rl="Wood_roof", barge=FR2)
    for s in (-1, 1):
        for z in [-2.4+i*.6 for i in range(9)]:
            yy = 5.2+3.0*(1-abs(z)/3.15)
            put(bx("gbatten", s*5.8-.05, s*5.8+.05, 5.2, max(5.3, yy), z-.05, z+.05, FR2), l="Wood_battens")
        attic(h, s*5.8, 5.9, 0, 90*s, .9, .9, FR2)
    # lean-to roofs at both ends
    for s in (-1, 1):
        for k in range(4):
            put(box("lean", P(s*(5.65+2.0*(k+.5)/4), 4.75-1.05*(k+.5)/4, 0), [.55, .14, 7.0], "#8f6c4b" if k % 2 else "#7f5e40", rotate=[0, 0, -s*27.5]), l="Wood_roof")
        for z in (-3.0, 3.0):
            put(bx("lpost", s*7.3-.13, s*7.3+.13, 0, 3.95, z-.13, z+.13, FR), rr("lbrace", (s*7.3, 2.9, z), (s*6.3, 4.1, z), .09, FR))
        put(bx("lplate", s*7.3-.14, s*7.3+.14, 3.7, 3.95, -3.2, 3.2, FR2))
    # saw bench: carriage on two rails, a log on it, the blade standing through the slot
    put(*[bx("way", -5.0, 3.4, 1.45, 1.6, z-.08, z+.08, FR2) for z in (.55, 1.55)])
    put(*[bx("sled", x-.15, x+.15, 1.55, 1.8, .35, 1.75, DK) for x in (-4.3, -3.0, -1.7)])
    h.put("Log", "log", cyl("log", [-3.0, 2.25, 1.05], .48, 3.4, LOG, axis="x"), cyl("end", [-3.0, 2.25, 1.05], .42, 3.44, END, axis="x"))
    put(*[bx("bench", x-.1, x+.1, 1.45, 2.0, -.25, .25, FR2) for x in (-.55, 1.25)], bx("top", -.7, 1.4, 1.95, 2.08, -.28, -.1, FR2), bx("top2", -.7, 1.4, 1.95, 2.08, .1, .28, FR2))
    teeth = [cyl("disc", [.35, 2.05, 0], .95, .09, "#b9bdc2", axis="z")]
    teeth += [box("tooth", P(.35+.95*cs(a), 2.05+.95*sn(a), 0), [.2, .2, .085], "#b9bdc2", rotate=[0, 0, a+25]) for a in range(0, 360, 20)]
    h.put("Steel_blade", "steel", *teeth, cyl("hub", [.35, 2.05, 0], .18, .2, IRON, axis="z"))
    h.parts["blade"] = part(["Steel_blade"], "spin", [.35, 2.05, 0], [0, 0, 1])
    # stock: logs on bearers at the left, sawn planks stacked at the right
    for z in (-1, 1):
        put(bx("bearer", -6.2+z*1.4, -6.0+z*1.4, 0, .18, 3.7, 6.2, FR2))
    put(bx("skid", -5.64, -5.36, 0, .18, 2.9, 4.0, FR2))
    for i, (dz, y) in enumerate(((4.1, .52), (4.83, .52), (5.56, .52), (4.47, 1.13), (5.2, 1.13))):
        h.put("Log", "log", cyl("log", [-6.1+.12*(i % 2), y, dz], .36, 4.2, LOG, axis="x"), cyl("end", [-6.1+.12*(i % 2), y, dz], .3, 4.24, END, axis="x"))
    for x in (1.8, 3.6): put(bx("sticker", x-.08, x+.08, 0, .15, 2.9, 6.1, FR2))
    for j in range(5):
        for i in range(5):
            put(bx("plank", .9+.1*(j % 2), 4.3+.1*(j % 2), .15+j*.19, .31+j*.19, 3.85+i*.45, 4.26+i*.45, NEW if (i+j) % 2 else "#c89a60"), l="Wood_planks")
    # log chute at the right end
    a, b = (8.9, .35, -1.6), (5.4, 2.0, -1.6)
    l = math.dist(a, b); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
    put(grp("chute", [bx("floor", -l/2, l/2, -.14, 0, -.55, .55, DK), bx("l", -l/2, l/2, -.05, .4, .45, .6, FR), bx("r", -l/2, l/2, -.05, .4, -.6, -.45, FR)], at=P((a[0]+b[0])/2, (a[1]+b[1])/2, -1.6), rotate=[0, 0, round(ang-180, 3)]), l="Wood_chute")
    for x, y in ((8.5, .5), (7.1, 1.15)): put(*[bx("trestle", x-.09, x+.09, 0, y, z-.09, z+.09, FR2) for z in (-2.1, -1.1)], l="Wood_chute")
    about, layers, tags = h.done("Sawmill: open timber frame on pads, plank saw deck, circular blade and log carriage, gable roof with lean-tos, logs, planks and a log chute")
    for l_ in layers: l_["_tag"].pop("hollow", None)
    return about, layers, tags


# ------------------------------------------------------------ plants, dam, rig, harbour, shelter
CC, CC2, CC3, DKW = "#c9c5ba", "#b6b2a8", "#dedbd2", "#4a5158"


def bands(x0, x1, z0, z1, y, hh, step, w, deep=.7):
    """Window openings cut round all four walls of a block."""
    out = []
    n = int((x1-x0-1)/step); m = int((z1-z0-1)/step)
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n
        out.append(bx("win", x-w/2, x+w/2, y, y+hh, z1-deep, z1+1, DKW, mode="sub")); out.append(bx("win", x-w/2, x+w/2, y, y+hh, z0-1, z0+deep, DKW, mode="sub"))
    for i in range(m):
        z = z0+(z1-z0)*(i+.5)/m
        out.append(bx("win", x1-deep, x1+1, y, y+hh, z-w/2, z+w/2, DKW, mode="sub")); out.append(bx("win", x0-1, x0+deep, y, y+hh, z-w/2, z+w/2, DKW, mode="sub"))
    return out


@piece("nuclear_power_plant")
def nuclear_power_plant():
    # compact model-sized plant 100 x 70 m: two hyperboloid cooling towers 52 m, domed reactor 36 m, turbine halls
    concrete, pale, legs, ground, grass, steel = [], [], [], [], [], []
    ground.append(bx("slab", -60, 60, 0, 1.2, -39, 39, "#a9a59b", round=.05))
    grass += [bx("lawn", x0, x1, 1.1, 1.45, z0, z1, "#8a9560", round=.1) for x0, x1, z0, z1 in ((-57, -40, 16, 36), (-34, 2, 28, 36), (38, 57, 20, 36), (48, 57, -36, -18))]
    prof = [[17.5, 5.5], [14.2, 14], [11.6, 25], [10.4, 36], [10.6, 43], [11.8, 52]]
    for cx, cz, k in ((-38, -14, 1.0), (3, -16, 1.08)):
        out = [[r, 1.2+(h-1.2)*k] for r, h in prof]
        inner = [[out[0][0]-1.3, out[0][1]-1]] + [[r-1.3, h] for r, h in out[1:-1]] + [[out[-1][0]-1.3, out[-1][1]+1]]
        pale.append(grp("tower", [lathe("shell", [0, 0, 0], out, CC3), lathe("bore", [0, 0, 0], inner, "#77736b", mode="sub")], at=[cx, 0, cz]))
        top = out[-1][1]
        concrete.append(ring("lip", top-.9, top+.2, out[-1][0]+.45, out[-1][0]-1.3, CC, at=[cx, 0, cz]) if False else grp("lip", [cyl("o", [0, top-.35, 0], 12.25, 1.1, CC), cyl("i", [0, top-.35, 0], 10.4, 3, "#77736b", mode="sub")], at=[cx, 0, cz]))
        concrete.append(grp("foot", [cyl("o", [0, 1.8, 0], 19.6, 1.4, CC), cyl("i", [0, 1.8, 0], 17.9, 3, CC2, mode="sub")], at=[cx, 0, cz]))
        y1 = out[0][1]+.4
        for i in range(24):
            a, b = math.radians(i*15), math.radians(i*15+7.5)
            foot = (cx+18.6*math.cos(b), 1.2, cz+18.6*math.sin(b))
            for t in (a, a+math.radians(15)):
                legs.append(rod("leg", foot, (cx+17.0*math.cos(t), y1, cz+17.0*math.sin(t)), .55, CC2))
    # reactor building, dome and two tanks
    concrete += [cyl("drum", [29, 12.7, -8], 11, 23, CC), cyl("ring", [29, 24.4, -8], 11.5, 1.4, CC2), cyl("plinth", [29, 2.0, -8], 11.8, 1.6, CC2)]
    pale.append(grp("dome", [ball("ball", [0, 0, 0], 21.6, CC3), bx("keep", -20, 20, 0, 20, -20, 20, CC3, mode="intersect")], at=[29, 24.8, -8]))
    concrete += [cyl("vent", [29, 36.0, -8], 1.6, 2.0, CC2), bx("rib", 17.6, 19.0, 1.2, 24, -9.2, -6.8, CC2)]
    for x, z, r, hh in ((43.5, -4, 5.2, 15), (41.5, 9, 3.6, 9)):
        concrete += [cyl("tank", [x, 1.2+hh/2, z], r, hh, CC), cyl("tring", [x, 1.2+hh, z], r+.35, .9, CC2)]
        pale.append(grp("cap", [ball("ball", [0, 0, 0], [2*r, 1.3*r, 2*r], CC3), bx("keep", -9, 9, 0, 9, -9, 9, CC3, mode="intersect")], at=[x, 1.2+hh+.2, z]))
    # turbine halls in front
    halls = [(-4, 20, 8, 25, 11.0), (-18, -6, 14, 24, 8.0), (22, 34, 9, 18, 7.0)]
    for x0, x1, z0, z1, top in halls:
        concrete.append(grp("hall", [bx("body", x0, x1, 1.1, top, z0, z1, CC3), *bands(x0, x1, z0, z1, top-3.6, 2.0, 3.6, 2.2), bx("door", x0+2, x0+5, 1.1, 5.0, z1-.8, z1+1, DKW, mode="sub")]))
        concrete.append(grp("parapet", [bx("o", x0-.4, x1+.4, top-.3, top+.9, z0-.4, z1+.4, CC2), bx("i", x0+.8, x1-.8, top+.1, top+2, z0+.8, z1-.8, "#8f8c84", mode="sub")]))
        steel += [bx("unit", x, x+2.6, top, top+1.8, z0+2.5, z0+5, "#9aa2a8", round=.2) for x in (x0+2.5, x0+7.0)]
    steel += [rr("pipe", (x0, 4.5, z), (x1, 4.5, z), .7, "#9aa2a8") for x0, x1, z in ((20, 24, 12), (8, 27, 4))]
    steel += [rr("drop", (x, 4.5, z), (x, 1.0, z), .7, "#9aa2a8") for x, z in ((24, 12), (27, 4), (8, 4))]
    move = lambda v: [grp("block", v, at=[8, 0, 0])]
    towers = lambda v: [q for q in v if q["name"] in ("tower", "lip", "foot")]
    rest = lambda v: [q for q in v if q["name"] not in ("tower", "lip", "foot")]
    concrete, pale, steel = towers(concrete)+move(rest(concrete)), towers(pale)+move(rest(pale)), move(steel)
    return "Nuclear power station: two hollow cooling towers on slanted legs, domed reactor drum, tanks, turbine halls with windows, pipes", [
        layer("Concrete", "concrete", concrete+legs), layer("Concrete_pale", "concrete", pale), layer("Concrete_ground", "concrete", ground), layer("Grass", "grass", grass), layer("Steel", "steel", steel, finish="painted")]


def prism_zy(n, pts, x0, x1, c, soft=0, **k):
    """Convex outline in (z, y), counter-clockwise, extruded from x0 to x1."""
    return grp(n, [poly("p", pts, -(x1-x0)/2, (x1-x0)/2, c, soft=soft)], at=[(x0+x1)/2, 0, 0], rotate=[0, -90, 0], **k)


@piece("hydro_dam")
def hydro_dam():
    # gravity dam 70 m long, 28 m high, four spillway bays, powerhouse at the foot, dry stilling basin
    A, B, C, D = "#c2beb3", "#aeaa9f", "#d3cfc4", "#98948b"
    body, trim, floor, steel = [], [], [], []
    face_z = lambda y: 15-13*y/26
    X0, X1 = -36, 34
    body.append(grp("wall", [prism_zy("mass", [(-6, 0), (15, 0), (2, 26), (-6, 26)], X0, X1, A)]+[bx("bay", x+1.25, x+5.75, 21.0, 30, -8, 20, D, mode="sub") for x in (-19, -12, -5, 2)]
                    + [bx("joint", x-.12, x+.12, 0, 30, -20, 20, D, mode="sub") for x in ()]))
    for x in (-19, -12, -5, 2, 9):
        body.append(prism_zy("pier", [(-6.6, 0), (17.5, 0), (4.5, 27.5), (-6.6, 27.5)], x-1.25, x+1.25, C))
        body.append(bx("pierhead", x-1.4, x+1.4, 27.3, 29.3, -6.8, 4.8, C, round=.1))
    for x in (-19, -12, -5, 2):
        body.append(prism_zy("lip", [(12, 0), (19, 0), (19, 2.6), (12.5, 1.4)], x+1.2, x+5.8, B))
        steel.append(bx("gate", x+1.2, x+5.8, 20.6, 24.6, .6, 1.5, "#6d757c"))
        steel += [bx("gib", x+1.2, x+5.8, y, y+.5, 1.35, 1.9, "#59616a") for y in (21.4, 23.2)]
    trim += [bx("deck", -20.2, 10.2, 27.2, 28.2, -6.6, -.5, B), bx("par_b", -20, 10, 28.1, 29.4, -6.6, -5.8, C), bx("par_f", -20, 10, 28.1, 29.4, -1.3, -.5, C)]
    for a, b in ((X0, -20.4), (10.4, X1)):
        trim += [bx("par", a, b, 25.9, 27.3, z0, z0+.9, C) for z0 in (-6.2, 1.2)]
        trim.append(bx("cornice", a, b, 24.6, 25.3, 2.0, 3.0, B))
    trim += [bx("lamp", x-.3, x+.3, 27.2, 30.2, -6.2, -5.4, D) for x in (-33, -27, 15, 30)]
    # gate house tower on the right
    trim.append(grp("tower", [bx("t", 15, 22, 25.5, 37, -5.6, 1.6, C), *bands(15, 22, -5.6, 1.6, 32.5, 2.4, 2.8, 1.3), bx("door", 17.4, 19.6, 25.9, 29.5, .8, 2.5, DKW, mode="sub")]))
    trim += [bx("tcap", 14.5, 22.5, 36.8, 37.9, -6.1, 2.1, B, round=.1), bx("troof", 16.5, 20.5, 37.8, 39.0, -4, 0, C, round=.1)]
    # intake trash racks on the lake side
    trim += [bx("intake", x-.6, x+.6, 0, 22, -7.4, -5.8, B) for x in (-30, -26, -22, 14, 18, 22, 26)]
    # powerhouse on the right, at the toe
    body.append(grp("power", [bx("p", 13, 32, 0, 10, 8, 20, C), *bands(13, 32, 8, 20, 5.2, 2.8, 3.1, 1.3, deep=.6), bx("door", 20, 23, -.1, 3.6, 19.3, 21, DKW, mode="sub")]))
    trim += [bx("proof", 12.6, 32.4, 9.8, 10.7, 7.6, 20.4, B, round=.1), bx("p2", 17, 28, 10.5, 13.5, 9.5, 16, C), bx("p2roof", 16.6, 28.4, 13.4, 14.1, 9.1, 16.4, B), bx("shed", 30, 34, 0, 5.5, 18, 27, C), bx("shedroof", 29.6, 34.4, 5.3, 6.0, 17.6, 27.4, B)]
    # basin walls and floor
    for x0, x1 in ((-22, -19.4), (10, 12.6)):
        body.append(prism_zy("guide", [(8, 0), (29, 0), (29, 4.5), (8, 12)], x0, x1, B))
    floor += [bx("floor", -20, 11, 0, .9, 12, 29, "#8a867c"), bx("sill", -20, 11, 0, 1.8, 27.8, 29, B)]
    floor += [bx("block", x-1, x+1, .8, 2.2, 21, 23, B) for x in (-15.5, -8.5, -1.5, 5.5)]
    return "Hydro dam 70 m: sloped concrete wall, four gated spillway bays between piers, road deck, gate tower, powerhouse, dry stilling basin", [
        layer("Concrete", "concrete", body), layer("Concrete_trim", "concrete", trim), layer("Concrete_floor", "concrete", floor), layer("Steel", "steel", steel, finish="painted")], {
        "sockets": {"water": {"for": "water", "at": [-4.5, 1.6, 20], "size": 24}}}


def lat_tower(out, cx, cz, y0, y1, h0, h1, tiers, r, c, pre="d"):
    """Square tapering lattice: legs, a ring per tier and a cross on each face."""
    hw = lambda y: h0+(h1-h0)*(y-y0)/(y1-y0)
    ys = [y0+(y1-y0)*(1-(1-i/tiers)**1.25) for i in range(tiers+1)]
    Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sz in Q: out.append(rr(f"{pre}leg", (cx+sx*h0, y0, cz+sz*h0), (cx+sx*h1, y1, cz+sz*h1), r*1.35, c))
    for a, b in zip(ys, ys[1:]):
        for (px, pz), (qx, qz) in zip(Q, Q[1:]+Q[:1]):
            A, B = hw(a), hw(b)
            out += [rr(f"{pre}x", (cx+px*A, a, cz+pz*A), (cx+qx*B, b, cz+qz*B), r*.75, c), rr(f"{pre}y", (cx+qx*A, a, cz+qz*A), (cx+px*B, b, cz+pz*B), r*.75, c),
                    rr(f"{pre}h", (cx+px*B, b, cz+pz*B), (cx+qx*B, b, cz+qz*B), r*.8, c)]


def railing(out, x0, x1, z0, z1, y, c, hh=1.3, r=.28, every=4.0):
    pts = ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
    for a, b in zip(pts, pts[1:]+pts[:1]):
        out.append(rr("rail", (a[0], y+hh, a[1]), (b[0], y+hh, b[1]), r, c))
        n = max(1, round(math.dist(a, b)/every))
        out += [rr("post", (a[0]+(b[0]-a[0])*i/n, y-.1, a[1]+(b[1]-a[1])*i/n), (a[0]+(b[0]-a[0])*i/n, y+hh, a[1]+(b[1]-a[1])*i/n), r, c) for i in range(n)]


@piece("oil_rig")
def oil_rig():
    # fixed platform: jacket legs 24 m, two decks, derrick to 68 m, crane and helideck
    ST, DK, DECK, MOD, MOD2, Y = "#8e959c", "#6b7279", "#a9a89f", "#cfccc2", "#b4b9bd", "#d9a02c"
    frame, deck, mod, yellow, glass = [], [], [], [], []
    X, Z, x1, z1 = 17.0, 13.0, 12.5, 9.5
    leg = lambda sx, sz, y: (sx*(X+(x1-X)*y/24), y, sz*(Z+(z1-Z)*y/24))
    Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sz in Q:
        frame += [rr("leg", leg(sx, sz, 0), leg(sx, sz, 24.3), 1.15, ST), cyl("boot", [sx*X, .9, sz*Z], 1.7, 1.8, DK, round=.2), cyl("sleeve", list(leg(sx, sz, 12)), 1.5, 1.6, DK)]
    for (ax, az), (bx_, bz) in zip(Q, Q[1:]+Q[:1]):
        for a, b in ((1.5, 12), (12, 23)):
            frame += [rr("x", leg(ax, az, a), leg(bx_, bz, b), .5, ST), rr("y", leg(bx_, bz, a), leg(ax, az, b), .5, ST), rr("h", leg(ax, az, b), leg(bx_, bz, b), .6, ST)]
    frame += [rr("riser", (x, .2, z), (x, 24, z), .45, DK) for x, z in ((-3, 2), (0, 2), (3, 2))]
    deck += [bx("low", -17, 17, 24, 25.4, -12.5, 12.5, DECK, round=.02), bx("main", -20, 20, 32.2, 33.6, -14.5, 14.5, DECK, round=.02)]
    deck += [bx("edge", -20.2, 20.2, 31.7, 32.5, s*14.5-.4, s*14.5+.4, DK) for s in (-1, 1)]
    frame += [rr("col", (x, 25, z), (x, 32.4, z), .55, ST) for x in (-15.5, -5, 5, 15.5) for z in (-11.5, 11.5)]
    for x0_, x1_, z0_, z1_, c in ((-15, -5, 1, 10.5, MOD), (-3, 7, 3, 11, MOD2), (8.5, 15, -10, 9, MOD), (-15, -2, -10.5, -2, MOD2)):
        mod.append(grp("module", [bx("m", x0_, x1_, 25.3, 30.6, z0_, z1_, c), *bands(x0_, x1_, z0_, z1_, 27.4, 1.3, 2.6, 1.2, deep=.4)]))
        mod.append(bx("lid", x0_-.25, x1_+.25, 30.5, 31.0, z0_-.25, z1_+.25, DK))
    for x0_, x1_, z0_, z1_, top in ((-18, -10, -13, -4, 39.5), (7, 16, -13, -5, 37.5), (-6, 4, -13, -8.5, 36.5)):
        mod.append(grp("house", [bx("m", x0_, x1_, 33.5, top, z0_, z1_, MOD), *bands(x0_, x1_, z0_, z1_, 34.8, 1.4, 2.6, 1.2, deep=.4)]))
        mod.append(bx("lid", x0_-.3, x1_+.3, top-.1, top+.5, z0_-.3, z1_+.3, DK))
    railing(frame, -16.6, 16.6, -12.1, 12.1, 25.4, Y)
    railing(frame, -19.6, 19.6, -14.1, 14.1, 33.6, Y)
    # derrick
    mod.append(bx("drillfloor", -6, 4, 33.5, 36, -5, 5, MOD2, round=.02))
    lat_tower(frame, -1, 0, 35.9, 66, 4.6, 1.5, 6, .42, ST)
    deck += [bx("monkey", -4.4, 2.4, 52.0, 52.6, -3.4, 3.4, DK), bx("crown", -3, 1, 65.6, 66.6, -2, 2, DK)]
    frame += [cyl("sheave", [-1, 67.4, 0], 1.0, 1.0, DK, axis="z"), rr("pipe", (-1, 36, 0), (-1, 65.8, 0), .3, DK)]
    # crane
    yellow += [cyl("pedestal", [15.5, 37.0, 10], 1.6, 7.0, Y), bx("cab", 13.6, 17.8, 40.3, 43.6, 8.2, 11.8, Y, round=.15), bx("weight", 11.6, 13.8, 40.4, 42.6, 8.6, 11.4, "#a8791f", round=.1)]
    glass.append(bx("win", 17.6, 17.95, 41.6, 43.0, 8.7, 11.3, DKW))
    a, b = (17.0, 41.5, 10), (31.0, 59.0, 10)
    n = 9; pt = lambda t, s, up_: (a[0]+(b[0]-a[0])*t - up_*.78, a[1]+(b[1]-a[1])*t + up_*.62, 10+s*(1.3*(1-t)+.35))
    for s in (-1, 1):
        yellow += [rr("chord", pt(0, s, 0), pt(1, s, 0), .34, Y), rr("chord2", pt(0, s, .2), pt(.55, s, 2.0), .3, Y), rr("chord3", pt(.55, s, 2.0), pt(1, s, .1), .3, Y)]
        up_ = lambda t: .2+1.8*t/.55 if t < .55 else 2.0-1.9*(t-.55)/.45
        for i in range(n):
            t0, t1 = i/n, (i+1)/n
            yellow += [rr("z1", pt(t0, s, 0), pt((t0+t1)/2, s, up_((t0+t1)/2)), .22, Y), rr("z2", pt((t0+t1)/2, s, up_((t0+t1)/2)), pt(t1, s, 0), .22, Y)]
    yellow += [rr("cross", pt(i/n, -1, 0), pt(i/n, 1, 0), .24, Y) for i in range(n+1)]
    frame += [rr("stay", (14, 45.5, 10), pt(1, 0, 0), .2, DK), rr("mast", (14.5, 43.4, 10), (14, 45.6, 10), .4, DK), rr("fall", pt(1, 0, 0), (31.0, 47.5, 10), .2, DK)]
    yellow.append(box("hook", [31, 46.9, 10], [1.0, 1.4, .8], Y, round=.3))
    # helideck, braced back to the decks
    deck += [S("polygon", "pad", [-27, 37.2, 6], [18, 1.1, 18], "#8f968f", points=8), ring("circle", 37.6, 37.95, 6.2, 5.3, "#d8d4c2", at=[-27, 0, 6]) if False else
             grp("circle", [cyl("o", [0, 37.8, 0], 6.0, .34, "#d8d4c2"), cyl("i", [0, 37.8, 0], 5.0, 2, "#8f968f", mode="sub")], at=[-27, 0, 6])]
    frame += [rr("hs", (-18.5, y, z), (x, 36.8, z2), .5, ST) for y, z, x, z2 in ((25, 10, -30, 11), (25, 2, -30, 1), (33, 10, -24, 9), (33, 2, -24, 3))]
    frame += [rr("bridge", (-18, 33.2, 6), (-19, 36.9, 6), .7, DK), rr("flare", (-19, 34, -12), (-33, 46, -20), .5, ST), rr("flarestay", (-18, 40, -10), (-28, 41.8, -17.2), .25, DK)]
    mod += [cyl("vessel", [10, 35.6, 2], 1.9, 4.2, MOD), ball("vcap", [10, 37.6, 2], [3.8, 1.8, 3.8], MOD), cyl("tank", [5.5, 35.0, 9], 1.6, 7.0, Y, axis="x", round=.3)]
    return "Oil platform: braced splayed jacket legs, two decks with railed edges and cabins, lattice derrick, lattice crane, helideck and flare boom", [
        layer("Steel", "steel", frame, finish="painted"), layer("Steel_deck", "steel", deck, finish="painted", hollow=True), layer("Steel_module", "steel", mod, finish="painted", hollow=True),
        layer("Steel_crane", "steel", yellow, finish="painted"), layer("Glass", "glass", glass)]


@piece("harbor")
def harbor():
    # small fishing harbour 52 x 40 m: L-shaped stone quay, three timber jetties, two sheds, a jib crane; dry basin
    Q, Q2, Q3, PV = "#a89d8a", "#958b7a", "#beb6a5", "#b3ab9b"
    h = H()
    st = []
    st.append(bx("basin", -26, 26, 0, .7, -20, 20, "#6f756f"))
    def quay(x0, x1, z0, z1):
        st.append(bx("quay", x0, x1, .5, 3.6, z0, z1, Q, round=.02))
        st.append(bx("paving", x0+.6, x1-.6, 3.55, 3.75, z0+.6, z1-.6, PV))
        for a, b, fixed, ax in ((x0, x1, z1, 0), (z0, z1, x1, 1), (x0, x1, z0, 0), (z0, z1, x0, 1)):
            n = round((b-a)/2.6)
            for i in range(n):
                p, q = a+(b-a)*i/n+.06, a+(b-a)*(i+1)/n-.06
                for row, (y0, y1) in enumerate(((3.1, 3.75), (1.8, 3.0), (.7, 1.7))):
                    if row and (i+row) % 2: continue
                    col = Q3 if row == 0 else Q2
                    st.append(bx("st", p, q, y0, y1, fixed-.22, fixed+.16, col, round=.1) if ax == 0 else bx("st", fixed-.22, fixed+.16, y0, y1, p, q, col, round=.1))
    quay(-26, 26, -20, -7)
    quay(-26, -14, -7.2, 20)
    quay(17, 26, -7.2, 6)
    h.put("Stone_quay", "stone", *st)
    deck, piles, iron, wood = [], [], [], []
    for x, z0, z1 in ((-6, -7, 9), (7, -7, 5)):
        deck += [bx("plank", x-2, x+2, 2.5, 2.85, z0+i*.8, z0+i*.8+.72, "#b08a62" if i % 2 else "#a68059") for i in range(int((z1-z0)/.8))]
        deck += [bx("string", x+s*1.5-.2, x+s*1.5+.2, 2.15, 2.55, z0, z1-.2, "#7b5a40") for s in (-1, 1)]
        piles += [cyl("pile", [x+s*1.85, 1.9, z], .38, 3.6, "#6f533b", round=.1) for s in (-1, 1) for z in (z0+3, z0+7.5, z1-.5)]
    deck += [bx("plank", -14.1+i*.8, -14.1+i*.8+.72, 2.5, 2.85, 11, 15, "#b08a62" if i % 2 else "#a68059") for i in range(12)]
    deck += [bx("string", -14.2, -4.8, 2.15, 2.55, z-.2, z+.2, "#7b5a40") for z in (11.5, 14.5)]
    piles += [cyl("pile", [x, 1.9, z], .38, 3.6, "#6f533b", round=.1) for x in (-9.5, -5) for z in (11.2, 14.8)]
    # sheds
    for x0, x1, z0, z1, top, col, roof in ((-7, 4, -18, -12, 8.6, "#d9d2c0", ("#6f7880", "#7b848c")), (18.0, 24.6, -5, 4, 7.6, "#a9634c", ("#8a5446", "#96604f"))):
        W = walls(h, "Wood_shed", "lumber", x0, x1, z0, z1, 3.6, top, col, t=.4)
        side_ = "f" if x1-x0 > z1-z0 else "l"
        mid = (x0+x1)/2 if side_ == "f" else (z0+z1)/2
        window(h, W, side_, mid-3.0, 4.9, 1.6, 1.7, bars=(2, 1), t=.22, r=.2, deep=.5)
        window(h, W, side_, mid+3.0, 4.9, 1.6, 1.7, bars=(2, 1), t=.22, r=.2, deep=.5)
        door(h, W, side_, mid, 3.7, 2.2, 3.0, "#5f4a38", name=f"door{'a' if side_ == 'f' else 'b'}")
        for f, u in (("b", (x0+x1)/2), ("r", (z0+z1)/2)): window(h, W, f, u, 4.9, 1.6, 1.7, bars=(2, 1), t=.22, r=.2, deep=.5)
        along = "x" if x1-x0 > z1-z0 else "z"
        L, D = (x1-x0, (z1-z0)/2) if along == "x" else (z1-z0, (x1-x0)/2)
        gable(h, (x0+x1)/2, (z0+z1)/2, L, D, top, D*.75, along, roof, wall=("Wood_shed", "lumber", col), ov=.6, vo=.6, tv=.3, n=4, mat="lumber", rl="Wood_roof", barge="#e8e2d2")
    for x, z in ((-15.2, -5), (-15.2, 1), (-15.2, 7), (-15.2, 18.5), (-10, -8.2), (1, -8.2), (12, -8.2), (18.2, -1), (18.2, 4.8)):
        iron += [cyl("bollard", [x, 4.2, z], .36, 1.1, "#44474c", round=.3), cyl("head", [x, 4.8, z], .55, .4, "#44474c", round=.5)]
    for x, z in ((-23, -17), (-23, 2), (-23, 16), (13, -17), (23.5, -12)):
        iron += [cyl("lpost", [x, 6.7, z], .3, 6.2, "#55585e"), rr("arm", (x, 9.7, z), (x+1.4, 9.7, z), .28, "#55585e"), cyl("hood", [x+1.4, 9.6, z], .55, .4, "#55585e", round=.4)]
    # jib crane on the left quay
    iron += [cyl("cbase", [-18, 4.1, 9], 1.4, .9, "#c9902a"), cyl("cpost", [-18, 7.0, 9], .55, 5.2, "#c9902a"), rr("jib", (-18, 9.3, 9), (-10.5, 11.0, 9), .42, "#c9902a"),
             rr("brace", (-18, 6.2, 9), (-13.6, 10.3, 9), .3, "#c9902a"), rr("fall", (-10.6, 11, 9), (-10.6, 7.2, 9), .26, "#44474c"), ball("hook", [-10.6, 7.0, 9], .8, "#44474c")]
    for x, y, z, a in ((-21, 4.4, -4, 10), (-19.6, 4.4, -3.2, -15), (-20.4, 5.6, -3.7, 30), (9, 4.4, -12, 0), (10.6, 4.4, -12.4, 20), (-22, 4.4, 14, 5)):
        wood.append(box("crate", [x, y, z], [1.35, 1.35, 1.35], "#a57c50", rotate=[0, a, 0], round=.08))
    wood += [cyl("barrel", [x, 4.45, z], .62, 1.5, "#8a5f3d", round=.35) for x, z in ((14.5, -11), (15.6, -10.2), (-17.5, -14), (-16.2, -14.3))]
    h.put("Wood_deck", "oak", *deck); h.put("Log", "log", *piles); h.put("Iron", "iron", *iron, finish="painted"); h.put("Wood_cargo", "pine", *wood)
    about, layers, tags = h.done("Harbour: stone quays round a dry basin, three jetties on piles, two gabled sheds, bollards, lamp posts, jib crane, crates and barrels",
                                 sockets={"water": {"for": "water", "at": [0, 1.6, 4], "size": 24}})
    for l in layers:
        if l["name"] not in ("Wood_shed", "Wood_roof"): l["_tag"].pop("hollow", None)
    return about, layers, tags


@piece("bomb_shelter")
def bomb_shelter():
    # concrete shelter 10 x 8 x 3.4 m: walled stair down to a steel blast door, vent pipes on the slab
    C, C2, C3, IN, ST = "#bfbcb3", "#a9a69d", "#d0cdc4", "#75726b", "#80868d"
    cut_ = [bx("well", -1.8, 3.6, .35, 9, -.4, 9, IN, mode="sub"),
            bx("doorway", -.35, 1.55, .95, 3.0, -.85, .2, "#3a3936", mode="sub"),
            prism_zy("slope", [(.9, 3.45), (4.3, 1.0), (4.3, 4.2), (.9, 4.2)], -3.0, 4.8, C3, mode="sub")]
    block = [grp("block", [bx("b", -5, 5, 0, 3.4, -4, 4, C, round=.01), *cut_,
                           *[bx("tie", x-.07, x+.07, y-.07, y+.07, 3.9, 4.2, C2, mode="sub") for x in (-4.4, -3.2) for y in (.8, 1.8, 2.8)],
                           bx("form", -6, 6, 1.68, 1.72, 3.96, 4.2, C2, mode="sub"), bx("form2", 4.96, 5.2, 1.68, 1.72, -5, 5, C2, mode="sub"), bx("form3", -5.2, -4.96, 1.68, 1.72, -5, 5, C2, mode="sub")])]
    block += [bx("plinth", -5.2, -1.9, 0, .3, -4.2, 4.2, C2), bx("plinth2", 3.7, 5.2, 0, .3, -4.2, 4.2, C2), bx("plinth3", -2.0, 3.8, 0, .3, -4.2, -.5, C2)]
    block += [bx("step", -1.85, 3.65, .2, .95-.2*k, -.4+.0, .75+.45*k, C3, round=.01) if False else bx("step", -1.85, 3.65, .2, .95-.2*k, .6+.45*(k-1) if k else -.4, .6+.45*k, C3, round=.01) for k in range(3)]
    block += [bx("lintel", -.8, 2.0, 3.0, 3.25, -.55, .1, C2, round=.05)]
    frame = [grp("dframe", [bx("o", -.45, 1.65, .93, 3.08, -.55, -.28, ST), bx("i", -.22, 1.42, 1.0, 2.85, -1, 0, ST, mode="sub")])]
    door_ = [bx("leaf", -.24, 1.44, .96, 2.87, -.62, -.44, "#6a7078", round=.1), bx("rib", -.14, 1.34, 1.35, 1.5, -.46, -.39, "#5a6068"), bx("rib2", -.14, 1.34, 2.35, 2.5, -.46, -.39, "#5a6068")]
    wheel = [torus("wheel", [.6, 1.93, -.33], .24, .045, "#b0392c", axis="z"), rr("s1", (.36, 1.93, -.33), (.84, 1.93, -.33), .05, "#b0392c"), rr("s2", (.6, 1.69, -.33), (.6, 2.17, -.33), .05, "#b0392c"), rr("stem", (.6, 1.93, -.46), (.6, 1.93, -.32), .09, ST)]
    hinge = [cyl("hinge", [-.2, y, -.42], .09, .35, "#4a4f55") for y in (1.3, 2.5)]
    pipes = []
    for x, z, hh, r in ((-3.3, 1.6, 1.7, .32), (-.4, -2.7, 1.9, .27), (3.9, -2.2, 1.6, .27)):
        pipes += [cyl("flange", [x, 3.5, z], r*1.6, .2, ST), cyl("pipe", [x, 3.4+hh/2, z], r, hh, ST), cyl("cap", [x, 3.4+hh+.2, z], r*1.75, .3, ST, round=.3), cyl("throat", [x, 3.4+hh, z], r*1.3, .12, "#4a4f55")]
    pipes += [bent("duct", [(3.55, 1.7, .5), (3.2, 1.7, .5), (3.2, 2.2, .5), (3.2, 2.9, -.6), (3.2, 4.0, -.8), (3.2, 4.0, -1.2), (3.2, 3.35, -1.2)], .14, ST, f=.3)]
    rails = [rr("hand", (-1.68, 1.9, .2), (-1.68, 1.25, 2.9), .06, "#55585e")] + [rr("post", (-1.68, y-.95, z), (-1.68, y, z), .055, "#55585e") for y, z in ((1.9, .2), (1.55, 1.6), (1.25, 2.9))]
    return "Bomb shelter: thick concrete block, walled entrance with steps down to a steel blast door with a hand wheel, capped vent pipes on the slab", [
        layer("Concrete", "concrete", block), layer("Steel", "steel", frame+pipes+rails), layer("Steel_door", "steel", door_+wheel+hinge, finish="painted")], {
        "parts": {"door": part(["Steel_door"], "hinge", [-.22, 1.9, -.45], [0, 1, 0])}}


# ------------------------------------------------------------ landmarks
def table(rows, h):
    """Straight line between the rows (h, v1, v2, ...)."""
    if h <= rows[0][0]: return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if h <= b[0]:
            t = (h-a[0])/(b[0]-a[0]); return [p+(q-p)*t for p, q in zip(a[1:], b[1:])]
    return rows[-1][1:]


@piece("eiffel_tower")
def eiffel_tower():
    # 330 m: base 125 m square, floors at 57, 116 and 276 m. Outline (height, outer half width), leg width below floor two
    OUT_ = [(0, 62.5), (14, 52.0), (28, 44.0), (43, 38.0), (57, 33.0), (72, 27.5), (86, 24.0), (101, 21.0), (115, 18.5), (135, 15.0), (160, 12.2), (190, 9.8), (230, 7.6), (276, 5.6)]
    LEG = [(0, 25.0), (28, 19.0), (57, 14.5), (86, 11.0), (115, 9.0)]
    C, C2 = "#9a7a58", "#866848"
    hw = lambda y: table(OUT_, y)[0]; lw = lambda y: table(LEG, y)[0]
    iron, decks, base = [], [], []
    # one quarter is built and mirrored: far fewer shapes to walk through
    ys = [1.5, 15, 29, 43, 57, 72, 86, 101, 115]
    def cor(y, i, j): return (hw(y)-lw(y)*i, y, hw(y)-lw(y)*j)
    Q = ((0, 0), (1, 0), (1, 1), (0, 1))
    for a, b in zip(ys, ys[1:]):
        for q, r in zip(Q, Q[1:]+Q[:1]):
            iron += [rr("chord", cor(a, *q), cor(b, *q), 1.45, C), rr("x", cor(a, *q), cor(b, *r), .8, C), rr("y", cor(a, *r), cor(b, *q), .8, C), rr("h", cor(b, *q), cor(b, *r), .85, C)]
    base.append(bx("pier", 62.5-27, 64, 0, 2.6, 62.5-27, 64, STONE, round=.04))
    # one shaft above floor two
    ys2 = [115, 131, 147, 163, 179, 196, 213, 230, 246, 261, 276]
    for a, b in zip(ys2, ys2[1:]):
        A, B = hw(a), hw(b)
        iron += [rr("chord", (A, a, A), (B, b, B), 1.3, C), rr("x", (A, a, A), (-B, b, B), .72, C), rr("y", (-A, a, A), (B, b, B), .72, C), rr("h", (0, b, B), (B, b, B), .75, C),
                 rr("x2", (A, a, A), (B, b, -B), .72, C), rr("y2", (A, a, -A), (B, b, B), .72, C), rr("h2", (B, b, 0), (B, b, B), .75, C)]
    iron.append(rr("core", (0, 115, 0), (0, 276, 0), 1.1, C2))
    # the arches under floor one, one per face, hung between the legs
    for k in (0, 1):
        def at(u, y):
            d = hw(y)-1.0
            return (u, y, d) if k == 0 else (d, y, u)
        span = 62.5-25+1.5
        pts = [(span*cs(t), 3+37*sn(t)) for t in range(0, 91, 10)]
        iron += [rr("arch", at(*p), at(*q), 1.25, C) for p, q in zip(pts, pts[1:])]
        top = [(span*.86*cs(t), 3+43*sn(t)) for t in range(36, 91, 9)]
        iron += [rr("arch2", at(*p), at(*q), .8, C) for p, q in zip(top, top[1:])]
        iron += [rr("spandrel", at(u, 3+37*math.sqrt(max(0, 1-(u/span)**2))), at(u, 52), .7, C) for u in (0, 6.5, 13, 19.5, 26)]
    def rails(y, half, hh, r, every):
        n = round(half/every)
        for k in (0, 1):
            f = (lambda u, v: (u, v, half)) if k == 0 else (lambda u, v: (half, v, u))
            iron.append(rr("rail", f(0, y+hh), f(half, y+hh), r, C))
            iron.extend(rr("post", f(half*i/n, y-.1), f(half*i/n, y+hh), r, C) for i in range(n+1))
    def floor_(y, half, inner, t, rail=True):
        # one quarter, mirrored with the lattice
        iron.append(bx("floor", 0, half, y, y+t, inner, half, C)); iron.append(bx("floor2", inner, half, y, y+t, 0, inner+.5, C))
        e = half-1.2; n = round(e/5.5)
        for k in (0, 1):
            f = (lambda u, v: (u, v, e)) if k == 0 else (lambda u, v: (e, v, u))
            iron.append(rr("lower", f(0, y-4), f(e, y-4), .8, C2))
            iron.extend(rr("stud", f(e*i/n, y-4), f(e*i/n, y+.3), .7, C2) for i in range(n+1))
        if rail: rails(y+t, half-.8, 2.6, .75, half/4)
    floor_(56, 37.5, 20, 3.2)
    floor_(114, 22, 7, 3.0)
    # top: cabin, gallery, cupola and antenna
    decks += [bx("t1", -8.5, 8.5, 275, 278, -8.5, 8.5, C2), bx("cabin", -6.0, 6.0, 277.8, 285, -6.0, 6.0, C, round=.05), bx("t2", -7.6, 7.6, 284.8, 286.4, -7.6, 7.6, C2),
              cyl("lantern", [0, 290.5, 0], 3.6, 9, C), cyl("t3", [0, 295, 0], 4.8, 1.3, C2), ball("cupola", [0, 297, 0], [7.4, 7.4, 7.4], C), cyl("mast0", [0, 305, 0], 2.0, 10, C2),
              cyl("mast1", [0, 315, 0], 1.55, 12, C2), cyl("mast2", [0, 325, 0], 1.1, 10, C2), cyl("disc", [0, 309, 0], 3.2, 1.0, C), cyl("disc2", [0, 319, 0], 2.4, .9, C)]
    rails(278, 8, 2.4, .7, 4)
    return "Eiffel Tower 330 m: four lattice legs curving in, great arches, two wide floors, lattice shaft, top cabin and antenna", [
        layer("Iron", "iron", [grp("quarter", near(iron, 45), mirror="xz")], finish="painted"), layer("Iron_floors", "iron", decks, finish="painted"), layer("Stone", "stone", [grp("piers", base, mirror="xz")])]


@piece("leaning_tower_of_pisa")
def leaning_tower_of_pisa():
    # 56 m, 15.5 m across, leans 4 degrees: blind arcade 11 m, six open galleries of 5.9 m, narrower belfry
    M, M2, M3, IN = "#e8e2d3", "#d9d2c1", "#f0ebdf", "#8d877a"
    t, caps = [], []
    R = 7.75
    def around(n, r, y, i, off=0.0):
        a = math.radians(i*360/n+off); return (r*math.sin(a), y, r*math.cos(a))
    def arches(n, w, sill, spring, r, off, depth=None, inner=IN):
        """Arched cuts round a drum: through both sides at once, or blind niches."""
        out = []
        for i in range(n if depth else n//2):
            a = i*360/n+off
            z0, z1 = (r-depth, r+2) if depth else (-r-2, r+2)
            out.append(grp("arch", [bx("low", -w/2, w/2, sill, spring, z0, z1, inner), cyl("round", [0, spring, (z0+z1)/2], w/2, z1-z0, inner, axis="z")], rotate=[0, a, 0], mode="sub"))
        return out
    # ground storey: 15 blind arches on engaged columns, door in front
    t.append(grp("base", [cyl("drum", [0, 5.4, 0], R, 10.8, M), *arches(15, 2.5, .9, 7.6, R, 0, depth=.35, inner=M2), bx("door", -.95, .95, -1, 4.0, R-1.0, R+2, "#6d665a", mode="sub")]))
    t += [rr("col", around(15, R-.02, .2, i, 12), around(15, R-.02, 8.0, i, 12), .32, M3) for i in range(15)]
    t += [cyl("capital", list(around(15, R, 8.0, i, 12)), .5, .45, M3) for i in range(15)]
    t += [cyl("string", [0, 10.8, 0], R+.45, .7, M3, round=.2), cyl("foot", [0, .35, 0], R+.5, .7, M2)]
    y = 11.1
    for k in range(6):
        h = 5.9
        t.append(cyl("core", [0, y+h/2, 0], 5.7, h, M2))
        # arcade band on top, pierced, standing clear of the core
        t.append(grp("arcade", [cyl("o", [0, y+4.55, 0], R-.1, 2.3, M), cyl("i", [0, y+4.55, 0], R-.95, 4, M, mode="sub"), *arches(30, 1.22, y+2.6, y+4.05, R, 6, inner=M2)]))
        t += [rr("col", around(30, R-.5, y, i), around(30, R-.5, y+3.75, i), .21, M3) for i in range(30)]
        t += [box("cap", list(around(30, R-.5, y+3.82, i)), [.62, .3, .72], M3, rotate=[0, i*12, 0]) for i in range(30)]
        t.append(cyl("cornice", [0, y+h-.1, 0], R+.3, .55, M3, round=.2))
        # windows and doors in the core behind the gallery
        t += [box("slit", list(around(8, 5.68, y+2.0, i, k*17)), [1.0, 2.2, .3], "#6d665a", rotate=[0, i*45+k*17, 0]) for i in range(8) if k < 6]
        y += h
    # y = 46.5: gallery rail, belfry
    top = y
    t += [torus("rail", [0, top+1.55, 0], R-.25, .14, M3)] + [rr("bal", around(30, R-.25, top, i), around(30, R-.25, top+1.55, i), .14, M3) for i in range(30)]
    t.append(grp("belfry", [cyl("drum", [0, top+3.9, 0], 6.0, 7.8, M), cyl("hollow", [0, top+3.9, 0], 4.9, 6.6, IN, mode="sub"),
                            *arches(6, 2.1, top+1.3, top+4.9, 6.0, 0, inner=M2), *arches(12, .75, top+1.3, top+2.9, 6.0, 15, inner=M2)]))
    t += [rr("bcol", around(12, 6.05, top+.1, i, 15+7), around(12, 6.05, top+6.2, i, 15+7), .2, M3) for i in range(12)]
    t += [cyl("bcornice", [0, top+7.8, 0], 6.45, .7, M3, round=.2), torus("toprail", [0, top+9.2, 0], 5.9, .12, M3)]
    t += [rr("tb", around(18, 5.9, top+8.0, i), around(18, 5.9, top+9.2, i), .12, M3) for i in range(18)]
    t += [ball("bell", list(around(6, 4.6, top+4.3, i)), [1.3, 1.6, 1.3], "#6f5a35") for i in (0, 2, 4)]
    tower = grp("tower", t, at=[-1.9, .75, 0], rotate=[0, 0, -3.97])
    pole = grp("flag", [rr("pole", (0, top+7.9, 0), (0, top+11.8, 0), .16, "#6b6b6b"), bx("flag", 0, 2.0, top+10.3, top+11.6, -.08, .08, "#a8362f")], at=[-1.9, .75, 0], rotate=[0, 0, -3.97])
    plinth_ = lathe("ground", [-1.9, 0, 0], [[10.4, 0], [10.4, .6], [9.3, .7], [9.2, 1.3]], M2)
    return "Leaning Tower of Pisa 56 m: blind arcaded ground storey, six open galleries of columns and arches round a marble core, belfry, leaning 4 degrees", [
        layer("Marble", "marble", [tower]), layer("Marble_step", "marble", [plinth_]), layer("Steel", "steel", [pole])]


@piece("statue_of_liberty")
def statue_of_liberty():
    # 93 m: pedestal 47 m, figure heel to head top 34 m, torch tip 93 m. Her right hand (-x) holds the torch
    G, G2, G3 = "#79b5a4", "#69a595", "#8cc4b4"
    S1, S2, S3 = "#b9a894", "#a89783", "#c8bba8"
    gold = "#e0b04a"
    H0 = 47.0
    ped, ped2 = [], []
    def sq(y0, y1, a, c=S1, n="tier", r=.01): return bx(n, -a, a, y0, y1, -a, a, c, round=r)
    ped += [sq(0, 3.0, 16.0, S2), sq(2.9, 6.0, 14.0, S1)]
    ped.append(grp("lower", [sq(5.9, 16.0, 11.4, S2),
                             *[bx("joint", -13, 13, y-.11, y+.11, s*11.4-.3, s*11.4+.3, S1, mode="sub") for y in (8, 10, 12, 14) for s in (-1, 1)],
                             *[bx("joint", s*11.4-.3, s*11.4+.3, y-.11, y+.11, -13, 13, S1, mode="sub") for y in (8, 10, 12, 14) for s in (-1, 1)],
                             bx("door", -1.8, 1.8, 5, 11.5, 10.6, 13, "#5e5348", mode="sub")]))
    ped += [sq(15.8, 17.4, 12.2, S3), sq(17.3, 19.0, 10.0, S1)]
    shaft = [bx("s", -8.6, 8.6, 18.9, 39.0, -8.6, 8.6, S1)]
    for s in (-1, 1):
        shaft += [bx("loggia", -5.0, 5.0, 28.5, 35.5, s*8.6-1.4, s*8.6+1.4, S2, mode="sub"), bx("loggia", s*8.6-1.4, s*8.6+1.4, 28.5, 35.5, -5.0, 5.0, S2, mode="sub")]
        shaft += [bx("win", x-.8, x+.8, 36.4, 38.0, s*8.6-.5, s*8.6+.5, S2, mode="sub") for x in (-4, 0, 4)] + [bx("win", s*8.6-.5, s*8.6+.5, 36.4, 38.0, x-.8, x+.8, S2, mode="sub") for x in (-4, 0, 4)]
    ped.append(grp("shaft", shaft))
    for s in (-1, 1):
        for u in (-3.0, 0, 3.0):
            ped += [rr("col", (u, 28.4, s*8.1), (u, 35.6, s*8.1), .6, S3), rr("col", (s*8.1, 28.4, u), (s*8.1, 35.6, u), .6, S3)]
        ped += [bx("balc", -5.6, 5.6, 27.6, 28.6, s*8.6-.6, s*8.6+.9, S3), bx("balc", s*8.6-.6, s*8.6+.9, 27.6, 28.6, -5.6, 5.6, S3)]
        ped += [ball("shield", [u, 25.0, s*8.6], [1.9, 1.9, .9], S3) for u in (-5.4, -1.8, 1.8, 5.4)] + [ball("shield", [s*8.6, 25.0, u], [.9, 1.9, 1.9], S3) for u in (-5.4, -1.8, 1.8, 5.4)]
    ped += [bx("corner", sx*7.9-1.3, sx*7.9+1.3, 19.0, 39.0, sz*7.9-1.3, sz*7.9+1.3, S2, round=.02) for sx in (-1, 1) for sz in (-1, 1)]
    ped += [sq(38.8, 40.2, 10.0, S3), sq(40.1, 43.2, 8.4, S1), sq(43.1, 44.0, 9.0, S3), sq(43.9, 46.0, 7.2, S2)]
    ped2.append(sq(45.9, H0, 7.0, G2, "statue_base"))
    # the robe: (height over the heel, left edge, right edge, back, front) seen from the front, cross sections elliptic
    T = [(0, -6.0, 6.0, -5.8, 4.4), (3, -5.2, 5.4, -5.0, 3.9), (8, -4.7, 5.0, -4.3, 3.6), (13, -4.6, 5.1, -3.9, 3.8), (17, -4.9, 5.0, -3.6, 3.5), (20, -4.6, 4.5, -3.4, 3.0),
         (23, -4.5, 4.2, -3.5, 2.9), (26, -4.7, 4.1, -3.5, 3.0), (27.6, -4.3, 3.8, -3.1, 2.6), (28.4, -3.5, 3.1, -2.8, 2.1), (29.0, -2.4, 2.2, -2.3, 1.7), (29.6, -1.2, 1.1, -1.6, 1.0)]
    def surf(h, th, out=0.0):
        xl, xr, zb, zf = table(T, h); d = (zf-zb)/2; off = max(0, (xr-xl)/2-d)
        return ((xl+xr)/2+off*max(-1, min(1, 1.8*sn(th)))+(d+out)*sn(th), H0+h, (zf+zb)/2+(d+out)*cs(th))
    # the body is one smooth mass: two swelling columns side by side, each following the front and side outline
    robe = []
    for s_ in (-1, 1):
        pts = []
        for h in (0, 3.5, 8, 13, 17, 21, 25, 27, 28.2):
            xl, xr, zb, zf = table(T, h); d = (zf-zb)/2
            if h > 26: d = min(d, {27: 2.0, 28.2: .9}[h])
            off = max(0, (xr-xl)/2-d)
            if h > 26: off = min(off, {27: 2.1, 28.2: 1.9}[h])
            pts.append([*P((xl+xr)/2+s_*off, H0+h, (zf+zb)/2), round(d, 3)])
        robe.append(spl("body", pts, G, blend=1.1))
    def line(n, path, r, c, out, mode=None, blend=.3, seg=4):
        """A fold following the cloth: path of (height, angle) knots."""
        def at(t):
            k = min(int(t*(len(path)-1)), len(path)-2); u = t*(len(path)-1)-k
            return path[k][0]+(path[k+1][0]-path[k][0])*u, path[k][1]+(path[k+1][1]-path[k][1])*u
        kw = dict(mode=mode) if mode else {}
        m = max(len(path), seg+1)
        return [spl(n, [[*P(*surf(*at(i/(m-1)), out)), r] for i in range(m)], c, blend=blend, **kw)]
    # long ridges stand on the skirt, long grooves are cut between them
    for th, hi in ((-62, 15), (-36, 13), (-10, 16), (16, 12), (44, 11), (72, 14), (108, 17), (150, 21), (-110, 18), (-148, 22), (182, 14)):
        robe += line("ridge", [(1.0, th), (hi*.5, th+3), (hi, th+8)], .42, G, -.05, blend=.45, seg=3)
    for th, hi in ((-50, 17), (-23, 14), (3, 12), (30, 15), (58, 12), (90, 19), (130, 20), (166, 18), (-130, 20), (-88, 22)):
        robe += line("groove", [(.3, th), (hi*.5, th+3), (hi, th+9)], .42, G2, .12, mode="sub", blend=.35, seg=3)
    # the mantle: from the left shoulder across the front to the right hip, and over the back
    for k, (dh, r) in enumerate(((0, .62), (-1.9, .5), (-3.6, .46))):
        robe += line("swag", [(27.6+dh*.5, 52), (24.0+dh, 12), (20.5+dh, -32), (18.5+dh, -75), (19.5+dh, -115)], r, G3, .06, blend=.3)
        robe += line("back", [(27.4+dh*.5, 122), (23.0+dh, 160), (19.0+dh, 205), (17.5+dh, 245)], r, G3, .06, blend=.3)
    robe += line("edge", [(27.4, 55), (21, 62), (14, 52), (10, 60)], .55, G3, .1)
    for dh in (1.0, 2.6):
        robe += line("under", [(25.5+dh*.4, 50), (21.5+dh, 5), (20.0+dh, -40)], .34, G2, .1, mode="sub", blend=.25)
    for th in (-42, -18, 12):
        robe += line("neckfold", [(28.6, th*2), (26.0, th), (23.5, th-12)], .3, G2, .12, mode="sub", blend=.3, seg=3)
    robe.append(box("knee", [1.6, H0+11.5, 2.4], [2.6, 8.0, 2.4], G, rotate=[-5, 0, 2], round=.9, blend=1.6))
    # right foot trailing behind, left toe in front
    feet = [box("heel", [-1.9, H0+.9, -5.8], [2.2, 1.1, 3.0], G, rotate=[38, -8, 0], round=.7, blend=.5), box("toe", [1.8, H0+.45, 4.3], [2.0, .9, 2.2], G, round=.8, blend=.4)]
    # arms
    def limb(n, pts, c=G, blend=.6):
        return spl(n, [P(*p[:3], p[3]) for p in pts], c, blend=blend)
    arms = [limb("torch_arm", [(-2.9, H0+27.2, -.3, 1.55), (-4.5, H0+30.6, -.2, 1.45), (-4.9, H0+35.0, 0, 1.08), (-5.0, H0+39.2, .2, .76)]),
            limb("sleeve", [(-3.0, H0+27.0, -.4, 1.9), (-4.2, H0+29.6, -.3, 1.75), (-4.55, H0+31.4, -.2, 1.45)]),
            limb("sleeve_fall", [(-4.4, H0+30.6, -.6, 1.0), (-4.5, H0+27.0, -.8, 1.15), (-4.2, H0+23.5, -.7, .5)], G2),
            limb("tablet_arm", [(3.0, H0+27.0, -.5, 1.45), (4.8, H0+23.5, -.4, 1.2), (5.0, H0+20.8, .2, 1.05)]),
            limb("forearm", [(5.0, H0+20.8, .2, 1.05), (5.9, H0+20.2, 2.0, .85), (7.3, H0+19.5, 2.7, .55)]),
            limb("cloak_fall", [(4.2, H0+23.0, -1.0, 1.1), (4.9, H0+18.0, -1.0, 1.25), (4.6, H0+13.0, -.9, .5)], G2),
            ball("hand", [-5.0, H0+39.6, .25], [1.6, 1.9, 1.7], G, blend=.3)]
    arms += [rr("finger", (-5.6, H0+y, .7), (-4.3, H0+y-.1, .9), .28, G, blend=.15) for y in (39.0, 39.6, 40.2)]
    arms += [rr("finger", (7.9, H0+19.4+.7*i, 2.4), (8.0, H0+19.2+.7*i, 3.2), .3, G, blend=.15) for i in range(3)]
    tablet = [grp("tablet", [bx("plate", -2.0, 2.0, -3.6, 3.6, -.38, .38, G3, round=.06), bx("sunk", -1.55, 1.55, -3.15, 3.15, .2, .8, G2, mode="sub")], at=[6.3, H0+22.6, 2.55], rotate=[0, 16, -13])]
    # head, hair and crown
    hs = 21.0; hy = H0+29.7
    face_ = [grp("head", up(head(G, neck=False, dark=G2), hs), at=[0, hy, .15])]
    face_ += [rr("neck", (0, H0+28.2, -.45), (0, H0+31.0, -.1), .98, G, blend=.5)]
    face_ += [ball("hair", [s*1.38, hy+1.9, -.5], [1.25, 3.0, 2.3], G2, blend=.35) for s in (-1, 1)] + [ball("bun", [0, hy+1.3, -1.9], [2.4, 2.0, 1.7], G2, blend=.35), ball("curls", [s*1.2, hy+.2, -1.2], [1.0, 2.2, 1.2], G2, blend=.3) if False else
              ball("locks", [0, hy+.1, -1.4], [2.2, 2.0, 1.1], G2, blend=.4)]
    crown = [grp("band", [cyl("o", [0, 0, 0], 1.0, 1.0, G3), cyl("i", [0, 0, 0], .88, 3, G2, mode="sub")], at=[0, 0, 0])]
    cy_ = hy+3.95
    crown = [grp("band", [S("cylinder", "o", [0, 0, 0], [3.35, .95, 4.0], G3), S("cylinder", "i", [0, 0, 0], [2.75, 3, 3.4], G2, mode="sub")], at=[0, cy_, -.2], rotate=[-14, 0, 0])]
    crown += [ball("pane", [1.66*sn(a), cy_+.02+.45*cs(a)*.5, -.2+1.98*cs(a)], [.34, .42, .34], "#cfe3da") for a in range(-70, 71, 20)]
    for a in (-78, -52, -26, 0, 26, 52, 78):
        d = (sn(a), cs(a)); o = (d[0]*1.55, cy_+d[1]*1.2+.1, .7-abs(a)*.008)
        crown.append(box("ray", P(o[0]+d[0]*1.45, o[1]+d[1]*1.45, o[2]+.25), [.62, 3.2, .42], G3, cone=.92, rotate=[10, 0, -a]))
    # torch: handle, gallery, gilded flame
    tx, tz = -5.0, .3
    torch = [lathe("handle", [tx, 0, tz], [[.35, H0+37.6], [.55, H0+39.0], [.62, H0+41.2], [.95, H0+42.0]], G2), lathe("cup", [tx, 0, tz], [[.9, H0+41.8], [1.75, H0+42.6], [1.75, H0+43.0]], G3),
             torus("rail", [tx, H0+43.7, tz], 1.65, .17, G3)] + [rr("bal", (tx+1.65*sn(a), H0+42.9, tz+1.65*cs(a)), (tx+1.65*sn(a), H0+43.7, tz+1.65*cs(a)), .16, G3) for a in range(0, 360, 45)]
    flame = [lathe("flame", [tx, 0, tz], [[.75, H0+42.9], [1.1, H0+43.7], [.95, H0+44.4], [.55, H0+45.0], [.12, H0+46.0]], gold, blend=.2) if False else
             spl("flame", [[tx, H0+43.2, tz, .95], [tx-.1, H0+44.3, tz, .95], [tx+.35, H0+45.2, tz, .5], [tx+.1, H0+46.0, tz, .15]], gold),
             spl("lick", [[tx, H0+43.6, tz, .5], [tx-.9, H0+44.3, tz+.2, .35], [tx-.8, H0+45.1, tz+.2, .12]], gold, blend=.15)]
    figure = robe+arms+feet+tablet+face_+[bx("floor", -12, 12, H0-9, H0-.05, -12, 12, G2, mode="sub")]
    return "Statue of Liberty 93 m: copper figure in folded robe and mantle, raised torch with gilded flame, tablet, seven-ray crown, on the stepped granite pedestal with its loggias", [
        layer("Copper", "copper", [grp("figure", figure), *crown, *torch], rough=.75, metal=.1, hollow=True), layer("Gold", "gold", flame), layer("Granite", "granite", ped), layer("Copper_base", "copper", ped2, rough=.75, metal=.1, hollow=True)], {"depicts": "woman"}


run(__file__)
