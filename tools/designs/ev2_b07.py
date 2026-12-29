"""Batch ev2 b07: toys and food. Usage: python tools/designs/ev2_b07.py type ...   (writes candidates/c01.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S as S_, box, cyl, ball, lathe, grp, L

FUN = {}
def design(p):
    def deco(f): FUN[p.split("/")[-1]] = (p, f); return f
    return deco
def R(v): return [round(float(x), 5) for x in v]
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def disc(n, at, w, h, d, c, ang=0, **k):
    """Elliptical prism facing z, w wide, h high, d deep, turned ang about z."""
    s = {"name": n, "brush": "cylinder", "at": [0, 0, 0], "size": R([w, d, h]), "axis": "z", "color": c, "round": 0, "blend": 0}
    return grp(n, [s], at=R(at), rotate=[0, 0, ang], **k)
def tags(is_, aka, mount, layers, setting=None, parts=None, sockets=None, contents=None):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {n: (m if isinstance(m, dict) else {"material": m}) for n, m in layers.items()}}
    if setting: t["setting"] = setting
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    if contents: t["contents"] = contents
    return t
def scaled(layers, s):
    for l in layers: l["shapes"] = [{"name": l["name"] + "_fit", "at": [0, 0, 0], "size": s, "blend": 0, "children": l["shapes"]}]
    return layers

# ================================================================ marbles
@design("everyday/props/toys/marbles")
def marbles():
    C, CD, ROPE = "#c3a579", "#8d7450", "#a98a5c"
    bag = [ball("belly", [0, .42, 0], [1.42, 1.02, 1.08], C),
           box("base", [0, .17, 0], [1.22, .36, .82], C, round=.8, blend=.14),
           ball("shoulder", [0, .66, 0], [1.0, .62, .84], C, blend=.14),
           lathe("neck", [0, .92, 0], [[.46, -.16], [.39, -.03], [.385, .03], [.43, .09]], C, blend=.08),
           box("table", [0, 1.5, 0], [3, 3, 3], C, mode="intersect"),
           lathe("inside", [0, .8, 0], [[0, -.42], [.34, -.36], [.45, -.16], [.35, .10], [.34, .16], [.42, .4]], CD, mode="sub")]
    for i in range(13):   # the gathered frill: flat leaves of cloth leaning out, of uneven height
        a = math.tau*i/13; h = .30+.05*((i*5) % 3)
        bag.append(grp(f"frill{i}", [ball("leaf", [0, h/2-.02, 0], [.25, h+.06, .085], C if i % 2 else "#b89a6e", rotate=[20+4*(i % 2), 0, 0])],
                       at=[.385*math.sin(a), .97, .385*math.cos(a)], rotate=[0, math.degrees(a), 0], blend=.025))
    for x, y, z, ang in ((-.42, .48, .48, 28), (-.12, .62, .47, -8), (.30, .55, .49, -30), (.45, .3, .46, -55), (-.5, .26, .42, 60), (.2, .6, -.47, 25), (-.3, .5, -.5, -20)):
        bag.append(ball("crease", [x, y, z*1.12], [.055, .46, .11], CD, mode="sub", rotate=[0, 0, ang]))
    rope = [grp("band", [cyl("o", [0, .91, 0], .485, .07, ROPE, round=.4), cyl("i", [0, .91, 0], .415, .3, ROPE, mode="sub")])]
    for sx, z in ((1, .1), (-1, -.05)):
        rope.append(spl(f"cord{sx}", [(sx*.44, .91, z+.12, .033), (sx*.66, .72, z+.22, .033), (sx*.74, .42, z+.27, .033)], ROPE))
        rope.append(ball(f"knot{sx}", [sx*.74, .40, z+.27], [.12, .15, .12], ROPE))
        rope.append(cyl(f"fray{sx}", [sx*.745, .31, z+.27], .048, .1, ROPE, cone=-.35))
    cols = ["#c8402f", "#2f6fc0", "#3f9a5a", "#e0a82c", "#7a4fa8", "#2fa3a8", "#d96a2a"]
    g = []
    def marble(n, p, d, i):
        c = cols[i % 7]; g.append(ball(n, p, d, c))
        g.append(ball(n+"_eye", [p[0]+d*.06, p[1]+d*.30, p[2]+d*.20], [d*.34, d*.34, d*.34], "#f4f1e6" if i % 3 else "#f2c94c"))
    for i in range(7):
        a = math.tau*i/7+.3; marble(f"rim{i}", [.205*math.sin(a), .97+.025*(i % 3), .205*math.cos(a)], .28, i)
    marble("top0", [.05, 1.09, .04], .29, 3); marble("top1", [-.17, 1.06, -.12], .27, 1)
    g.append(ball("under", [0, .80, 0], .60, "#5d7f8c"))
    for i, (x, z, d) in enumerate([(.70, .50, .29), (.93, .33, .27), (.33, .72, .26)]):
        marble(f"loose{i}", [x, d/2, z], d, i+1)
    bag.append(ball("skirt", [.45, .06, .38], [.55, .12, .55], C, blend=.04))
    g.append(rod("touch", [.70, .14, .50], [.93, .135, .33], .03, "#2f6fc0"))
    layers = [L("Cloth", bag, .95), L("Rope", rope, .9), L("Glass", g, .08, .1)]
    return ("Open linen drawstring pouch heaped with glass marbles, three rolled out beside it.",
            tags("marbles", ["bag of marbles", "glass marbles", "marble pouch"], "surface", {"Cloth": "linen", "Rope": "rope", "Glass": "glass"}, ["home"]),
            scaled(layers, .1))

# ================================================================ matryoshka
MP = [[0, 0], [.40, .006], [.45, .045], [.43, .12], [.40, .15], [.47, .30], [.52, .50], [.50, .72], [.43, .92], [.355, 1.08], [.335, 1.16], [.355, 1.30], [.32, 1.45], [.22, 1.55], [.10, 1.595], [0, 1.60]]
SPLIT = .74
def shell(off, c):
    return lathe("shell", [0, .8, 0], [[r+off if r else 0, y-.8] for r, y in MP], c)
def clip_y(y0, y1, c): return box("yclip", [0, (y0+y1)/2, 0], [3, y1-y0, 3], c, mode="intersect")

@design("everyday/props/toys/matryoshka")
def matryoshka():
    RED, RED_D, CREAM, GOLD, SKIN, HAIR, GREEN = "#b92a22", "#8f1d18", "#efddb4", "#e8b23a", "#f3d0ab", "#8a5424", "#3f7a3a"
    base = [shell(0, RED), clip_y(-.1, SPLIT-.006, RED_D)]
    lid = [shell(0, RED), clip_y(SPLIT+.006, 1.7, RED_D)]
    def decal(n, off, c, shapes, back=False):
        """Paint: the body's own surface `off` proud, where `shapes` (seen from the front) are."""
        for part, lo, hi in ((base, -.1, SPLIT-.012), (lid, SPLIT+.012, 1.7)):
            ys = [(s["at"][1], max(s["children"][0]["size"])/2) for s in shapes]
            if not any(y+h > lo and y-h < hi for y, h in ys): continue
            mask = grp("mask", [{**s} for s in shapes], mode="intersect")
            part.append(grp(n, [shell(off, c), mask, clip_y(lo, hi, c)]))
    f = lambda n, x, y, w, h, c, a=0: disc(n, [x, y, .5*(-1 if False else 1)], w, h, 1.0, c, a)
    decal("apron_rim", .004, GOLD, [f("a", 0, .56, .80, .86, GOLD)])
    decal("apron", .008, CREAM, [f("a", 0, .56, .74, .80, CREAM)])
    leaves = [f("l0", -.19, .62, .24, .11, GREEN, -35), f("l1", .19, .62, .24, .11, GREEN, 35), f("l2", -.19, .36, .23, .11, GREEN, 30),
              f("l3", .19, .36, .23, .11, GREEN, -30), f("l4", 0, .25, .10, .2, GREEN), f("l5", 0, .76, .09, .18, GREEN)]
    decal("leaves", .012, GREEN, leaves)
    petals = [f(f"p{i}", .12*math.sin(math.tau*i/6), .49+.12*math.cos(math.tau*i/6), .15, .15, RED) for i in range(6)]
    decal("petals", .016, "#cc3526", petals)
    decal("heart", .020, "#ee8a26", [f("h", 0, .49, .16, .16, GOLD)])
    decal("eye_of_flower", .024, "#8f1d18", [f("e", 0, .49, .07, .07, RED)])
    decal("buds", .016, "#e5622c", [f("b0", -.25, .50, .08, .08, RED), f("b1", .25, .50, .08, .08, RED), f("b2", -.12, .76, .07, .07, RED), f("b3", .12, .76, .07, .07, RED)])
    decal("arms", .013, "#d8574a", [f("m0", -.40, .72, .13, .46, RED, -14), f("m1", .40, .72, .13, .46, RED, 14)])
    decal("hands", .017, SKIN, [f("h0", -.36, .53, .09, .12, SKIN, -30), f("h1", .36, .53, .09, .12, SKIN, 30)])
    decal("scarf_edge", .006, GOLD, [f("s", 0, 1.27, .56, .54, GOLD)])
    decal("face", .011, SKIN, [f("fc", 0, 1.27, .50, .48, SKIN)])
    decal("hair", .016, HAIR, [f("h0", -.115, 1.43, .30, .11, HAIR, 27), f("h1", .115, 1.43, .30, .11, HAIR, -27), f("h2", -.21, 1.31, .07, .2, HAIR, -10), f("h3", .21, 1.31, .07, .2, HAIR, 10)])
    decal("brows", .019, "#6b3d18", [f("b0", -.095, 1.345, .10, .018, HAIR, 8), f("b1", .095, 1.345, .10, .018, HAIR, -8)])
    decal("eye_white", .019, "#f7f1e8", [f("w0", -.095, 1.285, .10, .065, HAIR), f("w1", .095, 1.285, .10, .065, HAIR)])
    decal("iris", .022, "#2f6e9e", [f("i0", -.095, 1.285, .058, .065, HAIR), f("i1", .095, 1.285, .058, .065, HAIR)])
    decal("pupil", .025, "#1d2a38", [f("u0", -.095, 1.282, .028, .034, HAIR), f("u1", .095, 1.282, .028, .034, HAIR)])
    decal("cheeks", .019, "#e8837a", [f("c0", -.15, 1.195, .095, .075, RED), f("c1", .15, 1.195, .095, .075, RED)])
    decal("mouth", .022, "#b8342c", [f("mo", 0, 1.155, .085, .042, RED), f("mo2", 0, 1.18, .04, .026, RED)])
    decal("kerchief", .024, GOLD, [f("k0", -.10, 1.02, .24, .11, GOLD, -28), f("k1", .10, 1.02, .24, .11, GOLD, 28), f("k2", 0, 1.045, .10, .10, GOLD)])
    decal("kerchief_red", .028, "#c93a28", [f("k0", -.11, 1.015, .16, .05, RED, -28), f("k1", .11, 1.015, .16, .05, RED, 28), f("k2", 0, 1.045, .055, .055, RED)])
    # gold dots over the scarf, all round the head
    for i, (a, y, r) in enumerate([(50, 1.47, .318), (-50, 1.47, .318), (78, 1.30, .357), (-78, 1.30, .357), (110, 1.43, .332), (-110, 1.43, .332), (145, 1.28, .357), (-145, 1.28, .357), (180, 1.44, .33), (60, 1.10, .353), (-60, 1.10, .353), (120, 1.12, .345), (-120, 1.12, .345), (0, 1.54, .235), (180, 1.14, .34)]):
        lid.append(ball(f"dot{i}", [r*math.sin(math.radians(a)), y, r*math.cos(math.radians(a))], .05, GOLD))
    for y, r in ((.185, .42), (.95, .428)):
        t = base if y < SPLIT else lid
        t.append(grp(f"line{int(y*100)}", [cyl("o", [0, y, 0], r+.006, .022, GOLD), cyl("i", [0, y, 0], r-.04, .1, GOLD, mode="sub")]))
    layers = [L("Wood", base, .3), L("Wood_lid", lid, .3)]
    w = {"material": "lumber", "finish": ["painted"], "hollow": True}
    return ("Turned and painted nesting doll with a red headscarf and a flower apron; the top half lifts off.",
            tags("matryoshka", ["nesting doll", "russian doll", "babushka doll"], "surface", {"Wood": w, "Wood_lid": dict(w)}, ["home"],
                 parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}, sockets={"head": {"takes": "head", "at": [0, .143, 0], "size": .066}}),
            scaled(layers, .1))

