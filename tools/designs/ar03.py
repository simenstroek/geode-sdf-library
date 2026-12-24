"""AR03: redos (Celtic sickle and door ring, Norse shuttered window, Korean roof corner) and the Celtic house kit.
Usage: python tools/designs/ar03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from ar01 import rod, spl, M, tags, R, wall_ends
from ar02 import twist, walls2
from ce03 import torus
from he03 import weave
from no05 import plait
from he16 import up

TYPES, FUN = {}, {}
def design(path):
    def f(fn): TYPES[fn.__name__] = path; FUN[fn.__name__] = fn; return fn
    return f
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
def path(n, pts, c, r=None, **k):
    """spline through (x, y, z) with one radius, or (x, y, z, r)."""
    return spl(n, [p if r is None else (*p, r) for p in pts], c, **k)


# ================================================================ PART 1
@design("celtic/props/tools")
def sickle_bronze():
    BR, ED, DK, W, WD = "#b09458", "#d9c38a", "#7c6534", "#85512f", "#4f2e1a"
    Ro, cy = .118, .228
    def circle(p, q, s):
        (ax, ay), (bx, by), (cx, cy_) = p, q, s
        d = 2*(ax*(by-cy_)+bx*(cy_-ay)+cx*(ay-by))
        ux = ((ax*ax+ay*ay)*(by-cy_)+(bx*bx+by*by)*(cy_-ay)+(cx*cx+cy_*cy_)*(ay-by))/d
        uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy_*cy_)*(bx-ax))/d
        return ux, uy, math.hypot(ax-ux, ay-uy)
    P = lambda r, a: (r*cos(a), r*sin(a))
    tip = P(Ro, 212)
    def lune(n, w_neck, w_top, t, c, z=0):
        ux, uy, r = circle(P(Ro-.0035, 208), P(Ro-w_top, 80), P(Ro-w_neck, -12))
        return grp(n, [cyl("outer", [0, cy, z], Ro, t, c, axis="z"), cyl("inner", [R([ux])[0], R([cy+uy])[0], z], R([r])[0], t+.02, c, axis="z", mode="sub"),
                       box("below", [-.10, cy-.215, z], [.36, .30, t+.03], c, mode="sub")])
    blade = lune("plate", .030, .034, .012, BR)
    edge = lune("edge", .040, .047, .0065, ED)
    hx = Ro-.014
    for g in (blade, edge):
        g["children"].append(box("heel", [.10, cy-.135, 0], [.20, .20, .05], BR, mode="sub"))
    neck = grp("neck", [box("shank", [Ro-.016, (cy-.030+.122)/2, 0], [.026, cy-.030-.122, .012], BR, round=.08),
                        box("shoulder", [Ro-.016, cy-.036, 0], [.031, .016, .016], DK, round=.25)])
    ferr = [cyl("ferrule", [hx, .118, 0], .0215, .034, BR, round=.12), torus("f1", .0215, .0050, ED, at=[hx, .134, 0], face="y"), torus("f2", .0215, .0050, ED, at=[hx, .104, 0], face="y")]
    grip = [lathe("grip", [hx, 0, 0], [[.012, 0], [.025, .005], [.027, .017], [.019, .030], [.0215, .055], [.0225, .075], [.019, .104]], W),
            torus("g", .0225, .0032, WD, at=[hx, .030, 0], face="y")]
    return ("Mass: one thin crescent cut from flat bronze plate (a disc minus an off-centre disc) that narrows to a sharp point, with a thinner bright cutting edge inside, "
            "a short tang into a ringed ferrule and a turned grip with a knob.",
            tags("sickle", ["bronze sickle", "reaping hook", "harvest tool", "golden sickle", "druid sickle"], "held", M(Bronze="bronze", Wood="lumber"), setting=["farm"]),
            [L("Bronze", [blade, edge, neck, *ferr], .3, .85), L("Wood", grip, .55)])


@design("celtic/props/hardware")
def door_ring():
    IR, IRL, IRD = "#6b7178", "#949ba2", "#474b50"
    t = .024
    def disc(n, x, y, r, c=None, **k): return cyl(n, [x, y, 0], r, t, c or IR, axis="z", **k)
    def cut(n, x, y, r): return cyl(n, [x, y, 0], r, t+.05, IR, axis="z", mode="sub")
    def fleur(n, at, ang, ln=.066):
        petal = [(0, -.034, .022), (.028, .006, .021), (.054, .022, .017), (.076, .012, .013), (.078, -.012, .008)]
        curls = grp("curls", [path("petal", [(x, y, 0, r) for x, y, r in petal], IR), box("flat", [.05, 0, 0], [.16, .16, t], IR, mode="intersect")], mirror="x")
        return grp(n, [curls, almond("tip", [0, .040, 0], .031, ln, t, IR), box("waist", [0, -.028, 0], [.066, .022, t], IR, round=.2), box("neck", [0, -.062, 0], [.046, .075, t], IR)], at=at, rotate=[0, 0, ang])
    plate = [disc("hub", 0, 0, .040), box("diamond", [0, 0, 0], [.130, .130, t], IR, rotate=[0, 0, 45]),
             cut("web_a", .088, .088, .050), cut("web_b", -.088, .088, .050), cut("web_c", .088, -.088, .050), cut("web_d", -.088, -.088, .050),
             fleur("top", [0, .128, 0], 0), fleur("left", [-.116, .0, 0], 90, .058), fleur("right", [.116, 0, 0], -90, .058), fleur("foot", [0, -.140, 0], 180, .064)]
    rivets = [ball(f"rivet{i}", [x, y, t/2], [.036, .036, .026], IRL) for i, (x, y) in enumerate(((0, .140), (.128, 0), (-.128, 0), (0, -.150)))]
    staple = grp("staple", [box("foot", [0, .004, .022], [.066, .080, .030], IR, round=.2), cyl("barrel", [0, -.004, .048], .031, .074, IRL, round=.2),
                            torus("band_t", .030, .0085, IRD, at=[0, .030, .048], face="y"), torus("band_b", .030, .0085, IRD, at=[0, -.038, .048], face="y")])
    Rr = .112
    ring_ = [torus("ring", Rr, .0205, IRL, at=[0, -Rr, .048]),
             grp("knuckle", [cyl("k", [0, 0, 0], .030, .056, IR, axis="x", round=.25), torus("b", .027, .0075, IRD, at=[.029, 0, 0], face="x"), torus("b2", .027, .0075, IRD, at=[-.029, 0, 0], face="x")], at=[0, -2*Rr, .048])]
    lift = 2*Rr+.031
    return ("Mass: one flat fleur-de-lis plate cut in one piece: a hub with four trefoil arms, the notches between the leaves cut through. Added: four round rivets, a banded barrel staple, a heavy ring with a knuckle.",
            tags("handle", ["door knocker", "ring handle", "door ring", "door pull", "iron ring"], "wall", M(Metal="wrought_iron", Metal_ring="wrought_iron"), scale=2, setting=["castle", "home"],
                 parts={"ring": {"layers": ["Metal_ring"], "joint": "hinge", "pivot": [0, R([lift])[0], .048], "axis": [1, 0, 0]}}),
            [L("Metal", [grp("plate", plate+rivets+[staple], at=[0, lift, 0])], .45, .8), L("Metal_ring", [grp("swing", ring_, at=[0, lift, 0])], .4, .8)])


@design("norse/architecture/windows")
def window_shutter():
    W_, WL, WD, G, IRON, IRD = "#8a5836", "#b57d49", "#6e4429", "#40281a", "#565a5f", "#383b3f"
    D = .42
    frame = grp("frame", [box("slab", [0, .555, 0], [.92, .97, D], W_, round=.02), box("opening", [0, .55, 0], [.52, .66, .8], G, mode="sub"),
                          box("jambfield", [.362, .55, D/2], [.125, .66, .07], G, mode="sub", mirror="xz"),
                          box("headfield", [0, .955, D/2], [.58, .105, .07], G, mode="sub", mirror="z"),
                          box("mitre", [.362, .955, 0], [.006, .2, 1], G, mode="seam", blend=.008, mirror="x")])
    trim = [box("sill", [0, .055, 0], [1.02, .11, .48], WD, round=.14), box("sill_lip", [0, .185, 0], [.56, .06, .47], WL, round=.25),
            box("head_board", [0, 1.065, 0], [1.04, .07, .47], WD, round=.15),
            grp("corner_blocks", [box("b", [.362, .955, 0], [.135, .135, .45], WL, round=.12), ball("boss", [.362, .955, .228], [.075, .075, .045], WD),
                                  box("f", [.362, .17, 0], [.135, .10, .45], WL, round=.12)], mirror="x")]
    st = plait(1, 4, .092, .60, .019, .25)
    carve = [grp("jk", weave("j", st, lambda u, v, h: (.362+u, v, D/2-.026+h), WL, amp=.5, step=.02, lift=-.15), mirror="xz"),
             grp("hk", [twist("h", .56, .030, .017, 5, lambda u, v, h: (u-.28, .955+v, D/2-.026+h))], mirror="z")]
    sh = [box("planks", [.259, .55, 0], [.518, .648, .05], WD), box("j", [.259, .55, 0], [.012, .7, .2], G, mode="seam", blend=.010, repeat=lin(3, 1, 1, .130, 0, 0))]
    irons = [grp("straps", [box("strap", [.19, 0, .031], [.38, .048, .018], IRON), almond("leaf", [.40, 0, .031], .040, .040, .018, IRON)], at=[0, .55, 0], repeat=lin(1, 2, 1, 0, .42, 0)),
             cyl("pin", [.0, .55, .012], .022, .60, IRD, round=.3),
             {"name": "ring", "preset": "torus", "at": [.45, .52, .044], "major": .040, "minor": .012, "axis": "z", "color": IRD, "blend": 0},
             ball("staple", [.45, .555, .032], .030, IRD)]
    hinge = [-.256, 0, D/2+.012]
    mk = lambda n, k: grp(n, k, at=hinge, rotate=[0, -48, 0])
    return ("Mass: a flat carved oak frame only as deep as the wall: sill, jambs, head board. Cut: the opening, sunk fields in jambs and head. Carved both faces: a plait up each jamb, a twist over the head, bossed corner blocks. "
            "One plank shutter with iron straps, hinged and standing part open.",
            tags("window", ["shuttered window", "small window", "viking window", "longhouse window", "carved window"], "opening",
                 M(Wood={"material": "oak", "finish": ["carved"]}, Wood_shutter="oak", Metal_shutter="iron"), setting=["home", "town"],
                 cut={"shape": "rect", "at": [0, .11, 0], "size": [.72, .84]},
                 parts={"shutter": {"layers": ["Wood_shutter", "Metal_shutter"], "joint": "hinge", "pivot": R([hinge[0], .55, hinge[2]]), "axis": [0, 1, 0]}}),
            [L("Wood", [frame, *trim, *carve], .7), L("Wood_shutter", [mk("shutter", sh)], .75), L("Metal_shutter", [mk("iron", irons)], .45, .8)])


@design("korean/architecture/roofs")
def roof_hip_corner():
    d = json.load(open(ROOT / "korean/architecture/roofs/roof_hip_corner/candidates/c01.json"))
    wood = d["layers"][1]["shapes"][0]["children"]
    for s in wood:
        if s["name"] in ("king", "king2"): s["at"][1] -= .07; s["size"][1] -= .04
        if s["name"] in ("raff9", "rafs9"): s["from"][1] = round(s["from"][1]-.16, 4)
    return d["about"], d["tags"], d["layers"]


# ================================================================ the Celtic house kit: walls 3 x 2.6 x .5
STONES = ["#8f8d84", "#7e7c74", "#9c998e", "#86847a", "#75736c", "#a29d8f"]
ST_D, MOSSF = "#55534d", "#6a6860"
CW, CWL, CWD = "#7a4a2c", "#9c673d", "#4a2f20"
DAUB, DAUB_D, HAZEL, HAZEL_L = "#bd9d70", "#6a5138", "#7d5a35", "#a07a48"
CEL = {"setting": ["home", "town", "farm"]}


def courses(n, half, ys, depth, seed, z=0, wmin=.28, wmax=.62, gap=.022, wrap=True, tilt=3.5):
    """Uneven flat stones in courses between x = -half and half, ends flush."""
    r = random.Random(seed); out = []
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        ws = []
        while sum(ws) < 2*half: ws.append(r.uniform(wmin, wmax))
        k = 2*half/sum(ws); x = -half+(r.uniform(-.15, .15) if wrap else 0)
        for i, w in enumerate(ws):
            w *= k; cx = x+w/2; x += w
            h = y1-y0-r.uniform(-.015, .045); d = depth-r.uniform(0, .07); c = r.choice(STONES)
            q = dict(round=round(r.uniform(.3, .7), 2), rotate=[0, round(r.uniform(-3, 3), 1), round(r.uniform(-tilt, tilt), 1)])
            xs = [cx]
            if wrap and cx-w/2 < -half+.02: xs.append(cx+2*half)
            if wrap and cx+w/2 > half-.02: xs.append(cx-2*half)
            for m, xx in enumerate(xs):
                out.append(box(f"{n}{j}_{i}_{m}", R([xx, (y0+y1)/2+r.uniform(-.012, .012), z]), R([w-gap, h, d]), c, **q))
    return out


@design("celtic/architecture/walls")
def wall_dry_stone():
    ys = [0, .37, .66, .86, 1.15, 1.35, 1.62, 1.79, 2.02, 2.16]
    body = courses("s", 1.5, ys, .50, 4, wmin=.18, wmax=.74, gap=.018, tilt=6.5)
    body += [box(f"through{i}", [x, y, 0], [ww, hh, .53], STONES[i % 6], round=.55, rotate=[0, 0, a]) for i, (x, y, ww, hh, a) in enumerate(((-.8, .25, .5, .46, 4), (.55, 1.06, .42, .36, -7), (-.25, 1.66, .34, .30, 9)))]
    r = random.Random(11); x = -1.5; cope = []
    ws = []
    while sum(ws) < 3.0: ws.append(r.uniform(.12, .22))
    k = 3.0/sum(ws)
    for i, w in enumerate(ws):
        w *= k; h = r.uniform(.36, .48)
        cope.append(box(f"cope{i}", R([x+w/2, 2.15+h/2, r.uniform(-.015, .015)]), R([w-.016, h, r.uniform(.38, .47)]), r.choice(STONES),
                        round=round(r.uniform(.3, .65), 2), rotate=[round(r.uniform(-4, 4), 1), round(r.uniform(-6, 6), 1), round(r.uniform(-9, 9), 1)])); x += w
    core = [box("core", [0, 1.09, 0], [3.0, 2.18, .34], ST_D)]
    ends = box("ends", [0, 2, 0], [3.0, 6, 2], ST_D, mode="intersect")
    return ("Mass: a dark core faced with nine courses of uneven flat stones, larger below, each tilted a little, and a row of upright coping stones of uneven height. "
            "Courses run over the ends so copies repeat; ends flat. Sockets at the ends.",
            tags("wall", ["dry stone wall", "stone wall", "field wall", "drystone dyke", "rock wall"], "ground", M(Stone="stone"), sockets=wall_ends(), **CEL),
            [L("Stone", [grp("all", core+body+cope), ends], .95)])


def hole(n, x, y, z, parts, c=DAUB_D):
    """A ragged patch of fallen daub, cut into the face at z."""
    kids = [cyl(f"c{i}", [x+dx, y+dy, z], rr, .24, c, axis="z") for i, (dx, dy, rr) in enumerate(parts)]
    return grp(n, kids, mode="sub")
def wattle(n, x0, x1, y0, y1, z):
    """Woven hazel behind a hole: upright stakes, rods passing in front and behind, neighbours shifted."""
    xs = [x0+.19*i for i in range(int((x1-x0)/.19)+1)]
    out = [cyl(f"{n}stake{i}", [x, (y0+y1)/2, z], .027, y1-y0, HAZEL) for i, x in enumerate(xs)]
    for j in range(int((y1-y0)/.085)):
        y = y0+.05+.085*j; s = -1 if j % 2 else 1
        pts = [(xs[0]-.04+.095*k, y+.008*math.sin(k*1.7+j), z+.030*s*math.cos(math.pi*(-.42+.5*k)), .029) for k in range(int((xs[-1]-xs[0]+.08)/.095)+1)]
        out.append(spl(f"{n}rod{j}", pts, HAZEL_L if j % 3 == 0 else HAZEL))
    return out


@design("celtic/architecture/walls")
def wall_wattle():
    stone = courses("s", 1.5, [0, .24, .45], .50, 9, wmin=.3, wmax=.55)
    stone = [box("core", [0, .22, 0], [3.0, .42, .34], ST_D), *stone]
    stone += [box("ends", [0, 1, 0], [3.0, 3, 1], ST_D, mode="intersect")]
    daub = [box("panel", [0, 1.43, 0], [2.80, 2.02, .36], DAUB, round=.01),
            hole("h1", -.80, .92, .18, [(0, 0, .42), (.36, -.14, .28), (-.22, .30, .25), (.20, .34, .17), (.58, -.30, .17), (-.36, -.30, .26)]),
            hole("h2", .98, 2.05, .18, [(0, 0, .34), (.20, -.30, .22), (-.33, .12, .22), (.30, .22, .24), (.04, -.46, .10)]),
            hole("h3", .42, 1.12, -.18, [(0, 0, .36), (-.34, .16, .23), (.28, .24, .21), (.10, -.28, .22)]),
            grp("jag", [box("a", [-.30, 1.16, .18], [.22, .13, .24], DAUB_D, rotate=[0, 0, 38]), box("b", [-1.16, 1.40, .18], [.24, .14, .24], DAUB_D, rotate=[0, 0, 62]),
                        box("c", [.62, 1.78, .18], [.26, .12, .24], DAUB_D, rotate=[0, 0, -24]), box("d", [-.52, .62, .18], [.30, .14, .24], DAUB_D, rotate=[0, 0, -36])], mode="sub"),
            path("crack1", [(-.38, 1.30, .18), (-.16, 1.48, .18), (-.20, 1.72, .18), (-.02, 1.94, .18), (-.04, 2.15, .18)], DAUB_D, .016, mode="sub"),
            path("crack2", [(.82, 1.52, .18), (.56, 1.34, .18), (.60, 1.12, .18), (.38, .86, .18), (.42, .60, .18)], DAUB_D, .015, mode="sub")]
    weav = [*wattle("a", -1.32, -.14, .52, 1.56, .095), *wattle("b", .52, 1.34, 1.46, 2.44, .095), *wattle("c", -.14, .96, .70, 1.62, -.095)]
    wood = [box("post", [1.425, 1.43, 0], [.15, 2.06, .44], CW, round=.08, mirror="x"),
            box("plate", [0, 2.52, 0], [3.0, .16, .48], CW, round=.06), box("plate_line", [0, 2.50, .24], [3.1, .022, .04], CWD, mode="sub", mirror="z"),
            box("sill", [0, .47, 0], [3.0, .09, .46], CWD, round=.1),
            grp("pegs", [cyl("p", [0, 0, .235], .03, .06, CWL, axis="z", round=.3, mirror="z")], at=[0, 2.53, 0], repeat=lin(5, 1, 1, .70, 0, 0))]
    return ("Mass: a daub panel between flat half posts on a low stone footing, under a timber wall plate. Cut: ragged patches where the daub has fallen on both faces, long cracks, a chipped foot. "
            "Added: woven hazel showing in the patches. Ends flat, sockets at the ends.",
            tags("wall", ["wattle and daub wall", "mud wall", "wicker wall", "cottage wall", "roundhouse wall"], "ground",
                 M(Stone="stone", Daub="mud", Wicker="wicker", Wood="oak"), sockets=wall_ends(), **CEL),
            [L("Stone", stone, .95), L("Daub", daub, .95), L("Wicker", weav, .85), L("Wood", wood, .75)])


def rock(n, w, h, d, seed, color, at=(0, 0, 0), top=1.0, keep=(), cuts=1.0, cone=0, **k):
    """A standing rough stone, foot at y 0: a thick block cut by tilted planes on every side. keep: faces left nearly flat ('+z', '+x')."""
    r = random.Random(seed)
    kids = [box("block", [0, h/2, 0], [w, h, d], color, round=.04, **({"cone": cone} if cone else {}))]
    def plane(nm, p, nv):
        nv = np.array(nv, float); nv /= np.linalg.norm(nv); p = np.array(p, float)
        kids.append(rod(nm, p, p+nv*1.3, max(w, d)*.9+.5*min(w, d), color, mode="sub"))
    for i, (ax, s) in enumerate((("x", 1), ("x", -1), ("z", 1), ("z", -1))):
        flat = ("+" if s > 0 else "-")+ax in keep
        for j, yy in enumerate((.25, .78)):
            if flat and j == 0: continue
            nv = [0, r.uniform(-.06, .22) if j else r.uniform(-.14, .06), 0]
            side = r.uniform(-.25, .25)
            if ax == "x": nv[0] = s; nv[2] = side; p = [s*w/2*(1-cuts*r.uniform(.05, .16)), h*(yy+r.uniform(-.1, .1)), 0]
            else: nv[2] = s; nv[0] = side; p = [0, h*(yy+r.uniform(-.1, .1)), s*d/2*(1-cuts*r.uniform(.05, .16))]
            if flat: nv = [0, .12, 0]; nv["xz".index(ax)*2] = s; p = [s*w*.46 if ax == "x" else 0, h*.82, s*d*.46 if ax == "z" else 0]
            plane(f"{ax}{i}{j}", p, nv)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        plane(f"arris{i}", [sx*w/2*r.uniform(.70, .86), h*r.uniform(.4, .7), sz*d/2*r.uniform(.70, .86)], [sx/w, r.uniform(-.1, .3)/h*.8, sz/d])
    for i, (nx, nz) in enumerate(((1, .2), (-1, -.3), (.15, 1), (-.2, -1))):
        plane(f"top{i}", [nx*w*.22, h*(1-.10*top*r.uniform(.3, 1.6)), nz*d*.22], [nx*r.uniform(.5, .9), 1, nz*r.uniform(.5, .9)])
    return grp(n, kids, at=at, **k)


def spiral(cx, cy, r0, r1, turns, a0, hand=1, per=10):
    n = max(8, int(turns*per))
    return [(cx+(r0+(r1-r0)*i/n)*cos(a0+hand*360*turns*i/n), cy+(r0+(r1-r0)*i/n)*sin(a0+hand*360*turns*i/n)) for i in range(n+1)]


@design("celtic/architecture/posts")
def post_corner_stone():
    w = .86; h = 2.82; cone = .14
    stone = rock("pillar", w, h, w, 21, "#8b8980", keep=("+z", "+x"), cuts=.9, top=.6, cone=cone)
    fz = lambda v: w/2*(1-cone*v/h)+.004
    def face(n, put, cy, r0, hand, a0):
        p = spiral(0, cy, r0, .02, 2.1, a0, hand, 12)
        return path(n, [put(u, v) for u, v in p], "#4a4842", .030, mode="sub")
    zf = lambda u, v: (u, v, fz(v))
    xf = lambda u, v: (fz(v), v, -u)
    cuts = []
    for n, put in (("f", zf), ("s", xf)):
        cuts += [face(n+"1", put, 1.80, .23, 1, -90), face(n+"2", put, 1.24, .23, -1, 90),
                 path(n+"join", [put(0, 1.57), put(.09, 1.52), put(0, 1.47)], "#4a4842", .026, mode="sub"),
                 face(n+"3", put, .72, .17, 1, -90)]
    r = random.Random(5)
    for i, (x, y, z, sz) in enumerate(((.42, 2.25, .42, .24), (-.42, 1.55, .40, .26), (.42, .45, -.40, .30), (-.40, .80, .42, .18), (.40, 1.50, .41, .14), (-.40, 2.10, -.36, .34), (-.43, .35, -.05, .22))):
        cuts.append(box(f"chip{i}", [x, y, z], [sz, sz*r.uniform(.8, 1.6), sz], "#77756d", mode="sub", rotate=[r.uniform(20, 60), r.uniform(20, 60), r.uniform(20, 60)]))
    foot = [grp(f"foot{i}", [rock(f"pack{i}", ww, hh, dd, 31+i, c, cuts=1.3, top=3.0)], at=[x, 0, z]) for i, (x, z, ww, hh, dd, c) in enumerate(
        ((.34, .40, .34, .24, .26, "#75736c"), (-.40, .24, .26, .20, .36, "#9c998e"), (.28, -.40, .38, .22, .26, "#86847a")))]
    return ("Mass: one tall rough pillar cut by tilted planes, two faces dressed nearly flat. Cut: spiral grooves down the dressed faces. Added: packing stones at the foot. The pack's corner post.",
            tags("post", ["corner post", "standing stone", "carved stone", "stone pillar", "spiral stone"], "ground", M(Stone={"material": "stone", "finish": ["carved"]}), sockets={"post": {"joins": "wall", "at": [0, 0, 0]}}, **CEL),
            [L("Stone", [stone, *cuts, *foot], .95)])


@design("celtic/architecture/doors")
def door_plank_spiral():
    IR, IRD = "#54595f", "#383b3f"
    frame = [grp("jambs", [box("j", [.66, 1.0, 0], [.20, 2.0, .50], CW, round=.08), box("groove", [.66, 1.03, .25], [.035, 1.78, .05], CWD, mode="sub", mirror="z"),
                           box("shoe", [.66, .11, 0], [.26, .22, .55], "#86847a", round=.25)], mirror="x"),
             box("sill", [0, .055, 0], [1.14, .11, .55], "#7e7c74", round=.2),
             grp("lintel", [box("beam", [0, 2.17, 0], [1.76, .40, .53], CW, round=.07), box("field", [0, 2.17, .265], [1.50, .28, .05], CWD, mode="sub", mirror="z")])]
    carve = []
    def curl(n, cx, hand, a0): return path(n, [(x, y, .243) for x, y in spiral(cx, 2.17, .118, .014, 1.9, a0, hand, 12)], CWL, .021)
    carve.append(grp("spirals", [curl("mid", 0, 1, 90), curl("r", .50, -1, 160), curl("l", -.50, 1, 20),
                                 path("s_r", [(.02, 2.288, .243), (.16, 2.27, .243), (.25, 2.15, .243), (.36, 2.08, .243), (.47, 2.07, .243)], CWL, .019),
                                 path("s_l", [(-.02, 2.288, .243), (-.16, 2.27, .243), (-.25, 2.15, .243), (-.36, 2.08, .243), (-.47, 2.07, .243)], CWL, .019)], mirror="z"))
    carve.append(grp("pegs", [cyl("p", [.66, 2.17, .275], .045, .04, CWL, axis="z", round=.4)], mirror="x"))
    carve.append(grp("pegs_back", [cyl("p", [.66, 2.17, -.275], .045, .04, CWL, axis="z", round=.4)], mirror="x"))
    Z = .07
    leaf = [box("planks", [0, 1.04, Z], [1.12, 1.87, .09], "#8d5a35"), box("j", [0, 1.04, Z], [.014, 2.2, .5], CWD, mode="seam", blend=.018, repeat=lin(5, 1, 1, .187, 0, 0)),
            box("ledges", [0, 1.04, Z-.06], [1.02, .12, .05], CW, round=.12, repeat=lin(1, 3, 1, 0, .70, 0))]
    z = Z+.055
    hinge = [box("strap", [-.20, 0, z], [.70, .062, .022], IR, round=.1), cyl("knuckle", [-.545, 0, z], .034, .20, IRD, round=.3)]
    for s in (1, -1):
        for nm, cx, rr, a0, hd in (("big", .15, .125, 180, -1), ("small", -.30, .085, 0, 1)):
            pts = spiral(cx, s*rr, rr, .018, 1.35, -90*s, s*(1 if nm == "big" else -1), 12)
            hinge.append(path(f"{nm}{s}", [(x, y, z) for x, y in pts], IR, .021))
    hinge.append(grp("nails", [ball("n", [0, 0, z+.014], [.045, .045, .028], "#777d83")], at=[-.22, 0, 0], repeat=lin(4, 1, 1, .17, 0, 0)))
    irons = [grp("hinges", hinge, at=[0, 1.08, 0], repeat=lin(1, 2, 1, 0, 1.16, 0)),
             cyl("plate", [.36, 1.08, z], .065, .024, IR, axis="z", round=.2), {"name": "ring", "preset": "torus", "at": [.36, 1.0, z+.03], "major": .085, "minor": .019, "axis": "z", "color": IR, "blend": 0},
             cyl("staple", [.36, 1.085, z+.02], .026, .06, IRD, axis="z", round=.4)]
    return ("Mass: a heavy oak frame on stone shoes with a deep carved lintel, one plank leaf hinged on the left. Cut: jamb grooves, sunk lintel field, plank joints. Carved both faces: three linked spirals. "
            "Added: two iron strap hinges ending in double spirals, a ring pull.",
            tags("door", ["plank door", "wooden door", "spiral hinge door", "roundhouse door", "celtic door"], "opening",
                 M(Wood={"material": "oak", "finish": ["carved"]}, Stone="stone", Wood_leaf="oak", Metal_leaf="wrought_iron"), setting=["home", "town"],
                 cut={"shape": "rect", "at": [0, 0, 0], "size": [1.32, 2.16]},
                 parts={"door": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.56, 1.04, Z], "axis": [0, 1, 0]}}),
            [L("Wood", [frame[0]["children"][0] | {"mirror": "x"}, box("jg", [.66, 1.03, .25], [.035, 1.78, .05], CWD, mode="sub", mirror="xz"), frame[2], *carve], .75),
             L("Stone", [frame[1], grp("shoes", [box("shoe", [.66, .12, 0], [.27, .24, .56], "#86847a", round=.25)], mirror="x")], .95),
             L("Wood_leaf", leaf, .75), L("Metal_leaf", irons, .45, .8)])


@design("celtic/architecture/windows")
def window_slit_stone():
    DP, IRD = .54, "#3f4348"
    def splay():
        big = 1.2; m = (.29-.06)/(DP/2); nv = np.array([1, 0, -m])/math.hypot(1, m); ang = math.degrees(math.atan(m))
        planes = []
        for s in (1, -1):
            cen = np.array([s*.06, .70, 0])-np.array([s*nv[0], 0, nv[2]])*big/2
            planes.append(box(f"plane{s}", R(cen), [big, 2.0, big], "#77756d", rotate=[0, round(s*ang, 2), 0], mode="intersect"))
        return grp("splay", [box("open", [0, .70, .20], [.70, .92, .40], "#77756d"), *planes], mode="sub", mirror="z")
    q = lambda n, at, size, c, **k: box(n, at, size, c, round=k.pop("round", .14), **k)
    A, B, C, D_, E = STONES[0], STONES[2], STONES[1], STONES[3], STONES[5]
    q = lambda n, at, size, c, **k: box(n, at, size, c, round=k.pop("round", .08), **k)
    kids = [q("sill", [0, .13, 0], [1.12, .25, DP+.05], B, round=.16),
            q("jl0", [-.28, .385, 0], [.46, .30, DP], A), q("jl1", [-.30, .73, 0], [.52, .41, DP-.05], C), q("jl2", [-.275, 1.075, 0], [.45, .31, DP], D_),
            q("jr0", [.29, .46, 0], [.49, .45, DP-.02], D_), q("jr1", [.27, .80, 0], [.44, .26, DP], E), q("jr2", [.30, 1.07, 0], [.50, .31, DP-.04], A),
            box("back_l", [-.25, .72, 0], [.36, .98, DP-.10], ST_D), box("back_r", [.25, .72, 0], [.36, .98, DP-.10], ST_D),
            splay(),
            q("lintel", [0, 1.34, 0], [1.16, .28, DP+.04], C, round=.18, rotate=[0, 0, 1.2]),
            q("relief_stone", [0, 1.52, 0], [.56, .12, DP-.04], E, round=.4)]
    bar = [cyl("bar", [0, .70, 0], .022, .96, IRD, round=.2), grp("collar", [ball("c", [0, .70, 0], [.075, .065, .075], IRD)])]
    return ("Mass: a sill slab, three uneven jamb stones a side and a long lintel stone, as deep as the wall. Cut: a deep splay on both faces narrowing to a slit. One upright iron bar with a collar.",
            tags("window", ["slit window", "arrow slit", "stone window", "loophole", "narrow window"], "opening", M(Stone="stone", Metal="wrought_iron"), setting=["home", "castle", "town"],
                 cut={"shape": "rect", "at": [0, .14, 0], "size": [.80, 1.20]}),
            [L("Stone", kids, .95), L("Metal", bar, .45, .8)])


# ================================================================ PART 2
THATCH, THATCH_D, THATCH_L, ROPE_C = "#c2a35c", "#8f7440", "#d6bb74", "#7a5c38"


def pebble(n, at, size, c, seed, flats=3, deep=.40, **k):
    """A small rounded stone with three flats."""
    r = random.Random(seed); w, h, d = size
    kids = [ball("b", [0, 0, 0], [w, h, d], c)]
    for i in range(flats):
        a, b = 360*i/flats+r.uniform(-25, 25), r.uniform(-20, 70)
        v = np.array([cos(a)*cos(b), sin(b), sin(a)*cos(b)]); q = v*np.array([w, h, d])*deep
        kids.append(rod(f"f{i}", q, q+v*max(size), max(size), c, mode="sub"))
    return grp(n, kids, at=R(at), **k)


@design("celtic/architecture/roofs")
def roof_thatch_cone():
    H, RE = 3.5, 3.0
    def rr(y): return RE*(1-y/(H+.25))+.14*math.sin(math.pi*min(1, y/H))
    # five overlapping courses of straw, each with a thick ragged foot
    tiers = [0, .62, 1.24, 1.86, 2.48, 3.12]
    body = []
    for i, (y0, y1) in enumerate(zip(tiers, tiers[1:])):
        prof = [[R([rr(y0)-.12])[0], y0], [R([rr(y0)+.06])[0], y0+.05], [R([rr(y0)+.04])[0], y0+.16]]
        prof += [[R([rr(y)-.03])[0], R([y])[0]] for y in (y0+.34, y0+.52, y1+.06)]
        prof += [[R([max(0, rr(y1+.06)-.45)])[0], y1+.12]]
        teeth = 34-4*i
        body.append(grp(f"course{i}", [lathe("straw", [0, 0, 0], prof, THATCH if i % 2 == 0 else THATCH_L),
                                       box("notch", [0, y0, 0], [.19, .46, .19], THATCH_D, mode="sub", repeat=rad(teeth, R([rr(y0)+.09])[0])),
                                       box("notch2", [0, y0-.02, 0], [.10, .34, .10], THATCH_D, mode="sub", repeat=rad(2*teeth+3, R([rr(y0)+.06])[0])),
                                       box("comb", [0, y0+.20, 0], [.05, .50, .09], THATCH_D, mode="sub", repeat=rad(teeth+5, R([rr(y0+.20)+.045])[0])),
                                       box("comb2", [0, y0+.46, 0], [.04, .34, .08], THATCH_D, mode="sub", repeat=rad(teeth-3, R([rr(y0+.46)+.02])[0]))],
                        rotate=[0, 7*i, 0]))
    cap = lathe("cap", [0, 0, 0], [[.0, 3.05], [.50, 3.08], [.44, 3.22], [.20, 3.62], [.10, 3.78], [0, 3.83]], THATCH_D)
    hollow_ = lathe("under", [0, 0, 0], [[2.55, -.10], [1.75, .85], [.90, 1.95], [0, 2.85]], "#6e5730", mode="sub")
    thatch = [grp("all", [*body, cap, hollow_])]
    # ropes down the slope, a ring of rope, and stones hanging at the eave
    ys = [-.16, .08, .60, 1.22, 1.84, 2.46, 3.10, 3.30]
    pts = [(rr(max(y, 0))+(.085 if y < 3 else .06), y, 0, .038) for y in ys]
    ropes = [grp("down", [spl("rope", pts, ROPE_C)], rotate=[0, a, 0]) for a in range(12, 372, 45)]
    ropes += [torus("band", rr(y)+.055, .040, ROPE_C, at=[0, y, 0], face="y") for y in (.78, 2.02)]
    ropes += [torus("neck", .44, .05, ROPE_C, at=[0, 3.19, 0], face="y")]
    stones = [pebble(f"stone{i}", [cos(-a)*(rr(0)+.12), -.20-.03*(i % 3), sin(-a)*(rr(0)+.12)], [.32+.04*(i % 2), .34, .30+.03*(i % 3)], STONES[i % 6], i) for i, a in enumerate(range(12, 372, 45))]
    wood = [grp("poles", [rod("pole", (0, 3.55, 0), (.22, 4.02, 0), .045, CW)], repeat=rad(4, 0)),
            grp("rafters", [rod("raf", (2.86, -.03, 0), (.55, 2.45, 0), .065, CW)], repeat=rad(12, 0)),
            torus("wallplate", 2.30, .085, CWD, at=[0, .52, 0], face="y")]
    lift = .38
    return ("Mass: a steep cone of five overlapping straw courses, hollow under. Cut: ragged notched edges and combed grooves in each course. Added: ropes down the slope and round it, weight stones hanging at the eave, rafters and a wall ring below, crossed pole ends at the peak.",
            tags("roof", ["thatched roof", "thatch roof", "roundhouse roof", "straw roof", "cone roof"], "roof", M(Thatch="thatch", Rope="rope", Stone="stone", Wood="lumber"), setting=["home", "town", "farm"]),
            [L("Thatch", [grp("up", thatch, at=[0, lift, 0])], 1.0), L("Rope", [grp("up", ropes, at=[0, lift, 0])], .95), L("Stone", [grp("up", stones, at=[0, lift, 0])], .95), L("Wood", [grp("up", wood, at=[0, lift, 0])], .8)])


@design("celtic/architecture/monuments")
def standing_stones():
    GR, INK = "#8b8980", "#43413c"
    def notches(n, w, h, d, groups, x=0):
        kids = [box("stem", [x, h*.50, d/2], [.035, h*.46, .09], INK)]
        y = h*.30
        for i, (m, side, sl) in enumerate(groups):
            kids.append(box(f"g{i}", [x+side*.07, y+(m-1)*.03, d/2], [.17 if side else .26, .030, .09], INK, rotate=[0, 0, sl], repeat=lin(1, m, 1, 0, .065, 0))); y += m*.065+.07
        return kids
    def stone(n, w, h, d, seed, col, at, rot, groups):
        main = rock("rock", w, h+.3, d, seed, col, keep=("+z",), cuts=1.0, top=1.3, cone=.14)
        face = d/2*(1-.14*.50)
        cuts = notches("o", w, h+.3, face*2, groups)
        return grp(n, [main, grp("ogham", cuts, mode="sub")], at=at, rotate=rot)
    stones = [stone("tall", .98, 3.25, .66, 3, GR, [0, .04, -.20], [0, -6, 3], [(2, 1, 0), (3, -1, 0), (1, 0, 25), (4, 1, 0)]),
              stone("mid", .92, 2.45, .60, 8, "#7f7d75", [-1.30, .05, .22], [0, 22, 9], [(3, -1, 0), (2, 0, 25), (2, 1, 0)]),
              stone("low", .86, 1.95, .62, 13, "#98958a", [1.28, .05, .28], [0, -26, -8], [(1, 1, 0), (3, 0, 25), (2, -1, 0)])]
    soil = [lathe("mound", [0, 0, 0], [[1.0, 0], [.94, .08], [.60, .15], [0, .18]], "#4c3b28")]
    soil = [grp("m", [ball("a", [-.6, -.02, .05], [2.5, .56, 1.7], "#5a4a30"), ball("b", [.7, -.02, .10], [2.4, .52, 1.6], "#554530"), ball("c", [0, 0, -.35], [2.0, .60, 1.3], "#5a4a30"),
                      box("flat", [0, -1, 0], [8, 2, 8], "#4c3b28", mode="sub")])]
    turf = [ball(f"tuft{i}", [x, y+.055, z], [.34, .14, .28], "#5f7034" if i % 2 else "#6f8038") for i, (x, y, z) in enumerate(
        ((-1.5, .08, .55), (-.55, .13, .52), (.42, .14, .50), (1.55, .08, .52), (-1.75, .08, -.20), (1.75, .07, -.05), (.75, .13, -.55), (-.80, .13, -.60), (0, .17, .48)))]
    loose = [pebble(f"peb{i}", [x, .22, z], [.3, .22, .26], STONES[i], 40+i) for i, (x, z) in enumerate(((-.62, .40), (.66, .36), (.30, -.66), (-1.55, -.30)))]
    return ("Mass: three tall rough stones of unequal height leaning apart on a low earth mound, each cut by tilted planes. Cut: ogham notches across a stem line on each front. Added: packing stones, turf tufts.",
            tags("standing_stones", ["standing stones", "menhir", "megalith", "ogham stones", "stone circle"], "ground", M(Stone="stone", Soil="soil", Grass="grass"), setting=["ruins"]),
            [L("Stone", stones+loose, .95), L("Soil", soil, 1.0), L("Grass", turf, .95)])


def ring_courses(n, ys, radius, depth, c, groove=.05):
    """Bed joints as rings and staggered head joints round a tapering drum. radius(y)."""
    kids = []
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        ym = (y0+y1)/2; r = radius(ym)
        if i: kids.append(torus(f"bed{i}", R([radius(y0)+.012])[0], .028, c, at=[0, y0, 0], face="y", mode="sub"))
        m = max(7, round(2*math.pi*r/.62))
        kids.append(grp(f"heads{i}", [box("h", [0, 0, 0], [.09, y1-y0-.03, .038], c)], at=[0, ym, 0], rotate=[0, (i*47) % 90, 0], mode="sub", repeat=rad(m, R([r])[0])))
    return kids


@design("celtic/architecture/buildings")
def tower_round():
    INK = "#55534c"
    Hs = 7.6
    def rr(y): return 1.62-.40*y/Hs
    shaft = lathe("shaft", [0, 0, 0], [[rr(y), y] for y in (0, 1.5, 3.0, 4.5, 6.0, Hs)], "#8f8d84")
    ys = [round(.42*i+.55, 3) for i in range(17)]; ys[-1] = Hs
    r = random.Random(12); patches = []
    for i in range(46):
        a, j = r.uniform(0, 360), r.randrange(len(ys)-1); y = (ys[j]+ys[j+1])/2
        patches.append(grp(f"p{i}", [box("s", [0, 0, rr(y)-.02], [r.uniform(.34, .56), ys[j+1]-ys[j]-.07, .085], STONES[i % 6], round=.35)], at=[0, R([y])[0], 0], rotate=[0, round(a, 1), 0]))
    plinth = [lathe("plinth", [0, 0, 0], [[1.92, 0], [1.90, .24], [1.78, .27], [1.76, .50], [1.62, .56]], "#7e7c74"),
              grp("plinth_joints", [box("j", [0, 0, 0], [.05, .5, .12], INK)], at=[0, .14, 0], mode="sub", repeat=rad(16, 1.90))]
    openings = []   # (angle, y, w, h)
    for a, y in ((0, 5.3), (135, 4.1), (250, 2.3), (0, 6.75), (90, 6.75), (180, 6.75), (270, 6.75)): openings.append((a, y, .26, .62))
    def turned_(n, a, kids, **k): return grp(n, kids, rotate=[0, a, 0], **k)
    cuts = [turned_(f"slit{i}", a, [box("hole", [0, y, rr(y)], [w, h, .80], "#2b2925")], mode="sub") for i, (a, y, w, h) in enumerate(openings)]
    dy, dw, dh = 2.55, .86, 1.45
    door_cut = grp("door_cut", [box("r", [0, dy+dh/2, 1.5], [dw, dh, .80], "#3a372f"), cyl("a", [0, dy+dh, 1.5], dw/2, .80, "#3a372f", axis="z")], mode="sub")
    trim = [turned_(f"trim{i}", a, [box("lintel", [0, y+h/2+.08, rr(y+h/2)-.02], [w+.30, .15, .15], "#a5a297", round=.15), box("sill", [0, y-h/2-.06, rr(y-h/2)-.02], [w+.20, .11, .16], "#a5a297", round=.15)]) for i, (a, y, w, h) in enumerate(openings)]
    zf = rr(dy+.7)+.015
    arch = grp("arch", [grp("band", [cyl("o", [0, dy+dh, zf], dw/2+.22, .22, "#b0ada1", axis="z"), cyl("i", [0, dy+dh, zf], dw/2, .5, "#a5a297", axis="z", mode="sub"),
                                     box("up", [0, dy+dh+.5, zf], [2, 1.0, .5], "#a5a297", mode="intersect"),
                                     box("joint", [0, dy+dh, zf], [.022, 1.6, .4], INK, mode="sub", rotate=[0, 0, 24], mirror="x")]),
                        box("jamb", [dw/2+.11, dy+dh/2, zf-.01], [.22, dh, .24], "#aba89c", round=.12, mirror="x"),
                        box("jamb_j", [dw/2+.11, dy+dh/2, zf], [.3, .022, .4], INK, mode="sub", mirror="x", repeat=lin(1, 3, 1, 0, .44, 0)),
                        box("step", [0, dy-.09, zf+.02], [dw+.56, .18, .34], "#aba89c", round=.15)])
    corbel = [lathe("corbel", [0, 0, 0], [[rr(Hs)-.05, Hs-.12], [rr(Hs)+.14, Hs+.02], [rr(Hs)+.14, Hs+.14], [rr(Hs)+.02, Hs+.16]], "#a09d93"),
              grp("modillions", [box("m", [0, 0, 0], [.20, .17, .22], "#7e7c74", round=.15)], at=[0, Hs-.10, 0], repeat=rad(14, R([rr(Hs)+.02])[0]))]
    cap_r = lambda y: 1.40*(1-(y-Hs-.14)/2.05)
    cap = [lathe("cone", [0, 0, 0], [[1.40, Hs+.14], [R([cap_r(8.4)+.03])[0], 8.4], [R([cap_r(9.1)+.02])[0], 9.1], [.13, 9.66], [0, 9.72]], "#75736b")]
    cy = [Hs+.14+.30*i for i in range(7)]
    for i, y in enumerate(cy[1:], 1):
        cap.append(torus(f"row{i}", R([cap_r(y)+.02])[0], .030, INK, at=[0, R([y])[0], 0], face="y", mode="sub"))
    for i, (y0, y1) in enumerate(zip(cy, cy[1:])):
        ym = (y0+y1)/2; m = max(5, round(2*math.pi*cap_r(ym)/.5))
        cap.append(grp(f"caph{i}", [box("h", [0, 0, 0], [.07, .26, .034], INK)], at=[0, R([ym])[0], 0], rotate=[0, (i*31) % 70, 0], mode="sub", repeat=rad(m, R([cap_r(ym)+.01])[0])))
    finial = [cyl("knob_foot", [0, 9.70, 0], .15, .10, "#a5a297", round=.2), ball("knob", [0, 9.86, 0], .27, "#a5a297")]
    door = [grp("leaf", [box("p", [0, dy+dh/2, 1.24], [dw-.005, dh, .09], "#8d5a35"), cyl("t", [0, dy+dh, 1.24], dw/2-.003, .09, "#8d5a35", axis="z"),
                         box("j", [0, dy+1, 1.24], [.012, 3, .5], CWD, mode="seam", blend=.016, repeat=lin(3, 1, 1, .22, 0, 0))])]
    irons = [box("strap", [0, dy+.35, 1.295], [dw-.04, .085, .03], "#4a4e54", repeat=lin(1, 2, 1, 0, .85, 0)), torus("ring", .09, .022, "#4a4e54", at=[.2, dy+.75, 1.31])]
    zl = lambda y: 2.30-.80*y/(dy+.0)
    ladder = [rod("stile", (.36, .0, 2.42), (.36, dy+.05, rr(dy)+.14), .062, CW, mirror="x")]
    for i in range(1, 9):
        t = i/9; ladder.append(rod(f"rung{i}", (-.40, (dy+.05)*t, 2.42+(rr(dy)+.14-2.42)*t), (.40, (dy+.05)*t, 2.42+(rr(dy)+.14-2.42)*t), .045, CWL))
    stone = [shaft, *ring_courses("c", ys, rr, .1, INK), *cuts, door_cut, *patches, *cuts_again(cuts, door_cut), *plinth, *trim, arch, *corbel]
    return ("Mass: a slender tapering round stone tower on a stepped plinth with a corbelled eave and a stone cone cap. Cut: coursed joints, narrow windows, the raised arched door. Added: stone lintels and sills, arched door surround, plank door with straps, a ladder, a finial.",
            tags("tower", ["round tower", "stone tower", "watchtower", "bell tower", "celtic tower"], "ground", M(Stone="stone", Roof={"material": "stone"}, Wood={"material": "oak", "hollow": True}, Metal="wrought_iron") | {"Stone": {"material": "stone", "hollow": True}, "Roof": {"material": "stone", "hollow": True}}, setting=["castle", "town", "ruins"]),
            [L("Stone", stone, .95), L("Roof", cap+finial, .95), L("Wood", door+ladder, .75), L("Metal", irons, .45, .8)])


def cuts_again(cuts, door_cut):
    """The openings once more, so that the patches laid over the drum do not cover them."""
    return [{**c, "name": c["name"]+"_b"} for c in cuts]+[{**door_cut, "name": "door_cut_b"}]


@design("celtic/architecture/docks")
def causeway_crannog():
    r = random.Random(8); LOG, LOG_D = "#6e4a2e", "#543620"
    top = 1.0
    planks, piles = [], []
    x = -2.0; i = 0
    ws = []
    while sum(ws) < 4.0: ws.append(r.uniform(.20, .30))
    k = 4.0/sum(ws)
    for w in ws:
        w *= k
        planks.append(box(f"plank{i}", R([x+w/2, top-.045+r.uniform(-.008, .008), r.uniform(-.04, .04)]), R([w-.022, .085, 1.50+r.uniform(-.08, .08)]), ["#9a6b42", "#87592f", "#a87a4e"][i % 3], round=.12, rotate=[0, round(r.uniform(-2.2, 2.2), 1), 0])); x += w; i += 1
    frame = [box("stringer", [0, top-.16, .50], [4.0, .16, .14], CWD, round=.15, mirror="z")]
    for i, px in enumerate((-1.62, -.54, .54, 1.62)):
        piles += [rod(f"legA{i}", (px-.05, 0, .98), (px-.05, top-.12, -.62), .072, LOG), rod(f"legB{i}", (px+.05, 0, -.98), (px+.05, top-.12, .62), .072, LOG_D),
                  box(f"tie{i}", [px, top-.27, 0], [.14, .11, 1.36], CW, round=.2),
                  rod(f"peg{i}", (px-.11, .45, 0), (px+.11, .45, 0), .035, CWL),
                  box(f"shoe{i}", [px, .06, .94], [.30, .12, .26], LOG_D, round=.35, mirror="z")]
    rail = []
    posts = [-1.90, -.95, 0, .95, 1.90]
    for i, px in enumerate(posts):
        rail += [cyl(f"post{i}", [px, top+.33, .66], .062, .96, CW, round=.15), ball(f"knob{i}", [px, top+.81, .66], .14, CWL)]
    stakes = [posts[j]+.317*m for j in range(4) for m in (1, 2)]
    rail += [cyl(f"stake{i}", [R([px])[0], top+.26, .66], .030, .60, HAZEL) for i, px in enumerate(stakes)]
    xs = sorted(posts+stakes)
    for j, y in enumerate((top+.20, top+.31, top+.42)):
        pts = [(px, y+.008*((i+j) % 2), .66+(.058 if (i+j) % 2 else -.058), .036) for i, px in enumerate(xs)]
        fine_ = []
        for a, b in zip(pts, pts[1:]):
            fine_ += [a, ((a[0]+b[0])/2, (a[1]+b[1])/2, .66, .036)]
        rail.append(spl(f"withy{j}", fine_+[pts[-1]], HAZEL_L if j == 1 else HAZEL))
    rail.append(rod("handrail", (-1.98, top+.66, .66), (1.98, top+.66, .66), .055, CWL))
    return ("Mass: a plank deck of uneven boards on two stringers, carried by four pairs of crossed log piles with tie beams and foot stones. Added: on both sides posts with knobs, a woven hazel panel on stakes and a handrail. Symmetric rails.",
            tags("dock", ["causeway", "boardwalk", "wooden bridge", "jetty", "crannog walkway"], "ground", M(Wood="oak", Wicker="wicker"), setting=["home", "harbour"]),
            [L("Wood", planks+frame+piles+[grp("rails", [r_ for r_ in rail if r_["name"].startswith(("post", "knob", "hand"))], mirror="z")], .8),
             L("Wicker", [grp("weave", [r_ for r_ in rail if r_["name"].startswith(("stake", "withy"))], mirror="z")], .85)])


@design("celtic/architecture/gates")
def gate_hillfort():
    IR = "#54595f"
    ys = [0, .34, .64, .92, 1.20, 1.46, 1.72, 1.98, 2.24, 2.48]
    def pier(n, cx, seed):
        ss = courses("s", .575, ys, .92, seed, wmin=.26, wmax=.56, wrap=False)
        return grp(n, [box("core", [0, 1.22, 0], [1.10, 2.44, .70], ST_D), *ss, box("ends", [0, 1.5, 0], [1.15, 4, 2], ST_D, mode="intersect")], at=[cx, 0, 0])
    stone = [pier("left", -1.925, 17), pier("right", 1.925, 23),
             box("cap", [1.925, 2.54, 0], [1.15, .14, .98], "#9c998e", round=.18, mirror="x")]
    wood = [grp("posts", [box("front", [1.24, 2.02, .42], [.26, 4.04, .26], CW, round=.12), box("back", [1.24, 2.02, -.42], [.26, 4.04, .26], CW, round=.12),
                          box("brace_tie", [1.24, 1.5, 0], [.16, .18, .66], CWD),
                          rod("knee", (1.18, 2.05, .46), (.68, 2.58, .46), .075, CWD), rod("knee_b", (1.18, 2.05, -.46), (.68, 2.58, -.46), .075, CWD)], mirror="x"),
            box("lintel", [0, 2.64, .42], [3.0, .30, .32], CWD, round=.1, mirror="z"),
            box("joist", [0, 2.82, 0], [.14, .13, 1.20], CWD, repeat=lin(9, 1, 1, .56, 0, 0)),
            box("deck", [0, 2.94, 0], [5.0, .12, 1.22], CWL), box("boards", [0, 2.94, 0], [.012, .4, 2], CWD, mode="seam", blend=.016, repeat=lin(15, 1, 1, .31, 0, 0))]
    # the parapet: pointed stakes along the front, a rail at the back
    stakes = []
    r = random.Random(4)
    for i in range(22):
        x = -2.39+.2276*i; h = .80+(.10 if i % 2 else 0)+r.uniform(-.03, .03)
        stakes.append(grp(f"stake{i}", [lathe("s", [0, 0, 0], [[.100, 0], [.098, h-.20], [.012, h]], CW if i % 3 else "#8a5a36")], at=R([x, 2.94, .55])))
    wood += stakes+[box("rail_f", [0, 3.34, .65], [5.0, .11, .07], CWL, round=.2),
                    box("rail_b", [0, 3.46, -.56], [5.0, .10, .11], CWL, round=.2), box("bpost", [2.40, 3.22, -.56], [.12, .55, .12], CW, mirror="x"),
                    box("beam_top", [0, 4.04, .42], [2.95, .18, .20], CWD, round=.1, mirror="z"), box("beam_side", [1.24, 4.04, 0], [.18, .17, 1.10], CWD, mirror="x")]
    D, Hr = .88, .72; ang = math.degrees(math.atan2(Hr, D)); sl = math.hypot(D, Hr)
    thatch = [grp("slopes", [grp("turn", [box("slab", [0, 0, sl/2+.02], [3.25, .22, sl+.04], THATCH, round=.3),
                                          box("lap", [0, .10, sl*.72], [3.30, .09, sl*.50], THATCH_L, round=.35),
                                          box("comb", [0, .14, sl*.6], [.035, .06, sl*1.2], THATCH_D, mode="sub", repeat=lin(17, 1, 1, .19, 0, 0)),
                                          box("tooth", [0, 0, sl+.05], [.10, .5, .10], THATCH_D, mode="sub", rotate=[0, 45, 0], repeat=lin(15, 1, 1, .22, 0, 0))],
                                  at=[0, 4.14+Hr, 0], rotate=[R([ang])[0], 0, 0])], mirror="z"),
              rod("ridge", (-1.68, 4.17+Hr, 0), (1.68, 4.17+Hr, 0), .13, THATCH_D)]
    wood += [grp("gable", [box("king", [1.38, 4.42, 0], [.11, .82, .11], CW), rod("raf", (1.38, 4.08, .72), (1.38, 4.08+Hr-.08, .02), .065, CW), rod("raf_b", (1.38, 4.08, -.72), (1.38, 4.08+Hr-.08, -.02), .065, CW),
                           box("barge", [1.38, 4.08, 0], [.14, .14, 1.30], CWD)], mirror="x")]
    # two leaves
    leaves, irons = {}, {}
    for side, sgn in (("left", -1), ("right", 1)):
        cx = sgn*.555
        leaves[side] = [box("planks", [cx, 1.26, 0], [1.10, 2.44, .12], "#8d5a35"), box("j", [cx, 1.26, 0], [.014, 3, .6], CWD, mode="seam", blend=.022, repeat=lin(4, 1, 1, .22, 0, 0)),
                        box("ledge", [cx, 1.26, .075], [1.02, .15, .05], CW, round=.15, repeat=lin(1, 3, 1, 0, .86, 0))]
        irons[side] = [box("strap", [cx, 1.26, .108], [1.0, .06, .025], IR, repeat=lin(1, 3, 1, 0, .86, 0)),
                       grp("studs", [ball("n", [0, 0, 0], [.07, .07, .045], "#7a8086", repeat=lin(4, 1, 1, .26, 0, 0))], at=[cx, 1.26, .125], repeat=lin(1, 3, 1, 0, .86, 0)),
                       torus("ring", .11, .026, IR, at=[sgn*.17, 1.62, .13])]
    mats = M(Stone="stone", Wood="oak", Thatch="thatch", Wood_left="oak", Wood_right="oak", Metal_left="wrought_iron", Metal_right="wrought_iron")
    parts = {f"{s}_leaf": {"layers": [f"Wood_{s}", f"Metal_{s}"], "joint": "hinge", "pivot": [g*1.11, 0, 0], "axis": [0, 1, 0]} for s, g in (("left", -1), ("right", 1))}
    return ("Mass: two dry stone piers the height of the wall, four heavy posts and lintels between them, a plank wall walk across the top with a palisade of pointed stakes, a small thatched watch roof. Added: two iron-bound plank leaves on hinges. Flat stone ends with sockets.",
            tags("gate", ["hillfort gate", "fort gate", "gatehouse", "wooden gate", "village gate"], "ground", mats, parts=parts, sockets=wall_ends(2.5), setting=["town", "castle"]),
            [L("Stone", stone, .95), L("Wood", wood, .8), L("Thatch", thatch, 1.0)] + [L(f"Wood_{s}", leaves[s], .75) for s in leaves] + [L(f"Metal_{s}", irons[s], .45, .8) for s in irons])


@design("celtic/architecture/interior")
def hearth_firestones():
    IR, IRD = "#737a82", "#50555b"
    r = random.Random(2)
    stones = []
    for i in range(12):
        a = 30*i+r.uniform(-6, 6); rr_ = .68+r.uniform(-.02, .03)
        w, h, d = r.uniform(.30, .37), r.uniform(.18, .29), r.uniform(.22, .27)
        stones.append(grp(f"stone{i}", [pebble("s", [0, h*.40, 0], [w*1.12, h*1.15, d*1.12], STONES[i % 6], 50+i, flats=7, deep=.36), box("foot", [0, -.5, 0], [1, 1, 1], STONES[i % 6], mode="sub")], at=R([rr_*cos(a), 0, rr_*sin(a)]), rotate=[0, round(90-a, 1), 0]))
    bed = [lathe("bed", [0, 0, 0], [[.62, 0], [.60, .06], [.40, .085], [.15, .12], [0, .125]], "#8a857c"),
           box("flag", [.22, .085, .2], [.22, .05, .18], "#9a958b", rotate=[0, 30, 4], round=.3)]
    logs = []
    for i, a in enumerate((20, 95, 160, 235, 305)):
        logs.append(grp(f"log{i}", [rod("l", (.42, .12, 0), (.02, .24+.015*i, .02), .060, "#33291f"), ball("end", [.42, .12, 0], [.05, .11, .11], "#8a6440"),
                                    box("crack", [.24, .24, 0], [.02, .10, .2], "#1c1712", mode="sub", rotate=[0, 0, 24])], rotate=[0, a, 0]))
    def upright(n, x):
        return grp(n, [rod("stem", (x, 0, 0), (x, .88, 0), .033, IR), rod("tine_a", (x, .84, 0), (x, 1.02, .10), .028, IR), rod("tine_b", (x, .84, 0), (x, 1.02, -.10), .028, IR),
                       ball("knot", [x, .84, 0], .09, IRD), torus("collar", .036, .014, IRD, at=[x, .40, 0], face="y"),
                       rod("foot_a", (x, .20, 0), (x, .02, .17), .026, IR), rod("foot_b", (x, .20, 0), (x, .02, -.17), .026, IR)])
    s = .80
    spit = [upright("l", -s), upright("r", s), rod("spit", (-.93, .92, 0), (.97, .92, 0), .024, IRD),
            rod("crank_a", (.95, .92, 0), (.95, 1.08, 0), .024, IRD), rod("crank_b", (.95, 1.08, 0), (1.07, 1.08, 0), .024, IRD),
            grp("forks", [rod("t", (0, -.11, 0), (0, .11, 0), .018, IR), ball("b", [0, 0, 0], .08, IR)], at=[0, .92, 0], repeat=lin(2, 1, 1, .36, 0, 0))]
    return ("Mass: a ring of twelve rough fire stones round an ash bed with charred logs. Added: two forked iron uprights outside the ring carrying a spit with a crank and two meat forks. Unlit, fire socket over the logs.",
            tags("hearth", ["firepit", "fire pit", "campfire", "spit", "cooking fire"], "ground", M(Stone="stone", Ash="ash", Charcoal="charcoal", Metal="wrought_iron"),
                 sockets={"flame": {"for": "fire", "at": [0, .26, 0], "size": .5}}, setting=["home", "camp"]),
            [L("Stone", stones, .95), L("Ash", bed, 1.0), L("Charcoal", logs, .9), L("Metal", spit, .45, .8)])


def main(names):
    memo = ROOT / "_scratch/ar03/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
    print(" ".join(f"{TYPES[t]}/{t}:{nums[t]}" for t in names))


if __name__ == "__main__":
    main(sys.argv[1:] or list(TYPES))
