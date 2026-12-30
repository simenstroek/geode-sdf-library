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
    shell = [grp("u", walls(SH, .55)), half_disc(SH2, 9.3),
             grp("trim", [box("front", [0, 9, 6.2], [23, 16, 11], SH2), cyl("keep", [0, -.3, 6], 8.7, 14, SH2, axis="z", mode="sub")], mode="sub")]
    specks = []
    for s in (1, -1):
        for i, (x, y, d) in enumerate([(-6, 3.6, .55), (-3.6, 6.4, .4), (-1.2, 3.1, .35), (.8, 7.2, .5), (2.6, 4.4, .6), (4.7, 5.9, .4), (6.5, 2.7, .45), (-4.8, 2.0, .3), (1.6, 1.9, .3)]):
            x, y = x*s, y + .2*((i*s) % 3)
            z = s*(3.05 + max(y - 3.1, 0)*.176) if y > 3.1 else s*math.sqrt(max(3.05**2 - (3.1 - y)**2, .5))
            specks.append(ball(f"speck{s}{i}", [x, y, z], [d*1.4, d, d], SPOT))
    shell_l = [grp("shell", shell), clip("specks", specks, [grp("u", walls(SPOT, .65, .06)), half_disc(SPOT, 9.25), grp("trim", [box("front", [0, 9, 6.2], [23, 16, 11], SPOT), cyl("keep", [0, -.3, 6], 8.65, 14, SPOT, axis="z", mode="sub")], mode="sub")])]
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
    leaf = [turned("leaf", [almond("blade", [0, 0, 0], 1.15, 1.9, .24, "#62a22e"),
                            tube("rib", [0, -1.9, .12], [0, 1.4, .12], .09, "#a8c860"),
                            *[tube(f"v{s}{i}", [0, z, .11], [s*.75, z + .65, .11], .06, "#8cb848") for s in (-1, 1) for i, z in enumerate((-1.1, -.2, .6))]],
                   [-30, 0, -68], at=[-.15, 5.65, -.4]),
            spl("stalk", [(-2.25, 4.3, -.4, .2), (-2.15, 4.9, -.4, .18), (-1.75, 5.15, -.4, .15)], "#6e4a22")]
    emit("apricot", "A whole velvety apricot with its crease and a leaf, beside a cut half showing the deep orange flesh and the brown pit.",
         "apricot", ["apricots", "fresh apricot"], {"Fruit": "fruit", "Fruit_pit": "fruit", "Leaf": "leaf"},
         [cm("Fruit", fruit, .55, k=.97), cm("Fruit_pit", stone, .7, k=.97), cm("Leaf", leaf, .6, k=.97)])


# ------------------------------------------------------------------ artichoke
def artichoke():
    G = ["#a2c466", "#92b456", "#b0d076"]
    TIP, STEM = "#e2e494", "#aac45e"
    def scale(n, yaw, y, R, w, h, tilt, c):
        a, b = w*.52, h*.8
        low = -h*.22
        sh = [almond("outline", [0, low, 0], a, b, 3, c),
              ball("cup", [0, .1, -.35], [w*1.2, h*1.55, 1.7], c, mode="intersect"),
              ball("hollow", [0, .1, -1.55], [w*1.0, h*1.15, 2.3], c, mode="sub"),
              grp("pale", [almond("o", [0, low, 0], a, b, 3, "#c6dc86"), ball("cup2", [0, .1, -.35], [w*1.22, h*1.57, 1.74], "#c6dc86", mode="intersect"), ball("hollow2", [0, .1, -1.55], [w*1.0, h*1.15, 2.26], "#c6dc86", mode="sub"), ball("top", [0, low + b, 0], [w*1.3, h*.6, 4], "#c6dc86", mode="intersect")]),
              tube("rib", [0, -h*.3, .42], [0, h*.4, .3], .13, "#a9c06e", round=.5)]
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