# ================================================================ monkey bars
@design("everyday/props/toys/monkey_bars")
def monkey_bars():
    C, C2, D = "#a9b0b6", "#c2c8cd", "#6f767d"
    H, X, Z, r = 2.2, .46, 1.38, .032
    s = []
    for sx in (1, -1):
        x = sx*X
        for sz in (1, -1):
            n = f"{sx}{sz}"
            s.append(rod("post"+n, [x, .02, sz*Z], [x, H-.19, sz*Z], r, C))
            s.append(spl("elbow"+n, [(x, H-.2, sz*Z, r), (x, H-.058, sz*(Z-.058), r), (x, H, sz*(Z-.2), r)], C))
            s.append(cyl("foot"+n, [x, .012, sz*Z], .085, .024, D, round=.15))
            s.append(cyl("sleeve"+n, [x, .06, sz*Z], r*1.4, .08, D, round=.1))
            s.append(cyl("collar"+n, [x, H-.21, sz*Z], r*1.3, .06, D, round=.1))
        s.append(rod(f"rail{sx}", [x, H, -(Z-.19)], [x, H, Z-.19], r, C))
    for i in range(8):
        z = -1.015+i*.29
        s.append(rod(f"rung{i}", [-X, H, z], [X, H, z], .022, C2))
    for sz in (1, -1):
        for j, y in enumerate((.38, .70, 1.02)):
            s.append(rod(f"step{sz}{j}", [-X, y, sz*Z], [X, y, sz*Z], .022, C2))
            for sx in (1, -1): s.append(cyl(f"clamp{sz}{j}{sx}", [sx*X, y, sz*Z], r*1.25, .06, D, round=.1))
    return ("Playground monkey bars of steel tube: two bent side rails with eight rungs and a short ladder at each end, on round foot plates.",
            tags("monkey_bars", ["jungle gym", "overhead ladder", "playground bars"], "ground", {"Metal": {"material": "steel", "finish": ["painted"]}}, ["garden"]),
            [L("Metal", s, .4, .6)])

# ================================================================ piggy bank
@design("everyday/props/toys/piggy_bank")
def piggy_bank():
    P, PD, DK = "#ee98ab", "#d97790", "#3a1f27"
    s = [ball("body", [0, .93, -.05], [1.46, 1.34, 1.66], P),
         ball("brow", [0, 1.05, .38], [1.02, .95, .9], P, blend=.12),
         cyl("snout", [0, .86, .80], .30, .34, P, axis="z", round=.35, blend=.05)]
    for sx in (1, -1):
        s.append(ball(f"nostril{sx}", [sx*.105, .87, .975], [.09, .15, .13], PD, mode="sub"))
        s.append(ball(f"eye{sx}", [sx*.29, 1.17, .764], [.105, .125, .08], DK))
        for sz, n in ((.40, "front"), (-.52, "hind")):
            s.append(lathe(f"leg_{n}{sx}", [sx*.40, .25, sz], [[0, -.25], [.15, -.247], [.175, -.21], [.19, 0], [.18, .18], [.08, .38]], P, blend=.09))
        # ears: a pointed cup, leaning out and forward
        ear = [ball("a", [-.15, 0, 0], [.64, .80, .24], P), ball("b", [.15, 0, 0], [.64, .80, .24], P, mode="intersect"),
               ball("hollow", [0, -.03, .13], [.23, .46, .17], PD, mode="sub")]
        s.append(grp(f"ear{sx}", ear, at=[sx*.45, 1.62, .34], rotate=[18, sx*24, -sx*30]))
    s.append(spl("smile", [(-.17, .50, .80, .02), (0, .455, .83, .022), (.17, .50, .80, .02)], PD, mode="sub"))
    s.append(spl("tail", [(0, 1.02, -.84, .06), (.10, 1.12, -.98, .048), (0, 1.22, -1.00, .042), (-.07, 1.12, -.99, .036), (.04, 1.07, -1.04, .025)], P))
    s.append(box("slot", [0, 1.56, -.14], [.11, .30, .50], DK, mode="sub", round=.1))
    s.append(cyl("plug", [0, .27, -.05], .2, .04, PD, round=.2))
    return ("Glazed pink pottery pig with a coin slot in its back, upright ears, four stubby feet and a curled tail.",
            tags("piggy_bank", ["money box", "pig bank", "coin bank"], "surface", {"Ceramic": {"material": "ceramic", "finish": ["glazed"], "hollow": True}}, ["home"],
                 sockets={"head": {"takes": "head", "at": [0, .145, .035], "size": .11}}),
            scaled([L("Ceramic", s, .22)], .1))

