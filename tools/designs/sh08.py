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
    body = [box("core", [0, (y0+y1)/2, 0], [2*half, y1-y0-.02, th-.12], "#77746b")]+courses("s", half, ys, th, seed, wmin=wmin, wmax=wmax, gap=.022, tilt=tilt)
    for q in body[1:]: q["round"] = round(q["round"]*.55, 2)
    body += [box("ends", [0, (y0+y1)/2, 0], [2*half, y1-y0+1, th+1], "#817e75", mode="intersect"), *extra]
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
    kids = [planks("planks", w, h, .09, "#8d5a35", at=[x-px, y, 0]), box("ledge", [x-px, y+h*.5, .05], [w-.08, .12, .05], W, round=.15, repeat=lin(1, 2, 1, 0, h*.58, 0))]
    irons = [box("strap", [x-px-.04*-hinge, y+h*.5, .085], [w-.14, .065, .025], IR, repeat=lin(1, 2, 1, 0, h*.58, 0)),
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
                           box("g", [dx, 1.75, Z+.35], [1.25, .5, .8], THD, mode="sub"), ball("brow", [dx, 2.19, Z+.13], [1.75, .5, .66], "#bb9d73", blend=.2)])]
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
        for j in range(9):
            t = j/8
            pts = []
            for x in px:
                ye, ze = E-.02, zf(x)+.30
                y = ye+(ry(x)-.12-ye)*(1-t); z = q*ze*t
                pts.append((x, y+.012*((j+int(x*3)) % 2), z, .23 if j else .25))
            courses_.append(spl(f"thatch{q}{j}", pts, "#b5966a" if j % 3 else "#bd9f72", blend=.14))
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
    col, col2 = "#b09168", "#bb9d73"; out = []
    for q in (1, -1):
        kids = [box("bed", [0, th*.5, q*run/2], [2*half, th, run], col, round=.22),
                box("lap", [0, th*.86, q*run*.73], [2*half+.05, th*.55, run*.52], col2, round=.45, blend=.09),
                box("top", [0, th*.9, q*run*.2], [2*half+.03, th*.45, run*.42], col2, round=.45, blend=.09),
                box("comb", [0, th*1.45, q*run*.55], [.022, th*.8, run*1.2], THD, mode="seam", blend=.017, repeat=lin(int(2*half/.16), 1, 1, .16, 0, 0)),
                box("bite", [0, th*.4, q*(run+.06)], [.12, 1, .16], THD, mode="sub", rotate=[0, 45, 0], repeat=lin(int(2*half/.37), 1, 1, .37, 0, 0))]
        kids += [cyl(f"verge{e}", [e*(half-.04), th*.55, q*run/2], th*.62, run, col2, axis="z", round=.6, blend=.07) for e in (-1, 1)]
        kids += [cyl("lip", [0, th*.55, q*(run-.08)], th*.55, 2*half-.1, col, axis="x", round=.5, blend=.08)]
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
def mz(spots, z=RT/2): return tufts([(x, y, s*(z-.04), w*.9) for x, y, w, h in spots for s in (1, -1)], 12)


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
    first = len(stone)
    n = 11; rise = (RH+.14)/n; run = .29; x0 = -1.6
    for i in range(n):
        h = rise*(i+1); x = x0+run*i
        stone.append(box(f"tread{i}", R([x-.01, h-.06, 1.0]), R([run+.05, .12, 1.02]), "#c6c2b3", round=.14))
        stone.append(box(f"riser{i}", R([x+.03, h-.19, .96]), R([run-.04, .2, .9]), "#4e4c46"))
    x1 = x0+run*n-run/2; slope_ = math.degrees(math.atan2(rise, run)); xs_, xe = x0-run/2, x1+.05
    cutter = box("wedge", R([(xs_+xe)/2-4*sin(slope_), (xe-xs_)/2*math.tan(math.radians(slope_))-.27+4*cos(slope_), 0]), [12, 8, 3], SC[1], mode="sub", rotate=[0, 0, r3(slope_)])
    wedge = wall("under", (xe-xs_)/2, RH, .8, 67, h=.3, wmin=.3, wmax=.6, at=[(xs_+xe)/2, 0, .9])
    for q in wedge["children"]:
        if q["color"] in STONES: q["color"] = SC[3] if STONES.index(q["color"]) % 2 else "#6e6b63"
    stone.append(grp("flight", [wedge, cutter]))
    stone.append(box("landing", R([x0+run*n+.12, RH+.07, 1.0]), [.56, .15, 1.02], CL, round=.14))
    stone.append(grp("landing_pier", [wall("p", .28, RH, .66, 66, h=.33, wmin=.2, wmax=.4)], at=[x0+run*n+.12, 0, 1.0]))
    def flip(q):
        q = dict(q)
        if "at" in q: q["at"] = [-q["at"][0], q["at"][1], q["at"][2]]
        if "rotate" in q: q["rotate"] = [q["rotate"][0], -q["rotate"][1], -q["rotate"][2]]
        return q
    stone[first:] = [flip(q) if q["name"] != "flight" else {**q, "children": [flip(c) for c in q["children"]]} for q in stone[first:]]
    wood = [box("mat", [-(x0-.45), .035, 1.0], [.55, .07, .85], W), box("ml", [-(x0-.45), .035, 1.0], [.012, .2, 1], WD, mode="seam", blend=.014, repeat=lin(3, 1, 1, .14, 0, 0))]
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
            [L("Stone", stone, .93), mz([(-2.5, .08, .6, .2), (2.3, .08, .5, .18), (-1.4, .06, .4, .16), (1.45, .07, .4, .2)], RT/2), L("Wood", wood, .8), L("Roof", slate, .85)]
            + [L(f"Wood_{n}", doors[n], .75) for n in doors] + [L(f"Metal_{n}", irons[n], .45, .8) for n in irons])


# ================================================================ PART 2
WG, WGL, WGD = "#8d6a4a", "#a98a64", "#5f452f"
def water(x, y, z, size): return {"for": "water", "at": R([x, y, z]), "size": size}


