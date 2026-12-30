"""EV2 b16: eleven-and-one foods and a bonnet. Designed in centimetres inside a group of size .01.
Usage: python tools/designs/ev2_b16.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FOOD = ROOT / "food/props/food"
r2 = lambda v: [round(float(q), 4) for q in v]


def spl(n, pts, c, **k):
    return {"name": n, "points": [r2(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def tags(is_, aka, mats, sockets=None, setting=("kitchen",), mount="surface", hollow=()):
    lay = {n: {"material": m} for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if sockets: t["sockets"] = sockets
    return t


def cm(n, shapes, rough=.7, metal=0, k=1.0):
    return L(n, [grp(n + "_cm", shapes, size=round(.01*k, 5))], rough, metal)


def write(d, cand, about, tg, layers):
    p = d / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(d.name, cand, "written")


def plate(R, color="#f3efe6", line="#c9a266"):
    """Shallow dinner plate, top of the well at y = .5."""
    return [grp("plate", [lathe("dish", [0, .75, 0], [[R*.62, -.75], [R*.70, -.55], [R*.9, -.05], [R, .5], [R*.985, .75]], color),
                          lathe("well", [0, 1.4, 0], [[R*.66, -.9], [R*.74, -.82], [R*.955, .0], [R*1.0, .9]], color, mode="sub")]),
            grp("rim_line", [cyl("o", [0, 1.44, 0], R*.985, .16, line), cyl("i", [0, 1.44, 0], R*.945, 1, line, mode="sub")])]


# ------------------------------------------------------------------ fruitcake
def fruitcake():
    rnd = random.Random(3)
    CRUST, TOP, CRUMB = "#9a4e1e", "#853c16", "#ffb04a"
    W, H = 8.4, 8.0  # cross section
    def section(n, x, t, c, inset=0):
        """Slab of loaf cross-section (in the y z plane), thickness t along x, foot at y 0."""
        return [box(n + "_sides", [x, (H - 2.2)/2 + inset/2, 0], [t, H - 2.2 - inset, W - 2*inset], c, round=.04 if t > 1 else 0),
                S("cylinder", n + "_dome", [x, H - 3.0, 0], [4.8 - 2*inset, t, W + .5 - 2*inset], c, axis="x", round=.08 if t > 1 else 0, blend=0)]
    LEN = 11.0
    loaf = [grp("body", section("loaf", 0, LEN, CRUST) + [box("foot", [0, -3, 0], [LEN+2, 6, 14], CRUST, mode="sub")], blend=0)]
    # face slab with the pale crumb, standing a hair proud of the cut end
    loaf.append(grp("cut_face", section("crumb", LEN/2 - .1, .34, CRUMB, .5)))
    loaf.append(grp("top_skin", section("skin", 0, LEN - 1.2, TOP, -.05) + [box("under", [0, H - 7.3, 0], [LEN+2, 10, 14], TOP, mode="sub")]))
    bread = [grp("loaf", loaf, at=[-2.2, .5, -2.8], rotate=[0, -46, 0])]
    # the slice lying flat in front
    def slab(n, t, c, inset):
        return [box(n + "_b", [0, t/2, inset/2 + 1.1], [8.2 - 2*inset, t, 5.6 - inset], c, round=.06),
                S("cylinder", n + "_d", [0, t/2, -1.6], [8.7 - 2*inset, t, 5.2 - 2*inset], c)]
    slice_ = [grp("crust", slab("crust", 1.45, CRUST, 0)), grp("crumb", slab("crumb", 1.7, CRUMB, .45))]
    sl_at, sl_rot = [2.8, .5, 5.0], 24
    bread.append(grp("slice", slice_, at=sl_at, rotate=[0, sl_rot, 0]))
    for i, (x, z, d) in enumerate([(8.3, 3.2, .8), (9.0, 1.4, .6), (-1.8, 7.2, .55)]):
        bread.append(S("sphere", f"crumb{i}", [x, .5 + d*.28, z], [d*1.3, d*.7, d], CRUMB))
    # fruit
    COL = ["#d62e22", "#4a1a14", "#f4b428", "#4a1a14", "#ee7420", "#5c9a30"]
    def bit(n, at, d, c, **k):
        return box(n, at, [d, d*.75, d*.9], c, round=.6, rotate=[rnd.randint(-25, 25), rnd.randint(0, 90), rnd.randint(-25, 25)])
    top = []
    for i, (x, z) in enumerate([(-4.4, -2.0), (-3.6, 1.3), (-2.0, -.4), (-1.4, 2.6), (-.4, -2.6), (.4, .9), (1.6, -1.1), (2.3, 2.1), (3.3, -.2), (3.9, -2.4), (4.6, 1.2), (-4.7, .9), (1.0, 2.9), (-2.6, -2.7)]):
        zz = max(-1, min(1, z/4.45))
        y = H - 3.0 + 2.4*math.sqrt(1 - zz*zz) - .02
        top.append(bit(f"top{i}", [x, y, z], rnd.uniform(.8, 1.15), COL[i % 6]))
    face_ = [bit(f"face{i}", [LEN/2 - .02, y, z], rnd.uniform(.6, 1.0), COL[(i*5 + 1) % 6])
             for i, (y, z) in enumerate([(1.2, -2.6), (1.6, .9), (2.9, -.9), (3.2, 2.5), (4.5, .4), (4.8, -2.4), (5.9, 1.6), (6.4, -.6), (2.1, -0.0), (3.9, -3.0)])]
    front = [bit(f"side{i}", [x, y, W/2 - .05], .75, COL[(i*3) % 6]) for i, (x, y) in enumerate([(-3.8, 2.2), (-1.2, 4.3), (1.4, 1.6), (3.4, 3.9), (-.2, 2.7)])]
    fruit = [grp("on_loaf", top + face_ + front, at=[-2.2, .5, -2.8], rotate=[0, -46, 0])]
    fruit.append(grp("on_slice", [bit(f"s{i}", [x, 1.66, z], d, c) for i, (x, z, d, c) in enumerate(
        [(-2.4, -1.4, .9, COL[0]), (-.6, -2.4, .7, COL[3]), (1.6, -1.6, 1.0, COL[2]), (.1, -.2, .8, COL[1]), (-2.4, 1.8, .9, COL[3]), (2.6, .9, .9, COL[0]), (.8, 2.7, 1.0, COL[4]), (1.0, .8, .7, COL[1]), (-1.4, -.4, .7, COL[1]), (2.7, -2.4, .7, COL[3]), (-.7, .9, .6, COL[3])])], at=sl_at, rotate=[0, sl_rot, 0]))
    write(FOOD/"fruitcake", "c02", "Fruitcake loaf with a domed brown crust on a plate, the end cut to a golden crumb, one slice lying in front, candied cherries, angelica and peel set into top and faces.",
          tags("fruitcake", ["fruit cake", "christmas cake"], {"Ceramic": "ceramic", "Bread": "bread", "Fruit": "fruit"}),
          [cm("Ceramic", plate(12.5, line="#b9bcc0"), .3), cm("Bread", bread, .8), cm("Fruit", fruit, .4)])


# ------------------------------------------------------------------ fudge
def fudge():
    rnd = random.Random(7)
    cols = ["#93502f", "#9d5835", "#8a492b", "#a35e39"]
    S3 = 3.3
    pieces = []
    def sq(i, x, y, z, yaw, tilt=(0, 0)):
        c = cols[i % 4]
        kids = [box("block", [0, 0, 0], [S3, 2.9, S3], c, round=.13),
                box("top_skin", [0, 1.36, 0], [S3*.86, .24, S3*.86], "#ab6641", round=.3),
                S("sphere", "swirl", [-.3, 1.42, .1], [2.0, .28, .55], "#b87450", rotate=[0, 30 + i*37, 0], blend=.15),
                S("sphere", "nick", [1.55, -.3 + (i % 3)*.5, 1.5], [.55, .45, .55], c, mode="sub")]
        pieces.append(grp(f"sq{i}", kids, at=[x, y, z], rotate=[tilt[0], yaw, tilt[1]]))
    base = .5 + 1.45
    for i, (x, z, a) in enumerate([(-3.8, -1.9, 6), (.0, -2.6, -4), (3.9, -1.6, 12), (-2.2, 1.7, -12), (1.9, 1.6, 8), (-.2, 5.2, 28)]):
        sq(i, x, base, z, a)
    for j, (x, z, a) in enumerate([(-1.9, -1.1, -8), (1.9, -.9, 11), (-.1, 2.1, -22)]):
        sq(6 + j, x, base + 2.86, z, a)
    sq(9, 0, base + 5.72, -.1, 20)
    write(FOOD/"fudge", "c02", "Ten soft squares of chocolate fudge piled in a little pyramid on a cream plate with a tan rim line, each with a smooth top skin and a knife swirl.",
          tags("fudge", ["chocolate fudge", "fudge squares"], {"Ceramic": "ceramic", "Chocolate": "chocolate"}),
          [cm("Ceramic", plate(8.6), .3), cm("Chocolate", pieces, .55)])


# ------------------------------------------------------------------ ginger
def ginger():
    C, C2, RING, SCAR = "#eecb92", "#f4d6a2", "#b98a4e", "#d6a86c"
    def finger(n, pts, c=C, b=.7):
        return spl(n, pts, c, blend=b)
    body = [finger("spine", [(-4.6, 1.7, .6, 1.35), (-1.8, 1.9, -.1, 1.9), (1.4, 1.8, .1, 1.65), (3.6, 1.6, -.5, 1.4)]),
            ball("knuckle", [-.9, 2.0, .2], [4.6, 3.4, 4.0], C, blend=.8),
            finger("f_left", [(-4.0, 1.7, .5, 1.35), (-5.6, 1.4, 1.9, 1.15), (-6.0, 1.15, 3.4, 1.05)], C2),
            finger("f_front", [(-1.2, 1.7, .5, 1.5), (-.9, 1.5, 2.8, 1.2), (-1.9, 1.15, 4.0, 1.0)]),
            finger("f_back", [(-2.2, 1.9, -.5, 1.4), (-3.2, 1.8, -2.4, 1.15), (-3.0, 1.7, -3.9, 1.0)]),
            finger("f_back2", [(.6, 1.8, -.4, 1.4), (1.0, 1.9, -2.3, 1.2), (2.3, 1.8, -3.5, 1.05)], C2),
            finger("f_right", [(2.6, 1.7, -.2, 1.45), (4.8, 1.55, .2, 1.3), (6.3, 1.35, -.5, 1.1)], C2),
            finger("f_right2", [(2.2, 1.6, .2, 1.3), (3.6, 1.3, 2.0, 1.1), (5.0, 1.1, 2.6, .95)]),
            ball("bud1", [-5.3, 1.6, -.6], [2.0, 1.7, 1.9], C2, blend=.5), ball("bud2", [.9, 3.2, .4], [1.9, 1.5, 1.7], C2, blend=.45),
            ball("bud3", [3.9, 2.5, -1.3], [1.6, 1.4, 1.6], C, blend=.4)]
    def rings(n, tip, back, rs):
        d = [b - a for a, b in zip(tip, back)]; l = math.hypot(*d); d = [q/l for q in d]
        return [ball(f"{n}{i}", [tip[0] - d[0]*3.0 + d[0]*(3.0 + s), tip[1] + d[1]*s, tip[2] - d[2]*3.0 + d[2]*(3.0 + s)], [1, 1, 1], RING) for i, s in enumerate(rs)]
    seams = []
    def seam_at(n, tip, back, dists):
        d = [b - a for a, b in zip(tip, back)]; l = math.hypot(*d); d = [q/l for q in d]
        yaw = math.degrees(math.atan2(d[0], d[2]))
        for i, s in enumerate(dists):
            c = [tip[j] + d[j]*s for j in range(3)]
            # a thin disc across the finger: the seam runs where its two faces cross the skin
            seams.append(grp(f"{n}{i}", [cyl("d", [0, 0, 0], 2.05, .02, RING, axis="z")], at=r2(c), rotate=[0, round(yaw + (i % 2)*9 - 4, 1), 0], mode="seam", blend=.13))
    seam_at("l", (-6.0, 1.15, 3.4), (-4.9, 1.55, 1.2), [1.0, 2.2])
    seam_at("fr", (-1.9, 1.15, 4.0), (-.9, 1.55, 2.4), [1.05, 2.3])
    seam_at("bk", (-3.0, 1.7, -3.9), (-3.15, 1.8, -2.0), [1.0, 2.2])
    seam_at("bk2", (2.3, 1.8, -3.5), (.9, 1.9, -1.9), [1.0, 2.2])
    seam_at("r", (6.3, 1.35, -.5), (4.4, 1.6, .2), [.95, 2.1])
    seam_at("r2", (5.0, 1.1, 2.6), (3.4, 1.3, 1.8), [.9, 1.9])
    scars = [ball(f"scar{i}", p, [s, s*.8, s], SCAR) for i, (p, s) in enumerate([
        ((-6.05, 1.2, 4.3), 1.0), ((-2.35, 1.2, 4.75), 1.0), ((-2.95, 1.75, -4.75), 1.0), ((7.25, 1.3, -.95), 1.05), ((5.75, 1.05, 2.95), .9), ((3.0, 1.8, -4.1), 1.0)])]
    write(FOOD/"ginger", "c02", "Knobbly ginger rhizome: a fat middle with six stubby fingers and three buds, grooved skin rings round each finger and pale tip scars.",
          tags("ginger", ["ginger root", "root ginger"], {"Spice": "spice"}),
          [cm("Spice", [grp("root", body)] + seams + [grp("tips", scars)], .75)])


# ------------------------------------------------------------------ gumdrops
def gumdrops():
    rnd = random.Random(11)
    COL = {"r": ("#e0344a", "#f58c98"), "o": ("#f28a18", "#fbc176"), "y": ("#f2c81e", "#fbe58a"), "g": ("#4fae45", "#a6dc98"),
           "p": ("#e85a92", "#f7a9c6"), "v": ("#8b4fc0", "#c29ce0")}
    drops = []
    def drop(i, at, col, tilt=(0, 0)):
        c, light = COL[col]
        kids = [lathe("dome", [0, 0, 0], [[.82, 0], [1.05, .22], [1.0, .8], [.78, 1.45], [.46, 1.88], [0, 2.05]], c)]
        prof = [(.35, 1.02), (.9, .98), (1.4, .80), (1.75, .57)]
        a = rnd.uniform(0, 360)
        for j in range(13):
            y, r = prof[j % 4]; a += 137
            kids.append(box(f"sugar{j}", [round((r - .03)*math.cos(math.radians(a)), 3), y, round((r - .03)*math.sin(math.radians(a)), 3)], [.14, .14, .14], light, rotate=[rnd.randint(0, 80), rnd.randint(0, 80), 30]))
        kids.append(box("sugar_top", [.1, 2.02, .08], [.18, .14, .18], light, rotate=[0, 35, 0]))
        drops.append(grp(f"drop{i}", kids, at=at, rotate=[tilt[0], rnd.randint(0, 90), tilt[1]]))
    for i, (x, z, c, t) in enumerate([(-2.1, -.9, "y", (0, 0)), (.0, -1.7, "g", (0, 0)), (2.0, -.8, "r", (0, 0)), (-1.0, .3, "o", (0, 0)), (1.0, .45, "v", (0, 0)),
                                      (-2.3, 1.2, "p", (0, 0)), (.1, 2.1, "y", (0, 0)), (2.3, 1.3, "g", (0, 0))]):
        drop(i, [x, 0, z], c, t)
    drop(8, [-1.05, 1.45, -.75], "r", (-12, 14))
    drop(9, [1.05, 1.45, -.7], "o", (-10, -15))
    drop(10, [.05, 1.4, .95], "p", (18, 3))
    drop(11, [0, 2.55, -.1], "g", (6, -5))
    drop(12, [3.35, .95, .35], "o", (15, -82))
    write(FOOD/"gumdrops", "c02", "Little heap of thirteen soft dome gumdrops in six colours, sprinkled with a few pale sugar crystals.",
          tags("gumdrops", ["gumdrop", "gum drops", "jelly sweets"], {"Sugar": "sugar"}),
          [cm("Sugar", drops, .45, k=.9)])


# ------------------------------------------------------------------ peas
def peas():
    rnd = random.Random(5)
    POD, POD2, IN, PEA = "#62a62a", "#72b432", "#a2d24c", "#9ad636"
    P2 = ["#9ad636", "#a6de42", "#8cca30"]
    # open pod: boat hollowed from above
    open_pod = [spl("shell", [(-5.6, 1.05, 0, .3), (-3.2, 1.2, 0, 1.2), (0, 1.3, 0, 1.38), (3.2, 1.2, 0, 1.2), (5.7, 1.45, 0, .22)], POD),
                spl("hollow", [(-4.6, 2.05, 0, .2), (-3.2, 1.95, 0, .95), (0, 2.0, 0, 1.1), (3.2, 1.95, 0, .95), (4.4, 2.25, 0, .2)], IN, mode="sub"),
                spl("stem", [(-5.5, 1.05, 0, .28), (-6.2, 1.4, .1, .2), (-6.5, 2.1, .2, .17)], "#6f9c33"),
                ball("cap", [-5.45, 1.1, 0], [.8, .8, .8], "#6f9c33")]
    for i, (x, d) in enumerate([(-3.3, 1.55), (-1.75, 1.75), (.05, 1.85), (1.85, 1.75), (3.4, 1.5)]):
        open_pod.append(ball(f"pea{i}", [x, .2 + d/2 + .12, 0], d, P2[i % 3]))
    closed = [spl("pod", [(-4.6, .55, 0, .25), (-2.4, .85, .35, .82), (.2, .95, .55, .92), (2.6, .9, .25, .78), (4.6, 1.1, -.4, .2)], POD2),
              spl("ridge", [(-4.4, 1.0, 0, .16), (-2.0, 1.62, .35, .15), (.4, 1.82, .55, .15), (2.8, 1.6, .2, .14), (4.5, 1.25, -.4, .13)], POD, blend=.12),
              spl("stem", [(-4.5, .55, 0, .26), (-5.3, .7, -.3, .2), (-5.5, 1.35, -.6, .16)], "#6f9c33"),
              ball("cap", [-4.45, .6, 0], [.7, .7, .7], "#6f9c33")]
    loose = [ball(f"loose{i}", [x, .75, z], 1.5, P2[i % 3]) for i, (x, z) in enumerate([(2.6, 3.85), (4.0, 3.55), (-3.6, 4.55)])]
    veg = [grp("open", open_pod, at=[-.6, -.02, 3.0], rotate=[0, 12, 0]),
           grp("closed", closed, at=[2.0, .02, -1.0], rotate=[0, 38, 0]),
           grp("loose", loose)]
    # bowl heaped with peas, behind on the left
    bowl = [grp("bowl", [lathe("outer", [0, 2.1, 0], [[2.0, -2.1], [2.3, -1.75], [3.6, -.6], [4.15, .9], [4.25, 2.1]], "#ded7c6"),
                         lathe("inner", [0, 2.5, 0], [[1.6, -1.8], [3.0, -1.2], [3.75, .2], [3.9, 2.0]], "#ece6d8", mode="sub")]),
            grp("lip", [cyl("o", [0, 4.1, 0], 4.36, .36, "#b59a76", round=.5), cyl("i", [0, 4.1, 0], 3.86, 1, "#b59a76", mode="sub")])]
    BX, BZ = -2.2, -1.5
    heap = [ball("mound", [0, 3.0, 0], [7.4, 3.0, 7.4], "#5f9222")]
    pts = []
    for n, r, y in [(12, 3.05, 4.0), (8, 2.0, 4.55), (4, .95, 4.95), (1, 0, 5.15)]:
        for k in range(n):
            a = 2*math.pi*k/n + r
            pts.append((r*math.cos(a) + rnd.uniform(-.2, .2), y + rnd.uniform(-.15, .2), r*math.sin(a) + rnd.uniform(-.2, .2)))
    heap += [ball(f"b{i}", r2(p), rnd.uniform(1.3, 1.55), P2[i % 3]) for i, p in enumerate(pts)]
    veg.append(grp("heap", heap, at=[BX, 0, BZ]))
    write(FOOD/"peas", "c02", "Open pea pod with five peas in a row, a second closed pod, three loose peas and a stoneware bowl heaped with shelled peas.",
          tags("peas", ["pea pod", "pea", "green peas", "peapod"], {"Ceramic": "ceramic", "Vegetable": "vegetable"}),
          [cm("Ceramic", [grp("at_bowl", bowl, at=[BX, 0, BZ])], .35), cm("Vegetable", veg, .55)])


# ------------------------------------------------------------------ pecans
def pecans():
    rnd = random.Random(9)
    C = ["#da8a42", "#e6984c", "#cc7c38", "#e09046"]
    DARK = "#6e3210"
    nuts = []
    def nut(i, at, yaw, pitch=0, roll=0):
        c = C[i % 4]
        kids = []
        for s in (-1, 1):
            kids.append(S("sphere", f"lobe{int(s > 0)}", [0, 0, s*.55], [3.9, 1.4, 1.1], c, blend=.0))
        kids.append(S("sphere", "core", [0, -.22, 0], [3.7, .8, 1.5], DARK))
        for s in (-1, 1):
            # one wavy furrow down each half
            for j, (x, dz, a) in enumerate([(-.9, .03, 14), (.05, -.06, -15), (1.0, .03, 13)]):
                kids.append(S("sphere", f"f{int(s > 0)}{j}", [x, .68 - (.07 if j != 1 else 0), s*(.52 + dz)], [1.45, .62, .27], DARK, mode="sub", rotate=[0, a*s, 0]))
        kids.append(S("sphere", "crease", [0, .72, 0], [3.6, 1.0, .34], DARK, mode="sub"))
        for s in (-1, 1):
            # a second, lower furrow along the outer flank
            for j, (x, a) in enumerate([(-.75, -11), (.8, 12)]):
                kids.append(S("sphere", f"w{int(s > 0)}{j}", [x, .28, s*1.02], [1.9, .24, .24], DARK, mode="sub", rotate=[0, a*s, 0]))
        nuts.append(grp(f"nut{i}", kids, at=at, rotate=[roll, yaw, pitch]))
    ring1 = [(-4.3, -.6, 75), (-3.1, 2.3, 35), (.1, 3.5, 96), (3.2, 2.3, -38), (4.4, -.6, -80), (2.6, -3.0, 28), (-.4, -3.4, -6), (-3.1, -2.8, -44), (-1.2, .2, 60), (1.5, .1, -62)]
    for i, (x, z, a) in enumerate(ring1):
        nut(i, [x, .66, z], a + rnd.randint(-8, 8))
    for i, (x, y, z, a, p, r) in enumerate([(-2.6, 1.5, -.5, 20, 8, 6), (.2, 1.55, 1.8, -16, -6, 14), (2.5, 1.5, -.9, 70, 10, -4), (-.4, 1.55, -1.9, -55, -4, -10), (.1, 2.4, -.1, 28, 4, 8)]):
        nut(10 + i, [x, y, z], a, p, r)
    write(FOOD/"pecans", "c02", "Heap of fifteen pecan halves, each two plump lobes with a deep middle crease and a wavy furrow down either side.",
          tags("pecans", ["pecan", "pecan nuts", "nuts"], {"Food": "food"}),
          [cm("Food", nuts, .5)])


# ------------------------------------------------------------------ peppermint
def peppermint():
    W, RED = "#f7f4ee", "#d4202c"
    R, H = 1.27, 1.12
    candy = [S("cylinder", "disc", [0, H/2, 0], [2*R, H, 2*R], W, round=.55)]
    stripes = [grp("bars", [grp("b", [box("bar", [0, 0, R*.98], [.33, 1.5, 1.0], RED)], at=[0, H/2, 0], rotate=[0, i*30, 0]) for i in range(12)]),
               grp("skin", [S("cylinder", "shell", [0, H/2, 0], [2*R + .05, H + .05, 2*R + .05], RED, round=.55),
                            cyl("middle", [0, H/2, 0], R*.5, 3, RED, mode="sub")], mode="intersect")]
    write(FOOD/"peppermint", "c02", "Single soft-edged round peppermint drop, white with twelve red stripes running over its rim and in toward a white middle.",
          tags("peppermint", ["mint", "peppermint candy", "candy cane mint", "mint sweet"], {"Sugar": "sugar"}),
          [cm("Sugar", [grp("candy", candy + [grp("stripes", stripes)])], .25)])


# ------------------------------------------------------------------ pepperoni
def pepperoni():
    rnd = random.Random(13)
    WOOD, DW = "#d9a263", "#bd8648"
    RED, RIM, FAT, DARK, SKIN = "#ee603a", "#c23a20", "#ffc080", "#9c2a18", "#b8371f"
    BH = 1.4
    board = [grp("board", [box("plank", [-1.3, BH/2, 0], [21, BH, 13], WOOD, round=.12),
                           box("handle", [10.2, BH/2, 0], [5.4, BH, 3.6], WOOD, round=.12, blend=.6),
                           cyl("end", [12.6, BH/2, 0], 2.0, BH, WOOD, blend=.4, round=.2),
                           cyl("hole", [12.9, BH/2, 0], .7, 4, DW, mode="sub"),
                           box("grain1", [-1.3, BH, -3.1], [19.4, .12, .14], DW, mode="sub"), box("grain2", [-3, BH, 1.4], [14, .12, .12], DW, mode="sub"),
                           box("grain3", [1.5, BH, 4.6], [13, .12, .12], DW, mode="sub")])]
    def slice_(n, at, rot=(0, 0, 0), r=3.4, seed=0):
        g = random.Random(seed)
        kids = [cyl("rind", [0, 0, 0], r, .46, RIM, round=.3), cyl("meat", [0, .04, 0], r - .24, .50, RED)]
        a = g.uniform(0, 360)
        for j in range(14):
            a += 137.5; d = (r - .65)*math.sqrt((j + .6)/14)
            kids.append(cyl(f"fat{j}", [round(d*math.cos(math.radians(a)), 3), .06, round(d*math.sin(math.radians(a)), 3)], g.uniform(.22, .44), .49, FAT if j % 4 else DARK))
        return grp(n, kids, at=at, rotate=list(rot))
    meat = []
    y = BH + .22
    for i in range(10):
        meat.append(slice_(f"stack{i}", [1.3 + rnd.uniform(-.25, .25), y + i*.46, -1.2 + rnd.uniform(-.25, .25)], (0, rnd.randint(0, 90), 0), seed=i + 3))
    meat.append(slice_("lying1", [-1.7, BH + .24, 2.8], (0, 20, 0), seed=21))
    meat.append(slice_("lying2", [3.6, BH + .32, 3.0], (0, 70, -3), seed=33))
    # the sausage itself, lying at the back with its cut end toward the slices
    log = [cyl("log", [0, 0, 0], 2.55, 9.4, SKIN, axis="x", round=.5),
           cyl("tail", [-4.7, 0, 0], .8, .9, "#7a1f10", axis="x", round=.4), cyl("tie", [-5.35, 0, 0], .45, .7, "#d9c6a0", axis="x", round=.3),
           box("trim", [8.5, 0, 0], [9, 8, 8], RED, mode="sub"),
           cyl("face_rind", [3.98, 0, 0], 2.4, .16, RIM, axis="x"), cyl("face", [4.02, 0, 0], 2.18, .2, RED, axis="x")]
    log += [cyl(f"end_fat{i}", [4.05, a, b], r, .2, FAT, axis="x") for i, (a, b, r) in enumerate([(1.1, .5, .3), (.2, -1.2, .36), (-.9, .3, .25), (-.3, 1.3, .2), (1.2, -.8, .18), (-1.4, -.7, .22), (.3, .1, .2)])]
    log += [S("sphere", f"skin_fat{i}", [x, 2.5*math.cos(math.radians(a)), 2.5*math.sin(math.radians(a))], [.55, .16, .4], "#e07a4c", rotate=[a, 0, 0]) for i, (x, a) in enumerate([(-2.8, 20), (-1.2, -15), (.4, 48), (1.8, 5), (2.8, -40), (-.3, 70), (-2.0, -55), (1.0, -5)])]
    meat.append(grp("sausage", log, at=[-6.2, BH + 2.5, -2.6], rotate=[0, 14, 0]))
    write(FOOD/"pepperoni", "c02", "Pepperoni sausage with a tied end lying on a wooden paddle board beside a stack of its round slices, two more slices in front, flecked with fat.",
          tags("pepperoni", ["pepperoni sausage", "salami sausage", "sausage slices"], {"Wood": "wood", "Meat": "meat"}),
          [cm("Wood", board, .7), cm("Meat", meat, .5)])


# ------------------------------------------------------------------ pistachios
def pistachios():
    rnd = random.Random(17)
    SH, SH2, IN, NUT, NUT2, SKIN = "#f6e0b4", "#eecf9a", "#d4ac70", "#a9bc3a", "#bccb4e", "#8a5a58"
    out = []
    def shelled(i, at, rot):
        c = SH if i % 3 else SH2
        shell = [S("sphere", "body", [0, 0, 0], [2.3, 1.42, 1.55], c),
                 S("sphere", "tip", [.55, 0, 0], [1.5, 1.0, 1.05], c, blend=.25),
                 S("sphere", "cavity", [0, .08, 0], [1.98, 1.15, 1.24], IN, mode="sub"),
                 # the split: a lens-shaped opening along the top and round the pointed end
                 S("sphere", "split", [.35, .72, 0], [2.6, 1.25, .86], IN, mode="sub")]
        kids = [grp("shell", shell), S("sphere", "nut", [.05, .02, 0], [2.02, 1.18, 1.14], NUT if i % 2 else NUT2),
                S("sphere", "nut_skin", [-.35, .42, .12], [.62, .34, .4], SKIN, rotate=[0, 25, 10])]
        out.append(grp(f"p{i}", kids, at=at, rotate=rot))
    for i, (x, z, a) in enumerate([(-3.0, -.4, 165), (-2.2, 1.6, 215), (-.2, 2.1, 262), (1.9, 1.5, 320), (3.0, -.3, 10), (2.0, -2.0, 45), (-.1, -1.85, 92), (-2.1, -2.0, 128), (-.9, -.2, 200), (1.1, -.1, 340)]):
        roll = rnd.randint(-8, 10)
        shelled(i, [x, .72, z], [roll, -a, 0])
    for i, (x, y, z, a, r, p) in enumerate([(-1.7, 1.6, -.7, 140, 8, 10), (.1, 1.7, .9, 255, 6, -8), (1.5, 1.6, -.9, 30, -6, 12), (-.2, 2.35, -.5, 190, 8, 6)]):
        shelled(10 + i, [x, y, z], [r, -a, p])
    out.append(grp("loose_nut", [S("sphere", "kernel", [0, 0, 0], [1.9, 1.0, 1.05], NUT2), S("sphere", "skin1", [-.3, .2, .1], [1.2, .72, .92], SKIN), S("sphere", "green", [.1, .3, 0], [1.25, .52, .7], NUT)], at=[1.1, .5, 3.05], rotate=[0, 22, 0]))
    shelled(14, [-.6, .72, 3.2], [20, 100, 0])
    write(FOOD/"pistachios", "c02", "Small heap of split pistachio shells, green kernels with a mauve skin showing through every split, one bare kernel in front.",
          tags("pistachios", ["pistachio", "pistachio nuts", "nuts"], {"Food": "food"}),
          [cm("Food", out, .55)])


# ------------------------------------------------------------------ sprouts
def sprouts():
    rnd = random.Random(21)
    CORE, L1, L2, L3, STEM = "#d4ee80", "#a0d048", "#b8e05a", "#8cbc3e", "#eef2b4"
    out = []
    def sprout(i, at, d, rot):
        r = d/2
        kids = [S("sphere", "core", [0, 0, 0], [d*.94, d*1.02, d*.94], CORE)]
        a0 = rnd.uniform(0, 360)
        # outer leaves: thin caps of a slightly larger ball, each cut by a tilted ball so its edge curves
        for j, (a, c, grow, lift) in enumerate([(0, L1, .07, .1), (125, L2, .115, -.05), (245, L3, .09, .05), (65, L2, .03, .55)]):
            aa = math.radians(a0 + a)
            dx, dz = math.cos(aa), math.sin(aa)
            kids.append(grp(f"leaf{j}", [S("sphere", "cap", [0, 0, 0], [d*(.94 + grow), d*(1.02 + grow), d*(.94 + grow)], c),
                                         S("sphere", "edge", [r2([dx*r*.95])[0], round(r*(lift - .25), 3), r2([dz*r*.95])[0]], [d*1.12, d*1.28, d*1.12], c, mode="intersect")]))
        kids.append(cyl("stalk", [0, -r*1.0, 0], r*.3, r*.3, STEM, round=.3))
        out.append(grp(f"sprout{i}", kids, at=at, rotate=rot))
    for i, (x, z, d) in enumerate([(-3.5, -.9, 3.7), (-.2, -2.6, 3.5), (3.3, -1.1, 3.8), (-2.0, 2.0, 3.6), (1.6, 2.1, 3.9)]):
        sprout(i, [x, d/2 + .08, z], d, [rnd.randint(-18, 18), rnd.randint(0, 360), rnd.randint(-18, 18)])
    sprout(5, [-1.5, 4.45, -.55], 3.6, [22, 40, 15])
    sprout(6, [1.55, 4.55, -.3], 3.4, [-14, 200, -20])
    sprout(7, [5.5, 1.6, 2.6], 3.1, [78, 20, -40])
    write(FOOD/"sprouts", "c02", "Little pile of brussels sprouts, each wrapped in overlapping curved leaves over a light heart, with the cut stalk showing.",
          tags("sprouts", ["brussels sprouts", "brussel sprouts", "sprout"], {"Vegetable": "vegetable"}),
          [cm("Vegetable", out, .6)])


# ------------------------------------------------------------------ sugar cubes
def sugar_cubes():
    W = ["#f6f5f1", "#eeede9", "#fbfaf6"]
    E = 1.45
    cubes = []
    def cube(i, x, y, z, a, tilt=0):
        cubes.append(box(f"c{i}", [x, y, z], [E, E, E], W[i % 3], round=.14, rotate=[0, a, tilt]))
    i = 0
    for x, z, a in [(-1.6, -1.55, 4), (.02, -1.62, -5), (1.62, -1.5, 8), (-1.55, .03, -7), (.03, 0, 2), (1.6, .05, -3), (-1.62, 1.58, 9), (0, 1.56, -4), (1.58, 1.62, 6)]:
        cube(i, x, E/2, z, a); i += 1
    for x, z, a in [(-.8, -.78, 6), (.82, -.8, -8), (-.78, .8, -5), (.8, .78, 11)]:
        cube(i, x, E*1.5 - .02, z, a); i += 1
    cube(i, .02, E*2.5 - .04, 0, 24)
    write(FOOD/"sugar_cubes", "c02", "White sugar lumps stacked in a small three-step pyramid the top lump turned askew.",
          tags("sugar_cubes", ["sugar", "sugar lumps", "sugar cube"], {"Sugar": "sugar"}),
          [cm("Sugar", cubes, .85)])


# ------------------------------------------------------------------ taffy
def taffy():
    rnd = random.Random(23)
    COL = {"pink": ("#ffa8c4", "#ffcada"), "blue": ("#a2e4f6", "#c8f0fa"), "yellow": ("#ffe88a", "#fff3b8"), "green": ("#bcee98", "#d8f8be")}
    PAPER, PAPER2 = "#ffffff", "#f3f6fa"
    sweets, paper = [], []
    def candy(i, at, rot, col):
        c, light = COL[col]
        body = [grp("chew", [box("b", [0, 0, 0], [3.2, 1.9, 2.35], c, round=.4),
                             box("facet", [0, 0, 0], [3.6, 2.5, 2.5], c, round=.1, rotate=[45, 0, 0], mode="intersect")]),
                S("sphere", "puff", [0, .12, 0], [2.9, 1.95, 2.1], c, blend=.35),
                S("sphere", "fold1", [1.2, .82, .2], [1.3, .22, .2], light, rotate=[0, 28, 0], blend=.1),
                S("sphere", "fold2", [-1.2, .8, -.25], [1.3, .22, .2], light, rotate=[0, 22, 0], blend=.1),
                S("sphere", "fold3", [-1.25, .7, .45], [1.0, .2, .18], light, rotate=[0, -35, 0], blend=.1)]
        sweets.append(grp(f"candy{i}", body, at=at, rotate=rot))
        ends = []
        for s in (-1, 1):
            # a flat fan of twisted paper: flattened lobes spreading from the knot
            fan = []
            for j, a in enumerate((-36, -18, 0, 18, 36)):
                t = math.radians(a)
                l = 1.75 - .12*(j % 2)
                fan.append(S("sphere", f"lobe{j}", [s*math.cos(t)*l*.5, .06*(j % 2), math.sin(t)*l*.62], [l, .34 + .12*(j % 2), .62], PAPER if j % 2 == 0 else PAPER2, rotate=[0, -a*s, 0], blend=.16))
            e = [S("sphere", "knot", [s*1.82, 0, 0], [.55, .62, .66], PAPER2), grp("fan", fan, at=[s*1.9, 0, 0], rotate=[30*s, 0, 0], blend=.1)]
            ends.append(grp(f"end{int(s > 0)}", e))
        paper.append(grp(f"wrap{i}", ends, at=at, rotate=rot))
    candy(0, [-2.5, .95, -1.7], [0, 28, 0], "blue")
    candy(1, [1.3, .95, -2.4], [0, -22, 0], "pink")
    candy(2, [2.6, .95, .5], [0, -38, 0], "yellow")
    candy(3, [-1.3, .95, 2.0], [0, -12, 0], "pink")
    candy(4, [-.2, 2.45, -.4], [6, 52, 0], "green")
    write(FOOD/"taffy", "c02", "Five wrapped taffy chews in pastel pink, blue, yellow and green, plump eight-sided middles with fanned twists of wax paper at both ends.",
          tags("taffy", ["salt water taffy", "toffee chew", "candy chews"], {"Sugar": "sugar", "Paper": "paper"}),
          [cm("Sugar", sweets, .4, k=.93), cm("Paper", paper, .3, k=.93)])


# ------------------------------------------------------------------ bonnet
def bonnet():
    C, C2, TR, IN = "#eadfc4", "#e3d5b6", "#d9c7a2", "#d8c8a6"
    Y = 11.6                       # middle of the face opening
    # crown: a puffed hollow bag behind the band
    crown = [grp("bag", [S("sphere", "puff", [0, Y + .4, -4.3], [21.6, 21.0, 15.0], C),
                         S("sphere", "hollow", [0, Y + .3, -3.8], [18.8, 18.2, 13.2], IN, mode="sub"),
                         box("front_cut", [0, Y, 8.6], [30, 30, 18], IN, mode="sub")])]
    # gathers: soft ridges running from the back toward the band, each a little different
    gathers = []
    for k in range(15):
        a = math.radians(k*24 + 6)
        ca, sa = math.cos(a), math.sin(a)
        def P(z, f, r):
            t = (z + 4.3)/7.5; q = math.sqrt(max(0, 1 - t*t))*f
            return (10.8*q*ca, Y + .4 + 10.5*q*sa, z, r)
        start = -11.3 if k % 2 else -10.2
        gathers.append(spl(f"g{k}", [P(start, .99, .12), P(-7.4, 1.01, .5), P(-3.8, 1.025, .8), P(-.8, .99, .25)], C if k % 3 else C2, blend=1.1))
    crown.append(grp("gathers", gathers))
    puffs = []
    for k in range(20):
        a = math.radians(k*18 + 3)
        puffs.append(S("sphere", f"p{k}", [round(9.55*math.cos(a), 3), round(Y + .35 + 9.4*math.sin(a), 3), -1.7 - (k % 3)*.3], [2.0 + (k % 2)*.5, 2.0 + (k % 2)*.5, 3.0], C if k % 2 else C2, blend=1.0))
    creases = []
    for k in range(15):
        a = math.radians(k*24 + 18)
        ca, sa = math.cos(a), math.sin(a)
        def Q(z, f, r):
            q = math.sqrt(max(0, 1 - ((z + 4.3)/7.5)**2))*f
            return (10.8*q*ca, Y + .4 + 10.5*q*sa, z, r)
        creases.append(spl(f"c{k}", [Q(-8.6 - (k % 3), 1.06, .1), Q(-5.4, 1.045, .38), Q(-2.0, 1.035, .5)], "#d5c6a4", mode="sub", blend=.6))
    body_ = crown[0]["children"] + crown[1]["children"] + puffs + creases
    body_ += [S("sphere", "inside", [0, Y + .3, -3.8], [18.8, 18.2, 13.2], IN, mode="sub"), box("mouth", [0, Y, 8.6], [30, 30, 18], IN, mode="sub"),
              box("floor", [0, Y - 19, -2], [40, 20, 8], C, mode="sub")]
    crown = [grp("crown", body_)]
    band = grp("band", [cyl("o", [0, Y + .25, -.1], 10.55, 1.5, TR, axis="z", round=.3), cyl("i", [0, Y + .25, -.1], 9.35, 4, TR, axis="z", mode="sub"),
                        box("foot", [0, Y - 13.6, -.1], [30, 10, 4], TR, mode="sub")])
    # brim: a flaring half tube standing forward round the face
    def shell_(n, grow, c, z0, z1, r0, r1, t):
        return grp(n, [grp("turn", [lathe("o", [0, (z0 + z1)/2, 0], [[r0, (z0 - z1)/2], [(r0 + r1)/2 + .15, 0], [r1, (z1 - z0)/2]], c),
                                    lathe("i", [0, (z0 + z1)/2, 0], [[r0 - t, (z0 - z1)/2 - .3], [(r0 + r1)/2 + .15 - t, 0], [r1 - t, (z1 - z0)/2 + .3]], c, mode="sub")], rotate=[90, 0, 0])], at=[0, Y + .25, 0])
    brim = grp("brim", [shell_("sheet", 0, C, .2, 8.4, 10.3, 12.9, .65),
                        # the face edge dips toward the chin
                        box("foot", [0, Y - 13.3, 4], [30, 11, 12], C, mode="sub"),
                        box("jaw", [0, Y - 10.6, 8.6], [30, 9, 16], C, mode="sub", rotate=[-40, 0, 0])])
    edge = []
    for k in range(25):
        a = math.radians(-20 + k*(220/24))
        x, y = 12.55*math.cos(a), 12.55*math.sin(a)
        edge.append(ball(f"s{k}", r2([x, Y + .25 + y, 8.25]), [2.1, 2.1, .6], C, blend=.25))
    stitch = shell_("stitch", 0, TR, 6.3, 6.85, 12.18, 12.38, .5)
    stitch["children"].append(box("foot", [0, -13.3 + -.25, 4], [30, 11, 12], TR, mode="sub"))
    # frill at the nape
    frill = []
    for k, x in enumerate([-7.0, -5.25, -3.5, -1.75, 0, 1.75, 3.5, 5.25, 7.0]):
        z = -4.3 - 6.3*math.sqrt(max(0, 1 - (x/11.0)**2))
        yaw = round(math.degrees(math.atan2(x, -(z + 3))), 1)
        frill.append(grp(f"f{k}", [S("sphere", "leaf", [0, 0, 0], [2.5, 6.2, .9 ], C if k % 2 else C2)], at=r2([x, Y - 8.4 - (k % 2)*.25, z + .6 + (k % 2)*.55]), rotate=[24, -yaw, 0], blend=1.0))
    casing = spl("casing", [(-8.3, Y - 6.3, -5.6, .55), (-4.5, Y - 7.1, -8.8, .6), (0, Y - 7.3, -9.8, .6), (4.5, Y - 7.1, -8.8, .6), (8.3, Y - 6.3, -5.6, .55)], TR, blend=.2)
    # ribbons: from the lower brim corners down to a bow below the chin
    R = "#d2bd93"
    ties = []
    for s in (-1, 1):
        ties.append(spl(f"tie{int(s > 0)}", [(s*9.5, Y - 6.6, 1.5, .52), (s*7.2, 2.6, 4.2, .42), (s*3.4, 1.6, 6.6, .42), (0, 2.2, 7.4, .42)], R))
        ties.append(spl(f"loop{int(s > 0)}", [(0, 2.2, 7.5, .42), (s*2.2, 3.6, 8.0, .38), (s*4.2, 2.7, 8.2, .38), (s*2.6, 1.3, 8.0, .38), (0, 1.9, 7.6, .42)], R))
        ties.append(spl(f"tail{int(s > 0)}", [(0, 1.9, 7.8, .45), (s*1.5, .75, 9.2, .45), (s*2.7 + (s > 0)*.6, .45, 11.3 + (s > 0)*1.2, .5)], R))
    ties.append(ball("knot", [0, 2.1, 7.6], [1.6, 1.7, 1.5], TR))
    cloth = [crown[0], band, brim, grp("scallops", edge), stitch, grp("frill", frill + [S("sphere", "inside", [0, Y + .3, -3.8], [18.8, 18.2, 13.2], IN, mode="sub")]), casing, grp("ties", ties)]
    at = [0, round(Y*.01 + .007, 4), -.02]
    write(ROOT/"everyday/props/clothing/bonnet", "c01", "Cream cotton bonnet: a gathered puffed crown, a band, a deep flaring brim with a scalloped edge, a frill at the nape and two ribbons tied in a bow.",
          tags("bonnet", ["baby bonnet", "sun bonnet", "hat", "cap"], {"Cloth": "cotton"}, setting=("home",),
               sockets={"worn": {"fits": "head", "at": at, "size": .178}}),
          [cm("Cloth", [grp("lift", cloth, at=[0, .7, 0])], .9)])


ALL = {f.__name__: f for f in [fruitcake, fudge, ginger, gumdrops, peas, pecans, peppermint, pepperoni, pistachios, sprouts, sugar_cubes, taffy, bonnet]}
for n in (sys.argv[1:] or ALL):
    ALL[n]()