# ================================================================ water balloon
@design("everyday/props/toys/water_balloon")
def water_balloon():
    G, G2 = "#5cc34a", "#3f9e34"
    prof = [[0, 0], [.22, .015], [.40, .10], [.49, .26], [.51, .44], [.47, .64], [.36, .83], [.22, .98], [.11, 1.06], [.085, 1.12], [.08, 1.2]]
    body = [lathe("skin", [0, .6, 0], [[r, y-.6] for r, y in prof], G),
            cyl("neck", [0, 1.21, 0], .07, .07, G2, round=.3),
            grp("lip", [cyl("o", [0, 1.265, 0], .125, .055, G2, round=.7), cyl("i", [0, 1.30, 0], .05, .07, "#2c7326", mode="sub")])]
    s = [grp("tilted", body, at=[0, -.02, 0], rotate=[0, 0, -16]), box("table", [0, 1.005, 0], [3, 2, 3], G, mode="intersect")]
    return ("Small green rubber balloon filled with water, tied at a rolled lip, slumped a little on its flat underside.",
            tags("water_balloon", ["water bomb", "balloon", "splash balloon"], "surface", {"Rubber": {"material": "rubber", "hollow": True}}, ["garden"], contents=["water"]),
            scaled([L("Rubber", s, .08)], .1))


# ================================================================ ping pong table
@design("everyday/props/toys/ping_pong_table")
def ping_pong_table():
    BLUE, BLUE_D, W, ST, ST_D, K = "#2f5597", "#24427a", "#eef1f4", "#9aa3ab", "#6b737b", "#22262b"
    top = [box("top", [0, .745, 0], [2.74, .03, 1.525], BLUE, round=.04)]
    for sz in (1, -1): top.append(box(f"long{sz}", [0, .76, sz*.748], [2.736, .006, .022], W))
    for sx in (1, -1): top.append(box(f"end{sx}", [sx*1.357, .76, 0], [.022, .006, 1.515], W))
    top.append(box("centre", [0, .76, 0], [2.71, .005, .012], W))
    metal = []
    for sx in (1, -1):
        metal.append(box(f"seam{sx}", [sx*.012, .728, 0], [.02, .02, 1.53], BLUE_D))
        for sz in (1, -1):
            x0, x1, z = sx*1.08, sx*.34, sz*.58
            metal += [box(f"rail{sx}{sz}", [sx*.70, .70, z], [1.16, .065, .03], ST_D),
                      box(f"leg_out{sx}{sz}", [x0, .37, z], [.05, .70, .05], ST, round=.1), box(f"leg_in{sx}{sz}", [x1, .39, z], [.05, .66, .05], ST, round=.1),
                      cyl(f"pad{sx}{sz}", [x0, .016, z], .033, .032, K, round=.2),
                      box(f"foot{sx}{sz}", [x1, .085, z], [.07, .05, .20], ST_D, round=.2),
                      rod(f"brace{sx}{sz}", [x0, .34, z], [sx*.78, .69, z], .013, ST_D)]
            for dz in (1, -1):
                metal.append(cyl(f"fork{sx}{sz}{dz}", [x1, .06, z+dz*.075], .012, .05, ST_D))
        for x in (1.08, .34):
            metal.append(box(f"tie{sx}{int(x*100)}", [sx*x, .27, 0], [.035, .045, 1.16], ST))
        metal.append(box(f"head{sx}", [sx*1.19, .70, 0], [.035, .065, 1.16], ST_D))
    rubber = []
    for sx in (1, -1):
        for sz in (1, -1):
            for dz in (1, -1): rubber.append(cyl(f"wheel{sx}{sz}{dz}", [sx*.34, .038, sz*.58+dz*.075], .038, .034, K, axis="x", round=.25))
    for sz in (1, -1):
        metal += [box(f"post{sz}", [0, .84, sz*.905], [.022, .175, .022], K, round=.15), box(f"clamp{sz}", [0, .745, sz*.80], [.06, .075, .23], K, round=.1),
                  box(f"jaw{sz}", [0, .755, sz*.892], [.06, .05, .05], K)]
    net = [box("mesh", [0, .839, 0], [.008, .155, 1.81], "#2b3440")]
    net.append(box("holes", [0, .834, 0], [.05, .03, .026], "#1a2028", mode="sub", repeat={"linear": [1, 3, 48], "steps": [0, .042, .037]}))
    net += [box("tape", [0, .918, 0], [.016, .026, 1.82], W), box("foot_tape", [0, .767, 0], [.012, .016, 1.81], "#20262e")]
    return ("Full size table tennis table: blue top with white lines, clamped net, steel leg frames with braces and roller feet under the middle.",
            tags("ping_pong_table", ["table tennis table", "ping pong", "table tennis"], "ground", {"Wood": {"material": "plywood", "finish": ["painted"]}, "Metal": {"material": "steel", "finish": ["painted"]}, "Rubber": "rubber", "Cloth": "cloth"}, ["school"]),
            [L("Wood", top, .5), L("Metal", metal, .4, .6), L("Rubber", rubber, .9), L("Cloth", net, .9)])

