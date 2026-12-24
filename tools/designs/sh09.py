"""SH09: Celtic redos and buildings, farm props, and Norse storehouse, bridge, well and forge.
Usage: python tools/designs/sh09.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar01 import spl, M, tags, R, wall_ends
from ar03 import STONES
from sh08 import (SC, CL, J, DARK, W, WL, WD, IR, STONE, mats, rod, turn, heights, wall, block, drum, dome, tufts, planks, door_set, water, count, r3, sin, cos)

TYPES, FUN = {}, {}
def design(p):
    def f(fn): TYPES[fn.__name__] = p; FUN[fn.__name__] = fn; return fn
    return f
STRAW, STRAW2, STRAW3, STRAWD = "#c6a45f", "#b48f4c", "#d5b976", "#8f7240"
STR = (STRAW, STRAW2, STRAW3)
THM = {"material": "thatch"}
GRASS, GRASS2, EARTH = "#8a9a48", "#7a8a3c", "#7a6244"


# ---------------------------------------------------------------- straw
def fringe(n, half, y, z, ln, seed, w=.075, down=0.0, sets=((.19, 0), (.27, 1), (.23, 2))):
    """A ragged hairy edge along x: pointed straws toward +z, three repeats of different period."""
    r = random.Random(seed); out = []
    for i, (p, c) in enumerate(sets):
        m = max(1, int((2*half-.08)/p)); l = ln*r.uniform(.75, 1.25)
        out.append(box(f"{n}{i}", [r3(r.uniform(-.03, .03)), r3(y+r.uniform(-.025, .025)), r3(z+l/2-.06+r.uniform(-.04, .04))], [w, r3(l), r3(w*.65)], STR[(c+seed) % 3],
                       cone=.52, rotate=[r3(90+down+r.uniform(-5, 5)), r3(r.uniform(-11, 11)), 0], repeat=lin(m, 1, 1, p, 0, 0)))
    return out

def shag(n, half, z0, z1, y, i, sides=True):
    """One soft straw tier in a slope frame (+z downslope): rounded mat, loose straws lying on it, hairy lower edge and verges."""
    r = random.Random(70+i); zc, lz = (z0+z1)/2, z1-z0
    g = [box("mat", [0, r3(y), r3(zc)], [r3(2*half-.06), .2, r3(lz)], ("#a8874a", "#9c7c42", "#b3924f")[i % 3], round=.6, rotate=[-6, 0, 0])]
    for k, p in enumerate((.11, .14, .19, .23)):
        m = int((2*half-.16)/p)
        g.append(box(f"straw{k}", [r3(r.uniform(-.04, .04)), r3(y+.11+.01*k), r3(zc+r.uniform(-.1, .14))], [.04, r3(lz*r.uniform(.6, .85)), .04], STR[(k+i+1) % 3], cone=.52,
                     rotate=[r3(80+r.uniform(-2, 2)), r3((-11, 8, -4, 14)[k]), 0], repeat=lin(m, 1, 1, p, 0, 0)))
    g += fringe("a", half, y+.06, z1-.13, .38, 3+i, w=.052, down=3, sets=((.13, 0), (.19, 1), (.25, 2)))
    g += fringe("b", half, y-.01, z1-.19, .36, 11+i, w=.05, down=10, sets=((.15, 1), (.23, 2)))
    if sides:
        for q in (-1, 1):
            g.append(box(f"verge{q}", [r3(q*(half-.04)), r3(y+.02), r3(zc+.05)], [.05, .3, .034], STR[(i+q) % 3], cone=.68, rotate=[90, r3(q*24), 0], repeat=lin(1, 1, max(2, int(lz/.1)), 0, 0, .1)))
    return grp(n, g)

def blunt(x, c=.25):
    if "cone" in x: x["cone"] = min(x["cone"], c)
    for q in x.get("children", []): blunt(q, c)
    return x

def pyramid_thatch(n, at, half, H, tiers, seed, sides=4):
    """Hipped thatch of overlapping tiers with ragged hairy edges, apex at at.y+H."""
    out = []; h = H/tiers
    for i in range(tiers):
        a = half*(1-i/tiers)+.05; b = max(.06, half*(1-(i+1)/tiers)-.02)
        y0 = h*i; th = h*1.25
        cone = r3(1-b/a)
        out.append(box(f"t{i}", [0, r3(y0+th/2), 0], [r3(2*a), r3(th), r3(2*a)], STR[(i+seed) % 3], cone=min(.95, cone), round=.06))
        out.append(box(f"streak{i}", [0, r3(y0+th/2), 0], [.03, r3(th*1.1), r3(2*a+.3)], STRAWD, mode="seam", blend=.02, repeat=lin(int(2*a/.2)+1, 1, 1, .2, 0, 0)))
        out.append(box(f"streakz{i}", [0, r3(y0+th/2), 0], [r3(2*a+.3), r3(th*1.1), .03], STRAWD, mode="seam", blend=.02, repeat=lin(1, 1, int(2*a/.2)+1, 0, 0, .2)))
        for q in range(4):
            out.append(turn(f"f{i}_{q}", 90*q, fringe("s", a-.03, y0+.06, a-.05, .24, seed+i*7+q, down=42)))
    out.append(cyl("cap", [0, r3(H+.02), 0], .13, .3, STRAW2, round=.5))
    return grp(n, out, at=at)


@design("celtic/architecture/roofs/roof_thatch_slope")
def roof_thatch_slope():
    half, A, sl = 1.28, 42, 1.72
    H = 1.48
    tiers = ((.95, sl, .09), (.48, 1.22, .17), (-.0, .74, .25))
    front = [shag(f"tier{i}", half, z0, z1, y, i) for i, (z0, z1, y) in enumerate(tiers)]
    bk = [shag("back", half, 0, .66, .17, 1, sides=False)]
    slope = lambda n, kids, s: grp(n, kids if s > 0 else [grp("turned", kids, rotate=[0, 180, 0])], at=[0, H, 0], rotate=[s*A, 0, 0])
    thatch = [slope("front", front, 1), slope("back", bk, -1),
              cyl("ridge", [0, H+.2, 0], .15, 2*half, STRAW, axis="x", round=.45)]
    def on(z, off): return [r3(H+off*cos(A)-z*sin(A)), r3(off*sin(A)+z*cos(A))]
    y, z = on(.34, .43)
    wood = [cyl("pole", [0, y, z], .05, 2*half+.1, "#8a6a42", axis="x", round=.3)]
    run = (H+.02)/math.tan(math.radians(A))
    for i, x in enumerate((-1.12, 0, 1.12)):
        wood += [rod(f"rf{i}", (x, .06, run), (x, H+.02, -.03), .06, WD), rod(f"rb{i}", (x, H*.45, -run*.55), (x, H+.02, .03), .06, WD)]
    wood += [box("collar", [0, H*.55, 0], [.09, .1, r3(2*run*.45+.12)], W, repeat=lin(3, 1, 1, 1.12, 0, 0)),
             box("plate", [0, .08, r3(run)], [2*half-.1, .12, .14], W, round=.15)]
    ties = [cyl("tie", [0, y, z], .075, .09, "#a8884c", axis="x", round=.5, repeat=lin(4, 1, 1, .72, 0, 0))]
    return ("Mass: one pitched run of shaggy straw thatch in three soft overlapping tiers, each with a hairy ragged lower edge of pointed straws, a short flap over the ridge, a pole with rope ties, on three pairs of rafters. Repeats along x.",
            tags("roof", ["thatched roof", "thatch", "straw roof", "roof slope", "cottage roof"], "roof", mats(Thatch=THM, Wood="oak", Rope="rope"), style=["rustic"], setting=["home", "farm"]),
            [L("Thatch", thatch, .97), L("Wood", wood, .8), L("Rope", ties, .9)])


@design("celtic/architecture/garden/spring_niche")
def spring_niche():
    rn = random.Random(8); aw, sp, zb = .74, 1.72, -.45
    stone = []
    # niche back: coursed stone, clipped to the arch shape and tucked behind jambs and voussoirs
    back = wall("nb", aw+.14, sp+aw+.14, .34, 31, h=.26, wmin=.3, wmax=.55, at=[0, 0, zb-.14])
    shape = grp("shape", [box("r", [0, sp/2, 0], [2*(aw+.14), sp, 2], J), cyl("a", [0, sp, 0], aw+.14, 2, J, axis="z")], mode="intersect")
    holes = [grp(f"h{i}", [box("r", [0, y, zb+.1], [.3, .24, .36], DARK), cyl("a", [0, y+.12, zb+.1], .15, .36, DARK, axis="z")], mode="sub") for i, y in enumerate((1.5, 2.02))]
    stone.append(grp("back", [back, shape, *holes], at=[0, 0, 0]))
    stone.append(grp("sills", [box("s", [0, y-.16, zb+.04], [.46, .09, .16], CL, round=.3) for y in (1.5, 2.02)]))
    m = 11
    for j in range(m):
        a = 180*(j+.5)/m; rr = aw+.21
        stone.append(box(f"v{j}", R([rr*cos(a), sp+rr*sin(a), zb+.1]), R([math.pi*rr/m-.012, .44, .76]), CL if j % 2 else SC[2], round=.18, rotate=[0, 0, r3(a-90)]))
    for s in (-1, 1):
        for i in range(5):
            stone.append(block(f"jamb{s}{i}", [s*(aw+.2), .17+.348*i, zb+.1], [.42+(.08 if i % 2 else 0), .34, .74], CL if i % 2 else SC[0], i+s*3, .16, 2))
        stone.append(wall(f"wing{s}", .29, 1.5, .62, 40+s, h=.27, wmin=.24, wmax=.4, at=[s*(aw+.65), 0, zb+.04]))
        stone.append(block(f"wcap{s}", [s*(aw+.66), 1.57, zb+.04], [.7, .17, .72], CL, 7+s, .22))
    # carved stone head, the water from its mouth
    hz = zb+.06
    head = [ball("skull", [0, 1.0, hz], [.46, .54, .36], SC[1]), ball("jaw", [0, .88, hz+.05], [.32, .28, .28], SC[1], blend=.08),
            box("brow", [0, 1.1, hz+.15], [.36, .07, .09], SC[1], round=.4, blend=.03),
            box("nose", [0, 1.01, hz+.19], [.09, .17, .09], SC[1], round=.35, cone=.35, blend=.02),
            ball("eye_s", [.095, 1.04, hz+.14], [.12, .09, .09], J, mode="sub", mirror="x"), ball("eye", [.095, 1.04, hz+.125], [.085, .06, .07], CL, mirror="x"),
            ball("mouth", [0, .87, hz+.2], [.14, .09, .2], DARK, mode="sub"),
            box("spout", [0, .815, hz+.2], [.16, .05, .2], SC[2], round=.3),
            grp("hair", [box("h", [0, .28, 0], [.05, .14, .2], J, mode="sub", round=.3)], at=[0, 1.0, hz+.08], repeat=rad(9, .02, "z"))]
    stone.append(grp("head", head[:-1]))
    stone.append(box("plaque", [0, 1.0, zb+.01], [.62, .68, .12], CL, round=.25))
    stone.append(grp("trough", [lathe("t", [0, 0, .12], [[.55, 0], [.6, .06], [.62, .5], [.64, .6]], SC[2]), lathe("in", [0, 0, .12], [[0, .34], [.46, .36], [.49, .7]], "#55534c", mode="sub"),
                                grp("tj", [box("j", [0, 0, 0], [.022, 1.4, .5], J)], at=[0, .35, .12], mode="seam", blend=.022, repeat=rad(9, .6))]))
    stone.append(cyl("bed", [0, .045, .2], 1.32, .09, "#6a675f"))
    for j in range(13):
        a = -8+196*j/12
        stone.append(turn(f"kerb{j}", 90-a, [box("k", [0, .13, 1.36], [.34, r3(.28+rn.uniform(-.03, .03)), .34], rn.choice((CL, SC[2], SC[0])), round=.25)], at=[0, 0, .08]))
    mo = tufts([(x, .08, z, w) for x, z, w in ((-1.45, -.05, .6), (-1.0, 1.25, .5), (1.2, 1.0, .5), (1.5, -.1, .6), (.3, 1.58, .4))]+[(-1.1, 1.66, -.3, .4), (.9, 1.65, -.3, .35), (.2, 2.9, -.3, .45)], 23)
    return ("Mass: a coursed stone niche, fully closed at the back with coursed stone holding two small round-headed recesses, jambs and a ring of arch stones, low wing walls with cap stones, a carved stone head spouting into a round trough, a half ring of kerb stones round the pool. Water sockets.",
            tags("well", ["spring", "holy well", "spring niche", "wall fountain", "fountain", "water source"], "ground", mats(Stone=STONE, Moss="moss"), setting=["church", "town", "ruins"],
                 sockets={"trough": water(0, .52, .2, .9), "pool": water(0, .16, .98, .7), "spout": {"for": "water", "at": R([0, .84, hz+.32]), "dir": [0, 0, 1], "size": .08}}),
            [L("Stone", stone, .93), mo])


@design("celtic/architecture/posts/post_rampart_corner")
def post_rampart_corner():
    stone = [wall("a", .56, 3.45, 1.2, 61, h=.33, wmin=.34, wmax=.7, tilt=1.6), wall("b", .56, 3.45, 1.2, 61, h=.33, wmin=.36, wmax=.66, rot=90, tilt=1.6),
             block("cap", [0, 3.55, 0], [1.36, .22, 1.36], CL, 3, .14, .5), block("m", [0, 3.79, 0], [1.02, .3, 1.02], SC[0], 5, .14, .5), block("mc", [0, 4.0, 0], [1.14, .16, 1.14], CL, 9, .25, .5)]
    mo = tufts([(-.3, .08, .58, .5), (.62, .1, .2, .4), (-.6, .12, -.3, .45), (.25, .08, -.62, .4), (.35, 3.67, .55, .3)], 12)
    return ("Mass: a square pier 1.2 m of the rampart's coursed stone, a flat projecting cap slab and a capped merlon block. One post socket.",
            tags("pillar", ["corner pier", "rampart corner", "stone pillar", "wall post", "bastion"], "ground", mats(Stone=STONE, Moss="moss"), sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}, setting=["castle"]),
            [L("Stone", stone, .93), mo])


@design("celtic/architecture/buildings/clochan_beehive")
def clochan_beehive():
    Rr, H = 1.72, 3.05
    a, rf = dome("a", Rr, H, 3, h=.17, stone=.34)
    dw, dh, rr = .78, 1.22, 1.62
    inside = ball("v", [0, 0, 0], [2*(Rr-.45), 2*(H-.55), 2*(Rr-.45)], "#55524a", mode="sub")
    door = box("p", [0, dh/2, rr-.2], [dw, dh, 1.4], DARK, mode="sub")
    porch = [block(f"j{q}{k}", [q*(dw/2+.14+(.05 if k % 2 else 0)), dh/8*(2*k+1), rr+.02-.045*k], [.3+(.1 if k % 2 else 0), dh/4-.015, .46], SC[(k+q) % 4], 20+k+q, .25, 4) for q in (-1, 1) for k in range(4)]
    porch += [box("lintel", [0, dh+.14, rr-.1], [dw+.82, .27, .56], CL, round=.25, rotate=[0, 0, 1.2]), box("sill", [0, .05, rr+.12], [dw+.34, .11, .5], SC[1], round=.25)]
    caps = [cyl("cap", [0, H+.01, 0], .2, .14, CL, round=.5), cyl("cap2", [0, H-.08, 0], .36, .09, SC[1], round=.4)]
    mo = tufts([(r3(1.72*sin(t)), .11, r3(1.72*cos(t)), .55) for t in (-118, -80, -55, -34, 34, 52, 84, 120, 160, 200)], 6)
    rn = random.Random(33); odd = []
    for i in range(80):
        y = rn.uniform(.15, 2.6); az = rn.uniform(0, 360)
        if abs((az+180) % 360-180) < 24 and y < 1.6: continue
        sl_ = math.degrees(math.atan2(rf(max(0, y-.1))-rf(y+.1), .2))
        odd.append(turn(f"odd{i}", az, [box("s", [0, r3(y), r3(rf(y)-.075)], [r3(rn.uniform(.24, .46)), r3(rn.uniform(.12, .17)), .2], rn.choice(("#a3a092", "#8d8b80", "#989a7c", "#7b786f")), round=.3, rotate=[r3(-sl_*.8), 0, r3(rn.uniform(-5, 5))])]))
    porch += odd
    return ("Mass: one corbelled beehive dome of many low dry stone rings stepping in to flat cap stones, hollow. Cut: head joints in every ring, a low square door. Added: stepped jamb stones, a heavy lintel, sill, moss round the foot.",
            tags("hut", ["beehive hut", "clochan", "stone hut", "monk cell", "corbelled hut"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss"), style=["rustic"], setting=["home", "mountain", "ruins"]),
            [L("Stone", [grp("dome", [*a, inside, door]), *porch, *caps], .93), mo])


def gable_cut(c, apex, eave, half, th=3, pad=0.0):
    """Two cutters that leave a gable below the lines from (+-half, eave) to (0, apex)."""
    A = math.degrees(math.atan2(apex-eave, half))
    return [box(f"gc{q}", R([q*3*sin(A), apex+pad+3*cos(A), 0]), [14, 6, th], c, mode="sub", rotate=[0, 0, r3(-q*A)]) for q in (-1, 1)]


@design("celtic/architecture/buildings/castle_tower_house")
def castle_tower_house():
    X, Z, H = 2.1, 1.7, 6.4; T = .5
    apex = H+1.75
    def arched(n, x, y, z, w, h, c=DARK): return grp(n, [box("r", [x, y, z], [w, h, .8], c), cyl("a", [x, y+h/2, z], w/2, .8, c, axis="z")], mode="sub")
    dw, dh = .95, 1.75
    wins_f = [(-1.05, 2.5, .24, .62), (.95, 3.7, .24, .62), (-.55, 4.95, .42, .55), (.8, 4.95, .42, .55)]
    cf = [box(f"w{i}", [x, y, T/2-.05], [w, h, .7], DARK, mode="sub") for i, (x, y, w, h) in enumerate(wins_f)]
    front = wall("front", X, H, T, 21, h=.36, wmin=.4, wmax=.8, at=[0, 0, Z-T/2], extra=[*cf, grp("door", [box("r", [0, dh/2, .2], [dw, dh, .9], DARK), cyl("a", [0, dh, .2], dw/2, .9, DARK, axis="z")], mode="sub")])
    back = wall("back", X, H, T, 22, h=.36, wmin=.45, wmax=.9, at=[0, 0, -Z+T/2], extra=[box(f"bw{i}", [x, y, 0], [.26, .6, .9], DARK, mode="sub") for i, (x, y) in enumerate(((-.8, 3.2), (.7, 4.8)))])
    sides = []; gables = []
    for s in (-1, 1):
        sides.append(wall(f"side{s}", Z-.44, H, T, 23+s, h=.36, wmin=.4, wmax=.8, at=[s*(X-T/2), 0, 0], rot=90, extra=[box("sw", [s*.3, 4.3, 0], [.26, .62, .9], DARK, mode="sub"), box("sw2", [-s*.4, 2.4, 0], [.22, .55, .9], DARK, mode="sub")]))
        g = wall(f"gw{s}", Z, apex+.1, T, 27+s, y0=H-.02, h=.3, wmin=.34, wmax=.7, extra=gable_cut(SC[0], apex+.1, H+.05, Z))
        steps = []
        for i in range(5):
            z = Z-.17-i*(Z-.3)/5; y = H+.12+i*(apex-H-.05)/5
            for q in (-1, 1):
                steps += [box(f"st{i}{q}", R([q*z, y+.08, 0]), [.36, .42, T+.02], SC[(i+q) % 4], round=.08), box(f"sc{i}{q}", R([q*z, y+.33, 0]), [.44, .12, T+.1], CL, round=.25)]
        steps += [box("top", [0, apex+.3, 0], [.56, .7, T+.04], SC[2], round=.06), box("topc", [0, apex+.7, 0], [.66, .14, T+.12], CL, round=.25)]
        gables.append(grp(f"gable{s}", [g, *steps], at=[s*(X-T/2), 0, 0], rotate=[0, 90, 0]))
    chim = [box("chim", [-X+T/2, apex+1.0, 0], [.4, .6, .62], SC[1], round=.05), box("chimc", [-X+T/2, apex+1.34, 0], [.52, .13, .74], CL, round=.2), box("flue", [-X+T/2, apex+1.4, 0], [.2, .4, .34], DARK, mode="sub")]
    # corbelled corner turrets on two opposite front corners
    turrets, slates = [], []
    for s, tz in ((-1, 1), (1, 1)):
        x, z = s*(X-.08), tz*(Z-.08)
        st = [lathe("corbel", [0, 4.35, 0], [[.1, 0], [.24, .28], [.34, .36], [.36, .5], [.5, .62], [.52, .78], [.62, .9], [.62, 1.0]], SC[1]),
              cyl("shaft", [0, 6.3, 0], .6, 1.95, SC[0], round=.03),
              box("bed", [0, 5.55, 0], [1.4, .028, 1.4], J, mode="seam", blend=.026, repeat=lin(1, 6, 1, 0, .3, 0)),
              grp("heads", [box("j", [0, 0, 0], [.028, 2.0, .3], J)], at=[0, 6.3, 0], mode="seam", blend=.022, repeat=rad(9, .6)),
              cyl("lip", [0, 7.3, 0], .68, .16, CL, round=.2),
              box("slit", [s*.42, 6.55, .42], [.16, .46, .5], DARK, mode="sub", rotate=[0, s*45, 0])]
        turrets.append(grp(f"turret{s}", st, at=[x, 0, z]))
        slates.append(grp(f"cone{s}", [lathe("c", [0, 7.36, 0], [[.76, 0], [.73, .08], [.5, .45], [.26, .86], [.04, 1.3]], "#59606a"),
                                       box("rows", [0, 7.6, 0], [1.8, .026, 1.8], "#3e444c", mode="seam", blend=.026, repeat=lin(1, 5, 1, 0, .19, 0))], at=[x, 0, z]))
        slates.append(ball(f"fin{s}", [x, 8.68, z], .16, "#59606a"))
    A = math.degrees(math.atan2(apex-H-.1, Z-.1)); sl = math.hypot(apex-H-.1, Z-.1)
    for q in (-1, 1):
        slates.append(grp(f"roof{q}", [box("r", [0, .06, q*sl/2], [2*X-.8, .14, sl+.1], "#59606a", round=.1),
                                       box("c", [0, .14, q*sl/2], [2*X, .06, .028], "#3e444c", mode="seam", blend=.026, repeat=lin(1, 1, int(sl/.26), 0, 0, .26)),
                                       box("h", [0, .14, q*sl/2], [.026, .06, sl], "#3e444c", mode="seam", blend=.02, repeat=lin(10, 1, 1, .33, 0, 0))], at=[0, apex-.05, 0], rotate=[r3(q*A), 0, 0]))
    slates.append(cyl("ridge", [0, apex+.06, 0], .12, 2*X-.8, "#4b525b", axis="x", round=.2))
    trim = []
    for i, (x, y, w, h) in enumerate(wins_f):
        trim += [box(f"sill{i}", [x, y-h/2-.08, Z+.02], [w+.28, .13, .2], CL, round=.25), box(f"lin{i}", [x, y+h/2+.1, Z-.02], [w+.3, .18, .16], CL, round=.2)]
    for k in range(9):
        a = 180*(k+.5)/9; rr = dw/2+.14
        trim.append(box(f"v{k}", R([rr*cos(a), dh+rr*sin(a), Z-.02]), [.2, .3, .2], CL, round=.18, rotate=[0, 0, r3(a-90)]))
    trim += [box("jamb", [dw/2+.15, dh/2, Z-.02], [.3, dh, .2], CL, round=.12, mirror="x"),
             box("course", [0, 5.95, Z], [2*X-.9, .16, .16], CL, round=.2),
             box("plinth", [dw/2+.3+(X-dw/2-.3)/2, .2, Z+.02], [X-dw/2-.3+.1, .4, .2], SC[3], round=.15, mirror="x"),
             box("plinthb", [0, .2, -Z-.02], [2*X+.1, .4, .2], SC[3], round=.15), box("plinths", [X+.02, .2, 0], [.2, .4, 2*Z], SC[3], round=.15, mirror="x"),
             box("step1", [0, .08, Z+.3], [1.5, .16, .6], SC[1], round=.2), box("step2", [0, .2, Z+.14], [1.2, .14, .34], SC[2], round=.2)]
    wood = [grp("door", [planks("p", dw+.14, dh+dw/2+.02, .1, "#7a4a2c", m=5)], at=[0, .02, Z-.28])]
    irons = [box("strap", [0, .5, Z-.21], [dw-.06, .08, .04], IR, repeat=lin(1, 2, 1, 0, 1.0, 0)) , ball("knob", [.22, 1.05, Z-.21], .14, IR)]
    irons[0]["at"] = [0, 1.0, Z-.215]
    mo = tufts([(-1.5, .42, Z+.1, .6), (1.3, .42, Z+.1, .5), (X+.1, .42, -.6, .5), (-X-.1, .42, .5, .5), (.4, .42, -Z-.1, .6)], 7)
    stone = [front, back, *sides, *gables, *chim, *turrets, *trim]
    return ("Mass: a narrow coursed stone keep with crow-stepped gables, a slate roof between them, a chimney, two corbelled corner turrets with slit windows and slate cones. Cut: narrow and square windows, an arched door. Added: stone sills, voussoirs, plinth, steps, plank door with irons, moss.",
            tags("tower", ["tower house", "castle", "keep", "stone keep", "fortified house"], "ground", mats(Stone=STONE | {"hollow": True}, Slate={"material": "slate", "hollow": True}, Wood="oak", Metal="wrought_iron", Moss="moss"), setting=["castle", "home"]),
            [L("Stone", stone, .93), L("Slate", slates, .7), L("Wood", wood, .75), L("Metal", irons, .45, .8), mo])


@design("celtic/architecture/buildings/shrine_gabled")
def shrine_gabled():
    X, Z, H, T = 1.05, 1.15, 2.1, .34; apex = 3.35
    def pointed(n, x, y0, z, w, h, d, c, mode="sub"):
        r = w*.8; spring = y0+h-math.sqrt(r*r-(r-w/2)**2)
        arc = grp("arc", [cyl("l", [x-w/2+r, spring, z], r, d, c, axis="z"), cyl("r", [x+w/2-r, spring, z], r, d, c, axis="z", mode="intersect"),
                          box("up", [x, spring+r, z], [w+.02, 2*r, d+.1], c, mode="intersect")])
        return grp(n, [box("legs", [x, (y0+spring)/2, z], [w, spring-y0+.01, d], c), arc], mode=mode)
    dw, dh = .95, 1.9
    def gable(n, z, seed, door):
        ex = [*gable_cut(SC[0], apex, H, X)]
        ex.append(pointed("door", 0, .1, 0, dw, dh, 1.2, DARK) if door else box("slit", [0, 1.45, 0], [.16, .7, 1.2], DARK, mode="sub"))
        ex.append(cyl("oc", [0, 2.55, 0], .15, 1.2, DARK, axis="z", mode="sub"))
        return wall(n, X, apex, T, seed, h=.25, wmin=.28, wmax=.56, at=[0, 0, z], extra=ex)
    stone = [gable("front", Z-T/2, 41, True), gable("back", -Z+T/2, 42, False)]
    for s in (-1, 1):
        stone.append(wall(f"side{s}", Z-.3, H, T, 44+s, h=.25, wmin=.28, wmax=.56, at=[s*(X-T/2), 0, 0], rot=90, extra=[pointed("win", 0, .95, 0, .36, .72, 1.2, DARK)]))
        stone.append(grp(f"winf{s}", [box("sill", [0, .9, 0], [.6, .11, .46], CL, round=.3), pointed("o", 0, .95, 0, .56, .86, .4, CL, "add"), pointed("i", 0, .95, 0, .36, .73, .8, CL)], at=[s*(X-.13), 0, 0], rotate=[0, 90, 0]))
    zf = Z-.02
    stone.append(grp("doorframe", [pointed("o", 0, 0, zf, dw+.34, dh+.3, .2, CL, "add"), pointed("i", 0, -.3, zf, dw, dh+.4, .5, CL)]))
    stone += [cyl("ocring_o", [0, 2.55, Z], .24, .1, CL, axis="z"), box("floor", [0, .07, .08], [2*X-.1, .14, 2*Z], SC[1], round=.05), box("step", [0, .05, Z+.2], [1.3, .11, .42], SC[2], round=.2),
              box("altar", [0, .42, -.62], [.8, .58, .34], SC[3], round=.08), box("mensa", [0, .74, -.62], [.96, .1, .46], CL, round=.2)]
    stone[-5] = grp("ocring", [cyl("o", [0, 2.55, Z], .25, .12, CL, axis="z", round=.3), cyl("i", [0, 2.55, Z], .15, .4, CL, axis="z", mode="sub")])
    for s in (-1, 1):
        stone += [block(f"q{s}{i}{k}", [s*(X-.1), .16+.3*i, k*(Z-.1)], [.36+(.08 if i % 2 else 0), .27, .36+(0 if i % 2 else .08)], CL, i+s+k*5, .14, 2) for i in range(7) for k in (-1, 1)]
    A = math.degrees(math.atan2(apex-H, X)); sl = math.hypot(apex-H, X)+.22
    roof = []
    for s in (-1, 1):
        kids = []
        for i in range(5):
            u = sl*(i+.5)/5
            kids.append(box(f"row{i}", [r3(s*u), r3(.1-.012*i), 0], [r3(sl/5+.07), .11, 2*Z-.24], SC[(i*3) % 4] if i % 2 else "#7f8378", round=.14, rotate=[0, 0, r3(s*5)]))
            kids.append(box(f"j{i}", [r3(s*u), .15, r3(.13 if i % 2 else 0)], [r3(sl/5-.02), .09, .024], J, mode="seam", blend=.022, repeat=lin(1, 1, 6, 0, 0, .36)))
        roof.append(grp(f"roof{s}", kids, at=[0, apex, 0], rotate=[0, 0, r3(-s*A)]))
        for k in (-1, 1):
            roof.append(grp(f"cope{s}{k}", [box("c", [r3(s*sl/2), .17, 0], [r3(sl+.08), .15, .26], CL, round=.25)], at=[0, apex, k*(Z-.1)], rotate=[0, 0, r3(-s*A)]))
    roof.append(cyl("ridge", [0, apex+.1, 0], .11, 2*Z-.1, CL, axis="z", round=.2))
    cy = apex+.72; z = Z-.12
    cross = [box("base", [0, apex+.2, z], [.3, .26, .3], CL, round=.15, cone=.25), box("shaft", [0, apex+.55, z], [.13, .62, .13], CL, round=.15),
             box("arm", [0, cy, z], [.66, .13, .13], CL, round=.15), box("top", [0, cy+.2, z], [.13, .42, .13], CL, round=.15),
             grp("wheel", [cyl("o", [0, cy, z], .25, .1, CL, axis="z"), cyl("i", [0, cy, z], .16, .4, CL, axis="z", mode="sub")])]
    mo = tufts([(-X, .12, Z, .55), (X, .12, Z, .55), (X, .12, -.5, .45), (-X, .12, -.8, .5), (.3, .12, -Z, .5)], 9)
    mo["shapes"] += tufts([(-.62, 2.86, .3, .32), (-.3, 3.24, -.45, .26), (.55, 2.95, -.4, .3), (.8, 2.66, .55, .26), (-.9, 2.5, -.6, .28)], 10)["shapes"]
    return ("Mass: a small gabled stone chapel, open inside, of uneven courses with dressed quoins. Cut: a pointed doorway, small pointed side windows, a slit at the back, a round opening in each gable. Added: moulded door and window surrounds, stone slab roof with raised copings and ridge, a wheel cross on the front gable, a small altar, step, moss.",
            tags("shrine", ["wayside shrine", "chapel", "oratory", "stone chapel", "roadside shrine"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss"), setting=["church", "town", "ruins"]),
            [L("Stone", stone+roof+cross, .93), mo])


@design("celtic/architecture/buildings/souterrain")
def souterrain():
    stone, earth, grass = [], [], []
    n, rise, run, z0 = 6, .17, .34, 2.1
    zl = z0-n*run; yl = n*rise
    for i in range(n):
        za = z0-i*run
        stone.append(box(f"base{i}", R([0, (i+1)*rise/2-.02, za-run/2]), R([1.36, (i+1)*rise-.04, run]), SC[3]))
        for k, (x, w) in enumerate(((-.42+.05*(i % 3), .5), (.3+.04*(i % 2), .72))):
            stone.append(block(f"tread{i}{k}", [x if k else -.4, (i+1)*rise-.05, za-run/2+.03], [.56 if not k else .8, .13, run+.05], CL if (i+k) % 2 else SC[2], i*3+k, .2, 1))
    stone += [box("landing_b", R([0, yl/2-.03, zl-.35]), R([1.36, yl-.06, .72]), SC[3]), block("landing", [0, yl-.05, zl-.33], [1.34, .13, .72], CL, 4, .15, .5)]
    zd = zl-.6; top = 2.32
    for s in (-1, 1):
        ya, yb, za, zb_ = .5, 2.25, z0+.12, zd+.1
        sl = math.degrees(math.atan2(yb-ya, za-zb_))
        zm = (za+zd-.2)/2; hl = (za-(zd-.2))/2
        cut_ = box("slope", [0, 0, 0], [9, 3, 9], SC[0], mode="sub")
        u = (yb-ya)/(za-zb_)
        c, sn = cos(sl), sin(sl)
        mid_y, mid_z = (ya+yb)/2, (za+zb_)/2
        w = wall(f"side{s}", hl, yb+.05, .46, 50+s, h=.24, wmin=.26, wmax=.52)
        stone.append(grp(f"sw{s}", [grp("turn", [w], at=[s*.9, 0, zm], rotate=[0, 90, 0]),
                                    box("slope", R([s*.9, mid_y+1.5*c, mid_z+1.5*sn]), [1, 3, 6], SC[0], mode="sub", rotate=[r3(sl), 0, 0])]))
        L_ = math.hypot(yb-ya, za-zb_)
        for i in range(6):
            t = (i+.5)/6
            stone.append(box(f"cope{s}{i}", R([s*.9, ya+(yb-ya)*t+.04, za+(zb_-za)*t]), R([(.56, .5, .6)[i % 3], (.2, .15, .18)[(i+1) % 3], L_/6-.035]), ("#97958a", "#85837a", "#a6a398")[(i+s) % 3], round=.36, rotate=[r3(sl+(-4 if i % 2 else 3.5)), (3, -2, 1)[i % 3]*s, 0]))
        stone.append(block(f"foot{s}", [s*.9, .24, za+.03], [.6, .48, .3], SC[1], 8+s, .15, 2))
    # doorway
    for s in (-1, 1):
        stone += [block(f"dj{s}{k}", [s*.56, yl+.2+.36*k-.02, zd+.02], [.3+(.06 if k % 2 else 0), .34, .42], CL if k % 2 else SC[1], k+s*4, .14, 2) for k in range(3)]
    stone += [box("lintel", [0, yl+1.25, zd+.04], [1.72, .28, .56], CL, round=.12, rotate=[0, 0, 1]),
              wall("behind", .95, yl+1.18, .26, 57, y0=0, h=.3, at=[0, 0, zd-.3], extra=[box("d", [0, yl+.55, 0], [.82, 1.1, 1], DARK, mode="sub")]),
              box("dark", [0, yl+.56, zd-.42], [.9, 1.16, .08], "#24221e")]
    wood = [grp("door", [planks("p", .84, 1.08, .09, "#6a4730", m=4)], at=[0, yl, zd-.24]), box("ledge", [0, yl+.3, zd-.18], [.78, .1, .05], WD, repeat=lin(1, 2, 1, 0, .48, 0))]
    wood[1]["at"] = [0, yl+.54, zd-.18]
    # mound
    mound = lambda nm, c, g: grp(nm, [box("m", [0, .9-g, zd-.85], [2.55+2*g, 2.6, 1.6+2*g], c, round=.3),
                                     box("back", [0, 3.02+g, zd-2.0], [4, 2, 2.6], c, mode="sub", rotate=[-38, 0, 0]),
                                     box("sides", [1.75+g, 2.6, zd-.8], [1.6, 2, 4], c, mode="sub", rotate=[0, 0, 40], mirror="x"),
                                     box("floor", [0, -1, 0], [6, 2, 9], c, mode="sub"),
                                     box("hole", [0, yl+.55, zd-.1], [.86, 1.14, .7], c, mode="sub")])
    earth.append(mound("earth", EARTH, 0))
    grass.append(grp("skin", [mound("outer", GRASS, .07), mound("inner", GRASS, 0) | {"mode": "sub"}, box("upper", [0, 3.0, zd-1], [5, 2.9, 4], GRASS, mode="intersect")]))
    rn = random.Random(4)
    for i in range(46):
        x = rn.uniform(-1.05, 1.05); z = rn.uniform(zd-1.15, zd-.15)
        y = 2.29 if z > zd-.95 else 2.29-(zd-.95-z)*.78
        if abs(x) > .8: y -= (abs(x)-.8)*.8
        d = rn.uniform(.22, .48)
        grass.append(ball(f"g{i}", R([x, y-.05, z]), R([d, d*.34, d]), rn.choice((GRASS, GRASS2, "#808a45")), blend=.05))
    mo = tufts([(-1.2, .1, 1.9, .5), (1.2, .12, 1.3, .5), (-1.2, .12, .4, .45), (1.15, .1, -.5, .5), (.3, 2.45, zd+.2, .3)], 14)
    return ("Mass: a turf mound with a lintelled doorway, six stone steps climbing to its landing between two coursed stone flank walls that rise with sloping cap stones, a plank door set back in the passage, grass cushions and moss.",
            tags("entrance", ["souterrain", "underground passage", "cellar entrance", "earth house", "passage tomb entrance"], "ground", mats(Stone=STONE, Earth="soil", Grass="grass", Wood="oak", Moss="moss"), setting=["ruins", "home", "dungeon"]),
            [L("Stone", stone, .93), L("Earth", earth, .98), L("Grass", grass, .97), L("Wood", wood, .8), mo])


@design("celtic/architecture/buildings/tower_lookout_c")
def tower_lookout_c():
    WO, WO2, WO3 = "#6e4f36", "#85603f", "#553b28"
    b, t, H = 1.35, .92, 3.3
    leg = lambda y: b-(b-t)*y/H
    wood = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            wood.append(rod(f"leg{sx}{sz}", (sx*b, 0, sz*b), (sx*t, H, sz*t), .11, WO))
    for q in range(4):
        k = []
        for y in (.62, 2.0):
            w = leg(y); k.append(cyl(f"girt{y}", [0, y, w], .075, 2*w+.34, WO2, axis="x", round=.2))
        for y0, y1 in ((.66, 1.96), (2.04, H-.1)):
            for s in (-1, 1):
                k.append(rod(f"br{y0}{s}", (-s*leg(y0), y0, leg(y0)+.02*s), (s*leg(y1), y1, leg(y1)+.02*s), .058, WO3))
        wood.append(turn(f"face{q}", 90*q, k))
    d = 1.12
    wood += [box("deck", [0, H+.06, 0], [2*d+.1, .14, 2*d+.1], WO2), box("dj", [0, H+.1, 0], [.02, .3, 2*d+.2], WO3, mode="seam", blend=.02, repeat=lin(9, 1, 1, .26, 0, 0)),
             box("beam", [0, H-.1, t], [2*t+.6, .18, .16], WO3, mirror="z", round=.15), box("beam2", [t, H-.1, 0], [.16, .18, 2*t+.6], WO3, mirror="x", round=.15)]
    for q in range(4):
        wood.append(turn(f"par{q}", 90*q, [planks("p", 2*d-.1, .78, .08, "#7d5a3c", at=[0, H+.12, d-.02], m=10), box("cap", [0, H+.94, d-.02], [2*d+.1, .11, .17], WO2, round=.2),
                                            box("low", [0, H+.22, d+.04], [2*d+.04, .12, .06], WO3)]))
    top = 5.02
    wood += [box("post", [d-.02, (H+top)/2, d-.02], [.17, top-H+.1, .17], WO, round=.2, mirror="xz"),
             box("plate", [0, top, d-.02], [2*d+.14, .15, .15], WO3, mirror="z"), box("plate2", [d-.02, top, 0], [.15, .15, 2*d+.14], WO3, mirror="x")]
    roof = [pyramid_thatch("roof", [0, top+.02, 0], 1.5, 1.45, 4, 5)]
    fin = [rod(f"x{s}", (s*.2, top+1.3, 0), (-s*.2, top+1.85, 0), .04, WO3) for s in (-1, 1)]
    return ("Mass: a timber lookout: four splayed log legs with girts and crossed braces on every face, a plank platform with a boarded parapet, four posts carrying a hipped roof of four ragged thatch tiers with a crossed finial.",
            tags("tower", ["lookout tower", "watchtower", "guard tower", "wooden tower", "thatched tower"], "ground", mats(Wood="oak", Thatch=THM), style=["rustic"], setting=["castle", "town", "forest"]),
            [L("Wood", wood+fin, .82), L("Thatch", roof, .97)])


def boulder(n, at, size, seed, c=None):
    r = random.Random(seed)
    return box(n, R(at), R(size), c or r.choice(STONES), round=round(r.uniform(.6, .9), 2), rotate=[r3(r.uniform(-10, 10)), r3(r.uniform(-20, 20)), r3(r.uniform(-9, 9))])


@design("celtic/props/monuments/cairn_kerbed")
def cairn_kerbed():
    rn = random.Random(12); Rr, H = 1.86, 1.12
    hf = lambda r: H*max(0, 1-(r/(Rr+.05))**2)**.75
    stone = [lathe("core", [0, 0, 0], [[Rr-.1, 0], [1.6, hf(1.6)-.12], [1.25, hf(1.25)-.1], [.8, hf(.8)-.1], [.3, H-.1], [0, H-.09]], "#77746b")]
    cob = ["#96948a", "#85837a", "#a6a398", "#77756d"]
    for i, r in enumerate((1.63, 1.40, 1.16, .92, .67, .43)):
        m = int(2*math.pi*r/.27)
        a0 = rn.uniform(0, 30)
        for k in range(3):
            d = rn.uniform(.26, .34)
            stone.append(turn(f"ring{i}_{k}", a0+360/m*k, [ball("s", [0, r3(hf(r)-.04+rn.uniform(-.02, .025)), 0], [r3(d), r3(d*.68), r3(d*rn.uniform(.8, 1.05))], cob[(i+k) % 4],
                                                             repeat=rad(max(1, m//3), r3(r+rn.uniform(-.03, .03))))]))
    for k in range(26):
        a = 360*k/26+rn.uniform(-3, 3); h = rn.uniform(.46, .62)
        stone.append(turn(f"kerb{k}", a, [boulder("k", [0, h/2-.04, Rr+rn.uniform(-.02, .03)], [rn.uniform(.4, .46), h, rn.uniform(.26, .34)], 100+k)]))
    sb = [box("s", [0, H+.52, 0], [.54, 1.3, .38], "#97958a", round=.85, cone=.3), ball("shoulder", [.07, H+.42, 0], [.46, .8, .36], "#97958a", blend=.15),
          box("face", [.0, H+.7, .42], [.9, 1.6, .5], "#97958a", mode="sub", rotate=[-5, 6, 4]), box("face2", [-.44, H+.9, 0], [.4, 1.6, .8], "#97958a", mode="sub", rotate=[0, 0, -12])]
    stone.append(grp("standing", sb, rotate=[0, 18, 2]))
    mo = tufts([(r3(2.0*sin(a)), .06, r3(2.0*cos(a)), .45) for a in range(10, 360, 36)], 15)
    mo["shapes"] += tufts([(.7, .93, .6, .3), (-.9, .77, -.3, .35), (.2, 1.0, -.6, .28)], 16)["shapes"]
    return ("Mass: a low domed cairn of rounded cobbles laid in rings over a rubble core, held by a kerb of large upright boulders, a tapering standing stone on top, moss.",
            tags("cairn", ["kerbed cairn", "burial mound", "stone mound", "barrow", "grave mound", "standing stone"], "ground", mats(Stone=STONE, Moss="moss"), setting=["ruins", "mountain", "graveyard"]),
            [L("Stone", stone, .93), mo])


@design("celtic/architecture/gates/gate_palisade_thatch")
def gate_palisade_thatch():
    WO, WO2, WO3 = "#76553a", "#8a6442", "#563d2a"; rn = random.Random(6)
    half, gx = 3.0, 1.05
    wood = []
    for s in (-1, 1):
        x = gx+.16; i = 0
        m = 9; p = (half-gx-.08)/m
        for i in range(m):
            cx = s*(gx+.08+p*(i+.5)); h = rn.uniform(2.3, 2.55)
            rr = p*.5
            wood.append(lathe(f"log{s}{i}", [r3(cx), 0, 0], [[r3(rr*.96), 0], [r3(rr), r3(h-.36)], [r3(rr*.92), r3(h-.3)], [.012, r3(h)]], (WO, WO2, "#9a7450")[i % 3]))
        wood.append(box(f"rail{s}", [s*(gx+half)/2, .55, -.14], [half-gx, .16, .12], WO3, repeat=lin(1, 2, 1, 0, 1.15, 0)))
        wood[-1]["at"] = R([s*(gx+half)/2, 1.12, -.14])
    d = .72
    top = 4.55; H = 2.75
    wood += [box("post", [gx, (top+.05)/2, d-.2], [.22, top+.05, .22], WO, round=.2, mirror="x"), box("postb", [gx, (top+.05)/2, -d+.05], [.22, top+.05, .22], WO, round=.2, mirror="x"),
             box("lintel", [0, 2.58, d-.2], [2*gx+.5, .24, .26], WO3, round=.12), box("lintelb", [0, 2.58, -d+.05], [2*gx+.5, .24, .2], WO3, round=.12),
             box("deck", [0, H+.04, -.06], [2*gx+.3, .14, 2*d-.1], WO2), box("dj", [0, H+.08, -.06], [.02, .3, 2*d], WO3, mode="seam", blend=.02, repeat=lin(8, 1, 1, .26, 0, 0)),
             planks("par_f", 2*gx, .8, .08, "#80603f", at=[0, H+.1, d-.2], m=10), planks("par_b", 2*gx, .8, .08, "#80603f", at=[0, H+.1, -d+.05], m=10),
             box("cap_f", [0, H+.93, d-.2], [2*gx+.2, .11, .17], WO2, round=.2), box("cap_b", [0, H+.93, -d+.05], [2*gx+.2, .11, .17], WO2, round=.2),
             grp("par_s", [planks("p", 1.24, .8, .08, "#80603f", m=6), box("c", [0, .83, 0], [1.3, .11, .17], WO2, round=.2)], at=[gx, H+.1, -.06], rotate=[0, 90, 0]),
             grp("par_s2", [planks("p", 1.24, .8, .08, "#80603f", m=6), box("c", [0, .83, 0], [1.3, .11, .17], WO2, round=.2)], at=[-gx, H+.1, -.06], rotate=[0, 90, 0]),
             box("jambp", [gx+.02, 1.35, -.02], [.2, 2.7, .2], WO3, mirror="x", round=.15),
             box("plate", [gx, top, -.07], [.17, .17, 2*d+.2], WO3, mirror="x"), box("tie", [0, top, d-.2], [2*gx+.3, .17, .17], WO3), box("tieb", [0, top, -d+.05], [2*gx+.3, .17, .17], WO3),
             rod("kn_l", (-gx, 2.0, d-.2), (-gx+.55, 2.55, d-.2), .065, WO3), rod("kn_r", (gx, 2.0, d-.2), (gx-.55, 2.55, d-.2), .065, WO3)]
    apex = 5.62; eh = gx+.48; A = math.degrees(math.atan2(apex-top, gx+.02))
    sl = eh/cos(A)
    for z in (d-.2, -d+.05):
        wood.append(box("king", [0, (top+apex)/2, z], [.13, apex-top, .13], WO))
        for s in (-1, 1): wood.append(rod(f"raf{s}{z}", (s*(gx+.06), top, z), (0, apex-.04, z), .075, WO3))
    roof = []
    depth = 2*d+.55
    for s in (-1, 1):
        kids = [blunt(shag(f"t{i}", depth/2, sl*i/3, sl*(i+1)/3+.1, .17-.04*i, i+(s > 0))) for i in range(3)]
        roof.append(grp(f"slope{s}", [grp("turned", kids, rotate=[0, s*90, 0])], at=[0, apex, -.07], rotate=[0, 0, r3(-s*A)]))
    roof.append(cyl("ridge", [0, apex+.2, -.07], .14, depth+.02, STRAW, axis="z", round=.45))
    leaves = []; irons = []; parts = {}
    for s, nm in ((-1, "l"), (1, "r")):
        w = gx-.12; px = s*(gx-.11); z = d-.22
        leaf = [planks("p", w, 2.4, .1, "#80583a", at=[s*(w/2)-px, .04, 0], m=5),
                box("ledge", [s*w/2-px, .45, .07], [w-.04, .14, .05], WO3), box("ledge2", [s*w/2-px, 1.95, .07], [w-.04, .14, .05], WO3),
                rod("diag", (s*(gx-.2)-px, .5, .07), (s*.12-px, 1.9, .07), .045, WO3)]
        iron = [box("h1", [s*(gx-.38)-px, .45, .11], [.5, .08, .03], IR), box("h2", [s*(gx-.38)-px, 1.95, .11], [.5, .08, .03], IR),
                {"name": "ring", "preset": "torus", "at": R([s*.24-px, 1.2, .09]), "major": .1, "minor": .028, "axis": "z", "color": IR, "blend": 0}]
        leaves.append((nm, grp("leaf", leaf, at=[px, 0, z]))); irons.append((nm, grp("iron", iron, at=[px, 0, z])))
        parts[f"door_{nm}"] = {"layers": [f"Wood_door_{nm}", f"Metal_door_{nm}"], "joint": "hinge", "pivot": R([px, 0, z]), "axis": [0, 1, 0]}
    mm = {"Wood": "oak", "Thatch": THM, "Wood_door_l": "oak", "Wood_door_r": "oak", "Metal_door_l": "wrought_iron", "Metal_door_r": "wrought_iron"}
    return ("Mass: a palisade of pointed logs either side of a double plank gate, a timber platform with boarded parapet over the gate on four posts, carrying a gabled thatch roof with ragged tiers. Wall sockets at both ends.",
            tags("gate", ["palisade gate", "fort gate", "gate tower", "stockade gate", "wooden gate"], "ground", mats(**mm), sockets=wall_ends(half), parts=parts, style=["rustic"], setting=["castle", "town"]),
            [L("Wood", wood, .82), L("Thatch", roof, .97)] + [L(f"Wood_door_{n}", [g], .75) for n, g in leaves] + [L(f"Metal_door_{n}", [g], .45, .8) for n, g in irons])


def main(args):
    nf = ROOT / "_scratch/sh09/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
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
