"""Sheet 5 rows 1-2: two faces, a star, a flash, two bubbles and ten plain solids."""
import math, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import curve, euler

T = .10      # thickness of a sign
D = .3       # depth of the outline shapes, before the slab trims them
B = "#6b3a1c"


def seg(n, a, b, w, c, **k):
    """Flat bar of the outline from a to b (x, y), square ends."""
    return box(n, P((a[0]+b[0])/2, (a[1]+b[1])/2, 0), P(math.dist(a, b), w, D), c, rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 3)], **k)
def cir(n, x, y, r, c, **k): return cyl(n, P(x, y, 0), r, D, c, axis="z", **k)
def slab(n, outline, c, t=T, soft=.014, more=()):
    """Outline shapes trimmed to a plate standing on y = 0, every edge softly bevelled."""
    return grp(n, [grp("outline", outline), box("plate", [0, 1, 0], [2, 2, t], c, mode="intersect", blend=soft), *more])
def sign(about, shapes, material="plastic", **tags):
    return about, [layer(material.capitalize(), material, shapes)], tags
def px(x, y, s=.00215, x0=150, y0=252):
    """Point of a 300 px reference picture in metres."""
    return (round((x-x0)*s, 4), round((y0-y)*s, 4))
def face(colour, about, features):
    """Thick domed coin 45 cm with a face sunk into both sides' front."""
    R, cy = .23, .23
    disc = lathe("disc", [0, cy, 0], [[.12, -.064], [.175, -.058], [.21, -.044], [.227, -.022], [.23, 0], [.227, .022], [.21, .044], [.175, .058], [.12, .064]], colour, rotate=[90, 0, 0])
    return sign(about, [grp("face", [disc, *features])], depicts="face")
def eyes(y=.285): return ball("eye", [.072, y, .062], [.05, .078, .032], B, mode="sub", mirror="x")
def line(n, pts, r=.014): return spl(n, [[x, y, .06, r] for x, y in pts], B, mode="sub")


def solid(n, planes, c, soft=.008, at=(0, .25, 0)):
    """Convex body cut out of a block by flat faces, each (outward normal, a point on it)."""
    kids = [box("stock", list(at), [1.2]*3, c)]
    for i, (nv, p) in enumerate(planes):
        l = math.sqrt(sum(q*q for q in nv)); a = [q/l for q in nv]
        h = (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0)
        u = [a[1]*h[2]-a[2]*h[1], a[2]*h[0]-a[0]*h[2], a[0]*h[1]-a[1]*h[0]]; lu = math.sqrt(sum(q*q for q in u)); u = [q/lu for q in u]
        v = [a[1]*u[2]-a[2]*u[1], a[2]*u[0]-a[0]*u[2], a[0]*u[1]-a[1]*u[0]]
        kids.append(box(f"face{i}", P(*[p[k]-a[k] for k in range(3)]), [2, 2, 2], c, rotate=euler(np.array([[a[k], u[k], v[k]] for k in range(3)])), mode="intersect", blend=soft))
    return grp(n, kids)


@piece("sad_face")
def sad():
    brow = grp("brow", [line("b", [(.035, .358), (.075, .356), (.12, .325)], .012)], mirror="x")
    return face("#ffce2e", "Yellow sad face 46 cm", [eyes(.255), brow, line("mouth", [(-.09, .10), (-.05, .14), (0, .152), (.05, .14), (.09, .10)], .017)])


@piece("angry_face")
def angry():
    brow = grp("brow", [line("b", [(.028, .312), (.075, .345), (.13, .368)], .015)], mirror="x")
    return face("#f0642a", "Orange angry face 46 cm", [eyes(.265), brow, line("mouth", [(-.09, .10), (-.05, .14), (0, .152), (.05, .14), (.09, .10)], .017)])


@piece("star_gold")
def star():
    C = "#e8b93c"
    R, r, peak, edge = .25, .105, .062, .016
    cy = R*math.cos(math.radians(36))
    def at(a, rr, z): return (rr*math.sin(math.radians(a)), cy+rr*math.cos(math.radians(a)), z)
    def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    arms = []
    for i in range(5):
        a = 72*i; O, tip = at(a, 0, peak), at(a, R, edge); planes = []
        for s in (-1, 1):
            inner = at(a+36*s, r, edge)
            nv = cross([tip[k]-O[k] for k in range(3)], [inner[k]-O[k] for k in range(3)])
            if nv[2] < 0: nv = [-q for q in nv]
            planes += [(nv, O), ((nv[0], nv[1], -nv[2]), (O[0], O[1], -peak))]
            # outline: from the inner corner to the tip
            ex, ey = tip[0]-inner[0], tip[1]-inner[1]; nx, ny = ey, -ex
            if nx*(inner[0]-at(a, 0, 0)[0]) + ny*(inner[1]-cy) < 0: nx, ny = -nx, -ny
            planes.append(((nx, ny, 0), (tip[0], tip[1], 0)))
        # inner end: overlap into the middle, past the centre
        planes.append(((-math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), at(a+180, .03, 0)))
        arms.append(solid(f"arm{i}", planes, C, .002, (0, cy, 0)))
    return sign("Gold star 48 cm with ridged points, standing on two of them", arms, "gold")


@piece("lightning_symbol")
def lightning():
    C = "#ffcb1f"
    def q(*pts): return [((x-151)*.0024, (252-y)*.0024) for x, y in pts]
    def part_(n, pts): return poly(n, pts, -D/2, D/2, C)
    out = [part_("upper", q((90, 165), (138, 163), (165, 127), (200, 52), (130, 52))),
           part_("lower", q((103, 252), (212, 127), (165, 127), (138, 163))),
           part_("glue", q((112, 163), (165, 134), (165, 118), (108, 150)))]
    return sign("Yellow lightning flash 48 cm", [slab("flash", out, C)])


