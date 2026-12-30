"""ev2 repair batch r4: third round for six pieces judged too weak. Usage: python tools/designs/ev2_r4.py [name ...]"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lathe, L
from redo10 import rod, poly, plane
from ev2_b04 import euler, under, inflate
from beasts import Hide

OUT = {}
def piece(d):
    def f(fn): OUT[fn.__name__] = (d, fn); return fn
    return f
def rv(v, n=4): return [round(float(x), n) for x in v]
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def spl(n, pts, c, **k): return {"name": n, "points": [rv(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def turn(y, z=(0, 0, 1)):
    """Euler angles for a shape whose local y runs along `y`, local z near `z`."""
    y = unit(y); z = np.array(z, float)
    if abs(unit(z).dot(y)) > .98: z = np.array([1., 0, 0])
    z = unit(z-y*z.dot(y)); x = np.cross(y, z)
    return rv(euler(np.column_stack([x, y, z])))


# ================================================================ napkin (mm)
def sheet(n, A, B, C, t, c):
    A, B, C = (np.array(v, float) for v in (A, B, C)); u = unit(B-A); w = unit(np.cross(B-A, C-A)); v = np.cross(w, u)
    pts = [(0, 0), (np.linalg.norm(B-A), 0), ((C-A).dot(u), (C-A).dot(v))]
    return grp(n, [poly("tri", pts, -t/2, t/2, c)], at=rv(A), rotate=rv(euler(np.column_stack([u, v, w]))))

@piece("everyday/props/kitchen/napkin")
def napkin():
    RED, RED2, RED3, WH, GO = "#cf3a32", "#b92e2a", "#d9463b", "#f5efe4", "#e2b44a"
    T = np.array((4, 150, -6), float)
    # fold ridges round the tent, valleys between them pulled inwards
    R = {"right": (122, 6, -6), "front": (-20, 8, 74), "f2": (-72, 8, 62), "f3": (-108, 8, 14), "bl": (-70, 8, -52), "br": (48, 8, -66)}
    V = {("front", "f2"): (-38, 6, 38), ("f2", "f3"): (-70, 6, 26), ("f3", "bl"): (-70, 6, -16), ("bl", "br"): (-6, 6, -44), ("br", "right"): (52, 6, -34)}
    walls = [sheet("face", T, R["front"], R["right"], 6.5, RED3)]
    for i, ((a, b), v) in enumerate(V.items()):
        walls += [sheet(f"w{i}a", T, R[a], v, 6, RED), sheet(f"w{i}b", T, v, R[b], 6, RED2 if i < 2 else RED)]
    folds = []
    for n, p in R.items():
        p = np.array(p, float); mid = (T+p)/2 + unit((p[0], 0, p[2]))*7 + np.array((0, 3, 0))
        foot = p+unit((p[0], 0, p[2]))*3
        big = 8.5 if n in ("front", "f2", "f3") else 6.5
        folds.append(spl(n, [(*T, 3.2), (*mid, big*.72), (*foot, big)], RED3 if n in ("front", "f2", "f3") else RED, blend=2.5))
    def stripe(n, y, h, c): return grp(n, [grp("skin", inflate([grp("walls", walls, blend=2.5), *folds], .9, c)), box("slab", [0, y, 0], [400, h, 400], c, mode="intersect")])
    hem = [stripe("white_lo", 18, 7, WH), stripe("gold", 27.5, 3.6, GO), stripe("white_hi", 34.5, 3.6, WH)]
    body = grp("tent", [grp("walls", walls, blend=2.5), *folds, under(0) | {"at": [0, -500, 0], "size": [1000, 1000, 1000]}])
    return "A red cloth napkin folded to a standing peaked tent: one flat front face and soft rounded folds running from the peak to the table, open zigzag hem below, white and gold stripes round the hem.", \
        [L("Cloth", [grp("Napkin", [body, *hem], size=.001)], .92)]


# ================================================================ kimono (m)
@piece("everyday/props/clothing/kimono")
def kimono():
    PEACH, PALE, PINK, CORAL, WHITE, ROSE, OBI, OBI2, CORD, GOLD, DARK, CREAM = "#f0cba6", "#f7dcbc", "#e99a88", "#d8695c", "#fbf6ee", "#c9584f", "#e2bd74", "#ecd096", "#93602f", "#c7902c", "#8c4b45", "#fdeed6"
    def body(g, c, n="body"):
        return box(n, [0, .78, 0], [.41+2*g, 1.56+2*g, .21+2*g], c, bevel=.7, round=.3, cone=.07)
    low = lambda: box("floor", [0, -.5, 0], [3, 1.02, 3], PEACH, mode="sub")
    def shoulders(dy=0, c=PEACH):
        """Smooth sloping shoulder line, shared by robe, sleeves and collar."""
        return [plane(f"sh{s}", (s*math.sin(math.radians(16)), math.cos(math.radians(16)), 0), (s*.085, 1.558+dy, 0), c, 4, blend=.05) for s in (1, -1)]
    def sleeve(s):
        k = [box("slab", [s*.40, 1.14, 0], [.50, .90, .066], PEACH, round=.95)]
        for i, (nx, ny, px, py, bl) in enumerate((
                (1, .16, .575, 1.20, .045),      # outer edge, nearly upright
                (.45, -1, .53, .835, .095),      # lower edge with its rounded outer corner
                (-1, -.04, .205, .90, .07))):    # inner edge
            k.append(plane(f"c{i}", (s*nx, ny, 0), (s*px, py, 0), PEACH, 4, blend=bl))
        k.append(box("slot", [s*.222, .80, 0], [.042, .62, .2], PEACH, mode="sub", round=1, blend=.008))
        return grp(f"sleeve{s}", k, blend=.012)
    robe = grp("robe", [body(0, PEACH), sleeve(1), sleeve(-1), *shoulders(), low()])
    def disc(n, x, y, r, c): return cyl(n, [x, y, 0], r, .8, c, axis="z")
    paint = []
    # soft dyed bands rising from the hem and the sleeve ends
    for i, (x, y, r) in enumerate(((-.19, .27, .15), (-.02, .20, .13), (.15, .31, .16))): paint.append(disc(f"wave_a{i}", x, y, r, PINK))
    paint.append(box("band", [0, .09, 0], [1.2, .30, .8], PINK))
    for i, (x, y, r) in enumerate(((-.17, .08, .14), (.02, .02, .11), (.18, .12, .13))): paint.append(disc(f"wave_b{i}", x, y, r, CORAL))
    for s in (1, -1):
        paint += [disc(f"cuff_a{s}", s*.54, .87, .19, PINK), disc(f"cuff_b{s}", s*.52, .80, .11, CORAL), disc(f"cuff_c{s}", s*.33, .83, .09, PINK)]
    def bloom(n, x, y, r, c, eye=GOLD):
        k = [disc(f"{n}p{i}", round(x+r*.62*math.sin(i*1.2566), 4), round(y+r*.62*math.cos(i*1.2566), 4), r*.45, c) for i in range(5)]
        return k+[disc(n+"eye", x, y, r*.30, eye)]
    for i, (x, y, r, c) in enumerate(((.085, .56, .060, WHITE), (.135, .44, .044, CORAL), (.030, .42, .050, CREAM), (.095, .31, .056, WHITE), (.015, .23, .036, "#f2b3a5"), (-.115, .145, .048, WHITE))):
        paint += bloom(f"f{i}", x, y, r, c)
    for s, (x, y, r) in zip((1, -1), ((.43, .99, .050), (.45, 1.10, .036))):
        paint += bloom(f"sf{s}", s*x, y, r, WHITE)
    paint += bloom("sh", .15, 1.36, .034, CORAL, WHITE)
    for i, (x, y, r) in enumerate(((.02, .52, .016), (.15, .60, .014), (.06, .48, .013), (.16, .36, .018), (.04, .36, .012), (-.06, .19, .016))):
        paint.append(disc(f"dot{i}", x, y, r, "#d9a63c" if i % 2 else "#a8b27a"))
    front = box("overlap", [.075, .45, .12], [.005, .92, .10], "#c98f70", mode="seam", blend=.006)
    seams = box("armseam", [.212, 1.30, 0], [.004, .34, .4], "#c98f70", mode="seam", blend=.006, mirror="x")
    # painted cloth: one raised skin per colour run, each a hair higher than the last
    runs = []
    for x in paint:
        if runs and runs[-1][0]["color"] == x["color"]: runs[-1].append(x)
        else: runs.append([x])
    paint = [grp(f"dye{i}", [grp("marks", q), grp("skin", inflate([robe], .0008+.00022*i, q[0]["color"]), mode="intersect")]) for i, q in enumerate(runs)]
    def band(n, a, b, w, g, c):
        a, b = np.array(a, float), np.array(b, float); d = b-a; m = (a+b)/2
        ang = math.degrees(math.atan2(-d[0], d[1]))
        return grp(n, [body(g, c, "skin"), box("strip", [round(m[0], 4), round(m[1], 4), .15], [w, round(float(np.linalg.norm(d)), 4), .30], c, mode="intersect", rotate=[0, 0, round(ang, 2)], round=.08),
                       *shoulders(g, c)], blend=0)
    collar = [band("under_r", (-.052, 1.57), (.012, 1.40), .050, .004, WHITE), band("under_l", (.052, 1.57), (-.012, 1.40), .050, .006, WHITE),
              band("piping_r", (-.096, 1.565), (.018, 1.30), .058, .008, ROSE), band("collar_r", (-.098, 1.570), (.014, 1.305), .048, .011, CREAM),
              band("piping_l", (.096, 1.565), (-.092, 1.16), .074, .014, ROSE), band("collar_l", (.100, 1.570), (-.088, 1.165), .062, .018, CREAM)]
    nape = grp("nape", [cyl("o", [0, 1.56, -.012], .086, .045, CREAM, round=.5), cyl("i", [0, 1.57, -.008], .062, .2, DARK, mode="sub"),
                        plane("open", (0, -.45, 1), (0, 1.57, .022), CREAM, 2)])
    def belt(n, y, h, g, c, **k):
        return grp(n, [body(g, c, "skin"), box("slab", [0, y, 0], [1, h, 1], c, mode="intersect", blend=.012), body(-.012, c, "in") | {"mode": "sub"}], **k)
    obi = [belt("obi", 1.075, .275, .024, OBI), belt("upper", 1.155, .105, .030, OBI2), belt("edge", 1.215, .022, .034, CORAL), belt("cord", 1.045, .020, .040, CORD),
           cyl("clasp", [0, 1.045, .143], .030, .024, GOLD, axis="z", round=.5), ball("clasp_eye", [0, 1.045, .157], .022, CORD),
           box("drum", [0, 1.08, -.135], [.30, .22, .085], OBI, round=.7), box("drum_top", [0, 1.17, -.125], [.28, .08, .085], OBI2, round=.8), box("drum_cord", [0, 1.05, -.180], [.30, .022, .022], CORD, round=.9)]
    return "A silk kimono standing open-armed: T-shaped robe with wide flat hanging sleeves and a smooth shoulder line, crossed collar over white under-collar, broad obi with cord and clasp, dyed hem and cuffs with painted blossoms.", \
        [L("Cloth", [grp("Robe", [grp("plain", [robe, front, seams]), *paint]), grp("Collar", collar), nape], .65), L("Cloth_obi", obi, .55)]


# ================================================================ pecans (cm)
@piece("food/props/food/pecans")
def pecans():
    rnd = random.Random(4)
    COL = ["#cc7a3a", "#b4672e", "#de9148", "#bf7034"]
    DEEP = ["#8a4a1e", "#7a3e18", "#9a5626", "#82431b"]
    MID = ["#ad6029", "#984f22", "#bd7232", "#a25826"]
    def half(i, at, rot):
        c, d, mid = COL[i % 4], DEEP[i % 4], MID[i % 4]
        k = [ball("body", [0, 0, 0], [3.75, 1.50, 2.15], c),
             ball("shoulder", [-.45, -.02, 0], [2.60, 1.46, 2.22], c, blend=.10),
             spl("groove", [(-1.95, .14, 0, .14), (-.95, .66, .05, .20), (.1, .80, -.04, .22), (1.05, .64, .04, .18), (1.95, .10, 0, .12)], d, mode="sub", blend=.14)]
        def top(x, z): return .75*math.sqrt(max(0.0, 1-(x/1.875)**2-(z/1.075)**2))
        for s, sn in ((1, "a"), (-1, "b")):
            for nm, z0, z1, r in (("furrow", .46, .60, .10), ("seam", .76, .92, .085)):
                xs = (-1.62, -.95, 0, .95, 1.62) if nm == "furrow" else (-1.35, -.8, 0, .8, 1.35)
                pts = []
                for n_, x in enumerate(xs):
                    z = z0 + (z1-z0)*(1-(x/1.62)**2)
                    pts.append((x, top(x, z)+.035, s*(z+(.035 if n_ % 2 else -.035)), r*(.55 if n_ in (0, 4) else 1)))
                k.append(spl(sn+nm, pts, mid, mode="sub", blend=.08))
        k += [box("flat", [0, -1.50, 0], [6, 2, 4], c, mode="sub", blend=.12)]
        return grp(f"nut{i}", k, at=rv(at), rotate=rv(rot))
    nuts = []
    # (x, z, heading): outer ones tip their grooved tops outwards and up
    ring = [(-4.1, -.3, 82), (-2.3, 2.7, 32), (1.4, 3.0, -20), (4.1, .7, -72), (2.4, -2.6, 40), (-1.4, -2.9, -16)]
    for i, (x, z, a) in enumerate(ring):
        out = unit((x, 0, z)); ax = np.array((math.cos(math.radians(a)), 0, -math.sin(math.radians(a))))
        side = np.cross(ax, (0, 1, 0)); tilt = math.radians(22)*(1 if side.dot(out) > 0 else -1)
        nuts.append(half(i, (x, .66, z), (math.degrees(tilt), a, rnd.uniform(-5, 5))))
    nuts.append(half(6, (.0, .55, .1), (0, 58, 0)))
    top = [(-2.1, 1.55, .5, 56, 24, 12), (.2, 1.70, 1.5, -8, 26, -4), (2.0, 1.55, -.4, 64, -18, -16), (-.3, 1.70, -1.3, -22, -22, 8), (-.1, 2.55, .1, 24, 18, 5)]
    for i, (x, y, z, a, p, r) in enumerate(top): nuts.append(half(7+i, (x, y, z), (p, a, r)))
    return "Heap of twelve plump pecan halves, each with one deep soft groove down the middle, shallow lengthwise furrows and a flat underside.", \
        [L("Food", [grp("Heap", nuts, size=.01)], .45)]


# ================================================================ bean sprouts (mm)
@piece("food/props/food/sprouts")
def sprouts():
    rnd = random.Random(11)
    WH = ["#f4f1dc", "#eeebd2", "#f8f6e8", "#e9e8cc"]
    placed = []   # (xyz, r) samples of what lies already
    items = []
    n = 34
    for i in range(n):
        a = rnd.uniform(0, math.pi*2); rr = rnd.uniform(0, 1)**.7
        spread = 36*(1 - .55*i/n)
        cx, cz = math.cos(a)*rr*spread, math.sin(a)*rr*spread*.8
        d = math.radians(i*137.5 + rnd.uniform(-25, 25)); u = np.array((math.cos(d), 0, math.sin(d))); v = np.array((-u[2], 0, u[0]))
        ln = rnd.uniform(56, 76); bend = rnd.choice((-1, 1))*rnd.uniform(5, 15); r = rnd.uniform(2.0, 2.5)
        c0 = np.array((cx, 0, cz))
        head = c0 - u*ln*.45
        p1 = c0 - u*ln*.10 + v*bend
        p2 = c0 + u*ln*.25 + v*bend*.45
        p3 = c0 + u*ln*.45 - v*bend*.35
        curl = p3 + u*1.5 + v*rnd.choice((-1, 1))*9
        pts = [head, p1, p2, p3, curl]; rad = [r, r*1.08, r*.82, 1.45, 1.15]
        samples = []
        for (a_, ra), (b_, rb) in zip(zip(pts, rad), zip(pts[1:], rad[1:])):
            for t in np.linspace(0, 1, 7): samples.append((a_+(b_-a_)*t, ra+(rb-ra)*t))
        # let it fall onto the heap: stems may bed well into each other, and the heap stays a low dome
        y = r
        for q, rq in samples:
            for q2, r2 in placed:
                dh = math.hypot(q[0]-q2[0], q[2]-q2[2]); reach = (rq+r2)*.55
                if dh < reach: y = max(y, q2[1] + math.sqrt(reach*reach-dh*dh))
        y = min(y, r + 31*max(0, 1-(rr*spread/36)**2))
        ends = [y]*5
        ends[0] = max(r, y - rnd.uniform(-3, 7)); ends[4] = max(1.5, y - rnd.uniform(-4, 9)); ends[3] = max(2, y - rnd.uniform(0, 4))
        for k_, p in enumerate(pts): p[1] = ends[k_]
        for (a_, ra), (b_, rb) in zip(zip(pts, rad), zip(pts[1:], rad[1:])):
            for t in np.linspace(0, 1, 7): placed.append((a_+(b_-a_)*t, ra+(rb-ra)*t))
        items.append(spl(f"stem{i}", [(*p, q) for p, q in zip(pts, rad)], WH[i % 4]))
        out = unit(pts[0]-pts[1])
        hc = pts[0] + out*3.2
        side = unit(np.cross(out, (0, 1, 0)))
        rot = turn(out, (0, 1, 0))
        items.append(ball(f"head{i}a", rv(hc+side*1.3), [4.6, 9.0, 5.6], "#e8d678", rotate=rot, blend=.4))
        items.append(ball(f"head{i}b", rv(hc-side*1.3+out*.5), [4.4, 8.2, 5.4], "#efe193", rotate=rot, blend=.3))
    items.append(box("floor", [0, -50, 0], [400, 100, 400], WH[0], mode="sub"))
    return "A loose tangled heap of thirty-four white bean sprouts, each a curved stem with a two-part pale yellow head and a thin curled root.", \
        [L("Vegetable", [grp("Sprouts", items, size=.001)], .6)]


# ================================================================ moss rock (m)
@piece("everyday/props/nature/moss_rock")
def moss_rock():
    ST, ST2, MO, MO2, MO3 = "#8f908a", "#72736e", "#63832a", "#769831", "#4f6c22"
    def rock(g=0, c=ST):
        k = [ball("main", [-.02, .34, 0], [1.26+2*g, .82+2*g, .96+2*g], c),
             box("shoulder", [-.20, .36, -.02], [.72+2*g, .68+2*g, .68+2*g], c, round=.6, rotate=[8, 18, 16], blend=.10),
             box("right", [.33, .24, .06], [.60+2*g, .50+2*g, .66+2*g], c, round=.55, rotate=[-6, -24, -18], blend=.09),
             box("crown", [.02, .60, -.02], [.56+2*g, .30+2*g, .52+2*g], c, round=.6, rotate=[4, 34, -8], blend=.11),
             box("front", [-.10, .19, .26], [.66+2*g, .42+2*g, .40+2*g], c, round=.6, rotate=[-14, 8, 4], blend=.08)]
        # a few soft broken faces
        for i, (nrm, p) in enumerate((((-.75, .35, .55), (-.45, .50, .30)), ((.35, .05, .93), (.22, .30, .40)), ((.88, .42, -.2), (.53, .46, -.1)), ((-.2, .25, -.95), (0, .42, -.40)),
                                   ((-.95, .15, -.25), (-.56, .30, -.05)), ((.72, .12, .68), (.45, .22, .30)), ((-.35, .12, .93), (-.20, .22, .42)))):
            u = unit(nrm); k.append(plane(f"face{i}", tuple(u), tuple(np.array(p)+u*g), c, 4, blend=.05))
        return k
    floor = lambda c: box("floor", [0, -.5, 0], [4, 1, 4], c, mode="sub")
    def crack(n, pts, c, w=.016):
        return [rod(f"{n}{i}", a, b, w*(1-.3*i), c, mode="sub", blend=.016) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    F = Hide([grp("mass", rock())])
    def on(pts, sink=.004):
        P_, N = F.hits([(np.array((x, y, 2.0 if z > 0 else -2.0)), np.array((0, 0, -1.0 if z > 0 else 1.0))) for x, y, z in pts])
        return [tuple(p-n*sink) for p, n in zip(P_, N)]
    def crack(n, pts, w=.0065):
        q = on(pts)
        return [rod(f"{n}{i}", a, b, w*(1-.22*i), ST2, mode="sub", blend=.010) for i, (a, b) in enumerate(zip(q, q[1:]))]
    stone = grp("Rock", [grp("mass", rock()),
                         *crack("a", [(.30, .46, 1), (.21, .31, 1), (.27, .18, 1), (.22, .04, 1)]),
                         *crack("b", [(.21, .31, 1), (.34, .24, 1), (.46, .22, 1)], .011),
                         *crack("c", [(-.50, .36, 1), (-.40, .24, 1), (-.42, .08, 1)]),
                         floor(ST)])
    def B(n, p, s, rz=0, ry=0): return ball(n, p, s, MO, rotate=[0, ry, rz], blend=.035)
    where = [B("cap", [-.08, .86, -.01], [1.10, .60, .96], 8), B("cap_f", [-.04, .72, .24], [.60, .34, .44]), B("cap_r", [.26, .72, .02], [.56, .38, .74], -24), B("cap_l", [-.42, .70, .0], [.46, .40, .66], 30),
             B("back", [-.02, .64, -.34], [.66, .48, .44])]
    # ragged lower edge: cushions of uneven size set on the surface round the rock, some hanging lower
    R_ = random.Random(8)
    low_y = [.42, .52, .47, .57, .41, .55, .50, .58, .46, .53, .56, .46, .40, .55, .50, .57, .48, .42, .55, .52, .58, .45]
    for i, h in enumerate(low_y):
        a = 2*math.pi*i/len(low_y)
        for k_, (up, w) in enumerate(((0.0, .17), (.11, .25))):
            y = h+up
            P_, N = F.hits([(np.array((2*math.sin(a), y, 2*math.cos(a))), np.array((-math.sin(a), 0, -math.cos(a))))])
            d = w*R_.uniform(.8, 1.2)
            where.append(ball(f"rag{i}_{k_}", rv(P_[0]), [round(d, 3), round(d*R_.uniform(.8, 1.3), 3), round(d, 3)], MO, blend=.03))
    coat = grp("blanket", [grp("skin", rock(.026, MO)), grp("where", where, mode="intersect", blend=.018), floor(MO)])
    def cushion(n, p, s, c=MO, ry=0): return ball(n, p, s, c, rotate=[0, ry, 0], blend=.03)
    puffs = [cushion("p0", [-.30, .745, .10], [.34, .15, .30], MO2), cushion("p1", [.02, .775, -.04], [.40, .14, .36]), cushion("p2", [.24, .66, .14], [.28, .15, .26], MO2),
             cushion("p3", [-.12, .72, .22], [.26, .15, .24]), cushion("p4", [-.14, .755, -.20], [.32, .15, .28], MO3), cushion("p5", [-.42, .65, -.06], [.24, .17, .28])]
    for i, (x, y, sx, sy) in enumerate(((-.36, .30, .13, .09), (-.28, .24, .08, .11), (.04, .30, .07, .10), (.44, .14, .12, .14), (-.50, .18, .10, .12), (.14, .40, .10, .08))):
        puffs.append(ball(f"s{i}", on([(x, y, 1)], .012)[0], [sx, sy, .07], MO if i % 2 else MO2, blend=.03))
    def tone(n, c, spots, rise):
        return grp(n, [grp("spots", [ball(f"s{i}_{j}", [round(p[0]+dx*s_[0], 3), round(p[1]+dy*s_[1], 3), round(p[2]+dz*s_[2], 3)], [round(v*k, 3) for v in s_], c) for i, (p, s_) in enumerate(spots) for j, (dx, dy, dz, k) in enumerate(((0, 0, 0, .85), (.34, -.12, .1, .62), (-.32, .12, -.12, .66)))]), grp("skin", inflate(rock(), rise, c), mode="intersect", blend=.012)])
    puffs += [tone("light", MO2, (((-.26, .80, .12), [.40, .30, .34]), ((.16, .76, -.10), [.30, .26, .30]), ((.38, .62, .24), [.22, .22, .24]), ((-.40, .60, -.24), [.26, .26, .26])), .0274),
              tone("shade", MO3, (((.04, .70, .36), [.34, .22, .26]), ((-.52, .56, .08), [.24, .26, .3]), ((.22, .66, -.36), [.34, .26, .3])), .0270)]
    spots = []
    for i, (a, y) in enumerate(((10, .03), (22, .06), (33, .02), (-35, .05), (-47, .09), (-60, .03), (62, .03), (120, .04), (150, .07), (165, .02), (205, .03), (255, .05), (-20, .01))):
        a = math.radians(a)
        P_, N = F.hits([(np.array((2*math.sin(a), y+.01, 2*math.cos(a))), np.array((-math.sin(a), 0, -math.cos(a))))])
        d = R_.uniform(.14, .24)
        spots.append(((float(P_[0][0]), y, float(P_[0][2])), [round(d, 3), round(d*R_.uniform(.55, .9), 3), round(d, 3)]))
    foot = [tone("foot", MO3, spots, .028)]
    moss = grp("Cover", [coat, *puffs, *foot, floor(MO)])
    return "A rounded weathered grey boulder with soft broken faces and two cracks, under one soft thick blanket of moss with an uneven edge running down the front and low cushions at its foot.", \
        [L("Stone", [stone], .9), L("Moss", [moss], .97)]


# ================================================================ thorn branch (cm)
@piece("everyday/props/nature/thorn_branch")
def thorn_branch():
    BARK, BARK2, THORN, END, HEART = "#8f6249", "#754a34", "#a25e3c", "#dcb68c", "#b98a60"
    rnd = random.Random(21)
    P = np.array([(-37, 7.5, 3), (-19, 9.0, -3.0), (0, 8.4, 1.0), (18, 10.4, 3.4), (37, 11.0, -3.0)], float)
    R = [2.05, 1.85, 1.72, 1.55, 1.3]
    wood = [spl("stem", [(*p, r) for p, r in zip(P, R)], BARK)]
    def point(t):
        i = min(int(t), len(P)-2); f = t-i
        q = [P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]]
        p = .5*((2*q[1]) + (-q[0]+q[2])*f + (2*q[0]-5*q[1]+4*q[2]-q[3])*f*f + (-q[0]+3*q[1]-3*q[2]+q[3])*f**3)
        return p, R[i]+(R[i+1]-R[i])*f, unit(P[i+1]-P[i])
    def thorn(n, t, ang, ln, lean):
        p, r, d = point(t); u = unit(np.cross(d, (0, 1, 0))); v = np.cross(u, d)
        a = math.radians(ang); q = unit(u*math.cos(a)+v*math.sin(a)+d*lean)
        base = p + q*r*.15; tip = base + q*ln
        f = 1.4
        wood.append(lathe(n, rv(base+q*ln/2), [[f, round(-ln/2, 3)], [f*.55, round(-ln/2+1.6, 3)], [.55, round(-ln*.05, 3)], [.22, round(ln/2, 3)]], THORN, rotate=turn(q), blend=.45))
    # (place along the branch, angle round it: 90 up, 0 and 180 to the sides; length; lean towards the tip)
    for i, (t, ang, ln, lean) in enumerate(((.22, 78, 8.0, .25), (.30, 240, 7.0, -.2), (.72, 12, 9.5, .35), (1.05, 140, 9.0, .15), (1.12, 300, 6.5, .2),
                                            (1.55, 62, 7.0, -.3), (1.85, 200, 9.8, .3), (2.20, 105, 9.4, .4), (2.28, -40, 8.0, .25), (2.75, 172, 7.0, -.2),
                                            (3.05, 50, 9.0, .45), (3.15, 255, 7.5, .1), (3.55, 118, 6.8, .3), (3.62, -8, 8.6, .3))):
        thorn(f"thorn{i}", t, ang, ln*1.18, lean)
        p, r, d = point(t)
        if i % 2 == 0: wood.append(ball(f"knot{i}", rv(p), [r*2.45]*3, BARK, blend=.9))
    # knots where the thorns sit, and both sawn ends
    for i, (p, q, r) in enumerate(((P[0], P[0]-P[1], R[0]), (P[-1], P[-1]-P[-2], R[-1]))):
        d = unit(q)
        wood.append(grp(f"end{i}", [cyl("ring", [0, 0, 0], r*1.02, 1.2, BARK2, round=.15), cyl("face", [0, .35, 0], r*.82, .8, END, round=.05), cyl("heart", [0, .72, 0], r*.28, .14, HEART)],
                        at=rv(p+d*r*.75), rotate=turn(d)))
    low = min(1e9, *[(np.array(x["at"]) - 0).tolist()[1] for x in wood if "at" in x])
    def tip_y(x):
        M_ = np.array(x["rotate"]) if "rotate" in x else None
        from he01 import rot
        h = x["profile"][-1][1]
        return x["at"][1] + rot(M_)[1][1]*h
    drop = min(tip_y(x) for x in wood if x.get("brush") == "lathe")
    return "A gently bending thumb-thick branch, reddish brown with pale sawn ends, armed with fourteen long straight thorns standing out all round.", \
        [L("Wood", [grp("Branch", wood, at=[0, round(-drop*.01+.001, 4), 0], size=.01)], .8)]


def run(name):
    d, fn = OUT[name]; d = ROOT/d
    about, layers = fn()
    old = json.loads((d/"candidates/c02.json").read_text(encoding="utf-8"))["tags"]
    names = [l["name"] for l in layers]
    old["layers"] = {n: old["layers"].get(n, {"material": "cloth"}) for n in names}
    old.pop("scale", None)
    (d/"candidates/c03.json").write_text(json.dumps({"about": about, "tags": old, "layers": layers}, indent=1, default=float), encoding="utf-8")
    print(name, "written")


if __name__ == "__main__":
    for n in sys.argv[1:] or OUT: run(n)
