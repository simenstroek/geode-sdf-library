"""Grow sheet 4 rows 7-8: siege engines, treasure, pirate and royal things. Engines shoot to +z."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_02a import treasure_chest, money_bag
from gr_04b import stack, hx, ngon, bipyr
OUT.clear()   # the imports register their own pieces

W, WD, WL, IR, RP = "#a87548", "#7c5433", "#bd8c5a", "#6c7076", "#c7a870"
GO, GO2, GOD = "#e8b542", "#f0c655", "#c8912c"


def beam(n, a, b, w, c, h=None, **k):
    """Square timber from a to b, at any angle in one plane of the axes or across."""
    d = [b[i]-a[i] for i in range(3)]; L = math.sqrt(sum(q*q for q in d))
    rx = math.degrees(math.atan2(d[2], d[1])); rz = -math.degrees(math.atan2(d[0], math.hypot(d[1], d[2])))
    return grp(n, [box(n+"_b", [0, 0, 0], P(w, L, h or w), c, round=.08)], at=P(*[(a[i]+b[i])/2 for i in range(3)]), rotate=[round(rx, 3), 0, round(rz, 3)], **k)


def wheels(layers, parts, r, x, zs, t):
    """Four plank wheels with iron tyres, each a part that spins on its axle."""
    k = 0
    for z in zs:
        for s in (1, -1):
            k += 1; at = [s*x, r, z]
            def band(n, ro, ri, d, c, dx=0): return grp(n, [cyl("o", [0, 0, 0], ro, d, c, axis="x"), cyl("i", [0, 0, 0], ri, d*3, c, axis="x", mode="sub")], at=P(s*x+dx, r, z))
            wood = [grp("disc", [cyl("d", [0, 0, 0], r*.95, t*.75, W, axis="x"),
                                 grp("joints", [bx("a", -t, t, -r*.36, -r*.33, -r, r, WD), bx("b", -t, t, r*.33, r*.36, -r, r, WD)], mode="seam", blend=r*.02)], at=P(*at)),
                    band("felloe", r*.96, r*.74, t, WD), cyl("nave", P(*at), r*.22, t*1.7, WD, axis="x", round=.2)]
            iron = [band("tyre", r, r*.93, t*1.04, IR), cyl("cap", P(s*(x+t*.9), r, z), r*.09, t*.4, IR, axis="x", round=.3)]
            layers += [layer(f"Wood_wheel_{k}", "oak", wood), layer(f"Iron_wheel_{k}", "iron", iron)]
            parts[f"wheel_{k}"] = part([f"Wood_wheel_{k}", f"Iron_wheel_{k}"], "spin", at, [1, 0, 0])


def twist(n, a, L, axis, R, t, c, strands=4, turns=1.0, segs=8):
    """Twisted rope bundle of radius R from a along one axis."""
    out = []
    for s in range(strands):
        pts = []
        for i in range(segs+1):
            u = i/segs; th = 2*math.pi*(s/strands+turns*u); q = [R*math.cos(th), R*math.sin(th)]
            q.insert(axis, L*u); pts.append(P(*[a[j]+q[j] for j in range(3)]))
        out += [rod(f"{n}{s}_{i}", p, q, t, c, round_=1) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    return out


@piece("catapult")
def catapult():
    # onager 4 m long, 3 m high: arm in a twisted skein, padded stop beam, winch at the back
    frame, rope, iron, lay, parts = [], [], [], [], {}
    for s in (1, -1):
        x = s*.75
        frame += [bx(f"rail{s}", x-.11, x+.11, .42, .76, -2.0, 2.0, W, round=.08),
                  beam(f"post{s}", (x, .7, .86), (x, 2.42, .56), .19, W), beam(f"brace_f{s}", (x, .72, 1.82), (x, 1.95, .68), .15, WD),
                  beam(f"brace_r{s}", (x, .72, -.5), (x, 1.8, .66), .15, WD), bx(f"cheek{s}", x-.09, x+.09, .7, 1.14, -1.82, -1.56, WD, round=.08)]
        iron += [cyl(f"washer{s}", [s*.89, .6, .1], .21, .07, IR, axis="x", round=.15), beam(f"key{s}", (s*.93, .36, .1), (s*.93, .84, .1), .07, IR),
                 cyl(f"collar{s}", [s*.875, 1.0, -1.69], .11, .04, IR, axis="x")]
        frame += [rod(f"spoke{s}{i}", (s*.93, 1.0-.3*cs(a), -1.69-.3*sn(a)), (s*.93, 1.0+.3*cs(a), -1.69+.3*sn(a)), .035, WL, round_=1) for i, a in enumerate((25, 115))]
    frame += [bx(f"cross{i}", -.7, .7, .44, .68, z-.11, z+.11, WD, round=.08) for i, z in enumerate((-1.86, .95, 1.86))]
    frame += [cyl("drum", [0, 1.0, -1.69], .12, 1.9, WD, axis="x"), bx("stop", -.88, .88, 2.06, 2.34, .5, .72, WD, round=.1)]
    for z in (-1.4, 1.4): iron.append(rod(f"axle{z}", (-1.1, .48, z), (1.1, .48, z), .06, IR))
    cloth = [cyl("pad", [0, 2.2, .47], .15, .7, "#cdb48a", axis="x", round=.5)]
    rope += [cyl("skein", [0, .6, .1], .13, 1.68, "#a98a58", axis="x")] + twist("strand", (-.66, .6, .1), 1.32, 0, .125, .045, RP, 5, 1.2, 10)
    rope += [cyl(f"wrap{i}", [0, 2.2, .47], .162, .045, RP, axis="x") if False else torus(f"wrap{i}", [x, 2.2, .47], .15, .022, RP, axis="x") for i, x in enumerate((-.27, .27))]
    u = (0, cs(45), -sn(45)); at = lambda d: (0, .6+u[1]*d, .1+u[2]*d)
    bowl = shell("bowl", [[.13, 0], [.25, .05], [.31, .14], [.33, .22]], .055, WD, floor=.06)
    arm = [grp("arm", [lathe("shaft", [0, 0, 0], [[.12, -.2], [.11, .7], [.075, 2.25]], W),
                       grp("cup", [bowl], at=[0, 2.45, -.05], rotate=[90, 0, 0])], at=[0, .6, .1], rotate=[-45, 0, 0])]
    iron += [grp("straps", [cyl(f"b{i}", [0, y, 0], r, .08, IR) for i, (y, r) in enumerate(((.45, .128), (1.55, .11), (2.05, .098)))], at=[0, .6, .1], rotate=[-45, 0, 0])]
    hook = at(1.55); hook = (0, hook[1]-.08, hook[2]-.08)
    rope += [rod("pull", (0, 1.1, -1.69), hook, .038, RP, round_=1)] + [torus(f"coil{i}", [x, 1.0, -1.69], .13, .032, RP, axis="x") for i, x in enumerate((-.07, 0, .07))]
    iron.append(torus("eye", P(*hook), .07, .026, IR, axis="x"))
    wheels(lay, parts, .48, 1.08, (-1.4, 1.4), .17)
    return ("Catapult 4 m: onager arm with spoon bucket in a twisted rope skein, padded stop beam, winch and pull rope, four spinning wheels",
            [layer("Wood", "oak", frame), layer("Wood_arm", "oak", arm), layer("Iron", "iron", iron), layer("Rope", "rope", rope), layer("Cloth", "canvas", cloth)] + lay, {"parts": parts})


@piece("battering_ram")
def battering_ram():
    # ram 5 m long, 2.7 m high: iron-headed log slung on ropes from the ridge beam of an A-frame carriage
    frame, rope, iron, lay, parts = [], [], [], [], {}
    for s in (1, -1):
        frame.append(bx(f"rail{s}", s*.9-.11, s*.9+.11, .36, .66, -1.85, 1.85, W, round=.08))
        for i, z in enumerate((-1.45, 0, 1.45)):
            frame += [beam(f"leg{s}{i}", (s*.9, .55, z), (s*.68, 2.05, z), .18, W), beam(f"raft{s}{i}", (s*.7, 2.0, z), (0, 2.6, z), .17, W)]
        for i, (a, b) in enumerate(((-1.4, -.05), (1.4, .05))):
            frame.append(beam(f"diag{s}{i}", (s*.89, .66, a), (s*.69, 1.98, b), .11, WD))
        frame.append(beam(f"plate{s}", (s*.68, 2.04, -1.62), (s*.68, 2.04, 1.62), .14, WD))
    frame += [bx("ridge", -.11, .11, 2.5, 2.72, -1.75, 1.75, WD, round=.08)]
    frame += [bx(f"cross{i}", -.85, .85, .4, .62, z-.1, z+.1, WD, round=.08) for i, z in enumerate((-1.65, 0, 1.65))]
    for z in (-1.15, 1.15): iron.append(rod(f"axle{z}", (-1.22, .44, z), (1.22, .44, z), .055, IR))
    Y = 1.2
    log = [grp("log", [cyl("trunk", [0, Y, .1], .3, 4.4, "#8d5f39", axis="z", round=.05),
                       cyl("ring", [0, Y, -2.1], .17, .05, WL, axis="z", mode="sub")])]
    def band(n, z, L, r, c=IR): return grp(n, [cyl("o", [0, Y, z], r, L, c, axis="z", round=.08), cyl("i", [0, Y, z], .28, L+.2, c, axis="z", mode="sub")])
    head = [cyl("cap", [0, Y, 2.45], .35, .42, IR, axis="z", round=.12), grp("nose", [lathe("n", [0, 0, 0], [[.33, 0], [.3, .12], [.2, .22], [.07, .27]], "#585c62")], at=[0, Y, 2.65], rotate=[90, 0, 0])]
    iron += head + [band("b1", 2.1, .1, .335), band("b2", .0, .1, .325), band("b3", -1.95, .14, .335)]
    for z in (-.75, .75):
        rope.append(torus(f"loop{z}", [0, Y, z], .318, .035, RP, axis="z"))
        rope.append(torus(f"knot{z}", [0, 2.61, z], .14, .035, RP, axis="z"))
        rope += [rod(f"hang{z}{s}", (s*.318, Y, z), (s*.1, 2.51, z), .035, RP, round_=1) for s in (1, -1)]
    wheels(lay, parts, .44, 1.14, (-1.15, 1.15), .17)
    return ("Battering ram 5 m: iron-capped log slung on ropes from the ridge of a timber A-frame carriage, four spinning wheels",
            [layer("Wood", "oak", frame), layer("Log", "log", log), layer("Iron", "iron", iron), layer("Rope", "rope", rope)] + lay, {"parts": parts})


@piece("ballista")
def ballista():
    # 2.6 m long, 2.5 m span: two arms in upright skeins, stock with trough and slider, winch, cross-footed stand
    wood, rope, iron = [], [], []
    Z, Y = .7, 1.335
    wood += [bx("stock", -.13, .13, 1.0, 1.25, -1.45, .95, W, round=.08),
             bx("lip", .06, .12, 1.24, 1.3, -1.35, .95, WD, mirror="x", round=.1),
             bx("slider", -.055, .055, 1.245, 1.295, -.85, -.1, WL, round=.1)]
    wood += [bx("top", -.8, .8, 1.66, 1.82, Z-.11, Z+.11, WD, round=.08), bx("bot", -.8, .8, .88, 1.02, Z-.11, Z+.11, WD, round=.08)]
    for i, x in enumerate((.21, .72)):
        wood.append(bx(f"up{i}", x-.055, x+.055, .9, 1.78, Z-.06, Z+.06, W, mirror="x", round=.08))
    for s in (1, -1):
        rope += [cyl(f"skein{s}", [s*.465, 1.34, Z], .095, .72, "#a98a58")] + twist(f"tw{s}", (s*.465, 1.0, Z), .68, 1, .09, .032, RP, 4, .9, 7)
        for j, y in enumerate((1.845, .855)):
            iron += [cyl(f"washer{s}{j}", [s*.465, y, Z], .15, .06, IR, round=.15), bx(f"key{s}{j}", s*.465-.17, s*.465+.17, y+(.02 if j == 0 else -.06), y+(.06 if j == 0 else -.02), Z-.03, Z+.03, IR)]
        a, m, t = (s*.42, Y, Z+.02), (s*.85, Y, .48), (s*1.25, Y, .2)
        wood += [rod(f"arm_a{s}", a, m, .075, "#8d5f39", round_=1), rod(f"arm_b{s}", m, t, .052, "#8d5f39", round_=1)]
        iron.append(ball(f"nock{s}", list(t), .1, IR))
        rope.append(rod(f"string{s}", t, (0, Y, -.47), .016, "#e3d3a8", round_=1))
    bolt = [rod("shaft", (0, Y, -.43), (0, Y, 1.12), .032, WL), grp("point", [lathe("p", [0, 0, 0], [[.04, 0], [.065, .07], [.012, .27]], "#a9aeb4")], at=[0, Y, 1.1], rotate=[90, 0, 0])]
    bolt += [bx("fin_v", -.008, .008, Y-.085, Y+.085, -.42, -.22, "#9a4a3c"), bx("fin_h", -.085, .085, Y-.008, Y+.008, -.42, -.22, "#9a4a3c")]
    iron += [bx("claw", -.07, .07, 1.28, 1.37, -.55, -.46, IR, round=.2)]
    iron += [bx(f"band{i}", -.138, .138, .99, 1.262, z, z+.07, IR) for i, z in enumerate((-.95, .42))]
    wood += [bx("cheek", .13, .2, .98, 1.28, -1.42, -1.22, WD, mirror="x"), cyl("drum", [0, 1.14, -1.32], .085, .52, WD, axis="x")]
    for s in (1, -1):
        wood += [rod(f"spike{s}{i}", (s*.24, 1.14-.27*cs(a), -1.32-.27*sn(a)), (s*.24, 1.14+.27*cs(a), -1.32+.27*sn(a)), .028, WL, round_=1) for i, a in enumerate((20, 110))]
    rope.append(rod("haul", (0, 1.2, -1.32), (0, 1.3, -.82), .022, RP, round_=1))
    wood += [bx("foot_x", -.75, .75, 0, .13, -.2, -.02, WD, round=.1), bx("foot_z", -.09, .09, 0, .13, -1.0, .75, WD, round=.1),
             bx("post", -.11, .11, .1, 1.02, -.22, 0, W, round=.08), bx("head", -.17, .17, .9, 1.02, -.38, .16, WD, round=.08)]
    wood += [beam(f"strut{s}", (s*.65, .1, -.11), (s*.08, .72, -.11), .1, W) for s in (1, -1)]
    wood += [beam("strut_b", (0, .1, -.9), (0, .72, -.17), .1, W), beam("strut_f", (0, .1, .66), (0, .72, -.05), .1, W)]
    return ("Ballista 2.6 m: two arms in upright rope skeins with washers, string held by a claw on the slider, bolt in the trough, winch, cross-footed stand",
            [layer("Wood", "oak", wood), layer("Wood_bolt", "lumber", bolt[:1]+bolt[2:]), layer("Iron_bolt", "iron", [bolt[1]]), layer("Iron", "iron", iron), layer("Rope", "rope", rope)],
            {"parts": {"bolt": part(["Wood_bolt", "Iron_bolt"], "loose")}})


@piece("siege_tower")
def siege_tower():
    # 12 m tall, 4.5 m square: tapering timber tower, planked front with a drawbridge, open braced sides, ladders inside
    wood, dark, iron, lay, parts = [], [], [], [], {}
    hw = lambda y: 1.9-(y-1.0)*.5/9.6
    tilt = -math.degrees(math.atan(.5/9.6))
    for sx in (1, -1):
        for sz in (1, -1):
            wood.append(beam(f"post{sx}{sz}", (sx*hw(.8), .8, sz*hw(.8)), (sx*hw(10.6), 10.6, sz*hw(10.6)), .32, W))
    floors = (1.2, 4.3, 7.4, 10.5)
    for i, y in enumerate(floors):
        h = hw(y)+.17
        deck = [bx("deck", -h, h, y-.14, y+.1, -h, h, WD)]
        if i: deck.append(bx("hatch", -.55, .55, y-.3, y+.3, -h+.2, -h+1.2, WD, mode="sub"))
        dark.append(grp(f"floor{i}", deck))
    def panel(n, y0, y1, slit=False):
        a, b, L = hw(y0)+.1, hw(y1)+.1, y1-y0
        kids = [poly("plate", [(-a, 0), (a, 0), (b, L), (-b, L)], -.07, .07, WL),
                grp("boards", [bx("l", x-.02, x+.02, -.1, L+.1, .03, .2, WD) for x in (-1.2, -.8, -.4, 0, .4, .8, 1.2)], mode="seam", blend=.05)]
        if slit: kids.append(bx("slit", -.09, .09, L*.45, L*.75, -.3, .3, WD, mode="sub"))
        return grp(n, kids, at=[0, y0, hw(y0)+.06], rotate=[round(tilt, 3), 0, 0])
    wood += [panel("front1", 1.2, 4.3), panel("front2", 4.3, 7.4, True), grp("side1", [grp("turn", [panel("p", 1.2, 4.3)], rotate=[0, 90, 0])], mirror="x")]
    for i, (y0, y1) in enumerate(((1.2, 4.3), (4.3, 7.4), (7.4, 10.5))):
        a, b = hw(y0+.15), hw(y1-.2)
        if i:
            wood += [beam(f"sd{i}{j}", (a, y0+.1, s*a), (b, y1-.1, -s*b), .17, W, mirror="x") for j, s in enumerate((1, -1))]
        wood += [beam(f"bk{i}a", (-a, y0+.1, -a), (b, y1-.1, -b), .17, W)]
        L = y1-y0
        for s in (1, -1):
            dark.append(beam(f"lad{i}{s}", (s*.3, y0, -hw(y0)+.95), (s*.3, y1+.55, -hw(y1)+.3), .13, WD))
        dark += [rod(f"rung{i}_{k}", (-.3, y0+L*k/8, -hw(y0)+.95-(.65*(L*k/8))/(L+.55)-(hw(y1)-hw(y0))*0), (.3, y0+L*k/8, -hw(y0)+.95-(.65*(L*k/8))/(L+.55)), .065, W) for k in range(1, 8)]
    # parapet: boards with notches on all four sides
    h = hw(10.5)+.12
    def crenel(n, c=W):
        return grp(n, [bx("wall", -h, h, 10.55, 11.95, h-.14, h, c)] + [bx(f"n{j}", x-.19, x+.19, 11.45, 12.2, 0, 3, c, mode="sub") for j, x in enumerate((-.68, 0, .68))]
                   + [grp("boards", [bx("l", x-.015, x+.015, 10.4, 12.2, h-.03, h+.1, WD) for x in (-1.0, -.34, .34, 1.0)], mode="seam", blend=.04)])
    wood += [grp("para_fb", [crenel("f"), grp("back", [crenel("b")], rotate=[0, 180, 0])]), grp("para_lr", [grp("l", [crenel("c")], rotate=[0, 90, 0])], mirror="x"),
             bx("cap", h-.2, h+.04, 10.4, 12.0, h-.2, h+.04, WD, mirror="xz", round=.08)]
    # drawbridge, shut, hinged at the third floor
    zb = hw(7.45)+.14
    bridge = [grp("bridge", [bx("plate", -1.25, 1.25, 0, 2.9, 0, .14, W),
                             grp("boards", [bx("l", x-.02, x+.02, -.1, 3, .1, .3, WD) for x in (-.83, -.42, 0, .42, .83)], mode="seam", blend=.05),
                             bx("batten1", -1.27, 1.27, .35, .55, .1, .22, WD), bx("batten2", -1.27, 1.27, 2.35, 2.55, .1, .22, WD)],
                  at=[0, 7.5, zb], rotate=[round(tilt, 3), 0, 0])]
    iron += [cyl("hinge", [.8, 7.5, zb+.06], .1, .4, IR, axis="x", mirror="x")]
    iron += [rod(f"chain{s}", (s*1.2, 9.85, hw(9.85)+.22), (s*1.3, 10.75, h), .07, IR, round_=1) for s in (1, -1)]
    for z in (-1.3, 1.3):
        iron.append(rod(f"axle{z}", (-2.3, .85, z), (2.3, .85, z), .12, IR))
        dark.append(bx(f"axlebeam{z}", -1.95, 1.95, .8, 1.12, z-.17, z+.17, WD))
    dark += [bx("sill", 1.65, 1.95, .8, 1.12, -1.95, 1.95, WD, mirror="x")]
    wheels(lay, parts, .85, 2.2, (-1.3, 1.3), .32)
    parts["bridge"] = part(["Wood_bridge"], "hinge", [0, 7.5, zb], [1, 0, 0])
    return ("Siege tower 12 m: tapering four-storey timber tower, planked front with drawbridge, braced sides and back, ladders, notched parapet, four great wheels",
            [layer("Wood", "lumber", wood, hollow=True), layer("Wood_frame", "oak", dark, hollow=True), layer("Wood_bridge", "lumber", bridge), layer("Iron", "iron", iron)] + lay, {"parts": parts})


def goblet(n, at, k=1.0, rot=(0, 0, 0)):
    prof = [[.052*k, 0], [.055*k, .008*k], [.016*k, .028*k], [.012*k, .075*k]]
    cup = shell("cup", [[.014*k, .07*k], [.046*k, .098*k], [.057*k, .14*k], [.06*k, .185*k]], .006*k, GO2, floor=.008*k, inside=GOD)
    return grp(n, [lathe("foot", [0, 0, 0], prof, GO2), ball("knop", [0, .055*k, 0], .033*k, GO2), cup, torus("lip", [0, .183*k, 0], .058*k, .004*k, GO2), torus("band", [0, .14*k, 0], .058*k, .004*k, GOD)], at=P(*at), rotate=list(rot))


@piece("treasure_pile")
def treasure_pile():
    # 1.1 m across, .35 high: a low mound of gold coins with goblets and jewels
    pr = [(0, .21), (.1, .19), (.22, .13), (.34, .07), (.44, .025), (.52, .0)]
    def hat(r):
        for (a, ha), (b, hb) in zip(pr, pr[1:]):
            if r <= b: return ha+(hb-ha)*(r-a)/(b-a), math.degrees(math.atan((ha-hb)/(b-a)))
        return 0, 0
    rnd = random.Random(7)
    coins = [lathe("mound", [0, 0, 0], [[.49, 0], [.34, .065], [.22, .124], [.1, .182], [.015, .2]], GOD)]
    N = 150
    for i in range(N):
        r = .52*math.sqrt((i+.5)/N); th = i*137.508+rnd.uniform(-8, 8); y, b = hat(r)
        x, z = r*sn(th), r*cs(th)
        coins.append(cyl(f"c{i}", P(x, max(.009, y+rnd.uniform(.002, .016)), z), .046, .015, rnd.choice([GO, GO2, "#dca434"]), round=.2,
                         rotate=[round(b*cs(th)+rnd.uniform(-16, 16), 1), 0, round(-b*sn(th)+rnd.uniform(-16, 16), 1)]))
    cups = [goblet("g1", (-.02, .185, -.14), 1.25), goblet("g2", (.2, .125, -.03), 1.15, (0, 0, -7)), goblet("g3", (-.33, .122, .07), 1.15, (0, 0, 110))]
    gems = []
    for i, (x, z, c) in enumerate(((.03, .1, "#2f62c8"), (.15, .25, "#c22f62"), (-.19, .24, "#35a89a"), (-.33, .24, "#c23a32"), (.3, .2, "#35a89a"), (.02, .34, "#2f62c8"))):
        y = hat(math.hypot(x, z))[0]+.008
        gems.append(grp(f"gem{i}", [bipyr("s", -.022, .008, .034, .044, c, 6)], at=P(x, y+.012, z), rotate=[12, i*40, 8]))
    return "Treasure pile: low mound of gold coins with three goblets and six cut jewels", [layer("Gold", "gold", coins[:1]), *[layer(f"Gold_{q+1}", "gold", coins[1+q::3]) for q in range(3)], layer("Gold_cups", "gold", cups), layer("Gemstone", "gemstone", gems)], {"setting": ["castle"]}


def coin_flat(n, x, y, z, rnd, tilt=0):
    r = .030
    rot = [round(rnd.uniform(-tilt, tilt), 1), 0, round(rnd.uniform(-tilt, tilt), 1)]
    return grp(n, [cyl("d", [0, 0, 0], r, .009, rnd.choice([GO, GO2]), round=.2), cyl("f", [0, .0046, 0], r*.66, .003, GOD, mode="sub")], at=P(x, y, z), rotate=rot)


@piece("gold_coins_pouch")
def gold_coins_pouch():
    # the money bag, 31 cm, with gold in its mouth and coins stacked at its foot
    about, layers, tags = money_bag()
    rnd = random.Random(3)
    coins = [ball("fill", [0, .272, 0], [.09, .03, .09], GOD)]
    for i, (x, y, z, rx, rz) in enumerate(((0, .292, .004, 8, 4), (0, .283, .033, 34, 0), (.029, .282, .016, 20, -30), (.029, .281, -.018, -18, -30), (0, .283, -.033, -34, 3), (-.029, .281, -.017, -18, 30), (-.028, .282, .017, 22, 28))):
        coins.append(cyl(f"m{i}", [x, y + .011, z], .022, .008, GO2 if i % 2 else GO, round=.2, rotate=[rx, 0, rz]))
    for i, (x, z, n) in enumerate(((.098, .096, 6), (.152, .072, 4), (.146, .130, 2))):
        coins += [coin_flat(f"s{i}_{k}", x+rnd.uniform(-.004, .004), .0045+k*.0088, z+rnd.uniform(-.004, .004), rnd) for k in range(n)]
    for i, (x, z) in enumerate(((-.118, .07), (-.075, .115), (.035, .128), (.145, .013))):
        coins.append(coin_flat(f"l{i}", x, .0045, z, rnd))
    return "Pouch of gold: tied cloth sack with coins showing in its mouth, stacks and loose coins at its foot", layers + [layer("Gold", "gold", coins)], {"mount": "surface"}


@piece("gold_nugget")
def gold_nugget():
    # a big nugget, 8 cm: one lumpy mass, flat facets and hollows, flat underneath
    C = "#dfae3c"; rnd = random.Random(8)
    mass = []
    for i, (x, y, z, w, h, d) in enumerate(((0, .024, 0, .044, .040, .036), (-.02, .018, .004, .032, .032, .030), (.022, .017, 0, .034, .028, .028), (.002, .040, -.002, .030, .026, .026),
                                             (.016, .030, .010, .026, .024, .022), (-.012, .030, -.012, .028, .026, .022), (.004, .014, .016, .030, .024, .020))):
        mass.append(box(f"lump{i}", [x, y, z], [w, h, d], C, round=.22, rotate=[rnd.randint(-40, 40), rnd.randint(-45, 45), rnd.randint(-40, 40)], blend=.0035 if i else 0))
    for i, (x, y, z, r) in enumerate(((-.012, .037, .024, .012), (.014, .016, .032, .011), (-.035, .02, .013, .011), (.008, .058, .006, .011), (.038, .030, -.004, .012), (-.027, .037, -.028, .014), (.006, .022, -.032, .014))):
        mass.append(ball(f"pit{i}", [x, y, z], r, "#c4932c", mode="sub", blend=.007))
    mass.append(bx("floor", -.1, .1, -.1, .002, -.1, .1, C, mode="sub", blend=.001))
    return "Gold nugget 8 cm: one lumpy faceted mass with small hollows", [layer("Gold", "gold", [grp("nugget", mass, at=[0, -.002, 0])], rough=.35)], {"mount": "surface"}


@piece("pirate_flag")
def pirate_flag():
    # pole 2.4 m, black cloth 1.3 x .85 m waving, skull and crossed cutlasses lying in the cloth on both sides
    K, B, WO = "#2c2c31", "#ece6d6", "#8a5f3b"
    Y, a, sag, x0 = 1.87, .2167, .048, .03
    R0 = (a*a+sag*sag)/(2*sag)
    def wave(n, t, c):
        out = []
        for i, side in enumerate((1, -1, 1)):
            x = x0+a*(2*i+1); zc = -side*(R0-sag)*1.0
            out.append(grp(f"{n}{i}", [cyl("o", [x, Y, zc], R0+t/2, .86, c), cyl("i", [x, Y, zc], R0-t/2, 1, c, mode="sub"),
                                       bx("keep", x-a-.004, x+a+.004, 1, 3, *((-.03, .3) if side > 0 else (-.3, .03)), c, mode="intersect")]))
        return grp(n, out)
    edge = [cyl("dip", [.55, Y+1.66, 0], 1.25, .6, K, axis="z", mode="sub"), cyl("dip2", [1.05, Y-1.66, 0], 1.25, .6, K, axis="z", mode="sub")]
    black = grp("cloth", [wave("w", .026, K)] + edge)
    cx, cy = x0+.65, Y+.11
    def disc(n, x, y, r, **k): return cyl(n, P(x, y, 0), r, .6, B, axis="z", **k)
    def bar(n, p, q, w, **k): return box(n, P((p[0]+q[0])/2, (p[1]+q[1])/2, 0), P(math.dist(p, q), w, .6), B, rotate=[0, 0, round(math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 2)], **k)
    mark = [disc("cranium", cx, cy+.04, .145), bx("jaw", cx-.082, cx+.082, cy-.165, cy-.05, -.3, .3, B)]
    for s in (1, -1):
        pts = [(cx-s*.30, cy-.33), (cx-s*.14, cy-.27), (cx+s*.02, cy-.235), (cx+s*.17, cy-.17), (cx+s*.28, cy-.075), (cx+s*.34, cy+.04)]
        mark += [bar(f"bl{s}{i}", p, q, .052-.006*i) for i, (p, q) in enumerate(zip(pts[1:], pts[2:]))]
        mark += [disc(f"j{s}{i}", p[0], p[1], .025-.0028*i) for i, p in enumerate(pts[1:-1])]
        mark += [bar(f"grip{s}", pts[0], pts[1], .036), bar(f"guard{s}", (pts[1][0]+s*.026, pts[1][1]-.07), (pts[1][0]-s*.026, pts[1][1]+.07), .03),
                 disc(f"pom{s}", pts[0][0], pts[0][1], .034)]
    emblem = grp("emblem", [wave("e", .034, B), grp("outline", mark, mode="intersect"),
                            disc("eye_l", cx-.062, cy+.02, .043, mode="sub"), disc("eye_r", cx+.062, cy+.02, .043, mode="sub"),
                            bar("nose_l", (cx-.022, cy-.062), (cx, cy-.025), .018, mode="sub"), bar("nose_r", (cx+.022, cy-.062), (cx, cy-.025), .018, mode="sub"),
                            bx("mouth", cx-.06, cx+.06, cy-.118, cy-.108, -.3, .3, B, mode="sub")]
                           + [bx(f"tooth{i}", cx+x-.006, cx+x+.006, cy-.145, cy-.085, -.3, .3, B, mode="sub") for i, x in enumerate((-.032, 0, .032))])
    pole = [rod("pole", (0, 0, 0), (0, 2.36, 0), .028, WO)]
    iron = [ball("knob", [0, 2.42, 0], [.085, .11, .085], "#9a9ea3"), cyl("collar", [0, 2.355, 0], .04, .04, "#9a9ea3"), cyl("shoe", [0, .04, 0], .033, .08, "#6c7076")]
    ties = [cyl(f"tie{i}", [0, y, 0], .042, .05, K, round=.3) for i, y in enumerate((Y+.38, Y-.38))]
    ties += [bx(f"tab{i}", 0, .06, y-.024, y+.024, -.013, .013, K) for i, y in enumerate((Y+.38, Y-.38))]
    return ("Pirate flag: waving black cloth with skull over crossed cutlasses, tied to a 2.4 m wooden pole with an iron knob",
            [layer("Wood", "lumber", pole), layer("Iron", "iron", iron), layer("Cloth", "cloth", [black]+ties), layer("Cloth_emblem", "cloth", [emblem])], {"mount": "ground"})


@piece("pirate_chest_locked")
def pirate_chest_locked():
    # the treasure chest (.66 wide), shut, riveted and padlocked
    _, layers, tags = treasure_chest()
    by = {l["name"]: l for l in layers}
    for n in ("Wood_lid", "Iron_lid"):
        for s in by[n]["shapes"]: s.pop("rotate", None)
    I, RV, W_ = "#63686d", "#a7abb0", "#a36f43"
    rv = [ball("fr", [x, y, .187], .013, RV, mirror="z") for x in (-.288, -.168, .168, .288) for y in (.03, .085, .19, .238)]
    for x in (-.288, -.1675, .1675, .288):
        for a in (10, 40, 68, 112, 140, 170):
            rv.append(ball("lr", P(x, .252+.186*sn(a), .186*cs(a)), .014, RV))
    lidi = by["Iron_lid"]["shapes"][0]["children"]
    lidi[:] = [c for c in lidi if c["name"] != "staple"] + [torus("staple", [0, -.03, .387], .014, .0042, I, axis="x")]
    ends = grp("ends", [cyl("disc", [.3015, 0, .18], .174, .007, "#8f5f37", axis="x", round=0, mirror="x"), bx("low", -.4, .4, -.3, .006, -.1, .5, W_, mode="sub")], at=[0, .252, -.18])
    by["Wood_lid"]["shapes"].append(ends)
    by["Iron"]["shapes"].append(cyl("hinge", [.168, .252, -.19], .012, .07, I, axis="x", mirror="x"))
    lock = [torus("shackle", [0, .2, .207], .022, .0065, RV, axis="z"), bx("body", -.038, .038, .13, .192, .19, .222, "#8b8f94", round=.2),
            cyl("hole", [0, .168, .222], .009, .012, "#1d1d1f", axis="z", mode="sub"), bx("slot", -.0035, .0035, .144, .168, .217, .23, "#1d1d1f", mode="sub")]
    out = [by["Wood"], by["Iron"], by["Wood_lid"], by["Iron_lid"], layer("Steel", "steel", rv[:16]), layer("Steel_lid", "steel", rv[16:]), layer("Steel_lock", "steel", lock)]
    return ("Locked pirate chest: shut, iron-bound and riveted, vaulted lid, padlock on the hasp", out,
            {"parts": {"lid": part(["Wood_lid", "Iron_lid", "Steel_lid"], "hinge", [0, .252, -.18], [1, 0, 0]), "lock": part(["Steel_lock"], "loose")}, "setting": ["castle"], "is": "locked_pirate_chest"})


@piece("message_scroll")
def message_scroll():
    # parchment 34 cm long, 7 cm across, lying; rolled end shows its turns, red ribbon and wax seal
    Pa, Pd, Rd, Wx = "#ead7ac", "#d8c08e", "#9c2f36", "#8e2630"
    Y = .0345
    pts = []
    for i in range(41):
        u = i/40; th = 80-900*(1-u); rr = .007+.0235*u
        pts.append((rr*cs(th), Y+rr*sn(th)))
    gap = []
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        L = math.dist(p, q); ang = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
        gap.append(box(f"g{i}", P(.17, (p[1]+q[1])/2, (p[0]+q[0])/2), P(.07, .0034, L+.002), Pd, rotate=[round(-ang, 2), 0, 0]))
    paper = [grp("sheet", [cyl("roll", [0, Y, 0], .034, .34, Pa, axis="x", round=.03), grp("turns", gap, mode="sub"),
                           grp("turns_l", [grp("copy", gap)], at=[-.34, 0, 0], mode="sub"),
                           box("edge", P(0, Y+.0335*sn(115), .0335*cs(115)), [.336, .0036, .016], Pa, rotate=[25, 0, 0])])]
    band = [grp("band", [cyl("o", [.02, Y, 0], .037, .03, Rd, axis="x"), cyl("i", [.02, Y, 0], .0338, .06, Rd, axis="x", mode="sub")])]
    def tail(n, x, turn):
        plate = poly("p", [(-.014, -.058), (.014, -.058), (.008, .004), (-.008, .004)], -.002, .002, Rd)
        notch = box("v", [0, -.058, 0], [.016, .016, .02], Rd, rotate=[0, 0, 45], mode="sub")
        return grp(n, [grp("flat", [plate, notch], rotate=[0, 0, turn])], at=[x, .0225, .0365], rotate=[-70, 0, 0])
    band += [tail("t1", .012, -20), tail("t2", .028, 20)]
    n = (0, sn(40), cs(40))
    seal = [grp("seal", [cyl("blob", [0, 0, 0], .024, .009, Wx, round=.5), ball("drip", [.017, 0, .012], [.018, .008, .018], Wx, blend=.006), ball("drip2", [-.019, 0, -.006], [.016, .008, .016], Wx, blend=.006),
                         torus("stamp", [0, .005, 0], .013, .0022, "#a5313c"), ball("dot", [0, .0045, 0], [.009, .005, .009], "#a5313c")], at=P(.02, Y+.0395*n[1], .0395*n[2]), rotate=[50, 0, 0])]
    return "Message scroll: rolled parchment with visible turns, red ribbon, wax seal and forked tails", [layer("Paper", "paper", paper), layer("Cloth", "silk", band), layer("Wax", "wax", seal)], {"mount": "surface"}


@piece("ship_wheel")
def ship_wheel():
    # helm 1.2 m over the handles, back plate on the wall, wheel turns about z
    Wc, Wd, Br = "#a86a3e", "#7d4a2b", "#c9a05a"
    Y, Z = .6, .13
    def ringz(n, ro, ri, d, c, z, rd=0): return grp(n, [cyl("o", [0, Y, z], ro, d, c, axis="z", round=rd), cyl("i", [0, Y, z], ri, d*3, c, axis="z", mode="sub")])
    prof = [[.028, .07], [.022, .14], [.036, .18], [.021, .24], [.028, .33], [.028, .42], [.02, .455], [.034, .50], [.037, .55], [.03, .585], [.012, .6]]
    wood = [ringz("rim", .44, .35, .07, Wc, Z, .2), cyl("hub", [0, Y, Z], .105, .11, Wc, axis="z", round=.2)]
    wood += [grp(f"spoke{i}", [lathe("s", [0, 0, 0], prof, Wd if False else Wc)], at=[0, Y, Z], rotate=[0, 0, i*45]) for i in range(8)]
    wood += [ringz("inlay", .405, .385, .012, Wd, Z+.035), ringz("inlay_b", .405, .385, .012, Wd, Z-.035)]
    brass = [ringz("plate", .082, .03, .016, Br, Z+.06, .2), cyl("cap", [0, Y, Z+.07], .033, .04, Br, axis="z", round=.5)]
    brass += [ball(f"pin{i}", P(.395*sn(i*45), Y+.395*cs(i*45), Z+.04), .024, Br) for i in range(8)]
    fix = [cyl("flange", [0, Y, .0125], .09, .025, "#6c7076", axis="z", round=.2), cyl("axle", [0, Y, .055], .04, .11, "#6c7076", axis="z")]
    return ("Ship's wheel 1.2 m: thick rim, eight turned spokes running out into handles, brass hub, on a wall plate",
            [layer("Wood", "oak", wood, finish="varnished"), layer("Brass", "brass", brass), layer("Iron", "iron", fix)],
            {"mount": "wall", "parts": {"wheel": part(["Wood", "Brass"], "spin", [0, Y, Z], [0, 0, 1])}})


@piece("ship_anchor")
def ship_anchor():
    # admiralty anchor 1.3 m: arms in the xy plane, stock across them along z
    I, Id = "#5d5a5c", "#4c494b"
    shank = [lathe("shank", [0, 0, 0], [[.06, .05], [.04, 1.04]], I)]
    crown = [ball("crown", [0, .085, 0], [.16, .17, .11], I, blend=.04)]
    arms = []
    for s, k in (("r", 1), ("l", -1)):
        arms.append(spl(f"arm_{s}", [[0, .07, 0, .06], [k*.22, .1, 0, .048], [k*.39, .24, 0, .036], [k*.47, .50, 0, .008]], I, blend=.03))
        tip, base = (k*.475, .52), (k*.40, .27)
        ux, uy = (tip[0]-base[0]), (tip[1]-base[1]); L = math.hypot(ux, uy)
        ang = math.degrees(math.atan2(-ux, uy))
        arms.append(grp(f"palm_{s}", [grp("face", [poly("fl", [(-.028, 0), (.028, 0), (.105, .045), (0, .25), (-.105, .045)] if False else [(-.11, .045), (0, 0), (.11, .045), (0, .22)], -.014, .014, I, soft=.008)], rotate=[0, k*35, 0])],
                        at=[base[0], base[1], 0], rotate=[0, 0, round(ang, 2)], blend=.012))
    top = [cyl("boss", [0, .93, 0], .06, .12, Id, round=.2), torus("eye", [0, 1.07, 0], .032, .018, Id, axis="x"), torus("ring", [0, 1.165, 0], .10, .022, I, axis="z")]
    stock = [cyl("stock", [0, .93, 0], .032, .86, I, axis="z", round=.2), ball("end", [0, .93, .43], .095, Id), ball("end2", [0, .93, -.43], .095, Id), cyl("collar", [0, .93, 0], .045, .2, Id, axis="z", round=.2)]
    return "Ship anchor 1.3 m: tapered shank, curved arms with pointed flukes, stock set across them, ring on top", [layer("Iron", "iron", shank+crown+arms+top+stock, rough=.6)], {"setting": ["harbour"]}


@piece("excalibur")
def excalibur():
    # sword in the stone: 1.3 m in all; blade 6 cm wide in a slot of a faceted boulder .56 m wide
    S_, Sd, G, L_, St, Sd2 = "#dfe4e9", "#a9b0b8", "#d3a843", "#6e3524", "#9b9a93", "#77766f"
    def poly7(rx, rz, seed, ox=0, oz=0):
        r = random.Random(seed)
        return [(ox+rx*cs(i*360/7+12)*r.uniform(.9, 1.1), oz+rz*sn(i*360/7+12)*r.uniform(.9, 1.1)) for i in range(7)]
    base = poly7(.285, .23, 2)
    rock = [stack("boulder", [(y, [(x*f, z*f) for x, z in base]) for y, f in ((0, .87), (.13, 1.0), (.27, .68), (.34, .36))], St)]
    cracks = []
    for i, (a, y, rz) in enumerate(((10, .12, 25), (62, .15, -30), (-48, .13, -15), (-105, .12, 35), (150, .14, -25), (30, .25, -55))):
        cracks.append(grp(f"cr{i}", [box("c", [0, y, .23], [.008, .22, .09], Sd2, rotate=[-22 if y > .2 else 0, 0, rz])], rotate=[0, a, 0]))
    rock += [grp("cracks", cracks, mode="sub", blend=.006), bx("slot", -.036, .036, .16, .5, -.012, .012, Sd2, mode="sub")]
    blade = [grp("blade", [stack("b", [(.17, hx(.04, .014)), (.26, hx(.064, .018)), (.94, hx(.072, .018))], S_),
                           bx("fuller", -.008, .008, .2, .86, .005, .03, Sd, mode="sub"), bx("fuller_b", -.008, .008, .2, .86, -.03, -.005, Sd, mode="sub")])]
    gold = [spl("guard", [[-.17, .915, 0, .013], [-.09, .947, 0, .018], [0, .955, 0, .025]], G, blend=.004), spl("guard2", [[.17, .915, 0, .013], [.09, .947, 0, .018], [0, .955, 0, .025]], G, blend=.004),
            ball("tip_l", [-.172, .913, 0], .036, G), ball("tip_r", [.172, .913, 0], .036, G), bx("ecusson", -.045, .045, .925, .975, -.022, .022, G, round=.4),
            cyl("collar", [0, 1.175, 0], .024, .026, G), ball("pommel", [0, 1.228, 0], [.09, .09, .045], G), ball("boss", [0, 1.228, 0], [.042, .042, .056], G), ball("peen", [0, 1.278, 0], .022, G)]
    grip = [lathe("grip", [0, 0, 0], [[.022, .97], [.026, 1.05], [.019, 1.172]], L_)] + [torus(f"wr{i}", [0, .99+.024*i, 0], .0235-.0006*i, .0045, L_) for i in range(8)]
    return ("Excalibur: longsword with gilt drooping guard and round pommel standing in a cracked grey boulder",
            [layer("Stone", "granite", rock), layer("Steel", "steel", blade, rough=.25), layer("Gold", "gold", gold), layer("Leather", "leather", grip)],
            {"parts": {"sword": part(["Steel", "Gold", "Leather"], "loose")}})


@piece("holy_grail")
def holy_grail():
    # gold chalice 23 cm high, 14 cm across the rim
    G, Gd = "#d9a93e", "#b98a2a"
    foot = [lathe("foot", [0, 0, 0], [[.064, 0], [.066, .008], [.054, .014], [.032, .026], [.017, .045], [.013, .07]], G), lathe("stem", [0, 0, 0], [[.013, .06], [.012, .12]], G),
            ball("knop", [0, .083, 0], [.046, .034, .046], G), torus("r1", [0, .064, 0], .015, .0038, G), torus("r2", [0, .104, 0], .015, .0038, G), torus("r3", [0, .009, 0], .063, .0045, Gd)]
    pr = [[.016, .112], [.045, .127], [.062, .150], [.069, .180], [.071, .232]]
    cup = [shell("bowl", pr, .004, G, floor=.008, inside=Gd), torus("lip", [0, .230, 0], .0698, .0035, G), torus("band_hi", [0, .206, 0], .0704, .0032, Gd), torus("band_lo", [0, .157, 0], .0646, .0032, Gd)]
    red, teal = [], []
    for i in range(8):
        a = i*45; r = .0704; y = .181; x, z = sn(a), cs(a)
        cup.append(grp(f"set{i}", [torus("bezel", [0, 0, 0], .0115, .0032, G, axis="z")], at=P(r*x, y, r*z), rotate=[-6, a, 0]))
        (red if i % 2 == 0 else teal).append(ball(f"gem{i}", P((r+.0006)*x, y, (r+.0006)*z), [.019, .019, .008], "#b62832" if i % 2 == 0 else "#2b8c9c", rotate=[0, a, 0]))
    for i in range(6):
        a = i*60
        red.append(ball(f"fg{i}", P(.048*sn(a), .017, .048*cs(a)), .013, "#b62832"))
    return ("Holy grail: gold chalice 23 cm, hollow bowl set with red and blue stones, knopped stem, spreading foot",
            [layer("Gold", "gold", foot+cup), layer("Gemstone", "gemstone", red+teal)], {"mount": "surface", "sockets": {"drink": {"for": "wine", "at": [0, .215, 0], "size": .132}}})


@piece("royal_scepter")
def royal_scepter():
    # 86 cm: gilt rod with knops, head a small closed crown round a red velvet ball, orb and cross
    G, Gd, V = "#e0b144", "#bd8f2e", "#8e2040"
    g = [ball("butt", [0, .025, 0], .05, G), cyl("butt_c", [0, .058, 0], .026, .018, G, round=.3), cyl("butt_c2", [0, .085, 0], .021, .014, G, round=.3),
         lathe("shaft", [0, 0, 0], [[.0135, .04], [.012, .68]], G)]
    g += [grp(f"knop{i}", [ball("b", [0, 0, 0], [.046, .034, .046], G), torus("u", [0, .022, 0], .016, .005, Gd), torus("d", [0, -.022, 0], .016, .005, Gd)], at=[0, y, 0]) for i, y in enumerate((.22, .50))]
    g += [lathe("cup", [0, 0, 0], [[.013, .66], [.022, .69], [.047, .715], [.052, .728]], G), torus("band", [0, .731, 0], .05, .008, G)]
    for i in range(4):
        a = i*90+45
        g.append(grp(f"arch{i}", [fine("a", [spl("s", [(.050, .733, 0, .0075), (.066, .775, 0, .0065), (.047, .815, 0, .0065), (.004, .822, 0, .007)], G)], 10)], rotate=[0, a, 0]))
    g += [ball("orb", [0, .847, 0], .038, G), bx("cross_v", -.0065, .0065, .86, .915, -.0065, .0065, G, round=.2), bx("cross_h", -.022, .022, .884, .897, -.0065, .0065, G, round=.2)]
    cap = [ball("velvet", [0, .768, 0], [.095, .09, .095], V)]
    gems = [ball(f"gem{i}", P(.056*sn(i*90), .731, .056*cs(i*90)), .019, "#2b8c9c" if i % 2 == 0 else "#b62832") for i in range(4)]
    return ("Royal sceptre 90 cm: gilt rod with knops, crowned head over red velvet, orb and cross",
            [layer("Gold", "gold", g), layer("Velvet", "velvet", cap), layer("Gemstone", "gemstone", gems)], {"mount": "held"})


@piece("royal_crown_jewels")
def royal_crown_jewels():
    # crown 20 cm across, 21 cm high, on a tasselled velvet cushion 36 cm square
    G, Gd, V, Vd, Er = "#e0b144", "#bd8f2e", "#7e1d44", "#65163a", "#efe9dc"
    pillow = [bx("square", -.175, .175, 0, .115, -.175, .175, V, round=.12)]
    pillow += [cyl(f"curve{i}", P(*at), .385, .5, V, axis=ax, mode="intersect", round=0, blend=.012) for i, (at, ax) in enumerate((((0, -.275, 0), "x"), ((0, -.275, 0), "z"), ((0, .385, 0), "x"), ((0, .385, 0), "z")))]
    pillow.append(ball("dent", [0, .165, 0], [.24, .12, .24], V, mode="sub", blend=.02))
    cushion = [grp("pillow", pillow)]
    cord, tassel = [], []
    for i in range(4):
        cord.append(grp(f"edge{i}", [fine("e", [spl("s", [(-.17, .055, .17, .005), (-.085, .055, .174, .005), (.085, .055, .174, .005), (.17, .055, .17, .005)], G)], 10)], rotate=[0, i*90, 0]))
        tassel.append(grp(f"tas{i}", [ball("knot", [0, .054, .242], .028, G), lathe("skirt", [0, 0, .258], [[.022, .002], [.01, .042]], G), rod("cord", (0, .056, .232), (0, .032, .258), .008, G, round_=1)], rotate=[0, i*90+45, 0]))
    B = .098
    def ringy(n, ro, ri, y0, y1, c): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.1), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.1, c, mode="sub")])
    crown = [ringy("band", B, B-.009, .112, .155, G), torus("rim_lo", [0, .115, 0], B, .006, G), torus("rim_hi", [0, .153, 0], B, .006, G)]
    gems_r, gems_b = [], []
    for i in range(8):
        a = i*45; x, z = sn(a), cs(a)
        (gems_b if i % 2 == 0 else gems_r).append(ball(f"g{i}", P((B+.001)*x, .134, (B+.001)*z), .019, "#2f55a8" if i % 2 == 0 else "#b62832"))
        cross = i % 2 == 0
        kids = [bx("stem", -.005, .005, .15, .19, -.004, .004, G)]
        if cross: kids += [bx("bar", -.017, .017, .172, .183, -.004, .004, G, round=.2), ball("top", [0, .19, 0], [.016, .016, .008], G)]
        else: kids += [ball("leaf", [0, .178, 0], [.014, .032, .008], G), ball("leaf_l", [-.013, .166, 0], [.018, .012, .008], G), ball("leaf_r", [.013, .166, 0], [.018, .012, .008], G)]
        crown.append(grp(f"f{i}", [grp("in", kids, at=[0, 0, B-.004])], rotate=[0, a, 0]))
    for i in range(4):
        crown.append(grp(f"arch{i}", [fine("a", [spl("s", [(B-.005, .152, 0, .0075), (.103, .232, 0, .0065), (.055, .268, 0, .0065), (0, .248, 0, .008)], G)], 10)], rotate=[0, i*90, 0]))
    crown += [ball("orb", [0, .274, 0], .045, G), torus("orb_band", [0, .274, 0], .0222, .0032, Gd), bx("cv", -.0055, .0055, .29, .34, -.0055, .0055, G, round=.2), bx("ch", -.022, .022, .311, .323, -.0055, .0055, G, round=.2)]
    cap = [ball("cap", [0, .165, 0], [.176, .15, .176], Vd), bx("low", -.2, .2, -.1, .118, -.2, .2, Vd, mode="sub")]
    return ("Crown jewels: arched gold crown with orb and cross, set with stones, velvet cap, on a tasselled velvet cushion",
            [layer("Velvet", "velvet", cushion), layer("Gold_cord", "gold", cord+tassel), layer("Gold", "gold", [grp("crown", crown, at=[0, -.017, 0])]), layer("Velvet_cap", "velvet", [grp("capg", cap, at=[0, -.017, 0])]), layer("Gemstone", "gemstone", [grp("gems", gems_r+gems_b, at=[0, -.017, 0])])],
            {"mount": "surface", "parts": {"crown": part(["Gold", "Velvet_cap", "Gemstone"], "loose")}})


run(__file__)
