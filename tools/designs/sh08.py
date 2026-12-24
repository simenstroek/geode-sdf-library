"""SH08: Celtic buildings, ramparts, gates, docks, bridges and monuments from the reference sheets.
Usage: python tools/designs/sh08.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar01 import spl, M, tags, R, wall_ends
from ar03 import courses, STONES, ST_D
from sh06 import moss
from he18 import thatch, THA, THD

SC = ["#938f84", "#86837a", "#9c988b", "#7e7b72"]
CL, J, DARK = "#a5a297", "#55534c", "#3a3831"
W, WL, WD = "#7a4a2c", "#9c673d", "#4a2f20"
IR = "#4f545a"
THA2, DAUB = "#c4a05e", "#cbb48a"
TYPES, FUN = {}, {}
def design(p):
    def f(fn): TYPES[fn.__name__] = "celtic/"+p; FUN[fn.__name__] = fn; return fn
    return f
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
def r3(v): return round(float(v), 4)
STONE = {"material": "stone", "condition": ["weathered", "mossy"]}
def mats(**k): return {n: ({"material": v} if isinstance(v, str) else v) for n, v in k.items()}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=[0, r3(a), 0], **k)


# ------------------------------------------------------------------ straight masonry
def heights(y0, y1, h, seed):
    r = random.Random(seed); n = max(1, round((y1-y0)/h)); hs = [r.uniform(.8, 1.25) for _ in range(n)]; k = (y1-y0)/sum(hs); ys = [y0]
    for x in hs: ys.append(ys[-1]+x*k)
    return ys
def wall(n, half, y1, th, seed, y0=0, h=.31, wmin=.34, wmax=.76, at=(0, 0, 0), rot=0, extra=(), tilt=2.0):
    """Coursed stone wall along x, faces +-z, ends flush and square."""
    ys = heights(y0, y1, h, seed)
    body = [box("core", [0, (y0+y1)/2, 0], [2*half, y1-y0-.02, th-.12], ST_D)]+courses("s", half, ys, th, seed, wmin=wmin, wmax=wmax, gap=.022, tilt=tilt)
    for q in body[1:]: q["round"] = round(q["round"]*.55, 2)
    body += [box("ends", [0, (y0+y1)/2, 0], [2*half, y1-y0+1, th+1], ST_D, mode="intersect"), *extra]
    return grp(n, body, at=at, rotate=[0, rot, 0])
def block(n, at, size, c, seed=0, rd=.18, yaw=1.5):
    r = random.Random(seed)
    return box(n, R(at), R(size), c, round=rd, rotate=[r3(r.uniform(-1, 1)), r3(r.uniform(-yaw, yaw)), r3(r.uniform(-1.5, 1.5))])
def merlons(n, xs, y, w, h, d, z=0, seed=3):
    out = []
    for i, x in enumerate(xs):
        out += [block(f"{n}{i}a", [x, y+h*.3, z], [w, h*.58, d], SC[(i+seed) % 4], seed+i, .14), block(f"{n}{i}b", [x, y+h*.79, z], [w+.07, h*.42, d+.07], CL, seed+i+9, .22)]
    return out

# ------------------------------------------------------------------ round masonry
def drum(n, y0, y1, rf, h, seed, stone=.55, patches=1.0, angles=None, every=()):
    """Courses of a round wall as turned rings with their own head joints, plus stones of other tones let in. rf(y): outer radius."""
    rn = random.Random(seed); ys = heights(y0, y1, h, seed); out = []
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        r = rf((a+b)/2)+rn.uniform(-.025, .025); hh = b-a; m = max(7, round(2*math.pi*r/(stone*rn.uniform(.85, 1.2)))); ta, tb = rf(a)-r, rf(b)-r
        out.append(turn(f"{n}c{i}", rn.uniform(0, 40), [lathe("ring", [0, a, 0], [R([r+ta-.04, 0]), R([r+ta*.6, .04]), R([r+tb*.6, hh-.04]), R([r+tb-.045, hh+.012])], SC[(i*3) % 4]),
                                                    box("heads", [0, (a+b)/2, 0], [.022, hh+.2, .5], J, mode="seam", blend=.024, repeat=rad(m, R([r])[0]))]))
        for j in range(int(round(2*math.pi*r*patches/2.6))):
            az = rn.uniform(0, 360)
            out.append(turn(f"{n}p{i}_{j}", az, [box("s", [0, (a+b)/2, R([r-.11])[0]], R([rn.uniform(.6, 1.1)*stone, hh-.035, .27]), rn.choice(STONES), round=.3, rotate=[0, 0, r3(rn.uniform(-3, 3))])]))
    return out, ys
def boulders(n, spots, seed=4):
    rn = random.Random(seed)
    return [box(f"{n}{i}", R([x, s*.2, z]), R([s, s*rn.uniform(.45, .65), s*rn.uniform(.65, .9)]), rn.choice(STONES), round=.55, rotate=[r3(rn.uniform(-12, 12)), r3(rn.uniform(0, 180)), r3(rn.uniform(-12, 12))]) for i, (x, z, s) in enumerate(spots)]
def tufts(spots, seed=5):
    """Cushions of moss: (x, y, z, size)."""
    rn = random.Random(seed); out = []
    for i, (x, y, z, s) in enumerate(spots):
        for k in range(5):
            d = s*rn.uniform(.28, .5); ax = rn.uniform(-.5, .5)*s
            px, pz = (x+ax, z) if abs(z) >= abs(x)*.6 else (x, z+ax)
            out.append(ball(f"t{i}_{k}", R([px, y+rn.uniform(-.04, .05), pz]), R([d, d*.62, d]), rn.choice(("#707a40", "#656b3c", "#7c8250")), blend=.02))
    return L("Moss", out, 1.0)
def around_(r, angles, y=.1, s=.55): return tufts([(r3(r*sin(a)), y, r3(r*cos(a)), s) for a in angles])
def foot_moss(spots, y=.1):
    """spots: (x, z, width, facing) facing 'z' or 'x'."""
    return moss([(x, y, z, *((w, .2, .07) if f == "z" else (.07, .2, w))) for x, z, w, f in spots])
def ring_moss(r, angles, y=.14, seed=2):
    return moss([(r3(r*sin(a)), y, r3(r*cos(a)), *((.45, .24, .1) if abs(cos(a)) > .7 else (.1, .24, .45) if abs(sin(a)) > .7 else (.28, .22, .28))) for a in angles], seed)

# ------------------------------------------------------------------ carpentry
def planks(n, w, h, th, c, at=(0, 0, 0), m=None, **k):
    m = m or max(2, round(w/.2))
    return grp(n, [box("leaf", [0, h/2, 0], [w, h, th], c, round=.02), box("j", [0, h/2, 0], [.012, h+.2, th*2], WD, mode="seam", blend=.018, repeat=lin(m-1, 1, 1, w/m, 0, 0))], at=at, **k)
def door_set(w, h, z, hinge=-1, x=0, y=0, open_=0):
    """Plank door leaf and its irons, (wood, iron, part)."""
    px = x+hinge*w/2
    kids = [planks("planks", w, h, .09, "#8d5a35", at=[x-px, y, 0]), box("ledge", [x-px, y+h*.2, .05], [w-.08, .12, .05], W, round=.15, repeat=lin(1, 2, 1, 0, h*.58, 0))]
    irons = [box("strap", [x-px-.04*-hinge, y+h*.2, .085], [w-.14, .065, .025], IR, repeat=lin(1, 2, 1, 0, h*.58, 0)),
             {"name": "ring", "preset": "torus", "at": R([x-px-hinge*w*.27, y+h*.52, .065]), "major": .08, "minor": .022, "axis": "z", "color": IR, "blend": 0}]
    g = lambda nm, k: grp(nm, k, at=[px, 0, z], rotate=[0, -hinge*open_, 0])
    return [g("door", kids)], [g("irons", irons)], {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([px, y, z]), "axis": [0, 1, 0]}


# ================================================================ PART 1
@design("architecture/buildings")
def broch_ruin():
    H = 4.9; rf = lambda y: 1.86+.82*math.exp(-y/2.2)-.04*y
    st, ys = drum("d", 0, H, rf, .28, 5, .50, .8)
    cuts = [cyl("court", [0, 5, 0], 1.45, 12, "#6d6a62", mode="sub")]
    # the broken crown: bites of different depth
    for i, (a, w, d) in enumerate(((20, 1.0, .35), (75, .8, .7), (128, 1.5, 1.1), (170, .9, .5), (222, .7, .28), (275, 1.3, .85), (330, .9, .4))):
        cuts.append(turn(f"bite{i}", a, [box("b", [0, H, 1.9], [w, 2*d, 1.8], J, rotate=[0, 0, (-1)**i*7])], mode="sub"))
    dw, dh = 1.1, 1.75
    cuts.append(box("passage", [0, dh/2, 2.3], [dw, dh, 2.4], DARK, mode="sub"))
    cuts.append(turn("slit", -48, [box("v", [0, 3.55, 2.0], [.28, .55, 1.2], DARK)], mode="sub"))
    cuts.append(turn("slit2", 180, [box("v", [0, 3.0, 2.0], [.32, .6, 1.2], DARK)], mode="sub"))
    front = [block("jamb_r", [dw/2+.2, .84, rf(.8)-.2], [.42, 1.72, .75], SC[2], 2, .14), block("jamb_l", [-dw/2-.2, .84, rf(.8)-.2], [.42, 1.72, .75], SC[0], 3, .14),
             box("lintel", [.02, dh+.17, rf(1.9)-.18], [2.05, .38, .72], CL, round=.16, rotate=[-4, 1, -2]),
             box("lintel2", [0, dh+.45, rf(2.2)-.32], [1.3, .22, .6], SC[3], round=.25, rotate=[-4, -2, 1]),
             box("sill", [0, .06, rf(0)-.05], [1.3, .14, .9], SC[1], round=.2),
             grp("slab", [ball("disc", [0, .83, 0], [.95, 1.8, .42], SC[2]), box("flat_f", [0, .83, .34], [2, 2.2, .4], SC[2], mode="sub"), box("flat_b", [0, .83, -.33], [2, 2.2, .4], SC[2], mode="sub"),
                          box("flat_s", [.62, .8, 0], [.4, 2, 1], SC[2], mode="sub", rotate=[0, 0, 7]), box("foot", [0, -.5, 0], [2, 1, 2], SC[2], mode="sub")], at=[-1.0, -.03, rf(0)+.16], rotate=[-9, -16, -5])]
    rub = boulders("r", [(r3(x*sin(a)), r3(x*cos(a)), s) for a, x, s in ((31, 2.78, .72), (42, 2.82, .55), (55, 2.7, .85), (70, 2.75, .5), (92, 2.72, .65), (-42, 2.8, .6), (-58, 2.72, .8), (-80, 2.75, .5), (-120, 2.7, .7), (140, 2.7, .75), (185, 2.72, .5), (38, 3.2, .34), (-30, 3.15, .3))])
    stone = [grp("Tower", st+cuts), *front, *rub]
    mo = around_(rf(.1)+.02, (-22, -38, -68, -100, 36, 50, 64, 105, 150, 205, 240), .1, .7)
    return ("Mass: a low broken broch: a tapering drum of uneven stone courses, swelling at the foot, hollow. Cut: the court, bites of different depth round the broken crown, two slits, the passage. "
            "Added: jamb slabs, a heavy lintel and relieving stone, a great round door slab leaning beside the way in, fallen boulders round the foot, moss.",
            tags("broch", ["broken broch", "ruined tower", "stone tower ruin", "pictish broch", "ruin"], "ground", mats(Stone=STONE, Moss="moss"), style=["rustic"], setting=["ruins", "mountain"]),
            [L("Stone", stone, .93), mo])


@design("architecture/buildings")
def tower_round_battlement():
    H = 4.95; rf = lambda y: 1.62+.42*math.exp(-y/1.8)-.015*y
    st, ys = drum("d", 0, H, rf, .31, 11, .55, .8)
    zf = lambda y: rf(y)
    cuts = []
    def arched(n, az, y, w, h): return turn(n, az, [box("h", [0, y, rf(y)], [w, h, .9], DARK), cyl("a", [0, y+h/2, rf(y)], w/2, .9, DARK, axis="z")], mode="sub")
    for i, (az, y) in enumerate(((-30, 3.35), (52, 3.35), (180, 2.6), (-125, 3.9))): cuts.append(arched(f"w{i}", az, y, .34, .48))
    dw, dh = .92, 1.5
    cuts.append(grp("door_cut", [box("r", [0, dh/2, 2.0], [dw, dh, .9], DARK), cyl("a", [0, dh, 2.0], dw/2, .9, DARK, axis="z")], mode="sub"))
    frames = [turn(f"sill{i}", az, [box("s", [0, y-.3, rf(y)-.05], [.55, .13, .25], CL, round=.2), box("hood", [0, y+.5, rf(y+.5)-.08], [.56, .14, .24], CL, round=.3)]) for i, (az, y) in enumerate(((-30, 3.35), (52, 3.35), (180, 2.6), (-125, 3.9)))]
    zd = 1.78
    frames += [box("jamb", [dw/2+.13, dh/2, 1.84], [.27, dh+.1, .42], CL, round=.15, mirror="x"), box("lintel", [0, dh+.56, 1.80], [1.3, .24, .40], CL, round=.2), box("step", [0, .06, 2.12], [1.35, .14, .55], SC[1], round=.2)]
    corb = [grp("corbels", [box("c", [0, H-.02, 0], [.22, .24, .42], SC[1], round=.2), box("c2", [0, H-.22, -.05], [.18, .2, .3], SC[3], round=.3)], repeat=rad(20, 1.78))]
    top = [ring_("under", H+.06, H+.24, 2.04, 1.3, CL), ring_("para", H+.22, H+.95, 2.02, 1.55, SC[0]),
           grp("joints", [box("j", [0, 0, 0], [.022, .9, .7], J)], at=[0, H+.45, 0], mode="seam", blend=.022, repeat=rad(23, 1.8)),
           grp("bed", [ring_("b", H+.585, H+.61, 2.2, 1.98, J)], mode="seam", blend=.022)]
    for i in range(10): top.append(turn(f"m{i}", 36*i+9, [block("a", [0, H+1.2, 1.79], [.62, .52, .48], SC[i % 4], i, .14), block("cap", [0, H+1.5, 1.79], [.70, .14, .55], CL, i+20, .28)]))
    deck = [cyl("floor", [0, H+.16, 0], 1.6, .16, W), box("lines", [0, H+.16, 0], [.012, .4, 4], WD, mode="seam", blend=.018, repeat=lin(11, 1, 1, .29, 0, 0))]
    dwood, diron, part = door_set(dw, dh+.38, zd, x=0, y=0)
    dwood[0]["children"].append(cyl("clip", [dw/2, dh, 0], dw/2, .3, W, axis="z", mode="intersect") if False else box("cl", [0, -5, 0], [1, 1, 1], W, mode="sub"))
    stone = [grp("Tower", st+cuts), *frames, *corb, *top]
    return ("Mass: a tapering round tower of uneven stone courses on a swelling foot. Cut: small arched windows, the arched doorway, head joints. Added: stone sills and hoods, a ring of two-step corbels carrying a projecting parapet with ten capped merlons, a plank roof floor, an iron-bound door, moss.",
            tags("tower", ["round tower", "watchtower", "battlement tower", "castle tower", "stone tower"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss", Wood="oak", Wood_door="oak", Metal_door="wrought_iron"),
                 setting=["castle", "town"], parts={"door": part}),
            [L("Stone", stone, .93), around_(rf(.1)+.01, (-30, -55, -95, -140, 30, 50, 80, 115, 160, 215), .1, .6), L("Wood", deck, .8), L("Wood_door", dwood, .75), L("Metal_door", diron, .45, .8)])


def ring_(n, y0, y1, ro, ri, c): return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.02), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.4, c, mode="sub")])


def window_(n, x, y, z, w=.55, h=.6):
    stone = [box(f"{n}sill", [x, y-h/2-.09, z+.02], [w+.3, .14, .22], CL, round=.25), box(f"{n}lin", [x, y+h/2+.11, z-.02], [w+.34, .2, .18], CL, round=.2)]
    wood = [grp(f"{n}frame", [box("o", [0, 0, 0], [w+.04, h+.04, .12], WL), box("i", [0, 0, 0], [w-.14, h-.14, .4], WL, mode="sub"), box("mv", [0, 0, 0], [.06, h, .08], WL), box("mh", [0, 0, 0], [w, .06, .08], WL)], at=[x, y, z-.08])]
    cut = box(f"{n}cut", [x, y, z], [w, h, .6], DARK, mode="sub")
    return stone, wood, cut


@design("architecture/buildings")
def cottage_thatch():
    X, Z, H = 2.75, 1.65, 2.05
    dx, dw, dh = .55, .95, 1.72
    wins = [(-1.35, 1.15), (1.9, 1.15)]
    stone_w, wood, cuts = [], [], []
    for i, (x, y) in enumerate(wins):
        s, w, c = window_(f"w{i}", x, y, Z, .6, .6); stone_w += s; wood += w; cuts.append(c)
    cuts.append(box("door_cut", [dx, dh/2, Z], [dw, dh, .7], DARK, mode="sub"))
    front = wall("front", X, H, .45, 21, h=.34, wmin=.42, wmax=.85, at=[0, 0, Z-.225], extra=[{**c, "at": [c["at"][0], c["at"][1], c["at"][2]-(Z-.225)]} for c in cuts])
    back = wall("back", X, H, .45, 22, h=.34, wmin=.5, wmax=.95, at=[0, 0, -Z+.225])
    sides = [wall(f"side{s}", Z-.4, H, .45, 23+s, h=.34, wmin=.45, wmax=.85, at=[s*(X-.225), 0, 0], rot=90) for s in (-1, 1)]
    A = 40; ov = Z+.38; rise = ov*math.tan(math.radians(A)); apex = 1.92+rise; run = ov/math.cos(math.radians(A))
    gables = []
    ga = Z+.02; gh = ga*math.tan(math.radians(A))
    for s in (-1, 1):
        kids = [box("g", [0, H-.02+(apex-H)/2, 0], [2*ga, apex-H, .45], SC[0])]
        kids += [box("slope", [0, apex+3*cos(A), 0], [1, 1, 1], SC[0], mode="sub")][:0]
        for q in (-1, 1):
            kids.append(box(f"cut{q}", R([q*3*sin(A), apex+.02+3*cos(A), 0]), [12, 6, 1], SC[0], mode="sub", rotate=[0, 0, -q*A]))
        kids += [box("beds", [0, H+.22, 0], [5, .025, 1], J, mode="seam", blend=.024, repeat=lin(1, 1, 1, 0, 0, 0)), box("bed2", [0, H+.56, 0], [5, .025, 1], J, mode="seam", blend=.024), box("bed3", [0, H+.9, 0], [5, .025, 1], J, mode="seam", blend=.024),
                 box("h1", [0, H+.11, 0], [.025, .22, 1], J, mode="seam", blend=.022, repeat=lin(7, 1, 1, .55, 0, 0)), box("h2", [0, H+.39, 0], [.025, .34, 1], J, mode="seam", blend=.022, repeat=lin(5, 1, 1, .52, 0, 0)),
                 box("h3", [0, H+.73, 0], [.025, .34, 1], J, mode="seam", blend=.022, repeat=lin(4, 1, 1, .47, 0, 0))]
        gables.append(grp(f"gable{s}", kids, at=[s*(X-.225), 0, 0], rotate=[0, 90, 0]))
    chim = []
    for s in (-1, 1):
        x = s*(X-.28); top = apex+.95
        chim.append(grp(f"chim{s}", [box("stack", [0, (apex-.6+top)/2, 0], [.56, top-apex+.6, .66], SC[2], round=.04), box("bed", [0, apex+.3, 0], [1, .025, 1], J, mode="seam", blend=.02, repeat=lin(1, 3, 1, 0, .24, 0)),
                                     box("head", [.05, apex+.42, 0], [.022, .24, 1], J, mode="seam", blend=.018), box("head2", [-.08, apex+.66, 0], [.022, .24, 1], J, mode="seam", blend=.018),
                                     box("cap", [0, top+.07, 0], [.72, .15, .82], CL, round=.15), box("flue", [0, top, 0], [.34, .6, .42], DARK, mode="sub")], at=[x, 0, 0]))
    roof = [grp("Thatch", [straw("straw", apex-.04, A, run, X+.02, .34),
                           *[box("flue_gap", [s*(X-.28), apex+1, 0], [.5, 2.4, .6], THD, mode="sub") for s in (-1, 1)],
                           box("g", [dx, 1.75, Z+.35], [1.25, .5, .8], THD, mode="sub"), ball("brow", [dx, 2.19, Z+.13], [1.75, .5, .66], "#c6a971", blend=.2)])]
    poles = []
    for q in (-1, 1):
        for d_, n_ in ((.45, 0), (.85, 1)):
            z = q*d_; y = apex-.02-d_*math.tan(math.radians(A))+.36/math.cos(math.radians(A))
            poles.append(rod(f"pole{q}{n_}", (-X+.65, y, z), (X-.65, y, z), .045, "#8a6a42"))
        for i, x in enumerate((-1.6, -.8, 0, .8, 1.6)):
            y0 = apex+.34; poles.append(rod(f"pin{q}{i}", (x, y0+.1, 0), (x+.14, y0-.62, q*.92), .04, "#6e4a2c"))
    dwood, diron, part = door_set(dw, dh, Z-.2, x=dx)
    wood += [box("lintel", [dx, dh+.08, Z-.02], [dw+.34, .18, .2], WD, round=.1), box("jamb", [dx+dw/2+.06, dh/2, Z-.04], [.14, dh, .16], W, round=.1), box("jamb2", [dx-dw/2-.06, dh/2, Z-.04], [.14, dh, .16], W, round=.1)]
    stone = [front, back, *sides, *gables, *stone_w, *chim, box("step", [dx, .05, Z+.2], [1.35, .13, .55], SC[1], round=.2)]
    socks = {f"smoke_{i+1}": {"for": "smoke", "at": R([s*(X-.28), apex+1.1, 0]), "size": .34} for i, s in enumerate((-1, 1))}
    mo = tufts([(x, .1, z+.02, w) for x, z, w in ((-2.5, Z, .7), (-1.9, Z, .5), (-.5, Z, .6), (1.5, Z, .5), (2.55, Z, .7), (-1.5, -Z, .8), (1.4, -Z, .6))]+[(q*(X+.02), .1, z, .6) for q in (-1, 1) for z in (1.3, .3, -1.0)])
    return ("Mass: four walls of uneven coursed stone, stone gables, a thick thatch roof with its ridge along the house, a stone chimney at each end. Cut: the door and two windows, flues, a straw eyebrow over the door, combed thatch. "
            "Added: poles and pegs holding the thatch down, wooden window frames with stone sills and lintels, a plank door, moss at the foot.",
            tags("cottage", ["thatched cottage", "stone cottage", "house", "farmhouse", "irish cottage"], "ground",
                 mats(Stone=STONE | {"hollow": True}, Moss="moss", Thatch={"material": "thatch", "hollow": True}, Wood="oak", Wood_door="oak", Metal_door="wrought_iron"), sockets=socks, parts={"door": part}, style=["rustic"], setting=["home", "farm", "town"]),
            [L("Stone", stone, .93), mo, L("Thatch", roof, .97), L("Wood", wood+poles, .8), L("Wood_door", dwood, .75), L("Metal_door", diron, .45, .8)])


@design("architecture/buildings")
def longhouse_celtic():
    X = 3.25; E = 1.85
    zf = lambda x: 1.3+.55*max(0, 1-(x/3.6)**2)
    ry = lambda x: 3.55+.45*(x/3.6)**2
    xs = [-3.25, -2.45, -1.65, -.85, -.05, .95, 1.75, 2.55, 3.25]
    wood, daub, rods = [], [], []
    for q in (1, -1):
        for i, x in enumerate(xs):
            wood.append(cyl(f"post{q}{i}", [x, (E+.1)/2, q*zf(x)], .075, E+.1, W, round=.15))
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            za, zb = q*zf(a), q*zf(b); ln = math.hypot(b-a, zb-za); yaw = r3(-math.degrees(math.atan2(zb-za, b-a))); mid = ((a+b)/2, (za+zb)/2)
            kids = [box("sill", [0, .08, 0], [ln, .16, .17], WD), box("rail", [0, .88, 0], [ln, .11, .15], W), box("plate", [0, E, 0], [ln+.04, .15, .17], W),
                    box("stud", [0, 1.36, 0], [.07, .95, .12], W)]
            dk = [box("daub", [0, .97, 0], [ln, 1.76, .09], DAUB)]
            wk = [cyl("weave", [0, .24, q*.055], .036, ln, "#8a6236", axis="x", repeat=lin(1, 6, 1, 0, .11, 0))]
            wk[0] = cyl("weave", [0, .50, q*.055], .038, ln, "#8a6236", axis="x", repeat=lin(1, 7, 1, 0, .10, 0))
            wk += [box("stake", [0, .48, q*.075], [.055, .72, .075], "#6d4a28", repeat=lin(3, 1, 1, ln/3.6, 0, 0))]
            if i == 4 and q == 1:
                kids = [box("plate", [0, E, 0], [ln+.04, .15, .17], W), box("jamb", [.47, .88, .02], [.12, 1.78, .2], WD, mirror="x"), box("head", [0, 1.74, .03], [1.08, .14, .22], WD)]
                dk, wk = [], []
                dx, dz, dyaw = mid[0], mid[1], yaw
            put = lambda nm, k: turn(f"{nm}{q}{i}", yaw, k, at=[mid[0], 0, mid[1]])
            wood.append(put("f", kids))
            if dk: daub.append(put("d", dk))
            if wk: rods.append(put("w", wk))
    for s in (-1, 1):
        x = s*X; z = zf(X)
        daub.append(box(f"end{s}", [x, .97, 0], [.09, 1.76, 2*z], DAUB))
        g = [box("g", [0, 2.7, 0], [2*z, 1.9, .09], DAUB)]+[box(f"cut{q}", R([q*3*sin(46), ry(X)+3*cos(46), 0]), [10, 6, 1], DAUB, mode="sub", rotate=[0, 0, -q*46]) for q in (-1, 1)]
        daub.append(turn(f"gable{s}", 90, g, at=[x, 0, 0]))
        wood += [box(f"esill{s}", [x, .08, 0], [.17, .16, 2*z], WD), box(f"erail{s}", [x, .88, 0], [.15, .11, 2*z], W), box(f"eplate{s}", [x, E, 0], [.17, .15, 2*z], W),
                 box(f"estud{s}", [x+s*.02, (E+1.5)/2, 0], [.12, E+1.5, .12], W), box(f"estud2{s}", [x+s*.02, 1.2, z*.5], [.11, 2.3, .11], W), box(f"estud3{s}", [x+s*.02, 1.2, -z*.5], [.11, 2.3, .11], W),
                 box(f"collar{s}", [x+s*.03, 2.45, 0], [.11, .11, 1.5], W)]
        rods.append(box(f"ew{s}", [x+s*.055, .50, 0], [.05, .66, 2*z-.1], "#8a6236"))
        rods.append(box(f"ewl{s}", [x+s*.085, .50, 0], [.03, .022, 2*z], "#5e3f22", mode="seam", blend=.016, repeat=lin(1, 6, 1, 0, .11, 0)))
    # thatch: rolled courses that follow the bowed walls and the sagging ridge
    px = [-3.62, -2.7, -1.8, -.9, 0, .9, 1.8, 2.7, 3.62]
    courses_ = []
    for q in (1, -1):
        for j in range(4):
            t = j/3
            pts = []
            for x in px:
                ye, ze = E-.02, zf(x)+.30
                y = ye+(ry(x)-.12-ye)*(1-t); z = q*ze*t
                pts.append((x, y+.012*((j+int(x*3)) % 2), z, .30 if j else .31))
            courses_.append(spl(f"thatch{q}{j}", pts, "#bc9c64" if j % 2 else "#c6a971", blend=.2))
    comb = grp("comb", [box("line", [0, 3, 0], [.02, 3.4, 6], THD, repeat=lin(47, 1, 1, .15, 0, 0))], mode="seam", blend=.022, chamfer=True)
    brow = [box("door_gap", [dx, 1.55, dz+.4], [1.15, .55, .7], THD, mode="sub"), ball("brow", [dx, 2.08, dz+.02], [1.7, .5, .6], "#c2a46c", blend=.2)]
    ends = box("ends", [0, 3, 0], [7.08, 5, 8], THA, mode="intersect")
    roof = [grp("Thatch", courses_+[comb, ends]+brow)]
    poles = []
    for i, x in enumerate((-2.9, -2.1, -1.3, -.5, .3, 1.1, 1.9, 2.7)):
        y = ry(x)+.2
        for q in (1, -1): poles.append(rod(f"cross{i}{q}", (x, y-.62, q*.62), (x+.05*q, y+.28, -q*.16), .05, "#7a5432"))
    poles += [spl(f"ridgepole{q}", [(x, ry(x)-.12, q*.33, .05) for x in (-3.4, -1.8, 0, 1.8, 3.4)], "#8a6a42") for q in (1, -1)]
    horns = [grp(f"barge{s}", [rod(f"a{q}", (s*3.6, E+.05, q*(zf(3.6)+.35)), (s*3.62, ry(3.6)+.42, -q*.22), .075, WD) for q in (1, -1)]) for s in (-1, 1)]
    dwood, diron, part = door_set(.86, 1.66, 0, x=0)
    hinge = [r3(dx-.43*cos(0)), 0, r3(dz)]
    part = {**part, "pivot": R([dx-.43, 0, dz])}
    dwood = [grp("d", dwood, at=[dx, 0, dz])]; diron = [grp("d", diron, at=[dx, 0, dz])]
    wood.append(box("step", [dx, .04, dz+.2], [1.2, .1, .5], W, round=.15))
    return ("Mass: a long timber house with bowed side walls: posts, sill, rail and wall plate, daub panels above woven hazel, timber gable ends. A thick thatch of rolled courses that follow the walls, its ridge rising at the ends, combed down, lifted over the door. "
            "Added: crossed poles along the ridge, barge poles crossing at the gables, a plank door.",
            tags("longhouse", ["celtic longhouse", "timber hall", "mead hall", "thatched house", "iron age house"], "ground",
                 mats(Wood="oak", Daub={"material": "mud", "hollow": True}, Wattle="wicker", Thatch={"material": "thatch", "hollow": True}, Wood_door="oak", Metal_door="wrought_iron"),
                 parts={"door": part}, style=["rustic"], setting=["home", "town", "farm"]),
            [L("Wood", wood+poles+horns, .8), L("Daub", daub, .95), L("Wattle", rods, .9), L("Thatch", roof, .97), L("Wood_door", dwood, .75), L("Metal_door", diron, .45, .8)])


def straw(n, apex, A, run, half, th, m=None):
    """Two thick soft slopes, ridge along x: a bed, a lap course over the lower half, combed lines, a bitten eave."""
    col, col2 = "#bc9c64", "#c6a971"; out = []
    for q in (1, -1):
        kids = [box("bed", [0, th*.5, q*run/2], [2*half, th, run], col, round=.22),
                box("lap", [0, th*.86, q*run*.73], [2*half+.05, th*.55, run*.52], col2, round=.45, blend=.09),
                box("top", [0, th*.9, q*run*.2], [2*half+.03, th*.45, run*.42], col2, round=.45, blend=.09),
                box("comb", [0, th*1.45, q*run*.55], [.022, th*.8, run*1.2], THD, mode="seam", blend=.024, repeat=lin(int(2*half/.16), 1, 1, .16, 0, 0)),
                box("bite", [0, th*.4, q*(run+.07)], [.14, 1, .2], THD, mode="sub", rotate=[0, 45, 0], repeat=lin(int(2*half/.37), 1, 1, .37, 0, 0))]
        out.append(grp(f"slope{q}", kids, at=[0, apex, 0], rotate=[q*A, 0, 0]))
    out.append(cyl("ridge", [0, apex+th*.85, 0], th*.6, 2*half+.04, col, axis="x", round=.35))
    return grp(n, out)


def dome(n, Rr, H, seed, h=.19, stone=.38):
    """A corbelled beehive: many low rings stepping in, each with its own head joints."""
    rf = lambda y: Rr*max(0, 1-(y/(H+.05))**2.3)**.62
    rn = random.Random(seed); ys = heights(0, H, h, seed); out = []
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        ra, rb = rf(a), rf(b)+.015; hh = b-a; m = max(6, round(2*math.pi*(ra+rb)/2/stone))
        out.append(turn(f"{n}{i}", rn.uniform(0, 50), [lathe("ring", [0, a, 0], [R([max(.02, ra-.04), 0]), R([ra+.005, .035]), R([(ra+rb)/2+.012, hh*.6]), R([max(.02, rb-.02), hh+.02])], SC[(i*3) % 4]),
                                                       box("heads", [0, (a+b)/2, 0], [.018, hh+.05, .5], J, mode="seam", blend=.020, repeat=rad(m, R([(ra+rb)/2])[0]))]))
        for j in range(int(round(2*math.pi*(ra)/2.9))):
            az = rn.uniform(0, 360)
            out.append(turn(f"{n}p{i}_{j}", az, [box("s", [0, (a+b)/2, R([(ra+rb)/2-.1])[0]], R([rn.uniform(.3, .55), hh-.03, .22]), rn.choice(STONES), round=.35, rotate=[r3(-math.degrees(math.atan2(ra-rb, hh))*.6), 0, 0])]))
    return out, rf


@design("architecture/buildings")
def clochan_double():
    a, rfa = dome("a", 1.55, 2.75, 3); b, rfb = dome("b", 1.65, 3.3, 8)
    A, B = (-1.42, 0, .62), (1.42, 0, -.62)
    def inside(n, Rr, H, at): return grp(n, [ball("v", [0, 0, 0], [2*(Rr-.42), 2*(H-.5), 2*(Rr-.42)], "#55524a")], at=at, mode="sub")
    def doorway(n, at, yaw, rr, w, h): return turn(n, yaw, [box("p", [0, h/2, rr-.3], [w, h, 1.4], DARK)], at=at, mode="sub")
    def porch(n, at, yaw, rr, w, h):
        js = [block(f"j{q}{k}", [q*(w/2+.13+(.05 if k % 2 else 0)), h/6*(2*k+1), rr-.14-.03*k], [.27+(.1 if k % 2 else 0), h/3-.015, .42], SC[(k+q) % 4], 20+k+q, .28, 5) for q in (-1, 1) for k in range(3)]
        return turn(n, yaw, js+[box("lintel", [0, h+.13, rr-.2], [w+.66, .27, .46], CL, round=.3, rotate=[0, 0, 1.5]), box("sill", [0, .05, rr+.02], [w+.3, .1, .4], SC[1], round=.25)], at=at)
    da = (A, -4, 1.46, .72, 1.22); db = (B, 22, 1.56, .78, 1.32)
    link = grp("link", [wall("lw", 1.0, 1.45, 1.35, 41, h=.24, wmin=.26, wmax=.5), box("lintel", [0, 1.55, .1], [1.0, .22, 1.35], CL, round=.25), box("roofstones", [-.45, 1.5, 0], [.75, .18, 1.25], SC[1], round=.3, rotate=[0, 0, 7])],
                at=[0, 0, 0], rotate=[0, r3(math.degrees(math.atan2(1.24, 2.84))), 0])
    link["children"][0]["children"][-1]["size"] = [2.0, 3, 3]
    stone = [grp("domes", [grp("A", a, at=A), grp("B", b, at=B), link,
                           inside("ia", 1.55, 2.75, A), inside("ib", 1.65, 3.3, B), doorway("da", *da), doorway("db", *db)]),
             porch("pa", *da), porch("pb", *db),
             ball("capa", [A[0], 2.76, A[2]], [.42, .2, .42], CL), ball("capb", [B[0], 3.31, B[2]], [.44, .22, .44], CL)]
    mo = tufts([(r3(c[0]+rr*sin(t)), .11, r3(c[2]+rr*cos(t)), .55) for c, rr, ts in ((A, 1.55, (-100, -75, -52, -35, 38, 62)), (B, 1.65, (-18, 56, 80, 100, 140, 185))) for t in ts], 6)
    return ("Mass: two corbelled beehive huts of different height joined by a low flat-roofed passage, built of low stone rings stepping in to a cap stone. Cut: head joints in every ring, the hollow inside, a low doorway in each. Added: jamb slabs, heavy lintels, sills, moss.",
            tags("hut", ["beehive hut", "clochan", "stone hut", "monk cell", "double beehive hut"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss"), style=["rustic"], setting=["home", "mountain", "ruins"]),
            [L("Stone", stone, .93), mo])


@design("architecture/buildings")
def oratory():
    X, Z, H = 1.62, 1.62, 2.25; lean = 6.5
    dw, dh = .82, 1.55
    st = []
    def face(n, seed, yaw, extra=()):
        half = X-.02
        w = wall("w", half, H, .42, seed, h=.38, wmin=.45, wmax=.9, extra=extra, tilt=1.2)
        taper = math.tan(math.radians(lean))
        for s in (-1, 1): w["children"].append(box(f"batter{s}", [s*(half+1-.03), H/2, 0], [2, 4, 2], SC[2], mode="sub", rotate=[0, 0, r3(s*lean)]))
        return turn(n, yaw, [grp("lean", [w], at=[0, 0, Z-.21], rotate=[r3(-lean), 0, 0])])
    door = box("door_cut", [0, dh/2, 0], [dw, dh, 1.4], DARK, mode="sub")
    win = grp("win", [box("r", [0, 1.25, 0], [.3, .42, 1.4], DARK), cyl("a", [0, 1.46, 0], .15, 1.4, DARK, axis="z")], mode="sub")
    st += [face("front", 51, 0, [door]), face("back", 52, 180), face("east", 53, 90), face("west", 54, -90, [win])]
    core = [box("inner_fill", [0, H/2, 0], [2.35, H, 2.35], DARK), box("open", [0, dh/2, 1.0], [dw, dh, 1.4], DARK, mode="sub")]
    st.insert(0, grp("fill", core))
    rn = random.Random(9)
    taper = math.tan(math.radians(lean))
    for i in range(6):
        y = H/6*(i+.5); e = X-.03-y*taper-.2
        for sx in (-1, 1):
            for sz in (-1, 1):
                lx, lz = (.7, .5) if (i+(sx > 0)+(sz > 0)) % 2 else (.5, .7)
                st.append(block(f"q{i}{sx}{sz}", [sx*(e+.26-lx/2), y, sz*(e+.26-lz/2)], [lx, H/6-.025, lz], SC[(i+sx+sz) % 4], i*7+sx+sz*2, .14, 1))
    jz = lambda y: Z-.02-y*math.tan(math.radians(lean))
    st += [box("jamb", [dw/2+.17, dh/2, jz(.8)-.1], [.34, dh+.02, .5], SC[2], round=.1, rotate=[r3(-lean), 0, 0], mirror="x"), box("lintel", [0, dh+.17, jz(dh)-.12], [1.55, .34, .52], CL, round=.14),
           box("sill", [0, .06, Z+.08], [1.25, .13, .55], SC[1], round=.2)]
    # slab roof: courses of slates stepping in to the point
    ang = 46; e = 1.66; y0 = H; rise = e*math.tan(math.radians(ang)); n = 7; roof = []
    roof.append(box("eave_bed", [0, H-.02, 0], [2*(e-.12), .12, 2*(e-.12)], SC[3]))
    pyr = [box("core", [0, H+rise/2, 0], [2*e, rise, 2*e], J)]
    for i, yaw in enumerate((0, 90, 180, 270)):
        pyr.append(turn(f"slope{i}", yaw, [box("c", R([0, y0+rise-.16+3*cos(ang), 3*sin(ang)]), [12, 6, 10], J, mode="sub", rotate=[ang, 0, 0])], mode="sub"))
    roof.append(grp("pyr", pyr))
    sl = e/math.cos(math.radians(ang))
    for j in range(n):
        t = j/n; ew = e*(1-t); y = y0+rise*t+.03; m = max(1, round(2*ew/.55)); w = 2*ew/m
        for i, yaw in enumerate((0, 90, 180, 270)):
            kids = []
            for k in range(m):
                x = -ew+w*(k+.5)
                kids.append(box(f"s{k}", R([x, y+.07+rn.uniform(-.008, .008), ew-.13]), R([w-.025, .11, .5]), rn.choice((SC[0], SC[2], CL, SC[1])), round=.18, rotate=[r3(ang-12), r3(rn.uniform(-1.5, 1.5)), 0]))
            roof.append(turn(f"r{j}_{i}", yaw, kids))
    top = y0+rise
    fin = [box("neck", [0, top-.02, 0], [.34, .2, .34], CL, round=.2), ball("egg", [0, top+.27, 0], [.34, .52, .34], CL)]
    mo = tufts([(x, .1, z, w) for x, z, w in ((-1.45, Z+.02, .6), (-.9, Z+.02, .4), (1.35, Z+.02, .7), (Z+.02, .9, .6), (Z+.02, -.7, .5), (-Z-.02, .2, .7), (.3, -Z-.02, .8))], 7)
    return ("Mass: a small square stone chapel with battered walls of big uneven blocks under a pyramid of stone slates in courses. Cut: the doorway, a small round-headed window. Added: jamb slabs, a great lintel, an egg finial, moss.",
            tags("chapel", ["oratory", "stone chapel", "hermit cell", "celtic chapel", "shrine"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss"), setting=["church", "ruins"]),
            [L("Stone", st+roof+fin, .93), mo])


@design("architecture/buildings")
def ringfort():
    Ro, Ri, H = 4.35, 3.15, 1.95
    st, ys = drum("d", 0, H, lambda y: Ro+.14*(1-y/H), .33, 31, .66, .45)
    ga = 38
    gate = turn("gate_cut", ga, [box("p", [0, .65, 3.9], [1.0, 1.3, 2.6], DARK), cyl("a", [0, 1.3, 3.9], .5, 2.6, DARK, axis="z")], mode="sub")
    niche = turn("niche_cut", 205, [box("p", [0, .6, Ri], [.8, 1.2, 1.0], DARK), cyl("a", [0, 1.2, Ri], .4, 1.0, DARK, axis="z")], mode="sub")
    court = cyl("court", [0, 2.5, 0], Ri, 6, "#77746b", mode="sub")
    inner_beds = grp("beds", [ring_("b", .635, .66, Ri+.3, Ri-.3, J), ring_("b2", 1.29, 1.315, Ri+.3, Ri-.3, J)], mode="seam", blend=.024)
    inner_heads = [grp(f"ih{i}", [box("h", [0, 0, 0], [.022, .62, .4], J)], at=[0, .33+.655*i, 0], rotate=[0, 7*i, 0], mode="seam", blend=.022, repeat=rad(30+3*i, Ri)) for i in range(3)]
    fort = grp("Fort", st+[court, inner_beds, *inner_heads, gate, niche])
    walk = [grp("flags", [ring_("f", H-.02, H+.09, Ro-.1, Ri-.04, CL), box("j", [0, H+.09, Ri+.4], [.022, .3, 1.4], J, mode="seam", blend=.02)])]
    walk = [grp("flags", [ring_("f", H-.02, H+.09, Ro-.1, Ri-.04, CL), grp("j", [box("j", [0, 0, 0], [.022, .3, 1.0], J)], at=[0, H+.09, 0], mode="seam", blend=.022, repeat=rad(38, (Ro+Ri)/2)),
                          turn("gap", ga, [box("g", [0, 2.0, 3.0], [1.0, .001, .001], J)], mode="sub")])]
    para = [ring_("para", H+.05, H+.32, Ro+.02, Ro-.4, SC[0]), grp("pj", [box("j", [0, 0, 0], [.022, .5, .6], J)], at=[0, H+.2, 0], mode="seam", blend=.022, repeat=rad(52, Ro-.18))]
    for i in range(22):
        a = 360*i/22+5
        para.append(turn(f"m{i}", a, [block("a", [0, H+.47, Ro-.19], [.62, .34, .44], SC[i % 4], i, .16), block("cap", [0, H+.68, Ro-.19], [.68, .11, .50], CL, i+31, .3)]))
    # stair up the inner face
    steps = []
    for i in range(8):
        a = 248+i*7.0; h = (i+1)*(H+.09)/8
        steps.append(turn(f"step{i}", a, [box("s", [0, h/2, Ri-.36], R([.44, h, .78]), SC[(i+2) % 4], round=.05)]))
    front = [turn("gate_stones", ga, [box("jamb", [.66, .66, Ro+.02], [.34, 1.34, .46], CL, round=.18, mirror="x"),
                                      grp("arch", [cyl("o", [0, 1.3, Ro+.02], .86, .42, CL, axis="z", round=.08), cyl("i", [0, 1.3, Ro+.02], .5, 1, CL, axis="z", mode="sub"), box("up", [0, 1.8, Ro], [3, 1, 2], CL, mode="intersect"),
                                                   box("v", [0, 1.3, Ro], [.024, 2.2, 1], J, mode="seam", blend=.022, rotate=[0, 0, 32], mirror="x")]),
                                      box("sill", [0, .05, Ro+.2], [1.3, .11, .6], SC[1], round=.2)])]
    ground = [cyl("turf", [0, .05, 0], Ri+.05, .1, "#6f7c3e"), *[ball(f"t{i}", R([rr*sin(a), .09, rr*cos(a)]), [d, .09, d*.8], c, blend=.03) for i, (a, rr, d, c) in enumerate(((20, 1.6, 1.1, "#7d8a46"), (100, 2.2, .8, "#66723a"), (170, 1.2, 1.3, "#76834a"), (250, 1.9, .7, "#66723a"), (320, 2.3, .9, "#7d8a46")))]]
    mo = around_(Ro+.14, (-150, -130, -115, -95, -80, -55, -38, -15, -2, 12, 25, 55, 70, 85, 105, 120, 145, 165, 190), .12, .75)
    return ("Mass: a great ring wall of uneven coursed stone round a turf court, with a flagged wall walk and a parapet of capped blocks on the outer edge. Cut: the arched gateway, a chamber door in the inner face, joints inside and out. Added: a stone stair up the inner face, gate jambs and arch stones, moss.",
            tags("fort", ["ringfort", "ring fort", "stone fort", "cashel", "hillfort", "enclosure"], "ground", mats(Stone=STONE | {"hollow": True}, Moss="moss", Turf="grass"), setting=["castle", "ruins", "town"]),
            [L("Stone", [fort, *walk, *para, *steps, *front], .93), mo, L("Turf", ground, .98)])


# ---------------------------------------------------------------- ramparts (all: stone 2.6 high, 1.0 thick)
RH, RT = 2.6, 1.0
def rampart_body(half, seed, x=0, extra=()):
    return wall("wall", half, RH, RT, seed, h=.33, wmin=.34, wmax=.74, at=[x, 0, 0], extra=extra, tilt=2.2)
def mz(spots, z=RT/2): return tufts([(x, y, s*(z+.01), w*.9) for x, y, w, h in spots for s in (1, -1)], 12)


@design("architecture/walls")
def wall_rampart():
    half = 2.25
    W, WL, WD = "#8d6a4a", "#a98a64", "#5f452f"
    stone = [rampart_body(half, 61)]
    wood = [box("joist", [0, RH+.06, .1], [.14, .13, 1.5], WD, repeat=lin(6, 1, 1, .86, 0, 0)),
            box("strut", [0, RH-.16, .58], [.11, .13, .34], WD, rotate=[-38, 0, 0], repeat=lin(6, 1, 1, .86, 0, 0)),
            grp("deck", [box("d", [0, RH+.18, .1], [2*half, .12, 1.56], WL), box("j", [0, RH+.18, .1], [.014, .4, 2], WD, mode="seam", blend=.018, repeat=lin(17, 1, 1, .25, 0, 0))]),
            box("kerb", [0, RH+.16, .85], [2*half, .18, .14], W, round=.12)]
    # open rail in front
    wood += [box("post", [0, RH+.62, .80], [.13, .9, .13], W, round=.15, repeat=lin(6, 1, 1, .875, 0, 0)), ball("knob", [0, RH+1.08, .80], [.17, .12, .17], WL, repeat=lin(6, 1, 1, .875, 0, 0)),
             box("rail", [0, RH+.94, .80], [2*half, .10, .10], WL, round=.2), box("rail2", [0, RH+.56, .80], [2*half, .08, .08], W, round=.2)]
    # plank breastwork at the back: tall shields between posts, low boards in the gaps
    for i in range(4):
        x = -1.6875+1.125*i
        wood += [planks(f"shield{i}", .66, 1.12, .11, "#9a7854" if i % 2 else "#8f6e4c", at=[x, RH+.2, -.56], m=4),
                 box(f"sp{i}", [x-.36, RH+.82, -.56], [.12, 1.3, .17], W, round=.15), box(f"sp2{i}", [x+.36, RH+.82, -.56], [.12, 1.3, .17], W, round=.15),
                 box(f"cap{i}", [x, RH+1.38, -.56], [.9, .11, .2], WL, round=.2), box(f"batten{i}", [x, RH+.95, -.49], [.68, .1, .05], W)]
    wood += [planks(f"low{i}", .34, .5, .09, W, at=[x, RH+.2, -.56]) for i, x in enumerate((-1.125, 0, 1.125))]
    wood += [planks(f"lowe{s}", .1, .5, .09, W, at=[s*2.2, RH+.2, -.56], m=2) for s in (-1, 1)]
    wood += [box("back_rail", [0, RH+.5, -.56], [2*half, .09, .14], W)]
    return ("Mass: a thick stretch of coursed stone carrying a timber wall walk on joists and struts. Added: an open post rail on the near side, a plank breastwork of four tall shields between posts on the far side. Ends flat and square, sockets at the ends.",
            tags("wall", ["rampart", "fort wall", "palisade wall", "defensive wall", "wall walk"], "ground", mats(Stone=STONE, Moss="moss", Wood="oak"), sockets=wall_ends(half), setting=["castle", "town"]),
            [L("Stone", stone, .93), mz([(-1.6, .08, .6, .2), (.2, .06, .7, .16), (1.7, .1, .5, .2), (-.6, .6, .3, .08), (1.0, 1.2, .24, .06)]), L("Wood", wood, .8)])


@design("architecture/walls")
def wall_rampart_stairs():
    half = 2.25
    stone = [rampart_body(half, 62)]
    for i in range(5):
        x = -1.8+.9*i
        stone.append(grp(f"flag{i}", [block("f", [x, RH+.07, .12], [.885, .15, .80], [SC[0], CL, SC[2]][i % 3], i, .12, .6)]))
    ends = box("e", [0, 3, 0], [2*half, 6, 4], CL, mode="intersect")
    par = [box("core", [0, RH+.22, -.33], [2*half, .46, .34], SC[0]), box("pj", [0, RH+.22, -.33], [.022, .46, .6], J, mode="seam", blend=.022, repeat=lin(8, 1, 1, .5625, 0, 0)),
           box("pb", [0, RH+.23, -.33], [5, .022, .6], J, mode="seam", blend=.022)]
    stone += [grp("parapet", par), *merlons("m", [-1.6875, -.5625, .5625, 1.6875], RH+.42, .66, .50, .40, z=-.33)]
    n = 12; rise = (RH+.14)/n; run = .265; x0 = -1.55
    for i in range(n):
        h = rise*(i+1); x = x0+run*i
        stone.append(box(f"tread{i}", R([x-.01, h-.07, .93]), R([run+.03, .14, .86]), "#b4b0a3", round=.14))
        stone.append(box(f"riser{i}", R([x+.02, h-.18, .90]), R([run-.04, .16, .7]), "#605e56"))
    x1 = x0+run*n-run/2; slope_ = math.degrees(math.atan2(rise, run)); xs_, xe = x0-run/2, x1+.05
    cutter = box("wedge", R([(xs_+xe)/2-4*sin(slope_), (xe-xs_)/2*math.tan(math.radians(slope_))-.27+4*cos(slope_), 0]), [12, 8, 3], SC[1], mode="sub", rotate=[0, 0, r3(slope_)])
    wedge = wall("under", (xe-xs_)/2, RH, .62, 67, h=.3, wmin=.3, wmax=.6, at=[(xs_+xe)/2, 0, .79])
    stone.append(grp("flight", [wedge, cutter]))
    stone.append(box("landing", R([x0+run*n+.12, RH+.07, .84]), [.56, .15, .80], CL, round=.14))
    stone.append(grp("landing_pier", [wall("p", .28, RH, .66, 66, h=.33, wmin=.2, wmax=.4)], at=[x0+run*n+.12, 0, .80]))
    wood = [box("mat", [x0-.45, .035, .86], [.55, .07, .85], W), box("ml", [x0-.45, .035, .86], [.012, .2, 1], WD, mode="seam", blend=.014, repeat=lin(3, 1, 1, .14, 0, 0))]
    return ("Mass: the same thick coursed rampart with a flagged walk and a stone parapet with four capped merlons at the back. Added: a solid stone stair up the near face to a landing, a plank step board at its foot. Ends flat and square, sockets at the ends.",
            tags("wall", ["rampart stairs", "fort wall with steps", "stone rampart", "defensive wall", "wall with stairs"], "ground", mats(Stone=STONE, Moss="moss", Wood="oak"), sockets=wall_ends(half), setting=["castle", "town"]),
            [L("Stone", stone, .93), mz([(-1.9, .08, .5, .2), (1.9, .08, .5, .2), (-.6, .06, .6, .14)], RT/2), L("Wood", wood, .8)])


@design("architecture/gates")
def gate_stone_tower():
    half = 3.0; PI, PO = 1.05, 1.72; PH = 2.75
    stone = []
    for s in (-1, 1):
        stone.append(wall(f"stub{s}", (half-PO)/2+.01, RH, RT, 70+s, h=.33, wmin=.34, wmax=.66, at=[s*(half+PO)/2, 0, 0]))
        stone.append(wall(f"pier{s}", (PO-PI)/2, PH, 1.24, 73+s, h=.34, wmin=.24, wmax=.5, at=[s*(PO+PI)/2, 0, 0], tilt=1))
        stone += merlons(f"m{s}_", [s*2.06, s*2.66], RH, .44, .46, RT*.62, seed=4+s)
        stone.append(block(f"pcap{s}", [s*(PO+PI)/2, PH+.08, 0], [PO-PI+.08, .18, 1.32], CL, 6+s, .14))
    wood = [box("lintel", [0, PH+.02, .46], [2*PI+.9, .36, .3], WD, round=.08, mirror="z"),
            box("joist", [0, PH+.24, 0], [.15, .14, 1.36], W, repeat=lin(7, 1, 1, .47, 0, 0)),
            grp("floor", [box("d", [0, PH+.37, 0], [3.0, .13, 1.5], WL), box("j", [0, PH+.37, 0], [.014, .4, 2], WD, mode="seam", blend=.018, repeat=lin(11, 1, 1, .26, 0, 0))])]
    F = PH+.43; PX, PZ, TH = 1.32, .60, 1.65
    wood += [box("corner", [sx*PX, F+TH/2, sz*PZ], [.17, TH, .17], W, round=.12) for sx in (-1, 1) for sz in (-1, 1)]
    for sz in (-1, 1):
        wood += [box(f"rail{sz}", [0, F+.66, sz*PZ], [2*PX, .12, .14], WL, round=.15), box(f"board{sz}", [0, F+.32, sz*(PZ+.01)], [.24, .62, .06], "#8d5a35", repeat=lin(10, 1, 1, .26, 0, 0)),
                 box(f"plate{sz}", [0, F+TH, sz*PZ], [2*PX+.3, .15, .17], WD, round=.1), box(f"mid{sz}", [0, F+TH/2, sz*PZ], [.11, TH, .11], W)]
        wood += [rod(f"knee{sz}{sx}", (sx*PX, F+1.12, sz*PZ), (sx*(PX-.5), F+TH-.04, sz*PZ), .055, W) for sx in (-1, 1)]
    for sx in (-1, 1):
        wood += [box(f"srail{sx}", [sx*PX, F+.66, 0], [.14, .12, 2*PZ], WL, round=.15), box(f"sboard{sx}", [sx*(PX+.01), F+.32, 0], [.06, .62, .22], "#8d5a35", repeat=lin(1, 1, 4, 0, 0, .25)),
                 box(f"splate{sx}", [sx*PX, F+TH, 0], [.17, .15, 2*PZ+.3], WD, round=.1)]
    # gable roof, ridge front to back
    A = 36; ov = PX+.3; rise = ov*math.tan(math.radians(A)); base = F+TH+.02; apex = base+rise; sl = ov/math.cos(math.radians(A))
    rn = random.Random(5); slate = []
    for s in (-1, 1):
        kids = [box("bed", [s*sl/2, 0, 0], [sl+.04, .07, 2*PZ+.55], "#4f5358")]
        rows = 5; st_ = sl/rows
        for j in range(rows):
            m = 4 if j % 2 else 5; wz = (2*PZ+.62)/m
            for k in range(m):
                kids.append(box(f"t{j}_{k}", R([s*(st_*(j+.5)+.03), .075+rn.uniform(-.006, .006), -PZ-.31+wz*(k+.5)]), R([st_+.09, .06, wz-.02]), rn.choice(("#6d7176", "#7c7f80", "#63686d", "#83827c")), round=.15, rotate=[0, 0, s*3.5]))
        slate.append(grp(f"slope{s}", kids, at=[0, apex, 0], rotate=[0, 0, -s*A]))
    slate.append(rod("ridge", (0, apex+.12, -PZ-.34), (0, apex+.12, PZ+.34), .085, "#8a5c3e"))
    for sz in (-1, 1):
        wood += [box(f"king{sz}", [0, (base+apex)/2, sz*PZ], [.11, rise, .11], W)]
        wood += [rod(f"barge{sz}{s}", (0, apex-.05, sz*(PZ+.24)), (s*(PX+.26), base-.04+.02, sz*(PZ+.24)), .07, WD) for s in (-1, 1)]
        wood += [rod(f"strut{sz}{s}", (0, base+.1, sz*PZ), (s*.66, base+rise*.45, sz*PZ), .045, W) for s in (-1, 1)]
    doors, irons, parts = {}, {}, {}
    for name, s in (("left", -1), ("right", 1)):
        d, i_, p = door_set(PI, 2.45, -.28, hinge=s, x=s*PI/2, open_=58)
        doors[name] = d; irons[name] = i_
        parts[f"{name}_leaf"] = {**p, "layers": [f"Wood_{name}", f"Metal_{name}"]}
    stone.append(box("thr", [0, .03, 0], [2*PI+.1, .07, 1.1], SC[1]))
    mt = mats(Stone=STONE, Moss="moss", Wood="oak", Roof="slate", Wood_left="oak", Wood_right="oak", Metal_left="wrought_iron", Metal_right="wrought_iron")
    return ("Mass: two stone piers with a stretch of the rampart at each side (capped merlons), heavy timber lintels over the way through, a timber watch tower on top: plank floor, posts, railed walls, open above, under a slate gable roof. Added: two iron-bound plank leaves, standing open. Sockets at the wall ends.",
            tags("gate", ["gatehouse", "fort gate", "tower gate", "watch tower gate", "stone gate"], "ground", mt, parts=parts, sockets=wall_ends(half), setting=["castle", "town"]),
            [L("Stone", stone, .93), mz([(-2.5, .08, .6, .2), (2.3, .08, .5, .18), (-1.4, .06, .4, .16), (1.45, .07, .4, .2), (2.7, 1.2, .2, .07)], RT/2+.02), L("Wood", wood, .8), L("Roof", slate, .85)]
            + [L(f"Wood_{n}", doors[n], .75) for n in doors] + [L(f"Metal_{n}", irons[n], .45, .8) for n in irons])


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh08/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        layers = [l for l in layers if l["shapes"]]
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
