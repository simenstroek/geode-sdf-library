"""Grow sheet 35, rows 1-2: field plants, troughs and farm things; repairs of schnitzel and onigiri."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_32b import tube
from he01 import euler
import numpy as np
OUT.clear()

def E(n, at, size, c, **k): return ball(n, P(*at), P(*size), c, **k)
def add(a, b): return [a[i]+b[i] for i in range(len(a))]
def out(yaw, r, y=0, at=(0, 0, 0)): return [at[0]+r*cs(yaw), at[1]+y, at[2]-r*sn(yaw)]   # +x turned by yaw
NATURE = {"setting": ["farm", "garden"]}
SOIL, SOIL_D = "#76523a", "#5f3f2c"


def leaf(n, base, yaw, pitch, L, lobes, c, t, R=None, roll=0, up=False, top=.4, rib=True):
    """Curved leaf from `base` towards +x turned by yaw, tipped up by pitch: a thin piece of a ball shell cut to its outline.
    lobes: (x, z, length, width, angle) pointed ovals in units of L. R: radius of the curve (times L). up: cupped upwards instead of drooping."""
    if not up: return flat_leaf(n, base, yaw, pitch, L, lobes, c, t, R or 1.1, roll, top)
    R = (R or 1.1)*L; a = top*L; h = math.sqrt(R*R-a*a); sgn = 1 if up else -1
    cy = sgn*h; rise = R-h; far = max((1-top)*L, a); w = max(abs(z)*L+wd*L/2 for _, z, ln, wd, _ in lobes)
    deep = R-math.sqrt(max(R*R-min(R*R*.96, far*far+w*w), 0))
    lo, hi = (rise*sgn*-1 if not up else -rise), 0
    y_apex = -sgn*rise
    y_far = y_apex + sgn*deep
    y0, y1 = min(y_apex, y_far)-t-.004, max(y_apex, y_far)+t+.004
    cut = []
    for i, (x, z, ln, wd, ang) in enumerate(lobes):
        cut.append(S("cylinder", f"o{i}", P(x*L, (y0+y1)/2, z*L), P(ln*L, y1-y0, wd*L), c, rotate=[0, ang, 0]))
    kids = [ball("skin", P(a, cy, 0), P(2*R, 2*R, 2*R)[0], c), ball("under", P(a, cy, 0), round(2*(R-t), 5), c, mode="sub"),
            grp("shape", cut, mode="intersect")]
    if rib: kids.append(bx("rib", 0, L*.9, y0, y1, -t*.12, t*.12, c, mode="seam", blend=round(t*.3, 5)))
    return grp(n, [grp("tip", kids, rotate=[roll, 0, pitch])], at=P(*base), rotate=[0, round(yaw, 2), 0])

def flat_leaf(n, base, yaw, pitch, L, lobes, c, t, R, roll, top):
    """The same leaf from flat ellipsoids set along its curve: cheap to build."""
    R = R*L; th = round(t*1.45, 5); k = []
    def seg(i, s, z, ln, wd, ang, mul=1.0):
        y = (2*top*L*s-s*s)/(2*R); slope = math.degrees(math.atan((top*L-s)/R))
        k.append(ball(f"p{i}", P(s, y, z), P(ln, th*mul, wd), c, rotate=[0, ang, round(slope, 2)], ))
    for i, (x, z, ln, wd, ang) in enumerate(lobes):
        if i == 0 and wd < .12:   # a long blade: overlapping pieces, narrowing to the tip
            m = 3
            for j in range(m): seg(f"{i}_{j}", L*(j+.7)/(m+.4), 0, L*1.6/(m+.3), wd*L*(.95, .9, .5)[j], 0)
        elif i == 0 and len(lobes) == 3: seg("a", .5*L, 0, L, wd*L, 0)
        elif i == 0 and len(lobes) > 3: seg("a", .5*L, 0, L, wd*L, 0)
        elif i == 0:
            seg("a", .40*L, 0, .80*L, wd*L, 0); seg("b", .72*L, 0, .56*L, wd*L*.58, 0, .85)
        else: seg(i, x*L, z*L, ln*L, wd*L, ang, .92)
    return grp(n, [grp("tip", k, rotate=[roll, 0, pitch])], at=P(*base), rotate=[0, round(yaw, 2), 0])

OVAL = [(.5, 0, 1.0, .58, 0)]
TOMATO = [(.5, 0, 1.0, .46, 0), (.44, .11, .55, .30, -40), (.44, -.11, .55, .30, 40)]
POTATO = [(.5, 0, 1.0, .50, 0)]
BEAN = [(.5, 0, 1.0, .66, 0), (.34, 0, .62, .78, 0)]
GRAPE = [(.55, 0, .9, .52, 0), (.45, .20, .74, .38, -55), (.45, -.20, .74, .38, 55), (.20, .20, .56, .36, -115), (.20, -.20, .56, .36, 115)]
STRAW = [(.5, 0, 1.0, .72, 0)] + [(x, s*z, .32, .17, -s*40) for x, z in ((.42, .32), (.66, .28)) for s in (1, -1)]
PUMP = [(.52, 0, .96, .66, 0), (.40, .24, .70, .50, -62), (.40, -.24, .70, .50, 62), (.20, .14, .46, .38, -130), (.20, -.14, .46, .38, 130)]
LONG = [(.5, 0, 1.0, .085, 0)]


def path(n, pts, r, c, **k):
    """Stem of straight pieces with round joints: far cheaper to draw than a spline or a bent tube."""
    return grp(n, [rod(f"r{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))], **k)


def mound(R, h, seed=1, clods=7):
    r = random.Random(seed)
    k = [lathe("heap", [0, 0, 0], [[R*.96, 0], [R, h*.18], [R*.82, h*.55], [R*.45, h*.9], [.002, h]], SOIL)]
    for i in range(clods):
        q = i*137.5; d = R*r.uniform(.55, .98); s = R*r.uniform(.09, .17)
        k.append(E(f"clod{i}", out(q, d, h*(1-d/R)*.9+s*.12), [s, s*.55, s*.85], [SOIL, SOIL_D][i % 2], rotate=[0, r.uniform(0, 180), 0]))
    return [grp("soil", k+[bx("sole", -2*R, 2*R, -R, 0, -2*R, 2*R, SOIL, mode="sub")])]


def bed(w, h, rows, seed=1):
    """Square bed with furrows and clods on its sides."""
    r = random.Random(seed); H = w/2
    k = [bx("slab", -H, H, 0, h, -H, H, SOIL, round=.012)]
    for i in range(rows):
        z = -H + w*(i+.5)/rows
        k.append(rod(f"ridge{i}", [-H+.05, h-.012, z], [H-.05, h-.012, z], w/rows*.24, SOIL_D, round_=1, blend=.02))
    for i in range(8):
        u = -H + w*((i % 2)+r.uniform(.2, .8))/2; side = i//2
        x, z = [(u, H), (u, -H), (H, u), (-H, u)][side]
        k.append(E(f"clod{i}", [x*.99, h*r.uniform(.3, .7), z*.99], [r.uniform(.05, .1), h*.5, r.uniform(.05, .1)], [SOIL, SOIL_D][i % 2]))
    return [grp("soil", k)]


# ---------------------------------------------------------------- wheat
@piece("wheat_field_patch")
def wheat():
    # bed 1.6 m square, wheat 1.0 m high: 56 stalks with ears
    G, G2, S1 = "#f2cc66", "#fbdf8c", "#ecc264"
    r = random.Random(7); stalks, ears = [], []
    for v, (a, lean, H) in enumerate(((20, .10, .90), (250, .09, .86))):
        top = out(a, lean, H)
        ear = [E("core", [0, .095, 0], [.076, .24, .064], G2), E("side", [.026, .080, 0], [.056, .14, .056], G2, rotate=[0, 0, -20]),
               rod("awn", [.008, .15, 0], [.055, .34, 0], .012, G2, round_=1)]
        stalk = [rod("a", [0, .30, 0], top, .020, S1, round_=1),
                 grp("ear", [grp("turn", ear, rotate=[0, v*75-60, 0])], at=P(*top), rotate=[round(lean*130*-sn(a), 2), 0, round(-lean*130*cs(a), 2)])]
        stalks.append(grp(f"tall{v}", [grp("stalk", stalk)], at=[[-.156, 0, -.156], [.156, 0, .156]][v], repeat=lin(3, 1, 3, .416, 0, .416)))
    # the thick of the field below the ears: one block, split into rows and grooved on its sides
    mass = [bx("block", -.70, .70, .09, .50, -.70, .70, S1),
            grp("rows", [bx("g", -.018, .018, .20, .6, -.8, .8, S1)], mode="sub", repeat=lin(12, 1, 1, .108, 0, 0)),
            grp("sides", [bx("g", .63, .8, .14, .6, -.016, .016, S1, mirror="x")], mode="sub", repeat=lin(1, 1, 12, 0, 0, .108))]
    stalks.append(grp("thick", mass))
    ear = [rod("neck", [0, .46, 0], [0, .60, 0], .018, S1, round_=1), E("ear", [.012, .665, 0], [.064, .19, .056], G2, rotate=[0, 0, -10])]
    stalks.append(grp("heads", [grp("head", ear)], at=[.0, 0, .0], repeat=lin(6, 1, 6, .216, 0, .216)))
    return "A square patch of ripe wheat on tilled soil: golden stalks with bearded ears", \
        [layer("Soil", "soil", bed(1.62, .11, 6, 3)), layer("Straw", "straw", stalks, hollow=True)], NATURE


# ---------------------------------------------------------------- pumpkins
def pumpkin_(n, at, D, yaw, seed):
    O, O2 = "#e8821e", "#d9731a"; R = D/2
    body = [ball("core", [0, R*.74, 0], [D*.72, D*.70, D*.72], O2)]
    for i in range(10):
        q = i*36
        body.append(grp(f"rib{i}", [E("seg", [R*.40, R*.76, 0], [D*.62, D*.76, D*.34], O if i % 2 else "#ee8c25")], rotate=[0, q, 0], blend=.004))
    body.append(E("dimple", [0, R*1.62, 0], [D*.34, D*.20, D*.34], O2, mode="sub", blend=.03))
    stem = [tube("stem", [[0, R*1.32, 0, D*.075], [0, R*1.66, 0, D*.052], [D*.05, R*1.86, 0, D*.040], [D*.11, R*1.90, D*.01, D*.038]], "#7d8a34")]
    return grp(n, body, at=P(*at), rotate=[0, yaw, 0]), grp(n+"_stem", stem, at=P(*at), rotate=[0, yaw, 0])


@piece("pumpkin_patch")
def pumpkins():
    # bed 1.7 m, one pumpkin 55 cm, two of 36 cm, vine with lobed leaves
    G, G2, V = "#5f9a35", "#74ad3e", "#6f8f2f"
    h = .10
    ps, stems = [], []
    for n, at, D, a, s in (("big", [-.14, h-.03, .10], .56, 10, 1), ("back", [.14, h-.02, -.38], .36, 140, 2), ("right", [.44, h-.02, .10], .40, 250, 3)):
        b, st = pumpkin_(n, at, D, a, s); ps.append(b); stems.append(st)
    vines = [bent("vine1", [[-.68, h+.012, .10], [-.50, h+.02, .42], [-.14, h+.015, .55], [.22, h+.02, .46], [.62, h+.015, .42]], .016, V, f=.12),
             bent("vine2", [[-.68, h+.012, .10], [-.56, h+.02, -.32], [-.24, h+.015, -.58], [.30, h+.02, -.62], [.62, h+.015, -.36], [.68, h+.02, .05]], .016, V, f=.12)]
    for i, (x, z) in enumerate(((-.36, .62), (.55, .52), (-.74, -.02))):
        vines.append(tube(f"curl{i}", [[x+.14, h+.012, z-.14, .010], [x, h+.014, z, .010], [x-.04, h+.05, z+.06, .009], [x+.04, h+.075, z+.04, .009], [x+.03, h+.04, z+.01, .008]], V))
    leaves = []
    r = random.Random(12)
    for i, (x, z, a, H, L) in enumerate(((-.60, .16, 190, .13, .26), (-.50, .42, 225, .10, .24), (.10, .50, 280, .14, .27), (.38, .46, 330, .09, .20), (-.60, -.22, 160, .19, .26),
                                          (-.40, -.50, 115, .24, .27), (.00, -.62, 90, .22, .25), (.48, -.52, 50, .17, .26), (.68, -.18, 5, .13, .23), (.68, .24, -15, .08, .20),
                                          (-.30, .50, 255, .08, .18), (-.20, -.56, 130, .12, .19), (.62, .40, -40, .12, .18))):
        base = [x, h+H, z]
        leaves.append(leaf(f"leaf{i}", base, a, r.uniform(-4, 14), L*.85, PUMP, G if i % 2 else G2, .019, R=.95, roll=r.uniform(-8, 8), top=.45))
        vines.append(rod(f"petiole{i}", [x*.92, h, z*.92], [x, h+H-.004, z], .012, V, round_=1))
    return "A pumpkin patch: three ribbed pumpkins on a soil bed with a trailing vine and lobed leaves", \
        [layer("Soil", "soil", bed(1.68, h, 5, 5)), layer("Vegetable", "vegetable", ps, hollow=True, rough=.55), layer("Vegetable_stems", "vegetable", stems), layer("Leaf", "leaf", leaves+vines, rough=.65)], NATURE


# ---------------------------------------------------------------- cabbages
def rosette(n, R, y, t, reach, dia, turn, c, vein):
    """One ring of five broad cupped leaves: a shallow bowl cut to five round lobes, parted by grooves, each with a pale midrib."""
    lobes = [cyl(f"o{i}", [reach*cs(turn+i*72), .05, -reach*sn(turn+i*72)], dia/2, .36, c) for i in range(5)]
    bowl = [ball("skin", [0, y+R, 0], 2*R, c), ball("under", [0, y+R, 0], 2*(R-t), c, mode="sub"), grp("cut", lobes, mode="intersect"),
            grp("parts", [bx("gap", .06, .5, -.1, .6, -.004, .004, c)], mode="seam", blend=.014, rotate=[0, turn+36, 0], repeat=rad(5, 0, "y"))]
    ribs = []
    for i in range(5):
        a = turn+i*72; end = reach+dia*.34
        pts = [out(a, r, y+R-math.sqrt(R*R-r*r)+.007) for r in (.1, end*.65, end)]
        ribs.append(path(f"rib{i}", pts, .0095, vein))
    return [grp(n, bowl), grp(n+"_ribs", ribs)]


def cabbage_(n, at, s, yaw, seed):
    head = [ball("head", [0, .185, 0], [.29, .27, .29], "#bcda88")]
    wraps = []
    for i, c in enumerate(("#a3ca70", "#acd078", "#99c268")):
        a = i*120+20
        wraps.append(grp(f"wrap{i}", [ball("skin", [0, .185, 0], .325, c), ball("under", [0, .185, 0], .275, c, mode="sub"),
                                      cyl("keep", [.20*cs(a), .10, -.20*sn(a)], .185, .40, c, mode="intersect", round=.3, blend=.008)]))
    core = [rod("stalk", [0, 0, 0], [0, .09, 0], .06, "#9cc66c", round_=.6)]
    outer = rosette("low", .50, .025, .032, .19, .27, 0, "#68a45c", "#bcdc9a") + rosette("mid", .27, .04, .030, .12, .19, 36, "#80b86e", "#c6e2a0")
    mk = lambda nm, k: grp(nm, [grp("sz", k, size=s)], at=P(*at), rotate=[0, yaw, 0])
    return mk(n, head+wraps+core), mk(n+"_outer", outer)


@piece("cabbage_patch")
def cabbages():
    # bed 1.6 m, four cabbages about 70 cm across with their outer leaves
    h = .10
    a, b = [], []
    for i, (x, z, s) in enumerate(((0, -.48, 1.28), (-.46, -.02, 1.30), (.48, .01, 1.20), (.01, .45, 1.40))):
        p, q = cabbage_(f"c{i}", [x, h-.035, z], s, i*47+10, 20+i); a.append(p); b.append(q)
    return "A cabbage patch: four round heads cupped in broad veined leaves on a soil bed", \
        [layer("Soil", "soil", bed(1.62, h, 5, 9)), layer("Vegetable", "vegetable", a, rough=.6), layer("Leaf", "leaf", b, rough=.65)], NATURE


# ---------------------------------------------------------------- compound leaves
def compound(n, base, yaw, rise, reach, droop, LL, outline, cols, stem, t, sr, seed, pairs=(.42, .72)):
    """A stalk from base that arches out, leaflets in pairs along it and one at its end."""
    r = random.Random(seed)
    p0 = base; p1 = out(yaw, reach*.55, rise, base); p2 = out(yaw, reach, rise-droop, base)
    def at(s): return [(1-s)**2*p0[j]+2*s*(1-s)*p1[j]+s*s*p2[j] for j in range(3)]
    k = [path("rachis", [at(0), at(.4), at(.7), at(.96)], sr, stem)]
    for i, s in enumerate(pairs):
        for side in (1, -1):
            k.append(leaf(f"l{i}{'ab'[side > 0]}", at(s), yaw+side*(62+r.uniform(-10, 10)), r.uniform(-14, 12), LL*(.85 if i == 0 else .95)*r.uniform(.92, 1.08), outline, cols[(i+(side > 0)) % len(cols)], t, R=1.0, roll=side*r.uniform(5, 22)))
    k.append(leaf("end", at(.96), yaw+r.uniform(-12, 12), -18+r.uniform(-10, 12), LL*1.12, outline, cols[0], t, R=1.0, roll=r.uniform(-14, 14)))
    return grp(n, k)


def calyx(n, at, R, c, t):
    return grp(n, [E(f"sep{i}", [0, 0, 0], [1.95*R, t*1.4, R*.55], c, rotate=[0, i*60+10, 0]) for i in range(3)], at=P(*at))


@piece("tomato_plant")
def tomato():
    # 1.2 m: stake, stem, ten compound leaves of lobed leaflets, six tomatoes
    G = ["#4c8c2e", "#5b9d35"]; S_ = "#679a3a"
    stake = [bx("stake", -.022, .022, 0, 1.20, -.022, .022, "#a8743f", round=.006), bx("tip", -.02, .02, 1.195, 1.215, -.02, .02, "#c79a62", round=.004)]
    stem = [path("stem", [[.07, .03, .02], [.055, .30, .035], [.015, .52, .045], [-.045, .72, .02], [-.015, .92, .035], [.02, 1.10, .03]], .018, S_),
            rod("tie", [-.03, .72, .0], [.02, .72, .025], .014, "#c9b07a", round_=1)]
    leaves = []
    for i, (y, yaw, rise, reach, droop) in enumerate(((.30, 190, .07, .25, .07), (.34, -8, .08, .24, .08), (.56, 155, .10, .28, .07), (.74, 200, .09, .27, .06),
                                                     (.82, -15, .11, .28, .08), (.95, 125, .10, .23, .05), (1.00, 40, .10, .23, .06), (1.07, 240, .09, .18, .04), (1.09, -55, .09, .17, .04))):
        base = [(.05 if y < .5 else -.02), y, .03]
        leaves.append(compound(f"leaf{i}", base, yaw, rise, reach, droop, .17, TOMATO, G, S_, .024, .011, 30+i, pairs=(.55,)))
    fruit, cal = [], []
    for i, (x, y, z, R) in enumerate(((-.115, .66, .10, .068), (.125, .78, .07, .062), (-.045, .50, .145, .070), (.130, .46, .10, .064), (.060, .59, .075, .044), (-.13, .46, -.06, .056))):
        R *= 1.14
        fruit.append(grp(f"tom{i}", [ball("body", [x, y, z], [2.05*R, 1.85*R, 2.05*R], "#d8301f"), ball("dimple", [x, y+R*1.0, z], [R*.7, R*.36, R*.7], "#d8301f", mode="sub", blend=.012)]))
        cal.append(calyx(f"cal{i}", [x, y+R*.84, z], R*.85, "#3f7a26", .016))
        stem.append(path(f"stalk{i}", [[x, y+R*.8, z], [x*.75, y+R+.05, z*.8], [(.05 if y < .5 else -.02), y+R+.045, .035]], .0075, S_))
    return "A tomato plant tied to its stake: lobed leaves and red tomatoes, on a soil mound", \
        [layer("Soil", "soil", mound(.26, .075, 2)), layer("Wood", "lumber", stake), layer("Leaf", "leaf", stem+leaves+cal, rough=.65), layer("Vegetable", "vegetable", fruit, rough=.25)], NATURE


# ---------------------------------------------------------------- potato
@piece("potato_plant")
def potato():
    # bush 70 cm high over a soil mound with its potatoes showing
    G = ["#589a32", "#68a93a"]; S_ = "#74a03c"
    stems, leaves = [], []
    for i, (x, z, H) in enumerate(((0, 0, .60), (-.14, .02, .48), (.14, -.01, .51))):
        stems.append(bent(f"stem{i}", [[x*.2, .04, z*.2], [x*.55, H*.55, z*.55], [x, H, z]], .014, S_, f=.08))
        leaves.append(compound(f"crown{i}", [x, H-.01, z], i*83+40, .07, .14, .02, .20, POTATO, G, S_, .024, .010, 60+i, pairs=(.5,)))
    for i, (y, yaw, reach) in enumerate(((.24, 185, .30), (.27, -5, .31), (.31, 62, .25), (.33, 118, .28), (.24, -100, .25), (.45, 205, .24))):
        leaves.append(compound(f"leaf{i}", [0, y, 0], yaw, .11, reach, .07, .20, POTATO, G, S_, .022, .010, 70+i, pairs=(.55,)))
    pots = []
    for i, (x, z, y, a, s) in enumerate(((-.14, .17, .065, 30, 1.0), (.02, .24, .048, -55, 1.05), (.17, .16, .062, 70, 1.0), (.25, .02, .050, 15, .85), (-.25, .05, .048, -30, .8), (-.02, .13, .095, 80, .75), (.10, -.21, .052, 0, .8))):
        pots.append(grp(f"pot{i}", [E("body", [0, 0, 0], [.135*s, .095*s, .10*s], "#d9a862"), E("end", [.028*s, .006*s, 0], [.09*s, .085*s, .085*s], "#d9a862", blend=.025),
                                    E("eye", [-.02, .047*s, .012], [.016, .010, .012], "#b8884a", mode="sub", blend=.004)], at=P(x, y, z), rotate=[0, a, 0]))
    for g in pots: g["at"] = P(g["at"][0]*1.04, g["at"][1]+.012, g["at"][2]*1.04); g["children"] = [E("body", [0, 0, 0], [.175*s_ for s_ in (1, .70, .74)], "#d9a862"), g["children"][1], g["children"][2]]
    return "A potato plant in a mound of soil with its potatoes showing", \
        [layer("Soil", "soil", mound(.36, .09, 4, 7)), layer("Leaf", "leaf", stems+leaves, rough=.7), layer("Vegetable", "vegetable", pots, rough=.6)], NATURE


# ---------------------------------------------------------------- strawberry
@piece("strawberry_plant")
def strawberry():
    # 45 cm across, 27 cm high: three-part toothed leaves, five berries in front, white flowers
    G = ["#46882c", "#56982f", "#3f7c29"]; S_ = "#6d9a38"
    leaves = []
    def trefoil(n, x, y, z, yaw, s, pitch):
        base = [x, y*.86, z]
        y *= .86
        k = [leaf(f"{n}{j}", base, yaw+a, pitch+(4 if j else -4), .125*s*(1 if j == 0 else .9), STRAW, G[(j+int(s*10)) % 3], .0095, R=1.1, roll=j and (10 if a > 0 else -10)) for j, a in enumerate((0, 78, -78))]
        k.append(path(n+"stalk", [[x*.15, .03, z*.15], [x*.6, y*.85, z*.6], [x, y, z]], .0050, S_))
        leaves.extend(k)
    for i, (x, y, z, a, s, p) in enumerate(((-.085, .20, .00, 170, 1.05, 14), (.085, .19, -.01, 5, 1.05, 14), (.00, .25, -.04, 90, 1.0, 22), (-.04, .15, .06, 225, .95, 22), (.06, .14, .055, -55, .95, 22),
                                             (-.08, .12, -.09, 130, 1.0, 10), (.09, .12, -.08, 45, 1.0, 10), (.00, .16, -.11, 90, 1.0, 16), (-.02, .22, .01, 260, .85, 30))):
        trefoil(f"t{i}", x, y, z, a, s, p)
    berries, cal = [], []
    for i, (x, y, z, tz, tx, s) in enumerate(((-.17, .062, .09, -30, -22, 1.0), (-.09, .056, .17, -12, -30, 1.05), (.075, .056, .17, 14, -30, 1.05), (.165, .060, .095, 30, -20, .95), (.205, .048, .02, 40, 0, .75), (-.015, .052, .14, 4, -26, .7))):
        R = .030*s
        berries.append(grp(f"berry{i}", [lathe("fruit", [0, 0, 0], [[.001, -R*1.55], [R*.55, -R*1.15], [R*.95, -R*.25], [R, R*.35], [R*.7, R*.78], [.001, R*.92]], "#d92a22" if i < 5 else "#e0442c")], at=P(x, y, z), rotate=[tx, 0, tz]))
        top = [x-R*.92*sn(tz), y+R*.82, z+R*.9*sn(tx)]
        cal.append(calyx(f"cal{i}", top, R*1.05, "#4f8a2a", .006))
        cal.append(path(f"bstalk{i}", [top, [x*.7, y+.09, z*.75], [x*.2, .05, z*.2]], .0056, S_))
    fl, eye = [], []
    for i, (x, y, z) in enumerate(((.045, .235, .075), (.135, .185, .07), (-.075, .205, .085), (-.19, .14, .035), (.05, .31, -.03))):
        petals = [E(f"p{j}", [.017*cs(j*72), 0, -.017*sn(j*72)], [.028, .0075, .023], "#f7f5ee", rotate=[0, j*72, 9]) for j in range(5)]
        fl.append(grp(f"flower{i}", petals, at=P(x, y, z), rotate=[36, 0, -x*90]))
        eye.append(grp(f"eye{i}", [E("e", [0, .004, 0], [.017, .012, .017], "#eec22c")], at=P(x, y, z), rotate=[36, 0, -x*90]))
        cal.append(path(f"fstalk{i}", [[x, y-.003, z-.002], [x*.6, y*.7, z*.5], [x*.15, .04, z*.1]], .0056, S_))
    return "A strawberry plant with toothed three-part leaves, red berries and white flowers on a soil mound", \
        [layer("Soil", "soil", mound(.235, .045, 6, 7)), layer("Leaf", "leaf", leaves+cal, rough=.65), layer("Fruit", "fruit", berries, rough=.3), layer("Flower", "flower", fl+eye, rough=.7)], NATURE


# ---------------------------------------------------------------- grape vine
def bunch(n, x, y, z, s, seed):
    r = random.Random(seed); k = [lathe("core", [0, 0, 0], [[.006, -.20*s], [.035*s, -.13*s], [.048*s, -.05*s], [.02*s, .0]], "#4d2a63")]
    i = 0
    for y_, rad_, m in ((-.025, .048, 6), (-.070, .052, 6), (-.115, .036, 4), (-.155, .018, 3), (-.190, .004, 1)):
        for j in range(m):
            a = j*360/m + i*23
            k.append(ball(f"g{i}_{j}", P(rad_*s*cs(a), y_*s+r.uniform(-.005, .005), rad_*s*sn(a)), round(.048*s, 4), ["#6a3d8a", "#77479a", "#5c3479"][(i+j) % 3]))
        i += 1
    return grp(n, k, at=P(x, y, z))


@piece("grape_vine")
def grape():
    # vine 1.3 m on a post-and-wire trellis 1.7 m wide
    W, BK, BK2 = "#a07c58", "#6e4a32", "#815a3d"
    post = [bx("post", .77, .85, 0, 1.22, -.12, -.04, W, round=.015, mirror="x"), rod("wire", [-.81, .98, -.08], [.81, .98, -.08], .0095, "#8d9195")]
    trunk = [path("a", [[-.02, 0, .0], [.04, .18, .025], [-.025, .36, .0], [.025, .52, .02], [0, .72, -.01]], .034, BK),
             path("b", [[.035, 0, -.02], [-.03, .20, -.025], [.035, .34, .02], [-.02, .52, -.02], [0, .70, -.01]], .027, BK2),
             path("armL", [[0, .66, -.01], [-.16, .80, .0], [-.36, .96, -.06], [-.68, .98, -.08]], .024, BK),
             path("armR", [[0, .66, -.01], [.15, .84, .0], [.36, .97, -.06], [.68, .99, -.08]], .024, BK),
             path("up", [[0, .70, -.01], [-.04, .95, -.04], [.04, 1.18, -.05]], .017, BK2)]
    leaves = []
    r = random.Random(8)
    for i, (x, y, z, a) in enumerate(((-.66, 1.02, .0, 160), (-.55, 1.15, -.03, 100), (-.45, .98, .03, 225), (-.34, 1.17, .02, 120), (-.20, 1.08, .06, 250), (-.30, .92, -.10, 200),
                                      (-.08, 1.22, -.02, 80), (.10, 1.20, .02, 40), (.22, 1.06, .07, 295), (.36, 1.20, -.03, 60), (.52, 1.12, .01, 80), (.66, 1.02, .02, 15),
                                      (.58, .90, .0, -40), (-.62, .84, -.02, 210), (.26, .92, -.10, -25), (-.12, .96, .09, 265), (.05, 1.04, -.12, 110), (-.46, 1.10, -.12, 140), (.46, 1.02, -.12, 30), (.08, .92, .08, -80))):
        L = .215*r.uniform(.9, 1.1)
        base = [x, y+.03, z]
        g = leaf(f"leaf{i}", [0, 0, 0], a, r.uniform(-18, 4), L, GRAPE, ["#6ca832", "#7cb83a", "#5d9a2c"][i % 3], .023, R=1.8)
        leaves.append(grp(f"hang{i}", [g], at=P(*base), rotate=[38 if z > -.08 else 8, 0, r.uniform(-12, 12)]))
        trunk.append(rod(f"pet{i}", [x*.93, min(.98, y-.03), -.05], base, .011, "#8a8a3a", round_=1))
    for i, (x, y, z) in enumerate(((-.63, .76, .05), (.66, 1.20, -.02), (.0, 1.30, -.04))):
        trunk.append(tube(f"tendril{i}", [[x*.9, y-.09 if y > 1 else y+.1, z-.03, .010], [x, y, z, .009], [x+.06, y+.04, z, .0088], [x+.07, y-.02, z, .0088], [x+.03, y-.01, z, .0085]], "#7ea036"))
    grapes = [bunch("b1", -.34, .86, .08, 1.35, 1), bunch("b2", .36, .92, .08, 1.30, 2)]
    for i, (x, y, z) in enumerate(((-.34, .86, .08), (.36, .92, .08))):
        trunk.append(rod(f"gst{i}", [x, y-.02, z], [x*.95, y+.09, -.02], .012, "#8a8a3a", round_=1))
    return "A grape vine with a twisted trunk, trained on posts and a wire, with lobed leaves and two bunches", \
        [layer("Soil", "soil", mound(.30, .065, 8)), layer("Wood", "lumber", post[:1]), layer("Steel", "steel", post[1:]), layer("Bark", "bark", trunk, rough=.85), layer("Leaf", "leaf", leaves, rough=.65), layer("Fruit", "fruit", grapes, rough=.35)], NATURE


# ---------------------------------------------------------------- beans
@piece("bean_stalk")
def beans():
    # pole 1.6 m, two stems twining round it, three-part leaves and pods
    S1, S2 = "#5d8f2c", "#72a536"
    pole = [rod("pole", [0, 0, 0], [0, 1.64, 0], .022, "#a8804e", round_=.3)]
    stems = []
    def helix(ph, rr, turns, y1):
        return [[rr*cs(ph+turns*360*i/18), .04+(y1-.04)*i/18, rr*sn(ph+turns*360*i/18)] for i in range(19)]
    stems += [path("vine_a", helix(0, .045, 2.0, 1.62), .0125, S1), path("vine_b", helix(180, .060, 1.75, 1.45), .012, S2)]
    stems.append(tube("tip", [[.04, 1.6, 0, .011], [.10, 1.70, .02, .0095], [.17, 1.68, .02, .009], [.17, 1.63, .02, .0085]], S2))
    leaves = []
    def tri(i, y, yaw, reach, s):
        base = out(yaw, reach, y)
        stems.append(path(f"pet{i}", [out(yaw, .04, y-.07), out(yaw, reach*.6, y+.02), base], .0088, S2))
        for j, a in enumerate((0, 82, -82)):
            leaves.append(leaf(f"t{i}_{j}", base, yaw+a, -16 if j == 0 else -6, .185*s*(1 if j == 0 else .85), BEAN, ["#5c9a30", "#6cab38"][(i+j) % 2], .022, R=1.0, roll=0 if j == 0 else (14 if a > 0 else -14)))
    for i, (y, yaw, reach, s) in enumerate(((.42, 200, .17, 1.15), (.56, -20, .15, .95), (.84, 160, .18, 1.1), (.92, 15, .18, 1.15), (1.16, 215, .16, 1.0), (1.22, -40, .15, .95),
                                            (1.40, 140, .15, 1.0), (1.50, 25, .14, 1.0), (1.64, 190, .09, .75), (.70, 80, .13, .8))):
        tri(i, y, yaw, reach, s)
        for_ = None
    pods = []
    for i, (x, y, z, l, b) in enumerate(((-.085, 1.06, .06, .27, -.04), (-.14, .88, .05, .24, .03), (.085, .80, .07, .28, .035), (.13, 1.10, .04, .23, .03), (.05, .56, .085, .24, -.03))):
        pods.append(tube(f"pod{i}", [[x, y, z, .008], [x+b*.5, y-l*.25, z+.008, .017], [x+b*.8, y-l*.65, z+.01, .0175], [x+b*.4, y-l, z+.006, .005]], ["#7fb53c", "#6da534"][i % 2]))
        for j, s in enumerate((.3, .5, .7)):
            pods.append(E(f"seed{i}_{j}", [x+b*(.55 if j == 0 else .75), y-l*s, z+.018], [.030, .044, .022], ["#7fb53c", "#6da534"][i % 2], blend=.008))
        stems.append(path(f"ps{i}", [[x, y-.005, z], [x*.6, y+.04, z*.7], [x*.2, y+.02, z*.3]], .0085, S1))
    return "A bean stalk twining up its pole, with three-part leaves and hanging pods", \
        [layer("Soil", "soil", mound(.25, .065, 10)), layer("Wood", "lumber", pole), layer("Leaf", "leaf", stems+leaves, rough=.65), layer("Vegetable", "vegetable", pods, rough=.45)], NATURE


def blade(n, base, yaw, pitch, L, R, r, c, wide=0, m=4, top=.52):
    """Long arching blade: a spine of round rods, so that no tip breaks up, with flat ellipsoids over it where it is broad."""
    R = R*L
    def at(u):
        x = u*L; y = (2*top*L*x-x*x)/(2*R)
        px, py = x*cs(pitch)-y*sn(pitch), x*sn(pitch)+y*cs(pitch)
        return [base[0]+px*cs(yaw), base[1]+py, base[2]-px*sn(yaw)]
    k = []
    for j in range(m):
        a, b = at(j/m), at((j+1)/m)
        if wide and j < m-1:
            run = math.hypot(b[0]-a[0], b[2]-a[2]); w = wide*(.7, 1.0, .85, .62, .45)[j]
            flat = box("flat", [0, 0, 0], P(math.dist(a, b)+.025, r*2.1, w), c, round=.9, rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], run)), 2)])
            k.append(grp(f"f{j}", [flat], at=P(*[(a[i]+b[i])/2 for i in range(3)]), rotate=[0, round(yaw, 2), 0]))
        else: k.append(rod(f"r{j}", a, b, r*(1.0, 1.0, 1.0, .95, .95)[j], c, round_=1))
    return grp(n, k)


# ---------------------------------------------------------------- sugar cane
@piece("sugar_cane")
def cane():
    # five jointed canes about 1.4 m to the crown, long blades to 2.1 m
    cols = ["#c7ac6a", "#8f5575", "#bda25e", "#9a6079", "#c2b069"]
    canes, joints, leaves = [], [], []
    r = random.Random(15)
    for k, (x, z, tx, tz, H) in enumerate(((-.10, .03, -.36, .06, 1.20), (-.03, -.07, -.09, -.16, 1.42), (.02, .08, .02, .12, 1.30), (.09, -.02, .24, -.04, 1.40), (.13, .07, .40, .10, 1.10))):
        p0, p1 = [x, .02, z], [tx, H, tz]
        def at(s): return [p0[j]+(p1[j]-p0[j])*s for j in range(3)]
        n = 6
        for i in range(n):
            canes.append(rod(f"c{k}_{i}", at(i/n), at((i+1)/n), .034-.0014*i, cols[(k+i*(1 if k % 2 else 2)) % 5], round_=.15))
            joints.append(rod(f"j{k}_{i}", at((i+1)/n-.012), at((i+1)/n+.008), .040-.0014*i, "#d9cc94", round_=.4))
        d = [(p1[j]-p0[j]) for j in range(3)]; l = math.dist(p0, p1)
        leaves.append(rod(f"spear{k}", p1, [p1[j]+d[j]/l*.22 for j in range(3)], .022, "#86a93e", round_=1))
        for i in range(2, 6):
            a = k*67 + i*61 + r.uniform(-15, 15)
            s = (.80, .88, .94, .98, 1.0, 1.0)[i]
            leaves.append(blade(f"blade{k}_{i}", at(s), a, 68-i % 3*9+r.uniform(-5, 5), r.uniform(.78, .98), .50, .0145, ["#5f9133", "#74a83a", "#86b344"][i % 3], wide=.078, m=5, top=.46))
    return "A stand of sugar cane: five jointed canes with long arching leaves on a soil mound", \
        [layer("Soil", "soil", mound(.36, .09, 12, 7)), layer("Bamboo_canes", "bamboo", canes+joints, rough=.45), layer("Leaf", "leaf", leaves, rough=.6)], NATURE


# ---------------------------------------------------------------- rice
@piece("rice_plant")
def rice():
    # clump 1.0 m: many upright blades, seven drooping ears; flooded field left empty, water is a socket
    blades, ears, stems = [], [], []
    r = random.Random(21)
    for i in range(26):
        a = i*137.5; d = .02+.085*math.sqrt(i/26)
        steep = 87-22*math.sqrt(i/26)+r.uniform(-4, 4)
        L = r.uniform(.55, .85) if i % 4 else r.uniform(.38, .5)
        blades.append(blade(f"blade{i}", out(a, d, .02), a, steep, L, 1.0 if i % 3 else .8, .0092, ["#6f9a30", "#84ab38", "#98b640", "#5f8a2c"][i % 4], top=.55))
    G, G2 = "#d9ae45", "#ecc766"
    for k, (yaw, H, reach) in enumerate(((182, .74, .32), (-4, .72, .34), (95, .98, .14), (38, .90, .26), (215, .62, .30), (-40, .58, .28))):
        p0 = out(yaw, .03, .03); p1 = out(yaw, reach*.3, H*.82); p2 = out(yaw, reach*.68, H); p3 = out(yaw, reach, H-.06)
        stems.append(path(f"stem{k}", [p0, p1, p2, p3], .0085, "#a8ae42"))
        p4 = out(yaw, reach*1.16, H-.23)
        def at(s): return [(1-s)**2*p2[j]+2*s*(1-s)*(p3[j]+(p3[j]-p2[j])*.35*(j != 1)+(.04 if j == 1 else 0))+s*s*p4[j] for j in range(3)]
        ears.append(path(f"spine{k}", [at(i/3) for i in range(4)], .0085, "#c2a640"))
        for i in range(8):
            s = (i+1)/8.5; q = at(s); side = 1 if i % 2 else -1
            off = out(yaw+90, side*.017, 0)
            ears.append(E(f"grain{k}_{i}", [q[0]+off[0], q[1]-.012, q[2]+off[2]], [.034, .066, .031], G2 if i % 3 else G, rotate=[side*20*cs(yaw), 0, side*20*sn(yaw)]))
    return "A clump of rice with upright blades and heavy drooping ears of grain", \
        [layer("Soil", "soil", mound(.27, .045, 14)), layer("Leaf", "leaf", blades+stems, rough=.6), layer("Straw_ears", "straw", ears, rough=.55)], \
        {**NATURE, "sockets": {"water": {"for": "water", "at": [0, .03, 0], "size": .75}}}


# ---------------------------------------------------------------- feeding trough
@piece("feeding_trough")
def feeding():
    # 1.3 m long, 58 cm high: a V of planks between two splayed leg frames, empty
    W, W2, D = "#bd8e5c", "#a87a4a", "#8d643c"
    y0, y1 = .27, .54
    def prism(n, grow, x, c, top, **k):
        return poly(n, [(-.13-grow, y0-grow), (.13+grow, y0-grow), (.245+grow, top), (-.245-grow, top)], -x, x, c, **k)
    def turned(n, q, **k): return grp(n, [q], rotate=[0, 90, 0], **k)
    body = [turned("outer", prism("o", 0, .60, W, y1)), turned("inner", prism("i", -.030, .565, D, y1+.1), mode="sub"),
            grp("boards", [bx("line", -.7, .7, y, y+.006, -.4, .4, W, blend=.006) for y in (.355, .445)], mode="seam", blend=.006)]
    ang = math.degrees(math.atan2(.115, y1-y0))
    frame = []
    for i, s in enumerate((1, -1)):
        frame.append(rod(f"leg{i}", [.0, .03, s*.265], [0, y1-.01, s*.115], .001, W2))
    legs = []
    for s in (1, -1):
        legs.append(box(f"leg{s}", P(0, .295, s*.215), [.075, .60, .065], W2, rotate=[-s*13, 0, 0], round=.008))
    end = [grp("legs", legs+[bx("foot", -.06, .06, -.2, 0, -.4, .4, W2, mode="sub"), bx("head", -.06, .06, .575, .8, -.4, .4, W2, mode="sub")]),
           bx("tie", -.028, .028, .235, .285, -.25, .25, D, round=.006)]
    ends = [grp(f"end{i}", end, at=[x, 0, 0]) for i, x in enumerate((-.585, .585))]
    rim = [bx("rim", -.62, .62, y1-.012, y1+.022, .215, .262, W2, round=.008, mirror="z"), bx("cap", .575, .625, y1-.012, y1+.022, -.262, .262, W2, round=.008, mirror="x"),
           rod("rail", [-.585, .245, 0], [.585, .245, 0], .028, D, round_=.3)]
    pegs = [cyl("peg", [.63, .46, .175], .014, .022, "#5a5e62", axis="x", round=.3, mirror="xz")]
    return "A wooden feeding trough: a long V of planks held between splayed leg frames, empty", \
        [layer("Wood", "lumber", body+ends+rim), layer("Iron", "iron", pegs)], NATURE


# ---------------------------------------------------------------- milk can
@piece("milk_can")
def can():
    # 60 cm high, 33 cm across, galvanised sheet, lid lifts off
    C, D = "#aab2b8", "#8e979e"
    body = shell("body", [[.150, 0], [.162, .012], [.160, .045], [.160, .345], [.150, .385], [.112, .435], [.104, .455], [.104, .512], [.114, .522]], .010, C, floor=.02, inside=D)
    beads = [torus("base", [0, .048, 0], .160, .008, D), torus("waist", [0, .335, 0], .160, .007, D), torus("neck", [0, .448, 0], .106, .007, D), torus("foot", [0, .011, 0], .157, .009, D), torus("mouth", [0, .515, 0], .108, .007, C)]
    grips = []
    for s in (1, -1):
        grips.append(bent(f"grip{s}", [[s*.140, .405, 0], [s*.205, .425, 0], [s*.205, .49, 0], [s*.110, .485, 0]], .0105, C, f=.035))
    lid = [lathe("lid", [0, 0, 0], [[.098, .495], [.098, .520], [.128, .524], [.128, .545], [.105, .560], [.05, .570], [.002, .573]], C),
           bent("handle", [[-.050, .562, 0], [-.046, .603, 0], [.046, .603, 0], [.050, .562, 0]], .0095, D, f=.02)]
    return "A galvanised milk can with two side grips and a lift-off lid", \
        [layer("Steel", "steel", [body]+beads+grips, rough=.42, metal=.6, hollow=True), layer("Steel_lid", "steel", lid, rough=.42, metal=.6, hollow=True)], \
        {**NATURE, "parts": {"lid": part(["Steel_lid"], "loose", [0, .52, 0])}, "sockets": {"milk": {"for": "milk", "at": [0, .40, 0], "size": .22}}}


# ---------------------------------------------------------------- milk churn
@piece("milk_churn")
def churn():
    # wooden barrel churn 62 cm to the lid, 40 cm across, iron hoops, crank and a carrying bail
    W, D, I = "#a5713f", "#7a4f2a", "#5d6166"
    prof = [[.170, 0], [.198, .11], [.207, .23], [.200, .35], [.172, .45], [.140, .50], [.134, .60]]
    body = [shell("barrel", prof, .022, W, floor=.035, inside=D),
            grp("staves", [bx("line", .12, .26, -.05, .56, -.002, .002, W)], mode="seam", blend=.006, repeat=rad(18, 0, "y"))]
    hoops = [torus("h1", [0, .040, 0], .180, .013, I), torus("h2", [0, .135, 0], .202, .011, I), torus("h3", [0, .395, 0], .191, .012, I), ring("band", .515, .575, .146, .130, I)]
    rivets = [cyl("rivet", [.147, .545, 0], .009, .012, "#8b9095", axis="x", round=.4, repeat=rad(8, 0, "y"))]
    lid = [lathe("lid", [0, 0, 0], [[.118, .580], [.118, .600], [.150, .603], [.150, .628], [.140, .636]], W), torus("edge", [0, .632, 0], .125, .009, D),
           cyl("boss", [0, .645, 0], .042, .024, I, round=.2)]
    crank = [rod("shaft", [0, .64, 0], [0, .765, 0], .014, I), rod("arm", [-.012, .757, 0], [.155, .757, 0], .013, I, round_=.6), rod("pin", [.150, .75, 0], [.150, .80, 0], .011, I)]
    knob = [lathe("knob", [.150, 0, 0], [[.014, .790], [.024, .805], [.020, .830], [.030, .855], [.022, .880], [.002, .888]], D)]
    ears = [cyl("ear", [.152, .545, 0], .022, .02, I, axis="x", round=.3, mirror="x")]
    bail = [bent("bail", [[-.160, .545, 0], [-.235, .50, .03], [-.215, .25, .235], [.0, .215, .245]], .0095, I, f=.05),
            bent("bail2", [[.160, .545, 0], [.235, .50, .03], [.215, .25, .235], [.0, .215, .245]], .0095, I, f=.05)]
    grip = [rod("grip", [-.10, .215, .245], [.10, .215, .245], .030, W, round_=.35), rod("cap", [.092, .215, .245], [.108, .215, .245], .022, I, round_=.3, mirror="x")]
    return "A wooden barrel churn with iron hoops, a crank on its lid and a carrying bail with a wooden grip", \
        [layer("Wood", "lumber", body+grip[:1], hollow=True), layer("Iron", "iron", hoops+rivets+ears+bail+grip[1:]), layer("Wood_lid", "lumber", lid), layer("Iron_crank", "iron", crank), layer("Wood_knob", "lumber", knob)], \
        {**NATURE, "parts": {"lid": part(["Wood_lid"], "loose", [0, .60, 0]), "crank": part(["Iron_crank", "Wood_knob"], "spin", [0, .757, 0], [0, 1, 0], on="lid")}, "sockets": {"milk": {"for": "milk", "at": [0, .42, 0], "size": .26}}}


# ---------------------------------------------------------------- egg basket
@piece("egg_basket")
def eggs():
    # wicker basket 34 cm across, 36 cm to the top of the handle, open lattice below, eggs heaped in it
    W, W2, D = "#b57c42", "#c99454", "#94602f"
    floor = [cyl("floor", [0, .012, 0], .105, .024, D, round=.25), torus("foot", [0, .016, 0], .108, .012, W)]
    bands = [torus("mid", [0, .105, 0], .151, .0075, W2), torus("low", [0, .130, 0], .159, .008, W), torus("top", [0, .150, 0], .166, .012, W2), torus("rim", [0, .169, 0], .170, .0125, W)]
    lattice = []
    n = 16
    def rr(y): return .110+(y-.016)/(.165-.016)*.058
    for i in range(n):
        for s in (1, -1):
            a = i*360/n
            pts = [[rr(y)*cs(a+s*44*(y-.016)/.14), y, rr(y)*sn(a+s*44*(y-.016)/.14)] for y in (.016, .062, .108)]
            lattice += [rod(f"w{i}{s}{j}", pts[j], pts[j+1], .0046, W if s > 0 else D, round_=1) for j in range(2)]
    upper = [rod("stake", [.155, .10, 0], [.170, .17, 0], .0075, D, round_=1, repeat=rad(24, 0, "y"))]
    handle = []
    def arc(z, ph):
        pts = []
        for i in range(25):
            t = math.radians(180*i/24); wob = .009*math.sin(i*1.35+ph)
            pts.append([.170*math.cos(t), .165+.185*math.sin(t), .008*math.cos(i*1.35+ph)+wob*.1])
        return pts
    handle += [bent("twist_a", arc(0, 0), .0105, W2, f=.01, seg=1), bent("twist_b", arc(0, math.pi), .0105, D, f=.01, seg=1),
               cyl("knot", [.170, .172, 0], .020, .040, W2, round=.3, mirror="x")]
    egg = []
    r = random.Random(5)
    spots = [(0, .058, 0)] + [(.082*cs(a), .058, .082*sn(a)) for a in range(0, 360, 60)]
    spots += [(.052*cs(a), .100, .052*sn(a)) for a in range(30, 390, 72)] + [(.118*cs(a), .103, .118*sn(a)) for a in range(0, 360, 40)]
    spots += [(.104*cs(a), .150, .104*sn(a)) for a in range(12, 372, 45)] + [(.040*cs(a), .155, .040*sn(a)) for a in range(50, 410, 90)]
    spots += [(.038*cs(a), .192, .038*sn(a)) for a in range(20, 380, 120)]
    for i, (x, y, z) in enumerate(spots):
        egg.append(grp(f"egg{i}", [E("fat", [0, -.004, 0], [.058, .058, .058], ["#e8bc92", "#efc9a3", "#ddab80"][i % 3]), E("point", [0, .009, 0], [.046, .060, .046], ["#e8bc92", "#efc9a3", "#ddab80"][i % 3], blend=.012)],
                        at=P(x, y, z), rotate=[r.uniform(-35, 35), 0, r.uniform(-35, 35)]))
    return "A wicker basket of brown eggs with an open woven side and a twisted handle", \
        [layer("Wicker", "wicker", floor+bands+lattice+upper+handle, rough=.6), layer("Shell", "shell", egg, rough=.45)], {"mount": "surface", "setting": ["farm", "kitchen"]}


# ---------------------------------------------------------------- chicken feeder
@piece("chicken_feeder")
def feeder():
    # galvanised hopper feeder: tray 46 cm, 46 cm to the ring, empty
    C, D, L_ = "#aab3b8", "#8a949b", "#bfc7cb"
    tray = [shell("tray", [[.205, 0], [.215, .008], [.230, .068]], .010, C, floor=.014, inside=D), torus("lip", [0, .068, 0], .227, .009, L_), torus("base", [0, .010, 0], .211, .008, D)]
    spokes = [rod("spoke", [.130, .060, 0], [.224, .066, 0], .0065, L_, round_=1, repeat=rad(14, 0, "y")), torus("guard", [0, .060, 0], .160, .0065, L_)]
    hopper = [lathe("skirt", [0, 0, 0], [[.140, .012], [.140, .050], [.128, .070], [.126, .085]], C),
              lathe("drum", [0, 0, 0], [[.130, .080], [.112, .300], [.112, .318]], C), torus("seam1", [0, .085, 0], .130, .008, D), torus("seam2", [0, .262, 0], .116, .006, D), torus("seam3", [0, .312, 0], .113, .007, D),
              grp("openings", [bx("gap", .10, .17, .018, .048, -.026, .026, "#4d5358")], mode="sub", repeat=rad(7, 0, "y"))]
    lid = [lathe("lid", [0, 0, 0], [[.122, .314], [.122, .336], [.085, .358], [.035, .388], [.030, .400], [.002, .404]], C), torus("edge", [0, .320, 0], .121, .0065, L_)]
    hang = [torus("ring", [0, .437, 0], .033, .0068, D, axis="z"), cyl("eye", [0, .402, 0], .015, .016, D, round=.3)]
    return "A galvanised chicken feeder: a hopper with a domed lid and hanging ring over a round tray", \
        [layer("Steel", "steel", tray+spokes+hopper, rough=.45, metal=.6, hollow=True), layer("Steel_lid", "steel", lid+hang, rough=.45, metal=.6, hollow=True)], \
        {**NATURE, "parts": {"lid": part(["Steel_lid"], "loose", [0, .33, 0])}}


# ---------------------------------------------------------------- water trough
@piece("water_trough")
def water():
    # weathered hollowed log 1.4 m on two blocks, a tap on a post at one end, empty
    W, D, E_ = "#9c8d76", "#776a57", "#ab9d85"
    top = .50
    def log(n, r, x0, x1, c, **k):
        return grp(n, [rod("log", [x0, .42, 0], [x1, .42, 0], r, c, round_=.10), bx("flat", -1, 1, top, 1, -1, 1, c, mode="sub"), bx("sole", -1, 1, -1, .165, -1, 1, c, mode="sub")], **k)
    body = [log("outer", .285, -.68, .68, W), grp("hollow", [rod("h", [-.585, .45, 0], [.585, .45, 0], .205, D, round_=.25), bx("cap", -1, 1, top+.1, 1, -1, 1, D, mode="sub")], mode="sub"),
            grp("cracks", [bx("c1", -.60, .30, .345, .351, -.4, .4, D), bx("c2", -.18, .70, .268, .274, -.4, .4, D), bx("c3", -.70, -.30, .425, .430, -.4, .4, D)], mode="seam", blend=.008)]
    rim = [bx("rim", -.685, .685, top-.012, top+.035, .195, .265, E_, round=.01, mirror="z"), bx("rimend", .60, .685, top-.012, top+.033, -.265, .265, E_, round=.01, mirror="x")]
    blocks = [bx("block", .34, .50, 0, .18, -.30, .30, D, round=.015, mirror="x"), bx("chock", .34, .50, .15, .24, .17, .27, W, round=.012, mirror="xz")]
    post = [bx("post", .685, .765, .24, .76, -.045, .045, W, round=.012), bx("cap", .672, .778, .755, .785, -.056, .056, E_, round=.008), bx("cleat", .66, .70, .33, .39, -.05, .05, D, round=.006)]
    tap = [bent("pipe", [[.70, .665, 0], [.555, .665, 0], [.555, .600, 0]], .022, "#6d737a", f=.04), rod("mouth", [.555, .590, 0], [.555, .612, 0], .028, "#6d737a", round_=.3),
           rod("valve", [.61, .665, 0], [.61, .715, 0], .010, "#6d737a"), rod("wheel", [.61, .715, -.038], [.61, .715, .038], .011, "#8d9398", round_=1)]
    pegs = [cyl("peg", [.645, top+.036, .23], .014, .012, "#4f545a", round=.3, mirror="xz")]
    return "A water trough hollowed from a weathered log on two blocks, with a tap on a post, empty", \
        [layer("Wood", "lumber", body+rim+blocks+post, rough=.85), layer("Iron", "iron", tap+pegs)], {**NATURE, "sockets": {"water": {"for": "water", "at": [0, .46, 0], "size": .40}}}


# ---------------------------------------------------------------- food repairs
DISH = {"mount": "surface", "setting": ["kitchen"]}
def plate(R, c="#e6e0d0", rim="#a9825a"):
    return [lathe("plate", [0, 0, 0], [[R*.66, 0], [R*.76, .003], [R*.95, .01], [R, .017]], c),
            lathe("well", [0, 0, 0], [[R*.7, .007], [R*.88, .013], [R*.975, .024]], c, mode="sub"),
            torus("lip", [0, .0164, 0], R-.0016, .0026, rim)]


@piece("schnitzel")
def schnitzel():
    # plate 27 cm, a crumbed cutlet 19 x 13 cm, 1.6 cm thick with a ragged edge, lemon wedge, parsley
    C, D, L_ = "#d6902e", "#b9701f", "#e8ab45"
    r = random.Random(51)
    cx, cz = -.006, .018
    ring_ = [1.0, .90, 1.06, .96, 1.10, .92, .86, 1.02, 1.08, .94, 1.0, 1.12, .93, .88, 1.05, .97]
    def edge(q):
        i = q/22.5; a = int(i) % 16; f = i-int(i)
        return ring_[a]*(1-f)+ring_[(a+1) % 16]*f
    cut = [E("slab", [cx, .013, cz], [.160, .015, .108], C)]
    for i in range(22):   # ragged edge lobes, some curling up
        q = i*360/22 + r.uniform(-5, 5); k = edge(q)
        x, z = cx+.078*k*cs(q), cz+.051*k*sn(q); up_ = (.004 if i % 6 == 2 else .0022 if i % 5 == 0 else 0)
        cut.append(E(f"lobe{i}", [x, .0128+up_, z], [r.uniform(.026, .038), r.uniform(.009, .0115), r.uniform(.022, .032)], [C, D, C, L_][i % 4], rotate=[0, -q+r.uniform(-30, 30), up_*1600], blend=.006))
    for i in range(80):   # crumbs
        s = math.sqrt((i+.5)/80)*.97; q = i*137.5
        k = edge(q % 360)
        x, z = cx+.083*k*s*cs(q), cz+.056*k*s*sn(q)
        y = .0208-s**4*.004+r.uniform(-.0008, .0010)
        d = r.uniform(.008, .013)
        cut.append(E(f"crumb{i}", [x, y, z], [d, d*.66, d*r.uniform(.65, .9)], [C, L_, C, D, L_, "#c9801f"][i % 6], rotate=[r.uniform(-18, 18), r.uniform(0, 180), r.uniform(-18, 18)], blend=.0012))
    for i in range(5):   # craters between them
        s = math.sqrt((i+.5)/5)*.9; q = i*137.5+61
        x, z = cx+.078*s*cs(q), cz+.052*s*sn(q)
        cut.append(E(f"pit{i}", [x, .0222-s**4*.0035, z], [r.uniform(.006, .010), .0055, r.uniform(.005, .008)], D, mode="sub", blend=.0016, rotate=[0, r.uniform(0, 180), 0]))
    cut.append(bx("sole", -.14, .14, -.02, .0068, -.14, .14, D, mode="sub"))
    def lemon():
        o = [grp("rind", [E("skin", [0, 0, 0], [.074, .054, .054], "#f2c92a"), bx("half", -.1, .1, 0, .1, -.1, .1, "#f2c92a", mode="sub", blend=.002)])]
        o += [grp("pith", [E("a", [0, .0006, 0], [.065, .045, .045], "#f8efbc"), bx("h", -.1, .1, .0016, .1, -.1, .1, "#f8efbc", mode="sub"), bx("l", -.1, .1, -.1, -.003, -.1, .1, "#f8efbc", mode="sub")]),
              grp("flesh", [E("a", [0, .0016, 0], [.057, .039, .039], "#f7d94e"), bx("h", -.1, .1, .0028, .1, -.1, .1, "#f7d94e", mode="sub"), bx("l", -.1, .1, -.1, -.002, -.1, .1, "#f7d94e", mode="sub")])]
        return o+[box(f"rib{i}", [0, .0025, 0], [.0018, .0018, .036], "#fbf1b4", rotate=[0, q, 0]) for i, q in enumerate((-55, 0, 55))]
    lem = [grp("wedge", [grp("turn", lemon(), rotate=[48, 0, 0])], at=[.060, .028, -.056], rotate=[0, -28, 0]), E("seat", [.060, .012, -.060], [.03, .014, .018], "#f2c92a")]
    pars = []
    for i, (x, z, a, s) in enumerate(((-.038, -.054, 100, 1.15), (-.010, -.064, 65, 1.0), (-.068, -.038, 140, .95), (-.026, -.070, 95, .9))):
        pars.append(leaf(f"par{i}", [x*.55, .0165+i*.0012, z*.45], a, 6, .060*s, [(.5, 0, 1.0, .55, 0)] + [(px, sg*.24, .42, .30, -sg*40) for px in (.42, .66) for sg in (1, -1)], ["#4f8f2e", "#62a337"][i % 2], .0036, R=1.0))
    for i, (a, s) in enumerate(((20, 1.0), (170, .85), (-80, .7))):
        pars.append(leaf(f"top{i}", [.002, .0232+i*.0006, .020], a, 7, .030*s, [(.5, 0, 1.0, .66, 0)], ["#5ea83a", "#4f9a30"][i % 2], .003, R=1.0, up=True))
    return "Schnitzel: a golden crumbed cutlet with a ragged edge, a lemon wedge and parsley on a plate", \
        [layer("Ceramic", "ceramic", plate(.135), finish="glazed"), layer("Pork", "pork", [grp("cutlet", cut)], rough=.75), layer("Fruit", "fruit", lem, rough=.35), layer("Herb", "herb", pars)], DISH


@piece("onigiri")
def onigiri():
    # rice triangle 10 cm wide, 8.5 high, 5 thick, on a plate 17 cm
    W, W2 = "#f6f4ec", "#efece2"
    R = .0232
    V = [(-.0255, R), (.0255, R), (0, .0615)]
    def tri(n, g, c):
        k = [poly("core", V, -R-g, R+g, c)]
        k += [rod(f"e{i}", [*V[i], 0], [*V[(i+1) % 3], 0], R+g, c, round_=1, blend=.008) for i in range(3)]
        k += [E("belly", [0, .035, 0], [.062+g, .05+g, 2*R+.004+2*g], c, blend=.006)]
        return grp(n, k)
    r = random.Random(4)
    grains = []
    def grain(p, nrm, i):
        n = np.array(nrm, float); n /= np.linalg.norm(n)
        a = np.array([0, 1, 0]) if abs(n[1]) < .9 else np.array([1, 0, 0])
        t = np.cross(a, n); t /= np.linalg.norm(t); b = np.cross(n, t)
        q = r.uniform(0, math.pi); t2 = t*math.cos(q)+b*math.sin(q); b2 = np.cross(n, t2)
        M = np.column_stack([t2, b2, n])
        c = np.array(p)-n*.00175
        grains.append(E(f"grain{i}", c.tolist(), [.0088, .0052, .0044], [W, W2, "#faf9f4"][i % 3], rotate=list(euler(M)), blend=.0011))
    i = 0
    for side in (1, -1):   # faces
        for y, xs in ((.010, 4), (.019, 5), (.028, 5), (.037, 4), (.046, 4), (.055, 2), (.064, 2), (.072, 1)):
            half = max(.0, .044-max(0, y-.022)*.62)
            for j in range(xs):
                x = -half+2*half*(j+.5)/xs+r.uniform(-.002, .002)
                z = R+.0006 + .0017*max(0, 1-(x/.031)**2-((y-.035)/.025)**2)
                grain((x, y+r.uniform(-.0022, .0022), side*z), (0, 0, side), i); i += 1
    cen = np.array([0, (2*R+.0615)/3])
    for e in range(3):   # the rounded rim
        a, b = np.array(V[e]), np.array(V[(e+1) % 3]); d = (b-a)/np.linalg.norm(b-a); nn = np.array([d[1], -d[0]])
        if e == 0: continue
        for j in range(6):
            p = a+(b-a)*(j+.5)/6
            for phi in (-55, 0, 55):
                nrm = (nn[0]*cs(phi), nn[1]*cs(phi), sn(phi))
                q = (p[0]+nrm[0]*R+d[0]*r.uniform(-.002, .002), p[1]+nrm[1]*R+d[1]*r.uniform(-.002, .002), nrm[2]*R)
                grain(q, nrm, i); i += 1
    for c_i, (cx_, cy_) in enumerate(V):   # round the corners
        base = math.degrees(math.atan2(cy_-cen[1], cx_-cen[0]))
        for da in (-38, 0, 38):
            for phi in (-40, 40) if da else (-55, 0, 55):
                q_ = base+da
                if c_i < 2 and sn(q_) < -.8: continue
                nrm = (cs(q_)*cs(phi), sn(q_)*cs(phi), sn(phi))
                grain((cx_+nrm[0]*R, cy_+nrm[1]*R, nrm[2]*R), nrm, i); i += 1
    rice = [grp("rice", [tri("body", 0, W)]+grains+[bx("sole", -.1, .1, -.05, .0006, -.1, .1, W, mode="sub")])]
    N = "#1f2d23"
    nori = grp("wrap", [tri("skin", .0022, N), bx("band", -.022, .022, -.01, .043, -.05, .05, N, mode="intersect", blend=.001), bx("sole", -.1, .1, -.05, 0, -.1, .1, N, mode="sub")])
    place = lambda n, k: grp(n, [k], at=[0, .0092, -.004])
    return "Onigiri: a plump triangle of rice with a sheet of nori round its foot, on a small plate", \
        [layer("Ceramic", "ceramic", plate(.085), finish="glazed"), layer("Rice", "rice", [place("onigiri", rice[0])], rough=.55), layer("Herb", "herb", [place("nori", nori)], rough=.65)], DISH


run(__file__)