# ================================================================ pool table
@design("everyday/props/toys/pool_table")
def pool_table():
    W, WD, WL, G, GD, LE, LD, BR = "#6e3b22", "#512a17", "#85492b", "#1f8a50", "#177342", "#b98a58", "#2b1c12", "#c9a456"
    A, B = 1.27, .71                                  # half size of the rails
    pockets = [(sx*(A-.135), sz*(B-.135)) for sx in (1, -1) for sz in (1, -1)]+[(0, B-.11), (0, -(B-.11))]
    holes = lambda c, r=.064: [cyl(f"hole{i}", [x, .76, z], r, .3, c, mode="sub") for i, (x, z) in enumerate(pockets)]
    wood = [grp("rails", [box("frame", [0, .775, 0], [2*A, .09, 2*B], W, round=.15), box("well", [0, .80, 0], [2*A-.26, .10, 2*B-.26], WD, mode="sub"), *holes(LD, .068)]),
            grp("apron", [box("skirt", [0, .655, 0], [2*A-.08, .17, 2*B-.08], W, round=.06),
                          box("panel_long", [.56, .655, B-.04], [.86, .09, .03], WD, mode="sub", round=.1, mirror="x"),
                          box("panel_long2", [.56, .655, -(B-.04)], [.86, .09, .03], WD, mode="sub", round=.1, mirror="x"),
                          box("panel_end", [A-.04, .655, 0], [.03, .09, .96], WD, mode="sub", round=.1, mirror="x"), *holes(LD, .075)]),
            box("moulding", [0, .565, 0], [2*A-.12, .022, 2*B-.12], WL, round=.4)]
    wood += [box("moulding_cut", [0, .565, 0], [2*A-.4, .05, 2*B-.4], WD, mode="sub")]
    metal = []
    for sx in (1, -1):
        for sz in (1, -1):
            x, z = sx*(A-.15), sz*(B-.15)
            wood += [box(f"knee{sx}{sz}", [x, .53, z], [.19, .10, .19], W, round=.1),
                     S_("polygon", f"leg{sx}{sz}", [x, .265, z], [.215, .45, .215], W, points=4, rotate=[0, 45, 0], cone=-.38),
                     box(f"ankle{sx}{sz}", [x, .058, z], [.125, .028, .125], WD)]
            metal.append(box(f"ferrule{sx}{sz}", [x, .024, z], [.115, .048, .115], BR, round=.1))
    cloth = [grp("bed", [box("slate", [0, .742, 0], [2*A-.24, .045, 2*B-.24], G), *holes(LD)])]
    cz, cx = B-.135, A-.135
    for sz in (1, -1):   # cushions, ends cut at the angle of the pocket mouths
        for sx in (1, -1):
            cloth.append(grp(f"cushion_long{sx}{sz}", [box("bar", [sx*.575, .787, sz*cz], [1.0, .046, .05], GD, round=.25),
                                                      box("end_a", [sx*(1.09), .787, sz*(cz-.03)], [.07, .2, .12], GD, mode="sub", rotate=[0, sx*sz*45, 0]),
                                                      box("end_b", [sx*(.06), .787, sz*(cz-.03)], [.05, .2, .12], GD, mode="sub", rotate=[0, -sx*sz*20, 0])]))
    for sx in (1, -1):
        cloth.append(grp(f"cushion_end{sx}", [box("bar", [sx*cx, .787, 0], [.05, .046, .93], GD, round=.25),
                                              box("end_a", [sx*(cx-.03), .787, .49], [.12, .2, .07], GD, mode="sub", rotate=[0, -sx*45, 0]),
                                              box("end_b", [sx*(cx-.03), .787, -.49], [.12, .2, .07], GD, mode="sub", rotate=[0, sx*45, 0])]))
    for sx in (1, -1):   # sights in the rails
        for x in (.28, .56, .84):
            metal.append(cyl(f"sight{sx}{int(x*100)}", [sx*x, .822, B-.06], .011, .006, "#efe6d0", mirror="z"))
        for z in (-.27, 0, .27):
            metal.append(cyl(f"sight_end{sx}{int(z*100)}", [sx*(A-.06), .822, z], .011, .006, "#efe6d0"))
    leather = []
    for i, (x, z) in enumerate(pockets):
        leather.append(grp(f"pocket{i}", [lathe("bag", [0, .72, 0], [[0, -.13], [.05, -.12], [.072, -.06], [.078, .02], [.082, .09]], LE),
                                          lathe("inside", [0, .735, 0], [[0, -.12], [.035, -.11], [.055, -.05], [.064, .02], [.064, .11]], LD, mode="sub")], at=[x, 0, z]))
    for i, (x, z) in enumerate(pockets[:4]):
        sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
        leather.append(grp(f"cap{i}", [box("corner", [sx*(A-.09), .775, sz*(B-.09)], [.20, .10, .20], LE, round=.35),
                                       box("keep", [sx*(A-.19), .775, sz*(B-.19)], [.20, .3, .20], LE, mode="sub", rotate=[0, 45, 0]),
                                       cyl("mouth", [x, .775, z], .068, .3, LD, mode="sub")]))
    return ("Pool table of dark wood: green cloth bed and cushions, six leather pockets, diamond sights, panelled apron and tapered legs with brass feet.",
            tags("pool_table", ["billiard table", "snooker table", "billiards"], "ground", {"Wood": "mahogany", "Cloth": "felt", "Leather": "leather", "Metal": "brass"}, ["tavern"]),
            [L("Wood", wood, .4), L("Cloth", cloth, .95), L("Leather", leather, .7), L("Metal", metal, .35, .7)])

# ================================================================ rocking horse
@design("everyday/props/toys/rocking_horse")
def rocking_horse():
    C, C2, CD, MANE, LE, LED, HOOF, K, RW = "#c68a48", "#b67a3a", "#9c6530", "#efdcb2", "#7d3b22", "#5c2a18", "#6b4324", "#1d130c", "#a96f36"
    Rr = 1.25
    def rocker(n, x):
        return grp(n, [cyl("o", [0, Rr, 0], Rr, .048, C2, axis="x", round=.15), cyl("i", [0, Rr, 0], Rr-.058, .2, C2, axis="x", mode="sub"),
                       box("span", [0, 0, 0], [.2, .5, 1.04], C2, mode="intersect")], at=[x, 0, 0])
    wood = [rocker("rocker_r", .17), rocker("rocker_l", -.17)]
    for z in (.515, -.515):
        y = Rr-math.sqrt((Rr-.03)**2-z*z)
        for x in (.17, -.17): wood.append(cyl(f"tip{int(z*10)}{int(x*10)}", [x, y, z], .033, .058, C2, axis="x", round=.2))
    for z in (.29, -.29):
        wood.append(box(f"board{int(z*100)}", [0, .098, z], [.44, .036, .13], RW, round=.15))
    horse = [ball("barrel", [0, .475, -.02], [.24, .25, .48], C), ball("chest", [0, .49, .14], [.23, .27, .24], C, blend=.04), ball("rump", [0, .50, -.17], [.245, .255, .26], C, blend=.04)]
    horse += [spl("neck", [(0, .50, .15, .105), (0, .63, .25, .074), (0, .77, .30, .058)], C, .035),
              ball("skull", [0, .79, .325], [.13, .14, .14], C, blend=.025),
              spl("nose", [(0, .80, .34, .062), (0, .735, .415, .045), (0, .685, .465, .04)], C, .02),
              ball("jowl", [0, .745, .35], [.11, .12, .11], C, blend=.025)]
    wood.append(grp("horse", horse))
    for sx in (1, -1):
        x = sx*.085
        wood += [spl(f"fore{sx}", [(x, .46, .16, .06), (x*1.15, .30, .215, .03), (x*1.25, .15, .305, .027)], C, .015),
                 spl(f"hind{sx}", [(x, .48, -.17, .075), (x*1.2, .31, -.30, .034), (x*1.3, .15, -.285, .027)], C, .015),
                 ball(f"knee{sx}", [x*1.15, .30, .215], [.064, .075, .064], C),
                 lathe(f"hoof_f{sx}", [x*1.27, .145, .315], [[0, -.03], [.04, -.028], [.03, .03], [0, .034]], HOOF),
                 lathe(f"hoof_h{sx}", [x*1.32, .145, -.283], [[0, -.03], [.04, -.028], [.03, .03], [0, .034]], HOOF),
                 cyl(f"peg_f{sx}", [sx*.118, .475, .16], .024, .02, CD, axis="x", round=.3),
                 cyl(f"peg_h{sx}", [sx*.122, .49, -.18], .024, .02, CD, axis="x", round=.3),
                 ball(f"eye{sx}", [sx*.06, .80, .365], [.022, .03, .028], K),
                 ball(f"nostril{sx}", [sx*.028, .695, .49], [.016, .018, .016], K),
                 grp(f"ear{sx}", [lathe("cone", [0, .045, 0], [[0, -.05], [.028, -.03], [.024, .01], [0, .06]], C), ball("in", [0, .04, .026], [.022, .055, .022], CD, mode="sub")], at=[sx*.042, .855, .30], rotate=[8, 0, -sx*16])]
    mane = []
    for i, (y, z, a, l) in enumerate([(.875, .315, -70, .10), (.845, .27, -40, .12), (.795, .235, -24, .14), (.735, .21, -22, .15), (.675, .18, -26, .15), (.62, .15, -35, .13)]):
        mane.append(ball(f"lock{i}", [.008*(1 if i % 2 else -1), y, z], [.052, l, .075], MANE if i % 2 else "#e3cc9c", rotate=[a+90-60, 0, 0], blend=.012))
    mane += [ball("forelock", [.012, .855, .375], [.06, .045, .09], MANE, rotate=[38, 14, 0]),
             spl("tail", [(0, .56, -.29, .022), (0, .60, -.40, .058), (0, .47, -.47, .056), (0, .31, -.44, .030), (0, .25, -.47, .012)], MANE),
             spl("tail_side", [(.01, .58, -.33, .018), (.05, .52, -.44, .033), (.04, .37, -.43, .012)], "#e3cc9c")]
    seat = grp("saddle", [ball("shell", [0, .475, -.02], [.262, .274, .50], LE), box("cut", [0, .63, -.03], [.4, .14, .24], LE, mode="intersect", round=.2)])
    leather = [seat, ball("cantle", [0, .605, -.135], [.14, .06, .05], LED, blend=.012), ball("pommel", [0, .605, .075], [.06, .07, .05], LED, blend=.012),
               grp("flap", [ball("shell", [0, .475, -.02], [.268, .28, .505], LED), box("cut", [0, .50, -.03], [.4, .17, .15], LED, mode="intersect", round=.6)]),
               grp("girth", [ball("shell", [0, .475, -.02], [.256, .268, .50], LED), box("cut", [0, .40, -.02], [.4, .3, .045], LED, mode="intersect")])]
    def band(n, at, d, t, ang):
        return grp(n, [cyl("o", [0, 0, 0], d/2+.008, t, LED), cyl("i", [0, 0, 0], d/2-.006, t+.1, LED, mode="sub")], at=at, rotate=[ang, 0, 0])
    leather += [band("noseband", [0, .720, .437], .09, .022, 52), band("headband", [0, .80, .337], .136, .02, 66)]
    for sx in (1, -1):
        leather.append(rod(f"cheek{sx}", [sx*.046, .725, .43], [sx*.062, .845, .312], .009, LED))
        leather.append(spl(f"rein{sx}", [(sx*.047, .715, .435, .01), (sx*.10, .66, .27, .01), (sx*.06, .612, .075, .01)], LE))
    layers = [L("Wood", wood, .45), L("Horsehair", mane, .9), L("Leather", leather, .6)]
    return ("Wooden rocking horse on two curved rockers with foot boards, pale mane and tail, leather saddle, girth and bridle.",
            tags("rocking_horse", ["wooden horse", "toy horse", "rocker"], "ground", {"Wood": {"material": "lumber", "finish": ["varnished"]}, "Horsehair": "horsehair", "Leather": "leather"}, ["home"],
                 sockets={"head": {"takes": "head", "at": [0, .845, .325], "size": .10}}),
            layers)

