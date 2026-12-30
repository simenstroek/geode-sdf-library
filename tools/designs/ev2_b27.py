"""EV2 b27: twenty foods. Designed in centimetres inside a group of size .01.
Usage: python tools/designs/ev2_b27.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); 
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond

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



def tube(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r2(a), "to": r2(b), "radius": round(r, 3), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def yawed(n, at, yaw, kids, **k): return grp(n, kids, at=at, rotate=[0, yaw, 0], **k)
def turned(n, kids, rot, at=(0, 0, 0), **k): return grp(n, kids, at=at, rotate=list(rot), **k)
def clip(n, spots, skin, **k):
    """Coloured area: `skin` (inflated copies of the body) where the `spots` pass through it."""
    return grp(n, [grp("spots", spots), grp("skin", skin, mode="intersect")], **k)
def emit(tid, about, is_, aka, mats, layers, **k):
    write(FOOD / tid, "c01", about, tags(is_, aka, mats, **k), layers)


# ------------------------------------------------------------------ spring rolls
def spring_rolls():
    G, G2, G3, IN, FILL = "#eda23a", "#f8bc58", "#dc8a26", "#b06a20", "#ffe29a"
    rnd = random.Random(1)
    def roll(n, at, yaw, seed, pitch=0):
        L_, R = 12.6, 2.15
        body = [tube("tube", [-L_/2, 0, 0], [L_/2, 0, 0], R, G, round=.3),
                ball("swell_a", [-2.4, .15, .1], [6.5, 2*R+.15, 2*R], G, blend=.5),
                ball("swell_b", [2.8, -.05, -.1], [6, 2*R, 2*R+.2], G, blend=.5)]
        kids = [grp("body", body)]
        # the outer flap of the wrapper: a lighter skin whose edge runs aslant
        kids.append(clip("flap", [turned("cut", [box("half", [0, 0, 0], [6.4, 7, 7], G2)], [0, 32 if seed % 2 else -28, 12], at=[.5*(-1)**seed, 1.4, 0])],
                         [tube("skin", [-5.9, 0, 0], [5.9, 0, 0], R+.11, G2, round=.3)]))
        kids.append(clip("toast", [ball("t1", [-3.6, 1.9, .9], [2.2, 1.0, 1.3], G3), ball("t2", [3.9, .6, -2], [2.4, 1.4, 1.2], G3)],
                         [tube("skin", [-5.9, 0, 0], [5.9, 0, 0], R+.15, G3, round=.3)]))
        for s in (-1, 1):
            e = s*L_/2
            kids.append(grp(f"end{s}", [tube("dark", [e - s*.3, 0, 0], [e + s*.08, 0, 0], 1.72, IN, round=.3),
                                       tube("core", [e - s*.3, .1, .1], [e + s*.22, .1, .1], 1.3, FILL, round=.35),
                                       grp("curl", [tube("o", [e, -.05, .2], [e + s*.34, -.05, .2], .82, G3), tube("i", [e-s, .12, .05], [e + s, .12, .05], .55, G3, mode="sub")]),
                                       ball("bit1", [e + s*.14, .5, -.5], [.4, .6, .7], "#c8641e"), ball("bit2", [e + s*.14, -.65, -.25], [.4, .5, .8], "#8a9a3a"),
                                       ball("bit3", [e + s*.14, .25, .7], [.4, .55, .55], "#f4dc9a")]))
        return turned(n, [turned("tilt", kids, [0, 0, pitch])], [0, yaw, 0], at=at)
    y0 = .5 + 2.05
    d = (math.sin(math.radians(78)), math.cos(math.radians(78)))  # perpendicular to the rolls
    rolls = [roll("left", [-d[0]*2.35 - .5, y0, -d[1]*2.35], 78, 0), roll("right", [d[0]*2.35, y0, d[1]*2.35 - .3], 80, 1),
             roll("top", [.1, y0 + 3.55, -.4], 73, 3, 2)]
    emit("spring_rolls", "Three golden fried spring rolls stacked on a round stoneware plate; cut ends show the curled wrapper and the filling.",
         "spring_rolls", ["spring roll", "egg rolls", "egg roll"], {"Ceramic": "stoneware", "Food": "food"},
         [cm("Ceramic", plate(11, "#ece5d6", "#b98c5a"), .35), cm("Food", rolls, .6)])


# ------------------------------------------------------------------ taco
def taco():
    SH, SH2, SPOT = "#ffd25a", "#ffe07a", "#e09a30"
    rnd = random.Random(7)
    def walls(c, t, grow=0):
        out = [grp("bottom", [cyl("o", [0, 3.1, 0], 3.05 + grow, 22, c, axis="x"), cyl("i", [0, 3.1, 0], 3.05 - t, 23, c, axis="x", mode="sub"),
                              box("above", [0, 8.1, 0], [23, 10, 10], c, mode="sub")])]
        for s in (1, -1):
            out.append(box(f"wall{s}", [0, 6.55, s*(3.05 - t/2 + .6)], [22, 7.1, t + grow*2], c, rotate=[s*10, 0, 0]))
        return out
    def half_disc(c, r): return cyl("outline", [0, .1, 0], r, 14, c, axis="z", mode="intersect")
    shell = [grp("u", walls(SH, .55)), half_disc(SH2, 9.3)]
    specks = []
    for s in (1, -1):
        for i, (x, y, d) in enumerate([(-6, 3.6, .55), (-3.6, 6.4, .4), (-1.2, 3.1, .35), (.8, 7.2, .5), (2.6, 4.4, .6), (4.7, 5.9, .4), (6.5, 2.7, .45), (-4.8, 2.0, .3), (1.6, 1.9, .3)]):
            x, y = x*s, y + .2*((i*s) % 3)
            z = s*(3.05 + max(y - 3.1, 0)*.176) if y > 3.1 else s*math.sqrt(max(3.05**2 - (3.1 - y)**2, .5))
            specks.append(ball(f"speck{s}{i}", [x, y, z], [d*1.4, d, d], SPOT))
    shell_l = [grp("shell", shell), clip("specks", specks, [grp("u", walls(SPOT, .65, .06)), half_disc(SPOT, 9.25)])]
    meat = [box("bed", [0, 3.4, 0], [13, 3.4, 3.6], "#6e3a1c", round=.8)]
    for i in range(30):
        x = rnd.uniform(1.0, 7.6) if i < 20 else rnd.uniform(-7, 1)
        top = math.sqrt(max(81 - x*x, 1))
        y = min(rnd.uniform(2.6, 5.4), top - 1.6)
        meat.append(ball(f"crumb{i}", [x, y, rnd.uniform(-1.7, 1.7)], [rnd.uniform(1.0, 1.7), rnd.uniform(.9, 1.4), rnd.uniform(1.0, 1.7)],
                         rnd.choice(["#7a4020", "#8b4c25", "#683416"]), blend=.12))
    veg, cheese = [], []
    G = ["#9cc83c", "#b8d858", "#86b42c", "#cbe27c"]
    veg.append(box("leaf_bed", [-.5, 5.6, 0], [12, 3.0, 3.4], "#9cc83c", round=.9))
    for i in range(30):
        x = -7 + 13.6*i/29 + rnd.uniform(-.5, .5); top = math.sqrt(max(83 - x*x, 4))
        y = top - rnd.uniform(-.1, 1.8) if x < 3.5 else min(top - .5, rnd.uniform(5.6, 7.8))
        z = rnd.uniform(-2.1, 2.1)
        veg.append(turned(f"lettuce{i}", [ball("frill", [0, 0, 0], [rnd.uniform(2.2, 3.4), .55, rnd.uniform(1.4, 2.0)], G[i % 4]),
                                          ball("curl", [.8, .3, .3], [1.3, .6, 1.3], G[(i+1) % 4], blend=.25)],
                          [rnd.uniform(-35, 35), rnd.uniform(-60, 60), rnd.uniform(-35, 35)], at=[x, y, z]))
    for i, (x, y, z, a) in enumerate([(4.6, 7.0, .8, 20), (.8, 8.6, -.4, 40), (-3.0, 8.2, .6, 10), (5.8, 5.6, -.8, 55), (-6.0, 5.8, .3, 30), (2.6, 7.6, 1.4, 70)]):
        veg.append(box(f"tomato{i}", [x, y, z], [1.7, 1.45, 1.6], "#d8301c" if i % 2 else "#e2452a", round=.35, rotate=[a*.4, a, a*.3]))
    for i in range(30):
        x = rnd.uniform(-6.5, 6); top = math.sqrt(max(83 - x*x, 4)); y = top - rnd.uniform(-.7, .8); z = rnd.uniform(-1.9, 2.1)
        dx, dy, dz = rnd.uniform(-1.4, 1.4), rnd.uniform(-.7, .7), rnd.uniform(-1.1, 1.1)
        cheese.append(tube(f"shred{i}", [x-dx, y-dy, z-dz], [x+dx, y+dy, z+dz], .19, rnd.choice(["#fbe9a0", "#f6d870", "#fdf0bc"]), round=.6))
    wrap = lambda kids: [yawed("taco", [0, 0, 0], -28, kids)]
    emit("taco", "Crisp corn taco shell standing on its fold, filled with browned ground meat, frilly lettuce, tomato dice and cheese shreds.",
         "taco", ["tacos", "beef taco", "mexican taco"], {"Bread": "bread", "Meat": "beef", "Vegetable": "vegetable", "Cheese": "cheese"},
         [cm("Bread", wrap(shell_l), .75), cm("Meat", wrap(meat), .7), cm("Vegetable", wrap(veg), .6), cm("Cheese", wrap(cheese), .5)])


# ------------------------------------------------------------------ tamale
def tamale():
    H, H2, H3, LINE, MASA, MASA2, TIE = "#ffdc8c", "#ffeaae", "#f2c870", "#d2a250", "#f6b830", "#ffd454", "#b4824a"
    rnd = random.Random(4)
    def body(c, g=0, x0=-8.0, x1=8.0):
        l, m = x1 - x0, (x0 + x1)/2
        return [S("cylinder", "oval", [m, 0, 0], [3.9 + g, l, 5.6 + g], c, axis="x", round=.18),
                box("flat", [m, -.5, 0], [l - .3, 2.7 + g, 4.3 + g], c, round=.45, blend=.6)]
    def grooves(seed):
        out = []
        for i, (ang, sk) in enumerate([(-58, 3), (-30, -4), (-4, 5), (24, -2), (50, 4), (125, -3), (-118, 3)]):
            a = math.radians(ang + seed*7)
            out.append(turned(f"g{i}", [box("g", [0, 2.3, 0], [18, 1.6, .13], LINE)], [ang + seed*7, sk, 0]) | {"mode": "seam", "blend": .14})
        return out
    def bundle(n, at, yaw, seed, opened):
        x0 = -7.4 if opened else -8.0
        kids = [grp("husk", [grp("body", body(H, 0, x0, 8.0))] + grooves(seed))]
        kids.append(clip("flap", [turned("c", [box("half", [0, 0, 0], [8, 8, 12], H2)], [0, -38 if seed else 34, 0], at=[2.6, 1.6, 0])], body(H2, .22, x0 + .2, 7.6)))
        kids.append(grp("tail", [turned("t", [ball("fold", [0, 0, 0], [3.6, 1.0, 5.0], H3)], [0, 0, -12], at=[7.9, -.4, 0])]))
        if opened:
            kids.append(grp("mouth", [S("cylinder", "out", [x0 + .2, .05, 0], [4.25, .8, 5.95], H2, axis="x", round=.25),
                                      S("cylinder", "hole", [x0, .15, 0], [3.3, 1.6, 4.9], "#c99a4c", axis="x", mode="sub")]))
        else:
            kids.append(clip("band", [box("s1", [-.3, 0, 0], [.5, 9, 9], TIE, rotate=[0, 9, 0]), box("s2", [.45, 0, 0], [.34, 9, 9], TIE, rotate=[0, -7, 4])], body(TIE, .5)))
            kids.append(grp("knot", [ball("knot", [.05, 2.25, .2], [1.0, .75, 1.0], TIE),
                                     spl("end1", [(0, 2.3, .2, .2), (-1.1, 3.0, .8, .18), (-1.9, 2.3, 1.9, .14)], TIE),
                                     spl("end2", [(0, 2.3, .2, .2), (1.0, 3.1, -.2, .18), (1.9, 2.5, .7, .14)], TIE),
                                     spl("end3", [(0, 2.3, .2, .2), (.3, 2.7, 1.7, .17), (.9, 1.7, 3.0, .13)], TIE)]))
        return yawed(n, at, yaw, kids)
    husk = [bundle("back", [-3.2, 2.1, -.9], 74, 0, False), bundle("front", [3.0, 2.1, 1.0], 80, 1, True)]
    masa = [tube("core", [-7.6, .05, 0], [-4, .05, 0], 1.6, MASA, round=.3)]
    for i in range(20):
        a, r = i*2.4, math.sqrt(i/20)
        masa.append(ball(f"m{i}", [-7.55 - rnd.uniform(0, .45), .1 + r*1.3*math.sin(a), r*2.0*math.cos(a)], rnd.uniform(.75, 1.15), rnd.choice([MASA, MASA2, "#d8941e"]), blend=.15))
    for i in range(6):
        z = -1.7 + i*.68 + rnd.uniform(-.15, .15)
        husk_f = tube(f"fray{i}", [-7.0, -1.65, z], [-7.9 - rnd.uniform(0, .9), -1.85, z*1.2 + rnd.uniform(-.4, .4)], .2, H2, round=.5)
        husk[1]["children"].append(husk_f)
    emit("tamale", "Two tamales in pale corn husks: one tied with a husk string, one open at the end showing the crumbly yellow masa.",
         "tamale", ["tamales", "tamal", "corn husk tamale"], {"Husk": "corn_husk", "Dough": "dough"},
         [cm("Husk", husk, .75, k=.95), cm("Dough", [yawed("front", [3.0, 2.1, 1.0], 80, masa)], .8, k=.95)])


# ------------------------------------------------------------------ apricot
def apricot():
    O, BL, FL, FL2, SKIN = "#ffaa34", "#fa8420", "#ffc23c", "#f8981c", "#ff9c28"
    def whole(c, g=0):
        return [ball("l", [-.28, 0, 0], [4.5 + g, 4.75 + g, 4.6 + g], c), ball("r", [.34, -.04, -.05], [4.4 + g, 4.6 + g, 4.5 + g], c, blend=.14)]
    w = [grp("fruit", [grp("body", whole(O)), clip("blush", [ball("b1", [-1.9, .9, .9], [2.8, 3.0, 3.0], BL), ball("b2", [-1.4, 1.6, -.6], [2.6, 2.2, 2.6], BL, blend=.8)], whole(BL, .05)),
                        cyl("dimple", [0, 2.6, 0], .55, .8, O, mode="sub", round=.9)], at=[-2.15, 2.35, -.4], rotate=[6, 8, -5])]
    R = 2.45
    def cap(c, r): return [ball("round", [0, 0, 0], [2*r, 2*r*1.04, 2*r*.9], c), box("away", [0, 0, 5], [12, 12, 10], c, mode="sub")]
    half = [grp("skin", cap(SKIN, R)),
            grp("flesh", [S("cylinder", "face", [0, 0, -.02], [4.55, .16, 4.75], FL, axis="z")]),
            grp("halo", [S("cylinder", "o", [0, -.1, .02], [2.7, .2, 3.4], FL2, axis="z")]),
            ball("hollow", [0, -.1, .1], [2.05, 2.7, 1.3], FL2, mode="sub"),
            grp("lip", [S("cylinder", "o", [0, 0, .0], [4.93, .24, 5.13], SKIN, axis="z"), S("cylinder", "i", [0, 0, 0], [4.55, 1, 4.75], SKIN, axis="z", mode="sub")])]
    pit = [ball("stone", [0, -.1, -.05], [1.8, 2.35, 1.25], "#8a4c22"), box("r1", [.0, -.1, .6], [.07, 2.4, .5], "#5c2e12", mode="seam") | {"blend": .1},
           turned("r2", [box("r", [0, 0, 0], [.07, 2.6, .5], "#5c2e12")], [0, 0, 24], at=[-.4, -.1, .55]) | {"mode": "seam", "blend": .08},
           turned("r3", [box("r", [0, 0, 0], [.07, 2.6, .5], "#5c2e12")], [0, 0, -24], at=[.4, -.1, .55]) | {"mode": "seam", "blend": .08}]
    place = lambda kids: turned("half", kids, [0, -18, 0], at=[2.3, 2.18, 1.1])
    tilt = lambda kids: turned("tip", kids, [-30, 0, 8])
    fruit = w + [place([tilt(half)])]
    stone = [place([tilt(pit)])]
    leaf = [turned("leaf", [turned("flat", [almond("blade", [0, 0, 0], 1.15, 2.0, .24, "#5e9a2c")], [90, 0, 0]),
                            tube("rib", [0, .12, -2.0], [0, .12, 1.5], .08, "#a8c860"),
                            *[tube(f"v{s}{i}", [0, .11, z], [s*.75, .11, z + .65], .06, "#8cb848") for s in (-1, 1) for i, z in enumerate((-1.1, -.2, .7))]],
                   [-18, 62, 32], at=[-.25, 5.68, .42]),
            spl("stalk", [(-2.25, 4.3, -.4, .2), (-2.15, 4.9, -.4, .18), (-1.75, 5.15, -.4, .15)], "#6e4a22")]
    emit("apricot", "A whole velvety apricot with its crease and a leaf, beside a cut half showing the deep orange flesh and the brown pit.",
         "apricot", ["apricots", "fresh apricot"], {"Fruit": "fruit", "Fruit_pit": "fruit", "Leaf": "leaf"},
         [cm("Fruit", fruit, .55, k=.97), cm("Fruit_pit", stone, .7, k=.97), cm("Leaf", leaf, .6, k=.97)])


# ------------------------------------------------------------------ artichoke
def artichoke():
    G = ["#a2c466", "#92b456", "#b0d076"]
    TIP, STEM = "#e2e494", "#aac45e"
    def scale(n, yaw, y, R, w, h, tilt, c):
        a, b = w/2, h/2
        sh = [almond("outline", [0, 0, 0], a, b, 3, c),
              ball("cup", [0, .1, -.35], [w*1.2, h*1.55, 1.7], c, mode="intersect"),
              ball("hollow", [0, .1, -1.55], [w*1.0, h*1.15, 2.3], c, mode="sub"),
              grp("pale", [almond("o", [0, 0, 0], a, b, 3, "#c6dc86"), ball("cup2", [0, .1, -.35], [w*1.22, h*1.57, 1.74], "#c6dc86", mode="intersect"), ball("hollow2", [0, .1, -1.55], [w*1.0, h*1.15, 2.26], "#c6dc86", mode="sub"), ball("top", [0, b*1.05, 0], [w*1.3, h*.55, 4], "#c6dc86", mode="intersect")]),
              tube("rib", [0, -b*.6, .42], [0, b*.68, .3], .13, "#a9c06e", round=.5)]
        return yawed(n, [0, 0, 0], yaw, [turned("s", sh, [tilt + 9, 0, 0], at=[0, y, R + .12])])
    rows = [(5.3, 2.55, 2.9, 2.9, 34, 7, 0), (6.4, 3.25, 3.4, 3.7, 17, 8, 22), (7.9, 3.4, 3.5, 4.1, 3, 8, 0),
            (9.35, 3.05, 3.2, 4.0, -12, 8, 22), (10.55, 2.35, 2.8, 3.6, -22, 7, 0), (11.45, 1.45, 2.0, 2.9, -22, 6, 30), (12.0, .65, 1.3, 2.2, -12, 4, 0)]
    body = [ball("heart", [0, 7.9, 0], [6.0, 8.0, 6.0], G[1]), ball("crown", [0, 11.3, 0], [2.4, 3.2, 2.4], TIP)]
    for r, (y, R, w, h, tilt, n, off) in enumerate(rows):
        body += [scale(f"s{r}_{i}", off + 360*i/n + (3 if i % 2 else -3), y + (.12 if i % 2 else -.08), R, w, h, tilt, G[(r + (i % 3 == 0)) % 3]) for i in range(n)]
    stem = [lathe("stalk", [0, 2.6, 0], [[1.0, -2.6], [1.2, -2.3], [1.08, -.6], [1.25, .8], [2.0, 1.8], [2.6, 2.7]], STEM),
            *[box(f"groove{i}", [0, 1.6, 1.25], [.16, 3.0, .35], "#7c9040", mode="seam") | {"blend": .14} for i in (0,)],
            grp("ridges", [tube("r", [0, .1, 1.02], [0, 3.4, 1.15], .16, "#b4c470", round=.4)], repeat=rad(9, 0, "y")),
            *[scale(f"bract{i}", a, y, R, 2.0, 2.4, 40, G[0]) for i, (a, y, R) in enumerate([(20, 3.7, 1.55), (150, 3.3, 1.45), (265, 3.9, 1.65)])]]
    emit("artichoke", "Globe artichoke standing on its cut stalk: rows of thick pointed scales with pale tips closing into a crown.",
         "artichoke", ["globe artichoke", "artichokes"], {"Vegetable": "vegetable"}, [cm("Vegetable", [grp("head", body), grp("stem", stem)], .65)])


ALL = {}
def main():
    ALL.update({n: f for n, f in globals().items() if n in TYPES})
    for n in sys.argv[1:] or TYPES: ALL[n]()
TYPES = "spring_rolls taco tamale apricot artichoke beet brussels_sprouts cabbage candy_cane cashews dates dragon_fruit easter_egg eclair flan green_beans hazelnuts leek macarons papaya".split()
if __name__ == "__main__":
    main()