@design("architecture/gates")
def gate_drawbridge():
    half = 2.5; PI = 1.1
    stone = []
    for s in (-1, 1):
        stone.append(wall(f"stub{s}", (half-PI)/2, RH, RT, 80+s, h=.36, wmin=.36, wmax=.7, at=[s*(half+PI)/2, 0, 0]))
        x = s*(PI+.28)
        stone += [block(f"cr{s}{i}", [s*(PI+.3+.47*i), RH+.12, (-1)**i*.02], [.45, .26, RT+.04], [CL, SC[0], SC[2]][i], 4+i+s, .2, 3) for i in range(3)]
    stone.append(box("thr", [0, .06, -.02], [2*PI+.1, .14, 1.04], SC[1], round=.08))
    wood = [box("post", [PI-.02, 1.56, .36], [.26, 3.12, .28], WG, round=.1, mirror="x"), box("post_b", [PI-.02, 1.56, -.36], [.24, 3.12, .26], WG, round=.1, mirror="x"),
            box("tie", [PI-.02, 3.0, 0], [.2, .2, 1.0], WGD, mirror="x"), rod("knee", (PI-.1, 2.2, .38), (PI-.55, 2.62, .38), .07, WGD, mirror="x"),
            box("lintel", [0, 2.72, .36], [2*PI+.6, .24, .3], WGD, round=.08), box("lintel_b", [0, 2.72, -.36], [2*PI+.6, .24, .3], WGD, round=.08),
            box("beam", [0, 3.19, .42], [2*PI+1.3, .28, .3], WGL, round=.1), box("beam_b", [0, 3.19, -.3], [2*PI+1.1, .26, .28], WG, round=.1)]
    doors, irons, parts = {}, {}, {}
    for name, s in (("left", -1), ("right", 1)):
        d, i_, p_ = door_set(PI-.14, 2.45, -.36, hinge=s, x=s*(PI-.14)/2, y=.12, open_=72)
        doors[name], irons[name] = d, i_; parts[f"{name}_leaf"] = {**p_, "layers": [f"Wood_{name}", f"Metal_{name}"]}
    z0, z1, bw = .48, 3.1, 1.92
    lc = (z0+z1)/2
    deck = [box("deck", [0, .14, lc], [bw, .11, z1-z0], WGL), box("j", [0, .14, lc], [3, .4, .016], WGD, mode="seam", blend=.02, repeat=lin(1, 1, 11, 0, 0, .235)),
            box("edge", [bw/2-.06, .13, lc], [.16, .18, z1-z0], WG, mirror="x", round=.1), box("bearer", [0, .05, z1-.2], [bw+.1, .1, .2], WGD), box("bearer2", [0, .05, lc], [bw+.1, .1, .18], WGD)]
    x = bw/2-.06
    rail = [box("rpost", [x, .62, lc], [.13, .92, .13], WG, round=.15, repeat=lin(1, 1, 3, 0, 0, 1.15), mirror="x"), box("rail", [x, 1.04, lc], [.12, .11, z1-z0-.15], WGL, round=.2, mirror="x"),
            box("rail2", [x, .62, lc], [.08, .09, z1-z0-.3], WG, mirror="x"), rod("br", (x, .2, lc-1.1), (x, .98, lc-.05), .045, WGD, mirror="x"), rod("br2", (x, .2, lc+.05), (x, .98, lc+1.1), .045, WGD, mirror="x")]
    irons_b = [box("band", [0, .2, z0+.25], [bw+.04, .03, .1], IR, repeat=lin(1, 1, 2, 0, 0, 1.9)) , cyl("axle", [0, .14, z0+.02], .075, bw+.22, IR, axis="x")]
    irons_b[0]["at"] = R([0, .19, lc])
    parts["bridge"] = {"layers": ["Wood_bridge", "Metal_bridge"], "joint": "hinge", "pivot": [0, .14, z0+.02], "axis": [1, 0, 0]}
    mt = mats(Stone=STONE, Moss="moss", Wood="oak", Wood_bridge="oak", Metal_bridge="wrought_iron", Wood_left="oak", Wood_right="oak", Metal_left="wrought_iron", Metal_right="wrought_iron")
    mo = tufts([(x, .08, s*(RT/2+.01), w) for x, w in ((-2.2, .7), (-1.5, .5), (1.45, .6), (2.25, .5)) for s in (1, -1)]+[(-1.9, RH+.26, .2, .5), (2.1, RH+.26, -.15, .4)], 14)
    return ("Mass: two stubs of the rampart in big coursed stone with cap stones, a heavy timber frame of posts and doubled lintels, two plank leaves standing open, and a plank drawbridge lowered in front with a rail each side on its own hinge axle. Sockets at the wall ends.",
            tags("gate", ["drawbridge", "drawbridge gate", "castle gate", "fort gate", "moat gate"], "ground", mt, parts=parts, sockets=wall_ends(half), setting=["castle", "town"]),
            [L("Stone", stone, .93), mo, L("Wood", wood, .8)] + [L(f"Wood_{n}", doors[n], .75) for n in doors] + [L(f"Metal_{n}", irons[n], .45, .8) for n in irons]
            + [L("Wood_bridge", deck+rail, .8), L("Metal_bridge", irons_b, .45, .8)])


def pile_frame(xs, zs, top, lean=0):
    """Round piles with foot collars, crossed braces on the long and end faces."""
    out = []
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            out += [cyl(f"pile{i}{j}", [x, top/2, z], .13, top, WG if (i+j) % 2 else WGD, round=.05), cyl(f"foot{i}{j}", [x, .1, z], .16, .2, WGD, round=.3), cyl(f"head{i}{j}", [x, top-.1, z], .16, .14, WGL, round=.3)]
    y0, y1 = .35, top-.3
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for z in (zs[0], zs[-1]):
            out += [rod(f"bx{i}{z}a", (a, y0, z+.07), (b, y1, z+.07), .06, WG), rod(f"bx{i}{z}b", (a, y1, z-.07), (b, y0, z-.07), .06, WGL)]
    for x in (xs[0], xs[-1]):
        for k, (a, b) in enumerate(zip(zs, zs[1:])):
            out += [rod(f"bz{x}{k}a", (x+.07, y0, a), (x+.07, y1, b), .06, WG), rod(f"bz{x}{k}b", (x-.07, y1, a), (x-.07, y0, b), .06, WGL)]
    return out