# ================================================================ tennis racket
@design("everyday/props/toys/tennis_racket")
def tennis_racket():
    F, FD, ST, GR, GRD, K = "#c3c9d0", "#3a4048", "#e8eadf", "#4b4d52", "#2e3034", "#1c1e21"
    cy, w, h = .530, .268, .338
    frame = [grp("head", [disc("o", [0, cy, 0], w, h, .024, F), disc("i", [0, cy, 0], w-.036, h-.036, .2, FD, mode="sub"),
                          disc("groove_o", [0, cy, 0], w-.012, h-.012, .2, FD), ]) if False else
             grp("head", [disc("o", [0, cy, 0], w, h, .024, F), disc("i", [0, cy, 0], w-.034, h-.034, .2, FD, mode="sub")]),
             grp("bumper", [disc("o", [0, cy, 0], w+.006, h+.006, .02, K), disc("i", [0, cy, 0], w-.008, h-.008, .2, K, mode="sub"), box("top_only", [0, cy+h/2, 0], [w, .11, .1], K, mode="intersect")]),
             grp("throat_bar", [disc("o", [0, cy, 0], w, h, .022, FD), disc("i", [0, cy, 0], w-.012, h-.012, .2, FD, mode="sub"), box("low", [0, cy-h/2+.02, 0], [.12, .06, .1], FD, mode="intersect")])]
    for sx in (1, -1):
        frame.append(spl(f"arm{sx}", [(sx*.008, .215, 0, .012), (sx*.026, .295, 0, .0105), (sx*.078, .405, 0, .011)], F))
    frame += [lathe("shaft", [0, .215, 0], [[.015, -.035], [.0165, -.01], [.019, .02], [.013, .045]], F),
              box("yoke", [0, .355, 0], [.088, .014, .016], F, round=.5)]
    strings = grp("bed", [grp("threads", [box("main", [0, cy, .0016], [.0036, h, .0036], ST, repeat={"linear": [13, 1, 1], "steps": [.0182, 0, 0]}),
                                          box("cross", [0, cy, -.0016], [w, .0036, .0036], ST, repeat={"linear": [1, 16, 1], "steps": [0, .0196, 0]})]),
                          disc("mask", [0, cy, 0], w-.022, h-.022, .1, ST, mode="intersect")])
    grip = [S_("polygon", "handle", [0, .100, 0], [.036, .185, .033], GR, points=8, round=.1)]
    grip.append(box("wrap", [0, .100, 0], [.06, .0028, .06], GRD, mode="seam", blend=.0022, rotate=[0, 0, 24]))
    grip = [grip[0]]+[box(f"wrap{i}", [0, .035+i*.026, 0], [.07, .003, .07], GRD, mode="seam", blend=.0025, rotate=[0, 0, 24]) for i in range(6)]
    grip += [S_("polygon", "butt", [0, .009, 0], [.043, .018, .038], K, points=8, round=.2), S_("polygon", "collar", [0, .198, 0], [.039, .014, .036], K, points=8)]
    return ("Modern tennis racket standing on its butt: oval aluminium head with a bumper guard, open throat, strung bed and a wrapped eight-sided grip.",
            tags("tennis_racket", ["racket", "racquet", "tennis racquet"], "held", {"Metal": {"material": "aluminium", "finish": ["painted"]}, "Plastic": "plastic", "Leather": "leather"}, ["arena"]),
            [L("Metal", frame, .3, .8), L("Plastic", [strings], .5), L("Leather", grip, .8)])

