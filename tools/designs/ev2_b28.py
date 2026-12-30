"""EV2 b28: twenty foods and drinks. Designed in centimetres inside a group of size .01.
Usage: python tools/designs/ev2_b28.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond

FOOD = ROOT / "food/props/food"
r3 = lambda v: [round(float(q), 3) for q in v]


def spl(n, pts, c, blend=0, **k):
    return {"name": n, "points": [r3(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def tube(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r3(a), "to": r3(b), "radius": round(r, 3), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def turned(n, kids, rot=(0, 0, 0), at=(0, 0, 0), **k): return grp(n, kids, at=r3(at), rotate=list(rot), **k)
def moved(n, kids, at=(0, 0, 0), **k): return grp(n, kids, at=r3(at), **k)
def clip(n, spots, skin, **k):
    """Coloured area: `skin` (inflated copies of the body) where the `spots` pass through it."""
    return grp(n, [grp("spots", spots), grp("skin", skin, mode="intersect")], **k)
def torus(n, at, R, r, c, axis="z", **k):
    """Ring of round section made of a clipped pair of cylinders."""
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=.8 if R > 3*r else .5), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)


def emit(tid, about, is_, aka, mats, layers, sockets=None, mount="surface", hollow=(), contents=None, parts=None, setting=("kitchen",), k=1.0):
    p = FOOD / tid / "candidates"; p.mkdir(parents=True, exist_ok=True)
    lay = {}
    for l in layers:
        n = l["name"]; lay[n] = {"material": mats[n]}
        if n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if sockets:
        t["sockets"] = {s: {**v, "at": [round(q*.01*k, 4) for q in v["at"]], "size": round(v["size"]*.01*k, 4)} for s, v in sockets.items()}
    if contents: t["contents"] = contents
    if parts: t["parts"] = parts
    json.dump({"about": about, "tags": t, "layers": layers}, open(p / "c01.json", "w"), indent=1)
    print(tid, "written")


def cm(n, shapes, rough=.7, metal=0, k=1.0):
    return L(n, [grp(n + "_cm", shapes, size=round(.01*k, 5))], rough, metal)


def plate(R, color="#f3efe6", line=None):
    """Shallow dinner plate, top of the well at y = .5."""
    out = [grp("plate", [lathe("dish", [0, .75, 0], [[R*.62, -.75], [R*.70, -.55], [R*.9, -.05], [R, .5], [R*.985, .75]], color),
                         lathe("well", [0, 1.4, 0], [[R*.66, -.9], [R*.74, -.82], [R*.955, .0], [R*1.0, .9]], color, mode="sub")])]
    if line: out.append(grp("rim_line", [cyl("o", [0, 1.44, 0], R*.985, .16, line), cyl("i", [0, 1.44, 0], R*.945, 1, line, mode="sub")]))
    return out


def lemon(n, R, t):
    """Lemon slice, faces toward +-z, centred on the origin."""
    wheel = [cyl("rind", [0, 0, 0], R, t, "#f2c41c", axis="z", round=.25),
             cyl("pith_cut", [0, 0, 0], R*.86, t+1, "#fff6c4", axis="z", mode="sub")]
    inner = [cyl("pith", [0, 0, 0], R*.87, t*.86, "#fff6c4", axis="z"),
             grp("segments", [grp("seg", [cyl("s", [0, 0, 0], R*.77, t*1.06, "#ffe566", axis="z"),
                                          box("a", [0, 0, 0], [3*R, 3*R, t*2], "#ffe566", mode="intersect", rotate=[0, 0, 0])], at=[0, 0, 0])]),
             ]
    segs = []
    for i in range(8):
        a = math.radians(i*45 + 22)
        u = (math.cos(a), math.sin(a))
        segs.append(tube(f"j{i}", [u[0]*R*.18, u[1]*R*.18, 0], [u[0]*R*.62, u[1]*R*.62, 0], t*.0 + R*.135, "#ffd83a"))
    flesh = [grp("pulp", segs), box("slab", [0, 0, 0], [3*R, 3*R, t*1.02], "#ffd83a", mode="intersect")]
    return grp(n, [grp("rindg", wheel), cyl("pith", [0, 0, 0], R*.87, t*.86, "#fff6c4", axis="z"), grp("flesh", flesh)])


# ------------------------------------------------------------------ pomegranate
def pomegranate():
    RED, DARK, PINK, PITH, TAN, BR = "#c81e34", "#a31228", "#e2546a", "#f6dfb4", "#c8904a", "#8a4a28"
    def crown(n, at, rot, s=1.0):
        kids = [cyl("neck", [0, .3*s, 0], 1.05*s, 1.0*s, "#b4343a", round=.2)]
        for i in range(6):
            a = math.radians(i*60 + 10)
            u = (math.cos(a), math.sin(a))
            kids.append(tube(f"point{i}", [u[0]*.72*s, .5*s, u[1]*.72*s], [u[0]*1.45*s, 2.15*s, u[1]*1.45*s], .46*s, TAN if i % 2 else "#d8a056", cone=.85))
        kids.append(cyl("throat", [0, 1.05*s, 0], .68*s, .9*s, BR, mode="sub"))
        kids.append(cyl("floor", [0, .7*s, 0], .75*s, .3*s, BR))
        return turned(n, kids, rot, at)
    whole = [ball("body", [0, 0, 0], [8.4, 7.8, 8.2], RED),
             ball("shoulder", [.9, .5, -.6], [6.6, 6.8, 6.6], RED, blend=1.0),
             ball("shoulder2", [-1.1, -.4, .4], [6.4, 6.6, 6.8], RED, blend=1.0),
             clip("warm", [ball("w1", [-1.5, -1.0, 4.0], [3.6, 4.6, 3.0], PINK)], [ball("sk", [0, 0, 0], [8.5, 7.9, 8.3], PINK)])]
    w = [moved("whole", whole, [-2.6, 3.9, -.9]), crown("crown", [-2.9, 7.3, -1.0], [-6, 0, 16])]
    R = 3.6
    def cut(c): return box("away", [0, 0, 5], [12, 12, 10], c, mode="sub")
    half = [grp("shell", [ball("skin", [0, 0, 0], [2*R, 2*R*.96, 2*R*.95], RED), cut(RED)]),
            grp("face", [cyl("lip", [0, 0, -.1], R-.02, .22, PINK, axis="z")]),
            grp("pith", [cyl("p", [0, 0, -.04], R-.4, .22, PITH, axis="z")])]
    seeds, rnd = [], random.Random(3)
    # chambers of seeds, separated by the pale membranes
    k = 0
    for ring_r, n in ((.55, 3), (1.38, 9), (2.2, 15), (2.85, 19)):
        for i in range(n):
            a = 2*math.pi*(i + .3*(ring_r > 2))/n + ring_r
            deg = math.degrees(a) % 360
            if ring_r > 1 and min(abs((deg - m + 180) % 360 - 180) for m in (95, 215, 335)) < 9*2.4/ring_r: continue
            d = .80 if ring_r < 2.6 else .72
            seeds.append(ball(f"seed{k}", [ring_r*math.cos(a) + rnd.uniform(-.08, .08), ring_r*math.sin(a) + rnd.uniform(-.08, .08), rnd.uniform(.02, .2)],
                              [d, d*1.08, .7], rnd.choice([RED, DARK, "#b8172e", "#d42a3c"])))
            k += 1
    def place(n, kids): return turned(n, kids, [-28, -20, 0], [3.1, 3.4, 1.7])
    fruit = w + [place("half", half), place("half_crown", [crown("c2", [.4, R*.93, -1.6], [-24, 0, -18], .8)])]
    loose = [ball(f"l{i}", [x, .36, z], [.85, .72, .7], "#c41b30") for i, (x, z) in enumerate([(1.3, 4.3), (2.0, 4.55), (2.72, 4.35)])]
    loose += [tube("juice", [1.0, .07, 4.3], [3.0, .07, 4.4], .1, "#c41b30"), tube("juice2", [2.7, .09, 4.3], [3.2, 1.0, 3.2], .12, "#c41b30")]
    emit("pomegranate", "A whole red pomegranate with its crown beside a cut half full of ruby seeds in pale pith.",
         "pomegranate", ["pomegranates", "pomegranate seeds", "cut pomegranate"], {"Fruit": "fruit", "Fruit_seeds": "fruit"},
         [cm("Fruit", fruit, .4, k=.95), cm("Fruit_seeds", [place("seeds", seeds)] + loose, .2, k=.95)])


# ------------------------------------------------------------------ star fruit
def star_fruit():
    Y, Y2, EDGE, FL, FL2 = "#f8c81a", "#ffd92e", "#b9c22c", "#ffe566", "#fff2a6"
    L_ = 11.6
    ribs = []
    for i, a in enumerate((8, 80, 152, 224, 296)):
        u = math.radians(a)
        ribs.append(turned(f"rib{i}", [ball("fin", [0, 1.45, 0], [L_, 3.4, 1.75], Y if i % 2 else Y2, blend=0),
                                       spl("edge", [(-4.9, 2.1, 0, .14), (-2.6, 2.95, 0, .24), (.8, 3.1, 0, .26), (4.3, 2.4, 0, .15)], EDGE, blend=.3)], [a, 0, 0]))
    whole = [ball("core", [0, 0, 0], [10.6, 3.2, 3.2], Y)] + [{**r, "blend": .45} for r in ribs]
    whole += [ball("stem", [-5.55, 0, 0], [.75, .9, .9], "#7c6a24", blend=.2), ball("tip", [5.6, 0, 0], [.7, .7, .7], "#a2a82a", blend=.3)]
    body = turned("whole", whole, [0, 24, 2], [-1.5, 3.05, -1.3])
    def star(c, r, w, z0=0, z1=1):
        kids = []
        for i in range(5):
            a = math.radians(90 + i*72)
            kids.append(tube(f"arm{i}", [0, 0, 0], [r*math.cos(a), r*math.sin(a), 0], w, c, cone=.72, blend=.25))
            kids.append(ball(f"tip{i}", [r*.93*math.cos(a), r*.93*math.sin(a), 0], w*.66, c, blend=.3))
        return kids
    thick = 1.15
    slab = lambda c, t=thick: box("slab", [0, 0, 0], [14, 14, t], c, mode="intersect", round=.0)
    slice_ = [grp("skin", star(Y, 3.9, 1.55) + [slab(Y)]),
              grp("flesh", star(FL, 3.45, 1.18) + [slab(FL, thick + .14)]),
              cyl("centre", [0, 0, 0], .85, thick + .22, FL2, axis="z", round=.3)]
    for i in range(5):
        a = math.radians(90 + i*72)
        slice_.append(tube(f"vein{i}", [0, 0, thick/2 + .03], [2.5*math.cos(a), 2.5*math.sin(a), thick/2 + .03], .16, FL2, cone=.6))
        b = a + math.radians(36)
        slice_.append(turned(f"pip{i}", [ball("p", [1.05, 0, 0], [.85, .28, .2], "#b08a20")], [0, 0, math.degrees(b)], [0, 0, thick/2 + .08]))
    sl = turned("slice", slice_, [-16, -8, 3], [3.3, 3.3, 2.2])
    emit("star_fruit", "A whole ribbed yellow star fruit with a star-shaped slice leaning against it.",
         "star_fruit", ["starfruit", "carambola", "star fruit slice"], {"Fruit": "fruit"}, [cm("Fruit", [body, sl], .35)])


# ------------------------------------------------------------------ sweet potato
def sweet_potato():
    SK, SK2, EYE, END = "#c0603e", "#d27a50", "#8a3c28", "#d8ad7a"
    body = [lathe("root", [0, 0, 0], [[.45, -9.3], [1.15, -8.4], [2.3, -6.6], [3.55, -3.8], [3.95, -.6], [3.9, 2.0], [3.35, 5.0], [2.2, 7.4], [1.1, 8.7], [.55, 9.5]], SK),
            ball("belly", [.45, -1.2, .1], [7.6, 9.5, 7.6], SK, blend=1.6),
            ball("hip", [-.35, 3.4, -.15], [6.8, 7.0, 6.8], SK, blend=1.6)]
    parts = [grp("body", body)]
    skin = lambda c: [lathe("root", [0, 0, 0], [[.55, -9.35], [1.25, -8.4], [2.42, -6.6], [3.67, -3.8], [4.07, -.6], [4.02, 2.0], [3.47, 5.0], [2.32, 7.4], [1.2, 8.7], [.6, 9.55]], c),
                      ball("belly", [.45, -1.2, .1], [7.84, 9.74, 7.84], c, blend=1.6), ball("hip", [-.35, 3.4, -.15], [7.04, 7.24, 7.04], c, blend=1.6)]
    parts.append(clip("light", [ball("a", [-2.5, -2, 3], [4, 8, 3.4], SK2), ball("b", [2.8, 3.5, 2.4], [3.4, 5.5, 4], SK2, blend=.8)], skin(SK2)))
    eyes = []
    rnd = random.Random(5)
    for i, (y, a) in enumerate([(-5.8, 20), (-3.6, 75), (-1.5, -5), (.2, 55), (1.9, 100), (3.2, 15), (5.3, 70), (-2.6, 160), (2.4, 215), (-4.4, 280), (4.4, 300), (.8, 140)]):
        u = math.radians(a)
        eyes.append(turned(f"eye{i}", [ball("dash", [0, 0, 4.0], [1.5, .34, 2.2], EYE)], [0, a, rnd.uniform(-14, 14)], [0, y, 0]))
    parts.append(clip("eyes", eyes, skin(EYE)))
    parts.append(tube("tail", [0, 9.2, 0], [.25, 10.25, .1], .42, END, round=.4))
    parts.append(tube("stub", [0, -9.0, 0], [-.1, -9.75, 0], .5, "#a8603e", round=.4))
    w = [turned("lying", [turned("flat", parts, [0, 0, -84])], [0, 22, 0], [0, 4.25, 0])]
    emit("sweet_potato", "A plump reddish-skinned sweet potato, tapering to both ends, with small dark eyes.",
         "sweet_potato", ["sweet potatoes", "yam", "kumara"], {"Vegetable": "vegetable"}, [cm("Vegetable", w, .75)])


# ------------------------------------------------------------------ tiramisu
def tiramisu():
    CR, CR2, SP, SP2, SP3, CO, CO2 = "#fdf1d2", "#fff6de", "#c98a3e", "#dda454", "#a86a2a", "#7a3a1c", "#8e4822"
    rnd = random.Random(11)
    W, D = 8.6, 7.6
    cream = [box("block", [0, 3.15, 0], [W, 5.1, D], CR, round=.12)]
    cream += [ball(f"soft{i}", [x, 4.45, z], [2.6, 1.1, 2.6], CR2, blend=.4) for i, (x, z) in enumerate([(-3.1, 2.7), (.3, 2.9), (3.2, 2.5), (3.2, -1), (-3.2, -1), (0, -2.7)])]
    sponge = []
    for li, y in enumerate((1.25, 3.45)):
        sponge.append(box(f"core{li}", [0, y - .15, 0], [W + .06, .85, D + .06], SP, round=.1))
        for s in (1, -1):
            for i in range(4):
                x = -3.1 + i*2.08 + rnd.uniform(-.15, .15)
                sponge.append(ball(f"f{li}{s}{i}", [x, y + rnd.uniform(-.05, .15), s*(D/2 - .45)], [2.3, 1.35 + rnd.uniform(-.15, .2), 1.15], (SP2, SP)[(i + li) % 2], blend=.15))
            for i in range(3):
                z = -2.4 + i*2.4 + rnd.uniform(-.15, .15)
                sponge.append(ball(f"s{li}{s}{i}", [s*(W/2 - .45), y + rnd.uniform(-.05, .15), z], [1.15, 1.35 + rnd.uniform(-.15, .2), 2.4], (SP2, SP)[(i + li) % 2], blend=.15))
    soak = [box(f"soak{li}", [0, y - .45, 0], [W + .34, .22, D + .34], SP3, round=.3) for li, y in enumerate((1.25, 3.45))]
    cocoa = [box("dust", [0, 5.8, 0], [W + .1, .62, D + .1], CO, round=.35)]
    for i in range(14):
        cocoa.append(ball(f"mound{i}", [rnd.uniform(-3.2, 3.2), 5.9, rnd.uniform(-2.7, 2.7)], [rnd.uniform(2, 3), rnd.uniform(.55, .75), rnd.uniform(1.8, 2.6)], CO if i % 3 else CO2, blend=.35))
    spots = [ball(f"d{i}", [x, .5, z], [d, .14, d*.8], CO2) for i, (x, z, d) in enumerate(
        [(5.0, 2.6, 1.0), (5.7, 1.0, .5), (4.2, 4.6, .6), (2.3, 4.9, .9), (-.6, 5.0, .45), (-3.8, 4.4, .55), (-5.3, 2.2, .4), (5.2, -2.2, .7), (3.4, 5.4, .35), (6.2, 2.9, .35), (1.0, 5.8, .35), (-5.5, -1.5, .45)])]
    spots.append(ball("edge", [3.0, .5, 3.3], [3.8, .14, 1.8], CO2))
    spot = lambda kids: turned("piece", kids, [0, -30, 0])
    emit("tiramisu", "A square of tiramisu with layers of soaked sponge fingers and cream under a cocoa top, on a white plate dusted with cocoa.",
         "tiramisu", ["tiramisu slice", "italian dessert", "coffee cake dessert"], {"Ceramic": "porcelain", "Cream": "food", "Sponge": "bread", "Cocoa": "chocolate"},
         [cm("Ceramic", plate(8.4, "#f2eee6"), .3), cm("Cream", [spot(cream)], .6), cm("Sponge", [spot(sponge + soak)], .85), cm("Cocoa", [spot(cocoa)] + spots, .95)])


# ------------------------------------------------------------------ turnip
def turnip():
    W, P, P2, ST, ST2, LF, LF2, ROOT_ = "#f7eeda", "#a04c96", "#b96fae", "#b6d066", "#cfe08a", "#579a2c", "#72b23a", "#ead9b0"
    def body(c, g=0):
        return [ball("b", [0, 0, 0], [11.4 + g, 9.8 + g, 11.0 + g], c), ball("top", [0, 1.6, 0], [8.4 + g, 7.6 + g, 8.2 + g], c, blend=1.2),
                ball("low", [0, -3.3, 0], [5.4 + g, 4.2 + g, 5.4 + g], c, blend=1.6)]
    bulb = [grp("body", body(W))]
    bulb.append(clip("purple", [box("cap", [0, 6.4, 0], [16, 10, 16], P), ball("drip1", [-3, 1.4, 4.6], [4.2, 3.6, 4], P), ball("drip2", [3.4, .9, 3.8], [3.4, 4.4, 4], P), ball("drip3", [1.0, 1.0, -5], [5, 3.4, 4], P)], body(P, .14)))
    bulb.append(clip("blush", [ball("b1", [-2.2, 2.6, 4.4], [2.6, 2.0, 3], P2), ball("b2", [3.6, 3.4, 2.4], [3, 1.6, 3], P2)], body(P2, .2)))
    bulb.append(ball("scar", [0, 4.85, 0], [3.6, 1.2, 3.6], "#9a8a50", blend=.5))
    tilt = turned("bulb", bulb, [0, 0, -18], [0, 5.3, 0])
    root = spl("taproot", [(-1.3, 1.6, .3, 1.05), (-4.6, .75, 1.4, .6), (-7.8, .42, 1.2, .34), (-11.2, .3, 2.4, .22)], ROOT_, blend=.7)
    hairs = [spl(f"hair{i}", p, "#dcc894") for i, p in enumerate([[(-6.2, .55, 1.3, .17), (-7.0, .25, 2.6, .12)], [(-8.4, .4, 1.3, .16), (-9.6, .2, .2, .11)], [(-4.6, .75, 1.4, .18), (-5.3, .22, .1, .11)]])]
    stalks, leaves = [], []
    top = (1.45, 9.7, 0)
    def leaf(n, at, rot, s):
        kids = [ball("blade", [0, 1.2*s, 0], [2.2*s, 3.6*s, .55], LF)]
        for i, (x, y, w, h, a) in enumerate([(-1.05, .7, 1.6, 1.25, 30), (1.05, .8, 1.6, 1.25, -30), (-1.2, 2.0, 1.7, 1.3, 40), (1.2, 2.1, 1.7, 1.3, -40), (0, 3.0, 1.6, 1.7, 0)]):
            kids.append(turned(f"lobe{i}", [ball("l", [0, 0, 0], [w*s, h*s, .5], LF2 if i % 2 else LF, blend=0)], [(-1)**i*10, 0, a], [x*s, y*s, 0]))
        kids.append(tube("rib", [0, -.8*s, .2], [0, 3.1*s, .2], .17*s, ST2, cone=.5))
        return turned(n, kids, rot, at)
    for i, (mid, end, rot, s) in enumerate([((.9, 12.4, .2), (-.8, 14.4, .4), (0, 10, 24), 1.05), ((2.8, 12.6, .4), (3.1, 15.2, .9), (6, -10, -6), 1.2),
                                            ((3.6, 11.4, -.3), (6.4, 13.0, -.4), (-4, 0, -52), 1.1), ((2.0, 11.8, -1.4), (2.0, 13.8, -2.8), (-26, 0, 4), .95)]):
        stalks.append(spl(f"stalk{i}", [top + (.62,), mid + (.45,), end + (.26,)], ST))
        leaves.append(leaf(f"leaf{i}", end, rot, s))
    emit("turnip", "A round turnip, purple on top and cream below, lying tilted with a curling tap root and a bunch of frilly leaves.",
         "turnip", ["turnips", "swede", "purple top turnip"], {"Vegetable": "vegetable", "Leaf": "leaf"},
         [cm("Vegetable", [tilt, root] + hairs, .55, k=1.0), cm("Leaf", stalks + leaves, .65)])


# ------------------------------------------------------------------ baguette
def baguette():
    C, C2, LT, DK, CRUMB = "#d98e36", "#e8a94e", "#f4cc7e", "#a85c1c", "#f6d695"
    prof = [[.6, -30], [2.2, -29.4], [3.2, -27.6], [3.65, -23], [3.8, -10], [3.9, 2], [3.75, 16], [3.55, 24], [3.05, 28], [2.0, 29.8], [.6, 30.4]]
    skin = lambda c, g=0: turned("sk", [lathe("loaf", [0, 0, 0], [[r + g, h] for r, h in prof], c)], [0, 0, -90], [0, 3.6, 0])
    loaf = [turned("loaf", [lathe("loaf", [0, 0, 0], prof, C)], [0, 0, -90], [0, 3.6, 0]), box("sole", [0, -5, 0], [80, 10, 20], DK, mode="sub")]
    loaf.append(clip("top_gold", [box("t", [0, 9.4, 0], [56, 6, 5.4], C2, round=.6), ball("g1", [-12, 6, 3], [14, 3, 3], C2), ball("g2", [14, 6, -3], [12, 3, 3], C2)], [skin(C2, .07)]))
    slashes, ears = [], []
    for i, x in enumerate((-19.5, -6.5, 6.5, 19.5)):
        # a bite out of the crust, running aslant along the top
        slashes.append(turned(f"cut{i}", [ball("bite", [0, 0, 0], [13.6, 2.3, 2.9], CRUMB)], [0, 17, 0], [x, 7.75, 0]) | {"mode": "sub"})
        ears.append(spl(f"ear{i}", [(x - 6.4, 6.6, 1.55, .25), (x - 2.6, 7.6, -.35, .62), (x + 2.4, 7.55, -1.75, .6), (x + 6.4, 6.6, -2.0, .22)], C2, blend=.55))
        ears.append(spl(f"crust{i}", [(x - 5.0, 7.15, .9, .16), (x - 1.8, 7.95, -.55, .3), (x + 2.2, 7.9, -1.85, .28), (x + 5.0, 7.1, -2.2, .14)], DK, blend=.25))
        ears.append(turned(f"crumb{i}", [ball("c", [0, 0, 0], [8.0, .55, 1.3], LT)], [0, 17, 0], [x + .2, 6.68, .15]))
    w = [turned("bag", loaf[:2] + [loaf[2]] + slashes + ears, [0, 30, 0])]
    emit("baguette", "A long golden French baguette with four slanted scores opening to pale crumb under crisp ears.",
         "baguette", ["french bread", "french stick", "stick of bread"], {"Bread": "bread"}, [cm("Bread", w, .7)])


# ------------------------------------------------------------------ bread
def bread():
    C, C2, LT, DK, FL, CRUMB = "#b9692a", "#d08a3c", "#e9b766", "#8a4516", "#f3e3c4", "#e3a85a"
    def body(c, g=0):
        return [ball("dome", [0, 4.6, 0], [30 + g, 17 + g, 22 + g], c), ball("a", [-5, 4.4, .6], [21 + g, 15.4 + g, 21 + g], c, blend=2.5),
                ball("b", [6, 4.2, -.5], [19 + g, 15.2 + g, 20.4 + g], c, blend=2.5), box("floor", [0, -10, 0], [60, 20, 60], c, mode="sub")]
    loaf = [grp("body", body(C))]
    loaf.append(clip("gold", [ball("t", [0, 14, 0], [20, 7, 13], C2), ball("t2", [-9, 8, 7], [8, 6, 7], C2)], body(C2, .14)))
    # flour: arcs on the right shoulder, a soft dusting on the left
    arcs = []
    for i, R in enumerate((4.2, 6.0, 7.8, 9.6)):
        arcs.append(grp(f"arc{i}", [cyl("o", [0, 0, 0], R + .3, 30, FL), cyl("i", [0, 0, 0], R - .1, 32, FL, mode="sub"),
                                    box("half", [-6, 0, 0], [12, 34, 26], FL, mode="intersect")], at=[15.5, 8, 2.5]))
    loaf.append(clip("flour_arcs", arcs, body(FL, .22)))
    loaf.append(clip("flour_left", [ball("p1", [-12, 7.5, 6], [6, 4, 5], "#dcb47c"), ball("p2", [-10, 11.5, -5], [5, 3, 4], "#dcb47c"), ball("p3", [-13.6, 5, 2], [3, 5, 4], "#dcb47c")], body("#dcb47c", .18)))
    cut = turned("score", [ball("bite", [0, 0, 0], [30, 5.6, 7.4], CRUMB)], [-14, 20, 0], [-.5, 13.6, .7]) | {"mode": "sub"}
    ear = spl("ear", [(-13.2, 9.2, 3.4, .45), (-8, 12.7, -.2, 1.25), (-1, 14.0, -2.6, 1.45), (7, 12.7, -5.0, 1.15), (12.0, 10.0, -5.6, .4)], C2, blend=1.0)
    lip = spl("lip", [(-11.0, 10.4, 2.0, .3), (-6, 12.9, -.3, .65), (0, 13.9, -2.2, .72), (6, 12.9, -3.9, .55), (10.4, 10.9, -4.4, .25)], DK, blend=.5)
    crumbs = []
    rnd = random.Random(2)
    for i in range(12):
        x = -10 + i*1.8
        crumbs.append(ball(f"crag{i}", [x, 11.6 - (x/10)**2*1.9 + rnd.uniform(-.2, .3), .8 - x*.22 + rnd.uniform(-1.1, 1.1)],
                           [rnd.uniform(3, 4.2), rnd.uniform(1.0, 1.7), rnd.uniform(2, 3)], rnd.choice([LT, CRUMB, "#d89646"]), blend=.55, rotate=[0, 20, rnd.uniform(-14, 14)]))
    w = [turned("boule", loaf + [cut, grp("crags", crumbs), ear, lip], [0, 28, 0])]
    emit("bread", "A round crusty sourdough loaf, scored open along the top with a raised ear and rings of flour on one side.",
         "bread", ["loaf of bread", "loaf", "sourdough", "boule"], {"Bread": "bread"}, [cm("Bread", w, .8)])


# ------------------------------------------------------------------ butter
def butter():
    D, BU, BU2 = "#eef0ee", "#ffe78a", "#fff0ac"
    dish = [box("slab", [0, 1.15, 0], [18.6, 2.3, 11.0], D, round=.55),
            box("foot", [0, .35, 0], [16.6, .7, 9.0], D, round=.2),
            box("well", [0, 2.45, 0], [16.2, 2.4, 8.6], D, round=.7, mode="sub"),
            grp("lip", [box("o", [0, 2.05, 0], [19.0, .5, 11.4], D, round=.6), box("i", [0, 2.05, 0], [17.3, 2, 9.7], D, round=.55, mode="sub")])]
    stick = [box("block", [0, 3.55, 0], [11.6, 4.6, 5.6], BU, round=.13),
             box("top", [.1, 5.45, 0], [11.3, .9, 5.35], BU2, round=.4, blend=.3),
             ball("soft", [3.0, 5.65, .8], [4.0, .5, 2.4], BU2, blend=.3),
             ball("soft2", [-3.4, 5.65, -.6], [3.4, .45, 2.6], BU2, blend=.3)]
    w = lambda kids: [turned("t", kids, [0, 26, 0])]
    emit("butter", "A pale yellow block of butter on a long white ceramic butter dish with a raised rim.",
         "butter", ["butter dish", "stick of butter", "butter block"], {"Ceramic": "porcelain", "Butter": "butter"},
         [cm("Ceramic", w(dish), .2), cm("Butter", w(stick), .45)])


# ------------------------------------------------------------------ cheese slice
def cheese_slice():
    Y, FACE, HOLE, RIND, TOP = "#ffd55a", "#ffda66", "#e8ac30", "#eca62a", "#ffe080"
    R, H, half = 10.6, 5.6, 19.0
    def sector(c, r, y0, y1):
        out = [cyl("round", [0, (y0 + y1)/2, 0], r, y1 - y0, c, round=.04)]
        for i, s in enumerate((1, -1)):
            out.append(turned(f"side{i}", [box("h", [0, 0, s*12], [40, 24, 24], c)], [0, s*half, 0], [0, (y0 + y1)/2, 0]) | {"mode": "intersect"})
        return out
    # tip at -x, rind at +x; the +half face looks to the front
    u = (math.cos(math.radians(half)), math.sin(math.radians(half)))
    def on_face(t, y, s=1): return [t*u[0], y, s*t*u[1]]
    holes = [ball(f"h{i}", on_face(t, y), d, HOLE) for i, (t, y, d) in enumerate(
        [(3.4, 3.1, 1.5), (5.4, 2.3, 1.9), (7.5, 3.4, 2.1), (6.0, 4.6, .8), (8.9, 1.6, 1.0), (4.6, .9, .9), (9.2, 4.4, .75), (2.0, 1.7, .9), (7.0, .6, .6)])]
    holes += [ball(f"t{i}", [x, H + d*.18, z], d, HOLE) for i, (x, z, d) in enumerate(
        [(4.0, .5, 1.1), (6.3, -.9, .8), (7.8, 1.2, 1.3), (9.0, -1.6, .7), (5.6, 1.6, .7)])]
    holes += [ball(f"e{i}", on_face(t, y), d, HOLE) for i, (t, y, d) in enumerate([(1.5, 4.6, 1.3), (1.3, 1.4, 1.4)])]
    holes += [ball(f"b{i}", on_face(t, y, -1), d, HOLE) for i, (t, y, d) in enumerate([(4.0, 2.2, 1.7), (7.0, 3.8, 1.3), (8.6, 1.8, 1.8)])]
    holes += [ball(f"rh{i}", [R*math.cos(a), y, R*math.sin(a)], d, HOLE) for i, (a, y, d) in enumerate([])]
    wedge = [grp("wedge", sector(FACE, R, 0, H)),
             grp("skin_top", sector(TOP, R - .1, H - .3, H + .04)),
             grp("rind", [grp("shell", sector(RIND, R + .1, .0, H + .08)), cyl("core", [0, H/2, 0], R - .55, H + 3, RIND, mode="sub")]),
             grp("holes", holes, mode="sub")]
    w = [turned("t", [moved("m", wedge, [-R/2 - .2, 0, 0])], [0, 14, 0])]
    emit("cheese_slice", "A wedge of holey Swiss cheese standing on its base, with a darker rind at the back.",
         "cheese_slice", ["swiss cheese", "cheese wedge", "slice of cheese", "cheese"], {"Cheese": "cheese"}, [cm("Cheese", w, .5, k=1.0)])


# ------------------------------------------------------------------ cheese wheel
def cheese_wheel():
    RIND, RIND2, TOP, IN, HOLE = "#eea838", "#f4bc52", "#f6c25c", "#ffe18a", "#dcae48"
    prof = [[14.6, 0], [16.2, .7], [17.1, 2.6], [17.35, 6.5], [17.1, 10.4], [16.2, 12.3], [14.8, 13.0]]
    def wedge(c, grow=0, r=24):
        # sector of 62 degrees opening toward the front right
        return [box("a", [12, 7, 12], [24, 30, 24], c)]
    def cutter(c, inset=0):
        kids = []
        for i, (ang, s) in enumerate(((-31, 1), (31, -1))):
            kids.append(turned(f"h{i}", [box("h", [0, 0, s*15], [60, 40, 30], c)], [0, ang, 0], [0, 7, 0]) | ({} if i == 0 else {"mode": "intersect"}))
        kids.append(box("front", [20, 7, 0], [40, 40, 60], c, mode="intersect"))
        return grp("cut", kids)
    body = [lathe("wheel", [0, 0, 0], prof, RIND)]
    body.append(clip("top", [cyl("t", [0, 13, 0], 15.0, 1.4, TOP)], [lathe("s", [0, 0, 0], [[r + .08, h + (.08 if h > 12 else 0)] for r, h in prof], TOP)]))
    spots = []
    rnd = random.Random(8)
    for i in range(12):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(3, 13)
        spots.append(ball(f"p{i}", [r*math.cos(a), 13.1, r*math.sin(a)], [rnd.uniform(1.5, 4), .5, rnd.uniform(1.2, 3)], "#fad488"))
    for i in range(7):
        a = rnd.uniform(1.6, 5.6)
        spots.append(ball(f"q{i}", [17.2*math.sin(a), rnd.uniform(3, 10), 17.2*math.cos(a)], [rnd.uniform(1.5, 3), rnd.uniform(1, 2.6), rnd.uniform(1.5, 3)], "#f8c964"))
    dust = clip("dust", spots, [lathe("s", [0, 0, 0], [[r + .12, h + (.12 if h > 12 else 0)] for r, h in prof], "#f9ce78")])
    wheel = [grp("body", body), dust]
    turn = -55   # the cut sector opens toward +z, a little to the right
    wheel.append(turned("gap", [cutter(IN)], [0, turn, 0]) | {"mode": "sub"})
    holes = []
    for s, ang in ((1, -31), (-1, 31)):
        u = math.radians(ang)
        d = (math.cos(u), -math.sin(u))
        pts = [(5.0, 8.6, 1.0), (8.4, 4.6, .8), (11.0, 8.2, .75), (7.0, 2.6, .6), (13.0, 5.4, .9), (3.0, 4.6, .65), (10.4, 10.6, .55)]
        for i, (t, y, dia) in enumerate(pts[s < 0:]):
            holes.append(ball(f"h{s}{i}", [t*d[0], y, t*d[1]], dia*1.15, HOLE))
    wheel.append(turned("holes", holes, [0, turn, 0]) | {"mode": "sub"})
    emit("cheese_wheel", "A whole wheel of golden cheese with rounded waxed rind and one wedge cut out, showing the pale paste with small holes.",
         "cheese_wheel", ["wheel of cheese", "cheese", "gouda"], {"Cheese": "cheese"}, [cm("Cheese", wheel, .6)])


# ------------------------------------------------------------------ maple syrup
def maple_syrup():
    SY, SY2, GL, CK = "#a8480c", "#c9691a", "#dfe9ea", "#cf9e54"
    body = [grp("belly", [ball("e", [0, 6.2, 0], [11.2, 13.4, 7.0], SY),
                          box("floor", [0, -5, 0], [20, 10, 20], SY, mode="sub"),
                          box("top", [0, 16.2, 0], [20, 10, 20], SY, mode="sub")]),
            cyl("foot", [0, .55, 0], 3.2, 1.1, SY2, round=.35, blend=.4),
            ball("glint", [0, 1.0, 0], [8.0, 1.0, 5.6], SY2, blend=.3),
            lathe("shoulder", [0, 12.4, 0], [[2.7, -1.6], [2.0, -.3], [1.75, .9]], SY, blend=.7),
            lathe("neck", [0, 14.6, 0], [[1.75, -1.5], [1.65, .0], [1.65, 1.9]], GL),
            cyl("fill", [0, 13.6, 0], 1.82, .7, SY2, round=.4),
            cyl("lip", [0, 16.5, 0], 2.05, .65, GL, round=.7),
            torus("handle", [2.45, 14.2, 0], 1.45, .42, GL)]
    cork = [lathe("cork", [0, 17.8, 0], [[1.7, -1.3], [1.95, -.8], [2.1, .9], [1.95, 1.15]], CK),
            cyl("top", [0, 18.9, 0], 1.9, .2, "#dcb066")]
    emit("maple_syrup", "A flat oval glass flask of amber maple syrup with a little ring handle at the neck and a cork stopper.",
         "maple_syrup", ["syrup", "maple syrup bottle", "syrup jug"], {"Clear_glass": "clear_glass", "Cork": "cork"},
         [cm("Clear_glass", body, .06, .1), cm("Cork", cork, .9)], hollow=("Clear_glass",),
         sockets={"syrup": {"for": "juice", "at": [0, 13.9, 0], "size": 3.0}},
         parts={"cork": {"layers": ["Cork"], "joint": "loose"}})


# ------------------------------------------------------------------ jars
def jar_prof(g=0):
    return [[3.3 + g, 0], [4.15 + g, .35], [4.55 + g, 1.4], [4.45 + g, 2.0], [4.6 + g, 2.6], [4.6 + g, 9.3], [4.45 + g, 10.0], [3.85 + g, 10.9], [3.8 + g, 11.4]]


def mayonnaise():
    MA, LID, LID2 = "#f6e9bc", "#f3e8c0", "#fff4d0"
    glass = [lathe("jar", [0, 0, 0], jar_prof(), MA), cyl("neck", [0, 11.6, 0], 3.75, .9, "#e8e4cc"),
             torus("bead", [0, 2.0, 0], 4.36, .14, MA, axis="y")]
    inside = [lathe("mayo", [0, 0, 0], [[3.0, .4], [4.25, 1.6], [4.3, 9.4], [3.5, 10.8], [3.3, 11.2]], "#f8ecc0")]
    lid = [cyl("lid", [0, 12.65, 0], 4.3, 1.9, LID, round=.16),
           cyl("recess", [0, 13.75, 0], 3.75, .5, LID, mode="sub"),
           cyl("button", [0, 13.42, 0], 3.3, .2, LID2, round=.3),
           cyl("edge", [0, 11.85, 0], 4.42, .36, LID2, round=.6)]
    emit("mayonnaise", "A closed glass jar of creamy mayonnaise with a cream painted screw lid.",
         "mayonnaise", ["mayo", "jar of mayonnaise", "mayonnaise jar"], {"Clear_glass": "clear_glass", "Food": "food", "Steel_lid": "steel"},
         [cm("Clear_glass", glass, .1, .05), cm("Food", inside, .6), cm("Steel_lid", lid, .35, .1)], hollow=("Clear_glass", "Steel_lid"),
         parts={"lid": {"layers": ["Steel_lid"], "joint": "loose"}})


def peanut_butter():
    PB, PB2, PB3, GL = "#c9853a", "#dc9c4c", "#b4722c", "#e6ddd0"
    glass = [grp("jar", [lathe("o", [0, 0, 0], jar_prof(), PB), cyl("neck", [0, 11.9, 0], 3.8, 1.6, GL),
                         cyl("mouth", [0, 12.4, 0], 3.45, 3.4, "#d8b078", mode="sub")]),
             torus("thread1", [0, 11.75, 0], 3.8, .17, GL, axis="y"), torus("thread2", [0, 12.3, 0], 3.8, .17, GL, axis="y"),
             torus("lip", [0, 12.75, 0], 3.66, .2, "#f2efe8", axis="y"),
             torus("bead", [0, 2.0, 0], 4.36, .14, PB, axis="y")]
    paste = [cyl("top", [0, 10.9, 0], 3.55, 1.6, PB, round=.2)]
    paste += [torus("ridge", [0, 11.7, 0], 2.25, .55, PB2, axis="y", blend=.4),
              spl("swirl", [(2.3, 11.8, .2, .65), (0, 11.95, 1.7, .75), (-1.55, 12.15, 0, .75), (0, 12.4, -1.05, .7), (.8, 12.65, 0, .6), (0, 13.0, .2, .45), (-.7, 13.55, .1, .12)], PB2, blend=.45),
              spl("fold", [(1.8, 11.75, -1.3, .25), (.2, 11.9, -2.3, .3), (-1.9, 11.75, -1.2, .2)], PB3, blend=.3)]
    emit("peanut_butter", "An open glass jar full of peanut butter, the paste whipped into a swirl above the threaded mouth.",
         "peanut_butter", ["jar of peanut butter", "peanut butter jar", "pb"], {"Clear_glass": "clear_glass", "Food": "food"},
         [cm("Clear_glass", glass, .1, .05), cm("Food", paste, .45)], hollow=("Clear_glass",))


# ------------------------------------------------------------------ milk glass
def milk_glass():
    GL, GL2, MK, MK2 = "#d9e8ee", "#f4fbfd", "#f6f4ea", "#fffdf4"
    def outer(c): return lathe("wall", [0, 0, 0], [[3.05, 0], [3.3, .3], [3.55, 3.0], [4.05, 9.0], [4.45, 13.0]], c)
    def bore(c, **k): return lathe("inside", [0, 0, 0], [[2.6, 1.3], [3.0, 1.75], [3.28, 3.4], [3.78, 9.0], [4.2, 13.6]], c, mode="sub", **k)
    glass = [grp("glass", [outer(GL), bore(GL2)]),
             grp("milky", [outer(MK), lathe("skin_fat", [0, 0, 0], [[3.02, 1.7], [3.62, 3.0], [4.04, 8.0], [4.2, 10.6]], MK), bore(MK2),
                           box("fill", [0, 6.1, 0], [12, 9.2, 12], MK, mode="intersect")]),
             torus("lip", [0, 13.0, 0], 4.32, .15, "#f4fbfd", axis="y")]
    emit("milk_glass", "A tapered drinking glass with a thick base, tinted milk white up to the fill line.",
         "milk_glass", ["glass of milk", "milk", "milk in a glass"], {"Clear_glass": "clear_glass"},
         [cm("Clear_glass", glass, .08, .05)], sockets={"milk": {"for": "milk", "at": [0, 10.7, 0], "size": 7.8}})


# ------------------------------------------------------------------ olive oil
def olive_oil():
    OIL, OIL2, DEEP, GL, CK = "#a89408", "#d2bc14", "#7c6c08", "#d6e2d4", "#c8955a"
    def body(c):
        return [box("sq", [0, 10.4, 0], [8.2, 20.8, 8.2], c, round=.13),
                lathe("shoulder", [0, 0, 0], [[4.6, -.1], [5.6, 1.0], [5.6, 14.4], [5.0, 16.2], [3.9, 17.8], [2.4, 19.0], [1.7, 19.6]], c, mode="intersect")]
    glass = [grp("body", body(OIL)),
             box("foot", [0, 1.0, 0], [8.35, 1.4, 8.35], OIL2, round=.25),
             grp("panels", [box("p", [0, 8.4, 4.1], [4.9, 11.2, .24], DEEP, round=.3)], repeat=rad(4, 0, "y")),
             grp("glints", [box("g", [-1.5, 8.4, 4.2], [.55, 10.4, .2], OIL2, round=.6)], repeat=rad(4, 0, "y")),
             lathe("neck", [0, 21.4, 0], [[2.2, -2.6], [1.65, -1.6], [1.55, .5], [1.6, 2.8]], GL),
             cyl("fill", [0, 19.4, 0], 1.98, .5, OIL2, round=.4),
             cyl("collar", [0, 23.4, 0], 1.95, .4, "#eef4ea", round=.6),
             cyl("lip", [0, 24.3, 0], 2.05, .7, "#eef4ea", round=.55)]
    cork = [lathe("cork", [0, 25.8, 0], [[1.5, -1.6], [1.68, -1.0], [1.95, 1.25], [1.8, 1.45]], CK),
            clip("grain", [ball("a", [1.6, 26.2, .8], 1.0, "#a8733c"), ball("b", [-.8, 25.4, 1.6], .8, "#a8733c"), ball("c", [.2, 27.2, -.5], 1.0, "#a8733c"), ball("d", [-1.6, 26.6, -.4], .8, "#a8733c")],
                 [lathe("s", [0, 25.8, 0], [[1.56, -1.6], [1.74, -1.0], [2.01, 1.25], [1.86, 1.52]], "#a8733c")])]
    emit("olive_oil", "A square glass bottle of golden green olive oil with sloping shoulders, a long clear neck and a cork.",
         "olive_oil", ["bottle of olive oil", "cooking oil", "oil bottle"], {"Clear_glass": "clear_glass", "Cork": "cork"},
         [cm("Clear_glass", glass, .06, .1), cm("Cork", cork, .9)], hollow=("Clear_glass",),
         sockets={"oil": {"for": "oil", "at": [0, 19.3, 0], "size": 3.0}},
         parts={"cork": {"layers": ["Cork"], "joint": "loose"}})


# ------------------------------------------------------------------ soy sauce
def soy_sauce():
    SOY, SOY2, GL, RED, RED2 = "#361a0e", "#5a2c14", "#d4e2e2", "#d8281c", "#ec4432"
    glass = [lathe("belly", [0, 0, 0], [[2.9, 0], [3.5, .4], [3.65, 1.2], [3.5, 3.0], [2.7, 6.0], [1.9, 8.6], [1.62, 9.4]], SOY),
             torus("foot", [0, .75, 0], 3.45, .17, SOY2, axis="y"),
             cyl("meniscus", [0, 9.45, 0], 1.68, .3, SOY2, round=.4),
             lathe("neck", [0, 0, 0], [[1.6, 9.55], [1.4, 10.6], [1.42, 12.6], [1.6, 13.1]], GL)]
    cap = [lathe("collar", [0, 0, 0], [[1.6, 12.9], [1.85, 13.2], [2.05, 14.8], [2.1, 15.0]], RED),
           lathe("top", [0, 0, 0], [[2.3, 14.95], [2.5, 15.2], [2.4, 15.75], [1.9, 16.0]], RED2),
           tube("spout", [1.9, 15.35, 0], [3.0, 15.6, 0], .5, RED2, cone=.4, round=.3),
           tube("spout2", [-1.9, 15.35, 0], [-2.7, 15.5, 0], .45, RED2, cone=.3, round=.3),
           torus("band", [0, 13.5, 0], 1.85, .14, "#a81c14", axis="y")]
    emit("soy_sauce", "The little table bottle of soy sauce: a flaring glass flask of dark sauce with a red two-spouted cap.",
         "soy_sauce", ["soya sauce", "soy sauce bottle", "shoyu"], {"Clear_glass": "clear_glass", "Plastic": "plastic"},
         [cm("Clear_glass", glass, .06, .1), cm("Plastic", cap, .35)], hollow=("Clear_glass",),
         sockets={"sauce": {"for": "juice", "at": [0, 9.4, 0], "size": 3.0}},
         parts={"cap": {"layers": ["Plastic"], "joint": "loose"}})


# ------------------------------------------------------------------ salt pile
def salt_pile():
    W, W2, W3 = "#f7f7f5", "#ffffff", "#e6e8ea"
    rnd = random.Random(12)
    heap = [lathe("mound", [0, 0, 0], [[5.3, 0], [4.9, .35], [3.5, 1.35], [1.9, 2.75], [.85, 3.6], [.25, 3.95]], W),
            ball("lump1", [-1.4, .8, .7], [5.0, 2.6, 4.4], W, blend=.8),
            ball("lump2", [1.8, .5, -.8], [4.6, 2.0, 4.0], W, blend=.8),
            ball("lump3", [.2, 2.8, .1], [2.0, 1.8, 2.0], W, blend=.7),
            cyl("skirt", [0, .1, 0], 5.2, .2, W, round=.3)]
    def surf(r): return max(.15, float(__import__("numpy").interp(r, [0, .85, 1.9, 3.5, 4.9, 5.4], [3.95, 3.6, 2.8, 1.4, .4, .12])))
    for i in range(90):
        r = 5.4*math.sqrt((i + .5)/90); a = i*2.39996 + rnd.uniform(-.3, .3)
        d = rnd.uniform(.28, .56)
        heap.append(box(f"g{i}", [r*math.cos(a), surf(r) - .02, r*math.sin(a)], [d, d*.85, d], (W, W2, W2, W3)[i % 4], round=.25,
                        rotate=[rnd.uniform(-45, 45), rnd.uniform(0, 90), rnd.uniform(-45, 45)]))
    heap.append(box("floor", [0, -2, 0], [30, 4, 30], W, mode="sub"))
    # strays around the foot, each joined to the heap by a film of fines
    for i in range(20):
        a = i*math.tau/20 + rnd.uniform(-.12, .12); r = rnd.uniform(5.8, 6.9)
        x, z = r*math.cos(a), r*math.sin(a); d = rnd.uniform(.3, .65)
        heap.append(box(f"stray{i}", [x, d*.36, z], [d, d*.75, d], (W, W2, W3)[i % 3], round=.4, rotate=[0, rnd.uniform(0, 90), 0]))
        heap.append(tube(f"film{i}", [x*.72, .04, z*.72], [x, .04, z], .07, W3))
    emit("salt_pile", "A small cone-shaped heap of coarse white salt with stray grains around its foot.",
         "salt", ["salt pile", "pile of salt", "heap of salt"], {"Food": "food"}, [cm("Food", heap, .8, k=1.0)])


# ------------------------------------------------------------------ sugar bowl
def sugar_bowl():
    C, C2, DK, ST = "#eee3cc", "#f8f0de", "#d4c2a0", "#c9ced4"
    body = [lathe("belly", [0, 0, 0], [[3.1, 0], [3.25, .7], [2.95, .95], [4.0, 1.6], [4.85, 2.9], [5.05, 4.4], [4.75, 5.8], [3.95, 6.8], [3.7, 7.3], [3.95, 7.7]], C),
            torus("rim", [0, 7.7, 0], 3.78, .28, C2, axis="y"),
            torus("foot_line", [0, .9, 0], 2.95, .12, DK, axis="y")]
    for s, n in ((1, "right"), (-1, "left")):
        body.append(spl(f"handle_{n}", [(s*4.4, 5.9, 0, .5), (s*6.1, 6.6, 0, .52), (s*6.55, 4.9, 0, .5), (s*5.6, 3.5, 0, .46), (s*4.5, 3.2, 0, .5)], C, blend=.35))
    lid = [lathe("dome", [0, 0, 0], [[3.7, 7.85], [3.8, 8.15], [3.45, 8.55], [2.6, 9.25], [1.4, 9.75], [.5, 9.9]], C),
           cyl("neck", [0, 10.1, 0], .6, .7, C, blend=.3),
           ball("knob", [0, 10.85, 0], [2.0, 1.7, 2.0], C2, blend=.2),
           cyl("notch", [2.9, 8.6, -.9], .65, 3.0, DK, mode="sub", rotate=[0, 0, -40])]
    spoon = [tube("handle", [2.3, 7.7, -.9], [4.7, 11.2, -.9], .33, ST, cone=-.0),
             turned("paddle", [ball("p", [0, 0, 0], [1.15, 2.5, .6], ST)], [0, 0, -34], [4.9, 11.5, -.9])]
    emit("sugar_bowl", "A round cream stoneware sugar bowl with two loop handles, a knobbed lid and a silver spoon poking out.",
         "sugar_bowl", ["sugar pot", "sugar", "sugar basin"], {"Ceramic": "stoneware", "Ceramic_lid": "stoneware", "Steel": "stainless_steel"},
         [cm("Ceramic", body, .3), cm("Ceramic_lid", lid, .3), cm("Steel", spoon, .2, .9)], hollow=("Ceramic",), contents="sugar",
         parts={"lid": {"layers": ["Ceramic_lid"], "joint": "loose"}, "spoon": {"layers": ["Steel"], "joint": "loose"}})


# ------------------------------------------------------------------ tea
def tea():
    C, C2, LINE, TEA, TEA2 = "#efe7d6", "#f8f2e4", "#c49a62", "#a84a12", "#8a380c"
    saucer = plate(7.6, C, LINE)
    def outer(c): return lathe("wall", [0, 0, 0], [[2.3, .45], [2.55, 1.0], [2.4, 1.3], [3.55, 2.1], [4.25, 3.4], [4.55, 5.0], [4.65, 6.9]], c)
    def bore(c): return lathe("inside", [0, 0, 0], [[1.6, 1.7], [2.9, 2.3], [3.8, 3.5], [4.12, 5.0], [4.25, 7.4]], c, mode="sub")
    cup = [grp("cup", [outer(C), bore(C2)]),
           grp("stain", [outer(TEA), bore(TEA), box("below", [0, 0, 0], [14, 11.4, 14], TEA, mode="intersect")]),
           torus("lip", [0, 6.9, 0], 4.45, .17, LINE, axis="y"),
           spl("handle", [(4.3, 5.9, 0, .46), (6.1, 6.0, 0, .48), (6.5, 4.4, 0, .46), (5.4, 3.0, 0, .42), (3.9, 2.7, 0, .48)], C, blend=.35)]
    slice_ = turned("lemon", [lemon("slice", 2.5, .75)], [-52, -18, 0], [-3.5, 2.45, 4.6])
    th = "#f4eee0"
    string = [spl("string", [(-1.8, 3.0, -.6, .12), (-3.6, 6.3, -1.6, .12), (-4.75, 7.15, -2.1, .12), (-5.3, 5.6, -2.3, .12), (-5.7, 3.6, -2.4, .12)], th)]
    tag = [turned("tag", [box("card", [0, -1.0, 0], [2.0, 2.3, .26], "#e9d8a8", round=.12), box("band", [0, -1.15, 0], [1.3, 1.1, .32], "#b8602c")], [0, -35, -6], [-5.72, 3.75, -2.4])]
    emit("tea", "A cream cup on a saucer with a lemon slice; a tea bag string hangs over the rim to a blank paper tag.",
         "tea", ["cup of tea", "teacup", "hot tea", "tea cup"], {"Ceramic": "porcelain", "Fruit": "fruit", "Cotton": "cotton", "Paper": "paper"},
         [cm("Ceramic", saucer + cup, .25), cm("Fruit", [slice_], .45), cm("Cotton", string, .9), cm("Paper", tag, .8)],
         sockets={"drink": {"for": "water", "at": [0, 5.7, 0], "size": 8.2}, "steam": {"for": "steam", "at": [0, 7.2, 0], "size": 5.0}})


# ------------------------------------------------------------------ water glass
def water_glass():
    GL, GL2, LO, ICE, ICE2 = "#cfdfe6", "#e8f4f8", "#b6cdd8", "#dcf0f8", "#f4fcff"
    def outer(c): return lathe("wall", [0, 0, 0], [[2.95, 0], [3.2, .35], [3.5, 3.0], [4.0, 9.0], [4.4, 13.4]], c)
    glass = [grp("glass", [outer(GL), lathe("inside", [0, 0, 0], [[2.6, 1.7], [2.95, 2.1], [3.22, 3.4], [3.74, 9.0], [4.16, 14.0]], GL2, mode="sub")]),
             torus("lip", [0, 13.4, 0], 4.27, .15, "#f4fbfd", axis="y"),
             grp("base", [outer(LO), box("low", [0, 0, 0], [12, 3.0, 12], LO, mode="intersect")]),
             torus("water_line", [0, 10.6, 0], 3.98, .1, "#eef8fc", axis="y")]
    cubes = [((-1.0, 3.3, .7), 3.0, (8, 20, 4)), ((1.3, 4.6, -1.0), 2.9, (-12, 50, 14)), ((.6, 6.4, 1.2), 2.9, (18, -15, -10)),
             ((-1.4, 7.4, -.8), 2.9, (-8, 35, 22)), ((.9, 9.0, -.9), 2.8, (22, 10, -16)), ((-1.0, 10.2, 1.0), 2.9, (-20, 28, 8))]
    ice = []
    for i, (p, d, r) in enumerate(cubes):
        ice.append(box(f"ice{i}", list(p), [d, d*.92, d], (ICE, ICE2)[i % 2], round=.28, rotate=list(r)))
    # lemon wheel slit onto the rim
    sl = turned("lemon", [turned("face", [lemon("slice", 2.9, .7)], [0, 0, 0]), box("slit", [0, -2.4, 0], [.55, 3.4, 2], "#f2c41c", mode="sub")], [0, 52, -28], [3.05, 13.0, 2.6])
    emit("water_glass", "A clear tumbler with a thick base, stacked ice cubes inside and a lemon slice on the rim.",
         "water_glass", ["glass of water", "glass", "ice water", "drinking glass"], {"Clear_glass": "clear_glass", "Ice": "ice", "Fruit": "fruit"},
         [cm("Clear_glass", glass, .05, .1), cm("Ice", ice, .08), cm("Fruit", [sl], .45)],
         sockets={"water": {"for": "water", "at": [0, 10.6, 0], "size": 7.8}})


TYPES = "pomegranate star_fruit sweet_potato tiramisu turnip baguette bread butter cheese_slice cheese_wheel maple_syrup mayonnaise milk_glass olive_oil peanut_butter salt_pile soy_sauce sugar_bowl tea water_glass".split()
if __name__ == "__main__":
    for n in sys.argv[1:] or TYPES: globals()[n]()