def wattle_run(n, half, y0, y1, c="#9a7650", c2="#7f5e3c"):
    """A woven panel along x: stakes, rods passing in front and behind by turns."""
    p = .095; m = int((y1-y0)/p); xs = max(2, round(2*half/.42))
    out = [box("back", [0, (y0+y1)/2, 0], [2*half, y1-y0, .035], "#5c432c")]
    for j in range(m):
        y = y0+p*(j+.6); q = 1 if j % 2 else -1
        pts = [(-half+2*half*i/(xs*2), y, q*(.045 if i % 2 else -.01), .045) for i in range(xs*2+1)]
        out.append(spl(f"rod{j}", pts, c if j % 2 else c2))
    out.append(cyl("stake", [0, (y0+y1)/2+.06, 0], .05, y1-y0+.12, WGD, repeat=lin(xs+1, 1, 1, 2*half/xs, 0, 0)))
    return grp(n, out)


@design("architecture/docks")
def platform_piles():
    X, Z, T = 2.1, 1.75, 2.1
    wood = pile_frame([-1.8, 0, 1.8], [-1.45, 0, 1.45], T)
    wood += [box("bearer", [0, T+.02, -1.45], [2*X+.45, .2, .22], WGD, round=.2, repeat=lin(1, 1, 3, 0, 0, 1.45)),
             cyl("joist", [0, T+.19, 0], .08, 2*Z+.35, WG, axis="z", repeat=lin(8, 1, 1, .58, 0, 0))]
    wood[-2]["at"] = [0, T+.02, 0]
    wood += [grp("floor", [box("d", [0, T+.31, 0], [2*X+.1, .12, 2*Z+.1], WGL), box("j", [0, T+.31, 0], [.016, .4, 6], WGD, mode="seam", blend=.022, repeat=lin(17, 1, 1, .24, 0, 0))])]
    F = T+.37; rails = []
    for q in (1, -1):
        wood.append(box(f"cap{q}", [0, F+.86, q*(Z-.02)], [2*X+.1, .1, .12], WGL, round=.3)); wood.append(box(f"capx{q}", [q*(X-.02), F+.86, 0], [.12, .1, 2*Z+.1], WGL, round=.3))
        rails.append(grp(f"rz{q}", [wattle_run("w", X-.08, F, F+.84)], at=[0, 0, q*(Z-.04)]))
        rails.append(turn(f"rx{q}", 90, [wattle_run("w", Z-.08, F, F+.84)], at=[q*(X-.04), 0, 0]))
    posts = [(x, z) for x in (-X+.04, -.7, .7, X-.04) for z in (-Z+.04, Z-.04)]+[(x, z) for x in (-X+.04, X-.04) for z in (-.58, .58)]
    for i, (x, z) in enumerate(posts):
        wood += [cyl(f"rp{i}", [x, F+.52, z], .085, 1.1, WG, round=.1), cyl(f"rk{i}", [x, F+1.1, z], .1, .08, WGD, round=.5)]
    return ("Mass: a square plank deck on joists and bearers over nine round piles. Added: crossed braces between the outer piles, a waist-high woven hazel rail on posts round all four sides.",
            tags("platform", ["pile platform", "raised platform", "stilt deck", "lookout platform", "crannog platform", "jetty"], "ground", mats(Wood="oak", Wicker="wicker"), setting=["harbour", "town"]),
            [L("Wood", wood, .8), L("Wicker", rails, .85)])


@design("architecture/docks")
def walkway_defended():
    X, Z, T = 3.2, 1.15, 1.9
    wood = pile_frame([-2.9, -.97, .97, 2.9], [-.95, .95], T)
    wood += [box("bearer", [0, T+.02, .95], [2*X+.2, .2, .2], WGD, round=.2, mirror="z"), box("joist", [0, T+.17, 0], [.16, .14, 2*Z+.35], WG, repeat=lin(10, 1, 1, .68, 0, 0)),
             grp("floor", [box("d", [0, T+.29, 0], [2*X+.2, .12, 2*Z+.1], WGL), box("j", [0, T+.29, 0], [.016, .4, 4], WGD, mode="seam", blend=.022, repeat=lin(26, 1, 1, .25, 0, 0))])]
    F = T+.35; rn = random.Random(6)
    for q in (1, -1):
        wood += [box(f"rail{q}a", [.3, F+.3, q*(Z-.11)], [2*X-.7, .1, .08], WGD), box(f"rail{q}b", [.3, F+.8, q*(Z-.11)], [2*X-.7, .1, .08], WGD)]
        x = -2.55
        k = 0
        while x < X-.02:
            h = rn.uniform(.95, 1.42); r = rn.uniform(.07, .088)
            wood.append(lathe(f"spike{q}_{k}", [R([x])[0], T+.1, R([q*Z])[0]], [[R([r])[0], 0], [R([r*.92])[0], R([h-.0])[0]], [.008, R([h+.3])[0]]], rn.choice((WG, WGL, "#80603f"))))
            x += .2; k += 1
    wood += [box("end_post", [-X+.08, F+.4, Z-.08], [.15, .9, .15], WG, mirror="z"), box("end_rail", [X-.05, F+.55, 0], [.09, .1, 2*Z-.1], WGD)]
    wood += [lathe(f"end_spike{k}", [X, T+.1, R([z])[0]], [[.08, 0], [.075, 1.1], [.008, 1.4]], WG) for k, z in enumerate((-.72, -.36, 0, .36, .72))]
    # the watch hut
    hx, hw_, hd = .35, .95, .82; E = F+1.85
    wood += [box(f"hp{i}{j}", [hx+a*hw_, (F+E)/2, b*hd], [.17, E-F+.1, .17], WG, round=.1) for i, a in enumerate((-1, 1)) for j, b in enumerate((-1, 1))]
    wood += [box("plate", [hx, E, hd], [2*hw_+.3, .14, .15], WGD, mirror="z"), box("tie", [hx+hw_, E, 0], [.15, .13, 2*hd], WGD), box("tie2", [hx-hw_, E, 0], [.15, .13, 2*hd], WGD),
             box("hback", [hx, F+.75, -hd], [2*hw_, 1.4, .09], "#7d5c3c"), box("hbj", [hx, F+.75, -hd], [.016, 2, .4], WGD, mode="seam", blend=.02, repeat=lin(8, 1, 1, .23, 0, 0))]
    A = 42; ov = hd+.3; apex = E+ov*math.tan(math.radians(A))-.06; run = ov/math.cos(math.radians(A))
    roof = [grp("Thatch", [straw("s", apex, A, run, hw_+.34, .24)], at=[hx, 0, 0])]
    wood += [rod(f"barge{e}{q}", (hx+e*(hw_+.36), E+.02, q*(ov+.06)), (hx+e*(hw_+.36), apex+.55, -q*.2), .055, WGD) for e in (-1, 1) for q in (-1, 1)]
    wood += [box(f"king{e}", [hx+e*hw_, (E+apex)/2, 0], [.11, apex-E, .11], WG) for e in (-1, 1)]
    return ("Mass: a long plank walkway on eight round piles with crossed braces. Added: a breastwork of pointed stakes of uneven height along both sides and across one end, the other end open, and a small thatched watch hut with crossed barge poles standing on the deck.",
            tags("walkway", ["defended walkway", "stockade walk", "pile bridge", "jetty", "crannog walkway", "palisade bridge"], "ground", mats(Wood="oak", Thatch={"material": "thatch", "hollow": True}), setting=["harbour", "castle"]),
            [L("Wood", wood, .8), L("Thatch", roof, .97)])


