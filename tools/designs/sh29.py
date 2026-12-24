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
    if tip: kids.append(ball("curl", [0, r4(h*.93), r4(t*.75)], R([w*.26, w*.18, t*1.5]), cl, blend=r4(t*.5)))
    return grp(n, kids)

def petal_ring(n, m, y, radius, w, h, t, c, cl, tilt=0, turn=0, tip=True, down=False):
    """m petals round the axis, leaning out by `tilt` degrees; down=True hangs them (a base)."""
    one = petal("p", w, h, t, c, cl, tip)
    kids = []
    for i in range(m):
        p = grp("lean", [one], at=[0, 0, r4(radius)], rotate=[tilt, 0, 0])
        kids.append(grp(f"{n}{i}", [p], at=[0, r4(y), 0], rotate=[0, r4(turn+360*i/m), 0]))
    return grp(n, kids)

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
    for i, x in enumerate((-1, 0, 1)):
        a, y0, h = .31, 1.56, .42
        frames.append(grp(f"rim{i}", [cusped("o", a+.05, y0, h+.08, .42, 4, .10, BUFF_L), cusped("i", a-.005, y0, h, .0, 4, .4, BUFF_L, mode="sub"),
                                      bx("clip", -.44, .44, .42, 2.30, -.4, .4, BUFF_L, mode="intersect")], at=[x, 0, .2]))
        for sg in (1, -1):
            frames.append(bx(f"impost{i}{sg}", x+sg*.35-.05, x+sg*.35+.05, y0-.08, y0-.02, .19, .285, BUFF_L, .2))
    frames = [grp("frames", frames, mirror="z")]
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
          petal_ring("small", 14, .245, .20, .115, .17, .055, MAR, MAR_L, tilt=24),
          petal_ring("big", 8, .31, .205, .24, .37, .07, MAR, MAR_L, tilt=22),
          petal_ring("between", 8, .34, .19, .17, .33, .05, MAR_D, MAR, tilt=24, turn=22.5),
          sq("abacus_low", .615, .665, .37, MAR, .02), sq("abacus_step", .66, .70, .41, MAR_L, 0), sq("abacus", .70, .80, .45, MAR, .02)]
    about = ("Mass: a marble capital: a short neck of shaft, a round astragal, a flaring bell and a square stepped abacus. Carved: a lower ring of fourteen small lotus petals, eight large petals with raised rims and curled tips and eight more behind them.")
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
          petal_ring("capleaf", 10, 3.06, .175, .14, .19, .045, MAR, MAR_L, tilt=30),
          sq("abacus", 3.21, 3.32, .31, MAR, .02), sq("top", 3.31, 3.40, .34, MAR_L, .02)]
    about = ("Mass: a white marble baluster column 3.4 m high on a square plinth. Base: a ring of down turned leaves, a swelling vase wrapped in upright acanthus leaves, a collar. Shaft: twelve flutes, tapering, with pointed leaves at its foot. Cap: a necking, a leaf cup and a square abacus.")
    return about, tags("column", ["marble column", "baluster column", "white pillar", "mughal column", "palace column"], "ground", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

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
