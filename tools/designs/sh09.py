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

def blunt(x, c=.08):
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


# ================================================================ PART 2
import sh05

def coping(n, half, y, th, seed, step=.27, at=(0, 0, 0), rot=0):
    r = random.Random(seed); m = max(1, int(2*half/step)); p = 2*half/m; out = []
    for i in range(m):
        h = r.uniform(.2, .28)
        out.append(box(f"c{i}", [r3(-half+p*(i+.5)), r3(y+h/2-.05+r.uniform(-.015, .015)), 0], [r3(p-.012), r3(h), r3(th*r.uniform(.86, 1.04))], (CL, SC[0], SC[2], "#8b887e")[(i+seed) % 4], round=round(r.uniform(.4, .65), 2), rotate=[r3(r.uniform(-4, 4)), r3(r.uniform(-4, 4)), r3(r.uniform(-7, 7))]))
    return grp(n, out, at=at, rotate=[0, rot, 0])


@design("celtic/architecture/buildings/sheepfold")
def sheepfold():
    X, Z, H, T = 2.5, 2.1, .82, .48
    stone = []
    g0, g1 = .35, 1.75
    for i, (nm, half, at, rot) in enumerate((("back", X, [0, 0, -Z+T/2], 0), ("left", Z-T+.03, [-X+T/2, 0, 0], 90), ("right", Z-T+.03, [X-T/2, 0, 0], 90),
                                               ("front_l", (g0+X)/2, [(-X+g0)/2, 0, Z-T/2], 0), ("front_r", (X-g1)/2, [(X+g1)/2, 0, Z-T/2], 0))):
        stone += [wall(nm, half, H, T, 71+i, h=.2, wmin=.24, wmax=.5, at=at, rot=rot, tilt=3.5), coping(nm+"_top", half, H, T, 81+i, at=at, rot=rot)]
    w = g1-g0-.18; px = g0+.09; z = Z-T/2
    post = [box(f"post{k}", [x, .55, z], [.15, 1.1, .17], "#9a8260", round=.25) for k, x in enumerate((g0+.04, g1-.04))]
    lx = w/2
    gate = [box("rail", [lx, .2, 0], [w-.03, .1, .07], "#a98f68", repeat=lin(1, 3, 1, 0, .31, 0), round=.2), box("stile", [lx, .5, 0], [.1, .76, .08], "#9a8260", repeat=lin(2, 1, 1, w-.12, 0, 0), round=.2),
            rod("d1", (.06, .22, .05), (w-.06, .8, .05), .04, "#b79d76"), rod("d2", (.06, .8, .05), (w-.06, .22, .05), .04, "#b79d76")]
    gate[0]["at"] = [r3(lx), .51, 0]
    ground = [box("earth", [0, .025, 0], [2*X-.5, .05, 2*Z-.5], "#76603f", round=.1)]
    rn = random.Random(3)
    grass = [ball(f"g{i}", R([rn.choice((-1, 1))*rn.uniform(1.4, 1.9), .04, rn.uniform(-1.5, 1.5)]) if i % 2 else R([rn.uniform(-1.9, 1.9), .04, rn.uniform(-1.55, -1.2)]), R([rn.uniform(.4, .8), .08, rn.uniform(.35, .7)]), rn.choice((GRASS, GRASS2)), blend=.05) for i in range(22)]
    mo = tufts([(x, .08, Z-.02, .55) for x in (-2.2, -1.2, 2.2)]+[(-.2, .08, Z-.02, .45), (X-.02, .08, .6, .5), (-X+.02, .08, -.7, .5), (.8, .08, -Z+.02, .55), (-1.4, .95, -Z+.2, .3)], 27)
    return ("Mass: a square stone fold of low dry stone walls with rounded upright coping stones, a gap in the front closed by a cross-braced wooden gate between two posts, trodden earth and grass inside.",
            tags("sheepfold", ["sheep pen", "stone pen", "fold", "animal pen", "enclosure", "paddock"], "ground", mats(Stone=STONE, Earth="soil", Grass="grass", Wood="oak", Wood_gate="oak", Moss="moss"), setting=["farm", "mountain"],
                 parts={"gate": {"layers": ["Wood_gate"], "joint": "hinge", "pivot": R([px, 0, z]), "axis": [0, 1, 0]}}),
            [L("Stone", stone, .93), L("Earth", ground, .98), L("Grass", grass, .97), L("Wood", post, .8), L("Wood_gate", [grp("g", gate, at=[r3(px), 0, z])], .8), mo])