def humped(n, half, depth, top, edge, arches, seed, caps=True):
    """A humped stone bridge along x: parapet line from `edge` at the ends to `top` mid span; arches (cx, radius, springing height)."""
    rn = random.Random(seed); Rt = (half**2+(top-edge)**2)/(2*(top-edge)); yc = top-Rt
    ytop = lambda x: yc+math.sqrt(Rt*Rt-x*x); ang = lambda x: r3(-math.degrees(math.asin(x/Rt)))
    Hp = .48; W_ = depth/2
    def arc(nm, r, w, c, y): return cyl(nm, [0, y, 0], r, w, c, axis="z")
    body = [box("mass", [0, top/2, 0], [2*half, top, depth], SC[0]), arc("hump", Rt-.08, depth+1, SC[0], yc)]
    body[1]["mode"] = "intersect"
    trough = grp("trough", [box("above", [0, top, 0], [2*half+1, 2*(top-edge)+1.6, depth-.62], "#77746b"), {**arc("deckline", Rt-Hp-.08, depth, "#77746b", yc), "mode": "sub"}], mode="sub")
    body.append(trough)
    for i, (cx, r, sp) in enumerate(arches):
        body.append(grp(f"arch{i}", [box("leg", [cx, sp/2-.1, 0], [2*r, sp+.2, depth+1], "#55534c"), cyl("round", [cx, sp, 0], r, depth+1, "#55534c", axis="z")], mode="sub"))
    # joints on the faces
    y = .34; k = 0
    while y < top-.2:
        body.append(box(f"bed{k}", [0, y, 0], [2*half+1, .022, depth+1], J, mode="seam", blend=.022))
        off = .29*(k % 2)
        body.append(box(f"head{k}", [off-.14, y-.16, 0], [.022, .30, depth+1], J, mode="seam", blend=.02, repeat=lin(int(2*half/.58), 1, 1, .58, 0, 0)))
        y += .32; k += 1
    stones = []
    for q in (1, -1):
        for i in range(int(half*7)):
            x = rn.uniform(-half+.3, half-.3); j = rn.randrange(0, max(1, int((ytop(x)-.5)/.32))); yy = .34+.32*j-.16
            if any(math.hypot(x-cx, yy-sp) < r+.55 or (abs(x-cx) < r+.35 and yy < sp) for cx, r, sp in arches): continue
            stones.append(box(f"s{q}{i}", R([x, yy, q*(W_-.06)]), [r3(rn.uniform(.3, .55)), .285, .17], rn.choice(STONES), round=.3))
    for i, (cx, r, sp) in enumerate(arches):
        m = max(9, int(math.pi*(r+.17)/.3))
        for q in (1, -1):
            for j in range(m):
                a = 180*(j+.5)/m; rr = r+.17
                stones.append(box(f"v{i}{q}{j}", R([cx+rr*cos(a), sp+rr*sin(a), q*(W_-.08)]), R([math.pi*rr/m-.02, .36, .24]), CL if j % 2 else SC[2], round=.14, rotate=[0, 0, r3(a-90)]))
        body.append({**box(f"clear{i}", [cx, sp/2-.1, 0], [2*r-.04, sp+.2, depth+1], "#55534c"), "mode": "add"}) if False else None
    body = [b for b in body if b]
    m = int(2*half/.52); w = 2*half/m
    for i in range(m):
        x = -half+w*(i+.5); y = ytop(x)
        for q in (1, -1):
            if caps: stones.append(box(f"cap{q}{i}", R([x, y-.08, q*(W_-.155)]), R([w-.022, .2, .38]), rn.choice((CL, SC[2], "#989589")), round=.3, rotate=[0, 0, ang(x)]))
        stones.append(box(f"flag{i}", R([x, y-Hp-.11, 0]), R([w-.02, .12, depth-.55]), rn.choice((SC[1], SC[3], "#8a877d")), round=.15, rotate=[0, 0, ang(x)]))
    return body, stones, ytop


def cutwater(n, x, z, h, seed, q=1):
    """A half-round buttress pier with a pointed stone cap."""
    return grp(n, [cyl("drum", [x, h/2, z], .34, h, SC[1], round=.04), cyl("b1", [x, .36, z], .37, .04, J, mode="seam"), cyl("b2", [x, .72, z], .37, .04, J, mode="seam"),
                   cyl("ring", [x, h+.05, z], .39, .14, CL, round=.2), lathe("point", [x, h+.1, z], [[.36, 0], [.27, .2], [.12, .42], [.01, .55]], SC[2])])


