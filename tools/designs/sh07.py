"""SH07: Norse sod-roofed buildings, rampart, tower, bridge, gate; Celtic windows, doors, fences and building parts.
Usage: python tools/designs/sh07.py type ...   (writes the next free candidate, remembered in _scratch/sh07/numbers.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, horn
from he12 import poly
import sh05 as n5
from sh05 import beam, rod, turn, footing, logs, case, door, roof, gable, stones, R, r4, W, WL, WD, G, IR, IR_D, ST, ST_L, ST_D

TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def walls2(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}

# ---------------------------------------------------------------- sod
GR = ("#687b39", "#718440", "#7b8d46")
BL = ("#879a4a", "#96a654", "#788c40")
def clump(n, at, rng, s=1.0, m=5):
    kids = []
    for i in range(m):
        a = i*2*math.pi/m+rng.uniform(-.4, .4); h = rng.uniform(.22, .36)*s*(1.25 if i == 0 else 1); t = 0 if i == 0 else rng.uniform(14, 30)
        r = 0 if i == 0 else .055*s
        kids.append(box(f"blade{i}", R([r*math.cos(a), h*.42, r*math.sin(a)]), R([.1*s, h, .075*s]), BL[i % 3], cone=.66, rotate=R([t*math.sin(a), 0, -t*math.cos(a)])))
    return grp(n, kids, at=R(at))
def sod_mass(n, x0, x1, z0, z1, rng, edges=("front", "left", "right"), th=.20, hang=.06, step=.62, clip=None):
    """One thick soft mat over x0..x1, z0..z1 lying on y = 0, with swelling lumps and a ragged hanging edge."""
    kids = [box("mat", R([(x0+x1)/2, th/2, (z0+z1)/2]), R([x1-x0, th, z1-z0]), GR[1], round=.5)]
    nx = max(1, round((x1-x0)/step)); nz = max(1, round((z1-z0)/step)); sx = (x1-x0)/nx; sz = (z1-z0)/nz
    for i in range(nx):
        for j in range(nz):
            kids.append(ball(f"lump{i}_{j}", R([x0+sx*(i+.5)+rng.uniform(-.12, .12), th*.7+rng.uniform(-.02, .035), z0+sz*(j+.5)+rng.uniform(-.1, .1)]),
                             R([sx*rng.uniform(1.15, 1.5), th*rng.uniform(.8, 1.05), sz*rng.uniform(1.05, 1.35)]), GR[(i+2*j+rng.randrange(2)) % 3], blend=.11))
    def fringe(tag, a, b, fixed, along, out):
        u = a; i = 0
        while u < b:
            w = rng.uniform(.17, .42); d = rng.uniform(.0, 1.0)
            c = u+w/2; p = [c, th*.45-d*hang, fixed+out*rng.uniform(-.05, .03)] if along == "x" else [fixed+out*rng.uniform(-.05, .02), th*.45-d*hang, c]
            sz_ = [w*1.15, th*.75+d*hang, .24] if along == "x" else [.24, th*.75+d*hang, w*1.15]
            kids.append(ball(f"{tag}{i}", R(p), R(sz_), GR[rng.randrange(3)], blend=.05)); u += w*.78; i += 1
    if "front" in edges: fringe("eave", x0, x1-.1, z1, "x", 1)
    if "back" in edges: fringe("tail", x0, x1-.1, z0, "x", -1)
    if "left" in edges: fringe("vl", z0+.1, z1-.1, x0, "z", -1)
    if "right" in edges: fringe("vr", z0+.1, z1-.1, x1, "z", 1)
    if clip: kids.append(clip)
    return grp(n, kids)
def sod_roof(ln, hw, H, ey, rng, lift=.0, th=.22):
    """Two sod slopes (front built, back mirrored), a ridge roll and grass clumps. Returns (turf shapes, grass shapes)."""
    a = math.atan2(H, hw); sl = math.hypot(hw, H); top = ey+H
    def world(x, y, z): return [x, top+y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a)]
    mass = sod_mass("mat", -ln/2+.05, ln/2-.05, .0, sl+.05, rng, th=th)
    turf = [grp("slopes", [grp("front", [mass], at=[0, r4(top+lift), 0], rotate=[r4(math.degrees(a)), 0, 0])], mirror="z"),
            cyl("ridge", [0, r4(top+th*.95), 0], th*.75, ln-.3, GR[1], axis="x", round=.6, blend=.08)]
    for i, x in enumerate(np.arange(-ln/2+.4, ln/2-.3, .55)): turf.append(ball(f"crest{i}", R([x, top+th*1.0, rng.uniform(-.04, .04)]), R([rng.uniform(.6, .85), rng.uniform(.24, .34), .5]), GR[i % 3], blend=.1))
    g = []; k = 0
    def put(x, z, s=1.0):
        nonlocal k
        p = world(x, th*.85+lift, z); g.append(clump(f"tuft{k}", p, rng, s)); k += 1
    for x in np.arange(-ln/2+.2, ln/2-.15, .38): put(x+rng.uniform(-.1, .1), sl-.08+rng.uniform(-.06, .04), rng.uniform(.8, 1.05))
    n = int(ln/.75)
    for i in range(n):
        cx = -ln/2+(i+.5)*ln/n+rng.uniform(-.25, .25); cz = sl*(.3 if i % 2 else .62)+rng.uniform(-.12, .12)
        for dx, dz in ((0, 0), (.19, .11), (-.14, .17)): put(cx+dx, cz+dz, rng.uniform(.75, 1.1))
    grass = [grp("slopes", g, mirror="z")]
    for i, x in enumerate(np.arange(-ln/2+.3, ln/2-.2, .48)): grass.append(clump(f"crown{i}", [x+rng.uniform(-.08, .08), top+th*1.5, rng.uniform(-.05, .05)], rng, rng.uniform(.8, 1.1)))
    return turf, grass
def TM(**k): return {"Turf": M("turf", hollow=True), "Grass": M("grass"), **k}


@design("norse/architecture/buildings/cabin_sod")
def cabin_sod():
    about, tg, layers = n5.TYPES["cabin_sod"][1]()
    rng = random.Random(7); turf, grass = sod_roof(4.55, 1.95, 1.3, 1.95, rng)
    layers = [l for l in layers if l["name"] != "Turf"]
    layers += [L("Turf", turf, .95), L("Grass", grass, .95)]
    tg["layers"]["Turf"] = M("turf", hollow=True); tg["layers"]["Grass"] = M("grass")
    return about.replace("thick grassy sod roof", "thick soft sod roof with a ragged hanging edge and clumps of grass"), tg, layers


@design("norse/architecture/fences/rampart_earth")
def rampart_earth():
    rng = random.Random(62); EA, EA_D, EA_L = "#7d5c40", "#715238", "#886749"
    def prism(n, pts, c, ln=3.0, **k): return turn(n, [poly("p", [(-z, y) for z, y in pts], ln, c, soft=.01)], 90, **k)
    clip = lambda: box("ends", [0, 1, 0], [3.0, 4, 6], EA, mode="intersect")
    clods = []
    for i in range(16):
        x = -1.3+2.6*((i*7) % 16)/15; z = rng.uniform(.95, 1.28); y = (1.35-z)*1.25
        clods.append(ball(f"clod{i}", R([x, y, z-.04]), R([rng.uniform(.28, .55), rng.uniform(.14, .24), rng.uniform(.22, .34)]), EA_L if i % 3 else EA_D, blend=.07))
    for i in range(9):
        x = -1.2+2.4*((i*4) % 9)/8; y = rng.uniform(.2, .9)
        clods.append(ball(f"back{i}", R([x, y, -1.25+.41*y+.03]), R([rng.uniform(.3, .6), rng.uniform(.16, .26), .24]), EA_L if i % 2 else EA_D, blend=.07))
    earth = grp("bank", [prism("body", [(1.35, 0), (-1.25, 0), (-.76, 1.2), (.34, 1.2), (.66, .62), (.95, .52)], EA), *clods,
                         box("strata", [0, .2, 0], [3.4, .02, 3], EA_D, mode="seam", blend=.04, repeat=lin(1, 4, 1, 0, .23, 0)), clip()])
    cap = grp("cap", [sod_mass("mat", -1.55, 1.55, -.80, .46, rng, edges=("front", "back"), th=.2, hang=.14, step=.55)], at=[0, 1.16, 0])
    turf = [grp("sod", [cap, grp("ledge", [sod_mass("mat", -1.55, 1.55, .66, .96, rng, edges=("front",), th=.11, hang=.09, step=.5)], at=[0, .52, 0]),
                        *[ball(f"patch{i}", R([x, (1.35-z)*1.22, z-.03]), R([w, .18, .34]), GR[i % 3], blend=.06) for i, (x, z, w) in enumerate(((-.95, 1.16, .75), (-.55, 1.04, .5), (.55, 1.22, .55), (1.15, 1.0, .7)))],
                        clip()])]
    g = []; k = 0
    spots = [(x, 1.33, z) for x, z in ((-1.25, .36), (-.8, .4), (-.66, .2), (-.1, .38), (.45, .32), (.62, .16), (1.2, .4), (-1.1, -.2), (-.35, -.05), (.2, -.3), (.95, -.1), (.8, -.42), (-.6, -.45))]
    spots += [(x, .62, .9) for x in (-1.3, -1.1, -.5, .1, .28, .85, 1.3)] + [(-.95, .26, 1.14), (1.1, .42, 1.0), (.55, .15, 1.23)]
    for p in spots: g.append(clump(f"tuft{k}", [p[0]+rng.uniform(-.05, .05), p[1], p[2]], rng, rng.uniform(.75, 1.05))); k += 1
    zf = .76; PALE = "#c49a66"
    wood = [grp(f"post{i}", [cyl("s", [0, .9, 0], .075, 1.1, W, round=.2), box("t", [0, 1.5, 0], [.145, .14, .145], PALE, cone=.8, round=.2)], at=[-1.35+.9*i, 0, zf]) for i in range(4)]
    wood += [box(f"rail{i}", [0, y, zf-.07+.015*(i % 2)], [3.0, .11, .09], (W, WL)[i % 2], round=.3) for i, y in enumerate((.74, .93, 1.12, 1.31))]
    for i in range(12):
        x = -1.375+.25*i; h = rng.uniform(.55, .8)
        wood.append(grp(f"stake{i}", [cyl("shaft", [0, h/2, 0], .06, h, WL if i % 2 else "#9a7a58"), box("tip", [0, h+.1, 0], [.118, .22, .118], PALE, cone=.95, round=.2)], at=R([x, 1.2, -.62]), rotate=R([rng.uniform(-4, 4), 0, rng.uniform(-6, 6)])))
    return ("Mass: a straight run of earth bank with battered faces, banded soil and clods, a ledge carrying a post-and-rail revetment, a thick soft sod cap with a ragged overhang and grass clumps, sharpened stakes along the back. Ends flat and square at +-1.5 m.",
            tags("rampart", ["earthwork", "earth wall", "embankment", "fort bank", "palisade bank"], "ground", TM(Earth=M("earth"), Wood=M("oak")), setting=["castle", "town"], sockets=walls2(1.5)),
            [L("Earth", [earth], .95), L("Turf", turf, .95), L("Grass", g, .95), L("Wood", wood, .8)])


@design("norse/architecture/buildings/byre")
def byre():
    rng = random.Random(17); LX, WZ = 4.3, 2.8; y0, y1 = .16, 2.1; dx, dw, dh = .05, 1.35, 1.78; zf = WZ/2
    DARK = "#24170f"
    walls = logs("log", LX, WZ, y0, y1, r=.12, over=.12)
    wood = [grp("walls", walls+[box("doorway", [dx, y0+dh/2, zf-.45], [dw, dh, 1.6], DARK, mode="sub")]), case("case", dw, dh, y0, zf+.04, x=dx, d=.2)]
    wood += [box(f"stud{i}", [x, (y0+y1)/2, z], [.2, y1-y0, .2], W, round=.15) for i, (x, z) in enumerate(((-LX/2+.02, zf+.01), (LX/2-.02, zf+.01), (-LX/2+.02, -zf-.01), (LX/2-.02, -zf-.01)))]
    wood += [beam("brace_l", (-1.95, 1.95, zf+.09), (-.95, .2, zf+.09), .13, WL), beam("brace_r", (2.02, 1.95, zf+.09), (1.45, .9, zf+.09), .11, WL),
             box("tie", [0, y1+.02, zf-.02], [LX+.3, .16, .24], WL, round=.1, mirror="z"),
             box("slats", [-LX/2-.07, 1.45, .0], [.1, .34, .09], DARK, repeat=lin(1, 1, 3, 0, 0, .0) if False else lin(1, 1, 1))]
    wood.pop()
    wood.append(gable("gab", 1.55, 1.12, y1-.02, LX/2-.1, t=.14, pitch=.22))
    wood += [box("gpost", [LX/2-.02, y1+.45, .0], [.12, 1.0, .16], WL, mirror="x"), box("gbar", [LX/2-.02, y1+.12, 0], [.13, .14, 2.9], WL, mirror="x")]
    hw, H, ey = 1.95, 1.35, 1.95; a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); ln = LX+.65
    _, rw = roof("roof", ln, hw, H, ey, cross=.4, ridge=False)
    wood += rw+[box("eave_log", [0, ey+.05, hw+.02], [ln, .17, .17], W, round=.6, mirror="z"), box("roof_bed", [0, ey+H/2-.02, hw/2], [ln-.1, .09, sl], WD, rotate=[r4(a), 0, 0], mirror="z")]
    turf, grass = sod_roof(ln-.1, hw, H, ey, rng)
    stone = footing("foot", LX+.12, WZ+.12, .2, rng)
    stone = [grp("foot", stone+[box("way", [dx, .2, zf], [dw, .12, .7], G, mode="sub")]), box("sill_stone", [dx, .08, zf+.14], [dw+.1, .16, .5], ST_L, round=.2)]
    layers, parts, mats = [], {}, {}
    door(.92, dh-.08, y0+.04, zf+.11, layers, parts, mats, x=dx+dw/2+.62)
    wood.append(box("hinge_post", [dx+dw/2+.15, y0+dh/2, zf+.08], [.1, dh, .1], WD))
    return ("Mass: a low byre of notched logs on stones with a wide open doorway into a dark stall, raking braces on the front, boarded gables, a thick soft sod roof with ragged edge and grass clumps. The plank door stands open against the wall, in its own layers.",
            tags("byre", ["cowshed", "barn", "stable", "cattle shed", "viking barn"], "ground", TM(Wood=M("pine", hollow=True), Stone=M("granite"), **mats), setting=["farm"], parts=parts),
            [L("Wood", wood, .75), L("Stone", stone, .9), L("Turf", turf, .95), L("Grass", grass, .95)]+layers)


@design("norse/architecture/buildings/tower_watch_thatch")
def tower_watch_thatch():
    rng = random.Random(27); TH, TH_D, TH_L = "#b59a66", "#8e744a", "#cbb27d"
    wood = []
    def leg(y): return 1.22-(1.22-.9)*y/2.85
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        wood += [rod(f"leg{i}", (sx*1.22, 0, sz*1.22), (sx*.9, 2.9, sz*.9), .12, W), cyl(f"collar{i}", [sx*1.19, .28, sz*1.19], .16, .14, WD, round=.3),
                 rod(f"post{i}", (sx*.9, 2.9, sz*.9), (sx*.9, 4.95, sz*.9), .10, W)]
    for k, ang in enumerate((0, 90, 180, 270)):
        a, b = leg(.5), leg(2.55)
        face = [beam("x1", (-a, .5, a), (b, 2.55, b), .12, WL), beam("x2", (a, .5, a-.015), (-b, 2.55, b-.015), .11, W),
                box("girt_lo", [0, .5, a], [2*a+.3, .14, .13], WL, round=.2), box("girt_hi", [0, 2.58, b], [2*b+.34, .14, .13], WL, round=.2),
                box("rim", [0, 2.98, 1.14], [2.42, .2, .16], W, round=.15),
                box("rail", [0, 3.95, .93], [1.9, .12, .13], WL, round=.3), box("rail_lo", [0, 3.2, .93], [1.9, .09, .1], WD),
                box("baluster", [0, 3.56, .93], [.11, .78, .07], W, repeat=lin(7, 1, 1, .22)),
                box("eave_beam", [0, 4.78, .9], [2.06, .13, .13], WD)]
        if ang == 180: face = [s for s in face if s["name"] not in ("x1", "x2")]+[]
        wood.append(turn(f"face{k}", face, ang))
    wood += [box("deck", [0, 3.06, 0], [2.3, .1, 2.3], WL), box("plank_gap", [0, 3.12, 0], [.02, .06, 2.4], G, mode="sub", repeat=lin(9, 1, 1, .25))]
    wood += [rod(f"lad{s}", (s*.28, 0, -2.0), (s*.28, 3.1, -1.14), .06, WL) for s in (-1, 1)]
    for i in range(9):
        t = (i+1)/10; wood.append(rod(f"rung{i}", (-.3, 3.1*t, -2.0+.86*t), (.3, 3.1*t, -2.0+.86*t), .045, WD))
    def tier(n, y, ro, ri, h, c, teeth):
        return grp(n, [lathe("cone", [0, 0, 0], [[ro*.9, y], [ro, y+.05], [ro*.93, y+.14], [ri, y+h], [.02, y+h+.08]], c),
                       grp("notches", [box("n", [0, y, 0], [.17, .3, .24], TH_D, rotate=[0, 0, 45])], repeat=rad(teeth, ro*.99), mode="sub"),
                       box("straw", [0, y+h*.45, 0], [.022, h*1.3, .05], TH_D, mode="sub", repeat=rad(teeth*2, ro*.9*.62+ri*.38))])
    roofs = [tier("t0", 4.72, 1.68, .9, .6, TH, 22), tier("t1", 5.18, 1.22, .5, .62, TH_L, 17), tier("t2", 5.68, .74, .05, .72, TH, 11),
             cyl("knot", [0, 6.38, 0], .11, .18, TH_D, round=.5)]
    cap = [cyl("finial", [0, 6.55, 0], .06, .26, WD, round=.3)]
    stone = [ball(f"pad{i}", [sx*1.24, .02, sz*1.24], [.5, .24, .48], ST_D if i % 2 else ST) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    stone.append(box("ground", [0, -1, 0], [6, 2, 6], ST, mode="sub"))
    return ("Mass: a lookout on four splayed log legs with crossed braces, a railed platform with four roof posts, a round thatch roof in three ragged tiers, a ladder at the back.",
            tags("watchtower", ["lookout tower", "guard tower", "watch post", "viking tower", "lookout"], "ground", {"Wood": M("oak"), "Thatch": M("thatch", hollow=True), "Stone": M("granite")}, setting=["town", "castle"]),
            [L("Wood", wood+cap, .8), L("Thatch", roofs, .95), L("Stone", stone, .9)])


@design("norse/architecture/bridges/bridge_covered_norse")
def bridge_covered_norse():
    rng = random.Random(37); HS = 2.45; SH = ("#76665a", "#65564b", "#857567")
    yd = lambda x: .72+.78*(1-(x/HS)**2)
    ang = lambda x: math.degrees(math.atan(-2*.78*x/HS**2))
    wood = []; n = 20; w = 2*HS/n
    for i in range(n):
        x = -HS+w*(i+.5); wood.append(box(f"plank{i}", R([x, yd(x), 0]), R([w*.96+.01, .1, 1.9]), WL if i % 2 else W, round=.15, rotate=[0, 0, r4(ang(x))]))
    xs = np.linspace(-HS, HS, 9)
    def curve(nm, off, z, t, c, a=-HS, b=HS):
        pts = np.linspace(a, b, 9)
        return grp(nm, [beam(f"s{i}", (p, yd(p)+off, z), (q, yd(q)+off, z), t, c) for i, (p, q) in enumerate(zip(pts, pts[1:]))], mirror="z")
    wood += [curve("girder", -.16, .9, .24, WD), curve("rail", .86, .92, .11, WL), curve("plate", 1.92, .92, .15, WD)]
    under = [(r4(x), r4(.2+1.02*(1-(x/2.15)**2)), .78, .1) for x in np.linspace(-2.15, 2.15, 13)]
    wood.append({"name": "arch_under", "points": under, "curvature": 1, "spline_behavior": "smooth", "color": W, "blend": 0, "mirror": "z"})
    for i, x in enumerate((-2.38, -1.19, 0, 1.19, 2.38)):
        wood.append(box(f"post{i}", R([x, yd(x)+.93, .93]), [.16, 2.05, .16], W, round=.15, mirror="z"))
        wood.append(box(f"tie{i}", R([x, yd(x)+1.93, 0]), [.12, .13, 1.95], WD))
    k = 0
    for x in np.arange(-2.19, 2.3, .199):
        if min(abs(x-p) for p in (-2.38, -1.19, 0, 1.19, 2.38)) < .15: continue
        wood.append(box(f"bal{k}", R([x, yd(x)+.44, .92]), [.075, .8, .07], W, mirror="z")); k += 1
    RX = 2.95; hw, H = 1.28, .72; a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H)
    yr = lambda x: yd(x)+1.88
    shingle = []; m = 9; seg = 2*RX/m
    for i in range(m):
        x = -RX+seg*(i+.5); phi = math.degrees(math.atan2(yr(x+seg/2)-yr(x-seg/2), seg)); ln = seg/math.cos(math.radians(phi))+.035
        kids = [box("under", [0, -.05, sl/2], R([ln-.02, .07, sl]), "#4a3c33")]
        p = sl/4; nx = 3
        for j in range(4):
            z = sl-p*(j+.5); off = ln/nx*(.25 if j % 2 else -.25)
            kids.append(grp(f"c{j}", [box("board", [0, .025+.004*(i % 2), r4(z)], R([ln, .05, p*1.3]), SH[(i+j) % 3], rotate=[r4(-6.5), 0, 0]),
                                      box("cut", [r4(off), .05, r4(z+p*.22)], R([.028, .16, p]), "#382e28", mode="sub", repeat=lin(nx, 1, 1, r4(ln/nx)))]))
        shingle.append(grp(f"seg{i}", [grp("both", [grp("front", kids, at=[0, H, 0], rotate=[r4(a), 0, 0])], mirror="z"),
                                       box("ridge", [0, r4(H+.07), 0], R([ln, .11, .2]), "#574a40", round=.3)], at=R([x, yr(x), 0]), rotate=[0, 0, r4(phi)]))
    for s in (-1, 1):
        x = s*RX
        brd = box("board", [0, -.02, (sl-.3)/2], R([.1, .17, sl+.34]), WL, round=.15)
        wood.append(grp(f"barge{s}", [grp("m", [grp("t", [brd], at=[0, H, 0], rotate=[r4(a), 0, 0])], mirror="z")], at=R([x, yr(x)+.02, 0]), rotate=[0, 0, r4(s*-12)]))
    stone = []
    for s in (-1, 1):
        x0, x1 = (HS-.3, HS+.22) if s > 0 else (-HS-.22, -HS+.3)
        stone.append(box(f"core{s}", [s*(HS-.02), .33, 0], [.46, .66, 2.0], ST_D))
        for zs in (-1, 1): stone += stones(f"ab{s}{zs}", x0, x1, zs*.98, 0, 3, .23, rng, depth=.2, w=(.22, .34))
        stone += stones(f"face{s}", -.9, .9, s*(HS-.24), 0, 3, .23, rng, depth=.2, w=(.3, .5), face="x")
        for j, (h, xo) in enumerate(((.57, .36), (.38, .66), (.19, .96))):
            wood.append(box(f"step{s}{j}", [r4(s*(HS+xo)), r4(h), 0], [.36, .09, 1.7], WL if j % 2 else W, round=.2))
            stone.append(box(f"riser{s}{j}", [r4(s*(HS+xo)), r4((h-.03)/2), 0], [.3, r4(h-.03), 1.56], ST_D if j % 2 else ST, round=.08))
        wood.append(beam(f"string{s}", (s*(HS+.05), .66, .86), (s*(HS+1.14), .08, .86), .13, WD))
        wood.append(beam(f"stringb{s}", (s*(HS+.05), .66, -.86), (s*(HS+1.14), .08, -.86), .13, WD))
    return ("Mass: a humped plank bridge on a timber arch between stone abutments with steps at each end, five posts a side carrying a humped roof of shingle courses, balusters between the posts.",
            tags("bridge", ["covered bridge", "roofed bridge", "footbridge", "arched bridge", "viking bridge"], "ground", {"Wood": M("oak"), "Shingle": M("lumber", condition=["weathered"], hollow=True), "Stone": M("granite")}, setting=["town", "farm"]),
            [L("Wood", wood, .8), L("Shingle", shingle, .85), L("Stone", stone, .9)])


@design("norse/architecture/gates/gate_yard")
def gate_yard():
    rng = random.Random(47); PX = 1.14; PALE = "#b58c5c"; X = 2.45
    wood = []
    for s in (-1, 1):
        wood += [box(f"post{s}", [s*PX, 1.45, 0], [.24, 2.9, .24], W, bevel=.14), box(f"tip{s}", [s*PX, 3.03, 0], [.235, .28, .235], PALE, cone=.92),
                 beam(f"brace{s}", (s*PX, 2.02, 0), (s*(PX-.42), 2.5, 0), .12, WL), cyl(f"peg{s}", [s*PX, 2.56, .13], .045, .08, WD, axis="z", round=.3)]
        x = PX+.21; i = 0
        for x in np.linspace(PX+.21, X-.095, 6):
            h = 1.78+rng.uniform(-.1, .12)+(.1 if i % 2 else 0); c = (W, WD, "#7c4e30")[i % 3]
            wood += [cyl(f"stake{s}{i}", [r4(s*x), r4(h/2), 0], .095, r4(h), c), box(f"point{s}{i}", [r4(s*x), r4(h+.12), 0], [.185, .26, .185], PALE, cone=.93, round=.3)]; i += 1
        wood += [box(f"rail{s}{j}", [s*(PX+X)/2, y, -.11], [X-PX, .11, .09], WL, round=.2) for j, y in enumerate((.45, 1.35))]
    wood.append(box("beam", [0, 2.56, 0], [2*PX+.66, .2, .2], WL, bevel=.12))
    layers, parts, mats = [], {}, {}
    for s, nm in ((-1, "left"), (1, "right")):
        cx = s*.51; lw = 1.0
        boards = [box("boards", [cx, 1.06, 0], [lw, 2.0, .08], WD), box("joints", [cx, 1.06, 0], [.014, 2.2, .4], G, mode="seam", blend=.018, repeat=lin(5, 1, 1, .2)),
                  cyl("arc", [0, -.33, 0], 2.36, .3, WD, axis="z", mode="intersect")]
        leaf = [grp("leaf", boards), box("ledge_lo", [cx, .34, .055], [.9, .11, .045], WL), box("ledge_hi", [cx, 1.52, .055], [.9, .11, .045], WL), box("ledge_mid", [cx, .93, .055], [.9, .1, .045], WL),
                beam("brace_a", (cx-s*.42, .4, .052), (cx+s*.42, .9, .052), .08, W), beam("brace_b", (cx-s*.42, .98, .052), (cx+s*.42, 1.48, .052), .08, W)]
        iron = [box("strap_lo", [r4(s*.78), .34, .085], [.44, .065, .025], IR), box("strap_hi", [r4(s*.78), 1.52, .085], [.44, .065, .025], IR),
                cyl("knuckle_lo", [r4(s*1.01), .34, .07], .045, .16, IR_D), cyl("knuckle_hi", [r4(s*1.01), 1.52, .07], .045, .16, IR_D),
                grp("ring", [cyl("o", [0, 0, 0], .085, .035, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .05, .3, IR, axis="z", mode="sub")], at=[s*.12, 1.0, .11]),
                ball("boss", [s*.12, 1.085, .09], .07, IR_D)]
        layers += [L(f"Wood_{nm}", leaf, .75), L(f"Metal_{nm}", iron, .5, 1)]
        mats.update({f"Wood_{nm}": M("oak"), f"Metal_{nm}": M("iron")})
        parts[nm+"_leaf"] = {"layers": [f"Wood_{nm}", f"Metal_{nm}"], "joint": "hinge", "pivot": [s*1.02, 0, 0], "axis": [0, 1, 0]}
    stone = []
    for s in (-1, 1):
        a, b = sorted((s*(PX+.1), s*X))
        stone += stones(f"f{s}", a, b, .11, 0, 1, .16, rng, depth=.16, w=(.2, .36))+stones(f"b{s}", a, b, -.13, 0, 1, .14, rng, depth=.14, w=(.24, .4))
    stone = [grp("base", stone+[box("ends", [0, .5, 0], [2*X, 2, 2], ST, mode="intersect")])]
    return ("Mass: two tall pointed gate posts with a pegged cross beam and braces, two arched plank leaves with ledges and braces in their own layers, a short run of pointed stakes each side on a stone footing. Wall sockets at the ends.",
            tags("gate", ["farm gate", "yard gate", "wooden gate", "palisade gate", "viking gate"], "ground", {"Wood": M("oak"), "Stone": M("granite"), **mats}, setting=["farm", "town"], parts=parts, sockets=walls2(X)),
            [L("Wood", wood, .8), L("Stone", stone, .9)]+layers)


# ================================================================ Celtic stone and wood
CS = ["#8f8d84", "#86857a", "#9b998d", "#828176", "#959284"]
MOSS = "#6c7452"
CW, CWL, CWD = "#7a4a2c", "#9c673d", "#4a2f20"
CEL = ["home", "town"]
def voussoirs(n, centre, ri, t, a0, a1, m, depth, rng, gap=1.3, rr=.03):
    out = []; step = (a1-a0)/m
    for i in range(m):
        b0, b1 = a0+i*step+gap/2, a0+(i+1)*step-gap/2; tt = t+rng.uniform(-.015, .025)
        out.append(horn(f"{n}{i}", [centre[0], centre[1], 0], ri+tt, tt, tt, b0, b1, depth-rng.uniform(0, .04), CS[(i*2+rng.randrange(2)) % 5]))
        out[-1]["children"][0]["round"] = rr
    return out
def block(n, x0, x1, y0, y1, d, rng, c=None, gap=.014):
    return box(n, R([(x0+x1)/2, (y0+y1)/2, rng.uniform(-.008, .008)]), R([x1-x0-.004, y1-y0-gap, d-rng.uniform(0, .04)]), c or CS[rng.randrange(5)], round=.12,
               rotate=R([0, rng.uniform(-1.5, 1.5), rng.uniform(-1.0, 1.0)]), bevel=.02) if False else \
        box(n, R([(x0+x1)/2, (y0+y1)/2, rng.uniform(-.008, .008)]), R([x1-x0, y1-y0-gap, d-rng.uniform(0, .04)]), c or CS[rng.randrange(5)], round=.14, rotate=R([0, rng.uniform(-1.5, 1.5), rng.uniform(-.8, .8)]))


@design("celtic/architecture/windows/window_lancet")
def window_lancet():
    rng = random.Random(3); a = .28; sp = 1.07; t = .22; Ra = 2*a; D = .5
    stone = [block("sill", -.52, .52, 0, .27, D+.06, rng, CS[2])]
    hs = [(.27, .54), (.54, .80), (.80, sp)]
    for s in (-1, 1):
        for j, (y0, y1) in enumerate(hs):
            out = a+(.34 if j % 2 == 0 else .22)
            x0, x1 = sorted((s*a, s*out)); stone.append(block(f"j{s}{j}", x0, x1, y0, y1, D, rng))
    arch = voussoirs("vr", (-a, sp), Ra, t, 0, 72, 4, D, rng)+voussoirs("vl", (a, sp), Ra, t, 108, 180, 4, D, rng)
    point = math.sqrt(Ra*Ra-a*a)
    # the two top stones meet on the centre line
    arch = [grp("right", arch[:4]+[box("keep", [1.0, 1.6, 0], [2.0, 2.4, 2], CS[0], mode="intersect")]), grp("left", arch[4:]+[box("keep", [-1.003, 1.6, 0], [2.0, 2.4, 2], CS[0], mode="intersect")])]
    def splay(z):
        e = .065
        return grp(f"cham{int(z*10)}", [box("low", [0, (.27+sp)/2, z], [2*a+2*e, sp-.27+.001, .16], CS[3]),
                                         grp("top", [cyl("l", [-a, sp, z], Ra+e, .16, CS[3], axis="z"), cyl("r", [a, sp, z], Ra+e, .16, CS[3], axis="z", mode="intersect"), box("up", [0, sp+1, z], [2, 2, 1], CS[3], mode="intersect")])], mode="sub")
    body = grp("frame", stone[1:]+arch+[splay(D/2), splay(-D/2)])
    sill_top = [stone[0], box("sill_step", [0, .27, 0], [2*a+.02, .08, D-.12], CS[4], round=.2), box("moss", [-.2, .29, .06], [.2, .045, .2], MOSS, round=.7), box("moss2", [.22, .02, .25], [.3, .07, .07], MOSS, round=.8)]
    apex = sp+point
    return ("Mass: a sill slab, three jamb stones a side, long and short in turn, and a pointed arch of three voussoirs a side; the inner edge chamfered back on both faces. Moss at the sill.",
            tags("window", ["lancet window", "pointed window", "gothic window", "chapel window", "stone window"], "opening", {"Stone": M("stone")}, setting=["home", "castle", "temple"],
                 cut={"shape": "pointed", "at": [0, .14, 0], "size": [.76, r4(apex+.11-.14)], "rise": r4(point+.09)}),
            [L("Stone", [body, *sill_top], .95)])


@design("celtic/architecture/doors/arch_stone_door")
def arch_stone_door():
    rng = random.Random(8); a = .66; sp = 1.58; D = .5
    stone = []
    for s in (-1, 1):
        ys = [0, .34, .60, .93, 1.20, sp]
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            out = a+(.47 if j % 2 == 0 else .29)+rng.uniform(-.02, .02)
            x0, x1 = sorted((s*a, s*out)); stone.append(block(f"j{s}{j}", x0, x1, y0, y1, D, rng))
    stone += voussoirs("v", (0, sp), a, .29, 0, 180, 11, D, rng, gap=1.0)
    stone.append(horn("key", [0, sp, 0], a+.37, .37, .37, 82.5, 97.5, D+.035, CS[2]))
    moss = [box(f"moss{i}", [x, y, z], [w, .055, .06], MOSS, round=.9) for i, (x, y, z, w) in enumerate(((-.9, .02, .245, .34), (.86, .02, .245, .3), (.92, .34, .24, .22), (-.82, .6, .235, .18), (-.86, .93, .235, .24), (.84, 1.2, .235, .2), (-.8, 0.05, -.245, .3), (.9, .93, -.235, .24)))]
    return ("Mass: two jambs of five stones, long and short in turn, carrying a round arch of eleven voussoirs with a proud keystone. Moss in the joints. Open.",
            tags("doorway", ["stone arch", "round arch door", "archway", "stone doorway", "chapel door"], "opening", {"Stone": M("stone", condition=["mossy"])}, setting=["home", "castle", "temple"],
                 cut={"shape": "arch", "at": [0, 0, 0], "size": [1.62, r4(sp+.81)]}),
            [L("Stone", stone+moss, .95)])


@design("celtic/architecture/doors/gate_plank_small")
def gate_plank_small():
    rng = random.Random(9); WD_ = ("#7a4f31", "#85593a", "#6f472c", "#80533445"[:7])
    wood = []; w = .25
    for i in range(4):
        x = -.375+i*w; h = 1.40+(.0, -.012, -.004, .012)[i]
        wood.append(box(f"plank{i}", R([x, h/2, 0]), R([w-.014, h, .085]), WD_[i], round=.06))
        wood.append(box(f"crack{i}", R([x+rng.uniform(-.06, .06), .05, .045]), [.014, .2, .02], "#3a2415", mode="sub"))
    wood.append(box("core", [0, .7, -.015], [.95, 1.28, .05], "#4a2f1e"))
    wood += [box(f"ledge{j}", [0, y, .067], [.99, .14, .055], "#946340", round=.12) for j, y in enumerate((.27, 1.12))]
    z = .1
    iron = []
    for j, y in enumerate((.27, 1.12)):
        iron += [box(f"strap{j}", [-.19, y, z], [.64, .065, .026], "#5b6066", round=.15), cyl(f"knuckle{j}", [-.53, y, .06], .036, .17, "#4a4e53", round=.2),
                 box(f"lug{j}", [-.505, y, .083], [.07, .07, .05], "#5b6066"),
                 *[ball(f"rivet{j}{k}", [x, y, z+.015], [.05, .05, .035], "#868c93") for k, x in enumerate((-.40, -.16, .08))],
                 ball(f"nail{j}", [.43, y, .098], [.045, .045, .032], "#868c93")]
    iron += [box("bolt", [.34, .66, .07], [.48, .05, .05], "#6a7077", round=.3), ball("bolt_end", [.58, .66, .07], .065, "#5b6066"),
             box("keeper1", [.22, .66, .065], [.05, .1, .08], "#4a4e53", round=.2), box("keeper2", [.43, .66, .065], [.05, .1, .08], "#4a4e53", round=.2),
             box("plate", [.33, .63, .046], [.065, .34, .018], "#5b6066", round=.3), ball("knob", [.33, .75, .09], .07, "#868c93"),
             rod("thumb", (.33, .75, .05), (.33, .66, .08), .02, "#4a4e53")]
    return ("Mass: one small gate leaf of four uneven planks with two ledges, iron strap hinges with knuckles and rivets, and a sliding bolt with its keepers.",
            tags("gate", ["plank gate", "garden gate", "wooden door", "half door", "hatch"], "opening", {"Wood": M("oak"), "Metal": M("wrought_iron")}, setting=CEL+["farm"],
                 cut={"shape": "rect", "at": [0, .02, 0], "size": [.96, 1.36]},
                 parts={"leaf": {"layers": ["Wood", "Metal"], "joint": "hinge", "pivot": [-.53, 0, .06], "axis": [0, 1, 0]}}),
            [L("Wood", wood, .75), L("Metal", iron, .5, 1)])


@design("celtic/architecture/fences/fence_wattle_c")
def fence_wattle_c():
    rng = random.Random(14); X = 1.0; n = 5; p = 2*X/n; xs = [-X+p*(i+.5) for i in range(n)]
    stakes = []
    for i, x in enumerate(xs):
        h = 1.84+rng.uniform(-.04, .04)
        stakes.append(box(f"stake{i}", R([x, h/2, 0]), R([.058, h, .058]), ("#6e4428", "#7a4c2e")[i % 2], round=.45))
    rods = []; COL = ["#a07648", "#8a623c", "#b08757", "#7c5836"]
    for j in range(20):
        y = .17+j*.0815; s = 1 if j % 2 else -1; pts = []
        for k in range(-1, 2*n+2):
            x = -X+k*p/2; end = k <= 0 or k >= 2*n
            pts.append(R([x, y+(0 if end else rng.uniform(-.02, .02)), s*.048*math.cos(math.pi*(x-xs[0])/p), .025 if end else rng.uniform(.020, .029)]))
        rods.append({"name": f"rod{j}", "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": COL[(j*3) % 4], "blend": 0})
    weave_ = grp("weave", rods+[box("ends", [0, 1, 0], [2*X, 3, 1], CW, mode="intersect")])
    return ("Mass: a woven hurdle: five upright stakes and twenty hazel rods passing in front of one and behind the next, rows in opposite phase, rods ending flat so that panels repeat.",
            tags("hurdle", ["wattle fence", "woven fence", "wicker fence", "sheep hurdle", "garden fence"], "ground", {"Wood": M("willow")}, setting=CEL+["farm"], sockets=walls2(X)),
            [L("Wood", stakes+[weave_], .85)])


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


def main(args):
    import importlib
    for extra in ("sh07b",):
        try: importlib.import_module(extra).register(TYPES)
        except ModuleNotFoundError: pass
    nf = ROOT / "_scratch/sh07/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        path, fn = TYPES[t]; about, tg, layers = fn(); d = ROOT / path / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))


if __name__ == "__main__":
    sys.modules["sh07"] = sys.modules["__main__"]
    main(sys.argv[1:])