@design("celtic/architecture/walls/stile_wall")
def stile_wall():
    half, H, T = 1.5, .98, .46
    g0, g1 = .3, 1.22
    stone = []
    for nm, a, b, s in (("main", -half, g0, 91), ("end", g1, half, 93)):
        c, hw = (a+b)/2, (b-a)/2
        stone += [wall(nm, hw, H, T, s, h=.2, wmin=.18 if hw < .2 else .22, wmax=.3 if hw < .2 else .48, at=[c, 0, 0], tilt=3), coping(nm+"_top", hw, H, T, s+1, step=.25 if hw > .2 else .28, at=[c, 0, 0])]
    # through stones: a stair of long slabs on each side
    for i, (x, y) in enumerate(((-1.0, .3), (-.66, .58), (-.34, .87))):
        stone.append(box(f"step{i}", [x, y, 0], [.34, .1, 1.04], CL, round=.3, rotate=[0, (3, -4, 2)[i], (-2, 2, -1)[i]]))
    w = g1-g0-.2; px = g0+.1
    post = [box(f"post{k}", [x, .68, 0], [.15, 1.36, .17], "#8a6e4a", round=.2) for k, x in enumerate((g0+.05, g1-.05))]+[ball(f"cap{k}", [x, 1.36, 0], [.17, .1, .19], "#8a6e4a") for k, x in enumerate((g0+.05, g1-.05))]
    gate = [box("rail", [w/2, .56, 0], [w-.02, .1, .07], "#9c7c52", repeat=lin(1, 4, 1, 0, .23, 0), round=.2), box("stile", [w/2, .56, .02], [.09, .86, .08], "#8a6e4a", repeat=lin(2, 1, 1, w-.11, 0, 0), round=.2),
            rod("diag", (.06, .2, .06), (w-.06, .9, .06), .04, "#8a6e4a")]
    iron = [box("strap", [.15, .56, .065], [.3, .05, .02], IR, repeat=lin(1, 2, 1, 0, .69, 0))]
    mo = tufts([(x, .08, q*(T/2-.02), .45) for q in (1, -1) for x in (-1.3, -.3+.2*q, .1)]+[(-1.3, 1.12, 0, .3), (.05, 1.14, 0, .28)], 29)
    return ("Mass: a length of dry stone field wall with rough upright coping, three long through stones projecting as a stair on both faces, a small wooden gate between two posts near one end. Wall sockets at the ends.",
            tags("stile", ["wall stile", "dry stone wall", "field wall", "stone steps over wall", "wall with gate"], "ground", mats(Stone=STONE, Wood="oak", Wood_gate="oak", Metal_gate="wrought_iron", Moss="moss"), sockets=wall_ends(half), setting=["farm"],
                 parts={"gate": {"layers": ["Wood_gate", "Metal_gate"], "joint": "hinge", "pivot": R([px, 0, 0]), "axis": [0, 1, 0]}}),
            [L("Stone", stone, .93), L("Wood", post, .8), L("Wood_gate", [grp("g", gate, at=[r3(px), 0, 0])], .8), L("Metal_gate", [grp("g", iron, at=[r3(px), 0, 0])], .45, .8), mo])