@design("architecture/bridges")
def bridge_arch_celtic():
    half, D = 3.2, 2.3
    body, st, ytop = humped("b", half, D, 2.85, 1.75, [(0, 1.75, .25)], 3)
    st += [cutwater(f"c{a}{q}", a*2.35, q*(D/2), .95, 2) for a in (-1, 1) for q in (-1, 1)]
    mo = tufts([(x, .08, q*(D/2+.3 if abs(x) > 2 and abs(x) < 2.7 else D/2), w) for q in (1, -1) for x, w in ((-2.95, .7), (-2.3, .7), (2.3, .6), (2.95, .7))], 17)
    return ("Mass: a solid stone elevation with a humped top line, one round arch cut through and the roadway sunk between two parapets. Cut: coursed joints. Added: a ring of arch stones on both faces, capping stones and paving flags following the hump, four pointed cutwater piers, moss.",
            tags("bridge", ["stone bridge", "humpback bridge", "arch bridge", "packhorse bridge", "old bridge"], "ground", mats(Stone=STONE, Moss="moss"), setting=["town", "farm", "mountain"]),
            [L("Stone", [grp("body", body), *st], .93), mo])


@design("architecture/bridges")
def bridge_two_arch():
    half, D = 3.9, 2.2
    body, st, ytop = humped("b", half, D, 2.7, 1.7, [(-1.65, 1.15, .4), (1.65, 1.15, .4)], 5)
    st += [cutwater(f"c{a}{q}", a, q*(D/2), h, 2) for a, h in ((-3.2, .8), (0, 1.0), (3.2, .8)) for q in (-1, 1)]
    mo = tufts([(x, .08, q*(D/2+.32), w) for q in (1, -1) for x, w in ((-3.2, .7), (-.15, .6), (.2, .5), (3.2, .7))], 18)
    return ("Mass: a long stone elevation with a humped top line, two round arches cut through and the roadway sunk between parapets. Cut: coursed joints. Added: arch stones on both faces, capping stones and paving flags following the hump, three cutwater piers on each side, moss.",
            tags("bridge", ["two arch bridge", "double arch bridge", "stone bridge", "river bridge", "old bridge"], "ground", mats(Stone=STONE, Moss="moss"), setting=["town", "farm", "mountain"]),
            [L("Stone", [grp("body", body), *st], .93), mo])


@design("architecture/docks")
def sluice():
    rn = random.Random(4); stone = []
    hs = [2.0, 2.0, 1.95, 1.62, 1.3, .98, .66]; zs = [-1.55, -1.02, -.49, .04, .52, 1.0, 1.48]; dz = [.55, .54, .54, .5, .5, .5, .5]
    for s in (-1, 1):
        for i, (h, z, d) in enumerate(zip(hs, zs, dz)):
            n = max(2, round(h/.32)); hh = h/n
            for j in range(n):
                top = j == n-1
                w = .86+(.04 if top else rn.uniform(-.04, .03)); cut = rn.uniform(.36, .62) if (i+j) % 2 else rn.uniform(.55, .7)
                xl = s*1.33-w/2
                for k, (u, v) in enumerate(((0, cut), (cut, 1))):
                    stone.append(block(f"w{s}{i}{j}{k}", [xl+w*(u+v)/2, hh*(j+.5)+rn.uniform(-.01, .01), z+(.06 if j % 2 else -.04)*(0 < i < 6)], [w*(v-u)-.018, hh-.016, d+(.02 if top else rn.uniform(-.06, .07))], CL if top else STONES[(i*3+j+s+k*2) % 6], i*11+j+s+k*3, .2, 3))
            stone.append(box(f"core{s}{i}", [s*1.33, (h-.15)/2, z], [.62, h-.15, d+.04], "#6c6a62"))
    stone += [block(f"floor{i}{j}", [-.6+.6*i, .07, -1.55+.62*j], [.585, .16, .6], SC[(i+j) % 4], i*5+j, .14, 2) for i in range(3) for j in range(6)]
    zg = -.2
    wood = [box("post", [.84, 1.45, zg], [.17, 2.8, .24], WG, round=.1, mirror="x"), box("mid_post", [0, 2.29, zg+.1], [.13, .66, .1], WG),
            box("head", [0, 2.65, zg], [2.25, .2, .26], WGL, round=.15), box("peg", [.84, 2.86, zg], [.14, .26, .16], WGD, mirror="x"), box("peg2", [0, 2.82, zg], [.12, .2, .14], WGD),
            box("sill", [0, .2, zg], [1.8, .14, .32], WGD), box("guide", [.72, .95, zg+.12], [.09, 1.5, .08], WGD, mirror="x")]
    gate = [box("boards", [0, .93, zg], [1.54, 1.42, .1], "#83613f"), box("j", [0, .93, zg], [3, .016, .4], WGD, mode="seam", blend=.022, repeat=lin(1, 8, 1, 0, .17, 0)),
            box("batten", [.5, .95, zg+.06], [.14, 1.5, .08], WGL, round=.15, mirror="x"), box("batten_b", [.5, .95, zg-.06], [.14, 1.5, .08], WG, mirror="x"),
            box("stem", [0, 1.95, zg], [.12, .95, .09], WG, round=.1), box("handle", [0, 2.36, zg], [.5, .11, .11], WGL, round=.4)]
    iron = [box("band", [0, .45, zg+.11], [1.5, .08, .03], IR, repeat=lin(1, 2, 1, 0, .9, 0))]
    mo = tufts([(x, .1, z, w) for x, z, w in ((-1.78, -1.0, .6), (-1.75, .9, .6), (1.78, -.4, .6), (1.76, 1.2, .5), (-.85, 1.55, .5), (.85, .9, .4))]+[(-1.33, 2.03, -1.3, .5), (1.33, 2.0, -.5, .4), (1.33, 1.02, .9, .35)], 19)
    mt = mats(Stone=STONE, Moss="moss", Wood="oak", Wood_gate="oak", Metal_gate="wrought_iron")
    return ("Mass: two thick stone wing walls stepping down toward the front, a flagged channel floor between them, a timber frame across it. The plank gate with battens, iron bands and a lifting stem slides up in the frame. Water socket behind the gate.",
            tags("sluice", ["sluice gate", "water gate", "floodgate", "weir", "mill sluice", "lock gate"], "ground", mt, setting=["farm", "town"],
                 sockets={"water": water(0, .9, -1.1, 1.4)}, parts={"gate": {"layers": ["Wood_gate", "Metal_gate"], "joint": "slide", "pivot": [0, .93, zg], "axis": [0, 1, 0]}}),
            [L("Stone", stone, .93), mo, L("Wood", wood, .8), L("Wood_gate", gate, .8), L("Metal_gate", iron, .45, .8)])