@piece("speech_bubble")
def speech():
    C = "#f6f6f4"
    tail = poly("tail", [(-.19, 0), (-.04, .13), (-.15, .19)], -D/2, D/2, C)
    oval = S("cylinder", "oval", [.01, .275, 0], [.50, D, .37], C, rotate=[90, 0, 0])
    return sign("White speech bubble 46 cm with a tail to stand on", [slab("bubble", [oval, tail], C, t=.11, soft=.04)])


@piece("thought_bubble")
def thought():
    C = "#f6f6f4"
    lumps = [cir(f"l{i}", x, y, r, C) for i, (x, y, r) in enumerate([(-.15, .30, .083), (-.085, .375, .082), (.03, .40, .095), (.135, .365, .082), (.175, .29, .08), (.11, .225, .08), (0, .215, .085), (-.095, .225, .075), (0, .30, .14)])]
    drops = [slab("drop1", [cir("d", -.13, .112, .044, C)], C, t=.075, soft=.03), slab("drop2", [cir("d", -.185, .041, .030, C)], C, t=.055, soft=.022)]
    return sign("White thought cloud 47 cm with two little bubbles under it", [slab("cloud", lumps, C, t=.11, soft=.04), *drops])


@piece("cube")
def cube():
    C = "#2f6fc4"
    return sign("Blue toy block 42 cm", [box("cube", [0, .21, 0], [.42]*3, C, round=.07)])


@piece("sphere")
def sphere():
    C = "#d6262e"
    ball_ = grp("ball", [ball("b", [0, .222, 0], .45, C), bx("foot", -.3, .3, -.1, 0, -.3, .3, C, mode="sub")])
    return "Glossy red sphere 45 cm", [layer("Plastic", "plastic", [ball_], rough=.15)], {}


@piece("pyramid_shape")
def pyramid():
    C = "#d98e66"
    h, a = .40, .23
    planes = [((h, a, 0), (a, 0, 0)), ((-h, a, 0), (-a, 0, 0)), ((0, a, h), (0, 0, a)), ((0, a, -h), (0, 0, -a)), ((0, -1, 0), (0, 0, 0))]
    return sign("Square pyramid 40 cm in terracotta", [solid("pyramid", planes, C, .008, (0, .2, 0))], "terracotta")


@piece("cylinder")
def cylinder():
    C = "#c9a455"
    return sign("Brass cylinder 42 cm", [cyl("c", [0, .21, 0], .16, .42, C, round=.07)], "brass")


@piece("cone_shape")
def cone():
    C = "#f08a24"
    prof = [[.205, 0], [.22, .008], [.215, .022], [.161, .137], [.108, .252], [.054, .367], [.018, .444], [.010, .458], [0, .463]]
    return sign("Orange cone 46 cm", [lathe("cone", [0, 0, 0], prof, C)])


@piece("torus")
def torus_():
    C = "#1fa3ac"
    R, t = .16, .065
    prof = [P(R+t*math.cos(math.radians(a)), t*math.sin(math.radians(a))) for a in (-90, -65, -35, 0, 35, 65, 90)]
    inner = [P(R-t*math.cos(math.radians(a)), t*math.sin(math.radians(a))) for a in (-90, -65, -35, 0, 35, 65, 90)]
    inner = [[inner[0][0]+.0, -t-.02]] + inner + [[inner[-1][0], t+.02]]
    ring_ = grp("torus", [lathe("outer", [0, 0, 0], prof, C), lathe("bore", [0, 0, 0], inner, C, mode="sub")], at=[0, R+t, 0], rotate=[90, 0, 0])
    return "Teal ring 45 cm, round all through, standing on edge", [layer("Plastic", "plastic", [ring_], rough=.2)], {}


@piece("triangle_shape")
def triangle():
    C = "#3f9b52"
    return sign("Green triangle block 44 cm wide", [slab("tri", [poly("t", [(-.245, -.005), (.245, -.005), (0, .43)], -D/2, D/2, C)], C, t=.11, soft=.02)])


@piece("circle_disc")
def disc():
    C = "#b87350"
    d = grp("disc", [cyl("d", [0, .23, 0], .23, .09, C, axis="z", round=.3), cyl("face", [0, .23, .055], .198, .03, "#a56545", axis="z", mode="sub", blend=.004),
                     cyl("face2", [0, .23, -.055], .198, .03, "#a56545", axis="z", mode="sub", blend=.004)])
    return sign("Copper disc 46 cm with a raised rim", [d], "copper")


@piece("square_tile")
def tile():
    C = "#a9bfcb"
    return sign("Pale blue square tile 42 cm", [slab("tile", [bx("q", -.21, .21, -.005, .42, -D/2, D/2, C)], C, t=.08, soft=.016)], "ceramic")


@piece("hexagon")
def hexagon():
    C, I = "#f0a020", "#d9861a"
    def hexa(n, R, z0, z1, c, **k): return poly(n, [(R*math.cos(math.radians(a)), .217+R*math.sin(math.radians(a))) for a in range(0, 360, 60)], z0, z1, c, **k)
    plate = slab("hex", [hexa("h", .25, -D/2, D/2, C)], C, t=.10, soft=.014)
    return sign("Amber hexagon plate 50 cm with a raised rim", [grp("plate", [plate, hexa("front", .20, .035, .2, I, mode="sub", blend=.004), hexa("back", .20, -.2, -.035, I, mode="sub", blend=.004)])])


run(__file__)