@design("celtic/props/farming/kiln_corn_drying")
def kiln_corn_drying():
    st, ys = drum("d", 0, .95, lambda y: 1.0-.08*y, .22, 17, .38, 1.0)
    cuts = [lathe("bowl", [0, 0, 0], [[0, .34], [.5, .36], [.66, .62], [.72, 1.1], [0, 1.11]], "#5a574f", mode="sub"),
            box("flue", [0, .25, .9], [.36, .38, 1.1], DARK, mode="sub")]
    stone = [grp("bowl_wall", st+cuts)]
    for s in (-1, 1):
        stone += [wall(f"fl{s}", .36, .46, .24, 33+s, h=.23, wmin=.22, wmax=.36, at=[s*.3, 0, 1.16], rot=90)]
    stone += [block("lintel", [0, .54, 1.02], [.96, .17, .34], CL, 3, .2), block("flue_slab", [0, .53, 1.33], [.9, .14, .34], SC[1], 4, .2), box("hearth", [0, .025, 1.25], [.42, .05, .5], "#4a4740", round=.2)]
    for k in range(13):
        stone.append(turn(f"rim{k}", 360*k/13+9, [block("r", [0, 1.0, .82], [.38, .13, .28], (CL, SC[2], SC[0])[k % 3], k, .25)]))
    # straw cover: a shallow thatched cap resting on the rim
    cov = [lathe("cone", [0, 1.03, 0], [[0, 0], [1.0, .01], [.97, .09], [.62, .34], [.2, .56], [0, .6]], STRAW2)]
    for i, (r, y, n, dip) in enumerate(((.9, 1.13, 46, 30), (.62, 1.31, 34, 34), (.34, 1.47, 20, 36))):
        for k in range(2):
            cov.append(turn(f"tuft{i}{k}", k*180/n, [grp("ring", [box("s", [0, 0, 0], [.06, r3(.36+.05*k), .04], ("#d5b976", "#c6a45f", "#a8874a")[(i+k) % 3], cone=.55, rotate=[90+dip-3*k, 0, 0])], at=[0, y+.085+.012*k, 0], repeat=rad(n//2+k, r3(r+.05+.02*k)))]))
    cov.append(lathe("knot", [0, 1.57, 0], [[0, 0], [.17, .01], [.07, .1], [.1, .2], [0, .26]], STRAW))
    ring_ = [{"name": "rope", "preset": "torus", "at": [0, 1.34, 0], "major": .57, "minor": .03, "color": "#8a7244", "blend": 0}]
    mo = tufts([(r3(1.02*sin(a)), .09, r3(1.02*cos(a)), .45) for a in (-140, -80, -40, 50, 100, 170)], 31)
    return ("Mass: a round stone kiln bowl of uneven courses with a rim of flat stones, hollow above a ledge; a stone-lined flue with lintel slabs runs out at the front to the fire; a shallow shaggy straw cover with a rope ring lifts off. Fire socket in the flue.",
            tags("kiln", ["corn drying kiln", "grain kiln", "drying oven", "stone kiln", "corn kiln"], "ground", mats(Stone=STONE | {"hollow": True}, Thatch_cover=THM, Rope_cover="rope", Moss="moss"), setting=["farm"],
                 sockets={"fire": {"for": "fire", "at": [0, .06, 1.2], "size": .25}}, parts={"cover": {"layers": ["Thatch_cover", "Rope_cover"], "joint": "loose"}}),
            [L("Stone", stone, .93), mo, L("Thatch_cover", [grp("cover", cov)], .97), L("Rope_cover", ring_, .9)])


@design("celtic/props/farming/haystack_rick")
def haystack_rick():
    rn = random.Random(19)
    prof = [(0, .28), (.9, .3), (1.08, .65), (1.14, 1.05), (1.06, 1.5), (.86, 1.95), (.55, 2.32), (.24, 2.56), (0, 2.64)]
    def rf(y):
        for (r0, y0), (r1, y1) in zip(prof[1:], prof[2:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[1][0]
    hay = [lathe("stack", [0, 0, 0], [list(p) for p in prof], "#b9984f")]
    for i, y in enumerate((.52, .82, 1.13, 1.44, 1.73, 2.0, 2.24, 2.44)):
        r = rf(y); slope_ = math.degrees(math.atan2(rf(y-.1 if y > .7 else y)-rf(y+.1), .2))
        n = max(8, int(2*math.pi*r/.13))
        for k in range(2):
            hay.append(turn(f"t{i}{k}", i*13+k*180/n, [grp("ring", [box("s", [0, 0, 0], [.07, r3(.36+.06*k), .05], ("#d5b976", "#c6a45f", "#a8874a")[(i+k) % 3], cone=.55, rotate=[r3(180-slope_-10-6*k), r3(5-10*k), 0])], at=[0, r3(y-.03*k), 0], repeat=rad(n//2+k, r3(rf(y-.03*k)+.01)))]))
    stone = [cyl("bed", [0, .14, 0], 1.02, .24, "#77746b", round=.15)]
    for k in range(17):
        h = rn.uniform(.3, .36)
        stone.append(turn(f"base{k}", 360*k/17, [boulder("s", [0, h/2-.02, 1.04], [rn.uniform(.38, .46), h, .34], 200+k)]))
    ropes, weights = [], []
    for k in range(3):
        a = 20+60*k; pts = []
        side = [(rf(y)+.06, y) for y in (.95, 1.35, 1.75, 2.12, 2.42)]
        path = [(-r, y) for r, y in side]+[(0, 2.7)]+[(r, y) for r, y in side[::-1]]
        ropes.append(turn(f"rope{k}", a, [spl("r", [(0, y, z, .032) for z, y in path], "#7a6236")]))
        for q in (-1, 1):
            weights.append(turn(f"w{k}{q}", a, [boulder("s", [0, .86, q*(rf(.95)+.11)], [.24, .22, .2], 300+k*3+q, "#8f8d84")]))
    top = [lathe("knot", [0, 2.6, 0], [[0, 0], [.2, .01], [.09, .12], [.12, .24], [0, .3]], STRAW)]
    mo = tufts([(r3(1.18*sin(a)), .07, r3(1.18*cos(a)), .4) for a in (-130, -60, 15, 80, 160)], 41)
    return ("Mass: a rounded beehive stack of hay with rows of hanging straw, on a ring of base stones; three ropes thrown over the crown, weighted with stones on both sides, a straw top knot.",
            tags("haystack", ["hay rick", "hayrick", "straw stack", "hay stack", "corn rick"], "ground", mats(Hay="straw", Stone=STONE, Rope="rope", Moss="moss"), setting=["farm"]),
            [L("Hay", hay+top, .97), L("Stone", stone+weights, .93), L("Rope", ropes, .9), mo])


@design("celtic/props/farming/peat_stack")
def peat_stack():
    rn = random.Random(23); P = ["#7a593c", "#6b4c33", "#8a6846", "#5f432e"]
    out = []; rows = 7; hh = .165
    for j in range(rows):
        hx = 1.02-.075*j; hz = .56-.066*j; y = hh*j+.09; t = 19 if j % 2 else -19
        if j == rows-1: t = 0
        out.append(box(f"core{j}", [0, r3(y), 0], [r3(2*hx-.3), hh+.02, r3(max(.06, 2*hz-.3))], "#46311f"))
        nx = max(2, int(2*hx/.19)); px = 2*hx/nx
        for s in (-1, 1):
            for i in range(nx):
                out.append(box(f"f{j}{s}{i}", [r3(-hx+px*(i+.5)+rn.uniform(-.015, .015)), r3(y+rn.uniform(-.012, .012)), r3(s*(hz-.13+rn.uniform(-.025, .025)))], [.155, r3(hh*1.1), .29], rn.choice(P), round=.16, rotate=[r3(rn.uniform(-3, 3)), r3(rn.uniform(-4, 4)), r3(t*s+rn.uniform(-3, 3))]))
            nz = max(0, int((2*hz-.36)/.17))
            for i in range(nz):
                pz = (2*hz-.36)/nz
                out.append(box(f"e{j}{s}{i}", [r3(s*(hx-.14)), r3(y), r3(-hz+.18+pz*(i+.5))], [.29, r3(hh*1.14), .125], rn.choice(P), round=.2, rotate=[r3(-t*s), r3(rn.uniform(-8, 8)), 0]))
    for i, (x, ry) in enumerate(((-.36, 6), (-.02, -9), (.33, 4))):
        out.append(box(f"top{i}", [x, r3(hh*rows+.07), 0], [.31, .11, .2], P[i % 3], round=.25, rotate=[0, ry, (4, -3, 5)[i]]))
    for i, (x, z, ry) in enumerate(((1.12, .42, 35), (-1.05, .62, -20), (.45, .7, 70))):
        out.append(box(f"loose{i}", [x, .06, z], [.3, .12, .14], P[i], round=.25, rotate=[0, ry, 0]))
    return ("Mass: a clamp of cut peat bricks, courses of bricks leaning one way and then the other in a herringbone, stepping in to a rounded top, brick ends showing at both gables, a few fallen ones.",
            tags("peat_stack", ["peat", "turf stack", "peat clamp", "fuel stack", "cut peat"], "ground", mats(Peat="peat"), setting=["farm", "home"]),
            [L("Peat", out, 1.0)])


@design("norse/architecture/buildings/house_storage_stabbur")
def house_storage_stabbur():
    LX, WZ = 2.9, 2.7; y0, y1 = 1.02, 2.9; hw, H, ey = 1.95, 1.75, 2.82
    W_, WL_, WD_ = "#77573d", "#8d6c4c", "#53392a"; T1 = "#6e5a48"
    rn = random.Random(9); stone, wood = [], []
    for x in (-1.2, 0, 1.2):
        for z in (-1.1, 1.1):
            stone.append(grp(f"pier{int(x*5)}{int(z*5)}", [box("foot", [0, .09, 0], [.6, .18, .6], "#77746b", round=.2), box("shaft", [0, .47, 0], [.48, .66, .48], "#96948a", cone=.34, round=.2),
                                                           box("cap", [0, .87, 0], [.56, .17, .56], "#a6a398", round=.45)], at=[x, 0, z], rotate=[0, r3(rn.uniform(-8, 8)), 0]))
    wood += [box("sleeper", [0, 1.0, s*1.1], [LX+.3, .16, .22], WD_) for s in (-1, 1)]+[box("floor", [0, 1.05, 0], [LX+.16, .1, WZ+.1], WD_)]
    dw, dh = .82, 1.34
    walls = sh05.logs("log", LX, WZ, y0+.05, y1, r=.12, over=.2, c=W_)
    wood.append(grp("walls", walls+[box("doorway", [LX/2, y0+.1+dh/2, 0], [.55, dh, dw], "#2c1f15", mode="sub")]))
    # jettied loft: a carved beam and boarded gables standing out over the log walls
    ga = math.degrees(math.atan2(H, hw))
    for s in (-1, 1):
        x = s*(LX/2+.12); yb = y1+.04; gw = 1.66; gh = gw*H/hw
        wood += [box("jetty", [x, yb, 0], [.3, .2, 2*gw+.12], WD_, round=.1), box("teeth", [s*(LX/2+.27), yb-.13, 0], [.06, .12, .11], WL_, cone=.0, repeat=lin(1, 1, 13, 0, 0, .25), round=.3),
                 box("joist", [s*(LX/2+.08), yb-.16, 0], [.3, .13, .14], WD_, repeat=lin(1, 1, 4, 0, 0, .8), round=.15)]
        gk = [box("b", [0, yb+gh/2, 0], [.16, gh, 2*gw], WL_)]
        gk += [box(f"cut{q}", R([0, yb+gh+3*cos(ga), q*3*sin(ga)]), [2, 6, 14], WL_, mode="sub", rotate=[r3(q*ga), 0, 0]) for q in (-1, 1)]
        gk += [box("j", [0, yb+gh/2, 0], [.5, gh+.2, .022], WD_, mode="seam", blend=.024, repeat=lin(1, 1, 15, 0, 0, .22)), box("win", [0, yb+.55, 0], [.6, .34, .28], "#2c1f15", mode="sub")]
        wood.append(grp(f"gable{s}", gk, at=[r3(x), 0, 0]))
        wood.append(grp(f"winf{s}", [box("o", [0, 0, 0], [.08, .46, .4], WD_, round=.1), box("i", [0, 0, 0], [.5, .32, .26], "#2c1f15", mode="sub")], at=[r3(x+s*.08), y1+.59, 0]))
    shingle = [grp("slopes", [sh05.slope("front", LX+.95, hw, H, ey, p=.25)], mirror="z")]
    def recolour(q):
        if q.get("color") in (sh05.T1, sh05.T2): q["color"] = T1 if q["color"] == sh05.T1 else "#5f4d3e"
        for k in q.get("children", []): recolour(k)
    recolour(shingle[0])
    _, rw = sh05.roof("roof", LX+.95, hw, H, ey, cross=.5, p=.25)
    wood += rw
    x1 = LX/2+.14
    wood.append(box("sill", [x1+.12, y0+.02, 0], [.4, .14, 1.3], WD_, round=.15))
    steps = [box("step", [LX/2+.58, .14, 0], [.5, .28, 1.0], "#8f8d84", round=.15), box("step2", [LX/2+.36, .34, 0], [.46, .68, .86], "#96948a", round=.1), box("step3", [LX/2+.2, .5, 0], [.34, 1.0, .72], "#a6a398", round=.1)]
    front = [box("jl", [x1, y0+.1+dh/2, dw/2+.08], [.14, dh, .16], WL_, mirror="z", round=.1), box("lt", [x1, y0+.18+dh, 0], [.17, .18, dw+.46], WL_, round=.1),
             box("boards", [x1-.12, y0+.1+dh/2, 0], [.08, dh, dw-.02], WD_), box("jn", [x1-.12, y0+.1+dh/2, 0], [.4, dh+.1, .012], "#2c1f15", mode="seam", blend=.02, repeat=lin(1, 1, 4, 0, 0, .2))]
    door_ = front[2:]; front = front[:2]
    z_ = dw/2-.08
    door_ += [box("ledge", [x1-.07, y0+.34, 0], [.05, .1, dw-.08], "#9c7a55", repeat=lin(1, 2, 1, 0, .86, 0)), sh05.beam("brace", [x1-.07, y0+.4, -z_], [x1-.07, y0+1.14, z_], .075, "#9c7a55")]
    door_[2]["at"] = [r3(x1-.07), r3(y0+.77), 0]
    iron = [ball("knob", [x1-.05, y0+.78, .24], .1, IR)]
    T_ = lambda n, k: grp(n, [grp("turned", k, rotate=[0, -90, 0])])
    return ("Mass: a small notched log storehouse lifted on six tapered stone piers with cap stones, a jettied loft on a toothed beam with boarded gables and small windows, a steep shingled roof with crossed barge ends, a braced plank door over two stone steps.",
            tags("storehouse", ["stabbur", "raised storehouse", "granary", "log storehouse", "viking storehouse", "food store"], "ground", mats(Wood={"material": "oak", "hollow": True}, Stone="granite", Shingle={"material": "lumber", "condition": ["weathered"], "hollow": True}, Wood_door="oak", Metal_door="wrought_iron"), setting=["farm", "home"],
                 parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([-(-dw/2), y0+.1, x1-.12]), "axis": [0, 1, 0]}}),
            [L("Wood", [T_("w", wood+front)], .8), L("Stone", [*stone, T_("s", steps)], .92), L("Shingle", [T_("r", shingle)], .85), L("Wood_door", [T_("d", door_)], .75), L("Metal_door", [T_("k", iron)], .45, .8)])


@design("norse/architecture/bridges/bridge_log")
def bridge_log():
    W_, WL_, WD_ = "#7a5a3e", "#94714d", "#5a4030"
    half, hz, D = 2.6, .9, 1.42
    wood = [cyl(f"trunk{i}", [0, D-.14, z], .15, 2*half, (W_, "#6c4d35", W_)[i], axis="x", round=.08) for i, z in enumerate((-.62, 0, .62))]
    rn = random.Random(5); n = 21; p = 2*half/n
    for i in range(n):
        x = -half+p*(i+.5)
        wood.append(box(f"pl{i}", [r3(x), r3(D+.05+rn.uniform(-.008, .012)), r3(rn.uniform(-.03, .03))], [r3(p-.018), .1, r3(2*hz+rn.uniform(-.07, .1))], (WL_, "#86664a", "#9d7c57")[i % 3], round=.15, rotate=[0, r3(rn.uniform(-1.5, 1.5)), 0]))
    for s in (-1, 1):
        z = s*(hz-.1)
        for i, x in enumerate((-2.3, -1.15, 0, 1.15, 2.3)):
            wood += [rod(f"rp{s}{i}", (x, D, z), (x, D+.82, z), .065, WD_), rod(f"ra{s}{i}", (x-.27, D+.06, z), (x, D+.7, z), .048, W_), rod(f"rb{s}{i}", (x+.27, D+.06, z), (x, D+.7, z), .048, W_)]
        wood.append(cyl(f"rail{s}", [0, D+.86, z], .075, 2*half+.1, WL_, axis="x", round=.25))
    stone = []
    for k, x in enumerate((-2.15, 0, 2.15)):
        wood += [box(f"cap{k}", [x, D-.37, 0], [.24, .18, 2*hz+.1], WD_, round=.15), box(f"sill{k}", [x, .26, 0], [.24, .18, 2.0], WD_, round=.15)]
        for s in (-1, 1):
            wood += [rod(f"leg{k}{s}", (x, .28, s*.82), (x, D-.42, s*.5), .095, W_), rod(f"brc{k}{s}", (x+.06*s, .36, -s*.74), (x+.06*s, D-.46, s*.5), .062, "#6c4d35")]
        wood.append(box(f"low{k}", [x, .1, 0], [.2, .1, 1.86], WD_))
        for j, z in enumerate((-.78, 0, .78)):
            stone.append(boulder("foot%d%d" % (k, j), [x+(.03 if j == 1 else 0), .09, z], [.52, .24, .5], 400+k*3+j))
    wood += [rod(f"long{s}", (-2.15, .5, s*.74), (-1.2, D-.3, s*.62), .065, W_) for s in (-1, 1)]+[rod(f"long2{s}", (2.15, .5, s*.74), (1.2, D-.3, s*.62), .065, W_) for s in (-1, 1)]
    wood += [rod(f"mid{s}{q}", (0, .5, s*.74), (q*.95, D-.28, s*.62), .065, W_) for s in (-1, 1) for q in (-1, 1)]
    return ("Mass: a timber bridge: three long trunks carrying a deck of uneven planks, rough log rails on posts with A braces, three braced trestles standing on stone footings.",
            tags("bridge", ["log bridge", "wooden bridge", "footbridge", "trestle bridge", "timber bridge"], "ground", mats(Wood="oak", Stone="granite"), style=["rustic"], setting=["forest", "town", "mountain"]),
            [L("Wood", wood, .82), L("Stone", stone, .93)])


@design("norse/props/garden/well_sweep")
def well_sweep():
    W_, WL_, WD_ = "#7a5a3e", "#94714d", "#553b2a"
    c, a = .62, .72
    curb = [grp(f"side{q}", [box("b", [0, a/2, c-.05], [2*c, a, .11], WL_ if q % 2 else "#86664a"), box("j", [0, a/2, c-.05], [2*c+.1, .018, .3], WD_, mode="seam", blend=.022, repeat=lin(1, 3, 1, 0, a/4, 0)),
                             box("cap", [0, a+.02, c-.05], [2*c+.1, .09, .2], W_, round=.2)], rotate=[0, 90*q, 0]) for q in range(4)]
    curb += [box("corner", [c-.04, (a+.12)/2, c-.04], [.16, a+.12, .16], WD_, mirror="xz", round=.15)]
    px = -1.55; fy = 2.35
    post = [box("sill", [-1.05, .07, 0], [1.1, .14, .24], WD_, round=.2),
            rod("trunk", (px, 0, 0), (px, fy-.25, 0), .14, W_), ball("butt", [px, .08, 0], [.42, .2, .42], W_),
            rod("prong_a", (px, fy-.42, .0), (px-.02, fy+.33, .23), .075, W_), rod("prong_b", (px, fy-.42, 0), (px+.02, fy+.33, -.23), .075, W_),
            ball("crotch", [px, fy-.27, 0], .27, W_, blend=.05), rod("pin", (px, fy+.07, -.27), (px, fy+.07, .27), .04, WD_)]
    foot = [boulder(f"f{i}", [px+.24*cos(a_), .08, .24*sin(a_)], [.3, .22, .28], 500+i) for i, a_ in enumerate((20, 140, 250))]
    A = (-2.55, 1.55, 0); B = (.05, 3.3, 0); piv = (px, fy+.07, 0)
    u = [(B[i]-piv[i]) for i in range(3)]; k = (piv[0]-A[0])/u[0]; A = (A[0], piv[1]-u[1]*k, 0)
    sweep = [rod("beam_heavy", A, piv, .095, WL_), rod("beam_light", piv, B, .07, WL_), ball("end", list(B), .15, WL_),
             rod("hanger", (B[0], B[1], 0), (.02, 1.22, 0), .045, W_), ball("joint", [B[0], B[1]-.02, 0], .17, WD_)]
    weight = [box("w", R([A[0]-.02, A[1]-.06, 0]), [.44, .36, .36], "#8f8d84", round=.3, rotate=[6, 8, 14])]
    rope = [cyl("lash", [0, 0, 0], .235, .07, "#b0905c", axis="x", round=.5)]
    rope = [grp("lashw", [{"name": "l1", "preset": "torus", "at": R([A[0]-.02, A[1]-.06, 0]), "major": .19, "minor": .032, "axis": "x", "color": "#8a6f46", "blend": 0}]),
            grp("lash2", [{"name": "l2", "preset": "torus", "at": R([A[0]-.02, A[1]-.06, 0]), "major": .22, "minor": .032, "axis": "z", "color": "#8a6f46", "blend": 0}])]
    iron = [{"name": "hook", "preset": "torus", "at": [.02, 1.14, 0], "major": .09, "minor": .028, "axis": "z", "color": IR, "blend": 0}]
    mo = tufts([(c, .08, c, .4), (-c, .08, .1, .4), (.1, .08, -c, .45), (px, .06, .3, .35)], 43)
    return ("Mass: a square plank well curb with corner posts and a capped rim, beside it a forked tree-trunk post carrying a long balanced pole on a pin: a lashed counter stone on the short end, a hanging rod with an iron hook over the well on the long end. Water socket.",
            tags("well", ["well sweep", "shadoof", "sweep well", "draw well", "water well"], "ground", mats(Wood="oak", Stone="granite", Moss="moss", Wood_sweep="oak", Stone_sweep="granite", Rope_sweep="rope", Metal_sweep="wrought_iron"), setting=["farm", "town"],
                 sockets={"water": water(0, .3, 0, 1.0)}, parts={"sweep": {"layers": ["Wood_sweep", "Stone_sweep", "Rope_sweep", "Metal_sweep"], "joint": "hinge", "pivot": R(piv), "axis": [0, 0, 1]}}),
            [L("Wood", curb+post, .82), L("Stone", foot, .93), mo, L("Wood_sweep", sweep, .8), L("Stone_sweep", weight, .92), L("Rope_sweep", rope, .9), L("Metal_sweep", iron, .45, .8)])


@design("norse/props/workshop/smithy_forge")
def smithy_forge():
    W_, WL_, WD_ = "#7a5a3e", "#94714d", "#4f3628"
    rn = random.Random(7)
    X, Z, H = .72, .5, .82
    pit = lambda c: box("pit", [0, H+.02, .02], [.82, .24, .56], c, mode="sub", round=.2)
    body = []
    for nm, half, at, rot, s in (("front", X, [0, 0, Z-.13], 0, 1), ("back", X, [0, 0, -Z+.13], 0, 2), ("l", Z-.22, [-X+.13, 0, 0], 90, 3), ("r", Z-.22, [X-.13, 0, 0], 90, 4)):
        body.append(wall(nm, half, H-.08, .26, 110+s, h=.245, wmin=.24, wmax=.46, at=at, rot=rot))
    body += [box("fill", [0, (H-.12)/2, 0], [2*X-.3, H-.14, 2*Z-.3], "#6c6a62"),
             grp("top", [box("slab", [0, H-.02, 0], [2*X+.1, .15, 2*Z+.1], CL, round=.12), box("j", [0, H, 0], [.022, .4, 2], J, mode="seam", blend=.02, repeat=lin(3, 1, 1, .52, 0, 0)), pit("#55524a")])]
    # back wall and tapering hood
    body.append(wall("back_wall", X, 1.5, .24, 121, y0=H, h=.23, wmin=.26, wmax=.5, at=[0, 0, -Z+.08]))
    hood = [grp("hood", [box("h", [0, 1.95, -.12], [1.36, .72, .92], "#8c8578", cone=.52, round=.04), box("under", [0, 1.77, -.12], [1.14, .6, .7], DARK, mode="sub", cone=.5)]),
            box("lip", [0, 1.6, .33], [1.46, .14, .12], "#6f6a60", round=.2), box("lips", [.68, 1.6, -.12], [.12, .14, .96], "#6f6a60", mirror="x", round=.2), box("lipb", [0, 1.6, -.56], [1.46, .14, .12], "#6f6a60", round=.2),
            box("stack", [0, 2.55, -.2], [.56, .56, .5], SC[1], round=.04), box("bed", [0, 2.55, -.2], [.8, .022, .8], J, mode="seam", blend=.022, repeat=lin(1, 3, 1, 0, .18, 0)),
            box("cap", [0, 2.88, -.2], [.68, .13, .62], CL, round=.2), box("flue", [0, 2.85, -.2], [.3, .5, .26], DARK, mode="sub")]
    hood[-1] = box("flue", [0, 2.86, -.2], [.3, .4, .26], DARK, mode="sub")
    wood = [box("post", [.68, (H+1.62)/2, .32], [.13, 1.62-H+.06, .13], WD_, mirror="x", round=.2),
            # tool rack: a bare rail with pegs across the front
            box("rail", [0, .6, Z+.09], [1.1, .09, .06], WL_, round=.2), box("arm", [.5, .6, Z+.04], [.08, .09, .12], WD_, mirror="x")]
    pegs = [box("peg", [0, .55, Z+.14], [.04, .12, .04], IR, repeat=lin(6, 1, 1, .19, 0, 0), round=.3)]
    pegs.append(box("peg_top", [0, .6, Z+.125], [.04, .04, .07], IR, repeat=lin(6, 1, 1, .19, 0, 0)))
    coals = [box("bed", [0, H-.085, .02], [.84, .05, .58], "#2a2523", round=.2)]
    for i in range(34):
        x, z = rn.uniform(-.34, .34), rn.uniform(-.2, .23); d = rn.uniform(.08, .14)
        coals.append(box(f"c{i}", R([x, H-.055+.04*max(0, 1-abs(x)*2.5), z]), R([d, d*.7, d*.85]), rn.choice(("#1f1d1c", "#35302c", "#2a2725")), round=.3, rotate=R([rn.uniform(-30, 30), rn.uniform(0, 90), rn.uniform(-30, 30)])))
    # bellows on a stand at the left, nozzle into the hearth
    def teardrop(n, y, th, c, grow=0): return grp(n, [cyl("round", [-.3, y, 0], .29+grow, th, c, round=.15), box("tri", [.02, y, 0], [.6, th, .56+2*grow], c, round=.05), box("cl", [-.3, y, 0], [1.2, th+.02, .6], c, mode="intersect") ] if False else
                                              [cyl("round", [-.28, y, 0], .29+grow, th, c, round=.15), box("tail", [.02, y, 0], [.55, th, .34], c, round=.15, blend=.1), box("neck", [.3, y, 0], [.2, th, .16], c, round=.2, blend=.08)])
    bx, by = -1.0, .74
    bel = [grp("bellows", [teardrop("bot", -.13, .06, WD_), teardrop("top", .14, .06, WL_), box("handle", [-.56, .15, 0], [.2, .06, .1], W_, round=.3)], at=[bx, by, 0])]
    leather = [grp("skin", [teardrop("s", 0, .2, "#6f4128", -.03), box("fold", [-.2, .0, 0], [1.2, .025, .8], "#4a2a1a", mode="seam", blend=.026, repeat=lin(1, 3, 1, 0, .065, 0))], at=[bx, by, 0])]
    wood += [box("bleg", [bx-.4, (by-.14)/2, .17], [.09, by-.14, .09], WD_, mirror="z"), box("bleg2", [bx+.12, (by-.14)/2, .13], [.09, by-.14, .09], WD_, mirror="z"), box("bbar", [bx-.14, .25, 0], [.6, .07, .07], WD_), box("bbar2", [bx-.4, .25, 0], [.07, .07, .36], WD_)]
    nozzle = [rod("noz", (bx+.34, by, 0), (-X+.16, H-.06, 0), .055, IR), cyl("collar", [bx+.4, by, 0], .085, .08, IR, axis="x", round=.2)]
    # stone water trough at the right
    tx = 1.0
    trough = [grp("trough", [box("o", [tx, .27, .06], [.46, .54, .86], SC[2], round=.1), box("i", [tx, .45, .06], [.3, .44, .68], "#55534c", mode="sub", round=.12)]),
              grp("rim", [box("o", [tx, .55, .06], [.52, .1, .92], CL, round=.3), box("i", [tx, .55, .06], [.3, .3, .68], CL, mode="sub", round=.12)])]
    mm = mats(Stone="granite", Hood="clay", Wood="oak", Metal="wrought_iron", Embers="charcoal", Leather="leather")
    return ("Mass: a stone forge hearth with a slab top holding a sunken bed of charcoal, a coursed back wall and posts carrying a tapering hood with a stone chimney; a leather bellows on a stand feeding an iron nozzle at one side, a stone water trough at the other, a bare tool rail with pegs in front. Fire, smoke and water sockets.",
            tags("forge", ["smithy forge", "blacksmith forge", "hearth", "forge with hood", "anvil fire"], "ground", mm, setting=["town", "farm", "home"],
                 sockets={"fire": {"for": "fire", "at": [0, H, .02], "size": .4}, "smoke": {"for": "smoke", "at": [0, 2.96, -.2], "size": .24}, "trough": water(tx, .46, .06, .3)}),
            [L("Stone", body+trough+hood[4:], .93), L("Hood", hood[:4], .9), L("Wood", wood+bel, .8), L("Leather", leather, .7), L("Metal", pegs+nozzle, .45, .8), L("Embers", coals, .9)])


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
