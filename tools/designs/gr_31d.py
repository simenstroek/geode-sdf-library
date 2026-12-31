"""Grow sheet 31, rows 7-8: gazebo to flowerpot."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

W, WD, WL = "#b58455", "#946a42", "#c99a68"
ST = ["#aca79b", "#b9b4a6", "#9e9a90", "#c3bcab", "#a8a193"]
LF = ["#5f8a3c", "#76a046", "#4c7534"]


def sbox(n, th, dist, y, w, h, d, c, **k):
    """Box on a side of a polygon: its long x side turned to face th degrees from +z, dist out from the middle."""
    return box(n, P(dist*sn(th), y, dist*cs(th)), P(w, h, d), c, rotate=[0, th, 0], **k)
def octa(n, y0, y1, a0, a1, c, **k):
    """Eight-sided slab or frustum: apothem a0 at the foot, a1 at the top; flat faces front, back and sides."""
    q = {} if abs(a0-a1) < 1e-4 else {"cone": round(1-a1/a0, 4)}
    mid = P(0, (y0+y1)/2, 0); size = P(2*a0, y1-y0, 2*a0)
    return grp(n, [box("a", mid, size, c, **q), box("b", mid, size, c, rotate=[0, 45, 0], mode="intersect", **q)], **k)


@piece("gazebo")
def gazebo():
    # 3.5 m across, eight-sided, 4 m to the finial
    R = 1.62; C = R*cs(22.5); side = 2*R*sn(22.5)
    V = [(R*sn(22.5+45*k), R*cs(22.5+45*k)) for k in range(8)]
    floor = [octa("plinth", 0, .13, 1.58, 1.58, WD), octa("deck", .12, .2, 1.68, 1.68, WL)]
    floor += [bx("gap", x-.006, x+.006, .188, .25, -1.8, 1.8, WD, mode="sub") for x in (-1.2, -.8, -.4, 0, .4, .8, 1.2)]
    frame = []
    for k, (x, z) in enumerate(V):
        th = 22.5+45*k
        frame += [box(f"post{k}", P(x, 1.3, z), [.13, 2.24, .13], W, rotate=[0, th, 0], round=.012), box(f"foot{k}", P(x, .28, z), [.17, .17, .17], WD, rotate=[0, th, 0], round=.015),
                  box(f"cap{k}", P(x, 2.2, z), [.17, .07, .17], WD, rotate=[0, th, 0], round=.01)]
    for k in range(8):
        th = 45*k; a, b = V[(k-1) % 8], V[k]
        frame += [sbox(f"beam{k}", th, C, 2.4, side+.07, .17, .11, W, round=.012)]
        for j, (p, q) in enumerate(((a, b), (b, a))):
            d = (q[0]-p[0], q[1]-p[1]); l = math.hypot(*d); u = (d[0]/l, d[1]/l)
            frame.append(rod(f"brace{k}_{j}", [p[0], 1.92, p[1]], [p[0]+u[0]*.36, 2.34, p[1]+u[1]*.36], .042, WD))
        if k == 0: continue   # the front stands open
        frame += [sbox(f"handrail{k}", th, C, 1.02, side-.06, .08, .11, WL, round=.015), sbox(f"footrail{k}", th, C, .34, side-.06, .06, .07, WD, round=.008)]
        for i in range(5):
            t = (i+1)/6; x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            frame.append(box(f"baluster{k}_{i}", P(x, .67, z), [.05, .66, .05], W, rotate=[0, th, 0]))
    roof = [octa("eave", 2.47, 2.55, 1.9, 1.9, WD)]
    n = 5; y0, y1, a0, a1 = 2.54, 3.32, 1.92, .42
    for i in range(n):
        lo, hi = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        roof.append(octa(f"course{i}", y0+(y1-y0)*i/n-.004, y0+(y1-y0)*(i+1)/n, lo+.035, hi-.02, ["#a87a50", "#9a6e47"][i % 2]))
    for k in range(8):
        th = 22.5+45*k; r0, r1 = (a0+.03)/cs(22.5), a1/cs(22.5)
        roof.append(rod(f"hip{k}", [r0*sn(th), y0+.04, r0*cs(th)], [r1*sn(th), y1+.02, r1*cs(th)], .035, WL, round_=1))
    cup = [octa("drum_foot", 3.3, 3.37, .42, .42, WD), octa("drum_core", 3.36, 3.56, .2, .2, "#5e4630"), octa("drum_head", 3.55, 3.61, .4, .4, W)]
    cup += [box(f"stud{k}", P(.34*sn(22.5+45*k), 3.46, .34*cs(22.5+45*k)), [.055, .22, .055], W, rotate=[0, 22.5+45*k, 0]) for k in range(8)]
    cup += [octa("top1", 3.6, 3.73, .5, .28, "#a87a50"), octa("top2", 3.72, 3.86, .3, .05, "#9a6e47"),
            lathe("finial", [0, 3.83, 0], [[.04, 0], [.075, .06], [.03, .11], [.055, .15], [.012, .23]], WD)]
    return "Gazebo 3.5 m: eight posts with knee braces on a plank deck, rails and balusters, open front, shingle roof with hips and a lantern", [layer("Wood", "lumber", floor+frame+roof+cup)]


@piece("pergola")
def pergola():
    # 3.4 x 3.4 m, 2.55 high
    s = []
    for i, (x, z) in enumerate(((1.35, 1.3), (-1.35, 1.3), (1.35, -1.3), (-1.35, -1.3))):
        sx, sz = math.copysign(1, x), math.copysign(1, z)
        s += [box(f"post{i}", [x, 1.15, z], [.14, 2.3, .14], W, round=.012), box(f"shoe{i}", [x, .1, z], [.2, .2, .2], WD, round=.015),
              rod(f"bracex{i}", [x, 1.72, z], [x-sx*.48, 2.24, z], .05, WD), rod(f"bracez{i}", [x, 1.72, z], [x, 2.24, z-sz*.48], .05, WD)]
    for i, z in enumerate((1.3, -1.3)):
        s.append(grp(f"beam{i}", [bx("b", -1.68, 1.68, 2.2, 2.4, z-.055, z+.055, W, round=.01),
                                   box("cutl", [-1.68, 2.2, z], [.3, .14, .3], W, rotate=[0, 0, -32], mode="sub"), box("cutr", [1.68, 2.2, z], [.3, .14, .3], W, rotate=[0, 0, 32], mode="sub")]))
    for i in range(8):
        x = -1.43+i*(2.86/7)
        s.append(grp(f"rafter{i}", [bx("r", x-.042, x+.042, 2.37, 2.54, -1.7, 1.7, WL, round=.01),
                                     box("cutf", [x, 2.37, 1.7], [.3, .13, .3], WL, rotate=[32, 0, 0], mode="sub"), box("cutb", [x, 2.37, -1.7], [.3, .13, .3], WL, rotate=[-32, 0, 0], mode="sub")]))
    return "Pergola 3.4 m: four posts on shoes, knee braces both ways, two beams and eight rafters with cut ends", [layer("Wood", "lumber", s)]


def leaf(n, x, y, z, s, k, yaw=0):
    """One broad leaf, a flat oval tipped to its own side."""
    return ball(n, P(x, y, z), P(s, s*1.35, s*.34), LF[k % 3], rotate=[(k*37) % 40-20, yaw+(k*23) % 36-18, (k*71) % 140-70])


@piece("trellis")
def trellis():
    # 1.2 m wide, 1.85 high
    frame = [bx(f"post{i}", x-.045, x+.045, 0, 1.85, -.04, .04, W, round=.008) for i, x in enumerate((-.56, .56))]
    frame += [bx("cap0", -.62, -.50, 1.83, 1.87, -.055, .055, WD), bx("cap1", .50, .62, 1.83, 1.87, -.055, .055, WD),
              bx("top", -.56, .56, 1.68, 1.75, -.03, .03, W), bx("bottom", -.56, .56, .2, .27, -.03, .03, W)]
    for i, (turn, z) in enumerate(((45, .009), (-45, -.009))):
        frame.append(grp(f"laths{i}", [grp("set", [box("lath", [0, 0, 0], [.032, 2.4, .02], WL if i == 0 else W, repeat=lin(13, 1, 1, .165, 0, 0))], rotate=[0, 0, turn]),
                                        box("clip", [0, 0, 0], [1.06, 1.45, .1], W, mode="intersect")], at=[0, .975, z]))
    Z = .045
    stems = [[(-.5, .0, Z), (-.56, .55, Z+.02), (-.38, 1.0, Z), (-.5, 1.45, Z), (-.3, 1.74, Z)],
             [(-.47, .02, Z), (-.2, .35, Z), (.05, .62, Z), (.2, .95, Z), (.46, 1.18, Z), (.54, 1.55, Z)],
             [(-.38, 1.0, Z), (-.12, 1.22, Z), (.0, 1.45, Z)]]
    vine, leaves = [], []; k = 0
    for i, st in enumerate(stems):
        vine.append(spl(f"stem{i}", [[*p, .016-.006*j/len(st)] for j, p in enumerate(st)], "#6a5a32"))
        for a, b in zip(st, st[1:]):
            for t in (.15, .5, .82):
                x, y, z = (a[q]+(b[q]-a[q])*t for q in range(3))
                if y < .08: y = .1
                side = 1 if k % 2 else -1
                leaves.append(leaf(f"leaf{k}", x+side*.045, y+.01*((k % 3)-1), z+.008, .085+.012*(k % 3), k)); k += 1
                if k % 3 == 0: leaves.append(leaf(f"tip{k}", x-side*.04, y+.05, z+.004, .07, k+1))
    return "Trellis 1.85 m: two posts, diagonal lattice of chunky laths, ivy on three stems", [layer("Wood", "lumber", frame), layer("Leaf", "leaf", vine+leaves[:78])]


@piece("garden_arch")
def garden_arch():
    # 2.2 m high, 1.35 wide, .55 deep
    X, H, Z = .6, 1.55, .24
    s = []
    for i, z in enumerate((Z, -Z)):
        for j, x in enumerate((-X, X)):
            s.append(bx(f"post{i}{j}", x-.04, x+.04, 0, H+.02, z-.035, z+.035, W, round=.008))
        s.append(grp(f"bow{i}", [torus("ring", [0, 0, 0], X, .042, W, axis="z"), bx("keep", -.8, .8, 0, .8, -.1, .1, W, mode="intersect")], at=[0, H, z]))
    for i, a in enumerate((0, 36, 72, 90, 108, 144, 180)):
        if a == 90: continue
        s.append(rod(f"cross{i}", [X*cs(a), H+X*sn(a), -Z], [X*cs(a), H+X*sn(a), Z], .022, WD))
    for j, x in enumerate((-X, X)):
        s += [bx(f"rail{j}a", x-.025, x+.025, .2, .26, -Z, Z, WD), bx(f"rail{j}b", x-.025, x+.025, H-.08, H-.02, -Z, Z, WD)]
        for i, t in enumerate((45, -45)):
            s.append(grp(f"side{j}{i}", [grp("set", [box("lath", [0, 0, 0], [.02, 1.7, .026], WL, repeat=lin(1, 1, 9, 0, 0, .17))], rotate=[t, 0, 0]),
                                          box("clip", [0, 0, 0], [.04, 1.25, 2*Z], WL, mode="intersect")], at=[x+(.007 if i else -.007), .85, 0]))
    def on(t):   # along the arch: t 0 at the left foot, 1 at the right foot
        L = 2*H+math.pi*X; d = t*L
        if d < H: return (-X, d, 0, -1)
        if d > L-H: return (X, L-d, 0, 1)
        a = math.pi-(d-H)/X
        return (X*math.cos(a), H+X*math.sin(a), math.cos(a), math.sin(a))
    rnd = random.Random(4); leaves, flowers, vine = [], [], []
    for j, x in enumerate((-X, X)):
        g = 1 if x > 0 else -1
        vine.append(spl(f"vine{j}", [[x+g*.05, 0, Z-.02, .022], [x+g*.06, .6, Z+.04, .017], [x+g*.04, 1.2, Z, .015], [x+g*.02, H+.1, Z+.02, .012]], "#6a5a32"))
    vine.append(spl("vine_top", [[-X-.02, H+.1, Z+.02, .014], [-.42, H+.47, Z, .012], [0, H+X+.045, Z-.04, .012], [.42, H+.47, Z, .012], [X+.02, H+.1, Z+.02, .014]], "#6a5a32"))
    for i in range(76):
        t = .04+.92*i/75
        if .1 < t < .9 or i % 3 == 0:
            x, y, ox, oy = on(t); o = .05+rnd.uniform(-.015, .03)
            z = (Z+.035 if i % 3 else rnd.uniform(-.2, .2)) if i % 4 != 3 else -Z-.02
            if i % 3 == 0 and not .28 < t < .72: z = Z+.035
            if i % 3 == 0 and .28 < t < .72: o = .055
            leaves.append(leaf(f"leaf{i}", x+ox*o*(1 if i % 2 else .5), max(y+oy*o*.7, .07), z, .11, i))
    pink = ["#e59aa6", "#f0b9bd", "#d97f92"]
    for i in range(20):
        t = .1+.8*i/19; x, y, ox, oy = on(t)
        px, py = x+ox*(.075 if i % 2 else .015), y+oy*(.075 if i % 2 else .015)
        flowers.append(ball(f"bloom{i}", P(px, py, Z+.075), [.095, .095, .05], pink[i % 3], rotate=[(i*29) % 30-15, (i*41) % 40-20, 0]))
        flowers.append(ball(f"heart{i}", P(px, py, Z+.1), [.035, .035, .022], "#e8c45a"))
    return "Garden arch 2.2 m: two arched frames, side lattice, climbing roses with pink blooms", [layer("Wood", "lumber", s), layer("Leaf", "leaf", vine+leaves), layer("Flower", "flower", flowers)]


def slab(n, x, z, kind, yaw, c, y=.02, h=.05):
    """Flat irregular flagstone, one of five outlines."""
    shapes = [[(0, 0, .2), (.11, .04, .14), (-.12, -.03, .13), (.02, -.11, .12)], [(-.08, 0, .17), (.09, .02, .17), (0, .08, .13)], [(0, 0, .19), (.1, -.09, .11), (-.09, .1, .12), (-.1, -.07, .12)],
              [(.06, .03, .18), (-.1, -.02, .15), (.01, -.09, .13), (-.03, .09, .1)], [(0, .02, .21), (-.13, .06, .1), (.13, -.05, .11)]][kind]
    return grp(n, [cyl(f"c{i}", [px, 0, pz], r, h, c, round=.35, blend=.025 if i else 0) for i, (px, pz, r) in enumerate(shapes)], at=P(x, y+h/2, z), rotate=[0, yaw, 0])


@piece("stepping_stones")
def stepping_stones():
    # 1.4 x 2.6 m: eight flagstones on a thin bed of earth
    at = [(-.05, 1.05), (-.42, .58), (.36, .46), (.02, .08), (-.34, -.3), (.34, -.4), (-.02, -.75), (.38, -1.1)]
    stones = [slab(f"stone{i}", x, z, i % 5, i*67, ["#b7a98e", "#a99d86", "#c0b298", "#ad9f84", "#b3a793"][i % 5]) for i, (x, z) in enumerate(at)]
    bed = []
    for i, (a, b) in enumerate(zip(at, at[1:])):
        bed.append(rod(f"bed{i}", [a[0], -.02, a[1]], [b[0], -.02, b[1]], .09, "#6f5c46"))
    bed = [grp("strip", bed+[cyl(f"patch{i}", [x, .011, z], .25, .022, "#6f5c46") for i, (x, z) in enumerate(at)]+[bx("flat", -2, 2, -.2, 0, -2, 2, "#6f5c46", mode="sub")])]
    return "Stepping stones: eight flagstones of five shapes on a thin earth bed", [layer("Soil", "soil", bed), layer("Stone", "stone", stones)]


@piece("garden_path")
def garden_path():
    # S-shaped cobbled path, .95 wide, 3.4 m long
    f = lambda z: .48*math.sin(z*math.pi/1.55)
    rows = []; z = 1.55
    while z > -1.56:
        dx = .48*math.pi/1.55*math.cos(z*math.pi/1.55); rows.append((f(z), z, math.degrees(math.atan(dx)), dx))
        z -= .135/math.hypot(1, dx)
    cols = ["#bdb3a2", "#aca394", "#c6bcaa", "#b4a999", "#a69e91"]
    widths = [[.2, .17, .22, .18, .15], [.14, .21, .19, .16, .22], [.22, .16, .17, .22, .15], [.17, .2, .15, .21, .19]]
    stones, bed = [], []
    for r, (x, z, yaw, dx) in enumerate(rows):
        c, s = cs(yaw), sn(yaw); u = -.46
        for i, w in enumerate(widths[r % 4]):
            m = u+w/2; u += w
            k = (r*3+i) % 5
            stones.append(box(f"s{r}_{i}", P(x+m*c, .045+.003*(k % 3), z-m*s), P(w-.014, .06, .122+.004*(k % 2)), cols[k], rotate=[0, round(yaw, 2), 0], round=.014))
        bed.append(box(f"bed{r}", P(x, .013+.00025*(r % 3), z), [.95, .026, .165], "#8a7a62", rotate=[0, round(yaw, 2), 0]))
    return "Garden path 3 m: S curve of set cobbles in rows on a sand bed", [layer("Sand", "sand", bed), layer("Stone", "stone", stones)]


def rock(n, x, y, z, kind, yaw, s=1.0):
    """Boulder of five kinds: a rounded block with a second lump grown into it."""
    a, b = [((.4, .2, .28), (.22, .18, .22)), ((.32, .22, .3), (.26, .14, .2)), ((.46, .16, .26), (.18, .2, .2)), ((.28, .2, .26), (.2, .16, .24)), ((.36, .24, .24), (.24, .14, .26))][kind]
    lump = [(.1, .02, .03), (-.09, -.02, .04), (.12, .0, -.03), (-.07, .03, -.02), (.08, -.03, .05)][kind]
    return grp(n, [box("block", [0, 0, 0], P(*[q*s for q in a]), ST[kind], round=.07*s), ball("lump", P(*[q*s for q in lump]), P(*[q*s for q in b]), ST[kind], blend=.05*s),
                   box("facet", P(0, a[1]*s*.93, 0), P(1*s, a[1]*s, 1*s), ST[kind], rotate=[6-3*kind, 0, 3*kind-6], mode="sub", blend=.015)], at=P(x, y, z), rotate=[0, yaw, 0])
def tuft(n, x, y, z, h, seed, c="#7da043", k=9):
    rnd = random.Random(seed); out = []
    for i in range(k):
        a = 2*math.pi*i/k+rnd.uniform(-.3, .3); l = rnd.uniform(.08, .2); t = h*rnd.uniform(.65, 1)
        out.append(spl(f"{n}{i}", [[x, y, z, .022], [x+l*.35*math.cos(a), y+t*.62, z+l*.35*math.sin(a), .018], [x+l*math.cos(a), y+t, z+l*math.sin(a), .009]], [c, "#94b24f", "#688c38"][i % 3]))
    return out


@piece("pond")
def pond():
    # 2.5 m duck pond, dug in: grass verge, muddy hollow, stones round the rim, reeds and a bush; empty
    G, D = "#6e9140", "#5d5142"
    verge = lathe("verge", [0, 0, 0], [[1.3, 0], [1.27, .045], [1.1, .09], [1.0, .15], [.93, .17]], G)
    hollow = lathe("hollow", [0, 0, 0], [[.5, .035], [.72, .055], [.86, .11], [.95, .19], [1.0, .24]], D, mode="sub")
    lining = [grp("lining", [lathe("mud", [0, 0, 0], [[.6, .012], [.9, .09], [.96, .165]], D), lathe("h", [0, 0, 0], [[.5, .035], [.72, .055], [.86, .11], [.95, .19], [1.0, .24]], D, mode="sub")])]
    stones = []
    for i in range(17):
        a = 2*math.pi*i/17; r = .98+.035*((i*7) % 3-1)
        stones.append(rock(f"rock{i}", r*math.sin(a), .17, r*math.cos(a), (i*3) % 5, math.degrees(a)+8*((i % 3)-1), [.95, .78, 1.05, .85, .9][i % 5]))
    reeds = tuft("reed_a", .78, .12, -.72, .75, 1, k=11)+tuft("reed_b", -1.08, .1, .16, .3, 2)+tuft("reed_c", -.2, .1, -1.11, .34, 5)
    bush = [spl(f"twig{i}", [[-.72, .1, -.78, .026], [-.72+dx*.6, .3, -.78+dz*.6, .018], [-.72+dx, .42+dy, -.78+dz, .012]], "#6a5a32") for i, (dx, dy, dz) in enumerate(((0, .08, 0), (.2, 0, .05), (-.2, -.02, .06), (.05, -.04, .2), (-.05, -.03, -.18)))]
    rnd = random.Random(7)
    for i in range(46):
        a, e, r = rnd.uniform(0, 6.28), rnd.uniform(-.2, 1.3), rnd.uniform(.14, .27)
        x, y, z = -.72+r*math.cos(e)*math.cos(a), .38+r*math.sin(e)*.85, -.78+r*math.cos(e)*math.sin(a)
        bush.append(ball(f"bl{i}", P(x, y, z), [.12, .075, .15], ["#7a8f45", "#96794f", "#668040"][i % 3], rotate=[rnd.uniform(-30, 30), rnd.uniform(0, 180), rnd.uniform(-30, 30)]))
        if i % 4 == 0: bush.append(spl(f"stalk{i}", [[-.72, .2, -.78, .012], [P(x)[0], P(y)[0], P(z)[0], .01]], "#6a5a32"))
    return "Duck pond 2.6 m, empty: grass verge, hollow mud basin, rim of boulders, reed tufts and a bush", \
        [layer("Grass", "grass", [grp("g", [verge, hollow])]+reeds), layer("Soil", "soil", lining), layer("Stone", "stone", stones), layer("Leaf", "leaf", bush)], \
        {"sockets": {"water": {"for": "water", "at": [0, .14, 0], "size": 1.8}}}


@piece("koi_pond")
def koi_pond():
    # 2.3 m, raised wall of two courses of stones round a dark liner, .42 high; empty, no fish
    D = "#343b3c"
    liner = [shell("tub", [[.91, 0], [.93, .2], [.92, .35]], .06, D, floor=.05)]
    stones = []
    for row, (n, r, y, s) in enumerate(((19, 1.0, .11, .9), (17, .985, .29, .95))):
        for i in range(n):
            a = 2*math.pi*(i+.5*row)/n; k = (i*3+row*2) % 5
            stones.append(rock(f"rock{row}_{i}", r*math.sin(a), y+.008*((i % 3)-1), r*math.cos(a), k, math.degrees(a)+6*((i % 3)-1), s*[1, .86, .95, .9, 1.04][(i+row) % 5]))
    for i, a in enumerate((215, 233)):
        stones.append(rock(f"pile{i}", .99*sn(a), .47, .99*cs(a), (i*2+1) % 5, a, .9-.15*i))
    grass = tuft("grass_a", .93*sn(248), .36, .93*cs(248), .55, 3, k=11)+tuft("grass_b", .98*sn(128), .36, .98*cs(128), .36, 9)
    return "Koi pond 2.3 m, empty: raised wall of stacked boulders, dark liner, grass tufts, rock pile", [layer("Rubber", "rubber", liner), layer("Stone", "stone", stones), layer("Grass", "grass", grass)], \
        {"sockets": {"water": {"for": "water", "at": [0, .3, 0], "size": 1.7}}}


@piece("garden_fountain")
def garden_fountain():
    # 1.75 m basin, three bowls, 1.7 m high, all empty
    A, B = "#bcb6a6", "#a9a393"
    basin = [shell("basin", [[.83, 0], [.875, .03], [.875, .08], [.83, .11], [.81, .2], [.83, .26], [.875, .29], [.875, .35]], .11, A, floor=.09)]
    basin += [bx("joint", -.005, .005, -.01, .4, .78, .95, B, mode="sub", repeat=rad(12, 0))] if False else []
    joints = [box(f"joint{i}", P(.87*sn(30*i+15), .17, .87*cs(30*i+15)), [.012, .42, .12], B, rotate=[0, 30*i+15, 0], mode="sub") for i in range(12)]
    basin = [grp("basin", basin+joints)]
    ped = [lathe("base", [0, 0, 0], [[.27, .06], [.27, .13], [.2, .17], [.13, .24], [.11, .33], [.16, .45], [.17, .52], [.1, .6], [.12, .66]], A)]
    def bowl(n, y, R, h):
        return shell(n, [[R*.3, y], [R*.62, y+h*.3], [R*.92, y+h*.62], [R, y+h*.7], [R, y+h]], R*.11+.01, A, floor=h*.4)
    ped += [bowl("bowl1", .65, .47, .16),
            lathe("stem1", [0, 0, 0], [[.13, .7], [.08, .8], [.065, .9], [.11, .97], [.07, 1.02], [.08, 1.06]], B),
            bowl("bowl2", 1.04, .31, .13),
            lathe("stem2", [0, 0, 0], [[.08, 1.08], [.048, 1.16], [.042, 1.25], [.07, 1.31], [.048, 1.36]], B),
            bowl("bowl3", 1.34, .18, .1),
            lathe("finial", [0, 0, 0], [[.055, 1.37], [.03, 1.45], [.065, 1.52], [.03, 1.57], [.04, 1.6], [.012, 1.68]], A)]
    return "Garden fountain 1.7 m, empty: round basin with mouldings and joints, three stone bowls on turned stems, finial", [layer("Stone", "stone", basin+ped)], \
        {"sockets": {"water": {"for": "water", "at": [0, .29, 0], "size": 1.5}, "water_2": {"for": "water", "at": [0, .8, 0], "size": .78}, "water_3": {"for": "water", "at": [0, 1.155, 0], "size": .5}}}


@piece("bug_hotel")
def bug_hotel():
    # 42 cm wide, 50 high, 13 deep
    A, D, L = "#c79a66", "#a97d4e", "#d8b07c"
    Z0, Z1 = -.06, .06
    fr = [poly("back", [(-.165, 0), (.165, 0), (.165, .3), (0, .462), (-.165, .3)], Z0, Z0+.016, D),
          bx("side_l", -.17, -.152, 0, .315, Z0, Z1, A), bx("side_r", .152, .17, 0, .315, Z0, Z1, A), bx("floor", -.165, .165, 0, .018, Z0, Z1, A),
          bx("shelf1", -.16, .16, .128, .144, Z0, Z1, A), bx("shelf2", -.16, .16, .268, .284, Z0, Z1, A),
          bx("mid_low", -.008, .008, .01, .13, Z0, Z1, A), bx("mid_a", -.061, -.047, .14, .27, Z0, Z1, A), bx("mid_b", .047, .061, .14, .27, Z0, Z1, A),
          bx("mid_top", -.008, .008, .28, .465, Z0, Z1, A),
          grp("door", [bx("panel", -.048, .048, .143, .269, .02, .052, L), bx("slot", -.008, .008, .175, .238, .04, .08, "#3c2c1c", mode="sub", round=.007)])]
    for i, g in enumerate((-1, 1)):
        fr.append(box(f"roof{i}", P(g*.104, .392, .004), [.305, .026, .156], L, rotate=[0, 0, -g*44.5], round=.004))
    tubes = []
    def tube(n, x, y, r, c):
        return grp(n, [cyl("s", [0, 0, 0], r, .09, c, axis="z"), cyl("h", [0, 0, .045], r*.5, .05, "#5a4028", axis="z", mode="sub")], at=P(x, y, .0))
    bam = ["#b98f55", "#a67c46", "#caa46a"]
    k = 0
    def fill(x0, x1, y0, y1, r, inside=lambda x, y: True, z=0):
        nonlocal k
        row = 0; y = y0+r
        while y+r*.8 <= y1:
            x = x0+r+(r if row % 2 else 0)
            while x+r*.85 <= x1:
                if inside(x, y): tubes.append(tube(f"tube{k}", x, y, r*1.04, bam[k % 3])); k += 1
                x += 2*r
            y += 1.75*r; row += 1
    fill(-.152, -.061, .144, .268, .0115); fill(.061, .152, .144, .268, .0115)
    under = lambda x, y: y < .455-abs(x)*.98-.013
    fill(-.152, -.008, .284, .45, .012, under); fill(.008, .152, .284, .45, .012, under)
    logs = []
    for i, (x, y, r) in enumerate(((-.126, .044, .027), (-.072, .042, .025), (-.03, .037, .02), (-.104, .089, .025), (-.052, .083, .024), (-.134, .097, .017), (-.024, .108, .017), (-.08, .112, .016))):
        logs.append(grp(f"log{i}", [cyl("wood", [0, 0, 0], r, .1, "#8a6239", axis="z"), cyl("face", [0, 0, .052], r*.8, .008, "#dcb77e", axis="z"),
                                     cyl("hole", [0, 0, .056], r*.27, .03, "#4a3320", axis="z", mode="sub")], at=P(x, y, 0)))
    for i, (x, y, r, a) in enumerate(((.03, .033, .016, 5), (.064, .03, .013, -8), (.095, .033, .016, 3), (.128, .032, .014, -4), (.045, .058, .013, 12), (.08, .058, .015, -6), (.114, .058, .014, 9),
                                      (.138, .066, .012, -12), (.032, .084, .015, -5), (.064, .083, .012, 14), (.096, .084, .016, 4), (.128, .094, .014, 8), (.05, .108, .014, 8), (.083, .11, .013, -10), (.113, .111, .012, 3))):
        logs.append(grp(f"stick{i}", [cyl("wood", [0, 0, 0], r*1.08, .095, ["#7a5836", "#94704a"][i % 2], axis="z"), cyl("end", [0, 0, .048], r*.6, .008, "#c9a470", axis="z")], at=P(x, y, .002*(i % 3)), rotate=[0, a, 0]))
    return "Bug hotel 50 cm: gabled wooden frame, bamboo tubes, drilled logs, stick ends and a butterfly slot", [layer("Wood", "lumber", fr), layer("Bamboo", "bamboo", tubes), layer("Log", "log", logs)], {"mount": "surface", "setting": ["garden"]}


@piece("lawn_flamingo")
def lawn_flamingo():
    # 90 cm, side on to the front, head to +x
    PK, PD, Y, K = "#ee8495", "#dd6a80", "#f1cf5a", "#333036"
    body = [spl("torso", [[-.28, .42, 0, .012], [-.19, .49, 0, .056], [-.075, .54, 0, .108], [.04, .535, 0, .105], [.125, .52, 0, .06]], PK),
            spl("neck", [[.07, .53, 0, .06], [.19, .57, 0, .037], [.215, .655, 0, .027], [.165, .735, 0, .024], [.125, .8, 0, .024], [.135, .862, 0, .028], [.18, .878, 0, .04]], PK, blend=.035),
            ball("head", [.19, .868, 0], [.092, .075, .07], PK, blend=.015)]
    for i, pts in enumerate((((-.24, .452), (-.14, .502), (-.01, .522)), ((-.19, .488), (-.08, .548), (.04, .56)), ((-.1, .565), (-.02, .602), (.07, .586)))):
        for g in (1, -1):
            zz = [.052, .108, .098] if i < 2 else [.082, .092, .07]
            body.append(spl(f"feather{i}{g}", [[x, y, g*z, .009] for (x, y), z in zip(pts, zz)], PD, mode="sub", blend=.008))
    bill = [spl("bill", [[.222, .866, 0, .026], [.256, .852, 0, .021], [.272, .824, 0, .018]], Y),
            spl("tip", [[.268, .834, 0, .019], [.281, .803, 0, .013], [.274, .767, 0, .0055]], K),
            ball("eye", [.203, .882, .03], .017, K, mirror="z")]
    legs, feet = [], []
    for i, (g, fx) in enumerate(((1, .07), (-1, -.055))):
        z = g*.042; kx = -.005+(.012 if g > 0 else -.022)
        legs += [rod(f"thigh{i}", [-.005, .48, z], [kx, .25, z], .009, PD, round_=1), rod(f"shin{i}", [kx, .25, z], [fx, .012, z], .009, PD, round_=1), ball(f"knee{i}", P(kx, .25, z), .032, PD)]
        for j, (dx, dz) in enumerate(((.075, 0), (.058, .038), (.058, -.038))):
            feet.append(rod(f"toe{i}{j}", [fx, .009, z], [fx+dx, .009, z+dz], .0085, PD, round_=1))
        feet.append(poly(f"web{i}", [(0, -.008), (.055, -.034), (.055, .034), (0, .008)], -.004, .004, PD, at=P(fx, .006, z), rotate=[90, 0, 0]))
    return "Lawn flamingo 90 cm: pink moulded bird with S neck, hooked bill, carved wing feathers, thin legs with knees and toes", \
        [layer("Plastic", "plastic", body), layer("Plastic_bill", "plastic", bill), layer("Steel", "steel", legs+feet, finish="painted")], {"depicts": "flamingo", "setting": ["garden"]}


@piece("sprinkler")
def sprinkler():
    # oscillating sprinkler, 46 cm long
    G, GD, O, M = "#3f7a62", "#33644f", "#e58a34", "#c3c7ca"
    feet = []
    for i, (x, h) in enumerate(((-.19, .09), (.18, .12))):
        feet.append(grp(f"end{i}", [bx("pad", x-.025, x+.025, 0, .024, -.092, .092, G, round=.008),
                                     poly("cheek", [(-.075, .015), (.075, .015), (.026, h), (-.026, h)], x-.022, x+.022, G) if False else
                                     grp("cheek", [poly("p", [(-.072, .012), (.072, .012), (.028, h), (-.028, h)], -.022, .022, G, soft=.006)], at=[x, 0, 0], rotate=[0, 90, 0]),
                                     cyl("boss", [x, h-.008, 0], .031, .052, G, axis="x", round=.1)]))
    tubes = [rod(f"tube{i}", [-.19, .022, z], [.18, .022, z], .011, M) for i, z in enumerate((.066, -.066))]
    f = lambda t: .075+.012*t+.038*math.sin(math.pi*t)
    bar = [spl("bar", [[-.17+.3*t, f(t), 0, .011] for t in (0, .25, .5, .75, 1)], M)]
    noz = [rod(f"nozzle{i}", [-.155+.285*t, f(t), 0], [-.155+.285*t, f(t)+.025, 0], .0048, "#e9ebec", round_=1) for i, t in ((i, i/15) for i in range(16))]
    dial = [cyl("dial", [.137, .114, 0], .042, .024, O, axis="x", round=.1), cyl("dial_rim", [.155, .114, 0], .034, .016, O, axis="x", round=.15), cyl("collar", [.122, .114, 0], .026, .016, "#4a4f52", axis="x"),
            cyl("plug", [.208, .112, 0], .017, .026, O, axis="x", round=.15), cyl("knob", [-.218, .082, 0], .019, .022, O, axis="x", round=.2), cyl("cap", [-.232, .082, 0], .009, .014, "#4a4f52", axis="x")]
    return "Oscillating lawn sprinkler 46 cm: two green feet, two tubes, arched nozzle bar, orange dial and hose plug", \
        [layer("Plastic", "plastic", feet), layer("Plastic_dial", "plastic", dial), layer("Aluminium", "aluminium", tubes+bar+noz, hollow=True)], {"setting": ["garden"]}


@piece("garden_hose_reel")
def garden_hose_reel():
    # hose reel cart, 1 m high, reel axle along x
    G, GD, H, M, K = "#2f7f62", "#256650", "#4f9e66", "#b9bec2", "#33363a"
    Y, Z = .42, .03
    reel = [cyl("drum", [0, Y, Z], .09, .3, GD, axis="x")]
    for g in (-1, 1):
        x = g*.155
        holes = [cyl(f"hole{i}", P(x, Y+.14*sn(60*i+30), Z+.14*cs(60*i+30)), .04, .06, G, axis="x", mode="sub") for i in range(6)]
        reel.append(grp(f"flange{g}", [cyl("disc", [x, Y, Z], .215, .022, G, axis="x", round=.3), *holes]))
        reel.append(torus(f"rim{g}", [x, Y, Z], .213, .014, G, axis="x"))
        reel.append(cyl(f"hub{g}", [g*.175, Y, Z], .058, .03, K, axis="x", round=.15))
    hose = []
    turns, per = 7, 8
    for layer_, (R, x0, x1, n) in enumerate(((.15, -.124, .124, 7),)):
        pts = []
        for i in range(n*per+1):
            a = 2*math.pi*i/per; pts.append([x0+(x1-x0)*i/(n*per), Y+R*math.sin(a), Z+R*math.cos(a), .021])
        hose.append(spl("coil", pts, H))
    hose.append(spl("tail", [[.124, Y, Z+.15, .019], [.13, .27, .2, .019], [.1, .09, .2, .019], [.06, .022, .3, .019]], H))
    nozzle = [rod("nozzle", [.062, .022, .295], [.035, .022, .36], .02, "#e6a13a", round_=1)]
    frame = [rod("axle", [-.205, Y, Z], [.205, Y, Z], .014, M)]
    for g in (-1, 1):
        x = g*.205
        frame += [bent(f"side{g}", [(x, .022, .24), (x, .11, .185), (x, Y, Z), (x, .97, -.24)], .016, M),
                  bent(f"leg{g}", [(x, .022, .24), (x, .03, .1), (x, .09, -.21), (x, Y-.02, Z-.01)], .016, M)]
    frame += [rod("handle", [-.205, .97, -.24], [.205, .97, -.24], .016, M, round_=1), rod("foot", [-.205, .022, .24], [.205, .022, .24], .018, M, round_=1),
              rod("wheel_axle", [-.25, .09, -.21], [.25, .09, -.21], .012, M)]
    grip = [rod("grip", [-.12, .97, -.24], [.12, .97, -.24], .027, K, round_=1)]
    crank = [rod("arm", [.19, Y, Z], [.245, Y-.02, Z+.015], .016, K, round_=1), rod("lever", [.243, Y-.02, Z+.015], [.243, Y-.14, Z+.11], .016, K, round_=1),
             rod("knob", [.235, Y-.14, Z+.11], [.33, Y-.14, Z+.11], .024, "#b9854f", round_=1)]
    wheels, parts = [], {}
    for i, g in enumerate((-1, 1)):
        x = g*.255
        wheels.append(layer(f"Rubber_wheel_{i+1}", "rubber", [torus("tyre", [x, .09, -.21], .062, .028, K, axis="x")]))
        wheels.append(layer(f"Plastic_wheel_{i+1}", "plastic", [cyl("rim", [x, .09, -.21], .046, .04, M, axis="x", round=.15), cyl("cap", [x+g*.022, .09, -.21], .018, .014, K, axis="x")]))
        parts[f"wheel_{i+1}"] = part([f"Rubber_wheel_{i+1}", f"Plastic_wheel_{i+1}"], "spin", [x, .09, -.21], [1, 0, 0])
    parts["reel"] = part(["Plastic_reel", "Rubber_hose"], "spin", [0, Y, Z], [1, 0, 0])
    return "Hose reel cart 1 m: tube frame with grip, two wheels, green reel with holed flanges, coiled hose with nozzle, crank", \
        [layer("Aluminium", "aluminium", frame, hollow=True), layer("Plastic_reel", "plastic", reel, hollow=True), layer("Rubber_hose", "rubber", hose+nozzle, hollow=True), layer("Plastic_grip", "plastic", grip+crank), *wheels], {"parts": parts, "setting": ["garden"]}


@piece("rain_barrel")
def rain_barrel():
    # 1.02 m high, .72 across; lid lifts off, empty inside
    G, GD, K, BR = "#3d7052", "#335f45", "#45484a", "#c99b45"
    prof = [[.27, 0], [.315, .1], [.35, .27], [.365, .5], [.35, .73], [.315, .9], [.285, .98]]
    body = [shell("tub", prof, .028, G, floor=.05)]
    body += [box(f"stave{i}", P(.36*sn(15*i+7), .49, .36*cs(15*i+7)), [.009, 1.1, .05], GD, rotate=[0, 15*i+7, 0], mode="sub") for i in range(24)]
    body = [grp("barrel", body)]
    r = lambda y: next(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= y <= b[1])
    hoops = [shell(f"hoop{i}", [[r(y)+.006, y], [r(y+.025)+.009, y+.025], [r(y+.05)+.006, y+.05]], .022, K, floor=-1) for i, y in enumerate((.07, .27, .66, .86))]
    hoops.append(ring("chime", .955, .99, .302, .262, K, round=.2))
    lid = [lathe("lid", [0, 0, 0], [[.268, .965], [.282, .985], [.28, 1.0], [.25, 1.012]], G), ring("lid_bead", 1.006, 1.022, .235, .21, GD), rod("grip", [-.08, 1.022, 0], [.08, 1.022, 0], .014, K, round_=1)]
    z = r(.34)
    tap = [rod("spout_a", [0, .34, z-.02], [0, .34, z+.075], .022, BR, round_=1), rod("spout_b", [0, .34, z+.072], [0, .285, z+.095], .018, BR, round_=1),
           cyl("flange", [0, .34, z+.008], .042, .016, BR, axis="z", round=.2), cyl("stem", [0, .372, z+.045], .011, .06, BR), rod("handle", [-.042, .405, z+.045], [.042, .405, z+.045], .012, BR, round_=1)]
    return "Rain barrel 1 m: green ribbed barrel with four black hoops, loose lid over an empty hollow, brass tap", \
        [layer("Plastic", "plastic", body), layer("Steel", "steel", hoops, finish="painted"), layer("Plastic_lid", "plastic", lid), layer("Brass", "brass", tap)], \
        {"parts": {"lid": part(["Plastic_lid"], "loose")}, "sockets": {"water": {"for": "water", "at": [0, .86, 0], "size": .6}}, "setting": ["garden"]}


@piece("compost_bin")
def compost_bin():
    # .8 m square at the foot, .9 high
    A, B, C = "#3c4040", "#4a4f4f", "#2e3131"
    H, a0, a1 = .82, .39, .31
    half = lambda y: a0+(a1-a0)*y/H
    def frus(n, y0, y1, grow, c, **k):
        return box(n, P(0, (y0+y1)/2, 0), P(2*(half(y0)+grow), y1-y0, 2*(half(y0)+grow)), c, cone=round(1-(half(y1)+grow)/(half(y0)+grow), 4), **k)
    body = [frus("core", 0, H, -.012, C), frus("base", 0, .07, .012, A), frus("rim", H-.06, H, .014, A)]
    body += [frus(f"slat{i}", y, y+.055, .006, B) for i, y in enumerate((.35, .43, .51, .59, .67))]
    body += [rod(f"corner{i}", [sx*(a0-.012), .02, sz*(a0-.012)], [sx*(a1-.012), H-.02, sz*(a1-.012)], .038, A) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    tilt = math.degrees(math.atan((a0-a1)/H))
    for j, th in enumerate((0, 90, 180, 270)):
        body.append(grp(f"mid{j}", [box("bar", P(0, .51, half(.51)+.002), [.045, .4, .03], A, rotate=[-tilt, 0, 0])], rotate=[0, th, 0])) if th else None
    for g in (-1, 1):
        body.append(grp(f"door{g}", [box("panel", P(g*.165, .2, half(.2)), [.27, .24, .035], B, rotate=[-tilt, 0, 0], round=.012),
                                      box("pull", P(g*.165, .27, half(.27)+.018), [.13, .035, .04], C, rotate=[-tilt, 0, 0], mode="sub", round=.01),
                                      box("raise", P(g*.165, .17, half(.17)+.016), [.2, .1, .016], A, rotate=[-tilt, 0, 0], round=.006)]))
    lid = [bx("plate", -.355, .355, H, H+.05, -.355, .355, A, round=.015), box("crown", [0, H+.06, 0], [.62, .035, .62], B, cone=.12),
           box("ridge_a", [0, H+.078, 0], [.74, .018, .045], A, rotate=[0, 45, 0], round=.006), box("ridge_b", [0, H+.078, 0], [.74, .018, .045], A, rotate=[0, -45, 0], round=.006)]
    lid += [bx(f"latch{g}", g*.2-.06, g*.2+.06, H-.035, H+.03, .335, .375, C, round=.008) for g in (-1, 1)]
    return "Compost bin 90 cm: tapered black bin with slats and corner ribs, two hatches at the foot, lid with cross ridges", \
        [layer("Plastic", "plastic", body, hollow=True), layer("Plastic_lid", "plastic", lid, hollow=True)], \
        {"parts": {"lid": part(["Plastic_lid"], "hinge", [0, H, -.34], [1, 0, 0])}, "setting": ["garden"]}


@piece("flowerpot")
def flowerpot():
    # terracotta pot .3 m across, .29 high, daisies to .5 m
    T, S_ = "#c4704a", "#5c4632"
    pot = [shell("pot", [[.1, 0], [.11, .008], [.147, .235]], .016, T, floor=.025), shell("collar", [[.152, .222], [.168, .228], [.172, .29], [.165, .296]], .022, T, floor=-1)]
    soil = [lathe("soil", [0, 0, 0], [[.128, .235], [.146, .258], [.09, .272], [.01, .278]], S_)]
    rnd = random.Random(11); stems, leaves, heads = [], [], []
    for i in range(62):
        a = i*2.39996; rr = .17*math.sqrt((i+.5)/62); y = .325+.075*(1-(rr/.17)**2)+rnd.uniform(-.015, .025)
        x, z = rr*math.cos(a), rr*math.sin(a)
        leaves.append(ball(f"leaf{i}", P(x, y, z), [.04, .018, .085], LF[i % 3], rotate=[rnd.uniform(5, 40), round(90-math.degrees(a), 1), rnd.uniform(-25, 25)]))
        if i % 3 == 0: stems.append(spl(f"sprig{i}", [[x*.3, .26, z*.3, .006], [x, y, z, .005]], "#5c7d36"))
    cols = ["#e2557c", "#f2efe6", "#ef8a2c", "#d8423c", "#f0b52e", "#f2efe6", "#e2557c"]
    spots = [(0, .535, .02), (-.075, .52, .055), (.08, .515, .045), (-.13, .48, .02), (.145, .465, .01), (-.03, .47, .15), (.075, .45, .14), (-.115, .435, .115), (.14, .42, .09),
             (-.02, .53, -.08), (.09, .5, -.085), (-.1, .49, -.085), (.01, .46, -.155), (-.17, .41, -.03), (.17, .4, -.04), (.02, .405, .175)]
    for i, (x, y, z) in enumerate(spots):
        stems.append(spl(f"stem{i}", [[x*.25, .26, z*.25, .0065], [x*.75, (y+.27)/2+.03, z*.75, .0055], [x, y, z, .005]], "#5c7d36"))
        tx, tz = math.degrees(math.atan(z*4)), -math.degrees(math.atan(x*4))
        head = [ball("petal", [.019, 0, 0], [.034, .009, .017], cols[i % 7])]
        heads.append(grp(f"head{i}", [grp(f"p{j}", head, rotate=[0, 45*j, 0]) for j in range(8)]+[ball("eye", [0, .006, 0], [.022, .016, .022], "#f2c32c" if cols[i % 7] != "#f0b52e" else "#7a4a20")],
                          at=P(x, y, z), rotate=[round(tx+12, 1), 0, round(tz, 1)]))
    return "Terracotta flowerpot 30 cm with a collar, planted with sixteen daisies over a mound of leaves", \
        [layer("Terracotta", "terracotta", pot), layer("Soil", "soil", soil), layer("Leaf", "leaf", stems+leaves), layer("Flower", "flower", heads)], \
        {"mount": "surface", "aka": ["flower pot"], "setting": ["garden"]}


run(__file__)
