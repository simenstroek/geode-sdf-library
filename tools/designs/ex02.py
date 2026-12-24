"""EX02: Latin American plants, altar, food, furniture and toys; Celtic showpieces, trees, well, loom (no reference pictures).
Usage: python tools/designs/ex02.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, drape, frame, spl, R, rot, euler, curve
from he02 import spiral
from he08 import tags
from he16 import fine

def M(m, **k): return {"material": m, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def V(*a): return np.array(a, float)
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def aim(d, side=(0, 0, 1)):
    """Rotation with local y along d."""
    y = unit(d); z = np.array(side, float); z = z-y*(z@y)
    if np.linalg.norm(z) < 1e-6: z = np.array([1., 0, 0]); z = z-y*(z@y)
    z = unit(z); return euler(np.column_stack([np.cross(y, z), y, z]))


# ================================================================ plants
def agave():
    G, G2, GI, SP, SO, ST = "#74ab93", "#619880", "#a9d0b6", "#4a2a1c", "#8a6142", "#9b9486"
    rng = random.Random(3); leaves = []
    def leaf(i, az, el, ln, r, col, teeth):
        a = math.radians(az); h = V(math.sin(a), 0, math.cos(a)); side = V(math.cos(a), 0, -math.sin(a))
        e = math.radians(el); d0 = h*math.cos(e)+V(0, math.sin(e), 0)
        P = [h*.05+V(0, .14, 0)]
        for t, lift in ((.3, -.0), (.58, .02), (.82, .07), (1.0, .15)):
            P.append(P[0]+d0*ln*t+V(0, lift*ln, 0))
        rr = [r*.78, r, r*.82, r*.48, .014]
        nrm = [unit(np.cross(unit(P[min(k+1, 4)]-P[max(k-1, 0)]), -side)) for k in range(5)]
        nrm = [n if n[1] > 0 else -n for n in nrm]
        body = spl("blade", [(*p, q) for p, q in zip(P, rr)], col)
        chan = spl("channel", [(*(P[k]+nrm[k]*rr[k]*1.02), rr[k]*1.02) for k in range(5)], GI, mode="sub")
        tipd = unit(P[4]-P[3])
        kids = [body, chan, spl("spine", [(*(P[4]-tipd*.04), .022), (*(P[4]+tipd*.04), .014), (*(P[4]+tipd*.10), .010)], SP)]
        if teeth:
            c = curve([(*p, q) for p, q in zip(P, rr)], 12); n = len(c)
            for j, f in enumerate((.36, .55, .73)):
                k = int(f*(n-1)); p = c[k][:3]; q = c[k][3]; t = unit(c[min(k+1, n-1)][:3]-c[k-1][:3]); up = unit(np.cross(t, -side)); up = up if up[1] > 0 else -up
                for s in (1, -1):
                    base = p+side*s*q*.90+up*q*.30
                    kids.append(ball(f"tooth{j}{s}", R(base+side*s*.016+t*.012), [.028, .068, .028], SP, rotate=aim(side*s+t*.8+up*.2)))
        return grp(f"leaf{i}", kids)
    i = 0
    for n, el, ln, r, col, a0, teeth in ((7, 14, .86, .160, G2, 0, True), (6, 38, .84, .145, G, 24, True), (5, 60, .80, .120, G, 5, False), (3, 76, .72, .095, GI, 40, False)):
        for k in range(n):
            leaves.append(leaf(i, a0+k*360/n+rng.uniform(-9, 9), el+rng.uniform(-5, 5), ln*rng.uniform(.9, 1.08), r, col, teeth)); i += 1
    leaves.append(spl("heart", [(0, .1, 0, .10), (0, .45, 0, .075), (.01, .78, 0, .04), (.015, .98, 0, .012)], GI))
    leaves.append(spl("heart_spine", [(.015, .94, 0, .018), (.02, 1.07, 0, .010)], SP))
    leaves.append(box("ground_cut", [0, -.5, 0], [4, 1, 4], G2, mode="sub"))
    soil = [lathe("mound", [0, .07, 0], [[.40, -.07], [.39, -.03], [.30, .03], [.16, .07], [0, .09]], SO)]
    stones = [ball(f"stone{k}", [.38*math.sin(k*2.4+.4), .035, .38*math.cos(k*2.4+.4)], [.14+.03*(k % 3), .09, .12], ST, rotate=[0, 50*k, 8]) for k in range(7)]
    stones.append(box("floor", [0, -.5, 0], [4, 1, 4], ST, mode="sub"))
    return ("Rosette of 25 thick channelled leaves in four tiers (each a tapered body with its upper face scooped out), dark tip spines and margin teeth, a furled centre spike, on a low soil mound with stones.",
            tags("plant", ["agave", "maguey", "succulent", "century plant", "cactus"], "ground", {"Leaf": M("leaf"), "Soil": M("soil"), "Stone": M("stone")}),
            [L("Leaf", leaves, .6), L("Soil", soil, .95), L("Stone", stones, .9)])


def nopal():
    G, G2, G3, DOT, FR, FL, FLC, W, SO = "#4f8f4a", "#3f7a3e", "#66a656", "#efe6c4", "#c22f55", "#f2b51f", "#e8701d", "#7a5232", "#9a6c46"
    pads, dots, fruit, flower = [], [], [], []
    def pad(i, base, yaw, roll, w, h, col):
        Mx = rot([0, yaw, 0]) @ rot([0, 0, roll]); c = base+Mx @ V(0, h*.46, 0); t = .12*(w/.46)**.5
        pads.append(grp(f"pad{i}", [ball("p", [0, 0, 0], [w, h, t], col), ball("neck", [0, -h*.33, 0], [w*.45, h*.40, t*.9], col, blend=.04)], at=R(c), rotate=euler(Mx)))
        ds = []
        for u, v in ((0, .26), (-.24, .09), (.24, .09), (0, -.08), (-.22, -.25), (.22, -.25), (-.18, .30), (.18, .30)):
            x, y = u*w, v*h; z = t/2*math.sqrt(max(0, 1-(2*x/w)**2-(2*y/h)**2))
            for s in (1, -1): ds.append(ball(f"areole{len(ds)}", [round(x, 3), round(y, 3), round(s*z, 3)], [.036, .036, .026], DOT))
        dots.append(grp(f"dots{i}", ds, at=R(c), rotate=euler(Mx)))
        return c, Mx, w, h
    def rim(P, ang, sink=.06):
        c, Mx, w, h = P; a = math.radians(ang)
        return c+Mx @ V((w/2-sink*.6)*math.sin(a), (h/2-sink)*math.cos(a), 0)
    a = pad(0, V(0, .10, 0), 12, 0, .54, .70, G2)
    b = pad(1, rim(a, -48), -14, 36, .48, .62, G)
    c = pad(2, rim(a, 42), 30, -32, .46, .64, G)
    d = pad(3, rim(b, -18), 20, 22, .42, .56, G3)
    e = pad(4, rim(b, 52), -35, -10, .34, .44, G)
    f = pad(5, rim(c, -8), -10, -4, .44, .58, G)
    g = pad(6, rim(c, 68), 45, -55, .32, .44, G3)
    h = pad(7, rim(d, 10), -25, 4, .30, .40, G3)
    i_ = pad(8, rim(f, -52), 40, 24, .28, .36, G3)
    k = 0
    for P, angs in ((h, (-42, 2, 44)), (f, (8, 50)), (g, (-25, 20)), (e, (15,)), (d, (-55,))):
        for ang in angs:
            p = rim(P, ang, .0); q = rim(P, ang, -.07); n = unit(q-p); ctr = p+n*.036
            fruit += [ball(f"tuna{k}", R(ctr), [.095, .135, .095], FR, rotate=aim(n)), ball(f"tuna_eye{k}", R(ctr+n*.068), [.045, .03, .045], "#e59a5a", rotate=aim(n))]; k += 1
    for j, (P, ang) in enumerate(((i_, -10), (e, -40), (d, 45), (i_, 55))):
        p = rim(P, ang, .0); n = unit(rim(P, ang, -.07)-p)
        flower.append(grp(f"bloom{j}", [ball("cup", [0, .035, 0], [.09, .12, .09], "#5f9a48"),
                      grp("petals", [ball("petal", [0, 0, 0], [.055, .13, .028], FL, rotate=[38, 0, 0])], at=[0, .092, 0], repeat=rad(8, .030)),
                      ball("heart", [0, .095, 0], [.07, .06, .07], FLC)], at=R(p), rotate=aim(n)))
    trunk = [spl("trunk", [(0, 0, 0, .11), (.01, .10, 0, .085), (0, .18, 0, .07)], W), *[spl(f"root{j}", [(0, .07, 0, .06), (.17*math.sin(j*2.1), .015, .17*math.cos(j*2.1), .025)], W) for j in range(3)], box("floor", [0, -.5, 0], [3, 1, 3], W, mode="sub")]
    soil = [lathe("mound", [0, .045, 0], [[.34, -.045], [.33, -.02], [.22, .02], [0, .045]], SO), *[ball(f"pebble{j}", [.28*math.sin(j*1.9), .025, .28*math.cos(j*1.9)], [.10, .06, .09], "#a89d8b") for j in range(5)], box("floor", [0, -.5, 0], [3, 1, 3], SO, mode="sub")]
    return ("Prickly pear: nine flat oval pads branching from each other's rims, raised pale areoles on both faces, red tunas and yellow blooms on the upper rims, woody foot on a soil mound.",
            tags("cactus", ["prickly pear", "nopal", "opuntia", "plant", "desert plant"], "ground", {"Leaf": M("leaf"), "Leaf_areoles": M("leaf"), "Fruit": M("fruit"), "Flower": M("flower"), "Wood": M("wood"), "Soil": M("soil")}),
            [L("Leaf", pads, .55), L("Leaf_areoles", dots, .8), L("Fruit", fruit, .4), L("Flower", flower, .6), L("Wood", trunk, .9), L("Soil", soil, .95)])


# ================================================================ altar
def marigold(n, p, d, c, c2):
    return [ball(f"{n}_core", R(p), [d*.82, d*.82, d*.82], c),
            ball(f"{n}_ruff", R(p+V(0, 0, d*.12)), [d*.42, d*.42, d*.36], c2, repeat=rad(8, d*.34, "z")),
            ball(f"{n}_eye", R(p+V(0, 0, d*.36)), [d*.44, d*.44, d*.34], c)]
def mini_skull(n, p, s, dot, dot2):
    x, y, z = p; W, K = "#f2eee2", "#2a2024"
    k = [ball("cranium", [0, .60*s, 0], [s, .90*s, .86*s], W), box("jaw", [0, .22*s, .10*s], [.58*s, .40*s, .56*s], W, round=.45),
         ball("eye", [.21*s, .56*s, .41*s], [.30*s, .30*s, .24*s], dot, mode="sub", mirror="x"), ball("pupil", [.21*s, .56*s, .30*s], [.15*s, .15*s, .12*s], K, mirror="x"),
         ball("nose", [0, .36*s, .43*s], [.12*s, .15*s, .14*s], K, mode="sub"), box("mouth", [0, .17*s, .38*s], [.42*s, .035*s, .12*s], K, mode="sub"),
         box("teeth", [0, .17*s, .38*s], [.03*s, .18*s, .12*s], K, mode="sub", repeat=lin(4, 1, 1, .11*s, 0, 0)),
         ball("brow_flower", [0, .88*s, .34*s], [.20*s, .20*s, .14*s], dot2), ball("cheek", [.30*s, .36*s, .33*s], [.11*s]*3, dot2, mirror="x")]
    return grp(n, k, at=[x, y, z])
def altar():
    PINK, TEAL, PURPLE, ORANGE, YEL, BLUE, RED, GREEN = "#d93a7c", "#1f9d96", "#7b3fa0", "#ee7d12", "#f7b718", "#2b6fc2", "#c8332b", "#3f8f3f"
    CREAM, WOOD = "#f1e6cb", "#8a5730"
    cloth, paper, flw, reed, wood, sugar, bread, wax, fruit, sockets = [], [], [], [], [], [], [], [], [], {}
    tiers = ((1.64, .34, .96, 0.00, PINK), (1.28, .34, .66, .34, TEAL), (.92, .32, .38, .68, PURPLE))
    back = -.48
    for i, (w, h, d, y, col) in enumerate(tiers):
        zc = back+d/2; front = back+d
        cloth.append(box(f"tier{i}", [0, y+h/2, zc], [w, h, d], col, round=.04))
        cloth.append(box(f"runner{i}", [0, y+h, zc], [w+.03, .03, d+.03], CREAM, round=.3))
        n = int(w/.205); flagc = (YEL, BLUE, ORANGE, GREEN, CREAM, RED) if i != 1 else (PINK, YEL, PURPLE, ORANGE, CREAM)
        for k in range(n):
            x = (k-(n-1)/2)*(w-.02)/n
            flag = [box("sheet", [0, -.075, 0], [(w-.02)/n-.018, .15, .022], flagc[(k+i) % len(flagc)]),
                    box("point", [0, -.17, 0], [.075, .075, .05], col, rotate=[0, 0, 45], mode="sub"), box("point_r", [.085, -.155, 0], [.07, .07, .05], col, rotate=[0, 0, 45], mode="sub", mirror="x"),
                    ball("punch", [0, -.065, 0], [.055, .055, .1], col, mode="sub"), box("punch2", [.052, -.035, 0], [.022, .022, .1], col, rotate=[0, 0, 45], mode="sub", mirror="x")]
            paper.append(grp(f"flag{i}_{k}", flag, at=R([x, y+h-.015, front+.02])))
        paper.append(box(f"string{i}", [0, y+h-.012, front+.018], [w, .028, .028], CREAM))
    # the arch: two cane bows from the lowest tier, thick with marigolds
    ax, ay, top = .70, .34, 2.06
    def arc(t): return V(ax*math.cos(t), 1.20+(top-1.20-.07)*math.sin(t), -.40)
    pts = [V(ax, ay-.02, -.40), V(ax, .75, -.40)]+[arc(math.radians(a)) for a in range(0, 181, 20)]+[V(-ax, .75, -.40), V(-ax, ay-.02, -.40)]
    reed.append(spl("bow", [(*p, .028) for p in pts], "#6f7d33"))
    seq = [V(ax, y, -.40) for y in (.43, .58, .72, .86, 1.00, 1.13)]+[arc(math.radians(a)) for a in np.linspace(5, 175, 17)]+[V(-ax, y, -.40) for y in (1.13, 1.00, .86, .72, .58, .43)]
    for k, p in enumerate(seq):
        c, c2 = ((ORANGE, "#f59a1e") if k % 2 == 0 else (YEL, "#fbc928"))
        flw += marigold(f"m{k}", p+V(0, 0, .015), .155, c, c2)
    for k, x in enumerate((-.70, .70)): flw += marigold(f"pot_m{k}", V(x, .43, .34), .14, ORANGE, "#f59a1e")+marigold(f"pot_n{k}", V(x*.82, .42, .38), .12, YEL, "#fbc928")
    # portrait on the top step
    wood += [box("frame", [0, 1.20, -.36], [.36, .44, .06], WOOD, round=.15), box("field", [0, 1.20, -.33], [.27, .35, .04], "#e8d3a0", mode="sub"),
             box("strut", [0, 1.09, -.41], [.08, .20, .09], WOOD)]
    wood += [ball("bust", [0, 1.075, -.35], [.20, .13, .04], "#4a3528"), ball("head", [0, 1.21, -.35], [.10, .13, .045], "#b98560"), ball("hair", [0, 1.262, -.355], [.125, .075, .05], "#3a2a22"),
             box("crest", [0, 1.44, -.36], [.14, .07, .05], WOOD, round=.6)]
    sugar += [mini_skull("skull_a", (-.30, 1.015, -.26), .17, BLUE, PINK), mini_skull("skull_b", (.30, 1.015, -.26), .17, PURPLE, ORANGE), mini_skull("skull_c", (0, .695, .07), .20, TEAL, RED)]
    for k, (x, z) in enumerate(((-.40, .07), (.42, .08), (.0, .33))):
        y = .68 if k < 2 else .34
        yy = y+.012
        bread += [ball(f"bun{k}", [x, yy+.045, z], [.22, .13, .22], "#c8843a"), rod(f"bone_a{k}", (x-.08, yy+.092, z), (x+.08, yy+.092, z), .019, "#e3a752", round=.9),
                  rod(f"bone_b{k}", (x, yy+.092, z-.08), (x, yy+.092, z+.08), .019, "#e3a752", round=.9), ball(f"knob{k}", [x, yy+.108, z], [.06, .05, .06], "#e3a752")]
    k = 0
    for x, y, z, h, col in ((-.72, .34, .12, .24, CREAM), (.72, .34, .12, .24, CREAM), (-.54, .34, .32, .16, RED), (.54, .34, .32, .16, BLUE), (-.53, .68, .06, .20, PINK), (.53, .68, .06, .20, YEL), (-.18, 1.00, -.20, .16, CREAM), (.18, 1.00, -.20, .16, CREAM)):
        y += .012
        wax += [cyl(f"candle{k}", [x, y+h/2, z], .030, h, col, round=.15), cyl(f"holder{k}", [x, y+.015, z], .050, .034, "#b0683e", round=.3), rod(f"wick{k}", (x, y+h-.01, z), (x, y+h+.028, z), .009, "#2b2b2b")]
        sockets[f"flame_{k+1}"] = {"for": "fire", "at": R([x, y+h+.02, z]), "size": .03}; k += 1
    for j, (x, z) in enumerate(((-.30, .30), (-.20, .36), (-.255, .325), (.28, .33), (.37, .29))):
        y = .352+(.085 if j == 2 else 0)
        fruit.append(ball(f"orange{j}", [x, y+.052, z], .11, "#f08a18")); fruit.append(ball(f"navel{j}", [x, y+.108, z], .024, "#4f7a2c"))
    lay = {"Cloth": M("cotton", hollow=True), "Paper": M("paper"), "Flower": M("flower"), "Reed": M("reed"), "Wood": M("lumber"), "Sugar": M("sugar"), "Bread": M("bread"), "Wax": M("wax"), "Fruit": M("fruit")}
    return ("Mass: three cloth-covered steps set flush at the back. Added: papel picado pennants with punched holes on every step front, a cane arch from the lowest step thick with marigolds, a framed portrait, three sugar skulls, crossed-bone breads, unlit candles with flame sockets, oranges.",
            tags("altar", ["ofrenda", "day of the dead altar", "dia de muertos", "shrine", "offering table"], "ground", lay, sockets=sockets, setting=["home", "shrine"]),
            [L("Cloth", cloth, .9), L("Paper", paper, .85), L("Flower", flw, .8), L("Reed", reed, .7), L("Wood", wood, .6), L("Sugar", sugar, .55), L("Bread", bread, .7), L("Wax", wax, .35), L("Fruit", fruit, .45)])


# ================================================================ sugar skull (2x life)
def skull_sugar():
    W, K = "#f4f0e6", "#2b2230"; PINK, TEAL, YEL, BLUE, ORANGE, PURPLE, GREEN = "#e2327f", "#14a39a", "#f8bb14", "#2467c9", "#f06d12", "#8436ad", "#43a237"
    mass = [ball("cranium", [0, .235, -.015], [.33, .30, .31], W), box("face", [0, .165, .050], [.235, .17, .18], W, round=.75, blend=.04),
            ball("cheek", [.088, .145, .085], [.10, .085, .11], W, blend=.025, mirror="x"),
            box("jaw", [0, .058, .055], [.175, .112, .165], W, round=.45, blend=.022)]
    F = Field(mass); front = view([0, 0, 0], 0); top = view([0, .235, -.015], 0, 55); side = view([0, .235, -.015], 90); back = view([0, .235, -.015], 180, 10)
    def on(v, a, b): p, n = F.hit(*v(a, b)); return p, n
    cuts = []
    for s in (1, -1):
        p, n = on(front, .068*s, .178); cuts.append(ball(f"socket{s}", R(p+n*.012), [.092, .090, .085], K, mode="sub", blend=.006))
    cuts += [ball("nostril", [.0135, .122, .165], [.027, .044, .07], K, mode="sub", mirror="x", rotate=[0, 0, -28])]
    mouth = [drape(F, "mouth", front, [(-.078, .072), (-.04, .058), (0, .055), (.04, .058), (.078, .072)], .010, K, sink=.006, taper=False, mirror=None)]
    for x in (-.052, -.026, 0, .026, .052):
        yc = .056+(x*x)*2.4
        mouth.append(drape(F, f"stitch{x}", front, [(x, yc+.022), (x, yc), (x, yc-.022)], .010, K, sink=.0065, taper=False, mirror=None))
    icing = []
    def dot(v, a, b, d, c, name):
        p, n = on(v, a, b); icing.append(ball(name, R(p+n*d*.08), [d, d, d*.62], c, rotate=frame(n, [0, 1, 0])))
    def petals(v, a, b, ra, m, pl, pw, c, name, a0=0):
        for k in range(m):
            t = math.radians(a0+360*k/m); u, w = math.cos(t), math.sin(t)
            p, n = on(v, a+ra*u, b+ra*w); p2, _ = on(v, a+(ra+.012)*u, b+(ra+.012)*w)
            y = p2-p; y = unit(y-n*(y@n)); x = np.cross(y, n)
            icing.append(ball(f"{name}{k}", R(p+n*.002), [pw, pl, .016], c, rotate=euler(np.column_stack([x, y, n]))))
    for s, c in ((1, TEAL), (-1, TEAL)): petals(front, .068*s, .178, .058, 10, .040, .028, c, f"eyepetal{s}")
    petals(front, 0, .300, .029, 8, .044, .026, PINK, "bloom", 22); dot(front, 0, .300, .034, YEL, "bloom_eye")
    for s in (1, -1):
        petals(front, .075*s, .286, .016, 6, .024, .018, ORANGE, f"small{s}"); dot(front, .075*s, .286, .020, BLUE, f"small_eye{s}")
        petals(front, .082*s, .122, .013, 5, .022, .017, PURPLE, f"cheek{s}", 90); dot(front, .082*s, .122, .018, YEL, f"cheek_eye{s}")
        for k, (a, b) in enumerate(((.035, .262), (.065, .253), (.100, .245), (.128, .222))): dot(front, a*s, b, .019, (YEL, BLUE, ORANGE, PINK)[k], f"brow{s}{k}")
    for k, (a, b) in enumerate(((0, .240), (0, .216))): dot(front, a, b, .018, (BLUE, ORANGE)[k], f"bridge{k}")
    for s in (1, -1):
        icing.append(drape(F, f"chin{s}", front, [(0, .014), (.022*s, .022), (.044*s, .030), (.055*s, .040)], .0105, GREEN, rise=.006, mirror=None))
        icing.append(drape(F, f"jawline{s}", front, [(.074*s, .132), (.060*s, .112), (.040*s, .098), (.022*s, .100)], .0105, PINK, rise=.006, mirror=None))
        petals(side, -.035*s, .005, .036, 8, .050, .032, YEL if s > 0 else YEL, f"ear{s}") if s > 0 else None
    for az, c in ((90, YEL), (-90, ORANGE)):
        v = view([0, .235, -.015], az); petals(v, 0, 0, .040, 8, .056, .036, c, f"temple{az}"); dot(v, 0, 0, .042, BLUE, f"temple_eye{az}")
    petals(top, 0, .035, .035, 7, .050, .034, BLUE, "crown"); dot(top, 0, .035, .038, ORANGE, "crown_eye")
    petals(back, 0, .0, .048, 9, .060, .038, PINK, "rear"); dot(back, 0, .0, .048, TEAL, "rear_eye")
    for k in range(9):
        t = math.radians(-64+16*k); dot(view([0, .235, -.015], 0, 40), .118*math.sin(t), .075*math.cos(t)-.015, .018, (PINK, BLUE, YEL)[k % 3], f"arc{k}")
    body = mass+cuts+mouth+[box("floor", [0, -.2, 0], [1, .4, 1], W, mode="sub")]
    return ("Sugar skull, twice life size. Mass: a cranium, face, cheekbones and jaw blended as one moulded piece. Cut: deep eye sockets, a heart-shaped nose, a stitched mouth, a flat foot. Added: piped icing petals round the eyes, forehead, temple, crown and back blooms, dots and scrolls in strong colours.",
            tags("skull", ["sugar skull", "calavera", "day of the dead", "candy skull", "decoration"], "surface", {"Sugar": M("sugar", hollow=True), "Sugar_icing": M("sugar")}, depicts="skull", scale=2, setting=["home", "market"]),
            [L("Sugar", body, .55), L("Sugar_icing", icing, .3)])


# ================================================================ pinata
def pinata():
    PINK, TEAL, YEL, BLUE, ORANGE, PURPLE, GREEN, RED, W = "#e62e7e", "#13a89e", "#fbc012", "#2169cf", "#f4700f", "#8a35b3", "#47a836", "#d62f2a", "#f6f0e2"
    paper = []; cen = V(0, .66, 0); Rb = .20
    def fringe(n, y0, y1, r0, r1, c, teeth):
        """One tier of paper fringe: a flared skirt, its lower edge snipped."""
        h = y1-y0
        return grp(n, [lathe("skirt", [0, 0, 0], [[0, y0], [r0+.022, y0+.0015], [r0+.012, y0+h*.35], [r1, y1], [0, y1+.004]], c),
                       box("snip", [0, y0, 0], [.014, h*.9, .05], c, mode="sub", repeat=rad(teeth, r0+.022))])
    cols = [PINK, YEL, TEAL, ORANGE, PURPLE, GREEN, BLUE]
    bands = [fringe(f"ball{i}", -Rb+i*2*Rb/6, -Rb+(i+1)*2*Rb/6+.01, math.sqrt(max(.004, Rb*Rb-(-Rb+i*2*Rb/6+.035)**2)), math.sqrt(max(.002, Rb*Rb-(min(Rb*.97, -Rb+(i+1)*2*Rb/6))**2)), cols[(i*2) % 7], 18) for i in range(6)]
    paper.append(grp("ball", bands+[ball("core", [0, 0, 0], 2*Rb*.93, PURPLE)], at=R(cen)))
    pairs = [(PINK, YEL), (TEAL, W), (ORANGE, PURPLE), (GREEN, YEL), (BLUE, PINK)]
    tips = []
    for k, ang in enumerate((0, 72, 144, 216, 288)):
        a = math.radians(ang); d = V(math.sin(a), math.cos(a), 0); base = cen+d*Rb*.72; ln = .32
        ti = []
        for i in range(5):
            y0, y1 = i*ln/5, (i+1)*ln/5+.014; r0 = .125*(1-i/5.3); r1 = .125*(1-(i+1)/5.3)
            ti.append(fringe(f"t{i}", y0, y1, r0*.93, r1*.9, pairs[k][i % 2], max(8, int(r0*120))))
        ti.append(lathe("tip", [0, 0, 0], [[.028, ln-.02], [.018, ln+.03], [0, ln+.055]], pairs[k][1]))
        paper.append(grp(f"cone{k}", ti, at=R(base), rotate=aim(d)))
        tips.append(base+d*(ln+.03))
    for k, tp in enumerate(tips):
        if k == 0: continue
        for j, (dx, ln, c) in enumerate(((-.035, .34, RED), (0, .42, YEL), (.035, .30, TEAL))):
            c = (pairs[k][0], pairs[k][1], cols[(k+j+2) % 7])[j]
            low = max(.016, tp[1]-ln); n = 6; out = []
            for i in range(n):
                t = i/(n-1); out.append((tp[0]+dx*min(1, t*2)+.020*math.sin(t*9+j*2), tp[1]-(tp[1]-low)*t, tp[2]+(j-1)*.022*min(1, t*2), .013))
            paper.append(spl(f"streamer{k}_{j}", out, c))
    tt = tips[0]
    rope = [spl("loop", [(0, tt[1]-.02, 0, .013), (-.045, tt[1]+.045, 0, .013), (0, tt[1]+.09, 0, .013), (.045, tt[1]+.045, 0, .013), (0, tt[1]-.02, 0, .013)], "#c9a86a")]
    low = min(p[3] and p[1]-p[3] for x in paper if "points" in x for p in x["points"])
    paper = [grp("pinata", paper, at=[0, R([-low])[0], 0])]; rope = [grp("cord", rope, at=[0, R([-low])[0], 0])]
    return ("Seven-colour fringed ball with five long fringed cones in a star, each tier a flared skirt with a snipped edge, three wavy streamers from four of the tips, and a hanging loop at the top.",
            tags("pinata", ["star pinata", "piñata", "party decoration", "fiesta", "toy"], "ceiling", {"Paper": M("paper", hollow=True), "Rope": M("rope")}, setting=["home", "market"]),
            [L("Paper", [grp("all", paper, size=.96)], .85), L("Rope", [grp("all", rope, size=.96)], .9)])


# ================================================================ food
def tacos():
    TOR, TOA, MEAT, MEAT2, LET, TOM, CHE, ONI = "#f0cd7e", "#d09a48", "#7a3c22", "#9c5430", "#5aa337", "#d8352a", "#f6c52e", "#f3efe0"
    CL, BL, W = "#b35f3a", "#2457a8", "#f1ead6"
    plate = [lathe("plate", [0, 0, 0], [[0, 0], [.135, .001], [.150, .006], [.190, .030], [.192, .036], [.186, .039], [0, .0395]], W),
             lathe("well", [0, 0, 0], [[0, .012], [.10, .0125], [.145, .016], [.178, .0355], [.182, .06], [0, .061]], W, mode="sub")]
    paint = [ball("rim_dots", [0, .0365, 0], [.022, .007, .012], BL, repeat=rad(24, .178)),
             grp("ring", [cyl("o", [0, .0165, 0], .146, .008, BL), cyl("i", [0, .0165, 0], .136, .05, BL, mode="sub")])]
    tort, meat, veg, tom, che = [], [], [], [], []
    rng = random.Random(5); r = .082; y0 = .016
    for t, x in enumerate((-.094, 0, .094)):
        yaw = (-7, 2, 9)[t]
        def place(shapes, n): return grp(n, shapes, at=[x, y0, -.005*(t == 1)], rotate=[0, yaw, 0])
        halves = []
        for s in (1, -1):
            halves.append(grp(f"flap{s}", [grp("disc", [cyl("d", [0, r, 0], r, .0095, TOR, axis="x", round=.3), box("keep", [0, r*.52, 0], [.05, r*1.04+0, 2.2*r], TOR, mode="intersect")], at=[0, -r*.42, 0])], at=[s*.0135, .006, 0], rotate=[0, 0, -s*13]))
        halves = []
        for s in (1, -1):
            disc = [cyl("d", [0, 0, 0], r, .010, TOR, axis="x", round=.25), box("half", [0, -r, 0], [.1, 2*r, 3*r], TOR, mode="sub")]
            for k in range(7):
                a = rng.uniform(.25, 2.9); q = rng.uniform(.3, .85)*r
                disc.append(ball(f"toast{k}", [s*.0042, q*math.sin(a), q*math.cos(a)], [.0035, .010, .013], TOA))
            halves.append(grp(f"flap{s}", disc, at=[s*.009, .010, 0], rotate=[0, 0, -s*14]))
        halves.append(cyl("fold", [0, .011, 0], .0145, 1.9*r, TOR, axis="z", round=.3))
        tort.append(place(halves, f"taco{t}"))
        bed = [spl("mince", [(0, .030, -.062, .016), (0, .038, 0, .022), (0, .030, .062, .016)], MEAT)]
        for k in range(9):
            z = -.062+.0155*k; bed.append(ball(f"chunk{k}", [rng.uniform(-.014, .014), .058+rng.uniform(-.006, .010)-abs(z)*.18, z], [.027, .022, .022], (MEAT, MEAT2)[k % 2], rotate=[rng.uniform(-30, 30), rng.uniform(0, 90), 0]))
        meat.append(place(bed, f"meat{t}"))
        veg.append(place([ball(f"lettuce{k}", [rng.uniform(-.016, .016), .073-abs(z)*.22+rng.uniform(-.004, .006), z], [.034, .012, .024], (LET, "#77bd45")[k % 2], rotate=[rng.uniform(-35, 35), rng.uniform(-40, 40), rng.uniform(-35, 35)]) for k, z in enumerate((-.060, -.035, -.012, .014, .040, .062))]
                         + [box(f"onion{k}", [rng.uniform(-.014, .014), .086-abs(z)*.2, z], [.011, .009, .011], ONI, rotate=[20, 40*k, 10]) for k, z in enumerate((-.030, .018, .046))], f"greens{t}"))
        tom.append(place([box(f"tomato{k}", [rng.uniform(-.013, .013), .084-abs(z)*.22, z], [.019, .017, .019], TOM, round=.25, rotate=[rng.uniform(-25, 25), rng.uniform(0, 80), rng.uniform(-25, 25)]) for k, z in enumerate((-.050, -.006, .030, .056))], f"tomatoes{t}"))
        che.append(place([rod(f"cheese{k}", (-.016, .082-abs(z)*.2, z-.012), (.016, .086-abs(z)*.2, z+.010), .0045, CHE, round=.6) for k, z in enumerate((-.040, -.018, .006, .040))], f"cheeses{t}"))
    def wedge(n, at, yaw):
        k = [ball("rind", [0, 0, 0], [.086, .086, .086], "#3f8f2a"), ball("pith", [0, 0, 0], [.073, .073, .073], "#e9f0b0"), ball("pulp", [0, 0, 0], [.064]*3, "#bfdc45"),
             box("cut_a", [-.06, 0, 0], [.12, .2, .2], "#cfe660", mode="sub", rotate=[0, 0, 0])]
        flat = [box("face_a", [0, 0, 0], [.2, .2, .2], "#3f8f2a")]
        g = [ball("skin", [0, 0, 0], [.088]*3, "#3f8f2a"),
             grp("wa", [box("a", [0, .1, 0], [.2, .2, .2], "#d4ea6a")], rotate=[34, 0, 0], mode="intersect"),
             grp("wb", [box("b", [0, .1, 0], [.2, .2, .2], "#d4ea6a")], rotate=[-34, 0, 0], mode="intersect"),
             grp("rays", [box("ray", [0, .022, 0], [.0035, .030, .2], "#f2f7c4")], repeat=rad(5, 0), mode="sub")]
        g = g[:3]
        for s in (1, -1):
            a = math.radians(34*s); nrm = V(0, math.sin(-a), math.cos(a))
        return grp(n, g, at=at, rotate=[0, yaw, 0])
    lime = [wedge("wedge", [.012, .014, .122], 90)]
    lime = [grp("lime", [ball("rind", [0, 0, 0], [.075, .075, .100], "#3c8a27"),
                         box("flat", [0, .05, 0], [.2, .1, .2], "#cfe667", mode="sub"),
                         ball("pith", [0, .001, 0], [.064, .006, .088], "#eef3c0"), ball("pulp", [0, .002, 0], [.053, .0065, .076], "#c3df48"),
                         grp("rays", [box("ray", [0, 0, .02], [.004, .02, .042], "#eef3c0")], at=[0, .006, 0], repeat=rad(7, 0))], at=[.040, .045, .120], rotate=[-20, 62, 0])]
    chile = [spl("chile", [(-.085, .026, .112, .014), (-.052, .028, .128, .015), (-.022, .028, .132, .011), (-.004, .032, .128, .006)], "#2f7d28"), spl("stalk", [(-.083, .027, .112, .006), (-.100, .040, .102, .0045)], "#5a7a30")]
    lay = {"Ceramic": M("ceramic"), "Ceramic_paint": M("ceramic"), "Bread": M("bread"), "Meat": M("meat"), "Vegetable": M("vegetable"), "Vegetable_tomato": M("vegetable"), "Cheese": M("cheese"), "Fruit": M("fruit"), "Vegetable_chile": M("vegetable")}
    return ("A glazed plate with a painted blue rim, three folded tortillas standing side by side (two half discs and a fold, toasted spots), each filled with meat chunks, lettuce, onion, tomato dice and cheese shreds, a lime half and a green chile.",
            tags("taco", ["tacos", "plate of tacos", "mexican food", "food", "meal"], "surface", lay, setting=["home", "tavern", "market"]),
            [L("Ceramic", plate, .25), L("Ceramic_paint", paint, .25), L("Bread", tort, .8), L("Meat", meat, .6), L("Vegetable", veg, .6), L("Vegetable_tomato", tom, .4), L("Cheese", che, .5), L("Fruit", lime, .4), L("Vegetable_chile", chile, .35)])


def tamales():
    CL, CD, CR, H1, H2, H3, TIE, MASA = "#a9532f", "#6e3420", "#efdcae", "#dcc27a", "#cdb06a", "#e8d596", "#8f7a3a", "#f0c95a"
    P = [(0, 0), (.110, .001), (.130, .010), (.160, .060), (.172, .110), (.166, .160), (.148, .196), (.144, .210), (.160, .232), (.158, .240), (.140, .240), (.130, .214), (.150, .150), (.150, .085), (.12, .035), (0, .030)]
    outer = [(0, 0), (.110, .001), (.132, .012), (.160, .055), (.174, .110), (.168, .160), (.150, .198), (.146, .212), (.163, .232), (.160, .243)]
    pot = [lathe("body", [0, 0, 0], [[r, y] for r, y in outer]+[[0, .244]], CL),
           lathe("hollow", [0, 0, 0], [[0, .03], [.11, .036], [.15, .09], [.154, .15], [.136, .205], [.140, .26], [0, .27]], CD, mode="sub"),
           grp("handles", [grp("h", [cyl("o", [0, 0, 0], .048, .030, CL, axis="z", round=.4), cyl("i", [0, 0, 0], .024, .1, CL, axis="z", mode="sub"), box("clip", [-.05, 0, 0], [.1, .2, .1], CL, mode="sub")], at=[.166, .165, 0])], mirror="x")]
    paint = [grp("band", [lathe("b", [0, 0, 0], [[.170, .090], [.176, .100], [.177, .116], [.173, .132]], CR), cyl("in", [0, .11, 0], .160, .1, CR, mode="sub")]),
             grp("zig", [box("z", [0, 0, 0], [.022, .022, .014], CD, rotate=[0, 0, 45])], at=[0, .111, 0], repeat=rad(22, .176))]
    husk, ties = [], []
    rng = random.Random(9)
    def bundle(n, at, d, ln, col, rr=.040):
        k = [lathe("body", [0, 0, 0], [[.0, 0], [rr*.8, .012], [rr, .06], [rr*1.02, ln*.52], [rr*.86, ln*.70], [rr*.38, ln*.80], [rr*.30, ln*.85], [0, ln*.87]], col),
             box("fold", [0, ln*.45, rr], [.008, ln*.66, .012], "#a98c4a", mode="sub", repeat=rad(1, 0)),
             grp("ribs", [box("r", [0, 0, 0], [.008, ln*.62, .014], "#927a34")], at=[0, ln*.40, 0], repeat=rad(7, rr*1.0), mode="sub"),
             *[spl(f"tip{j}", [(0, ln*.82, 0, .013), (rr*.38*math.cos(t), ln*.87, rr*.38*math.sin(t), .013), (rr*.70*math.cos(t), ln*(.915+.02*(j % 2)), rr*.70*math.sin(t), .010)], col) for j, t in enumerate((.3, 1.9, 3.4, 5.0))]]
        husk.append(grp(n, k, at=R(at), rotate=aim(d)))
        ties.append(grp(n+"_tie", [cyl("band", [0, 0, 0], rr*.50, .016, TIE, round=.7), ball("knot", [0, 0, rr*.5], [.02, .018, .016], TIE)], at=R(V(*at)+unit(d)*ln*.805), rotate=aim(d)))
    k = 0
    for ang in range(0, 360, 45):
        a = math.radians(ang+10); d = (math.sin(a)*.10, 1, math.cos(a)*.10)
        bundle(f"tamal{k}", (.072*math.sin(a), .112+rng.uniform(-.012, .012), .072*math.cos(a)), d, .250+rng.uniform(-.015, .02), (H1, H2, H3)[k % 3], .045); k += 1
    for ang in (30, 150, 270):
        a = math.radians(ang); bundle(f"tamal{k}", (.028*math.sin(a), .165, .028*math.cos(a)), (math.sin(a)*.10, 1, math.cos(a)*.10), .275, (H3, H1, H2)[k % 3]); k += 1
    # one opened beside the pot: husk laid flat, the masa on it
    def strip(n, dz, r, c, y=.012): return spl(n, [(dz*.15, y, -.145, .010), (dz*.8, y, -.085, r*.8), (dz, y, .0, r), (dz*.8, y, .075, r*.8), (dz*.2, y+.014, .150, .010)], c)
    openh = [grp("husk", [strip("mid", 0, .024, H3), strip("left", -.040, .022, H1, .018), strip("right", .040, .022, H1, .018),
                          box("vein", [0, .045, 0], [.006, .04, .4], "#927a34", mode="sub", repeat=lin(4, 1, 1, .026, 0, 0))], at=[.140, .0, .185], rotate=[0, 55, 0])]
    husk += openh
    masa = [grp("tamal_open", [S("cylinder", "masa", [0, .050, -.005], [.066, .150, .066], MASA, axis="z", round=.6), ball("filling", [0, .082, .005], [.030, .022, .095], "#b23a24"), ball("pepper", [.006, .090, -.02], [.016, .012, .03], "#3f7f2a")], at=[.140, .0, .185], rotate=[0, 55, 0])]
    husk.append(box("floor", [0, -.1, 0], [1, .2, 1], H2, mode="sub"))
    return ("A wide clay pot with loop handles and a painted band, open and hollow, packed with eleven husk-wrapped tamales standing up, pinched and tied near the top; one unwrapped on its husk beside the pot.",
            tags("tamale", ["tamales", "pot of tamales", "steamer pot", "mexican food", "food"], "ground", {"Terracotta": M("terracotta", hollow=True), "Terracotta_paint": M("terracotta"), "Leaf": M("leaf"), "Rope": M("fibre") if False else M("raffia"), "Cheese": M("bread")}, setting=["home", "market"]),
            [L("Terracotta", pot, .75), L("Terracotta_paint", paint, .6), L("Leaf", husk, .85), L("Rope", ties, .9), L("Cheese", masa, .7)])


# ================================================================ furniture
def bench():
    I, IL, W, W2 = "#2f6b50", "#c9a344", "#b0733c", "#9c6231"
    iron, brass, wood = [], [], []
    def bar(n, pts, r, x): return spl(n, [(x, y, z, r) for z, y in pts], I)
    def sc(n, cz, cy, r0, turns, a0, hand, r, x, lead=()):
        p = spiral(cz, cy, r0, r0*.22, turns, a0, hand, 10)
        return spl(n, [(x, y, z, r) for z, y in [*lead, *p]], I)
    end = []
    for n, pts, r in (("front_leg", [(.27, .03), (.22, .10), (.17, .22), (.19, .34), (.24, .42)], .030), ("back_leg", [(-.30, .03), (-.23, .13), (-.19, .28), (-.20, .43), (-.24, .62), (-.30, .82), (-.33, .93)], .032),
                      ("seat_rail", [(.25, .415), (.05, .405), (-.21, .42)], .026), ("arm", [(-.245, .66), (-.08, .665), (.10, .645), (.24, .655), (.30, .625)], .030),
                      ("stretcher", [(-.20, .20), (-.02, .265), (.175, .20)], .020)):
        end.append(bar(n, pts, r, 0))
    end += [sc("arm_scroll", .262, .575, .068, 1.35, 62, -1, .024, 0), sc("front_foot", .292, .070, .050, 1.2, 250, 1, .021, 0, [(.24, .045)]), sc("back_foot", -.315, .070, .050, 1.2, 290, -1, .021, 0, [(-.25, .045)]),
            sc("crest_scroll", -.29, .945, .055, 1.3, 190, -1, .022, 0, [(-.335, .90)]),
            sc("in_a", .02, .545, .095, 1.6, -90, 1, .018, 0, [(-.20, .42), (-.09, .44)]), sc("in_b", -.125, .555, .060, 1.4, -90, -1, .017, 0, [(-.02, .43)]),
            sc("in_c", .155, .545, .070, 1.4, -90, -1, .017, 0, [(.20, .43)]), sc("low", -.02, .32, .052, 1.3, 90, 1, .016, 0, [(.0, .41)])]
    end += [box("pad_f", [0, .016, .27], [.11, .032, .10], I, round=.3), box("pad_b", [0, .016, -.30], [.11, .032, .10], I, round=.3)]
    for s, x in ((1, .83), (-1, -.83)): iron.append(grp(f"end{s}", end, at=[x, 0, 0]))
    for i, (z, y) in enumerate(((.215, .446), (.115, .442), (.015, .440), (-.085, .443), (-.175, .452))):
        wood.append(box(f"seat{i}", [0, y, z], [1.78, .036, .083], (W, W2)[i % 2], round=.3))
    for i, (y, z) in enumerate(((.585, -.205), (.695, -.238), (.805, -.272))):
        wood.append(box(f"back{i}", [0, y, z+.012], [1.74, .088, .034], (W, W2)[i % 2], round=.3, rotate=[-17, 0, 0]))
    # top rail and middle medallion in iron
    iron.append(spl("top_rail", [(-.83, .925, -.318, .026), (-.40, .945, -.322, .026), (0, 1.00, -.325, .028), (.40, .945, -.322, .026), (.83, .925, -.318, .026)], I))
    iron.append(box("mid_leg_rail", [0, .415, .02], [.05, .04, .44], I))
    for s in (1, -1):
        p = spiral(s*.135, .985, .062, .014, 1.3, 180 if s > 0 else 0, s, 10)
        iron.append(spl(f"crest{s}", [(s*.02, 1.02, -.322, .019), *[(x, y, -.322, .018) for x, y in p]], I))
    iron.append(box("splat", [0, .70, -.262], [.075, .56, .03], I, rotate=[-17, 0, 0], round=.3))
    brass += [cyl("medal", [0, .705, -.236], .085, .03, IL, axis="z", round=.35, rotate=None) if False else S("cylinder", "medal", [0, .70, -.232], [.17, .034, .17], IL, rotate=[73, 0, 0], round=.3),
              grp("petals", [ball("p", [0, 0, 0], [.034, .062, .022], I)], at=[0, .705, -.213], repeat=rad(8, .045, "z")), ball("boss", [0, .705, -.212], [.045, .045, .03], IL)]
    for x in (-.83, .83):
        brass += [ball(f"knob{x}", [x, .575, .263], [.07, .055, .055], IL), ball(f"knob_top{x}", [x, .945, -.29], [.072, .062, .062], IL)]
    for x in (-.80, .80):
        for i, (z, y) in enumerate(((.215, .466), (.015, .460), (-.175, .472))): brass.append(ball(f"bolt{x}{i}", [x, y, z], [.028, .016, .028], IL))
    lay = {"Metal": M("cast_iron", finish=["painted"]), "Metal_brass": M("brass"), "Wood": M("lumber", finish=["varnished"]) if False else M("lumber")}
    return ("Two cast iron end frames with curved legs, scrolled feet, arms and crest and S-scroll filling; five seat slats and three leaning back slats bolted across; an arched iron top rail with twin scrolls and a middle splat with a brass rosette.",
            tags("bench", ["park bench", "plaza bench", "iron bench", "garden seat", "seat"], "ground", lay, style=["ornate"], setting=["street", "garden"]),
            [L("Metal", iron, .4, .7), L("Metal_brass", brass, .35, 1), L("Wood", wood, .55)])


def hammock():
    W, WD, ROPE = "#8a5a34", "#5f3b22", "#d8bd82"
    COLS = ["#f2ead2", "#d8322c", "#f59214", "#fbc81c", "#14a39c", "#2560c0", "#e12f80", "#14a39c", "#fbc81c", "#f59214", "#d8322c", "#f2ead2"]
    a = 1.02
    def y_at(x, u): t = x/a; return .62+.30*t*t+.17*u*u*(1-.6*t*t)
    def z_at(x, u): t = x/a; return u*(.50-.19*t*t*t*t-.04*t*t)
    xs = [-a, -.76, -.50, -.25, 0, .25, .50, .76, a]
    cloth, rope, fringe = [], [], []
    n = len(COLS)
    for i, c in enumerate(COLS):
        u = -1+2*i/(n-1)
        cloth.append(spl(f"stripe{i}", [(x, y_at(x, u), z_at(x, u), .052) for x in xs], c))
    for s in (1, -1):
        cloth.append(spl(f"hem{s}", [(x, y_at(x, s)+.02, z_at(x, s*1.04), .036) for x in xs], COLS[5]))
        k = 0
        for x in np.linspace(-.80, .80, 15):
            y, z = y_at(x, s), z_at(x, s*1.05)
            fringe.append(spl(f"tassel{s}_{k}", [(x, y, z, .020), (x, y-.09, z+s*.012, .016), (x, y-.20, z+s*.018, .024), (x, y-.235, z+s*.018, .014)], COLS[(k % 3)+1])); k += 1
    posts = []
    for s in (1, -1):
        px = s*1.62
        posts += [rod(f"post{s}", (s*1.50, .02, 0), (px+s*.04, 1.42, 0), .072, W, round=.15), ball(f"cap{s}", [px+s*.045, 1.45, 0], [.17, .11, .17], WD),
                  box(f"foot{s}", [s*1.50, .06, 0], [.17, .12, .92], WD, round=.15), rod(f"strut{s}a", (s*1.515, .50, 0), (s*1.50, .11, .36), .040, W), rod(f"strut{s}b", (s*1.515, .50, 0), (s*1.50, .11, -.36), .040, W),
                  cyl(f"peg{s}", [s*1.56, 1.20, 0], .036, .30, WD, axis="z", round=.3)]
        bx = s*a
        rope.append(spl(f"spreader{s}", [(bx, y_at(bx, u), z_at(bx, u), .040) for u in (-1, -.5, 0, .5, 1)], ROPE))
        hook = V(s*1.555, 1.21, 0)
        for j, u in enumerate((-1, -.6, -.2, .2, .6, 1)):
            p = V(bx, y_at(bx, u), z_at(bx, u)); rope.append(rod(f"cord{s}_{j}", p, hook, .016, ROPE))
        rope.append(grp(f"knot{s}", [cyl("wrap", [0, 0, 0], .060, .09, ROPE, axis="x", round=.6)], at=R(hook-V(s*.03, 0, 0))))
    posts.append(box("sill", [0, .045, 0], [3.0, .07, .13], WD, round=.15))
    return ("Two leaning timber posts on cross feet with struts, joined by a ground sill. The cloth is twelve coloured stripes in a catenary sag, cupped across, with blue hems, tasselled fringe along both sides, end cords gathered to a peg on each post.",
            tags("hammock", ["hammock on posts", "swing bed", "bed", "woven hammock"], "ground", {"Wood": M("lumber"), "Cloth": M("cotton"), "Cloth_fringe": M("cotton"), "Rope": M("rope")}, setting=["garden", "home"]),
            [L("Wood", posts, .7), L("Cloth", cloth, .9), L("Cloth_fringe", fringe, .9), L("Rope", rope, .9)])


# ================================================================ antlered god mask
def mask():
    B, BL, BD, AN, AN2, G, GD = "#9a7236", "#b9904a", "#4e3718", "#d9c49a", "#b59a6c", "#d6a93a", "#8f6a1e"
    mass = [ball("skull", [0, .455, -.02], [.300, .260, .175], B),
            spl("jaw", [(.118, .46, .0, .040), (.108, .335, .018, .044), (.062, .262, .040, .046), (0, .240, .052, .048)], B, .03, mirror="x"),
            box("face", [0, .37, .010], [.225, .245, .115], B, round=.6, blend=.035),
            spl("cheek", [(.038, .392, .070, .026), (.088, .398, .056, .032), (.130, .430, .020, .030)], B, .022, mirror="x"),
            spl("brow", [(.014, .470, .092, .022), (.060, .492, .090, .028), (.112, .486, .062, .026), (.140, .462, .020, .020)], B, .014, mirror="x"),
            spl("nose", [(0, .478, .080, .016), (0, .425, .100, .019), (0, .378, .128, .024)], B, .012),
            ball("nostril_wing", [.022, .372, .103], [.038, .030, .040], B, blend=.008, mirror="x"),
            ball("chin", [0, .252, .062], [.095, .070, .075], B, blend=.022)]
    F = Field(mass); front = view([0, 0, 0], 0)
    face = []
    for s in (1,):
        p, n = F.hit(*front(.062, .442))
        face.append(ball("socket", R(p+n*.012), [.090, .052, .062], BD, mode="sub", blend=.012, mirror="x", rotate=[0, 0, 8]))
        face.append(ball("eyeball", R(p-n*.022), [.066, .040, .048], BL, mirror="x", rotate=[0, 0, 8]))
        z = p[2]-n[2]*.022+.024
        face.append(spl("lid_up", [(.029, .438, z-.012, .010), (.046, .456, z+.001, .0115), (.068, .461, z+.001, .0115), (.090, .452, z-.010, .010), (.102, .444, z-.022, .010)], B, mirror="x"))
        face.append(spl("lid_low", [(.029, .436, z-.012, .010), (.048, .427, z-.002, .010), (.074, .427, z-.004, .010), (.094, .440, z-.016, .010)], B, mirror="x"))
        face.append(ball("pupil", [.063, .444, z+.004], [.020, .022, .018], BD, mode="sub", mirror="x"))
    face += [ball("nostril", [.019, .358, .112], [.016, .012, .030], BD, mode="sub", mirror="x")]
    face += [drape(F, "brow_line", front, [(.012, .488), (.055, .512), (.100, .508), (.134, .480)], .0115, BD, sink=.007, blend=.002),
             drape(F, "brow_braid", front, [(.016, .516), (.055, .535), (.100, .530), (.130, .506)], .012, BL, rise=.008)]
    # forehead triskele and cheek spirals in raised wire
    orn = []
    for k in range(3):
        a0 = math.radians(90+120*k); cx, cy = .019*math.cos(a0), .540+.021*math.sin(a0)
        q = spiral(cx, cy, .018, .003, 1.15, math.degrees(a0)+180, 1, 10)
        orn.append(drape(F, f"tri{k}", front, [(0, .540), *q], .010, BL, rise=.008, taper=False, mirror=None))
    q = spiral(.092, .366, .026, .004, 1.5, 80, -1, 10)
    orn.append(drape(F, "cheek_spiral", front, [(.125, .420), (.118, .398), *q], .010, BL, rise=.007, taper=False))
    moust = [spl("moustache", [(.006, .338, .118, .020), (.045, .328, .113, .022), (.092, .305, .082, .019), (.135, .298, .055, .015), (.163, .318, .040, .012), (.158, .345, .038, .011), (.140, .338, .040, .010)], BL, mirror="x"),
             spl("moustache2", [(.012, .328, .112, .012), (.060, .306, .102, .013), (.098, .278, .074, .012), (.135, .262, .048, .011), (.160, .272, .038, .010)], BL, mirror="x")]
    mouth = [spl("lip_up", [(0, .318, .100, .012), (.026, .315, .096, .012), (.050, .303, .082, .010)], B, mirror="x"),
             spl("lip_low", [(0, .286, .098, .014), (.026, .291, .092, .013), (.048, .301, .080, .010)], B, mirror="x"),
             ball("gap", [0, .302, .102], [.078, .016, .036], BD, mode="sub")]
    beard = []
    for i, (x0, y0, x1, y1, z1) in enumerate(((0, .262, 0, .140, .060), (.028, .264, .046, .150, .052), (.056, .274, .090, .175, .040), (.083, .292, .128, .212, .026))):
        for s in ((1,) if i == 0 else (1, -1)):
            mx, my = (x0+x1)/2*s, (y0+y1)/2
            pts = [(x0*s, y0, .072-i*.010, .017), (mx+.012*s, my+.012, .096-i*.014, .018), (x1*s-.004*s, y1+.016, z1+.014, .014), (x1*s+.012*s, y1-.004, z1, .011), (x1*s+.026*s, y1+.012, z1-.004, .010)]
            beard.append(spl(f"lock{i}{s}", pts, (BL, B)[i % 2]))
    hair = []
    for i, (a, rr) in enumerate(((-72, .0), (-50, .0), (-28, .0), (28, .0), (50, .0), (72, .0))):
        t = math.radians(a); x, y = .148*math.sin(t), .455+.130*math.cos(t)
        hair.append(spl(f"hair{i}", [(x*.82, .455+(y-.455)*.80, .050, .015), (x*1.02, y, .028, .019), (x*1.14+.004*(1 if x > 0 else -1), .455+(y-.455)*1.04-.022, .006, .014)], BL))
    for s in (1, -1):
        hair.append(spl(f"sidelock{s}", [(s*.136, .500, .012, .020), (s*.158, .420, .012, .022), (s*.150, .350, .012, .018), (s*.170, .320, .012, .013), (s*.186, .340, .012, .011)], BL))
    ears = [grp("ear", [ball("leaf", [0, 0, 0], [.135, .058, .034], B), ball("cup", [.008, 0, .022], [.095, .032, .030], BD, mode="sub")], at=[.190, .470, -.015], rotate=[0, 0, 24], mirror="x")]
    hollow = [ball("back", [0, .39, -.075], [.235, .30, .150], BD, mode="sub", blend=.01), box("back_flat", [0, .5, -.235], [1, 1, .34], BD, mode="sub")]
    bronze = mass+face+mouth+[*orn, *moust, *beard, *hair, *ears]+hollow
    # antlers: one beam and four tines each side
    def tine(n, pts, c=AN): return spl(n, pts, c, .006, mirror="x")
    antler = [tine("beam", [(.070, .545, -.020, .030), (.140, .640, -.030, .029), (.245, .690, -.030, .026), (.330, .765, -.010, .022), (.348, .868, .0, .017), (.318, .945, .010, .010)]),
              tine("brow_tine", [(.098, .585, -.018, .022), (.100, .655, .040, .018), (.075, .720, .075, .010)]),
              tine("bez_tine", [(.185, .666, -.030, .021), (.170, .760, -.015, .017), (.130, .838, .005, .010)]),
              tine("trez_tine", [(.292, .725, -.022, .019), (.385, .740, -.005, .016), (.450, .805, .015, .010)]),
              tine("crown_tine", [(.342, .815, -.004, .018), (.288, .865, .012, .015), (.245, .938, .022, .010)]),
              grp("burr", [ball("b", [0, 0, 0], [.020]*3, AN2, repeat=rad(9, .030))], at=[.084, .562, -.022], rotate=[0, 0, -38], mirror="x")]
    # the torc under the chin: two gold wires twisted round a horseshoe, ball ends
    torc = []; Rt = .125; cy = .162; z0 = .015
    for k in range(2):
        pts = []; m = 56
        for i in range(m+1):
            t = math.radians(128+284*i/m); tw = 2*math.pi*i/m*9+math.pi*k
            rr = Rt+.0105*math.cos(tw)
            pts.append((rr*math.cos(t), cy+rr*math.sin(t)*.98, z0+.0105*math.sin(tw)+.03*max(0, -math.sin(t)), .0125))
        torc.append(spl(f"wire{k}", pts, (G, "#c4962e")[k]))
    for s, t in ((1, math.radians(128)), (-1, math.radians(52))):
        e = V(Rt*math.cos(t), cy+Rt*math.sin(t)*.98, z0)
        torc += [ball(f"knob{s}", R(e), [.052, .052, .046], G), ball(f"knob_cap{s}", R(e+V(0, 0, .028)), [.026, .026, .018], GD)]
    low = min(p[1]-p[3] for t_ in torc if "points" in t_ for p in t_["points"])
    up = lambda n, s: [grp(n, s, at=[0, R([-low])[0], 0])]
    return ("Antlered god. Mass: skull, face, jaw, cheekbones, brow, nose and chin blended into one bronze casting, hollowed behind. Cut: eye sockets with lidded balls, pupils, nostrils, mouth gap, brow line. Added: a raised triskele and cheek spirals, "
            "two-part curling moustache, scroll-ended beard locks, hair locks, stag ears, branching antlers with burrs, and a twisted gold torc with ball ends under the chin. Mirror x.",
            tags("mask", ["cernunnos", "antlered god", "horned god", "deity mask", "bronze mask", "stag god"], "wall", {"Bronze": M("bronze", hollow=True), "Antler": M("antler"), "Gold": M("gold")}, depicts="god", style=["ornate"], setting=["shrine", "forest"]),
            [L("Bronze", up("face", bronze), .36, .85), L("Antler", up("antlers", antler), .65), L("Gold", up("torc", torc), .3, 1)])


DIRS = {}
def d(t, f): DIRS[t] = f
for t, f in (("plants/cactus_agave", agave), ("plants/cactus_nopal", nopal), ("religious/altar_ofrenda", altar), ("decor/skull_sugar", skull_sugar), ("toys/pinata_star", pinata),
             ("food/tacos_plate", tacos), ("food/tamales_steamer", tamales), ("furniture/bench_park_iron", bench), ("furniture/hammock_woven", hammock)):
    d("latin_american/props/"+t, f)
d("celtic/props/masks/mask_antlered_god", mask)

def main(names):
    book = ROOT / "_scratch/ex02/map.json"; m = json.loads(book.read_text()) if book.exists() else {}
    out = []
    for path, f in DIRS.items():
        if names and path.split("/")[-1] not in names: continue
        dd = ROOT / path; (dd / "candidates").mkdir(exist_ok=True)
        if path not in m:
            i = 1
            while (dd / "candidates" / f"c{i:02}.json").exists(): i += 1
            m[path] = f"c{i:02}"
        about, tg, layers = f()
        cf = dd / "candidates" / f"{m[path]}.json"; txt = json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1)
        if not cf.exists() or cf.read_text() != txt: cf.write_text(txt)
        out.append(f"{path}:{m[path]}")
    book.write_text(json.dumps(m, indent=1))
    print(" ".join(out))

import ex02b
ex02b.register(d)
if __name__ == "__main__": main(sys.argv[1:])
