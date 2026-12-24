"""SH29: first pieces of the Indian (Mughal and Rajput) kit, under indian/architecture/.
Usage: python tools/designs/sh29.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)

Kit measures: walls 3 m long (x -1.5..1.5), 3 m high, .5 thick; wall plinth .36, string course 2.2, coping 2.82-3.0;
corner post .85 square; column bays 3 m, columns 3.4 m.
To be reused: ashlar(), foot(), coping(), pointed(), cusped(), petal_ring(), fluted(), star_jali(), flower_jali()."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond

RED, RED_D, RED_L, RED_J = "#a9574a", "#8f473c", "#b9685a", "#723a32"
BUFF, BUFF_D, BUFF_L, BUFF_J = "#c4a27c", "#a98a68", "#d3b48f", "#8f7254"
MAR, MAR_D, MAR_L = "#ddd8ce", "#bfb8ab", "#ece8e0"
TEAK, TEAK_D, TEAK_L, BRASS = "#7a4a2c", "#57331e", "#96603a", "#a8823c"
BLACK = "#2f2d2c"

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "indian/architecture/" + p; FUN[t] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def M(m, **k): return {"material": m, **k}
CARVED = lambda m: M(m, finish=["carved"])
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def walls(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def disc(n, x, y, r, z0, z1, c, **k): return cyl(n, R([x, y, (z0+z1)/2]), r4(r), r4(z1-z0), c, axis="z", **k)
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1

# ---------------------------------------------------------------- kit: masonry and mouldings
def ashlar(n, x0, x1, ys, d, ln, tones, joint, seed=1):
    """Block courses (running bond) of thickness d: full-depth blocks in close tones, joints cut in both faces.
    ys: course boundaries. Courses tile when x1-x0 is a whole number of ln."""
    rn = random.Random(seed); blocks, cuts = [], []; w = x1-x0; m = round(w/ln); ln = w/m
    for i in range(len(ys)-1):
        xs = [x0+k*ln for k in range(m+1)] if i % 2 == 0 else [x0]+[x0+(k+.5)*ln for k in range(m)]+[x1]
        first = rn.choice(tones)
        for j in range(len(xs)-1):
            c = first if (i % 2 and j in (0, len(xs)-2)) else rn.choice(tones)
            blocks.append(bx(f"{n}{i}_{j}", xs[j], xs[j+1], ys[i], ys[i+1], -d/2, d/2, c))
        for j, x in enumerate(xs):
            if i % 2 and j in (0, len(xs)-1): continue
            cuts.append(box(f"{n}h{i}_{j}", R([x, (ys[i]+ys[i+1])/2, d/2]), R([.014, ys[i+1]-ys[i], .03]), joint, mode="sub", mirror="z"))
    cuts += [box(f"{n}bed{i}", R([(x0+x1)/2, y, d/2]), R([w+.2, .014, .03]), joint, mode="sub", mirror="z") for i, y in enumerate(ys[1:-1])]
    return blocks+cuts

def foot(x0, x1, c, cl, h=0.0):
    """The kit's moulded plinth, .36 high: base block, fillet, roll, neck. h widens it (for the corner post)."""
    xm = (x0+x1)/2; w = x1-x0
    return [bx("foot_base", x0, x1, 0, .17, -.33-h, .33+h, c), bx("foot_fillet", x0, x1, .17, .22, -.30-h, .30+h, cl),
            grp("foot_roll", [cyl("r", [0, 0, .255+h], .055, w, c, axis="x", mirror="z"), box("core", [0, 0, 0], R([w, .11, .51+2*h]), c)], at=R([xm, .272, 0])),
            bx("foot_neck", x0, x1, .325, .37, -.275-h, .275+h, cl)]

def coping(x0, x1, c, cl, h=0.0, y=2.82):
    """The kit's coping, .18 high: a neck bead, a corona and a fillet on top."""
    xm = (x0+x1)/2; w = x1-x0
    return [bx("cop_neck", x0, x1, y, y+.05, -.275-h, .275+h, cl), grp("cop_bead", [cyl("r", [0, 0, .262+h], .035, w, c, axis="x", mirror="z")], at=R([xm, y+.035, 0])),
            bx("cop_corona", x0, x1, y+.065, y+.14, -.33-h, .33+h, c), bx("cop_top", x0, x1, y+.14, y+.18, -.29-h, .29+h, cl)]

def string(x0, x1, c, cl, h=0.0, y=2.2):
    return [bx("string", x0, x1, y, y+.07, -.29-h, .29+h, cl), bx("string_low", x0, x1, y-.035, y+.005, -.27-h, .27+h, c)]

# ---------------------------------------------------------------- kit: arches
def pointed(n, a, y0, h, ybot, depth, c, x=0, z=0, **k):
    """Prism (along z) of a pointed arch: half width a, springing y0, curved height h (>a), straight sides down to ybot."""
    d = (h*h-a*a)/(2*a); r = a+d
    head = grp("head", [cyl("l", [-d, y0, 0], r4(r), depth, c, axis="z"), cyl("r", [d, y0, 0], r4(r), depth, c, axis="z", mode="intersect"),
                        box("upper", [0, r4(y0+h/2+.005), 0], R([2*a+.02, h+.01, depth+.02]), c, mode="intersect")])
    legs = bx("legs", -a, a, ybot, y0+.004, -depth/2, depth/2, c)
    return grp(n, [head, legs], at=R([x, 0, z]), **k)

def arch_points(a, y0, h, ts):
    """Points on the right flank of the pointed outline, t 0 (springing) to 1 (apex)."""
    d = (h*h-a*a)/(2*a); r = a+d; top = math.atan2(h, d)
    return [(-d+r*math.cos(top*t), y0+r*math.sin(top*t)) for t in ts]

def cusped(n, a, y0, h, ybot, lobes, depth, c, x=0, z=0, **k):
    """Cusped arch: a pointed arch with `lobes` equal round lobes on each flank, pointed at the apex."""
    d = (h*h-a*a)/(2*a); r = a+d; top = math.atan2(h, d)
    step = r*top/(lobes+.55); lr = step*.60
    pts = arch_points(a, y0, h, [(i+.35)*step/(r*top) for i in range(lobes)])
    kids = [pointed("core", a, y0, h, ybot, depth, c)]
    kids += [cyl(f"lobe{i}", R([px, py, 0]), r4(lr), depth, c, axis="z", mirror="x") for i, (px, py) in enumerate(pts)]
    return grp(n, kids, at=R([x, 0, z]), **k)

def battlement(n, x, y, w, h, d, c, cl, slot=True):
    """A leaf-shaped merlon: a pointed slab with a small neck, a raised cap line and a slot."""
    a = w/2; y0 = y+h*.42
    kids = [pointed("leaf", a, y0, r4(h*.58), y, d, c)]
    if slot:
        kids += [pointed("sink", a*.55, y0, h*.36, y+h*.2, .06, cl, z=d/2, mode="sub"), pointed("sink_b", a*.55, y0, h*.36, y+h*.2, .06, cl, z=-d/2, mode="sub"),
                 bx("slot", -.02, .02, y+h*.3, y+h*.52, -d, d, RED_J if c == RED else BUFF_J, mode="sub")]
    return grp(n, kids, at=R([x, 0, 0]))

# ---------------------------------------------------------------- kit: lotus and flutes
def petal(n, w, h, t, c, cl, tip=True):
    """One petal standing on the origin, face +z: a pointed slab with a raised rim, a heart and a curled tip."""
    kids = [ball("belly", [0, r4(h*.45), 0], R([w, h*.9, t]), c, blend=r4(t*.4)),
            box("point", R([0, h*.73, 0]), R([w*.50, w*.50, t*.6]), c, rotate=[0, 0, 45], round=.1, blend=r4(t*.4))]
    if w > .15:
        kids += [ball("field", R([0, h*.47, t*.80]), R([w*.72, h*.74, t*.9]), c, mode="sub"),
                 ball("rib", [0, r4(h*.46), r4(t*.3)], R([w*.15, h*.70, t*.55]), cl)]
    else: kids.append(ball("rib", [0, r4(h*.45), r4(t*.4)], R([w*.3, h*.62, t*.5]), cl))
    if tip: kids.append(ball("curl", [0, r4(h*.90), r4(t*.55)], R([w*.42, w*.17, t*1.25]), cl, blend=r4(t*.6)))
    return grp(n, kids)

