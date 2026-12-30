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
    B, B2, B3, ST, LG, LG2, VN = "#a42860", "#bc3a6e", "#bc8c5c", "#c22c60", "#78b83c", "#8cc846", "#b83466"
    bulb = [grp("body", [ball("bulb", [0, 4.8, 0], [9.6, 9.4, 9.2], B), ball("shoulder", [1.8, 5.6, 0], [6.6, 6.8, 6.8], B, blend=1.2),
                         ball("nose", [-3.6, 3.6, .3], [4.6, 4.4, 4.4], B, blend=1.4)]),
            clip("crown", [ball("c", [5.2, 7.6, 0], [4.6, 5.0, 8], B3)], [ball("bulb", [0, 4.8, 0], [9.7, 9.5, 9.3], B3), ball("shoulder", [1.8, 5.6, 0], [6.7, 6.9, 6.9], B3, blend=1.2)]),
            clip("blush", [ball("s1", [-2, 7, 3.6], [5, 4, 4], B2), ball("s2", [-1, 7.4, -3.4], [4, 3.6, 4], B2)], [ball("bulb", [0, 4.8, 0], [9.68, 9.48, 9.28], B2)]),
            spl("root", [(-4.6, 3.2, .3, 1.15), (-7.6, 1.2, 1.0, .5), (-10.8, .55, 2.6, .3), (-13.6, .5, 1.6, .2)], B)]
    stalks, leaves = [], []
    def blade(n, base, rz, rx, length, w, c, seed):
        rnd = random.Random(seed)
        body = [ball("main", [0, length*.55, 0], [w, length*.95, .95], c)]
        for i in range(10):
            t = .18 + .8*(i//2)/4; sx = 1 if i % 2 else -1
            x = sx*w*.5*math.sin(math.pi*min(.93, t*.9 + .05))*.82
            body.append(ball(f"lobe{i}", [x, length*t, rnd.uniform(-.2, .2)], [w*.34, length*.26, .85], c, blend=.25))
        rib = [tube("mid", [0, -.4, 0], [0, length*.85, 0], .27, VN, round=.5)]
        for s_ in (-1, 1):
            for i, t in enumerate((.3, .5, .68)):
                rib.append(tube(f"v{s_}{i}", [0, length*t, 0], [s_*w*.27, length*(t + .13), 0], .16, VN, round=.5))
        leaves.append(turned(n, [grp("blade", body), grp("veins", rib, at=[0, 0, .34]), grp("veins_back", rib, at=[0, 0, -.34])], [rx, 0, rz], at=base))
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
    CORE, L1, L2, L3, STEM, VEIN = "#cbea72", "#9ed044", "#b4dc54", "#84bc36", "#fbf6c4", "#e4f4a6"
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
        kids.append(cyl("stalk", [0, -r*1.06, 0], r*.52, r*.34, STEM, round=.3))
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
    HEAD, W1, W2, VEIN, D1, D2, DV = "#b2d870", "#c4e484", "#9ecb5c", "#e2f2b4", "#62a454", "#7cbc62", "#c0e49c"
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
    for i, (a, g, lift) in enumerate([(25, .5, 1.0), (-105, .85, -1.4), (150, .7, -.6)]):
        aa = math.radians(a); at_ = r2([math.sin(aa)*7.6, 9.6 + lift, math.cos(aa)*7.6])
        head.append(grp(f"rim{i}", [ballc("#d8eea4", g + .24), ball("edge", at_, [17.6, 18.6, 17.6], "#d8eea4", mode="intersect"), ball("inside", at_, [16.5, 17.5, 16.5], "#d8eea4", mode="sub")]))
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
        bars += [turned(f"a{i}", [box("b", [0, 0, 0], [.27, 3.2, 3.2], RED)], [0, 40, 30], at=[x, 0, 0]), turned(f"t{i}", [box("b", [0, 0, 0], [.1, 3.2, 3.2], RED)], [0, 40, 30], at=[x + .8, 0, 0])]
    for i, a in enumerate(range(16, 180, 34)):
        for w, off, n in ((.36, 0, "a"), (.12, 17, "t")):
            t = math.radians(a + off)
            bars.append(turned(f"h{n}{i}", [turned("tl", [box("b", [0, 0, 0], [w, 3.0, 2.7], RED)], [28, 28, 0])], [0, math.degrees(t), 0], at=r2([3.6 + H*math.sin(t), 0, -H + H*math.cos(t)])))
    bars.append(turned("end", [box("b", [0, 0, 0], [.45, 3.2, 2.4], RED)], [0, -30, 30], at=[2.8, 0, -2*H]))
    cane = [grp("body", tube_(W)), grp("stripes", [grp("bars", bars), grp("skin", tube_(RED, .05), mode="intersect")])]
    emit("candy_cane", "Red and white striped candy cane lying flat, broad and thin twisted stripes round the whole stick.",
         "candy_cane", ["candy canes", "christmas candy", "peppermint stick"], {"Sugar": "sugar"},
         [cm("Sugar", [yawed("cane", [-1.0, R + .06, 0], 62, cane)], .25)])


# ------------------------------------------------------------------ cashews
def cashews():
    rnd = random.Random(8)
    COL = ["#ffd080", "#fac26c", "#ffdc94", "#f0b260"]
    nuts = []
    def nut(i, x, y, z, yaw, pitch=0, roll=0):
        c = COL[i % 4]
        k = [spl("kidney", [(-1.15, 0, -.45, .48), (-.62, 0, .35, .7), (.48, 0, .42, .72), (1.12, 0, -.28, .55)], c)]
        nuts.append(turned(f"nut{i}", [turned("lay", k, [roll, 0, pitch])], [0, yaw, 0], at=[x, y, z]))
    i = 0
    for x, z, a in [(-4.6, .3, 70), (-3.0, 2.6, 25), (-.3, 3.3, 185), (2.6, 2.8, -40), (4.7, .8, 100), (3.8, -1.9, 30), (1.2, -3.0, 190), (-1.8, -2.9, -15), (-3.9, -1.9, 55),
                    (-1.8, .2, 120), (.8, .6, -10), (2.3, -.6, 75)]:
        nut(i, x, .74, z, a, rnd.randint(-12, 12), rnd.randint(-14, 14)); i += 1
    for x, y, z, a in [(-3.0, 2.0, .2, 20), (-1.0, 2.1, 1.8, -30), (1.6, 2.1, 1.7, 40), (3.0, 2.0, .1, -75), (1.2, 2.1, -1.5, 10), (-1.4, 2.1, -1.4, 100)]:
        nut(i, x, y, z, a, rnd.randint(-28, 28), rnd.randint(-35, 35)); i += 1
    for x, y, z, a in [(-1.4, 3.35, .1, 60), (.9, 3.45, .4, -20), (.0, 3.3, -1.0, 170)]:
        nut(i, x, y, z, a, rnd.randint(-14, 14), rnd.randint(-15, 15)); i += 1
    nut(i, -.2, 4.45, -.1, 15, 8, 0)
    emit("cashews", "A heap of golden roasted cashew nuts, each a plump curved kidney shape.",
         "cashews", ["cashew", "cashew nuts", "nuts"], {"Nuts": "nut"}, [cm("Nuts", nuts, .6)])


# ------------------------------------------------------------------ dates
def dates():
    rnd = random.Random(12)
    fruit, wr = ["#8a2e10", "#76260c", "#9a3814"], "#c0602a"
    out = []
    def date(i, at, yaw, pitch, roll, l=4.6, d=2.45):
        c = fruit[i % 3]
        def body(col, g=0):
            return [ball("a", [-.35, 0, 0], [l - .7 + g, d + g, d*.96 + g], col), ball("b", [.45, -.04, 0], [l - .9 + g, d*.9 + g, d*.9 + g], col, blend=.3)]
        lines = []
        for j in range(11):
            a = j*33 + rnd.uniform(-10, 10); x = rnd.uniform(-1.2, 1.2); ln = rnd.uniform(1.4, 2.8)
            lines.append(turned(f"w{j}", [box("s", [0, d*.5, 0], [ln, d*.6, rnd.uniform(.11, .17)], wr)], [a, rnd.uniform(-13, 13), 0], at=[x, 0, 0]))
        kids = [grp("body", body(c)), grp("wrinkles", [grp("lines", lines), grp("skin", body(wr, .08), mode="intersect")]),
                ball("scar", [-l/2 - .02, 0, 0], [.35, .7, .7], "#c09050")]
        out.append(turned(f"date{i}", [turned("lay", kids, [roll, 0, pitch])], [0, yaw, 0], at=at))
    for i, (x, y, z, yaw, pi, ro) in enumerate([
            (-3.9, 1.22, .9, 20, 0, 0), (-.9, 1.22, 2.5, 108, 0, 40), (2.2, 1.22, 2.2, -62, 0, 80), (3.9, 1.22, -.9, 8, 0, 10), (-2.6, 1.22, -2.0, -25, 0, 55), (.9, 1.22, -2.0, 60, 0, 25),
            (-1.7, 3.0, .2, 42, 14, 30), (1.5, 3.05, .3, -70, -10, 60), (.0, 4.45, -.3, 25, 16, 15)]):
        date(i, [x, y, z], yaw, pi, ro)
    emit("dates", "A heap of glossy wrinkled brown dates.", "dates", ["date", "medjool dates", "dried dates"], {"Fruit": "fruit"}, [cm("Fruit", out, .35)])


# ------------------------------------------------------------------ dragon fruit
def dragon_fruit():
    PK, PK2, G, FL, SEED = "#f22a86", "#fa4a9a", "#c0e040", "#fffdf6", "#1e1a18"
    rnd = random.Random(14)
    def flap(n, root, mid, tip, r):
        lerp = lambda a, b, t: [p + (q - p)*t for p, q in zip(a, b)]
        return [spl(n + "b", [(*root, r), (*mid, r*.62), (*lerp(mid, tip, .0), r*.5)], PK2, blend=.12),
                spl(n + "t", [(*lerp(root, mid, .55), r*.74), (*lerp(mid, tip, .1), r*.56), (*tip, .13)], G)]
    # whole fruit, its axis local y
    A, B = 3.55, 4.7   # half width, half height
    whole = [ball("body", [0, 0, 0], [2*A, 2*B, 2*A], PK), ball("neck", [0, 2.6, 0], [4.6, 4.8, 4.6], PK, blend=1.2)]
    i = 0
    for u, n, off, ln in [(-.62, 4, 45, 1.7), (-.26, 5, 0, 1.9), (.14, 5, 36, 2.1), (.52, 5, 0, 2.3), (.8, 4, 40, 2.6)]:
        for k in range(n):
            a = math.radians(off + 360*k/n + rnd.uniform(-9, 9))
            y = u*B; rr = A*math.sqrt(1 - u*u)*(1.04 if u > .4 else 1)
            dx, dz = math.sin(a), math.cos(a)
            P = lambda out, up: r2([dx*(rr + out), y + up, dz*(rr + out)])
            whole += flap(f"f{i}", P(-.45, -.25), P(.55, ln*.5), P(1.0, ln*1.15), .95); i += 1
    for k, (dx, dz) in enumerate([(0, 0), (.8, .3), (-.7, .4), (0, -.8)]):
        whole += flap(f"c{k}", [dx*.6, B - .7, dz*.6], [dx*1.2, B + .7, dz*1.2], [dx*2.1, B + 2.2 - abs(dx)*.5, dz*2.1], .8)
    whole.append(cyl("base", [0, -B, 0], .9, .7, "#b8a860", round=.4))
    W = turned("whole", [grp("fruit", whole)], [-10, 0, -36], at=[-3.6, 4.45, -1.2])
    # the half: cut face toward +z
    def cap(c, g=0, ry=4.7, rx=3.6):
        return [ball("round", [0, 0, 0], [2*rx + g, 2*ry + g, 5.6 + g], c), ball("tip", [0, 2.4, 0], [4.4 + g, 5.8 + g, 4.0 + g], c, blend=.9),
                box("away", [0, 0, 6], [14, 16, 12], c, mode="sub")]
    half = [grp("skin", cap(PK)),
            grp("flesh", [S("cylinder", "f", [0, .1, 0], [6.3, .5, 8.5], FL, axis="z")])]
    seeds = []
    for k in range(40):
        rr = .12 + .82*math.sqrt((k + .5)/40); a = k*2.39996
        x, y = 2.65*rr*math.sin(a) + rnd.uniform(-.15, .15), -.3 + 3.5*rr*math.cos(a) + rnd.uniform(-.15, .15)
        seeds.append(ball(f"seed{k}", [x, y, .22], [.3, .4, .22], SEED))
    half += [grp("seeds", seeds)]
    for k, (x, y, sx) in enumerate([(3.3, -1.4, 1), (3.35, 1.1, 1), (2.4, 3.3, 1), (-3.3, -1.0, -1), (-2.7, 2.6, -1)]):
        half += flap(f"e{k}", [x*.85, y - .5, -.9], [x + .35*sx, y + .7, -.8], [x + .75*sx, y + 2.0, -.7], .7)
    for k, (dx) in enumerate([-.6, .8]):
        half += flap(f"t{k}", [dx*.5, 3.9, -.7], [dx*1.1, 5.4, -.7], [dx*2.1, 6.5, -.6], .7)
    half.append(ball("calyx", [0, 4.5, .0], [.9, 1.1, .5], "#6a5024"))
    Hf = turned("half", [turned("tip", half, [-12, 0, -20])], [0, 8, 0], at=[3.5, 4.55, 1.0])
    k_ = .9
    emit("dragon_fruit", "A pink dragon fruit with green-tipped leafy scales beside a cut half showing white flesh full of black seeds.",
         "dragon_fruit", ["dragonfruit", "pitaya", "pitahaya"], {"Fruit": "fruit"}, [cm("Fruit", [W, Hf], .55, k=k_)])


# ------------------------------------------------------------------ easter egg
def easter_egg():
    LIL, BLUE, YEL, WH = "#d8a2e0", "#9ccdea", "#ffe27a", "#fdfaf2"
    prof = [(0, 0), (1.55, .12), (2.65, .8), (3.38, 1.9), (3.7, 3.4), (3.62, 4.7), (3.3, 6.1), (2.75, 7.4), (1.95, 8.6), (1.05, 9.35), (0, 9.7)]
    def R(y):
        for (a, ya), (b, yb) in zip(prof, prof[1:]):
            if ya <= y <= yb: return a + (b - a)*(y - ya)/(yb - ya)
        return 0
    def egg(c, g=0): return lathe("egg", [0, 4.85, 0], [[x + (g if 0 < i < 10 else 0), y - 4.85 + (g if i == 10 else 0)] for i, (x, y) in enumerate(prof)], c)
    def band(n, y0, y1, c, g): return clip(n, [box("slab", [0, (y0 + y1)/2, 0], [9, y1 - y0, 9], c)], [egg(c, g)])
    icing = [egg(LIL), band("blue_low", 1.55, 3.0, BLUE, .02), band("blue_mid", 4.65, 7.0, BLUE, .02), band("blue_top", 7.0, 8.15, BLUE, .02)]
    for i, (y, c, t) in enumerate([(1.55, YEL, .24), (3.0, WH, .22), (4.65, YEL, .24), (5.0, WH, .16), (6.95, YEL, .24), (8.2, YEL, .28)]):
        icing.append(band(f"line{i}", y - t/2, y + t/2, c, .13))
    def zigzag(n, y, amp, m, c, w=.19):
        half = math.pi*R(y)/m
        L_ = math.hypot(half, amp) + .08; ang = math.degrees(math.atan2(amp, half))
        bars = [turned(f"z{k}", [box("bar", [0, 0, R(y)], [L_, w, 1.3], c, rotate=[0, 0, ang if k % 2 else -ang])], [0, k*180/m, 0], at=[0, y, 0]) for k in range(2*m)]
        return grp(n, [grp("bars", bars), grp("skin", [egg(c, .12)], mode="intersect")])
    icing += [zigzag("zig_low", 2.3, .62, 11, WH), zigzag("zig_top", 7.55, .55, 10, WH)]
    # little yellow peaks between the zigzags
    for n, y, m in [("tri_low", 1.95, 11), ("tri_top", 7.2, 10)]:
        dots = [turned(f"d{k}", [box("d", [0, 0, R(y)], [.34, .34, 1.2], YEL, rotate=[0, 0, 45])], [0, k*360/m + 180/m, 0], at=[0, y, 0]) for k in range(m)]
        icing.append(grp(n, [grp("dots", dots), grp("skin", [egg(YEL, .12)], mode="intersect")]))
    rings = []
    for k in range(12):
        a = k*30
        rings.append(turned(f"ring{k}", [grp("o", [cyl("out", [0, 0, R(5.9)], .55, 1.2, YEL, axis="z"), cyl("in", [0, 0, R(5.9)], .27, 2, YEL, axis="z", mode="sub")])], [0, a, 0], at=[0, 5.95, 0]))
        rings.append(turned(f"stud{k}", [cyl("s", [0, 0, R(3.8)], .33, 1.0, YEL, axis="z")], [0, a + 6, 0], at=[0, 3.8, 0]))
        rings.append(turned(f"pip{k}", [cyl("s", [0, 0, R(4.2)], .15, 1.0, WH, axis="z")], [0, a + 21, 0], at=[0, 4.2, 0]))
        rings.append(turned(f"scal{k}", [grp("o", [cyl("out", [0, 0, R(8.45)], .5, 1.6, WH, axis="z"), cyl("in", [0, 0, R(8.45)], .3, 2, WH, axis="z", mode="sub"), box("top", [0, .5, R(8.45)], [2, 1, 2], WH, mode="sub")])], [0, a, 0], at=[0, 8.05, 0]))
    for k in range(7):
        rings.append(turned(f"top{k}", [cyl("s", [0, 0, R(8.85)], .15, 1.0, WH, axis="z")], [0, k*360/7, 0], at=[0, 8.85, 0]))
    icing.append(grp("marks", [grp("m", rings), grp("skin", [egg(YEL, .12)], mode="intersect")]))
    emit("easter_egg", "A painted Easter egg standing upright: pastel bands with raised icing lines, zigzags, rings and dots.",
         "easter_egg", ["painted egg", "decorated egg", "sugar egg"], {"Sugar": "sugar"}, [cm("Sugar", [grp("egg", icing)], .45)])


# ------------------------------------------------------------------ eclair
def eclair():
    DOUGH, DOUGH2, CREAM, CH = "#f4b452", "#d48a30", "#fff0b8", "#582816"
    rnd = random.Random(2)
    def log(n, y, h, w, c, l=15.0, g=0, rnd_=.45):
        return S("cylinder", n, [0, y, 0], [h + g, l + g, w + g], c, axis="x", round=rnd_)
    bottom = [log("bottom", 1.2, 2.4, 4.3, DOUGH), ball("e1", [-5.6, 1.3, 0], [3.9, 2.6, 4.5], DOUGH, blend=.5), ball("e2", [5.6, 1.3, 0], [3.9, 2.6, 4.5], DOUGH, blend=.5),
              box("cut", [0, 5.0, 0], [18, 5.6, 8], DOUGH, mode="sub")]
    lid = [log("top", 3.15, 2.2, 4.1, DOUGH, 12.0), ball("l1", [-5.7, 3.0, 0], [3.4, 2.4, 4.1], DOUGH, blend=.6), ball("l2", [5.7, 3.0, 0], [3.4, 2.4, 4.1], DOUGH, blend=.6), box("cut", [0, .5, 0], [18, 4.9, 8], DOUGH, mode="sub")]
    bread = [grp("bottom", bottom), grp("lid", lid),
             clip("bake", [ball("b1", [-4, .4, 2], [4, 1.4, 2], DOUGH2), ball("b2", [2.5, .3, 2.1], [3, 1.2, 2], DOUGH2), ball("b3", [3.5, .5, -2.1], [5, 1.5, 2], DOUGH2)],
                  [log("skin", 1.2, 2.5, 4.4, DOUGH2)])]
    cream = [box("band", [0, 2.45, 0], [12.6, .8, 3.5], CREAM, round=.8)]
    for s_ in (1, -1):
        for i in range(10):
            x = -5.8 + i*1.29 + (.4 if s_ < 0 else 0)
            cream.append(ball(f"dab{s_}{i}", [x, 2.45 + rnd.uniform(-.08, .08), s_*1.68], [1.75, rnd.uniform(.85, 1.1), .9], CREAM, blend=.25))
    glaze = [log("glaze", 3.2, 2.2, 4.1, CH, 11.6, .42, .9), ball("g1", [-5.6, 3.05, 0], [3.9, 2.8, 4.5], CH, blend=.8), ball("g2", [5.6, 3.05, 0], [3.9, 2.8, 4.5], CH, blend=.8), ball("crown", [0, 3.6, 0], [11, 2.0, 3.6], CH, blend=.8), box("cut", [0, .85, 0], [18, 5.6, 8], CH, mode="sub")]
    for i, (x, s_, dy) in enumerate([(-5.4, 1, .5), (-2.2, 1, .3), (1.3, 1, .65), (4.6, 1, .35), (-4, -1, .4), (0, -1, .6), (3.4, -1, .3), (6, -1, .45)]):
        glaze.append(ball(f"drip{i}", [x, 3.65 - dy*.5, s_*1.9], [2.2, .9 + dy, .85], CH, blend=.35))
    for i, (x, z, a) in enumerate([(-4, .3, 12), (.6, -.4, -16), (4.2, .5, 8)]):
        glaze.append(turned(f"swirl{i}", [ball("s", [0, 0, 0], [4.0, .65, 1.1], CH)], [0, a, 0], at=[x, 4.3, z]) | {"blend": .5})
    wrap = lambda kids: [yawed("eclair", [0, 0, 0], 46, kids)]
    emit("eclair", "Choux eclair filled with custard cream along its sides and covered in glossy chocolate.",
         "eclair", ["chocolate eclair", "eclairs"], {"Bread": "bread", "Sugar": "sugar", "Chocolate": "chocolate"},
         [cm("Bread", wrap(bread), .7), cm("Sugar", wrap(cream), .5), cm("Chocolate", wrap(glaze), .2)])


# ------------------------------------------------------------------ flan
def flan():
    CU, CU2, CAR, CAR2 = "#ffcc5a", "#f6b844", "#b4500e", "#d87614"
    body = [lathe("custard", [0, 3.0, 0], [[5.0, -2.5], [5.55, -2.2], [5.4, -1.4], [4.45, 2.2], [4.2, 2.5]], CU),
            clip("foot", [box("s", [0, 1.1, 0], [13, 1.3, 13], CU2)], [lathe("custard", [0, 3.0, 0], [[5.0, -2.5], [5.62, -2.2], [5.47, -1.4], [4.5, 2.2], [4.2, 2.5]], CU2)])]
    top = [lathe("cap", [0, 5.6, 0], [[4.3, -.35], [4.55, -.05], [4.35, .3], [3.8, .4], [0, .42]], CAR)]
    for i, (a, ln, w) in enumerate([(10, 2.2, .42), (48, 1.1, .34), (95, 1.6, .38), (150, .9, .3), (200, 2.4, .4), (262, 1.3, .36), (318, 1.9, .34), (345, .8, .3)]):
        t = math.radians(a); P = lambda y: r2([math.sin(t)*(4.36 + (5.5 - y)*.26), y, math.cos(t)*(4.36 + (5.5 - y)*.26)])
        top.append(tube(f"drip{i}", P(5.6), P(5.5 - ln), w, CAR2, round=.8, blend=.2))
    pool = [cyl("pool", [0, .68, 0], 6.7, .42, CAR2, round=.3)]
    for i, (x, z, d) in enumerate([(5.6, 2.8, 3.0), (-4.6, 4.3, 2.6), (-6.0, -1.6, 2.4), (2.0, -5.7, 3.0), (1.8, 6.0, 2.4)]):
        pool.append(ball(f"lobe{i}", [x, .66, z], [d, .5, d], CAR2, blend=.7))
    pool.append(ring_("foot", .72, 5.95, 5.0, CAR))
    emit("flan", "Wobbly golden custard flan with a dark caramel top running down its sides, on a white plate in its caramel.",
         "flan", ["creme caramel", "caramel custard", "custard pudding"], {"Ceramic": "porcelain", "Food": "food", "Sugar": "sugar"},
         [cm("Ceramic", plate(10, "#f6f3ec", "#e8dfd0"), .25), cm("Food", body, .35), cm("Sugar", pool + top, .2)])


def ring_(n, y, ro, ri, c):
    return grp(n, [cyl("o", [0, y, 0], ro, .45, c, round=.3), cyl("i", [0, y, 0], ri, 2, c, mode="sub")])


# ------------------------------------------------------------------ green beans
def green_beans():
    rnd = random.Random(6)
    COL = ["#8ccc3a", "#7cbc30", "#9cd848", "#74ac2c"]
    out = []
    def bean(i, x, y, z, yaw, ln, bend, lift=0):
        h = ln/2
        k = [spl("pod", [(-h, 0, bend*1.1, .22), (-h*.62, 0, bend*.35, .5), (0, lift, -bend*.45, .56), (h*.62, 0, bend*.2, .5), (h*.95, 0, bend*.9, .2)], COL[i % 4]),
             spl("stem", [(-h, 0, bend*1.1, .22), (-h - .6, .1, bend*1.6, .15), (-h - 1.0, .35, bend*1.75, .17)], "#b0cc50")]
        out.append(turned(f"bean{i}", [turned("lift", k, [0, 0, (i*5 % 7 - 3)*(1.1 if y > 1 else .25)])], [0, yaw, 0], at=[x, y, z]))
    i = 0
    for z, x, a, b in [(-3.6, .6, 6, .7), (-2.4, -.8, -4, -.6), (-1.3, .5, 10, .5), (-.1, -.4, 2, -.8), (1.1, .7, -8, .6), (2.3, -.5, 4, -.5), (3.3, .4, 12, .7)]:
        bean(i, x, .56, z, 48 + a*2.1, rnd.uniform(12.6, 14), b); i += 1
    for z, x, a, b, y in [(-2.5, .3, 14, -.7, 1.5), (-1.0, -.6, -6, .8, 1.55), (.4, .4, 8, .6, 1.5), (1.9, -.2, -10, -.6, 1.45)]:
        bean(i, x, y, z, 50 + a*2.2, rnd.uniform(12.4, 14), b); i += 1
    bean(i, -.2, 2.4, -.6, 64, 13.2, .7); i += 1
    bean(i, .5, 2.4, .9, 40, 13, -.6); i += 1
    emit("green_beans", "A loose bundle of slender curved green beans with their little stalks.",
         "green_beans", ["green bean", "string beans", "french beans"], {"Vegetable": "vegetable"}, [cm("Vegetable", out, .5, k=.9)])


# ------------------------------------------------------------------ hazelnuts
def hazelnuts():
    rnd = random.Random(10)
    COL, BASE, LINE = ["#bc6028", "#ac5220", "#cc6e32"], "#e4b478", "#d4854a"
    out = []
    def nut(i, at, rot):
        c = COL[i % 3]
        body = lambda col, g=0: [ball("shell", [0, 0, 0], [2.05 + g, 1.9 + g, 2.0 + g], col), ball("tip", [0, .5, 0], [1.1 + g, 1.3 + g, 1.1 + g], col, blend=.35)]
        kids = [grp("body", body(c) + [ball("point", [0, 1.15, 0], [.3, .34, .3], "#c89458", blend=.2)]),
                grp("streaks", [grp("lines", [box(f"l{k}", [0, .6, 0], [.07, 1.5, 2.6], LINE, rotate=[0, k*60, 0]) for k in range(3)]), grp("skin", body(LINE, .05), mode="intersect")]),
                clip("base", [box("b", [0, -1.15, 0], [3, .9, 3], BASE)], body(BASE, .08))]
        out.append(turned(f"nut{i}", kids, rot, at=at))
    i = 0
    for x, z in [(-4.1, .6), (-2.6, 2.3), (-.5, 2.9), (1.7, 2.6), (3.6, 1.6), (4.3, -.5), (2.9, -2.2), (.7, -2.8), (-1.5, -2.6), (-3.3, -1.5),
                 (-1.9, .2), (.2, .9), (2.2, .2), (.6, -.9), (-1.0, -.9)]:
        nut(i, [x, .97, z], [rnd.randint(-30, 30), rnd.randint(0, 359), rnd.randint(-30, 30)]); i += 1
    for x, z in [(-2.4, 1.0), (-.6, 1.6), (1.4, 1.4), (2.6, -.6), (.8, -1.6), (-1.2, -1.2), (.2, .1)]:
        nut(i, [x, 2.4 if (x, z) != (.2, .1) else 2.55, z], [rnd.randint(-22, 22), rnd.randint(0, 359), rnd.randint(-22, 22)]); i += 1
    nut(i, [-.3, 3.85, -.1], [8, 40, -10])
    emit("hazelnuts", "A heap of glossy brown hazelnuts, pale at the base and pointed at the tip.",
         "hazelnuts", ["hazelnut", "filberts", "nuts"], {"Nuts": "nut"}, [cm("Nuts", out, .4)])


# ------------------------------------------------------------------ leek
def leek():
    WH, PALE, LG, G1, G2, RIB, ROOT_ = "#fffdee", "#cce484", "#80ac48", "#4c8450", "#5c9660", "#84b478", "#e6d29a"
    rnd = random.Random(15)
    shank = [tube("white", [-19, 2.6, 0], [-7.3, 2.6, 0], 2.45, WH), ball("bulb", [-18.3, 2.6, 0], [4.8, 5.3, 5.3], WH, blend=1.0),
             tube("cream", [-7.4, 2.6, 0], [-5, 2.6, 0], 2.45, "#eef6c8"), tube("mid", [-5.1, 2.6, 0], [-3.2, 2.6, 0], 2.45, PALE), tube("mid2", [-3.3, 2.6, 0], [-1.5, 2.6, 0], 2.44, "#a8cc60"), tube("green", [-1.6, 2.6, 0], [3.5, 2.6, 0], 2.42, LG, round=.3)]
    leaves = []
    def leaf(n, pts, w, c, roll):
        """Flat strap leaf: straight segments between pts, width w, thin, each rolled about its own run."""
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            d = [q - p for p, q in zip(a, b)]; ln = math.sqrt(sum(v*v for v in d))
            yaw = math.degrees(math.atan2(-d[2], d[0])); pitch = math.degrees(math.asin(d[1]/ln))
            mid = [(p + q)/2 for p, q in zip(a, b)]
            ww = w*(.85 + .15*j) if j == 0 else w
            strap = [box("s", [0, 0, 0], [ln + .8, .95, ww], c, round=.3), box("rib", [0, .36, 0], [ln, .4, .6], RIB), box("rib2", [0, -.36, 0], [ln, .4, .6], RIB)]
            leaves.append(turned(f"{n}{j}", [turned("p", [turned("r", strap, [roll, 0, 0])], [0, 0, pitch])], [0, yaw, 0], at=r2(mid)))
    leaf("a", [(-.5, 3.6, -.6), (8, 6.4, -2.8), (21, 8.6, -7.4)], 4.3, G1, 35)
    leaf("b", [(0, 3.8, 0), (9, 7.2, -.4), (22.5, 7.4, -2.0)], 4.6, G2, 50)
    leaf("c", [(.5, 3.2, .5), (10, 4.6, 1.8), (23, 3.4, 3.0)], 4.8, G1, 20)
    leaf("d", [(0, 2.0, 1.0), (10, 1.8, 3.8), (21.5, .8, 7.4)], 4.4, G2, 8)
    leaf("e", [(-.5, 2.2, -1.0), (9, 3.2, -4.0), (19, 3.0, -9.0)], 4.0, G2, 60)
    roots = []
    for i in range(22):
        a, q = i*2.39996, math.sqrt((i + .5)/22)
        y, z = 2.6 + 1.7*q*math.sin(a), 1.7*q*math.cos(a)
        y2, z2 = max(.3, 2.6 + (y - 2.6)*2.0 - .6 + rnd.uniform(-.5, .5)), z*2.2 + rnd.uniform(-.6, .6)
        roots.append(spl(f"root{i}", [(-20.2, y, z, .26), (-22 - rnd.uniform(0, .8), (y + y2)/2 + rnd.uniform(-.3, .5), (z + z2)/2 + rnd.uniform(-.6, .6), .2), (-23.2 - rnd.uniform(0, 1.6), y2, z2, .15)], ROOT_))
    roots.append(ball("plate", [-20.3, 2.6, 0], [1.4, 3.6, 3.6], "#d8c488"))
    place = lambda kids: [yawed("leek", [0, 0, 0], 52, kids)]
    emit("leek", "A whole leek lying down: white shank with a tuft of roots, fading to green, opening into flat blue-green leaves.",
         "leek", ["leeks"], {"Vegetable": "vegetable"}, [cm("Vegetable", place(shank + leaves + roots), .6)])


# ------------------------------------------------------------------ macarons
def macarons():
    rnd = random.Random(16)
    out = []
    def mac(n, at, c, c2, fill, rot):
        R = 2.25
        kids = []
        for s_ in (1, -1):
            prof = [[R*.9, .42], [R, .72], [R*.97, 1.02], [R*.8, 1.36], [R*.45, 1.52], [0, 1.57]]
            prof = prof if s_ > 0 else [[x, -y] for x, y in prof][::-1]
            kids.append(lathe(f"shell{s_}", [0, 0, 0], prof, c))
            foot = [cyl("ring", [0, s_*.44, 0], R*.9, .36, c2, round=.4)]
            for k in range(17):
                a = math.radians(k*360/17 + (9 if s_ < 0 else 0) + rnd.uniform(-4, 4))
                foot.append(ball(f"f{k}", [R*.9*math.sin(a), s_*.46 + rnd.uniform(-.06, .06), R*.9*math.cos(a)], [.52, rnd.uniform(.34, .46), .52], c2, blend=.1))
            kids.append(grp(f"foot{s_}", foot))
        kids.append(cyl("filling", [0, 0, 0], R*.92, .62, fill, round=.5))
        out.append(turned(n, kids, rot, at=at))
    H = 1.57
    mac("peach", [-2.45, H, 0], "#f8c29a", "#eaa67c", "#fadcc0", [0, 10, 0])
    mac("cocoa", [2.45, H, .1], "#9c5c40", "#844830", "#4a2416", [0, 55, 0])
    mac("mint", [-2.35, H*3, .1], "#a8d878", "#90c264", "#e4f2bc", [0, 30, 1])
    mac("lemon", [2.4, H*3, -.05], "#ffdc5c", "#f0c440", "#ffeea0", [0, 80, -1])
    mac("rose", [.05, H*5 - .06, 0], "#f892b0", "#e87898", "#c84c70", [0, 5, 0])
    emit("macarons", "Five pastel macarons stacked in a little pyramid, each two domed shells with ruffled feet and a filling.",
         "macarons", ["macaron", "french macarons"], {"Sugar": "sugar"}, [cm("Sugar", out, .6)])


# ------------------------------------------------------------------ papaya
def papaya():
    Y, O, GR, FL, FL2, SEED = "#ffc228", "#f89420", "#96b82e", "#ffb466", "#ffc880", "#241c14"
    rnd = random.Random(18)
    def fruit(c, g=0):
        """Pear-long body along x, blossom end at -x, stalk end at +x."""
        return [ball("belly", [-2.6, 0, 0], [13.0 + g, 9.4 + g, 9.4 + g], c), ball("mid", [1.6, 0, 0], [11.5 + g, 8.2 + g, 8.2 + g], c, blend=2.0),
                ball("neck", [6.4, 0, 0], [8.6 + g, 5.2 + g, 5.2 + g], c, blend=2.0)]
    whole = [grp("body", fruit(Y)),
             clip("orange", [ball("o1", [-5, -1, 3], [8, 6, 7], O), ball("o2", [-2, 1, -5], [9, 6, 5], O, blend=1.0)], fruit(O, .06)),
             clip("green", [ball("g1", [10, 1, 0], [10, 10, 12], GR), ball("g2", [4.5, 4.2, 1], [7, 3.5, 4], GR, blend=1.2)], fruit(GR, .11)),
             clip("streaks", [box(f"s{k}", [6, 0, 0], [9, .35, 12], "#c4c02c", rotate=[k*45 + 12, 0, 0]) for k in range(4)], fruit("#c4c02c", .17)),
             cyl("stalk", [10.75, .1, 0], .55, 1.0, "#8a6a30", axis="x", round=.3), ball("scar", [-9.05, 0, 0], [.5, 1.3, 1.3], "#7a5a1c")]
    whole_ = turned("whole", whole, [0, 46, 24], at=[-3.0, 6.8, -3.4])
    def cap(c, g=0): return fruit(c, g) + [box("away", [0, 0, 8], [30, 16, 16], c, mode="sub")]
    half = [grp("skin", cap(Y)), clip("green", [ball("g1", [10, 0, 0], [7, 9, 12], GR)], cap(GR, .08)),
            clip("flesh", [box("slab", [0, 0, 0], [30, 14, .24], FL)], fruit(FL, -.65)),
            clip("halo", [S("cylinder", "h", [-.6, 0, 0], [12.6, .34, 5.6], FL2, axis="z")], fruit(FL2, -.55)),
            grp("cavity", [ball("cav", [-.6, 0, .2], [11.0, 4.3, 3.2], "#e8702a")], mode="sub")]
    seeds = [ball("pulp", [-.6, 0, -1.25], [9.4, 3.0, .9], "#e87428")]
    for k in range(46):
        q = math.sqrt((k + .5)/46); a = k*2.39996
        x, y = -.6 + 4.7*q*math.cos(a), 1.55*q*math.sin(a)
        seeds.append(ball(f"seed{k}", [x + rnd.uniform(-.15, .15), y, -.85 + .5*q*q + rnd.uniform(-.1, .25)], [.78, .7, .7], rnd.choice([SEED, SEED, "#3c2e20"])))
    half.append(grp("seeds", seeds))
    half_ = turned("half", [turned("tip", [turned("roll", half, [0, 0, 20])], [-38, 0, 0])], [0, 40, 0], at=[2.8, 5.0, 3.0])
    emit("papaya", "A whole ripe papaya, yellow with a green neck, beside a cut half showing orange flesh and a hollow full of black seeds.",
         "papaya", ["pawpaw", "papaya fruit"], {"Fruit": "fruit"}, [cm("Fruit", [whole_, half_], .5)])


ALL = {}
def main():
    ALL.update({n: f for n, f in globals().items() if n in TYPES})
    for n in sys.argv[1:] or TYPES: ALL[n]()
TYPES = "spring_rolls taco tamale apricot artichoke beet brussels_sprouts cabbage candy_cane cashews dates dragon_fruit easter_egg eclair flan green_beans hazelnuts leek macarons papaya".split()
if __name__ == "__main__":
    main()