# ================================================================ toy car
@design("everyday/props/toys/toy_car")
def toy_car():
    RED, RD, GL, K, CH, TY, LAMP = "#d0261f", "#8e1712", "#2c3a48", "#202124", "#cfd4da", "#26272a", "#dfeaf2"
    WX, WZ, WY, WR = .235, .365, .112, .112
    def slope(n, z, y, a, c, e=0, front=1, drop=0):
        """Cutter above a sloping plane through (y, z), falling toward +z (front=1) or -z."""
        nz, ny = front*math.sin(math.radians(a)), math.cos(math.radians(a)); o = .2+e-drop
        return box(n, [0, y+ny*o, z+nz*o], [1.2, .4, .9], c, mode="sub", rotate=[front*a, 0, 0])
    def cabin(e, c):
        return grp("cabin", [box("block", [0, .30, -.08], [.48+2*e, .28+2*e, .90], c, round=.35),
                             slope("screen_cut", .19, .35, 33, c, e), slope("rear_cut", -.385, .35, 33, c, e, -1),
                             ball("roof", [0, .415+e, -.095], [.40+2*e, .075, .36], c, blend=.03),
                             box("side_r", [.345+e, .45, -.09], [.2, .45, 1.2], c, mode="sub", rotate=[0, 0, 14]),
                             box("side_l", [-.345-e, .45, -.09], [.2, .45, 1.2], c, mode="sub", rotate=[0, 0, -14])])
    wells = [cyl(f"well{i}", [0, WY, z], WR+.022, .9, K, axis="x", mode="sub") for i, z in enumerate((WZ, -WZ))]
    body = [box("lower", [0, .185, 0], [.53, .175, 1.19], RED, round=.55),
            box("waist", [0, .235, -.04], [.515, .11, 1.02], RED, round=.45, blend=.02),
            ball("hood", [0, .235, .32], [.47, .12, .52], RED, blend=.03),
            cabin(0, RED),
            box("under", [0, .02, 0], [.9, .1, 1.5], K, mode="sub"),
            *wells]
    body = [grp("shell", body)]
    body += [box("axle_f", [0, WY, WZ], [.42, .035, .035], K), box("axle_r", [0, WY, -WZ], [.42, .035, .035], K), box("floor", [0, .12, 0], [.30, .06, 1.0], K),
             box("grille", [0, .175, .592], [.22, .045, .02], K, round=.3), box("intake", [0, .11, .585], [.32, .03, .025], K, round=.3),
             box("plate", [0, .19, -.592], [.16, .05, .016], CH, round=.2)]
    for sx in (1, -1):
        body += [ball(f"mirror{sx}", [sx*.285, .30, .16], [.085, .055, .055], RED), rod(f"stalk{sx}", [sx*.22, .29, .16], [sx*.28, .30, .16], .014, K),
                 box(f"handle{sx}", [sx*.262, .265, -.17], [.018, .018, .07], K, round=.5),
                 box(f"sill{sx}", [sx*.245, .105, 0], [.04, .04, .46], K, round=.4)]
    for z, ang in ((.095, 0), (-.22, -8)):
        body.append(box(f"door{int(z*100)}", [0, .21, z], [.7, .19, .007], RD, mode="seam", blend=.008, rotate=[ang, 0, 0]))
    def glass(n, masks):
        return grp(n, [cabin(.006, GL), grp("mask", masks, mode="intersect")])
    gl = [glass("side_front", [box("w", [0, .36, .045], [1, .10, .25], GL), slope("s", .19, .35, 33, GL, drop=.03)]),
          glass("side_rear", [box("w", [0, .36, -.23], [1, .10, .24], GL), slope("s", -.385, .35, 33, GL, front=-1, drop=.03)]),
          glass("windscreen", [box("w", [0, .355, .22], [.37, .13, .34], GL, round=.2)]),
          glass("rear_window", [box("w", [0, .355, -.40], [.35, .12, .30], GL, round=.2)])]
    for sx in (1, -1):
        gl.append(ball(f"headlight{sx}", [sx*.172, .215, .562], [.14, .07, .09], LAMP))
    lights = [ball(f"tail{sx}", [sx*.175, .225, -.578], [.11, .055, .045], "#ff5a3c") for sx in (1, -1)]
    layers = [L("Metal", body, .25, .5), L("Glass", gl, .08, .2), L("Plastic", lights, .3)]
    parts = {}; lt = {"Metal": {"material": "metal", "finish": ["painted"]}, "Glass": "glass", "Plastic": "plastic"}
    for n, sx, z in (("fl", 1, WZ), ("fr", -1, WZ), ("rl", 1, -WZ), ("rr", -1, -WZ)):
        x = sx*WX
        tyre = [grp("tyre", [cyl("o", [x, WY, z], WR, .09, TY, axis="x", round=.45), cyl("i", [x, WY, z], .068, .2, TY, axis="x", mode="sub")])]
        hub = [grp("rim", [cyl("o", [x, WY, z], .072, .072, CH, axis="x", round=.15), cyl("dish", [x+sx*.05, WY, z], .055, .06, "#4a4e54", axis="x", mode="sub")])]
        hub += [box(f"spoke{k}", [x+sx*.022, WY, z], [.016, .122, .022], CH, rotate=[k*36, 0, 0]) for k in range(5)]
        hub.append(cyl("cap", [x+sx*.028, WY, z], .023, .022, CH, axis="x", round=.3))
        hub.append(rod("stub", [x-sx*.03, WY, z], [x-sx*.06, WY, z], .022, CH))
        layers += [L(f"Rubber_wheel_{n}", tyre, .9), L(f"Metal_wheel_{n}", hub, .25, .9)]
        lt[f"Rubber_wheel_{n}"] = "rubber"; lt[f"Metal_wheel_{n}"] = "metal"
        parts[f"wheel_{n}"] = {"layers": [f"Rubber_wheel_{n}", f"Metal_wheel_{n}"], "joint": "spin", "pivot": R([x*.1, WY*.1, z*.1]), "axis": [1, 0, 0]}
    return ("Die-cast toy coupe: glossy red body with windows, headlights, mirrors, door lines and four spoked wheels that turn.",
            tags("toy_car", ["model car", "toy", "die cast car"], "surface", lt, ["home"], parts=parts),
            scaled(layers, .1))


# ================================================================ chewing gum
@design("food/props/food/chewing_gum")
def chewing_gum():
    K, KD, FO, FOD, WH = "#e8d4ae", "#c9b184", "#d5d9de", "#9da4ac", "#f2f1ec"
    pack = [box("carton", [0, .9, -1.1], [2.8, 1.8, 6.4], K, round=.06),
            box("mouth", [0, .9, 1.4], [2.56, 1.56, 3.2], KD, mode="sub"),
            box("thumb", [0, 1.8, 2.1], [1.2, .5, .6], KD, mode="sub", round=.9),
            box("flap_line", [0, .9, -3.85], [3.2, 2.2, .07], KD, mode="seam", blend=.07),
            box("glue_line", [-1.0, 1.8, -1.1], [.05, .3, 6.6], KD, mode="seam", blend=.06)]
    foil = []
    for i, (z, x) in enumerate([(5.0, .05), (4.55, -.06), (4.85, .04), (4.15, -.02)]):
        y = .30+i*.385
        stick = [box("stick", [x, y, (z-2.6)/2], [2.3, .34, z+2.6], FO if i % 2 == 0 else "#c6cbd2", round=.2),
                 box("crimp", [x, y, z-.22], [2.5, .5, .05], FOD, mode="seam", blend=.05),
                 box("crimp2", [x, y, z-.42], [2.5, .5, .05], FOD, mode="seam", blend=.05)]
        foil.append(grp(f"gum{i}", stick))
    paper = [grp("band", [box("o", [0, .9, 2.45], [2.52, 1.72, 1.1], WH, round=.06), box("i", [0, .87, 2.45], [2.34, 1.5, 2], WH, mode="sub"),
                          box("tear", [.3, 1.8, 3.0], [1.4, .6, .5], WH, mode="sub", rotate=[0, 22, 0])])]
    return ("Open carton of stick chewing gum lying flat, four foil wrapped sticks slid out of it through a white paper band.",
            tags("chewing_gum", ["gum", "pack of gum", "stick of gum"], "surface", {"Cardboard": "cardboard", "Metal": "aluminium", "Paper": "paper"}, ["shop"]),
            scaled([L("Cardboard", pack, .8), L("Metal", foil, .3, .9), L("Paper", paper, .7)], .01))

# ================================================================ cotton candy
@design("food/props/food/cotton_candy")
def cotton_candy():
    P, PL, PD, W = "#ffc0d4", "#ffd6e3", "#f7abc6", "#f4f0ea"
    cloud = [ball("core", [0, 2.72, 0], [1.85, 2.3, 1.75], P)]
    rng = random.Random(11)
    n = 30
    for i in range(n):
        u = 1-2*(i+.5)/n; a = i*2.39996+rng.uniform(-.4, .4); q = math.sqrt(1-u*u)
        f = 1.0+.10*(u > .2)*(u < .7)-.12*(u < -.6)
        at = [q*math.cos(a)*.82*f+rng.uniform(-.07, .07), 2.72+u*1.06+rng.uniform(-.07, .07), q*math.sin(a)*.76*f+rng.uniform(-.07, .07)]
        d = rng.uniform(.55, .80)
        cloud.append(ball(f"puff{i}", at, [d*rng.uniform(.85, 1.2), d*rng.uniform(.65, .95), d*rng.uniform(.85, 1.2)], rng.choice([P, P, P, PL]),
                          rotate=[rng.uniform(-35, 35), rng.uniform(0, 180), rng.uniform(-35, 35)], blend=.22))
    for i, (a, y) in enumerate([(.3, 3.1), (2.1, 2.3), (3.7, 3.3), (5.0, 2.5), (1.2, 1.95)]):   # loose wisps
        x, z = math.cos(a), math.sin(a); r = .86 if y > 2.2 else .6
        cloud.append(ball(f"wisp{i}", [x*r, y, z*r*.93], [.42, .2, .28], PL, rotate=[0, -math.degrees(a), 28], blend=.14))
    for i in range(22):   # small tufts that break the outline
        u = 1-2*(i+.5)/22; a = i*2.39996+1.3; q = math.sqrt(1-u*u)
        x, z = q*math.cos(a), q*math.sin(a)
        cloud.append(ball(f"tuft{i}", [x*.90, 2.72+u*1.12, z*.84], [.60, .36, .46], P if i % 3 else PL, rotate=[0, -math.degrees(a), 20+35*((i*7) % 3-1)], blend=.17))
    cone = [lathe("cone", [0, 1.0, 0], [[.015, -1.0], [.055, -.93], [.30, .72], [.34, 1.0]], W),
            box("wrap", [.3, .9, .25], [.02, 1.9, .3], "#d8d2c8", mode="seam", blend=.022, rotate=[0, 40, 9])]
    return ("Pink cloud of spun sugar on a pointed white paper cone.",
            tags("cotton_candy", ["candy floss", "fairy floss", "spun sugar"], "held", {"Sugar": "sugar", "Paper": "paper"}, ["festival"]),
            scaled([L("Sugar", cloud, .95), L("Paper", cone, .7)], .1))