def petal_ring(n, m, y, radius, w, h, t, c, cl, tilt=0, turn=0, tip=True, down=False):
    """m petals round the axis, leaning out by `tilt` degrees; down=True hangs them (a base)."""
    one = petal("p", w, h, t, c, cl, tip)
    angs = [(turn+360*i/m) % 360 for i in range(m)]
    k = turn*m/180
    fold = m % 4 == 0 and abs(k-round(k)) < 1e-6          # four-fold: build one quarter and mirror it
    if fold: angs = [a for a in angs if a < 90.01]
    kids = []
    for i, a in enumerate(angs):
        p = grp("lean", [one], at=[0, 0, r4(radius)], rotate=[tilt, 0, 0])
        kids.append(grp(f"{n}{i}", [p], at=[0, r4(y), 0], rotate=[0, r4(a), 0]))
    return grp(n, kids, mirror="xz") if fold else grp(n, kids)

def fluted(n, y0, y1, r, m, c, cd, fr=None, taper=0.0):
    """Round shaft with m straight flutes."""
    fr = fr or r*math.sin(math.pi/m)*.78; h = y1-y0
    body = lathe("shaft", [0, r4((y0+y1)/2), 0], [R([0, -h/2]), R([r, -h/2+.001]), R([r*(1-taper), h/2-.001]), R([0, h/2])], c)
    tilt = math.degrees(math.atan2(r*taper, h))
    cuts = [grp(f"fl{i}", [cyl("cut", R([0, 0, r*(1-taper/2)+fr*.45]), r4(fr), r4(h-.08), cd, rotate=[r4(-tilt), 0, 0], mode="add", round=.02)], at=[0, r4((y0+y1)/2), 0], rotate=[0, r4(360*i/m), 0]) for i in range(m)]
    return grp(n, [body, grp("flutes", cuts, mode="sub")])

def turned(n, seq, c):
    """Lathe from absolute (radius, y) points."""
    ys = [p[1] for p in seq]; mid = (ys[0]+ys[-1])/2
    return lathe(n, [0, r4(mid), 0], [R([p[0], p[1]-mid]) for p in seq], c)
def sq(n, y0, y1, a, c, rd=.02, **k): return box(n, R([0, (y0+y1)/2, 0]), R([2*a, y1-y0, 2*a]), c, round=rd, **k)
def octa(n, y0, y1, r, c, **k): return grp(n, [S("polygon", "o", [0, 0, 0], R([2*r, y1-y0, 2*r]), c, points=8)], at=R([0, (y0+y1)/2, 0]), rotate=[0, 22.5, 0], **k)

# ================================================================ walls
@design("walls/wall_sandstone_red")
def wall_sandstone_red():
    body = ashlar("b", -1.5, 1.5, [.36, .66, .96, 1.27, 1.58, 1.89, 2.2], .5, .6, [RED, RED, "#a05245", "#b05f50"], RED_J, 3)
    top = ashlar("u", -1.5, 1.5, [2.24, 2.53, 2.83], .5, .75, [RED, "#a05245", "#b05f50"], RED_J, 8)
    sh = [grp("low", body), grp("high", top), *foot(-1.5, 1.5, RED_D, RED), *string(-1.5, 1.5, RED_D, RED_L), *coping(-1.5, 1.5, RED, RED_L)]
    about = ("Mass: a red sandstone wall 3 x 3 x .5 m. Courses of blocks in close tones, running bond, joints cut in both faces. Moulded plinth, a thin string course at 2.2 m, a moulded coping. Ends flat at x +-1.5 so copies run on.")
    return about, tags("wall", ["sandstone wall", "block wall", "red stone wall", "palace wall", "stone wall"], "ground", {"Stone": M("sandstone")}, setting=["temple", "palace", "town"], sockets=walls()), [L("Stone", sh, .85)]

@design("walls/wall_marble_panelled")
def wall_marble_panelled():
    body = [bx("core", -1.5, 1.5, .34, 2.84, -.25, .25, MAR)]
    frames, inlay, green, red = [], [], [], []
    for i, x in enumerate((-1, 0, 1)):
        body.append(bx(f"sink{i}", x-.36, x+.36, .56, 2.12, .205, .35, MAR_D, .03, mode="sub", mirror="z"))
        body.append(bx(f"field{i}", x-.29, x+.29, .63, 2.05, .18, .228, MAR, .04, mirror="z"))
        frames += [grp(f"m{i}", [bx("o", x-.39, x+.39, .53, 2.15, .235, .285, MAR_L, .1), bx("i", x-.36, x+.36, .56, 2.12, .1, .4, MAR_L, mode="sub")], mirror="z")]
        inlay += [grp(f"l{i}", [bx("o", x-.245, x+.245, .68, 2.0, .20, .238, BLACK), bx("i", x-.222, x+.222, .703, 1.977, .1, .4, BLACK, mode="sub")], mirror="z")]
    inlay += [bx(f"band_line{j}", -1.5, 1.5, y, y+.025, .235, .262, BLACK, mirror="z") for j, y in enumerate((2.27, 2.70))]
    # flower band: eight flowers a tile, a leaf pair between them
    pitch = .375
    for i in range(8):
        x = -1.5+pitch*(i+.5)
        petals = [grp(f"pt{k}", [ball("p", [0, .082, 0], [.07, .11, .05], MAR_L)], at=R([x, 2.495, .252]), rotate=[0, 0, 60*k]) for k in range(6)]
        body += [grp(f"fl{i}", petals, mirror="z")]
        red += [disc(f"eye{i}", x, 2.495, .042, .235, .292, "#9c3f36", round=.4, mirror="z")]
    for i in range(9):
        x = -1.5+pitch*i
        lv = [ball(f"lv{s}", [r4(x), r4(2.495+s*.075), .248], [.06, .14, .034], "#4f7a52", mirror="z") for s in (1, -1)]
        green += [grp(f"leaves{i}", lv+[ball("bud", [r4(x), 2.495, .25], [.075, .05, .034], "#4f7a52", mirror="z")])]
    green = [grp("g", green+[bx("ends", -1.5, 1.5, 0, 3, -.4, .4, "#4f7a52", mode="intersect")])]
    sh = body+frames+foot(-1.5, 1.5, MAR, MAR_L)+coping(-1.5, 1.5, MAR, MAR_L)
    about = ("Mass: a white marble wall 3 x 3 x .5 m. Cut: three tall sunk panels in both faces with raised centre fields and moulded frames. Added: thin black inlay outlines and lines, a band of carved six-petal flowers with red eyes and green leaves. Ends flat.")
    return about, tags("wall", ["marble wall", "panelled wall", "white palace wall", "inlaid wall", "mughal wall"], "ground",
                       {"Marble": CARVED("marble"), "Stone_black": M("marble"), "Stone_red": M("jasper") if False else M("marble"), "Stone_green": M("marble")}, setting=["palace", "temple"], sockets=walls()), \
        [L("Marble", sh, .4), L("Stone_black", inlay, .3), L("Stone_red", red, .3), L("Stone_green", green, .3)]

@design("walls/wall_plaster_blue")
def wall_plaster_blue():
    B, BD, BL = "#6f94b8", "#4f7296", "#86a8c8"
    body = [bx("core", -1.5, 1.5, .1, 2.86, -.25, .25, B)]
    rn = random.Random(5)
    niches = []
    for i, x in enumerate((-.8, 0, .8)):
        body.append(pointed(f"niche{i}", .16, 1.55, .25, 1.30, .30, BD, x=x, z=.25, mode="sub"))
        body.append(pointed(f"niche_b{i}", .16, 1.55, .25, 1.30, .30, BD, x=x, z=-.25, mode="sub"))
        niches.append(grp(f"rim{i}", [pointed("o", .21, 1.55, .32, 1.26, .09, BL, z=.245), pointed("i", .16, 1.55, .25, 1.30, .3, BL, z=.25, mode="sub")], at=[x, 0, 0]))
        niches.append(bx(f"sill{i}", x-.24, x+.24, 1.25, 1.305, .2, .325, BL, .1))
    body += [grp("rims", niches, mirror="z")]
    body += [bx("cap", -1.5, 1.5, 2.83, 2.93, -.30, .30, BL), cyl("cap_round", [0, 2.93, 0], .09, 3.0, BL, axis="x"), bx("cap_body", -1.5, 1.5, 2.9, 2.96, -.20, .20, BL, .2),
             bx("cap_cut", -1.6, 1.6, 3.0, 3.3, -.4, .4, BL, mode="sub")]
    stone = [bx("plinth", -1.5, 1.5, 0, .14, -.33, .33, BUFF_D)]
    T = [BUFF, BUFF_D, "#b69773", "#cdae88"]
    for row, (y0, y1, xs) in enumerate(((.13, .37, [-1.5, -1.0, -.38, .2, .82, 1.5]), (.36, .53, [-1.5, -1.2, -.72, -.1, .5, 1.1, 1.5]))):
        for i in range(len(xs)-1):
            d = .31-.03*row+rn.uniform(-.008, .012)
            stone.append(bx(f"s{row}_{i}", xs[i]+.006, xs[i+1]-.006, y0, y1+rn.uniform(-.03, .02), -d, d, T[rn.randrange(4)], .12 if 0 < i < len(xs)-2 else 0))
    stone.append(bx("fill", -1.5, 1.5, .1, .42, -.265, .265, BUFF_J))
    about = ("Mass: a blue lime plaster wall 3 x 3 x .5 m Cut: three small pointed lamp niches in both faces, with raised rims and sills. Added: a foot of worn buff stones in two courses, a rounded plaster coping. Ends flat.")
    return about, tags("wall", ["blue wall", "plaster wall", "painted wall", "house wall", "lamp niche wall"], "ground", {"Plaster": M("plaster", finish=["painted"]), "Stone": M("sandstone")}, setting=["home", "town", "village"], sockets=walls()), \
        [L("Plaster", body, .92), L("Stone", stone, .9)]