@design("architecture/bridges")
def clapper_bridge():
    rn = random.Random(12); stone = []
    for i, x in enumerate((-1.9, 0, 1.9)):
        y = 0
        for j, h in enumerate((.3, .27, .28)):
            w = .82-.08*j+rn.uniform(-.04, .06); d = 1.72-.08*j+rn.uniform(-.06, .06)
            if j == 1:
                for k, q in enumerate((-1, 1)): stone.append(block(f"p{i}{j}{k}", [x+rn.uniform(-.04, .04), y+h/2, q*d/4], [w, h-.008, d/2-.02], STONES[(i+j+k) % 6], i*9+j+k, .3, 5))
            else: stone.append(block(f"p{i}{j}", [x+rn.uniform(-.04, .04), y+h/2, rn.uniform(-.03, .03)], [w, h+.012, d], STONES[(i*2+j) % 6], i*9+j, .25, 4))
            y += h
    for i, (a, b) in enumerate(((-2.35, -.02), (.02, 2.35))):
        for k, q in enumerate((-1, 1)):
            w = rn.uniform(.7, .78); x = (a+b)/2+rn.uniform(-.04, .04)
            stone.append(box(f"slab{i}{k}", R([x, .965+rn.uniform(-.012, .012), q*.4]), R([b-a-.02, .24, w]), [CL, SC[2], "#989589", SC[0]][i*2+k], round=.22, rotate=[0, r3(rn.uniform(-1.8, 1.8)), r3(rn.uniform(-.8, .8))]))
    r2 = random.Random(3)
    for i in range(14):
        x = r2.uniform(-2.3, 2.3); q = r2.choice((-1, 1))
        stone.append(box(f"chip{i}", R([x, 1.09, q*r2.uniform(.72, .82)]), R([r2.uniform(.12, .3), r2.uniform(.07, .14), r2.uniform(.1, .2)]), SC[0], mode="sub", rotate=[r3(r2.uniform(20, 50)), r3(r2.uniform(0, 90)), r3(r2.uniform(20, 50))]))
    mo = tufts([(x, .08, q*.86, w) for q in (1, -1) for x, w in ((-2.1, .6), (-1.65, .5), (-.2, .6), (1.75, .5), (2.15, .6))]+[(-1.2, 1.08, .72, .4), (1.4, 1.08, -.7, .45), (.1, 1.08, .74, .3)], 20)
    return ("Mass: three rough piers of stacked slabs carrying two spans, each of two great flat slabs side by side. Chipped edges, moss round the feet.",
            tags("bridge", ["clapper bridge", "slab bridge", "stone footbridge", "stepping bridge", "ancient bridge"], "ground", mats(Stone=STONE, Moss="moss"), setting=["farm", "mountain"]),
            [L("Stone", stone, .94), mo])


@design("props/monuments")
def cross_terrace():
    rn = random.Random(5); stone = []; A = 2.05; top = .72
    stone.append(box("core", [0, top/2-.05, 0], [2*A-.3, top-.1, 2*A-.3], "#77746b"))
    for yaw in (0, 90, 180, 270):
        kids = []
        for j, (y0, y1) in enumerate(((0, .3), (.3, .56))):
            x = -A; k = 0
            while x < A-.2:
                w = min(rn.uniform(.45, .8), A-x)
                if A-x-w < .25: w = A-x
                kids.append(box(f"s{j}{k}", R([x+w/2, (y0+y1)/2, A-.2+rn.uniform(-.015, .015)]), R([w-.02, y1-y0-.012, .4]), rn.choice(STONES), round=.14)); x += w; k += 1
        stone.append(turn(f"side{yaw}", yaw, kids))
    n = 6; w = 2*(A+.04)/n
    stone += [box(f"flag{i}{j}", R([-A-.04+w*(i+.5), top-.08+rn.uniform(-.008, .008), -A-.04+w*(j+.5)]), R([w-.022, .17, w-.022]), rn.choice((CL, SC[2], "#989589", SC[0])), round=.1) for i in range(n) for j in range(n)]
    # steps on the front, between two cheek stones
    for k in range(3):
        h = top-.02-.23*(k+1)+.05; z = A+.16+.3*k
        stone.append(box(f"step{k}", R([.25, h/2, z]), R([1.7, h, .34]), [CL, SC[2], CL][k], round=.1))
    stone += [box(f"cheek{s}", [.25+s*.98, .24, A+.45], [.24, .34, 1.05], SC[2], round=.15, rotate=[30, 0, 0]) for s in (-1, 1)]
    stone += [box(f"cheekf{s}", [.25+s*.98, .12, A+.5], [.26, .24, .95], SC[1], round=.1) for s in (-1, 1)]
    # plinth and ringed cross
    cz = -.35
    stone += [box("base1", [0, top+.14, cz], [1.2, .3, 1.0], SC[2], round=.08), box("base2", [0, top+.42, cz], [.86, .28, .72], CL, round=.08)]
    y0 = top+.54; cy = y0+2.2
    shaft = [box("shaft", [0, (y0+cy+.62)/2, cz], [.44, cy+.62-y0, .3], "#98958a", round=.04, cone=.04),
             box("arms", [0, cy, cz], [1.52, .38, .28], "#98958a", round=.05),
             grp("ring", [cyl("o", [0, cy, cz], .6, .2, CL, axis="z", round=.1), cyl("i", [0, cy, cz], .43, 1, CL, axis="z", mode="sub")]),
             box("head", [0, cy+.68, cz], [.5, .16, .36], CL, round=.25), box("arm_end", [.78, cy, cz], [.12, .46, .33], CL, round=.2, mirror="x")]
    carve = []
    for q in (1, -1):
        zf = cz+q*.15
        carve += [box(f"panel{q}", [0, y0+.85, zf], [.28, 1.35, .06], "#6a675f", mode="sub"),
                  *[cyl(f"knot{q}{i}", [0, y0+.34+.34*i, cz+q*.12], .135, .07, CL, axis="z", round=.3) for i in range(4)],
                  *[cyl(f"knoth{q}{i}", [0, y0+.34+.34*i, cz+q*.15], .06, .1, "#6a675f", axis="z", mode="sub") for i in range(4)],
                  cyl(f"boss{q}", [0, cy, cz+q*.14], .15, .1, CL, axis="z", round=.6),
                  cyl(f"groove{q}", [0, cy, zf], .25, .06, "#6a675f", axis="z", mode="sub"), cyl(f"boss2{q}", [0, cy, cz+q*.13], .17, .09, CL, axis="z", round=.6),
                  *[ball(f"stud{q}{i}", [a*.52, cy, cz+q*.14], [.15, .15, .09], CL) for i, a in enumerate((-1, 1))], ball(f"studt{q}", [0, cy+.36, cz+q*.14], [.15, .15, .09], CL)]
    notch = [cyl(f"notch{a}{b}", [a*.245, cy+b*.22, cz], .085, 1, J, axis="z", mode="sub") for a in (-1, 1) for b in (-1, 1)]
    altar = [box("leg", [.33, top+.2, .72], [.24, .42, .5], SC[1], round=.12, mirror="x"), box("mid", [0, top+.19, .66], [.5, .4, .34], SC[3], round=.1), box("table", [0, top+.47, .72], [1.15, .17, .66], CL, round=.15, rotate=[0, 2, 0])]
    mo = tufts([(x, .08, z, w) for x, z, w in ((-1.5, A, .7), (-2.05, .6, .7), (-2.05, -1.2, .6), (2.05, 1.1, .6), (2.05, -.7, .7), (-.3, -A, .8), (1.7, A, .4))], 22)
    return ("Mass: a square stone terrace of two courses with a flagged top, three front steps between cheek stones, and on a two-step plinth a tall ring-headed cross with sunk shaft panel, knots, bosses and notched armpits, a low stone table before it, moss.",
            tags("cross", ["high cross", "celtic cross", "stone cross", "monument", "cross on steps", "shrine"], "ground", mats(Stone=STONE | {"finish": ["carved"]}, Moss="moss"), style=["ornate"], setting=["graveyard", "church"]),
            [L("Stone", stone+[grp("Cross", shaft+notch+carve)]+altar, .92), mo])