# ------------------------------------------------------------------ beet
def beet():
    B, B2, B3, ST, LG, LG2, VN = "#8e1f4e", "#a12c5a", "#a87a50", "#c22c60", "#5f9a32", "#72ac3a", "#b83466"
    bulb = [grp("body", [ball("bulb", [0, 4.8, 0], [9.6, 9.4, 9.2], B), ball("shoulder", [1.8, 5.6, 0], [6.6, 6.8, 6.8], B, blend=1.2),
                         ball("nose", [-3.6, 3.6, .3], [4.6, 4.4, 4.4], B, blend=1.4)]),
            clip("crown", [ball("c", [5.2, 7.6, 0], [4.6, 5.0, 8], B3)], [ball("bulb", [0, 4.8, 0], [9.7, 9.5, 9.3], B3), ball("shoulder", [1.8, 5.6, 0], [6.7, 6.9, 6.9], B3, blend=1.2)]),
            clip("blush", [ball("s1", [-2, 7, 3.6], [5, 4, 4], B2), ball("s2", [-1, 7.4, -3.4], [4, 3.6, 4], B2)], [ball("bulb", [0, 4.8, 0], [9.68, 9.48, 9.28], B2)]),
            spl("root", [(-4.6, 3.2, .3, 1.15), (-7.6, 1.2, 1.0, .5), (-10.8, .55, 2.6, .3), (-13.6, .5, 1.6, .2)], B)]
    stalks, leaves = [], []
    def blade(n, base, rz, rx, length, w, c, seed):
        rnd = random.Random(seed)
        body = [ball("main", [0, length*.55, 0], [w, length*.95, .55], c)]
        for i in range(10):
            t = .18 + .8*(i//2)/4; sx = 1 if i % 2 else -1
            x = sx*w*.5*math.sin(math.pi*min(.93, t*.9 + .05))*.82
            body.append(ball(f"lobe{i}", [x, length*t, rnd.uniform(-.2, .2)], [w*.34, length*.26, .5], c, blend=.25))
        rib = [tube("mid", [0, -.4, 0], [0, length*.85, 0], .27, VN, round=.5)]
        for s_ in (-1, 1):
            for i, t in enumerate((.3, .5, .68)):
                rib.append(tube(f"v{s_}{i}", [0, length*t, 0], [s_*w*.33, length*(t + .15), 0], .13, VN, round=.5))
        leaves.append(turned(n, [grp("blade", body), grp("veins", rib, at=[0, 0, .24]), grp("veins_back", rib, at=[0, 0, -.24])], [rx, 0, rz], at=base))
    spec = [  # leaf base, rz, rx, length, width
        ((6.6, 12.4, -1.0), 18, -8, 10.5, 7.6), ((9.0, 11.6, -2.2), -12, -18, 11.5, 8.0), ((11.0, 9.6, -.4), -40, -10, 11.8, 8.2),
        ((11.2, 6.0, 1.4), -82, -34, 11.0, 6.8), ((7.4, 10.6, 1.2), -8, 6, 6.8, 5.0)]
    for i, (base, rz, rx, ln, w) in enumerate(spec):
        blade(f"leaf{i}", list(base), rz, rx, ln, w, LG2 if i % 2 else LG, i)
        x, y, z = base
        a = math.radians(rz)
        stalks.append(spl(f"stalk{i}", [(3.6, 7.6, (i - 2)*.4, .65), (3.9 + (x - 3.6)*.5, 7.6 + (y - 7.6)*.72, z*.5 + (i - 2)*.2, .45), (x - .6*math.sin(a), y + .6*math.cos(a), z, .34)], ST))
    place = lambda kids: [yawed("beet", [0, 0, 0], 34, kids)]
    emit("beet", "Round purple-red beetroot with a curling taproot, crimson stalks and wavy green leaves veined in red.",
         "beet", ["beetroot", "red beet"], {"Vegetable": "vegetable", "Leaf": "leaf"},
         [cm("Vegetable", place(bulb + stalks), .55), cm("Leaf", place(leaves), .7)])


# ------------------------------------------------------------------ brussels sprouts
def brussels_sprouts():
    rnd = random.Random(5)
    CORE, L1, L2, L3, STEM, VEIN = "#b4dc56", "#84b834", "#98c840", "#6ea22c", "#f0edb4", "#d2ea8c"
    out = []
    def sprout(i, at, d, rot):
        r = d/2
        def shell(c, g): return S("sphere", "cap", [0, 0, 0], [d*(.94 + g), d*(1.1 + g), d*(.94 + g)], c)
        kids = [shell(CORE, 0)]
        a0 = rnd.uniform(0, 360)
        for j, (a, c, g, lift) in enumerate([(0, L1, .06, .2), (130, L2, .1, .05), (250, L3, .08, .15), (65, L2, .025, .65)]):
            aa = math.radians(a0 + a); dx, dz = math.cos(aa), math.sin(aa)
            at_ = [dx*r*.95, r*(lift - .25), dz*r*.95]
            edge = lambda c_: ball("edge", r2(at_), [d*1.12, d*1.34, d*1.12], c_, mode="intersect")
            kids.append(grp(f"leaf{j}", [shell(c, g), edge(c)]))
            if j < 3:   # pale rib and side veins up the middle of each outer leaf
                yaw = math.degrees(math.atan2(dx, dz))
                veins = [turned("v", [box("mid", [0, -r*.35, r], [.17, d*.95, d], VEIN),
                                      box("s1", [r*.25, -r*.2, r], [.11, d*.5, d], VEIN, rotate=[0, 0, -38]),
                                      box("s2", [-r*.25, -r*.05, r], [.11, d*.5, d], VEIN, rotate=[0, 0, 38])], [0, yaw, 0])]
                kids.append(grp(f"vein{j}", [grp("on", [shell(VEIN, g + .025), edge(VEIN)]), grp("lines", veins, mode="intersect")]))
        kids.append(cyl("stalk", [0, -r*1.06, 0], r*.42, r*.3, STEM, round=.3))
        out.append(grp(f"sprout{i}", kids, at=at, rotate=rot))
    # front three lie with the cut stalk outward, the back ones lean on them
    sprout(0, [-3.9, 2.0, 1.0], 4.0, [68, -55, 0])
    sprout(1, [.5, 2.05, 2.5], 4.1, [72, 30, 0])
    sprout(2, [4.3, 2.0, .3], 3.9, [70, 68, 0])
    sprout(3, [-2.5, 2.1, -2.6], 3.9, [12, 40, 18])
    sprout(4, [1.9, 2.1, -2.3], 3.9, [-18, 200, -14])
    sprout(5, [-.5, 5.0, .1], 4.0, [62, -40, 0])
    emit("brussels_sprouts", "A small pile of firm brussels sprouts, tight overlapping leaves with pale veins and cream cut stalks.",
         "brussels_sprouts", ["brussel sprouts", "brussels sprout", "brussel sprout"], {"Vegetable": "vegetable"},
         [cm("Vegetable", out, .6)])


# ------------------------------------------------------------------ cabbage
def cabbage():
    HEAD, W1, W2, VEIN, D1, D2, DV = "#b2d870", "#c4e484", "#9ecb5c", "#e2f2b4", "#4e8a48", "#62a052", "#a6d088"
    C = [0, 9.6, 0]
    def ballc(c, g, n="b"): return ball(n, C, [16.4 + g, 16.0 + g, 16.4 + g], c)
    def cap(n, c, g, a, lift, mc=None):
        aa = math.radians(a); at_ = [math.sin(aa)*7.6, 9.6 + lift, math.cos(aa)*7.6]
        return grp(n, [ballc(c, g), ball("edge", r2(at_), [17.5, 18.5, 17.5], mc or c, mode="intersect")])
    def fan(a, y0, c):
        """Vein boxes spreading upward from low on the side that faces azimuth a."""
        return turned("fan", [box("mid", [0, 2, 8], [.3, 15, 9], c),
                              *[box(f"s{s_}{i}", [s_*(1.9 + .25*i), y0 - 9.6 + 1.6*i + 1.0, 8], [.2, 4.8, 9], c, rotate=[0, 0, -s_*48]) for s_ in (-1, 1) for i in range(4)]], [0, a, 0], at=C)
    head = [ballc(HEAD, 0, "core"), cap("wrap1", W1, .5, 25, 1.0), cap("wrap2", W2, .85, -105, -1.4), cap("wrap3", W2, .7, 150, -.6)]
    for i, (a, g, lift) in enumerate([(25, .5, 1.0), (-105, .85, -1.4), (150, .7, -.6)]):
        aa = math.radians(a); at_ = [math.sin(aa)*7.6, 9.6 + lift, math.cos(aa)*7.6]
        head.append(grp(f"veins{i}", [grp("on", [ballc(VEIN, g + .18), ball("edge", r2(at_), [17.5, 18.5, 17.5], VEIN, mode="intersect")]),
                                      grp("lines", [fan(a + 8, 3.5, VEIN)], mode="intersect")]))
    outer = []
    for i, (a, top, wide, col) in enumerate([(8, 8.5, 15, D2), (-68, 11.5, 15, D1), (74, 11.0, 15, D1), (-138, 16.0, 15, D2), (142, 15.0, 15, D1), (182, 17.6, 14, D1)]):
        aa = math.radians(a); ux, uz = math.sin(aa), math.cos(aa)
        cx, cz = ux*1.0, uz*1.0; R = 9.7 + (i % 3)*.2
        def shell(c, g=0):
            return [ball("o", [cx, 10.1, cz], [2*R + g, 20.0 + g, 2*R + g], c), ball("i", [cx - ux*.25, 10.4, cz - uz*.25], [2*R - 1.3 - g, 18.6 - g, 2*R - 1.3 - g], c, mode="sub")]
        side = lambda s_, y, d: ball("m", r2([ux*9 - uz*s_, y, uz*9 + ux*s_]), [d, d*1.05, d], col)
        h = (top - 0)/2
        mask = [ball("m0", r2([ux*9, h - .6, uz*9]), [wide, top + 1.6, wide], col), side(3.4, top - 4.4, 7.0), side(-3.4, top - 4.6, 7.4), side(0, top - 2.6, 5.6)]
        leaf = [grp("shell", shell(col)), grp("mask", mask, mode="intersect")]
        veins = grp("veins", [grp("on", shell(DV, .16)), grp("mask", [{**m, "color": DV} for m in mask], mode="intersect"),
                              grp("lines", [fan(a, 2.5, DV) | {"at": [cx, 9.6, cz], "size": 1.2}], mode="intersect")])
        outer.append(grp(f"outer{i}", [grp("leaf", leaf), veins]))
    emit("cabbage", "Tight pale green cabbage head with overlapping veined leaves, sitting in a ruff of dark outer leaves.",
         "cabbage", ["green cabbage", "cabbage head"], {"Vegetable": "vegetable"},
         [cm("Vegetable", [grp("head", head), grp("outer", outer)], .6)])


# ------------------------------------------------------------------ candy cane
def candy_cane():
    W, RED = "#fbf6ee", "#dc1f2c"
    R, H = .82, 2.7
    def tube_(c, g=0):
        arc = [(3.6, 0, 0)] + [(3.6 + H*math.sin(math.radians(a)), 0, -H + H*math.cos(math.radians(a))) for a in (30, 65, 100, 135, 170)] + [(2.3, 0, -2*H + .02)]
        return [tube("shaft", [-9.2, 0, 0], [3.7, 0, 0], R + g, c, round=.35), spl("hook", [(x, y, z, R + g) for x, y, z in arc], c)]
    bars = []
    for i in range(8):
        x = -8.4 + i*1.6
        bars += [turned(f"a{i}", [box("b", [0, 0, 0], [.66, 3.2, 3.2], RED)], [0, 40, 30], at=[x, 0, 0]), turned(f"t{i}", [box("b", [0, 0, 0], [.2, 3.2, 3.2], RED)], [0, 40, 30], at=[x + .8, 0, 0])]
    for i, a in enumerate(range(16, 180, 34)):
        for w, off, n in ((.66, 0, "a"), (.2, 17, "t")):
            t = math.radians(a + off)
            bars.append(turned(f"h{n}{i}", [turned("tl", [box("b", [0, 0, 0], [w, 3.0, 2.7], RED)], [28, 28, 0])], [0, math.degrees(t), 0], at=r2([3.6 + H*math.sin(t), 0, -H + H*math.cos(t)])))
    bars.append(turned("end", [box("b", [0, 0, 0], [.6, 3.2, 2.4], RED)], [0, -30, 30], at=[2.8, 0, -2*H]))
    cane = [grp("body", tube_(W)), grp("stripes", [grp("bars", bars), grp("skin", tube_(RED, .05), mode="intersect")])]
    emit("candy_cane", "Red and white striped candy cane lying flat, broad and thin twisted stripes round the whole stick.",
         "candy_cane", ["candy canes", "christmas candy", "peppermint stick"], {"Sugar": "sugar"},
         [cm("Sugar", [yawed("cane", [-1.0, R + .06, 0], 62, cane)], .25)])


# ------------------------------------------------------------------ cashews
def cashews():
    rnd = random.Random(8)
    COL = ["#f0bc6a", "#e6ac58", "#f8ca7c", "#dc9e4c"]
    nuts = []
    def nut(i, x, y, z, yaw, pitch=0, roll=0):
        c = COL[i % 4]
        k = [spl("kidney", [(-1.15, 0, -.45, .48), (-.62, 0, .35, .7), (.48, 0, .42, .72), (1.12, 0, -.28, .55)], c)]
        nuts.append(turned(f"nut{i}", [turned("lay", k, [roll, 0, pitch])], [0, yaw, 0], at=[x, y, z]))
    i = 0
    for x, z, a in [(-4.6, .3, 70), (-3.0, 2.6, 25), (-.3, 3.3, 185), (2.6, 2.8, -40), (4.7, .8, 100), (3.8, -1.9, 30), (1.2, -3.0, 190), (-1.8, -2.9, -15), (-3.9, -1.9, 55),
                    (-1.8, .2, 120), (.8, .6, -10), (2.3, -.6, 75)]:
        nut(i, x, .74, z, a, rnd.randint(-5, 5)); i += 1
    for x, y, z, a in [(-3.0, 2.0, .2, 20), (-1.0, 2.1, 1.8, -30), (1.6, 2.1, 1.7, 40), (3.0, 2.0, .1, -75), (1.2, 2.1, -1.5, 10), (-1.4, 2.1, -1.4, 100)]:
        nut(i, x, y, z, a, rnd.randint(-18, 18), rnd.randint(-20, 20)); i += 1
    for x, y, z, a in [(-1.4, 3.35, .1, 60), (.9, 3.45, .4, -20), (.0, 3.3, -1.0, 170)]:
        nut(i, x, y, z, a, rnd.randint(-14, 14), rnd.randint(-15, 15)); i += 1
    nut(i, -.2, 4.45, -.1, 15, 8, 0)
    emit("cashews", "A heap of golden roasted cashew nuts, each a plump curved kidney shape.",
         "cashews", ["cashew", "cashew nuts", "nuts"], {"Nuts": "food"}, [cm("Nuts", nuts, .6)])


ALL = {}
def main():
    ALL.update({n: f for n, f in globals().items() if n in TYPES})
    for n in sys.argv[1:] or TYPES: ALL[n]()
TYPES = "spring_rolls taco tamale apricot artichoke beet brussels_sprouts cabbage candy_cane cashews dates dragon_fruit easter_egg eclair flan green_beans hazelnuts leek macarons papaya".split()
if __name__ == "__main__":
    main()