# ================================================================ fruit salad
@design("food/props/food/fruit_salad")
def fruit_salad():
    GL, GLD = "#cfe4ea", "#b7d2da"
    bowl = [lathe("outer", [0, .6, 0], [[0, -.6], [.55, -.59], [.62, -.50], [.93, -.30], [1.12, .02], [1.20, .38], [1.22, .46]], GL),
            lathe("inside", [0, .6, 0], [[0, -.47], [.55, -.44], [.86, -.24], [1.04, .04], [1.12, .38], [1.14, .60]], GLD, mode="sub"),
            grp("lip", [cyl("o", [0, 1.07, 0], 1.245, .07, "#e6f3f6", round=.8), cyl("i", [0, 1.07, 0], 1.14, .3, GL, mode="sub")]),
            cyl("foot", [0, .035, 0], .62, .07, GLD, round=.3)]
    rng = random.Random(4)
    fruit = [lathe("mound", [0, .8, 0], [[0, -.66], [.55, -.60], [.9, -.34], [1.08, -.02], [1.13, .22], [.8, .34], [0, .48]], "#e8a93a")]
    chunk = ["#f6d33c", "#f39322", "#b7d65a", "#f0e27a", "#f9a53a", "#cfe06a"]
    spots = [(0, 0)]+[(r*math.cos(math.tau*i/n+o), r*math.sin(math.tau*i/n+o)) for r, n, o in ((.33, 5, .3), (.64, 10, 0), (.94, 15, .2)) for i in range(n)]
    for i, (x, z) in enumerate(spots):
        r = math.hypot(x, z); y = 1.52-.38*r*r+rng.uniform(-.06, .06)
        x += rng.uniform(-.04, .04); z += rng.uniform(-.04, .04)
        kind = (i*3+rng.randrange(2)) % 7
        if i in (3, 9, 14, 22, 27): kind = 5
        if kind in (0, 1, 2, 3, 4):
            d = rng.uniform(.29, .37)
            fruit.append(box(f"chunk{i}", [x, y, z], [d, d*rng.uniform(.75, 1), d*rng.uniform(.8, 1.15)], rng.choice(chunk), round=.28,
                             rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), rng.uniform(-30, 30)]))
        elif kind == 5:
            fruit.append(ball(f"cherry{i}", [x, y, z], rng.uniform(.30, .34), "#c5202f"))
        else:
            for k in range(3):
                a = k*2.1+i
                fruit.append(ball(f"berry{i}_{k}", [x+.1*math.cos(a), y+.02*k, z+.1*math.sin(a)], .2, "#3b3a7a" if i % 2 else "#7a2355"))
    return ("Glass bowl heaped with fruit salad: cubes of pineapple, mango and melon, cherries and blueberries.",
            tags("fruit_salad", ["salad", "bowl of fruit", "fruit"], "surface", {"Clear_glass": {"material": "clear_glass"}, "Food": "fruit"}, ["kitchen"]),
            scaled([L("Clear_glass", bowl, .06, .1), L("Food", fruit, .45)], .1))

# ================================================================ gingerbread
@design("food/props/food/gingerbread")
def gingerbread():
    B, BD, W = "#b5702e", "#96571f", "#fbf6ea"
    T = .125
    def pad(n, x, y, r, c=B): return S_("cylinder", n, [x, y, 0], [2*r, T, 2*r], c, axis="z", round=.35, blend=.07)
    def limb(n, a, b, r):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy)
        return [pad(n+"a", a[0], a[1], r), box(n+"mid", [(a[0]+b[0])/2, (a[1]+b[1])/2, 0], [l, 2*r, T], B, rotate=[0, 0, math.degrees(math.atan2(dy, dx))], blend=.05), pad(n+"b", b[0], b[1], r)]
    body = [pad("head", 0, 1.23, .34), box("torso", [0, .72, 0], [.50, .60, T], B, round=.25, blend=.08), pad("hips", 0, .55, .28)]
    for sx in (1, -1):
        body += limb(f"arm{sx}", (sx*.14, .86), (sx*.56, .76), .155)+limb(f"leg{sx}", (sx*.14, .52), (sx*.37, .19), .185)
    body.append(box("slab", [0, .8, 0], [3, 3, T], B, mode="intersect", round=.4))
    icing = []
    z = T/2
    def line(n, pts, r=.022):
        for i in range(len(pts)-1):
            icing.append(rod(f"{n}{i}", [pts[i][0], pts[i][1], z], [pts[i+1][0], pts[i+1][1], z], r, W))
        for i, (x, y) in enumerate(pts): icing.append(ball(f"{n}dot{i}", [x, y, z], 2*r, W))
    def zig(n, a, b, amp, k=5):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); px, py = -dy/l, dx/l
        line(n, [(a[0]+dx*i/k+px*amp*(1 if i % 2 else -1), a[1]+dy*i/k+py*amp*(1 if i % 2 else -1)) for i in range(k+1)])
    for sx in (1, -1):
        zig(f"cuff{sx}", (sx*.50, .90), (sx*.53, .63), .035, 4)
        zig(f"sock{sx}", (sx*.20, .17), (sx*.52, .33), .035)
        icing.append(ball(f"eye{sx}", [sx*.115, 1.31, z], [.085, .1, .05], W))
    line("smile", [(-.15, 1.16), (-.08, 1.09), (0, 1.065), (.08, 1.09), (.15, 1.16)])
    for i, y in enumerate((.87, .71, .55)): icing.append(ball(f"button{i}", [0, y, z], [.11, .11, .08], W))
    def lay(n, kids): return grp(n, kids, at=[0, T/2, .78], rotate=[-90, 0, 0])
    return ("Gingerbread man biscuit lying flat, with white icing eyes, smile, three buttons and wavy cuffs.",
            tags("gingerbread", ["gingerbread man", "cookie", "biscuit"], "surface", {"Bread": "bread", "Sugar": "sugar"}, ["kitchen"],
                 sockets={"head": {"takes": "head", "at": [0, .008, -.058], "size": .068, "up": [0, 0, -1], "front": [0, 1, 0]}}),
            scaled([L("Bread", [lay("man", body)], .85), L("Sugar", [lay("icing", icing)], .4)], .1))

# ================================================================ hot chocolate
@design("food/props/food/hot_chocolate")
def hot_chocolate():
    M, MD, RIM, IN, W, W2 = "#cdb6a4", "#b59c8a", "#b98552", "#8a5a41", "#fbf4e8", "#efe3d0"
    mug = [lathe("body", [0, .52, 0], [[0, -.52], [.34, -.515], [.43, -.47], [.485, -.34], [.50, -.10], [.51, .44], [.515, .48]], M),
           grp("handle", [cyl("o", [.56, .52, 0], .31, .15, M, axis="z", round=.6), cyl("i", [.56, .52, 0], .20, .4, M, axis="z", mode="sub"),
                          box("keep", [.80, .52, 0], [.6, .8, .4], M, mode="intersect")], blend=.03),
           lathe("inside", [0, .58, 0], [[0, -.44], [.37, -.42], [.43, -.28], [.445, .42], [.45, .55]], IN, mode="sub"),
           grp("lip", [cyl("o", [0, .995, 0], .522, .06, RIM, round=.8), cyl("i", [0, .995, 0], .447, .3, RIM, mode="sub")])]
    sweets = []
    rng = random.Random(8)
    spots = [(.33*math.cos(math.tau*i/7+.2), .33*math.sin(math.tau*i/7+.2)) for i in range(7)]+[(.11, .06), (-.10, .08), (0, -.12)]
    for i, (x, z) in enumerate(spots):
        sweets.append(box(f"mallow{i}", [x, .89+rng.uniform(-.015, .03)+(.035 if i > 6 else 0), z], [.235, .18, .225], W if i % 3 else W2, round=.45,
                          rotate=[rng.uniform(-28, 28), rng.uniform(0, 180), rng.uniform(-28, 28)]))
    return ("Stoneware mug with a broad handle and a browned rim, small marshmallows floating where the cocoa goes.",
            tags("hot_chocolate", ["cocoa", "hot cocoa", "mug of chocolate"], "surface", {"Ceramic": {"material": "stoneware", "finish": ["glazed"]}, "Sugar": "sugar"}, ["kitchen"],
                 sockets={"drink": {"for": "hot_chocolate", "at": [0, .086, 0], "size": .089}, "steam": {"for": "steam", "at": [0, .105, 0], "size": .06}}),
            scaled([L("Ceramic", mug, .3), L("Sugar", sweets, .8)], .1))