@design("architecture/garden")
def spring_niche():
    rn = random.Random(8); stone = []
    aw, sp = .72, 1.75; zb = -.45
    # back wall in courses, stepping down at the sides, the niche cut in
    wk = []
    for j in range(8):
        y0 = .3*j; half = 1.5 if j < 5 else (1.2 if j == 5 else .9)
        x = -half; k = 0
        while x < half-.05:
            w = rn.uniform(.32, .6)
            if half-x-w < .26: w = half-x
            if y0 < sp+aw+.2: wk.append(box(f"s{j}{k}", R([x+w/2, y0+.15, zb]), R([w-.02, .29, .72+rn.uniform(-.05, .04)]), rn.choice(STONES), round=.18))
            x += w; k += 1
    def hole(n, r, z0, z1, c): return grp(n, [box("r", [0, (sp+.0)/2+.3, (z0+z1)/2], [2*r, sp-.6, z1-z0], c), cyl("a", [0, sp, (z0+z1)/2], r, z1-z0, c, axis="z")], mode="sub")
    wall_ = [box("core", [0, .75, zb], [2.9, 1.5, .5], "#6c6a62"), box("core2", [0, 1.7, zb], [1.9, 1.2, .5], "#6c6a62"), *wk, hole("niche", aw, zb-.06, zb+1, "#66635b"),
             hole("shelf", .17, zb-.3, zb+.1, DARK)]
    wall_[-1]["children"] = [box("r", [0, 1.55, zb-.1], [.3, .26, .4], DARK), cyl("a", [0, 1.68, zb-.1], .15, .4, DARK, axis="z")]
    stone.append(grp("wall", wall_))
    m = 11
    for j in range(m):
        a = 180*(j+.5)/m; rr = aw+.2
        stone.append(box(f"v{j}", R([rr*cos(a), sp+rr*sin(a), zb+.1]), R([math.pi*rr/m-.015, .42, .72]), CL if j % 2 else SC[2], round=.2, rotate=[0, 0, r3(a-90)]))
    stone += [block(f"jamb{s}{i}", [s*(aw+.2), .2+.39*i, zb+.14], [.4+(.08 if i % 2 else 0), .375, .66], CL if i % 2 else SC[0], i+s*3, .16, 2) for s in (-1, 1) for i in range(5) if .2+.39*i < sp+.1]
    # the spring stone in a round trough, a kerbed pool before it
    stone += [ball("head", [0, .86, zb+.2], [.36, .46, .34], SC[1]), box("spout_cut", [0, .82, zb+.4], [.1, .08, .2], DARK, mode="sub", round=.3)]
    stone.append(grp("trough", [lathe("t", [0, 0, .12], [[.55, 0], [.6, .06], [.62, .5], [.64, .6]], SC[2]), lathe("in", [0, 0, .12], [[0, .34], [.46, .36], [.49, .7]], "#55534c", mode="sub"),
                                grp("tj", [box("j", [0, 0, 0], [.022, 1.4, .5], J)], at=[0, .35, .12], mode="seam", blend=.02, repeat=rad(9, .6))]))
    stone.append(box("pedestal", [0, .35, -.02], [.6, .7, .3], SC[3], round=.1)) if False else None
    stone = [s_ for s_ in stone if s_]
    stone.append(cyl("bed", [0, .045, .2], 1.32, .09, "#6a675f"))
    for j in range(13):
        a = -8+196*j/12
        stone.append(turn(f"kerb{j}", 90-a, [box("k", [0, .13, 1.36], [.34, .28+rn.uniform(-.03, .03), .34], rn.choice((CL, SC[2], SC[0])), round=.25)], at=[0, 0, .08]))
    mo = tufts([(x, .08, z, w) for x, z, w in ((-1.45, -.05, .6), (-1.0, 1.25, .5), (1.2, 1.0, .5), (1.5, -.1, .6), (.3, 1.58, .4))]+[(-1.1, 1.55, -.4, .4), (.9, 1.83, -.4, .4), (.2, 2.9, -.3, .45)], 23)
    return ("Mass: a coursed stone back wall stepping down at the sides with a deep round-headed niche and a small inner recess, a ring of arch stones and jambs, a carved spring stone over a round trough, and a half ring of kerb stones for the pool. Water sockets in the trough and the pool.",
            tags("well", ["spring", "holy well", "spring niche", "wall fountain", "fountain", "water source"], "ground", mats(Stone=STONE, Moss="moss"), setting=["church", "town", "ruins"],
                 sockets={"trough": water(0, .52, .12, .9), "pool": water(0, .16, .95, .7), "spout": {"for": "water", "at": R([0, .82, zb+.38]), "dir": [0, 0, 1], "size": .08}}),
            [L("Stone", stone, .93), mo])