@design("walls/wall_arcaded_blind")
def wall_arcaded_blind():
    body = [bx("core", -1.5, 1.5, .34, 2.44, -.21, .21, BUFF)]
    face = [bx("front_pl", -1.5, 1.5, .34, 2.44, .2, .25, BUFF_L), bx("back_pl", -1.5, 1.5, .34, 2.44, -.25, -.2, BUFF_L)]
    for i, x in enumerate((-1, 0, 1)):
        face.append(bx(f"panel{i}", x-.42, x+.42, .42, 2.30, .19, .4, BUFF_D, mode="sub", mirror="z"))
    ys = [.66, .94, 1.22, 1.50, 1.78, 2.06]
    joints = [bx(f"bed{k}", -1.45, 1.45, y, y+.012, .175, .2, BUFF_J, mode="sub", mirror="z") for k, y in enumerate(ys)]
    for k in range(len(ys)+1):
        xs = [x+o for x in (-1, 0, 1) for o in ((-.14, .14) if k % 2 else (0,))]
        y0_, y1_ = ([.42]+ys)[k], (ys+[2.30])[k]
        joints += [bx(f"hd{k}_{m}", x, x+.012, y0_, y1_, .175, .2, BUFF_J, mode="sub", mirror="z") for m, x in enumerate(xs)]
    frames = []
    for i, x in enumerate((0, 1)):
        a, y0, h = .31, 1.56, .42
        frames.append(grp(f"rim{i}", [cusped("o", a+.05, y0, h+.08, .42, 4, .10, BUFF_L), cusped("i", a-.005, y0, h, .0, 4, .4, BUFF_L, mode="sub"),
                                      bx("clip", -.44, .44, .42, 2.30, -.4, .4, BUFF_L, mode="intersect")], at=[x, 0, .2]))
        for sg in (1, -1):
            frames.append(bx(f"impost{i}{sg}", x+sg*.35-.05, x+sg*.35+.05, y0-.08, y0-.02, .19, .285, BUFF_L, .2))
    frames = [grp("frames", frames, mirror="xz")]
    mer = [battlement(f"mer{i}", -1.5+.3*(i+.5), 2.58, .25, .42, .24, BUFF, BUFF_D) for i in range(10)]
    sh = body+face+joints+frames+foot(-1.5, 1.5, BUFF_D, BUFF)+[bx("cop_low", -1.5, 1.5, 2.43, 2.50, -.29, .29, BUFF_L), bx("cop", -1.5, 1.5, 2.50, 2.59, -.32, .32, BUFF, .02), *mer]
    about = ("Mass: a buff sandstone wall 3 x 3 x .5 m. Cut: three framed panels in both faces, each with a blind cusped arch outlined by a raised rim with impost blocks. Added: moulded plinth, coping, ten leaf shaped merlons with slots. Ends flat.")
    return about, tags("wall", ["arched wall", "cusped arch wall", "battlement wall", "palace wall", "blind arcade"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "fortress"], sockets=walls()), [L("Stone", sh, .85)]

@design("walls/wall_fort_red")
def wall_fort_red():
    T = [RED, RED, "#9d5044", "#b36253"]
    low = ashlar("b", -1.5, 1.5, [.6, 1.06, 1.52, 1.98, 2.44, 2.9, 3.36, 3.82, 4.28], 1.0, .75, T, RED_J, 11)
    cuts = [bx(f"slit{i}", -1.5+.375*(i+.5)-.028, -1.5+.375*(i+.5)+.028, 4.45, 4.85, .2, .8, "#3a211d") for i in range(8)]
    sh = [grp("body", low),
          bx("step0", -1.5, 1.5, 0, .22, -.64, .66, RED_D), bx("step1", -1.5, 1.5, .22, .42, -.57, .59, RED), bx("step2", -1.5, 1.5, .42, .62, -.52, .54, RED_D),
          bx("foot_joint", -.008, .008, 0, .22, .6, .8, RED_J, mode="sub"), bx("foot_joint2", .742, .758, 0, .22, .6, .8, RED_J, mode="sub", mirror="x"),
          bx("upper", -1.5, 1.5, 4.28, 5.0, -.5, .5, RED),
          bx("band_low", -1.5, 1.5, 4.24, 4.34, -.55, .55, RED_L), bx("band_top", -1.5, 1.5, 4.96, 5.06, -.55, .58, RED_L),
          bx("parapet", -1.5, 1.5, 5.0, 5.32, .14, .50, RED), bx("back_curb", -1.5, 1.5, 5.0, 5.2, -.5, -.36, RED_D),
          grp("slits", cuts, mode="sub")]
    sh += [battlement(f"mer{i}", -1.5+.5*(i+.5), 0, .42, .72, .36, RED, RED_D) for i in range(6)]
    for q in sh[-6:]: q["at"] = [q["at"][0], 5.28, .32]
    about = ("Mass: a red sandstone fort wall 3 m long, 6 m high and 1 m thick, so that it has a walkway at 5 m behind a parapet. Block courses, three stepped plinth courses, two bands. Cut: eight arrow slits under the walk. Added: six leaf shaped merlons with slots, a back curb. Ends flat.")
    return about, tags("wall", ["fort wall", "rampart", "castle wall", "battlements", "fortress wall"], "ground", {"Stone": M("sandstone")}, setting=["fortress", "palace"], sockets=walls()), [L("Stone", sh, .85)]

