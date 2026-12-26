"""SH40: ten large pieces: cliff dwelling, corner fireplace, marae, pa model, town hall, church, Great Wall tower, tulou, covered bridge, teahouse.
Usage: python tools/designs/sh40.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R
from sh23 import M, tags, r4, bx, rod, count, floor

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def turn(n, kids, a, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=[0, a, 0], **k)
def turnz(n, kids, a, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=[0, 0, a], **k)
def seams(n, c, depth, shapes): return grp(n, shapes, mode="seam", blend=depth)


# ================================================================ cliff dwelling
RK, RK_D, RK_L, RK_IN = "#d29c6c", "#a87449", "#e0ae7c", "#b27a50"
RM, RM2, RM3, JN, HOLE, ROOF = "#d6ab7a", "#c99a6a", "#deb888", "#8d6240", "#3f2a1c", "#bd9168"
LG, LG_D, LG_L = "#77502f", "#553520", "#9a6e45"
def tplane(n, p, nrm, c, big=8.4):
    """Cut everything past the plane through p with outward normal nrm (turned by yaw then pitch)."""
    x, y, z = nrm; l = math.sqrt(x*x+y*y+z*z); x, y, z = x/l, y/l, z/l
    a = [p[0]+x*big/2, p[1]+y*big/2, p[2]+z*big/2]
    # box local +Z turned on to the normal: pitch about x (positive tips +z down), then yaw about y
    return grp(n, [grp("t", [box("b", [0, 0, 0], [big, big, big], c)], rotate=[r4(math.degrees(math.asin(-y))), 0, 0])], at=R(a), rotate=[0, r4(math.degrees(math.atan2(x, z))), 0], mode="sub")

def ladder(n, a, b, w, rungs, c=LG, r=.055):
    """Two poles from a to b (their middle line), w apart in x, rungs between; poles stick out past the top."""
    d = [q-p for p, q in zip(a, b)]; k = []
    for s in (-1, 1):
        k.append(rod(f"pole{s}", [a[0]+s*w/2, a[1], a[2]], [b[0]+s*w/2*.85+d[0]*.14, b[1]+d[1]*.16, b[2]+d[2]*.16], r, c))
    for i in range(rungs):
        t = (i+.6)/(rungs+.1); p = [a[j]+d[j]*t for j in range(3)]
        k.append(rod(f"rung{i}", [p[0]-w/2-.04, p[1], p[2]], [p[0]+w/2+.04, p[1], p[2]], r*.62, LG_L))
    return grp(n, k)

@design("native_american/architecture/buildings/cliff_dwelling")
def cliff_dwelling():
    rn = random.Random(5); F = .5
    rock = [box("mass", [0, 3.25, -.45], [8.9, 6.5, 3.8], RK, round=.22),
            box("ledge", [0, .28, 1.05], [8.6, .56, 2.3], RK, round=.3, blend=.1),
            ball("brow", [.3, 5.85, .85], [7.6, 1.5, 2.2], RK, blend=.25),
            ball("cheek_l", [-4.0, 2.2, .7], [1.7, 4.6, 2.2], RK, blend=.3), ball("cheek_r", [3.95, 1.8, .75], [1.8, 3.8, 2.3], RK, blend=.3),
            ball("lip1", [-2.4, .15, 2.05], [2.8, .55, 1.1], RK, blend=.15), ball("lip2", [.9, .12, 2.15], [3.6, .5, 1.0], RK, blend=.15), ball("lip3", [3.2, .14, 1.9], [2.2, .55, 1.0], RK, blend=.15),
            ball("knob1", [-3.1, 6.2, -.6], [3.2, 1.2, 2.8], RK, blend=.3), ball("knob2", [2.2, 6.35, -1.0], [3.8, .9, 2.6], RK, blend=.3)]
    # the hollow: a soft irregular alcove
    hol = [box("room", [-.05, 2.8, .9], [7.2, 4.7, 4.2], RK_IN, round=.3),
           ball("h1", [-2.4, 4.2, 1.0], [3.1, 2.7, 4.0], RK_IN, blend=.25), ball("h2", [1.0, 4.95, .9], [4.8, 2.1, 4.2], RK_IN, blend=.25),
           ball("h3", [2.9, 2.7, 1.2], [2.0, 3.8, 4.0], RK_IN, blend=.25), box("low", [-.05, 1.6, 1.7], [7.1, 2.2, 3.0], RK_IN, round=.15, blend=.2)]
    rock.append(grp("alcove", hol+[box("keep_floor", [0, F-3, 0], [20, 6, 12], RK_IN, mode="sub")], mode="sub", blend=.08))
    # facets
    cuts = [((-4.3, 3.0, 0), (-1, .10, .25)), ((-3.95, 5.55, 0), (-1, 1, .2)), ((-2.6, 6.55, 0), (-.25, 1, .28)), ((0, 6.62, -.6), (.05, 1, -.1)),
            ((2.9, 6.3, 0), (.35, 1, .22)), ((4.05, 5.15, 0), (1, .75, .15)), ((4.35, 2.4, .3), (1, .06, .2)), ((-3.9, 3.0, 1.45), (-.7, .1, 1)), ((3.85, 2.0, 1.55), (.65, .15, 1)),
            ((0, 5.9, 1.55), (0, .55, 1)), ((-4.0, 4.0, -2.0), (-.6, .2, -1)), ((0, 4.0, -2.3), (.12, .28, -1)), ((3.8, 3.0, -2.1), (.6, .1, -1))]
    rock += [tplane(f"facet{i}", p, v, RK_L if v[1] > .5 else RK) for i, (p, v) in enumerate(cuts)]
    # weathered beds: rounded shelves that jut out, hollows worn between them
    for i, (x, y, z, sx, sy, sz) in enumerate([(-4.3, 1.05, -.6, 1.3, .65, 3.0), (-4.4, 2.75, -.3, .9, .5, 2.2), (-4.25, 4.35, -1.0, 1.1, .75, 2.6), (4.35, .9, -.5, 1.3, .7, 3.2), (4.35, 3.35, -.9, .9, .55, 2.6),
            (4.05, 4.7, -.1, 1.1, .6, 2.0), (-2.2, 1.1, -2.3, 3.4, .7, 1.0), (1.9, 2.4, -2.35, 4.0, .55, .9), (-1.0, 3.9, -2.3, 3.0, .75, 1.0), (2.6, .8, -2.2, 2.6, 1.1, 1.3), (-3.0, 5.1, -1.9, 2.2, .9, 1.6), (.8, 5.6, -1.9, 3.6, .7, 1.4),
            (-1.9, 6.35, .2, 2.0, .6, 1.8), (1.4, 6.4, .1, 2.4, .5, 2.0)]):
        side = abs(x) > 3.5
        rock.append(box(f"shelf{i}", R([x*(.95 if side else 1), y, z*(1 if side or z > -1.5 else .95)]), R([sx*.85, sy*1.25, sz*.85]), RK if i % 3 else RK_L, round=.42, blend=.07, rotate=[r4(rn.uniform(-9, 9)), r4(rn.uniform(-14, 14)), r4(rn.uniform(-9, 9))]))
    for i, (x, y, z, sx, sy, sz) in enumerate([(-4.95, 2.0, -.9, .9, .55, 2.4), (-4.85, 3.6, .1, .8, .5, 2.0), (4.95, 2.2, -.8, .9, .6, 2.6), (.3, 1.7, -2.85, 4.5, .55, .9), (-2.3, 3.0, -2.8, 2.6, .5, .8), (2.5, 4.3, -2.75, 3.0, .7, .9), (0, 6.85, -.8, 2.4, .5, 1.6)]):
        rock.append(ball(f"worn{i}", [x, y, z], [sx, sy, sz], RK_D, mode="sub", blend=.16, rotate=[0, 0, rn.uniform(-6, 6)]))
    strata = []
    for i, (y, tx, tz) in enumerate([(.9, 1.2, -1), (1.75, -.8, 1), (2.9, 1.5, .5), (3.75, -1.2, -1), (4.85, .9, 1.5), (5.6, -1.6, .4)]):
        strata.append(box(f"bed{i}", [0, y, -.2], [10.8, .05, 6.4], RK_D, rotate=[tz, 0, tx]))
    rock.append(grp("strata", strata, mode="seam", blend=.075))
    for i, (x, y, z, ry_, rz) in enumerate([(-4.4, 3.2, .4, 0, 7), (4.3, 2.6, .9, 30, -9), (-1.5, 5.9, 1.2, 0, 22), (2.0, 6.0, 1.1, 0, -18), (1.2, 3.0, -2.35, 0, 8), (-2.6, 2.4, -2.3, 0, -10)]):
        rock.append(box(f"crack{i}", [x, y, z], [.07, 1.7, 1.0], RK_D, rotate=[0, ry_, rz], mode="seam", blend=.09))
    rock.append(box("ground", [0, -2, 0], [20, 4, 14], RK, mode="sub"))

    # ---- the rooms: coursed stone, flat roofs with low copings
    rooms = [  # name, x0, x1, top, z0, z1, colour
        ("a", -3.05, -1.05, 2.05, -.25, 1.45, RM), ("b", -3.0, -1.35, 3.55, -1.45, -.1, RM2), ("c", -1.4, .55, 2.55, -1.45, -.15, RM3),
        ("d", .4, 1.95, 4.45, -1.45, .2, RM), ("e", 1.45, 3.05, 2.5, -.3, 1.25, RM2)]
    stone = [bx(n, x0, x1, F-.1, y1, z0, z1, c, .035) for n, x0, x1, y1, z0, z1, c in rooms]
    # round room between
    stone.append(lathe("round", [-.25, (F-.1+1.55)/2, .35], [[.68, -.82], [.66, .3], [.64, .82]], RM3))
    # courses: beds and staggered heads across everything
    CH = .215
    beds = [box("bed", [0, F+CH*11, 0], [9, .022, 5], JN, repeat=lin(1, 22, 1, 0, CH, 0))]
    heads = []
    for k in range(2):
        heads.append(box(f"hx{k}", [.21*k, F+CH*(.5+k)+CH*9, 0], [.02, CH, 5], JN, repeat=lin(15, 10, 1, .43, CH*2, 0)))
        heads.append(box(f"hz{k}", [0, F+CH*(.5+k)+CH*9, .19*k-.05], [9, CH, .02], JN, repeat=lin(1, 10, 9, 0, CH*2, .41)))
    stone.append(grp("joints", beds+heads, mode="seam", blend=.024))
    for n, x0, x1, y1, z0, z1, c in rooms:      # coping and sunk roof
        stone.append(bx(f"cop_{n}", x0-.04, x1+.04, y1-.02, y1+.13, z0-.04, z1+.04, c, .25))
        stone.append(bx(f"roof_{n}", x0+.17, x1-.17, y1+.03, y1+.5, z0+.17, z1-.17, ROOF, .05, mode="sub"))
    stone.append(cyl("cop_round", [-.25, 1.6, .35], .70, .13, RM3, round=.3))
    stone.append(cyl("roof_round", [-.25, 1.74, .35], .5, .2, ROOF, mode="sub"))
    stone.append(box("hatch", [-.25, 1.6, .35], [.42, .22, .42], HOLE, mode="sub"))
    # openings
    wood = []
    def win(n, x, y, z, w=.3, h=.36, side=False):
        if side:
            stone.append(box(f"win_{n}", [x, y, z], [.34, h, w], HOLE, mode="sub"))
            wood.append(box(f"lin_{n}", [x-.05, y+h/2+.035, z], [.16, .08, w+.14], LG, round=.15))
        else:
            stone.append(box(f"win_{n}", [x, y, z], [w, h, .34], HOLE, mode="sub"))
            wood.append(box(f"lin_{n}", [x, y+h/2+.035, z-.05], [w+.16, .08, .16], LG, round=.15))
    def tdoor(n, x, y0, z, h=.95):
        stone.append(grp(f"door_{n}", [box("up", [x, y0+h*.73, z], [.56, h*.54, .4], HOLE), box("low", [x, y0+h*.25, z], [.34, h*.56, .4], HOLE)], mode="sub"))
        wood.append(box(f"lind_{n}", [x, y0+h+.045, z-.05], [.78, .1, .17], LG, round=.15))
    tdoor("a", -2.35, F, 1.45); win("a1", -1.5, 1.35, 1.45); win("a2", -1.05, 1.3, .55, side=True)
    win("b1", -2.65, 2.85, -.1); win("b2", -1.85, 2.85, -.1)
    tdoor("c", -.6, 1.62, -.15, .82)
    tdoor("d", 1.2, 2.62, .2, .92); win("d1", .72, 3.75, .2); win("d2", 1.62, 3.75, .2); win("d3", 1.95, 3.6, -.55, side=True)
    tdoor("e", 2.0, F, 1.25); win("e1", 2.65, 1.75, 1.25); win("e2", 1.45, 1.6, .45, side=True); win("e3", 3.05, 1.55, .4, side=True)
    win("r1", -.25, 1.05, 1.02, .24, .3)
    # viga ends
    def vigas(n, x0, x1, num, y, z, out=.2):
        for i in range(num):
            x = x0+(x1-x0)*(i+.5)/num
            wood.append(cyl(f"{n}{i}", R([x+rn.uniform(-.02, .02), y, z+out/2-.1]), .065, out+.2+rn.uniform(-.04, .04), LG_D if i % 2 else LG, axis="z", round=.2))
    vigas("va", -2.95, -1.15, 5, 1.83, 1.45); vigas("vd", .5, 1.85, 4, 4.2, .2); vigas("ve", 1.55, 2.95, 4, 2.27, 1.25); vigas("vb", -2.9, -1.5, 4, 3.3, -.1)
    # a railed gallery across the middle roof
    for i in range(7):
        wood.append(cyl(f"baluster{i}", [-1.17+i*.26, 3.0, -.28], .05, .72, LG, round=.2))
    wood.append(rod("rail_top", [-1.37, 3.36, -.28], [.46, 3.36, -.28], .065, LG_L))
    wood.append(rod("rail_mid", [-1.37, 2.82, -.28], [.46, 2.82, -.28], .045, LG_L))
    # ladders
    wood.append(ladder("lad1", [.62, F-.03, 1.55], [.62, 2.6, .08], .46, 7))
    wood.append(ladder("lad2", [-1.75, 2.08, .75], [-1.75, 3.62, -.12], .40, 5))
    wood.append(ladder("lad3", [-.45, 1.6, .15], [-.45, 2.62, -.2], .34, 3))
    # fallen blocks on the ledge
    for i, (x, z, w, h, d, a) in enumerate([(.95, 1.75, .55, .24, .34, 12), (-3.4, 1.55, .4, .3, .34, -20), (3.45, 1.55, .5, .28, .4, 25), (3.1, 1.9, .3, .2, .26, -8), (-.95, 1.65, .28, .18, .24, 40)]):
        stone.append(box(f"block{i}", [x, F+h/2-.07, z], [w, h+.04, d], [RM, RM2, RM3][i % 3], rotate=[0, a, 0], round=.2))
    about = ("Mass: a great sandstone cliff 9.4 m wide, hollowed into a deep alcove under a heavy brow, with a rock ledge for a floor. Cut: tilted facets, bedding lines and cracks in the rock; stone courses, small windows and T-shaped doors in the rooms; roofs sunk behind copings. "
             "Inside: two storey square rooms, a round room with a roof hatch, a square tower. Added: log lintels and viga ends, a timber railing, three ladders, fallen blocks. Empty.")
    tg = tags("cliff_dwelling", ["cliff house", "pueblo ruin", "cliff village", "anasazi dwelling", "alcove village", "stone dwelling"], "ground",
              {"Rock": M("sandstone", hollow=True), "Stone": M("sandstone", hollow=True, condition=["weathered"]), "Wood": M("log")}, setting=["desert", "town"])
    return about, tg, [L("Rock", rock, .95), L("Stone", [grp("Rooms", stone, at=[0, -.06, 0], size=1.12)], .9), L("Wood", [grp("Timber", wood, at=[0, -.06, 0], size=1.12)], .8)]


# ================================================================ corner fireplace
AD, AD_D, AD_L, SOOT, ASH = "#c4875a", "#a86f47", "#d49c6c", "#4a3022", "#8f877a"
CB = ["#b9a68a", "#a8957b", "#c6b497", "#b09c80"]
@design("native_american/architecture/interior/fireplace_corner")
def fireplace_corner():
    rn = random.Random(11); B = -.63        # the two flat backs: x = B and z = B
    def prof(k, y0, H, R0): return [[r4(R0*v[0]*k), r4(y0+H*v[1])] for v in ((1.0, 0), (.99, .14), (.955, .3), (.885, .47), (.77, .63), (.61, .77), (.45, .87), (.36, .93), (.32, 1.0))]
    dome = [lathe("dome", [0, 0, 0], prof(1, 0, .96, .82), AD),
            ball("foot_l", [-.42, .12, .50], [.34, .3, .30], AD, blend=.1), ball("foot_r", [.50, .12, -.42], [.30, .3, .34], AD, blend=.1),
            ball("lump1", [-.32, .56, .12], [.44, .48, .44], AD, blend=.14), ball("lump2", [.12, .64, -.30], [.48, .42, .44], AD, blend=.14), ball("lump3", [.36, .38, -.30], [.42, .5, .42], AD, blend=.12)]
    neck = [lathe("flue", [-.02, 1.04, -.02], [[.31, -.17], [.25, -.06], [.235, .06], [.245, .11]], AD, blend=.08),
            lathe("lip", [-.02, 1.16, -.02], [[.235, -.05], [.285, -.02], [.29, .03], [.25, .065]], AD_L, blend=.025)]
    # arch of the mouth, facing +z, then turned to the diagonal
    def arch(n, w, h, z0, z1, c, **k):
        return grp(n, [box("stem", [0, (h-w/2)/2-.03, (z0+z1)/2], [w, h-w/2+.06, z1-z0], c), cyl("top", [0, h-w/2, (z0+z1)/2], w/2, z1-z0, c, axis="z")], **k)
    collar = turn("collar", [arch("band", .94, .80, .35, .645, AD)], 45, blend=.13)
    backs = [box("back_x", [B-2, 2, 0], [4, 6, 6], AD, mode="sub"), box("back_z", [0, 2, B-2], [6, 6, 4], AD, mode="sub")]
    cavity = [ball("cave", [0, .18, .06], [.92, 1.28, .92], SOOT, mode="sub"), turn("mouth", [arch("hole", .70, .66, .1, 1.1, AD_D)], 45, mode="sub", blend=.02),
              cyl("throat", [-.02, .98, -.02], .165, 1.0, SOOT, mode="sub")]
    body = grp("Oven", dome+[collar]+neck+backs+cavity+[floor(AD)])
    # hearth: a low round step in front, its backs flat too
    hearth = grp("Hearth", [cyl("slab", [.06, .045, .06], .83, .11, AD_D, round=.35), ball("bulge", [.45, .03, .45], [.6, .14, .6], AD_D, blend=.05),
                            box("back_x", [B-2+.012, 2, 0], [4, 6, 6], AD_D, mode="sub"), box("back_z", [0, 2, B-2+.012], [6, 6, 4], AD_D, mode="sub"),
                            cyl("pit", [.22, .13, .22], .40, .09, AD_D, mode="sub"), floor(AD_D)])
    ash = [ball("ash", [.16, .085, .16], [.70, .075, .70], ASH), ball("ash2", [.05, .10, .08], [.38, .09, .38], "#7c7468", blend=.02), ball("ash3", [.30, .095, .22], [.30, .07, .26], "#a29a8d", blend=.02),
           rod("char1", [.02, .12, .14], [.30, .145, .30], .038, "#3a342e"), rod("char2", [.10, .12, .36], [.28, .15, .08], .033, "#4a4038"), rod("char3", [.24, .125, .34], [.42, .12, .16], .03, "#3a342e"),
           box("back_x", [B-2, 2, 0], [4, 6, 6], ASH, mode="sub")]
    # ring of river stones round the front of the hearth
    stones = []
    for i, a in enumerate((-37, -13, 11, 35, 59, 83, 107, 127)):
        t = math.radians(a); x, z = .06+.80*math.sin(t), .06+.80*math.cos(t)
        x, z = max(x, B+.13), max(z, B+.13)
        w, h, d = rn.uniform(.29, .35), rn.uniform(.18, .24), rn.uniform(.21, .26)
        k = [box("cobble", [0, 0, 0], [w, h, d], CB[i % 4], round=.75),
             ball("bump", [rn.uniform(-.06, .06), h*.14, rn.uniform(-.04, .04)], [w*.62, h*.8, d*.72], CB[i % 4], blend=.04),
             box("flat", [w*.5, h*.4, 0], [.12, .2, .4], CB[i % 4], rotate=[0, 0, rn.uniform(30, 55)], mode="sub", blend=.015)]
        stones.append(grp(f"stone{i}", k, at=R([x, h/2-.015, z]), rotate=[rn.uniform(-6, 6), r4(a+rn.uniform(-14, 14)), rn.uniform(-6, 6)]))
    about = ("Mass: a beehive of adobe with two flat backs that fit into a room corner, on a low rounded hearth. Cut: hollow firebox, an arched mouth facing the room on the diagonal, a flue through a short neck with a raised lip, a shallow ash pit. "
             "Added: a raised band round the mouth, lumps of repeated plastering, a ring of eight river stones, a bed of ash with charred ends. Unlit: fire and smoke sockets. Put it at x and z minimum in a corner.")
    tg = tags("fireplace", ["corner fireplace", "kiva fireplace", "beehive fireplace", "adobe fireplace", "hearth", "horno fireplace"], "ground",
              {"Adobe": M("adobe", hollow=True), "Adobe_hearth": M("adobe"), "Ash": M("ash"), "Stone": M("granite")}, setting=["home"],
              sockets={"fire": {"for": "fire", "at": [.14, .12, .14], "size": .34}, "smoke": {"for": "smoke", "at": [-.02, 1.23, -.02], "size": .32}})
    return about, tg, [L("Adobe", [body], .95), L("Adobe_hearth", [hearth], .95), L("Ash", ash, 1.0), L("Stone", stones, .85)]


# ================================================================ marae terrace
MS = ["#8f8d84", "#7f7d74", "#9d9b91", "#86847a"]; MJ, PAVE, PAVE2, MOSS = "#55534c", "#a3a095", "#928f84", "#66753a"
@design("maori/architecture/buildings/marae_terrace")
def marae_terrace():
    import he18, sh17
    rn = random.Random(8); X, Z, H = 3.0, 2.5, .80
    # core of the platform and its face stones
    stone = [bx("core", -X+.16, X-.16, 0, H-.14, -Z+.16, Z-.16, MJ)]
    def face_run(tag, length, rows=3):
        k = []; hh = (H-.13)/rows
        for r in range(rows):
            x = -length/2; i = 0
            while x < length/2-.05:
                w = rn.uniform(.34, .66)
                if length/2-(x+w) < .28: w = length/2-x
                k.append(box(f"{tag}{r}_{i}", R([x+w/2, hh*(r+.5)+rn.uniform(-.012, .012), rn.uniform(-.02, .025)]), R([w-.028, hh-.028, .24]), MS[(i+r*2+rn.randrange(2)) % 4], round=.42, rotate=[0, 0, rn.uniform(-2, 2)])); x += w; i += 1
        return k
    stone.append(grp("back", face_run("bk", 2*X-.1), at=[0, 0, -Z+.12]))
    for s in (-1, 1):
        stone.append(turn(f"side{s}", face_run(f"sd{s}", 2*Z-.3), 90*s, at=[s*(X-.12), 0, 0]))
        stone.append(grp(f"front{s}", face_run(f"fr{s}", 1.45), at=[s*(X-.78), 0, Z-.12]))
    SW = 1.53                                     # half width of the stair bay
    stone.append(bx("front_back", -SW, SW, 0, H-.1, Z-.75, Z-.6, MJ))
    paving = [bx("bed", -X+.08, X-.08, H-.16, H-.02, -Z+.08, Z-.55, MJ), bx("bed_l", -X+.08, -SW, H-.16, H-.02, Z-.6, Z-.08, MJ), bx("bed_r", SW, X-.08, H-.16, H-.02, Z-.6, Z-.08, MJ)]
    def flags(tag, x0, x1, z0, z1, dz=.82, wmin=.6, wmax=1.15):
        nz = max(1, round((z1-z0)/dz)); st = (z1-z0)/nz
        for j in range(nz):
            x = x0; i = 0
            while x < x1-.05:
                w = rn.uniform(wmin, wmax)
                if x1-(x+w) < .45: w = x1-x
                paving.append(bx(f"{tag}{j}_{i}", x+.012, x+w-.012, H-.10, H+rn.uniform(-.008, .008), z0+st*j+.012, z0+st*(j+1)-.012, [PAVE, PAVE2, "#b0ada2"][rn.randrange(3)], .12)); x += w; i += 1
    flags("mid", -X+.36, X-.36, -Z+.36, Z-.6)
    flags("fl", -X+.36, -SW, Z-.6, Z-.36, .6); flags("fr", SW, X-.36, Z-.6, Z-.36, .6)
    # coping round the edge
    def coping(tag, x0, x1, z0, z1, along):
        a, b = (x0, x1) if along == "x" else (z0, z1); n = max(1, round((b-a)/.75)); st = (b-a)/n
        for i in range(n):
            p, q = a+st*i+.01, a+st*(i+1)-.01
            paving.append(bx(f"{tag}{i}", p, q, H-.14, H+.05, z0, z1, PAVE if i % 2 else PAVE2, .18) if along == "x" else bx(f"{tag}{i}", x0, x1, H-.14, H+.05, p, q, PAVE if i % 2 else PAVE2, .18))
    coping("cb", -X-.03, X+.03, -Z-.03, -Z+.38, "x")
    coping("cl", -X-.03, -X+.38, -Z+.38, Z+.03, "z"); coping("cr", X-.38, X+.03, -Z+.38, Z+.03, "z")
    coping("cfl", -X+.38, -SW, Z-.36, Z+.03, "x"); coping("cfr", SW, X-.38, Z-.36, Z+.03, "x")
    # steps: three treads sunk into the platform and standing out in front
    for i in range(3):
        y1 = H-.2*(i+1); z0 = Z-.64; z1 = Z-.1+.38*i
        for j, (p, q) in enumerate(((-SW+.01, -.51), (-.49, .50), (.52, SW-.01))):
            paving.append(bx(f"step{i}_{j}", p, q, 0, y1+.004*j, z0, z1, PAVE if (i+j) % 2 else PAVE2, .06))
    # moss in the lower joints
    moss = []
    for i, (x, z, w) in enumerate([(-2.5, Z, .6), (-1.75, Z, .34), (2.2, Z, .75), (X, 1.6, .5), (X, -.9, .7), (-X, .4, .55), (-X, -1.8, .4), (.7, -Z, .8), (-1.9, -Z, .5)]):
        sx = abs(x) > X-.01
        moss.append(ball(f"moss{i}", [x*.99, .05, z*.99], [.11, .11, w*.7] if sx else [w*.7, .11, .11], MOSS))
        moss.append(ball(f"moss{i}b", [x*.992, .12, z*.992-w*.1] if sx else [x+w*.2, .12, z*.992], [.08, .08, w*.3] if sx else [w*.3, .08, .08], "#7a8a44", blend=.02))
    # carved posts at the four corners
    wood, shell = [], []
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = sx*(X-.24), sz*(Z-.24); hp = 1.95
        k = [cyl("shaft", [0, H+hp/2-.05, 0], .17, hp+.1, he18.W, round=.05),
             cyl("foot", [0, H+.08, 0], .22, .16, he18.W, round=.2), cyl("cap", [0, H+hp+.04, 0], .185, .14, he18.WL, round=.55),
             cyl("collar1", [0, H+1.30, 0], .195, .07, he18.WL, round=.4), cyl("collar2", [0, H+.66, 0], .195, .07, he18.WL, round=.4),
             box("band", [0, H+1.30, 0], [.6, .022, .6], he18.WD, mode="sub")]
        eyes = []
        for yaw in ((0, 90*(-sx)) if sz > 0 else (0,)):   # front posts carry a second face toward the court
            fw, fe = he18.small_face("Head", .50, [0, H+1.36, .10]); gw, ge = he18.small_face("Mid", .44, [0, H+.74, .11])
            k.append(turn(f"f{yaw}", [fw, gw, spl("hand", [(-.13, H+.60, .15, .035), (0, H+.52, .19, .04), (.12, H+.55, .16, .03)], he18.WL),
                                      *[spl(f"finger{j}", [(-.02+j*.055, H+.53, .19, .022), (-.04+j*.055, H+.40, .18, .02)], he18.WL) for j in range(3) if yaw == 0],
                                      spl("koru", [(.02, H+.40, .15, .032), (-.09, H+.30, .17, .032), (-.02, H+.20, .17, .03), (.08, H+.25, .17, .028), (.03, H+.31, .17, .024)], he18.WL)], yaw))
            eyes.append(turn(f"e{yaw}", [fe, ge], yaw))
        wood.append(grp(f"post{i}", k, at=R([x, 0, z]))); shell.append(grp(f"eyes{i}", eyes, at=R([x, 0, z])))
    # pierced koru railings down both sides
    about_, tg_, layers_ = sh17.railing_carved()
    shapes = layers_[0]["shapes"]
    panels = [{**q, "children": [c for c in q["children"] if not c["name"].startswith("tie")]} if "children" in q else q for q in shapes if q["name"] in ("p_l", "p_m", "p_r") or q["name"].startswith("bal")]
    span = 2*(Z-.24)-.3; f = span/1.72
    for s in (-1, 1):
        k = [bx("top", -span/2-.04, span/2+.04, 1.0, 1.13, -.07, .07, "#a95238", .1), bx("cap", -span/2-.04, span/2+.04, 1.12, 1.18, -.095, .095, "#98442e", .2),
             bx("bottom", -span/2-.04, span/2+.04, .04, .19, -.07, .07, "#98442e", .1),
             grp("field", [grp("p", panels, at=[0, -.10, 0])], at=[0, 0, 0], size=1)]
        for j, u in enumerate((-.39, 0, .39)):
            pass
        stretch = [dict(q) for q in panels]
        for q in stretch:
            q["at"] = [r4(q["at"][0]*f), r4(q["at"][1]-.06), q["at"][2]]
        k[3] = grp("field", stretch)
        k += [box(f"gap{j}", R([x*f, .60, 0]), [.11, .86, .08], "#98442e", round=.15) for j, x in enumerate((-.63, -.415, -.115, .115, .415, .63))]
        wood.append(turn(f"rail{s}", k, 90, at=R([s*(X-.24), H+.02, 0])))
    about = ("Mass: a raised stone courtyard 6 m by 5 m, 80 cm high. Cut and fitted: coursed face stones, coping, flagged floor, three broad steps let into the front, moss at the foot. "
             "Added: four carved red-brown posts with two tiers of faces with shell eyes, hands and spirals, and pierced koru railings down both sides. Front and back stay open. Bare.")
    tg = tags("marae", ["marae courtyard", "stone terrace", "carved platform", "ceremonial courtyard", "maori courtyard", "raised platform"], "ground",
              {"Stone": M("granite", hollow=True), "Stone_paving": M("granite"), "Moss": M("moss"), "Wood": he18.CARVED, "Shell": he18.TAG_EYE}, setting=["town"])
    return about, tg, [L("Stone", stone, .9), L("Stone_paving", paving, .85), L("Moss", moss, 1.0), L("Wood", wood, .62), L("Shell", shell, .25)]


# ================================================================ pa, a model of a fortified hill
EA, EA_D, EA_L, GRS, GRS2, PAL, PAL2, TH, TH2, THD_, HW, PATH = "#8a6844", "#6e5034", "#a07c52", "#6d8040", "#7d9048", "#7c5636", "#96683f", "#c9a862", "#b89550", "#8a6c38", "#8f4a2e", "#b59a70"
@design("maori/architecture/buildings/pa_terraced_hill")
def pa_terraced_hill():
    rn = random.Random(21)
    # terraces: centre x, centre z, radius x, radius z, floor height
    T = [(0, 0, 4.25, 4.25, 1.0), (-.25, -.3, 3.1, 3.1, 2.05), (-.35, -.55, 2.05, 2.05, 3.05), (-.4, -.75, 1.15, 1.15, 3.9)]
    earth, grass, path = [], [], []
    prev = 0
    for i, (cx, cz, rx, rz, y) in enumerate(T):
        def ell(n, fx, fz, y0, y1, c, taper=0.0, x=cx, z=cz, **k):
            return box(n, R([x, (y0+y1)/2, z]), R([2*fx, y1-y0, 2*fz]), c, round=.0, **k) if False else {**S("cylinder", n, R([x, (y0+y1)/2, z]), R([2*fx, y1-y0, 2*fz]), c, **k), "cone": taper}
        earth.append(ell(f"t{i}", rx+.20, rz+.20, prev-.05, y, EA, .09))
        for j in range(9):                        # uneven scarps
            a = 2*math.pi*(j+rn.random()*.7)/9
            if i == 0 or abs(math.sin(a)-1) > .12:
                earth.append(ball(f"bulge{i}_{j}", R([cx+rx*.96*math.cos(a), prev+(y-prev)*rn.uniform(.1, .45), cz+rz*.96*math.sin(a)]), R([rn.uniform(.9, 1.6), (y-prev)*rn.uniform(.6, .9), rn.uniform(.9, 1.5)]), EA_L if j % 3 == 0 else EA, blend=.2))
        grass.append(ell(f"g{i}", rx+.04, rz+.04, y-.03, y+.06, GRS if i % 2 else GRS2))
        for j in range(5):
            a = 2*math.pi*(j+rn.random())/5
            grass.append(ball(f"tuft{i}_{j}", R([cx+rx*.99*math.cos(a), y+.01, cz+rz*.99*math.sin(a)]), [.8, .2, .55], GRS, rotate=[0, r4(-math.degrees(a)+90), 0], blend=.05))
        prev = y
    earth.append(grp("strata", [box("s", [0, y, 0], [11, .035, 10], EA_D, rotate=[rn.uniform(-1.5, 1.5), 0, rn.uniform(-1.5, 1.5)]) for y in (.34, .68, 1.42, 1.78, 2.4, 2.75, 3.45)], mode="seam", blend=.045))
    earth.append(floor(EA, 14))
    # the way up: stairs cut in front of each scarp
    stairs = [(0.75, T[0], 0.0), (-.9, T[1], T[0][4]), (.35, T[2], T[1][4]), (-.6, T[3], T[2][4])]
    for i, (x, (cx, cz, rx, rz, y), y0) in enumerate(stairs):
        u = (x-cx)/rx; zf = cz+rz*math.sqrt(max(0, 1-u*u)); ns = 5; rise = (y+.06-y0)/ns
        for s in range(ns):
            z1 = zf+.62-.17*s
            path.append(bx(f"step{i}_{s}", x-.36, x+.36, y0-.03 if i else 0, y0+rise*(s+1), zf-.3, z1, PATH if s % 2 else "#a88e66", .08))
    # palisades: one pointed post round each terrace, a rail behind
    wood = []; gate_x = .75
    for i, (cx, cz, rx, rz, y) in enumerate(T):
        h = [.62, .58, .54, .5][i]; r = [.062, .058, .055, .052][i]
        fx, fz = rx-.10, rz-.10
        n = int(2*math.pi*fx/(r*3.1)); n -= n % 2
        def stake(nm, hh, rr, c, phase):
            # one stake repeated round the terrace
            return turn(nm, [cyl("s", [0, hh*.4, 0], r4(rr*.82), r4(hh*.8), c, repeat=rad(n//2, fx)), ball("tip", [0, hh*.8, 0], [r4(rr*1.7), r4(hh*.42), r4(rr*1.7)], c, repeat=rad(n//2, fx))], phase, at=R([cx, y, cz]))
        gx = (stairs[i][0] if i else gate_x)-cx
        wood.append(grp(f"pal{i}", [stake("lo", h*.92, r, PAL, 0), stake("hi", h*1.14, r*1.08, PAL2, 360/n),
                                    box("gap", R([cx+gx, y+h*.7, cz+fz]), [(.8 if i else 1.2), h*2, 1.6], PAL, mode="sub")]))
        sx = stairs[i][0]
        gap = gate_x if i == 0 else sx
        wood.append(grp(f"rail{i}", [S("cylinder", "o", R([cx, y+h*.48, cz]), R([2*(fx-.02), .07, 2*(fz-.02)]), PAL2),
                                      S("cylinder", "i", R([cx, y+h*.48, cz]), R([2*(fx-.10), .3, 2*(fz-.10)]), PAL2, mode="sub"),
                                      box("gap", R([gap, y+h*.5, cz+fz]), [(.66 if i else 1.1), .4, 1.4], PAL2, mode="sub")]))
    # the gateway: two carved posts and a lintel with a figure
    cx, cz, rx, rz, y = T[0]; zg = cz+(rz-.10)*math.sqrt(1-((gate_x-cx)/(rx-.10))**2)
    carved, shell = [], []
    for s in (-1, 1):
        x = gate_x+s*.55
        carved.append(grp(f"gp{s}", [cyl("p", [x, y+.55, zg], .14, 1.1, HW, round=.1), ball("head", [x, y+1.14, zg], [.3, .34, .3], HW),
                                     cyl("c1", [x, y+.3, zg], .165, .07, "#a95a38", round=.3), cyl("c2", [x, y+.72, zg], .165, .07, "#a95a38", round=.3),
                                     ball("brow", [x, y+.93, zg+.12], [.22, .07, .1], "#a95a38"), box("mouth", [x, y+.83, zg+.15], [.13, .06, .1], "#4a2417", mode="sub")]))
        shell.append(ball(f"eye{s}", R([x, y+.89, zg+.135]), [.075, .06, .04], "#3fa7a0")); shell.append(ball(f"eye{s}b", R([x+.001, y+.89, zg+.135]), [.0, .0, .0], "#3fa7a0") if False else ball(f"eyeh{s}", R([x+s*0, y+1.16, zg+.14]), [.09, .06, .05], "#3fa7a0"))
    carved.append(bx("lintel", gate_x-.72, gate_x+.72, y+.98, y+1.14, zg-.09, zg+.09, HW, .2))
    carved.append(grp("fig", [ball("body", [gate_x, y+1.28, zg], [.36, .34, .2], HW), ball("fhead", [gate_x, y+1.55, zg], [.3, .28, .24], "#a95a38", blend=.02),
                              spl("armL", [(gate_x-.15, y+1.34, zg+.05, .055), (gate_x-.34, y+1.2, zg+.07, .045), (gate_x-.12, y+1.2, zg+.11, .035)], HW),
                              spl("armR", [(gate_x+.15, y+1.34, zg+.05, .055), (gate_x+.34, y+1.2, zg+.07, .045), (gate_x+.12, y+1.2, zg+.11, .035)], HW)]))
    # houses: low thatched whare with a porch and carved bargeboards
    thatch, walls_ = [], []
    def whare(n, x, y, z, w, d, yaw, grand=False):
        wh, rise = w*.36, w*.40
        body = [bx("wall", -w/2+.06, w/2-.06, 0, wh+.02, -d/2, d/2-.24, "#a97c4a", .02),
                grp("gable", [bx("g", -w/2+.08, w/2-.08, wh-.05, wh+rise, -d/2, d/2-.24, "#a97c4a"),
                              box("cut", [w/2, wh+rise, 0], [w*1.4, rise*1.2, d*2], "#a97c4a", rotate=[0, 0, r4(-math.degrees(math.atan2(rise, w/2)))], mode="sub"),
                              box("cut2", [-w/2, wh+rise, 0], [w*1.4, rise*1.2, d*2], "#a97c4a", rotate=[0, 0, r4(math.degrees(math.atan2(rise, w/2)))], mode="sub")]),
                grp("reeds", [box("r", [0, wh*.5, 0], [.028, wh*1.02, d*2], "#7d5a34", repeat=lin(max(2, int(w/.13)), 1, 1, .13, 0, 0))], mode="seam", blend=.016),
                bx("door", -w*.11, w*.11, 0, wh*.86, d/2-.5, d/2-.14, "#3a2416", 0, mode="sub"), bx("win", w*.2, w*.34, wh*.32, wh*.7, d/2-.4, d/2-.14, "#3a2416", 0, mode="sub")]
        walls_.append(grp(n, body, at=R([x, y, z]), rotate=[0, yaw, 0]))
        a = math.atan2(rise, w/2); sl = math.hypot(w/2, rise)+.13
        roof = []
        for s in (-1, 1):
            k = [box(f"c{j}", R([s*math.cos(a)*(sl*(j+.5)/4), wh+rise+.06-math.sin(a)*(sl*(j+.5)/4)+.015, 0]), R([sl/4+.07, .085, d+.12-.015*j]), TH if j % 2 else TH2, rotate=[0, 0, r4(-s*(math.degrees(a)-4))], round=.3) for j in range(4)]
            roof += k
        roof.append(cyl("ridge", [0, wh+rise+.085, 0], .075, d+.18, THD_, axis="z", round=.4))
        roof.append(grp("comb", [box("l", [0, wh+rise*.5, 0], [w*1.6, rise*2.4, .025], THD_, repeat=lin(1, 1, int(d/.17)+1, 0, 0, .17))], mode="seam", blend=.018))
        thatch.append(grp(n+"_roof", roof, at=R([x, y, z]), rotate=[0, yaw, 0]))
        trim = [spl(f"barge{s}", [(0, wh+rise+.10, d/2+.06, .045), (s*(w/2+.09), wh-.02, d/2+.06, .045)], "#a2402c") for s in (-1, 1)]
        trim += [cyl(f"ppost{s}", [s*(w/2-.06), wh*.5, d/2-.01], .045, wh+.04, "#a2402c") for s in (-1, 1)]
        trim += [ball("tekoteko", [0, wh+rise+.22, d/2+.05], [.13, .2, .11], "#a2402c"), rod("amo", [0, 0, d/2-.02], [0, wh+rise, d/2-.02], .032, "#a2402c")] if grand else [ball("knob", [0, wh+rise+.14, d/2+.05], [.1, .13, .09], "#a2402c")]
        carved.append(grp(n+"_trim", trim, at=R([x, y, z]), rotate=[0, yaw, 0]))
    whare("meeting", -.45, T[3][4]+.04, -.95, 1.05, 1.15, 0, grand=True)
    whare("h1", -1.75, T[2][4]+.04, -.2, .66, .8, 30); whare("h2", 1.1, T[2][4]+.04, -.85, .66, .78, -55)
    whare("h3", -2.55, T[1][4]+.04, .35, .7, .86, 55); whare("h4", 2.0, T[1][4]+.04, -.45, .72, .9, -45); whare("h5", .45, T[1][4]+.04, -2.55, .66, .8, 180)
    whare("h6", -2.9, T[0][4]+.04, 1.55, .72, .84, 50); whare("h7", 3.25, T[0][4]+.04, .9, .7, .86, -60); whare("h8", -.9, T[0][4]+.04, -3.35, .74, .8, 180); whare("h9", 2.3, T[0][4]+.04, 2.1, .62, .74, -25)
    # a lookout tower on the summit
    lx, lz, ly = .42, -.55, T[3][4]+.04
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        wood.append(rod(f"leg{i}", [lx+sx*.26, ly, lz+sz*.26], [lx+sx*.19, ly+1.25, lz+sz*.19], .042, PAL))
    wood += [bx("deck", lx-.32, lx+.32, ly+1.0, ly+1.09, lz-.32, lz+.32, PAL2, .05), rod("brace1", [lx-.24, ly+.1, lz+.25], [lx+.22, ly+.95, lz+.21], .026, PAL2), rod("brace2", [lx+.24, ly+.1, lz+.25], [lx-.22, ly+.95, lz+.21], .026, PAL2),
             grp("rail", [bx("o", lx-.3, lx+.3, ly+1.27, ly+1.33, lz-.3, lz+.3, PAL2), bx("i", lx-.23, lx+.23, ly+1.2, ly+1.4, lz-.23, lz+.23, PAL2, mode="sub")])]
    about = ("Mass: a model 9 m across of a fortified hill: four earth terraces one inside the other with uneven scarps and grass shelves. Cut: bedding lines in the earth. "
             "Added: stairs up each scarp, a palisade of pointed stakes and a rail round every terrace, a carved gateway with a figure on its lintel, ten thatched houses with porches and bargeboards, the meeting house and a lookout stage on top.")
    tg = tags("fortified_village", ["pa", "hill fort", "maori pa", "terraced hill", "fortified village model", "stockade village"], "ground",
              {"Soil": M("earth", hollow=True), "Grass": M("grass"), "Stone": M("sandstone"), "Wood": M("log"), "Wood_carved": he_carved(), "Wood_house": M("lumber", hollow=True), "Thatch": M("thatch", hollow=True), "Shell": M("shell")}, setting=["town", "forest"])
    return about, tg, [L("Soil", earth, .95), L("Grass", grass, 1.0), L("Stone", path, .9), L("Wood", wood, .85), L("Wood_carved", carved, .7), L("Wood_house", walls_, .85), L("Thatch", thatch, .95), L("Shell", shell, .3)]
def he_carved(): return M("lumber", finish=["carved", "painted"])


# ================================================================ Latin American town hall
PK, PK_D, TR, TR_D, TR_L, TC, TC_D, WD, WD_D, IR, GL, PV, PV2 = "#c98465", "#a8664c", "#c2b294", "#a8987a", "#d3c5a8", "#a95f3c", "#8a4a2e", "#6e4327", "#4a2c19", "#35363a", "#2f3b40", "#a49c8a", "#8f8878"
def arched(n, x, w, ys, y0, z0, z1, c, **k):
    """Arched prism facing z: jambs from y0 to the spring ys, a round head of radius w/2."""
    return grp(n, [bx("stem", x-w/2, x+w/2, y0, ys, z0, z1, c), cyl("top", [x, ys, (z0+z1)/2], w/2, z1-z0, c, axis="z")], **k)

@design("latin_american/architecture/buildings/town_hall")
def town_hall():
    W2, ZF, ZA, ZB = 4.5, 2.2, .3, -2.4          # half width, facade, wall behind the arcade, back
    P, G, U, TOP = .22, 3.55, 6.55, 6.95          # paving top, upper floor, cornice, parapet top
    pl = [bx("base", -W2-.45, W2+.45, 0, P-.04, ZB-.3, ZF+.55, PV2, .04)]
    nx, nz = 9, 5
    for i in range(nx):
        for j in range(nz):
            sx = (2*W2+.9)/nx; sz = (ZF-ZB+.85)/nz
            x0, z0 = -W2-.45+sx*i, ZB-.3+sz*j
            pl.append(bx(f"flag{i}_{j}", x0+.012, x0+sx-.012, P-.1, P+(.004 if (i+j) % 2 else 0), z0+.012, z0+sz-.012, PV if (i*3+j) % 4 else TR_D, .1))
    # ---- plaster: ground piers with arches in front and at the sides, upper storey
    plaster = [bx("ground_block", -W2+.1, W2-.1, P-.02, G+.05, ZB+.05, ZF-.1, PK, .01)]
    arcs = [(-2.92, 1.75, 2.10), (0, 2.75, 1.95), (2.92, 1.75, 2.10)]     # x, width, spring
    porch = [bx("porch", -W2-1, W2+1, P-.5, G-.55, ZA, ZF-.62, PK_D, 0, mode="sub")]
    front = [arched(f"arc{i}", x, w, ys, P-.5, ZF-1.0, ZF+.3, PK_D, mode="sub") for i, (x, w, ys) in enumerate(arcs)]
    sidearc = [turn(f"side{s}", [arched("a", 0, 1.3, 2.25, P-.5, -.6, .6, PK_D)], 90, at=[s*(W2-.35), 0, (ZA+ZF-.62)/2], mode="sub") for s in (-1, 1)]
    plaster += porch+front+sidearc
    plaster.append(bx("upper", -W2+.1, W2-.1, G, U+.05, ZB+.05, ZF-.1, PK, .01))
    plaster.append(bx("parapet", -W2+.1, W2-.1, U, TOP, ZB+.05, ZF-.1, PK))
    plaster.append(bx("roofsink", -W2+.4, W2-.4, TOP-.3, TOP+1, ZB+.35, ZF-.4, TC_D, 0, mode="sub"))
    ups = [(-2.92, .95, 2.05), (0, 1.15, 2.2), (2.92, .95, 2.05)]          # upper doors: x, width, height
    for i, (x, w, h) in enumerate(ups):
        plaster.append(bx(f"udoor{i}", x-w/2, x+w/2, G+.18, G+.18+h, ZF-.4, ZF+.3, PK_D, 0, mode="sub"))
    for s in (-1, 1):
        for j, z in enumerate((-1.0, .95)):
            plaster.append(bx(f"swin{s}_{j}", s*(W2-.1)-.22, s*(W2-.1)+.22, G+.7, G+1.95, z-.4, z+.4, PK_D, 0, mode="sub"))
    for x in (-2.9, 2.9):
        plaster.append(arched(f"bwin{x}", x, .95, 2.0, .95, ZA-.22, ZA+.2, PK_D, mode="sub"))
    plaster.append(arched("maindoor", 0, 1.6, 2.15, P-.1, ZA-.3, ZA+.2, PK_D, mode="sub"))
    for j, x in enumerate((-2.6, 0, 2.6)):
        plaster.append(bx(f"rear{j}", x-.4, x+.4, G+.7, G+1.95, ZB-.2, ZB+.27, PK_D, 0, mode="sub"))
    # espadana gable over the middle bay
    def gable(c, g, zz0, zz1):
        return [bx("low", -1.3-g, 1.3+g, TOP-.05, TOP+.42+g, zz0, zz1, c), cyl("dome", [0, TOP+.42, (zz0+zz1)/2], .72+g, zz1-zz0, c, axis="z"),
                cyl("cove_l", [-1.3, TOP+.95, (zz0+zz1)/2], .55-g, 2, c, axis="z", mode="sub"), cyl("cove_r", [1.3, TOP+.95, (zz0+zz1)/2], .55-g, 2, c, axis="z", mode="sub")]
    plaster.append(grp("gable", gable(PK, 0, ZF-.45, ZF-.1)))
    # ---- stone trim
    st = []
    st.append(grp("gable_rim", [grp("o", gable(TR_L, .13, ZF-.50, ZF-.04)), grp("i", gable(TR_L, -.001, ZF-1, ZF+1), mode="sub"), bx("foot", -2, 2, TOP-1, TOP+.05, ZF-1, ZF+1, TR_L, 0, mode="sub")]))
    st += [ball("medal", [0, TOP+.5, ZF-.09], [.78, .9, .12], TR), grp("medal_ring", [cyl("o", [0, TOP+.5, ZF-.06], .42, .1, TR_L, axis="z", round=.3), cyl("i", [0, TOP+.5, ZF-.06], .31, .4, TR_L, axis="z", mode="sub")]),
           ball("boss", [0, TOP+.5, ZF-.02], [.24, .3, .14], TR_D), ball("sprig", [0, TOP+.71, ZF-.03], [.3, .14, .09], TR_D), ball("sprig2", [0, TOP+.29, ZF-.03], [.3, .14, .09], TR_D)]
    pil = (-4.38, -1.66, 1.66, 4.38)
    for i, x in enumerate(pil):
        st.append(grp(f"pier{i}", [bx("shaft", x-.21, x+.21, P-.02, U, ZF-.3, ZF+.08, TR),
                                   bx("plinth", x-.29, x+.29, P-.02, P+.42, ZF-.38, ZF+.16, TR_D, .08), bx("base_m", x-.26, x+.26, P+.4, P+.52, ZF-.34, ZF+.13, TR_L, .2),
                                   bx("impost", x-.28, x+.28, 2.05, 2.2, ZF-.66, ZF+.15, TR_L, .15), bx("cap", x-.29, x+.29, G-.34, G-.18, ZF-.3, ZF+.16, TR_L, .15),
                                   bx("panel", x-.09, x+.09, G+.5, U-.55, ZF+.05, ZF+.2, TR_D, 0, mode="sub"), bx("ucap", x-.29, x+.29, U-.3, U-.14, ZF-.3, ZF+.17, TR_L, .15),
                                   bx("die", x-.24, x+.24, U+.22, TOP+.14, ZF-.28, ZF+.08, TR), bx("lid", x-.29, x+.29, TOP+.12, TOP+.22, ZF-.33, ZF+.13, TR_L, .2),
                                   lathe("finial", [x, TOP+.45, ZF-.1], [[.11, -.25], [.07, -.17], [.19, -.03], [.17, .07], [.06, .14], [.09, .19], [0, .25]], TR_L)]))
    for s in (-1, 1):                              # rear corner and side piers
        st.append(grp(f"rear_pier{s}", [bx("shaft", s*4.38-.2, s*4.38+.2, P-.02, TOP+.02, ZB, ZB+.4, TR), bx("plinth", s*4.38-.27, s*4.38+.27, P-.02, P+.42, ZB-.07, ZB+.47, TR_D, .08),
                                         bx("mid", s*4.38-.2, s*4.38+.2, P-.02, G, ZA-.2, ZA+.2, TR), bx("mimpost", s*4.38-.27, s*4.38+.27, 2.18, 2.32, ZA-.27, ZA+.27, TR_L, .15), bx("mplinth", s*4.38-.27, s*4.38+.27, P-.02, P+.42, ZA-.27, ZA+.27, TR_D, .08)]))
    # arch rims
    for i, (x, w, ys) in enumerate(arcs):
        st.append(grp(f"rim{i}", [arched("o", x, w+.3, ys, ys, ZF-.2, ZF+.0, TR_L), arched("i", x, w, ys, ys-1, ZF-1, ZF+1, TR_L, mode="sub"), bx("cut", x-3, x+3, 0, ys, ZF-1, ZF+1, TR_L, 0, mode="sub")]))
        st.append(box(f"key{i}", [x, ys+w/2+.05, ZF-.02], [.22, .34, .12], TR, cone=-.0, round=.12))
    for s in (-1, 1):
        st.append(turn(f"srim{s}", [arched("o", 0, 1.56, 2.25, 2.25, -.06, .06, TR_L), arched("i", 0, 1.3, 2.25, 1, -1, 1, TR_L, mode="sub"), bx("cut", -2, 2, 0, 2.25, -1, 1, TR_L, 0, mode="sub")], 90, at=[s*(W2-.1), 0, (ZA+ZF-.62)/2]))
    # string course and cornice all round
    def course(tag, y0, h, out, c):
        return grp(tag, [bx("o", -W2+.1-out, W2-.1+out, y0, y0+h, ZB+.05-out, ZF-.1+out, c, .08), bx("i", -W2+.35, W2-.35, y0-1, y0+1, ZB+.3, ZF-.35, c, 0, mode="sub")])
    st += [course("string", G-.16, .2, .12, TR), course("string2", G+.03, .09, .2, TR_L), course("corn1", U-.14, .14, .12, TR), course("corn2", U-.01, .13, .22, TR_L), course("coping", TOP-.04, .11, .06, TR_L)]
    st.append(grp("dado", [bx("o", -W2+.04, W2-.04, P-.02, P+.34, ZB-.01, ZA+.02, TR_D), bx("i", -W2+.35, W2-.35, 0, 2, ZB+.3, ZA-.3, TR_D, 0, mode="sub"), arched("door", 0, 1.6, 2.15, 0, ZA-.5, ZA+.5, TR_D, mode="sub")]))
    # frames of openings
    for i, (x, w, h) in enumerate(ups):
        y0 = G+.18
        st.append(grp(f"uframe{i}", [bx("o", x-w/2-.13, x+w/2+.13, y0-.04, y0+h+.13, ZF-.18, ZF-.02, TR_L, .05), bx("i", x-w/2, x+w/2, y0-1, y0+h, ZF-1, ZF+1, TR_L, 0, mode="sub")]))
        if i != 1: st.append(bx(f"uhood{i}", x-w/2-.2, x+w/2+.2, y0+h+.13, y0+h+.23, ZF-.2, ZF+.06, TR, .2))
    st.append(grp("hood_mid", [arched("o", 0, 2.0, G+1.55, G+1.55, ZF-.18, ZF-.01, TR_L), arched("i", 0, 1.74, G+1.55, G, ZF-1, ZF+1, TR_L, mode="sub"), bx("cut", -2, 2, 0, G+1.55, ZF-1, ZF+1, TR_L, 0, mode="sub")]))
    for x in (-2.9, 2.9):
        st.append(grp(f"bframe{x}", [arched("o", x, 1.19, 2.0, .83, ZA-.06, ZA+.07, TR), arched("i", x, .95, 2.0, .95, ZA-1, ZA+1, TR, mode="sub")]))
        st.append(bx(f"bsill{x}", x-.66, x+.66, .76, .9, ZA-.06, ZA+.16, TR_L, .2))
    st.append(grp("dframe", [arched("o", 0, 1.9, 2.15, P-.05, ZA-.06, ZA+.09, TR_L), arched("i", 0, 1.6, 2.15, -.5, ZA-1, ZA+1, TR_L, mode="sub"), floor(TR_L)]))
    for s in (-1, 1):
        for j, z in enumerate((-1.0, .95)):
            st.append(turn(f"sframe{s}_{j}", [grp("f", [bx("o", -.52, .52, G+.58, G+2.07, -.06, .07, TR_L, .05), bx("i", -.4, .4, G+.7, G+1.95, -1, 1, TR_L, 0, mode="sub")]), bx("sill", -.58, .58, G+.52, G+.64, -.05, .14, TR, .2)], 90*s, at=[s*(W2-.1), 0, z]))
    for j, x in enumerate((-2.6, 0, 2.6)):
        st.append(turn(f"rframe{j}", [grp("f", [bx("o", -.52, .52, G+.58, G+2.07, -.06, .07, TR_L, .05), bx("i", -.4, .4, G+.7, G+1.95, -1, 1, TR_L, 0, mode="sub")]), bx("sill", -.58, .58, G+.52, G+.64, -.05, .14, TR, .2)], 180, at=[x, 0, ZB+.05]))
    # balconies
    iron = []
    for i, (x, w) in enumerate(((-2.92, 1.7), (0, 2.6), (2.92, 1.7))):
        st.append(bx(f"balc{i}", x-w/2, x+w/2, G+.05, G+.2, ZF-.2, ZF+.55, TR, .1))
        for s in (-1, 1): st.append(spl(f"corbel{i}{s}", [(x+s*(w/2-.25), G+.08, ZF+.3, .085), (x+s*(w/2-.25), G-.14, ZF+.06, .08), (x+s*(w/2-.25), G-.32, ZF-.1, .06)], TR_D))
        n = int(w/.19)
        iron += [box(f"top{i}", [x, G+1.08, ZF+.5], [w-.04, .075, .075], IR, round=.3), box(f"bot{i}", [x, G+.28, ZF+.5], [w-.04, .05, .05], IR),
                 box(f"bars{i}", [x, G+.64, ZF+.5], [.042, .9, .042], IR, repeat=lin(n, 1, 1, (w-.12)/(n-1), 0, 0))]
        for s in (-1, 1):
            xx = x+s*(w/2-.05)
            iron += [box(f"stop{i}{s}", [xx, G+1.08, ZF+.21], [.075, .075, .6], IR, round=.3), box(f"spost{i}{s}", [xx, G+.64, ZF+.5], [.085, .92, .085], IR), ball(f"knob{i}{s}", [xx, G+1.16, ZF+.5], .13, IR),
                     box(f"sbar{i}{s}", [xx, G+.64, ZF+.2], [.042, .9, .042], IR, repeat=lin(1, 1, 2, 0, 0, .2))]
    # ---- joinery
    glass, wood = [], []
    def window(tag, w, y0, h, at, yaw=0):
        k = [bx("fr_o", -w/2, w/2, y0, y0+h, -.06, .04, WD, .02), *[bx(f"lite{a}{b}", -w/2+.09+(w-.1)/2*a, -w/2+.09+(w-.1)/2*a+(w-.26)/2, y0+.1+(h-.1)/3*b, y0+.1+(h-.1)/3*b+(h-.1)/3-.09, -1, 1, WD_D, 0, mode="sub") for a in range(2) for b in range(3)]]
        wood.append(turn(tag, k, yaw, at=at)); glass.append(turn(tag+"g", [bx("pane", -w/2+.04, w/2-.04, y0+.04, y0+h-.04, -.055, -.02, GL)], yaw, at=at))
    for i, (x, w, h) in enumerate(ups): window(f"ud{i}", w+.04, G+.17, h+.02, [x, 0, ZF-.27])
    for s in (-1, 1):
        for j, z in enumerate((-1.0, .95)): window(f"sw{s}_{j}", .84, G+.68, 1.29, [s*(W2-.27), 0, z], 90*s)
    for j, x in enumerate((-2.6, 0, 2.6)): window(f"rw{j}", .84, G+.68, 1.29, [x, 0, ZB+.2], 180)
    for x in (-2.9, 2.9):
        wood.append(grp(f"gw{x}", [arched("fr", x, 1.0, 2.0, .92, ZA-.2, ZA-.1, WD), *[bx(f"l{a}{b}", x-.38+.42*a, x-.04+.42*a, 1.03+.36*b, 1.33+.36*b, ZA-1, ZA+1, WD_D, 0, mode="sub") for a in range(2) for b in range(3)]]))
        glass.append(arched(f"gg{x}", x, .96, 2.0, .95, ZA-.215, ZA-.18, GL))
    wood.append(grp("fanframe", [arched("o", 0, 1.64, 2.15, 2.15, ZA-.22, ZA-.1, WD), bx("lintel", -.82, .82, 2.1, 2.24, ZA-.22, ZA-.08, WD, .1),
                                  *[box(f"ray{a}", [0, 2.5, ZA-.14], [.06, .76, .08], WD, rotate=[0, 0, a]) for a in (-45, 0, 45)]]) if False else
                grp("fanframe", [grp("ring", [arched("o", 0, 1.64, 2.15, 2.15, ZA-.22, ZA-.1, WD), arched("i", 0, 1.44, 2.15, 1, ZA-1, ZA+1, WD, mode="sub"), bx("cut", -2, 2, 0, 2.15, -3, 3, WD, 0, mode="sub")]),
                                 bx("lintel", -.82, .82, 2.1, 2.24, ZA-.22, ZA-.08, WD, .1),
                                 *[rod(f"ray{a}", [0, 2.15, ZA-.16], [.76*math.sin(math.radians(a)), 2.15+.76*math.cos(math.radians(a)), ZA-.16], .035, WD) for a in (-55, 0, 55)]]))
    glass.append(grp("fanlight", [arched("g", 0, 1.56, 2.15, 2.15, ZA-.215, ZA-.18, GL), bx("cut", -2, 2, 0, 2.18, -3, 3, GL, 0, mode="sub")]))
    leaves = {}
    for side, s in (("left", -1), ("right", 1)):
        a, b = sorted((s*.006, s*.80))
        k = [bx("leaf", a, b, P+.005, 2.12, ZA-.2, ZA-.09, WD, .01)]
        for j, (p, q) in enumerate(((P+.14, .72), (.86, 1.38), (1.52, 2.0))):
            k += [bx(f"sink{j}", a+.1, b-.1, p, q, ZA-.12, ZA, WD_D, 0, mode="sub"), bx(f"field{j}", a+.17, b-.17, p+.07, q-.07, ZA-.14, ZA-.085, "#7d4f30", .2)]
        k.append(ball("knob", [s*.12, 1.12, ZA-.075], .09, "#b08d3f"))
        leaves[side] = k
    # terracotta roof tiles seen behind the parapet
    tile = [bx("deck", -W2+.3, W2-.3, TOP-.36, TOP-.24, ZB+.25, ZF-.3, TC)]
    tile.append(grp("rolls", [cyl("r", [0, TOP-.23, (ZB+ZF)/2-.05], .09, ZF-ZB-.55, "#b86e48", axis="z", repeat=lin(int((2*W2-.9)/.27), 1, 1, .27, 0, 0))]))
    parts = {s: {"layers": [f"Wood_{s}"], "joint": "hinge", "pivot": [r4(.80*(-1 if s == 'left' else 1)), P, ZA-.15], "axis": [0, 1, 0]} for s in ("left", "right")}
    about = ("Mass: a two storey town hall 9.9 m wide: a three arched arcade in front with a side arch at each end, a plastered upper floor, and a curved gable with a medallion over the middle. Stone piers, imposts, arch rims, string course, cornice and coping; "
             "stone finials over the four front piers; three iron balconies before glazed double windows, framed windows on sides and back; a panelled double door with a fanlight inside the arcade; tiled flat roof behind the parapet; flagged paving. Empty inside.")
    tg = tags("town_hall", ["colonial town hall", "city hall", "arcade building", "cabildo", "government building", "municipal building"], "ground",
              {"Stone_paving": M("sandstone"), "Plaster": M("plaster", finish=["painted"], hollow=True), "Stone": M("sandstone", finish=["carved"], hollow=True), "Metal": M("iron"), "Glass": M("glass"), "Wood": M("lumber", finish=["painted"]),
               "Tile": M("roof_tile"), "Wood_left": M("lumber"), "Wood_right": M("lumber")}, setting=["town"], parts=parts)
    return about, tg, [L("Stone_paving", pl, .85), L("Plaster", plaster, .9), L("Stone", st, .75), L("Metal", iron, .45, .8), L("Glass", glass, .15), L("Wood", wood, .6), L("Tile", tile, .8), L("Wood_left", leaves["left"], .55), L("Wood_right", leaves["right"], .55)]


def main(args):
    nf = ROOT / "_scratch/sh40/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{d}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
        nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