@design("props/monuments")
def graveyard_walled():
    X, Z, H = 2.5, 2.0, .82
    rn = random.Random(10)
    def low(n, x0, x1, at_z, yaw=0, seed=1):
        half = (x1-x0)/2; c = (x0+x1)/2
        w = wall("w", half, H, .42, seed, h=.27, wmin=.3, wmax=.58, tilt=4)
        m = max(1, round(2*half/.3)); st = 2*half/m
        cope = [box(f"cope{i}", R([-half+st*(i+.5), H+.09, 0]), R([st-.02, .22+rn.uniform(-.04, .05), .46]), rn.choice((CL, SC[2], SC[0])), round=.3, rotate=[0, r3(rn.uniform(-4, 4)), r3(rn.uniform(-5, 5))]) for i in range(m)]
        return turn(n, yaw, [w, *cope], at=[c, 0, at_z] if yaw == 0 else [at_z, 0, c])
    gx0, gx1 = .65, 1.65
    stone = [low("back", -X, X, -Z+.21, seed=31), low("fl", -X, gx0, Z-.21, seed=32), low("fr", gx1, X, Z-.21, seed=33),
             low("west", -Z+.4, Z-.4, -X+.21, 90, 34), low("east", -Z+.4, Z-.4, X-.21, 90, 35)]
    def head(n, x, z, w, h, yaw, lean, c):
        return turn(n, yaw, [grp("lean", [box("s", [0, (h-w/2)/2, 0], [w, h-w/2, .2], c, round=.06), cyl("top", [0, h-w/2, 0], w/2, .2, c, axis="z", round=.1),
                                          cyl("ring", [0, h-w/2, .1], w*.3, .05, "#6a675f", axis="z", mode="sub"), cyl("boss", [0, h-w/2, .08], w*.19, .07, c, axis="z", round=.4),
                                          box("cv", [0, (h-w/2)*.45, .1], [w*.14, (h-w/2)*.6, .06], "#6a675f", mode="sub"), box("ch", [0, (h-w/2)*.6, .1], [w*.5, w*.14, .06], "#6a675f", mode="sub")], rotate=[lean, 0, 0])], at=[x, 0, z])
    stone += [head("h1", -1.35, -1.05, .68, 1.65, 4, -4, "#98958a"), head("h2", .55, -1.2, .6, 1.8, -6, 3, SC[2])]
    stone += [turn(f"slab{i}", yaw, [box("s", [0, .1, 0], [.62, .13, 1.15], c, round=.15), box("line", [0, .17, 0], [.38, .04, .85], J, mode="seam", blend=.022)], at=[x, 0, z]) for i, (x, z, yaw, c) in enumerate(((-1.25, .2, 3, SC[0]), (.55, .15, -5, CL)))]
    stone.append(box("gpost", [gx0+.02, .55, Z-.21], [.24, 1.1, .46], CL, round=.15)); stone.append(box("gpost2", [gx1-.02, .55, Z-.21], [.24, 1.1, .46], CL, round=.15))
    ground = [box("turf", [0, .05, 0], [2*X-.5, .1, 2*Z-.5], "#6f7c3e"), box("sill", [(gx0+gx1)/2, .03, Z-.2], [1.0, .06, .44], "#8a857a"),
              *[ball(f"t{i}", R([x, .09, z]), [d, .09, d*.75], c, blend=.03) for i, (x, z, d, c) in enumerate(((-1.7, 1.1, .9, "#7d8a46"), (-.3, -.3, 1.2, "#66723a"), (1.6, .7, .8, "#76834a"), (1.6, -1.2, 1.0, "#66723a"), (-.4, 1.3, .7, "#76834a")))]]
    gl, gw = gx0+.14, gx1-.14
    px, zg = gl, Z-.21
    gate = [box("pale", [(gw-gl)/2, .5, 0], [.11, .8, .06], WG, round=.2, repeat=lin(5, 1, 1, .15, 0, 0)), box("rail", [(gw-gl)/2, .3, -.04], [gw-gl, .09, .05], WGD, repeat=lin(1, 2, 1, 0, .42, 0))]
    gate[1]["at"] = R([(gw-gl)/2, .51, -.04]); gate[0]["at"] = R([(gw-gl)/2, .53, 0])
    iron = [box("hinge", [.12, .3, .035], [.24, .05, .02], IR, repeat=lin(1, 2, 1, 0, .42, 0))]
    iron[0]["at"] = [.12, .51, .035]
    mo = tufts([(x, .08, q*Z, w) for q in (1, -1) for x, w in ((-2.1, .7), (-.8, .5), (2.1, .6))]+[(q*X, .08, z, .6) for q in (-1, 1) for z in (-1.0, .9)], 24)
    mt = mats(Stone=STONE, Moss="moss", Turf="grass", Wood_gate="oak", Metal_gate="wrought_iron")
    return ("Mass: a low coursed wall with rough coping round a turf plot. Added: two round-headed headstones carved with ringed crosses, two flat grave slabs, gate posts and a small paling gate on its own hinge, moss.",
            tags("graveyard", ["cemetery", "walled graveyard", "burial ground", "churchyard", "graves"], "ground", mt, setting=["graveyard", "church"],
                 parts={"gate": {"layers": ["Wood_gate", "Metal_gate"], "joint": "hinge", "pivot": R([px, 0, zg]), "axis": [0, 1, 0]}}),
            [L("Stone", stone, .93), mo, L("Turf", ground, .98), L("Wood_gate", [grp("g", gate, at=[px, 0, zg])], .8), L("Metal_gate", [grp("g", iron, at=[px, 0, zg])], .45, .8)])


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
