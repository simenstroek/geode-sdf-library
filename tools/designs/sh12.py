"""SH12: Celtic lookout tower and Latin American architecture from the reference sheets (19 pieces).
Usage: python tools/designs/sh12.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar05 import tags, M, walls, trap, rod, octa, TOWN, RUINS

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        parts = p.split("/"); TYPES[parts[-1]] = f"{parts[0]}_american/architecture/{parts[1]}" if False else p; FUN[parts[-1]] = f; return f
    return deco
def la(p): return design("latin_american/architecture/"+p)
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def B(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, **k)
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, a, 0], **k)
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1

SS, SSL, SSD, SSJ = "#b7a584", "#cbbb9a", "#97866a", "#6b5d48"          # warm sandstone
SG, SGL, SGD, SGJ = "#9d9789", "#b3ad9d", "#837e71", "#57534a"          # grey stone
CREAM, CREAM_D, PINK, OCHRE = "#e3d7ba", "#b7a98c", "#cf8f6e", "#d0a45c"
TC, TC_D, TC_L = "#ad5d3a", "#7d3f28", "#c4734a"
BRK, BRK_D = "#a9603f", "#6e4330"
WD, WD_D, WD_L, IRON = "#7a4a2c", "#4a2f20", "#98683f", "#45474a"
TONE = {"s": [SS, "#ad9b7b", "#c0af8f", "#a89677"], "g": [SG, "#928d80", "#a8a294", "#89847a"]}
SAND = {"material": "sandstone", "condition": ["weathered"]}
PLAS = {"material": "plaster", "condition": ["cracked"]}
TILE, OAK = {"material": "roof_tile"}, {"material": "oak"}
IRN = {"material": "wrought_iron"}
def H_(m): return {**m, "hollow": True}

# ---------------------------------------------------------------- clay tile roofs
def tslope(n, W, D, H, p=.24, extra=()):
    """One slope facing +z: ridge along x on the local origin at height H, eave D out and H lower. Barrel tiles in rows."""
    s = math.hypot(D, H); a = math.degrees(math.atan2(H, D)); nr = max(2, round(W/p)); p = W/nr; m = max(2, round(s/.34)); st = s/m
    def col(nm, c, x0, k):
        return grp(nm, [cyl("roll", [0, .055, s/2], p*.33, s, c, axis="z"),
                        B("step", -p, p, .085, .4, s/2-.018, s/2+.018, TC_D, mode="sub", repeat=lin(1, 1, m-1, 0, 0, st)),
                        cyl("lip", [0, .055, s-.05], p*.40, .12, c, axis="z", round=.1)], at=[r4(x0), 0, 0], repeat=lin(k, 1, 1, r4(2*p), 0, 0))
    k1 = (nr+1)//2; k2 = nr//2
    x1 = -W/2+p/2+(k1-1)*p; x2 = -W/2+1.5*p+(k2-1)*p
    kids = [B("deck", -W/2, W/2, -.05, .05, 0, s, TC_D), col("cols_a", TC, x1, k1), col("cols_b", TC_L, x2, k2),
            B("courses", -W/2-.1, W/2+.1, .035, .2, s/2-.014, s/2+.014, TC_D, mode="sub", repeat=lin(1, 1, m-1, 0, 0, st))]
    return grp(n, [grp("tilt", kids, at=[0, H, 0], rotate=[r4(a), 0, 0]), *extra])
def gable_roof(W, hz, wall_top, H, over=.35, at=(0, 0, 0), p=.24, n="roof"):
    """Two tiled slopes, ridge along x. Walls are hz half deep and wall_top high. Gives (group, eave y, apex y)."""
    D = hz+over; ye = wall_top-H*over/D+.07; ap = ye+H
    g = grp(n, [grp("slopes", [tslope("s", W, D, H, p)], at=[0, r4(ye), 0], mirror="z"),
                cyl("ridge", [0, r4(ap+.07), 0], .12, W+.02, TC_L, axis="x"),
                grp("ridge_caps", [cyl("cap", [0, 0, 0], .14, .09, TC, axis="x", round=.2)], at=[0, r4(ap+.07), 0], repeat=lin(max(3, round(W/.45)), 1, 1, r4((W-.1)/max(3, round(W/.45))), 0, 0))], at=R(at))
    return g, ye, ap
def gable_body(n, hx, hz, ye, ap, D, c):
    """Wall block with two gable ends along x, cut just under the roof."""
    a = math.atan2(ap-ye, D); ym, zm = (ap+ye)/2-.04, D/2; off = 1.5
    return grp(n, [B("block", -hx, hx, 0, ap, -hz, hz, c),
                   box("pitch", R([0, ym+off*math.cos(a), zm+off*math.sin(a)]), R([2*hx+1, 3, math.hypot(D, ap-ye)+1.6]), c, rotate=[r4(math.degrees(a)), 0, 0], mode="sub", mirror="z")])
def hip_roof(A, Bz, H, ye, p=.24, n="hip_roof"):
    e = A-Bz; Q = 24/math.sqrt(2); hb = lambda off: box("hip_clip", [0, 0, r4(Q-off)], [24, 40, 24], TC_D, rotate=[0, 45, 0], mode="intersect")
    front = grp("front", [grp("fr", [tslope("s", 2*A, Bz, H, p), hb(e)])], at=[0, r4(ye), 0], mirror="z")
    side = grp("sides", [turn("lr", 90, [grp("sd", [tslope("s", 2*Bz, Bz, H, p), hb(0)])], at=[e, ye, 0])], mirror="x")
    hips = grp("hips", [rod("hip", (e, ye+H+.08, 0), (A-.02, ye+.1, Bz-.02), .11, TC_L)], mirror="xz")
    kids = [front, side, hips, ball("knob", [0, r4(ye+H+.14), 0], [.36, .34, .36], TC, mirror="x" if False else None)]
    kids[-1].pop("mirror")
    if e > .05: kids.append(cyl("ridge", [0, r4(ye+H+.08), 0], .12, 2*e+.1, TC_L, axis="x"))
    return grp(n, kids)

# ---------------------------------------------------------------- stone, plaster, openings
def ahole(cx, y0, r, sp, z, d, c, n="arch_cut"):
    """Round-arched cutter facing +z."""
    return grp(n, [B("o", cx-r, cx+r, y0, sp, z-d/2, z+d/2, c), cyl("t", [r4(cx), r4(sp), r4(z)], r4(r), d, c, axis="z")], mode="sub")
def aring(n, cx, sp, r, w, z, d, c, jc, joints=7, key=True):
    """Voussoir ring over an arch."""
    kids = [cyl("o", [0, 0, 0], r4(r+w), d, c, axis="z"), cyl("i", [0, 0, 0], r, d+.4, jc, axis="z", mode="sub"), B("half", -3, 3, 0, 3, -d, d, c, mode="intersect")]
    for i in range(1, joints):
        a = 180*i/joints
        kids.append(box(f"j{i}", R([(r+w/2)*math.cos(math.radians(a)), (r+w/2)*math.sin(math.radians(a)), 0]), [r4(w+.1), .022, r4(d+.2)], jc, rotate=[0, 0, r4(a)], mode="sub"))
    if key: kids.append(trap("keystone", w*.55, w*.85, r-.03, r+w+.07, d+.06, c))
    return grp(n, kids, at=R([cx, sp, z]))
def courses(n, x0, x1, y0, y1, h, z, d, pal, rng, w=(.45, .8), rd=.16, g=.022, mirror=None):
    """Coursed blocks along x centred on depth z, ends flush."""
    rows = max(1, round((y1-y0)/h)); rh = (y1-y0)/rows; out = []
    for j in range(rows):
        x = x0; i = 0
        while x < x1-.02:
            L_ = rng.uniform(*w)*(.6 if (i == 0 and j % 2) else 1); e = min(x1, x+L_)
            if x1-e < w[0]*.6: e = x1
            out.append(B(f"{n}{j}_{i}", x+g/2, e-g/2, y0+j*rh+g/2, y0+(j+1)*rh-g/2, z-d/2, z+d/2, rng.choice(TONE[pal]), round=rd))
            x = e; i += 1
    return grp(n, out, mirror=mirror) if mirror else grp(n, out)
def footing(hx, hz, h, rng, pal="s", proud=.07, rows=2, n="footing"):
    """Stone foot course round a rectangular house."""
    return grp(n, [courses("fb", -hx-proud, hx+proud, 0, h, h/rows, hz+proud-.11, .22, pal, rng, (.3, .7), .3, mirror="z"),
                   grp("lr", [turn("t", 90, [courses("s", -hz-proud+.1, hz+proud-.1, 0, h, h/rows, hx+proud-.11, .22, pal, rng, (.3, .7), .3)])], mirror="x")])
def patch(x, y, z, a, s=1.0, seed=1, cream=True):
    """Broken plaster on a face at distance z (turned a degrees): (cutter, bricks behind)."""
    rn = random.Random(seed)
    blobs = [ball(f"b{i}", R([x+dx*s, y+dy*s, z]), R([w*s, h*s, .13]), BRK_D) for i, (dx, dy, w, h) in enumerate([(0, 0, .6, .42), (-.22, .12, .34, .3), (.24, -.08, .32, .3), (.1, .18, .28, .2)])]
    cut = turn("patch", a, blobs, mode="sub")
    br = [B("bed", x-.34*s, x+.34*s, y-.2*s, y+.2*s, z-.13, z-.065, BRK_D)]
    for j in range(4):
        br.append(grp(f"c{j}", [B("brick", -.1*s, .1*s, -.042*s, .042*s, -.045, 0, rn.choice([BRK, "#b56c48", "#955438"]), round=.2)], at=R([x+(.05 if j % 2 else -.05)*s, y+(-.15+j*.1)*s, z-.032]), repeat=lin(3, 1, 1, r4(.22*s), 0, 0)))
    return cut, turn("patch_bricks", a, br)
def crack(a, z, pts, c="#8d7a62"):
    return turn("crack", a, [rod(f"c{i}", (*p, z), (*q, z), .014, c) for i, (p, q) in enumerate(zip(pts, pts[1:]))], mode="sub")
def planks(n, x0, x1, y0, y1, z, t=.09, c=WD, k=None, arch=False):
    w = x1-x0; m = k or max(2, round(w/.2)); kids = [B("leaf", x0, x1, y0, y1, z-t/2, z+t/2, c)]
    if arch: kids.append(cyl("top", R([(x0+x1)/2, y1, z]), r4(w/2), t, c, axis="z"))
    kids.append(box("joint", R([(x0+x1)/2, (y0+y1)/2+.3, z]), R([.014, y1-y0+1.6, t*3]), WD_D, mode="seam", blend=.02, repeat=lin(m-1, 1, 1, r4(w/m), 0, 0)))
    return grp(n, kids)
def studs(x0, x1, ys, z, n="studs", k=4):
    return grp(n, [ball("s", R([(x0+x1)/2, y, z]), [.055, .055, .05], IRON, repeat=lin(k, 1, 1, r4((x1-x0)/k), 0, 0)) for y in ys])
def door_fixed(n, a, z, x, w, h, arch=False):
    """A closed plank door with rails, studs and a ring, set back in a face at distance z: (wood, iron)."""
    wood = turn(n, a, [planks("pl", x-w/2, x+w/2, 0, h, z-.14, .1, arch=arch), B("rail", x-w/2+.03, x+w/2-.03, h*.2, h*.2+.11, z-.11, z-.06, WD_D),
                       B("rail2", x-w/2+.03, x+w/2-.03, h*.72, h*.72+.11, z-.11, z-.06, WD_D)])
    iron = turn(n+"_iron", a, [studs(x-w/2+.08, x+w/2-.08, [h*.2+.055, h*.72+.055], z-.055, k=4),
                               {"name": "ring", "preset": "torus", "at": R([x+w*.24, h*.48, z-.075]), "major": .075, "minor": .02, "axis": "z", "color": IRON, "blend": 0}])
    return wood, iron
def window_fixed(n, a, z, x, y, w, h, sur=WD_D, shut=True):
    """Window in a face: (cut, wood, iron bars)."""
    cut = turn(n+"_cut", a, [B("o", x-w/2, x+w/2, y, y+h, z-.2, z+.2, "#4a3b2e")], mode="sub")
    wood = turn(n, a, [grp("frame", [B("f", x-w/2-.09, x+w/2+.09, y-.02, y+h+.09, z-.06, z+.05, sur), B("h", x-w/2, x+w/2, y+.04, y+h, z-1, z+1, sur, mode="sub")]),
                       B("sill", x-w/2-.15, x+w/2+.15, y-.09, y+.03, z-.08, z+.12, sur, round=.15), B("lintel", x-w/2-.16, x+w/2+.16, y+h+.07, y+h+.18, z-.06, z+.09, sur, round=.15),
                       *([B("shutter", x-w/2-.01, x+w/2+.01, y, y+h+.01, z-.21, z-.14, WD)] if shut else [])])
    iron = turn(n+"_bars", a, [box("v", R([x, y+h/2, z-.06]), [.035, r4(h), .035], IRON, repeat=lin(3, 1, 1, r4(w/4), 0, 0)), B("hb", x-w/2, x+w/2, y+h*.48, y+h*.48+.035, z-.075, z-.045, IRON)])
    return cut, wood, iron

# ================================================================ celtic lookout
@design("celtic/architecture/buildings/tower_stone_gallery")
def tower_stone_gallery():
    rng = random.Random(7); H = 5.2; b0, b1 = 2.0, 1.45
    half = lambda y: b0-(b0-b1)*y/H
    core = [B("core", -b0, b0, 0, H, -b0, b0, "#6f6b60")]
    a = math.degrees(math.atan2(b0-b1, H)); ar = math.radians(a)
    tilt = lambda nm: box(nm, R([(b0+b1)/2-.12+1.0*math.cos(ar), H/2+1.0*math.sin(ar), 0]), [2.0, H+2, 6], "#6f6b60", rotate=[0, 0, r4(a)], mode="sub")
    core += [grp("bx", [tilt("t")], mirror="x", mode="sub"), grp("bz", [turn("q", -90, [tilt("t")])], mirror="z", mode="sub")]
    stones = [grp("core_g", core)]
    n = 13; rh = H/n
    for j in range(n):
        y = j*rh; h = half(y+rh/2)
        for q, (ang, sh) in enumerate(((0, .24 if j % 2 else -.02), (90, -.02 if j % 2 else .24))):
            x = -h+sh; row = []
            hh = h-sh; i = 0; x = -hh
            while x < hh-.02:
                e = min(hh, x+rng.uniform(.7, 1.25))
                if hh-e < .3: e = hh
                row.append(B(f"s{i}", x+.012, e-.012, y+.012, y+rh-.012+rng.uniform(-.015, .012), h-.3+rng.uniform(-.02, .025), h+rng.uniform(-.02, .03), rng.choice(TONE["g"]), round=.22)); x = e; i += 1
            stones.append(grp(f"c{j}_{q}", [turn("t", ang, row)], mirror="z" if ang == 0 else "x"))
    fz = half(.7)
    stones += [B("door_cut", -.55, .55, .0, 1.75, fz-.55, 3, "#4a463c", mode="sub")]
    for y in (2.45, 3.95):
        stones.append(grp(f"win{y}", [B("o", -.13, .13, y, y+.62, half(y)-.4, 3, "#2e2a22")], mode="sub"))
        stones.append(turn(f"wins{y}", 90, [B("o", -.13, .13, y, y+.62, half(y)-.4, 3, "#2e2a22", mode="sub")], mode="sub") if False else grp(f"wx{y}", [B("o", half(y)-.4, 3, y, y+.62, -.13, .13, "#2e2a22")], mirror="x", mode="sub"))
        stones += [B(f"lin{y}", -.3, .3, y+.62, y+.78, half(y+.7)-.22, half(y+.7)+.045, SGL, round=.2), B(f"sill{y}", -.24, .24, y-.12, y, half(y)-.2, half(y)+.05, SGL, round=.2)]
    stones += [B("lintel", -.82, .82, 1.75, 2.02, half(1.8)-.3, fz+.07, SGL, round=.18), grp("jambs", [B("j", .55, .74, 0, 1.75, fz-.3, fz+.05, SGL, round=.15)], mirror="x"),
               B("step", -.8, .8, 0, .14, fz-.1, fz+.55, SGD, round=.25)]
    wood = [planks("door", -.56, .56, .1, 1.77, fz-.22, .1, k=5), B("bar", -.5, .5, .55, .67, fz-.18, fz-.14, WD_D), B("bar2", -.5, .5, 1.3, 1.42, fz-.18, fz-.14, WD_D)]
    g = 1.9; y0 = H+.14
    W2, W3, W4 = "#8a6a48", "#5d452f", "#9c7e58"
    wood += [B("deck", -g, g, H, y0, -g, g, W3), grp("joist_x", [B("j", -g-.08, g+.08, H-.22, H+.02, .7, .86, W3)], mirror="z"),
             grp("joist_z", [B("j", .7, .86, H-.2, H+.02, -g-.08, g+.08, W3)], mirror="x")]
    for q in range(4):
        wood.append(turn(f"side{q}", 90*q, [grp("struts", [rod("s", (0, H-.75, half(H-.75)-.06), (0, H, g-.04), .075, W3)], repeat=lin(5, 1, 1, .72, 0, 0)),
                                            planks("parapet", -g, g, y0, y0+.92, g-.05, .09, W2, k=14), B("cap", -g-.05, g+.05, y0+.9, y0+1.02, g-.13, g+.04, W4),
                                            B("skirt", -g-.02, g+.02, H-.02, H+.18, g-.03, g+.04, W3),
                                            B("mid", -.075, .075, y0, y0+2.02, g-.17, g-.02, W3)]))
    top = y0+2.0
    wood += [grp("posts", [B("p", g-.19, g-.02, y0, top, g-.19, g-.02, W3, round=.15)], mirror="xz"),
             grp("plate_z", [B("p", -g-.06, g+.06, top-.08, top+.1, g-.19, g-.01, W3)], mirror="z"), grp("plate_x", [B("p", g-.19, g-.01, top-.08, top+.1, -g-.06, g+.06, W3)], mirror="x")]
    E, RH = 2.4, 1.65; ye = top-.02
    s = math.hypot(E, RH); pit = math.degrees(math.atan2(RH, E)); m = 7; st = s/m
    def shingle():
        kids = [B("deck", -E, E, -.05, .03, 0, s, "#6d6150")]
        for i in range(m):
            z = (i+.5)*st
            kids.append(box(f"row{i}", R([0, .06, z+.02]), R([2*E, .06, st+.06]), ["#8d8170", "#7f7363", "#978a77"][i % 3], rotate=[-3.5, 0, 0]))
            kids.append(box(f"joint{i}", R([(.09 if i % 2 else -.06), .09, z+.03]), R([.018, .12, st*.95]), "#4f4639", mode="sub", repeat=lin(round(2*E/.27), 1, 1, .27, 0, 0)))
        kids.append(B("clip", -E, E, -1, 1, 0, s+.03, "#6d6150", mode="intersect"))
        return grp("tilt", kids, at=[0, RH, 0], rotate=[r4(pit), 0, 0])
    roof = []
    for q in range(4):
        roof.append(turn(f"rs{q}", 90*q, [grp("sl", [grp("s", [shingle()]), box("hip_clip", [0, 0, r4(24/math.sqrt(2))], [24, 40, 24], "#6d6150", rotate=[0, 45, 0], mode="intersect")], at=[0, r4(ye), 0])]))
    roof += [grp("hips", [rod("h", (0, ye+RH+.08, 0), (E-.02, ye+.07, E-.02), .085, "#655a49")], mirror="xz"), ball("knob", [0, r4(ye+RH+.14), 0], .26, "#655a49")]
    moss = []
    rn = random.Random(2)
    for i in range(14):
        q = i % 4; u = rn.uniform(-b0+.1, b0-.1); y = rn.choice([.08, .1, .2, .45]) if i < 10 else rn.uniform(.5, 2.0)
        if q == 0 and abs(u) < .95: u = math.copysign(1.2+abs(u)*.5, u or 1)
        p = half(y)+.0; x, z = [(u, p), (p, u), (u, -p), (-p, u)][q]
        moss.append(ball(f"m{i}", R([x, y, z]), R([rn.uniform(.28, .6) if q % 2 == 0 else .14, rn.uniform(.1, .22), .14 if q % 2 == 0 else rn.uniform(.28, .6)]), rn.choice(["#6f7a3f", "#5f6b38", "#7f8a4e"])))
    about = ("Mass: a square dry stone tower battered to 2.9 m, laid in courses of separate stones with alternating corners, low plank door under a stone lintel with a step, slit windows. On top a jettied plank gallery on struts and joists with a boarded parapet, posts and a hipped shingle roof. Moss at the foot.")
    return about, tags("tower", ["lookout tower", "watchtower", "stone tower", "guard tower", "signal tower"], "ground",
                       {"Stone": M("stone", condition=["weathered", "mossy"]), "Wood": OAK, "Wood_door": OAK, "Shingle": M("lumber"), "Moss": M("moss")}, setting=["castle", "town", "forest"], style=["rustic"],
                       parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-.56, 0, fz-.22]), "axis": [0, 1, 0]}}), \
        [L("Stone", stones, .93), L("Wood", wood[3:], .82), L("Wood_door", wood[:3], .8), L("Shingle", roof, .9), L("Moss", moss, 1.0)]

def field(n, x0, x1, y0, y1, z, d, rng, mirror=None):
    """Field stones of uneven width and height in wavy rows, ends flush."""
    rows = 3; rh = (y1-y0)/rows; out = []
    tops = [y0]; x_n = 5
    for j in range(rows):
        x = x0; i = 0; lo = y0+j*rh
        while x < x1-.02:
            w = rng.uniform(.4, .85); e = min(x1, x+w)
            if x1-e < .22: e = x1
            up = 0 if j == rows-1 else rng.uniform(-.055, .055); dn = 0 if j == 0 else rng.uniform(-.055, .055)
            out.append(box(f"{n}{j}_{i}", R([(x+e)/2, lo+rh/2+(up+dn)/2, z+rng.uniform(-.03, .03)]), R([e-x-.012, rh+up-dn-.012, d]), rng.choice(["#a49a86", "#928772", "#b0a692", "#857d6d", "#9c8f78"]),
                           round=r4(rng.uniform(.3, .5)), rotate=[0, 0, r4(rng.uniform(-3.5, 3.5))])); x = e; i += 1
    out.append(B("cut", x0, x1, y0-.1, y1+.02, z-d, z+d, "#857d6d", mode="intersect"))
    return grp(n, out, mirror=mirror) if mirror else grp(n, out)

# ================================================================ terraces
@la("farming/terraces_andean")
def terraces_andean():
    rng = random.Random(5); X = 2.4
    tiers = [(0, .86, 1.7), (.86, 1.72, .55), (1.72, 2.58, -.6)]; zb = -1.8
    core, faces, soil, grass = [], [], [], []
    for i, (y0, y1, zf) in enumerate(tiers):
        core.append(B(f"core{i}", -X+.04, X-.04, y0, y1-.08, zb+.04, zf-.2, "#7d7566"))
        faces.append(field(f"front{i}", -X, X, y0, y1, zf-.18, .36, rng))
        for sx in (-1, 1):
            faces.append(grp(f"end{i}_{sx}", [turn("t", 90*sx, [field("e", *((-(zf-.36), -zb) if sx > 0 else (zb, zf-.36)), y0, y1, X-.17, .34, rng)])]))
        faces.append(field(f"back{i}", -X, X, y0, y1, zb+.16, .32, rng))
        back = zb+.3 if i == 2 else tiers[i+1][2]-.36
        soil.append(B(f"soil{i}", -X+.3, X-.3, y1-.14, y1-.02, back-.05, zf-.3, "#6b5239"))
        grass.append(B(f"turf{i}", -X+.28, X-.28, y1-.05, y1+.035, back-.02, zf-.31, "#77843f", round=.3))
        rn = random.Random(20+i)
        for k in range(10):
            x = rn.uniform(-X+.4, X-.4); z = rn.uniform(back+.06, zf-.4)
            grass.append(ball(f"t{i}_{k}", R([x, y1+.02, z]), R([rn.uniform(.12, .3), rn.uniform(.08, .14), rn.uniform(.12, .3)]), rn.choice(["#87944a", "#6d7a38", "#96a055"])))
    about = ("Mass: three stepped retaining walls of fitted field stones, each with a bed of soil and turf on top, earth core behind. Ends and back are stone faced, ends flat and square, so copies 4.8 m apart continue every course.")
    return about, tags("terrace", ["andean terraces", "farming terraces", "stepped garden", "retaining wall", "inca terraces"], "ground",
                       {"Stone": M("granite", condition=["weathered"]), "Soil": M("soil"), "Grass": M("grass")}, setting=["farm", "ruins"]), \
        [L("Stone", core+faces, .93), L("Soil", soil, 1.0), L("Grass", grass, .98)]

# ================================================================ inca fountain
@la("garden/fountain_inca")
def fountain_inca():
    rng = random.Random(4)
    def row(n, xs, y0, y1, z0, z1, rd=.26):
        return grp(n, [B(f"b{i}", a+.008, b-.008, y0+.008, y1-.008, z0+rng.uniform(-.015, .015), z1+rng.uniform(-.025, .025), rng.choice(TONE["g"]), round=rd) for i, (a, b) in enumerate(zip(xs, xs[1:]))])
    s = [B("base_core", -1.4, 1.4, 0, .4, -.9, .2, "#77746a"),
         row("bk0", [-1.5, -.98, -.42, .2, .75, 1.5], 0, .44, -1.0, -.45), row("bk1", [-1.5, -.9, -.35, .35, .95, 1.5], .44, .9, -1.0, -.42),
         row("bk2", [-1.5, -1.0, -.45, .0, .45, 1.0, 1.5], .9, 1.36, -1.0, -.45), row("bk3", [-1.15, -.62, -.0, .62, 1.15], 1.36, 1.82, -1.0, -.45),
         row("bk4", [-.62, -.05, .62], 1.82, 2.24, -1.0, -.47),
         grp("sides", [B("w0a", .98, 1.5, .0, .42, -.45, .15, SG, round=.26), B("w0b", 1.0, 1.5, 0, .42, .16, .72, "#928d80", round=.26), B("w0c", .98, 1.5, 0, .42, .73, 1.25, "#a8a294", round=.26),
                       B("w1a", 1.0, 1.48, .43, .86, -.45, .12, "#89847a", round=.26), B("w1b", 1.0, 1.48, .43, .8, .13, .7, SG, round=.26), B("w1c", 1.0, 1.48, .43, .72, .71, 1.22, "#928d80", round=.26),
                       B("w2", 1.04, 1.48, .86, 1.2, -.45, .05, "#a8a294", round=.26)], mirror="x"),
         row("front0", [-1.0, -.36, .36, 1.0], 0, .36, .75, 1.22), grp("lips", [B("l", .34, 1.0, .36, .72, .78, 1.2, SG, round=.24)], mirror="x"),
         B("lip_low", -.34, .34, .36, .56, .8, 1.2, "#928d80", round=.2), B("notch", -.16, .16, .47, .8, .7, 1.4, "#5a564c", mode="sub"),
         B("floor", -1.02, 1.02, .2, .36, -.5, .8, SGD),
         grp("spout", [B("body", -.17, .17, 1.42, 1.66, -.5, -.14, SGL, round=.2), B("trough", -.09, .09, 1.54, 1.75, -.55, 0, "#4f4b43", mode="sub"), B("lipb", -.2, .2, 1.36, 1.46, -.48, -.3, SGD, round=.2)]),
                  grp("apron", [B("a", -.45, .45, 0, .12, 1.18, 1.58, SGD, round=.3), B("h", -.3, .3, .06, .3, 1.24, 1.5, "#66625a", mode="sub")])]
    rn = random.Random(8)
    moss = [ball(f"m{i}", R([x, y, z]), R([rn.uniform(.18, .36), .08, rn.uniform(.14, .26)]), rn.choice(["#6f7a3f", "#5f6b38"])) for i, (x, y, z) in enumerate([(-.55, .03, 1.26), (-1.45, .03, 1.1), (1.3, .03, 1.27), (1.5, .04, .1), (-.3, .1, 1.45), (-1.5, .04, -.3)])]
    about = ("Mass: an Inca spring fountain of big pillow-faced blocks: a stepped back wall highest in the middle, stepped side walls round a stone basin, a carved trough spout high in the back wall, a notched lip letting the water fall to a shallow apron. Empty: water sockets.")
    return about, tags("fountain", ["inca fountain", "stone fountain", "ritual bath", "spring fountain", "water basin"], "ground",
                       {"Stone": M("granite", condition=["weathered", "mossy"]), "Moss": M("moss")}, setting=["ruins", "garden"],
                       sockets={"spout": {"for": "water", "at": [0, 1.56, -.02], "dir": [0, -.3, 1], "size": .14}, "basin": {"for": "water", "at": [0, .54, .15], "size": 1.7},
                                "overflow": {"for": "water", "at": [0, .55, 1.19], "dir": [0, -1, .3], "size": .4}}), \
        [L("Stone", s, .9), L("Moss", moss, 1.0)]

# ================================================================ bell tower
@la("buildings/tower_bell_domed")
def tower_bell_domed():
    rng = random.Random(9); a, b = 1.35, 1.18; Y1, Y2 = 3.55, 6.15
    plaster = [B("shaft", -a, a, 0, Y1, -a, a, CREAM), B("belfry", -b, b, Y1, Y2, -b, b, "#d9c9a8")]
    stone, wood, iron = [], [footing(a, a, .55, rng, rows=2)], []
    wood = []
    stone.append(footing(a, a, .55, rng, rows=2))
    stone.append(grp("quoins", [B("q", a-.3, a+.04, .55, .86, a-.3, a+.04, SS, round=.1, repeat=lin(1, 9, 1, 0, .33, 0)) if False else
                                grp("qs", [B("q1", a-.34, a+.045, -.155, .155, a-.2, a+.045, SS, round=.1), B("q2", a-.2, a+.04, .175, .485, a-.34, a+.04, SSL, round=.1)], at=[0, 1.23, 0], repeat=lin(1, 4, 1, 0, .66, 0))], mirror="xz"))
    for y, h, ov, c in ((Y1-.2, .16, .14, SSD), (Y1-.04, .2, .24, SSL), (Y2-.1, .14, .1, SSD), (Y2+.04, .2, .22, SSL)):
        k = b if y > 4 else a
        stone.append(B(f"corn{y}", -k-ov, k+ov, y, y+h, -k-ov, k+ov, c, round=.08))
    stone.append(B("sill_band", -b-.09, b+.09, Y1+.16, Y1+.4, -b-.09, b+.09, SS, round=.08))
    sp, r, y0 = 5.05, .48, Y1+.4
    cut = lambda n: grp(n, [ahole(0, y0, r, sp, 0, 5, "#7a6a55"), turn("t", 90, [B("o", -r, r, y0, sp, -2.5, 2.5, "#7a6a55"), cyl("t", [0, sp, 0], r, 5, "#7a6a55", axis="z")])], mode="add") 
    def holes(c): return [ahole(0, y0, r, sp, 0, 5, c, "hz"), turn("hx", 90, [ahole(0, y0, r, sp, 0, 5, c)], mode="sub")]
    plaster += holes("#8a7458") + [B("hollow", -.85, .85, y0, sp+.62, -.85, .85, "#8a7458", mode="sub")]
    for q in range(4):
        stone.append(turn(f"face{q}", 90*q, [aring("ring", 0, sp, r, .17, b+.02, .16, SSL, SSJ, 7),
                                             grp("jambs", [B("j", r, r+.15, y0, sp-.08, b-.1, b+.09, SS), B("imp", r-.04, r+.2, sp-.1, sp+.02, b-.12, b+.13, SSL, round=.1),
                                                           B("pil", b-.24, b+.07, y0, Y2-.05, b-.24, b+.07, SS, round=.06)], mirror="x")]))
    stone.append(grp("finials", [grp("f", [B("ped", -.13, .13, 0, .22, -.13, .13, SS, round=.1), lathe("urn", [0, .42, 0], [[.06, -.22], [.13, -.1], [.11, .0], [.05, .1], [.08, .16], [0, .3]], SSL)], at=[b+.04, Y2+.22, b+.04])], mirror="xz"))
    stone += [octa("drum_base", 1.1, Y2+.22, Y2+.42, SSD), octa("drum", .98, Y2+.4, Y2+.82, SS), octa("drum_cap", 1.08, Y2+.8, Y2+.94, SSL)]
    for q in range(8):
        stone.append(turn(f"dp{q}", 45*q, [B("panel", -.24, .24, Y2+.5, Y2+.72, .94, 1.2, SSD, mode="add") if False else B("panel", -.26, .26, Y2+.48, Y2+.74, .95, 1.01, SSD)]))
    dy = Y2+.92; Rd = 1.0; DH = 1.05
    prof = [[r4(Rd*math.cos(t)), r4(DH*math.sin(t))] for t in [i*math.pi/2/11 for i in range(11)]]+[[.16, r4(DH)]]
    tile = [lathe("dome", [0, r4(dy), 0], prof, TC)]
    def rib(n, ang, Rr, Hh, th, c, y):
        pts = [(Rr*math.cos(t), Hh*math.sin(t)) for t in [i*math.pi/2/6 for i in range(7)]]
        return turn(n, ang, [rod(f"s{i}", (pts[i][0], y+pts[i][1], 0), (pts[i+1][0], y+pts[i+1][1], 0), th, c, round=.6) for i in range(6)])
    for i in range(8):
        tile.append(rib(f"rib{i}", 45*i+22.5, Rd+.0, DH, .065, TC_L, dy))
    tile.append(B("rows", -2, 2, dy+.14, dy+.175, -2, 2, TC_D, mode="seam", blend=.022, repeat=lin(1, 5, 1, 0, .18, 0)) if False else box("rows", [0, r4(dy+.5), 0], [3, .006, 3], TC_D, mode="seam", blend=.022, repeat=lin(1, 5, 1, 0, .17, 0)))
    ly = dy+DH
    stone += [cyl("lant_base", [0, r4(ly+.02), 0], .3, .16, SSL, round=.1), cyl("lant", [0, r4(ly+.3), 0], .2, .46, SS),
              grp("lholes", [box("h", [0, r4(ly+.3), 0], [.11, .28, .6], SSJ), box("h2", [0, r4(ly+.3), 0], [.6, .28, .11], SSJ)], mode="sub"),
              cyl("lant_cap", [0, r4(ly+.56), 0], .27, .09, SSL, round=.2)]
    tile.append(lathe("cupola", [0, r4(ly+.6), 0], [[.23, 0], [.21, .1], [.14, .2], [.05, .25], [0, .27]], TC_L))
    iron += [rod("stem", (0, ly+.8, 0), (0, ly+1.45, 0), .03, IRON), B("arm", -.18, .18, ly+1.17, ly+1.23, -.028, .028, IRON), ball("orb", [0, r4(ly+.9), 0], .13, IRON)]
    # windows and door in the shaft
    plaster += [B("win_f", -.17, .17, 2.05, 2.65, a-.22, a+.3, "#5a4a39", mode="sub"), grp("win_s", [B("w", a-.22, a+.3, 2.05, 2.65, -.17, .17, "#5a4a39")], mirror="x", mode="sub")]
    for q in (0, 1, 3):
        stone.append(turn(f"wf{q}", 90*q, [grp("frame", [B("f", -.27, .27, 1.95, 2.75, a-.08, a+.05, SS), B("h", -.17, .17, 2.05, 2.65, 0, 3, SSJ, mode="sub")]),
                                           B("wsill", -.33, .33, 1.9, 2.0, a-.05, a+.11, SSL, round=.1), B("wl", -.33, .33, 2.75, 2.85, a-.05, a+.09, SSL, round=.1)]))
        wood.append(turn(f"wb{q}", 90*q, [B("shut", -.18, .18, 2.04, 2.66, a-.2, a-.13, WD_D), B("mull", -.025, .025, 2.05, 2.65, a-.15, a-.1, WD)]))
    bell = [lathe("bell", [0, 4.55, 0], [[0, -.01], [.34, .0], [.33, .05], [.25, .14], [.2, .3], [.18, .45], [.12, .53], [0, .57]], "#8a6d3a"),
            lathe("mouth", [0, 4.53, 0], [[.28, -.02], [.2, .15], [0, .3]], "#5c4826", mode="sub"), cyl("crown", [0, 5.13, 0], .09, .14, "#8a6d3a")]
    yoke = [B("yoke", -.92, .92, 5.16, 5.34, -.09, .09, WD_D, round=.1)]
    return ("Mass: a square two-stage tower: plastered shaft on a stone footing with quoins and small framed windows, moulded cornice, an open belfry with an arch on every face and corner pilasters, a bronze bell on a timber yoke, four urn finials, an octagonal drum, a ribbed tiled dome, a little stone lantern with a tiled cap and an iron cross.",
            tags("tower", ["bell tower", "church tower", "campanile", "belfry", "mission bell tower"], "ground",
                 {"Plaster": H_(PLAS), "Stone": H_(SAND), "Tile": H_(TILE), "Metal": IRN, "Bronze_bell": M("bronze", hollow=True), "Wood_bell": OAK, "Wood": OAK}, setting=["town"], style=["ornate"],
                 parts={"bell": {"layers": ["Bronze_bell", "Wood_bell"], "joint": "hinge", "pivot": [0, 5.25, 0], "axis": [1, 0, 0]}}),
            [L("Plaster", plaster, .9), L("Stone", stone, .86), L("Tile", tile, .75), L("Metal", iron, .5, 1), L("Bronze_bell", bell, .35, 1), L("Wood_bell", yoke, .8), L("Wood", wood, .8)])

# ================================================================ tiled arcade
@la("buildings/arcade_tiled")
def arcade_tiled():
    rng = random.Random(11); X = 3.0; T = .45; zf = 1.15; r, sp, H = .74, 2.15, 3.3
    stone = [B("front", -X, X, 0, H, zf-T, zf, SS), B("back", -X, X, 0, H, -zf, -zf+.35, "#a8906f"), grp("ends", [B("e", X-.24, X, 0, H, -zf+.1, zf-.1, SS)], mirror="x")]
    for i, x in enumerate((-2, 0, 2)):
        stone.append(ahole(x, -.2, r, sp, zf-T/2, .9, SSD, f"a{i}"))
        stone.append(ahole(x, -.2, r, sp, -zf+.35, .24, "#8f7a5e", f"blind{i}"))
    stone.append(grp("end_arch", [B("o", -3.6, 3.6, -.2, 2.1, -.55, .55, SSD), cyl("t", [0, 2.1, 0], .55, 7.2, SSD, axis="x")], mode="sub"))
    stone += [aring(f"ring{i}", x, sp, r, .19, zf, .12, SSL, SSJ, 9) for i, x in enumerate((-2, 0, 2))]
    pier = [B("plinth", -.34, .34, .12, .36, zf-T-.09, zf+.12, SSD, round=.08), B("base", -.29, .29, .34, .46, zf-T-.05, zf+.08, SSL, round=.15),
            B("shaft", -.2, .2, .46, sp-.12, zf-.02, zf+.06, SSL, round=.04), B("impost", -.34, .34, sp-.13, sp+.04, zf-T-.09, zf+.12, SSL, round=.1),
            B("pil", -.14, .14, sp+.04, H-.02, zf-.03, zf+.07, SS, round=.04)]
    stone.append(grp("piers", [grp("p", pier, at=[x, 0, 0]) for x in (-3, -1, 1, 3)]+[B("clip", -X, X, -1, 5, -3, 3, SS, mode="intersect")]))
    stone += [B("architrave", -X, X, H-.12, H, zf-T-.06, zf+.1, SSD), B("cornice", -X, X, H, H+.16, zf-T-.1, zf+.18, SSL, round=.06), B("back_cornice", -X, X, H, H+.16, -zf-.12, -zf+.45, SSL, round=.06)]
    rf, ye, ap = gable_roof(2*X, zf, H+.14, .95, .34)
    gab = gable_body("gables", X, zf, ye, ap, zf+.34, "#c2b08d")
    gab["children"].append(B("low", -4, 4, -1, H+.1, -3, 3, SS, mode="sub"))
    gab["children"].append(B("void", -X+.24, X-.24, H, 6, -3, 3, SSD, mode="sub"))
    stone.append(gab)
    bases = [B("floor", -X, X, 0, .14, -zf-.14, zf+.2, SGL), B("fj", -.012, .012, .1, .2, -2, 2, SGJ, mode="seam", blend=.022, repeat=lin(9, 1, 1, .66, 0, 0)), B("fj2", -4, 4, .1, .2, -.012, .012, SGJ, mode="seam", blend=.022, repeat=lin(1, 1, 3, 0, 0, .66))]
    stone += [B("joints", -4, 4, .72, .735, -2, 2, SSJ, mode="seam", blend=.018, repeat=lin(1, 1, 1, 0, 0, 0)) if False else box("joints", [0, 1.6, 0], [8, .006, 4], SSJ, mode="seam", blend=.018, repeat=lin(1, 4, 1, 0, .42, 0))]
    return ("Mass: an arcade walk: a floor of flags, a front wall of three round arches on piers with pilaster strips, imposts, voussoir rings and keystones, a back wall with blind arches, a transverse arch at each end, cornice and a two-slope tiled roof with stone gables. Both ends are cut flat through half a pier, so copies 6 m apart continue the arcade.",
            tags("arcade", ["colonnade", "portico", "cloister walk", "arched walkway", "loggia"], "ground", {"Stone": H_(SAND), "Flags": M("limestone"), "Tile": H_(TILE)}, setting=["town", "home"]),
            [L("Stone", stone, .86), L("Flags", bases, .9), L("Tile", [rf], .75)])

# ================================================================ eight-sided chapel
@la("buildings/chapel_octagonal")
def chapel_octagonal():
    A = 2.5; H = 3.5; s = 2*A*math.tan(math.pi/8); c45 = math.cos(math.pi/8)
    plaster = [octa("walls", A, 0, H, CREAM), octa("drum", 1.95, H, H+1.55, CREAM)]
    stone = [octa("foot", A+.12, 0, .34, SSD), octa("foot2", A+.06, .34, .46, SSL), octa("arch", A+.07, H-.34, H-.18, SS), octa("cor", A+.17, H-.18, H+.02, SSL), octa("cor2", A+.05, H, H+.12, SSD),
             octa("drum_foot", 2.02, H+.1, H+.3, SS), octa("drum_cor", 2.04, H+1.38, H+1.5, SS), octa("drum_cor2", 2.14, H+1.48, H+1.66, SSL)]
    pil = [B("p", -.17, .17, .4, H-.3, -.1, .14, SS), B("pb", -.22, .22, .4, .62, -.1, .18, SSL, round=.1), B("pc", -.23, .23, H-.52, H-.34, -.1, .19, SSL, round=.15)]
    for q in range(8):
        stone.append(turn(f"c{q}", 45*q+22.5, [grp("p", pil, at=[0, 0, r4(A/c45-.06)]), B("dp", -.11, .11, H+.25, H+1.42, 1.95/c45-.13, 1.95/c45+.05, SS, round=.1),
                                              lathe("fin", [0, r4(H+.3), r4(A/c45-.12)], [[.1, -.2], [.13, -.06], [.07, .04], [.11, .12], [0, .34]], SSL)]))
    wood, iron = [], []
    fz = A
    plaster.append(ahole(0, -.1, .62, 1.75, fz, .6, "#6b5a46", "door_cut")); stone.append(ahole(0, -.1, .62, 1.75, fz, .9, "#6b5a46", "door_cut_s"))
    stone += [aring("door_ring", 0, 1.75, .62, .19, fz+.03, .18, SSL, SSJ, 9), aring("hood", 0, 1.75, .92, .09, fz+.02, .14, SS, SSJ, 3),
              grp("jambs", [B("j", .62, .81, 0, 1.75, fz-.12, fz+.12, SS), B("imp", .57, .97, 1.66, 1.8, fz-.12, fz+.16, SSL, round=.1), B("base", .58, .85, 0, .2, fz-.1, fz+.17, SSD, round=.1)], mirror="x"),
              B("step", -.95, .95, 0, .14, fz, fz+.5, SSL, round=.1)]
    wood.append(planks("door", -.63, .63, .02, 1.75, fz-.2, .1, k=6, arch=True)); wood.append(B("mid", -.035, .035, .02, 2.36, fz-.17, fz-.12, WD_D))
    wood.append(B("rail", -.6, .6, .5, .6, fz-.17, fz-.12, WD_D, repeat=lin(1, 2, 1, 0, 1.0, 0)) if False else grp("rails", [B("r", -.6, .6, 0, .1, fz-.17, fz-.125, WD_D)], at=[0, 1.0, 0], repeat=lin(1, 2, 1, 0, 1.0, 0)))
    iron.append(studs(-.55, .55, [.55, 1.55], fz-.12, k=6))
    for q, ang in enumerate((90, -90, 45, -45, 180)):
        cut, w, ir = window_fixed(f"w{q}", ang, A, 0, 1.55, .46, .7, SS)
        plaster.append(cut); stone.append(w); iron.append(ir)
    for q in range(8):
        plaster.append(turn(f"oc{q}", 45*q, [cyl("o", [0, H+.88, 1.95], .25, .4, "#4a3b2e", axis="z")], mode="sub"))
        stone.append(turn(f"or{q}", 45*q, [grp("r", [cyl("o", [0, H+.88, 1.95], .36, .14, SSL, axis="z"), cyl("i", [0, H+.88, 1.95], .25, .5, SSJ, axis="z", mode="sub")]), B("bar", -.025, .025, H+.62, H+1.14, 1.84, 1.9, SSD), B("bar2", -.26, .26, H+.855, H+.9, 1.84, 1.9, SSD)]))
    dy = H+1.64; Rd, DH = 1.95, 1.6
    prof = [[r4(Rd*math.cos(t)), r4(DH*math.sin(t))] for t in [i*math.pi/2/13 for i in range(13)]]+[[.3, r4(DH)]]
    tile = [lathe("dome", [0, r4(dy), 0], prof, TC_D)]
    pts = [(Rd*math.cos(t), DH*math.sin(t)) for t in [i*math.pi/2/6 for i in range(7)]]
    tile += [box(f"groove{i}", [0, r4(dy+DH/2+.06), 0], [.045, r4(DH+.1), 4.4], TC_D, rotate=[0, r4(180*i/20+4.5), 0], mode="seam", blend=.05, chamfer=True) for i in range(20)]
    for i in range(8):
        tile.append(turn(f"rib{i}", 45*i+22.5, [rod(f"s{j}", (pts[j][0], dy+pts[j][1], 0), (pts[j+1][0], dy+pts[j+1][1], 0), .11, TC_L, round=.6) for j in range(6)]))
    tile.append(box("rows", [0, r4(dy+.72), 0], [6, .006, 6], TC_D, mode="seam", blend=.03, repeat=lin(1, 6, 1, 0, .24, 0)))
    ly = dy+DH-.02
    stone += [octa("lb", .5, ly, ly+.18, SSL), octa("lw", .38, ly+.16, ly+.9, CREAM), octa("lc", .48, ly+.88, ly+1.02, SSL),
              grp("lholes", [turn(f"h{q}", 45*q, [ahole(0, ly+.3, .09, ly+.66, .38, .3, "#4a3b2e")], mode="sub") for q in range(8)], mode="sub") if False else turn("h0", 0, [ahole(0, ly+.3, .1, ly+.64, 0, 1.0, "#4a3b2e")], mode="sub")]
    stone += [turn(f"lh{q}", q, [ahole(0, ly+.3, .1, ly+.64, 0, 1.0, "#4a3b2e")], mode="sub") for q in (45, 90, 135)]
    tile.append(lathe("cupola", [0, r4(ly+1.0), 0], [[.43, 0], [.4, .16], [.28, .32], [.1, .4], [0, .42]], TC))
    iron += [rod("stem", (0, ly+1.35, 0), (0, ly+2.1, 0), .035, IRON), B("arm", -.2, .2, ly+1.8, ly+1.87, -.03, .03, IRON), ball("orb", [0, r4(ly+1.48), 0], .16, IRON)]
    return ("Mass: an octagonal plastered chapel on a stone plinth with a pilaster and urn finial at every corner, moulded cornice, an arched plank door under a double stone arch, small barred windows, a drum with round windows, a ribbed tiled dome, an eight-sided lantern with a tiled cap and an iron cross.",
            tags("chapel", ["octagonal chapel", "shrine", "church", "baptistery", "domed chapel"], "ground", {"Plaster": H_(PLAS), "Stone": H_(SAND), "Tile": H_(TILE), "Wood": OAK, "Metal": IRN}, setting=["town", "shrine"]),
            [L("Plaster", plaster, .9), L("Stone", stone, .86), L("Tile", tile, .75), L("Wood", wood, .8), L("Metal", iron, .5, 1)])

# ================================================================ small adobe house
@la("buildings/house_adobe_small")
def house_adobe_small():
    rng = random.Random(13); hx, hz, HW = 2.3, 1.75, 2.7
    rf, ye, ap = gable_roof(2*hx+.6, hz, HW, 1.25, .42)
    plaster = [gable_body("walls", hx, hz, ye, ap, hz+.42, PINK)]
    foot = [footing(hx, hz, .56, rng)]
    wood, iron = [], []
    plaster.append(B("door_cut", -1.45, -.55, -.1, 2.05, hz-.24, hz+.3, "#7a4a38", mode="sub")); foot.append(B("door_cut", -1.45, -.55, -.1, 2.05, hz-.24, hz+.3, SSJ, mode="sub"))
    w, i = door_fixed("door", 0, hz, -1.0, .9, 2.05); wood.append(w); iron.append(i)
    wood += [grp("dframe", [B("j", .45, .57, 0, 2.1, hz-.06, hz+.06, WD_D)], at=[-1.0, 0, 0], mirror="x"), B("lintel", -1.72, -.28, 2.05, 2.23, hz-.08, hz+.1, WD_D, round=.1)]
    foot.append(B("step", -1.6, -.4, 0, .14, hz, hz+.5, SS, round=.2))
    for n, a, z, x, y in (("wf", 0, hz, .95, 1.15), ("ws", 90, hx, .25, 1.15), ("wl", -90, hx, -.2, 1.15), ("wb", 180, hz, 0, 1.15)):
        cut, wd, ir = window_fixed(n, a, z, x, y, .62, .7); plaster.append(cut); wood.append(wd); iron.append(ir)
    plaster.append(grp("oculus", [cyl("o", [hx, HW+.3, 0], .19, .4, "#4a3b2e", axis="x")], mirror="x", mode="sub"))
    wood.append(grp("orings", [grp("r", [cyl("o", [hx, HW+.3, 0], .27, .1, WD_D, axis="x"), cyl("i", [hx, HW+.3, 0], .19, .4, WD_D, axis="x", mode="sub")]), B("bar", hx-.05, hx, HW+.12, HW+.48, -.025, .025, WD)], mirror="x"))
    bricks = []
    for k, (x, y, z, a, sc) in enumerate(((1.75, 2.2, hz, 0, .9), (-1.9, .95, hz, 0, .7), (-1.05, 1.0, hx, 90, 1.0), (.9, 2.2, hz, 180, 1.0))):
        cut, br = patch(x, y, z, a, sc, k); plaster.append(cut); bricks.append(br)
    plaster += [crack(0, hz, [(-.1, 2.3), (.08, 2.0), (.02, 1.75)]), crack(90, hx, [(1.0, 2.5), (1.15, 2.15), (1.05, 1.95)])]
    wood.append(grp("rafter_ends", [B("r", -.07, .07, ye-.02, ye+.12, hz-.1, hz+.3, WD_D)], repeat=lin(8, 1, 1, .6, 0, 0), mirror=None) if False else grp("purlins", [B("p", hx-.1, hx+.26, HW-.22, HW-.06, hz-.24, hz-.08, WD_D), B("p2", hx-.1, hx+.26, ap-.3, ap-.15, -.08, .08, WD_D)], mirror="xz"))
    return ("Mass: a small adobe house with pink plaster over a two-course stone footing and a two-slope roof of barrel tiles with a capped ridge. Plank door under a timber lintel with a step, barred windows with shutters, a round gable window, patches of broken plaster showing brick, cracks, purlin ends.",
            tags("house", ["adobe house", "cottage", "hut", "casita", "village house"], "ground", {"Plaster": H_(PLAS), "Brick": M("brick"), "Stone": H_(SAND), "Tile": H_(TILE), "Wood": OAK, "Metal": IRN}, setting=["town", "farm", "home"]),
            [L("Plaster", plaster, .93), L("Brick", bricks, .95), L("Stone", foot, .9), L("Tile", [rf], .75), L("Wood", wood, .8), L("Metal", iron, .5, 1)])

# ================================================================ hacienda gate
@la("gates/gate_hacienda")
def gate_hacienda():
    rng = random.Random(15); T = .5; r, sp = 1.05, 2.25; C = 1.75; X = 3.3; HW = 2.75; HC = 4.0
    plaster = [B("portal", -C, C, 0, HC, -.3, .3, CREAM), grp("wings", [B("w", C-.05, X, 0, HW, -T/2, T/2, "#ddceae")], mirror="x"), ahole(0, -.2, r, sp, 0, 2, "#b9a786")]
    stone = [aring("ring_f", 0, sp, r, .24, .25, .2, SSL, SSJ, 11), aring("ring_b", 0, sp, r, .24, -.25, .2, SSL, SSJ, 11, False),
             grp("jambs", [B("j", r, r+.24, .0, sp, -.36, .36, SS), B("base", r-.03, r+.3, 0, .38, -.4, .4, SSD, round=.08), B("imp", r-.06, r+.32, sp-.14, sp+.03, -.4, .4, SSL, round=.1),
                           B("jj", r-.2, r+.4, 1.0, 1.02, -.5, .5, SSJ, mode="seam", blend=.02, repeat=lin(1, 2, 1, 0, .6, 0)),
                           B("pil", C-.26, C+.02, 0, HC-.2, -.36, .36, SS, round=.05)], mirror="x"),
             grp("top_corn", [B("a", -C-.04, C+.04, HC-.28, HC-.16, -.37, .37, SSD), B("b", -C-.14, C+.14, HC-.16, HC, -.45, .45, SSL, round=.1)]),
             grp("lions", [turn("f", 0, [B("plate", -.13, .13, -.2, .2, .28, .37, SSD, round=.2), ball("head", [0, .02, .39], [.25, .27, .2], SS), ball("muzzle", [0, -.05, .48], [.12, .1, .1], SSL),
                                          ball("ear", [.09, .14, .4], .08, SS, mirror="x"), ball("eye", [.055, .06, .48], .045, SSJ, mirror="x")], at=[C-.38, 2.95, 0])], mirror="x"),
             grp("cop_wing", [B("c", C+.0, X, HW-.06, HW+.06, -.31, .31, SS)], mirror="x")]
    foot = grp("foot", [courses("f", C+.02, X, 0, .52, .26, T/2-.03, .22, "s", rng, (.28, .55), .3), courses("b", C+.02, X, 0, .52, .26, -T/2+.03, .22, "s", rng, (.28, .55), .3)], mirror="x")
    stone.append(foot)
    rf, ye, ap = gable_roof(2*C+.5, .3, HC, .48, .42, p=.23, n="cap_roof")
    plaster.append(grp("cap_fill", [B("f", -C, C, HC-.05, HC+.3, -.3, .3, CREAM), trap("t", .6, .14, HC+.28, ap-.02, 1, CREAM, mode="add") if False else B("t", -C, C, HC+.28, ap-.06, -.12, .12, CREAM)]))
    wing = gable_roof(X-C+.0, .25, HW+.04, .26, .16, p=.22, n="wing_roof")[0]
    tile = [rf, grp("wing_roofs", [grp("w", [wing], at=[(X+C)/2, 0, 0])], mirror="x")]
    bricks = []
    for k, (x, y, a, sc) in enumerate(((-2.75, 1.9, 0, .85), (2.3, 1.0, 0, .7), (-1.45, 3.4, 0, .5))):
        cut, br = patch(x, y, .3 if abs(x) < C else T/2, a, sc, k+3); plaster.append(cut); bricks.append(br)
    plaster += [crack(0, .3, [(1.0, 3.7), (1.2, 3.45), (1.15, 3.2)]), crack(0, .25, [(2.6, 2.65), (2.75, 2.3), (2.65, 2.05)])]
    def leaf(sx, ang):
        hx_ = sx*(r+.02); z = -.33
        kids = [planks("pl", 0 if sx < 0 else -r, r if sx < 0 else 0, .05, sp+r, z=0, t=.1, k=5),
                grp("shape", [cyl("round", [r if sx < 0 else -r, sp, 0], r, .3, WD, axis="z"), B("low", -2, 2, -1, sp, -.2, .2, WD)], mode="intersect"),
                B("rail", .06 if sx < 0 else -r+.04, r-.04 if sx < 0 else -.06, .45, .58, .04, .09, WD_D), B("rail2", .06 if sx < 0 else -r+.04, r-.04 if sx < 0 else -.06, 1.85, 1.98, .04, .09, WD_D)]
        xa, xb = (.1, r-.08) if sx < 0 else (-r+.08, -.1)
        iron = [studs(xa, xb, [.515, 1.915], .095, k=5), {"name": "ring", "preset": "torus", "at": R([(r-.22) if sx < 0 else -(r-.22), 1.2, .07]), "major": .08, "minor": .022, "axis": "z", "color": IRON, "blend": 0}]
        return grp("leaf", kids, at=R([hx_, 0, z]), rotate=[0, ang, 0]), grp("irons", iron, at=R([hx_, 0, z]), rotate=[0, ang, 0])
    wl, il = leaf(-1, 55); wr, ir = leaf(1, -20)
    return ("Mass: a hacienda entrance: a plastered portal with a round stone arch, jambs, imposts, corner pilasters and two lion heads under a cornice and a little tiled gable; lower wall wings with stone footing and tile copings ending flat at the sockets. Two plank leaves that swing inward.",
            tags("gate", ["hacienda gate", "courtyard gate", "arched gateway", "entrance gate", "mission gate"], "ground",
                 {"Plaster": H_(PLAS), "Brick": M("brick"), "Stone": SAND, "Tile": H_(TILE), "Wood_left": OAK, "Metal_left": IRN, "Wood_right": OAK, "Metal_right": IRN}, setting=["town", "home", "farm"], sockets=walls(X),
                 parts={"left": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": R([-r-.02, 0, -.33]), "axis": [0, 1, 0]},
                        "right": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": R([r+.02, 0, -.33]), "axis": [0, 1, 0]}}),
            [L("Plaster", plaster, .9), L("Brick", bricks, .95), L("Stone", stone, .86), L("Tile", tile, .75), L("Wood_left", [wl], .8), L("Metal_left", [il], .5, 1), L("Wood_right", [wr], .8), L("Metal_right", [ir], .5, 1)])

# ================================================================ barrel-vaulted hall
@la("buildings/hall_barrel_vault")
def hall_barrel_vault():
    X, Z = 2.6, 3.2; T = .42; H = 3.05
    stone = [grp("sides", [B("w", X-T, X, 0, H, -Z, Z, SS)], mirror="x")]
    for i, z in enumerate((-2.0, 0, 2.0)):
        stone.append(turn(f"sa{i}", 90, [ahole(-z, -.2, .7, 1.95, 0, 7, SSD)], mode="sub"))
    stone.append(grp("end_piers", [B("p", X-.62, X+.02, 0, H, Z-.56, Z, SS)], mirror="xz"))
    stone.append(grp("rings", [turn("t", 90, [aring(f"r{i}", -z, 1.95, .7, .19, X, .12, SSL, SSJ, 9) for i, z in enumerate((-2.0, 0, 2.0))])], mirror="x"))
    stone.append(grp("imposts", [grp("i", [B("im", X-T-.09, X+.11, 1.86, 2.02, -.33, .33, SSL, round=.1), B("base", X-T-.08, X+.1, .1, .42, -.36, .36, SSD, round=.08)], at=[0, 0, z]) for z in (-1.0, 1.0)]+
                               [grp("ie", [B("im", X-T-.09, X+.11, 1.86, 2.02, Z-.5, Z+.08, SSL, round=.1), B("base", X-.68, X+.1, .1, .42, Z-.62, Z+.09, SSD, round=.08)], mirror="z")], mirror="x"))
    stone.append(grp("cornice", [B("a", X-T-.08, X+.1, H-.14, H, -Z-.06, Z+.06, SSD), B("b", X-T-.1, X+.22, H, H+.2, -Z-.14, Z+.14, SSL, round=.06)], mirror="x"))
    ro = X+.02; ri = X-.4; yc = H+.16
    def arch(n, z0, z1, a, b, c): return grp(n, [cyl("o", [0, yc, (z0+z1)/2], a, z1-z0, c, axis="z"), cyl("i", [0, yc, (z0+z1)/2], b, z1-z0+.4, SSD, axis="z", mode="sub"), B("half", -4, 4, yc, 8, z0-.1, z1+.1, c, mode="intersect")])
    vault = [arch("shell", -Z, Z, ro-.04, ri+.12, "#c9bda2"), box("vj", [0, r4(yc), 0], [8, .006, .006], "#9d917a", mode="seam", blend=.001) if False else box("long", [0, r4(yc+1.5), 0], [8, .01, 8], "#a89c84", mode="seam", blend=.022, repeat=lin(1, 4, 1, 0, .34, 0))]
    for i, (z0, z1) in enumerate(((Z-.42, Z+.04), (-Z-.04, -Z+.42))):
        vault.append(arch(f"front{i}", z0, z1, ro+.14, ri, SSL))
        vault.append(grp(f"vj{i}", [box(f"j{k}", R([(ro-.15)*math.cos(math.radians(k*15)), yc+(ro-.15)*math.sin(math.radians(k*15)), (z0+z1)/2]), [.75, .024, .8], SSJ, rotate=[0, 0, k*15]) for k in range(1, 12)], mode="seam", blend=.026))
    vault.append(arch("front_lip", Z-.1, Z+.1, ro+.2, ro+.06, SS)); vault.append(arch("back_lip", -Z-.1, -Z+.1, ro+.2, ro+.06, SS))
    vault.append(arch("rib", -.16, .16, ri+.2, ri-.06, SS))
    floor = [B("floor", -X-.25, X+.25, 0, .14, -Z-.25, Z+.25, SGL), B("fj", -.012, .012, .1, .2, -4, 4, SGJ, mode="seam", blend=.024, repeat=lin(7, 1, 1, .76, 0, 0)), B("fj2", -4, 4, .1, .2, -.012, .012, SGJ, mode="seam", blend=.024, repeat=lin(1, 1, 9, 0, 0, .74))]
    stone.append(box("joints", [0, 1.35, 0], [8, .006, 8], SSJ, mode="seam", blend=.018, repeat=lin(1, 4, 1, 0, .5, 0)))
    return ("Mass: an open market hall: two side walls of three round arches on piers with bases, imposts and voussoir rings, moulded cornices, and a barrel vault running front to back with a voussoir arch ring at both ends and a rib inside. Flagged floor.",
            tags("hall", ["vaulted hall", "market hall", "barrel vault", "arcaded pavilion", "loggia"], "ground", {"Stone": H_(SAND), "Vault": H_(M("limestone")), "Flags": M("limestone")}, setting=["town"]),
            [L("Stone", stone, .86), L("Vault", vault, .9), L("Flags", floor, .9)])

# ================================================================ roofed fountain
@la("garden/fountain_roofed")
def fountain_roofed():
    P = 1.72; top = 2.85
    floor = [B("slab", -2.2, 2.2, 0, .16, -2.2, 2.2, SSL), B("fj", -.012, .012, .1, .22, -3, 3, SSJ, mode="seam", blend=.026, repeat=lin(5, 1, 1, .74, 0, 0)), B("fj2", -3, 3, .1, .22, -.012, .012, SSJ, mode="seam", blend=.026, repeat=lin(1, 1, 5, 0, 0, .74))]
    foot = [grp("feet", [B("f", P-.2, P+.2, .14, .5, P-.2, P+.2, SS, round=.15), B("f2", P-.16, P+.16, .48, .58, P-.16, P+.16, SSL, round=.2)], mirror="xz")]
    wood = [grp("posts", [B("p", P-.11, P+.11, .56, top, P-.11, P+.11, WD, round=.12), B("cap", P-.15, P+.15, top-.34, top-.24, P-.15, P+.15, WD_L, round=.2), B("collar", P-.14, P+.14, .62, .74, P-.14, P+.14, WD_D, round=.2)], mirror="xz")]
    for q in range(4):
        wood.append(turn(f"b{q}", 90*q, [B("beam", -P-.3, P+.3, top-.04, top+.2, P-.1, P+.1, WD_D, round=.08), grp("braces", [rod("br", (P-.02, top-.62, P), (P-.62, top, P), .065, WD), rod("br2", (P-.05, top-.42, P), (P-.3, top-.2, P), .035, WD_D)], mirror="x"),
                                        grp("tails", [B("t", -.06, .06, top+.14, top+.26, P, P+.5, WD_D)], repeat=lin(6, 1, 1, .66, 0, 0))]))
    wood.append(grp("ties", [B("t", -P, P, top+.02, top+.16, -.07, .07, WD_D), B("t2", -.07, .07, top+.02, top+.16, -P, P, WD_D), B("king", -.09, .09, top+.1, top+1.2, -.09, .09, WD)]))
    tile = [hip_roof(2.42, 2.42, 1.32, top+.2, p=.25)]
    stone = [octa("step", 1.18, .14, .26, SS), octa("wall", 1.06, .24, .66, SS), octa("rim", 1.14, .64, .78, SSL), octa("hollow", .88, .28, 1.2, SSD, mode="sub"),
             *[turn(f"pn{q}", 45*q, [B("p", -.3, .3, .34, .56, 1.04, 1.085, SSL, round=.1)]) for q in range(8)],
             lathe("ped", [0, .9, 0], [[.3, -.64], [.28, -.5], [.15, -.38], [.12, -.1], [.2, .08], [.13, .24], [.11, .4], [.2, .48]], SSL),
             lathe("bowl", [0, 1.44, 0], [[.14, -.1], [.3, -.07], [.5, .02], [.56, .1], [.56, .15]], SS), lathe("bowl_in", [0, 1.51, 0], [[0, -.09], [.26, -.05], [.48, .04], [.49, .2]], SSD, mode="sub"),
             lathe("stem", [0, 1.72, 0], [[.11, -.32], [.07, -.18], [.1, -.02], [.06, .1], [.14, .18]], SSL),
             lathe("bowl2", [0, 1.98, 0], [[.1, -.09], [.22, -.05], [.32, .05], [.32, .09]], SS), lathe("bowl2_in", [0, 2.04, 0], [[0, -.07], [.2, -.03], [.27, .05], [.27, .15]], SSD, mode="sub"),
             lathe("tip", [0, 2.15, 0], [[.09, -.19], [.05, -.06], [.1, .02], [.08, .1], [0, .18]], SSL)]
    return ("Mass: a flagged square slab, an octagonal stone basin with a moulded rim and panels, a baluster pedestal carrying two bowls, and over it a pyramid roof of barrel tiles on four timber posts with stone feet, beams, braces and rafter tails. Empty: water sockets.",
            tags("fountain", ["roofed fountain", "well house", "wash house", "plaza fountain", "gazebo fountain"], "ground", {"Flags": M("limestone"), "Stone": SAND, "Wood": OAK, "Tile": H_(TILE)}, setting=["garden", "town"],
                 sockets={"basin": {"for": "water", "at": [0, .6, 0], "size": 1.7}, "bowl": {"for": "water", "at": [0, 1.55, 0], "size": .95}, "top": {"for": "water", "at": [0, 2.07, 0], "size": .52}}),
            [L("Flags", floor, .9), L("Stone", stone+foot, .86), L("Wood", wood, .8), L("Tile", tile, .75)])


# ================================================================ PART 2
def masonry(x0, x1, y0, y1, z0, z1, rh=.3, bw=.6, c=SSJ, b=.022, sides=True, n="m"):
    """Ashlar joints as four seam planes repeated: beds, heads on the +-z faces, heads on the +-x faces."""
    xm, ym, zm, W, D = (x0+x1)/2, (y0+y1)/2, (z0+z1)/2, x1-x0+.5, z1-z0+.5
    rows = max(2, round((y1-y0)/rh)); rh = (y1-y0)/rows; nx = max(1, round((x1-x0)/bw)); nz = max(1, round((z1-z0)/bw)); bx, bz = (x1-x0)/nx, (z1-z0)/nz
    na, nb = (rows+1)//2, rows//2; ya = y0+rh*.5+(na-1)*rh; yb = y0+rh*1.5+(nb-1)*rh
    out = [B(n+"beds", x0-.25, x1+.25, ym-.003, ym+.003, z0-.25, z1+.25, c, mode="seam", blend=b, repeat=lin(1, rows-1, 1, 0, r4(rh), 0))]
    for tag, yy, k, off in (("a", ya, na, 0), ("b", yb, nb, .5)):
        out.append(box(f"{n}hx{tag}", R([xm+(off*bx if nx > 1 else bx*.25)-(.25*bx), yy, zm]), R([.006, rh, D]), c, mode="seam", blend=b, repeat=lin(nx, k, 1, r4(bx), r4(2*rh), 0)))
        if sides: out.append(box(f"{n}hz{tag}", R([xm, yy, zm+(off*bz if nz > 1 else bz*.25)-(.25*bz)]), R([W, rh, .006]), c, mode="seam", blend=b, repeat=lin(1, k, nz, 0, r4(2*rh), r4(bz))))
    return out
def merlon_row(n, x0, x1, y0, h, z, t, c, k):
    w = (x1-x0)/(2*k-1)
    return grp(n, [B("m", -w*.55, w*.55, 0, h, -t/2, t/2, c), B("cap", -w*.62, w*.62, h-.02, h+.08, -t/2-.04, t/2+.04, SSL, round=.1)], at=R([(x0+x1)/2, y0, z]), repeat=lin(k, 1, 1, r4(2*w), 0, 0))

@la("gates/gate_fort")
def gate_fort():
    X = 3.6; C = 1.95; T = .7; HC, HW = 4.6, 3.1; r, sp = 1.05, 1.85
    stone = [B("tower", -C, C, 0, HC, -.75, .75, SS), grp("wings", [B("w", C-.05, X, 0, HW, -T/2, T/2, "#ab9a7a")], mirror="x")]
    stone += masonry(-C, C, 0, HW, -.75, .75, .31, .62)+masonry(C, X, 0, HW, -T/2, T/2, .31, .55, sides=False, n="wg")+masonry(-X, -C, 0, HW, -T/2, T/2, .31, .55, sides=False, n="wl")[1:]+masonry(-C, C, HW, HC, -.75, .75, .3, .6, n="top")
    stone += [ahole(0, -.2, r, sp, 0, 3, "#8c7a5f", "passage"),
              aring("ring_f", 0, sp, r, .26, .72, .22, SSL, SSJ, 9), aring("ring_b", 0, sp, r, .26, -.72, .22, SSL, SSJ, 9),
              grp("jambs", [B("j", r, r+.26, 0, sp, -.84, .84, SSL, round=.04), B("imp", r-.07, r+.34, sp-.1, sp+.08, -.88, .88, SSL, round=.1),
                            B("base", r-.02, r+.34, 0, .4, -.9, .9, SSD, round=.06), B("plinth", C-.4, C+.06, 0, .55, -.82, .82, SSD, round=.06),
                            B("wp", C, X+.0, 0, .4, -T/2-.08, T/2+.08, SSD)], mirror="x"),
              B("string", -C-.1, C+.1, HC-.1, HC+.08, -.86, .86, SSL, round=.08), B("para", -C-.04, C+.04, HC+.06, HC+.5, -.8, .8, SS), B("walk", -C+.24, C-.24, HC+.2, HC+1, -.54, .54, SSD, mode="sub"),
              grp("m_fb", [merlon_row("m", -C-.04, C+.04, HC+.48, .42, .67, .26, SS, 5)], mirror="z"),
              grp("m_lr", [turn("t", 90, [merlon_row("m", -.8, .8, HC+.48, .42, C-.09, .26, SS, 2)])], mirror="x"),
              grp("wing_top", [B("s", C, X+.0, HW-.1, HW+.06, -T/2-.08, T/2+.08, SSL, round=.08), B("p", C, X, HW+.04, HW+.36, T/2-.24, T/2, SS), B("pb", C, X, HW+.04, HW+.36, -T/2, -T/2+.24, SS),
                               merlon_row("mf", C+.02, X, HW+.34, .36, T/2-.12, .24, SS, 3), merlon_row("mb", C+.02, X, HW+.34, .36, -T/2+.12, .24, SS, 3)], mirror="x")]
    for x, y, w, h in ((0, 3.55, .34, .48), (-1.2, 3.55, .2, .44), (1.2, 3.55, .2, .44)):
        stone += [grp(f"win{x}", [B("o", x-w/2, x+w/2, y, y+h, .45, 2, "#3a3025")], mode="sub"), B(f"wl{x}", x-w/2-.1, x+w/2+.1, y+h, y+h+.13, .6, .81, SSL, round=.1), B(f"ws{x}", x-w/2-.07, x+w/2+.07, y-.09, y, .6, .83, SSL, round=.1)]
    wood, iron = {}, {}
    for sx, nm in ((-1, "left"), (1, "right")):
        hx = sx*(r-.06); kids = [planks("pl", -r+.04 if sx > 0 else 0, 0 if sx > 0 else r-.04, .04, sp+.45, 0, .1, k=5), B("rail", -r+.1 if sx > 0 else .06, -.06 if sx > 0 else r-.1, .4, .54, .04, .09, WD_D), B("rail2", -r+.1 if sx > 0 else .06, -.06 if sx > 0 else r-.1, 1.7, 1.84, .04, .09, WD_D)]
        wood[nm] = grp("leaf", kids, at=R([hx, 0, -.62]), rotate=[0, sx*-82 if False else (-80 if sx < 0 else 80), 0])
        xa, xb = (.14, r-.14) if sx < 0 else (-r+.14, -.14)
        iron[nm] = grp("irons", [studs(xa, xb, [.47, 1.77], .095, k=4)], at=R([hx, 0, -.62]), rotate=[0, -80 if sx < 0 else 80, 0])
    return ("Mass: a stone gatehouse: a taller central block with a round arched passage, stepped voussoir rings and imposts, small windows, a corbelled string course and a crenellated parapet, with a lower crenellated wall stub each side ending flat at the sockets. Two plank leaves swung open at the back of the passage.",
            tags("gate", ["fort gate", "gatehouse", "castle gate", "city gate", "fortress entrance"], "ground", {"Stone": H_(SAND), "Wood_left": OAK, "Metal_left": IRN, "Wood_right": OAK, "Metal_right": IRN}, setting=["castle", "town"], sockets=walls(X),
                 parts={k: {"layers": [f"Wood_{k}", f"Metal_{k}"], "joint": "hinge", "pivot": [(-1 if k == "left" else 1)*.99, 0, -.62], "axis": [0, 1, 0]} for k in ("left", "right")}),
            [L("Stone", stone, .88)]+[L(f"{m}_{k}", [d[k]], .8 if m == "Wood" else .5, 0 if m == "Wood" else 1) for k in ("left", "right") for m, d in (("Wood", wood), ("Metal", iron))])

@la("bridges/bridge_stone_colonial")
def bridge_stone_colonial():
    X = 4.6; W = 1.55; lo, hi, x1 = 1.35, 2.35, 1.0
    a = math.atan2(hi-lo, X-x1)
    def prof(n, dy, zw, c, zz=None):
        off = 2.0; xm, ym = (X+x1)/2, (hi+lo)/2+dy
        return grp(n, [B("b", -X, X, 0, hi+dy, -zw, zw, c), box("slope", R([xm+off*math.sin(a), ym+off*math.cos(a), 0]), R([math.hypot(X-x1, hi-lo)+1.4, 4, 2*zw+1]), c, rotate=[0, 0, r4(-math.degrees(a))], mode="sub", mirror="x")])
    cyc, rr = -.45, 2.05
    under = lambda c: grp("arch_cut", [cyl("o", [0, cyc, 0], rr, 6, c, axis="z")], mode="sub")
    body = prof("body", 0, W, SS)
    stone = [body]+masonry(-X, X, 0, hi, -W, W, .29, .56, sides=True)+[under("#8c7a5f")]
    ring_ = lambda z: grp(f"ring{z}", [cyl("o", [0, cyc, z], rr+.34, .16, SSL, axis="z"), cyl("i", [0, cyc, z], rr, .6, SSJ, axis="z", mode="sub"), B("half", -4, 4, 0, 4, z-.2, z+.2, SSL, mode="intersect"),
                                       *[box(f"j{i}", R([(rr+.17)*math.cos(math.radians(i*11.25)), cyc+(rr+.17)*math.sin(math.radians(i*11.25)), z]), [.42, .024, .4], SSJ, rotate=[0, 0, r4(i*11.25)], mode="sub") for i in range(2, 15)]])
    stone += [ring_(W-.02), ring_(-W+.02)]
    def band_(n, d0, d1, z0, z1, c):
        return grp(n, [prof("up", d1, z1, c), prof("down", d0, z1+.2, c), B("mid", -X-1, X+1, -1, 6, -z0, z0, c)], mode="add") if False else grp(n, [prof("up", d1, z1, c), grp("cut", [prof("down", d0, z1+.3, c)], mode="sub"), grp("gap", [B("g", -X-1, X+1, -1, 6, -z0, z0, c)], mode="sub")])
    stone += [band_("cornice", -.14, .06, 0, W+.12, SSL) if False else band_("string", -.12, .06, W-.3, W+.1, SSL),
              band_("parapet", .0, .62, W-.3, W+.01, "#b0a080"), band_("coping", .6, .76, W-.36, W+.08, SSL),
              grp("posts", [B("p", X-.34, X+.02, 0, lo+.92, W-.38, W+.1, SS, round=.05), B("cap", X-.38, X+.06, lo+.9, lo+1.04, W-.42, W+.14, SSL, round=.15)], mirror="xz"),
              B("joints_deck", -X, X, hi-.5, hi+.02, -.003, .003, SSJ, mode="seam", blend=.022, repeat=lin(1, 1, 5, 0, 0, .46)) if False else box("cobbles", [0, 1.8, 0], [.006, 1.6, 2.4], SSJ, mode="seam", blend=.022, repeat=lin(21, 1, 1, .42, 0, 0)),
              box("cob2", [0, 1.8, 0], [9.2, 1.6, .006], SSJ, mode="seam", blend=.022, repeat=lin(1, 1, 5, 0, 0, .46))]
    cw = []
    for sx in (-1, 1):
        cw.append(grp(f"cut{sx}", [box("nose", [0, .66, 0], [.8, 1.32, .8], SS, rotate=[0, 45, 0]), box("cap", [0, 1.5, 0], [.86, .4, .86], SSL, rotate=[0, 45, 0], cone=.95), box("bj", [0, .66, 0], [2, .006, 2], SSJ, mode="seam", blend=.022, repeat=lin(1, 4, 1, 0, .3, 0))], at=[sx*2.75, 0, 0], mode="add"))
    stone.append(grp("cutwaters", [grp("p", cw, at=[0, 0, W])], mirror="z"))
    return ("Mass: a humped stone bridge: a masonry body with one wide segmental arch and voussoir rings, a flat crown and two ramps, a string course, parapets with copings and end posts, cobbled deck, a pointed buttress either side of the arch.",
            tags("bridge", ["stone bridge", "arch bridge", "footbridge", "humpback bridge", "colonial bridge"], "ground", {"Stone": H_(SAND)}, setting=["town", "farm"]),
            [L("Stone", stone, .9)])

@la("buildings/aqueduct")
def aqueduct():
    pit, r, sp = 2.4, .88, 3.55; X = 2*pit; D = .46; H = 5.0
    stone = [B("body", -X, X, 0, H, -D, D, SS)]+masonry(-X, X, 0, H, -D, D, .3, .55, sides=False)
    stone.append(B("end_joints", -X-.1, -X+.1, 0, H, -.003, .003, SSJ, mode="seam", blend=.02) if False else box("end_beds", [0, 2.5, 0], [.006, 5, 1.4], SSJ, mode="seam", blend=.001) if False else B("skip", -.001, .001, .1, .2, -.001, .001, SS))
    stone.append(grp("arches", [ahole(0, -.3, r, sp, 0, 3, "#8c7a5f")], repeat=lin(4, 1, 1, pit, 0, 0), mode="sub"))
    stone.append(grp("rings", [aring("ring", 0, sp, r, .24, 0, 2*D+.14, SSL, SSJ, 9, False)], repeat=lin(4, 1, 1, pit, 0, 0)))
    pw = pit/2-r
    piers = [grp(f"p{i}", [B("plinth", -pw-.08, pw+.08, 0, .42, -D-.12, D+.12, SSD, round=.05), B("base", -pw-.04, pw+.04, .4, .54, -D-.07, D+.07, SSL, round=.1),
                           B("imp", -pw-.09, pw+.09, sp-.2, sp, -D-.11, D+.11, SSL, round=.1)], at=[r4((i-2)*pit), 0, 0]) for i in range(5)]
    stone.append(grp("piers", piers+[B("clip", -X, X, -1, 6, -2, 2, SS, mode="intersect")]))
    stone += [B("string", -X, X, 4.72, 4.86, -D-.1, D+.1, SSL), B("channel", -X, X, H-.02, H+.42, -D-.02, D+.02, "#b0a080"), B("cope", -X, X, H+.4, H+.55, -D-.09, D+.09, SSL),
              B("trough", -X-.5, X+.5, H+.1, H+1, -.23, .23, "#7d6f58", mode="sub"),
              grp("cj", [B("j", -.01, .01, H, H+.7, -1, 1, SSJ)], repeat=lin(9, 1, 1, .53, 0, 0), mode="seam", blend=.022) if False else box("cjoints", [0, H+.3, 0], [.006, .5, 1.3], SSJ, mode="seam", blend=.022, repeat=lin(12, 1, 1, .8, 0, 0))]
    stone = [q for q in stone if q.get("name") != "skip"]
    return (f"Mass: a masonry aqueduct of four tall round arches on square piers with plinths and imposts, voussoir rings, a string course and an open stone channel with copings on top. Ends cut flat through half a pier and straight through every moulding: copies {2*X:.1f} m apart continue it.",
            tags("aqueduct", ["roman style aqueduct", "water bridge", "arched aqueduct", "viaduct"], "ground", {"Stone": H_(SAND)}, setting=["town", "ruins"],
                 sockets={"channel_in": {"for": "water", "at": [-X, H+.3, 0], "dir": [1, 0, 0], "size": .44}, "channel_out": {"for": "water", "at": [X, H+.3, 0], "dir": [1, 0, 0], "size": .44}}),
            [L("Stone", stone, .88)])

@la("gates/gate_mission_curved")
def gate_mission_curved():
    rng = random.Random(21); r, sp = .98, 2.2; C = 1.6; X = 3.3; HW = 2.5; HC = 3.7
    def gable(g, d, c, n):
        return grp(n, [B("low", -1.32-g, 1.32+g, HC-.1, 4.55+g, -d/2, d/2, c), cyl("top", [0, 4.72, 0], .62+g, d, c, axis="z"), B("neck", -.62-g, .62+g, 4.3, 4.75, -d/2, d/2, c),
                       grp("sh", [cyl("s", [1.36, 4.6+0, 0], .74-g, d+1, c, axis="z")], mirror="x", mode="sub")])
    plaster = [B("portal", -C, C, 0, HC, -.3, .3, CREAM), gable(0, .5, CREAM, "gable"), grp("wings", [B("w", C-.05, X, 0, HW, -.24, .24, "#ddceae")], mirror="x"),
               ahole(0, -.2, r, sp, 0, 2, "#b9a786"), ahole(0, 3.95, .24, 4.4, .25, .34, "#8a765a", "niche")]
    stone = [grp("gable_mould", [gable(.13, .64, SSL, "outer"), grp("cut", [gable(0, 2, SSL, "inner")], mode="sub"), B("above", -3, 3, HC+.1, 7, -1, 1, SSL, mode="intersect")]),
             aring("ring_f", 0, sp, r, .22, .26, .18, SSL, SSJ, 11), aring("ring_b", 0, sp, r, .22, -.26, .18, SSL, SSJ, 11, False),
             aring("niche_ring", 0, 4.4, .24, .1, .26, .08, SS, SSJ, 3), grp("niche_j", [B("j", .24, .34, 3.95, 4.4, .2, .3, SS), ], mirror="x"), B("niche_sill", -.4, .4, 3.86, 3.96, .2, .37, SSL, round=.1),
             grp("jambs", [B("j", r, r+.22, 0, sp, -.35, .35, SS), B("base", r-.02, r+.28, 0, .36, -.39, .39, SSD, round=.08), B("imp", r-.05, r+.3, sp-.12, sp+.04, -.39, .39, SSL, round=.1),
                           B("pil", C-.34, C+.02, .0, HC-.1, -.36, .36, SS, round=.04), B("pbase", C-.38, C+.06, 0, .42, -.4, .4, SSD, round=.08), B("pcap", C-.4, C+.08, HC-.34, HC-.2, -.41, .41, SSL, round=.1),
                           B("ped", C-.32, C+.0, HC+.14, HC+.44, -.2, .2, SS, round=.08), lathe("urn", [C-.16, HC+.72, 0], [[.09, -.29], [.17, -.12], [.14, .0], [.06, .1], [.1, .17], [0, .34]], SSL)], mirror="x"),
             grp("cornice", [B("a", -C-.04, C+.04, HC-.2, HC, -.37, .37, SSD), B("b", -C-.16, C+.16, HC-.02, HC+.16, -.46, .46, SSL, round=.1)]),
             grp("wing_cop", [B("c", C, X, HW-.06, HW+.06, -.3, .3, SS)], mirror="x"),
             grp("foot", [courses("f", C+.04, X, 0, .5, .25, .21, .22, "s", rng, (.28, .55), .3), courses("b", C+.04, X, 0, .5, .25, -.21, .22, "s", rng, (.28, .55), .3)], mirror="x")]
    wing = gable_roof(X-C, .24, HW+.04, .28, .17, p=.22, n="wing_roof")[0]
    tile = [grp("wing_roofs", [grp("w", [wing], at=[(X+C)/2, 0, 0])], mirror="x")]
    bricks = []
    for k, (x, y, a, sc) in enumerate(((-2.7, 1.5, 0, .8), (2.45, 1.0, 0, .65), (1.0, 3.35, 0, .5))):
        cut, br = patch(x, y, .3 if abs(x) < C else .24, a, sc, k+9); plaster.append(cut); bricks.append(br)
    plaster += [crack(0, .25, [(-2.1, 2.45), (-1.95, 2.15), (-2.05, 1.85)]), crack(0, .25, [(2.5, 2.4), (2.7, 2.1), (2.66, 1.8)])]
    def leaf(sx, ang):
        h = sx*(r+.0); kids = [planks("pl", 0 if sx < 0 else -r, r if sx < 0 else 0, .05, sp+r, 0, .1, k=5), grp("shape", [cyl("round", [r if sx < 0 else -r, sp, 0], r, .3, WD, axis="z"), B("low", -2, 2, -1, sp, -.2, .2, WD)], mode="intersect"),
                               B("rail", .06 if sx < 0 else -r+.04, r-.04 if sx < 0 else -.06, .45, .58, .04, .09, WD_D), B("rail2", .06 if sx < 0 else -r+.04, r-.04 if sx < 0 else -.06, 1.85, 1.98, .04, .09, WD_D)]
        xa, xb = (.1, r-.08) if sx < 0 else (-r+.08, -.1)
        return grp("leaf", kids, at=R([h, 0, -.3]), rotate=[0, ang, 0]), grp("irons", [studs(xa, xb, [.515, 1.915], .095, k=5)], at=R([h, 0, -.3]), rotate=[0, ang, 0])
    wl, il = leaf(-1, 78); wr, ir = leaf(1, -55)
    return ("Mass: a mission gate: a plastered portal with a round stone arch under a moulded cornice and a curved baroque gable with a stone coping, a niche in the gable, pilasters with urn finials; lower wings with stone footing and tile copings ending flat at the sockets. Two plank leaves swing inward.",
            tags("gate", ["mission gate", "church gate", "courtyard gate", "arched gateway", "baroque gate"], "ground",
                 {"Plaster": H_(PLAS), "Brick": M("brick"), "Stone": SAND, "Tile": H_(TILE), "Wood_left": OAK, "Metal_left": IRN, "Wood_right": OAK, "Metal_right": IRN}, setting=["town", "shrine"], sockets=walls(X),
                 parts={"left": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": [-r, 0, -.3], "axis": [0, 1, 0]},
                        "right": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": [r, 0, -.3], "axis": [0, 1, 0]}}),
            [L("Plaster", plaster, .9), L("Brick", bricks, .95), L("Stone", stone, .86), L("Tile", tile, .75), L("Wood_left", [wl], .8), L("Metal_left", [il], .5, 1), L("Wood_right", [wr], .8), L("Metal_right", [ir], .5, 1)])

@la("stairs/stairs_grand_stone")
def stairs_grand_stone():
    n, rise, run = 14, .18, .32; H = n*rise; w = 1.45; z0 = 2.7; z1 = z0-(n-1)*run; zb = z1-1.5   # z0 foot, z1 top edge
    steps = [B(f"s{i}", -w, w, 0, (i+1)*rise, zb, z0-i*run, "#b3a382" if i % 2 else "#ab9b7b") for i in range(n)]
    nos = [B(f"n{i}", -w, w, (i+1)*rise-.05, (i+1)*rise+.012, z0-i*run-.06, z0-i*run+.04, SSL, round=.2) for i in range(n)]
    ang = math.degrees(math.atan2(rise, run)); ar = math.radians(ang); ln = math.hypot((n-1)*run, (n-1)*rise)
    ylo = lambda z: rise+(z0-z)*rise/run
    def side(n_, x0, x1, dy0, dy1, c, za=z0+.04, zc=z1):
        """Sloping prism from za (foot) to zc (top), between dy0 and dy1 above the nosing line."""
        off = 3.0
        return grp(n_, [B("b", x0, x1, 0, ylo(zc)+dy1, zc, za, c),
                        box("above", R([(x0+x1)/2, (ylo(za)+ylo(zc))/2+dy1+off*math.cos(ar), (za+zc)/2+off*math.sin(ar)]), R([1.5, 6, ln+3]), c, rotate=[r4(ang), 0, 0], mode="sub"),
                        *([box("below", R([(x0+x1)/2, (ylo(za)+ylo(zc))/2+dy0-off*math.cos(ar), (za+zc)/2-off*math.sin(ar)]), R([1.5, 6, ln+3]), c, rotate=[r4(ang), 0, 0], mode="sub")] if dy0 is not None else [])])
    wall = [side("wall", w-.02, w+.36, None, .14, SS), B("wall_top", w-.02, w+.36, 0, H+.14, zb, z1, SS)]
    wall += masonry(w-.02, w+.36, 0, H, zb, z0, .3, .62, c=SSJ)[0:1]
    wall += [box("vj_a", [w+.17, .6, 0], [.6, .3, .006], SSJ, mode="seam", blend=.022, repeat=lin(1, 3, 8, 0, .6, .62)), box("vj_b", [w+.17, .9, .31], [.6, .3, .006], SSJ, mode="seam", blend=.022, repeat=lin(1, 3, 8, 0, .6, .62))]
    nz = zb+.75
    wall.append(grp("niche_cut", [turn("t", 90, [ahole(-nz, .2, .42, 1.3, w+.36, .3, "#8c7a5f")])], mode="sub") if False else turn("niche_cut", 90, [ahole(-nz, .2, .42, 1.3, w+.36, .36, "#8c7a5f")], mode="sub"))
    wall += [turn("niche_ring", 90, [aring("r", -nz, 1.3, .42, .17, w+.36, .12, SSL, SSJ, 7)]), grp("nj", [B("j", w+.28, w+.43, .2, 1.3, nz-.58, nz-.42, SSL), B("j2", w+.28, w+.43, .2, 1.3, nz+.42, nz+.58, SSL)])]
    wall += [side("curb", w-.04, w+.42, .12, .3, SSL), B("curb_top", w-.04, w+.42, H+.1, H+.3, zb, z1+.02, SSL), B("plinth", w-.02, w+.44, 0, .28, zb-.06, z0+.06, SSD, round=.06)]
    bal = lambda i, x, y, z: lathe(f"bal{i}", [x, r4(y), r4(z)], [[.09, 0], [.085, .07], [.05, .1], [.11, .24], [.05, .48], [.085, .53], [.085, .62]], "#c4b492")
    xr = w+.19
    for i in range(9):
        z = z0-.42-i*((z0-z1-.6)/8); wall.append(bal(i, xr, ylo(z)+.24, z))
    for i in range(4): wall.append(bal(20+i, xr, H+.26, z1-.27-i*.34))
    for i in range(6): wall.append(bal(30+i, .2+i*.0+(i*.22) if False else .12+i*.2, H+.26, zb+.14))
    rl = math.hypot(z0-z1-.2, (z0-z1-.2)*rise/run)
    zm = (z0-.1+z1)/2
    wall += [box("rail", R([xr, ylo(zm)+.93, zm]), R([.3, .14, rl+.1]), SSL, rotate=[r4(ang), 0, 0], round=.15),
             B("rail_top", xr-.15, xr+.15, H+.86, H+1.0, zb+.02, z1+.05, SSL, round=.15), B("rail_back", 0, xr, H+.86, H+1.0, zb, zb+.28, SSL, round=.15), B("back_base", 0, xr, H, H+.28, zb, zb+.3, SSL)]
    def post(n_, x, y, z, h): return [B(n_, x-.2, x+.2, y, y+h, z-.2, z+.2, SS, round=.06), B(n_+"c", x-.25, x+.25, y+h-.02, y+h+.12, z-.25, z+.25, SSL, round=.2), ball(n_+"k", R([x, y+h+.2, z]), .2, SSL)]
    wall += post("pa", xr, 0, z0-.14, 1.12)+post("pb", xr, 0, z1-.02, H+1.06)+post("pc", xr, 0, zb+.2, H+1.06)
    stone = [*steps, *nos, grp("sides", [grp("one", wall)], mirror="x"),
             box("sj", [0, H/2, 0], [.006, H+.4, 7], SSJ, mode="seam", blend=.001) if False else box("tread_joints", [0, H/2, (z0+zb)/2], [.006, H+.3, z0-zb], SSJ, mode="seam", blend=.016, repeat=lin(3, 1, 1, .9, 0, 0))]
    return ("Mass: a broad flight of stone steps with nosings up to a landing, between two solid side walls carrying sloping balustrades of turned balusters with square posts and ball finials, a balustrade round the landing and an arched niche in each side wall.",
            tags("stairs", ["grand staircase", "stone steps", "balustraded stairs", "palace stairs"], "ground", {"Stone": SAND}, setting=["town", "castle"]), [L("Stone", stone, .86)])

@la("garden/well_stone_la")
def well_stone_la():
    ro, ri = 1.0, .72; hw = .9; n = 4; rh = hw/n
    stone = []
    for i in range(n):
        y = i*rh; c = TONE["g"][i % 4]
        stone.append(grp(f"c{i}", [box("s", [0, y+rh/2, (ro+ri)/2], [2*math.pi*ro/13-.02, rh-.018, ro-ri+.02], c, round=.3, repeat=rad(13, (ro+ri)/2))], rotate=[0, 13.8*(i % 2), 0]) if False else
                     grp(f"c{i}", [box("s", [0, 0, 0], [r4(2*math.pi*(ro+ri)/2/13+.02), r4(rh-.018), r4(ro-ri)], c, round=.3, repeat=rad(13, r4((ro+ri)/2)))], at=[0, r4(y+rh/2), 0], rotate=[0, 13.8*(i % 2), 0]))
    stone += [ring_("core", 0, hw-.05, ro-.07, ri+.05, "#6f6b60"), grp("rim", [box("s", [0, 0, 0], [.55, .17, .4], SGL, round=.3, repeat=rad(12, r4((ro+ri)/2)))], at=[0, r4(hw+.07), 0])]
    px = ro+.03
    posts = []
    for i in range(7):
        s = .19 if i % 2 else .17
        posts.append(B(f"b{i}", -s, s, i*.34+.008, (i+1)*.34-.008, -s, s, TONE["g"][(i+1) % 4], round=.2))
    posts += [B("cap", -.23, .23, 2.38, 2.54, -.23, .23, SGL, round=.25)]
    stone.append(grp("posts", [grp("p", posts, at=[px, 0, 0])], mirror="x"))
    wood = [B("beam", -px-.3, px+.3, 2.08, 2.26, -.09, .09, WD, round=.12)]
    iron = [B("strap", -.05, .05, 2.06, 2.28, -.11, .11, IRON), rod("hang", (0, 2.08, 0), (0, 1.9, 0), .025, IRON), cyl("wheel", [0, 1.78, 0], .14, .08, IRON, axis="z"), B("cheek", -.04, .04, 1.78, 1.94, -.08, .08, IRON)]
    rope = [rod("rope", (.12, 1.78, 0), (.12, 1.34, 0), .024, "#b0905c"), rod("sling_a", (.12, 1.36, 0), (-.06, 1.14, 0), .022, "#b0905c"), rod("sling_b", (.12, 1.36, 0), (.3, 1.14, 0), .022, "#b0905c")]
    bucket = [lathe("body", [.12, .84, 0], [[.0, -.01], [.17, .0], [.215, .34], [.0, .35]], WD_L), lathe("hollow", [.12, .9, 0], [[0, -.01], [.14, .0], [.18, .3], [0, .31]], WD_D, mode="sub"),
              box("staves", [.12, 1.0, 0], [.006, .5, .6], WD_D, mode="seam", blend=.012)]
    hoops = [ring_("hoop", .9, .94, .2, .17, IRON), ring_("hoop2", 1.08, 1.12, .225, .19, IRON), {"name": "handle", "preset": "torus", "at": [.12, 1.15, 0], "major": .19, "minor": .022, "axis": "z", "color": IRON, "blend": 0}]
    hoops[0]["at"] = [.12, 0, 0]; hoops[1]["at"] = [.12, 0, 0]
    rn = random.Random(3)
    moss = [ball(f"m{i}", R([ro*math.sin(a)*1.0, rn.uniform(.03, .14), ro*math.cos(a)*1.0]), R([rn.uniform(.18, .3), .11, rn.uniform(.18, .3)]), rn.choice(["#6f7a3f", "#5f6b38", "#7f8a4e"])) for i, a in enumerate([-.5, -.15, .35, 1.1, 2.4, 3.9, 5.2])]
    return ("Mass: a round well curb of fitted stones with a heavy rim of capstones, two square stone piers carrying a timber beam, an iron pulley with a rope and a hooped wooden bucket. Empty: a water socket down the shaft.",
            tags("well", ["stone well", "water well", "village well", "draw well"], "ground", {"Stone": M("granite", condition=["weathered"]), "Wood": OAK, "Metal": IRN, "Rope": M("rope"), "Wood_bucket": OAK, "Metal_bucket": IRN, "Moss": M("moss")}, setting=["town", "farm", "garden"],
                 sockets={"water": {"for": "water", "at": [0, .25, 0], "size": 1.4}}, parts={"bucket": {"layers": ["Wood_bucket", "Metal_bucket"], "joint": "loose"}}),
            [L("Stone", stone, .93), L("Wood", wood, .8), L("Metal", iron, .5, 1), L("Rope", rope, .95), L("Wood_bucket", bucket, .8), L("Metal_bucket", hoops, .5, 1), L("Moss", moss, 1.0)])
def ring_(n, y0, y1, ro, ri, c): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.4, c, mode="sub")])

@la("buildings/stable_tiled")
def stable_tiled():
    rng = random.Random(31); hx, hz, HW = 2.7, 1.9, 2.75
    rf, ye, ap = gable_roof(2*hx+.55, hz, HW, 1.35, .42)
    plaster = [gable_body("walls", hx, hz, ye, ap, hz+.42, CREAM)]
    foot = [footing(hx, hz, .6, rng)]
    wood, iron, parts, layers = [], [], {}, []
    for x, nm in ((-1.15, "left"), (1.15, "right")):
        for t in (plaster, foot): t.append(B(f"cut_{nm}", x-.78, x+.78, -.1, 2.08, hz-.26, hz+.4, "#6e5a44", mode="sub"))
        a = math.degrees(math.atan2(1.2, 1.3))
        w = [planks("pl", x-.77, x+.77, .03, 2.07, hz-.14, .1, k=8), B("top", x-.74, x+.74, 1.82, 1.96, hz-.1, hz-.05, WD_D), B("bot", x-.74, x+.74, .2, .34, hz-.1, hz-.05, WD_D),
             box("diag", [x-.36, 1.08, hz-.07], [.13, 1.62, .05], WD_D, rotate=[0, 0, -27]), box("diag2", [x+.36, 1.08, hz-.07], [.13, 1.62, .05], WD_D, rotate=[0, 0, 27]), B("split", x-.012, x+.012, 0, 2.1, hz-.12, hz, "#2e1e14", mode="sub")]
        ir = [grp("strap", [B("s", -.22, .22, -.035, .035, 0, .025, IRON)], at=R([x-.52, 1.89, hz-.05]), repeat=lin(1, 2, 1, 0, -1.62, 0)) if False else B("s1", x-.76, x-.4, 1.86, 1.93, hz-.055, hz-.03, IRON), B("s2", x-.76, x-.4, .24, .31, hz-.055, hz-.03, IRON),
              B("s3", x+.4, x+.76, 1.86, 1.93, hz-.055, hz-.03, IRON), B("s4", x+.4, x+.76, .24, .31, hz-.055, hz-.03, IRON),
              {"name": "ring", "preset": "torus", "at": R([x+.16, 1.0, hz-.04]), "major": .075, "minor": .02, "axis": "z", "color": IRON, "blend": 0}]
        layers += [L(f"Wood_{nm}", w, .82), L(f"Metal_{nm}", ir, .5, 1)]
        parts[nm] = {"layers": [f"Wood_{nm}", f"Metal_{nm}"], "joint": "hinge", "pivot": R([x+(-.77 if nm == "left" else .77), 0, hz-.14]), "axis": [0, 1, 0]}
        wood += [B(f"lintel_{nm}", x-.95, x+.95, 2.07, 2.27, hz-.14, hz+.09, WD_D, round=.08), grp(f"frame_{nm}", [B("j", .76, .86, 0, 2.08, hz-.1, hz+.04, WD_D)], at=[x, 0, 0], mirror="x")]
    for n, a, z, x, y in (("ws", 90, hx, 0, 3.0), ("wl", -90, hx, 0, 3.0)):
        cut, wd, ir = window_fixed(n, a, z, x, y, .34, .44); plaster.append(cut); wood.append(wd); iron.append(ir)
    cut, wd, ir = window_fixed("wb", 180, hz, 0, 1.3, .6, .55); plaster.append(cut); wood.append(wd); iron.append(ir)
    bricks = []
    for k, (x, y, z, a, sc) in enumerate(((-2.3, 1.2, hz, 0, .7), (.0, 2.45, hz, 0, .55), (-.9, 1.1, hx, 90, 1.2), (.8, 2.0, hx, 90, .8), (.9, 1.4, hz, 180, 1.0))):
        cut, br = patch(x, y, z, a, sc, k+40); plaster.append(cut); bricks.append(br)
    plaster += [crack(0, hz, [(2.2, 2.65), (2.35, 2.3), (2.2, 2.0)]), crack(90, hx, [(-1.2, 2.3), (-1.0, 2.0), (-1.1, 1.7)])]
    wood.append(grp("purlins", [B("p", hx-.1, hx+.24, HW-.22, HW-.06, hz-.24, hz-.08, WD_D), B("p2", hx-.1, hx+.24, ap-.3, ap-.15, -.08, .08, WD_D)], mirror="xz"))
    return ("Mass: a stable with cream plaster over a two-course stone footing and a two-slope barrel tile roof. Two wide braced plank doors in the front under timber lintels, small barred windows in the gables and back, broken plaster showing brick, cracks, purlin ends.",
            tags("stable", ["barn", "tiled stable", "farm building", "shed", "horse stable"], "ground",
                 {"Plaster": H_(PLAS), "Brick": M("brick"), "Stone": H_(SAND), "Tile": H_(TILE), "Wood": OAK, "Metal": IRN, "Wood_left": OAK, "Metal_left": IRN, "Wood_right": OAK, "Metal_right": IRN}, setting=["farm", "town"], parts=parts),
            [L("Plaster", plaster, .93), L("Brick", bricks, .95), L("Stone", foot, .9), L("Tile", [rf], .75), L("Wood", wood, .8), L("Metal", iron, .5, 1), *layers])

@la("buildings/house_colourful")
def house_colourful():
    rng = random.Random(41); hx, hz, HW = 2.5, 1.7, 5.3
    rf, ye, ap = gable_roof(2*hx+.5, hz, HW, 1.2, .42)
    wallc = "#d6906a"
    plaster = [gable_body("walls", hx, hz, ye, ap, hz+.42, wallc)]
    foot = [footing(hx, hz, .5, rng, proud=.05), B("pave", -hx-.35, hx+.35, 0, .1, -hz-.3, hz+.55, SGL), box("pj", [0, .08, 0], [.006, .1, 6], SGJ, mode="seam", blend=.022, repeat=lin(8, 1, 1, .72, 0, 0))]
    trim = [B("string", -hx-.07, hx+.07, 2.72, 2.88, -hz-.07, hz+.07, CREAM_D, round=.1)]
    wood, iron = [], []
    X = (-1.55, .05, 1.6)
    plaster.append(B("door_cut", X[0]-.46, X[0]+.46, -.1, 2.25, hz-.24, hz+.3, "#7a4a38", mode="sub")); foot.append(B("door_cut", X[0]-.46, X[0]+.46, .1, 2.25, hz-.24, hz+.4, SSJ, mode="sub"))
    w, i = door_fixed("door", 0, hz, X[0], .92, 2.25); wood.append(w); iron.append(i)
    trim += [grp("dframe", [B("j", .46, .6, 0, 2.3, hz-.06, hz+.07, CREAM_D)], at=[X[0], 0, 0], mirror="x"), B("dlintel", X[0]-.72, X[0]+.72, 2.25, 2.44, hz-.06, hz+.11, CREAM_D, round=.1)]
    for k, x in enumerate(X[1:]):
        cut, wd, ir = window_fixed(f"wg{k}", 0, hz, x, 1.05, .68, .95, WD); plaster.append(cut); wood.append(wd); iron.append(ir)
    for k, x in enumerate(X):
        cut, wd, ir = window_fixed(f"wu{k}", 0, hz, x, 3.18, .7, 1.45, WD); plaster.append(cut); wood.append(wd)
        wood.append(B(f"mull{k}", x-.03, x+.03, 3.2, 4.62, hz-.15, hz-.09, WD_D))
        wood.append(grp(f"rails{k}", [B("r", x-.33, x+.33, 0, .05, hz-.15, hz-.09, WD_D)], at=[0, 3.55, 0], repeat=lin(1, 3, 1, 0, .34, 0)) if False else box(f"glz{k}", [x, 3.95, hz-.12], [.68, .05, .05], WD_D, repeat=lin(1, 3, 1, 0, .34, 0)))
        trim += [B(f"bal{k}", x-.66, x+.66, 3.02, 3.16, hz-.06, hz+.52, SSL, round=.12), grp(f"corb{k}", [B("c", .34, .46, 2.86, 3.03, hz-.06, hz+.34, SS, round=.2)], at=[x, 0, 0], mirror="x")]
        iron.append(grp(f"railing{k}", [box("v", [0, 3.55, hz+.47], [.034, .8, .034], IRON, repeat=lin(9, 1, 1, .15, 0, 0)), B("top", -.63, .63, 3.92, 3.99, hz+.44, hz+.51, IRON), B("low", -.62, .62, 3.24, 3.29, hz+.45, hz+.5, IRON),
                                        grp("ends", [box("e", [.6, 3.55, hz+.12], [.034, .8, .034], IRON, repeat=lin(1, 1, 2, 0, 0, .2)), B("et", .575, .63, 3.92, 3.99, hz-.03, hz+.5, IRON)], mirror="x")], at=[x, 0, 0]))
    for n, a, z, x, y in (("sl", -90, hx, .2, 3.3), ("sr", 90, hx, -.2, 3.3), ("sr2", 90, hx, .3, 1.15), ("bk", 180, hz, .9, 3.3), ("bk2", 180, hz, -.9, 1.15)):
        cut, wd, ir = window_fixed(n, a, z, x, y, .6, .85, WD); plaster.append(cut); wood.append(wd); iron.append(ir)
    bricks = []
    for k, (x, y, z, a, sc) in enumerate(((2.15, .85, hz, 0, .6), (-.8, .8, hz, 0, .5), (.7, 2.2, hx, -90, 1.0), (-.8, 4.6, hx, 90, .8))):
        cut, br = patch(x, y, z, a, sc, k+60); plaster.append(cut); bricks.append(br)
    plaster += [crack(0, hz, [(.75, 2.6), (.9, 2.3), (.82, 2.05)]), crack(90, hx, [(.9, 4.9), (1.15, 4.6), (1.05, 4.2)])]
    return ("Mass: a two-storey colonial town house with terracotta-pink plaster, a stone footing on a flagged pavement, a string course and a two-slope barrel tile roof. Tall plank door and two barred windows below, three tall windows with stone balconies on corbels and iron railings above. No pots: they are their own assets.",
            tags("house", ["colonial house", "town house", "painted house", "balcony house", "casa"], "ground", {"Plaster": H_({"material": "plaster", "finish": ["painted"]}), "Brick": M("brick"), "Stone": H_(SAND), "Trim_stone": SAND, "Tile": H_(TILE), "Wood": OAK, "Metal": IRN}, setting=["town", "home"]),
            [L("Plaster", plaster, .93), L("Brick", bricks, .95), L("Stone", foot, .9), L("Trim_stone", trim, .85), L("Tile", [rf], .75), L("Wood", wood, .8), L("Metal", iron, .5, 1)])

@la("buildings/kiosk_plaza")
def kiosk_plaza():
    A = 2.55; c = math.cos(math.pi/8); side = 2*A*math.tan(math.pi/8); F = .95; top = 3.55; G = "#2f4a3e"; GL = "#44665a"; GD = "#22352d"
    stone = [octa("base", A+.16, 0, .22, SSD), octa("drum", A, .2, F-.12, SS), octa("floor", A+.14, F-.14, F, SSL)]
    for q in range(8):
        stone.append(turn(f"pn{q}", 45*q, [B("panel", -side/2+.28, side/2-.28, .34, .68, A-.06, A+.3, SSD, mode="add") if False else B("pf", -side/2+.22, side/2-.22, .32, .72, A-.02, A+.035, SSL, round=.1), B("pp", -side/2+.3, side/2-.3, .4, .64, A+.02, A+.055, SSD, round=.1)]))
        stone.append(turn(f"cp{q}", 45*q+22.5, [B("c", -.14, .14, .2, F-.1, A/c-.14, A/c+.08, SSL, round=.15)]))
    for i in range(4):
        stone.append(B(f"step{i}", -.85, .85, 0, F-(i+1)*.19+.0, A+.0, A+.3+i*.3, SSL if i % 2 else SS, round=.04))
    stone.append(grp("cheeks", [B("ch", .85, 1.05, 0, .5, A-.05, A+1.28, SSD, round=.1), B("chc", .83, 1.07, .48, .58, A-.05, A+1.3, SSL, round=.2)], mirror="x"))
    iron = []
    Rc = (A-.12)/c
    for q in range(8):
        iron.append(turn(f"col{q}", 45*q+22.5, [lathe("post", [0, F, Rc], [[.15, 0], [.14, .14], [.08, .2], [.1, .34], [.065, .44], [.055, 2.2], [.09, 2.28], [.06, 2.36], [.12, 2.56], [.12, 2.62]], G)]))
        d = A-.12; h = d*math.tan(math.pi/8)
        kids = [B("beam", -h-.04, h+.04, top-.1, top+.08, d-.08, d+.08, G), B("frieze_low", -h, h, top-.36, top-.3, d-.035, d+.035, G),
                box("fz", [0, top-.2, d], [.05, .24, .05], G, repeat=lin(6, 1, 1, r4(2*h/6), 0, 0)),
                grp("brackets", [cyl("o", [h-.4, top-.66, d], .34, .06, GL, axis="z"), cyl("i", [h-.4, top-.66, d], .27, .4, GL, axis="z", mode="sub"), B("q", h-.4, h, top-.66, top-.3, d-.1, d+.1, GL, mode="intersect")], mirror="x")]
        if q != 0:
            kids += [B("rail", -h, h, F+.86, F+.96, d-.05, d+.05, G, round=.3), B("low", -h, h, F+.1, F+.16, d-.035, d+.035, G),
                     box("bal", [0, F+.5, d], [.055, .76, .055], G, repeat=lin(7, 1, 1, r4(2*h/7.6), 0, 0))]
        else:
            kids += [grp("stubs", [B("rail", .9, h, F+.86, F+.96, d-.05, d+.05, G), B("nl", .86, .96, F, F+1.0, d-.05, d+.05, G)], mirror="x")] if h > .9 else []
        iron.append(turn(f"bay{q}", 45*q, kids))
    E = A+.28; HR = 1.45; ye = top+.14
    def vault(n, Rr, H, col, y=ye):
        return grp(n, [turn(f"v{i}", 45*i, [S("cylinder", "c", [0, y, 0], [2*H, 2*Rr/c+.5, 2*Rr], col, axis="x")], **({"mode": "intersect"} if i else {})) for i in range(4)]+[B("half", -5, 5, y, y+H+1, -5, 5, col, mode="intersect")])
    roof = [vault("dome", E, HR, "#4f7a68"), octa("eave", E+.08, ye-.1, ye+.07, GL)]
    for q in range(8):
        a_ = math.radians(45*q+22.5); pts = [(E/c*math.cos(t), HR*math.sin(t)) for t in [i*math.pi/2/6 for i in range(7)]]
        roof.append(turn(f"rib{q}", 45*q+22.5, [rod(f"s{j}", (0, ye+pts[j][1], pts[j][0]), (0, ye+pts[j+1][1], pts[j+1][0]), .075, GL, round=.6) for j in range(6)]))
        roof.append(turn(f"val{q}", 45*q, [box("d", [0, ye-.2, E+.02], [.11, .2, .05], GD, repeat=lin(7, 1, 1, r4(2*E*math.tan(math.pi/8)/7.4), 0, 0))]))
    ly = ye+HR
    iron += [octa("lant", .34, ly-.12, ly+.22, G), lathe("cup", [0, ly+.2, 0], [[.48, 0], [.4, .12], [.2, .28], [.06, .34], [0, .36]], GL), rod("fin", (0, ly+.5, 0), (0, ly+1.0, 0), .035, G), ball("orb", [0, ly+.68, 0], .18, "#c39a3c"), ball("orb2", [0, ly+1.02, 0], .1, "#c39a3c")]
    return ("Mass: an eight-sided bandstand: a panelled stone base with four steps and cheek blocks, a floor slab, eight turned iron posts with scrolled brackets and a slatted frieze, iron railings on seven sides, an eight-sided domed metal roof with hip ribs, a valance and a little lantern finial.",
            tags("bandstand", ["gazebo", "kiosk", "plaza bandstand", "pavilion", "music stand pavilion"], "ground", {"Stone": H_(SAND), "Metal": {"material": "iron", "finish": ["painted"], "hollow": True}, "Metal_roof": {"material": "copper", "hollow": True}}, setting=["town", "garden"]),
            [L("Stone", stone, .86), L("Metal", iron, .5, 1), L("Metal_roof", roof, .55, 1)])


def main(args):
    nf = ROOT / "_scratch/sh12/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        layers = [l for l in layers if l["shapes"]]
        tg["layers"] = {k: v for k, v in tg["layers"].items() if any(l["name"] == k for l in layers)}
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