# ================================================================ quesadilla
@design("food/props/food/quesadilla")
def quesadilla():
    TO, TD, SPOT, SPOT2, CH, CHD, ME = "#ecc98c", "#ddb06a", "#b9742e", "#96551f", "#f8b92c", "#eaa21c", "#8a4426"
    Z = -.55
    def half(c, z0=Z): return box("half", [0, .5, z0+1.5], [3.2, 1.4, 3.0], c, mode="intersect")
    def pt(r, a): return [r*math.sin(a), Z+r*math.cos(a)]
    TOP = [[0, .255], [1.0, .262], [1.19, .29], [1.19, .31], [1.02, .355], [.6, .405], [0, .43]]
    bottom = [grp("sheet", [cyl("disc", [0, .05, Z], 1.2, .10, TO, round=.5), half(TO)])]
    top = [lathe("sheet", [0, 0, Z], TOP, TO), half(TO),
           ball("fold", [0, .21, Z+.03], [2.39, .38, .30], TD, blend=.05),
           box("cut", [0, .35, Z+.7], [.028, .4, 1.6], TD, mode="sub", rotate=[0, 24, 0])]
    spots = []
    rng = random.Random(21)
    for i, (r, a, d) in enumerate([(.95, -1.15, .2), (.62, -.85, .26), (.98, -.6, .17), (.35, -.2, .2), (.8, -.2, .25), (1.03, .05, .15), (.75, .42, .17), (.5, .75, .24), (.95, .72, .22),
                                   (.95, 1.22, .18), (.6, 1.3, .14), (.3, -1.3, .15), (.55, .1, .1), (.82, -1.45, .11), (.98, .42, .09), (.22, .5, .11), (.72, -.55, .09)]):
        x, z = pt(r, a)
        spots.append(S_("cylinder", f"spot{i}", [x, .4, z], [d, .6, d*rng.uniform(.6, .9)], SPOT if i % 3 else SPOT2, rotate=[0, rng.uniform(0, 180), 0], blend=.03))
    top.append(grp("toast", [grp("spots", spots), grp("skin", [lathe("skin", [0, .006, Z], TOP, SPOT), half(SPOT, Z+.02)], mode="intersect")]))
    cheese = [grp("slab", [cyl("disc", [0, .175, Z], 1.10, .17, CH, round=.6), half(CH, Z+.04)])]
    for i, (a, w, out) in enumerate([(-1.22, .30, 1.10), (-.78, .42, 1.14), (-.30, .26, 1.11), (.12, .46, 1.15), (.62, .28, 1.11), (1.05, .36, 1.14), (1.38, .2, 1.08)]):
        x, z = pt(out, a)
        cheese.append(ball(f"ooze{i}", [x, .135-.02*(i % 2), z], [w, .17, .25], CH if i % 2 else CHD, rotate=[0, math.degrees(a), 0], blend=.09))
    meat = []
    for i, a in enumerate([-1.05, -.55, -.08, .36, .84, 1.24]):
        x, z = pt(1.11, a)
        meat.append(ball(f"meat{i}", [x, .185+.025*(i % 2), z], [.20+.05*(i % 3), .11, .15], ME, rotate=[0, math.degrees(a), 14*(i % 3-1)]))
        x, z = pt(1.10, a+.13)
        meat.append(ball(f"shred{i}", [x, .16, z], [.11, .07, .12], "#a35a33", rotate=[0, math.degrees(a), -20]))
    return ("Folded and toasted quesadilla cut in two, melted cheese and pulled meat showing at the open edge.",
            tags("quesadilla", ["mexican food", "tortilla", "cheese wrap"], "surface", {"Bread": "bread", "Cheese": "cheese", "Meat": "meat"}, ["kitchen"]),
            scaled([L("Bread", [grp("bottom", bottom), grp("top", top)], .8), L("Cheese", cheese, .35), L("Meat", meat, .6)], .1))

# ================================================================ wedding cake
@design("food/props/food/wedding_cake")
def wedding_cake():
    IC, ICD, PE, PL, FL, FL2, GN = "#f4ecd9", "#e3d7bd", "#fbf3df", "#e9e7e2", "#fffaf0", "#f2e6c9", "#93a878"
    plate = [lathe("stand", [0, .11, 0], [[2.2, -.11], [2.38, -.04], [2.42, .08], [2.34, .11]], PL)]
    cake, deco = [], []
    y = .2
    for t, (r, h) in enumerate([(2.0, 1.55), (1.52, 1.45), (1.06, 1.35)]):
        cake.append(cyl(f"tier{t}", [0, y+h/2, 0], r, h, IC, round=.07))
        n = round(math.tau*r/.22)
        for i in range(n):
            a = math.tau*i/n
            deco.append(ball(f"pearl{t}_{i}", [r*math.sin(a), y+.08, r*math.cos(a)], .22, PE if i % 2 else FL2))
        m = (10, 8, 6)[t]
        for i in range(m):
            a0 = math.tau*i/m
            for k in range(1, 8):
                f = k/8; a = a0+math.tau/m*f; yy = y+h-.27-.36*4*f*(1-f)
                deco.append(ball(f"swag{t}_{i}_{k}", [(r+.02)*math.sin(a), yy, (r+.02)*math.cos(a)], .105+.04*4*f*(1-f), PE))
            x, z = (r+.02)*math.sin(a0), (r+.02)*math.cos(a0)
            deco += [ball(f"knot{t}_{i}", [x, y+h-.24, z], .19, PE), ball(f"drop{t}_{i}", [x, y+h-.45, z], .12, FL2), ball(f"drip{t}_{i}", [x, y+h-.60, z], .085, FL2)]
        y += h
    def rose(n, at, d, tilt, yaw):
        k = [ball("cup", [0, 0, 0], [d, d*.74, d], FL2),
             grp("swirl1", [cyl("o", [0, .3*d, 0], .34*d, .4*d, FL2), cyl("i", [0, .3*d, 0], .27*d, .6*d, FL2, mode="sub")], mode="sub"),
             grp("swirl2", [cyl("o", [.02*d, .34*d, 0], .18*d, .4*d, FL2), cyl("i", [.02*d, .34*d, 0], .11*d, .6*d, FL2, mode="sub")], mode="sub")]
        for i in range(5):
            a = math.tau*i/5
            k.append(grp(f"petal{i}", [ball("p", [0, .05*d, 0], [.74*d, .62*d, .2*d], FL, rotate=[28, 0, 0])], at=[.43*d*math.sin(a), 0, .43*d*math.cos(a)], rotate=[0, math.degrees(a), 0]))
        return grp(n, k, at=at, rotate=[tilt, yaw, 0])
    deco.append(rose("rose_top", [0, y+.55, 0], .78, 0, 0))
    for i in range(6):
        a = math.tau*i/6+.3
        deco.append(rose(f"rose{i}", [.58*math.sin(a), y+.24+.05*(i % 2), .58*math.cos(a)], .58, 30, math.degrees(a)))
    deco.append(ball("bed", [0, y+.1, 0], [1.2, .55, 1.2], FL2))
    return ("Three tiered wedding cake in ivory icing with pearl borders, hanging swags and a crown of sugar roses, on a round stand.",
            tags("wedding_cake", ["cake", "tiered cake", "celebration cake"], "surface", {"Food": "food", "Sugar": "sugar", "Ceramic": "porcelain"}, ["festival"]),
            scaled([L("Ceramic", plate, .25), L("Food", cake, .6), L("Sugar", deco, .45)], .1))


if __name__ == "__main__":
    for t in sys.argv[1:]:
        path, fn = FUN[t]; about, tg, layers = fn(); d = ROOT / path / "candidates"; d.mkdir(exist_ok=True)
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "c01.json", "w"), indent=1)
        print(t)