@design("posts/post_corner_indian")
def post_corner_indian():
    H = .39
    sh = [sq("foot_base", 0, .17, .47, RED_D, 0), sq("foot_fillet", .17, .22, .44, RED, 0), sq("foot_roll", .22, .325, .455, RED_D, .5), sq("foot_neck", .32, .38, .415, RED, 0),
          sq("shaft", .36, 2.84, H, RED, 0)]
    cuts = [grp(f"face{i}", [bx("sink", -.25, .25, .55, 2.02, H-.045, H+.2, RED_D, .02), bx("sink2", -.25, .25, 2.40, 2.72, H-.045, H+.2, RED_D, .02)], rotate=[0, 90*i, 0]) for i in range(4)]
    cuts += [sq(f"joint{i}", y, y+.012, .5, RED_J, 0) for i, y in enumerate((.96, 1.58))]
    cuts[-2:] = [grp(f"j{i}", [sq("o", y, y+.012, .6, RED_J, 0), sq("i", y-.1, y+.1, H-.014, RED_J, 0, mode="sub")]) for i, y in enumerate((.96, 1.58))]
    sh.append(grp("cuts", cuts, mode="sub"))
    for i in range(4):
        sh.append(grp(f"deco{i}", [pointed("leaf", .15, 1.70, .24, .70, .05, RED_L, z=H-.035), pointed("leaf_in", .085, 1.66, .15, .82, .05, RED_D, z=H-.005, mode="sub"),
                                   ball("bud", [0, 1.30, H-.025], [.11, .30, .07], RED_L),
                                   *[grp(f"pt{k}", [ball("p", [0, .062, 0], [.06, .09, .045], RED_L)], at=[0, 2.56, H-.035], rotate=[0, 0, 60*k]) for k in range(6)],
                                   disc("eye", 0, 2.56, .032, H-.05, H-.005, RED, round=.4)], rotate=[0, 90*i, 0]))
    sh += [sq("string_low", 2.165, 2.21, .41, RED_D, 0), sq("string", 2.2, 2.27, .44, RED_L, 0),
           sq("cop_neck", 2.80, 2.86, .42, RED_L, 0), sq("cop_bead", 2.855, 2.89, .445, RED, .6), sq("corona", 2.89, 2.98, .475, RED, .02), sq("cop_top", 2.98, 3.03, .43, RED_L, 0),
           turned("dome", [(0, 3.02), (.27, 3.021), (.27, 3.055), (.20, 3.07), (0, 3.071)], RED_D),
           petal_ring("cup", 12, 3.05, .17, .14, .17, .055, RED, RED_L, tilt=28),
           turned("bud", [(0, 3.06), (.15, 3.07), (.205, 3.14), (.20, 3.20), (.15, 3.27), (.075, 3.33), (.035, 3.37), (.045, 3.40), (0, 3.44)], RED_L),
           grp("ribs", [grp(f"r{i}", [cyl("c", [0, 3.24, .218], .012, .3, RED_D, rotate=[-22, 0, 0])], rotate=[0, 30*i, 0]) for i in range(12)], mode="sub")]
    about = ("Mass: a square red sandstone pier .85 wide with the wall's plinth, string course and coping. Cut: sunk panels on all four faces and two joints. Carved: a pointed leaf with a bud and a rosette on every face. Top: a lotus cup of petals holding a ribbed bud.")
    return about, tags("corner_post", ["stone pier", "corner pillar", "sandstone post", "wall post", "pillar"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"], sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}), [L("Stone", sh, .85)]

# ================================================================ columns
@design("orders/column_fluted_red")
def column_fluted_red():
    sh = [sq("plinth", 0, .24, .34, RED, .02),
          turned("torus", [(0, .23), (.28, .231), (.31, .27), (.31, .31), (.28, .35), (.25, .36), (.235, .37), (.235, .40), (.265, .42), (.265, .45), (.235, .475), (0, .476)], RED_D),
          fluted("shaft", .46, 3.0, .235, 16, RED, RED_D, taper=.08),
          turned("foot_band", [(0, .46), (.232, .461), (.232, .50), (.222, .52), (0, .521)], RED),
          grp("reeds", [grp(f"d{i}", [ball("drop", [0, 0, .218], [.07, .13, .035], RED_L)], at=[0, .545, 0], rotate=[0, r4(360*i/16+11.25), 0]) for i in range(16)]),
          turned("neck", [(0, 2.96), (.205, 2.961), (.235, 2.99), (.235, 3.02), (.205, 3.04), (.205, 3.09), (.24, 3.11), (.285, 3.17), (.30, 3.22), (0, 3.221)], RED_D),
          sq("abacus", 3.21, 3.33, .31, RED, .02), sq("top", 3.32, 3.40, .34, RED_L, .02)]
    about = ("Mass: a turned red sandstone column 3.4 m high on a square plinth. Base: two torus mouldings. Shaft: sixteen straight flutes, slightly tapering, with a ring of hanging leaf tips at its foot. Cap: a necking, a cushion and a plain square two step abacus that takes brackets or beams.")
    return about, tags("column", ["fluted column", "red pillar", "sandstone column", "temple column", "palace column"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("orders/base_octagon")
def base_octagon():
    A = 22.5
    sh = [octa("step0", 0, .10, .345, RED), octa("step1", .095, .14, .32, RED_D), octa("die", .14, .50, .275, RED),
          octa("ledge", .50, .535, .30, RED_D),
          turned("roll0", [(0, .53), (.25, .531), (.29, .555), (.29, .575), (.25, .60), (0, .601)], RED),
          turned("roll1", [(0, .60), (.23, .601), (.27, .625), (.27, .645), (.23, .668), (0, .669)], RED_D),
          octa("stub", .66, .90, .215, RED)]
    face = .275*math.cos(math.radians(A))
    for i in range(8):
        a = 45*i
        sh.append(grp(f"leaf{i}", [
            grp("rim", [pointed("o", .097, .30, .19, .175, .04, RED_L, z=face+.006), pointed("i", .072, .30, .145, .20, .1, RED_L, z=face+.008, mode="sub")]),
            ball("mid", [0, .30, face+.002], [.038, .20, .038], RED_L),
            *[ball(f"side{s}{k}", [r4(s*x), y, face+.002], [.03, .09, .03], RED_L, rotate=[0, 0, r4(-s*r)]) for s in (1, -1) for k, (x, y, r) in enumerate(((.032, .265, 40), (.042, .215, 70)))],
            ball("finial", [0, .488, face+.003], [.035, .05, .032], RED_L)], rotate=[0, a, 0]))
    fs = .215*math.cos(math.radians(A))
    for i in range(8):
        sh.append(grp(f"sunk{i}", [pointed("s", .052, .79, .085, .70, .024, RED_D, z=fs)], rotate=[0, 45*i, 0], mode="sub"))
    about = ("Mass: an eight sided stone base: two plinth steps, a die, a ledge, two round rolls and the stub of an eight sided shaft. Carved on each of the eight faces: a raised pointed arch leaf with a heart, curling side leaves and a bud at its tip; a sunk pointed panel on each shaft face.")
    return about, tags("column_base", ["octagonal base", "pillar base", "pedestal", "column foot", "stone base"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("orders/capital_lotus_marble")
def capital_lotus_marble():
    sh = [turned("neck", [(0, 0), (.19, .001), (.19, .19), (0, .191)], MAR),
          turned("astragal", [(0, .18), (.21, .181), (.24, .205), (.24, .225), (.21, .25), (0, .251)], MAR_L),
          turned("bell", [(0, .24), (.19, .241), (.19, .33), (.205, .40), (.235, .47), (.28, .54), (.33, .60), (.345, .63), (0, .631)], MAR_D),
          petal_ring("small", 16, .245, .20, .115, .17, .055, MAR, MAR_L, tilt=24),
          petal_ring("big", 8, .31, .205, .24, .37, .07, MAR, MAR_L, tilt=22),
          petal_ring("between", 8, .34, .19, .17, .33, .05, MAR_D, MAR, tilt=24, turn=22.5),
          sq("abacus_low", .615, .665, .37, MAR, .02), sq("abacus_step", .66, .70, .41, MAR_L, 0), sq("abacus", .70, .80, .45, MAR, .02)]
    about = ("Mass: a marble capital: a short neck of shaft, a round astragal, a flaring bell and a square stepped abacus. Carved: a lower ring of sixteen small lotus petals, eight large petals with raised rims and curled tips and eight more behind them.")
    return about, tags("capital", ["lotus capital", "marble capital", "column top", "pillar head", "lotus column head"], "surface", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

@design("orders/column_mughal")
def column_mughal():
    vase = [(0, .48), (.21, .481), (.265, .52), (.31, .60), (.325, .69), (.31, .77), (.26, .84), (.215, .89), (.20, .91), (0, .911)]
    sh = [sq("plinth", 0, .26, .34, MAR, .02),
          turned("foot", [(0, .25), (.27, .251), (.295, .29), (.27, .33), (.21, .39), (.175, .43), (.175, .47), (.215, .485), (0, .486)], MAR_D),
          petal_ring("footleaf", 12, .255, .245, .15, .17, .055, MAR, MAR_L, tilt=-24),
          turned("vase", vase, MAR_D),
          petal_ring("vaseleaf", 12, .52, .285, .165, .36, .05, MAR, MAR_L, tilt=1, tip=False),
          turned("collar", [(0, .90), (.23, .901), (.265, .925), (.265, .945), (.23, .97), (0, .971)], MAR_L),
          fluted("shaft", .96, 2.92, .225, 12, MAR, MAR_D, fr=.048, taper=.14),
          petal_ring("shaftleaf", 12, .965, .206, .106, .24, .04, MAR, MAR_L, tilt=1),
          turned("neck", [(0, 2.90), (.20, 2.901), (.23, 2.93), (.23, 2.95), (.195, 2.975), (.19, 3.04), (.21, 3.06), (0, 3.061)], MAR_L),
          turned("cup", [(0, 3.05), (.17, 3.051), (.20, 3.10), (.26, 3.17), (.29, 3.22), (0, 3.221)], MAR_D),
          petal_ring("capleaf", 12, 3.06, .175, .14, .19, .045, MAR, MAR_L, tilt=30),
          sq("abacus", 3.21, 3.32, .31, MAR, .02), sq("top", 3.31, 3.40, .34, MAR_L, .02)]
    about = ("Mass: a white marble baluster column 3.4 m high on a square plinth. Base: a ring of down turned leaves, a swelling vase wrapped in upright acanthus leaves, a collar. Shaft: twelve flutes, tapering, with pointed leaves at its foot. Cap: a necking, a leaf cup and a square abacus.")
    return about, tags("column", ["marble column", "baluster column", "white pillar", "mughal column", "palace column"], "ground", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

# ================================================================ PART 2: capitals, brackets
def ringz(n, x, y, ro, ri, z0, z1, c, gap=None, **k):
    """A flat ring facing z; gap=(dx, dy, r) bites a piece out, which makes a scroll."""
    kids = [disc("o", 0, 0, ro, z0, z1, c), disc("i", 0, 0, ri, z0-.3, z1+.3, c, mode="sub")]
    if gap: kids.append(disc("gap", gap[0], gap[1], gap[2], z0-.3, z1+.3, c, mode="sub"))
    return grp(n, kids, at=R([x, y, 0]), **k)
def cx(n, y, z, r, x0, x1, c, **k): return cyl(n, R([(x0+x1)/2, y, z]), r4(r), r4(x1-x0), c, axis="x", **k)

@design("orders/capital_brackets")
def capital_brackets():
    C, CL_, CD = BUFF, BUFF_L, BUFF_D
    core = [sq("shaft", 0, .28, .17, C, .02), sq("fillet", .27, .30, .19, CD, 0), sq("collar", .29, .34, .21, CL_, .05), sq("neck", .33, .73, .165, C, 0),
            grp("rebate", [box("r", [.17, .14, .17], [.07, .3, .07], CD, mirror="xz")], mode="sub")]
    arm = [grp("web", [bx("block", .14, .41, .34, .70, -.085, .085, C), disc("hollow", .47, .31, .23, -.2, .2, C, mode="sub")]),
           disc("roll", .385, .60, .095, -.10, .10, CL_, round=.1), disc("roll_low", .215, .39, .068, -.095, .095, CL_, round=.1),
           grp("eyes", [ringz("a", .385, .60, .068, .050, .082, .2, CD, gap=(-.06, .0, .03)), ringz("a2", .378, .60, .034, .018, .082, .2, CD, gap=(.03, .0, .02)), ringz("b", .215, .39, .046, .030, .078, .2, CD, gap=(.04, .02, .02)),
                         ringz("sweep", .47, .31, .29, .268, .07, .2, CD), ringz("sweep2", .47, .31, .33, .312, .07, .2, CD)], mode="sub", mirror="z"),
           bx("step1", .12, .47, .69, .735, -.10, .10, CL_), bx("step2", .12, .515, .73, .775, -.12, .12, C), bx("step3", .12, .55, .77, .80, -.13, .13, CD),
           turned("drop", [(0, .55), (.018, .56), (.045, .60), (.02, .625), (.035, .645), (.05, .66), (.05, .70), (0, .701)], CL_)]
    arm[-1] = grp("drop_at", [arm[-1]], at=[.47, 0, 0])
    sh = core+[grp(f"arm{i}", arm, rotate=[0, 90*i, 0]) for i in range(4)]
    sh += [bx("beam_x", -.55, .55, .795, .875, -.15, .15, CL_, .02), bx("beam_z", -.15, .15, .795, .875, -.55, .55, CL_, .02), sq("centre", .71, .80, .21, C, .02)]
    about = ("Mass: a square shaft stub with rebated corners and a moulded collar. Four scroll brackets, one to each side, with a hollow underside, two curls with sunk eyes, stepped bearing blocks and a hanging bud. On top a cross of two bearing slabs for beams both ways.")
    return about, tags("capital", ["bracket capital", "scroll capital", "pillar head", "column top", "beam support"], "surface", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("brackets/bracket_wood_carved")
def bracket_wood_carved():
    W, WL, WD = TEAK, TEAK_L, TEAK_D
    T = .05
    def arc(t): return (.62-.49*cos(t), .14+.55*sin(t))          # (z, y) of the soffit
    brace = [bx("web", -T, T, .14, .83, .07, .64, W),
             cx("void", .14, .66, .47, -.2, .2, W, mode="sub"), bx("void_low", -.2, .2, 0, .20, .25, .9, W, mode="sub")]
    for i, t in enumerate((12, 34, 56, 78)):
        z, y = .66-.47*cos(t), .14+.47*sin(t)
        brace.append(cx(f"lobe{i}", y, z, .098, -.2, .2, W, mode="sub"))
    trim = [grp("plate", [bx("wall", -.085, .085, 0, .90, 0, .085, W, .03), bx("wall_face", -.05, .05, .08, .80, .07, .10, WD)]),
            bx("beam", -.085, .085, .82, .90, 0, .76, W, .03), bx("beam_top", -.11, .11, .875, .91, 0, .78, WL, .05), bx("beam_low", -.065, .065, .79, .83, 0, .70, WL, .1),
            bx("foot", -.095, .095, .0, .06, 0, .13, WL, .1), bx("step", -.075, .075, .14, .20, .05, .22, WL, .1)]
    def bud(n, z, y, s):
        return grp(n, [turned("b", [(0, 0), (.022*s, .006), (.02*s, .03*s), (.055*s, .055*s), (.062*s, .085*s), (.035*s, .11*s), (.03*s, .125*s), (.055*s, .14*s), (.055*s, .165*s), (.03*s, .17*s), (.03*s, .21*s), (0, .211*s)], WL)], at=R([0, y, z]))
    carve = []
    for i, (z, y, r, gx, gy) in enumerate(((.20, .66, .098, .05, -.05), (.37, .725, .065, -.04, -.04), (.165, .50, .062, .03, .045), (.50, .75, .04, -.02, -.025), (.135, .385, .04, .02, .03))):
        carve.append(grp(f"curl{i}", [cx("o", 0, 0, r, -T-.022, T+.022, WL), cx("i", 0, 0, r*.66, -.2, .2, WL, mode="sub"), cx("g", gy, gx, r*.55, -.2, .2, WL, mode="sub")], at=R([0, y, z])))
        carve.append(cx(f"dot{i}", y, z, r*.33, -T-.016, T+.016, WL, round=.2))
    pts = [(.66-.47*cos(t), .14+.47*sin(t)) for t in (12, 34, 56, 78)]
    lip = grp("lip", [cx("o", .14, .66, .515, -T-.02, T+.02, WL), *[cx(f"lo{i}", y, z, .128, -T-.02, T+.02, WL) for i, (z, y) in enumerate(pts)],
                      cx("i", .14, .66, .47, -.3, .3, WL, mode="sub"), *[cx(f"li{i}", y, z, .098, -.3, .3, WL, mode="sub") for i, (z, y) in enumerate(pts)],
                      bx("clip", -.2, .2, .20, .83, .085, .66, WL, mode="intersect")])
    carve.append(lip)
    carve.append(grp("piercing", [cx(f"h{i}", y, z, r, -.3, .3, WD) for i, (z, y, r) in enumerate(((.285, .775, .026), (.135, .735, .03), (.135, .585, .024), (.46, .775, .022), (.13, .45, .02)))], mode="sub"))
    buds = [bud("bud_end", .68, .60, 1.05), bud("bud_low", .17, .03, .8)]
    sh = [grp("brace", brace), *trim, *carve, *buds]
    about = ("Mass: a wall plate, a projecting top beam and a brace between them, back on z 0, looking out along +z. Cut: the brace soffit is a quarter round with four lobes. Carved: raised curls on both sides of the web. Added: a turned hanging bud under the beam end and one at the foot.")
    return about, tags("bracket", ["wooden bracket", "corbel", "brace", "shelf bracket", "eave support"], "wall", {"Wood": CARVED("teak")}, setting=["home", "palace", "temple"]), [L("Wood", sh, .65)]

# ================================================================ doors
@design("doors/doorway_marble_pointed")
def doorway_marble_pointed():
    a, y0, h = .70, 1.68, .86
    def arch(n, g, z0, z1, c, **k): return pointed(n, a+g, y0, h+g*1.25, 0 if n == "o" else -.1, z1-z0, c, z=(z0+z1)/2, **k)
    body = [bx("frame", -1.08, 1.08, 0, 2.80, -.32, .32, MAR), arch("opening", 0, -.6, .6, MAR, mode="sub")]
    body += [bx("field", -.93, .93, 0, 2.66, .297, .4, MAR_D, mode="sub", mirror="z"), grp("arch_band", [arch("o", .17, -.32, .32, MAR), arch("i", 0, -.6, .6, MAR, mode="sub")]),
             grp("arch_bead", [arch("o", .115, -.35, .35, MAR_L), arch("i", .055, -.6, .6, MAR_L, mode="sub")]),
             grp("arch_lip", [arch("o", .03, -.336, .336, MAR_L), arch("i", -.012, -.6, .6, MAR_L, mode="sub")])]
    deco = []
    for s in (1, -1):
        petals = [grp(f"p{k}", [ball("p", [0, .062, 0], [.052, .095, .05], MAR_L)], rotate=[0, 0, 45*k]) for k in range(8)]
        deco.append(grp(f"rose{s}", petals+[disc("eye", 0, 0, .035, -.02, .04, MAR)], at=[s*.68, 2.43, .30]))
    deco.append(ball("tip", [0, y0+h+.15, .32], [.085, .17, .08], MAR_L))
    jamb = [bx("edge", .93, 1.08, 0, 2.80, .29, .345, MAR_L, .1), cyl("colonnette", [.80, .94, .315], .05, 1.42, MAR_L), bx("col_base", .73, .90, 0, .24, .25, .375, MAR, .1),
            cyl("col_ring", [.80, .29, .315], .068, .06, MAR, round=.5), cyl("col_ring2", [.80, 1.57, .315], .066, .05, MAR, round=.5), bx("col_cap", .72, .89, 1.63, 1.72, .25, .375, MAR, .1),
            bx("plinth", .70, 1.11, 0, .38, .2, .36, MAR_D, .03)]
    deco += [grp("jambs", [grp("right", jamb, mirror="x")]), bx("head_edge", -1.08, 1.08, 2.66, 2.75, .29, .345, MAR_L, .1)]
    sh = body+[grp("faces", deco, mirror="z"), bx("cornice", -1.14, 1.14, 2.80, 2.86, -.33, .33, MAR_L, .05), bx("cornice_top", -1.17, 1.17, 2.855, 2.91, -.345, .345, MAR, .05)]
    about = ("Mass: a white marble frame .6 m deep. Cut: a pointed arch opening 1.4 wide and 2.54 high, sunk spandrel field. Added: a stepped arch moulding with beads and a bud at the apex, two eight petal rosettes, jamb colonnettes with bases and capitals, a cornice. Both faces alike.")
    return about, tags("door", ["marble doorway", "pointed arch door", "archway", "mughal arch", "doorway"], "opening", {"Marble": CARVED("marble")}, setting=["palace", "temple"],
                       cut={"shape": "pointed", "at": [0, 0, 0], "size": [1.74, 2.70], "rise": 1.02}), [L("Marble", sh, .4)]

@design("doors/door_haveli_blue")
def door_haveli_blue():
    F, FL, FD = "#2f5a86", "#4a7aa6", "#25476b"; P, PL, PD = "#3f86b4", "#56a0c8", "#2c6288"
    fr = [bx("jamb", .60, .80, 0, 2.14, -.30, .30, F, .02), bx("head", -.80, .80, 1.98, 2.17, -.30, .30, F, .02)]
    face = [bx("outer_bead", .755, .805, .24, 2.14, .27, .325, FL, .2), bx("inner_bead", .60, .65, .24, 2.03, .27, .32, FL, .2),
            bx("block", .585, .825, 0, .38, .2, .36, FD, .05), bx("corner", .585, .825, 1.975, 2.21, .25, .335, FD, .05)]
    for i in range(8):
        face.append(ball(f"leaf{i}", [.703, .40+i*.20, .29], [.085, .15, .055], FL))
        face.append(ball(f"bead{i}", [.703, .50+i*.20, .29], [.05, .05, .05], FL))
    for c_, x, y in (("corner", .705, 2.093),):
        face += [ringz(f"ro_{c_}", x, y, .085, .055, .32, .35, FL), disc("boss", x, y, .03, .31, .355, FL, round=.3)]
    head = [bx("head_bead", -.60, .60, 2.03, 2.065, .27, .32, FL, .2)]
    head += [ball(f"tooth{i}", [-.50+i*.125, 2.115, .29], [.085, .085, .055], FL) for i in range(9)]
    fr += [grp("fronts", [grp("side", face, mirror="x"), *head], mirror="z"), grp("jr", [bx("jm", .60, .80, 0, 2.14, -.30, .30, F, .02)], mirror="x"),
           bx("cornice", -.86, .86, 2.16, 2.22, -.32, .32, FL, .1), bx("cornice_top", -.90, .90, 2.215, 2.28, -.345, .345, F, .1)]
    fr = [q for q in fr if q["name"] != "jamb"]
    def leaf(s):
        x0, x1 = (.004, .606) if s > 0 else (-.606, -.004); xm = (x0+x1)/2
        wood = [bx("leaf", x0, x1, .005, 1.985, .02, .09, P, .02)]
        wood += [bx(f"joint{i}", x0+.2*i-.005, x0+.2*i+.005, 0, 2, .078, .2, PD, mode="sub") for i in (1, 2)]
        wood += [bx(f"rail{i}", x0+.012, x1-.012, y, y+.10, .085, .112, PL, .2) for i, y in enumerate((.16, .68, 1.30, 1.80))]
        iron = [ball(f"stud{i}_{j}", [r4(x0+.10+.2*j), y+.05, .112], [.055, .055, .045], "#55585c") for i, y in enumerate((.16, .68, 1.30, 1.80)) for j in range(3)]
        hx = .07*s
        iron += [ringz("ring_plate", hx, 1.05, .045, .0, .085, .105, BRASS), ringz("ring", hx, .99, .055, .035, .10, .122, BRASS)]
        if s > 0:
            iron += [ringz("staple", .06, 1.93, .035, .015, .085, .12, BRASS)]
            for i in range(5):
                y = 1.875-.062*i
                iron.append(ringz(f"link{i}", .06, y, .040, .018, .10, .122, BRASS) if i % 2 == 0 else bx(f"link{i}", .048, .072, y-.04, y+.04, .088, .112, BRASS, .5))
        return wood, iron
    wl, il = leaf(-1); wr, ir = leaf(1)
    about = ("Mass: a carved frame .6 m deep round an opening 1.2 x 1.98, painted deep blue: leaf and bead chains on the jambs, rosettes in the corner blocks, a row of bosses on the head, a stepped cornice. Two plank leaves in lighter blue with rails and iron studs, brass ring pulls and a chain latch.")
    lay = {"Wood": M("teak", finish=["painted"]), "Wood_leaf_l": M("lumber", finish=["painted"]), "Wood_leaf_r": M("lumber", finish=["painted"]), "Metal_leaf_l": M("iron"), "Metal_leaf_r": M("brass")}
    parts = {"leaf_l": {"layers": ["Wood_leaf_l", "Metal_leaf_l"], "joint": "hinge", "pivot": [-.6, 0, .05], "axis": [0, 1, 0]},
             "leaf_r": {"layers": ["Wood_leaf_r", "Metal_leaf_r"], "joint": "hinge", "pivot": [.6, 0, .05], "axis": [0, 1, 0]}}
    return about, tags("door", ["blue door", "haveli door", "plank door", "painted door", "wooden door"], "opening", lay, setting=["home", "town", "village"], parts=parts,
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.38, 2.08]}), \
        [L("Wood", fr, .6), L("Wood_leaf_l", wl, .6), L("Wood_leaf_r", wr, .6), L("Metal_leaf_l", il, .45, .8), L("Metal_leaf_r", ir, .35, .8)]

# ================================================================ jali screens and windows
def bars(n, ang, pitch, count_, w, z0, z1, c, ln=2.4):
    """Family of parallel bars in the xy plane at `ang` degrees, centred on the origin."""
    return grp(n, [box("bar", [0, 0, r4((z0+z1)/2)], R([ln, w, z1-z0]), c, repeat=lin(1, count_, 1, 0, pitch, 0))], rotate=[0, 0, ang])
def star_jali(x0, x1, y0, y1, d, c, cl):
    """Star and hexagon lattice (three bar families that never meet in one point)."""
    p = .21; w = .028; ax = 2*p/math.sqrt(3); ym = (y0+y1)/2
    star = grp("star", [box(f"sp{k}", [0, 0, 0], R([p+.01, w*.62, d*.7]), cl, rotate=[0, 0, a]) for k, a in enumerate((30, 90, 150))]+[grp("hex", [S("polygon", "h", [0, 0, 0], R([.085, d*.9, .085]), c, points=6, axis="z")])])
    kids = [grp("stars_a", [star], at=[0, r4(ym), 0], repeat=lin(5, 5, 1, ax, 2*p, 0)), grp("stars_b", [star], at=[0, r4(ym), 0], repeat=lin(6, 4, 1, ax, 2*p, 0)),
            grp("web", [bars("h", 0, p, 12, w, -d/2, d/2, c), bars("a", 60, p, 12, w, -d/2+.004, d/2-.004, cl), bars("b", 120, p, 12, w, -d/2+.008, d/2-.008, c)], at=[0, r4((y0+y1)/2), 0]),
            bx("clip", x0, x1, y0, y1, -d, d, c, mode="intersect")]
    return grp("jali", kids)
def flower_jali(x0, x1, y0, y1, d, c, cl, p=.30):
    ym = (y0+y1)/2; nx = int(round((x1-x0)/p))+1; ny = int(round((y1-y0)/p))+1; w = .024
    rep_ = lin(nx, ny, 1, p, p, 0); rose = []
    for k, (u, v) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        rose.append(ball(f"p{k}", R([u*.052, ym+v*.052, 0]), R([.076 if u else .042, .076 if v else .042, d*.95]), cl, repeat=rep_))
        sx, sy = (1, 1, -1, -1)[k], (1, -1, 1, -1)[k]
        rose.append(ball(f"q{k}", R([sx*.034, ym+sy*.034, 0]), R([.046, .046, d*.8]), cl, repeat=rep_))
    rose.append(disc("eye", 0, ym, .024, -d*.55, d*.55, c, round=.2, repeat=rep_))
    rose.append(disc("knot", 0, ym, .036, -d*.45, d*.45, cl, round=.2, repeat=lin(nx-1, ny-1, 1, p, p, 0)))
    web = [bars("h", 0, p, ny, w, -d*.36, d*.36, c), grp("v", [box("bar", [0, 0, 0], R([w, 2.4, d*.68]), c, repeat=lin(nx, 1, 1, p, 0, 0))]),
           bars("d1", 45, p/math.sqrt(2), 14, w*.8, -d*.3, d*.3, c), bars("d2", -45, p/math.sqrt(2), 14, w*.8, -d*.32, d*.32, c),
           ]
    return grp("jali", [grp("web", web, at=[0, r4(ym), 0]), grp("roses", rose), bx("clip", x0, x1, y0, y1, -d, d, c, mode="intersect")])
def screen_frame(w, h, c, cl, cd, d=.60):
    a = w/2
    return [grp("frame", [bx("o", -a, a, 0, h, -d/2, d/2, c), bx("i", -a+.12, a-.12, .12, h-.12, -d, d, c, mode="sub"),
                          grp("rebate", [bx("o", -a+.035, a-.035, .035, h-.035, d/2-.03, d, cd), bx("i", -a+.085, a-.085, .085, h-.085, 0, d, cd, mode="sub")], mode="sub", mirror="z")]),
            grp("inner_bead", [bx("o", -a+.11, a-.11, .11, h-.11, -.075, .075, cl), bx("i", -a+.145, a-.145, .145, h-.145, -1, 1, cl, mode="sub")])]

@design("windows/jali_star")
def jali_star():
    sh = screen_frame(1.46, 1.80, RED, RED_L, RED_D)+[star_jali(-.595, .595, .135, 1.665, .08, RED, RED_L)]
    about = ("Mass: a red sandstone frame .6 m deep with a moulded face. Screen: an exact star and hexagon lattice of three bar families at 60 degrees, pierced right through, in a bead frame.")
    return about, tags("window", ["jali", "stone screen", "lattice window", "star screen", "pierced screen"], "opening", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"],
                       cut={"shape": "rect", "at": [0, .065, 0], "size": [1.34, 1.67]}), [L("Stone", sh, .75)]

@design("windows/jali_flower")
def jali_flower():
    sh = screen_frame(1.46, 1.78, MAR, MAR_L, MAR_D)+[flower_jali(-.595, .595, .135, 1.645, .08, MAR, MAR_L)]
    about = ("Mass: a white marble frame .6 m deep with a moulded face. Screen: a square grid with diagonals, an eight petal flower at every crossing, pierced right through, in a bead frame.")
    return about, tags("window", ["jali", "marble screen", "flower screen", "lattice window", "pierced screen"], "opening", {"Marble": CARVED("marble")}, setting=["palace", "temple"],
                       cut={"shape": "rect", "at": [0, .065, 0], "size": [1.34, 1.65]}), [L("Marble", sh, .4)]

@design("windows/window_jali_pointed")
def window_jali_pointed():
    y0 = .90
    def arch(n, a, h, ybot, z0, z1, c, **k): return pointed(n, a, y0, h, ybot, z1-z0, c, z=(z0+z1)/2, **k)
    fr = [grp("frame", [arch("o", .59, .82, 0, -.30, .30, BUFF), arch("i", .45, .66, .15, -.6, .6, BUFF, mode="sub"),
                        grp("rebate", [arch("o", .535, .76, .06, .265, .5, BUFF_D), arch("i", .49, .71, .11, 0, .6, BUFF_D, mode="sub")], mode="sub", mirror="z")]),
          grp("bead", [arch("o", .465, .675, .135, -.075, .075, BUFF_L), arch("i", .42, .63, .18, -.6, .6, BUFF_L, mode="sub")]),
          bx("sill", -.64, .64, 0, .07, -.305, .305, BUFF_L, .1)]
    web = grp("jali", [grp("web", [bars("a", 45, .145, 14, .032, -.04, .04, BUFF_L), bars("b", -45, .145, 14, .032, -.036, .036, BUFF)], at=[0, .83, 0]),
                       grp("clip", [arch("c", .435, .645, .16, -.1, .1, BUFF)], mode="intersect")])
    about = ("Mass: a buff stone frame with a pointed arch head, .6 m deep, with a sill and a moulded face. Screen: a diamond lattice pierced right through, in a bead frame.")
    return about, tags("window", ["pointed window", "jali window", "lattice window", "arched window", "stone window"], "opening", {"Stone": CARVED("sandstone")}, setting=["palace", "temple", "home"],
                       cut={"shape": "pointed", "at": [0, .07, 0], "size": [1.04, 1.56], "rise": .73}), [L("Stone", fr+[web], .65)]

@design("windows/window_shutters_indian")
def window_shutters_indian():
    W, WL, WD = TEAK, TEAK_L, TEAK_D
    fr = [grp("frame", [bx("o", -.57, .57, .08, 1.42, -.30, .30, W, .02), bx("i", -.44, .44, .20, 1.30, -1, 1, W, mode="sub")])]
    face = [grp("pil", [cyl("shaft", [.505, .75, .285], .036, 1.02, WL), bx("base", .45, .56, .20, .32, .27, .325, WL, .2), ball("swell", [.505, .37, .285], [.10, .12, .09], WL),
                        cyl("ring", [.505, .45, .285], .05, .035, W, round=.5), cyl("ring2", [.505, 1.12, .285], .05, .035, W, round=.5), bx("cap", .44, .57, 1.19, 1.30, .27, .33, WL, .1)], mirror="x"),
            grp("blocks", [bx("top", .46, .66, 1.30, 1.47, .24, .325, WL, .05), ringz("tr", .56, 1.385, .055, .033, .30, .34, WD), disc("td", .56, 1.385, .018, .3, .34, W),
                           bx("low", .46, .66, .02, .19, .24, .325, WL, .05), ringz("lr", .56, .105, .055, .033, .30, .34, WD), disc("ld", .56, .105, .018, .3, .34, W)], mirror="x")]
    for y, n_ in ((1.385, "hi"), (.105, "lo")):
        for i, x in enumerate((-.34, -.17, .17, .34)):
            face.append(ringz(f"{n_}{i}", x, y, .062, .038, .27, .305, WL, gap=(.05 if x > 0 else -.05, .03 if i % 2 else -.03, .035)))
        face.append(bx(f"{n_}_vine", -.46, .46, y-.008, y+.008, .27, .292, WL, .3))
    face += [disc("crest", 0, 1.405, .095, .25, .335, WL, round=.15), ringz("crest_ring", 0, 1.405, .07, .048, .325, .35, W), disc("crest_eye", 0, 1.405, .026, .32, .355, W, round=.3)]
    fr += [grp("fronts", face, mirror="z"), bx("head", -.66, .66, 1.30, 1.47, -.27, .27, W, .02), bx("cap", -.70, .70, 1.465, 1.51, -.31, .31, WL, .1),
           bx("sill", -.66, .66, .02, .19, -.27, .27, W, .02), bx("sill_low", -.69, .69, 0, .035, -.31, .31, WL, .1)]
    def leaf(s):
        a, b = .003, .446
        holes = [(a+.055, b-.055, .265, .70), (a+.055, b-.055, .80, 1.235)]
        wood = [bx("leaf", a, b, .195, 1.305, .03, .09, WL, .02)]
        wood += [bx(f"hole{i}", x0, x1, y0, y1, -.3, .3, WD, mode="sub") for i, (x0, x1, y0, y1) in enumerate(holes)]
        for i, (x0, x1, y0, y1) in enumerate(holes):
            wood.append(grp(f"lat{i}", [grp("web", [bars("a", 45, .085, 10, .018, .038, .072, W, 1.0), bars("b", -45, .085, 10, .018, .040, .070, W, 1.0)], at=R([(x0+x1)/2, (y0+y1)/2, 0])),
                                        bx("clip", x0-.008, x1+.008, y0-.008, y1+.008, -.2, .2, W, mode="intersect")]))
        iron = [bx("plate", .018, .058, .69, .81, .085, .10, "#4d4f52", .3), ringz("ring", .042, .715, .035, .019, .095, .118, "#4d4f52")]
        iron += [bx(f"hinge{i}", .34, .452, y, y+.035, .085, .10, "#4d4f52", .2) for i, y in enumerate((.32, 1.16))]
        return (wood, iron) if s > 0 else ([grp("m", [grp("r", wood, mirror="x")], rotate=[0, 0, 0])], iron)
    def mirrored(s):
        wood, iron = leaf(1)
        if s > 0: return wood, iron
        def flip(q):
            q = json.loads(json.dumps(q))
            def go(x):
                if "at" in x: x["at"][0] = -x["at"][0]
                if "rotate" in x: x["rotate"][2] = -x["rotate"][2]
                for c in x.get("children", []): go(c)
            go(q); return q
        return [flip(q) for q in wood], [flip(q) for q in iron]
    wr, ir = mirrored(1); wl, il = mirrored(-1)
    about = ("Mass: a carved teak window frame .6 m deep: turned pilasters, a carved head with a flower crest, rosette corner blocks and a moulded sill. Two shutter leaves, each with two pierced diamond lattice panels, iron hinge straps and ring pulls.")
    lay = {"Wood": CARVED("teak"), "Wood_leaf_l": M("teak"), "Wood_leaf_r": M("teak"), "Metal_leaf_l": M("iron"), "Metal_leaf_r": M("iron")}
    parts = {"leaf_l": {"layers": ["Wood_leaf_l", "Metal_leaf_l"], "joint": "hinge", "pivot": [-.44, .2, .06], "axis": [0, 1, 0]},
             "leaf_r": {"layers": ["Wood_leaf_r", "Metal_leaf_r"], "joint": "hinge", "pivot": [.44, .2, .06], "axis": [0, 1, 0]}}
    return about, tags("window", ["wooden window", "shutters", "carved window", "lattice window", "haveli window"], "opening", lay, setting=["home", "town", "palace"], parts=parts,
                       cut={"shape": "rect", "at": [0, .13, 0], "size": [1.02, 1.24]}), \
        [L("Wood", fr, .65), L("Wood_leaf_l", wl, .65), L("Wood_leaf_r", wr, .65), L("Metal_leaf_l", il, .45, .8), L("Metal_leaf_r", ir, .45, .8)]

# ================================================================ railings: shared posts at +-.925, pitch 1.85
PITCH, RAIL = 1.85, .92
def rail_frame(c, cl, cd):
    a = PITCH/2
    post = [bx("shaft", -.085, .085, 0, .98, -.085, .085, c, .02), bx("base", -.095, .095, 0, .13, -.11, .11, cd, .02),
            bx("panel", -.055, .055, .20, .86, .07, .098, cl, .1), *[disc(f"dot{i}", 0, .26+.0915*i, .03, .08, .112, c, round=.3) for i in range(7)],
            bx("panel_b", -.055, .055, .20, .86, -.098, -.07, cl, .1),
            sq("cap", .975, 1.01, .098, cl, .1), turned("bud", [(0, 1.0), (.055, 1.001), (.045, 1.035), (.075, 1.06), (.088, 1.095), (.07, 1.135), (.03, 1.165), (.012, 1.19), (0, 1.205)], cl)]
    return [grp("posts", [grp("post", post, at=[a, 0, 0])], mirror="x"), bx("base", -a, a, 0, .12, -.095, .095, c, .02), bx("base_lip", -a, a, .115, .15, -.07, .07, cl, .1),
            bx("rail", -a, a, .83, RAIL, -.075, .075, c, .02), bx("rail_top", -a, a, .875, RAIL+.015, -.09, .09, cl, .3), bx("rail_low", -a, a, .805, .84, -.055, .055, cl, .1)]
def rail_about(s): return (f"Mass: a base rail, a top rail .92 high and two posts with lotus buds, centres 1.85 m apart. {s} Repeat at 1.85 m: neighbouring copies share a post exactly.")

@design("stairs/railing_jali_red")
def railing_jali_red():
    def hole(n, nx, ny, y):
        return grp(n, [almond("h", [0, 0, 0], .048, .082, .4, RED_D)], at=[0, r4(y), 0], mode="sub", repeat=lin(nx, ny, 1, .17, .22, 0))
    slab = grp("jali", [bx("slab", -.86, .86, .14, .815, -.038, .038, RED_L), hole("holes_a", 9, 3, .478), hole("holes_b", 10, 2, .478),
                        disc("node", 0, .478, .027, -.048, .048, RED, round=.3, repeat=lin(10, 3, 1, .17, .22, 0))])
    sh = rail_frame(RED, RED_L, RED_D)+[slab, grp("panel_frame", [bx("o", -.85, .85, .14, .815, -.052, .052, RED), bx("i", -.805, .805, .178, .778, -1, 1, RED, mode="sub")])]
    return rail_about("Screen: a red sandstone slab pierced with pointed oval openings in a staggered lattice with round bosses, in a raised frame."), \
        tags("railing", ["jali railing", "balustrade", "stone railing", "parapet", "lattice fence"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"]), [L("Stone", sh, .75)]

@design("stairs/railing_jali_marble")
def railing_jali_marble():
    def curl(n, x, y, r, gx, gy): return ringz(n, x, y, r, r*.55, -.032, .032, MAR, gap=(gx, gy, r*.5))
    half = [curl("low", .125, .285, .105, .085, .045), curl("low_in", .075, .295, .048, -.035, -.02), curl("high", .14, .665, .09, .075, -.05),
            ball("petal", [.075, .53, 0], [.07, .21, .07], MAR_L, rotate=[0, 0, -34]), ball("petal2", [.12, .47, 0], [.06, .17, .064], MAR_L, rotate=[0, 0, -68]),
            bx("tie", .19, .26, .46, .51, -.03, .03, MAR), bx("tie_top", .04, .12, .725, .80, -.028, .028, MAR), bx("tie_low", .03, .14, .17, .21, -.028, .028, MAR)]
    bay = [grp("half", half, mirror="x"), bx("stem", -.022, .022, .14, .82, -.034, .034, MAR), ball("bud", [0, .575, 0], [.11, .23, .09], MAR_L), ball("tip", [0, .70, 0], [.045, .09, .05], MAR_L),
           disc("knot", 0, .40, .05, -.045, .045, MAR_L, round=.3), bx("side", .255, .285, .13, .825, -.042, .042, MAR, mirror="x")]
    sh = rail_frame(MAR, MAR_L, MAR_D)+[grp("bays", bay, repeat=lin(3, 1, 1, .558, 0, 0)), grp("ends", [bx("e", .825, .86, .13, .825, -.042, .042, MAR)], mirror="x")]
    return rail_about("Screen: three equal pierced marble panels, each a lotus on a stem between mirrored scrolls and leaves."), \
        tags("railing", ["lotus railing", "marble balustrade", "jali railing", "palace railing", "white fence"], "ground", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

def main(args):
    nf = ROOT / "_scratch/sh29/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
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
